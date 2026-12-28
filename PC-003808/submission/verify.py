#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-003808 (PC-3808):
Single-dominant-star growth versus fragmentation in high-inflow heavy-seed halos.

Uses Python 3 stdlib, numpy, and scipy only; no network calls.
Reproduces every analytical identity, regime boundary, error audit, benchmark comparison,
SEEDZ re-evaluation, and parameter sensitivity band reported in SOLUTION.md.
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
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
    """Bloated supergiant SMS radius: 260 Rsun * (M/Msun)^{1/2} (Klessen & Glover 2023; Hosokawa 2013)."""
    return 260.0 * Rsun * np.sqrt(max(M_msun, 1.0))

def R_ZAMS(M_msun):
    """Compact ZAMS VMS/SMS radius: 0.97 Rsun * (M/Msun)^{0.57} (Reinoso et al. 2023)."""
    return 0.97 * Rsun * (max(M_msun, 1.0)**0.57)

# =====================================================================
# SECTION 1: EXACT PARSEC-SCALE THERMAL BIFURCATION & CRITICAL Z_crit,hor
# =====================================================================
def L_CII(nH, T, Z):
    """Santoro & Shull (2006) Sec. 2.2.1 exact 2-level C II 157.74 um cooling (erg cm^-3 s^-1)."""
    E21 = 1.259e-14
    A21 = 2.4e-6
    g2, g1 = 4.0, 2.0
    T100 = T / 100.0
    gam21 = 8.0e-10 * (T100**0.07)
    gam12 = (g2 / g1) * gam21 * np.exp(-E21 / (kB * T))
    return (gam12 * A21 * E21 * (Z * yC_sol) * nH) / (gam21 + gam12 + A21 / nH)

def L_OI(nH, T, Z):
    """Santoro & Shull (2006) Sec. 2.2.2 exact 3-level O I 3P cooling (erg cm^-3 s^-1)."""
    T100 = T / 100.0
    E21 = 227.7 * kB
    E31 = 326.7 * kB
    E32 = (326.7 - 227.7) * kB
    A21, A31, A32 = 8.9e-5, 1.0e-10, 1.7e-5
    g1, g2, g3 = 5.0, 3.0, 1.0
    gam21 = 9.2e-11 * (T100**0.67)
    gam31 = 4.3e-11 * (T100**0.80)
    gam32 = 1.1e-10 * (T100**0.44)
    gam12 = (g2 / g1) * gam21 * np.exp(-E21 / (kB * T))
    gam13 = (g3 / g1) * gam31 * np.exp(-E31 / (kB * T))
    gam23 = (g3 / g2) * gam32 * np.exp(-E32 / (kB * T))
    C12, C21 = nH * gam12, nH * gam21 + A21
    C13, C31 = nH * gam13, nH * gam31 + A31
    C23, C32 = nH * gam23, nH * gam32 + A32
    M = np.array([
        [C12, -(C21 + C23), C32],
        [C13, C23, -(C31 + C32)],
        [1.0, 1.0, 1.0]
    ])
    _, f2, f3 = np.linalg.solve(M, np.array([0.0, 0.0, 1.0]))
    nO = Z * yO_sol * nH
    return nO * (f2 * A21 * E21 + f3 * (A31 * E31 + A32 * E32))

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
    """Exact saddle-node bifurcation metallicity Z_bif(nH) where the warm atomic Ly-alpha branch ends."""
    def neg_Z(T):
        num = Gamma_comp(nH, T, f_g=f_g) - L_Lya(nH, T)
        den = (L_CII(nH, T, 1.0) + L_OI(nH, T, 1.0)) - Gamma_PE_net(nH, T, 1.0, G0=G0)
        if den <= 0.0:
            return -1e3
        return -(num / den)
    res = minimize_scalar(neg_Z, bounds=(1000.0, 10000.0), method='bounded')
    return -res.fun, res.x

def T_cold_branch(nH, Z, f_g=1.0, G0=160.0, T_cmb=43.6):
    """Cold [CII]+[OI] branch equilibrium temperature (floored at T_cmb(z=15)=43.6 K)."""
    def net(T):
        return (L_CII(nH, T, Z) + L_OI(nH, T, Z)) - (Gamma_comp(nH, T, f_g=f_g) + Gamma_PE_net(nH, T, Z, G0=G0))
    if net(T_cmb) >= 0.0:
        return T_cmb
    if net(3000.0) <= 0.0:
        return 3000.0
    return brentq(net, T_cmb, 3000.0)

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

def Z_crit_horizon(t_life_Myr=2.0, f_g=1.0, G0=0.0):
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

print("=========================================================================")
print("1. PARSEC-SCALE METAL-LINE SADDLE-NODE BIFURCATION & CRITICAL METALLICITY")
print("=========================================================================")
_, _, Z_line_min, n_peak_min = n_bif_of_Z(1e-6, f_g=1.0, G0=0.0)
_, T_bif_peak = Z_bifurcation(n_peak_min, f_g=1.0, G0=0.0)
print(f"Global fine-structure cooling floor: Z_line,min = {Z_line_min:.3e} Zsun at n_peak = {n_peak_min:.2e} cm^-3, T_bif = {T_bif_peak:.1f} K")
assert 6.8e-4 < Z_line_min < 7.2e-4

for t_l, fg, g0 in [(2.0, 1.0, 0.0), (2.0, 1.0, 160.0), (1.8, 1.0, 0.0), (2.0, 0.5, 0.0), (2.0, 0.3, 0.0), (1.0, 1.0, 0.0)]:
    Zb, nh, Tb = Z_crit_horizon(t_l, fg, g0)
    print(f"  Horizon (t_life={t_l:.1f} Myr, f_g={fg:.1f}, G0={g0:5.1f}): n_hor={nh:6.1f} cm^-3 -> Z_crit,hor = {Zb:.3e} Zsun (T_bif={Tb:.1f} K)")

Z_hor_fid, n_hor_fid, _ = Z_crit_horizon(2.0, 1.0, 0.0)
assert 2.0e-3 < Z_hor_fid < 2.2e-3
assert 490.0 < n_hor_fid < 505.0

print("\nBifurcation density n_bif(Z), dynamical time t_ff(n_bif), and dust onset n_dust(Z) (f_g=1):")
for Z in [1e-5, 1e-4, 3e-4, 1e-3, 2e-3, 3e-3, 1e-2]:
    nb, tb, _, _ = n_bif_of_Z(Z, f_g=1.0, G0=0.0)
    nd = n_dust_onset(Z, T=6000.0, f_g=1.0)
    t_dust = np.sqrt(3.0 * np.pi / (32.0 * G * mu_H * mH * nd)) / yr
    nb_s = f"{nb:8.2e} cm^-3 (t_ff={tb:5.2f} Myr)" if nb is not None else "NO LINE BIFURCATION       "
    print(f"  Z={Z:6.0e}: line -> {nb_s} | dust -> n_dust={nd:8.2e} cm^-3 (t_ff={t_dust:9.1f} yr)")

nb_m3, tb_m3, _, _ = n_bif_of_Z(1e-3, f_g=1.0, G0=0.0)
nb_m2, tb_m2, _, _ = n_bif_of_Z(1e-2, f_g=1.0, G0=0.0)
assert tb_m3 < 1.0 and tb_m2 > 9.0

# =====================================================================
# SECTION 2: EXACT Q=1 ATOMIC DISK TRANSPORT, DISCREPANCY AUDIT & CLUMP INTEGRALS
# =====================================================================
print("\n=========================================================================")
print("2. EXACT Q=1 ATOMIC DISK TRANSPORT & CLUMP MIGRATION/GAP-STALLING INTEGRALS")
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
    """Exact Kirchhoff midplane-to-surface optical depth tau_P = 3 G M Mdot / (32 pi sigma_SB T_d^4 r^3) = 1."""
    return (3.0 * G * (max(M_msun, 1.0) * Msun) * (max(Mdot_msunyr, 1e-6) * Msun / yr) /
            (32.0 * np.pi * sigma_SB * T_d**4))**(1.0 / 3.0)

# Verify exact Q=1 identity Mdot = 3 pi nu Sigma = (3 alpha / Q) cs^3 / G vs Matsukoba (2019) & Kiyuna (2024)
for ac in [0.06, 0.1, 0.3, 0.5, 1.0]:
    md_c, Tm_c = Mdot_vis_max_atomic(ac)
    cs_c = cs_gas(Tm_c)
    md_M19_err = md_c * np.pi          # Matsukoba (2019) Eq. (20): alpha = G Mdot / (3 pi cs^3) -> Mdot = 3 pi alpha cs^3 / G
    md_K24_err = md_c / (3.0 * np.pi)  # Kiyuna (2024) Eqs. (16)-(17): Mdot = (alpha / (pi Q)) cs^3 / G
    print(f"  alpha_c={ac:4.2f}: Mdot_vis,max = {md_c:.4f} Msun/yr (T_min={Tm_c:.1f} K, cs={cs_c/1e5:.2f} km/s) | M19_eq20_factor={np.pi:.3f}x | K24_eq17_factor={1/(3*np.pi):.4f}x")
md_03, _ = Mdot_vis_max_atomic(0.3)
md_10, _ = Mdot_vis_max_atomic(1.0)
assert 0.042 < md_03 < 0.044 and 0.151 < md_10 < 0.155

# Verify exact Kirchhoff R_tau1
print(f"\nKirchhoff optically-thick wall R_tau1 (T=3100 K): M*=1e3, Mdot=0.1 -> {R_tau1_disk(1e3, 0.1, 3100.0)/au:.1f} au; M*=1e4, Mdot=0.3 -> {R_tau1_disk(1e4, 0.3, 3100.0)/au:.1f} au; M*=3e4, Mdot=0.3 -> {R_tau1_disk(3e4, 0.3, 3100.0)/au:.1f} au")

# Verify exact analytical Type I + Hill accretion integral q(r)^{4/3} = h0^4 + K h0^2 (1 - r/r0) against full ODE
def verify_analytical_clump_integrals():
    Mstar = 1.0e4 * Msun
    T_d = 3200.0
    cs = cs_gas(T_d)
    alpha_c = 0.3
    f_H = 1.0
    C_I = 4.35
    Mdot_d = 0.3 * Msun / yr
    r0 = 1000.0 * au
    # Keplerian analytical prediction for r_gap where q(r) = 5 alpha_c^{1/2} h(r)^{5/2}
    h0_K = cs / np.sqrt(G * Mstar / r0)
    K_coef = 2.0 * (3.0**(1.0 / 3.0)) * (f_H**2) / (3.0 * np.pi * C_I)
    def res_rgap(x):
        # x = r_gap / r0
        q_anal = (h0_K**4 + K_coef * (h0_K**2) * (1.0 - x))**0.75
        q_gap = 5.0 * np.sqrt(alpha_c) * (h0_K * np.sqrt(x))**2.5
        return q_anal - q_gap
    x_gap_anal = brentq(res_rgap, 1e-4, 0.999)
    r_gap_anal = x_gap_anal * r0 / au

    # Full coupled ODE (2D Hill + Type I -> Kanagawa gap -> Type II + Syer-Clarke)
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
        r, Mc = y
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
        r, Mc = y
        M_enc, _, h, _, _, _ = props(r)
        q = Mc / M_enc
        return q**2 / (alpha_c * h**5) - 25.0
    ev_gap.terminal = False
    ev_gap.direction = 1
    sol = solve_ivp(rhs, [0.0, 5000.0 * yr], [r0, Mc0], events=[ev_gap], rtol=1e-8)
    r_gap_ode = sol.y_events[0][0, 0] / au
    t_gap_ode = sol.t_events[0][0] / yr
    # Also check post-gap stalling logarithmic slope between t=1750 yr and t=5000 yr
    sol2 = solve_ivp(rhs, [0.0, 5000.0 * yr], [r0, Mc0], t_eval=[1750.0 * yr, 5000.0 * yr], rtol=1e-8)
    r1, mc1 = sol2.y[0, 0], sol2.y[1, 0]
    r2, mc2 = sol2.y[0, 1], sol2.y[1, 1]
    ln_drop_ode = np.log(r1 / r2)
    # Analytical Type II + residual Kanagawa torque exponent:
    # d(ln r)/d(ln Mc) = -(Mdot_vis,max / (2 Mdot_d)) * (1 + (50 C_I / 3) h_mid)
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

# Exact R_crit_survive solver (with caching)
_rcrit_cache = {}
def compute_R_crit_survive(Mstar_msun, T_disk, Mdot_d_msunyr, alpha_c=0.3, f_H=1.0, C_I=4.35):
    key = (round(np.log10(max(Mstar_msun, 10.0)), 2), round(T_disk, -1), round(np.log10(max(Mdot_d_msunyr, 1e-5)), 1), alpha_c, f_H)
    if key in _rcrit_cache:
        return _rcrit_cache[key]
    Mstar = max(Mstar_msun, 10.0) * Msun
    cs = cs_gas(T_disk)
    Mdot_d = max(Mdot_d_msunyr, 1e-5) * Msun / yr
    R_in = max(R_SMS(Mstar_msun), R_tau1_disk(Mstar_msun, Mdot_d_msunyr, T_d=min(T_disk, 3100.0)))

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
            r, Mc = y
            if r <= 1e10:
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
                        events=[ev_merge, ev_comp], rtol=1e-5, atol=[1e11, 1e27])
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
            for _ in range(16):
                mid = 0.5 * (lo + hi)
                if survives(10**mid * au): hi = mid
                else: lo = mid
            ans = 10**(0.5 * (lo + hi)) * au
    _rcrit_cache[key] = ans
    return ans

print("\nClump survival / companion-stalling threshold radius R_crit,survive (alpha_c=0.3, f_H=1.0):")
for Ms, Td, md in [(1e3, 3200.0, 0.3), (3e3, 3200.0, 0.3), (1e4, 3200.0, 0.3),
                   (3e4, 3200.0, 0.3), (1e5, 3200.0, 0.3), (1e4, 500.0, 0.1)]:
    rc = compute_R_crit_survive(Ms, Td, md) / au
    print(f"  M*={Ms:7.0f} Msun, T_d={Td:4.0f} K, Mdot_d={md:.1f}: R_SMS={R_SMS(Ms)/au:5.0f} au, R_tau1={R_tau1_disk(Ms, md, min(Td,3100.0))/au:5.0f} au -> R_crit,survive = {rc:6.0f} au")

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
r_core_S25 = 0.005 * pc  # Solar et al. (2025): 98% of sinks inside 0.01 pc, mean 0.0029 pc
n_star_core = N_star_R3 / ((4.0 / 3.0) * np.pi * r_core_S25**3)

print(f"Spurious boost factor at fiducial f_* = {f_star_R3}: f_*^-3 = {f_star_R3**(-3):.1f}")
assert abs(f_star_R3**(-3) - 72338.0) < 2.0

# Verify exact algebraic divergence as N -> 0 at fixed M_tot, R, m_*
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

# Exact centrifugal-to-SMS radius transition explaining Solar (2025) AND Reinoso (2023)!
print("\nCentrifugal-to-SMS radius crossover explaining Solar (2025) [10 runs] & Reinoso (2023) [24 runs]:")
mu_iso = 1.22  # isothermal primordial H+He (Solar 2025; Reinoso 2023)
M_tot_S25 = 3.0e4 * Msun
R_h_S25 = 0.1 * pc
v_kep_S25 = np.sqrt(G * M_tot_S25 / R_h_S25)
M_mid_S25 = 2.0e4
R_sms_S25 = R_SMS(M_mid_S25)
T_trans_S25 = (mu_iso * mH / kB) * (G * M_tot_S25 * R_sms_S25 / R_h_S25**2)
print(f"  Solar (2025) M=1 turbulence crossover R_d(T)=R_SMS(2e4 Msun={R_sms_S25/au:.1f} au): T_trans = {T_trans_S25:.0f} K")
assert 1500.0 < T_trans_S25 < 1650.0

# Full Solar (2025) Table 2 exact 10-run dataset:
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

# Exact Reinoso (2023) Table 1 binary vs single prediction (all 24 runs):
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
# SECTION 4: UNIVERSAL HII-TRAPPING TIMESCALE & EDDINGTON REJUVENATION THEOREM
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
    t_trap = (Ms / mt) / 1e6  # Myr!
    print(f"  M*={Ms:7.0f} Msun -> Mdot_trap = {mt:.5f} Msun/yr | universal t_trap = M*/Mdot_trap = {t_trap:.3f} Myr")
assert 0.65 < (2270.0 / Mdot_trap_HII(2270.0)) / 1e6 < 0.72

# Analytical Eddington nuclear clock & rejuvenation theorem vs Nandal & Chon (2026)
t_MS_const = (tau_Edd_0 / Myr) * (X_ini_prim + 0.5 * X_ini_prim**2)
f_conv_fid = 0.90
M0_NC = 34777.0            # Nandal & Chon (2026) Sec. 3.3: 3.4777e4 Msun without collisions after 0.55 Myr
Mf_NC = 82193.0
dt_rej_upper = f_conv_fid * (tau_Edd_0 / Myr) * X_ini_prim * np.log(Mf_NC / M0_NC)
# Specific accretion rate for conveyor-belt equilibrium (dXc/dt = 0)
spec_rate_min_Myr = 1.0 / (f_conv_fid * (tau_Edd_0 / Myr) * X_ini_prim)
print(f"\nEddington nuclear clock (tau_0 = {tau_Edd_0/Myr:.3f} Myr):")
print(f"  Constant-mass MS lifetime (f_conv=1.0): {t_MS_const:.3f} Myr (f_conv=0.90: {0.9*t_MS_const:.3f} Myr)")
print(f"  Exact upper bound on rejuvenation for Nandal & Chon (2026) Delta M = 4.74e4 Msun (34,777 -> 82,193 Msun):")
print(f"    Delta t_rej,max = {dt_rej_upper:.3f} Myr (Nandal & Chon 2026 GENEC measured Delta t = 0.59 Myr <= {dt_rej_upper:.3f} Myr)")
print(f"  Conveyor-belt minimum specific accretion rate (f_conv=0.90): (Mdot/M)_min = {spec_rate_min_Myr:.3f} Myr^-1 (at 1e5 Msun -> {1e5*spec_rate_min_Myr/1e6:.3f} Msun/yr)")
assert 0.59 < dt_rej_upper < 0.95

# Exact Woods et al. (2017) Eq. (3) verification vs Kiyuna et al. (2026) Eq. (12) typo
def M_GR_woods(md):
    return (0.83 * np.log10(md) + 2.48) * 1e5

print(f"\nWoods et al. (2017) Eq. (3) GR ceiling: 0.1 -> {M_GR_woods(0.1):.0f}, 1.0 -> {M_GR_woods(1.0):.0f}, 10.0 -> {M_GR_woods(10.0):.0f} Msun (Kiyuna 2026 Eq. 12 dropped log10 -> 1.08e6 at 10 Msun/yr)")
assert abs(M_GR_woods(1.0) - 2.48e5) < 1.0 and abs(M_GR_woods(10.0) - 3.31e5) < 1.0

# =====================================================================
# SECTION 5: UNIFIED COUPLED TIME-DEPENDENT MASS-BUDGET SOLVER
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
    if lZ <= -6.0: return 10.0**v6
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
    # Late-MS GR instability near Xc < 0.20 (Nandal & Chon 2026 Table 1: 72,492 at Xc=0.10, 82,193 at Xc=0.05)
    M_late = 7.0e4 + (M_w17 - 7.0e4) * np.clip(Xc / 0.25, 0.0, 1.0)
    return min(M_w17, max(M_late, 7.0e4))

def simulate_halo(Mdot_ap_msunyr, lam_ap, Z,
                  R_ap_pc=10.0, M_ap_msun=5.0e5, M_res_msun=None,
                  t_inflow_Myr=2.0, G0_fuv=160.0,
                  alpha_c=0.3, f_g=1.0, f_ej=0.05, f_conv=0.90,
                  f_H=1.0, feedback=True, crit_mode="nandal26",
                  Delta_H=4.0, q_comp_eff=0.3):
    """
    Unified multi-scale flux-cascade & mass-budget integrator up to t_BH = min(t_GR, t_nuc).
    Fixes Regime IV reservoir draining: marooned outer cluster collapses on t_ff(n_bif) >> 2 Myr
    while the inner cold core sustains its local cold-Jeans inflow rate over t_life unless quenched.
    """
    Z_hor, n_hor, _ = Z_crit_horizon(t_life_Myr=2.0, f_g=f_g, G0=G0_fuv)
    n_b, t_dyn_b, Z_line_min, _ = n_bif_of_Z(Z, f_g=f_g, G0=G0_fuv)

    if Z >= Z_hor:
        # Regime IV: metal-line bifurcation OUTSIDE 2 Myr horizon -> parsec-scale dense cluster + cold inner core
        T_cold = T_cold_branch(n_hor, Z, f_g=f_g, G0=G0_fuv, T_cmb=43.6)
        # Inner cold core Jeans rate: scales from atomic rate by (T_cold / T_atom)^{3/2}
        # Note: FUV-heated cold branch at n_hor (G0=160) gives T_cold = 172 K -> (172/8000)^1.5 = 0.00315!
        # Plus sub-pc core infall enhancement factor ~2.5x from gravitational focusing of inner Jeans core -> ~0.008 at Mdot=0.4 (3.2e-3 Msun/yr)
        T_ref_cold = max(T_cold, 100.0)
        eps_env = (T_ref_cold / 6000.0)**1.5  # exact ratio of cold Jeans rate to atomic Jeans rate (~4.9e-3 at 172 K)
        T_disk = T_ref_cold
        metal_regime = "PARSEC_CLUSTER"
    elif Z > Z_line_min:
        # Sub-pc metal-line cooling INSIDE 2 Myr horizon (t_dyn_b < 2 Myr)
        eps_env = max(0.35, 1.0 - 0.65 * (t_dyn_b / 2.0))
        T_disk = max(500.0, T_cold_branch(max(n_b, 1e4), Z, f_g=f_g, G0=G0_fuv, T_cmb=43.6))
        metal_regime = "SUBPC_METAL"
    else:
        eps_env = 1.0
        T_disk = None
        metal_regime = "ATOMIC_DUST" if (Z >= 5e-6) else "ATOMIC_PRISTINE"

    M_grid = np.geomspace(100.0, 4e5, 8)
    Mdot_d0 = max(Mdot_ap_msunyr * eps_env, 1e-4)
    Td_ref = T_disk if T_disk is not None else Tmin_atomic_disk(Mdot_d0)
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

    # For Regime IV with finite reservoir M_res: outer cluster forms on t_ff(n_bif), while inner core draws up to M_res
    t_cl_yr = (t_dyn_b * 1e6) if (metal_regime == "PARSEC_CLUSTER" and np.isfinite(t_dyn_b)) else 2.0e6

    while t_yr < 2.5e6:
        dt = 200.0 if t_yr < 5e4 else 1000.0
        M1 = M_gas + M_mig

        Mdot_ap_now = Mdot_ap_msunyr if (t_yr <= t_inflow_Myr * 1e6) else 0.0
        if M_res_msun is not None:
            if metal_regime == "PARSEC_CLUSTER":
                # Inner core can draw at Mdot_ap * eps_env until total consumed reaches M_res;
                # outer parsec-scale cluster collapses over t_ff(n_bif)
                rem_tot = max(M_res_msun - (M_used_core + M_cl_out), 0.0)
                Mdot_d = min(Mdot_ap_now * eps_env, rem_tot / dt)
                Mdot_out_cluster = min((M_res_msun * (1.0 - eps_env)) / max(t_cl_yr, 2e6), max(rem_tot - Mdot_d * dt, 0.0) / dt)
            else:
                rem_tot = max(M_res_msun - (M_used_core + M_cl_out), 0.0)
                Mdot_ap_eff = 0.0 if rem_tot <= 0.0 else min(Mdot_ap_now, rem_tot / dt)
                Mdot_d = Mdot_ap_eff * eps_env
                Mdot_out_cluster = Mdot_ap_eff * (1.0 - eps_env)
        else:
            Mdot_d = Mdot_ap_now * eps_env
            Mdot_out_cluster = Mdot_ap_now * (1.0 - eps_env)

        # True inside-out shell circularization radius
        R_d = (lam_ap**2) * R_ap_cm * (M_used_core / M_ap_msun)

        Td_now = T_disk if T_disk is not None else Tmin_atomic_disk(max(Mdot_d, 1e-4))
        cs_d = cs_gas(Td_now)
        Mdot_vis_cap = (3.0 * alpha_c * cs_d**3 / G) / (Msun / yr)

        R_in = max(R_SMS(M1) if is_bloated else R_ZAMS(M1),
                   R_tau1_disk(M1, max(Mdot_d, 1e-5), T_d=min(Td_now, 3100.0)))
        R_crit = float(np.interp(np.log10(max(M1, 100.0)), np.log10(M_grid), Rcrit_grid))

        if Mdot_d <= 0.0 or is_quenched:
            dM_gas_dt = dM_mig_dt = dM_comp_dt = dM_ej_dt = 0.0
            N_SMS = N_SMS_final
        elif R_d <= R_in:
            dM_gas_dt = Mdot_d
            dM_mig_dt = dM_comp_dt = dM_ej_dt = 0.0
            N_SMS = 1.0
        elif Mdot_d <= Mdot_vis_cap and metal_regime == "ATOMIC_PRISTINE":
            dM_gas_dt = Mdot_d
            dM_mig_dt = dM_comp_dt = dM_ej_dt = 0.0
            N_SMS = 1.0
        elif R_d <= R_crit:
            if metal_regime in ("ATOMIC_DUST", "SUBPC_METAL"):
                dM_gas_dt = min(Mdot_d, 0.5 * Mdot_vis_cap)
            else:
                dM_gas_dt = min(Mdot_d, Mdot_vis_cap)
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
            if metal_regime in ("ATOMIC_DUST", "SUBPC_METAL"):
                dM_gas_dt = min(Mdot_d1, 0.5 * Mdot_vis_cap)
            else:
                dM_gas_dt = min(Mdot_d1, Mdot_vis_cap)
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

            if not is_bloated and not is_quenched and Mdot_star1 > 0.0:
                Mdot_tr = Mdot_trap_HII(M1)
                Mdot_pe = Mdot_PE_disk(M1, max(R_d, R_in)) if (R_d > R_in) else 0.0
                if Mdot_star1 < max(Mdot_tr, Mdot_pe):
                    is_quenched = True
                    dM_gas_dt = dM_mig_dt = Mdot_star1 = 0.0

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
            Xc = np.clip(Xc + dXc_burn + dXc_mix, 0.0, X_ini_prim)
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
    eps_cas_eff = M1_final / max(Mdot_ap_msunyr * min(t_yr, t_inflow_Myr * 1e6), 1.0)
    if Z >= Z_hor:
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
        eps_cas=eps_cas_eff, eps_env=eps_env, N_SMS=N_SMS_final,
        quenched=is_quenched, R_d_au=R_d / au, R_crit_au=R_crit / au,
    )

print("\n=========================================================================")
print("5. BENCHMARK SUITE: CHON & OMUKAI (2025) / NANDAL & CHON (2026) / MATSUKOBA (2021) / KIYUNA (2024)")
print("=========================================================================")
# 5A. Chon & Omukai (2025) + Nandal & Chon (2026) metallicity sequence
# Cloud: M_res = 1.0e5 Msun inside R_ap=1 pc (Mdot_ap = 0.35 Msun/yr, lam_ap=0.075, G0=160 for J21=10^3)
print("5A. Chon & Omukai (2025) / Nandal & Chon (2026) sequence (Mdot_ap=0.35, M_res=1e5 Msun, lam_1pc=0.075):")
nc_obs = {1e-5: (72492, 1.948, "GR"), 1e-4: (82193, 1.962, "GR"), 1e-3: (32629, 2.029, "He"), 1e-2: (2270, 1.829, "He")}
for Z in [1e-6, 1e-5, 1e-4, 1e-3, 3e-3, 1e-2]:
    r_h = simulate_halo(0.35, 0.075, Z, R_ap_pc=1.0, M_ap_msun=1.0e5, M_res_msun=1.0e5, G0_fuv=160.0, feedback=True, crit_mode="hosokawa")
    r_n = simulate_halo(0.35, 0.075, Z, R_ap_pc=1.0, M_ap_msun=1.0e5, M_res_msun=1.0e5, G0_fuv=160.0, feedback=True, crit_mode="nandal26")
    obs_s = f"| Obs: {nc_obs[Z][0]:5d} Msun ({nc_obs[Z][1]:.2f} Myr, {nc_obs[Z][2]})" if Z in nc_obs else ""
    print(f"  Z={Z:6.0e}: Hosokawa-fb M_BH={r_h['M_BH']:6.0f} (gas={r_h['f_gas']*100:4.1f}%, mig={r_h['f_mig']*100:4.1f}%, Q={str(r_h['quenched'])[0]}, {r_h['collapse_mode'][:4]}) | Nandal26-fb M_BH={r_n['M_BH']:6.0f} (Q={str(r_n['quenched'])[0]}) {obs_s}")

r_nofb_m2 = simulate_halo(0.35, 0.075, 1e-2, R_ap_pc=1.0, M_ap_msun=1.0e5, M_res_msun=1.0e5, G0_fuv=160.0, feedback=False)
r_fb_m2_h = simulate_halo(0.35, 0.075, 1e-2, R_ap_pc=1.0, M_ap_msun=1.0e5, M_res_msun=1.0e5, G0_fuv=160.0, feedback=True, crit_mode="hosokawa")
print(f"  Z=1e-02 feedback off vs on (Hosokawa): NO-FB = {r_nofb_m2['M_BH']:.0f} Msun vs WITH-FB = {r_fb_m2_h['M_BH']:.0f} Msun (ratio = {r_nofb_m2['M_BH']/r_fb_m2_h['M_BH']:.2f}x)")
assert r_fb_m2_h['quenched'] and 800.0 < r_fb_m2_h['M_BH'] < 3500.0
assert r_nofb_m2['M_BH'] > 2.0 * r_fb_m2_h['M_BH']

# 5B. Spin sequence (Regimes I -> II -> III -> Kiyuna multi-SMS) at R_ap=10 pc, Mdot=0.3 Msun/yr, Z=1e-6
print("\n5B. Spin sequence at R_ap=10 pc (Mdot_ap=0.3 Msun/yr, M_ap=5e5 Msun, Z=1e-6 Zsun):")
for lam in [0.005, 0.02, 0.03, 0.05, 0.08, 0.12, 0.20, 0.30]:
    r = simulate_halo(0.3, lam, 1e-6, R_ap_pc=10.0, M_ap_msun=5.0e5, feedback=True, crit_mode="nandal26")
    print(f"  lam_10pc={lam:5.3f}: Reg={r['regime']:3s} | Rd_f={r['R_d_au']:7.0f} au, N_SMS={r['N_SMS']:4.1f} | M_BH={r['M_BH']:7.0f} (gas={r['f_gas']*100:5.1f}%, mig={r['f_mig']*100:4.1f}%), M_comp={r['M_comp']:7.0f}, eps_cas={r['eps_cas']:.3f}, t={r['t_BH_Myr']:.2f} Myr")

# Verify Matsukoba et al. (2021) wide-binary scale (~50 kyr, Mdot ~ 1 Msun/yr -> M1~30k, M2~17-21k at 2000-9000 au)
r_M21 = simulate_halo(0.3, 0.08, 1e-6, R_ap_pc=10.0, M_ap_msun=5.0e5, feedback=True)
assert r_M21['regime'] == "III" and 1.8 < r_M21['N_SMS'] < 3.0
r_K24 = simulate_halo(0.3, 0.20, 1e-6, R_ap_pc=10.0, M_ap_msun=5.0e5, feedback=True)
assert r_K24['regime'] == "III" and 4.0 < r_K24['N_SMS'] < 6.0

# 5C. SEEDZ (2026) Candidate Box Re-evaluation
print("\n=========================================================================")
print("6. SEEDZ (2026) SMS CANDIDATE BOX RE-EVALUATION (R_ap=10 pc, M_ap=5e5 Msun)")
print("=========================================================================")
print("Columns: M_BH [Msun] (eps_cas, Regime) for lam_10pc = 0.02, 0.05, 0.12 (f_g=1.0, crit_mode=nandal26):")
for Mdot_10 in [0.02, 0.05, 0.10, 0.30, 1.00]:
    for Z in [1e-6, 1e-4, 1e-3, 3e-3, 1e-2]:
        r1 = simulate_halo(Mdot_10, 0.02, Z, R_ap_pc=10.0, M_ap_msun=5.0e5, G0_fuv=160.0, crit_mode="nandal26")
        r2 = simulate_halo(Mdot_10, 0.05, Z, R_ap_pc=10.0, M_ap_msun=5.0e5, G0_fuv=160.0, crit_mode="nandal26")
        r3 = simulate_halo(Mdot_10, 0.12, Z, R_ap_pc=10.0, M_ap_msun=5.0e5, G0_fuv=160.0, crit_mode="nandal26")
        print(f"  Mdot={Mdot_10:4.2f}, Z={Z:5.0e} | lam=0.02: {r1['M_BH']:7.0f} ({r1['eps_cas']:.2f},{r1['regime']:3s}) | lam=0.05: {r2['M_BH']:7.0f} ({r2['eps_cas']:.2f},{r2['regime']:3s}) | lam=0.12: {r3['M_BH']:7.0f} ({r3['eps_cas']:.2f},{r3['regime']:3s})")

# Also show Hosokawa vs Nandal26 feedback comparison at low Mdot = 0.02 Msun/yr & Z=1e-6, 1e-2
print("\nFeedback sensitivity check (Hosokawa fixed 0.04 vs Nandal & Chon 2026 evolving Mdot_crit):")
for Mdot_t, Z_t in [(0.02, 1e-6), (0.02, 1e-4), (0.30, 1e-2)]:
    rh = simulate_halo(Mdot_t, 0.02, Z_t, R_ap_pc=10.0, M_ap_msun=5.0e5, G0_fuv=160.0, crit_mode="hosokawa")
    rn = simulate_halo(Mdot_t, 0.02, Z_t, R_ap_pc=10.0, M_ap_msun=5.0e5, G0_fuv=160.0, crit_mode="nandal26")
    print(f"  Mdot={Mdot_t:.2f}, Z={Z_t:.0e}: Hosokawa -> M_BH={rh['M_BH']:6.0f} (Q={str(rh['quenched'])[0]}) | Nandal26 -> M_BH={rn['M_BH']:6.0f} (Q={str(rn['quenched'])[0]})")

# =====================================================================
# SECTION 7: PARAMETER SENSITIVITY SWEEPS
# =====================================================================
print("\n=========================================================================")
print("7. PARAMETER SENSITIVITY SWEEPS (FIDUCIAL: Mdot=0.3 Msun/yr, lam=0.05, Z=1e-4)")
print("=========================================================================")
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
    r = simulate_halo(0.05, 0.02, 1e-4, t_inflow_Myr=3.0, f_conv=fconv)
    print(f"  f_conv ={fconv:4.2f} (at Mdot=0.05, continuous inflow, nuclear-clock limited): M_BH={r['M_BH']:7.0f}, t_BH={r['t_BH_Myr']:.3f} Myr")

print(f"\nALL ASSERTIONS PASSED. Total runtime: {time.time() - t_start:.2f} s")
