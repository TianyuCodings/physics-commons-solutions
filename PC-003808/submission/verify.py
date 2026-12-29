#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-003808 (PC-3808, Issue #11753 revised):
Single-dominant-star growth versus fragmentation in high-inflow heavy-seed halos.

Uses Python 3 stdlib, numpy, and scipy only; no network calls.
Reproduces every analytical identity, continuous 1-zone thermal evolution,
continuity verification across Z_bif,hor, regime boundary, literature error audit,
benchmark comparison (including Chon & Omukai 2020 and 2025), closure-bracketed
SEEDZ re-evaluation, and parameter sensitivity band reported in SOLUTION.md.
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import time
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import solve_ivp

t_start = time.time()

# =====================================================================
# 0. FUNDAMENTAL PHYSICAL CONSTANTS (CGS) & PRIMORDIAL COMPOSITION
# =====================================================================
G = 6.67430e-8
kB = 1.380649e-16
mH = 1.6735575e-24
c_light = 2.99792458e10
h_planck = 6.62607015e-27
me = 9.1093837e-28
sigma_SB = 5.6703744e-5
eV_erg = 1.602176634e-12
Msun = 1.98847e33
Rsun = 6.957e10
Lsun = 3.828e33
pc = 3.085677581e18
au = 1.495978707e13
yr = 3.15576e7
Myr = 1.0e6 * yr

# Primordial H+He composition (Y = 0.25 -> y_He = 0.08333; Omukai et al. 2008; Matsukoba et al. 2019)
y_He = 0.08333
mu_H = 1.0 + 4.0 * y_He          # 1.33332 mH per H nucleus
n_t_per_nH = 1.0 + y_He          # 1.08333 total particles per H nucleus (atomic)
mu_atom = mu_H / n_t_per_nH      # 1.23076 mean molecular weight (atomic)
yC_sol = 0.927e-4                # Omukai et al. (2008) gas-phase C/H at Z = Zsun
yO_sol = 3.568e-4                # Omukai et al. (2008) gas-phase O/H at Z = Zsun
E_H_nuc = 6.0e18                 # erg/g of H burned (CNO cycle minus ~5% neutrino loss)
X_ini_prim = 0.7516              # Nandal & Chon (2026) Table 1
tau_Edd_0 = 0.2 * E_H_nuc / (4.0 * np.pi * G * c_light)  # 1.512 Myr in seconds

def cs_gas(T, gamma=5.0/3.0, mu=mu_atom):
    return np.sqrt(gamma * kB * T / (mu * mH))

def R_SMS(M_msun):
    """Bloated supergiant SMS radius: 260 Rsun * (M/Msun)^{1/2} (Hosokawa et al. 2013; Klessen & Glover 2023)."""
    return 260.0 * Rsun * np.sqrt(max(M_msun, 1.0))

def R_ZAMS(M_msun):
    """Compact ZAMS VMS/SMS radius: 0.97 Rsun * (M/Msun)^{0.57} (Reinoso et al. 2023)."""
    return 0.97 * Rsun * (max(M_msun, 1.0)**0.57)

def beta_esc(tau):
    """Jeans-scale Sobolev/LVG line photon escape probability (Omukai 2000; Omukai et al. 2005)."""
    if tau < 1e-4:
        return 1.0 - 0.5 * tau
    return (1.0 - np.exp(-tau)) / tau

# =====================================================================
# SECTION 1: PARSEC-SCALE THERMAL BIFURCATION & CONTINUOUS 1-ZONE ODE
# =====================================================================
def L_CII(nH, T, Z, opt_depth=False):
    """Santoro & Shull (2006) Sec. 2.2.1 2-level [C II] 157.74 um cooling (erg cm^-3 s^-1)."""
    nC = Z * yC_sol * nH
    if nC <= 0.0:
        return 0.0
    E21 = 1.259e-14
    A21 = 2.4e-6
    lam = 157.74e-4
    T100 = T / 100.0
    gam21 = 8.0e-10 * (T100**0.07)
    gam12 = 2.0 * gam21 * np.exp(-E21 / (kB * T))
    if not opt_depth:
        return (gam12 * A21 * E21 * nC) / (gam21 + gam12 + A21 / nH)
    rho = mu_H * mH * nH
    lam_J = cs_gas(T) * np.sqrt(np.pi / (G * rho))
    dv = np.sqrt(2.0 * kB * T / (12.0 * mH))
    f2 = (nH * gam12) / (nH * (gam12 + gam21) + A21)
    f1 = 1.0 - f2
    tau = (lam**3 * A21 / (8.0 * np.pi * np.sqrt(np.pi) * dv)) * max(nC * (2.0 * f1 - f2), 0.0) * (0.5 * lam_J)
    Aeff = beta_esc(tau) * A21
    return (gam12 * Aeff * E21 * nC) / (gam21 + gam12 + Aeff / nH)

def L_OI(nH, T, Z, opt_depth=False):
    """Santoro & Shull (2006) Sec. 2.2.2 3-level [O I] 3P cooling (erg cm^-3 s^-1)."""
    nO = Z * yO_sol * nH
    if nO <= 0.0:
        return 0.0
    T100 = T / 100.0
    E21 = 227.7 * kB
    E31 = 326.7 * kB
    E32 = (326.7 - 227.7) * kB
    A21, A31, A32 = 8.9e-5, 1.0e-10, 1.7e-5
    lam21, lam32 = 63.18e-4, 145.53e-4
    gam21 = 9.2e-11 * (T100**0.67)
    gam31 = 4.3e-11 * (T100**0.80)
    gam32 = 1.1e-10 * (T100**0.44)
    gam12 = 0.6 * gam21 * np.exp(-E21 / (kB * T))
    gam13 = 0.2 * gam31 * np.exp(-E31 / (kB * T))
    gam23 = (1.0 / 3.0) * gam32 * np.exp(-E32 / (kB * T))
    b21, b32 = 1.0, 1.0
    if opt_depth:
        rho = mu_H * mH * nH
        lam_J = cs_gas(T) * np.sqrt(np.pi / (G * rho))
        dv = np.sqrt(2.0 * kB * T / (16.0 * mH))
    for _ in range(2 if opt_depth else 1):
        Ae21, Ae32 = b21 * A21, b32 * A32
        C12, C21 = nH * gam12, nH * gam21 + Ae21
        C13, C31 = nH * gam13, nH * gam31 + A31
        C23, C32 = nH * gam23, nH * gam32 + Ae32
        a, b, c = C12, -(C21 + C23), C32
        d, e, f = C13, C23, -(C31 + C32)
        det = b * f - c * e
        r2 = (-a * f + c * d) / det
        r3 = (-b * d + a * e) / det
        inv_s = 1.0 / (1.0 + r2 + r3)
        f1, f2, f3 = inv_s, r2 * inv_s, r3 * inv_s
        if opt_depth:
            tau21 = (lam21**3 * A21 / (8.0 * np.pi * np.sqrt(np.pi) * dv)) * max(nO * (0.6 * f1 - f2), 0.0) * (0.5 * lam_J)
            tau32 = (lam32**3 * A32 / (8.0 * np.pi * np.sqrt(np.pi) * dv)) * max(nO * ((1.0 / 3.0) * f2 - f3), 0.0) * (0.5 * lam_J)
            b21, b32 = beta_esc(tau21), beta_esc(tau32)
    return nO * (f2 * b21 * A21 * E21 + f3 * (A31 * E31 + b32 * A32 * E32))

def x_e_atomic(nH, T):
    """Omukai et al. (2008) freeze-out x_e = 1.2e-3 nH^{-1/2} + collisional ionization equilibrium."""
    xe_rec = 1.2e-3 / np.sqrt(max(nH, 1.0))
    k_ci = 5.85e-11 * np.sqrt(T) * np.exp(-157809.1 / T) / (1.0 + np.sqrt(T / 1e5))
    alpha_B = 2.59e-13 * (T / 1e4)**(-0.7)
    xe_eq = k_ci / (k_ci + alpha_B)
    return max(xe_rec, xe_eq)

def L_Lya(nH, T):
    """Collisional Ly-alpha cooling (Cen 1992)."""
    xe = x_e_atomic(nH, T)
    Lambda_lya = 7.5e-19 * np.exp(-118348.0 / T) / (1.0 + np.sqrt(T / 1e5))
    return Lambda_lya * (xe * nH) * ((1.0 - xe) * nH)

def L_dust(nH, T, Z, T_cmb=43.6):
    """Hollenbach & McKee (1979) / Omukai et al. (2005, 2008) gas-dust collisional cooling with self-consistent Td."""
    if Z <= 0.0 or T <= T_cmb:
        return 0.0
    rho = mu_H * mH * nH
    sigma_d_g = 4.7e-2 * (Z / 1e-4)  # Inayoshi & Haiman (2014) Eq. (41), Semenov et al. (2003)
    v_th = np.sqrt(8.0 * kB * T / (np.pi * mH))
    C_gd_mass = 2.0 * kB * (n_t_per_nH / (mu_H * mH)) * (rho * sigma_d_g) * v_th * 0.35
    if C_gd_mass * (T - T_cmb) < 1e-22:
        return 0.0
    A_rad = 4.0 * sigma_SB * Z
    rad_cmb = A_rad * (4.0 * (T_cmb / 100.0)**2 / (1.0 + (T_cmb / 250.0)**2)) * (T_cmb**4)
    T_max = min(T, 1500.0)
    if T_max <= T_cmb:
        return 0.0
    Td = min(T_max, max(T_cmb, ((rad_cmb + C_gd_mass * T) / (A_rad * 4e-4 + 1e-30))**(1.0 / 6.0)))
    for _ in range(5):
        u = Td / 250.0
        den = 1.0 + u * u
        ku = 4.0 * (Td / 100.0)**2 / den
        dku = ku * (2.0 / Td - 2.0 * u / (250.0 * den))
        val = A_rad * ku * (Td**4) - rad_cmb - C_gd_mass * (T - Td)
        dval = A_rad * (dku * Td**4 + 4.0 * ku * Td**3) + C_gd_mass
        Td_new = float(np.clip(Td - val / dval, T_cmb, T_max))
        if abs(Td_new - Td) < 0.05:
            Td = Td_new
            break
        Td = Td_new
    return rho * C_gd_mass * max(T - Td, 0.0)

def Gamma_PE_net(nH, T, Z, G0=0.0):
    """Omukai et al. (2008) Eq. (17) Bakes & Tielens (1994) FUV photoelectric heating."""
    if G0 <= 0.0 or Z <= 0.0:
        return 0.0
    ne = max(x_e_atomic(nH, T) * nH, 1e-12)
    param = G0 * np.sqrt(T) / ne
    eps = (4.9e-2 / (1.0 + 4.0e-3 * (param**0.73))) + \
          (3.7e-2 * ((T / 1e4)**0.7) / (1.0 + 2.0e-4 * param))
    beta = 0.735 / (T**0.068)
    g_pe = 1.0e-24 * eps * G0 * nH
    l_pe = 4.65e-30 * (T**0.94) * (param**beta) * ne * nH
    return (g_pe - l_pe) * Z

def Gamma_comp(nH, T, f_g=1.0):
    """Free-fall compressional heating with total-potential gas fraction f_g = M_gas/M_tot."""
    rho = mu_H * mH * nH
    t_dyn = np.sqrt(f_g) * np.sqrt(3.0 * np.pi / (32.0 * G * rho))
    return (n_t_per_nH * nH * kB * T) / t_dyn

def Z_bifurcation(nH, f_g=1.0, G0=0.0):
    """Steady-state saddle-node bifurcation metallicity Z_bif(nH) where warm equilibrium ends."""
    def neg_Z(T):
        num = Gamma_comp(nH, T, f_g=f_g) - L_Lya(nH, T)
        den = (L_CII(nH, T, 1.0, opt_depth=False) + L_OI(nH, T, 1.0, opt_depth=False)) - Gamma_PE_net(nH, T, 1.0, G0=G0)
        if den <= 0.0:
            return -1e3
        return -(num / den)
    res = minimize_scalar(neg_Z, bounds=(1000.0, 10000.0), method='bounded')
    return -res.fun, res.x

def n_bif_of_Z(Z, f_g=1.0, G0=0.0):
    res_min = minimize_scalar(lambda ln: Z_bifurcation(10.0**ln, f_g=f_g, G0=G0)[0], bounds=(2.0, 6.0), method='bounded')
    Z_min = res_min.fun
    n_peak = 10.0**res_min.x
    if Z <= Z_min:
        return None, np.nan, Z_min, n_peak
    ln_b = brentq(lambda ln: Z_bifurcation(10.0**ln, f_g=f_g, G0=G0)[0] - Z, -2.0, res_min.x)
    n_b = 10.0**ln_b
    rho_b = mu_H * mH * n_b
    t_dyn_b = np.sqrt(f_g) * np.sqrt(3.0 * np.pi / (32.0 * G * rho_b)) / Myr
    return n_b, t_dyn_b, Z_min, n_peak

def Z_bif_horizon(t_life_Myr=2.0, f_g=1.0, G0=0.0):
    t_l = t_life_Myr * Myr
    n_hor = f_g * 3.0 * np.pi / (32.0 * G * mu_H * mH * t_l**2)
    Zb, Tb = Z_bifurcation(n_hor, f_g=f_g, G0=G0)
    return Zb, n_hor, Tb

def n_dust_onset(Z, T=6000.0, f_g=1.0):
    """Dust-cooling onset density (Inayoshi & Haiman 2014 Eqs. 40-43)."""
    if Z <= 0.0:
        return np.inf
    sigma_d_per_g = 4.7e-2 * (Z / 1e-4)
    cs = cs_gas(T)
    sq_rho = n_t_per_nH * np.sqrt(32.0 * G / (3.0 * np.pi * f_g)) / (2.0 * sigma_d_per_g * cs)
    return (sq_rho**2) / (mu_H * mH)

# Continuous 1-zone Lagrangian thermal evolution ODE (Omukai et al. 2005, 2008)
_track_cache = {}
def get_thermal_track(Z, f_g=1.0, G0=160.0, T_cmb=43.6, n_init=10.0, n_end=1e12):
    """
    Integrates dT/d(ln n) = (gamma-1) T - [(gamma-1)/(n_t kB)] (Lambda_net - Gamma_PE) t_dyn(n, f_g).
    Smooth and continuous in both n and Z across all metallicities.
    """
    key = (round(Z, 12), round(f_g, 4), round(G0, 2), round(T_cmb, 2), round(n_init, 2))
    if key in _track_cache:
        return _track_cache[key]
    gamma = 5.0 / 3.0
    def rhs(ln_n, y):
        T = max(y[0], T_cmb)
        nH = np.exp(ln_n)
        rho = mu_H * mH * nH
        t_dyn = np.sqrt(f_g) * np.sqrt(3.0 * np.pi / (32.0 * G * rho))
        L_lines = max(L_CII(nH, T, Z, opt_depth=True) - L_CII(nH, T_cmb, Z, opt_depth=True), 0.0) + \
                  max(L_OI(nH, T, Z, opt_depth=True) - L_OI(nH, T_cmb, Z, opt_depth=True), 0.0)
        L_net = L_Lya(nH, T) + L_lines + L_dust(nH, T, Z, T_cmb) - Gamma_PE_net(nH, T, Z, G0)
        return [(gamma - 1.0) * T - ((gamma - 1.0) / (n_t_per_nH * nH * kB)) * L_net * t_dyn]
    ln_grid = np.linspace(np.log(n_init), np.log(n_end), 400)
    sol = solve_ivp(rhs, [ln_grid[0], ln_grid[-1]], [8000.0], t_eval=ln_grid,
                    method='Radau', rtol=1e-6, atol=1e-2)
    assert sol.success, f"1-zone thermal ODE failed for Z={Z}: {sol.message}"
    ns = np.exp(sol.t)
    Ts = np.maximum(sol.y[0], T_cmb)
    _track_cache[key] = (ns, Ts)
    return ns, Ts

def t_cool_half(Z, f_g=1.0, G0=160.0, T_cmb=43.6, n_init=10.0):
    """Smooth dynamical cooling-drop timescale t_cool(Z) where T(n_1/2; Z) = 0.5 * T(n_1/2; 0)."""
    ns0, Ts0 = get_thermal_track(0.0, f_g=f_g, G0=G0, T_cmb=T_cmb, n_init=n_init)
    ns, Ts = get_thermal_track(Z, f_g=f_g, G0=G0, T_cmb=T_cmb, n_init=n_init)
    ratio = Ts / Ts0
    idx = np.where(ratio < 0.5)[0]
    if len(idx) == 0:
        return 0.0, np.inf
    i = idx[0]
    if i == 0:
        n_half = ns[0]
    else:
        ln_nh = np.log(ns[i - 1]) + (0.5 - ratio[i - 1]) / (ratio[i] - ratio[i - 1]) * (np.log(ns[i]) - np.log(ns[i - 1]))
        n_half = np.exp(ln_nh)
    t_c = np.sqrt(f_g) * np.sqrt(3.0 * np.pi / (32.0 * G * mu_H * mH * n_half)) / Myr
    return float(t_c), float(n_half)

def Z_cool_horizon(t_Myr=2.0, f_g=1.0, G0=160.0, T_cmb=43.6, n_init=10.0):
    """Dynamical cooling-drop horizon metallicity where T(n(t); Z) = 0.5 * T(n(t); 0)."""
    n_t_hor = f_g * 3.0 * np.pi / (32.0 * G * mu_H * mH * (t_Myr * Myr)**2)
    ns0, Ts0 = get_thermal_track(0.0, f_g=f_g, G0=G0, T_cmb=T_cmb, n_init=n_init)
    T0_val = float(np.interp(np.log(n_t_hor), np.log(ns0), Ts0))
    def res(lZ):
        ns, Ts = get_thermal_track(10.0**lZ, f_g=f_g, G0=G0, T_cmb=T_cmb, n_init=n_init)
        return float(np.interp(np.log(n_t_hor), np.log(ns), Ts)) - 0.5 * T0_val
    return 10.0**brentq(res, -3.5, -1.3, xtol=1e-4), n_t_hor

print("=========================================================================")
print("1. PARSEC-SCALE THERMAL BIFURCATION & CONTINUOUS 1-ZONE COOLING HORIZONS")
print("=========================================================================")
_, _, Z_line_min, n_peak_min = n_bif_of_Z(1e-6, f_g=1.0, G0=0.0)
_, T_bif_peak = Z_bifurcation(n_peak_min, f_g=1.0, G0=0.0)
print(f"Global fine-structure cooling floor: Z_line,min = {Z_line_min:.3e} Zsun at n_peak = {n_peak_min:.2e} cm^-3, T_bif = {T_bif_peak:.1f} K")
assert 6.8e-4 < Z_line_min < 7.2e-4

print("\nSteady-state saddle-node onset Z_bif,hor vs Dynamical 1-zone cooling-drop horizons Z_cool(t_trap), Z_cool(2 Myr):")
for fg, g0 in [(1.0, 0.0), (1.0, 160.0), (0.5, 160.0), (0.3, 160.0)]:
    Zb, nh, Tb = Z_bif_horizon(2.0, fg, g0)
    Ztr, ntr = Z_cool_horizon(0.67, fg, g0)
    Zc2, _ = Z_cool_horizon(2.0, fg, g0)
    print(f"  f_g={fg:.1f}, G0={g0:5.1f}: n_hor={nh:5.1f} cm^-3 | Z_bif,hor={Zb:.3e} | Z_cool(t_trap=0.67Myr)={Ztr:.3e} | Z_cool(2Myr)={Zc2:.3e} Zsun")

Z_bif_fid_0, n_hor_fid, _ = Z_bif_horizon(2.0, 1.0, 0.0)
Z_bif_fid_160, _, _ = Z_bif_horizon(2.0, 1.0, 160.0)
Z_cool_tr_160, _ = Z_cool_horizon(0.67, 1.0, 160.0)
Z_cool_2m_160, _ = Z_cool_horizon(2.0, 1.0, 160.0)
assert 2.0e-3 < Z_bif_fid_0 < 2.2e-3 and 2.0e-3 < Z_bif_fid_160 < 2.2e-3
assert 1.65e-3 < Z_cool_tr_160 < 1.85e-3 and 4.2e-3 < Z_cool_2m_160 < 4.5e-3
assert 490.0 < n_hor_fid < 505.0

print("\nSmooth 1-zone cooling drop n_1/2(Z), t_cool(Z), and pure thermal <eps_th>_2Myr (f_g=1, G0=160, T_cmb=43.6 K):")
ns0_g, Ts0_g = get_thermal_track(0.0, f_g=1.0, G0=160.0, T_cmb=43.6, n_init=10.0)
t_scan = np.linspace(1e-4, 2.0, 2000)
n_scan = 3.0 * np.pi / (32.0 * G * mu_H * mH * (t_scan * Myr)**2)
ln_scan = np.clip(np.log(n_scan), np.log(10.0), np.log(1e12))
T0_scan = np.interp(ln_scan, np.log(ns0_g), Ts0_g)
for Z in [1e-6, 1e-5, 1e-4, 7e-4, 1e-3, 1.5e-3, 2e-3, 3e-3, 4e-3, 5e-3, 1e-2]:
    tc, nhalf = t_cool_half(Z, f_g=1.0, G0=160.0, T_cmb=43.6, n_init=10.0)
    nsZ, TsZ = get_thermal_track(Z, f_g=1.0, G0=160.0, T_cmb=43.6, n_init=10.0)
    TZ_scan = np.interp(ln_scan, np.log(nsZ), TsZ)
    eps_th_2m = float(np.trapezoid(np.minimum(1.0, (TZ_scan / T0_scan)**1.5), t_scan) / 2.0)
    T_hor = float(np.interp(np.log(n_hor_fid), np.log(nsZ), TsZ))
    nd = n_dust_onset(Z, T=6000.0, f_g=1.0)
    nh_s = f"{nhalf:8.2e}" if np.isfinite(nhalf) else "     inf"
    print(f"  Z={Z:7.1e}: n_1/2={nh_s} cm^-3 (t_cool={tc:5.3f} Myr) | T(n_hor)={T_hor:6.1f} K | <eps_th>_2Myr={eps_th_2m:.4f} | n_dust={nd:8.2e}")

# =====================================================================
# SECTION 2: Q=1 ATOMIC DISK TRANSPORT, DISCREPANCY AUDIT & CLUMP INTEGRALS
# =====================================================================
print("\n=========================================================================")
print("2. Q=1 ATOMIC DISK TRANSPORT & CLUMP MIGRATION/GAP-STALLING INTEGRALS")
print("=========================================================================")
def f_Hm_fb(T):
    """Matsukoba et al. (2019) Table 2 H- free-bound cooling coefficient."""
    lT = np.log10(T)
    return 10.0**(-31.211 + 1.1678 * lT - 0.030473 * lT**2)

def K_saha_H(T):
    chi_H = 13.6 * eV_erg
    return (h_planck**2 / (2.0 * np.pi * me * kB * T))**1.5 * np.exp(chi_H / (kB * T))

def Mdot_of_Tmin_Hm(T):
    rhs = 4.0 * np.pi * f_Hm_fb(T) / np.sqrt(K_saha_H(T)) / (2.0 * np.pi * G * mu_H * mH)**1.5
    return ((8.0 * np.pi / 3.0) * cs_gas(T) * rhs) / (Msun / yr)

def Tmin_atomic_disk(Mdot_msunyr):
    md = np.clip(Mdot_msunyr, 1e-4, 50.0)
    return brentq(lambda T: Mdot_of_Tmin_Hm(T) - md, 1400.0, 9500.0)

def Mdot_vis_max_atomic(alpha_c=0.3):
    def res(lM):
        md = 10.0**lM
        cs = cs_gas(Tmin_atomic_disk(md))
        return (md * Msun / yr) * G / (3.0 * cs**3) - alpha_c
    lM = brentq(res, -3.5, 2.0)
    md = 10.0**lM
    return md, Tmin_atomic_disk(md)

def R_tau1_disk(M_msun, Mdot_msunyr, T_d=3100.0):
    """Kirchhoff midplane-to-surface optical depth tau_P = 3 G M Mdot / (32 pi sigma_SB T_d^4 r^3) = 1."""
    return (3.0 * G * (max(M_msun, 1.0) * Msun) * (max(Mdot_msunyr, 1e-6) * Msun / yr) /
            (32.0 * np.pi * sigma_SB * T_d**4))**(1.0 / 3.0)

for ac in [0.06, 0.1, 0.3, 0.5, 1.0]:
    md_c, Tm_c = Mdot_vis_max_atomic(ac)
    cs_c = cs_gas(Tm_c)
    print(f"  alpha_c={ac:4.2f}: Mdot_vis,max = {md_c:.4f} Msun/yr (T_min={Tm_c:.1f} K, cs={cs_c/1e5:.2f} km/s) | M19_eq20_factor={np.pi:.3f}x | K24_eq17_factor={1/(3*np.pi):.4f}x")
md_03, _ = Mdot_vis_max_atomic(0.3)
md_10, _ = Mdot_vis_max_atomic(1.0)
assert 0.042 < md_03 < 0.044 and 0.151 < md_10 < 0.155

print(f"\nKirchhoff optically-thick wall R_tau1 (T=3100 K): M*=1e3, Mdot=0.1 -> {R_tau1_disk(1e3, 0.1, 3100.0)/au:.1f} au; M*=1e4, Mdot=0.3 -> {R_tau1_disk(1e4, 0.3, 3100.0)/au:.1f} au; M*=3e4, Mdot=0.3 -> {R_tau1_disk(3e4, 0.3, 3100.0)/au:.1f} au")

def verify_analytical_clump_integrals():
    Mstar = 1.0e4 * Msun
    T_d = 3200.0
    cs = cs_gas(T_d)
    alpha_c = 0.3
    f_H = 1.0
    C_I = 4.35
    Mdot_d = 0.3 * Msun / yr
    r0 = 1000.0 * au
    h0_K = cs / np.sqrt(G * Mstar / r0)
    K_coef = 2.0 * (3.0**(1.0 / 3.0)) * (f_H**2) / (3.0 * np.pi * C_I)
    def res_rgap(x):
        q_anal = (h0_K**4 + K_coef * (h0_K**2) * (1.0 - x))**0.75
        q_gap = 5.0 * np.sqrt(alpha_c) * (h0_K * np.sqrt(x))**2.5
        return q_anal - q_gap
    x_gap_anal = brentq(res_rgap, 1e-4, 0.999)
    r_gap_anal = x_gap_anal * r0 / au

    def props(r):
        hK = cs / np.sqrt(G * Mstar / r)
        sqx = 0.5 * (hK + np.sqrt(hK**2 + 4.0))
        M_enc = Mstar * sqx**2
        Om = np.sqrt(G * M_enc / r**3)
        h = cs / (Om * r)
        Sig = cs * Om / (np.pi * G)
        return M_enc, Om, h, h * r, Sig, np.pi * Sig * r**2

    M_enc0, _, h0, _, _, _ = props(r0)
    Mc0 = (h0**3) * M_enc0
    def rhs(t, y):
        r, Mc = max(y[0], 1e10), max(y[1], 1e20)
        M_enc, Om, h, H, Sig, Md = props(r)
        q = Mc / M_enc
        RH = r * (q / 3.0)**(1.0 / 3.0)
        K = q**2 / (alpha_c * h**5)
        fg = 1.0 / (1.0 + 0.04 * K)
        Mdot_H = 1.5 * Sig * Om * (f_H * RH)**2 * min(1.0, (f_H * RH) / H)
        Mdot_c = min(Mdot_H, Mdot_d)
        rI = C_I * (q / h) * Om
        rII = 1.5 * alpha_c * (h**2) * Om / (1.0 + Mc / Md)
        return [-r * (fg * rI + (1.0 - fg) * rII), Mdot_c]
    def ev_gap(t, y):
        r, Mc = max(y[0], 1e10), max(y[1], 1e20)
        M_enc, _, h, _, _, _ = props(r)
        q = Mc / M_enc
        return q**2 / (alpha_c * h**5) - 25.0
    ev_gap.terminal = False
    ev_gap.direction = 1
    sol = solve_ivp(rhs, [0.0, 5000.0 * yr], [r0, Mc0], events=[ev_gap], rtol=1e-8)
    r_gap_ode = sol.y_events[0][0, 0] / au
    t_gap_ode = sol.t_events[0][0] / yr
    sol2 = solve_ivp(rhs, [0.0, 5000.0 * yr], [r0, Mc0], t_eval=[1750.0 * yr, 5000.0 * yr], rtol=1e-8)
    r1, mc1 = sol2.y[0, 0], sol2.y[1, 0]
    r2, mc2 = sol2.y[0, 1], sol2.y[1, 1]
    ln_drop_ode = np.log(r1 / r2)
    Mdot_vis_3200 = (3.0 * alpha_c * cs**3 / G)
    h_mid = 0.5 * (props(r1)[2] + props(r2)[2])
    gamma_eff = (Mdot_vis_3200 / (2.0 * Mdot_d)) * (1.0 + (50.0 * C_I / 3.0) * h_mid)
    ln_drop_anal = gamma_eff * np.log(mc2 / mc1)
    rel_err_rgap = abs(r_gap_anal - r_gap_ode) / r_gap_ode
    rel_err_stall = abs(ln_drop_anal - ln_drop_ode) / ln_drop_ode
    print(f"\nAnalytical vs ODE Clump Integrals (M*=1e4 Msun, r0=1000 au, T=3200 K, alpha_c=0.3):")
    print(f"  Type-I+Hill integral: K_coef = {K_coef:.5f}, r_gap(anal) = {r_gap_anal:.1f} au vs r_gap(ODE) = {r_gap_ode:.1f} au (at t={t_gap_ode:.0f} yr; rel err = {rel_err_rgap*100:.1f}%)")
    print(f"  Post-gap stalling (1750->5000 yr): gamma_eff = {gamma_eff:.3f}, ln(r1/r2) anal = {ln_drop_anal:.3f} vs ODE = {ln_drop_ode:.3f} (rel err = {rel_err_stall*100:.1f}%)")
    assert rel_err_rgap < 0.10 and rel_err_stall < 0.12

verify_analytical_clump_integrals()

_rcrit_cache = {}
def compute_R_crit_survive(Mstar_msun, T_disk, Mdot_d_msunyr, alpha_c=0.3, f_H=1.0, C_I=4.35):
    key = (round(np.log10(max(Mstar_msun, 10.0)), 1), round(np.log10(max(T_disk, 40.0)), 2),
           round(np.log10(max(Mdot_d_msunyr, 1e-5)), 1), alpha_c, f_H)
    if key in _rcrit_cache:
        return _rcrit_cache[key]
    Mstar = max(Mstar_msun, 10.0) * Msun
    cs = cs_gas(T_disk)
    Mdot_d = max(Mdot_d_msunyr, 1e-5) * Msun / yr
    R_in = max(R_SMS(Mstar_msun), R_tau1_disk(Mstar_msun, Mdot_d_msunyr, T_d=3100.0))

    def disk_props(r):
        h_K = cs / np.sqrt(G * Mstar / r)
        sqx = 0.5 * (h_K + np.sqrt(h_K**2 + 4.0))
        M_enc = Mstar * sqx**2
        Omega = np.sqrt(G * M_enc / r**3)
        h = cs / (Omega * r)
        Sigma = cs * Omega / (np.pi * G)
        return M_enc, Omega, h, h * r, Sigma, np.pi * Sigma * r**2

    def survives(r0):
        if r0 <= 1.05 * R_in:
            return False
        M_enc0, _, h0, _, _, _ = disk_props(r0)
        Mc0 = (h0**3) * M_enc0
        def rhs(t, y):
            r = max(y[0], 1e10)
            Mc = max(y[1], 1e20)
            if y[0] <= 1e10:
                return [0.0, 0.0]
            M_enc, Omega, h, H, Sigma, M_dloc = disk_props(r)
            q = Mc / M_enc
            R_H = r * (q / 3.0)**(1.0 / 3.0)
            K = q**2 / (alpha_c * h**5)
            f_gap = 1.0 / (1.0 + 0.04 * K)
            Mdot_H = 1.5 * Sigma * Omega * (f_H * R_H)**2 * min(1.0, (f_H * R_H) / H)
            Mdot_c = min(Mdot_H, Mdot_d)
            rate_I = C_I * (q / h) * Omega
            rate_II = 1.5 * alpha_c * (h**2) * Omega / (1.0 + Mc / M_dloc)
            return [-r * (f_gap * rate_I + (1.0 - f_gap) * rate_II), Mdot_c]
        def ev_merge(t, y):
            return y[0] - max(R_in, R_SMS(Mstar_msun) + R_SMS(max(y[1] / Msun, 1.0)))
        ev_merge.terminal = True; ev_merge.direction = -1
        def ev_comp(t, y):
            return y[1] - 0.1 * Mstar
        ev_comp.terminal = True; ev_comp.direction = 1
        t_cap = max(2e5 * yr, 0.3 * Mstar / Mdot_d)
        sol = solve_ivp(rhs, [0.0, t_cap], [r0, Mc0],
                        events=[ev_merge, ev_comp], rtol=1e-4, atol=[1e11, 1e27])
        return len(sol.t_events[0]) == 0

    lo = np.log10(max(R_in / au * 1.05, 10.0))
    hi = np.log10(max(R_in / au * 50.0, 2e4))
    if survives(10**lo * au):
        ans = 10**lo * au
    else:
        while not survives(10**hi * au) and hi < 6.5:
            hi += 0.5
        if not survives(10**hi * au):
            ans = 10**hi * au
        else:
            for _ in range(13):
                mid = 0.5 * (lo + hi)
                if survives(10**mid * au):
                    hi = mid
                else:
                    lo = mid
            ans = 10**(0.5 * (lo + hi)) * au
    _rcrit_cache[key] = ans
    return ans

print("\nClump survival / companion-stalling threshold radius R_crit,survive (alpha_c=0.3, f_H=1.0):")
for Ms, Td, md in [(1e3, 3200.0, 0.3), (3e3, 3200.0, 0.3), (1e4, 3200.0, 0.3),
                   (3e4, 3200.0, 0.3), (1e5, 3200.0, 0.3), (1e4, 500.0, 0.1)]:
    rc = compute_R_crit_survive(Ms, Td, md) / au
    print(f"  M*={Ms:7.0f} Msun, T_d={Td:4.0f} K, Mdot_d={md:.1f}: R_SMS={R_SMS(Ms)/au:5.0f} au, R_tau1={R_tau1_disk(Ms, md, 3100.0)/au:5.0f} au -> R_crit,survive = {rc:6.0f} au")

# =====================================================================
# SECTION 3: AUDIT OF SCHLEICHER ET AL. (2023) EQ. 22 / SOLAR (2025) EQ. 7
#            & QUANTITATIVE BENCHMARK ON SOLAR (2025) + REINOSO (2023)
# =====================================================================
print("\n=========================================================================")
print("3. GAS-EMBEDDED COLLISION RATE AUDIT & SOLAR (2025) / REINOSO (2023)")
print("=========================================================================")
M_tot_R3 = 22500.0 * Msun
R_cl_R3 = 0.1 * pc
f_star_R3 = 0.024
m_star_R3 = 3.0 * Msun
N_star_R3 = (f_star_R3 * M_tot_R3) / m_star_R3
sigma_1d_R3 = np.sqrt(G * M_tot_R3 / (6.0 * R_cl_R3))
n_star_R3 = N_star_R3 / ((4.0 / 3.0) * np.pi * R_cl_R3**3)
r_core_S25 = 0.005 * pc
n_star_core = N_star_R3 / ((4.0 / 3.0) * np.pi * r_core_S25**3)

print(f"Spurious boost factor at fiducial f_* = {f_star_R3}: f_*^-3 = {f_star_R3**(-3):.1f}")
assert abs(f_star_R3**(-3) - 72338.0) < 2.0

def Mdot_S23_buggy(M_msun, N, m_s_msun, M_tot_msun, R_pc):
    M = M_msun * Msun; ms = m_s_msun * Msun; Mt = M_tot_msun * Msun; R = R_pc * pc
    f_s = (N * ms) / Mt
    R_m = R_SMS(M_msun)
    return ((12.0 * np.sqrt(2.0) * R_m**2 * ms**1.5 * N / (G**3 * M**0.5 * f_s**3)) *
            (G / (2.0 * R))**3.5 * np.sqrt(Mt)) / (Msun / yr)

rate_N100 = Mdot_S23_buggy(1e4, 100.0, 3.0, 22500.0, 0.1)
rate_N1 = Mdot_S23_buggy(1e4, 1.0, 3.0, 22500.0, 0.1)
print(f"Divergence check (M=1e4 Msun, m*=3 Msun, M_tot=22500 Msun, R=0.1 pc): N=100 -> {rate_N100:.4f} Msun/yr vs N=1 -> {rate_N1:.1f} Msun/yr (ratio = {rate_N1/rate_N100:.1f} == 100^2)")
assert abs(rate_N1 / rate_N100 - 1.0e4) < 1e-6

print("\nComparison across M_MMO (Reinoso M3 fiducial f_*=0.024, m*=3 Msun, N=180, R_cl=0.1 pc):")
for M_msun in [100.0, 1000.0, 5000.0, 10000.0, 20000.0]:
    M = M_msun * Msun
    Rm = R_SMS(M_msun)
    md_bug = Mdot_S23_buggy(M_msun, N_star_R3, 3.0, 22500.0, 0.1)
    Theta_cl = G * (M + m_star_R3) / (sigma_1d_R3**2 * Rm)
    md_3D_geom = (m_star_R3 * np.sqrt(8.0 * np.pi) * n_star_R3 * sigma_1d_R3 * Rm**2) / (Msun / yr)
    md_3D_gf = md_3D_geom * (1.0 + Theta_cl)
    sigma_core = np.sqrt(G * (M + 0.1 * M_tot_R3) / (3.0 * r_core_S25))
    Theta_core = G * (M + m_star_R3) / (sigma_core**2 * Rm)
    md_core_gf = (m_star_R3 * np.sqrt(8.0 * np.pi) * n_star_core * sigma_core * Rm**2 * (1.0 + Theta_core)) / (Msun / yr)
    print(f"  M={M_msun:5.0f} Msun | R_SMS={Rm/au:5.1f} au | Theta(0.1pc)={Theta_cl:5.1f} | S23(buggy)={md_bug:.4f} | 3D_geom={md_3D_geom:.2e} | 3D_GF(0.1pc)={md_3D_gf:.5f} | Core_GF(5mpc)={md_core_gf:.4f} Msun/yr")

print("\nCentrifugal-to-SMS radius crossover explaining Solar (2025) [10 runs] & Reinoso (2023) [24 runs]:")
mu_iso = 1.22
M_tot_S25 = 3.0e4 * Msun
R_h_S25 = 0.1 * pc
v_kep_S25 = np.sqrt(G * M_tot_S25 / R_h_S25)
M_mid_S25 = 2.0e4
R_sms_S25 = R_SMS(M_mid_S25)
T_trans_S25 = (mu_iso * mH / kB) * (G * M_tot_S25 * R_sms_S25 / R_h_S25**2)
print(f"  Solar (2025) M=1 turbulence crossover R_d(T)=R_SMS(2e4 Msun={R_sms_S25/au:.1f} au): T_trans = {T_trans_S25:.0f} K")
assert 1500.0 < T_trans_S25 < 1650.0

solar_runs = [
    (1, 8000, 30001.68, 18766.54, 0.0913, 0.63),
    (2, 8000, 30004.78, 18109.64, 0.1835, 0.60),
    (3, 5000, 30008.10, 21567.15, 0.2041, 0.72),
    (4, 5000, 30008.25, 21592.66, 0.1322, 0.72),
    (5, 3000, 30008.18, 23216.09, 0.1550, 0.77),
    (6, 3000, 30003.59, 24993.19, 0.2117, 0.83),
    (7, 1000, 28211.18, 25563.54, 0.5660, 0.85),
    (8, 1000, 30002.44, 28789.49, 0.4539, 0.96),
    (9,  500, 30009.06, 28471.44, 0.6648, 0.95),
    (10, 500, 30005.51, 28875.27, 0.4751, 0.96),
]
for T_val in [8000, 5000, 3000, 1000, 500]:
    sub = [r for r in solar_runs if r[1] == T_val]
    M_mean = np.mean([r[3] for r in sub])
    mdot_mean = np.mean([r[4] for r in sub])
    eps_mean = np.mean([r[5] for r in sub])
    f_coll_mean = np.mean([1.0 - (r[4] * r[2]) / r[3] for r in sub])
    cs_iso = np.sqrt(kB * T_val / (mu_iso * mH))
    R_d_est = (cs_iso / v_kep_S25)**2 * R_h_S25
    ratio_Rd_Rsms = R_d_est / R_SMS(M_mean)
    regime_pred = "DISK-FRAG (II)" if ratio_Rd_Rsms > 1.0 else "DIRECT-RADIAL (I)"
    print(f"  Solar T={T_val:4d} K: R_d={R_d_est/au:5.0f} au, R_d/R_SMS={ratio_Rd_Rsms:4.2f} [{regime_pred:17s}] | Obs: M_MMO={M_mean:7.0f}, eps={eps_mean:.2f}, mdot_gas={mdot_mean:.3f}, f_coll={f_coll_mean*100:4.1f}%")

reinoso_M1 = [5197, 3311, 3893, 3048, 4096, 2831, 4326, 4156, 4064, 2901, 4858, 4135]
reinoso_M3 = [24418, 26890, 24577, 20365, 22618, 24375, 20435, 20776, 22267, 21733, 20368, 26746]
cs_8000_iso = np.sqrt(kB * 8000.0 / (mu_iso * mH))
for lbl, M_g, arr, bin_frac, fcol_obs in [
    ("Reinoso M1 (1e4 Msun, 12 runs)", 1.0e4, reinoso_M1, "4/12 (33%)", "~60%"),
    ("Reinoso M3 (3e4 Msun, 12 runs)", 3.0e4, reinoso_M3, "0/12 ( 0%)", "~46%"),
]:
    M_m = np.mean(arr)
    M_s = np.std(arr, ddof=1)
    vk = np.sqrt(G * (M_g * Msun) / R_h_S25)
    Rd = (cs_8000_iso / vk)**2 * R_h_S25 / au
    Rc = compute_R_crit_survive(M_m, 3200.0, 0.3) / au
    pred = "REGIME III (binaries)" if Rd > Rc else "REGIME II (single SMS)"
    print(f"  {lbl}: M_MMO={M_m:7.0f}+/-{M_s:4.0f}, R_d={Rd:5.0f} au vs R_crit={Rc:5.0f} au -> {pred} | Obs: binaries={bin_frac}, f_coll={fcol_obs}")
assert ((cs_8000_iso / np.sqrt(G * 1e4 * Msun / R_h_S25))**2 * R_h_S25 / au) > compute_R_crit_survive(np.mean(reinoso_M1), 3200.0, 0.3) / au
assert ((cs_8000_iso / np.sqrt(G * 3e4 * Msun / R_h_S25))**2 * R_h_S25 / au) < compute_R_crit_survive(np.mean(reinoso_M3), 3200.0, 0.3) / au

# =====================================================================
# SECTION 4: UNIVERSAL HII-TRAPPING TIMESCALE & EDDINGTON REJUVENATION BOUND
# =====================================================================
print("\n=========================================================================")
print("4. UNIVERSAL HII-TRAPPING TIMESCALE & EDDINGTON NUCLEAR REJUVENATION BOUND")
print("=========================================================================")
def Mdot_trap_HII(M_msun, alpha_B=2.0e-13, cs_II=15e5, phi_per_msun=1.0e48):
    M = max(M_msun, 10.0) * Msun
    Phi = phi_per_msun * max(M_msun, 10.0)
    R_BP = G * M / (2.0 * cs_II**2)
    ln_fac = max(np.log(R_BP / R_ZAMS(M_msun)), 1.0)
    return (mu_H * mH * np.sqrt(8.0 * np.pi * G * M * Phi / (alpha_B * ln_fac))) / (Msun / yr)

def Mdot_PE_disk(M_msun, R_d_cm, phi_per_msun=1.0e48):
    Phi = phi_per_msun * max(M_msun, 10.0)
    return 3.8e-4 * np.sqrt(Phi / 1e50) * np.sqrt(max(R_d_cm, 1e14) / 1e16)

for Ms in [100.0, 1000.0, 2270.0, 1e4, 3e4, 1e5]:
    mt = Mdot_trap_HII(Ms)
    t_trap = (Ms / mt) / 1e6
    print(f"  M*={Ms:7.0f} Msun -> Mdot_trap = {mt:.5f} Msun/yr | universal t_trap = M*/Mdot_trap = {t_trap:.3f} Myr")
assert 0.65 < (2270.0 / Mdot_trap_HII(2270.0)) / 1e6 < 0.72

t_MS_const = (tau_Edd_0 / Myr) * (X_ini_prim + 0.5 * X_ini_prim**2)
f_conv_fid = 0.90
M0_NC = 34777.0
Mf_NC = 82193.0
dt_rej_upper = f_conv_fid * (tau_Edd_0 / Myr) * X_ini_prim * np.log(Mf_NC / M0_NC)
spec_rate_min_Myr = 1.0 / (f_conv_fid * (tau_Edd_0 / Myr) * X_ini_prim)
print(f"\nEddington nuclear clock (tau_0 = {tau_Edd_0/Myr:.3f} Myr):")
print(f"  Constant-mass MS lifetime (f_conv=1.0): {t_MS_const:.3f} Myr (f_conv=0.90: {0.9*t_MS_const:.3f} Myr)")
print(f"  Upper bound on rejuvenation for Nandal & Chon (2026) Delta M = 4.74e4 Msun (34,777 -> 82,193 Msun):")
print(f"    Delta t_rej,max = {dt_rej_upper:.3f} Myr (Nandal & Chon 2026 GENEC measured Delta t = 0.59 Myr <= {dt_rej_upper:.3f} Myr)")
print(f"  Conveyor-belt minimum specific accretion rate (f_conv=0.90): (Mdot/M)_min = {spec_rate_min_Myr:.3f} Myr^-1 (at 1e5 Msun -> {1e5*spec_rate_min_Myr/1e6:.3f} Msun/yr)")
assert 0.59 < dt_rej_upper < 0.95

def M_GR_woods(md):
    return (0.83 * np.log10(md) + 2.48) * 1e5

print(f"\nWoods et al. (2017) Eq. (3) GR ceiling: 0.1 -> {M_GR_woods(0.1):.0f}, 1.0 -> {M_GR_woods(1.0):.0f}, 10.0 -> {M_GR_woods(10.0):.0f} Msun (Kiyuna 2026 Eq. 12 dropped log10 -> 1.08e6 at 10 Msun/yr)")
assert abs(M_GR_woods(1.0) - 2.48e5) < 1.0 and abs(M_GR_woods(10.0) - 3.31e5) < 1.0

# =====================================================================
# SECTION 5: UNIFIED CONTINUOUS TIME-DEPENDENT MASS-BUDGET SOLVER
# =====================================================================
def Mdot_crit_inflation(Xc, Z, mode="nandal26"):
    if mode == "hosokawa":
        return 0.04
    Xc_pts = np.array([0.0, 0.35, 0.40, 0.50, 0.60, 0.75])
    lM_m4 = np.log10([1e-4, 1e-4, 1e-3, 5e-3, 9e-3, 2e-2])
    lM_m6 = lM_m4 + np.log10(2.0)
    lM_m2 = np.log10([1e-5, 1e-5, 1e-5, 1e-5, 1e-5, 9e-3])
    lZ = np.log10(max(Z, 1e-6))
    v6, v4, v2 = np.interp(Xc, Xc_pts, lM_m6), np.interp(Xc, Xc_pts, lM_m4), np.interp(Xc, Xc_pts, lM_m2)
    if lZ <= -6.0:
        return 10.0**v6
    if lZ <= -4.0:
        w = (lZ + 6.0) / 2.0
        return 10.0**((1.0 - w) * v6 + w * v4)
    if lZ <= -2.0:
        w = (lZ + 4.0) / 2.0
        return 10.0**((1.0 - w) * v4 + w * v2)
    return 10.0**v2

def M_GR_ceiling(Mdot_msunyr, Xc=0.5):
    md = max(Mdot_msunyr, 0.05)
    M_w17 = M_GR_woods(md)
    M_late = 7.0e4 + (M_w17 - 7.0e4) * np.clip(Xc / 0.25, 0.0, 1.0)
    return min(M_w17, max(M_late, 7.0e4))

def simulate_halo(Mdot_ap_msunyr, lam_ap, Z,
                  R_ap_pc=10.0, M_ap_msun=5.0e5, M_res_msun=None,
                  t_inflow_Myr=2.0, t_end_Myr=2.5, G0_fuv=160.0, T_cmb=43.6, n_init=10.0,
                  alpha_c=0.3, f_g=1.0, f_ej=0.05, f_conv=0.90,
                  f_H=1.0, feedback=True, crit_mode="nandal26", reversible_fb=True,
                  t_frag_Myr=0.70, p_frag=2.0,
                  Delta_H=4.0, q_comp_eff=0.3):
    """
    Continuous multi-scale flux-cascade & mass-budget integrator up to t_BH = min(t_GR, t_nuc).
    - Envelope transmission eps_env(t; Z) combines:
      (1) Derived 1-zone thermal inside-out efficiency eps_th(t; Z) = [T(n_0(t); Z)/T(n_0(t); 0)]^{3/2},
          smooth in (t, Z) with zero piecewise switch at Z_bif,hor;
      (2) Explicitly declared smooth parsec-scale multi-core fragmentation closure
          f_core(Z) = 1 / [1 + (t_cool(Z) / t_frag_Myr)^p_frag], applied only to the warm-envelope
          surplus above the local cold-core floor eps_cold(Z).
          Setting t_frag_Myr = np.inf recovers the parameter-free thermal upper bound (Closure U).
    """
    ns0, Ts0 = get_thermal_track(0.0, f_g=f_g, G0=G0_fuv, T_cmb=T_cmb, n_init=n_init)
    nsZ, TsZ = get_thermal_track(Z, f_g=f_g, G0=G0_fuv, T_cmb=T_cmb, n_init=n_init)
    ln_ns = np.log(nsZ)
    t_cool_Myr, _ = t_cool_half(Z, f_g=f_g, G0=G0_fuv, T_cmb=T_cmb, n_init=n_init)

    mask_ml = nsZ <= 1.0e6
    eps_cold_floor = float(np.min((TsZ[mask_ml] / Ts0[mask_ml])**1.5))
    f_core = 1.0 if not np.isfinite(t_frag_Myr) else 1.0 / (1.0 + (t_cool_Myr / t_frag_Myr)**p_frag)

    # Smooth disk-scale cooling factor & dust-fragmentation viscous-cap factor (centered at Z_dust=5e-6)
    T_line_1e6 = float(np.interp(np.log(1e6), ln_ns, TsZ))
    T_ref_1e6 = float(np.interp(np.log(1e6), ln_ns, Ts0))
    f_disk_cool = float(np.clip(T_line_1e6 / T_ref_1e6, 0.0, 1.0))
    f_vis_dust = 1.0 - 0.5 * (Z**2 / (Z**2 + (5.0e-6)**2))

    # Precompute R_crit(M*) on a smooth mass grid using the t=1 Myr reference state
    M_grid = np.geomspace(100.0, 4e5, 6)
    n_1myr = f_g * 3.0 * np.pi / (32.0 * G * mu_H * mH * (1.0 * Myr)**2)
    ln_n1 = float(np.clip(np.log(n_1myr), ln_ns[0], ln_ns[-1]))
    eps_1myr_th = float(min(1.0, (np.interp(ln_n1, ln_ns, TsZ) / np.interp(ln_n1, ln_ns, Ts0))**1.5))
    eps_ref = eps_cold_floor + f_core * max(eps_1myr_th - eps_cold_floor, 0.0)
    Mdot_d0 = max(Mdot_ap_msunyr * max(eps_ref, 0.01), 1e-4)
    # Irradiated circumstellar disk floor (Chon & Omukai 2025 Eq. 3, Sec. 3.3.3): ~300-500 K around SMS, T_line for cold cores
    T_metal_ref = max(T_line_1e6, min(500.0, max(T_cmb, 400.0 * (eps_ref / (eps_ref + 0.02)))))
    Td_ref = max(T_cmb, f_disk_cool * Tmin_atomic_disk(Mdot_d0) + (1.0 - f_disk_cool) * T_metal_ref)
    Rcrit_grid = np.array([compute_R_crit_survive(Mg, Td_ref, Mdot_d0, alpha_c=alpha_c, f_H=f_H) for Mg in M_grid])

    M_gas = 10.0
    M_mig = 0.0
    M_comp = 0.0
    M_ej = 0.0
    M_cl_out = 0.0
    M_used_core = 10.0
    Xc = X_ini_prim
    t_yr = 0.0
    t_quiescent = 0.0
    is_bloated = True
    is_quenched = False
    collapse_mode = "MAX_TIME"
    t_He_burn = 0.0
    R_ap_cm = R_ap_pc * pc
    N_SMS_final = 1.0
    eps_env_int = 0.0
    t_inflow_int = 0.0
    t_cl_yr = max(t_cool_Myr * 1.0e6, 2.0e6)
    t_end_yr = t_end_Myr * 1.0e6

    while t_yr < t_end_yr:
        dt = 200.0 if t_yr < 5e4 else 1000.0
        if t_yr + dt > t_end_yr:
            dt = t_end_yr - t_yr
        M1 = M_gas + M_mig

        # Inside-out shell density at time t_yr -> smooth thermal efficiency eps_env_now
        t_eff_s = max(t_yr, 200.0) * yr
        n_shell = f_g * 3.0 * np.pi / (32.0 * G * mu_H * mH * (t_eff_s**2))
        ln_nsh = float(np.clip(np.log(n_shell), ln_ns[0], ln_ns[-1]))
        eps_th_now = float(min(1.0, (np.interp(ln_nsh, ln_ns, TsZ) / np.interp(ln_nsh, ln_ns, Ts0))**1.5))
        eps_env_now = eps_cold_floor + f_core * max(eps_th_now - eps_cold_floor, 0.0)

        Mdot_ap_now = Mdot_ap_msunyr if (t_yr < t_inflow_Myr * 1e6 - 1e-6) else 0.0
        if Mdot_ap_now > 0.0:
            eps_env_int += eps_env_now * dt
            t_inflow_int += dt

        if M_res_msun is not None:
            rem_tot = max(M_res_msun - (M_used_core + M_cl_out), 0.0)
            Mdot_d = min(Mdot_ap_now * eps_env_now, rem_tot / dt)
            Mdot_out_cluster = min((M_res_msun * (1.0 - eps_env_now)) / t_cl_yr,
                                   max(rem_tot - Mdot_d * dt, 0.0) / dt)
        else:
            Mdot_d = Mdot_ap_now * eps_env_now
            Mdot_out_cluster = Mdot_ap_now * (1.0 - eps_env_now)

        R_d = (lam_ap**2) * R_ap_cm * (M_used_core / M_ap_msun)
        # Stellar irradiation temperature in dust-bearing disk (Chon & Omukai 2025 Eq. 3, grazing factor ~0.5, capped at 500 K)
        L_edd_now = 4.0 * np.pi * G * (max(M1, 10.0) * Msun) * c_light / (0.2 * (1.0 + max(Xc, 0.0)))
        r_irr = max(R_d, R_SMS(M1), 100.0 * au)
        T_irr_disk = min(500.0, 0.5 * (L_edd_now / (16.0 * np.pi * sigma_SB * r_irr**2))**0.25)
        Td_now = max(T_cmb, f_disk_cool * Tmin_atomic_disk(max(Mdot_d, 1e-4)) +
                     (1.0 - f_disk_cool) * max(T_line_1e6, T_irr_disk))
        cs_d = cs_gas(Td_now)
        Mdot_vis_cap = (3.0 * alpha_c * cs_d**3 / G) / (Msun / yr)

        R_in = max(R_SMS(M1) if is_bloated else R_ZAMS(M1),
                   R_tau1_disk(M1, max(Mdot_d, 1e-5), T_d=3100.0))
        R_crit = float(np.interp(np.log10(max(M1, 100.0)), np.log10(M_grid), Rcrit_grid))

        if Mdot_d <= 0.0 or (is_quenched and not reversible_fb):
            dM_gas_dt = dM_mig_dt = dM_comp_dt = dM_ej_dt = 0.0
            N_SMS = N_SMS_final
        elif R_d <= R_in:
            dM_gas_dt = Mdot_d
            dM_mig_dt = dM_comp_dt = dM_ej_dt = 0.0
            N_SMS = 1.0
        elif Mdot_d <= f_vis_dust * Mdot_vis_cap:
            dM_gas_dt = Mdot_d
            dM_mig_dt = dM_comp_dt = dM_ej_dt = 0.0
            N_SMS = 1.0
        elif R_d <= R_crit:
            dM_gas_dt = min(Mdot_d, f_vis_dust * Mdot_vis_cap)
            excess = max(0.0, Mdot_d - dM_gas_dt)
            dM_mig_dt = (1.0 - f_ej) * excess
            dM_ej_dt = f_ej * excess
            dM_comp_dt = 0.0
            N_SMS = 1.0
        else:
            step_H = np.log(1.0 + Delta_H * (q_comp_eff / 3.0)**(1.0 / 3.0))
            N_SMS = 1.0 + np.log(R_d / R_crit) / step_H
            Mdot_d1 = Mdot_d / N_SMS
            dM_comp_dt = Mdot_d * (1.0 - 1.0 / N_SMS)
            dM_gas_dt = min(Mdot_d1, f_vis_dust * Mdot_vis_cap)
            excess1 = max(0.0, Mdot_d1 - dM_gas_dt)
            dM_mig_dt = (1.0 - f_ej) * excess1
            dM_ej_dt = f_ej * excess1

        N_SMS_final = N_SMS
        Mdot_star1 = dM_gas_dt + dM_mig_dt

        if feedback:
            Mdot_c_inf = Mdot_crit_inflation(Xc, Z, mode=crit_mode)
            t_KH_surf = 1000.0 * np.sqrt(max(M1, 1.0) / 500.0)
            if Mdot_star1 < Mdot_c_inf:
                t_quiescent += dt
                if t_quiescent >= t_KH_surf:
                    is_bloated = False
            else:
                t_quiescent = 0.0
                is_bloated = True

            if not is_bloated and Mdot_star1 > 0.0:
                Mdot_tr = Mdot_trap_HII(M1)
                Mdot_pe = Mdot_PE_disk(M1, max(R_d, R_in)) if (R_d > R_in) else 0.0
                if Mdot_star1 < max(Mdot_tr, Mdot_pe):
                    is_quenched = True
                    dM_gas_dt = dM_mig_dt = Mdot_star1 = 0.0
                elif reversible_fb:
                    is_quenched = False

        M_gas += dM_gas_dt * dt
        M_mig += dM_mig_dt * dt
        M_comp += dM_comp_dt * dt
        M_ej += dM_ej_dt * dt
        M_cl_out += Mdot_out_cluster * dt
        M_used_core += (dM_gas_dt + dM_mig_dt + dM_comp_dt + dM_ej_dt) * dt
        M1_new = M_gas + M_mig

        dt_sec = dt * yr
        if Xc > 0.0:
            dXc_burn = -dt_sec / (f_conv * tau_Edd_0 * (1.0 + Xc))
            dXc_mix = (X_ini_prim - Xc) * (Mdot_star1 * dt / max(M1_new, 10.0))
            Xc = float(np.clip(Xc + dXc_burn + dXc_mix, 0.0, X_ini_prim))
        else:
            t_He_burn += dt

        t_yr += dt

        M_GR = M_GR_ceiling(max(Mdot_star1, M1_new / max(t_yr, 1.0)), Xc=Xc)
        if M1_new >= M_GR:
            collapse_mode = "GR_INSTABILITY"
            break
        if Xc <= 0.0 and t_He_burn >= 1.8e5:
            collapse_mode = "CORE_HE_EXHAUST"
            break

    M1_final = M_gas + M_mig
    eps_env_avg = eps_env_int / max(t_inflow_int, 1.0)
    eps_cas_eff = max(M1_final - 10.0, 0.0) / max(Mdot_ap_msunyr * min(t_yr, t_inflow_Myr * 1e6), 1.0)

    # Physical outcome-based regime classification (no discontinuous Z >= Z_crit switch!)
    if eps_env_avg < 0.10:
        regime = "IV"
    elif M_comp > 0.25 * M1_final:
        regime = "III"
    elif M_mig > 0.25 * M1_final:
        regime = "II"
    else:
        regime = "I"

    return dict(
        regime=regime, collapse_mode=collapse_mode,
        t_BH_Myr=t_yr / 1e6, Xc_final=Xc,
        M_BH=M1_final, M_gas=M_gas, M_mig=M_mig,
        f_gas=M_gas / M1_final, f_mig=M_mig / M1_final,
        M_comp=M_comp, M_ej=M_ej, M_cl_out=M_cl_out,
        eps_cas=eps_cas_eff, eps_env=eps_env_avg, N_SMS=N_SMS_final,
        quenched=is_quenched, R_d_au=R_d / au, R_crit_au=R_crit / au,
        t_cool_Myr=t_cool_Myr, f_core=f_core,
    )

# =====================================================================
# SECTION 5A: CONTINUITY VERIFICATION AT REVIEWER'S EXACT TEST POINT
# =====================================================================
print("\n=========================================================================")
print("5. CONTINUITY VERIFICATION ACROSS Z_bif,hor (REVIEWER REQUEST 1 TEST)")
print("=========================================================================")
print(f"Test parameters: Mdot_ap = 0.30 Msun/yr, lam_10pc = 0.05, R_ap = 10 pc, G0 = 160")
print(f"Z_bif,hor(2 Myr, f_g=1, G0=160) = {Z_bif_fid_160:.6e} Zsun; testing 0.999 vs 1.001 * Z_bif,hor:")
for cname, tfrag in [("Closure U (t_frag=inf, pure 1-zone)", np.inf),
                     ("Closure F (t_frag=0.70 Myr, fiducial)", 0.70),
                     ("Closure L (t_frag=0.35 Myr, strong)", 0.35)]:
    r_lo = simulate_halo(0.30, 0.05, 0.999 * Z_bif_fid_160, t_frag_Myr=tfrag)
    r_hi = simulate_halo(0.30, 0.05, 1.001 * Z_bif_fid_160, t_frag_Myr=tfrag)
    d_env = abs(r_hi['eps_env'] - r_lo['eps_env']) / r_lo['eps_env']
    d_M = abs(r_hi['M_BH'] - r_lo['M_BH']) / r_lo['M_BH']
    print(f"  {cname:38s}: 0.999 -> eps_env={r_lo['eps_env']:.4f}, eps_cas={r_lo['eps_cas']:.4f}, M_BH={r_lo['M_BH']:7.0f} ({r_lo['regime']:3s})"
          f" | 1.001 -> eps_env={r_hi['eps_env']:.4f}, eps_cas={r_hi['eps_cas']:.4f}, M_BH={r_hi['M_BH']:7.0f} ({r_hi['regime']:3s}) | d_env={d_env*100:.2f}%, d_M={d_M*100:.2f}%")
    assert d_env < 0.02 and d_M < 0.02, f"Discontinuity detected in {cname}: d_env={d_env}, d_M={d_M}"

print("\nFine metallicity profile at Mdot_ap = 0.30 Msun/yr, lam_10pc = 0.05 (Closures L / F / U):")
for Z in [1e-6, 1e-4, 7e-4, 1e-3, 1.5e-3, 2e-3, 3e-3, 4e-3, 5e-3, 1e-2]:
    rU = simulate_halo(0.30, 0.05, Z, t_frag_Myr=np.inf)
    rF = simulate_halo(0.30, 0.05, Z, t_frag_Myr=0.70)
    rL = simulate_halo(0.30, 0.05, Z, t_frag_Myr=0.35)
    print(f"  Z={Z:7.1e} (t_cool={rU['t_cool_Myr']:4.2f} Myr): "
          f"L={rL['M_BH']:7.0f} (ec={rL['eps_cas']:.3f},{rL['regime']:3s}) | "
          f"F={rF['M_BH']:7.0f} (ec={rF['eps_cas']:.3f},{rF['regime']:3s}) | "
          f"U={rU['M_BH']:7.0f} (ec={rU['eps_cas']:.3f},{rU['regime']:3s})")

# =====================================================================
# SECTION 6: BENCHMARK SUITE — CHON & OMUKAI (2020, 2025) / NANDAL & CHON (2026) / SPIN
# =====================================================================
print("\n=========================================================================")
print("6. BENCHMARK SUITE: CHON & OMUKAI (2020, 2025) / NANDAL (2026) / MATSUKOBA (2021) / KIYUNA (2024)")
print("=========================================================================")

# 6A. Chon & Omukai (2020, arXiv:2001.06491) early 1e4 yr benchmark (no feedback, Mdot_ap=0.8 Msun/yr)
print("6A. Chon & Omukai (2020) t = 1e4 yr benchmark (Mdot_ap=0.80 Msun/yr, M_res=2e4 Msun, lam_0.5pc=0.10, no feedback, n_init=100, T_cmb=37.6 K):")
co20_obs = {1e-6: "~8000 Msun (~39% merger)", 5e-6: "~6000-8000 Msun (~53% merger, 600 stars)",
            1e-5: "~6000-8000 Msun (~34% merger)", 1e-4: "~6000-8000 Msun (~59% merger, 4000 stars)",
            1e-3: "350 Msun (~74% merger, mdot~0.01)"}
for Z in [1e-6, 5e-6, 1e-5, 1e-4, 1e-3]:
    r20 = simulate_halo(0.80, 0.10, Z, R_ap_pc=0.5, M_ap_msun=2e4, M_res_msun=2e4,
                        t_inflow_Myr=0.01, t_end_Myr=0.01, G0_fuv=160.0, T_cmb=37.6, n_init=100.0,
                        feedback=False, t_frag_Myr=0.70)
    print(f"  Z={Z:6.1e}: Model M(1e4 yr)={r20['M_BH']:6.0f} Msun (eps_env={r20['eps_env']:.4f}, f_mig={r20['f_mig']*100:4.1f}%) | CO20: {co20_obs[Z]}")
r20_m4 = simulate_halo(0.80, 0.10, 1e-4, R_ap_pc=0.5, M_ap_msun=2e4, M_res_msun=2e4,
                       t_inflow_Myr=0.01, t_end_Myr=0.01, G0_fuv=160.0, T_cmb=37.6, n_init=100.0,
                       feedback=False, t_frag_Myr=0.70)
r20_m3 = simulate_halo(0.80, 0.10, 1e-3, R_ap_pc=0.5, M_ap_msun=2e4, M_res_msun=2e4,
                       t_inflow_Myr=0.01, t_end_Myr=0.01, G0_fuv=160.0, T_cmb=37.6, n_init=100.0,
                       feedback=False, t_frag_Myr=0.70)
assert r20_m4['M_BH'] > 4000.0 and r20_m3['M_BH'] < 200.0

# 6B. Chon & Omukai (2025, arXiv:2412.14900) / Nandal & Chon (2026) 2 Myr sequence
print("\n6B. Chon & Omukai (2025) / Nandal & Chon (2026) 2 Myr sequence (Mdot_ap=0.35, M_res=1e5 Msun, lam_1pc=0.075, n_init=100, T_cmb=37.6 K):")
nc_obs = {1e-5: (72492, 1.948, "GR"), 1e-4: (82193, 1.962, "GR"), 1e-3: (32629, 2.029, "He"), 1e-2: (2270, 1.829, "He")}
for Z in [1e-6, 1e-5, 1e-4, 1e-3, 2e-3, 3e-3, 5e-3, 1e-2]:
    rL = simulate_halo(0.35, 0.075, Z, R_ap_pc=1.0, M_ap_msun=1e5, M_res_msun=1e5,
                       G0_fuv=160.0, T_cmb=37.6, n_init=100.0, feedback=True, crit_mode="hosokawa", t_frag_Myr=0.35)
    rF = simulate_halo(0.35, 0.075, Z, R_ap_pc=1.0, M_ap_msun=1e5, M_res_msun=1e5,
                       G0_fuv=160.0, T_cmb=37.6, n_init=100.0, feedback=True, crit_mode="hosokawa", t_frag_Myr=0.70)
    rU = simulate_halo(0.35, 0.075, Z, R_ap_pc=1.0, M_ap_msun=1e5, M_res_msun=1e5,
                       G0_fuv=160.0, T_cmb=37.6, n_init=100.0, feedback=True, crit_mode="hosokawa", t_frag_Myr=np.inf)
    rF_n26 = simulate_halo(0.35, 0.075, Z, R_ap_pc=1.0, M_ap_msun=1e5, M_res_msun=1e5,
                           G0_fuv=160.0, T_cmb=37.6, n_init=100.0, feedback=True, crit_mode="nandal26", t_frag_Myr=0.70)
    obs_s = f"| Obs: {nc_obs[Z][0]:5d} Msun ({nc_obs[Z][1]:.2f} Myr, {nc_obs[Z][2]})" if Z in nc_obs else ""
    print(f"  Z={Z:6.0e}: Hoso [L/F/U]=[{rL['M_BH']:6.0f}/{rF['M_BH']:6.0f}/{rU['M_BH']:6.0f}] (F: gas={rF['f_gas']*100:4.1f}%, mig={rF['f_mig']*100:4.1f}%) | N26(F)={rF_n26['M_BH']:6.0f} {obs_s}")

# Also check Z=1e-2 with dark-matter-assisted outer potential (f_g=0.5) & feedback off vs on (Hosokawa latched vs reversible)
print("\n  Z=1e-02 dark-matter-assisted outer potential check (f_g=0.5 vs f_g=1.0, Closure F, Mdot_ap=0.35, M_res=1e5):")
for fg_c in [1.0, 0.5]:
    r_nf = simulate_halo(0.35, 0.075, 1e-2, R_ap_pc=1.0, M_ap_msun=1e5, M_res_msun=1e5, f_g=fg_c,
                         G0_fuv=160.0, T_cmb=37.6, n_init=100.0, feedback=False, t_frag_Myr=0.70)
    r_nf_U = simulate_halo(0.35, 0.075, 1e-2, R_ap_pc=1.0, M_ap_msun=1e5, M_res_msun=1e5, f_g=fg_c,
                           G0_fuv=160.0, T_cmb=37.6, n_init=100.0, feedback=False, t_frag_Myr=np.inf)
    r_hrev = simulate_halo(0.35, 0.075, 1e-2, R_ap_pc=1.0, M_ap_msun=1e5, M_res_msun=1e5, f_g=fg_c,
                           G0_fuv=160.0, T_cmb=37.6, n_init=100.0, feedback=True, crit_mode="hosokawa", reversible_fb=True, t_frag_Myr=0.70)
    r_hlat = simulate_halo(0.35, 0.075, 1e-2, R_ap_pc=1.0, M_ap_msun=1e5, M_res_msun=1e5, f_g=fg_c,
                           G0_fuv=160.0, T_cmb=37.6, n_init=100.0, feedback=True, crit_mode="hosokawa", reversible_fb=False, t_frag_Myr=0.70)
    print(f"    f_g={fg_c:.1f}: NoFB(U)={r_nf_U['M_BH']:6.0f}, NoFB(F)={r_nf['M_BH']:6.0f} | Hoso_rev(F)={r_hrev['M_BH']:6.0f} | Hoso_lat(F)={r_hlat['M_BH']:6.0f} Msun")

# 6C. Spin sequence (Regimes I -> II -> III -> Kiyuna multi-SMS) at R_ap=10 pc, Mdot=0.3 Msun/yr, Z=1e-6
print("\n6C. Spin sequence at R_ap=10 pc (Mdot_ap=0.3 Msun/yr, M_ap=5e5 Msun, Z=1e-6 Zsun):")
for lam in [0.005, 0.02, 0.03, 0.05, 0.08, 0.12, 0.20, 0.30]:
    r = simulate_halo(0.3, lam, 1e-6, R_ap_pc=10.0, M_ap_msun=5.0e5, feedback=True, crit_mode="nandal26")
    print(f"  lam_10pc={lam:5.3f}: Reg={r['regime']:3s} | Rd_f={r['R_d_au']:7.0f} au, N_SMS={r['N_SMS']:4.1f} | M_BH={r['M_BH']:7.0f} (gas={r['f_gas']*100:5.1f}%, mig={r['f_mig']*100:4.1f}%), M_comp={r['M_comp']:7.0f}, eps_cas={r['eps_cas']:.3f}, t={r['t_BH_Myr']:.2f} Myr")

r_M21 = simulate_halo(0.3, 0.08, 1e-6, R_ap_pc=10.0, M_ap_msun=5.0e5, feedback=True)
assert r_M21['regime'] == "III" and 1.8 < r_M21['N_SMS'] < 3.0
r_K24 = simulate_halo(0.3, 0.20, 1e-6, R_ap_pc=10.0, M_ap_msun=5.0e5, feedback=True)
assert r_K24['regime'] == "III" and 4.0 < r_K24['N_SMS'] < 6.0

# =====================================================================
# SECTION 7: CLOSURE-BRACKETED SEEDZ (2026) CANDIDATE BOX EVALUATION
# =====================================================================
print("\n=========================================================================")
print("7. CLOSURE-BRACKETED SEEDZ (2026) CANDIDATE BOX (R_ap=10 pc, M_ap=5e5 Msun)")
print("=========================================================================")
print("Format: M_BH [Msun] & (eps_cas) across Closure [L / F / U] at lam_10pc = 0.05 (f_g=1.0, crit_mode=nandal26):")
for Mdot_10 in [0.02, 0.05, 0.10, 0.30, 1.00]:
    for Z in [1e-6, 1e-4, 1e-3, 2e-3, 3e-3, 5e-3, 1e-2]:
        rL = simulate_halo(Mdot_10, 0.05, Z, R_ap_pc=10.0, M_ap_msun=5.0e5, G0_fuv=160.0, crit_mode="nandal26", t_frag_Myr=0.35)
        rF = simulate_halo(Mdot_10, 0.05, Z, R_ap_pc=10.0, M_ap_msun=5.0e5, G0_fuv=160.0, crit_mode="nandal26", t_frag_Myr=0.70)
        rU = simulate_halo(Mdot_10, 0.05, Z, R_ap_pc=10.0, M_ap_msun=5.0e5, G0_fuv=160.0, crit_mode="nandal26", t_frag_Myr=np.inf)
        print(f"  Mdot={Mdot_10:4.2f}, Z={Z:5.0e} | M_BH [L/F/U] = [{rL['M_BH']:7.0f} / {rF['M_BH']:7.0f} / {rU['M_BH']:7.0f}] | eps_cas [L/F/U] = [{rL['eps_cas']:.3f} / {rF['eps_cas']:.3f} / {rU['eps_cas']:.3f}] | Reg(F)={rF['regime']:3s}")

print("\nSpin dependence across SEEDZ box at Mdot_10 = 0.30 Msun/yr (Closure F, lam_10pc = 0.02, 0.05, 0.12):")
for Z in [1e-6, 1e-4, 1e-3, 2e-3, 3e-3, 5e-3, 1e-2]:
    r1 = simulate_halo(0.30, 0.02, Z, t_frag_Myr=0.70)
    r2 = simulate_halo(0.30, 0.05, Z, t_frag_Myr=0.70)
    r3 = simulate_halo(0.30, 0.12, Z, t_frag_Myr=0.70)
    print(f"  Z={Z:5.0e} | lam=0.02: {r1['M_BH']:7.0f} ({r1['eps_cas']:.3f},{r1['regime']:3s}) | lam=0.05: {r2['M_BH']:7.0f} ({r2['eps_cas']:.3f},{r2['regime']:3s}) | lam=0.12: {r3['M_BH']:7.0f} ({r3['eps_cas']:.3f},{r3['regime']:3s})")

print("\nFeedback sensitivity check (Hosokawa fixed 0.04 vs Nandal & Chon 2026 evolving Mdot_crit, Closure F):")
for Mdot_t, Z_t in [(0.02, 1e-6), (0.02, 1e-4), (0.30, 3e-3), (0.30, 1e-2)]:
    rh = simulate_halo(Mdot_t, 0.02, Z_t, R_ap_pc=10.0, M_ap_msun=5.0e5, G0_fuv=160.0, crit_mode="hosokawa", t_frag_Myr=0.70)
    rn = simulate_halo(Mdot_t, 0.02, Z_t, R_ap_pc=10.0, M_ap_msun=5.0e5, G0_fuv=160.0, crit_mode="nandal26", t_frag_Myr=0.70)
    print(f"  Mdot={Mdot_t:.2f}, Z={Z_t:.0e}: Hosokawa -> M_BH={rh['M_BH']:6.0f} (Q={str(rh['quenched'])[0]}) | Nandal26 -> M_BH={rn['M_BH']:6.0f} (Q={str(rn['quenched'])[0]})")

rh_002 = simulate_halo(0.02, 0.02, 1e-4, crit_mode="hosokawa", t_frag_Myr=0.70)
rn_002 = simulate_halo(0.02, 0.02, 1e-4, crit_mode="nandal26", t_frag_Myr=0.70)
assert rh_002['quenched'] and 12000.0 < rh_002['M_BH'] < 16000.0
assert not rn_002['quenched'] and 38000.0 < rn_002['M_BH'] < 42000.0

# =====================================================================
# SECTION 8: PARAMETER SENSITIVITY SWEEPS
# =====================================================================
print("\n=========================================================================")
print("8. PARAMETER SENSITIVITY SWEEPS")
print("=========================================================================")
print("8A. Disk & stellar-clock parameters (fiducial Mdot=0.3 Msun/yr, lam=0.05, Z=1e-4):")
for ac in [0.1, 0.3, 1.0]:
    r = simulate_halo(0.3, 0.05, 1e-4, alpha_c=ac)
    print(f"  alpha_c={ac:4.2f}: M_BH={r['M_BH']:7.0f}, f_gas={r['f_gas']*100:5.1f}%, f_mig={r['f_mig']*100:5.1f}%, M_comp={r['M_comp']:6.0f}, R_crit={r['R_crit_au']:5.0f} au, Reg={r['regime']}")
for fh in [0.7, 1.0, 1.5]:
    r = simulate_halo(0.3, 0.05, 1e-4, f_H=fh)
    print(f"  f_H    ={fh:4.2f}: M_BH={r['M_BH']:7.0f}, f_gas={r['f_gas']*100:5.1f}%, f_mig={r['f_mig']*100:5.1f}%, M_comp={r['M_comp']:6.0f}, R_crit={r['R_crit_au']:5.0f} au, Reg={r['regime']}")
for fej in [0.02, 0.05, 0.15]:
    r = simulate_halo(0.3, 0.05, 1e-4, f_ej=fej)
    print(f"  f_ej   ={fej:4.2f}: M_BH={r['M_BH']:7.0f}, f_gas={r['f_gas']*100:5.1f}%, f_mig={r['f_mig']*100:5.1f}%, M_ej={r['M_ej']:6.0f}, eps_cas={r['eps_cas']:.3f}")
for fconv in [0.85, 0.90, 1.00]:
    r = simulate_halo(0.05, 0.02, 1e-4, t_inflow_Myr=3.0, t_end_Myr=3.0, f_conv=fconv)
    print(f"  f_conv ={fconv:4.2f} (Mdot=0.05, continuous inflow, nuclear-clock limited): M_BH={r['M_BH']:7.0f}, t_BH={r['t_BH_Myr']:.3f} Myr")

print("\n8B. Envelope-fragmentation & dark-matter gas-fraction sensitivity in the transition zone (Mdot=0.3, lam=0.05):")
for Zt in [2e-3, 3e-3, 5e-3]:
    for fg_s in [1.0, 0.5]:
        rL = simulate_halo(0.3, 0.05, Zt, f_g=fg_s, t_frag_Myr=0.35)
        rF = simulate_halo(0.3, 0.05, Zt, f_g=fg_s, t_frag_Myr=0.70)
        rU = simulate_halo(0.3, 0.05, Zt, f_g=fg_s, t_frag_Myr=np.inf)
        print(f"  Z={Zt:.0e}, f_g={fg_s:.1f} (t_cool={rU['t_cool_Myr']:4.2f} Myr): M_BH [L/F/U] = [{rL['M_BH']:7.0f} / {rF['M_BH']:7.0f} / {rU['M_BH']:7.0f}] | eps_cas [L/F/U] = [{rL['eps_cas']:.3f} / {rF['eps_cas']:.3f} / {rU['eps_cas']:.3f}]")

print(f"\nALL ASSERTIONS PASSED. Total runtime: {time.time() - t_start:.2f} s")
