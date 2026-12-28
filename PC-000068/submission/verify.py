#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000068 (PC-68):
"Sources and composition of the highest-energy cosmic rays"

Uses only Python stdlib, numpy, and scipy (no network access).
Reproduces every numerical table, bound, and theorem in SOLUTION.md and
asserts all key physical benchmarks and quantitative conclusions.
"""

import time
import numpy as np
from scipy import integrate, interpolate

T_START = time.time()

# ==============================================================================
# 1. PHYSICAL CONSTANTS & PLANCK 2018 COSMOLOGY (arXiv:1807.06209; Fixsen 2009)
# ==============================================================================
C_CGS = 2.99792458e10               # cm / s
HBAR_E_S = 6.582119569e-16          # eV s
HBAR_C = HBAR_E_S * C_CGS           # 1.973269804e-5 eV cm
KB_EV_K = 8.617333262e-5            # eV / K
ALPHA_EM = 1.0 / 137.035999084
R_E_CM = 2.8179403262e-13           # cm
M_E_EV = 0.51099895e6               # eV
M_P_EV = 938.27208816e6             # eV
M_U_EV = 931.49410242e6             # eV
EV_ERG = 1.602176634e-12            # erg / eV
MPC_CM = 3.0856775814913673e24      # cm / Mpc
YR_S = 365.25 * 86400.0             # s / yr
MB_CM2 = 1.0e-27                    # cm^2 / mb
E_ESU = 4.80320471257e-10           # statC
W_TO_ERG_YR = 1.0e7 * YR_S          # erg yr^-1 per W

# Planck 2018 flat LambdaCDM
H0_KM_S_MPC = 67.4
H0_S = H0_KM_S_MPC * 1.0e5 / MPC_CM
C_H0_MPC = C_CGS / H0_S / MPC_CM    # 4447.96 Mpc
OMEGA_M = 0.315
OMEGA_L = 0.685

# CMB temperature
T_CMB = 2.7255                      # K
KT_CMB = KB_EV_K * T_CMB            # 2.34865e-4 eV


def E_z(z):
    return np.sqrt(OMEGA_M * (1.0 + z) ** 3 + OMEGA_L)


# ==============================================================================
# 2. INTERGALACTIC PHOTON BACKGROUNDS: PLANCK CMB + PUBLISHED EBL (COB + CIB)
# ==============================================================================
def n_CMB_0(eps_eV):
    """Planck CMB photon density dn/depsilon [cm^-3 eV^-1] at z=0."""
    x = eps_eV / KT_CMB
    out = np.zeros_like(eps_eV, dtype=float)
    m = (x > 1e-12) & (x < 700.0)
    out[m] = (eps_eV[m] ** 2) / (np.pi ** 2 * HBAR_C ** 3 * np.expm1(x[m]))
    return out


def make_EBL_0(I_COB_nW=24.0, I_CIB_nW=30.0):
    """
    Two-peak COB (~1 um) + CIB (~100 um) EBL spectrum at z=0 normalized to
    published integrated intensities:
      COB = 24 +/- 4 nW m^-2 sr^-1, CIB = 30 +/- 10 nW m^-2 sr^-1
      (Dominguez et al. 2011; Gilmore et al. 2012; Saldana-Lopez et al. 2021).
    """
    def dilute_mbb(eps, T_K, beta_em=0.0):
        kT = KB_EV_K * T_K
        x = eps / kT
        out = np.zeros_like(eps, dtype=float)
        m = (x > 1e-12) & (x < 700.0)
        out[m] = (eps[m] ** (2.0 + beta_em)) / np.expm1(x[m])
        return out

    eps_norm = np.geomspace(1e-4, 20.0, 5000)
    n45 = np.trapezoid(eps_norm * dilute_mbb(eps_norm, 4500.0, 0.0), eps_norm)
    n15 = np.trapezoid(eps_norm * dilute_mbb(eps_norm, 1500.0, 0.0), eps_norm)
    n35 = np.trapezoid(eps_norm * dilute_mbb(eps_norm, 35.0, 1.5), eps_norm)
    n200 = np.trapezoid(eps_norm * dilute_mbb(eps_norm, 200.0, 1.0), eps_norm)
    u_COB = (4.0 * np.pi / C_CGS) * (I_COB_nW * 1e-6) / EV_ERG
    u_CIB = (4.0 * np.pi / C_CGS) * (I_CIB_nW * 1e-6) / EV_ERG

    def n_EBL(eps_eV):
        n0 = (
            u_COB
            * (
                0.65 * dilute_mbb(eps_eV, 4500.0, 0.0) / n45
                + 0.35 * dilute_mbb(eps_eV, 1500.0, 0.0) / n15
            )
            + u_CIB
            * (
                0.80 * dilute_mbb(eps_eV, 35.0, 1.5) / n35
                + 0.20 * dilute_mbb(eps_eV, 200.0, 1.0) / n200
            )
        )
        return np.where(eps_eV < 13.6, n0, 0.0)

    return n_EBL


# ==============================================================================
# 3. NUCLEAR INTERACTION CROSS-SECTIONS & ANALYTICAL-SCALING LOSS ENGINE
# ==============================================================================
# Tuple: (A, Z, eps_th_MeV, eps_GDR_MeV, Gamma_GDR_MeV, kappa_ex, dA_GDR, zeta_QD, dA_QD)
# GDR peaks follow Berman & Fultz (1975) Rev. Mod. Phys. 47, 713
# (E_m = 31.2 A^-1/3 + 20.6 A^-1/6 MeV) and experimental nuclear data;
# TRK sum rule & QD plateau follow Puget, Stecker & Bredekamp (1976) and
# Stecker & Salamon (1999) ApJ 512, 521; Khan et al. (2005) Astropart. Phys. 23, 191.
NUCLEI = {
    "p":     (1,   1,  None, None, None, None, None, None, None),
    "He4":   (4,   2,  19.8, 27.0, 10.0, 0.20, 1.00, 0.50, 2.0),
    "N14":   (14,  7,   7.55, 22.5, 6.0, 0.20, 1.20, 0.80, 2.5),
    "Si28":  (28, 14,  11.6, 20.2, 5.5, 0.20, 1.25, 0.85, 3.0),
    "Fe56":  (56, 26,  11.2, 18.4, 5.5, 0.20, 1.30, 0.90, 3.5),
    "Se80":  (80, 34,   9.9, 17.2, 5.2, 0.20, 1.35, 0.90, 3.8),
    "Te130": (130, 52,  8.4, 15.1, 4.8, 0.20, 1.40, 0.90, 4.0),
    "Pt195": (195, 78,  8.1, 13.8, 4.5, 0.20, 1.45, 0.90, 4.2),
    "Pb208": (208, 82,  7.4, 13.4, 4.1, 0.20, 1.45, 0.90, 4.2),
}


def phi_CZS92(kappa):
    """Chodorowski, Zdziarski & Sikora (1992) ApJ 400, 181 Bethe-Heitler phi(kappa)."""
    kappa = np.asarray(kappa, dtype=float)
    out = np.zeros_like(kappa)
    m1 = (kappa > 2.0) & (kappa < 25.0)
    if np.any(m1):
        km2 = kappa[m1] - 2.0
        out[m1] = (np.pi / 12.0) * (km2 ** 4) / (
            1.0
            + 0.8048 * km2
            + 0.1459 * km2 ** 2
            + 1.137e-3 * km2 ** 3
            - 3.879e-6 * km2 ** 4
        )
    m2 = kappa >= 25.0
    if np.any(m2):
        k = kappa[m2]
        lnk = np.log(k)
        out[m2] = (
            k
            * (-86.07 + 50.96 * lnk - 14.45 * lnk ** 2 + (8.0 / 3.0) * lnk ** 3)
            / (1.0 - 2.910 / k - 78.35 / k ** 2 - 1837.0 / k ** 3)
        )
    return out


def sigma_eff_pd_cm2(ep_MeV, name):
    """Mass-weighted photodisintegration cross-section sum_i (dA_i / A) sigma_i [cm^2]."""
    A, Z, eps_th, eps0, Gam, k_ex, dA_gdr, zeta_qd, dA_qd = NUCLEI[name]
    if A == 1:
        return np.zeros_like(ep_MeV)
    N = A - Z
    trk = 60.0 * (N * Z / A)  # Thomas-Reiche-Kuhn sum rule [MeV mb]
    ep = np.asarray(ep_MeV, dtype=float)
    sig_gdr_raw = np.where(
        (ep >= eps_th) & (ep <= 40.0),
        (ep ** 2 * Gam ** 2) / ((ep ** 2 - eps0 ** 2) ** 2 + ep ** 2 * Gam ** 2),
        0.0,
    )
    ep_n = np.linspace(eps_th, 40.0, 1500)
    area = np.trapezoid(
        (ep_n ** 2 * Gam ** 2) / ((ep_n ** 2 - eps0 ** 2) ** 2 + ep_n ** 2 * Gam ** 2),
        ep_n,
    )
    sig_gdr = sig_gdr_raw * ((1.0 + k_ex) * trk / area)
    sig_qd = np.where((ep >= 30.0) & (ep <= 150.0), zeta_qd * trk / 120.0, 0.0)
    return ((dA_gdr / A) * sig_gdr + (dA_qd / A) * sig_qd) * MB_CM2


def sigma_y_photopion_cm2(ep_MeV):
    """Photopion sigma(ep') * y(ep') [cm^2] calibrated to SOPHIA (Mucke+2000)."""
    ep = np.asarray(ep_MeV, dtype=float)
    out = np.zeros_like(ep)
    m = ep >= 145.0
    e = ep[m]
    sig_delta = 0.45 * (120.0 ** 2 / 4.0) / ((e - 335.0) ** 2 + (120.0 ** 2 / 4.0))
    sig_nstar = 0.14 * (250.0 ** 2 / 4.0) / ((e - 720.0) ** 2 + (250.0 ** 2 / 4.0))
    sig_cont = 0.12 * (1.0 - np.exp(-(e - 145.0) / 300.0))
    sig_tot = (sig_delta + sig_nstar + sig_cont) * np.minimum(1.0, (e - 145.0) / 40.0)
    s_GeV2 = 0.938272 ** 2 + 2.0 * 0.938272 * (e * 1e-3)
    y_2b = 0.5 * (1.0 - (0.938272 ** 2 - 0.13957 ** 2) / s_GeV2)
    y = np.where(e < 600.0, y_2b, np.minimum(0.50, y_2b + 0.12 * (1.0 - 600.0 / e)))
    out[m] = sig_tot * y * MB_CM2
    return out


def inv_lam_channels_z0(E_EeV, name, n_bg_fn, eps_max_eV=13.6):
    """Returns (inv_bh, inv_pd, inv_pi) in Mpc^-1 on photon field n_bg_fn at z=0."""
    A, Z, eps_th = NUCLEI[name][0], NUCLEI[name][1], NUCLEI[name][2]
    m_A = M_P_EV if A == 1 else A * M_U_EV
    gamma = (E_EeV * 1e18) / m_A

    inv_bh = 0.0
    eps_th_bh = M_E_EV / gamma
    if eps_th_bh < eps_max_eV:
        eps_b = np.geomspace(eps_th_bh * (1.0 + 1e-6), eps_max_eV, 1000)
        kap = 2.0 * gamma * eps_b / M_E_EV
        I_bh = np.trapezoid(n_bg_fn(eps_b) * phi_CZS92(kap) / (eps_b ** 2), eps_b)
        inv_bh = (
            ALPHA_EM
            * R_E_CM ** 2
            * Z ** 2
            * (M_E_EV / m_A)
            * (M_E_EV ** 2 / (2.0 * gamma ** 2))
            * I_bh
            * MPC_CM
        )

    eps_min_j = (eps_th * 1e6 if A > 1 else 145e6) / (2.0 * gamma)
    inv_pd, inv_pi = 0.0, 0.0
    if eps_min_j < eps_max_eV:
        eps_g = np.geomspace(eps_min_j * 0.99, eps_max_eV, 1400)
        f_g = n_bg_fn(eps_g) / (eps_g ** 2)
        trap = 0.5 * (f_g[:-1] + f_g[1:]) * np.diff(eps_g)
        J_g = np.zeros_like(eps_g)
        J_g[:-1] = np.cumsum(trap[::-1])[::-1]

        if A > 1:
            ep_MeV = np.linspace(eps_th, 150.0, 600)
            ep_eV = ep_MeV * 1e6
            sig_eff = sigma_eff_pd_cm2(ep_MeV, name)
            J_v = np.interp(ep_eV / (2.0 * gamma), eps_g, J_g, right=0.0)
            inv_pd = (np.trapezoid(ep_eV * sig_eff * J_v, ep_eV) / (2.0 * gamma ** 2)) * MPC_CM

        if 145e6 / (2.0 * gamma) < eps_max_eV:
            ep_MeV_p = np.geomspace(145.0, 50000.0, 450)
            ep_eV_p = ep_MeV_p * 1e6
            sig_y = sigma_y_photopion_cm2(ep_MeV_p) * (A ** (-0.1) if A > 1 else 1.0)
            J_vp = np.interp(ep_eV_p / (2.0 * gamma), eps_g, J_g, right=0.0)
            inv_pi = (np.trapezoid(ep_eV_p * sig_y * J_vp, ep_eV_p) / (2.0 * gamma ** 2)) * MPC_CM

    return inv_bh, inv_pd, inv_pi


LOGE_1D = np.linspace(0.0, 4.5, 226)
E_1D = 10.0 ** LOGE_1D


class LossEngine:
    """
    1D z=0 spline engine with analytical redshift scaling:
      inv_lam_CMB(E, z) = (1+z)^3 * inv_lam_CMB((1+z)E, 0)
      inv_lam_EBL(E, z) = (1+z)^(ebl_q+1) * inv_lam_EBL((1+z)E, 0)
    (ebl_q = 1 gives proper density ~ (1+z)^2 matching Gilmore+2012 for z<=1;
     ebl_q = 2 gives comoving-conserved (1+z)^3 as systematic check).
    """
    def __init__(self, I_COB=24.0, I_CIB=30.0, ebl_q=1.0, species=None):
        self.ebl_q = ebl_q
        n_ebl = make_EBL_0(I_COB, I_CIB)
        sp_list = list(NUCLEI.keys()) if species is None else species
        self.cmb_spl = {}
        self.ebl_spl = {}
        for sp in sp_list:
            c_arr = np.array([sum(inv_lam_channels_z0(e, sp, n_CMB_0, 0.05)) for e in E_1D])
            e_arr = np.array([sum(inv_lam_channels_z0(e, sp, n_ebl, 13.6)) for e in E_1D])
            self.cmb_spl[sp] = interpolate.CubicSpline(LOGE_1D, np.log10(np.maximum(c_arr, 1e-35)))
            self.ebl_spl[sp] = interpolate.CubicSpline(LOGE_1D, np.log10(np.maximum(e_arr, 1e-35)))

    def inv_lam_int(self, E_EeV, sp, z=0.0):
        le = np.clip(np.log10(np.maximum(E_EeV * (1.0 + z), 1.0)), 0.0, 4.5)
        c_val = ((1.0 + z) ** 3) * (10.0 ** float(self.cmb_spl[sp](le)))
        e_val = ((1.0 + z) ** (self.ebl_q + 1.0)) * (10.0 ** float(self.ebl_spl[sp](le)))
        return c_val + e_val

    def lam_tot_z0(self, E_EeV, sp):
        return 1.0 / (1.0 / C_H0_MPC + self.inv_lam_int(E_EeV, sp, 0.0))


# ==============================================================================
# 4. COSMOLOGICAL BACKTRACKING & AUGER SPECTRUM (arXiv:2008.06486)
# ==============================================================================
J0_AUGER = 1.315e-18              # km^-2 sr^-1 yr^-1 eV^-1 at E0 = 10^18.5 eV
E0_AUGER = (10.0 ** 18.5) / 1e18  # 3.162278 EeV
W_AUGER = 0.05


def J_auger_km2(E_EeV):
    """Pierre Auger 2020 spectrum (PRD 102, 062005, Table III, arXiv:2008.06486)."""
    x = np.asarray(E_EeV, dtype=float)
    return (
        J0_AUGER
        * (x / E0_AUGER) ** (-3.29)
        * (1.0 + (x / 5.0) ** (1.0 / W_AUGER)) ** ((3.29 - 2.51) * W_AUGER)
        * (1.0 + (x / 13.0) ** (1.0 / W_AUGER)) ** ((2.51 - 3.05) * W_AUGER)
        * (1.0 + (x / 46.0) ** (1.0 / W_AUGER)) ** ((3.05 - 5.10) * W_AUGER)
    )


def propagate_E(E0_EeV, sp, gamma_inj, R_cut_EV, m_evol=0.0, p_cut=1.0, eng=None, z_max=2.0, nz=250):
    """
    Coupled RK4 integration of dE/dz and variational Jacobian J(z)=dE(z)/dE0.
    Returns (flux_norm, D_mean_Mpc, D_50_Mpc, f_10Mpc).
    """
    Z = NUCLEI[sp][1]
    E_cut = Z * R_cut_EV

    def f_and_df(z, E):
        if E > 1e4:
            return 1e7, 0.0
        inv_int = eng.inv_lam_int(E, sp, z)
        pref = 1.0 / (1.0 + z)
        fac = C_H0_MPC / E_z(z)
        f = pref * E * (1.0 + fac * inv_int)
        dE = 0.005 * E
        inv_p = eng.inv_lam_int(E + dE, sp, z)
        inv_m = eng.inv_lam_int(max(1.0, E - dE), sp, z)
        dinv = (inv_p - inv_m) / (E + dE - max(1.0, E - dE))
        df = pref * (1.0 + fac * (inv_int + E * dinv))
        return f, df

    z_grid = np.concatenate([[0.0], np.geomspace(1e-4, z_max, nz)])
    E_arr = np.zeros_like(z_grid)
    J_arr = np.zeros_like(z_grid)
    E_arr[0] = E0_EeV
    J_arr[0] = 1.0
    for i in range(len(z_grid) - 1):
        z0, z1 = z_grid[i], z_grid[i + 1]
        dz = z1 - z0
        zm = 0.5 * (z0 + z1)
        E, J = E_arr[i], J_arr[i]
        if E > 1e4:
            E_arr[i + 1] = 1.5e4
            J_arr[i + 1] = 0.0
            continue
        k1E, df1 = f_and_df(z0, E)
        k1J = df1 * J
        k2E, df2 = f_and_df(zm, E + 0.5 * dz * k1E)
        k2J = df2 * (J + 0.5 * dz * k1J)
        k3E, df3 = f_and_df(zm, E + 0.5 * dz * k2E)
        k3J = df3 * (J + 0.5 * dz * k2J)
        k4E, df4 = f_and_df(z1, E + dz * k3E)
        k4J = df4 * (J + dz * k3J)
        E_arr[i + 1] = E + (dz / 6.0) * (k1E + 2 * k2E + 2 * k3E + k4E)
        J_arr[i + 1] = J + (dz / 6.0) * (k1J + 2 * k2J + 2 * k3J + k4J)

    arg = np.minimum(700.0, (E_arr / E_cut) ** p_cut)
    Q_vals = np.where(E_arr < 1e4, (E_arr ** (-gamma_inj)) * np.exp(-arg), 0.0)
    W_z = ((1.0 + z_grid) ** (m_evol - 1.0) / E_z(z_grid)) * Q_vals * J_arr
    inv_Ez = C_H0_MPC / E_z(z_grid)
    d_c = np.zeros_like(z_grid)
    d_c[1:] = np.cumsum(0.5 * (inv_Ez[:-1] + inv_Ez[1:]) * np.diff(z_grid))

    norm = np.trapezoid(W_z, z_grid)
    if norm <= 1e-300:
        return 0.0, np.nan, np.nan, 0.0
    D_mean = np.trapezoid(W_z * d_c, z_grid) / norm
    cdf = np.zeros_like(z_grid)
    cdf[1:] = np.cumsum(0.5 * (W_z[:-1] + W_z[1:]) * np.diff(z_grid)) / norm
    D_50 = np.interp(0.5, cdf, d_c)
    f_10 = np.interp(10.0, d_c, cdf)
    return norm, D_mean, D_50, f_10


# ==============================================================================
# 5. RUN BENCHMARKS & ALL THREE VERIFICATION PILLARS
# ==============================================================================
print("=" * 90)
print("PC-000068 VERIFICATION SUITE: MULTI-OBSERVABLE UHECR SOURCE & COMPOSITION BOUNDS")
print("=" * 90)

# --- Benchmark checks ---
eps_cmb = np.geomspace(1e-8, 0.1, 4000)
n_cmb_tot = np.trapezoid(n_CMB_0(eps_cmb), eps_cmb)
u_cmb_tot = np.trapezoid(eps_cmb * n_CMB_0(eps_cmb), eps_cmb)
phi_l = float(phi_CZS92(24.9999))
phi_r = float(phi_CZS92(25.0001))
bh_p25_inv = inv_lam_channels_z0(25.0, "p", n_CMB_0, 0.05)[0]
bh_p25_Mpc = 1.0 / bh_p25_inv

# Auger spectrum benchmark against published event counts
E_25 = np.geomspace(2.5, 1000.0, 4000)
N_auger_2020 = np.trapezoid(J_auger_km2(E_25) * 1e18, E_25) * 60400.0
E_32 = np.geomspace(32.0, 1000.0, 4000)
N_auger_32 = np.trapezoid(J_auger_km2(E_32) * 1e18, E_32) * 122000.0
E_40 = np.geomspace(40.0, 1000.0, 4000)
E_100 = np.geomspace(100.0, 1000.0, 4000)
I40_obs = np.trapezoid(J_auger_km2(E_40) * 1e18, E_40)
I100_obs = np.trapezoid(J_auger_km2(E_100) * 1e18, E_100)
ratio_100_40_obs = I100_obs / I40_obs

print("\n[0] PHYSICAL & OBSERVATIONAL BENCHMARKS")
print(f"  CMB density = {n_cmb_tot:.2f} cm^-3 (analytical 410.73), u_CMB = {u_cmb_tot:.4f} eV/cm^3 (analytical 0.2606)")
print(f"  CZS92 phi(25-) = {phi_l:.2f}, phi(25+) = {phi_r:.2f} (continuity diff {abs(phi_r-phi_l)/phi_l*100:.2f}%)")
print(f"  Proton CMB Bethe-Heitler min loss length (25 EeV) = {bh_p25_Mpc:.1f} Mpc (Blumenthal/BGG06: ~1200 Mpc)")
print(f"  Auger 2020 spectrum check: N(>2.5 EeV, 60400 km^2 sr yr) = {N_auger_2020:.0f} (obs ~215,030)")
print(f"  Auger Ph1  spectrum check: N(>32 EeV, 122000 km^2 sr yr) = {N_auger_32:.0f} (obs 2,635)")
print(f"  Auger I(>40 EeV) = {I40_obs:.4e} km^-2 sr^-1 yr^-1 | I(>100)/I(>40) = {ratio_100_40_obs*100:.3f}%")

assert abs(n_cmb_tot - 410.73) < 0.5
assert abs(u_cmb_tot - 0.2606) < 0.002
assert abs(phi_r - phi_l) / phi_l < 0.003
assert 1100.0 < bh_p25_Mpc < 1300.0
assert 0.90 < N_auger_2020 / 215030.0 < 1.05
assert 0.90 < N_auger_32 / 2635.0 < 1.05

# Build loss engines (fiducial q=1, comoving-constant EBL q=2, low EBL, high EBL)
ENG_FID = LossEngine(24.0, 30.0, ebl_q=1.0)
ENG_FID_Q2 = LossEngine(24.0, 30.0, ebl_q=2.0, species=["N14", "Si28", "Fe56", "Te130"])
ENG_LOW = LossEngine(20.0, 20.0, ebl_q=1.0, species=["N14", "Si28", "Fe56", "Te130"])
ENG_HIGH = LossEngine(28.0, 40.0, ebl_q=1.0, species=["N14", "Si28", "Fe56", "Te130"])

print("\n[1] z=0 ENERGY-LOSS LENGTHS lambda_tot(E, A, Z) [Mpc] (Fiducial CMB+EBL)")
sp_tab = ["p", "He4", "N14", "Si28", "Fe56", "Se80", "Te130", "Pt195", "Pb208"]
print(f"  {'E(EeV)':>6s} | " + " | ".join(f"{s:>6s}" for s in sp_tab))
for E in [10.0, 12.0, 32.0, 40.0, 50.0, 100.0, 244.0, 320.0]:
    row = [ENG_FID.lam_tot_z0(E, s) for s in sp_tab]
    print(f"  {E:6.1f} | " + " | ".join(f"{v:6.1f}" for v in row))

# Verify key propagation benchmarks
assert ENG_FID.lam_tot_z0(40.0, "Fe56") > 650.0
assert ENG_FID.lam_tot_z0(244.0, "Te130") > 5.0 * ENG_FID.lam_tot_z0(244.0, "Fe56")
assert ENG_FID.lam_tot_z0(32.0, "Fe56") > ENG_FID.lam_tot_z0(12.0, "N14")

# ==============================================================================
# PILLAR 1: HEAVY-METAL RIGIDITY-LORENTZ INVERSION & DIPOLE-LEVERAGE THEOREM
# ==============================================================================
print("\n" + "=" * 90)
print("[2] PILLAR 1: RIGIDITY-LORENTZ INVERSION & AUGER 19-YR DIPOLE SCALING (arXiv:2408.05292)")
print("=" * 90)
# Flux-weighted mean energies of Auger's 4 dipole bins (4-8, 8-16, 16-32, >=32 EeV)
bins_auger = [(4.0, 8.0), (8.0, 16.0), (16.0, 32.0), (32.0, 300.0)]
E_means = []
for lo, hi in bins_auger:
    eg = np.geomspace(lo, hi, 1000)
    E_means.append(np.trapezoid(eg * J_auger_km2(eg), eg) / np.trapezoid(J_auger_km2(eg), eg))
E1_bin, E2_bin = E_means[1], E_means[3]  # 10.82 EeV (8-16), 44.87 EeV (>=32)
print(f"  Auger dipole bin flux-weighted means: 4-8 -> {E_means[0]:.2f}, 8-16 -> {E_means[1]:.2f}, "
      f"16-32 -> {E_means[2]:.2f}, >=32 -> {E_means[3]:.2f} EeV")

# Kinematic inversion ratios: N14 (Z=7, A=14) at 12 EeV vs Fe56 (Z=26, A=56) at 32 & 40 EeV
R_N12 = 12.0 / 7.0
R_Fe32 = 32.0 / 26.0
R_Fe40 = 40.0 / 26.0
Gam_N12 = 12.0e18 / (14 * M_U_EV)
Gam_Fe32 = 32.0e18 / (56 * M_U_EV)
Gam_Fe40 = 40.0e18 / (56 * M_U_EV)
print(f"  Kinematic inversion N14(12) -> Fe56(32): R = {R_N12:.3f} -> {R_Fe32:.3f} EV ({(R_Fe32/R_N12-1)*100:+.1f}%), "
      f"Gamma = {Gam_N12:.2e} -> {Gam_Fe32:.2e} ({(Gam_Fe32/Gam_N12-1)*100:+.1f}%)")
print(f"  Kinematic inversion N14(12) -> Fe56(40): R = {R_N12:.3f} -> {R_Fe40:.3f} EV ({(R_Fe40/R_N12-1)*100:+.1f}%), "
      f"Gamma = {Gam_N12:.2e} -> {Gam_Fe40:.2e} ({(Gam_Fe40/Gam_N12-1)*100:+.1f}%)")
assert R_Fe32 < R_N12 and R_Fe40 < R_N12
assert Gam_Fe32 < Gam_N12 and Gam_Fe40 < Gam_N12

# Systematic 14-model sweep for Heavy-Metal R_cut = 10^18.2 V = 1.5849 EV
R_HM = 10.0 ** 0.2  # 1.584893 EV
BETA_OBS, BETA_ERR = 0.97, 0.21

sweep_configs = [
    ("g=-2, p=1, m= 0, EBL=fid(q=1)", -2.0, 1.0,  0.0, ENG_FID),
    ("g=-1, p=1, m=-3, EBL=fid(q=1)", -1.0, 1.0, -3.0, ENG_FID),
    ("g=-1, p=1, m= 0, EBL=fid(q=1)", -1.0, 1.0,  0.0, ENG_FID),
    ("g=-1, p=1, m= 0, EBL=fid(q=2)", -1.0, 1.0,  0.0, ENG_FID_Q2),
    ("g=-1, p=1, m= 0, EBL=low(q=1)", -1.0, 1.0,  0.0, ENG_LOW),
    ("g=-1, p=1, m= 0, EBL=hi (q=1)", -1.0, 1.0,  0.0, ENG_HIGH),
    ("g=-1, p=1, m=+3, EBL=fid(q=1)", -1.0, 1.0,  3.0, ENG_FID),
    ("g=-1, p=2, m= 0, EBL=fid(q=1)", -1.0, 2.0,  0.0, ENG_FID),
    ("g= 0, p=1, m= 0, EBL=fid(q=1)",  0.0, 1.0,  0.0, ENG_FID),
    ("g=+1, p=1, m=-3, EBL=fid(q=1)",  1.0, 1.0, -3.0, ENG_FID),
    ("g=+1, p=1, m= 0, EBL=fid(q=1)",  1.0, 1.0,  0.0, ENG_FID),
    ("g=+1, p=1, m=+3, EBL=fid(q=1)",  1.0, 1.0,  3.0, ENG_FID),
    ("g=+1, p=2, m= 0, EBL=fid(q=1)",  1.0, 2.0,  0.0, ENG_FID),
    ("g=+2, p=1, m= 0, EBL=fid(q=1)",  2.0, 1.0,  0.0, ENG_FID),
]

print("\n  Systematic Heavy-Metal Sweep (R_cut = 10^18.2 V = 1.585 EV):")
print(f"  {'Model':30s} | {'DN(12)':>6s} {'DFe(32)':>7s} {'DFe(40)':>7s} {'DFe(45)':>7s} | "
      f"{'b_max(12->40)':>13s} {'sig':>5s} | {'b_max(11->45)':>13s} {'sig':>5s} | {'f10(40)':>7s}")
max_beta_12_40 = -10.0
max_beta_11_45 = -10.0
min_sig_12_40 = 1e9
min_sig_11_45 = 1e9
for lbl, gam, p_cut, m_ev, eng in sweep_configs:
    _, dN11, _, _ = propagate_E(E1_bin, "N14", gam, R_HM, m_ev, p_cut, eng)
    _, dN12, _, _ = propagate_E(12.0, "N14", gam, R_HM, m_ev, p_cut, eng)
    _, dFe32, _, _ = propagate_E(32.0, "Fe56", gam, R_HM, m_ev, p_cut, eng)
    _, dFe40, _, f10_40 = propagate_E(40.0, "Fe56", gam, R_HM, m_ev, p_cut, eng)
    _, dFe45, _, _ = propagate_E(E2_bin, "Fe56", gam, R_HM, m_ev, p_cut, eng)
    assert dFe32 > dN12, f"Expected horizon expansion at 32 EeV for {lbl}"
    b_12_40 = np.log(dN12 / dFe40) / np.log(40.0 / 12.0)
    b_11_45 = np.log(dN11 / dFe45) / np.log(E2_bin / E1_bin)
    sig_40 = (BETA_OBS - b_12_40) / BETA_ERR
    sig_45 = (BETA_OBS - b_11_45) / BETA_ERR
    max_beta_12_40 = max(max_beta_12_40, b_12_40)
    max_beta_11_45 = max(max_beta_11_45, b_11_45)
    min_sig_12_40 = min(min_sig_12_40, sig_40)
    min_sig_11_45 = min(min_sig_11_45, sig_45)
    print(f"  {lbl:30s} | {dN12:6.1f} {dFe32:7.1f} {dFe40:7.1f} {dFe45:7.1f} | "
          f"{b_12_40:13.3f} {sig_40:4.2f}s | {b_11_45:13.3f} {sig_45:4.2f}s | {f10_40*100:6.2f}%")

print(f"\n  SUMMARY (Pure Fe, alpha <= 1.0, all 14 models):")
print(f"    12 -> 40 EeV: beta_max <= {max_beta_12_40:.3f} (tension >= {min_sig_12_40:.2f} sigma)")
print(f"    10.8 -> 44.9 EeV (Auger bin means): beta_max <= {max_beta_11_45:.3f} (tension >= {min_sig_11_45:.2f} sigma)")
assert max_beta_12_40 < 0.25 and min_sig_12_40 > 3.4
assert max_beta_11_45 < 0.40 and min_sig_11_45 > 2.7

# --- Pillar 1B: Sub-dominant CNO / Si Dipole-Leverage Effect & AugerPrime Prediction ---
print("\n  Pillar 1B: Minimum Non-Fe Residual Fraction at <E>=44.87 EeV to Reach 2-sigma (beta>=0.55) / 1-sigma (beta>=0.76)")
_, dN_11, _, _ = propagate_E(E1_bin, "N14", -1.0, 4.0, 0.0, 1.0, ENG_FID)
_, dN_45, _, _ = propagate_E(E2_bin, "N14", -1.0, 4.0, 0.0, 1.0, ENG_FID)
_, dSi_45, _, _ = propagate_E(E2_bin, "Si28", -1.0, 4.0, 0.0, 1.0, ENG_FID)
_, dFe_45, _, _ = propagate_E(E2_bin, "Fe56", -1.0, 4.0, 0.0, 1.0, ENG_FID)
_, dN_11_hm, _, _ = propagate_E(E1_bin, "N14", -1.0, R_HM, 0.0, 1.0, ENG_FID)
_, dN_45_hm, _, _ = propagate_E(E2_bin, "N14", -1.0, R_HM, 0.0, 1.0, ENG_FID)
_, dFe_45_hm, _, _ = propagate_E(E2_bin, "Fe56", -1.0, R_HM, 0.0, 1.0, ENG_FID)

R_N11_b = E1_bin / 7.0
R_N45_b = E2_bin / 7.0
R_Si45_b = E2_bin / 14.0
R_Fe45_b = E2_bin / 26.0
print(f"    Flux-weighted horizons at <E>=44.87 EeV: HM(1.585 EV) D_N={dN_45_hm:.1f}, D_Fe={dFe_45_hm:.1f} Mpc | "
      f"Std(4.0 EV) D_N={dN_45:.1f}, D_Si={dSi_45:.1f}, D_Fe={dFe_45:.1f} Mpc")

for lbl_r, dN1, dN2, dSi2, dFe2 in [
    ("R_cut=1.585 EV (HM)", dN_11_hm, dN_45_hm, None, dFe_45_hm),
    ("R_cut=4.000 EV (Std)", dN_11, dN_45, dSi_45, dFe_45),
]:
    for alpha_lss, gmf_p in [(1.0, 0.0), (0.8, 0.0), (0.8, 0.4)]:
        d1 = (dN1 ** (-alpha_lss)) * (R_N11_b ** gmf_p)
        c_N = (dN2 ** (-alpha_lss)) * (R_N45_b ** gmf_p)
        c_Fe = (dFe2 ** (-alpha_lss)) * (R_Fe45_b ** gmf_p)
        # Solve (1 - f) c_Fe + f c_N = d1 * (E2/E1)^beta_target
        f_N_2s = (d1 * (E2_bin / E1_bin) ** 0.55 - c_Fe) / (c_N - c_Fe)
        f_N_1s = (d1 * (E2_bin / E1_bin) ** 0.76 - c_Fe) / (c_N - c_Fe)
        ratio_d_N_Fe = c_N / c_Fe
        line = (f"    {lbl_r:20s} (a={alpha_lss:.1f}, g_GMF={gmf_p:.1f}): "
                f"f_CNO(2s)>={f_N_2s*100:4.1f}%, f_CNO(1s)>={f_N_1s*100:4.1f}%, "
                f"AugerPrime d_CNO/d_Fe = {ratio_d_N_Fe:5.1f}x")
        if dSi2 is not None:
            c_Si = (dSi2 ** (-alpha_lss)) * (R_Si45_b ** gmf_p)
            f_Si_2s = (d1 * (E2_bin / E1_bin) ** 0.55 - c_Fe) / (c_Si - c_Fe)
            line += f" | (if no CNO: f_Si(2s)>={f_Si_2s*100:4.1f}%)"
        print(line)

# Xmax fluctuation check for 10% N14 + 90% Fe56 (Matthews-Heitler superposition, D10 = 58 g/cm^2)
D10_const = 58.0
dX_N_Fe = D10_const * np.log10(56.0 / 14.0)
sig_Fe, sig_N, sig_Si = 22.0, 30.0, 26.0
sig_mix_10N = np.sqrt(0.90 * sig_Fe ** 2 + 0.10 * sig_N ** 2 + 0.10 * 0.90 * dX_N_Fe ** 2)
dX_Si_Fe = D10_const * np.log10(56.0 / 28.0)
sig_mix_50Si = np.sqrt(0.50 * sig_Fe ** 2 + 0.50 * sig_Si ** 2 + 0.25 * dX_Si_Fe ** 2)
print(f"  sigma(X_max) broadening check: pure Fe = {sig_Fe:.1f} g/cm^2 -> "
      f"10% N + 90% Fe = {sig_mix_10N:.1f} g/cm^2 | 50% Si + 50% Fe = {sig_mix_50Si:.1f} g/cm^2")
assert 24.0 < sig_mix_10N < 27.0

# Super-100 EeV integral flux ratio check for Heavy-Metal R_cut = 1.585 EV
E_hi_grid = np.geomspace(40.0, 350.0, 40)
fl_hm_p1 = np.array([propagate_E(e, "Fe56", -1.0, R_HM, 0.0, 1.0, ENG_FID, 1.5, 150)[0] for e in E_hi_grid])
fl_hm_p2 = np.array([propagate_E(e, "Fe56", -1.0, R_HM, 0.0, 2.0, ENG_FID, 1.5, 150)[0] for e in E_hi_grid])
def ratio_100_40(E_g, fl_g):
    f_int = interpolate.interp1d(np.log(E_g), np.log(np.maximum(fl_g, 1e-300)))
    e40 = np.geomspace(40.0, 350.0, 400)
    e100 = np.geomspace(100.0, 350.0, 400)
    return np.trapezoid(np.exp(f_int(np.log(e100))), e100) / np.trapezoid(np.exp(f_int(np.log(e40))), e40)
r_hm_p1 = ratio_100_40(E_hi_grid, fl_hm_p1)
r_hm_p2 = ratio_100_40(E_hi_grid, fl_hm_p2)
print(f"  Super-100 EeV ratio I(>100)/I(>40): Auger obs = {ratio_100_40_obs*100:.2f}% | "
      f"HM-Fe(p=1, g=-1) = {r_hm_p1*100:.2f}% | HM-Fe(p=2, g=-1) = {r_hm_p2*100:.3f}% "
      f"({ratio_100_40_obs/r_hm_p2:.1f}x deficit!)")
assert ratio_100_40_obs / r_hm_p2 > 20.0

# ==============================================================================
# PILLAR 2: PROPAGATED EMISSIVITY, GWTC-4.0 BNS ENERGETICS & EGMF VISE
# ==============================================================================
print("\n" + "=" * 90)
print("[3] PILLAR 2: AUGER PROPAGATED EMISSIVITY & LVK GWTC-4.0 BNS ENERGETICS (arXiv:2508.18083)")
print("=" * 90)

CONV_ERG_MPC3_YR = EV_ERG * (MPC_CM ** 3) * YR_S

def comp_std(E):
    if E < 10.0:    return {"He4": 0.40, "N14": 0.50, "Si28": 0.10}
    elif E < 25.0:  return {"N14": 0.60, "Si28": 0.30, "Fe56": 0.10}
    elif E < 60.0:  return {"N14": 0.20, "Si28": 0.45, "Fe56": 0.35}
    else:           return {"Si28": 0.30, "Fe56": 0.70}

def comp_hm(E):
    if E < 13.0:    return {"He4": 0.30, "N14": 0.60, "Fe56": 0.10}
    elif E < 35.0:  return {"N14": 0.35, "Fe56": 0.65}
    else:           return {"Fe56": 1.00}

def comp_bns(E):
    if E < 13.0:    return {"p": 0.30, "He4": 0.20, "N14": 0.35, "Fe56": 0.10, "Se80": 0.05}
    elif E < 40.0:  return {"p": 0.15, "N14": 0.35, "Si28": 0.30, "Fe56": 0.13, "Se80": 0.07}
    elif E < 100.0: return {"Si28": 0.20, "Fe56": 0.60, "Se80": 0.20}
    else:           return {"Fe56": 0.40, "Te130": 0.60}

def compute_emissivity(E_min, comp_fn, eng=ENG_FID):
    E_g = np.geomspace(E_min, 500.0, 300)
    J_cgs = J_auger_km2(E_g) / (1e10 * YR_S)
    n_cgs = (4.0 * np.pi / C_CGS) * J_cgs
    b_eff = np.zeros_like(E_g)
    for k, E in enumerate(E_g):
        inv_l = sum(w * (1.0 / C_H0_MPC + eng.inv_lam_int(E, sp, 0.0)) for sp, w in comp_fn(E).items())
        b_eff[k] = C_CGS * (E * 1e18) * (inv_l / MPC_CM)
    bnd = (E_g[0] * 1e18) * b_eff[0] * n_cgs[0]
    vol = np.trapezoid(b_eff * n_cgs * 1e18, E_g)
    # Adiabatic floor (pure-Hubble lower bound, zero photon losses)
    b_ad = H0_S * (E_g * 1e18)
    ad_tot = (E_g[0] * 1e18) * b_ad[0] * n_cgs[0] + np.trapezoid(b_ad * n_cgs * 1e18, E_g)
    return (bnd + vol) * CONV_ERG_MPC3_YR, ad_tot * CONV_ERG_MPC3_YR

# Verify integration-by-parts identity for pure adiabatic power law n(E) = E^-3 -> (g-1)/(g-2) = 2.0
E_test = np.geomspace(5.0, 1e5, 5000)
n_test = E_test ** (-3.0)
lhs = E_test[0] ** 2 * n_test[0] + np.trapezoid(E_test * n_test, E_test)
rhs = 2.0 * (E_test[0] ** 2 * n_test[0])
assert abs(lhs / rhs - 1.0) < 1e-3

# Cosmological evolution reduction factor xi_z(m) = J(m) / J(m=0)
xi_N10_15 = propagate_E(10.0, "N14", -1.0, 4.0, 1.5, 1.0, ENG_FID)[0] / propagate_E(10.0, "N14", -1.0, 4.0, 0.0, 1.0, ENG_FID)[0]
xi_N10_30 = propagate_E(10.0, "N14", -1.0, 4.0, 3.0, 1.0, ENG_FID)[0] / propagate_E(10.0, "N14", -1.0, 4.0, 0.0, 1.0, ENG_FID)[0]
xi_Te100_15 = propagate_E(100.0, "Te130", -1.0, 7.2, 1.5, 1.0, ENG_FID)[0] / propagate_E(100.0, "Te130", -1.0, 7.2, 0.0, 1.0, ENG_FID)[0]
print(f"  Cosmological evolution factor xi_z: N14(10 EeV, m=1.5)={xi_N10_15:.3f}, (m=3.0)={xi_N10_30:.3f} | "
      f"Te130(100 EeV, m=1.5)={xi_Te100_15:.3f}")

print("\n  Local emissivity eps_dot(>=E_min) [10^44 erg Mpc^-3 yr^-1] (m=0):")
eps_table = {}
for E_min in [5.0, 10.0, 40.0, 100.0]:
    e_std, e_ad = compute_emissivity(E_min, comp_std)
    e_hm, _ = compute_emissivity(E_min, comp_hm)
    e_bns, _ = compute_emissivity(E_min, comp_bns)
    e_te, _ = compute_emissivity(E_min, lambda E: {"Te130": 1.0})
    eps_table[E_min] = (e_std, e_hm, e_bns, e_te, e_ad)
    print(f"    E >= {E_min:5.1f} EeV: Std={e_std/1e44:.3f} | HM={e_hm/1e44:.3f} | BNS-mix={e_bns/1e44:.3f} | "
          f"Pure Te130={e_te/1e44:.4f} | Adiabatic floor={e_ad/1e44:.4f}")

# GWTC-4.0 (arXiv:2508.18083): R_BNS in [7.6, 250] Gpc^-3 yr^-1 (geom mid 43.6), R_NSBH in [9.1, 84]
R_BNS_LO, R_BNS_MID, R_BNS_HI = 7.6, np.sqrt(7.6 * 250.0), 250.0
eps_bns_5_m15 = eps_table[5.0][2] / xi_N10_15       # Conservative: >=5 EeV only, m=1.5 BNS evolution
eps_auger_17_m15 = 5.15e44 / xi_N10_15              # Auger 1612.07155 combined-fit total, m=1.5
eps_te_100_m15 = eps_table[100.0][3] / xi_Te100_15  # >=100 EeV ultra-heavy Te130, m=1.5

print("\n  GWTC-4.0 BNS Energetics Confrontation (R_BNS in [7.6, 250] Gpc^-3 yr^-1, m=1.5):")
for lbl, eps_val in [
    ("Full UHECR >=5 EeV (BNS-mix, m=1.5)", eps_bns_5_m15),
    ("Auger 1612.07155 total (5.15e44/xi)", eps_auger_17_m15),
    ("Adiabatic floor >=5 EeV (m=0)      ", eps_table[5.0][4]),
    ("Ultra-heavy Te130 >=100 EeV (m=1.5)", eps_te_100_m15),
]:
    E_hi = eps_val * 1e9 / R_BNS_HI
    E_mid = eps_val * 1e9 / R_BNS_MID
    E_lo = eps_val * 1e9 / R_BNS_LO
    print(f"    {lbl}: E_UHECR = [{E_hi:.2e} (R=250) | {E_mid:.2e} (R=43.6) | {E_lo:.2e} (R=7.6)] erg/merger")

# Maximum BNS flux fractions under GWTC-4.0 + GW170817 calorimetric budgets:
#   - Collimated sGRB jet: E_jet <= 1e50 erg (Mooley+2018; Ghirlanda+2019), eps_CR <= 0.3
#   - Kilonova bulk ejecta: E_kin <= 2e51 erg (Kasen+2017; Villar+2017), eps_CR <= 0.1
f_jet_max_5 = (R_BNS_HI * 0.3 * 1e50 * 1e-9) / eps_bns_5_m15
f_kn_max_5_hi = (R_BNS_HI * 0.1 * 2e51 * 1e-9) / eps_bns_5_m15
f_kn_max_5_mid = (R_BNS_MID * 0.1 * 2e51 * 1e-9) / eps_bns_5_m15
f_kn_max_100_mid = (R_BNS_MID * 0.1 * 2e51 * 1e-9) / eps_te_100_m15
print(f"\n  Max BNS flux fractions (m=1.5, conservative >=5 EeV BNS-mix emissivity = {eps_bns_5_m15/1e44:.2f}e44):")
print(f"    Collimated jet (E_jet<=1e50, eps_CR<=0.3, R<=250): f_jet(>=5 EeV) <= {f_jet_max_5*100:.2f}% (max eps_dot = {R_BNS_HI*0.3*1e50*1e-9:.2e})")
print(f"    Kilonova bulk  (E_kin<=2e51, eps_CR<=0.1): f_KN(>=5 EeV) <= {f_kn_max_5_hi*100:.1f}% (R=250), <= {f_kn_max_5_mid*100:.1f}% (R=43.6)")
print(f"    Ultra-heavy >=100 EeV (E_kin<=2e51, eps_CR<=0.1, R=43.6): budget ratio = {f_kn_max_100_mid:.2f}x required (VIABLE!)")
assert f_jet_max_5 < 0.05
assert f_kn_max_5_hi < 0.30
assert f_kn_max_100_mid > 1.0

# Model-independent transient EGMF deflection lower bound: theta_EGMF >= sqrt(4 c n_min / (R_s D))
C_MPC_YR = C_CGS * YR_S / MPC_CM
R_L_1EV_1NG = (1e18 * EV_ERG) / (E_ESU * 1e-9) / MPC_CM  # 1.0810 Mpc
print("\n  Model-Independent Transient EGMF Deflection Lower Bound (D = 100 Mpc, n_min = 5e-4 Mpc^-3):")
for cname, R_gpc in [("GWTC-4 BNS (250)", 250.0), ("GWTC-4 BNS (43.6)", 43.6), ("GWTC-4 BNS (7.6)", 7.6),
                     ("GWTC-4 NSBH (84)", 84.0), ("lGRBs beamed (100)", 100.0), ("lGRBs obs (1.0)", 1.0), ("Jetted TDEs (0.3)", 0.3)]:
    th_rad = np.sqrt(4.0 * C_MPC_YR * 5e-4 / (R_gpc * 1e-9 * 100.0))
    th_deg = np.degrees(th_rad)
    Bsqrtl_5 = th_rad * 5.0 * R_L_1EV_1NG / np.sqrt((2.0 / 3.0) * 100.0)
    print(f"    {cname:20s}: theta_EGMF >= {th_deg:5.2f} deg | B*sqrt(l_c) >= {Bsqrtl_5:.4f} nG Mpc^1/2 (at R=5 EV)")

# ==============================================================================
# PILLAR 3: MARKOV-POYNTING STEADY-SOURCE RIGIDITY CEILING & SYNCHROTRON LIMIT
# ==============================================================================
print("\n" + "=" * 90)
print("[4] PILLAR 3: PARAMETER-FREE MARKOV-POYNTING STEADY-SOURCE RIGIDITY CEILING & SYNCHROTRON LIMIT")
print("=" * 90)

STATV_PER_EV = 1.0e18 / (C_CGS * 1e-8)          # 3.335641e15 statV / EV
L_POYNT_SPH_1EV = C_CGS * (STATV_PER_EV ** 2)   # c * (1 EV)^2 = 3.3356e41 erg/s (spherical)
L_POYNT_JET_1EV = 0.5 * L_POYNT_SPH_1EV         # (c/2) * (1 EV)^2 = 1.6678e41 erg/s (two-sided collimated jet, Gamma*theta_j <= 1)
print(f"  Poynting luminosity constants: c*(1 EV)^2 = {L_POYNT_SPH_1EV:.4e} erg/s (spherical), "
      f"(c/2)*(1 EV)^2 = {L_POYNT_JET_1EV:.4e} erg/s (two-sided collimated jet)")

# Published cosmic mechanical power densities:
#   - Starburst winds: local SFR = 0.015 M_sun Mpc^-3 yr^-1 (Madau & Dickinson 2014) -> CCSN ~ 1.5e47 erg Mpc^-3 yr^-1,
#     starburst superwinds (~10-20%): 1-3e46 erg Mpc^-3 yr^-1 (Romero+2018; Peretti+2019).
#   - Radio-AGN jets (LERGs/FR I): Omega_kin = (1.4-5.0)e32 W Mpc^-3 = (4.4-15.8)e46 erg Mpc^-3 yr^-1
#     (LoTSS log Omega_kin = 32.15; Kondapally et al. 2023 arXiv:2306.11795; Heckman & Best 2014).
#   - AGN UFOs: ~1e47 erg Mpc^-3 yr^-1, beta ~ 0.2 (Ehlert, Oikonomou & Peretti 2025 arXiv:2411.05667).
#   - Galaxy clusters: ~1e47 erg Mpc^-3 yr^-1, beta ~ 0.005, n_cl <= 1e-5 Mpc^-3.
print("\n  Markov-Poynting Ceiling R_0 <= eta * sqrt(kappa * sigma_B * beta * eps_mech / (c * n_min)) [eta=1]:")
print(f"  {'Source Class':28s} | {'eps_mech(erg/Mpc3/yr)':>21s} | {'k':>1s} {'beta':>5s} {'sigB':>4s} {'n_min':>7s} | {'R_0(EV)':>7s} | {'Emax(Fe)':>8s}")
print("  " + "-" * 94)
steady_classes = [
    ("Starburst superwinds (fid.)", 1.5e46, 1, 0.005, 0.10, 5e-4),
    ("Starburst superwinds (max)",  3.0e46, 1, 0.010, 1.00, 5e-4),
    ("Galaxy clusters (n_min)",     1.0e47, 1, 0.005, 0.05, 5e-4),
    ("Galaxy clusters (n_cl=1e-5)", 1.0e47, 1, 0.005, 0.05, 1e-5),
    ("AGN UFOs (fid., sigB=0.1)",   1.0e47, 1, 0.200, 0.10, 5e-4),
    ("AGN UFOs (max,  sigB=1.0)",   1.0e47, 1, 0.200, 1.00, 5e-4),
    ("Radio-AGN/FR I (LoTSS 32.15)",1.41e32 * W_TO_ERG_YR, 2, 0.90, 0.50, 5e-4),
    ("Radio-AGN/FR I (Kondapally)", 5.0e32 * W_TO_ERG_YR,  2, 0.90, 0.50, 5e-4),
    ("Radio-AGN/FR I (max, n=1e-4)",5.0e32 * W_TO_ERG_YR,  2, 0.90, 1.00, 1e-4),
]
R0_results = {}
for cname, eps_m, k_g, beta, sig_B, n_min in steady_classes:
    L_avg = (eps_m / YR_S) / n_min
    R0 = np.sqrt(k_g * sig_B * beta * L_avg / L_POYNT_SPH_1EV)
    R0_results[cname] = R0
    print(f"  {cname:28s} | {eps_m:21.2e} | {k_g:1d} {beta:5.3f} {sig_B:4.2f} {n_min:7.1e} | {R0:7.2f} | {26*R0:6.1f} EeV")

assert R0_results["Starburst superwinds (max)"] < 0.30
assert R0_results["Galaxy clusters (n_cl=1e-5)"] < 0.60
assert 2.0 < R0_results["Radio-AGN/FR I (Kondapally)"] < 8.0
assert R0_results["Radio-AGN/FR I (max, n=1e-4)"] < 20.0  # Pure protons (R>=50 EV) excluded!

# Pitch-angle-averaged (<sin^2 alpha>=2/3) synchrotron cooling ceiling at B = 1 G, eta = 1, Gamma = 1
def E_syn_EeV(B_G, A, Z, eta=1.0, Gamma=1.0):
    mA_erg = (M_P_EV if A == 1 else A * M_U_EV) * EV_ERG
    me_erg = M_E_EV * EV_ERG
    Ep_erg = np.sqrt((9.0 / 4.0) * eta * (mA_erg ** 4 / me_erg ** 2) * (E_ESU / (Z ** 3 * R_E_CM ** 2 * B_G)))
    return Gamma * Ep_erg / (1e18 * EV_ERG)

print("\n  Synchrotron Cooling Ceiling (<sin^2 alpha>=2/3, eta=1, Gamma=1):")
for sp in ["p", "He4", "N14", "Si28", "Fe56", "Te130", "Pt195"]:
    A, Z = NUCLEI[sp][0], NUCLEI[sp][1]
    e1G = E_syn_EeV(1.0, A, Z)
    e1e4G = E_syn_EeV(1e4, A, Z)
    print(f"    {sp:5s} (A={A:3d}, Z={Z:2d}): B=1 G -> E_syn={e1G:7.1f} EeV (R={e1G/Z:6.1f} EV) | "
          f"B=10^4 G -> E_syn={e1e4G:6.2f} EeV (R={e1e4G/Z:5.2f} EV)")

assert abs(E_syn_EeV(1.0, 1, 1) - 201.0) < 1.0
assert E_syn_EeV(1e4, 56, 26) > 20.0 * E_syn_EeV(1e4, 1, 1)

print("\n" + "=" * 90)
print(f"ALL ASSERTIONS PASSED. Total runtime: {time.time() - T_START:.2f} s.")
print("=" * 90)
