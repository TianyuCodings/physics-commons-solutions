#!/usr/bin/env python3
"""
Independent verification script for Physics Commons Problem PC-98 (PC-000098):
"Deficit of bright evolved giants near the Galactic Center" (Revision Round 2)

Uses ONLY Python 3 stdlib, numpy, and scipy; NO network access.
Independently computes and asserts every analytical identity, limiting case,
numerical table, valid outer-core slope upper bound, inner-2" surface-density
and Poisson consistency audit, sensitivity band, convergence test, and theorem
bound reported in SOLUTION.md, CHANGES.md, and README.md.
"""

import math
import time
import numpy as np
from scipy import integrate, special, linalg, stats

t_start = time.time()

# =============================================================================
# Physical & Galactic Center Constants (CGS; GRAVITY 2020/2024, Schodel+2020)
# =============================================================================
G = 6.67430e-8
Msun = 1.98847e33
Rsun = 6.957e10
Lsun = 3.828e33
pc = 3.085677581491367e18
yr = 3.15576e7
Myr = 1e6 * yr
Gyr = 1e9 * yr
c_light = 2.99792458e10
km_s = 1e5
sigma_SB = 5.670374419e-5

M_bh = 4.3e6 * Msun           # Sgr A* mass (GRAVITY 2020/2024; KG26; RQ26)
d_GC = 8246.0 * pc            # GC distance (GRAVITY 2020)
arcsec_pc = (d_GC * (np.pi / (180.0 * 3600.0))) / pc  # 0.039978 pc/arcsec
as2_pc2 = arcsec_pc**2
A_K = 2.62                    # Mean K_s extinction (Schodel+2020)
DM = 5.0 * np.log10(d_GC / (10.0 * pc))  # 14.581 mag

# =============================================================================
# Red Giant Structure, Evolution & K-Band Mapping (MESA-calibrated)
# =============================================================================
T0_yr = 1.0e9
xi_RGB = 1.4
A_RGB = xi_RGB / (T0_yr * (2.0**xi_RGB))  # yr^-1
R_tip = 165.0  # Rsun (tip of 1 Msun Z~1.5 Zsun RGB)
R_RC = 10.5    # Rsun (Red Clump radius)
t_RC_tot = 1.0e8  # 100 Myr core He-burning Red Clump lifetime

def T_RG_cgs(R_rsun):
    """RGB radius-doubling timescale R/Rdot [s] (Rom & Quataert 2026 Eq. 1)."""
    return np.where(R_rsun >= 2.0,
                    T0_yr * yr * (R_rsun / 2.0)**(-xi_RGB),
                    T0_yr * yr * (R_rsun / 2.0)**(-5.0))

def E_bin_cgs(R_rsun):
    """RGB envelope binding energy [erg] (Rom & Quataert 2026 Eq. 2)."""
    return 3.0e47 * (R_rsun / 10.0)**(-0.8)

def m_c_cgs(R_rsun):
    """RGB helium core mass [g] (Rom & Quataert 2026 Eq. 3)."""
    return 0.25 * Msun * (R_rsun / 10.0)**0.2

def M_env_cgs(R_rsun):
    return Msun - m_c_cgs(R_rsun)

def v_esc_core_cgs(R_rsun):
    """Core escape velocity from envelope [cm/s] (Rom & Quataert 2026 Eq. 4)."""
    return np.sqrt(2.0 * E_bin_cgs(R_rsun) / m_c_cgs(R_rsun))

def Teff_RGB(R_rsun):
    """MESA-calibrated 1 Msun super-solar Hayashi track T_eff(R) [K]."""
    return 4450.0 * (R_rsun / 10.0)**(-0.12)

def L_RGB(R_rsun):
    """Luminosity [Lsun]."""
    return (R_rsun**2) * (Teff_RGB(R_rsun) / 5772.0)**4

def L_RGB_cgs(R_rsun):
    return 4.0 * np.pi * (R_rsun * Rsun)**2 * sigma_SB * Teff_RGB(R_rsun)**4

def t_KH_cgs(R_rsun):
    """Envelope Kelvin-Helmholtz thermal relaxation timescale E_bin(R) / L(R) [s]."""
    return E_bin_cgs(R_rsun) / L_RGB_cgs(R_rsun)

def Ks_RGB(R_rsun):
    """Apparent K_s magnitude at GC using Blum+2003 / Habibi+2019 Eq. (1) BC_K."""
    T = Teff_RGB(R_rsun)
    M_bol = 4.74 - 2.5 * np.log10(L_RGB(R_rsun))
    BC_K = 2.6 - (T - 3800.0) / 1500.0
    return M_bol - BC_K + DM + A_K

def dt_RGB_yr(R1, R2):
    return (R1**(-xi_RGB) - R2**(-xi_RGB)) / A_RGB

def R_past_RGB(R_now, dt_yr):
    return (R_now**(-xi_RGB) + A_RGB * dt_yr)**(-1.0 / xi_RGB)

# Precompute inverted hypergeometric column-density function h(x) (RQ26 Eq. B3)
_x_grid = np.geomspace(1e-5, 0.99999, 4000)
_h_grid = np.sqrt(1.0 - _x_grid**2) * _x_grid**(-1.5) * special.hyp2f1(0.5, 0.75, 1.5, 1.0 - 1.0 / _x_grid**2)
_h_rev, _x_rev = _h_grid[::-1], _x_grid[::-1]

def invert_h(h_val):
    return np.interp(h_val, _h_rev, _x_rev, left=1.0, right=0.0)

def b_crit_ms(v_rel, R_rsun, f_strip=1.0, df_factor=1.0, m_imp=1.0*Msun, R_imp=None):
    if R_imp is None:
        R_imp = ((m_imp / Msun)**0.8) * Rsun
    R_cm = R_rsun * Rsun
    cs2 = G * Msun / R_cm
    R_B = G * m_imp / (v_rel**2 + cs2)
    area_eff = np.maximum(np.pi * R_imp**2, df_factor * np.pi * R_B**2)
    area_eff = np.minimum(area_eff, np.pi * (0.5 * R_cm)**2)
    Sigma_req = f_strip * E_bin_cgs(R_rsun) / (v_rel**2 * area_eff)
    h_req = Sigma_req / (1.0e11 * R_rsun**(-2))
    b_ram = R_cm * np.minimum(invert_h(h_req), 0.75)
    b_kick = np.minimum(0.5 * R_cm, 2.0 * G * m_imp / (v_rel * np.sqrt(f_strip) * v_esc_core_cgs(R_rsun)))
    return np.maximum(b_ram, b_kick)

def b_crit_bh(v_rel, R_rsun, f_strip=1.0, df_factor=1.0, m_imp=10.0*Msun, include_acc=False, eta_acc=0.1):
    R_cm = R_rsun * Rsun
    cs2 = G * Msun / R_cm
    R_B = G * m_imp / (v_rel**2 + cs2)
    area_eff = df_factor * np.pi * R_B**2
    if include_acc:
        area_eff = area_eff * np.maximum(1.0, eta_acc * c_light / v_rel)
    area_eff = np.minimum(area_eff, np.pi * (0.5 * R_cm)**2)
    Sigma_req = f_strip * E_bin_cgs(R_rsun) / (v_rel**2 * area_eff)
    h_req = Sigma_req / (1.0e11 * R_rsun**(-2))
    b_ram = R_cm * np.minimum(invert_h(h_req), 0.75)
    b_kick = np.minimum(0.5 * R_cm, 2.0 * G * m_imp / (v_rel * np.sqrt(f_strip) * v_esc_core_cgs(R_rsun)))
    return np.maximum(b_ram, b_kick)

def sigma_eff(b, v_rel, m_imp):
    return np.where(b > 0, np.pi * b**2 * (1.0 + 2.0 * G * (m_imp + Msun) / (np.maximum(b, 1.0) * v_rel**2)), 0.0)

def nuker_shape(r_pc, gamma=1.42, r_b=4.9, beta=3.5, alpha=10.0):
    return (r_pc / r_b)**(-gamma) * (1.0 + (r_pc / r_b)**alpha)**((gamma - beta) / alpha)

def project_abel(R_proj_pc_arr, n_func, r_max_pc=40.0, n_q=80):
    sn, sw = np.polynomial.legendre.leggauss(n_q)
    out = np.zeros_like(R_proj_pc_arr, dtype=float)
    for i, Rp in enumerate(R_proj_pc_arr):
        s_max = np.arccosh(r_max_pc / Rp)
        s = 0.5 * s_max * (sn + 1.0)
        w = 0.5 * s_max * sw
        r = Rp * np.cosh(s)
        out[i] = 2.0 * Rp * np.sum(w * n_func(r) * np.cosh(s))
    return out

# =============================================================================
# SECTION 1: H-Shell Nuclear Burning & RGB+RC+AGB KLF Calibration
# =============================================================================
print("=" * 88)
print("SECTION 1: H-SHELL NUCLEAR BURNING RGB TIMESCALE & RGB+RC+AGB KLF")
print("=" * 88)

E_H_Lsun_yr = 0.70 * 6.0e18 * Msun / (Lsun * yr)
eta_nuc = np.log(2800.0 / 115.0) / np.log(0.47 / 0.28)
beta_R = np.log(180.0 / 20.0) / np.log(0.47 / 0.28)
t_nuc_20 = (1.0 / beta_R) * 0.28 * E_H_Lsun_yr / 115.0
dt_nuc_20_180 = (E_H_Lsun_yr / 115.0) * (0.28 / (eta_nuc - 1.0)) * (1.0 - (0.47 / 0.28)**(-(eta_nuc - 1.0)))
dt_rq_20_180 = dt_RGB_yr(20.0, 180.0)
t_kg_fig2_20 = 3.36e8 * (20.0**(-1.22))
dt_kg_fig2_20_180 = (3.36e8 / 1.22) * (20.0**(-1.22) - 180.0**(-1.22))

print(f"Nuclear H-burning E_H/(Lsun*yr) = {E_H_Lsun_yr:.3e} yr; eta = {eta_nuc:.3f}, dlnR/dlnMc = {beta_R:.3f}")
print(f"At R=20 Rsun: T_RG(nuclear) = {t_nuc_20/1e6:.2f} Myr | T_RG(RQ26 Eq 1) = {T_RG_cgs(20.0)/Myr:.2f} Myr | KG26 Fig 2 fit = {t_kg_fig2_20/1e6:.2f} Myr (ratio = {t_nuc_20/t_kg_fig2_20:.2f}x)")
print(f"Delta t (20->180 Rsun): nuclear = {dt_nuc_20_180/1e6:.2f} Myr | RQ26 = {dt_rq_20_180/1e6:.2f} Myr | KG26 Fig 2 fit = {dt_kg_fig2_20_180/1e6:.2f} Myr (vs KG26 Fig 4 MESA ~ 27 Myr)")
assert abs(T_RG_cgs(20.0) / Myr - t_nuc_20 / 1e6) / (t_nuc_20 / 1e6) < 0.05
assert abs(dt_rq_20_180 / 1e6 - 27.12) < 0.05
assert abs(dt_nuc_20_180 / dt_kg_fig2_20_180 - 4.57) < 0.05

# RGB + Red Clump + AGB KLF dwell times
R_fine = np.geomspace(2.0, R_tip, 2500)
Ks_fine = Ks_RGB(R_fine)
dt_RGB = T0_yr * (R_fine / 2.0)**(-xi_RGB) * np.gradient(np.log(R_fine))

K_RC_mean, K_RC_sig = 15.55, 0.30
R_agb = np.geomspace(15.0, 220.0, 1200)
Ks_agb = Ks_RGB(R_agb)
dt_AGB = 0.22 * T0_yr * (R_agb / 2.0)**(-xi_RGB) * np.gradient(np.log(R_agb))

def bin_times(k1, k2):
    m_rgb = (Ks_fine >= k1) & (Ks_fine < k2)
    m_agb = (Ks_agb >= k1) & (Ks_agb < k2)
    f_rc = 0.5 * (special.erf((k2 - K_RC_mean) / (np.sqrt(2.0) * K_RC_sig))
                  - special.erf((k1 - K_RC_mean) / (np.sqrt(2.0) * K_RC_sig)))
    trgb = float(np.sum(dt_RGB[m_rgb]))
    trc = float(t_RC_tot * f_rc)
    tagb = float(np.sum(dt_AGB[m_agb]))
    return trgb, trc, tagb, trgb + trc + tagb

klf_bins = [
    (10.0, 15.0, "K<15"),
    (14.0, 15.0, "14-15"),
    (15.0, 16.0, "15-16 (RC)"),
    (16.0, 17.0, "16-17"),
    (17.0, 18.0, "17-18"),
    (12.5, 16.0, "12.5-16"),
]
print("\nOld-population KLF dwell times [Myr] and RGB radius ranges:")
klf_res = {}
for k1, k2, lbl in klf_bins:
    tr, tc, ta, tt = bin_times(k1, k2)
    klf_res[lbl] = (tr, tc, ta, tt)
    m_rgb = (Ks_fine >= k1) & (Ks_fine < k2)
    r_lo, r_hi = float(R_fine[m_rgb].min()), float(R_fine[m_rgb].max())
    r_med = float(np.interp(0.5 * tr, integrate.cumulative_trapezoid(dt_RGB[m_rgb], initial=0.0), R_fine[m_rgb]))
    print(f"  {lbl:12s}: RGB={tr/1e6:6.1f} (R=[{r_lo:4.1f},{r_hi:5.1f}] med {r_med:4.1f}), RC={tc/1e6:5.1f} ({100*tc/tt:4.1f}%), AGB={ta/1e6:4.1f} ({100*ta/tt:4.1f}%) | Tot={tt/1e6:6.1f} Myr")

ratio_with_rc = klf_res["K<15"][3] / klf_res["12.5-16"][3]
ratio_no_rc = klf_res["K<15"][0] / klf_res["12.5-16"][0]
print(f"N(K<15)/N(12.5-16): with RC+AGB = {ratio_with_rc:.3f} vs pure-RGB (RQ26) = {ratio_no_rc:.3f} (overprediction factor = {ratio_no_rc/ratio_with_rc:.2f}x)")
assert ratio_no_rc / ratio_with_rc > 1.75

# =============================================================================
# SECTION 2: REVISED THEOREM 1 - THERMAL COOLING vs FULL-HISTORY CUMULATIVE
#            MASS LOSS, CORE RECOIL, EXTERNAL TIDES & ECCENTRIC ORBITS
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 2: REVISED THEOREM 1 - ENVELOPE IDENTITIES, KH COOLING, FULL-HISTORY")
print("           CUMULATIVE MASS-LOSS + CORE RECOIL + EXTERNAL TIDES + ECCENTRIC ORBITS")
print("=" * 88)

# 2A. Exact profile-independent envelope integral identities AND profile-independent capped shock check
print("2A. Exact envelope integral identities & profile-independent capped shock bound check:")
r_c_env = 1.0e-3
v_chk = math.sqrt(G * M_bh / (0.15 * pc))
for label, s, p in [
    ("Power-law s=1.5 (RQ26)", 1.5, 0.0),
    ("Tapered convective s=1.5, p=1.5", 1.5, 1.5),
    ("Steep envelope s=1.8, p=1.5", 1.8, 1.5),
    ("Uniform sphere s=0, p=0", 0.0, 0.0),
]:
    u = np.geomspace(r_c_env, 1.0, 6000)
    rho_u = (u**(-s)) * ((1.0 - u)**p)
    dm_du = 4.0 * np.pi * u**2 * rho_u
    scale = 0.75 / np.trapezoid(dm_du, u)
    rho_u *= scale
    dm_du *= scale
    kappa_exact = 0.5 * np.pi * np.trapezoid((1.0 / u) * dm_du, u) / 0.75

    b_in = np.linspace(0.0, r_c_env, 40, endpoint=False)
    b_mid = np.geomspace(r_c_env, 0.9, 200, endpoint=False)
    b_edge = 1.0 - np.geomspace(1e-7, 0.1, 80)[::-1]
    b_g = np.concatenate([b_in, b_mid, b_edge, [1.0]])
    Sig_b = np.zeros_like(b_g)
    zn, zw = np.polynomial.legendre.leggauss(48)
    for ib, bv in enumerate(b_g[:-1]):
        z_min = math.sqrt(max(0.0, r_c_env**2 - bv**2))
        z_max = math.sqrt(max(0.0, 1.0 - bv**2))
        if bv == 0.0:
            z_edges = np.geomspace(r_c_env, 1.0, 16)
        else:
            z_lo = max(z_min, 1e-6 * bv)
            if z_lo < z_max:
                z_edges = np.concatenate(([z_min], np.geomspace(z_lo, z_max, 14))) if z_min < z_lo else np.geomspace(z_min, z_max, 14)
            else:
                z_edges = np.array([z_min, z_max])
        val = 0.0
        for ie in range(len(z_edges) - 1):
            za, zb = z_edges[ie], z_edges[ie + 1]
            if zb <= za:
                continue
            zq = 0.5 * (zb - za) * zn + 0.5 * (zb + za)
            wq = 0.5 * (zb - za) * zw
            rq = np.sqrt(bv**2 + zq**2)
            val += float(np.sum(wq * scale * (rq**(-s)) * (np.maximum(0.0, 1.0 - rq)**p)))
        Sig_b[ib] = 2.0 * val
    I_mass = np.trapezoid(2.0 * np.pi * b_g * Sig_b, b_g)
    I_foc = np.trapezoid(2.0 * np.pi * Sig_b, b_g)
    rel_m = abs(I_mass / 0.75 - 1.0)
    rel_k = abs((I_foc / 0.75) / kappa_exact - 1.0)
    # Check exact profile-independent capped shock bound (with exact dsigma = (2*pi*b + 2*pi*G(m+M)/v^2) db) at R=20 Rsun
    max_ratio = 0.0
    for m_i, R_i in [(0.5 * Msun, (0.5**0.8) * Rsun), (10.0 * Msun, 0.0)]:
        R_cm = 20.0 * Rsun
        cs2 = G * Msun / R_cm
        v_imp2 = v_chk**2 + 2.0 * G * (m_i + Msun) / R_cm
        R_B = G * m_i / (v_imp2 + cs2)
        A_eff = min(max(np.pi * R_i**2, 8.0 * np.pi * R_B**2), np.pi * (0.5 * R_cm)**2)
        e_min = G * Msun / R_cm
        dsigma_dx = (2.0 * np.pi * b_g + 2.0 * np.pi * G * (m_i + Msun) / (R_cm * v_chk**2)) * (R_cm**2)
        y_b = np.minimum(1.0, (Sig_b / (0.75 * R_cm**2)) * v_imp2 * A_eff / (0.4 * e_min))
        sig_ex = float(np.trapezoid(dsigma_dx * y_b, b_g))
        sig_geo = np.pi * R_cm**2 * (1.0 + 2.0 * G * (m_i + Msun) / (R_cm * v_chk**2))
        sig_mc = (v_imp2 * A_eff / (0.4 * e_min)) * (1.0 + kappa_exact * G * (m_i + Msun) / (R_cm * v_chk**2))
        max_ratio = max(max_ratio, sig_ex / min(sig_geo, sig_mc))
    print(f"  {label:32s}: I_mass/M_env={I_mass/0.75:.6f} | kappa_ex={kappa_exact:5.2f} (err={rel_k:.1e}) | max(exact/bound)={max_ratio:.3f}")
    assert rel_m < 1e-3 and rel_k < 2e-3 and max_ratio <= 1.005

assert abs(0.5 * np.pi * (3.0 - 1.5) / (2.0 - 1.5) - 1.5 * np.pi) < 1e-12
assert abs(0.5 * np.pi * (3.0 - 0.0) / (2.0 - 0.0) - 0.75 * np.pi) < 1e-12

# 2B. GRAVITY (2024) S2-orbit mass bounds
r_p_s2, r_a_s2 = 0.0006, 0.0094  # pc
def f_s2(gam):
    return (r_a_s2 / 0.1)**(3.0 - gam) - (r_p_s2 / 0.1)**(3.0 - gam)

M_ms_1pc = 1.0e6
gamma_fid = 1.42
M_ms_01 = M_ms_1pc * (0.1)**(3.0 - gamma_fid)
M_ms_s2 = M_ms_01 * f_s2(gamma_fid)
N_bh_1sig = (1200.0 - M_ms_s2) / (10.0 * f_s2(1.75))
N_bh_3sig = (4200.0 - M_ms_s2) / (10.0 * f_s2(1.75))
M_dale4x_s2 = 2.0e5 * f_s2(1.80)
print(f"\n2B. GRAVITY (2024) S2-orbit mass bounds [0.6-9.4 mpc]:")
print(f"  MS cusp (M<1pc=1e6, gam=1.42): M_ms(<0.1pc)={M_ms_01:.0f} Msun, M_ms(S2)={M_ms_s2:.1f} Msun")
print(f"  Max 10 Msun BHs (<0.1pc, gam=1.75): 1-sigma (1200 Msun) = {N_bh_1sig:.0f} BHs | 3-sigma (4200 Msun) = {N_bh_3sig:.0f} BHs")
print(f"  Fiducial 3000 BHs -> M_tot(S2) = {M_ms_s2 + 3000*10*f_s2(1.75):.0f} Msun (< 2-sigma)")
print(f"  Dale+2009 4x BH cusp (20,000 BHs, gam=1.8): M_BH(S2) = {M_dale4x_s2:.0f} Msun (> 2.6x above 3-sigma limit!)")
assert M_dale4x_s2 > 2.5 * 4200.0

def n_ms_cgs(r_cm, gamma_s=1.42, m_ms_bar=0.5):
    return (M_ms_1pc / m_ms_bar) * (3.0 - gamma_s) / (4.0 * np.pi * pc**3) * (r_cm / pc)**(-gamma_s)

def n_bh_cgs(r_cm, N_bh_01=3000.0, gamma_b=1.75):
    return N_bh_01 * (3.0 - gamma_b) / (4.0 * np.pi * (0.1 * pc)**3) * (r_cm / (0.1 * pc))**(-gamma_b)

# 2C. Explicit diagnostic of zero-cooling cumulative integral from 2 Rsun (Request 1 diagnostic!)
print("\n2C. Zero-cooling cumulative energy integral from R_0=2 Rsun at r=0.15 pc (3000 BHs, circular):")
R_diag = np.geomspace(2.0, R_tip, 100)
for foc_mult, infall, tag in [
    (2.0, False, "Prev 2G foc, asympt v_rel^2"),
    (1.0, False, "Exact 1G foc, asympt v_rel^2"),
    (1.0, True,  "Exact 1G foc, infall v_imp^2"),
]:
    r_cm = 0.15 * pc
    Psi = G * M_bh / r_cm
    v_esc, v_c = math.sqrt(2.0 * Psi), math.sqrt(Psi)
    dEdt = np.zeros_like(R_diag)
    for iR, R_rsun in enumerate(R_diag):
        R_cm = R_rsun * Rsun
        cs2 = G * Msun / R_cm
        tot = 0.0
        for n_val, gam, m_i, R_i in [
            (n_ms_cgs(r_cm, 1.42, 0.5), 1.42, 0.5 * Msun, (0.5**0.8) * Rsun),
            (n_bh_cgs(r_cm, 3000.0, 1.75), 1.75, 10.0 * Msun, 0.0),
        ]:
            pn, pw = np.polynomial.legendre.leggauss(32)
            phi = 0.25 * np.pi * (pn + 1.0)
            u = np.sin(phi)
            w_u = 0.25 * np.pi * pw * (2.0 / special.beta(1.5, gam - 0.5)) * (np.sin(phi)**2) * (np.cos(phi)**(2.0 * gam - 2.0))
            mn, mw = np.polynomial.legendre.leggauss(24)
            w_m = 0.5 * mw
            v_f = u[:, None] * v_esc
            v_rel = np.sqrt(np.maximum(v_f**2 + v_c**2 - 2.0 * v_f * v_c * mn[None, :], 1e-10))
            v_imp2 = v_rel**2 + (2.0 * G * (m_i + Msun) / R_cm if infall else 0.0)
            R_B = G * m_i / (v_imp2 + cs2)
            A_eff = np.minimum(np.maximum(np.pi * R_i**2, 8.0 * np.pi * R_B**2), np.pi * (0.5 * R_cm)**2)
            foc = 1.0 + 1.5 * np.pi * (foc_mult * G * (m_i + Msun) / (R_cm * v_rel**2))
            tot += M_env_cgs(R_rsun) * n_val * float(np.sum(w_u[:, None] * w_m[None, :] * (v_rel * v_imp2 * A_eff * foc)))
        dEdt[iR] = tot
    e_1 = dEdt * T_RG_cgs(R_diag) / E_bin_cgs(R_diag)
    e_fin = integrate.cumulative_trapezoid(dEdt * T_RG_cgs(R_diag), np.log(R_diag), initial=0.0) / E_bin_cgs(R_diag)
    e_loc = integrate.cumulative_trapezoid(e_1, np.log(R_diag), initial=0.0)
    v1 = [float(np.interp(R, R_diag, e_1)) for R in [20, 50, 100]]
    vf = [float(np.interp(R, R_diag, e_fin)) for R in [20, 50, 100]]
    vl = [float(np.interp(R, R_diag, e_loc)) for R in [20, 50, 100]]
    print(f"  {tag:30s}: 1-efold=({v1[0]:.3f},{v1[1]:.3f},{v1[2]:.3f}) | int(dE)/E_bin(R)=({vf[0]:.3f},{vf[1]:.3f},{vf[2]:.3f}) | int(dE/E_loc)=({vl[0]:.3f},{vl[1]:.3f},{vl[2]:.3f})")
    if foc_mult == 2.0 and not infall:
        assert abs(vf[0] - 0.334) < 0.01 and abs(vf[1] - 0.767) < 0.01 and abs(vf[2] - 1.372) < 0.02

# 2D. Kelvin-Helmholtz thermal cooling justification (t_KH << T_RG and t_KH << t_col_pen even at 7108 BHs, j=0.3!)
print("\n2D. Envelope Kelvin-Helmholtz cooling t_KH = E_bin/L vs T_RG and collision time (7108 BHs, DF=8, infall):")
for R_rsun in [2.0, 10.0, 20.0, 50.0, 100.0, 165.0]:
    tkh = t_KH_cgs(R_rsun) / yr
    trg = T_RG_cgs(R_rsun) / yr
    print(f"  R={R_rsun:5.1f} Rs (L={L_RGB(R_rsun):6.1f} Lsun): T_RG={trg:8.2e} yr | t_KH={tkh:8.2e} yr | t_KH/T_RG={tkh/trg:.2e}")
    assert tkh / trg < 3.5e-3

tn_c, tw_c = np.polynomial.legendre.leggauss(28)
t_nc = 0.5 * (tn_c + 1.0)
u_oc = np.pi * t_nc**2
w_oc = 0.5 * tw_c * (2.0 * np.pi * t_nc) / np.pi
cosu_c = np.cos(u_oc)
for a_pc in [0.04, 0.15, 0.25]:
    for j_val in [1.0, 0.3]:
        e = math.sqrt(1.0 - j_val**2)
        om = 1.0 - e * cosu_c
        r_o = a_pc * pc * om
        vr_o = np.sqrt(2.0 * G * M_bh / r_o)
        w_o = w_oc * om
        nms_o = n_ms_cgs(r_o, 1.42, 0.5)
        nbh_o = n_bh_cgs(r_o, N_bh_3sig, 1.75)
        res_s = []
        for R_rsun in [2.0, 20.0, 100.0]:
            R_cm = R_rsun * Rsun
            tkh = t_KH_cgs(R_rsun)
            sig_m = np.pi * R_cm**2 * (1.0 + 2.0 * G * 1.5 * Msun / (R_cm * vr_o**2))
            sig_b = np.pi * R_cm**2 * (1.0 + 2.0 * G * 11.0 * Msun / (R_cm * vr_o**2))
            rate_pen = float(np.sum(w_o * (nms_o * sig_m + nbh_o * sig_b) * vr_o))
            cs2 = G * Msun / R_cm
            dEdt = 0.0
            for n_o, m_i, R_i in [(nms_o, 0.5 * Msun, (0.5**0.8) * Rsun), (nbh_o, 10.0 * Msun, 0.0)]:
                vimp2 = vr_o**2 + 2.0 * G * (m_i + Msun) / R_cm
                RB = G * m_i / (vimp2 + cs2)
                Aeff = np.minimum(np.maximum(np.pi * R_i**2, 8.0 * np.pi * RB**2), np.pi * (0.5 * R_cm)**2)
                foc = 1.0 + 1.5 * np.pi * G * (m_i + Msun) / (R_cm * vr_o**2)
                dEdt += float(np.sum(w_o * n_o * M_env_cgs(R_rsun) * vr_o * vimp2 * Aeff * foc))
            eth = dEdt * tkh / E_bin_cgs(R_rsun)
            res_s.append(f"R={R_rsun:3.0f}: t_KH/t_col={tkh*rate_pen:.1e}, E_th={eth:.1e}")
            if a_pc >= 0.15:
                assert tkh * rate_pen < 3e-4 and eth < 2e-3
        print(f"  a={a_pc:4.2f}pc j={j_val:3.1f}: " + " | ".join(res_s))

# 2E. Full-history (2 -> 165 Rsun + 100 Myr RC) Cumulative Mass-Loss + Core Recoil + External Tides + Eccentric Orbits
print("\n2E. Revised Theorem 1: Full-History Cumulative Mass-Loss + Core Recoil + Ext Tides + Eccentric Orbits:")
R_t1 = np.geomspace(2.0, R_tip, 28)
dlnR_t1 = np.diff(np.log(R_t1))
_log_v1d = np.linspace(0.5, 4.6, 130)
_v1d = (10.0**_log_v1d) * km_s

_bn_t1, _bw_t1 = np.polynomial.legendre.leggauss(48)
_ub_t1 = 0.5 * (_bn_t1 + 1.0)
_xb_t1 = _ub_t1**2
_wxb_t1 = 0.5 * _bw_t1 * (2.0 * _ub_t1)
_hb_t1 = np.sqrt(1.0 - _xb_t1**2) * (_xb_t1**(-1.5)) * special.hyp2f1(0.5, 0.75, 1.5, 1.0 - 1.0 / (_xb_t1**2))
_Sig_dim_t1 = (3.0 / (4.0 * np.pi)) * _hb_t1

_yn_t1, _yw_t1 = np.polynomial.legendre.leggauss(16)
_y_ext_t1 = 0.5 * (1.0 - 0.1) * _yn_t1 + 0.5 * (1.0 + 0.1)
_wy_ext_t1 = 0.5 * (1.0 - 0.1) * _yw_t1

def _build_t1_1d(m_imp, R_imp, mode='thinning', f_strip=0.4, df_fac=8.0,
                 include_acc=False, e_scale_fac=1.0, bhl_kick=False, roche_tide=False,
                 kappa_rho=1.5*np.pi, b_mult_bh=1.0):
    nR, nv = len(R_t1), len(_v1d)
    v = _v1d[:, None]
    if mode == 'thinning':
        sig_cat = np.zeros((nR, nv))
        sig_sub = np.zeros((nR, nv))
        for iR, R_rsun in enumerate(R_t1):
            R_cm = R_rsun * Rsun
            M_env = M_env_cgs(R_rsun)
            m_c = m_c_cgs(R_rsun)
            cs2 = G * Msun / R_cm
            E_scale = e_scale_fac * (G * Msun * M_env / R_cm)

            b = _xb_t1[None, :] * R_cm
            Sig_den = _Sig_dim_t1[None, :] * (M_env / R_cm**2)
            dsigma = (2.0 * np.pi * b + 2.0 * np.pi * G * (m_imp + Msun) / (v**2)) * R_cm

            v_imp2 = v**2 + 2.0 * G * (m_imp + Msun) / R_cm
            R_B = G * m_imp / (v_imp2 + cs2)
            A_eff = np.maximum(np.pi * R_imp**2, df_fac * np.pi * R_B**2)
            if include_acc and R_imp == 0.0:
                A_eff = A_eff * np.maximum(1.0, 0.1 * c_light / np.sqrt(v_imp2))
            A_eff = np.minimum(A_eff, np.pi * (0.5 * R_cm)**2)
            x_shk = np.minimum(1.0, (Sig_den * v_imp2 * A_eff) / E_scale)

            e_enc = 1.0 + b * (v**2) / (G * (m_imp + m_c))
            dv_c = (2.0 * m_imp / (m_imp + m_c)) * v / e_enc
            if bhl_kick:
                r_bhl = np.minimum(R_cm, G * m_c / (dv_c**2 + cs2))
                x_kck = np.where(_xb_t1[None, :] <= 0.5, 1.0 - (r_bhl / R_cm)**1.5, 0.0)
            else:
                x_kck = np.where(_xb_t1[None, :] <= 0.5, np.minimum(1.0, 0.5 * m_c * (dv_c**2) / E_scale), 0.0)

            x_pen = np.minimum(1.0, x_shk + x_kck)
            cat_pen = np.where(x_pen >= f_strip, 1.0, 0.0)
            sub_pen = np.where(x_pen < f_strip, x_pen, 0.0)

            rp = R_cm / _y_ext_t1[None, :]
            dsigma_ext = (2.0 * np.pi * rp + 2.0 * np.pi * G * (m_imp + Msun) / (v**2)) * (R_cm / _y_ext_t1[None, :]**2)
            v_p2 = v**2 + 2.0 * G * (m_imp + Msun) / rp
            dE_tide = (2.0 / 7.0) * ((G * m_imp)**2 / (rp**4 * v_p2)) * M_env * (R_cm**2)
            x_tid = np.minimum(1.0, dE_tide / E_scale)
            if roche_tide:
                r_t_i = R_cm * (m_imp / Msun)**(1.0 / 3.0)
                x_tid = np.where(rp <= r_t_i, 1.0, x_tid)
            cat_ext = np.where(x_tid >= f_strip, 1.0, 0.0)
            sub_ext = np.where(x_tid < f_strip, x_tid, 0.0)

            sig_cat[iR] = np.sum(_wxb_t1[None, :] * dsigma * cat_pen, axis=1) + np.sum(_wy_ext_t1[None, :] * dsigma_ext * cat_ext, axis=1)
            sig_sub[iR] = np.sum(_wxb_t1[None, :] * dsigma * sub_pen, axis=1) + np.sum(_wy_ext_t1[None, :] * dsigma_ext * sub_ext, axis=1)
        return [sig_cat, sig_sub]

    elif mode == 'prof_indep':
        sig_Y = np.zeros((nR, nv))
        bn_k, bw_k = np.polynomial.legendre.leggauss(32)
        u_bk = 0.5 * (bn_k + 1.0)
        xb_k = 0.5 * (u_bk**2)
        wxb_k = 0.5 * bw_k * u_bk
        v1 = _v1d
        for iR, R_rsun in enumerate(R_t1):
            R_cm = R_rsun * Rsun
            M_env = M_env_cgs(R_rsun)
            m_c = m_c_cgs(R_rsun)
            cs2 = G * Msun / R_cm
            e_min = e_scale_fac * G * Msun / R_cm
            E_scale = M_env * e_min

            sig_pen = np.pi * (R_cm + R_imp)**2 * (1.0 + 2.0 * G * (m_imp + Msun) / ((R_cm + R_imp) * v1**2))
            v_imp2 = v1**2 + 2.0 * G * (m_imp + Msun) / R_cm
            R_B = G * m_imp / (v_imp2 + cs2)
            A_eff = np.minimum(np.maximum(np.pi * R_imp**2, df_fac * np.pi * R_B**2), np.pi * (0.5 * R_cm)**2)
            sig_shk_mc = (v_imp2 * A_eff / (f_strip * e_min)) * (1.0 + kappa_rho * G * (m_imp + Msun) / (R_cm * v1**2))

            b_k = xb_k[None, :] * R_cm
            ds_k = (2.0 * np.pi * b_k + 2.0 * np.pi * G * (m_imp + Msun) / (v**2)) * R_cm
            e_enc = 1.0 + b_k * (v**2) / (G * (m_imp + m_c))
            dv_c = (2.0 * m_imp / (m_imp + m_c)) * v / e_enc
            y_k = np.minimum(1.0, 0.5 * m_c * (dv_c**2) / (f_strip * E_scale))
            sig_kck = np.sum(wxb_k[None, :] * ds_k * y_k, axis=1)

            rp = R_cm / _y_ext_t1[None, :]
            ds_ext = (2.0 * np.pi * rp + 2.0 * np.pi * G * (m_imp + Msun) / (v**2)) * (R_cm / _y_ext_t1[None, :]**2)
            v_p2 = v**2 + 2.0 * G * (m_imp + Msun) / rp
            dE_tide = (2.0 / 3.0) * ((G * m_imp)**2 / (rp**4 * v_p2)) * M_env * (R_cm**2)  # profile-indep <r^2> <= R^2
            y_tid = np.minimum(1.0, dE_tide / (f_strip * E_scale))
            sig_tid = np.sum(_wy_ext_t1[None, :] * ds_ext * y_tid, axis=1)

            sig_Y[iR] = np.minimum(sig_pen, sig_shk_mc + sig_kck) + sig_tid
        return [sig_Y]

    elif mode == 'geo_ceiling':
        sig_pen = np.zeros((nR, nv))
        v1 = _v1d
        for iR, R_rsun in enumerate(R_t1):
            R_cm = R_rsun * Rsun
            R_eff = (R_cm + R_imp) if R_imp > 0.0 else (b_mult_bh * R_cm)
            sig_pen[iR] = np.pi * R_eff**2 * (1.0 + 2.0 * G * (m_imp + Msun) / (R_eff * v1**2))
        return [sig_pen]

def compute_valid_slope_bounds(R_as_grid, r_g, S_min_arr, gamma_s=1.42, r_max=40.0, n_gl=24, n_mc=500):
    """
    Compute rigorous upper bounds on the OLS log-log slope alpha = sum_k w_k ln Sigma(R_k)
    over all measurable 3D survival profiles satisfying S_min(r) <= S(r) <= 1:
      1. sl_proj_smin : slope of Sigma[S_min] (NOT a valid upper bound; reported for audit)
      2. sl_step_217  : explicit counterexample S(r)=S_min(r) for r<=0.217 pc, S(r)=1 outside
      3. sl_ach       : achievable 3D bang-bang supremum over S_min(r) <= S(r) <= 1
      4. sl_cert      : CERTIFIED continuous Abel-coupled global 3D upper bound via exact
                        tangent (w_k > 0) + secant (w_k < 0) linear majorization of ln(Sigma_k)
      5. sl_pw        : CERTIFIED direct pointwise-Sigma upper bound using Sigma_min(R_k) at
                        inner fit radii (w_k < 0) and undepleted Sigma_0(R_k) at outer radii (w_k > 0)
    """
    R_pc = R_as_grid * arcsec_pc
    x = np.log(R_as_grid)
    dx = x - np.mean(x)
    w = dx / np.sum(dx**2)
    M_fit = len(R_pc)
    S_min_fn = lambda r: np.interp(np.log(r), np.log(r_g), S_min_arr, left=S_min_arr[0], right=1.0)

    Sig0 = project_abel(R_pc, lambda r: nuker_shape(r, gamma=gamma_s), r_max_pc=r_max)
    Sig_min = project_abel(R_pc, lambda r: nuker_shape(r, gamma=gamma_s) * S_min_fn(r), r_max_pc=r_max)

    sl_undep = float(np.sum(w * np.log(Sig0)))
    sl_proj_smin = float(np.sum(w * np.log(Sig_min)))
    sl_pw = float(np.sum(w * np.log(np.where(w < 0.0, Sig_min, Sig0))))

    # Knot-split continuous Abel quadrature resolving every integrable 1/sqrt(r^2-R_k^2) singularity
    # and every piecewise-linear knot of S_min(r) plus r_t = 0.217 pc
    rg_in = r_g[(r_g > R_pc[0]) & (r_g < r_max)]
    knots = np.unique(np.concatenate([R_pc, rg_in, np.geomspace(R_pc[-1], r_max, 20)[1:], [0.217, r_max]]))
    gn, gw = np.polynomial.legendre.leggauss(n_gl)
    r_nodes_list, dr_weights_list = [], []
    for i in range(len(knots) - 1):
        ra, rb = knots[i], knots[i + 1]
        if rb <= ra * (1.0 + 1e-12):
            continue
        sb = np.arccosh(rb / ra)
        s = 0.5 * sb * (gn + 1.0)
        ws = 0.5 * sb * gw
        r_nodes_list.append(ra * np.cosh(s))
        dr_weights_list.append(ws * ra * np.sinh(s))
    r_q = np.concatenate(r_nodes_list)
    dr_q = np.concatenate(dr_weights_list)
    n0_q = nuker_shape(r_q, gamma=gamma_s)
    Smin_q = S_min_fn(r_q)

    K_q = np.zeros((M_fit, len(r_q)))
    for k, Rp in enumerate(R_pc):
        mask = r_q > Rp
        K_q[k, mask] = dr_q[mask] * 2.0 * n0_q[mask] * r_q[mask] / np.sqrt(r_q[mask]**2 - Rp**2)

    Sig0_q = K_q @ np.ones_like(r_q)
    Sigmin_q = K_q @ Smin_q
    q_err = float(max(np.max(np.abs(Sig0_q - Sig0) / Sig0), np.max(np.abs(Sigmin_q - Sig_min) / Sig_min)))
    assert q_err < 2e-4, f"Knot-split Abel quadrature mismatch: {q_err}"

    # Reviewer's explicit counterexample: S_min inside 0.217 pc, undepleted outside
    S_217 = np.where(r_q <= 0.217, Smin_q, 1.0)
    sl_step_217 = float(np.sum(w * np.log(K_q @ S_217)))

    # Achievable 3D bang-bang supremum over S_min(r) <= S(r) <= 1
    S_cur = S_217.copy()
    for _ in range(30):
        Sig_c = K_q @ S_cur
        c_grad = (w / Sig_c) @ K_q
        S_nxt = np.where(c_grad > 0.0, 1.0, Smin_q)
        if np.allclose(S_nxt, S_cur):
            break
        S_cur = S_nxt
    Sig_bar = K_q @ S_cur
    sl_ach = float(np.sum(w * np.log(Sig_bar)))

    # Rigorous continuous global upper bound:
    #   w_k > 0: w_k ln(Sig_k) <= w_k [ln(Sig_bar_k) - 1 + Sig_k / Sig_bar_k]     (tangent of concave ln)
    #   w_k < 0: w_k ln(Sig_k) <= w_k [ln(Sig_min_k) + sec_k * (Sig_k - Sig_min_k)] (secant of concave ln)
    C0 = 0.0
    a_vec = np.zeros(M_fit)
    for k in range(M_fit):
        if w[k] > 0.0:
            C0 += w[k] * (math.log(Sig_bar[k]) - 1.0)
            a_vec[k] = w[k] / Sig_bar[k]
        elif w[k] < 0.0:
            lo_k, hi_k = Sigmin_q[k], Sig0_q[k]
            sec_k = math.log(hi_k / lo_k) / (hi_k - lo_k) if hi_k > lo_k else 1.0 / hi_k
            C0 += w[k] * (math.log(lo_k) - sec_k * lo_k)
            a_vec[k] = w[k] * sec_k
    c_dr = a_vec @ K_q
    S_cert = np.where(c_dr > 0.0, 1.0, Smin_q)
    sl_cert = float(C0 + np.dot(c_dr, S_cert))

    # Empirical Monte Carlo + structured adversarial check over step, spike, and non-monotone 3D profiles in [S_min, 1]
    if n_mc > 0:
        rng = np.random.default_rng(12345)
        max_mc = sl_ach
        # Structured adversarial profiles: up/down steps at every R_k, sharp outer-R_k spikes, alternating bands
        for k, Rp in enumerate(R_pc):
            for S_adv in (np.where(r_q <= Rp, Smin_q, 1.0), np.where(r_q <= Rp, 1.0, Smin_q)):
                max_mc = max(max_mc, float(np.sum(w * np.log(K_q @ S_adv))))
        for eps in (1e-3, 1e-2, 5e-2):
            spike_mask = np.zeros_like(r_q, dtype=bool)
            for k, Rp in enumerate(R_pc):
                if w[k] > 0.0:
                    spike_mask |= (r_q > Rp) & (r_q < Rp * (1.0 + eps))
            S_spk = np.where(spike_mask, 1.0, Smin_q)
            max_mc = max(max_mc, float(np.sum(w * np.log(K_q @ S_spk))))
        k_bins = np.searchsorted(R_pc, r_q)
        S_alt = np.where((k_bins >= M_fit // 2) & (k_bins % 2 == 0), 1.0, Smin_q)
        max_mc = max(max_mc, float(np.sum(w * np.log(K_q @ S_alt))))
        for _ in range(n_mc):
            rt = 10.0**rng.uniform(math.log10(R_pc[0]), math.log10(1.0))
            S_r = np.where(r_q <= rt, Smin_q, 1.0)
            max_mc = max(max_mc, float(np.sum(w * np.log(K_q @ S_r))))
            u = rng.random(len(r_q))
            S_u = Smin_q + u * (1.0 - Smin_q)
            max_mc = max(max_mc, float(np.sum(w * np.log(K_q @ S_u))))
        assert max_mc <= sl_cert + 1e-10, f"Adversarial/MC profile exceeded certified 3D bound: {max_mc} > {sl_cert}"

    assert sl_proj_smin < sl_step_217 <= sl_ach + 1e-9 <= sl_cert + 1e-9 <= sl_pw + 1e-9
    return dict(sl_undep=sl_undep, sl_proj_smin=sl_proj_smin, sl_step_217=sl_step_217,
                sl_ach=sl_ach, sl_cert=sl_cert, sl_pw=sl_pw, q_err=q_err)

def evaluate_theorem1_bound(N_bh_01=3000.0, mode='thinning', f_strip=0.4, df_fac=8.0,
                            include_acc=False, e_scale_fac=1.0, bhl_kick=False, roche_tide=False,
                            kappa_rho=1.5*np.pi, b_mult_bh=1.0, n_a=55, n_j=28, n_orb=28, run_fp=False,
                            compute_slopes=True):
    gamma_s, gamma_b, m_ms_bar = 1.42, 1.75, 0.5
    R_ms = (m_ms_bar**0.8) * Rsun
    sm_list = _build_t1_1d(m_ms_bar * Msun, R_ms, mode, f_strip, df_fac, False, e_scale_fac, bhl_kick, roche_tide, kappa_rho, 1.0)
    sb_list = _build_t1_1d(10.0 * Msun, 0.0, mode, f_strip, df_fac, include_acc, e_scale_fac, bhl_kick, roche_tide, kappa_rho, b_mult_bh)

    n_u, n_mu = 32, 24
    pn, pw = np.polynomial.legendre.leggauss(n_u)
    phi = 0.25 * np.pi * (pn + 1.0)
    u_f = np.sin(phi)
    mn, mw = np.polynomial.legendre.leggauss(n_mu)
    w_m = 0.5 * mw
    log_vesc = np.linspace(2.0, 4.3, 55)
    vesc_arr = (10.0**log_vesc) * km_s
    q_arr = np.linspace(0.0, 1.0, 19)
    vdim = np.sqrt(np.maximum(u_f[None, :, None]**2 + q_arr[:, None, None]**2 - 2.0 * u_f[None, :, None] * q_arr[:, None, None] * mn[None, None, :], 1e-12))

    def build_vel_tabs(gam, sig_list):
        w_uf = 0.25 * np.pi * pw * (2.0 / special.beta(1.5, gam - 0.5)) * (np.sin(phi)**2) * (np.cos(phi)**(2.0 * gam - 2.0))
        weights = w_uf[None, :, None] * w_m[None, None, :]
        tabs = [np.zeros((len(R_t1), len(vesc_arr), len(q_arr))) for _ in sig_list]
        for iv, ve in enumerate(vesc_arr):
            v_rel = ve * vdim
            lv = np.clip(np.log10(v_rel / km_s), _log_v1d[0], _log_v1d[-1])
            for iR in range(len(R_t1)):
                for k, sa in enumerate(sig_list):
                    tabs[k][iR, iv, :] = np.sum(weights * np.interp(lv, _log_v1d, sa[iR]) * v_rel, axis=(1, 2))
        return tabs

    tm = build_vel_tabs(gamma_s, sm_list)
    tb = build_vel_tabs(gamma_b, sb_list)
    nc = len(sm_list)

    def interp_sv(tab_R, ve_vals, q_vals):
        lv = np.clip(np.log10(ve_vals / km_s), log_vesc[0], log_vesc[-1] - 1e-9)
        qv = np.clip(q_vals, q_arr[0], q_arr[-1] - 1e-9)
        dv, dq = log_vesc[1] - log_vesc[0], q_arr[1] - q_arr[0]
        iv = np.floor((lv - log_vesc[0]) / dv).astype(int)
        iq = np.floor((qv - q_arr[0]) / dq).astype(int)
        fv, fq = (lv - log_vesc[iv]) / dv, (qv - q_arr[iq]) / dq
        return ((1 - fv) * (1 - fq) * tab_R[iv, iq] + fv * (1 - fq) * tab_R[iv + 1, iq]
                + (1 - fv) * fq * tab_R[iv, iq + 1] + fv * fq * tab_R[iv + 1, iq + 1])

    log_a_pc = np.linspace(-3.0, 0.8, n_a)
    a_arr = (10.0**log_a_pc) * pc
    j_arr = np.linspace(0.02, 1.0, n_j)
    e_arr = np.sqrt(np.maximum(0.0, 1.0 - j_arr**2))
    tn, tw = np.polynomial.legendre.leggauss(n_orb)
    t_n = 0.5 * (tn + 1.0)
    u_orb = np.pi * t_n**2
    w_u_orb = 0.5 * tw * (2.0 * np.pi * t_n) / np.pi
    cosu = np.cos(u_orb)

    one_m = 1.0 - e_arr[None, :, None] * cosu[None, None, :]
    r_orb = a_arr[:, None, None] * one_m
    vesc_orb = np.sqrt(2.0 * G * M_bh / r_orb)
    q_orb = np.broadcast_to(np.sqrt(np.clip(0.5 * (1.0 + e_arr[None, :, None] * cosu[None, None, :]), 0.0, 1.0)), r_orb.shape)
    w_orb = w_u_orb[None, None, :] * one_m
    nms_o = n_ms_cgs(r_orb, gamma_s, m_ms_bar)
    nbh_o = n_bh_cgs(r_orb, N_bh_01, gamma_b)

    p_arrs = [np.zeros((len(R_t1), n_a, n_j)) for _ in range(nc)]
    for iR, R_rsun in enumerate(R_t1):
        Tr = T_RG_cgs(R_rsun)
        for k in range(nc):
            p_arrs[k][iR] = Tr * np.sum(w_orb * (nms_o * interp_sv(tm[k][iR], vesc_orb, q_orb)
                                                 + nbh_o * interp_sv(tb[k][iR], vesc_orb, q_orb)), axis=2)

    int_arrs = [np.zeros_like(p_arrs[0]) for _ in range(nc)]
    for k in range(nc):
        for iR in range(1, len(R_t1)):
            int_arrs[k][iR] = int_arrs[k][iR - 1] + 0.5 * (p_arrs[k][iR - 1] + p_arrs[k][iR]) * dlnR_t1[iR - 1]

    i10 = np.argmin(np.abs(R_t1 - R_RC))
    rc_scale = t_RC_tot * yr / T_RG_cgs(R_RC)
    r_p_grid = a_arr[:, None] * (1.0 - e_arr[None, :])
    r_t_tip = R_tip * Rsun * (M_bh / Msun)**(1.0 / 3.0)

    if mode == 'thinning':
        tau_c_rc = int_arrs[0][-1] + p_arrs[0][i10] * rc_scale
        mu_s_rc = int_arrs[1][-1] + p_arrs[1][i10] * rc_scale
        P_rc = np.where(r_p_grid <= r_t_tip, 0.0, np.exp(-tau_c_rc) * np.maximum(0.0, 1.0 - mu_s_rc / f_strip))
        P_tip = np.where(r_p_grid <= r_t_tip, 0.0, np.exp(-int_arrs[0][-1]) * np.maximum(0.0, 1.0 - int_arrs[1][-1] / f_strip))
    elif mode == 'prof_indep':
        Y_rc = int_arrs[0][-1] + p_arrs[0][i10] * rc_scale
        P_rc = np.where(r_p_grid <= r_t_tip, 0.0, np.maximum(0.0, 1.0 - Y_rc))
        P_tip = np.where(r_p_grid <= r_t_tip, 0.0, np.maximum(0.0, 1.0 - int_arrs[0][-1]))
    elif mode == 'geo_ceiling':
        tau_rc_ex = p_arrs[0][i10] * rc_scale
        rc_fac = np.where(tau_rc_ex > 1e-5, (1.0 - np.exp(-tau_rc_ex)) / np.maximum(tau_rc_ex, 1e-12), 1.0 - 0.5 * tau_rc_ex)
        P_tip = np.where(r_p_grid <= r_t_tip, 0.0, np.exp(-int_arrs[0][-1]))
        P_rc = P_tip * rc_fac

    r_g = np.geomspace(0.004, 5.0, 50)
    n_u2, n_c = 36, 20
    pn2, pw2 = np.polynomial.legendre.leggauss(n_u2)
    phi2 = 0.25 * np.pi * (pn2 + 1.0)
    u2 = np.sin(phi2)
    w_u2 = 0.25 * np.pi * pw2 * (2.0 / special.beta(1.5, gamma_s - 0.5)) * (np.sin(phi2)**2) * (np.cos(phi2)**(2.0 * gamma_s - 2.0))
    cn, cw = np.polynomial.legendre.leggauss(n_c)
    c_eta = 0.5 * (cn + 1.0)
    w_c = 0.5 * cw
    j_loc = 2.0 * u2[:, None] * np.sqrt(np.maximum(0.0, 1.0 - u2[:, None]**2)) * np.sqrt(1.0 - c_eta[None, :]**2)
    w_loc = w_u2[:, None] * w_c[None, :]
    da, dj = log_a_pc[1] - log_a_pc[0], j_arr[1] - j_arr[0]

    S_rc = np.zeros(len(r_g))
    for ir, r_pc in enumerate(r_g):
        a_loc = r_pc / (2.0 * np.maximum(1.0 - u2[:, None]**2, 1e-6))
        la = np.log10(a_loc)
        la_c = np.clip(la, log_a_pc[0], log_a_pc[-1] - 1e-9)
        jl_c = np.clip(j_loc, j_arr[0], j_arr[-1] - 1e-9)
        ia = np.broadcast_to(np.floor((la_c - log_a_pc[0]) / da).astype(int), j_loc.shape)
        ij = np.floor((jl_c - j_arr[0]) / dj).astype(int)
        fa = np.broadcast_to((la_c - log_a_pc[ia[:, 0:1]]) / da, j_loc.shape)
        fj = (jl_c - j_arr[ij]) / dj
        Pv = ((1 - fa) * (1 - fj) * P_rc[ia, ij] + fa * (1 - fj) * P_rc[ia + 1, ij]
              + (1 - fa) * fj * P_rc[ia, ij + 1] + fa * fj * P_rc[ia + 1, ij + 1])
        r_p_loc = a_loc * pc * (1.0 - np.sqrt(np.maximum(0.0, 1.0 - j_loc**2)))
        Pv = np.where(la > log_a_pc[-1], np.where(r_p_loc > r_t_tip, 1.0, 0.0), Pv)
        Pv = np.where(la < log_a_pc[0], 0.0, Pv)
        S_rc[ir] = float(np.sum(w_loc * Pv))

    R_05_74 = np.geomspace(0.5, 7.4, 16)
    R_20_74 = np.geomspace(2.0, 7.4, 12)
    b05 = compute_valid_slope_bounds(R_05_74, r_g, S_rc, gamma_s=gamma_s) if compute_slopes else None
    b20 = compute_valid_slope_bounds(R_20_74, r_g, S_rc, gamma_s=gamma_s) if compute_slopes else None

    ij05 = np.argmin(np.abs(j_arr - 0.5))
    ij03 = np.argmin(np.abs(j_arr - 0.3))
    r_eval = [0.15, 0.20, 0.25, 0.30]
    s3d = [float(np.interp(np.log(rp), np.log(r_g), S_rc)) for rp in r_eval]
    p_c15 = float(np.interp(np.log10(0.15), log_a_pc, P_tip[:, -1]))
    p_515 = float(np.interp(np.log10(0.15), log_a_pc, P_tip[:, ij05]))
    p_315 = float(np.interp(np.log10(0.15), log_a_pc, P_tip[:, ij03]))

    fp_res = {}
    if run_fp and mode == 'prof_indep':
        for a_pc in [0.15, 0.20, 0.25, 0.30]:
            a_cm = a_pc * pc
            n_jf = 120
            je = np.linspace(0.0, 1.0, n_jf + 1)
            jc = 0.5 * (je[:-1] + je[1:])
            djf = je[1] - je[0]
            C_g = np.zeros((len(R_t1), n_jf))
            for iR in range(len(R_t1)):
                pa = np.array([np.interp(np.log10(a_pc), log_a_pc, p_arrs[0][iR, :, ij]) for ij in range(len(j_arr))])
                C_g[iR] = np.interp(jc, j_arr, pa) / T_RG_cgs(R_t1[iR])
            sig1 = math.sqrt(G * M_bh / (2.42 * a_cm))
            T_NRR = 0.34 * sig1**3 / (G**2 * math.log(M_bh / (10.0 * Msun)) * ((0.5 * Msun)**2 * n_ms_cgs(a_cm, 1.42, 0.5) + (10.0 * Msun)**2 * n_bh_cgs(a_cm, N_bh_01, 1.75)))
            vals = []
            for rr in [0.0, 1.0, 2.0]:
                P = 2.0 * jc.copy()
                for iR in range(1, len(R_t1)):
                    Rm = math.sqrt(R_t1[iR - 1] * R_t1[iR])
                    dt = 0.5 * (T_RG_cgs(R_t1[iR - 1]) + T_RG_cgs(R_t1[iR])) * dlnR_t1[iR - 1] / 10.0
                    Cm = 0.5 * (C_g[iR - 1] + C_g[iR])
                    jt = math.sqrt(min(1.0, 2.0 * Rm * Rsun * (M_bh / Msun)**(1.0 / 3.0) / a_cm))
                    if rr == 0.0:
                        P *= np.exp(-10.0 * dt * Cm)
                        P[jc <= jt] = 0.0
                    else:
                        Df = (1.0 - je[1:-1]**2) / (T_NRR / rr)
                        af = 0.5 * je[1:-1] * Df / (djf**2)
                        diag = np.ones(n_jf) + dt * Cm
                        up = np.zeros(n_jf - 1); lo = np.zeros(n_jf - 1)
                        diag[:-1] += dt * af / jc[:-1]; up[:] -= dt * af / jc[1:]
                        diag[1:]  += dt * af / jc[1:];  lo[:] -= dt * af / jc[:-1]
                        ab = np.zeros((3, n_jf))
                        ab[0, 1:], ab[1, :], ab[2, :-1] = up, diag, lo
                        for _ in range(10):
                            P = linalg.solve_banded((1, 1), ab, P)
                            P[jc <= jt] = 0.0
                vals.append(float(np.sum(P * djf)))
            fp_res[a_pc] = (vals[0], vals[1], vals[2], T_NRR / Gyr)

    return dict(s3d=s3d, p15=(p_c15, p_515, p_315), b05=b05, b20=b20, S_rc=S_rc, r_g=r_g, fp=fp_res)

t1_cases = [
    ("1. Thinning+Markov: 3000 BH, f=0.4, e_min=GM/R, recoil+tide", dict(N_bh_01=3000.0, mode='thinning', f_strip=0.4, e_scale_fac=1.0)),
    ("2. Thinning+Markov: 7108 BH (3s), f=0.4, e_min=GM/R, recoil+tide", dict(N_bh_01=N_bh_3sig, mode='thinning', f_strip=0.4, e_scale_fac=1.0)),
    ("3. Thinning+Markov: 7108 BH (3s), EXTREME (0.5GM/R+acc+BHL+Roche)", dict(N_bh_01=N_bh_3sig, mode='thinning', f_strip=0.4, e_scale_fac=0.5, include_acc=True, bhl_kick=True, roche_tide=True)),
    ("4. Thinning+Markov: 7108 BH (3s), f=1.0, e_min=GM/R", dict(N_bh_01=N_bh_3sig, mode='thinning', f_strip=1.0, e_scale_fac=1.0)),
    ("5. Profile-indep: 3000 BH, kappa=4.71, <r^2><=R^2", dict(N_bh_01=3000.0, mode='prof_indep', kappa_rho=1.5*np.pi)),
    ("6. Profile-indep: 7108 BH (3s), kappa=4.71 (+FP check)", dict(N_bh_01=N_bh_3sig, mode='prof_indep', kappa_rho=1.5*np.pi, run_fp=True)),
    ("7. Profile-indep: 7108 BH (3s), kappa=14.48 (steep s=1.8,p=1.5, +FP check)", dict(N_bh_01=N_bh_3sig, mode='prof_indep', kappa_rho=14.48, run_fp=True)),
    ("8. Energy-indep geometric ceiling: 7108 BH (b<=R_*)", dict(N_bh_01=N_bh_3sig, mode='geo_ceiling', b_mult_bh=1.0)),
    ("9. Energy-indep geo+BH-Roche ceiling: 7108 BH (BH b<=2.15 R_*)", dict(N_bh_01=N_bh_3sig, mode='geo_ceiling', b_mult_bh=2.1544)),
]

t1_out = {}
for idx_c, (lbl, kw) in enumerate(t1_cases, 1):
    r1 = evaluate_theorem1_bound(**kw)
    t1_out[lbl] = r1
    s = r1['s3d']
    p15 = r1['p15']
    b20, b05 = r1['b20'], r1['b05']
    if idx_c == 1:
        print(f"  Undepleted Nuker slopes: alpha_0(0.5-7.4\") = {b05['sl_undep']:+.3f} | alpha_0(2-7.4\") = {b20['sl_undep']:+.3f}")
    print(f"  {lbl}")
    print(f"    3D S_RC >= [0.15/0.20/0.25/0.30 pc]: {s[0]:.3f} / {s[1]:.3f} / {s[2]:.3f} / {s[3]:.3f} | a=0.15pc P(j=1/0.5/0.3)>={p15[0]:.3f}/{p15[1]:.3f}/{p15[2]:.3f}")
    print(f"    alpha(2-7.4\"): Proj(Smin)={b20['sl_proj_smin']:+.3f} [NOT bound] | Step(0.217pc)={b20['sl_step_217']:+.3f} | 3D-ach={b20['sl_ach']:+.3f} | VALID 3D-CERT<={b20['sl_cert']:+.3f} | VALID PW<={b20['sl_pw']:+.3f}")
    print(f"    alpha(0.5-7.4\"): Proj(Smin)={b05['sl_proj_smin']:+.3f} [NOT bound] | VALID 3D-CERT<={b05['sl_cert']:+.3f} | VALID PW<={b05['sl_pw']:+.3f}")
    if r1['fp']:
        for ap, (fz, f1, f2, tn) in r1['fp'].items():
            print(f"      FP check a={ap:.2f}pc (T_NRR={tn:.2f} Gyr): Frozen={fz:.3f} | FP(1x)={f1:.3f} | FP(2x)={f2:.3f}")
            if ap >= 0.20:
                assert f2 > 0.71
    # Assert 3D survival bounds AND rigorous valid upper bounds on alpha(2"-7.4")
    # Across all 9 cases: valid pointwise bound <= -0.178, valid Abel-coupled 3D bound <= -0.238 (still far from flat core alpha=0!)
    assert s[1] > 0.71 and s[2] > 0.78 and s[3] > 0.83
    assert b20['sl_pw'] < -0.175 and b20['sl_cert'] < -0.235
    assert b05['sl_pw'] < -0.095 and b05['sl_cert'] < -0.135

# Explicitly assert the reviewer's counterexamples to projecting S_min at every radius (Request 3)
assert abs(t1_out[t1_cases[1][0]]['b20']['sl_step_217'] - (-0.3473)) < 0.002
assert abs(t1_out[t1_cases[8][0]]['b20']['sl_step_217'] - (-0.2491)) < 0.002

# =============================================================================
# SECTION 3: FULL PHASE-SPACE VELOCITY & ECCENTRIC-ORBIT PHYSICAL COLLISIONS
#            AND K_s-BAND LUMINOSITY TREND DIAGNOSTIC (REQUEST 2)
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 3: FULL PHASE-SPACE PHYSICAL COLLISIONS & K_s LUMINOSITY TREND vs SCHODEL+2020")
print("=" * 88)

# 3A. Limiting-case verification against Kim & Goodman (2026) Appendix A exact gamma=3/2 formulas
def verify_KG26_analytic_gamma15():
    gamma_f = 1.5
    coeff_n = (2.0 * np.pi)**1.5 * special.gamma(gamma_f - 0.5) / special.gamma(gamma_f + 1.0)
    n_u, n_mu, n_orb = 36, 24, 32
    pn, pw = np.polynomial.legendre.leggauss(n_u)
    phi = 0.25 * np.pi * (pn + 1.0)
    u = np.sin(phi)
    w_u = 0.25 * np.pi * pw * (2.0 / special.beta(1.5, gamma_f - 0.5)) * (np.sin(phi)**2) * (np.cos(phi)**(2.0 * gamma_f - 2.0))
    mn, mw = np.polynomial.legendre.leggauss(n_mu)
    w_m = 0.5 * mw
    tn, tw = np.polynomial.legendre.leggauss(n_orb)
    t_n = 0.5 * (tn + 1.0)
    u_orb = np.pi * t_n**2
    w_orb_u = 0.5 * tw * (2.0 * np.pi * t_n) / np.pi
    cosu = np.cos(u_orb)

    max_err_A, max_err_B = 0.0, 0.0
    for j_val in [1.0, 0.7, 0.4, 0.2]:
        e = np.sqrt(1.0 - j_val**2)
        one_m = 1.0 - e * cosu
        Psi = 1.0 / one_m
        vesc = np.sqrt(2.0 * Psi)
        vp = np.sqrt((1.0 + e * cosu) / one_m)
        n_loc = coeff_n * (Psi**1.5)
        gA_sum, gB_sum = 0.0, 0.0
        for i in range(n_orb):
            vf = u[:, None] * vesc[i]
            vrel = np.sqrt(np.maximum(vf**2 + vp[i]**2 - 2.0 * vf * vp[i] * mn[None, :], 1e-14))
            ww = w_u[:, None] * w_m[None, :]
            wt = w_orb_u[i] * one_m[i] * n_loc[i]
            gA_sum += wt * float(np.sum(ww * vrel))
            gB_sum += wt * float(np.sum(ww / vrel))
        gA_ex = (np.pi / 15.0) * (96.0 / j_val - 17.0)
        gB_ex = 10.0 * np.pi / 3.0
        max_err_A = max(max_err_A, abs(gA_sum - gA_ex) / gA_ex)
        max_err_B = max(max_err_B, abs(gB_sum - gB_ex) / gB_ex)
    print(f"KG26 Appendix A exact gamma=3/2 benchmark (j in [0.2, 1.0]): max rel err <g_A> = {max_err_A:.2e}, <g_B> = {max_err_B:.2e}")
    assert max_err_A < 1e-5 and max_err_B < 2e-3

verify_KG26_analytic_gamma15()

def precompute_local_sv_table(R_arr, gamma_f, species='ms', f_strip=1.0, df_factor=1.0, include_acc=False, m_imp=None, n_u=32, n_mu=24):
    if m_imp is None:
        m_imp = 1.0 * Msun if species == 'ms' else 10.0 * Msun
    R_imp = ((m_imp / Msun)**0.8) * Rsun if species == 'ms' else 0.0
    pn, pw = np.polynomial.legendre.leggauss(n_u)
    phi = 0.25 * np.pi * (pn + 1.0)
    u = np.sin(phi)
    w_u = 0.25 * np.pi * pw * (2.0 / special.beta(1.5, gamma_f - 0.5)) * (np.sin(phi)**2) * (np.cos(phi)**(2.0 * gamma_f - 2.0))
    mn, mw = np.polynomial.legendre.leggauss(n_mu)
    w_m = 0.5 * mw
    log_vesc = np.linspace(2.0, 4.3, 60)
    vesc_arr = (10.0**log_vesc) * km_s
    q_arr = np.linspace(0.0, 1.0, 21)
    vdim = np.sqrt(np.maximum(u[None, :, None]**2 + q_arr[:, None, None]**2 - 2.0 * u[None, :, None] * q_arr[:, None, None] * mn[None, None, :], 1e-12))
    weights = w_u[None, :, None] * w_m[None, None, :]
    table = np.zeros((len(R_arr), len(vesc_arr), len(q_arr)))
    for iR, R_rsun in enumerate(R_arr):
        for iv, ve in enumerate(vesc_arr):
            v_rel = ve * vdim
            b = b_crit_ms(v_rel, R_rsun, f_strip, df_factor, m_imp, R_imp) if species == 'ms' else b_crit_bh(v_rel, R_rsun, f_strip, df_factor, m_imp, include_acc)
            table[iR, iv, :] = np.sum(weights * v_rel * sigma_eff(b, v_rel, m_imp), axis=(1, 2))
    return log_vesc, q_arr, table

def interp_sv(log_vesc_grid, q_grid, table_R, vesc_vals, q_vals):
    lv = np.clip(np.log10(vesc_vals / km_s), log_vesc_grid[0], log_vesc_grid[-1] - 1e-9)
    qv = np.clip(q_vals, q_grid[0], q_grid[-1] - 1e-9)
    dv, dq = log_vesc_grid[1] - log_vesc_grid[0], q_grid[1] - q_grid[0]
    iv = np.floor((lv - log_vesc_grid[0]) / dv).astype(int)
    iq = np.floor((qv - q_grid[0]) / dq).astype(int)
    fv, fq = (lv - log_vesc_grid[iv]) / dv, (qv - q_grid[iq]) / dq
    return ((1 - fv) * (1 - fq) * table_R[iv, iq] + fv * (1 - fq) * table_R[iv + 1, iq]
            + (1 - fv) * fq * table_R[iv, iq + 1] + fv * fq * table_R[iv + 1, iq + 1])

print("\nVelocity-averaging boost over RQ26 circular-v approx (MS impactors, gamma=1.5, R=20 Rsun):")
lv_rq, q_rq, tab_rq = precompute_local_sv_table(np.array([20.0]), 1.5, 'ms', f_strip=1.0, df_factor=1.0, m_imp=1.0*Msun)
lv_f4, q_f4, tab_f4 = precompute_local_sv_table(np.array([20.0]), 1.5, 'ms', f_strip=0.4, df_factor=1.0, m_imp=1.0*Msun)
boost_20mpc = None
for r_mpc in [5.0, 10.0, 20.0, 40.0, 80.0]:
    r_cm = r_mpc * 1e-3 * pc
    vc = np.sqrt(G * M_bh / r_cm)
    ve = np.sqrt(2.0) * vc
    rate_rq = vc * sigma_eff(b_crit_ms(vc, 20.0, 1.0, 1.0, Msun), vc, Msun)
    rate_ex = float(interp_sv(lv_rq, q_rq, tab_rq[0], np.array([ve]), np.array([1.0/np.sqrt(2.0)]))[0])
    rate_f4 = float(interp_sv(lv_f4, q_f4, tab_f4[0], np.array([ve]), np.array([1.0/np.sqrt(2.0)]))[0])
    if r_mpc == 20.0:
        boost_20mpc = rate_ex / rate_rq
    print(f"  r={r_mpc:4.0f} mpc ({r_mpc/40.0:4.2f}\", v_c={vc/km_s:6.1f} km/s): Exact/RQ = {rate_ex/rate_rq:6.2f}x | (Exact+f=0.4)/RQ = {rate_f4/rate_rq:6.2f}x")
assert boost_20mpc > 11.0

print("Eccentric-orbit boost <p_exact(a,j)> / p_RQ(a) for MS impactors (gamma=1.5, R=20 Rsun, f=1.0):")
tn_e, tw_e = np.polynomial.legendre.leggauss(32)
t_ne = 0.5 * (tn_e + 1.0)
u_oe = np.pi * t_ne**2
w_oe = 0.5 * tw_e * (2.0 * np.pi * t_ne) / np.pi
cosu_e = np.cos(u_oe)
for a_pc_e in [0.02, 0.04]:
    a_cm_e = a_pc_e * pc
    vc_a = np.sqrt(G * M_bh / a_cm_e)
    rate_rq_a = vc_a * sigma_eff(b_crit_ms(vc_a, 20.0, 1.0, 1.0, Msun), vc_a, Msun)
    vals_j = []
    for j_e in [1.0, 0.5, 0.3]:
        e_e = math.sqrt(1.0 - j_e**2)
        om = 1.0 - e_e * cosu_e
        r_o = a_cm_e * om
        ve_o = np.sqrt(2.0 * G * M_bh / r_o)
        q_o = np.sqrt(np.clip(0.5 * (1.0 + e_e * cosu_e), 0.0, 1.0))
        sv_o = interp_sv(lv_rq, q_rq, tab_rq[0], ve_o, q_o)
        avg_rate = float(np.sum(w_oe * om * (om**(-1.5)) * sv_o))
        vals_j.append(avg_rate / rate_rq_a)
    print(f"  a={a_pc_e:4.2f} pc ({a_pc_e/arcsec_pc:4.2f}\"): j=1.0: {vals_j[0]:5.1f}x | j=0.5: {vals_j[1]:5.1f}x | j=0.3: {vals_j[2]:5.1f}x")

def gc18_tab5_id1_1pc():
    r_b, gam, bet, rho_b, alp = 5.2, 1.45, 3.6, 23.0, 10.0
    n_fn = lambda r: rho_b * (2.0**((bet - gam) / alp)) * (r / r_b)**(-gam) * (1.0 + (r / r_b)**alp)**((gam - bet) / alp)
    return float(project_abel(np.array([25.0 * arcsec_pc]), n_fn)[0] * as2_pc2)

SIGMA_125_16_1PC = gc18_tab5_id1_1pc()
_gc18_inf, _ = integrate.quad(
    lambda s: 2.0 * (25.0 * arcsec_pc) * (23.0 * (2.0**((3.6 - 1.45) / 10.0))
              * ((25.0 * arcsec_pc * np.cosh(s)) / 5.2)**(-1.45)
              * (1.0 + ((25.0 * arcsec_pc * np.cosh(s)) / 5.2)**10.0)**((1.45 - 3.6) / 10.0)) * np.cosh(s),
    0.0, 20.0
)
_gc18_inf *= as2_pc2
print(f"\nGallego-Cano+2018 Table 5 ID 1 exact NSC surface density at 1 pc (25\"): Sigma(12.5-16) = {SIGMA_125_16_1PC:.4f} arcsec^-2 (r_max->inf: {_gc18_inf:.4f}, rel err = {abs(SIGMA_125_16_1PC/_gc18_inf - 1.0):.1e})")
assert abs(SIGMA_125_16_1PC - _gc18_inf) / _gc18_inf < 1e-3

R_nodes = np.geomspace(2.0, R_tip, 25)
dlnR = np.diff(np.log(R_nodes))

def solve_cluster_model(gamma_s=1.42, M_ms_1pc_loc=1.0e6, m_ms_bar=0.5, N_bh_01=3000.0, gamma_b=1.75,
                        f_strip=0.4, df_factor=6.0, include_acc=False, mode='physical',
                        n_a=55, n_j=28, n_orb=24, n_u_tab=32, n_mu_tab=24):
    r_grid_pc = np.geomspace(0.002, 5.0, 55)
    if mode == 'none':
        iso_v2 = G * M_bh / ((gamma_s + 1.0) * r_grid_pc * pc)
        S_RGB = np.ones((len(R_nodes), len(r_grid_pc)))
        vr2_RGB = np.broadcast_to(iso_v2[None, :], S_RGB.shape).copy()
        vt2_RGB = 2.0 * vr2_RGB
        return dict(r_g=r_grid_pc, S_RGB=S_RGB, S_RC=np.ones(len(r_grid_pc)), S_AGB=np.ones(len(r_grid_pc)),
                    vr2_RGB=vr2_RGB, vt2_RGB=vt2_RGB, vr2_RC=iso_v2.copy(), vt2_RC=2.0*iso_v2,
                    vr2_AGB=iso_v2.copy(), vt2_AGB=2.0*iso_v2, beta_RC=np.zeros(len(r_grid_pc)),
                    gamma_s=gamma_s, P_surv=None, P_RC=None, a_arr=None, j_arr=None, p_grid=None)

    if mode == 'RQ26_local':
        R_h_rq = 3.0 * pc
        n_ms_rq = lambda r: (M_bh / Msun) / (4.0 * np.pi * R_h_rq**3) * (r / R_h_rq)**(-1.5)
        n_bh_rq = lambda r: (M_bh / Msun) / (4.0 * np.pi * R_h_rq**3) * (10.0)**(-1.5) * (r / R_h_rq)**(-1.75)
        p_loc = np.zeros((len(R_nodes), len(r_grid_pc)))
        for ir, r_pc in enumerate(r_grid_pc):
            r_cm = r_pc * pc
            vc = np.sqrt(G * M_bh / r_cm)
            for iR, R_rsun in enumerate(R_nodes):
                bms = b_crit_ms(vc, R_rsun, 1.0, 1.0, Msun, Rsun)
                bbh = b_crit_bh(vc, R_rsun, 1.0, 1.0, 10.0 * Msun)
                rate = n_ms_rq(r_cm) * sigma_eff(bms, vc, Msun) * vc + n_bh_rq(r_cm) * sigma_eff(bbh, vc, 10.0 * Msun) * vc
                p_loc[iR, ir] = T_RG_cgs(R_rsun) * rate
        tau = np.zeros_like(p_loc)
        for iR in range(1, len(R_nodes)):
            tau[iR] = tau[iR - 1] + 0.5 * (p_loc[iR - 1] + p_loc[iR]) * dlnR[iR - 1]
        S_RGB = np.exp(-tau)
        i10 = np.argmin(np.abs(R_nodes - R_RC))
        tau_rc_ex = p_loc[i10] * (t_RC_tot * yr / T_RG_cgs(R_RC))
        rc_fac = np.where(tau_rc_ex > 1e-5, (1.0 - np.exp(-tau_rc_ex)) / np.maximum(tau_rc_ex, 1e-12), 1.0 - 0.5 * tau_rc_ex)
        S_RC = S_RGB[-1] * rc_fac
        S_AGB = S_RGB[-1] * np.exp(-tau_rc_ex)
        iso_v2 = G * M_bh / ((gamma_s + 1.0) * r_grid_pc * pc)
        return dict(r_g=r_grid_pc, S_RGB=S_RGB, S_RC=S_RC, S_AGB=S_AGB,
                    vr2_RGB=S_RGB * iso_v2[None, :], vt2_RGB=2.0 * S_RGB * iso_v2[None, :],
                    vr2_RC=S_RC * iso_v2, vt2_RC=2.0 * S_RC * iso_v2,
                    vr2_AGB=S_AGB * iso_v2, vt2_AGB=2.0 * S_AGB * iso_v2, beta_RC=np.zeros(len(r_grid_pc)),
                    gamma_s=gamma_s, P_surv=None, P_RC=None, a_arr=None, j_arr=None, p_grid=None)

    def n_ms(r_cm):
        return (M_ms_1pc_loc / m_ms_bar) * (3.0 - gamma_s) / (4.0 * np.pi * pc**3) * (r_cm / pc)**(-gamma_s)
    def n_bh(r_cm):
        return N_bh_01 * (3.0 - gamma_b) / (4.0 * np.pi * (0.1 * pc)**3) * (r_cm / (0.1 * pc))**(-gamma_b)

    log_a_pc = np.linspace(-3.0, 0.8, n_a)
    a_arr = (10.0**log_a_pc) * pc
    j_arr = np.linspace(0.02, 1.0, n_j)
    e_arr = np.sqrt(np.maximum(0.0, 1.0 - j_arr**2))
    tn, tw = np.polynomial.legendre.leggauss(n_orb)
    t_n = 0.5 * (tn + 1.0)
    u_orb = np.pi * t_n**2
    w_u_orb = 0.5 * tw * (2.0 * np.pi * t_n) / np.pi
    cosu = np.cos(u_orb)

    one_m = 1.0 - e_arr[None, :, None] * cosu[None, None, :]
    r_orb = a_arr[:, None, None] * one_m
    vesc_orb = np.sqrt(2.0 * G * M_bh / r_orb)
    q_orb = np.broadcast_to(np.sqrt(np.clip(0.5 * (1.0 + e_arr[None, :, None] * cosu[None, None, :]), 0.0, 1.0)), r_orb.shape)
    w_orb = w_u_orb[None, None, :] * one_m
    nms_o = n_ms(r_orb)
    nbh_o = n_bh(r_orb)

    p_grid = np.zeros((len(R_nodes), n_a, n_j))
    if mode == 'physical':
        lv_ms, q_ms, tab_ms = precompute_local_sv_table(R_nodes, gamma_s, 'ms', f_strip, df_factor, False, m_ms_bar * Msun, n_u_tab, n_mu_tab)
        lv_bh, q_bh, tab_bh = precompute_local_sv_table(R_nodes, gamma_b, 'bh', f_strip, df_factor, include_acc, 10.0 * Msun, n_u_tab, n_mu_tab)
        for iR, R_rsun in enumerate(R_nodes):
            sv_m = interp_sv(lv_ms, q_ms, tab_ms[iR], vesc_orb, q_orb)
            sv_b = interp_sv(lv_bh, q_bh, tab_bh[iR], vesc_orb, q_orb)
            p_grid[iR] = T_RG_cgs(R_rsun) * np.sum(w_orb * (nms_o * sv_m + nbh_o * sv_b), axis=2)
    elif mode == 'geometric':
        pn, pw = np.polynomial.legendre.leggauss(n_u_tab)
        phi = 0.25 * np.pi * (pn + 1.0)
        u_f = np.sin(phi)
        w_uf = 0.25 * np.pi * pw * (2.0 / special.beta(1.5, gamma_s - 0.5)) * (np.sin(phi)**2) * (np.cos(phi)**(2.0 * gamma_s - 2.0))
        mn, mw = np.polynomial.legendre.leggauss(n_mu_tab)
        w_m = 0.5 * mw
        q_g = np.linspace(0.0, 1.0, 21)
        vdim = np.sqrt(np.maximum(u_f[None, :, None]**2 + q_g[:, None, None]**2 - 2.0 * u_f[None, :, None] * q_g[:, None, None] * mn[None, None, :], 1e-12))
        ww = w_uf[None, :, None] * w_m[None, None, :]
        vrel_orb = vesc_orb * np.interp(q_orb, q_g, np.sum(ww * vdim, axis=(1, 2)))
        invv_orb = np.interp(q_orb, q_g, np.sum(ww / vdim, axis=(1, 2))) / vesc_orb
        for iR, R_rsun in enumerate(R_nodes):
            R_cm = R_rsun * Rsun
            sv_m = np.pi * R_cm**2 * vrel_orb + 2.0 * np.pi * G * (m_ms_bar * Msun + Msun) * R_cm * invv_orb
            p_grid[iR] = T_RG_cgs(R_rsun) * np.sum(w_orb * nms_o * sv_m, axis=2)

    tau_grid = np.zeros_like(p_grid)
    for iR in range(1, len(R_nodes)):
        tau_grid[iR] = tau_grid[iR - 1] + 0.5 * (p_grid[iR - 1] + p_grid[iR]) * dlnR[iR - 1]

    r_p_grid = a_arr[:, None] * (1.0 - e_arr[None, :])
    P_surv = np.exp(-tau_grid)
    for iR, R_rsun in enumerate(R_nodes):
        r_t = R_rsun * Rsun * (M_bh / Msun)**(1.0 / 3.0)
        P_surv[iR] = np.where(r_p_grid <= r_t, 0.0, P_surv[iR])

    i10 = np.argmin(np.abs(R_nodes - R_RC))
    tau_rc_ex = p_grid[i10] * (t_RC_tot * yr / T_RG_cgs(R_RC))
    rc_fac = np.where(tau_rc_ex > 1e-5, (1.0 - np.exp(-tau_rc_ex)) / np.maximum(tau_rc_ex, 1e-12), 1.0 - 0.5 * tau_rc_ex)
    P_RC = P_surv[-1] * rc_fac
    P_AGB = P_surv[-1] * np.exp(-tau_rc_ex)

    n_u2, n_c = 36, 20
    pn, pw = np.polynomial.legendre.leggauss(n_u2)
    phi = 0.25 * np.pi * (pn + 1.0)
    u = np.sin(phi)
    w_u2 = 0.25 * np.pi * pw * (2.0 / special.beta(1.5, gamma_s - 0.5)) * (np.sin(phi)**2) * (np.cos(phi)**(2.0 * gamma_s - 2.0))
    cn, cw = np.polynomial.legendre.leggauss(n_c)
    c_eta = 0.5 * (cn + 1.0)
    w_c = 0.5 * cw
    sin2_eta, cos2_eta = 1.0 - c_eta**2, c_eta**2
    j_loc = 2.0 * u[:, None] * np.sqrt(np.maximum(0.0, 1.0 - u[:, None]**2)) * np.sqrt(sin2_eta[None, :])
    w_loc = w_u2[:, None] * w_c[None, :]
    v2_r_dim = (u[:, None]**2) * cos2_eta[None, :]
    v2_t_dim = (u[:, None]**2) * sin2_eta[None, :]
    da, dj = log_a_pc[1] - log_a_pc[0], j_arr[1] - j_arr[0]

    def integrate_3D(P_tab, R_tidal):
        S_out = np.zeros(len(r_grid_pc))
        vr2_out = np.zeros(len(r_grid_pc))
        vt2_out = np.zeros(len(r_grid_pc))
        r_t = R_tidal * Rsun * (M_bh / Msun)**(1.0 / 3.0)
        for ir, r_pc in enumerate(r_grid_pc):
            a_loc = r_pc / (2.0 * np.maximum(1.0 - u[:, None]**2, 1e-6))
            la = np.log10(a_loc)
            la_c = np.clip(la, log_a_pc[0], log_a_pc[-1] - 1e-9)
            jl_c = np.clip(j_loc, j_arr[0], j_arr[-1] - 1e-9)
            ia = np.broadcast_to(np.floor((la_c - log_a_pc[0]) / da).astype(int), j_loc.shape)
            ij = np.floor((jl_c - j_arr[0]) / dj).astype(int)
            fa = np.broadcast_to((la_c - log_a_pc[ia[:, 0:1]]) / da, j_loc.shape)
            fj = (jl_c - j_arr[ij]) / dj
            Pv = ((1 - fa) * (1 - fj) * P_tab[ia, ij] + fa * (1 - fj) * P_tab[ia + 1, ij]
                  + (1 - fa) * fj * P_tab[ia, ij + 1] + fa * fj * P_tab[ia + 1, ij + 1])
            r_p_loc = a_loc * pc * (1.0 - np.sqrt(np.maximum(0.0, 1.0 - j_loc**2)))
            Pv = np.where(la > log_a_pc[-1], np.where(r_p_loc > r_t, 1.0, 0.0), Pv)
            Pv = np.where(la < log_a_pc[0], 0.0, Pv)
            S_out[ir] = float(np.sum(w_loc * Pv))
            vr2_out[ir] = float(np.sum(w_loc * Pv * v2_r_dim)) * (2.0 * G * M_bh / (r_pc * pc))
            vt2_out[ir] = float(np.sum(w_loc * Pv * v2_t_dim)) * (2.0 * G * M_bh / (r_pc * pc))
        return S_out, vr2_out, vt2_out

    S_RGB = np.zeros((len(R_nodes), len(r_grid_pc)))
    vr2_RGB = np.zeros_like(S_RGB)
    vt2_RGB = np.zeros_like(S_RGB)
    for iR in range(len(R_nodes)):
        S_RGB[iR], vr2_RGB[iR], vt2_RGB[iR] = integrate_3D(P_surv[iR], R_nodes[iR])
    S_RC, vr2_RC, vt2_RC = integrate_3D(P_RC, R_tip)
    S_AGB, vr2_AGB, vt2_AGB = integrate_3D(P_AGB, R_tip)
    beta_RC = 1.0 - vt2_RC / (2.0 * np.maximum(vr2_RC, 1e-30))
    return dict(r_g=r_grid_pc, S_RGB=S_RGB, S_RC=S_RC, S_AGB=S_AGB,
                vr2_RGB=vr2_RGB, vt2_RGB=vt2_RGB, vr2_RC=vr2_RC, vt2_RC=vt2_RC,
                vr2_AGB=vr2_AGB, vt2_AGB=vt2_AGB, beta_RC=beta_RC,
                gamma_s=gamma_s, P_surv=P_surv, P_RC=P_RC, a_arr=a_arr, j_arr=j_arr, p_grid=p_grid)

def summarize_projected_model(res, label, print_aniso=False):
    r_g = res['r_g']
    gam = res['gamma_s']
    R_proj_as = np.array([0.3, 0.5, 0.9, 1.5, 2.2, 3.0, 3.6, 4.3, 6.0, 10.0, 25.0])
    R_proj_pc = R_proj_as * arcsec_pc
    m_s20 = (R_proj_as >= 0.3) & (R_proj_as <= 4.3)

    def get_bin_3d(k1, k2):
        tr, tc, ta, tt = bin_times(k1, k2)
        m_rgb = (Ks_fine >= k1) & (Ks_fine < k2)
        S_b = np.zeros(len(r_g))
        vr2_b = np.zeros(len(r_g))
        vt2_b = np.zeros(len(r_g))
        for ir in range(len(r_g)):
            if np.any(m_rgb):
                s_i = np.interp(np.log(R_fine[m_rgb]), np.log(R_nodes), res['S_RGB'][:, ir])
                vr_i = np.interp(np.log(R_fine[m_rgb]), np.log(R_nodes), res['vr2_RGB'][:, ir])
                vt_i = np.interp(np.log(R_fine[m_rgb]), np.log(R_nodes), res['vt2_RGB'][:, ir])
                S_b[ir] = (np.sum(dt_RGB[m_rgb] * s_i) + tc * res['S_RC'][ir] + ta * res['S_AGB'][ir]) / tt
                vr2_b[ir] = (np.sum(dt_RGB[m_rgb] * vr_i) + tc * res['vr2_RC'][ir] + ta * res['vr2_AGB'][ir]) / tt
                vt2_b[ir] = (np.sum(dt_RGB[m_rgb] * vt_i) + tc * res['vt2_RC'][ir] + ta * res['vt2_AGB'][ir]) / tt
            else:
                S_b[ir] = (tc * res['S_RC'][ir] + ta * res['S_AGB'][ir]) / tt
                vr2_b[ir] = (tc * res['vr2_RC'][ir] + ta * res['vr2_AGB'][ir]) / tt
                vt2_b[ir] = (tc * res['vt2_RC'][ir] + ta * res['vt2_AGB'][ir]) / tt
        return S_b, vr2_b, vt2_b, tt

    S125, _, _, t125 = get_bin_3d(12.5, 16.0)
    n125 = lambda r_pc: nuker_shape(r_pc, gamma=gam) * np.interp(np.log(r_pc), np.log(r_g), S125, left=S125[0], right=1.0)
    norm = SIGMA_125_16_1PC / project_abel(np.array([25.0 * arcsec_pc]), n125)[0]

    s04 = float(np.interp(np.log(0.04), np.log(r_g), res['S_RC']))
    s08 = float(np.interp(np.log(0.08), np.log(r_g), res['S_RC']))
    s16 = float(np.interp(np.log(0.16), np.log(r_g), res['S_RC']))
    s20 = float(np.interp(np.log(0.20), np.log(r_g), res['S_RC']))
    s30 = float(np.interp(np.log(0.30), np.log(r_g), res['S_RC']))
    print(f"\n--- {label} ---")
    print(f"  3D S_RC: r=1\"(0.04pc)={s04:.3f}, 2\"(0.08pc)={s08:.3f}, 4\"(0.16pc)={s16:.3f}, 5\"(0.20pc)={s20:.3f}, 7.5\"(0.30pc)={s30:.3f}")

    out = {'s04': s04, 's16': s16, 's20': s20, 's30': s30, 'norm': norm, 't125': t125, 'bins': {}}
    for k1, k2, blbl in [(10.0, 15.0, "K<15"), (14.0, 15.0, "14-15"), (15.0, 16.0, "15-16(RC)"), (16.0, 17.0, "16-17"), (17.0, 18.0, "17-18"), (16.0, 18.0, "16-18"), (12.5, 16.0, "12.5-16")]:
        Sb, vr2b, vt2b, tb = get_bin_3d(k1, k2)
        nb = lambda r_pc: (tb / t125) * nuker_shape(r_pc, gamma=gam) * np.interp(np.log(r_pc), np.log(r_g), Sb, left=Sb[0], right=1.0)
        Sig = norm * project_abel(R_proj_pc, nb)
        slope = float(np.polyfit(np.log(R_proj_as[m_s20]), np.log(Sig[m_s20]), 1)[0])
        out['bins'][blbl] = (slope, Sig)
        print(f"  {blbl:10s}: alpha(0.3-4.3\")={slope:+6.3f} | Sig(0.3\")={Sig[0]:5.2f}, Sig(0.5\")={Sig[1]:5.2f}, Sig(0.9\")={Sig[2]:5.2f}, Sig(3\")={Sig[5]:5.2f}, Sig(10\")={Sig[9]:4.2f}")

    if print_aniso:
        r_3d_as = np.array([0.25, 0.5, 1.0, 2.0, 4.0])
        b3d_vals = [float(np.interp(np.log(a * arcsec_pc), np.log(r_g), res['beta_RC'])) for a in r_3d_as]
        print("  3D anisotropy beta_3D(RC/tip): " + " | ".join(f"{a:4.2f}\":{v:+5.2f}" for a, v in zip(r_3d_as, b3d_vals)))
        print("  Sky-projected proper-motion anisotropy sigma_T / sigma_R:")
        R_an_as = np.array([0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0])
        R_an_pc = R_an_as * arcsec_pc
        sn, sw = np.polynomial.legendre.leggauss(80)
        iso_g = G * M_bh / ((gam + 1.0) * r_g * pc)
        out['aniso'] = {}
        for k1, k2, blbl in [(10.0, 15.0, "K<15"), (15.0, 16.0, "15-16(RC)"), (16.0, 17.0, "16-17"), (17.0, 18.0, "17-18")]:
            Sb, vr2b, vt2b, _ = get_bin_3d(k1, k2)
            dim_vr = vr2b / (np.maximum(Sb, 1e-30) * iso_g)
            dim_vt = vt2b / (np.maximum(Sb, 1e-30) * 2.0 * iso_g)
            rats = []
            for Rp in R_an_pc:
                s_max = np.arccosh(40.0 / Rp)
                s = 0.5 * s_max * (sn + 1.0)
                w = 0.5 * s_max * sw
                r = Rp * np.cosh(s)
                n0 = nuker_shape(r, gamma=gam)
                S_r = np.interp(np.log(r), np.log(r_g), Sb, left=Sb[0], right=1.0)
                iso_r = G * M_bh / ((gam + 1.0) * r * pc)
                vr2_r = np.interp(np.log(r), np.log(r_g), dim_vr, left=dim_vr[0], right=1.0) * iso_r
                vt2_r = np.interp(np.log(r), np.log(r_g), dim_vt, left=dim_vt[0], right=1.0) * 2.0 * iso_r
                sin2p = (Rp / r)**2
                vR2 = vr2_r * sin2p + 0.5 * vt2_r * (1.0 - sin2p)
                vT2 = 0.5 * vt2_r
                wt = w * n0 * S_r * np.cosh(s)
                rats.append(float(np.sqrt(np.sum(wt * vT2) / np.sum(wt * vR2))))
            out['aniso'][blbl] = rats
            print(f"    {blbl:10s}: " + " | ".join(f"{a:4.2f}\":{v:5.3f}" for a, v in zip(R_an_as, rats)))
    return out

m0 = solve_cluster_model(gamma_s=1.42, mode='none')
s0 = summarize_projected_model(m0, "Model 0: Undepleted Nuker cusp (gamma=1.42)", print_aniso=True)
for blbl, rats in s0['aniso'].items():
    assert max(abs(x - 1.0) for x in rats) < 1e-10

m1 = solve_cluster_model(gamma_s=1.50, mode='RQ26_local')
s1 = summarize_projected_model(m1, "Model 1: Rom & Quataert (2026) local circular-v (with RC+AGB KLF)")

m2_fid = solve_cluster_model(gamma_s=1.42, N_bh_01=3000.0, f_strip=0.4, df_factor=6.0, mode='physical')
s2_fid = summarize_projected_model(m2_fid, "Model 2 (Fiducial): Exact phase-space physical (3000 BHs, m=0.5, f=0.4, DF=6)", print_aniso=True)

m2_1s = solve_cluster_model(gamma_s=1.42, N_bh_01=N_bh_1sig, f_strip=0.4, df_factor=6.0, mode='physical')
s2_1s = summarize_projected_model(m2_1s, f"Model 2a (GRAVITY 1-sig): N_BH={N_bh_1sig:.0f}")

m2_3s = solve_cluster_model(gamma_s=1.42, N_bh_01=N_bh_3sig, f_strip=0.4, df_factor=6.0, mode='physical')
s2_3s = summarize_projected_model(m2_3s, f"Model 2b (GRAVITY 3-sig): N_BH={N_bh_3sig:.0f}")

m2_acc = solve_cluster_model(gamma_s=1.42, N_bh_01=3000.0, f_strip=0.4, df_factor=6.0, include_acc=True, mode='physical')
s2_acc = summarize_projected_model(m2_acc, "Model 2c (Sensitivity): Fiducial + BH accretion feedback (eta=0.1)")

m2_f1 = solve_cluster_model(gamma_s=1.42, N_bh_01=3000.0, f_strip=1.0, df_factor=6.0, mode='physical')
s2_f1 = summarize_projected_model(m2_f1, "Model 2d (Sensitivity): Full unbinding f_strip=1.0")

# Request 2: Explicit gamma_s sensitivity sweep (1.50, 1.75) vs Schodel+2020 Table 4!
m2_g15 = solve_cluster_model(gamma_s=1.50, N_bh_01=3000.0, f_strip=0.4, df_factor=6.0, mode='physical')
s2_g15 = summarize_projected_model(m2_g15, "Model 2e (gamma_s=1.50): Physical (3000 BHs, f=0.4, DF=6)")

m2_g175 = solve_cluster_model(gamma_s=1.75, N_bh_01=3000.0, f_strip=0.4, df_factor=6.0, mode='physical')
s2_g175 = summarize_projected_model(m2_g175, "Model 2f (gamma_s=1.75): Physical (3000 BHs, f=0.4, DF=6)")

m3_geo142 = solve_cluster_model(gamma_s=1.42, m_ms_bar=1.0, N_bh_01=0.0, mode='geometric')
s3_geo142 = summarize_projected_model(m3_geo142, "Model 3: Kim & Goodman (2026) geometric b=R* (gam=1.42, 1 Msun)", print_aniso=True)

m4_geo175 = solve_cluster_model(gamma_s=1.75, m_ms_bar=1.0, N_bh_01=0.0, mode='geometric')
s4_geo175 = summarize_projected_model(m4_geo175, "Model 4: Kim & Goodman (2026) geometric b=R* (gam=1.75, 1 Msun)")

# Explicit Request 2 quantitative contrast check against Schodel et al. (2020) Table 4:
print("\nRequest 2 Diagnostic — K_s-Band Slope Contrast vs Schodel et al. (2020) Table 4:")
print("  Observed Schodel+2020: K=14.5: +0.13+/-0.32 | 15.5: -0.26+/-0.15 | 16.5: -0.49+/-0.14 | 17.5: -0.59+/-0.14 | 18.5: -0.27+/-0.11")
for lbl, sr in [("Model 2 (gam=1.42)", s2_fid), ("Model 2e (gam=1.50)", s2_g15), ("Model 2f (gam=1.75)", s2_g175), ("Model 3 (geo 1.42)", s3_geo142)]:
    a14, a15, a16, a17 = sr['bins']['14-15'][0], sr['bins']['15-16(RC)'][0], sr['bins']['16-17'][0], sr['bins']['17-18'][0]
    print(f"  {lbl:20s}: 14-15={a14:+.3f}, 15-16={a15:+.3f}, 16-17={a16:+.3f}, 17-18={a17:+.3f} | Delta(14-15 vs 15-16)={a14-a15:+.3f} | Delta(14-15 vs 17-18)={a14-a17:+.3f}")
    # Assert Theorem 2 post-tip ordering (15-16 RC flattened at least as strongly as 14-15 RGB!)
    assert a15 >= a14
    # Assert Request 2 plain finding: Model 2 contrast is << Schodel+20 (+0.72)!
    if "Model 2" in lbl:
        assert abs(a14 - a17) < 0.16

assert s2_3s['s16'] > 0.88 and s2_3s['s20'] > 0.92 and s2_3s['s30'] > 0.95

# 3C. Request 2 Audit: Inner-2" Surface Density vs Schodel+2020 (~1 arcsec^-2), Projection Floor & Poisson Consistency
print("\n" + "=" * 88)
print("SECTION 3C: INNER-2\" K_s<15 SURFACE DENSITY, PROJECTION FLOOR & POISSON CONSISTENCY AUDIT")
print("=" * 88)

def eval_sigma_bin(m_res, s_res, k1, k2, R_as_arr):
    tr, tc, ta, tt = bin_times(k1, k2)
    m_rgb = (Ks_fine >= k1) & (Ks_fine < k2)
    r_g = m_res['r_g']
    gam = m_res['gamma_s']
    S_b = np.zeros(len(r_g))
    for ir in range(len(r_g)):
        s_rgb = np.sum(dt_RGB[m_rgb] * np.interp(np.log(R_fine[m_rgb]), np.log(R_nodes), m_res['S_RGB'][:, ir])) if np.any(m_rgb) else 0.0
        S_b[ir] = (s_rgb + tc * m_res['S_RC'][ir] + ta * m_res['S_AGB'][ir]) / tt
    nb = lambda r_pc: (tt / s_res['t125']) * nuker_shape(r_pc, gamma=gam) * np.interp(np.log(r_pc), np.log(r_g), S_b, left=S_b[0], right=1.0)
    return s_res['norm'] * project_abel(R_as_arr * arcsec_pc, nb)

R_inner_chk = np.array([0.3, 0.5, 0.9, 1.0, 1.5, 2.0, 3.0, 4.3])
print("Projected Sigma(K_s < 15) [arcsec^-2] vs Schodel et al. (2020) ~1 arcsec^-2:")
sig_k15_map = {}
for name, m_r, s_r in [
    ("Model 0 (Undepleted)", m0, s0),
    ("Model 1 (RQ26 + RC/AGB)", m1, s1),
    ("Model 2 (Fid 3000 BH)", m2_fid, s2_fid),
    ("Model 2a (1sig 1153 BH)", m2_1s, s2_1s),
    ("Model 2b (3sig 7108 BH)", m2_3s, s2_3s),
    ("Model 3 (KG26 geo 1.42)", m3_geo142, s3_geo142),
]:
    sg = eval_sigma_bin(m_r, s_r, 10.0, 15.0, R_inner_chk)
    sig_k15_map[name] = sg
    print(f"  {name:24s}: " + " | ".join(f"{r:3.1f}\":{v:4.2f}" for r, v in zip(R_inner_chk, sg)))

dep_frac_m2 = 1.0 - sig_k15_map["Model 2 (Fid 3000 BH)"] / sig_k15_map["Model 0 (Undepleted)"]
print("  Model 2 fractional reduction below undepleted (K_s < 15): " +
      " | ".join(f"{r:3.1f}\":{100*d:4.1f}%" for r, d in zip(R_inner_chk, dep_frac_m2)))
# Assert Request 2 findings: Model 2 still gives 2.4-2.9 arcsec^-2 at 0.3-1.0" (only ~14-16% below undepleted at 0.9-1.0"),
# overpredicting Schodel+2020's ~1 arcsec^-2 by 2.4-2.9x!
assert 2.85 < sig_k15_map["Model 2 (Fid 3000 BH)"][0] < 2.95
assert 2.40 < sig_k15_map["Model 2 (Fid 3000 BH)"][3] < 2.50
assert 0.13 < dep_frac_m2[3] < 0.17 and 0.15 < dep_frac_m2[2] < 0.17

pure_rgb_m1 = sig_k15_map["Model 1 (RQ26 + RC/AGB)"][[0, 1, 3]] * (ratio_no_rc / ratio_with_rc)
print(f"  Model 1 pure-RGB (without RC+AGB, 1.82x bias) Sigma(K<15) at 0.3\"/0.5\"/1.0\": {pure_rgb_m1[0]:.2f} / {pure_rgb_m1[1]:.2f} / {pure_rgb_m1[2]:.2f} arcsec^-2")

# Line-of-sight projection floor for K_s < 15 (100% 3D cavity inside r < r_cut, S=1 outside)
print("\nLine-of-sight projection floor for K_s < 15 (100% 3D destruction inside r < r_cut, S=1 outside):")
tt15_val = klf_res["K<15"][3]
for r_cut_as in [0.5, 1.0, 2.0, 3.0, 5.0, 7.4]:
    r_cut_pc = r_cut_as * arcsec_pc
    n_evac = lambda r_pc, rc=r_cut_pc: (tt15_val / s0['t125']) * nuker_shape(r_pc, gamma=1.42) * np.where(r_pc < rc, 0.0, 1.0)
    sg_ev = s0['norm'] * project_abel(np.array([0.3, 0.5, 1.0, 2.0]) * arcsec_pc, n_evac)
    print(f"  100% 3D cavity r < {r_cut_as:3.1f}\" ({r_cut_pc:.3f} pc): Sig(0.3\"/0.5\"/1.0\"/2.0\") = {sg_ev[0]:.2f} / {sg_ev[1]:.2f} / {sg_ev[2]:.2f} / {sg_ev[3]:.2f} arcsec^-2")
    if r_cut_as == 2.0:
        assert sg_ev[0] > 1.50 and sg_ev[2] > 1.50
    if r_cut_as == 5.0:
        assert 0.90 < sg_ev[2] < 1.05

def poisson_two_sided_p(k_obs, lam):
    p_obs = stats.poisson.pmf(k_obs, lam)
    ks = np.arange(0, int(lam + 10.0 * math.sqrt(max(lam, 1.0)) + 30))
    ps = stats.poisson.pmf(ks, lam)
    return float(np.sum(ps[ps <= p_obs * (1.0 + 1e-12)]))

print("\nCentral 1 arcsec^2 counts, exact Poisson consistency tests (vs no depletion) & median innermost radius:")
R_p_fine = np.geomspace(0.05, 25.0, 140)
R_p_fine_pc = R_p_fine * arcsec_pc
for k1, k2, obs_cnt, lbl in [
    (10.0, 16.0, 11,   "K<16 (H19: 11)"),
    (10.0, 15.5, 4,    "K<15.5 (H19: 4)"),
    (10.0, 15.0, 3,    "K<15.0 (H19: 3)"),
    (10.0, 13.4, 0,    "K<13.4 (R>30R, H19: 0)"),
    (10.5, 12.0, None, "10.5<K<12 (D09: ~2\")"),
    (8.0, 10.5,  None, "K<10.5 (D09: ~5\")"),
]:
    tr, tc, ta, tt = bin_times(k1, k2)
    m_rgb = (Ks_fine >= k1) & (Ks_fine < k2)
    S_b = np.zeros(len(m2_fid['r_g']))
    for ir in range(len(m2_fid['r_g'])):
        s_rgb = np.sum(dt_RGB[m_rgb] * np.interp(np.log(R_fine[m_rgb]), np.log(R_nodes), m2_fid['S_RGB'][:, ir])) if np.any(m_rgb) else 0.0
        S_b[ir] = (s_rgb + tc * m2_fid['S_RC'][ir] + ta * m2_fid['S_AGB'][ir]) / tt
    nc_fn = lambda r_pc: (tt / s2_fid['t125']) * nuker_shape(r_pc, gamma=1.42) * np.interp(np.log(r_pc), np.log(m2_fid['r_g']), S_b, left=S_b[0], right=1.0)
    n0_fn = lambda r_pc: (tt / s0['t125']) * nuker_shape(r_pc, gamma=1.42)
    Sig_c = s2_fid['norm'] * project_abel(R_p_fine_pc, nc_fn)
    Sig_0 = s0['norm'] * project_abel(R_p_fine_pc, n0_fn)
    N_c = integrate.cumulative_trapezoid(2.0 * np.pi * R_p_fine * Sig_c, R_p_fine, initial=0.0)
    N_0 = integrate.cumulative_trapezoid(2.0 * np.pi * R_p_fine * Sig_0, R_p_fine, initial=0.0)
    r_1as2 = 1.0 / np.sqrt(np.pi)
    n1c = float(np.interp(r_1as2, R_p_fine, N_c))
    n10 = float(np.interp(r_1as2, R_p_fine, N_0))
    rmed_c = float(np.interp(np.log(2.0), N_c, R_p_fine))
    rmed_0 = float(np.interp(np.log(2.0), N_0, R_p_fine))
    p0_c = np.exp(-n1c)
    p0_0 = np.exp(-n10)
    if obs_cnt is not None:
        p1_0 = float(stats.poisson.cdf(obs_cnt, n10))
        p2_0 = poisson_two_sided_p(obs_cnt, n10)
        p1_c = float(stats.poisson.cdf(obs_cnt, n1c))
        p2_c = poisson_two_sided_p(obs_cnt, n1c)
        print(f"  {lbl:24s}: Model2={n1c:5.2f} (P<=obs={p1_c:.3f}, 2s-p={p2_c:.3f}, P(0)={100*p0_c:4.1f}%) | NoCol={n10:5.2f} (P<=obs={p1_0:.3f}, 2s-p={p2_0:.3f}, P(0)={100*p0_0:4.1f}%) | R_med={rmed_c:4.2f}\" (noCol:{rmed_0:4.2f}\")")
        if lbl.startswith("K<15.0"):
            assert p1_0 > 0.30 and p2_0 > 0.60  # 3 observed vs 4.59 expected is fully consistent with no depletion!
        if lbl.startswith("K<13.4"):
            assert p0_0 > 0.25  # 0 observed vs 1.27 expected is also consistent with no depletion!
    else:
        print(f"  {lbl:24s}: Model2={n1c:5.2f} (noCol:{n10:5.2f}, P(0)={100*p0_c:4.1f}%) | R_med={rmed_c:5.2f}\" (noCol:{rmed_0:5.2f}\")")

# =============================================================================
# SECTION 4: TIME-DEPENDENT 1D FOKKER-PLANCK + PHYSICAL COLLISIONAL SINK PDE
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 4: 1D TIME-DEPENDENT FOKKER-PLANCK (NRR+RR) + COLLISIONAL SINK PDE")
print("=" * 88)

def solve_fp_check(a_pc, rr_boost=2.0, test_conservation=False):
    a_cm = a_pc * pc
    n_j = 120
    j_edges = np.linspace(0.0, 1.0, n_j + 1)
    j_c = 0.5 * (j_edges[:-1] + j_edges[1:])
    dj = j_edges[1] - j_edges[0]

    la_grid = np.log10(m2_fid['a_arr'] / pc)
    ja_grid = m2_fid['j_arr']
    C_grid = np.zeros((len(R_nodes), n_j))
    if not test_conservation:
        for iR in range(len(R_nodes)):
            p_at_a = np.array([np.interp(np.log10(a_pc), la_grid, m2_fid['p_grid'][iR, :, ij]) for ij in range(len(ja_grid))])
            C_grid[iR] = np.interp(j_c, ja_grid, p_at_a) / T_RG_cgs(R_nodes[iR])

    tau_froz = np.zeros((len(R_nodes), n_j))
    for iR in range(1, len(R_nodes)):
        tau_froz[iR] = tau_froz[iR - 1] + 0.5 * (C_grid[iR - 1] * T_RG_cgs(R_nodes[iR - 1]) + C_grid[iR] * T_RG_cgs(R_nodes[iR])) * dlnR[iR - 1]
    P_froz = np.exp(-tau_froz)
    if not test_conservation:
        for iR, R_rsun in enumerate(R_nodes):
            j_t = np.sqrt(min(1.0, 2.0 * R_rsun * Rsun * (M_bh / Msun)**(1.0 / 3.0) / a_cm))
            P_froz[iR] = np.where(j_c <= j_t, 0.0, P_froz[iR])

    n_ms_a = n_ms_cgs(a_cm, 1.42, 0.5)
    n_bh_a = n_bh_cgs(a_cm, 3000.0, 1.75)
    sig_1d = math.sqrt(G * M_bh / (2.42 * a_cm))
    ln_Lam = math.log(M_bh / (10.0 * Msun))
    T_NRR_a = 0.34 * (sig_1d**3) / (G**2 * ln_Lam * ((0.5 * Msun)**2 * n_ms_a + (10.0 * Msun)**2 * n_bh_a))
    T_2B_a = T_NRR_a / rr_boost
    D_face = (1.0 - j_edges[1:-1]**2) / T_2B_a
    alpha_face = 0.5 * j_edges[1:-1] * D_face / (dj**2)

    P = 2.0 * j_c.copy()
    n_sub = 10
    for iR in range(1, len(R_nodes)):
        R_mid = np.sqrt(R_nodes[iR - 1] * R_nodes[iR])
        dt = 0.5 * (T_RG_cgs(R_nodes[iR - 1]) + T_RG_cgs(R_nodes[iR])) * dlnR[iR - 1] / n_sub
        C_mid = 0.5 * (C_grid[iR - 1] + C_grid[iR])
        j_t = 0.0 if test_conservation else np.sqrt(min(1.0, 2.0 * R_mid * Rsun * (M_bh / Msun)**(1.0 / 3.0) / a_cm))
        diag = np.ones(n_j) + dt * C_mid
        upper = np.zeros(n_j - 1)
        lower = np.zeros(n_j - 1)
        diag[:-1] += dt * alpha_face / j_c[:-1]
        upper[:]  -= dt * alpha_face / j_c[1:]
        diag[1:]  += dt * alpha_face / j_c[1:]
        lower[:]  -= dt * alpha_face / j_c[:-1]
        ab = np.zeros((3, n_j))
        ab[0, 1:], ab[1, :], ab[2, :-1] = upper, diag, lower
        lc_mask = j_c <= j_t
        for _ in range(n_sub):
            P = linalg.solve_banded((1, 1), ab, P)
            if not test_conservation:
                P[lc_mask] = 0.0

    S_fp_tip = float(np.sum(P * dj))
    j_fp_tip = float(np.sum(P * j_c * dj) / max(S_fp_tip, 1e-30))
    S_fz_tip = float(np.sum(2.0 * j_c * P_froz[-1] * dj))
    j_fz_tip = float(np.sum(2.0 * j_c**2 * P_froz[-1] * dj) / max(S_fz_tip, 1e-30))
    return S_fz_tip, j_fz_tip, S_fp_tip, j_fp_tip, T_NRR_a / Gyr

_, _, S_cons, j_cons, _ = solve_fp_check(0.04, rr_boost=2.0, test_conservation=True)
print(f"Fokker-Planck zero-sink thermal conservation check: S = {S_cons:.12f}, <j> = {j_cons:.12f} (exact 2/3 = {2/3:.12f})")
assert abs(S_cons - 1.0) < 1e-11 and abs(j_cons - 2.0/3.0) < 1e-4

for a_pc in [0.02, 0.04, 0.08, 0.15, 0.25]:
    sft, jft, spt, jpt, t_nrr = solve_fp_check(a_pc, rr_boost=2.0)
    _, _, spt1, jpt1, _ = solve_fp_check(a_pc, rr_boost=1.0)
    _, _, spt5, jpt5, _ = solve_fp_check(a_pc, rr_boost=5.0)
    print(f"  a={a_pc:4.2f} pc ({a_pc/arcsec_pc:4.1f}\", T_NRR={t_nrr:4.2f} Gyr): Tip Frozen S={sft:.3f} (<j>={jft:.3f}) vs FP(1x/2x/5x) S={spt1:.3f}/{spt:.3f}/{spt5:.3f} (<j>={jpt1:.3f}/{jpt:.3f}/{jpt5:.3f})")
    assert spt <= sft + 1e-4 and abs(sft - spt) < 0.10
    if a_pc >= 0.15:
        assert abs(sft - spt) < 0.05 and spt > 0.85

sigma_j_th = 1.0 / np.sqrt(18.0)
_, _, _, j_fp_004, _ = solve_fp_check(0.04, rr_boost=2.0)
N_orb_3sig = (3.0 * sigma_j_th / (j_fp_004 - 2.0 / 3.0))**2
aniso_excess_05 = s2_fid['aniso']['15-16(RC)'][1] - 1.0
N_pm_3sig = (3.0 / aniso_excess_05)**2
print(f"\nKinematic detectability (3-sigma): resolved S-star orbits (<j>={j_fp_004:.3f} vs 0.667) need N ~ {N_orb_3sig:.0f} orbits,")
print(f"  whereas ensemble proper-motion dispersion (sigma_T/sigma_R = {1+aniso_excess_05:.3f} at 0.5\") needs N ~ {N_pm_3sig:.0f} stars!")

# =============================================================================
# SECTION 5: THEOREM 3 - POST-EPISODE REPLENISHMENT & RADIAL-RESTRICTED RC CEILINGS
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 5: THEOREM 3 - TRANSIENT JET & CLUMPY DISK BOUNDS (EXPLICIT RADIAL RANGES)")
print("=" * 88)

def transient_bounds(R_crit, t_ago_yr, t_dur_yr):
    t_vuln = dt_RGB_yr(R_crit, R_tip) if R_crit < R_tip else 0.0
    Rf = np.geomspace(15.5, R_tip, 1500)
    dtf = T0_yr * (Rf / 2.0)**(-xi_RGB) * np.gradient(np.log(Rf))
    R_end = R_past_RGB(Rf, t_ago_yr)
    f_rgb_15 = float(np.sum(dtf[R_end >= R_crit]) / np.sum(dtf))
    m135 = Rf >= 35.0
    f_rgb_135 = float(np.sum(dtf[m135 & (R_end >= R_crit)]) / np.sum(dtf[m135]))
    # Exact Red Clump depletion ceiling (R_RC = 10.5 Rsun, t_RC = 100 Myr; tol avoids IEEE 754 drift at exact 10.5)
    if R_crit >= R_tip:
        f_rc = 0.0
    elif R_crit > R_RC * (1.0 + 1e-12):
        f_rc = max(0.0, min(t_RC_tot, t_ago_yr + t_dur_yr) - max(0.0, t_ago_yr - t_vuln)) / t_RC_tot
    else:
        f_rc = 1.0
    return t_vuln / 1e6, f_rgb_15, f_rgb_135, f_rc

print("1. Full-RGB clear time dt(R_crit -> 165 Rsun) and minimum depleted radius today:")
for Rc in [10.5, 15, 20, 27, 30, 45, 60, 100]:
    tc_myr = dt_RGB_yr(Rc, R_tip) / 1e6
    v35 = Rc**(-xi_RGB) - A_RGB * 3.5e6
    v50 = Rc**(-xi_RGB) - A_RGB * 5.0e6
    s35 = "100% replenished" if v35 <= R_tip**(-xi_RGB) else f"R>{v35**(-1/xi_RGB):5.1f} (K<{Ks_RGB(v35**(-1/xi_RGB)):4.1f})"
    s50 = "100% replenished" if v50 <= R_tip**(-xi_RGB) else f"R>{v50**(-1/xi_RGB):5.1f} (K<{Ks_RGB(v50**(-1/xi_RGB)):4.1f})"
    print(f"  R_crit={Rc:5.1f} Rs (K={Ks_RGB(Rc):4.1f}): clear time={tc_myr:5.1f} Myr | t=3.5Myr: {s35:19s} | t=5.0Myr: {s50:19s}")

print("\n2. Past AGN Jet (t_ago=3.5 Myr, t_dur=0.5 Myr, f_hit=1; R_stag = 27*(r/0.04pc)*(L42)^{-1/2}):")
alpha_k25_emp = math.log10(3.65e-8 / 1.74e-6)
print(f"   Kurfurst+25 Table 1 empirical radial slope (1e-3 -> 1e-2 pc) = {alpha_k25_emp:.3f} (vs analytical r^-2.75)")
k25_anchors = [
    (1.0,   1.58e-4, 0.49),
    (2.3,   1.58e-4 * (2.91 / 1.58)**(math.log10(2.3) / 2.0), 0.492),
    (100.0, 2.91e-4, 0.50),
]
for L42, dm_1e5, p_t in k25_anchors:
    dm_5e5 = dm_1e5 * (5.0**p_t)
    r_rc_jet = 0.04 * (R_RC / 27.0) * math.sqrt(L42)
    print(f"  L_j = {L42:.1f}e42 erg/s (r_RC_cut = {r_rc_jet:.4f} pc = {r_rc_jet/arcsec_pc:.2f}\"; dM(0.5 Myr, 1e-3 pc) = {dm_5e5:.2e} Msun):")
    for r_pc in [0.015, 0.02, 0.04, 0.08, 0.15, 0.25]:
        R_stag = 27.0 * (r_pc / 0.04) * (L42**(-0.5))
        tv, fr15, fr135, frc = transient_bounds(R_stag, 3.5e6, 0.5e6)
        dm_emp = dm_5e5 * (r_pc / 1e-3)**(alpha_k25_emp)
        dm_ana = dm_5e5 * (r_pc / 1e-3)**(-2.75)
        print(f"    r={r_pc:5.3f} pc ({r_pc/arcsec_pc:4.2f}\"): R_stag={R_stag:6.1f} Rs | max RGB(K<15)={100*fr15:5.1f}%, RC={100*frc:5.1f}% | hydro dM={dm_emp:.2e} / {dm_ana:.2e} Msun")
        if r_pc <= r_rc_jet:
            assert frc == 1.0
        else:
            assert frc <= 0.0401
        if L42 <= 2.3 and r_pc >= 0.15:
            assert fr15 < 0.01 and frc <= 0.0401

print("\n3. Single Clumpy Disk (R_crit=30*(r/0.1pc), t_ago=5.0 Myr, t_dur=1.0 Myr; R_crit <= 10.5 Rsun for r <= 0.035 pc = 0.88\"):")
r_rc_disk = 0.10 * (R_RC / 30.0)
for r_pc in [0.020, 0.030, 0.035, 0.036, 0.040, 0.050, 0.080, 0.100, 0.150, 0.200, 0.300]:
    Rc = 30.0 * (r_pc / 0.10)
    tv, fr15, fr135, frc = transient_bounds(Rc, 5.0e6, 1.0e6)
    print(f"    r={r_pc:5.3f} pc ({r_pc/arcsec_pc:4.2f}\"): R_crit={Rc:5.2f} Rs (t_vuln={tv:5.1f} Myr) | max RGB(K<15)={100*fr15:5.1f}%, K<13.5={100*fr135:5.1f}%, RC={100*frc:5.1f}%")
    if r_pc <= r_rc_disk + 1e-12:
        assert frc == 1.0, f"Expected 100% RC ceiling at r={r_pc} <= 0.035 pc, got {frc}"
    else:
        assert frc <= 0.0601, f"Expected <= 6% RC ceiling at r={r_pc} > 0.035 pc, got {frc}"
    if r_pc >= 0.20:
        assert fr15 < 0.005

t_vuln_02 = dt_RGB_yr(60.0, R_tip)
N_ep_50pct = np.log(2.0) * t_RC_tot / (t_vuln_02 + 1.0e6)
M_young_req = N_ep_50pct * 1.0e4
print(f"\nRecurrent-disk SFH bound at r=0.20 pc (5\"): t_vuln(60 Rs)={t_vuln_02/1e6:.2f} Myr -> >=50% RC depletion requires")
print(f"  N_ep >= {N_ep_50pct:.1f} disk episodes/100 Myr => M_young(<100 Myr) >= {M_young_req:.1e} Msun (vs Schodel+2020 limit ~1e4 Msun -> {M_young_req/1e4:.1f}x violation!)")
assert N_ep_50pct > 10.0

# =============================================================================
# SECTION 6: NUMERICAL CONVERGENCE CHECKS (Model 2 & Revised Theorem 1)
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 6: NUMERICAL CONVERGENCE CHECKS (Coarse vs Fine Grid)")
print("=" * 88)
m2_fine = solve_cluster_model(gamma_s=1.42, N_bh_01=3000.0, f_strip=0.4, df_factor=6.0,
                              mode='physical', n_a=75, n_j=40, n_orb=36, n_u_tab=44, n_mu_tab=32)
diff_S_RC = float(np.max(np.abs(m2_fine['S_RC'] - m2_fid['S_RC'])))
diff_S_20 = float(np.max(np.abs(m2_fine['S_RGB'][12] - m2_fid['S_RGB'][12])))
print(f"Model 2 max abs diff (fine vs fiducial grid): S_RC = {diff_S_RC:.4e}, S_RGB(20Rs) = {diff_S_20:.4e}")
assert diff_S_RC < 0.01 and diff_S_20 < 0.01

t1_fid_ref = t1_out["2. Thinning+Markov: 7108 BH (3s), f=0.4, e_min=GM/R, recoil+tide"]
t1_fine_ref = evaluate_theorem1_bound(N_bh_01=N_bh_3sig, mode='thinning', f_strip=0.4, e_scale_fac=1.0, n_a=75, n_j=38, n_orb=36, compute_slopes=False)
diff_t1 = float(np.max(np.abs(t1_fine_ref['S_rc'] - t1_fid_ref['S_rc'])))
print(f"Revised Theorem 1 max abs diff (fine vs fiducial grid): S_RC_lower = {diff_t1:.4e}")
assert diff_t1 < 0.01

# Quadrature convergence of certified continuous 3D slope upper bound on steepest Case 9 (BH-Roche): n_gl = 24 -> 48 -> 96
t1_roche = t1_out[t1_cases[8][0]]
b20_gl48 = compute_valid_slope_bounds(np.geomspace(2.0, 7.4, 12), t1_roche['r_g'], t1_roche['S_rc'], n_gl=48, n_mc=0)
b20_gl96 = compute_valid_slope_bounds(np.geomspace(2.0, 7.4, 12), t1_roche['r_g'], t1_roche['S_rc'], n_gl=96, n_mc=0)
diff_cert_48 = abs(b20_gl48['sl_cert'] - t1_roche['b20']['sl_cert'])
diff_cert_96 = abs(b20_gl96['sl_cert'] - b20_gl48['sl_cert'])
print(f"Certified 3D slope bound quadrature convergence (Case 9, n_gl=24->48->96): |d(48-24)| = {diff_cert_48:.2e}, |d(96-48)| = {diff_cert_96:.2e}")
assert diff_cert_48 < 1e-4 and diff_cert_96 < 1e-4

print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - t_start:.1f}s")
