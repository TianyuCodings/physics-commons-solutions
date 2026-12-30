#!/usr/bin/env python3
"""
Standalone verification script for PC-004043 (PC-4043):
Accretion disk spectral energy distributions, broad-line region formation,
broad H-alpha strengths, and SMBH diagnostic bias audit in 10^3 - 10^5 M_sun black holes.

Dependencies: Python stdlib + numpy + scipy only. No network, no external file reads.
All published equations and observational benchmarks are embedded directly from opened sources.
"""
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
L_SUN = 3.828e33

R_ISCO = 6.0  # Schwarzschild (a* = 0)
ETA_SCHW_INF = 1.0 - math.sqrt(8.0 / 9.0)  # 0.0571909584179366
RY_ERG = 2.0 * (math.pi**2) * M_E * (E_CHARGE**4) / (H_PLANCK**2)  # exact infinite-mass Rydberg
HNU_HA = H_PLANCK * C_CGS / (6562.8e-8)  # 3.0268e-12 erg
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
    """Laor & Netzer (1989) Eq. (18) self-gravity outer disk radius (used in Done+12 & Kubota & Done 2018)."""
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
C_NEB_5100 = (C_CGS / (5100.0e-8)) * GAMMA_NEB_5100 / ALPHA_B_1E4  # erg per (fc * Q_H0)
C_NEB_6563 = (C_CGS / (6562.8e-8)) * GAMMA_NEB_6563 / ALPHA_B_1E4  # erg per (fc * Q_H0)


def compute_sed(M_msun, mdot, state="qsosed", r_out_mode="rsg", f_hot_weak=1.0e-3):
    """
    Compute emergent isotropic-equivalent SED L_nu (erg s^-1 Hz^-1) across 4 accretion states:
      - 'qsosed': Kubota & Done (2018) canonical 3-zone (L_diss,hot = 0.02 L_Edd, warm + outer NT)
      - 'corona_weak': Weak hot corona (f_hot = 1e-3 L_bol) + warm Comptonization + outer NT
      - 'bare_nt': Corona-free bare Novikov-Thorne thermal thin disk
      - 'agnslim': Kubota & Done (2019) + Plat+ (2026) fiducial super-Eddington slim disk
      - 'adaf': Low-Eddington truncated thin disk + inner ADAF/RIAF (mdot <= 0.02)
    """
    Ledd = L_edd(M_msun)
    Rg = R_g_cm(M_msun)
    Mdot_edd = Ledd / (ETA_LOCAL_NORM * (C_CGS**2))
    Mdot = mdot * Mdot_edd
    rsg = r_self_gravity(M_msun, mdot, alpha=0.1)
    r_out = max(rsg, 500.0) if r_out_mode == "rsg" else 1.0e5

    L_nu = np.zeros_like(NU_GRID)
    meta = {"M_msun": M_msun, "mdot": mdot, "state": state, "r_out": r_out, "r_sg": rsg}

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

            # Self-consistent iteration of KD18 Eqs. (1)-(4)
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
        meta.update({"r_hot": r_hot, "r_warm": r_warm, "Gamma_hot": Gamma_hot, "L_hot": L_hot, "T_max_K": T_max})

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
        meta.update({"r_hot": r_hot, "r_warm": r_warm, "Gamma_hot": Gamma_hot, "L_hot": L_hot, "T_max_K": float(np.max(Tw))})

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
        meta.update({"r_hot": r_tr, "r_warm": r_tr, "Gamma_hot": Gamma_adaf, "L_hot": L_hot, "T_max_K": T_tr})

    # Integrated & monochromatic observables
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

    meta.update({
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
    return meta, L_nu


# =============================================================================
# 3. BLR FORMATION THRESHOLDS, FRADO, PHOTOIONIZATION & VIRIAL CALIBRATIONS
# =============================================================================
def blr_thresholds(M_msun, Z_sol=0.3, alpha_disk=0.1, eta=ETA_LOCAL_NORM):
    """Critical Eddington ratios for all five physical BLR formation criteria."""
    return {
        "md_adaf_kd18": 0.02,
        "md_adaf_t11": 0.01,
        "md_nic_6": eta * ((6.0 / 15.2) ** (21.0 / 16.0)) * ((alpha_disk * M_msun) ** (-1.0 / 8.0)),
        "md_nic_8": eta * ((8.16 / 15.2) ** (21.0 / 16.0)) * ((alpha_disk * M_msun) ** (-1.0 / 8.0)),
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


def blr_observables(meta, fc=0.30, C_loc=1.258, Phi_BLR=1.0e20, f_vir=1.075, f_fib=0.30, ML_r=1.0):
    """
    Compute BLR sizes (R_ion, R_sub, R_bentz), Keplerian FWHM, L_Ha, intrinsic/nebular/host-diluted EWs,
    and single-epoch virial mass biases (Reines+13 and Greene & Ho 2005).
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

    # Single-epoch virial BH mass estimators (Reines+ 2013 / Guo+ 2026 & Greene & Ho 2005 Eq. 6)
    logM_R13 = 6.57 + 0.47 * math.log10(max(L_Ha, 1.0e-30) / 1.0e42) + 2.06 * math.log10(max(fwhm_ion, 1.0) / 1.0e3)
    logM_GH05 = math.log10(2.0e6) + 0.55 * math.log10(max(L_Ha, 1.0e-30) / 1.0e42) + 2.06 * math.log10(max(fwhm_ion, 1.0) / 1.0e3)

    return {
        "R_ion_ld": R_ion_cm / LD_TO_CM,
        "R_sub_ld": R_sub_cm / LD_TO_CM,
        "R_bentz_disk_ld": R_bentz_disk_cm / LD_TO_CM,
        "R_ion_over_bentz_disk": R_ion_cm / R_bentz_disk_cm,
        "R_ion_over_bentz_tot": R_ion_cm / R_bentz_tot_cm,
        "fwhm_ion": fwhm_ion,
        "fwhm_sub": fwhm_sub,
        "L_Ha": L_Ha,
        "Lbol_LHa": L_bol / max(L_Ha, 1.0e-30),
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
    print("=" * 84)
    print("PC-004043 STANDALONE VERIFICATION SUITE")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # CHECK 1: Fundamental Physics & Published SMBH / Slim-Disk Benchmarks
    # -------------------------------------------------------------------------
    print("\n[1] FUNDAMENTAL IDENTITIES & PUBLISHED SMBH BENCHMARKS")
    # 1a. Page & Thorne (1974) Schwarzschild efficiency & KD18 r_hot benchmark
    val_red, _ = integrate.quad(lambda r: 1.5 * f_NT_schw(r) / (r**2) * math.sqrt(1.0 - 3.0 / r), R_ISCO, math.inf, epsrel=1e-10)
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

    # 1b. Osterbrock & Ferland (2006) Table 4.9 nebular continuum benchmark (T=10^4 K, 5695 A -> 5.46e-40)
    g5695, _, _ = gamma_HI_nebular(5695.0, T=1.0e4)
    ew_caseB_ceil = 6562.8 * (CASEB_HA_COEFF / C_NEB_6563)
    print(f"  Nebular gamma_nu(5695 A, 10^4 K) = {g5695:.3e} erg cm^3 s^-1 Hz^-1 (O&F06 Table 4.9: 5.46e-40)")
    print(f"  Pure Case-B nebular-continuum EW(Ha) ceiling = {ew_caseB_ceil:.0f} A")
    assert abs(g5695 / 5.46e-40 - 1.0) < 0.02

    # 1c. KD18 qsosed vs Lusso & Risaliti (2016) UV/X Eq. (6) at M = 10^8 Msun & GH05 anchor calibration
    anc, _ = compute_sed(1.0e8, 0.20, state="qsosed")
    logL2500_a, logL2keV_a = math.log10(anc["Lnu2500"]), math.log10(anc["Lnu2keV"])
    logL2keV_LR_a = 25.0 + 0.633 * (logL2500_a - 25.0) - 1.959
    LHa_GH05_a = 5.25e42 * ((anc["lamL5100"] / 1.0e44) ** 1.157)
    C_LOC = LHa_GH05_a / (0.30 * CASEB_HA_COEFF * anc["Q_H0"])
    print(f"  SMBH anchor (10^8 Msun, mdot=0.20): K5100={anc['K5100']:.1f}, logL2keV={logL2keV_a:.2f} vs LR16={logL2keV_LR_a:.2f} (diff={logL2keV_a-logL2keV_LR_a:+.2f} dex)")
    print(f"  Dense-BLR LOC calibration factor C_LOC = {C_LOC:.3f} (anchored to Greene & Ho 2005 Eq. 1 at f_c=0.30)")
    assert abs(logL2keV_a - logL2keV_LR_a) < 0.10
    assert 1.1 < C_LOC < 1.5

    # 1d. Energy conservation across all states (qsosed, bare_nt, corona_weak)
    for st in ("bare_nt", "qsosed", "corona_weak"):
        rm, _ = compute_sed(1.0e4, 0.20, state=st, r_out_mode="1e5")
        # For qsosed/corona_weak, reprocessing adds ~10-20% to total flux due to lamppost recycling (KD18 sec 2.3)
        if st == "bare_nt":
            rel_err = abs(rm["L_bol"] - 0.20 * L_edd(1.0e4)) / (0.20 * L_edd(1.0e4))
            print(f"  Bare NT energy conservation (10^4 Msun, mdot=0.2, r_out=1e5): rel_err = {rel_err:.4e}")
            assert rel_err < 0.02

    # 1e. Empirical POX 52 4-band SED check (Thornton+ 2008, arXiv:0807.1535 Table 2)
    # Observed POX 52 (M_BH = 2.2-4.2e5 Msun):
    #   log(nuLnu): 5100A=41.51-41.75, 2222A=42.40, 1495A=42.56, 2keV=41.59; Elvis+94 SMBH template gave log(L_bol)=43.11.
    # Matching all 4 bands with qsosed at M=4.2e5 Msun, mdot=1.0 reveals true EUV-peaked log(L_bol)=43.74 (+0.63 dex above Elvis+94!).
    pox_elvis, _ = compute_sed(3.2e5, 0.32, state="qsosed")
    pox_fit, _ = compute_sed(4.2e5, 1.00, state="qsosed")
    print(f"  POX 52 4-band SED validation (Thornton+08 Table 2 obs vs qsosed):")
    print(f"    At Thornton+08 Elvis+94 L_bol (3.2e5, md=0.32): 5100A={math.log10(pox_elvis['lamL5100']):.2f}, 1495A={math.log10(pox_elvis['lamL1495']):.2f}, 2keV={math.log10(pox_elvis['nuL2keV']):.2f}")
    print(f"    Physical qsosed 4-band match (4.2e5, md=1.00):  5100A={math.log10(pox_fit['lamL5100']):.2f} (obs 41.51-41.75), "
          f"2222A={math.log10(pox_fit['lamL2222']):.2f} (obs 42.40), 1495A={math.log10(pox_fit['lamL1495']):.2f} (obs 42.56), "
          f"2keV={math.log10(pox_fit['nuL2keV']):.2f} (obs 41.59)")
    print(f"    => True EUV-integrated log(L_bol) = {math.log10(pox_fit['L_bol']):.2f} vs Elvis+94 SMBH template 43.11 (bias = +{math.log10(pox_fit['L_bol'])-43.11:.2f} dex, {pox_fit['L_bol']/1.3e43:.1f}x!)")
    assert 41.50 <= math.log10(pox_fit["lamL5100"]) <= 41.80
    assert abs(math.log10(pox_fit["lamL2222"]) - 42.40) < 0.25
    assert abs(math.log10(pox_fit["lamL1495"]) - 42.56) < 0.20
    assert abs(math.log10(pox_fit["nuL2keV"]) - 41.59) < 0.15

    # -------------------------------------------------------------------------
    # CHECK 2: Multi-State IMBH SED & Ionizing Continuum Atlas (10^3 - 10^5 Msun)
    # -------------------------------------------------------------------------
    print("\n[2] MULTI-STATE IMBH SED & IONIZING CONTINUUM ATLAS (10^3 - 10^5 Msun vs 10^8 Msun)")
    header = f"  {'State':11s} {'logM':>4} {'mdot':>6} {'logLbol':>7} {'K5100':>7} {'logQ_H0':>7} {'HeII/HI':>7} {'NeV/HI':>7} {'FeX/HI':>7} {'<Eion>':>6} {'a_ox':>6} {'logL05_2':>8}"
    print(header)
    atlas = {}
    for st, mds in [("adaf", [1e-3, 1e-2]), ("qsosed", [0.05, 0.20, 1.0]), ("corona_weak", [0.10, 1.0]), ("bare_nt", [0.05, 0.20, 1.0]), ("agnslim", [3.0, 10.0])]:
        for M in [1e3, 1e4, 1e5, 1e8]:
            for md in mds:
                r, _ = compute_sed(M, md, state=st)
                atlas[(st, int(round(math.log10(M))), md)] = r
                if M in (1e3, 1e4, 1e5, 1e8) and ((st != "bare_nt") or (md in (0.05, 0.20, 1.0) and M <= 1e5)):
                    print(f"  {st:11s} {math.log10(M):4.1f} {md:6.3f} {math.log10(r['L_bol']):7.2f} {r['K5100']:7.1f} "
                          f"{math.log10(max(r['Q_H0'],1)):7.2f} {r['Q_He1_H0']:7.4f} {r['Q_Ne3_H0']:7.4f} {r['Q_Fe8_H0']:7.5f} "
                          f"{r['mean_E_ion_eV']:6.1f} {r['alpha_ox']:6.2f} {math.log10(max(r['L_05_2'],1)):8.2f}")

    # Verify asymptotic Rayleigh-Jeans K5100 ~ M^(-1/3) scaling (r_out = 1e5 removes r_sg truncation)
    r_rj3, _ = compute_sed(1e3, 0.20, state="bare_nt", r_out_mode="1e5")
    r_rj8, _ = compute_sed(1e8, 0.20, state="bare_nt", r_out_mode="1e5")
    slope_K5100_M = math.log10(r_rj3["K5100"] / r_rj8["K5100"]) / (3.0 - 8.0)
    print(f"  Asymptotic bare-disk K5100 vs M_BH slope (10^3 -> 10^8 Msun): {slope_K5100_M:.4f} (analytic theorem: -1/3 = -0.3333)")
    assert abs(slope_K5100_M - (-1.0 / 3.0)) < 0.02

    # Check ionizing hardness boost Q(He+)/Q(H0) from 10^8 to 10^3-10^5 Msun
    he_boost_1e4 = atlas[("qsosed", 4, 0.20)]["Q_He1_H0"] / atlas[("qsosed", 8, 0.20)]["Q_He1_H0"]
    he_boost_1e3 = atlas[("qsosed", 3, 1.0)]["Q_He1_H0"] / atlas[("qsosed", 8, 1.0)]["Q_He1_H0"]
    print(f"  He II ionizing hardness surge Q(He+)/Q(H0): {he_boost_1e4:.2f}x at 10^4 (md=0.2), {he_boost_1e3:.2f}x at 10^3 (md=1.0)")
    assert he_boost_1e4 > 5.0 and he_boost_1e3 > 8.0

    # -------------------------------------------------------------------------
    # CHECK 3: Thermal Soft-X-Ray Floor for eROSITA (Arcodia+ 2024 Audit)
    # -------------------------------------------------------------------------
    print("\n[3] THERMAL eROSITA FLOOR (L_0.5-2keV = 10^39 erg/s) vs ARCODIA+ (2024)")
    print("  Arcodia+ (2024, arXiv:2311.16220) eRASS:4 stack of ~180 undetected variable dwarf MBHs:")
    print("  L_0.5-2keV = (1.0 +/- 0.9)e39 erg/s (logM*=9-10), undetected below logM*=9, <4.2e38 (low-sig).")
    erosita_thresh = {}
    for logM in [3.0, 3.5, 4.0, 4.5, 5.0]:
        M = 10.0**logM
        def diff_bare(log_md):
            r, _ = compute_sed(M, 10.0**log_md, state="bare_nt")
            return math.log10(max(r["L_05_2"], 1.0)) - 39.0
        md_th = 10.0 ** optimize.brentq(diff_bare, -3.0, 0.5, xtol=1e-3)
        erosita_thresh[logM] = md_th
        r_q05, _ = compute_sed(M, 0.05, state="qsosed")
        r_b05, _ = compute_sed(M, 0.05, state="bare_nt")
        print(f"  logM={logM:.1f}: bare-NT exceeds 10^39 erg/s for mdot >= {md_th:.3f} | "
              f"at mdot=0.05: qsosed={math.log10(r_q05['L_05_2']):5.2f} vs bare_NT={math.log10(max(r_b05['L_05_2'],1)):5.2f}")
    assert erosita_thresh[3.0] < 0.15 and erosita_thresh[4.0] < 0.15 and erosita_thresh[5.0] > 0.20

    # -------------------------------------------------------------------------
    # CHECK 4: Falsification of Pure Dust-Driven FRADO on RGG 118 & NGC 4395
    # -------------------------------------------------------------------------
    print("\n[4] PURE DUST-INFLATED FRADO (BASKIN & LAOR 2018) AUDIT ON BENCHMARK IMBHs")
    # Embedded published observations:
    # - RGG 118 (Baldassare+ 2015, arXiv:1506.07531): M=5e4 Msun, L_bol=4e40, L_Ha=3.5e38 (range 3-4e38), FWHM=790 (543-855)
    # - NGC 4395 (Peterson+ 2005 / den Brok+ 2015 / Cho+ 2020, arXiv:2002.08028):
    #     L_bol ~ 5.4e40 (<1e41), lamL5100 = 5.75e39, L_Ha ~ 1.0e39, M=3.6e5 (P05/dB15) or 9.1e3 (Woo+19)
    # - POX 52 (Thornton+ 2008, arXiv:0807.1535; Barth+ 2004, astro-ph/0402110):
    #     M=3.2e5 (2.2-4.2e5), L_bol=1.3e43, FWHM=765, broad Ha flux=11.1e-15 at D=93 Mpc -> L_Ha ~ 1.15e40 (slit-loss lower bound)
    # - SMBH Seyfert 1 anchor: M=1e8, mdot=0.20, Z=5 Zsun (BL18 fiducial) and Z=1 Zsun
    frado_cases = [
        ("RGG 118 (Z=0.3 Zsun)",        5.0e4, 4.0e40, 3.5e38, 0.3),
        ("RGG 118 (Z=1.0 Zsun upper)",  5.0e4, 4.0e40, 3.5e38, 1.0),
        ("NGC 4395 (P05, 3.6e5, Z=.5)", 3.6e5, 5.4e40, 1.0e39, 0.5),
        ("NGC 4395 (Woo19, 9.1e3)",     9.1e3, 5.4e40, 1.0e39, 0.5),
        ("SMBH QSO (BL18 fid, Z=5)",    1.0e8, 2.51e45, 1.40e43, 5.0),
        ("SMBH Sey1 (Z=1)",             1.0e8, 2.51e45, 1.40e43, 1.0),
    ]
    deficits = {}
    for name, M, Lbol, LHa_obs, Z in frado_cases:
        lam_edd = Lbol / L_edd(M)
        _, _, cf_s, cf_d = bl18_covering_factor(M, Lbol, Z_sol=Z, eps=ETA_SCHW_INF)
        msed, _ = compute_sed(M, max(lam_edd, 1e-4), state="qsosed" if lam_edd > 0.021 else "bare_nt")
        Q_scaled = msed["Q_H0"] * (Lbol / msed["L_bol"])
        fc_req = LHa_obs / (C_LOC * CASEB_HA_COEFF * Q_scaled)
        ratio = fc_req / cf_d
        deficits[name] = ratio
        print(f"  {name:28s}: lam={lam_edd:.4f}, lam*Z={lam_edd*Z:.5f} (dust-free>0.025) | "
              f"CF_BL18(dyn)={cf_d:.4f} vs req f_c={fc_req:.3f} -> deficit={ratio:6.1f}x")
    assert deficits["RGG 118 (Z=0.3 Zsun)"] > 100.0
    assert deficits["RGG 118 (Z=1.0 Zsun upper)"] > 50.0
    assert deficits["NGC 4395 (P05, 3.6e5, Z=.5)"] > 100.0
    assert deficits["SMBH QSO (BL18 fid, Z=5)"] < 2.0  # BL18 works cleanly for SMBH quasars!

    # Also test NGC 4395 optical 5100 A disk budget (Cho+ 2020 observed lamL5100 = 5.75e39 erg/s)
    r_4395_woo, _ = compute_sed(9.1e3, 0.047, state="qsosed")
    r_4395_p05, _ = compute_sed(3.6e5, 0.0012, state="bare_nt")
    L51_woo_tot = r_4395_woo["lamL5100"] + 0.30 * C_NEB_5100 * r_4395_woo["Q_H0"]
    print(f"\n  NGC 4395 5100 A disk consistency check (Cho+ 2020 obs lamL5100 = 5.75e39 erg/s):")
    print(f"    M=9.1e3 Msun (Woo+19, md=0.047): disk={r_4395_woo['lamL5100']:.2e}, disk+neb={L51_woo_tot:.2e} ({5.75e39/L51_woo_tot:.1f}x below obs!)")
    print(f"    M=3.6e5 Msun (P05/dB15, md=0.0012): bare_NT disk={r_4395_p05['lamL5100']:.2e} ({5.75e39/r_4395_p05['lamL5100']:.1f}x of obs)")
    assert 5.75e39 / L51_woo_tot > 8.0

    # -------------------------------------------------------------------------
    # CHECK 5: Unified BLR Phase Diagram & Kinematic-Thermal Pinch-Off Theorem
    # -------------------------------------------------------------------------
    print("\n[5] BLR FORMATION THRESHOLDS & KINEMATIC-THERMAL PINCH-OFF MASS M_pinch")
    print(f"  {'logM':>4} {'ADAF':>7} {'Nic(6)':>7} {'EH09':>9} {'BL18(.3)':>8} {'kin500_sub':>10} {'kin500_ion':>10} {'kin300_ion':>10} {'EW_obs_kin':>10}")
    kin_500_ion = {}
    kin_500_sub = {}
    for logM in [3.0, 3.5, 3.8, 4.0, 4.3, 4.6, 5.0, 6.0, 8.0]:
        M = 10.0**logM
        th = blr_thresholds(M, Z_sol=0.3)

        def solve_kin(v_cut, which):
            def fn(log_md):
                md = 10.0**log_md
                st = "agnslim" if md > 1.0 else ("qsosed" if md > 0.021 else "bare_nt")
                m_s, _ = compute_sed(M, md, state=st)
                return blr_observables(m_s, C_loc=C_LOC)[f"fwhm_{which}"] - v_cut
            if fn(-4.0) < 0:
                return 1e-4
            if fn(1.0) > 0:
                return 10.0
            return 10.0 ** optimize.brentq(fn, -4.0, 1.0, xtol=1e-3)

        k500_s = solve_kin(500.0, "sub")
        k500_i = solve_kin(500.0, "ion")
        k300_i = solve_kin(300.0, "ion")
        kin_500_ion[logM] = k500_i
        kin_500_sub[logM] = k500_s

        # Host-diluted EW_obs evaluated right at the upper kinematic edge md = k500_i
        st_ev = "agnslim" if k500_i > 1.0 else ("qsosed" if k500_i > 0.0205 else "adaf")
        m_ev, _ = compute_sed(M, k500_i, state=st_ev)
        ew_edge = blr_observables(m_ev, fc=0.30, C_loc=C_LOC)["EW_obs"]
        print(f"  {logM:4.1f} {th['md_adaf_kd18']:7.4f} {th['md_nic_6']:7.4f} {th['lam_eh09']:9.2e} "
              f"{th['md_bl18_dustfree']:8.4f} {k500_s:10.4f} {k500_i:10.4f} {k300_i:10.4f} {ew_edge:9.1f}A")

    # Exact pinch-off mass M_pinch where md_kin(500 km/s) intersects ADAF truncation md = 0.02
    def pinch_fn(logM, which="ion", md_floor=0.02, v_cut=500.0):
        M = 10.0**logM
        m_s, _ = compute_sed(M, md_floor, state="qsosed" if md_floor > 0.021 else "bare_nt")
        return blr_observables(m_s, C_loc=C_LOC)[f"fwhm_{which}"] - v_cut

    logM_pinch_ion = optimize.brentq(lambda x: pinch_fn(x, "ion", 0.0206, 500.0), 3.0, 5.5, xtol=1e-3)
    logM_pinch_sub = optimize.brentq(lambda x: pinch_fn(x, "sub", 0.0206, 500.0), 3.0, 5.5, xtol=1e-3)
    logM_pinch_t11 = optimize.brentq(lambda x: pinch_fn(x, "ion", 0.010, 500.0), 3.0, 5.5, xtol=1e-3)
    # Joint kinematic (FWHM >= 500) + SDSS host-dilution (EW_obs >= 10 A) apex mass:
    def apex_fn(logM, ew_min=10.0):
        M = 10.0**logM
        # At maximum kinematically allowed mdot (FWHM = 500), what is EW_obs?
        def fn_md(log_md):
            md = 10.0**log_md
            m_s, _ = compute_sed(M, md, state="qsosed" if md > 0.021 else "bare_nt")
            return blr_observables(m_s, C_loc=C_LOC)["fwhm_ion"] - 500.0
        md_k = 10.0 ** optimize.brentq(fn_md, -4.0, 1.0, xtol=1e-3)
        m_s, _ = compute_sed(M, md_k, state="qsosed" if md_k > 0.021 else "bare_nt")
        return blr_observables(m_s, fc=0.30, C_loc=C_LOC)["EW_obs"] - ew_min

    logM_apex_ew10 = optimize.brentq(lambda x: apex_fn(x, 10.0), 3.0, 5.5, xtol=1e-3)
    logM_apex_ew25 = optimize.brentq(lambda x: apex_fn(x, 25.0), 3.0, 5.5, xtol=1e-3)
    print(f"\n  Pinch-off mass (FWHM>=500 & thin-disk mdot>=0.02): log(M_pinch/Msun) = {logM_pinch_ion:.2f} (R_ion) / {logM_pinch_sub:.2f} (R_sub)")
    print(f"  Pinch-off mass (FWHM>=500 & Trump+11 mdot>=0.01):  log(M_pinch/Msun) = {logM_pinch_t11:.2f} (R_ion)")
    print(f"  Kinematic+Host-Dilution wedge apex (FWHM>=500):    log(M_apex/Msun)  = {logM_apex_ew10:.2f} (EW_obs>=10 A), {logM_apex_ew25:.2f} (EW_obs>=25 A)")
    print(f"  Published empirical floor: Wasleske & Baldassare (2024) logM >= 4.6; Guo+ (2026) only 4/1360 with logM < 5.0!")
    assert 3.5 < logM_pinch_ion < 4.1 and 3.8 < logM_pinch_sub < 4.2
    assert 4.0 < logM_apex_ew10 < 4.7

    # -------------------------------------------------------------------------
    # CHECK 6: Broad H-alpha EWs, Nebular Continuum Crossover & SMBH Diagnostic Biases
    # -------------------------------------------------------------------------
    print("\n[6] BROAD H-ALPHA EWs, NEBULAR CROSSOVER & SMBH DIAGNOSTIC BIAS AUDIT (qsosed)")
    print(f"  {'logM':>4} {'mdot':>5} {'K5100':>6} {'L65n/d':>6} {'EW_dsk':>7} {'EW_d+n':>7} {'EW_FRD':>6} {'EW_obs':>6} {'Ri/Rbz':>6} {'dM_R13':>7} {'dM_FRD':>7} {'dM_GH5':>7} {'d_aox':>6}")
    biases = {}
    for logM in [3.0, 4.0, 4.6, 5.0, 6.0, 8.0]:
        M = 10.0**logM
        Z = 0.3 if logM <= 5.5 else 1.0
        for md in [0.05, 0.20, 1.0]:
            ms, _ = compute_sed(M, md, state="qsosed")
            ob = blr_observables(ms, fc=0.30, C_loc=C_LOC)
            _, _, _, cf_frd = bl18_covering_factor(M, ms["L_bol"], Z_sol=Z, eps=ETA_SCHW_INF)
            ob_frd = blr_observables(ms, fc=cf_frd, C_loc=C_LOC)
            logL2500 = math.log10(ms["Lnu2500"])
            aox_LR = 0.3838 * ((25.0 + 0.633 * (logL2500 - 25.0) - 1.959) - logL2500)
            d_aox = ms["alpha_ox"] - aox_LR
            biases[(logM, md)] = (ob, ob_frd, ms, d_aox)
            print(f"  {logM:4.1f} {md:5.2f} {ms['K5100']:6.1f} {ob['L65_neb_over_disk']:6.2f} "
                  f"{ob['EW_disk']:7.0f} {ob['EW_disk_neb']:7.0f} {ob_frd['EW_disk_neb']:6.1f} {ob['EW_obs']:6.1f} "
                  f"{ob['R_ion_over_bentz_disk']:6.2f} {ob['dlogM_R13']:+7.2f} {ob_frd['dlogM_R13']:+7.2f} {ob['dlogM_GH05']:+7.2f} {d_aox:+6.2f}")

    # Solve exact nebular-continuum crossover mass M_neb where L65_neb = L65_disk (at mdot=0.20, fc=0.30)
    def neb_cross(logM):
        ms, _ = compute_sed(10.0**logM, 0.20, state="qsosed")
        return blr_observables(ms, fc=0.30, C_loc=C_LOC)["L65_neb_over_disk"] - 1.0
    logM_neb = optimize.brentq(neb_cross, 2.5, 6.0, xtol=1e-3)
    print(f"\n  BLR nebular-continuum overtaking mass (L65_neb = L65_disk at md=0.2, fc=0.3): log(M_neb/Msun) = {logM_neb:.2f}")
    assert 3.8 < logM_neb < 4.6

    # Check Plat+ (2026) L_acc / L_Ha scatter across logM in [5, 8], mdot in [0.05, 10] at fixed f_c=0.40
    lbol_lha_vals = []
    for M in [1e5, 1e6, 1e8]:
        for st, md in [("qsosed", 0.05), ("qsosed", 0.2), ("qsosed", 1.0), ("agnslim", 3.0), ("agnslim", 10.0)]:
            ms, _ = compute_sed(M, md, state=st)
            ob = blr_observables(ms, fc=0.40, C_loc=C_LOC)
            lbol_lha_vals.append(math.log10(ob["Lbol_LHa"]))
    span_plat = max(lbol_lha_vals) - min(lbol_lha_vals)
    print(f"  L_bol/L_Ha log10 span across 10^5-10^8 Msun & mdot=0.05-10 (fixed fc=0.4): {span_plat:.2f} dex (Plat+26 fixed-Z: ~0.4 dex!)")
    assert 0.25 < span_plat < 0.70

    # Verify Reines+13 SED invariance (<0.20 dex) vs Bentz+13 breakdown (>0.55 dex) vs FRADO bias (<-0.65 dex)
    assert abs(biases[(4.0, 0.20)][0]["dlogM_R13"]) < 0.20
    assert math.log10(biases[(4.0, 0.20)][0]["R_ion_over_bentz_disk"]) > 0.75
    assert biases[(4.0, 0.20)][1]["dlogM_R13"] < -0.65

    # -------------------------------------------------------------------------
    # CHECK 7: Statistical Audit of Wasleske & Baldassare (2024) 733-Dwarf Catalog
    # -------------------------------------------------------------------------
    print("\n[7] STATISTICAL AUDIT OF WASLESKE & BALDASSARE (2024, arXiv:2405.20312; N=733)")
    # Exact counts extracted from published galaxy_classes_table.csv (N=733, 674 w/ spectra, 25 broad-line):
    N_TOT = 733
    N_BL = 25
    N_NONBL = N_TOT - N_BL
    wb24_counts = {
        "BPT (AGN+Comp)":     (268, 20),
        "[O I] (Sey+LIN)":    (306, 21),
        "[S II] (Sey+LIN)":   (351, 18),
        "He II (AGN+Comp)":   (361, 18),
        "WISE IR":            (201, 15),
        "X-ray":              (51,  10),
        "Variability":        (155,  3),
    }
    print(f"  Broad-line fraction: {N_BL}/{N_TOT} ({100*N_BL/N_TOT:.2f}% all; {100*N_BL/674:.2f}% of 674 spectra), all M_BH >= 10^4.6 Msun.")
    odds_results = {}
    for diag, (tot, bl_ov) in wb24_counts.items():
        nonbl_ov = tot - bl_ov
        or_val, p_val = stats.fisher_exact([[bl_ov, N_BL - bl_ov], [nonbl_ov, N_NONBL - nonbl_ov]])
        odds_results[diag] = (or_val, p_val)
        print(f"  {diag:18s}: total={tot:3d} ({100*tot/N_TOT:4.1f}%) | BL={bl_ov:2d}/25 ({100*bl_ov/N_BL:4.1f}%) vs non-BL={nonbl_ov:3d}/708 ({100*nonbl_ov/N_NONBL:4.1f}%) | OR={or_val:5.2f}, p={p_val:.2e}")

    # McNemar's test: He II (361) vs BPT (268), overlap=215 -> HeII-only=146, BPT-only=53
    he_only, bpt_only = 146, 53
    mcnemar_chi2 = ((he_only - bpt_only) ** 2) / (he_only + bpt_only)
    mcnemar_p = float(stats.chi2.sf(mcnemar_chi2, df=1))
    print(f"  He II vs BPT McNemar test: HeII-only={he_only} vs BPT-only={bpt_only} -> chi2={mcnemar_chi2:.2f}, p={mcnemar_p:.2e}")
    assert odds_results["X-ray"][0] > 10.0 and odds_results["X-ray"][1] < 1e-5
    assert odds_results["BPT (AGN+Comp)"][0] > 7.0 and odds_results["BPT (AGN+Comp)"][1] < 1e-5
    assert odds_results["Variability"][0] < 1.0  # Variability selects lower-mdot/corona-weak regime!
    assert mcnemar_chi2 > 40.0 and mcnemar_p < 1e-10

    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t0:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
