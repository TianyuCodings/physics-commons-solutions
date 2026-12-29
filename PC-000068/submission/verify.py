#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000068 (PC-68), Revision 1:
"Sources and composition of the highest-energy cosmic rays"

Uses only Python stdlib, numpy, and scipy (no network access).
Reproduces every numerical table, bound, likelihood fit, and theorem in
SOLUTION.md and CHANGES.md, and asserts all physical benchmarks and results.
"""

import time
import numpy as np
from scipy import integrate, interpolate, optimize
from scipy.special import i0e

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
# 4. AUGER 2020 SPECTRUM, HEAVY-METAL COMPOSITIONS & COSMOLOGICAL SOLVER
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


# Published Heavy-Metal composition parameterizations (Vicha et al. 2025, arXiv:2504.11985 App. B)
HM_GAUSS_EXP = {
    "QGSJetII04": {
        "p":    (1.248,   18.237,   0.405, 19.659),
        "He4":  (1.077,   18.486,   0.624, 19.659),
        "N14":  (1.128,   18.805,   0.288, 19.659),
        "Fe56": (2.739,   20.089,  11.368, None),
    },
    "Sibyll23d": {
        "p":    (0.001,   18.454,   0.372, 19.509),
        "He4":  (0.004, 1254.368, 640.098, 19.509),
        "N14":  (0.003,   18.874,   0.405, 19.509),
        "Fe56": (25.661,  35.606,   3.95,  None),
    },
}

HM_PL = {
    "QGSJetII04": {
        "p":    (0.104,  -2.87, None, 18.87),
        "He4":  (0.402,  -8.41, None, 19.03),
        "N14":  (3.479, -65.30, None, 18.37),
        "Fe56": (-0.214, None, 0.325, 18.55),
    },
    "Sibyll23d": {
        "p":    (0.644, -12.60, None, 18.48),
        "He4":  (0.144,  -3.58, None, 18.75),
        "N14":  (1.022, -19.67, None, 18.91),
        "Fe56": (-0.270, None, 0.467, 18.54),
    },
}


def hm_fractions_gaussexp(E_EeV, him="Sibyll23d"):
    """Appendix B.1 Table 1 Gauss x exponential primary fractions (arXiv:2504.11985)."""
    lgE = np.log10(np.asarray(E_EeV, dtype=float) * 1e18)
    raw = {}
    for sp, (A, mu, sig, W) in HM_GAUSS_EXP[him].items():
        val = A * np.exp(-((lgE - mu) ** 2) / (2.0 * sig ** 2))
        if W is not None:
            val = val / (1.0 + np.exp(np.clip(10.0 * (lgE - W), -500.0, 500.0)))
        raw[sp] = val
    tot = sum(raw.values())
    return {sp: v / tot for sp, v in raw.items()}


def hm_fractions_pl(E_EeV, him="Sibyll23d"):
    """Appendix B.2 Table 2 power-law + exponential cutoff fractions (normalized, arXiv:2504.11985)."""
    lgE = np.log10(np.asarray(E_EeV, dtype=float) * 1e18)
    lge = np.log10(np.e)
    raw = {}
    for sp, (a, b, c, Y) in HM_PL[him].items():
        if sp != "Fe56":
            lgf = a * lgE + b + lge * (1.0 - 10.0 ** (lgE - Y))
            raw[sp] = 10.0 ** np.clip(lgf, -50.0, 2.0)
        else:
            # Piecewise continuous broken power law fixed to f_Fe = 1 above 10^19.6 eV
            lgf = np.where(
                lgE < Y,
                a * (lgE - Y) + c * (Y - 19.6),
                np.where(lgE <= 19.6, c * (lgE - 19.6), 0.0),
            )
            raw[sp] = 10.0 ** lgf
    tot = sum(raw.values())
    return {sp: v / tot for sp, v in raw.items()}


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
print("=" * 94)
print("PC-000068 VERIFICATION SUITE (REV. 1): MULTI-OBSERVABLE UHECR SOURCE & COMPOSITION BOUNDS")
print("=" * 94)

# --- [0] Physical & Observational Benchmarks ---
eps_cmb = np.geomspace(1e-8, 0.1, 4000)
n_cmb_tot = np.trapezoid(n_CMB_0(eps_cmb), eps_cmb)
u_cmb_tot = np.trapezoid(eps_cmb * n_CMB_0(eps_cmb), eps_cmb)
phi_l = float(phi_CZS92(24.9999))
phi_r = float(phi_CZS92(25.0001))
bh_p25_Mpc = 1.0 / inv_lam_channels_z0(25.0, "p", n_CMB_0, 0.05)[0]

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

# Build loss engines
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

assert ENG_FID.lam_tot_z0(40.0, "Fe56") > 650.0
assert ENG_FID.lam_tot_z0(244.0, "Te130") > 5.0 * ENG_FID.lam_tot_z0(244.0, "Fe56")
assert ENG_FID.lam_tot_z0(32.0, "Fe56") > ENG_FID.lam_tot_z0(12.0, "N14")

# ==============================================================================
# PILLAR 1: MATCHED-BIN DIPOLE ANALYSIS, HEAVY-METAL CONSISTENCY & AUGERPRIME TEST
# ==============================================================================
print("\n" + "=" * 94)
print("[2] PILLAR 1: MATCHED-BIN DIPOLE GROWTH (arXiv:2408.05292) & HEAVY-METAL (arXiv:2504.11985)")
print("=" * 94)

# Table 1 of Pierre Auger Collaboration 2024 (arXiv:2408.05292):
# (label, E_lo, E_hi, N, d_perp_pct, d_z_pct, d_pct, d_err_hi, d_err_lo)
AUGER_TAB1 = [
    ("4-8",    4.0,   8.0, 118722,  1.0,  -1.3,  1.7, 0.8, 0.5),
    ("8-16",   8.0,  16.0,  36658,  5.7,  -3.1,  6.5, 1.2, 0.9),
    ("16-32", 16.0,  32.0,  10282,  5.9,  -7.0,  9.4, 2.6, 1.9),
    (">=32",  32.0, 300.0,   2738, 11.0, -13.0, 17.0, 5.0, 4.0),
]

E_means, E_meds = [], []
for lbl, lo, hi, *_ in AUGER_TAB1:
    eg = np.geomspace(lo, hi, 4000)
    jg = J_auger_km2(eg)
    E_means.append(np.trapezoid(eg * jg, eg) / np.trapezoid(jg, eg))
    cdf = np.concatenate([[0.0], np.cumsum(0.5 * (jg[:-1] + jg[1:]) * np.diff(eg))])
    E_meds.append(np.interp(0.5, cdf / cdf[-1], eg))

E0_m, E1_m, E2_m, E3_m = E_means
E0_d, E1_d, E2_d, E3_d = E_meds
print(f"  [2A] Auger Table 1 bin energies:")
print(f"    Flux-weighted means  : 4-8 -> {E0_m:.2f}, 8-16 -> {E1_m:.2f}, 16-32 -> {E2_m:.2f}, >=32 -> {E3_m:.2f} EeV")
print(f"    Flux-weighted medians: 4-8 -> {E0_d:.2f}, 8-16 -> {E1_d:.2f}, 16-32 -> {E2_d:.2f}, >=32 -> {E3_d:.2f} EeV")

# Direct two-bin matched slope (8-16 EeV: 6.5 +1.2/-0.9 % -> >=32 EeV: 17 +5/-4 %)
d1_obs, e1p, e1m = 6.5, 1.2, 0.9
d3_obs, e3p, e3m = 17.0, 5.0, 4.0
s1_sym, s3_sym = 0.5 * (e1p + e1m), 0.5 * (e3p + e3m)

BETA_2BIN = np.log(d3_obs / d1_obs) / np.log(E3_m / E1_m)
ERR_2BIN = np.sqrt((s3_sym / d3_obs) ** 2 + (s1_sym / d1_obs) ** 2) / np.log(E3_m / E1_m)
ERR_2BIN_HI = np.sqrt((e3p / d3_obs) ** 2 + (e1m / d1_obs) ** 2) / np.log(E3_m / E1_m)
ERR_2BIN_LO = np.sqrt((e3m / d3_obs) ** 2 + (e1p / d1_obs) ** 2) / np.log(E3_m / E1_m)

BETA_2BIN_MED = np.log(d3_obs / d1_obs) / np.log(E3_d / E1_d)
ERR_2BIN_MED = np.sqrt((s3_sym / d3_obs) ** 2 + (s1_sym / d1_obs) ** 2) / np.log(E3_d / E1_d)

# Three-bin WLS (>=8 EeV: 8-16, 16-32, >=32)
def wls_3bin(Es):
    es = np.array([Es[1], Es[2], Es[3]])
    ds = np.array([6.5, 9.4, 17.0])
    sigs = np.array([1.05, 2.25, 4.5])
    chi2 = lambda p: np.sum(((p[0] * (es / 10.0) ** p[1] - ds) / sigs) ** 2)
    r = optimize.minimize(chi2, [6.0, 0.65], method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-10})
    eps = 1e-4
    H = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            ei = np.zeros(2); ei[i] = eps; ej = np.zeros(2); ej[j] = eps
            H[i, j] = (chi2(r.x + ei + ej) - chi2(r.x + ei - ej) - chi2(r.x - ei + ej) + chi2(r.x - ei - ej)) / (4 * eps ** 2)
    cov = np.linalg.inv(0.5 * H)
    return r.x[0], r.x[1], np.sqrt(cov[1, 1]), r.fun

d10_3wls, BETA_3WLS, ERR_3WLS, chi2_3wls = wls_3bin(E_means)
d10_3wls_med, BETA_3WLS_MED, ERR_3WLS_MED, _ = wls_3bin(E_meds)

# Exact 3D-Gaussian marginalized ML fit (Auger 2018/2024 method, arXiv:1808.03579 Sec. 4.1)
COS_DEL, SIN_TH, COS_LOBS = 0.7814, 0.6525, np.cos(np.radians(-35.2))
MU_G, W_MU = np.polynomial.legendre.leggauss(80)
COS_DEL_G = np.sqrt(1.0 - MU_G ** 2)

def fit_3d_ml(bins_idx, Es):
    def nll(params):
        d10, beta = params
        if d10 <= 1e-5:
            return 1e12
        val = 0.0
        for idx in bins_idx:
            _, _, _, N, d_perp_pct, d_z_pct, *_ = AUGER_TAB1[idx]
            d_p, d_z = d_perp_pct / 100.0, d_z_pct / 100.0
            s_xy = np.sqrt(2.0 / N) / COS_DEL
            s_z = np.sqrt(2.0 / N) / (SIN_TH * COS_LOBS)
            dm = d10 * (Es[idx] / 10.0) ** beta
            x = dm * COS_DEL_G
            li = -0.5 * ((x - d_p) / s_xy) ** 2 - 0.5 * ((dm * MU_G - d_z) / s_z) ** 2 + np.log(i0e(x * d_p / (s_xy ** 2)))
            mm = np.max(li)
            val -= mm + np.log(0.5 * np.sum(W_MU * np.exp(li - mm)))
        return val
    res = optimize.minimize(nll, [0.05, 0.75], method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-9})
    eps = 1e-4
    H = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            ei = np.zeros(2); ei[i] = eps; ej = np.zeros(2); ej[j] = eps
            H[i, j] = (nll(res.x + ei + ej) - nll(res.x + ei - ej) - nll(res.x - ei + ej) + nll(res.x - ei - ej)) / (4 * eps ** 2)
    cov = np.linalg.inv(H)
    return res.x[0], res.x[1], np.sqrt(cov[1, 1])

d10_4ml, BETA_4ML, ERR_4ML = fit_3d_ml([0, 1, 2, 3], E_means)
d10_4ml_med, BETA_4ML_MED, ERR_4ML_MED = fit_3d_ml([0, 1, 2, 3], E_meds)
d10_3ml, BETA_3ML, ERR_3ML = fit_3d_ml([1, 2, 3], E_means)
d10_3ml_med, BETA_3ML_MED, ERR_3ML_MED = fit_3d_ml([1, 2, 3], E_meds)

print(f"    Matched 2-bin (8-16 -> >=32, means)  : beta = {BETA_2BIN:.3f} +/- {ERR_2BIN:.3f} (+{ERR_2BIN_HI:.3f}/-{ERR_2BIN_LO:.3f})")
print(f"    Matched 2-bin (8-16 -> >=32, medians): beta = {BETA_2BIN_MED:.3f} +/- {ERR_2BIN_MED:.3f}")
print(f"    Matched 3-bin WLS (>=8 EeV, means)   : beta = {BETA_3WLS:.3f} +/- {ERR_3WLS:.3f} (chi2={chi2_3wls:.2f}) | medians: {BETA_3WLS_MED:.3f} +/- {ERR_3WLS_MED:.3f}")
print(f"    Matched 3-bin 3D-ML (>=8 EeV, means) : beta = {BETA_3ML:.3f} +/- {ERR_3ML:.3f} | medians: {BETA_3ML_MED:.3f} +/- {ERR_3ML_MED:.3f}")
print(f"    All 4 bins 3D-ML (4-8..>=32, cross-check vs Auger 0.97+/-0.21): {BETA_4ML:.3f} (means) / {BETA_4ML_MED:.3f} (medians)")

assert abs(BETA_2BIN - 0.676) < 0.005 and abs(ERR_2BIN - 0.218) < 0.005
assert 0.94 < BETA_4ML < 1.02 and 0.95 < BETA_4ML_MED < 1.03
assert 0.55 < BETA_3ML < 0.65

# --- [2B] Heavy-Metal Model with Published Composition (arXiv:2504.11985) ---
R_HM = 10.0 ** 0.2  # 1.584893 EV
print(f"\n  [2B] Heavy-Metal Published Compositions (arXiv:2504.11985 App. B) & Propagated Dipole Slopes:")
for him in ["Sibyll23d", "QGSJetII04"]:
    for flbl, fn in [("Tab.1 Gauss*exp", hm_fractions_gaussexp), ("Tab.2 Power-law", hm_fractions_pl)]:
        fr1 = {}
        eg1 = np.geomspace(8.0, 16.0, 400); jg1 = J_auger_km2(eg1); f1_raw = fn(eg1, him)
        for sp in ["p", "He4", "N14", "Fe56"]:
            fr1[sp] = np.trapezoid(jg1 * f1_raw[sp], eg1) / np.trapezoid(jg1, eg1)
        print(f"    {him:10s} {flbl} (8-16 EeV flux-avg): p={fr1['p']*100:4.1f}%, He={fr1['He4']*100:4.1f}%, "
              f"N={fr1['N14']*100:4.1f}%, Fe={fr1['Fe56']*100:4.1f}%")

# Fiducial horizons (gamma=-1, R_cut=1.585 EV, p=1, m=0)
_, dN_11_hm, _, _ = propagate_E(E1_m, "N14", -1.0, R_HM, 0.0, 1.0, ENG_FID)
_, dFe_11_hm, _, _ = propagate_E(E1_m, "Fe56", -1.0, R_HM, 0.0, 1.0, ENG_FID)
_, dN_21_hm, _, _ = propagate_E(E2_m, "N14", -1.0, R_HM, 0.0, 1.0, ENG_FID)
_, dFe_21_hm, _, _ = propagate_E(E2_m, "Fe56", -1.0, R_HM, 0.0, 1.0, ENG_FID)
_, dN_45_hm, _, _ = propagate_E(E3_m, "N14", -1.0, R_HM, 0.0, 1.0, ENG_FID)
_, dFe_45_hm, _, _ = propagate_E(E3_m, "Fe56", -1.0, R_HM, 0.0, 1.0, ENG_FID)
print(f"\n    Fiducial HM horizons (g=-1, R_cut=1.585 EV, p=1, m=0):")
print(f"      8-16  (10.82 EeV): D_N = {dN_11_hm:5.1f} Mpc, D_Fe = {dFe_11_hm:6.1f} Mpc (D_Fe/D_N = {dFe_11_hm/dN_11_hm:.2f}x)")
print(f"      16-32 (21.29 EeV): D_N = {dN_21_hm:5.1f} Mpc, D_Fe = {dFe_21_hm:6.1f} Mpc (D_Fe/D_N = {dFe_21_hm/dN_21_hm:.2f}x)")
print(f"      >=32  (44.87 EeV): D_N = {dN_45_hm:5.1f} Mpc, D_Fe = {dFe_45_hm:6.1f} Mpc (D_Fe/D_N = {dFe_45_hm/dN_45_hm:.2f}x)")

# Two-component HM benchmark: 30-50% N + 50-70% Fe near 10 EeV -> pure Fe >=32 EeV, g_GMF=0, alpha in [0.8, 1.0]
print("\n    Two-component HM mixture (f_N in 30-50% at 10.82 EeV -> 100% Fe at 44.87 EeV, g_GMF=0):")
hm_2c_betas = []
for fN in [0.30, 0.40, 0.50]:
    vals = []
    for alpha in [0.8, 1.0]:
        d1 = fN * (dN_11_hm ** (-alpha)) + (1.0 - fN) * (dFe_11_hm ** (-alpha))
        d3 = dFe_45_hm ** (-alpha)
        b = np.log(d3 / d1) / np.log(E3_m / E1_m)
        vals.append(b)
        hm_2c_betas.append(b)
    z08 = (vals[0] - BETA_2BIN) / ERR_2BIN
    z10 = (vals[1] - BETA_2BIN) / ERR_2BIN
    print(f"      f_N={fN*100:4.0f}%, f_Fe={(1-fN)*100:4.0f}% -> beta(a=0.8)={vals[0]:.3f} ({z08:+.2f}s), "
          f"beta(a=1.0)={vals[1]:.3f} ({z10:+.2f}s)")

assert 0.55 < min(hm_2c_betas) < 0.58 and 0.85 < max(hm_2c_betas) < 0.88
assert all(abs(b - BETA_2BIN) / ERR_2BIN < 1.0 for b in hm_2c_betas)  # Fully consistent within 1 sigma!

# Full 14-model systematic sweep for BOTH published HM (40% N + 60% Fe -> 100% Fe) and idealized sharp N -> Fe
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

print("\n    14-Model Systematic Sweep (R_cut = 1.585 EV, 10.82 -> 44.87 EeV, g_GMF = 0):")
print(f"    {'Model':30s} | {'D_N(11)':>7s} {'D_Fe(11)':>8s} {'D_Fe(45)':>8s} | "
      f"{'HM(40N,a=.8)':>12s} {'HM(40N,a=1)':>11s} | {'Sharp N->Fe(a=1)':>16s} {'sig(2bin)':>9s}")
b_hm08_list, b_hm10_list, b_sharp_list = [], [], []
for lbl, gam, p_cut, m_ev, eng in sweep_configs:
    _, dN11, _, _ = propagate_E(E1_m, "N14", gam, R_HM, m_ev, p_cut, eng)
    _, dFe11, _, _ = propagate_E(E1_m, "Fe56", gam, R_HM, m_ev, p_cut, eng)
    _, dFe45, _, _ = propagate_E(E3_m, "Fe56", gam, R_HM, m_ev, p_cut, eng)
    b_hm08 = np.log((dFe45 ** -0.8) / (0.4 * dN11 ** -0.8 + 0.6 * dFe11 ** -0.8)) / np.log(E3_m / E1_m)
    b_hm10 = np.log((dFe45 ** -1.0) / (0.4 * dN11 ** -1.0 + 0.6 * dFe11 ** -1.0)) / np.log(E3_m / E1_m)
    b_sh10 = np.log(dN11 / dFe45) / np.log(E3_m / E1_m)
    sig_sh = (BETA_2BIN - b_sh10) / ERR_2BIN
    b_hm08_list.append(b_hm08); b_hm10_list.append(b_hm10); b_sharp_list.append(b_sh10)
    print(f"    {lbl:30s} | {dN11:7.1f} {dFe11:8.1f} {dFe45:8.1f} | "
          f"{b_hm08:12.3f} {b_hm10:11.3f} | {b_sh10:16.3f} {sig_sh:8.2f}s")

print(f"    SUMMARY (14 models):")
print(f"      Published HM (40% N + 60% Fe -> 100% Fe): beta in [{min(b_hm08_list):.3f}, {max(b_hm08_list):.3f}] (a=0.8) | "
      f"[{min(b_hm10_list):.3f}, {max(b_hm10_list):.3f}] (a=1.0) -> CONSISTENT WITH DATA (all <= 1.0 sigma!)")
print(f"      Idealized sharp pure-N -> pure-Fe (a=1.0): beta_max in [{min(b_sharp_list):.3f}, {max(b_sharp_list):.3f}] -> "
      f"only {(BETA_2BIN-max(b_sharp_list))/ERR_2BIN:.2f}-{(BETA_2BIN-min(b_sharp_list))/ERR_2BIN:.2f} sigma low (vs 2-bin 0.68+/-0.22)")

assert 0.55 < min(b_hm08_list) and max(b_hm10_list) < 0.92
assert 1.25 < (BETA_2BIN - max(b_sharp_list)) / ERR_2BIN < 1.40
assert 1.65 < (BETA_2BIN - min(b_sharp_list)) / ERR_2BIN < 1.80

# Full 4-species bin-integrated check of arXiv:2504.11985 Table 1 & Table 2 (pure Fe enforced >=32 EeV; R_p,He = 5 EV)
E_sp_grid = np.geomspace(4.0, 250.0, 45)
D_spl = {}
for key, (sp, Rc) in [("p_hi", ("p", 5.0)), ("He_hi", ("He4", 5.0)), ("N_hm", ("N14", R_HM)), ("Fe_hm", ("Fe56", R_HM))]:
    vals = [propagate_E(e, sp, -1.0, Rc, 0.0, 1.0, ENG_FID)[1] for e in E_sp_grid]
    vals = [v if np.isfinite(v) and v > 0 else 0.1 for v in vals]
    D_spl[key] = lambda e, g=np.log10(E_sp_grid), v=np.log10(vals): 10.0 ** np.interp(np.log10(e), g, v)

print("\n    Full 4-species bin-integrated arXiv:2504.11985 (pure Fe above 32 EeV, R_p,He=5 EV):")
b_4sp_all = []
for him in ["Sibyll23d", "QGSJetII04"]:
    for flbl, fn in [("Gauss*exp", hm_fractions_gaussexp), ("Power-law", hm_fractions_pl)]:
        for alpha, g_gmf in [(0.8, 0.0), (1.0, 0.0), (1.0, 0.3)]:
            db = []
            for _, lo, hi, *_ in AUGER_TAB1:
                eg = np.geomspace(lo, hi, 200)
                jg = J_auger_km2(eg)
                fr = fn(eg, him)
                mfe = eg >= 32.0
                dE = (
                    np.where(mfe, 0.0, fr["p"]) * (D_spl["p_hi"](eg) ** -alpha) * ((eg / 1.0) ** g_gmf)
                    + np.where(mfe, 0.0, fr["He4"]) * (D_spl["He_hi"](eg) ** -alpha) * ((eg / 2.0) ** g_gmf)
                    + np.where(mfe, 0.0, fr["N14"]) * (D_spl["N_hm"](eg) ** -alpha) * ((eg / 7.0) ** g_gmf)
                    + np.where(mfe, 1.0, fr["Fe56"]) * (D_spl["Fe_hm"](eg) ** -alpha) * ((eg / 26.0) ** g_gmf)
                )
                db.append(np.trapezoid(jg * dE, eg) / np.trapezoid(jg, eg))
            b832 = np.log(db[3] / db[1]) / np.log(E3_m / E1_m)
            b_4sp_all.append(b832)
            print(f"      {him:10s} | {flbl:9s} | a={alpha:.1f}, g={g_gmf:.1f} -> d(16-32)/d(8-16)={db[2]/db[1]:.2f}, "
                  f"d(>=32)/d(8-16)={db[3]/db[1]:.2f}, beta(8->32+)={b832:.3f}")
assert 0.50 < min(b_4sp_all) and max(b_4sp_all) < 0.85

# --- [2C] Recomputed Minimum CNO/Si Fractions (Sharp Pure-N -> Fe+X Limit) & AugerPrime Test ---
print("\n  [2C] Recomputed Minimum Non-Fe Fractions (Sharp Pure-N at 10.82 -> Fe+X at 44.87 EeV)")
print(f"       Matched-bin targets: 2-sigma = {BETA_2BIN - 2*ERR_2BIN:.3f}, 1-sigma = {BETA_2BIN - ERR_2BIN:.3f}, central = {BETA_2BIN:.3f}")
_, dN_11_st, _, _ = propagate_E(E1_m, "N14", -1.0, 4.0, 0.0, 1.0, ENG_FID)
_, dN_45_st, _, _ = propagate_E(E3_m, "N14", -1.0, 4.0, 0.0, 1.0, ENG_FID)
_, dSi_45_st, _, _ = propagate_E(E3_m, "Si28", -1.0, 4.0, 0.0, 1.0, ENG_FID)
_, dFe_45_st, _, _ = propagate_E(E3_m, "Fe56", -1.0, 4.0, 0.0, 1.0, ENG_FID)

b_tgt_2s = BETA_2BIN - 2.0 * ERR_2BIN
b_tgt_1s = BETA_2BIN - 1.0 * ERR_2BIN
for lbl_r, dN1, dN2, dSi2, dFe2 in [
    ("R_cut=1.585 EV (HM)", dN_11_hm, dN_45_hm, None, dFe_45_hm),
    ("R_cut=4.000 EV (Std)", dN_11_st, dN_45_st, dSi_45_st, dFe_45_st),
]:
    for alpha_lss, gmf_p in [(1.0, 0.0), (0.8, 0.0), (0.8, 0.4)]:
        d1 = (dN1 ** (-alpha_lss)) * ((E1_m / 7.0) ** gmf_p)
        cN = (dN2 ** (-alpha_lss)) * ((E3_m / 7.0) ** gmf_p)
        cFe = (dFe2 ** (-alpha_lss)) * ((E3_m / 26.0) ** gmf_p)
        fN_2s = max(0.0, (d1 * (E3_m / E1_m) ** b_tgt_2s - cFe) / (cN - cFe))
        fN_1s = max(0.0, (d1 * (E3_m / E1_m) ** b_tgt_1s - cFe) / (cN - cFe))
        fN_cn = max(0.0, (d1 * (E3_m / E1_m) ** BETA_2BIN - cFe) / (cN - cFe))
        assert fN_2s == 0.0  # Zero CNO is consistent at 2 sigma!
        line = (f"    {lbl_r:20s} (a={alpha_lss:.1f}, g={gmf_p:.1f}): "
                f"f_CNO(2s)>={fN_2s*100:4.1f}%, (1s)>={fN_1s*100:4.1f}%, (cen)={fN_cn*100:4.1f}%, d_N/d_Fe={cN/cFe:5.1f}x")
        if dSi2 is not None:
            cSi = (dSi2 ** (-alpha_lss)) * ((E3_m / 14.0) ** gmf_p)
            fSi_2s = max(0.0, (d1 * (E3_m / E1_m) ** b_tgt_2s - cFe) / (cSi - cFe))
            fSi_1s = max(0.0, (d1 * (E3_m / E1_m) ** b_tgt_1s - cFe) / (cSi - cFe))
            assert fSi_2s == 0.0
            line += f" | f_Si(2s)>={fSi_2s*100:4.1f}%, (1s)>={fSi_1s*100:4.1f}%, d_Si/d_Fe={cSi/cFe:.2f}x"
        print(line)

# AugerPrime mass-stratified dipole contrast in 8-16 EeV vs >=32 EeV + Xmax variance check
print("\n  [2D] Falsifiable AugerPrime Mass-Stratified Dipole Discriminant & Super-100 EeV Cutoff:")
for alpha, g_gmf in [(0.8, 0.0), (1.0, 0.0), (0.8, 0.4), (1.0, 0.4)]:
    c_8_16 = ((dFe_11_hm / dN_11_hm) ** alpha) * ((26.0 / 7.0) ** g_gmf)
    c_16_32 = ((dFe_21_hm / dN_21_hm) ** alpha) * ((26.0 / 7.0) ** g_gmf)
    c_32_N = ((dFe_45_st / dN_45_st) ** alpha) * ((26.0 / 7.0) ** g_gmf)
    c_32_Si = ((dFe_45_st / dSi_45_st) ** alpha) * ((26.0 / 14.0) ** g_gmf)
    print(f"    (a={alpha:.1f}, g={g_gmf:.1f}): Heavy-Metal d_N/d_Fe = {c_8_16:.2f}x (8-16), {c_16_32:.2f}x (16-32), "
          f"1.00x (>=32 pure Fe) | Mixed >=32: d_N/d_Fe={c_32_N:.1f}x, d_Si/d_Fe={c_32_Si:.2f}x")

D10_const = 58.0
sig_Fe, sig_N, sig_Si = 22.0, 30.0, 26.0
sig_mix_10N = np.sqrt(0.90 * sig_Fe ** 2 + 0.10 * sig_N ** 2 + 0.10 * 0.90 * (D10_const * np.log10(56.0 / 14.0)) ** 2)
sig_mix_50Si = np.sqrt(0.50 * sig_Fe ** 2 + 0.50 * sig_Si ** 2 + 0.25 * (D10_const * np.log10(56.0 / 28.0)) ** 2)
print(f"    sigma(X_max) check: pure Fe = {sig_Fe:.1f} -> 10% N + 90% Fe = {sig_mix_10N:.1f} g/cm^2 | 50% Si + 50% Fe = {sig_mix_50Si:.1f} g/cm^2")
assert 24.5 < sig_mix_10N < 26.0

# High-resolution super-100 EeV ratio check for Heavy-Metal pure Fe at R_cut = 1.585 EV
E_hi_grid = np.geomspace(40.0, 350.0, 50)
def ratio_fe_pcut(p_cut, gam=-1.0, R_cut=R_HM):
    fl = np.array([propagate_E(e, "Fe56", gam, R_cut, 0.0, p_cut, ENG_FID, 1.5, 160)[0] for e in E_hi_grid])
    f_int = interpolate.interp1d(np.log(E_hi_grid), np.log(np.maximum(fl, 1e-300)))
    e40 = np.geomspace(40.0, 350.0, 500)
    e100 = np.geomspace(100.0, 350.0, 500)
    return np.trapezoid(np.exp(f_int(np.log(e100))), e100) / np.trapezoid(np.exp(f_int(np.log(e40))), e40)

r_hm_p1 = ratio_fe_pcut(1.0, -1.0, R_HM)
r_hm_p2 = ratio_fe_pcut(2.0, -1.0, R_HM)
p_match_hm = optimize.brentq(lambda p: ratio_fe_pcut(p, -1.0, R_HM) - ratio_100_40_obs, 1.0, 2.0, xtol=1e-3)
print(f"    Super-100 EeV I(>100)/I(>40): Auger obs = {ratio_100_40_obs*100:.3f}% | "
      f"HM-Fe(p=1, g=-1) = {r_hm_p1*100:.2f}% | HM-Fe(p=2, g=-1) = {r_hm_p2*100:.3f}% "
      f"({ratio_100_40_obs/r_hm_p2:.1f}x deficit) | exact match p_cut = {p_match_hm:.3f}")
assert ratio_100_40_obs / r_hm_p2 > 25.0

# ==============================================================================
# PILLAR 2: EMISSIVITY, GWTC-4.0 BNS RATE-BUDGET THRESHOLD & EGMF BOUNDS
# ==============================================================================
print("\n" + "=" * 94)
print("[3] PILLAR 2: PROPAGATED EMISSIVITY, GWTC-4.0 BNS ENERGETICS & UPDATED EGMF BOUNDS")
print("=" * 94)

CONV_ERG_MPC3_YR = EV_ERG * (MPC_CM ** 3) * YR_S

def comp_std(E):
    if E < 10.0:    return {"He4": 0.40, "N14": 0.50, "Si28": 0.10}
    elif E < 25.0:  return {"N14": 0.60, "Si28": 0.30, "Fe56": 0.10}
    elif E < 60.0:  return {"N14": 0.20, "Si28": 0.45, "Fe56": 0.35}
    else:           return {"Si28": 0.30, "Fe56": 0.70}

def comp_hm_pub(E):
    """Published Heavy-Metal Sibyll 2.3d power-law composition (arXiv:2504.11985 Table 2)."""
    if E >= 39.8107:
        return {"Fe56": 1.0}
    return {k: float(v) for k, v in hm_fractions_pl(E, "Sibyll23d").items()}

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
    b_ad = H0_S * (E_g * 1e18)
    ad_tot = (E_g[0] * 1e18) * b_ad[0] * n_cgs[0] + np.trapezoid(b_ad * n_cgs * 1e18, E_g)
    return (bnd + vol) * CONV_ERG_MPC3_YR, ad_tot * CONV_ERG_MPC3_YR

# Verify integration-by-parts identity
E_test = np.geomspace(5.0, 1e5, 5000)
n_test = E_test ** (-3.0)
assert abs((E_test[0] ** 2 * n_test[0] + np.trapezoid(E_test * n_test, E_test)) / (2.0 * E_test[0] ** 2 * n_test[0]) - 1.0) < 1e-3

xi_N10_15 = propagate_E(10.0, "N14", -1.0, 4.0, 1.5, 1.0, ENG_FID)[0] / propagate_E(10.0, "N14", -1.0, 4.0, 0.0, 1.0, ENG_FID)[0]
xi_N10_30 = propagate_E(10.0, "N14", -1.0, 4.0, 3.0, 1.0, ENG_FID)[0] / propagate_E(10.0, "N14", -1.0, 4.0, 0.0, 1.0, ENG_FID)[0]
xi_Te100_15 = propagate_E(100.0, "Te130", -1.0, 7.2, 1.5, 1.0, ENG_FID)[0] / propagate_E(100.0, "Te130", -1.0, 7.2, 0.0, 1.0, ENG_FID)[0]
print(f"  Cosmological evolution factor xi_z: N14(10 EeV, m=1.5)={xi_N10_15:.3f}, (m=3.0)={xi_N10_30:.3f} | "
      f"Te130(100 EeV, m=1.5)={xi_Te100_15:.3f}")

print("\n  Local emissivity eps_dot(>=E_min) [10^44 erg Mpc^-3 yr^-1] (m=0):")
eps_table = {}
for E_min in [5.0, 10.0, 40.0, 100.0]:
    e_std, e_ad = compute_emissivity(E_min, comp_std)
    e_hm, _ = compute_emissivity(E_min, comp_hm_pub)
    e_bns, _ = compute_emissivity(E_min, comp_bns)
    e_te, _ = compute_emissivity(E_min, lambda E: {"Te130": 1.0})
    eps_table[E_min] = (e_std, e_hm, e_bns, e_te, e_ad)
    print(f"    E >= {E_min:5.1f} EeV: Std={e_std/1e44:.3f} | HM(pub)={e_hm/1e44:.3f} | BNS-mix={e_bns/1e44:.3f} | "
          f"Pure Te130={e_te/1e44:.4f} | Adiabatic floor={e_ad/1e44:.4f}")

# GWTC-4.0 (arXiv:2508.18083): R_BNS = 77 (+170/-69), 90% CI [7.6, 250] Gpc^-3 yr^-1 (geom mid 43.6)
R_BNS_LO, R_BNS_GM, R_BNS_MED, R_BNS_HI = 7.6, np.sqrt(7.6 * 250.0), 77.0, 250.0
eps_bns_5_m15 = eps_table[5.0][2] / xi_N10_15
eps_auger_17_m15 = 4.99e44 / xi_N10_15              # Exact Auger 1612.07155 Table 1 value (4.99e44)
eps_te_100_m0 = eps_table[100.0][3]
eps_te_100_m15 = eps_te_100_m0 / xi_Te100_15

print("\n  GWTC-4.0 BNS Energetics Confrontation (R_BNS in [7.6, 250], median 77, geom mid 43.6 Gpc^-3 yr^-1):")
for lbl, eps_val in [
    ("Full UHECR >=5 EeV (BNS-mix, m=1.5)", eps_bns_5_m15),
    ("Auger 1612.07155 Table 1 (4.99e44/xi)", eps_auger_17_m15),
    ("Adiabatic floor >=5 EeV (m=0)      ", eps_table[5.0][4]),
    ("Ultra-heavy Te130 >=100 EeV (m=1.5)", eps_te_100_m15),
]:
    vals = [eps_val * 1e9 / R for R in [R_BNS_HI, R_BNS_MED, R_BNS_GM, R_BNS_LO]]
    print(f"    {lbl}: [{vals[0]:.2e} (250) | {vals[1]:.2e} (77 med) | {vals[2]:.2e} (43.6 gm) | {vals[3]:.2e} (7.6)] erg")

# Maximum flux fractions & exact ultra-heavy critical merger rate threshold
E_KN_BUDGET = 0.1 * 2.0e51  # 2.0e50 erg (E_kin <= 2e51 erg, eps_CR <= 0.1)
f_jet_max_5_hi = (R_BNS_HI * 0.3 * 1e50 * 1e-9) / eps_bns_5_m15
f_jet_max_5_med = (R_BNS_MED * 0.3 * 1e50 * 1e-9) / eps_bns_5_m15
f_kn_max_5_hi = (R_BNS_HI * E_KN_BUDGET * 1e-9) / eps_bns_5_m15
f_kn_max_5_med = (R_BNS_MED * E_KN_BUDGET * 1e-9) / eps_bns_5_m15
f_kn_max_5_gm = (R_BNS_GM * E_KN_BUDGET * 1e-9) / eps_bns_5_m15
f_kn_max_5_lo = (R_BNS_LO * E_KN_BUDGET * 1e-9) / eps_bns_5_m15

R_CRIT_UH_M15 = (eps_te_100_m15 * 1e9) / E_KN_BUDGET
R_CRIT_UH_M0 = (eps_te_100_m0 * 1e9) / E_KN_BUDGET
cov_uh_lo = (R_BNS_LO * E_KN_BUDGET * 1e-9) / eps_te_100_m15
cov_uh_gm = (R_BNS_GM * E_KN_BUDGET * 1e-9) / eps_te_100_m15
cov_uh_med = (R_BNS_MED * E_KN_BUDGET * 1e-9) / eps_te_100_m15
cov_uh_hi = (R_BNS_HI * E_KN_BUDGET * 1e-9) / eps_te_100_m15

print(f"\n  BNS Flux Fractions & Exact Ultra-Heavy Critical Rate Threshold (E_KN_budget = 2e50 erg):")
print(f"    Collimated jet (E_jet<=1e50, eps_CR<=0.3): f_jet(>=5 EeV) <= {f_jet_max_5_hi*100:.2f}% (R=250), <= {f_jet_max_5_med*100:.2f}% (R=77 med)")
print(f"    Kilonova bulk  (2e50 erg): f_KN(>=5 EeV) <= {f_kn_max_5_hi*100:.1f}% (250), <= {f_kn_max_5_med*100:.1f}% (77), "
      f"<= {f_kn_max_5_gm*100:.1f}% (43.6), <= {f_kn_max_5_lo*100:.2f}% (7.6)")
print(f"    Ultra-heavy Te130 >=100 EeV critical merger rate (for 2e50 erg): R_crit = {R_CRIT_UH_M15:.2f} Gpc^-3 yr^-1 (m=1.5) | {R_CRIT_UH_M0:.2f} (m=0)")
print(f"    Ultra-heavy budget coverage: {cov_uh_lo*100:.1f}% at R=7.6 ({1.0/cov_uh_lo:.2f}x shortfall) | "
      f"100% at R={R_CRIT_UH_M15:.1f} | {cov_uh_gm:.2f}x at R=43.6 | {cov_uh_med:.2f}x at R=77 (med) | {cov_uh_hi:.2f}x at R=250")

assert f_jet_max_5_hi < 0.04 and f_kn_max_5_hi < 0.26
assert 27.0 < R_CRIT_UH_M15 < 28.5
assert 29.5 < R_CRIT_UH_M0 < 31.0
assert cov_uh_lo < 0.30 and cov_uh_med > 2.5

# Updated Transient EGMF Deflection Lower Bound using arXiv:2312.02645: n_min = 10^-3.5 Mpc^-3 (beta_EGMF <= 0.1)
N_MIN_BF24 = 10.0 ** (-3.5)  # 3.162278e-4 Mpc^-3 (99% CL, negligible EGMF smearing)
C_MPC_YR = C_CGS * YR_S / MPC_CM
R_L_1EV_1NG = (1e18 * EV_ERG) / (E_ESU * 1e-9) / MPC_CM  # 1.0810 Mpc
print(f"\n  Model-Independent Transient EGMF Deflection Lower Bound (D = 100 Mpc, n_min = 10^-3.5 = {N_MIN_BF24:.3e} Mpc^-3):")
egmf_results = {}
for cname, R_gpc in [
    ("GWTC-4 BNS (250, 95th)", 250.0),
    ("GWTC-4 BNS (77, med)",    77.0),
    ("GWTC-4 BNS (43.6, gm)",   43.6),
    ("GWTC-4 BNS (7.6, 5th)",    7.6),
    ("GWTC-4 NSBH (84, 95th)",  84.0),
    ("GWTC-4 NSBH (25, med)",   25.0),
    ("GWTC-4 NSBH (9.1, 5th)",   9.1),
    ("lGRBs beamed (100)",     100.0),
    ("lGRBs obs (1.0)",          1.0),
    ("Jetted TDEs (0.3)",        0.3),
]:
    th_rad = np.sqrt(4.0 * C_MPC_YR * N_MIN_BF24 / (R_gpc * 1e-9 * 100.0))
    th_deg = np.degrees(th_rad)
    Bsqrtl_std = th_rad * 5.0 * R_L_1EV_1NG / np.sqrt((2.0 / 3.0) * 100.0)
    beta_bf_kolm = (5.0 / 100.0) * np.sqrt(N_MIN_BF24 / (R_gpc * 1e-9 * 0.14e6))
    egmf_results[cname] = (th_deg, Bsqrtl_std, beta_bf_kolm)
    print(f"    {cname:24s}: theta_EGMF >= {th_deg:5.2f} deg | B*sqrt(l_c) >= {Bsqrtl_std:.4f} (std) / {beta_bf_kolm:.4f} (BF24 Kolm) nG Mpc^1/2")

assert 0.20 < egmf_results["GWTC-4 BNS (250, 95th)"][0] < 0.25
assert 1.25 < egmf_results["GWTC-4 BNS (7.6, 5th)"][0] < 1.35
assert egmf_results["GWTC-4 BNS (7.6, 5th)"][2] < 0.1  # Self-consistently inside negligible-EGMF regime!
assert 6.3 < egmf_results["Jetted TDEs (0.3)"][0] < 6.7

# ==============================================================================
# PILLAR 3: MARKOV-POYNTING STEADY-SOURCE RIGIDITY CEILING (n_min = 10^-3.5 Mpc^-3)
# ==============================================================================
print("\n" + "=" * 94)
print("[4] PILLAR 3: PARAMETER-FREE MARKOV-POYNTING STEADY-SOURCE RIGIDITY CEILING & SYNCHROTRON LIMIT")
print("=" * 94)

STATV_PER_EV = 1.0e18 / (C_CGS * 1e-8)          # 3.335641e15 statV / EV
L_POYNT_SPH_1EV = C_CGS * (STATV_PER_EV ** 2)   # c * (1 EV)^2 = 3.3356e41 erg/s
L_POYNT_JET_1EV = 0.5 * L_POYNT_SPH_1EV         # (c/2) * (1 EV)^2 = 1.6678e41 erg/s
print(f"  Poynting luminosity constants: c*(1 EV)^2 = {L_POYNT_SPH_1EV:.4e} erg/s (spherical), "
      f"(c/2)*(1 EV)^2 = {L_POYNT_JET_1EV:.4e} erg/s (two-sided collimated jet)")

print(f"\n  Markov-Poynting Ceiling R_0 <= eta * sqrt(kappa * sigma_B * beta * eps_mech / (c * n_min)) [eta=1]:")
print(f"  {'Source Class':32s} | {'eps_mech(erg/Mpc3/yr)':>21s} | {'k':>1s} {'beta':>5s} {'sigB':>4s} {'n_min':>8s} | {'R_0(EV)':>7s} | {'Emax(Fe)':>9s}")
print("  " + "-" * 100)
steady_classes = [
    ("Starburst superwinds (fid.)",   1.5e46,               1, 0.005, 0.10, N_MIN_BF24),
    ("Starburst superwinds (max)",    3.0e46,               1, 0.010, 1.00, N_MIN_BF24),
    ("Starburst superwinds (n=1e-4)", 3.0e46,               1, 0.010, 1.00, 1.0e-4),
    ("Galaxy clusters (MF19, n_min)", 3.0e47,               1, 0.005, 0.05, N_MIN_BF24),
    ("Galaxy clusters (n_cl=1e-5)",   3.0e47,               1, 0.005, 0.05, 1.0e-5),
    ("Galaxy clusters (n_cl=1e-6)",   3.0e47,               1, 0.005, 0.05, 1.0e-6),
    ("AGN UFOs (MF19 6.3e46, 0.1)",   6.3e46,               1, 0.200, 0.10, N_MIN_BF24),
    ("AGN UFOs (1.0e47, sigB=0.1)",   1.0e47,               1, 0.200, 0.10, N_MIN_BF24),
    ("AGN UFOs (MF19 6.3e46, 1.0)",   6.3e46,               1, 0.200, 1.00, N_MIN_BF24),
    ("AGN UFOs (1.0e47, sigB=1.0)",   1.0e47,               1, 0.200, 1.00, N_MIN_BF24),
    ("Radio-AGN/LERG (z~0.1, 1.4e32)",1.41e32 * W_TO_ERG_YR,2, 0.900, 0.50, N_MIN_BF24),
    ("Radio-AGN/LERG (Kond. 5.0e32)", 5.0e32 * W_TO_ERG_YR, 2, 0.900, 0.50, N_MIN_BF24),
    ("Radio-AGN/RG (MF19 3.0e47)",    3.0e47,               2, 0.900, 0.50, N_MIN_BF24),
    ("Radio-AGN (Kond., max, n=1e-4)",5.0e32 * W_TO_ERG_YR, 2, 0.900, 1.00, 1.0e-4),
]
R0_results = {}
for cname, eps_m, k_g, beta, sig_B, n_m in steady_classes:
    L_avg = (eps_m / YR_S) / n_m
    R0 = np.sqrt(k_g * sig_B * beta * L_avg / L_POYNT_SPH_1EV)
    R0_results[cname] = R0
    print(f"  {cname:32s} | {eps_m:21.2e} | {k_g:1d} {beta:5.3f} {sig_B:4.2f} {n_m:8.2e} | {R0:7.2f} | {26*R0:7.1f} EeV")

assert R0_results["Starburst superwinds (max)"] < 0.35
assert R0_results["Starburst superwinds (n=1e-4)"] < 0.60
assert R0_results["Galaxy clusters (n_cl=1e-5)"] < 0.90
assert 3.0 < R0_results["Radio-AGN/LERG (z~0.1, 1.4e32)"] < 4.0
assert 6.0 < R0_results["Radio-AGN/LERG (Kond. 5.0e32)"] < 7.0
assert R0_results["Radio-AGN (Kond., max, n=1e-4)"] < 20.0  # Pure protons (R>=50 EV) excluded

# Pitch-angle-averaged (<sin^2 alpha>=2/3) synchrotron cooling ceiling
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

print("\n" + "=" * 94)
print(f"ALL ASSERTIONS PASSED. Total runtime: {time.time() - T_START:.2f} s.")
print("=" * 94)
