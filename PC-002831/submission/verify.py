#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-002831 (Revised):
"Laboratory and astrophysical bounds on the environment-dependent dilaton
screening mechanism"

Dependencies: Python 3 standard library, numpy, scipy only (no network).
Reproduces every numerical result, analytical theorem check, convergence test,
statistical-convention cross-walk, environmental-density marginalization,
Desmond/Naik SPARC per-galaxy screening fit, and canonical (V_0, lambda, A_2)
exclusion table reported in SOLUTION.md and CHANGES.md.
"""

import time
import numpy as np
from scipy.special import lambertw, gamma as gamma_fn
from scipy.integrate import solve_ivp, solve_bvp
from scipy.optimize import brentq, minimize
from scipy.interpolate import interp1d
from scipy.stats import norm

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

# Solar-System & Earth gravitational potentials (GM / (R c^2)) & solar binding energy
PHI_SUN = 2.121e-6
EPS_GRAV_SUN = 3.52e-6                            # |Omega_sun| / (M_sun c^2) for standard solar model
PHI_JUP = G_SI * 1.89813e27 / (6.9911e7 * C_SI**2)  # 2.016e-8
PHI_EARTH = 6.954e-10
PHI_MOON = 3.133e-11
PHI_MERC = 9.01e-11
PHI_LAGEOS2 = G_SI * 405.38 / (0.30 * C_SI**2)    # 1.003e-24 (405.38 kg, R=0.30 m)
R_LAGEOS2_M = 1.216e7                             # orbital semi-major axis [m]
R_EARTH_M = 6.371e6

DCHI2_95 = 3.841458820694124                      # exact 95% CL chi^2_1 quantile


# Unified physical-boundary statistical bound helpers for a non-negative observable y_th >= 0
# given a Gaussian measurement y_obs ~ N(mu, sig^2):
def bound_prof_like_95(mu, sig, dchi2=DCHI2_95):
    """Unified 95% CL constrained profile-likelihood upper bound (Delta chi^2 = 3.8415 for y >= 0)."""
    if mu >= 0.0:
        return mu + sig * np.sqrt(dchi2)
    return mu + np.sqrt(mu**2 + dchi2 * sig**2)


def bound_signed_2sig(mu, sig):
    """Signed 2-sigma upper edge: max(0, mu + 2*sig) [Voisin et al. 2020 Figs. 11-12 convention]."""
    return max(0.0, mu + 2.0 * sig)


def bound_onesided_95(mu, sig):
    """Raw one-sided 95% quantile: max(0, mu + 1.64485*sig) [Voisin et al. 2020 Eq. 32 convention]."""
    return max(0.0, mu + norm.ppf(0.95) * sig)


def bound_bayes_flat_y(mu, sig):
    """Bayesian 95% credible upper bound with flat prior on y >= 0 (truncated Gaussian)."""
    p0 = norm.sf(0.0, loc=mu, scale=sig)
    return float(norm.isf(0.05 * p0, loc=mu, scale=sig))


def bound_zero_centered_95(sig):
    """Conservative zero-centered 95% CL upper bound: 1.96*sig (immune to unphysical mean offsets)."""
    return float(norm.ppf(0.975) * sig)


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

# Reproduce Feleppa et al. (2026, 2511.08448) Fig. 2 at A2=1e14, V0=1 MeV^4, rho_gal=1e-6 eV^4
A2_f = 1.0e14
V0_f = 1.0 * MEV4_TO_EV4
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
# SECTION 2: SELF-CONSISTENT MILKY WAY HALO + THIN-DISK BVP & UNIFIED LOCAL BASELINE
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 2: MILKY WAY HALO + THIN-DISK BVP & UNIFIED LOCAL BOUNDS (PL95)")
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


# Mesh-refinement convergence check for Milky Way BVP at A2 = 1e7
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

_MW_CACHE = {}


def mw_u_factors(A2):
    """Return (u_lowMW, u_sphMW, u_hiMW, u_midMW, u_fel, u_ipm) smoothly across ALL A2."""
    key = round(float(np.log10(A2)), 6)
    if key in _MW_CACHE:
        return _MW_CACHE[key]
    u_fel = RHO_M0_KGM3 / RHO_GAL_FEL_KGM3
    u_ipm = RHO_M0_KGM3 / RHO_IPM_KGM3
    if A2 < 10.0:
        res = (1.0, 1.0, 1.0, 1.0, u_fel, u_ipm)
    elif A2 > 1.0e12:
        u_low = RHO_M0_KGM3 / float(mw_density_kgm3(8.2, 0.615, True))
        u_sph = RHO_M0_KGM3 / RHO_SPH_SUN
        u_hi = RHO_M0_KGM3 / float(mw_density_kgm3(8.2, 1.230, True))
        u_mid = RHO_M0_KGM3 / RHO_MID_TOT
        res = (u_low, u_sph, u_hi, u_mid, u_fel, u_ipm)
    else:
        u_low = solve_mw_small_x(A2, 0.615, True)
        u_sph = solve_mw_small_x(A2, 1.000, True)
        u_hi = solve_mw_small_x(A2, 1.230, True)
        u_halo = solve_mw_small_x(A2, 1.000, False)
        f_disk = solve_disk_slab_factor(A2, RHO_HALO_SUN)
        u_mid = u_halo * f_disk
        res = (u_low, u_sph, u_hi, u_mid, u_fel, u_ipm)
    _MW_CACHE[key] = res
    return res


def Q_sphere(A2, Phi_N):
    """Exact small-x uniform-sphere screening factor Q(x) = (3/x^2)(1 - tanh(x)/x), x = sqrt(6 A2 Phi_N)."""
    x = np.sqrt(6.0 * A2 * Phi_N)
    if x < 1e-3:
        return 1.0 - (2.0 / 5.0) * x**2 + (17.0 / 105.0) * x**4
    if x > 100.0:
        return (3.0 / x**2) * (1.0 - 1.0 / x)
    return (3.0 / x**2) * (1.0 - np.tanh(x) / x)


# Unified constrained profile likelihood 95% CL thresholds (Delta chi^2 = 3.8415 for y_th >= 0):
Y_CAS_PL95 = bound_prof_like_95(-2.1e-5, 2.3e-5)    # Bertotti+03: gamma-1 = (+2.1 +/- 2.3)e-5
Y_MSG_ETA_PL95 = bound_prof_like_95(-6.6e-5, 7.2e-5)  # Genova+18 MESSENGER: eta = (-6.6 +/- 7.2)e-5
Y_MSG_DEL_PL95 = Y_MSG_ETA_PL95 * EPS_GRAV_SUN      # Sun's SEP acceleration limit 3.161e-10
Y_MERC_PL95 = bound_prof_like_95(-2.7e-5, 3.9e-5)   # Park+17 Mercury perihelion: beta-1 = (-2.7 +/- 3.9)e-5
Y_LLR_PL95 = bound_prof_like_95(+3.0e-14, 5.0e-14)  # Hofmann+18 LLR: Delta_EM = (-3.0 +/- 5.0)e-14
Y_L2_PL95 = bound_prof_like_95(-0.28e-3, 2.14e-3)   # Lucchesi & Peron 2010: eps = (+0.28 +/- 2.14)e-3
Y_GPB_PL95 = bound_prof_like_95(+0.65e-3, 2.77e-3)  # Everitt+15 GP-B: (-6601.8 - (-6606.1))/(-6606.1)


def local_beta_loc_95(A2, rho_loc_kgm3=RHO_SPH_SUN, mode="pl95"):
    """Unified 95% CL upper limits on local coupling beta_loc = A2 phi_loc / M_Pl
    across all A2 (including body screening, Jupiter & test-body screening, and Yukawa cutoffs).
    mode='pl95' uses unified constrained profile likelihood (Delta chi^2=3.8415 for beta_loc^2>=0);
    mode='prev' reproduces the previous submission's unsigned/symmetric local baseline for direct comparison."""
    m_loc = np.sqrt(8.0 * np.pi * G_SI * A2 * rho_loc_kgm3) / C_SI  # m^-1
    Q_sun = Q_sphere(A2, PHI_SUN)
    Q_sun_be = Q_sphere(A2, EPS_GRAV_SUN / 0.6)     # matches exact n=3 solar binding-energy screening to <0.07% for A2<=1e4
    Q_jup = Q_sphere(A2, PHI_JUP)
    Q_earth = Q_sphere(A2, PHI_EARTH)
    Q_moon = Q_sphere(A2, PHI_MOON)
    Q_merc = Q_sphere(A2, PHI_MERC)
    Q_L2 = Q_sphere(A2, PHI_LAGEOS2)

    if mode == "prev":
        y_cas, y_merc, y_llr, y_l2, y_gpb = 4.6e-5, 8.0e-5, 1.3e-13, 4.3e-3, 5.6e-3
        use_msg = False
    else:
        y_cas, y_merc, y_llr, y_l2, y_gpb = Y_CAS_PL95, Y_MERC_PL95, Y_LLR_PL95, Y_L2_PL95, Y_GPB_PL95
        use_msg = True

    # 1. Cassini Shapiro delay (b = 1.6 R_sun = 1.1e9 m)
    yuk_cas = np.exp(-m_loc * 1.1e9)
    b_cas = np.sqrt(y_cas / (4.0 * Q_sun * yuk_cas)) if yuk_cas > 1e-30 else np.inf

    # 2. MESSENGER Sun-Jupiter SEP / Nordtvedt test (Genova et al. 2018, Nat. Commun. 9, 289)
    #    Weak-field limit: Delta_sun = 4 beta_loc^2 (1 + 2 A2) |eps_grav,sun|; includes Q_Jup & 5.2 AU Yukawa cutoff
    yuk_jup = np.exp(-m_loc * 5.20 * AU_M) * (1.0 + m_loc * 5.20 * AU_M)
    c_msg = 2.0 * Q_jup * ((Q_merc - Q_sun_be) + 2.0 * Q_sun_be * Q_merc * EPS_GRAV_SUN) * yuk_jup
    b_msg = np.sqrt(Y_MSG_DEL_PL95 / c_msg) if (use_msg and c_msg > 1e-30) else np.inf

    # 3. Mercury perihelion advance (Park et al. 2017 / Will 2014)
    yuk_merc = np.exp(-m_loc * 0.387 * AU_M)
    c_merc = 2.0 * A2 * Q_sun**2 * Q_merc * yuk_merc
    b_merc = np.sqrt(y_merc / c_merc) if c_merc > 1e-30 else np.inf

    # 4. LAGEOS-2 pericenter advance (Lucchesi & Peron 2010; Feleppa+26 1sigma=2.1e-3)
    yuk_L2 = np.exp(-m_loc * (R_LAGEOS2_M - R_EARTH_M))
    c_L2 = ((8.0 * Q_earth + 2.0 * A2 * Q_earth**2 * Q_L2) / 3.0) * yuk_L2
    b_L2 = np.sqrt(y_l2 / c_L2) if c_L2 > 1e-30 else np.inf
    b_L2_fel = np.sqrt(2.1e-3 / c_L2) if c_L2 > 1e-30 else np.inf

    # 5. Gravity Probe B geodetic precession (Everitt et al. 2015)
    yuk_gpb = np.exp(-m_loc * (7.02e6 - R_EARTH_M))
    c_gpb = (8.0 / 3.0) * Q_earth * yuk_gpb
    b_gpb = np.sqrt(y_gpb / c_gpb) if c_gpb > 1e-30 else np.inf

    # 6. LLR WEP (Hofmann & Muller 2018)
    yuk_llr = np.exp(-m_loc * AU_M) * (1.0 + m_loc * AU_M)
    c_llr = 2.0 * Q_sun * abs(Q_moon - Q_earth) * yuk_llr
    b_llr = np.sqrt(y_llr / c_llr) if c_llr > 1e-30 else np.inf

    candidates = [("Cassini", b_cas), ("MESSENGER", b_msg), ("Mercury", b_merc),
                  ("LAGEOS-2", b_L2), ("GP-B", b_gpb), ("LLR-WEP", b_llr)]
    winner, best = min(candidates, key=lambda kv: kv[1])
    return dict(Cassini=b_cas, MESSENGER=b_msg, Mercury=b_merc, LAGEOS2=b_L2,
                LAGEOS2_1s=b_L2_fel, GPB=b_gpb, LLR=b_llr, best=best, winner=winner)


print("\nUnified PL95 thresholds (y_th >= 0, Delta chi^2 = 3.8415):")
print(f"  Cassini -(g-1)<{Y_CAS_PL95:.3e} | MESSENGER eta<{Y_MSG_ETA_PL95:.3e} (|D_sun|<{Y_MSG_DEL_PL95:.3e}) | "
      f"Mercury b-1<{Y_MERC_PL95:.3e} | LLR -D_EM<{Y_LLR_PL95:.3e} | LAGEOS-2 -eps<{Y_L2_PL95:.3e}")

print("\nMilky Way screening u(r_sun) & dominant unified PL95 local bound on beta_cosmo:")
print(f"{'logA2':>5} | {'u_sph':>9} {'u_mid':>9} | {'Winner':>9} | {'b_loc':>9} | {'b_cos(sph)':>10} {'b_cos(mid)':>10}")
for lA in [0, 1, 2, 4, 5, 6, 7, 7.5, 8, 9, 10, 14, 20, 25, 30]:
    A2 = 10.0**lA
    _, u_sph, _, u_mid, _, _ = mw_u_factors(A2)
    loc_sph = local_beta_loc_95(A2, RHO_SPH_SUN)
    loc_mid = local_beta_loc_95(A2, RHO_MID_TOT)
    print(f"{lA:5.1f} | {u_sph:9.3e} {u_mid:9.3e} | {loc_sph['winner']:>9} | "
          f"{loc_sph['best']:9.2e} | {loc_sph['best']/u_sph:10.2e} {loc_mid['best']/u_mid:10.2e}")

# Exact local crossovers: Cassini->MESSENGER, MESSENGER->LLR, LLR->LAGEOS-2
A2_cas_msg = brentq(lambda a: local_beta_loc_95(a)['Cassini'] - local_beta_loc_95(a)['MESSENGER'], 0.5, 2.0, rtol=1e-4)
A2_msg_llr = 10.0**brentq(lambda l: local_beta_loc_95(10**l)['MESSENGER'] - local_beta_loc_95(10**l)['LLR'], 6.0, 7.0, xtol=1e-4)
A2_llr_l2 = 10.0**brentq(lambda l: local_beta_loc_95(10**l)['LLR'] - local_beta_loc_95(10**l)['LAGEOS2'], 7.3, 7.8, xtol=1e-4)
print(f"Unified local crossovers: Cassini->MESSENGER at A2={A2_cas_msg:.2f} (beta0={2*A2_cas_msg:.2f}), "
      f"MESSENGER->LLR at log10 A2={np.log10(A2_msg_llr):.2f}, LLR->LAGEOS-2 at log10 A2={np.log10(A2_llr_l2):.2f}")

# Canonical lambda=1 dark-energy dilaton local lower bound (beta_cosmo = Omega_L0/Omega_m0 = 2.1716)
beta_DE_lam1 = OMEGA_L0 / OMEGA_M0


def find_lam1_local_edge(use_mid=False, mode="pl95"):
    def f(lA):
        A2 = 10.0**lA
        _, u_sph, _, u_mid, _, _ = mw_u_factors(A2)
        u = u_mid if use_mid else u_sph
        rho = RHO_MID_TOT if use_mid else RHO_SPH_SUN
        return local_beta_loc_95(A2, rho, mode=mode)['best'] / u - beta_DE_lam1
    return 10.0**brentq(f, 6.8, 7.5, xtol=1e-4)


A2_lam1_loc_sph = find_lam1_local_edge(False, "pl95")
A2_lam1_loc_mid = find_lam1_local_edge(True, "pl95")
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

r_wd_240 = solve_wd_bvp(1.18, 1e8, 1e-6, ref=ref_060, n_mesh=240)
r_wd_480 = solve_wd_bvp(1.18, 1e8, 1e-6, ref=ref_060, n_mesh=480)
wd_conv = abs(r_wd_240['dR_R'] - r_wd_480['dR_R']) / abs(r_wd_480['dR_R'])
print(f"WD BVP mesh-refinement check at A2=1e8: rel_diff(dR/R) = {wd_conv:.2e}")
assert wd_conv < 1e-4

# Exact 26 eclipsing-binary WDs from Parsons et al. (2017, arXiv:1706.05016 Table 4) + Sirius B (Joyce+18)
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

print("\nWhite-Dwarf 95% CL Bound vs Unified PL95 Local Bound (26 Parsons WDs + Sirius B, +2% H-env sys):")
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
    dA_95 = (-b_q + np.sqrt(b_q**2 + 4.0 * a_q * (DCHI2_95 + c2_min))) / (2.0 * a_q)
    dA_p1 = 0.01 / (1.5 * S_vals[1])
    beta_wd = np.sqrt(2.0 * A2 * dA_95)
    beta_loc = local_beta_loc_95(A2, RHO_SPH_SUN)['best']
    deficit_dex = np.log10(beta_wd / beta_loc)
    wd_results[lA] = (dA_95, dA_p1, beta_wd, beta_loc, deficit_dex)
    print(f"{lA:5d} | {dA_95:10.3e} {dA_p1:10.3e} | {beta_wd:9.2e} {beta_loc:9.2e} | {deficit_dex:+11.2f}d")

A2_wd_eft_loss = 1.0e10 * (0.1 / wd_results[10][0])**(7.0 / 4.0)
A2_puls_eft_loss = 1.0e10 * (0.1 / wd_results[10][1])**(7.0 / 4.0)
print(f"EFT loss threshold (dA_95 > 0.1): WD M-R fails for A2 > {A2_wd_eft_loss:.2e}; 1% pulsations fail for A2 > {A2_puls_eft_loss:.2e}")
assert all(v[4] > 1.4 for v in wd_results.values()), "WD should remain >1.4 dex weaker than local bounds everywhere"


# =============================================================================
# SECTION 4: EXTRAGALACTIC DWARFS — AMBIENT-DENSITY SENSITIVITY, MARGINALIZATION,
#            & DESMOND/NAIK SPARC PER-GALAXY SCREENING ANALYSIS (REQUEST 2)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 4: EXTRAGALACTIC DWARFS — AMBIENT DENSITY AUDIT & DESMOND SPARC FIT")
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

# 45 gas-dominated SPARC galaxies (M_gas = 1.33 M_HI > M_* = 0.5 L_3.6, measured V_flat > 0)
# with published per-galaxy Desmond et al. (2018, 1705.02420) / Naik et al. (2019, 1905.13330)
# external gravitational potential posteriors log10(|Phi_ext|/c^2) = (lo, MAP, hi) at H_k
# (k in {0, 3, 5, 6, 7, 10} corresponding to lam_C = 0.400, 0.587, 0.757, 0.861, 0.978, 1.434 Mpc;
#  log10 A2 = 8.117, 7.784, 7.562, 7.451, 7.340, 7.008), transcribed verbatim from aneeshnaik/spam.
SPARC_GD45 = [
    ('UGC09992'  , 10.70,  3.21,   0.336,  0.017,  0.318,  33.6,  3.3, {0: (-8.4692, -8.3651, -8.2818), 3: (-8.1444, -8.0324, -7.9514), 5: (-7.9237, -7.782, -7.7276), 6: (-7.8149, -7.6711, -7.6182), 7: (-7.7606, -7.5888, -7.5082), 10: (-7.3713, -7.2275, -7.1732)}),
    ('KK98-251'  ,  6.80,  2.04,   0.085,  0.007,  0.115,  33.7,  1.6, {0: (-8.6902, -8.5346, -8.4623), 3: (-8.3613, -8.2019, -8.1275), 5: (-8.1047, -7.9, -7.9), 6: (-8.021, -7.8692, -7.7971), 7: (-7.8953, -7.7583, -7.6833), 10: (-7.5566, -7.3455, -7.3455)}),
    ('UGCA444'   ,  0.98,  0.05,   0.012,  0.000,  0.067,  37.0,  4.8, {0: (-8.3949, -8.3253, -8.2631), 3: (-8.1814, -8.1469, -8.05), 5: (-8.0261, -7.9251, -7.8742), 6: (-7.9279, -7.8392, -7.7967), 7: (-7.7801, -7.6877, -7.6331), 10: (-7.4552, -7.3288, -7.2976)}),
    ('DDO064'    ,  6.80,  2.04,   0.157,  0.007,  0.211,  46.1,  3.9, {0: (-8.3271, -8.1847, -8.1723), 3: (-7.9948, -7.8521, -7.8115), 5: (-7.7731, -7.6303, -7.5896), 6: (-7.6617, -7.6214, -7.5094), 7: (-7.5237, -7.5105, -7.368), 10: (-7.2185, -7.0758, -7.0356)}),
    ('DDO154'    ,  4.04,  0.20,   0.053,  0.002,  0.275,  47.0,  1.0, {0: (-8.4601, -8.3172, -8.3172), 3: (-8.1054, -7.9845, -7.9845), 5: (-7.911, -7.911, -7.7662), 6: (-7.8001, -7.8001, -7.6559), 7: (-7.6893, -7.6893, -7.5453), 10: (-7.3006, -7.2325, -7.165)}),
    ('NGC3741'   ,  3.21,  0.17,   0.028,  0.001,  0.182,  50.1,  2.1, {0: (-8.4191, -8.4046, -8.2658), 3: (-8.0869, -8.0719, -7.9789), 5: (-7.8655, -7.8501, -7.7109), 6: (-7.7556, -7.7393, -7.6), 7: (-7.643, -7.6284, -7.5385), 10: (-7.2532, -7.1977, -7.1408)}),
    ('DDO168'    ,  4.25,  0.21,   0.191,  0.005,  0.413,  53.4,  1.9, {0: (-8.4305, -8.4133, -8.2989), 3: (-8.095, -8.0295, -7.9652), 5: (-7.876, -7.8588, -7.7455), 6: (-7.765, -7.6286, -7.6286), 7: (-7.671, -7.637, -7.5228), 10: (-7.1772, -7.0738, -6.9716)}),
    ('UGC01281'  ,  5.27,  0.24,   0.353,  0.009,  0.294,  55.2,  3.5, {0: (-8.6505, -8.6505, -8.308), 3: (-8.3178, -8.3178, -8.0835), 5: (-7.9388, -7.8345, -7.7465), 6: (-7.8879, -7.7911, -7.6399), 7: (-7.4684, -7.3727, -7.2725), 10: (-7.1596, -7.0106, -6.9533)}),
    ('UGCA442'   ,  4.35,  0.22,   0.140,  0.005,  0.263,  56.4,  2.1, {0: (-8.8903, -8.8544, -8.5965), 3: (-8.5948, -8.3371, -8.313), 5: (-8.3728, -8.2999, -8.0427), 6: (-8.2625, -8.0044, -7.931), 7: (-8.1477, -7.8935, -7.8695), 10: (-7.7212, -7.6985, -7.5022)}),
    ('UGC08550'  ,  6.70,  2.00,   0.289,  0.009,  0.288,  56.9,  1.9, {0: (-8.31, -8.2892, -8.1669), 3: (-8.0159, -7.9565, -7.8963), 5: (-7.7558, -7.7347, -7.6121), 6: (-7.6843, -7.6238, -7.5009), 7: (-7.5738, -7.5129, -7.4293), 10: (-7.1858, -7.1102, -7.083)}),
    ('UGC07690'  ,  8.11,  2.43,   0.858,  0.018,  0.390,  57.4,  3.2, {0: (-8.1586, -8.08, -8.02), 3: (-7.8683, -7.7473, -7.6895), 5: (-6.9339, -6.6536, -6.4714), 6: (-6.9243, -6.7683, -6.4359), 7: (-6.9629, -6.716, -6.3127), 10: (-6.7131, -6.5475, -6.3205)}),
    ('DDO170'    , 15.40,  4.62,   0.543,  0.030,  0.735,  60.0,  1.6, {0: (-8.1126, -8.0213, -7.9807), 3: (-7.7803, -7.6733, -7.6455), 5: (-7.5462, -7.4668, -7.4278), 6: (-7.4474, -7.31, -7.31), 7: (-7.3278, -7.2297, -7.2022), 10: (-7.0033, -6.8664, -6.8664)}),
    ('UGC07603'  ,  4.70,  1.41,   0.376,  0.008,  0.258,  61.6,  2.8, {0: (-8.4295, -8.4295, -8.3045), 3: (-7.9571, -7.9571, -7.8956), 5: (-7.7922, -7.7621, -7.6952), 6: (-7.6916, -7.6685, -7.5926), 7: (-7.5924, -7.5602, -7.4849), 10: (-7.1721, -7.1344, -7.0599)}),
    ('UGC07125'  , 19.80,  5.90,   2.712,  0.080,  4.629,  65.2,  2.1, {0: (-8.022, -7.9634, -7.9488), 3: (-7.6917, -7.6307, -7.6307), 5: (-7.5299, -7.4089, -7.4089), 6: (-7.4187, -7.298, -7.298), 7: (-7.246, -7.1871, -7.1723), 10: (-6.8394, -6.6444, -6.5136)}),
    ('NGC3109'   ,  1.33,  0.07,   0.194,  0.002,  0.477,  66.2,  2.6, {0: (-8.5818, -8.5089, -8.4441), 3: (-8.2587, -8.1762, -8.1067), 5: (-8.0409, -7.9544, -7.8865), 6: (-7.9296, -7.8435, -7.7744), 7: (-7.8184, -7.7326, -7.6632), 10: (-7.3423, -7.2549, -7.2223)}),
    ('DDO161'    ,  7.50,  2.25,   0.548,  0.015,  1.378,  66.3,  1.9, {0: (-8.5851, -8.4603, -8.4603), 3: (-8.2495, -8.1276, -8.1276), 5: (-8.0187, -7.9058, -7.9058), 6: (-7.9139, -7.7949, -7.7949), 7: (-7.7829, -7.684, -7.684), 10: (-7.4738, -7.3514, -7.3514)}),
    ('IC2574'    ,  3.91,  0.20,   1.016,  0.012,  1.036,  66.4,  2.0, {0: (-7.0537, -6.684, -6.462), 3: (-7.1452, -6.7407, -6.4249), 5: (-7.2682, -6.674, -6.4432), 6: (-7.0593, -6.6961, -6.3963), 7: (-7.2243, -6.7704, -6.4454), 10: (-6.8704, -6.7281, -6.4209)}),
    ('UGC06818'  , 18.00,  2.50,   1.588,  0.057,  1.079,  71.2,  4.0, {0: (-7.9682, -7.902, -7.902), 3: (-7.6668, -7.6252, -7.5851), 5: (-7.4144, -7.3475, -7.3475), 6: (-7.3338, -7.2925, -7.252), 7: (-7.2931, -7.1816, -7.1445), 10: (-6.858, -6.7766, -6.7326)}),
    ('UGC10310'  , 15.20,  4.60,   1.741,  0.053,  1.196,  71.4,  3.9, {0: (-9.0081, -8.9947, -8.8391), 3: (-8.6786, -8.662, -8.5044), 5: (-8.4605, -8.4402, -8.286), 6: (-8.3428, -8.3293, -8.1721), 7: (-8.235, -8.2184, -8.0608), 10: (-7.9022, -7.8857, -7.7304)}),
    ('UGC12632'  ,  9.77,  2.93,   1.301,  0.030,  1.744,  71.7,  2.8, {0: (-8.9542, -8.7688, -8.7521), 3: (-8.6238, -8.4361, -8.2861), 5: (-8.402, -8.2143, -8.0679), 6: (-8.2912, -8.1034, -7.9533), 7: (-8.1784, -7.9925, -7.9735), 10: (-7.7755, -7.6598, -7.5097)}),
    ('UGC04499'  , 12.50,  3.75,   1.552,  0.043,  1.100,  72.8,  2.4, {0: (-8.2287, -8.2173, -8.0698), 3: (-7.8975, -7.8846, -7.7374), 5: (-7.259, -7.0132, -6.9109), 6: (-7.2588, -6.9708, -6.8772), 7: (-7.1736, -7.0826, -6.8472), 10: (-6.9454, -6.8599, -6.7481)}),
    ('UGC05716'  , 21.30,  5.30,   0.588,  0.042,  1.094,  73.1,  1.2, {0: (-8.2204, -8.2204, -8.094), 3: (-7.8807, -7.7593, -7.7593), 5: (-7.6659, -7.6659, -7.5402), 6: (-7.5402, -7.4266, -7.4266), 7: (-7.4441, -7.4441, -7.3194), 10: (-7.0914, -6.983, -6.983)}),
    ('UGC00731'  , 12.50,  3.75,   0.323,  0.019,  1.807,  73.3,  2.3, {0: (-8.8814, -8.8814, -8.5724), 3: (-8.5488, -8.5488, -8.2393), 5: (-8.327, -8.327, -8.0194), 6: (-8.2161, -8.2161, -7.9067), 7: (-8.1052, -8.1052, -7.7962), 10: (-7.7725, -7.7725, -7.4638)}),
    ('UGC07261'  , 13.10,  3.93,   1.753,  0.048,  1.388,  74.7,  3.4, {0: (-8.0165, -7.939, -7.9075), 3: (-7.6872, -7.6063, -7.5708), 5: (-7.4635, -7.3845, -7.3497), 6: (-7.3549, -7.2559, -7.2386), 7: (-7.2859, -7.1627, -7.1328), 10: (-6.9102, -6.83, -6.8001)}),
    ('UGC08490'  ,  4.65,  0.53,   1.017,  0.012,  0.720,  78.6,  3.8, {0: (-7.8008, -7.4978, -7.2651), 3: (-7.5519, -7.3841, -7.2856), 5: (-7.2681, -7.1031, -6.9408), 6: (-7.2403, -7.1569, -6.9214), 7: (-7.1658, -6.9998, -6.9231), 10: (-6.9726, -6.8203, -6.7733)}),
    ('UGC07524'  ,  4.74,  0.24,   2.436,  0.025,  1.779,  79.5,  3.6, {0: (-8.3827, -8.3288, -8.2444), 3: (-8.0613, -7.9961, -7.914), 5: (-7.8291, -7.7743, -7.7002), 6: (-7.709, -7.6391, -7.5685), 7: (-7.6051, -7.5336, -7.44), 10: (-7.27, -7.211, -7.1236)}),
    ('UGC05721'  ,  6.18,  1.85,   0.531,  0.011,  0.562,  79.7,  6.6, {0: (-8.3059, -8.1936, -8.1361), 3: (-7.9251, -7.8609, -7.8414), 5: (-7.7318, -7.6391, -7.5814), 6: (-7.6136, -7.5282, -7.4712), 7: (-7.5274, -7.4173, -7.3984), 10: (-7.195, -7.0846, -7.0288)}),
    ('UGC06446'  , 12.00,  3.60,   0.988,  0.032,  1.379,  82.2,  4.3, {0: (-7.9685, -7.9434, -7.884), 3: (-7.6358, -7.6107, -7.5535), 5: (-7.0987, -6.9113, -6.8092), 6: (-7.1039, -6.9143, -6.7965), 7: (-6.9986, -6.8216, -6.7294), 10: (-6.7331, -6.6755, -6.5604)}),
    ('UGC08286'  ,  6.50,  0.21,   1.255,  0.018,  0.642,  82.4,  2.3, {0: (-8.3371, -8.2833, -8.1749), 3: (-7.9506, -7.9506, -7.8784), 5: (-7.7784, -7.7288, -7.6202), 6: (-7.6692, -7.5633, -7.5455), 7: (-7.3999, -7.3107, -7.2004), 10: (-6.8871, -6.7268, -6.4897)}),
    ('NGC2915'   ,  4.06,  0.20,   0.641,  0.008,  0.508,  83.5,  6.3, {0: (-8.7321, -8.6371, -8.6371), 3: (-8.4024, -8.3255, -8.3157), 5: (-8.209, -8.0826, -8.0826), 6: (-8.0705, -7.9717, -7.9717), 7: (-7.9594, -7.9031, -7.8751), 10: (-7.6547, -7.5281, -7.5281)}),
    ('F571-V1'   , 80.10,  8.00,   1.849,  0.267,  1.217,  83.6,  3.5, {0: (-8.6882, -8.5512, -8.5398), 3: (-8.3515, -8.2185, -8.1597), 5: (-8.1337, -7.9967, -7.9836), 6: (-8.0226, -7.8858, -7.8753), 7: (-7.9118, -7.7749, -7.7649), 10: (-7.5763, -7.4422, -7.4281)}),
    ('UGC06667'  , 18.00,  2.50,   1.397,  0.066,  0.809,  83.8,  3.1, {0: (-7.9978, -7.9028, -7.9028), 3: (-7.6722, -7.5701, -7.5701), 5: (-7.0057, -6.5324, -6.4016), 6: (-6.779, -6.6267, -6.3787), 7: (-6.8049, -6.5248, -6.3887), 10: (-6.3635, -6.2655, -6.1458)}),
    ('F583-1'    , 35.40,  8.85,   0.986,  0.093,  2.126,  85.8,  3.6, {0: (-9.1114, -9.038, -8.9206), 3: (-8.8023, -8.8023, -8.5877), 5: (-8.5805, -8.5805, -8.3665), 6: (-8.4696, -8.4696, -8.2561), 7: (-8.3587, -8.3587, -8.1441), 10: (-8.0028, -7.929, -7.8126)}),
    ('NGC0100'   , 13.50,  4.05,   3.232,  0.063,  1.990,  88.1,  6.4, {0: (-9.3211, -8.8786, -8.8786), 3: (-8.995, -8.5459, -8.5459), 5: (-8.7724, -8.4243, -8.333), 6: (-8.57, -8.3636, -8.221), 7: (-8.4626, -8.2527, -8.1083), 10: (-8.2147, -7.7696, -7.7696)}),
    ('NGC5585'   ,  7.06,  2.12,   2.943,  0.033,  1.683,  90.3,  2.4, {0: (-8.3914, -8.2889, -8.216), 3: (-8.0606, -7.9562, -7.8782), 5: (-7.8382, -7.7344, -7.6593), 6: (-7.727, -7.6235, -7.5428), 7: (-7.5756, -7.5126, -7.5126), 10: (-7.2847, -7.1799, -7.1019)}),
    ('UGC04278'  ,  9.51,  2.85,   1.307,  0.026,  1.116,  91.4,  4.8, {0: (-7.9374, -7.8388, -7.5969), 3: (-7.7977, -7.657, -7.5116), 5: (-7.511, -7.3933, -7.2879), 6: (-7.4178, -7.3574, -7.2747), 7: (-7.3374, -7.275, -7.2105), 10: (-7.0384, -6.9612, -6.8932)}),
    ('F574-1'    , 96.80,  9.68,   6.537,  0.596,  3.524,  97.8,  4.1, {0: (-8.4268, -8.3677, -8.3241), 3: (-8.0948, -8.0351, -8.0112), 5: (-7.8725, -7.8133, -7.7699), 6: (-7.7513, -7.7024, -7.6624), 7: (-7.5989, -7.5915, -7.5467), 10: (-7.3108, -7.2588, -7.219)}),
    ('UGC05005'  , 53.70, 10.70,   4.100,  0.283,  3.093,  98.9,  7.2, {0: (-9.1011, -8.788, -8.788), 3: (-8.7662, -8.4553, -8.4553), 5: (-8.5447, -8.2335, -8.2335), 6: (-8.436, -8.1226, -8.1226), 7: (-8.3263, -8.0117, -8.0117), 10: (-7.998, -7.679, -7.679)}),
    ('UGC07399'  ,  8.43,  2.53,   1.156,  0.024,  0.745, 103.0,  3.3, {0: (-8.194, -8.0689, -8.0485), 3: (-7.8618, -7.7362, -7.7159), 5: (-7.6387, -7.5144, -7.4949), 6: (-7.5296, -7.4035, -7.3832), 7: (-6.9795, -6.6829, -6.3537), 10: (-6.5885, -6.3267, -6.1979)}),
    ('UGC06983'  , 18.00,  2.50,   5.298,  0.102,  2.967, 109.0,  5.8, {0: (-7.6266, -7.4418, -7.3297), 3: (-6.5228, -6.3651, -6.1082), 5: (-6.5025, -6.2954, -6.1338), 6: (-6.4945, -6.2105, -6.0444), 7: (-6.5066, -6.2349, -5.9697), 10: (-6.2315, -6.1179, -5.996)}),
    ('NGC1003'   , 11.40,  3.42,   6.820,  0.075,  5.880, 109.8,  4.2, {0: (-8.8062, -8.6818, -8.6067), 3: (-8.4703, -8.3084, -8.2701), 5: (-8.2485, -8.0866, -8.0491), 6: (-8.1532, -8.0979, -7.8136), 7: (-8.0388, -7.9055, -7.8291), 10: (-7.694, -7.5728, -7.4988)}),
    ('F568-V1'   , 80.60,  8.06,   3.825,  0.384,  2.491, 112.3, 15.8, {0: (-9.16, -8.9633, -8.9633), 3: (-8.8876, -8.6306, -8.6306), 5: (-8.6691, -8.4089, -8.4089), 6: (-8.558, -8.298, -8.298), 7: (-8.3823, -8.1871, -8.1871), 10: (-8.1137, -7.8544, -7.8219)}),
    ('UGC05986'  ,  8.63,  2.59,   4.695,  0.048,  2.667, 113.0,  4.1, {0: (-8.096, -8.083, -7.992), 3: (-7.7644, -7.7503, -7.61), 5: (-7.5413, -7.5285, -7.4341), 6: (-7.4287, -7.4176, -7.3269), 7: (-7.316, -7.2365, -7.2125), 10: (-7.0429, -6.9039, -6.8832)}),
    ('UGC00128'  , 64.50,  9.70,  12.020,  0.565,  7.431, 129.3,  2.8, {0: (-8.4157, -8.1497, -8.0218), 3: (-7.9555, -7.817, -7.7071), 5: (-7.8544, -7.6397, -7.521), 6: (-7.5749, -7.5288, -7.3581), 7: (-7.6398, -7.3734, -7.2633), 10: (-7.3071, -7.0407, -6.9096)}),
    ('NGC0289'   , 20.80,  5.20,  72.065,  0.465, 27.469, 163.0,  8.0, {0: (-8.6402, -8.6218, -8.4782), 3: (-8.3063, -8.2891, -8.1422), 5: (-8.2502, -8.0673, -7.9268), 6: (-8.112, -7.9564, -7.8167), 7: (-8.0009, -7.8455, -7.7042), 10: (-7.3073, -7.0624, -6.9348)}),
]

MCGAUGH_DESMOND21 = {
    'Cam B'     : {0: (-8.4568, -8.4568, -8.2757), 3: (-8.1241, -8.1241, -7.9476), 5: (-7.9023, -7.9023, -7.6986), 6: (-7.7914, -7.7914, -7.5892), 7: (-7.6805, -7.6805, -7.4982), 10: (-7.2791, -7.192, -7.0822)},
    'UGCA 444'  : {0: (-8.3949, -8.3253, -8.2631), 3: (-8.1814, -8.1469, -8.05), 5: (-8.0261, -7.9251, -7.8742), 6: (-7.9279, -7.8392, -7.7967), 7: (-7.7801, -7.6877, -7.6331), 10: (-7.4552, -7.3288, -7.2976)},
    'KK98 251'  : {0: (-8.6902, -8.5346, -8.4623), 3: (-8.3613, -8.2019, -8.1275), 5: (-8.1047, -7.9, -7.9), 6: (-8.021, -7.8692, -7.7971), 7: (-7.8953, -7.7583, -7.6833), 10: (-7.5566, -7.3455, -7.3455)},
    'NGC 3741'  : {0: (-8.4191, -8.4046, -8.2658), 3: (-8.0869, -8.0719, -7.9789), 5: (-7.8655, -7.8501, -7.7109), 6: (-7.7556, -7.7393, -7.6), 7: (-7.643, -7.6284, -7.5385), 10: (-7.2532, -7.1977, -7.1408)},
    'DDO 168'   : {0: (-8.4305, -8.4133, -8.2989), 3: (-8.095, -8.0295, -7.9652), 5: (-7.876, -7.8588, -7.7455), 6: (-7.765, -7.6286, -7.6286), 7: (-7.671, -7.637, -7.5228), 10: (-7.1772, -7.0738, -6.9716)},
    'UGC 8550'  : {0: (-8.31, -8.2892, -8.1669), 3: (-8.0159, -7.9565, -7.8963), 5: (-7.7558, -7.7347, -7.6121), 6: (-7.6843, -7.6238, -7.5009), 7: (-7.5738, -7.5129, -7.4293), 10: (-7.1858, -7.1102, -7.083)},
    'NGC 3109'  : {0: (-8.5818, -8.5089, -8.4441), 3: (-8.2587, -8.1762, -8.1067), 5: (-8.0409, -7.9544, -7.8865), 6: (-7.9296, -7.8435, -7.7744), 7: (-7.8184, -7.7326, -7.6632), 10: (-7.3423, -7.2549, -7.2223)},
    'IC 2574'   : {0: (-7.0537, -6.684, -6.462), 3: (-7.1452, -6.7407, -6.4249), 5: (-7.2682, -6.674, -6.4432), 6: (-7.0593, -6.6961, -6.3963), 7: (-7.2243, -6.7704, -6.4454), 10: (-6.8704, -6.7281, -6.4209)},
    'UGC 6818'  : {0: (-7.9682, -7.902, -7.902), 3: (-7.6668, -7.6252, -7.5851), 5: (-7.4144, -7.3475, -7.3475), 6: (-7.3338, -7.2925, -7.252), 7: (-7.2931, -7.1816, -7.1445), 10: (-6.858, -6.7766, -6.7326)},
    'UGC 4499'  : {0: (-8.2287, -8.2173, -8.0698), 3: (-7.8975, -7.8846, -7.7374), 5: (-7.259, -7.0132, -6.9109), 6: (-7.2588, -6.9708, -6.8772), 7: (-7.1736, -7.0826, -6.8472), 10: (-6.9454, -6.8599, -6.7481)},
    'UGC 8490'  : {0: (-7.8008, -7.4978, -7.2651), 3: (-7.5519, -7.3841, -7.2856), 5: (-7.2681, -7.1031, -6.9408), 6: (-7.2403, -7.1569, -6.9214), 7: (-7.1658, -6.9998, -6.9231), 10: (-6.9726, -6.8203, -6.7733)},
    'UGC 5721'  : {0: (-8.3059, -8.1936, -8.1361), 3: (-7.9251, -7.8609, -7.8414), 5: (-7.7318, -7.6391, -7.5814), 6: (-7.6136, -7.5282, -7.4712), 7: (-7.5274, -7.4173, -7.3984), 10: (-7.195, -7.0846, -7.0288)},
    'F565-V2'   : {0: (-9.128, -9.0785, -8.7765), 3: (-8.8466, -8.7458, -8.4366), 5: (-8.6239, -8.524, -8.1737), 6: (-8.5142, -8.4131, -8.0581), 7: (-8.4026, -8.3022, -7.951), 10: (-8.0138, -7.9695, -7.6701)},
    'F571-V1'   : {0: (-8.6882, -8.5512, -8.5398), 3: (-8.3515, -8.2185, -8.1597), 5: (-8.1337, -7.9967, -7.9836), 6: (-8.0226, -7.8858, -7.8753), 7: (-7.9118, -7.7749, -7.7649), 10: (-7.5763, -7.4422, -7.4281)},
    'NGC 2915'  : {0: (-8.7321, -8.6371, -8.6371), 3: (-8.4024, -8.3255, -8.3157), 5: (-8.209, -8.0826, -8.0826), 6: (-8.0705, -7.9717, -7.9717), 7: (-7.9594, -7.9031, -7.8751), 10: (-7.6547, -7.5281, -7.5281)},
    'NGC 5585'  : {0: (-8.3914, -8.2889, -8.216), 3: (-8.0606, -7.9562, -7.8782), 5: (-7.8382, -7.7344, -7.6593), 6: (-7.727, -7.6235, -7.5428), 7: (-7.5756, -7.5126, -7.5126), 10: (-7.2847, -7.1799, -7.1019)},
    'UGC 6983'  : {0: (-7.6266, -7.4418, -7.3297), 3: (-6.5228, -6.3651, -6.1082), 5: (-6.5025, -6.2954, -6.1338), 6: (-6.4945, -6.2105, -6.0444), 7: (-6.5066, -6.2349, -5.9697), 10: (-6.2315, -6.1179, -5.996)},
    'F568-3'    : {0: (-8.9689, -8.9689, -8.7668), 3: (-8.6362, -8.6362, -8.4335), 5: (-8.4144, -8.4144, -8.2126), 6: (-8.3035, -8.3035, -8.1026), 7: (-8.1926, -8.1926, -7.9896), 10: (-7.8599, -7.8599, -7.655)},
    'F568-V1'   : {0: (-9.16, -8.9633, -8.9633), 3: (-8.8876, -8.6306, -8.6306), 5: (-8.6691, -8.4089, -8.4089), 6: (-8.558, -8.298, -8.298), 7: (-8.3823, -8.1871, -8.1871), 10: (-8.1137, -7.8544, -7.8219)},
    'NGC 2403'  : {0: (-8.4301, -8.4301, -8.2612), 3: (-8.0089, -7.9669, -7.8626), 5: (-7.6431, -7.4362, -7.3072), 6: (-7.5741, -7.3871, -7.2614), 7: (-7.4291, -7.3191, -7.2507), 10: (-7.0101, -6.881, -6.7742)},
    'NGC 3198'  : {0: (-8.0277, -7.9771, -7.9349), 3: (-7.7062, -7.6444, -7.6056), 5: (-7.4867, -7.4226, -7.3822), 6: (-7.4602, -7.3117, -7.2727), 7: (-7.2537, -7.2008, -7.1588), 10: (-6.8332, -6.7897, -6.743)},
}

# Sorted empirical MAP log10(|Phi_ext|/c^2) of all 17 SPARC dwarfs (0 < V_flat < 70 km/s)
SPARC_DW17_PHI_MAP = {
    0: [-8.8544, -8.6505, -8.5346, -8.5089, -8.4603, -8.4295, -8.4133, -8.4046, -8.3651, -8.3253, -8.3172, -8.2892, -8.1847, -8.08, -8.0213, -7.9634, -6.684],
    3: [-8.3371, -8.3178, -8.2019, -8.1762, -8.1469, -8.1276, -8.0719, -8.0324, -8.0295, -7.9845, -7.9571, -7.9565, -7.8521, -7.7473, -7.6733, -7.6307, -6.7407],
    5: [-8.2999, -7.9544, -7.9251, -7.911, -7.9058, -7.9, -7.8588, -7.8501, -7.8345, -7.782, -7.7621, -7.7347, -7.6303, -7.4668, -7.4089, -6.674, -6.6536],
    6: [-8.0044, -7.8692, -7.8435, -7.8392, -7.8001, -7.7949, -7.7911, -7.7393, -7.6711, -7.6685, -7.6286, -7.6238, -7.6214, -7.31, -7.298, -6.7683, -6.6961],
    7: [-7.8935, -7.7583, -7.7326, -7.6893, -7.6877, -7.684, -7.637, -7.6284, -7.5888, -7.5602, -7.5129, -7.5105, -7.3727, -7.2297, -7.1871, -6.7704, -6.716],
    10: [-7.6985, -7.3514, -7.3455, -7.3288, -7.2549, -7.2325, -7.2275, -7.1977, -7.1344, -7.1102, -7.0758, -7.0738, -7.0106, -6.8664, -6.7281, -6.6444, -6.5475],
}

LOG_FR0_H = np.linspace(np.log10(1.563e-8), np.log10(2.0e-6), 20)
LAMC_H_MPC = 32.0 * np.sqrt(10.0**LOG_FR0_H / 1.0e-4)
A2_H_GRID = 1.0 / (3.0 * OMEGA_M0 * (H0_INV_MPC * LAMC_H_MPC)**2)

btfr_gals = []
for name, D, Vf, sVf, lMs, sMs, lMg, sMg in MCGAUGH_47:
    Ms, Mg = 10.0**lMs, 10.0**lMg
    Mb = Ms + Mg
    slMb = np.sqrt((Ms * sMs)**2 + (Mg * sMg)**2) / Mb
    btfr_gals.append((name, D, Vf, np.log10(Vf), sVf / (Vf * np.log(10.0)), np.log10(Mb), slMb))

sparc_gd_gals = []
for name, D, eD, L36, eL36, MHI, Vf, eVf, phi_d in SPARC_GD45:
    Ms = 0.5 * L36 * 1e9
    Mg = 1.33 * MHI * 1e9
    Mb = Ms + Mg
    f_dist = 2.0 * (eD / D)
    f_star = (Ms / Mb) * np.sqrt((eL36 / L36)**2 + 0.25**2)
    f_gas = (Mg / Mb) * 0.10
    slMb = np.sqrt(f_dist**2 + f_star**2 + f_gas**2) / np.log(10.0)
    slVf = (eVf / Vf) / np.log(10.0)
    sparc_gd_gals.append((name, D, Vf, np.log10(Vf), slVf, np.log10(Mb), slMb, phi_d))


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


def solve_halo_dilaton_E(A2, Vmax_kms, delta_env=1.0, c_mult=1.0, use_burkert=False):
    R200_kpc, r_s, rho_s, Phi_0, r_max = nfw_params_from_vmax(Vmax_kms, c_mult)
    rho_bg = delta_env * RHO_M0_KGM3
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
    return (1.0 / delta_env**2) * (u_ev * du_dr) / (2.0 * A2 * gN_c2), u_ev


def u_tophat_analytic(delta, R_over_lamC=1.0):
    """Exact analytic center-of-sphere ambient dilaton field u_TH(0) inside a top-hat of density
    delta * rho_m0 and radius R_env = x * lam_C embedded in cosmic density rho_m0."""
    y = np.sqrt(delta) * R_over_lamC
    x = R_over_lamC
    A = (1.0 + x) * (1.0 - 1.0 / delta) * y / (y * np.cosh(y) + x * np.sinh(y))
    return 1.0 / delta + A


def solve_halo_tophat_E(A2, Vmax_kms, delta_env=1.0):
    """Full coupled radial BVP for a dwarf halo inside a finite spherical top-hat environment
    of radius R_env = lam_C(A2) and density delta_env * rho_m0 (dilaton analog of Naik+19 Model C)."""
    R200_kpc, r_s, rho_s, Phi_0, r_max = nfw_params_from_vmax(Vmax_kms, 1.0)
    rho_bg = RHO_M0_KGM3
    pref = 8.0 * np.pi * G_SI * A2 / C_SI**2
    m_bg = np.sqrt(pref * rho_bg)
    lamC_kpc = 1.0 / (m_bg * KPC_M)
    R_out = max(5.0 * R200_kpc, 6.0 * lamC_kpc)
    r_min = max(1e-3, 1e-2 * r_s)

    def rho_tot(r_kpc):
        x = np.maximum(r_kpc, 1e-5) / r_s
        rho_h = (rho_s / (x * (1.0 + x)**2)) * np.exp(-(r_kpc / (2.0 * R200_kpc))**4)
        w_env = 0.5 * (1.0 - np.tanh((r_kpc - lamC_kpc) / (0.05 * lamC_kpc)))
        return rho_h + rho_bg * (1.0 + (delta_env - 1.0) * w_env)

    y = np.linspace(np.log(r_min), np.log(R_out), 320)
    r_init = np.exp(y)
    u_g = 0.5 * (1.0 + rho_bg / rho_tot(r_init))

    def ode(yy, Y):
        rr = np.exp(yy)
        rm = rr * KPC_M
        return np.vstack([Y[1], (rm**2) * pref * (rho_tot(rr) * Y[0] - rho_bg) - Y[1]])

    def bc(Ya, Yb):
        return np.array([Ya[1], Yb[1] + (m_bg * R_out * KPC_M + 1.0) * (Yb[0] - 1.0)])

    sol = solve_bvp(ode, bc, y, np.vstack([u_g, np.gradient(u_g, y)]), tol=1e-7, max_nodes=10000)
    assert sol.success
    Y_ev = sol.sol(np.log(r_max))
    u_ev = float(Y_ev[0])
    du_dr = float(Y_ev[1]) / (r_max * KPC_M)
    gN_c2 = (Vmax_kms * 1e3)**2 / (r_max * KPC_M * C_SI**2)
    return (u_ev * du_dr) / (2.0 * A2 * gN_c2), u_ev


V_NODES = np.array([15.0, 20.0, 25.0, 31.0, 38.0, 46.0, 58.0, 72.0, 90.0, 115.0, 155.0])
_E_NODE_CACHE = {}


def get_E_nodes(A2, delta_env=1.0, c_mult=1.0, use_burkert=False):
    key = (round(float(np.log10(A2)), 5), round(float(delta_env), 5), round(float(c_mult), 3), bool(use_burkert))
    if key not in _E_NODE_CACHE:
        _E_NODE_CACHE[key] = np.array([solve_halo_dilaton_E(A2, V, delta_env, c_mult, use_burkert)[0] for V in V_NODES])
    return _E_NODE_CACHE[key]


S_PROF_GRID = np.linspace(3.40, 4.30, 91)


def btfr_beta95_from_E(gals, E_vec, use_sparc_prior=True, sig_sys=0.10):
    """Fast exact profile-likelihood 95% CL upper bound on beta_cosmo for arbitrary per-galaxy E_i."""
    if np.max(E_vec) < 1e-8:
        return np.inf
    lVf = np.array([g[3] for g in gals])
    slVf = np.array([g[4] for g in gals])
    lMb = np.array([g[5] for g in gals])
    slMb = np.array([g[6] for g in gals])

    def prof_chi2(b2):
        lV_gr = lVf - 0.5 * np.log10(1.0 + 2.0 * b2 * E_vec)
        w = 1.0 / (slMb[None, :]**2 + (S_PROF_GRID[:, None] * slVf[None, :])**2 + sig_sys**2)
        d0 = lMb[None, :] - S_PROF_GRID[:, None] * lV_gr[None, :]
        if use_sparc_prior:
            wI = 1.0 / 0.18**2
            Io = (np.sum(w * d0, axis=1) + wI * 1.99) / (np.sum(w, axis=1) + wI)
            c2 = np.sum(w * (d0 - Io[:, None])**2, axis=1) + ((S_PROF_GRID - 3.85) / 0.09)**2 + ((Io - 1.99) / 0.18)**2
        else:
            Io = np.sum(w * d0, axis=1) / np.sum(w, axis=1)
            c2 = np.sum(w * (d0 - Io[:, None])**2, axis=1)
        return float(np.min(c2))

    b2g = np.concatenate([[0.0], np.geomspace(1e-3, 1e6, 70)])
    c2s = np.array([prof_chi2(b2) for b2 in b2g])
    imin = int(np.argmin(c2s))
    targ = c2s[imin] + DCHI2_95
    hi = imin
    while hi < len(b2g) - 1 and c2s[hi] < targ:
        hi += 1
    if c2s[hi] < targ:
        return np.inf
    return float(np.sqrt(brentq(lambda x: prof_chi2(x) - targ, b2g[max(imin, hi - 1)], b2g[hi], rtol=1e-3)))


def btfr_beta_95(A2, delta_env=1.0, c_mult=1.0, use_burkert=False,
                 use_sparc_prior=True, drop_lg=False, sig_sys=0.10):
    E_nodes = get_E_nodes(A2, delta_env, c_mult, use_burkert)
    sub = [g for g in btfr_gals if (not drop_lg or g[1] >= 2.0)]
    E_gal = np.interp(np.log10([g[2] for g in sub]), np.log10(V_NODES), E_nodes)
    return btfr_beta95_from_E(sub, E_gal, use_sparc_prior=use_sparc_prior, sig_sys=sig_sys)


# 4A. Verify analytic Top-Hat factor u_TH against coupled radial BVP at A2=10^7.5, V=30 km/s
E1_30, _ = solve_halo_dilaton_E(10.0**7.5, 30.0, 1.0)
print("Top-Hat (R_env = lam_C) BVP vs Analytic u_TH(delta)^2 * E(1) check (A2=10^7.5, V=30 km/s):")
for d_chk in [0.3, 1.0, 2.0, 5.0, 10.0, 20.0]:
    E_th_bvp, _ = solve_halo_tophat_E(10.0**7.5, 30.0, d_chk)
    E_th_ana = E1_30 * u_tophat_analytic(d_chk, 1.0)**2
    rat = E_th_bvp / E_th_ana
    print(f"  delta={d_chk:4.1f}: BVP={E_th_bvp:.4e}, analytic={E_th_ana:.4e}, ratio={rat:.4f} (d_eff_TH={1/u_tophat_analytic(d_chk,1.0):.2f})")
    assert 0.95 < rat < 1.10

# 4B. Exact uniform delta_env sensitivity sweep & critical overdensity delta_crit(A2) on McGaugh-47
print("\nMcGaugh-47 Uniform Ambient-Overdensity Sensitivity & Critical delta_crit(A2):")
print(f"{'logA2':>5} | {'Loc(sph)':>8} {'Loc(mid)':>8} | {'d=0.3':>6} {'d=1.0':>6} {'d=2.0':>6} {'d=3.0':>6} {'d=5.0':>6} {'d=10':>6} | {'dcrit(s)':>8} {'dcrit(m)':>8}")
btfr_unif_table = {}
for lA in [7.00, 7.25, 7.50, 7.75, 8.00, 8.25, 8.50, 8.75]:
    A2 = 10.0**lA
    _, u_sph, _, u_mid, _, _ = mw_u_factors(A2)
    b_sph = local_beta_loc_95(A2, RHO_SPH_SUN)['best'] / u_sph
    b_mid = local_beta_loc_95(A2, RHO_MID_TOT)['best'] / u_mid
    # Exact BVP at d = 0.3, 1.0, 5.0, 10.0; exact scaling for intermediate check
    b_03 = btfr_beta_95(A2, 0.3)
    b_10 = btfr_beta_95(A2, 1.0)
    b_20 = btfr_beta_95(A2, 2.0)
    b_30 = btfr_beta_95(A2, 3.0)
    b_50 = btfr_beta_95(A2, 5.0)
    b_100 = btfr_beta_95(A2, 10.0)
    # Exact delta_crit via interpolation of exact BVP points + exact refinement
    d_grid_c = np.array([0.3, 1.0, 2.0, 3.0, 5.0, 10.0])
    b_grid_c = np.array([b_03, b_10, b_20, b_30, b_50, b_100])
    dc_sph = float(np.interp(b_sph, b_grid_c, d_grid_c)) if b_sph >= b_03 else b_sph / b_10
    dc_mid = float(np.interp(b_mid, b_grid_c, d_grid_c)) if b_mid >= b_03 else b_mid / b_10
    if 0.3 < dc_sph < 10.0:
        dc_sph = brentq(lambda d: btfr_beta_95(A2, d) - b_sph, max(0.3, 0.7 * dc_sph), min(15.0, 1.4 * dc_sph), rtol=2e-3)
    if 0.3 < dc_mid < 10.0:
        dc_mid = brentq(lambda d: btfr_beta_95(A2, d) - b_mid, max(0.3, 0.7 * dc_mid), min(15.0, 1.4 * dc_mid), rtol=2e-3)
    btfr_unif_table[lA] = (b_sph, b_mid, b_03, b_10, b_50, b_100, dc_sph, dc_mid)
    print(f"{lA:5.2f} | {b_sph:8.2f} {b_mid:8.2f} | {b_03:6.3f} {b_10:6.3f} {b_20:6.3f} {b_30:6.3f} {b_50:6.3f} {b_100:6.3f} | {dc_sph:8.2f} {dc_mid:8.2f}")

# Verify exact reproduction of Reviewer Request 2 check at A2 = 10^7.5
b_sph75_prev = local_beta_loc_95(10**7.5, RHO_SPH_SUN, mode="prev")['best'] / mw_u_factors(10**7.5)[1]
b_mid75_prev = local_beta_loc_95(10**7.5, RHO_MID_TOT, mode="prev")['best'] / mw_u_factors(10**7.5)[3]
print(f"\nReviewer Request 2 verification at A2=10^7.50:")
u_low75, u_sph75, u_hi75, u_mid75, u_fel75, u_ipm75 = mw_u_factors(10.0**7.5)
b_loc75 = local_beta_loc_95(10.0**7.5, RHO_SPH_SUN)['best']
print(f"  McGaugh-47 BTFR: d=0.3 -> {btfr_unif_table[7.5][2]:.3f}, d=1 -> {btfr_unif_table[7.5][3]:.3f}, "
      f"d=5 -> {btfr_unif_table[7.5][4]:.3f}, d=10 -> {btfr_unif_table[7.5][5]:.3f}")
print(f"  Local MW (PL95): lowMW={b_loc75/u_low75:.2f}, sph={btfr_unif_table[7.5][0]:.2f}, hiMW={b_loc75/u_hi75:.2f}, "
      f"mid={btfr_unif_table[7.5][1]:.2f}, Feleppa={b_loc75/u_fel75:.2f}, IPM={b_loc75/u_ipm75:.1f} "
      f"(prev symmetric: sph={b_sph75_prev:.2f}, mid={b_mid75_prev:.2f})")
print(f"  Critical overdensity at A2=10^7.50: delta_crit(sph)={btfr_unif_table[7.5][6]:.2f}, delta_crit(mid)={btfr_unif_table[7.5][7]:.2f}")
assert abs(btfr_unif_table[7.5][4] - 3.557) < 0.05
assert btfr_unif_table[7.5][5] > btfr_unif_table[7.5][1]

# 4C. Shared/Correlated vs Independent Per-Galaxy Bayesian Marginalization over delta_env on McGaugh-47 at A2=10^7.5
E_gal_75 = np.interp(np.log10([g[2] for g in btfr_gals]), np.log10(V_NODES), get_E_nodes(10.0**7.5, 1.0))
lVf_47 = np.array([g[3] for g in btfr_gals])
slVf_47 = np.array([g[4] for g in btfr_gals])
lMb_47 = np.array([g[5] for g in btfr_gals])
slMb_47 = np.array([g[6] for g in btfr_gals])

x_grid_m = np.concatenate([[0.0], np.geomspace(1e-5, 1e4, 300)])
c2_x_m = np.zeros_like(x_grid_m)
for ix, xval in enumerate(x_grid_m):
    lV_gr = lVf_47 - 0.5 * np.log10(1.0 + 2.0 * xval * E_gal_75)
    w = 1.0 / (slMb_47[None, :]**2 + (S_PROF_GRID[:, None] * slVf_47[None, :])**2 + 0.10**2)
    d0 = lMb_47[None, :] - S_PROF_GRID[:, None] * lV_gr[None, :]
    wI = 1.0 / 0.18**2
    Io = (np.sum(w * d0, axis=1) + wI * 1.99) / (np.sum(w, axis=1) + wI)
    c2_x_m[ix] = float(np.min(np.sum(w * (d0 - Io[:, None])**2, axis=1) + ((S_PROF_GRID - 3.85) / 0.09)**2 + ((Io - 1.99) / 0.18)**2))
c2_min_m = float(np.min(c2_x_m))


def fit_per_gal_marg(lVf_a, slVf_a, lMb_a, slMb_a, E_base, d_mat, w_mat, mode="infinite", sig_sys=0.10):
    """Exact per-galaxy Bayesian marginalization: ln L(beta) = max_{s,I} [ sum_i ln(sum_k w_{ik} L_{ik}) - prior(s,I) ]."""
    f_mat = (1.0 / d_mat**2) if mode == "infinite" else (u_tophat_analytic(d_mat, 1.0)**2)
    E_mat = E_base[:, None] * f_mat

    def neg2lnL(b2):
        lV = lVf_a[:, None] - 0.5 * np.log10(1.0 + 2.0 * b2 * E_mat)
        def obj(p):
            s, I = p
            sig2 = slMb_a**2 + (s * slVf_a)**2 + sig_sys**2
            r = lMb_a[:, None] - s * lV - I
            ll = -0.5 * (r**2) / sig2[:, None]
            m = np.max(ll, axis=1)
            lse = m + np.log(np.sum(w_mat * np.exp(ll - m[:, None]), axis=1))
            prior = 0.5 * ((s - 3.85) / 0.09)**2 + 0.5 * ((I - 1.99) / 0.18)**2
            return -2.0 * (np.sum(lse) - prior)
        return float(minimize(obj, [3.85, 1.99], method="Nelder-Mead", options={"xatol": 1e-3, "fatol": 1e-3}).fun)

    b2g = np.concatenate([[0.0], np.geomspace(1e-2, 1e4, 40)])
    vals = np.array([neg2lnL(b2) for b2 in b2g])
    imin = int(np.argmin(vals))
    targ = vals[imin] + DCHI2_95
    hi = imin
    while hi < len(b2g) - 1 and vals[hi] < targ:
        hi += 1
    if vals[hi] < targ:
        return np.inf
    return float(np.sqrt(brentq(lambda x: neg2lnL(x) - targ, b2g[max(imin, hi - 1)], b2g[hi], rtol=2e-3)))


print("\nBayesian Marginalization over Ambient Overdensity delta_env on McGaugh-47 at A2=10^7.50:")
print(f"  (Compare to local PL95 bounds: sph MW = {btfr_unif_table[7.5][0]:.2f}, mid MW = {btfr_unif_table[7.5][1]:.2f})")
print(f"  {'Prior on log10(delta_env)':42s} | {'Sh-Inf(PL/By)':>13} {'Sh-TH(PL/By)':>13} | {'Ind-Inf':>7} {'Ind-TH':>7}")
b_eval_m = np.linspace(0.0, 40.0, 801)
for pname, pkind, p1, p2 in [
    ("Void/Field N(0.00, 0.30^2) [med=1.0]",     "norm",  0.00, 0.30),
    ("SPARC dwarfs N(0.48, 0.42^2) [med=3.0]",   "norm",  0.48, 0.42),
    ("SPARC all-147 N(0.59, 0.67^2) [med=3.9]",  "norm",  0.59, 0.67),
    ("Uniform log10(d) in [-0.52, 1.00] [.3-10]","unif", -0.523, 1.00),
    ("Uniform log10(d) in [0.00, 1.30] [1-20]",  "unif",  0.00, 1.301),
]:
    if pkind == "norm":
        ld = np.linspace(p1 - 4.5 * p2, p1 + 4.5 * p2, 300)
        wp = norm.pdf(ld, loc=p1, scale=p2)
        zq = np.linspace(-4.0, 4.0, 61)
        ldq = p1 + p2 * zq
        wq = norm.pdf(zq); wq /= np.sum(wq)
    else:
        ld = np.linspace(p1, p2, 300)
        wp = np.ones_like(ld)
        ldq = np.linspace(p1, p2, 61)
        wq = np.ones_like(ldq) / len(ldq)
    wp /= np.trapezoid(wp, ld)
    dv = 10.0**ld
    sh_out = []
    for d_eff in [dv, 1.0 / u_tophat_analytic(dv, 1.0)]:
        X = (b_eval_m[:, None]**2) / (d_eff[None, :]**2)
        L_m = np.trapezoid(np.exp(-0.5 * (np.interp(X, x_grid_m, c2_x_m) - c2_min_m)) * wp[None, :], ld, axis=1)
        n2 = -2.0 * np.log(np.maximum(L_m / np.max(L_m), 1e-300))
        ic = np.where(n2 >= DCHI2_95)[0]
        b_pl = float(b_eval_m[ic[0]]) if len(ic) > 0 else np.inf
        cdf = np.cumsum(L_m); cdf /= cdf[-1]
        b_by = float(b_eval_m[np.searchsorted(cdf, 0.95)])
        sh_out.append((b_pl, b_by))
    dq_inf = np.maximum(10.0**ldq, 0.3)
    dq_th = np.maximum(10.0**ldq, 0.1)
    b_ind_inf = fit_per_gal_marg(lVf_47, slVf_47, lMb_47, slMb_47, E_gal_75,
                                 np.tile(dq_inf, (47, 1)), np.tile(wq, (47, 1)), "infinite")
    b_ind_th = fit_per_gal_marg(lVf_47, slVf_47, lMb_47, slMb_47, E_gal_75,
                                np.tile(dq_th, (47, 1)), np.tile(wq, (47, 1)), "tophat")
    print(f"  {pname:42s} | {sh_out[0][0]:5.2f}/{sh_out[0][1]:5.2f}   {sh_out[1][0]:5.2f}/{sh_out[1][1]:5.2f}   | {b_ind_inf:7.2f} {b_ind_th:7.2f}")

# 4D. Direct Per-Galaxy Desmond et al. (2018) / Naik et al. (2019) SPARC Screening Fits
print("\nDirect Observationally Anchored Desmond/Naik Per-Galaxy Phi_ext(lam_C) BTFR Fits:")
print("  (Exact top-hat mapping delta_env = 4 A2 |Phi_ext(lam_C)|/c^2; SPARC-45 = 100% measured Phi_ext;")
print("   Hybrid McGaugh-47 = 21 exact 3-pt Desmond posteriors + 26 marginalized over 17-dwarf SPARC CDF)")
print(f"{'H#':>3} {'logA2':>5} {'lamC':>5} | {'Loc(s)':>6} {'Loc(m)':>6} | {'SP45 d1':>7} {'SP45 Inf(M/+1s)':>15} {'SP45 TH(M/+1s)':>14} | {'Mc21 I(+1s)':>11} | {'Hyb47 Inf':>9} {'Hyb47 TH':>8}")
desmond_results = {}
for k in [10, 7, 6, 5, 3, 0]:
    A2 = A2_H_GRID[k]
    _, u_sph, _, u_mid, _, _ = mw_u_factors(A2)
    b_sph = local_beta_loc_95(A2, RHO_SPH_SUN)['best'] / u_sph
    b_mid = local_beta_loc_95(A2, RHO_MID_TOT)['best'] / u_mid
    En = get_E_nodes(A2, 1.0)

    # 45 gas-dominated SPARC galaxies (100% have exact published Desmond Phi_ext!)
    E_sp = np.interp(np.log10([g[2] for g in sparc_gd_gals]), np.log10(V_NODES), En)
    d_sp_m = np.array([4.0 * A2 * 10.0**g[7][k][1] for g in sparc_gd_gals])
    d_sp_hi = np.array([4.0 * A2 * 10.0**g[7][k][2] for g in sparc_gd_gals])
    b_sp_1 = btfr_beta95_from_E(sparc_gd_gals, E_sp)
    b_sp_im = btfr_beta95_from_E(sparc_gd_gals, E_sp / d_sp_m**2)
    b_sp_ih = btfr_beta95_from_E(sparc_gd_gals, E_sp / d_sp_hi**2)
    b_sp_tm = btfr_beta95_from_E(sparc_gd_gals, E_sp * u_tophat_analytic(d_sp_m, 1.0)**2)
    b_sp_th = btfr_beta95_from_E(sparc_gd_gals, E_sp * u_tophat_analytic(d_sp_hi, 1.0)**2)

    # 21 matched McGaugh-47 subset (+1s Infinite) & Hybrid McGaugh-47
    E_47 = np.interp(np.log10([g[2] for g in btfr_gals]), np.log10(V_NODES), En)
    idx21 = [i for i, g in enumerate(btfr_gals) if g[0] in MCGAUGH_DESMOND21]
    d21_hi = np.array([4.0 * A2 * 10.0**MCGAUGH_DESMOND21[btfr_gals[i][0]][k][2] for i in idx21])
    b_21_ih = btfr_beta95_from_E([btfr_gals[i] for i in idx21], E_47[idx21] / d21_hi**2)

    emp_dw = np.array([4.0 * A2 * 10.0**phi for phi in SPARC_DW17_PHI_MAP[k]])
    K_dw = len(emp_dw)
    d_hyb = np.zeros((47, K_dw))
    w_hyb = np.zeros((47, K_dw))
    for i, g in enumerate(btfr_gals):
        if g[0] in MCGAUGH_DESMOND21:
            plo, pmap, phi = MCGAUGH_DESMOND21[g[0]][k]
            d_hyb[i, 0] = 4.0 * A2 * 10.0**plo
            d_hyb[i, 1] = 4.0 * A2 * 10.0**pmap
            d_hyb[i, 2] = 4.0 * A2 * 10.0**phi
            d_hyb[i, 3:] = d_hyb[i, 1]
            w_hyb[i, 0] = 0.25; w_hyb[i, 1] = 0.50; w_hyb[i, 2] = 0.25
        else:
            d_hyb[i, :] = emp_dw
            w_hyb[i, :] = 1.0 / K_dw
    b_hyb_i = fit_per_gal_marg(lVf_47, slVf_47, lMb_47, slMb_47, E_47, d_hyb, w_hyb, "infinite")
    b_hyb_t = fit_per_gal_marg(lVf_47, slVf_47, lMb_47, slMb_47, E_47, d_hyb, w_hyb, "tophat")

    desmond_results[k] = dict(logA2=np.log10(A2), lamC=LAMC_H_MPC[k], b_sph=b_sph, b_mid=b_mid,
                              sp_d1=b_sp_1, sp_im=b_sp_im, sp_ih=b_sp_ih, sp_tm=b_sp_tm, sp_th=b_sp_th,
                              mc21_ih=b_21_ih, hyb_i=b_hyb_i, hyb_t=b_hyb_t)
    print(f"H{k:2d} {np.log10(A2):5.2f} {LAMC_H_MPC[k]:5.2f} | {b_sph:6.2f} {b_mid:6.2f} | {b_sp_1:7.2f} "
          f"{b_sp_im:6.2f}/{b_sp_ih:6.2f}   {b_sp_tm:6.2f}/{b_sp_th:6.2f} | {b_21_ih:11.2f} | {b_hyb_i:9.2f} {b_hyb_t:8.2f}")

# Canonical lambda=1 dark-energy lower bounds under each environmental model:
ks_ord = [10, 7, 6, 5, 3, 0]
lAs_H = np.array([desmond_results[k]['logA2'] for k in ks_ord])
lA_lam1_sp_ih = float(np.interp(beta_DE_lam1, [desmond_results[k]['sp_ih'] for k in [7, 6, 5, 3, 0]], lAs_H[1:]))
lA_lam1_sp_th = float(np.interp(beta_DE_lam1, [desmond_results[k]['sp_th'] for k in [7, 6, 5, 3, 0]], lAs_H[1:]))
lA_lam1_hyb_i = float(np.interp(beta_DE_lam1, [desmond_results[k]['hyb_i'] for k in [7, 6, 5, 3, 0]], lAs_H[1:]))
lA_lam1_hyb_t = float(np.interp(beta_DE_lam1, [desmond_results[k]['hyb_t'] for k in [7, 6, 5, 3, 0]], lAs_H[1:]))
A2_lam1_btfr_d1 = 10.0**brentq(lambda l: btfr_beta_95(10.0**l, 1.0) - beta_DE_lam1, 7.8, 8.3, xtol=1e-3)
print(f"\nCanonical lambda=1 dark-energy dilaton lower bound (beta_cosmo={beta_DE_lam1:.4f}):")
print(f"  Local MW baseline:                    A2 >= {A2_lam1_loc_mid:.2e} (mid) / {A2_lam1_loc_sph:.2e} (sph)")
print(f"  SPARC-45 Desmond +1s (Infinite):      A2 >= {10**lA_lam1_sp_ih:.2e} ({10**lA_lam1_sp_ih/A2_lam1_loc_mid:.2f}x mid / {10**lA_lam1_sp_ih/A2_lam1_loc_sph:.2f}x sph)")
print(f"  SPARC-45 Desmond +1s (Top-Hat lamC):  A2 >= {10**lA_lam1_sp_th:.2e} ({10**lA_lam1_sp_th/A2_lam1_loc_mid:.2f}x mid / {10**lA_lam1_sp_th/A2_lam1_loc_sph:.2f}x sph)")
print(f"  Hybrid McGaugh-47 (Infinite):         A2 >= {10**lA_lam1_hyb_i:.2e} ({10**lA_lam1_hyb_i/A2_lam1_loc_mid:.2f}x mid)")
print(f"  Hybrid McGaugh-47 (Top-Hat lamC):     A2 >= {10**lA_lam1_hyb_t:.2e} ({10**lA_lam1_hyb_t/A2_lam1_loc_mid:.2f}x mid)")
print(f"  [Idealized mean-density d=1 ref]:     A2 >= {A2_lam1_btfr_d1:.2e} (RETRACTED as unconditional bound)")

# Secondary extragalactic checks (Vikram LSB, Cepheids n=3, Desmond & Ferreira 2020, eBOSS DR16)
E_eso488_75, _ = solve_halo_dilaton_E(10.0**7.5, 88.8, 1.0)
chi_ratio_DF20 = (1.5e-4 / 32.0**2) / (1.5 * OMEGA_M0 * H0_INV_MPC**2)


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


JAIN_5 = [(0.71, 0.01, 0.78, 0.03), (1.27, 0.27, 0.97, 0.03), (1.31, 0.03, 1.38, 0.03),
          (1.49, 0.11, 1.34, 0.02), (1.80, 0.06, 2.19, 0.15)]
dds = np.array([(dc - dt) / dt for dc, _, dt, _ in JAIN_5])
sigs_j = np.array([np.sqrt((sc / dt)**2 + (dc * st / dt**2)**2 + 0.05**2) for dc, sc, dt, st in JAIN_5])
wm_j = np.sum(dds / sigs_j**2) / np.sum(1.0 / sigs_j**2)
we_j = 1.0 / np.sqrt(np.sum(1.0 / sigs_j**2))
dd_95_j5 = -wm_j + 1.96 * we_j
E_ceph_75 = cepheid_E_n3(10.0**7.5)
_, u_host_75 = solve_halo_dilaton_E(10.0**7.5, 22.0, 1.0)
b_ceph5_75 = np.sqrt(dd_95_j5 / (0.28 * 2.0 * u_host_75**2 * E_ceph_75))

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
    return float(brentq(lambda b: c2(b) - (c0 + DCHI2_95), 0.0, 200.0))


print(f"\nSecondary benchmarks at log10 A2=7.5: Vikram ESO 4880490 E={E_eso488_75:.3e}, "
      f"DF20 chi_f(R)/chi_dil={chi_ratio_DF20:.2f}, Jain+13 Cepheids b(d=1)={b_ceph5_75:.2f}, "
      f"eBOSS DR16 RSD={eboss_beta_95(10**7.5):.2f}")


# =============================================================================
# SECTION 5: RELATIVISTIC TOV NEUTRON STARS, VOISIN 2020 BENCHMARK & REQUEST 1
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 5: RELATIVISTIC TOV NEUTRON STARS & PSR J0337+1715 RECAST (REQUEST 1)")
print("=" * 78)

CGS_RHO_TO_KM2 = 1.0e9 * G_SI / C_SI**2
CGS_P_TO_KM2 = 1.0e5 * G_SI / C_SI**4
C_CGS = C_SI * 100.0
READ09_CRUST = [(6.80110e-9, 1.58425, 2.44034e7), (1.06186e-6, 1.28733, 3.78358e11),
                (5.32697e1, 0.62223, 2.62780e12), (3.99874e-8, 1.35692, None)]
READ09_EOS = {
    "WFF1": (34.031, 2.519, 3.791, 3.660),
    "SLy":  (34.384, 3.005, 2.988, 2.851),
    "AP4":  (34.269, 2.830, 3.445, 3.348),
    "MPA1": (34.495, 3.446, 3.572, 2.887),
    "H4":   (34.669, 2.909, 2.246, 2.144),
}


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
    sol = solve_ivp(rhs, [r0, 60.0], [(4.0 / 3.0) * np.pi * r0**3 * eps_c, P_c],
                    events=ev, rtol=rtol, atol=1e-13, dense_output=True)
    R_km = float(sol.t_events[0][0])
    M_km = float(sol.y_events[0][0][0])
    return sol, M_km / R_G_SUN_KM, M_km, R_km, P_c, eps_c


def solve_ns_Q(eos, sol_bg, M_km, R_km, P_c, eps_c, A2_list, rtol=1e-8):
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


eos_objs = {n: PiecewisePolytropeEOS(n) for n in ["WFF1", "SLy", "AP4", "MPA1", "H4"]}
ns_bg_cache = {}
TARGET_NS_MASSES = [1.438, 1.47, 1.492, 1.72, 1.831, 2.01]
for name, eos in eos_objs.items():
    lrs = np.linspace(14.55, 15.55, 24)
    ms = [solve_ns_bg(eos, 10.0**lr)[1] for lr in lrs]
    imax = int(np.argmax(ms))
    m_max = ms[imax]
    for M_t in TARGET_NS_MASSES:
        if M_t > m_max - 1e-4:
            continue
        ilo = max(0, int(np.searchsorted(ms[:imax + 1], M_t)) - 1)
        lr_ex = brentq(lambda lr: solve_ns_bg(eos, 10.0**lr)[1] - M_t, lrs[ilo], lrs[min(imax, ilo + 1)])
        sol_bg, _, M_km, R_km, P_c, eps_c = solve_ns_bg(eos, 10.0**lr_ex)
        rs_t = np.linspace(1e-4, R_km, 150)
        tr_min = min((eos.eps_from_P(P) - 3.0 * P) / eos.eps_from_P(P) for P in sol_bg.sol(rs_t)[1] if P > 0)
        ns_bg_cache[(name, M_t)] = (sol_bg, M_km, R_km, P_c, eps_c, tr_min, m_max)

# 5A. Direct benchmark against Voisin et al. (2020, 2005.01388) Fig. 11 (WFF1, beta_0 in [0, 10])
VOISIN20_FIG11_WFF1 = {0.0: -2.7256, 1.0: -2.7786, 2.0: -2.8089, 4.0: -2.8426, 6.0: -2.8610, 8.0: -2.8728, 10.0: -2.8808}
VOISIN20_FIG11_BSK22 = {0.0: -2.6645, 1.0: -2.7358, 2.0: -2.7752, 4.0: -2.8185, 6.0: -2.8422, 8.0: -2.8572, 10.0: -2.8675}
sol_w, Mw, Rw, Pcw, ecw, _, _ = ns_bg_cache[("WFF1", 1.438)]
b0_bench = [1e-4, 1.0, 2.0, 4.0, 6.0, 8.0, 10.0]
q_wff1_b = solve_ns_Q(eos_objs["WFF1"], sol_w, Mw, Rw, Pcw, ecw, [0.5 * b for b in b0_bench])
max_v20_diff = 0.0
print("Benchmark vs Voisin et al. (2020, 2005.01388) Fig. 11 (WFF1, signed 2-sigma -Delta < 1.397e-6):")
for b0, b0_key in zip(b0_bench, [0.0, 1.0, 2.0, 4.0, 6.0, 8.0, 10.0]):
    la_ode = np.log10(np.sqrt(1.397e-6 / (1.0 - q_wff1_b[0.5 * b0][0])))
    la_pub = VOISIN20_FIG11_WFF1[b0_key]
    max_v20_diff = max(max_v20_diff, abs(la_ode - la_pub))
    print(f"  beta_0={b0_key:4.1f} (A2={0.5*b0_key:3.1f}): ODE log10|a0|={la_ode:.4f}, Voisin20 Fig.11={la_pub:.4f}, diff={la_ode-la_pub:+.4f} dex")
assert max_v20_diff < 0.001, f"Voisin 2020 Fig. 11 WFF1 mismatch: {max_v20_diff}"

# Tolerance convergence check on AP4 1.438 M_sun at A2=10
sol_bg_c, M_c, R_c, Pc_c, ec_c, _, _ = ns_bg_cache[("AP4", 1.438)]
q_t1 = solve_ns_Q(eos_objs["AP4"], sol_bg_c, M_c, R_c, Pc_c, ec_c, [10.0], rtol=1e-7)[10.0][0]
q_t2 = solve_ns_Q(eos_objs["AP4"], sol_bg_c, M_c, R_c, Pc_c, ec_c, [10.0], rtol=1e-10)[10.0][0]
ns_conv = abs(q_t1 - q_t2) / q_t2
print(f"NS TOV+dilaton ODE convergence (AP4 1.438 M_sun, A2=10): rel_diff = {ns_conv:.2e}")
assert ns_conv < 1e-6

# Relativistic structure & trace audit
print("\nNeutron-star relativistic structure & trace T = -eps + 3P audit:")
for name in ["WFF1", "SLy", "AP4", "MPA1", "H4"]:
    for M_t in [1.438, 2.01]:
        if (name, M_t) not in ns_bg_cache:
            continue
        sol_bg, M_km, R_km, P_c, eps_c, tr_min, m_max = ns_bg_cache[(name, M_t)]
        q_chk = solve_ns_Q(eos_objs[name], sol_bg, M_km, R_km, P_c, eps_c, [1e-4, 5.0, 10.0, 30.0, 100.0, 500.0])
        s_ns = 0.5 * (1.0 - q_chk[1e-4][0])
        scals = [a for a, (_, sc) in q_chk.items() if sc]
        print(f"  {name:4s} (Mmax={m_max:.2f}) M={M_t:.3f} M_sun: R={R_km:.2f} km, min(1-3P/eps)={tr_min:+.3f}, "
              f"s_NS={s_ns:.4f}, Q(5)={q_chk[5.0][0]:.3f}, Q(30)={q_chk[30.0][0]:.3f}, scal@{scals}")

# 5B. Statistical-convention cross-walk at beta_0 = 0 (JFBD limit, A2 -> 0)
print("\nStatistical-Convention Cross-Walk at beta_0 = 0 (JFBD limit; BSk22 s_p=0.149 & MPA1 s_p=0.1567):")
print("  Explains Voisin20 Eq.32 (w_BD>140k => b_loc<1.34e-3) vs Figs.11-12 vs previous unsigned |Delta|_95:")
sp_bsk22 = 0.149
sp_mpa1 = 0.5 * (1.0 - solve_ns_Q(eos_objs["MPA1"], *ns_bg_cache[("MPA1", 1.438)][:5], [1e-4])[1e-4][0])
for label, mu_y, sig_y, unsign95 in [
    ("Archibald+18 (1807.02059)", +1.09e-6, 0.74e-6,  2.60e-6),
    ("Voisin+20 (2005.01388)",    -0.48e-6, 0.945e-6, 2.05e-6),
    ("Voisin+25 PL3 (2411.10066)",-0.97e-6, 0.781e-6, 2.29e-6),
    ("Voisin+25 Pln (2411.10066)",-0.51e-6, 0.617e-6, 1.46e-6),
]:
    y_1s = bound_onesided_95(mu_y, sig_y)
    y_2s = bound_signed_2sig(mu_y, sig_y)
    y_pl = bound_prof_like_95(mu_y, sig_y)
    y_by = bound_bayes_flat_y(mu_y, sig_y)
    y_zc = bound_zero_centered_95(sig_y)
    b_1s_bsk = np.sqrt(y_1s / (4.0 * sp_bsk22))
    w_1s_bsk = 1.0 / (4.0 * b_1s_bsk**2) - 2.0
    b_pl_mpa = np.sqrt(y_pl / (4.0 * sp_mpa1))
    b_by_mpa = np.sqrt(y_by / (4.0 * sp_mpa1))
    b_zc_mpa = np.sqrt(y_zc / (4.0 * sp_mpa1))
    b_un_mpa = np.sqrt(unsign95 / (4.0 * sp_mpa1))
    print(f"  {label:27s}: 1s95(BSk22) b<{b_1s_bsk:.3e} (w_BD>{w_1s_bsk:7.0f}) | "
          f"PL95(MPA1)={b_pl_mpa:.3e} | Bayes={b_by_mpa:.3e} | ZeroCtr={b_zc_mpa:.3e} | Unsign|D|={b_un_mpa:.3e}")

# Verify exact reproduction of Voisin20 Eq. (32) w_BD ~ 140,000
b_v20_1s = np.sqrt(bound_onesided_95(-0.48e-6, 0.945e-6) / (4.0 * sp_bsk22))
w_v20_1s = 1.0 / (4.0 * b_v20_1s**2) - 2.0
assert 135000 < w_v20_1s < 145000, f"Expected w_BD ~ 140,000, got {w_v20_1s}"

# 5C. Unified Constrained Profile Likelihood (PL95) comparison across A2 in [0.01, 300] (beta_0 in [0.02, 600])
NSWD_5 = [
    ("J0348+0432", 0.10242406, 2.4e-6,  -15.0e-15, 46.0e-15, 2.01,  0.172),
    ("J1012+5307", 0.60467272, 1.3e-6,    4.8e-15,  5.1e-15, 1.72,  0.165),
    ("J1738+0333", 0.35479074, 3.4e-7,    3.15e-15, 3.69e-15, 1.47, 0.181),
    ("J1909-3744", 1.53344947, 1.15e-7,  -1.7e-15,  7.8e-15, 1.492, 0.209),
    ("J2222-0137", 2.44576437, 3.81e-4,  -6.3e-15,  7.6e-15, 1.831, 1.3194),
]
A2_PULSAR_GRID = np.array([0.01, 0.1, 0.5, 1.0, 2.0, 3.0, 5.0, 7.5, 10.0, 15.0, 20.0, 25.0, 30.0, 50.0, 100.0])
GW170817_EOSS = ["WFF1", "SLy", "AP4", "MPA1"]
Q_NS_GRID = {}
for name in GW170817_EOSS:
    for M_t in TARGET_NS_MASSES:
        sol_bg, M_km, R_km, P_c, eps_c, _, _ = ns_bg_cache[(name, M_t)]
        Q_NS_GRID[(name, M_t)] = solve_ns_Q(eos_objs[name], sol_bg, M_km, R_km, P_c, eps_c, A2_PULSAR_GRID)

Y_V20_PL95 = bound_prof_like_95(-0.48e-6, 0.945e-6)
Y_PL3_PL95 = bound_prof_like_95(-0.97e-6, 0.781e-6)
Y_PLN_PL95 = bound_prof_like_95(-0.51e-6, 0.617e-6)
Y_PL3_ZC95 = bound_zero_centered_95(0.781e-6)
Y_PLN_ZC95 = bound_zero_centered_95(0.617e-6)


def pulsar_beta_95_at_A2(A2):
    """Unified PL95 upper bounds on beta_loc from PSR J0337+1715 (Voisin 2020, Voisin 2025 PL3 & Planet)
    and 5 NS-WD binary pulsars (Zhao 2022), taking the MOST CONSERVATIVE EOS across {WFF1, SLy, AP4, MPA1}."""
    Q_i, Q_o = Q_sphere(A2, 1.8e-5), Q_sphere(A2, 4.8e-5)
    if A2 in Q_NS_GRID[("MPA1", 1.438)]:
        q_j0337 = [Q_NS_GRID[(n, 1.438)][A2][0] for n in GW170817_EOSS]
    else:
        q_j0337 = [solve_ns_Q(eos_objs[n], *ns_bg_cache[(n, 1.438)][:5], [A2])[A2][0] for n in GW170817_EOSS]
    dQ_j = min(abs(q - Q_i) for q in q_j0337)
    b_v20 = np.sqrt(Y_V20_PL95 / (2.0 * Q_o * dQ_j))
    b_pl3 = np.sqrt(Y_PL3_PL95 / (2.0 * Q_o * dQ_j))
    b_pln = np.sqrt(Y_PLN_PL95 / (2.0 * Q_o * dQ_j))
    b_pl3_zc = np.sqrt(Y_PL3_ZC95 / (2.0 * Q_o * dQ_j))
    b_pln_zc = np.sqrt(Y_PLN_ZC95 / (2.0 * Q_o * dQ_j))

    a_s, b_s = 0.0, 0.0
    for _, Pb_d, ecc, Pxs, sigP, mp, mc in NSWD_5:
        Phi_c = 3.0e-4 if mc > 1.0 else 2.0e-5
        Q_c = Q_sphere(A2, Phi_c)
        if A2 in Q_NS_GRID[("MPA1", mp)]:
            qs = [Q_NS_GRID[(n, mp)][A2] for n in GW170817_EOSS]
        else:
            qs = [solve_ns_Q(eos_objs[n], *ns_bg_cache[(n, mp)][:5], [A2])[A2] for n in GW170817_EOSS]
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
    b_nswd = np.sqrt((-b_s + np.sqrt(b_s**2 + 4.0 * a_s * (DCHI2_95 + c2_min))) / (2.0 * a_s))
    return dict(v20=b_v20, pl3=b_pl3, pln=b_pln, pl3_zc=b_pl3_zc, pln_zc=b_pln_zc, nswd=b_nswd)


print("\nUnified PL95 Strong-Gravity Pulsars vs Solar System (Cassini + MESSENGER SEP; MPA1 conservative EOS):")
print(f"{'A2':>6} {'b0':>5} {'Regime':>9} | {'Cassini':>8} {'MESSENG':>8} {'BestSS':>8} | {'J0337 V20':>9} {'V25 PL3':>9} {'V25 Pln':>9} {'5-NSWD':>8} | {'Gn V20':>6} {'Gn PL3':>6}")
for A2 in A2_PULSAR_GRID:
    loc = local_beta_loc_95(A2, RHO_SPH_SUN)
    p = pulsar_beta_95_at_A2(A2)
    reg = "Pub.DEF" if A2 <= 5.0 else "NewExt"
    print(f"{A2:6.2f} {2*A2:5.1f} {reg:>9} | {loc['Cassini']:8.2e} {loc['MESSENGER']:8.2e} {loc['best']:8.2e} | "
          f"{p['v20']:9.2e} {p['pl3']:9.2e} {p['pln']:9.2e} {p['nswd']:8.2e} | {loc['best']/p['v20']:5.2f}x {loc['best']/p['pl3']:5.2f}x")

A2_cross_v20 = brentq(lambda a: local_beta_loc_95(a)['best'] - pulsar_beta_95_at_A2(a)['v20'], 10.0, 20.0, rtol=1e-3)
A2_cross_pl3 = brentq(lambda a: local_beta_loc_95(a)['best'] - pulsar_beta_95_at_A2(a)['pl3'], 18.0, 35.0, rtol=1e-3)
A2_cross_pln = brentq(lambda a: local_beta_loc_95(a)['best'] - pulsar_beta_95_at_A2(a)['pln'], 18.0, 35.0, rtol=1e-3)
A2_cross_pl3_zc = brentq(lambda a: local_beta_loc_95(a)['best'] - pulsar_beta_95_at_A2(a)['pl3_zc'], 8.0, 20.0, rtol=1e-3)
A2_cross_pln_zc = brentq(lambda a: local_beta_loc_95(a)['best'] - pulsar_beta_95_at_A2(a)['pln_zc'], 12.0, 25.0, rtol=1e-3)
print(f"Exact pulsar-vs-MESSENGER crossovers (unified PL95, MPA1):")
print(f"  Voisin 2020:        A2 = {A2_cross_v20:.1f} (beta_0 = {2*A2_cross_v20:.1f})")
print(f"  Voisin 2025 PL3:    A2 = {A2_cross_pl3:.1f} (beta_0 = {2*A2_cross_pl3:.1f})  [zero-centered 1.96s: A2 = {A2_cross_pl3_zc:.1f}]")
print(f"  Voisin 2025 Planet: A2 = {A2_cross_pln:.1f} (beta_0 = {2*A2_cross_pln:.1f})  [zero-centered 1.96s: A2 = {A2_cross_pln_zc:.1f}]")
assert 12.0 < A2_cross_v20 < 16.0
assert 22.0 < A2_cross_pl3 < 27.0


# =============================================================================
# SECTION 6: UNIFIED CANONICAL (V0, lambda, A2) TABLES — FIXED V0 & DE SLICE
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 6: UNIFIED CANONICAL (V0, lambda, A2) EXCLUSION TABLES (PL95)")
print("=" * 78)


def solve_lam_from_beta(beta_lim, V0_ev4, A2, rho_ev4):
    if not np.isfinite(beta_lim):
        return np.nan, np.nan
    arg = -(beta_lim**2 * rho_ev4) / (A2 * V0_ev4)
    if arg < -np.exp(-1.0):
        return np.nan, np.nan
    z0 = float(np.real(lambertw(arg, k=0)))
    lam_max = -z0 * A2 / beta_lim
    if abs(arg) < 1e-300:
        ln_y = np.log(beta_lim**2) + np.log(rho_ev4) - np.log(A2) - np.log(V0_ev4)
        zm1 = ln_y - np.log(-ln_y)
    else:
        zm1 = float(np.real(lambertw(arg, k=-1)))
    lam_min = -zm1 * A2 / beta_lim
    return lam_max, lam_min


def beta_to_lam_DE(b_lim, A2):
    if (not np.isfinite(b_lim)) or b_lim >= (A2 / (rat_01 * np.sqrt(A2))) * s_01:
        return np.inf
    return float(brentq(lambda l: dark_energy_V0(l, A2)[3] - b_lim, 1e-12, rat_01 * np.sqrt(A2)))


TABLE_LA = [-1.0, 0.0, np.log10(A2_cas_msg), 0.5, np.log10(5.0), 1.0, np.log10(A2_cross_pl3), 1.5, 4.0, 6.0,
            desmond_results[10]['logA2'], desmond_results[7]['logA2'],
            desmond_results[6]['logA2'], desmond_results[5]['logA2'],
            desmond_results[3]['logA2'], desmond_results[0]['logA2'],
            10.0, 14.0, 20.0]

# Map logA2 -> H_k index for Desmond-calibrated SPARC-45 rows
H_BY_LA = {round(desmond_results[k]['logA2'], 4): k for k in [10, 7, 6, 5, 3, 0]}

print("Table 1: Fixed V0 = 1 MeV^4 (subtract 1.000 from small-x log10(lam_max) for V0 = 10 MeV^4)")
print(f"{'logA2':>5} | {'Loc(sph) sm':>11} {'Loc(mid) sm':>11} | {'Astro sm':>11} {'Astro Probe (Env/Regime)':>28} | {'Loc lg-x':>9} {'Pls lg-x':>9}")
for lA in TABLE_LA:
    A2 = 10.0**lA
    _, u_sph, _, u_mid, _, _ = mw_u_factors(A2)
    b_ls = local_beta_loc_95(A2, RHO_SPH_SUN)['best'] / u_sph
    b_lm = local_beta_loc_95(A2, RHO_MID_TOT)['best'] / u_mid
    lm_s, lmin_s = solve_lam_from_beta(b_ls, 1.0 * MEV4_TO_EV4, A2, RHO_M0_EV4)
    lm_m, _ = solve_lam_from_beta(b_lm, 1.0 * MEV4_TO_EV4, A2, RHO_M0_EV4)
    if A2 <= 35.0:
        b_a = pulsar_beta_95_at_A2(A2)['pl3'] / u_sph
        lm_a, lmin_a = solve_lam_from_beta(b_a, 1.0 * MEV4_TO_EV4, A2, RHO_M0_EV4)
        pname = "J0337 PL3 (Pub.DEF->dil)" if A2 <= 5.01 else "J0337 PL3 (New A2>5 ext)"
    elif round(lA, 4) in H_BY_LA:
        hk = H_BY_LA[round(lA, 4)]
        b_a = desmond_results[hk]['sp_ih']  # SPARC-45 Desmond +1s conservative Infinite-medium
        lm_a, lmin_a = solve_lam_from_beta(b_a, 1.0 * MEV4_TO_EV4, A2, RHO_M0_EV4)
        pname = "SPARC-45 Desm+1s (Inf)"
    else:
        lm_a, lmin_a = np.nan, np.nan
        pname = "-"
    lg_ls = f"{np.log10(lmin_s):9.3f}" if (A2 <= 1e4 and np.isfinite(lmin_s)) else "      ---"
    lg_as = f"{np.log10(lmin_a):9.3f}" if (A2 <= 35.0 and np.isfinite(lmin_a)) else "      ---"
    ast_s = f"{np.log10(lm_a):11.3f}" if np.isfinite(lm_a) else "        ---"
    print(f"{lA:5.2f} | {np.log10(lm_s):11.3f} {np.log10(lm_m):11.3f} | {ast_s} {pname:>28} | {lg_ls} {lg_as}")

print("\nTable 2: Cosmological Dark-Energy Slice [V_eff(phi_cosmo; rho_m0) = rho_L0]")
print(f"{'logA2':>5} | {'lam_EFT(.1)':>11} | {'Loc(sph)':>10} {'Loc(mid)':>10} | {'Astro':>10} {'Probe':>24} | {'Gn(sph)':>7} {'Gn(mid)':>7}")
for lA in TABLE_LA:
    A2 = 10.0**lA
    lam_eft = rat_01 * np.sqrt(A2)
    _, u_sph, _, u_mid, _, _ = mw_u_factors(A2)
    b_ls = local_beta_loc_95(A2, RHO_SPH_SUN)['best'] / u_sph
    b_lm = local_beta_loc_95(A2, RHO_MID_TOT)['best'] / u_mid
    lam_ls = beta_to_lam_DE(b_ls, A2)
    lam_lm = beta_to_lam_DE(b_lm, A2)
    if A2 <= 35.0:
        b_a = pulsar_beta_95_at_A2(A2)['pl3'] / u_sph
        lam_a = beta_to_lam_DE(b_a, A2)
        pname = "J0337 PL3 (Pub.DEF)" if A2 <= 5.01 else "J0337 PL3 (New ext)"
    elif round(lA, 4) in H_BY_LA:
        hk = H_BY_LA[round(lA, 4)]
        b_a = desmond_results[hk]['sp_ih']
        lam_a = beta_to_lam_DE(b_a, A2)
        pname = "SPARC-45 Desm+1s(Inf)"
    else:
        lam_a = np.inf
        pname = "-"
    gs = f"{np.log10(lam_ls / lam_a):+6.2f}d" if (np.isfinite(lam_a) and np.isfinite(lam_ls)) else "    ---"
    gm = f"{np.log10(lam_lm / lam_a):+6.2f}d" if (np.isfinite(lam_a) and np.isfinite(lam_lm)) else "    ---"
    la_s = f"{lam_a:10.3e}" if np.isfinite(lam_a) else "       ---"
    print(f"{lA:5.2f} | {lam_eft:11.3e} | {lam_ls:10.3e} {lam_lm:10.3e} | {la_s} {pname:>24} | {gs} {gm}")

ELAPSED = time.perf_counter() - T_START
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {ELAPSED:.1f} s.")
print("=" * 78)
