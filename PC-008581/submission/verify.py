#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-008581 (Revision addressing issue #15175):
  "Survival of repeated black-hole mergers in nuclear star clusters"

Self-contained Python 3 (stdlib + numpy + scipy ONLY; zero network calls; single-process).
Reproduces every quantitative claim, derived semi-analytic law (no fitted calibration constants),
closed-form log-tail Weibull approximation, 5-factor ablation study, 37-cluster & 28-cluster
out-of-sample transitional Monte Carlo validations, 108-to-1,728-model nested cross-prescription
sensitivity ensemble and balanced-factorial ANOVA decomposition, Fragione et al. (2022) diagnostic
breakdown, and real-NSC demographic fractions reported in SOLUTION.md and CHANGES.md, and asserts
all headline claims.
"""

import math
import time
import numpy as np
from scipy import optimize, special

# =============================================================================
# 0. Physical Constants & Potential Structural Homogenization
# =============================================================================
G_PC_KMS2_MSUN  = 4.30091e-3       # pc (km/s)^2 / Msun
C_KMS           = 2.99792458e5     # km/s
PC_PER_KMS_MYR  = 1.022712165      # 1 (km/s) * 1 Myr in pc
R_H_OVER_B_PLUM = (2.0**(2.0/3.0) - 1.0)**(-0.5)  # 1.304766026 (Plummer r_h / b)
T_SALP_MYR      = 45.0             # Salpeter e-folding time (eps_rad = 0.1)
V0_REF_KMS      = math.sqrt(G_PC_KMS2_MSUN * 1e5)  # 20.738635 km/s at M=1e5 Msun, r_h=1 pc
GW_CONST        = (32.0 / 5.0) * (G_PC_KMS2_MSUN**4) / (C_KMS**5)

# Dimensionless potential-depth factors kappa_Phi = v_esc / sqrt(G M_cl / r_h)
KAPPA_PHI = {
    "plummer_virial":  math.sqrt(1.6),                                # 1.2649 (Kritos+ 2023 Eq. 10, Rapster/Nuce, Islam+ 2026)
    "plummer_central": math.sqrt(2.0 * R_H_OVER_B_PLUM),              # 1.6154 (Single Plummer central)
    "king_W7":         50.0 * (3.0 / (8.0 * math.pi))**(1.0/6.0) / V0_REF_KMS,  # 1.6918 (Antonini+ 2019 Eq. 6)
    "breen_heggie_dp": 1.69,                                          # Self-consistent double-Plummer (updated per cluster)
    "stone_ostriker":  2.0 * math.sqrt(math.log(10.0) / (0.9 * math.pi)),       # 1.8049 (Fragione+ 2022 Eq. 3 exact, r_h/r_c=10)
    "fragione_eq3b":   50.0 / V0_REF_KMS,                             # 2.4110 (Fragione+ 2022 Eq. 3 printed 50 km/s approx)
    "atallah_dp_005":  math.sqrt(2.0 * R_H_OVER_B_PLUM * (1.0 + 0.01/0.005)),   # 2.7980 (Atallah+ 2023 eps_M=0.01, eps_b=0.005)
}

# Exact thermal eccentricity expectation <X^(-1/5)> for e^2 ~ U(0, 0.99^2)
_E2_GRID = np.linspace(0.0, 0.99**2, 2000)
_XE_GRID = (1.0 + (73.0/24.0)*_E2_GRID + (37.0/96.0)*_E2_GRID**2) * (1.0 - _E2_GRID)**(-3.5)
AVG_X_POS = float(np.mean(_XE_GRID**0.2))     # <a_GW / a_GW,circ>
AVG_X_NEG = float(np.mean(_XE_GRID**(-0.2)))  # <tau_bin / tau_bin,circ>

# Precomputed 8-point Gauss-Legendre nodes/weights on [-1, 1] and 120-point e^2 grid
_GL8_X, _GL8_W = np.polynomial.legendre.leggauss(8)
_E2_120 = np.linspace(0.0, 0.99**2, 120)
_GE_120 = ((1.0 + (73.0/24.0)*_E2_120 + (37.0/96.0)*_E2_120**2) * (1.0 - _E2_120)**(-3.5))**0.2

# =============================================================================
# 1. Exact Orbit-Averaged Radial Chandrasekhar Dynamical Friction Law F_DF(u)
# =============================================================================
def _build_df_table():
    """Integrate exact orbit-averaged radial Chandrasekhar DF in a Plummer sphere
    (Atallah+ 2023 Eqs. 24-27). Returns (u_grid, F_grid) where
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
        # Published analytic gwModel_kick_q200 (2511.11536 Eq. 7 & Section II.2) for vm & H,
        # plus (4*eta)^0.25 asymmetric precessing damping calibrated to Fig. 6 of 2511.11536 & 2603.10170.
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

def _effective_kappa(potential, N_bh0, m_mean_bh, M_cl0):
    if potential == "breen_heggie_dp":
        f_bh0 = max(1e-6, (N_bh0 * m_mean_bh) / M_cl0)
        p_rat = m_mean_bh / 0.6
        xi_m  = max(1.0, (p_rat**0.6)*(f_bh0**0.4)*(0.2**(-0.4)))
        eps_b = max(0.01, min(0.5, f_bh0 * p_rat / xi_m))
        return KAPPA_PHI["plummer_central"] * math.sqrt(1.0 + f_bh0 / eps_b)
    return KAPPA_PHI[potential]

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
    if "se" in evol_mode and nu_se > 0.0:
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
    if "se" in evol_mode and nu_se > 0.0:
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
    if f_cc <= 0.0:
        return 0.0, tau_rh0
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
# 4. Pre-Simulated Single-Seed MC Recoil-Chain Library + Derived Semi-Analytic
#    Predictor (Zero Heuristic Multipliers) + Closed-Form Log-Tail Weibull
# =============================================================================
_CHAIN_CACHE = {}

def get_chain_library(Z=0.002, spin_mode="low_0.1", pairing="sum4",
                      recoil_mode="HLZ", m_target=1000.0, fixed_seed_mass=None,
                      n_mc=25000, seed=2025):
    """Pre-simulate single-seed merger chains (pure recoil & mass-spin evolution),
    sorted by vmax for O(log N) candidate slicing. Records exact step-by-step
    hardening-time scaling factors tau_rel = [(m1*m2)^0.6/(m1+m2)^0.2]/tau_ref,
    exact failed-chain step counts k_fail(v) and exact dimensionless failed-chain
    hardening times tau_fail_rel(v), plus both linear-space and log-tail Weibull fits."""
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
    m1_pre   = np.zeros((n_mc, k_rec), dtype=np.float32)
    m2_pre   = np.zeros((n_mc, k_rec), dtype=np.float32)
    tau_fac_steps = np.zeros((n_mc, k_rec), dtype=np.float32)

    m_max_pool = float(pool_m[-1])
    for k in range(250):
        if k >= k_rec:
            # Strict mathematical upper bound on any future recoil kick: once m > 2.5*m_max_pool
            # and vmax > 3.5e5 * eta_max^2, no subsequent merger can ever exceed vmax.
            q_ub = np.minimum(1.0, m_max_pool / np.maximum(1.0, m))
            eta_ub = q_ub / (1.0 + q_ub)**2
            act = (m < m_target) & ((m < 2.5 * m_max_pool) | (vmax < 3.5e5 * eta_ub * eta_ub))
        else:
            act = m < m_target
        n_act = int(np.sum(act))
        if n_act == 0:
            break
        idx = np.where(act)[0]
        m_a = m[idx]; c_a = chi[idx]
        u = rng.random(n_act)
        if pairing in ("random", "m2_6.7"):
            j = np.clip(np.searchsorted(cdf1, u), 0, len(pool_m) - 1)
        else:
            ig = np.clip(np.searchsorted(m1_grid, m_a), 0, len(m1_grid) - 1)
            j = np.empty(n_act, dtype=np.int64)
            # Vectorized per-bin searchsorted avoids allocating (n_act, 128) temp matrix
            for b in np.unique(ig):
                mb = (ig == b)
                j[mb] = np.clip(np.searchsorted(cond_cdfs[b], u[mb]), 0, len(pool_m) - 1)
        m2 = pool_m[j]
        c2 = _draw_spin_vec(spin_mode, n_act, rng)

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
            m1_pre[idx, k]   = m1i
            m2_pre[idx, k]   = m2i
            tau_fac_steps[idx, k] = ((m1i * m2i)**0.6) / ((m1i + m2i)**0.2)
        m[idx] = mf
        chi[idx] = chif

    m_1g_mean = float(np.sum(pool_m * w1)) if fixed_seed_mass is None else float(fixed_seed_mass)
    m_2g_mean = float(np.mean(m_steps[:, 0]))
    # Exact analytical merger-weighted (harmonic) mean companion mass over M in [m_2g, m_target]
    # (unbiased by the k >= k_rec early-stopping optimization)
    if pairing == "random":
        m_comp_mean = float(np.mean(pool_m))
    elif pairing == "m2_6.7":
        _w_comp = pool_m**6.7
        m_comp_mean = float(np.sum(pool_m * _w_comp) / np.sum(_w_comp))
    else:
        _lo_m = min(m_2g_mean, 0.9 * m_target)
        _Mn = 0.5 * (m_target - _lo_m) * _GL8_X + 0.5 * (m_target + _lo_m)
        _Wn = 0.5 * (m_target - _lo_m) * _GL8_W
        _wm = (_Mn[:, None] + pool_m[None, :])**4
        _m2n = np.sum(_wm * pool_m[None, :], axis=1) / np.sum(_wm, axis=1)
        m_comp_mean = float((m_target - _lo_m) / np.sum(_Wn / _m2n))
    tau_ref = ((m_1g_mean * m_comp_mean)**0.6) / ((m_1g_mean + m_comp_mean)**0.2)
    tau_rel_steps = (tau_fac_steps / tau_ref).astype(np.float32)
    tau_cum_steps = np.cumsum(tau_rel_steps, axis=1)

    # Sort chains by vmax for O(log N) prefix slicing
    ord_v = np.argsort(vmax)
    vmax          = np.ascontiguousarray(vmax[ord_v])
    vk_steps      = np.ascontiguousarray(vk_steps[ord_v])
    m_steps       = np.ascontiguousarray(m_steps[ord_v])
    m1_pre        = np.ascontiguousarray(m1_pre[ord_v])
    m2_pre        = np.ascontiguousarray(m2_pre[ord_v])
    tau_rel_steps = np.ascontiguousarray(tau_rel_steps[ord_v])
    tau_cum_steps = np.ascontiguousarray(tau_cum_steps[ord_v])

    v_grid = np.concatenate([np.linspace(20.0, 600.0, 117), np.linspace(620.0, 2000.0, 70)])
    p_grid = np.searchsorted(vmax, v_grid, side="right") / float(n_mc)

    kfail_grid = np.ones_like(v_grid)
    tau_fail_grid = np.ones_like(v_grid)
    for iv, vv in enumerate(v_grid):
        i0 = int(np.searchsorted(vmax, vv, side="right"))
        if i0 < n_mc:
            ex = vk_steps[i0:] > vv
            has_ex = np.any(ex, axis=1)
            k_idx = np.where(has_ex, np.argmax(ex, axis=1), k_rec - 1)
            kfail_grid[iv] = float(np.mean(np.where(has_ex, k_idx + 1, k_rec + 1)))
            rows = np.arange(n_mc - i0)
            tau_fail_grid[iv] = float(np.mean(tau_cum_steps[i0:][rows, k_idx]))
        else:
            kfail_grid[iv] = float(k_rec)
            tau_fail_grid[iv] = float(np.mean(tau_cum_steps[:, -1]))

    # Linear-space Weibull fit over v in [120, 1400] km/s (for comparison with previous submission)
    mask_lin = (v_grid >= 120.0) & (v_grid <= 1400.0)
    sol_lin = optimize.least_squares(
        lambda pr: np.exp(-(pr[0]/v_grid[mask_lin])**pr[1]) - p_grid[mask_lin],
        [650.0, 2.0], bounds=([100.0, 0.3], [3500.0, 8.0])
    )
    vs_lin, gam_lin = float(sol_lin.x[0]), float(sol_lin.x[1])
    mae_lin = float(np.mean(np.abs(np.exp(-(vs_lin/v_grid[mask_lin])**gam_lin) - p_grid[mask_lin])))

    # Log-tail Weibull fit over multi-trial regime p in [5e-4, 0.5]
    mask_log = (p_grid >= 5e-4) & (p_grid <= 0.5)
    if np.sum(mask_log) >= 3:
        lx = np.log(v_grid[mask_log])
        ly = np.log(-np.log(p_grid[mask_log]))
        slope, intercept = np.polyfit(lx, ly, 1)
        gam_log = float(max(0.4, -slope))
        vs_log  = float(math.exp(intercept / gam_log))
    else:
        vs_log, gam_log = vs_lin, gam_lin

    res = {
        "vmax": vmax, "vk_steps": vk_steps, "m_steps": m_steps,
        "m1_pre": m1_pre, "m2_pre": m2_pre, "tau_rel_steps": tau_rel_steps,
        "v_grid": v_grid, "p_grid": p_grid, "kfail_grid": kfail_grid, "tau_fail_grid": tau_fail_grid,
        "m_1g_mean": m_1g_mean, "m_2g_mean": m_2g_mean,
        "m_comp_mean": m_comp_mean, "n_mc": n_mc,
        "weibull_lin": (vs_lin, gam_lin, mae_lin),
        "weibull_log": (vs_log, gam_log),
    }
    _CHAIN_CACHE[key] = res
    return res

def predict_nsc_semianalytic(M_cl0, r_h0, f_g0=0.0, tau_ge=10.0, Z=0.002,
                             spin_mode="low_0.1", t_avail=10000.0, m_target=1000.0,
                             potential="king_W7", recoil_mode="HLZ", pairing="sum4",
                             df_mode="radial_df", evol_mode="henon_se_gas",
                             f_cc=0.2, zeta=0.1, psi=1.0, nu_se=0.07,
                             f_edd=0.0, single_seed=False, fixed_seed_mass=None,
                             n_t_nodes=32, max_eval=2500, stop_lambda=None, lib_n_mc=25000):
    """Derived semi-analytic hazard predictor coupled to the pre-simulated single-seed
    MC recoil-chain library (no ad-hoc heuristic calibration multipliers):
      - Step-by-step evolving heating clock Phi(t)=int E_dot^0.8 dt through the first
        k_rec=16 high-recoil generations, instantaneous v_esc(t_k), radial DF return
        t_DF(v_k/v_esc(t_k), m_k), and core-only Bondi/Eddington accretion over hardening
        intervals [t_{k-1}, t_k] scaling recoil via leading-order [eta(q_k/A_k)/eta(q_k)]^2.
      - Derived failed-chain hardening-time cost tau_fail_rel(v_esc) * tau_bin_1g.
      - BH number conservation per episode: n3_ej + 2(1-f_GW) + f_GW(1 + 1/k_fail).
      - 8-point Gauss-Legendre integral for interloper reserve with momentum-conserving
        a_ej,3 = a_ej/q3^2 (and 0.95*m_comp approximate post-GW-radiation mass growth).
      - Relaxation-time-resolved temporal grid dt_min = min(2e-3*dt_span, 0.05*tau_rh0, 0.1*tau_ge).
    """
    pool_m, f_bh_mass, m_mean_raw = make_bh_pool(Z, n_pool=128)
    v0_init = math.sqrt(G_PC_KMS2_MSUN * M_cl0 / r_h0)
    kap_init = KAPPA_PHI["plummer_central"] if potential == "breen_heggie_dp" else KAPPA_PHI[potential]
    p_nat = natal_retention_fraction(pool_m, kap_init * v0_init)
    f_nat = float(np.mean(p_nat))
    M_star0 = (1.0 - f_g0) * M_cl0
    N_bh0 = (f_bh_mass * M_star0 / m_mean_raw) * f_nat
    m_mean_bh = float(np.sum(pool_m * p_nat) / max(1e-12, np.sum(p_nat)))
    kap_eff = _effective_kappa(potential, N_bh0, m_mean_bh, M_cl0)
    if potential == "breen_heggie_dp":
        p_nat = natal_retention_fraction(pool_m, kap_eff * v0_init)
        f_nat = float(np.mean(p_nat))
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
        m_target=m_target, fixed_seed_mass=fixed_seed_mass, n_mc=lib_n_mc
    )
    m_1g = lib["m_1g_mean"]; m_2g = lib["m_2g_mean"]; m_c = lib["m_comp_mean"]

    dt_span = t_avail - t_cc
    dt_min = min(2e-3 * dt_span, 0.05 * max(0.05, tau_rh0))
    if f_g0 > 0.0 and tau_ge > 0.0:
        dt_min = min(dt_min, 0.1 * tau_ge)
    dt_min = max(1e-4, min(dt_min, 0.5 * dt_span))
    t_grid = np.concatenate([[t_cc], t_cc + np.geomspace(dt_min, dt_span, n_t_nodes)])
    mu_g = mu_mass_frac(t_grid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode)
    I_cc = float(int_mu_dt(t_cc, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode))
    I_g  = int_mu_dt(t_grid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode) - I_cc
    y_g  = (1.0 + (1.5 * zeta / tau_rh0) * I_g)**(2.0/3.0) if "henon" in evol_mode else np.ones_like(t_grid)

    r_h_g    = (r_h0 / mu_g) * y_g
    M_cl_g   = M_cl0 * mu_g
    tau_rh_g = tau_rh0 * (y_g**1.5) / mu_g
    vesc_g   = kap_eff * v0_init * mu_g / np.sqrt(y_g)
    E_cl0    = 0.2 * G_PC_KMS2_MSUN * M_cl0 * M_cl0 / r_h0
    E_dot_myr_g = (zeta * E_cl0 / tau_rh0) * (mu_g**4) / (y_g**2.5)
    E_dot_pc_g  = E_dot_myr_g / PC_PER_KMS_MYR

    # 1. Heating-limited mass growth M_max_heat(t_start)
    K_grow = (7.0/5.0) * (1.9 / G_PC_KMS2_MSUN) * ((GW_CONST * m_c*m_c * PC_PER_KMS_MYR)**0.2) / AVG_X_NEG
    dM75_dt = K_grow * (E_dot_myr_g**0.8)
    dt_seg = np.diff(t_grid)
    seg_M75 = 0.5 * (dM75_dt[:-1] + dM75_dt[1:]) * dt_seg
    rem_M75 = np.zeros_like(t_grid)
    rem_M75[:-1] = np.cumsum(seg_M75[::-1])[::-1]
    M_max_heat_g = (m_1g**1.4 + rem_M75)**(5.0/7.0)

    has_acc = (f_edd > 0.0 and f_g0 > 0.0 and tau_ge > 0.0)
    rem_acc = None
    if has_acc:
        M_g_g = f_g0 * M_cl0 * np.exp(-t_grid / tau_ge)
        rho_g_g = 3.0 * M_g_g / (8.0 * math.pi * r_h_g**3)
        sig_bh2_ref = (0.4 * G_PC_KMS2_MSUN * M_cl_g / r_h_g) * (0.6 / max(10.0, m_2g))
        c_eff_ref = np.sqrt(100.0 + sig_bh2_ref)
        rate_b_ref = 4.0*math.pi*(G_PC_KMS2_MSUN**2) * m_2g * rho_g_g / (c_eff_ref**3) * PC_PER_KMS_MYR
        rate_acc_ref = np.minimum(rate_b_ref, f_edd / T_SALP_MYR)
        seg_acc = 0.5 * (rate_acc_ref[:-1] + rate_acc_ref[1:]) * dt_seg
        rem_acc = np.zeros_like(t_grid); rem_acc[:-1] = np.cumsum(seg_acc[::-1])[::-1]
        M_max_heat_g = M_max_heat_g * np.exp(np.minimum(5.0, rem_acc))

    G_heat = float(M_max_heat_g[0] / m_target)
    if G_heat < 1.0:
        return {"P_1000": 0.0, "Lambda_run": 0.0, "G_heat": G_heat, "G_res": 0.0,
                "T_cc_ratio": t_cc/t_avail, "T_gas": T_gas, "t_cc": t_cc,
                "vesc_cc": float(vesc_g[0]), "N_eff": 0.0}

    # 2. 1G+1G hardening time, dynamical ejection, and exact Gauss-Legendre interloper reserve
    m1_typ = m_1g; m2_typ = m_c; m3_typ = m_mean_bh
    a_gw_circ = (GW_CONST * (m1_typ*m2_typ)**2 * (m1_typ+m2_typ) / E_dot_pc_g)**0.2
    q3_1g = m3_typ / (m1_typ + m2_typ)
    a_ej_1g = 0.2 * G_PC_KMS2_MSUN * (m1_typ*m2_typ / (m1_typ+m2_typ+m3_typ)) * q3_1g / (vesc_g**2)
    a_ej3_1g = a_ej_1g / (q3_1g * q3_1g)  # Exact momentum conservation (Antonini+ 2019 Eq. 27)
    sig2_1d_g = (0.4/3.0) * G_PC_KMS2_MSUN * M_cl_g / r_h_g
    a_h_1g = G_PC_KMS2_MSUN * m1_typ * m2_typ / (2.0 * m_mean_bh * sig2_1d_g)

    a_gw_2d = a_gw_circ[:, None] * _GE_120[None, :]
    a_m_2d  = np.maximum(a_gw_2d, a_ej_1g[:, None])
    inv_am_avg = np.mean(1.0 / a_m_2d, axis=1)
    f_gw_g     = np.mean(a_gw_2d > a_ej_1g[:, None], axis=1)
    tau_bin_1g = (G_PC_KMS2_MSUN * m1_typ * m2_typ) * inv_am_avg / (2.0 * E_dot_myr_g)

    a_m_typ = 1.0 / inv_am_avg
    n3_ej_g = np.maximum(0.0, np.log(np.maximum(1.0, np.minimum(a_h_1g, a_ej3_1g) / a_m_typ)) / math.log(1.2))

    # Exact 8-point Gauss-Legendre integral of [1 + N_3,ej(M)] dM / (0.95*m_c) over M in [m_1g, m_target]
    M_nodes = 0.5 * (m_target - m_1g) * _GL8_X + 0.5 * (m_target + m_1g)
    dM_w    = 0.5 * (m_target - m_1g) * _GL8_W / (0.95 * m_c)
    q3_M    = m3_typ / (M_nodes + m_c)
    a_gw_M  = ((GW_CONST * (M_nodes*m_c)**2 * (M_nodes+m_c))[None, :] / E_dot_pc_g[:, None])**0.2 / AVG_X_NEG
    a_ej_M  = (0.2 * G_PC_KMS2_MSUN * (M_nodes*m_c / (M_nodes+m_c+m3_typ)) * q3_M)[None, :] / (vesc_g[:, None]**2)
    a_ej3_M = a_ej_M / (q3_M[None, :]**2)
    a_h_M   = (G_PC_KMS2_MSUN * M_nodes * m_c / (2.0 * m3_typ))[None, :] / sig2_1d_g[:, None]
    n3_M    = np.maximum(0.0, np.log(np.maximum(1.0, np.minimum(a_h_M, a_ej3_M) / np.maximum(a_gw_M, a_ej_M))) / math.log(1.2))
    n_bh_needed_g = np.sum((1.0 + n3_M) * dM_w[None, :], axis=1)
    G_res = float(N_bh0 / max(1.0, n_bh_needed_g[0]))

    # 3. Exact failed-chain hardening time & exact BH number conservation
    t_s1_g = np.minimum(t_avail, t_grid + tau_bin_1g)
    vesc_s1_g = np.interp(t_s1_g, t_grid, vesc_g)
    k_fail_g = np.interp(vesc_s1_g, lib["v_grid"], lib["kfail_grid"])
    tau_fail_rel_g = np.interp(vesc_s1_g, lib["v_grid"], lib["tau_fail_grid"])
    tau_att_g = tau_fail_rel_g * tau_bin_1g

    bh_loss_per_step = n3_ej_g + 2.0 * (1.0 - f_gw_g) + f_gw_g * (1.0 + 1.0 / np.maximum(1.0, k_fail_g))
    dN_dt_g = bh_loss_per_step / np.maximum(1e-6, tau_bin_1g)
    N_used = np.zeros_like(t_grid); N_used[1:] = np.cumsum(0.5 * (dN_dt_g[:-1] + dN_dt_g[1:]) * dt_seg)
    N_rem_g = N_bh0 - N_used
    active_g = (M_max_heat_g >= m_target) & (N_rem_g >= n_bh_needed_g)

    # 4. Step-by-step evolving potential, radial DF return, and core-only accretion along k=0..15
    # Vectorized across ALL active time nodes simultaneously (16 steps total instead of n_t * 16!)
    p_seed_g = np.zeros_like(t_grid)
    vmax_all = lib["vmax"]; vk_all = lib["vk_steps"]; ms_all = lib["m_steps"]
    tr_all = lib["tau_rel_steps"]; m1_all = lib["m1_pre"]; m2_all = lib["m2_pre"]
    n_mc = lib["n_mc"]; k_rec = vk_all.shape[1]

    edot08_g = E_dot_myr_g**0.8
    phi_clock = np.zeros_like(t_grid)
    phi_clock[1:] = np.cumsum(0.5 * (edot08_g[:-1] + edot08_g[1:]) * dt_seg)
    gamma_att_g = np.where(active_g, 1.0 / np.maximum(1e-6, tau_att_g), 0.0)

    act_nodes = np.array([0], dtype=np.int64) if single_seed else np.where(active_g)[0]
    is_static_inst = (evol_mode == "static" and df_mode == "instant" and not has_acc)
    if len(act_nodes) > 0:
        if is_static_inst:
            v_ahead = np.maximum.accumulate(vesc_g[::-1])[::-1]
            p_seed_g[act_nodes] = np.interp(v_ahead[act_nodes], lib["v_grid"], lib["p_grid"]) * (f_gw_g[act_nodes]**2)
        else:
            v_ahead = np.maximum.accumulate(vesc_g[::-1])[::-1]
            v_caps = (4.0 * v_ahead[act_nodes]) if has_acc else v_ahead[act_nodes]
            n_cands = np.searchsorted(vmax_all, v_caps, side="right")
            valid_m = n_cands > 0
            if np.any(valid_m):
                v_nodes = act_nodes[valid_m]
                v_ncands = n_cands[valid_m]
                # Build flat arrays across all active time nodes in one vectorized batch
                node_list = []; cand_list = []; weight_arr = np.zeros(len(v_nodes), dtype=float)
                for ii, (nd, nc_tot) in enumerate(zip(v_nodes, v_ncands)):
                    nc_tot = int(nc_tot)
                    if nc_tot > max_eval:
                        c_arr = np.linspace(0, nc_tot - 1, max_eval, dtype=np.int64)
                        weight_arr[ii] = float(nc_tot) / float(max_eval)
                    else:
                        c_arr = np.arange(nc_tot, dtype=np.int64)
                        weight_arr[ii] = 1.0
                    node_list.append(np.full(len(c_arr), ii, dtype=np.int32))
                    cand_list.append(c_arr)
                g_local = np.concatenate(node_list)
                cand_flat = np.concatenate(cand_list)
                g_node = v_nodes[g_local]
                n_tot = len(cand_flat)

                t_cur = t_grid[g_node].astype(float)
                alive = np.ones(n_tot, dtype=bool)
                A_cum = np.ones(n_tot, dtype=float) if has_acc else None
                reached_acc = np.zeros(n_tot, dtype=bool) if has_acc else None
                step_scale = (tau_bin_1g[g_node] * edot08_g[g_node]).astype(float)
                phi_end = float(phi_clock[-1])

                for k in range(k_rec):
                    act_c = (alive & (~reached_acc)) if has_acc else alive
                    if not act_c.any():
                        break
                    idx_a = np.flatnonzero(act_c)
                    c_a = cand_flat[idx_a]
                    vk_k = vk_all[c_a, k]
                    # Check tau_rel_steps > 0 (not vk_k > 0) so zero-kick equal-mass non-spinning mergers are never skipped
                    active_step = tr_all[c_a, k] > 0.0
                    if not active_step.any():
                        break
                    idx_a = idx_a[active_step]; c_a = c_a[active_step]; vk_k = vk_k[active_step]

                    t_start_step = t_cur[idx_a]
                    phi_now = np.interp(t_start_step, t_grid, phi_clock)
                    dphi = tr_all[c_a, k] * step_scale[idx_a]
                    if has_acc:
                        dphi = dphi * (A_cum[idx_a]**0.4)
                    phi_next = phi_now + dphi
                    over = phi_next > phi_end
                    if over.any():
                        alive[idx_a[over]] = False
                        keep = ~over
                        idx_a = idx_a[keep]; c_a = c_a[keep]; vk_k = vk_k[keep]
                        phi_next = phi_next[keep]; t_start_step = t_start_step[keep]
                        if len(idx_a) == 0:
                            continue
                    t_mrg = np.interp(phi_next, phi_clock, t_grid)

                    if has_acc:
                        dt_hard = t_mrg - t_start_step
                        t_mid = 0.5 * (t_start_step + t_mrg)
                        rh_m = np.interp(t_mid, t_grid, r_h_g)
                        Mcl_m = np.interp(t_mid, t_grid, M_cl_g)
                        Mg_m = f_g0 * M_cl0 * np.exp(-t_mid / tau_ge)
                        rho_g_m = 3.0 * Mg_m / (8.0 * math.pi * rh_m**3)
                        m1_cur = m1_all[c_a, k] * A_cum[idx_a]
                        sig_bh2 = (0.4 * G_PC_KMS2_MSUN * Mcl_m / rh_m) * (0.6 / np.maximum(1.0, m1_cur))
                        c_eff = np.sqrt(100.0 + sig_bh2)
                        rate_b = 4.0*math.pi*(G_PC_KMS2_MSUN**2) * m1_cur * rho_g_m / (c_eff**3) * PC_PER_KMS_MYR
                        rate_a = np.minimum(rate_b, f_edd / T_SALP_MYR)
                        A_new = A_cum[idx_a] * np.exp(np.minimum(3.0, rate_a * dt_hard))
                        A_cum[idx_a] = A_new
                        hit_a = (m1_all[c_a, k] * A_new) >= m_target
                        if hit_a.any():
                            reached_acc[idx_a[hit_a]] = True
                            keep = ~hit_a
                            idx_a = idx_a[keep]; c_a = c_a[keep]; vk_k = vk_k[keep]
                            t_mrg = t_mrg[keep]; A_new = A_new[keep]
                            if len(idx_a) == 0:
                                continue
                        q_old = m2_all[c_a, k] / np.maximum(1e-6, m1_all[c_a, k])
                        eta_old = q_old / (1.0 + q_old)**2
                        q_new = q_old / A_new
                        eta_new = q_new / (1.0 + q_new)**2
                        vk_eff = vk_k * (eta_new / np.maximum(1e-8, eta_old))**2
                        m_rem_k = np.minimum(m_target, ms_all[c_a, k] * A_new)
                    else:
                        vk_eff = vk_k
                        m_rem_k = ms_all[c_a, k]

                    vesc_mrg = np.interp(t_mrg, t_grid, vesc_g)
                    ej = vk_eff >= vesc_mrg
                    if ej.any():
                        alive[idx_a[ej]] = False
                        keep = ~ej
                        idx_a = idx_a[keep]; c_a = c_a[keep]; vk_eff = vk_eff[keep]
                        t_mrg = t_mrg[keep]; vesc_mrg = vesc_mrg[keep]; m_rem_k = m_rem_k[keep]
                        if len(idx_a) == 0:
                            continue

                    if df_mode != "instant":
                        trh_mrg = np.interp(t_mrg, t_grid, tau_rh_g)
                        u_k = vk_eff / vesc_mrg
                        t_ret = t_mrg + trh_mrg * (0.6 / m_rem_k) * F_df_dimensionless(u_k, mode=df_mode)
                    else:
                        t_ret = t_mrg

                    late = t_ret >= t_avail
                    if late.any():
                        alive[idx_a[late]] = False
                        keep = ~late
                        idx_a = idx_a[keep]; t_ret = t_ret[keep]
                    t_cur[idx_a] = t_ret

                # Count surviving chains per active time node using np.bincount
                ok_mask = np.zeros(n_tot, dtype=bool)
                if has_acc:
                    ok_mask |= (alive & reached_acc)
                    idx_fin = np.flatnonzero(alive & (~reached_acc))
                else:
                    idx_fin = np.flatnonzero(alive)
                if len(idx_fin) > 0:
                    c_fin = cand_flat[idx_fin]
                    m_after = ms_all[c_fin, -1] * (A_cum[idx_fin] if has_acc else 1.0)
                    t_fin = t_cur[idx_fin]
                    rem_M75_fin = np.interp(t_fin, t_grid, rem_M75)
                    m_end_fin = (np.minimum(m_target, m_after)**1.4 + rem_M75_fin)**(5.0/7.0)
                    if has_acc:
                        rem_acc_fin = np.interp(t_fin, t_grid, rem_acc)
                        m_end_fin = m_end_fin * np.exp(np.minimum(5.0, rem_acc_fin))
                    ok_mask[idx_fin] = (m_after >= m_target) | (m_end_fin >= m_target)
                counts = np.bincount(g_local, weights=ok_mask.astype(float), minlength=len(v_nodes))
                p_seed_g[v_nodes] = (counts * weight_arr / float(n_mc)) * (f_gw_g[v_nodes]**2)

    if single_seed:
        p1 = float(p_seed_g[0])
        return {"P_1000": p1, "Lambda_run": -math.log(max(1e-15, 1.0-min(0.999999, p1))),
                "G_heat": G_heat, "G_res": G_res, "T_cc_ratio": t_cc/t_avail, "T_gas": T_gas,
                "t_cc": t_cc, "vesc_cc": float(vesc_g[0]), "N_eff": 1.0}

    Lambda_run = float(np.trapezoid(gamma_att_g * p_seed_g, t_grid))
    return {
        "P_1000": 1.0 - math.exp(-Lambda_run), "Lambda_run": Lambda_run,
        "G_heat": G_heat, "G_res": G_res, "T_cc_ratio": t_cc/t_avail, "T_gas": T_gas,
        "t_cc": t_cc, "vesc_cc": float(vesc_g[0]), "N_eff": float(np.trapezoid(gamma_att_g, t_grid)),
    }

def predict_nsc_weibull_closed(M_cl0, r_h0, f_g0=0.0, tau_ge=10.0, Z=0.002,
                               spin_mode="low_0.1", t_avail=10000.0, m_target=1000.0,
                               potential="king_W7", recoil_mode="HLZ", pairing="sum4",
                               df_mode="radial_df", evol_mode="henon_se_gas",
                               f_cc=0.2, zeta=0.1, psi=1.0, nu_se=0.07,
                               f_edd=0.0, n_t_nodes=32):
    """Strictly closed-form analytical Weibull approximation (zero per-step MC table lookup at
    evaluation time): uses only the 2-parameter log-tail Weibull fit (v_s, gamma), the closed-form
    DF asymptote C_DF_inf = 9.2362, closed-form cluster/gas ODEs, and analytical step-count proxy."""
    pool_m, f_bh_mass, m_mean_raw = make_bh_pool(Z, n_pool=128)
    v0_init = math.sqrt(G_PC_KMS2_MSUN * M_cl0 / r_h0)
    kap_init = KAPPA_PHI["plummer_central"] if potential == "breen_heggie_dp" else KAPPA_PHI[potential]
    p_nat = natal_retention_fraction(pool_m, kap_init * v0_init)
    f_nat = float(np.mean(p_nat))
    M_star0 = (1.0 - f_g0) * M_cl0
    N_bh0 = (f_bh_mass * M_star0 / m_mean_raw) * f_nat
    m_mean_bh = float(np.sum(pool_m * p_nat) / max(1e-12, np.sum(p_nat)))
    kap_eff = _effective_kappa(potential, N_bh0, m_mean_bh, M_cl0)

    t_cc, tau_rh0 = solve_t_cc_analytic(
        M_cl0, r_h0, f_g0=f_g0, tau_ge=tau_ge, f_cc=f_cc,
        nu_se=nu_se, psi=psi, evol_mode=evol_mode, t_max=t_avail
    )
    if t_cc >= t_avail or N_bh0 < 3.0:
        return 0.0

    lib = get_chain_library(Z=Z, spin_mode=spin_mode, pairing=pairing, recoil_mode=recoil_mode, m_target=m_target)
    vs_t, gam_t = lib["weibull_log"]
    m_1g = lib["m_1g_mean"]; m_2g = lib["m_2g_mean"]; m_c = lib["m_comp_mean"]

    dt_span = t_avail - t_cc
    dt_min = max(1e-4, min(2e-3 * dt_span, 0.05 * max(0.05, tau_rh0), 0.5 * dt_span))
    t_grid = np.concatenate([[t_cc], t_cc + np.geomspace(dt_min, dt_span, n_t_nodes)])
    mu_g = mu_mass_frac(t_grid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode)
    I_cc = float(int_mu_dt(t_cc, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode))
    I_g  = int_mu_dt(t_grid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode) - I_cc
    y_g  = (1.0 + (1.5 * zeta / tau_rh0) * I_g)**(2.0/3.0) if "henon" in evol_mode else np.ones_like(t_grid)

    r_h_g = (r_h0 / mu_g) * y_g; M_cl_g = M_cl0 * mu_g; tau_rh_g = tau_rh0 * (y_g**1.5) / mu_g
    vesc_g = kap_eff * v0_init * mu_g / np.sqrt(y_g)
    E_cl0 = 0.2 * G_PC_KMS2_MSUN * M_cl0 * M_cl0 / r_h0
    E_dot_myr_g = (zeta * E_cl0 / tau_rh0) * (mu_g**4) / (y_g**2.5)
    E_dot_pc_g  = E_dot_myr_g / PC_PER_KMS_MYR

    K_grow = (7.0/5.0) * (1.9 / G_PC_KMS2_MSUN) * ((GW_CONST * m_c*m_c * PC_PER_KMS_MYR)**0.2) / AVG_X_NEG
    dM75_dt = K_grow * (E_dot_myr_g**0.8)
    dt_seg = np.diff(t_grid)
    seg_M75 = 0.5 * (dM75_dt[:-1] + dM75_dt[1:]) * dt_seg
    rem_M75 = np.zeros_like(t_grid); rem_M75[:-1] = np.cumsum(seg_M75[::-1])[::-1]
    M_max_heat_g = (m_1g**1.4 + rem_M75)**(5.0/7.0)

    has_acc = (f_edd > 0.0 and f_g0 > 0.0 and tau_ge > 0.0)
    rate_acc_g = np.zeros_like(t_grid)
    if has_acc:
        M_g_g = f_g0 * M_cl0 * np.exp(-t_grid / tau_ge)
        rho_g_g = 3.0 * M_g_g / (8.0 * math.pi * r_h_g**3)
        sig_bh2_g = (0.4 * G_PC_KMS2_MSUN * M_cl_g / r_h_g) * (0.6 / max(10.0, m_2g))
        c_eff_g = np.sqrt(100.0 + sig_bh2_g)
        rate_b = 4.0*math.pi*(G_PC_KMS2_MSUN**2) * m_2g * rho_g_g / (c_eff_g**3) * PC_PER_KMS_MYR
        rate_acc_g = np.minimum(rate_b, f_edd / T_SALP_MYR)
        seg_acc = 0.5 * (rate_acc_g[:-1] + rate_acc_g[1:]) * dt_seg
        rem_acc = np.zeros_like(t_grid); rem_acc[:-1] = np.cumsum(seg_acc[::-1])[::-1]
        M_max_heat_g = M_max_heat_g * np.exp(np.minimum(5.0, rem_acc))

    can_grow = M_max_heat_g >= m_target
    if not np.any(can_grow):
        return 0.0
    t_cut = float(t_grid[np.where(can_grow)[0][-1]])

    m1_typ = m_1g; m2_typ = m_c; m3_typ = m_mean_bh
    a_gw_circ = (GW_CONST * (m1_typ*m2_typ)**2 * (m1_typ+m2_typ) / E_dot_pc_g)**0.2
    q3_1g = m3_typ / (m1_typ + m2_typ)
    a_ej_1g = 0.2 * G_PC_KMS2_MSUN * (m1_typ*m2_typ / (m1_typ+m2_typ+m3_typ)) * q3_1g / (vesc_g**2)
    a_ej3_1g = a_ej_1g / (q3_1g * q3_1g)
    sig2_1d_g = (0.4/3.0) * G_PC_KMS2_MSUN * M_cl_g / r_h_g
    a_h_1g = G_PC_KMS2_MSUN * m1_typ * m2_typ / (2.0 * m_mean_bh * sig2_1d_g)

    a_gw_2d = a_gw_circ[:, None] * _GE_120[None, :]
    a_m_2d  = np.maximum(a_gw_2d, a_ej_1g[:, None])
    inv_am_avg = np.mean(1.0 / a_m_2d, axis=1)
    f_gw_g     = np.mean(a_gw_2d > a_ej_1g[:, None], axis=1)
    tau_bin_1g = (G_PC_KMS2_MSUN * m1_typ * m2_typ) * inv_am_avg / (2.0 * E_dot_myr_g)
    a_m_typ = 1.0 / inv_am_avg
    n3_ej_g = np.maximum(0.0, np.log(np.maximum(1.0, np.minimum(a_h_1g, a_ej3_1g) / a_m_typ)) / math.log(1.2))

    M_nodes = 0.5 * (m_target - m_1g) * _GL8_X + 0.5 * (m_target + m_1g)
    dM_w = 0.5 * (m_target - m_1g) * _GL8_W / (0.95 * m_c)
    q3_M = m3_typ / (M_nodes + m_c)
    a_gw_M = ((GW_CONST * (M_nodes*m_c)**2 * (M_nodes+m_c))[None, :] / E_dot_pc_g[:, None])**0.2 / AVG_X_NEG
    a_ej_M = (0.2 * G_PC_KMS2_MSUN * (M_nodes*m_c / (M_nodes+m_c+m3_typ)) * q3_M)[None, :] / (vesc_g[:, None]**2)
    a_ej3_M = a_ej_M / (q3_M[None, :]**2)
    a_h_M = (G_PC_KMS2_MSUN * M_nodes * m_c / (2.0 * m3_typ))[None, :] / sig2_1d_g[:, None]
    n3_M = np.maximum(0.0, np.log(np.maximum(1.0, np.minimum(a_h_M, a_ej3_M) / np.maximum(a_gw_M, a_ej_M))) / math.log(1.2))
    n_bh_needed_g = np.sum((1.0 + n3_M) * dM_w[None, :], axis=1)

    t_pk_g = np.minimum(t_avail, t_grid + 2.4 * tau_bin_1g)
    vesc_pk = np.interp(t_pk_g, t_grid, vesc_g)
    trh_pk  = np.interp(t_pk_g, t_grid, tau_rh_g)

    eta_slack_g = np.maximum(0.0, t_cut - t_grid) / np.maximum(1e-6, trh_pk)
    if df_mode == "instant":
        u_df_max = np.ones_like(t_grid)
    else:
        F_lim = eta_slack_g * (m_2g / 0.6) / 3.0
        u_df_max = np.sqrt(np.maximum(0.0, 1.0 - (1.0 + F_lim / C_DF_INF)**(-2)))
    v_eff = vesc_pk * u_df_max
    if has_acc:
        A_pk = np.exp(np.minimum(3.0, rate_acc_g * 2.4 * tau_bin_1g))
        q0 = m_c / m_2g
        eta0 = q0 / (1.0 + q0)**2
        etaA = (q0 / A_pk) / (1.0 + q0 / A_pk)**2
        v_eff = v_eff * (eta0 / np.maximum(1e-6, etaA))**2

    p_seed_w = np.where(v_eff > 10.0, np.exp(-(vs_t / np.maximum(10.0, v_eff))**gam_t), 0.0) * (f_gw_g**2)
    k_fail_w = 2.0 if spin_mode in ("zero", "low_0.1") else (1.5 if spin_mode == "med_0.5" else 1.1)
    tau_att_w = k_fail_w * tau_bin_1g * (1.0 + 0.2 * (k_fail_w - 1.0))

    dN_dt_g = (n3_ej_g + 2.0*(1.0 - f_gw_g) + f_gw_g*(1.0 + 1.0/k_fail_w)) / np.maximum(1e-6, tau_bin_1g)
    N_used = np.zeros_like(t_grid); N_used[1:] = np.cumsum(0.5 * (dN_dt_g[:-1] + dN_dt_g[1:]) * dt_seg)
    active_g = (M_max_heat_g >= m_target) & ((N_bh0 - N_used) >= n_bh_needed_g)
    gamma_att_g = np.where(active_g, 1.0 / np.maximum(1e-6, tau_att_w), 0.0)
    Lambda = float(np.trapezoid(gamma_att_g * p_seed_w, t_grid))
    return 1.0 - math.exp(-Lambda)

def predict_prev_heuristic(M_cl0, r_h0, c_gaunt_bin=2.5, c_gaunt_df=1.5, c_kfail_tau=0.15,
                           c_bh_loss=1.8, c_n3_res=0.35, f_g0=0.0, tau_ge=10.0, Z=0.002,
                           spin_mode="low_0.1", t_avail=10000.0, m_target=1000.0,
                           potential="king_W7", recoil_mode="HLZ", pairing="sum4",
                           df_mode="radial_df", evol_mode="henon_se_gas",
                           f_cc=0.2, zeta=0.1, psi=1.0, nu_se=0.07, f_edd=0.0,
                           single_seed=False, n_t_nodes=32):
    """Exact replica of the previous submission's heuristic predictor (for ablation and
    old-vs-new benchmarking only; NOT used for revised headline predictions)."""
    kappa = KAPPA_PHI[potential]
    pool_m, f_bh_mass, m_mean_raw = make_bh_pool(Z, n_pool=128)
    v0_init = math.sqrt(G_PC_KMS2_MSUN * M_cl0 / r_h0)
    p_nat = natal_retention_fraction(pool_m, kappa * v0_init)
    f_nat = float(np.mean(p_nat))
    N_bh0 = (f_bh_mass * (1.0 - f_g0) * M_cl0 / m_mean_raw) * f_nat
    m_mean_bh = float(np.sum(pool_m * p_nat) / max(1e-12, np.sum(p_nat)))
    t_cc, tau_rh0 = solve_t_cc_analytic(
        M_cl0, r_h0, f_g0=f_g0, tau_ge=tau_ge, f_cc=f_cc,
        nu_se=nu_se, psi=psi, evol_mode=evol_mode, t_max=t_avail
    )
    if t_cc >= t_avail or N_bh0 < 3.0:
        return 0.0
    lib = get_chain_library(Z=Z, spin_mode=spin_mode, pairing=pairing, recoil_mode=recoil_mode, m_target=m_target)
    m_1g = lib["m_1g_mean"]; m_2g = lib["m_2g_mean"]; m_c = lib["m_comp_mean"]

    dt_span = t_avail - t_cc
    t_grid = np.concatenate([[t_cc], t_cc + dt_span * np.geomspace(2e-3, 1.0, n_t_nodes)])
    mu_g = mu_mass_frac(t_grid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode)
    I_cc = float(int_mu_dt(t_cc, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode))
    I_g  = int_mu_dt(t_grid, f_g0, tau_ge, nu_se=nu_se, evol_mode=evol_mode) - I_cc
    y_g  = (1.0 + (1.5 * zeta / tau_rh0) * I_g)**(2.0/3.0) if "henon" in evol_mode else np.ones_like(t_grid)

    r_h_g = (r_h0 / mu_g) * y_g; M_cl_g = M_cl0 * mu_g; tau_rh_g = tau_rh0 * (y_g**1.5) / mu_g
    vesc_g = kappa * v0_init * mu_g / np.sqrt(y_g)
    E_cl0 = 0.2 * G_PC_KMS2_MSUN * M_cl0 * M_cl0 / r_h0
    E_dot_myr_g = (zeta * E_cl0 / tau_rh0) * (mu_g**4) / (y_g**2.5)
    E_dot_pc_g  = E_dot_myr_g / PC_PER_KMS_MYR

    K_grow = (7.0/5.0) * (1.9 / G_PC_KMS2_MSUN) * ((GW_CONST * m_c*m_c * PC_PER_KMS_MYR)**0.2) / AVG_X_NEG
    dM75_dt = K_grow * (E_dot_myr_g**0.8)
    dt_seg = np.diff(t_grid)
    seg_M75 = 0.5 * (dM75_dt[:-1] + dM75_dt[1:]) * dt_seg
    rem_M75 = np.zeros_like(t_grid); rem_M75[:-1] = np.cumsum(seg_M75[::-1])[::-1]
    M_max_heat_g = (m_1g**1.4 + rem_M75)**(5.0/7.0)
    if f_edd > 0.0 and f_g0 > 0.0 and tau_ge > 0.0:
        M_g_g = f_g0 * M_cl0 * np.exp(-t_grid / tau_ge)
        rho_g_g = 3.0 * M_g_g / (8.0 * math.pi * r_h_g**3)
        sig_bh2_g = (0.4 * G_PC_KMS2_MSUN * M_cl_g / r_h_g) * (0.6 / max(10.0, m_2g))
        c_eff_g = np.sqrt(100.0 + sig_bh2_g)
        rate_b = 4.0*math.pi*(G_PC_KMS2_MSUN**2) * m_2g * rho_g_g / (c_eff_g**3) * PC_PER_KMS_MYR
        rate_acc = np.minimum(rate_b, f_edd / T_SALP_MYR)
        seg_acc = 0.5 * (rate_acc[:-1] + rate_acc[1:]) * dt_seg
        rem_acc = np.zeros_like(t_grid); rem_acc[:-1] = np.cumsum(seg_acc[::-1])[::-1]
        M_max_heat_g = M_max_heat_g * np.exp(np.minimum(5.0, rem_acc))

    can_grow = M_max_heat_g >= m_target
    t_cut = float(t_grid[np.where(can_grow)[0][-1]]) if np.any(can_grow) else t_cc

    m1_typ = m_1g; m2_typ = m_c; m3_typ = m_mean_bh
    a_gw_circ = (GW_CONST * (m1_typ*m2_typ)**2 * (m1_typ+m2_typ) / E_dot_pc_g)**0.2
    q3_1g = m3_typ / (m1_typ + m2_typ)
    a_ej_1g = 0.2 * G_PC_KMS2_MSUN * (m1_typ*m2_typ / (m1_typ+m2_typ+m3_typ)) * q3_1g / (vesc_g**2)
    a_ej3_1g = a_ej_1g / q3_1g
    sig2_1d_g = (0.4/3.0) * G_PC_KMS2_MSUN * M_cl_g / r_h_g
    a_h_1g = G_PC_KMS2_MSUN * m1_typ * m2_typ / (2.0 * m_mean_bh * sig2_1d_g)

    a_gw_2d = a_gw_circ[:, None] * _GE_120[None, :]
    a_m_2d  = np.maximum(a_gw_2d, a_ej_1g[:, None])
    inv_am_avg = np.mean(1.0 / a_m_2d, axis=1)
    f_gw_g     = np.mean(a_gw_2d > a_ej_1g[:, None], axis=1)
    tau_bin_1g = (G_PC_KMS2_MSUN * m1_typ * m2_typ) * inv_am_avg / (2.0 * E_dot_myr_g)
    a_m_typ = 1.0 / inv_am_avg
    n3_ej_g = np.maximum(0.0, np.log(np.maximum(1.0, np.minimum(a_h_1g, a_ej3_1g) / a_m_typ)) / math.log(1.2))
    n_bh_needed_g = (m_target / m_c) * (1.0 + c_n3_res * n3_ej_g)

    t_df_typ_g = tau_rh_g * (0.6 / (1.5 * m_2g)) * float(F_df_dimensionless(0.55, mode=df_mode))
    t_gaunt_g = np.minimum(t_avail, t_grid + c_gaunt_bin * tau_bin_1g + c_gaunt_df * t_df_typ_g)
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
        v_eval_g = v_eval_g * (np.exp(np.minimum(3.0, rate_acc * 2.0 * tau_bin_1g))**1.4)

    dN_dt_g = (n3_ej_g + c_bh_loss) / np.maximum(1e-6, tau_bin_1g)
    N_used = np.zeros_like(t_grid); N_used[1:] = np.cumsum(0.5 * (dN_dt_g[:-1] + dN_dt_g[1:]) * dt_seg)
    active_g = (M_max_heat_g >= m_target) & ((N_bh0 - N_used) >= n_bh_needed_g)

    p_seed_g = np.zeros_like(t_grid)
    for i in range(len(t_grid)):
        if (single_seed and i == 0 and M_max_heat_g[0] >= m_target) or ((not single_seed) and active_g[i]):
            v_e = float(v_eval_g[i])
            eta_slack = max(0.0, t_cut - t_grid[i]) / max(1e-6, tau_rh_gaunt_g[i])
            if v_e <= 20.0 or eta_slack <= 0.0:
                p_val = 0.0
            elif df_mode == "instant":
                p_val = float(np.interp(v_e, lib["v_grid"], lib["p_grid"]))
            else:
                n_s = int(np.searchsorted(lib["vmax"], v_e, side="right"))
                if n_s == 0:
                    p_val = 0.0
                else:
                    u_m = lib["vk_steps"][:n_s] / v_e
                    m_m = lib["m_steps"][:n_s]
                    F_m = np.where(u_m > 0.0, F_df_dimensionless(u_m, mode=df_mode), 0.0)
                    p_val = float(np.sum(np.sum((0.6 / m_m) * F_m, axis=1) <= eta_slack)) / float(lib["n_mc"])
            p_seed_g[i] = p_val * (f_gw_g[i]**2)

    if single_seed:
        return float(p_seed_g[0])
    k_fail_g = np.interp(v_eval_g, lib["v_grid"], lib["kfail_grid"])
    tau_att_g = k_fail_g * tau_bin_1g * (1.0 + c_kfail_tau * np.maximum(0.0, k_fail_g - 1.0))
    gamma_att_g = np.where(active_g, 1.0 / np.maximum(1e-6, tau_att_g), 0.0)
    return 1.0 - math.exp(-float(np.trapezoid(gamma_att_g * p_seed_g, t_grid)))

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
    pool_m, f_bh_mass, m_mean_raw = make_bh_pool(Z, n_pool=128)
    v0_init = math.sqrt(G_PC_KMS2_MSUN * M_cl0 / r_h0)
    kap_init = KAPPA_PHI["plummer_central"] if potential == "breen_heggie_dp" else KAPPA_PHI[potential]
    p_nat = natal_retention_fraction(pool_m, kap_init * v0_init)
    w_ret = p_nat / max(1e-12, np.sum(p_nat))
    f_nat = float(np.mean(p_nat))
    M_star0 = (1.0 - f_g0) * M_cl0
    N_bh_init = int(round((f_bh_mass * M_star0 / m_mean_raw) * f_nat))
    m_mean_bh = float(np.sum(pool_m * w_ret))
    kap_c = _effective_kappa(potential, N_bh_init, m_mean_bh, M_cl0)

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
        vesc_c = kap_c * np.sqrt(G_PC_KMS2_MSUN * M_cl_c / r_h_c)

        e2_draw = rng.uniform(0.0, 0.99**2, size=n_act)
        g_e = 1.0 + (73.0/24.0)*e2_draw + (37.0/96.0)*e2_draw*e2_draw
        a_gw = (GW_CONST * (m1*m2)**2 * (m1+m2) * g_e / (E_dot_pc * (1.0 - e2_draw)**3.5))**0.2
        m3 = m_mean_bh; q3 = m3 / (m1 + m2)
        a_ej = 0.2 * G_PC_KMS2_MSUN * (m1*m2 / (m1 + m2 + m3)) * q3 / (vesc_c*vesc_c)
        a_ej3 = a_ej / (q3 * q3)  # Exact momentum conservation (Antonini+ 2019 Eq. 27)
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
def find_v0_50_fixed_M(M_cl0=1.0e7, fast=False, lo_init=60.0, hi_init=1200.0, **kwargs):
    kw_eval = dict(kwargs)
    if fast:
        kw_eval.setdefault("n_t_nodes", 14)
        kw_eval.setdefault("max_eval", 300)
    def eval_f(v0):
        r_h0 = G_PC_KMS2_MSUN * M_cl0 / (v0 * v0)
        return predict_nsc_semianalytic(M_cl0, r_h0, **kw_eval)["P_1000"] - 0.5
    lo, hi = lo_init, hi_init
    f_hi = eval_f(hi)
    if f_hi < 0.0:
        if hi < 1200.0:
            hi = 1200.0
            f_hi = eval_f(hi)
            if f_hi < 0.0:
                return float("nan")
        else:
            return float("nan")
    f_lo = eval_f(lo)
    if f_lo >= 0.0:
        return lo
    return float(optimize.brentq(eval_f, lo, hi, xtol=0.35 if fast else 0.1, maxiter=20))

def find_v0_window(rho_h0=3.0e5, **kwargs):
    c_r = math.sqrt(3.0 / (8.0 * math.pi * G_PC_KMS2_MSUN * rho_h0))
    def eval_p(v0):
        r_h0 = c_r * v0
        M_cl0 = (v0 * v0 * r_h0) / G_PC_KMS2_MSUN
        return predict_nsc_semianalytic(M_cl0, r_h0, n_t_nodes=24, max_eval=1500, **kwargs)["P_1000"]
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
        for _ in range(11):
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
        for _ in range(11):
            mid = 0.5*(lo+hi)
            if eval_p(mid) >= 0.5: lo = mid
            else: hi = mid
        v_high = 0.5*(lo+hi)
    return v_low, v_high, p_peak

def backward_evolve_birth(M_now, r_h_now, t_age=10000.0, nu_se=0.07, zeta=0.1,
                          f_cc=0.2, r_h_floor=0.2, include_henon=True):
    evol_m = "henon_only" if nu_se <= 0.0 else "henon_se_gas"
    mu_end = float(mu_mass_frac(t_age, 0.0, 0.0, nu_se=nu_se, evol_mode=evol_m))
    M_cl0 = M_now / mu_end
    if not include_henon:
        return M_cl0, max(r_h_floor, r_h_now * mu_end), False
    def forward_rh(r0):
        t_cc, tau_rh0 = solve_t_cc_analytic(M_cl0, r0, f_g0=0.0, f_cc=f_cc, nu_se=nu_se,
                                            evol_mode=evol_m, t_max=t_age)
        if t_cc >= t_age:
            return r0 / mu_end
        I_tot = float(int_mu_dt(t_age, 0.0, 0.0, nu_se=nu_se, evol_mode=evol_m))
        I_cc  = float(int_mu_dt(t_cc,  0.0, 0.0, nu_se=nu_se, evol_mode=evol_m))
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
# 7. Fragione et al. (2022) Direct MC Diagnostic Engine (Eqs. 7-9, 15-25, 32-37)
# =============================================================================
def run_fragione_direct_mc(n_clusters=10000, model="1", pop="fullscatter",
                           pot="stone_ostriker", spin_mode="zero", recoil_mode="HLZ",
                           m_target=800.0, seed=42):
    """Direct vectorized single-seed MC of Fragione+ (2022) Eqs. (7)-(9), (15),
    Model 1 local core hardening Eqs. (6),(16)-(25), and Model 1E constant-mass Henon
    Eqs. (32)-(37) using power-law Z=0.0001 BH mass pool."""
    rng = np.random.default_rng(seed)
    logM_g = np.linspace(8.5, 11.5, 300); M_g = 10.0**logM_g; Mc = 10.0**11.14
    w_g = (M_g / Mc)**(1.0 - 1.43) * np.exp(-M_g / Mc); w_g /= w_g.sum()
    idx_g = rng.choice(len(M_g), size=n_clusters, p=w_g)
    if pop == "fitscatter":
        zeta_p = rng.normal(1.001, 0.060, size=n_clusters); psi_p = rng.normal(0.016, 0.042, size=n_clusters)
        kap_p  = rng.normal(0.321, 0.042, size=n_clusters); omg_p = rng.normal(-0.011, 0.022, size=n_clusters)
        logM = math.log10(2.78e6) + zeta_p*(logM_g[idx_g] - math.log10(3.94e9)) + psi_p
        logr = math.log10(3.31) + kap_p*(logM - math.log10(3.60e6)) + omg_p
    else:
        logM = math.log10(2.78e6) + 1.001*(logM_g[idx_g] - math.log10(3.94e9)) + 0.016 + rng.normal(0.0, 0.4, size=n_clusters)
        logr = math.log10(3.31) + 0.321*(logM - math.log10(3.60e6)) - 0.011 + rng.normal(0.0, 0.3, size=n_clusters)
    M_cl = 10.0**logM; r_h = 10.0**logr
    rho_h = 3.0 * M_cl / (8.0 * math.pi * r_h**3)
    vesc0 = KAPPA_PHI[pot] * np.sqrt(G_PC_KMS2_MSUN * M_cl / r_h)
    sigma = (3.0 * (math.pi**2 - 8.0) / 8.0) * vesc0

    pool_m, _, _ = make_bh_pool(0.0001, n_pool=128)
    m1_grid = np.geomspace(5.0, 1200.0, 40)
    cond_cdfs = np.empty((len(m1_grid), len(pool_m)))
    for ig, mg in enumerate(m1_grid):
        wc = (mg + pool_m)**4; wc /= wc.sum()
        cond_cdfs[ig] = np.cumsum(wc)

    m = pool_m[rng.integers(0, len(pool_m), size=n_clusters)].copy()
    chi = _draw_spin_vec(spin_mode, n_clusters, rng)
    p_nat = natal_retention_fraction(m, vesc0)
    alive = rng.random(n_clusters) < p_nat
    t = 17.0 * (20.0 / m) * (r_h**1.5) * np.sqrt(M_cl / 1e5)
    alive &= (t < 10000.0)

    trh0_F  = 7.5 * (M_cl / 1e5) * np.sqrt(1e5 / rho_h)
    edot0_F = 2.3e5 * (M_cl / 1e5)**(2.0/3.0) * (rho_h / 1e5)**(5.0/6.0)
    rho_bh  = (1.0 / (4.0 * math.pi**2 * 0.01**2)) * M_cl / (r_h**3)
    n_bh    = rho_bh / 10.0
    xi_inv  = math.sqrt(5.0)
    AU_IN_PC = 1.0 / 206264.806

    reached = np.zeros(n_clusters, dtype=bool)
    for _ in range(120):
        act = alive & (~reached) & (t < 10000.0)
        na = int(np.sum(act))
        if na == 0: break
        idx = np.where(act)[0]
        m1 = m[idx]; c1 = chi[idx]; tc = t[idx]
        ig = np.clip(np.searchsorted(m1_grid, m1), 0, len(m1_grid)-1)
        u = rng.random(na)
        j2 = np.clip(np.sum(cond_cdfs[ig] < u[:, None], axis=1), 0, len(pool_m)-1)
        m2 = pool_m[j2]; c2 = _draw_spin_vec(spin_mode, na, rng)
        m3 = 10.0; mu_b = m1 * m2 / (m1 + m2)
        q = np.minimum(m1, m2) / np.maximum(m1, m2)

        if model == "1E":
            fac_ev = 1.5 * 0.1 * tc / trh0_F[idx] + 1.0
            vesc_c = vesc0[idx] * (fac_ev**(-1.0/3.0))
            edot_c = edot0_F[idx] * (fac_ev**(-5.0/3.0))
            a_ej_au = 0.2 * (400.0 / ((m1+m2)*(m3+m1+m2))) * (mu_b / 10.0) * (50.0 / vesc_c)**2
            a_gw_au = ((GW_CONST * (m1*m2)**2 * (m1+m2) / (edot_c / PC_PER_KMS_MYR))**0.2) / AU_IN_PC
            a_m_pc  = np.maximum(a_ej_au, a_gw_au) * AU_IN_PC
            dt_step = rng.exponential((G_PC_KMS2_MSUN * m1 * m2) / (2.0 * a_m_pc * edot_c))
        else:
            vesc_c = vesc0[idx]; sig_c = sigma[idx]; nbh_c = n_bh[idx]; rbh_c = rho_bh[idx]
            a_h_au = 800.0 * (m1 * m2 / 400.0) * (sig_c / 30.0)**(-2)
            tau_3bb = 125.0 * (1e6 / nbh_c)**2 * (xi_inv * sig_c / 30.0)**9 * (20.0 / m1)**5
            tau_1   = 450.0 * xi_inv * (1e6 / nbh_c) * (sig_c / 30.0) * (20.0 / (m3+m1+m2)) * (1.0 / np.maximum(1e-6, a_h_au))
            dt_form = rng.exponential(np.minimum(tau_3bb, tau_1))
            a_ej_au = 0.2 * (400.0 / ((m1+m2)*(m3+m1+m2))) * (mu_b / 10.0) * (50.0 / vesc_c)**2
            a_gw_au = 0.08 * ((m1+m2)/20.0)**0.6 * (1e5 / rbh_c)**0.2 * (sig_c / 30.0)**0.2 * (q/(1+q)**2)**0.2
            a_m_au  = np.maximum(a_ej_au, a_gw_au)
            tau_21  = 20.0 * xi_inv * (1e6 / nbh_c) * (sig_c / 30.0) * (0.05 / a_m_au) * (20.0 / (m1+m2))
            dt_step = dt_form + rng.exponential(5.0 * ((m1+m2) / m3) * tau_21)

        e2 = rng.uniform(0.0, 0.99**2, size=na)
        a_m_au_cur = np.maximum(a_ej_au, a_gw_au)
        dt_gw = 250.0 * (8000.0 / (m1 * m2 * (m1 + m2))) * (a_m_au_cur / 0.05)**4 * (1.0 - e2)**3.5
        t_new = tc + dt_step + dt_gw
        t[idx] = t_new

        bad = (t_new >= 10000.0) | (a_ej_au > a_gw_au)
        if np.any(bad):
            alive[idx[bad]] = False
        ok = ~bad
        if not np.any(ok): continue
        idx = idx[ok]; m1 = m1[ok]; c1 = c1[ok]; m2 = m2[ok]; c2 = c2[ok]; vesc_c = vesc_c[ok]

        sw = m2 > m1
        m1i = np.where(sw, m2, m1); m2i = np.where(sw, m1, m2)
        c1i = np.where(sw, c2, c1); c2i = np.where(sw, c1, c2)
        v1 = _iso_vec(c1i, rng); v2 = _iso_vec(c2i, rng)
        vk = _kick_vec(m1i, m2i, v1, v2, rng, recoil_mode=recoil_mode)
        mf, chif = _mass_spin_vec(m1i, m2i, v1, v2)

        kept = vk < vesc_c
        alive[idx[~kept]] = False
        if np.any(kept):
            gi = idx[kept]; mfk = mf[kept]; cfk = chif[kept]
            m[gi] = mfk; chi[gi] = cfk
            hit = mfk >= m_target
            reached[gi[hit]] = True
            cont = ~hit
            if np.any(cont):
                gc = gi[cont]
                t[gc] += 17.0 * (20.0 / mfk[cont]) * (r_h[gc]**1.5) * np.sqrt(M_cl[gc] / 1e5)
                alive[gc[t[gc] >= 10000.0]] = False

    return float(np.mean(m >= 100.0)), float(np.mean(m >= 500.0)), float(np.mean(m >= m_target))

# =============================================================================
# 8. Verified Observational NSC Catalogs (Embedded, Zero Network)
# =============================================================================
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
    ('MCG-3-13-63', 5.717600e+06, 6.8000, 'L', 'G16'),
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

# 28 Brand-New Out-of-Sample Transitional Clusters (Completely Disjoint from Original 37)
OOS_CLUSTERS = [
    ("OOS01_M1.5e6_low",   dict(M_cl0=1.5e6, r_h0=0.18, Z=0.002,  spin_mode="low_0.1",  t_avail=10000.0)),
    ("OOS02_M3e6_unif",    dict(M_cl0=3.0e6, r_h0=0.33, Z=0.002,  spin_mode="unif_1.0", t_avail=10000.0)),
    ("OOS03_M5e6_med05",   dict(M_cl0=5.0e6, r_h0=0.58, Z=0.002,  spin_mode="med_0.5",  t_avail=10000.0)),
    ("OOS04_M1e7_hi08",    dict(M_cl0=1.0e7, r_h0=0.88, Z=0.002,  spin_mode="high_0.8", t_avail=10000.0)),
    ("OOS05_M2e7_low_rh2", dict(M_cl0=2.0e7, r_h0=2.15, Z=0.002,  spin_mode="low_0.1",  t_avail=10000.0)),
    ("OOS06_M5e7_hi08",    dict(M_cl0=5.0e7, r_h0=3.05, Z=0.002,  spin_mode="high_0.8", t_avail=10000.0)),
    ("OOS07_M1e8_df_10G",  dict(M_cl0=1.0e8, r_h0=3.65, Z=0.002,  spin_mode="low_0.1",  t_avail=10000.0)),
    ("OOS08_M2e8_df_10G",  dict(M_cl0=2.0e8, r_h0=3.50, Z=0.002,  spin_mode="low_0.1",  t_avail=10000.0)),
    ("OOS09_3Gyr_M1e7",    dict(M_cl0=1.0e7, r_h0=1.05, Z=0.002,  spin_mode="low_0.1",  t_avail=3000.0)),
    ("OOS10_3Gyr_M5e7",    dict(M_cl0=5.0e7, r_h0=2.05, Z=0.002,  spin_mode="low_0.1",  t_avail=3000.0)),
    ("OOS11_5Gyr_M2e7_u",  dict(M_cl0=2.0e7, r_h0=1.55, Z=0.002,  spin_mode="unif_1.0", t_avail=5000.0)),
    ("OOS12_Z2e-4_M1e7",   dict(M_cl0=1.0e7, r_h0=1.28, Z=0.0002, spin_mode="low_0.1",  t_avail=10000.0)),
    ("OOS13_Z2e-2_M1e7",   dict(M_cl0=1.0e7, r_h0=0.85, Z=0.02,   spin_mode="low_0.1",  t_avail=10000.0)),
    ("OOS14_Z2e-2_M3e7_h", dict(M_cl0=3.0e7, r_h0=1.85, Z=0.02,   spin_mode="high_0.8", t_avail=10000.0)),
    ("OOS15_gas25_t150",   dict(M_cl0=1.5e7, r_h0=0.95, f_g0=0.25, tau_ge=150.0, f_edd=0.0, Z=0.002, spin_mode="low_0.1", t_avail=10000.0)),
    ("OOS16_gas40_t300",   dict(M_cl0=1.5e7, r_h0=0.85, f_g0=0.40, tau_ge=300.0, f_edd=0.0, Z=0.002, spin_mode="low_0.1", t_avail=10000.0)),
    ("OOS17_gas40_t200_E", dict(M_cl0=1.5e7, r_h0=1.10, f_g0=0.40, tau_ge=200.0, f_edd=0.5, Z=0.002, spin_mode="low_0.1", t_avail=10000.0)),
    ("OOS18_gas60_t400",   dict(M_cl0=3.0e7, r_h0=1.05, f_g0=0.60, tau_ge=400.0, f_edd=0.0, Z=0.002, spin_mode="unif_1.0",t_avail=10000.0)),
    ("OOS19_gas30_t80_h8", dict(M_cl0=2.0e7, r_h0=0.72, f_g0=0.30, tau_ge=80.0,  f_edd=0.0, Z=0.002, spin_mode="high_0.8",t_avail=10000.0)),
    ("OOS20_gas50_t700_E", dict(M_cl0=4.0e7, r_h0=2.20, f_g0=0.50, tau_ge=700.0, f_edd=0.5, Z=0.002, spin_mode="high_0.8",t_avail=10000.0)),
    ("OOS21_plum_cent",    dict(M_cl0=1.2e7, r_h0=1.35, Z=0.002, spin_mode="low_0.1",  potential="plummer_central", t_avail=10000.0)),
    ("OOS22_SO_unif",      dict(M_cl0=1.2e7, r_h0=1.40, Z=0.002, spin_mode="unif_1.0", potential="stone_ostriker",  t_avail=10000.0)),
    ("OOS23_virial",       dict(M_cl0=1.5e7, r_h0=1.20, Z=0.002, spin_mode="low_0.1",  potential="plummer_virial",  t_avail=10000.0)),
    ("OOS24_pair_rnd",     dict(M_cl0=1.0e7, r_h0=1.08, Z=0.002, spin_mode="med_0.5",  pairing="random",            t_avail=10000.0)),
    ("OOS25_pair_m2_67",   dict(M_cl0=1.0e7, r_h0=0.58, Z=0.002, spin_mode="low_0.1",  pairing="m2_6.7",            t_avail=10000.0)),
    ("OOS26_gwModel",      dict(M_cl0=1.0e7, r_h0=1.38, Z=0.002, spin_mode="unif_1.0", recoil_mode="gwModel_proxy", t_avail=10000.0)),
    ("OOS27_henon_only",   dict(M_cl0=1.0e7, r_h0=3.00, Z=0.002, spin_mode="low_0.1",  evol_mode="henon_only",      t_avail=10000.0)),
    ("OOS28_nu035",        dict(M_cl0=1.0e7, r_h0=1.95, Z=0.002, spin_mode="med_0.5",  evol_mode="henon_se_gas", nu_se=0.035, t_avail=10000.0)),
]

# =============================================================================
# 9. Main Verification Suite
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 84)
    print("PC-008581 REVISED VERIFICATION SUITE (ISSUE #15175): REPEATED BH MERGERS IN NSCs")
    print("=" * 84)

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
    c_rel_val = 0.138 * (R_H_OVER_B_PLUM**1.5)
    dE_peri_val = (3.0 * math.pi / 8.0) * _ALPHA_SQRT6
    print(f"  Analytical constants: c_rel = {c_rel_val:.5f}, dE_peri = {dE_peri_val:.4f}, C_DF_inf = {C_DF_INF:.4f}, <X^(-1/5)> = {AVG_X_NEG:.4f}")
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

    # Index-inversion diagnostic vs Islam & Wadekar (2025, 2511.11536v2) Figure 6 (q=5, 10, 15; chi1=0.6, chi2=0.9)
    rng_i = np.random.default_rng(1)
    print("  HLZ index-inversion check at (chi1=0.6, chi2=0.9) vs 2511.11536v2 Fig. 6:")
    for q_inv, fig6_max in [(5, 2100.0), (10, 960.0), (15, 532.0)]:
        n_q = 100000
        m1_a = np.full(n_q, float(q_inv)); m2_a = np.ones(n_q)
        c1_a = _iso_vec(np.full(n_q, 0.6), rng_i); c2_a = _iso_vec(np.full(n_q, 0.9), rng_i)
        vk_std = _kick_vec(m1_a, m2_a, c1_a, c2_a, rng_i, "HLZ")
        vk_inv = _kick_vec(m1_a, m2_a, c1_a, c2_a, rng_i, "HLZ_inverted")
        vk_gwm = _kick_vec(m1_a, m2_a, c1_a, c2_a, rng_i, "gwModel_proxy")
        print(f"    q_inv={q_inv:2d}: std_HLZ max={vk_std.max():6.1f} | inv_HLZ max={vk_inv.max():6.1f} (Fig.6 ~{fig6_max:.0f}) | gwModel_proxy max={vk_gwm.max():6.1f} km/s")
        assert abs(vk_inv.max() - fig6_max) / fig6_max < 0.04

    lib_std_0  = get_chain_library(Z=0.002, spin_mode="zero",     pairing="sum4", recoil_mode="HLZ_noCross")
    lib_std_08 = get_chain_library(Z=0.002, spin_mode="high_0.8", pairing="sum4", recoil_mode="HLZ_noCross")
    lib_inv_0  = get_chain_library(Z=0.002, spin_mode="zero",     pairing="sum4", recoil_mode="HLZ_inverted_noCross")
    lib_inv_08 = get_chain_library(Z=0.002, spin_mode="high_0.8", pairing="sum4", recoil_mode="HLZ_inverted_noCross")
    p_s0  = float(np.interp(300.0, lib_std_0["v_grid"],  lib_std_0["p_grid"]))
    p_s08 = float(np.interp(300.0, lib_std_08["v_grid"], lib_std_08["p_grid"]))
    p_i0  = float(np.interp(300.0, lib_inv_0["v_grid"],  lib_inv_0["p_grid"]))
    p_i08 = float(np.interp(300.0, lib_inv_08["v_grid"], lib_inv_08["p_grid"]))
    rat_std = p_s0 / max(1e-6, p_s08)
    rat_inv = p_i0 / max(1e-6, p_i08)
    print(f"  Single-seed p(300 km/s) spin ratio p(0)/p(0.8):")
    print(f"    Consistent HLZ_noCross: {p_s0:.4f} / {p_s08:.4f} = {rat_std:.1f}x")
    print(f"    Index-inverted literal: {p_i0:.4f} / {p_i08:.4f} = {rat_inv:.0f}x  (artificial inflation > {rat_inv/rat_std:.0f}x!)")
    assert 4.0 < rat_std < 10.0 and rat_inv > 800.0

    # --- SECTION 4: Weibull Single-Seed Law (Linear-Space vs Log-Tail Multi-Trial Fit) ---
    print("\n[4] WEIBULL SINGLE-SEED SURVIVAL LAW: LINEAR-SPACE vs LOG-TAIL MULTI-TRIAL FIT")
    w_log = {}
    lin_under_ratios = []
    for sp in ["zero", "low_0.1", "med_0.5", "unif_1.0", "high_0.8"]:
        lib = get_chain_library(Z=0.002, spin_mode=sp, pairing="sum4", recoil_mode="HLZ")
        vs_l, gam_l, mae_l = lib["weibull_lin"]
        vs_t, gam_t = lib["weibull_log"]
        p220_mc  = float(np.interp(220.0, lib["v_grid"], lib["p_grid"]))
        p220_lin = math.exp(-(vs_l / 220.0)**gam_l)
        p220_log = math.exp(-(vs_t / 220.0)**gam_t)
        p300_mc  = float(np.interp(300.0, lib["v_grid"], lib["p_grid"]))
        p300_log = math.exp(-(vs_t / 300.0)**gam_t)
        kf220 = float(np.interp(220.0, lib["v_grid"], lib["kfail_grid"]))
        v600_log = vs_t / (math.log(600.0 / math.log(2.0)))**(1.0 / gam_t)
        rat_lin = p220_mc / max(1e-12, p220_lin)
        lin_under_ratios.append(rat_lin)
        w_log[sp] = (vs_t, gam_t, v600_log, kf220)
        print(f"  {sp:8s}: Lin({vs_l:5.1f},{gam_l:.2f},MAE={mae_l:.3f}) LogTail({vs_t:6.1f},{gam_t:.2f}) | "
              f"p(220): MC={p220_mc:.4f} Lin={p220_lin:.5f} ({rat_lin:5.1f}x low) Log={p220_log:.4f} | p(300): MC={p300_mc:.4f} Log={p300_log:.4f} | k_fail(220)={kf220:.2f}")
        assert mae_l < 0.03
    print(f"  Linear-space Weibull underestimation at 220 km/s across spin modes: {min(lin_under_ratios):.0f}x - {max(lin_under_ratios):.0f}x")
    # Include k_fail trial-count boost (N_eff_hi / N_eff_lo ~ kf_lo / kf_hi) in multi-trial analytic scaling
    v_lo_600 = w_log["low_0.1"][2]
    n_hi_eff = 600.0 * (w_log["low_0.1"][3] / w_log["high_0.8"][3])
    v_hi_eff = w_log["high_0.8"][0] / (math.log(n_hi_eff / math.log(2.0)))**(1.0 / w_log["high_0.8"][1])
    print(f"  Log-tail multi-trial scaling (N_eff=600 low_0.1 -> N_eff={n_hi_eff:.0f} high_0.8 via k_fail): "
          f"{v_lo_600:.1f} -> {v_hi_eff:.1f} km/s ({v_hi_eff/v_lo_600:.2f}x, vs v_s ratio {w_log['high_0.8'][0]/w_log['low_0.1'][0]:.2f}x)")

    # --- SECTION 5: Validation (Original 37 + 5-Factor Ablation + 28 Out-of-Sample Transitional) ---
    print("\n[5] VALIDATION vs FULL EVENT-DRIVEN EVOLVING-CLUSTER MC")
    t5 = time.time()
    cases37 = []
    for sp in ["zero", "low_0.1", "unif_1.0", "high_0.8"]:
        for vt in [200, 250, 300, 350, 400, 450]:
            rho = 3.0e5
            M0 = 1e5 * (vt / (50.0 * (rho/1e5)**(1.0/6.0)))**3
            r0 = (3.0 * M0 / (8.0 * math.pi * rho))**(1.0/3.0)
            cases37.append((f"Dry_{sp}_v{vt}", dict(M_cl0=M0, r_h0=r0, f_g0=0.0, Z=0.002, spin_mode=sp, t_avail=13000.0), 100+vt))
    for tau_ge in [3.0, 10.0, 100.0, 500.0]:
        for fedd in [0.0, 1.0]:
            cases37.append((f"Gas_t{int(tau_ge)}_f{int(fedd)}", dict(M_cl0=2e7, r_h0=1.0, f_g0=0.5, tau_ge=tau_ge, spin_mode="low_0.1", t_avail=10000.0, f_edd=fedd), 9))
    for rh in [0.5, 1.0, 2.0, 3.0, 5.0]:
        cases37.append((f"Stall_rh{rh}", dict(M_cl0=3e7, r_h0=rh, f_g0=0.0, spin_mode="low_0.1", t_avail=10000.0), 55))

    print("  5a. Original 37 clusters (11,100 MC realizations): Derived Semi-Analytic vs Old Heuristic vs Closed-Form Weibull")
    res37 = []
    for name, kw, sd in cases37:
        mc = simulate_cluster_vec(**kw, n_realizations=300, seed=sd)["P_1000"]
        p_old = predict_prev_heuristic(**kw)
        p_der = predict_nsc_semianalytic(**kw)["P_1000"]
        p_wbl = predict_nsc_weibull_closed(**kw)
        res37.append((name, kw, mc, p_old, p_der, p_wbl))

    for lbl, idx_p in [("Old heuristic (5 un-derived factors)", 3),
                       ("Derived semi-analytic (no heur.)",     4),
                       ("Closed-form log-tail Weibull approx",  5)]:
        e_all = [abs(x[idx_p] - x[2]) for x in res37]
        e_tr_u = [abs(x[idx_p] - x[2]) for x in res37 if (0.05 <= x[2] <= 0.95) or (0.05 <= x[idx_p] <= 0.95)]
        e_tr_m = [abs(x[idx_p] - x[2]) for x in res37 if (0.05 <= x[2] <= 0.95)]
        print(f"    {lbl:38s}: All37 MAE={np.mean(e_all):.4f} | Trans(union,N={len(e_tr_u):2d}) MAE={np.mean(e_tr_u):.4f} | "
              f"Trans(MC,N={len(e_tr_m):2d}) MAE={np.mean(e_tr_m):.4f} | Max={np.max(e_all):.4f}")
    # Check key gas bifurcation cases
    gas_dict = {x[0]: (x[2], x[3], x[4]) for x in res37 if x[0].startswith("Gas_")}
    print(f"    Gas bifurcation: tau_ge=3/10/100 fEdd=0 MC={gas_dict['Gas_t3_f0'][0]:.3f}/{gas_dict['Gas_t10_f0'][0]:.3f}/{gas_dict['Gas_t100_f0'][0]:.3f} "
          f"(Der={gas_dict['Gas_t3_f0'][2]:.3f}/{gas_dict['Gas_t10_f0'][2]:.3f}/{gas_dict['Gas_t100_f0'][2]:.3f}) | "
          f"tau_ge=500 fEdd=0 MC={gas_dict['Gas_t500_f0'][0]:.3f} Old={gas_dict['Gas_t500_f0'][1]:.3f} Der={gas_dict['Gas_t500_f0'][2]:.3f} | "
          f"tau_ge=500 fEdd=1 MC={gas_dict['Gas_t500_f1'][0]:.3f} Old={gas_dict['Gas_t500_f1'][1]:.3f} Der={gas_dict['Gas_t500_f1'][2]:.3f}")
    der37_mae = float(np.mean([abs(x[4]-x[2]) for x in res37]))
    der37_tr_mae = float(np.mean([abs(x[4]-x[2]) for x in res37 if (0.05 <= x[2] <= 0.95) or (0.05 <= x[4] <= 0.95)]))
    der37_max = float(np.max([abs(x[4]-x[2]) for x in res37]))
    assert der37_mae < 0.025 and der37_tr_mae < 0.050 and der37_max < 0.12
    assert gas_dict["Gas_t10_f0"][0] < 0.05 and gas_dict["Gas_t500_f1"][0] > 0.90

    # 5b. Factor-by-factor ablation on the 5 previously un-derived constants (37 clusters + low-mass reservoir test)
    print("\n  5b. Ablation of the 5 un-derived constants (2.5, 1.5, 0.15, 1.8, 0.35):")
    for lbl, akw in [
        ("Old baseline (2.5, 1.5, 0.15, 1.8, 0.35)", None),
        ("Drop gauntlet bin shift (2.5 -> 0.0)",     dict(c_gaunt_bin=0.0)),
        ("Drop gauntlet DF shift (1.5 -> 0.0)",      dict(c_gaunt_df=0.0)),
        ("Drop both gauntlet shifts (2.5,1.5 -> 0)", dict(c_gaunt_bin=0.0, c_gaunt_df=0.0)),
        ("Drop k_fail mass-growth (0.15 -> 0.0)",    dict(c_kfail_tau=0.0)),
        ("Double k_fail mass-growth (0.15 -> 0.30)", dict(c_kfail_tau=0.30)),
        ("Perturb BH loss (1.8 -> 1.0)",             dict(c_bh_loss=1.0)),
        ("Perturb BH loss (1.8 -> 2.0)",             dict(c_bh_loss=2.0)),
        ("Perturb reserve n3 (0.35 -> 0.0)",         dict(c_n3_res=0.0)),
        ("Perturb reserve n3 (0.35 -> 1.0)",         dict(c_n3_res=1.0)),
    ]:
        ea, et = [], []
        for name, kw, mc, p_old_cached, _, _ in res37:
            p = p_old_cached if akw is None else predict_prev_heuristic(**kw, **akw)
            err = abs(p - mc)
            ea.append(err)
            if (0.05 <= mc <= 0.95) or (0.05 <= p <= 0.95):
                et.append(err)
        print(f"    {lbl:42s}: MAE_37={np.mean(ea):.4f} | MAE_trans(N={len(et):2d})={np.mean(et):.4f} | Max={np.max(ea):.4f}")

    print("    Low-mass reservoir-limited clusters (testing relaxation-resolved grid, BH conservation & GL reserve):")
    lowM_errs_der, lowM_errs_old = [], []
    for M0, r0, Zl in [(3e5, 0.025, 0.002), (4e5, 0.045, 0.002), (5e5, 0.060, 0.002),
                       (7e5, 0.085, 0.002), (1e6, 0.140, 0.002)]:
        kwl = dict(M_cl0=M0, r_h0=r0, Z=Zl, spin_mode="low_0.1", t_avail=10000.0)
        mc_l = simulate_cluster_vec(**kwl, n_realizations=400, seed=321)["P_1000"]
        pd_l = predict_nsc_semianalytic(**kwl)["P_1000"]
        po_l = predict_prev_heuristic(**kwl)
        lowM_errs_der.append(abs(pd_l - mc_l)); lowM_errs_old.append(abs(po_l - mc_l))
        print(f"      M={M0:.1e} r_h={r0:5.3f}: MC={mc_l:.3f} | Derived={pd_l:.3f} (e={abs(pd_l-mc_l):.3f}) | Old={po_l:.3f} (e={abs(po_l-mc_l):.3f})")
    print(f"      Low-mass MAE: Old={np.mean(lowM_errs_old):.4f} -> Derived={np.mean(lowM_errs_der):.4f}")
    assert np.mean(lowM_errs_der) < 0.08

    # 5c. 28 Brand-New Out-of-Sample Transitional Clusters (300 MC realizations each = 8,400 runs)
    print("\n  5c. Out-of-Sample Transitional Benchmark (28 fresh disjoint clusters, 300 MC realizations each = 8,400 runs):")
    oos_res = []
    for idx, (name, kw) in enumerate(OOS_CLUSTERS):
        mc = simulate_cluster_vec(**kw, n_realizations=300, seed=5000 + idx)["P_1000"]
        po = predict_prev_heuristic(**kw)
        pd = predict_nsc_semianalytic(**kw)["P_1000"]
        pw = predict_nsc_weibull_closed(**kw)
        oos_res.append((name, mc, po, pd, pw))
        print(f"    {name:20s}: MC={mc:.3f} | Old={po:.3f} (e={abs(po-mc):.3f}) | Der={pd:.3f} (e={abs(pd-mc):.3f}) | Wbl={pw:.3f} (e={abs(pw-mc):.3f})")

    for slbl, filt in [("All 28 OOS", lambda x: True),
                       ("Transitional OOS (0.05<=MC<=0.95)", lambda x: 0.05 <= x[1] <= 0.95),
                       ("Union Trans OOS (0.05<=MC|Der<=0.95)", lambda x: (0.05 <= x[1] <= 0.95) or (0.05 <= x[3] <= 0.95))]:
        sub = [x for x in oos_res if filt(x)]
        eo = [abs(x[2]-x[1]) for x in sub]; ed = [abs(x[3]-x[1]) for x in sub]; ew = [abs(x[4]-x[1]) for x in sub]
        print(f"    {slbl:38s} (N={len(sub):2d}):")
        print(f"      Old heuristic   : MAE={np.mean(eo):.4f}, RMSE={np.sqrt(np.mean(np.square(eo))):.4f}, Bias={np.mean([x[2]-x[1] for x in sub]):+.4f}, Max={np.max(eo):.4f}")
        print(f"      Derived (no heur.): MAE={np.mean(ed):.4f}, RMSE={np.sqrt(np.mean(np.square(ed))):.4f}, Bias={np.mean([x[3]-x[1] for x in sub]):+.4f}, Max={np.max(ed):.4f}")
        print(f"      Weibull closed  : MAE={np.mean(ew):.4f}, RMSE={np.sqrt(np.mean(np.square(ew))):.4f}, Bias={np.mean([x[4]-x[1] for x in sub]):+.4f}, Max={np.max(ew):.4f}")

    oos_tr = [x for x in oos_res if 0.05 <= x[1] <= 0.95]
    oos_der_mae = float(np.mean([abs(x[3]-x[1]) for x in oos_tr]))
    oos_old_mae = float(np.mean([abs(x[2]-x[1]) for x in oos_tr]))
    assert oos_der_mae < 0.060 and oos_der_mae < 0.65 * oos_old_mae

    # 5d. Direct single-seed vs full-reservoir MC contrast at identical cluster (M=1e7, r_h=0.8 pc)
    print("\n  5d. Single-seed vs Full-reservoir MC contrast at M=1e7 Msun, r_h=0.8 pc:")
    for sp in ["zero", "low_0.1", "high_0.8"]:
        r1 = simulate_cluster_vec(1e7, 0.8, spin_mode=sp, t_avail=10000.0, single_seed=True,  n_realizations=500, seed=7)
        rN = simulate_cluster_vec(1e7, 0.8, spin_mode=sp, t_avail=10000.0, single_seed=False, n_realizations=300, seed=7)
        print(f"    {sp:8s}: Single-seed P={r1['P_1000']:.3f} | Full-reservoir P={rN['P_1000']:.3f} (mean_att={rN['mean_attempts']:.0f})")
        if sp == "high_0.8":
            assert r1["P_1000"] < 0.01 and rN["P_1000"] > 0.50
    print(f"  [Section 5 elapsed: {time.time()-t5:.1f}s]")

    # --- SECTION 6: Runaway Wedge, Mass Scaling, Sensitivity & Nested 108->1728 Ensemble ---
    print("\n[6] RUNAWAY WEDGE, SENSITIVITY HIERARCHY & NESTED 108->1,728-MODEL ENSEMBLE")
    t6 = time.time()
    base_kw = dict(f_g0=0.0, Z=0.002, t_avail=10000.0, potential="king_W7", recoil_mode="HLZ",
                   pairing="sum4", df_mode="radial_df", evol_mode="henon_se_gas")
    print("  6a. Runaway wedge in (v0, rho_h0) [km/s]:")
    for rho in [1e5, 3e5, 1e6, 3e6, 1e7, 1e8]:
        vl_lo, vh_lo, pk_lo = find_v0_window(rho_h0=rho, spin_mode="low_0.1", **base_kw)
        vl_hi, vh_hi, pk_hi = find_v0_window(rho_h0=rho, spin_mode="high_0.8", **base_kw)
        print(f"    rho_h0={rho:7.1e}: low_0.1 [{vl_lo:5.1f}, {vh_lo:6.1f}] (P_pk={pk_lo:.2f}) | high_0.8 [{vl_hi:5.1f}, {vh_hi:6.1f}] (ratio={vl_hi/vl_lo:.2f}x)")

    print("  6b. Mass scaling at 10 Gyr (M_cl0 = 3e5 .. 3e8 Msun):")
    for Mcl in [3e5, 5e5, 1e6, 3e6, 1e7, 3e7, 1e8, 3e8]:
        v_lo = find_v0_50_fixed_M(M_cl0=Mcl, spin_mode="low_0.1", **base_kw)
        v_hi = find_v0_50_fixed_M(M_cl0=Mcl, spin_mode="high_0.8", **base_kw)
        r_lo = G_PC_KMS2_MSUN * Mcl / (v_lo**2) if not math.isnan(v_lo) else float("nan")
        print(f"    M_cl0={Mcl:7.1e}: v0_50(low)={v_lo:6.1f} km/s (r_h0={r_lo:4.2f} pc) | v0_50(hi0.8)={v_hi:6.1f} km/s (ratio={v_hi/v_lo:.2f}x)")

    baseM = dict(M_cl0=1e7, spin_mode="low_0.1", **base_kw)
    v_base = find_v0_50_fixed_M(**baseM)
    print(f"\n  6c. One-at-a-time modeling sensitivity at M_cl0=1e7 Msun (baseline v0_50 = {v_base:.1f} km/s):")
    sens_checks = [
        ("Central potentials (Plum/King/BH-DP/SO)", "potential", ["plummer_central", "king_W7", "breen_heggie_dp", "stone_ostriker"]),
        ("Virial 2*sigma_3D convention",            "potential", ["plummer_virial"]),
        ("Recoil fits (HLZ / noCross / gwModel)",   "recoil_mode", ["HLZ", "HLZ_noCross", "gwModel_proxy"]),
        ("Birth spin (zero..high_0.8)",             "spin_mode", ["zero", "low_0.1", "med_0.5", "unif_1.0", "high_0.8"]),
        ("Pairing (sum4 / random / m2_6.7)",        "pairing", ["sum4", "random", "m2_6.7"]),
        ("DF return mode at 1e7 Msun",              "df_mode", ["instant", "fragione_fixed", "radial_df", "antonini_circ"]),
        ("Evolution (static/Henon/nu035/nu070)",    "evol_nu", [("static",0.0), ("henon_only",0.0), ("henon_se_gas",0.035), ("henon_se_gas",0.07)]),
        ("Metallicity Z (2e-4 / 2e-3 / 2e-2)",      "Z", [0.0002, 0.002, 0.02]),
        ("Single-seed N_eff=1 (low_0.1 / high_0.8)","single_spin", ["low_0.1", "high_0.8"]),
    ]
    for label, key, vals in sens_checks:
        out = []
        for val in vals:
            kw = dict(baseM)
            if key == "single_spin":
                kw["spin_mode"] = val; kw["single_seed"] = True
            elif key == "evol_nu":
                kw["evol_mode"], kw["nu_se"] = val
            else:
                kw[key] = val
            if kw == baseM:
                out.append(v_base)
            else:
                out.append(find_v0_50_fixed_M(**kw))
        s_vals = ", ".join(f"{v:.1f}" for v in out)
        fac = max(out)/min(out) if len(out) > 1 else out[0]/v_base
        print(f"    {label:42s}: [{s_vals}] km/s  (factor {fac:.2f}x)")

    print("\n  6d. Massive-NSC DF throttling (M_cl0 = 1e8 Msun):")
    for t_av in [3000.0, 10000.0]:
        vals_df = {}
        for dfm in ["instant", "fragione_fixed", "radial_df", "antonini_circ"]:
            v50 = find_v0_50_fixed_M(M_cl0=1e8, spin_mode="low_0.1", **{**base_kw, "t_avail": t_av, "df_mode": dfm})
            p25 = predict_nsc_semianalytic(1e8, 2.5, spin_mode="low_0.1", **{**base_kw, "t_avail": t_av, "df_mode": dfm})["P_1000"]
            vals_df[dfm] = (v50, p25)
        print(f"    t={t_av/1000:2.0f} Gyr: " + " | ".join(f"{k}:v50={v[0]:.1f},P(2.5pc)={v[1]:.2f}" for k, v in vals_df.items()))
        if t_av == 3000.0:
            assert vals_df["instant"][1] > 0.90 and vals_df["radial_df"][1] < 0.05

    # 6e. Full Nested Cross-Prescription Ensemble (108 conditional core + 1,728 full 7-axis factorial) & Variance Decomposition!
    print("\n  6e. Nested Cross-Prescription Ensemble at M_cl0=1e7 Msun (108 conditional core; 1,728 7-axis factorial) & Variance Decomposition:")
    # Full 7-axis factorial (1,728 models: 4 pot x 2 rec x 3 pair x 2 bracketing DF x 3 spin x 3 Z x 4 evol)
    all_rows = []
    for Zv in [0.0002, 0.002, 0.02]:
        for sp in ["low_0.1", "unif_1.0", "high_0.8"]:
            for pair in ["sum4", "random", "m2_6.7"]:
                for rec in ["HLZ", "gwModel_proxy"]:
                    lnmc = 25000 if (Zv == 0.002 and pair in ("sum4", "random")) else 12000
                    for pot in ["plummer_central", "king_W7", "stone_ostriker", "plummer_virial"]:
                        for dfm in ["radial_df", "instant"]:
                            for ev_lbl, ev_mode, nu in [
                                ("static", "static", 0.0),
                                ("henon_only", "henon_only", 0.0),
                                ("henon_nu035", "henon_se_gas", 0.035),
                                ("henon_nu070", "henon_se_gas", 0.07),
                            ]:
                                v50 = find_v0_50_fixed_M(
                                    M_cl0=1e7, fast=True, lo_init=90.0, hi_init=430.0,
                                    f_g0=0.0, Z=Zv, t_avail=10000.0, lib_n_mc=lnmc,
                                    potential=pot, recoil_mode=rec, pairing=pair, df_mode=dfm,
                                    spin_mode=sp, evol_mode=ev_mode, nu_se=nu
                                )
                                all_rows.append((dict(pot=pot, rec=rec, pair=pair, dfm=dfm, sp=sp, Z=Zv, ev=ev_lbl), v50))

    # Build 108-model conditional core by reusing the 72 exact matching models from all_rows + 36 antonini_circ models
    sub_108 = [(m, v) for m, v in all_rows if m["ev"] == "henon_nu070" and m["Z"] == 0.002
               and m["pair"] in ("sum4", "random") and m["pot"] != "plummer_virial"]
    for pot in ["plummer_central", "king_W7", "stone_ostriker"]:
        for rec in ["HLZ", "gwModel_proxy"]:
            for pair in ["sum4", "random"]:
                for sp in ["low_0.1", "unif_1.0", "high_0.8"]:
                    v50 = find_v0_50_fixed_M(
                        M_cl0=1e7, fast=True, lo_init=90.0, hi_init=430.0,
                        f_g0=0.0, Z=0.002, t_avail=10000.0,
                        potential=pot, recoil_mode=rec, pairing=pair, df_mode="antonini_circ",
                        spin_mode=sp, evol_mode="henon_se_gas", nu_se=0.07
                    )
                    sub_108.append((dict(pot=pot, rec=rec, pair=pair, dfm="antonini_circ", sp=sp, Z=0.002, ev="henon_nu070"), v50))

    def _sum_ens(lbl, rows):
        vals = np.array([v for _, v in rows if not math.isnan(v)])
        med = float(np.median(vals))
        q25, q75 = np.percentile(vals, [25, 75])
        q10, q90 = np.percentile(vals, [10, 90])
        hiqr = 0.5 * (q75 - q25) / med * 100.0
        print(f"    {lbl:50s} (N={len(vals):4d}): med={med:5.1f} | IQR=[{q25:5.1f},{q75:5.1f}] (+-{hiqr:4.1f}%) | "
              f"10-90=[{q10:5.1f},{q90:5.1f}] | full=[{vals.min():5.1f},{vals.max():5.1f}] ({vals.max()/vals.min():.2f}x)")
        return med, q25, q75, hiqr

    sub_216   = [(m, v) for m, v in all_rows if m["ev"]=="henon_nu070" and m["pair"] in ("sum4","random") and m["pot"]!="plummer_virial"]
    sub_324   = [(m, v) for m, v in all_rows if m["ev"]=="henon_nu070" and m["pot"]!="plummer_virial"]
    sub_432   = [(m, v) for m, v in all_rows if m["ev"]=="henon_nu070"]
    sub_972   = [(m, v) for m, v in all_rows if m["ev"] in ("henon_only","henon_nu035","henon_nu070") and m["pot"]!="plummer_virial"]
    sub_1296  = [(m, v) for m, v in all_rows if m["pot"]!="plummer_virial"]
    sub_1728  = all_rows

    m108  = _sum_ens("1. Cond. 108 (nu=0.07, Z=2e-3, sum4/rnd, central)", sub_108)
    _sum_ens("2. + Metallicity Z in [2e-4, 2e-2] (216)", sub_216)
    _sum_ens("3. + Steep pairing m2_6.7 (324)", sub_324)
    _sum_ens("4. + Virial 2*sigma_3D convention (432)", sub_432)
    _sum_ens("5. Evolving wind-ret nu in [0,0.035,0.07] (972)", sub_972)
    _sum_ens("6. All evol incl. static, central pot (1296)", sub_1296)
    m1728 = _sum_ens("7. GRAND 7-AXIS FACTORIAL ENSEMBLE (1728 models)", sub_1728)
    assert m108[3] < 8.5 and m1728[3] > 18.0

    # Balanced-factorial ANOVA variance decomposition (first-order Sobol indices + interactions) of ln(v0_50)
    valid_v = [(m, math.log(v)) for m, v in all_rows if not math.isnan(v)]
    y_all = np.array([y for _, y in valid_v])
    y_bar = float(np.mean(y_all))
    tot_var = float(np.var(y_all))
    ss_tot = tot_var * len(valid_v)
    print("    Balanced-factorial ANOVA variance decomposition of ln(v0_50) across all 1,728 models (main effects = 1st-order Sobol):")
    r2_map = {}
    anova_keys = ["ev", "pair", "pot", "sp", "Z", "rec", "dfm"]
    for key in anova_keys:
        grps = {}
        for m, y in valid_v:
            grps.setdefault(m[key], []).append(y)
        means = {k: float(np.mean(vs)) for k, vs in grps.items()}
        r2 = float(np.var([means[m[key]] for m, _ in valid_v])) / tot_var
        r2_map[key] = r2
        fac = math.exp(max(means.values()) - min(means.values()))
        print(f"      {key:5s}: R^2={r2*100:5.1f}% | mean max/min={fac:.2f}x | " +
              ", ".join(f"{k}:{math.exp(v):.1f}" for k, v in sorted(means.items(), key=lambda kv: kv[1])))
    # Main-effect sum, 2-way interactions, and contrast splits (virial vs central; m2_6.7 vs sum4/random)
    sum_main = sum(r2_map.values())
    inter_2way = []
    for i_a in range(len(anova_keys)):
        for i_b in range(i_a + 1, len(anova_keys)):
            ka, kb = anova_keys[i_a], anova_keys[i_b]
            grps2 = {}
            for m, y in valid_v:
                grps2.setdefault((m[ka], m[kb]), []).append(y)
            ss_ab = sum(len(vs) * (float(np.mean(vs)) - y_bar)**2 for vs in grps2.values())
            inter_2way.append((ss_ab / ss_tot - r2_map[ka] - r2_map[kb], f"{ka}x{kb}"))
    inter_2way.sort(reverse=True)
    grps_vc = {"central": [], "virial": []}
    grps_pr = {"mod": [], "steep": []}
    for m, y in valid_v:
        grps_vc["virial" if m["pot"] == "plummer_virial" else "central"].append(y)
        grps_pr["steep" if m["pair"] == "m2_6.7" else "mod"].append(y)
    r2_vir = sum(len(vs) * (float(np.mean(vs)) - y_bar)**2 for vs in grps_vc.values()) / ss_tot
    r2_steep = sum(len(vs) * (float(np.mean(vs)) - y_bar)**2 for vs in grps_pr.values()) / ss_tot
    print(f"      Main-effect sum = {sum_main*100:.1f}% | Interactions = {(1.0-sum_main)*100:.1f}% (top 2-way: {inter_2way[0][1]}={inter_2way[0][0]*100:.1f}%)")
    print(f"      Contrast splits: pot({r2_map['pot']*100:.1f}%) = virial_vs_central({r2_vir*100:.1f}%) + within_central({(r2_map['pot']-r2_vir)*100:.1f}%) | "
          f"pair({r2_map['pair']*100:.1f}%) = m2_6.7_vs_mod({r2_steep*100:.1f}%) + sum4_vs_rnd({(r2_map['pair']-r2_steep)*100:.2f}%)")
    assert (r2_map["ev"] + r2_map["pair"] + r2_map["pot"]) > 0.80
    print(f"  [Section 6 elapsed: {time.time()-t6:.1f}s]")

    # --- SECTION 7: Fragione et al. (2022) Diagnostic Comparison & Mismatch Breakdown ---
    print("\n[7] FRAGIONE ET AL. (2022) DIAGNOSTIC BREAKDOWN (EXPLAINING PREVIOUS MISMATCHES)")
    t7 = time.time()
    print("  Fragione+ 2022 Table 2 (10^4 runs; header >800 Msun, caption >1000 Msun):")
    print("    Model 1 (Z=1e-4, static, chi=0): 2.9e-3 | Model 1E (Z=1e-4, Henon-only, chi=0): 1.1e-3 | Model 8 (Geneva high-spin): 0 (<1e-4)")

    # 7a. Reproduce previous submission's Section 7 setup explicitly
    rng_s = np.random.default_rng(77)
    logM_g = np.linspace(8.5, 11.5, 300); M_g = 10.0**logM_g; Mc = 10.0**11.14
    w_g = (M_g / Mc)**(1.0 - 1.43) * np.exp(-M_g / Mc); w_g /= w_g.sum()
    idx_g = rng_s.choice(len(M_g), size=1500, p=w_g)
    logM_prev = 6.15 + 1.00 * (logM_g[idx_g] - 9.45) + rng_s.normal(0.0, 0.4, size=1500)
    logr_prev = math.log10(3.31) + 0.321 * (logM_prev - 6.45) + rng_s.normal(0.0, 0.3, size=1500)
    M_prev, r_prev = 10.0**logM_prev, (4.0/3.0)*(10.0**logr_prev)
    print("  7a. Previous submission's Section 7 setup (Z=2e-3, offset logM & 4/3*r_eff, M1E erroneously had SE mass loss):")
    for lbl, kw in [
        ("Prev M1  (static, chi=0, Z=2e-3)",             dict(single_seed=True,  evol_mode="static",       spin_mode="zero",     df_mode="fragione_fixed", potential="stone_ostriker")),
        ("Prev M1E (BUG: henon_se_gas nu=0.07!)",      dict(single_seed=True,  evol_mode="henon_se_gas", spin_mode="zero",     df_mode="fragione_fixed", potential="stone_ostriker")),
        ("Prev M8  (static, chi=0.8, std HLZ)",        dict(single_seed=True,  evol_mode="static",       spin_mode="high_0.8", df_mode="fragione_fixed", potential="stone_ostriker")),
        ("Full-reservoir evolving (low_0.1, Derived)", dict(single_seed=False, evol_mode="henon_se_gas", spin_mode="low_0.1",  df_mode="radial_df",      potential="king_W7")),
        ("Full-reservoir evolving (high_0.8, Derived)",dict(single_seed=False, evol_mode="henon_se_gas", spin_mode="high_0.8", df_mode="radial_df",      potential="king_W7")),
    ]:
        if kw["single_seed"]:
            pm = float(np.mean([predict_prev_heuristic(float(m), float(r), f_g0=0.0, Z=0.002, t_avail=10000.0, **kw)
                                for m, r in zip(M_prev, r_prev)]))
        else:
            pm = float(np.mean([predict_nsc_semianalytic(float(m), float(r), f_g0=0.0, Z=0.002, t_avail=10000.0, n_t_nodes=20, max_eval=1200, **kw)["P_1000"]
                                for m, r in zip(M_prev, r_prev)]))
        print(f"    {lbl:46s}: {pm*100:6.3f}%  ({pm:.3e})")

    # 7b. Direct 10^4-realization MC of Fragione+ 2022 Eqs (7)-(9), (15)-(25), (32)-(37) across scatter & Eq. 3 ambiguity
    print("  7b. Direct 10^4-realization MC of Fragione+ 2022 Eqs (7)-(9),(15)-(25),(32)-(37) (Z=1e-4, m_target=800 Msun):")
    for pop_m in ["fitscatter", "fullscatter"]:
        for pot_m in ["stone_ostriker", "fragione_eq3b"]:
            r1  = run_fragione_direct_mc(10000, "1",  pop_m, pot_m, "zero",     "HLZ",                  800.0, seed=42)
            r1e = run_fragione_direct_mc(10000, "1E", pop_m, pot_m, "zero",     "HLZ",                  800.0, seed=43)
            r8s = run_fragione_direct_mc(10000, "1",  pop_m, pot_m, "high_0.8", "HLZ",                  800.0, seed=44)
            r8i = run_fragione_direct_mc(10000, "1",  pop_m, pot_m, "high_0.8", "HLZ_inverted_noCross", 800.0, seed=45)
            print(f"    [{pop_m:11s} | {pot_m:14s}] M1={r1[2]:.2e} (>100:{r1[0]:.2e}) | M1E(HenonOnly)={r1e[2]:.2e} | "
                  f"M8(std)={r8s[2]:.2e} | M8(invHLZ)={r8i[2]:.2e}")
    print(f"  [Section 7 elapsed: {time.time()-t7:.1f}s]")

    # --- SECTION 8: Real Observational Nuclear Star Clusters (Expanded + Consistent nu_se) ---
    print("\n[8] REAL OBSERVATIONAL NUCLEAR STAR CLUSTERS (Neumayer+ 2020 N=120 & Georgiev+ 2016 N=227)")
    t8 = time.time()
    n20_all   = [(m, r) for _, m, r, _, _ in NEUMAYER2020_DEDUP]
    n20_early = [(m, r) for _, m, r, t, _ in NEUMAYER2020_DEDUP if t == "E"]
    n20_late  = [(m, r) for _, m, r, t, _ in NEUMAYER2020_DEDUP if t == "L"]

    # 8a. Self-consistent forward+backward nu_se coupling & Hénon backward floor sensitivity
    print("  8a. Consistent forward+backward nu_se coupling & Hénon floor sensitivity (fiducial king_W7, HLZ, sum4, radial_df, Z=0.002, low_0.1):")
    fid_lo_cache = {}
    for cname, samp in [("Neumayer20_all (N=120)", n20_all), ("Georgiev16_all (N=227)", GEORGIEV2016_ALL)]:
        print(f"    Sample: {cname}")
        for nu in [0.0, 0.035, 0.07]:
            ev = "henon_only" if nu == 0.0 else "henon_se_gas"
            p_pres, p_se, p_h05, p_h02, p_h01 = [], [], [], [], []
            for mnsc, reff in samp:
                rh_obs = (4.0/3.0) * reff
                p_pres.append(predict_nsc_semianalytic(mnsc, rh_obs, evol_mode=ev, nu_se=nu, n_t_nodes=16, max_eval=600)["P_1000"])
                M_se, r_se, _ = backward_evolve_birth(mnsc, rh_obs, t_age=10000.0, nu_se=nu, include_henon=False)
                p_se.append(predict_nsc_semianalytic(M_se, r_se, evol_mode=ev, nu_se=nu, n_t_nodes=16, max_eval=600)["P_1000"])
                for fl, lst in [(0.5, p_h05), (0.2, p_h02), (0.1, p_h01)]:
                    M_h, r_h, _ = backward_evolve_birth(mnsc, rh_obs, t_age=10000.0, nu_se=nu, r_h_floor=fl, include_henon=True)
                    lst.append(predict_nsc_semianalytic(M_h, r_h, evol_mode=ev, nu_se=nu, n_t_nodes=16, max_eval=600)["P_1000"])
            if nu == 0.07:
                fid_lo_cache[cname.split()[0]] = {
                    "present_day": np.array(p_pres),
                    "se_birth": np.array(p_se),
                    "henon_birth_10Gyr": np.array(p_h02),
                }
            print(f"      nu_se={nu:.3f}: present_day={np.mean(p_pres)*100:5.1f}% | se_birth={np.mean(p_se)*100:5.1f}% | "
                  f"henon_birth(floor 0.5/0.2/0.1pc)={np.mean(p_h05)*100:5.1f}%/{np.mean(p_h02)*100:5.1f}%/{np.mean(p_h01)*100:5.1f}%")

    # 8b. Expanded 11-prescription bracket (core 6 + Z=2e-4, m2_6.7, plummer_virial) across all 3 birth conversions
    print("\n  8b. Expanded 11-prescription bracket across 3 birth-structure conversions (nu_se=0.07 forward):")
    prescriptions = [
        ("opt_Zlo",     dict(spin_mode="low_0.1",  recoil_mode="gwModel_proxy", potential="stone_ostriker",  df_mode="instant",       pairing="sum4",   Z=0.0002)),
        ("opt_core",    dict(spin_mode="low_0.1",  recoil_mode="gwModel_proxy", potential="stone_ostriker",  df_mode="instant",       pairing="sum4",   Z=0.002)),
        ("fid_lo",      dict(spin_mode="low_0.1",  recoil_mode="HLZ",           potential="king_W7",         df_mode="radial_df",     pairing="sum4",   Z=0.002)),
        ("fid_gwm",     dict(spin_mode="low_0.1",  recoil_mode="gwModel_proxy", potential="king_W7",         df_mode="radial_df",     pairing="sum4",   Z=0.002)),
        ("fid_uni",     dict(spin_mode="unif_1.0", recoil_mode="HLZ",           potential="king_W7",         df_mode="radial_df",     pairing="sum4",   Z=0.002)),
        ("fid_hi",      dict(spin_mode="high_0.8", recoil_mode="HLZ",           potential="king_W7",         df_mode="radial_df",     pairing="sum4",   Z=0.002)),
        ("fid_vir",     dict(spin_mode="low_0.1",  recoil_mode="HLZ",           potential="plummer_virial",  df_mode="radial_df",     pairing="sum4",   Z=0.002)),
        ("fid_m2_67",   dict(spin_mode="low_0.1",  recoil_mode="HLZ",           potential="king_W7",         df_mode="radial_df",     pairing="m2_6.7", Z=0.002)),
        ("pess_cent",   dict(spin_mode="high_0.8", recoil_mode="HLZ",           potential="plummer_central", df_mode="antonini_circ", pairing="random", Z=0.02)),
        ("pess_m2_67",  dict(spin_mode="high_0.8", recoil_mode="HLZ",           potential="plummer_central", df_mode="radial_df",     pairing="m2_6.7", Z=0.02)),
        ("pess_all",    dict(spin_mode="high_0.8", recoil_mode="HLZ",           potential="plummer_virial",  df_mode="radial_df",     pairing="m2_6.7", Z=0.02)),
    ]
    core_keys = ["opt_core", "fid_lo", "fid_gwm", "fid_uni", "fid_hi", "pess_cent"]
    cent_keys = ["opt_Zlo", "opt_core", "fid_lo", "fid_gwm", "fid_uni", "fid_hi", "fid_m2_67", "pess_cent", "pess_m2_67"]

    # Compute per-cluster probabilities once for Neumayer20_all and slice early/late (avoids redundant work)
    n20_is_early = np.array([t == "E" for _, _, _, t, _ in NEUMAYER2020_DEDUP], dtype=bool)
    n20_is_late  = ~n20_is_early
    real_summary = {}

    def _eval_catalog_vecs(sample, cache_key):
        out = {}
        cached_fid = fid_lo_cache.get(cache_key, {})
        for ecase in ["present_day", "se_birth", "henon_birth_10Gyr"]:
            out[ecase] = {}
            birth_coords = []
            for mnsc, reff in sample:
                rh_obs = (4.0/3.0) * reff
                if ecase == "present_day": M0, r0 = mnsc, rh_obs
                elif ecase == "se_birth": M0, r0, _ = backward_evolve_birth(mnsc, rh_obs, t_age=10000.0, include_henon=False)
                else: M0, r0, _ = backward_evolve_birth(mnsc, rh_obs, t_age=10000.0, include_henon=True)
                birth_coords.append((M0, r0))
            for pname, pkw in prescriptions:
                if pname == "fid_lo" and ecase in cached_fid:
                    out[ecase][pname] = cached_fid[ecase]
                else:
                    out[ecase][pname] = np.array([
                        predict_nsc_semianalytic(M0, r0, f_g0=0.0, t_avail=10000.0, evol_mode="henon_se_gas",
                                                 n_t_nodes=16, max_eval=600, **pkw)["P_1000"]
                        for M0, r0 in birth_coords
                    ])
        return out

    n20_vecs = _eval_catalog_vecs(n20_all, "Neumayer20_all")
    g16_vecs = _eval_catalog_vecs(GEORGIEV2016_ALL, "Georgiev16_all")

    for cname, vecs, mask in [
        ("Neumayer20_all",   n20_vecs, np.ones(len(n20_all), dtype=bool)),
        ("Neumayer20_early", n20_vecs, n20_is_early),
        ("Neumayer20_late",  n20_vecs, n20_is_late),
        ("Georgiev16_all",   g16_vecs, np.ones(len(GEORGIEV2016_ALL), dtype=bool)),
    ]:
        print(f"    Sample: {cname} (N={int(np.sum(mask))})")
        all_vals_sample = []
        for ecase in ["present_day", "se_birth", "henon_birth_10Gyr"]:
            res_p = {pname: float(np.mean(vecs[ecase][pname][mask])) for pname, _ in prescriptions}
            real_summary[(cname, ecase)] = res_p
            all_vals_sample.extend(res_p.values())
            c_min = min(res_p[k] for k in core_keys); c_max = max(res_p[k] for k in core_keys)
            p_min = min(res_p[k] for k in cent_keys); p_max = max(res_p[k] for k in cent_keys)
            a_min = min(res_p.values()); a_max = max(res_p.values())
            print(f"      {ecase:18s}: fid_lo={res_p['fid_lo']*100:4.1f}% gwm={res_p['fid_gwm']*100:4.1f}% "
                  f"uni={res_p['fid_uni']*100:4.1f}% hi={res_p['fid_hi']*100:4.1f}% vir={res_p['fid_vir']*100:4.1f}% "
                  f"m2_67={res_p['fid_m2_67']*100:4.1f}% | core=[{c_min*100:4.1f}%,{c_max*100:4.1f}%] "
                  f"cent=[{p_min*100:4.1f}%,{p_max*100:4.1f}%] full=[{a_min*100:4.1f}%,{a_max*100:4.1f}%]")
        print(f"      --> Unconditional range across all 3 birth conversions & all 11 prescriptions: "
              f"[{min(all_vals_sample)*100:4.1f}%, {max(all_vals_sample)*100:4.1f}%]")

    assert 0.04 < real_summary[("Neumayer20_all", "se_birth")]["fid_lo"] < 0.14
    assert real_summary[("Neumayer20_late", "se_birth")]["fid_lo"] > real_summary[("Neumayer20_early", "se_birth")]["fid_lo"]

    # 8c. Named benchmark real NSCs
    print("\n  8c. Named Benchmark Real NSCs (present_day vs se_birth):")
    bench = {"Milky Way", "M31", "M32", "M33", "IC342", "NGC205", "NGC404", "NGC1566", "VCC1242/NGC4474", "NGC5102"}
    bench_out = {}
    for name, mnsc, reff, tp, src in NEUMAYER2020_DEDUP:
        if name in bench:
            rh_obs = (4.0/3.0) * reff
            M0_se, r0_se, _ = backward_evolve_birth(mnsc, rh_obs, t_age=10000.0, include_henon=False)
            p_now = predict_nsc_semianalytic(mnsc, rh_obs, spin_mode="low_0.1")["P_1000"]
            p_se_lo = predict_nsc_semianalytic(M0_se, r0_se, spin_mode="low_0.1")["P_1000"]
            p_se_hi = predict_nsc_semianalytic(M0_se, r0_se, spin_mode="high_0.8")["P_1000"]
            bench_out[name] = (p_now, p_se_hi, p_se_lo)
            print(f"    {name:16s} ({tp}) logM={math.log10(mnsc):.2f} reff={reff:5.2f} pc: "
                  f"P_now={p_now:.3f} | P_seBirth(hi0.8..lo0.1)=[{p_se_hi:.3f}, {p_se_lo:.3f}]")
    assert bench_out["Milky Way"][2] > 0.85 and bench_out["Milky Way"][1] > 0.30
    assert bench_out["M33"][0] < 0.01 and bench_out["M33"][2] < 0.01
    assert bench_out["NGC1566"][2] > 0.95
    print(f"  [Section 8 elapsed: {time.time()-t8:.1f}s]")

    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED! Total runtime: {time.time() - t_start:.2f}s")
    print("=" * 84)

if __name__ == "__main__":
    main()
