#!/usr/bin/env python3
"""
Standalone verification script for PC-004043 (PC-4043) [Revised]:
Multi-state accretion disk spectral energy distributions, broad-line region
formation and compactness tests, broad H-alpha strengths, and conditional
SMBH diagnostic bias audit in 10^3 - 10^5 M_sun black holes.

Dependencies: Python stdlib + numpy + scipy only. No network, no external file reads.
All published equations and observational benchmarks are embedded directly from opened sources.
"""
import os

# Enforce single-threaded BLAS/OpenMP before importing numpy/scipy
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import math
import time
import numpy as np
from scipy import integrate, optimize, stats

# =============================================================================
# 1. FUNDAMENTAL PHYSICAL CONSTANTS (CGS / CODATA)
# =============================================================================
G_CGS = 6.67430e-8
C_CGS = 2.99792458e10
M_SUN = 1.98847e33
M_P = 1.67262192e-24
M_E = 9.10938370e-28
E_CHARGE = 4.80320425e-10
SIGMA_T = 6.65245873e-25
SIGMA_SB = 5.67037442e-5
H_PLANCK = 6.62607015e-27
K_B = 1.380649e-16
EV_TO_ERG = 1.602176634e-12
KEV_TO_ERG = 1.0e3 * EV_TO_ERG
PC_TO_CM = 3.085677581e18
LD_TO_CM = 86400.0 * C_CGS
LM_TO_CM = 60.0 * C_CGS
L_SUN = 3.828e33

R_ISCO = 6.0  # Schwarzschild (a* = 0)
ETA_SCHW_INF = 1.0 - math.sqrt(8.0 / 9.0)  # 0.0571909584179366
RY_ERG = 2.0 * (math.pi**2) * M_E * (E_CHARGE**4) / (H_PLANCK**2)
HNU_HA = H_PLANCK * C_CGS / (6562.8e-8)
ALPHA_B_1E4 = 2.59e-13  # cm^3 s^-1, Case-B H recombination at T_e=10^4 K (Osterbrock & Ferland 2006)
CASEB_HA_COEFF = 0.451 * HNU_HA  # erg per absorbed H-ionizing photon (Osterbrock & Ferland 2006)

# Log-spaced photon energy grid from 0.01 eV to 1 MeV
E_EV = np.geomspace(1.0e-2, 1.0e6, 900)
E_ERG = E_EV * EV_TO_ERG
NU_GRID = E_ERG / H_PLANCK


# =============================================================================
# 2. RELATIVISTIC NOVIKOV-THORNE (PAGE & THORNE 1974) & MULTI-STATE SED ENGINE
# =============================================================================
def f_NT_schw(r):
    """Exact Schwarzschild (a*=0) Page & Thorne (1974) Eq. (15n) dimensionless flux factor."""
    r = np.asarray(r, dtype=float)
    rc = np.maximum(r, R_ISCO)
    x = np.sqrt(rc)
    x0 = math.sqrt(6.0)
    s3 = math.sqrt(3.0)
    I_int = (x - x0) - 0.5 * s3 * np.log(((x - s3) * (x0 + s3)) / ((x + s3) * (x0 - s3)))
    return np.maximum(0.0, I_int / (x * (1.0 - 3.0 / rc)))


_R_CUM = np.geomspace(R_ISCO, 1.0e7, 25000)
_INT_CUM = integrate.cumulative_trapezoid(1.5 * f_NT_schw(_R_CUM) / (_R_CUM**2), _R_CUM, initial=0.0)
ETA_LOCAL_NORM = float(_INT_CUM[-1])  # 0.0582870 (local frame integral, matching Kubota & Done 2018)


def L_edd(M_msun):
    return 4.0 * math.pi * G_CGS * (M_msun * M_SUN) * M_P * C_CGS / SIGMA_T


def R_g_cm(M_msun):
    return G_CGS * (M_msun * M_SUN) / (C_CGS**2)


def r_self_gravity(M_msun, mdot, alpha=0.1):
    """Laor & Netzer (1989) Eq. (18) self-gravity outer disk radius."""
    return 2150.0 * ((M_msun / 1.0e9) ** (-2.0 / 9.0)) * (max(mdot, 1.0e-4) ** (4.0 / 9.0)) * (alpha ** (2.0 / 9.0))


def planck_Bnu(nu, T):
    x = np.clip((H_PLANCK * nu) / (K_B * np.maximum(T, 1.0)), 1.0e-30, 700.0)
    return (2.0 * H_PLANCK * (nu**3) / (C_CGS**2)) / np.expm1(x)


def nthcomp_shape(E_erg, Gamma, kT_seed_erg, kT_e_erg):
    """Thermally Comptonized spectrum L_nu(E) with Rayleigh-Jeans low-E rollover & Wien high-E cutoff."""
    E_low = np.maximum(2.7 * kT_seed_erg, 1.0e-18)
    E_hi = np.maximum(2.0 * kT_e_erg, 2.0 * E_low)
    u = E_erg / E_low
    low_roll = np.where(u < 100.0, (u**2) / (1.0 + u ** (Gamma + 1.0)), u ** (1.0 - Gamma))
    return low_roll * np.exp(-np.clip(E_erg / E_hi, 0.0, 700.0))


def solve_r_hot(mdot, f_diss_edd=0.02):
    """Solve Kubota & Done (2018) Eq. (2) for truncation/corona radius r_hot."""
    frac = f_diss_edd / mdot
    if frac >= 0.999:
        return math.inf
    if frac <= 1.0e-7:
        return R_ISCO * 1.0001
    return float(np.interp(frac * ETA_LOCAL_NORM, _INT_CUM, _R_CUM))


def gamma_HI_nebular(lam_A, T=1.0e4, n_max=50):
    """
    Hydrogen free-free + free-bound continuous emission coefficient gamma_nu = 4*pi*j_nu/(n_e n_p)
    in erg cm^3 s^-1 Hz^-1 derived from fundamental constants (Osterbrock & Ferland 2006 Ch. 4.2;
    Rybicki & Lightman Eq. 5.14b). Two-photon emission is collisionally quenched at BLR densities n_e >> 10^4 cm^-3.
    """
    nu = C_CGS / (lam_A * 1.0e-8)
    hnu = H_PLANCK * nu
    C_ff = (32.0 * math.pi * (E_CHARGE**6)) / (3.0 * M_E * (C_CGS**3)) * math.sqrt(2.0 * math.pi / (3.0 * M_E * K_B))
    g_ff = 1.15
    gff_val = C_ff * (T ** (-0.5)) * math.exp(-hnu / (K_B * T)) * g_ff

    saha_pref = ((H_PLANCK**2) / (2.0 * math.pi * M_E * K_B * T)) ** 1.5
    kramers_pref = (64.0 * (math.pi**4) * M_E * (E_CHARGE**10)) / (3.0 * math.sqrt(3.0) * C_CGS * (H_PLANCK**6))
    pref_fb = (8.0 * math.pi * H_PLANCK / (C_CGS**2)) * saha_pref * kramers_pref
    gfb_val = 0.0
    for n in range(1, n_max + 1):
        En = RY_ERG / (n**2)
        if hnu >= En:
            g_bf = 0.87 if n == 2 else (0.95 if n == 3 else 0.99)
            gfb_val += pref_fb * (g_bf / (n**3)) * math.exp((En - hnu) / (K_B * T))
    return gff_val + gfb_val, gff_val, gfb_val


GAMMA_NEB_5100, _, _ = gamma_HI_nebular(5100.0, T=1.0e4)
GAMMA_NEB_6563, _, _ = gamma_HI_nebular(6562.8, T=1.0e4)
C_NEB_5100 = (C_CGS / (5100.0e-8)) * GAMMA_NEB_5100 / ALPHA_B_1E4
C_NEB_6563 = (C_CGS / (6562.8e-8)) * GAMMA_NEB_6563 / ALPHA_B_1E4


def _summarize_sed(L_nu, M_msun, mdot, state, extra_meta):
    Ledd = L_edd(M_msun)
    L_bol = float(np.trapezoid(L_nu, NU_GRID))

    def nuLnu(e_ev):
        nu0 = e_ev * EV_TO_ERG / H_PLANCK
        Lnu0 = float(np.interp(math.log10(nu0), np.log10(NU_GRID), L_nu))
        return nu0 * Lnu0, Lnu0

    lamL5100, _ = nuLnu(12398.4193 / 5100.0)
    lamL6563, _ = nuLnu(12398.4193 / 6563.0)
    lamL2500, Lnu2500 = nuLnu(12398.4193 / 2500.0)
    lamL1495, _ = nuLnu(12398.4193 / 1495.0)
    lamL2222, _ = nuLnu(12398.4193 / 2222.0)
    nuL2keV, Lnu2keV = nuLnu(2000.0)
    alpha_ox = 0.3838 * math.log10(max(Lnu2keV, 1.0e-30) / max(Lnu2500, 1.0e-30))

    def band_L(e1, e2):
        m = (E_EV >= e1) & (E_EV <= e2)
        return float(np.trapezoid(L_nu[m], NU_GRID[m]))

    def Q_above(e_th):
        m = E_EV >= e_th
        return float(np.trapezoid(L_nu[m] / E_ERG[m], NU_GRID[m]))

    Q_H0 = Q_above(13.5984)
    Q_He1 = Q_above(54.4178)
    Q_Ne3 = Q_above(97.11)
    Q_Fe8 = Q_above(235.0)
    L_ion = band_L(13.5984, 1.0e6)

    meta = dict(extra_meta)
    meta.update({
        "M_msun": M_msun, "mdot": mdot, "state": state,
        "L_bol": L_bol, "lambda_Edd": L_bol / Ledd,
        "lamL5100": lamL5100, "lamL6563": lamL6563, "lamL2500": lamL2500,
        "lamL1495": lamL1495, "lamL2222": lamL2222, "nuL2keV": nuL2keV,
        "Lnu2500": Lnu2500, "Lnu2keV": Lnu2keV, "alpha_ox": alpha_ox,
        "K5100": L_bol / max(lamL5100, 1.0e-30),
        "L_05_2": band_L(500.0, 2000.0), "L_2_10": band_L(2000.0, 10000.0), "L_03_10": band_L(300.0, 10000.0),
        "L_ion": L_ion, "Q_H0": Q_H0, "Q_He1": Q_He1, "Q_Ne3": Q_Ne3, "Q_Fe8": Q_Fe8,
        "Q_He1_H0": Q_He1 / max(Q_H0, 1.0e-30),
        "Q_Ne3_H0": Q_Ne3 / max(Q_H0, 1.0e-30),
        "Q_Fe8_H0": Q_Fe8 / max(Q_H0, 1.0e-30),
        "mean_E_ion_eV": (L_ion / max(Q_H0, 1.0e-30)) / EV_TO_ERG,
    })
    return meta


def compute_sed(M_msun, mdot, state="qsosed", r_out_mode="rsg", f_hot_weak=1.0e-3):
    """
    Compute emergent isotropic-equivalent SED L_nu (erg s^-1 Hz^-1) across accretion states:
      - 'qsosed': Kubota & Done (2018) canonical 3-zone (L_diss,hot = 0.02 L_Edd, warm + outer NT)
      - 'corona_weak': Weak hot corona (f_hot = 1e-3 L_bol) + warm Comptonization + outer NT
      - 'bare_nt': Corona-free bare Novikov-Thorne thermal thin disk
      - 'agnslim': Kubota & Done (2019) + Plat+ (2026) fiducial super-Eddington slim disk
      - 'adaf': Low-Eddington heavily truncated thin disk + inner ADAF/RIAF (mdot <= 0.02)
    """
    Ledd = L_edd(M_msun)
    Rg = R_g_cm(M_msun)
    Mdot_edd = Ledd / (ETA_LOCAL_NORM * (C_CGS**2))
    Mdot = mdot * Mdot_edd
    rsg = r_self_gravity(M_msun, mdot, alpha=0.1)
    r_out = max(rsg, 500.0) if r_out_mode == "rsg" else 1.0e5

    L_nu = np.zeros_like(NU_GRID)
    extra = {"r_out": r_out, "r_sg": rsg}

    def F_NT_cgs(r):
        R = r * Rg
        return (3.0 * G_CGS * (M_msun * M_SUN) * Mdot / (8.0 * math.pi * (R**3))) * f_NT_schw(r)

    if state in ("qsosed", "corona_weak", "bare_nt"):
        if state == "bare_nt":
            r_hot = R_ISCO
            r_warm = R_ISCO
            L_hot = 0.0
            Gamma_hot = math.nan
            F_rep_arr = lambda r: np.zeros_like(r)
        else:
            if state == "qsosed":
                if mdot <= 0.0205:
                    return compute_sed(M_msun, mdot, state="adaf", r_out_mode=r_out_mode)
                r_hot = solve_r_hot(mdot, 0.02)
                L_diss_hot = 0.02 * Ledd
                r_warm = min(2.0 * r_hot, r_out)
                H_rg = min(r_hot, 100.0)
            else:
                r_hot = solve_r_hot(mdot, f_hot_weak * mdot)
                L_diss_hot = f_hot_weak * mdot * Ledd
                r_warm = min(max(2.0 * r_hot, 12.0), r_out)
                H_rg = min(r_hot, 10.0)

            kTe_warm, Gamma_warm = 0.2 * KEV_TO_ERG, 2.5
            kTe_hot = 100.0 * KEV_TO_ERG
            r_int = np.geomspace(r_hot, r_out, 400)
            dlnr_int = np.gradient(np.log(r_int))
            F_nt_int = F_NT_cgs(r_int)
            th0 = np.arcsin(np.clip(H_rg / r_int, 0.0, 1.0))
            Theta_pi = (th0 - 0.5 * np.sin(2.0 * th0)) / math.pi
            albedo = 0.3

            L_hot = L_diss_hot * 1.2
            L_seed = 0.2 * L_diss_hot
            for _ in range(40):
                R_cm, H_cm = r_int * Rg, H_rg * Rg
                F_rep = (0.5 * L_hot / (4.0 * math.pi * (R_cm**2 + H_cm**2))) * (H_cm / np.sqrt(R_cm**2 + H_cm**2)) * (1.0 - albedo)
                L_seed = float(np.sum(4.0 * math.pi * (R_cm**2) * (F_nt_int + F_rep) * Theta_pi * dlnr_int))
                L_hot_new = L_diss_hot + L_seed
                if abs(L_hot_new - L_hot) / max(L_hot, 1.0e-30) < 1.0e-7:
                    L_hot = L_hot_new
                    break
                L_hot = L_hot_new

            Gamma_hot = float(np.clip((7.0 / 3.0) * (L_diss_hot / max(L_seed, 1.0e-30)) ** (-0.1), 1.4, 2.8))
            F_rep_arr = lambda r: (0.5 * L_hot / (4.0 * math.pi * ((r * Rg) ** 2 + (H_rg * Rg) ** 2))) * ((H_rg * Rg) / np.sqrt((r * Rg) ** 2 + (H_rg * Rg) ** 2)) * (1.0 - albedo)

            y_warm = 4.0 / ((Gamma_warm + 0.5) ** 2 - 2.25)
            T_rhot = float(((F_NT_cgs(r_hot) + F_rep_arr(r_hot)) / SIGMA_SB) ** 0.25)
            shp_hot = nthcomp_shape(E_ERG, Gamma_hot, K_B * T_rhot * math.exp(min(y_warm, 1.5)), kTe_hot)
            L_nu += (L_hot / np.trapezoid(shp_hot, NU_GRID)) * shp_hot

            if r_warm > r_hot * 1.001:
                rw_grid = np.geomspace(r_hot, r_warm, 70)
                dlnrw = np.gradient(np.log(rw_grid))
                Fw = F_NT_cgs(rw_grid) + F_rep_arr(rw_grid)
                Tw = (Fw / SIGMA_SB) ** 0.25
                dL_ann = 4.0 * math.pi * ((rw_grid * Rg) ** 2) * Fw * dlnrw
                for j in range(len(rw_grid)):
                    shp_w = nthcomp_shape(E_ERG, Gamma_warm, K_B * Tw[j], kTe_warm)
                    L_nu += (dL_ann[j] / np.trapezoid(shp_w, NU_GRID)) * shp_w

        if r_out > r_warm * 1.001:
            rd_grid = np.geomspace(max(r_warm, R_ISCO * 1.0001), r_out, 250)
            dlnrd = np.gradient(np.log(rd_grid))
            Fd = F_NT_cgs(rd_grid) + F_rep_arr(rd_grid)
            Td = (Fd / SIGMA_SB) ** 0.25
            L_nu += planck_Bnu(NU_GRID[:, None], Td[None, :]) @ (4.0 * (math.pi**2) * ((rd_grid * Rg) ** 2) * dlnrd)

        T_max = float(((np.max(F_NT_cgs(np.geomspace(R_ISCO + 0.05, 80.0, 400)))) / SIGMA_SB) ** 0.25)
        extra.update({"r_hot": r_hot, "r_warm": r_warm, "Gamma_hot": Gamma_hot, "L_hot": L_hot, "T_max_K": T_max})

    elif state == "agnslim":
        if mdot <= 6.0:
            r_in = R_ISCO
        elif mdot <= 100.0:
            r_in = R_ISCO * (mdot / 6.0) ** (math.log(2.0 / R_ISCO) / math.log(100.0 / 6.0))
        else:
            r_in = 2.0
        r_hot, r_warm = 10.0, 20.0
        Gamma_warm, kTe_warm = 2.7, 0.2 * KEV_TO_ERG
        Gamma_hot, kTe_hot = 2.4, 100.0 * KEV_TO_ERG
        mdot_crit = 2.384

        def F_slim_cgs(r):
            R = r * Rg
            F_edd = Ledd / (4.0 * math.pi * (R**2))
            F_nt = np.where(r > R_ISCO, (3.0 * G_CGS * (M_msun * M_SUN) * Mdot / (8.0 * math.pi * (R**3))) * f_NT_schw(np.maximum(r, R_ISCO)), F_edd)
            if mdot <= mdot_crit:
                return F_nt
            elif mdot < 6.0:
                F_nt_crit = np.where(r > R_ISCO, (3.0 * G_CGS * (M_msun * M_SUN) * (mdot_crit * Mdot_edd) / (8.0 * math.pi * (R**3))) * f_NT_schw(np.maximum(r, R_ISCO)), F_edd)
                expo = np.log(np.maximum(F_edd / np.maximum(F_nt_crit, 1.0e-30), 1.0e-30)) / math.log(6.0 / mdot_crit)
                F_interp = F_nt_crit * (mdot / mdot_crit) ** expo
                return np.where(F_nt > F_edd, np.minimum(F_nt, np.maximum(F_edd, F_interp)), F_nt)
            else:
                return np.minimum(F_nt, F_edd)

        rh_grid = np.geomspace(r_in * 1.001, r_hot, 100)
        Fh = F_slim_cgs(rh_grid)
        L_hot = float(np.sum(4.0 * math.pi * ((rh_grid * Rg) ** 2) * Fh * np.gradient(np.log(rh_grid))))
        T_rhot = float((F_slim_cgs(np.array([r_hot]))[0] / SIGMA_SB) ** 0.25)
        y_warm = 4.0 / ((Gamma_warm + 0.5) ** 2 - 2.25)
        shp_hot = nthcomp_shape(E_ERG, Gamma_hot, K_B * T_rhot * math.exp(min(y_warm, 1.5)), kTe_hot)
        L_nu += (L_hot / np.trapezoid(shp_hot, NU_GRID)) * shp_hot

        rw_grid = np.geomspace(r_hot, r_warm, 70)
        Fw = F_slim_cgs(rw_grid)
        Tw = (Fw / SIGMA_SB) ** 0.25
        dL_w = 4.0 * math.pi * ((rw_grid * Rg) ** 2) * Fw * np.gradient(np.log(rw_grid))
        for j in range(len(rw_grid)):
            shp_w = nthcomp_shape(E_ERG, Gamma_warm, K_B * Tw[j], kTe_warm)
            L_nu += (dL_w[j] / np.trapezoid(shp_w, NU_GRID)) * shp_w

        rd_grid = np.geomspace(r_warm, r_out, 250)
        Fd = F_slim_cgs(rd_grid)
        Td = (Fd / SIGMA_SB) ** 0.25
        L_nu += planck_Bnu(NU_GRID[:, None], Td[None, :]) @ (4.0 * (math.pi**2) * ((rd_grid * Rg) ** 2) * np.gradient(np.log(rd_grid)))
        extra.update({"r_hot": r_hot, "r_warm": r_warm, "Gamma_hot": Gamma_hot, "L_hot": L_hot, "T_max_K": float(np.max(Tw))})

    elif state == "adaf":
        mdot_crit = 0.02
        r_tr = min(100.0 * (mdot_crit / max(mdot, 1.0e-6)), r_out)
        L_outer = 0.0
        if r_out > r_tr * 1.05:
            rd_grid = np.geomspace(r_tr, r_out, 200)
            dlnrd = np.gradient(np.log(rd_grid))
            Fd = F_NT_cgs(rd_grid)
            Td = (Fd / SIGMA_SB) ** 0.25
            L_nu += planck_Bnu(NU_GRID[:, None], Td[None, :]) @ (4.0 * (math.pi**2) * ((rd_grid * Rg) ** 2) * dlnrd)
            L_outer = float(np.sum(4.0 * math.pi * ((rd_grid * Rg) ** 2) * Fd * dlnrd))

        L_avail_in = max(mdot * Ledd - L_outer, 0.0)
        L_hot = min(mdot / mdot_crit, 1.0) * L_avail_in
        nu_syn = 1.0e12 * ((M_msun / 1.0e8) ** (-0.5)) * ((max(mdot, 1.0e-6) / 1.0e-3) ** 0.5)
        Gamma_adaf = 1.70
        shp_adaf = nthcomp_shape(E_ERG, Gamma_adaf, H_PLANCK * nu_syn, 100.0 * KEV_TO_ERG)
        L_nu += (L_hot / np.trapezoid(shp_adaf, NU_GRID)) * shp_adaf
        T_tr = float((F_NT_cgs(r_tr) / SIGMA_SB) ** 0.25)
        extra.update({"r_hot": r_tr, "r_warm": r_tr, "Gamma_hot": Gamma_adaf, "L_hot": L_hot, "T_max_K": T_tr})

    meta = _summarize_sed(L_nu, M_msun, mdot, state, extra)
    return meta, L_nu


def compute_truncated_disk_sed(M_msun, L_bol_target, r_tr, Gamma=1.70):
    """
    Hybrid mildly truncated thin disk (r >= r_tr) + inner hard Comptonized corona (Gamma=1.7, kTe=100 keV)
    matched to fixed L_bol_target. Used to test sub-0.02 IMBH benchmarks (RGG 118, NGC 4395 at 3.6e5 Msun).
    """
    Ledd = L_edd(M_msun)
    Rg = R_g_cm(M_msun)
    md = L_bol_target / Ledd
    Mdot = md * Ledd / (ETA_LOCAL_NORM * (C_CGS**2))
    rsg = r_self_gravity(M_msun, md, alpha=0.1)
    r_out = max(rsg, 500.0)

    L_nu = np.zeros_like(NU_GRID)
    L_disk = 0.0
    if r_out > r_tr * 1.01:
        rd = np.geomspace(max(r_tr, R_ISCO * 1.0001), r_out, 250)
        dlnr = np.gradient(np.log(rd))
        Fd = (3.0 * G_CGS * (M_msun * M_SUN) * Mdot / (8.0 * math.pi * ((rd * Rg) ** 3))) * f_NT_schw(rd)
        Td = (Fd / SIGMA_SB) ** 0.25
        L_nu_d = planck_Bnu(NU_GRID[:, None], Td[None, :]) @ (4.0 * (math.pi**2) * ((rd * Rg) ** 2) * dlnr)
        L_disk = float(np.trapezoid(L_nu_d, NU_GRID))
        L_nu += L_nu_d

    L_hard = max(L_bol_target - L_disk, 0.0)
    nu_syn = 1.0e12 * ((M_msun / 1.0e8) ** (-0.5)) * ((max(md, 1.0e-6) / 1.0e-3) ** 0.5)
    shp = nthcomp_shape(E_ERG, Gamma, H_PLANCK * nu_syn, 100.0 * KEV_TO_ERG)
    L_nu += (L_hard / np.trapezoid(shp, NU_GRID)) * shp

    F_tr = (3.0 * G_CGS * (M_msun * M_SUN) * Mdot / (8.0 * math.pi * ((r_tr * Rg) ** 3))) * f_NT_schw(r_tr)
    T_tr = float((F_tr / SIGMA_SB) ** 0.25)
    meta = _summarize_sed(L_nu, M_msun, md, f"trunc_{r_tr:.1f}", {
        "r_hot": r_tr, "r_warm": r_tr, "L_disk": L_disk, "L_hot": L_hard, "T_tr_K": T_tr, "r_out": r_out, "r_sg": rsg,
    })
    return meta, L_nu


def match_lbol(M_msun, L_bol_target, state):
    """Solve for mdot such that compute_sed(M_msun, mdot, state) reproduces L_bol_target exactly."""
    lo = math.log10(0.0206) if state == "qsosed" else -4.5
    hi = math.log10(0.0200) if state == "adaf" else 0.5

    def fn(log_md):
        m, _ = compute_sed(M_msun, 10.0**log_md, state=state)
        return math.log10(max(m["L_bol"], 1.0)) - math.log10(L_bol_target)

    md = 10.0 ** optimize.brentq(fn, lo, hi, xtol=1e-5)
    m, L_nu = compute_sed(M_msun, md, state=state)
    return md, m, L_nu


# =============================================================================
# 3. BLR FORMATION THRESHOLDS, FRADO, PHOTOIONIZATION & VIRIAL CALIBRATIONS
# =============================================================================
def blr_thresholds(M_msun, Z_sol=0.3, alpha_disk=0.1, eta=ETA_LOCAL_NORM):
    """Critical Eddington ratios for physical BLR formation criteria."""
    return {
        "md_adaf_kd18": 0.02,
        "md_adaf_t11": 0.01,
        "md_nic_6": eta * ((6.0 / 15.2) ** (21.0 / 16.0)) * ((alpha_disk * M_msun) ** (-1.0 / 8.0)),
        "lam_eh09": (5.0e39 * ((M_msun / 1.0e7) ** (2.0 / 3.0))) / L_edd(M_msun),
        "md_bl18_dustfree": 0.025 / Z_sol,
        "md_bl18_partial": 0.0065 / Z_sol,
    }


def bl18_covering_factor(M_msun, L_bol, Z_sol=1.0, eps=ETA_SCHW_INF):
    """
    Baskin & Laor (2018) Eq. (33) [eq:HR11] & dynamic factor 0.23/0.14 = 1.643:
      (H/R)_stat = 0.013 * L_46^0.18 * M_8^0.15 * eps^-0.67 * (Z/Zsun)^0.51
    """
    L46 = L_bol / 1.0e46
    M8 = M_msun / 1.0e8
    hr_stat = 0.013 * (L46**0.18) * (M8**0.15) * (eps ** (-0.67)) * (Z_sol**0.51)
    hr_dyn = (0.23 / 0.14) * hr_stat
    return hr_stat, hr_dyn, hr_stat / math.sqrt(1.0 + hr_stat**2), hr_dyn / math.sqrt(1.0 + hr_dyn**2)


def blr_observables(meta, fc=0.30, C_loc=1.2583, Phi_BLR=1.0e20, f_vir=1.075, f_fib=0.30, ML_r=1.0):
    """
    Compute conditional BLR sizes (R_ion(Phi_BLR), R_sub, R_bentz), Keplerian FWHM, L_Ha,
    intrinsic/nebular/host-diluted EWs, and single-epoch virial mass offsets (Reines+13, GH05).
    """
    M = meta["M_msun"]
    L_bol = meta["L_bol"]
    Q_H0 = meta["Q_H0"]
    lamL5100 = meta["lamL5100"]
    lamL6563 = meta["lamL6563"]

    R_ion_cm = math.sqrt(max(Q_H0, 1.0e-30) / (4.0 * math.pi * Phi_BLR))
    R_sub_cm = 0.1 * math.sqrt(max(L_bol, 1.0e-30) / 1.0e46) * PC_TO_CM
    R_bentz_disk_cm = (10.0 ** (1.527 + 0.533 * math.log10(max(lamL5100, 1.0e-30) / 1.0e44))) * LD_TO_CM

    L51_neb = fc * C_NEB_5100 * Q_H0
    L65_neb = fc * C_NEB_6563 * Q_H0
    R_bentz_tot_cm = (10.0 ** (1.527 + 0.533 * math.log10(max(lamL5100 + L51_neb, 1.0e-30) / 1.0e44))) * LD_TO_CM

    def fwhm(R_cm):
        return math.sqrt(G_CGS * (M * M_SUN) / (f_vir * max(R_cm, 1.0))) / 1.0e5

    fwhm_ion = fwhm(R_ion_cm)
    fwhm_sub = fwhm(R_sub_cm)

    L_Ha = fc * C_loc * CASEB_HA_COEFF * Q_H0
    EW_disk = L_Ha / (max(lamL6563, 1.0e-30) / 6562.8)
    EW_disk_neb = L_Ha / (max(lamL6563 + L65_neb, 1.0e-30) / 6562.8)

    # Host-galaxy dilution via Greene, Strader & Ho (2020) Table 1 (All, limits):
    # log M_BH = 7.43 + 1.61 * log(M_* / 3e10 Msun)
    logMstar = math.log10(3.0e10) + (math.log10(M) - 7.43) / 1.61
    Mstar = 10.0**logMstar
    lamL6563_host = f_fib * 0.5 * (Mstar / ML_r) * L_SUN
    EW_obs = L_Ha / ((lamL6563 + L65_neb + lamL6563_host) / 6562.8)

    # Single-epoch virial BH mass estimators (Reines+ 2013 Eq. 5 & Greene & Ho 2005 Eq. 6)
    logM_R13 = 6.57 + 0.47 * math.log10(max(L_Ha, 1.0e-30) / 1.0e42) + 2.06 * math.log10(max(fwhm_ion, 1.0) / 1.0e3)
    logM_GH05 = math.log10(2.0e6) + 0.55 * math.log10(max(L_Ha, 1.0e-30) / 1.0e42) + 2.06 * math.log10(max(fwhm_ion, 1.0) / 1.0e3)

    return {
        "R_ion_ld": R_ion_cm / LD_TO_CM,
        "R_ion_min": R_ion_cm / LM_TO_CM,
        "R_sub_ld": R_sub_cm / LD_TO_CM,
        "R_sub_min": R_sub_cm / LM_TO_CM,
        "R_bentz_disk_ld": R_bentz_disk_cm / LD_TO_CM,
        "R_bentz_disk_min": R_bentz_disk_cm / LM_TO_CM,
        "R_bentz_tot_min": R_bentz_tot_cm / LM_TO_CM,
        "R_ion_over_bentz_disk": R_ion_cm / R_bentz_disk_cm,
        "R_ion_over_bentz_tot": R_ion_cm / R_bentz_tot_cm,
        "fwhm_ion": fwhm_ion,
        "fwhm_sub": fwhm_sub,
        "L_Ha": L_Ha,
        "Lbol_LHa": L_bol / max(L_Ha, 1.0e-30),
        "L51_neb": L51_neb,
        "L51_neb_over_disk": L51_neb / max(lamL5100, 1.0e-30),
        "L65_neb_over_disk": L65_neb / max(lamL6563, 1.0e-30),
        "EW_disk": EW_disk,
        "EW_disk_neb": EW_disk_neb,
        "EW_obs": EW_obs,
        "logMstar": logMstar,
        "dlogM_R13": logM_R13 - math.log10(M),
        "dlogM_GH05": logM_GH05 - math.log10(M),
    }


def main():
    t0 = time.time()
    print("=" * 90)
    print("PC-004043 STANDALONE VERIFICATION SUITE (REVISED)")
    print("=" * 90)

    # -------------------------------------------------------------------------
    # CHECK 1: Fundamental Physics & Published SMBH / POX 52 Benchmarks
    # -------------------------------------------------------------------------
    print("\n[1] FUNDAMENTAL IDENTITIES & PUBLISHED SMBH / POX 52 BENCHMARKS")
    rh_005 = solve_r_hot(0.05, 0.02)
    rh_050 = solve_r_hot(0.50, 0.02)
    rs_slim = np.geomspace(6.01, 200.0, 20000)
    md_crit_arr = 2.0 * ETA_SCHW_INF * rs_slim / (3.0 * f_NT_schw(rs_slim))
    idx_mc = int(np.argmin(md_crit_arr))
    md_crit_kd19, r_crit_kd19 = float(md_crit_arr[idx_mc]), float(rs_slim[idx_mc])
    print(f"  NT local norm = {ETA_LOCAL_NORM:.6f}, eta_inf = {ETA_SCHW_INF:.6f}")
    print(f"  KD18 r_hot benchmark: mdot=0.05 -> {rh_005:.2f} R_g (pub: 23), mdot=0.50 -> {rh_050:.2f} R_g (pub: 9)")
    print(f"  KD19 slim-disk onset: mdot_crit = {md_crit_kd19:.3f} at r = {r_crit_kd19:.2f} R_g (pub: 2.39 at 17.5)")
    assert abs(rh_005 - 23.0) < 1.0 and abs(rh_050 - 9.0) < 0.5
    assert abs(md_crit_kd19 - 2.39) < 0.02 and abs(r_crit_kd19 - 17.5) < 0.2

    g5695, _, _ = gamma_HI_nebular(5695.0, T=1.0e4)
    ew_caseB_ceil = 6562.8 * (CASEB_HA_COEFF / C_NEB_6563)
    neb_to_ha_ratio = C_NEB_6563 / CASEB_HA_COEFF
    print(f"  Nebular gamma_nu (10^4 K): 5695A={g5695:.3e} (O&F06 Table 4.9: 5.46e-40), 5100A={GAMMA_NEB_5100:.2e}, 6563A={GAMMA_NEB_6563:.2e}")
    print(f"  Case-B nebular continuum: lamL6563_neb/L_Ha_CaseB = {neb_to_ha_ratio:.2f} -> EW_max(CaseB) = {ew_caseB_ceil:.0f} A")
    assert abs(g5695 / 5.46e-40 - 1.0) < 0.02

    anc, _ = compute_sed(1.0e8, 0.20, state="qsosed")
    logL2500_a, logL2keV_a = math.log10(anc["Lnu2500"]), math.log10(anc["Lnu2keV"])
    # Lusso & Risaliti (2017, A&A 602, A79; quoted in KD18 Eq. 6) & Lusso & Risaliti (2016, ApJ 819, 154 Table 2)
    logL2keV_LR17 = 25.0 + 0.633 * (logL2500_a - 25.0) - 1.959
    logL2keV_LR16 = 0.642 * logL2500_a + 6.965
    LHa_GH05_a = 5.25e42 * ((anc["lamL5100"] / 1.0e44) ** 1.157)
    C_LOC = LHa_GH05_a / (0.30 * CASEB_HA_COEFF * anc["Q_H0"])
    print(f"  SMBH anchor (10^8 Msun, mdot=0.20): K5100={anc['K5100']:.1f}, logL2keV={logL2keV_a:.2f} vs LR17={logL2keV_LR17:.2f} ({logL2keV_a-logL2keV_LR17:+.2f} dex), LR16={logL2keV_LR16:.2f} ({logL2keV_a-logL2keV_LR16:+.2f} dex)")
    print(f"  Dense-BLR LOC calibration factor C_LOC = {C_LOC:.4f} (anchored to Greene & Ho 2005 Eq. 1 at f_c=0.30) -> EW_max(LOC) = {C_LOC*ew_caseB_ceil:.0f} A")
    assert abs(logL2keV_a - logL2keV_LR17) < 0.10 and abs(logL2keV_a - logL2keV_LR16) < 0.10
    assert 1.1 < C_LOC < 1.5

    rm_nt, _ = compute_sed(1.0e4, 0.20, state="bare_nt", r_out_mode="1e5")
    rel_err = abs(rm_nt["L_bol"] - 0.20 * L_edd(1.0e4)) / (0.20 * L_edd(1.0e4))
    print(f"  Bare NT energy conservation (10^4 Msun, mdot=0.2, r_out=1e5): rel_err = {rel_err:.4e}")
    assert rel_err < 0.02

    pox_fit, _ = compute_sed(4.2e5, 1.00, state="qsosed")
    print(f"  POX 52 4-band SED match (4.2e5, md=1.00): 5100A={math.log10(pox_fit['lamL5100']):.2f} (obs 41.51-41.75), "
          f"2222A={math.log10(pox_fit['lamL2222']):.2f} (obs 42.40), 1495A={math.log10(pox_fit['lamL1495']):.2f} (obs 42.56), "
          f"2keV={math.log10(pox_fit['nuL2keV']):.2f} (obs 41.59)")
    print(f"    => True EUV-integrated log(L_bol) = {math.log10(pox_fit['L_bol']):.2f} vs Elvis+94 template 43.11 (bias = +{math.log10(pox_fit['L_bol'])-43.11:.2f} dex, {pox_fit['L_bol']/1.3e43:.1f}x)")
    assert 41.50 <= math.log10(pox_fit["lamL5100"]) <= 41.80
    assert abs(math.log10(pox_fit["lamL2222"]) - 42.40) < 0.25
    assert abs(math.log10(pox_fit["lamL1495"]) - 42.56) < 0.20
    assert abs(math.log10(pox_fit["nuL2keV"]) - 41.59) < 0.15

    # -------------------------------------------------------------------------
    # CHECK 2: Multi-State IMBH SED & Ionizing Continuum Atlas (10^3 - 10^5 Msun)
    # -------------------------------------------------------------------------
    print("\n[2] MULTI-STATE IMBH SED & IONIZING CONTINUUM ATLAS (10^3 - 10^5 Msun vs 10^8 Msun)")
    print(f"  {'State':11s} {'logM':>4} {'mdot':>6} {'logLbol':>7} {'K5100':>7} {'logQ_H0':>7} {'HeII/HI':>7} {'NeV/HI':>7} {'FeX/HI':>7} {'<Eion>':>6} {'a_ox':>6} {'logL05_2':>8}")
    atlas = {}
    for st, mds in [("adaf", [1e-3, 1e-2]), ("qsosed", [0.05, 0.20, 1.0]), ("bare_nt", [0.05, 0.20, 1.0]), ("agnslim", [3.0, 10.0])]:
        for M in [1e3, 1e4, 1e5, 1e8]:
            for md in mds:
                r, _ = compute_sed(M, md, state=st)
                atlas[(st, int(round(math.log10(M))), md)] = r
                if (st == "qsosed" and M in (1e3, 1e4, 1e5, 1e8)) or \
                   (st == "adaf" and ((M == 1e3 and md == 1e-3) or (M == 1e4 and md == 1e-2))) or \
                   (st == "bare_nt" and ((M == 1e4 and md in (0.05, 0.20)) or (M == 1e5 and md == 0.05))) or \
                   (st == "agnslim" and M in (1e3, 1e4)):
                    print(f"  {st:11s} {math.log10(M):4.1f} {md:6.3f} {math.log10(r['L_bol']):7.2f} {r['K5100']:7.1f} "
                          f"{math.log10(max(r['Q_H0'],1)):7.2f} {r['Q_He1_H0']:7.4f} {r['Q_Ne3_H0']:7.4f} {r['Q_Fe8_H0']:7.5f} "
                          f"{r['mean_E_ion_eV']:6.1f} {r['alpha_ox']:6.2f} {math.log10(max(r['L_05_2'],1)):8.2f}")

    r_rj3, _ = compute_sed(1e3, 0.20, state="bare_nt", r_out_mode="1e5")
    r_rj8, _ = compute_sed(1e8, 0.20, state="bare_nt", r_out_mode="1e5")
    slope_K5100_M = math.log10(r_rj3["K5100"] / r_rj8["K5100"]) / (3.0 - 8.0)
    he_boost_1e4 = atlas[("qsosed", 4, 0.20)]["Q_He1_H0"] / atlas[("qsosed", 8, 0.20)]["Q_He1_H0"]
    he_boost_1e3 = atlas[("qsosed", 3, 1.0)]["Q_He1_H0"] / atlas[("qsosed", 8, 1.0)]["Q_He1_H0"]
    print(f"  Asymptotic bare-disk K5100 vs M_BH slope (10^3 -> 10^8 Msun): {slope_K5100_M:.4f} (analytic: -1/3 = -0.3333)")
    print(f"  He II ionizing hardness surge Q(He+)/Q(H0): {he_boost_1e4:.2f}x at 10^4 (md=0.2), {he_boost_1e3:.2f}x at 10^3 (md=1.0)")
    assert abs(slope_K5100_M - (-1.0 / 3.0)) < 0.02
    assert he_boost_1e4 > 5.0 and he_boost_1e3 > 8.0

    # -------------------------------------------------------------------------
    # CHECK 3: Thermal Soft-X-Ray Floor for eROSITA (Arcodia+ 2024 Audit)
    # -------------------------------------------------------------------------
    print("\n[3] THERMAL eROSITA FLOOR (L_0.5-2keV = 10^39 erg/s) vs ARCODIA+ (2024)")
    erosita_thresh = {}
    for logM in [3.0, 3.5, 4.0, 4.5, 5.0]:
        M = 10.0**logM
        md_th = 10.0 ** optimize.brentq(lambda lmd: math.log10(max(compute_sed(M, 10.0**lmd, state="bare_nt")[0]["L_05_2"], 1.0)) - 39.0, -3.0, 0.5, xtol=1e-3)
        erosita_thresh[logM] = md_th
        r_q05, _ = compute_sed(M, 0.05, state="qsosed")
        r_b05, _ = compute_sed(M, 0.05, state="bare_nt")
        r_q20, _ = compute_sed(M, 0.20, state="qsosed")
        r_b20, _ = compute_sed(M, 0.20, state="bare_nt")
        print(f"  logM={logM:.1f}: bare-NT >= 10^39 erg/s for mdot >= {md_th:.3f} | "
              f"md=0.05: qso={math.log10(r_q05['L_05_2']):5.2f} bare={math.log10(max(r_b05['L_05_2'],1)):5.2f} (d={math.log10(r_q05['L_05_2']/max(r_b05['L_05_2'],1)):4.2f}) | "
              f"md=0.20: qso={math.log10(r_q20['L_05_2']):5.2f} bare={math.log10(max(r_b20['L_05_2'],1)):5.2f} (d={math.log10(r_q20['L_05_2']/max(r_b20['L_05_2'],1)):4.2f})")
    assert erosita_thresh[3.0] < 0.15 and erosita_thresh[4.0] < 0.15 and erosita_thresh[5.0] > 0.20

    # -------------------------------------------------------------------------
    # CHECK 4: Benchmark Contradiction Audit & Truncated-Disk Ionization (Request 1)
    # -------------------------------------------------------------------------
    print("\n[4] BENCHMARK CONTRADICTION AUDIT & SUB-0.02 DISK PERSISTENCE (REQUEST 1)")
    # 4a. RGG 118 (Baldassare+ 2015, arXiv:1506.07531):
    #     M = 5.0e4 Msun (2.7-6.2e4), L_2-10 = 4.0e39, L_bol = 4.0e40 (K_X=10) -> lam_Edd = 0.00636,
    #     obs L_Ha = 3.5e38 (3-4e38), obs FWHM = 790 km/s (543-855)
    M_rgg, Lbol_rgg, LHa_rgg, L210_rgg = 5.0e4, 4.0e40, 3.5e38, 4.0e39
    lam_rgg = Lbol_rgg / L_edd(M_rgg)
    md_rgg_adaf, m_rgg_adaf, _ = match_lbol(M_rgg, Lbol_rgg, "adaf")
    ob_rgg_adaf = blr_observables(m_rgg_adaf, fc=0.30, C_loc=C_LOC)
    fc_rgg_adaf = LHa_rgg / (C_LOC * CASEB_HA_COEFF * m_rgg_adaf["Q_H0"])
    m_rgg_adaf_sq, _ = compute_sed(M_rgg, math.sqrt(0.02 * lam_rgg), "adaf")
    LHa_rgg_adaf_sq = blr_observables(m_rgg_adaf_sq, fc=0.30, C_loc=C_LOC)["L_Ha"]

    md_rgg_bnt, m_rgg_bnt, _ = match_lbol(M_rgg, Lbol_rgg, "bare_nt")
    ob_rgg_bnt = blr_observables(m_rgg_bnt, fc=0.30, C_loc=C_LOC)
    fc_rgg_bnt = LHa_rgg / (C_LOC * CASEB_HA_COEFF * m_rgg_bnt["Q_H0"])

    # Mildly truncated disk matching BOTH L_bol=4e40 and Chandra L_2-10=4e39
    rtr_rgg = optimize.brentq(lambda r: compute_truncated_disk_sed(M_rgg, Lbol_rgg, r)[0]["L_2_10"] - L210_rgg, 6.1, 200.0)
    m_rgg_tr, _ = compute_truncated_disk_sed(M_rgg, Lbol_rgg, rtr_rgg)
    fc_rgg_tr = LHa_rgg / (C_LOC * CASEB_HA_COEFF * m_rgg_tr["Q_H0"])
    rtr_rgg_max = optimize.brentq(lambda r: LHa_rgg / (C_LOC * CASEB_HA_COEFF * compute_truncated_disk_sed(M_rgg, Lbol_rgg, r)[0]["Q_H0"]) - 1.0, 6.1, 200.0)

    print(f"  RGG 118 (M=5.0e4, L_bol=4.0e40, lam_Edd={lam_rgg:.4f} < 0.02; obs L_Ha=3.5e38, L_2-10=4.0e39, FWHM=790):")
    print(f"    Heavy-trunc ADAF (matched L_bol, md={md_rgg_adaf:.4f}, r_tr={m_rgg_adaf['r_hot']:.1f} R_g): "
          f"L_Ha(fc=0.3)={ob_rgg_adaf['L_Ha']:.2e} ({LHa_rgg/ob_rgg_adaf['L_Ha']:.1f}x low), fc_req={fc_rgg_adaf:.2f} (>1, FAILS)")
    print(f"    Heavy-trunc ADAF (md=sqrt(0.02*lam)={math.sqrt(0.02*lam_rgg):.4f}, L_bol={m_rgg_adaf_sq['L_bol']:.2e}): L_Ha(fc=0.3)={LHa_rgg_adaf_sq:.2e}")
    print(f"    Untrunc bare_NT  (matched L_bol, md={md_rgg_bnt:.4f}): L_Ha(fc=0.3)={ob_rgg_bnt['L_Ha']:.2e}, fc_req={fc_rgg_bnt:.3f} (<=1), FWHM(Phi20)={ob_rgg_bnt['fwhm_ion']:.0f} km/s")
    print(f"    Mild-trunc disk+corona matching L_2-10=4.0e39: r_tr={rtr_rgg:.1f} R_g (r_tr,max={rtr_rgg_max:.1f} R_g for fc<=1), "
          f"L_disk/L_bol={m_rgg_tr['L_disk']/Lbol_rgg:.3f}, L_Ha(0.3)={0.3*C_LOC*CASEB_HA_COEFF*m_rgg_tr['Q_H0']:.2e}, fc_req={fc_rgg_tr:.3f} (<=1)")
    assert fc_rgg_adaf > 1.5 and fc_rgg_bnt < 0.5 and fc_rgg_tr < 1.0

    # Compare T_eff(30 R_g) at mdot=0.0064 for IMBH vs SMBH (explains why truncated IMBH disks still ionize H!)
    T30_imbh = compute_truncated_disk_sed(5.0e4, 0.0064 * L_edd(5.0e4), 30.0)[0]["T_tr_K"]
    T30_p05 = compute_truncated_disk_sed(3.6e5, 0.0064 * L_edd(3.6e5), 30.0)[0]["T_tr_K"]
    T30_smbh = compute_truncated_disk_sed(1.0e8, 0.0064 * L_edd(1.0e8), 30.0)[0]["T_tr_K"]
    print(f"  Why truncated IMBH disks stay H-ionizing (at r_tr=30 R_g, mdot=0.0064):")
    print(f"    T_eff(30 R_g): 5e4 Msun -> {T30_imbh:.0f} K (2.82kT={2.82*K_B*T30_imbh/EV_TO_ERG:.1f} eV) | "
          f"3.6e5 Msun -> {T30_p05:.0f} K ({2.82*K_B*T30_p05/EV_TO_ERG:.1f} eV) | "
          f"1e8 Msun -> {T30_smbh:.0f} K ({2.82*K_B*T30_smbh/EV_TO_ERG:.1f} eV)")
    assert 2.82 * K_B * T30_imbh / EV_TO_ERG > 30.0 and 2.82 * K_B * T30_smbh / EV_TO_ERG < 6.0

    # 4b. NGC 4395 at 3.6e5 Msun (Peterson+05) & 9.1e3 Msun (Woo+19) & 1.7e4 Msun (Cho+21)
    # Verified observed broad L_Ha at D=4.4 Mpc: 1.43e38 (Reines+13 SDSS, log=38.15), 2.60e38 (Kraemer+99 obs; 2.91e38 dereddened)
    LHa_4395_R13 = 1.43e38
    LHa_4395_K99 = 2.60e38
    Lbol_4395 = 5.40e40
    md_p05_adaf, m_p05_adaf, _ = match_lbol(3.6e5, Lbol_4395, "adaf")
    fc_p05_adaf_r13 = LHa_4395_R13 / (C_LOC * CASEB_HA_COEFF * m_p05_adaf["Q_H0"])
    m_p05_tr30, _ = compute_truncated_disk_sed(3.6e5, Lbol_4395, 30.0)
    fc_p05_tr30_r13 = LHa_4395_R13 / (C_LOC * CASEB_HA_COEFF * m_p05_tr30["Q_H0"])
    fc_p05_tr30_k99 = LHa_4395_K99 / (C_LOC * CASEB_HA_COEFF * m_p05_tr30["Q_H0"])

    m_w19_raw, _ = compute_sed(9.1e3, 0.047, "qsosed")
    ob_w19_raw = blr_observables(m_w19_raw, fc=0.30, C_loc=C_LOC, Phi_BLR=1.0e20)
    md_w19_eq, m_w19_eq, _ = match_lbol(9.1e3, Lbol_4395, "qsosed")
    ob_w19_eq = blr_observables(m_w19_eq, fc=0.245, C_loc=C_LOC, Phi_BLR=1.0e20)
    ew_4395_z03 = blr_observables(m_w19_eq, fc=0.245, C_loc=C_LOC, f_fib=0.30)["EW_obs"]
    ew_4395_local = blr_observables(m_w19_eq, fc=0.245, C_loc=C_LOC, f_fib=0.01)["EW_obs"]

    print(f"  NGC 4395 (P05, 3.6e5 Msun, lam_Edd={Lbol_4395/L_edd(3.6e5):.4f} << 0.02; obs L_Ha=1.43-2.60e38):")
    print(f"    Heavy-trunc ADAF (r_tr={m_p05_adaf['r_hot']:.0f} R_g): L_Ha(0.3)={0.3*C_LOC*CASEB_HA_COEFF*m_p05_adaf['Q_H0']:.2e}, fc_req(R13)={fc_p05_adaf_r13:.2f} (>1, FAILS)")
    print(f"    Mild-trunc r_tr=30 R_g (L_2-10={m_p05_tr30['L_2_10']:.2e}): fc_req(R13)={fc_p05_tr30_r13:.3f}, fc_req(K99)={fc_p05_tr30_k99:.3f} (both <=1)")
    print(f"  NGC 4395 (Woo+19, 9.1e3 Msun, obs tau=83+-14 min, obs FWHM=1003+-3 km/s):")
    print(f"    Prev model at Phi=1e20 (md=0.047, Lbol={m_w19_raw['L_bol']:.2e}): R_ion={ob_w19_raw['R_ion_min']:.1f} min ({ob_w19_raw['R_ion_min']/83.0:.2f}x obs), FWHM={ob_w19_raw['fwhm_ion']:.1f} km/s (<500 cut!)")
    print(f"    Fiber-dilution aperture bias (9.1e3 Msun, fc=0.245): EW_obs(f_fib=0.30, z~0.03)={ew_4395_z03:.1f} A vs EW_obs(f_fib=0.01, D=4.4 Mpc)={ew_4395_local:.1f} A")
    assert abs(ob_w19_raw["R_ion_min"] - 314.3) < 1.0 and abs(ob_w19_raw["fwhm_ion"] - 445.8) < 1.0

    # Non-dusty BLR formation thresholds (Nicastro 2000, Elitzur & Ho 2009) across mass & benchmarks
    print("  Physical non-dusty BLR thresholds (Nicastro 2000 r_tr>6 & Elitzur & Ho 2009):")
    for lM in [3.0, 4.0, 5.0, 8.0]:
        th = blr_thresholds(10.0**lM, Z_sol=0.3)
        print(f"    logM={lM:.1f}: Nicastro mdot_crit={th['md_nic_6']:.4f} | EH09 lam_crit={th['lam_eh09']:.2e} | BL18(Z=0.3) dust-free>{th['md_bl18_dustfree']:.4f}")
    th_rgg = blr_thresholds(M_rgg, Z_sol=0.3)
    th_p05 = blr_thresholds(3.6e5, Z_sol=0.5)
    th_w19 = blr_thresholds(9.1e3, Z_sol=0.5)
    print(f"    Benchmark margins vs EH09: RGG 118={lam_rgg/th_rgg['lam_eh09']:.0f}x above | NGC 4395(3.6e5)={(Lbol_4395/L_edd(3.6e5))/th_p05['lam_eh09']:.0f}x | NGC 4395(9.1e3)={(Lbol_4395/L_edd(9.1e3))/th_w19['lam_eh09']:.0f}x")

    # -------------------------------------------------------------------------
    # CHECK 5: Conditional Phi_H Sensitivity & Woo+19 NGC 4395 Lag Test (Request 2)
    # -------------------------------------------------------------------------
    print("\n[5] CONDITIONAL Phi_H SENSITIVITY & WOO+19 NGC 4395 LAG CALIBRATION (REQUEST 2)")
    # 5a. Direct NGC 4395 lag calibration (tau = 83 +/- 14 min, Woo+19 arXiv:1905.00145)
    R_83_cm = 83.0 * LM_TO_CM
    R_69_cm = 69.0 * LM_TO_CM
    R_97_cm = 97.0 * LM_TO_CM
    f_fwhm_woo = 4.47 / (2.0 * math.sqrt(2.0 * math.log(2.0))) ** 2  # 0.806

    md_c21_eq, m_c21_eq, _ = match_lbol(1.7e4, Lbol_4395, "qsosed")
    md_c21_hi, m_c21_hi, _ = match_lbol(1.7e4, 9.9e40, "qsosed")
    md_p05_bnt, m_p05_bnt, _ = match_lbol(3.6e5, Lbol_4395, "bare_nt")

    ngc_lag_cases = [
        ("Woo+19 (9.1e3, qsosed, Lbol=5.4e40)", m_w19_eq, 9.1e3),
        ("Cho+21 (1.7e4, qsosed, Lbol=5.4e40)", m_c21_eq, 1.7e4),
        ("Cho+21 (1.7e4, qsosed, Lbol=9.9e40)", m_c21_hi, 1.7e4),
        ("P05    (3.6e5, bare_nt, 5.4e40)",     m_p05_bnt, 3.6e5),
    ]
    phi_cal = {}
    for label, ms, M_val in ngc_lag_cases:
        ob20 = blr_observables(ms, fc=0.30, C_loc=C_LOC, Phi_BLR=1.0e20)
        Phi_83 = ms["Q_H0"] / (4.0 * math.pi * (R_83_cm**2))
        Phi_lo = ms["Q_H0"] / (4.0 * math.pi * (R_97_cm**2))
        Phi_hi = ms["Q_H0"] / (4.0 * math.pi * (R_69_cm**2))
        ob_cal = blr_observables(ms, fc=0.30, C_loc=C_LOC, Phi_BLR=Phi_83)
        fwhm_woo_f = math.sqrt(G_CGS * (M_val * M_SUN) / (f_fwhm_woo * R_83_cm)) / 1.0e5
        phi_cal[label] = Phi_83
        print(f"  {label:36s}: R(Phi20)={ob20['R_ion_min']:5.1f} min ({ob20['R_ion_min']/83.0:.2f}x obs) | "
              f"Phi(83+-14m)={Phi_83:.2e} [{Phi_lo:.2e}-{Phi_hi:.2e}] (log={math.log10(Phi_83):.2f}) | "
              f"FWHM(f=1.075)={ob_cal['fwhm_ion']:.0f}, (f_Woo={f_fwhm_woo:.3f})={fwhm_woo_f:.0f} km/s")

    # Compare against empirical Bentz+13 at Cho+20 observed lamL5100 = 5.75e39 AND at model disk lamL5100, plus R_sub
    R_bentz_obs_all = (10.0 ** (1.527 + 0.533 * math.log10(5.75e39 / 1.0e44))) * 1440.0
    R_bentz_obs_cln = (10.0 ** (1.554 + 0.546 * math.log10(5.75e39 / 1.0e44))) * 1440.0
    R_bentz_w19_dsk = blr_observables(m_w19_eq, fc=0.245, C_loc=C_LOC)["R_bentz_disk_min"]
    R_bentz_w19_tot = blr_observables(m_w19_eq, fc=0.245, C_loc=C_LOC)["R_bentz_tot_min"]
    R_bentz_c21_dsk = blr_observables(m_c21_eq, fc=0.575, C_loc=C_LOC)["R_bentz_disk_min"]
    R_bentz_c21_tot = blr_observables(m_c21_eq, fc=0.575, C_loc=C_LOC)["R_bentz_tot_min"]
    R_sub_4395_min = (0.1 * math.sqrt(Lbol_4395 / 1.0e46) * PC_TO_CM) / LM_TO_CM
    print(f"  NGC 4395 vs Bentz+13 & R_sub (obs tau_Ha = 83 +/- 14 min):")
    print(f"    Bentz+13 at obs lamL5100=5.75e39 (Cho+20): All={R_bentz_obs_all:.1f} min ({R_bentz_obs_all/83.0:.2f}x obs, {math.log10(83.0/R_bentz_obs_all):+.2f} dex), "
          f"Clean+ExtCorr={R_bentz_obs_cln:.1f} min ({R_bentz_obs_cln/83.0:.2f}x obs, {math.log10(83.0/R_bentz_obs_cln):+.2f} dex)")
    print(f"    Bentz+13 at model disk (disk+neb): Woo+19={R_bentz_w19_dsk:.1f} ({R_bentz_w19_tot:.1f}) min | Cho+21={R_bentz_c21_dsk:.1f} ({R_bentz_c21_tot:.1f}) min")
    print(f"    Dust-sublimation radius R_sub(L_bol=5.4e40) = {R_sub_4395_min:.1f} min ({R_sub_4395_min/83.0:.2f}x obs)")
    assert abs(math.log10(83.0 / R_bentz_obs_cln) - (-0.48)) < 0.02

    # 5b. Full Phi_H sensitivity grid: conditional log M_pinch, R_ion/R_Bentz, and virial mass offsets
    Phi_w19 = phi_cal["Woo+19 (9.1e3, qsosed, Lbol=5.4e40)"]
    Phi_c21 = phi_cal["Cho+21 (1.7e4, qsosed, Lbol=5.4e40)"]
    print(f"\n  Conditional sensitivity to assumed BLR ionizing flux Phi_H (FWHM >= 500 km/s):")
    print(f"  {'logPhi':>6} {'M_p(bnt.02)':>11} {'M_p(q.025)':>10} {'M_p(q.05)':>9} | {'R/Rb(M3)':>8} {'R/Rb(M4)':>8} {'R/Rb(M5)':>8} {'R/Rb(M8)':>8} | {'dM_R13(M4)':>10} {'dM_GH5(M4)':>10}")
    pinch_map = {}
    for logPhi in [18.0, 19.0, 20.0, math.log10(Phi_c21), 21.0, math.log10(Phi_w19), 22.0]:
        Phi = 10.0**logPhi
        lpb = optimize.brentq(lambda x: blr_observables(compute_sed(10.0**x, 0.0206, "bare_nt")[0], C_loc=C_LOC, Phi_BLR=Phi)["fwhm_ion"] - 500.0, 0.5, 7.5, xtol=1e-4)
        lpq25 = optimize.brentq(lambda x: blr_observables(compute_sed(10.0**x, 0.025, "qsosed")[0], C_loc=C_LOC, Phi_BLR=Phi)["fwhm_ion"] - 500.0, 0.5, 7.5, xtol=1e-4)
        lpq50 = optimize.brentq(lambda x: blr_observables(compute_sed(10.0**x, 0.050, "qsosed")[0], C_loc=C_LOC, Phi_BLR=Phi)["fwhm_ion"] - 500.0, 0.5, 7.5, xtol=1e-4)
        pinch_map[round(logPhi, 2)] = (lpb, lpq25, lpq50)
        obs_m = {}
        for lM in [3, 4, 5, 8]:
            ms, _ = compute_sed(10.0**lM, 0.20, "qsosed")
            obs_m[lM] = blr_observables(ms, fc=0.30, C_loc=C_LOC, Phi_BLR=Phi)
        print(f"  {logPhi:6.2f} {lpb:11.2f} {lpq25:10.2f} {lpq50:9.2f} | "
              f"{obs_m[3]['R_ion_over_bentz_disk']:8.2f} {obs_m[4]['R_ion_over_bentz_disk']:8.2f} {obs_m[5]['R_ion_over_bentz_disk']:8.2f} {obs_m[8]['R_ion_over_bentz_disk']:8.2f} | "
              f"{obs_m[4]['dlogM_R13']:+10.2f} {obs_m[4]['dlogM_GH05']:+10.2f}")

    # Verify exact reviewer check: logPhi 19 -> 21 shifts logM_pinch(bare_nt, 0.0206) from 5.05 to 2.72
    assert abs(pinch_map[19.0][0] - 5.05) < 0.02
    assert abs(pinch_map[20.0][0] - 3.92) < 0.02
    assert abs(pinch_map[21.0][0] - 2.72) < 0.02

    # Empirical cross-check: Reines+13 single-epoch mass of NGC 4395 (Table 6: logL_Ha=38.15, FWHM=1288 -> logM=5.0)
    logM_R13_4395 = 6.57 + 0.47 * (38.15 - 42.0) + 2.06 * math.log10(1288.0 / 1000.0)
    print(f"  Empirical check (NGC 4395 Reines+13 Table 6): logM_R13={logM_R13_4395:.2f} vs Woo+19 (3.96, {logM_R13_4395-math.log10(9100):+.2f} dex) & Cho+21 (4.23, {logM_R13_4395-math.log10(17000):+.2f} dex)")

    # -------------------------------------------------------------------------
    # CHECK 6: Self-Consistent FRADO (Baskin & Laor 2018) Audit (Request 3)
    # -------------------------------------------------------------------------
    print("\n[6] SELF-CONSISTENT DUST-INFLATED FRADO (BASKIN & LAOR 2018) AUDIT (REQUEST 3)")
    print("  (A) Physically self-consistent cases ONLY (0 < f_c,req <= 1; matched L_bol; verified primary L_Ha):")
    print(f"  {'Benchmark / Model':41s} {'lamEdd':>6} {'lam*Z':>7} {'CF_BL18':>7} {'fc_req':>7} {'Deficit':>8}")

    # Precompute exact matched models for consistent FRADO benchmarks
    md_rgg_12e41, m_rgg_12e41, _ = match_lbol(5.0e4, 1.2e41, "bare_nt")
    md_rgg_19e41, m_rgg_19e41, _ = match_lbol(5.0e4, 1.9e41, "qsosed")

    consistent_frado = [
        ("SMBH QSO anchor (1e8, qsosed, Z=5)",       1.0e8, anc["L_bol"],   LHa_GH05_a,   5.0, anc),
        ("SMBH Seyfert 1 (1e8, qsosed, Z=1)",        1.0e8, anc["L_bol"],   LHa_GH05_a,   1.0, anc),
        ("RGG 118 (5e4, bare_nt, Z=0.3)",            5.0e4, 4.0e40,         3.5e38,       0.3, m_rgg_bnt),
        ("RGG 118 (5e4, bare_nt, Z=1.0 upper)",      5.0e4, 4.0e40,         3.5e38,       1.0, m_rgg_bnt),
        ("RGG 118 (5e4, r_tr=36.6Rg, Z=0.3)",        5.0e4, 4.0e40,         3.5e38,       0.3, m_rgg_tr),
        ("RGG 118 (5e4, r_tr=36.6Rg, Z=1.0)",        5.0e4, 4.0e40,         3.5e38,       1.0, m_rgg_tr),
        ("RGG 118 (K_X=30, 1.2e41, bare_nt, Z=.3)",  5.0e4, 1.2e41,         3.5e38,       0.3, m_rgg_12e41),
        ("RGG 118 (K_X=48, 1.9e41, qsosed, Z=.3)",   5.0e4, 1.9e41,         3.5e38,       0.3, m_rgg_19e41),
        ("NGC 4395 Woo19 (9.1e3, qsosed, R13 Ha)",   9.1e3, 5.4e40,         LHa_4395_R13, 0.5, m_w19_eq),
        ("NGC 4395 Woo19 (9.1e3, qsosed, K99 Ha)",   9.1e3, 5.4e40,         LHa_4395_K99, 0.5, m_w19_eq),
        ("NGC 4395 Cho21 (1.7e4, qsosed, R13 Ha)",   1.7e4, 5.4e40,         LHa_4395_R13, 0.5, m_c21_eq),
        ("NGC 4395 Cho21 (1.7e4, 9.9e40, K99 Ha)",   1.7e4, 9.9e40,         LHa_4395_K99, 0.5, m_c21_hi),
        ("NGC 4395 P05 (3.6e5, bare_nt, R13 Ha)",    3.6e5, 5.4e40,         LHa_4395_R13, 0.5, m_p05_bnt),
        ("NGC 4395 P05 (3.6e5, bare_nt, K99 Ha)",    3.6e5, 5.4e40,         LHa_4395_K99, 0.5, m_p05_bnt),
        ("NGC 4395 P05 (3.6e5, r_tr=30Rg, R13)",     3.6e5, 5.4e40,         LHa_4395_R13, 0.5, m_p05_tr30),
        ("NGC 4395 P05 (3.6e5, r_tr=30Rg, K99)",     3.6e5, 5.4e40,         LHa_4395_K99, 0.5, m_p05_tr30),
    ]
    frado_def = {}
    for name, M, Lbol, LHa_obs, Z, msed in consistent_frado:
        lam_edd = Lbol / L_edd(M)
        _, _, _, cf_d = bl18_covering_factor(M, Lbol, Z_sol=Z, eps=ETA_SCHW_INF)
        fc_req = LHa_obs / (C_LOC * CASEB_HA_COEFF * msed["Q_H0"])
        assert 0.0 < fc_req <= 1.0, f"Unphysical fc_req={fc_req} in {name}"
        ratio = fc_req / cf_d
        frado_def[name] = (fc_req, cf_d, ratio)
        print(f"  {name:41s} {lam_edd:6.4f} {lam_edd*Z:7.4f} {cf_d:7.4f} {fc_req:7.3f} {ratio:7.1f}x")

    assert frado_def["SMBH QSO anchor (1e8, qsosed, Z=5)"][2] < 1.5
    assert frado_def["RGG 118 (5e4, bare_nt, Z=0.3)"][2] > 100.0
    assert frado_def["NGC 4395 P05 (3.6e5, bare_nt, R13 Ha)"][2] > 20.0
    assert frado_def["NGC 4395 Woo19 (9.1e3, qsosed, R13 Ha)"][2] > 80.0

    print("\n  (B) Explicitly excluded inconsistent cases (ionizing-continuum shortfall f_c,req > 1; NOT quoted as FRADO deficits):")
    excluded_cases = [
        ("RGG 118 heavy-trunc ADAF (r_tr=184 Rg)",          m_rgg_adaf, 3.5e38),
        ("NGC 4395 P05 heavy-trunc ADAF (R13 Ha)",          m_p05_adaf, LHa_4395_R13),
        ("NGC 4395 P05 heavy-trunc ADAF (K99 Ha)",          m_p05_adaf, LHa_4395_K99),
        ("NGC 4395 Cho21 (5.4e40 qsosed + K99 high-state)", m_c21_eq,   LHa_4395_K99),
    ]
    for name, msed, LHa_obs in excluded_cases:
        fc_req = LHa_obs / (C_LOC * CASEB_HA_COEFF * msed["Q_H0"])
        assert fc_req > 1.0
        print(f"    EXCLUDED: {name:50s} -> fc_req = {fc_req:.2f} (> 1, ionizing shortfall / state mismatch)")

    # 6c. NGC 4395 5100 A continuum budget audit across all 3 mass estimates
    print(f"\n  (C) NGC 4395 5100 A optical continuum budget vs Cho+20 obs lamL5100 = 5.75e39 erg/s:")
    for label, ms, fc_use in [
        ("Woo+19 (9.1e3, qsosed)", m_w19_eq, frado_def["NGC 4395 Woo19 (9.1e3, qsosed, R13 Ha)"][0]),
        ("Cho+21 (1.7e4, qsosed)", m_c21_eq, frado_def["NGC 4395 Cho21 (1.7e4, qsosed, R13 Ha)"][0]),
        ("P05 (3.6e5, bare_nt)",   m_p05_bnt, frado_def["NGC 4395 P05 (3.6e5, bare_nt, R13 Ha)"][0]),
    ]:
        L51_neb = fc_use * C_NEB_5100 * ms["Q_H0"]
        L51_tot = ms["lamL5100"] + L51_neb
        print(f"    {label:24s}: disk={ms['lamL5100']:.2e}, neb(fc={fc_use:.2f})={L51_neb:.2e}, tot={L51_tot:.2e} ({5.75e39/L51_tot:.1f}x below obs)")

    # -------------------------------------------------------------------------
    # CHECK 7: Broad H-alpha EWs, Nebular Crossover & Conditional Diagnostic Audit
    # -------------------------------------------------------------------------
    print("\n[7] BROAD H-ALPHA EWs, NEBULAR CROSSOVER & CONDITIONAL SMBH DIAGNOSTIC AUDIT (qsosed)")
    print(f"  {'logM':>4} {'mdot':>5} {'K5100':>6} {'L65n/d':>6} {'EW_dsk':>6} {'EW_d+n':>6} {'EW_FRD':>6} {'EW_obs':>6} | "
          f"{'Ri/Rb(20)':>9} {'Ri/Rb(cal)':>10} {'dR13(20)':>8} {'dR13(cal)':>9} {'dR13_FRD':>8} {'dGH5(20)':>8} {'daox17':>6}")
    diag_out = {}
    for logM in [3.0, 4.0, 4.6, 5.0, 6.0, 8.0]:
        M = 10.0**logM
        Z = 0.3 if logM <= 5.5 else 1.0
        for md in [0.05, 0.20, 1.0]:
            ms, _ = compute_sed(M, md, state="qsosed")
            ob20 = blr_observables(ms, fc=0.30, C_loc=C_LOC, Phi_BLR=1.0e20)
            obcal = blr_observables(ms, fc=0.30, C_loc=C_LOC, Phi_BLR=Phi_w19)
            _, _, _, cf_frd = bl18_covering_factor(M, ms["L_bol"], Z_sol=Z, eps=ETA_SCHW_INF)
            ob_frd = blr_observables(ms, fc=cf_frd, C_loc=C_LOC, Phi_BLR=1.0e20)
            logL2500 = math.log10(ms["Lnu2500"])
            aox_LR17 = 0.3838 * ((25.0 + 0.633 * (logL2500 - 25.0) - 1.959) - logL2500)
            d_aox = ms["alpha_ox"] - aox_LR17
            diag_out[(logM, md)] = (ob20, obcal, ob_frd, ms, d_aox)
            print(f"  {logM:4.1f} {md:5.2f} {ms['K5100']:6.1f} {ob20['L65_neb_over_disk']:6.2f} "
                  f"{ob20['EW_disk']:6.0f} {ob20['EW_disk_neb']:6.0f} {ob_frd['EW_disk_neb']:6.1f} {ob20['EW_obs']:6.1f} | "
                  f"{ob20['R_ion_over_bentz_disk']:9.2f} {obcal['R_ion_over_bentz_disk']:10.2f} "
                  f"{ob20['dlogM_R13']:+8.2f} {obcal['dlogM_R13']:+9.2f} {ob_frd['dlogM_R13']:+8.2f} {ob20['dlogM_GH05']:+8.2f} {d_aox:+6.2f}")

    logM_neb = optimize.brentq(lambda lM: blr_observables(compute_sed(10.0**lM, 0.20, "qsosed")[0], fc=0.30, C_loc=C_LOC)["L65_neb_over_disk"] - 1.0, 2.5, 6.0, xtol=1e-3)
    lbol_lha_vals = []
    for M in [1e5, 1e6, 1e8]:
        for st, md in [("qsosed", 0.05), ("qsosed", 0.2), ("qsosed", 1.0), ("agnslim", 3.0), ("agnslim", 10.0)]:
            ms, _ = compute_sed(M, md, state=st)
            lbol_lha_vals.append(math.log10(blr_observables(ms, fc=0.40, C_loc=C_LOC)["Lbol_LHa"]))
    span_plat = max(lbol_lha_vals) - min(lbol_lha_vals)
    print(f"\n  BLR nebular-continuum overtaking mass (L65_neb=L65_disk at md=0.2, fc=0.3): log(M_neb/Msun) = {logM_neb:.2f}")
    print(f"  L_bol/L_Ha log10 span across 10^5-10^8 Msun & mdot=0.05-10 (fixed fc=0.4): {span_plat:.2f} dex (Plat+26: ~0.4 dex)")
    assert 3.8 < logM_neb < 4.6 and 0.25 < span_plat < 0.70
    assert abs(diag_out[(4.0, 0.20)][0]["dlogM_R13"]) < 0.20
    assert diag_out[(4.0, 0.20)][1]["dlogM_R13"] > 0.50  # NGC 4395-calibrated Phi_H shifts R13 upward!

    # -------------------------------------------------------------------------
    # CHECK 8: Statistical Audit of Wasleske & Baldassare (2024) 733-Dwarf Catalog
    # -------------------------------------------------------------------------
    print("\n[8] STATISTICAL AUDIT OF WASLESKE & BALDASSARE (2024, arXiv:2405.20312; N=733)")
    N_TOT, N_BL = 733, 25
    N_NONBL = N_TOT - N_BL
    wb24_counts = {
        "BPT (AGN+Comp)":   (268, 20),
        "[O I] (Sey+LIN)":  (306, 21),
        "[S II] (Sey+LIN)": (351, 18),
        "He II (AGN+Comp)": (361, 18),
        "WISE IR":          (201, 15),
        "X-ray":            (51,  10),
        "Variability":      (155,  3),
    }
    print(f"  Broad-line fraction: {N_BL}/{N_TOT} ({100*N_BL/N_TOT:.2f}% all; {100*N_BL/674:.2f}% of 674 spectra), empirical logM >= 4.6.")
    odds_results = {}
    for diag, (tot, bl_ov) in wb24_counts.items():
        nonbl_ov = tot - bl_ov
        or_val, p_val = stats.fisher_exact([[bl_ov, N_BL - bl_ov], [nonbl_ov, N_NONBL - nonbl_ov]])
        odds_results[diag] = (or_val, p_val)
        print(f"  {diag:18s}: total={tot:3d} ({100*tot/N_TOT:4.1f}%) | BL={bl_ov:2d}/25 ({100*bl_ov/N_BL:4.1f}%) vs non-BL={nonbl_ov:3d}/708 ({100*nonbl_ov/N_NONBL:4.1f}%) | OR={or_val:5.2f}, p={p_val:.2e}")

    he_only, bpt_only = 146, 53
    mcnemar_chi2 = ((he_only - bpt_only) ** 2) / (he_only + bpt_only)
    mcnemar_p = float(stats.chi2.sf(mcnemar_chi2, df=1))
    print(f"  He II vs BPT McNemar test: HeII-only={he_only} vs BPT-only={bpt_only} -> chi2={mcnemar_chi2:.2f}, p={mcnemar_p:.2e}")
    assert odds_results["X-ray"][0] > 10.0 and odds_results["X-ray"][1] < 1e-5
    assert odds_results["BPT (AGN+Comp)"][0] > 7.0 and odds_results["BPT (AGN+Comp)"][1] < 1e-5
    assert odds_results["Variability"][0] < 1.0
    assert mcnemar_chi2 > 40.0 and mcnemar_p < 1e-10

    print("\n" + "=" * 90)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t0:.2f} s.")
    print("=" * 90)


if __name__ == "__main__":
    main()
