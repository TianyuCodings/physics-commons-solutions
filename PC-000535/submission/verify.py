#!/usr/bin/env python3
"""
Standalone verification script for PC-000535 (Revision 3):
Predicting Size Segregation in Vertically Vibrated Granular Mixtures.

Reproduces all analytical identities, closed-form drag-partition closures,
wide-range kappa_1 stress tests, polydisperse LBM drag-closure benchmarks
(HVK 2005, BHK 2007, YS 2009 / GGG 2023), Gomez Gonzalez & Garzo (2023)
Eq. (100) comparisons (against both undriven Fig. 14 and stochastically driven
dry Garzo), PDE convergence/mass-conservation/local-k audits, independent
Mobius Fig. 2 endpoint derivations, full intermediate-pressure Fig. 2 curve
validation + all-Fig.-2-fitted calibration sensitivity on Fig. 3, internal
ablations, and benchmarks against vector-extracted experimental/MD datasets from:
  1. Garzo (EPL 2006; PRE 2008, arXiv:0803.2588; EPJE 2009, arXiv:0902.2670;
     NJP 2011, arXiv:1012.4274; Garzo & Vega Reyes PRE 2012, arXiv:1202.1933)
  2. Gomez Gonzalez & Garzo (PRE 2022, arXiv:2209.10869; Phys. Fluids 35,
     083318, 2023, arXiv:2306.11384)
  3. Tang, Peters, Kuipers, Kriebitzsch & van der Hoef (AIChE J. 61, 688, 2015)
     and Knight (Imperial College London PhD thesis, 2019, doi:10.25560/67823)
     for HVK (2005) and BHK (2007) polydisperse low-Re drag closures
  4. Brey, Ruiz-Montero & Moreno (PRL 2005, arXiv:cond-mat/0507206)
  5. Hong, Quinn & Luding (PRL 2001, arXiv:cond-mat/0010459, figs. 4a & 4b)
  6. Schroter, Ulrich, Kreft, Swift & Swinney (PRE 2006, arXiv:cond-mat/0601179,
     Table II and figs. 7, 8, 9, 11, 12, 13)
  7. Mobius et al. (PRL 2004, arXiv:cond-mat/0405328, figs. 2, 3, 4;
     PRE 2005, arXiv:cond-mat/0502622, figs. 7, 8, 9, 13, 14)
  8. Huerta & Ruiz-Suarez (PRL 2004, arXiv:cond-mat/0402256)

Dependencies: Python 3 stdlib + numpy + scipy only. No network or external files.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq
from scipy.linalg import solve_banded


# =============================================================================
# PILLAR 1: Arbitrary-Concentration Dense Inelastic Enskog Theory with Gravity
#           and Momentum-Conserving Darcy-Archimedes Gas Pressure Gradient
# =============================================================================

def B_d(d):
    """Volume prefactor: phi_i = B_d * n_i * sigma_i^d (pi/4 in 2D, pi/6 in 3D)."""
    return math.pi ** (d / 2.0) / (2.0 ** (d - 1) * d * math.gamma(d / 2.0))


def kappa_pair_aj_stokes(d, phi, x1, omega):
    """
    Exact Anderson-Jackson undisturbed-buoyancy + Stokes-drag partition (0 < phi < 1):
      F_{gas,i} = -V_i dP_g/dz + beta_i u_s,  beta_i / V_i proportional to sigma_i^{-2}
      => kappa_1 = 1 + (1 - phi) / (phi_1 + phi_2 * omega^2),
         kappa_2 = 1 + (1 - phi) * omega^2 / (phi_1 + phi_2 * omega^2).
    Computing both directly avoids catastrophic cancellation as phi_2 -> 0.
    Satisfies phi_1*kappa_1 + phi_2*kappa_2 = 1 identically, reduces to 1/phi for
    identical species (omega = 1), and approaches 1 for an isolated large intruder
    only when omega >> sqrt((1 - phi) / phi).
    """
    if not (0.0 < phi < 1.0):
        raise ValueError("Anderson-Jackson Stokes-Darcy closure requires 0 < phi < 1.")
    x2 = 1.0 - x1
    denom_vol = x1 * (omega ** d) + x2
    phi1 = phi * (x1 * (omega ** d)) / denom_vol
    phi2 = phi * x2 / denom_vol
    denom_drag = phi1 + phi2 * (omega ** 2)
    k1 = 1.0 + (1.0 - phi) / denom_drag
    k2 = 1.0 + (1.0 - phi) * (omega ** 2) / denom_drag
    return k1, k2


def kappa1_aj_stokes(d, phi, x1, omega):
    """Return kappa_1 for the Anderson-Jackson Stokes-Darcy closure."""
    return kappa_pair_aj_stokes(d, phi, x1, omega)[0]


def kappa_pair_brinkman(phi, x1, omega):
    """
    Exact 3D self-consistent multicomponent Brinkman closure (0 < phi < 2/3):
      F_i = 6*pi*eta*R_i*(1 + R_i/sqrt(k) + R_i^2/(3*k))*u_s
          = -V_i * [3/2 + (9/2)*(u/omega_i) + (9/2)*(u/omega_i)^2] * dP_g/dz,
    where u = 2*sqrt(k)/sigma_2 solves exact momentum conservation
      sum_i phi_i * kappa_i = 1  =>  A_2*u^2 + A_1*u - (2 - 3*phi)/9 = 0.
    Uses the cancellation-free positive root and direct kappa_2 formula.
    Satisfies phi_1*kappa_1 + phi_2*kappa_2 = 1 identically, reduces to 1/phi for
    identical species (omega = 1), approaches 3/2 (Laplace impermeable-sphere dipole)
    as phi_1 -> 0 only in the Darcy-continuum limit R_1 >> sqrt(k_2) (omega >> 3*u_2(phi)),
    and matches kappa1_aj_stokes to O(sqrt(phi)) as phi -> 0.
    """
    if not (0.0 < phi < 2.0 / 3.0):
        raise ValueError("3D self-consistent Brinkman closure requires 0 < phi < 2/3.")
    x2 = 1.0 - x1
    denom_vol = x1 * (omega ** 3) + x2
    phi1 = phi * (x1 * (omega ** 3)) / denom_vol
    phi2 = phi * x2 / denom_vol
    A1 = phi1 / omega + phi2
    A2 = phi1 / (omega ** 2) + phi2
    disc = math.sqrt(A1 ** 2 + (4.0 / 9.0) * A2 * (2.0 - 3.0 * phi))
    u = (2.0 / 9.0) * (2.0 - 3.0 * phi) / (A1 + disc)
    k1 = 1.5 + 4.5 * (u / omega) + 4.5 * (u / omega) ** 2
    k2 = 1.5 + 4.5 * u + 4.5 * u ** 2
    return k1, k2, u


def kappa1_brinkman(phi, x1, omega):
    """Return kappa_1 for the 3D self-consistent multicomponent Brinkman closure."""
    return kappa_pair_brinkman(phi, x1, omega)[0]


def kappa_pair_hvk05(phi, x1, omega):
    """
    van der Hoef, Beetstra & Kuipers (JFM 2005) 2-term Sauter polydisperse drag
    partition (also used in Gomez Gonzalez & Garzo PRE 2022 Eq. 2.5):
      F_{g->s,i} / F_{g->s}^mono = (1 - phi)*y_i + phi*y_i^2,
    where y_i = sigma_i / <sigma>_Sauter and <sigma>_Sauter^{-1} = sum_j (phi_j/phi)/sigma_j.
    Corresponds to frictional drag weight f_i^drag ~ 1/y_i ~ 1/sigma_i in Eq. (1b),
    yielding kappa_i = 1 + (1 - phi)/(phi * y_i). Satisfies phi_1*kappa_1 + phi_2*kappa_2 = 1
    and identical-species invariance kappa_i = 1/phi identically WITHOUT renormalization.
    """
    if not (0.0 < phi < 1.0):
        raise ValueError("HVK05 closure requires 0 < phi < 1.")
    x2 = 1.0 - x1
    denom_vol = x1 * (omega ** 3) + x2
    phi1 = phi * (x1 * (omega ** 3)) / denom_vol
    phi2 = phi * x2 / denom_vol
    inv_d_saut = (phi1 / omega + phi2) / phi
    y1 = omega * inv_d_saut
    y2 = inv_d_saut
    k1 = 1.0 + (1.0 - phi) / (phi * y1)
    k2 = 1.0 + (1.0 - phi) / (phi * y2)
    return k1, k2


def kappa_pair_bhk07(phi, x1, omega, renormalize=True):
    """
    Beetstra, van der Hoef & Kuipers (AIChE J. 2007) 3-term LBM polydisperse
    drag partition (verified via Tang et al. AIChE J. 2015 Eqs. 1-3, 6 and
    Knight 2019 Imperial PhD thesis doi:10.25560/67823 Eqs. 2.27-2.29):
      F_{g->s,i} / F_{g->s}^mono = (1 - phi)*y_i + phi*y_i^2 + 0.064*(1 - phi)*y_i^3,
    corresponding to frictional drag weight f_i^drag ~ 1/y_i + 0.064*y_i.
    When renormalize=True (via Eq. 1b), enforces exact phi_1*kappa_1 + phi_2*kappa_2 = 1
    and identical-species invariance kappa_i = 1/phi at omega = 1.
    When renormalize=False, returns the raw un-renormalized total-force partition
    1 + ((1 - phi)/phi)*(1/y_i + 0.064*y_i), which breaks mixture momentum balance by
    +0.064*(1 - phi)*<y>_V even at omega = 1.
    """
    if not (0.0 < phi < 1.0):
        raise ValueError("BHK07 closure requires 0 < phi < 1.")
    x2 = 1.0 - x1
    denom_vol = x1 * (omega ** 3) + x2
    phi1 = phi * (x1 * (omega ** 3)) / denom_vol
    phi2 = phi * x2 / denom_vol
    inv_d_saut = (phi1 / omega + phi2) / phi
    y1 = omega * inv_d_saut
    y2 = inv_d_saut
    f1 = 1.0 / y1 + 0.064 * y1
    f2 = 1.0 / y2 + 0.064 * y2
    if renormalize:
        z_norm = (phi1 / phi) * f1 + (phi2 / phi) * f2
        k1 = 1.0 + ((1.0 - phi) / phi) * (f1 / z_norm)
        k2 = 1.0 + ((1.0 - phi) / phi) * (f2 / z_norm)
    else:
        k1 = 1.0 + ((1.0 - phi) / phi) * f1
        k2 = 1.0 + ((1.0 - phi) / phi) * f2
    return k1, k2


def kappa1_ys09_tracer(phi, omega):
    """
    Yin & Sundaresan (2009) / Gomez Gonzalez & Garzo (Phys. Fluids 2023 Eqs. 2.10,
    2.21-2.22) low-Re LBM tracer (x1 -> 0) drag correlation mapped into Eq. (1b):
      R(phi) = 10*phi/(1-phi) + (1-phi)^3*(1 + 1.5*sqrt(phi)),
      R_0(phi, omega) = 1 + (R - 1)*[a(phi)*omega + (1 - a(phi))*omega^2],
      a(phi) = 1 - 2.660*phi + 9.096*phi^2 - 11.338*phi^3,
      kappa_1 = 1 + ((1 - phi)/phi) * R_0(phi, omega) / (omega^2 * R(phi)).
    Valid for moderate volume fraction phi in [0.10, 0.40] and omega in [1, 4].
    """
    R = 10.0 * phi / (1.0 - phi) + (1.0 - phi) ** 3 * (1.0 + 1.5 * math.sqrt(phi))
    a_phi = 1.0 - 2.660 * phi + 9.096 * (phi ** 2) - 11.338 * (phi ** 3)
    R0 = 1.0 + (R - 1.0) * (a_phi * omega + (1.0 - a_phi) * (omega ** 2))
    return 1.0 + ((1.0 - phi) / phi) * (R0 / ((omega ** 2) * R))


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
                   kappa1=None, drag_closure="stokes", driven=True):
    """
    First-Sonine arbitrary-concentration dense inelastic Enskog thermal diffusion factor
    Lambda(d, phi, x1, M, omega, alpha_ij, g*, Pi_g*, kappa1) and non-singular susceptibilities:
      d/dz ln(n1/n2) = -Lambda_0 * d(ln T)/dz + G_baro * (rho*g + dP_g/dz)/(n*T) + F_gas * (dP_g/dz)/(n*T),
      Lambda = Lambda_0 - G_baro * (g* + Pi_g*) - F_gas * Pi_g*.

    When kappa1 is None (default), evaluates a momentum-conserving closure:
      - drag_closure="stokes"   : Anderson-Jackson Stokes-Darcy partition (all d, 0 < phi < 1)
      - drag_closure="brinkman" : 3D self-consistent multicomponent Brinkman closure (0 < phi < 2/3)
    Both identically satisfy kappa1(omega=1) = 1/phi, ensuring Lambda = 0 for identical species.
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
    if kappa1 is None:
        if drag_closure == "stokes":
            kappa1, kappa2 = kappa_pair_aj_stokes(d, phi, x1, omega)
        elif drag_closure == "brinkman":
            if d != 3:
                raise ValueError("Brinkman closure is defined for d=3.")
            kappa1, kappa2, _ = kappa_pair_brinkman(phi, x1, omega)
        elif drag_closure == "hvk05":
            if d != 3:
                raise ValueError("HVK05 closure is defined for d=3.")
            kappa1, kappa2 = kappa_pair_hvk05(phi, x1, omega)
        elif drag_closure == "bhk07":
            if d != 3:
                raise ValueError("BHK07 closure is defined for d=3.")
            kappa1, kappa2 = kappa_pair_bhk07(phi, x1, omega, renormalize=True)
        else:
            raise ValueError(f"Unknown drag_closure: {drag_closure}")
    else:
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
        "kappa1": kappa1, "kappa2": kappa2,
    }


def garzo_tracer_exact(d, phi, M, omega, alpha, g_star):
    """Exact Garzo & Vega Reyes (PRE 2012 Eqs. 7, 11-14) first-Sonine driven tracer Lambda
    (generalizing Garzo PRE 2008 Eq. 4 by including the phi*d(gamma)/d(phi) term in D*[1])."""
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


def jenkins_yoon_tracer(d, phi, M, omega):
    """Jenkins & Yoon (PRL 2002) elastic isothermal tracer boundary (Garzo PRE 2008 Eq. 12 / EPJE 2009 Eq. 41).
    Returns positive for BNE (large rises), negative for RBNE (large sinks)."""
    _, chi, chi0 = chi_ij(d, phi, 0.0, omega)
    return (1.0 + 0.5 * ((1.0 + omega) ** d) * chi0 * phi) / (1.0 + (2 ** (d - 1)) * chi * phi) - M


def ggg2023_lambda(phi, M, omega, alpha, alpha0, Tex_star, g_star, d=3):
    """
    Exact first-Sonine thermal diffusion factor Lambda of Gomez Gonzalez & Garzo
    (Phys. Fluids 35, 083318, 2023, arXiv:2306.11384v3), published PDF sequential
    Eqs. (12), (21)-(22), (34)-(35), (40)-(42), (100), (B9), (B21), (B23), (C1), (D3)-(D4).
    Applies to a tracer in a moderately dense granular suspension with Stokes drag +
    Langevin bath and vertical gravity, with zero macroscopic dP_g/dz and no convection.
    """
    assert d == 3, "R(phi) and R0(phi) in GGG2023 Eqs. (12), (34)-(35) are for d=3."

    def R_fn(p):
        return 10.0 * p / (1.0 - p) + (1.0 - p) ** 3 * (1.0 + 1.5 * math.sqrt(p))

    def R0_fn(p):
        a = 1.0 - 2.660 * p + 9.096 * p ** 2 - 11.338 * p ** 3
        return 1.0 + (R_fn(p) - 1.0) * (a * omega + (1.0 - a) * omega ** 2)

    def solve_theta_tau0(p):
        _, chi_g, chi_0 = chi_ij(3, p, 0.0, omega)
        R = R_fn(p)
        R0 = R0_fn(p)
        pref_z = math.sqrt(2.0) * math.pi ** ((d - 1) / 2.0) / (d * math.gamma(d / 2.0))
        zeta_s = pref_z * chi_g * (1.0 - alpha ** 2)
        lam = (math.sqrt(2.0) * math.pi ** (d / 2.0) / (2.0 ** d * d * math.gamma(d / 2.0) * p)) * (R / math.sqrt(Tex_star))
        lam0 = (omega / M) * (R0 / R) * lam
        if abs(alpha - 1.0) < 1e-13:
            theta = 1.0
        else:
            theta = brentq(lambda th: 2.0 * lam * th ** (-0.5) * (th ** (-1.0) - 1.0) - zeta_s, 1e-12, 1.0, xtol=1e-14)
        M_g = 1.0 / (1.0 + M)
        sbar = 0.5 * (1.0 + omega)
        pref_z0 = 4.0 * math.pi ** ((d - 1) / 2.0) / (d * math.gamma(d / 2.0))

        def zeta0_s_fn(tau0):
            beta = M / tau0
            return pref_z0 * chi_0 * M_g * sbar ** (d - 1) * math.sqrt((1.0 + beta) / beta) * (1.0 + alpha0) * (
                1.0 - 0.5 * M_g * (1.0 + beta) * (1.0 + alpha0)
            )

        if abs(alpha - 1.0) < 1e-13 and abs(alpha0 - 1.0) < 1e-13:
            tau0 = 1.0
        else:
            tau0 = brentq(lambda t0: 2.0 * lam0 * theta ** (-0.5) * (theta ** (-1.0) - t0) - zeta0_s_fn(t0) * t0,
                          1e-6, max(50.0, 20.0 * M / theta), xtol=1e-14)
        return theta, tau0, zeta_s, zeta0_s_fn(tau0), lam, lam0, chi_g, chi_0, R, R0

    theta, tau0, zeta_s, zeta0_s, lam, lam0, chi_g, chi_0, R, R0 = solve_theta_tau0(phi)
    gamma_s = lam * theta ** (-0.5)
    gamma0_s = lam0 * theta ** (-0.5)
    beta = M / tau0
    M_g, M0 = 1.0 / (1.0 + M), M / (1.0 + M)
    sbar = 0.5 * (1.0 + omega)

    pref_z0 = 4.0 * math.pi ** ((d - 1) / 2.0) / (d * math.gamma(d / 2.0))

    def z0_of_beta(b):
        return pref_z0 * chi_0 * M_g * sbar ** (d - 1) * math.sqrt((1.0 + b) / b) * (1.0 + alpha0) * (
            1.0 - 0.5 * M_g * (1.0 + b) * (1.0 + alpha0)
        )

    hb = 1e-7 * beta
    dz0_db = (z0_of_beta(beta + hb) - z0_of_beta(beta - hb)) / (2.0 * hb)
    Delta_th0 = (
        gamma0_s * theta ** (-1.0) * (3.0 * theta ** (-1.0) - tau0)
        - gamma_s * tau0 * theta ** (-1.0) * (3.0 * theta ** (-1.0) - 1.0)
    ) / (gamma_s * (3.0 * theta ** (-1.0) - 1.0) - 2.0 * gamma0_s - zeta0_s + beta * dz0_db)

    hp = 1e-6 * phi
    _, _, _, _, lam_p, lam0_p, chig_p, chi0_p, R_p, _ = solve_theta_tau0(phi + hp)
    _, _, _, _, lam_m, lam0_m, chig_m, chi0_m, R_m, _ = solve_theta_tau0(phi - hp)
    dlnchig = (math.log(chig_p) - math.log(chig_m)) / (2.0 * hp)
    dlnchi0 = (math.log(chi0_p) - math.log(chi0_m)) / (2.0 * hp)
    dlnR = (math.log(R_p) - math.log(R_m)) / (2.0 * hp)
    dlam = (lam_p - lam_m) / (2.0 * hp)
    dlam0 = (lam0_p - lam0_m) / (2.0 * hp)
    Delta_phi0 = (
        (zeta_s * dlnchig - 2.0 * dlam * theta ** (-0.5) * (theta ** (-1.0) - 1.0)) * (theta * Delta_th0 + tau0)
        + 2.0 * dlam0 * theta ** (-0.5) * (theta ** (-1.0) - tau0)
        - tau0 * zeta0_s * dlnchi0
    ) / (2.0 * gamma0_s + zeta0_s - beta * dz0_db)

    nu1_s = (2.0 * math.pi ** ((d - 1) / 2.0) / (d * math.gamma(d / 2.0))) * sbar ** (d - 1) * chi_0 * M_g * (1.0 + alpha0) * math.sqrt((1.0 + beta) / beta)
    p_star = 1.0 + 2.0 ** (d - 2) * chi_g * phi * (1.0 + alpha)
    pp = 1.0 + 2.0 ** (d - 2) * chig_p * (phi + hp) * (1.0 + alpha)
    pm = 1.0 + 2.0 ** (d - 2) * chig_m * (phi - hp) * (1.0 + alpha)
    xi = p_star + phi * (pp - pm) / (2.0 * hp)
    Bd = B_d(d)
    dmu0_dphi = (mu1_over_T(d, 1e-12, (phi + hp) / Bd, omega) - mu1_over_T(d, 1e-12, (phi - hp) / Bd, omega)) / (2.0 * hp)

    DT_s = -(nu1_s - 2.0 * gamma_s * theta ** (-1.0) - 0.5 * zeta_s + gamma0_s) ** (-1.0) * (
        M * p_star - tau0 - theta * Delta_th0 - 2.0 ** (d - 1) * sbar ** d * chi_0 * M0 * phi * (1.0 + alpha0)
    )
    D0_s = tau0 / (nu1_s + gamma0_s)
    D_s = (nu1_s + gamma0_s) ** (-1.0) * (
        (zeta_s * (1.0 + phi * dlnchig) - 2.0 * (theta ** (-1.0) - 1.0) * gamma_s * phi * dlnR) * DT_s
        + phi * Delta_phi0 - M * xi
        + 0.5 * M0 * phi * (1.0 + alpha0) * ((1.0 + beta) / beta) * dmu0_dphi
    )
    Lam = (xi * DT_s - (D0_s + D_s) * (g_star + p_star)) / (xi * D0_s)
    return {"Lambda": Lam, "tau0": tau0, "theta": theta}


# =============================================================================
# PILLAR 2: Coupled 1D Compressible Darcy-Knudsen-Boyle Air-Pumping PDE Solver
# =============================================================================

def solve_compressible_darcy_cycle(P0, d_grain=0.5e-3, rho_m=2500.0, H_bed=85.0e-3,
                                   phi=0.55, f_vib=13.0, Gamma=5.0,
                                   eta_g=1.81e-5, lam_atm=68.0e-9, P_atm=101.3e3,
                                   Nz=40, dt=5e-5, z_dead=0.5e-3,
                                   local_k=False, c_klink=4.6):
    """
    Solve the coupled 1D nonlinear isothermal compressible Darcy-Klinkenberg PDE
      dP_g/dt = [k/(eps*eta_g)] d/dz (P_g dP_g/dz)   on z in (0, H_bed)
    coupled to bottom-gap Boyle mass conservation at z=0, P_g(H_bed, t)=P0,
    and free-flight bed dynamics phi*rho_m*H*z'' = -phi*rho_m*g*H + (P_b - P0).
    Tracks exact discrete gas mass balance (column + bottom gap vs top boundary flux).
    """
    g = 9.81
    omega = 2.0 * math.pi * f_vib
    A_vib = Gamma * g / omega ** 2
    eps = 1.0 - phi
    k0 = (eps ** 3 * d_grain ** 2) / (180.0 * phi ** 2)
    d_pore = (2.0 / 3.0) * (eps / phi) * d_grain
    b_k = c_klink * lam_atm * P_atm / d_pore
    k = k0 * (1.0 + b_k / P0)
    P_w = phi * rho_m * g * H_bed

    t0 = math.asin(1.0 / Gamma) / omega
    T_tap = 2.0 * math.pi / omega
    dz = H_bed / Nz
    z_grid = np.linspace(0.0, H_bed, Nz + 1)
    P = np.full(Nz + 1, P0, dtype=float)
    z_bed = A_vib * math.sin(omega * t0)
    v_bed = A_vib * omega * math.cos(omega * t0)

    G_hist, Pb_hist, zgap_hist = [], [], []
    ab = np.zeros((3, Nz))
    rhs = np.zeros(Nz)
    max_steps = int(0.22 / dt)
    t_land = 0.22

    # Discrete mass inventory M = P[0]*(z_gap + z_dead + 0.5*eps*dz) + eps*dz*sum(P[1:Nz])
    M_init = P0 * (z_dead + 0.5 * eps * dz) + eps * dz * np.sum(P[1:Nz])
    top_flux_cum = 0.0
    max_mass_err = 0.0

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
        P_b05 = 0.5 * (P[0] + P[1])
        k_b05 = k0 * (1.0 + b_k / P_b05) if local_k else k
        flux_c = (k_b05 / eta_g) * P_b05 / dz
        ab[1, 0] = V_new / dt + flux_c
        ab[0, 1] = -flux_c
        rhs[0] = P[0] * V_old / dt

        P_mid_r = 0.5 * (P[1:Nz] + P[2:Nz + 1])
        P_mid_l = 0.5 * (P[1:Nz] + P[0:Nz - 1])
        k_r = k0 * (1.0 + b_k / P_mid_r) if local_k else k
        k_l = k0 * (1.0 + b_k / P_mid_l) if local_k else k
        Dp_r = (k_r / (eps * eta_g)) * P_mid_r / dz ** 2
        Dp_l = (k_l / (eps * eta_g)) * P_mid_l / dz ** 2
        ab[2, :Nz - 1] = -Dp_l
        ab[1, 1:Nz] = 1.0 / dt + Dp_r + Dp_l
        ab[0, 2:Nz] = -Dp_r[:-1]
        rhs[1:Nz] = P[1:Nz] / dt
        rhs[Nz - 1] += Dp_r[-1] * P0

        P_sol = solve_banded((1, 1), ab, rhs, overwrite_ab=False, overwrite_b=False, check_finite=False)
        P[:Nz] = np.maximum(P_sol, 1e-3 * P0)
        P[Nz] = P0
        z_bed, v_bed = z_bed_new, v_bed_new

        # Track top-boundary inflow flux = (k_top/eta_g)*P_mid_top*(P0 - P[Nz-1])/dz * dt
        top_flux_cum += float(eps * dz * Dp_r[-1] * (P0 - P[Nz - 1]) * dt)
        M_now = P[0] * V_new + eps * dz * float(np.sum(P[1:Nz]))
        max_mass_err = max(max_mass_err, abs(M_now - (M_init + top_flux_cum)) / M_init)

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
        "mass_rel_err": max_mass_err,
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

# 1. Hong, Quinn & Luding (PRL 86, 3423, 2001, arXiv:cond-mat/0010459, fig4a.eps & fig4b.eps)
# Coordinates: (m_A/m_B, d_A/d_B), equal layer thickness mu_A = mu_B => x1 = 1/(1 + w^(d-1))
HQL_2D_BNE = [(1.0, 1.1), (1.0, 1.2), (1.0, 1.3), (1.0, 1.5), (1.0, 2.0),
              (1.0, 4.0), (1.5, 2.0), (2.0, 2.5), (2.0, 4.0)]
HQL_2D_RBNE = [(2.0, 1.0), (2.0, 1.5), (3.0, 1.0), (3.0, 2.0), (4.0, 1.0),
               (4.0, 2.0), (5.0, 1.0), (5.0, 2.0), (6.0, 1.0), (6.0, 2.0),
               (6.0, 4.0), (7.0, 1.0), (7.0, 2.0), (8.0, 1.0), (8.0, 2.0), (8.0, 4.0)]
HQL_3D_BNE = [(1.0, 1.5), (2.0, 2.0), (4.0, 2.5), (6.0, 3.0)]
HQL_3D_RBNE = [(2.0, 1.0), (4.0, 1.5), (6.0, 2.0), (8.0, 2.5)]

# 2. Mobius et al. (PRL 93, 198001, 2004, arXiv:cond-mat/0405328, fig2.eps & fig3.eps;
#    and PRE 72, 011304, 2005, arXiv:cond-mat/0502622, Figure7.eps & Figure8.eps)
# Fig. 2 independent convective rise times at h_s = 55 mm, H = 85 mm (Delta_H = 30.0 mm):
MOBIUS_FIG2_ROUNDED = {
    "smooth": {"T_vac_0p13": 65.0, "T_peak_101": 430.0},
    "rough":  {"T_vac_0p13": 10.0, "T_peak_101": 46.0},
}
MOBIUS_FIG2_EXACT_EPS = {
    "smooth": {"T_vac_0p13": 63.90, "T_peak_101": 433.77, "T_peak_27": 174.55},
    "rough":  {"T_vac_0p13": 10.28, "T_peak_101": 47.01, "T_peak_13": 29.0, "T_peak_6p7": 21.5},
}
# Complete pressure sweep vector-extracted directly from Mobius PRL 2004 fig2.eps
# (all 5 rough-cell pressures in Fig. 2a and all 3 smooth-cell pressures in Fig. 2b;
# 0.13 kPa values are the mean over the light-intruder plateau rho/rho_m <= 0.65),
# plus the additional smooth-cell 40 kPa curve from PRE 2005 Figure8.eps:
MOBIUS_FIG2_PRL_EPS = {
    "rough":  [(101.0, 46.98), (47.0, 39.37), (13.0, 28.99), (6.7, 21.53), (0.13, 10.27)],
    "smooth": [(101.0, 434.89), (27.0, 175.01), (0.13, 64.05)],
}
MOBIUS_FIG2_PRE_SMOOTH_40 = (40.0, 250.04)

# Fig. 3 vector-extracted phase boundaries: (rho/rho_m, (h_c - D)/D)
# 48 plotted markers in fig3.eps (35 smooth + 13 rough, including the 6th rough 27 kPa circle at 0.3437, 0.0)
# plus 7 caption-specified 0.13 kPa vacuum points ("all intruders rise from h_s=D when P<0.13 kPa"; 55 pts total).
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
    27.0:  [(0.0490, 0.4), (0.1199, 0.4), (0.1941, 0.2), (0.2664, 0.0), (0.3077, 0.0), (0.3437, 0.0)],
    0.13:  [(0.0490, 0.0), (0.1199, 0.0), (0.2664, 0.0)],
}

# 3. Schroter et al. (PRE 74, 011307, 2006, arXiv:cond-mat/0601179)
# Table II: MD horizontal T_L/T_S at f=15 Hz, A=3.25 d_L, V_L/V_S=1, e=0.78
SCHROTER_TABLE2 = [(1.5, 1.3, 0.1), (2.0, 2.9, 0.6), (3.0, 8.9, 3.8)]

# Fig. 9 (gran_temp.ps) vector-extracted isotropic mixture temperatures T_mix = (T_L + 8*T_S)/9
# where T_i = (2*T_{h,i} + T_{v,i})/3 in units of m_L * g * d_L (m_bar = (2/9)*m_L for V_L=V_S, w=2):
SCHROTER_FIG9_TMIX_80HZ = {1: 0.0718, 2: 0.0077}   # z in d_L above lowest plate position
SCHROTER_FIG9_TMIX_15HZ = {13: 0.0220, 14: 0.0352, 15: 0.0541}

# Fig. 11 (dr_md.ps) + Fig. 8 (conv_I.ps) + Fig. 12 (conv_dr.ps) at f=15 Hz, A=3.25 d_L, V_L/V_S=1
SCHROTER_FIG11_CONV = [
    # (omega, p_exp_rigid, p_MD_periodic, v_L_wall_dL_per_cycle, v_S_wall_dL_per_cycle)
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

    print("=" * 80)
    print("PC-000535 STANDALONE VERIFICATION SUITE (REVISION 3)")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # SECTION 1: Pillar 1 Identities, Closed-Form kappa_1 Closures & Limits
    # -------------------------------------------------------------------------
    print("\n--- SECTION 1: Pillar 1 Arbitrary-Concentration Enskog-Darcy & kappa_1 Closures ---")

    # 1A. Affine non-singular susceptibility identity Lambda = L0 - G*(g*+Pi*) - F_gas*Pi*
    max_id_err = 0.0
    for d, phi, x1, M, w, a, gs, pgs, closure in [
        (3, 0.20, 0.111, 8.0, 2.0, 0.78, -2.5, +1.7, "stokes"),
        (3, 0.45, 0.250, 2.0, 2.0, 0.90, -10.0, +4.0, "brinkman"),
        (2, 0.30, 0.333, 3.0, 2.0, 0.85, -1.2, -0.8, "stokes"),
    ]:
        r = enskog_general(d, phi, x1, M, w, a, a, a, g_star=gs, Pi_g_star=pgs, drag_closure=closure, driven=True)
        recon = r["Lambda_0"] - r["G_baro"] * (gs + pgs) - r["F_gas"] * pgs
        max_id_err = max(max_id_err, abs(r["Lambda"] - recon))
    check(max_id_err < 1e-14, f"Non-singular 3-susceptibility decomposition identity exact to {max_id_err:.2e}")

    # 1B. Wide-range stress test of kappa_1/kappa_2 across phi, x1, omega in [0.01, 100]
    max_mom_err_st, max_mom_err_br = 0.0, 0.0
    pos_ok = True
    for phi in [1e-6, 1e-3, 0.10, 0.30, 0.55, 0.65]:
        for x1 in [1e-9, 1e-3, 0.20, 0.80, 1.0 - 1e-7]:
            for w in [0.01, 0.1, 0.5, 1.0, 2.0, 10.0, 100.0]:
                x2 = 1.0 - x1
                phi1 = phi * (x1 * w ** 3) / (x1 * w ** 3 + x2)
                phi2 = phi * x2 / (x1 * w ** 3 + x2)
                k1s, k2s = kappa_pair_aj_stokes(3, phi, x1, w)
                k1b, k2b, _ = kappa_pair_brinkman(phi, x1, w)
                max_mom_err_st = max(max_mom_err_st, abs(phi1 * k1s + phi2 * k2s - 1.0))
                max_mom_err_br = max(max_mom_err_br, abs(phi1 * k1b + phi2 * k2b - 1.0))
                if not (k1s > 1.0 and k2s > 1.0 and k1b > 1.5 and k2b > 1.5):
                    pos_ok = False
    # Exact limits: monodisperse (w=1), isolated intruder at finite vs large w, dilute O(sqrt(phi)), close packing
    k1_st_id = kappa1_aj_stokes(3, 0.25, 0.3, 1.0)
    k1_br_id = kappa1_brinkman(0.25, 0.3, 1.0)
    k1_st_mod = kappa1_aj_stokes(3, 0.20, 0.0, 2.0)       # 1 + 0.8/(0.2*4) = 2.0000 (finite w!)
    k1_br_mod, _, u2_02 = kappa_pair_brinkman(0.20, 0.0, 2.0)  # u2/w = 0.2569 => 2.9531 (finite w!)
    k1_st_mob = kappa1_aj_stokes(3, 0.55, 0.0, 50.0)      # Mobius w=50 => 1.0003
    k1_br_mob, _, u2_55 = kappa_pair_brinkman(0.55, 0.0, 50.0)  # u2/w = 0.00133 => 1.5060
    k1_st_intr = kappa1_aj_stokes(3, 0.50, 0.0, 1e4)
    k1_br_intr = kappa1_brinkman(0.50, 0.0, 1e4)
    k1_st_dil = kappa1_aj_stokes(3, 1e-6, 0.3, 2.0)
    k1_br_dil = kappa1_brinkman(1e-6, 0.3, 2.0)
    rel_dil_diff = abs(k1_br_dil - k1_st_dil) / k1_st_dil
    k1_br_cp, k2_br_cp, _ = kappa_pair_brinkman(2.0 / 3.0 - 1e-10, 0.2, 5.0)
    k1_st_cp, k2_st_cp = kappa_pair_aj_stokes(3, 1.0 - 1e-10, 0.2, 5.0)
    check(
        pos_ok and max_mom_err_st < 1e-14 and max_mom_err_br < 1e-14
        and abs(k1_st_id - 4.0) < 1e-14 and abs(k1_br_id - 4.0) < 1e-14
        and abs(k1_st_mod - 2.0) < 1e-14 and abs(k1_br_mod - 2.9531) < 1e-4
        and abs(k1_st_intr - 1.0) < 1e-6 and abs(k1_br_intr - 1.5) < 1e-4
        and rel_dil_diff < 3e-3
        and abs(k1_br_cp - 1.5) < 1e-4 and abs(k2_br_cp - 1.5) < 1e-4
        and abs(k1_st_cp - 1.0) < 1e-6 and abs(k2_st_cp - 1.0) < 1e-6,
        f"Wide-range kappa_1/kappa_2 stress test (210 pts, w in [0.01,100]): mom err AJ={max_mom_err_st:.1e}, "
        f"Br={max_mom_err_br:.1e}; mono={k1_st_id:.6f}/{k1_br_id:.6f}; finite-w intruder (phi=0.2,w=2): "
        f"AJ={k1_st_mod:.4f}, Br={k1_br_mod:.4f} (sqrt(k2)/R1={u2_02/2:.4f}); Mobius (phi=0.55,w=50): "
        f"AJ={k1_st_mob:.4f}, Br={k1_br_mob:.4f} (sqrt(k2)/R1={u2_55/50:.5f}); dilute rel diff={rel_dil_diff:.2e}; "
        f"close-pack Br(2/3-)={k1_br_cp:.4f}/{k2_br_cp:.4f}, AJ(1-)={k1_st_cp:.4f}/{k2_st_cp:.4f}"
    )

    # 1C. Request 3 identical-species test with DEFAULT arguments (no manual kappa1 override!)
    r_mono_st = enskog_general(3, 0.25, 0.3, 1.0, 1.0, 0.8, 0.8, 0.8, g_star=-2.0, Pi_g_star=-3.0, driven=True)
    r_mono_br = enskog_general(3, 0.25, 0.3, 1.0, 1.0, 0.8, 0.8, 0.8, g_star=-2.0, Pi_g_star=-3.0, drag_closure="brinkman", driven=True)
    r_mono_oldbug = enskog_general(3, 0.25, 0.3, 1.0, 1.0, 0.8, 0.8, 0.8, g_star=-2.0, Pi_g_star=-3.0, kappa1=1.0, driven=True)
    check(
        abs(r_mono_st["Lambda"]) < 1e-7 and abs(r_mono_br["Lambda"]) < 1e-7 and abs(r_mono_oldbug["Lambda"] - 3.214286) < 1e-4,
        f"Identical-species invariance with DEFAULT closures (phi=0.25, x1=0.3, g*=-2, Pi_g*=-3): "
        f"AJ-Stokes Lambda={r_mono_st['Lambda']:.2e}, Brinkman Lambda={r_mono_br['Lambda']:.2e} "
        f"(fixes old kappa1=1.0 bug which gave Lambda={r_mono_oldbug['Lambda']:+.4f})"
    )

    # 1C-bench. Round 3: Benchmark kappa_1^Stokes and kappa_1^Brinkman against polydisperse LBM drag closures
    # (van der Hoef-Beetstra-Kuipers 2005, Beetstra-van der Hoef-Kuipers 2007, Yin-Sundaresan / GGG 2023)
    max_mom_hvk, max_mom_bhk, max_mom_bhk_raw = 0.0, 0.0, 0.0
    for phi_t in [1e-4, 0.05, 0.20, 0.35, 0.50, 0.60]:
        for x1_t in [1e-9, 0.01, 0.10, 0.50, 0.90, 1.0 - 1e-7]:
            for w_t in [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 10.0, 50.0]:
                denom_v = x1_t * (w_t ** 3) + (1.0 - x1_t)
                p1_t = phi_t * (x1_t * (w_t ** 3)) / denom_v
                p2_t = phi_t * (1.0 - x1_t) / denom_v
                k1h, k2h = kappa_pair_hvk05(phi_t, x1_t, w_t)
                k1b, k2b = kappa_pair_bhk07(phi_t, x1_t, w_t, renormalize=True)
                k1r, k2r = kappa_pair_bhk07(phi_t, x1_t, w_t, renormalize=False)
                max_mom_hvk = max(max_mom_hvk, abs(p1_t * k1h + p2_t * k2h - 1.0))
                max_mom_bhk = max(max_mom_bhk, abs(p1_t * k1b + p2_t * k2b - 1.0))
                if w_t <= 4.0:
                    max_mom_bhk_raw = max(max_mom_bhk_raw, abs(p1_t * k1r + p2_t * k2r - 1.0))
    r_mono_hvk = enskog_general(3, 0.25, 0.3, 1.0, 1.0, 0.8, 0.8, 0.8, g_star=-2.0, Pi_g_star=-3.0, drag_closure="hvk05", driven=True)
    r_mono_bhk = enskog_general(3, 0.25, 0.3, 1.0, 1.0, 0.8, 0.8, 0.8, g_star=-2.0, Pi_g_star=-3.0, drag_closure="bhk07", driven=True)
    # Tracer benchmark vs YS09/GGG23 across its validity domain phi in [0.10, 0.40], omega in [1.5, 4.0] (42 states)
    rel_br_ys, rel_st_ys, rel_hvk_ys, rel_bhk_ys, rel_br_ys_20 = [], [], [], [], []
    for phi_t in [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40]:
        for w_t in [1.5, 2.0, 2.5, 3.0, 3.5, 4.0]:
            ks = kappa1_aj_stokes(3, phi_t, 0.0, w_t)
            kbr = kappa1_brinkman(phi_t, 0.0, w_t)
            kh, _ = kappa_pair_hvk05(phi_t, 0.0, w_t)
            kb, _ = kappa_pair_bhk07(phi_t, 0.0, w_t, renormalize=True)
            ky = kappa1_ys09_tracer(phi_t, w_t)
            rel_br_ys.append(abs(kbr - ky) / ky)
            rel_st_ys.append(abs(ks - ky) / ky)
            rel_hvk_ys.append(abs(kh - ky) / ky)
            rel_bhk_ys.append(abs(kb - ky) / ky)
            if phi_t >= 0.20:
                rel_br_ys_20.append(abs(kbr - ky) / ky)
    # Dense-bed bracketing audit across phi in [0.40, 0.55], x1 in [0, 0.8], omega in [1.2, 4.0] (144 states)
    n_dense, n_hvk_brack, n_bhk_brack, n_dense45, n_bhk_brack45 = 0, 0, 0, 0, 0
    rel_br_bhk_dense = []
    for phi_t in [0.40, 0.45, 0.50, 0.55]:
        for x1_t in [0.0, 0.01, 0.10, 0.30, 0.50, 0.80]:
            for w_t in [1.2, 1.5, 2.0, 2.5, 3.0, 4.0]:
                ks = kappa1_aj_stokes(3, phi_t, x1_t, w_t)
                kbr = kappa1_brinkman(phi_t, x1_t, w_t)
                kh, _ = kappa_pair_hvk05(phi_t, x1_t, w_t)
                kb, _ = kappa_pair_bhk07(phi_t, x1_t, w_t, renormalize=True)
                n_dense += 1
                n_hvk_brack += int(ks - 1e-12 <= kh <= kbr + 1e-12)
                n_bhk_brack += int(ks - 1e-12 <= kb <= kbr + 1e-12)
                rel_br_bhk_dense.append(abs(kbr - kb) / kb)
                if phi_t >= 0.45:
                    n_dense45 += 1
                    n_bhk_brack45 += int(ks - 1e-12 <= kb <= kbr + 1e-12)
    # Large-intruder Mobius asymptote (phi=0.55, w=50): BHK07 cubic term diverges linearly vs Brinkman 3/2
    k1_hvk_mob, _ = kappa_pair_hvk05(0.55, 0.0, 50.0)
    k1_bhk_mob, _ = kappa_pair_bhk07(0.55, 0.0, 50.0, renormalize=True)
    k1_bhk_mob_raw, _ = kappa_pair_bhk07(0.55, 0.0, 50.0, renormalize=False)
    # Minimum-fluidization crossover M_c at phi=0.20, w=[1.5, 2.0, 3.0] across all 5 closures
    mc_ys_02 = [kappa1_ys09_tracer(0.20, w_t) * 0.20 * (w_t ** 3) for w_t in [1.5, 2.0, 3.0]]
    mc_hvk_02 = [kappa_pair_hvk05(0.20, 0.0, w_t)[0] * 0.20 * (w_t ** 3) for w_t in [1.5, 2.0, 3.0]]
    mc_bhk_02 = [kappa_pair_bhk07(0.20, 0.0, w_t, True)[0] * 0.20 * (w_t ** 3) for w_t in [1.5, 2.0, 3.0]]
    check(
        max_mom_hvk < 1e-14 and max_mom_bhk < 1e-14 and abs(max_mom_bhk_raw - 0.0983) < 1e-3
        and abs(r_mono_hvk["Lambda"]) < 1e-7 and abs(r_mono_bhk["Lambda"]) < 1e-7
        and 100.0 * float(np.mean(rel_br_ys)) < 4.0 and 100.0 * float(np.max(rel_br_ys)) < 10.5
        and n_hvk_brack == 142 and n_bhk_brack == 138 and n_bhk_brack45 == n_dense45 == 108
        and k1_bhk_mob > 3.4 and abs(k1_hvk_mob - 1.0164) < 1e-3,
        f"Polydisperse LBM drag benchmark (HVK05/BHK07/YS09): mom err HVK={max_mom_hvk:.1e}, BHK(Eq.1b)={max_mom_bhk:.1e} "
        f"(raw BHK violates by up to +{max_mom_bhk_raw:.4f}; mono +0.0512 at phi=0.2, +0.0320 at phi=0.5); "
        f"vs YS09/GGG23 tracer (42 states phi=0.1-0.4, w=1.5-4): Brinkman mean={100*np.mean(rel_br_ys):.2f}% (max {100*np.max(rel_br_ys):.2f}%; "
        f"phi>=0.20 mean={100*np.mean(rel_br_ys_20):.2f}%) vs HVK05 {100*np.mean(rel_hvk_ys):.2f}%, BHK07 {100*np.mean(rel_bhk_ys):.2f}%, "
        f"AJ-Stokes {100*np.mean(rel_st_ys):.2f}%; dense-bed [Stokes,Brinkman] bracketing (phi=0.40-0.55): HVK05 {n_hvk_brack}/{n_dense} "
        f"(98.6%), BHK07 {n_bhk_brack}/{n_dense} (95.8%; 108/108=100% for phi>=0.45, Brinkman-vs-BHK mean {100*np.mean(rel_br_bhk_dense):.2f}%); "
        f"Mobius w=50 large-intruder breakdown: BHK07={k1_bhk_mob:.3f} (raw {k1_bhk_mob_raw:.3f}) vs Brinkman {k1_br_mob:.4f}, HVK05 {k1_hvk_mob:.4f}; "
        f"phi=0.20 M_c: YS09={[round(x,3) for x in mc_ys_02]}, HVK05={[round(x,3) for x in mc_hvk_02]}, BHK07={[round(x,3) for x in mc_bhk_02]}"
    )

    # 1D. Exact reduction to Garzo (PRE 2008 / PRE 2012) tracer limit as x1 -> 0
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
    check(max_tr_err < 1e-5, f"Exact x1->0 reduction to Garzo & Vega Reyes (PRE 2012 Eqs. 7, 11-14) tracer formula (max diff = {max_tr_err:.2e})")

    # 1E. Exact reduction to Brey, Ruiz-Montero & Moreno (PRL 2005 Eq. 5) dilute 2D cubic & sign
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
        if (r_b["Lambda"] > 0) != (phi_brey > 1.0):
            brey_signs_ok = False
    check(max_brey_err < 1e-6 and brey_signs_ok,
          f"Exact dilute undriven reduction to Brey et al. (PRL 2005) cubic & sign (max diff = {max_brey_err:.2e})")

    # 1F. Exact gas-fluidization neutral-buoyancy crossover (Psi_g = -1 => rho_s1/rho_s2 = kappa1(phi,0,w)*phi)
    phi_f, w_f = 0.50, 2.0
    k1_st_w2 = kappa1_aj_stokes(3, phi_f, 1e-9, w_f)
    k1_br_w2 = kappa1_brinkman(phi_f, 1e-9, w_f)
    M_st = k1_st_w2 * phi_f * w_f ** 3
    M_br = k1_br_w2 * phi_f * w_f ** 3
    r_st_lo = enskog_general(3, phi_f, 1e-7, 0.99 * M_st, w_f, 0.9, 0.9, 0.9, g_star=-1e5, Pi_g_star=+1e5, drag_closure="stokes")
    r_st_hi = enskog_general(3, phi_f, 1e-7, 1.01 * M_st, w_f, 0.9, 0.9, 0.9, g_star=-1e5, Pi_g_star=+1e5, drag_closure="stokes")
    r_br_lo = enskog_general(3, phi_f, 1e-7, 0.99 * M_br, w_f, 0.9, 0.9, 0.9, g_star=-1e5, Pi_g_star=+1e5, drag_closure="brinkman")
    r_br_hi = enskog_general(3, phi_f, 1e-7, 1.01 * M_br, w_f, 0.9, 0.9, 0.9, g_star=-1e5, Pi_g_star=+1e5, drag_closure="brinkman")
    check(
        r_st_lo["Lambda"] > 1000.0 and r_st_hi["Lambda"] < -1000.0
        and r_br_lo["Lambda"] > 1000.0 and r_br_hi["Lambda"] < -1000.0,
        f"Gas-fluidized (Psi_g=-1, phi=0.5, w=2) crossover exact at rho_1/rho_2 = kappa_1*phi: "
        f"AJ-Stokes (k1={k1_st_w2:.4f}, M_c={M_st:.3f}: {r_st_lo['Lambda']:+.0f}/{r_st_hi['Lambda']:+.0f}); "
        f"Brinkman (k1={k1_br_w2:.4f}, M_c={M_br:.3f}: {r_br_lo['Lambda']:+.0f}/{r_br_hi['Lambda']:+.0f})"
    )

    # -------------------------------------------------------------------------
    # SECTION 2: Direct Quantitative Comparison vs Gomez Gonzalez & Garzo (2023)
    # -------------------------------------------------------------------------
    print("\n--- SECTION 2: Actual Gomez Gonzalez & Garzo (2023) Eq. (100) Comparison ---")

    r_ggg_id = ggg2023_lambda(0.2, 1.0, 1.0, 0.8, 0.8, 0.1, -5.0)
    ggg_shifts_el, ggg_shifts_und, ggg_shifts_drv = [], [], []
    mc_summary = []
    for alpha in [1.0, 0.8]:
        for w in [1.5, 2.0, 3.0]:
            mc_dry_drv = brentq(lambda m: garzo_tracer_exact(3, 0.2, m, w, alpha, -1e6), 0.1, 100.0)
            # Undriven dry Garzo (NJP 2011 / PRE 2009, zeta_0 = zeta) — the dashed dry reference in GGG (2023) Fig. 14
            # Note: at alpha=0.8, w=1.5 undriven has a second root at M~11.7; scan for the physical lower crossover
            ms_scan = np.linspace(0.5, 11.0, 106)
            vals_und = [enskog_general(3, 0.2, 1e-7, m, w, alpha, alpha, alpha, g_star=-1e6, driven=False)["Lambda"] for m in ms_scan]
            i_cross = next(i for i in range(len(ms_scan) - 1) if vals_und[i] * vals_und[i + 1] <= 0)
            mc_dry_und = brentq(
                lambda m: enskog_general(3, 0.2, 1e-7, m, w, alpha, alpha, alpha, g_star=-1e6, driven=False)["Lambda"],
                ms_scan[i_cross], ms_scan[i_cross + 1],
            )
            mc_ggg = brentq(lambda m: ggg2023_lambda(0.2, m, w, alpha, alpha, 0.1, -1e6)["Lambda"], 0.1, 100.0)
            mc_p1_st = brentq(lambda m: enskog_general(3, 0.2, 1e-7, m, w, alpha, alpha, alpha, g_star=-1e6, Pi_g_star=+1e6, drag_closure="stokes")["Lambda"], 0.05, 100.0)
            mc_p1_br = brentq(lambda m: enskog_general(3, 0.2, 1e-7, m, w, alpha, alpha, alpha, g_star=-1e6, Pi_g_star=+1e6, drag_closure="brinkman")["Lambda"], 0.05, 100.0)
            pct_und = 100.0 * (mc_ggg - mc_dry_und) / mc_dry_und
            pct_drv = 100.0 * (mc_ggg - mc_dry_drv) / mc_dry_drv
            if alpha == 1.0:
                ggg_shifts_el.append(abs(pct_drv))
            else:
                ggg_shifts_und.append(pct_und)
                ggg_shifts_drv.append(pct_drv)
            mc_summary.append((alpha, w, mc_dry_und, mc_dry_drv, mc_ggg, pct_und, pct_drv, mc_p1_st, mc_p1_br))
    check(
        abs(r_ggg_id["Lambda"]) < 1e-8 and max(ggg_shifts_el) < 1e-3
        and all(abs(s) < 3.5 for s in ggg_shifts_und) and all(-20.0 < s < -4.0 for s in ggg_shifts_drv),
        f"GGG (2023) Eq. (100) audit (phi=0.2, Tex*=0.1, |g*|->inf): mono Lambda={r_ggg_id['Lambda']:.2e}; "
        f"alpha=1.0 agrees with dry Garzo to {max(ggg_shifts_el):.4f}% (M_c={[round(x[4],3) for x in mc_summary[:3]]}); "
        f"alpha=0.8 M_c={[round(x[4],3) for x in mc_summary[3:]]} shifts by {[round(s,1) for s in ggg_shifts_und]}% vs "
        f"undriven dry Garzo {[round(x[2],3) for x in mc_summary[3:]]} (GGG Fig. 14 ref) and by "
        f"{[round(s,1) for s in ggg_shifts_drv]}% vs stochastically driven dry Garzo {[round(x[3],3) for x in mc_summary[3:]]}"
    )

    # Demonstrate qualitative regime shift added by macroscopic dP_g/dz (absent in GGG 2023):
    # (a) Fluidization Psi_g=-1 shifts M_c to kappa1*phi*w^3; (b) Downward seepage Psi_g=+5 flips light BNE to RBNE
    r_ggg_light = ggg2023_lambda(0.10, 0.40, 2.0, 0.8, 0.8, 0.1, -1e4)
    r_p1_dry_light = enskog_general(3, 0.10, 1e-7, 0.40, 2.0, 0.8, 0.8, 0.8, g_star=-1e4, Pi_g_star=0.0, drag_closure="stokes")
    r_p1_suct_light = enskog_general(3, 0.10, 1e-7, 0.40, 2.0, 0.8, 0.8, 0.8, g_star=-1e4, Pi_g_star=-5.0e4, drag_closure="stokes")
    check(
        r_ggg_light["Lambda"] > 0 and r_p1_dry_light["Lambda"] > 0 and r_p1_suct_light["Lambda"] < 0,
        f"Macroscopic dP_g/dz effect absent in GGG (2023): fluidization (Psi_g=-1, phi=0.2, a=0.8) shifts M_c to "
        f"{[round(x[7],3) for x in mc_summary[3:]]} (AJ-Stokes) / {[round(x[8],3) for x in mc_summary[3:]]} (Brinkman); "
        f"downward seepage (Psi_g=+5, phi=0.1, rho_r=0.05, w=2) flips BNE->RBNE "
        f"(GGG23={r_ggg_light['Lambda']:+.0f}, dry={r_p1_dry_light['Lambda']:+.0f} -> Pillar 1={r_p1_suct_light['Lambda']:+.0f})"
    )

    # -------------------------------------------------------------------------
    # SECTION 3: Benchmarks of Pillar 1 on HQL (2001) & Schroter (2006)
    # -------------------------------------------------------------------------
    print("\n--- SECTION 3: Pillar 1 Benchmarks on HQL (2001) & Schroter (2006) ---")

    # 3A. Hong, Quinn & Luding (PRL 2001) 33 segregated MD points: honest parity check + phi sweep
    ok_hql = 0
    for d_h, bne_pts, rbne_pts in [(2, HQL_2D_BNE, HQL_2D_RBNE), (3, HQL_3D_BNE, HQL_3D_RBNE)]:
        for lbl, pts in [(+1, bne_pts), (-1, rbne_pts)]:
            for m_r, w_r in pts:
                pred = +1 if w_r > (m_r ** (1.0 / (d_h - 1))) else -1
                ok_hql += int(pred == lbl)

    def score_hql_models(phi_eval):
        ok_a, ok_t, ok_jy = 0, 0, 0
        for d_h, bne_pts, rbne_pts in [(2, HQL_2D_BNE, HQL_2D_RBNE), (3, HQL_3D_BNE, HQL_3D_RBNE)]:
            for lbl, pts in [(+1, bne_pts), (-1, rbne_pts)]:
                for m_r, w_r in pts:
                    x1_h = 1.0 / (1.0 + w_r ** (d_h - 1))
                    L_a = enskog_general(d_h, phi_eval, x1_h, m_r, w_r, 0.9999, 0.9999, 0.9999, g_star=-1e4)["Lambda"]
                    L_t = enskog_general(d_h, phi_eval, 1e-6, m_r, w_r, 0.9999, 0.9999, 0.9999, g_star=-1e4)["Lambda"]
                    L_jy = jenkins_yoon_tracer(d_h, phi_eval, m_r, w_r)
                    ok_a += int((1 if L_a > 0 else -1) == lbl)
                    ok_t += int((1 if L_t > 0 else -1) == lbl)
                    ok_jy += int((1 if L_jy > 0 else -1) == lbl)
        return ok_a, ok_t, ok_jy

    phi_scores = {p: score_hql_models(p) for p in [0.20, 0.30, 0.35, 0.40, 0.45, 0.50]}
    ok_arb_45, ok_tr_45, ok_jy_45 = phi_scores[0.45]
    check(
        ok_hql == 33 and ok_jy_45 == 33 and ok_arb_45 == 33 and ok_tr_45 == 30
        and all(phi_scores[p][0] == 33 for p in [0.30, 0.35, 0.40, 0.45]),
        f"HQL (2001) 33 MD points (parity check): HQL y=x^(1/(D-1))={ok_hql}/33 (100.0%), "
        f"Jenkins-Yoon={ok_jy_45}/33 (100.0%), Present Arb-Conc Enskog={ok_arb_45}/33 (100.0% across phi=0.30-0.45; "
        f"phi=0.20:{phi_scores[0.20][0]}/33, phi=0.50:{phi_scores[0.50][0]}/33) vs Tracer Garzo={ok_tr_45}/33 (90.9% at phi=0.45)"
    )

    # 3B. Schroter et al. (PRE 2006) Table II non-equipartition T_L/T_S (V_L/V_S=1, e=0.78)
    t_ratios = []
    within_err = True
    for w, md_mean, md_err in SCHROTER_TABLE2:
        x1_s = 1.0 / (1.0 + w ** 3)
        r_s = enskog_general(3, 0.10, x1_s, w ** 3, w, 0.78, 0.78, 0.78, driven=True)
        t_ratios.append(r_s["gamma"])
        if abs(r_s["gamma"] - md_mean) > max(md_err, 0.25):
            within_err = False
    check(within_err,
          f"Schroter (2006) Table II T_L/T_S: pred={[round(x, 2) for x in t_ratios]} vs MD=[1.3+/-0.1, 2.9+/-0.6, 8.9+/-3.8]")

    # 3C. Finite-x1 barodiffusion suppression & zero-parameter Schroter Fig. 9 (gran_temp.ps) test
    r_dense_arb = enskog_general(3, 0.52, 1.0 / 9.0, 8.0, 2.0, 0.78, 0.78, 0.78, driven=True)
    r_dense_tr = enskog_general(3, 0.52, 1e-6, 8.0, 2.0, 0.78, 0.78, 0.78, driven=True)
    suppression = abs(r_dense_tr["G_baro"] / r_dense_arb["G_baro"])
    gc_arb = r_dense_arb["Lambda_0"] / abs(r_dense_arb["G_baro"])
    gc_tr = r_dense_tr["Lambda_0"] / abs(r_dense_tr["G_baro"])

    # Exact vector-extracted Fig. 9 (gran_temp.ps) isotropic gradients:
    T80_1, T80_2 = SCHROTER_FIG9_TMIX_80HZ[1], SCHROTER_FIG9_TMIX_80HZ[2]
    dlnT_80 = math.log(T80_2 / T80_1)               # -2.233 / d_L
    mgT_80_mid = (2.0 / 9.0) / (0.5 * (T80_1 + T80_2))  # 5.590 / d_L
    mgT_80_z2 = (2.0 / 9.0) / T80_2                 # 28.860 / d_L  (|g*| = 12.92)
    grad_80_mid = -r_dense_arb["Lambda_0"] * dlnT_80 + r_dense_arb["G_baro"] * mgT_80_mid
    grad_80_z2_arb = -r_dense_arb["Lambda_0"] * dlnT_80 + r_dense_arb["G_baro"] * mgT_80_z2
    grad_80_z2_tr = -r_dense_tr["Lambda_0"] * dlnT_80 + r_dense_tr["G_baro"] * mgT_80_z2

    T15_13, T15_14, T15_15 = SCHROTER_FIG9_TMIX_15HZ[13], SCHROTER_FIG9_TMIX_15HZ[14], SCHROTER_FIG9_TMIX_15HZ[15]
    dlnT_15 = 0.5 * math.log(T15_15 / T15_13)       # +0.450 / d_L
    mgT_15 = (2.0 / 9.0) / T15_14                   # 6.313 / d_L
    r_dil_arb = enskog_general(3, 0.10, 1.0 / 9.0, 8.0, 2.0, 0.78, 0.78, 0.78, driven=True)
    grad_15_arb = -r_dil_arb["Lambda_0"] * dlnT_15 + r_dil_arb["G_baro"] * mgT_15

    L_g10_arb = enskog_general(3, 0.52, 1.0 / 9.0, 8.0, 2.0, 0.78, 0.78, 0.78, g_star=-10.0, driven=True)["Lambda"]
    L_g10_tr = enskog_general(3, 0.52, 1e-6, 8.0, 2.0, 0.78, 0.78, 0.78, g_star=-10.0, driven=True)["Lambda"]
    check(
        suppression > 13.0 and gc_arb > 2.4 * gc_tr and L_g10_arb > 0 and L_g10_tr < 0
        and grad_80_mid > 1.0 and grad_80_z2_arb > 0 and grad_80_z2_tr < 0 and grad_15_arb < -5.0,
        f"Schroter Fig. 9 (gran_temp.ps) zero-param test: finite-x1 suppresses |G_baro| by {suppression:.1f}x at phi=0.52 "
        f"({r_dense_arb['G_baro']:+.4f} vs tracer {r_dense_tr['G_baro']:+.4f}), expanding |g*_c| from {gc_tr:.2f} to {gc_arb:.2f} "
        f"(at g*=-10: {L_g10_arb:+.2f} BNE vs {L_g10_tr:+.2f} RBNE); Fig. 9: 80 Hz mid={grad_80_mid:+.2f}/dL (z=2: arb {grad_80_z2_arb:+.2f} BNE "
        f"vs tracer {grad_80_z2_tr:+.2f} RBNE), 15 Hz={grad_15_arb:+.2f}/dL (RBNE)"
    )

    # 3D. Schroter Fig. 11 (dr_md.ps) periodic-BC non-reversal & Fig. 13 (2ml_all.ps) V_L/V_S trend
    g_dil = [enskog_general(3, 0.10, 1.0 / (1.0 + w ** 3), w ** 3, w, 0.78, 0.78, 0.78)["G_baro"] for w in [1.5, 2.0, 3.0]]
    g_mod = [enskog_general(3, 0.20, 1.0 / (1.0 + w ** 3), w ** 3, w, 0.78, 0.78, 0.78)["G_baro"] for w in [1.5, 2.0, 3.0]]
    check(all(x < 0 for x in g_dil) and abs(g_mod[2]) < abs(g_mod[1]),
          f"Schroter Fig. 11 periodic-BC: G_baro<0 for all w=1.5,2,3 (phi=0.10: {[round(x, 3) for x in g_dil]}; "
          f"phi=0.20: {[round(x, 3) for x in g_mod]}, non-monotonic weakening at w=3 matching p_per=0.268,0.271,0.382)")

    v_sweep = [0.001, 0.2, 0.5, 1.0, 1.5]
    g_vs = [enskog_general(3, 0.30, vr / (vr + 8.0), 8.0, 2.0, 0.78, 0.78, 0.78)["G_baro"] for vr in v_sweep]
    check(all(abs(g_vs[i]) > abs(g_vs[i + 1]) for i in range(len(g_vs) - 1)),
          f"Schroter Fig. 13 V_L/V_S trend: |G_baro| decreases monotonically with V_L/V_S: {[round(x, 3) for x in g_vs]}")

    # -------------------------------------------------------------------------
    # SECTION 4: Pillar 2 Compressible Darcy-Knudsen-Boyle PDE & Fig. 2/3 Audit
    # -------------------------------------------------------------------------
    print("\n--- SECTION 4: Pillar 2 Compressible Darcy-Knudsen-Boyle PDE (Mobius 2004/2005) ---")

    pressures_kPa = [101.0, 47.0, 40.0, 27.0, 13.0, 6.7, 2.7, 1.3, 0.67, 0.13]
    sols = {P: solve_compressible_darcy_cycle(P * 1e3) for P in pressures_kPa}
    sol_incomp = solve_compressible_darcy_cycle(1e8)

    rho_m, phi_bed, H_bed, D_int, g = 2500.0, 0.55, 85.0e-3, 25.0e-3, 9.81
    P_w = phi_bed * rho_m * g * H_bed
    s101 = sols[101.0]
    dPb_101 = s101["Pb"].min() - s101["P0"]
    dPb_norm_101 = abs(dPb_101) / P_w
    dPb_norm_0p13 = abs(sols[0.13]["Pb"].min() - sols[0.13]["P0"]) / P_w
    a_light_101 = -(1.0 + dPb_norm_101)
    check(0.068 < s101["t_flight"] < 0.082 and -2.95 < a_light_101 < -2.65,
          f"Zero-param 101 kPa PDE kinematics: t_flight={s101['t_flight']*1e3:.2f} ms (obs ~70 ms), "
          f"dPb_min={dPb_101:.1f} Pa (|dPb|/P_w={dPb_norm_101:.4f}) => a_light={a_light_101:.2f}g "
          f"(obs: -2.85g PRL Fig. 4a, -2.75g PRE Fig. 13a/14)")

    tau_II = float(np.sum(s101["Pb"] > s101["P0"]) * s101["dt"])
    P_II = (1.0 - phi_bed) * 1.81e-5 * H_bed ** 2 / (s101["k0"] * tau_II)
    P_peak = math.sqrt(P_w * P_II)
    hs_grid = np.linspace(D_int, H_bed - 1e-4, 49)
    ints = {P: precompute_darcy_impulses(sols[P], hs_grid) for P in pressures_kPa}
    ints_incomp = precompute_darcy_impulses(sol_incomp, hs_grid)
    i55 = int(np.argmin(np.abs(hs_grid - 0.055)))
    atten_27 = 1.0 - abs(ints[27.0][1][i55]) / abs(ints[101.0][1][i55])
    atten_2p7 = 1.0 - abs(ints[2.7][1][i55]) / abs(ints[101.0][1][i55])
    check(2.0e3 < P_peak < 3.2e3 and atten_27 > 0.10 and atten_2p7 > 0.80,
          f"Analytical peak P_peak=sqrt(P_w*P_II)={P_peak/1e3:.2f} kPa (P_w={P_w/1e3:.3f}, tau_II={tau_II*1e3:.2f} ms, "
          f"P_II={P_II/1e3:.2f} kPa; obs 2.7 kPa); Part-II attenuation: {100*atten_27:.1f}% (27 kPa), {100*atten_2p7:.1f}% (2.7 kPa)")

    # 4A-num. PDE numerical audit: discrete mass conservation, grid/dt convergence, local k(P_g) & Klinkenberg slip
    max_mass_err = max(sols[P]["mass_rel_err"] for P in [101.0, 27.0, 2.7, 0.67, 0.13])
    s101_ref = solve_compressible_darcy_cycle(101.0e3, Nz=80, dt=2.5e-5)
    s2p7_ref = solve_compressible_darcy_cycle(2.7e3, Nz=80, dt=2.5e-5)
    I1_101r, I2_101r = precompute_darcy_impulses(s101_ref, hs_grid)
    I1_2p7r, I2_2p7r = precompute_darcy_impulses(s2p7_ref, hs_grid)
    conv_tfl_ms = max(abs(s101["t_flight"] - s101_ref["t_flight"]), abs(sols[2.7]["t_flight"] - s2p7_ref["t_flight"])) * 1e3
    conv_dPb_pct = 100.0 * max(
        abs((s101["Pb"].min() - 101e3) - (s101_ref["Pb"].min() - 101e3)) / abs(s101_ref["Pb"].min() - 101e3),
        abs((sols[2.7]["Pb"].min() - 2.7e3) - (s2p7_ref["Pb"].min() - 2.7e3)) / abs(s2p7_ref["Pb"].min() - 2.7e3),
    )
    conv_I1_pct = 100.0 * max(
        abs(ints[101.0][0][i55] - I1_101r[i55]) / abs(I1_101r[i55]),
        abs(ints[2.7][0][i55] - I1_2p7r[i55]) / abs(I1_2p7r[i55]),
    )
    conv_I2_pct = 100.0 * max(
        abs(ints[101.0][1][i55] - I2_101r[i55]) / abs(I2_101r[i55]),
        abs(ints[2.7][1][i55] - I2_2p7r[i55]) / abs(I2_2p7r[i55]),
    )
    check(
        max_mass_err < 1e-10 and conv_tfl_ms < 0.1 and conv_dPb_pct < 0.1 and conv_I1_pct < 0.5 and conv_I2_pct < 1.0,
        f"PDE numerical verification: discrete gas mass err={max_mass_err:.2e} across 0.13-101 kPa; "
        f"grid/dt refinement (40->80, dt/2) max diff: t_fl={conv_tfl_ms:.3f} ms, dPb_min={conv_dPb_pct:.3f}%, "
        f"I1(55)={conv_I1_pct:.2f}%, I2(55)={conv_I2_pct:.2f}%"
    )

    # 4A. Request 2: Explicit independent derivation of (dz_vac, c_air) from Mobius Fig. 2 endpoints
    # In Fig. 2, h_s = 55 mm, H = 85 mm => travel distance Delta_H = 30.0 mm.
    Delta_H = H_bed - 0.055
    # (i) Rounded Fig. 2 endpoints (neglecting 0.13 kPa drag dPb/P_w = 0.0857):
    dz_vac_sm = Delta_H / MOBIUS_FIG2_ROUNDED["smooth"]["T_vac_0p13"]
    c_air_sm = (MOBIUS_FIG2_ROUNDED["smooth"]["T_peak_101"] / MOBIUS_FIG2_ROUNDED["smooth"]["T_vac_0p13"] - 1.0) / dPb_norm_101
    dz_vac_rg = Delta_H / MOBIUS_FIG2_ROUNDED["rough"]["T_vac_0p13"]
    c_air_rg = (MOBIUS_FIG2_ROUNDED["rough"]["T_peak_101"] / MOBIUS_FIG2_ROUNDED["rough"]["T_vac_0p13"] - 1.0) / dPb_norm_101
    # (ii) Exact EPS Fig. 2 endpoints (neglecting 0.13 kPa drag):
    dz_vac_sm_eps = Delta_H / MOBIUS_FIG2_EXACT_EPS["smooth"]["T_vac_0p13"]
    c_air_sm_eps = (MOBIUS_FIG2_EXACT_EPS["smooth"]["T_peak_101"] / MOBIUS_FIG2_EXACT_EPS["smooth"]["T_vac_0p13"] - 1.0) / dPb_norm_101
    dz_vac_rg_eps = Delta_H / MOBIUS_FIG2_EXACT_EPS["rough"]["T_vac_0p13"]
    c_air_rg_eps = (MOBIUS_FIG2_EXACT_EPS["rough"]["T_peak_101"] / MOBIUS_FIG2_EXACT_EPS["rough"]["T_vac_0p13"] - 1.0) / dPb_norm_101
    # (iii) Exact EPS endpoints solving the 2-equation system WITH 0.13 kPa residual drag included:
    def solve_exact_2eq(T_low, T_hi):
        # T(P) = (Delta_H / dz_vac) * (1 + c_air * dPb_norm(P))
        ratio = T_hi / T_low
        c_val = (ratio - 1.0) / (dPb_norm_101 - ratio * dPb_norm_0p13)
        dz_val = (Delta_H / T_low) * (1.0 + c_val * dPb_norm_0p13)
        return dz_val, c_val

    dz_vac_sm_2eq, c_air_sm_2eq = solve_exact_2eq(MOBIUS_FIG2_EXACT_EPS["smooth"]["T_vac_0p13"], MOBIUS_FIG2_EXACT_EPS["smooth"]["T_peak_101"])
    dz_vac_rg_2eq, c_air_rg_2eq = solve_exact_2eq(MOBIUS_FIG2_EXACT_EPS["rough"]["T_vac_0p13"], MOBIUS_FIG2_EXACT_EPS["rough"]["T_peak_101"])

    check(
        abs(dz_vac_sm * 1e3 - 0.4615) < 1e-3 and abs(c_air_sm - 3.164) < 2e-3
        and abs(dz_vac_rg * 1e3 - 3.000) < 1e-3 and abs(c_air_rg - 2.029) < 2e-3,
        f"Independent Fig. 2 endpoint derivation (Delta_H=30 mm, |dPb_101|/P_w={dPb_norm_101:.4f}): "
        f"smooth ({dz_vac_sm*1e3:.3f} mm, {c_air_sm:.2f}) [exact EPS: ({dz_vac_sm_eps*1e3:.4f} mm, {c_air_sm_eps:.3f})], "
        f"rough ({dz_vac_rg*1e3:.3f} mm, {c_air_rg:.2f}) [exact EPS: ({dz_vac_rg_eps*1e3:.4f} mm, {c_air_rg_eps:.3f})]"
    )

    # Full 54-point Mobius Fig. 3 evaluator (2 shared bed parameters fitted to Fig. 3: tau_drag, lam_c)
    tau_drag, lam_c = 0.70e-3, 55.0e-3
    L_i = (2.0 / 3.0) * D_int
    L_below = np.maximum(0.0, hs_grid - D_int)
    L_above = np.maximum(0.0, H_bed - hs_grid)

    def pred_hc(P, rho_r, dz_vac, c_air, incomp=False, tau=tau_drag, lam=lam_c,
                use_exp_int=False, dz_conv_override=None):
        sol = sol_incomp if incomp else sols[P]
        I1, I2 = ints_incomp if incomp else ints[P]
        fac_int = (lam / Delta_H) * (1.0 - math.exp(-Delta_H / lam)) if use_exp_int else 1.0
        if dz_conv_override is not None:
            dz_conv_55 = dz_conv_override * fac_int
        else:
            dPb_norm = abs(sol["Pb"].min() - sol["P0"]) / P_w
            dz_conv_55 = (dz_vac * fac_int) / (1.0 + c_air * dPb_norm)
        rho_i = rho_r * rho_m
        rho_b = phi_bed * rho_m
        fac = (rho_r / phi_bed - 1.0)
        dz_air = tau * fac * (I1 / (rho_i + rho_b * L_below / L_i) + I2 / (rho_i + rho_b * L_above / L_i))
        dz_conv = dz_conv_55 * np.exp((hs_grid - 0.055) / lam)
        mask = (dz_air + dz_conv) < 0
        return float((hs_grid[mask][-1] - D_int) / D_int) if np.any(mask) else 0.0

    def eval_fig3_suite(sm_p, rg_p, tau=tau_drag, lam=lam_c, use_exp_int=False, overrides=None,
                        include_vac=True, sols_use=None, ints_use=None):
        s_map = sols_use if sols_use is not None else sols
        i_map = ints_use if ints_use is not None else ints
        sm_e, rg_e = [], []
        for name, cdict, (dz_v, c_a), out in [
            ("smooth", MOBIUS_FIG3_SMOOTH, sm_p, sm_e),
            ("rough",  MOBIUS_FIG3_ROUGH,  rg_p, rg_e),
        ]:
            for P, pts in cdict.items():
                if (not include_vac) and P == 0.13:
                    continue
                ov = overrides.get((name, P)) if overrides else None
                sol_p = s_map[P]
                I1_p, I2_p = i_map[P]
                fac_int = (lam / Delta_H) * (1.0 - math.exp(-Delta_H / lam)) if use_exp_int else 1.0
                if ov is not None:
                    dz_conv_55 = ov * fac_int
                else:
                    dPb_norm = abs(sol_p["Pb"].min() - sol_p["P0"]) / P_w
                    dz_conv_55 = (dz_v * fac_int) / (1.0 + c_a * dPb_norm)
                dz_conv = dz_conv_55 * np.exp((hs_grid - 0.055) / lam)
                for r_rho, h_obs in pts:
                    rho_i = r_rho * rho_m
                    rho_b = phi_bed * rho_m
                    fac = (r_rho / phi_bed - 1.0)
                    dz_air = tau * fac * (I1_p / (rho_i + rho_b * L_below / L_i) + I2_p / (rho_i + rho_b * L_above / L_i))
                    mask = (dz_air + dz_conv) < 0
                    h_p = float((hs_grid[mask][-1] - D_int) / D_int) if np.any(mask) else 0.0
                    out.append(abs(h_p - h_obs))
        return float(np.mean(sm_e + rg_e)), float(np.mean(sm_e)), float(np.mean(rg_e))

    # Nominal (using rounded 3-sig-fig Fig. 2 constants stated explicitly in SOLUTION.md),
    # plus exact EPS, exact 2-eq with 0.13 kPa drag, exact exp-integral, measured 27 kPa override,
    # local k(P_g(z,t)), zero Klinkenberg slip, and smooth-only fit!
    sm_nom, rg_nom = (0.462e-3, 3.16), (3.000e-3, 2.03)
    mae_all, mae_sm, mae_rg = eval_fig3_suite(sm_nom, rg_nom, include_vac=True)
    mae48_all, mae48_sm, mae48_rg = eval_fig3_suite(sm_nom, rg_nom, include_vac=False)
    mae_eps_all, mae_eps_sm, mae_eps_rg = eval_fig3_suite((dz_vac_sm_eps, c_air_sm_eps), (dz_vac_rg_eps, c_air_rg_eps))
    mae_2eq_all, mae_2eq_sm, mae_2eq_rg = eval_fig3_suite((dz_vac_sm_2eq, c_air_sm_2eq), (dz_vac_rg_2eq, c_air_rg_2eq))
    mae48_2eq_all, mae48_2eq_sm, mae48_2eq_rg = eval_fig3_suite((dz_vac_sm_2eq, c_air_sm_2eq), (dz_vac_rg_2eq, c_air_rg_2eq), include_vac=False)
    mae_exp_all, mae_exp_sm, mae_exp_rg = eval_fig3_suite((dz_vac_sm_eps, c_air_sm_eps), (dz_vac_rg_eps, c_air_rg_eps), use_exp_int=True)
    # Disclose intermediate-pressure Fig. 2 speed at 27 kPa smooth (T=174.55 taps vs ansatz 429.0 taps)
    dPb_norm_27 = abs(sols[27.0]["Pb"].min() - sols[27.0]["P0"]) / P_w
    T_ansatz_27_sm = MOBIUS_FIG2_EXACT_EPS["smooth"]["T_vac_0p13"] * (1.0 + c_air_sm_eps * dPb_norm_27)
    ov27_val = Delta_H / MOBIUS_FIG2_EXACT_EPS["smooth"]["T_peak_27"]
    mae_ov27_all, mae_ov27_sm, mae_ov27_rg = eval_fig3_suite(
        (dz_vac_sm_eps, c_air_sm_eps), (dz_vac_rg_eps, c_air_rg_eps),
        overrides={("smooth", 27.0): ov27_val},
    )
    mae48_ov27_all, mae48_ov27_sm, mae48_ov27_rg = eval_fig3_suite(
        (dz_vac_sm_eps, c_air_sm_eps), (dz_vac_rg_eps, c_air_rg_eps),
        overrides={("smooth", 27.0): ov27_val}, include_vac=False,
    )
    hc_27_ov = pred_hc(27.0, 0.049, dz_vac_sm_eps, c_air_sm_eps, dz_conv_override=ov27_val)
    hc_2p7_eps = pred_hc(2.7, 0.049, dz_vac_sm_eps, c_air_sm_eps)
    # Local k(P_g(z,t)) and no-Klinkenberg (c_K=0) sensitivity on 48 plotted / 55 total points
    sols_lk = {P: solve_compressible_darcy_cycle(P * 1e3, local_k=True) for P in [101.0, 27.0, 2.7, 0.67, 0.13]}
    ints_lk = {P: precompute_darcy_impulses(sols_lk[P], hs_grid) for P in [101.0, 27.0, 2.7, 0.67, 0.13]}
    mae48_lk, _, _ = eval_fig3_suite(sm_nom, rg_nom, include_vac=False, sols_use=sols_lk, ints_use=ints_lk)
    mae55_lk, _, _ = eval_fig3_suite(sm_nom, rg_nom, include_vac=True, sols_use=sols_lk, ints_use=ints_lk)
    sols_nk = {P: solve_compressible_darcy_cycle(P * 1e3, c_klink=0.0) for P in [101.0, 27.0, 2.7, 0.67, 0.13]}
    ints_nk = {P: precompute_darcy_impulses(sols_nk[P], hs_grid) for P in [101.0, 27.0, 2.7, 0.67, 0.13]}
    mae48_nk, _, _ = eval_fig3_suite(sm_nom, rg_nom, include_vac=False, sols_use=sols_nk, ints_use=ints_nk)
    # Out-of-sample check: fit (tau, lam) ONLY on smooth cell (0.80 ms, 105 mm), evaluate on rough cell
    mae_oos_all, mae_oos_sm, mae_oos_rg = eval_fig3_suite(sm_nom, rg_nom, tau=0.80e-3, lam=105.0e-3)
    check(
        abs(mae_all - 0.132) < 0.002 and abs(mae48_all - 0.147) < 0.002
        and abs(mae_eps_all - 0.132) < 0.002 and abs(mae_2eq_all - 0.131) < 0.002
        and abs(mae48_lk - mae48_all) < 0.002 and abs(mae48_nk - mae48_all) < 0.002
        and mae_ov27_all < 0.175 and hc_2p7_eps > hc_27_ov and mae_oos_rg < 0.075,
        f"Fig. 2 & permeability sensitivity audit (55 pts / 48 plotted): nominal={mae_all:.3f}D (48-pt {mae48_all:.3f}D); "
        f"exact EPS={mae_eps_all:.3f}D (sm {mae_eps_sm:.3f}, rg {mae_eps_rg:.3f}); "
        f"2-eq w/ 0.13kPa={mae_2eq_all:.3f}D (sm {mae_2eq_sm:.3f}, rg {mae_2eq_rg:.3f}; 48-pt {mae48_2eq_all:.3f}D); "
        f"exp-int={mae_exp_all:.3f}D (sm {mae_exp_sm:.3f}, rg {mae_exp_rg:.3f}); "
        f"local-k(Pg)={mae55_lk:.3f}D (48-pt {mae48_lk:.3f}D), no-Klinkenberg 48-pt={mae48_nk:.3f}D; "
        f"measured 27kPa override (obs 174.6 vs ansatz {T_ansatz_27_sm:.1f} taps)={mae_ov27_all:.3f}D "
        f"(sm {mae_ov27_sm:.3f}, rg {mae_ov27_rg:.3f}; 48-pt {mae48_ov27_all:.3f}D; peak preserved {hc_2p7_eps:.2f}>{hc_27_ov:.2f}D); "
        f"smooth-only fit (0.80ms, 105mm) OOS rough={mae_oos_rg:.3f}D"
    )

    # 4A-fig2. Round 3: Full intermediate-pressure validation against ALL points of PRL fig2.eps
    # (+ PRE Figure8.eps 40 kPa) WITHOUT intermediate fitting, plus Part-II |I2(55)| physical diagnostic
    dPb_map = {P: abs(sols[P]["Pb"].min() - sols[P]["P0"]) / P_w for P in pressures_kPa}
    I2_55_101 = abs(ints[101.0][1][i55])
    rg_prl_pts = MOBIUS_FIG2_PRL_EPS["rough"]
    sm_prl_pts = MOBIUS_FIG2_PRL_EPS["smooth"]
    sm_all_pts = [sm_prl_pts[0], MOBIUS_FIG2_PRE_SMOOTH_40, sm_prl_pts[1], sm_prl_pts[2]]
    sm_prl_2eq = solve_exact_2eq(sm_prl_pts[-1][1], sm_prl_pts[0][1])
    rg_prl_2eq = solve_exact_2eq(rg_prl_pts[-1][1], rg_prl_pts[0][1])

    def fig2_mre(pts, dz_v, c_a):
        return 100.0 * float(np.mean([
            abs((Delta_H / dz_v) * (1.0 + c_a * dPb_map[P]) - T_obs) / T_obs
            for P, T_obs in pts
        ]))

    rg_nom_rel = {P: float(100.0 * ((Delta_H / rg_nom[0]) * (1.0 + rg_nom[1] * dPb_map[P]) - T_obs) / T_obs) for P, T_obs in rg_prl_pts}
    sm_nom_rel = {P: float(100.0 * ((Delta_H / sm_nom[0]) * (1.0 + sm_nom[1] * dPb_map[P]) - T_obs) / T_obs) for P, T_obs in sm_all_pts}
    mre_rg_nom = fig2_mre(rg_prl_pts, *rg_nom)
    mre_sm3_nom = fig2_mre(sm_prl_pts, *sm_nom)
    mre_sm4_nom = fig2_mre(sm_all_pts, *sm_nom)
    mre_rg_2eq = fig2_mre(rg_prl_pts, *rg_prl_2eq)
    mre_sm3_2eq = fig2_mre(sm_prl_pts, *sm_prl_2eq)
    mre_sm4_2eq = fig2_mre(sm_all_pts, *sm_prl_2eq)
    # Diagnostic Part-II landing-cushion |I2(55)| proxy (still 2-endpoint anchored ONLY, zero intermediate fit)
    c2_rg_diag = rg_prl_pts[0][1] / rg_prl_pts[-1][1] - 1.0
    c2_sm_diag = sm_prl_pts[0][1] / sm_prl_pts[-1][1] - 1.0
    rg_i2_rel = {P: float(100.0 * (rg_prl_pts[-1][1] * (1.0 + c2_rg_diag * abs(ints[P][1][i55]) / I2_55_101) - T_obs) / T_obs) for P, T_obs in rg_prl_pts}
    sm_i2_rel = {P: float(100.0 * (sm_prl_pts[-1][1] * (1.0 + c2_sm_diag * abs(ints[P][1][i55]) / I2_55_101) - T_obs) / T_obs) for P, T_obs in sm_all_pts}
    mre_rg_i2 = float(np.mean([abs(v) for v in rg_i2_rel.values()]))
    mre_sm3_i2 = float(np.mean([abs(sm_i2_rel[P]) for P, _ in sm_prl_pts]))
    check(
        abs(mre_rg_nom - 33.4) < 0.2 and abs(mre_sm3_nom - 57.5) < 0.2 and abs(mre_sm4_nom - 60.9) < 0.2
        and abs(mre_rg_2eq - 31.7) < 0.2 and abs(mre_rg_i2 - 8.8) < 0.2 and abs(sm_i2_rel[27.0] - 119.5) < 0.5,
        f"Full PRL Fig. 2 intermediate-pressure validation (zero intermediate fit): "
        f"rough 5-pt (101,47,13,6.7,0.13 kPa) nominal rel err={[round(rg_nom_rel[P],1) for P,_ in rg_prl_pts]}% "
        f"(MRE={mre_rg_nom:.1f}%, 2-eq EPS={mre_rg_2eq:.1f}%); smooth 4-pt (101,40[PRE],27,0.13 kPa) rel err="
        f"{[round(sm_nom_rel[P],1) for P,_ in sm_all_pts]}% (3-pt PRL MRE={mre_sm3_nom:.1f}% / 2-eq {mre_sm3_2eq:.1f}%, "
        f"4-pt={mre_sm4_nom:.1f}% / 2-eq {mre_sm4_2eq:.1f}%); Part-II |I2(55)| 2-endpoint diagnostic cuts rough MRE "
        f"{mre_rg_2eq:.1f}%->{mre_rg_i2:.1f}% ({[round(rg_i2_rel[P],1) for P,_ in rg_prl_pts]}%) while smooth 27 kPa remains "
        f"{sm_i2_rel[27.0]:+.1f}% (3-pt MRE {mre_sm3_i2:.1f}%)"
    )

    # 4A-sens. Round 3: Out-of-sample Fig. 3 sensitivity comparing 2-endpoint vs all-PRL-Fig.-2-fitted (dz_vac, c_air)
    def fit_fig2_all(pts, mode):
        xs = np.array([dPb_map[P] for P, _ in pts])
        ys = np.array([T for _, T in pts])
        if mode == "ols_T":
            A, B = np.linalg.lstsq(np.column_stack([np.ones_like(xs), xs]), ys, rcond=None)[0]
            return Delta_H / float(A), float(B / A)
        if mode == "rel_T":
            A, B = np.linalg.lstsq(np.column_stack([1.0 / ys, xs / ys]), np.ones_like(ys), rcond=None)[0]
            return Delta_H / float(A), float(B / A)
        if mode == "log_T":
            # Deterministic grid + Gauss-Newton polish minimizing sum (log(A + B*x) - log(y))^2
            A, B = np.linalg.lstsq(np.column_stack([1.0 / ys, xs / ys]), np.ones_like(ys), rcond=None)[0]
            A, B = float(A), float(B)
            for _ in range(30):
                pred = A + B * xs
                res = np.log(pred) - np.log(ys)
                J = np.column_stack([1.0 / pred, xs / pred])
                step = np.linalg.lstsq(J, -res, rcond=None)[0]
                A += float(step[0])
                B += float(step[1])
                if abs(step[0]) + abs(step[1]) < 1e-12:
                    break
            return Delta_H / A, B / A
        raise ValueError(mode)

    def score_fig3_mode(sm_p, rg_p, tau, lam):
        m48, sm48, rg48 = eval_fig3_suite(sm_p, rg_p, tau=tau, lam=lam, include_vac=False)
        m55, sm55, rg55 = eval_fig3_suite(sm_p, rg_p, tau=tau, lam=lam, include_vac=True)
        pk_v = [pred_hc(P, 0.049, *sm_p, tau=tau, lam=lam) for P in [101.0, 27.0, 2.7, 0.67, 0.13]]
        pk_ok = (pk_v[0] < pk_v[1] < pk_v[2]) and (pk_v[2] > pk_v[3] > pk_v[4])
        # State accuracy on 48 plotted / 55 total
        ok48 = tot48 = ok55 = tot55 = 0
        for cdict, (dz_v, c_a) in [(MOBIUS_FIG3_SMOOTH, sm_p), (MOBIUS_FIG3_ROUGH, rg_p)]:
            for P, pts in cdict.items():
                for r_rho, h_obs in pts:
                    h_p = pred_hc(P, r_rho, dz_v, c_a, tau=tau, lam=lam)
                    for h_t in np.arange(0.1, 2.2, 0.2):
                        s_ok = int((h_t < h_p) == (h_t < h_obs))
                        ok55 += s_ok
                        tot55 += 1
                        if P != 0.13:
                            ok48 += s_ok
                            tot48 += 1
        return m48, 100.0 * ok48 / tot48, m55, 100.0 * ok55 / tot55, pk_ok

    sm_ols, rg_ols = fit_fig2_all(sm_prl_pts, "ols_T"), fit_fig2_all(rg_prl_pts, "ols_T")
    sm_log, rg_log = fit_fig2_all(sm_prl_pts, "log_T"), fit_fig2_all(rg_prl_pts, "log_T")
    sm_rel, rg_rel = fit_fig2_all(sm_prl_pts, "rel_T"), fit_fig2_all(rg_prl_pts, "rel_T")
    ols_fix = score_fig3_mode(sm_ols, rg_ols, tau_drag, lam_c)
    log_fix = score_fig3_mode(sm_log, rg_log, tau_drag, lam_c)
    rel_fix = score_fig3_mode(sm_rel, rg_rel, tau_drag, lam_c)
    ols_adp = score_fig3_mode(sm_ols, rg_ols, 1.10e-3, 85.0e-3)
    log_adp = score_fig3_mode(sm_log, rg_log, 1.20e-3, 95.0e-3)
    rel_adp = score_fig3_mode(sm_rel, rg_rel, 1.40e-3, 65.0e-3)
    check(
        abs(ols_fix[0] - 0.168) < 0.002 and ols_fix[4] and abs(log_fix[0] - 0.181) < 0.002 and log_fix[4]
        and abs(rel_fix[0] - 0.214) < 0.002 and (not rel_fix[4])
        and abs(ols_adp[0] - 0.141) < 0.002 and ols_adp[4]
        and abs(log_adp[0] - 0.140) < 0.002 and log_adp[4]
        and abs(rel_adp[0] - 0.138) < 0.002 and rel_adp[4]
        and abs(ols_adp[1] - 94.1) < 0.2 and abs(log_adp[1] - 94.1) < 0.2 and abs(rel_adp[1] - 94.1) < 0.2,
        f"All-PRL-Fig.2 calibration sensitivity on Fig. 3 (48-pt / 55-pt MAE): "
        f"OLS-T sm=({sm_ols[0]*1e3:.3f}mm,{sm_ols[1]:.2f}) rg=({rg_ols[0]*1e3:.3f}mm,{rg_ols[1]:.2f}) [Fig.2 MRE sm={fig2_mre(sm_prl_pts,*sm_ols):.1f}%,rg={fig2_mre(rg_prl_pts,*rg_ols):.1f}%] "
        f"=> fixed {ols_fix[0]:.3f}D/{ols_fix[2]:.3f}D ({ols_fix[1]:.1f}%/{ols_fix[3]:.1f}%, pk={ols_fix[4]}), re-adapted(1.10ms,85mm) {ols_adp[0]:.3f}D/{ols_adp[2]:.3f}D ({ols_adp[1]:.1f}%/{ols_adp[3]:.1f}%, pk={ols_adp[4]}); "
        f"Log-T sm=({sm_log[0]*1e3:.3f}mm,{sm_log[1]:.2f}) rg=({rg_log[0]*1e3:.3f}mm,{rg_log[1]:.2f}) [Fig.2 MRE sm={fig2_mre(sm_prl_pts,*sm_log):.1f}%,rg={fig2_mre(rg_prl_pts,*rg_log):.1f}%] "
        f"=> fixed {log_fix[0]:.3f}D/{log_fix[2]:.3f}D ({log_fix[1]:.1f}%/{log_fix[3]:.1f}%, pk={log_fix[4]}), re-adapted(1.20ms,95mm) {log_adp[0]:.3f}D/{log_adp[2]:.3f}D ({log_adp[1]:.1f}%/{log_adp[3]:.1f}%, pk={log_adp[4]}); "
        f"Rel-T sm=({sm_rel[0]*1e3:.3f}mm,{sm_rel[1]:.2f}) rg=({rg_rel[0]*1e3:.3f}mm,{rg_rel[1]:.2f}) [Fig.2 MRE sm={fig2_mre(sm_prl_pts,*sm_rel):.1f}%,rg={fig2_mre(rg_prl_pts,*rg_rel):.1f}%] "
        f"=> fixed {rel_fix[0]:.3f}D/{rel_fix[2]:.3f}D ({rel_fix[1]:.1f}%/{rel_fix[3]:.1f}%, pk={rel_fix[4]}), re-adapted(1.40ms,65mm) {rel_adp[0]:.3f}D/{rel_adp[2]:.3f}D ({rel_adp[1]:.1f}%/{rel_adp[3]:.1f}%, pk={rel_adp[4]})"
    )

    # 4B. Request 2 cross-test: applying smooth-cell constants to the rough cell (55 pts and 48 plotted)
    mae_x_all, mae_x_sm, mae_x_rg = eval_fig3_suite(sm_nom, sm_nom, include_vac=True)
    mae48_x_all, mae48_x_sm, mae48_x_rg = eval_fig3_suite(sm_nom, sm_nom, include_vac=False)
    check(
        abs(mae_x_rg - 0.502) < 0.002 and abs(mae_x_all - 0.260) < 0.002
        and abs(mae48_x_rg - 0.603) < 0.002 and abs(mae48_x_all - 0.289) < 0.002,
        f"Smooth-applied-to-rough cross-test: 55-pt rough MAE jumps {mae_rg:.3f}D -> {mae_x_rg:.3f}D "
        f"(overall {mae_all:.3f}D -> {mae_x_all:.3f}D); 48-plotted rough MAE jumps {mae48_rg:.3f}D -> {mae48_x_rg:.3f}D "
        f"(overall {mae48_all:.3f}D -> {mae48_x_all:.3f}D), showing wall-specific convective inputs are essential"
    )

    # 4C. Non-monotonic smooth-cell sinking peak at 2.7 kPa
    hc_peaks = {P: pred_hc(P, 0.049, *sm_nom, incomp=False) for P in [101.0, 27.0, 2.7, 0.67, 0.13]}
    check(
        hc_peaks[101.0] < hc_peaks[27.0] < hc_peaks[2.7] and hc_peaks[2.7] > hc_peaks[0.67] > hc_peaks[0.13],
        f"Non-monotonic smooth-cell peak at 2.7 kPa: hc(0.049)/D = "
        f"101:{hc_peaks[101.0]:.2f} < 27:{hc_peaks[27.0]:.2f} < 2.7:{hc_peaks[2.7]:.2f} > 0.67:{hc_peaks[0.67]:.2f} > 0.13:{hc_peaks[0.13]:.2f}"
    )

    # 4D. Requests 1a & 1b: Internal Model Ablations (NOT attributed to Mobius et al. or GGG 2023!)
    # Evaluate BOTH on 48 plotted fig3.eps markers (528 states) and on all 55 pts incl. 7 caption 0.13 kPa pts (605 states)
    def score_ablations(include_vac):
        sm_o, rg_o, sm_i, rg_i, sm_n, rg_n = [], [], [], [], [], []
        ok_o = ok_i = ok_n = tot = 0
        for cdict, (dz_v, c_a), lo, li, ln in [
            (MOBIUS_FIG3_SMOOTH, sm_nom, sm_o, sm_i, sm_n),
            (MOBIUS_FIG3_ROUGH,  rg_nom, rg_o, rg_i, rg_n),
        ]:
            for P, pts in cdict.items():
                if (not include_vac) and P == 0.13:
                    continue
                for r_rho, h_obs in pts:
                    h_our = pred_hc(P, r_rho, dz_v, c_a, incomp=False)
                    h_inc = pred_hc(P, r_rho, dz_v, c_a, incomp=True)
                    lo.append(abs(h_our - h_obs))
                    li.append(abs(h_inc - h_obs))
                    ln.append(abs(0.0 - h_obs))
                    for h_t in np.arange(0.1, 2.2, 0.2):
                        true_sink = (h_t < h_obs)
                        ok_o += int((h_t < h_our) == true_sink)
                        ok_i += int((h_t < h_inc) == true_sink)
                        ok_n += int((h_t < 0.0) == true_sink)
                        tot += 1
        return (
            (float(np.mean(sm_o + rg_o)), float(np.mean(sm_o)), float(np.mean(rg_o)), ok_o),
            (float(np.mean(sm_i + rg_i)), float(np.mean(sm_i)), float(np.mean(rg_i)), ok_i),
            (float(np.mean(sm_n + rg_n)), float(np.mean(sm_n)), float(np.mean(rg_n)), ok_n),
            tot,
        )

    o48, i48, n48, tot48 = score_ablations(include_vac=False)
    o55, i55_s, n55, tot55 = score_ablations(include_vac=True)
    check(
        o48[0] < 0.15 and o48[2] < 0.08 and o48[3] == 493 and i48[3] == 484 and n48[3] == 426 and tot48 == 528
        and o55[0] < 0.14 and o55[2] < 0.07 and o55[3] == 569 and i55_s[3] == 546 and n55[3] == 503 and tot55 == 605,
        f"Mobius Fig. 3 vs Internal Ablations — 48 plotted markers (528 states): "
        f"PDE={o48[0]:.3f}D (sm {o48[1]:.3f}, rg {o48[2]:.3f}; {o48[3]}/{tot48}={100*o48[3]/tot48:.1f}%) "
        f"< Incomp Ablation={i48[0]:.3f}D (sm {i48[1]:.3f}, rg {i48[2]:.3f}; {i48[3]}/{tot48}={100*i48[3]/tot48:.1f}%) "
        f"< Null (hc=D)={n48[0]:.3f}D (sm {n48[1]:.3f}, rg {n48[2]:.3f}; {n48[3]}/{tot48}={100*n48[3]/tot48:.1f}%); "
        f"55 pts incl. 7 caption 0.13 kPa pts (605 states): "
        f"PDE={o55[0]:.3f}D (sm {o55[1]:.3f}, rg {o55[2]:.3f}; {o55[3]}/{tot55}={100*o55[3]/tot55:.1f}%) "
        f"< Incomp={i55_s[0]:.3f}D (sm {i55_s[1]:.3f}, rg {i55_s[2]:.3f}; {i55_s[3]}/{tot55}={100*i55_s[3]/tot55:.1f}%) "
        f"< Null={n55[0]:.3f}D (sm {n55[1]:.3f}, rg {n55[2]:.3f}; {n55[3]}/{tot55}={100*n55[3]/tot55:.1f}%)"
    )

    # -------------------------------------------------------------------------
    # SECTION 5: Pillar 3 Cross-Experiment Air-vs-Dry & Multi-Mechanism Map
    # -------------------------------------------------------------------------
    print("\n--- SECTION 5: Pillar 3 Cross-Experiment Dimensionless Regime Boundaries ---")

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

    def calc_pi_air(d_s, rho_s, H, phi, f, Gam, P0):
        eps = 1.0 - phi
        k0 = eps ** 3 * d_s ** 2 / (180.0 * phi ** 2)
        dp = (2.0 / 3.0) * (eps / phi) * d_s
        k = k0 * (1.0 + 4.6 * lam_atm * (P_atm / P0) / dp)
        om = 2.0 * math.pi * f
        v_to = (Gam * g / om) * math.sqrt(1.0 - 1.0 / Gam ** 2)
        Pi_w = P0 / (phi * rho_s * g * H)
        Psi_0 = eta_g * v_to / (k * phi * rho_s * g)
        return Pi_w, Psi_0, min(Pi_w, Psi_0)

    air_cls_ok = 0
    for name, d_s, rho_s, H, phi, f, Gam, P0, obs_air in experiments:
        _, _, Pi_air = calc_pi_air(d_s, rho_s, H, phi, f, Gam, P0)
        air_cls_ok += int((Pi_air >= 0.5) == obs_air)
    # Additional check on Mobius PRE 2005 Fig. 9 glass grain-size sweep (d = 0.25, 0.5, 1.0, 2.0 mm) & 2.0 mm tapioca
    pi_pre_glass = [calc_pi_air(ds, 2500.0, 0.085, 0.55, 13.0, 5.0, 101.0e3)[2] for ds in [0.25e-3, 0.5e-3, 1.0e-3, 2.0e-3]]
    pi_pre_tap = calc_pi_air(2.0e-3, 1200.0, 0.085, 0.55, 13.0, 5.0, 101.0e3)[2]
    check(
        air_cls_ok == len(experiments) and pi_pre_glass[0] > pi_pre_glass[1] > 0.45 and pi_pre_glass[3] < 0.20,
        f"Zero-parameter Air-vs-Dry Pi_air=min(Pi_w, Psi_0) >= 0.5 separates {air_cls_ok}/{len(experiments)} (100%) "
        f"landmark regimes; Mobius PRE 2005 Fig. 9 glass (0.25,0.5,1,2 mm) Pi_air={[round(x,2) for x in pi_pre_glass]} "
        f"(2 mm tapioca crossover={pi_pre_tap:.2f})"
    )

    # Schroter 15 Hz A=3.25 d_L zero-parameter completely inelastic (e_bed=0) bouncing-ball dynamics
    # in the exact Fig. 9 (gran_temp.ps) frame (z=0 at lowest plate position, z_p(t)=A*(1+sin(omega*t)))
    dL_s = 2.38e-3
    A_s = 3.25 * dL_s
    om_s = 2.0 * math.pi * 15.0
    Gam_s = A_s * om_s ** 2 / g
    t0_s = math.asin(1.0 / Gam_s) / om_s
    z_to_dL = (A_s * (1.0 + 1.0 / Gam_s)) / dL_s
    v_to_s = A_s * om_s * math.sqrt(1.0 - 1.0 / Gam_s ** 2)
    dz_ballistic_dL = (v_to_s ** 2 / (2.0 * g)) / dL_s
    z_apex_dL = z_to_dL + dz_ballistic_dL
    # Integrate steady-state e_bed=0 inelastic bouncing ball over 60 cycles (drop first 20)
    dt_bb = 5e-5
    t_bb, z_bb, v_bb, fl_bb = t0_s, z_to_dL * dL_s, v_to_s, True
    z_ss_samples = []
    for _ in range(int(4.0 / dt_bb)):
        t_bb += dt_bb
        zp_bb = A_s * (1.0 + math.sin(om_s * t_bb))
        vp_bb = A_s * om_s * math.cos(om_s * t_bb)
        ap_bb = -A_s * om_s ** 2 * math.sin(om_s * t_bb)
        if fl_bb:
            v_new = v_bb - g * dt_bb
            z_new = z_bb + 0.5 * (v_bb + v_new) * dt_bb
            if z_new <= zp_bb:
                z_new, v_new, fl_bb = zp_bb, vp_bb, False
            z_bb, v_bb = z_new, v_new
        else:
            z_bb, v_bb = zp_bb, vp_bb
            if ap_bb < -g:
                fl_bb = True
        if t_bb > 1.33:
            z_ss_samples.append(z_bb / dL_s)
    z_base_mean_dL = float(np.mean(z_ss_samples))
    z_com_est_dL = z_base_mean_dL + 1.0  # +1 d_L half-bed offset for 2 monolayers (1 d_L large + 1 d_L small)
    check(
        10.5 < dz_ballistic_dL < 12.0 and 14.0 < z_apex_dL < 15.5 and 10.0 < z_com_est_dL < 12.0,
        f"Schroter 15 Hz A=3.25 d_L zero-param e_bed=0 bouncing-ball (Fig. 9 frame, z=0 lowest plate): "
        f"z_to={z_to_dL:.2f}, dz_ball={dz_ballistic_dL:.2f}, z_apex={z_apex_dL:.2f} d_L; "
        f"steady-state <z_base>={z_base_mean_dL:.2f} d_L (<z_COM>~{z_com_est_dL:.2f} d_L vs Fig. 9 MD COM arrows 10.90/13.80 d_L)"
    )

    # Schroter Fig. 8/11/12 wall-layer convection vs Enskog RBNE across w = 1.5, 2.0, 3.0
    ratios_conv_en = []
    for w, p_rig, p_per, vL, vS in SCHROTER_FIG11_CONV:
        dv = abs(vS) - abs(vL)
        x1 = 1.0 / (1.0 + w ** 3)
        r = enskog_general(3, 0.20, x1, w ** 3, w, 0.78, 0.78, 0.78, driven=True)
        ratios_conv_en.append(dv / abs(r["G_baro"]))
    check(ratios_conv_en[2] > ratios_conv_en[1] > ratios_conv_en[0],
          f"Schroter Fig. 8/11/12 convective-to-Enskog ratio dv/|G_baro| increases monotonically w=1.5,2,3: "
          f"{[round(x, 2) for x in ratios_conv_en]} (explaining rigid-wall RBNE->BNE flip at w=3 while periodic stays RBNE)")

    elapsed = time.time() - t_start
    print("\n" + "=" * 80)
    print(f"ALL {n_pass}/{n_pass} VERIFICATION ASSERTIONS PASSED in {elapsed:.2f} s!")
    print("=" * 80)


if __name__ == "__main__":
    main()
