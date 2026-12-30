#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-001803 (PC-1803):
"Origin of the anomalous 78 MHz sky-averaged 21-cm absorption trough reported by EDGES"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access, no external file reads.
Reproduces and asserts every numerical claim, analytical identity, coupled ODE bound, ACT DR6 Neff
closure (pure-EM, direct re-evaluation of Chu & Pradler 2024 Table 1 / Figs. 2-3, independent 2-sector
Escudero 2019 ODE benchmark, and minimal fractional mDM across m_chi in [1, 15] MeV), EDGES
multi-configuration coherence statistic, Extended Data Table 1 & 2 test, and EDGES/SARAS 3
foreground-orthogonal subspace projection reported in SOLUTION.md.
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
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.special import erf, kn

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
    "H/4a4PRARsOPfqt5zWPdJWteaTsG6xzAGxY9bQdSkyNhTfoH2OIVcetdsuZBT3J+zbHMiKa3qj/atElazz13YqXHvT66s+B1"
    "0oioM2/QWHPKbESjz/T+6lHv7HO59TgtmtDiQUMJNwbEahx7Z7UKgBBQB8pj26wZZLyHUmqb3bpX59CMjQJbGWQiE8kAMNTl"
    "9u00bO3LfbTG8sXrOq3BvB5v6mcf5JunC/ByWjcQS/rSur2z0SNLnJxunhGvdefyBKdYuvRHTwdXGMYzF3hh3iYTanRwnDxj"
    "9YaTzu5HWW4+TivnPbRb63DuukanzZivbIuduj/YPbetPrwZxeEb1TYprOarU+I7Y7SycUAosgP1Baa4eTvtHdyDlok072yY"
    "S/QokC0hYluFZfMeGubr9HejJpxdiodORCxgXhndrblDYuQVO8F6PnKau9IMODqw4kdXMDcLlt25EbkXsWSHPOXm/XR3VSjX"
    "ZOs7MlZ30Bl8mKsPjDyVzLu1ufk+7V3VyAE/w99T+86qXiXW3F5scUXtYG7Qeipd2Tx1tHrwNqA0UxXksys1CPUXQRe6ERvM"
    "52nvnBFPUFBZjxIFA9hE8iucd8WFciCMgbTT3UEbMqgB+oEksIfY+hyx9Wqd28MPlKxV3byf3m6kF7jrM8oZZpKtfUSacpgd"
    "1tatNRbfp7UrDYlGbz0/AS0p75JgeZVIBUxzrGnEYnJ5WruWYfyOECYtgkL3ZGeBzg1Csd3vkGK6idvP09mhyv3pYEU9nfn0"
    "eLI3+iMo1AI4YIQLZjQRE6exK7QBst+AgbCHYOVB+o6u1jp5V+OKHHD7dhq70MmfrfSHzOvRk9LqYQZt1hnOoUlRAP6Cdbo7"
    "ycTrJj0tHEB1Bvfn+GnPRcmrsimaqY+eBk+2435aZIvMhvwluEiyZBZtQW+7OXK7/Tj9HUhe1t0yS8XwNLFtj+hRqIoV3u1k"
    "mimCido4/Z3EpT3iwZrnT5hSlxFuvjKRejNeOo1FZ8lT2bBUMiTYKFtOgqWjRr7jlx7ONwgScft1WrssFc7SDjvZB5jlcAto"
    "/K5pXx1tJ0z09HZOPQ3is6UR3Zb2SzXXhwzGFVjswSNfT38nn3HFnAZ4/oI6kl4Z2Y7jw6DC+504mPP60cNm3/Zj52qHVqfM"
    "VFJGw5ytxEmMc1a3b6fHU+pohE1csnoCs4hCDRukafyr0z3ndOt5erxYj+/2RLYjltewD67VDYLTDVAAc9546XDwgUIaOyHK"
    "2E8QK8hYjXwnSjNzQI1hYH7lOJUChsEGEymprVRhbH+lOYgdvifvtttfYc4Zp+dOdibAJbhQcXER9j3+SRCWNSuY5JXoMkyQ"
    "Tal6SIGkfD4NFvuRscNVq7n9lerCUygsCGvEDkhb0e3gBOf4M6hqN65rubNeol0AXBRK7Ulq6ipXReapsb+OJPhuf+U7oN95"
    "G3w1xyAkf+oBiIF82kAlsZq/4Gp5MLNbs6894wdgBvSeqL3OX+Eq5v/9EvNAwTCvn1WB+xrZ47r6o//ZrBEl7K+WJ6DGT/Hm"
    "Kfm2o++QEftT/G2S8s1PVnmJebogAo/aeSXvOX4vn7IPkdbc+op5an4DI3q0SLdpQbYNPc67yU/7MEHIC66cN6QyolVSPTcS"
    "+fSNUvRT8aGZDDeplyvo4fsQPSA2FSlAnn5gOflU+n1648L+SnqBPIIJxCykX13JCqXVc/6DPHDYTe2bjjlNX3j+sVlGPVQU"
    "yEqmWPon5IM5WfVifxW9pTE4Pose6RhTJHSCyifgtVagbn4VPUnXodxDcvsmUUPISA6H3oAf5m8kfdWXoLfmzj+mBqEzeZa5"
    "21pE5K3tmKvd/Mp5gmxdaKzkCvi3pKzrdX9qehx4q9tfOS+49hnTlsjapZBDh2UHenVdtG+zccBqL0kvvNEk6Tzjr5UTO7Cj"
    "rM9N37SE219Zjym0u6+LPTgikJ8XjI+kA0FRhtn3l6oH8aEg9L2WJBX+EdRxBpq8cR5q2EoX86vpIYzTRqEGeEEVJMQauRfD"
    "iTfORTewWRj2V9Ibt7cAjyOhSe8j5EuStsv6THEvq77xkvTIKpvuWOf8PBMYiYdvtHON5vk3XqJeiDcEmvJLVQtk5vxgBhF7"
    "Y71wZ6NNxtBv4xebBxG0nD+OcuZJIKV85Nw2+9Hl9lfaixBAnNFiHjDlSltSSD4yfhrmEje/2t4aPO+dxdkCtElHzBXoPP2T"
    "2gCX3X3rJe6Jlqu7Ki5xq4xDOWsUz5vWWbPZIB3zq+5pGbii9lRaJN/pOyMS6k1pwQlMrgA2V+CL6Q20gGvERpTXSaLAojeZ"
    "Ry0vN77qnh4N7vZmwMEDsIkzfms7wPZdZNKeq9tfdU9+bc8jnz+SQYiubF+Z+i+JKwWWjv0uL3nPvWnics0QqWCrXvK0Pyps"
    "1hdjrNhffU+BdhunhOdRgkmehHpZn/Q98s0Inw2BbtMvNqSZu3u9WtxSYY9TQa/pQp0wCje/+h7ZQwsxNe/L20rRckvKn9do"
    "A75mbB3rK+/JLndv84kGwcmvG6/J59tgpU/fu770vXkNCIsPII/lYG7ZPlysT4MdawjN7a/AFx4EwuE5nqzAX1pZn21vYyV3"
    "AzJQ3P4qfDGp11k9aEbLqTtt9swOfaIV3XS7dX0J/A3bQ5LiM5/kLV0JGPP4LsZpcfhiU0TMr8DfBr9kWHN6by7N8fmdX59R"
    "Hv80qrfbS+Bv0xx0/rDpa+U4zWbBH6eIyL+ubnzlPdIMqACMvsRXhxZtntY1P84vDQ7D9op70sNQMmZZxRqJb6Af0hWDU3ci"
    "qgLb/lL2uzUzyWGCDUxzznlGIzG0dScUT7X+kvXswIDlfFRCOJ0h3rj69A6NQZYKREEnr6x3VQx7PvNhmIyfv48z/46htZ9G"
    "TVRjfUU9eoxEhXHnWB2w2tkeZ32bmcewZTa3vooeMQvUwi5yomA5ELriTA1tXh+9yvw9X2oeEmPDhAOe8NZ+Rt2tfPpMYFAw"
    "3fyK+UWLG1uzl8k8pdzn6xvHrVRrCq79s7qRhw8bWj2Be9f4tGdfmPbbFxK/RVzd+ir5ZdMs0wCBfJRmyZHvWu3tA03ckrC+"
    "On4ZG0dxSwy7QJF28OjIg/g+FPd88AiOp47/8KWY2ynPP9z+H/QW6w4="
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

# A6. 2025 ACT DR6 + Planck + Lensing + DESI + BBN Neff bounds (Calabrese et al. 2025 Eqs. 30, 31, 35, 44, 46-47)
#     Includes:
#       [A6a] Creque-Sarbinowski (2019) instantaneous pure-EM (1:0) update & Chu-Pradler (2024) Table III check
#       [A6b] Non-instantaneous coupled (T_gamma, T_nu) neutrino-decoupling ODE (Escudero 2019, arXiv:1812.05605),
#             validated vs Escudero Tables 1, 2, 6 & 8; direct ACT DR6 re-evaluation of Chu & Pradler (2024)
#             Table 1 from published Figs. 2 & 3 (arXiv:2310.06611); and independent 2-sector Escudero benchmark
#       [A6c] Permitted minimal-mDM branching ratios Br_EM(m_chi, f_chi<=0.4%, eps) & ACT DR6 bounds across
#             m_chi in [1, 15] MeV (unconditional global nu-dominated minimum + 21-cm-optimal/SENSEI/SLAC/Coulomb tracks)
print("\n[A6a] Pure-EM (1:0) instantaneous Creque-Sarbinowski update & Chu-Pradler (2024) Table III vs ACT DR6:")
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
    print(f"     {dname:16s} ({mu:.2f}+/-{sig:.2f}, 95% lo={lo95:.3f}): inst. pure-EM Dirac m>{m_df:.2f} MeV, cScalar m>{m_cs:.2f} MeV")

print("     Chu & Pradler (2024) Table III neutrino-supplemented thermal mDM (f=0.2%, eps=1e-4) vs ACT DR6:")
chu_tab3 = [(10, 3.119), (9, 3.171), (8, 3.193), (7, 3.268), (6, 3.352)]
for m, neff in chu_tab3:
    z_pa = (neff - 2.73) / 0.14
    z_lb = (neff - 2.86) / 0.13
    z_he = (neff - 2.86) / 0.14
    z_all = (neff - 2.89) / 0.11
    assert neff > 3.08  # ACT DR6 P-ACT-LB published one-tail 95% CL upper limit
    assert z_all > 2.0
    print(f"       m={m:2d} MeV (Neff={neff:.3f}): P-ACT +{z_pa:.2f}s | P-ACT-LB +{z_lb:.2f}s | P-ACT-LB+He +{z_he:.2f}s | P-ACT-LB+D+He +{z_all:.2f}s (1s CL={(1-stats.norm.sf(z_all))*100:.2f}%)")

# [A6b] Non-instantaneous coupled (T_gamma, T_nu) neutrino-decoupling ODE (Escudero 2019, arXiv:1812.05605)
#       + direct ACT DR6 re-evaluation of Chu & Pradler (2024) Table 1 from Figs. 2 & 3 (arXiv:2310.06611)
print("\n[A6b] Non-instantaneous ODE (Escudero 2019) & Chu-Pradler (2024) Table 1 ACT DR6 reconciliation:")
_m_Pl_MeV = 1.22091e22
_G_F_MeV = 1.1663787e-11
_sW2 = 0.223
_hbarc_MeV_cm = hbar_cgs * c_cgs / MeV_erg
_MeVm2_to_cm3s = (_hbarc_MeV_cm**2) * c_cgs
_cm3s_to_MeVm2 = 1.0 / _MeVm2_to_cm3s
_C_SM = (_G_F_MeV**2 / np.pi**5) * (3.0 - 4.0 * _sW2 + 24.0 * _sW2**2)

def _build_thermo_splines():
    x_grid = np.concatenate([[0.0], np.geomspace(1e-4, 45.0, 200)])
    gl_t, gl_w = np.polynomial.legendre.leggauss(64)
    t_pts = 0.5 * 8.5 * (gl_t + 1.0)
    w_pts = 0.5 * 8.5 * gl_w
    v_pts = t_pts * t_pts
    fd_r, fd_p, fd_d, fd_j, be_r, be_p, be_d = [], [], [], [], [], [], []
    for x in x_grid:
        if x == 0.0:
            fd_r.append(7.0 * np.pi**4 / 120.0); fd_p.append(7.0 * np.pi**4 / 120.0)
            fd_d.append(4.0 * 7.0 * np.pi**4 / 120.0); fd_j.append(np.pi**2 / 12.0)
            be_r.append(np.pi**4 / 15.0); be_p.append(np.pi**4 / 15.0)
            be_d.append(4.0 * np.pi**4 / 15.0)
        else:
            u = x + v_pts; eu = np.exp(-u); s2 = np.sqrt(v_pts + 2.0 * x)
            jac1 = 2.0 * (t_pts**2) * s2 * w_pts
            jac3 = 2.0 * (t_pts**4) * (s2**3) * w_pts
            d_fd = 1.0 + eu; d_be = 1.0 - eu
            fd_r.append(np.sum(jac1 * (u**2) * eu / d_fd))
            fd_p.append(np.sum(jac3 * eu / d_fd))
            fd_d.append(np.sum(jac1 * (u**3) * eu / (d_fd**2)))
            fd_j.append(np.sum(jac1 * eu / d_fd))
            be_r.append(np.sum(jac1 * (u**2) * eu / d_be))
            be_p.append(np.sum(jac3 * eu / d_be))
            be_d.append(np.sum(jac1 * (u**3) * eu / (d_be**2)))
    sg = np.log1p(x_grid)
    return dict(fd_r=CubicSpline(sg, fd_r), fd_p=CubicSpline(sg, fd_p), fd_d=CubicSpline(sg, fd_d),
                fd_j=CubicSpline(sg, fd_j), be_r=CubicSpline(sg, be_r), be_p=CubicSpline(sg, be_p),
                be_d=CubicSpline(sg, be_d))

_SP_TH = _build_thermo_splines()

def _sp_thermo(T, m, g, ferm=True):
    x = m / T
    if x > 40.0: return 0.0, 0.0, 0.0
    s = np.log1p(x); pref = g / (2.0 * np.pi**2)
    if ferm:
        ir, ip, id_ = float(_SP_TH["fd_r"](s)), float(_SP_TH["fd_p"](s)), float(_SP_TH["fd_d"](s))
    else:
        ir, ip, id_ = float(_SP_TH["be_r"](s)), float(_SP_TH["be_p"](s)), float(_SP_TH["be_d"](s))
    return pref * T**4 * ir, (pref / 3.0) * T**4 * ip, pref * T**3 * id_

def _qed_terms(T):
    x = m_e_MeV / T
    if x > 35.0: return 0.0, 0.0, 0.0
    s = np.log1p(x)
    J = float(_SP_TH["fd_j"](s)); Js = float(_SP_TH["fd_j"](s, 1)); Jss = float(_SP_TH["fd_j"](s, 2))
    Jx = Js / (1.0 + x); Jxx = (Jss - Js) / (1.0 + x)**2
    c1 = 2.0 * alpha_em / (3.0 * np.pi); c2 = 2.0 * alpha_em / (np.pi**3)
    f = c1 * J + c2 * J * J
    fx = (c1 + 2.0 * c2 * J) * Jx
    fxx = 2.0 * c2 * Jx * Jx + (c1 + 2.0 * c2 * J) * Jxx
    P_int = -T**4 * f
    dP = -T**3 * (4.0 * f - x * fx)
    d2P = -T**2 * (12.0 * f - 6.0 * x * fx + x * x * fxx)
    return -P_int + T * dP, T * dP, T * d2P

def solve_neff_ode(m_chi, g_chi, ferm, mode="SM", sv_exch_cm3s=0.0, use_qed=True, rtol=1e-7):
    T_init = max(10.0, 2.5 * m_chi) if mode != "SM" else 10.0
    sv_ex = sv_exch_cm3s * _cm3s_to_MeVm2
    pref_ex = (g_chi**2 * m_chi**5 / (4.0 * np.pi**4)) * sv_ex if sv_ex > 0.0 else 0.0

    def rhs(lna, y):
        Tg, Tn = y
        rho_g = (np.pi**2 / 15.0) * Tg**4; drho_g = 4.0 * rho_g / Tg
        rho_nu3 = 3.0 * (7.0 * np.pi**2 / 120.0) * Tn**4; drho_nu3 = 4.0 * rho_nu3 / Tn
        rho_e, p_e, drho_e = _sp_thermo(Tg, m_e_MeV, 4.0, True)
        rho_int, TdP, Td2P = _qed_terms(Tg) if use_qed else (0.0, 0.0, 0.0)
        if mode == "SM":
            rho_x = p_x = drho_x = 0.0; drho_dm = 0.0
        else:
            Tx = Tg if mode == "EM_dom" else Tn
            rho_x, p_x, drho_x = _sp_thermo(Tx, m_chi, g_chi, ferm)
            if pref_ex > 0.0 and (m_chi / Tg < 36.0 or m_chi / Tn < 36.0):
                xg = m_chi / Tg; xn = m_chi / Tn
                kg = Tg * kn(2, xg) if xg < 42.0 else 0.0
                kn_ = Tn * kn(2, xn) if xn < 42.0 else 0.0
                drho_dm = pref_ex * (kg*kg - kn_*kn_)
            else:
                drho_dm = 0.0
        H = np.sqrt((8.0 * np.pi / 3.0) * (rho_g + rho_e + rho_int + rho_nu3 + rho_x)) / _m_Pl_MeV
        drho_net = _C_SM * (32.0*(Tg**9 - Tn**9) + 56.0*(Tg**4)*(Tn**4)*(Tg - Tn)) + drho_dm
        if mode == "EM_dom":
            dg = -(4.0*rho_g + 3.0*(rho_e + p_e) + 3.0*(rho_x + p_x) + 3.0*TdP + drho_net / H) / (drho_g + drho_e + drho_x + Td2P)
            dn = -(4.0*rho_nu3 - drho_net / H) / drho_nu3
        elif mode == "NU_dom":
            dg = -(4.0*rho_g + 3.0*(rho_e + p_e) + 3.0*TdP + drho_net / H) / (drho_g + drho_e + Td2P)
            dn = -(4.0*rho_nu3 + 3.0*(rho_x + p_x) - drho_net / H) / (drho_nu3 + drho_x)
        else:
            dg = -(4.0*rho_g + 3.0*(rho_e + p_e) + 3.0*TdP + drho_net / H) / (drho_g + drho_e + Td2P)
            dn = -(4.0*rho_nu3 - drho_net / H) / drho_nu3
        return [dg, dn]

    def stop_ev(lna, y): return y[0] - 0.005
    stop_ev.terminal = True; stop_ev.direction = -1
    sol = solve_ivp(rhs, (0.0, 12.0), [T_init, T_init], method="BDF", events=stop_ev, rtol=rtol, atol=1e-10)
    Tg_f, Tn_f = sol.y[:, -1]
    return 3.0 * (11.0 / 4.0)**(4.0 / 3.0) * (Tn_f / Tg_f)**4

NEFF_SM_NOQ = solve_neff_ode(10.0, 0, True, "SM", use_qed=False)
NEFF_SM_QED = solve_neff_ode(10.0, 0, True, "SM", use_qed=True)
assert abs(NEFF_SM_NOQ - 3.0424) < 0.002 and abs(NEFF_SM_QED - 3.0526) < 0.002
print(f"     SM validation (Escudero Tab 1): no-QED={NEFF_SM_NOQ:.4f} (ref 3.042), +QED={NEFF_SM_QED:.4f} (ref 3.053)")

def Neff_cal(m_chi, g_chi, ferm, mode, sv_exch_cm3s=0.0):
    return 3.044 + (solve_neff_ode(m_chi, g_chi, ferm, mode, sv_exch_cm3s, use_qed=True) - NEFF_SM_QED)

# Validate Escudero (2019) Table 2 (pure e/nu), Table 6 (charged/complex scalar, <sv>_eff=3e-26),
# and Table 8 (Dirac, <sv>_eff=3e-26; note Tab 8 prints a typographical 0.6 MeV at Dirac 10^4:1 <3.33
# despite monotonically giving 1.0 at <3.57 and 1.6 at <3.095, both reproduced here to <=0.02 MeV)
_esc_checks = [
    ("Tab2 Dirac DM-e",     4, True,  "EM_dom", 0.0,              2.660, 9.2),
    ("Tab2 cScalar DM-e",   2, False, "EM_dom", 0.0,              2.660, 6.5),
    ("Tab2 Dirac DM-nu",    4, True,  "NU_dom", 0.0,              3.330, 11.2),
    ("Tab2 cScalar DM-nu",  2, False, "NU_dom", 0.0,              3.330, 8.5),
    ("Tab6 cS 1:10^4",      2, False, "NU_dom", 3e-26/10001.0,    3.330, 5.3),
    ("Tab6 cS 1:10^3",      2, False, "NU_dom", 3e-26/1001.0,     3.330, 3.7),
    ("Tab6 cS 1:10^2",      2, False, "NU_dom", 3e-26/101.0,      3.330, 3.8),
    ("Tab6 cS 1:9",         2, False, "NU_dom", 3e-26*0.1,        3.330, 4.3),
    ("Tab6 cS 9:1",         2, False, "EM_dom", 3e-26*0.1,        3.330, 4.0),
    ("Tab6 cS 10^2:1",      2, False, "EM_dom", 3e-26/101.0,      3.330, 3.1),
    ("Tab6 cS 10^3:1",      2, False, "EM_dom", 3e-26/1001.0,     3.330, 2.1),
    ("Tab6 cS 10^4:1",      2, False, "EM_dom", 3e-26/10001.0,    3.330, 1.0),
    ("Tab8 Dirac 1:10^4",   4, True,  "NU_dom", 3e-26/10001.0,    3.330, 6.9),
    ("Tab8 Dirac 1:10^3",   4, True,  "NU_dom", 3e-26/1001.0,     3.330, 4.3),
    ("Tab8 Dirac 1:10^2",   4, True,  "NU_dom", 3e-26/101.0,      3.330, 4.3),
    ("Tab8 Dirac 1:9",      4, True,  "NU_dom", 3e-26*0.1,        3.330, 4.7),
    ("Tab8 Dirac 9:1",      4, True,  "EM_dom", 3e-26*0.1,        3.330, 4.4),
    ("Tab8 Dirac 10^2:1",   4, True,  "EM_dom", 3e-26/101.0,      3.330, 3.5),
    ("Tab8 Dirac 10^3:1",   4, True,  "EM_dom", 3e-26/1001.0,     3.330, 2.4),
    ("Tab8 Dirac 10^4:1<3.57",  4, True, "EM_dom", 3e-26/10001.0, 3.570, 1.0),
    ("Tab8 Dirac 10^4:1<3.095", 4, True, "EM_dom", 3e-26/10001.0, 3.095, 1.6),
]
_max_esc_err = 0.0
for lbl, g, fm, md, sv, targ, ref in _esc_checks:
    mr = brentq(lambda m: solve_neff_ode(m, g, fm, md, sv) - targ, max(0.4, ref - 0.5), ref + 0.5, xtol=1e-2)
    err = abs(mr - ref)
    _max_esc_err = max(_max_esc_err, err)
    assert err < 0.08, f"Mismatch {lbl}: {mr:.3f} vs {ref}"
print(f"     Validated vs Escudero (2019) Tables 2, 6 & 8 (21 pure/mixed entries) to max diff {_max_esc_err:.3f} MeV.")

# Pure-EM (1:0) non-instantaneous ACT DR6 bounds (comparing vs instantaneous Creque-Sarbinowski)
m_pure_em_ni = {}
for dname, mu, sig in [
    ("P-ACT",           2.73, 0.14),
    ("P-ACT-LB",        2.86, 0.13),
    ("P-ACT-LB+He",     2.86, 0.14),
    ("P-ACT-LB_freeYp", 3.14, 0.25),
    ("P-ACT-LB+D+He",   2.89, 0.11),
]:
    lo95 = mu - 1.959964 * sig
    m_df = brentq(lambda m: Neff_cal(m, 4, True,  "EM_dom", 0.0) - lo95, 1.0, 22.0, xtol=5e-3)
    m_cs = brentq(lambda m: Neff_cal(m, 2, False, "EM_dom", 0.0) - lo95, 1.0, 22.0, xtol=5e-3)
    m_pure_em_ni[dname] = (m_df, m_cs)
    print(f"     Non-inst. pure-EM (1:0) {dname:15s} (>{lo95:.3f}): Dirac m>{m_df:.2f} MeV, cScalar m>{m_cs:.2f} MeV")
assert m_pure_em_ni["P-ACT-LB+He"][0] > 8.40 and m_pure_em_ni["P-ACT-LB+He"][1] > 5.70

# [A6b-CP] Table 4.2a: Direct ACT DR6 re-evaluation of Chu & Pradler (2024) Table 1
# Exact integer-MeV (m_start..30 MeV) N_eff(m) vector coordinates extracted from the official arXiv:2310.06611
# figure PDFs Fig/{DS,DP,SS,SP}_Nefflog.pdf (calibrated against the SM 3.044 & CMB-S4 2.984/3.104 lines to 1e-4).
CP_TAB1_PUB = {
    "Dirac_s":   {"1:0": 9.5, "10^4:1": 2.5, "1:1": 5.0, "1:10^4": 4.1, "0:1": 11.2},
    "Dirac_p":   {"1:0": 9.5, "10^4:1": 3.0, "1:1": 5.7, "1:10^4": 4.3, "0:1": 11.2},
    "cScalar_s": {"1:0": 6.9, "10^4:1": 2.0, "1:1": 4.8, "1:10^4": 3.8, "0:1": 8.7},
    "cScalar_p": {"1:0": 6.9, "10^4:1": 2.9, "1:1": 5.2, "1:10^4": 3.9, "0:1": 8.7},
}
CP_FIG_CURVES = {
    "Dirac_s": {
        "1:0":    (2, [1.6911, 1.8152, 1.9578, 2.1042, 2.2443, 2.3759, 2.4965, 2.6003, 2.6868, 2.7621, 2.8178, 2.8592, 2.8967, 2.9293, 2.9563, 2.9767, 2.9897, 2.9985, 3.0066, 3.0141, 3.0210, 3.0272, 3.0326, 3.0373, 3.0412, 3.0442, 3.0465, 3.0478, 3.0483]),
        "10^4:1": (2, [3.4413, 3.1678, 3.0787, 3.0341, 3.0127, 3.0014, 2.9961, 2.9938, 2.9956, 2.9995, 3.0031, 3.0057, 3.0081, 3.0104, 3.0126, 3.0149, 3.0173, 3.0198, 3.0223, 3.0248, 3.0273, 3.0299, 3.0325, 3.0351, 3.0378, 3.0404, 3.0431, 3.0458, 3.0486]),
        "1:1":    (3, [3.8803, 3.5277, 3.3430, 3.2476, 3.1892, 3.1505, 3.1241, 3.1046, 3.0892, 3.0788, 3.0715, 3.0649, 3.0592, 3.0548, 3.0518, 3.0506, 3.0503, 3.0501, 3.0499, 3.0497, 3.0495, 3.0494, 3.0492, 3.0492, 3.0491, 3.0490, 3.0490, 3.0490]),
        "1:10^4": (2, [3.9575, 3.5219, 3.3455, 3.2464, 3.1910, 3.1566, 3.1351, 3.1202, 3.1085, 3.0990, 3.0915, 3.0852, 3.0793, 3.0741, 3.0697, 3.0662, 3.0638, 3.0621, 3.0605, 3.0590, 3.0576, 3.0563, 3.0552, 3.0542, 3.0534, 3.0528, 3.0523, 3.0520, 3.0519]),
        "0:1":    (7, [3.9300, 3.7351, 3.5800, 3.4555, 3.3508, 3.2800, 3.2337, 3.1932, 3.1592, 3.1319, 3.1121, 3.1000, 3.0923, 3.0852, 3.0787, 3.0728, 3.0676, 3.0630, 3.0591, 3.0559, 3.0533, 3.0515, 3.0504, 3.0500]),
    },
    "Dirac_p": {
        "1:0":    (2, [1.6911, 1.8153, 1.9579, 2.1044, 2.2446, 2.3762, 2.4969, 2.6006, 2.6863, 2.7606, 2.8160, 2.8578, 2.8959, 2.9292, 2.9567, 2.9772, 2.9898, 2.9978, 3.0051, 3.0119, 3.0180, 3.0235, 3.0283, 3.0324, 3.0358, 3.0385, 3.0404, 3.0416, 3.0420]),
        "10^4:1": (2, [3.7109, 3.3172, 3.1849, 3.1158, 3.0794, 3.0571, 3.0419, 3.0327, 3.0279, 3.0245, 3.0232, 3.0236, 3.0247, 3.0263, 3.0280, 3.0298, 3.0314, 3.0328, 3.0342, 3.0356, 3.0370, 3.0384, 3.0399, 3.0413, 3.0428, 3.0442, 3.0457, 3.0471, 3.0486]),
        "1:1":    (3, [4.0573, 3.6416, 3.4192, 3.3070, 3.2359, 3.1830, 3.1460, 3.1201, 3.0998, 3.0851, 3.0734, 3.0624, 3.0527, 3.0451, 3.0400, 3.0382, 3.0382, 3.0383, 3.0384, 3.0387, 3.0392, 3.0399, 3.0409, 3.0422, 3.0439, 3.0460, 3.0485, 3.0516]),
        "1:10^4": (2, [4.0506, 3.5532, 3.3607, 3.2537, 3.1939, 3.1556, 3.1291, 3.1107, 3.0973, 3.0867, 3.0792, 3.0736, 3.0685, 3.0641, 3.0606, 3.0581, 3.0567, 3.0560, 3.0553, 3.0547, 3.0542, 3.0537, 3.0533, 3.0530, 3.0527, 3.0525, 3.0523, 3.0522, 3.0522]),
        "0:1":    (7, [3.9299, 3.7343, 3.5795, 3.4569, 3.3543, 3.2838, 3.2358, 3.1934, 3.1573, 3.1285, 3.1076, 3.0957, 3.0888, 3.0824, 3.0766, 3.0714, 3.0668, 3.0628, 3.0593, 3.0565, 3.0543, 3.0528, 3.0518, 3.0515]),
    },
    "cScalar_s": {
        "1:0":    (1, [2.0469, 2.1411, 2.2542, 2.3698, 2.4802, 2.5802, 2.6681, 2.7421, 2.8026, 2.8518, 2.8938, 2.9246, 2.9475, 2.9681, 2.9860, 3.0007, 3.0118, 3.0187, 3.0232, 3.0275, 3.0313, 3.0349, 3.0380, 3.0408, 3.0432, 3.0452, 3.0467, 3.0479, 3.0486, 3.0488]),
        "10^4:1": (2, [3.3437, 3.1406, 3.0729, 3.0386, 3.0222, 3.0129, 3.0072, 3.0046, 3.0053, 3.0071, 3.0091, 3.0113, 3.0142, 3.0172, 3.0204, 3.0232, 3.0255, 3.0274, 3.0293, 3.0312, 3.0329, 3.0346, 3.0362, 3.0376, 3.0390, 3.0402, 3.0412, 3.0420, 3.0427]),
        "1:1":    (3, [3.6946, 3.4258, 3.2831, 3.2008, 3.1477, 3.1079, 3.0834, 3.0728, 3.0656, 3.0604, 3.0556, 3.0511, 3.0470, 3.0438, 3.0416, 3.0408, 3.0408, 3.0408, 3.0408, 3.0408, 3.0409, 3.0409, 3.0410, 3.0411, 3.0412, 3.0414, 3.0416, 3.0418]),
        "1:10^4": (2, [3.7449, 3.4180, 3.2832, 3.2064, 3.1625, 3.1348, 3.1171, 3.1047, 3.0952, 3.0876, 3.0815, 3.0764, 3.0717, 3.0674, 3.0638, 3.0608, 3.0585, 3.0566, 3.0548, 3.0531, 3.0514, 3.0499, 3.0486, 3.0474, 3.0464, 3.0455, 3.0449, 3.0445, 3.0444]),
        "0:1":    (4, [3.9421, 3.7581, 3.6051, 3.4803, 3.3833, 3.3083, 3.2499, 3.2014, 3.1671, 3.1421, 3.1195, 3.1000, 3.0843, 3.0733, 3.0675, 3.0648, 3.0623, 3.0601, 3.0581, 3.0563, 3.0548, 3.0536, 3.0525, 3.0517, 3.0512, 3.0508, 3.0507]),
    },
    "cScalar_p": {
        "1:0":    (1, [2.0470, 2.1411, 2.2544, 2.3701, 2.4805, 2.5805, 2.6684, 2.7423, 2.8028, 2.8520, 2.8941, 2.9248, 2.9476, 2.9682, 2.9860, 3.0007, 3.0118, 3.0187, 3.0233, 3.0275, 3.0314, 3.0350, 3.0382, 3.0410, 3.0434, 3.0454, 3.0470, 3.0482, 3.0489, 3.0491]),
        "10^4:1": (2, [3.6047, 3.2779, 3.1640, 3.1043, 3.0729, 3.0550, 3.0457, 3.0400, 3.0357, 3.0324, 3.0310, 3.0311, 3.0313, 3.0316, 3.0320, 3.0325, 3.0329, 3.0334, 3.0339, 3.0345, 3.0352, 3.0360, 3.0368, 3.0377, 3.0386, 3.0396, 3.0406, 3.0417, 3.0429]),
        "1:1":    (3, [3.9285, 3.5675, 3.3740, 3.2575, 3.1901, 3.1602, 3.1393, 3.1168, 3.0963, 3.0831, 3.0758, 3.0694, 3.0642, 3.0602, 3.0574, 3.0560, 3.0554, 3.0548, 3.0543, 3.0538, 3.0534, 3.0530, 3.0528, 3.0525, 3.0523, 3.0522, 3.0521, 3.0521]),
        "1:10^4": (2, [3.8503, 3.4567, 3.3020, 3.2154, 3.1666, 3.1352, 3.1134, 3.0982, 3.0872, 3.0784, 3.0722, 3.0677, 3.0637, 3.0603, 3.0575, 3.0553, 3.0537, 3.0524, 3.0512, 3.0500, 3.0490, 3.0480, 3.0471, 3.0464, 3.0457, 3.0452, 3.0448, 3.0446, 3.0445]),
        "0:1":    (4, [3.9423, 3.7583, 3.6053, 3.4805, 3.3834, 3.3084, 3.2500, 3.2015, 3.1672, 3.1422, 3.1196, 3.1001, 3.0845, 3.0734, 3.0676, 3.0648, 3.0623, 3.0600, 3.0580, 3.0562, 3.0547, 3.0534, 3.0524, 3.0515, 3.0510, 3.0506, 3.0505]),
    },
}

def _cp_crossing(m_start, neff_arr, thresh, increasing=False):
    ms = np.arange(m_start, m_start + len(neff_arr), dtype=float)
    ns = np.asarray(neff_arr, dtype=float)
    lm = np.log(ms)
    idx = np.where(ns < thresh)[0][-1] if increasing else np.where(ns > thresh)[0][-1]
    t = (thresh - ns[idx]) / (ns[idx + 1] - ns[idx])
    m_ll = float(np.exp(lm[idx] + t * (lm[idx + 1] - lm[idx])))
    sp = PchipInterpolator(lm, ns)
    m_pc = float(np.exp(brentq(lambda x: float(sp(x)) - thresh, lm[idx], lm[idx + 1], xtol=1e-7)))
    return m_ll, m_pc

print("     [Table 4.2a] Direct ACT DR6 re-evaluation of Chu & Pradler (2024) Table 1 from published Figs. 2 & 3:")
cp_act_bounds = {}
_max_cp_tab1_err = 0.0
_max_cp_interp_diff = 0.0
for cname in ["Dirac_s", "Dirac_p", "cScalar_s", "cScalar_p"]:
    for r_lbl in ["1:0", "10^4:1", "1:1", "1:10^4", "0:1"]:
        m0, narr = CP_FIG_CURVES[cname][r_lbl]
        inc = (r_lbl == "1:0")
        pub = CP_TAB1_PUB[cname][r_lbl]
        if inc:
            b_pl, pc_pl = _cp_crossing(m0, narr, 2.660, True)
            b_he, pc_he = _cp_crossing(m0, narr, 2.586, True)
            b_lb, pc_lb = _cp_crossing(m0, narr, 2.605, True)
            b_all, pc_all = _cp_crossing(m0, narr, 2.674, True)
            b_1t, pc_1t = np.nan, np.nan
            _max_cp_interp_diff = max(_max_cp_interp_diff, abs(b_pl-pc_pl), abs(b_he-pc_he), abs(b_lb-pc_lb), abs(b_all-pc_all))
            print(f"       {cname:9s} {r_lbl:6s}: Tab1={pub:4.1f} | FigPl={b_pl:5.2f} | ACT+He(>{2.586:.3f})>{b_he:5.2f} | ACT-LB(>{2.605:.3f})>{b_lb:5.2f} | ACT+D+He(>{2.674:.3f})>{b_all:5.2f} | 1t: -- MeV")
        else:
            b_pl, pc_pl = _cp_crossing(m0, narr, 3.330, False)
            b_he, pc_he = _cp_crossing(m0, narr, 3.134, False)
            b_lb, pc_lb = _cp_crossing(m0, narr, 3.115, False)
            b_all, pc_all = _cp_crossing(m0, narr, 3.106, False)
            b_1t, pc_1t = _cp_crossing(m0, narr, 3.080, False)
            _max_cp_interp_diff = max(_max_cp_interp_diff, abs(b_pl-pc_pl), abs(b_he-pc_he), abs(b_lb-pc_lb), abs(b_all-pc_all), abs(b_1t-pc_1t))
            print(f"       {cname:9s} {r_lbl:6s}: Tab1={pub:4.1f} | FigPl={b_pl:5.2f} | ACT+He(<3.134)>{b_he:5.2f} | ACT-LB(<3.115)>{b_lb:5.2f} | ACT+D+He(<3.106)>{b_all:5.2f} | 1t(<3.08)>{b_1t:5.2f} MeV")
        _max_cp_tab1_err = max(_max_cp_tab1_err, abs(b_pl - pub))
        cp_act_bounds[(cname, r_lbl)] = dict(pub=pub, pl=b_pl, he=b_he, lb=b_lb, all=b_all, t1=b_1t)
        if r_lbl in ("1:0", "1:1", "1:10^4", "0:1"):
            assert b_he > 6.00 and b_lb > 6.20 and b_all > 7.00
print(f"     Reproduced all 20 published Chu & Pradler Table 1 entries to max diff {_max_cp_tab1_err:.3f} MeV (log-m lin vs PCHIP max diff {_max_cp_interp_diff:.3f} MeV).")
assert _max_cp_tab1_err < 0.19 and _max_cp_interp_diff < 0.08

# Table 4.2b: Independent 2-sector Escudero (2019) ODE benchmark (f_chi=100%, <sv>_eff=4e-26 cm^3/s)
# Explicitly distinct from Chu & Pradler's 3-sector 5-variable calculation (validated above vs Escudero Tables 2, 6, 8).
_m_tab1 = np.array([1.0, 1.4, 1.8, 2.3, 3.0, 3.8, 4.8, 6.0, 7.5, 9.2, 11.5, 14.0, 17.0, 20.5])
print("     [Table 4.2b] Independent 2-sector Escudero (2019) ODE benchmark (f_chi=100%, <sv>_eff=4e-26 cm^3/s):")
esc2_bounds = {}
for cname, g, fm in [("Dirac", 4, True), ("cScalar", 2, False)]:
    for r_lbl, r_val in [("0:1", 0.0), ("1:10^4", 1e-4), ("1:10^3", 1e-3), ("1:10^2", 1e-2),
                         ("1:1", 1.0), ("10^2:1", 1e2), ("10^3:1", 1e3), ("10^4:1", 1e4)]:
        if r_val == 0.0:
            md, sv = "NU_dom", 0.0
        else:
            be = r_val / (1.0 + r_val); bn = 1.0 / (1.0 + r_val)
            md = "EM_dom" if be >= 0.5 else "NU_dom"
            sv = (bn if md == "EM_dom" else be) * 4.0e-26
        vals = np.array([Neff_cal(m, g, fm, md, sv) for m in _m_tab1])
        sp_n = CubicSpline(_m_tab1, vals)
        def _hi_root(lim):
            if vals[0] <= lim: return np.nan
            idx = np.where(vals > lim)[0][-1]
            if idx == len(_m_tab1) - 1: return np.inf
            return brentq(lambda m: float(sp_n(m)) - lim, _m_tab1[idx], _m_tab1[idx + 1], xtol=1e-3)
        b_pl = _hi_root(3.330); b_he = _hi_root(3.134); b_lb = _hi_root(3.115)
        b_all = _hi_root(3.106); b_1t = _hi_root(3.080)
        esc2_bounds[(cname, r_lbl)] = dict(pl=b_pl, he=b_he, lb=b_lb, all=b_all, t1=b_1t)
        print(f"       {cname:7s} {r_lbl:7s}: Pl(<3.33)>{b_pl:5.2f} | ACT+He(<3.134)>{b_he:5.2f} | ACT-LB(<3.115)>{b_lb:5.2f} | ACT+D+He(<3.106)>{b_all:5.2f} | 1t(<3.08)>{b_1t:5.2f} MeV")
        if r_val <= 1.0:
            assert b_he > 6.90 and b_lb > 7.80
# Verify exact 10^2:1 threshold behavior (complex scalar at P-ACT-LB+He dips to 5.01 MeV < 5.15 MeV, still > 4.45 MeV)
assert 4.45 < esc2_bounds[("cScalar", "10^2:1")]["he"] < 5.15
assert esc2_bounds[("cScalar", "10^2:1")]["lb"] > 5.15 and esc2_bounds[("Dirac", "10^2:1")]["he"] > 5.15

# [A6c] Minimal fractional thermal mDM (f_chi <= 0.4%): permitted Br_EM + global nu-dominated bounds + tracks
print("\n[A6c] Minimal thermal fractional mDM (f_chi <= 0.4%) across m_chi in [1, 15] MeV:")
def _sv_e_dirac(m, eps):
    if m <= m_e_MeV: return 0.0
    rat = (m_e_MeV / m)**2
    return (np.pi * alpha_em**2 * eps**2 / m**2) * (1.0 + 0.5*rat) * np.sqrt(1.0 - rat) * _MeVm2_to_cm3s

# Permitted Br_EM upper bounds at f_chi = 0.4% (thermal freeze-out <sv>_tot = 8e-26 * (16+ln(1/f))/16 / f = 2.69e-23 cm^3/s)
_sv_tot_04 = 8.0e-26 * ((16.0 + np.log(1.0 / 0.004)) / 16.0) / 0.004
for m_chk in [1.0, 2.0, 3.0, 4.0, 5.0]:
    eps_slac = 1e-4 * (m_chk / 5.0)**0.6
    br_slac = _sv_e_dirac(m_chk, eps_slac) / _sv_tot_04
    # CMB p_ann bound (ACT DR6 P-ACT-LB: p_ann < 3.6e-28 cm^3/s/GeV, Dirac factor 1/2, f_eff=0.65)
    sv_pann = 2.0 * 3.6e-31 * m_chk / (0.65 * 0.004**2)
    br_pann = sv_pann / _sv_tot_04
    assert br_slac < 0.11 and br_pann < 0.015
    print(f"     m={m_chk:3.1f} MeV (sv_tot={_sv_tot_04:.2e}): SLAC eps<={eps_slac:.2e} -> Br_EM<={br_slac:.4f} | CMB p_ann(Dirac) -> Br_EM<={br_pann:.4f}")

# 21-cm cooling-permitted (A=0.50 K, z=17.2, f_chi=0.4%, +ann) epsilon & Br_EM upper bounds at m=1, 3, 5 MeV:
for m_21, e_lo_g, e_mid_g, e_hi_g in [(1.0, 1e-6, 8e-6, 4e-5), (3.0, 2e-6, 1.4e-5, 6e-5), (5.0, 8e-6, 1.5e-5, 3e-5)]:
    def _t21_ann(ep):
        s_ = solve_thermal_history(m_21, 0.004, ep, c18, cmb21_kw=kw_500, include_ann=True, z_end=16.8, rtol=1e-6)
        xe_, Tb_, _, _ = s_.sol(np.log(18.2))
        return T21_opt_mK(17.2, Tb_, xe_, c18) + 500.0
    ep_lo = brentq(_t21_ann, e_lo_g, e_mid_g, xtol=1e-7)
    ep_hi = brentq(_t21_ann, e_mid_g, e_hi_g, xtol=1e-7)
    br_lo = _sv_e_dirac(m_21, ep_lo) / _sv_tot_04
    br_hi = _sv_e_dirac(m_21, ep_hi) / _sv_tot_04
    assert br_hi < 0.03
    print(f"     21-cm+ann A=0.50 K window (f=0.4%, m={m_21:3.1f} MeV): eps in [{ep_lo:.2e}, {ep_hi:.2e}] -> Br_EM in [{br_lo:.2e}, {br_hi:.2e}]")

# Cross-check conservative NU_dom vs Chu & Pradler Table 3 (f=0.2%, eps=1e-4) and extend down to m=2..5 MeV
print("     Chu & Pradler Table 3 cross-check & extension to m=2..5 MeV (f=0.2%, eps=1e-4):")
for m_t, cp_n in [(10, 3.119), (8, 3.193), (7, 3.268), (6, 3.352), (5, np.nan), (4, np.nan), (3, np.nan), (2, np.nan)]:
    sv_e_t = _sv_e_dirac(m_t, 1e-4)
    n_nu_cons = Neff_cal(m_t, 4, True, "NU_dom", 0.5 * sv_e_t)   # conservative lower bound (1/2 factor, no Coulomb)
    n_nu_full = Neff_cal(m_t, 4, True, "NU_dom", sv_e_t)
    n_em_coul = Neff_cal(m_t, 4, True, "EM_dom", 0.5 * 5.0e-23)  # Coulomb-locked upper bracket
    if not np.isnan(cp_n):
        assert n_nu_cons < cp_n < n_em_coul  # Chu & Pradler 3-sector value strictly bracketed!
        print(f"       m={m_t:2d} MeV: NU_dom(cons)={n_nu_cons:.3f} <= CP_Tab3={cp_n:5.3f} <= Coulomb_EM={n_em_coul:.3f}")
    else:
        print(f"       m={m_t:2d} MeV: NU_dom(cons)={n_nu_cons:.3f}  (not in CP Tab 3)  <= Coulomb_EM={n_em_coul:.3f}")

# Non-minimal fine-tuned Delta N_eff = 0 cancellation ridge (requires extra p-wave EM mediator giving Br_EM ~ 1):
for cname, g, fm in [("Dirac", 4, True), ("cScalar", 2, False)]:
    ridge_strs = []
    for m_r in [3.0, 5.0]:
        lx = brentq(lambda x: Neff_cal(m_r, g, fm, "EM_dom", 10.0**x) - 3.044, -35.0, -25.0, xtol=1e-3)
        sv_r = 10.0**lx
        ridge_strs.append(f"m={m_r:.0f} MeV: sv_nu_exch={sv_r:.2e} (Br_nu@0.4%={sv_r/(0.5*_sv_tot_04):.2e})")
    print(f"     Non-minimal cancellation ridge ({cname:7s}): " + "; ".join(ridge_strs))

# Unconditional global minimum N_eff over ALL sv_e >= 0 (ANY nu-dominated Br_EM:Br_nu, ANY eps >= 0, ANY f_chi)
def _min_neff_nudom(m_chi, g_chi, ferm):
    grid = np.linspace(-33.0, -24.0, 10)
    vals = [Neff_cal(m_chi, g_chi, ferm, "NU_dom", 10.0**x) for x in grid]
    idx = int(np.argmin(vals))
    res = minimize_scalar(lambda x: Neff_cal(m_chi, g_chi, ferm, "NU_dom", 10.0**x),
                          bounds=(grid[max(0, idx-1)], grid[min(len(grid)-1, idx+1)]),
                          method="bounded", options={"xatol": 3e-2})
    return res.fun

_m_glob = np.array([2.0, 3.0, 4.0, 5.0, 5.15, 6.0, 7.5, 9.5, 12.0, 15.0])
glob_bounds = {}
for cname, g, fm in [("Dirac", 4, True), ("cScalar", 2, False)]:
    n_mins = np.array([_min_neff_nudom(m, g, fm) for m in _m_glob])
    sp_g = CubicSpline(_m_glob, n_mins)
    g_pl  = brentq(lambda m: float(sp_g(m)) - 3.330, 2.0, 15.0, xtol=1e-3)
    g_pe  = brentq(lambda m: float(sp_g(m)) - 3.214, 2.0, 15.0, xtol=1e-3)
    g_he  = brentq(lambda m: float(sp_g(m)) - 3.134, 2.0, 15.0, xtol=1e-3)
    g_lb  = brentq(lambda m: float(sp_g(m)) - 3.115, 2.0, 15.0, xtol=1e-3)
    g_all = brentq(lambda m: float(sp_g(m)) - 3.106, 2.0, 15.0, xtol=1e-3)
    g_1t  = brentq(lambda m: float(sp_g(m)) - 3.080, 2.0, 15.0, xtol=1e-3)
    glob_bounds[cname] = dict(n515=n_mins[4], pl=g_pl, pe=g_pe, he=g_he, lb=g_lb, all=g_all, t1=g_1t)
    print(f"     Global nu-dominated min ({cname:7s}): min Neff(2,3,4,5,5.15)={n_mins[0]:.3f},{n_mins[1]:.3f},{n_mins[2]:.3f},{n_mins[3]:.3f},{n_mins[4]:.3f}")
    print(f"       Global m_min (ALL nu-dom Br, ANY eps>=0, ANY f_chi): Pl>{g_pl:.2f} | posEx(<3.214)>{g_pe:.2f} | ACT+He>{g_he:.2f} | ACT-LB>{g_lb:.2f} | ACT+D+He>{g_all:.2f} | 1t<3.08>{g_1t:.2f} MeV")

# Exact 21-cm-optimal eps_opt(m) track (Dirac & cScalar, conservative NU_dom lower bound)
_m_trk = np.array([2.0, 3.0, 4.0, 5.0, 5.15, 6.5, 8.0, 10.0, 12.5, 15.5])
for cname, g, fm, scale_pw in [("Dirac", 4, True, 1.0), ("cScalar", 2, False, 0.2)]:
    vals_opt = np.array([Neff_cal(m, g, fm, "NU_dom", 0.5 * scale_pw * _sv_e_dirac(m, 2.4e-5*(m/10.0)**0.45)) for m in _m_trk])
    vals_s1e4 = np.array([Neff_cal(m, g, fm, "NU_dom", 0.5 * scale_pw * _sv_e_dirac(m, 1e-4)) for m in _m_trk])
    sp_o = CubicSpline(_m_trk, vals_opt); sp_s = CubicSpline(_m_trk, vals_s1e4)
    bo_pe = brentq(lambda m: float(sp_o(m)) - 3.214, 2.0, 15.5, xtol=1e-3)
    bo_he = brentq(lambda m: float(sp_o(m)) - 3.134, 2.0, 15.5, xtol=1e-3)
    bo_lb = brentq(lambda m: float(sp_o(m)) - 3.115, 2.0, 15.5, xtol=1e-3)
    bo_al = brentq(lambda m: float(sp_o(m)) - 3.106, 2.0, 15.5, xtol=1e-3)
    bo_1t = brentq(lambda m: float(sp_o(m)) - 3.080, 2.0, 15.5, xtol=1e-3)
    bs_he = brentq(lambda m: float(sp_s(m)) - 3.134, 2.0, 15.5, xtol=1e-3)
    bs_al = brentq(lambda m: float(sp_s(m)) - 3.106, 2.0, 15.5, xtol=1e-3)
    bs_1t = brentq(lambda m: float(sp_s(m)) - 3.080, 2.0, 15.5, xtol=1e-3)
    print(f"     Minimal mDM eps_opt ({cname:7s}): Neff(5.15)={vals_opt[4]:.3f} | m_min: posEx>{bo_pe:.2f}, ACT+He>{bo_he:.2f}, ACT-LB>{bo_lb:.2f}, ACT+D+He>{bo_al:.2f}, 1t<3.08>{bo_1t:.2f} MeV")
    print(f"     Minimal mDM eps=1e-4({cname:7s}): m_min: ACT+He>{bs_he:.2f}, ACT+D+He>{bs_al:.2f}, 1t<3.08>{bs_1t:.2f} MeV")
    assert bo_pe > roots["CMB500_z172_m10"][2]  # Closed even under positive-excess prior!

# Key joint closure assertions for minimal thermal mDM (A=0.50 K: m_max = 5.15 MeV at z=17.2, 4.45 MeV at z=16.0):
assert glob_bounds["Dirac"]["he"] > 1.50 * roots["CMB500_z172_m10"][2]    # Dirac nu-dom >= 1.5x gap under P-ACT-LB+He
assert glob_bounds["cScalar"]["he"] > 1.34 * roots["CMB500_z172_m10"][2]  # cScalar nu-dom >= 1.34x gap under P-ACT-LB+He
assert m_pure_em_ni["P-ACT-LB+He"][0] > 1.64 * roots["CMB500_z172_m10"][2]
assert m_pure_em_ni["P-ACT-LB+He"][1] > 1.11 * roots["CMB500_z172_m10"][2]

# Assert that our parameter-free global nu-dominated floor conservatively bounds from below EVERY
# neutrino-dominated (1:10^4 and 0:1, s- and p-wave) curve in Chu & Pradler Figs. 2 & 3 across ALL datasets!
for g_key, cp_keys in [("Dirac", ("Dirac_s", "Dirac_p")), ("cScalar", ("cScalar_s", "cScalar_p"))]:
    for cpk in cp_keys:
        for r_nu in ("1:10^4", "0:1"):
            for d_k in ("pl", "he", "lb", "all", "t1"):
                assert glob_bounds[g_key][d_k] < cp_act_bounds[(cpk, r_nu)][d_k], (
                    f"Global NU_dom floor {g_key} {d_k}={glob_bounds[g_key][d_k]:.3f} >= CP {cpk} {r_nu}={cp_act_bounds[(cpk, r_nu)][d_k]:.3f}"
                )
print("     Confirmed: global NU_dom lower floor strictly bounds ALL Chu & Pradler nu-dominated (1:10^4, 0:1) curves from below across Planck & ACT DR6.")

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
T0_es = 10.0**np.polyval(np.polyfit(x_es, np.log10(T_es), 6), x_es)
E_emp = T_es - T0_es
Q_es, _ = np.linalg.qr(np.column_stack([T_es * x_es**k for k in range(7)]))
P_es = lambda v: v - Q_es @ (Q_es.T @ v)
P_es_nl = lambda v: (T0_es + v) - 10.0**np.polyval(np.polyfit(x_es, np.log10(T0_es + v), 6), x_es)
kern = np.ones(7) / 7.0
E_sm = np.convolve(E_emp, kern, mode="valid")
amp19_mK = np.hypot(c19, s19) * 1e3
amp20_mK = np.hypot(c20, s20) * 1e3
z_emp = (1.0 - 0.12) / 0.43
cl_emp = (1.0 - stats.norm.sf(z_emp)) * 100.0
print(f"     Pure-sinusoid fig1 fit amplitudes: Singh19(P=12.3)={amp19_mK:.2f} mK, Sims20(P=12.49,b=-1.05)={amp20_mK:.2f} mK")
print(f"     SARAS 3 matched-filter baseline (Singh et al. 2022, obs zeta=0.12+/-0.43): Empirical EDGES residual E[zeta]=1.000 -> {z_emp:.2f}s ({cl_emp:.2f}% 1-sided CL, published 98%)")

mf_results = {}
for lbl, vec in [
    ("EDGES FG (0.53 K, 78.1, 18.7, 7)", flat_gauss(nu_es, 0.53, 78.1, 18.7, 7.0)),
    ("EDGES FG (0.50 K, 78.0, 19.0, 7)", flat_gauss(nu_es, 0.50, 78.0, 19.0, 7.0)),
    ("Fitted Singh19 Sin (84.2 mK)",     c19*np.cos(2*np.pi*nu_es/12.3) + s19*np.sin(2*np.pi*nu_es/12.3)),
    ("Fitted Sims20 DampedSin (83.8 mK)",((nu_es/75.0)**(-1.05))*(c20*np.cos(2*np.pi*nu_es/12.49) + s20*np.sin(2*np.pi*nu_es/12.49))),
]:
    v_sm = np.convolve(P_es(vec), kern, mode="valid")
    v_sm_nl = np.convolve(P_es_nl(vec), kern, mode="valid")
    z_exp = np.dot(v_sm, E_sm) / np.dot(E_sm, E_sm)
    z_sig = (z_exp - 0.12) / 0.43
    cl = (1.0 - stats.norm.sf(z_sig)) * 100.0
    corr = np.corrcoef(v_sm, E_sm)[0, 1]
    z_exp_nl = np.dot(v_sm_nl, E_sm) / np.dot(E_sm, E_sm)
    z_sig_nl = (z_exp_nl - 0.12) / 0.43
    mf_results[lbl] = (z_exp, z_sig, cl, corr, z_exp_nl, z_sig_nl)
    print(f"     SARAS 3 matched-filter: {lbl:35s} -> lin E[zeta]={z_exp:.3f} ({z_sig:.2f}s, {cl:.2f}% 1s CL, r={corr:+.4f}) | nl E[zeta]={z_exp_nl:.3f} ({z_sig_nl:.2f}s)")

# Linear scaling to the ~60 mK joint-fit sinusoidal amplitude (with standard 21-cm Gaussian) of Singh19 / Sims20:
z19_60 = mf_results["Fitted Singh19 Sin (84.2 mK)"][0] * (60.0 / amp19_mK)
z20_60 = mf_results["Fitted Sims20 DampedSin (83.8 mK)"][0] * (60.0 / amp20_mK)
print(f"     Rescaled to 60 mK joint-fit amplitude: Singh19 E[zeta]={z19_60:.3f} ({(z19_60-0.12)/0.43:.2f}s), Sims20 E[zeta]={z20_60:.3f} ({(z20_60-0.12)/0.43:.2f}s)")

assert abs(mf_results["EDGES FG (0.53 K, 78.1, 18.7, 7)"][0] - 0.702) < 0.005
assert abs(mf_results["EDGES FG (0.53 K, 78.1, 18.7, 7)"][1] - 1.35) < 0.02
assert abs(mf_results["Fitted Singh19 Sin (84.2 mK)"][0] - 1.062) < 0.005
assert abs(mf_results["Fitted Sims20 DampedSin (83.8 mK)"][0] - 1.064) < 0.005
assert abs(mf_results["Fitted Singh19 Sin (84.2 mK)"][1] - 2.19) < 0.02

print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED IN {time.time() - T_START:.2f} s (exit 0)")
print("=" * 78)
