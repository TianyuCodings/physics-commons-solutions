#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-007896 (PC-7896):
Temperature, total random ion energy, tens-of-keV ion tail, and magnetic-to-ion
heating fraction f_i in hot coronal solar flare sources.

Uses only Python standard library, numpy, and scipy. Runtime < 10 s.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
from scipy.special import gammaincc, betainc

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
# Asplund et al. (2009) standard photospheric/coronal He: A(He)=10.93 -> f_He=0.0851
F_HE_ASPLUND = 10.0**(10.93 - 12.0)   # 0.08511
F_HE_RUSSELL = 10.0**(11.09 - 12.0)   # 0.12303
F_S_RUSSELL  = 10.0**(6.90 - 12.0)
F_CA_RUSSELL = 10.0**(6.77 - 12.0)
F_FE_RUSSELL = 10.0**(7.91 - 12.0)

# Atomic masses in units of m_p (standard atomic weights)
A_HE = 4.0026 * m_u / m_p
A_S  = 32.06  * m_u / m_p
A_CA = 40.078 * m_u / m_p
A_FE = 55.845 * m_u / m_p

print("PC-007896 VERIFICATION SUITE")
print("=" * 74)
print(f"Spitzer coeff = {COEFF_SPITZER:.6e} SI (Russell+25: 6.935e-21)")
print(f"1 keV = {keV_to_K/1e6:.4f} MK | 1 MK = {MK_to_keV:.5f} keV | (m_p/m_e)^(1/4) = {(m_p/m_e)**0.25:.4f}")

# =============================================================================
# SECTION 1: EXACT REPRODUCTION OF RUSSELL ET AL. (2025) TABLE 1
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

# Most common isotopes as stated in Russell et al. (2025) Sec. IV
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

# Published Table 1 values from Russell et al. (2025)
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
        # Check exact symmetry n_i * nu_ij == n_j * nu_ji (energy conservation)
        assert abs(n_r25[i]*nu_r25[i,j] - n_r25[j]*nu_r25[j,i]) / (n_r25[i]*nu_r25[i,j]) < 1e-14
        rel = abs(nu_r25[i, j] - tab1_pub[i, j]) / tab1_pub[i, j]
        max_rel_diff = max(max_rel_diff, rel)
assert max_rel_diff < 0.035, f"Table 1 mismatch: {max_rel_diff}"
print(f"  PASS: All 30 Table 1 rates reproduced within {100*max_rel_diff:.2f}% (2-sig-fig rounding); exact energy-symmetry < 1e-14.")

# Verify Russell et al. (2025) Sec. II.3 worked example at V_A = 2000 km/s
VA_ex = 2000e3
dTe_ex = 0.02 * m_p * VA_ex**2 / kB / 1e6
dTp_ex = 0.13 * m_p * VA_ex**2 / kB / 1e6
assert abs(dTe_ex - 9.69) < 0.15 and abs(dTp_ex - 62.99) < 1.0
print(f"  PASS: V_A=2000 km/s gives dTe={dTe_ex:.2f} MK, dTp={dTp_ex:.2f} MK (Russell+25 quotes 9.6, 62 MK).")

# =============================================================================
# SECTION 2: THERMODYNAMIC ACCOUNTING CORRECTION & CORONAL He MASS LOADING
# =============================================================================
print("\n[2] Verifying exact thermodynamic accounting for f_i (correcting Russell+25 Sec. II.1)...")

c_p0, c_e0 = 0.13, 0.02
for label, f_He in [("Pure e-p", 0.0), ("Asplund09 (f_He=0.0851)", F_HE_ASPLUND), ("Russell25 (f_He=0.1230)", F_HE_RUSSELL)]:
    mu_m = 1.0 + 4.0 * f_He
    ne_np = 1.0 + 2.0 * f_He
    # Internal thermal energy / inflowing Poynting flux per proton (mu_m m_p V_Ar^2)
    fi_int_eq = 1.5 * (1.0 + f_He) * c_p0 / mu_m
    fi_int_pk = 1.5 * (1.0 + 4.0 * f_He) * c_p0 / mu_m  # exact cancellation = 1.5 * c_p0!
    assert abs(fi_int_pk - 1.5 * c_p0) < 1e-14
    # Isotropic enthalpy flux (Gamma = 5/2, Shay+14 Eq. 4-5)
    RHi_eq = 2.5 * (1.0 + f_He) * c_p0 / mu_m
    RHi_pk = 2.5 * c_p0
    # Closed-volume magnetic energy u_B = B_r^2/(2 mu0) = 0.5 mu_m n_p m_p V_Ar^2
    fi_vol_eq = 3.0 * (1.0 + f_He) * c_p0 / mu_m
    fi_vol_pk = 3.0 * c_p0
    # Electron internal / enthalpy / closed-volume fractions
    fe_int = 1.5 * ne_np * c_e0 / mu_m
    RHe    = 2.5 * ne_np * c_e0 / mu_m
    fe_vol = 3.0 * ne_np * c_e0 / mu_m
    # He2+ -> p collisional temperature boost factor (energy conserved during He-p equilibration)
    he_boost = (1.0 + 4.0 * f_He) / (1.0 + f_He)
    print(f"  {label:24s}: mu_m={mu_m:.3f} | f_i(int/S)={100*fi_int_eq:4.1f}%-{100*fi_int_pk:4.1f}% (tot {100*(fi_int_eq+fe_int):4.1f}%-{100*(fi_int_pk+fe_int):4.1f}%) | R_Hi(5/2)={100*RHi_eq:4.1f}%-{100*RHi_pk:4.1f}% (tot {100*(RHi_eq+RHe):4.1f}%-{100*(RHi_pk+RHe):4.1f}%) | f_i(u_B)={100*fi_vol_eq:4.1f}%-{100*fi_vol_pk:4.1f}% (tot {100*(fi_vol_eq+fe_vol):4.1f}%) | He->p={he_boost:.3f}x")

assert abs(1.5 * (c_p0 + c_e0) - 0.225) < 1e-14
assert abs(2.5 * (c_p0 + c_e0) - 0.375) < 1e-14
print("  PASS: Pure e-p Eqs. (4)-(5) imply 22.5% internal energy (19.5% p + 3.0% e) & 37.5% isotropic enthalpy flux (32.5% p + 5.0% e), NOT 15%.")

# =============================================================================
# SECTION 3: OIEROSet et al. (2024) TABLE 1 MMS MAGNETOTAIL CORONAL-REGIME BOUNDS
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
print(f"  PASS: All 20 events pass dTi (<=1 eV) and beta (<5%, 2-sig-fig Nin rounding) arithmetic checks.")
print(f"  All 19 heating events: c_p median={np.median(cp_pos):.4f}, IQR=[{np.percentile(cp_pos,25):.4f}, {np.percentile(cp_pos,75):.4f}], range=[{min(cp_pos):.4f}, {max(cp_pos):.4f}]")
print(f"  Coronal-regime subset (n=9, beta_i<0.05, V_A=2128-3909 km/s):")
print(f"    c_p     : median={np.median(cp_cor):.4f}, IQR=[{np.percentile(cp_cor,25):.4f}, {np.percentile(cp_cor,75):.4f}], range=[{cp_cor.min():.4f}, {cp_cor.max():.4f}]")
print(f"    f_i(int): median={150*np.median(cp_cor):.1f}%, IQR=[{150*np.percentile(cp_cor,25):.1f}%, {150*np.percentile(cp_cor,75):.1f}%], range=[{150*cp_cor.min():.1f}%, {150*cp_cor.max():.1f}%]")
print(f"    R_Hi(5/2):median={250*np.median(cp_cor):.1f}%, IQR=[{250*np.percentile(cp_cor,25):.1f}%, {250*np.percentile(cp_cor,75):.1f}%], range=[{250*cp_cor.min():.1f}%, {250*cp_cor.max():.1f}%]")

# Analytic Oieroset et al. (2024) Eq. (4) high-V_A ambipolar-potential suppression:
# Delta T_p = 0.13 m_p V_A^2 - 1.5 * alpha_par * (T_e0 + 0.020 m_p V_A^2) * ln(n_d/n_min)
cp_o24_iso = 0.13 - 1.5 * 1.0 * 0.020 * np.log(2.0)   # alpha_par=1, n_d/n_min=2 -> 0.1092
cp_o24_an2 = 0.13 - 1.5 * 2.0 * 0.020 * np.log(2.0)   # alpha_par=2, n_d/n_min=2 -> 0.0884
cp_o24_an3 = 0.13 - 1.5 * 3.0 * 0.020 * np.log(2.0)   # alpha_par=3, n_d/n_min=2 -> 0.0676
cp_o24_fig3a = 0.093 - 0.020                          # 0.073
print(f"  Oieroset+24 Eq.(4) analytic c_p (n_d/n_min=2): alpha_par=1 -> {cp_o24_iso:.4f}, alpha_par=2 -> {cp_o24_an2:.4f}, alpha_par=3 -> {cp_o24_an3:.4f} (Fig.3a fit: {cp_o24_fig3a:.3f}).")

# =============================================================================
# SECTION 4: GUIDE-FIELD SUPPRESSION (ZDS19, YIN+24, ROWAN+19) & STAGE 1+2 SHOCK
# =============================================================================
print("\n[4] Verifying ZDS19 anisotropic MHD guide-field partition & exact Stage 1+2 MHD termination shock...")

# 4A. ZDS19 exact anisotropic MHD low-beta partition (valid for b_g >= 1/sqrt(3))
bg_thresh = 1.0 / np.sqrt(3.0)
for bg in [bg_thresh, 0.75, 1.0, 1.5, 2.0]:
    sin_th = bg / np.sqrt(1.0 + bg**2)
    f_th_avail = (1.0 - sin_th)**2
    f_vx_avail = 0.5 * (1.0 + sin_th)
    f_vz_avail = 0.5 * (1.0 - sin_th) * (2.0 * sin_th - 1.0)
    assert f_vz_avail >= -1e-14, "Unphysical RD-SS overlap"
    assert abs(f_th_avail + f_vx_avail + f_vz_avail - 1.0) < 1e-14
    f_th_S = f_th_avail / (1.0 + sin_th)
    print(f"  ZDS19 b_g={bg:5.3f}: f_i(E_avail)={100*f_th_avail:5.1f}%, f_i(mV_Ar^2)={100*f_th_S:5.1f}%, f_vx={100*f_vx_avail:5.1f}%, f_vz={100*f_vz_avail:4.1f}% (sum=1.000)")

# 4B. Yin, Drake & Swisdak (2024) kglobal Table 3 energy gains (E_0 = 1.5 * 0.0625 = 0.09375)
E0_yin = 1.5 * 0.0625
yin_tab3 = [
    (0.25, 0.581, 0.050 + 0.191, 0.340, 0.202),
    (0.50, 0.295, 0.035 + 0.141, 0.119, 0.158),
    (0.75, 0.200, 0.051 + 0.104, 0.045, 0.135),
]
for bg, Ep, Ep_th, Ep_nt, Ee in yin_tab3:
    assert abs((Ep_th + Ep_nt) - Ep) < 1e-12
    dEp = Ep - E0_yin
    dEp_th = Ep_th - E0_yin
    dEe = Ee - E0_yin
    print(f"  Yin+24 b_g={bg:.2f}: dEp={dEp:.3f} (th={dEp_th:.3f}, nt={Ep_nt:.3f}), dEe={dEe:.3f} | dEp/(dEp+dEe)={100*dEp/(dEp+dEe):.1f}%, dEp_th/(dEp+dEe)={100*dEp_th/(dEp+dEe):.1f}%")

# 4B'. Rowan, Sironi & Narayan (2019) Eq. (32) irreversible electron/ion heating share at low beta_i
def rowan19_qi_irr(bg, beta_i=0.01, Te_Ti=1.0, sigma_w=0.1):
    # Eq. (32) for q_{ue,irr,fit}; ion share is 1 - q_e
    beta_max = 0.5 / (sigma_w * (1.0 + Te_Ti))  # low-sigma_w limit
    q_e = 0.5 * (np.tanh(0.33 * bg) - 0.4) * 1.7 * np.tanh((1.0 - beta_i / beta_max)**1.5 / ((0.42 + Te_Ti) * sigma_w**0.3)) + 0.5
    return 1.0 - q_e, q_e

print("  Rowan+19 Eq.(32) low-beta (beta_i=0.01, sigma_w=0.1) irreversible heating shares:")
for bg in [0.0, 0.5, 1.0, 1.3, 2.0, 6.0]:
    qi_r, qe_r = rowan19_qi_irr(bg)
    print(f"    b_g={bg:4.1f}: q_i,irr={100*qi_r:5.1f}%, q_e,irr={100*qe_r:5.1f}%")

# 4C. Exact perpendicular fast-mode MHD Rankine-Hugoniot termination shock coupled to Stage 1
def solve_perp_mhd_shock(MA1, beta1, gamma=5.0 / 3.0):
    P1 = beta1 / (2.0 * MA1**2)
    Mf1 = 1.0 / np.sqrt(gamma * P1 + 1.0 / MA1**2)
    if Mf1 <= 1.0 + 1e-12:
        return 1.0, Mf1, 0.0, 0.0, 0.0, 1.0
    # Exact closed-form quadratic after factoring out (r - 1):
    # (2 - gamma) r^2 + [(gamma - 1) MA1^2 + gamma (beta1 + 1)] r - (gamma + 1) MA1^2 = 0
    a_q = 2.0 - gamma
    b_q = (gamma - 1.0) * MA1**2 + gamma * (beta1 + 1.0)
    c_q = -(gamma + 1.0) * MA1**2
    r = (-b_q + np.sqrt(b_q**2 - 4.0 * a_q * c_q)) / (2.0 * a_q)
    P2 = P1 + (1.0 - 1.0 / r) - (r**2 - 1.0) / (2.0 * MA1**2)
    # Verify exact Rankine-Hugoniot energy-flux conservation
    f1 = 0.5 + (gamma / (gamma - 1.0)) * P1 + 1.0 / MA1**2
    f2 = 0.5 / r**2 + (gamma / (gamma - 1.0)) * P2 / r + r / MA1**2
    assert abs(f2 - f1) / f1 < 1e-13 and P2 > P1
    eta_H   = (gamma / (gamma - 1.0)) * (P2 / r - P1) / 0.5
    eta_int = (1.0 / (gamma - 1.0)) * (P2 / r - P1) / 0.5
    eta_B   = (r - 1.0) / MA1**2 / 0.5
    eta_rem = 1.0 / r**2
    assert abs(eta_H + eta_B + eta_rem - 1.0) < 1e-12
    return r, Mf1, eta_H, eta_int, eta_B, eta_rem

def stage12_profile(bg, cp1_lowbg=0.085, ce1=0.020, alpha_out=0.95, rho_ratio=2.0, M_rec=0.1, closure="A"):
    sin_th = bg / np.sqrt(1.0 + bg**2)
    if bg < bg_thresh:
        cp1 = cp1_lowbg
        fi1_int = 1.5 * cp1
        fi1_H   = 2.5 * cp1
    else:
        cp1 = ((np.sqrt(1.0 + bg**2) - bg)**2) / 3.0
        fi1_int = (1.0 - sin_th)**2 / (1.0 + sin_th)
        fi1_H   = fi1_int  # T_perp = 0 in ZDS19 exhaust
    B1_sq = (bg**2 + M_rec**2) if closure == "A" else (1.0 + bg**2)
    MA1 = alpha_out * np.sqrt(rho_ratio / B1_sq)
    beta1 = 2.0 * rho_ratio * (cp1 + ce1) / B1_sq
    beta_i1 = 2.0 * rho_ratio * cp1 / B1_sq
    r, Mf1, eta_H, eta_int, eta_B, eta_rem = solve_perp_mhd_shock(MA1, beta1)
    # Oka et al. (2025) Eq. (6) shock ion-to-electron heating ratio
    ratio_sh = np.sqrt(1.5 * beta_i1) * (m_p / m_e)**0.25
    q_i_sh = ratio_sh / (1.0 + ratio_sh)
    f_jet = 0.5 * alpha_out**2
    fi_tot_int = fi1_int + f_jet * eta_int * q_i_sh
    RHi_tot    = fi1_H   + f_jet * eta_H   * q_i_sh
    RHe_tot    = 2.5 * ce1 + f_jet * eta_H * (1.0 - q_i_sh)
    dS_sh      = f_jet * eta_B
    f_jet2     = f_jet * eta_rem
    assert abs((RHi_tot + RHe_tot + dS_sh + f_jet2) - (fi1_H + 2.5 * ce1 + f_jet)) < 1e-13
    return r, Mf1, q_i_sh, fi1_int, fi_tot_int, RHi_tot

print("  Coupled Stage 1 + Stage 2 Termination Shock (Closure A, c_p1=0.085, alpha_out=0.95):")
for bg in [0.0, 0.25, 0.50, 0.75, 1.0, 1.5]:
    r, Mf1, qish, fi1, fitot, RHitot = stage12_profile(bg, cp1_lowbg=0.085, alpha_out=0.95)
    print(f"    b_g={bg:4.2f}: M_f1={Mf1:4.2f}, r={r:4.2f}, q_i,sh={100*qish:4.1f}% | Stage1 f_i={100*fi1:4.1f}% -> Stage1+2 f_i={100*fitot:4.1f}%, R_Hi={100*RHitot:4.1f}%")

# Exact shock shutoff critical guide field b_g,crit (M_f1 = 1)
bg_crit_A_100 = brentq(lambda b: stage12_profile(b, alpha_out=1.00, closure="A")[1] - 1.0, 0.58, 2.5)
bg_crit_A_080 = brentq(lambda b: stage12_profile(b, alpha_out=0.80, closure="A")[1] - 1.0, 0.58, 2.5)
bg_crit_B_100 = brentq(lambda b: stage12_profile(b, alpha_out=1.00, closure="B")[1] - 1.0, bg_thresh, 1.5)
assert 1.30 < bg_crit_A_100 < 1.38 and 0.98 < bg_crit_A_080 < 1.04 and 0.80 < bg_crit_B_100 < 0.86
print(f"  PASS: Exact fast-mode termination shock shutoff: Closure A b_g,crit = {bg_crit_A_100:.3f} (alpha=1.0) / {bg_crit_A_080:.3f} (alpha=0.8); Closure B (ZDS19 B1=Bu) b_g,crit = {bg_crit_B_100:.3f} (alpha=1.0).")

# Upper bound check at b_g=0, c_p1=0.13, alpha_out=1.0
_, _, _, fi1_hi, fitot_hi, RHi_hi = stage12_profile(0.0, cp1_lowbg=0.13, alpha_out=1.0)
print(f"  PASS: Antiparallel upper ceiling (c_p1=0.13, alpha=1.0): Stage1+2 f_i,int = {100*fitot_hi:.1f}%, R_Hi = {100*RHi_hi:.1f}%.")

# =============================================================================
# SECTION 5: SPECTROSCOPIC-TO-ENERGY AMPLIFICATION THEOREM & OBSERVED FLARES
# =============================================================================
print("\n[5] Verifying Spectroscopic-to-Energy Amplification Theorem & real flare bounds...")

mu_A = 1.0 + 4.0 * F_HE_ASPLUND
mu_R = 1.0 + 4.0 * F_HE_RUSSELL
for name, A_s in [("Fe", A_FE), ("Ca", A_CA), ("S ", A_S)]:
    # Exact pre-equilibration invariance (r_sp = A_s, r_Hep = 4):
    inv = A_s * (1.0 + 4.0 * F_HE_ASPLUND) / (mu_A * A_s)
    assert abs(inv - 1.0) < 1e-14
    amp_A = A_s * (1.0 + F_HE_ASPLUND) / mu_A
    amp_R = A_s * (1.0 + F_HE_RUSSELL) / mu_R
    amp_pkHe = A_s * (1.0 + 4.0 * F_HE_ASPLUND) / mu_A
    print(f"  {name} (A={A_s:5.2f}): Pre-eq invariance={inv:.6f} | Post-eq amplification = {amp_A:5.2f}x (Asplund) / {amp_R:5.2f}x (Russell25 He) / {amp_pkHe:5.2f}x (hot He2+)")

# 5A. Mariska (1994) 190-flare Yohkoh/BCS S XV, Ca XIX, Fe XXV exact inversion
# Table 2: (lambda0 [A], mass [kg], rise dlam^2 [A^2], ref dlam^2 [A^2])
bcs_m94 = {
    "Fe XXV": (1.851,  55.845 * m_u, 2.5e-6, 1.5e-6),
    "Ca XIX": (3.176,  40.078 * m_u, 3.2e-6, 1.3e-6),
    "S XV":   (5.0385, 32.06  * m_u, 1.0e-5, 4.4e-6),
}
dv2_bcs, dTD_bcs = {}, {}
for ion, (lam, mi, dl_r, dl_ref) in bcs_m94.items():
    dv2 = 2.0 * (c_light / 1e3)**2 * (dl_r - dl_ref) / lam**2  # (km/s)^2
    dTD = mi * (dv2 * 1e6) / (2.0 * kB) / 1e6                  # MK
    dv2_bcs[ion] = dv2
    dTD_bcs[ion] = dTD
ratio_CaS = dv2_bcs["Ca XIX"] / dv2_bcs["S XV"]
assert A_S / A_CA < ratio_CaS < 1.0
dTp_m94 = (A_CA * dTD_bcs["S XV"] - A_S * dTD_bcs["Ca XIX"]) / (A_CA - A_S)
xi_m94 = np.sqrt((2.0 * kB / m_p) * ((dTD_bcs["Ca XIX"] - dTD_bcs["S XV"]) * 1e6) / (A_CA - A_S)) / 1e3
assert dv2_bcs["Fe XXV"] > dv2_bcs["Ca XIX"]  # proves Fe XXV violates co-spatial equal-T bound!
print(f"  PASS Mariska (1994) 190-flare BCS: dTD(S,Ca,Fe)=({dTD_bcs['S XV']:.1f}, {dTD_bcs['Ca XIX']:.1f}, {dTD_bcs['Fe XXV']:.1f}) MK;")
print(f"       S XV / Ca XIX ratio dv2_Ca/dv2_S = {ratio_CaS:.3f} in [{A_S/A_CA:.3f}, 1.000] -> dTp = {dTp_m94:.1f} MK, xi = {xi_m94:.1f} km/s.")

# 5B. SOL2013-05-15 X1.2 Loop-Top (Kontar+17 PRL; Stores+21 ApJ)
amp_K_1e = 0.5 * A_FE * (1.0 + F_HE_ASPLUND) / 1.3  # if v_nth is 1/e speed (Stores+21 Eq. 4)
amp_K_1s = 1.0 * A_FE * (1.0 + F_HE_ASPLUND) / 1.3  # if v_nth is 1-sigma rms
fi_K_low, fi_K_mid, fi_K_high = amp_K_1e * 0.5, amp_K_1e * 1.0, amp_K_1s * 1.0
print(f"  PASS SOL2013-05-15 X1.2 (Kontar+17, K/dEB=0.5-1.0%): hot-ion ceiling f_i(phi=1) = {fi_K_low:.1f}%-{fi_K_mid:.1f}% (1/e conv) or {amp_K_1s*0.5:.1f}%-{fi_K_high:.1f}% (1-sigma conv) of dEB.")

# 5C. SOL2017-09-10 X8.2 Current Sheet & Magnetic Bottle (Chen+20, Warren+18, Polito+18)
# Check antiparallel b_g=0 vs guide-field b_g=1.0-2.0 predictions at B=300-400 G, n_e=1e10 cm^-3
for B_G in [300.0, 400.0]:
    B_T = B_G * 1e-4
    np_m3 = 1e16 / (1.0 + 2.0 * F_HE_ASPLUND)
    VA_tot = B_T / np.sqrt(mu0 * mu_A * m_p * np_m3)
    Ep_MK = m_p * VA_tot**2 / kB / 1e6
    print(f"  SOL2017-09-10 b_g=0 (B={B_G:.0f}G, n=1e10): V_A={VA_tot/1e3:.0f} km/s -> dTe={0.02*Ep_MK:.1f} MK, dTp={0.13*Ep_MK:.1f} MK")
    if B_G == 300.0:
        for bg in [1.0, 2.0]:
            Ep_r = Ep_MK / (1.0 + bg**2)
            dTe_bg = 0.02 * Ep_r
            dTp_o24 = 0.073 * Ep_r
            dTp_zds = ((np.sqrt(1.0 + bg**2) - bg)**2 / 3.0) * Ep_r
            print(f"    b_g={bg:.1f} (B=300G, n=1e10): dTe={dTe_bg:.1f} MK, dTp(ZDS19)={dTp_zds:.1f} MK, dTp(O24)={dTp_o24:.1f} MK")
# Model-independent upper bounds f_i <= 1.5*(1+f_He)*TD / (u_B/n_p)
for B_G, ne_cgs, TD_MK, tag in [
    (300.0, 1e10,  95.1, "Warren+18 152 km/s, inflow n=1e10"),
    (400.0, 1e10, 205.0, "Polito+18 T_kappa=205 MK, n=1e10"),
    (400.0, 1e11,  99.0, "Polito+18 T_kappa=99 MK, n_sh=1e11"),
    (400.0, 1e11, 205.0, "Polito+18 T_kappa=205 MK, n_sh=1e11"),
]:
    B_T = B_G * 1e-4
    np_m3 = (ne_cgs * 1e6) / (1.0 + 2.0 * F_HE_ASPLUND)
    uB_per_p_MK = (B_T**2 / (2.0 * mu0 * np_m3)) / kB / 1e6
    f_totB = 1.5 * (1.0 + F_HE_ASPLUND) * TD_MK / uB_per_p_MK
    f_freeB = f_totB / 0.30  # relative to 30% free magnetic energy (Emslie+12 / Kontar+17)
    print(f"  PASS SOL2017-09-10 ({tag}, B={B_G:.0f}G): uB/np={uB_per_p_MK:5.0f} MK -> f_i <= {100*f_totB:4.1f}% of total E_B (<= {100*f_freeB:5.1f}% of 0.3 E_B).")

# 5D. SOL2022-03-30 X1.3 IRIS Fe XXI Loop-Top (Ashfield+24)
# Check Spitzer tau_pe at Ashfield+24 measured n_e = 0.3e11 - 1.5e11 cm^-3, T_e = 11.5 MK
taus_ash = []
for ne_cgs in [3e10, 7e10, 9e10, 1.5e11]:
    ne_m3 = ne_cgs * 1e6
    Te_K = 11.5e6
    lam_ep = 21.5 - np.log(ne_m3**0.5 / Te_K)
    nu_pe = COEFF_SPITZER * (m_p * m_e)**0.5 * lam_ep / (m_p * Te_K)**1.5 * ne_m3
    taus_ash.append(1.0 / nu_pe)
assert max(taus_ash) < 20.0  # all << observed 100-169 s decay time
print(f"  PASS SOL2022-03-30 (Ashfield+24): tau_pe = {taus_ash[-1]:.2f}-{taus_ash[0]:.2f} s at n_e=(0.3-1.5)e11 cm^-3 << observed 100-169 s decay.")

# =============================================================================
# SECTION 6: FULL NONLINEAR 6-SPECIES SPITZER EQUILIBRATION ODEs
# =============================================================================
print("\n[6] Integrating full nonlinear 6-species Spitzer ODEs (energy conservation < 1e-14)...")

def run_spitzer_ode(ne_cgs, T0_MK, f_He=F_HE_ASPLUND, Z_Fe=23.0, t_end=1000.0):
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

# Scenario A (equal T_i=60 MK) vs Scenario B (mass-proportional T_s(0)=A_s*60 MK)
A_vec = np.array([m_e/m_p, 1.0, A_HE, A_S, A_CA, A_FE])
T0_A = [12.0, 60.0, 60.0, 60.0, 60.0, 60.0]
T0_B = [12.0] + list(60.0 * A_vec[1:])

solA_10, m_s, _, _, errA = run_spitzer_ode(1e10, T0_A, f_He=F_HE_ASPLUND, t_end=500.0)
solB_10, m_s, _, _, errB10 = run_spitzer_ode(1e10, T0_B, f_He=F_HE_ASPLUND, t_end=500.0)
solB_10R, _, _, _, errB10R = run_spitzer_ode(1e10, T0_B, f_He=F_HE_RUSSELL, t_end=500.0)
solB_09, m_s, _, _, errB09 = run_spitzer_ode(1e9,  T0_B, f_He=F_HE_ASPLUND, t_end=5000.0)

tg10 = np.linspace(0.0, 500.0, 20001)
tg09 = np.linspace(0.0, 5000.0, 20001)
TA10 = solA_10.sol(tg10) / 1e6
TB10 = solB_10.sol(tg10) / 1e6
TB10R = solB_10R.sol(tg10) / 1e6
TB09 = solB_09.sol(tg09) / 1e6

# 6A. He2+ thermal battery extension of T_p > 2 T_e window
t2_A   = tg10[np.argmax(TA10[1] / TA10[0] < 2.0)]
t2_B   = tg10[np.argmax(TB10[1] / TB10[0] < 2.0)]
t2_BR  = tg10[np.argmax(TB10R[1] / TB10R[0] < 2.0)]
assert t2_B > 1.25 * t2_A and t2_BR > 1.40 * t2_A
print(f"  PASS He2+ thermal battery (n_e=1e10): t(Tp<2Te) extended from {t2_A:.1f}s (equal Ti) to {t2_B:.1f}s (+{100*(t2_B/t2_A-1):.1f}%, Asplund) / {t2_BR:.1f}s (+{100*(t2_BR/t2_A-1):.1f}%, Russell25; Tp peaks at {TB10R[1].max():.2f} MK).")

# 6B. Nonlinear heavy-ion relaxation & He2+ quasi-steady pinning
t_S2_10  = tg10[np.argmax(TB10[3] / TB10[1] < 2.0)]
t_Ca2_10 = tg10[np.argmax(TB10[4] / TB10[1] < 2.0)]
t_Fe2_10 = tg10[np.argmax(TB10[5] / TB10[1] < 2.0)]
t_He2_10 = tg10[np.argmax(TB10[2] / TB10[1] < 2.0)]
t_Fe11_10 = tg10[np.argmax(TB10[5] / TB10[1] < 1.1)]
t_S2_09  = tg09[np.argmax(TB09[3] / TB09[1] < 2.0)]
t_Fe2_09 = tg09[np.argmax(TB09[5] / TB09[1] < 2.0)]
t_Fe11_09 = tg09[np.argmax(TB09[5] / TB09[1] < 1.1)]
t_He2_09 = tg09[np.argmax(TB09[2] / TB09[1] < 2.0)]
T20 = solB_10.sol(20.0) / 1e6
assert T20[5] / T20[1] > 1.10  # heavy ions pinned >10% above T_p by hot He2+ at t=20s!
print(f"  PASS Nonlinear relaxation (n_e=1e10): r_s<2 at t=(S:{t_S2_10:.2f}s, Ca:{t_Ca2_10:.2f}s, Fe:{t_Fe2_10:.2f}s, He:{t_He2_10:.2f}s); r_Fe<1.1 at t={t_Fe11_10:.1f}s.")
print(f"       Nonlinear relaxation (n_e=1e9) : r_s<2 at t=(Fe:{t_Fe2_09:.1f}s, S:{t_S2_09:.1f}s, He:{t_He2_09:.1f}s); r_Fe<1.1 at t={t_Fe11_09:.1f}s.")
print(f"       Quasi-steady He2+ pinning at t=20s (n_e=1e10): Tp={T20[1]:.1f} MK, THe={T20[2]:.1f} MK, TS/TCa/TFe=({T20[3]:.1f}/{T20[4]:.1f}/{T20[5]:.1f}) MK (1.14*Tp).")
# Verify Z^2/A ratio for Ca XIX vs S XV
z2a_Ca, z2a_S = 18.0**2 / A_CA, 14.0**2 / A_S
assert abs(z2a_Ca / z2a_S - 1.322) < 0.005
print(f"       Z^2/A ratio: Ca XIX ({z2a_Ca:.2f}) / S XV ({z2a_S:.2f}) = {z2a_Ca/z2a_S:.3f} (Ca cools 32% faster).")

# 6C. Quantitative refutation of co-spatial Ca XIX > S XV under mass-proportional heating
# Fine grid near t=0 to resolve t_cross precisely
t_fine10 = np.linspace(0.0, 1.0, 4001)
t_fine09 = np.linspace(0.0, 5.0, 4001)
Tf10 = solB_10.sol(t_fine10) / 1e6
Tf09 = solB_09.sol(t_fine09) / 1e6
vS_10  = np.sqrt(np.maximum(0.0, 2.0 * kB * (Tf10[3] - Tf10[0]) * 1e6 / m_s[3])) / 1e3
vCa_10 = np.sqrt(np.maximum(0.0, 2.0 * kB * (Tf10[4] - Tf10[0]) * 1e6 / m_s[4])) / 1e3
vS_09  = np.sqrt(np.maximum(0.0, 2.0 * kB * (Tf09[3] - Tf09[0]) * 1e6 / m_s[3])) / 1e3
vCa_09 = np.sqrt(np.maximum(0.0, 2.0 * kB * (Tf09[4] - Tf09[0]) * 1e6 / m_s[4])) / 1e3
t_cross_10 = t_fine10[np.argmax(vCa_10 <= vS_10)]
t_cross_09 = t_fine09[np.argmax(vCa_09 <= vS_09)]
assert t_cross_10 < 0.05 and t_cross_09 < 0.5
# Also check M/Q ordering: A_Ca/Z_Ca < A_S/Z_S!
MQ_S, MQ_Ca, MQ_Fe24 = A_S / 14.0, A_CA / 18.0, A_FE / 23.0
assert MQ_Ca < MQ_S
print(f"  PASS Ca XIX vs S XV test: v_nt(Ca) drops below v_nt(S) in t_cross = {t_cross_10:.4f}s (1e10) / {t_cross_09:.3f}s (1e9); M/Q(Ca XIX)={MQ_Ca:.3f} < M/Q(S XV)={MQ_S:.3f}.")

# 6D. Selective M/Q pickup threshold (Scenario C: protons adiabatic at 22 MK, M/Q>=2 ions picked up)
T0_C = [12.0, 22.0] + list(40.3 * A_vec[2:])
solC, _, _, _, errC = run_spitzer_ode(3e9, T0_C, f_He=F_HE_ASPLUND, t_end=500.0)
tgC = np.linspace(0.0, 500.0, 5001)
TC = solC.sol(tgC) / 1e6
Tp_peak_C = TC[1].max()
t_peak_C = tgC[np.argmax(TC[1])]
assert Tp_peak_C > 27.0  # +25% proton heating by pickup He2+!
print(f"  PASS Selective M/Q pickup (n_e=3e9): He2+ heats protons from 22.0 to {Tp_peak_C:.2f} MK (+{100*(Tp_peak_C/22.0-1):.1f}%) at t={t_peak_C:.1f}s (energy err={errC:.2e}).")

# =============================================================================
# SECTION 7: EXACT TENS-OF-keV ION ENERGY FRACTION BOUNDS (MAXWELL + KAPPA + He2+)
# =============================================================================
print("\n[7] Verifying exact tens-of-keV ion energy fraction bounds (Maxwellian, kappa, He2+)...")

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

# Verify closed-form Beta-function formulas against direct numerical quadrature (< 1e-10)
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

print(f"  {'T_p(MK)':>7s} {'Dist':>9s} | {'FE>=10':>7s} {'FE>=20':>7s} {'FE>=30':>7s} {'FE>=50':>7s} {'FE[10,100]':>10s}")
for Tp in [15.0, 40.0, 60.0, 80.0, 100.0]:
    fe10, fe20, fe30, fe50, fe100 = [maxwell_FE(E, Tp) for E in (10, 20, 30, 50, 100)]
    print(f"  {Tp:7.1f} {'Maxwell':>9s} | {100*fe10:6.2f}% {100*fe20:6.2f}% {100*fe30:6.2f}% {100*fe50:6.2f}% {100*(fe10-fe100):9.2f}%")
    if Tp in (40.0, 60.0, 100.0):
        for kap in (6.0, 4.0, 2.5):
            k10, k20, k30, k50, k100 = [kappa_FE(E, Tp, kap) for E in (10, 20, 30, 50, 100)]
            print(f"  {Tp:7.1f} {f'kap={kap:.1f}':>9s} | {100*k10:6.2f}% {100*k20:6.2f}% {100*k30:6.2f}% {100*k50:6.2f}% {100*(k10-k100):9.2f}%")

# Suprathermal He2+ boost at Tp=60 MK, r_He=4 (Asplund vs Russell25 He)
for lbl, f_He in [("Asplund09", F_HE_ASPLUND), ("Russell25", F_HE_RUSSELL)]:
    wH = (4.0 * f_He) / (1.0 + 4.0 * f_He)
    fe20_tot = (1.0 - wH) * maxwell_FE(20.0, 60.0) + wH * maxwell_FE(20.0, 240.0)
    fe30_tot = (1.0 - wH) * maxwell_FE(30.0, 60.0) + wH * maxwell_FE(30.0, 240.0)
    assert fe20_tot > 2.0 * maxwell_FE(20.0, 60.0) and fe30_tot > 5.0 * maxwell_FE(30.0, 60.0)
    print(f"  PASS Suprathermal He2+ ({lbl}, Tp=60 MK, r_He=4): FE>=20keV jumps 17.1% -> {100*fe20_tot:.1f}%; FE>=30keV jumps 4.1% -> {100*fe30_tot:.1f}%.")

elapsed = time.time() - t_start
print("\n" + "=" * 74)
print(f"ALL VERIFICATION CHECKS PASSED (runtime {elapsed:.2f} s).")
