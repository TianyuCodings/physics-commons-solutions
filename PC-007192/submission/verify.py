#!/usr/bin/env python3
"""
Self-contained verification script for PC-007192 (PC-7192):
  "The r-mode instability boundary in accreting superfluid neutron stars"

Reproduces and asserts every analytical identity, stellar structure benchmark,
eigenvalue calculation, O(h^2) multi-grid convergence study for the relativistic
Ekman factor F_Ek^GR(nu), dissipation timescale, observational stability count
(20 LMXBs + 5 MSPs) with frequency-dependent GR-shifted crustal torsional
resonances S_c(nu) (plus off-resonant S_c=0.055 and exact GA06 Eq. 1116
sensitivity comparisons), and post-accretion MSP cooling simulation reported in
SOLUTION.md. Uses Python stdlib + numpy + scipy only; zero network access.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
from scipy.integrate import solve_ivp, trapezoid
from scipy.interpolate import CubicSpline, RegularGridInterpolator
from scipy.linalg import eig
from scipy.optimize import brentq
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import LinearOperator, eigs, splu
from scipy.special import j1

# Physical constants (CGS)
C_LIGHT = 2.99792458e10      # cm/s
G_NEWTON = 6.67430e-8        # cm^3 g^-1 s^-2
HBAR = 1.054571817e-27       # erg s
KB = 1.380649e-16            # erg K^-1
MEV_TO_ERG = 1.602176634e-6  # erg / MeV
HBARC_MEV_FM = 197.3269804   # MeV fm
FM3_TO_CM3 = 1e-39           # cm^3 / fm^3
MSUN = 1.98847e33            # g
E_CHARGE = 4.80320425e-10    # esu
ALPHA_FS = 1.0 / 137.035999  # fine structure constant

MN_MEV = 939.5654205
MP_MEV = 938.2720882
ME_MEV = 0.510998950
MMU_MEV = 105.6583755
MN_G = MN_MEV * MEV_TO_ERG / C_LIGHT**2


# ============================================================================
# 1. EQUATIONS OF STATE (BSk24 from Pearson+ 2018; APR from HHJ 1999)
# ============================================================================

BSK24_E_P = [
    6.59e8, 9.49e10, 6.95e7, 5.63e6, 6.51e5,
    19.37, 0.1028, 4.09, 6726.0, 29.57,
    2.6728, 19.51, 4.39, 1.75
]
BSK24_P_P = [
    6.795, 5.552, 0.00435, 0.13963, 3.636, 11.943,
    13.848, 1.3031, 3.644, -30.840, 2.2322, 4.65, 14.290,
    30.08, -2.080, 1.10, 14.71, 0.099, 11.66, 5.00,
    -0.095, 14.15, 9.1
]
BSK24_YE_P = [0.0021, 0.581, 9.874, 16.20, 39.20, -0.148, 4.0]


def bsk24_e_eq_mev(nb):
    """Equilibrium energy per nucleon minus m_n c^2 [MeV], nb in fm^-3 (Eq. Efit)."""
    p = BSK24_E_P
    w1 = 1.0 / (1.0 + p[8] * nb)
    w2 = 1.0 / (1.0 + (p[12] * nb) ** p[13])
    t1 = ((p[0] * nb) ** (7.0 / 6.0) / (1.0 + np.sqrt(p[1] * nb))
          * (1.0 + np.sqrt(p[3] * nb))
          / ((1.0 + np.sqrt(p[2] * nb)) * (1.0 + np.sqrt(p[4] * nb))) * w1)
    t2 = p[5] * (nb ** p[6]) * (1.0 + p[7] * nb) * (1.0 - w1) * w2
    t3 = ((p[9] * nb) ** p[10]) / (1.0 + p[11] * nb) * (1.0 - w2)
    return -9.1536 + t1 + t2 + t3


def bsk24_rho_from_nb(nb):
    """Mass-energy density rho [g cm^-3] from baryon density nb [fm^-3]."""
    e_tot_mev = bsk24_e_eq_mev(nb) + MN_MEV
    return nb * e_tot_mev * (MEV_TO_ERG / (C_LIGHT**2 * FM3_TO_CM3))


def bsk24_P_from_rho(rho):
    """Pressure P [dyn cm^-2] from mass-energy density rho [g cm^-3] (Eq. Pfit)."""
    p = BSK24_P_P
    xi = np.log10(np.maximum(rho, 1e4))
    def fexp(arg):
        return 1.0 / (np.exp(np.clip(arg, -100.0, 100.0)) + 1.0)
    logP = (
        (p[0] + p[1] * xi + p[2] * xi**3) / (1.0 + p[3] * xi) * fexp(p[4] * (xi - p[5]))
        + (p[6] + p[7] * xi) * fexp(p[8] * (p[5] - xi))
        + (p[9] + p[10] * xi) * fexp(p[11] * (p[12] - xi))
        + (p[13] + p[14] * xi) * fexp(p[15] * (p[16] - xi))
        + p[17] / (1.0 + (p[19] * (xi - p[18]))**2)
        + p[20] / (1.0 + (p[22] * (xi - p[21]))**2)
    )
    return 10.0 ** logP


def bsk24_cs2_crust(rho):
    """Smooth barotropic crust sound speed squared (dP/drho)/c^2 from BSk24 P(rho)."""
    eps = 1e-5
    rp = rho * (1.0 + eps)
    rm = rho * (1.0 - eps)
    dP_drho = (bsk24_P_from_rho(rp) - bsk24_P_from_rho(rm)) / (rp - rm)
    return np.clip(dP_drho / C_LIGHT**2, 1e-6, 0.99)


def bsk24_nb_from_rho(rho):
    """Invert rho(nb) via Brent's method (Pearson+ 2018 Sec. C.1)."""
    e0 = (-9.1536 + MN_MEV) * (MEV_TO_ERG / (C_LIGHT**2 * FM3_TO_CM3))
    nb_guess = rho / e0
    lo = nb_guess * 0.2
    hi = nb_guess * 2.5
    while bsk24_rho_from_nb(lo) > rho:
        lo *= 0.5
    while bsk24_rho_from_nb(hi) < rho:
        hi *= 2.0
    return brentq(lambda n: bsk24_rho_from_nb(n) - rho, lo, hi, rtol=1e-12)


def bsk24_ye_ymu(nb):
    """Core electron and muon fractions Ye, Ymu vs nb [fm^-3] (Pearson+ 2018 Eqs. C15-C16)."""
    p = BSK24_YE_P
    ye = (p[0] + p[1] * nb + p[5] * nb**1.5 + p[2] * nb**p[6]) / (1.0 + p[3] * nb**1.5 + p[4] * nb**p[6])
    ye = np.clip(ye, 1e-6, 0.5)
    ne = ye * nb
    xe = (HBARC_MEV_FM / ME_MEV) * (3.0 * np.pi**2 * ne)**(1.0 / 3.0)
    rat2 = (MMU_MEV / ME_MEV)**2
    arg = 1.0 + xe**2 - rat2
    nmu = np.where(arg > 0.0, (1.0 / (3.0 * np.pi**2)) * ((ME_MEV / HBARC_MEV_FM) * np.sqrt(np.maximum(arg, 0.0)))**3, 0.0)
    ymu = nmu / nb
    return ye, ymu


def lepton_mu_mev(n_fm3, mass_mev):
    """Relativistic degenerate Fermi energy [MeV] for lepton number density n [fm^-3]."""
    kF = (3.0 * np.pi**2 * np.maximum(n_fm3, 0.0))**(1.0 / 3.0)
    return np.sqrt((HBARC_MEV_FM * kF)**2 + mass_mev**2)


def lepton_eps_P_mev_fm3(n_fm3, mass_mev):
    """Exact degenerate relativistic Fermi gas energy density and pressure [MeV fm^-3]."""
    if n_fm3 <= 0.0:
        return 0.0, 0.0
    kF = (3.0 * np.pi**2 * n_fm3)**(1.0 / 3.0)
    x = HBARC_MEV_FM * kF / mass_mev
    sx = np.sqrt(1.0 + x**2)
    pref = mass_mev**4 / (8.0 * np.pi**2 * HBARC_MEV_FM**3)
    eps = pref * (x * sx * (2.0 * x**2 + 1.0) - np.arcsinh(x))
    P = (pref / 3.0) * (x * sx * (2.0 * x**2 - 3.0) + 3.0 * np.arcsinh(x))
    return eps, P


def lepton_dmu_dn_mev_fm3(n_fm3, mass_mev):
    """d mu_l / d n_l [MeV fm^3] for free degenerate relativistic lepton."""
    if n_fm3 <= 1e-18:
        return 1e30
    kF = (3.0 * np.pi**2 * n_fm3)**(1.0 / 3.0)
    pF = HBARC_MEV_FM * kF
    mu = np.sqrt(pF**2 + mass_mev**2)
    return (np.pi**2 * HBARC_MEV_FM**3) / (pF * mu)


class APREOS:
    """Exact 2D HHJ99 APR core EOS (s=0.2, E0=15.8 MeV, S0=32 MeV, gamma=0.6) + BSk24 crust."""
    name = "APR"
    n0 = 0.16
    E0 = 15.8
    s = 0.2
    S0 = 32.0
    gam = 0.6

    def __init__(self):
        self.nb_cc = brentq(
            lambda n: self.core_thermo(n)[1] - bsk24_P_from_rho(self.core_thermo(n)[0]),
            0.05, 0.11
        )
        self.rho_cc, self.P_cc = self.core_thermo(self.nb_cc)[:2]
        self._build_tables()

    def eps_nuc_mev_fm3(self, nb, np_):
        u = nb / self.n0
        xp = np_ / nb
        e_comp = self.E0 * u * (u - 2.0 - self.s) / (1.0 + self.s * u)
        e_sym = self.S0 * (u ** self.gam) * (1.0 - 2.0 * xp)**2
        return nb * (MN_MEV + e_comp + e_sym) - (MN_MEV - MP_MEV) * np_

    def beta_eq_fractions(self, nb):
        u = nb / self.n0
        S_u = self.S0 * (u ** self.gam)
        dM = MN_MEV - MP_MEV
        def resid(xp):
            mu_diff = 4.0 * S_u * (1.0 - 2.0 * xp) + dM
            if mu_diff <= ME_MEV:
                return -xp
            kFe = np.sqrt(mu_diff**2 - ME_MEV**2) / HBARC_MEV_FM
            ne = kFe**3 / (3.0 * np.pi**2)
            if mu_diff > MMU_MEV:
                kFmu = np.sqrt(mu_diff**2 - MMU_MEV**2) / HBARC_MEV_FM
                nmu = kFmu**3 / (3.0 * np.pi**2)
            else:
                nmu = 0.0
            return (ne + nmu) / nb - xp
        xp = brentq(resid, 1e-6, 0.45, rtol=1e-13)
        mu_e = 4.0 * S_u * (1.0 - 2.0 * xp) + dM
        kFe = np.sqrt(mu_e**2 - ME_MEV**2) / HBARC_MEV_FM
        ye = kFe**3 / (3.0 * np.pi**2 * nb)
        ymu = max(0.0, xp - ye)
        return ye, ymu

    def core_thermo(self, nb):
        ye, ymu = self.beta_eq_fractions(nb)
        xp = ye + ymu
        np_ = xp * nb
        ne = ye * nb
        nmu = ymu * nb
        eps_nuc = self.eps_nuc_mev_fm3(nb, np_)
        eps_e, Pe = lepton_eps_P_mev_fm3(ne, ME_MEV)
        eps_mu, Pmu = lepton_eps_P_mev_fm3(nmu, MMU_MEV)
        eps_tot = eps_nuc + eps_e + eps_mu

        # Exact analytical 1st & 2nd derivatives of eps_nuc(nb, np_) (zero cancellation noise)
        u = nb / self.n0
        A_c = 2.0 + self.s + 1.0 / self.s
        inv_1su = 1.0 / (1.0 + self.s * u)
        dq_du = (2.0 * u - A_c) / self.s + (A_c / self.s) * (inv_1su**2)
        d2q_du2 = 2.0 / self.s - 2.0 * A_c * (inv_1su**3)

        C_sym = self.S0 / (self.n0 ** self.gam)
        D = nb - 2.0 * np_
        nb_gm1 = nb ** (self.gam - 1.0)
        nb_gm2 = nb_gm1 / nb
        nb_gm3 = nb_gm2 / nb

        mu_n = MN_MEV + self.E0 * dq_du + C_sym * ((self.gam - 1.0) * nb_gm2 * D**2 + 2.0 * nb_gm1 * D)
        d_np = -4.0 * C_sym * nb_gm1 * D - (MN_MEV - MP_MEV)
        mu_p = mu_n + d_np
        mu_e = lepton_mu_mev(ne, ME_MEV)

        P_nuc = nb * mu_n + np_ * d_np - eps_nuc
        P_tot = P_nuc + Pe + Pmu

        M_bb = (self.E0 / self.n0) * d2q_du2 + C_sym * (
            (self.gam - 1.0) * (self.gam - 2.0) * nb_gm3 * D**2
            + 4.0 * (self.gam - 1.0) * nb_gm2 * D
            + 2.0 * nb_gm1
        )
        M_bp = -4.0 * C_sym * ((self.gam - 1.0) * nb_gm2 * D + nb_gm1)
        M_pp = 8.0 * C_sym * nb_gm1

        rho_cgs = eps_tot * (MEV_TO_ERG / (C_LIGHT**2 * FM3_TO_CM3))
        P_cgs = P_tot * (MEV_TO_ERG / FM3_TO_CM3)
        return rho_cgs, P_cgs, mu_n, mu_p, mu_e, ye, ymu, M_bb, M_bp, M_pp

    def _build_tables(self):
        rho_cr = np.geomspace(1e6, self.rho_cc * 0.999, 300)
        P_cr = np.array([bsk24_P_from_rho(r) for r in rho_cr])
        nb_cr = np.array([bsk24_nb_from_rho(r) for r in rho_cr])

        nb_co = np.geomspace(self.nb_cc, 1.5, 400)
        rho_co = np.empty_like(nb_co)
        P_co = np.empty_like(nb_co)
        for i, n in enumerate(nb_co):
            rho_co[i], P_co[i] = self.core_thermo(n)[:2]

        self.P_grid = np.concatenate([P_cr, P_co])
        self.rho_grid = np.concatenate([rho_cr, rho_co])
        self.nb_grid = np.concatenate([nb_cr, nb_co])
        self.logrho_of_logP = CubicSpline(np.log(self.P_grid), np.log(self.rho_grid))
        self.lognb_of_logP = CubicSpline(np.log(self.P_grid), np.log(self.nb_grid))

    def rho_from_P(self, P):
        return float(np.exp(self.logrho_of_logP(np.log(max(P, self.P_grid[0])))))

    def nb_from_P(self, P):
        return float(np.exp(self.lognb_of_logP(np.log(max(P, self.P_grid[0])))))


class BSk24EOS:
    """Unified BSk24 EOS (Pearson+ 2018 arXiv:1903.04981) with exact 2D core symmetry thermodynamics."""
    name = "BSk24"
    nb_cc = 0.08076

    def __init__(self):
        self.rho_cc = bsk24_rho_from_nb(self.nb_cc)
        self.P_cc = bsk24_P_from_rho(self.rho_cc)
        nb_all = np.geomspace(1e-8, 1.5, 600)
        rho_all = np.array([bsk24_rho_from_nb(n) for n in nb_all])
        P_all = np.array([bsk24_P_from_rho(r) for r in rho_all])
        self.P_grid = P_all
        self.rho_grid = rho_all
        self.nb_grid = nb_all
        self.logrho_of_logP = CubicSpline(np.log(P_all), np.log(rho_all))
        self.lognb_of_logP = CubicSpline(np.log(P_all), np.log(nb_all))

        nb_c = np.geomspace(0.05, 1.5, 400)
        eps_nuc_eq = np.empty_like(nb_c)
        S_arr = np.empty_like(nb_c)
        xp_arr = np.empty_like(nb_c)
        dM = MN_MEV - MP_MEV
        for i, n in enumerate(nb_c):
            ye, ymu = bsk24_ye_ymu(n)
            xp = ye + ymu
            xp_arr[i] = xp
            eps_e, _ = lepton_eps_P_mev_fm3(ye * n, ME_MEV)
            eps_mu, _ = lepton_eps_P_mev_fm3(ymu * n, MMU_MEV)
            eps_tot = n * (bsk24_e_eq_mev(n) + MN_MEV)
            eps_nuc_eq[i] = eps_tot - eps_e - eps_mu
            mu_e = lepton_mu_mev(ye * n, ME_MEV)
            S_arr[i] = (mu_e - dM) / (4.0 * (1.0 - 2.0 * xp))
        eps_sym = eps_nuc_eq - nb_c * S_arr * (1.0 - 2.0 * xp_arr)**2 + dM * xp_arr * nb_c
        self.eps_sym_sp = CubicSpline(nb_c, eps_sym)
        self.eps_sym_d2 = self.eps_sym_sp.derivative(2)
        self.S_sp = CubicSpline(nb_c, S_arr)
        self.S_d1 = self.S_sp.derivative(1)
        self.S_d2 = self.S_sp.derivative(2)

    def eps_nuc_mev_fm3(self, nb, np_):
        xp = np_ / nb
        dM = MN_MEV - MP_MEV
        return float(self.eps_sym_sp(nb)) + nb * float(self.S_sp(nb)) * (1.0 - 2.0 * xp)**2 - dM * np_

    def core_thermo(self, nb):
        ye, ymu = bsk24_ye_ymu(nb)
        xp = ye + ymu
        np_ = xp * nb
        ne = ye * nb
        mu_e = lepton_mu_mev(ne, ME_MEV)
        # Exact analytical 2nd derivatives of eps_sym(nb) + (S(nb)/nb)*(nb - 2*np_)^2 - dM*np_
        S0 = float(self.S_sp(nb))
        S1 = float(self.S_d1(nb))
        S2 = float(self.S_d2(nb))
        Q = S0 / nb
        Qp = (S1 * nb - S0) / (nb**2)
        Qpp = (S2 * nb**2 - 2.0 * S1 * nb + 2.0 * S0) / (nb**3)
        D = nb - 2.0 * np_
        M_bb = float(self.eps_sym_d2(nb)) + Qpp * D**2 + 4.0 * Qp * D + 2.0 * Q
        M_bp = -4.0 * (Qp * D + Q)
        M_pp = 8.0 * Q
        rho_cgs = bsk24_rho_from_nb(nb)
        P_cgs = bsk24_P_from_rho(rho_cgs)
        mu_n_exact = (P_cgs + rho_cgs * C_LIGHT**2) / (nb / FM3_TO_CM3) / MEV_TO_ERG
        mu_p_exact = mu_n_exact - mu_e
        return rho_cgs, P_cgs, mu_n_exact, mu_p_exact, mu_e, ye, ymu, M_bb, M_bp, M_pp

    def rho_from_P(self, P):
        return float(np.exp(self.logrho_of_logP(np.log(max(P, self.P_grid[0])))))

    def nb_from_P(self, P):
        return float(np.exp(self.lognb_of_logP(np.log(max(P, self.P_grid[0])))))


def thermodynamic_jacobian_3x3(nb, ye, ymu, M_bb, M_bp, M_pp):
    """
    Exact 3x3 thermodynamic partial derivatives d(n_b, n_e, n_mu)/d(P, eta_e, eta_mu)
    in MeV-fm units, plus frozen sound speed (c_s/c)^2 and exact buoyancy derivatives.
    """
    ne = ye * nb
    nmu = ymu * nb
    np_ = ne + nmu
    M_ee = lepton_dmu_dn_mev_fm3(ne, ME_MEV)
    if ymu > 1e-12:
        M_mumu = lepton_dmu_dn_mev_fm3(nmu, MMU_MEV)
        J = np.array([
            [nb * M_bb + np_ * M_bp, nb * M_bp + np_ * M_pp + ne * M_ee, nb * M_bp + np_ * M_pp + nmu * M_mumu],
            [-M_bp,                  -M_pp - M_ee,                        -M_pp],
            [-M_bp,                  -M_pp,                               -M_pp - M_mumu],
        ], dtype=float)
        Jinv = np.linalg.inv(J)
        dP_dnb_froz = J[0, 0] + ye * J[0, 1] + ymu * J[0, 2]
        dP_dnb_eq = 1.0 / Jinv[0, 0]
        return Jinv, dP_dnb_froz, dP_dnb_eq, float(J[0, 1])
    else:
        J2 = np.array([
            [nb * M_bb + np_ * M_bp, nb * M_bp + np_ * M_pp + ne * M_ee],
            [-M_bp,                  -M_pp - M_ee],
        ], dtype=float)
        J2inv = np.linalg.inv(J2)
        dP_dnb_froz = J2[0, 0] + ye * J2[0, 1]
        dP_dnb_eq = 1.0 / J2inv[0, 0]
        Jinv = np.zeros((3, 3))
        Jinv[:2, :2] = J2inv
        return Jinv, dP_dnb_froz, dP_dnb_eq, float(J2[0, 1])


# ============================================================================
# 2. PAIRING GAPS (Ho+ 2015 Table II, arXiv:1412.7759) & ENTRAINMENT (GH 2005)
# ============================================================================

def gap_ho2015_mev(kF, d0, k0, k1, k2, k3):
    out = np.zeros_like(kF, dtype=float)
    mask = (kF > k0) & (kF < k2)
    kf = kF[mask]
    out[mask] = d0 * ((kf - k0)**2 / ((kf - k0)**2 + k1)) * ((kf - k2)**2 / ((kf - k2)**2 + k3))
    return out


def Tcn_profile_K(kFn, model="TTav"):
    kFn = np.asarray(kFn, dtype=float)
    if model == "A":
        return np.full_like(kFn, 6.0e8)
    elif model == "TTav":
        Delta = gap_ho2015_mev(kFn, 3.0, 1.1, 0.60, 2.92, 3.0)
        return 0.1187 * Delta * (MEV_TO_ERG / KB)
    elif model == "EEHO":
        Delta = gap_ho2015_mev(kFn, 0.48, 1.28, 0.10, 2.37, 0.02)
        return 0.1187 * Delta * (MEV_TO_ERG / KB)
    elif model == "SYHHP":
        Delta = gap_ho2015_mev(kFn, 1.0, 2.08, 0.04, 2.70, 0.013)
        return 0.1187 * Delta * (MEV_TO_ERG / KB)
    elif model == "B_wide":
        Delta = gap_ho2015_mev(kFn, 3.0, 1.1, 0.60, 2.92, 3.0)
        Traw = 0.1187 * Delta * (MEV_TO_ERG / KB)
        return Traw * (6.0e8 / max(float(np.max(Traw)), 1.0)) if np.max(Traw) > 0 else Traw
    elif model == "C_narrow":
        Delta = gap_ho2015_mev(kFn, 1.0, 1.75, 0.06, 2.65, 0.03)
        Traw = 0.1187 * Delta * (MEV_TO_ERG / KB)
        return Traw * (6.0e8 / max(float(np.max(Traw)), 1.0)) if np.max(Traw) > 0 else Traw
    else:
        raise ValueError(f"Unknown neutron pairing model: {model}")


def Tcp_profile_K(kFp, model="CCDK"):
    kFp = np.asarray(kFp, dtype=float)
    if model == "A":
        return np.full_like(kFp, 5.0e9)
    elif model == "CCDK":
        Delta = gap_ho2015_mev(kFp, 102.0, 0.0, 9.0, 1.3, 1.5)
        return 0.5669 * Delta * (MEV_TO_ERG / KB)
    elif model == "AO":
        Delta = gap_ho2015_mev(kFp, 14.0, 0.15, 0.22, 1.05, 3.8)
        return 0.5669 * Delta * (MEV_TO_ERG / KB)
    else:
        raise ValueError(f"Unknown proton pairing model: {model}")


def phi_superfluid(T, Tc, triplet=False):
    if Tc <= 0.0 or T >= Tc:
        return 1.0
    tau = max(T / Tc, 1e-6)
    if triplet:
        v = np.sqrt(1.0 - tau) * (0.7893 + 1.188 / tau)
    else:
        v = np.sqrt(1.0 - tau) * (1.456 - 0.157 / np.sqrt(tau) + 1.764 / tau)
    return float(
        (0.9443 + np.sqrt(0.0557**2 + (0.1886 * v)**2))**0.5
        * np.exp(1.753 - np.sqrt(1.753**2 + v**2))
    )


def entrainment_Yik(nb, xp, mu_n_mev, mu_p_mev, T_loc, Tcn, Tcp, interaction="BJ"):
    """
    Relativistic finite-T entrainment matrix Y_nn, Y_pp, Y_np [fm^-3 MeV^-1]
    from Gusakov & Haensel (2005) astro-ph/0508104 (BJ v6 or Reid v6 Landau parameters)
    with relativistic mass substitution m_i -> mu_i preserving sum_k mu_k Y_ik = n_i at T=0.
    """
    nn = nb * (1.0 - xp)
    np_ = nb * xp
    delta = (nn - np_) / nb
    kF_sym = (1.5 * np.pi**2 * nb)**(1.0 / 3.0)
    kF_pure = (3.0 * np.pi**2 * nb)**(1.0 / 3.0)
    kFn = (3.0 * np.pi**2 * nn)**(1.0 / 3.0)
    kFp = (3.0 * np.pi**2 * max(np_, 1e-12))**(1.0 / 3.0)

    kfs = np.clip(kF_sym, 1.0, 2.2)
    kfp_u = np.clip(kF_pure, 0.75, 3.0)
    if interaction == "BJ":
        F1_sym = -0.6854 + 0.6724 * kfs - 0.5180 * kfs**2
        F1p_sym = 1.723 - 1.520 * kfs + 0.03498 * kfs**2
        F1_pure = 0.1473 + 0.7372 * kfp_u - 1.0414 * kfp_u**2 + 0.1958 * kfp_u**3
    else:
        F1_sym = 1.034 - 1.866 * kfs + 0.5455 * kfs**2
        F1p_sym = 0.6973 + 0.1403 * kfs - 0.5303 * kfs**2
        F1_pure = -0.2729 + 1.5545 * kfp_u - 1.3225 * kfp_u**2 + 0.2393 * kfp_u**3

    ms_sym = max(1.0 + F1_sym / 3.0, 0.25)
    ms_pure = max(1.0 + F1_pure / 3.0, 0.25)
    N0_sym = ms_sym * MN_MEV * kF_sym / (np.pi**2 * HBARC_MEV_FM**2)
    N0_pure = ms_pure * MN_MEV * kF_pure / (np.pi**2 * HBARC_MEV_FM**2)

    a = (F1_sym + F1p_sym) / (2.0 * N0_sym)
    c = (F1_sym - F1p_sym) / (2.0 * N0_sym)
    b = F1_pure / N0_pure - a
    f1_nn = a + delta * b
    f1_pp = a - delta * b
    f1_np = c

    denom_n = 1.0 - (mu_n_mev * kFn / (3.0 * np.pi**2 * HBARC_MEV_FM**2)) * (
        f1_nn + (mu_p_mev / mu_n_mev) * (kFp / kFn)**2 * f1_np
    )
    denom_p = 1.0 - (mu_p_mev * kFp / (3.0 * np.pi**2 * HBARC_MEV_FM**2)) * (
        f1_pp + (mu_n_mev / mu_p_mev) * (kFn / kFp)**2 * f1_np
    )
    mn_s = mu_n_mev / max(denom_n, 0.2)
    mp_s = mu_p_mev / max(denom_p, 0.2)

    N0n = mn_s * kFn / (np.pi**2 * HBARC_MEV_FM**2)
    N0p = mp_s * kFp / (np.pi**2 * HBARC_MEV_FM**2)
    F1_nn = f1_nn * N0n
    F1_pp = f1_pp * N0p
    F1_np = f1_np * np.sqrt(N0n * N0p)

    Phi_n = phi_superfluid(T_loc, Tcn, triplet=True)
    Phi_p = phi_superfluid(T_loc, Tcp, triplet=False)

    S = (1.0 + F1_nn * Phi_n / 3.0) * (1.0 + F1_pp * Phi_p / 3.0) - (F1_np / 3.0)**2 * Phi_n * Phi_p
    gam_nn = (mu_n_mev / mn_s) / S * ((1.0 + F1_nn / 3.0) * (1.0 + F1_pp * Phi_p / 3.0) - (F1_np / 3.0)**2 * Phi_p)
    gam_pp = (mu_p_mev / mp_s) / S * ((1.0 + F1_pp / 3.0) * (1.0 + F1_nn * Phi_n / 3.0) - (F1_np / 3.0)**2 * Phi_n)
    gam_np = (1.0 / 3.0) * (mu_p_mev / np.sqrt(mn_s * mp_s)) / S * ((kFp / kFn)**1.5) * F1_np * (1.0 - Phi_p)

    Ynn = (nn / mu_n_mev) * gam_nn * (1.0 - Phi_n)
    Ypp = (np_ / mu_p_mev) * gam_pp * (1.0 - Phi_p)
    Ynp = (nn / mu_p_mev) * gam_np * (1.0 - Phi_n)

    if Phi_n >= 1.0 - 1e-12 or Ynn <= 1e-18:
        return Ynn, Ypp, Ynp, np.inf, np.inf, 0.0, 0.0, mn_s / mu_n_mev, mp_s / mu_p_mev

    fn_sf = (mu_n_mev * Ynn + mu_p_mev * Ynp) / nb
    if Ypp > 1e-18:
        detY = Ynn * Ypp - Ynp**2
        h = mu_n_mev * nb * (nb * Ypp / (mu_n_mev * detY) - 1.0)
    else:
        h = mu_n_mev * nb * (nb / (mu_n_mev * Ynn) - 1.0)
    h1 = mu_n_mev * nb * (nb / (mu_n_mev * Ynn + mu_p_mev * Ynp) - 1.0)
    dh = h / h1 - 1.0
    return Ynn, Ypp, Ynp, h, h1, dh, fn_sf, mn_s / mu_n_mev, mp_s / mu_p_mev


# ============================================================================
# 3. RELATIVISTIC TOV + HARTLE FRAME-DRAGGING SOLVER
# ============================================================================

def _count_physical_nodes(arr, rel_thresh=1e-4):
    """Count interior sign changes of an eigenfunction ignoring exponentially
    suppressed machine-roundoff tails (|arr| <= rel_thresh * max|arr|)."""
    if len(arr) < 2:
        return 0
    peak = float(np.max(np.abs(arr)))
    if peak <= 1e-30:
        return 0
    sig = arr[np.abs(arr) > rel_thresh * peak]
    if len(sig) < 2:
        return 0
    return int(np.sum(np.diff(np.sign(sig)) != 0))


def _sample_tov_star_on_grid(eos, M, R, r_cc, I_mom, P_sp, m_sp, nu_sp, w_sp, P_surf, n_core_grid, n_crust_grid):
    """Evaluate a solved TOV+Hartle star on a clean core + crust radial grid."""
    r_core = np.linspace(1e3, r_cc, n_core_grid)
    r_crust = np.linspace(r_cc, R * 0.9999, n_crust_grid)[1:]
    r_all = np.concatenate([r_core, r_crust])

    m_arr = m_sp(r_all)
    P_arr = np.maximum(P_sp(r_all), P_surf)
    nu_arr = nu_sp(r_all)
    varpi_arr = w_sp(r_all)
    omega_arr = 1.0 - varpi_arr
    rho_arr = np.exp(eos.logrho_of_logP(np.log(np.maximum(P_arr, eos.P_grid[0]))))
    nb_arr = np.exp(eos.lognb_of_logP(np.log(np.maximum(P_arr, eos.P_grid[0]))))
    w0_arr = rho_arr * C_LIGHT**2 + P_arr
    e2lam_arr = 1.0 / (1.0 - 2.0 * G_NEWTON * m_arr / (C_LIGHT**2 * r_all))
    lam_arr = 0.5 * np.log(e2lam_arr)

    g_arr = G_NEWTON * (m_arr + 4.0 * np.pi * r_all**3 * P_arr / C_LIGHT**2) / (
        C_LIGHT**2 * r_all * (r_all - 2.0 * G_NEWTON * m_arr / C_LIGHT**2))
    lam_p_arr = (4.0 * np.pi * G_NEWTON * r_all**2 * rho_arr / C_LIGHT**2
                 - G_NEWTON * m_arr / (C_LIGHT**2 * r_all)) * e2lam_arr / r_all
    dP_dr_arr = -w0_arr * g_arr

    N = len(r_all)
    ye_arr = np.zeros(N); ymu_arr = np.zeros(N)
    mun_arr = np.zeros(N); mup_arr = np.zeros(N); mue_arr = np.zeros(N)
    cs2_froz = np.zeros(N); cs2_eq = np.zeros(N); A_sch = np.zeros(N)
    Jinv_arr = np.zeros((N, 3, 3))
    J01_core = np.zeros(n_core_grid)

    for i in range(n_core_grid):
        nb = nb_arr[i]
        _, _, mun, mup, mue, ye, ymu, Mbb, Mbp, Mpp = eos.core_thermo(nb)
        ye_arr[i] = ye; ymu_arr[i] = ymu
        mun_arr[i] = mun; mup_arr[i] = mup; mue_arr[i] = mue
        Jinv, dP_dnb_froz, dP_dnb_eq, j01 = thermodynamic_jacobian_3x3(nb, ye, ymu, Mbb, Mbp, Mpp)
        Jinv_arr[i] = Jinv
        J01_core[i] = j01
        w0_mev = w0_arr[i] * FM3_TO_CM3 / MEV_TO_ERG
        cs2_froz[i] = (nb * dP_dnb_froz) / w0_mev
        cs2_eq[i] = (nb * dP_dnb_eq) / w0_mev
        A_sch[i] = g_arr[i] * (1.0 / cs2_froz[i] - 1.0 / cs2_eq[i])

    cs2_eq[n_core_grid:] = bsk24_cs2_crust(rho_arr[n_core_grid:])
    cs2_froz[n_core_grid:] = cs2_eq[n_core_grid:]
    A_sch[n_core_grid:] = 0.0
    cs2_cc_right = float(bsk24_cs2_crust(rho_arr[n_core_grid - 1]))

    mu_idx = np.where(ymu_arr[:n_core_grid] > 1e-6)[0]
    i_mu = int(mu_idx[-1]) if len(mu_idx) > 0 else 0
    r_mu = r_all[i_mu]

    ne_arr = ye_arr * nb_arr
    nmu_arr = ymu_arr * nb_arr
    dP_dr_mev_fm3_per_cm = dP_dr_arr * (FM3_TO_CM3 / MEV_TO_ERG)
    dnb_dr_over_nb = np.zeros(N)
    dne_dr_over_ne = np.zeros(N)
    dnmu_dr_over_nmu = np.zeros(N)
    for i in range(n_core_grid):
        dnb_dr_over_nb[i] = Jinv_arr[i, 0, 0] * dP_dr_mev_fm3_per_cm[i] / nb_arr[i]
        dne_dr_over_ne[i] = Jinv_arr[i, 1, 0] * dP_dr_mev_fm3_per_cm[i] / max(ne_arr[i], 1e-30)
        if ymu_arr[i] > 1e-12:
            dnmu_dr_over_nmu[i] = Jinv_arr[i, 2, 0] * dP_dr_mev_fm3_per_cm[i] / nmu_arr[i]

    kFn_c = (3.0 * np.pi**2 * nb_arr[:n_core_grid] * (1.0 - ye_arr[:n_core_grid] - ymu_arr[:n_core_grid]))**(1.0 / 3.0)
    kFp_c = (3.0 * np.pi**2 * nb_arr[:n_core_grid] * (ye_arr[:n_core_grid] + ymu_arr[:n_core_grid]))**(1.0 / 3.0)
    Tcp_ccdk = Tcp_profile_K(kFp_c, "CCDK")

    Omega_0 = np.sqrt(G_NEWTON * M / R**3)
    nu_K = 0.65 * Omega_0 / (2.0 * np.pi)

    return {
        "eos_name": eos.name, "M": M, "M_msun": M / MSUN, "R": R, "r_cc": r_cc, "r_mu": r_mu,
        "I": I_mom, "Omega_0": Omega_0, "nu_K": nu_K, "n_core": n_core_grid, "i_mu": i_mu,
        "r": r_all, "m": m_arr, "P": P_arr, "rho": rho_arr, "nb": nb_arr, "w0": w0_arr,
        "nu": nu_arr, "lam": lam_arr, "g": g_arr, "lam_p": lam_p_arr, "omega": omega_arr,
        "ye": ye_arr, "ymu": ymu_arr, "ne": ne_arr, "nmu": nmu_arr,
        "mun": mun_arr, "mup": mup_arr, "mue": mue_arr,
        "cs2_froz": cs2_froz, "cs2_eq": cs2_eq, "A": A_sch, "cs2_cc_right": cs2_cc_right,
        "Jinv": Jinv_arr, "J01_core": J01_core, "kFn_core": kFn_c, "kFp_core": kFp_c,
        "Tcp_ccdk": Tcp_ccdk,
        "dnb_over_nb": dnb_dr_over_nb, "dne_over_ne": dne_dr_over_ne, "dnmu_over_nmu": dnmu_dr_over_nmu,
        "rho_c": rho_arr[0], "nb_c": nb_arr[0],
        "_eos": eos, "_P_sp": P_sp, "_m_sp": m_sp, "_nu_sp": nu_sp, "_w_sp": w_sp, "_P_surf": P_surf,
    }


def resample_star_grid(st_src, n_core_grid, n_crust_grid):
    """Resample an already-solved TOV+Hartle star onto a new (n_core, n_crust) grid."""
    return _sample_tov_star_on_grid(
        st_src["_eos"], st_src["M"], st_src["R"], st_src["r_cc"], st_src["I"],
        st_src["_P_sp"], st_src["_m_sp"], st_src["_nu_sp"], st_src["_w_sp"],
        st_src["_P_surf"], n_core_grid, n_crust_grid
    )


def solve_tov_hartle(eos, M_target_msun, r_max=2.0e6, n_core_grid=400, n_crust_grid=120):
    """Solve relativistic TOV + Hartle slow-rotation frame-dragging equation."""
    P_surf = eos.P_grid[0] * 10.0

    def integrate_star(P_c, fast=False):
        rho_c = eos.rho_from_P(P_c)
        r0 = 100.0
        m0 = (4.0 / 3.0) * np.pi * r0**3 * rho_c
        P0 = P_c - (2.0 * np.pi * G_NEWTON / 3.0) * (rho_c + P_c / C_LIGHT**2) * (rho_c + 3.0 * P_c / C_LIGHT**2) * r0**2
        dw0 = (8.0 * np.pi * G_NEWTON / (5.0 * C_LIGHT**2)) * (rho_c + P_c / C_LIGHT**2) * r0

        def rhs(r, y):
            m, P, nu, w, z = y
            if P <= P_surf:
                return [0.0, 0.0, 0.0, 0.0, 0.0]
            rho = eos.rho_from_P(P)
            w_mass = rho + P / C_LIGHT**2
            denom = r * (r - 2.0 * G_NEWTON * m / C_LIGHT**2)
            dm = 4.0 * np.pi * r**2 * rho
            dnu = G_NEWTON * (m + 4.0 * np.pi * r**3 * P / C_LIGHT**2) / (C_LIGHT**2 * denom)
            dP = -w_mass * C_LIGHT**2 * dnu
            e2lam = 1.0 / (1.0 - 2.0 * G_NEWTON * m / (C_LIGHT**2 * r))
            j = np.exp(-nu) / np.sqrt(e2lam)
            dj = -4.0 * np.pi * G_NEWTON * r * w_mass * e2lam * j / C_LIGHT**2
            return [dm, dP, dnu, z / (r**4 * j), -4.0 * r**3 * dj * w]

        def ev_surf(r, y):
            return y[1] - P_surf
        ev_surf.terminal = True
        ev_surf.direction = -1
        if fast:
            return solve_ivp(rhs, (r0, r_max), [m0, P0, 0.0, 1.0, (r0**4) * dw0],
                             events=ev_surf, method="RK45", rtol=1e-8, atol=1e-10, max_step=3.5e4)
        return solve_ivp(rhs, (r0, r_max), [m0, P0, 0.0, 1.0, (r0**4) * dw0],
                         events=ev_surf, method="DOP853", rtol=1e-10, atol=1e-12, max_step=1.5e4)

    def mass_resid(logPc):
        return integrate_star(np.exp(logPc), fast=True).y[0, -1] / MSUN - M_target_msun

    logPc_grid = np.linspace(np.log(2.0e34), np.log(1.5e36), 14)
    prev_m = integrate_star(np.exp(logPc_grid[0]), fast=True).y[0, -1] / MSUN
    idx = None
    for i in range(1, len(logPc_grid)):
        cur_m = integrate_star(np.exp(logPc_grid[i]), fast=True).y[0, -1] / MSUN
        if (prev_m - M_target_msun) * (cur_m - M_target_msun) <= 0:
            idx = i - 1
            break
        prev_m = cur_m
    if idx is None:
        raise RuntimeError(f"Mass {M_target_msun} Msun not bracketed")
    logPc = brentq(mass_resid, logPc_grid[idx], logPc_grid[idx + 1], rtol=1e-9)
    sol = integrate_star(np.exp(logPc), fast=False)

    R = sol.t[-1]
    M = sol.y[0, -1]
    nu_R_raw = sol.y[2, -1]
    nu_shift = 0.5 * np.log(1.0 - 2.0 * G_NEWTON * M / (C_LIGHT**2 * R)) - nu_R_raw
    e2lam_R = 1.0 / (1.0 - 2.0 * G_NEWTON * M / (C_LIGHT**2 * R))
    j_R_raw = np.exp(-nu_R_raw) / np.sqrt(e2lam_R)
    w_R_raw = sol.y[3, -1]
    dw_R_raw = sol.y[4, -1] / (R**4 * j_R_raw)
    w_scale = 1.0 / (w_R_raw + (R / 3.0) * dw_R_raw)
    I_mom = C_LIGHT**2 * R**4 * (dw_R_raw * w_scale) / (6.0 * G_NEWTON)

    P_sp = CubicSpline(sol.t, sol.y[1])
    m_sp = CubicSpline(sol.t, sol.y[0])
    nu_sp = CubicSpline(sol.t, sol.y[2] + nu_shift)
    w_sp = CubicSpline(sol.t, sol.y[3] * w_scale)
    r_cc = brentq(lambda r: float(P_sp(r)) - eos.P_cc, sol.t[0], R)

    return _sample_tov_star_on_grid(
        eos, M, R, r_cc, I_mom, P_sp, m_sp, nu_sp, w_sp, P_surf, n_core_grid, n_crust_grid
    )


# ============================================================================
# PART A: EXACT 2x2 RELATIVISTIC / NEWTONIAN NORMAL r-MODE SOLVER
# ============================================================================

def solve_normal_rmodes(st, nu_hz, m=2, gr=True, include_crust=True, n_modes=3):
    """
    Solve Kraav, Gusakov & Kantor (2024) Eqs. (444)-(452) as a generalized
    eigenvalue problem M u = sigma1 * N u using 2nd-order midpoint discretization,
    exact crust-side limits at r_cc^+ (no core-buoyancy smearing into the crust),
    and thresholded physical node counting (eliminating roundoff-tail overtone swaps).
    """
    Om = 2.0 * np.pi * nu_hz
    nc = st["n_core"]
    N_end = len(st["r"]) if include_crust else nc
    r = st["r"][:N_end]
    g = st["g"][:N_end]
    w0 = st["w0"][:N_end]
    cs2 = st["cs2_froz"][:N_end]
    A = st["A"][:N_end]

    k_plus = (2 * m + 1) / (2 * m + 3)
    k_minus = 1.0 / (2 * m + 1)
    gam1 = m**2 / ((m + 1)**2 * (2 * m + 3))
    gam2 = m**3 * (9 - m * (3 * m + 2)) / ((m + 1) * (2 * m + 3))

    if gr:
        nu_m = st["nu"][:N_end]
        lam_m = st["lam"][:N_end]
        lam_p = st["lam_p"][:N_end]
        omega = st["omega"][:N_end]
        g_rel = g
        gam2_eff = gam2
    else:
        nu_m = np.zeros(N_end)
        lam_m = np.zeros(N_end)
        lam_p = np.zeros(N_end)
        omega = np.zeros(N_end)
        g_rel = np.zeros(N_end)
        gam2_eff = 0.0

    F = 2.0 * r * (lam_p - g / cs2) + 5.0
    C1 = -2.0 * r * k_plus / (m + 1)**2
    C2 = (k_plus / (m + 1)**2) * (2.0 * r * g_rel * (m + 1) - F - 2 * m - 1)
    C3 = (r**2 * np.exp(-2.0 * nu_m) / (C_LIGHT**2 * m**2 * (m + 1)**2)) * (gam2_eff + 8.0 * m * gam1 / cs2)
    G1 = A + g_rel * (m - 1) - m / r
    G2 = A * C_LIGHT**2 * g * (m + 1)**2 * np.exp(2.0 * nu_m) / (4.0 * r * m * k_minus)
    Pi = -4.0 * r * m * np.exp(-2.0 * nu_m) * w0 / (C_LIGHT**2 * (m + 1)**2 * (2 * m + 1))

    cs2_cr0 = st["cs2_cc_right"]
    F_cr0 = 2.0 * r[nc - 1] * (lam_p[nc - 1] - g[nc - 1] / cs2_cr0) + 5.0
    C2_cr0 = (k_plus / (m + 1)**2) * (2.0 * r[nc - 1] * g_rel[nc - 1] * (m + 1) - F_cr0 - 2 * m - 1)
    C3_cr0 = (r[nc - 1]**2 * np.exp(-2.0 * nu_m[nc - 1]) / (C_LIGHT**2 * m**2 * (m + 1)**2)) * (
        gam2_eff + 8.0 * m * gam1 / cs2_cr0)
    G1_cr0 = g_rel[nc - 1] * (m - 1) - m / r[nc - 1]
    G2_cr0 = 0.0

    R = st["R"]
    Om0 = st["Omega_0"]
    scale_xi = Om / Om0
    dim = 2 * N_end
    M_mat = lil_matrix((dim, dim), dtype=float)
    N_mat = lil_matrix((dim, dim), dtype=float)

    c_cen = (m + 1)**2 / (2.0 * (2 * m + 1))
    M_mat[0, 0] = c_cen * (2.0 * omega[0] / (m + 1))
    M_mat[0, 1] = -scale_xi
    N_mat[0, 0] = -c_cen

    for i in range(N_end - 1):
        dr = r[i + 1] - r[i]
        if include_crust and i == nc - 1:
            c1_m = 0.5 * (C1[i] + C1[i + 1])
            c2_m = 0.5 * (C2_cr0 + C2[i + 1])
            c3_m = 0.5 * (C3_cr0 + C3[i + 1])
            om_m = 0.5 * (omega[i] + omega[i + 1])
            g1_m = 0.5 * (G1_cr0 + G1[i + 1])
            g2_m = 0.5 * (G2_cr0 + G2[i + 1])
        else:
            c1_m = 0.5 * (C1[i] + C1[i + 1])
            c2_m = 0.5 * (C2[i] + C2[i + 1])
            c3_m = 0.5 * (C3[i] + C3[i + 1])
            om_m = 0.5 * (omega[i] + omega[i + 1])
            g1_m = 0.5 * (G1[i] + G1[i + 1])
            g2_m = 0.5 * (G2[i] + G2[i + 1])

        row1 = 2 * i + 1
        M_mat[row1, 2 * i]     = 0.5 * (Om**2 * c3_m + 2.0 * om_m / (m + 1))
        M_mat[row1, 2 * i + 2] = 0.5 * (Om**2 * c3_m + 2.0 * om_m / (m + 1))
        M_mat[row1, 2 * i + 1] = scale_xi * (-c1_m / dr + 0.5 * c2_m)
        M_mat[row1, 2 * i + 3] = scale_xi * (c1_m / dr + 0.5 * c2_m)
        N_mat[row1, 2 * i]     = -0.5
        N_mat[row1, 2 * i + 2] = -0.5

        row2 = 2 * i + 2
        M_mat[row2, 2 * i]     = -1.0 + 0.5 * dr * g1_m
        M_mat[row2, 2 * i + 2] = 1.0 + 0.5 * dr * g1_m
        M_mat[row2, 2 * i + 1] = 0.5 * dr * (g2_m / Om**2) * scale_xi
        M_mat[row2, 2 * i + 3] = 0.5 * dr * (g2_m / Om**2) * scale_xi

    row_s = dim - 1
    if include_crust:
        M_mat[row_s, dim - 2] = Om**2 * Pi[-1] / (w0[-1] * g[-1] * R)
        M_mat[row_s, dim - 1] = -scale_xi / R
    else:
        M_mat[row_s, dim - 1] = scale_xi / R

    sig_shift = -(2.0 * omega[nc - 1] / (m + 1)) if gr else 0.0
    # Fast exact sparse shift-invert via banded LU (with dense QZ fallback)
    vals = None
    try:
        M_csc = M_mat.tocsc()
        N_csc = N_mat.tocsc()
        sigma_use = (sig_shift - 0.03) if gr else -0.005
        lu = splu((M_csc - sigma_use * N_csc).tocsc())
        OP = LinearOperator((dim, dim), matvec=lambda x: lu.solve(N_csc.dot(x)), dtype=float)
        v0 = np.linspace(1.0, 2.0, dim)
        k_req = min(max(n_modes + 8, 12), dim - 2)
        mu_vals, vecs = eigs(OP, k=k_req, which="LM", v0=v0, tol=1e-11)
        vals = sigma_use + 1.0 / mu_vals
    except Exception:
        vals, vecs = eig(M_mat.toarray(), N_mat.toarray())

    modes = []
    for k in range(len(vals)):
        if not np.isfinite(vals[k]) or abs(vals[k].imag) > 1e-4 * max(1.0, abs(vals[k].real)):
            continue
        sig1 = float(vals[k].real)
        if abs(sig1) > 5.0:
            continue
        v = vecs[:, k].real
        Tm = v[0::2]
        xi = v[1::2] * scale_xi
        if abs(Tm[-1]) > 1e-15:
            sgn = Tm[-1]
            Tm = Tm / sgn
            xi = xi / sgn
        nodes = _count_physical_nodes(Tm[2:nc], rel_thresh=1e-4)
        modes.append({"sigma1": sig1, "nodes": nodes, "r": r, "Tm": Tm, "xi": xi})

    if not any(md["nodes"] == 0 for md in modes):
        vals, vecs = eig(M_mat.toarray(), N_mat.toarray())
        modes = []
        for k in range(len(vals)):
            if not np.isfinite(vals[k]) or abs(vals[k].imag) > 1e-4 * max(1.0, abs(vals[k].real)):
                continue
            sig1 = float(vals[k].real)
            if abs(sig1) > 5.0:
                continue
            v = vecs[:, k].real
            Tm = v[0::2]
            xi = v[1::2] * scale_xi
            if abs(Tm[-1]) > 1e-15:
                sgn = Tm[-1]
                Tm = Tm / sgn
                xi = xi / sgn
            nodes = _count_physical_nodes(Tm[2:nc], rel_thresh=1e-4)
            modes.append({"sigma1": sig1, "nodes": nodes, "r": r, "Tm": Tm, "xi": xi})

    modes.sort(key=lambda d: (d["nodes"], abs(d["sigma1"] - sig_shift)))
    return modes[:max(n_modes, 6)]


def build_multidomain_bg(eos, st_ref):
    """Build smooth subdomain splines of cs2_froz(r) and A(r) for exact O(h^2)
    cell-midpoint convergence testing."""
    P_sp = st_ref["_P_sp"]; m_sp = st_ref["_m_sp"]
    nu_sp = st_ref["_nu_sp"]; w_sp = st_ref["_w_sp"]
    P_surf = st_ref["_P_surf"]
    r_cc = st_ref["r_cc"]; R = st_ref["R"]; R_surf = st_ref["r"][-1]
    r_mu = brentq(lambda rv: eos.core_thermo(eos.nb_from_P(float(P_sp(rv))))[4] - MMU_MEV,
                  1e3, r_cc, rtol=1e-12)

    def _eval_core(r_arr, force_npe=False):
        cf_a = np.empty_like(r_arr); A_a = np.empty_like(r_arr)
        for idx, rv in enumerate(r_arr):
            P_v = max(float(P_sp(rv)), P_surf); m_v = float(m_sp(rv))
            rho_v = eos.rho_from_P(P_v); nb_v = eos.nb_from_P(P_v)
            w0_v = rho_v * C_LIGHT**2 + P_v
            g_v = G_NEWTON * (m_v + 4.0 * np.pi * rv**3 * P_v / C_LIGHT**2) / (
                C_LIGHT**2 * rv * (rv - 2.0 * G_NEWTON * m_v / C_LIGHT**2))
            _, _, _, _, _, ye, ymu, Mbb, Mbp, Mpp = eos.core_thermo(nb_v)
            if force_npe:
                ymu = 0.0
            _, dPf, dPe, _ = thermodynamic_jacobian_3x3(nb_v, ye, ymu, Mbb, Mbp, Mpp)
            w0m = w0_v * FM3_TO_CM3 / MEV_TO_ERG
            cf = nb_v * dPf / w0m; ce = nb_v * dPe / w0m
            cf_a[idx] = cf; A_a[idx] = g_v * (1.0 / cf - 1.0 / ce)
        return cf_a, A_a

    u_in = np.linspace(0.0, 1.0, 120)
    r_in_desc = r_mu - (r_mu - 1e3) * (u_in**2)
    cf_in, A_in = _eval_core(r_in_desc, force_npe=False)
    r_out_g = np.linspace(r_mu, r_cc, 60)
    cf_out, A_out = _eval_core(r_out_g, force_npe=True)
    return {
        "eos": eos, "R": R, "r_cc": r_cc, "r_mu": r_mu, "R_surf": R_surf,
        "Omega_0": st_ref["Omega_0"], "P_surf": P_surf,
        "P_sp": P_sp, "m_sp": m_sp, "nu_sp": nu_sp, "w_sp": w_sp,
        "cf_in_sp": CubicSpline(u_in, cf_in), "A_in_sp": CubicSpline(u_in, A_in),
        "cf_out_sp": CubicSpline(r_out_g, cf_out), "A_out_sp": CubicSpline(r_out_g, A_out),
    }


def solve_normal_multidomain_o2(bg, nu_hz, n_in, n_out, n_cr, sig_target, include_crust=True, m=2):
    """Exact cell-midpoint O(h^2) solver on domain-split mesh with sparse shift-invert splu."""
    eos = bg["eos"]; r_mu = bg["r_mu"]; r_cc = bg["r_cc"]
    R = bg["R"]; R_surf = bg["R_surf"]; P_surf = bg["P_surf"]
    P_sp = bg["P_sp"]; m_sp = bg["m_sp"]; nu_sp = bg["nu_sp"]; w_sp = bg["w_sp"]

    u = np.linspace(1.0, 0.0, n_in)
    r_1 = r_mu - (r_mu - 1e3) * (u**2)
    r_2 = np.linspace(r_mu, r_cc, n_out + 1)[1:]
    r_core = np.concatenate([r_1, r_2])
    nc = len(r_core)
    r = np.concatenate([r_core, np.linspace(r_cc, R_surf, n_cr + 1)[1:]]) if include_crust else r_core
    N = len(r)

    Om = 2.0 * np.pi * nu_hz
    scale_xi = Om / bg["Omega_0"]
    k_plus = (2 * m + 1) / (2 * m + 3)
    k_minus = 1.0 / (2 * m + 1)
    gam1 = m**2 / ((m + 1)**2 * (2 * m + 3))
    gam2 = m**3 * (9 - m * (3 * m + 2)) / ((m + 1) * (2 * m + 3))

    dim = 2 * N
    M_mat = lil_matrix((dim, dim), dtype=float)
    N_mat = lil_matrix((dim, dim), dtype=float)

    om0 = 1.0 - float(w_sp(r[0]))
    c_cen = (m + 1)**2 / (2.0 * (2 * m + 1))
    M_mat[0, 0] = c_cen * (2.0 * om0 / (m + 1))
    M_mat[0, 1] = -scale_xi
    N_mat[0, 0] = -c_cen

    r_mid = 0.5 * (r[:-1] + r[1:])
    dr = r[1:] - r[:-1]
    P_mid = np.maximum(P_sp(r_mid), P_surf)
    m_mid = m_sp(r_mid); nu_mid = nu_sp(r_mid); om_mid = 1.0 - w_sp(r_mid)
    rho_mid = np.exp(eos.logrho_of_logP(np.log(np.maximum(P_mid, eos.P_grid[0]))))
    e2l_mid = 1.0 / (1.0 - 2.0 * G_NEWTON * m_mid / (C_LIGHT**2 * r_mid))
    g_mid = G_NEWTON * (m_mid + 4.0 * np.pi * r_mid**3 * P_mid / C_LIGHT**2) / (
        C_LIGHT**2 * r_mid * (r_mid - 2.0 * G_NEWTON * m_mid / C_LIGHT**2))
    lp_mid = (4.0 * np.pi * G_NEWTON * r_mid**2 * rho_mid / C_LIGHT**2
              - G_NEWTON * m_mid / (C_LIGHT**2 * r_mid)) * e2l_mid / r_mid

    cs2_mid = np.zeros(N - 1); A_mid = np.zeros(N - 1)
    u_m = np.sqrt(np.maximum(0.0, (r_mu - r_mid[:n_in - 1]) / (r_mu - 1e3)))
    cs2_mid[:n_in - 1] = bg["cf_in_sp"](u_m)
    A_mid[:n_in - 1] = bg["A_in_sp"](u_m)
    cs2_mid[n_in - 1:nc - 1] = bg["cf_out_sp"](r_mid[n_in - 1:nc - 1])
    A_mid[n_in - 1:nc - 1] = bg["A_out_sp"](r_mid[n_in - 1:nc - 1])
    if include_crust:
        cs2_mid[nc - 1:] = bsk24_cs2_crust(rho_mid[nc - 1:])
        A_mid[nc - 1:] = 0.0

    F = 2.0 * r_mid * (lp_mid - g_mid / cs2_mid) + 5.0
    C1 = -2.0 * r_mid * k_plus / (m + 1)**2
    C2 = (k_plus / (m + 1)**2) * (2.0 * r_mid * g_mid * (m + 1) - F - 2 * m - 1)
    C3 = (r_mid**2 * np.exp(-2.0 * nu_mid) / (C_LIGHT**2 * m**2 * (m + 1)**2)) * (gam2 + 8.0 * m * gam1 / cs2_mid)
    G1 = A_mid + g_mid * (m - 1) - m / r_mid
    G2 = A_mid * C_LIGHT**2 * g_mid * (m + 1)**2 * np.exp(2.0 * nu_mid) / (4.0 * r_mid * m * k_minus)

    for i in range(N - 1):
        row1 = 2 * i + 1
        M_mat[row1, 2 * i]     = 0.5 * (Om**2 * C3[i] + 2.0 * om_mid[i] / (m + 1))
        M_mat[row1, 2 * i + 2] = 0.5 * (Om**2 * C3[i] + 2.0 * om_mid[i] / (m + 1))
        M_mat[row1, 2 * i + 1] = scale_xi * (-C1[i] / dr[i] + 0.5 * C2[i])
        M_mat[row1, 2 * i + 3] = scale_xi * (C1[i] / dr[i] + 0.5 * C2[i])
        N_mat[row1, 2 * i]     = -0.5
        N_mat[row1, 2 * i + 2] = -0.5

        row2 = 2 * i + 2
        M_mat[row2, 2 * i]     = -1.0 + 0.5 * dr[i] * G1[i]
        M_mat[row2, 2 * i + 2] = 1.0 + 0.5 * dr[i] * G1[i]
        M_mat[row2, 2 * i + 1] = 0.5 * dr[i] * (G2[i] / Om**2) * scale_xi
        M_mat[row2, 2 * i + 3] = 0.5 * dr[i] * (G2[i] / Om**2) * scale_xi

    row_s = dim - 1
    if include_crust:
        P_R = max(float(P_sp(R_surf)), P_surf); m_R = float(m_sp(R_surf)); nu_R = float(nu_sp(R_surf))
        rho_R = eos.rho_from_P(P_R); w0_R = rho_R * C_LIGHT**2 + P_R
        g_R = G_NEWTON * (m_R + 4.0 * np.pi * R_surf**3 * P_R / C_LIGHT**2) / (
            C_LIGHT**2 * R_surf * (R_surf - 2.0 * G_NEWTON * m_R / C_LIGHT**2))
        Pi_R = -4.0 * R_surf * m * np.exp(-2.0 * nu_R) * w0_R / (C_LIGHT**2 * (m + 1)**2 * (2 * m + 1))
        M_mat[row_s, dim - 2] = Om**2 * Pi_R / (w0_R * g_R * R)
        M_mat[row_s, dim - 1] = -scale_xi / R
    else:
        M_mat[row_s, dim - 1] = scale_xi / R

    M_csc = M_mat.tocsc()
    N_csc = N_mat.tocsc()
    sigma_use = sig_target + 0.003
    lu = splu((M_csc - sigma_use * N_csc).tocsc())
    OP = LinearOperator((dim, dim), matvec=lambda x: lu.solve(N_csc.dot(x)), dtype=float)
    v0 = np.linspace(1.0, 2.0, dim)
    mu_vals, vecs = eigs(OP, k=6, which="LM", v0=v0, tol=1e-11)
    vals = sigma_use + 1.0 / mu_vals

    best = None
    for k in range(len(vals)):
        if not np.isfinite(vals[k]) or abs(vals[k].imag) > 1e-6:
            continue
        ve = vecs[:, k].real
        Tm = ve[0::2]
        if abs(Tm[-1]) < 1e-20:
            continue
        Tm = Tm / Tm[-1]
        nodes = _count_physical_nodes(Tm[2:nc], rel_thresh=1e-4)
        cand = (nodes, abs(vals[k].real - sig_target), float(vals[k].real), Tm)
        if best is None or (cand[0], cand[1]) < (best[0], best[1]):
            best = cand
    nodes, _, sig1, Tm = best

    P_a = np.maximum(P_sp(r), P_surf)
    rho_a = np.exp(eos.logrho_of_logP(np.log(np.maximum(P_a, eos.P_grid[0]))))
    w0_a = rho_a * C_LIGHT**2 + P_a
    m_a = m_sp(r); nu_a = nu_sp(r)
    lam_a = -0.5 * np.log(1.0 - 2.0 * G_NEWTON * m_a / (C_LIGHT**2 * r))
    om_cc = 1.0 - float(w_sp(r_cc)); nu_cc = float(nu_sp(r_cc))
    E_gr = trapezoid((w0_a / C_LIGHT**2) * Tm**2 * r**2 * np.exp(lam_a - nu_a), r)
    Tm_nw = (r / r[-1])**m
    E_nw = trapezoid((w0_a / C_LIGHT**2) * Tm_nw**2 * r**2, r)
    F_ek = (np.sqrt(1.0 - om_cc) * np.exp(-1.5 * nu_cc) * Tm[nc - 1]**2 / E_gr) / (Tm_nw[nc - 1]**2 / E_nw)
    return sig1, float(F_ek), nodes


def compute_normal_timescales(st, mode, nu_hz, Tinf, m=2, gr=True, supercond_p=True):
    """
    Compute exact Kraav, Gusakov & Kantor (2024) Eqs. (626)-(638) timescales
    tau_GW, tau_eta, tau_D, tau_Ek (rigid & elastic), plus GR Ekman enhancement F_Ek^GR.
    """
    Om = 2.0 * np.pi * nu_hz
    r = mode["r"]
    N = len(r)
    nc = st["n_core"]
    Tm = mode["Tm"]
    w0 = st["w0"][:N]
    rho = st["rho"][:N]
    nb = st["nb"][:N]
    cs2 = st["cs2_froz"][:N]

    if gr:
        nu_m = st["nu"][:N]
        lam_m = st["lam"][:N]
        omega = st["omega"][:N]
    else:
        nu_m = np.zeros(N)
        lam_m = np.zeros(N)
        omega = np.zeros(N)

    Tloc = Tinf * np.exp(-st["nu"][:N])

    # 1. Mode energy E_tilde (Eq. 626)
    E_tilde = (Om**2 / (2.0 * C_LIGHT**2)) * trapezoid(w0 * Tm**2 * r**2 * np.exp(lam_m - nu_m), r)

    # 2. Gravitational radiation rate <Edot_GW> (Eq. 638)
    from math import factorial
    pref_gw = (
        32.0 * np.pi * G_NEWTON
        * (2**(2 * m) * (m - 1)**(2 * m) / (m + 1)**4)
        * (factorial(m + 2) / factorial(2 * m + 1))**2
        * ((m + 2) / (m + 1))**(2 * m)
        * (Om**2 / C_LIGHT) * (Om / C_LIGHT)**(2 * m + 2)
    )
    I_gw = (1.0 / C_LIGHT**2) * trapezoid(w0 * Tm * np.exp(2.0 * lam_m) * r**(m + 2), r)
    Edot_GW = pref_gw * I_gw**2
    tau_GW = 2.0 * E_tilde / Edot_GW

    # 3. Shear viscosity (Eq. 632)
    Tcp_c = st["Tcp_ccdk"]
    eta = np.zeros(N)
    if supercond_p:
        sc_mask = (Tloc[:nc] < Tcp_c) & (Tcp_c > 0.0)
        eta_c = np.where(
            sc_mask,
            6.0e18 * (rho[:nc] / 1e15)**2 * (Tloc[:nc] / 1e9)**(-2.0) * (np.maximum(Tcp_c, 1.0) / 2e9)**(1.0 / 3.0),
            3.0e18 * (rho[:nc] / 1e15)**2 * (Tloc[:nc] / 1e9)**(-5.0 / 3.0),
        )
        eta[:nc] = eta_c
    else:
        eta[:nc] = 3.0e18 * (rho[:nc] / 1e15)**2 * (Tloc[:nc] / 1e9)**(-5.0 / 3.0)
    eta[nc:] = 1.0e17 * (rho[nc:] / 1e14)**1.5 * (Tloc[nc:] / 1e9)**(-2.0)

    dTm_dr = np.gradient(Tm, r)
    Edot_eta = Om**2 * trapezoid(
        eta * ((Tm - r * dTm_dr)**2 + (m - 1) * (m + 2) * np.exp(2.0 * lam_m) * Tm**2) * np.exp(-lam_m), r
    )
    tau_eta = 2.0 * E_tilde / max(Edot_eta, 1e-99)

    # 4. Superconducting lepton diffusion (Eq. 635 of arXiv:2401.06200, vectorized core integral)
    h1_f = (r[:nc]**(-m)) * np.exp((m - 1) * nu_m[:nc]) * Tm[:nc]
    k_minus_d = 1.0 / (2 * m + 1)
    dh1_over_A = -(r[:nc]**(-m)) * np.exp((m - 1) * nu_m[:nc]) * (
        Tm[:nc]
        + (C_LIGHT**2 * st["g"][:nc] * (m + 1)**2 * np.exp(2.0 * nu_m[:nc])
           / (4.0 * r[:nc] * m * k_minus_d * Om**2)) * mode["xi"][:nc]
    )
    h2_f = r[:nc]**(m + 1) * w0[:nc] * np.exp(-(m + 1) * nu_m[:nc]) * dh1_over_A
    dh2_dr = np.gradient(h2_f, r[:nc])

    F_n_mag = 1.91
    Edot_D_integrand = np.zeros(nc)
    if supercond_p:
        sc_idx = np.where(Tloc[1:nc] < Tcp_c[1:nc])[0] + 1
        if len(sc_idx) > 0:
            n_p_cgs = (st["ne"][sc_idx] + st["nmu"][sc_idx]) / FM3_TO_CM3
            n_n_cgs = (nb[sc_idx] / FM3_TO_CM3) - n_p_cgs
            J_nl = (8.0 * np.pi * (1.0 / 137.036)**2 * F_n_mag**2 * n_p_cgs / (9.0 * HBAR * C_LIGHT**2)) * (KB * Tloc[sc_idx])**2
            dP_diff_erg = st["J01_core"][sc_idx] * MEV_TO_ERG
            Lam = np.exp(-st["nu"][sc_idx])
            mu_n_erg = st["mun"][sc_idx] * MEV_TO_ERG
            D_nc_abs = (n_n_cgs**2 * n_p_cgs**2 * Tloc[sc_idx] * mu_n_erg**2) / (J_nl * w0[sc_idx]**2 * C_LIGHT)
            delta_pi = dP_diff_erg / (Lam * w0[sc_idx] * cs2[sc_idx])
            D1_hat = D_nc_abs * delta_pi**2
            Edot_D_integrand[sc_idx] = (Lam**2 / Tloc[sc_idx]) * (
                r[sc_idx]**2 * dh2_dr[sc_idx]**2 + np.exp(2.0 * lam_m[sc_idx]) * (m + 1) * (m + 2) * h2_f[sc_idx]**2
            ) * D1_hat * np.exp(2.0 * nu_m[sc_idx] - lam_m[sc_idx])
    pref_D = 4.0 * m * Om**4 / (C_LIGHT**3 * (m + 1)**3 * (2 * m + 3))
    Edot_D = pref_D * trapezoid(Edot_D_integrand, r[:nc])
    tau_D = 2.0 * E_tilde / max(Edot_D, 1e-99)

    # 5. Ekman Boundary Layer Damping + GR Enhancement Factor F_Ek^GR
    I2_ek = 0.80411
    ic = nc - 1
    r_cc = r[ic]
    eta_cc = eta[ic]
    rho_cc = rho[ic]
    E_tot_int = trapezoid((w0 / C_LIGHT**2) * Tm**2 * r**2 * np.exp(lam_m - nu_m), r)
    inv_tau_Ek_rigid = (
        (I2_ek / (2.0**1.5))
        * (r_cc**2 * np.sqrt(eta_cc * rho_cc * Om * (1.0 - omega[ic])) * np.exp(-1.5 * nu_m[ic]) * Tm[ic]**2)
        / E_tot_int
    )
    tau_Ek_rigid = 1.0 / max(inv_tau_Ek_rigid, 1e-99)

    Tm_newt_prof = (r / r[-1])**m
    E_newt_int = trapezoid((w0 / C_LIGHT**2) * Tm_newt_prof**2 * r**2, r)
    inv_tau_Ek_newt = (I2_ek / (2.0**1.5)) * (r_cc**2 * np.sqrt(eta_cc * rho_cc * Om) * Tm_newt_prof[ic]**2) / E_newt_int
    F_Ek_GR = inv_tau_Ek_rigid / inv_tau_Ek_newt

    return {
        "E_tilde": E_tilde, "tau_GW": tau_GW, "tau_eta": tau_eta, "tau_D": tau_D,
        "tau_Ek_rigid": tau_Ek_rigid, "F_Ek_GR": F_Ek_GR, "ratio_eta_D": tau_eta / tau_D,
        "h1_ratio_center": float(h1_f[2] / h1_f[-1]),
    }


# ============================================================================
# PART B: UNIFIED 4x4 RELATIVISTIC TWO-FLUID SUPERFLUID npeu SOLVER
# ============================================================================

_ENTRAINMENT_CACHE = {}
_BETA_MF_CACHE = {}


def _get_entrainment_profile(st, Tinf, n_pair, p_pair, Tcn_scale):
    """Cache temperature-dependent entrainment arrays (independent of spin nu_hz)."""
    key = (id(st), round(float(Tinf), 2), n_pair, p_pair, round(float(Tcn_scale), 6))
    if key in _ENTRAINMENT_CACHE:
        return _ENTRAINMENT_CACHE[key]
    N = len(st["r"]); nc = st["n_core"]
    nb = st["nb"]; ye = st["ye"]; ymu = st["ymu"]; w0 = st["w0"]
    Tloc = Tinf * np.exp(-st["nu"])
    Tcn_c = Tcn_profile_K(st["kFn_core"], n_pair) * Tcn_scale
    Tcp_c = st["Tcp_ccdk"] if p_pair == "CCDK" else Tcp_profile_K(st["kFp_core"], p_pair)

    is_sf = np.zeros(N, dtype=bool)
    Ynn_a = np.zeros(N); Ypp_a = np.zeros(N); Ynp_a = np.zeros(N)
    h_a = np.full(N, np.inf); h1_a = np.full(N, np.inf)
    dh_a = np.zeros(N); fnsf_a = np.zeros(N); w0_over_h1 = np.zeros(N)
    mns_a = np.ones(N)
    for i in range(nc):
        Ynn, Ypp, Ynp, h_m, h1_m, dh, fnsf, mns_r, _ = entrainment_Yik(
            nb[i], ye[i] + ymu[i], st["mun"][i], st["mup"][i], Tloc[i], Tcn_c[i], Tcp_c[i]
        )
        Ynn_a[i], Ypp_a[i], Ynp_a[i] = Ynn, Ypp, Ynp
        h_a[i], h1_a[i], dh_a[i], fnsf_a[i] = h_m, h1_m, dh, fnsf
        mns_a[i] = mns_r
        if fnsf > 1e-4 and np.isfinite(h1_m):
            is_sf[i] = True
            w0_mev = w0[i] * FM3_TO_CM3 / MEV_TO_ERG
            w0_over_h1[i] = w0_mev / h1_m
    res = (is_sf, Ynn_a, Ypp_a, Ynp_a, h_a, h1_a, dh_a, fnsf_a, w0_over_h1, mns_a, Tcn_c, Tcp_c)
    _ENTRAINMENT_CACHE[key] = res
    return res


def solve_superfluid_rmodes(st, nu_hz, Tinf, n_pair="TTav", p_pair="CCDK", m=2, gr=True, n_modes=8, sig_shift=None, Tcn_scale=1.0):
    """
    Solve the unified 4th-order relativistic two-fluid superfluid npeu r-mode system
    in Hartle slow-rotation spacetime as M u = sigma1 * N u, with clean crust-side
    limits at r_cc^+ and thresholded physical node counting.
    """
    Om = 2.0 * np.pi * nu_hz
    Om0 = st["Omega_0"]
    scale_xi = Om / Om0
    R = st["R"]
    N = len(st["r"])
    nc = st["n_core"]
    r = st["r"]
    g = st["g"]
    w0 = st["w0"]
    nb = st["nb"]
    ye = st["ye"]
    ymu = st["ymu"]
    ne = st["ne"]
    nmu = st["nmu"]
    cs2 = st["cs2_froz"]
    A_sch = st["A"]

    if gr:
        nu_m = st["nu"]; lam_m = st["lam"]; lam_p = st["lam_p"]; omega = st["omega"]
        g_rel = g
        gam2_eff = m**3 * (9 - m * (3 * m + 2)) / ((m + 1) * (2 * m + 3))
    else:
        nu_m = np.zeros(N); lam_m = np.zeros(N); lam_p = np.zeros(N); omega = np.zeros(N)
        g_rel = np.zeros(N)
        gam2_eff = 0.0

    (is_sf, Ynn_a, Ypp_a, Ynp_a, h_a, h1_a, dh_a, fnsf_a,
     w0_over_h1, mns_a, Tcn_c, Tcp_c) = _get_entrainment_profile(st, Tinf, n_pair, p_pair, Tcn_scale)

    sf_idx = np.where(is_sf)[0]
    if len(sf_idx) < 4:
        nmodes = solve_normal_rmodes(st, nu_hz, m=m, gr=gr, include_crust=True, n_modes=n_modes)
        for md in nmodes:
            md["Tb"] = md["Tm"]
            md["Tz"] = np.zeros_like(md["Tm"])
            md["z"] = np.zeros_like(md["xi"])
            md["y"] = np.zeros_like(md["Tm"])
            md["is_sf"] = is_sf
            md["nodes_b"] = md["nodes"]
            md["nodes_z"] = 0
            md["sf_energy_frac"] = 0.0
            md["Ynn"] = Ynn_a; md["Ypp"] = Ypp_a; md["Ynp"] = Ynp_a
            md["Tcn"] = Tcn_c; md["Tcp"] = Tcp_c
            md["n_pair"] = n_pair; md["p_pair"] = p_pair; md["Tcn_scale"] = Tcn_scale
        return nmodes

    sf_map = {}
    cur = 2 * N
    for i in sf_idx:
        sf_map[int(i)] = (cur, cur + 1)
        cur += 2
    dim = cur

    M_mat = lil_matrix((dim, dim), dtype=float)
    N_mat = lil_matrix((dim, dim), dtype=float)

    k_plus = (2 * m + 1) / (2 * m + 3)
    k_minus = 1.0 / (2 * m + 1)
    gam1 = m**2 / ((m + 1)**2 * (2 * m + 3))
    K0 = C_LIGHT**2 * (m + 1)**2 * (2 * m + 1) * np.exp(2.0 * nu_m) / (4.0 * r * m)
    Pi_cgs = -4.0 * r * m * np.exp(-2.0 * nu_m) * w0 / (C_LIGHT**2 * (m + 1)**2 * (2 * m + 1))
    Pi_mev = Pi_cgs * (FM3_TO_CM3 / MEV_TO_ERG)
    C3_kin = (r**2 * np.exp(-2.0 * nu_m) / (C_LIGHT**2 * m**2 * (m + 1)**2)) * gam2_eff
    C3_full = (r**2 * np.exp(-2.0 * nu_m) / (C_LIGHT**2 * m**2 * (m + 1)**2)) * (gam2_eff + 8.0 * m * gam1 / cs2)
    coef_sig = (m + 1)**2 * (2 * m + 3) / (2.0 * (2 * m + 1) * r)

    np_arr = ne + nmu
    dnp_over_np = np.zeros(N)
    chi_xi = np.zeros(N); chi_Tb = np.zeros(N); chi_Ttz = np.zeros(N)
    C1_sf = np.zeros(N); A1_sf = np.zeros(N); B1_sf = np.zeros(N)
    C2_sf = np.zeros(N); A2_sf = np.zeros(N); B2_sf = np.zeros(N)
    dnb_Tb = np.zeros(N); dnb_Ttz = np.zeros(N); dnb_xi = np.zeros(N)
    dne_Tb = np.zeros(N); dne_Ttz = np.zeros(N); dne_xi = np.zeros(N)

    for i in range(nc):
        Jinv = st["Jinv"][i]
        n_b = nb[i]; n_e = ne[i]; n_mu = nmu[i]; n_p = np_arr[i]
        dnb_P, dnb_ee, dnb_em = Jinv[0, 0], Jinv[0, 1], Jinv[0, 2]
        dne_P, dne_ee, dne_em = Jinv[1, 0], Jinv[1, 1], Jinv[1, 2]
        dnmu_P, dnmu_ee, dnmu_em = Jinv[2, 0], Jinv[2, 1], Jinv[2, 2]
        w0_mev = w0[i] * FM3_TO_CM3 / MEV_TO_ERG

        dnp_over_np[i] = (n_e * st["dne_over_ne"][i] + n_mu * st["dnmu_over_nmu"][i]) / n_p
        if n_mu > 1e-10:
            D_chi = ((n_mu / n_p**2) * (n_mu * dne_ee - n_e * dne_em)
                     - (n_e / n_p**2) * (n_mu * dnmu_ee - n_e * dnmu_em))
            cP_chi = (n_mu / n_p) * dne_P - (n_e / n_p) * dnmu_P
            cS_chi = ((n_mu / n_p**2) * (dne_ee + dne_em) - (n_e / n_p**2) * (dnmu_ee + dnmu_em))
            strat_sym = (n_e * n_mu / n_p) * (st["dne_over_ne"][i] - st["dnmu_over_nmu"][i])
            chi_xi[i] = -strat_sym / D_chi
            chi_Tb[i] = -cP_chi * Pi_mev[i] / D_chi
            chi_Ttz[i] = -cS_chi * Pi_mev[i] / D_chi
        else:
            strat_sym = 0.0
            chi_xi[i] = 0.0; chi_Tb[i] = 0.0; chi_Ttz[i] = 0.0

        b_S = (dnb_ee + dnb_em) / n_p
        b_chi = (n_mu * dnb_ee - n_e * dnb_em) / n_p

        fac1 = K0[i] * g[i] * st["mun"][i] / w0_mev
        A1_sf[i] = m / r[i] - g_rel[i] * (m - 1) + fac1 * b_chi * chi_Tb[i]
        B1_sf[i] = fac1 * (b_S * Pi_mev[i] + b_chi * chi_Ttz[i])
        C1_sf[i] = fac1 * b_chi * chi_xi[i]

        w0p_over_w0 = -g_rel[i] - g[i] / st["cs2_eq"][i]
        fac2 = K0[i] * strat_sym / w0_mev
        A2_sf[i] = -fac2 * chi_Tb[i]
        B2_sf[i] = m / r[i] - g_rel[i] * (m - 1) - w0p_over_w0 + dnp_over_np[i] - fac2 * chi_Ttz[i]
        C2_sf[i] = -fac2 * chi_xi[i]

        dnb_Tb[i] = (dnb_P * Pi_mev[i] + b_chi * chi_Tb[i]) / n_b
        dnb_Ttz[i] = (b_S * Pi_mev[i] + b_chi * chi_Ttz[i]) / n_b
        dnb_xi[i] = (b_chi * chi_xi[i]) / n_b

        e_S = (dne_ee + dne_em) / n_p
        e_chi = (n_mu * dne_ee - n_e * dne_em) / n_p
        dne_Tb[i] = (dne_P * Pi_mev[i] + e_chi * chi_Tb[i]) / n_e
        dne_Ttz[i] = (e_S * Pi_mev[i] + e_chi * chi_Ttz[i]) / n_e
        dne_xi[i] = (e_chi * chi_xi[i]) / n_e

    row = 0
    c_cen = (m + 1)**2 / (2.0 * (2 * m + 1))
    M_mat[row, 0] = c_cen * (2.0 * omega[0] / (m + 1))
    M_mat[row, 1] = -scale_xi
    N_mat[row, 0] = -c_cen
    row += 1

    if is_sf[0]:
        it0, iz0 = sf_map[0]
        wh0 = w0_over_h1[0]
        M_mat[row, it0] = c_cen * wh0 * (2.0 * (omega[0] + dh_a[0]) / (m + 1))
        M_mat[row, iz0] = -scale_xi
        N_mat[row, it0] = -c_cen * wh0
        row += 1

    F_norm = 2.0 * r * (lam_p - g / cs2) + 5.0
    C1_n = -2.0 * r * k_plus / (m + 1)**2
    C2_n = (k_plus / (m + 1)**2) * (2.0 * r * g_rel * (m + 1) - F_norm - 2 * m - 1)
    G1_n = A_sch + g_rel * (m - 1) - m / r
    G2_n = A_sch * C_LIGHT**2 * g * (m + 1)**2 * np.exp(2.0 * nu_m) / (4.0 * r * m * k_minus)

    cs2_cr0 = st["cs2_cc_right"]
    F_cr0 = 2.0 * r[nc - 1] * (lam_p[nc - 1] - g[nc - 1] / cs2_cr0) + 5.0
    C2_cr0 = (k_plus / (m + 1)**2) * (2.0 * r[nc - 1] * g_rel[nc - 1] * (m + 1) - F_cr0 - 2 * m - 1)
    C3_cr0 = (r[nc - 1]**2 * np.exp(-2.0 * nu_m[nc - 1]) / (C_LIGHT**2 * m**2 * (m + 1)**2)) * (
        gam2_eff + 8.0 * m * gam1 / cs2_cr0)
    G1_cr0 = g_rel[nc - 1] * (m - 1) - m / r[nc - 1]
    G2_cr0 = 0.0

    for i in range(N - 1):
        dr = r[i + 1] - r[i]
        both_sf = is_sf[i] and is_sf[i + 1]

        if not both_sf:
            if i == nc - 1:
                c1_m = 0.5 * (C1_n[i] + C1_n[i + 1])
                c2_m = 0.5 * (C2_cr0 + C2_n[i + 1])
                c3_m = 0.5 * (C3_cr0 + C3_full[i + 1])
                om_m = 0.5 * (omega[i] + omega[i + 1])
                g1_m = 0.5 * (G1_cr0 + G1_n[i + 1])
                g2_m = 0.5 * (G2_cr0 + G2_n[i + 1])
            else:
                c1_m = 0.5 * (C1_n[i] + C1_n[i + 1])
                c2_m = 0.5 * (C2_n[i] + C2_n[i + 1])
                c3_m = 0.5 * (C3_full[i] + C3_full[i + 1])
                om_m = 0.5 * (omega[i] + omega[i + 1])
                g1_m = 0.5 * (G1_n[i] + G1_n[i + 1])
                g2_m = 0.5 * (G2_n[i] + G2_n[i + 1])

            M_mat[row, 2 * i]     = 0.5 * (Om**2 * c3_m + 2.0 * om_m / (m + 1))
            M_mat[row, 2 * i + 2] = 0.5 * (Om**2 * c3_m + 2.0 * om_m / (m + 1))
            M_mat[row, 2 * i + 1] = scale_xi * (-c1_m / dr + 0.5 * c2_m)
            M_mat[row, 2 * i + 3] = scale_xi * (c1_m / dr + 0.5 * c2_m)
            N_mat[row, 2 * i]     = -0.5
            N_mat[row, 2 * i + 2] = -0.5
            row += 1

            M_mat[row, 2 * i]     = -1.0 + 0.5 * dr * g1_m
            M_mat[row, 2 * i + 2] = 1.0 + 0.5 * dr * g1_m
            M_mat[row, 2 * i + 1] = 0.5 * dr * (g2_m / Om**2) * scale_xi
            M_mat[row, 2 * i + 3] = 0.5 * dr * (g2_m / Om**2) * scale_xi
            row += 1

            if is_sf[i] and not is_sf[i + 1]:
                _, iz_i = sf_map[i]
                M_mat[row, iz_i] = 1.0
                row += 1
            elif not is_sf[i] and is_sf[i + 1]:
                _, iz_ip = sf_map[i + 1]
                M_mat[row, iz_ip] = 1.0
                row += 1
        else:
            it0, iz0 = sf_map[i]
            it1, iz1 = sf_map[i + 1]

            def mid(arr):
                return 0.5 * (arr[i] + arr[i + 1])

            a1 = mid(A1_sf); b1 = mid(B1_sf); c1 = mid(C1_sf)
            a2 = mid(A2_sf); b2 = mid(B2_sf); c2 = mid(C2_sf)
            cs = mid(coef_sig); om_m = mid(omega); dh_m = mid(dh_a)
            c3k = mid(C3_kin); wh_m = mid(w0_over_h1)
            lp = mid(lam_p); gm = mid(g_rel); rm = mid(r)
            dnb_o = mid(st["dnb_over_nb"]); dne_o = mid(st["dne_over_ne"])
            nb_tb = mid(dnb_Tb); nb_tz = mid(dnb_Ttz); nb_x = mid(dnb_xi)
            ne_tb = mid(dne_Tb); ne_tz = mid(dne_Ttz); ne_x = mid(dne_xi)

            M_mat[row, 2 * i]     = -1.0 - 0.5 * dr * a1
            M_mat[row, 2 * i + 2] = 1.0 - 0.5 * dr * a1
            M_mat[row, it0]       = -0.5 * dr * b1
            M_mat[row, it1]       = -0.5 * dr * b1
            M_mat[row, 2 * i + 1] = -0.5 * dr * (c1 / Om**2) * scale_xi
            M_mat[row, 2 * i + 3] = -0.5 * dr * (c1 / Om**2) * scale_xi
            M_mat[row, iz0]       = +0.5 * dr * (c1 / Om**2) * scale_xi
            M_mat[row, iz1]       = +0.5 * dr * (c1 / Om**2) * scale_xi
            row += 1

            M_mat[row, it0]       = -1.0 - 0.5 * dr * b2
            M_mat[row, it1]       = 1.0 - 0.5 * dr * b2
            M_mat[row, 2 * i]     = -0.5 * dr * a2
            M_mat[row, 2 * i + 2] = -0.5 * dr * a2
            M_mat[row, 2 * i + 1] = -0.5 * dr * (c2 / Om**2) * scale_xi
            M_mat[row, 2 * i + 3] = -0.5 * dr * (c2 / Om**2) * scale_xi
            M_mat[row, iz0]       = +0.5 * dr * (c2 / Om**2) * scale_xi
            M_mat[row, iz1]       = +0.5 * dr * (c2 / Om**2) * scale_xi
            row += 1

            c_xib = lp + dnb_o + (m + 3) / rm - (m + 1) * gm + nb_x
            inv_cs = 1.0 / cs
            M_mat[row, 2 * i + 1] = scale_xi * inv_cs * (-1.0 / dr + 0.5 * c_xib)
            M_mat[row, 2 * i + 3] = scale_xi * inv_cs * (1.0 / dr + 0.5 * c_xib)
            M_mat[row, iz0]       = -0.5 * scale_xi * inv_cs * nb_x
            M_mat[row, iz1]       = -0.5 * scale_xi * inv_cs * nb_x
            tb_coef = inv_cs * Om**2 * nb_tb - (2.0 * om_m / (m + 1) + Om**2 * c3k)
            M_mat[row, 2 * i]     = 0.5 * tb_coef
            M_mat[row, 2 * i + 2] = 0.5 * tb_coef
            M_mat[row, it0]       = 0.5 * inv_cs * Om**2 * nb_tz
            M_mat[row, it1]       = 0.5 * inv_cs * Om**2 * nb_tz
            N_mat[row, 2 * i]     = 0.5
            N_mat[row, 2 * i + 2] = 0.5
            row += 1

            c_z = lp + dne_o + (m + 3) / rm - (m + 1) * gm - (nb_x - ne_x)
            c_xib4 = (dnb_o - dne_o) + (nb_x - ne_x)
            M_mat[row, iz0]       = scale_xi * inv_cs * (-1.0 / dr + 0.5 * c_z)
            M_mat[row, iz1]       = scale_xi * inv_cs * (1.0 / dr + 0.5 * c_z)
            M_mat[row, 2 * i + 1] = 0.5 * scale_xi * inv_cs * c_xib4
            M_mat[row, 2 * i + 3] = 0.5 * scale_xi * inv_cs * c_xib4
            M_mat[row, 2 * i]     = 0.5 * inv_cs * Om**2 * (nb_tb - ne_tb)
            M_mat[row, 2 * i + 2] = 0.5 * inv_cs * Om**2 * (nb_tb - ne_tb)
            tz_coef = inv_cs * Om**2 * (nb_tz - ne_tz) - wh_m * (2.0 * (om_m + dh_m) / (m + 1) + Om**2 * c3k)
            M_mat[row, it0]       = 0.5 * tz_coef
            M_mat[row, it1]       = 0.5 * tz_coef
            N_mat[row, it0]       = 0.5 * wh_m
            N_mat[row, it1]       = 0.5 * wh_m
            row += 1

    M_mat[row, 2 * (N - 1)]     = Om**2 * Pi_cgs[-1] / (w0[-1] * g[-1] * R)
    M_mat[row, 2 * (N - 1) + 1] = -scale_xi / R
    row += 1
    assert row == dim, f"Row count mismatch: {row} vs {dim}"

    # Exact sparse shift-invert via banded LU (machine-precision match to dense QZ, ~30-50x faster),
    # with automatic dense QZ fallback if needed.
    def _extract_sf_modes(vals_in, vecs_in):
        out_m = []
        for k in range(len(vals_in)):
            if not np.isfinite(vals_in[k]) or abs(vals_in[k].imag) > 1e-4 * max(1.0, abs(vals_in[k].real)):
                continue
            sig1 = float(vals_in[k].real)
            if abs(sig1) > 1.5:
                continue
            v = vecs_in[:, k].real
            Tb = v[0:2 * N:2]
            xib = v[1:2 * N:2] * scale_xi
            Ttz = np.zeros(N); Tz = np.zeros(N); z_arr = np.zeros(N)
            for i in sf_idx:
                it, iz = sf_map[int(i)]
                Ttz[i] = v[it]
                Tz[i] = v[it] * w0_over_h1[i]
                z_arr[i] = v[iz] * scale_xi
            E_b = trapezoid(w0 * Tb**2 * r**2 * np.exp(lam_m - nu_m), r)
            E_z = trapezoid(w0 * y_arr * Tz**2 * r**2 * np.exp(lam_m - nu_m), r)
            E_tot = E_b + E_z
            if E_tot <= 0:
                continue
            norm = np.sqrt(E_tot / (w0[0] * R**3))
            if Tb[-1] < 0:
                norm = -norm
            Tb /= norm; xib /= norm; Tz /= norm; Ttz /= norm; z_arr /= norm
            sf_frac = E_z / E_tot
            nodes_b = _count_physical_nodes(Tb[2:nc], rel_thresh=1e-4)
            nodes_z = _count_physical_nodes(Tz[sf_idx[1:-1]], rel_thresh=1e-4) if len(sf_idx) > 4 else 0
            out_m.append({
                "sigma1": sig1, "r": r, "Tm": Tb, "Tb": Tb, "Tz": Tz, "Ttz": Ttz,
                "xi": xib, "xib": xib, "z": z_arr, "is_sf": is_sf, "y": y_arr,
                "sf_energy_frac": float(sf_frac), "nodes_b": nodes_b, "nodes_z": nodes_z,
                "Ynn": Ynn_a, "Ypp": Ypp_a, "Ynp": Ynp_a, "dh": dh_a, "fnsf": fnsf_a,
                "mns": mns_a, "Tcn": Tcn_c, "Tcp": Tcp_c,
                "n_pair": n_pair, "p_pair": p_pair, "Tcn_scale": Tcn_scale,
            })
        return out_m

    y_arr = np.zeros(N)
    for i in sf_idx:
        w0_mev = w0[i] * FM3_TO_CM3 / MEV_TO_ERG
        y_arr[i] = h_a[i] / w0_mev

    modes = []
    try:
        M_csc = M_mat.tocsc()
        N_csc = N_mat.tocsc()
        sigma_use = (-(2.0 * omega[nc - 1] / (m + 1)) - 0.03) if gr else -0.005
        lu = splu((M_csc - sigma_use * N_csc).tocsc())
        OP = LinearOperator((dim, dim), matvec=lambda x: lu.solve(N_csc.dot(x)), dtype=float)
        v0 = np.linspace(1.0, 2.0, dim)
        k_req = min(20, dim - 2)
        mu_vals, vecs = eigs(OP, k=k_req, which="LM", v0=v0, tol=1e-11)
        modes = _extract_sf_modes(sigma_use + 1.0 / mu_vals, vecs)
    except Exception:
        modes = []

    if not any(md["nodes_b"] <= 1 and md["sf_energy_frac"] < 0.995 for md in modes):
        vals, vecs = eig(M_mat.toarray(), N_mat.toarray())
        modes = _extract_sf_modes(vals, vecs)

    modes.sort(key=lambda d: -d["sigma1"])
    return modes


def _get_beta_mf_profile(st, mode, Tinf):
    """Exact Alpar-Langer-Sauls mutual-friction coefficient profile beta_MF(r, T)
    (independent of spin frequency nu_hz and mode eigenfunction!)."""
    key = (id(st), round(float(Tinf), 2), mode.get("n_pair", "TTav"),
           mode.get("p_pair", "CCDK"), round(float(mode.get("Tcn_scale", 1.0)), 6))
    if key in _BETA_MF_CACHE:
        return _BETA_MF_CACHE[key]

    nc = st["n_core"]
    nb = st["nb"]; ye = st["ye"]; ymu = st["ymu"]
    is_sf = mode["is_sf"]
    Ynn = mode["Ynn"]; Ypp = mode["Ypp"]; Ynp = mode["Ynp"]
    Tcn = mode["Tcn"]
    Tloc = Tinf * np.exp(-st["nu"])
    beta_arr = np.zeros(nc)
    conv_Y = 1.0 / (FM3_TO_CM3 * MEV_TO_ERG)

    for i in range(1, nc):
        if not is_sf[i] or Ypp[i] <= 1e-18 or abs(Ynp[i]) <= 1e-18:
            continue
        Ynn_c = Ynn[i] * conv_Y
        Ypp_c = Ypp[i] * conv_Y
        Ynp_c = Ynp[i] * conv_Y
        mun_c = st["mun"][i] * MEV_TO_ERG
        mup_c = st["mup"][i] * MEV_TO_ERG
        mue_c = st["mue"][i] * MEV_TO_ERG
        ne_c = st["ne"][i] / FM3_TO_CM3
        nb_c = nb[i] / FM3_TO_CM3

        Lam_star = 1.0 / np.sqrt(4.0 * np.pi * E_CHARGE**2 * Ypp_c)
        nn_c = nb_c * (1.0 - ye[i] - ymu[i])
        kFn_cgs = (3.0 * np.pi**2 * nn_c)**(1.0 / 3.0)
        mns_r = mode["mns"][i] if "mns" in mode else 0.7
        vFn = HBAR * kFn_cgs / (mns_r * mun_c / C_LIGHT**2)
        tau_n = min(Tloc[i] / max(Tcn[i], 1.0), 0.999)
        Delta_n = KB * Tloc[i] * np.sqrt(1.0 - tau_n) * (0.7893 + 1.188 / max(tau_n, 1e-4))
        xi_coh = HBAR * vFn / (np.pi * max(Delta_n, 1e-30))

        ke_cgs = (3.0 * np.pi**2 * ne_c)**(1.0 / 3.0)
        alpha_v = 2.0 * ke_cgs * xi_coh
        beta_v = xi_coh / Lam_star

        x_q = np.concatenate([[0.0], np.geomspace(1e-4, max(alpha_v, 1e-3), 180)])
        j1_over_x = np.where(x_q < 1e-8, 0.5, j1(x_q) / np.maximum(x_q, 1e-30))
        I_bess = trapezoid(((x_q**2 + alpha_v**2) / (x_q**2 + beta_v**2)**2) * j1_over_x**2, x_q)

        Phi_star = (np.pi * HBAR * C_LIGHT / E_CHARGE) * (Ynp_c / Ypp_c)
        nv_over_2Om = mun_c / (np.pi * HBAR * C_LIGHT**2)
        Ntau_over_2Om = (2.0 * np.pi / HBAR) * nv_over_2Om * (E_CHARGE**2 / (4.0 * np.pi**2 * mue_c))
        tau0_inv_over_2Om = np.pi * Ntau_over_2Om * Phi_star**2

        denom_Y = mun_c * (mun_c * Ynn_c + mup_c * Ynp_c)
        beta_arr[i] = (3.0 * mue_c * ne_c * tau0_inv_over_2Om * (alpha_v**(-3.0)) * (beta_v**4) * I_bess * C_LIGHT**2) / (denom_Y**2)

    _BETA_MF_CACHE[key] = beta_arr
    return beta_arr


def compute_mutual_friction_tau(st, mode, nu_hz, Tinf, m=2, gr=True):
    """Exact finite-T relativistic mutual friction damping time tau_MF."""
    Om = 2.0 * np.pi * nu_hz
    nc = st["n_core"]
    r = st["r"]
    w0 = st["w0"]
    nu_m = st["nu"] if gr else np.zeros(len(r))
    lam_m = st["lam"] if gr else np.zeros(len(r))
    omega = st["omega"] if gr else np.zeros(len(r))

    if not np.any(mode.get("is_sf", False)):
        return np.inf
    Tb = mode.get("Tb", mode["Tm"])
    Tz = mode["Tz"]
    y_arr = mode["y"]

    beta_arr = _get_beta_mf_profile(st, mode, Tinf)
    num_int = trapezoid(w0 * (Tb**2 + y_arr * Tz**2) * r**2 * np.exp(lam_m - nu_m), r)
    mf_integrand = beta_arr * (1.0 - omega[:nc]) * w0[:nc]**2 * Tz[:nc]**2 * r[:nc]**2 * np.exp(lam_m[:nc] - nu_m[:nc])
    den_int = trapezoid(mf_integrand, r[:nc])
    if den_int <= 1e-99:
        return np.inf
    tau_MF = ((m + 1) / (2.0 * Om)) * C_LIGHT**2 * (num_int / den_int)
    return float(tau_MF)


# ============================================================================
# 4. COMPLETE OBSERVATIONAL CATALOG: 20 LMXBs (1305.3825 Table I) + 5 MSPs
# ============================================================================
LMXB_CATALOG = [
    ("4U 1608-522",        620.0, 0.93, 1.90, 2.47, False, 3.6e-10),
    ("SAX J1750.8-2900",   601.0, 1.18, 2.57, 3.11, False, 2.0e-10),
    ("IGR J00291+5934",    599.0, 0.21, 0.24, 0.52, False, 2.5e-12),
    ("MXB 1659-298",       567.0, 0.21, 0.24, 0.52, False, 1.7e-10),
    ("EXO 0748-676",       552.0, 0.68, 1.20, 1.79, False, None),
    ("Aql X-1",            550.0, 0.68, 1.20, 1.79, False, 4.0e-10),
    ("KS 1731-260",        524.0, 0.27, 0.32, 0.67, False, 1.5e-9),
    ("SWIFT J1749.4-2807", 518.0, 0.59, 0.96, 1.54, True,  None),
    ("SAX J1748.9-2021",   442.0, 0.49, 0.72, 1.27, False, 1.8e-10),
    ("XTE J1751-305",      435.0, 0.21, 0.24, 0.52, True,  6.0e-12),
    ("SAX J1808.4-3658",   401.0, 0.05, 0.05, 0.11, True,  9.0e-12),
    ("IGR J17498-2921",    401.0, 0.41, 0.55, 1.04, True,  None),
    ("HETE J1900.1-2455",  377.0, 0.22, 0.25, 0.55, True,  None),
    ("XTE J1814-338",      314.0, 0.20, 0.22, 0.49, True,  3.0e-12),
    ("IGR J17191-2821",    294.0, 0.36, 0.45, 0.90, True,  None),
    ("IGR J17511-3057",    245.0, 0.54, 0.84, 1.40, True,  None),
    ("NGC 6440 X-2",       205.0, 0.09, 0.09, 0.20, True,  1.3e-12),
    ("XTE J1807-294",      190.0, 0.12, 0.13, 0.28, True,  8.0e-12),
    ("XTE J0929-314",      185.0, 0.19, 0.20, 0.45, True,  2.0e-11),
    ("Swift J1756-2508",   182.0, 0.43, 0.59, 1.10, True,  None),
]

MSP_CATALOG = [
    ("PSR J1748-2446ad", 716.4, 0.02, 0.10, 0.30, True),
    ("PSR J0952-0607",   709.2, 0.02, 0.10, 0.30, True),
    ("PSR J0030+0451",   205.0, 0.70, 0.80, 0.92, True),
    ("PSR J2124-3358",   203.0, 0.17, 0.30, 0.46, True),
    ("PSR J0437-4715",   174.0, 0.018, 0.06, 0.12, False),
]


# ============================================================================
# 5. CALIBRATED HYPERONIC EOS MODELS (FSU2H & TM1C from Ofengeim+ 2019 Table I)
# ============================================================================

class CalibratedHyperonEOS:
    def __init__(self, model="FSU2H", bsk_ref=None):
        self.name = model
        self.bsk = bsk_ref if bsk_ref is not None else BSk24EOS()
        if model == "FSU2H":
            self.rho_Lambda = 5.82e14
            self.rho_Xi = 7.73e14
            self.zeta0_mult = 1.4
            self.nb_cc = 0.087
            self._gam1 = 3.070
            self._gam2 = 1.850
            self._p_scale = 1.733
        elif model == "TM1C":
            self.rho_Lambda = 6.28e14
            self.rho_Xi = 8.76e14
            self.zeta0_mult = 0.8
            self.nb_cc = 0.082
            self._gam1 = 2.740
            self._gam2 = 1.700
            self._p_scale = 2.690
        else:
            raise ValueError(f"Unknown hyperon EOS: {model}")

        self.rho_cc = bsk24_rho_from_nb(self.nb_cc)
        self.P_cc = bsk24_P_from_rho(self.rho_cc)
        self._build_tables()

    def _P_core_of_rho(self, rho):
        if rho <= self.rho_cc:
            return bsk24_P_from_rho(rho)
        x_L = self.rho_Lambda / self.rho_cc
        x = rho / self.rho_cc
        P_at_L = self.P_cc * self._p_scale * (x_L ** self._gam1)
        if rho <= self.rho_Lambda:
            w = 1.0 - np.exp(-((rho - self.rho_cc) / (0.4 * self.rho_cc))**2)
            sc = 1.0 + w * (self._p_scale - 1.0)
            return self.P_cc * sc * (x ** self._gam1)
        else:
            return P_at_L * ((rho / self.rho_Lambda) ** self._gam2)

    def _build_tables(self):
        rho_cr = np.geomspace(1e6, self.rho_cc * 0.999, 250)
        P_cr = np.array([bsk24_P_from_rho(r) for r in rho_cr])
        nb_cr = np.array([bsk24_nb_from_rho(r) for r in rho_cr])

        rho_co = np.geomspace(self.rho_cc, 2.5e15, 350)
        P_co = np.array([self._P_core_of_rho(r) for r in rho_co])
        eps_co = rho_co * C_LIGHT**2
        integrand = 1.0 / (eps_co + P_co)
        ln_nb = np.zeros_like(rho_co)
        ln_nb[0] = np.log(self.nb_cc)
        for i in range(1, len(rho_co)):
            ln_nb[i] = ln_nb[i - 1] + 0.5 * (integrand[i] + integrand[i - 1]) * (eps_co[i] - eps_co[i - 1])
        nb_co = np.exp(ln_nb)

        self.P_grid = np.concatenate([P_cr, P_co])
        self.rho_grid = np.concatenate([rho_cr, rho_co])
        self.nb_grid = np.concatenate([nb_cr, nb_co])
        self.logrho_of_logP = CubicSpline(np.log(self.P_grid), np.log(self.rho_grid))
        self.lognb_of_logP = CubicSpline(np.log(self.P_grid), np.log(self.nb_grid))

    def rho_from_P(self, P):
        return float(np.exp(self.logrho_of_logP(np.log(max(P, self.P_grid[0])))))

    def nb_from_P(self, P):
        return float(np.exp(self.lognb_of_logP(np.log(max(P, self.P_grid[0])))))

    def core_thermo(self, nb):
        _, _, _, _, mue, ye, ymu, _, Mbp, Mpp = self.bsk.core_thermo(min(nb, 1.45))
        idx = np.searchsorted(self.nb_grid, nb)
        idx = np.clip(idx, 1, len(self.nb_grid) - 1)
        t = (nb - self.nb_grid[idx - 1]) / (self.nb_grid[idx] - self.nb_grid[idx - 1])
        rho_cgs = self.rho_grid[idx - 1] + t * (self.rho_grid[idx] - self.rho_grid[idx - 1])
        P_cgs = self.P_grid[idx - 1] + t * (self.P_grid[idx] - self.P_grid[idx - 1])
        dP_drho = (self.P_grid[idx] - self.P_grid[idx - 1]) / (self.rho_grid[idx] - self.rho_grid[idx - 1])
        cs2_eq = np.clip(dP_drho / C_LIGHT**2, 0.01, 0.95)
        w0_mev = (rho_cgs * C_LIGHT**2 + P_cgs) * FM3_TO_CM3 / MEV_TO_ERG
        dP_dnb_target = cs2_eq * w0_mev / nb
        Mbb_eff = max(dP_dnb_target / nb, 10.0)
        mun_exact = w0_mev / nb
        return rho_cgs, P_cgs, mun_exact, mun_exact - mue, mue, ye, ymu, Mbb_eff, Mbp, Mpp


# ============================================================================
# 6. HYPERON + mURCA BULK VISCOSITY WITH EXACT SUPERFLUID REDUCTION R^[1], R^[3]
# ============================================================================

def R1_superfluid(y):
    if y <= 1e-6:
        return 1.0
    if y > 200.0:
        return 0.0
    a1 = 1.0 + 0.3118 * y**2
    b1 = 1.0 + 2.556 * y**2
    return float(0.5 * (a1**1.25 + b1**0.5) * np.exp(0.5068 - np.sqrt(y**2 + 0.5068**2)))


def R3_superfluid(y):
    if y <= 1e-6:
        return 1.0
    if y > 100.0:
        return 0.0
    a3 = 3.0 * y**2 + 2.0 * y + 15.68
    b3 = 2.791 * y**3 + 7.732 * y**2 + 14.06 * y + 14.47
    val = (3.0 * np.sqrt(3.0) / (2.0 * np.pi)) * np.exp(-2.0 * y) * (a3 - b3 * np.exp(-y))
    return float(np.clip(val, 0.0, 1.0))


def compute_bulk_viscosity_tau(
    st, mode, nu_hz, Tinf, eos_hyp=None, n_pair="TTav", p_pair="CCDK",
    m=2, gr=True, include_hyperons=True, superfluid_n=True, supercond_p=True,
    lambda_sf_Tc=0.0, Tcn_scale=1.0
):
    Om = 2.0 * np.pi * nu_hz
    nc = st["n_core"]
    r = mode["r"]
    N = len(r)
    Tm = mode["Tm"]
    w0 = st["w0"]
    rho = st["rho"]
    cs2 = st["cs2_froz"]
    nu_m = st["nu"] if gr else np.zeros(N)
    lam_m = st["lam"] if gr else np.zeros(N)

    Tloc = Tinf * np.exp(-st["nu"])
    Tcn_c = (Tcn_profile_K(st["kFn_core"], n_pair) * Tcn_scale) if superfluid_n else np.zeros(nc)
    Tcp_c = (st["Tcp_ccdk"] if p_pair == "CCDK" else Tcp_profile_K(st["kFp_core"], p_pair)) if supercond_p else np.zeros(nc)

    sig_r = Om * (2.0 / (m + 1) + mode["sigma1"])
    rho0 = 2.8e14

    zeta = np.zeros(nc)
    for i in range(nc):
        om_loc = abs(sig_r) * np.exp(-st["nu"][i])
        om4 = om_loc / 1e4
        T8 = Tloc[i] / 1e8

        if superfluid_n and Tcn_c[i] > 0 and Tloc[i] < Tcn_c[i]:
            tau_n = max(Tloc[i] / Tcn_c[i], 1e-4)
            yn = np.sqrt(1.0 - tau_n) * (0.7893 + 1.188 / tau_n)
            R1 = R1_superfluid(yn)
            R3 = R3_superfluid(yn)
        else:
            R1 = 1.0
            R3 = 1.0

        p_sc = supercond_p and (Tcp_c[i] > 0) and (Tloc[i] < Tcp_c[i])

        R_murca = 0.0 if p_sc else (R3 if superfluid_n else 1.0)
        zeta_murca = 6.0e-59 * (rho[i]**2) * (Tloc[i]**6) / (om_loc**2) * R_murca

        zeta_hyp = 0.0
        if include_hyperons and eos_hyp is not None and rho[i] > eos_hyp.rho_Lambda:
            x_L = (rho[i] - eos_hyp.rho_Lambda) / rho0
            zmax = (6.5e30 * eos_hyp.zeta0_mult / om4) * (x_L / (1.0 + 1.0 * x_L))**0.34
            lmax = (8.0e45 * om4) * (x_L / (1.0 + 1.5 * x_L))**0.34

            lam_npLp = 0.0 if p_sc else 1.7 * ((x_L / (1.0 + 0.06 * x_L))**0.36) * (T8**2) * 1.1 * R1
            lam_nnLn = 2.9 * ((x_L / (1.0 + 0.30 * x_L))**0.40) * (T8**2) * 0.48 * R3
            x_nLLL = max((rho[i] - (eos_hyp.rho_Lambda + 0.12 * rho0)) / rho0, 0.0)
            if x_nLLL > 0:
                W_nLLL = 0.38 * ((x_nLLL + 0.37) / (x_nLLL + 0.87))**2
                lam_nLLL = 3.5 * ((x_nLLL / (1.0 + 0.80 * x_nLLL))**1.0) * (T8**2) * W_nLLL * R1
            else:
                lam_nLLL = 0.0
            lam_nXLX = 0.0
            lam_LnXp = 0.0
            if rho[i] > eos_hyp.rho_Xi:
                x_Xi = (rho[i] - eos_hyp.rho_Xi) / rho0
                lam_nXLX = 1.6 * ((x_Xi / (1.0 + 0.50 * x_Xi))**1.0) * (T8**2) * 0.068 * R1
                if not p_sc:
                    lam_LnXp = 1.5 * ((x_Xi / (1.0 + 0.0 * x_Xi))**0.36) * (T8**2) * 0.9 * R1

            lam_tot = (lam_npLp + lam_nnLn + lam_nLLL + lam_nXLX + lam_LnXp) * 1e45
            if lambda_sf_Tc > 0.0 and Tloc[i] < lambda_sf_Tc:
                tau_L = max(Tloc[i] / lambda_sf_Tc, 1e-4)
                yL = np.sqrt(1.0 - tau_L) * (1.456 - 0.157 / np.sqrt(tau_L) + 1.764 / tau_L)
                lam_tot *= R1_superfluid(yL)

            if lam_tot > 0.0:
                rat = lam_tot / lmax
                zeta_hyp = zmax * (2.0 * rat) / (1.0 + rat**2)

        zeta[i] = zeta_murca + zeta_hyp

    k_minus_b = 1.0 / (2 * m + 1)
    dh1_over_A = -(r[:nc]**(-m)) * np.exp((m - 1) * nu_m[:nc]) * (
        Tm[:nc]
        + (C_LIGHT**2 * st["g"][:nc] * (m + 1)**2 * np.exp(2.0 * nu_m[:nc])
           / (4.0 * r[:nc] * m * k_minus_b * Om**2)) * mode["xi"][:nc]
    )
    integrand = (zeta * np.exp(lam_m[:nc] - (2 * m + 2) * nu_m[:nc])) * (1.0 / cs2[:nc]**2) * (dh1_over_A**2) * (r[:nc]**(2 * m + 4))
    pref_z = 16.0 * m * Om**6 / (C_LIGHT**4 * (m + 1)**5 * (2 * m + 3))
    Edot_z = pref_z * trapezoid(integrand, r[:nc])

    E_tilde = (Om**2 / (2.0 * C_LIGHT**2)) * trapezoid(w0 * Tm**2 * r**2 * np.exp(lam_m - nu_m), r)
    if Edot_z <= 1e-99:
        return np.inf
    return float(2.0 * E_tilde / Edot_z)


# ============================================================================
# 7. ELASTIC CRUST SLIPPAGE & GR-SHIFTED TORSIONAL MODE RESONANCES (0411750)
# ============================================================================

def elastic_crust_slippage(st, nu_hz, v_shear=1.0e8, m=2, gr=True, damp_width=0.03):
    nc = st["n_core"]
    r = st["r"]; R = st["R"]; r_cc = st["r_cc"]
    Delta_coord = R - r_cc
    nu_cc = st["nu"][nc - 1]; om_cc = st["omega"][nc - 1]

    Q_mp1_sq = ((m + 1)**2 - m**2) / ((2 * m + 1) * (2 * m + 3))  # 1/(2m+3) = 1/7 for m=2
    alpha_ga = 1.0 + m * (m + 2)**3 * Q_mp1_sq  # 135/7 for m=2

    Delta_eff = trapezoid(np.exp(st["lam"][nc - 1:]), r[nc - 1:]) if gr else Delta_coord
    gr_res_factor = (Delta_coord / Delta_eff) * np.exp(nu_cc) / (1.0 - om_cc) if gr else 1.0

    Om_1_newt = v_shear * (np.pi / (2.0 * Delta_coord)) * (m + 1) * np.sqrt((m + 2) / (np.sqrt(alpha_ga) + 1.0))
    nu_1 = (Om_1_newt * gr_res_factor) / (2.0 * np.pi)

    phase = np.pi * (nu_hz / nu_1)
    S_base = 0.055
    denom = np.sqrt(np.sin(phase)**2 + damp_width**2)
    S_c = min(1.0, S_base * (1.0 / denom) * 0.85)
    res_freqs = [n * nu_1 for n in range(1, 6)]
    return float(S_c), res_freqs, float(gr_res_factor)


def ga06_exact_slippage(st, nu_hz, v_shear=1.0e8, m=2, gr=True, damp_width=0.03):
    """Full analytical Glampedakis & Andersson (2006) Eqs. (1116)-(1118) with GR shift."""
    nc = st["n_core"]; r = st["r"]; R = st["R"]; r_cc = st["r_cc"]
    Delta_coord = R - r_cc
    nu_cc = st["nu"][nc - 1]; om_cc = st["omega"][nc - 1]
    Delta_eff = trapezoid(np.exp(st["lam"][nc - 1:]), r[nc - 1:]) if gr else Delta_coord
    Om = 2.0 * np.pi * nu_hz
    Om_eff = Om * (1.0 - om_cc) * np.exp(-nu_cc) if gr else Om
    gr_res_factor = (Delta_coord / Delta_eff) * np.exp(nu_cc) / (1.0 - om_cc) if gr else 1.0

    Q_mp1_sq = ((m + 1)**2 - m**2) / ((2 * m + 1) * (2 * m + 3))
    Q_mp1 = np.sqrt(Q_mp1_sq)
    alpha_ga = 1.0 + m * (m + 2)**3 * Q_mp1_sq
    lam1 = (2.0 * Om_eff / v_shear) * np.sqrt((np.sqrt(alpha_ga) - 1.0) / ((m + 2) * (m + 1)**2))
    lam3 = (2.0 * Om_eff / v_shear) * np.sqrt((np.sqrt(alpha_ga) + 1.0) / ((m + 2) * (m + 1)**2))
    Om_1_eff = v_shear * (np.pi / (2.0 * Delta_eff)) * (m + 1) * np.sqrt((m + 2) / (np.sqrt(alpha_ga) + 1.0))
    nu_1 = (Om_1_eff / ((1.0 - om_cc) * np.exp(-nu_cc)) if gr else Om_1_eff) / (2.0 * np.pi)

    x1 = lam1 * Delta_eff; x3 = lam3 * Delta_eff
    s3 = np.sin(x3)
    s3_reg = (1.0 if s3 >= 0 else -1.0) * np.sqrt(s3**2 + damp_width**2)
    coth_x1 = 1.0 / np.tanh(x1) if x1 < 20.0 else 1.0
    csch_x1 = 1.0 / np.sinh(x1) if x1 < 50.0 else 0.0
    fac_u1 = -(m - 1) * (lam3**2) / (lam1 * (lam1**2 + lam3**2))
    mut12_AuBu = fac_u1 * (R**m * csch_x1 - r_cc**m * coth_x1)
    mut12_Cu = (m - 1) * (lam1**2) / (lam3 * (lam1**2 + lam3**2)) * (R**m - r_cc**m * np.cos(x3)) / s3_reg
    ratio_v1 = (v_shear**2 * lam1**2 * (m + 1)**2) / (4.0 * Om_eff**2 * (m + 2) * Q_mp1)
    ratio_v3 = -(v_shear**2 * lam3**2 * (m + 1)**2) / (4.0 * Om_eff**2 * (m + 2) * Q_mp1)
    dU = mut12_AuBu + mut12_Cu
    dV = ratio_v1 * mut12_AuBu + ratio_v3 * mut12_Cu
    S_c = min(1.0, float(np.sqrt(dU**2 + dV**2) / (r_cc**(m + 1))))
    return S_c, [n * nu_1 for n in range(1, 6)], float(gr_res_factor)


# ============================================================================
# 8. DYNAMICAL THERMAL-SPIN EVOLUTION (GCK14 Eqs. 3089-3096 + MSP COOLING)
# ============================================================================

def L_cool_gck14(Tinf):
    T8 = Tinf / 1e8
    return float(7.0e30 * (T8**8) * (
        np.sqrt(1.25 * T8)
        + 140.0 * np.exp(-30.0 / max(T8, 1e-3))
        + 3.0e4 * np.exp(-((np.log10(max(T8, 1e-4)) + 0.5) / 0.3)**2)
    ))


def C_tot_gck14(Tinf):
    T8 = Tinf / 1e8
    return float(2.1e37 * T8 * (1.0 + 6.0 / ((0.18 / max(T8, 1e-4))**3.6 + 1.0)))


def simulate_post_accretion_msp_cooling(nu_init, T_init, tau_gw_fn, tau_diss_fn, I_mom, alpha_sat=1e-4, t_max_yr=1e8):
    sec_yr = 3.15576e7
    J_tilde = 0.01635
    M_ref = 1.6 * MSUN
    R_ref = 1.3e6
    Q_rm = 3.0 * J_tilde * M_ref * R_ref**2 / (2.0 * I_mom)

    def rhs(t, y):
        nu = max(y[0], 50.0)
        T = max(y[1], 5.0e6)
        Om = 2.0 * np.pi * nu
        tgw = tau_gw_fn(nu)
        tdiss = tau_diss_fn(nu, T)
        delta = 1.0 - tgw / tdiss
        act = 0.5 * (1.0 + np.tanh(delta / 0.01))
        a2 = (alpha_sat**2) * act
        E_unit = 0.5 * J_tilde * M_ref * R_ref**2 * Om**2
        W_heat = 2.0 * E_unit * a2 / tgw
        L_c = L_cool_gck14(T)
        C_t = C_tot_gck14(T)
        dnu_dt = -2.0 * Q_rm * nu * a2 / tgw if y[0] > 60.0 else 0.0
        dT_dt = (W_heat - L_c) / C_t
        return [dnu_dt, dT_dt]

    def ev_cold(t, y):
        return y[1] - 6.0e6
    ev_cold.terminal = True
    ev_cold.direction = -1

    sol = solve_ivp(
        rhs, (0.0, t_max_yr * sec_yr), [float(nu_init), float(T_init)],
        method="BDF", events=ev_cold, rtol=1e-6, atol=[1e-3, 1e3], max_step=5e5 * sec_yr
    )
    nu_f = float(sol.y[0, -1])
    T_f = float(sol.y[1, -1])
    deltas = [1.0 - tau_gw_fn(sol.y[0, k]) / tau_diss_fn(sol.y[0, k], sol.y[1, k]) for k in range(len(sol.t))]
    peak_act = max(0.5 * (1.0 + np.tanh(d / 0.01)) for d in deltas)
    return {
        "nu_init": nu_init, "nu_final": nu_f, "delta_nu": nu_init - nu_f,
        "T_final": T_f, "peak_alpha": alpha_sat * np.sqrt(peak_act), "t_yr": float(sol.t[-1] / sec_yr),
    }


# ============================================================================
# 9. UNIFIED STABILITY EVALUATOR & 6-SUITE VERIFICATION DRIVER
# ============================================================================

_SF_MODE_CACHE = {}
_NORM_MODE_CACHE = {}
_POINT_RATES_CACHE = {}


def _get_sf_modes_cached(st, nu_hz, Tinf, n_pair, p_pair, gr, Tcn_scale):
    key = (id(st), round(float(nu_hz), 4), round(float(Tinf), 2), n_pair, p_pair, bool(gr), round(float(Tcn_scale), 6))
    if key not in _SF_MODE_CACHE:
        _SF_MODE_CACHE[key] = solve_superfluid_rmodes(
            st, nu_hz, Tinf, n_pair=n_pair, p_pair=p_pair, gr=gr, Tcn_scale=Tcn_scale
        )
    return _SF_MODE_CACHE[key]


def _get_norm_modes_cached(st, nu_hz, gr):
    key = (id(st), round(float(nu_hz), 4), bool(gr))
    if key not in _NORM_MODE_CACHE:
        mds = solve_normal_rmodes(st, nu_hz, gr=gr, include_crust=True, n_modes=2)
        for md in mds:
            md["sf_energy_frac"] = 0.0
            md["nodes_b"] = md["nodes"]
            md["Tz"] = np.zeros_like(md["Tm"])
        _NORM_MODE_CACHE[key] = mds
    return _NORM_MODE_CACHE[key]


def _slippage_for_mode(st, nu_hz, ekman_mode, gr=True):
    if ekman_mode == "rigid":
        return 1.0
    elif ekman_mode == "elastic_offres":
        return 0.055
    elif ekman_mode == "ga06_exact":
        return ga06_exact_slippage(st, nu_hz, v_shear=1.0e8, gr=gr)[0]
    else:
        return elastic_crust_slippage(st, nu_hz, v_shear=1.0e8, gr=gr)[0]


def _get_mode_base_rates(
    st, nu_hz, Tinf, gr, use_sf_modes, n_pair, p_pair, Tcn_scale,
    use_diffusion, use_mf, use_bv, eos_hyp, superfluid_n_bv, supercond_p, lambda_sf_Tc
):
    """Exact cached per-mode base rates (independent of Ekman slippage S_c and mf_B_override)."""
    key = (
        id(st), round(float(nu_hz), 4), round(float(Tinf), 2), bool(gr), bool(use_sf_modes),
        n_pair, p_pair, round(float(Tcn_scale), 6), bool(use_diffusion), bool(use_mf),
        bool(use_bv), id(eos_hyp) if eos_hyp is not None else 0, bool(superfluid_n_bv),
        bool(supercond_p), round(float(lambda_sf_Tc), 2),
    )
    if key in _POINT_RATES_CACHE:
        return _POINT_RATES_CACHE[key]

    mds = (_get_sf_modes_cached(st, nu_hz, Tinf, n_pair, p_pair, gr, Tcn_scale)
           if use_sf_modes else _get_norm_modes_cached(st, nu_hz, gr))

    nc = st["n_core"]
    Tcn_c = Tcn_profile_K(st["kFn_core"], n_pair) * Tcn_scale
    Tloc_c = Tinf * np.exp(-st["nu"][:nc])
    phi_n_avg = float(np.mean([phi_superfluid(Tloc_c[i], Tcn_c[i], triplet=True) for i in range(nc // 2, nc)]))

    out = []
    for md in mds:
        if md.get("nodes_b", 0) > 1:
            continue
        sf_f = md.get("sf_energy_frac", 0.0)
        if sf_f > 0.995:
            continue
        ts = compute_normal_timescales(st, md, nu_hz, Tinf, gr=gr, supercond_p=supercond_p)
        inv_gw = (1.0 - sf_f) / ts["tau_GW"]
        inv_eta = (1.0 - sf_f) / ts["tau_eta"]
        if use_diffusion and supercond_p:
            diff_weight = phi_n_avg if (use_sf_modes or superfluid_n_bv) else 1.0
            inv_D = diff_weight * (1.0 - sf_f) / ts["tau_D"]
        else:
            inv_D = 0.0
        inv_ek_rigid = (1.0 - sf_f) / ts["tau_Ek_rigid"]
        if use_mf and use_sf_modes:
            t_mf = compute_mutual_friction_tau(st, md, nu_hz, Tinf, gr=gr)
            inv_mf_als = 1.0 / t_mf if np.isfinite(t_mf) else 0.0
        else:
            inv_mf_als = 0.0
        if use_bv:
            t_bv = compute_bulk_viscosity_tau(
                st, md, nu_hz, Tinf, eos_hyp=eos_hyp, n_pair=n_pair, p_pair=p_pair,
                gr=gr, include_hyperons=(eos_hyp is not None),
                superfluid_n=superfluid_n_bv, supercond_p=supercond_p,
                lambda_sf_Tc=lambda_sf_Tc, Tcn_scale=Tcn_scale
            )
            inv_bv = (1.0 - sf_f) / t_bv if np.isfinite(t_bv) else 0.0
        else:
            inv_bv = 0.0
        out.append((md["sigma1"], sf_f, inv_gw, inv_eta, inv_D, inv_ek_rigid, inv_mf_als, inv_bv, ts["F_Ek_GR"]))

    _POINT_RATES_CACHE[key] = out
    return out


def eval_point_stability(
    st, nu_hz, Tinf, gr=True, use_sf_modes=True, n_pair="TTav", p_pair="CCDK",
    Tcn_scale=1.0, use_mf=True, mf_B_override=None, use_diffusion=True,
    use_ekman=False, ekman_mode="elastic", use_bv=True, eos_hyp=None,
    superfluid_n_bv=True, supercond_p=True, lambda_sf_Tc=0.0
):
    """Evaluate net r-mode growth rate (1/tau_GW - 1/tau_diss) at (nu_hz, Tinf)."""
    base_list = _get_mode_base_rates(
        st, nu_hz, Tinf, gr, use_sf_modes, n_pair, p_pair, Tcn_scale,
        use_diffusion, use_mf, use_bv, eos_hyp, superfluid_n_bv, supercond_p, lambda_sf_Tc
    )
    S_c = _slippage_for_mode(st, nu_hz, ekman_mode, gr=gr) if use_ekman else 0.0
    mf_scale = (mf_B_override / 2.0e-5) if (mf_B_override is not None) else 1.0

    best = None
    for sigma1, sf_f, inv_gw, inv_eta, inv_D, inv_ek_rigid, inv_mf_als, inv_bv, F_Ek_GR in base_list:
        inv_ek = (S_c**2) * inv_ek_rigid if use_ekman else 0.0
        inv_mf = inv_mf_als * mf_scale
        inv_diss = inv_mf + inv_eta + inv_D + inv_ek + inv_bv
        net = inv_gw - inv_diss
        if best is None or net > best["net"]:
            best = {
                "net": net, "stable": (net <= 0.0), "sigma1": sigma1, "sf_frac": sf_f,
                "inv_gw": inv_gw, "inv_mf": inv_mf, "inv_eta": inv_eta, "inv_D": inv_D,
                "inv_ek": inv_ek, "inv_ek_rigid": inv_ek_rigid, "S_c": S_c,
                "inv_bv": inv_bv, "inv_diss": inv_diss, "F_Ek_GR": F_Ek_GR,
            }
    return best


def find_critical_nu(st, Tinf, **kwargs):
    """Lowest unstable spin frequency nu_crit(Tinf) in [120, 760] Hz."""
    nu_scan = np.array([120, 200, 280, 360, 440, 520, 600, 680, 760], dtype=float)
    for k, nu in enumerate(nu_scan):
        r = eval_point_stability(st, nu, Tinf, **kwargs)
        if r["net"] > 0.0:
            if k == 0:
                return float(nu)
            lo, hi = nu_scan[k - 1], nu
            for _ in range(4):
                mid = 0.5 * (lo + hi)
                if eval_point_stability(st, mid, Tinf, **kwargs)["net"] > 0.0:
                    hi = mid
                else:
                    lo = mid
            return float(0.5 * (lo + hi))
    return 760.0


def evaluate_catalog(st, label, verbose=True, **kwargs):
    """Test all 20 LMXBs (fiducial + [T_acc, T_Fe] envelope) and 5 MSPs."""
    lmxb_fid_ok = 0
    lmxb_env_ok = 0
    unstable_fid = []
    unstable_env = []
    for name, nu, t_acc, t_fid, t_fe, is_ul, _ in LMXB_CATALOG:
        r_fid = eval_point_stability(st, nu, t_fid * 1e8, **kwargs)
        if r_fid["stable"]:
            lmxb_fid_ok += 1
            lmxb_env_ok += 1
        else:
            unstable_fid.append(f"{name}({int(nu)}Hz)")
            T_pts = ([0.05e8, t_acc * 1e8, t_fe * 1e8] if is_ul
                     else [t_acc * 1e8, 0.5 * (t_acc + t_fe) * 1e8, t_fe * 1e8])
            if any(eval_point_stability(st, nu, Tt, **kwargs)["stable"] for Tt in T_pts):
                lmxb_env_ok += 1
            else:
                unstable_env.append(f"{name}({int(nu)}Hz)")

    msp_ok = 0
    msp_unstab = []
    for name, nu, t_min, t_fid, t_max, is_ul in MSP_CATALOG:
        T_pts = [0.05e8, t_min * 1e8, t_fid * 1e8] if is_ul else [t_min * 1e8, t_fid * 1e8, t_max * 1e8]
        if any(eval_point_stability(st, nu, Tt, **kwargs)["stable"] for Tt in T_pts):
            msp_ok += 1
        else:
            msp_unstab.append(f"{name}({int(nu)}Hz)")

    if verbose:
        print(f"  {label:46s} | LMXB fid: {lmxb_fid_ok:2d}/20 | env: {lmxb_env_ok:2d}/20 | "
              f"MSP: {msp_ok}/5 | Unstab(env): {unstable_env[:4]}", flush=True)
    return {
        "lmxb_fid": lmxb_fid_ok, "lmxb_env": lmxb_env_ok, "msp_ok": msp_ok,
        "unstable_fid": unstable_fid, "unstable_env": unstable_env, "msp_unstab": msp_unstab,
    }


def build_rate_interpolators(st, nu_grid, logT_grid, **kwargs):
    """
    Build smooth 2D interpolators for log10(1/tau_GW), log10(1/tau_non_ek), and
    log10(1/tau_Ek_rigid), while applying the EXACT continuous analytical
    frequency-dependent slippage S_c(nu)^2 inside tau_diss_fn(nu, T).
    """
    use_ek = kwargs.get("use_ekman", False)
    ek_mode = kwargs.get("ekman_mode", "elastic")
    gr = kwargs.get("gr", True)

    inv_gw_grid = np.zeros((len(nu_grid), len(logT_grid)))
    inv_nonek_grid = np.zeros((len(nu_grid), len(logT_grid)))
    inv_ekrig_grid = np.zeros((len(nu_grid), len(logT_grid)))
    for i, nu in enumerate(nu_grid):
        for j, lt in enumerate(logT_grid):
            rec = eval_point_stability(st, nu, 10.0**lt, **kwargs)
            inv_gw_grid[i, j] = max(rec["inv_gw"], 1e-30)
            inv_nonek = rec["inv_mf"] + rec["inv_eta"] + rec["inv_D"] + rec["inv_bv"]
            inv_nonek_grid[i, j] = max(inv_nonek, 1e-30)
            inv_ekrig_grid[i, j] = max(rec["inv_ek_rigid"], 1e-30) if use_ek else 1e-30

    gw_1d = np.log10(np.mean(inv_gw_grid, axis=1))
    log_nonek = np.log10(inv_nonek_grid)
    log_ekrig = np.log10(inv_ekrig_grid) if use_ek else None

    def _interp2d_lin(arr, nv, lt):
        i = int(np.searchsorted(nu_grid, nv) - 1)
        if i < 0:
            i = 0
        elif i >= len(nu_grid) - 1:
            i = len(nu_grid) - 2
        j = int(np.searchsorted(logT_grid, lt) - 1)
        if j < 0:
            j = 0
        elif j >= len(logT_grid) - 1:
            j = len(logT_grid) - 2
        tx = (nv - nu_grid[i]) / (nu_grid[i + 1] - nu_grid[i])
        ty = (lt - logT_grid[j]) / (logT_grid[j + 1] - logT_grid[j])
        return (
            (1.0 - tx) * (1.0 - ty) * arr[i, j]
            + tx * (1.0 - ty) * arr[i + 1, j]
            + (1.0 - tx) * ty * arr[i, j + 1]
            + tx * ty * arr[i + 1, j + 1]
        )

    def tau_gw_fn(nu):
        return 10.0**(-float(np.interp(nu, nu_grid, gw_1d)))

    def tau_diss_fn(nu, T):
        lt = float(np.clip(np.log10(max(T, 1e6)), logT_grid[0], logT_grid[-1]))
        nv = float(np.clip(nu, nu_grid[0], nu_grid[-1]))
        inv_d = 10.0**_interp2d_lin(log_nonek, nv, lt)
        if use_ek:
            inv_ekr = 10.0**_interp2d_lin(log_ekrig, nv, lt)
            S_c = _slippage_for_mode(st, nu, ek_mode, gr=gr)
            inv_d += (S_c**2) * inv_ekr
        return 1.0 / max(inv_d, 1e-30)

    return tau_gw_fn, tau_diss_fn


def run_all_verifications():
    t0 = time.time()
    print("=" * 84)
    print("PC-007192 VERIFICATION SUITE: Relativistic Superfluid r-Mode Instability Boundary")
    print("=" * 84)

    # ------------------------------------------------------------------------
    # SUITE 1: TOV + Hartle Benchmarks, Exact Identities, & Frame-Dragging Theorem
    # ------------------------------------------------------------------------
    print("\n[SUITE 1] TOV + Hartle Structure, Exact Entrainment/Maxwell Identities, & T_crit Theorem")
    bsk = BSk24EOS()
    apr = APREOS()
    fsu = CalibratedHyperonEOS("FSU2H", bsk_ref=bsk)
    tm1 = CalibratedHyperonEOS("TM1C", bsk_ref=bsk)

    st_bsk14_fine = solve_tov_hartle(bsk, 1.4, n_core_grid=110, n_crust_grid=30)
    st_bsk14 = resample_star_grid(st_bsk14_fine, 50, 12)
    st_bsk18 = solve_tov_hartle(bsk, 1.8, n_core_grid=50, n_crust_grid=12)
    st_apr14 = solve_tov_hartle(apr, 1.4, n_core_grid=50, n_crust_grid=12)
    st_apr18 = solve_tov_hartle(apr, 1.8, n_core_grid=50, n_crust_grid=12)
    st_fsu14 = solve_tov_hartle(fsu, 1.4, n_core_grid=50, n_crust_grid=12)
    st_fsu16 = solve_tov_hartle(fsu, 1.6, n_core_grid=50, n_crust_grid=12)
    st_fsu17 = solve_tov_hartle(fsu, 1.7, n_core_grid=50, n_crust_grid=12)
    st_tm114 = solve_tov_hartle(tm1, 1.4, n_core_grid=50, n_crust_grid=12)
    st_tm118 = solve_tov_hartle(tm1, 1.8, n_core_grid=50, n_crust_grid=12)

    for st in [st_bsk14, st_bsk18, st_apr14, st_apr18, st_fsu14, st_fsu16, st_fsu17, st_tm114, st_tm118]:
        nc = st["n_core"]
        print(f"  {st['eos_name']:5s} M={st['M_msun']:.2f} Msun: R={st['R']/1e5:5.2f} km, "
              f"r_cc/R={st['r_cc']/st['R']:.3f}, rho_c={st['rho_c']/1e14:5.2f}e14, "
              f"omega(0)={st['omega'][0]:.3f}, omega(r_cc)={st['omega'][nc-1]:.3f}")

    assert abs(st_bsk14["R"] / 1e5 - 12.56) < 0.15, "BSk24 1.4 R mismatch vs Pearson+18 / Kraav+24"
    assert abs(st_bsk14["r_cc"] / st_bsk14["R"] - 0.919) < 0.01, "BSk24 1.4 r_cc/R mismatch"
    assert abs(st_apr14["R"] / 1e5 - 12.09) < 0.15, "APR 1.4 R mismatch vs Kantor & Gusakov 17"
    assert abs(st_apr14["rho_c"] / 1e14 - 9.47) < 0.25, "APR 1.4 rho_c mismatch"
    assert st_fsu16["rho_c"] > fsu.rho_Lambda and st_fsu17["rho_c"] > fsu.rho_Xi, "FSU2H hyperon thresholds"
    assert st_tm118["rho_c"] > tm1.rho_Lambda, "TM1C 1.8 Lambda threshold"

    max_gal_err = 0.0
    max_maxwell_err = 0.0
    st = st_bsk14_fine
    for i in range(1, st["i_mu"]):
        nb = st["nb"][i]; xp = st["ye"][i] + st["ymu"][i]
        Ynn, Ypp, Ynp, h_m, h1_m, dh, fnsf, _, _ = entrainment_Yik(
            nb, xp, st["mun"][i], st["mup"][i], 1e7, 5e8, 5e9
        )
        nn_chk = st["mun"][i] * Ynn + st["mup"][i] * Ynp
        np_chk = st["mup"][i] * Ypp + st["mun"][i] * Ynp
        max_gal_err = max(max_gal_err, abs(nn_chk - nb * (1.0 - xp)) / nb, abs(np_chk - nb * xp) / nb)
        Jinv = st["Jinv"][i]
        n_e, n_mu, n_p = st["ne"][i], st["nmu"][i], st["ne"][i] + st["nmu"][i]
        b_chi = (n_mu * Jinv[0, 1] - n_e * Jinv[0, 2]) / n_p
        p_chi = -nb * (n_mu * Jinv[1, 0] - n_e * Jinv[2, 0]) / n_p
        max_maxwell_err = max(max_maxwell_err, abs(b_chi - p_chi) / max(abs(p_chi), 1e-30))
    print(f"  Exact Galilean entrainment max rel err (T->0): {max_gal_err:.2e}")
    print(f"  Exact Maxwell identity (C1_sf + C2_sf = 0) max rel err: {max_maxwell_err:.2e}")
    assert max_gal_err < 1e-12, f"Galilean entrainment err too large: {max_gal_err}"
    assert max_maxwell_err < 1e-12, f"Maxwell identity err too large: {max_maxwell_err}"

    print("\n  Frame-Dragging Compensation Theorem: min[omega(r) - omega(r_cc) + f_n^sf * dh(r,T)] = 0")
    tcrit_ratios = {}
    for st_m, npair in [
        (st_bsk14, "TTav"), (st_bsk18, "TTav"), (st_apr14, "TTav"), (st_apr18, "TTav"),
        (st_bsk14, "C_narrow"), (st_bsk18, "C_narrow"), (st_bsk14, "A"),
    ]:
        imu = st_m["i_mu"]; nc = st_m["n_core"]
        Tcn = Tcn_profile_K(st_m["kFn_core"][:imu], npair)
        Tcp = st_m["Tcp_ccdk"][:imu]
        Tcn_max_inf = float(np.max(Tcn * np.exp(st_m["nu"][:imu])))
        om_cc = st_m["omega"][nc - 1]

        def min_pot(Tinf_v):
            Tloc = Tinf_v * np.exp(-st_m["nu"][:imu])
            vals = []
            for j in range(imu):
                _, _, _, _, _, dh_v, fn_v, _, _ = entrainment_Yik(
                    st_m["nb"][j], st_m["ye"][j] + st_m["ymu"][j],
                    st_m["mun"][j], st_m["mup"][j], Tloc[j], Tcn[j], Tcp[j]
                )
                if fn_v > 1e-4:
                    vals.append(st_m["omega"][j] - om_cc + fn_v * dh_v)
            return min(vals) if vals else 1.0

        p_lo = min_pot(1e7)
        p_hi = min_pot(Tcn_max_inf * 0.99)
        T_crit = brentq(min_pot, 1e7, Tcn_max_inf * 0.99, rtol=1e-4) if (p_lo < 0 and p_hi > 0) else 0.0
        rat = T_crit / Tcn_max_inf
        tcrit_ratios[(st_m["eos_name"], round(st_m["M_msun"], 1), npair)] = (Tcn_max_inf, T_crit, rat)
        print(f"    {st_m['eos_name']:5s} M={st_m['M_msun']:.1f} ({npair:8s}): T_cn,max^inf={Tcn_max_inf/1e8:.2f}e8 K | "
              f"T_crit^inf={T_crit/1e8:.2f}e8 K | ratio={rat:.3f} | min_pot(1e7)={p_lo:+.4f}")

    assert 0.35 < tcrit_ratios[("BSk24", 1.4, "TTav")][2] < 0.48
    assert 0.35 < tcrit_ratios[("APR", 1.8, "TTav")][2] < 0.45
    assert 0.12 < tcrit_ratios[("BSk24", 1.4, "C_narrow")][2] < 0.22

    # ------------------------------------------------------------------------
    # SUITE 2: 2x2 GR Normal r-Modes, O(h^2) Ekman Convergence, & Crust Resonances
    # ------------------------------------------------------------------------
    print(f"\n[SUITE 2] 2x2 GR Normal r-Modes (2401.06200), O(h^2) Ekman Convergence, & Crust Resonances [t={time.time()-t0:.1f}s]", flush=True)
    for nu_hz in [20.0, 50.0, 200.0, 500.0, 700.0]:
        md_gr = solve_normal_rmodes(st_bsk14_fine, nu_hz, gr=True, include_crust=True, n_modes=2)[0]
        md_nw = solve_normal_rmodes(st_bsk14_fine, nu_hz, gr=False, include_crust=True, n_modes=2)[0]
        ts_gr = compute_normal_timescales(st_bsk14_fine, md_gr, nu_hz, Tinf=1e8, gr=True)
        ts_nw = compute_normal_timescales(st_bsk14_fine, md_nw, nu_hz, Tinf=1e8, gr=False)
        assert md_gr["nodes"] == 0, f"Expected nodeless fundamental mode at {nu_hz} Hz, got {md_gr['nodes']}"
        print(f"  nu={nu_hz:5.0f} Hz: sig1_GR={md_gr['sigma1']:+.5f} (Newt={md_nw['sigma1']:+.3e}) | "
              f"tau_eta/tau_D GR={ts_gr['ratio_eta_D']:5.1f} (Newt={ts_nw['ratio_eta_D']:.3f}) | "
              f"F_Ek^GR={ts_gr['F_Ek_GR']:.3f} | h1(0)/h1(R)={ts_gr['h1_ratio_center']:.3f}")
        if nu_hz <= 200.0:
            assert ts_gr["ratio_eta_D"] > 10.0 and ts_nw["ratio_eta_D"] < 0.5, "GR diffusion boost failed"

    print("  Uniform-grid 20 Hz stability check (fixed n_crust=30, clean interface + thresholded nodes):")
    unif_20 = []
    for nc_u in [50, 80, 110, 160]:
        st_u = st_bsk14_fine if nc_u == 110 else resample_star_grid(st_bsk14_fine, nc_u, 30)
        md_u = solve_normal_rmodes(st_u, 20.0, gr=True, include_crust=True, n_modes=2)[0]
        ts_u = compute_normal_timescales(st_u, md_u, 20.0, Tinf=1e8, gr=True)
        unif_20.append((nc_u, md_u["sigma1"], md_u["nodes"], ts_u["F_Ek_GR"]))
        assert md_u["nodes"] == 0, f"Uniform grid nc={nc_u} misclassified fundamental mode"
        assert 8.8 < ts_u["F_Ek_GR"] < 10.2, f"Uniform grid nc={nc_u} F_Ek={ts_u['F_Ek_GR']} out of range"
    print("    " + " | ".join(f"nc={nc_u}: sig1={s:+.5f}, F_Ek={f:.3f}" for nc_u, s, _, f in unif_20))

    print("  Exact O(h^2) multi-domain cell-midpoint convergence (BSk24 1.4, r_mu & r_cc exact nodes):")
    bg_bsk14 = build_multidomain_bg(bsk, st_bsk14_fine)
    conv_table = {}
    for bc_key, inc_crust, targets in [
        ("fluid_crust", True,  [(20.0, -0.10965), (50.0, -0.12425), (200.0, -0.14803), (500.0, -0.16236), (700.0, -0.17527)]),
        ("rigid_core",  False, [(20.0, -0.11493), (50.0, -0.12840), (200.0, -0.14896), (500.0, -0.15792), (700.0, -0.16504)]),
    ]:
        bc_lbl = "Fluid crust (elastic baseline)" if inc_crust else "Rigid crust core-only (xi(r_cc)=0)"
        print(f"    [{bc_lbl}]")
        conv_table[bc_key] = {}
        for nu_hz, sig_t in targets:
            res_n = []
            for k_s in [1, 2, 4, 8, 16]:
                s, f, nd = solve_normal_multidomain_o2(
                    bg_bsk14, nu_hz, 40 * k_s, 16 * k_s, 16 * k_s, sig_t, include_crust=inc_crust
                )
                assert nd == 0, f"Multi-domain solver failed nodeless selection at {nu_hz} Hz, k={k_s}"
                res_n.append((56 * k_s, s, f))
            conv_table[bc_key][int(nu_hz)] = res_n
            d_coarse = res_n[3][2] - res_n[2][2]
            d_fine = res_n[4][2] - res_n[3][2]
            rel_448_896 = abs(d_fine) / res_n[4][2]
            ratio_o2 = d_coarse / d_fine if abs(d_fine) > 1e-12 else np.inf
            vals_str = " -> ".join(f"{n}:{f:.4f}" for n, _, f in res_n)
            print(f"      nu={nu_hz:3.0f} Hz | sig1={res_n[-1][1]:+.7f} | F_Ek({vals_str}) | "
                  f"rel(448->896)={rel_448_896*100:.4f}% (O(h^2) rat={ratio_o2:.2f})")
            assert rel_448_896 < 5e-4, f"Grid convergence failed at {nu_hz} Hz ({bc_key}): {rel_448_896}"

    assert 9.00 < conv_table["fluid_crust"][20][-1][2] < 9.10, "Fluid-crust 20 Hz converged F_Ek"
    assert 3.80 < conv_table["fluid_crust"][50][-1][2] < 3.86, "Fluid-crust 50 Hz converged F_Ek"
    assert 0.99 < conv_table["fluid_crust"][200][-1][2] < 1.03, "Fluid-crust 200 Hz crossover"
    assert 0.76 < conv_table["fluid_crust"][700][-1][2] < 0.78, "Fluid-crust 700 Hz suppression"
    assert 6.92 < conv_table["rigid_core"][20][-1][2] < 7.00, "Rigid-core 20 Hz converged F_Ek"
    assert 3.10 < conv_table["rigid_core"][50][-1][2] < 3.15, "Rigid-core 50 Hz converged F_Ek"
    assert 0.98 < conv_table["rigid_core"][200][-1][2] < 1.02, "Rigid-core 200 Hz crossover"
    assert 0.78 < conv_table["rigid_core"][700][-1][2] < 0.80, "Rigid-core 700 Hz suppression"

    print("  GR-shifted elastic crustal torsional resonances (v_shear = 1e8 cm/s):")
    for st_c, exp_fac in [
        (st_bsk14, 0.767), (st_bsk18, 0.697), (st_apr18, 0.658), (st_fsu17, 0.734), (st_tm118, 0.724)
    ]:
        _, res_nw, _ = elastic_crust_slippage(st_c, 600.0, v_shear=1.0e8, gr=False)
        _, res_gr, fac = elastic_crust_slippage(st_c, 600.0, v_shear=1.0e8, gr=True)
        print(f"    {st_c['eos_name']:5s} {st_c['M_msun']:.1f} Msun: GR shift={fac:.3f} | "
              f"Newt={[round(float(x), 1) for x in res_nw[:3]]} Hz -> GR={[round(float(x), 1) for x in res_gr[:3]]} Hz")
        assert abs(fac - exp_fac) < 0.02

    # ------------------------------------------------------------------------
    # SUITE 3: 4x4 Unified GR Superfluid npeu Modes, Convergence, MF Boost, B_min
    # ------------------------------------------------------------------------
    print(f"\n[SUITE 3] 4x4 Unified Relativistic Superfluid npeu Modes: Convergence, MF Boost & B_min [t={time.time()-t0:.1f}s]", flush=True)
    m_c = [m for m in solve_superfluid_rmodes(st_bsk14, 400.0, 1e8, gr=True) if m["nodes_b"] <= 1 and m["sf_energy_frac"] < 0.5][0]
    m_f = [m for m in solve_superfluid_rmodes(st_bsk14_fine, 400.0, 1e8, gr=True) if m["nodes_b"] <= 1 and m["sf_energy_frac"] < 0.5][0]
    tmf_c = compute_mutual_friction_tau(st_bsk14, m_c, 400.0, 1e8, gr=True)
    tmf_f = compute_mutual_friction_tau(st_bsk14_fine, m_f, 400.0, 1e8, gr=True)
    rel_sig = abs(m_c["sigma1"] - m_f["sigma1"])
    rel_tmf = abs(tmf_c - tmf_f) / tmf_f
    print(f"  Grid convergence (nc=50 vs 110, 400Hz, 1e8K): sig1={m_c['sigma1']:+.5f} vs {m_f['sigma1']:+.5f} "
          f"(diff={rel_sig:.2e}), tau_MF={tmf_c:.2f}s vs {tmf_f:.2f}s (rel={rel_tmf*100:.2f}%)", flush=True)
    assert rel_sig < 2e-3 and rel_tmf < 0.04, "4x4 solver grid convergence failed"

    print("  Off-resonance GR vs Newtonian nu_crit(Tinf) [Hz] & MF amplification:")
    for st_m in [st_bsk14, st_apr18]:
        row_s = []
        for Tinf in [1.0e7, 2.4e7, 5.0e7, 1.0e8, 1.5e8, 1.8e8, 2.5e8]:
            nc_gr = find_critical_nu(st_m, Tinf, gr=True, use_sf_modes=True, n_pair="TTav",
                                     use_mf=True, use_diffusion=True, use_ekman=False, use_bv=False)
            nc_nw = find_critical_nu(st_m, Tinf, gr=False, use_sf_modes=True, n_pair="TTav",
                                     use_mf=True, use_diffusion=False, use_ekman=False, use_bv=False)
            row_s.append(f"{Tinf/1e8:.2f}:{nc_gr:.0f}/{nc_nw:.0f}")
            if Tinf <= 5.0e7:
                assert nc_gr > nc_nw + 100.0, f"Expected >100 Hz GR cold-floor boost at T={Tinf}"
        print(f"    {st_m['eos_name']:5s} {st_m['M_msun']:.1f} (T8: GR/Newt Hz): " + " | ".join(row_s))

    print("  Direct Test of Kraav+ (2025) Conjecture — GR Mutual-Friction Boost & B_min Reduction:")
    B_ALS_REF = 2.0e-5
    for sys_name, nu_hz, Tinf in [
        ("IGR J00291+5934", 599.0, 2.4e7),
        ("SAX J1750.8-2900", 601.0, 2.57e8),
        ("PSR J1748-2446ad", 716.4, 1.0e7),
    ]:
        for st_m in [st_bsk14, st_apr18]:
            r_gr = eval_point_stability(st_m, nu_hz, Tinf, gr=True, use_sf_modes=True, use_mf=True,
                                        use_diffusion=False, use_ekman=False, use_bv=False)
            r_nw = eval_point_stability(st_m, nu_hz, Tinf, gr=False, use_sf_modes=True, use_mf=True,
                                        use_diffusion=False, use_ekman=False, use_bv=False)
            boost_mf = r_gr["inv_mf"] / max(r_nw["inv_mf"], 1e-30)
            bmin_gr = B_ALS_REF * (r_gr["inv_gw"] / max(r_gr["inv_mf"], 1e-30))
            bmin_nw = B_ALS_REF * (r_nw["inv_gw"] / max(r_nw["inv_mf"], 1e-30))
            red = bmin_nw / max(bmin_gr, 1e-30)
            print(f"    {sys_name:17s} {st_m['eos_name']:5s} {st_m['M_msun']:.1f}: MF boost={boost_mf:6.1f}x | "
                  f"B_min GR={bmin_gr:.2e} vs Newt={bmin_nw:.2e} (reduction={red:4.1f}x)")
            if Tinf < 1e8:
                assert boost_mf > 15.0 and red > 10.0, "Cold GR MF boost/B_min reduction failed"

    # ------------------------------------------------------------------------
    # SUITE 4: Relativistic Hyperon Bulk Viscosity & Neutron-Superfluid Shutoff
    # ------------------------------------------------------------------------
    print(f"\n[SUITE 4] Relativistic Hyperon Nonleptonic Bulk Viscosity & Superfluid Shutoff [t={time.time()-t0:.1f}s]", flush=True)
    st_fsu16_bv = resample_star_grid(st_fsu16, 85, 22)
    st_fsu17_bv = resample_star_grid(st_fsu17, 85, 22)
    st_tm118_bv = resample_star_grid(st_tm118, 85, 22)
    for st_h, eos_h in [(st_fsu16_bv, fsu), (st_fsu17_bv, fsu), (st_tm118_bv, tm1)]:
        md_gr = solve_normal_rmodes(st_h, 600.0, gr=True)[0]
        md_nw = solve_normal_rmodes(st_h, 600.0, gr=False)[0]
        t_gw = compute_normal_timescales(st_h, md_gr, 600.0, 1e8, gr=True)["tau_GW"]
        tz_gr_n = compute_bulk_viscosity_tau(st_h, md_gr, 600.0, 1.0e8, eos_h, gr=True, superfluid_n=False)
        tz_nw_n = compute_bulk_viscosity_tau(st_h, md_nw, 600.0, 1.0e8, eos_h, gr=False, superfluid_n=False)
        tz_gr_sf_hot = compute_bulk_viscosity_tau(st_h, md_gr, 600.0, 2.0e8, eos_h, n_pair="TTav", gr=True, superfluid_n=True)
        tz_gr_sf_cold = compute_bulk_viscosity_tau(st_h, md_gr, 600.0, 2.4e7, eos_h, n_pair="TTav", gr=True, superfluid_n=True)
        md_gr3 = solve_normal_rmodes(st_h, 300.0, gr=True)[0]
        md_nw3 = solve_normal_rmodes(st_h, 300.0, gr=False)[0]
        tz_gr3 = compute_bulk_viscosity_tau(st_h, md_gr3, 300.0, 1.0e8, eos_h, gr=True, superfluid_n=False)
        tz_nw3 = compute_bulk_viscosity_tau(st_h, md_nw3, 300.0, 1.0e8, eos_h, gr=False, superfluid_n=False)
        boost_bv = tz_nw_n / max(tz_gr_n, 1e-30)
        boost_bv3 = tz_nw3 / max(tz_gr3, 1e-30)
        print(f"  {st_h['eos_name']:5s} {st_h['M_msun']:.1f} @600Hz (tau_GW={t_gw:.1f}s): "
              f"GR BV boost(norm,1e8K)={boost_bv:5.1f}x (@300Hz: {boost_bv3:6.1f}x) | "
              f"TTav SF tau_BV(2e8K)={tz_gr_sf_hot:.1e}s | tau_BV(2.4e7K)={tz_gr_sf_cold:.1e}s", flush=True)
        assert boost_bv > 15.0 and boost_bv3 > 100.0, "GR hyperon BV amplification failed"
        assert tz_gr_sf_hot < t_gw, "Hyperon BV should stabilize hot 600 Hz star at 2e8 K"
        assert tz_gr_sf_cold > 1e3 * t_gw, "Superfluid shutoff must disable hyperon BV at 2.4e7 K"

    # ------------------------------------------------------------------------
    # SUITE 5: Complete 20-LMXB (1305.3825 Table I) + 5-MSP Static Stability Test
    # ------------------------------------------------------------------------
    print(f"\n[SUITE 5] Complete 20-LMXB + 5-MSP Static Stability Test (with Crust Resonances S_c(nu)) [t={time.time()-t0:.1f}s]")
    assert len(LMXB_CATALOG) == 20 and len(MSP_CATALOG) == 5

    res = {}
    res["S1"] = evaluate_catalog(
        st_bsk14, "S1: Minimal Newtonian (BSk24 1.4)",
        gr=False, use_sf_modes=False, use_mf=False, use_diffusion=False,
        use_ekman=False, use_bv=True, eos_hyp=None, superfluid_n_bv=False)
    res["S2"] = evaluate_catalog(
        st_bsk14, "S2: GR Normal SC Diff (2401.06200, BSk24 1.4)",
        gr=True, use_sf_modes=False, use_mf=False, use_diffusion=True,
        use_ekman=False, use_bv=True, eos_hyp=None, superfluid_n_bv=False)
    res["S3"] = evaluate_catalog(
        st_bsk14, "S3: GR Elastic Ekman + Crust Res (BSk24 1.4)",
        gr=True, use_sf_modes=False, use_mf=False, use_diffusion=False,
        use_ekman=True, ekman_mode="elastic", use_bv=False)
    res["S4"] = evaluate_catalog(
        st_apr18, "S4: Newt SF npeu (2102.02716, APR 1.8, TTav)",
        gr=False, use_sf_modes=True, n_pair="TTav", use_mf=True,
        use_diffusion=False, use_ekman=False, use_bv=False)

    combined_specs = [
        ("S5a", st_bsk14, "S5a: GR SF+Ek(res)+D (BSk24 1.4, TTav, ALS)", dict(
            gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True,
            use_diffusion=True, use_ekman=True, use_bv=False)),
        ("S5b", st_apr18, "S5b: GR SF+Ek(res)+D (APR 1.8, TTav, ALS)", dict(
            gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True,
            use_diffusion=True, use_ekman=True, use_bv=False)),
    ]
    for key, st_c, lbl, kw in combined_specs:
        res[key] = evaluate_catalog(st_c, lbl, ekman_mode="elastic", **kw)

    res["S5c"] = evaluate_catalog(
        st_bsk14, "S5c: GR SF Narrow (BSk24 1.4, C_narrow, no Ek)",
        gr=True, use_sf_modes=True, n_pair="C_narrow", use_mf=True,
        use_diffusion=True, use_ekman=False, use_bv=False)

    more_combined = [
        ("S6",  st_apr18, "S6: GR SF+Ek(res) Shifted (APR 1.8, Tcn=8.5e8)", dict(
            gr=True, use_sf_modes=True, n_pair="TTav", Tcn_scale=8.5 / 6.1, use_mf=True,
            use_diffusion=True, use_ekman=True, use_bv=False)),
    ]
    for key, st_c, lbl, kw in more_combined:
        res[key] = evaluate_catalog(st_c, lbl, ekman_mode="elastic", **kw)

    res["S7a"] = evaluate_catalog(
        st_fsu17, "S7a: GR Hyp BV Only (2508.04226, FSU2H 1.7)",
        gr=True, use_sf_modes=False, n_pair="TTav", use_mf=False,
        use_diffusion=False, use_ekman=False, use_bv=True, eos_hyp=fsu, superfluid_n_bv=True)
    res["S7b"] = evaluate_catalog(
        st_tm118, "S7b: GR Hyp BV Only (2508.04226, TM1C 1.8)",
        gr=True, use_sf_modes=False, n_pair="TTav", use_mf=False,
        use_diffusion=False, use_ekman=False, use_bv=True, eos_hyp=tm1, superfluid_n_bv=True)

    unified_specs = [
        ("S8a", st_fsu17, "S8a: UNIFIED GR (FSU2H 1.7: Hyp+SF+Ek(res)+D)", dict(
            gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True,
            use_diffusion=True, use_ekman=True, use_bv=True, eos_hyp=fsu, superfluid_n_bv=True)),
        ("S8b", st_tm118, "S8b: UNIFIED GR (TM1C 1.8: Hyp+SF+Ek(res)+D)", dict(
            gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True,
            use_diffusion=True, use_ekman=True, use_bv=True, eos_hyp=tm1, superfluid_n_bv=True)),
        ("S9a", st_fsu17, "S9a: UNIFIED GR + B_eff=1.0e-3 (FSU2H 1.7)", dict(
            gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True, mf_B_override=1.0e-3,
            use_diffusion=True, use_ekman=True, use_bv=True, eos_hyp=fsu, superfluid_n_bv=True)),
        ("S9b", st_fsu17, "S9b: UNIFIED GR + B_eff=2.5e-3 (FSU2H 1.7)", dict(
            gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True, mf_B_override=2.5e-3,
            use_diffusion=True, use_ekman=True, use_bv=True, eos_hyp=fsu, superfluid_n_bv=True)),
    ]
    for key, st_c, lbl, kw in unified_specs:
        res[key] = evaluate_catalog(st_c, lbl, ekman_mode="elastic", **kw)

    print("\n  Crust-resonance slippage sensitivity (S_c(nu) vs off-res S_c=0.055 vs GA06 Eq.1116):")
    for key, st_c, _, kw in combined_specs + more_combined + unified_specs:
        r_res = res[key]
        r_off = evaluate_catalog(st_c, "", verbose=False, ekman_mode="elastic_offres", **kw)
        r_ga6 = evaluate_catalog(st_c, "", verbose=False, ekman_mode="ga06_exact", **kw)
        print(f"    {key:3s}: S_c(nu) fid={r_res['lmxb_fid']:2d}/20 env={r_res['lmxb_env']:2d}/20 MSP={r_res['msp_ok']}/5 | "
              f"off-res(0.055) fid={r_off['lmxb_fid']:2d}/20 env={r_off['lmxb_env']:2d}/20 MSP={r_off['msp_ok']}/5 | "
              f"GA06-Eq1116 fid={r_ga6['lmxb_fid']:2d}/20 env={r_ga6['lmxb_env']:2d}/20 MSP={r_ga6['msp_ok']}/5")

    assert res["S5a"]["lmxb_env"] == 13, "S5a with crust resonances stabilizes SAX J1748.9-2021 (13/20 env)"
    assert res["S5b"]["lmxb_env"] > res["S4"]["lmxb_env"], "GR SF must outperform Newtonian SF"
    assert res["S6"]["lmxb_env"] >= 16, "GR shifted Tcn=8.5e8 K must stabilize >=16/20 LMXBs"
    assert res["S8a"]["lmxb_fid"] == 18 and res["S8a"]["lmxb_env"] == 18, "Unified GR FSU2H with S_c(nu): 18/20 fid & env"
    assert res["S8b"]["lmxb_fid"] == 18 and res["S8b"]["lmxb_env"] == 18, "Unified GR TM1C with S_c(nu): 18/20 fid & env"
    assert res["S8a"]["lmxb_fid"] > res["S7a"]["lmxb_fid"], "Unified GR must beat Hyperon BV alone"
    assert res["S8b"]["lmxb_fid"] > res["S7b"]["lmxb_fid"], "Unified TM1C must beat TM1C BV alone"
    assert res["S9a"]["lmxb_fid"] == 20 and res["S9a"]["lmxb_env"] == 20, "B_eff=1e-3 stabilizes 20/20 LMXBs"
    assert res["S9b"]["lmxb_fid"] == 20 and res["S9b"]["msp_ok"] == 5, "B_eff=2.5e-3 stabilizes 20/20 LMXBs + 5/5 MSPs"

    # ------------------------------------------------------------------------
    # SUITE 6: Dynamical Post-Accretion MSP Cooling Bottleneck (with exact S_c(nu))
    # ------------------------------------------------------------------------
    print(f"\n[SUITE 6] Dynamical Post-Accretion MSP Cooling Bottleneck (716.4 Hz, 2.0e8 K -> MSP, exact S_c(nu)) [t={time.time()-t0:.1f}s]", flush=True)
    nu_g = np.array([150, 260, 380, 480, 580, 660, 730], dtype=float)
    logT_g = np.linspace(6.7, 8.5, 8)
    evo_models = [
        ("M1",  "M1:  GR Hyp BV Only (FSU2H 1.7)", st_fsu17, dict(
            gr=True, use_sf_modes=False, n_pair="TTav", use_mf=False, use_diffusion=False,
            use_ekman=False, use_bv=True, eos_hyp=fsu, superfluid_n_bv=True)),
        ("M2",  "M2:  Newt SF npeu (APR 1.8, TTav)", st_apr18, dict(
            gr=False, use_sf_modes=True, n_pair="TTav", use_mf=True, use_diffusion=False,
            use_ekman=False, use_bv=False)),
        ("M3",  "M3:  GR SF+Ek(res) (APR 1.8, ALS)", st_apr18, dict(
            gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True, use_diffusion=True,
            use_ekman=True, ekman_mode="elastic", use_bv=False)),
        ("M3b", "M3b: GR SF+Ek(res) (BSk24 1.4, ALS)", st_bsk14, dict(
            gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True, use_diffusion=True,
            use_ekman=True, ekman_mode="elastic", use_bv=False)),
        ("M4",  "M4:  UNIFIED GR (FSU2H 1.7, ALS, Ek res)", st_fsu17, dict(
            gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True, use_diffusion=True,
            use_ekman=True, ekman_mode="elastic", use_bv=True, eos_hyp=fsu, superfluid_n_bv=True)),
        ("M5",  "M5:  UNIFIED GR + B=2.5e-3 (FSU2H, Ek res)", st_fsu17, dict(
            gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True, mf_B_override=2.5e-3,
            use_diffusion=True, use_ekman=True, ekman_mode="elastic",
            use_bv=True, eos_hyp=fsu, superfluid_n_bv=True)),
    ]
    evo_out = {}
    for key, name, st_e, kw in evo_models:
        tgw_fn, tdiss_fn = build_rate_interpolators(st_e, nu_g, logT_g, **kw)
        evo_out[key] = {}
        line_parts = []
        for a_sat in [1e-4, 1e-6]:
            ev = simulate_post_accretion_msp_cooling(
                716.4, 2.0e8, tgw_fn, tdiss_fn, st_e["I"], alpha_sat=a_sat, t_max_yr=1e8
            )
            evo_out[key][a_sat] = ev
            line_parts.append(f"a={a_sat:.0e}: nu_f={ev['nu_final']:5.1f}Hz, T_f={ev['T_final']:.2e}K")
        print(f"  {name:42s} | " + " | ".join(line_parts), flush=True)

    tgw_off, tdiss_off = build_rate_interpolators(
        st_bsk14, nu_g, logT_g,
        gr=True, use_sf_modes=True, n_pair="TTav", use_mf=True, use_diffusion=True,
        use_ekman=True, ekman_mode="elastic_offres", use_bv=False
    )
    ev_m3b_off4 = simulate_post_accretion_msp_cooling(716.4, 2.0e8, tgw_off, tdiss_off, st_bsk14["I"], alpha_sat=1e-4, t_max_yr=1e8)
    ev_m3b_off6 = simulate_post_accretion_msp_cooling(716.4, 2.0e8, tgw_off, tdiss_off, st_bsk14["I"], alpha_sat=1e-6, t_max_yr=1e8)
    print(f"  {'M3b-offres: BSk24 1.4 (const S_c=0.055)':42s} | "
          f"a=1e-04: nu_f={ev_m3b_off4['nu_final']:5.1f}Hz, T_f={ev_m3b_off4['T_final']:.2e}K | "
          f"a=1e-06: nu_f={ev_m3b_off6['nu_final']:5.1f}Hz, T_f={ev_m3b_off6['T_final']:.2e}K", flush=True)

    assert evo_out["M1"][1e-4]["T_final"] > 5e7, "M1 must stall thermally on hyperon superfluid cliff"
    assert evo_out["M4"][1e-4]["T_final"] > 5e7, "M4 (standard ALS) must still stall thermally on hyperon cliff"
    assert evo_out["M3"][1e-4]["nu_final"] > evo_out["M2"][1e-4]["nu_final"] + 50.0, "GR SF retains higher spin than Newt"
    assert evo_out["M3b"][1e-4]["nu_final"] > 488.0 and evo_out["M3b"][1e-4]["nu_final"] > ev_m3b_off4["nu_final"] + 200.0, \
        "BSk24 1.4 crust resonance near 488.6 Hz must arrest post-accretion spin-down"
    assert evo_out["M5"][1e-4]["nu_final"] > 716.0 and evo_out["M5"][1e-4]["T_final"] < 2.0e7, "M5 must passively cool to 716.4 Hz cold MSP"

    elapsed = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL 6 VERIFICATION SUITES PASSED! Total runtime: {elapsed:.1f} s")
    print("=" * 84)


if __name__ == "__main__":
    run_all_verifications()
