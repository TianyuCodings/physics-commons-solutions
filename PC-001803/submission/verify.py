#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-001803 (PC-1803):
"Origin of the anomalous 78 MHz sky-averaged 21-cm absorption trough reported by EDGES"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access, no external file reads.
Reproduces and asserts every numerical claim, analytical identity, coupled ODE bound, ACT DR6 Neff
closure, EDGES multi-configuration coherence statistic, Extended Data Table 1 & 2 test, and
EDGES/SARAS 3 foreground-orthogonal subspace projection reported in SOLUTION.md.
"""
import base64
import csv
import hashlib
import io
import time
import zlib
import numpy as np
from scipy import stats
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, least_squares, minimize_scalar
from scipy.special import erf

T_START = time.time()

# ==============================================================================
# EMBEDDED OFFICIAL PUBLIC EDGES 2018 DATA RELEASE (ASU LoCo Lab)
# Source: https://loco.lab.asu.edu/edges/edges-data-release/
# Verified bit-for-bit via SHA-256 against figure1_plotdata.csv & figure2_plotdata.csv
# ==============================================================================
FIG1_SHA256 = "6eebf9cd0a73280c002f630406e6692d7408e59f37bec1aef3664ceaac1cb030"
FIG1_ZLIB_B64 = (
    "eNplmUmOLUkRRedItYdawCfkZt6zAISEmCExQAyg6gsQnaiCAayeY437e5koJ/Eiw8Ldrbl2r8XPf/j6z39//ft3//n2t7/6"
    "xX9/9+Xb33z98x//9K8v3/7+Z9/++se/cPuX3PwDP374+qPEr+/il8av7/n1t398//Wv8fMrP9Uf/OYnvTxFVMv8Ul5/frsV"
    "XVX/7/bctfXPT8sjq5WlX+RLG60/bawh+8tPeXltrfnF3to7z99rt+uzTRbHrvfx9CJiW3nKlLW7XagoLyj30q326LX6am1s"
    "tiRjbHtibPZhF1V5IKz8Eit9au+7+1p19aeq5sMqouL7KrKH5h792u1mGz3OVkt9REvd1d9c2aW/oPY2co92iRXP1alxMtWK"
    "k2cXsSekSvFlpbNGWPmlW3WdK04m+LGUxZH8vUNGLLol3WFXbmOHjnOVsR6O2Io/WnqZ7kxdRXscqviaccus21PLjsjVvdsz"
    "Z21r+bMT50boms6mb/bnXvUXjL0jhHWrPqNIi8iXNpe7x1KgXXM9t8y5HHGXCCUx0UdmW3345leJBOi1677W9dwabt3sKV8b"
    "tz2t1bZjo7hR/D2qbdVr3vPWXG6+pkRkieR4msyR5yTi6q4rU/dr7+fWmpiPR4dGiOsgKXFJbzPMt8YhxqzrWIvmLd/7eFgi"
    "Ql37mo8S3x3nXKOVCJduquLa73NvWu1MlqkRd9xhuYLrTmx2phj+uPa689aYbo51Bp44P9pZP55VnTOqSLbIMW95a6X50qxc"
    "XtOeNerS8POavCpqvy+Zx36sc2/Z9hcnziKubODZzWIQiTfmlDyr1LN/KTXvad3+glGynivnfeqoLawWf2FV1/Ep9r3lvd6r"
    "2++ddV2pWsyaBdjhaa50xZB5DpCnc0zYT11Z3ThEDNB6RGy3FcuMvk/ka94ZNWznzBqvouupkxSOjc9aJIy61nrSruURLF3Y"
    "+CiPjCz4iq9wve70UgV0Yh+A1z4lPzXOoCSG+gsAwgw9wEIRycyHFdyOdXWMfBWez4omLww0eMFuWfO6J7nL+06eaU9HSdmZ"
    "BgZvUVYA+CD4Qx6SJoJPODeYOmsdifFxgSdWhk6lngr2BoA5norQ61qKa3oCDQ+4MdCcgFWz6LmyxB1gjGbR489hCbmHrzho"
    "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"
)

FIG2_SHA256 = "f5cef464e8db8d113a257f32631ce315868e023146e0be6269b4f8a15ce6e052"
FIG2_ZLIB_B64 = (
    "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"
)

def load_embedded_csv(b64_str, expected_sha256):
    raw = zlib.decompress(base64.b64decode(b64_str))
    actual_sha = hashlib.sha256(raw).hexdigest()
    assert actual_sha == expected_sha256, f"SHA-256 mismatch: {actual_sha} != {expected_sha256}"
    reader = csv.reader(io.StringIO(raw.decode("utf-8")))
    header = next(reader)
    data = np.array([list(map(float, row)) for row in reader], dtype=float)
    return header, data

# ==============================================================================
# PHYSICAL CONSTANTS (CODATA 2018 / CGS) & COSMOLOGICAL PARAMETERS
# ==============================================================================
c_cgs = 2.99792458e10
h_cgs = 6.62607015e-27
hbar_cgs = h_cgs / (2.0 * np.pi)
kB_cgs = 1.380649e-16
eV_erg = 1.602176634e-12
MeV_erg = 1e6 * eV_erg
m_e_g = 9.1093837015e-28
m_p_g = 1.67262192369e-24
m_H_g = 1.6735575e-24
G_cgs = 6.67430e-8
sigma_T = 6.6524587321e-25
alpha_em = 7.2973525693e-3
a_rad = 7.56573325e-15
Mpc_cm = 3.08567758149e24
nu_21 = 1.420405751768e9
A_21 = 2.86888e-15
T_star = h_cgs * nu_21 / kB_cgs
T_CMB0 = 2.7255
E_ion_H = 13.598434 * eV_erg
E_Lya = 10.1988 * eV_erg
Lambda_2s = 8.22458
nu_Lya = E_Lya / h_cgs
m_e_MeV = m_e_g * c_cgs**2 / MeV_erg

COSMOLOGIES = {
    "Planck15": dict(ombh2=0.02226, omch2=0.1186, h=0.6781, Yp=0.2453),
    "Planck18": dict(ombh2=0.02237, omch2=0.1200, h=0.6736, Yp=0.2454),
    "ACT_DR6":  dict(ombh2=0.02260, omch2=0.1180, h=0.6822, Yp=0.2454),
}

def make_cosmo(name="Planck18"):
    p = COSMOLOGIES[name].copy()
    H0 = p["h"] * 100.0 * 1e5 / Mpc_cm
    rho_c0 = 3.0 * H0**2 / (8.0 * np.pi * G_cgs)
    p["H0"] = H0
    p["rho_c0"] = rho_c0
    p["Omega_b"] = p["ombh2"] / p["h"]**2
    p["Omega_c"] = p["omch2"] / p["h"]**2
    p["Omega_m"] = p["Omega_b"] + p["Omega_c"]
    rho_gamma0 = a_rad * T_CMB0**4 / c_cgs**2
    p["Omega_r"] = (rho_gamma0 / rho_c0) * (1.0 + 3.044 * (7.0 / 8.0) * (4.0 / 11.0)**(4.0 / 3.0))
    p["Omega_L"] = 1.0 - p["Omega_m"] - p["Omega_r"]
    p["rho_b0"] = p["Omega_b"] * rho_c0
    p["rho_c0_dm"] = p["Omega_c"] * rho_c0
    p["n_H0"] = p["rho_b0"] * (1.0 - p["Yp"]) / m_H_g
    p["f_He"] = p["Yp"] / (4.0 * (1.0 - p["Yp"]))
    p["K_21"] = 16.0 * np.pi * nu_21**3 / (3.0 * c_cgs**3 * p["n_H0"])
    return p

def H_of_z(z, cosmo):
    zp1 = 1.0 + z
    return cosmo["H0"] * np.sqrt(cosmo["Omega_r"]*zp1**4 + cosmo["Omega_m"]*zp1**3 + cosmo["Omega_L"])

def flat_gauss(nu, A, nu0, w, tau):
    B = (4.0 * (nu - nu0)**2 / w**2) * np.log(-np.log((1.0 + np.exp(-tau)) / 2.0) / tau)
    return -A * (1.0 - np.exp(-tau * np.exp(B))) / (1.0 - np.exp(-tau))

def edges_abs_profile(z, A=0.50, nu0=78.1, w=18.7, tau=7.0):
    nu = (nu_21 / 1e6) / (1.0 + z)
    return -flat_gauss(nu, A, nu0, w, tau)

def alpha_B_recfast(T):
    t = max(T, 0.1) * 1e-4
    return 1.14 * 1e-13 * 4.309 * t**(-0.6166) / (1.0 + 0.6703 * t**0.5300)

def T21_opt_mK(z, Tb, xe, cosmo):
    nH = cosmo["n_H0"] * (1.0 + z)**3
    H = H_of_z(z, cosmo)
    Tcmb = T_CMB0 * (1.0 + z)
    tau21 = (3.0 * c_cgs**3 * nH * (1.0 - xe) * A_21 * T_star) / (32.0 * np.pi * nu_21**3 * H * Tb)
    return 1e3 * ((Tb - Tcmb) / (1.0 + z)) * (1.0 - np.exp(-tau21))

def Tb_max_for_T21(z, T21_target_mK, cosmo, xe=2.1e-4):
    return brentq(lambda Tb: T21_opt_mK(z, Tb, xe, cosmo) - T21_target_mK, 0.2, 40.0)

def solve_thermal_history(m_MeV, f_chi, eps, cosmo, V0_kms=0.0,
                          cmb21_kw=None, include_ann=False, z_start=3000.0, z_end=14.5, rtol=1e-6):
    """
    Two-stage BDF integrator for coupled Recfast ionization + baryon/mDM temperatures & relative velocity
    (Kovetz et al. 2018 Eqs. 1-4, 8; Venumadhav et al. 2018 Eq. 18 & App. A Eqs. A1-A18).
    Stage 1: z_start -> z_rec=1600 (ionized Saha plasma, pre-recombination DM coupling).
    Stage 2: z_rec=1600 -> z_end (full Recfast x_e, T_b, T_chi, V_chib + optional CMB-21cm & ann heating).
    """
    m_chi_g = m_MeV * MeV_erg / c_cgs**2
    mu_e = m_chi_g * m_e_g / (m_chi_g + m_e_g)
    mu_p = m_chi_g * m_p_g / (m_chi_g + m_p_g)
    f_He = cosmo["f_He"]
    n_H0 = cosmo["n_H0"]
    rho_c0_dm = cosmo["rho_c0_dm"]
    rho_b0 = cosmo["rho_b0"]
    K_21 = cosmo["K_21"]
    H0 = cosmo["H0"]; Om_r = cosmo["Omega_r"]; Om_m = cosmo["Omega_m"]; Om_L = cosmo["Omega_L"]

    pref_e = 2.0 * np.pi * alpha_em**2 * eps**2 * hbar_cgs**2 / (mu_e**2 * c_cgs**2) if eps > 0 else 0.0
    pref_p = 2.0 * np.pi * alpha_em**2 * eps**2 * hbar_cgs**2 / (mu_p**2 * c_cgs**2) if eps > 0 else 0.0
    if include_ann and eps > 0 and m_MeV > m_e_MeV:
        rat = (m_e_MeV / m_MeV)**2
        sigv_ann = (np.pi * alpha_em**2 * eps**2 * hbar_cgs**2 / (m_chi_g**2 * c_cgs)) * np.sqrt(1.0 - rat) * (1.0 + 0.5 * rat)
    else:
        sigv_ann = 0.0

    sqrt_2_pi = np.sqrt(2.0 / np.pi)
    inv_sqrt2 = 1.0 / np.sqrt(2.0)
    c4 = c_cgs**4
    c_xi_den = 4.0 * np.pi * eps**2 * alpha_em**3 * (hbar_cgs * c_cgs)**3 if eps > 0 else 1.0
    ce_fac = m_e_g * m_chi_g * c4 / (m_chi_g + m_e_g)**2
    cp_fac = m_p_g * m_chi_g * c4 / (m_chi_g + m_p_g)**2
    comp_pref = 8.0 * sigma_T * a_rad / (3.0 * m_e_g * c_cgs)
    lam_pref = (2.0 * np.pi * m_e_g * kB_cgs / h_cgs**2)**1.5
    KH_pref = c_cgs**3 / (8.0 * np.pi * nu_Lya**3)
    drag_mass_fac = (1.0 + f_chi * rho_c0_dm / rho_b0) * c4

    def dm_terms(z, zp1, xe, Tb, Tchi, V, H, nH):
        if eps <= 0.0 or f_chi <= 0.0:
            return 0.0, 0.0, 0.0
        arg_xi = 9.0 * (kB_cgs * Tb)**3 / (c_xi_den * max(xe * nH, 1e-30))
        xi = np.log(max(arg_xi, 10.0))
        sig0_e = pref_e * xi
        sig0_p = pref_p * xi
        n_chi_tot = (rho_c0_dm / m_chi_g) * zp1**3

        u_e = np.sqrt(kB_cgs * Tb / m_e_g + kB_cgs * Tchi / m_chi_g)
        u_p = np.sqrt(kB_cgs * Tb / m_p_g + kB_cgs * Tchi / m_chi_g)
        if V == 0.0:
            dT_e = sqrt_2_pi * kB_cgs * (Tchi - Tb)
            sum_com = ce_fac * sig0_e / (u_e**3) + cp_fac * sig0_p / (u_p**3)
            sum_Qdot_b = xe * f_chi * n_chi_tot * sum_com * dT_e
            sum_qdot_chi = -(xe * nH) * sum_com * dT_e
            dV_dm = 0.0
        else:
            sum_Qdot_b = 0.0; sum_qdot_chi = 0.0; sum_drag = 0.0
            for (m_t, sig0_t, cf, u_th) in ((m_e_g, sig0_e, ce_fac, u_e), (m_p_g, sig0_p, cp_fac, u_p)):
                r = V / u_th
                if r < 1e-4:
                    exp_fac = 1.0 - 0.5 * r * r
                    F_over_r = sqrt_2_pi * (r * r / 3.0) * (1.0 - 0.3 * r * r)
                    F_over_r2 = sqrt_2_pi * (r / 3.0) * (1.0 - 0.3 * r * r)
                else:
                    exp_fac = np.exp(-0.5 * r * r)
                    F_r = erf(r * inv_sqrt2) - sqrt_2_pi * r * exp_fac
                    F_over_r = F_r / r
                    F_over_r2 = F_r / (r * r)
                com = cf * sig0_t / (u_th**3)
                dT_t = sqrt_2_pi * kB_cgs * (Tchi - Tb) * exp_fac
                sum_Qdot_b += xe * f_chi * n_chi_tot * com * (dT_t + m_chi_g * u_th * u_th * F_over_r)
                sum_qdot_chi += (xe * nH) * com * (-dT_t + m_t * u_th * u_th * F_over_r)
                sum_drag += (m_t * sig0_t / (m_t + m_chi_g)) * (F_over_r2 / (u_th * u_th))
            dV_dm = drag_mass_fac * nH * xe * sum_drag / H

        dTb_dm = -sum_Qdot_b / (1.5 * (1.0 + f_He + xe) * kB_cgs * H)
        dTchi_dm = -sum_qdot_chi / (1.5 * kB_cgs * H)
        if sigv_ann > 0.0 and z < 1000.0:
            E_ann_Tb = (f_chi**2 * n_chi_tot**2 * sigv_ann * m_chi_g * c_cgs**2) / (3.0 * nH * H * kB_cgs)
            dTb_dm -= E_ann_Tb / (1.0 + f_He + xe)
        return dTb_dm, dTchi_dm, dV_dm

    z_rec = 1600.0
    if z_start > z_rec and eps > 0.0 and f_chi > 0.0:
        def rhs_high(ln_zp1, y):
            zp1 = np.exp(ln_zp1); z = zp1 - 1.0
            Tb = max(y[0], 1e-4); Tchi = max(y[1], 0.0); V = max(y[2], 0.0)
            H = H0 * np.sqrt(Om_r*zp1**4 + Om_m*zp1**3 + Om_L)
            nH = n_H0 * zp1**3; Tcmb = T_CMB0 * zp1
            xe = 1.0 + (f_He if z > 2500.0 else 0.0)
            Gamma_C = comp_pref * (Tcmb**4) * xe / (1.0 + f_He + xe)
            dTb_dm, dTchi_dm, dV_dm = dm_terms(z, zp1, xe, Tb, Tchi, V, H, nH)
            return [2.0*Tb - (Gamma_C/H)*(Tcmb - Tb) + dTb_dm, 2.0*Tchi + dTchi_dm, V + dV_dm]

        sol1 = solve_ivp(rhs_high, (np.log(1.0 + z_start), np.log(1.0 + z_rec)),
                         [T_CMB0*(1.0 + z_start), 0.0, V0_kms*1e5],
                         method="BDF", rtol=rtol, atol=[1e-4, 1e-4, 1e-2])
        Tb_rec, Tchi_rec, V_rec = sol1.y[:, -1]
    else:
        z_rec = min(z_start, z_rec)
        Tb_rec, Tchi_rec, V_rec = T_CMB0*(1.0 + z_rec), 0.0, V0_kms*1e5

    T_r = T_CMB0 * (1.0 + z_rec); nH_r = n_H0 * (1.0 + z_rec)**3
    S_r = lam_pref * (T_r**1.5) * np.exp(-E_ion_H / (kB_cgs * T_r)) / nH_r
    xe_rec = 0.5 * (-S_r + np.sqrt(S_r*S_r + 4.0*S_r))

    def rhs_low(ln_zp1, y):
        zp1 = np.exp(ln_zp1); z = zp1 - 1.0
        xe = max(min(y[0], 1.0), 1e-10)
        Tb = max(y[1], 1e-4); Tchi = max(y[2], 0.0); V = max(y[3], 0.0)
        H = H0 * np.sqrt(Om_r*zp1**4 + Om_m*zp1**3 + Om_L)
        nH = n_H0 * zp1**3; Tcmb = T_CMB0 * zp1
        if z > 400.0:
            aB = alpha_B_recfast(Tb)
            bB = alpha_B_recfast(Tcmb) * lam_pref * (Tcmb**1.5) * np.exp(-E_ion_H / (4.0 * kB_cgs * Tcmb))
            Kn1s = (KH_pref / H) * max(1.0 - xe, 1e-15) * nH
            C_p = (1.0 + Kn1s * Lambda_2s) / (1.0 + Kn1s * (Lambda_2s + bB))
            dxe = (C_p / H) * (aB * xe * xe * nH - bB * (1.0 - xe) * np.exp(-E_Lya / (kB_cgs * Tcmb)))
        else:
            dxe = (1.0 / H) * alpha_B_recfast(Tb) * xe * xe * nH
        Gamma_C = comp_pref * (Tcmb**4) * xe / (1.0 + f_He + xe)
        dTb_dm, dTchi_dm, dV_dm = dm_terms(z, zp1, xe, Tb, Tchi, V, H, nH)
        dTb = 2.0*Tb - (Gamma_C/H)*(Tcmb - Tb) + dTb_dm
        if cmb21_kw is not None and z < 35.0:
            dTb -= (K_21 / ((1.0 + f_He + xe) * zp1 * zp1)) * edges_abs_profile(z, **cmb21_kw)
        return [dxe, dTb, 2.0*Tchi + dTchi_dm, V + dV_dm]

    return solve_ivp(rhs_low, (np.log(1.0 + z_rec), np.log(1.0 + z_end)),
                     [xe_rec, Tb_rec, Tchi_rec, V_rec],
                     method="BDF", rtol=rtol, atol=[1e-9, 1e-5, 1e-5, 1e-2], dense_output=True)

def min_T21_over_eps(m_MeV, f_chi, z_eval, cosmo, cmb21_kw=None, include_ann=False,
                     eps_bounds=None, n_grid=5, rtol=1e-5):
    if eps_bounds is None:
        c_est = np.log10(3.0e-5 * (m_MeV / 10.0)**0.45)
        eps_bounds = (c_est - 0.65, c_est + 0.65)
    def obj(log10_eps):
        sol = solve_thermal_history(m_MeV, f_chi, 10.0**log10_eps, cosmo,
                                    cmb21_kw=cmb21_kw, include_ann=include_ann,
                                    z_end=min(z_eval - 0.3, 15.0), rtol=rtol)
        xe, Tb, _, _ = sol.sol(np.log(1.0 + z_eval))
        return T21_opt_mK(z_eval, Tb, xe, cosmo)
    grid = np.linspace(eps_bounds[0], eps_bounds[1], n_grid)
    vals = [obj(g) for g in grid]
    idx = int(np.argmin(vals))
    lo = grid[max(0, idx - 1)]
    hi = grid[min(len(grid) - 1, idx + 1)]
    res = minimize_scalar(obj, bounds=(lo, hi), method="bounded", options={"xatol": 1.2e-2})
    return res.fun, 10.0**res.x

def find_fmin_fast(m_MeV, T21_target_mK, z_eval, cosmo, f_guess, eps_guess,
                   cmb21_kw=None, include_ann=False):
    """Computes exact root f_min via brentq with tight local eps optimization + high-prec verification."""
    c_e = np.log10(eps_guess)
    def g(f_chi):
        val, _ = min_T21_over_eps(m_MeV, f_chi, z_eval, cosmo, cmb21_kw=cmb21_kw,
                                  include_ann=include_ann, eps_bounds=(c_e - 0.25, c_e + 0.25),
                                  n_grid=3, rtol=2e-5)
        return val - T21_target_mK
    f_lo = f_guess * 0.85
    f_hi = f_guess * 1.15
    while g(f_lo) < 0: f_lo *= 0.7
    while g(f_hi) > 0: f_hi *= 1.3
    f_root = brentq(g, f_lo, f_hi, xtol=1e-7, rtol=8e-4)
    # Final wide-range high-precision verification at root
    t21_chk, eps_opt = min_T21_over_eps(m_MeV, f_root, z_eval, cosmo, cmb21_kw=cmb21_kw,
                                        include_ann=include_ann, eps_bounds=(c_e - 0.8, c_e + 0.8),
                                        n_grid=5, rtol=1e-7)
    assert abs(t21_chk - T21_target_mK) < 1.0, f"Root check failed: {t21_chk} vs {T21_target_mK}"
    return f_root, eps_opt, t21_chk

# ==============================================================================
# PART A: MODEL-INDEPENDENT CMB-21cm HEATING IDENTITY, HEAT-CAPACITY BOUND,
#         COUPLED mDM ODEs, AND 2025 ACT DR6 Neff CLOSURE
# ==============================================================================
print("=" * 78)
print("PART A: MODEL-INDEPENDENT CMB-21cm THERMODYNAMIC CLOSURE & ACT DR6 mDM BOUNDS")
print("=" * 78)

c15 = make_cosmo("Planck15")
c18 = make_cosmo("Planck18")
cACT = make_cosmo("ACT_DR6")

# A1. Theorem 1: Machine-precision numerical verification of BOTH Rayleigh-Jeans & exact beyond-RJ identity
rng_id = np.random.default_rng(42)
max_rel_err_rj = 0.0
max_rel_err_ex = 0.0
for _ in range(1000):
    z = rng_id.uniform(10.0, 30.0)
    Ts = rng_id.uniform(0.5, 40.0)
    Tr = T_CMB0 * (1.0 + z) * rng_id.uniform(1.0, 5.0)
    xHI = rng_id.uniform(0.2, 1.0)
    H = H_of_z(z, c18) * rng_id.uniform(0.5, 2.0)
    nH = c18["n_H0"] * (1.0 + z)**3
    # Rayleigh-Jeans form (Venumadhav et al. 2018 Eqs. 2, 15-18):
    tau21 = (3.0 * c_cgs**3 * nH * xHI * A_21 * T_star) / (32.0 * np.pi * nu_21**3 * H * Ts)
    x_cmb = (1.0 - np.exp(-tau21)) / tau21
    dTb = x_cmb * (tau21 / (1.0 + z)) * (Ts - Tr)
    Ecmb_Tk_micro = (xHI * A_21 / (2.0 * H)) * x_cmb * (Tr / Ts - 1.0) * T_star
    Ecmb_Tk_id = (c18["K_21"] / (1.0 + z)**2) * (-dTb)
    max_rel_err_rj = max(max_rel_err_rj, abs(Ecmb_Tk_micro - Ecmb_Tk_id) / abs(Ecmb_Tk_micro))
    # Exact beyond-Rayleigh-Jeans form (full Bose-Einstein f_s, f_R & exact hyperfine populations):
    xs, xr = T_star / Ts, T_star / Tr
    fs, fr = 1.0 / np.expm1(xs), 1.0 / np.expm1(xr)
    tau21_ex = (3.0 * c_cgs**3 * nH * xHI * A_21 / (8.0 * np.pi * nu_21**3 * H)) * (-np.expm1(-xs)) / (1.0 + 3.0 * np.exp(-xs))
    x_cmb_ex = -np.expm1(-tau21_ex) / tau21_ex
    dTb_ex = (T_star / (1.0 + z)) * (fs - fr) * x_cmb_ex * tau21_ex  # radio RJ brightness temperature (c^2/2nu^2 kB) Delta I_nu
    Ecmb_Tk_ex_micro = (2.0 / 3.0) * (xHI * A_21 / H) * (3.0 * (-np.expm1(-xs)) / (1.0 + 3.0 * np.exp(-xs))) * x_cmb_ex * (fr - fs) * T_star
    Ecmb_Tk_ex_id = (c18["K_21"] / (1.0 + z)**2) * (-dTb_ex)
    max_rel_err_ex = max(max_rel_err_ex, abs(Ecmb_Tk_ex_micro - Ecmb_Tk_ex_id) / abs(Ecmb_Tk_ex_micro))
assert max_rel_err_rj < 1e-14 and max_rel_err_ex < 1e-14
print(f"[A1] Theorem 1 identity check (1000 random states): RJ rel err = {max_rel_err_rj:.2e}, exact beyond-RJ rel err = {max_rel_err_ex:.2e}")
print(f"     K_21: Planck15={c15['K_21']:.2f}, Planck18={c18['K_21']:.2f}, ACT_DR6={cACT['K_21']:.2f}")

kw_500 = dict(A=0.50, nu0=78.1, w=18.7, tau=7.0)
kw_530 = dict(A=0.53, nu0=78.1, w=18.7, tau=7.0)
kw_300 = dict(A=0.30, nu0=78.1, w=18.7, tau=7.0)
kw_300_min = dict(A=0.30, nu0=79.0, w=17.0, tau=12.0)

fHe_xe = c18["f_He"] + 2.1e-4
rate_500_17 = (c18["K_21"] / ((1.0 + fHe_xe) * 18.2**2)) * edges_abs_profile(17.2, **kw_500)
dT_rad = {}
for name_k, kw in [("A050", kw_500), ("A030", kw_300), ("A030_min", kw_300_min)]:
    dT_rad[name_k] = {}
    for zv in [18.0, 17.2, 16.0, 15.0]:
        val, _ = quad(lambda zp: (c18["K_21"] / ((1.0 + fHe_xe) * (1.0 + zp)**5)) * edges_abs_profile(zp, **kw),
                      zv, 35.0, epsabs=1e-10, epsrel=1e-10)
        dT_rad[name_k][zv] = (1.0 + zv)**2 * val
print(f"     |(1+z)dTk/dz|(z=17.2, A=0.50 K) = {rate_500_17:.2f} K")
print(f"     Delta T_k^rad (A=0.50 K) at z=17.2, 16.0, 15.0: +{dT_rad['A050'][17.2]:.3f}, +{dT_rad['A050'][16.0]:.3f}, +{dT_rad['A050'][15.0]:.3f} K")
print(f"     Delta T_k^rad (A=0.30 K) at z=17.2, 16.0, 15.0: +{dT_rad['A030'][17.2]:.3f}, +{dT_rad['A030'][16.0]:.3f}, +{dT_rad['A030'][15.0]:.3f} K")
assert abs(rate_500_17 - 13.13) < 0.05
assert abs(dT_rad["A050"][17.2] - 1.304) < 0.005 and abs(dT_rad["A050"][16.0] - 2.029) < 0.005

# A2. Baseline LCDM & Theorem 2 (Cross-section-independent heat-capacity mass ceiling)
sol_lcdm = solve_thermal_history(10.0, 0.0, 0.0, c18, rtol=1e-7)
xe17_l, Tb17_l, _, _ = sol_lcdm.sol(np.log(18.2))
xe16_l, Tb16_l, _, _ = sol_lcdm.sol(np.log(17.0))
xe20_l, Tb20_l, _, _ = sol_lcdm.sol(np.log(21.0))
xe15_l, Tb15_l, _, _ = sol_lcdm.sol(np.log(16.0))
t21_17_l = T21_opt_mK(17.2, Tb17_l, xe17_l, c18)
print(f"\n[A2] LCDM baseline (Planck18): Tb(20)={Tb20_l:.3f} K, Tb(17.2)={Tb17_l:.3f} K (T21={t21_17_l:.1f} mK), Tb(15)={Tb15_l:.3f} K")
assert abs(Tb20_l - 9.27) < 0.05 and abs(Tb15_l - 5.44) < 0.05

conv_eta_to_f_per_MeV = (c18["Omega_b"] * (1.0 - c18["Yp"]) / c18["Omega_c"]) * (MeV_erg / (m_H_g * c_cgs**2))
hc_results = {}
for lbl, targ_mK, z_ev, dtr in [
    ("A050_z172_noCMB", -500.0, 17.2, 0.0),
    ("A050_z172_CMB",   -500.0, 17.2, dT_rad["A050"][17.2]),
    ("A050_z160_noCMB", -500.0, 16.0, 0.0),
    ("A050_z160_CMB",   -500.0, 16.0, dT_rad["A050"][16.0]),
    ("A030_z172_CMB",   -300.0, 17.2, dT_rad["A030"][17.2]),
    ("A030_z160_CMB",   -300.0, 16.0, dT_rad["A030"][16.0]),
]:
    xe_l, Tb_l, _, _ = sol_lcdm.sol(np.log(1.0 + z_ev))
    Tb_req = Tb_max_for_T21(z_ev, targ_mK, c18, xe_l)
    eta_min = (1.0 + c18["f_He"] + xe_l) * ((Tb_l + dtr) / Tb_req - 1.0)
    f_pct_per_MeV = eta_min * conv_eta_to_f_per_MeV * 100.0
    mmax_100_GeV = 100.0 / f_pct_per_MeV / 1e3
    mmax_04_MeV = 0.4 / f_pct_per_MeV
    hc_results[lbl] = (Tb_req, eta_min, f_pct_per_MeV, mmax_100_GeV, mmax_04_MeV)
    print(f"     Theorem 2 [{lbl:15s}]: Tb_max={Tb_req:.3f} K, eta>={eta_min:.3f}, "
          f"f/m>={f_pct_per_MeV:.5f}%/MeV, m_max(100%)={mmax_100_GeV:.2f} GeV, m_max(0.4%)={mmax_04_MeV:.2f} MeV")
assert hc_results["A050_z172_CMB"][3] < 3.60 and hc_results["A050_z160_CMB"][3] < 3.15
# Check finite-(T_*/4T_s) beyond-RJ optical-depth shift on Tb_max inversion at A=0.50 K:
for zv_chk in [17.2, 16.0]:
    xe_l = sol_lcdm.sol(np.log(1.0 + zv_chk))[0]
    Tb_rj = Tb_max_for_T21(zv_chk, -500.0, c18, xe_l)
    def _T21_planck_mK(Tb):
        nH = c18["n_H0"] * (1.0 + zv_chk)**3
        H = H_of_z(zv_chk, c18)
        Tcmb = T_CMB0 * (1.0 + zv_chk)
        xs, xr = T_star / Tb, T_star / Tcmb
        tau_ex = (3.0 * c_cgs**3 * nH * (1.0 - xe_l) * A_21 / (8.0 * np.pi * nu_21**3 * H)) * (-np.expm1(-xs)) / (1.0 + 3.0 * np.exp(-xs))
        return 1e3 * (T_star / (1.0 + zv_chk)) * (1.0 / np.expm1(xs) - 1.0 / np.expm1(xr)) * (-np.expm1(-tau_ex))
    Tb_ex = brentq(lambda Tb: _T21_planck_mK(Tb) - (-500.0), 0.2, 40.0)
    rel_shift = (Tb_ex - Tb_rj) / Tb_rj * 100.0
    print(f"     Beyond-RJ Tb_max check (A=0.50 K, z={zv_chk}): RJ={Tb_rj:.4f} K vs Planck={Tb_ex:.4f} K ({rel_shift:+.3f}%)")
    assert abs(rel_shift) < 0.7

# A3. Validation of coupled ODE against Kovetz et al. (2018) Fig. 4 (Planck15, m=10 MeV, f=1%, 0.4%, 0.115%)
print("\n[A3] Validation against Kovetz et al. (2018) Fig. 4 (Planck15, m=10 MeV, no CMB-21cm):")
for f_pct, eps_v, kovetz_approx in [(1.0, 1.5e-5, -770.0), (1.0, 1e-4, -490.0), (0.4, 2.3e-5, -490.0), (0.115, 3.2e-5, -304.0)]:
    s_k = solve_thermal_history(10.0, f_pct / 100.0, eps_v, c15, rtol=1e-7)
    xe_k, Tb_k, _, _ = s_k.sol(np.log(18.2))
    t21_k = T21_opt_mK(17.2, Tb_k, xe_k, c15)
    print(f"     f={f_pct:5.3f}%, eps={eps_v:.1e}: ODE T21={t21_k:6.1f} mK (Kovetz Fig. 4 ~ {kovetz_approx:.0f} mK)")
    assert abs(t21_k - kovetz_approx) < 15.0

# A4. Coupled-ODE mDM f_min(m_chi) & m_max(f=0.4%, 0.2%) WITH CMB-21cm heating (Planck18 + ACT DR6)
print("\n[A4] Coupled-ODE mDM lower-fraction slopes f_min/m_chi and mass ceilings m_max:")
root_specs = [
    ("NoCMB_300_z172_m10",      10.0, -300.0, 17.2, c18, 0.00105, 3.8e-5, None,       False),
    ("NoCMB_500_z172_m10",      10.0, -500.0, 17.2, c18, 0.00393, 2.3e-5, None,       False),
    ("CMB300_z172_m3",           3.0, -300.0, 17.2, c18, 0.00050, 2.1e-5, kw_300,     False),
    ("CMB300_z172_m10",         10.0, -300.0, 17.2, c18, 0.00168, 3.5e-5, kw_300,     False),
    ("CMB300_z172_m20",         20.0, -300.0, 17.2, c18, 0.00340, 4.6e-5, kw_300,     False),
    ("CMB300_z160_m10",         10.0, -300.0, 16.0, c18, 0.00196, 3.5e-5, kw_300,     False),
    ("CMB300_z160_ann_m10",     10.0, -300.0, 16.0, c18, 0.00197, 3.4e-5, kw_300,     True),
    ("CMB300_minDur_z172_m10",  10.0, -300.0, 17.2, c18, 0.00158, 3.5e-5, kw_300_min, False),
    ("CMB300_minDur_z160_m10",  10.0, -300.0, 16.0, c18, 0.00187, 3.4e-5, kw_300_min, False),
    ("CMB500_z172_m3",           3.0, -500.0, 17.2, c18, 0.00231, 1.4e-5, kw_500,     False),
    ("CMB500_z172_m10",         10.0, -500.0, 17.2, c18, 0.00776, 2.4e-5, kw_500,     False),
    ("CMB500_z172_ann_m10",     10.0, -500.0, 17.2, c18, 0.00799, 2.1e-5, kw_500,     True),
    ("CMB500_z160_m10",         10.0, -500.0, 16.0, c18, 0.00900, 3.2e-5, kw_500,     False),
    ("CMB530_z172_m10",         10.0, -530.0, 17.2, c18, 0.00919, 2.5e-5, kw_530,     False),
    ("CMB500_z172_ACTcosmo_m10",10.0, -500.0, 17.2, cACT,0.00762, 2.4e-5, kw_500,     False),
    ("CMB300_z160_ACTcosmo_m10",10.0, -300.0, 16.0, cACT,0.00189, 3.5e-5, kw_300,     False),
]
roots = {}
for nm, m, targ, zv, cc, fg, eg, kw, ann in root_specs:
    fr, eo, tchk = find_fmin_fast(m, targ, zv, cc, fg, eg, kw, ann)
    slope = 100.0 * fr / m
    roots[nm] = (slope, eo, 0.4 / slope, 0.2 / slope)
    print(f"     {nm:26s}: f_min/m = {slope:.5f}%/MeV (eps_opt={eo:.2e}) -> m_max(0.4%)={0.4/slope:5.2f} MeV, m_max(0.2%)={0.2/slope:5.2f} MeV")

# Linearity checks (<2% variation across 3-20 MeV) and key strengthening ratios
assert abs(roots["CMB300_z172_m3"][0] - roots["CMB300_z172_m10"][0]) / roots["CMB300_z172_m10"][0] < 0.02
assert abs(roots["CMB300_z172_m20"][0] - roots["CMB300_z172_m10"][0]) / roots["CMB300_z172_m10"][0] < 0.02
assert roots["CMB500_z172_m10"][0] / roots["NoCMB_500_z172_m10"][0] > 1.95
assert roots["CMB500_z172_m10"][2] < 5.20 and roots["CMB500_z160_m10"][2] < 4.50
assert roots["CMB300_z160_ann_m10"][2] < 20.5

# A5. Direct test of Chu & Pradler (2024) benchmark (f_chi = 0.2%, eps = 1e-4) + SENSEI/SLAC window + V_chib = 29 km/s
print("\n[A5] Direct test of Chu & Pradler (2024) benchmark (f_chi = 0.2%, eps = 1e-4, Planck18):")
for m in [6.0, 7.0, 8.0, 9.0, 10.0]:
    s_no  = solve_thermal_history(m, 0.002, 1e-4, c18, cmb21_kw=None,   include_ann=False, rtol=1e-7)
    s_c3  = solve_thermal_history(m, 0.002, 1e-4, c18, cmb21_kw=kw_300, include_ann=False, rtol=1e-7)
    s_c3a = solve_thermal_history(m, 0.002, 1e-4, c18, cmb21_kw=kw_300, include_ann=True,  rtol=1e-7)
    t_no  = T21_opt_mK(17.2, s_no.sol(np.log(18.2))[1],  s_no.sol(np.log(18.2))[0],  c18)
    t_c3  = T21_opt_mK(17.2, s_c3.sol(np.log(18.2))[1],  s_c3.sol(np.log(18.2))[0],  c18)
    t_c3a = T21_opt_mK(17.2, s_c3a.sol(np.log(18.2))[1], s_c3a.sol(np.log(18.2))[0], c18)
    t_16  = T21_opt_mK(16.0, s_c3a.sol(np.log(17.0))[1], s_c3a.sol(np.log(17.0))[0], c18)
    print(f"     m={m:4.1f} MeV: noCMB(17.2)={t_no:6.1f} mK | CMB300(17.2)={t_c3:6.1f} | CMB300+ann(17.2)={t_c3a:6.1f} | CMB300+ann(16.0)={t_16:6.1f} mK")
    if m >= 9.0:
        assert t_c3 > -300.0
    if m >= 7.0:
        assert t_c3a > -300.0

# Relative velocity V0 = 29 km/s strong-coupling damping check (m=10 MeV, f=0.2%, eps=1e-4)
s_v0  = solve_thermal_history(10.0, 0.002, 1e-4, c18, V0_kms=0.0,  cmb21_kw=kw_300, rtol=1e-7)
s_v29 = solve_thermal_history(10.0, 0.002, 1e-4, c18, V0_kms=29.0, cmb21_kw=kw_300, rtol=1e-7)
t_v0  = T21_opt_mK(17.2, s_v0.sol(np.log(18.2))[1],  s_v0.sol(np.log(18.2))[0],  c18)
t_v29 = T21_opt_mK(17.2, s_v29.sol(np.log(18.2))[1], s_v29.sol(np.log(18.2))[0], c18)
assert abs(t_v0 - t_v29) < 0.1
print(f"     Strong-coupling V0 check (eps=1e-4): T21(V0=0)={t_v0:.2f} mK vs T21(V0=29 km/s)={t_v29:.2f} mK (diff={abs(t_v0-t_v29):.4f} mK)")

# SENSEI (eps >= 8e-5) + SLAC mQ window check at f=0.4%: A=0.50 K (m=4,5 MeV) and A=0.30 K (m=18,20 MeV)
for m_chk, kw_chk, zv_chk in [(4.0, kw_500, 17.2), (5.0, kw_500, 17.2), (18.0, kw_300, 16.0), (20.0, kw_300, 16.0)]:
    s_sen = solve_thermal_history(m_chk, 0.004, 8e-5, c18, cmb21_kw=kw_chk, include_ann=True, rtol=1e-7)
    t_sen = T21_opt_mK(zv_chk, s_sen.sol(np.log(1.0 + zv_chk))[1], s_sen.sol(np.log(1.0 + zv_chk))[0], c18)
    print(f"     SENSEI boundary (f=0.4%, eps=8e-5, m={m_chk:4.1f} MeV, z={zv_chk}): T21 = {t_sen:6.1f} mK")
    if kw_chk is kw_500:
        assert t_sen > -350.0  # fails -500 mK by >150 mK
    else:
        assert t_sen > -300.0  # m=18, 20 MeV fail -300 mK at z=16.0
# Brent root for SENSEI boundary mass ceiling (f=0.4%, eps=8e-5, A=0.30 K, z=16.0, with Dirac annihilation):
def _sensei_root_fn(m_v):
    s_r = solve_thermal_history(m_v, 0.004, 8e-5, c18, cmb21_kw=kw_300, include_ann=True, rtol=1e-7)
    xe_r, Tb_r, _, _ = s_r.sol(np.log(17.0))
    return T21_opt_mK(16.0, Tb_r, xe_r, c18) - (-300.0)
m_sensei_max = brentq(_sensei_root_fn, 12.0, 22.0, xtol=1e-3)
print(f"     SENSEI boundary exact root (f=0.4%, eps=8e-5, A=0.30 K, z=16.0, +ann): m_max = {m_sensei_max:.2f} MeV")
assert abs(m_sensei_max - 17.91) < 0.05

# A6. 2025 ACT DR6 + Planck + Lensing + DESI + BBN Neff bounds (Calabrese et al. 2025 Eqs. 30, 31, 44, 46-47)
print("\n[A6] 2025 ACT DR6 Neff bounds (direct-EM Creque-Sarbinowski update & Chu & Pradler 2024 Table III closure):")
def F_stat(x, ferm=True):
    if x > 80.0: return 0.0
    sgn = 1.0 if ferm else -1.0
    val, _ = quad(lambda y: (4.0*y*y - x*x)*np.sqrt(max(y*y - x*x, 0.0))*np.exp(-y)/(1.0 + sgn*np.exp(-y)),
                  x, x + 60.0, epsabs=1e-12, epsrel=1e-12)
    return (30.0 / (7.0 * np.pi**4)) * val

def Neff_EM(m_MeV, g_chi=4, ferm=True, T_D=2.3, N_nu=3.044):
    return N_nu * (1.0 + (7.0 / 22.0) * (g_chi / 2.0) * F_stat(m_MeV / T_D, ferm))**(-4.0 / 3.0)

def m_min_EM(Neff_min, g_chi=4, ferm=True, T_D=2.3, N_nu=3.044):
    return brentq(lambda m: Neff_EM(m, g_chi, ferm, T_D, N_nu) - Neff_min, 0.1, 40.0)

assert abs(F_stat(0.0, True) - 1.0) < 1e-10 and abs(F_stat(0.0, False) - 8.0 / 7.0) < 1e-10
m_cs19 = m_min_EM(2.43, 4, True, 2.3, 3.046)
assert abs(m_cs19 - 8.62) < 0.02
print(f"     Reproduce Creque-Sarbinowski (2019) (Planck18 free-Yp Neff>2.43): m_chi > {m_cs19:.2f} MeV")

m_bounds_act = {}
for dname, mu, sig in [
    ("P-ACT",           2.73, 0.14),
    ("P-ACT-LB",        2.86, 0.13),
    ("P-ACT-LB+He",     2.86, 0.14),
    ("P-ACT-LB_freeYp", 3.14, 0.25),
    ("P-ACT-LB+D+He",   2.89, 0.11),
]:
    lo95 = mu - 1.959964 * sig
    m_df = m_min_EM(lo95, 4, True, 2.3, 3.044)
    m_cs = m_min_EM(lo95, 2, False, 2.3, 3.044)
    m_bounds_act[dname] = (lo95, m_df, m_cs)
    print(f"     {dname:16s} ({mu:.2f}+/-{sig:.2f}, 95% lo={lo95:.3f}): Dirac m>{m_df:.2f} MeV, Complex scalar m>{m_cs:.2f} MeV")

# Closure of ALL direct-EM & neutrino-supplemented thermal mDM for EDGES best-fit A=0.50 K:
assert roots["CMB500_z172_m10"][2] < 0.52 * m_bounds_act["P-ACT-LB+He"][1]  # factor >= 1.9x gap
assert roots["CMB500_z160_m10"][2] < 0.45 * m_bounds_act["P-ACT-LB+He"][1]  # factor >= 2.2x gap

print("     Chu & Pradler (2024) Table III neutrino-supplemented thermal mDM vs ACT DR6:")
chu_tab2 = [(10, 3.119), (9, 3.171), (8, 3.193), (7, 3.268), (6, 3.352)]
for m, neff in chu_tab2:
    z_pa = (neff - 2.73) / 0.14
    z_lb = (neff - 2.86) / 0.13
    z_he = (neff - 2.86) / 0.14
    z_all = (neff - 2.89) / 0.11
    assert neff > 3.08  # ACT DR6 P-ACT-LB published one-tail 95% CL upper limit
    assert z_all > 2.0
    print(f"       m={m:2d} MeV (Neff={neff:.3f}): P-ACT +{z_pa:.2f}s | P-ACT-LB +{z_lb:.2f}s | P-ACT-LB+He +{z_he:.2f}s | P-ACT-LB+D+He +{z_all:.2f}s (1s CL={(1-stats.norm.sf(z_all))*100:.2f}%)")

# ==============================================================================
# PART B: MULTI-CONFIGURATION EDGES (FIG 1, FIG 2 H1-H6, TABLES 1-2) & SARAS 3
#         FOREGROUND-ORTHOGONAL SUBSPACE IDENTIFIABILITY
# ==============================================================================
print("\n" + "=" * 78)
print("PART B: MULTI-CONFIGURATION EDGES SYSTEMATICS & SARAS 3 SUBSPACE IDENTIFIABILITY")
print("=" * 78)

h1, d1 = load_embedded_csv(FIG1_ZLIB_B64, FIG1_SHA256)
h2, d2 = load_embedded_csv(FIG2_ZLIB_B64, FIG2_SHA256)

# B1. Figure 1 baseline & adjacent-channel thermal noise
m1 = d1[:, 1] > 0
nu1 = d1[m1, 0]; Tsky1 = d1[m1, 2]; Tres1 = d1[m1, 3]; Tres2 = d1[m1, 4]
dnu1 = np.median(np.diff(nu1))
consec1 = np.isclose(np.diff(nu1), dnu1, atol=1e-3)
rms_t1 = np.sqrt(np.mean(Tres1**2)) * 1e3
rms_t2 = np.sqrt(np.mean(Tres2**2)) * 1e3
sig_adj1 = np.sqrt(np.mean(np.diff(Tres2)[consec1]**2) / 2.0) * 1e3
lag1_f1 = np.corrcoef(Tres2[:-1][consec1], Tres2[1:][consec1])[0, 1]
print(f"[B1] Figure 1 (N={len(nu1)}, {nu1[0]:.3f}-{nu1[-1]:.3f} MHz): Tres1={rms_t1:.2f} mK, Tres2={rms_t2:.2f} mK, adj-noise={sig_adj1:.2f} mK, lag-1={lag1_f1:+.3f}")
assert abs(rms_t1 - 86.68) < 0.05 and abs(rms_t2 - 24.64) < 0.05

# B2. Figure 2 (H1-H6) Cross-Instrument Residual Coherence & Sub-Band / Delay Decomposition
nu2 = d2[:, 0]
idx_pairs = [(3 + 2*i, 4 + 2*i) for i in range(6)]
mask_all = np.ones(len(nu2), dtype=bool)
for wc, _ in idx_pairs:
    mask_all &= (d2[:, wc] > 0)
nu_c = nu2[mask_all]
Y = np.column_stack([d2[mask_all, tc] for _, tc in idx_pairs])
assert len(nu_c) == 94

def asym_flat_gauss(nu, A, nu0, wL, wR, tau):
    w = np.where(nu < nu0, wL, wR)
    B = (4.0 * (nu - nu0)**2 / w**2) * np.log(-np.log((1.0 + np.exp(-tau)) / 2.0) / tau)
    return -A * (1.0 - np.exp(-tau * np.exp(B))) / (1.0 - np.exp(-tau))

def run_coherence(nu_s, Y_s, mode="free_tau", do_surr=True):
    N = len(nu_s)
    res = np.zeros_like(Y_s)
    x = (nu_s - 75.0) / 15.0
    for i in range(6):
        if mode == "free_tau":
            s = least_squares(lambda p: flat_gauss(nu_s, *p) - Y_s[:, i],
                              [0.5, 78.0, 19.0, 7.0], bounds=([0.05, 70, 5, 0.5], [2.0, 86, 35, 30]))
            res[:, i] = Y_s[:, i] - flat_gauss(nu_s, *s.x)
        elif mode == "fixed_tau7":
            s = least_squares(lambda p: flat_gauss(nu_s, p[0], p[1], p[2], 7.0) - Y_s[:, i],
                              [0.5, 78.0, 19.0], bounds=([0.05, 70, 5], [2.0, 86, 35]))
            res[:, i] = Y_s[:, i] - flat_gauss(nu_s, s.x[0], s.x[1], s.x[2], 7.0)
        elif mode == "asym_fg":
            s = least_squares(lambda p: asym_flat_gauss(nu_s, *p) - Y_s[:, i],
                              [0.5, 78.0, 19.0, 19.0, 7.0], bounds=([0.05, 70, 5, 5, 0.5], [2.0, 86, 35, 35, 30]))
            res[:, i] = Y_s[:, i] - asym_flat_gauss(nu_s, *s.x)
        elif mode == "fg_quad":
            s = least_squares(lambda p: flat_gauss(nu_s, *p[:4]) + p[4] + p[5]*x + p[6]*x**2 - Y_s[:, i],
                              [0.5, 78.0, 19.0, 7.0, 0.0, 0.0, 0.0],
                              bounds=([0.05, 70, 5, 0.5, -1, -1, -1], [2.0, 86, 35, 30, 1, 1, 1]))
            res[:, i] = Y_s[:, i] - (flat_gauss(nu_s, *s.x[:4]) + s.x[4] + s.x[5]*x + s.x[6]*x**2)
    R = np.corrcoef(res.T)
    chi2_b = -(N - 1.0 - 17.0 / 6.0) * np.log(np.linalg.det(R))
    p_b = stats.chi2.sf(chi2_b, 15)
    v = np.var(res, axis=0, ddof=1)
    w1 = 1.0 / v[:3]; w1 /= w1.sum()
    w2 = 1.0 / v[3:]; w2 /= w2.sum()
    st1 = res[:, :3] @ w1; st2 = res[:, 3:] @ w2
    r12, p12 = stats.pearsonr(st1, st2)
    p_surr = np.nan
    if do_surr:
        rng_s = np.random.default_rng(12345)
        n_surr = 50000
        s1c = st1 - st1.mean(); s1n = s1c / np.linalg.norm(s1c)
        s2c = st2 - st2.mean()
        F2 = np.fft.rfft(s2c); mag2 = np.abs(F2)
        ph = rng_s.uniform(0.0, 2.0*np.pi, size=(n_surr, len(F2)))
        ph[:, 0] = 0.0
        if N % 2 == 0: ph[:, -1] = 0.0
        surr = np.fft.irfft(mag2[None, :] * np.exp(1j * ph), n=N, axis=1)
        surr -= surr.mean(axis=1, keepdims=True)
        surr /= np.linalg.norm(surr, axis=1, keepdims=True)
        p_surr = (np.sum(surr @ s1n >= r12) + 1) / (n_surr + 1)
    return dict(res=res, st1=st1, st2=st2, R=R, chi2_b=chi2_b, p_b=p_b, r12=r12, p12=p12, p_surr=p_surr,
                eig1=np.linalg.eigvalsh(R)[-1], r_s2=stats.pearsonr(st1[::2], st2[::2])[0],
                r_s3=stats.pearsonr(st1[::3], st2[::3])[0])

m_clean = nu_c < 87.0
m_fm = nu_c >= 87.0
c_full = run_coherence(nu_c, Y, "free_tau", True)
c_t7   = run_coherence(nu_c, Y, "fixed_tau7", True)
c_asym = run_coherence(nu_c, Y, "asym_fg", False)
c_quad = run_coherence(nu_c, Y, "fg_quad", False)
c_cln  = run_coherence(nu_c[m_clean], Y[m_clean], "free_tau", True)
c_cln_a = run_coherence(nu_c[m_clean], Y[m_clean], "asym_fg", False)
c_cln_q = run_coherence(nu_c[m_clean], Y[m_clean], "fg_quad", False)

# FM-band slice of full-band free-tau residuals
v_fm = np.var(c_full["res"][m_fm], axis=0, ddof=1)
w1_fm = 1/v_fm[:3]; w1_fm /= w1_fm.sum(); w2_fm = 1/v_fm[3:]; w2_fm /= w2_fm.sum()
r_fm, p_fm = stats.pearsonr(c_full["res"][m_fm, :3] @ w1_fm, c_full["res"][m_fm, 3:] @ w2_fm)

# Cross-delay power spectrum of Low-1 x Low-2 (full band, free-tau)
dnu_c = np.median(np.diff(nu_c))
n_grid = int(round((nu_c[-1] - nu_c[0]) / dnu_c)) + 1
g1 = np.zeros(n_grid); g2 = np.zeros(n_grid); wg = np.zeros(n_grid)
for k, f in enumerate(nu_c):
    idx = int(round((f - nu_c[0]) / dnu_c))
    g1[idx] = c_full["st1"][k]; g2[idx] = c_full["st2"][k]; wg[idx] = 1.0
win = np.hanning(n_grid)
F1 = np.fft.rfft((g1 - np.mean(g1[wg > 0])) * wg * win)
F2 = np.fft.rfft((g2 - np.mean(g2[wg > 0])) * wg * win)
delays_ns = np.fft.rfftfreq(n_grid, d=dnu_c) * 1e3
cross_re = np.real(F1 * np.conj(F2))
top2 = np.argsort(cross_re)[::-1][:2]

print("\n[B2] Figure 2 (H1-H6) Cross-Instrument Residual Coherence:")
print(f"     Full band (N=94, free tau):    Bartlett chi2={c_full['chi2_b']:.2f} (p={c_full['p_b']:.2e}), Low1-Low2 r={c_full['r12']:+.4f} (Pearson p={c_full['p12']:.2e}, surr 1s p={c_full['p_surr']:.2e}, s2={c_full['r_s2']:+.3f}, s3={c_full['r_s3']:+.3f})")
print(f"     Full band (N=94, fixed tau=7): Bartlett chi2={c_t7['chi2_b']:.2f} (p={c_t7['p_b']:.2e}), Low1-Low2 r={c_t7['r12']:+.4f} (surr 1s p={c_t7['p_surr']:.2e})")
print(f"     Full band (N=94, asym FG):     Bartlett chi2={c_asym['chi2_b']:.2f} (p={c_asym['p_b']:.2e}), Low1-Low2 r={c_asym['r12']:+.4f} (p={c_asym['p12']:.2e})")
print(f"     Full band (N=94, FG+quad):     Bartlett chi2={c_quad['chi2_b']:.2f} (p={c_quad['p_b']:.2e}), Low1-Low2 r={c_quad['r12']:+.4f} (p={c_quad['p12']:.2e})")
print(f"     FM slice (87-98.8 MHz, N=30):  Low1-Low2 r={r_fm:+.4f} (p={p_fm:.2e})")
print(f"     Clean-only refit (N=64, sym):  Bartlett chi2={c_cln['chi2_b']:.2f} (p={c_cln['p_b']:.2e}), Low1-Low2 r={c_cln['r12']:+.4f} (surr 1s p={c_cln['p_surr']:.2e})")
print(f"     Clean-only refit (N=64, asym): Bartlett chi2={c_cln_a['chi2_b']:.2f} (p={c_cln_a['p_b']:.2e}), Low1-Low2 r={c_cln_a['r12']:+.4f} (p={c_cln_a['p12']:.2e})")
print(f"     Clean-only refit (N=64, quad): Bartlett chi2={c_cln_q['chi2_b']:.2f} (p={c_cln_q['p_b']:.2e}), Low1-Low2 r={c_cln_q['r12']:+.4f} (p={c_cln_q['p12']:.2e})")
for idx in top2:
    coh = cross_re[idx] / (np.abs(F1[idx]) * np.abs(F2[idx]))
    print(f"     Top cross-delay mode: tau={delays_ns[idx]:.1f} ns (P={1e3/delays_ns[idx]:.2f} MHz), frac={cross_re[idx]/np.sum(cross_re)*100:.1f}%, cos(dphi)={coh:+.3f}")

assert c_full["chi2_b"] > 85.0 and c_full["r12"] > 0.50 and c_full["p_surr"] < 2e-4
assert c_asym["r12"] > 0.43 and c_cln["r12"] > 0.36 and abs(c_cln_a["r12"]) < 0.15

# B3. Extended Data Table 1 (H1-H6) & Table 2 (GHA / Tsky scaling + sidereal modulation + rounding MC)
print("\n[B3] Bowman et al. (2018) Extended Data Tables 1 & 2 Quantitative Closure:")
ed1_A = np.array([0.48, 0.54, 0.43, 0.52, 0.57, 0.50])
ed1_snr = np.array([30.0, 52.0, 13.0, 33.0, 19.0, 15.0])
ed1_w = (ed1_snr / ed1_A)**2
ed1_Abar = np.sum(ed1_w * ed1_A) / np.sum(ed1_w)
ed1_chi2 = np.sum(ed1_w * (ed1_A - ed1_Abar)**2)
print(f"     Table 1 (H1-H6, P6 fixed tau=7): Abar={ed1_Abar:.4f}+/-{1/np.sqrt(np.sum(ed1_w)):.4f} K, chi2={ed1_chi2:.2f}/5 dof (p={stats.chi2.sf(ed1_chi2, 5):.3e})")
assert abs(ed1_chi2 - 20.49) < 0.05

gha6 = np.array([[0, 8, 0.48, 3999], [6, 11, 0.57, 2035], [12, 23, 0.50, 1521], [18, 15, 0.60, 2340]], float)
gha4 = np.array([[0, 5, 0.45, 4108], [4, 9, 0.46, 2775], [8, 13, 0.44, 1480],
                 [12, 21, 0.57, 1497], [16, 11, 0.59, 1803], [20, 9, 0.66, 3052]], float)

rng_mc = np.random.default_rng(2026)
for lbl, tab in [("6-hr bins", gha6), ("4-hr bins", gha4)]:
    gha, snr, A, T = tab[:, 0], tab[:, 1], tab[:, 2], tab[:, 3]
    sig = A / snr; w = 1.0 / sig**2
    A0 = np.sum(w * A) / np.sum(w)
    chi2_c = np.sum(w * (A - A0)**2)
    k = np.sum(w * A * T) / np.sum(w * T**2)
    chi2_p = np.sum(w * (A - k * T)**2)
    M = np.column_stack([np.ones_like(T), T / 1000.0])
    cov = np.linalg.inv(M.T @ (w[:, None] * M))
    beta = cov @ (M.T @ (w * A))
    s_beta = np.sqrt(np.diag(cov))
    th = 2.0 * np.pi * gha / 24.0
    Mh = np.column_stack([np.ones_like(th), np.cos(th), np.sin(th)])
    bh = np.linalg.inv(Mh.T @ (w[:, None] * Mh)) @ (Mh.T @ (w * A))
    chi2_h = np.sum(w * (A - Mh @ bh)**2)
    A1 = np.hypot(bh[1], bh[2]); phi_h = (np.arctan2(bh[2], bh[1]) * 24.0 / (2.0 * np.pi)) % 24.0

    # 50,000-draw SNR (+-0.5) & A (+-0.005) rounding sensitivity MC
    n_mc = 50000
    snr_mc = snr[None, :] + rng_mc.uniform(-0.5, 0.5, size=(n_mc, len(A)))
    A_mc = A[None, :] + rng_mc.uniform(-0.005, 0.005, size=(n_mc, len(A)))
    w_mc = (snr_mc / A_mc)**2
    A0_mc = np.sum(w_mc * A_mc, axis=1) / np.sum(w_mc, axis=1)
    chi2_c_mc = np.sum(w_mc * (A_mc - A0_mc[:, None])**2, axis=1)
    k_mc = np.sum(w_mc * A_mc * T[None, :], axis=1) / np.sum(w_mc * T[None, :]**2, axis=1)
    chi2_p_mc = np.sum(w_mc * (A_mc - k_mc[:, None] * T[None, :])**2, axis=1)
    print(f"     Table 2 ({lbl}): Const A={A0:.4f}+/-{1/np.sqrt(np.sum(w)):.4f} K (chi2={chi2_c:.2f}/{len(A)-1}, p={stats.chi2.sf(chi2_c, len(A)-1):.3e}) | "
          f"Prop A=k*T chi2={chi2_p:.2f} (dchi2={chi2_p-chi2_c:.2f}, p={stats.chi2.sf(chi2_p, len(A)-1):.2e}; MC min={chi2_p_mc.min():.2f}) | "
          f"Slope={beta[1]:+.4f}+/-{s_beta[1]:.4f} K/1000K")
    assert chi2_p_mc.min() > 90.0
    if len(A) == 6:
        m_lo = np.sum(w[:3]*A[:3])/np.sum(w[:3]); s_lo = 1/np.sqrt(np.sum(w[:3]))
        m_hi = np.sum(w[3:]*A[3:])/np.sum(w[3:]); s_hi = 1/np.sqrt(np.sum(w[3:]))
        z_hemi = (m_hi - m_lo) / np.hypot(s_lo, s_hi)
        mlo_mc = np.sum(w_mc[:, :3]*A_mc[:, :3], axis=1) / np.sum(w_mc[:, :3], axis=1)
        mhi_mc = np.sum(w_mc[:, 3:]*A_mc[:, 3:], axis=1) / np.sum(w_mc[:, 3:], axis=1)
        z_mc = (mhi_mc - mlo_mc) / np.sqrt(1/np.sum(w_mc[:, :3], axis=1) + 1/np.sum(w_mc[:, 3:], axis=1))
        dchi2_h = chi2_c - chi2_h
        print(f"       4-hr Hemisphere GHA(0-8)={m_lo:.4f}+/-{s_lo:.4f} vs GHA(12-20)={m_hi:.4f}+/-{s_hi:.4f} K: "
              f"diff={m_hi-m_lo:+.4f}+/-{np.hypot(s_lo,s_hi):.4f} K ({z_hemi:.2f}s, p={2*stats.norm.sf(z_hemi):.3e}; rounding MC [{z_mc.min():.2f}s, {z_mc.max():.2f}s])")
        print(f"       4-hr 1st harmonic: A={bh[0]:.3f}+{A1:.3f}*cos(2pi(GHA-{phi_h:.2f}h)/24), chi2={chi2_h:.2f}/3 dof, dchi2={dchi2_h:.2f} (p={stats.chi2.sf(dchi2_h, 2):.3e})")
        assert abs(z_hemi - 3.84) < 0.02 and z_mc.min() > 3.45 and abs(dchi2_h - 13.91) < 0.05

# B4. EDGES vs SARAS 3 Foreground-Orthogonal Subspace Projection Theorem
print("\n[B4] EDGES vs SARAS 3 Foreground-Orthogonal Subspace Projection Theorem:")
def phys_fg_basis(nu, nuc=75.0):
    x = nu / nuc; lx = np.log(x)
    return np.column_stack([x**(-2.5), x**(-2.5)*lx, x**(-2.5)*lx**2, x**(-4.5), x**(-2.0)])

B_e = phys_fg_basis(nu1, 75.0)
Q_e, _ = np.linalg.qr(B_e)
P_e = lambda v: v - Q_e @ (Q_e.T @ v)

# Fit Singh (2019) P=12.3 MHz & Sims & Pober (2020) P=12.49 MHz (b=-1.05) sinusoids to figure1
def fit_sin_fig1(P, b):
    env = (nu1 / 75.0)**b
    M = np.column_stack([B_e, env*np.cos(2*np.pi*nu1/P), env*np.sin(2*np.pi*nu1/P)])
    c = np.linalg.lstsq(M, Tsky1, rcond=None)[0]
    return c[-2], c[-1]
c19, s19 = fit_sin_fig1(12.3, 0.0)
c20, s20 = fit_sin_fig1(12.49, -1.05)

nu_s = np.arange(55.5, 84.5 + 1e-6, 0.061)
l10_s = np.log10(nu_s); xs = l10_s - np.mean(l10_s)
T0_s = 1800.0 * (nu_s / 75.0)**(-2.42)
Q_s, _ = np.linalg.qr(np.column_stack([T0_s * xs**k for k in range(7)]))
P_s_lin = lambda v: v - Q_s @ (Q_s.T @ v)
P_s_nl = lambda v: (T0_s + v) - 10.0**np.polyval(np.polyfit(xs, np.log10(T0_s + v), 6), xs)

def report_proj(nu_a, Pop, label):
    fg53 = flat_gauss(nu_a, 0.53, 78.1, 18.7, 7.0)
    fg50 = flat_gauss(nu_a, 0.50, 78.0, 19.0, 7.0)
    t_s19 = c19*np.cos(2*np.pi*nu_a/12.3) + s19*np.sin(2*np.pi*nu_a/12.3)
    t_s20 = ((nu_a/75.0)**(-1.05))*(c20*np.cos(2*np.pi*nu_a/12.49) + s20*np.sin(2*np.pi*nu_a/12.49))
    g19 = -0.18*np.exp(-4*np.log(2)*(nu_a - 78.0)**2 / 19.0**2)
    g12 = -0.18*np.exp(-4*np.log(2)*(nu_a - 78.0)**2 / 12.0**2)
    p0 = Pop(fg53)
    out = {}
    print(f"     [{label}]")
    for tn, v in [("FG(0.53)", fg53), ("FG(0.50)", fg50), ("Sin19(12.3)", t_s19),
                  ("Sims20(12.49)", t_s20), ("StdG(180,w=19)", g19), ("StdG(180,w=12)", g12)]:
        pv = Pop(v)
        rms_p = np.sqrt(np.mean(pv**2))*1e3
        eta = np.linalg.norm(pv) / np.linalg.norm(v)
        cos_f = np.dot(pv, p0) / (np.linalg.norm(pv) * np.linalg.norm(p0))
        out[tn] = (rms_p, eta, cos_f)
        print(f"       {tn:15s}: proj_RMS={rms_p:5.2f} mK, eta_perp={eta:.4f} ({(1-eta)*100:5.2f}% absorbed), cos_FG={cos_f:+.4f}")
    return out

pr_e = report_proj(nu1, P_e, "EDGES 51.2-98.8 MHz, 5-term physical")
pr_sl = report_proj(nu_s, P_s_lin, "SARAS 3 55.5-84.5 MHz, 6th-order log-log linearized")
pr_sn = report_proj(nu_s, P_s_nl, "SARAS 3 55.5-84.5 MHz, 6th-order log-log full nonlinear")

assert pr_sl["FG(0.50)"][1] < 0.060 and pr_sl["StdG(180,w=19)"][1] < 0.005
assert pr_sl["Sin19(12.3)"][2] > 0.95 and pr_sn["Sin19(12.3)"][2] > 0.95
assert pr_sl["Sims20(12.49)"][0] > 1.6 * pr_sl["FG(0.53)"][0]

# Direct SARAS 3 matched-filter zeta = 0.12 +/- 0.43 test on 2.8 MHz-smoothed empirical EDGES residuals
m_es = (nu1 >= 55.5) & (nu1 <= 84.5)
nu_es = nu1[m_es]; T_es = Tsky1[m_es]
x_es = np.log10(nu_es) - np.mean(np.log10(nu_es))
E_emp = T_es - 10.0**np.polyval(np.polyfit(x_es, np.log10(T_es), 6), x_es)
Q_es, _ = np.linalg.qr(np.column_stack([T_es * x_es**k for k in range(7)]))
P_es = lambda v: v - Q_es @ (Q_es.T @ v)
kern = np.ones(7) / 7.0
E_sm = np.convolve(E_emp, kern, mode="valid")
for lbl, vec in [
    ("EDGES FG (0.53 K)", flat_gauss(nu_es, 0.53, 78.1, 18.7, 7.0)),
    ("Sky-isotropic Singh19 Sin", c19*np.cos(2*np.pi*nu_es/12.3) + s19*np.sin(2*np.pi*nu_es/12.3)),
    ("Sky-isotropic Sims20 DampedSin", ((nu_es/75.0)**(-1.05))*(c20*np.cos(2*np.pi*nu_es/12.49) + s20*np.sin(2*np.pi*nu_es/12.49))),
]:
    v_sm = np.convolve(P_es(vec), kern, mode="valid")
    z_exp = np.dot(v_sm, E_sm) / np.dot(E_sm, E_sm)
    z_sig = (z_exp - 0.12) / 0.43
    cl = (1.0 - stats.norm.sf(z_sig)) * 100.0
    print(f"     SARAS 3 matched-filter (obs zeta=0.12+/-0.43): {lbl:32s} -> E[zeta]={z_exp:.3f} (rejected at {z_sig:.2f}s, {cl:.2f}% 1-sided CL)")
    if "Sin" in lbl:
        assert z_sig > 2.15 and cl > 98.4

print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED IN {time.time() - T_START:.2f} s (exit 0)")
print("=" * 78)
