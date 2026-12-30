#!/usr/bin/env python3
"""
Independent self-contained verification suite for Physics Commons PC-88 (PC-000088):
"Physical drivers and lifetimes of galactic spiral arms" (Revision 2).

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network or external files.
Recomputes every analytical identity (including Debattista, Gerhard & Sevenster 2002
Eq. 13 and the 2D-to-1D snapshot-computable slit reduction), gauge nullspace check,
Abel inversion, parametric identifiability test, axisymmetric radial-drift bias/bound
check, Monte Carlo error budget, and published-catalog statistic reported in
SOLUTION.md, README.md, and CHANGES.md, and exits 0 if and only if every assertion passes.
"""

import math
import time
import numpy as np
from scipy import integrate, interpolate, linalg, optimize, special, stats

KMS_KPC_TO_GYR = 1.0227121650537077  # 1 km/s/kpc in Gyr^-1 (exact IAU km, pc, yr)

# =============================================================================
# EMBEDDED PUBLISHED DATA (verified verbatim from primary arXiv LaTeX sources)
# =============================================================================

# Quinn et al. (2026, ApJ 997, 363; arXiv:2507.22793) Table 2:
# All 68 m=2 spiral episodes across 10 FIRE-2 MW-mass cosmological simulations.
# Format: (sim, t_start, t_end, r_min, r_max, Op_min, Op_max, a2_max, r_peak, r_CR, dt, dR)
FIRE2_EPISODES = [
    ("m12i", 9.8, 10.8, 3.0, 7.2, 16.8, 18.8, 0.061, 4.8, 8.7, 1.0, 4.2),
    ("m12i", 10.3, 11.3, 2.7, 8.4, 27.2, 27.2, 0.030, 8.1, 6.6, 1.0, 5.7),
    ("m12i", 10.3, 12.05, 4.2, 8.4, 10.5, 12.6, 0.069, 8.1, 11.4, 1.75, 4.2),
    ("m12i", 10.8, 12.05, 3.3, 9.0, 20.9, 23.0, 0.054, 9.0, 8.1, 1.25, 5.7),
    ("m12i", 12.05, 13.3, 5.4, 9.3, 16.8, 18.8, 0.045, 9.3, 9.9, 1.25, 3.9),
    ("m12i", 11.05, 13.3, 2.1, 8.6, 27.2, 31.4, 0.043, 3.9, 6.3, 2.25, 6.5),
    ("m12f", 7.8, 9.3, 2.1, 9.4, 31.4, 31.4, 0.050, 3.0, 5.7, 1.5, 7.3),
    ("m12f", 9.05, 10.05, 6.3, 10.8, 6.3, 8.4, 0.070, 10.5, None, 1.0, 4.5),
    ("m12f", 7.8, 10.3, 3.3, 9.0, 16.8, 20.9, 0.083, 5.7, 8.1, 2.5, 5.7),
    ("m12f", 9.8, 10.8, 2.7, 11.7, 25.1, 27.2, 0.058, 11.1, 7.2, 1.0, 9.0),
    ("m12f", 9.55, 11.3, 2.1, 11.2, 33.5, 33.5, 0.033, 6.3, 5.7, 1.75, 9.1),
    ("m12f", 10.05, 12.3, 5.4, 12.0, 8.4, 10.5, 0.192, 12.0, 13.8, 2.25, 6.6),
    ("m12f", 11.3, 12.3, 2.4, 12.3, 29.3, 33.5, 0.041, 9.3, 6.3, 1.0, 9.9),
    ("m12f", 12.05, 13.05, 6.0, 12.9, 4.2, 6.3, 0.079, 12.9, None, 1.0, 6.9),
    ("m12f", 10.55, 13.05, 4.8, 12.9, 14.7, 20.9, 0.098, 7.8, 9.3, 2.5, 8.1),
    ("m12m", 9.05, 11.55, 2.1, 12.3, 27.2, 29.3, 0.049, 9.0, 7.2, 2.5, 10.2),
    ("m12m", 10.3, 12.3, 6.6, 12.0, 8.4, 10.5, 0.078, 12.0, None, 2.0, 5.4),
    ("m12m", 9.05, 13.05, 1.5, 12.3, 14.7, 31.4, 0.170, 3.0, 9.6, 4.0, 10.8),
    ("m12m", 11.3, 13.3, 4.2, 12.3, 14.7, 16.8, 0.064, 12.3, 11.7, 2.0, 8.1),
    ("m12b", 9.3, 10.3, 2.1, 6.7, 54.5, 54.5, 0.041, 2.4, 4.2, 1.0, 4.6),
    ("m12b", 9.3, 10.3, 2.7, 6.6, 37.7, 39.8, 0.048, 6.6, 5.4, 1.0, 3.9),
    ("m12b", 10.05, 11.05, 2.7, 8.1, 31.4, 35.6, 0.078, 7.5, 6.0, 1.0, 5.4),
    ("m12b", 10.3, 13.05, 8.4, 10.5, 6.3, 10.5, 0.168, 10.5, None, 2.75, 2.1),
    ("m12b", 11.05, 13.3, 2.1, 10.0, 14.7, 16.8, 0.104, 8.1, 10.5, 2.25, 7.9),
    ("m12b", 9.05, 13.3, 2.1, 10.8, 23.0, 25.1, 0.116, 9.9, 7.5, 4.25, 8.7),
    ("m12c", 9.3, 10.3, 3.6, 9.1, 10.5, 14.7, 0.058, 8.1, 9.6, 1.0, 5.5),
    ("m12c", 9.05, 10.8, 1.5, 9.0, 25.1, 25.1, 0.046, 7.8, 6.3, 1.75, 7.5),
    ("m12c", 10.05, 11.3, 5.7, 9.0, 8.4, 10.5, 0.056, 9.0, 12.3, 1.25, 3.3),
    ("m12c", 9.05, 11.8, 1.5, 8.4, 33.5, 35.6, 0.076, 1.5, 5.1, 2.75, 6.9),
    ("m12c", 11.55, 12.55, 5.4, 9.6, 8.4, 8.4, 0.096, 9.6, None, 1.0, 4.2),
    ("m12c", 12.3, 13.3, 4.8, 9.9, 10.5, 12.6, 0.082, 9.0, 11.4, 1.0, 5.1),
    ("m12c", 10.8, 13.05, 2.1, 9.9, 23.0, 27.2, 0.083, 9.6, 6.6, 2.25, 7.8),
    ("m12c", 11.55, 13.3, 1.5, 9.1, 29.3, 35.6, 0.039, 7.5, 5.4, 1.75, 7.6),
    ("Romeo", 7.3, 10.3, 8.1, 11.7, 8.4, 12.6, 0.113, 11.7, 11.4, 3.0, 3.6),
    ("Romeo", 7.3, 10.8, 3.3, 11.1, 10.5, 20.9, 0.112, 11.1, 8.4, 3.5, 7.8),
    ("Romeo", 7.3, 11.05, 2.4, 10.7, 25.1, 29.3, 0.049, 9.6, 6.0, 3.75, 8.3),
    ("Romeo", 10.55, 11.55, 7.2, 7.8, 33.5, 33.5, 0.018, 7.8, 5.4, 1.0, 0.6),
    ("Romeo", 10.05, 12.55, 4.2, 12.8, 16.8, 20.9, 0.054, 12.6, 8.7, 2.5, 8.6),
    ("Romeo", 11.55, 12.55, 9.6, 12.6, 4.2, 6.3, 0.039, 12.6, None, 1.0, 3.0),
    ("Romeo", 11.3, 13.3, 6.3, 12.6, 10.5, 20.9, 0.058, 9.0, 12.0, 2.0, 6.3),
    ("Romeo", 12.3, 13.3, 1.5, 6.0, 56.5, 56.5, 0.022, 1.5, 3.6, 1.0, 4.5),
    ("Juliet", 8.55, 9.8, 1.5, 4.2, 35.6, 37.7, 0.040, 1.8, 5.1, 1.25, 2.7),
    ("Juliet", 8.55, 9.8, 3.9, 6.6, 14.7, 16.8, 0.042, 5.4, 10.2, 1.25, 2.7),
    ("Juliet", 9.55, 10.8, 3.6, 3.9, 18.8, 20.9, 0.023, 3.6, 8.4, 1.25, 0.3),
    ("Juliet", 9.55, 11.05, 2.7, 7.2, 27.2, 31.4, 0.025, 6.3, 6.3, 1.5, 4.5),
    ("Juliet", 10.8, 11.8, 3.3, 6.9, 27.2, 29.3, 0.019, 6.3, 6.6, 1.0, 3.6),
    ("Juliet", 8.55, 11.8, 1.8, 5.4, 44.0, 48.2, 0.028, 2.7, 4.2, 3.25, 3.6),
    ("Juliet", 11.55, 13.3, 5.7, 6.3, 31.4, 35.6, 0.023, 6.3, 5.7, 1.75, 0.6),
    ("Juliet", 11.05, 13.3, 4.8, 8.7, 16.8, 20.9, 0.058, 8.7, 9.3, 2.25, 3.9),
    ("Juliet", 12.05, 13.3, 5.7, 9.0, 8.4, 10.5, 0.034, 8.4, 13.8, 1.25, 3.3),
    ("Romulus", 8.05, 9.05, 2.4, 9.3, 35.6, 37.7, 0.045, 3.0, 5.4, 1.0, 6.9),
    ("Romulus", 8.05, 10.8, 0.3, 10.8, 10.5, 16.8, 0.077, 8.1, 11.7, 2.75, 10.5),
    ("Romulus", 9.3, 11.8, 3.6, 11.7, 31.4, 33.5, 0.033, 9.6, 6.0, 2.5, 8.1),
    ("Romulus", 8.05, 12.3, 3.3, 11.3, 20.9, 29.3, 0.091, 11.1, 7.2, 4.25, 8.0),
    ("Romulus", 11.55, 12.8, 7.5, 13.5, 10.5, 14.7, 0.067, 12.6, None, 1.25, 6.0),
    ("Romulus", 10.8, 13.05, 4.2, 14.0, 12.6, 20.9, 0.069, 13.8, 10.8, 2.25, 9.8),
    ("Remus", 7.3, 8.8, 5.1, 9.9, 8.4, 10.5, 0.040, 7.2, 13.2, 1.5, 4.8),
    ("Remus", 7.8, 10.05, 2.1, 10.0, 25.1, 33.5, 0.047, 9.0, 5.1, 2.25, 7.9),
    ("Remus", 10.8, 12.55, 2.4, 10.9, 29.3, 35.6, 0.021, 10.5, 5.1, 1.75, 8.5),
    ("Remus", 9.3, 12.8, 8.7, 10.8, 4.2, 8.4, 0.055, 10.8, 13.5, 3.5, 2.1),
    ("Remus", 7.3, 13.3, 3.0, 9.9, 14.7, 23.0, 0.066, 9.9, 7.2, 6.0, 6.9),
    ("Remus", 12.3, 13.3, 1.8, 3.3, 54.5, 56.5, 0.022, 1.8, 3.3, 1.0, 1.5),
    ("Thelma", 10.3, 11.3, 4.8, 11.1, 33.5, 33.5, 0.022, 6.9, 5.4, 1.0, 6.3),
    ("Thelma", 10.3, 11.55, 4.8, 11.0, 12.6, 18.8, 0.040, 6.6, 9.9, 1.25, 6.2),
    ("Thelma", 11.05, 12.3, 4.8, 11.1, 12.6, 14.7, 0.057, 11.1, 11.4, 1.25, 6.3),
    ("Thelma", 10.3, 12.3, 1.2, 11.0, 23.0, 31.4, 0.041, 9.9, 6.6, 2.0, 9.8),
    ("Thelma", 12.05, 13.3, 2.4, 11.5, 20.9, 23.0, 0.028, 9.9, 8.1, 1.25, 9.1),
    ("Thelma", 11.55, 13.3, 7.5, 11.7, 6.3, 10.5, 0.125, 11.7, None, 1.75, 4.2),
]

# Querejeta et al. (2025, arXiv:2509.01668) Table A.1 (24 PHANGS-ALMA galaxies):
# (name, spiral_morph, barred, class_CO_Ha)
PHANGS_SAMPLE = [
    ("IC1954", "M", 1, "C"), ("NGC0628", "M", 0, "B"), ("NGC1300", "G", 1, "B"),
    ("NGC1385", "F", 0, "A"), ("NGC1512", "G", 1, "C"), ("NGC1566", "G", 1, "A"),
    ("NGC1672", "G", 1, "B"), ("NGC2090", "G", 0, "C"), ("NGC2283", "F", 1, "A"),
    ("NGC2566", "G", 1, "B"), ("NGC2835", "G", 1, "C"), ("NGC2997", "G", 0, "B"),
    ("NGC3507", "G", 1, "C"), ("NGC3627", "G", 1, "B"), ("NGC4254", "M", 0, "B"),
    ("NGC4303", "M", 1, "A"), ("NGC4321", "G", 1, "B"), ("NGC4535", "M", 1, "C"),
    ("NGC4548", "G", 1, "C"), ("NGC4731", "G", 1, "C"), ("NGC5194", "G", 1, "B"),
    ("NGC5248", "G", 1, "C"), ("NGC5643", "M", 1, "B"), ("NGC6744", "M", 1, "C"),
]


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def exact_mode_fields(R, phi, m=2, pitch_deg=20.0, phi0=0.4,
                      Op_fn=None, gam_fn=None, is_bar=False, uR_axi_fn=None,
                      return_fx=False):
    """Exact 2D continuity-satisfying (Sigma, dSigma, J_dSigma, F_y[, F_x]) with F_R != 0
    and optional axisymmetric radial mass drift F_{R,0} = Sigma0(R) * u_{R,eff}(R)."""
    R_s = np.maximum(R, 1e-10)
    Sigma0 = np.exp(-R_s / 3.0)
    u = R_s / 3.5
    f_env = (u**2) * np.exp(1.0 - u**2)
    df_dR = (2.0 * u / 3.5) * (1.0 - u**2) * np.exp(1.0 - u**2)
    A = 0.35 * Sigma0 * f_env
    dA_dR = 0.35 * Sigma0 * (df_dR - f_env / 3.0)

    if is_bar:
        psi = np.full_like(R_s, -m * phi0)
        dpsi_dR = np.zeros_like(R_s)
    else:
        cot_a = 1.0 / np.tan(np.deg2rad(pitch_deg))
        psi = m * cot_a * np.log(R_s / 4.0) - m * phi0
        dpsi_dR = m * cot_a / R_s

    Op = Op_fn(R_s)
    gam = gam_fn(R_s)
    theta = m * phi + psi
    dSigma = A * np.cos(theta)
    J_dSigma = (A / m) * np.sin(theta)

    # Non-zero non-axisymmetric radial flux F_R = B(R) sin(theta) + C(R) cos(theta)
    B, dB_dR = 25.0 * A, 25.0 * dA_dR
    C, dC_dR = 12.0 * A, 12.0 * dA_dR
    F_R = B * np.sin(theta) + C * np.cos(theta)
    div_R_sin = (B + R_s * dB_dR) / R_s - C * dpsi_dR
    div_R_cos = (C + R_s * dC_dR) / R_s + B * dpsi_dR
    J_div_R = (-div_R_sin / m) * np.cos(theta) + (div_R_cos / m) * np.sin(theta)

    # Optional axisymmetric radial mass flux F_{R,0} = Sigma0 * u_{R,eff}(R)
    # satisfying dSigma0/dt = -(1/R) d/dR(R Sigma0 u_{R,eff})
    if uR_axi_fn is not None:
        F_R = F_R + Sigma0 * uR_axi_fn(R_s)

    Vc = 220.0 * np.tanh(R_s / 1.5)
    F_phi = Sigma0 * Vc + R_s * Op * dSigma - R_s * gam * J_dSigma - R_s * J_div_R
    Sigma = Sigma0 + dSigma
    F_y = F_R * np.sin(phi) + F_phi * np.cos(phi)
    if return_fx:
        F_x = F_R * np.cos(phi) - F_phi * np.sin(phi)
        return Sigma, dSigma, J_dSigma, F_y, F_x
    return Sigma, dSigma, J_dSigma, F_y


def exact_phys_mode_2d_cart(X, Y, m=2, pitch_deg=20.0, phi0=0.4, Op_fn=None, gam_fn=None):
    """Physically positive 2D Cartesian disk (Sigma >= 0.65 Sigma0 > 0) for IFU mock tests."""
    R = np.maximum(np.sqrt(X**2 + Y**2), 1e-10)
    phi = np.arctan2(Y, X)
    Sigma0 = np.exp(-R / 2.5)
    u = R / 3.5
    f_env = (u**2) * np.exp(1.0 - u**2)
    df_dR = (2.0 * u / 3.5) * (1.0 - u**2) * np.exp(1.0 - u**2)
    A = 0.35 * Sigma0 * f_env
    dA_dR = 0.35 * Sigma0 * (df_dR - f_env / 2.5)
    cot_a = 1.0 / np.tan(np.deg2rad(pitch_deg))
    psi = m * cot_a * np.log(R / 4.0) - m * phi0
    dpsi_dR = m * cot_a / R
    theta = m * phi + psi
    dSigma = A * np.cos(theta)
    J_dSigma = (A / m) * np.sin(theta)
    Op = Op_fn(R)
    gam = gam_fn(R)
    B, dB_dR = 20.0 * A, 20.0 * dA_dR
    C, dC_dR = 10.0 * A, 10.0 * dA_dR
    F_R = B * np.sin(theta) + C * np.cos(theta)
    div_R_sin = (B + R * dB_dR) / R - C * dpsi_dR
    div_R_cos = (C + R * dC_dR) / R + B * dpsi_dR
    J_div_R = (-div_R_sin / m) * np.cos(theta) + (div_R_cos / m) * np.sin(theta)
    Vc = 220.0 * np.tanh(R / 1.5)
    F_phi = Sigma0 * Vc + R * Op * dSigma - R * gam * J_dSigma - R * J_div_R
    Sigma = Sigma0 + dSigma
    vy = (F_R * np.sin(phi) + F_phi * np.cos(phi)) / Sigma
    return Sigma, dSigma, J_dSigma, vy


def estimate_radial_and_harmonics(Sig_img, v_img, coords_1d, m_max=4):
    """Extract (Sigma0, Vc, dSigma_fit, J_phi[dSigma_fit]) purely from observed 2D maps."""
    X, Y = np.meshgrid(coords_1d, coords_1d)
    R = np.sqrt(X**2 + Y**2)
    phi = np.arctan2(Y, X)
    r_edges = np.arange(0.0, 14.5, 0.25)
    r_cent = 0.5 * (r_edges[:-1] + r_edges[1:])
    S0 = np.zeros(len(r_cent))
    Vc_est = np.zeros(len(r_cent))
    Ac = np.zeros((m_max, len(r_cent)))
    As = np.zeros((m_max, len(r_cent)))
    for ir in range(len(r_cent)):
        mask = (R >= r_edges[ir]) & (R < r_edges[ir + 1])
        if np.sum(mask) < 16:
            continue
        ph_r, sg_r, v_r = phi[mask], Sig_img[mask], v_img[mask]
        cols = [np.ones_like(ph_r)]
        for mm in range(1, m_max + 1):
            cols.append(np.cos(mm * ph_r))
            cols.append(np.sin(mm * ph_r))
        coef, _, _, _ = linalg.lstsq(np.column_stack(cols), sg_r)
        S0[ir] = coef[0]
        for mm in range(1, m_max + 1):
            Ac[mm - 1, ir] = coef[2 * mm - 1]
            As[mm - 1, ir] = coef[2 * mm]
        c_ph = np.cos(ph_r)
        Vc_est[ir] = np.dot(c_ph, v_r) / max(np.dot(c_ph, c_ph), 1e-12)
    S0_map = np.interp(R, r_cent, S0, left=0.0, right=0.0)
    Vc_map = np.interp(R, r_cent, Vc_est, left=0.0, right=0.0)
    dSig_fit = np.zeros_like(Sig_img)
    J_fit = np.zeros_like(Sig_img)
    for mm in range(1, m_max + 1):
        ac_map = np.interp(R, r_cent, Ac[mm - 1], left=0.0, right=0.0)
        as_map = np.interp(R, r_cent, As[mm - 1], left=0.0, right=0.0)
        dSig_fit += ac_map * np.cos(mm * phi) + as_map * np.sin(mm * phi)
        J_fit += (ac_map * np.sin(mm * phi) - as_map * np.cos(mm * phi)) / mm
    return S0_map, Vc_map, dSig_fit, J_fit


def F1_F2_kinetic(nu, x, n_terms=180):
    """Exact analytic continuation of Lin-Shu-Kalnajs reduction factors F1, F2 to complex nu."""
    if x < 1e-12:
        return 1.0 + 0j, 1.0 + 0j
    n = np.arange(1, n_terms)
    I_all = special.ive(np.arange(0, n_terms + 2), x)
    F1 = (2.0 * (1.0 - nu**2) / x) * np.sum(I_all[1:n_terms] / (1.0 - (nu / n)**2))
    dI0 = I_all[1] - I_all[0]
    dIn = 0.5 * (I_all[0:n_terms - 1] + I_all[2:n_terms + 1]) - I_all[1:n_terms]
    dS_dx = dI0 + 2.0 * nu**2 * np.sum(dIn / (nu**2 - n**2))
    F2 = (1.0 - nu**2) * (-dS_dx)
    return F1, F2


# =============================================================================
# VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.perf_counter()
    print("=" * 78)
    print("PC-88 (PC-000088) INDEPENDENT VERIFICATION SUITE (REVISION 2)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # CHECK 1: Theorem 1 (Exact Non-Stationary Continuity Volterra Identity
    #          including Axisymmetric Radial Drift) & Corollary 1
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Theorem 1 (with Axisymmetric Radial Drift) & Corollary 1")
    y_slits = np.concatenate([-np.linspace(0.5, 9.5, 10)[::-1], np.linspace(0.5, 9.5, 10)])
    Op_w = lambda r: 220.0 * np.tanh(r / 1.5) / r
    gm_w = lambda r: 6.0 * np.exp(-r / 8.0)
    uR_test = lambda r: -5.0 * (r / 3.0) * np.exp(1.0 - r / 3.0)

    # 1a. Grid convergence WITH nonzero axisymmetric radial mass drift u_R(R)
    conv_errs = []
    for Nx in [201, 401, 801, 16001]:
        xg = np.linspace(-40.0, 40.0, Nx)
        W_v, R_v = [], []
        for y0 in y_slits:
            R = np.sqrt(xg**2 + y0**2)
            phi = np.arctan2(y0, xg)
            Sig, _, J_dSig, Fy = exact_mode_fields(
                R, phi, m=2, pitch_deg=20.0, phi0=0.4,
                Op_fn=Op_w, gam_fn=gm_w, uR_axi_fn=uR_test)
            S0 = np.exp(-R / 3.0)
            W_v.append(np.trapezoid(Fy, xg))
            R_v.append(np.trapezoid(
                xg * (Op_w(R) * Sig - gm_w(R) * J_dSig) + S0 * uR_test(R) * (y0 / R), xg))
        W_v, R_v = np.array(W_v), np.array(R_v)
        conv_errs.append(float(np.max(np.abs(W_v - R_v)) / np.max(np.abs(W_v))))
    print(f"  Grid convergence with u_R!=0 (Nx=201..16001): rel_err = {[f'{e:.3e}' for e in conv_errs]}")
    assert conv_errs[0] > conv_errs[1] > conv_errs[2] > conv_errs[3] and conv_errs[3] < 1e-13

    # 1b. Theorem 1 & Bar/Constant-Spiral tests (u_R = 0)
    x_fine = np.linspace(-40.0, 40.0, 16001)
    cases = [
        ("Even m=2 Bar (phi_b=30 deg)", 2, True, 90.0, np.deg2rad(30.0),
         lambda r: np.full_like(r, 35.0), lambda r: np.full_like(r, 4.0)),
        ("Even m=2 Bar (phi_b=45 deg)", 2, True, 90.0, np.deg2rad(45.0),
         lambda r: np.full_like(r, 35.0), lambda r: np.full_like(r, 4.0)),
        ("Even m=2 Bar (phi_b=75 deg)", 2, True, 90.0, np.deg2rad(75.0),
         lambda r: np.full_like(r, 35.0), lambda r: np.full_like(r, 4.0)),
        ("Odd  m=1 Mode (phi_b=30 deg)", 1, True, 90.0, np.deg2rad(30.0),
         lambda r: np.full_like(r, 20.0), lambda r: np.full_like(r, 4.0)),
        ("Growing Groove Spiral (a=20 deg)", 2, False, 20.0, 0.4,
         lambda r: np.full_like(r, 25.0), lambda r: np.full_like(r, 5.0)),
        ("Winding+Growing Spiral (a=20 deg)", 2, False, 20.0, 0.4, Op_w, gm_w),
    ]
    for label, m_o, is_bar, pitch, phi0, Op_fn, gam_fn in cases:
        Wa, Pa, Qa, Ra = [], [], [], []
        for y0 in y_slits:
            R = np.sqrt(x_fine**2 + y0**2)
            phi = np.arctan2(y0, x_fine)
            Sig, _, J_dSig, Fy = exact_mode_fields(
                R, phi, m=m_o, pitch_deg=pitch, phi0=phi0,
                Op_fn=Op_fn, gam_fn=gam_fn, is_bar=is_bar)
            Wa.append(np.trapezoid(Fy, x_fine))
            Pa.append(np.trapezoid(x_fine * Sig, x_fine))
            Qa.append(-np.trapezoid(x_fine * J_dSig, x_fine))
            Ra.append(np.trapezoid(x_fine * (Op_fn(R) * Sig - gam_fn(R) * J_dSig), x_fine))
        Wa, Pa, Qa, Ra = map(np.array, (Wa, Pa, Qa, Ra))
        rel_err = float(np.max(np.abs(Wa - Ra)) / np.max(np.abs(Wa)))
        assert rel_err < 1e-10
        slope_1p = float(np.dot(Pa, Wa) / np.dot(Pa, Pa))
        corr_pq = float(np.corrcoef(Pa, Qa)[0, 1]) if np.std(Qa) > 1e-12 else 0.0
        if is_bar:
            Op0 = float(Op_fn(np.array([5.0]))[0])
            gam0 = float(gam_fn(np.array([5.0]))[0])
            pred = Op0 - (gam0 / m_o) / math.tan(m_o * phi0) if m_o % 2 == 0 else Op0 + (gam0 / m_o) * math.tan(m_o * phi0)
            resid_1p = float(np.linalg.norm(Wa - slope_1p * Pa) / np.linalg.norm(Wa))
            print(f"  {label:<34}: rel_err={rel_err:.2e}, Corr(P,Q)={corr_pq:+.6f}, TW={slope_1p:.6f}, pred={pred:.6f}, resid={resid_1p:.2e}")
            assert abs(slope_1p - pred) < 1e-9 and resid_1p < 1e-10
            if abs(math.cos(m_o * phi0)) > 1e-6:
                assert abs(abs(corr_pq) - 1.0) < 1e-10
        else:
            M = np.column_stack([Pa, Qa])
            th, _, _, _ = linalg.lstsq(M, Wa)
            r1 = float(np.linalg.norm(Wa - slope_1p * Pa) / np.linalg.norm(Wa))
            r2 = float(np.linalg.norm(Wa - M @ th) / np.linalg.norm(Wa))
            print(f"  {label:<34}: rel_err={rel_err:.2e}, Corr(P,Q)={corr_pq:+.6f}, 2p=({th[0]:.6f},{th[1]:.6f}), r1={r1:.3e}, r2={r2:.3e}")
            if "Groove" in label:
                assert abs(th[0] - 25.0) < 1e-8 and abs(th[1] - 5.0) < 1e-8
                assert r2 < 1e-10 and r1 > 0.05

    # 1c. Corollary 1: Meidt+2008 Eq. (1) exactness vs Du+2026 Appendix C.4 error (gamma=0)
    print("  Corollary 1 (gamma=0, winding Op(R)):")
    for y0 in [1.0, 3.0, 5.0]:
        R = np.sqrt(x_fine**2 + y0**2)
        phi = np.arctan2(y0, x_fine)
        Sig, _, _, Fy = exact_mode_fields(
            R, phi, m=2, pitch_deg=20.0, phi0=0.4,
            Op_fn=Op_w, gam_fn=lambda r: np.zeros_like(r))
        W = float(np.trapezoid(Fy, x_fine))
        meidt = float(np.trapezoid(x_fine * Op_w(R) * Sig, x_fine))
        du_app = float(np.trapezoid(np.sign(x_fine) * Op_w(R) * Sig, x_fine))
        m_err = abs(W - meidt) / abs(W)
        print(f"    y0={y0:.1f} kpc: W={W:+.6f}, Meidt+08={meidt:+.6f} (err={m_err:.2e}), Du+26 App={du_app:+.6f} (ratio={du_app/W:+.3f})")
        assert m_err < 1e-12 and abs(du_app / W - 1.0) > 0.10

    # 1d. Debattista, Gerhard & Sevenster (2002, Sec. 2.3, Eq. 13) Milky Way growth identity
    #     and Theorem 1's 2D half-plane -> 1D snapshot-computable slit growth-integral reduction
    print("  DGS (2002) Sec. 2.3 Eq. (13) & 2D-to-1D snapshot-computable growth reduction:")
    R0_mw = 8.0
    rho_d = np.linspace(0.0, 28.0, 1401)
    psi_d = np.linspace(0.0, 2.0 * np.pi, 360, endpoint=False)
    dpsi_d = psi_d[1] - psi_d[0]
    RHO_d, PSI_d = np.meshgrid(rho_d, psi_d, indexing='ij')
    dx_s = R0_mw - RHO_d * np.cos(PSI_d)
    dy_s = RHO_d * np.sin(PSI_d)
    r_s = np.maximum(np.sqrt(dx_s**2 + dy_s**2), 1e-12)
    sin_l, cos_l = dy_s / r_s, dx_s / r_s
    g_rs = (r_s / R0_mw)**2 * np.exp(-r_s / 10.0)
    f_over_rs = ((2.0 * r_s / R0_mw**2) - (r_s**2 / (10.0 * R0_mw**2))) * np.exp(-r_s / 10.0)
    Op_dgs = lambda r: np.full_like(r, 35.0)
    gm_dgs = lambda r: np.full_like(r, 6.0)
    for is_bar_d, tag_d in [(True, "m=2 growing bar (phi_b=30d)"), (False, "m=2 growing spiral (a=20d)")]:
        Sig_d, dSig_d, _, Fy_d, Fx_d = exact_mode_fields(
            RHO_d, PSI_d, m=2, pitch_deg=20.0, phi0=math.radians(30.0),
            Op_fn=Op_dgs, gam_fn=gm_dgs, is_bar=is_bar_d, return_fx=True)
        F_rs = -Fx_d * cos_l + Fy_d * sin_l
        P_dgs = float(np.trapezoid(np.sum(Sig_d * f_over_rs * sin_l * RHO_d, axis=1) * dpsi_d, rho_d))
        K_dgs = float(np.trapezoid(np.sum(F_rs * f_over_rs * RHO_d, axis=1) * dpsi_d, rho_d))
        G_dgs = float(np.trapezoid(np.sum(g_rs * dSig_d * RHO_d, axis=1) * dpsi_d, rho_d))
        dgs_err = abs(35.0 * R0_mw * P_dgs + 6.0 * G_dgs - K_dgs) / abs(K_dgs)
        dgs_grow_frac = abs(6.0 * G_dgs / K_dgs)
        print(f"    DGS(2002) Eq.13 [{tag_d}]: rel_err={dgs_err:.3e}, |alpha*G/K|={dgs_grow_frac:.4f}")
        assert dgs_err < 1e-8 and dgs_grow_frac > 0.04

    t_2d = np.linspace(0.0, 28.0, 2801)
    s_gl2, w_gl2 = np.polynomial.legendre.leggauss(64)
    x_1d = np.linspace(-30.0, 30.0, 6001)
    for y0 in [-2.5, 1.0, 2.5, 5.0]:
        ay = abs(y0)
        R_t = np.sqrt(ay**2 + t_2d**2)
        phi0_t = np.arcsin(ay / R_t)
        hspan = 0.5 * (np.pi - 2.0 * phi0_t)
        phi_ctr = 0.5 * np.pi if y0 > 0 else -0.5 * np.pi
        PHI_2d = phi_ctr + hspan[:, None] * s_gl2[None, :]
        R_2d = np.broadcast_to(R_t[:, None], PHI_2d.shape)
        _, dSig_2d, _, _ = exact_mode_fields(
            R_2d, PHI_2d, m=2, pitch_deg=20.0, phi0=0.4, Op_fn=Op_w, gam_fn=gm_w)
        sgn_hp = 1.0 if y0 > 0 else -1.0
        I_2d = float(sgn_hp * np.trapezoid(gm_w(R_t) * (hspan * (dSig_2d @ w_gl2)) * t_2d, t_2d))
        R_1d = np.sqrt(x_1d**2 + y0**2)
        ph_1d = np.arctan2(y0, x_1d)
        _, _, J_1d, _ = exact_mode_fields(
            R_1d, ph_1d, m=2, pitch_deg=20.0, phi0=0.4, Op_fn=Op_w, gam_fn=gm_w)
        I_1d = float(-np.trapezoid(x_1d * gm_w(R_1d) * J_1d, x_1d))
        red_err = abs(I_2d - I_1d) / abs(I_1d)
        print(f"    2D half-plane vs 1D slit growth integral (y0={y0:+.1f} kpc): I_2d={I_2d:+.8f}, I_1d={I_1d:+.8f}, rel_err={red_err:.3e}")
        assert red_err < 1e-13

    # -------------------------------------------------------------------------
    # CHECK 2: Theorem 2a & 2b (Exact Nonparametric Gauge Nullspace, Abel Inversion
    #          of J_2(R), Regularizer-Dependence Demo, & Parametric Identifiability)
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Theorem 2a-2b: Gauge Nullspace, Abel Inversion & Parametric Identifiability")
    def Sigma0_fn(r):
        return np.exp(-r / 3.0)
    def A_env(r):
        u = r / 3.5
        return 0.35 * Sigma0_fn(r) * (u**2) * np.exp(1.0 - u**2)

    # 2a. Exact gauge invariance for even m=2 and odd m=3
    for m_o in (2, 3):
        cot_a = 1.0 / math.tan(math.radians(20.0))
        psi_fn = lambda r, mm=m_o, ca=cot_a: mm * ca * np.log(np.maximum(r, 1e-10) / 4.0) - mm * 0.4
        f_g = lambda r: 15.0 + 5.0 * np.exp(-((r - 4.0)**2) / 4.0)
        if m_o % 2 == 0:
            Op_g = lambda r, pf=psi_fn, fg=f_g: Op_w(r) + fg(r) * np.cos(pf(r))
            gm_g = lambda r, mm=m_o, pf=psi_fn, fg=f_g: gm_w(r) - mm * fg(r) * np.sin(pf(r))
        else:
            Op_g = lambda r, pf=psi_fn, fg=f_g: Op_w(r) + fg(r) * np.sin(pf(r))
            gm_g = lambda r, mm=m_o, pf=psi_fn, fg=f_g: gm_w(r) + mm * fg(r) * np.cos(pf(r))
        W0, Wg = [], []
        for y0 in y_slits:
            R = np.sqrt(x_fine**2 + y0**2)
            phi = np.arctan2(y0, x_fine)
            _, _, _, Fy0 = exact_mode_fields(R, phi, m=m_o, pitch_deg=20.0, phi0=0.4, Op_fn=Op_w, gam_fn=gm_w)
            _, _, _, Fyg = exact_mode_fields(R, phi, m=m_o, pitch_deg=20.0, phi0=0.4, Op_fn=Op_g, gam_fn=gm_g)
            W0.append(np.trapezoid(Fy0, x_fine))
            Wg.append(np.trapezoid(Fyg, x_fine))
        W0, Wg = np.array(W0), np.array(Wg)
        g_err = float(np.max(np.abs(Wg - W0)) / np.max(np.abs(W0)))
        odd_err = float(np.max(np.abs(W0 + W0[::-1])) / np.max(np.abs(W0)))
        even_err = float(np.max(np.abs(W0 - W0[::-1])) / np.max(np.abs(W0)))
        print(f"  Gauge nullspace (m={m_o}): max|W_shift-W|/max|W| = {g_err:.3e} | odd_y_err={odd_err:.2e}, even_y_err={even_err:.2e}")
        assert g_err < 1e-13
        if m_o % 2 == 0:
            assert odd_err < 1e-13
        else:
            assert even_err < 1e-13

    # 2b. Exact J_2(R) representation and closed-form Abel inversion
    cot20 = 1.0 / math.tan(math.radians(20.0))
    psi2 = lambda r: 2.0 * cot20 * np.log(np.maximum(r, 1e-10) / 4.0) - 0.8
    J2_true = lambda r: Op_w(r) * np.sin(psi2(r)) + 0.5 * gm_w(r) * np.cos(psi2(r))

    W_2d, W_J2 = [], []
    t_fine = np.linspace(0.0, 40.0, 8001)
    for y0 in y_slits:
        R = np.sqrt(x_fine**2 + y0**2)
        phi = np.arctan2(y0, x_fine)
        _, _, _, Fy0 = exact_mode_fields(R, phi, m=2, pitch_deg=20.0, phi0=0.4, Op_fn=Op_w, gam_fn=gm_w)
        W_2d.append(np.trapezoid(Fy0, x_fine))
        R_t = np.sqrt(y0**2 + t_fine**2)
        W_J2.append(-4.0 * y0 * np.trapezoid(A_env(R_t) * J2_true(R_t) * (t_fine**2 / R_t**2), t_fine))
    W_2d, W_J2 = np.array(W_2d), np.array(W_J2)
    j2_id_err = float(np.max(np.abs(W_2d - W_J2)) / np.max(np.abs(W_2d)))
    print(f"  Exact J2(R) Volterra identity rel_err = {j2_id_err:.3e}")
    assert j2_id_err < 1e-13

    # Direct closed-form Abel inversion (no regularizer)
    y_ab = np.linspace(0.2, 18.0, 891)
    t_ab = np.linspace(0.0, 30.0, 3001)
    Wy = np.array([-4.0 * np.trapezoid(A_env(np.sqrt(y0**2 + t_ab**2)) *
                   J2_true(np.sqrt(y0**2 + t_ab**2)) * (t_ab**2 / (y0**2 + t_ab**2)), t_ab)
                   for y0 in y_ab])
    spl_Wy = interpolate.CubicSpline(y_ab, Wy)
    h_ab = spl_Wy(y_ab, 1) / (4.0 * y_ab)
    spl_h = interpolate.CubicSpline(y_ab, h_ab, extrapolate=False)
    R_eval = np.linspace(1.5, 7.5, 61)
    s_ab = np.linspace(0.0, 16.0, 3201)
    I_R = np.array([np.trapezoid(
        np.where(np.sqrt(rv**2 + s_ab**2) <= y_ab[-1],
                 spl_h(np.minimum(np.sqrt(rv**2 + s_ab**2), y_ab[-1])), 0.0), s_ab)
        for rv in R_eval])
    spl_I = interpolate.CubicSpline(R_eval, I_R)
    J2_rec = -(2.0 * R_eval / np.pi) * spl_I(R_eval, 1) / A_env(R_eval)
    J2_ex = J2_true(R_eval)
    abel_rms = float(np.sqrt(np.mean((J2_rec - J2_ex)**2)) / np.sqrt(np.mean(J2_ex**2)))
    print(f"  Closed-form Abel inversion of J2(R) on [1.5, 7.5] kpc: RMS rel_err = {abel_rms:.3e}")
    assert abel_rms < 5e-3

    # 2c. Exact half-rank deficiency of 2-field quadrature operator & regularizer blindness demo
    r_nodes = np.linspace(0.5, 13.0, 26)
    dr = r_nodes[1] - r_nodes[0]
    y_pos = np.linspace(0.4, 12.5, 40)
    K0 = np.zeros((len(y_pos), len(r_nodes)))
    for iy, y0 in enumerate(y_pos):
        m_r = r_nodes > y0
        K0[iy, m_r] = -4.0 * y0 * A_env(r_nodes[m_r]) * np.sqrt(r_nodes[m_r]**2 - y0**2) / r_nodes[m_r] * dr
    K2_q = np.hstack([K0 * np.sin(psi2(r_nodes))[None, :], 0.5 * K0 * np.cos(psi2(r_nodes))[None, :]])
    sv_q = linalg.svdvals(K2_q)
    rank_drop = float(sv_q[len(r_nodes)] / sv_q[0])
    print(f"  Unregularized 2-field quadrature K2 (40x52): sv[Nr]/sv[0] = {rank_drop:.3e} (exact rank <= Nr={len(r_nodes)})")
    assert rank_drop < 1e-14

    # Regularized 2-field Volterra blindness to gauge mode (f = 15 km/s/kpc)
    r_edges = np.linspace(0.5, 13.5, 27)
    r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])
    Nr = len(r_mid)
    y_v = np.concatenate([-np.linspace(0.6, 11.5, 30)[::-1], np.linspace(0.6, 11.5, 30)])
    x_v = np.linspace(-25.0, 25.0, 5001)
    D2 = np.zeros((Nr - 2, Nr))
    for i in range(Nr - 2):
        D2[i, i:i + 3] = [1.0, -2.0, 1.0]
    core = (r_mid >= 2.0) & (r_mid <= 7.0)

    Op_base = lambda r: 40.0 - 2.5 * r
    gm_base = lambda r: np.full_like(r, 5.0)
    f_amp = 15.0
    Op_shift = lambda r: Op_base(r) + f_amp * np.cos(psi2(r))
    gm_shift = lambda r: gm_base(r) - 2.0 * f_amp * np.sin(psi2(r))

    Kp, Kq = np.zeros((len(y_v), Nr)), np.zeros((len(y_v), Nr))
    W_base, W_shift = np.zeros(len(y_v)), np.zeros(len(y_v))
    for iy, y0 in enumerate(y_v):
        Y = np.full_like(x_v, y0)
        R = np.sqrt(x_v**2 + Y**2)
        Sig_b, _, J_b, vy_b = exact_phys_mode_2d_cart(x_v, Y, m=2, pitch_deg=20.0, phi0=0.4, Op_fn=Op_base, gam_fn=gm_base)
        Sig_s, _, _, vy_s = exact_phys_mode_2d_cart(x_v, Y, m=2, pitch_deg=20.0, phi0=0.4, Op_fn=Op_shift, gam_fn=gm_shift)
        W_base[iy] = np.trapezoid(Sig_b * vy_b, x_v)
        W_shift[iy] = np.trapezoid(Sig_s * vy_s, x_v)
        for ir in range(Nr):
            mask = (R >= r_edges[ir]) & (R < r_edges[ir + 1])
            if np.any(mask):
                Kp[iy, ir] = np.trapezoid(np.where(mask, x_v * Sig_b, 0.0), x_v)
                Kq[iy, ir] = np.trapezoid(np.where(mask, -x_v * J_b, 0.0), x_v)
    w_sh_diff = float(np.max(np.abs(W_shift - W_base)) / np.max(np.abs(W_base)))
    K2 = np.hstack([Kp, Kq])
    R2 = linalg.block_diag(D2.T @ D2, D2.T @ D2)
    lam2 = 1e-5 * np.trace(K2.T @ K2) / (2 * Nr)
    sol_b = linalg.solve(K2.T @ K2 + lam2 * R2, K2.T @ W_base)
    sol_s = linalg.solve(K2.T @ K2 + lam2 * R2, K2.T @ W_shift)
    rms_op_b = float(np.sqrt(np.mean((sol_b[:Nr][core] - Op_base(r_mid[core]))**2)))
    rms_gm_b = float(np.sqrt(np.mean((sol_b[Nr:][core] - gm_base(r_mid[core]))**2)))
    rms_op_s = float(np.sqrt(np.mean((sol_s[:Nr][core] - Op_shift(r_mid[core]))**2)))
    rms_gm_s = float(np.sqrt(np.mean((sol_s[Nr:][core] - gm_shift(r_mid[core]))**2)))
    print(f"  Regularized 2f demo (f=15 gauge mode): W_diff={w_sh_diff:.2e}, sol_diff={np.max(np.abs(sol_s-sol_b)):.2e}")
    print(f"    Smooth truth: RMS(Op)={rms_op_b:.3f}, RMS(gam)={rms_gm_b:.3f} | Gauge-shifted truth: RMS(Op)={rms_op_s:.3f}, RMS(gam)={rms_gm_s:.3f}")
    assert w_sh_diff < 1e-13 and rms_op_s > 8.0 and rms_gm_s > 18.0

    # 2d. Pitch-angle conditioning for constant (Op, gam) and unregularized low-order parametric OLS
    y_scan = np.linspace(0.5, 9.0, 35)
    x_scan = np.linspace(-30.0, 30.0, 3001)
    cond_m2 = {}
    for m_o in [2, 3, 4]:
        parts = []
        for a_deg in [10, 15, 20, 30, 45, 60, 75, 85, 89.5]:
            Ps, Qs = [], []
            for y0 in y_scan:
                R = np.sqrt(x_scan**2 + y0**2)
                phi = np.arctan2(y0, x_scan)
                A = A_env(R)
                psi = m_o * (1.0 / math.tan(math.radians(a_deg))) * np.log(R / 4.0) - m_o * 0.4
                theta = m_o * phi + psi
                Ps.append(np.trapezoid(x_scan * A * np.cos(theta), x_scan))
                Qs.append(-np.trapezoid(x_scan * (A / m_o) * np.sin(theta), x_scan))
            Ps, Qs = np.array(Ps), np.array(Qs)
            Mn = np.column_stack([Ps / np.linalg.norm(Ps), Qs / np.linalg.norm(Qs)])
            sv = linalg.svdvals(Mn)
            cond = float(sv[0] / max(sv[1], 1e-15))
            if m_o == 2:
                cond_m2[a_deg] = cond
            parts.append(f"{a_deg}d:{cond:.2f}")
        print(f"  m={m_o} constant-(Op,gam) cond_F(alpha): " + ", ".join(parts))
    assert cond_m2[20] < 2.0 and cond_m2[75] > 5.0 and cond_m2[89.5] > 100.0

    # Unregularized parametric OLS recovery (p = 2, 3, 4; zero regularizer)
    y_p = np.concatenate([-np.linspace(0.5, 9.5, 15)[::-1], np.linspace(0.5, 9.5, 15)])
    R_ref = 4.0
    param_models = [
        ("Const (Op=25, gam=5) [p=2]", lambda r: np.full_like(r, 25.0), lambda r: np.full_like(r, 5.0), 0, 0, [25.0, 5.0]),
        ("Linear Op (30-2.5(R-4)), Const gam=5 [p=3]", lambda r: 30.0 - 2.5 * (r - 4.0), lambda r: np.full_like(r, 5.0), 1, 0, [30.0, -2.5, 5.0]),
        ("Linear Op & Linear gam (5-0.8(R-4)) [p=4]", lambda r: 30.0 - 2.5 * (r - 4.0), lambda r: 5.0 - 0.8 * (r - 4.0), 1, 1, [30.0, -2.5, 5.0, -0.8]),
    ]
    for mname, opf, gmf, d_op, d_gm, truth in param_models:
        rows, W_p = [], []
        for y0 in y_p:
            R = np.sqrt(x_fine**2 + y0**2)
            phi = np.arctan2(y0, x_fine)
            Sig, _, J_dSig, Fy = exact_mode_fields(R, phi, m=2, pitch_deg=20.0, phi0=0.4, Op_fn=opf, gam_fn=gmf)
            W_p.append(np.trapezoid(Fy, x_fine))
            row = [np.trapezoid(x_fine * ((R - R_ref)**k) * Sig, x_fine) for k in range(d_op + 1)]
            row += [-np.trapezoid(x_fine * ((R - R_ref)**k) * J_dSig, x_fine) for k in range(d_gm + 1)]
            rows.append(row)
        M = np.array(rows)
        W_p = np.array(W_p)
        sv = linalg.svdvals(M / np.linalg.norm(M, axis=0, keepdims=True))
        cond = float(sv[0] / sv[-1])
        th, _, _, _ = linalg.lstsq(M, W_p)
        resid = float(np.linalg.norm(W_p - M @ th) / np.linalg.norm(W_p))
        max_err = float(np.max(np.abs(th - np.array(truth))))
        print(f"  Unreg Parametric OLS [{mname}]: cond={cond:.2f}, max_param_err={max_err:.2e}, resid={resid:.2e}")
        assert max_err < 1e-8 and resid < 1e-13

    # -------------------------------------------------------------------------
    # CHECK 3: Corollary 2 (Axisymmetric Radial Mass Drift Parity, Bias, Bounds)
    #          & 3-Parameter PA/Axisymmetric-Debiased Monte Carlo Budget
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Corollary 2: Axisymmetric Radial Mass Drift u_R(R) & 3-Param PA/Drift Budget")
    Op_c = lambda r: np.full_like(r, 25.0)
    gm_c = lambda r: np.full_like(r, 5.0)
    P_arr, Q_arr, W0_arr, Spa_arr, Sdr_arr = [], [], [], [], []
    for y0 in y_slits:
        R = np.sqrt(x_fine**2 + y0**2)
        phi = np.arctan2(y0, x_fine)
        Sig, _, J_dSig, Fy = exact_mode_fields(R, phi, m=2, pitch_deg=20.0, phi0=0.4, Op_fn=Op_c, gam_fn=gm_c)
        S0 = Sigma0_fn(R)
        Vc = 220.0 * np.tanh(R / 1.5)
        W0_arr.append(np.trapezoid(Fy, x_fine))
        P_arr.append(np.trapezoid(x_fine * Sig, x_fine))
        Q_arr.append(-np.trapezoid(x_fine * J_dSig, x_fine))
        Spa_arr.append(-y0 * np.trapezoid(S0 * (Vc / R), x_fine))
        Sdr_arr.append(y0 * np.trapezoid(S0 / R, x_fine))
    P_arr, Q_arr, W0_arr, Spa_arr, Sdr_arr = map(np.array, (P_arr, Q_arr, W0_arr, Spa_arr, Sdr_arr))
    corr_pa_dr = float(np.corrcoef(Spa_arr, Sdr_arr)[0, 1])

    # 3a. Exact Abel bias identity & exact radial-advection shift identity for dW_drift1
    uR_profiles = [
        ("Constant u_R=-5 km/s", lambda r: np.full_like(r, -5.0),
         lambda r: 5.0 * np.exp(-r / 3.0) * (1.0 / r**2 + 1.0 / (3.0 * r))),
        ("Tanh u_R=-5 tanh(R/1.5)", lambda r: -5.0 * np.tanh(r / 1.5),
         lambda r: 5.0 * np.exp(-r / 3.0) * (np.tanh(r / 1.5) * (1.0 / r**2 + 1.0 / (3.0 * r))
                                             - (1.0 / (1.5 * r)) / (np.cosh(r / 1.5)**2))),
        ("Peaked u_R=-5(R/3)e^{1-R/3}", lambda r: -5.0 * (r / 3.0) * np.exp(1.0 - r / 3.0),
         lambda r: (10.0 / 9.0) * np.exp(1.0 - 2.0 * r / 3.0)),
    ]
    t_long = np.linspace(0.0, 90.0, 12001)
    for uname, uR_fn, df_exact in uR_profiles:
        Wd0, Wd1, Wd0_long, W_ab = [], [], [], []
        for y0 in y_slits:
            R = np.sqrt(x_fine**2 + y0**2)
            phi = np.arctan2(y0, x_fine)
            _, dSig, _, _ = exact_mode_fields(R, phi, m=2, pitch_deg=20.0, phi0=0.4, Op_fn=Op_c, gam_fn=gm_c)
            uR = uR_fn(R)
            Wd0.append(np.trapezoid(Sigma0_fn(R) * uR * (y0 / R), x_fine))
            Wd1.append(np.trapezoid(dSig * uR * (y0 / R), x_fine))
            Rt = np.sqrt(y0**2 + t_long**2)
            Wd0_long.append(2.0 * y0 * np.trapezoid(Sigma0_fn(Rt) * uR_fn(Rt) / Rt, t_long))
            W_ab.append(-2.0 * y0 * np.trapezoid(df_exact(Rt) * (t_long**2 / Rt), t_long))
        Wd0, Wd1, Wd0_long, W_ab = map(np.array, (Wd0, Wd1, Wd0_long, W_ab))
        odd0 = float(np.max(np.abs(Wd0 + Wd0[::-1])) / np.max(np.abs(Wd0)))
        odd1 = float(np.max(np.abs(Wd1 + Wd1[::-1])) / np.max(np.abs(Wd1)))
        ab_err = float(np.max(np.abs(Wd0_long - W_ab)) / np.max(np.abs(Wd0_long)))
        assert odd0 < 1e-14 and odd1 < 1e-14 and ab_err < 1e-11
        ab_str = f", Abel_dJ2_err={ab_err:.2e}"
        th2 = linalg.lstsq(np.column_stack([P_arr, Q_arr]), W0_arr + Wd0)[0]
        th3p = linalg.lstsq(np.column_stack([P_arr, Q_arr, Spa_arr]), W0_arr + Wd0)[0]
        th3d = linalg.lstsq(np.column_stack([P_arr, Q_arr, Sdr_arr]), W0_arr + Wd0)[0]
        th2f = linalg.lstsq(np.column_stack([P_arr, Q_arr]), W0_arr + Wd0 + Wd1)[0]
        th3pf = linalg.lstsq(np.column_stack([P_arr, Q_arr, Spa_arr]), W0_arr + Wd0 + Wd1)[0]
        print(f"  Drift [{uname}]: odd_y=({odd0:.1e},{odd1:.1e}){ab_str}")
        print(f"    W_drift0 only:     2p dOp={th2[0]-25:+.3f}, dgam={th2[1]-5:+.3f} | 3p(Spa) dOp={th3p[0]-25:+.3f}, dgam={th3p[1]-5:+.3f} (bPA={math.degrees(th3p[2]):+.3f}d) | 3p(Sdr) dOp={th3d[0]-25:+.3f}, dgam={th3d[1]-5:+.3f}")
        print(f"    W_drift0+dW_dr1:   2p dOp={th2f[0]-25:+.3f}, dgam={th2f[1]-5:+.3f} | 3p(Spa) dOp={th3pf[0]-25:+.3f}, dgam={th3pf[1]-5:+.3f}")
        assert abs(th2[1] - 5.0) > 30.0  # Unmodeled u_R severely biases gamma (and Op)
        if "Tanh" in uname:
            assert abs(th3p[0] - 25.0) < 1e-10 and abs(th3p[1] - 5.0) < 1e-10
        if "Constant" in uname:
            assert abs(th3d[0] - 25.0) < 1e-10 and abs(th3d[1] - 5.0) < 1e-10

    # Verify exact radial-advection shift identity for dW_drift1(y)
    uR_pk = lambda r: -5.0 * (r / 3.0) * np.exp(1.0 - r / 3.0)
    duR_pk = lambda r: (-5.0 / 3.0) * (1.0 - r / 3.0) * np.exp(1.0 - r / 3.0)
    W_d1, W_adv = [], []
    for y0 in y_slits:
        R = np.sqrt(x_fine**2 + y0**2)
        phi = np.arctan2(y0, x_fine)
        _, dSig, J_dSig, _ = exact_mode_fields(R, phi, m=2, pitch_deg=20.0, phi0=0.4, Op_fn=Op_c, gam_fn=gm_c)
        uR, duR = uR_pk(R), duR_pk(R)
        u = R / 3.5
        fe = (u**2) * np.exp(1.0 - u**2)
        dfe = (2.0 * u / 3.5) * (1.0 - u**2) * np.exp(1.0 - u**2)
        A = 0.35 * np.exp(-R / 3.0) * fe
        dA = 0.35 * np.exp(-R / 3.0) * (dfe - fe / 3.0)
        dOp_adv = uR * (cot20 / R)
        dgam_adv = -(uR / R + duR + uR * dA / np.maximum(A, 1e-30))
        W_d1.append(np.trapezoid(dSig * uR * (y0 / R), x_fine))
        W_adv.append(np.trapezoid(x_fine * (dOp_adv * dSig - dgam_adv * J_dSig), x_fine))
    adv_err = float(np.max(np.abs(np.array(W_d1) - np.array(W_adv))) / np.max(np.abs(W_d1)))
    print(f"  Exact advection-shift identity for dW_drift1: rel_err = {adv_err:.3e}")
    assert adv_err < 1e-14

    # 3b. Conditioning & piecewise singularity-eliminated adaptive quadrature L^inf sensitivity bounds
    y_pos_s = np.linspace(0.5, 9.5, 10)
    bps_s = list(y_pos_s) + [40.0]
    conds = {}
    for tag, M in [("2p [P,Q]", np.column_stack([P_arr, Q_arr])),
                   ("3p [P,Q,Spa]", np.column_stack([P_arr, Q_arr, Spa_arr])),
                   ("4p [P,Q,Spa,Sdr]", np.column_stack([P_arr, Q_arr, Spa_arr, Sdr_arr]))]:
        sv = linalg.svdvals(M / np.linalg.norm(M, axis=0, keepdims=True))
        conds[tag] = float(sv[0] / sv[-1])
        if "4p" not in tag:
            Mp = linalg.pinv(M)
            # Combine symmetric +/-y_i slit weights (y_slits[10:] = +y_pos_s, y_slits[9::-1] = -y_pos_s)
            w_op = Mp[0, 10:] - Mp[0, 9::-1]
            w_gm = Mp[1, 10:] - Mp[1, 9::-1]
            def g_kern(R, w):
                m = R > y_pos_s
                return float(np.sum(w[m] * 2.0 * y_pos_s[m] * Sigma0_fn(R) / np.sqrt(R**2 - y_pos_s[m]**2)))
            B_op = B_gm = C_op = C_gm = 0.0
            for a, b in zip(bps_s[:-1], bps_s[1:]):
                umax = math.sqrt(b**2 - a**2)
                B_op += integrate.quad(lambda u: abs(g_kern(math.sqrt(a**2 + u**2), w_op)) * u / math.sqrt(a**2 + u**2), 0.0, umax, limit=200, epsrel=1e-9)[0]
                B_gm += integrate.quad(lambda u: abs(g_kern(math.sqrt(a**2 + u**2), w_gm)) * u / math.sqrt(a**2 + u**2), 0.0, umax, limit=200, epsrel=1e-9)[0]
                C_op += integrate.quad(lambda u: g_kern(math.sqrt(a**2 + u**2), w_op) * u / math.sqrt(a**2 + u**2), 0.0, umax, limit=200, epsrel=1e-9)[0]
                C_gm += integrate.quad(lambda u: g_kern(math.sqrt(a**2 + u**2), w_gm) * u / math.sqrt(a**2 + u**2), 0.0, umax, limit=200, epsrel=1e-9)[0]
            if tag == "2p [P,Q]":
                C2_op, C2_gm = C_op, C_gm
            print(f"  Sensitivity [{tag:12s}] (cond={conds[tag]:.2f}): L^inf bound/km/s |dOp|<={B_op:.3f}, |dgam|<={B_gm:.3f} | const-uR: dOp={C_op:+.3f}, dgam={C_gm:+.3f}")
    # Assert tight consistency of sensitivity kernel against direct const u_R=-5 test
    th2_c5 = linalg.lstsq(np.column_stack([P_arr, Q_arr]), W0_arr + np.array(
        [np.trapezoid(Sigma0_fn(np.sqrt(x_fine**2 + y0**2)) * (-5.0) * (y0 / np.sqrt(x_fine**2 + y0**2)), x_fine) for y0 in y_slits]))[0]
    assert abs((-5.0 * C2_op) - (th2_c5[0] - 25.0)) < 1e-4
    assert abs((-5.0 * C2_gm) - (th2_c5[1] - 5.0)) < 1e-4
    print(f"  Collinearity corr(S_PA, S_drift) = {corr_pa_dr:+.6f}, 4p cond = {conds['4p [P,Q,Spa,Sdr]']:.2f}")
    assert abs(corr_pa_dr) > 0.98 and conds["3p [P,Q,Spa]"] < 3.0 and conds["4p [P,Q,Spa,Sdr]"] > 10.0
    # Verify sky-plane PA error first-order template amplitude beta_PA = dPA_sky / cos(i)
    _ci = math.cos(math.radians(40.0))
    _dpa_s = math.radians(0.1)
    _y_sky = 3.0
    _xp_s = x_fine * math.cos(_dpa_s) - (_y_sky * _ci) * math.sin(_dpa_s)
    _yp_s = (x_fine * math.sin(_dpa_s) + (_y_sky * _ci) * math.cos(_dpa_s)) / _ci
    _Rp_s = np.sqrt(_xp_s**2 + _yp_s**2)
    _R0_s = np.sqrt(x_fine**2 + _y_sky**2)
    _W_sky = float(np.trapezoid(Sigma0_fn(_Rp_s) * (220.0 * np.tanh(_Rp_s / 1.5) / _Rp_s) * _xp_s, x_fine))
    _S_pa_sky = float(-_y_sky * np.trapezoid(Sigma0_fn(_R0_s) * (220.0 * np.tanh(_R0_s / 1.5) / _R0_s), x_fine))
    assert abs((_W_sky / _S_pa_sky) / (_dpa_s / _ci) - 1.0) < 1e-4

    # 3c. Monte Carlo observational error budget (3-parameter PA/axisymmetric-debiased estimator, u_R = 0)
    coords = np.linspace(-16.0, 16.0, 201)
    XX, YY = np.meshgrid(coords, coords)
    RR = np.maximum(np.sqrt(XX**2 + YY**2), 1e-10)
    slit_idx = np.where((np.abs(coords) >= 0.8) & (np.abs(coords) <= 7.0))[0][::2]
    y_vals = coords[slit_idx]
    Op_true, gam_true = 25.0, 5.0
    sin_i = math.sin(math.radians(40.0))
    rng_mc = np.random.default_rng(42)

    Sig_chk, _, _, _ = exact_phys_mode_2d_cart(
        XX, YY, Op_fn=lambda r: np.full_like(r, Op_true), gam_fn=lambda r: np.full_like(r, gam_true))
    assert float(np.min(Sig_chk)) > 0.0

    mc_configs = [
        ("Pure PA error (dPA=1.0d, noiseless)", 1.0, 0.0, 0.0, 100),
        ("High-S/N IFU (2% flux, 2 km/s, dPA=1.0d)", 1.0, 0.02, 2.0, 100),
        ("Borodina+23 (5% flux, 10 km/s, dPA=0.5d)", 0.5, 0.05, 10.0, 100),
        ("Borodina+23 (5% flux, 10 km/s, dPA=1.0d)", 1.0, 0.05, 10.0, 100),
    ]
    for lbl, dPA_s, fl_r, vl_s, n_mc in mc_configs:
        o1, o2, g2, o3, g3, pa3 = [], [], [], [], [], []
        for _ in range(n_mc):
            dPA = math.radians(rng_mc.normal(0.0, dPA_s))
            Xp = XX * math.cos(dPA) - YY * math.sin(dPA)
            Yp = XX * math.sin(dPA) + YY * math.cos(dPA)
            Sig_t, _, _, vy_t = exact_phys_mode_2d_cart(
                Xp, Yp, m=2, pitch_deg=20.0, phi0=0.4,
                Op_fn=lambda r: np.full_like(r, Op_true),
                gam_fn=lambda r: np.full_like(r, gam_true))
            v_obs = vy_t + (rng_mc.normal(0.0, vl_s / sin_i, Sig_t.shape) if vl_s > 0 else 0.0)
            Sig_obs = np.maximum(Sig_t * (1.0 + rng_mc.normal(0.0, fl_r, Sig_t.shape)), 0.0) if fl_r > 0 else Sig_t
            S0_m, Vc_m, dSig_f, J_f = estimate_radial_and_harmonics(Sig_obs, v_obs, coords, m_max=4)
            W_s = np.trapezoid(Sig_obs[slit_idx, :] * v_obs[slit_idx, :], coords, axis=1)
            P_s = np.trapezoid(coords[None, :] * dSig_f[slit_idx, :], coords, axis=1)
            Q_s = -np.trapezoid(coords[None, :] * J_f[slit_idx, :], coords, axis=1)
            S_pa = -y_vals * np.trapezoid((S0_m * Vc_m / RR)[slit_idx, :], coords, axis=1)
            o1.append(np.dot(P_s, W_s) / np.dot(P_s, P_s))
            th2, _, _, _ = linalg.lstsq(np.column_stack([P_s, Q_s]), W_s)
            th3, _, _, _ = linalg.lstsq(np.column_stack([P_s, Q_s, S_pa]), W_s)
            o2.append(th2[0]); g2.append(th2[1])
            o3.append(th3[0]); g3.append(th3[1]); pa3.append(math.degrees(th3[2] - dPA))
        o1, o2, g2, o3, g3, pa3 = map(np.array, (o1, o2, g2, o3, g3, pa3))
        print(f"  {lbl}:")
        print(f"    1p TW: Op={np.mean(o1):.2f}+/-{np.std(o1):.2f} | "
              f"2p: Op={np.mean(o2):.2f}+/-{np.std(o2):.2f}, gam={np.mean(g2):.2f}+/-{np.std(g2):.2f} | "
              f"3p PA-deb: Op={np.mean(o3):.2f}+/-{np.std(o3):.2f}, gam={np.mean(g3):.2f}+/-{np.std(g3):.2f}, sig(dPA)={np.std(pa3):.3f}d")
        assert np.std(o3) < np.std(o1) * 0.65 and np.std(g3) < np.std(g2) * 0.65

    # -------------------------------------------------------------------------
    # CHECK 4: Theorem 3 (Two-Mode Interference) + FIRE-2 (68 Episodes) + PHANGS
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Theorem 3: Two-Mode Beating, FIRE-2 (68 Episodes) & PHANGS-ALMA (24 Galaxies)")
    th_grid = np.linspace(0.0, 2.0 * np.pi, 100000, endpoint=False)
    for r_t in [0.3, 0.6, 0.8]:
        Op1, Op2, m_o = 35.0, 20.0, 2
        Op_eff = (Op1 + r_t**2 * Op2 + r_t * (Op1 + Op2) * np.cos(th_grid)) / (1 + r_t**2 + 2 * r_t * np.cos(th_grid))
        g_eff = m_o * r_t * (Op2 - Op1) * np.sin(th_grid) / (1 + r_t**2 + 2 * r_t * np.cos(th_grid))
        f_out_num = float(np.mean(Op_eff > Op1))
        f_out_ana = math.acos(r_t) / math.pi
        O_th = 42.0
        f_th_num = float(np.mean(Op_eff > O_th))
        arg_th = (O_th * (1 + r_t**2) - (Op1 + r_t**2 * Op2)) / (r_t * (2 * O_th - Op1 - Op2))
        f_th_ana = math.acos(max(-1.0, min(1.0, arg_th))) / math.pi
        g_rms_num = float(np.sqrt(np.mean(g_eff**2)))
        g_rms_ana = m_o * r_t * abs(Op2 - Op1) / math.sqrt(2.0 * (1.0 - r_t**2))
        g_max_num = float(np.max(np.abs(g_eff)))
        g_max_ana = m_o * r_t * abs(Op2 - Op1) / (1.0 - r_t**2)
        assert abs(f_out_num - f_out_ana) < 1e-4 and abs(f_th_num - f_th_ana) < 1e-4
        assert abs(g_rms_num - g_rms_ana) < 1e-5 and abs(g_max_num - g_max_ana) < 1e-4
    print("  Exact two-mode identities (f_out, f_super, gamma_rms, gamma_max): ALL VERIFIED (<1e-4)")

    assert len(FIRE2_EPISODES) == 68
    dts = np.array([e[10] for e in FIRE2_EPISODES])
    a2s = np.array([e[7] for e in FIRE2_EPISODES])
    dRs = np.array([e[11] for e in FIRE2_EPISODES])
    print(f"  FIRE-2 Table 2 audit: N={len(FIRE2_EPISODES)}, mean_dt={np.mean(dts):.2f} Gyr (paper 1.90), "
          f"med_dt={np.median(dts):.2f} Gyr, a2=[{np.min(a2s):.3f},{np.max(a2s):.3f}], dR=[{np.min(dRs):.1f},{np.max(dRs):.1f}] kpc")
    assert abs(np.mean(dts) - 1.90) < 0.01 and abs(np.min(a2s) - 0.018) < 1e-6 and abs(np.max(a2s) - 0.192) < 1e-6

    sims = sorted(set(e[0] for e in FIRE2_EPISODES))
    assert len(sims) == 10
    pair_dOp, pair_Tbeat, pair_r, pair_fout, f_sup_list, f_sup_beat_list, f_ret_list, gam_rms_list = [], [], [], [], [], [], [], []
    n_sup_already = 0
    dpsi_q = np.linspace(0.0, 2.0 * np.pi, 4000, endpoint=False)
    for s in sims:
        eps = [e for e in FIRE2_EPISODES if e[0] == s]
        Vc_est = float(np.median([0.5 * (e[5] + e[6]) * e[9] for e in eps if e[9] is not None]))
        for i in range(len(eps)):
            for j in range(i + 1, len(eps)):
                e1, e2 = eps[i], eps[j]
                t_ov = min(e1[2], e2[2]) - max(e1[1], e2[1])
                r_lo, r_hi = max(e1[3], e2[3]), min(e1[4], e2[4])
                r_ov = r_hi - r_lo
                if t_ov > 0.25 and r_ov > 1.0:
                    Op1 = 0.5 * (e1[5] + e1[6])
                    Op2 = 0.5 * (e2[5] + e2[6])
                    dOp = abs(Op1 - Op2)
                    if dOp > 1.0:
                        r_amp = min(e1[7], e2[7]) / max(e1[7], e2[7])
                        pair_dOp.append(dOp)
                        pair_Tbeat.append(math.pi / (dOp * KMS_KPC_TO_GYR))
                        pair_r.append(r_amp)
                        pair_fout.append(math.acos(r_amp) / math.pi)
                        if r_amp < 0.99:
                            gam_rms_list.append(2.0 * r_amp * dOp / math.sqrt(2.0 * (1.0 - r_amp**2)))
                    R_mid = 0.5 * (r_lo + r_hi)
                    Oc_mid = Vc_est / R_mid
                    r_dir = e2[7] / e1[7]
                    Op_eff = (Op1 + r_dir**2 * Op2 + r_dir * (Op1 + Op2) * np.cos(dpsi_q)) / (1 + r_dir**2 + 2 * r_dir * np.cos(dpsi_q))
                    fs = float(np.mean(Op_eff > Oc_mid))
                    f_sup_list.append(fs)
                    if max(Op1, Op2) > Oc_mid:
                        if fs > 0:
                            n_sup_already += 1
                        f_sup_beat_list.append(0.0)
                    else:
                        f_sup_beat_list.append(fs)
                    f_ret_list.append(float(np.mean(Op_eff < 0.0)))

    pair_dOp, pair_Tbeat, pair_r, pair_fout = map(np.array, (pair_dOp, pair_Tbeat, pair_r, pair_fout))
    f_sup_arr, f_sup_beat_arr, f_ret_arr = map(np.array, (f_sup_list, f_sup_beat_list, f_ret_list))
    n_pairs_all = len(f_sup_arr)
    n_super = int(np.sum(f_sup_arr > 0))
    n_super_beat = int(np.sum(f_sup_beat_arr > 0))
    n_retro = int(np.sum(f_ret_arr > 0))
    print(f"  FIRE-2 m=2 overlapping pairs (t_ov>0.25 Gyr, r_ov>1 kpc): {n_pairs_all} total")
    print(f"    Median dOp = {np.median(pair_dOp):.2f} km/s/kpc (IQR [{np.percentile(pair_dOp,25):.2f}, {np.percentile(pair_dOp,75):.2f}])")
    print(f"    Median m=2 T_beat = {np.median(pair_Tbeat)*1e3:.0f} Myr (IQR [{np.percentile(pair_Tbeat,25)*1e3:.0f}, {np.percentile(pair_Tbeat,75)*1e3:.0f}] Myr)")
    print(f"    Median amp ratio r = {np.median(pair_r):.2f} -> median out-of-range phase fraction = {np.median(pair_fout)*100:.1f}%")
    print(f"    FIRE-2 super-rotating pairs (Op_eff > Omega_c at R_mid): {n_super}/{n_pairs_all} ({100*n_super/n_pairs_all:.1f}%), "
          f"mean duty cycle = {100*np.mean(f_sup_arr):.1f}% [of which {n_sup_already}/{n_pairs_all} have max(Op_j)>Omega_c already; "
          f"purely beating-induced: {n_super_beat}/{n_pairs_all} ({100*n_super_beat/n_pairs_all:.1f}%), overall mean duty = {100*np.mean(f_sup_beat_arr):.2f}%, "
          f"conditional mean = {100*np.mean(f_sup_beat_arr[f_sup_beat_arr > 0]):.1f}%]")
    print(f"    Purely beating-induced retrograde pairs (Op_eff < 0): {n_retro}/{n_pairs_all} ({100*n_retro/n_pairs_all:.1f}%), mean duty cycle = {100*np.mean(f_ret_arr):.1f}%")
    print(f"    Median RMS beating growth rate |gamma_eff|_rms = {np.median(gam_rms_list):.1f} km/s/kpc "
          f"(tau_beat_efold = {1e3/(np.median(gam_rms_list)*KMS_KPC_TO_GYR):.0f} Myr)")
    assert n_pairs_all == 83 and n_super == 33 and n_super_beat == 8 and n_sup_already == 25

    ph_counts = {c: sum(1 for g in PHANGS_SAMPLE if g[3] == c) for c in ("A", "B", "C")}
    assert ph_counts == {"A": 4, "B": 10, "C": 10}
    rng_ph = np.random.default_rng(2026)
    cls_nl, cls_sc, cls_sc900 = {"A": 0, "B": 0, "C": 0}, {"A": 0, "B": 0, "C": 0}, {"A": 0, "B": 0, "C": 0}
    n_act_list = []
    for s in sims:
        eps = [e for e in FIRE2_EPISODES if e[0] == s]
        Vc_est = float(np.median([0.5 * (e[5] + e[6]) * e[9] for e in eps if e[9] is not None]))
        t_lo, t_hi = min(e[1] for e in eps) + 0.2, max(e[2] for e in eps) - 0.2
        cots = [1.0 / math.tan(math.radians(rng_ph.uniform(15.0, 25.0))) for _ in eps]
        ph0s = [rng_ph.uniform(0.0, 2.0 * np.pi) for _ in eps]
        R_bins = np.linspace(2.0, 10.0, 32)
        Omega_R = Vc_est / R_bins
        for t_s in np.linspace(t_lo, t_hi, 100):
            act_idx = [k for k, e in enumerate(eps) if e[1] < t_s < e[2]]
            if not act_idx:
                continue
            n_act_list.append(len(act_idx))
            Z = np.zeros_like(R_bins, dtype=complex)
            dZ = np.zeros_like(R_bins, dtype=complex)
            for k in act_idx:
                e = eps[k]
                Op_m = 0.5 * (e[5] + e[6])
                tw = math.sin(math.pi * (t_s - e[1]) / max(e[10], 0.1))
                rs = max(0.35 * e[11], 0.6)
                rw = np.exp(-0.5 * ((R_bins - e[8]) / rs)**2) * ((R_bins >= e[3] - 0.5) & (R_bins <= e[4] + 0.5))
                amp = e[7] * tw * rw
                ph = 2.0 * cots[k] * np.log(R_bins / max(e[8], 0.5)) + ph0s[k] - 2.0 * Op_m * KMS_KPC_TO_GYR * t_s
                zk = amp * np.exp(1j * ph)
                Z += zk
                dZ += (-1j * 2.0 * Op_m * KMS_KPC_TO_GYR) * zk
            val = np.abs(Z) > 0.015
            if np.sum(val) < 8:
                continue
            Op_eff = -np.imag(dZ[val] / Z[val]) / (2.0 * KMS_KPC_TO_GYR)
            Rv, Ov = R_bins[val], Omega_R[val]
            off0 = Rv * (Ov - Op_eff) * 10.0 * KMS_KPC_TO_GYR
            for sc_pc, bucket in [(0.0, cls_nl), (500.0, cls_sc), (900.0, cls_sc900)]:
                off = off0 + (rng_ph.normal(0.0, sc_pc, size=off0.shape) if sc_pc > 0 else 0.0)
                rho, _ = stats.spearmanr(Rv, off)
                _, pval = stats.ttest_1samp(off, 0.0)
                if np.mean(off) > 0 and pval < 0.05:
                    bucket["A" if rho < -0.2 else "B"] += 1
                else:
                    bucket["C"] += 1
    tot_snap = sum(cls_nl.values())
    print(f"  PHANGS observed (N=24): A={100*ph_counts['A']/24:.1f}%, B={100*ph_counts['B']/24:.1f}%, C={100*ph_counts['C']/24:.1f}%")
    for tag, bkt in [("FIRE-2 noiseless", cls_nl), ("FIRE-2 + 500pc", cls_sc), ("FIRE-2 + 900pc", cls_sc900)]:
        print(f"  {tag:17s} (N={tot_snap}, <modes>={np.mean(n_act_list):.2f}): "
              f"A={100*bkt['A']/tot_snap:.1f}%, B={100*bkt['B']/tot_snap:.1f}%, C={100*bkt['C']/tot_snap:.1f}%")

    # -------------------------------------------------------------------------
    # CHECK 5: Theorem 4 (Exact Complex-Frequency, Finite-Pitch p31 & dpsi_13)
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Theorem 4: Exact p31 Corotation/Lindblad Invariance & dpsi_13")
    Om_u = 1.0
    kap_u = math.sqrt(2.0) * Om_u
    B_u = kap_u**2 / (2.0 * Om_u)
    p31_cases = [
        ("QSS inner tight", 0.5, 0.0, 0.0),
        ("QSS inner open (20d)", 0.5, 0.0, 20.0),
        ("QSS inner growing", 0.5, 0.3, 20.0),
        ("Kinematic wave (0d)", 1.0, 0.0, 0.0),
        ("Kinematic wave (20d)", 1.0, 0.0, 20.0),
        ("Kinematic wave (30d)", 1.0, 0.0, 30.0),
        ("Dynamic steady (20d)", 0.0, 0.0, 20.0),
        ("Dynamic growing (+0.3k)", 0.0, 0.3, 20.0),
        ("Dynamic decaying (-0.3k)", 0.0, -0.3, 20.0),
        ("Dynamic decaying (-0.6k)", 0.0, -0.6, 20.0),
        ("QSS outer tight", -0.5, 0.0, 0.0),
        ("QSS outer growing", -0.5, 0.3, 20.0),
    ]
    p31_kin_ref = (kap_u + 2.0 * Om_u) / abs(kap_u - 2.0 * Om_u)
    for reg, wDk, gmk, a_d in p31_cases:
        wD, gm = wDk * kap_u, gmk * kap_u
        ta = math.tan(math.radians(a_d))
        sig = gm + 1j * wD
        uR, up = sig + 2.0 * Om_u * ta, ta * sig - B_u
        Z1, Z3 = up + 1j * uR, up - 1j * uR
        assert abs((abs(Z1)**2 - abs(Z3)**2) - 4.0 * wD * (B_u + 2.0 * Om_u * ta**2)) < 1e-13
        p31_ex = abs(Z1) / abs(Z3)
        p31_tw = abs(B_u + wD) / abs(B_u - wD)
        dpsi13 = math.degrees(np.angle(Z1 / Z3))
        if wDk == 0.0:
            assert abs(p31_ex - 1.0) < 1e-14
            pred_dpsi = math.degrees(2.0 * math.atan2(gm + 2.0 * Om_u * ta, gm * ta - B_u))
            diff_a = ((dpsi13 - pred_dpsi + 180.0) % 360.0) - 180.0
            assert abs(diff_a) < 1e-11
        if wDk == 1.0 and gmk == 0.0:
            assert abs(p31_ex - p31_kin_ref) < 1e-13
        print(f"  {reg:<25}: p31_TW={p31_tw:.3f}, p31_exact={p31_ex:.3f}, dpsi_13={dpsi13:+7.2f} deg")

    # -------------------------------------------------------------------------
    # CHECK 6: Theorem 5 (Complex-nu F1, F2, Exact x_crit & Fedorov+2026 Eq. 11 vs Eq. 16)
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Theorem 5: Complex-nu Kinetic Theory, x_crit & Fedorov+2026 Eq. 11 vs Eq. 16")
    s_gl, w_gl = np.polynomial.legendre.leggauss(200)
    s_gl, w_gl = np.pi * s_gl, np.pi * w_gl
    max_gl_err = 0.0
    for nu_c in [0.4 + 0j, -0.3 + 0.25j, 0.0 + 0.35j, -0.7 + 0.15j, 0.5 - 0.4j]:
        for xv in [0.34, 4.44, 5.51]:
            G_gl = np.sum(w_gl * np.exp(-xv * (1 + np.cos(s_gl))) * np.cos(nu_c * s_gl)) / (2 * np.pi)
            ndG_gl = np.sum(w_gl * (1 + np.cos(s_gl)) * np.exp(-xv * (1 + np.cos(s_gl))) * np.cos(nu_c * s_gl)) / (2 * np.pi)
            pref = np.pi * nu_c / np.sin(np.pi * nu_c)
            f1_gl = ((1 - nu_c**2) / xv) * (1 - pref * G_gl)
            f2_gl = (1 - nu_c**2) * pref * ndG_gl
            f1_s, f2_s = F1_F2_kinetic(nu_c, xv)
            max_gl_err = max(max_gl_err, abs(f1_gl - f1_s), abs(f2_gl - f2_s))
    print(f"  Complex-nu Bessel series vs Gauss-Legendre max error: {max_gl_err:.3e}")
    assert max_gl_err < 1e-13

    x_crit = float(optimize.brentq(lambda x: 0.5 * (special.ive(0, x) + special.ive(2, x)) - special.ive(1, x), 0.5, 5.0))
    print(f"  Critical warm-disk dispersion threshold x_crit = {x_crit:.6f}")
    assert abs(x_crit - 1.545127) < 1e-5

    # Fedorov et al. (2026) RGB Strips at R=9.1 kpc: Eq. 11 (q=f_R/f_Theta) vs Eq. 16 (f_R with A=112.4)
    Om_91 = 0.5 * (18.474 + 31.563)
    kap_91 = 4.0 * (31.563 - 18.474) / (2.0 * 0.7687)
    k_91 = 4.0 / (9.1 * math.tan(math.radians(12.1)))
    A_fed = 112.4
    sig_RGB = float(optimize.brentq(
        lambda s: abs((k_91 * A_fed / kap_91) * (0.7687 / (1 - 0.7687**2)) * F1_F2_kinetic(0.7687, (k_91 * s / kap_91)**2)[0]) - 1.261,
        20.0, 60.0))
    x_RGB = (k_91 * sig_RGB / kap_91)**2
    f1_0, f2_0 = F1_F2_kinetic(0.0, x_RGB)
    nu_star = float(optimize.brentq(lambda nr: F1_F2_kinetic(nr, x_RGB)[1].real, 0.01, 0.999))
    f1_77, f2_77 = F1_F2_kinetic(0.7687, x_RGB)
    q_pred_77 = (2 * Om_91 / kap_91) * abs(0.7687 * f1_77 / f2_77)
    nu_q_root = float(optimize.brentq(
        lambda nr: (2 * Om_91 / kap_91) * abs(nr * F1_F2_kinetic(nr, x_RGB)[0] / F1_F2_kinetic(nr, x_RGB)[1]) - 0.95,
        1e-4, 0.5))
    f1_q, _ = F1_F2_kinetic(nu_q_root, x_RGB)
    fR_eq16_at_qroot = (k_91 * A_fed / kap_91) * (nu_q_root / (1 - nu_q_root**2)) * f1_q.real
    A_needed_at_qroot = 1.261 / ((k_91 / kap_91) * (nu_q_root / (1 - nu_q_root**2)) * f1_q.real)
    Op_m_rep = Om_91 - nu_q_root * kap_91 / 4.0
    Op_p_rep = Om_91 + nu_q_root * kap_91 / 4.0
    print(f"  Fedorov+2026 RGB (R=9.1 kpc): sig_R={sig_RGB:.2f} km/s -> x_RGB={x_RGB:.3f}, F1(0)/F2(0)={(f1_0/f2_0).real:.3f}")
    print(f"    Eq. 11 (amplitude ratio): F2=0 pole at |nu_*|={nu_star:.4f}; q=0.95 root |nu|={nu_q_root:.4f} -> Op-/+={Op_m_rep:.2f}/{Op_p_rep:.2f} (Table 4 / Sec. 4.3 & Sec. 7.2: 24.41/25.63)")
    print(f"    Eq. 16 (radial amplitude, F1 & A=112.4 only): at |nu|=0.0715 predicts f_R={fR_eq16_at_qroot:.3f} km/s (needs A={A_needed_at_qroot:.1f}, {A_needed_at_qroot/A_fed:.1f}x); at Eq. 16 root |nu|=0.7687, F2={f2_77.real:+.5f}, Eq. 11 predicts q={q_pred_77:.2f}")
    assert abs(Op_m_rep - 24.41) < 0.02 and abs(Op_p_rep - 25.63) < 0.02 and f2_77.real < 0

    # Complex-nu kinetic inversion of Fedorov et al. (2026) O-B Strips (R=8.0 kpc)
    Om_80 = 0.5 * (22.7 + 34.7)
    kap_80 = 4.0 * (34.7 - 22.7) / (2.0 * 0.6)
    k_80 = 4.0 / (8.0 * math.tan(math.radians(12.1)))
    x_OB = (k_80 * 10.0 / kap_80)**2
    q_OB_obs = 4.69 / 7.86
    def ob_eqs(p, qt, dpt):
        nu = p[0] + 1j * p[1]
        f1, f2 = F1_F2_kinetic(nu, x_OB)
        rat = (2 * Om_80 / kap_80) * (1j * nu) * f1 / f2
        return [abs(rat) - qt, (math.degrees(np.angle(rat)) % 180.0) - dpt]
    sol_ob = optimize.root(ob_eqs, [-0.03, 0.30], args=(q_OB_obs, 5.0), tol=1e-13)
    assert sol_ob.success
    nr_ob, ni_ob = sol_ob.x
    tau_ob = 1e3 / (ni_ob * kap_80 * KMS_KPC_TO_GYR)
    Op_ob = Om_80 + nr_ob * kap_80 / 4.0
    Op_ob_sym = Om_80 - nr_ob * kap_80 / 4.0
    # Verify exact (nu -> -nu) symmetry on 180-deg reduced phase
    assert max(abs(x) for x in ob_eqs([-nr_ob, -ni_ob], q_OB_obs, 5.0)) < 1e-12
    print(f"  Fedorov+2026 OB Strips (R=8.0 kpc, x_OB={x_OB:.3f}, q={q_OB_obs:.3f}, dpsi=5 deg):")
    print(f"    Complex-nu fit: |nu_r|={abs(nr_ob):.4f} (Op={Op_ob:.2f}/{Op_ob_sym:.2f} via sign symmetry), |nu_i|={abs(ni_ob):.4f} (tau_e={tau_ob:.1f} Myr)")
    tau_bs = []
    for qt, dpt in [(0.3, 6.0), (0.6, 30.0), (0.6, 56.0), (1.1, 20.0)]:
        st = optimize.root(ob_eqs, [-0.1, 0.3], args=(qt, dpt))
        assert st.success
        tt = 1e3 / (abs(st.x[1]) * kap_80 * KMS_KPC_TO_GYR)
        tau_bs.append(tt)
        print(f"    Bootstrap corner (q={qt:.1f}, dpsi={dpt:4.1f}d): nu_r={st.x[0]:+.3f}, nu_i={st.x[1]:+.3f}, tau_e={tt:.1f} Myr")
    ta_mw = math.tan(math.radians(12.1))
    B_80 = kap_80**2 / (2.0 * Om_80)
    wD_fp = 0.6 * kap_80
    uR_fp = 1j * wD_fp + 2.0 * Om_80 * ta_mw
    up_fp = ta_mw * 1j * wD_fp - B_80
    d90_fp_06 = abs((math.degrees(np.angle(uR_fp / up_fp)) % 180.0) - 90.0)
    d90_fp_ana = abs(math.degrees(math.atan2(2.0 * Om_80 * ta_mw, wD_fp) - math.atan2(wD_fp * ta_mw, B_80)))
    assert abs(d90_fp_06 - d90_fp_ana) < 1e-12
    q_fp_cr = (4 * Om_80**2 / kap_80**2) * ta_mw
    print(f"    Finite-pitch steady check (a=12.1d): at |nu|=0.6 -> delta_90={d90_fp_06:.1f} deg; at CR -> q_FP={q_fp_cr:.3f}, delta_90=90 deg")
    assert min(tau_bs) > 35.0 and max(tau_bs) < 170.0 and d90_fp_06 < 20.0 and abs(tau_ob - 75.6) < 1.0

    # -------------------------------------------------------------------------
    # CHECK 7: Theorem 6 (Chemodynamics, Causal ODEs, NGC 6754 & Stellar Pi_blur)
    # -------------------------------------------------------------------------
    print("\n[CHECK 7] Theorem 6: Chemodynamical Decomposition, Causal ODEs, NGC 6754 & Stellar Pi_blur")
    for wD_t, gm_t, a_t in [(15.0, 0.0, 20.0), (0.0, 8.0, 20.0), (10.0, 5.0, 12.1), (-12.0, 4.0, 25.0)]:
        Om_t, kap_t, kR_t, gZ_t, Phi_t = 30.0, 30.0 * math.sqrt(2.0), 0.8, -0.05, -200.0
        ta_t = math.tan(math.radians(a_t))
        kphi_t = kR_t * ta_t
        sig_t = gm_t + 1j * wD_t
        uR_t = -1j * kR_t * (sig_t + 2 * Om_t * ta_t) / (sig_t**2 + kap_t**2) * Phi_t
        up_t = -1j * kR_t * (ta_t * sig_t - kap_t**2 / (2 * Om_t)) / (sig_t**2 + kap_t**2) * Phi_t
        Z_adv = -gZ_t * uR_t / sig_t
        Z_blur = gZ_t * (2 * Om_t / kap_t**2) * up_t
        dRg_churn = (-1j * kphi_t * (2 * Om_t / kap_t**2) / sig_t) * Phi_t
        Z_churn = -gZ_t * dRg_churn
        assert abs(Z_adv - (Z_blur + Z_churn)) < 1e-14
    print("  Exact algebraic identity Z_adv = Z_blur + Z_churn verified to < 1e-14")

    Om_g = 30.0 * KMS_KPC_TO_GYR
    kap_g = math.sqrt(2.0) * Om_g
    kphi_g = 2.0 / 7.0
    kR0_g = kphi_g / math.tan(math.radians(20.0))
    gZ_ode = -0.06
    Psi0_ode = 200.0 * (KMS_KPC_TO_GYR**2)

    def run_causal_pulse(wD_g, tau_gyr, nu_m, shearing=False):
        t_eval = np.linspace(-3.0 * tau_gyr, 2.5 * tau_gyr, 551)
        def rhs(t, y):
            uR, up, Z = y[0] + 1j * y[1], y[2] + 1j * y[3], y[4] + 1j * y[5]
            Psi = -Psi0_ode * math.exp(-0.5 * (t / tau_gyr)**2)
            kR_t = kR0_g + (kphi_g * Om_g * t if shearing else 0.0)
            duR = -1j * wD_g * uR + 2.0 * Om_g * up - 1j * kR_t * Psi
            dup = -1j * wD_g * up - (kap_g**2 / (2.0 * Om_g)) * uR - 1j * kphi_g * Psi
            dZ = -(1j * wD_g + nu_m) * Z - gZ_ode * uR
            return [duR.real, duR.imag, dup.real, dup.imag, dZ.real, dZ.imag]
        sol = integrate.solve_ivp(rhs, (-5.0 * tau_gyr, 3.0 * tau_gyr), np.zeros(6),
                                  t_eval=t_eval, rtol=1e-10, atol=1e-12)
        uR = (sol.y[0] + 1j * sol.y[1]) / KMS_KPC_TO_GYR
        Z = sol.y[4] + 1j * sol.y[5]
        i0 = int(np.argmin(np.abs(t_eval)))
        im = int(np.argmin(np.abs(t_eval + tau_gyr)))
        ip = int(np.argmin(np.abs(t_eval - tau_gyr)))
        return [(abs(uR[ix]), abs(Z[ix]), math.degrees(np.angle(Z[ix] / uR[ix])), -math.degrees(np.angle(Z[ix])))
                for ix in (im, i0, ip)]

    res_qss_in = run_causal_pulse(+0.5 * kap_g, 5.0, 2.0, False)
    res_qss_out = run_causal_pulse(-0.5 * kap_g, 5.0, 2.0, False)
    res_corot = run_causal_pulse(0.0, 0.25, 2.0, False)
    res_shear = run_causal_pulse(0.0, 0.15, 2.0, True)
    amp_ratio_Z_uR = (res_corot[1][1] / res_corot[1][0]) / (res_qss_in[1][1] / res_qss_in[1][0])
    amp_ratio_decay = (res_corot[2][1] / res_corot[2][0]) / (res_qss_in[1][1] / res_qss_in[1][0])
    print(f"  Causal ODE peak: QSS_in psi={res_qss_in[1][2]:+.1f}d, QSS_out psi={res_qss_out[1][2]:+.1f}d, "
          f"Corot psi={res_corot[1][2]:+.1f}d (chi={res_corot[1][3]:+.1f}d), amp_ratio={amp_ratio_Z_uR:.2f}x (decay {amp_ratio_decay:.2f}x)")
    assert res_qss_in[1][2] < -75.0 and res_qss_out[1][2] > +75.0
    assert all(abs(r[2]) < 5.0 and abs(r[3] + 90.0) < 5.0 for r in res_corot + res_shear)
    assert amp_ratio_Z_uR > 5.0 and amp_ratio_decay > 10.0

    # NGC 6754 quantitative inversion
    Z_amp_6754 = 0.045
    Om_eff_fid = 0.05 * (16.0 * KMS_KPC_TO_GYR) / Z_amp_6754
    tau_eff_fid = 1e3 / Om_eff_fid
    max_dOm_fid = (Om_eff_fid * math.sin(math.radians(25.0))) / (2.0 * KMS_KPC_TO_GYR)
    tau_min = 1e3 / (0.07 * (20.0 * KMS_KPC_TO_GYR) / Z_amp_6754)
    tau_max = 1e3 / (0.03 * (12.0 * KMS_KPC_TO_GYR) / Z_amp_6754)
    dOm_max_min = ((0.03 * 12.0 * KMS_KPC_TO_GYR / Z_amp_6754) * math.sin(math.radians(25.0))) / (2.0 * KMS_KPC_TO_GYR)
    dOm_max_max = ((0.07 * 20.0 * KMS_KPC_TO_GYR / Z_amp_6754) * math.sin(math.radians(25.0))) / (2.0 * KMS_KPC_TO_GYR)
    dOm_disk = 200.0 / 4.5 - 200.0 / 8.1
    print(f"  NGC 6754 inversion: tau_eff={tau_eff_fid:.1f} Myr ({tau_min:.1f}-{tau_max:.1f}), "
          f"|Om-Op| <= {max_dOm_fid:.2f} ({dOm_max_min:.2f}-{dOm_max_max:.2f}) vs 0.5*Delta_Om_disk={0.5*dOm_disk:.2f} km/s/kpc")
    assert dOm_max_max < 0.5 * dOm_disk

    # Gaia DR3 CBE Multi-Population Pi_blur
    w_pop = np.array([0.12, 0.24, 0.24, 0.22, 0.18])
    sig_pop = np.array([12.0, 20.0, 28.0, 36.0, 46.0])
    Z_pop = np.array([+0.16, +0.08, 0.00, -0.09, -0.19])
    Z_pop = Z_pop - np.sum(w_pop * Z_pop)
    kR_mw = 4.0 / (8.2 * math.tan(math.radians(12.1)))
    x_mw = (kR_mw * sig_pop / 39.0)**2
    for nu_lbl, nu_v in [("Steady nu=-0.4", -0.4 + 0j), ("Steady nu=-0.6", -0.6 + 0j), ("Transient nu=0.3j", 0.3j)]:
        F1s = np.array([F1_F2_kinetic(nu_v, xv)[0] for xv in x_mw])
        F2s = np.array([F1_F2_kinetic(nu_v, xv)[1] for xv in x_mw])
        Zp = np.sum(w_pop * Z_pop * F1s)
        Zb = (1j * 0.062 / kR_mw) * np.sum(w_pop * F2s)
        Pi_all = abs(Zb) / abs(Zp)
        dchi_all = -math.degrees(np.angle((Zp + Zb) / np.sum(w_pop * F1s)))
        wy = w_pop[:2] / np.sum(w_pop[:2])
        Zy = Z_pop[:2] - np.sum(wy * Z_pop[:2])
        Zpy = np.sum(wy * Zy * F1s[:2])
        Zby = (1j * 0.062 / kR_mw) * np.sum(wy * F2s[:2])
        Pi_y = abs(Zby) / abs(Zpy)
        dchi_y = -math.degrees(np.angle((Zpy + Zby) / np.sum(wy * F1s[:2])))
        print(f"  Gaia DR3 MW CBE [{nu_lbl:17s}]: Full Pi_blur={Pi_all:.3f} (dphi={dchi_all/4:+4.1f}d) | "
              f"Young(0-3Gyr) Pi={Pi_y:.2f} (chi={dchi_y:+5.1f}d, dphi={dchi_y/4:+5.1f}d)")
        assert Pi_all < 0.25 and abs(dchi_all / 4.0) < 4.0 and Pi_y > 1.0 and abs(dchi_y) > 45.0
    for a_d25 in [12.0, 20.0]:
        kR_d = 2.0 / (8.0 * math.tan(math.radians(a_d25)))
        x_d = (kR_d * sig_pop / 39.0)**2
        F1d = np.array([F1_F2_kinetic(-0.4 + 0j, xv)[0] for xv in x_d])
        F2d = np.array([F1_F2_kinetic(-0.4 + 0j, xv)[1] for xv in x_d])
        Zpd = np.sum(w_pop * Z_pop * F1d)
        Zbd = (1j * 0.030 / kR_d) * np.sum(w_pop * F2d)
        Pi_d = abs(Zbd) / abs(Zpd)
        dphi_d = -math.degrees(np.angle((Zpd + Zbd) / np.sum(w_pop * F1d))) / 2.0
        print(f"  Debattista+25 m=2 (|gZ|=0.03, a={a_d25:.0f}d, kR={kR_d:.3f}): Pi_blur={Pi_d:.3f}, dphi={dphi_d:+5.1f}d (gZ=0 -> Pi_blur=0, dphi=0.0d)")

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s (exit 0)")
    print("=" * 78)


if __name__ == "__main__":
    main()
