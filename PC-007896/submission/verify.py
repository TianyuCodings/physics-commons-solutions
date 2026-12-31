#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-007896 (PC-7896):
Temperature, total random ion energy, tens-of-keV ion tail, and magnetic-to-ion
heating fraction f_i in hot coronal solar flare sources.

Uses only Python standard library, numpy, and scipy. No network access. Runtime < 15 s.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq, minimize_scalar
from scipy.special import gammainc, gammaincc, betainc

t_start = time.time()

# =============================================================================
# CODATA SI PHYSICAL CONSTANTS & ATOMIC DATA
# =============================================================================
kB = 1.380649e-23        # J / K
e_chg = 1.602176634e-19  # C
eps0 = 8.8541878128e-12  # F / m
mu0 = 4.0 * np.pi * 1e-7 # N / A^2
m_p = 1.67262192369e-27  # kg
m_e = 9.1093837015e-31   # kg
m_u = 1.66053906660e-27  # kg
c_light = 299792458.0    # m / s

keV_J = 1.0e3 * e_chg
keV_to_K = keV_J / kB
MK_to_keV = 1.0e6 / keV_to_K

# Exact Spitzer equilibration prefactor in Russell et al. (2025) Eq. (7)
COEFF_SPITZER = e_chg**4 / (3.0 * np.sqrt(2.0) * np.pi**1.5 * eps0**2 * kB**1.5)
assert abs(COEFF_SPITZER - 6.935186e-21) / 6.935186e-21 < 1e-5

# Coronal elemental abundances (H = 12 dex):
# Russell et al. (2025) Appendix A: A(He)=11.09, A(S)=6.90, A(Ca)=6.77, A(Fe)=7.91
# Standard solar photospheric He abundance: A(He)=10.93 -> f_He=0.08511
F_HE_PHOTO   = 10.0**(10.93 - 12.0)   # 0.08511
F_HE_RUSSELL = 10.0**(11.09 - 12.0)   # 0.12303
F_S_RUSSELL  = 10.0**(6.90 - 12.0)
F_CA_RUSSELL = 10.0**(6.77 - 12.0)
F_FE_RUSSELL = 10.0**(7.91 - 12.0)

# Atomic masses in units of m_p (standard atomic weights)
A_HE = 4.0026 * m_u / m_p
A_S  = 32.06  * m_u / m_p
A_CA = 40.078 * m_u / m_p
A_FE = 55.845 * m_u / m_p

print("PC-007896 VERIFICATION SUITE (REVISED)")
print("=" * 78)
print(f"Spitzer coeff = {COEFF_SPITZER:.6e} SI (Russell+25: 6.935e-21)")
print(f"1 keV = {keV_to_K/1e6:.4f} MK | 1 MK = {MK_to_keV:.5f} keV | (m_p/m_e)^(1/4) = {(m_p/m_e)**0.25:.4f}")

# =============================================================================
# SECTION 1: REPRODUCTION OF RUSSELL ET AL. (2025, arXiv:2509.01237) TABLE 1
# =============================================================================
print("\n[1] Verifying Russell et al. (2025, arXiv:2509.01237) Table 1...")

def coulomb_log_russell(i, j, m, Z, n, T):
    """Russell et al. (2025) Appendix A Eqs. (A1)-(A2) in SI units."""
    if i == 0 or j == 0:
        ie = 0
        ii = j if i == 0 else i
        Te = T[ie]
        ne = n[ie]
        Zi = abs(Z[ii])
        if Te > 1.2e5 * Zi**2:
            return 21.5 - np.log(ne**0.5 * Te**(-1.0))
        return 15.9 - np.log(ne**0.5 * Zi * Te**(-1.5))
    Zi, Zj = abs(Z[i]), abs(Z[j])
    mi, mj = m[i], m[j]
    Ti, Tj = T[i], T[j]
    ni, nj = n[i], n[j]
    arg = (Zi * Zj * (mi + mj) / (mj * Ti + mi * Tj)) * np.sqrt(ni * Zi**2 / Ti + nj * Zj**2 / Tj)
    return 15.9 - np.log(arg)

def spitzer_rates(m, Z, n, T):
    N = len(m)
    nu = np.zeros((N, N))
    for i in range(N):
        for j in range(N):
            if i == j:
                continue
            lam = coulomb_log_russell(i, j, m, Z, n, T)
            nu[i, j] = (
                COEFF_SPITZER
                * (m[i] * m[j])**0.5
                * (Z[i]**2 * Z[j]**2)
                * lam
                / (m[j] * T[i] + m[i] * T[j])**1.5
                * n[j]
            )
    return nu

sp_r25 = [
    ("e",     m_e,      -1.0, 1.0),
    ("p",     m_p,       1.0, 1.0),
    ("HeIII", 4.0*m_u,   2.0, F_HE_RUSSELL),
    ("SXV",   32.0*m_u, 14.0, F_S_RUSSELL),
    ("CaXIX", 40.0*m_u, 18.0, F_CA_RUSSELL),
    ("FeXXI", 56.0*m_u, 20.0, F_FE_RUSSELL),
]
zsum_r25 = sum(abs(s[2]) * s[3] for s in sp_r25[1:])
m_r25 = np.array([s[1] for s in sp_r25])
Z_r25 = np.array([s[2] for s in sp_r25])
n_r25 = 1.0e16 * np.array([zsum_r25] + [s[3] for s in sp_r25[1:]]) / zsum_r25
T_r25 = np.array([15e6, 60e6, 60e6, 60e6, 60e6, 60e6])
nu_r25 = spitzer_rates(m_r25, Z_r25, n_r25, T_r25)

tab1_pub = np.array([
    [0.0,   0.011, 1.3e-3, 5.3e-7, 5.1e-7, 6.2e-6],
    [0.013, 0.0,   6.1e-3, 3.0e-6, 2.9e-6, 3.6e-5],
    [0.013, 0.050, 0.0,    2.1e-5, 2.1e-5, 2.6e-4],
    [0.082, 0.38,  0.32,   0.0,    1.4e-3, 0.020 ],
    [0.11,  0.50,  0.43,   1.9e-3, 0.0,    0.032 ],
    [0.094, 0.44,  0.39,   1.9e-3, 2.3e-3, 0.0   ],
])
max_rel_diff = 0.0
for i in range(6):
    for j in range(6):
        if i == j:
            continue
        assert abs(n_r25[i]*nu_r25[i,j] - n_r25[j]*nu_r25[j,i]) / (n_r25[i]*nu_r25[i,j]) < 1e-14
        rel = abs(nu_r25[i, j] - tab1_pub[i, j]) / tab1_pub[i, j]
        max_rel_diff = max(max_rel_diff, rel)
assert max_rel_diff < 0.035, f"Table 1 mismatch: {max_rel_diff}"
print(f"  PASS: All 30 Table 1 rates reproduced within {100*max_rel_diff:.2f}% (2-sig-fig rounding); exact energy-symmetry < 1e-14.")

VA_ex = 2000e3
dTe_ex = 0.02 * m_p * VA_ex**2 / kB / 1e6
dTp_ex = 0.13 * m_p * VA_ex**2 / kB / 1e6
assert abs(dTe_ex - 9.69) < 0.15 and abs(dTp_ex - 62.99) < 1.0
print(f"  PASS: V_A=2000 km/s gives dTe={dTe_ex:.2f} MK, dTp={dTp_ex:.2f} MK (Russell+25 quotes 9.6, 62 MK).")

# =============================================================================
# SECTION 2: THERMODYNAMIC ACCOUNTING, CLOSED-BOX CONVERSION & BOUNDS
# =============================================================================
print("\n[2] Verifying thermodynamic accounting, closed-box conversion & conservation bounds...")

c_p0, c_e0 = 0.13, 0.02
for label, f_He in [("Pure e-p", 0.0), ("Photosph (f_He=0.0851)", F_HE_PHOTO), ("Russell25 (f_He=0.1230)", F_HE_RUSSELL)]:
    mu_m = 1.0 + 4.0 * f_He
    ne_np = 1.0 + 2.0 * f_He
    # Internal thermal energy / inflowing Poynting flux per proton (mu_m m_p V_Ar^2)
    fi_int_eq = 1.5 * (1.0 + f_He) * c_p0 / mu_m
    fi_int_pk = 1.5 * (1.0 + 4.0 * f_He) * c_p0 / mu_m  # exact cancellation = 1.5 * c_p0
    assert abs(fi_int_pk - 1.5 * c_p0) < 1e-14
    # Isotropic enthalpy flux (Gamma = 5/2, Shay+14 Eqs. 4-5)
    RHi_eq = 2.5 * (1.0 + f_He) * c_p0 / mu_m
    RHi_pk = 2.5 * c_p0
    # Uncompressed static ratio u_th,i(n_in) / u_B,r = 2 * f_i,int (NOT a conserved closed-box fraction!)
    fi_uncomp_eq = 2.0 * fi_int_eq
    fi_uncomp_pk = 2.0 * fi_int_pk
    # Electron internal / enthalpy fractions
    fe_int = 1.5 * ne_np * c_e0 / mu_m
    RHe    = 2.5 * ne_np * c_e0 / mu_m
    # True closed-box fraction f_i,closed = Delta U_th,i / Delta E_B,closed
    # With lobe decompression: Delta E_B,closed / E_S,in = 1 - (2/5)*R_H - R_S,out = f_i,int + f_e,int + R_K + R_other
    # Bracket: lower end R_S,out=0 (R_K+R_other = 1 - R_H), upper end R_K=0.50 (R_S,out = 1 - R_H - 0.50)
    PdV_eq = (RHi_eq - fi_int_eq) + (RHe - fe_int)
    PdV_pk = (RHi_pk - fi_int_pk) + (RHe - fe_int)
    fi_cl_min_eq = fi_int_eq / (1.0 - PdV_eq)
    fi_cl_ad_eq  = fi_int_eq / (fi_int_eq + fe_int + 0.50)
    fi_cl_min_pk = fi_int_pk / (1.0 - PdV_pk)
    fi_cl_ad_pk  = fi_int_pk / (fi_int_pk + fe_int + 0.50)
    he_boost = (1.0 + 4.0 * f_He) / (1.0 + f_He)
    print(f"  {label:24s}: mu_m={mu_m:.3f} | f_i,int={100*fi_int_eq:4.1f}%-{100*fi_int_pk:4.1f}% (tot {100*(fi_int_eq+fe_int):4.1f}%-{100*(fi_int_pk+fe_int):4.1f}%) | "
          f"R_Hi={100*RHi_eq:4.1f}%-{100*RHi_pk:4.1f}% (tot {100*(RHi_eq+RHe):4.1f}%-{100*(RHi_pk+RHe):4.1f}%) | "
          f"f_i,closed={100*fi_cl_min_eq:4.1f}%-{100*fi_cl_ad_pk:4.1f}% (uncomp 2*fi={100*fi_uncomp_eq:4.1f}%-{100*fi_uncomp_pk:4.1f}%) | He->p={he_boost:.3f}x")

assert abs(1.5 * (c_p0 + c_e0) - 0.225) < 1e-14
assert abs(2.5 * (c_p0 + c_e0) - 0.375) < 1e-14

# Numerical check of closed-box lobe-decompression identity in finite-box limit V_in, V_out << V_tot:
# Initial E_B0 = u_B0 * V_tot; after flux B0*V_in reconnects into exhaust volume V_out = V_in/chi with
# internal magnetic energy u_B,out * V_out, lobe has flux B0*(V_tot - V_in) in volume (V_tot - V_out):
V_tot = 1.0e6
V_in = 1.0
for chi, ub_ratio in [(1.25, 0.0), (2.0, 0.0), (2.5, 0.0), (5.0, 0.1)]:
    V_out = V_in / chi
    # Exact magnetic energy change in box (units of u_B0 = 1, so E_S,in = 2*V_in):
    E_B0 = V_tot
    E_B_lobe_new = ((V_tot - V_in)**2) / (V_tot - V_out)
    E_B_new = E_B_lobe_new + ub_ratio * V_out
    dE_B_exact = E_B0 - E_B_new
    # Asymptotic control-volume identity: dE_B = (2*V_in - V_out) - ub_ratio*V_out
    # Since P_out = u_B0 - ub_ratio (pressure balance), P_out*V_out + 2*ub_ratio*V_out = (1 + ub_ratio)*V_out
    dE_B_formula = (2.0 * V_in - V_out) - ub_ratio * V_out
    assert abs(dE_B_exact - dE_B_formula) / dE_B_formula < 1e-5

# Verify stagnation test case (R_H = 1, R_K = R_S = 0, chi = 1.25):
# f_int = 3/5 = 60%, f_closed = 0.6 / (1 - 0.4) = 100%, while naive 2*f_int = 120% > 100%!
f_int_stag = 0.60
f_cl_stag = f_int_stag / (1.0 - 0.40)
assert abs(f_cl_stag - 1.0) < 1e-14 and 2.0 * f_int_stag > 1.0

# Conservation-law bounds (gamma = 5/3 isotropic exhaust):
# 1. General steady-state: R_Hi <= 1.0, f_i,int <= 0.60, f_i,closed <= 1.00
# 2. Open Alfvenic exhaust (alpha_out = 1 => R_K = 0.5): R_Hi <= 0.50, f_i,int <= 0.30, f_i,closed <= 3*(1-0.5)/(3+2*0.5) = 0.375
RK_alf = 0.5
fi_closed_alf_bound = 3.0 * (1.0 - RK_alf) / (3.0 + 2.0 * RK_alf)
assert abs(fi_closed_alf_bound - 0.375) < 1e-14
# 3. Single perpendicular gamma=5/3 MHD shock (r <= 4): eta_H <= 1 - 1/16 = 15/16 = 93.75%, eta_int <= 9/16 = 56.25%
assert abs((1.0 - 1.0/16.0) - 0.9375) < 1e-14 and abs(0.6 * 15.0/16.0 - 0.5625) < 1e-14
print(f"  PASS: Pure e-p Eqs. (4)-(5) imply 22.5% internal energy (19.5% p + 3.0% e), 37.5% enthalpy flux, and 22.9%-26.9% closed-box f_i,closed.")
print(f"  PASS: Closed-box lobe-decompression identity verified (<1e-5); naive 2*f_i,int gives 120% at stagnation (unphysical) vs f_closed=100%.")
print(f"  PASS: Conservation-law bounds (isotropic gamma=5/3): open Alfvenic exhaust f_i,int<=30.0%, R_Hi<=50.0%, f_i,closed<=37.5%; general f_i,int<=60.0%; single perp shock eta_H<=93.75%.")

# =============================================================================
# SECTION 3: OIEROSET ET AL. (2024) TABLE 1 — EMPIRICAL SAMPLE DISTRIBUTION
# =============================================================================
print("\n[3] Verifying all 20 MMS magnetotail events (Oieroset et al. 2024, ApJ 971:144 Table 1)...")

# Verbatim Table 1: (id, |Bx,in| [nT], Nin [cm^-3], VAx,in [km/s], beta_i,in, Nout [cm^-3], Ti,in [eV], Ti,out [eV], dTi [eV])
oieroset_tab1 = [
    ( 1, 11.6, 0.051, 1125, 0.80,   0.062, 5289,  5716,   427),
    ( 2, 15.1, 0.040, 1641, 0.39,   0.151, 5588,  4759,  -829),
    ( 3, 20.2, 0.051, 1931, 0.34,   0.066, 6692, 11516,  4823),
    ( 4, 20.0, 0.086, 1488, 0.36,   0.204, 4118,  6623,  2505),
    ( 5, 20.0, 0.086, 1488, 0.36,   0.207, 4118,  5336,  1218),
    ( 6, 21.9, 0.018, 3909, 0.0026, 0.043,  174, 11660, 11486),
    ( 7, 14.9, 0.077, 1172, 0.97,   0.082, 7018,  9620,  2602),
    ( 8, 25.6, 0.042, 2728, 0.013,  0.141,  492, 11741, 11250),
    ( 9, 28.1, 0.058, 2622, 0.032,  0.212, 1076,  8419,  7344),
    (10, 20.9, 0.035, 2493, 0.0057, 0.219,  177,  7556,  7379),
    (11, 32.3, 0.23,  1482, 0.28,   0.598, 3173,  5753,  2580),
    (12, 26.1, 0.32,  1009, 0.71,   0.508, 3795,  4744,   950),
    (13, 30.7, 0.27,  1290, 0.29,   0.570, 2546,  5492,  2946),
    (14, 24.7, 0.042, 2691, 0.048,  0.222, 1718,  8146,  6428),
    (15, 18.9, 0.033, 2285, 0.0055, 0.393,  150,  3444,  3294),
    (16, 17.3, 0.031, 2128, 0.0032, 0.224,   75,  5305,  5229),
    (17, 16.1, 0.18,   834, 0.54,   0.483, 1955,  3364,  1409),
    (18, 16.1, 0.18,   834, 0.54,   0.513, 1955,  3156,  1201),
    (19, 16.5, 0.017, 2773, 0.012,  0.094,  485,  4930,  4445),
    (20, 17.2, 0.010, 3692, 0.0027, 0.108,  191,  4445,  4254),
]

cp_pos, cp_coronal = [], []
for eid, B_nT, Nin, VA, beta, Nout, Ti_in, Ti_out, dTi in oieroset_tab1:
    assert abs((Ti_out - Ti_in) - dTi) <= 1, f"Event {eid} dTi rounding check failed"
    beta_calc = (Nin * 1e6 * Ti_in * e_chg) / ((B_nT * 1e-9)**2 / (2.0 * mu0))
    assert abs(beta_calc - beta) / beta < 0.05, f"Event {eid} beta check failed: {beta_calc} vs {beta}"
    mpVA2_eV = m_p * (VA * 1e3)**2 / e_chg
    cp = dTi / mpVA2_eV
    if cp > 0:
        cp_pos.append(cp)
    if beta < 0.05:
        cp_coronal.append(cp)

assert len(cp_coronal) == 9
cp_cor = np.array(cp_coronal)
cp_med = float(np.median(cp_cor))
fi_med = 1.5 * cp_med
# Implied closed-box fraction at MMS median (with ce=0.02):
fi_med_cl_min = fi_med / (1.0 - (cp_med + 0.02))
fi_med_cl_ad  = fi_med / (fi_med + 0.03 + 0.50)
print(f"  PASS: All 20 events pass dTi (<=1 eV) and beta (<5%, 2-sig-fig Nin rounding) arithmetic checks.")
print(f"  Coronal-regime empirical sample (n=9, beta_i<0.05, V_A=2128-3909 km/s; sample spread, NOT a bound):")
print(f"    c_p      : median={cp_med:.4f}, IQR=[{np.percentile(cp_cor,25):.4f}, {np.percentile(cp_cor,75):.4f}], sample min-max=[{cp_cor.min():.4f}, {cp_cor.max():.4f}]")
print(f"    f_i,int  : median={150*cp_med:.1f}%, IQR=[{150*np.percentile(cp_cor,25):.1f}%, {150*np.percentile(cp_cor,75):.1f}%], sample min-max=[{150*cp_cor.min():.1f}%, {150*cp_cor.max():.1f}%]")
print(f"    R_Hi(5/2): median={250*cp_med:.1f}%, IQR=[{250*np.percentile(cp_cor,25):.1f}%, {250*np.percentile(cp_cor,75):.1f}%], sample min-max=[{250*cp_cor.min():.1f}%, {250*cp_cor.max():.1f}%]")
print(f"    Implied closed-box f_i,closed at median (ce=0.02): {100*fi_med_cl_min:.1f}% (R_S=0) to {100*fi_med_cl_ad:.1f}% (R_K=0.50).")

cp_o24_iso = 0.13 - 1.5 * 1.0 * 0.020 * np.log(2.0)
cp_o24_an2 = 0.13 - 1.5 * 2.0 * 0.020 * np.log(2.0)
cp_o24_an3 = 0.13 - 1.5 * 3.0 * 0.020 * np.log(2.0)
print(f"  Oieroset+24 Eq.(4) analytic c_p (n_d/n_min=2): alpha_par=1 -> {cp_o24_iso:.4f}, alpha_par=2 -> {cp_o24_an2:.4f}, alpha_par=3 -> {cp_o24_an3:.4f} (direct fit: 0.073).")

# =============================================================================
# SECTION 4: GUIDE-FIELD MODEL, COALESCENCE, & STAGE 1+2 SHOCK SENSITIVITY SWEEP
# =============================================================================
print("\n[4] Verifying ZDS19 guide-field curve, Yin+24/Rowan+19, and Stage 1+2 shock 5-parameter sweep...")

bg_thresh = 1.0 / np.sqrt(3.0)
for bg in [bg_thresh, 0.75, 1.0, 1.5, 2.0]:
    sin_th = bg / np.sqrt(1.0 + bg**2)
    f_th_avail = (1.0 - sin_th)**2
    f_vx_avail = 0.5 * (1.0 + sin_th)
    f_vz_avail = 0.5 * (1.0 - sin_th) * (2.0 * sin_th - 1.0)
    assert f_vz_avail >= -1e-14
    assert abs(f_th_avail + f_vx_avail + f_vz_avail - 1.0) < 1e-14
    f_th_S = f_th_avail / (1.0 + sin_th)
    print(f"  ZDS19 b_g={bg:5.3f}: f_i(E_avail)={100*f_th_avail:5.1f}%, f_i(E_S,r)={100*f_th_S:5.1f}% (sum=1.000)")
# Verify large-bg asymptote f_i(E_S,r) ~ 1/(8 bg^4):
bg_big = 100.0
sin_big = bg_big / np.sqrt(1.0 + bg_big**2)
f_big = (1.0 - sin_big)**2 / (1.0 + sin_big)
assert abs(f_big / (1.0 / (8.0 * bg_big**4)) - 1.0) < 1e-3

# Yin, Drake & Swisdak (2024) kglobal Table 3 (E_0 = 1.5 * 0.0625 = 0.09375; delta' = kappa + 0.5)
E0_yin = 1.5 * 0.0625
yin_tab3 = [
    (0.25, 0.581, 0.050 + 0.191, 0.340, 0.202, 3.4),
    (0.50, 0.295, 0.035 + 0.141, 0.119, 0.158, 4.9),
    (0.75, 0.200, 0.051 + 0.104, 0.045, 0.135, 7.7),
]
for bg, Ep, Ep_th, Ep_nt, Ee, delta_p in yin_tab3:
    assert abs((Ep_th + Ep_nt) - Ep) < 1e-12
    dEp, dEp_th, dEe = Ep - E0_yin, Ep_th - E0_yin, Ee - E0_yin
    kap_p = delta_p - 0.5
    print(f"  Yin+24 b_g={bg:.2f}: dEp/(dEp+dEe)={100*dEp/(dEp+dEe):.1f}% (th={100*dEp_th/(dEp+dEe):.1f}%, nt={100*Ep_nt/(dEp+dEe):.1f}%), delta'={delta_p:.1f} (kappa_p={kap_p:.1f})")

def rowan19_qi_irr(bg, beta_i=0.01, Te_Ti=1.0, sigma_w=0.1):
    beta_max = 0.5 / (sigma_w * (1.0 + Te_Ti))
    q_e = 0.5 * (np.tanh(0.33 * bg) - 0.4) * 1.7 * np.tanh((1.0 - beta_i / beta_max)**1.5 / ((0.42 + Te_Ti) * sigma_w**0.3)) + 0.5
    return 1.0 - q_e, q_e

qi0, _ = rowan19_qi_irr(0.0)
qi1, _ = rowan19_qi_irr(1.0)
qi6, _ = rowan19_qi_irr(6.0)
assert abs(qi0 - 0.801) < 0.005 and abs(qi1 - 0.561) < 0.005 and abs(qi6 - 0.077) < 0.005
print(f"  Rowan+19 Eq.(19) (beta_i=0.01, sigma_w=0.1): q_i,irr = {100*qi0:.1f}% (bg=0), {100*qi1:.1f}% (bg=1), {100*qi6:.1f}% (bg=6).")

def solve_perp_mhd_shock(MA1, beta1, gamma=5.0 / 3.0):
    P1 = beta1 / (2.0 * MA1**2)
    Mf1 = 1.0 / np.sqrt(gamma * P1 + 1.0 / MA1**2)
    if Mf1 <= 1.0 + 1e-12:
        return 1.0, Mf1, 0.0, 0.0, 0.0, 1.0
    a_q = 2.0 - gamma
    b_q = (gamma - 1.0) * MA1**2 + gamma * (beta1 + 1.0)
    c_q = -(gamma + 1.0) * MA1**2
    r = -2.0 * c_q / (b_q + np.sqrt(b_q**2 - 4.0 * a_q * c_q))
    P2 = P1 + (1.0 - 1.0 / r) - (r**2 - 1.0) / (2.0 * MA1**2)
    f1 = 0.5 + (gamma / (gamma - 1.0)) * P1 + 1.0 / MA1**2
    f2 = 0.5 / r**2 + (gamma / (gamma - 1.0)) * P2 / r + r / MA1**2
    assert abs(f2 - f1) / f1 < 1e-13 and P2 > P1
    eta_H   = (gamma / (gamma - 1.0)) * (P2 / r - P1) / 0.5
    eta_int = (1.0 / (gamma - 1.0)) * (P2 / r - P1) / 0.5
    eta_B   = (r - 1.0) / MA1**2 / 0.5
    eta_rem = 1.0 / r**2
    assert abs(eta_H + eta_B + eta_rem - 1.0) < 1e-12
    assert r < 4.0 and eta_H < 15.0 / 16.0 and eta_int < 9.0 / 16.0
    return r, Mf1, eta_H, eta_int, eta_B, eta_rem

# Verify shock asymptotic limit r -> 4, eta_H -> 15/16 as M_A1 -> inf, beta1 -> 0:
r_inf, _, etaH_inf, etaint_inf, _, _ = solve_perp_mhd_shock(1e4, 1e-6)
assert abs(r_inf - 4.0) < 1e-4 and abs(etaH_inf - 0.9375) < 1e-4

def stage12_profile(bg, cp1_lowbg=0.085, ce1=0.020, alpha_out=0.95, chi1=2.0, M_rec=0.1, closure="A"):
    sin_th = bg / np.sqrt(1.0 + bg**2)
    if bg < bg_thresh:
        cp1 = cp1_lowbg
        fi1_int = 1.5 * cp1
        fi1_H   = 2.5 * cp1
    else:
        cp1 = ((np.sqrt(1.0 + bg**2) - bg)**2) / 3.0
        fi1_int = (1.0 - sin_th)**2 / (1.0 + sin_th)
        fi1_H   = fi1_int
    B1_sq = (bg**2 + M_rec**2) if closure == "A" else (1.0 + bg**2)
    MA1 = alpha_out * np.sqrt(chi1 / B1_sq)
    beta1 = 2.0 * chi1 * (cp1 + ce1) / B1_sq
    beta_i1 = 2.0 * chi1 * cp1 / B1_sq
    r, Mf1, eta_H, eta_int, eta_B, eta_rem = solve_perp_mhd_shock(MA1, beta1)
    # Oka et al. (2025, arXiv:2503.14823) Eq. (8) shock ion-to-electron heating ratio
    ratio_sh = np.sqrt(1.5 * beta_i1) * (m_p / m_e)**0.25
    q_i_sh = ratio_sh / (1.0 + ratio_sh)
    f_jet = 0.5 * alpha_out**2
    R_res1 = 1.0 - (fi1_H + 2.5 * ce1 + f_jet)
    assert R_res1 >= -1e-14, f"Stage-1 energy budget exceeded: R_res1={R_res1}"
    fi_tot_int = fi1_int + f_jet * eta_int * q_i_sh
    fe_tot_int = 1.5 * ce1 + f_jet * eta_int * (1.0 - q_i_sh)
    RHi_tot    = fi1_H   + f_jet * eta_H   * q_i_sh
    RHe_tot    = 2.5 * ce1 + f_jet * eta_H * (1.0 - q_i_sh)
    dS_sh      = f_jet * eta_B
    f_jet2     = f_jet * eta_rem
    assert abs((RHi_tot + RHe_tot + dS_sh + f_jet2) - (fi1_H + 2.5 * ce1 + f_jet)) < 1e-13
    # Closed-box fractions of actually converted magnetic energy:
    # (a) Adiabatic fluid limit (Stage-1 residual stays magnetic): Delta E_B = U_th,i + U_th,e + K_rem
    fi_cl_ad = fi_tot_int / (fi_tot_int + fe_tot_int + f_jet2)
    # (b) Non-magnetic residual lower bracket (all Stage-1 residual goes to non-magnetic sinks):
    PdV_tot = (RHi_tot - fi_tot_int) + (RHe_tot - fe_tot_int)
    fi_cl_min = fi_tot_int / (1.0 - PdV_tot - dS_sh)
    assert abs((1.0 - PdV_tot - dS_sh) - (fi_tot_int + fe_tot_int + f_jet2 + R_res1)) < 1e-13
    return dict(r=r, Mf1=Mf1, q_i_sh=q_i_sh, fi1_int=fi1_int, fi_int=fi_tot_int, RHi=RHi_tot,
                fi_cl_ad=fi_cl_ad, fi_cl_min=fi_cl_min, chi_tot=chi1*r, R_res1=R_res1)

print("  Illustrative Stage 1+2 Termination Shock (Fiducial Closure A: cp1=0.085, alpha=0.95, chi1=2.0, M_rec=0.1):")
for bg in [0.0, 0.25, 0.50, 0.75, 1.0, 1.5]:
    d = stage12_profile(bg)
    print(f"    b_g={bg:4.2f}: M_f1={d['Mf1']:4.2f}, r={d['r']:4.2f}, q_i,sh={100*d['q_i_sh']:4.1f}% | "
          f"f_i,int={100*d['fi_int']:4.1f}%, R_Hi={100*d['RHi']:4.1f}%, f_i,closed={100*d['fi_cl_min']:4.1f}%-{100*d['fi_cl_ad']:4.1f}%")

bg_crit_A_100 = brentq(lambda b: stage12_profile(b, alpha_out=1.00, closure="A")["Mf1"] - 1.0, 0.58, 2.5)
bg_crit_A_080 = brentq(lambda b: stage12_profile(b, alpha_out=0.80, closure="A")["Mf1"] - 1.0, 0.58, 2.5)
bg_crit_B_100 = brentq(lambda b: stage12_profile(b, alpha_out=1.00, closure="B")["Mf1"] - 1.0, bg_thresh, 1.5)
assert 1.30 < bg_crit_A_100 < 1.38 and 0.98 < bg_crit_A_080 < 1.04 and 0.80 < bg_crit_B_100 < 0.86
print(f"  PASS: Fast-mode shock shutoff: Closure A b_g,crit = {bg_crit_A_100:.3f} (alpha=1.0) / {bg_crit_A_080:.3f} (alpha=0.8); Closure B b_g,crit = {bg_crit_B_100:.3f} (alpha=1.0).")

# 5-parameter sensitivity sweep for Regime 3 (b_g <= 0.5):
print("  5-parameter sensitivity sweep for Regime 3 (b_g in [0.0, 0.5]):")
sweep_cases = [
    ("Fiducial (cp=0.085, a=0.95, chi=2.0, M=0.10, A)", dict(cp1_lowbg=0.085, alpha_out=0.95, chi1=2.0, M_rec=0.10, closure="A")),
    ("High set (cp=0.130, a=1.00, chi=2.0, M=0.10, A)", dict(cp1_lowbg=0.130, alpha_out=1.00, chi1=2.0, M_rec=0.10, closure="A")),
    ("Low cp1  (cp=0.060, a=0.95, chi=2.0, M=0.10, A)", dict(cp1_lowbg=0.060, alpha_out=0.95, chi1=2.0, M_rec=0.10, closure="A")),
    ("Slow jet (cp=0.085, a=0.70, chi=2.0, M=0.10, A)", dict(cp1_lowbg=0.085, alpha_out=0.70, chi1=2.0, M_rec=0.10, closure="A")),
    ("Slower   (cp=0.085, a=0.60, chi=2.0, M=0.10, A)", dict(cp1_lowbg=0.085, alpha_out=0.60, chi1=2.0, M_rec=0.10, closure="A")),
    ("M_rec=0.01 (cp=0.085, a=0.95, chi=2.0, A)",       dict(cp1_lowbg=0.085, alpha_out=0.95, chi1=2.0, M_rec=0.01, closure="A")),
    ("M_rec=0.20 (cp=0.085, a=0.95, chi=2.0, A)",       dict(cp1_lowbg=0.085, alpha_out=0.95, chi1=2.0, M_rec=0.20, closure="A")),
    ("chi1=1.5 (cp=0.085, a=0.95, M=0.10, A)",          dict(cp1_lowbg=0.085, alpha_out=0.95, chi1=1.5, M_rec=0.10, closure="A")),
    ("chi1=4.0 (cp=0.085, a=0.95, M=0.10, A)",          dict(cp1_lowbg=0.085, alpha_out=0.95, chi1=4.0, M_rec=0.10, closure="A")),
    ("Closure B (cp=0.085, a=0.95, chi=2.0)",           dict(cp1_lowbg=0.085, alpha_out=0.95, chi1=2.0, M_rec=0.10, closure="B")),
    ("Low+ClosB (cp=0.060, a=0.70, chi=2.0, B)",        dict(cp1_lowbg=0.060, alpha_out=0.70, chi1=2.0, M_rec=0.10, closure="B")),
]
all_fi, all_RHi, all_cl_ad, all_cl_min = [], [], [], []
for lbl, kw in sweep_cases:
    d0 = stage12_profile(0.0, **kw)
    d5 = stage12_profile(0.5, **kw)
    for d in (d0, d5):
        all_fi.append(d["fi_int"]); all_RHi.append(d["RHi"])
        all_cl_ad.append(d["fi_cl_ad"]); all_cl_min.append(d["fi_cl_min"])
    print(f"    {lbl:48s} | bg=0: f_i={100*d0['fi_int']:4.1f}%, cl={100*d0['fi_cl_min']:4.1f}-{100*d0['fi_cl_ad']:4.1f}% | "
          f"bg=0.5: f_i={100*d5['fi_int']:4.1f}%, cl={100*d5['fi_cl_min']:4.1f}-{100*d5['fi_cl_ad']:4.1f}%")
print(f"  PASS: Full 5-parameter sweep (b_g<=0.5) spans f_i,int={100*min(all_fi):.1f}%-{100*max(all_fi):.1f}%, "
      f"R_Hi={100*min(all_RHi):.1f}%-{100*max(all_RHi):.1f}%, "
      f"f_i,closed={100*min(all_cl_min):.1f}%-{100*max(all_cl_min):.1f}% (non-mag res.) / "
      f"{100*min(all_cl_ad):.1f}%-{100*max(all_cl_ad):.1f}% (adiabatic; combined {100*min(all_cl_min):.1f}%-{100*max(all_cl_ad):.1f}%).")

# Check self-consistent transverse pressure-balance chi1 = (1 - M_rec^2) / [2*(cp1+ce1)] = 4.714 and q_i,sh=0.85 cap sensitivity:
chi1_PB = (1.0 - 0.10**2) / (2.0 * (0.085 + 0.020))
d_pb0 = stage12_profile(0.0, chi1=chi1_PB)
d_pb5 = stage12_profile(0.5, chi1=chi1_PB)
# Sensitivity to capping Oka+25 shock partition at q_i,sh=0.85 (instead of 0.979 at high beta_i1):
d_fid_00_tmp = stage12_profile(0.00, cp1_lowbg=0.085, alpha_out=0.95, closure="A")
fi_q85 = d_fid_00_tmp["fi1_int"] + (d_fid_00_tmp["fi_int"] - d_fid_00_tmp["fi1_int"]) * (0.85 / d_fid_00_tmp["q_i_sh"])
print(f"  Check pressure-balance chi1={chi1_PB:.2f}: bg=0 -> f_i,int={100*d_pb0['fi_int']:.1f}%, cl={100*d_pb0['fi_cl_min']:.1f}-{100*d_pb0['fi_cl_ad']:.1f}%; "
      f"bg=0.5 -> f_i,int={100*d_pb5['fi_int']:.1f}%, cl={100*d_pb5['fi_cl_min']:.1f}-{100*d_pb5['fi_cl_ad']:.1f}% | q_i,sh=0.85 cap at bg=0 -> f_i,int={100*fi_q85:.1f}%.")

# Reference fiducial-to-high Closure A weak-bg (bg<=0.5) values for comparison with flare ceilings:
d_fid_50 = stage12_profile(0.50, cp1_lowbg=0.085, alpha_out=0.95, closure="A")
d_fid_00 = stage12_profile(0.00, cp1_lowbg=0.085, alpha_out=0.95, closure="A")
d_hi_00  = stage12_profile(0.00, cp1_lowbg=0.130, alpha_out=1.00, closure="A")

# =============================================================================
# SECTION 5: SPECTROSCOPIC AMPLIFICATION & OBSERVATIONAL FLARE CEILINGS
# =============================================================================
print("\n[5] Verifying Spectroscopic-to-Energy Amplification & Flare Ceilings (with density/B sweep)...")

mu_P = 1.0 + 4.0 * F_HE_PHOTO
mu_R = 1.0 + 4.0 * F_HE_RUSSELL
for name, A_s in [("Fe", A_FE), ("Ca", A_CA), ("S ", A_S)]:
    inv = A_s * (1.0 + 4.0 * F_HE_PHOTO) / (mu_P * A_s)
    assert abs(inv - 1.0) < 1e-14
    amp_P = A_s * (1.0 + F_HE_PHOTO) / mu_P
    amp_R = A_s * (1.0 + F_HE_RUSSELL) / mu_R
    amp_pkHe = A_s * (1.0 + 4.0 * F_HE_PHOTO) / mu_P
    print(f"  {name} (A={A_s:5.2f}): Pre-eq inv={inv:.6f} | Post-eq amp = {amp_P:5.2f}x (photosph) / {amp_R:5.2f}x (Russell25) / {amp_pkHe:5.2f}x (hot He2+)")

# 5A. Mariska (1994) 190-flare Yohkoh/BCS S XV, Ca XIX, Fe XXV inversion + Fig. 11 slopes
bcs_m94 = {
    "Fe XXV": (1.851,  55.845 * m_u, 2.5e-6, 1.5e-6),
    "Ca XIX": (3.176,  40.078 * m_u, 3.2e-6, 1.3e-6),
    "S XV":   (5.0385, 32.06  * m_u, 1.0e-5, 4.4e-6),
}
dv2_bcs, dTD_bcs = {}, {}
for ion, (lam, mi, dl_r, dl_ref) in bcs_m94.items():
    dv2 = 2.0 * (c_light / 1e3)**2 * (dl_r - dl_ref) / lam**2
    dTD = mi * (dv2 * 1e6) / (2.0 * kB) / 1e6
    dv2_bcs[ion] = dv2
    dTD_bcs[ion] = dTD
ratio_CaS = dv2_bcs["Ca XIX"] / dv2_bcs["S XV"]
assert A_S / A_CA < ratio_CaS < 1.0
dTp_m94 = (A_CA * dTD_bcs["S XV"] - A_S * dTD_bcs["Ca XIX"]) / (A_CA - A_S)
xi_m94 = np.sqrt((2.0 * kB / m_p) * ((dTD_bcs["Ca XIX"] - dTD_bcs["S XV"]) * 1e6) / (A_CA - A_S)) / 1e3
assert dv2_bcs["Fe XXV"] > dv2_bcs["Ca XIX"]
# Verify Mariska (1994) Fig. 11 velocity-scaled cross-channel slopes (1.37, 2.35, 2.29 in A^2/A^2):
slope_CaFe_v = 1.37 * (1.851 / 3.176)**2
slope_SFe_v  = 2.35 * (1.851 / 5.0385)**2
slope_SCa_v  = 2.29 * (3.176 / 5.0385)**2
assert abs(slope_CaFe_v - 0.47) < 0.01 and abs(slope_SFe_v - 0.32) < 0.01 and abs(slope_SCa_v - 0.91) < 0.01
print(f"  PASS Mariska (1994): dTD(S,Ca,Fe)=({dTD_bcs['S XV']:.1f}, {dTD_bcs['Ca XIX']:.1f}, {dTD_bcs['Fe XXV']:.1f}) MK; "
      f"S/Ca -> dTp={dTp_m94:.1f} MK, xi={xi_m94:.1f} km/s; Fig.11 v-slopes=({slope_CaFe_v:.2f}, {slope_SFe_v:.2f}, {slope_SCa_v:.2f}).")

# 5B. SOL2013-05-15 X1.2 Loop-Top (Kontar+17 PRL; Stores+21 ApJ Eqs. 3-4: 1/e convention & K formula)
amp_K_1e_P = 0.5 * A_FE * (1.0 + F_HE_PHOTO) / 1.3      # 23.14 (photospheric He, Stores+21 Eq. 3 1/e convention)
amp_K_1e_R = 0.5 * A_FE * (1.0 + F_HE_RUSSELL) / 1.3    # 23.95 (Russell25 He, 1/e)
amp_K_1e_pk = 0.5 * A_FE * (1.0 + 4.0 * F_HE_PHOTO) / 1.3  # 28.58 (hot pickup He2+, 1/e)
amp_K_1s_P = 2.0 * amp_K_1e_P                           # 46.28 (hypothetical 1-sigma convention)
fi_K_1e_lo, fi_K_1e_hi = amp_K_1e_P * 0.005, amp_K_1e_P * 0.010
fi_K_1s_lo, fi_K_1s_hi = amp_K_1s_P * 0.005, amp_K_1s_P * 0.010
print(f"  PASS SOL2013-05-15 (Kontar+17; Stores+21 Eqs.3-4 1/e conv, K/dEB=0.5-1.0%):")
print(f"       1/e convention (actual): <= {100*fi_K_1e_lo:.1f}%-{100*fi_K_1e_hi:.1f}% of 0.3 E_B (<= {30*fi_K_1e_lo:.1f}%-{30*fi_K_1e_hi:.1f}% of total E_B); "
      f"Russell25 He <= {100*amp_K_1e_R*0.01:.1f}%, hot He2+ <= {100*amp_K_1e_pk*0.01:.1f}%.")
print(f"       1-sigma convention (hypothetical): <= {100*fi_K_1s_lo:.1f}%-{100*fi_K_1s_hi:.1f}% of 0.3 E_B.")

# 5C. SOL2017-09-10 X8.2 (Chen+20, Warren+18, Polito+18) — explicit density & B-field dependence
# Compute Warren+18 TD_Fe explicitly from v_NT = 152 km/s and T_e = 17.5 MK (range 15-20 MK -> 92.6-97.6 MK):
dTD_W18 = (A_FE * m_p * (152e3)**2 / (2.0 * kB)) / 1e6
TD_W18 = 17.5 + dTD_W18  # 95.1 MK
assert abs(TD_W18 - 95.1) < 0.1
# Check antiparallel b_g=0 vs guide-field b_g=1.0-2.0 predictions at B=300-400 G, n_e=1e10 cm^-3:
for B_G in [300.0, 400.0]:
    B_T = B_G * 1e-4
    np_m3 = 1e16 / (1.0 + 2.0 * F_HE_PHOTO)
    VA_tot = B_T / np.sqrt(mu0 * mu_P * m_p * np_m3)
    Ep_MK = m_p * VA_tot**2 / kB / 1e6
    print(f"  SOL2017-09-10 b_g=0 (B={B_G:.0f}G, n=1e10): V_A={VA_tot/1e3:.0f} km/s -> dTe={0.02*Ep_MK:.1f} MK, dTp={0.13*Ep_MK:.1f} MK")
    if B_G == 300.0:
        for bg in [1.0, 2.0]:
            Ep_r = Ep_MK / (1.0 + bg**2)
            print(f"    b_g={bg:.1f} (B=300G, n=1e10): dTe={0.02*Ep_r:.1f} MK, dTp(ZDS19)={((np.sqrt(1+bg**2)-bg)**2/3)*Ep_r:.1f} MK, dTp(O24)={0.073*Ep_r:.1f} MK")

# Density & B-field sweep for SOL2017-09-10 conditional ceiling f_i <= 1.5*(1+f_He)*TD / (u_B/n_p):
# Warren+18 sheet density from EM ~ 1e30 cm^-5 and depth h = 10^8.9 cm (Polito+18):
ne_W18_sheet = np.sqrt(1.0e30 / (10.0**8.9))  # 3.548e10 cm^-3
assert abs(ne_W18_sheet / 1e10 - 3.55) < 0.05
sol17_ceilings = {}
for B_G, ne_cgs, TD_MK, tag in [
    (300.0, 1.0e10,       TD_W18, "Inflow n=1e10, Warren+18 152 km/s, B=300G"),
    (400.0, 1.0e10,       205.0,  "Inflow n=1e10, Polito+18 T_k=205 MK, B=400G"),
    (500.0, 1.0e10,       205.0,  "Inflow n=1e10, Polito+18 T_k=205 MK, B=500G"),
    (300.0, 2.0e10,       TD_W18, "2x compressed n=2e10, Warren+18, B=300G"),
    (250.0, ne_W18_sheet, TD_W18, "Warren+18 sheet n=3.55e10, B=250G (upper CS)"),
    (300.0, ne_W18_sheet, TD_W18, "Warren+18 sheet n=3.55e10, B=300G"),
    (400.0, ne_W18_sheet, TD_W18, "Warren+18 sheet n=3.55e10, B=400G"),
    (400.0, 0.86e11,       99.0,  "Polito+18 RHESSI SH n=0.86e11, T_k=99 MK, B=400G"),
    (400.0, 0.86e11,      205.0,  "Polito+18 RHESSI SH n=0.86e11, T_k=205 MK, B=400G"),
    (400.0, 2.2e11,        99.0,  "Polito+18 RHESSI SH n=2.2e11, T_k=99 MK, B=400G"),
]:
    B_T = B_G * 1e-4
    np_m3 = (ne_cgs * 1e6) / (1.0 + 2.0 * F_HE_PHOTO)
    uB_per_p_MK = (B_T**2 / (2.0 * mu0 * np_m3)) / kB / 1e6
    f_totB = 1.5 * (1.0 + F_HE_PHOTO) * TD_MK / uB_per_p_MK
    f_freeB = f_totB / 0.30
    sol17_ceilings[tag] = (f_totB, f_freeB)
    print(f"  SOL2017-09-10 ({tag:48s}): <= {100*f_totB:5.1f}% E_B (<= {100*f_freeB:5.1f}% of 0.3 E_B)")

# Helium abundance & hot-He2+ sensitivity on SOL2017-09-10 inflow ceilings:
fac17_R = ((1.0 + F_HE_RUSSELL) / (1.0 + 2.0 * F_HE_RUSSELL)) / ((1.0 + F_HE_PHOTO) / (1.0 + 2.0 * F_HE_PHOTO))
fac17_pk = (1.0 + 4.0 * F_HE_PHOTO) / (1.0 + F_HE_PHOTO)
f17_W_inf = sol17_ceilings["Inflow n=1e10, Warren+18 152 km/s, B=300G"][1]
f17_P_inf = sol17_ceilings["Inflow n=1e10, Polito+18 T_k=205 MK, B=400G"][1]
print(f"  SOL2017-09-10 inflow He sensitivity: Russell25 ({fac17_R:.3f}x) -> <= {100*f17_W_inf*fac17_R:.1f}%-{100*f17_P_inf*fac17_R:.1f}%; "
      f"hot He2+ r_He=4 ({fac17_pk:.3f}x) -> <= {100*f17_W_inf*fac17_pk:.1f}%-{100*f17_P_inf*fac17_pk:.1f}% of 0.3 E_B.")

# Assert explicit disagreement between weak-bg Closure A Stage 1+2 closed-box model and low-density/1e flare ceilings:
f17_inflow_max = f17_P_inf
assert d_fid_50["fi_cl_min"] > fi_K_1e_hi and d_fid_50["fi_cl_min"] > f17_inflow_max * fac17_pk
assert d_fid_50["fi_cl_ad"] > fi_K_1s_hi and d_hi_00["fi_cl_ad"] > fi_K_1s_hi
print(f"  PASS Disagreement verified: Weak-bg (bg<=0.5) Closure A Stage 1+2 f_i,closed = "
      f"{100*d_fid_50['fi_cl_ad']:.1f}%-{100*d_hi_00['fi_cl_ad']:.1f}% (adiabatic) / "
      f"{100*d_fid_50['fi_cl_min']:.1f}%-{100*d_hi_00['fi_cl_min']:.1f}% (non-mag Stage-1 residual) "
      f"EXCEEDS SOL2013-05-15 1/e ceiling (<={100*fi_K_1e_hi:.1f}%) and SOL2017-09-10 inflow ceiling (<={100*f17_inflow_max:.1f}%).")

# 5D. SOL2022-03-30 X1.3 IRIS Fe XXI Loop-Top (Ashfield+24)
taus_ash = []
for ne_cgs in [3e10, 7e10, 9e10, 1.5e11]:
    ne_m3 = ne_cgs * 1e6
    Te_K = 11.5e6
    lam_ep = 21.5 - np.log(ne_m3**0.5 / Te_K)
    nu_pe = COEFF_SPITZER * (m_p * m_e)**0.5 * lam_ep / (m_p * Te_K)**1.5 * ne_m3
    taus_ash.append(1.0 / nu_pe)
assert max(taus_ash) < 20.0
print(f"  PASS SOL2022-03-30 (Ashfield+24): tau_pe = {taus_ash[-1]:.2f}-{taus_ash[0]:.2f} s at n_e=(0.3-1.5)e11 cm^-3 << observed 169 s decay.")

# =============================================================================
# SECTION 6: FULL NONLINEAR 6-SPECIES SPITZER EQUILIBRATION ODEs
# =============================================================================
print("\n[6] Integrating full nonlinear 6-species Spitzer ODEs (energy conservation < 1e-13)...")

def run_spitzer_ode(ne_cgs, T0_MK, f_He=F_HE_PHOTO, Z_Fe=23.0, t_end=1000.0):
    sp = [
        ("e",     m_e,         -1.0, 1.0),
        ("p",     m_p,          1.0, 1.0),
        ("HeIII", 4.0026*m_u,   2.0, f_He),
        ("SXV",   32.06*m_u,   14.0, F_S_RUSSELL),
        ("CaXIX", 40.078*m_u,  18.0, F_CA_RUSSELL),
        ("Fe",    55.845*m_u,  Z_Fe, F_FE_RUSSELL),
    ]
    zsum = sum(abs(s[2]) * s[3] for s in sp[1:])
    m = np.array([s[1] for s in sp])
    Z = np.array([s[2] for s in sp])
    n = (ne_cgs * 1e6) * np.array([zsum] + [s[3] for s in sp[1:]]) / zsum
    T0 = np.array(T0_MK, dtype=float) * 1e6

    def rhs(t, T):
        nu = spitzer_rates(m, Z, n, T)
        return np.sum(nu * (T[None, :] - T[:, None]), axis=1)

    sol = solve_ivp(rhs, [0.0, t_end], T0, method="Radau", rtol=1e-11, atol=1e-6, dense_output=True)
    E0 = 1.5 * kB * np.sum(n * T0)
    Ef = 1.5 * kB * np.sum(n * sol.y[:, -1])
    rel_err = abs(Ef - E0) / E0
    assert rel_err < 1e-13, f"Energy conservation failed: {rel_err}"
    return sol, m, Z, n, rel_err

def ode_crossing(sol, fn, t_lo, t_hi):
    f_lo, f_hi = fn(sol.sol(t_lo) / 1e6), fn(sol.sol(t_hi) / 1e6)
    assert f_lo * f_hi < 0.0, f"Crossing not bracketed on [{t_lo}, {t_hi}]: {f_lo}, {f_hi}"
    return float(brentq(lambda t: fn(sol.sol(t) / 1e6), t_lo, t_hi, xtol=1e-10))

A_vec = np.array([m_e/m_p, 1.0, A_HE, A_S, A_CA, A_FE])
T0_A = [12.0, 60.0, 60.0, 60.0, 60.0, 60.0]
T0_B = [12.0] + list(60.0 * A_vec[1:])

solA_10, m_s, _, _, _ = run_spitzer_ode(1e10, T0_A, f_He=F_HE_PHOTO, t_end=500.0)
solB_10, m_s, _, _, _ = run_spitzer_ode(1e10, T0_B, f_He=F_HE_PHOTO, t_end=500.0)
solB_10R, _, _, _, _  = run_spitzer_ode(1e10, T0_B, f_He=F_HE_RUSSELL, t_end=500.0)
solB_09, m_s, _, _, _ = run_spitzer_ode(1e9,  T0_B, f_He=F_HE_PHOTO, t_end=5000.0)

t2_A  = ode_crossing(solA_10,  lambda T: T[1] / T[0] - 2.0, 1.0, 200.0)
t2_B  = ode_crossing(solB_10,  lambda T: T[1] / T[0] - 2.0, 1.0, 200.0)
t2_BR = ode_crossing(solB_10R, lambda T: T[1] / T[0] - 2.0, 1.0, 200.0)
res_Tp_BR = minimize_scalar(lambda t: -solB_10R.sol(t)[1] / 1e6, bounds=(10.0, 60.0), method="bounded")
Tp_peak_BR = float(-res_Tp_BR.fun)
assert 10.5 < res_Tp_BR.x < 59.5 and Tp_peak_BR > 60.35
assert t2_B > 1.25 * t2_A and t2_BR > 1.40 * t2_A
print(f"  PASS He2+ thermal battery (n_e=1e10): t(Tp<2Te) extended from {t2_A:.1f}s to {t2_B:.1f}s (+{100*(t2_B/t2_A-1):.1f}%, photosph) / {t2_BR:.1f}s (+{100*(t2_BR/t2_A-1):.1f}%, Russell25; Tp peaks at {Tp_peak_BR:.2f} MK).")

t_S2_10  = ode_crossing(solB_10, lambda T: T[3] / T[1] - 2.0, 0.1, 100.0)
t_Ca2_10 = ode_crossing(solB_10, lambda T: T[4] / T[1] - 2.0, 0.1, 100.0)
t_Fe2_10 = ode_crossing(solB_10, lambda T: T[5] / T[1] - 2.0, 0.1, 100.0)
t_He2_10 = ode_crossing(solB_10, lambda T: T[2] / T[1] - 2.0, 0.1, 100.0)
t_Fe11_10 = ode_crossing(solB_10, lambda T: T[5] / T[1] - 1.1, 5.0, 100.0)
t_S2_09  = ode_crossing(solB_09, lambda T: T[3] / T[1] - 2.0, 1.0, 1000.0)
t_Fe2_09 = ode_crossing(solB_09, lambda T: T[5] / T[1] - 2.0, 1.0, 1000.0)
t_He2_09 = ode_crossing(solB_09, lambda T: T[2] / T[1] - 2.0, 1.0, 1000.0)
t_Fe11_09 = ode_crossing(solB_09, lambda T: T[5] / T[1] - 1.1, 50.0, 1000.0)
T20 = solB_10.sol(20.0) / 1e6
assert T20[5] / T20[1] > 1.10
print(f"  PASS Nonlinear relaxation (n_e=1e10): r_s<2 at t=(S:{t_S2_10:.2f}s, Ca:{t_Ca2_10:.2f}s, Fe:{t_Fe2_10:.2f}s, He:{t_He2_10:.2f}s); r_Fe<1.1 at t={t_Fe11_10:.1f}s.")
print(f"       Nonlinear relaxation (n_e=1e9) : r_s<2 at t=(Fe:{t_Fe2_09:.1f}s, S:{t_S2_09:.1f}s, He:{t_He2_09:.1f}s); r_Fe<1.1 at t={t_Fe11_09:.1f}s.")
print(f"       Quasi-steady He2+ pinning at t=20s (n_e=1e10): Tp={T20[1]:.1f} MK, THe={T20[2]:.1f} MK, TS/TCa/TFe=({T20[3]:.1f}/{T20[4]:.1f}/{T20[5]:.1f}) MK ({T20[5]/T20[1]:.2f}*Tp).")

t_cross_10 = ode_crossing(solB_10, lambda T: (T[4] - T[0]) / m_s[4] - (T[3] - T[0]) / m_s[3], 1e-5, 0.5)
t_cross_09 = ode_crossing(solB_09, lambda T: (T[4] - T[0]) / m_s[4] - (T[3] - T[0]) / m_s[3], 1e-4, 2.0)
MQ_S, MQ_Ca = A_S / 14.0, A_CA / 18.0
assert t_cross_10 < 0.05 and t_cross_09 < 0.5 and MQ_Ca < MQ_S
print(f"  PASS Ca XIX vs S XV test: v_nt(Ca)<=v_nt(S) in t_cross = {t_cross_10:.4f}s (1e10) / {t_cross_09:.3f}s (1e9); M/Q(Ca XIX)={MQ_Ca:.3f} < M/Q(S XV)={MQ_S:.3f}.")

# Scenario C: Selective M/Q >= 2 pickup from Drake & Swisdak (2014) Eqs. (1)-(3) at c_Ax = 1000 km/s, b_g = 1, ambient T0 = 2.0 MK:
# Adiabatic protons (Eq. 1): dT_par = m_p*c_Ax^2/(1+b_g^2) -> dT_p,eff = (1/6)*m_p*c_Ax^2 = 20.19 MK => T_p(0) = 22.19 MK
# Picked-up M/Q>=2 ions (Eq. 2): dT_perp = (1/2)*m_s*c_Ax^2 -> dT_s,eff = (1/3)*A_s*m_p*c_Ax^2 = 40.38*A_s MK
dT_pick_p = (1.0 / 3.0) * m_p * (1000e3)**2 / kB / 1e6  # 40.3825 MK
T0_amb = 2.0
Tp0_C = T0_amb + 0.5 * dT_pick_p                        # 22.19 MK
T0_C = [12.0, Tp0_C] + list(T0_amb + dT_pick_p * A_vec[2:])
solC, _, _, _, errC = run_spitzer_ode(3e9, T0_C, f_He=F_HE_PHOTO, t_end=500.0)
res_C = minimize_scalar(lambda t: -solC.sol(t)[1] / 1e6, bounds=(10.0, 150.0), method="bounded")
Tp_peak_C, t_peak_C = float(-res_C.fun), float(res_C.x)
assert Tp_peak_C > 27.5
print(f"  PASS Selective M/Q pickup (DS14 Eqs.1-3, c_Ax=1000 km/s, b_g=1, n_e=3e9): He2+ heats protons {Tp0_C:.2f} -> {Tp_peak_C:.2f} MK (+{100*(Tp_peak_C/Tp0_C-1):.1f}%) at t={t_peak_C:.1f}s (err={errC:.2e}).")

# =============================================================================
# SECTION 7: TENS-OF-keV ION TAIL FRACTIONS & MAXWELLIAN-VS-KAPPA CROSSOVER
# =============================================================================
print("\n[7] Verifying tens-of-keV ion tail fractions & exact Maxwellian-vs-kappa crossover theorem...")

def maxwell_FE(E0_keV, T_MK):
    return float(gammaincc(2.5, E0_keV / (T_MK * MK_to_keV)))

def maxwell_FN(E0_keV, T_MK):
    return float(gammaincc(1.5, E0_keV / (T_MK * MK_to_keV)))

def kappa_FE(E0_keV, T_MK, kap):
    Ek = (kap - 1.5) * (T_MK * MK_to_keV)
    z = E0_keV / (E0_keV + Ek)
    return float(betainc(kap - 1.5, 2.5, 1.0 - z))

def kappa_FN(E0_keV, T_MK, kap):
    Ek = (kap - 1.5) * (T_MK * MK_to_keV)
    z = E0_keV / (E0_keV + Ek)
    return float(betainc(kap - 0.5, 1.5, 1.0 - z))

# Verify closed-form Beta formulas against numerical quadrature (< 1e-10)
for kap in [2.0, 2.5, 4.0, 6.0]:
    kT = 60.0 * MK_to_keV
    Ek = (kap - 1.5) * kT
    nrm, _  = quad(lambda E: np.sqrt(E) * (1.0 + E / Ek)**(-(kap + 1.0)), 0.0, np.inf)
    enrm, _ = quad(lambda E: E * np.sqrt(E) * (1.0 + E / Ek)**(-(kap + 1.0)), 0.0, np.inf)
    fe_q, _ = quad(lambda E: E * np.sqrt(E) * (1.0 + E / Ek)**(-(kap + 1.0)), 10.0, np.inf)
    fn_q, _ = quad(lambda E: np.sqrt(E) * (1.0 + E / Ek)**(-(kap + 1.0)), 10.0, np.inf)
    assert abs(enrm / nrm - 1.5 * kT) / (1.5 * kT) < 1e-10
    assert abs(fe_q / enrm - kappa_FE(10.0, 60.0, kap)) < 1e-10
    assert abs(fn_q / nrm - kappa_FN(10.0, 60.0, kap)) < 1e-10
print("  PASS: Closed-form regularized incomplete Beta formulas match numerical quadrature to < 1e-10.")

# Verify exact large-kappa Laguerre asymptotic formulas:
# lim_{k->inf} k*(F_E^(k)(x) - F_E^(M)(x)) = (2/(3*sqrt(pi))) * x^(5/2) * exp(-x) * (x - 3/2)
# lim_{k->inf} k*(F_N^(k)(x) - F_N^(M)(x)) = (1/sqrt(pi))     * x^(3/2) * exp(-x) * (x - 5/2)
kap_big = 1.0e4
for x0 in [0.5, 1.0, 1.5, 2.0, 2.5, 4.0]:
    z0 = x0 / (x0 + kap_big - 1.5)
    lhs_E = kap_big * (float(betainc(kap_big - 1.5, 2.5, 1.0 - z0)) - float(gammaincc(2.5, x0)))
    rhs_E = (2.0 / (3.0 * np.sqrt(np.pi))) * x0**2.5 * np.exp(-x0) * (x0 - 1.5)
    lhs_N = kap_big * (float(betainc(kap_big - 0.5, 1.5, 1.0 - z0)) - float(gammaincc(1.5, x0)))
    rhs_N = (1.0 / np.sqrt(np.pi)) * x0**1.5 * np.exp(-x0) * (x0 - 2.5)
    assert abs(lhs_E - rhs_E) < 5e-4 and abs(lhs_N - rhs_N) < 5e-4
print("  PASS: Exact Laguerre-perturbation asymptotics verified: x_E,cross(inf)=3/2, x_N,cross(inf)=5/2.")

# Compute crossover energies x_E,cross(kappa) and x_N,cross(kappa) across (3/2, 1e4] using cancellation-free CDF difference:
kappas_test = [1.5001, 1.51, 1.7, 2.0, 2.5, 3.0, 4.0, 6.0, 10.0, 100.0, 1000.0, 10000.0]
xE_list, xN_list = [], []
print("  Computed crossover dimensionless thresholds x = E_0 / (k_B T_p) [Maxwellian < kappa iff x > x_cross]:")
for kap in kappas_test:
    xE = brentq(lambda x: float(gammainc(2.5, x)) - float(betainc(2.5, kap - 1.5, x / (x + kap - 1.5))), 1e-4, 2.0, xtol=1e-13)
    xN = brentq(lambda x: float(betainc(kap - 0.5, 1.5, 1.0 - x / (x + kap - 1.5))) - float(gammaincc(1.5, x)), 2.0, 20.0, xtol=1e-13)
    xE_list.append(xE); xN_list.append(xN)
    if kap in (1.7, 2.0, 2.5, 3.0, 4.0, 6.0, 10.0, 100.0):
        Tp_10 = 10.0 / (xE * MK_to_keV)
        print(f"    kappa={kap:5.1f}: x_E,cross = {xE:.4f} (E0=10 keV crosses at T_p={Tp_10:6.2f} MK) | x_N,cross = {xN:.4f}")
# Verify monotonicity across (1.5001, 1e4]: x_E,cross strictly increases toward 1.5; x_N,cross strictly decreases toward 2.5
assert all(xE_list[i] < xE_list[i+1] < 1.5 for i in range(len(xE_list) - 1))
assert all(xN_list[i] > xN_list[i+1] > 2.5 for i in range(len(xN_list) - 1))
# Exact kappa_crit where kappa equals Maxwellian at Tp=100 MK, E0=10 keV:
k_crit_100 = brentq(lambda k: kappa_FE(10.0, 100.0, k) - maxwell_FE(10.0, 100.0), 1.55, 2.5, xtol=1e-12)
assert abs(k_crit_100 - 1.9091) < 1e-3
# Verify Reviewer Point 3 explicitly at T_p=100 MK, E_0=10 keV (x0 = 1.160 < x_E,cross for kappa > 1.909):
feM_100 = maxwell_FE(10.0, 100.0)
fe6_100 = kappa_FE(10.0, 100.0, 6.0)
fe4_100 = kappa_FE(10.0, 100.0, 4.0)
fe25_100 = kappa_FE(10.0, 100.0, 2.5)
fe17_100 = kappa_FE(10.0, 100.0, 1.7)
assert fe25_100 < fe4_100 < fe6_100 < feM_100 < fe17_100
print(f"  PASS Crossover inversion at T_p=100 MK, E>=10 keV (x=1.160, kappa_crit={k_crit_100:.3f}): "
      f"Maxw={100*feM_100:.2f}% > k=6 ({100*fe6_100:.2f}%) > k=4 ({100*fe4_100:.2f}%) > k=2.5 ({100*fe25_100:.2f}%); "
      f"extreme k=1.7 ({100*fe17_100:.2f}%) > Maxw.")
# Verify Maxwellian IS strict lower bound for all kappa > 3/2 whenever x >= 1.5 (e.g. T_p <= 77.36 MK for 10 keV, or E>=20 keV for T_p<=154.7 MK):
for Tp in [40.0, 60.0, 77.0]:
    for kap in [1.7, 2.0, 2.5, 4.0, 6.0, 20.0]:
        assert kappa_FE(10.0, Tp, kap) > maxwell_FE(10.0, Tp)
for Tp in [40.0, 60.0, 80.0, 100.0]:
    for kap in [1.7, 2.0, 2.5, 4.0, 6.0, 20.0]:
        assert kappa_FE(20.0, Tp, kap) > maxwell_FE(20.0, Tp)

print(f"\n  {'T_p(MK)':>7s} {'Dist':>9s} | {'FE>=10':>7s} {'FE>=20':>7s} {'FE>=30':>7s} {'FE>=50':>7s} {'FE>=100':>7s} {'FE[10,100]':>10s}")
for Tp in [15.0, 40.0, 60.0, 80.0, 100.0]:
    fe10, fe20, fe30, fe50, fe100 = [maxwell_FE(E, Tp) for E in (10, 20, 30, 50, 100)]
    print(f"  {Tp:7.1f} {'Maxwell':>9s} | {100*fe10:6.2f}% {100*fe20:6.2f}% {100*fe30:6.2f}% {100*fe50:6.2f}% {100*fe100:6.2f}% {100*(fe10-fe100):9.2f}%")
    if Tp in (40.0, 60.0, 80.0, 100.0):
        for kap in (6.0, 4.0, 2.5):
            k10, k20, k30, k50, k100 = [kappa_FE(E, Tp, kap) for E in (10, 20, 30, 50, 100)]
            print(f"  {Tp:7.1f} {f'kap={kap:.1f}':>9s} | {100*k10:6.2f}% {100*k20:6.2f}% {100*k30:6.2f}% {100*k50:6.2f}% {100*k100:6.2f}% {100*(k10-k100):9.2f}%")

# Suprathermal He2+ boost at Tp=60 MK, r_He=4 (photospheric vs Russell25 He)
for lbl, f_He in [("Photosph", F_HE_PHOTO), ("Russell25", F_HE_RUSSELL)]:
    wH = (4.0 * f_He) / (1.0 + 4.0 * f_He)
    fe20_tot = (1.0 - wH) * maxwell_FE(20.0, 60.0) + wH * maxwell_FE(20.0, 240.0)
    fe30_tot = (1.0 - wH) * maxwell_FE(30.0, 60.0) + wH * maxwell_FE(30.0, 240.0)
    assert fe20_tot > 2.0 * maxwell_FE(20.0, 60.0) and fe30_tot > 5.0 * maxwell_FE(30.0, 60.0)
    print(f"  PASS Suprathermal He2+ ({lbl}, Tp=60 MK, r_He=4): FE>=20keV jumps 17.1% -> {100*fe20_tot:.1f}%; FE>=30keV jumps 4.1% -> {100*fe30_tot:.1f}%.")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS PASSED (runtime {elapsed:.2f} s).")
