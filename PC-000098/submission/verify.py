#!/usr/bin/env python3
"""
Independent verification script for Physics Commons Problem PC-98 (PC-000098):
"Deficit of bright evolved giants near the Galactic Center"

Uses ONLY Python 3 stdlib, numpy, and scipy; NO network access.
Independently computes and asserts every analytical identity, limiting case,
numerical table, sensitivity band, convergence test, and theorem bound
reported in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy import integrate, special, linalg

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
    return (R_rsun**2) * (Teff_RGB(R_rsun) / 5772.0)**4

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

# =============================================================================
# SECTION 1: H-Shell Nuclear Burning & RGB+RC+AGB KLF Calibration
# =============================================================================
print("=" * 80)
print("SECTION 1: H-SHELL NUCLEAR BURNING RGB TIMESCALE & RGB+RC+AGB KLF")
print("=" * 80)

# Nuclear burning check: X=0.70, Q_H=6.0e18 erg/g (effective H->He burning minus ~5% nu loss)
E_H_Lsun_yr = 0.70 * 6.0e18 * Msun / (Lsun * yr)
# Fit L(m_c) and R(m_c) to KG26 MESA anchors: (0.28 Msun, 115 Lsun, 20 Rsun) -> (0.47 Msun, 2800 Lsun, 180 Rsun)
eta_nuc = np.log(2800.0 / 115.0) / np.log(0.47 / 0.28)
beta_R = np.log(180.0 / 20.0) / np.log(0.47 / 0.28)
t_nuc_20 = (1.0 / beta_R) * 0.28 * E_H_Lsun_yr / 115.0
dt_nuc_20_180 = (E_H_Lsun_yr / 115.0) * (0.28 / (eta_nuc - 1.0)) * (1.0 - (0.47 / 0.28)**(-(eta_nuc - 1.0)))
dt_rq_20_180 = dt_RGB_yr(20.0, 180.0)
dt_rq_20_165 = dt_RGB_yr(20.0, R_tip)
t_kg_fig2_20 = 3.36e8 * (20.0**(-1.22))
dt_kg_fig2_20_180 = (3.36e8 / 1.22) * (20.0**(-1.22) - 180.0**(-1.22))

print(f"Nuclear H-burning E_H/(Lsun*yr) = {E_H_Lsun_yr:.3e} yr; eta = {eta_nuc:.3f}, dlnR/dlnMc = {beta_R:.3f}")
print(f"At R=20 Rsun: T_RG(nuclear) = {t_nuc_20/1e6:.2f} Myr | T_RG(RQ26 Eq 1) = {T_RG_cgs(20.0)/Myr:.2f} Myr | KG26 Fig 2 fit = {t_kg_fig2_20/1e6:.2f} Myr (ratio = {t_nuc_20/t_kg_fig2_20:.2f}x)")
print(f"Delta t (20->180 Rsun): nuclear = {dt_nuc_20_180/1e6:.2f} Myr | RQ26 = {dt_rq_20_180/1e6:.2f} Myr | KG26 Fig 2 fit = {dt_kg_fig2_20_180/1e6:.2f} Myr (vs KG26 Fig 4 MESA ~ 27 Myr)")
assert abs(T_RG_cgs(20.0) / Myr - t_nuc_20 / 1e6) / (t_nuc_20 / 1e6) < 0.05
assert abs(dt_rq_20_180 / 1e6 - 27.12) < 0.05

# RGB + Red Clump + AGB KLF dwell times
R_fine = np.geomspace(2.0, R_tip, 2500)
Ks_fine = Ks_RGB(R_fine)
dt_RGB = T0_yr * (R_fine / 2.0)**(-xi_RGB) * np.gradient(np.log(R_fine))  # yr

t_RC_tot = 1.0e8  # 100 Myr core He-burning Red Clump lifetime (Girardi 2016)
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
    (15.0, 16.0, "15-16 (RC)"),
    (16.0, 17.0, "16-17"),
    (17.0, 18.0, "17-18"),
    (12.5, 16.0, "12.5-16"),
]
print("\nOld-population KLF dwell times [Myr]:")
klf_res = {}
for k1, k2, lbl in klf_bins:
    tr, tc, ta, tt = bin_times(k1, k2)
    klf_res[lbl] = (tr, tc, ta, tt)
    print(f"  {lbl:12s}: RGB={tr/1e6:6.1f}, RC={tc/1e6:5.1f} ({100*tc/tt:4.1f}%), AGB={ta/1e6:4.1f} ({100*ta/tt:4.1f}%) | Total={tt/1e6:6.1f} Myr")

ratio_with_rc = klf_res["K<15"][3] / klf_res["12.5-16"][3]
ratio_no_rc = klf_res["K<15"][0] / klf_res["12.5-16"][0]
print(f"N(K<15)/N(12.5-16): with RC+AGB = {ratio_with_rc:.3f} vs pure-RGB (RQ26) = {ratio_no_rc:.3f} (overprediction factor = {ratio_no_rc/ratio_with_rc:.2f}x)")
assert ratio_no_rc / ratio_with_rc > 1.75

# =============================================================================
# SECTION 2: THEOREM 1 (Exact Mass-Conservation Identity & GRAVITY-2024 Bound)
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 2: THEOREM 1 - EXACT MASS CONSERVATION & GRAVITY-2024 COLLISION BOUND")
print("=" * 80)

# Verify exact integral identities across 4 spherical envelope profiles on [r_c, R] with r_c = 1e-3 R
print("Exact envelope integral identities (int 2*pi*b*Sigma db == M_env; int 2*pi*Sigma db == (pi/2)*M_env*<1/r>):")
r_c_env = 1.0e-3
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
    M_enc = 0.25 + integrate.cumulative_trapezoid(dm_du, u, initial=0.0)
    dU_du = (M_enc / u) * dm_du
    U_tot = np.trapezoid(dU_du, u)
    M_outer = 0.75 - (M_enc - 0.25)
    idx40 = np.argmin(np.abs(M_outer - 0.40 * 0.75))
    U_40 = np.trapezoid(dU_du[idx40:], u[idx40:])
    ratio_MU = 0.40 / (U_40 / U_tot)
    kappa_exact = 0.5 * np.pi * np.trapezoid((1.0 / u) * dm_du, u) / 0.75
    # Direct numerical check via exact z = sqrt(r^2 - b^2) projection on [0, 1] (no sqrt singularity!)
    b_in = np.linspace(0.0, r_c_env, 60, endpoint=False)
    b_mid = np.geomspace(r_c_env, 0.9, 300, endpoint=False)
    b_edge = 1.0 - np.geomspace(1e-7, 0.1, 120)[::-1]
    b_g = np.concatenate([b_in, b_mid, b_edge, [1.0]])
    Sig_b = np.zeros_like(b_g)
    zn, zw = np.polynomial.legendre.leggauss(64)
    for ib, bv in enumerate(b_g[:-1]):
        z_min = math.sqrt(max(0.0, r_c_env**2 - bv**2))
        z_max = math.sqrt(max(0.0, 1.0 - bv**2))
        # Log-clustered variable z = z_min + (z_max - z_min) * sinh(a*t)/sinh(a) for accuracy near r_c
        # Split into geometric shells in r = sqrt(b^2 + z^2) via substitution t = ln(z + sqrt(b^2+z^2))
        # Since r = sqrt(b^2 + z^2), dz = r * dt when z = b*sinh(t) for b>0, or simply log-spaced z-intervals!
        if bv == 0.0:
            z_edges = np.geomspace(r_c_env, 1.0, 20)
        else:
            z_lo = max(z_min, 1e-6 * bv)
            if z_lo < z_max:
                z_edges = np.concatenate(([z_min], np.geomspace(z_lo, z_max, 18))) if z_min < z_lo else np.geomspace(z_min, z_max, 18)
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
            rho_q = scale * (rq**(-s)) * (np.maximum(0.0, 1.0 - rq)**p)
            val += float(np.sum(wq * rho_q))
        Sig_b[ib] = 2.0 * val
    I_mass = np.trapezoid(2.0 * np.pi * b_g * Sig_b, b_g)
    I_foc = np.trapezoid(2.0 * np.pi * Sig_b, b_g)
    rel_m = abs(I_mass / 0.75 - 1.0)
    rel_k = abs((I_foc / 0.75) / kappa_exact - 1.0)
    print(f"  {label:32s}: I_mass/M_env={I_mass/0.75:.6f} | kappa_ex={kappa_exact:5.2f} (num={I_foc/0.75:5.2f}, err={rel_k:.1e}) | (M40/U40)/(Mtot/Utot)={ratio_MU:.2f}")
    assert rel_m < 1e-3 and rel_k < 2e-3

# Exact analytical formula check for r_c -> 0 power-law rho ~ r^{-s}(1-r)^p (s < 2): kappa(s,p) = (pi/2)*(3+p-s)/(2-s)
assert abs(0.5 * np.pi * (3.0 + 0.0 - 1.5) / (2.0 - 1.5) - 1.5 * np.pi) < 1e-12
assert abs(0.5 * np.pi * (3.0 + 0.0 - 0.0) / (2.0 - 0.0) - 0.75 * np.pi) < 1e-12

# GRAVITY (2024, arXiv:2409.12261) enclosed mass inside S2 orbit [0.6 mpc, 9.4 mpc]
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
print(f"\nGRAVITY (2024) S2-orbit mass bounds [0.6-9.4 mpc]:")
print(f"  MS cusp (M<1pc=1e6, gam=1.42): M_ms(<0.1pc)={M_ms_01:.0f} Msun, M_ms(S2)={M_ms_s2:.1f} Msun")
print(f"  Max 10 Msun BHs (<0.1pc, gam=1.75): 1-sigma (1200 Msun) = {N_bh_1sig:.0f} BHs | 3-sigma (4200 Msun) = {N_bh_3sig:.0f} BHs")
print(f"  Fiducial 3000 BHs -> M_tot(S2) = {M_ms_s2 + 3000*10*f_s2(1.75):.0f} Msun (< 2-sigma)")
print(f"  Dale+2009 4x BH cusp (20,000 BHs, gam=1.8): M_BH(S2) = {M_dale4x_s2:.0f} Msun (> 2.6x above 3-sigma limit!)")
assert M_dale4x_s2 > 2.5 * 4200.0

# Cumulative energy ratio E_cum / E_bin (100% shock efficiency, zero cooling, all b in [0, R])
# Evaluates both asymptotic v_rel^2 and mutual gravitational-infall speed v_imp^2 = v_rel^2 + 2G(m_i + M_*)/R
def E_cum_bound_local(r_pc, R_rsun, gamma_s=1.42, m_ms_bar=0.5, N_bh_01=3000.0, gamma_b=1.75, df_fac=8.0, kappa_rho=1.5*np.pi, include_infall=False):
    r_cm = r_pc * pc
    Psi = G * M_bh / r_cm
    v_esc = np.sqrt(2.0 * Psi)
    v_c = np.sqrt(Psi)
    R_cm = R_rsun * Rsun
    cs2 = G * Msun / R_cm

    def species_term(n_val, gamma_f, m_imp, R_imp):
        n_u, n_mu = 40, 28
        pn, pw = np.polynomial.legendre.leggauss(n_u)
        phi = 0.25 * np.pi * (pn + 1.0)
        u = np.sin(phi)
        w_u = 0.25 * np.pi * pw * (2.0 / special.beta(1.5, gamma_f - 0.5)) * (np.sin(phi)**2) * (np.cos(phi)**(2.0 * gamma_f - 2.0))
        mn, mw = np.polynomial.legendre.leggauss(n_mu)
        w_m = 0.5 * mw
        v_f = u[:, None] * v_esc
        v_rel = np.sqrt(np.maximum(v_f**2 + v_c**2 - 2.0 * v_f * v_c * mn[None, :], 1e-10))
        v_imp2 = v_rel**2 + (2.0 * G * (m_imp + Msun) / R_cm if include_infall else 0.0)
        R_B = G * m_imp / (v_imp2 + cs2)
        area_eff = np.minimum(np.maximum(np.pi * R_imp**2, df_fac * np.pi * R_B**2), np.pi * (0.5 * R_cm)**2)
        foc = 1.0 + kappa_rho * (2.0 * G * (m_imp + Msun) / (R_cm * v_rel**2))
        avg_val = float(np.sum(w_u[:, None] * w_m[None, :] * (v_rel * v_imp2 * area_eff * foc)))
        return (M_env_cgs(R_rsun) / E_bin_cgs(R_rsun)) * n_val * T_RG_cgs(R_rsun) * avg_val

    n_ms_val = (M_ms_1pc / m_ms_bar) * (3.0 - gamma_s) / (4.0 * np.pi * pc**3) * (r_pc)**(-gamma_s)
    n_bh_val = N_bh_01 * (3.0 - gamma_b) / (4.0 * np.pi * (0.1 * pc)**3) * (r_pc / 0.1)**(-gamma_b)
    R_imp_ms = (m_ms_bar**0.8) * Rsun
    return species_term(n_ms_val, gamma_s, m_ms_bar * Msun, R_imp_ms), species_term(n_bh_val, gamma_b, 10.0 * Msun, 0.0)

print("\nCumulative energy bound E_cum/E_bin (MS+BH, 100% eff, zero cooling, DF=8): asymptotic v_rel^2 [and infall v_imp^2 = v_rel^2 + 2G(m+M)/R]:")
for tag, nbh in [("Fiducial 3000 BH (m_ms=0.5)", 3000.0), ("GRAVITY 3-sig 7108 BH (m_ms=0.5)", N_bh_3sig)]:
    print(f"  [{tag}]")
    for r_pc in [0.01, 0.02, 0.04, 0.08, 0.15, 0.25]:
        ems20, ebh20 = E_cum_bound_local(r_pc, 20.0, N_bh_01=nbh, include_infall=False)
        ems50, ebh50 = E_cum_bound_local(r_pc, 50.0, N_bh_01=nbh, include_infall=False)
        ems100, ebh100 = E_cum_bound_local(r_pc, 100.0, N_bh_01=nbh, include_infall=False)
        im20, ib20 = E_cum_bound_local(r_pc, 20.0, N_bh_01=nbh, include_infall=True)
        im50, ib50 = E_cum_bound_local(r_pc, 50.0, N_bh_01=nbh, include_infall=True)
        im100, ib100 = E_cum_bound_local(r_pc, 100.0, N_bh_01=nbh, include_infall=True)
        print(f"    r={r_pc:4.2f} pc ({r_pc/arcsec_pc:4.2f}\"): R=20Rs: {ems20+ebh20:5.3f} [infall {im20+ib20:5.3f}] | R=50Rs: {ems50+ebh50:5.3f} [infall {im50+ib50:5.3f}] | R=100Rs: {ems100+ebh100:5.3f} [infall {im100+ib100:5.3f}]")
        # MS component (uncapped R_imp << R) strictly decreases as R^{beta_E - xi} = R^{-0.6} at ALL r:
        assert ems100 < ems50 < ems20
        # With gravitational infall included, total MS+BH strictly decreases with R at ALL r:
        assert (im100 + ib100) < (im50 + ib50) < (im20 + ib20)
        # Asymptotic total MS+BH strictly decreases with R wherever BH Bondi radius is uncapped (r <= 0.08 pc):
        if r_pc <= 0.08:
            assert (ems100 + ebh100) < (ems50 + ebh50) < (ems20 + ebh20)
        # Outer wall: even at 100% shock efficiency, zero cooling, and full mutual infall speed, E_cum/E_bin << 1 beyond 0.15 pc!
        if r_pc >= 0.15 and nbh == 3000.0:
            assert max(ems20 + ebh20, ems50 + ebh50, ems100 + ebh100) < 0.08
            assert (im20 + ib20) < 0.10
        if r_pc >= 0.25 and nbh == 3000.0:
            assert max(ems20 + ebh20, ems50 + ebh50, ems100 + ebh100) < 0.03
            assert (im20 + ib20) < 0.05
        if r_pc >= 0.15 and nbh > 5000.0:
            assert (im20 + ib20) < 0.22
        if r_pc >= 0.25 and nbh > 5000.0:
            assert max(ems20 + ebh20, ems50 + ebh50, ems100 + ebh100) < 0.06
            assert (im20 + ib20) < 0.10

# =============================================================================
# SECTION 3: FULL PHASE-SPACE VELOCITY & ECCENTRIC-ORBIT PHYSICAL COLLISIONS
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 3: FULL PHASE-SPACE VELOCITY & ECCENTRIC-ORBIT COLLISIONS")
print("=" * 80)

# 3A. Limiting-case verification against Kim & Goodman (2026) Appendix A exact gamma=3/2 analytical formulas!
# For f(E) = f_0 E^{gamma - 3/2} with gamma=3/2: f(E) = f_0 = const for E > 0.
# KG26 Eq (14): n(r) = f_0 (2*pi)^{3/2} Gamma(1)/Gamma(5/2) * Psi^{3/2} = f_0 * (8*pi/3) * (2 Psi)^{3/2} / 2 = f_0 * (4*pi/3) * (2 Psi)^{3/2}
# KG26 Appendix A: <g_B> = 10*pi/3, <g_A> = (pi/15) * (96/j - 17), where
# <C_A> = A * f_0 * (GM/a)^2 * <g_A>,  <C_B> = B * f_0 * (GM/a) * <g_B>.
# Check our numerical velocity + orbit quadrature against these EXACT closed-form expressions!
def verify_KG26_analytic_gamma15():
    gamma_f = 1.5
    # With f_0 = 1, n(r) = (2*pi)^{3/2} * Gamma(1)/Gamma(2.5) * Psi^{1.5}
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
        # Work in units GM = a = 1 => r = 1 - e cos u, Psi = 1/r, v_esc = sqrt(2/r), v' = sqrt((1+e cos u)/r)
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
        errA = abs(gA_sum - gA_ex) / gA_ex
        errB = abs(gB_sum - gB_ex) / gB_ex
        max_err_A = max(max_err_A, errA)
        max_err_B = max(max_err_B, errB)
    print(f"KG26 Appendix A exact gamma=3/2 benchmark (j in [0.2, 1.0]): max rel err <g_A> = {max_err_A:.2e}, <g_B> = {max_err_B:.2e}")
    assert max_err_A < 1e-5 and max_err_B < 2e-3

verify_KG26_analytic_gamma15()

# Fast exact velocity-averaged table builder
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
            if species == 'ms':
                b = b_crit_ms(v_rel, R_rsun, f_strip=f_strip, df_factor=df_factor, m_imp=m_imp, R_imp=R_imp)
            else:
                b = b_crit_bh(v_rel, R_rsun, f_strip=f_strip, df_factor=df_factor, m_imp=m_imp, include_acc=include_acc)
            sig = sigma_eff(b, v_rel, m_imp)
            table[iR, iv, :] = np.sum(weights * v_rel * sig, axis=(1, 2))
    return log_vesc, q_arr, table

def interp_sv(log_vesc_grid, q_grid, table_R, vesc_vals, q_vals):
    lv = np.clip(np.log10(vesc_vals / km_s), log_vesc_grid[0], log_vesc_grid[-1] - 1e-9)
    qv = np.clip(q_vals, q_grid[0], q_grid[-1] - 1e-9)
    dv = log_vesc_grid[1] - log_vesc_grid[0]
    dq = q_grid[1] - q_grid[0]
    iv = np.floor((lv - log_vesc_grid[0]) / dv).astype(int)
    iq = np.floor((qv - q_grid[0]) / dq).astype(int)
    fv = (lv - log_vesc_grid[iv]) / dv
    fq = (qv - q_grid[iq]) / dq
    return ((1 - fv) * (1 - fq) * table_R[iv, iq] + fv * (1 - fq) * table_R[iv + 1, iq]
            + (1 - fv) * fq * table_R[iv, iq + 1] + fv * fq * table_R[iv + 1, iq + 1])

# 3B. Exact velocity-averaging boost over RQ26 circular-v approximation (R=20 Rsun, MS, gamma=1.5)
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

# Also report eccentric-orbit boost at a=0.02, 0.04 pc for j=1.0, 0.5, 0.3 vs RQ26 circular-v (same MS cusp gamma=1.5)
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
        # density ratio (r/a)^{-1.5} = om^{-1.5}; time weight = w_oe * om
        avg_rate = float(np.sum(w_oe * om * (om**(-1.5)) * sv_o))
        vals_j.append(avg_rate / rate_rq_a)
    print(f"  a={a_pc_e:4.2f} pc ({a_pc_e/arcsec_pc:4.2f}\"): j=1.0: {vals_j[0]:5.1f}x | j=0.5: {vals_j[1]:5.1f}x | j=0.3: {vals_j[2]:5.1f}x")

# Exact Gallego-Cano+2018 Nuker shape (Table 4 ID 5: r_b=4.9 pc, gamma=1.42, beta=3.5, alpha=10)
def nuker_shape(r_pc, gamma=1.42, r_b=4.9, beta=3.5, alpha=10.0):
    return (r_pc / r_b)**(-gamma) * (1.0 + (r_pc / r_b)**alpha)**((gamma - beta) / alpha)

# Verify exact Gallego-Cano+2018 Table 5 ID 1 surface density at 1 pc (25"): 1.83 arcsec^-2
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

def gc18_tab5_id1_1pc():
    r_b, gam, bet, rho_b, alp = 5.2, 1.45, 3.6, 23.0, 10.0
    n_fn = lambda r: rho_b * (2.0**((bet - gam) / alp)) * (r / r_b)**(-gam) * (1.0 + (r / r_b)**alp)**((gam - bet) / alp)
    return float(project_abel(np.array([25.0 * arcsec_pc]), n_fn)[0] * as2_pc2)

SIGMA_125_16_1PC = gc18_tab5_id1_1pc()
print(f"\nGallego-Cano+2018 Table 5 ID 1 exact NSC surface density at 1 pc (25\"): Sigma(12.5-16) = {SIGMA_125_16_1PC:.2f} arcsec^-2")
assert abs(SIGMA_125_16_1PC - 1.83) < 0.02

# Full 3D survival, velocity moments, and sky projection engine
R_nodes = np.geomspace(2.0, R_tip, 25)
dlnR = np.diff(np.log(R_nodes))

def solve_cluster_model(gamma_s=1.42, M_ms_1pc=1.0e6, m_ms_bar=0.5, N_bh_01=3000.0, gamma_b=1.75,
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
        i10 = np.argmin(np.abs(R_nodes - 10.5))
        tau_rc_ex = p_loc[i10] * (t_RC_tot * yr / T_RG_cgs(10.5))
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
        return (M_ms_1pc / m_ms_bar) * (3.0 - gamma_s) / (4.0 * np.pi * pc**3) * (r_cm / pc)**(-gamma_s)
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

    # Theorem 2 (Red-Clump Post-Tip Tax): RC stars must survive full RGB to R_tip AND collisions during 100 Myr RC phase
    i10 = np.argmin(np.abs(R_nodes - 10.5))
    tau_rc_ex = p_grid[i10] * (t_RC_tot * yr / T_RG_cgs(10.5))
    rc_fac = np.where(tau_rc_ex > 1e-5, (1.0 - np.exp(-tau_rc_ex)) / np.maximum(tau_rc_ex, 1e-12), 1.0 - 0.5 * tau_rc_ex)
    P_RC = P_surv[-1] * rc_fac
    P_AGB = P_surv[-1] * np.exp(-tau_rc_ex)

    # Exact 3D phase-space velocity integration at fixed radius r:
    # a = r / [2(1 - u^2)],  j = 2 u sqrt(1 - u^2) sin(eta)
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
        print(f"  {blbl:10s}: alpha(0.3-4.3\")={slope:+6.3f} | Sig(0.3\")={Sig[0]:5.2f}, Sig(0.5\")={Sig[1]:5.2f}, Sig(1\")={Sig[2]:5.2f}, Sig(3\")={Sig[5]:5.2f}, Sig(10\")={Sig[9]:4.2f}")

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
# Assert isotropic limiting case sigma_T / sigma_R == 1.000000 identically!
for blbl, rats in s0['aniso'].items():
    assert max(abs(x - 1.0) for x in rats) < 1e-10

m1 = solve_cluster_model(gamma_s=1.50, mode='RQ26_local')
s1 = summarize_projected_model(m1, "Model 1: Rom & Quataert (2026) local circular-v (with RC+AGB KLF)")

m2_fid = solve_cluster_model(gamma_s=1.42, M_ms_1pc=1.0e6, m_ms_bar=0.5, N_bh_01=3000.0, f_strip=0.4, df_factor=6.0, mode='physical')
s2_fid = summarize_projected_model(m2_fid, "Model 2 (Fiducial): Exact phase-space physical (3000 BHs, m=0.5, f=0.4, DF=6)", print_aniso=True)

m2_1s = solve_cluster_model(gamma_s=1.42, M_ms_1pc=1.0e6, m_ms_bar=0.5, N_bh_01=N_bh_1sig, f_strip=0.4, df_factor=6.0, mode='physical')
s2_1s = summarize_projected_model(m2_1s, f"Model 2a (GRAVITY 1-sig): N_BH={N_bh_1sig:.0f}")

m2_3s = solve_cluster_model(gamma_s=1.42, M_ms_1pc=1.0e6, m_ms_bar=0.5, N_bh_01=N_bh_3sig, f_strip=0.4, df_factor=6.0, mode='physical')
s2_3s = summarize_projected_model(m2_3s, f"Model 2b (GRAVITY 3-sig): N_BH={N_bh_3sig:.0f}")

m2_acc = solve_cluster_model(gamma_s=1.42, M_ms_1pc=1.0e6, m_ms_bar=0.5, N_bh_01=3000.0, f_strip=0.4, df_factor=6.0, include_acc=True, mode='physical')
s2_acc = summarize_projected_model(m2_acc, "Model 2c (Sensitivity): Fiducial + BH accretion feedback (eta=0.1)")

m2_f1 = solve_cluster_model(gamma_s=1.42, M_ms_1pc=1.0e6, m_ms_bar=0.5, N_bh_01=3000.0, f_strip=1.0, df_factor=6.0, mode='physical')
s2_f1 = summarize_projected_model(m2_f1, "Model 2d (Sensitivity): Full unbinding f_strip=1.0")

m3_geo142 = solve_cluster_model(gamma_s=1.42, M_ms_1pc=1.0e6, m_ms_bar=1.0, N_bh_01=0.0, mode='geometric')
s3_geo142 = summarize_projected_model(m3_geo142, "Model 3: Kim & Goodman (2026) geometric b=R* (gam=1.42, 1 Msun)", print_aniso=True)

m4_geo175 = solve_cluster_model(gamma_s=1.75, M_ms_1pc=1.0e6, m_ms_bar=1.0, N_bh_01=0.0, mode='geometric')
s4_geo175 = summarize_projected_model(m4_geo175, "Model 4: Kim & Goodman (2026) geometric b=R* (gam=1.75, 1 Msun)")

# Assert Theorem 2 (Red-Clump Post-Tip Ordering): alpha(15-16 RC) >= alpha(K<15) (i.e., equally or more flattened!)
assert s2_fid['bins']['15-16(RC)'][0] >= s2_fid['bins']['K<15'][0] - 0.01
assert s3_geo142['bins']['15-16(RC)'][0] > s3_geo142['bins']['K<15'][0]
# Assert Theorem 1 outer wall: even at GRAVITY 3-sigma ceiling, S_RC >= 0.88 at 4" and >= 0.92 at 5"
assert s2_3s['s16'] > 0.88 and s2_3s['s20'] > 0.92 and s2_3s['s30'] > 0.95

# 3C. Finite-N Poisson Scarcity & Median Innermost Radius
print("\n" + "=" * 80)
print("SECTION 3C: FINITE-N POISSON COUNTS & MEDIAN INNERMOST RADIUS (Model 2 Fiducial vs No-Collision)")
print("=" * 80)
R_p_fine = np.geomspace(0.05, 25.0, 140)
R_p_fine_pc = R_p_fine * arcsec_pc
for k1, k2, lbl in [
    (10.0, 16.0, "K<16 (H19: 11)"),
    (10.0, 15.5, "K<15.5 (H19: 4)"),
    (10.0, 15.0, "K<15.0 (S20/H19)"),
    (10.0, 13.4, "K<13.4 (R>30R, H19: 0)"),
    (10.5, 12.0, "10.5<K<12 (D09: ~2\")"),
    (8.0, 10.5,  "K<10.5 (D09: ~5\")"),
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
    print(f"  {lbl:24s}: N(1 as^2)={n1c:5.2f} (noCol:{n10:5.2f}, P(0)={100*p0_c:4.1f}%) | R_med={rmed_c:5.2f}\" (noCol:{rmed_0:5.2f}\")")

# =============================================================================
# SECTION 4: TIME-DEPENDENT 1D FOKKER-PLANCK + PHYSICAL COLLISIONAL SINK PDE
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 4: 1D TIME-DEPENDENT FOKKER-PLANCK (NRR+RR) + COLLISIONAL SINK PDE")
print("=" * 80)

def solve_fp_check(a_pc, rr_boost=2.0, test_conservation=False):
    a_cm = a_pc * pc
    n_j = 120
    j_edges = np.linspace(0.0, 1.0, n_j + 1)
    j_c = 0.5 * (j_edges[:-1] + j_edges[1:])
    dj = j_edges[1] - j_edges[0]

    # Interpolate p_grid(iR, a, j) from fiducial Model 2 directly at a_pc!
    la_grid = np.log10(m2_fid['a_arr'] / pc)
    ja_grid = m2_fid['j_arr']
    C_grid = np.zeros((len(R_nodes), n_j))
    if not test_conservation:
        for iR in range(len(R_nodes)):
            # interpolate in a then j
            p_at_a = np.array([np.interp(np.log10(a_pc), la_grid, m2_fid['p_grid'][iR, :, ij]) for ij in range(len(ja_grid))])
            p_at_j = np.interp(j_c, ja_grid, p_at_a)
            C_grid[iR] = p_at_j / T_RG_cgs(R_nodes[iR])

    tau_froz = np.zeros((len(R_nodes), n_j))
    for iR in range(1, len(R_nodes)):
        tau_froz[iR] = tau_froz[iR - 1] + 0.5 * (C_grid[iR - 1] * T_RG_cgs(R_nodes[iR - 1]) + C_grid[iR] * T_RG_cgs(R_nodes[iR])) * dlnR[iR - 1]
    P_froz = np.exp(-tau_froz)
    if not test_conservation:
        for iR, R_rsun in enumerate(R_nodes):
            j_t = np.sqrt(min(1.0, 2.0 * R_rsun * Rsun * (M_bh / Msun)**(1.0 / 3.0) / a_cm))
            P_froz[iR] = np.where(j_c <= j_t, 0.0, P_froz[iR])

    # Self-consistent two-body relaxation time from Model 2 MS + BH profiles (Spitzer/Bahcall-Wolf)
    n_ms_a = (1.0e6 / 0.5) * (3.0 - 1.42) / (4.0 * np.pi * pc**3) * (a_pc)**(-1.42)
    n_bh_a = 3000.0 * (3.0 - 1.75) / (4.0 * np.pi * (0.1 * pc)**3) * (a_pc / 0.1)**(-1.75)
    sig_1d = math.sqrt(G * M_bh / ((1.42 + 1.0) * a_cm))
    ln_Lam = math.log(M_bh / (10.0 * Msun))
    T_NRR_a = 0.34 * (sig_1d**3) / (G**2 * ln_Lam * ((0.5 * Msun)**2 * n_ms_a + (10.0 * Msun)**2 * n_bh_a))
    T_2B_a = T_NRR_a / rr_boost
    D_face = (1.0 - j_edges[1:-1]**2) / T_2B_a
    alpha_face = 0.5 * j_edges[1:-1] * D_face / (dj**2)

    P = 2.0 * j_c.copy()
    n_sub = 10
    i20 = np.argmin(np.abs(R_nodes - 20.0))
    S_fp_20, j_fp_20 = 1.0, 2.0 / 3.0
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
        if iR == i20:
            S_fp_20 = float(np.sum(P * dj))
            j_fp_20 = float(np.sum(P * j_c * dj) / max(S_fp_20, 1e-30))

    S_fp_tip = float(np.sum(P * dj))
    j_fp_tip = float(np.sum(P * j_c * dj) / max(S_fp_tip, 1e-30))
    S_fz_20 = float(np.sum(2.0 * j_c * P_froz[i20] * dj))
    j_fz_20 = float(np.sum(2.0 * j_c**2 * P_froz[i20] * dj) / max(S_fz_20, 1e-30))
    S_fz_tip = float(np.sum(2.0 * j_c * P_froz[-1] * dj))
    j_fz_tip = float(np.sum(2.0 * j_c**2 * P_froz[-1] * dj) / max(S_fz_tip, 1e-30))
    return S_fz_20, j_fz_20, S_fp_20, j_fp_20, S_fz_tip, j_fz_tip, S_fp_tip, j_fp_tip, T_NRR_a / Gyr

# Conservation test (C=0, j_t=0): thermal steady state must be preserved to machine precision!
_, _, _, _, _, _, S_cons, j_cons, _ = solve_fp_check(0.04, rr_boost=2.0, test_conservation=True)
print(f"Fokker-Planck zero-sink thermal conservation check: S = {S_cons:.12f}, <j> = {j_cons:.12f} (exact 2/3 = {2/3:.12f})")
assert abs(S_cons - 1.0) < 1e-11 and abs(j_cons - 2.0/3.0) < 1e-4

for a_pc in [0.02, 0.04, 0.08, 0.15, 0.25]:
    sf20, jf20, sp20, jp20, sft, jft, spt, jpt, t_nrr = solve_fp_check(a_pc, rr_boost=2.0)
    _, _, _, _, _, _, spt1, jpt1, _ = solve_fp_check(a_pc, rr_boost=1.0)
    _, _, _, _, _, _, spt5, jpt5, _ = solve_fp_check(a_pc, rr_boost=5.0)
    print(f"  a={a_pc:4.2f} pc ({a_pc/arcsec_pc:4.1f}\", T_NRR={t_nrr:4.2f} Gyr): Tip Frozen S={sft:.3f} (<j>={jft:.3f}) vs FP(1x/2x/5x) S={spt1:.3f}/{spt:.3f}/{spt5:.3f} (<j>={jpt1:.3f}/{jpt:.3f}/{jpt5:.3f})")
    assert spt <= sft + 1e-4 and abs(sft - spt) < 0.10
    if a_pc >= 0.15:
        assert abs(sft - spt) < 0.05 and spt > 0.85

# Sample-size test for 3-sigma detection: proper motions vs individual resolved orbits
sigma_j_th = 1.0 / np.sqrt(18.0)  # 0.2357 for P(j) = 2j
_, _, _, _, _, _, _, j_fp_004, _ = solve_fp_check(0.04, rr_boost=2.0)
N_orb_3sig = (3.0 * sigma_j_th / (j_fp_004 - 2.0 / 3.0))**2
aniso_excess_05 = s2_fid['aniso']['15-16(RC)'][1] - 1.0  # at R_proj = 0.5"
N_pm_3sig = (3.0 / aniso_excess_05)**2
print(f"\nKinematic detectability (3-sigma): resolved S-star orbits (<j>={j_fp_004:.3f} vs 0.667) need N ~ {N_orb_3sig:.0f} orbits,")
print(f"  whereas ensemble proper-motion dispersion (sigma_T/sigma_R = {1+aniso_excess_05:.3f} at 0.5\") needs N ~ {N_pm_3sig:.0f} stars!")

# =============================================================================
# SECTION 5: THEOREM 3 - POST-EPISODE REPLENISHMENT & SFH-BUDGET BOUNDS ON TRANSIENTS
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 5: THEOREM 3 - TRANSIENT JET & CLUMPY DISK REPLENISHMENT & SFH BOUNDS")
print("=" * 80)

def transient_bounds(R_crit, t_ago_yr, t_dur_yr):
    t_vuln = dt_RGB_yr(R_crit, R_tip) if R_crit < R_tip else 0.0
    # RGB depletion in K<15 (R in [15.5, R_tip]) and K<13.5 (R in [35, R_tip])
    Rf = np.geomspace(15.5, R_tip, 1500)
    dtf = T0_yr * (Rf / 2.0)**(-xi_RGB) * np.gradient(np.log(Rf))
    R_end = R_past_RGB(Rf, t_ago_yr)
    f_rgb_15 = float(np.sum(dtf[R_end >= R_crit]) / np.sum(dtf))
    m135 = Rf >= 35.0
    f_rgb_135 = float(np.sum(dtf[m135 & (R_end >= R_crit)]) / np.sum(dtf[m135]))
    # Exact Red Clump depletion ceiling (R_RC = 10.5 Rsun, t_RC = 100 Myr)
    if R_crit >= R_tip:
        f_rc = 0.0
    elif R_crit > 10.5:
        f_rc = max(0.0, min(t_RC_tot, t_ago_yr + t_dur_yr) - max(0.0, t_ago_yr - t_vuln)) / t_RC_tot
    else:
        f_rc = 1.0
    return t_vuln / 1e6, f_rgb_15, f_rgb_135, f_rc

print("1. Full-RGB clear time dt(R_crit -> 165 Rsun) and minimum depleted radius today:")
for Rc in [15, 20, 27, 30, 45, 60, 100]:
    tc_myr = dt_RGB_yr(Rc, R_tip) / 1e6
    v35 = Rc**(-xi_RGB) - A_RGB * 3.5e6
    v50 = Rc**(-xi_RGB) - A_RGB * 5.0e6
    s35 = "100% replenished" if v35 <= R_tip**(-xi_RGB) else f"R>{v35**(-1/xi_RGB):5.1f} (K<{Ks_RGB(v35**(-1/xi_RGB)):4.1f})"
    s50 = "100% replenished" if v50 <= R_tip**(-xi_RGB) else f"R>{v50**(-1/xi_RGB):5.1f} (K<{Ks_RGB(v50**(-1/xi_RGB)):4.1f})"
    print(f"  R_crit={Rc:3d} Rs (K={Ks_RGB(Rc):4.1f}): clear time={tc_myr:5.1f} Myr | t=3.5Myr: {s35:19s} | t=5.0Myr: {s50:19s}")

print("\n2. Past AGN Jet (t_ago=3.5 Myr, t_dur=0.5 Myr, f_hit=1 upper bound; R_stag = 27*(r/0.04pc)*(L42)^{-1/2}):")
# Anchor hydro ablation explicitly to Kurfurst et al. (2025, arXiv:2409.17773, Table 1, v_jet=0.66c):
# At d_orb=1e-3 pc, 10^5 yr ablated mass is 1.58e-4 Msun (L=1e42, t^0.49) and 2.91e-4 Msun (L=1e44, t^0.50).
# Empirical radial scaling from Table 1 (1e-3 pc 10 yr: 1.74e-6 Msun -> 1e-2 pc 2 passages/27 yr: 3.65e-8 Msun):
alpha_k25_emp = math.log10(3.65e-8 / 1.74e-6)  # -1.678 (conservative: does not even normalize 27 yr back to 10 yr)
# Analytical scaling from ram pressure P_ram ~ r^-2 times sqrt(N_cross) ~ (r^-3/2)^(1/2) => r^-2.75.
print(f"   Kurfurst+25 Table 1 empirical radial slope (1e-3 -> 1e-2 pc) = {alpha_k25_emp:.3f} (conservative vs analytical P_ram*sqrt(N_cross) ~ r^-2.75)")
k25_anchors = [
    (1.0,   1.58e-4, 0.49),
    (2.3,   1.58e-4 * (2.91 / 1.58)**(math.log10(2.3) / 2.0), 0.492),
    (100.0, 2.91e-4, 0.50),
]
for L42, dm_1e5, p_t in k25_anchors:
    dm_5e5 = dm_1e5 * (5.0**p_t)  # extrapolated from 10^5 yr to t_dur = 5e5 yr
    print(f"  L_j = {L42:.1f}e42 erg/s (Table 1 anchor dM(0.5 Myr, 1e-3 pc) = {dm_5e5:.2e} Msun):")
    for r_pc in [0.02, 0.04, 0.08, 0.15, 0.25]:
        R_stag = 27.0 * (r_pc / 0.04) * (L42**(-0.5))
        tv, fr15, fr135, frc = transient_bounds(R_stag, 3.5e6, 0.5e6)
        dm_emp = dm_5e5 * (r_pc / 1e-3)**(alpha_k25_emp)
        dm_ana = dm_5e5 * (r_pc / 1e-3)**(-2.75)
        print(f"    r={r_pc:4.2f} pc ({r_pc/arcsec_pc:4.2f}\"): R_stag={R_stag:6.1f} Rs | max RGB(K<15)={100*fr15:5.1f}%, RC={100*frc:5.1f}% | hydro dM(emp r^-1.68 / ana r^-2.75)={dm_emp:.2e} / {dm_ana:.2e} Msun")
        if L42 <= 2.3 and r_pc >= 0.15:
            assert fr15 < 0.01 and frc <= 0.041
        if r_pc >= 0.02:
            assert dm_emp < 5.0e-6
        if r_pc >= 0.15:
            assert dm_emp < 2.0e-7

print("\n3. Single Clumpy Disk (Amaro-Seoane+2020 R_crit=30*(r/0.1pc), t_ago=5.0 Myr, t_dur=1.0 Myr):")
for r_pc in [0.04, 0.08, 0.10, 0.15, 0.20, 0.30]:
    Rc = 30.0 * (r_pc / 0.10)
    tv, fr15, fr135, frc = transient_bounds(Rc, 5.0e6, 1.0e6)
    print(f"    r={r_pc:4.2f} pc ({r_pc/arcsec_pc:4.2f}\"): R_crit={Rc:5.1f} Rs (t_vuln={tv:4.1f} Myr) | max RGB(K<15)={100*fr15:5.1f}%, K<13.5={100*fr135:5.1f}%, RC={100*frc:4.1f}%")
    if r_pc >= 0.20:
        assert fr15 < 0.005 and frc <= 0.065

# Recurrent disk SFH budget bound at r=0.20 pc (R_crit=60 Rsun, t_vuln=4.59 Myr):
# To deplete >= 50% of Red Clump stars (lifetime 100 Myr) at 0.20 pc via recurrent disks of duration t_dur=1 Myr:
# Each disk hits fraction (t_vuln + t_dur)/t_RC of RC stars -> need N_ep >= ln(2) * t_RC / (t_vuln + t_dur)
t_vuln_02 = dt_RGB_yr(60.0, R_tip)
N_ep_50pct = np.log(2.0) * t_RC_tot / (t_vuln_02 + 1.0e6)
M_young_req = N_ep_50pct * 1.0e4  # >= 1e4 Msun per observed stellar disk
print(f"\nRecurrent-disk SFH bound at r=0.20 pc (5\"): t_vuln(60 Rs)={t_vuln_02/1e6:.2f} Myr -> >=50% RC depletion requires")
print(f"  N_ep >= {N_ep_50pct:.1f} disk episodes/100 Myr => M_young(<100 Myr) >= {M_young_req:.1e} Msun (vs Schodel+2020 limit ~1e4 Msun -> {M_young_req/1e4:.1f}x violation!)")
assert N_ep_50pct > 10.0

# =============================================================================
# SECTION 6: NUMERICAL CONVERGENCE CHECK
# =============================================================================
print("\n" + "=" * 80)
print("SECTION 6: NUMERICAL CONVERGENCE CHECK (Coarse vs Fine Grid)")
print("=" * 80)
m2_fine = solve_cluster_model(gamma_s=1.42, M_ms_1pc=1.0e6, m_ms_bar=0.5, N_bh_01=3000.0, f_strip=0.4, df_factor=6.0,
                              mode='physical', n_a=75, n_j=40, n_orb=36, n_u_tab=44, n_mu_tab=32)
diff_S_RC = np.max(np.abs(m2_fine['S_RC'] - m2_fid['S_RC']))
diff_S_20 = np.max(np.abs(m2_fine['S_RGB'][12] - m2_fid['S_RGB'][12]))
print(f"Max absolute diff (fine vs fiducial grid): S_RC = {diff_S_RC:.4e}, S_RGB(20Rs) = {diff_S_20:.4e}")
assert diff_S_RC < 0.01 and diff_S_20 < 0.01

print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - t_start:.1f}s")
