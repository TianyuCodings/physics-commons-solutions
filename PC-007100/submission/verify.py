#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-007100 (PC-7100):
  "Host-galaxy locations of fast radio bursts inferred from dispersion and scattering"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network access.
Data files (located in ./data/ relative to this script):
  - data/master_datasets.json          (curated non-overlapping 4-pillar catalog tables)
  - data/chime_sel_4d_order4_snr12.npz (official CHIME/FRB Cat 2 4D logistic selection fit,
                                        McGregor+2026 arXiv:2606.26334 / CHIMEFRB/chimefrb-selection)

Reproduces and asserts every headline calculation in SOLUTION.md:
  1. Cross-matched localized catalog statistics, Rice astrometric broadening audit,
     and propagation falsification of Gordon+2025's 2D-light-only GC flags on 20220105A & 20210117A.
  2. Physical near-source gas ceilings from host |RM|, |B_par|, repeater DM/tau stability,
     and 400 MHz free-free optical depth.
  3. Exact algebraic Horner factorization check of the 70-term degree-4 4D CHIME selection function.
  4. Unified 3D ray-traced 4-pillar Bayesian/profile-likelihood inference:
     - Mode I (pure propagation + projected positions, no morphological labels)
     - Mode II strict & trace-SF (+ unbiased CRAFT quiescent elliptical 20241027B)
     - Mode IIb (+ Gordon+2025 3 non-CRAFT repeaters)
     - Regime B (strict zero near-source gas, DM_HII = 0)
  5. Single-pillar decomposition & full 4-pillar Posterior Predictive Checks (PPCs).
  6. Step-by-step Chawla+2022 (2107.10858) diagnostic ablation.
  7. Orthogonal 10-variant systematic sensitivity envelope.
"""
import os
import json
import time
from itertools import combinations_with_replacement
import numpy as np
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "data", "master_datasets.json")
SEL_PATH = os.path.join(HERE, "data", "chime_sel_4d_order4_snr12.npz")

# =====================================================================
# 1. Planck 2018 Cosmology & Macquart IGM Relation
# =====================================================================
H0 = 67.4
OM_M = 0.315
OM_L = 0.685
OM_B = 0.0493
F_IGM = 0.83
C_KMS = 299792.458
G_SI = 6.67430e-11
M_P_SI = 1.67262192e-27
MPC_M = 3.08567758149e22
PC_CM = 3.08567758149e18
H0_SI = H0 * 1000.0 / MPC_M
RHO_C = 3.0 * H0_SI**2 / (8.0 * np.pi * G_SI)
CHI_E = 0.878
N_E0_CM3 = (CHI_E * F_IGM * OM_B * RHO_C / M_P_SI) * 1e-6
DH_PC = (C_KMS * 1000.0 / H0_SI) / (PC_CM * 1e-2)

_Z_GRID = np.linspace(0.0, 3.0, 3001)
_EZ = np.sqrt(OM_M * (1.0 + _Z_GRID)**3 + OM_L)
_DC_MPC = np.zeros_like(_Z_GRID)
_DC_MPC[1:] = np.cumsum(0.5 * (1.0/_EZ[:-1] + 1.0/_EZ[1:]) * np.diff(_Z_GRID)) * (C_KMS / H0)
_DL_MPC = _DC_MPC * (1.0 + _Z_GRID)
_DV_DZ = (_DC_MPC**2) / _EZ
_IGM_INT = np.zeros_like(_Z_GRID)
_IGM_INT[1:] = np.cumsum(0.5 * ((1.0+_Z_GRID[:-1])/_EZ[:-1] + (1.0+_Z_GRID[1:])/_EZ[1:]) * np.diff(_Z_GRID))
_DM_IGM_MEAN = N_E0_CM3 * DH_PC * _IGM_INT

# Cosmic intervening-galaxy ISM optical depth ~ int_0^z (1+z')^2 / E(z') dz', normalized to 1 at z=0.30
_INT_OPT = np.zeros_like(_Z_GRID)
_INT_OPT[1:] = np.cumsum(0.5 * (((1.0+_Z_GRID[:-1])**2)/_EZ[:-1] + ((1.0+_Z_GRID[1:])**2)/_EZ[1:]) * np.diff(_Z_GRID))
_INT_OPT /= np.interp(0.30, _Z_GRID, _INT_OPT)

# 28-point rational-mapped Gauss-Legendre ray-tracing quadrature along observer LOS
_GL_X, _GL_W = np.polynomial.legendre.leggauss(28)
_U_NODES = 0.5 * (_GL_X + 1.0)
_U_WEIGHTS = 0.5 * _GL_W
_S_MAP = _U_NODES / (1.0 - _U_NODES + 0.02)
_DS_DU = 1.02 / (1.0 - _U_NODES + 0.02)**2
_W_EFF = _U_WEIGHTS * _DS_DU

# 18-point Gauss-Legendre quadrature in log10(F) in [-1.0, 3.0] for exact CHIME 4D energy integral
_FGLX, _FGLW = np.polynomial.legendre.leggauss(18)
_F_NODES = 10.0**(0.5 * (3.0 - (-1.0)) * _FGLX + 0.5 * (3.0 + (-1.0)))
_D_LNF_W = 0.5 * (3.0 - (-1.0)) * np.log(10.0) * _FGLW

def sfrd_md14(z):
    return 0.015 * ((1.0 + z)**2.7) / (1.0 + ((1.0 + z) / 2.9)**5.6)

def stellar_mass_rate(z):
    return ((1.0 + z)**1.0) / (1.0 + ((1.0 + z) / 2.2)**4.0)

def sech2(x):
    ax = np.minimum(np.abs(x), 20.0)
    return np.where(np.abs(x) >= 20.0, 0.0, 1.0 / (np.cosh(ax)**2))

def sample_sersic_2d_r(N, n, re, rng):
    bn = 2.0 * n - 1.0/3.0 + 4.0/(405.0*n) + 46.0/(25515.0*n**2)
    u = rng.gamma(2.0 * n, 1.0, size=N)
    return re * (u / bn)**n

def log_rice_pdf(r_obs, r_true, sigma):
    s2 = sigma * sigma
    arg = (r_obs * r_true) / s2
    return (np.log(np.maximum(r_obs, 1e-6) / s2)
            - 0.5 * ((r_obs - r_true)**2) / s2
            + np.log(np.maximum(special.i0e(arg), 1e-300)))

def make_schechter_survival(gamma_E):
    ln_u = np.linspace(-14.0, 4.5, 2500)
    u = np.exp(ln_u)
    integrand = (u**gamma_E) * np.exp(-u)
    surv = np.cumsum(integrand[::-1])[::-1] * (ln_u[1] - ln_u[0])
    return ln_u, np.maximum(surv, 1e-300)

def w_quantile(v, w, qs):
    idx = np.argsort(v)
    cdf = np.cumsum(w[idx]) / np.sum(w)
    return np.interp(qs, cdf, v[idx])

# =====================================================================
# 2. Exact 4D CHIME/FRB Catalog 2 Logistic Selection Function (2606.26334)
# =====================================================================
class Chime4DSelection:
    def __init__(self, npz_path):
        d = np.load(npz_path, allow_pickle=True)
        self.beta = np.asarray(d["beta_est"], dtype=float)
        self.order = 4
        self.combos = []
        for o in range(1, self.order + 1):
            for c in combinations_with_replacement(range(4), o):
                self.combos.append(c)
        assert 1 + len(self.combos) == len(self.beta) == 70
        self.f_pow_terms = [[] for _ in range(5)]
        self.f_pow_terms[0].append((self.beta[0], ()))
        for k, combo in enumerate(self.combos, start=1):
            p_f = combo.count(0)
            rem = tuple(idx - 1 for idx in combo if idx != 0)
            self.f_pow_terms[p_f].append((self.beta[k], rem))

    def eval_prob_direct(self, fluence_jyms, tau_1ghz_ms, width_ms, dm_tot):
        F = np.clip(np.asarray(fluence_jyms, dtype=float), 0.1, 500.0)
        tau1 = np.clip(np.asarray(tau_1ghz_ms, dtype=float), 0.005, 12.0)
        w = np.clip(np.asarray(width_ms, dtype=float), 0.15, 40.0)
        dm = np.clip(np.asarray(dm_tot, dtype=float), 100.0, 3500.0)
        X_log = np.column_stack([np.log10(F), np.log10(tau1), np.log10(w), np.log10(dm)])
        eta = np.full(len(F), self.beta[0], dtype=float)
        for k, combo in enumerate(self.combos, start=1):
            term = X_log[:, combo[0]].copy()
            for idx in combo[1:]:
                term *= X_log[:, idx]
            eta += self.beta[k] * term
        p = 1.0 / (1.0 + np.exp(-np.clip(eta, -50.0, 50.0)))
        raw_tau = np.asarray(tau_1ghz_ms, dtype=float)
        p = np.where(raw_tau > 12.0, p * (12.0 / np.maximum(raw_tau, 12.0))**2, p)
        p = np.where(np.asarray(dm_tot) < 100.0, 0.0, p)
        return p

    def eval_energy_integrated(self, tau_1ghz_ms, width_ms, dm_tot, u_per_Jyms, gamma_E, u_min_cut):
        tau1 = np.clip(np.asarray(tau_1ghz_ms, dtype=float), 0.005, 12.0)
        w = np.clip(np.asarray(width_ms, dtype=float), 0.15, 40.0)
        dm = np.clip(np.asarray(dm_tot, dtype=float), 100.0, 3500.0)
        X3 = [np.log10(tau1), np.log10(w), np.log10(dm)]
        N = len(tau1)
        coeffs = []
        for p in range(5):
            acc = np.zeros(N, dtype=float)
            for b, rem in self.f_pow_terms[p]:
                if not rem:
                    acc += b
                else:
                    t = X3[rem[0]].copy()
                    for idx in rem[1:]:
                        t *= X3[idx]
                    acc += b * t
            coeffs.append(acc)
        raw_tau = np.asarray(tau_1ghz_ms, dtype=float)
        scale_over = np.where(raw_tau > 12.0, (12.0 / np.maximum(raw_tau, 12.0))**2, 1.0)
        scale_over = np.where(np.asarray(dm_tot) < 100.0, 0.0, scale_over)
        x0 = np.log10(np.clip(_F_NODES, 0.1, 500.0))[None, :]
        eta = coeffs[4][:, None] * x0 + coeffs[3][:, None]
        eta = eta * x0 + coeffs[2][:, None]
        eta = eta * x0 + coeffs[1][:, None]
        eta = eta * x0 + coeffs[0][:, None]
        prob = 1.0 / (1.0 + np.exp(-np.clip(eta, -50.0, 50.0)))
        uk = u_per_Jyms[:, None] * _F_NODES[None, :]
        ok = (uk >= u_min_cut) & (uk < 60.0)
        pE = np.where(ok, (np.maximum(uk, 1e-30)**gamma_E) * np.exp(-np.minimum(uk, 60.0)), 0.0)
        return np.sum((prob * pE) * _D_LNF_W[None, :], axis=1) * scale_over

# =====================================================================
# 3. Precomputed 3D Ray-Traced Sightline Pools (Ocker+2022 + Spiral Arms)
# =====================================================================
class SightlinePools:
    def __init__(self, N_pool=16000, seed=20260710, f_arm=0.35, arm_contrast=2.5,
                 h_src_kpc=0.20, re_gc_ratio=2.5, f_ell_in_off=0.35,
                 dm_host_halo_med=25.0, dm_mw_halo=35.0, F_igm=0.32,
                 same_z_evol=True, alpha_sp=-1.5, alpha_sc=-4.0,
                 p_int_z03=0.023, chawla_cgm=False, ftilde_cgm=1e-4):
        self.N = N_pool
        self.dm_mw_halo = dm_mw_halo
        self.alpha_sp = alpha_sp
        self.alpha_sc = alpha_sc
        self.ftilde_cgm = ftilde_cgm
        self.f_ell_in_off = f_ell_in_off
        rng = np.random.default_rng(seed)
        self.D = self._build(N_pool, rng, False, f_arm, arm_contrast, h_src_kpc,
                             re_gc_ratio, 0.0, dm_host_halo_med, F_igm, "sfr", chawla_cgm)
        self.O = self._build(N_pool, rng, True, f_arm, arm_contrast, h_src_kpc,
                             re_gc_ratio, f_ell_in_off, dm_host_halo_med, F_igm,
                             "sfr" if same_z_evol else "old", chawla_cgm)
        if p_int_z03 > 0.0:
            rng_int = np.random.default_rng(seed + 99911)
            for pool in (self.D, self.O):
                z = pool["z"]
                lam = p_int_z03 * np.interp(z, _Z_GRID, _INT_OPT)
                hit = rng_int.random(len(z)) < (1.0 - np.exp(-lam))
                z_L = z * rng_int.uniform(0.2, 0.8, len(z))
                dm_int = np.where(hit, (60.0 * np.exp(0.7 * rng_int.standard_normal(len(z)))) / (1.0 + z_L), 0.0)
                tau_int = np.where(hit, 2.0 * np.exp(1.1 * rng_int.standard_normal(len(z))) / ((1.0 + z_L)**3), 0.0)
                pool["dm_igm"] = pool["dm_igm"] + dm_int
                pool["tau_cgm_obs_1g"] = pool["tau_cgm_obs_1g"] + tau_int

    def _build(self, N, rng, is_off, f_arm, arm_contrast, h_src_kpc, re_gc_ratio,
               f_ell_in_off, dm_host_halo_med, F_igm, z_mode, chawla_cgm):
        is_ell = (rng.random(N) < f_ell_in_off) if is_off else np.zeros(N, dtype=bool)
        log_mstar = np.clip(np.where(is_ell, rng.normal(11.1, 0.35, N), rng.normal(10.25, 0.65, N)), 8.0, 11.8)
        re_kpc = np.clip(4.1 * (10.0**(0.22 * (log_mstar - 10.33))) * np.exp(rng.normal(0.0, 0.35, N)), 0.6, 20.0)
        scale_len = re_kpc / 3.5

        cos_i = rng.uniform(0.0, 1.0, N)
        sin_i = np.sqrt(1.0 - cos_i**2)
        q_obs = np.where(is_ell, rng.uniform(0.65, 1.0, N), np.sqrt(cos_i**2 + (0.20 * sin_i)**2))

        tan_psi = np.tan(np.deg2rad(15.0))
        if not is_off:
            R_disk = rng.gamma(2.0, re_kpc / 1.67834699, N)
            on_arm = rng.random(N) < f_arm
            phi_rand = rng.uniform(0.0, 2.0 * np.pi, N)
            arm_branch = rng.integers(0, 2, N) * np.pi
            phi_arm = (np.log(np.maximum(R_disk, 0.05) / re_kpc) / tan_psi + arm_branch
                       + rng.normal(0.0, 0.30, N)) % (2.0 * np.pi)
            phi_d = np.where(on_arm, phi_arm, phi_rand)
            u_z = rng.uniform(0.002, 0.998, N)
            z0 = (h_src_kpc * scale_len) * np.arctanh(2.0 * u_z - 1.0)
            x0 = R_disk * np.cos(phi_d)
            y0 = R_disk * np.sin(phi_d)
        else:
            r3d_off = sample_sersic_2d_r(N, 2.0, re_gc_ratio * re_kpc, rng) * 1.273
            mu_sph = rng.uniform(-1.0, 1.0, N)
            sin_th = np.sqrt(1.0 - mu_sph**2)
            az_sph = rng.uniform(0.0, 2.0 * np.pi, N)
            x0 = r3d_off * sin_th * np.cos(az_sph)
            y0 = r3d_off * sin_th * np.sin(az_sph)
            z0 = r3d_off * mu_sph

        r_perp_re = np.hypot(x0, y0 * cos_i - z0 * sin_i) / re_kpc

        L_quad = 0.5 * re_kpc[:, None]
        s_kpc = L_quad * _S_MAP[None, :]
        ds_pc = (L_quad * _W_EFF[None, :]) * 1000.0
        xs = x0[:, None]
        ys = y0[:, None] + s_kpc * sin_i[:, None]
        zs = z0[:, None] + s_kpc * cos_i[:, None]
        Rs = np.hypot(xs, ys)

        n0_thin = np.clip(rng.normal(0.20, 0.07, N), 0.03, 0.60)
        n0_thick = np.clip(rng.normal(0.015, 0.005, N), 0.003, 0.05)
        n0_ell = np.clip(rng.normal(0.015, 0.005, N), 0.003, 0.05)

        A_arm = (arm_contrast - 1.0) / (arm_contrast + 1.0)
        if A_arm > 0:
            arm_phase = 2.0 * (np.arctan2(ys, xs) - np.log(np.maximum(Rs, 0.05) / re_kpc[:, None]) / tan_psi)
            arm_mod = 1.0 + A_arm * np.cos(arm_phase)
        else:
            arm_mod = 1.0

        ne_thin = n0_thin[:, None] * arm_mod * sech2(Rs / (5.0 * scale_len[:, None])) * sech2(zs / (0.20 * scale_len[:, None]))
        ne_thick = n0_thick[:, None] * sech2(Rs / (10.0 * scale_len[:, None])) * sech2(zs / (1.60 * scale_len[:, None]))
        ne_ell = n0_ell[:, None] * sech2(np.sqrt(Rs**2 + zs**2) / (5.0 * scale_len[:, None]))

        dm_thin_u = np.where(is_ell, 0.0, np.sum(ne_thin * ds_pc, axis=1))
        dm_thick_u = np.where(is_ell, 0.0, np.sum(ne_thick * ds_pc, axis=1))
        dm_ell_u = np.where(is_ell, np.sum(ne_ell * ds_pc, axis=1), 0.0)

        r3_src = np.sqrt(x0**2 + y0**2 + z0**2)
        dm_halo = (dm_host_halo_med * (10.0**(0.25 * (log_mstar - 10.33)))
                   * np.exp(rng.normal(0.0, 0.35, N)) / (1.0 + (r3_src / 25.0)**1.2))

        z = np.exp(rng.uniform(np.log(0.008), np.log(2.2), N))
        dv_dz = np.interp(z, _Z_GRID, _DV_DZ)
        psi = sfrd_md14(z) if z_mode == "sfr" else stellar_mass_rate(z)
        z_vol_w = z * dv_dz * psi / (1.0 + z)
        z_vol_w /= np.mean(z_vol_w)

        mu_igm = np.interp(z, _Z_GRID, _DM_IGM_MEAN)
        frac_sig = np.minimum(F_igm / np.sqrt(np.maximum(z, 0.01)), 0.85)
        sig_ln = np.sqrt(np.log(1.0 + frac_sig**2))
        dm_igm = mu_igm * np.exp(-0.5 * sig_ln**2 + sig_ln * rng.standard_normal(N))
        dm_mw_disk = 30.0 / rng.uniform(0.18, 1.0, N)
        w_obs_ms = 0.60 * np.exp(1.25 * rng.standard_normal(N)) * (1.0 + z)
        dL_cm = np.interp(z, _Z_GRID, _DL_MPC) * 3.08567758e24
        E_per_Jyms_base = (4.0 * np.pi * (dL_cm**2) * 1e9 * 1e-26) / ((1.0 + z)**(2.0 + self.alpha_sp))

        if chawla_cgm:
            n_int = rng.poisson(np.maximum(1.5 * z, 0.01))
            tau_cgm_obs_1g = np.where(n_int > 0, 0.35 * (z**1.5) * np.exp(1.1 * rng.standard_normal(N)), 0.0)
        else:
            tau_cgm_obs_1g = np.zeros(N)

        return {
            "is_off": is_off, "is_ell": is_ell, "q": q_obs, "r_perp_re": r_perp_re,
            "dm_thin_u": dm_thin_u, "dm_thick_u": dm_thick_u, "dm_ell_u": dm_ell_u, "dm_halo": dm_halo,
            "u_hii": rng.random(N), "z_hii_norm": rng.standard_normal(N),
            "z_ft_thin": rng.standard_normal(N), "z_ft_thick": rng.standard_normal(N),
            "z_ft_hii": rng.standard_normal(N), "z_ft_halo": rng.standard_normal(N),
            "z_b_thin": rng.standard_normal(N), "z_b_thick": rng.standard_normal(N),
            "z_b_hii": rng.standard_normal(N), "z_b_halo": rng.standard_normal(N),
            "z": z, "z_vol_w": z_vol_w, "dm_igm": dm_igm, "dm_mw_disk": dm_mw_disk,
            "w_obs_ms": w_obs_ms, "E_per_Jyms_base": E_per_Jyms_base,
            "tau_cgm_obs_1g": tau_cgm_obs_1g,
        }

# =====================================================================
# 4. Unified 4-Pillar Likelihood Engine
# =====================================================================
class FourPillarModel:
    def __init__(self, pools, chime_sel, master, tau_cut_chime=0.50,
                 b_disk_uG=2.5, b_hii_uG=7.0,
                 include_extra3_gordon=False, exclude_20221219A=False):
        self.pools = pools
        self.chime_sel = chime_sel
        self.master = master
        self.tau_cut_chime = tau_cut_chime
        self.b_disk_uG = b_disk_uG
        self.b_hii_uG = b_hii_uG

        self.dm_edges = np.array([0.0, 150.0, 250.0, 375.0, 525.0, 725.0, 1000.0, 1400.0, 5000.0])
        self.tau_edges = np.array([tau_cut_chime, 1.5, 4.0, 10.0, 500.0])
        c2 = master["chime_cat2"]
        c_dm = np.array(c2["dm_ex"], dtype=float)
        c_t6 = np.array(c2["tau_600_ms"], dtype=float)
        c_ul = np.array(c2["is_ul"], dtype=bool)
        self.chime_counts = self._bin_chime_2d(c_dm, np.where(c_ul, 0.0, c_t6))
        self.chime_N = int(np.sum(self.chime_counts))

        self.craft = list(master["craft"])
        if include_extra3_gordon:
            for r in master["gordon_extra3"]:
                self.craft.append({
                    "frb": r["frb"], "z": r["z"], "in_gordon": True,
                    "off_re": r["off_re"], "sig_eff_re": r["sig_eff_re"],
                    "is_elliptical": r["is_elliptical"],
                    "in_marnoch": False, "in_james": False, "dm_host_athuk": r["dm_host_athuk"],
                })
        self.dsa = [r for r in master["dsa110"] if not (exclude_20221219A and r["is_intervening_dom"])]
        self.athuk_uniq_nr = [
            r for r in master["athukoralalage2026"]
            if (not r["in_craft_or_dsa"]) and (not r["is_repeater"])
        ]
        self._prep_arrays()

    def _prep_arrays(self):
        Nc = len(self.craft)
        self.c_has_g = np.array([bool(r.get("in_gordon")) for r in self.craft])
        self.c_off = np.array([r.get("off_re", 0.0) for r in self.craft], dtype=float)
        self.c_sigr = np.array([np.sqrt(r.get("sig_eff_re", 0.0)**2 + 0.12**2) for r in self.craft], dtype=float)
        self.c_ell = np.array([bool(r.get("is_elliptical")) for r in self.craft])
        self.c_has_m = np.array([bool(r.get("in_marnoch")) for r in self.craft])
        self.c_q = np.array([r.get("q", 0.5) for r in self.craft], dtype=float)
        self.c_sq = np.array([np.sqrt(r.get("q_err", 0.02)**2 + 0.08**2) for r in self.craft], dtype=float)
        self.c_dm = np.zeros(Nc); self.c_sdm = np.ones(Nc); self.c_has_dm = np.zeros(Nc, dtype=bool)
        for i, r in enumerate(self.craft):
            if r.get("in_marnoch"):
                z = r["z"]
                mu_i = float(np.interp(z, _Z_GRID, _DM_IGM_MEAN))
                sig_igm = mu_i * min(0.32 / np.sqrt(max(z, 0.01)), 0.85)
                self.c_dm[i] = r["dm_excess_rest"]
                self.c_sdm[i] = np.sqrt(r["dm_excess_rest_err"]**2 + ((1.0 + z) * sig_igm)**2 + 25.0**2)
                self.c_has_dm[i] = True
            elif r.get("dm_host_athuk") is not None:
                self.c_dm[i] = r["dm_host_athuk"]; self.c_sdm[i] = 45.0; self.c_has_dm[i] = True
        self.c_has_j = np.array([bool(r.get("in_james")) for r in self.craft])
        self.c_ltau = np.array([np.log10(max(r.get("tau_host_1ghz_ms", 1.0), 1e-4)) for r in self.craft], dtype=float)
        self.c_ltmax = np.array([np.log10(max(r.get("tau_host_1ghz_max_ms", 100.0), 1e-3)) for r in self.craft], dtype=float)

        self._rice_D = np.zeros((Nc, self.pools.N)); self._rice_O = np.zeros((Nc, self.pools.N))
        self._q_D = np.zeros((Nc, self.pools.N));    self._q_O = np.zeros((Nc, self.pools.N))
        for i in range(Nc):
            if self.c_has_g[i]:
                self._rice_D[i] = log_rice_pdf(self.c_off[i], self.pools.D["r_perp_re"], self.c_sigr[i])
                self._rice_O[i] = log_rice_pdf(self.c_off[i], self.pools.O["r_perp_re"], self.c_sigr[i])
            if self.c_has_m[i]:
                self._q_D[i] = -0.5 * ((self.c_q[i] - self.pools.D["q"]) / self.c_sq[i])**2 - np.log(self.c_sq[i] * np.sqrt(2*np.pi))
                self._q_O[i] = -0.5 * ((self.c_q[i] - self.pools.O["q"]) / self.c_sq[i])**2 - np.log(self.c_sq[i] * np.sqrt(2*np.pi))

        self.d_dm = np.array([r["dm_host"] for r in self.dsa], dtype=float)
        self.d_sdm = np.array([np.sqrt(r["dm_host_err"]**2 + 25.0**2) for r in self.dsa], dtype=float)
        self.d_has_t = np.array([r["tau_host_1ghz_ms"] is not None for r in self.dsa])
        self.d_tul = np.array([bool(r["tau_is_ul"]) for r in self.dsa])
        self.d_ltau = np.array([np.log10(max(r["tau_host_1ghz_ms"], 1e-4)) if r["tau_host_1ghz_ms"] is not None else 0.0 for r in self.dsa], dtype=float)
        self.d_has_rm = np.array([r["abs_rm_host"] is not None for r in self.dsa])
        self.d_lrm = np.array([np.log10(max(r["abs_rm_host"], 1.0)) if r["abs_rm_host"] is not None else 0.0 for r in self.dsa], dtype=float)

        self.a_dm = np.array([r["dm_host"] for r in self.athuk_uniq_nr], dtype=float)
        self.a_sdm = np.array([np.sqrt(r["dm_host_err"]**2 + 25.0**2) for r in self.athuk_uniq_nr], dtype=float)

    def _bin_chime_2d(self, dm_ex, tau_600, weights=None):
        n_dm = len(self.dm_edges) - 1; n_tau = len(self.tau_edges)
        dm_idx = np.clip(np.searchsorted(self.dm_edges, dm_ex, side="right") - 1, 0, n_dm - 1)
        tau_idx = np.zeros(len(tau_600), dtype=int)
        above = tau_600 >= self.tau_cut_chime
        if np.any(above):
            tau_idx[above] = 1 + np.clip(np.searchsorted(self.tau_edges, tau_600[above], side="right") - 1, 0, n_tau - 2)
        flat = dm_idx * n_tau + tau_idx
        hist = np.bincount(flat, weights=weights, minlength=n_dm * n_tau).astype(float)
        return hist.reshape(n_dm, n_tau)

    def eval_pool(self, pool, ism_scale, log10_ft_thin, sigma_ln_ft,
                  f_hii, dm_hii_med, log10_ft_hii, log_E_star, gamma_E, beta_z, gamma_ft_z):
        z = pool["z"]
        evol = (1.0 + z)**beta_z
        ft_evol = (1.0 + z)**gamma_ft_z
        dm_thin = ism_scale * evol * pool["dm_thin_u"]
        dm_thick = ism_scale * pool["dm_thick_u"]
        dm_ell = ism_scale * pool["dm_ell_u"]
        dm_halo = pool["dm_halo"]

        if (not pool["is_off"]) and (dm_hii_med > 0.0) and (f_hii > 0.0):
            has_hii = pool["u_hii"] < f_hii
            dm_hii = np.where(has_hii, dm_hii_med * (evol**0.5) * np.exp(0.85 * pool["z_hii_norm"]), 0.0)
        else:
            dm_hii = np.zeros(len(z))
        dm_host = dm_thin + dm_thick + dm_ell + dm_halo + dm_hii

        PREF = 4.803e-5
        ft_thin = (10.0**log10_ft_thin) * ft_evol * np.exp(sigma_ln_ft * pool["z_ft_thin"])
        ft_thick = 0.003 * np.exp(0.5 * pool["z_ft_thick"])
        ft_hii = (10.0**log10_ft_hii) * ft_evol * np.exp(sigma_ln_ft * pool["z_ft_hii"])
        ft_halo = self.pools.ftilde_cgm * np.exp(0.5 * pool["z_ft_halo"])
        tau_host_1g = PREF * (ft_thin * dm_thin**2 + ft_thick * (dm_thick**2 + dm_ell**2)
                              + ft_hii * dm_hii**2 + ft_halo * dm_halo**2) + 1e-5

        rm_host = 0.812 * (
            self.b_disk_uG * pool["z_b_thin"] * dm_thin
            + 0.5 * self.b_disk_uG * pool["z_b_thick"] * (dm_thick + dm_ell)
            + self.b_hii_uG * pool["z_b_hii"] * dm_hii
            + 0.3 * pool["z_b_halo"] * dm_halo
        )
        abs_rm = np.abs(rm_host)
        abs_bpar = 1.232 * abs_rm / np.maximum(dm_host, 1.0)

        dm_ex_obs = self.pools.dm_mw_halo + pool["dm_igm"] + dm_host / (1.0 + z)
        dm_tot_obs = pool["dm_mw_disk"] + dm_ex_obs
        asc = self.pools.alpha_sc
        tau_obs_1g = tau_host_1g * ((1.0 + z)**(1.0 + asc)) + pool["tau_cgm_obs_1g"]
        tau_obs_600 = tau_obs_1g * (0.6**asc)
        w_obs = pool["w_obs_ms"]

        E_star = 10.0**log_E_star
        u_per_Jyms = pool["E_per_Jyms_base"] / E_star
        u_min_cut = 1e37 / E_star

        W_chime = self.chime_sel.eval_energy_integrated(
            tau_obs_1g, w_obs, dm_tot_obs, u_per_Jyms, gamma_E, u_min_cut
        ) * pool["z_vol_w"]

        ln_u_g, surv_g = make_schechter_survival(gamma_E)
        tau_craft = tau_obs_1g * (1.18**asc)
        w_eff_craft = np.sqrt(w_obs**2 + tau_craft**2 + 1.18**2 + (0.60 * dm_tot_obs / 500.0)**2)
        u_c = np.maximum(22.0 * np.sqrt(w_eff_craft / 1.18) * u_per_Jyms, u_min_cut)
        W_craft = pool["z_vol_w"] * np.interp(np.log(u_c), ln_u_g, surv_g, left=surv_g[0], right=0.0)

        tau_dsa = tau_obs_1g * (1.40**asc)
        w_eff_dsa = np.sqrt(w_obs**2 + tau_dsa**2 + 0.262**2 + (0.25 * dm_tot_obs / 500.0)**2)
        u_d = np.maximum(6.0 * np.sqrt(w_eff_dsa / 1.0) * u_per_Jyms, u_min_cut)
        W_dsa = pool["z_vol_w"] * np.interp(np.log(u_d), ln_u_g, surv_g, left=surv_g[0], right=0.0)

        return {
            "dm_host": dm_host, "tau_host_1g": tau_host_1g,
            "log10_tau_host": np.log10(np.maximum(tau_host_1g, 1e-6)),
            "abs_rm": abs_rm, "log10_rm": np.log10(np.maximum(abs_rm, 1.0)), "abs_bpar": abs_bpar,
            "dm_ex_obs": dm_ex_obs, "tau_obs_600": tau_obs_600,
            "q": pool["q"], "r_perp_re": pool["r_perp_re"], "z": z,
            "W_chime": W_chime, "W_craft": W_craft, "W_dsa": W_dsa,
        }

    def eval_components(self, resD, resO, include_morph=False, eps_ell_D=1e-9, loc_stride=1, need_O=True):
        sl = slice(None, None, loc_stride)
        wD_c = resD["W_craft"][sl]; wD_c = wD_c / np.sum(wD_c)
        wD_d = resD["W_dsa"][sl];   wD_d = wD_d / np.sum(wD_d)

        def craft_vec(res, w_norm, rice_mat, q_mat, is_disk):
            lp = rice_mat[:, sl] + q_mat[:, sl]
            if include_morph:
                p_ell = max(eps_ell_D, 1e-9) if is_disk else self.pools.f_ell_in_off
                morph_add = np.where(self.c_has_g, np.where(self.c_ell, np.log(p_ell), np.log(1.0 - p_ell)), 0.0)
                lp = lp + morph_add[:, None]
            dm_k = res["dm_host"][sl]; lt_k = res["log10_tau_host"][sl]
            idx_dm = np.where(self.c_has_dm)[0]
            if len(idx_dm):
                diff = (self.c_dm[idx_dm, None] - dm_k[None, :]) / self.c_sdm[idx_dm, None]
                lp[idx_dm] += -0.5 * diff**2 - np.log(self.c_sdm[idx_dm, None] * np.sqrt(2*np.pi))
            idx_j = np.where(self.c_has_j)[0]
            if len(idx_j):
                sig_lt = 0.30
                diff_t = (self.c_ltau[idx_j, None] - lt_k[None, :]) / sig_lt
                lp[idx_j] += -0.5 * diff_t**2 - np.log(sig_lt * np.sqrt(2*np.pi))
                surv = special.ndtr((self.c_ltmax[idx_j, None] - lt_k[None, :]) / sig_lt)
                denom = np.maximum(surv @ w_norm, 1e-30)
                lp[idx_j] -= np.log(denom)[:, None]
            m = np.max(lp, axis=1)
            return m + np.log(np.maximum(np.exp(lp - m[:, None]) @ w_norm, 1e-300))

        def dsa_vec(res, w_norm):
            dm_k = res["dm_host"][sl]; lt_k = res["log10_tau_host"][sl]; lrm_k = res["log10_rm"][sl]
            diff_dm = (self.d_dm[:, None] - dm_k[None, :]) / self.d_sdm[:, None]
            lp = -0.5 * diff_dm**2 - np.log(self.d_sdm[:, None] * np.sqrt(2*np.pi))
            sig_lt = 0.30
            idx_det = np.where(self.d_has_t & (~self.d_tul))[0]
            idx_ul = np.where(self.d_has_t & self.d_tul)[0]
            if len(idx_det):
                dt = (self.d_ltau[idx_det, None] - lt_k[None, :]) / sig_lt
                lp[idx_det] += -0.5 * dt**2 - np.log(sig_lt * np.sqrt(2*np.pi))
            if len(idx_ul):
                cdf = np.maximum(special.ndtr((self.d_ltau[idx_ul, None] - lt_k[None, :]) / sig_lt), 1e-12)
                lp[idx_ul] += np.log(cdf)
            m1 = np.max(lp, axis=1)
            logL_dt = m1 + np.log(np.maximum(np.exp(lp - m1[:, None]) @ w_norm, 1e-300))
            lp_rm = lp.copy()
            idx_rm = np.where(self.d_has_rm)[0]
            if len(idx_rm):
                drm = (self.d_lrm[idx_rm, None] - lrm_k[None, :]) / 0.35
                lp_rm[idx_rm] += -0.5 * drm**2 - np.log(0.35 * np.sqrt(2*np.pi))
            m2 = np.max(lp_rm, axis=1)
            return logL_dt, m2 + np.log(np.maximum(np.exp(lp_rm - m2[:, None]) @ w_norm, 1e-300))

        def ath_vec(res, w_norm):
            dm_k = res["dm_host"][sl]
            diff = (self.a_dm[:, None] - dm_k[None, :]) / self.a_sdm[:, None]
            lp = -0.5 * diff**2 - np.log(self.a_sdm[:, None] * np.sqrt(2*np.pi))
            m = np.max(lp, axis=1)
            return m + np.log(np.maximum(np.exp(lp - m[:, None]) @ w_norm, 1e-300))

        cD = craft_vec(resD, wD_c, self._rice_D, self._q_D, True)
        ddtD, dfD = dsa_vec(resD, wD_d)
        aD = ath_vec(resD, wD_d)
        P_D = self._bin_chime_2d(resD["dm_ex_obs"], resD["tau_obs_600"], weights=resD["W_chime"])
        P_D = P_D + 1e-6 * np.sum(P_D); P_D /= np.sum(P_D)

        if need_O:
            wO_c = resO["W_craft"][sl]; wO_c = wO_c / np.sum(wO_c)
            wO_d = resO["W_dsa"][sl];   wO_d = wO_d / np.sum(wO_d)
            cO = craft_vec(resO, wO_c, self._rice_O, self._q_O, False)
            ddtO, dfO = dsa_vec(resO, wO_d)
            aO = ath_vec(resO, wO_d)
            P_O = self._bin_chime_2d(resO["dm_ex_obs"], resO["tau_obs_600"], weights=resO["W_chime"])
            P_O = P_O + 1e-6 * np.sum(P_O); P_O /= np.sum(P_O)
            wb_cO, wb_aO, wb_dO = float(np.mean(resO["W_chime"])), float(np.mean(resO["W_craft"])), float(np.mean(resO["W_dsa"]))
        else:
            cO, ddtO, dfO, aO, P_O = cD, ddtD, dfD, aD, P_D
            wb_cO = wb_aO = wb_dO = 1.0

        return {
            "craft_D": cD, "craft_O": cO, "dsa_dt_D": ddtD, "dsa_dt_O": ddtO,
            "dsa_full_D": dfD, "dsa_full_O": dfO, "ath_D": aD, "ath_O": aO,
            "P_chime_D": P_D, "P_chime_O": P_O,
            "Wbar_chime_D": float(np.mean(resD["W_chime"])), "Wbar_chime_O": wb_cO,
            "Wbar_craft_D": float(np.mean(resD["W_craft"])), "Wbar_craft_O": wb_aO,
            "Wbar_dsa_D": float(np.mean(resD["W_dsa"])), "Wbar_dsa_O": wb_dO,
        }

    def mix_ll(self, comp, f_off, pillars=("craft", "dsa_full", "athuk", "chime")):
        def df(f, wd, wo):
            return 0.0 if f <= 0 else (1.0 if f >= 1 else (f * wo) / ((1.0 - f) * wd + f * wo))
        fc = df(f_off, comp["Wbar_craft_D"], comp["Wbar_craft_O"])
        fd = df(f_off, comp["Wbar_dsa_D"], comp["Wbar_dsa_O"])
        fh = df(f_off, comp["Wbar_chime_D"], comp["Wbar_chime_O"])
        def lm(lD, lO, f):
            if f <= 0: return float(np.sum(lD))
            if f >= 1: return float(np.sum(lO))
            m = np.maximum(lD, lO)
            return float(np.sum(m + np.log((1.0 - f) * np.exp(lD - m) + f * np.exp(lO - m))))
        out = {}
        if "craft" in pillars: out["craft"] = lm(comp["craft_D"], comp["craft_O"], fc)
        if "dsa_full" in pillars: out["dsa_full"] = lm(comp["dsa_full_D"], comp["dsa_full_O"], fd)
        if "athuk" in pillars: out["athuk"] = lm(comp["ath_D"], comp["ath_O"], fd)
        if "chime" in pillars:
            Pm = (1.0 - fh) * comp["P_chime_D"] + fh * comp["P_chime_O"]
            out["chime"] = float(np.sum(self.chime_counts * np.log(np.maximum(Pm, 1e-12))))
        out["total"] = sum(out.values())
        out["f_det_craft"] = fc; out["f_det_dsa"] = fd; out["f_det_chime"] = fh
        return out

def fit_anchor(inf, f_off, x_init, zero_hii=False, fix_evol=None, maxfev=360, loc_stride=4):
    bounds = [
        (-0.45, 0.45), (-1.2, 1.5), (0.4, 2.5),
        (0.0, 0.0) if zero_hii else (0.05, 1.0),
        (0.0, 0.0) if zero_hii else (0.0, 260.0),
        (-1.2, 1.8), (40.4, 42.2), (-0.95, -0.15),
        (0.0, 0.0) if fix_evol == 0.0 else (0.0, 1.8)
    ]
    def unpack(x):
        ism = 10.0**np.clip(x[0], -0.45, 0.45)
        lft = np.clip(x[1], -1.2, 1.5)
        sft = np.clip(x[2], 0.4, 2.5)
        fhii = 0.0 if zero_hii else np.clip(x[3], 0.05, 1.0)
        hii = 0.0 if zero_hii else np.clip(x[4], 0.0, 260.0)
        lfh = np.clip(x[5], -1.2, 1.8)
        lEs = np.clip(x[6], 40.4, 42.2)
        gam = np.clip(x[7], -0.95, -0.15)
        bz = fix_evol if fix_evol is not None else np.clip(x[8], 0.0, 1.8)
        gftz = 0.0 if fix_evol == 0.0 else 1.5 * bz
        return ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz

    def log_prior(ism, lft, sft, lfh, lEs, gam, bz):
        return float(
            -0.5*(np.log10(ism)/0.30)**2 - 0.5*(lft/0.80)**2 - 0.5*((sft-1.2)/0.60)**2
            - 0.5*((lfh-0.30)/0.80)**2 - 0.5*((lEs-41.4)/0.60)**2
            - 0.5*((gam+0.60)/0.40)**2 - 0.5*((bz-0.75)/0.75)**2
        )

    def obj(x):
        ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz = unpack(x)
        resD = inf.eval_pool(inf.pools.D, ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz)
        resO = inf.eval_pool(inf.pools.O, ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz) if f_off > 0 else resD
        comp = inf.eval_components(resD, resO, include_morph=False, loc_stride=loc_stride, need_O=(f_off > 0))
        ll = inf.mix_ll(comp, f_off)["total"]
        lp = log_prior(ism, lft, sft, lfh, lEs, gam, bz)
        pen = sum(1e4 * (lo - xi)**2 if xi < lo else (1e4 * (xi - hi)**2 if xi > hi else 0.0)
                  for xi, (lo, hi) in zip(x, bounds))
        return -(ll + lp) + pen

    x0 = np.array(x_init, dtype=float)
    if zero_hii: x0[3] = 0.0; x0[4] = 0.0
    if fix_evol == 0.0: x0[8] = 0.0
    active = [i for i, (lo, hi) in enumerate(bounds) if hi > lo]
    steps = np.array([0.08, 0.18, 0.18, 0.10, 18.0, 0.18, 0.15, 0.08, 0.18])[active]
    simplex = np.zeros((len(active) + 1, len(active)))
    simplex[0] = x0[active]
    for k in range(len(active)):
        simplex[k + 1] = x0[active].copy(); simplex[k + 1, k] += steps[k]

    def obj_act(xa):
        xf = x0.copy(); xf[active] = xa
        return obj(xf)

    res = optimize.minimize(obj_act, x0[active], method="Nelder-Mead",
                            options={"initial_simplex": simplex, "maxfev": maxfev, "xatol": 3e-3, "fatol": 3e-2})
    xf = x0.copy(); xf[active] = res.x
    ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz = unpack(xf)
    resD = inf.eval_pool(inf.pools.D, ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz)
    resO = inf.eval_pool(inf.pools.O, ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz)
    comp = inf.eval_components(resD, resO, include_morph=False, loc_stride=1, need_O=True)
    parts = inf.mix_ll(comp, f_off)
    lp = log_prior(ism, lft, sft, lfh, lEs, gam, bz)
    fh = parts["f_det_chime"]
    Pm = (1.0 - fh) * comp["P_chime_D"] + fh * comp["P_chime_O"]
    exp_c = inf.chime_N * Pm
    obs_c = inf.chime_counts
    m_pos = obs_c > 0
    g2 = float(2.0 * np.sum(obs_c[m_pos] * np.log(obs_c[m_pos] / np.maximum(exp_c[m_pos], 1e-12))))
    return {
        "x": xf, "params": dict(f_off=f_off, ism_scale=ism, ft_thin=10**lft, sig_ln_ft=sft,
                                f_hii=fhii, dm_hii=hii, ft_hii=10**lfh, log_E_star=lEs,
                                gamma_E=gam, beta_z=bz),
        "logL": parts, "logPrior": lp, "logPost": float(parts["total"] + lp),
        "G2_chime": g2, "B_chime": float(comp["Wbar_chime_O"] / comp["Wbar_chime_D"]),
        "B_craft": float(comp["Wbar_craft_O"] / comp["Wbar_craft_D"]),
        "B_dsa": float(comp["Wbar_dsa_O"] / comp["Wbar_dsa_D"]),
        "comp": comp, "resD": resD, "resO": resO,
    }

def profile_from_anchors(inf, anchors, f_grid, include_morph=False, eps_ell_D=1e-9, prior_fmax=0.50):
    comps = []
    for a in anchors:
        c = a["comp"] if not include_morph else inf.eval_components(
            a["resD"], a["resO"], include_morph=True, eps_ell_D=eps_ell_D, loc_stride=1, need_O=True
        )
        comps.append((c, a))
    rows = []
    for fo in f_grid:
        bc, ba = max(comps, key=lambda ca: inf.mix_ll(ca[0], fo)["total"] + ca[1]["logPrior"])
        parts = inf.mix_ll(bc, fo)
        fh = parts["f_det_chime"]
        Pm = (1.0 - fh) * bc["P_chime_D"] + fh * bc["P_chime_O"]
        exp_c = inf.chime_N * Pm
        obs_c = inf.chime_counts
        m_pos = obs_c > 0
        g2 = float(2.0 * np.sum(obs_c[m_pos] * np.log(obs_c[m_pos] / np.maximum(exp_c[m_pos], 1e-12))))
        rows.append({
            "f_off": float(fo), "logPost": float(parts["total"] + ba["logPrior"]),
            "logL": parts, "G2": g2, "anchor": ba,
        })
    f_arr = np.array([r["f_off"] for r in rows])
    lp_arr = np.array([r["logPost"] for r in rows])
    fc_arr = np.array([r["logL"]["f_det_craft"] for r in rows])
    fd_arr = np.array([r["logL"]["f_det_dsa"] for r in rows])
    fh_arr = np.array([r["logL"]["f_det_chime"] for r in rows])

    f_fine = np.linspace(f_arr[0], min(f_arr[-1], prior_fmax), 2001)
    lp_fine = np.interp(f_fine, f_arr, lp_arr)
    m = np.max(lp_fine)
    unnorm = np.exp(lp_fine - m)
    Z1_rel = float(np.trapezoid(unnorm, f_fine) / prior_fmax)
    ln_B10 = float(m + np.log(max(Z1_rel, 1e-300)) - lp_arr[0])
    pdf = unnorm / np.trapezoid(unnorm, f_fine)
    cdf = np.zeros_like(f_fine)
    cdf[1:] = np.cumsum(0.5 * (pdf[:-1] + pdf[1:]) * np.diff(f_fine))
    cdf /= cdf[-1]
    q_f = np.interp([0.025, 0.16, 0.50, 0.84, 0.95, 0.975], cdf, f_fine)
    return {
        "rows": rows, "f_map": float(f_fine[np.argmax(lp_fine)]), "ln_B10": ln_B10,
        "intr": dict(zip(["q025","q16","q50","q84","q95","q975"], [float(x) for x in q_f])),
        "chime": dict(zip(["q025","q16","q50","q84","q95","q975"], [float(x) for x in np.interp(q_f, f_arr, fh_arr)])),
        "craft": dict(zip(["q025","q16","q50","q84","q95","q975"], [float(x) for x in np.interp(q_f, f_arr, fc_arr)])),
        "dsa": dict(zip(["q025","q16","q50","q84","q95","q975"], [float(x) for x in np.interp(q_f, f_arr, fd_arr)])),
    }

def main():
    t0 = time.time()
    with open(DATA_PATH) as f:
        master = json.load(f)
    chime_sel = Chime4DSelection(SEL_PATH)

    print("=========================================================================")
    print("PC-007100 (PC-7100) VERIFICATION SUITE")
    print("=========================================================================")

    # ------------------------------------------------------------------
    # CHECK 1: Empirical Cross-Match & Astrometric Rice Inflation Audit
    # ------------------------------------------------------------------
    craft = master["craft"]
    g34 = [r for r in craft if r["in_gordon"]]
    m34 = [r for r in craft if r["in_marnoch"]]
    j29 = [r for r in craft if r["in_james"]]
    dsa = master["dsa110"]
    c2 = master["chime_cat2"]
    assert len(craft) == 41 and len(g34) == 34 and len(m34) == 34 and len(j29) == 29
    assert len(dsa) == 43 and c2["N"] == 2072

    off34 = np.array([r["off_re"] for r in g34])
    sig34 = np.array([r["sig_eff_re"] for r in g34])
    rho_os, p_os = stats.spearmanr(sig34, off34)
    hi_off = off34[sig34 < 0.25]
    hi_noell = np.array([r["off_re"] for r in g34 if r["sig_eff_re"] < 0.25 and not r["is_elliptical"]])
    gt2 = [r for r in g34 if r["off_re"] > 2.0]
    mq = np.array([r["q"] for r in m34]); mdm = np.array([r["dm_excess_rest"] for r in m34])
    rp_m, pp_m = stats.pearsonr(mq, mdm); rs_m, ps_m = stats.spearmanr(mq, mdm)

    print("\n[CHECK 1] Empirical Cross-Match & Astrometric Rice Broadening Audit")
    print(f"  Master non-overlapping counts: CRAFT={len(craft)} (Gordon={len(g34)}, Marnoch={len(m34)}, James={len(j29)}), DSA-110={len(dsa)}, CHIME Cat2={c2['N']}")
    print(f"  Marnoch+2026 DM'_excess vs q (N=34): Pearson r={rp_m:.3f} (p={pp_m:.4f}), Spearman rho={rs_m:.3f} (p={ps_m:.4f}), q<0.35={np.sum(mq<0.35)}/34 ({np.mean(mq<0.35):.3f})")
    print(f"  Gordon+2025 CRAFT (N=34): med r_perp/r_e={np.median(off34):.3f}, <=1r_e={np.mean(off34<=1):.3f}, >2r_e={np.sum(off34>2)}/34")
    print(f"  Spearman(r_perp/r_e, sigma_loc/r_e) = {rho_os:+.3f} (p={p_os:.2e})")
    print(f"  High-precision subset (sigma_loc/r_e < 0.25, N={len(hi_off)}): med={np.median(hi_off):.3f} r_e (no-ell N={len(hi_noell)} med={np.median(hi_noell):.3f}), >2r_e={np.sum(hi_off>2)}/{len(hi_off)}")
    print(f"  All {len(gt2)} CRAFT bursts with r_perp > 2 r_e:")
    for r in sorted(gt2, key=lambda x: -x["off_re"]):
        dm_v = r.get("dm_excess_rest", r.get("dm_host_athuk", np.nan))
        tau_v = r.get("tau_host_1ghz_ms", np.nan)
        print(f"    {r['frb']}: off/re={r['off_re']:.2f}, sig/re={r['sig_eff_re']:.2f}, q={r.get('q',np.nan):.2f}, DM_host/ex={dm_v:.0f}, tau_host_1GHz={tau_v:.2f} ms")
        assert r["sig_eff_re"] > 0.70 and dm_v >= 195.0
        if np.isfinite(tau_v):
            assert tau_v >= 1.1
    assert rho_os > 0.60 and p_os < 1e-4 and np.sum(hi_off > 2) == 0
    assert sum(r["is_elliptical"] for r in g34) == 1

    # ------------------------------------------------------------------
    # CHECK 2: Physical Near-Source Gas Ceilings (RM, Stability, Free-Free)
    # ------------------------------------------------------------------
    b_dsa = np.array([r["abs_b_par_uG"] for r in dsa if r["abs_b_par_uG"] is not None])
    rm_dsa = np.array([r["abs_rm_host"] for r in dsa if r["abs_rm_host"] is not None])
    dm_dsa = np.array([r["dm_host"] for r in dsa])
    q90_rm = float(np.percentile(rm_dsa, 90))
    dm_mG_ceil = q90_rm / (0.812 * 1000.0)   # 1 mG shell ceiling at q90 |RM|
    dm_snr_30 = 0.5 * 30.0 * 1.0             # Curtin+2025 |dDM/dt|<=1 pc cm^-3 yr^-1 at t=30 yr
    dm_snr_100 = 0.5 * 100.0 * 1.0           # at t=100 yr
    # Free-free optical depth at 400 MHz for quasi-static HII cloudlet (DM=28, L=10 pc, T=1e4 K, f=1):
    tau_ff_400 = 3.37e-3 * (0.4**(-2.1)) * (1.0 / 10.0) * (28.0 / 100.0)**2
    print("\n[CHECK 2] Physical Near-Source Gas Ceilings (Verdi+2026 RM + Curtin+2025 Stability)")
    print(f"  DSA-110 (N=43): med DM_host={np.median(dm_dsa):.1f}, <50={np.sum(dm_dsa<50)}/43 ({np.mean(dm_dsa<50):.3f}), <100={np.sum(dm_dsa<100)}/43")
    print(f"  DSA-110 RM (N={len(rm_dsa)}): med |RM|={np.median(rm_dsa):.1f}, q90 |RM|={q90_rm:.1f} rad m^-2")
    print(f"  DSA-110 |B_par| (N={len(b_dsa)}): med={np.median(b_dsa):.2f} uG, <6 uG={np.sum(b_dsa<6)}/{len(b_dsa)} ({np.mean(b_dsa<6):.3f}), max={np.max(b_dsa):.2f} uG")
    print(f"  1 mG compact nebula ceiling (|RM|<q90): DM_mG <= {dm_mG_ceil:.2f} pc cm^-3")
    print(f"  Expanding SNR ceiling (|dDM/dt|<=1 pc cm^-3 yr^-1): DM_SNR <= {dm_snr_30:.0f}-{dm_snr_100:.0f} pc cm^-3 (t_age=30-100 yr)")
    print(f"  Quasi-static H II cloudlet (DM=28 pc cm^-3, L=10 pc): tau_ff(400 MHz) = {tau_ff_400:.2e} << 1")
    assert np.mean(b_dsa < 6.0) > 0.85 and np.max(b_dsa) < 15.0 and dm_mG_ceil < 2.0 and tau_ff_400 < 1e-3

    # ------------------------------------------------------------------
    # CHECK 3: Exact Horner Factorization of 70-Term 4D CHIME Selection
    # ------------------------------------------------------------------
    rng_chk = np.random.default_rng(101)
    t_chk = 10.0**rng_chk.uniform(-3.0, 1.5, 400)
    w_chk = 10.0**rng_chk.uniform(-1.0, 1.2, 400)
    d_chk = rng_chk.uniform(120.0, 2500.0, 400)
    u_chk = 10.0**rng_chk.uniform(-3.0, 0.0, 400)
    W_fast = chime_sel.eval_energy_integrated(t_chk, w_chk, d_chk, u_chk, -0.8, 1e-4)
    W_ref = np.zeros(400)
    for k in range(len(_F_NODES)):
        Fk = _F_NODES[k]; uk = Fk * u_chk
        pE = np.where((uk >= 1e-4) & (uk < 60.0), (uk**-0.8) * np.exp(-np.minimum(uk, 60.0)), 0.0)
        W_ref += _D_LNF_W[k] * pE * chime_sel.eval_prob_direct(np.full(400, Fk), t_chk, w_chk, d_chk)
    rel_err = float(np.max(np.abs(W_fast - W_ref) / np.maximum(W_ref, 1e-12)))
    print(f"\n[CHECK 3] Exact 4D CHIME Selection Horner Factorization: max rel diff = {rel_err:.2e}")
    assert rel_err < 1e-12

    # ------------------------------------------------------------------
    # CHECK 4: Unified 4-Pillar Inference (Baseline N = 2 x 16,000)
    # ------------------------------------------------------------------
    print("\n[CHECK 4] Unified 4-Pillar Joint Inference (2 x 16,000 3D Ray-Traced Sightlines)")
    pools = SightlinePools(N_pool=16000, seed=20260710)
    inf = FourPillarModel(pools, chime_sel, master)
    x_global = [0.09, -0.92, 1.55, 0.80, 28.0, 1.70, 41.72, -0.90, 1.35]

    a0 = fit_anchor(inf, 0.000, x_global, maxfev=450, loc_stride=4)
    a3 = fit_anchor(inf, 0.030, a0["x"], maxfev=380, loc_stride=4)
    a6 = fit_anchor(inf, 0.060, a3["x"], maxfev=320, loc_stride=4)
    a10 = fit_anchor(inf, 0.100, a6["x"], maxfev=300, loc_stride=4)
    # Cross-polish a0 from a3 to guarantee f_off=0 explores same global basin
    a0_chk = fit_anchor(inf, 0.000, a3["x"], maxfev=300, loc_stride=4)
    if a0_chk["logPost"] > a0["logPost"]:
        a0 = a0_chk
    anchors = [a0, a3, a6, a10]

    f_grid = [0.000, 0.003, 0.007, 0.012, 0.020, 0.030, 0.045, 0.065, 0.095, 0.140, 0.200]
    p_I = profile_from_anchors(inf, anchors, f_grid, include_morph=False)
    p_IIs = profile_from_anchors(inf, anchors, f_grid, include_morph=True, eps_ell_D=0.0)
    p_IIt = profile_from_anchors(inf, anchors, f_grid, include_morph=True, eps_ell_D=0.002)

    # Mode IIb (+3 non-CRAFT CHIME repeaters in Gordon+2025)
    inf37 = FourPillarModel(pools, chime_sel, master, include_extra3_gordon=True)
    p_IIb = profile_from_anchors(inf37, anchors, f_grid, include_morph=True, eps_ell_D=0.0)

    # Regime B (strict zero local gas DM_HII = 0)
    rb0 = fit_anchor(inf, 0.000, [0.35, 0.5, 1.5, 0.0, 0.0, 0.0, 41.8, -0.9, 1.4], zero_hii=True, maxfev=400, loc_stride=4)

    lp0_I = p_I["rows"][0]["logPost"]
    print(f"  Mode I (NO morph labels): MAP={p_I['f_map']:.4f}, lnB10={p_I['ln_B10']:+.2f}, G2(0)={p_I['rows'][0]['G2']:.1f}/39, G2(0.03)={p_I['rows'][5]['G2']:.1f}/39")
    print(f"    95% UB: f_off_intr <= {p_I['intr']['q95']:.4f}, f_det_CHIME <= {p_I['chime']['q95']:.3f}, f_det_CRAFT <= {p_I['craft']['q95']:.3f}")
    print(f"    Profile table (f_off | f_CR | f_DS | f_CH | dPost | G2/39 | CRAFT | DSA | CHIME):")
    for r in p_I["rows"]:
        ll = r["logL"]
        print(f"      {r['f_off']:5.3f} | {ll['f_det_craft']:5.3f} | {ll['f_det_dsa']:5.3f} | {ll['f_det_chime']:5.3f} | "
              f"{r['logPost']-lp0_I:+6.2f} | {r['G2']:5.1f} | {ll['craft']:6.1f} | {ll['dsa_full']:6.1f} | {ll['chime']:7.1f}")

    print(f"  Mode II strict (eps_ell_D=0.0, + CRAFT elliptical 20241027B): MAP={p_IIs['f_map']:.4f}, lnB10={p_IIs['ln_B10']:+.2f}, B_CH={a3['B_chime']:.2f}x, B_CR={a3['B_craft']:.2f}x, B_DS={a3['B_dsa']:.2f}x")
    print(f"    f_off_intr      = {p_IIs['intr']['q50']:.4f} (68% [{p_IIs['intr']['q16']:.4f},{p_IIs['intr']['q84']:.4f}], 95% [{p_IIs['intr']['q025']:.4f},{p_IIs['intr']['q975']:.4f}])")
    print(f"    f_off_det_CHIME = {p_IIs['chime']['q50']:.3f} (68% [{p_IIs['chime']['q16']:.3f},{p_IIs['chime']['q84']:.3f}], 95% [{p_IIs['chime']['q025']:.3f},{p_IIs['chime']['q975']:.3f}])")
    print(f"    f_off_det_CRAFT = {p_IIs['craft']['q50']:.3f} (95% [{p_IIs['craft']['q025']:.3f},{p_IIs['craft']['q975']:.3f}])")
    print(f"    f_off_det_DSA   = {p_IIs['dsa']['q50']:.3f} (95% [{p_IIs['dsa']['q025']:.3f},{p_IIs['dsa']['q975']:.3f}])")
    print(f"  Mode II trace-SF (eps_ell_D=0.002): f_off_intr={p_IIt['intr']['q50']:.4f} (95% [{p_IIt['intr']['q025']:.4f},{p_IIt['intr']['q975']:.4f}]), CHIME={p_IIt['chime']['q50']:.3f}")
    print(f"  Mode IIb (+3 CHIME repeaters):      f_off_intr={p_IIb['intr']['q50']:.4f} (95% [{p_IIb['intr']['q025']:.4f},{p_IIb['intr']['q975']:.4f}]), CHIME={p_IIb['chime']['q50']:.3f}")
    dpost_rb = rb0["logPost"] - lp0_I
    print(f"  Best-fit physical parameters (a0 at f_off=0.000): ism_scale={a0['params']['ism_scale']:.2f}, ft_thin={a0['params']['ft_thin']:.2f}, sig_ln_ft={a0['params']['sig_ln_ft']:.2f}, f_hii={a0['params']['f_hii']:.2f}, dm_hii={a0['params']['dm_hii']:.1f}, ft_hii={a0['params']['ft_hii']:.1f}, log_E*={a0['params']['log_E_star']:.2f}, gamma_E={a0['params']['gamma_E']:.2f}, beta_z={a0['params']['beta_z']:.2f}")
    print(f"  Best-fit physical parameters (a3 at f_off=0.030): ism_scale={a3['params']['ism_scale']:.2f}, ft_thin={a3['params']['ft_thin']:.2f}, sig_ln_ft={a3['params']['sig_ln_ft']:.2f}, f_hii={a3['params']['f_hii']:.2f}, dm_hii={a3['params']['dm_hii']:.1f}, ft_hii={a3['params']['ft_hii']:.1f}, log_E*={a3['params']['log_E_star']:.2f}, gamma_E={a3['params']['gamma_E']:.2f}, beta_z={a3['params']['beta_z']:.2f}")
    print(f"  Regime B (strict zero near-source gas DM_HII=0): logPost={rb0['logPost']:.2f} (dPost vs Regime A = {dpost_rb:+.2f}), G2={rb0['G2_chime']:.1f}/39, ism_scale={rb0['params']['ism_scale']:.2f}")

    assert p_I["ln_B10"] < 1.0 and p_I["intr"]["q95"] < 0.07 and p_I["rows"][5]["G2"] < 55.0
    assert 0.010 <= p_IIs["intr"]["q50"] <= 0.055 and 3.5 <= a3["B_chime"] <= 6.5
    assert 1.1 <= a3["B_craft"] <= 1.8 and dpost_rb < -15.0

    # ------------------------------------------------------------------
    # CHECK 5: Single-Pillar Decomposition & Full 4-Pillar PPCs
    # ------------------------------------------------------------------
    print("\n[CHECK 5] Single-Pillar Pull & Posterior Predictive Checks (at Mode II MAP a3, f_off=0.030)")
    c0 = a0["comp"]
    for pname, pset in [("CRAFT_only (no morph)", ("craft",)), ("DSA110_only (DM+tau+RM)", ("dsa_full",)),
                        ("CHIME_Cat2_only", ("chime",)), ("Localized_only", ("craft","dsa_full","athuk"))]:
        vals = [inf.mix_ll(c0, fo, pillars=pset)["total"] for fo in f_grid]
        print(f"  {pname:25s}: dLogL(0.03 vs 0)={vals[5]-vals[0]:+6.2f}, dLogL(0.095 vs 0)={vals[8]-vals[0]:+6.2f}, dLogL(0.20 vs 0)={vals[-1]-vals[0]:+7.2f}")

    rng_ppc = np.random.default_rng(777)
    rD, rO = a3["resD"], a3["resO"]
    fo_map = 0.030
    for sname, wkey in [("CRAFT", "W_craft"), ("DSA110", "W_dsa"), ("CHIME", "W_chime")]:
        w = np.concatenate([(1.0 - fo_map) * rD[wkey], fo_map * rO[wkey]])
        wn = w / np.sum(w)
        dmh = np.concatenate([rD["dm_host"], rO["dm_host"]])
        tauh = np.concatenate([rD["tau_host_1g"], rO["tau_host_1g"]])
        rm = np.concatenate([rD["abs_rm"], rO["abs_rm"]])
        bp = np.concatenate([rD["abs_bpar"], rO["abs_bpar"]])
        q = np.concatenate([rD["q"], rO["q"]])
        rp = np.concatenate([rD["r_perp_re"], rO["r_perp_re"]])
        z = np.concatenate([rD["z"], rO["z"]])
        dmex = np.concatenate([rD["dm_ex_obs"], rO["dm_ex_obs"]])
        t600 = np.concatenate([rD["tau_obs_600"], rO["tau_obs_600"]])
        mok = dmh < 800
        wm = wn[mok] / np.sum(wn[mok])
        qb = np.sum(wm * q[mok]); db = np.sum(wm * dmh[mok])
        sl = float(np.sum(wm * (q[mok]-qb) * (dmh[mok]-db)) / np.sum(wm * (q[mok]-qb)**2))
        extra = ""
        if sname == "CRAFT":
            r_rice = np.concatenate([
                np.hypot(rp[rng_ppc.choice(len(w), 400, p=wn)] + rng_ppc.normal(0, sg, 400), rng_ppc.normal(0, sg, 400))
                for sg in sig34
            ])
            ks_p = stats.ks_2samp(off34, r_rice).pvalue
            extra = f", rp_rice_med={np.median(r_rice):.2f} (KS p={ks_p:.3f})"
            assert ks_p > 0.20 and -380.0 < sl < -180.0
        elif sname == "CHIME":
            m05 = t600 >= 0.50
            f05 = float(np.sum(wn * m05))
            dmx = w_quantile(dmex, w, [0.10, 0.50, 0.90])
            extra = f", DMex=[{dmx[0]:.0f},{dmx[1]:.0f},{dmx[2]:.0f}], tau>=0.5={f05:.3f} (med={w_quantile(t600[m05],w[m05],0.5):.2f}ms)"
            assert 0.37 <= f05 <= 0.48 and 460.0 <= dmx[1] <= 530.0
        print(f"  PPC {sname:6s}: z_med={w_quantile(z,w,0.5):.2f}, DMh_med={w_quantile(dmh,w,0.5):.0f}, tauH_med={w_quantile(tauh,w,0.5):.2f}ms, "
              f"|RM|_med={w_quantile(rm,w,0.5):.0f}, |B|<6uG={np.sum(wn*(bp<6)):.3f}, q<0.35={np.sum(wn*(q<0.35)):.3f}, slope={sl:.0f}, rp_med={w_quantile(rp,w,0.5):.2f}{extra}")

    # ------------------------------------------------------------------
    # CHECK 6: Step-by-Step Chawla+2022 (2107.10858) Ablation
    # ------------------------------------------------------------------
    print("\n[CHECK 6] Chawla+2022 (2107.10858) Step-by-Step Diagnostic Ablation")
    pools_ch = SightlinePools(N_pool=12000, seed=20260710, p_int_z03=0.0, chawla_cgm=True, ftilde_cgm=0.05)
    inf_ch = FourPillarModel(pools_ch, chime_sel, master)
    rD_c = inf_ch.eval_pool(pools_ch.D, 1.2, 0.30, 1.2, 0.85, 150.0, 1.20, 41.30, -0.78, 0.0, 0.0)
    rO_c = inf_ch.eval_pool(pools_ch.O, 1.2, 0.30, 1.2, 0.85, 150.0, 1.20, 41.30, -0.78, 0.0, 0.0)
    comp_c = inf_ch.eval_components(rD_c, rO_c, loc_stride=2, need_O=True)
    f_ab = np.linspace(0.0, 0.80, 81)
    ll_s0 = np.array([inf_ch.mix_ll(comp_c, fo, pillars=("chime",))["total"] for fo in f_ab])
    fo0 = float(f_ab[np.argmax(ll_s0)]); p0 = inf_ch.mix_ll(comp_c, fo0, pillars=("chime",))
    dL_s0 = float(np.max(ll_s0) - ll_s0[0])

    rD_1 = inf.eval_pool(pools.D, 1.2, 0.30, 1.2, 0.85, 150.0, 1.20, 41.30, -0.78, 1.0, 1.5)
    rO_1 = inf.eval_pool(pools.O, 1.2, 0.30, 1.2, 0.85, 150.0, 1.20, 41.30, -0.78, 1.0, 1.5)
    comp_1 = inf.eval_components(rD_1, rO_1, loc_stride=2, need_O=True)
    ll_s1 = np.array([inf.mix_ll(comp_1, fo, pillars=("chime",))["total"] for fo in f_ab])
    fo1 = float(f_ab[np.argmax(ll_s1)]); p1 = inf.mix_ll(comp_1, fo1, pillars=("chime",))
    dL_s1 = float(np.max(ll_s1) - ll_s1[0])

    ll_s2 = np.array([inf.mix_ll(c0, fo, pillars=("chime",))["total"] for fo in f_ab])
    fo2 = float(f_ab[np.argmax(ll_s2)]); p2 = inf.mix_ll(c0, fo2, pillars=("chime",))
    dL_s2 = float(np.max(ll_s2) - ll_s2[0])

    print(f"  Step 0 (Strong CGM + pulsar local gas, CHIME-only)     : f_intr={fo0:.2f}, f_CHIME={p0['f_det_chime']:.2f}, dLogL={dL_s0:+6.1f}")
    print(f"  Step 1 (+ Weak CGM / Ocker+2022, CHIME-only)           : f_intr={fo1:.2f}, f_CHIME={p1['f_det_chime']:.2f}, dLogL={dL_s1:+6.1f}")
    print(f"  Step 2 (+ RM & stability gas ceiling, CHIME-only)      : f_intr={fo2:.2f}, f_CHIME={p2['f_det_chime']:.2f}, dLogL={dL_s2:+6.1f}")
    print(f"  Step 3 (+ Localized CRAFT/DSA-110/RM, Mode I)          : lnB10={p_I['ln_B10']:+.2f}, UB95 intr<={p_I['intr']['q95']:.3f} (CHIME<={p_I['chime']['q95']:.2f})")
    print(f"  Step 4 (+ Unbiased CRAFT elliptical, Mode II strict)   : intr={p_IIs['intr']['q50']:.3f} [{p_IIs['intr']['q025']:.3f},{p_IIs['intr']['q975']:.3f}], CHIME={p_IIs['chime']['q50']:.2f} [{p_IIs['chime']['q025']:.2f},{p_IIs['chime']['q975']:.2f}]")
    assert dL_s0 > 80.0 and dL_s1 < 20.0 and dL_s2 < 5.0

    # ------------------------------------------------------------------
    # CHECK 7: Orthogonal 8-Variant Systematic Sensitivity Check
    # ------------------------------------------------------------------
    print("\n[CHECK 7] Orthogonal 8-Variant Systematic Sensitivity Check (N = 2 x 10,000)")
    sys_specs = [
        ("Static_Hosts_bz0",     dict(),                            0.023, dict(),                   0.0),
        ("Zero_Intervening_ISM", dict(),                            0.000, dict(),                   None),
        ("Smooth_Disk_farm0",    dict(f_arm=0.0, arm_contrast=1.0), 0.023, dict(),                   None),
        ("Pure_SpiralArm_farm1", dict(f_arm=1.0, arm_contrast=3.0), 0.023, dict(),                   None),
        ("Compact_GC_re1.5",     dict(re_gc_ratio=1.5),             0.023, dict(),                   None),
        ("Extended_GC_re4.0",    dict(re_gc_ratio=4.0),             0.023, dict(),                   None),
        ("Delayed_Old_z_Evol",   dict(same_z_evol=False),           0.023, dict(),                   None),
        ("Low_MWhalo_DM20",      dict(dm_mw_halo=20.0),             0.023, dict(),                   None),
    ]
    sys_fgrid = [0.000, 0.004, 0.010, 0.020, 0.035, 0.055, 0.090, 0.150]
    m1_ubs, m2_meds, m2_his, b_chs = [], [], [], []
    for name, pkw, pint, ikw, fev in sys_specs:
        p_s = SightlinePools(N_pool=10000, seed=20260710, p_int_z03=pint, **pkw)
        i_s = FourPillarModel(p_s, chime_sel, master, **ikw)
        s0 = fit_anchor(i_s, 0.000, a0["x"], fix_evol=fev, maxfev=300, loc_stride=4)
        s4 = fit_anchor(i_s, 0.035, s0["x"], fix_evol=fev, maxfev=240, loc_stride=4)
        s0_b = fit_anchor(i_s, 0.000, s4["x"], fix_evol=fev, maxfev=200, loc_stride=4)
        if s0_b["logPost"] > s0["logPost"]:
            s0 = s0_b
        qI = profile_from_anchors(i_s, [s0, s4], sys_fgrid, include_morph=False)
        qII = profile_from_anchors(i_s, [s0, s4], sys_fgrid, include_morph=True, eps_ell_D=0.0)
        m1_ubs.append(qI["intr"]["q95"]); m2_meds.append(qII["intr"]["q50"])
        m2_his.append(qII["intr"]["q975"]); b_chs.append(s4["B_chime"])
        print(f"  {name:22s} | G2={s0['G2_chime']:5.1f} B_CH={s4['B_chime']:5.2f}x | M-I: lnB={qI['ln_B10']:+5.2f} UB95={qI['intr']['q95']:.3f} | "
              f"M-II: intr={qII['intr']['q50']:.3f}[{qII['intr']['q025']:.3f},{qII['intr']['q975']:.3f}] CH={qII['chime']['q50']:.2f}[{qII['chime']['q025']:.2f},{qII['chime']['q975']:.2f}]")
        assert qI["intr"]["q95"] < 0.07 and s4["B_chime"] >= 3.5 and qII["intr"]["q975"] < 0.08
        if fev != 0.0:
            assert qI["ln_B10"] < 1.0

    print(f"  Systematic envelope (8 live variants): B_CHIME in [{min(b_chs):.2f}x, {max(b_chs):.2f}x], "
          f"Mode I UB95 in [{min(m1_ubs):.3f}, {max(m1_ubs):.3f}], Mode II med in [{min(m2_meds):.3f}, {max(m2_meds):.3f}] (max 97.5% <= {max(m2_his):.3f})")

    print(f"\nALL CHECKS PASSED cleanly (elapsed {time.time()-t0:.1f} s).")

if __name__ == "__main__":
    main()
