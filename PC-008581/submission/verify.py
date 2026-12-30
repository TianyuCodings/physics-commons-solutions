#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-008581:
  "Survival of repeated black-hole mergers in nuclear star clusters"

Self-contained Python 3 (stdlib + numpy + scipy ONLY; zero network calls).
Reproduces every quantitative claim, analytical law, Monte Carlo benchmark,
cross-prescription sensitivity envelope, and real-NSC demographic fraction
reported in SOLUTION.md, and asserts all headline claims.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize, special

# =============================================================================
# 0. Physical Constants & Potential Structural Homogenization
# =============================================================================
G_PC_KMS2_MSUN  = 4.30091e-3       # pc (km/s)^2 / Msun
C_KMS           = 2.99792458e5     # km/s
PC_PER_KMS_MYR  = 1.022712165      # 1 (km/s) * 1 Myr in pc
R_H_OVER_B_PLUM = (2.0**(2.0/3.0) - 1.0)**(-0.5)  # 1.304766026 (Plummer r_h / b)
T_SALP_MYR      = 45.0             # Salpeter e-folding time (eps_rad = 0.1)
V0_REF_KMS      = math.sqrt(G_PC_KMS2_MSUN * 1e5)  # 20.738635 km/s at M=1e5 Msun, r_h=1 pc

# Dimensionless potential-depth factors kappa_Phi = v_esc / sqrt(G M_cl / r_h)
KAPPA_PHI = {
    "plummer_virial":  math.sqrt(1.6),                                # 1.2649 (Kritos+ Rapster/Nuce, Islam+ 2026)
    "plummer_central": math.sqrt(2.0 * R_H_OVER_B_PLUM),              # 1.6154 (Single Plummer central)
    "king_W7":         50.0 * (3.0 / (8.0 * math.pi))**(1.0/6.0) / V0_REF_KMS,  # 1.6894 (Antonini+ 2019 Eq. 1)
    "breen_heggie_dp": 1.69,                                          # Self-consistent double-Plummer (updated per cluster)
    "stone_ostriker":  2.0 * math.sqrt(math.log(10.0) / (0.9 * math.pi)),       # 1.8049 (Fragione+ 2022 Eq. 3, r_h/r_c=10)
    "fragione_eq4":    50.0 / V0_REF_KMS,                             # 2.4110 (Fragione+ 2022 printed Eq. 4 prefactor)
    "atallah_dp_005":  math.sqrt(2.0 * R_H_OVER_B_PLUM * (1.0 + 0.01/0.005)),   # 2.7980 (Atallah+ 2023 eps_M=0.01, eps_b=0.005)
}

# Exact thermal eccentricity expectation <X^(-1/5)> for e^2 ~ U(0, 0.99^2)
_E2_GRID = np.linspace(0.0, 0.99**2, 2000)
_XE_GRID = (1.0 + (73.0/24.0)*_E2_GRID + (37.0/96.0)*_E2_GRID**2) * (1.0 - _E2_GRID)**(-3.5)
AVG_X_POS = float(np.mean(_XE_GRID**0.2))     # <a_GW / a_GW,circ>
AVG_X_NEG = float(np.mean(_XE_GRID**(-0.2)))  # <tau_bin / tau_bin,circ>

# =============================================================================
# 1. Exact Orbit-Averaged Radial Chandrasekhar Dynamical Friction Law F_DF(u)
# =============================================================================
def _build_df_table():
    """Integrate exact orbit-averaged radial Chandrasekhar DF in a Plummer sphere
    (Atallah+ 2023 Eqs. 21-24). Returns (u_grid, F_grid) where
    t_DF(u) = tau_rh * (m_bar / m_rem) * F_DF(u)."""
    nodes, weights = np.polynomial.legendre.leggauss(48)
    th = 0.25 * math.pi * (nodes + 1.0)
    w  = 0.25 * math.pi * weights
    sin_th = np.sin(th)
    cos_th = np.cos(th)
    c_rel = 0.138 * (R_H_OVER_B_PLUM**1.5)

    def half_orbit(r_a):
        phi_a = -1.0 / math.sqrt(1.0 + r_a*r_a)
        r = r_a * sin_th
        dr = r_a * cos_th
        inv_s = 1.0 / np.sqrt(1.0 + r*r)
        v2 = np.maximum(1e-15, 2.0 * (phi_a + inv_s))
        v = np.sqrt(v2)
        T_half = float(np.sum(w * dr / v))
        sig2 = inv_s / 6.0
        sig = np.sqrt(sig2)
        X = v / (math.sqrt(2.0) * sig)
        four_pi_rho = 3.0 * (inv_s**5)
        alpha = special.erf(X) - (2.0 * X / math.sqrt(math.pi)) * np.exp(-X*X)
        a_over_v2 = np.where(X < 1e-4, (4.0 / (3.0 * math.sqrt(math.pi))) * X / (2.0 * sig2), alpha / v2)
        dE_half = float(np.sum(w * dr * four_pi_rho * a_over_v2))
        return T_half, dE_half

    r_core = 0.1
    lr_grid = np.linspace(math.log(r_core), math.log(1000.0), 160)
    ra_grid = np.exp(lr_grid)
    integrand = np.zeros_like(ra_grid)
    for i, ra in enumerate(ra_grid):
        Th, dEh = half_orbit(float(ra))
        dphi = ra / (1.0 + ra*ra)**1.5
        integrand[i] = ra * dphi * (Th / dEh)
    I_cum = np.zeros_like(ra_grid)
    I_cum[1:] = np.cumsum(0.5 * (integrand[:-1] + integrand[1:]) * np.diff(lr_grid))
    F_grid = I_cum / c_rel
    u_grid = np.sqrt(1.0 - (1.0 + ra_grid*ra_grid)**(-0.5))
    return np.concatenate([[0.0], u_grid]), np.concatenate([[0.0], F_grid])

_DF_U_GRID, _DF_F_GRID = _build_df_table()
_ALPHA_SQRT6 = float(special.erf(math.sqrt(6.0)) - (2.0*math.sqrt(6.0)/math.sqrt(math.pi))*math.exp(-6.0))
# Closed-form asymptotic coefficient for u -> 1 exploiting Plummer identity X_esc(r) = sqrt(6) = const:
C_DF_INF = 4.0 * math.sqrt(2.0) / (3.0 * _ALPHA_SQRT6 * 0.138 * (R_H_OVER_B_PLUM**1.5))

def F_df_dimensionless(u, mode="radial_df"):
    u = np.asarray(u, dtype=float)
    if mode == "instant":
        return np.zeros_like(u)
    if mode == "fragione_fixed":
        return np.where(u > 0.0, 0.65, 0.0)
    if mode == "antonini_circ":
        u_c = np.minimum(u, 0.9999)
        r_over_rh = np.sqrt((1.0 - u_c*u_c)**(-2) - 1.0) / R_H_OVER_B_PLUM
        return 0.65 * r_over_rh**2
    if mode == "radial_df":
        u_c = np.minimum(u, 0.9999)
        out = np.interp(u_c, _DF_U_GRID, _DF_F_GRID)
        u_max = _DF_U_GRID[-1]
        F_max = _DF_F_GRID[-1]
        mask = u_c > u_max
        if np.any(mask):
            out = np.where(mask, F_max + C_DF_INF * (1.0/np.sqrt(1.0 - u_c**2) - 1.0/np.sqrt(1.0 - u_max**2)), out)
        return out
    raise ValueError(mode)

# =============================================================================
# 2. NR Remnant Fits (Barausse+ 2012, Barausse & Rezzolla 2009, HLZ, gwModel_proxy)
# =============================================================================
def _kick_vec(m1, m2, c1, c2, rng, recoil_mode="HLZ"):
    q = m2 / m1
    eta = q / (1.0 + q)**2
    if recoil_mode in ("HLZ_inverted", "HLZ_inverted_noCross"):
        a1, a2 = c2, c1
    else:
        a1, a2 = c1, c2
    Delta = (a1 - q[:, None]*a2) / (1.0 + q)[:, None]
    tc    = (a1 + (q*q)[:, None]*a2) / ((1.0 + q)**2)[:, None]
    Dp = Delta[:, 2]; Dperp = np.hypot(Delta[:, 0], Delta[:, 1])
    tcp = tc[:, 2]; tcperp = np.hypot(tc[:, 0], tc[:, 1])
    dm = (1.0 - q) / (1.0 + q)
    Th = rng.uniform(0.0, np.pi, size=q.shape[0])
    if recoil_mode == "gwModel_proxy":
        # Published analytic gwModel_kick_q200 (2511.11536 Eqs. 9, 13, 19) for vm & H,
        # plus (4*eta)^0.25 asymmetric precessing damping calibrated to Fig. 7 of 2511.11536 & 2603.10170.
        vm = 1.3753e4 * eta*eta * dm * (1.0 - 2.636*eta + 5.433*eta*eta)
        vs_perp = 7.402e3 * eta*eta * Dp
        cos_z = math.cos(math.radians(146.30))
        hang = 3677.76 + 2.0*2481.21*tcp + 4.0*1792.45*tcp**2 + 8.0*1506.52*tcp**3
        cross = 2.0*tcperp*Dp*(1140.0 + 2.0*2481.0*tcp)
        vs_par = 16.0*eta*eta * ((4.0*eta)**0.25) * (Dperp*hang + cross) * np.cos(Th)
    else:
        vm = 1.2e4 * eta*eta * dm * (1.0 - 0.93*eta)
        vs_perp = 6.9e3 * eta*eta * Dp
        cos_z = math.cos(math.radians(145.0))
        hang = 3677.76 + 2.0*2481.21*tcp + 4.0*1792.45*tcp**2 + 8.0*1506.52*tcp**3
        cross = 2.0*tcperp*Dp*(1140.0 + 2.0*2481.0*tcp) if recoil_mode in ("HLZ", "HLZ_inverted") else 0.0
        vs_par = 16.0*eta*eta * (Dperp*hang + cross) * np.cos(Th)
    return np.sqrt(np.maximum(0.0, vm*vm + 2.0*vm*vs_perp*cos_z + vs_perp*vs_perp + vs_par*vs_par))

def _mass_spin_vec(m1, m2, c1, c2):
    M = m1 + m2; q = m2 / m1; eta = q / (1.0 + q)**2
    tc = (c1 + (q*q)[:, None]*c2) / ((1.0 + q)**2)[:, None]
    a = np.clip(tc[:, 2], -0.999999, 0.999999)
    Z1 = 1.0 + (1.0 - a*a)**(1.0/3.0) * (np.cbrt(1.0 + a) + np.cbrt(1.0 - a))
    Z2 = np.sqrt(3.0*a*a + Z1*Z1)
    r_isco = 3.0 + Z2 - np.where(a >= 0.0, 1.0, -1.0)*np.sqrt(np.maximum(0.0, (3.0-Z1)*(3.0+Z1+2.0*Z2)))
    E_isco = np.sqrt(1.0 - 2.0/(3.0*r_isco))
    mf = M * (1.0 - eta*(1.0 - 4.0*eta)*(1.0 - E_isco) - 16.0*eta*eta*(0.04827 + 4.0*0.01707*a*(a+1.0)))
    ell = (2.0*math.sqrt(3.0) - 3.51712*eta + 2.5763*eta*eta
           - 0.1229*((1.0+q)**4/(1.0+q*q)**2)*np.sum(tc*tc, axis=1)
           + (0.4537*eta - 0.8904)*((1.0+q)**2/(1.0+q*q))*tc[:, 2])
    cf = tc.copy(); cf[:, 2] += eta * ell
    chif = np.minimum(0.998, np.linalg.norm(cf, axis=1))
    return mf, chif

def _iso_vec(chi, rng):
    n = chi.shape[0]
    ct = rng.uniform(-1.0, 1.0, size=n)
    st = np.sqrt(np.maximum(0.0, 1.0 - ct*ct))
    ph = rng.uniform(0.0, 2.0*np.pi, size=n)
    return np.column_stack([chi*st*np.cos(ph), chi*st*np.sin(ph), chi*ct])

def _draw_spin_vec(spin_mode, n, rng):
    if spin_mode == "zero":     return np.zeros(n)
    if spin_mode == "low_0.1":  return rng.uniform(0.0, 0.1, size=n)
    if spin_mode == "med_0.5":  return rng.uniform(0.0, 0.5, size=n)
    if spin_mode == "unif_1.0": return rng.uniform(0.0, 1.0, size=n)
    if spin_mode == "high_0.8": return np.full(n, 0.8)
    return np.full(n, float(spin_mode))

# =============================================================================
# 3. Stellar BH Birth Mass & Natal Retention + Closed-Form Cluster/Gas Evolution
# =============================================================================
def bh_imf_params(Z=0.002):
    logZ = math.log10(max(1e-4, min(0.03, Z)))
    m_max = float(np.interp(logZ, [-3.7, -2.7, -1.7], [45.0, 40.0, 18.0]))
    f_bh  = float(np.interp(logZ, [-3.7, -2.7, -1.7], [0.045, 0.040, 0.022]))
    m_min = 5.0; alpha = -2.3; a1 = alpha + 1.0; a2 = alpha + 2.0
    m_mean = ((m_max**a2 - m_min**a2)/a2) / ((m_max**a1 - m_min**a1)/a1)
    return m_min, m_max, alpha, f_bh, m_mean

def make_bh_pool(Z, n_pool=128):
    m_min, m_max, alpha, f_bh, m_mean = bh_imf_params(Z)
    u = (np.arange(n_pool) + 0.5) / n_pool
    a1 = alpha + 1.0
    masses = (m_min**a1 + u*(m_max**a1 - m_min**a1))**(1.0/a1)
    return masses, f_bh, m_mean

def natal_retention_fraction(masses, v_esc_0):
    sig_bh = (1.4 / masses) * 265.0
    x = v_esc_0 / (math.sqrt(2.0) * sig_bh)
    return special.erf(x) - (2.0 / math.sqrt(math.pi)) * x * np.exp(-x*x)

def cluster_timescales(M_cl, r_h, m_bar=0.6, psi=1.0):
    N_star = max(100.0, M_cl / m_bar)
    lnL = math.log(max(10.0, 0.11 * N_star))
    t_rh_pc_kms = (0.138 / (psi * lnL)) * math.sqrt(M_cl * r_h**3 / (G_PC_KMS2_MSUN * m_bar**2))
    tau_rh_myr = t_rh_pc_kms / PC_PER_KMS_MYR
    E_cl = 0.2 * G_PC_KMS2_MSUN * M_cl * M_cl / r_h
    return tau_rh_myr, E_cl

def mu_mass_frac(t, f_g0, tau_ge, nu_se=0.07, t_se=2.0, evol_mode="henon_se_gas"):
    t = np.asarray(t, dtype=float)
    if evol_mode == "static":
        return np.ones_like(t)
    if "se" in evol_mode:
        m_star = (1.0 - f_g0) * np.where(t > t_se, (np.maximum(t, t_se) / t_se)**(-nu_se), 1.0)
    else:
        m_star = (1.0 - f_g0) * np.ones_like(t)
    if "gas" in evol_mode and f_g0 > 0.0 and tau_ge > 0.0:
        m_gas = f_g0 * np.exp(-t / tau_ge)
    else:
        m_gas = np.zeros_like(t)
    return m_star + m_gas

def int_mu_dt(t, f_g0, tau_ge, nu_se=0.07, t_se=2.0, evol_mode="henon_se_gas"):
    t = np.asarray(t, dtype=float)
    if evol_mode == "static":
        return t.copy()
    if "se" in evol_mode:
        one_m_nu = 1.0 - nu_se
        int_star = np.where(
            t <= t_se,
            t,
            t_se + (t_se**nu_se / one_m_nu) * (np.maximum(t, t_se)**one_m_nu - t_se**one_m_nu)
        )
    else:
        int_star = t.copy()
    int_star = (1.0 - f_g0) * int_star
    if "gas" in evol_mode and f_g0 > 0.0 and tau_ge > 0.0:
        int_gas = f_g0 * tau_ge * (1.0 - np.exp(-t / tau_ge))
    else:
        int_gas = np.zeros_like(t)
    return int_star + int_gas

def solve_t_cc_analytic(M_cl0, r_h0, f_g0=0.0, tau_ge=10.0, f_cc=0.2,
                        nu_se=0.07, psi=1.0, evol_mode="henon_se_gas", t_max=13800.0):
    tau_rh0, _ = cluster_timescales(M_cl0, r_h0, psi=psi)
    target = f_cc * tau_rh0
    if evol_mode == "static":
        return min(target, t_max + 1.0), tau_rh0
    if float(int_mu_dt(t_max, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode)) < target:
        return t_max + 1.0, tau_rh0
    lo, hi = 0.0, t_max
    for _ in range(48):
        mid = 0.5 * (lo + hi)
        if float(int_mu_dt(mid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode)) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi), tau_rh0

# =============================================================================
# 4. Pre-Simulated Chain Library + Exact DF-Coupled Analytic Unification Theory
# =============================================================================
_CHAIN_CACHE = {}

def get_chain_library(Z=0.002, spin_mode="low_0.1", pairing="sum4",
                      recoil_mode="HLZ", m_target=1000.0, fixed_seed_mass=None,
                      n_mc=25000, seed=2025):
    key = (round(Z, 5), str(spin_mode), pairing, recoil_mode, round(m_target, 1), fixed_seed_mass, n_mc)
    if key in _CHAIN_CACHE:
        return _CHAIN_CACHE[key]

    rng = np.random.default_rng(seed)
    pool_m, _, _ = make_bh_pool(Z, n_pool=128)
    if pairing == "random":
        w1 = np.ones_like(pool_m)
    elif pairing == "m2_6.7":
        w1 = pool_m**6.7
    elif pairing == "sum4":
        w1 = np.sum((pool_m[:, None] + pool_m[None, :])**4, axis=1)
    else:
        raise ValueError(pairing)
    w1 /= w1.sum()
    cdf1 = np.cumsum(w1)

    m1_grid = np.geomspace(5.0, 1200.0, 40)
    cond_cdfs = np.empty((len(m1_grid), len(pool_m)))
    for ig, mg in enumerate(m1_grid):
        if pairing == "random": wc = np.ones_like(pool_m)
        elif pairing == "m2_6.7": wc = pool_m**6.7
        elif pairing == "sum4": wc = (mg + pool_m)**4
        wc = wc / wc.sum()
        cond_cdfs[ig] = np.cumsum(wc)

    if fixed_seed_mass is not None:
        m = np.full(n_mc, float(fixed_seed_mass))
    else:
        idx0 = np.clip(np.searchsorted(cdf1, rng.random(n_mc)), 0, len(pool_m)-1)
        m = pool_m[idx0].copy()
    chi = _draw_spin_vec(spin_mode, n_mc, rng)

    k_rec = 16
    vmax = np.zeros(n_mc, dtype=np.float32)
    vk_steps = np.zeros((n_mc, k_rec), dtype=np.float32)
    m_steps  = np.ones((n_mc, k_rec), dtype=np.float32) * 1e6
    m_comp_sum = 0.0; m_comp_cnt = 0

    for k in range(250):
        act = m < m_target
        n_act = int(np.sum(act))
        if n_act == 0:
            break
        idx = np.where(act)[0]
        m_a = m[idx]; c_a = chi[idx]
        ig = np.clip(np.searchsorted(m1_grid, m_a), 0, len(m1_grid)-1)
        u = rng.random(n_act)
        j = np.clip(np.sum(cond_cdfs[ig] < u[:, None], axis=1), 0, len(pool_m)-1)
        m2 = pool_m[j]
        c2 = _draw_spin_vec(spin_mode, n_act, rng)
        if k >= 2:
            m_comp_sum += float(np.sum(m2)); m_comp_cnt += n_act

        swap = m2 > m_a
        m1i = np.where(swap, m2, m_a); m2i = np.where(swap, m_a, m2)
        c1i = np.where(swap, c2, c_a); c2i = np.where(swap, c_a, c2)
        v1 = _iso_vec(c1i, rng); v2 = _iso_vec(c2i, rng)
        vk = _kick_vec(m1i, m2i, v1, v2, rng, recoil_mode=recoil_mode)
        mf, chif = _mass_spin_vec(m1i, m2i, v1, v2)

        vmax[idx] = np.maximum(vmax[idx], vk)
        if k < k_rec:
            vk_steps[idx, k] = vk
            m_steps[idx, k]  = mf
        m[idx] = mf
        chi[idx] = chif

    vmax_sorted = np.sort(vmax)
    v_grid = np.concatenate([np.linspace(20.0, 600.0, 117), np.linspace(620.0, 2000.0, 70)])
    p_grid = np.searchsorted(vmax_sorted, v_grid, side="right") / float(n_mc)
    kfail_grid = np.ones_like(v_grid)
    for iv, vv in enumerate(v_grid):
        failed = vmax > vv
        if np.any(failed):
            ex = vk_steps[failed] > vv
            has_ex = np.any(ex, axis=1)
            kfail_grid[iv] = float(np.mean(np.where(has_ex, np.argmax(ex, axis=1) + 1, k_rec + 1)))
        else:
            kfail_grid[iv] = float(k_rec)

    res = {
        "vmax": vmax, "vk_steps": vk_steps, "m_steps": m_steps,
        "v_grid": v_grid, "p_grid": p_grid, "kfail_grid": kfail_grid,
        "m_1g_mean": float(np.sum(pool_m * w1)),
        "m_2g_mean": float(np.mean(m_steps[:, 0])),
        "m_comp_mean": m_comp_sum / max(1, m_comp_cnt),
        "n_mc": n_mc,
    }
    _CHAIN_CACHE[key] = res
    return res

def eval_p_seed_exact_df(lib, v_esc, eta_slack, df_mode="radial_df"):
    if v_esc <= 20.0 or eta_slack <= 0.0:
        return 0.0
    if df_mode == "instant":
        return float(np.interp(v_esc, lib["v_grid"], lib["p_grid"]))
    surv_idx = np.where(lib["vmax"] < v_esc)[0]
    if len(surv_idx) == 0:
        return 0.0
    u_mat = lib["vk_steps"][surv_idx] / v_esc
    m_mat = lib["m_steps"][surv_idx]
    F_mat = np.where(u_mat > 0.0, F_df_dimensionless(u_mat, mode=df_mode), 0.0)
    tot_df = np.sum((0.6 / m_mat) * F_mat, axis=1)
    return float(np.sum(tot_df <= eta_slack)) / float(lib["n_mc"])

def predict_nsc_analytic(M_cl0, r_h0, f_g0=0.0, tau_ge=10.0, Z=0.002,
                         spin_mode="low_0.1", t_avail=10000.0, m_target=1000.0,
                         potential="king_W7", recoil_mode="HLZ", pairing="sum4",
                         df_mode="radial_df", evol_mode="henon_se_gas",
                         f_cc=0.2, zeta=0.1, psi=1.0, nu_se=0.07,
                         f_edd=0.0, single_seed=False, fixed_seed_mass=None,
                         n_t_nodes=32):
    kappa = KAPPA_PHI[potential]
    pool_m, f_bh_mass, m_mean_raw = make_bh_pool(Z, n_pool=128)
    v0_init = math.sqrt(G_PC_KMS2_MSUN * M_cl0 / r_h0)
    vesc0 = kappa * v0_init
    p_nat = natal_retention_fraction(pool_m, vesc0)
    f_nat = float(np.mean(p_nat))
    M_star0 = (1.0 - f_g0) * M_cl0
    N_bh0 = (f_bh_mass * M_star0 / m_mean_raw) * f_nat
    m_mean_bh = float(np.sum(pool_m * p_nat) / max(1e-12, np.sum(p_nat)))

    t_cc, tau_rh0 = solve_t_cc_analytic(
        M_cl0, r_h0, f_g0=f_g0, tau_ge=tau_ge, f_cc=f_cc,
        nu_se=nu_se, psi=psi, evol_mode=evol_mode, t_max=t_avail
    )
    T_gas = (tau_ge / t_cc) if (f_g0 > 0.0 and tau_ge > 0.0 and t_cc > 0.0) else 0.0
    if t_cc >= t_avail or N_bh0 < 3.0:
        return {"P_1000": 0.0, "Lambda_run": 0.0, "G_heat": 0.0, "G_res": 0.0,
                "T_cc_ratio": t_cc/t_avail, "T_gas": T_gas, "t_cc": t_cc, "vesc_cc": 0.0, "N_eff": 0.0}

    lib = get_chain_library(
        Z=Z, spin_mode=spin_mode, pairing=pairing, recoil_mode=recoil_mode,
        m_target=m_target, fixed_seed_mass=fixed_seed_mass
    )
    m_1g = lib["m_1g_mean"] if fixed_seed_mass is None else float(fixed_seed_mass)
    m_2g = lib["m_2g_mean"]
    m_c  = lib["m_comp_mean"]

    dt_span = t_avail - t_cc
    t_grid = np.concatenate([[t_cc], t_cc + dt_span * np.geomspace(2e-3, 1.0, n_t_nodes)])
    mu_g = mu_mass_frac(t_grid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode)
    I_cc = float(int_mu_dt(t_cc, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode))
    I_g  = int_mu_dt(t_grid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode) - I_cc
    y_g  = (1.0 + (1.5 * zeta / tau_rh0) * I_g)**(2.0/3.0) if "henon" in evol_mode else np.ones_like(t_grid)

    r_h_g    = (r_h0 / mu_g) * y_g
    M_cl_g   = M_cl0 * mu_g
    tau_rh_g = tau_rh0 * (y_g**1.5) / mu_g
    if potential == "breen_heggie_dp":
        f_bh0 = max(1e-6, (N_bh0 * m_mean_bh) / M_cl0)
        p_rat = m_mean_bh / 0.6
        xi_m  = max(1.0, (p_rat**0.6)*(f_bh0**0.4)*(0.2**(-0.4)))
        eps_b = max(0.01, min(0.5, f_bh0 * p_rat / xi_m))
        kap_eff = KAPPA_PHI["plummer_central"] * math.sqrt(1.0 + f_bh0 / eps_b)
    else:
        kap_eff = kappa
    vesc_g   = kap_eff * v0_init * mu_g / np.sqrt(y_g)
    E_cl0    = 0.2 * G_PC_KMS2_MSUN * M_cl0 * M_cl0 / r_h0
    E_dot_myr_g = (zeta * E_cl0 / tau_rh0) * (mu_g**4) / (y_g**2.5)
    E_dot_pc_g  = E_dot_myr_g / PC_PER_KMS_MYR
    GW_CONST = (32.0 / 5.0) * (G_PC_KMS2_MSUN**4) / (C_KMS**5)

    # 1. Heating-limited mass growth M_max_heat(t_start)
    K_grow = (7.0/5.0) * (1.9 / G_PC_KMS2_MSUN) * ((GW_CONST * m_c*m_c * PC_PER_KMS_MYR)**0.2) / AVG_X_NEG
    dM75_dt = K_grow * (E_dot_myr_g**0.8)
    dt_seg = np.diff(t_grid)
    seg_M75 = 0.5 * (dM75_dt[:-1] + dM75_dt[1:]) * dt_seg
    rem_M75 = np.zeros_like(t_grid)
    rem_M75[:-1] = np.cumsum(seg_M75[::-1])[::-1]
    M_max_heat_g = (m_1g**1.4 + rem_M75)**(5.0/7.0)

    if f_edd > 0.0 and f_g0 > 0.0 and tau_ge > 0.0:
        M_g_g = f_g0 * M_cl0 * np.exp(-t_grid / tau_ge)
        rho_g_g = 3.0 * M_g_g / (8.0 * math.pi * r_h_g**3)
        sig_bh2_g = (0.4 * G_PC_KMS2_MSUN * M_cl_g / r_h_g) * (0.6 / max(10.0, m_2g))
        c_eff_g = np.sqrt(100.0 + sig_bh2_g)
        rate_b = 4.0*math.pi*(G_PC_KMS2_MSUN**2) * m_2g * rho_g_g / (c_eff_g**3) * PC_PER_KMS_MYR
        rate_acc = np.minimum(rate_b, f_edd / T_SALP_MYR)
        seg_acc = 0.5 * (rate_acc[:-1] + rate_acc[1:]) * dt_seg
        rem_acc = np.zeros_like(t_grid)
        rem_acc[:-1] = np.cumsum(seg_acc[::-1])[::-1]
        M_max_heat_g = M_max_heat_g * np.exp(np.minimum(5.0, rem_acc))

    G_heat = float(M_max_heat_g[0] / m_target)
    can_grow = M_max_heat_g >= m_target
    t_cut = float(t_grid[np.where(can_grow)[0][-1]]) if np.any(can_grow) else t_cc

    # 2. 1G+1G hardening time, dynamical ejection, and interloper reservoir depletion
    m1_typ = m_1g; m2_typ = m_c; m3_typ = m_mean_bh
    a_gw_circ = (GW_CONST * (m1_typ*m2_typ)**2 * (m1_typ+m2_typ) / E_dot_pc_g)**0.2
    q3_1g = m3_typ / (m1_typ + m2_typ)
    a_ej_1g = 0.2 * G_PC_KMS2_MSUN * (m1_typ*m2_typ / (m1_typ+m2_typ+m3_typ)) * q3_1g / (vesc_g**2)
    a_ej3_1g = a_ej_1g / q3_1g
    sig2_1d_g = (0.4/3.0) * G_PC_KMS2_MSUN * M_cl_g / r_h_g
    a_h_1g = G_PC_KMS2_MSUN * m1_typ * m2_typ / (2.0 * m_mean_bh * sig2_1d_g)

    e2_s = np.linspace(0.0, 0.99**2, 120)
    ge_s = ((1.0 + (73.0/24.0)*e2_s + (37.0/96.0)*e2_s**2) * (1.0 - e2_s)**(-3.5))**0.2
    a_gw_2d = a_gw_circ[:, None] * ge_s[None, :]
    a_m_2d  = np.maximum(a_gw_2d, a_ej_1g[:, None])
    inv_am_avg = np.mean(1.0 / a_m_2d, axis=1)
    f_gw_g     = np.mean(a_gw_2d > a_ej_1g[:, None], axis=1)
    tau_bin_1g = (G_PC_KMS2_MSUN * m1_typ * m2_typ) * inv_am_avg / (2.0 * E_dot_myr_g)

    a_m_typ = 1.0 / inv_am_avg
    n3_ej_g = np.maximum(0.0, np.log(np.maximum(1.0, np.minimum(a_h_1g, a_ej3_1g) / a_m_typ)) / math.log(1.2))
    n_bh_needed_g = (m_target / m_c) * (1.0 + 0.35 * n3_ej_g)
    G_res = float(N_bh0 / max(1.0, n_bh_needed_g[0]))

    # 3. Gauntlet-midpoint escape speed & exact cumulative-DF survival
    m_risky = 1.5 * m_2g
    t_df_typ_g = tau_rh_g * (0.6 / m_risky) * float(F_df_dimensionless(0.55, mode=df_mode))
    t_gaunt_g = np.minimum(t_avail, t_grid + 2.5 * tau_bin_1g + 1.5 * t_df_typ_g)
    vesc_gaunt_g = np.interp(t_gaunt_g, t_grid, vesc_g)
    tau_rh_gaunt_g = np.interp(t_gaunt_g, t_grid, tau_rh_g)

    v_eval_g = vesc_gaunt_g.copy()
    if f_edd > 0.0 and f_g0 > 0.0 and tau_ge > 0.0:
        M_g_g = f_g0 * M_cl0 * np.exp(-t_grid / tau_ge)
        rho_g_g = 3.0 * M_g_g / (8.0 * math.pi * r_h_g**3)
        sig_bh2_g = (0.4 * G_PC_KMS2_MSUN * M_cl_g / r_h_g) * (0.6 / max(10.0, m_1g))
        c_eff_g = np.sqrt(100.0 + sig_bh2_g)
        rate_b = 4.0*math.pi*(G_PC_KMS2_MSUN**2) * m_1g * rho_g_g / (c_eff_g**3) * PC_PER_KMS_MYR
        rate_acc = np.minimum(rate_b, f_edd / T_SALP_MYR)
        acc_mult = np.exp(np.minimum(3.0, rate_acc * 2.0 * tau_bin_1g))
        v_eval_g = v_eval_g * (acc_mult**1.4)

    dN_dt_g = (n3_ej_g + 1.8) / np.maximum(1e-6, tau_bin_1g)
    N_used = np.zeros_like(t_grid)
    N_used[1:] = np.cumsum(0.5 * (dN_dt_g[:-1] + dN_dt_g[1:]) * dt_seg)
    N_rem_g = N_bh0 - N_used
    active_g = (M_max_heat_g >= m_target) & (N_rem_g >= n_bh_needed_g)

    p_seed_g = np.zeros_like(t_grid)
    for i in range(len(t_grid)):
        if (single_seed and i == 0 and G_heat >= 1.0) or ((not single_seed) and active_g[i]):
            eta_slack = max(0.0, t_cut - t_grid[i]) / max(1e-6, tau_rh_gaunt_g[i])
            p_seed_g[i] = eval_p_seed_exact_df(lib, float(v_eval_g[i]), eta_slack, df_mode=df_mode) * (f_gw_g[i]**2)

    if single_seed:
        p1 = float(p_seed_g[0])
        return {"P_1000": p1, "Lambda_run": -math.log(max(1e-15, 1.0-min(0.999999, p1))),
                "G_heat": G_heat, "G_res": G_res, "T_cc_ratio": t_cc/t_avail, "T_gas": T_gas,
                "t_cc": t_cc, "vesc_cc": float(vesc_g[0]), "N_eff": 1.0}

    k_fail_g = np.interp(v_eval_g, lib["v_grid"], lib["kfail_grid"])
    tau_att_g = k_fail_g * tau_bin_1g * (1.0 + 0.15 * np.maximum(0.0, k_fail_g - 1.0))
    gamma_att_g = np.where(active_g, 1.0 / np.maximum(1e-6, tau_att_g), 0.0)
    hazard_rate_g = gamma_att_g * p_seed_g

    N_eff = float(np.trapezoid(gamma_att_g, t_grid))
    Lambda_run = float(np.trapezoid(hazard_rate_g, t_grid))
    P_1000 = 1.0 - math.exp(-Lambda_run)
    return {
        "P_1000": P_1000, "Lambda_run": Lambda_run, "G_heat": G_heat, "G_res": G_res,
        "T_cc_ratio": t_cc/t_avail, "T_gas": T_gas,
        "t_cc": t_cc, "vesc_cc": float(vesc_g[0]), "N_eff": N_eff,
    }

# =============================================================================
# 5. Full Event-Driven Vectorized Self-Consistent Evolving-Cluster Monte Carlo
# =============================================================================
def simulate_cluster_vec(M_cl0, r_h0, f_g0=0.0, tau_ge=10.0, Z=0.002,
                         spin_mode="low_0.1", t_avail=10000.0, m_target=1000.0,
                         potential="king_W7", recoil_mode="HLZ", pairing="sum4",
                         df_mode="radial_df", evol_mode="henon_se_gas",
                         f_cc=0.2, zeta=0.1, psi=1.0, nu_se=0.07,
                         f_edd=0.0, single_seed=False, fixed_seed_mass=None,
                         n_realizations=300, seed=12345):
    rng = np.random.default_rng(seed)
    kappa = KAPPA_PHI[potential]
    pool_m, f_bh_mass, m_mean_raw = make_bh_pool(Z, n_pool=128)
    v0_init = math.sqrt(G_PC_KMS2_MSUN * M_cl0 / r_h0)
    vesc0 = kappa * v0_init
    p_nat = natal_retention_fraction(pool_m, vesc0)
    w_ret = p_nat / max(1e-12, np.sum(p_nat))
    f_nat = float(np.mean(p_nat))
    M_star0 = (1.0 - f_g0) * M_cl0
    N_bh_init = int(round((f_bh_mass * M_star0 / m_mean_raw) * f_nat))
    m_mean_bh = float(np.sum(pool_m * w_ret))

    if pairing == "random":
        w1 = w_ret.copy()
    elif pairing == "m2_6.7":
        w1 = w_ret * (pool_m**6.7); w1 /= w1.sum()
    elif pairing == "sum4":
        w1 = w_ret * np.sum(((pool_m[:, None] + pool_m[None, :])**4) * w_ret[None, :], axis=1); w1 /= w1.sum()
    cdf1 = np.cumsum(w1)

    m1_grid = np.geomspace(5.0, 1200.0, 40)
    cond_cdfs = np.empty((len(m1_grid), len(pool_m)))
    for ig, mg in enumerate(m1_grid):
        if pairing == "random": wc = w_ret
        elif pairing == "m2_6.7": wc = w_ret * (pool_m**6.7)
        elif pairing == "sum4": wc = w_ret * ((mg + pool_m)**4)
        wc = wc / wc.sum()
        cond_cdfs[ig] = np.cumsum(wc)

    t_cc, tau_rh0 = solve_t_cc_analytic(
        M_cl0, r_h0, f_g0=f_g0, tau_ge=tau_ge, f_cc=f_cc,
        nu_se=nu_se, psi=psi, evol_mode=evol_mode, t_max=t_avail
    )
    if t_cc >= t_avail or N_bh_init < 3:
        return {"P_1000": 0.0, "t_cc": t_cc, "N_bh_init": N_bh_init, "mean_attempts": 0.0}

    I_cc = float(int_mu_dt(t_cc, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode))
    GW_CONST = (32.0 / 5.0) * (G_PC_KMS2_MSUN**4) / (C_KMS**5)
    E_cl0 = 0.2 * G_PC_KMS2_MSUN * M_cl0 * M_cl0 / r_h0
    E_dot0_myr = zeta * E_cl0 / tau_rh0
    LN_12 = math.log(1.2)
    N = n_realizations

    t_arr   = np.full(N, t_cc)
    N_bh    = np.full(N, N_bh_init, dtype=np.int64)
    alive   = np.ones(N, dtype=bool)
    reached = np.zeros(N, dtype=bool)
    n_att   = np.zeros(N, dtype=np.int64)

    S = 128
    ret_m = np.zeros((N, S))
    ret_c = np.zeros((N, S))
    ret_t = np.full((N, S), 1e99)

    if single_seed:
        if fixed_seed_mass is not None:
            ret_m[:, 0] = float(fixed_seed_mass)
        else:
            idx0 = np.clip(np.searchsorted(cdf1, rng.random(N)), 0, len(pool_m)-1)
            ret_m[:, 0] = pool_m[idx0]
        ret_c[:, 0] = _draw_spin_vec(spin_mode, N, rng)
        ret_t[:, 0] = t_cc
        n_att[:] = 1

    for _ in range(15000):
        act = alive & (~reached) & (t_arr < t_avail) & (N_bh >= 3)
        n_act = int(np.sum(act))
        if n_act == 0:
            break
        idx = np.where(act)[0]
        t_c = t_arr[idx]
        rm = ret_m[idx]; rt = ret_t[idx]
        ready = (rm > 0.0) & (rt <= t_c[:, None])
        has_ready = np.any(ready, axis=1)

        if single_seed:
            need_wait = ~has_ready
            if np.any(need_wait):
                min_rt = np.min(np.where(rm > 0.0, rt, 1e99), axis=1)
                can_wait = need_wait & (min_rt < t_avail)
                dead_wait = need_wait & (~can_wait)
                if np.any(dead_wait):
                    alive[idx[dead_wait]] = False
                if np.any(can_wait):
                    t_arr[idx[can_wait]] = min_rt[can_wait]
                if not np.any(has_ready):
                    continue
                idx = idx[has_ready]; t_c = t_arr[idx]
                rm = ret_m[idx]; rt = ret_t[idx]
                ready = (rm > 0.0) & (rt <= t_c[:, None])
                has_ready = np.ones(len(idx), dtype=bool)
                n_act = len(idx)

        m1 = np.empty(n_act); c1 = np.empty(n_act)
        if np.any(has_ready):
            hr_pos = np.where(has_ready)[0]
            masked_m = np.where(ready[hr_pos], rm[hr_pos], -1.0)
            best_s = np.argmax(masked_m, axis=1)
            gi = idx[hr_pos]
            m1[hr_pos] = ret_m[gi, best_s]; c1[hr_pos] = ret_c[gi, best_s]
            ret_m[gi, best_s] = 0.0; ret_t[gi, best_s] = 1e99
        if np.any(~has_ready):
            nh_pos = np.where(~has_ready)[0]
            n_nh = len(nh_pos)
            if fixed_seed_mass is not None:
                m1[nh_pos] = float(fixed_seed_mass)
            else:
                j0 = np.clip(np.searchsorted(cdf1, rng.random(n_nh)), 0, len(pool_m)-1)
                m1[nh_pos] = pool_m[j0]
            c1[nh_pos] = _draw_spin_vec(spin_mode, n_nh, rng)
            n_att[idx[nh_pos]] += 1

        ig = np.clip(np.searchsorted(m1_grid, m1), 0, len(m1_grid)-1)
        u_r = rng.random(n_act)
        j2 = np.clip(np.sum(cond_cdfs[ig] < u_r[:, None], axis=1), 0, len(pool_m)-1)
        m2 = pool_m[j2]
        c2 = _draw_spin_vec(spin_mode, n_act, rng)

        mu_c = mu_mass_frac(t_c, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode)
        I_c  = int_mu_dt(t_c, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode) - I_cc
        y_c  = (1.0 + (1.5*zeta/tau_rh0)*np.maximum(0.0, I_c))**(2.0/3.0) if "henon" in evol_mode else np.ones_like(t_c)
        r_h_c    = (r_h0 / mu_c) * y_c
        M_cl_c   = M_cl0 * mu_c
        E_dot_myr = E_dot0_myr * (mu_c**4) / (y_c**2.5)
        E_dot_pc  = E_dot_myr / PC_PER_KMS_MYR
        kap_c = kappa
        vesc_c = kap_c * np.sqrt(G_PC_KMS2_MSUN * M_cl_c / r_h_c)

        e2_draw = rng.uniform(0.0, 0.99**2, size=n_act)
        g_e = 1.0 + (73.0/24.0)*e2_draw + (37.0/96.0)*e2_draw*e2_draw
        a_gw = (GW_CONST * (m1*m2)**2 * (m1+m2) * g_e / (E_dot_pc * (1.0 - e2_draw)**3.5))**0.2
        m3 = m_mean_bh; q3 = m3 / (m1 + m2)
        a_ej = 0.2 * G_PC_KMS2_MSUN * (m1*m2 / (m1 + m2 + m3)) * q3 / (vesc_c*vesc_c)
        a_ej3 = a_ej / q3
        sig2_1d = (0.4/3.0) * G_PC_KMS2_MSUN * M_cl_c / r_h_c
        a_h = G_PC_KMS2_MSUN * m1 * m2 / (2.0 * m_mean_bh * sig2_1d)
        a_m = np.maximum(a_gw, a_ej)
        dt_step = (G_PC_KMS2_MSUN * m1 * m2) / (2.0 * a_m * E_dot_myr)

        t_new = t_c + dt_step
        over_t = t_new > t_avail
        if np.any(over_t):
            t_arr[idx[over_t]] = t_avail; alive[idx[over_t]] = False
        ok = ~over_t
        if not np.any(ok):
            continue

        idx = idx[ok]; m1 = m1[ok]; c1 = c1[ok]; m2 = m2[ok]; c2 = c2[ok]
        t_new = t_new[ok]; dt_step = dt_step[ok]
        a_gw = a_gw[ok]; a_ej = a_ej[ok]; a_ej3 = a_ej3[ok]; a_h = a_h[ok]; a_m = a_m[ok]
        t_arr[idx] = t_new

        if f_edd > 0.0 and f_g0 > 0.0 and tau_ge > 0.0:
            t_mid = t_new - 0.5*dt_step
            M_g_mid = f_g0 * M_cl0 * np.exp(-t_mid / tau_ge)
            mu_m = mu_mass_frac(t_mid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode)
            I_m  = int_mu_dt(t_mid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode) - I_cc
            y_m  = (1.0 + (1.5*zeta/tau_rh0)*np.maximum(0.0, I_m))**(2.0/3.0) if "henon" in evol_mode else np.ones_like(t_mid)
            rh_m = (r_h0 / mu_m) * y_m
            rho_g = 3.0 * M_g_mid / (8.0 * math.pi * rh_m**3)
            sig_bh2 = (0.4 * G_PC_KMS2_MSUN * (M_cl0 * mu_m) / rh_m) * (0.6 / np.maximum(1.0, m1))
            c_eff = np.sqrt(100.0 + sig_bh2)
            mdot_b = 4.0*math.pi*(G_PC_KMS2_MSUN**2)*(m1*m1)*rho_g/(c_eff**3)*PC_PER_KMS_MYR
            mdot_e = f_edd * m1 / T_SALP_MYR
            m1 = m1 * np.exp(np.minimum(3.0, (np.minimum(mdot_b, mdot_e) / m1) * dt_step))
            hit_acc = m1 >= m_target
            if np.any(hit_acc):
                reached[idx[hit_acc]] = True
                keep = ~hit_acc
                idx = idx[keep]; m1 = m1[keep]; c1 = c1[keep]; m2 = m2[keep]; c2 = c2[keep]
                t_new = t_new[keep]; a_gw = a_gw[keep]; a_ej = a_ej[keep]; a_ej3 = a_ej3[keep]; a_h = a_h[keep]; a_m = a_m[keep]
                if len(idx) == 0:
                    continue

        if not single_seed:
            n3_ej = np.where((a_ej3 > a_m) & (a_h > a_m),
                             np.rint(np.log(np.maximum(1.0, np.minimum(a_h, a_ej3) / a_m)) / LN_12).astype(np.int64),
                             0)
            N_bh[idx] = np.maximum(0, N_bh[idx] - n3_ej)

        dyn_ej = a_ej > a_gw
        if np.any(dyn_ej):
            if single_seed: alive[idx[dyn_ej]] = False
            else: N_bh[idx[dyn_ej]] = np.maximum(0, N_bh[idx[dyn_ej]] - 2)
        mrg = ~dyn_ej
        if not np.any(mrg):
            continue

        idx = idx[mrg]; m1 = m1[mrg]; c1 = c1[mrg]; m2 = m2[mrg]; c2 = c2[mrg]; t_new = t_new[mrg]
        swap = m2 > m1
        m1i = np.where(swap, m2, m1); m2i = np.where(swap, m1, m2)
        c1i = np.where(swap, c2, c1); c2i = np.where(swap, c1, c2)
        v1 = _iso_vec(c1i, rng); v2 = _iso_vec(c2i, rng)
        vk = _kick_vec(m1i, m2i, v1, v2, rng, recoil_mode=recoil_mode)
        mf, chif = _mass_spin_vec(m1i, m2i, v1, v2)

        if not single_seed:
            N_bh[idx] = np.maximum(0, N_bh[idx] - 1)

        mu_n = mu_mass_frac(t_new, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode)
        I_n  = int_mu_dt(t_new, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode) - I_cc
        y_n  = (1.0 + (1.5*zeta/tau_rh0)*np.maximum(0.0, I_n))**(2.0/3.0) if "henon" in evol_mode else np.ones_like(t_new)
        vesc_n = kap_c * v0_init * mu_n / np.sqrt(y_n)
        tau_rh_n = tau_rh0 * (y_n**1.5) / mu_n

        kept = vk < vesc_n
        if np.any(~kept):
            if single_seed: alive[idx[~kept]] = False
            else: N_bh[idx[~kept]] = np.maximum(0, N_bh[idx[~kept]] - 1)
        if np.any(kept):
            gi = idx[kept]; mfk = mf[kept]; cfk = chif[kept]; tn_k = t_new[kept]
            uk = vk[kept] / vesc_n[kept]; trh_k = tau_rh_n[kept]
            hit = mfk >= m_target
            if np.any(hit):
                reached[gi[hit]] = True
            cont = ~hit
            if np.any(cont):
                gi = gi[cont]; mfk = mfk[cont]; cfk = cfk[cont]; tn_k = tn_k[cont]
                uk = uk[cont]; trh_k = trh_k[cont]
                t_df = trh_k * (0.6 / mfk) * F_df_dimensionless(uk, mode=df_mode)
                t_ready = tn_k + t_df
                in_time = t_ready < t_avail
                if single_seed and np.any(~in_time):
                    alive[gi[~in_time]] = False
                if np.any(in_time):
                    gi = gi[in_time]; mfk = mfk[in_time]; cfk = cfk[in_time]; tr = t_ready[in_time]
                    slot = np.argmin(ret_m[gi], axis=1)
                    better = mfk > ret_m[gi, slot]
                    if np.any(better):
                        gi_b = gi[better]; sl_b = slot[better]
                        ret_m[gi_b, sl_b] = mfk[better]
                        ret_c[gi_b, sl_b] = cfk[better]
                        ret_t[gi_b, sl_b] = tr[better]

    return {
        "P_1000": float(np.mean(reached)),
        "t_cc": t_cc,
        "N_bh_init": N_bh_init,
        "mean_attempts": float(np.mean(n_att)),
    }

# =============================================================================
# 6. Threshold Finders & Backward Birth Reconstruction
# =============================================================================
def find_v0_50_fixed_M(M_cl0=1.0e7, **kwargs):
    def eval_p(v0):
        r_h0 = G_PC_KMS2_MSUN * M_cl0 / (v0 * v0)
        return predict_nsc_analytic(M_cl0, r_h0, **kwargs)["P_1000"]
    lo, hi = 60.0, 1200.0
    if eval_p(hi) < 0.5:
        return float("nan")
    if eval_p(lo) >= 0.5:
        return lo
    for _ in range(15):
        mid = 0.5 * (lo + hi)
        if eval_p(mid) < 0.5: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)

def find_v0_window(rho_h0=3.0e5, **kwargs):
    c_r = math.sqrt(3.0 / (8.0 * math.pi * G_PC_KMS2_MSUN * rho_h0))
    def eval_p(v0):
        r_h0 = c_r * v0
        M_cl0 = (v0 * v0 * r_h0) / G_PC_KMS2_MSUN
        return predict_nsc_analytic(M_cl0, r_h0, **kwargs)["P_1000"]
    v_scan = np.geomspace(80.0, 1200.0, 28)
    p_scan = np.array([eval_p(float(v)) for v in v_scan])
    imax = int(np.argmax(p_scan))
    p_peak = float(p_scan[imax])
    if p_peak < 0.5:
        return float("nan"), float("nan"), p_peak
    lo_idx = np.where(p_scan[:imax+1] < 0.5)[0]
    if len(lo_idx) == 0:
        v_low = float(v_scan[0])
    else:
        lo, hi = float(v_scan[lo_idx[-1]]), float(v_scan[lo_idx[-1]+1])
        for _ in range(12):
            mid = 0.5*(lo+hi)
            if eval_p(mid) < 0.5: lo = mid
            else: hi = mid
        v_low = 0.5*(lo+hi)
    hi_idx = np.where(p_scan[imax:] < 0.5)[0]
    if len(hi_idx) == 0:
        v_high = float("inf")
    else:
        j = imax + int(hi_idx[0])
        lo, hi = float(v_scan[j-1]), float(v_scan[j])
        for _ in range(12):
            mid = 0.5*(lo+hi)
            if eval_p(mid) >= 0.5: lo = mid
            else: hi = mid
        v_high = 0.5*(lo+hi)
    return v_low, v_high, p_peak

def backward_evolve_birth(M_now, r_h_now, t_age=10000.0, nu_se=0.07, zeta=0.1,
                          f_cc=0.2, r_h_floor=0.2, include_henon=True):
    mu_end = float(mu_mass_frac(t_age, 0.0, 0.0, nu_se=nu_se, evol_mode="henon_se_gas"))
    M_cl0 = M_now / mu_end
    if not include_henon:
        return M_cl0, max(r_h_floor, r_h_now * mu_end), False
    def forward_rh(r0):
        t_cc, tau_rh0 = solve_t_cc_analytic(M_cl0, r0, f_g0=0.0, f_cc=f_cc, nu_se=nu_se,
                                            evol_mode="henon_se_gas", t_max=t_age)
        if t_cc >= t_age:
            return r0 / mu_end
        I_tot = float(int_mu_dt(t_age, 0.0, 0.0, nu_se=nu_se, evol_mode="henon_se_gas"))
        I_cc  = float(int_mu_dt(t_cc,  0.0, 0.0, nu_se=nu_se, evol_mode="henon_se_gas"))
        y_end = (1.0 + (1.5 * zeta / tau_rh0) * max(0.0, I_tot - I_cc))**(2.0/3.0)
        return (r0 / mu_end) * y_end
    if forward_rh(r_h_floor) >= r_h_now:
        return M_cl0, r_h_floor, True
    lo, hi = r_h_floor, r_h_now * mu_end * 1.01
    for _ in range(36):
        mid = 0.5*(lo+hi)
        if forward_rh(mid) < r_h_now: lo = mid
        else: hi = mid
    return M_cl0, 0.5*(lo+hi), False

# =============================================================================
# 7. Verified Observational NSC Catalogs (Embedded, Zero Network)
# =============================================================================
# Verified observational NSC catalogs parsed directly from:
#   - Neumayer, Seth & Boeker (2020), A&ARv 28, 4 (arXiv:2001.03626) & github.com/anilseth/nsc_review
#     (Erwin & Gadotti 2012; Nguyen+ 2018; Cote+ 2006 + Spengler+ 2017 ACSVCS; Georgiev+ 2016 g16good)
#   - Georgiev, Boeker, Leigh, Luetzgendorf & Neumayer (2016), MNRAS 457, 2122 (arXiv:1601.02613, Table 1)
# Format: (name, M_nsc_Msun, r_eff_pc, morph_code['E'/'L'], source)
NEUMAYER2020_DEDUP = [
    ('Milky Way', 3.019952e+07, 4.2000, 'L', 'E12'),
    ('M31', 3.467369e+07, 12.0000, 'L', 'E12'),
    ('M33', 1.737801e+06, 1.7200, 'L', 'E12'),
    ('IC342', 1.122018e+07, 1.3800, 'L', 'E12'),
    ('NGC300', 9.549926e+05, 2.9900, 'L', 'E12'),
    ('NGC404', 1.096478e+07, 15.0000, 'E', 'E12'),
    ('NGC428', 3.235937e+06, 3.3600, 'L', 'E12'),
    ('NGC1042', 3.235937e+06, 1.9400, 'L', 'E12'),
    ('NGC1493', 2.398833e+06, 2.6000, 'L', 'E12'),
    ('NGC1705', 8.128305e+04, 0.9000, 'E', 'E12'),
    ('NGC2139', 8.317638e+05, 7.3000, 'L', 'E12'),
    ('NGC3423', 3.388442e+06, 4.1800, 'L', 'E12'),
    ('NGC3621', 1.000000e+07, 6.8800, 'L', 'E12'),
    ('NGC5457', 8.128305e+06, 6.8000, 'L', 'E12'),
    ('NGC6946', 7.585776e+07, 16.3000, 'L', 'E12'),
    ('NGC7418', 6.025596e+07, 5.6100, 'L', 'E12'),
    ('NGC7424', 1.230269e+06, 4.9300, 'L', 'E12'),
    ('NGC7793', 9.120108e+06, 8.2800, 'L', 'E12'),
    ('NGC1325', 1.202264e+07, 8.5500, 'L', 'E12'),
    ('NGC1385', 2.454709e+06, 3.5100, 'L', 'E12'),
    ('NGC2552', 5.888437e+05, 2.4900, 'L', 'E12'),
    ('NGC3177', 1.412538e+08, 8.5500, 'L', 'E12'),
    ('NGC3277', 2.187762e+08, 15.5600, 'L', 'E12'),
    ('NGC3455', 5.623413e+06, 3.1800, 'L', 'E12'),
    ('NGC4030', 9.772372e+07, 8.9400, 'L', 'E12'),
    ('NGC4411B', 3.388442e+06, 5.5900, 'L', 'E12'),
    ('NGC4701', 3.388442e+06, 2.3000, 'L', 'E12'),
    ('NGC4775', 3.981072e+07, 6.3700, 'L', 'E12'),
    ('NGC5377', 4.265795e+08, 24.8000, 'L', 'E12'),
    ('NGC5585', 7.413102e+05, 2.6600, 'L', 'E12'),
    ('NGC5806', 1.288250e+08, 20.3600, 'L', 'E12'),
    ('NGC7421', 7.413102e+06, 12.3000, 'L', 'E12'),
    ('NGC7690', 9.549926e+07, 14.5900, 'L', 'E12'),
    ('M32', 1.621810e+07, 4.4000, 'E', 'N18'),
    ('NGC205', 1.995262e+06, 1.3000, 'E', 'N18'),
    ('NGC5102', 7.244360e+07, 26.3000, 'E', 'N18'),
    ('NGC5206', 1.548817e+07, 8.1000, 'E', 'N18'),
    ('VCC33/IC3032', 3.630781e+05, 2.6400, 'E', 'ACSVCS'),
    ('VCC140/IC3065', 3.630781e+05, 2.4000, 'E', 'ACSVCS'),
    ('VCC200/XX', 2.818383e+05, 4.2400, 'E', 'ACSVCS'),
    ('VCC230/IC3101', 2.630268e+06, 3.0400, 'E', 'ACSVCS'),
    ('VCC538/NGC4309', 2.238721e+06, 2.6400, 'E', 'ACSVCS'),
    ('VCC698/NGC4352', 4.786301e+06, 3.2800, 'E', 'ACSVCS'),
    ('VCC784/NGC4379', 4.786301e+07, 12.8800, 'E', 'ACSVCS'),
    ('VCC828/NGC4387', 3.467369e+07, 16.6400, 'E', 'ACSVCS'),
    ('VCC856/IC3328', 5.888437e+06, 13.0400, 'E', 'ACSVCS'),
    ('VCC1075/IC3383', 9.772372e+05, 3.2000, 'E', 'ACSVCS'),
    ('VCC1087/IC3381', 6.760830e+06, 2.1600, 'E', 'ACSVCS'),
    ('VCC1146/NGC4458', 1.047129e+08, 62.4000, 'E', 'ACSVCS'),
    ('VCC1192/NGC4467', 2.041738e+07, 9.6000, 'E', 'ACSVCS'),
    ('VCC1242/NGC4474', 1.000000e+08, 2.8000, 'E', 'ACSVCS'),
    ('VCC1261/NGC4482', 4.570882e+06, 3.2800, 'E', 'ACSVCS'),
    ('VCC1283/NGC4479', 1.000000e+07, 4.2400, 'E', 'ACSVCS'),
    ('VCC1355/IC3442', 1.202264e+06, 3.4400, 'E', 'ACSVCS'),
    ('VCC1407/IC3461', 1.949845e+06, 11.6000, 'E', 'ACSVCS'),
    ('VCC1422/IC3468', 5.495409e+06, 3.0400, 'E', 'ACSVCS'),
    ('VCC1431/IC3470', 4.265795e+06, 19.0400, 'E', 'ACSVCS'),
    ('VCC1440/I798', 3.019952e+06, 5.0400, 'E', 'ACSVCS'),
    ('VCC1489/IC3490', 2.570396e+05, 4.0800, 'E', 'ACSVCS'),
    ('VCC1545/IC3509', 9.549926e+05, 4.0000, 'E', 'ACSVCS'),
    ('VCC1619/NGC4550', 3.981072e+07, 25.8400, 'E', 'ACSVCS'),
    ('VCC1630/NGC4551', 4.466836e+07, 40.0800, 'E', 'ACSVCS'),
    ('VCC1826/IC3633', 3.890451e+06, 1.9200, 'E', 'ACSVCS'),
    ('VCC1828/IC3635', 8.317638e+05, 4.8000, 'E', 'ACSVCS'),
    ('VCC1861/IC3652', 3.235937e+06, 10.9600, 'E', 'ACSVCS'),
    ('VCC1871/IC3653', 1.047129e+07, 10.0000, 'E', 'ACSVCS'),
    ('VCC1883/NGC4612', 8.912509e+06, 1.9200, 'E', 'ACSVCS'),
    ('VCC1910/I809', 5.623413e+06, 3.0400, 'E', 'ACSVCS'),
    ('VCC2019/IC3735', 3.715352e+06, 2.9600, 'E', 'ACSVCS'),
    ('VCC2050/IC3779', 3.019952e+05, 5.8400, 'E', 'ACSVCS'),
    ('DDO078', 1.921000e+05, 3.7000, 'L', 'G16'),
    ('IC0239', 1.230800e+06, 2.6000, 'L', 'G16'),
    ('IC2056', 3.477060e+07, 16.1000, 'L', 'G16'),
    ('IC5332', 1.800000e+05, 2.2000, 'L', 'G16'),
    ('M074', 1.128370e+07, 3.6000, 'L', 'G16'),
    ('{\\tiny MCG-3-13-63}', 5.717600e+06, 6.8000, 'L', 'G16'),
    ('NGC0864', 7.246310e+07, 2.7000, 'L', 'G16'),
    ('NGC1003', 6.713700e+06, 4.7000, 'L', 'G16'),
    ('NGC1258', 5.930700e+06, 3.3000, 'L', 'G16'),
    ('NGC1326A', 1.347000e+05, 4.3000, 'L', 'G16'),
    ('NGC1406', 3.020770e+07, 5.8000, 'L', 'G16'),
    ('NGC1559', 4.567400e+06, 1.5000, 'L', 'G16'),
    ('NGC1566', 1.487965e+08, 2.3000, 'L', 'G16'),
    ('NGC1809', 2.019400e+06, 4.4000, 'L', 'G16'),
    ('NGC2207', 1.104682e+08, 42.4000, 'L', 'G16'),
    ('NGC2500', 1.361900e+06, 4.9000, 'L', 'G16'),
    ('NGC2835', 4.070000e+06, 3.4000, 'L', 'G16'),
    ('NGC2903', 9.665200e+06, 4.3000, 'L', 'G16'),
    ('NGC2997', 1.417987e+08, 9.4000, 'L', 'G16'),
    ('NGC3319', 1.633900e+06, 4.7000, 'L', 'G16'),
    ('NGC3338', 2.444074e+08, 14.4000, 'L', 'G16'),
    ('NGC3359', 8.792600e+06, 6.9000, 'L', 'G16'),
    ('NGC3631', 2.515140e+07, 28.7000, 'L', 'G16'),
    ('NGC3666', 6.423240e+07, 9.6000, 'L', 'G16'),
    ('NGC3756', 3.867770e+07, 2.6000, 'L', 'G16'),
    ('NGC3782', 3.841000e+05, 6.0000, 'L', 'G16'),
    ('NGC3913', 1.289500e+06, 24.8000, 'L', 'G16'),
    ('NGC4041', 4.618780e+07, 19.2000, 'L', 'G16'),
    ('NGC4237', 1.324250e+07, 6.5000, 'L', 'G16'),
    ('NGC4254', 2.916020e+07, 7.6000, 'L', 'G16'),
    ('NGC4559', 1.791500e+06, 1.3000, 'L', 'G16'),
    ('NGC4571', 8.243600e+06, 2.3000, 'L', 'G16'),
    ('NGC4618', 2.682600e+06, 4.2000, 'L', 'G16'),
    ('NGC4635', 6.175300e+06, 4.3000, 'L', 'G16'),
    ('NGC4639', 1.122410e+07, 10.3000, 'L', 'G16'),
    ('NGC4651', 6.506090e+08, 29.4000, 'L', 'G16'),
    ('NGC4656', 1.449400e+06, 2.0000, 'L', 'G16'),
    ('NGC4790', 1.014265e+08, 5.0000, 'L', 'G16'),
    ('NGC5068', 5.311000e+05, 4.9000, 'L', 'G16'),
    ('NGC5112', 1.309800e+06, 6.6000, 'L', 'G16'),
    ('NGC5334', 7.089600e+06, 11.9000, 'L', 'G16'),
    ('NGC5474', 1.375000e+05, 3.9000, 'L', 'G16'),
    ('NGC5530', 5.114400e+06, 2.6000, 'L', 'G16'),
    ('NGC5556', 1.593800e+06, 2.3000, 'L', 'G16'),
    ('NGC5668', 3.777600e+06, 2.9000, 'L', 'G16'),
    ('UGC03574', 4.102700e+06, 3.9000, 'L', 'G16'),
    ('UGC05428', 6.840000e+04, 2.5000, 'L', 'G16'),
    ('UGC05889', 1.224900e+06, 1.0000, 'L', 'G16'),
    ('UGC08041', 5.460300e+06, 10.3000, 'L', 'G16'),
    ('UGC11583', 2.559900e+06, 1.1000, 'L', 'G16'),
]

# Full Georgiev+ 2016 late-type NSC photometric catalog (N=227 with valid mass & r_eff):
# Format: (M_nsc_Msun, r_eff_pc)
GEORGIEV2016_ALL = [
    (1.92100e+05, 3.700), (2.42780e+07, 7.700), (8.34000e+04, 1.800), (7.13000e+04, 1.800),
    (4.58400e+05, 2.200), (9.68300e+05, 3.100), (9.67000e+04, 4.600), (6.10900e+05, 3.700),
    (1.86210e+06, 4.300), (8.81500e+05, 2.700), (1.48400e+05, 0.500), (1.21900e+06, 2.100),
    (5.51100e+05, 8.300), (8.05360e+06, 6.200), (2.32300e+05, 1.600), (1.24760e+06, 2.300),
    (1.09950e+06, 2.600), (5.17600e+05, 1.500), (7.27770e+06, 38.900), (2.06060e+06, 4.800),
    (8.27900e+05, 3.800), (1.23080e+06, 2.600), (4.03394e+07, 16.300), (6.28050e+06, 3.500),
    (2.21800e+05, 16.400), (3.47706e+07, 16.100), (4.70000e+05, 1.900), (2.50030e+06, 7.200),
    (2.28030e+06, 5.400), (2.48810e+06, 0.800), (9.59400e+05, 5.200), (1.80000e+05, 2.200),
    (9.72950e+06, 4.200), (1.12837e+07, 3.600), (7.65800e+05, 0.900), (1.30463e+07, 2.500),
    (1.69080e+06, 0.400), (9.37800e+05, 4.400), (9.77200e+05, 2.500), (2.50530e+06, 2.900),
    (5.71760e+06, 6.800), (4.53000e+05, 5.400), (1.38670e+06, 1.000), (2.42780e+06, 1.300),
    (7.53700e+05, 1.900), (1.72700e+05, 5.000), (6.69900e+05, 1.300), (2.58230e+06, 1.200),
    (1.94630e+06, 1.300), (6.56500e+05, 4.100), (2.01940e+06, 2.100), (7.24631e+07, 2.700),
    (2.15380e+06, 7.400), (6.71370e+06, 4.700), (2.12820e+06, 1.300), (5.15747e+07, 1.700),
    (3.38230e+06, 0.500), (7.04800e+05, 1.300), (7.98070e+06, 1.900), (5.93070e+06, 3.300),
    (1.87930e+06, 13.900), (2.41736e+07, 3.900), (3.35730e+06, 3.500), (1.34700e+05, 4.300),
    (2.07590e+06, 0.400), (3.02077e+07, 5.800), (5.67500e+05, 1.600), (1.03090e+06, 0.600),
    (3.54170e+06, 3.600), (4.89900e+05, 4.600), (1.64472e+07, 0.100), (2.23900e+05, 3.400),
    (4.56740e+06, 1.500), (1.48796e+08, 2.300), (1.68326e+07, 1.000), (1.13240e+06, 3.300),
    (6.66950e+06, 2.600), (2.01940e+06, 4.400), (7.38100e+06, 1.100), (4.18790e+06, 11.900),
    (2.74253e+07, 14.800), (1.10468e+08, 42.400), (9.05400e+05, 5.100), (1.50960e+08, 20.500),
    (4.03640e+06, 3.200), (1.36190e+06, 4.900), (4.76400e+05, 1.000), (2.66200e+06, 1.000),
    (1.72980e+06, 2.100), (3.68120e+06, 4.900), (3.81250e+06, 2.500), (7.13200e+06, 1.900),
    (4.07000e+06, 3.400), (9.66520e+06, 4.300), (1.41799e+08, 9.400), (2.13022e+07, 10.200),
    (3.61400e+06, 11.300), (1.62178e+07, 8.400), (4.28700e+05, 1.500), (1.63390e+06, 4.700),
    (2.44407e+08, 14.400), (6.15478e+07, 16.500), (2.31850e+06, 1.100), (8.79260e+06, 6.900),
    (1.94110e+06, 2.200), (3.75100e+06, 1.400), (6.39720e+06, 2.200), (6.57650e+06, 1.800),
    (2.51514e+07, 28.700), (6.42324e+07, 9.600), (3.86777e+07, 2.600), (3.84100e+05, 6.000),
    (3.02800e+05, 1.500), (1.28950e+06, 24.800), (6.19320e+06, 1.600), (2.66244e+08, 8.500),
    (4.61878e+07, 19.200), (2.54680e+06, 2.500), (1.10150e+06, 2.800), (1.43600e+05, 0.900),
    (4.97980e+06, 12.300), (1.02330e+06, 1.500), (1.32425e+07, 6.500), (5.03500e+05, 2.200),
    (2.91602e+07, 7.600), (3.06190e+06, 1.700), (1.79150e+06, 0.900), (4.74700e+05, 2.400),
    (2.26720e+06, 1.500), (3.06200e+05, 4.600), (3.57450e+06, 4.800), (1.23449e+08, 26.500),
    (7.83420e+06, 5.500), (8.41810e+06, 1.100), (9.95400e+05, 4.300), (1.68310e+06, 0.700),
    (1.36140e+06, 3.200), (7.09760e+06, 3.900), (7.01400e+05, 2.300), (1.32430e+06, 11.800),
    (1.32650e+06, 0.900), (9.64000e+05, 4.100), (1.51780e+06, 3.200), (1.79150e+06, 1.300),
    (4.38523e+07, 2.100), (8.24360e+06, 2.300), (6.33900e+05, 1.100), (2.27620e+06, 0.300),
    (1.76190e+06, 3.400), (2.68260e+06, 4.200), (2.65600e+06, 8.900), (6.33900e+05, 5.600),
    (2.45000e+04, 1.500), (6.17530e+06, 4.300), (1.12241e+07, 10.300), (6.50609e+08, 29.400),
    (1.44940e+06, 2.000), (2.69150e+06, 1.000), (3.99220e+07, 2.400), (4.28640e+06, 1.900),
    (1.67963e+07, 2.200), (1.49280e+06, 4.900), (1.01426e+08, 5.000), (2.89730e+06, 2.500),
    (1.37400e+05, 2.700), (1.72668e+07, 3.100), (1.71090e+06, 2.500), (1.37402e+07, 12.100),
    (1.04230e+07, 8.300), (5.31100e+05, 4.900), (1.30980e+06, 6.600), (2.27000e+05, 0.400),
    (5.87400e+05, 0.400), (1.63247e+07, 20.600), (7.08960e+06, 11.900), (1.07780e+06, 1.100),
    (4.89771e+07, 8.600), (1.37500e+05, 3.900), (5.11440e+06, 2.600), (1.59380e+06, 2.300),
    (1.77890e+06, 9.100), (7.74800e+05, 1.500), (3.77760e+06, 2.900), (4.54200e+05, 4.500),
    (9.14600e+05, 5.600), (7.74800e+05, 2.800), (3.63300e+06, 2.400), (6.45640e+06, 15.600),
    (1.26471e+07, 15.900), (3.99220e+06, 2.000), (9.77200e+05, 3.300), (7.25900e+06, 1.300),
    (3.02520e+06, 1.100), (6.95010e+06, 13.600), (5.12850e+06, 4.200), (1.74579e+07, 13.600),
    (1.00280e+06, 6.800), (4.54980e+06, 3.600), (1.13035e+07, 5.900), (1.15140e+06, 1.400),
    (1.28590e+06, 3.100), (5.17700e+05, 1.800), (4.10270e+06, 3.900), (3.23000e+04, 1.800),
    (5.99000e+04, 0.400), (1.09950e+06, 5.500), (4.18000e+04, 1.400), (1.33400e+05, 3.000),
    (1.12570e+06, 2.400), (8.18900e+05, 1.400), (8.73400e+05, 9.900), (6.84000e+04, 2.500),
    (2.13200e+05, 0.300), (1.22490e+06, 1.000), (1.47640e+06, 2.900), (1.13000e+05, 1.900),
    (6.02400e+05, 1.500), (4.34500e+05, 6.600), (5.46030e+06, 10.300), (1.06170e+06, 9.900),
    (2.36160e+06, 11.200), (1.73862e+07, 0.800), (2.55990e+06, 1.100), (7.67700e+05, 3.200),
    (7.46800e+05, 5.600), (3.92640e+06, 34.500), (8.98000e+04, 1.400),
]


# =============================================================================
# 8. Main Verification Suite
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 80)
    print("PC-008581 VERIFICATION SUITE: SURVIVAL OF REPEATED BH MERGERS IN NSCs")
    print("=" * 80)

    # --- SECTION 1: Structural Potential Homogenization ---
    print("\n[1] STRUCTURAL POTENTIAL HOMOGENIZATION (kappa_Phi = v_esc / sqrt(G M / r_h))")
    for k, val in KAPPA_PHI.items():
        print(f"  {k:18s}: kappa_Phi = {val:.4f}  (v_esc at 1e5 Msun, 1 pc = {val*V0_REF_KMS:5.2f} km/s)")
    phys_k = [KAPPA_PHI[k] for k in ["plummer_central", "king_W7", "stone_ostriker"]]
    spread_phys = max(phys_k) / min(phys_k)
    spread_lit  = KAPPA_PHI["atallah_dp_005"] / KAPPA_PHI["plummer_virial"]
    print(f"  Physical central potentials spread: {spread_phys:.3f}x  |  Full literature spread: {spread_lit:.3f}x (compactness ratio {spread_lit**2:.2f}x)")
    assert 1.10 < spread_phys < 1.14
    assert 2.18 < spread_lit < 2.25

    # --- SECTION 2: Exact Radial-Orbit Dynamical Friction Law ---
    print("\n[2] RADIAL-ORBIT CHANDRASEKHAR DYNAMICAL FRICTION LAW F_DF(u)")
    print(f"  Closed-form asymptotic constant C_DF_inf = {C_DF_INF:.4f}")
    for u in [0.3, 0.5, 0.7, 0.85, 0.90, 0.95, 0.98, 0.99]:
        fr = float(F_df_dimensionless(u, "radial_df"))
        fa = float(F_df_dimensionless(u, "antonini_circ"))
        print(f"  u={u:.2f}: F_radial={fr:7.3f}, F_antonini_circ={fa:8.3f}, ratio(circ/rad)={fa/fr:6.2f}x")
    assert abs(C_DF_INF - 9.2361) < 0.01
    assert float(F_df_dimensionless(0.5, "antonini_circ")) / float(F_df_dimensionless(0.5, "radial_df")) < 0.2
    assert float(F_df_dimensionless(0.99, "antonini_circ")) / float(F_df_dimensionless(0.99, "radial_df")) > 15.0

    # --- SECTION 3: Literature Remnant Benchmarks (Zevin & Holz 2022 + HLZ Index-Inversion Diagnostic) ---
    print("\n[3] REMNANT & RECOIL BENCHMARKS (Zevin & Holz 2022 + HLZ Index-Inversion Diagnostic)")
    rng_b = np.random.default_rng(101)
    zh_results = {}
    for vesc in [300, 500, 1000]:
        n_zh = 20000; a1 = -1.3
        m = (5.0**a1 + rng_b.uniform(0, 1, n_zh)*(45.0**a1 - 5.0**a1))**(1.0/a1)
        chi = np.zeros(n_zh); alive = np.ones(n_zh, dtype=bool)
        for _ in range(14):
            act = alive & (m < 1000.0); na = int(np.sum(act))
            if na == 0: break
            m2 = (5.0**a1 + rng_b.uniform(0, 1, na)*(45.0**a1 - 5.0**a1))**(1.0/a1)
            m1 = m[act]; c1 = chi[act]; c2 = np.zeros(na)
            sw = m2 > m1
            m1i = np.where(sw, m2, m1); m2i = np.where(sw, m1, m2)
            c1i = np.where(sw, c2, c1); c2i = np.where(sw, c1, c2)
            v1 = _iso_vec(c1i, rng_b); v2 = _iso_vec(c2i, rng_b)
            vk = _kick_vec(m1i, m2i, v1, v2, rng_b, "HLZ")
            mf, chif = _mass_spin_vec(m1i, m2i, v1, v2)
            kept = vk <= vesc; idx = np.where(act)[0]
            alive[idx[~kept]] = False; m[idx[kept]] = mf[kept]; chi[idx[kept]] = chif[kept]
        zh_results[vesc] = float(np.mean(alive))
    print(f"  Zevin & Holz (2022) nG+1G IMF benchmark (published: 2%, 13%, 59%):")
    print(f"    Our HLZ: v=300->{zh_results[300]*100:.1f}%, v=500->{zh_results[500]*100:.1f}%, v=1000->{zh_results[1000]*100:.1f}%")
    assert abs(zh_results[300] - 0.02) < 0.01
    assert abs(zh_results[500] - 0.13) < 0.02
    assert abs(zh_results[1000] - 0.59) < 0.03

    # Index-inversion diagnostic vs Islam & Wadekar (2025) Fig. 7 (q=5, 10, 15; chi1=0.6, chi2=0.9)
    rng_i = np.random.default_rng(1)
    print("  HLZ index-inversion check at (chi1=0.6, chi2=0.9) vs 2511.11536 Fig. 7:")
    for q_inv, fig7_max in [(5, 2100.0), (10, 960.0), (15, 532.0)]:
        n_q = 100000
        m1_a = np.full(n_q, float(q_inv)); m2_a = np.ones(n_q)
        c1_a = _iso_vec(np.full(n_q, 0.6), rng_i); c2_a = _iso_vec(np.full(n_q, 0.9), rng_i)
        vk_std = _kick_vec(m1_a, m2_a, c1_a, c2_a, rng_i, "HLZ")
        vk_inv = _kick_vec(m1_a, m2_a, c1_a, c2_a, rng_i, "HLZ_inverted")
        vk_gwm = _kick_vec(m1_a, m2_a, c1_a, c2_a, rng_i, "gwModel_proxy")
        print(f"    q_inv={q_inv:2d}: std_HLZ max={vk_std.max():6.1f} | inv_HLZ max={vk_inv.max():6.1f} (Fig.7 ~{fig7_max:.0f}) | gwModel_proxy max={vk_gwm.max():6.1f} km/s")
        assert abs(vk_inv.max() - fig7_max) / fig7_max < 0.04

    # Single-seed spin-ratio amplification under literal index-inversion (v_esc = 300 km/s)
    lib_std_0  = get_chain_library(Z=0.002, spin_mode="zero",     pairing="sum4", recoil_mode="HLZ_noCross",  n_mc=25000)
    lib_std_08 = get_chain_library(Z=0.002, spin_mode="high_0.8", pairing="sum4", recoil_mode="HLZ_noCross",  n_mc=25000)
    lib_inv_0  = get_chain_library(Z=0.002, spin_mode="zero",     pairing="sum4", recoil_mode="HLZ_inverted_noCross", n_mc=25000)
    lib_inv_08 = get_chain_library(Z=0.002, spin_mode="high_0.8", pairing="sum4", recoil_mode="HLZ_inverted_noCross", n_mc=25000)
    p_s0  = float(np.interp(300.0, lib_std_0["v_grid"],  lib_std_0["p_grid"]))
    p_s08 = float(np.interp(300.0, lib_std_08["v_grid"], lib_std_08["p_grid"]))
    p_i0  = float(np.interp(300.0, lib_inv_0["v_grid"],  lib_inv_0["p_grid"]))
    p_i08 = float(np.interp(300.0, lib_inv_08["v_grid"], lib_inv_08["p_grid"]))
    rat_std = p_s0 / max(1e-6, p_s08)
    rat_inv = p_i0 / max(1e-6, p_i08)
    print(f"  Single-seed p(300 km/s) spin ratio p(0)/p(0.8):")
    print(f"    Consistent HLZ_noCross: {p_s0:.4f} / {p_s08:.4f} = {rat_std:.1f}x")
    print(f"    Index-inverted literal: {p_i0:.4f} / {p_i08:.4f} = {rat_inv:.0f}x  (artificial inflation > {rat_inv/rat_std:.0f}x!)")
    assert 4.0 < rat_std < 9.0
    assert rat_inv > 1000.0

    # --- SECTION 4: Weibull Single-Seed Survival Law & Multi-Trial Compression ---
    print("\n[4] CLOSED-FORM WEIBULL SINGLE-SEED LAW p_seed(v) = exp(-(v_s/v)^gamma)")
    weibull_params = {}
    for sp in ["zero", "low_0.1", "med_0.5", "unif_1.0", "high_0.8"]:
        lib = get_chain_library(Z=0.002, spin_mode=sp, pairing="sum4", recoil_mode="HLZ", n_mc=25000)
        vg, pg = lib["v_grid"], lib["p_grid"]
        mask = (vg >= 120.0) & (vg <= 1400.0)
        sol = optimize.least_squares(lambda pr: np.exp(-(pr[0]/vg[mask])**pr[1]) - pg[mask],
                                     [650.0, 2.0], bounds=([100.0, 0.3], [3000.0, 8.0]))
        vs, gam = float(sol.x[0]), float(sol.x[1])
        mae_w = float(np.mean(np.abs(np.exp(-(vs/vg[mask])**gam) - pg[mask])))
        v600 = vs / (math.log(600.0 / math.log(2.0)))**(1.0 / gam)
        weibull_params[sp] = (vs, gam, mae_w, v600)
        print(f"  {sp:8s}: v_s={vs:6.1f} km/s, gamma={gam:.3f} (MAE={mae_w:.4f}) -> v_eff,50(N_eff=600) = {v600:5.1f} km/s")
        assert mae_w < 0.03
    spin_comp = weibull_params["high_0.8"][3] / weibull_params["low_0.1"][3]
    print(f"  Analytic multi-trial spin shift at N_eff=600: {spin_comp:.2f}x (vs v_s ratio {weibull_params['high_0.8'][0]/weibull_params['low_0.1'][0]:.2f}x)")
    assert 1.15 < spin_comp < 1.30

    # --- SECTION 5: Validation of Analytic Unification Theory vs Full Event-Driven Evolving-Cluster MC ---
    print("\n[5] VALIDATION: ANALYTIC UNIFICATION THEORY vs FULL EVOLVING-CLUSTER MC (37 DIVERSE CLUSTERS)")
    errs_all = []
    # 5a. Dry spin grid (24 clusters)
    for sp in ["zero", "low_0.1", "unif_1.0", "high_0.8"]:
        row = []
        for vt in [200, 250, 300, 350, 400, 450]:
            rho = 3.0e5
            M0 = 1e5 * (vt / (50.0 * (rho/1e5)**(1.0/6.0)))**3
            r0 = (3.0 * M0 / (8.0 * math.pi * rho))**(1.0/3.0)
            an = predict_nsc_analytic(M0, r0, f_g0=0.0, Z=0.002, spin_mode=sp, t_avail=13000.0)
            mc = simulate_cluster_vec(M0, r0, f_g0=0.0, Z=0.002, spin_mode=sp, t_avail=13000.0,
                                      n_realizations=300, seed=100+vt)
            errs_all.append(abs(an["P_1000"] - mc["P_1000"]))
            row.append(f"{vt}:{mc['P_1000']:.2f}/{an['P_1000']:.2f}")
        print(f"  Dry {sp:8s} (MC/An): " + "  ".join(row))
    # 5b. Gas expulsion & Eddington accretion sweep (8 clusters)
    gas_mc = {}
    for tau_ge in [3.0, 10.0, 100.0, 500.0]:
        for fedd in [0.0, 1.0]:
            an = predict_nsc_analytic(2e7, 1.0, f_g0=0.5, tau_ge=tau_ge, spin_mode="low_0.1", t_avail=10000.0, f_edd=fedd)
            mc = simulate_cluster_vec(2e7, 1.0, f_g0=0.5, tau_ge=tau_ge, spin_mode="low_0.1", t_avail=10000.0, f_edd=fedd,
                                      n_realizations=300, seed=9)
            errs_all.append(abs(an["P_1000"] - mc["P_1000"]))
            gas_mc[(tau_ge, fedd)] = (mc["P_1000"], an["P_1000"], an["T_gas"])
            print(f"  Gas tau_ge={tau_ge:5.1f} fEdd={fedd:.0f} (T_gas={an['T_gas']:.2f}): MC={mc['P_1000']:.3f}  An={an['P_1000']:.3f}")
    # 5c. Low-density stalling boundary (5 clusters)
    for rh in [0.5, 1.0, 2.0, 3.0, 5.0]:
        an = predict_nsc_analytic(3e7, rh, f_g0=0.0, spin_mode="low_0.1", t_avail=10000.0)
        mc = simulate_cluster_vec(3e7, rh, f_g0=0.0, spin_mode="low_0.1", t_avail=10000.0, n_realizations=300, seed=55)
        errs_all.append(abs(an["P_1000"] - mc["P_1000"]))
        print(f"  Stall M=3e7 r_h={rh:3.1f} pc: MC={mc['P_1000']:.3f}  An={an['P_1000']:.3f} (G_heat={an['G_heat']:.2f}, t_cc={an['t_cc']:.0f} Myr)")
    mae_total = float(np.mean(errs_all))
    print(f"  --> OVERALL MAE (37 diverse clusters, 11,100 full evolving MC realizations): {mae_total:.4f}")
    assert mae_total < 0.05
    # Verify gas bifurcation: fast expulsion suppresses, slow retention + accretion restores
    assert gas_mc[(10.0, 0.0)][0] < 0.05 and gas_mc[(500.0, 1.0)][0] > 0.90

    # Direct single-seed vs full-reservoir MC contrast at identical cluster (M=1e7, r_h=0.8 pc)
    print("\n  Single-seed vs Full-reservoir MC contrast at M=1e7 Msun, r_h=0.8 pc:")
    for sp in ["zero", "low_0.1", "high_0.8"]:
        r1 = simulate_cluster_vec(1e7, 0.8, spin_mode=sp, t_avail=10000.0, single_seed=True,  n_realizations=500, seed=7)
        rN = simulate_cluster_vec(1e7, 0.8, spin_mode=sp, t_avail=10000.0, single_seed=False, n_realizations=300, seed=7)
        print(f"    {sp:8s}: Single-seed P={r1['P_1000']:.3f} | Full-reservoir P={rN['P_1000']:.3f} (mean_att={rN['mean_attempts']:.0f})")
        if sp == "high_0.8":
            assert r1["P_1000"] < 0.01 and rN["P_1000"] > 0.50

    # --- SECTION 6: Runaway Wedge, Mass Scaling, Sensitivity Hierarchy & 108-Model Envelope ---
    print("\n[6] RUNAWAY WEDGE, MODELING SENSITIVITY HIERARCHY & 108-MODEL ENSEMBLE")
    base_kw = dict(f_g0=0.0, Z=0.002, t_avail=10000.0, potential="king_W7", recoil_mode="HLZ",
                   pairing="sum4", df_mode="radial_df", evol_mode="henon_se_gas")
    print("  6a. Runaway wedge in (v0, rho_h0) [km/s]:")
    for rho in [1e5, 3e5, 1e6, 3e6, 1e7, 1e8]:
        vl_lo, vh_lo, pk_lo = find_v0_window(rho_h0=rho, spin_mode="low_0.1", **base_kw)
        vl_hi, vh_hi, pk_hi = find_v0_window(rho_h0=rho, spin_mode="high_0.8", **base_kw)
        print(f"    rho_h0={rho:7.1e}: low_0.1 [{vl_lo:5.1f}, {vh_lo:6.1f}] (P_pk={pk_lo:.2f}) | high_0.8 [{vl_hi:5.1f}, {vh_hi:6.1f}] (ratio={vl_hi/vl_lo:.2f}x)")

    print("  6b. Mass scaling at 10 Gyr (M_cl0 = 3e5 .. 3e8 Msun):")
    for Mcl in [3e5, 1e6, 3e6, 1e7, 3e7, 1e8, 3e8]:
        v_lo = find_v0_50_fixed_M(M_cl0=Mcl, spin_mode="low_0.1", **base_kw)
        v_hi = find_v0_50_fixed_M(M_cl0=Mcl, spin_mode="high_0.8", **base_kw)
        r_lo = G_PC_KMS2_MSUN * Mcl / (v_lo**2) if not math.isnan(v_lo) else float("nan")
        print(f"    M_cl0={Mcl:7.1e}: v0_50(low)={v_lo:6.1f} km/s (r_h0={r_lo:4.2f} pc) | v0_50(hi0.8)={v_hi:6.1f} km/s (ratio={v_hi/v_lo:.2f}x)")

    baseM = dict(M_cl0=1e7, spin_mode="low_0.1", **base_kw)
    v_base = find_v0_50_fixed_M(**baseM)
    print(f"\n  6c. One-at-a-time modeling sensitivity at M_cl0=1e7 Msun (baseline v0_50 = {v_base:.1f} km/s):")
    sens_checks = [
        ("Central potentials (Plum/King/BH-DP/SO)", "potential", ["plummer_central", "king_W7", "breen_heggie_dp", "stone_ostriker"]),
        ("Virial 2*sigma_3D outlier",               "potential", ["plummer_virial"]),
        ("Recoil fits (HLZ / noCross / gwModel)",   "recoil_mode", ["HLZ", "HLZ_noCross", "gwModel_proxy"]),
        ("Birth spin (zero..high_0.8)",             "spin_mode", ["zero", "low_0.1", "med_0.5", "unif_1.0", "high_0.8"]),
        ("Pairing (sum4 / random / m2_6.7)",        "pairing", ["sum4", "random", "m2_6.7"]),
        ("DF return mode at 1e7 Msun",              "df_mode", ["instant", "fragione_fixed", "radial_df", "antonini_circ"]),
        ("Cluster evolution (static/Henon/Henon+SE)","evol_mode", ["static", "henon_only", "henon_se_gas"]),
        ("Metallicity Z (2e-4 / 2e-3 / 2e-2)",      "Z", [0.0002, 0.002, 0.02]),
        ("Single-seed N_eff=1 (low_0.1 / high_0.8)","single_spin", ["low_0.1", "high_0.8"]),
    ]
    for label, key, vals in sens_checks:
        out = []
        for val in vals:
            kw = dict(baseM)
            if key == "single_spin":
                kw["spin_mode"] = val; kw["single_seed"] = True
            else:
                kw[key] = val
            out.append(find_v0_50_fixed_M(**kw))
        s_vals = ", ".join(f"{v:.1f}" for v in out)
        fac = max(out)/min(out) if len(out) > 1 else out[0]/v_base
        print(f"    {label:42s}: [{s_vals}] km/s  (factor {fac:.2f}x)")

    # Massive-NSC DF sensitivity (M_cl0 = 1e8 Msun, 3 Gyr & 10 Gyr)
    print("\n  6d. Massive-NSC DF throttling (M_cl0 = 1e8 Msun):")
    for t_av in [3000.0, 10000.0]:
        vals_df = {}
        for dfm in ["instant", "fragione_fixed", "radial_df", "antonini_circ"]:
            v50 = find_v0_50_fixed_M(M_cl0=1e8, spin_mode="low_0.1", **{**base_kw, "t_avail": t_av, "df_mode": dfm})
            p25 = predict_nsc_analytic(1e8, 2.5, spin_mode="low_0.1", **{**base_kw, "t_avail": t_av, "df_mode": dfm})["P_1000"]
            vals_df[dfm] = (v50, p25)
        print(f"    t={t_av/1000:2.0f} Gyr: " + " | ".join(f"{k}:v50={v[0]:.1f},P(2.5pc)={v[1]:.2f}" for k, v in vals_df.items()))
        if t_av == 3000.0:
            assert vals_df["instant"][1] > 0.90 and vals_df["radial_df"][1] < 0.05

    # Full 108-model physical cross-prescription ensemble at M_cl0 = 1e7 Msun
    ens_all = []; ens_low = []
    for pot in ["plummer_central", "king_W7", "stone_ostriker"]:
        for rec in ["HLZ", "gwModel_proxy"]:
            for pair in ["sum4", "random"]:
                for dfm in ["radial_df", "antonini_circ", "instant"]:
                    for sp in ["low_0.1", "unif_1.0", "high_0.8"]:
                        v50 = find_v0_50_fixed_M(**dict(baseM, potential=pot, recoil_mode=rec, pairing=pair, df_mode=dfm, spin_mode=sp))
                        ens_all.append(v50)
                        if sp == "low_0.1":
                            ens_low.append(v50)
    ens_all = np.array(ens_all); ens_low = np.array(ens_low)
    print(f"\n  6e. 108-Model Physical Cross-Prescription Ensemble (M_cl0=1e7 Msun):")
    print(f"    All 108 models (spin 0.1..0.8): median={np.median(ens_all):.1f}, IQR=[{np.percentile(ens_all,25):.1f}, {np.percentile(ens_all,75):.1f}], "
          f"10-90%=[{np.percentile(ens_all,10):.1f}, {np.percentile(ens_all,90):.1f}], full=[{ens_all.min():.1f}, {ens_all.max():.1f}] km/s")
    print(f"    36 low-spin models (low_0.1):   median={np.median(ens_low):.1f}, IQR=[{np.percentile(ens_low,25):.1f}, {np.percentile(ens_low,75):.1f}], "
          f"full=[{ens_low.min():.1f}, {ens_low.max():.1f}] km/s")
    iqr_half_rel = 0.5 * (np.percentile(ens_all, 75) - np.percentile(ens_all, 25)) / np.median(ens_all)
    assert iqr_half_rel < 0.08  # Tight < 8% half-IQR robustness across all 108 physical models!

    # --- SECTION 7: Schechter Galaxy MF Bridge (Fragione+ 2022 vs Bright Catalogs) ---
    print("\n[7] SCHECHTER GALAXY MASS FUNCTION BRIDGE (Fragione+ 2022 vs Real NSC Catalogs)")
    rng_s = np.random.default_rng(77)
    logM_g = np.linspace(8.5, 11.5, 300); M_g = 10.0**logM_g; Mc = 10.0**11.14
    w_g = (M_g / Mc)**(1.0 - 1.43) * np.exp(-M_g / Mc); w_g /= w_g.sum()
    idx_g = rng_s.choice(len(M_g), size=1500, p=w_g)
    logM_nsc = 6.15 + 1.00 * (logM_g[idx_g] - 9.45) + rng_s.normal(0.0, 0.4, size=1500)
    logr_eff = math.log10(3.31) + 0.321 * (logM_nsc - 6.45) + rng_s.normal(0.0, 0.3, size=1500)
    M_s = 10.0**logM_nsc; r_s = (4.0/3.0)*(10.0**logr_eff)
    for lbl, kw in [
        ("Single-seed static (chi=0) [Fragione M1]",   dict(single_seed=True,  evol_mode="static",       spin_mode="zero",     df_mode="fragione_fixed", potential="stone_ostriker")),
        ("Single-seed evolving (chi=0) [Fragione M1E]",dict(single_seed=True,  evol_mode="henon_se_gas", spin_mode="zero",     df_mode="fragione_fixed", potential="stone_ostriker")),
        ("Single-seed static (chi=0.8) [Fragione M8]", dict(single_seed=True,  evol_mode="static",       spin_mode="high_0.8", df_mode="fragione_fixed", potential="stone_ostriker")),
        ("Full-reservoir evolving (low_0.1)",          dict(single_seed=False, evol_mode="henon_se_gas", spin_mode="low_0.1",  df_mode="radial_df",      potential="king_W7")),
        ("Full-reservoir evolving (high_0.8)",         dict(single_seed=False, evol_mode="henon_se_gas", spin_mode="high_0.8", df_mode="radial_df",      potential="king_W7")),
    ]:
        pm = float(np.mean([predict_nsc_analytic(float(m), float(r), f_g0=0.0, Z=0.002, t_avail=10000.0, **kw)["P_1000"]
                            for m, r in zip(M_s, r_s)]))
        print(f"  {lbl:46s}: {pm*100:6.3f}%  ({pm:.3e})")

    # --- SECTION 8: Real Observational Nuclear Star Clusters (Neumayer+ 2020 & Georgiev+ 2016) ---
    print("\n[8] REAL OBSERVATIONAL NUCLEAR STAR CLUSTERS (Neumayer+ 2020 N=120 & Georgiev+ 2016 N=227)")
    prescriptions = [
        ("opt",     dict(spin_mode="low_0.1",  recoil_mode="gwModel_proxy", potential="stone_ostriker",  df_mode="instant",       pairing="sum4",   Z=0.002)),
        ("fid_lo",  dict(spin_mode="low_0.1",  recoil_mode="HLZ",           potential="king_W7",         df_mode="radial_df",     pairing="sum4",   Z=0.002)),
        ("fid_gwm", dict(spin_mode="low_0.1",  recoil_mode="gwModel_proxy", potential="king_W7",         df_mode="radial_df",     pairing="sum4",   Z=0.002)),
        ("fid_uni", dict(spin_mode="unif_1.0", recoil_mode="HLZ",           potential="king_W7",         df_mode="radial_df",     pairing="sum4",   Z=0.002)),
        ("fid_hi",  dict(spin_mode="high_0.8", recoil_mode="HLZ",           potential="king_W7",         df_mode="radial_df",     pairing="sum4",   Z=0.002)),
        ("pess",    dict(spin_mode="high_0.8", recoil_mode="HLZ",           potential="plummer_central", df_mode="antonini_circ", pairing="random", Z=0.02)),
    ]
    n20_all   = [(m, r) for _, m, r, _, _ in NEUMAYER2020_DEDUP]
    n20_early = [(m, r) for _, m, r, t, _ in NEUMAYER2020_DEDUP if t == "E"]
    n20_late  = [(m, r) for _, m, r, t, _ in NEUMAYER2020_DEDUP if t == "L"]

    real_summary = {}
    for cname, sample in [("Neumayer20_all", n20_all), ("Neumayer20_early", n20_early),
                          ("Neumayer20_late", n20_late), ("Georgiev16_all", GEORGIEV2016_ALL)]:
        print(f"  Sample: {cname} (N={len(sample)})")
        for ecase in ["present_day", "se_birth", "henon_birth_10Gyr"]:
            res_p = {}
            for pname, pkw in prescriptions:
                probs = []
                for mnsc, reff in sample:
                    rh_obs = (4.0/3.0) * reff
                    if ecase == "present_day":
                        M0, r0 = mnsc, rh_obs
                    elif ecase == "se_birth":
                        M0, r0, _ = backward_evolve_birth(mnsc, rh_obs, t_age=10000.0, include_henon=False)
                    else:
                        M0, r0, _ = backward_evolve_birth(mnsc, rh_obs, t_age=10000.0, include_henon=True)
                    probs.append(predict_nsc_analytic(M0, r0, f_g0=0.0, t_avail=10000.0, evol_mode="henon_se_gas", **pkw)["P_1000"])
                res_p[pname] = float(np.mean(probs))
            real_summary[(cname, ecase)] = res_p
            print(f"    {ecase:18s}: fid_lo={res_p['fid_lo']*100:5.1f}%  fid_gwm={res_p['fid_gwm']*100:5.1f}%  "
                  f"fid_uni={res_p['fid_uni']*100:5.1f}%  fid_hi={res_p['fid_hi']*100:5.1f}%  | "
                  f"env=[{min(res_p.values())*100:4.1f}%, {max(res_p.values())*100:5.1f}%]")

    assert 0.04 < real_summary[("Neumayer20_all", "se_birth")]["fid_lo"] < 0.14
    assert real_summary[("Neumayer20_late", "se_birth")]["fid_lo"] > real_summary[("Neumayer20_early", "se_birth")]["fid_lo"]

    # Named benchmark real NSCs
    print("\n  Named Benchmark Real NSCs (Milky Way, M33, IC 342, NGC 1566, M32, M31, NGC 205, NGC 404):")
    bench = {"Milky Way", "M31", "M32", "M33", "IC342", "NGC205", "NGC404", "NGC1566", "VCC1242/NGC4474", "NGC5102"}
    bench_out = {}
    for name, mnsc, reff, tp, src in NEUMAYER2020_DEDUP:
        if name in bench:
            rh_obs = (4.0/3.0) * reff
            M0_se, r0_se, _ = backward_evolve_birth(mnsc, rh_obs, t_age=10000.0, include_henon=False)
            p_now = predict_nsc_analytic(mnsc, rh_obs, spin_mode="low_0.1")["P_1000"]
            p_se_lo = predict_nsc_analytic(M0_se, r0_se, spin_mode="low_0.1")["P_1000"]
            p_se_hi = predict_nsc_analytic(M0_se, r0_se, spin_mode="high_0.8")["P_1000"]
            bench_out[name] = (p_now, p_se_hi, p_se_lo)
            print(f"    {name:16s} ({tp}) logM={math.log10(mnsc):.2f} reff={reff:5.2f} pc: "
                  f"P_now={p_now:.3f} | P_seBirth(hi0.8..lo0.1)=[{p_se_hi:.3f}, {p_se_lo:.3f}]")
    assert bench_out["Milky Way"][2] > 0.90 and bench_out["Milky Way"][1] > 0.40
    assert bench_out["M33"][0] < 0.01 and bench_out["M33"][2] < 0.01
    assert bench_out["NGC1566"][2] > 0.95

    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED! Total runtime: {time.time() - t_start:.2f}s")
    print("=" * 80)

if __name__ == "__main__":
    main()
