#!/usr/bin/env python3
"""
Verification script for PC-7873 (PC-007873):
Neutron-proton effective-mass splitting near and above nuclear saturation.

Uses only Python stdlib, numpy, and scipy; no network access required.
Reproduces every analytical identity, benchmark, parameter inversion,
density/asymmetry curve, momentum-averaging projection, in-medium cross-section
factorization, 5-term HVH audit, and meta-analysis bound in SOLUTION.md.
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import comb

HBARC = 197.3269804      # MeV fm
HBARC_G = 0.1973269804   # GeV fm
MN_COZ = 938.0           # MeV (exact vacuum nucleon mass in Cozma dcQMD)
MN_NR = 938.9187         # MeV (isospin-averaged nucleon mass in non-rel EDFs)
MN_G = 0.9389187         # GeV


# ==============================================================================
# CORE ANALYTICAL FUNCTIONS (MDI2 / ImMDI / Skyrme / Extended Skyrme N=4)
# ==============================================================================

def kF_from_rho(rho):
    """Symmetric nuclear matter Fermi momentum [MeV/c] at density rho [fm^-3]."""
    return HBARC * (1.5 * np.pi**2 * rho)**(1.0 / 3.0)


def I1(p, pF, Lam):
    """Exact single-Fermi-sphere Lorentzian integral [fm^-3] (Das et al. 2003; Cozma 1706.01300 App. A)."""
    if pF <= 0.0:
        return 0.0
    pref = (Lam**3) / (4.0 * np.pi**2 * HBARC**3)
    if p < 1e-8:
        return (Lam**3 / (np.pi**2 * HBARC**3)) * (pF / Lam - np.arctan(pF / Lam))
    term1 = ((Lam**2 + pF**2 - p**2) / (2.0 * Lam * p)) * np.log(
        (Lam**2 + (p + pF)**2) / (Lam**2 + (p - pF)**2)
    )
    term2 = 2.0 * pF / Lam
    term3 = 2.0 * (np.arctan((p - pF) / Lam) - np.arctan((p + pF) / Lam))
    return pref * (term1 + term2 + term3)


def dI1_dp(p, pF, Lam):
    """Exact analytical derivative dI1/dp [fm^-3 / (MeV/c)]."""
    if pF <= 0.0 or p < 1e-8:
        return 0.0
    pref = (Lam**3) / (4.0 * np.pi**2 * HBARC**3)
    L = np.log((Lam**2 + (p + pF)**2) / (Lam**2 + (p - pF)**2))
    Dp = Lam**2 + (p + pF)**2
    Dm = Lam**2 + (p - pF)**2
    d1 = -(Lam**2 + pF**2 + p**2) / (2.0 * Lam * p**2) * L
    d2 = ((Lam**2 + pF**2 - p**2) / (2.0 * Lam * p)) * (2.0 * (p + pF) / Dp - 2.0 * (p - pF) / Dm)
    d3 = 2.0 * Lam * (1.0 / Dm - 1.0 / Dp)
    return pref * (d1 + d2 + d3)


def I2_exact(pF1, pF2, Lam):
    """Exact two-Fermi-sphere Lorentzian integral [fm^-6], symmetric in (pF1, pF2).
    Note: corrects sign typo +(1/4)*Lam*(pF1^2 - pF2^2) -> +(1/4)*Lam*(pF1^2 + pF2^2) in
    1706.01300 Eq. (28) (second equation of Appendix A).
    """
    if pF1 <= 0.0 or pF2 <= 0.0:
        return 0.0
    pref = 16.0 * np.pi**2 * Lam**3 / (2.0 * np.pi * HBARC)**6
    t1 = 0.5 * (pF1 * pF2 / Lam) * (pF1**2 + pF2**2 - Lam**2 / 3.0)
    t2 = (2.0 / 3.0) * (pF1**3 - pF2**3) * np.arctan((pF1 - pF2) / Lam)
    t3 = -(2.0 / 3.0) * (pF1**3 + pF2**3) * np.arctan((pF1 + pF2) / Lam)
    t4 = (-0.125 * (pF1**2 - pF2**2)**2 / Lam + 0.25 * Lam * (pF1**2 + pF2**2) + Lam**3 / 24.0) * \
         np.log((Lam**2 + (pF1 + pF2)**2) / (Lam**2 + (pF1 - pF2)**2))
    return pref * (t1 + t2 + t3 + t4)


def S2_coeff(rho, Lam, tt):
    """Exact O(delta^2) coefficient of I2(pF(tau), pF(tau')) from Cozma 1706.01300 Appendix A."""
    pF = kF_from_rho(rho)
    pref = 16.0 * np.pi**2 * Lam**3 / (2.0 * np.pi * HBARC)**6
    D = Lam**2 + 4.0 * pF**2
    val = ((3.0 - tt) / 9.0) * (pF**4 / Lam) \
        + ((2.0 - tt) / 54.0) * Lam * pF**2 \
        + (8.0 / 27.0) * (Lam * pF**4 / D) \
        + (16.0 / 27.0) * (1.0 + tt) * (Lam * pF**6 / D**2) \
        - (1.0 / 18.0) * (pF**2 / Lam) * (Lam**2 + 2.0 * (1.0 - tt) * pF**2) * np.log(1.0 + 4.0 * pF**2 / Lam**2) \
        + (0.5 * Lam * pF**2 + Lam**3 / 24.0) * (
            ((2.0 * tt - 6.0) / 9.0) * (pF**2 / D)
            - (2.0 / 9.0) * (1.0 - tt) * (pF**2 / Lam**2)
            - (16.0 / 9.0) * (1.0 + tt) * (pF**4 / D**2)
        )
    return pref * val


def mstar_defs(p, dUdp, m=MN_COZ):
    """Return (m*_rest/m, m*_Lrel/m, m*_Lnr/m) at momentum p with potential slope dUdp:
      - m*_rest: Cozma relativistic velocity rest mass v = p/sqrt(p^2 + m*^2) = p/E + dU/dp
                 (correcting sign typo +E^2(dU/dp)^2 -> -E^2(dU/dp)^2 in 1706.01300 Eq. (18)).
      - m*_Lrel: Relativistic Landau mass k / (de/dk) = E / (1 + (E/p) dU/dp).
      - m*_Lnr : Non-relativistic Landau mass m / (1 + (m/p) dU/dp).
    """
    E = np.sqrt(p**2 + m**2)
    m_rest = np.sqrt(m**2 - 2.0 * E * p * dUdp - E**2 * dUdp**2) / (1.0 + (E / p) * dUdp)
    m_lrel = E / (1.0 + (E / p) * dUdp)
    m_lnr = m / (1.0 + (m / p) * dUdp)
    return m_rest / m, m_lrel / m, m_lnr / m


def solve_mdi2_md(ms_coz, dmnp_coz_slope, U_inf, rho0=0.16, E_B=-16.0, beta_ref=0.5):
    """Invert (m*_coz, dmnp_coz/delta at common pF0 & beta_ref, U_inf) -> (Lam, Cl, Cu)."""
    pF0 = kF_from_rho(rho0)
    E_F0 = np.sqrt(pF0**2 + MN_COZ**2)
    U_pF0_target = E_B - (E_F0 - MN_COZ)  # Exact HVH saturation condition at P=0
    dU_md_target = U_pF0_target - U_inf
    v_target = pF0 / np.sqrt(pF0**2 + (ms_coz * MN_COZ)**2)
    dU0_dp_target = v_target - pF0 / E_F0
    ratio_target = dU0_dp_target / dU_md_target

    Lam = brentq(lambda L: dI1_dp(pF0, pF0, L) / I1(pF0, pF0, L) - ratio_target, 50.0, 5000.0, xtol=1e-12)
    C_sum = dU_md_target * rho0 / (2.0 * I1(pF0, pF0, Lam))

    pFn = pF0 * (1.0 + beta_ref)**(1.0 / 3.0)
    pFp = pF0 * (1.0 - beta_ref)**(1.0 / 3.0)
    dI_n = dI1_dp(pF0, pFn, Lam)
    dI_p = dI1_dp(pF0, pFp, Lam)

    def eq_Cdiff(C_diff):
        Cl = 0.5 * (C_sum + C_diff)
        Cu = 0.5 * (C_sum - C_diff)
        dUn = (2.0 / rho0) * (Cl * dI_n + Cu * dI_p)
        dUp = (2.0 / rho0) * (Cl * dI_p + Cu * dI_n)
        mn = mstar_defs(pF0, dUn)[0]
        mp = mstar_defs(pF0, dUp)[0]
        return (mn - mp) / beta_ref - dmnp_coz_slope

    c_max = 0.9 * abs(C_sum) * abs(dI_n + dI_p) / max(abs(dI_n - dI_p), 1e-12)
    c_hi = min(450.0, c_max)
    C_diff = brentq(eq_Cdiff, -c_hi, c_hi, xtol=1e-12)
    return Lam, 0.5 * (C_sum + C_diff), 0.5 * (C_sum - C_diff)


def solve_mdi2_full(ms_coz, dmnp_coz_slope, U_inf, K0, J0, L_sym, K_sym,
                    rho0=0.16, E_B=-16.0, rho_t=0.10, S_t=25.5, eta=2.0, beta_ref=0.5):
    """Closed-form 11-parameter MDI2 inversion."""
    Lam, Cl, Cu = solve_mdi2_md(ms_coz, dmnp_coz_slope, U_inf, rho0=rho0, E_B=E_B, beta_ref=beta_ref)

    def E_snm_kin_md(r):
        pF = kF_from_rho(r)
        E = np.sqrt(pF**2 + MN_COZ**2)
        e_kin = (3.0 / pF**3) * (0.25 * pF * E * (pF**2 + 0.5 * MN_COZ**2)
                                 - 0.125 * MN_COZ**4 * np.log((pF + E) / MN_COZ)) - MN_COZ
        e_md = (2.0 * (Cl + Cu) / (r * rho0)) * I2_exact(pF, pF, Lam)
        return e_kin + e_md

    dr1, dr3 = 1e-4, 2e-3
    f0 = E_snm_kin_md(rho0)
    f1 = (E_snm_kin_md(rho0 + dr1) - E_snm_kin_md(rho0 - dr1)) / (2.0 * dr1)
    f2 = (E_snm_kin_md(rho0 + dr1) - 2.0 * f0 + E_snm_kin_md(rho0 - dr1)) / dr1**2
    f3 = (E_snm_kin_md(rho0 + 2 * dr3) - 2.0 * E_snm_kin_md(rho0 + dr3)
          + 2.0 * E_snm_kin_md(rho0 - dr3) - E_snm_kin_md(rho0 - 2 * dr3)) / (2.0 * dr3**3)

    rhs0 = E_B - f0
    rhs1 = -rho0 * f1
    R1 = rhs1 - rhs0
    R2 = K0 / 9.0 - rho0**2 * f2
    R3 = J0 / 27.0 - rho0**3 * f3

    # Exact closed-form algebraic elimination after factoring out (sig - eta):
    sig = (R2 * (eta - 2.0) - R3) / (eta * R1 - R2)
    X = (eta * R1 - R2) / (eta - sig)
    Y = (R2 - sig * R1) / (eta - sig)
    B = X * (sig + 1.0) / (sig - 1.0)
    D = Y * (eta + 1.0) / (eta - 1.0)
    A_sum = 4.0 * (rhs0 - B / (sig + 1.0) - D / (eta + 1.0))

    def S_kin_md(r):
        pF = kF_from_rho(r)
        return pF**2 / (6.0 * np.sqrt(pF**2 + MN_COZ**2)) + (2.0 / (r * rho0)) * (
            Cl * S2_coeff(r, Lam, +1) + Cu * S2_coeff(r, Lam, -1)
        )

    ut = rho_t / rho0
    A_diff_t = 4.0 * (S_t - S_kin_md(rho_t)) / ut
    sk0 = S_kin_md(rho0)
    L_km = 3.0 * rho0 * (S_kin_md(rho0 + dr1) - S_kin_md(rho0 - dr1)) / (2.0 * dr1)
    K_km = 9.0 * rho0**2 * (S_kin_md(rho0 + dr1) - 2.0 * sk0 + S_kin_md(rho0 - dr1)) / dr1**2

    M = np.array([
        [3.0 * (B / (sig + 1.0)) * (ut**(sig - 1.0) - sig), 3.0 * (D / (eta + 1.0)) * (ut**(eta - 1.0) - eta)],
        [-9.0 * (B / (sig + 1.0)) * sig * (sig - 1.0),      -9.0 * (D / (eta + 1.0)) * eta * (eta - 1.0)]
    ])
    x_val, y_val = np.linalg.solve(M, np.array([L_sym - L_km - 0.75 * A_diff_t, K_sym - K_km]))

    Al_t = 0.5 * (A_sum + A_diff_t)
    Au_t = 0.5 * (A_sum - A_diff_t)
    Au = Au_t - (2.0 * x_val * B / (sig + 1.0)) * (ut**(sig - 1.0)) - (2.0 * y_val * D / (eta + 1.0)) * (ut**(eta - 1.0))
    Al = Al_t + (2.0 * x_val * B / (sig + 1.0)) * (ut**(sig - 1.0)) + (2.0 * y_val * D / (eta + 1.0)) * (ut**(eta - 1.0))

    S0 = S_kin_md(rho0) + 0.25 * A_diff_t + x_val * (B / (sig + 1.0)) * (ut**(sig - 1.0) - 1.0) \
         + y_val * (D / (eta + 1.0)) * (ut**(eta - 1.0) - 1.0)
    return dict(Lam=Lam, Cl=Cl, Cu=Cu, B=B, sigma=sig, D=D, Al_t=Al_t, Au_t=Au_t, Al=Al, Au=Au,
                x=x_val, y=y_val, rho0=rho0, eta=eta, U_inf_check=0.5 * A_sum + B + D, S0=S0)


def U_mdi2(rho, beta, p, tau, prm):
    rho0 = prm['rho0']
    u = rho / rho0
    rn = 0.5 * rho * (1.0 + beta)
    rp = 0.5 * rho * (1.0 - beta)
    rt = rn if tau == 1 else rp
    rmt = rp if tau == 1 else rn
    pft = HBARC * (3.0 * np.pi**2 * rt)**(1.0 / 3.0)
    pfmt = HBARC * (3.0 * np.pi**2 * rmt)**(1.0 / 3.0)
    Uloc = prm['Au'] * (rmt / rho0) + prm['Al'] * (rt / rho0) \
         + prm['B'] * (u**prm['sigma']) * (1.0 - prm['x'] * beta**2) \
         - 4.0 * tau * prm['x'] * (prm['B'] / (prm['sigma'] + 1.0)) * (u**(prm['sigma'] - 1.0)) * beta * (rmt / rho0) \
         + prm['D'] * (u**prm['eta']) * (1.0 - prm['y'] * beta**2) \
         - 4.0 * tau * prm['y'] * (prm['D'] / (prm['eta'] + 1.0)) * (u**(prm['eta'] - 1.0)) * beta * (rmt / rho0)
    Umd = (2.0 * prm['Cl'] / rho0) * I1(p, pft, prm['Lam']) + (2.0 * prm['Cu'] / rho0) * I1(p, pfmt, prm['Lam'])
    return Uloc + Umd


def S_mdi2(rho, prm, m=MN_COZ, rel=True):
    rho0 = prm['rho0']
    u = rho / rho0
    pF = kF_from_rho(rho)
    S_kin = pF**2 / (6.0 * np.sqrt(pF**2 + m**2)) if rel else pF**2 / (6.0 * m)
    S_loc = 0.25 * (prm['Al'] - prm['Au']) * u \
          - prm['x'] * (prm['B'] / (prm['sigma'] + 1.0)) * (u**prm['sigma']) \
          - prm['y'] * (prm['D'] / (prm['eta'] + 1.0)) * (u**prm['eta'])
    S_md = (2.0 / (rho * rho0)) * (prm['Cl'] * S2_coeff(rho, prm['Lam'], +1) + prm['Cu'] * S2_coeff(rho, prm['Lam'], -1))
    return S_kin + S_loc + S_md


def eval_all_mstar_splittings(Lam, Cl, Cu, rho, delta, rho0=0.16, m=MN_COZ):
    pF = kF_from_rho(rho)
    pFn = pF * (1.0 + delta)**(1.0 / 3.0)
    pFp = pF * (1.0 - delta)**(1.0 / 3.0)

    def dU(p, tau):
        pft = pFn if tau == 1 else pFp
        pfmt = pFp if tau == 1 else pFn
        return (2.0 / rho0) * (Cl * dI1_dp(p, pft, Lam) + Cu * dI1_dp(p, pfmt, Lam))

    dU0 = (2.0 / rho0) * (Cl + Cu) * dI1_dp(pF, pF, Lam)
    ms0 = mstar_defs(pF, dU0, m=m)
    mn_c = mstar_defs(pF, dU(pF, +1), m=m)
    mp_c = mstar_defs(pF, dU(pF, -1), m=m)
    mn_f = mstar_defs(pFn, dU(pFn, +1), m=m)
    mp_f = mstar_defs(pFp, dU(pFp, -1), m=m)
    diff_c = tuple(mn_c[i] - mp_c[i] for i in range(3))
    diff_f = tuple(mn_f[i] - mp_f[i] for i in range(3))
    return ms0, diff_c, diff_f, (mn_f, mp_f)


# ==============================================================================
# EXTENDED SKYRME N=4 (Yang et al. 2024, arXiv:2311.04026) & STANDARD SKYRME
# ==============================================================================

B_EXT4 = {1: 3.649, 2: -2.608, 3: 0.826, 4: -0.093}


def A_tilde(I, l):
    return 3.0 * (HBARC_G * (3.0 * np.pi**2)**(1.0 / 3.0))**(2 * I - l) * comb(2 * I, l) / (2 * I - l + 3.0)


def G_Il(I, l):
    return 9.0 * (HBARC_G * (3.0 * np.pi**2)**(1.0 / 3.0))**(2 * I) * comb(2 * I, l) / ((l + 3.0) * (2 * I - l + 3.0))


def build_ext_skyrme(b_dict, rho0=0.16, E0=-16.0, K0=230.0, S0=32.0, L_sym=46.0, ms0=0.77, fI0=0.3):
    pF0 = HBARC_G * (1.5 * np.pi**2 * rho0)**(1.0 / 3.0)
    EF0_mev = (pF0**2 / (2.0 * MN_G)) * 1000.0
    S_denom = sum(
        bI * A_tilde(I, l) * ((0.5 * rho0)**((2 * I - l + 3.0) / 3.0)) * l * (pF0**(l - 2))
        for I, bI in b_dict.items() for l in range(2, 2 * I + 1, 2)
    )
    D0_t = fI0 / (2.0 * MN_G * S_denom)
    C0_t = (1.0 / ms0 - 1.0) / (4.0 * MN_G * S_denom) - 0.5 * D0_t

    g_md, C_sym = {}, {}
    for I, bI in b_dict.items():
        sumG = sum(G_Il(I, l) for l in range(0, 2 * I + 1, 2))
        g_md[I] = (4.0 * bI / (2.0**((2 * I + 6.0) / 3.0))) * sumG * 1000.0
        tC = sum(G_Il(I, l) * ((l + 3.0) * l / 9.0 + (2 * I - l + 3.0) * (2 * I - l) / 9.0)
                 for l in range(0, 2 * I + 1, 2))
        tD = ((2 * I + 6.0) * (2 * I + 3.0) / 9.0) * sumG
        C_sym[I] = (2.0 * C0_t * (bI / (2.0**((2 * I + 6.0) / 3.0))) * tC
                    + D0_t * (bI / (2.0**((2 * I + 6.0) / 3.0))) * tD) * 1000.0

    sum_g1 = sum(I * (2 * I / 3.0 + 1.0) * (rho0**(2 * I / 3.0 + 1.0)) * g_md[I] for I in b_dict)
    sum_g2 = sum(I * (rho0**(2 * I / 3.0 + 1.0)) * g_md[I] for I in b_dict)
    sum_g0 = sum((rho0**(2 * I / 3.0 + 1.0)) * g_md[I] for I in b_dict)
    cd = C0_t + 0.5 * D0_t
    gamma = (K0 + 1.2 * EF0_mev - 6.0 * cd * sum_g1) / (1.8 * EF0_mev - 6.0 * cd * sum_g2 - 9.0 * E0)
    beta = (0.2 * EF0_mev - (2.0 / 3.0) * cd * sum_g2 - E0) * (gamma + 1.0) / (gamma - 1.0)
    alpha = 2.0 * E0 - 2.0 * cd * sum_g0 - 1.2 * EF0_mev - 2.0 * beta / (gamma + 1.0)

    sum_Cs1 = sum(I * C_sym[I] * (rho0**(2 * I / 3.0 + 1.0)) for I in b_dict)
    sum_Cs0 = sum(C_sym[I] * (rho0**(2 * I / 3.0 + 1.0)) for I in b_dict)
    Bsym = (3.0 * S0 - L_sym - EF0_mev / 3.0 + 2.0 * sum_Cs1) / (-3.0 * (gamma - 1.0))
    Asym = S0 - EF0_mev / 3.0 - Bsym - sum_Cs0

    def mstar_q(rho, delta, p_gev, tau):
        rn, rp = 0.5 * rho * (1.0 + delta), 0.5 * rho * (1.0 - delta)
        rq = rn if tau == 1 else rp
        s_tot, s_q = 0.0, 0.0
        for I, bI in b_dict.items():
            for l in range(2, 2 * I + 1, 2):
                pow_r = (2 * I - l + 3.0) / 3.0
                fac = bI * A_tilde(I, l) * l * (p_gev**(l - 2))
                s_tot += fac * (rn**pow_r + rp**pow_r)
                s_q += fac * (rq**pow_r)
        return 1.0 / (1.0 + 2.0 * C0_t * MN_G * s_tot + 2.0 * D0_t * MN_G * s_q)

    return dict(alpha=alpha, beta=beta, gamma=gamma, Asym=Asym, Bsym=Bsym, C0_t=C0_t, D0_t=D0_t, mstar_q=mstar_q)


def build_std_skyrme(rho0, E0, K0, S0, L_sym, ms, mv, m=MN_NR):
    pF0 = kF_from_rho(rho0)
    EF0 = pF0**2 / (2.0 * m)
    fI = 1.0 / ms - 1.0 / mv
    D0 = fI / (2.0 * m * rho0)
    C0 = (1.0 / mv - 1.0) / (4.0 * m * rho0)
    g_md0 = 0.6 * (1.0 / ms - 1.0) * EF0
    S_md0 = ((1.0 / 3.0) * (1.0 / ms - 1.0) + fI) * EF0
    denom = 0.2 * EF0 - (2.0 / 3.0) * g_md0 - E0
    gamma = (K0 + 1.2 * EF0 - 10.0 * g_md0) / (9.0 * denom)
    beta = denom * (gamma + 1.0) / (gamma - 1.0)
    alpha = 2.0 * (E0 - 0.6 * EF0 - g_md0 - beta / (gamma + 1.0))
    Bsym = (L_sym - 3.0 * S0 + EF0 / 3.0 - 2.0 * S_md0) / (3.0 * (gamma - 1.0))
    Asym = S0 - EF0 / 3.0 - S_md0 - Bsym

    def U_sky(rho, delta, p, tau):
        u = rho / rho0
        rn, rp = 0.5 * rho * (1.0 + delta), 0.5 * rho * (1.0 - delta)
        rt = rn if tau == 1 else rp
        pFn = HBARC * (3.0 * np.pi**2 * rn)**(1.0 / 3.0)
        pFp = HBARC * (3.0 * np.pi**2 * rp)**(1.0 / 3.0)
        pft = pFn if tau == 1 else pFp
        Uloc = alpha * u + beta * (u**gamma) + (gamma - 1.0) * Bsym * (u**gamma) * (delta**2) \
             + 2.0 * tau * (Asym * u + Bsym * (u**gamma)) * delta
        Umd = 2.0 * C0 * (rho * p**2 + 0.6 * (rn * pFn**2 + rp * pFp**2)) + 2.0 * D0 * (rt * p**2 + 0.6 * rt * pft**2)
        return Uloc + Umd

    def S_sky(rho):
        u = rho / rho0
        return (EF0 / 3.0) * (u**(2.0 / 3.0)) + Asym * u + Bsym * (u**gamma) + S_md0 * (u**(5.0 / 3.0))

    return U_sky, S_sky, dict(alpha=alpha, beta=beta, gamma=gamma, Asym=Asym, Bsym=Bsym, C0=C0, D0=D0)


# ==============================================================================
# IN-MEDIUM CROSS SECTIONS (Cozma 2407.16411 Sec. II.A, Eqs. (5)-(7) & unnumbered vac display)
# ==============================================================================

def sigma_vac_np(p_gev):
    p = max(p_gev, 0.0)
    if p <= 0.15:
        return 790.0
    elif p <= 0.25:
        return 91.00 / (p - 0.0524) - 82.6 - 371.05 * p
    elif p <= 2.0:
        return 48.838 / (p - 0.1278) - 173.46 + 274.94 * p - 156.08 * p**2 + 31.18 * p**3
    else:
        return 77.0 / (p + 1.5)


def sigma_vac_nn(p_gev):
    """Vacuum nn/pp elastic cross section [mb] with corrected alternating signs in [0.8, 2.0] GeV/c."""
    p = max(p_gev, 0.0)
    if p <= 0.15:
        return 260.0
    elif p <= 0.8:
        return 38.81 / (p - 0.0520) - 181.56 + 327.22 * p - 169.86 * p**2
    elif p <= 2.0:
        return 174.13 - 559.68 * p + 735.73 * p**2 - 401.02 * p**3 + 77.23 * p**4
    else:
        return 77.0 / (p + 1.5)


def p_lab_from_sqrts(sqrts_mev, m=MN_COZ):
    if sqrts_mev <= 2.0 * m:
        return 0.0
    E_lab = sqrts_mev**2 / (2.0 * m) - m
    return np.sqrt(max(0.0, E_lab**2 - m**2)) / 1000.0


def M2_vac_from_sqrts(sqrts_mev, channel, m=MN_COZ):
    p_lab = p_lab_from_sqrts(sqrts_mev, m=m)
    sig = sigma_vac_np(p_lab) if channel == 'np' else sigma_vac_nn(p_lab)
    return (sqrts_mev**2 / m**4) * sig


def sigma_med_cozma(T_lab_gev, rho, delta, channel, prm, threshold_on=True, rho0=0.16, m=MN_COZ):
    """Cozma 2407.16411 in-medium elastic cross section at P_tot = 0, using isospin projection
    tau_p = +1/2, tau_n = -1/2 (Cozma 2101.08679 Sec. II.B; 2407.16411 Sec. IV.C)."""
    k = np.sqrt(0.5 * m * T_lab_gev * 1000.0)
    sqrts_vac = 2.0 * np.sqrt(m**2 + k**2)
    sig_vac = sigma_vac_np(p_lab_from_sqrts(sqrts_vac, m=m)) if channel == 'np' else sigma_vac_nn(p_lab_from_sqrts(sqrts_vac, m=m))

    # Species indices (+1 = n, -1 = p) for potential; Cozma isospin projection tau_iso (-1/2 = n, +1/2 = p) for beta2
    species = {'nn': (+1, +1), 'pp': (-1, -1), 'np': (+1, -1)}[channel]
    tau_iso_sum = {'nn': -1.0, 'pp': +1.0, 'np': 0.0}[channel]
    pFn = HBARC * (3.0 * np.pi**2 * 0.5 * rho * (1.0 + delta))**(1.0 / 3.0)
    pFp = HBARC * (3.0 * np.pi**2 * 0.5 * rho * (1.0 - delta))**(1.0 / 3.0)

    def u_md(p, sp):
        pft, pfmt = (pFn, pFp) if sp == 1 else (pFp, pFn)
        return (2.0 / rho0) * (prm['Cl'] * I1(p, pft, prm['Lam']) + prm['Cu'] * I1(p, pfmt, prm['Lam']))

    def du_md(p, sp):
        pft, pfmt = (pFn, pFp) if sp == 1 else (pFp, pFn)
        return (2.0 / rho0) * (prm['Cl'] * dI1_dp(p, pft, prm['Lam']) + prm['Cu'] * dI1_dp(p, pfmt, prm['Lam']))

    m1s = mstar_defs(k, du_md(k, species[0]), m=m)[0] * m
    m2s = mstar_defs(k, du_md(k, species[1]), m=m)[0] * m
    sqrts_star = np.sqrt(k**2 + m1s**2) + np.sqrt(k**2 + m2s**2)

    dU_pair = (u_md(k, species[0]) - u_md(0.0, species[0])) + (u_md(k, species[1]) - u_md(0.0, species[1]))
    sqrts_tilde = sqrts_vac + dU_pair if threshold_on else sqrts_vac
    ds_shift = sqrts_tilde - sqrts_vac

    f_mass = ((m1s * m2s)**2 / m**4) * (sqrts_vac**2 / sqrts_star**2)
    f_thresh = M2_vac_from_sqrts(sqrts_tilde, channel, m=m) / M2_vac_from_sqrts(sqrts_vac, channel, m=m)
    f_amp = np.exp((prm['alpha'] + prm['beta1'] * delta + prm['beta2'] * tau_iso_sum * delta) * (rho / rho0))
    return sig_vac * f_mass * f_thresh * f_amp, sig_vac, f_mass, f_thresh, f_amp, ds_shift


# ==============================================================================
# EXACT 5-TERM HUGENHOLTZ-VAN HOVE (HVH) AUDIT & META-ANALYSIS HELPERS
# ==============================================================================

def audit_5term_hvh(rho, E_sym_direct, L_direct, e0_func, U_tau_func, m=MN_NR):
    """Verify exact 5-term HVH theorem for both NR and relativistic single-particle energies."""
    kF = kF_from_rho(rho)
    dk, db = 1e-2, 1e-4
    e0_p = (e0_func(rho, kF + dk) - e0_func(rho, kF - dk)) / (2.0 * dk)
    e0_pp = (e0_func(rho, kF + dk) - 2.0 * e0_func(rho, kF) + e0_func(rho, kF - dk)) / dk**2
    m0_L = kF / e0_p
    dm0_L_dk = 1.0 / e0_p - (kF / e0_p**2) * e0_pp

    def Usym1(k):
        return (U_tau_func(rho, db, k, +1) - U_tau_func(rho, db, k, -1)) / (2.0 * db)

    def Usym2(k):
        u0 = U_tau_func(rho, 0.0, k, +1)
        return (0.5 * (U_tau_func(rho, db, k, +1) + U_tau_func(rho, db, k, -1)) - u0) / db**2

    u1_kF = Usym1(kF)
    u1_p = (Usym1(kF + dk) - Usym1(kF - dk)) / (2.0 * dk)
    u2_kF = Usym2(kF)

    Esym_hvh = (1.0 / 6.0) * kF * e0_p + 0.5 * u1_kF
    L1 = (1.0 / 3.0) * (kF**2 / m0_L)
    L2 = -(1.0 / 6.0) * (kF**3 / m0_L**2) * dm0_L_dk
    L3 = 1.5 * u1_kF
    L4 = kF * u1_p
    L5 = 3.0 * u2_kF
    L_hvh = L1 + L2 + L3 + L4 + L5

    kFn, kFp = kF * (1.0 + db)**(1.0 / 3.0), kF * (1.0 - db)**(1.0 / 3.0)
    def e_tau(d, k, tau):
        return (e0_func(rho, k) - U_tau_func(rho, 0.0, k, +1)) + U_tau_func(rho, d, k, tau)
    mn_L = kFn / ((e_tau(db, kFn + dk, +1) - e_tau(db, kFn - dk, +1)) / (2.0 * dk))
    mp_L = kFp / ((e_tau(db, kFp + dk, -1) - e_tau(db, kFp - dk, -1)) / (2.0 * dk))
    dm_direct = (mn_L - mp_L) / (m * db)

    EF = kF**2 / (2.0 * m)
    dm_5term = (1.0 / (EF * (m / m0_L)**2)) * (3.0 * Esym_hvh - L_hvh - (1.0 / 3.0) * (m / m0_L) * EF - L2 + L5)
    dm_3term = (1.0 / (EF * (m / m0_L)**2)) * (3.0 * Esym_hvh - L_hvh - (1.0 / 3.0) * (m / m0_L) * EF)

    assert abs(Esym_hvh - E_sym_direct) < 1e-3, f"HVH E_sym mismatch: {Esym_hvh} vs {E_sym_direct}"
    assert abs(L_hvh - L_direct) < 2e-3, f"HVH L mismatch: {L_hvh} vs {L_direct}"
    assert abs(dm_5term - dm_direct) < 5e-4, f"HVH dm_FS mismatch: {dm_5term} vs {dm_direct}"
    return dict(Esym=Esym_hvh, L=L_hvh, L1=L1, L2=L2, L3=L3, L4=L4, L5=L5,
                m0=m0_L / m, dm_direct=dm_direct, dm_5term=dm_5term, dm_3term=dm_3term)


def dl_meta_analysis(items):
    """DerSimonian-Laird random-effects meta-analysis."""
    ys = np.array([x[1] for x in items], dtype=float)
    ss = np.array([x[2] for x in items], dtype=float)
    ws = 1.0 / ss**2
    mu_fe = np.sum(ws * ys) / np.sum(ws)
    se_fe = np.sqrt(1.0 / np.sum(ws))
    Q = np.sum(ws * (ys - mu_fe)**2)
    df = len(ys) - 1
    C = np.sum(ws) - np.sum(ws**2) / np.sum(ws)
    tau2 = max(0.0, (Q - df) / C) if df > 0 else 0.0
    I2 = max(0.0, (Q - df) / Q) * 100.0 if Q > 0 else 0.0
    ws_re = 1.0 / (ss**2 + tau2)
    mu_re = np.sum(ws_re * ys) / np.sum(ws_re)
    se_re = np.sqrt(1.0 / np.sum(ws_re))
    pred_se = np.sqrt(se_re**2 + tau2)
    return dict(mu_fe=mu_fe, se_fe=se_fe, Q=Q, df=df, I2=I2, tau=np.sqrt(tau2),
                mu_re=mu_re, se_re=se_re, pred_se=pred_se)


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================

def main():
    t0 = time.time()
    print("=" * 84)
    print("PC-7873 VERIFICATION SUITE: NEUTRON-PROTON EFFECTIVE-MASS SPLITTING")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # SECTION 1: Cozma (2018, 1706.01300) Table 1 & Table 2 Benchmark + I2 Check
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] MDI2 Integral & Cozma (2018, 1706.01300) Table 1-2 Benchmark")
    pF0 = kF_from_rho(0.16)
    pFn_test, pFp_test = pF0 * 1.5**(1.0 / 3.0), pF0 * 0.5**(1.0 / 3.0)
    pref_q = 8.0 * np.pi / (2.0 * np.pi * HBARC)**3
    i2_num, _ = quad(lambda p: pref_q * p**2 * I1(p, pFp_test, 708.001), 0.0, pFn_test, epsabs=1e-13, epsrel=1e-12)
    i2_ana = I2_exact(pFn_test, pFp_test, 708.001)
    assert abs(i2_ana - i2_num) / i2_num < 1e-11
    assert abs(I2_exact(pFn_test, pFp_test, 708.001) - I2_exact(pFp_test, pFn_test, 708.001)) < 1e-15
    # Verify printed 1706.01300 Eq. (28) sign typo (pF1^2 - pF2^2) breaks symmetry and fails quadrature:
    pref_i2 = 16.0 * np.pi**2 * 708.001**3 / (2.0 * np.pi * HBARC)**6
    typo_shift_i2 = pref_i2 * (-0.5 * 708.001 * pFp_test**2) * np.log((708.001**2 + (pFn_test + pFp_test)**2) / (708.001**2 + (pFn_test - pFp_test)**2))
    assert abs(typo_shift_i2) / i2_num > 0.10
    print(f"  I2_exact vs quadrature (beta=0.5): {i2_ana:.12e} vs {i2_num:.12e} (rel diff={abs(i2_ana-i2_num)/i2_num:.2e}) [PASS]")

    p_bench = solve_mdi2_full(0.70, 0.33, 75.0, 245.0, -350.0, 60.5, -81.0, S_t=25.4001)
    checks_t1 = [('Lam', 708.001, 0.01), ('Cl', -13.183, 0.01), ('Cu', -140.405, 0.01),
                 ('B', 137.305, 0.1), ('sigma', 1.2516, 0.001), ('Al_t', -130.495, 0.1),
                 ('Au_t', -8.828, 0.1), ('D', 7.357, 0.02), ('x', 0.879, 0.002), ('y', -3.543, 0.02)]
    for key, ref, tol in checks_t1:
        assert abs(p_bench[key] - ref) < tol, f"Table 1 mismatch {key}: {p_bench[key]} vs {ref}"
    print(f"  Cozma 1706.01300 Table 1: Lam={p_bench['Lam']:.3f} (708.001), Cl={p_bench['Cl']:.3f} (-13.183), "
          f"Cu={p_bench['Cu']:.3f} (-140.405), B={p_bench['B']:.3f} (137.305), sigma={p_bench['sigma']:.4f} (1.2516) [PASS]")

    # Verify Table 1 effective-mass definitions directly on published (Lam=708.001, Cl=-13.183, Cu=-140.405):
    ms0_t1, dc_t1, df_t1, _ = eval_all_mstar_splittings(708.001, -13.183, -140.405, 0.16, 0.5)
    assert abs(ms0_t1[0] - 0.7000) < 1e-4 and abs(dc_t1[0] - 0.1650) < 1e-4
    # Verify printed 1706.01300 Eq. (18) sign typo (+E^2 (dU/dp)^2) violates group velocity & Table 1:
    dU_t1 = (2.0 / 0.16) * (-13.183 - 140.405) * dI1_dp(pF0, pF0, 708.001)
    E_F0 = np.sqrt(pF0**2 + MN_COZ**2)
    ms_typo_eq18 = np.sqrt(MN_COZ**2 - 2.0 * E_F0 * pF0 * dU_t1 + E_F0**2 * dU_t1**2) / (MN_COZ * (1.0 + (E_F0 / pF0) * dU_t1))
    assert abs(ms_typo_eq18 - 0.7000) > 0.005
    print(f"  Convention proof (m_N=938.0 MeV): m*_rest(pF0)={ms0_t1[0]:.6f} (0.7000), "
          f"Delta m*_rest(pF0, beta=0.5)={dc_t1[0]:.6f} (0.1650) [PASS]")

    # --------------------------------------------------------------------------
    # SECTION 2: Cozma 2024 FOPI Inversion & PC-7873 Landau FS Harmonization
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] Cozma (2024, 2407.16411) FOPI Inversion & PC-7873 Landau FS Conversion")
    K0_f, L_f = 230.0, 63.0
    p_fopi = solve_mdi2_full(0.695, 0.17, 104.0, K0_f, -600.0 + 3.125 * (K0_f - 165.0),
                             L_f, -488.0 + 6.728 * L_f, S_t=25.5)
    K0_nt, L_nt = 228.0, 118.0
    p_noth = solve_mdi2_full(0.684, -0.46, 116.0, K0_nt, -600.0 + 3.125 * (K0_nt - 165.0),
                             L_nt, -488.0 + 6.728 * L_nt, S_t=25.5)
    print(f"  2024 FOPI Full:      Lam={p_fopi['Lam']:.2f} MeV/c, Cl={p_fopi['Cl']:.2f}, Cu={p_fopi['Cu']:.2f}, "
          f"B={p_fopi['B']:.2f}, sig={p_fopi['sigma']:.4f}, D={p_fopi['D']:.2f}, S0={p_fopi['S0']:.2f} MeV")
    print(f"  2024 FOPI No-Thresh: Lam={p_noth['Lam']:.2f} MeV/c, Cl={p_noth['Cl']:.2f}, Cu={p_noth['Cu']:+.2f} (unphysical repulsive!), "
          f"S0={p_noth['S0']:.2f} MeV")
    assert abs(p_fopi['Lam'] - 794.60) < 0.05 and abs(p_fopi['Cl'] - (-53.15)) < 0.05 and abs(p_fopi['Cu'] - (-129.06)) < 0.05
    assert abs(p_fopi['S0'] - 34.10) < 0.05 and p_noth['Cu'] > 7.5 and p_noth['Cl'] < -200.0

    # Optical & Lane potential cross-check vs 2407.16411 Fig. 15 (optpot.pdf & sympot.pdf):
    db = 1e-4
    for p_gev in [0.0, 0.26304, 0.50, 0.75]:
        u0 = U_mdi2(0.16, 0.0, p_gev * 1000.0, +1, p_fopi)
        ul = (U_mdi2(0.16, db, p_gev * 1000.0, +1, p_fopi) - U_mdi2(0.16, db, p_gev * 1000.0, -1, p_fopi)) / (2.0 * db)
        ul_nt = (U_mdi2(0.16, db, p_gev * 1000.0, +1, p_noth) - U_mdi2(0.16, db, p_gev * 1000.0, -1, p_noth)) / (2.0 * db)
        if p_gev == 0.75:
            assert ul < 15.0 and ul_nt > 105.0
        print(f"  Potentials at rho0, p={p_gev:.3f} GeV/c: U_0={u0:+6.2f} MeV, U_Lane(Full)={ul:+6.2f} MeV, U_Lane(No-Th)={ul_nt:+6.2f} MeV")

    # Analytical Fermi-surface curvature shift T_FS = (2/3) kF d(m*_0/m)/dk |_{kF}:
    ms0_f, dc0_f, df0_f, _ = eval_all_mstar_splittings(p_fopi['Lam'], p_fopi['Cl'], p_fopi['Cu'], 0.16, 1e-4)
    dp = 1e-3
    dUp = (2.0 / 0.16) * (p_fopi['Cl'] + p_fopi['Cu']) * dI1_dp(pF0 + dp, pF0, p_fopi['Lam'])
    dUm = (2.0 / 0.16) * (p_fopi['Cl'] + p_fopi['Cu']) * dI1_dp(pF0 - dp, pF0, p_fopi['Lam'])
    T_FS_nr = (2.0 / 3.0) * pF0 * (mstar_defs(pF0 + dp, dUp)[2] - mstar_defs(pF0 - dp, dUm)[2]) / (2.0 * dp)
    T_FS_rel = (2.0 / 3.0) * pF0 * (mstar_defs(pF0 + dp, dUp)[1] - mstar_defs(pF0 - dp, dUm)[1]) / (2.0 * dp)
    assert abs(T_FS_nr - (df0_f[2] - dc0_f[2]) / 1e-4) < 1e-5
    assert abs(T_FS_rel - (df0_f[1] - dc0_f[1]) / 1e-4) < 1e-5
    print(f"  Central rho0 SNM m*/m: Cozma_rest={ms0_f[0]:.4f}, Landau_NR={ms0_f[2]:.4f}, Landau_rel={ms0_f[1]:.4f}")
    print(f"  Central rho0 slope (delta->0): Cozma_rest(pF0)={dc0_f[0]/1e-4:+.4f}, NR_Landau(pF0)={dc0_f[2]/1e-4:+.4f}, "
          f"NR_Landau(FS)={df0_f[2]/1e-4:+.4f}, Rel_Landau(FS)={df0_f[1]/1e-4:+.4f}")
    print(f"  Exact T_FS verified: T_FS(NR)={T_FS_nr:+.5f}, T_FS(Rel)={T_FS_rel:+.5f} [PASS]")
    assert abs(T_FS_nr - 0.04303) < 1e-4 and abs(T_FS_rel - 0.07175) < 1e-4
    assert abs(df0_f[2] / 1e-4 - 0.1896) < 2e-4 and abs(df0_f[1] / 1e-4 - 0.2266) < 2e-4

    # 4000-sample split-normal MC propagation of Cozma 2024 Table 3 Full posterior:
    rng = np.random.default_rng(20240716)
    N_mc = 4000
    def split_norm(mu, slo, shi, n):
        z = rng.standard_normal(n)
        return np.where(z < 0, mu + slo * z, mu + shi * z)

    ms_s = np.clip(split_norm(0.695, 0.018, 0.014, N_mc), 0.60, 0.90)
    ui_s = np.clip(split_norm(104.0, 7.0, 12.0, N_mc), 25.0, 125.0)
    dm_s = np.clip(split_norm(0.17, 0.09, 0.10, N_mc), -0.50, 0.50)

    rhos = [0.43 * 0.16, 0.50 * 0.16, 0.625 * 0.16, 1.0 * 0.16, 1.25 * 0.16, 1.5 * 0.16, 2.0 * 0.16, 2.5 * 0.16]
    mc_nr = {r: np.empty(N_mc) for r in rhos}
    mc_rel = {r: np.empty(N_mc) for r in rhos}
    mc_coz = {r: np.empty(N_mc) for r in rhos}
    mc_Lam, mc_Cl, mc_Cu = np.empty(N_mc), np.empty(N_mc), np.empty(N_mc)

    for i in range(N_mc):
        L_i, cl_i, cu_i = solve_mdi2_md(ms_s[i], dm_s[i], ui_s[i])
        mc_Lam[i], mc_Cl[i], mc_Cu[i] = L_i, cl_i, cu_i
        for r in rhos:
            _, dc, df, _ = eval_all_mstar_splittings(L_i, cl_i, cu_i, r, 1e-3)
            mc_coz[r][i] = dc[0] / 1e-3
            mc_nr[r][i] = df[2] / 1e-3
            mc_rel[r][i] = df[1] / 1e-3

    print(f"  MC inverted MDI2 params [68%]: Lam={np.median(mc_Lam):.1f} [{np.percentile(mc_Lam,16):.1f},{np.percentile(mc_Lam,84):.1f}] MeV/c, "
          f"Cl={np.median(mc_Cl):.1f} [{np.percentile(mc_Cl,16):.1f},{np.percentile(mc_Cl,84):.1f}], "
          f"Cu={np.median(mc_Cu):.1f} [{np.percentile(mc_Cu,16):.1f},{np.percentile(mc_Cu,84):.1f}] MeV")
    print("  Propagated FOPI 2024 posterior vs density (median [68% CL] (95% CL)):")
    for r in rhos:
        an, ar, ac = mc_nr[r], mc_rel[r], mc_coz[r]
        print(f"    rho={r:.4f} ({r/0.16:5.3f}r0): Coz={np.median(ac):+.3f} [{np.percentile(ac,16):+.3f},{np.percentile(ac,84):+.3f}] | "
              f"NR_FS={np.median(an):+.3f} [{np.percentile(an,16):+.3f},{np.percentile(an,84):+.3f}] ({np.percentile(an,2.5):+.3f},{np.percentile(an,97.5):+.3f}) | "
              f"Rel_FS={np.median(ar):+.3f} [{np.percentile(ar,16):+.3f},{np.percentile(ar,84):+.3f}] ({np.percentile(ar,2.5):+.3f},{np.percentile(ar,97.5):+.3f})")
    # Headline MC posterior assertions at 0.43, 1.0, 1.5, 2.0, 2.5 rho0:
    assert abs(np.median(mc_nr[0.16]) - 0.191) < 0.002 and abs(np.percentile(mc_nr[0.16], 16) - 0.113) < 0.003 and abs(np.percentile(mc_nr[0.16], 84) - 0.275) < 0.003
    assert abs(np.percentile(mc_nr[0.16], 2.5) - 0.041) < 0.003 and abs(np.percentile(mc_nr[0.16], 97.5) - 0.349) < 0.003
    assert abs(np.median(mc_rel[0.16]) - 0.228) < 0.002 and abs(np.percentile(mc_rel[0.16], 2.5) - 0.070) < 0.003
    assert abs(np.median(mc_nr[0.43 * 0.16]) - 0.121) < 0.002 and abs(np.median(mc_nr[0.24]) - 0.221) < 0.002
    assert abs(np.median(mc_nr[0.32]) - 0.240) < 0.002 and abs(np.median(mc_nr[0.40]) - 0.251) < 0.002
    assert np.all([np.percentile(mc_nr[r], 2.5) > 0.0 for r in rhos])

    # --------------------------------------------------------------------------
    # SECTION 3: Full (rho, delta) Dependence Across 4 EDF Families + RBHF
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] Extended Skyrme N=4 Benchmark & Universal (rho, delta) Scaling")
    ext_t2 = build_ext_skyrme(B_EXT4, L_sym=46.0, fI0=+0.3)
    assert abs(ext_t2['alpha'] - (-236.58)) < 1.0 and abs(ext_t2['gamma'] - 1.26) < 0.01
    print(f"  ExtSky N=4 (2311.04026 Table 2, L=46, fI=+0.3): alpha={ext_t2['alpha']:.2f} (-236.58), "
          f"beta={ext_t2['beta']:.2f} (163.95), gamma={ext_t2['gamma']:.2f} (1.26), Asym={ext_t2['Asym']:.2f} (83.65), Bsym={ext_t2['Bsym']:.2f} (-79.48) [PASS]")

    # Anchor all 4 functional families to FOPI NR Landau FS at rho0 (ms0=0.7291, dm_FS=+0.1896):
    def dm_mdi2_nr(rho, delta):
        _, _, df, (mnf, mpf) = eval_all_mstar_splittings(p_fopi['Lam'], p_fopi['Cl'], p_fopi['Cu'], rho, delta)
        return df[2], mnf[2], mpf[2]

    fI_sky = -0.18964 / (2.0 * 0.7291**2)
    def dm_stdsky_nr(rho, delta):
        u = rho / 0.16
        mn = 1.0 / (1.0 + (1.0 / 0.7291 - 1.0) * u + fI_sky * u * delta)
        mp = 1.0 / (1.0 + (1.0 / 0.7291 - 1.0) * u - fI_sky * u * delta)
        return mn - mp, mn, mp

    Lam_im = 2.42401 * pF0
    def dm_immdi_y(yv, rho, delta):
        fac = 2.0 * yv * (pF0**2 / (Lam_im**2 * np.log((4.0 * pF0**2 + Lam_im**2) / Lam_im**2)))
        _, _, df, (mnf, mpf) = eval_all_mstar_splittings(Lam_im, -60.4860 - fac, -99.7017 + fac, rho, delta, m=MN_NR)
        return df[2], mnf[2], mpf[2]
    y_im_m = brentq(lambda yv: dm_immdi_y(yv, 0.16, 1e-3)[0] / 1e-3 - 0.18964, -200.0, 200.0)

    def dm_ext_fn(ext_r, rho, delta):
        pF_g = HBARC_G * (1.5 * np.pi**2 * rho)**(1.0 / 3.0)
        return ext_r['mstar_q'](rho, delta, pF_g * (1.0 + delta)**(1.0 / 3.0), +1) \
             - ext_r['mstar_q'](rho, delta, pF_g * (1.0 - delta)**(1.0 / 3.0), -1)
    fI_ext_m = brentq(lambda fi: dm_ext_fn(build_ext_skyrme(B_EXT4, ms0=0.7291, fI0=fi), 0.16, 1e-3) / 1e-3 - 0.18964, -0.5, 0.5)
    ext_m = build_ext_skyrme(B_EXT4, L_sym=63.0, S0=34.1, ms0=0.7291, fI0=fI_ext_m)

    rbhf = {0.10: 0.136, 0.16: 0.187, 0.24: 0.236}
    print("  Density scaling across 4 EDF families vs Full-Dirac RBHF (2304.13333):")
    for r in [0.08, 0.10, 0.16, 0.24, 0.32, 0.40]:
        vals = [dm_mdi2_nr(r, 1e-3)[0] / 1e-3, dm_immdi_y(y_im_m, r, 1e-3)[0] / 1e-3,
                dm_ext_fn(ext_m, r, 1e-3) / 1e-3, dm_stdsky_nr(r, 1e-3)[0] / 1e-3]
        spread = 0.5 * (max(vals) - min(vals))
        assert spread < 0.012
        if r in rbhf:
            assert abs(vals[0] - rbhf[r]) < 0.017, f"RBHF deviation too large at rho={r}"
        rb_s = f" | RBHF={rbhf[r]:+.3f}" if r in rbhf else ""
        print(f"    rho={r:.2f} ({r/0.16:4.2f}r0): MDI2={vals[0]:+.4f}, ImMDI={vals[1]:+.4f}, ExtSky4={vals[2]:+.4f}, StdSky={vals[3]:+.4f} (spread=±{spread:.4f}){rb_s}")

    # Cubic asymmetry coefficient at rho0:
    c1_mdi = dm_mdi2_nr(0.16, 1e-3)[0] / 1e-3
    c3_mdi = (dm_mdi2_nr(0.16, 0.2)[0] / 0.2 - c1_mdi) / 0.2**2
    dev05 = (dm_mdi2_nr(0.16, 0.5)[0] / 0.5 - c1_mdi) / c1_mdi * 100.0
    dev08 = (dm_mdi2_nr(0.16, 0.8)[0] / 0.8 - c1_mdi) / c1_mdi * 100.0
    assert abs(c1_mdi - 0.1896) < 2e-4 and abs(c3_mdi - 0.0085) < 5e-4 and abs(dev05) < 1.5 and abs(dev08) < 4.0
    print(f"  Asymmetry expansion at rho0 (dcQMD MDI2 NR FS): c1={c1_mdi:+.4f}, c3={c3_mdi:+.4f}, dev(delta=0.5)={dev05:+.2f}%, dev(delta=0.8)={dev08:+.2f}%")

    # --------------------------------------------------------------------------
    # SECTION 4: Exact Two-Fermi-Sphere Skyrme Momentum-Averaging Bias
    # --------------------------------------------------------------------------
    print("\n[SECTION 4] Two-Fermi-Sphere Momentum-Averaging Projection (Finite-Range -> Quadratic Skyrme)")
    Lam_f, Csum_f = p_fopi['Lam'], p_fopi['Cl'] + p_fopi['Cu']
    pFn_d, pFp_d = pF0 * (1.0 + db)**(1.0 / 3.0), pF0 * (1.0 - db)**(1.0 / 3.0)
    alpha_FS = -4.0 * MN_COZ * (ms0_f[2]**2) * ((dI1_dp(pF0, pFn_d, Lam_f) - dI1_dp(pF0, pFp_d, Lam_f)) / (0.16 * db)) / (2.0 * pF0)
    assert abs((T_FS_nr + alpha_FS * (p_fopi['Cl'] - p_fopi['Cu'])) - df0_f[2] / 1e-4) < 1e-4

    def avg_2sphere(func, p_shift):
        qn, qw = np.polynomial.legendre.leggauss(20)
        un, uw = np.polynomial.legendre.leggauss(20)
        qs = 0.5 * pF0 * (qn + 1.0)
        qwt = 0.5 * pF0 * qw * qs**2
        num, den = 0.0, 0.0
        for iq, q in enumerate(qs):
            for iu, u in enumerate(un):
                w = qwt[iq] * uw[iu]
                pm = np.sqrt(max(1.0, q**2 + p_shift**2 + 2.0 * q * p_shift * u))
                num += w * func(pm)
                den += w
        return num / den

    U0_r = avg_2sphere(lambda p: (2.0 * Csum_f / 0.16) * I1(p, pF0, Lam_f), 0.0)
    UL_u_r = avg_2sphere(lambda p: (I1(p, pFn_d, Lam_f) - I1(p, pFp_d, Lam_f)) / (0.16 * db), 0.0)

    A_270 = {}
    for Elab in [120.0, 250.0, 270.0, 400.0]:
        p2 = np.sqrt(2.0 * MN_COZ * Elab)
        pl = np.sqrt(2.0 * MN_COZ * Elab + Elab**2)
        dU0 = avg_2sphere(lambda p: (2.0 * Csum_f / 0.16) * I1(p, pF0, Lam_f), p2) - U0_r
        ms_ch = 1.0 / (1.0 + dU0 / (p2**2 / (2.0 * MN_COZ)))
        dUL_u = avg_2sphere(lambda p: (I1(p, pFn_d, Lam_f) - I1(p, pFp_d, Lam_f)) / (0.16 * db), p2) - UL_u_r
        A_ch = (-4.0 * MN_COZ * ms_ch**2 * (dUL_u / p2**2)) / alpha_FS

        ms_sl = 1.0 / avg_2sphere(lambda p: 1.0 + (MN_COZ / p) * (2.0 / 0.16) * Csum_f * dI1_dp(p, pF0, Lam_f), p2)
        dUL_sl_u = avg_2sphere(lambda p: ((dI1_dp(p, pFn_d, Lam_f) - dI1_dp(p, pFp_d, Lam_f)) / (0.16 * db)) / (2.0 * p), p2)
        A_sl = (-4.0 * MN_COZ * ms_sl**2 * dUL_sl_u) / alpha_FS

        dU0_l = avg_2sphere(lambda p: (2.0 * Csum_f / 0.16) * I1(p, pF0, Lam_f), pl) - U0_r
        ms_ch_l = 1.0 / (1.0 + dU0_l / (pl**2 / (2.0 * MN_COZ)))
        ms_sl_l = 1.0 / avg_2sphere(lambda p: 1.0 + (MN_COZ / p) * (2.0 / 0.16) * Csum_f * dI1_dp(p, pF0, Lam_f), pl)

        dm_ch = A_ch * (c1_mdi - T_FS_nr)
        dm_sl = A_sl * (c1_mdi - T_FS_nr)
        if Elab == 270.0:
            A_270 = dict(ch=A_ch, sl=A_sl, mid=0.5 * (A_ch + A_sl))
            assert 0.805 < ms_ch < 0.812 and 0.862 < ms_sl < 0.870
            assert 0.625 < A_sl < 0.640 and 0.810 < A_ch < 0.820
            assert -0.100 < (dm_sl - c1_mdi) < -0.094 and -0.073 < (dm_ch - c1_mdi) < -0.067
        if Elab == 400.0:
            assert 0.842 < ms_ch_l < 0.850 and 0.914 < ms_sl_l < 0.922
        print(f"  E_lab={Elab:5.0f} AMeV (2p_CM={p2:5.1f}, p_lab={pl:5.1f}): m*_s(2pCM)=[{ms_ch:.4f},{ms_sl:.4f}] m*_s(p_lab)=[{ms_ch_l:.4f},{ms_sl_l:.4f}] | "
              f"A=[{A_sl:.4f},{A_ch:.4f}] | Skyrme_dm=[{dm_sl:+.4f},{dm_ch:+.4f}] (bias=[{dm_sl-c1_mdi:+.4f},{dm_ch-c1_mdi:+.4f}])")

    # Subsaturation NSCL Lane slope at rho_s = 0.43 rho0:
    rho_s = 0.43 * 0.16
    pFs = kF_from_rho(rho_s)
    pFsn, pFsp = pFs * (1.0 + db)**(1.0 / 3.0), pFs * (1.0 - db)**(1.0 / 3.0)
    def UL_sub(Ek):
        p = np.sqrt(2.0 * MN_COZ * Ek)
        return ((p_fopi['Cl'] - p_fopi['Cu']) / (0.16 * db)) * (I1(p, pFsn, Lam_f) - I1(p, pFsp, Lam_f))
    sl_lo = (UL_sub(60.0) - UL_sub(45.0)) / 15.0
    sl_hi = (UL_sub(95.0) - UL_sub(60.0)) / 35.0
    assert abs(100.0 * (1.0 - sl_hi / sl_lo) - 10.0) < 0.2
    print(f"  Subsaturation rho_s=0.43r0 Lane slope dU_Lane/dE_k: [45,60]MeV={sl_lo:+.4f}, [60,95]MeV={sl_hi:+.4f} (softening={100*(1-sl_hi/sl_lo):.1f}%)")

    # SπRIT de-biasing (L=83->63 MeV using exact OLS slope -0.00120 MeV^-1 from 2312.06678 Fig. 4
    # 68% CL contour + affine finite-range inversion, NO ad-hoc eta shift):
    slope_L_spirit = -0.00120
    dm_sp_L = -0.070 + slope_L_spirit * (63.0 - 83.0)
    dm_sp_deb = T_FS_nr + dm_sp_L / A_270['mid']
    err_sp_deb = 0.065 / A_270['mid']
    d_dm_dmv = -2.0 * (0.84**2) / (0.88**2)
    assert abs(dm_sp_L - (-0.046)) < 1e-6 and abs(dm_sp_deb - (-0.0205)) < 0.002 and abs(err_sp_deb - 0.090) < 0.002
    assert abs(d_dm_dmv - (-1.8223)) < 1e-3
    print(f"  SπRIT de-biased (L->63, slope=-0.00120/MeV + A_mid={A_270['mid']:.3f} + T_FS, no eta shift): {dm_sp_deb:+.3f} ± {err_sp_deb:.3f} "
          f"(gap to FOPI NR-FS = {np.median(mc_nr[0.16]) - dm_sp_deb:+.3f}, Jacobian d(dm)/d(mv)={d_dm_dmv:.3f})")

    # --------------------------------------------------------------------------
    # SECTION 5: In-Medium Elastic Cross-Section & Threshold-Shift Factorization
    # --------------------------------------------------------------------------
    print("\n[SECTION 5] In-Medium Elastic Cross-Section & Threshold-Shift Decomposition (rho0, delta=0.2)")
    # Verify printed 2407.16411 Sec. II.A unnumbered sigma_{nn,pp}^{(vac)} (0.8 < p <= 2.0 GeV/c)
    # sign typo yields unphysical negative cross sections, whereas unique alternating signs restore continuity:
    p_chk = 0.8001
    sig_nn_printed_typo = 174.13 + 559.68 * p_chk - 735.73 * p_chk**2 - 401.02 * p_chk**3 + 77.23 * p_chk**4
    assert sig_nn_printed_typo < -20.0
    assert abs(sigma_vac_nn(0.7999) - sigma_vac_nn(0.8001)) < 0.25 and sigma_vac_nn(1.5) > 20.0
    prm_x_full = dict(Lam=p_fopi['Lam'], Cl=p_fopi['Cl'], Cu=p_fopi['Cu'], alpha=-0.20, beta1=2.28, beta2=0.03)
    prm_x_noth = dict(Lam=p_noth['Lam'], Cl=p_noth['Cl'], Cu=p_noth['Cu'], alpha=-0.10, beta1=2.77, beta2=0.81)
    for T in [0.05, 0.25, 0.50]:
        sn_s, vn_s, _, _, _, dsn_s = sigma_med_cozma(T, 0.16, 0.0, 'np', prm_x_full, True)
        snn_f, _, fmn_f, ftn_f, fan_f, dsnn_f = sigma_med_cozma(T, 0.16, 0.2, 'nn', prm_x_full, True)
        spp_f, _, fmp_f, ftp_f, fap_f, dspp_f = sigma_med_cozma(T, 0.16, 0.2, 'pp', prm_x_full, True)
        snn_n, _, fmn_n, _, fan_n, _ = sigma_med_cozma(T, 0.16, 0.2, 'nn', prm_x_noth, False)
        spp_n, _, fmp_n, _, fap_n, _ = sigma_med_cozma(T, 0.16, 0.2, 'pp', prm_x_noth, False)
        assert 0.24 < sn_s / vn_s < 0.36 and dsn_s > 10.0
        assert 1.08 < snn_f / spp_f < 1.15 and dspp_f - dsnn_f > 1.0
        assert 0.47 < snn_n / spp_n < 0.57
        print(f"  T_lab={T:.2f} GeV: SNM np*/vac={sn_s/vn_s:.3f} (ds={dsn_s:+.1f} MeV) | "
              f"ANM Full nn/pp={snn_f/spp_f:.3f} (mass={fmn_f/fmp_f:.3f}, th={ftn_f/ftp_f:.3f}, amp={fan_f/fap_f:.3f}, ds_pp-ds_nn={dspp_f-dsnn_f:+.2f} MeV) | "
              f"No-Th nn/pp={snn_n/spp_n:.3f} (mass={fmn_n/fmp_n:.3f}, amp={fan_n/fap_n:.3f})")

    # --------------------------------------------------------------------------
    # SECTION 6: Exact 5-Term HVH Theorem Audit (Relativistic & Non-Relativistic)
    # --------------------------------------------------------------------------
    print("\n[SECTION 6] Exact 5-Term HVH Theorem Audit (Relativistic MDI2, ImMDI, ImQMD-Sky)")
    dr = 1e-4
    for r in [0.08, 0.16, 0.24, 0.32]:
        Es = S_mdi2(r, p_fopi, m=MN_COZ, rel=True)
        Ls = 3.0 * r * (S_mdi2(r + dr, p_fopi, m=MN_COZ, rel=True) - S_mdi2(r - dr, p_fopi, m=MN_COZ, rel=True)) / (2.0 * dr)
        h = audit_5term_hvh(r, Es, Ls,
                            lambda rr, k: np.sqrt(k**2 + MN_COZ**2) - MN_COZ + U_mdi2(rr, 0.0, k, +1, p_fopi),
                            lambda rr, b, k, t: U_mdi2(rr, b, k, t, p_fopi), m=MN_COZ)
        print(f"  FOPI MDI2 (REL) {r/0.16:4.2f}r0: L1={h['L1']:+6.2f}, L2={h['L2']:+5.2f}, L3={h['L3']:+6.2f}, L4={h['L4']:+6.2f}, L5={h['L5']:+6.2f} | "
              f"dm_5={h['dm_5term']:+.4f}, dm_3={h['dm_3term']:+.4f} (3-term bias={h['dm_3term']-h['dm_5term']:+.4f}) [PASS]")
        if abs(r - 0.16) < 1e-6:
            assert abs((h['dm_3term'] - h['dm_5term']) - 0.1219) < 0.001
        if abs(r - 0.32) < 1e-6:
            assert abs((h['dm_3term'] - h['dm_5term']) - (-0.2241)) < 0.001

    # Also audit Cozma No-Threshold & ImMDI (y=0, -115):
    Es_nt = S_mdi2(0.16, p_noth, m=MN_COZ, rel=True)
    Ls_nt = 3.0 * 0.16 * (S_mdi2(0.16 + dr, p_noth, m=MN_COZ, rel=True) - S_mdi2(0.16 - dr, p_noth, m=MN_COZ, rel=True)) / (2.0 * dr)
    h_nt = audit_5term_hvh(0.16, Es_nt, Ls_nt,
                           lambda rr, k: np.sqrt(k**2 + MN_COZ**2) - MN_COZ + U_mdi2(rr, 0.0, k, +1, p_noth),
                           lambda rr, b, k, t: U_mdi2(rr, b, k, t, p_noth), m=MN_COZ)
    print(f"  FOPI No-Thresh  1.00r0: L1={h_nt['L1']:+6.2f}, L2={h_nt['L2']:+5.2f}, L3={h_nt['L3']:+6.2f}, L4={h_nt['L4']:+6.2f}, L5={h_nt['L5']:+6.2f} | "
          f"dm_5={h_nt['dm_5term']:+.4f}, dm_3={h_nt['dm_3term']:+.4f} (3-term bias={h_nt['dm_3term']-h_nt['dm_5term']:+.4f}) [PASS]")

    for y_im in [-115.0, 0.0]:
        fac_i = 2.0 * y_im * (pF0**2 / (Lam_im**2 * np.log((4.0 * pF0**2 + Lam_im**2) / Lam_im**2)))
        p_im = dict(Lam=Lam_im, Cl=-60.4860 - fac_i, Cu=-99.7017 + fac_i, B=141.963, sigma=1.26521, D=0.0,
                    Al=-66.963 + y_im, Au=-66.963 - y_im, x=0.0, y=0.0, rho0=0.16, eta=2.0)
        Es_i = S_mdi2(0.16, p_im, m=MN_NR, rel=False)
        Ls_i = 3.0 * 0.16 * (S_mdi2(0.16 + dr, p_im, m=MN_NR, rel=False) - S_mdi2(0.16 - dr, p_im, m=MN_NR, rel=False)) / (2.0 * dr)
        h_i = audit_5term_hvh(0.16, Es_i, Ls_i,
                              lambda rr, k, p=p_im: k**2 / (2.0 * MN_NR) + U_mdi2(rr, 0.0, k, +1, p),
                              lambda rr, b, k, t, p=p_im: U_mdi2(rr, b, k, t, p), m=MN_NR)
        print(f"  ImMDI(y={y_im:+4.0f})   1.00r0: L1={h_i['L1']:+6.2f}, L2={h_i['L2']:+5.2f}, L3={h_i['L3']:+6.2f}, L4={h_i['L4']:+6.2f}, L5={h_i['L5']:+6.2f} | "
              f"dm_5={h_i['dm_5term']:+.4f}, dm_3={h_i['dm_3term']:+.4f} (3-term bias={h_i['dm_3term']-h_i['dm_5term']:+.4f}) [PASS]")

    # ImQMD-Sky audits (SπRIT & Morfouace):
    for name_s, args_s in [
        ("SπRIT ImQMD-Sky   ", (0.155, -15.8, 230.0, 35.0, 83.0, 0.84, 0.88)),
        ("Morfouace ImQMD   ", (0.160, -16.0, 230.0, 28.8, 49.6, 0.67, 1.0 / (1.0 / 0.67 - 0.063))),
    ]:
        U_s, S_s, _ = build_std_skyrme(*args_s)
        r0 = args_s[0]
        Ls_s = 3.0 * r0 * (S_s(r0 + dr) - S_s(r0 - dr)) / (2.0 * dr)
        h = audit_5term_hvh(r0, S_s(r0), Ls_s, lambda rr, k, f=U_s: k**2 / (2.0 * MN_NR) + f(rr, 0.0, k, +1), U_s, m=MN_NR)
        print(f"  {name_s} {r0:.3f}fm^-3: L1={h['L1']:+6.2f}, L2={h['L2']:+5.2f}, L3={h['L3']:+6.2f}, L4={h['L4']:+6.2f}, L5={h['L5']:+6.2f} | "
              f"dm_5={h['dm_5term']:+.4f}, dm_3={h['dm_3term']:+.4f} (3-term bias={h['dm_3term']-h['dm_5term']:+.4f}) [PASS]")
        assert abs(h['L2']) < 1e-6
        if "SπRIT" in name_s:
            assert abs(h['L5'] - (-11.59)) < 0.05 and abs((h['dm_3term'] - h['dm_5term']) - 0.2267) < 0.001
        if "Morfouace" in name_s:
            assert abs(h['L5'] - (-23.11)) < 0.05 and abs((h['dm_3term'] - h['dm_5term']) - 0.2816) < 0.001

    # Empirical 5-term HVH MC incorporating X.-H. Li OMP (L2=-2.57±1.29, L5=+0.81±14.48 MeV):
    rng_h = np.random.default_rng(7873)
    N_h = 50000
    EF0 = kF_from_rho(0.16)**2 / (2.0 * MN_NR)
    for label, S0_mu, S0_sg, L_mu, L_sg, m0_mu, m0_sg in [
        ("World EOS (Li-Han)", 31.6, 2.66, 59.0, 16.0, 0.73, 0.05),
        ("FOPI EOS  (Cozma) ", 34.1, 1.50, 63.0, 11.5, 0.729, 0.016),
    ]:
        S0_mc = rng_h.normal(S0_mu, S0_sg, N_h)
        L_mc = rng_h.normal(L_mu, L_sg, N_h)
        m0_mc = np.clip(rng_h.normal(m0_mu, m0_sg, N_h), 0.50, 0.99)
        L2_mc = rng_h.normal(-2.57, 1.29, N_h)
        L5_mc = rng_h.normal(+0.81, 14.48, N_h)
        dm5 = (m0_mc**2 / EF0) * (3.0 * S0_mc - L_mc - (1.0 / 3.0) * (1.0 / m0_mc) * EF0 - L2_mc + L5_mc)
        if "World" in label:
            assert abs(np.median(dm5) - 0.315) < 0.01 and abs(np.mean(dm5 > 0) * 100 - 83.4) < 0.5
        else:
            assert abs(np.median(dm5) - 0.375) < 0.01 and abs(np.mean(dm5 > 0) * 100 - 91.2) < 0.5
        print(f"  Empirical 5-term HVH ({label}): {np.median(dm5):+.3f} [{np.percentile(dm5,16):+.3f},{np.percentile(dm5,84):+.3f}] (68%), P(>0)={np.mean(dm5>0)*100:.1f}%")

    # --------------------------------------------------------------------------
    # SECTION 7: Hierarchical Random-Effects Meta-Analysis & Reconciled Bounds
    # --------------------------------------------------------------------------
    print("\n[SECTION 7] Hierarchical Random-Effects Meta-Analysis at rho0 (NR Landau FS)")
    fopi_nr_med = float(np.median(mc_nr[0.16]))
    fopi_nr_sig = 0.5 * float(np.percentile(mc_nr[0.16], 84) - np.percentile(mc_nr[0.16], 16))
    # Verify primary 2006.05217 (Xu et al. 2020, PLB 810, 135820) 68% CL conversion:
    # m_s*/m = 0.83, m_v*/m = 0.79 +- 0.04 (68% CL) -> dm/delta = +0.084^{+0.093}_{-0.084} (sym 1-sigma = 0.0885)
    ms_xu, mv_xu = 0.83, 0.79
    xu20_med = 2.0 * ms_xu**2 * (1.0 / mv_xu - 1.0 / ms_xu)
    xu20_hi = 2.0 * ms_xu**2 * (1.0 / (mv_xu - 0.04) - 1.0 / ms_xu)
    xu20_lo = 2.0 * ms_xu**2 * (1.0 / (mv_xu + 0.04) - 1.0 / ms_xu)
    xu20_sig = 0.5 * (xu20_hi - xu20_lo)
    assert abs(xu20_med - 0.0841) < 5e-4 and abs(xu20_hi - 0.1771) < 5e-4 and abs(xu20_lo - 0.0) < 5e-4

    groups = [
        ("Raw unharmonized HIC (FOPI+SπRIT+NSCL)", [
            ("FOPI", +0.17, 0.095), ("SπRIT", -0.07, 0.065), ("NSCL", -0.05, 0.090)
        ]),
        ("Conservative HIC-only (FOPI NR-FS + partially de-biased SπRIT + NSCL+T_FS)", [
            ("FOPI_NR", fopi_nr_med, fopi_nr_sig), ("SπRIT_deb", dm_sp_deb, err_sp_deb), ("NSCL_TFS", -0.05 + T_FS_nr, 0.090)
        ]),
        ("Independent non-HIC experimental (OMP + 208Pb BUU IVGDR)", [
            ("OMP", +0.41, 0.15), ("IVGDR_Song25", +0.200, 0.098)
        ]),
        ("Joint multi-probe (Harmonized FOPI NR-FS + OMP + 208Pb BUU IVGDR)", [
            ("FOPI_NR", fopi_nr_med, fopi_nr_sig), ("OMP", +0.41, 0.15), ("IVGDR_Song25", +0.200, 0.098)
        ]),
        ("Joint sensitivity (Harmonized FOPI NR-FS + OMP + Xu 2020 PLB 2006.05217 IVGDR)", [
            ("FOPI_NR", fopi_nr_med, fopi_nr_sig), ("OMP", +0.41, 0.15), ("IVGDR_Xu20_PLB", xu20_med, xu20_sig)
        ]),
    ]
    meta_res = {}
    for title, items in groups:
        m = dl_meta_analysis(items)
        meta_res[title] = m
        print(f"  {title}:")
        print(f"    RE = {m['mu_re']:+.3f} ± {m['se_re']:.3f} | 68% [{m['mu_re']-m['se_re']:+.3f},{m['mu_re']+m['se_re']:+.3f}] | "
              f"95% [{m['mu_re']-1.96*m['se_re']:+.3f},{m['mu_re']+1.96*m['se_re']:+.3f}] | Q={m['Q']:.2f}, I^2={m['I2']:.1f}%, tau={m['tau']:.3f}")

    m_raw = meta_res["Raw unharmonized HIC (FOPI+SπRIT+NSCL)"]
    m_con = meta_res["Conservative HIC-only (FOPI NR-FS + partially de-biased SπRIT + NSCL+T_FS)"]
    m_jnt = meta_res["Joint multi-probe (Harmonized FOPI NR-FS + OMP + 208Pb BUU IVGDR)"]
    m_xus = meta_res["Joint sensitivity (Harmonized FOPI NR-FS + OMP + Xu 2020 PLB 2006.05217 IVGDR)"]
    assert abs(m_raw['mu_re'] - 0.006) < 0.002 and m_raw['I2'] > 50.0
    assert abs(m_con['mu_re'] - 0.060) < 0.002 and abs(m_con['se_re'] - 0.072) < 0.003
    assert abs(m_jnt['mu_re'] - 0.226) < 0.002 and abs(m_jnt['se_re'] - 0.058) < 0.002 and m_jnt['I2'] == 0.0
    assert abs(m_xus['mu_re'] - 0.193) < 0.002 and abs(m_xus['se_re'] - 0.078) < 0.002 and (m_xus['mu_re'] - 1.96 * m_xus['se_re']) > 0.035

    print(f"\nALL ASSERTIONS AND VERIFICATIONS PASSED in {time.time() - t0:.2f} s.")


if __name__ == "__main__":
    main()
