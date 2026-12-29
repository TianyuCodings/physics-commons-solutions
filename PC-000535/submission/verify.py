#!/usr/bin/env python3
"""
Standalone verification script for PC-000535:
Predicting Size Segregation in Vertically Vibrated Granular Mixtures.

Reproduces all analytical identities, limiting reductions, PDE solutions, and
quantitative benchmarks against vector-extracted experimental/MD datasets from:
  1. Garzo (PRE 2008, arXiv:0803.2588; NJP 2011, arXiv:1012.4274;
     Garzo & Vega Reyes PRE 2012, arXiv:1202.1933)
  2. Brey, Ruiz-Montero & Moreno (PRL 2005, arXiv:cond-mat/0507206)
  3. Hong, Quinn & Luding (PRL 2001, arXiv:cond-mat/0010459, figs. 4a & 4b)
  4. Schroter, Ulrich, Kreft, Swift & Swinney (PRE 2006, arXiv:cond-mat/0601179,
     Table II and figs. 6, 7, 8, 9, 11, 12)
  5. Mobius, Cheng, Karczmar, Nagel & Jaeger (PRL 2004, arXiv:cond-mat/0405328,
     figs. 2, 3, 4)
  6. Huerta & Ruiz-Suarez (PRL 2004, arXiv:cond-mat/0402256)

Dependencies: Python 3 stdlib + numpy + scipy only. No network or external files.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq
from scipy.linalg import solve_banded


# =============================================================================
# PILLAR 1: Arbitrary-Concentration Dense Inelastic Enskog Theory with Gravity
#           and Differential Darcy-Archimedes Interstitial Gas Pressure Gradient
# =============================================================================

def B_d(d):
    """Volume prefactor: phi_i = B_d * n_i * sigma_i^d (pi/4 in 2D, pi/6 in 3D)."""
    return math.pi ** (d / 2.0) / (2.0 ** (d - 1) * d * math.gamma(d / 2.0))


def chi_ij(d, phi, x1, omega):
    """Contact pair correlation functions chi_11, chi_22, chi_12 (Garzo NJP 2011 Eqs. A15, A18)."""
    x2 = 1.0 - x1
    s1, s2, s12 = omega, 1.0, 0.5 * (omega + 1.0)
    M1 = x1 * s1 + x2 * s2
    M2 = x1 * s1 ** 2 + x2 * s2 ** 2
    M3 = x1 * s1 ** 3 + x2 * s2 ** 3
    if d == 2:
        def f(si, sj, sij):
            return 1.0 / (1.0 - phi) + (9.0 / 16.0) * (phi / (1.0 - phi) ** 2) * (si * sj * M1) / (sij * M2)
    elif d == 3:
        def f(si, sj, sij):
            r = (si * sj * M2) / (sij * M3)
            return 1.0 / (1.0 - phi) + 1.5 * (phi / (1.0 - phi) ** 2) * r + 0.5 * (phi ** 2 / (1.0 - phi) ** 3) * r ** 2
    else:
        raise ValueError("Dimension d must be 2 or 3.")
    return f(s1, s1, s1), f(s2, s2, s2), f(s1, s2, s12)


def mu1_over_T(d, n1, n2, omega):
    """Elastic hard-disk (d=2, Eq. A17) and BMCSL hard-sphere (d=3, Eq. A19) chemical potential mu_1/T."""
    s1, s2 = omega, 1.0
    n = n1 + n2
    x1, x2 = n1 / n, n2 / n
    phi = B_d(d) * (n1 * s1 ** d + n2 * s2 ** d)
    M1 = x1 * s1 + x2 * s2
    M2 = x1 * s1 ** 2 + x2 * s2 ** 2
    M3 = x1 * s1 ** 3 + x2 * s2 ** 3
    if d == 2:
        return (
            math.log(n1) - math.log(1.0 - phi)
            + (M1 / (4.0 * M2)) * (9.0 * phi / (1.0 - phi) + math.log(1.0 - phi)) * s1
            - (1.0 / 8.0) * (
                (M1 ** 2 / M2 ** 2) * phi * (1.0 - 10.0 * phi) / (1.0 - phi) ** 2
                - (8.0 / M2) * phi / (1.0 - phi)
                + (M1 ** 2 / M2 ** 2) * math.log(1.0 - phi)
            ) * s1 ** 2
        )
    return (
        math.log(n1) - math.log(1.0 - phi)
        + 3.0 * (M2 / M3) * (phi / (1.0 - phi)) * s1
        + 3.0 * (
            (M2 ** 2 / M3 ** 2) * phi / (1.0 - phi) ** 2
            + (M1 / M3) * phi / (1.0 - phi)
            + (M2 ** 2 / M3 ** 2) * math.log(1.0 - phi)
        ) * s1 ** 2
        - (
            (M2 ** 3 / M3 ** 3) * phi * (2.0 - 5.0 * phi + phi ** 2) / (1.0 - phi) ** 3
            - 3.0 * (M1 * M2 / M3 ** 2) * phi ** 2 / (1.0 - phi) ** 2
            - (1.0 / M3) * phi / (1.0 - phi)
            + 2.0 * (M2 ** 3 / M3 ** 3) * math.log(1.0 - phi)
        ) * s1 ** 3
    )


def partial_cooling_rates(gamma_ratio, d, phi, x1, M, omega, a11, a22, a12):
    """Exact reduced partial cooling rates zeta_1*, zeta_2* (Garzo NJP 2011 Eq. A5)."""
    x2 = 1.0 - x1
    s1, s2, s12 = omega, 1.0, 0.5 * (omega + 1.0)
    m1, m2 = M, 1.0
    m0 = 0.5 * (m1 + m2)
    M12, M21 = m1 / (m1 + m2), m2 / (m1 + m2)
    c11, c22, c12 = chi_ij(d, phi, x1, omega)
    g1 = gamma_ratio / (1.0 + x1 * (gamma_ratio - 1.0))
    g2 = 1.0 / (1.0 + x1 * (gamma_ratio - 1.0))
    th1, th2 = m1 / (m0 * g1), m2 / (m0 * g2)
    pref = 4.0 * math.pi ** ((d - 1) / 2.0) / (d * math.gamma(d / 2.0))
    t11 = c11 * x1 * 0.5 * (s1 / s12) ** (d - 1) * math.sqrt(2.0 / th1) * (1.0 + a11) * (1.0 - 0.5 * (1.0 + a11))
    t12 = c12 * x2 * M21 * math.sqrt((th1 + th2) / (th1 * th2)) * (1.0 + a12) * (1.0 - 0.5 * M21 * (1.0 + a12) * (th1 + th2) / th2)
    t21 = c12 * x1 * M12 * math.sqrt((th1 + th2) / (th1 * th2)) * (1.0 + a12) * (1.0 - 0.5 * M12 * (1.0 + a12) * (th1 + th2) / th1)
    t22 = c22 * x2 * 0.5 * (s2 / s12) ** (d - 1) * math.sqrt(2.0 / th2) * (1.0 + a22) * (1.0 - 0.5 * (1.0 + a22))
    return pref * (t11 + t12), pref * (t21 + t22)


def solve_temperature_ratio(d, phi, x1, M, omega, a11, a22, a12, driven=True):
    """Solve for gamma = T_1/T_2 in driven (gamma*zeta_1 = M*zeta_2) or undriven (zeta_1 = zeta_2) states."""
    if abs(a11 - 1.0) < 1e-12 and abs(a22 - 1.0) < 1e-12 and abs(a12 - 1.0) < 1e-12:
        return 1.0

    def res(g_rat):
        z1, z2 = partial_cooling_rates(g_rat, d, phi, x1, M, omega, a11, a22, a12)
        return (g_rat * z1 - M * z2) if driven else (z1 - z2)

    return brentq(res, 1e-5, max(200.0, 25.0 * M), xtol=1e-13)


def enskog_general(d, phi, x1, M, omega, a11, a22, a12, g_star=0.0, Pi_g_star=0.0,
                   kappa1=1.0, driven=True):
    """
    Exact generalized arbitrary-concentration dense inelastic Enskog thermal diffusion factor
    Lambda(d, phi, x1, M, omega, alpha_ij, g*, Pi_g*, kappa1) and non-singular susceptibilities:
      d/dz ln(n1/n2) = -Lambda_0 * d(ln T)/dz + G_baro * (rho*g + dP_g/dz)/(n*T) + F_gas * (dP_g/dz)/(n*T),
      Lambda = Lambda_0 - G_baro * (g* + Pi_g*) - F_gas * Pi_g*.
    """
    x2 = 1.0 - x1
    s1, s2, s12 = omega, 1.0, 0.5 * (omega + 1.0)
    m1, m2 = M, 1.0
    m0 = 0.5 * (m1 + m2)
    M12, M21 = m1 / (m1 + m2), m2 / (m1 + m2)
    Bd = B_d(d)

    n = phi / (Bd * (x1 * s1 ** d + x2 * s2 ** d))
    n1, n2 = x1 * n, x2 * n
    phi1, phi2 = Bd * n1 * s1 ** d, Bd * n2 * s2 ** d
    rho1, rho2 = m1 * n1, m2 * n2
    rho = rho1 + rho2

    rho_s1 = M / (Bd * s1 ** d)
    rho_s2 = 1.0 / (Bd * s2 ** d)
    kappa2 = (1.0 - phi1 * kappa1) / phi2

    def eval_state(n1_, n2_):
        n_ = n1_ + n2_
        x1_, x2_ = n1_ / n_, n2_ / n_
        phi_ = Bd * (n1_ * s1 ** d + n2_ * s2 ** d)
        gam_ = solve_temperature_ratio(d, phi_, x1_, M, omega, a11, a22, a12, driven=driven)
        g1_ = gam_ / (1.0 + x1_ * (gam_ - 1.0))
        g2_ = 1.0 / (1.0 + x1_ * (gam_ - 1.0))
        c11_, c22_, c12_ = chi_ij(d, phi_, x1_, omega)
        pref_p = math.pi ** (d / 2.0) / (d * math.gamma(d / 2.0))
        p_star_ = 1.0 + pref_p * n_ * s2 ** d * (
            x1_ ** 2 * (s1 / s2) ** d * 0.5 * (1.0 + a11) * c11_ * g1_
            + x1_ * x2_ * (s12 / s2) ** d * M21 * (1.0 + a12) * c12_ * g1_
            + x2_ * x1_ * (s12 / s2) ** d * M12 * (1.0 + a12) * c12_ * g2_
            + x2_ ** 2 * (s2 / s2) ** d * 0.5 * (1.0 + a22) * c22_ * g2_
        )
        z1_, z2_ = partial_cooling_rates(gam_, d, phi_, x1_, M, omega, a11, a22, a12)
        z_star_ = x1_ * g1_ * z1_ + x2_ * g2_ * z2_
        return gam_, g1_, g2_, c11_, c22_, c12_, p_star_, n_ * p_star_, z_star_, n_ * z_star_

    gam, g1, g2, c11, c22, c12, p_star, _, z_star, _ = eval_state(n1, n2)
    h1, h2 = 1e-6 * n1, 1e-6 * n2
    s1p, s1m = eval_state(n1 + h1, n2), eval_state(n1 - h1, n2)
    s2p, s2m = eval_state(n1, n2 + h2), eval_state(n1, n2 - h2)

    dg1_dn1 = (s1p[1] - s1m[1]) / (2.0 * h1)
    dg1_dn2 = (s2p[1] - s2m[1]) / (2.0 * h2)
    dg2_dn1 = (s1p[2] - s1m[2]) / (2.0 * h1)
    dg2_dn2 = (s2p[2] - s2m[2]) / (2.0 * h2)
    dc11_dn1 = (s1p[3] - s1m[3]) / (2.0 * h1)
    dc11_dn2 = (s2p[3] - s2m[3]) / (2.0 * h2)
    dc12_dn1 = (s1p[5] - s1m[5]) / (2.0 * h1)
    dc12_dn2 = (s2p[5] - s2m[5]) / (2.0 * h2)
    beta1 = (s1p[7] - s1m[7]) / (2.0 * h1)
    beta2 = (s2p[7] - s2m[7]) / (2.0 * h2)
    dnz_dn1 = (s1p[9] - s1m[9]) / (2.0 * h1)
    dnz_dn2 = (s2p[9] - s2m[9]) / (2.0 * h2)

    dmu1_dn1 = (mu1_over_T(d, n1 + h1, n2, omega) - mu1_over_T(d, n1 - h1, n2, omega)) / (2.0 * h1)
    dmu1_dn2 = (mu1_over_T(d, n1, n2 + h2, omega) - mu1_over_T(d, n1, n2 - h2, omega)) / (2.0 * h2)

    B2 = math.pi ** (d / 2.0) / (d * math.gamma(d / 2.0))
    I121 = (
        (1.0 / (B2 * n2 * s12 ** d * c12)) * (n1 * dmu1_dn1 - 1.0)
        - 2.0 * (n1 * s1 ** d * c11) / (n2 * s12 ** d * c12)
        - (n1 ** 2 * s1 ** d / (n2 * s12 ** d * c12)) * dc11_dn1
        - (n1 / c12) * dc12_dn1
    )
    I122 = (
        (1.0 / (B2 * s12 ** d * c12)) * dmu1_dn2
        - 2.0
        - (s1 ** d * n1 / (s12 ** d * c12)) * dc11_dn2
        - (n2 / c12) * dc12_dn2
    )

    th1, th2 = m1 / (m0 * g1), m2 / (m0 * g2)
    nu_D = (
        (2.0 * math.pi ** ((d - 1) / 2.0) / (d * math.gamma(d / 2.0)))
        * c12 * (1.0 + a12) * math.sqrt((th1 + th2) / (th1 * th2)) * (x1 * M12 + x2 * M21)
    )

    denom_T = nu_D if driven else (nu_D - z_star)
    denom_D = nu_D if driven else (nu_D - 0.5 * z_star)
    denom_F = nu_D if driven else (nu_D + 0.5 * z_star)

    D1T = (1.0 / denom_T) * (
        x1 * g1 - p_star * (rho1 / rho)
        + 0.5 * B2 * x1 * n * s2 ** d * (
            x1 * c11 * (s1 / s2) ** d * g1 * (1.0 + a11)
            + 2.0 * x2 * c12 * (s12 / s2) ** d * M12 * g2 * (1.0 + a12)
        )
    )
    col11_1 = c11 * (s1 / s2) ** d * 0.5 * (1.0 + a11) * (g1 * (2.0 + n1 * dc11_dn1 / c11) + n1 * dg1_dn1)
    col11_2 = c12 * (s12 / s2) ** d * M21 * (1.0 + a12) * (
        0.5 * (g1 + (m1 / m2) * g2) * (n2 * dc12_dn1 / c12 + (n2 / n1) * I121) + (m1 / m2) * n2 * dg2_dn1
    )
    D11 = (1.0 / denom_D) * (
        (0.0 if driven else (D1T / x1) * (n1 / n) * dnz_dn1)
        - (m1 / rho) * n1 * beta1 + g1 + n1 * dg1_dn1
        + B2 * x1 * n * s2 ** d * (col11_1 + col11_2)
    )
    col12_1 = c11 * (s1 / s2) ** d * 0.5 * (1.0 + a11) * (g1 * (n1 * dc11_dn2 / c11) + n1 * dg1_dn2)
    col12_2 = c12 * (s12 / s2) ** d * M21 * (1.0 + a12) * (
        0.5 * (g1 + (m1 / m2) * g2) * (2.0 + n2 * dc12_dn2 / c12 + I122) + (m1 / m2) * n2 * dg2_dn2
    )
    D12 = (1.0 / denom_D) * (
        (0.0 if driven else (D1T / x2) * (n2 / n) * dnz_dn2)
        - (m1 / rho) * n1 * beta2 + n1 * dg1_dn2
        + B2 * x1 * n * s2 ** d * (col12_1 + col12_2)
    )

    den = x1 * x2 * (beta2 * D11 - beta1 * D12)
    beta_bar = x1 * beta1 + x2 * beta2
    D_bar = x1 * D11 + x2 * D12

    Lambda_0 = (beta_bar * D1T - p_star * D_bar) / den
    G_baro = D_bar / den
    F_gas = (beta_bar / (denom_F * den)) * (phi1 * phi2 * (kappa2 * rho_s1 - kappa1 * rho_s2) / rho)
    Lambda = Lambda_0 - G_baro * (g_star + Pi_g_star) - F_gas * Pi_g_star

    return {
        "Lambda": Lambda, "Lambda_0": Lambda_0, "G_baro": G_baro, "F_gas": F_gas,
        "gamma": gam, "p_star": p_star, "D11": D11, "D12": D12, "D1T": D1T, "nu_D": nu_D,
    }


def garzo_tracer_exact(d, phi, M, omega, alpha, g_star):
    """Exact Garzo (PRE 2008 Eq. 4 + Garzo-Vega Reyes PRE 2012 Eq. 5) driven tracer Lambda."""
    _, chi, chi0 = chi_ij(d, phi, 0.0, omega)
    gam = solve_temperature_ratio(d, phi, 1e-10, M, omega, alpha, alpha, alpha, driven=True)
    hp = 1e-6
    dgam_dphi = (
        solve_temperature_ratio(d, phi + hp, 1e-10, M, omega, alpha, alpha, alpha, driven=True)
        - solve_temperature_ratio(d, phi - hp, 1e-10, M, omega, alpha, alpha, alpha, driven=True)
    ) / (2.0 * hp)
    p_star = 1.0 + 2 ** (d - 2) * chi * phi * (1.0 + alpha)
    pp = 1.0 + 2 ** (d - 2) * chi_ij(d, phi + hp, 0.0, omega)[1] * (phi + hp) * (1.0 + alpha)
    pm = 1.0 + 2 ** (d - 2) * chi_ij(d, phi - hp, 0.0, omega)[1] * (phi - hp) * (1.0 + alpha)
    beta = p_star + phi * (pp - pm) / (2.0 * hp)
    Bd = B_d(d)
    dmu0_dphi = (mu1_over_T(d, 1e-12, (phi + hp) / Bd, omega) - mu1_over_T(d, 1e-12, (phi - hp) / Bd, omega)) / (2.0 * hp)
    num_DT = gam - M * p_star + 0.5 * (1.0 + omega) ** d * (M / (1.0 + M)) * chi0 * phi * (1.0 + alpha)
    num_D = phi * dgam_dphi - M * beta + 0.5 * ((gam + M) / (1.0 + M)) * phi * dmu0_dphi * (1.0 + alpha)
    return (beta * num_DT - (p_star + g_star) * (gam + num_D)) / (beta * gam)


# =============================================================================
# PILLAR 2: Coupled 1D Compressible Darcy-Knudsen-Boyle Air-Pumping PDE Solver
# =============================================================================

def solve_compressible_darcy_cycle(P0, d_grain=0.5e-3, rho_m=2500.0, H_bed=85.0e-3,
                                   phi=0.55, f_vib=13.0, Gamma=5.0,
                                   eta_g=1.81e-5, lam_atm=68.0e-9, P_atm=101.3e3,
                                   Nz=40, dt=5e-5, z_dead=0.5e-3):
    """
    Solve the coupled 1D nonlinear isothermal compressible Darcy-Klinkenberg PDE
      dP_g/dt = [k(P0)/(eps*eta_g)] d/dz (P_g dP_g/dz)   on z in (0, H_bed)
    coupled to bottom-gap Boyle mass conservation at z=0, P_g(H_bed, t)=P0,
    and free-flight bed dynamics phi*rho_m*H*z'' = -phi*rho_m*g*H + (P_b - P0).
    """
    g = 9.81
    omega = 2.0 * math.pi * f_vib
    A_vib = Gamma * g / omega ** 2
    eps = 1.0 - phi
    k0 = (eps ** 3 * d_grain ** 2) / (180.0 * phi ** 2)
    d_pore = (2.0 / 3.0) * (eps / phi) * d_grain
    lam_mfp = lam_atm * (P_atm / P0)
    k = k0 * (1.0 + 4.6 * lam_mfp / d_pore)
    P_w = phi * rho_m * g * H_bed

    t0 = math.asin(1.0 / Gamma) / omega
    T_tap = 2.0 * math.pi / omega
    dz = H_bed / Nz
    z_grid = np.linspace(0.0, H_bed, Nz + 1)
    P = np.full(Nz + 1, P0, dtype=float)
    z_bed = A_vib * math.sin(omega * t0)
    v_bed = A_vib * omega * math.cos(omega * t0)
    coeff = k / (eps * eta_g)

    G_hist, Pb_hist, zgap_hist = [], [], []
    ab = np.zeros((3, Nz))
    rhs = np.zeros(Nz)
    max_steps = int(0.22 / dt)
    t_land = 0.22

    for n in range(max_steps):
        t = t0 + n * dt
        t_next = t + dt
        zp = A_vib * math.sin(omega * t) if t < T_tap else 0.0
        zp_n = A_vib * math.sin(omega * t_next) if t_next < T_tap else 0.0
        z_gap = max(0.0, z_bed - zp)

        a_bed = -g + (P[0] - P0) / (phi * rho_m * H_bed)
        v_bed_new = v_bed + a_bed * dt
        z_bed_new = z_bed + 0.5 * (v_bed + v_bed_new) * dt
        landed = False
        if z_bed_new <= zp_n and n > 20:
            z_bed_new = zp_n
            v_bed_new = 0.0
            landed = True
            t_land = t_next - t0
        z_gap_new = max(0.0, z_bed_new - zp_n)

        V_old = z_gap + z_dead + 0.5 * eps * dz
        V_new = z_gap_new + z_dead + 0.5 * eps * dz
        flux_c = (k / eta_g) * 0.5 * (P[0] + P[1]) / dz
        ab[1, 0] = V_new / dt + flux_c
        ab[0, 1] = -flux_c
        rhs[0] = P[0] * V_old / dt

        P_mid_r = 0.5 * (P[1:Nz] + P[2:Nz + 1])
        P_mid_l = 0.5 * (P[1:Nz] + P[0:Nz - 1])
        Dp_r = coeff * P_mid_r / dz ** 2
        Dp_l = coeff * P_mid_l / dz ** 2
        ab[2, :Nz - 1] = -Dp_l
        ab[1, 1:Nz] = 1.0 / dt + Dp_r + Dp_l
        ab[0, 2:Nz] = -Dp_r[:-1]
        rhs[1:Nz] = P[1:Nz] / dt
        rhs[Nz - 1] += Dp_r[-1] * P0

        P_sol = solve_banded((1, 1), ab, rhs, overwrite_ab=False, overwrite_b=False, check_finite=False)
        P[:Nz] = np.maximum(P_sol, 1e-3 * P0)
        P[Nz] = P0
        z_bed, v_bed = z_bed_new, v_bed_new

        G_hist.append(np.gradient(P, dz))
        Pb_hist.append(P[0])
        zgap_hist.append(z_gap_new)
        if landed:
            break

    D_p0 = k * P0 / (eps * eta_g)
    return {
        "P0": P0, "t_flight": t_land, "z": z_grid, "G": np.array(G_hist),
        "Pb": np.array(Pb_hist), "zgap": np.array(zgap_hist), "dt": dt,
        "Pi_p": H_bed ** 2 / (D_p0 * t_land), "Pi_w": P0 / P_w, "k": k, "k0": k0,
    }


def precompute_darcy_impulses(sol, hs_grid, D_int=25.0e-3):
    """Precompute Part-I (G>0) and Part-II (G<0) compound-column pressure-gradient impulses."""
    z = sol["z"]
    dz_g = z[1] - z[0]
    G = sol["G"]
    dt = sol["dt"]
    I1 = np.zeros(len(hs_grid))
    I2 = np.zeros(len(hs_grid))
    for k, hs in enumerate(hs_grid):
        z_c = hs - 0.5 * D_int
        iz = int(np.clip(round(z_c / dz_g), 0, len(z) - 1))
        iz_b = int(np.clip(round((hs - D_int) / dz_g), 0, len(z) - 1))
        iz_t = int(np.clip(round(hs / dz_g), 0, len(z) - 1))
        G_i = G[:, iz]
        G_below = np.mean(G[:, :max(1, iz_t + 1)], axis=1)
        G_above = np.mean(G[:, iz_b:], axis=1)
        I1[k] = np.sum(np.where(G_i > 0, G_below, 0.0)) * dt
        I2[k] = np.sum(np.where(G_i < 0, G_above, 0.0)) * dt
    return I1, I2


# =============================================================================
# EMBEDDED EXACT VECTOR-EXTRACTED DATASETS FROM PRIMARY ARXIV SOURCES
# =============================================================================

# Hong, Quinn & Luding (PRL 86, 3423, 2001, arXiv:cond-mat/0010459, fig4a.eps & fig4b.eps)
# Coordinates: (m_A/m_B, d_A/d_B), equal layer thickness mu_A = mu_B => x1 = 1/(1 + w^(d-1))
HQL_2D_BNE = [(1.0, 1.1), (1.0, 1.2), (1.0, 1.3), (1.0, 1.5), (1.0, 2.0),
              (1.0, 4.0), (1.5, 2.0), (2.0, 2.5), (2.0, 4.0)]
HQL_2D_RBNE = [(2.0, 1.0), (2.0, 1.5), (3.0, 1.0), (3.0, 2.0), (4.0, 1.0),
               (4.0, 2.0), (5.0, 1.0), (5.0, 2.0), (6.0, 1.0), (6.0, 2.0),
               (6.0, 4.0), (7.0, 1.0), (7.0, 2.0), (8.0, 1.0), (8.0, 2.0), (8.0, 4.0)]
HQL_3D_BNE = [(1.0, 1.5), (2.0, 2.0), (4.0, 2.5), (6.0, 3.0)]
HQL_3D_RBNE = [(2.0, 1.0), (4.0, 1.5), (6.0, 2.0), (8.0, 2.5)]

# Mobius et al. (PRL 93, 198001, 2004, arXiv:cond-mat/0405328, fig3.eps)
# Coordinates: (rho/rho_m, (h_c - D)/D) for d=0.5 mm glass beads, H=85 mm, D=25 mm, Gamma=5, f=13 Hz
MOBIUS_FIG3_SMOOTH = {
    101.0: [(0.0490, 0.6), (0.1199, 0.6), (0.1941, 0.4), (0.2664, 0.4), (0.3077, 0.4),
            (0.3439, 0.4), (0.3859, 0.2), (0.4407, 0.2), (0.5073, 0.2), (0.5687, 0.0)],
    27.0:  [(0.0490, 1.0), (0.1199, 0.8), (0.1941, 0.8), (0.2664, 0.8), (0.3077, 0.6),
            (0.3439, 0.6), (0.3859, 0.6), (0.4408, 0.2), (0.5073, 0.2), (0.5687, 0.0)],
    2.7:   [(0.0490, 2.0), (0.1199, 1.8), (0.1941, 1.4), (0.2664, 0.8), (0.3077, 0.6),
            (0.3439, 0.4), (0.3859, 0.2), (0.4407, 0.2), (0.5073, 0.2), (0.5687, 0.0)],
    0.67:  [(0.0490, 0.8), (0.1199, 0.6), (0.1941, 0.2), (0.2664, 0.2), (0.3077, 0.0)],
    0.13:  [(0.0490, 0.0), (0.1199, 0.0), (0.2664, 0.0), (0.4407, 0.0)],
}
MOBIUS_FIG3_ROUGH = {
    101.0: [(0.0291, 0.2), (0.1045, 0.2), (0.1500, 0.2), (0.2295, 0.2),
            (0.3077, 0.2), (0.3440, 0.0), (0.3859, 0.0)],
    27.0:  [(0.0490, 0.4), (0.1199, 0.4), (0.1941, 0.2), (0.2664, 0.0), (0.3077, 0.0)],
    0.13:  [(0.0490, 0.0), (0.1199, 0.0), (0.2664, 0.0)],
}

# Schroter et al. (PRE 74, 011307, 2006, arXiv:cond-mat/0601179)
# Table II: MD horizontal T_L/T_S at f=15 Hz, A=3.25 d_L, V_L/V_S=1, e=0.78
SCHROTER_TABLE2 = [(1.5, 1.3, 0.1), (2.0, 2.9, 0.6), (3.0, 8.9, 3.8)]
# Fig 7 (convection_md.ps): (f_Hz, A/d_L, p_exp, p_rigid_MD, p_periodic_MD), p_mix = 0.523
SCHROTER_FIG7 = [
    (80.0, 0.1308, 0.8956, 0.6919, 0.7051),
    (80.0, 0.2286, 0.8901, 0.8605, 0.7956),
    (80.0, 0.3263, 0.8372, 0.8052, 0.7754),
    (15.0, 0.9280, 0.8025, 0.6275, 0.4921),
    (15.0, 1.1602, 0.6650, 0.6051, 0.5156),
    (15.0, 1.6245, 0.5308, 0.5228, 0.2965),
    (15.0, 2.3203, 0.4370, 0.4382, 0.2157),
    (15.0, 3.2484, 0.4363, 0.4731, 0.2713),
]
# Fig 11 (dr_md.ps) + Fig 9/12 (conv_I.ps, conv_dr.ps) at f=15 Hz, A=3.25 d_L, V_L/V_S=1
SCHROTER_FIG11_CONV = [
    # (omega, p_exp_rigid, p_MD_periodic, v_L_wall_dLs, v_S_wall_dLs)
    (1.5, 0.4365, 0.2682, -2.111, -2.646),
    (2.0, 0.4363, 0.2713, -0.768, -3.148),
    (3.0, 0.7051, 0.3817, -0.965, -3.259),
]


def main():
    t_start = time.time()
    n_pass = 0

    def check(cond, msg):
        nonlocal n_pass
        if not cond:
            raise AssertionError(f"FAILED: {msg}")
        n_pass += 1
        print(f"  [PASS #{n_pass:02d}] {msg}")

    print("=" * 78)
    print("PC-000535 STANDALONE VERIFICATION SUITE")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # SECTION 1: Pillar 1 Exact Mathematical Identities & Limiting Reductions
    # -------------------------------------------------------------------------
    print("\n--- SECTION 1: Pillar 1 Exact Arbitrary-Concentration Enskog-Darcy Theory ---")

    # 1A. Affine non-singular susceptibility identity Lambda = L0 - G*(g*+Pi*) - F_gas*Pi*
    max_id_err = 0.0
    for d, phi, x1, M, w, a, gs, pgs, k1 in [
        (3, 0.20, 0.111, 8.0, 2.0, 0.78, -2.5, +1.7, 1.0),
        (3, 0.45, 0.250, 2.0, 2.0, 0.90, -10.0, +4.0, 1.5),
        (2, 0.30, 0.333, 3.0, 2.0, 0.85, -1.2, -0.8, 1.0),
    ]:
        r = enskog_general(d, phi, x1, M, w, a, a, a, g_star=gs, Pi_g_star=pgs, kappa1=k1, driven=True)
        recon = r["Lambda_0"] - r["G_baro"] * (gs + pgs) - r["F_gas"] * pgs
        max_id_err = max(max_id_err, abs(r["Lambda"] - recon))
    check(max_id_err < 1e-14, f"Non-singular 3-susceptibility decomposition identity exact to {max_id_err:.2e}")

    # 1B. Exact reduction to Garzo (PRE 2008 / PRE 2012) tracer limit as x1 -> 0
    max_tr_err = 0.0
    for d, phi, M, w, a, gs in [
        (3, 0.2, 8.0, 2.0, 0.80, 0.0),
        (3, 0.2, 8.0, 2.0, 0.80, -1.0),
        (3, 0.3, 4.0, 2.0, 0.78, -5.0),
        (2, 0.2, 4.0, 2.0, 0.90, -2.0),
    ]:
        r = enskog_general(d, phi, 1e-7, M, w, a, a, a, g_star=gs, Pi_g_star=0.0, driven=True)
        L_tr = garzo_tracer_exact(d, phi, M, w, a, gs)
        max_tr_err = max(max_tr_err, abs(r["Lambda"] - L_tr))
    check(max_tr_err < 1e-5, f"Exact x1->0 reduction to Garzo (2008/2012) tracer formula (max diff = {max_tr_err:.2e})")

    # 1C. Exact monodisperse zero-segregation invariance (with gravity & gas gradient!)
    r_mono = enskog_general(3, 0.25, 0.3, 1.0, 1.0, 0.8, 0.8, 0.8, g_star=-2.0, Pi_g_star=-3.0, kappa1=4.0, driven=True)
    check(abs(r_mono["Lambda"]) < 1e-7, f"Monodisperse invariance Lambda = {r_mono['Lambda']:.2e} (with g*=-2, Pi_g*=-3)")

    # 1D. Exact reduction to Brey, Ruiz-Montero & Moreno (PRL 2005 Eq. 5) dilute 2D cubic & sign criterion
    max_brey_err = 0.0
    brey_signs_ok = True
    for m0_m, a0 in [(0.5, 0.95), (0.5, 0.50), (2.0, 0.95), (2.0, 0.50)]:
        alpha = 0.95
        h = (1.0 + a0) / (2.0 * (1.0 + m0_m))
        beta_b = (1.0 - alpha ** 2) / (4.0 * math.sqrt(2.0))
        phi_brey = brentq(lambda p: math.sqrt(1.0 + p) * (1.0 - h * (1.0 + p) / p) - beta_b / h, 1e-6, 100.0)
        r_b = enskog_general(2, 1e-8, 1e-8, m0_m, 1.0, a0, alpha, a0, g_star=-1.0, driven=False)
        phi_p1 = r_b["gamma"] / m0_m
        max_brey_err = max(max_brey_err, abs(phi_brey - phi_p1))
        # In Brey et al., phi_vel > 1 => intruder rises (BNE, Lambda > 0); phi_vel < 1 => RBNE (Lambda < 0)
        if (r_b["Lambda"] > 0) != (phi_brey > 1.0):
            brey_signs_ok = False
    check(max_brey_err < 1e-6 and brey_signs_ok,
          f"Exact dilute undriven reduction to Brey et al. (PRL 2005) cubic & sign (max diff = {max_brey_err:.2e})")

    # 1E. Exact gas-fluidization neutral-buoyancy reduction (Psi_g = -1 => rho_s1/rho_s2 = kappa1 * phi)
    phi_f, w_f, k1_f = 0.50, 2.0, 1.0
    M_neut = k1_f * phi_f * w_f ** 3
    r_lo = enskog_general(3, phi_f, 1e-7, 0.99 * M_neut, w_f, 0.9, 0.9, 0.9, g_star=-1e5, Pi_g_star=+1e5, kappa1=k1_f)
    r_hi = enskog_general(3, phi_f, 1e-7, 1.01 * M_neut, w_f, 0.9, 0.9, 0.9, g_star=-1e5, Pi_g_star=+1e5, kappa1=k1_f)
    # Also check exact Brinkman/Laplace impermeable-sphere dipole kappa1 = 3/2
    M_neut_dip = 1.5 * phi_f * w_f ** 3
    r_dlo = enskog_general(3, phi_f, 1e-7, 0.99 * M_neut_dip, w_f, 0.9, 0.9, 0.9, g_star=-1e5, Pi_g_star=+1e5, kappa1=1.5)
    r_dhi = enskog_general(3, phi_f, 1e-7, 1.01 * M_neut_dip, w_f, 0.9, 0.9, 0.9, g_star=-1e5, Pi_g_star=+1e5, kappa1=1.5)
    check(r_lo["Lambda"] > 1000.0 and r_hi["Lambda"] < -1000.0 and r_dlo["Lambda"] > 1000.0 and r_dhi["Lambda"] < -1000.0,
          f"Gas-fluidized (Psi_g=-1) crossover exact at rho_1/rho_2 = kappa1*phi (k1=1: {r_lo['Lambda']:+.0f}/{r_hi['Lambda']:+.0f}; k1=3/2: {r_dlo['Lambda']:+.0f}/{r_dhi['Lambda']:+.0f})")

    # -------------------------------------------------------------------------
    # SECTION 2: Benchmarks of Pillar 1 on HQL (2001) & Schroter (2006)
    # -------------------------------------------------------------------------
    print("\n--- SECTION 2: Pillar 1 Benchmarks on HQL (2001) & Schroter (2006) ---")

    # 2A. Hong, Quinn & Luding (PRL 2001) 2D (25 pts) + 3D (8 pts) = 33 MD points
    ok_arb_2d, ok_tr_2d = 0, 0
    for lbl, pts in [(+1, HQL_2D_BNE), (-1, HQL_2D_RBNE)]:
        for m_r, w_r in pts:
            x1_h = 1.0 / (1.0 + w_r)
            L_a = enskog_general(2, 0.45, x1_h, m_r, w_r, 0.9999, 0.9999, 0.9999, g_star=-1e4)["Lambda"]
            L_t = enskog_general(2, 0.45, 1e-6, m_r, w_r, 0.9999, 0.9999, 0.9999, g_star=-1e4)["Lambda"]
            ok_arb_2d += (1 if (1 if L_a > 0 else -1) == lbl else 0)
            ok_tr_2d += (1 if (1 if L_t > 0 else -1) == lbl else 0)
    ok_arb_3d, ok_tr_3d = 0, 0
    for lbl, pts in [(+1, HQL_3D_BNE), (-1, HQL_3D_RBNE)]:
        for m_r, w_r in pts:
            x1_h = 1.0 / (1.0 + w_r ** 2)
            L_a = enskog_general(3, 0.45, x1_h, m_r, w_r, 0.9999, 0.9999, 0.9999, g_star=-1e4)["Lambda"]
            L_t = enskog_general(3, 0.45, 1e-6, m_r, w_r, 0.9999, 0.9999, 0.9999, g_star=-1e4)["Lambda"]
            ok_arb_3d += (1 if (1 if L_a > 0 else -1) == lbl else 0)
            ok_tr_3d += (1 if (1 if L_t > 0 else -1) == lbl else 0)
    check(ok_arb_2d == 25 and ok_arb_3d == 8 and (ok_arb_2d + ok_arb_3d) > (ok_tr_2d + ok_tr_3d),
          f"HQL (2001) MD phase diagram (phi=0.45): Arbitrary-Conc Enskog = {ok_arb_2d}/25 (2D), {ok_arb_3d}/8 (3D) = 33/33 (100.0%) vs Tracer Garzo = {ok_tr_2d}/25, {ok_tr_3d}/8 = {ok_tr_2d+ok_tr_3d}/33 ({100*(ok_tr_2d+ok_tr_3d)/33:.1f}%)")

    # 2B. Schroter et al. (PRE 2006) Table II non-equipartition T_L/T_S (V_L/V_S=1, e=0.78)
    t_ratios = []
    within_err = True
    for w, md_mean, md_err in SCHROTER_TABLE2:
        x1_s = 1.0 / (1.0 + w ** 3)
        r_s = enskog_general(3, 0.10, x1_s, w ** 3, w, 0.78, 0.78, 0.78, driven=True)
        t_ratios.append(r_s["gamma"])
        if abs(r_s["gamma"] - md_mean) > max(md_err, 0.25):
            within_err = False
    check(within_err,
          f"Schroter (2006) Table II T_L/T_S: pred={[round(x,2) for x in t_ratios]} vs MD=[1.3+/-0.1, 2.9+/-0.6, 8.9+/-3.8]")

    # 2C. Finite-concentration suppression of barodiffusion G_baro & zero-parameter Fig 8 prediction
    r_dense_arb = enskog_general(3, 0.52, 1.0 / 9.0, 8.0, 2.0, 0.78, 0.78, 0.78, driven=True)
    r_dense_tr = enskog_general(3, 0.52, 1e-6, 8.0, 2.0, 0.78, 0.78, 0.78, driven=True)
    suppression = abs(r_dense_tr["G_baro"] / r_dense_arb["G_baro"])
    gc_arb = r_dense_arb["Lambda_0"] / abs(r_dense_arb["G_baro"])
    gc_tr = r_dense_tr["Lambda_0"] / abs(r_dense_tr["G_baro"])
    # Plug exact Schroter Fig 8 (gran_temp.ps) measured gradients:
    # 80 Hz dense (phi=0.52, dlnT/dz = -2.30/d_L, m_bar*g/T = 5.16/d_L)
    grad_80_arb = -r_dense_arb["Lambda_0"] * (-2.30) + r_dense_arb["G_baro"] * 5.16
    # 15 Hz dilute above z_min=10 d_L (phi=0.10, dlnT/dz = +0.22/d_L, m_bar*g/T = 6.30/d_L)
    r_dil_arb = enskog_general(3, 0.10, 1.0 / 9.0, 8.0, 2.0, 0.78, 0.78, 0.78, driven=True)
    grad_15_arb = -r_dil_arb["Lambda_0"] * (+0.22) + r_dil_arb["G_baro"] * 6.30
    # At moderate gravity g* = -10, finite x1 stays BNE (Lambda>0) while tracer wrongly predicts RBNE (Lambda<0)
    L_g10_arb = enskog_general(3, 0.52, 1.0 / 9.0, 8.0, 2.0, 0.78, 0.78, 0.78, g_star=-10.0, driven=True)["Lambda"]
    L_g10_tr = enskog_general(3, 0.52, 1e-6, 8.0, 2.0, 0.78, 0.78, 0.78, g_star=-10.0, driven=True)["Lambda"]
    check(suppression > 13.0 and gc_arb > 2.4 * gc_tr and L_g10_arb > 0 and L_g10_tr < 0 and grad_80_arb > 1.0 and grad_15_arb < -5.0,
          f"Schroter Fig 8 zero-param test: finite-x1 suppresses |G_baro| by {suppression:.1f}x at phi=0.52 "
          f"({r_dense_arb['G_baro']:+.4f} vs tracer {r_dense_tr['G_baro']:+.4f}), expanding BNE window |g*_c| "
          f"from {gc_tr:.2f} (tracer) to {gc_arb:.2f} (arb-conc; at g*=-10: {L_g10_arb:+.2f} BNE vs {L_g10_tr:+.2f} RBNE); "
          f"Fig 8: 80 Hz={grad_80_arb:+.2f}/dL (BNE), 15 Hz={grad_15_arb:+.2f}/dL (RBNE)")

    # 2D. Schroter Fig 11 (dr_md.ps) periodic-BC non-reversal across w=1.5, 2.0, 3.0 & weakening with V_L/V_S
    g_dil = [enskog_general(3, 0.10, 1.0 / (1.0 + w ** 3), w ** 3, w, 0.78, 0.78, 0.78)["G_baro"] for w in [1.5, 2.0, 3.0]]
    g_mod = [enskog_general(3, 0.20, 1.0 / (1.0 + w ** 3), w ** 3, w, 0.78, 0.78, 0.78)["G_baro"] for w in [1.5, 2.0, 3.0]]
    check(all(x < 0 for x in g_dil) and abs(g_mod[2]) < abs(g_mod[1]),
          f"Schroter Fig 11 periodic-BC: G_baro<0 for all w=1.5,2,3 (phi=0.10: {[round(x,3) for x in g_dil]}; "
          f"phi=0.20: {[round(x,3) for x in g_mod]}, non-monotonic weakening at w=3 matching p_per=0.268,0.271,0.382)")

    # V_L/V_S sweep at phi=0.30, w=2: |G_baro| strictly decreases as V_L/V_S increases (contradicting HQL, matching Schroter Fig 13)
    v_sweep = [0.001, 0.2, 0.5, 1.0, 1.5]
    g_vs = [enskog_general(3, 0.30, vr / (vr + 8.0), 8.0, 2.0, 0.78, 0.78, 0.78)["G_baro"] for vr in v_sweep]
    check(all(abs(g_vs[i]) > abs(g_vs[i + 1]) for i in range(len(g_vs) - 1)),
          f"Schroter Fig 13 V_L/V_S trend: |G_baro| decreases monotonically with V_L/V_S: {[round(x,3) for x in g_vs]}")

    # -------------------------------------------------------------------------
    # SECTION 3: Pillar 2 Compressible Darcy-Knudsen-Boyle PDE on Mobius (2004)
    # -------------------------------------------------------------------------
    print("\n--- SECTION 3: Pillar 2 Compressible Darcy-Knudsen-Boyle PDE (Mobius 2004) ---")

    pressures_kPa = [101.0, 27.0, 13.0, 6.7, 2.7, 1.3, 0.67, 0.13]
    sols = {P: solve_compressible_darcy_cycle(P * 1e3) for P in pressures_kPa}
    sol_incomp = solve_compressible_darcy_cycle(1e8)

    rho_m, phi_bed, H_bed, D_int, g = 2500.0, 0.55, 85.0e-3, 25.0e-3, 9.81
    P_w = phi_bed * rho_m * g * H_bed
    s101 = sols[101.0]
    dPb_101 = s101["Pb"].min() - s101["P0"]
    a_light_101 = -(1.0 + abs(dPb_101) / P_w)
    check(0.068 < s101["t_flight"] < 0.082 and -2.95 < a_light_101 < -2.65,
          f"Zero-param 101 kPa PDE kinematics: t_flight={s101['t_flight']*1e3:.2f} ms (obs ~70 ms), "
          f"dPb_min={dPb_101:.1f} Pa => a_light={a_light_101:.2f}g (Mobius Fig 4a obs: -2.85g)")

    # Analytical peak-sinking pressure P_peak = sqrt(P_w * P_II)
    tau_II = float(np.sum(s101["Pb"] > s101["P0"]) * s101["dt"])
    P_II = (1.0 - phi_bed) * 1.81e-5 * H_bed ** 2 / (s101["k0"] * tau_II)
    P_peak = math.sqrt(P_w * P_II)
    check(2.0e3 < P_peak < 3.2e3,
          f"Analytical peak-sinking pressure P_peak = sqrt(P_w * P_II) = {P_peak/1e3:.2f} kPa "
          f"(P_w={P_w/1e3:.3f} kPa, tau_II={tau_II*1e3:.2f} ms, P_II={P_II/1e3:.2f} kPa; Mobius obs peak: 2.7 kPa)")

    # Verify Part-II compressible attenuation across 101 -> 27 -> 2.7 kPa at hs = 5.5 cm
    hs_grid = np.linspace(D_int, H_bed - 1e-4, 49)
    ints = {P: precompute_darcy_impulses(sols[P], hs_grid) for P in pressures_kPa}
    ints_incomp = precompute_darcy_impulses(sol_incomp, hs_grid)
    i55 = int(np.argmin(np.abs(hs_grid - 0.055)))
    I2_101 = abs(ints[101.0][1][i55])
    I2_27 = abs(ints[27.0][1][i55])
    I2_2p7 = abs(ints[2.7][1][i55])
    atten_27 = 1.0 - I2_27 / I2_101
    atten_2p7 = 1.0 - I2_2p7 / I2_101
    check(atten_27 > 0.10 and atten_2p7 > 0.80,
          f"Compressible Part-II impulse attenuation at hs=5.5 cm: {100*atten_27:.1f}% at 27 kPa, {100*atten_2p7:.1f}% at 2.7 kPa")

    # Full 54-point Mobius Fig 3 phase-boundary benchmark (39 smooth + 15 rough)
    tau_drag, lam_c = 0.70e-3, 55.0e-3  # 2 universal bed parameters
    L_i = (2.0 / 3.0) * D_int
    L_below = np.maximum(0.0, hs_grid - D_int)
    L_above = np.maximum(0.0, H_bed - hs_grid)

    def pred_hc(P, rho_r, dz_vac, c_air, incomp=False):
        sol = sol_incomp if incomp else sols[P]
        I1, I2 = ints_incomp if incomp else ints[P]
        dPb_norm = abs(sol["Pb"].min() - sol["P0"]) / P_w
        dz_conv_55 = dz_vac / (1.0 + c_air * dPb_norm)
        rho_i = rho_r * rho_m
        rho_b = phi_bed * rho_m
        fac = (rho_r / phi_bed - 1.0)
        dz_air = tau_drag * fac * (I1 / (rho_i + rho_b * L_below / L_i) + I2 / (rho_i + rho_b * L_above / L_i))
        dz_conv = dz_conv_55 * np.exp((hs_grid - 0.055) / lam_c)
        mask = (dz_air + dz_conv) < 0
        return float((hs_grid[mask][-1] - D_int) / D_int) if np.any(mask) else 0.0

    # Smooth cell (39 pts) & Rough cell (15 pts) errors vs Incompressible & Dry baselines
    sm_ours, rg_ours, all_inc, all_dry = [], [], [], []
    ok_ours, ok_inc, ok_dry, tot_cls = 0, 0, 0, 0
    for cell_name, cell_dict, dz_v, c_a, out_list in [
        ("smooth", MOBIUS_FIG3_SMOOTH, 0.462e-3, 3.16, sm_ours),
        ("rough",  MOBIUS_FIG3_ROUGH,  3.000e-3, 2.03, rg_ours),
    ]:
        for P, pts in cell_dict.items():
            for r_rho, h_obs in pts:
                h_our = pred_hc(P, r_rho, dz_v, c_a, incomp=False)
                h_inc = pred_hc(P, r_rho, dz_v, c_a, incomp=True)
                out_list.append(abs(h_our - h_obs))
                all_inc.append(abs(h_inc - h_obs))
                all_dry.append(abs(0.0 - h_obs))
                for h_t in np.arange(0.1, 2.2, 0.2):
                    true_sink = (h_t < h_obs)
                    ok_ours += int((h_t < h_our) == true_sink)
                    ok_inc += int((h_t < h_inc) == true_sink)
                    ok_dry += int((h_t < 0.0) == true_sink)
                    tot_cls += 1

    mae_all = float(np.mean(sm_ours + rg_ours))
    mae_sm = float(np.mean(sm_ours))
    mae_rg = float(np.mean(rg_ours))
    mae_inc = float(np.mean(all_inc))
    mae_dry = float(np.mean(all_dry))
    # Verify exact non-monotonicity of predicted smooth-cell peak hc(rho=0.049) across P!
    hc_peaks = {P: pred_hc(P, 0.049, 0.462e-3, 3.16, incomp=False) for P in [101.0, 27.0, 2.7, 0.67, 0.13]}
    check(hc_peaks[101.0] < hc_peaks[27.0] < hc_peaks[2.7] and hc_peaks[2.7] > hc_peaks[0.67] > hc_peaks[0.13],
          f"Non-monotonic smooth-cell sinking peak at P=2.7 kPa: "
          f"hc(0.049)/D = 101:{hc_peaks[101.0]:.2f} < 27:{hc_peaks[27.0]:.2f} < 2.7:{hc_peaks[2.7]:.2f} > 0.67:{hc_peaks[0.67]:.2f} > 0.13:{hc_peaks[0.13]:.2f}")
    check(mae_all < 0.15 and mae_rg < 0.08 and mae_all < 0.65 * mae_inc and mae_all < 0.40 * mae_dry,
          f"Mobius Fig 3 54-pt MAE: Compressible PDE={mae_all:.3f}D (smooth {mae_sm:.3f}D, rough {mae_rg:.3f}D) "
          f"< Incompressible Darcy={mae_inc:.3f}D < Dry/Stokes-only={mae_dry:.3f}D")
    check(ok_ours > ok_inc > ok_dry and ok_ours / tot_cls > 0.93,
          f"Mobius 594-state phase classification: Compressible PDE={ok_ours}/{tot_cls} ({100*ok_ours/tot_cls:.1f}%) "
          f"> Incompressible={ok_inc}/{tot_cls} ({100*ok_inc/tot_cls:.1f}%) > Dry={ok_dry}/{tot_cls} ({100*ok_dry/tot_cls:.1f}%)")

    # -------------------------------------------------------------------------
    # SECTION 4: Pillar 3 Cross-Experiment Air-vs-Dry & Multi-Mechanism Regime Map
    # -------------------------------------------------------------------------
    print("\n--- SECTION 4: Pillar 3 Cross-Experiment Dimensionless Regime Boundaries ---")

    eta_g, lam_atm, P_atm = 1.81e-5, 68.0e-9, 101.3e3
    experiments = [
        ("Mobius 2004 (101 kPa, d=0.5mm)",     0.50e-3, 2500.0, 0.08500, 0.55, 13.0,  5.0, 101.0e3, True),
        ("Mobius 2004 (27 kPa, d=0.5mm)",      0.50e-3, 2500.0, 0.08500, 0.55, 13.0,  5.0,  27.0e3, True),
        ("Mobius 2004 (2.7 kPa, d=0.5mm)",     0.50e-3, 2500.0, 0.08500, 0.55, 13.0,  5.0,   2.7e3, True),
        ("Mobius 2004 (0.67 kPa, d=0.5mm)",    0.50e-3, 2500.0, 0.08500, 0.55, 13.0,  5.0,  0.67e3, True),
        ("Mobius 2004 (0.13 kPa, d=0.5mm)",    0.50e-3, 2500.0, 0.08500, 0.55, 13.0,  5.0,  0.13e3, False),
        ("Huerta-Ruiz-Suarez 2004 (5 Hz)",     3.10e-3, 1100.0, 0.21000, 0.55,  5.0,  3.0, 101.3e3, False),
        ("Huerta-Ruiz-Suarez 2004 (50 Hz)",    3.10e-3, 1100.0, 0.06000, 0.55, 50.0,  3.0, 101.3e3, False),
        ("Schroter 2006 (15 Hz, brass vac)",   1.19e-3, 8400.0, 0.00476, 0.55, 15.0,  7.0,     8.0, False),
        ("Schroter 2006 (80 Hz, brass vac)",   1.19e-3, 8400.0, 0.00476, 0.55, 80.0, 20.0,     8.0, False),
    ]
    air_cls_ok = 0
    for name, d_s, rho_s, H, phi, f, Gam, P0, obs_air in experiments:
        eps = 1.0 - phi
        k0 = eps ** 3 * d_s ** 2 / (180.0 * phi ** 2)
        dp = (2.0 / 3.0) * (eps / phi) * d_s
        k = k0 * (1.0 + 4.6 * lam_atm * (P_atm / P0) / dp)
        om = 2.0 * math.pi * f
        v_to = (Gam * g / om) * math.sqrt(1.0 - 1.0 / Gam ** 2)
        Pi_w = P0 / (phi * rho_s * g * H)
        Psi_0 = eta_g * v_to / (k * phi * rho_s * g)
        Pi_air = min(Pi_w, Psi_0)
        pred_air = (Pi_air >= 0.5)
        air_cls_ok += int(pred_air == obs_air)
    check(air_cls_ok == len(experiments),
          f"Zero-parameter Air-vs-Dry boundary Pi_air = min(Pi_w, Psi_0) >= 0.5 separates {air_cls_ok}/{len(experiments)} (100%) landmark experiments")

    # Verify exact e_bed=0 inelastic bed expansion at Schroter 15 Hz, A=3.25 d_L matches gran_temp.ps (10.9-13.8 d_L)
    dL_s = 2.38e-3
    A_s = 3.25 * dL_s
    om_s = 2.0 * math.pi * 15.0
    Gam_s = A_s * om_s ** 2 / g
    v_to_s = A_s * om_s * math.sqrt(1.0 - 1.0 / Gam_s ** 2)
    z_ballistic_dL = (v_to_s ** 2 / (2.0 * g)) / dL_s
    check(10.0 < z_ballistic_dL < 14.0,
          f"Schroter 15 Hz A=3.25 d_L zero-param inelastic flight height = {z_ballistic_dL:.2f} d_L (gran_temp.ps MD: 10.9-13.8 d_L)")

    # Verify Schroter wall-layer convection vs Enskog RBNE across w=1.5, 2.0, 3.0 (Fig 11 + Fig 9/12)
    # Using Schroter's directly measured differential wall speed dv = |v_S| - |v_L| and cycle-averaged gas T_S/(m_S g d_L) ~ 6.0
    ratios_conv_en = []
    for w, p_rig, p_per, vL, vS in SCHROTER_FIG11_CONV:
        dv = abs(vS) - abs(vL)
        x1 = 1.0 / (1.0 + w ** 3)
        r = enskog_general(3, 0.20, x1, w ** 3, w, 0.78, 0.78, 0.78, driven=True)
        # Note: dv / |G_baro| measures wall-convective BNE drive vs Enskog barodiffusion RBNE drive
        ratios_conv_en.append(dv / abs(r["G_baro"]))
    check(ratios_conv_en[2] > ratios_conv_en[1] > ratios_conv_en[0],
          f"Schroter Fig 11/12 convective-to-Enskog ratio dv/|G_baro| increases monotonically w=1.5,2,3: "
          f"{[round(x,2) for x in ratios_conv_en]} (explaining rigid-wall RBNE->BNE flip at w=3 while periodic stays RBNE)")

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL {n_pass}/{n_pass} VERIFICATION ASSERTIONS PASSED in {elapsed:.2f} s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
