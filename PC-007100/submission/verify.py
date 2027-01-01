#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-007100 (PC-7100):
  "Host-galaxy locations of fast radio bursts inferred from dispersion and scattering"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network access.
Data files (located in ./data/ relative to this script via Path(__file__).resolve().parent):
  - data/master_datasets.json          (curated non-overlapping 4-pillar catalog tables +
                                        Curtin+2025 arXiv:2411.02870 Table 2 repeater variability)
  - data/chime_sel_4d_order4_snr12.npz (official CHIME/FRB Cat 2 4D logistic selection fit,
                                        McGregor+2026 arXiv:2606.26334 / CHIMEFRB/chimefrb-selection)

Reproduces and asserts every headline calculation in SOLUTION.md and CHANGES.md:
  1. Cross-matched localized catalog statistics, Rice astrometric broadening audit,
     and propagation falsification of Gordon+2025's 2D-light-only GC flags on 20220105A & 20210117A.
  2. Empirical near-source gas ceilings (Verdi+2026 DSA-110 |RM|/|B_par|, Ocker+2022 free-free opacity,
     Curtin+2025 Table 2 repeater DM/tau temporal stability).
  3. Exact algebraic Horner factorization check of the 70-term degree-4 4D CHIME selection function.
  4. Converged 5-seed (20260710, 1, 2, 3, 4) Unified 3D ray-traced 4-pillar inference at N_pool = 40,000:
     - Per-seed & 5-seed ensemble Mode I (no morph labels), Mode II strict & trace-SF, Mode IIb (+3 repeaters)
     - Quantitative repeater DM & scattering temporal-stability likelihood ln L_rep(dDM/dt, dtau/dt | tau_600)
       comparing quasi-static H II cloudlets vs young expanding SNRs (age t_SNR, fixed-scattering DM_loc=150
       pulsar-clump SNR test, and Regime C joint refit)
     - Regime B (strict zero near-source gas, DM_HII = 0)
  5. Single-pillar fixed-nuisance pull diagnostic & full 4-pillar Posterior Predictive Checks (PPCs).
  6. True one-ingredient-at-a-time profiled Chawla+2022 (2107.10858) ablation with explicit RM/stability ceiling
     and full nuisance-parameter refitting at every f_off.
  7. Orthogonal 10-variant live systematic sensitivity envelope (N_pool = 16,000).
"""
import os
# Prevent BLAS thread oversubscription across worker processes (must be set before importing numpy)
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import json
import time
from pathlib import Path
from collections import defaultdict, OrderedDict
from itertools import combinations_with_replacement
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import optimize, special, stats

HERE = Path(__file__).resolve().parent
DATA_PATH = HERE / "data" / "master_datasets.json"
SEL_PATH = HERE / "data" / "chime_sel_4d_order4_snr12.npz"

def _detect_workers():
    if "PC7100_WORKERS" in os.environ:
        return max(1, int(os.environ["PC7100_WORKERS"]))
    n_cpu = os.cpu_count() or 1
    try:
        txt = Path("/sys/fs/cgroup/cpu.max").read_text().strip().split()
        if txt[0] != "max":
            n_cg = max(1, int(round(float(txt[0]) / float(txt[1]))))
            n_cpu = min(n_cpu, n_cg)
    except Exception:
        pass
    return min(n_cpu, 16)

# =====================================================================
# 1. Planck 2018 Cosmology, Quadrature Nodes & Fast LUTs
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

# 18-point Gauss-Legendre quadrature in log10(F) in [-1.0, 3.0] for CHIME 4D energy integral
_FGLX, _FGLW = np.polynomial.legendre.leggauss(18)
_F_NODES = 10.0**(0.5 * (3.0 - (-1.0)) * _FGLX + 0.5 * (3.0 + (-1.0)))
_D_LNF_W = 0.5 * (3.0 - (-1.0)) * np.log(10.0) * _FGLW
_X0_F64 = np.log10(np.clip(_F_NODES, 0.1, 500.0))
_X0_F32 = _X0_F64.astype(np.float32)
_F_NODES_F32 = _F_NODES.astype(np.float32)

_LOG_SQRT_2PI = 0.5 * np.log(2.0 * np.pi)
_SURV_LN_U = np.linspace(-14.0, 4.5, 1200)
_SURV_U = np.exp(_SURV_LN_U)
_SURV_EXP_MU = np.exp(-_SURV_U)
_SURV_DLNU = float(_SURV_LN_U[1] - _SURV_LN_U[0])

# High-precision float32 LUT for ndtr & log_ndtr (used ONLY during Nelder-Mead; exact special.ndtr in final evals)
_LUT_MIN = -8.0
_LUT_MAX = 6.5
_LUT_N = 14500
_LUT_STEP = (_LUT_MAX - _LUT_MIN) / _LUT_N
_LUT_X = _LUT_MIN + np.arange(_LUT_N + 2, dtype=np.float64) * _LUT_STEP
_NDTR_LUT32 = special.ndtr(np.minimum(_LUT_X, _LUT_MAX)).astype(np.float32)
_LOG_NDTR_LUT32 = np.maximum(special.log_ndtr(np.minimum(_LUT_X, _LUT_MAX)), np.log(1e-12)).astype(np.float32)
_LUT_MIN32 = np.float32(_LUT_MIN)
_LUT_INV32 = np.float32(1.0 / _LUT_STEP)
_LUT_MAXI32 = np.float32(_LUT_N)

def _lut_ndtr32(z):
    t = np.clip((z - _LUT_MIN32) * _LUT_INV32, np.float32(0.0), _LUT_MAXI32)
    i = t.astype(np.int32)
    return _NDTR_LUT32[i] + (t - i) * (_NDTR_LUT32[i + 1] - _NDTR_LUT32[i])

def _lut_log_ndtr32(z):
    t = np.clip((z - _LUT_MIN32) * _LUT_INV32, np.float32(0.0), _LUT_MAXI32)
    i = t.astype(np.int32)
    return _LOG_NDTR_LUT32[i] + (t - i) * (_LOG_NDTR_LUT32[i + 1] - _LOG_NDTR_LUT32[i])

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
    integrand = (_SURV_U**gamma_E) * _SURV_EXP_MU
    surv = np.cumsum(integrand[::-1])[::-1] * _SURV_DLNU
    return _SURV_LN_U, np.maximum(surv, 1e-300)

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
        # Group terms by (p_tau, p_dm) for w-precomputation per sightline pool
        self.grouped_td = [defaultdict(list) for _ in range(5)]
        for pf in range(5):
            for b, rem in self.f_pow_terms[pf]:
                self.grouped_td[pf][(rem.count(0), rem.count(2))].append((b, rem.count(1)))

    def precompute_w_coeffs(self, width_ms):
        lw = np.log10(np.clip(np.asarray(width_ms, dtype=float), 0.15, 40.0))
        wp = [np.ones_like(lw), lw, lw*lw, lw*lw*lw, lw*lw*lw*lw]
        wc64 = [{} for _ in range(5)]
        wc32 = [{} for _ in range(5)]
        for pf in range(5):
            for key, lst in self.grouped_td[pf].items():
                acc = np.zeros_like(lw)
                for b, pw in lst:
                    acc += b * wp[pw]
                wc64[pf][key] = acc
                wc32[pf][key] = acc.astype(np.float32)
        return wc64, wc32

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
        wc64, _ = self.precompute_w_coeffs(width_ms)
        return self.eval_energy_precomp(wc64, tau_1ghz_ms, dm_tot, u_per_Jyms, gamma_E, u_min_cut, fast_f32=False)

    def eval_energy_precomp(self, wc, raw_tau1, dm_tot, u_per_Jyms, gamma_E, u_min_cut, fast_f32=False):
        f_gam_w = (_F_NODES**gamma_E) * _D_LNF_W
        if not fast_f32:
            tau1 = np.clip(raw_tau1, 0.005, 12.0)
            dm = np.clip(dm_tot, 100.0, 3500.0)
            lt = np.log10(tau1); ld = np.log10(dm)
            lt2 = lt * lt; lt3 = lt2 * lt; lt4 = lt2 * lt2
            ld2 = ld * ld; ld3 = ld2 * ld; ld4 = ld2 * ld2
            ltp = (None, lt, lt2, lt3, lt4); ldp = (None, ld, ld2, ld3, ld4)
            c = []
            for pf in range(5):
                acc = wc[pf][(0, 0)].copy()
                for (pt, pd), wv in wc[pf].items():
                    if pt == 0 and pd == 0:
                        continue
                    if pt == 0:
                        acc += wv * ldp[pd]
                    elif pd == 0:
                        acc += wv * ltp[pt]
                    else:
                        acc += wv * ltp[pt] * ldp[pd]
                c.append(acc)
            c0, c1, c2, c3, c4 = c
            eta = c4[:, None] * _X0_F64[None, :]
            eta += c3[:, None]; eta *= _X0_F64[None, :]
            eta += c2[:, None]; eta *= _X0_F64[None, :]
            eta += c1[:, None]; eta *= _X0_F64[None, :]
            eta += c0[:, None]
            np.clip(eta, -50.0, 50.0, out=eta)
            np.negative(eta, out=eta)
            np.exp(eta, out=eta)
            eta += 1.0
            uk = u_per_Jyms[:, None] * _F_NODES[None, :]
            ok = (uk >= u_min_cut) & (uk < 60.0)
            np.minimum(uk, 60.0, out=uk)
            np.negative(uk, out=uk)
            np.exp(uk, out=uk)
            uk /= eta
            uk *= ok
            res = (uk @ f_gam_w) * (u_per_Jyms**gamma_E)
        else:
            t32 = np.clip(raw_tau1.astype(np.float32), np.float32(0.005), np.float32(12.0))
            d32 = np.clip(dm_tot.astype(np.float32), np.float32(100.0), np.float32(3500.0))
            lt = np.log10(t32); ld = np.log10(d32)
            lt2 = lt * lt; lt3 = lt2 * lt; lt4 = lt2 * lt2
            ld2 = ld * ld; ld3 = ld2 * ld; ld4 = ld2 * ld2
            ltp = (None, lt, lt2, lt3, lt4); ldp = (None, ld, ld2, ld3, ld4)
            c = []
            for pf in range(5):
                acc = wc[pf][(0, 0)].copy()
                for (pt, pd), wv in wc[pf].items():
                    if pt == 0 and pd == 0:
                        continue
                    if pt == 0:
                        acc += wv * ldp[pd]
                    elif pd == 0:
                        acc += wv * ltp[pt]
                    else:
                        acc += wv * ltp[pt] * ldp[pd]
                c.append(acc)
            c0, c1, c2, c3, c4 = c
            eta = c4[:, None] * _X0_F32[None, :]
            eta += c3[:, None]; eta *= _X0_F32[None, :]
            eta += c2[:, None]; eta *= _X0_F32[None, :]
            eta += c1[:, None]; eta *= _X0_F32[None, :]
            eta += c0[:, None]
            np.clip(eta, np.float32(-40.0), np.float32(40.0), out=eta)
            np.negative(eta, out=eta)
            np.exp(eta, out=eta)
            eta += np.float32(1.0)
            uk = u_per_Jyms.astype(np.float32)[:, None] * _F_NODES_F32[None, :]
            ok = (uk >= np.float32(u_min_cut)) & (uk < np.float32(60.0))
            np.minimum(uk, np.float32(60.0), out=uk)
            np.negative(uk, out=uk)
            np.exp(uk, out=uk)
            uk /= eta
            uk *= ok
            res = (uk @ f_gam_w.astype(np.float32)).astype(np.float64) * (u_per_Jyms**gamma_E)

        over = raw_tau1 > 12.0
        if np.any(over):
            res[over] *= (12.0 / raw_tau1[over])**2
        low_dm = dm_tot < 100.0
        if np.any(low_dm):
            res[low_dm] = 0.0
        return res

# =====================================================================
# 3. Precomputed 3D Ray-Traced Sightline Pools (Ocker+2022 + Spiral Arms)
# =====================================================================
class SightlinePools:
    def __init__(self, N_pool=40000, seed=20260710, f_arm=0.35, arm_contrast=2.5,
                 h_src_kpc=0.20, re_gc_ratio=2.5, f_ell_in_off=0.35,
                 dm_host_halo_med=25.0, dm_mw_halo=35.0, F_igm=0.32,
                 same_z_evol=True, alpha_sp=-1.5, alpha_sc=-4.0,
                 p_int_z03=0.023, chawla_cgm=False, ftilde_cgm=1e-4,
                 chime_sel=None, b_disk_uG=2.5, b_hii_uG=7.0):
        self.N = N_pool
        self.seed = seed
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
        self._enrich(chime_sel, b_disk_uG, b_hii_uG)

    def _enrich(self, chime_sel, b_disk_uG, b_hii_uG):
        PREF = 4.803e-5
        for pool in (self.D, self.O):
            z = pool["z"]
            opz = 1.0 + z
            pool["opz"] = opz
            pool["inv_1pz"] = 1.0 / opz
            pool["inv_1pz2"] = pool["inv_1pz"]**2
            pool["log_1pz"] = np.log(opz)
            pool["opz_scatt"] = opz**(1.0 + self.alpha_sc)
            pool["opz_scatt_600"] = pool["opz_scatt"] * (0.6**self.alpha_sc)
            pool["exp_085_hii"] = np.exp(0.85 * pool["z_hii_norm"])
            ft_thick = 0.003 * np.exp(0.5 * pool["z_ft_thick"])
            ft_halo = self.ftilde_cgm * np.exp(0.5 * pool["z_ft_halo"])
            pool["dm_th_el_u"] = pool["dm_thick_u"] + pool["dm_ell_u"]
            pool["dm_thin_u2_pref"] = PREF * (pool["dm_thin_u"]**2)
            pool["tau_thick_u"] = PREF * ft_thick * (pool["dm_thick_u"]**2 + pool["dm_ell_u"]**2)
            pool["tau_halo_const"] = PREF * ft_halo * (pool["dm_halo"]**2) + 1e-5
            pool["rm_thin_u"] = 0.812 * b_disk_uG * pool["z_b_thin"] * pool["dm_thin_u"]
            pool["rm_thick_u"] = 0.812 * 0.5 * b_disk_uG * pool["z_b_thick"] * pool["dm_th_el_u"]
            pool["rm_hii_u"] = 0.812 * b_hii_uG * pool["z_b_hii"]
            pool["rm_halo_const"] = 0.812 * 0.3 * pool["z_b_halo"] * pool["dm_halo"]
            pool["dm_ex_base"] = self.dm_mw_halo + pool["dm_igm"]
            pool["dm_tot_base"] = pool["dm_mw_disk"] + pool["dm_ex_base"]
            w2 = pool["w_obs_ms"]**2
            pool["craft_w2"] = w2 + 1.18**2
            pool["dsa_w2"] = w2 + 0.262**2
            if chime_sel is not None:
                wc64, wc32 = chime_sel.precompute_w_coeffs(pool["w_obs_ms"])
                pool["chime_wc64"] = wc64
                pool["chime_wc32"] = wc32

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
            "u_snr": rng.random(N), "z_ddm_hii": rng.standard_normal(N),
            "z_ft_thin": rng.standard_normal(N), "z_ft_thick": rng.standard_normal(N),
            "z_ft_hii": rng.standard_normal(N), "z_ft_halo": rng.standard_normal(N),
            "z_b_thin": rng.standard_normal(N), "z_b_thick": rng.standard_normal(N),
            "z_b_hii": rng.standard_normal(N), "z_b_halo": rng.standard_normal(N),
            "z": z, "z_vol_w": z_vol_w, "dm_igm": dm_igm, "dm_mw_disk": dm_mw_disk,
            "w_obs_ms": w_obs_ms, "E_per_Jyms_base": E_per_Jyms_base,
            "tau_cgm_obs_1g": tau_cgm_obs_1g,
        }

# =====================================================================
# 4. Unified 4-Pillar + Quantitative Repeater Stability Likelihood Engine
# =====================================================================
class FourPillarModel:
    def __init__(self, pools, chime_sel, master, tau_cut_chime=0.50,
                 b_disk_uG=2.5, b_hii_uG=7.0,
                 include_extra3_gordon=False, exclude_20221219A=False,
                 rep_clean_only=True, sig_sys_ddm=0.25, sig_sys_dtau=0.50,
                 skip_craft_rice=False):
        self.pools = pools
        self.chime_sel = chime_sel
        self.master = master
        self.tau_cut_chime = tau_cut_chime
        self.b_disk_uG = b_disk_uG
        self.b_hii_uG = b_hii_uG
        self.sig_sys_ddm = sig_sys_ddm
        self.sig_sys_dtau = sig_sys_dtau
        self.skip_craft_rice = skip_craft_rice

        if "chime_wc64" not in pools.D:
            pools._enrich(chime_sel, b_disk_uG, b_hii_uG)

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
        self.repeaters = [
            r for r in master["curtin2025_repeaters"]
            if (not rep_clean_only) or r["clean_sample"]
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

        self._c_idx_dm = np.where(self.c_has_dm)[0]
        self._c_idx_j = np.where(self.c_has_j)[0]
        self._c_inv_sdm = 1.0 / self.c_sdm[self._c_idx_dm, None]
        self._c_log_norm_dm = np.log(self.c_sdm[self._c_idx_dm, None]) + _LOG_SQRT_2PI
        self._c_log_norm_lt = np.log(0.30) + _LOG_SQRT_2PI

        if not self.skip_craft_rice:
            self._rice_q_D = np.zeros((Nc, self.pools.N)); self._rice_q_O = np.zeros((Nc, self.pools.N))
            for i in range(Nc):
                if self.c_has_g[i]:
                    self._rice_q_D[i] += log_rice_pdf(self.c_off[i], self.pools.D["r_perp_re"], self.c_sigr[i])
                    self._rice_q_O[i] += log_rice_pdf(self.c_off[i], self.pools.O["r_perp_re"], self.c_sigr[i])
                if self.c_has_m[i]:
                    lnq = np.log(self.c_sq[i]) + _LOG_SQRT_2PI
                    self._rice_q_D[i] += -0.5 * ((self.c_q[i] - self.pools.D["q"]) / self.c_sq[i])**2 - lnq
                    self._rice_q_O[i] += -0.5 * ((self.c_q[i] - self.pools.O["q"]) / self.c_sq[i])**2 - lnq
            self._rice_q_D32 = self._rice_q_D.astype(np.float32)
            self._rice_q_O32 = self._rice_q_O.astype(np.float32)
        else:
            self._rice_q_D = self._rice_q_O = self._rice_q_D32 = self._rice_q_O32 = None

        self.d_dm = np.array([r["dm_host"] for r in self.dsa], dtype=float)
        self.d_sdm = np.array([np.sqrt(r["dm_host_err"]**2 + 25.0**2) for r in self.dsa], dtype=float)
        self._d_inv_sdm = 1.0 / self.d_sdm[:, None]
        self._d_log_norm_dm = np.log(self.d_sdm[:, None]) + _LOG_SQRT_2PI
        self.d_has_t = np.array([r["tau_host_1ghz_ms"] is not None for r in self.dsa])
        self.d_tul = np.array([bool(r["tau_is_ul"]) for r in self.dsa])
        self.d_ltau = np.array([np.log10(max(r["tau_host_1ghz_ms"], 1e-4)) if r["tau_host_1ghz_ms"] is not None else 0.0 for r in self.dsa], dtype=float)
        self.d_has_rm = np.array([r["abs_rm_host"] is not None for r in self.dsa])
        self.d_lrm = np.array([np.log10(max(r["abs_rm_host"], 1.0)) if r["abs_rm_host"] is not None else 0.0 for r in self.dsa], dtype=float)
        self._d_idx_det = np.where(self.d_has_t & (~self.d_tul))[0]
        self._d_idx_ul = np.where(self.d_has_t & self.d_tul)[0]
        self._d_idx_rm = np.where(self.d_has_rm)[0]
        self._d_log_norm_rm = np.log(0.35) + _LOG_SQRT_2PI

        self.a_dm = np.array([r["dm_host"] for r in self.athuk_uniq_nr], dtype=float)
        self.a_sdm = np.array([np.sqrt(r["dm_host_err"]**2 + 25.0**2) for r in self.athuk_uniq_nr], dtype=float)
        self._a_inv_sdm = 1.0 / self.a_sdm[:, None]
        self._a_log_norm_dm = np.log(self.a_sdm[:, None]) + _LOG_SQRT_2PI

        # Precast float32 arrays for fast Nelder-Mead likelihood evaluation
        self._c_dm32 = self.c_dm[self._c_idx_dm, None].astype(np.float32)
        self._c_isdm32 = self._c_inv_sdm.astype(np.float32)
        self._c_lndm32 = self._c_log_norm_dm.astype(np.float32)
        self._c_lt32 = self.c_ltau[self._c_idx_j, None].astype(np.float32)
        self._c_ltm32 = self.c_ltmax[self._c_idx_j, None].astype(np.float32)
        self._c_lnlt32 = np.float32(self._c_log_norm_lt)
        self._d_dm32 = self.d_dm[:, None].astype(np.float32)
        self._d_isdm32 = self._d_inv_sdm.astype(np.float32)
        self._d_lndm32 = self._d_log_norm_dm.astype(np.float32)
        self._d_lt_det32 = self.d_ltau[self._d_idx_det, None].astype(np.float32)
        self._d_lt_ul32 = self.d_ltau[self._d_idx_ul, None].astype(np.float32)
        self._d_lrm32 = self.d_lrm[self._d_idx_rm, None].astype(np.float32)
        self._d_lnrm32 = np.float32(self._d_log_norm_rm)
        self._a_dm32 = self.a_dm[:, None].astype(np.float32)
        self._a_isdm32 = self._a_inv_sdm.astype(np.float32)
        self._a_lndm32 = self._a_log_norm_dm.astype(np.float32)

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
                  f_hii, dm_hii_med, log10_ft_hii, log_E_star, gamma_E, beta_z, gamma_ft_z,
                  f_snr=0.0, t_snr_yr=30.0, alpha_exp=2.0,
                  fast_opt=False, loc_stride=1, surv_pair=None,
                  need_craft=True, need_dsa=True, need_rm=True, need_rep=False):
        if beta_z != 0.0:
            evol = np.exp(beta_z * pool["log_1pz"])
            ft_evol = (evol * np.sqrt(evol)) if (gamma_ft_z == 1.5 * beta_z) else np.exp(gamma_ft_z * pool["log_1pz"])
        else:
            evol = 1.0
            ft_evol = 1.0 if gamma_ft_z == 0.0 else np.exp(gamma_ft_z * pool["log_1pz"])

        ism_ev = ism_scale * evol
        dm_thin = ism_ev * pool["dm_thin_u"]
        has_local = (not pool["is_off"]) and (dm_hii_med > 0.0) and (f_hii > 0.0)
        if has_local:
            has_hii = pool["u_hii"] < f_hii
            hii_scale = dm_hii_med * (np.sqrt(evol) if beta_z != 0.0 else 1.0)
            dm_hii = np.where(has_hii, hii_scale * pool["exp_085_hii"], 0.0)
            ft_hii = (10.0**log10_ft_hii) * ft_evol * np.exp(sigma_ln_ft * pool["z_ft_hii"])
            tau_loc_1g = 4.803e-5 * ft_hii * (dm_hii * dm_hii)
            dm_host = dm_thin + ism_scale * pool["dm_th_el_u"] + pool["dm_halo"] + dm_hii
        else:
            dm_hii = None
            tau_loc_1g = None
            dm_host = dm_thin + ism_scale * pool["dm_th_el_u"] + pool["dm_halo"]

        ft_thin = (10.0**log10_ft_thin) * ft_evol * np.exp(sigma_ln_ft * pool["z_ft_thin"])
        tau_host_1g = (ism_ev * ism_ev) * ft_thin * pool["dm_thin_u2_pref"] + (ism_scale * ism_scale) * pool["tau_thick_u"] + pool["tau_halo_const"]
        if tau_loc_1g is not None:
            tau_host_1g = tau_host_1g + tau_loc_1g

        dm_host_obs = dm_host * pool["inv_1pz"]
        dm_ex_obs = pool["dm_ex_base"] + dm_host_obs
        dm_tot_obs = pool["dm_tot_base"] + dm_host_obs
        asc = self.pools.alpha_sc
        tau_obs_1g = tau_host_1g * pool["opz_scatt"] + pool["tau_cgm_obs_1g"]
        tau_obs_600 = tau_obs_1g * (0.6**asc)

        E_star = 10.0**log_E_star
        u_per_Jyms = pool["E_per_Jyms_base"] / E_star
        u_min_cut = 1e37 / E_star
        wc = pool["chime_wc32"] if fast_opt else pool["chime_wc64"]
        W_chime = self.chime_sel.eval_energy_precomp(
            wc, tau_obs_1g, dm_tot_obs, u_per_Jyms, gamma_E, u_min_cut, fast_f32=fast_opt
        ) * pool["z_vol_w"]

        out = {
            "dm_host": dm_host, "dm_ex_obs": dm_ex_obs, "tau_obs_600": tau_obs_600,
            "W_chime": W_chime, "loc_stride": loc_stride,
        }

        if not fast_opt:
            out["tau_host_1g"] = tau_host_1g
            out["dm_hii"] = dm_hii if dm_hii is not None else np.zeros(len(dm_host))
            out["q"] = pool["q"]; out["r_perp_re"] = pool["r_perp_re"]; out["z"] = pool["z"]

        sl = slice(None, None, loc_stride) if loc_stride > 1 else slice(None)
        if need_craft or need_dsa:
            out["dm_host_loc"] = dm_host[sl]
            out["log10_tau_host"] = np.log10(np.maximum(tau_host_1g[sl], 1e-6))
            ln_u_g, surv_g = make_schechter_survival(gamma_E) if surv_pair is None else surv_pair
            t1_s = tau_obs_1g[sl]; dt_s = dm_tot_obs[sl]; u_s = u_per_Jyms[sl]; zv_s = pool["z_vol_w"][sl]
            if need_craft:
                tau_craft = t1_s * (1.18**asc)
                w_eff_craft = np.sqrt(pool["craft_w2"][sl] + tau_craft * tau_craft + ((0.60 / 500.0) * dt_s)**2)
                u_c = np.maximum(22.0 * np.sqrt(w_eff_craft / 1.18) * u_s, u_min_cut)
                out["W_craft"] = zv_s * np.interp(np.log(u_c), ln_u_g, surv_g, left=surv_g[0], right=0.0)
            if need_dsa:
                tau_dsa = t1_s * (1.40**asc)
                w_eff_dsa = np.sqrt(pool["dsa_w2"][sl] + tau_dsa * tau_dsa + ((0.25 / 500.0) * dt_s)**2)
                u_d = np.maximum(6.0 * np.sqrt(w_eff_dsa) * u_s, u_min_cut)
                out["W_dsa"] = zv_s * np.interp(np.log(u_d), ln_u_g, surv_g, left=surv_g[0], right=0.0)

        if need_rm:
            ism_ev_s = ism_ev[sl] if isinstance(ism_ev, np.ndarray) else ism_ev
            rm_host = ism_ev_s * pool["rm_thin_u"][sl] + ism_scale * pool["rm_thick_u"][sl] + pool["rm_halo_const"][sl]
            if dm_hii is not None:
                rm_host = rm_host + dm_hii[sl] * pool["rm_hii_u"][sl]
            abs_rm = np.abs(rm_host)
            out["abs_rm"] = abs_rm
            out["log10_rm"] = np.log10(np.maximum(abs_rm, 1.0))
            if not fast_opt:
                out["abs_bpar"] = 1.232 * abs_rm / np.maximum(dm_host[sl], 1.0)

        if need_rep:
            if (not pool["is_off"]) and (dm_hii is not None):
                tau_loc_obs_600 = tau_loc_1g * pool["opz_scatt_600"]
                sig_ddm_hii = 2.2e-4 * dm_hii * pool["inv_1pz2"]
                ddm_hii = sig_ddm_hii * pool["z_ddm_hii"]
                dtau_hii = 2.0 * tau_loc_obs_600 * pool["opz"] * ddm_hii / np.maximum(dm_hii, 1.0)
                if f_snr > 0.0:
                    is_snr = pool["u_snr"] < f_snr
                    ddm_snr = -alpha_exp * dm_hii * pool["inv_1pz2"] / t_snr_yr
                    dtau_snr = -2.0 * alpha_exp * tau_loc_obs_600 * pool["inv_1pz"] / t_snr_yr
                    out["ddm_obs"] = np.where(is_snr, ddm_snr, ddm_hii)
                    out["dtau_obs_600"] = np.where(is_snr, dtau_snr, dtau_hii)
                else:
                    out["ddm_obs"] = ddm_hii
                    out["dtau_obs_600"] = dtau_hii
            else:
                out["ddm_obs"] = np.zeros(len(dm_host))
                out["dtau_obs_600"] = np.zeros(len(dm_host))
        return out

    def eval_repeater_ll(self, resD, resO, f_off, rep_list=None, sig_lt=0.30):
        """Conditional Rao-Blackwellized log-likelihood: sum_j log p(dDM/dt_j, dtau_600/dt_j | tau_600_j)."""
        reps = self.repeaters if rep_list is None else rep_list
        lt6_D = np.log10(np.maximum(resD["tau_obs_600"], 1e-5))
        lt6_O = np.log10(np.maximum(resO["tau_obs_600"], 1e-5))
        wD = resD["W_chime"]; wDn = wD / np.sum(wD)
        wO = resO["W_chime"]; wOn = wO / np.sum(wO)
        wd = float(np.mean(wD)); wo = float(np.mean(wO))
        fh = 0.0 if f_off <= 0 else (f_off * wo) / ((1.0 - f_off) * wd + f_off * wo)

        def lse_w(arr, wn):
            m = np.max(arr)
            return float(m + np.log(np.maximum(np.exp(arr - m) @ wn, 1e-300)))

        ddm_D = resD["ddm_obs"]; dtau_D = resD["dtau_obs_600"]
        ll_tot = 0.0
        for r in reps:
            lt_obs = np.log10(r["tau600_ms"])
            if r["tau_is_ul"]:
                lp_tD = np.log(np.maximum(special.ndtr((lt_obs - lt6_D) / sig_lt), 1e-12))
                lp_tO = np.log(np.maximum(special.ndtr((lt_obs - lt6_O) / sig_lt), 1e-12))
            else:
                lnt = np.log(sig_lt) + _LOG_SQRT_2PI
                lp_tD = -0.5 * ((lt_obs - lt6_D) / sig_lt)**2 - lnt
                lp_tO = -0.5 * ((lt_obs - lt6_O) / sig_lt)**2 - lnt
            s_dm = np.sqrt(r["ddm_dt_err"]**2 + self.sig_sys_ddm**2)
            lnd = np.log(s_dm) + _LOG_SQRT_2PI
            lp_vD = -0.5 * ((r["ddm_dt"] - ddm_D) / s_dm)**2 - lnd
            lp_vO = -0.5 * ((r["ddm_dt"] - 0.0) / s_dm)**2 - lnd
            if r["dtau600_dt"] is not None:
                s_t = np.sqrt(r["dtau600_dt_err"]**2 + self.sig_sys_dtau**2)
                lnst = np.log(s_t) + _LOG_SQRT_2PI
                lp_vD = lp_vD - 0.5 * ((r["dtau600_dt"] - dtau_D) / s_t)**2 - lnst
                lp_vO = lp_vO - 0.5 * ((r["dtau600_dt"] - 0.0) / s_t)**2 - lnst
            numD = lse_w(lp_tD + lp_vD, wDn); denD = lse_w(lp_tD, wDn)
            if fh <= 0.0:
                ll_tot += (numD - denD)
            else:
                numO = lse_w(lp_tO + lp_vO, wOn); denO = lse_w(lp_tO, wOn)
                mn = max(numD, numO); md = max(denD, denO)
                num = mn + np.log((1.0 - fh) * np.exp(numD - mn) + fh * np.exp(numO - mn))
                den = md + np.log((1.0 - fh) * np.exp(denD - md) + fh * np.exp(denO - md))
                ll_tot += float(num - den)
        return ll_tot

    def eval_components(self, resD, resO, include_morph=False, eps_ell_D=1e-9,
                        loc_stride=1, need_O=True, fast_opt=False):
        sl_rq = slice(None, None, loc_stride) if loc_stride > 1 else slice(None)

        def _get_loc(res):
            if res["loc_stride"] == loc_stride:
                return res["W_craft"], res["W_dsa"], res["dm_host_loc"], res["log10_tau_host"], res["log10_rm"]
            assert res["loc_stride"] == 1
            return (res["W_craft"][sl_rq], res["W_dsa"][sl_rq], res["dm_host"][sl_rq],
                    res["log10_tau_host"][sl_rq], res["log10_rm"][sl_rq])

        if fast_opt and (not include_morph):
            inv030 = np.float32(1.0 / 0.30); inv035 = np.float32(1.0 / 0.35); mhalf = np.float32(-0.5)
            def eval_one_f32(res, rq32):
                wc, wd, dm_a, lt_a, lrm_a = _get_loc(res)
                w_c = (wc / np.sum(wc)).astype(np.float32)
                w_d = (wd / np.sum(wd)).astype(np.float32)
                dm_k = dm_a.astype(np.float32); lt_k = lt_a.astype(np.float32); lrm_k = lrm_a.astype(np.float32)
                lp = rq32[:, sl_rq].copy()
                diff = (self._c_dm32 - dm_k[None, :]) * self._c_isdm32
                diff *= diff; diff *= mhalf; diff -= self._c_lndm32
                lp[self._c_idx_dm] += diff
                dt = (self._c_lt32 - lt_k[None, :]) * inv030
                dt *= dt; dt *= mhalf; dt -= self._c_lnlt32
                lp[self._c_idx_j] += dt
                surv = _lut_ndtr32((self._c_ltm32 - lt_k[None, :]) * inv030)
                denom = np.maximum(surv @ w_c, np.float32(1e-30))
                lp[self._c_idx_j] -= np.log(denom)[:, None]
                m = np.max(lp, axis=1); lp -= m[:, None]; np.exp(lp, out=lp)
                c_ll = m.astype(np.float64) + np.log(np.maximum((lp @ w_c).astype(np.float64), 1e-300))

                lp2 = (self._d_dm32 - dm_k[None, :]) * self._d_isdm32
                lp2 *= lp2; lp2 *= mhalf; lp2 -= self._d_lndm32
                dt2 = (self._d_lt_det32 - lt_k[None, :]) * inv030
                dt2 *= dt2; dt2 *= mhalf; dt2 -= self._c_lnlt32
                lp2[self._d_idx_det] += dt2
                lp2[self._d_idx_ul] += _lut_log_ndtr32((self._d_lt_ul32 - lt_k[None, :]) * inv030)
                drm = (self._d_lrm32 - lrm_k[None, :]) * inv035
                drm *= drm; drm *= mhalf; drm -= self._d_lnrm32
                lp2[self._d_idx_rm] += drm
                m2 = np.max(lp2, axis=1); lp2 -= m2[:, None]; np.exp(lp2, out=lp2)
                d_ll = m2.astype(np.float64) + np.log(np.maximum((lp2 @ w_d).astype(np.float64), 1e-300))

                lp3 = (self._a_dm32 - dm_k[None, :]) * self._a_isdm32
                lp3 *= lp3; lp3 *= mhalf; lp3 -= self._a_lndm32
                m3 = np.max(lp3, axis=1); lp3 -= m3[:, None]; np.exp(lp3, out=lp3)
                a_ll = m3.astype(np.float64) + np.log(np.maximum((lp3 @ w_d).astype(np.float64), 1e-300))
                return c_ll, d_ll, a_ll, float(np.mean(wc)), float(np.mean(wd))

            cD, dfD, aD, wb_aD, wb_dD = eval_one_f32(resD, self._rice_q_D32)
            P_D = self._bin_chime_2d(resD["dm_ex_obs"], resD["tau_obs_600"], weights=resD["W_chime"])
            P_D = P_D + 1e-6 * np.sum(P_D); P_D /= np.sum(P_D)
            if need_O:
                cO, dfO, aO, wb_aO, wb_dO = eval_one_f32(resO, self._rice_q_O32)
                P_O = self._bin_chime_2d(resO["dm_ex_obs"], resO["tau_obs_600"], weights=resO["W_chime"])
                P_O = P_O + 1e-6 * np.sum(P_O); P_O /= np.sum(P_O)
                wb_cO = float(np.mean(resO["W_chime"]))
            else:
                cO, dfO, aO, P_O = cD, dfD, aD, P_D
                wb_cO = wb_aO = wb_dO = 1.0
            return {
                "craft_D": cD, "craft_O": cO, "dsa_full_D": dfD, "dsa_full_O": dfO, "ath_D": aD, "ath_O": aO,
                "P_chime_D": P_D, "P_chime_O": P_O,
                "Wbar_chime_D": float(np.mean(resD["W_chime"])), "Wbar_chime_O": wb_cO,
                "Wbar_craft_D": wb_aD, "Wbar_craft_O": wb_aO,
                "Wbar_dsa_D": wb_dD, "Wbar_dsa_O": wb_dO,
            }

        # Exact float64 path (used for ALL final evaluations, profiles, PPCs, and CHECK 4b/5)
        def eval_one_f64(res, rq_mat, is_disk):
            wc, wd, dm_k, lt_k, lrm_k = _get_loc(res)
            w_c = wc / np.sum(wc); w_d = wd / np.sum(wd)
            lp = rq_mat[:, sl_rq].copy()
            if include_morph:
                p_ell = max(eps_ell_D, 1e-9) if is_disk else self.pools.f_ell_in_off
                morph_add = np.where(self.c_has_g, np.where(self.c_ell, np.log(p_ell), np.log(1.0 - p_ell)), 0.0)
                lp += morph_add[:, None]
            idx_dm = self._c_idx_dm
            if len(idx_dm):
                diff = (self.c_dm[idx_dm, None] - dm_k[None, :]) * self._c_inv_sdm
                diff *= diff; diff *= -0.5; diff -= self._c_log_norm_dm
                lp[idx_dm] += diff
            idx_j = self._c_idx_j
            if len(idx_j):
                dt = (self.c_ltau[idx_j, None] - lt_k[None, :]) * (1.0 / 0.30)
                dt *= dt; dt *= -0.5; dt -= self._c_log_norm_lt
                lp[idx_j] += dt
                surv = special.ndtr((self.c_ltmax[idx_j, None] - lt_k[None, :]) * (1.0 / 0.30))
                denom = np.maximum(surv @ w_c, 1e-30)
                lp[idx_j] -= np.log(denom)[:, None]
            m = np.max(lp, axis=1); lp -= m[:, None]; np.exp(lp, out=lp)
            c_ll = m + np.log(np.maximum(lp @ w_c, 1e-300))

            lp2 = (self.d_dm[:, None] - dm_k[None, :]) * self._d_inv_sdm
            lp2 *= lp2; lp2 *= -0.5; lp2 -= self._d_log_norm_dm
            if len(self._d_idx_det):
                dt2 = (self.d_ltau[self._d_idx_det, None] - lt_k[None, :]) * (1.0 / 0.30)
                dt2 *= dt2; dt2 *= -0.5; dt2 -= self._c_log_norm_lt
                lp2[self._d_idx_det] += dt2
            if len(self._d_idx_ul):
                cdf = np.maximum(special.ndtr((self.d_ltau[self._d_idx_ul, None] - lt_k[None, :]) * (1.0 / 0.30)), 1e-12)
                lp2[self._d_idx_ul] += np.log(cdf)
            if len(self._d_idx_rm):
                drm = (self.d_lrm[self._d_idx_rm, None] - lrm_k[None, :]) * (1.0 / 0.35)
                drm *= drm; drm *= -0.5; drm -= self._d_log_norm_rm
                lp2[self._d_idx_rm] += drm
            m2 = np.max(lp2, axis=1); lp2 -= m2[:, None]; np.exp(lp2, out=lp2)
            d_ll = m2 + np.log(np.maximum(lp2 @ w_d, 1e-300))

            lp3 = (self.a_dm[:, None] - dm_k[None, :]) * self._a_inv_sdm
            lp3 *= lp3; lp3 *= -0.5; lp3 -= self._a_log_norm_dm
            m3 = np.max(lp3, axis=1); lp3 -= m3[:, None]; np.exp(lp3, out=lp3)
            a_ll = m3 + np.log(np.maximum(lp3 @ w_d, 1e-300))
            return c_ll, d_ll, a_ll, float(np.mean(wc)), float(np.mean(wd))

        cD, dfD, aD, wb_aD, wb_dD = eval_one_f64(resD, self._rice_q_D, True)
        P_D = self._bin_chime_2d(resD["dm_ex_obs"], resD["tau_obs_600"], weights=resD["W_chime"])
        P_D = P_D + 1e-6 * np.sum(P_D); P_D /= np.sum(P_D)
        if need_O:
            cO, dfO, aO, wb_aO, wb_dO = eval_one_f64(resO, self._rice_q_O, False)
            P_O = self._bin_chime_2d(resO["dm_ex_obs"], resO["tau_obs_600"], weights=resO["W_chime"])
            P_O = P_O + 1e-6 * np.sum(P_O); P_O /= np.sum(P_O)
            wb_cO = float(np.mean(resO["W_chime"]))
        else:
            cO, dfO, aO, P_O = cD, dfD, aD, P_D
            wb_cO = wb_aO = wb_dO = 1.0
        return {
            "craft_D": cD, "craft_O": cO, "dsa_full_D": dfD, "dsa_full_O": dfO, "ath_D": aD, "ath_O": aO,
            "P_chime_D": P_D, "P_chime_O": P_O,
            "Wbar_chime_D": float(np.mean(resD["W_chime"])), "Wbar_chime_O": wb_cO,
            "Wbar_craft_D": wb_aD, "Wbar_craft_O": wb_aO,
            "Wbar_dsa_D": wb_dD, "Wbar_dsa_O": wb_dO,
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

def log_prior_vec(ism, lft, sft, lfh, lEs, gam, bz):
    return float(
        -0.5*(np.log10(ism)/0.30)**2 - 0.5*(lft/0.80)**2 - 0.5*((sft-1.2)/0.60)**2
        - 0.5*((lfh-0.30)/0.80)**2 - 0.5*((lEs-41.4)/0.60)**2
        - 0.5*((gam+0.60)/0.40)**2 - 0.5*((bz-0.75)/0.75)**2
    )

def eval_anchor_full(inf, f_off, xf, zero_hii=False, fix_evol=None,
                     include_rep=False, f_snr=0.0, t_snr_yr=30.0, alpha_exp=2.0):
    ism = 10.0**np.clip(xf[0], -0.45, 0.45)
    lft = np.clip(xf[1], -1.2, 1.5)
    sft = np.clip(xf[2], 0.4, 2.5)
    fhii = 0.0 if zero_hii else np.clip(xf[3], 0.05, 1.0)
    hii = 0.0 if zero_hii else np.clip(xf[4], 0.0, 260.0)
    lfh = np.clip(xf[5], -1.2, 1.8)
    lEs = np.clip(xf[6], 40.4, 42.2)
    gam = np.clip(xf[7], -0.95, -0.15)
    bz = fix_evol if fix_evol is not None else np.clip(xf[8], 0.0, 1.8)
    gftz = 0.0 if fix_evol == 0.0 else 1.5 * bz

    sp = make_schechter_survival(gam)
    resD = inf.eval_pool(inf.pools.D, ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz,
                         f_snr=f_snr, t_snr_yr=t_snr_yr, alpha_exp=alpha_exp,
                         fast_opt=False, loc_stride=1, surv_pair=sp, need_rep=True)
    resO = inf.eval_pool(inf.pools.O, ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz,
                         fast_opt=False, loc_stride=1, surv_pair=sp, need_rep=True)
    comp = inf.eval_components(resD, resO, include_morph=False, loc_stride=1, need_O=True, fast_opt=False)
    parts = inf.mix_ll(comp, f_off)
    rep_ll = inf.eval_repeater_ll(resD, resO, f_off)
    lp = log_prior_vec(ism, lft, sft, lfh, lEs, gam, bz)
    fh = parts["f_det_chime"]
    Pm = (1.0 - fh) * comp["P_chime_D"] + fh * comp["P_chime_O"]
    exp_c = inf.chime_N * Pm; obs_c = inf.chime_counts; m_pos = obs_c > 0
    g2 = float(2.0 * np.sum(obs_c[m_pos] * np.log(obs_c[m_pos] / np.maximum(exp_c[m_pos], 1e-12))))
    tot_post = float(parts["total"] + lp + (rep_ll if include_rep else 0.0))
    return {
        "x": np.array(xf, dtype=float),
        "params": dict(f_off=f_off, ism_scale=ism, ft_thin=10**lft, sig_ln_ft=sft,
                       f_hii=fhii, dm_hii=hii, ft_hii=10**lfh, log_E_star=lEs,
                       gamma_E=gam, beta_z=bz),
        "logL": parts, "rep_ll": float(rep_ll), "logPrior": lp, "logPost": tot_post,
        "G2_chime": g2, "B_chime": float(comp["Wbar_chime_O"] / comp["Wbar_chime_D"]),
        "B_craft": float(comp["Wbar_craft_O"] / comp["Wbar_craft_D"]),
        "B_dsa": float(comp["Wbar_dsa_O"] / comp["Wbar_dsa_D"]),
        "comp": comp, "resD": resD, "resO": resO,
    }

def fit_anchor(inf, f_off, x_init, zero_hii=False, fix_evol=None, maxfev=360, loc_stride=8,
               include_rep=False, f_snr=0.0, t_snr_yr=30.0, alpha_exp=2.0, step_scale=1.0, fatol=3e-2):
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

    def obj(x):
        ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz = unpack(x)
        sp = make_schechter_survival(gam)
        resD = inf.eval_pool(inf.pools.D, ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz,
                             f_snr=f_snr, t_snr_yr=t_snr_yr, alpha_exp=alpha_exp,
                             fast_opt=True, loc_stride=loc_stride, surv_pair=sp, need_rep=include_rep)
        resO = (inf.eval_pool(inf.pools.O, ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz,
                              fast_opt=True, loc_stride=loc_stride, surv_pair=sp, need_rep=include_rep)
                if f_off > 0 else resD)
        comp = inf.eval_components(resD, resO, include_morph=False, loc_stride=loc_stride,
                                   need_O=(f_off > 0), fast_opt=True)
        ll = inf.mix_ll(comp, f_off)["total"]
        if include_rep:
            ll += inf.eval_repeater_ll(resD, resO, f_off)
        lp = log_prior_vec(ism, lft, sft, lfh, lEs, gam, bz)
        pen = sum(1e4 * (lo - xi)**2 if xi < lo else (1e4 * (xi - hi)**2 if xi > hi else 0.0)
                  for xi, (lo, hi) in zip(x, bounds))
        return -(ll + lp) + pen

    x0 = np.array(x_init, dtype=float)
    for i, (lo, hi) in enumerate(bounds):
        x0[i] = np.clip(x0[i], lo, hi)
    active = [i for i, (lo, hi) in enumerate(bounds) if hi > lo]
    steps = (np.array([0.08, 0.18, 0.18, 0.10, 18.0, 0.18, 0.15, 0.08, 0.18]) * step_scale)[active]
    simplex = np.zeros((len(active) + 1, len(active)))
    simplex[0] = x0[active]
    for k in range(len(active)):
        simplex[k + 1] = x0[active].copy(); simplex[k + 1, k] += steps[k]

    def obj_act(xa):
        xf = x0.copy(); xf[active] = xa
        return obj(xf)

    res = optimize.minimize(obj_act, x0[active], method="Nelder-Mead",
                            options={"initial_simplex": simplex, "maxfev": maxfev, "xatol": 3e-3, "fatol": fatol})
    xf = x0.copy(); xf[active] = res.x
    return eval_anchor_full(inf, f_off, xf, zero_hii=zero_hii, fix_evol=fix_evol,
                            include_rep=include_rep, f_snr=f_snr, t_snr_yr=t_snr_yr, alpha_exp=alpha_exp)

def summarize_profile(f_arr, lp_arr, fc_arr, fd_arr, fh_arr, prior_fmax=0.50):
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
    keys = ["q025", "q16", "q50", "q84", "q95", "q975"]
    return {
        "f_map": float(f_fine[np.argmax(lp_fine)]), "ln_B10": ln_B10,
        "intr": dict(zip(keys, [float(x) for x in q_f])),
        "chime": dict(zip(keys, [float(x) for x in np.interp(q_f, f_arr, fh_arr)])),
        "craft": dict(zip(keys, [float(x) for x in np.interp(q_f, f_arr, fc_arr)])),
        "dsa": dict(zip(keys, [float(x) for x in np.interp(q_f, f_arr, fd_arr)])),
    }

def profile_from_anchors(inf, anchors, f_grid, include_morph=False, eps_ell_D=1e-9, prior_fmax=0.50):
    comps = []
    for a in anchors:
        c = a["comp"] if not include_morph else inf.eval_components(
            a["resD"], a["resO"], include_morph=True, eps_ell_D=eps_ell_D, loc_stride=1, need_O=True, fast_opt=False
        )
        comps.append((c, a))
    rows = []
    for fo in f_grid:
        bc, ba = max(comps, key=lambda ca: inf.mix_ll(ca[0], fo)["total"] + ca[1]["logPrior"])
        parts = inf.mix_ll(bc, fo)
        fh = parts["f_det_chime"]
        Pm = (1.0 - fh) * bc["P_chime_D"] + fh * bc["P_chime_O"]
        exp_c = inf.chime_N * Pm; obs_c = inf.chime_counts; m_pos = obs_c > 0
        g2 = float(2.0 * np.sum(obs_c[m_pos] * np.log(obs_c[m_pos] / np.maximum(exp_c[m_pos], 1e-12))))
        rows.append({
            "f_off": float(fo), "logPost": float(parts["total"] + ba["logPrior"]),
            "logL": parts, "G2": g2, "B_chime": ba["B_chime"], "B_craft": ba["B_craft"], "B_dsa": ba["B_dsa"],
        })
    f_arr = np.array([r["f_off"] for r in rows])
    lp_arr = np.array([r["logPost"] for r in rows])
    fc_arr = np.array([r["logL"]["f_det_craft"] for r in rows])
    fd_arr = np.array([r["logL"]["f_det_dsa"] for r in rows])
    fh_arr = np.array([r["logL"]["f_det_chime"] for r in rows])
    res = summarize_profile(f_arr, lp_arr, fc_arr, fd_arr, fh_arr, prior_fmax=prior_fmax)
    res["rows"] = rows
    return res

# =====================================================================
# 5. Persistent Worker Process Cache & Parallel Worker Functions
# =====================================================================
_F_GRID_MAIN = [0.000, 0.003, 0.007, 0.012, 0.020, 0.030, 0.045, 0.065, 0.095, 0.140, 0.200]
_X_GLOBAL = [0.09, -0.92, 1.55, 0.80, 28.0, 1.70, 41.72, -0.90, 1.35]

_W_MASTER = None
_W_SEL = None
_W_MODEL_CACHE = OrderedDict()

def _get_worker_globals():
    global _W_MASTER, _W_SEL
    if _W_MASTER is None:
        with open(DATA_PATH) as f:
            _W_MASTER = json.load(f)
        _W_SEL = Chime4DSelection(SEL_PATH)
    return _W_MASTER, _W_SEL

def _get_cached_model(seed, N_pool, pkw_items=(), ikw_items=(), skip_craft_rice=False):
    key = (seed, N_pool, pkw_items, ikw_items, skip_craft_rice)
    if key in _W_MODEL_CACHE:
        _W_MODEL_CACHE.move_to_end(key)
        return _W_MODEL_CACHE[key]
    master, chime_sel = _get_worker_globals()
    pools = SightlinePools(N_pool=N_pool, seed=seed, chime_sel=chime_sel, **dict(pkw_items))
    inf = FourPillarModel(pools, chime_sel, master, skip_craft_rice=skip_craft_rice, **dict(ikw_items))
    _W_MODEL_CACHE[key] = inf
    if len(_W_MODEL_CACHE) > 6:
        _W_MODEL_CACHE.popitem(last=False)
    return inf

def _worker_fit_one_anchor(args):
    seed, N_pool, f_off, x_init, maxfev, loc_stride, step_scale, fatol = args
    inf = _get_cached_model(seed, N_pool)
    a = fit_anchor(inf, f_off, x_init, maxfev=maxfev, loc_stride=loc_stride, step_scale=step_scale, fatol=fatol)
    return {
        "seed": seed, "f_off": f_off, "x": a["x"], "logPost": a["logPost"],
        "G2_chime": a["G2_chime"], "params": a["params"],
        "B_chime": a["B_chime"], "B_craft": a["B_craft"], "B_dsa": a["B_dsa"],
    }

def _worker_eval_seed_profiles(args):
    seed, N_pool, anchor_xs, do_diag_4b_5 = args
    master, chime_sel = _get_worker_globals()
    inf = _get_cached_model(seed, N_pool)
    anchors = [eval_anchor_full(inf, fo, x) for fo, x in anchor_xs]
    p_I = profile_from_anchors(inf, anchors, _F_GRID_MAIN, include_morph=False)
    p_IIs = profile_from_anchors(inf, anchors, _F_GRID_MAIN, include_morph=True, eps_ell_D=0.0)
    p_IIt = profile_from_anchors(inf, anchors, _F_GRID_MAIN, include_morph=True, eps_ell_D=0.002)
    inf37 = FourPillarModel(inf.pools, chime_sel, master, include_extra3_gordon=True)
    p_IIb = profile_from_anchors(inf37, anchors, _F_GRID_MAIN, include_morph=True, eps_ell_D=0.0)
    def slim(a):
        return {k: a[k] for k in ("x", "params", "logL", "rep_ll", "logPrior", "logPost",
                                  "G2_chime", "B_chime", "B_craft", "B_dsa")}
    out = {
        "seed": seed, "anchors": [slim(a) for a in anchors],
        "p_I": p_I, "p_IIs": p_IIs, "p_IIt": p_IIt, "p_IIb": p_IIb,
    }
    if do_diag_4b_5:
        a0 = anchors[0]; a15 = anchors[1]
        a0_x = a0["x"]; p0 = a0["params"]
        resD_0, resO_0, comp0 = a0["resD"], a0["resO"], a0["comp"]
        reps_all = master["curtin2025_repeaters"]
        reps_clean = [r for r in reps_all if r["clean_sample"]]
        ll_rep_qs5 = inf.eval_repeater_ll(resD_0, resO_0, 0.0, rep_list=reps_clean)
        ll_rep_qs6 = inf.eval_repeater_ll(resD_0, resO_0, 0.0, rep_list=reps_all)
        ll_rep_f06 = inf.eval_repeater_ll(resD_0, resO_0, 0.06, rep_list=reps_clean)
        snr_sweep = []
        for t_yr in [10, 20, 30, 50, 100, 200, 500]:
            rD_s2 = inf.eval_pool(inf.pools.D, 10**a0_x[0], a0_x[1], a0_x[2], a0_x[3], a0_x[4], a0_x[5], a0_x[6], a0_x[7], a0_x[8], 1.5*a0_x[8],
                                  f_snr=1.0, t_snr_yr=float(t_yr), alpha_exp=2.0, need_craft=False, need_dsa=False, need_rm=False, need_rep=True)
            rD_s15 = inf.eval_pool(inf.pools.D, 10**a0_x[0], a0_x[1], a0_x[2], a0_x[3], a0_x[4], a0_x[5], a0_x[6], a0_x[7], a0_x[8], 1.5*a0_x[8],
                                   f_snr=1.0, t_snr_yr=float(t_yr), alpha_exp=1.5, need_craft=False, need_dsa=False, need_rm=False, need_rep=True)
            d5_2 = inf.eval_repeater_ll(rD_s2, resO_0, 0.0, rep_list=reps_clean) - ll_rep_qs5
            d5_15 = inf.eval_repeater_ll(rD_s15, resO_0, 0.0, rep_list=reps_clean) - ll_rep_qs5
            d6_2 = inf.eval_repeater_ll(rD_s2, resO_0, 0.0, rep_list=reps_all) - ll_rep_qs6
            snr_sweep.append((t_yr, d5_2, d5_15, d6_2))
        ft_150 = p0["ft_hii"] * (p0["dm_hii"] / 150.0)**2
        lfh_150 = np.log10(max(ft_150, 1e-3))
        snr_150 = []
        for t_yr in [30, 50, 100, 300]:
            rD_p = inf.eval_pool(inf.pools.D, 10**a0_x[0], a0_x[1], a0_x[2], a0_x[3], 150.0, lfh_150, a0_x[6], a0_x[7], a0_x[8], 1.5*a0_x[8],
                                 f_snr=1.0, t_snr_yr=float(t_yr), alpha_exp=2.0, need_craft=False, need_dsa=False, need_rm=False, need_rep=True)
            d5_p = inf.eval_repeater_ll(rD_p, resO_0, 0.0, rep_list=reps_clean) - ll_rep_qs5
            d6_p = inf.eval_repeater_ll(rD_p, resO_0, 0.0, rep_list=reps_all) - ll_rep_qs6
            snr_150.append((t_yr, d5_p, d6_p))
        # CHECK 5 fixed-nuisance diagnostic & PPCs
        pulls = []
        for pname, pset in [("CRAFT_only (no morph)", ("craft",)), ("DSA110_only (DM+tau+RM)", ("dsa_full",)),
                            ("CHIME_Cat2_only", ("chime",)), ("Localized_only", ("craft", "dsa_full", "athuk"))]:
            vals = [inf.mix_ll(comp0, fo, pillars=pset)["total"] for fo in _F_GRID_MAIN]
            pulls.append((pname, vals[5] - vals[0], vals[8] - vals[0], vals[-1] - vals[0]))
        g34 = [r for r in master["craft"] if r["in_gordon"]]
        off34 = np.array([r["off_re"] for r in g34])
        sig34 = np.array([r["sig_eff_re"] for r in g34])
        rng_ppc = np.random.default_rng(777)
        rD, rO = a15["resD"], a15["resO"]
        fo_map = 0.020
        ppcs = []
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
            sl_val = float(np.sum(wm * (q[mok] - qb) * (dmh[mok] - db)) / np.sum(wm * (q[mok] - qb)**2))
            info = dict(
                sname=sname, z_med=float(w_quantile(z, w, 0.5)), dmh_med=float(w_quantile(dmh, w, 0.5)),
                tauh_med=float(w_quantile(tauh, w, 0.5)), rm_med=float(w_quantile(rm, w, 0.5)),
                b_lt6=float(np.sum(wn * (bp < 6))), q_lt35=float(np.sum(wn * (q < 0.35))),
                slope=sl_val, rp_med=float(w_quantile(rp, w, 0.5)),
            )
            if sname == "CRAFT":
                r_rice = np.concatenate([
                    np.hypot(rp[rng_ppc.choice(len(w), 400, p=wn)] + rng_ppc.normal(0, sg, 400), rng_ppc.normal(0, sg, 400))
                    for sg in sig34
                ])
                info["rp_rice_med"] = float(np.median(r_rice))
                info["ks_p"] = float(stats.ks_2samp(off34, r_rice).pvalue)
            elif sname == "CHIME":
                m05 = t600 >= 0.50
                info["f05"] = float(np.sum(wn * m05))
                info["dmx"] = [float(v) for v in w_quantile(dmex, w, [0.10, 0.50, 0.90])]
                info["t05_med"] = float(w_quantile(t600[m05], w[m05], 0.5))
            ppcs.append(info)
        out["diag_4b"] = dict(
            ll_rep_qs5=ll_rep_qs5, ll_rep_qs6=ll_rep_qs6, ll_rep_f06=ll_rep_f06,
            snr_sweep=snr_sweep, ft_150=ft_150, snr_150=snr_150,
        )
        out["diag_5"] = dict(pulls=pulls, ppcs=ppcs)
    return out

def _worker_fit_regime_bc(args):
    mode, seed, N_pool, x_init = args
    inf = _get_cached_model(seed, N_pool)
    if mode == "B":
        r = fit_anchor(inf, 0.000, x_init, zero_hii=True, maxfev=320, loc_stride=8, fatol=4e-2)
    else:
        r = fit_anchor(inf, 0.000, x_init, maxfev=220, loc_stride=8,
                       include_rep=True, f_snr=1.0, t_snr_yr=20.0, alpha_exp=2.0, step_scale=0.6, fatol=3e-2)
    return {"mode": mode, "logPost": r["logPost"], "G2_chime": r["G2_chime"], "params": r["params"]}

def _eval_ablation_chime(inf, x, f_off, dm_min, dm_max, fix_evol,
                         include_dsa_rm=False, max_q90_rm=None, fast_opt=False):
    ism = 10.0**np.clip(x[0], -0.45, 0.45)
    lft = np.clip(x[1], -1.2, 1.5)
    sft = np.clip(x[2], 0.4, 2.5)
    fhii = 0.0 if dm_max == 0.0 else np.clip(x[3], 0.05, 1.0)
    hii = np.clip(x[4], dm_min, dm_max)
    lfh = np.clip(x[5], -1.2, 1.8)
    lEs = np.clip(x[6], 40.4, 42.2)
    gam = np.clip(x[7], -0.95, -0.15)
    bz = fix_evol if fix_evol is not None else np.clip(x[8], 0.0, 1.8)
    gftz = 0.0 if fix_evol == 0.0 else 1.5 * bz

    need_d_aux = include_dsa_rm or (max_q90_rm is not None)
    sp = make_schechter_survival(gam) if need_d_aux else None
    resD = inf.eval_pool(inf.pools.D, ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz,
                         fast_opt=fast_opt, loc_stride=1, surv_pair=sp,
                         need_craft=False, need_dsa=need_d_aux, need_rm=need_d_aux, need_rep=False)
    P_D = inf._bin_chime_2d(resD["dm_ex_obs"], resD["tau_obs_600"], weights=resD["W_chime"])
    P_D = P_D + 1e-6 * np.sum(P_D); P_D /= np.sum(P_D)
    if f_off > 0:
        resO = inf.eval_pool(inf.pools.O, ism, lft, sft, fhii, hii, lfh, lEs, gam, bz, gftz,
                             fast_opt=fast_opt, loc_stride=1, surv_pair=sp,
                             need_craft=False, need_dsa=include_dsa_rm, need_rm=include_dsa_rm, need_rep=False)
        P_O = inf._bin_chime_2d(resO["dm_ex_obs"], resO["tau_obs_600"], weights=resO["W_chime"])
        P_O = P_O + 1e-6 * np.sum(P_O); P_O /= np.sum(P_O)
        wd = float(np.mean(resD["W_chime"])); wo = float(np.mean(resO["W_chime"]))
        fh = (f_off * wo) / ((1.0 - f_off) * wd + f_off * wo)
        Pm = (1.0 - fh) * P_D + fh * P_O
    else:
        fh = 0.0; Pm = P_D; resO = resD
    ll = float(np.sum(inf.chime_counts * np.log(np.maximum(Pm, 1e-12))))
    if include_dsa_rm:
        idx_rm = inf._d_idx_rm
        wD = resD["W_dsa"]; wDn = wD / np.sum(wD)
        drmD = (inf.d_lrm[idx_rm, None] - resD["log10_rm"][None, :]) * (1.0 / 0.35)
        lpD = -0.5 * (drmD * drmD) - inf._d_log_norm_rm
        mD = np.max(lpD, axis=1)
        lD = mD + np.log(np.maximum(np.exp(lpD - mD[:, None]) @ wDn, 1e-300))
        if f_off > 0:
            wO = resO["W_dsa"]; wOn = wO / np.sum(wO)
            drmO = (inf.d_lrm[idx_rm, None] - resO["log10_rm"][None, :]) * (1.0 / 0.35)
            lpO = -0.5 * (drmO * drmO) - inf._d_log_norm_rm
            mO = np.max(lpO, axis=1)
            lO = mO + np.log(np.maximum(np.exp(lpO - mO[:, None]) @ wOn, 1e-300))
            fd = (f_off * float(np.mean(wO))) / ((1.0 - f_off) * float(np.mean(wD)) + f_off * float(np.mean(wO)))
            mm = np.maximum(lD, lO)
            ll += float(np.sum(mm + np.log((1.0 - fd) * np.exp(lD - mm) + fd * np.exp(lO - mm))))
        else:
            ll += float(np.sum(lD))
    rm_pen = 0.0
    if max_q90_rm is not None:
        # Exact zero-sort check: q90(|RM|) > max_q90_rm iff tail weight above max_q90_rm exceeds 10%
        abs_rm = resD["abs_rm"]; w_dsa = resD["W_dsa"]
        tail_frac = float(np.sum(w_dsa[abs_rm > max_q90_rm])) / float(np.sum(w_dsa))
        if tail_frac > 0.10:
            q90_rm = float(w_quantile(abs_rm, w_dsa, 0.90))
            if q90_rm > max_q90_rm:
                rm_pen = -50.0 * ((q90_rm - max_q90_rm) / 200.0)**2
    lp = log_prior_vec(ism, lft, sft, lfh, lEs, gam, bz)
    if fast_opt:
        return ll + rm_pen, lp, 0.0, fh, None
    exp_c = inf.chime_N * Pm; obs_c = inf.chime_counts; m = obs_c > 0
    g2 = float(2.0 * np.sum(obs_c[m] * np.log(obs_c[m] / np.maximum(exp_c[m], 1e-12))))
    return ll + rm_pen, lp, g2, fh, (ism, lft, sft, fhii, hii, lfh, lEs, gam, bz)

def _worker_ablation_pt(args):
    step_name, pkw, dm_min, dm_max, fix_evol, inc_rm, max_q90_rm, f_off, x_inits, N_pool, maxfev, step_scale, fatol = args
    pkw_items = tuple(sorted(pkw.items()))
    inf = _get_cached_model(20260710, N_pool, pkw_items=pkw_items, skip_craft_rice=True)
    bounds = [
        (-0.45, 0.45), (-1.2, 1.5), (0.4, 2.5),
        (0.0, 0.0) if dm_max == 0.0 else (0.05, 1.0),
        (dm_min, dm_max),
        (-1.2, 1.8), (40.4, 42.2), (-0.95, -0.15),
        (0.0, 0.0) if fix_evol == 0.0 else (0.0, 1.8),
    ]
    active = [i for i, (lo, hi) in enumerate(bounds) if hi > lo]
    base_steps = (np.array([0.08, 0.18, 0.18, 0.10, max(3.0, min(18.0, 0.2*(dm_max - dm_min))), 0.18, 0.15, 0.08, 0.18]) * step_scale)[active]
    best = None
    for xi in x_inits:
        x0 = np.array(xi, dtype=float)
        for i, (lo, hi) in enumerate(bounds):
            x0[i] = np.clip(x0[i], lo, hi)
        def obj_act(xa):
            xf = x0.copy(); xf[active] = xa
            ll, lp, _, _, _ = _eval_ablation_chime(inf, xf, f_off, dm_min, dm_max, fix_evol,
                                                   include_dsa_rm=inc_rm, max_q90_rm=max_q90_rm, fast_opt=True)
            pen = sum(1e4*(lo - v)**2 if v < lo else (1e4*(v - hi)**2 if v > hi else 0.0)
                      for v, (lo, hi) in zip(xf, bounds))
            return -(ll + lp) + pen
        simplex = np.zeros((len(active) + 1, len(active)))
        simplex[0] = x0[active]
        for k in range(len(active)):
            simplex[k + 1] = x0[active].copy(); simplex[k + 1, k] += base_steps[k]
        res = optimize.minimize(obj_act, x0[active], method="Nelder-Mead",
                                options={"initial_simplex": simplex, "maxfev": maxfev, "xatol": 3e-3, "fatol": fatol})
        xf = x0.copy(); xf[active] = res.x
        ll, lp, g2, fh, pars = _eval_ablation_chime(inf, xf, f_off, dm_min, dm_max, fix_evol,
                                                    include_dsa_rm=inc_rm, max_q90_rm=max_q90_rm, fast_opt=False)
        if best is None or (ll + lp) > best["score"]:
            best = {"step": step_name, "f_off": f_off, "f_ch": fh, "ll": ll, "lp": lp,
                    "score": ll + lp, "G2": g2, "x": xf, "pars": pars}
    return best

def _worker_sys_variant(args):
    """Run warm-started 3-anchor chain + cross-polish + exact full-stride profiles for one systematic variant."""
    name, pkw, pint, ikw, fev, a0_x, N_pool = args
    master, chime_sel = _get_worker_globals()
    p_s = SightlinePools(N_pool=N_pool, seed=20260710, p_int_z03=pint, chime_sel=chime_sel, **pkw)
    i_s = FourPillarModel(p_s, chime_sel, master, **ikw)
    a0 = fit_anchor(i_s, 0.000, a0_x, fix_evol=fev, maxfev=240, loc_stride=4, step_scale=0.9, fatol=4e-2)
    a3 = fit_anchor(i_s, 0.030, a0["x"], fix_evol=fev, maxfev=180, loc_stride=4, step_scale=0.7, fatol=4e-2)
    a6 = fit_anchor(i_s, 0.065, a3["x"], fix_evol=fev, maxfev=160, loc_stride=4, step_scale=0.7, fatol=4e-2)
    a0_p = fit_anchor(i_s, 0.000, a3["x"], fix_evol=fev, maxfev=160, loc_stride=4, step_scale=0.5, fatol=3e-2)
    if a0_p["logPost"] > a0["logPost"]:
        a0 = a0_p
    anchors = [a0, a3, a6]
    sys_fgrid = [0.000, 0.004, 0.010, 0.020, 0.035, 0.055, 0.090, 0.150]
    qI = profile_from_anchors(i_s, anchors, sys_fgrid, include_morph=False)
    qII = profile_from_anchors(i_s, anchors, sys_fgrid, include_morph=True, eps_ell_D=0.0)
    return {"name": name, "fev": fev, "G2": anchors[0]["G2_chime"], "B_ch": anchors[1]["B_chime"], "qI": qI, "qII": qII}

def main():
    t0 = time.time()
    n_workers = _detect_workers()
    with open(DATA_PATH) as f:
        master = json.load(f)
    chime_sel = Chime4DSelection(SEL_PATH)

    print("=========================================================================")
    print(f"PC-007100 (PC-7100) VERIFICATION SUITE  (workers={n_workers})")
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
    reps_all = master["curtin2025_repeaters"]
    reps_clean = [r for r in reps_all if r["clean_sample"]]
    assert len(craft) == 41 and len(g34) == 34 and len(m34) == 34 and len(j29) == 29
    assert len(dsa) == 43 and c2["N"] == 2072 and len(reps_all) == 6 and len(reps_clean) == 5

    off34 = np.array([r["off_re"] for r in g34])
    sig34 = np.array([r["sig_eff_re"] for r in g34])
    rho_os, p_os = stats.spearmanr(sig34, off34)
    hi_off = off34[sig34 < 0.25]
    hi_noell = np.array([r["off_re"] for r in g34 if r["sig_eff_re"] < 0.25 and not r["is_elliptical"]])
    gt2 = [r for r in g34 if r["off_re"] > 2.0]
    mq = np.array([r["q"] for r in m34]); mdm = np.array([r["dm_excess_rest"] for r in m34])
    rp_m, pp_m = stats.pearsonr(mq, mdm); rs_m, ps_m = stats.spearmanr(mq, mdm)

    print("\n[CHECK 1] Empirical Cross-Match & Astrometric Rice Broadening Audit")
    print(f"  Master non-overlapping counts: CRAFT={len(craft)} (Gordon={len(g34)}, Marnoch={len(m34)}, James={len(j29)}), "
          f"DSA-110={len(dsa)}, CHIME Cat2={c2['N']}, Curtin+2025 Repeaters={len(reps_all)} ({len(reps_clean)} clean)")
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
    dm_mG_ceil = q90_rm / (0.812 * 1000.0)
    dm_snr_30 = 0.5 * 30.0 * 1.0
    dm_snr_100 = 0.5 * 100.0 * 1.0
    tau_ff_400 = 3.37e-3 * (0.4**(-2.1)) * (1.0 / 10.0) * (28.0 / 100.0)**2
    print("\n[CHECK 2] Physical Near-Source Gas Ceilings (Verdi+2026 RM + Curtin+2025 Repeaters + Free-Free)")
    print(f"  DSA-110 (N=43): med DM_host={np.median(dm_dsa):.1f}, <50={np.sum(dm_dsa<50)}/43 ({np.mean(dm_dsa<50):.3f}), <100={np.sum(dm_dsa<100)}/43")
    print(f"  DSA-110 RM (N={len(rm_dsa)}): med |RM|={np.median(rm_dsa):.1f}, q90 |RM|={q90_rm:.1f} rad m^-2")
    print(f"  DSA-110 |B_par| (N={len(b_dsa)}): med={np.median(b_dsa):.2f} uG, <6 uG={np.sum(b_dsa<6)}/{len(b_dsa)} ({np.mean(b_dsa<6):.3f}), max={np.max(b_dsa):.2f} uG")
    print(f"  1 mG compact nebula ceiling (|RM|<q90): DM_mG <= {dm_mG_ceil:.2f} pc cm^-3")
    print(f"  Expanding SNR analytic bound (|dDM/dt|<=1 pc cm^-3 yr^-1): DM_SNR <= {dm_snr_30:.0f}-{dm_snr_100:.0f} pc cm^-3 (t_age=30-100 yr)")
    print(f"  Quasi-static H II cloudlet (DM=28 pc cm^-3, L=10 pc): tau_ff(400 MHz) = {tau_ff_400:.2e} << 1")
    print(f"  Curtin+2025 Table 2 clean repeaters (N={len(reps_clean)}): max |dDM/dt|={max(abs(r['ddm_dt']) for r in reps_clean):.2f} pc cm^-3 yr^-1, "
          f"max |dtau600/dt|={max(abs(r['dtau600_dt']) for r in reps_clean if r['dtau600_dt'] is not None):.2f} ms yr^-1")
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

    # Single persistent worker pool shared across CHECK 4, CHECK 6, and CHECK 7
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        # ------------------------------------------------------------------
        # CHECK 4: Converged 5-Seed Unified 4-Pillar Inference (N_pool = 40,000)
        # ------------------------------------------------------------------
        t4 = time.time()
        seeds = [20260710, 1, 2, 3, 4]
        anchor_fs = [0.000, 0.015, 0.035, 0.070]
        N_main = 40000
        print(f"\n[CHECK 4] Converged 5-Seed Unified 4-Pillar Joint Inference (5 x 2 x {N_main:,} 3D Sightlines)")

        # Wave 1 (10 jobs): Independent fits for a0 (0.000) and a35 (0.035) across all 5 seeds
        jobs_w1 = [(s, N_main, fo, _X_GLOBAL, 360, 8, 1.0, 5e-2) for s in seeds for fo in (0.000, 0.035)]
        res_w1 = list(ex.map(_worker_fit_one_anchor, jobs_w1))
        best_a = {(r["seed"], r["f_off"]): r for r in res_w1}

        # Wave 2 (20 jobs): Fit a15 (from a0), a70 (from a35), and symmetric cross-polish a0<->a35
        jobs_w2 = []
        for s in seeds:
            jobs_w2.append((s, N_main, 0.015, best_a[(s, 0.000)]["x"], 220, 8, 0.7, 4e-2))
            jobs_w2.append((s, N_main, 0.070, best_a[(s, 0.035)]["x"], 220, 8, 0.7, 4e-2))
            jobs_w2.append((s, N_main, 0.000, best_a[(s, 0.035)]["x"], 200, 8, 0.6, 3e-2))
            jobs_w2.append((s, N_main, 0.035, best_a[(s, 0.000)]["x"], 200, 8, 0.6, 3e-2))
        for r in ex.map(_worker_fit_one_anchor, jobs_w2):
            k = (r["seed"], r["f_off"])
            if k not in best_a or r["logPost"] > best_a[k]["logPost"]:
                best_a[k] = r

        # Wave 3 (10 jobs): Neighbor cross-polish a0<-a15 and a15<-a35
        jobs_w3 = []
        for s in seeds:
            jobs_w3.append((s, N_main, 0.000, best_a[(s, 0.015)]["x"], 160, 8, 0.5, 2e-2))
            jobs_w3.append((s, N_main, 0.015, best_a[(s, 0.035)]["x"], 160, 8, 0.5, 2e-2))
        for r in ex.map(_worker_fit_one_anchor, jobs_w3):
            k = (r["seed"], r["f_off"])
            if r["logPost"] > best_a[k]["logPost"]:
                best_a[k] = r

        # Wave 4 (7 parallel jobs): Exact full-stride float64 evaluation for all 5 seeds + Regime B + Regime C
        a0_x_seed0 = best_a[(20260710, 0.000)]["x"]
        fut_seeds = [
            ex.submit(_worker_eval_seed_profiles, (s, N_main, [(fo, best_a[(s, fo)]["x"]) for fo in anchor_fs], s == 20260710))
            for s in seeds
        ]
        fut_rb = ex.submit(_worker_fit_regime_bc, ("B", 20260710, N_main, [0.35, 0.5, 1.5, 0.0, 0.0, 0.0, 41.8, -0.9, 1.4]))
        fut_rc = ex.submit(_worker_fit_regime_bc, ("C", 20260710, N_main, a0_x_seed0))
        seed_res = [f.result() for f in fut_seeds]
        rb0 = fut_rb.result()
        rc20 = fut_rc.result()

        print(f"  Per-seed converged results (N_pool={N_main:,}, fully independent optimizations, {time.time()-t4:.1f}s):")
        print("    seed     | G2(0) | G2(3.5%) | M-I lnB | M-I UB95 | M-II intr [95% CI]      | M-II CHIME [95% CI]   | B_CH")
        for sr in seed_res:
            pI, pII = sr["p_I"], sr["p_IIs"]
            a0_s, a35_s = sr["anchors"][0], sr["anchors"][2]
            print(f"    {sr['seed']:8d} | {a0_s['G2_chime']:5.1f} | {a35_s['G2_chime']:8.1f} | "
                  f"{pI['ln_B10']:+7.2f} | {pI['intr']['q95']:8.4f} | "
                  f"{pII['intr']['q50']:.4f} [{pII['intr']['q025']:.4f},{pII['intr']['q975']:.4f}] | "
                  f"{pII['chime']['q50']:.3f} [{pII['chime']['q025']:.3f},{pII['chime']['q975']:.3f}] | {a35_s['B_chime']:4.2f}x")

        m1_lnBs = np.array([sr["p_I"]["ln_B10"] for sr in seed_res])
        m1_ub95 = np.array([sr["p_I"]["intr"]["q95"] for sr in seed_res])
        m1_ch95 = np.array([sr["p_I"]["chime"]["q95"] for sr in seed_res])
        m1_cr95 = np.array([sr["p_I"]["craft"]["q95"] for sr in seed_res])
        m2_meds = np.array([sr["p_IIs"]["intr"]["q50"] for sr in seed_res])
        m2_chms = np.array([sr["p_IIs"]["chime"]["q50"] for sr in seed_res])
        m2_crms = np.array([sr["p_IIs"]["craft"]["q50"] for sr in seed_res])
        m2_dsms = np.array([sr["p_IIs"]["dsa"]["q50"] for sr in seed_res])
        b_ch_arr = np.array([sr["anchors"][2]["B_chime"] for sr in seed_res])
        b_cr_arr = np.array([sr["anchors"][2]["B_craft"] for sr in seed_res])
        b_ds_arr = np.array([sr["anchors"][2]["B_dsa"] for sr in seed_res])
        g2_0_arr = np.array([sr["anchors"][0]["G2_chime"] for sr in seed_res])

        f_arr = np.array(_F_GRID_MAIN)
        def pool_profiles(mode_key):
            d_lps = np.array([[r["logPost"] - sr[mode_key]["rows"][0]["logPost"] for r in sr[mode_key]["rows"]] for sr in seed_res])
            fc_m = np.mean([[r["logL"]["f_det_craft"] for r in sr[mode_key]["rows"]] for sr in seed_res], axis=0)
            fd_m = np.mean([[r["logL"]["f_det_dsa"] for r in sr[mode_key]["rows"]] for sr in seed_res], axis=0)
            fh_m = np.mean([[r["logL"]["f_det_chime"] for r in sr[mode_key]["rows"]] for sr in seed_res], axis=0)
            g2_m = np.mean([[r["G2"] for r in sr[mode_key]["rows"]] for sr in seed_res], axis=0)
            lp_m = np.mean(d_lps, axis=0)
            lp_s = np.std(d_lps, axis=0, ddof=1)
            summ = summarize_profile(f_arr, lp_m, fc_m, fd_m, fh_m, prior_fmax=0.50)
            summ["lp_mean"] = lp_m; summ["lp_std"] = lp_s; summ["g2_mean"] = g2_m
            summ["fc_mean"] = fc_m; summ["fd_mean"] = fd_m; summ["fh_mean"] = fh_m
            return summ

        pool_I = pool_profiles("p_I")
        pool_IIs = pool_profiles("p_IIs")
        pool_IIt = pool_profiles("p_IIt")
        pool_IIb = pool_profiles("p_IIb")

        print(f"\n  5-Seed Ensemble Summary (mean +/- std across seeds {seeds}):")
        print(f"    CHIME G2(f_off=0)  = {np.mean(g2_0_arr):.1f} +/- {np.std(g2_0_arr, ddof=1):.1f} / 39 (range [{np.min(g2_0_arr):.1f}, {np.max(g2_0_arr):.1f}])")
        print(f"    Mode I  lnB10      = {np.mean(m1_lnBs):+.2f} +/- {np.std(m1_lnBs, ddof=1):.2f} (range [{np.min(m1_lnBs):+.2f}, {np.max(m1_lnBs):+.2f}]; pooled {pool_I['ln_B10']:+.2f})")
        print(f"    Mode I  95% UB     = intr <= {np.mean(m1_ub95):.4f} +/- {np.std(m1_ub95, ddof=1):.4f} (pooled {pool_I['intr']['q95']:.4f}), "
              f"CHIME <= {np.mean(m1_ch95):.3f} (pooled {pool_I['chime']['q95']:.3f}), CRAFT <= {np.mean(m1_cr95):.3f} (pooled {pool_I['craft']['q95']:.3f})")
        print(f"    Mode II strict     : B_CH={np.mean(b_ch_arr):.2f}+/-{np.std(b_ch_arr, ddof=1):.2f}x, "
              f"B_CR={np.mean(b_cr_arr):.2f}+/-{np.std(b_cr_arr, ddof=1):.2f}x, B_DS={np.mean(b_ds_arr):.2f}+/-{np.std(b_ds_arr, ddof=1):.2f}x")
        print(f"      f_off_intr       = {pool_IIs['intr']['q50']:.4f} (seed mean {np.mean(m2_meds):.4f} +/- {np.std(m2_meds, ddof=1):.4f}, range [{np.min(m2_meds):.4f}, {np.max(m2_meds):.4f}]; "
              f"pooled 68% [{pool_IIs['intr']['q16']:.4f},{pool_IIs['intr']['q84']:.4f}], 95% [{pool_IIs['intr']['q025']:.4f},{pool_IIs['intr']['q975']:.4f}])")
        print(f"      f_off_det_CHIME  = {pool_IIs['chime']['q50']:.3f} (seed mean {np.mean(m2_chms):.3f} +/- {np.std(m2_chms, ddof=1):.3f}, range [{np.min(m2_chms):.3f}, {np.max(m2_chms):.3f}]; "
              f"pooled 68% [{pool_IIs['chime']['q16']:.3f},{pool_IIs['chime']['q84']:.3f}], 95% [{pool_IIs['chime']['q025']:.3f},{pool_IIs['chime']['q975']:.3f}])")
        print(f"      f_off_det_CRAFT  = {pool_IIs['craft']['q50']:.3f} (seed mean {np.mean(m2_crms):.3f} +/- {np.std(m2_crms, ddof=1):.3f}; pooled 95% [{pool_IIs['craft']['q025']:.3f},{pool_IIs['craft']['q975']:.3f}])")
        print(f"      f_off_det_DSA    = {pool_IIs['dsa']['q50']:.3f} (seed mean {np.mean(m2_dsms):.3f} +/- {np.std(m2_dsms, ddof=1):.3f}; pooled 95% [{pool_IIs['dsa']['q025']:.3f},{pool_IIs['dsa']['q975']:.3f}])")
        print(f"    Mode II trace-SF (eps_ell_D=0.002): pooled f_off_intr={pool_IIt['intr']['q50']:.4f} (95% [{pool_IIt['intr']['q025']:.4f},{pool_IIt['intr']['q975']:.4f}]), CHIME={pool_IIt['chime']['q50']:.3f}")
        print(f"    Mode IIb (+3 CHIME repeaters):      pooled f_off_intr={pool_IIb['intr']['q50']:.4f} (95% [{pool_IIb['intr']['q025']:.4f},{pool_IIb['intr']['q975']:.4f}]), CHIME={pool_IIb['chime']['q50']:.3f}")

        print(f"\n  Pooled Mode I Profile Table (5-seed average at N_pool={N_main:,}):")
        print("    f_off | f_CR  | f_DS  | f_CH  | dPost +/- sd | G2/39")
        for i, fo in enumerate(_F_GRID_MAIN):
            print(f"    {fo:5.3f} | {pool_I['fc_mean'][i]:5.3f} | {pool_I['fd_mean'][i]:5.3f} | {pool_I['fh_mean'][i]:5.3f} | "
                  f"{pool_I['lp_mean'][i]:+6.2f} +/- {pool_I['lp_std'][i]:4.2f} | {pool_I['g2_mean'][i]:5.1f}")

        sr0 = seed_res[0]
        p0 = sr0["anchors"][0]["params"]; p35 = sr0["anchors"][2]["params"]
        a0_x = sr0["anchors"][0]["x"]
        print(f"\n  Best-fit physical parameters (seed 20260710, a0 at f_off=0.000): ism_scale={p0['ism_scale']:.2f}, ft_thin={p0['ft_thin']:.2f}, "
              f"sig_ln_ft={p0['sig_ln_ft']:.2f}, f_hii={p0['f_hii']:.2f}, dm_hii={p0['dm_hii']:.1f}, ft_hii={p0['ft_hii']:.1f}, "
              f"log_E*={p0['log_E_star']:.2f}, gamma_E={p0['gamma_E']:.2f}, beta_z={p0['beta_z']:.2f}")
        print(f"  Best-fit physical parameters (seed 20260710, a35 at f_off=0.035): ism_scale={p35['ism_scale']:.2f}, ft_thin={p35['ft_thin']:.2f}, "
              f"sig_ln_ft={p35['sig_ln_ft']:.2f}, f_hii={p35['f_hii']:.2f}, dm_hii={p35['dm_hii']:.1f}, ft_hii={p35['ft_hii']:.1f}, "
              f"log_E*={p35['log_E_star']:.2f}, gamma_E={p35['gamma_E']:.2f}, beta_z={p35['beta_z']:.2f}")

        dpost_rb = rb0["logPost"] - sr0["anchors"][0]["logPost"]
        print(f"  Regime B (strict zero near-source gas DM_HII=0): logPost={rb0['logPost']:.2f} (dPost vs Regime A = {dpost_rb:+.2f}), "
              f"G2={rb0['G2_chime']:.1f}/39, ism_scale={rb0['params']['ism_scale']:.2f}")

        # Print CHECK 4b (computed in Wave 4 on exact full-stride float64 seed 20260710)
        d4b = sr0["diag_4b"]
        ll_rep_qs5 = d4b["ll_rep_qs5"]; ll_rep_f06 = d4b["ll_rep_f06"]
        print("\n  [CHECK 4b] Quantitative Repeater Temporal-Stability Likelihood ln L_rep (Curtin+2025 Table 2, N=5 clean / N=6 all)")
        print(f"    Quasi-static H II (f_snr=0, L=10 pc, v_perp=100 km/s): lnL_rep(clean5)={ll_rep_qs5:.2f}, "
              f"dlnL_rep(f_off=0.06 vs 0)={ll_rep_f06 - ll_rep_qs5:+.4f} (flat in f_off & DM_HII)")
        print(f"    Expanding SNR age sweep at fitted Regime A DM_loc={p0['dm_hii']:.1f} pc cm^-3 (f_snr=1.0):")
        snr_pen_20 = None
        for (t_yr, d5_2, d5_15, d6_2) in d4b["snr_sweep"]:
            if t_yr == 20: snr_pen_20 = d5_2
            print(f"      t_SNR={t_yr:3d} yr: dlnL_rep(clean5, a=2.0)={d5_2:+6.2f} | (clean5, a=1.5)={d5_15:+6.2f} | (all6, a=2.0)={d6_2:+6.2f}")
        print(f"    Fixed-scattering pulsar-like SNR (DM_loc=150, ft_loc={d4b['ft_150']:.2f} keeping tau_loc constant, f_snr=1.0, a=2.0):")
        pen_150_30 = None
        for (t_yr, d5_p, d6_p) in d4b["snr_150"]:
            if t_yr == 30: pen_150_30 = d5_p
            print(f"      DM_loc=150, t_SNR={t_yr:3d} yr: dlnL_rep(clean5)={d5_p:+6.2f} | (all6)={d6_p:+6.2f}")
        dpost_rc20 = rc20["logPost"] - (sr0["anchors"][0]["logPost"] + ll_rep_qs5)
        print(f"    Regime C refit (forced young SNR t_SNR=20 yr + lnL_rep): dPost vs quasi-static H II = {dpost_rc20:+.2f}, "
              f"fitted DM_loc={rc20['params']['dm_hii']:.1f}, G2={rc20['G2_chime']:.1f}/39")

        assert np.all(m1_lnBs < 0.0) and np.std(m2_meds, ddof=1) < 0.006 and np.std(m2_chms, ddof=1) < 0.030
        assert 0.014 <= pool_IIs["intr"]["q50"] <= 0.035 and 4.0 <= np.mean(b_ch_arr) <= 6.0
        assert dpost_rb < -15.0 and pen_150_30 < -3.0 and snr_pen_20 < -1.0 and abs(ll_rep_f06 - ll_rep_qs5) < 1e-3

        # ------------------------------------------------------------------
        # CHECK 5: Single-Pillar Fixed-Nuisance Diagnostic & 4-Pillar PPCs
        # ------------------------------------------------------------------
        d5 = sr0["diag_5"]
        print("\n[CHECK 5] Single-Pillar Fixed-Nuisance Diagnostic (at converged a0) & 4-Pillar PPCs (at a15, f_off=0.020)")
        for (pname, d03, d095, d20) in d5["pulls"]:
            print(f"  {pname:25s}: dLogL(0.03 vs 0)={d03:+6.2f}, dLogL(0.095 vs 0)={d095:+6.2f}, dLogL(0.20 vs 0)={d20:+7.2f}")
        for info in d5["ppcs"]:
            extra = ""
            if info["sname"] == "CRAFT":
                extra = f", rp_rice_med={info['rp_rice_med']:.2f} (KS p={info['ks_p']:.3f})"
                assert info["ks_p"] > 0.20 and -380.0 < info["slope"] < -180.0
            elif info["sname"] == "CHIME":
                dmx = info["dmx"]
                extra = f", DMex=[{dmx[0]:.0f},{dmx[1]:.0f},{dmx[2]:.0f}], tau>=0.5={info['f05']:.3f} (med={info['t05_med']:.2f}ms)"
                assert 0.37 <= info["f05"] <= 0.48 and 460.0 <= dmx[1] <= 530.0
            print(f"  PPC {info['sname']:6s}: z_med={info['z_med']:.2f}, DMh_med={info['dmh_med']:.0f}, tauH_med={info['tauh_med']:.2f}ms, "
                  f"|RM|_med={info['rm_med']:.0f}, |B|<6uG={info['b_lt6']:.3f}, q<0.35={info['q_lt35']:.3f}, slope={info['slope']:.0f}, rp_med={info['rp_med']:.2f}{extra}")

        # ------------------------------------------------------------------
        # CHECK 6: True One-Ingredient-at-a-Time Profiled Chawla+2022 Ablation
        # ------------------------------------------------------------------
        t6 = time.time()
        N_ab = 20000
        print(f"\n[CHECK 6] True One-Ingredient-at-a-Time Profiled Chawla+2022 (2107.10858) Ablation (N_pool={N_ab:,})")
        print("  (All nuisance parameters freely refitted at EVERY f_off, cross-polished)")
        f_ab = [0.00, 0.02, 0.05, 0.10, 0.25]
        ab_steps = [
            ("Step 0a: Strong CGM + PulsarLoc(DM>=100) + bz=0",          dict(p_int_z03=0.0,   chawla_cgm=True,  ftilde_cgm=0.05), 100.0, 260.0, 0.0,  False, None),
            ("Step 0b: Strong CGM + FreeLoc + bz free (CHIME-only)",   dict(p_int_z03=0.0,   chawla_cgm=True,  ftilde_cgm=0.05),   0.0, 260.0, None, False, None),
            ("Step 1 : Weak CGM + PulsarLoc(DM>=100) + bz=0",          dict(p_int_z03=0.023, chawla_cgm=False, ftilde_cgm=1e-4), 100.0, 260.0, 0.0,  False, None),
            ("Step 2 : Weak CGM + Ceiling(DM<=50,RM<=1128) + bz=0",    dict(p_int_z03=0.023, chawla_cgm=False, ftilde_cgm=1e-4),   0.0,  50.0, 0.0,  False, q90_rm),
            ("Step 3a: Weak CGM + FreeLoc + bz free (CHIME-only)",     dict(p_int_z03=0.023, chawla_cgm=False, ftilde_cgm=1e-4),   0.0, 260.0, None, False, None),
            ("Step 3b: Weak CGM + Ceiling(DM<=50,RM<=1128) + bz free", dict(p_int_z03=0.023, chawla_cgm=False, ftilde_cgm=1e-4),   0.0,  50.0, None, False, q90_rm),
        ]
        ab_jobs1 = []
        for (sname, pkw, dmin, dmax, fev, irm, rmc) in ab_steps:
            if pkw.get("chawla_cgm") and fev == 0.0:
                xi = [-0.25, 0.1, 1.2, 0.85, np.clip(135.0, dmin, dmax), 1.40, 41.30, -0.78, 0.0]
            else:
                xi = [0.05, -0.8, 1.5, 0.80, np.clip(32.0 if dmin < 50 else 135.0, dmin, dmax), 1.55, 41.70, -0.85, 0.0 if fev == 0.0 else 1.50]
            for fo in f_ab:
                ab_jobs1.append((sname, pkw, dmin, dmax, fev, irm, rmc, fo, [xi], N_ab, 300, 1.0, 5e-2))
        ab_res1 = list(ex.map(_worker_ablation_pt, ab_jobs1))
        by_step = {s[0]: {} for s in ab_steps}
        for r in ab_res1:
            by_step[r["step"]][r["f_off"]] = r
        ab_jobs2 = []
        for (sname, pkw, dmin, dmax, fev, irm, rmc) in ab_steps:
            rows = [by_step[sname][fo] for fo in f_ab]
            bi = int(np.argmax([r["score"] for r in rows]))
            for i, fo in enumerate(f_ab):
                cand = rows[bi]["x"] if bi != i else rows[max(0, i - 1) if i > 0 else 1]["x"]
                ab_jobs2.append((sname, pkw, dmin, dmax, fev, irm, rmc, fo, [cand], N_ab, 180, 0.6, 3e-2))
        for r in ex.map(_worker_ablation_pt, ab_jobs2):
            if r["score"] > by_step[r["step"]][r["f_off"]]["score"]:
                by_step[r["step"]][r["f_off"]] = r

        ab_summary = {}
        for (sname, *_rest) in ab_steps:
            rows = [by_step[sname][fo] for fo in f_ab]
            ll0 = rows[0]["ll"]; s0 = rows[0]["score"]
            best = max(rows, key=lambda r: r["score"])
            dLL = best["ll"] - ll0; dSc = best["score"] - s0
            ab_summary[sname[:7]] = (best["f_off"], best["f_ch"], dLL, dSc, rows[0]["G2"], best["G2"])
            print(f"  {sname:55s}: best f_off={best['f_off']:.2f} (f_CH={best['f_ch']:.2f}), "
                  f"dLogL={dLL:+6.2f}, dPost={dSc:+6.2f}, G2(0)={rows[0]['G2']:5.1f} -> {best['G2']:5.1f}")
        print(f"  {'Step 4 : + Localized CRAFT/DSA-110/RM (Mode I, 5-seed)':55s}: "
              f"lnB10={pool_I['ln_B10']:+.2f}, UB95 intr<={pool_I['intr']['q95']:.3f} (CHIME<={pool_I['chime']['q95']:.2f})")
        print(f"  {'Step 5 : + Unbiased CRAFT elliptical (Mode II, 5-seed)':55s}: "
              f"intr={pool_IIs['intr']['q50']:.3f} [{pool_IIs['intr']['q025']:.3f},{pool_IIs['intr']['q975']:.3f}], "
              f"CHIME={pool_IIs['chime']['q50']:.2f} [{pool_IIs['chime']['q025']:.2f},{pool_IIs['chime']['q975']:.2f}]  ({time.time()-t6:.1f}s)")

        assert ab_summary["Step 0a"][2] > 10.0 and ab_summary["Step 0b"][2] > 15.0
        assert ab_summary["Step 1 "][2] < 10.0 and ab_summary["Step 2 "][2] > 3.0
        assert ab_summary["Step 3b"][2] < 12.0 and ab_summary["Step 3b"][4] < 55.0

        # ------------------------------------------------------------------
        # CHECK 7: Orthogonal 10-Variant Live Systematic Sensitivity Check
        # ------------------------------------------------------------------
        t7 = time.time()
        N_sys = 16000
        print(f"\n[CHECK 7] Orthogonal 10-Variant Live Systematic Sensitivity Check (N_pool = {N_sys:,})")
        sys_specs = [
            ("Static_Hosts_bz0",     dict(),                            0.023, dict(),                       0.0),
            ("Zero_Intervening_ISM", dict(),                            0.000, dict(),                       None),
            ("Smooth_Disk_farm0",    dict(f_arm=0.0, arm_contrast=1.0), 0.023, dict(),                       None),
            ("Pure_SpiralArm_farm1", dict(f_arm=1.0, arm_contrast=3.0), 0.023, dict(),                       None),
            ("Compact_GC_re1.5",     dict(re_gc_ratio=1.5),             0.023, dict(),                       None),
            ("Extended_GC_re4.0",    dict(re_gc_ratio=4.0),             0.023, dict(),                       None),
            ("Delayed_Old_z_Evol",   dict(same_z_evol=False),           0.023, dict(),                       None),
            ("Low_MWhalo_DM20",      dict(dm_mw_halo=20.0),             0.023, dict(),                       None),
            ("High_MWhalo_DM55",     dict(dm_mw_halo=55.0),             0.023, dict(),                       None),
            ("TauCut_1.00ms",        dict(),                            0.023, dict(tau_cut_chime=1.00),     None),
        ]
        sys_jobs = [(name, pkw, pint, ikw, fev, a0_x, N_sys) for (name, pkw, pint, ikw, fev) in sys_specs]
        sys_res = list(ex.map(_worker_sys_variant, sys_jobs))

        m1_ubs, m1_lnbs, m2_meds_s, m2_his_s, m2_ch_meds, b_chs = [], [], [], [], [], []
        for r in sys_res:
            qI, qII = r["qI"], r["qII"]
            m1_ubs.append(qI["intr"]["q95"]); m1_lnbs.append(qI["ln_B10"])
            m2_meds_s.append(qII["intr"]["q50"]); m2_his_s.append(qII["intr"]["q975"])
            m2_ch_meds.append(qII["chime"]["q50"]); b_chs.append(r["B_ch"])
            print(f"  {r['name']:22s} | G2={r['G2']:5.1f} B_CH={r['B_ch']:5.2f}x | M-I: lnB={qI['ln_B10']:+5.2f} UB95={qI['intr']['q95']:.3f} | "
                  f"M-II: intr={qII['intr']['q50']:.3f}[{qII['intr']['q025']:.3f},{qII['intr']['q975']:.3f}] "
                  f"CH={qII['chime']['q50']:.2f}[{qII['chime']['q025']:.2f},{qII['chime']['q975']:.2f}]")
            assert qI["intr"]["q95"] < 0.07 and r["B_ch"] >= 3.5 and qII["intr"]["q975"] < 0.08
            assert qI["ln_B10"] < 0.5

        print(f"  Systematic envelope ({len(sys_res)} live variants, {time.time()-t7:.1f}s): B_CHIME in [{min(b_chs):.2f}x, {max(b_chs):.2f}x], "
              f"Mode I lnB10 in [{min(m1_lnbs):+.2f}, {max(m1_lnbs):+.2f}], Mode I UB95 in [{min(m1_ubs):.3f}, {max(m1_ubs):.3f}], "
              f"Mode II intr med in [{min(m2_meds_s):.3f}, {max(m2_meds_s):.3f}] (max 97.5% <= {max(m2_his_s):.3f}), "
              f"CHIME med in [{min(m2_ch_meds):.2f}, {max(m2_ch_meds):.2f}]")

    print(f"\nALL CHECKS PASSED cleanly (elapsed {time.time()-t0:.1f} s).")

if __name__ == "__main__":
    main()
