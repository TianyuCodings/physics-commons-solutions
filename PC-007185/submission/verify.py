#!/usr/bin/env python3
"""
Standalone verification script for PC-007185 (PC-7185) — Revised Submission:
Medium polarization of the proton 1S0 pairing gap in beta-equilibrated neutron-star matter.

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network access).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq
from scipy.interpolate import CubicSpline

# =============================================================================
# Physical Constants
# =============================================================================
HBARC = 197.3269804       # MeV fm
M_N = 939.56542           # MeV
M_P = 938.27208           # MeV
M_AVG = 0.5 * (M_N + M_P)
M_E = 0.51099895          # MeV
M_MU = 105.6583755        # MeV
ALPHA_EM = 1.0 / 137.035999
E2_HC = ALPHA_EM * HBARC  # MeV fm

# Exact AV18 constants (Wiringa, Stoks & Schiavilla 1995, nucl-th/9408016 Tables I & II)
AV18_HBARC = 197.32705
AV18_M_PI0 = 134.9739
AV18_M_PIC = 139.5675
AV18_M_P = 938.27231
AV18_M_N = 939.56563
AV18_F2_PI = 0.075
AV18_C_CUT = 2.1
AV18_R0 = 0.5
AV18_A = 0.2
AV18_MU0 = AV18_M_PI0 / AV18_HBARC
AV18_MUA = (AV18_M_PI0 + 2.0 * AV18_M_PIC) / (3.0 * AV18_HBARC)

# =============================================================================
# Vetted Published Skyrme / Generalized Skyrme EDFs (all from opened sources)
# =============================================================================
EDFS = {
    "LNS": dict(
        # Cao et al. 2006 (nucl-th/0507071 Table I), BHF AV18+TBF
        t0=-2484.97, t1=266.735, t2=-337.135, t3=14588.2,
        x0=0.06277, x1=0.65845, x2=-0.95382, x3=-0.03413,
        alpha=1.0/6.0, W0=96.0, eta_J=1.0,
        t3b=0.0, x3b=0.0, alpha2=1.0, t4=0.0, x4=0.0, beta=0.0, t5=0.0, x5=0.0, gamma=0.0,
    ),
    "SLy4": dict(
        # Chabanat et al. 1998; Table I of 2606.08250; eta_J=0 (Urban & Ramanan 1911.10772)
        t0=-2488.91, t1=486.82, t2=-546.39, t3=13777.0,
        x0=0.834, x1=-0.3438, x2=-1.0, x3=1.354,
        alpha=1.0/6.0, W0=123.0, eta_J=0.0,
        t3b=0.0, x3b=0.0, alpha2=1.0, t4=0.0, x4=0.0, beta=0.0, t5=0.0, x5=0.0, gamma=0.0,
    ),
    "NRAPR": dict(
        # Steiner et al. 2005 (nucl-th/0410066 Table II), APR
        t0=-2719.7, t1=417.64, t2=-66.687, t3=15042.0,
        x0=0.16154, x1=-0.047986, x2=0.027170, x3=0.13611,
        alpha=0.14416, W0=41.958, eta_J=1.0,
        t3b=0.0, x3b=0.0, alpha2=1.0, t4=0.0, x4=0.0, beta=0.0, t5=0.0, x5=0.0, gamma=0.0,
    ),
    "Skchi414": dict(
        # Lim & Holt 2017 (1702.02898 Table I), chiral N3LO414
        t0=-1734.0261, t1=255.6550, t2=-264.0678, t3=12219.5884,
        x0=0.4679, x1=-0.5756, x2=-0.3955, x3=0.7687,
        alpha=1.0/3.0, W0=93.7236, eta_J=0.0,
        t3b=556.1320, x3b=-15.8761, alpha2=1.0, t4=0.0, x4=0.0, beta=0.0, t5=0.0, x5=0.0, gamma=0.0,
    ),
    "Skchi450": dict(
        # Lim & Holt 2017 (1702.02898 Table I), chiral N3LO450
        t0=-1803.2928, t1=301.8208, t2=-273.2827, t3=12783.8619,
        x0=0.4430, x1=-0.3622, x2=-0.4105, x3=0.6545,
        alpha=1.0/3.0, W0=106.4288, eta_J=0.0,
        t3b=564.1049, x3b=-11.3160, alpha2=1.0, t4=0.0, x4=0.0, beta=0.0, t5=0.0, x5=0.0, gamma=0.0,
    ),
    "Skchi500": dict(
        # Lim & Holt 2017 (1702.02898 Table I), chiral N3LO500
        t0=-1747.48258, t1=241.31968, t2=-331.04118, t3=12491.50533,
        x0=0.59530, x1=-1.15893, x2=-0.58432, x3=1.20050,
        alpha=1.0/3.0, W0=98.08897, eta_J=0.0,
        t3b=405.03174, x3b=-25.49381, alpha2=1.0, t4=0.0, x4=0.0, beta=0.0, t5=0.0, x5=0.0, gamma=0.0,
    ),
    "BSk19": dict(
        # Goriely, Chamel & Pearson 2010 (1009.3840 Table I), soft FP NeuM
        t0=-4115.21, t1=403.072, t2=0.0, t2x2=-1055.55, t3=23670.4,
        x0=0.398848, x1=-0.137960, x2=0.0, x3=0.375201,
        alpha=1.0/12.0, W0=110.802, eta_J=0.0,
        t3b=0.0, x3b=0.0, alpha2=1.0,
        t4=-60.0, x4=-6.0, beta=1.0/3.0, t5=-90.0, x5=-13.0, gamma=1.0/12.0,
    ),
    "BSk20": dict(
        # Goriely, Chamel & Pearson 2010 (1009.3840 Table I), medium APR NeuM
        t0=-4056.04, t1=438.219, t2=0.0, t2x2=-1147.64, t3=23256.6,
        x0=0.569613, x1=-0.392047, x2=0.0, x3=0.614276,
        alpha=1.0/12.0, W0=110.228, eta_J=0.0,
        t3b=0.0, x3b=0.0, alpha2=1.0,
        t4=-100.0, x4=-3.0, beta=1.0/6.0, t5=-120.0, x5=-11.0, gamma=1.0/12.0,
    ),
    "BSk21": dict(
        # Goriely, Chamel & Pearson 2010 (1009.3840 Table I), stiff LS2 NeuM
        t0=-3961.39, t1=396.131, t2=0.0, t2x2=-1390.38, t3=22588.2,
        x0=0.885231, x1=0.0648452, x2=0.0, x3=1.03928,
        alpha=1.0/12.0, W0=109.622, eta_J=0.0,
        t3b=0.0, x3b=0.0, alpha2=1.0,
        t4=-100.0, x4=2.0, beta=0.5, t5=-150.0, x5=-11.0, gamma=1.0/12.0,
    ),
}

# Lim & Holt 2021 (1709.08793 Tables I & II) chiral EFT 2N+3N proton 1S0 gap fits
CHIRAL_GAPS_1709 = {
    ("Skchi414", "e1"): dict(Dm=0.380, k1=0.000, k2=0.748, a=2.998, b=2.432, mp_ref=0.80),
    ("Skchi450", "e1"): dict(Dm=0.336, k1=0.000, k2=0.663, a=3.116, b=2.319, mp_ref=0.82),
    ("Skchi500", "e1"): dict(Dm=0.317, k1=0.004, k2=0.672, a=3.041, b=2.325, mp_ref=0.80),
    ("Skchi414", "e2"): dict(Dm=0.827, k1=0.002, k2=0.828, a=2.769, b=2.434, mp_ref=0.97),
    ("Skchi450", "e2"): dict(Dm=0.571, k1=0.000, k2=0.689, a=2.965, b=2.275, mp_ref=0.93),
    ("Skchi500", "e2"): dict(Dm=0.501, k1=0.000, k2=0.860, a=3.507, b=4.003, mp_ref=0.87),
}

# Guo et al. (arXiv:1810.02709 Table I) published AV18+3BF BHF proton 1S0 gaps with self-energy
TAB1_1810 = [
    # (rho, kFp, m*/m, Z_p, V0_tilde, D0_MeV, V_tilde, D_MeV)
    (0.08, 0.385, 0.90, 0.59, -0.936, 0.0157, -1.03, 0.027),
    (0.10, 0.420, 0.85, 0.64, -0.808, 0.0205, -0.89, 0.036),
    (0.12, 0.475, 0.82, 0.65, -0.723, 0.0165, -0.78, 0.027),
]

def chiral_gap_eval(key, kFp):
    p = CHIRAL_GAPS_1709[key]
    if kFp <= p["k1"] or kFp >= p["k2"]:
        return 0.0
    a, b = p["a"], p["b"]
    norm = ((a + b) / (p["k2"] - p["k1"]))**(a + b) / (a**a * b**b)
    return p["Dm"] * norm * ((kFp - p["k1"])**a) * ((p["k2"] - kFp)**b)


# =============================================================================
# Core Skyrme EDF Couplings, Thermodynamics, Beta-Equilibrium & Analytical Bulk
# =============================================================================
def couplings(edf, rho):
    t0, t1, t2, t3 = edf["t0"], edf["t1"], edf["t2"], edf["t3"]
    x0, x1, x2, x3 = edf["x0"], edf["x1"], edf["x2"], edf["x3"]
    t2x2 = edf.get("t2x2", t2 * x2)
    a1 = edf["alpha"]
    t3b, x3b, a2 = edf["t3b"], edf["x3b"], edf["alpha2"]
    t4, x4, b = edf["t4"], edf["x4"], edf["beta"]
    t5, x5, g = edf["t5"], edf["x5"], edf["gamma"]
    eta_J = edf["eta_J"]

    rb = rho**b if t4 != 0.0 else 0.0
    rg = rho**g if t5 != 0.0 else 0.0
    ra1 = rho**a1
    ra2 = rho**a2 if t3b != 0.0 else 0.0

    C0_rho = (3.0/8.0)*t0 + (1.0/16.0)*t3*ra1 + (1.0/16.0)*t3b*ra2
    C1_rho = -(1.0/4.0)*t0*(0.5+x0) - (1.0/24.0)*t3*(0.5+x3)*ra1 - (1.0/24.0)*t3b*(0.5+x3b)*ra2
    C0_tau = (3.0/16.0)*(t1 + t4*rb) + (5.0/16.0)*(t2 + t5*rg) + (1.0/4.0)*(t2x2 + t5*x5*rg)
    C1_tau = -(1.0/8.0)*(t1*(0.5+x1) + t4*(0.5+x4)*rb) + (1.0/16.0)*(t2 + t5*rg) + (1.0/8.0)*(t2x2 + t5*x5*rg)
    C0_s = -(1.0/4.0)*t0*(0.5-x0) - (1.0/24.0)*t3*(0.5-x3)*ra1 - (1.0/24.0)*t3b*(0.5-x3b)*ra2
    C1_s = -(1.0/8.0)*t0 - (1.0/48.0)*t3*ra1 - (1.0/48.0)*t3b*ra2
    C0_T = eta_J * (-(1.0/8.0)*(t1*(0.5-x1) + t4*(0.5-x4)*rb) + (1.0/16.0)*(t2 + t5*rg) + (1.0/8.0)*(t2x2 + t5*x5*rg))
    C1_T = eta_J * (-(1.0/16.0)*(t1 + t4*rb) + (1.0/16.0)*(t2 + t5*rg))
    return dict(C0_rho=C0_rho, C1_rho=C1_rho, C0_tau=C0_tau, C1_tau=C1_tau,
                C0_s=C0_s, C1_s=C1_s, C0_T=C0_T, C1_T=C1_T)

def energy_density(edf, rn, rp, sn=0.0, sp=0.0):
    rho, rho1 = rn + rp, rn - rp
    s0, s1 = sn + sp, sn - sp
    rn_u, rn_d = 0.5*(rn+sn), 0.5*(rn-sn)
    rp_u, rp_d = 0.5*(rp+sp), 0.5*(rp-sp)
    c_kin = (3.0/5.0) * (6.0*np.pi**2)**(2.0/3.0)
    tau_nu, tau_nd = c_kin * max(rn_u, 0.0)**(5.0/3.0), c_kin * max(rn_d, 0.0)**(5.0/3.0)
    tau_pu, tau_pd = c_kin * max(rp_u, 0.0)**(5.0/3.0), c_kin * max(rp_d, 0.0)**(5.0/3.0)
    tau0, tau1 = (tau_nu + tau_nd) + (tau_pu + tau_pd), (tau_nu + tau_nd) - (tau_pu + tau_pd)
    T0, T1 = (tau_nu - tau_nd) + (tau_pu - tau_pd), (tau_nu - tau_nd) - (tau_pu - tau_pd)
    C = couplings(edf, rho)
    e_kin = (HBARC**2 / (2.0 * M_AVG)) * tau0
    e_pot = (C["C0_rho"]*rho**2 + C["C1_rho"]*rho1**2
             + C["C0_tau"]*rho*tau0 + C["C1_tau"]*rho1*tau1
             + C["C0_s"]*s0**2 + C["C1_s"]*s1**2
             + C["C0_T"]*s0*T0 + C["C1_T"]*s1*T1)
    return e_kin + e_pot

def eff_masses(edf, rn, rp):
    rho, rho1 = rn + rp, rn - rp
    C = couplings(edf, rho)
    hb2_2m = HBARC**2 / (2.0 * M_AVG)
    inv_mn = 1.0 + (1.0/hb2_2m) * (C["C0_tau"]*rho + C["C1_tau"]*rho1)
    inv_mp = 1.0 + (1.0/hb2_2m) * (C["C0_tau"]*rho - C["C1_tau"]*rho1)
    return 1.0/inv_mn, 1.0/inv_mp

def chem_pots(edf, rn, rp):
    h = 1e-6 * max(rn, rp, 1e-3)
    mun = (energy_density(edf, rn+h, rp) - energy_density(edf, rn-h, rp)) / (2.0*h)
    mup = (energy_density(edf, rn, rp+h) - energy_density(edf, rn, rp-h)) / (2.0*h)
    return mun, mup

def beta_eq_xp(edf, nb):
    def residual(xp):
        rn, rp = nb * (1.0 - xp), nb * xp
        mun, mup = chem_pots(edf, rn, rp)
        dmu = (mun - mup) + (M_N - M_P)
        if dmu <= M_E:
            return -rp
        kFe = np.sqrt(dmu**2 - M_E**2) / HBARC
        ne = kFe**3 / (3.0 * np.pi**2)
        nmu = (np.sqrt(dmu**2 - M_MU**2) / HBARC)**3 / (3.0 * np.pi**2) if dmu > M_MU else 0.0
        return (ne + nmu) - rp
    return brentq(residual, 1e-6, 0.45, xtol=1e-11)

def kTF2_leptons(rn, rp):
    if rp <= 0.0:
        return 0.0
    kFe_only = (3.0 * np.pi**2 * rp)**(1.0/3.0)
    mu_max = np.sqrt((HBARC * kFe_only)**2 + M_E**2)
    if mu_max <= M_MU:
        mu_e = mu_max
    else:
        def res(mu):
            kFe = np.sqrt(mu**2 - M_E**2) / HBARC
            kFm = np.sqrt(max(mu**2 - M_MU**2, 0.0)) / HBARC
            return (kFe**3 + kFm**3) / (3.0 * np.pi**2) - rp
        mu_e = brentq(res, M_MU, mu_max * 1.0001, xtol=1e-11)
    kFe = np.sqrt(max(mu_e**2 - M_E**2, 0.0)) / HBARC
    Ne = (mu_e * kFe) / (np.pi**2 * HBARC**2)
    Nmu = (mu_e * np.sqrt(mu_e**2 - M_MU**2) / HBARC) / (np.pi**2 * HBARC**2) if mu_e > M_MU else 0.0
    return 4.0 * np.pi * E2_HC * (Ne + Nmu)

def analytical_bulk_derivatives(edf, rn, rp):
    rho, rho1 = rn + rp, rn - rp
    kFn = (3.0 * np.pi**2 * rn)**(1.0/3.0) if rn > 0 else 0.0
    kFp = (3.0 * np.pi**2 * rp)**(1.0/3.0) if rp > 0 else 0.0
    tau0, tau1 = 0.6*(rn*kFn**2 + rp*kFp**2), 0.6*(rn*kFn**2 - rp*kFp**2)

    t0, t1, t2, t3 = edf["t0"], edf["t1"], edf["t2"], edf["t3"]
    x0, x1, x2, x3 = edf["x0"], edf["x1"], edf["x2"], edf["x3"]
    t2x2 = edf.get("t2x2", t2 * x2)
    a1 = edf["alpha"]
    t3b, x3b, a2 = edf["t3b"], edf["x3b"], edf["alpha2"]
    t4, x4, b = edf["t4"], edf["x4"], edf["beta"]
    t5, x5, g = edf["t5"], edf["x5"], edf["gamma"]

    def pow_d(p):
        if p == 0.0:
            return 1.0, 0.0, 0.0
        return rho**p, p * rho**(p - 1.0), p * (p - 1.0) * rho**(p - 2.0)

    ra1, dra1, d2ra1 = pow_d(a1)
    ra2, dra2, d2ra2 = pow_d(a2) if t3b != 0.0 else (0.0, 0.0, 0.0)
    rb, drb, d2rb = pow_d(b) if t4 != 0.0 else (0.0, 0.0, 0.0)
    rg, drg, d2rg = pow_d(g) if t5 != 0.0 else (0.0, 0.0, 0.0)

    C0_r  = (3.0/8.0)*t0 + (1.0/16.0)*t3*ra1 + (1.0/16.0)*t3b*ra2
    dC0_r = (1.0/16.0)*t3*dra1 + (1.0/16.0)*t3b*dra2
    d2C0_r= (1.0/16.0)*t3*d2ra1 + (1.0/16.0)*t3b*d2ra2

    C1_r  = -(1.0/4.0)*t0*(0.5+x0) - (1.0/24.0)*t3*(0.5+x3)*ra1 - (1.0/24.0)*t3b*(0.5+x3b)*ra2
    dC1_r = -(1.0/24.0)*t3*(0.5+x3)*dra1 - (1.0/24.0)*t3b*(0.5+x3b)*dra2
    d2C1_r= -(1.0/24.0)*t3*(0.5+x3)*d2ra1 - (1.0/24.0)*t3b*(0.5+x3b)*d2ra2

    c0_b, c0_g = (3.0/16.0)*t4, (5.0/16.0)*t5 + (1.0/4.0)*t5*x5
    c1_b, c1_g = -(1.0/8.0)*t4*(0.5+x4), (1.0/16.0)*t5 + (1.0/8.0)*t5*x5

    C0_t  = (3.0/16.0)*t1 + (5.0/16.0)*t2 + (1.0/4.0)*t2x2 + c0_b*rb + c0_g*rg
    dC0_t, d2C0_t = c0_b*drb + c0_g*drg, c0_b*d2rb + c0_g*d2rg
    C1_t  = -(1.0/8.0)*t1*(0.5+x1) + (1.0/16.0)*t2 + (1.0/8.0)*t2x2 + c1_b*rb + c1_g*rg
    dC1_t, d2C1_t = c1_b*drb + c1_g*drg, c1_b*d2rb + c1_g*d2rg

    E_00 = (2*C0_r + 4*rho*dC0_r + rho**2*d2C0_r) + rho1**2*d2C1_r + (2*dC0_t + rho*d2C0_t)*tau0 + rho1*d2C1_t*tau1
    E_01 = 2*rho1*dC1_r + dC1_t*tau1
    E_11 = 2*C1_r
    d2_rho = np.array([[E_00 - 2*E_01 + E_11, E_00 - E_11],
                       [E_00 - E_11,          E_00 + 2*E_01 + E_11]])

    dAp_dr, dAp_dr1 = (C0_t + rho*dC0_t) - rho1*dC1_t, -C1_t
    dAn_dr, dAn_dr1 = (C0_t + rho*dC0_t) + rho1*dC1_t, +C1_t
    v2a = np.array([[dAp_dr - dAp_dr1, dAp_dr + dAp_dr1],
                    [dAn_dr - dAn_dr1, dAn_dr + dAn_dr1]])
    v2b = v2a.T
    k2 = np.array([kFp**2, kFn**2])
    f_L0 = d2_rho + v2a * k2[:, None] + v2b * k2[None, :]

    C = couplings(edf, rho)
    g00, g01 = 2.0*(C["C0_s"] + C["C1_s"]), 2.0*(C["C0_s"] - C["C1_s"])
    CT_same, CT_diff = C["C0_T"] + C["C1_T"], C["C0_T"] - C["C1_T"]
    g_L0 = np.array([[g00 + 2.0*CT_same*kFp**2,          g01 + CT_diff*(kFp**2 + kFn**2)],
                     [g01 + CT_diff*(kFp**2 + kFn**2),   g00 + 2.0*CT_same*kFn**2]])

    mn_r, mp_r = eff_masses(edf, rn, rp)
    Nn = (mn_r * M_AVG * kFn) / (np.pi**2 * HBARC**2) if rn > 0 else 0.0
    Np = (mp_r * M_AVG * kFp) / (np.pi**2 * HBARC**2) if rp > 0 else 0.0
    return dict(d2_rho=d2_rho, v2a=v2a, v2b=v2b, f_L0=f_L0, g_L0=g_L0,
                f_pp=f_L0[0,0], f_np=f_L0[0,1], f_nn=f_L0[1,1],
                g_pp=g_L0[0,0], g_np=g_L0[0,1], g_nn=g_L0[1,1],
                Nn=Nn, Np=Np, mn_r=mn_r, mp_r=mp_r, kFn=kFn, kFp=kFp)

def saturation_properties(edf):
    def dEA(r):
        h = 1e-5
        return ((energy_density(edf, 0.5*(r+h), 0.5*(r+h))/(r+h))
                - (energy_density(edf, 0.5*(r-h), 0.5*(r-h))/(r-h))) / (2.0*h)
    r0 = brentq(dEA, 0.12, 0.20)
    ea0 = energy_density(edf, 0.5*r0, 0.5*r0) / r0
    h = 1e-4
    d2EA = (energy_density(edf, 0.5*(r0+h), 0.5*(r0+h))/(r0+h) - 2*ea0
            + energy_density(edf, 0.5*(r0-h), 0.5*(r0-h))/(r0-h)) / h**2
    Kinf = 9.0 * r0**2 * d2EA
    def S_sym(r):
        d = 1e-3
        return (energy_density(edf, 0.5*r*(1+d), 0.5*r*(1-d))/r - energy_density(edf, 0.5*r, 0.5*r)/r) / d**2
    J = S_sym(r0)
    L = 3.0 * r0 * (S_sym(r0+h) - S_sym(r0-h)) / (2.0*h)
    ms, _ = eff_masses(edf, 0.5*r0, 0.5*r0)
    _, mv = eff_masses(edf, r0, 0.0)
    ld = analytical_bulk_derivatives(edf, 0.5*r0, 0.5*r0)
    N_snm = ld["Nn"] + ld["Np"]
    F0  = 0.5 * N_snm * (ld["f_nn"] + ld["f_np"])
    F0p = 0.5 * N_snm * (ld["f_nn"] - ld["f_np"])
    G0  = 0.5 * N_snm * (ld["g_nn"] + ld["g_np"])
    G0p = 0.5 * N_snm * (ld["g_nn"] - ld["g_np"])
    return dict(rho0=r0, EA=ea0, Kinf=Kinf, J=J, L=L, ms=ms, mv=mv, F0=F0, F0p=F0p, G0=G0, G0p=G0p)

# =============================================================================
# Lindhard, Coupled (p,n) Landau RPA, Babu-Brown, and Full Skyrme RPA
# =============================================================================
def lindhard_all(q, kF, m_star_ratio):
    if kF <= 1e-12:
        return 0.0, 0.0, 0.0, 0.0, 0.0
    N0 = (m_star_ratio * M_AVG * kF) / (np.pi**2 * HBARC**2)
    qt = q / kF
    if qt < 1e-5:
        q2 = qt * qt
        q4 = q2 * q2
        p0 = -(1.0 - q2/12.0 - q4/240.0)
        p2 = -(1.0 - q2/6.0 + (17.0/1920.0)*q4)
        p2L = -1.0 / 3.0
        p4 = -(1.0 - (5.0/36.0)*q2)
    elif abs(qt - 2.0) < 1e-10:
        p0, p2, p2L, p4 = -0.5, -0.5, -1.0/3.0, -(240.0 - 32.0 + 48.0)/288.0
    else:
        logt = np.log(abs((2.0 + qt) / (2.0 - qt)))
        q2 = qt * qt
        f = 4.0 - q2
        p0 = -0.5 - (f / (8.0 * qt)) * logt
        p2 = -(12.0 - q2) / 16.0 - (f**2 / (64.0 * qt)) * logt
        p2L = -1.0 / 3.0
        p4 = -(240.0 - 8.0*q2 + 3.0*q2**2) / 288.0 - (f**3 / (384.0 * qt)) * logt
    p2T = 0.5 * (p2 - p2L)
    return N0 * p0, N0 * (kF**2) * p2, N0 * (kF**2) * p2L, N0 * (kF**2) * p2T, N0 * (kF**4) * p4

def skyrme_grad_couplings(edf, rho):
    t1, t2 = edf["t1"], edf["t2"]
    x1, x2 = edf["x1"], edf["x2"]
    t2x2 = edf.get("t2x2", t2 * x2)
    t4, x4, b = edf["t4"], edf["x4"], edf["beta"]
    t5, x5, g = edf["t5"], edf["x5"], edf["gamma"]
    W0 = edf["W0"]

    rb = rho**b if t4 != 0.0 else 0.0
    rg = rho**g if t5 != 0.0 else 0.0
    drb = b * rho**(b - 1.0) if (t4 != 0.0 and b != 0.0) else 0.0

    C0_Drho = -(9.0/64.0)*t1 + (5.0/64.0)*t2 + (1.0/16.0)*t2x2 - (3.0/32.0)*t4*rb
    C1_Drho = (3.0/32.0)*t1*(0.5 + x1) + (1.0/64.0)*t2 + (1.0/32.0)*t2x2 + (1.0/16.0)*t4*(0.5 + x4)*rb
    C0_grho = (3.0/64.0)*t4*rb - (5.0/64.0)*t5*rg - (1.0/16.0)*t5*x5*rg
    C1_grho = -(1.0/32.0)*t4*(0.5 + x4)*rb - (1.0/64.0)*t5*rg - (1.0/32.0)*t5*x5*rg
    dC0_Drho, dC1_Drho = -(3.0/32.0)*t4*drb, (1.0/16.0)*t4*(0.5 + x4)*drb

    C0_Ds_eff = (3.0/32.0)*(t1*(0.5-x1) + t4*(0.5-x4)*rb) + (1.0/64.0)*(t2 + t5*rg) + (1.0/32.0)*(t2x2 + t5*x5*rg)
    C1_Ds_eff = (3.0/64.0)*(t1 + t4*rb) + (1.0/64.0)*(t2 + t5*rg)
    return dict(C0_Drho=C0_Drho, C1_Drho=C1_Drho, C0_grho=C0_grho, C1_grho=C1_grho,
                dC0_Drho=dC0_Drho, dC1_Drho=dC1_Drho,
                C0_Ds_eff=C0_Ds_eff, C1_Ds_eff=C1_Ds_eff, C0_nJ=-0.75*W0, C1_nJ=-0.25*W0)

def landau_L0_rpa_pp(ld, q, include_coulomb=True, kTF2_lep=0.0, Z_p_bub=1.0, Z_n_bub=1.0):
    chi_p = -lindhard_all(q, ld["kFp"], ld["mp_r"])[0] * (Z_p_bub**2)
    chi_n = -lindhard_all(q, ld["kFn"], ld["mn_r"])[0] * (Z_n_bub**2)
    vC = (4.0 * np.pi * E2_HC / (q**2 + kTF2_lep)) if include_coulomb else 0.0
    eps_C = 1.0 + vC * chi_p
    Gamma_C = vC / eps_C if include_coulomb else 0.0

    denom_n0 = 1.0 + ld["f_nn"] * chi_n
    M0_n = (ld["f_np"]**2 * chi_n) / denom_n0
    fpp_t = ld["f_pp"] - M0_n
    V_S0 = fpp_t / (eps_C * (eps_C + fpp_t * chi_p)) - ld["f_pp"] / (eps_C**2)

    denom_n1 = 1.0 + ld["g_nn"] * chi_n
    M1_n = (ld["g_np"]**2 * chi_n) / denom_n1
    gpp_t = ld["g_pp"] - M1_n
    M1_p = (gpp_t**2 * chi_p) / (1.0 + gpp_t * chi_p)
    V_S1 = 3.0 * (M1_n + M1_p)
    return dict(V_tot=V_S0 + V_S1, V_S0=V_S0, V_S1=V_S1, Gamma_C=Gamma_C, eps_C=eps_C,
                M0_n=M0_n, M1_n=M1_n, fpp_t=fpp_t)

def babu_brown_anm(ld, q, Z_p=1.0, Z_n=1.0):
    """Coupled 2x2 (p,n) neutral-channel Babu-Brown (Zhang et al. 1602.04639 Eqs. 1-7)."""
    chi_p = -lindhard_all(q, ld["kFp"], ld["mp_r"])[0] * (Z_p**2)
    chi_n = -lindhard_all(q, ld["kFn"], ld["mn_r"])[0] * (Z_n**2)
    lam = np.diag([chi_p, chi_n])
    G0 = np.array([[ld["f_pp"], ld["f_np"]], [ld["f_np"], ld["f_nn"]]])
    G1 = np.array([[ld["g_pp"], ld["g_np"]], [ld["g_np"], ld["g_nn"]]])
    J0, J1 = G0.copy(), G1.copy()
    if np.linalg.det(np.eye(2) + lam @ J0) <= 0.05:
        J0 = np.maximum(G0, 0.0)
    for _ in range(600):
        Lam0 = np.linalg.solve(np.eye(2) + lam @ J0, lam)
        Lam1 = np.linalg.solve(np.eye(2) + lam @ J1, lam)
        A0, A1 = J0 @ Lam0 @ J0, J1 @ Lam1 @ J1
        J0_n, J1_n = G0 + 0.5*(A0 + 3.0*A1), G1 + 0.5*(A0 - A1)
        if np.max(np.abs(J0_n - J0)) + np.max(np.abs(J1_n - J1)) < 1e-10:
            J0, J1 = J0_n, J1_n
            break
        J0, J1 = 0.7*J0 + 0.3*J0_n, 0.7*J1 + 0.3*J1_n
    Lam0 = np.linalg.solve(np.eye(2) + lam @ J0, lam)
    Lam1 = np.linalg.solve(np.eye(2) + lam @ J1, lam)
    A0, A1 = J0 @ Lam0 @ J0, J1 @ Lam1 @ J1
    V_gmb = -A0[0, 0] + 3.0 * A1[0, 0]
    return dict(V_gmb=V_gmb, V_eq7=0.5*V_gmb, J0=J0, J1=J1)

def bare_ph_exact(edf, rn, rp, q, include_coulomb=True, kTF2_lep=0.0):
    rho, rho1 = rn + rp, rn - rp
    C = couplings(edf, rho)
    G = skyrme_grad_couplings(edf, rho)
    bd = analytical_bulk_derivatives(edf, rn, rp)
    d2_rho, v2a, v2b = bd["d2_rho"], bd["v2a"], bd["v2b"]

    g0_eff = G["C0_grho"] - G["C0_Drho"] - rho * G["dC0_Drho"]
    g1_eff = G["C1_grho"] - G["C1_Drho"]
    g_mix = -rho1 * G["dC1_Drho"]
    G_mat = np.array([[g0_eff + g1_eff - g_mix, g0_eff - g1_eff],
                      [g0_eff - g1_eff,         g0_eff + g1_eff + g_mix]])
    v1 = d2_rho - 0.25 * q**2 * (v2a + v2b) + 2.0 * q**2 * G_mat
    vC = 4.0 * np.pi * E2_HC / (q**2 + kTF2_lep) if include_coulomb else 0.0
    if include_coulomb:
        v1[0, 0] += vC

    v3 = -2.0 * np.array([[C["C0_tau"] + C["C1_tau"], C["C0_tau"] - C["C1_tau"]],
                          [C["C0_tau"] - C["C1_tau"], C["C0_tau"] + C["C1_tau"]]])
    v4 = np.array([
        [2.0*(C["C0_s"]+C["C1_s"]) - 0.5*q**2*(C["C0_T"]+C["C1_T"]) - 2.0*q**2*(G["C0_Ds_eff"]+G["C1_Ds_eff"]),
         2.0*(C["C0_s"]-C["C1_s"]) - 0.5*q**2*(C["C0_T"]-C["C1_T"]) - 2.0*q**2*(G["C0_Ds_eff"]-G["C1_Ds_eff"])],
        [2.0*(C["C0_s"]-C["C1_s"]) - 0.5*q**2*(C["C0_T"]-C["C1_T"]) - 2.0*q**2*(G["C0_Ds_eff"]-G["C1_Ds_eff"]),
         2.0*(C["C0_s"]+C["C1_s"]) - 0.5*q**2*(C["C0_T"]+C["C1_T"]) - 2.0*q**2*(G["C0_Ds_eff"]+G["C1_Ds_eff"])],
    ])
    v5 = np.array([[C["C0_T"] + C["C1_T"], C["C0_T"] - C["C1_T"]],
                   [C["C0_T"] - C["C1_T"], C["C0_T"] + C["C1_T"]]])
    v6 = -2.0 * v5
    v8 = np.array([[G["C0_nJ"] + G["C1_nJ"], G["C0_nJ"] - G["C1_nJ"]],
                   [G["C0_nJ"] - G["C1_nJ"], G["C0_nJ"] + G["C1_nJ"]]])
    return dict(v1=v1, v2a=v2a, v2b=v2b, v3=v3, v4=v4, v5=v5, v6=v6, v8=v8, vC=vC, bd=bd)

def full_skyrme_rpa_exact(edf, rn, rp, q, P2, include_coulomb=True, kTF2_lep=0.0, Z_p_bub=1.0, Z_n_bub=1.0):
    B = bare_ph_exact(edf, rn, rp, q, include_coulomb=include_coulomb, kTF2_lep=kTF2_lep)
    bd = B["bd"]
    v1, v2a, v2b, v3, v4, v5, v6, v8 = B["v1"], B["v2a"], B["v2b"], B["v3"], B["v4"], B["v5"], B["v6"], B["v8"]
    zp2, zn2 = Z_p_bub**2, Z_n_bub**2
    Pp0, Pp2, Pp2L, Pp2T, Pp4 = [zp2 * x for x in lindhard_all(q, bd["kFp"], bd["mp_r"])]
    Pn0, Pn2, Pn2L, Pn2T, Pn4 = [zn2 * x for x in lindhard_all(q, bd["kFn"], bd["mn_r"])]
    q2_safe = max(q**2, 1e-24)

    # Block 1: Time-even (S=0 density + SO)
    M0_even, Pi_even = np.zeros((6, 6)), np.zeros((6, 6))
    for a in range(2):
        ia = 3 * a
        Pi_a = (Pp0, Pp2, Pp2T, Pp4) if a == 0 else (Pn0, Pn2, Pn2T, Pn4)
        Pi_even[ia, ia], Pi_even[ia, ia+1], Pi_even[ia+1, ia], Pi_even[ia+1, ia+1] = Pi_a[0], Pi_a[1], Pi_a[1], Pi_a[3]
        Pi_even[ia+2, ia+2] = 2.0 * q2_safe * Pi_a[2]
        for b in range(2):
            ib = 3 * b
            M0_even[ia, ib], M0_even[ia, ib+1], M0_even[ia+1, ib] = v1[a, b], v2b[a, b], v2a[a, b]
            M0_even[ia, ib+2], M0_even[ia+2, ib] = v8[a, b], v8[a, b]
            M0_even[ia+2, ib+2] = v6[a, b] / (2.0 * q2_safe)
    A_even = np.eye(6) - M0_even @ Pi_even
    det_even = np.linalg.det(A_even)
    M_even = np.linalg.solve(A_even, M0_even)

    Gamma_even = M_even[0,0] + P2*(M_even[0,1] + M_even[1,0]) + P2**2 * M_even[1,1]
    Bare_even_nuc = (v1[0,0] - B["vC"]) + P2*(v2a[0,0] + v2b[0,0])
    vC = B["vC"]
    eps_C = 1.0 - vC * Pp0
    Gamma_C = vC / eps_C if include_coulomb else 0.0
    V_even_dens = (Gamma_even - Gamma_C) - Bare_even_nuc / (eps_C**2)

    Pi2T_mat = np.diag([Pp2T, Pn2T])
    v6_rpa = np.linalg.solve(np.eye(2) - v6 @ Pi2T_mat, v6)
    V_even_so = q2_safe * P2 * (M_even[2, 2] - v6_rpa[0, 0] / (2.0 * q2_safe))
    V_v6 = 3.0 * P2 * (v6_rpa[0, 0] - v6[0, 0])

    # Block 2: S=1 M=0
    M0_sL, Pi_sL = np.zeros((4, 4)), np.zeros((4, 4))
    for a in range(2):
        ia = 2 * a
        Pi_a = (Pp0, Pp2, Pp4) if a == 0 else (Pn0, Pn2, Pn4)
        Pi_sL[ia, ia], Pi_sL[ia, ia+1], Pi_sL[ia+1, ia], Pi_sL[ia+1, ia+1] = Pi_a[0], Pi_a[1], Pi_a[1], Pi_a[2]
        for b in range(2):
            ib = 2 * b
            M0_sL[ia, ib], M0_sL[ia, ib+1], M0_sL[ia+1, ib] = v4[a, b], v5[a, b], v5[a, b]
    A_sL = np.eye(4) - M0_sL @ Pi_sL
    det_sL = np.linalg.det(A_sL)
    dM_sL = np.linalg.solve(A_sL, M0_sL) - M0_sL
    V_s1_L = -(dM_sL[0, 0] + P2*(dM_sL[0, 1] + dM_sL[1, 0]) + P2**2 * dM_sL[1, 1])

    # Block 3: S=1 M=+-1 + transverse current
    M0_sT, Pi_sT = np.zeros((6, 6)), np.zeros((6, 6))
    for a in range(2):
        ia = 3 * a
        Pi_a = (Pp0, Pp2, Pp2T, Pp4) if a == 0 else (Pn0, Pn2, Pn2T, Pn4)
        Pi_sT[ia, ia], Pi_sT[ia, ia+1], Pi_sT[ia+1, ia], Pi_sT[ia+1, ia+1] = Pi_a[0], Pi_a[1], Pi_a[1], Pi_a[3]
        Pi_sT[ia+2, ia+2] = q2_safe * Pi_a[2]
        for b in range(2):
            ib = 3 * b
            M0_sT[ia, ib], M0_sT[ia, ib+1], M0_sT[ia+1, ib] = v4[a, b], v5[a, b], v5[a, b]
            M0_sT[ia, ib+2], M0_sT[ia+2, ib] = v8[a, b], v8[a, b]
            M0_sT[ia+2, ib+2] = v3[a, b] / q2_safe
    A_sT = np.eye(6) - M0_sT @ Pi_sT
    det_sT = np.linalg.det(A_sT)
    dM_sT = np.linalg.solve(A_sT, M0_sT) - M0_sT
    V_s1_T = -2.0 * (dM_sT[0, 0] + P2*(dM_sT[0, 1] + dM_sT[1, 0]) + P2**2 * dM_sT[1, 1])
    V_curr = -(q2_safe * P2) * dM_sT[2, 2]

    V_tot = V_even_dens + V_even_so + V_v6 + V_s1_L + V_s1_T + V_curr
    return dict(V_tot=V_tot, V_S0=V_even_dens, V_S1=V_s1_L + V_s1_T + V_v6,
                V_curr=V_curr, V_SO=V_even_so, Gamma_C=Gamma_C, eps_C=eps_C,
                det_even=det_even, det_sL=det_sL, det_sT=det_sT)

def fermi_surface_avg(edf, rn, rp, nq=24, Z_p_bub=1.0, Z_n_bub=1.0):
    ld = analytical_bulk_derivatives(edf, rn, rp)
    kFp = ld["kFp"]
    kTF2 = kTF2_leptons(rn, rp)
    xg, wg = leggauss(nq)
    qg = kFp * (xg + 1.0)
    wq = wg * qg / (2.0 * kFp)
    acc = {k: 0.0 for k in ["L0C", "FullC", "Full_S0", "Full_S1", "Full_curr", "Full_SO", "Gamma_C"]}
    for q, ww in zip(qg, wq):
        P2 = max(kFp**2 - 0.25*q**2, 0.0)
        r_l0c = landau_L0_rpa_pp(ld, q, True, kTF2, Z_p_bub, Z_n_bub)
        r_fc = full_skyrme_rpa_exact(edf, rn, rp, q, P2, True, kTF2, Z_p_bub, Z_n_bub)
        acc["L0C"] += ww * r_l0c["V_tot"]
        acc["FullC"] += ww * r_fc["V_tot"]
        acc["Full_S0"] += ww * r_fc["V_S0"]
        acc["Full_S1"] += ww * r_fc["V_S1"]
        acc["Full_curr"] += ww * r_fc["V_curr"]
        acc["Full_SO"] += ww * r_fc["V_SO"]
        acc["Gamma_C"] += ww * r_fc["Gamma_C"]
    acc["ld"] = ld
    acc["kTF"] = np.sqrt(kTF2)
    return acc

def find_thresholds(edf):
    q_scan = np.linspace(0.02, 1.0, 40)
    nt = None
    for nb in np.linspace(0.050, 0.140, 91):
        xp = beta_eq_xp(edf, nb)
        rn, rp = nb*(1.0-xp), nb*xp
        kTF2 = kTF2_leptons(rn, rp)
        if min(full_skyrme_rpa_exact(edf, rn, rp, q, 0.0, True, kTF2)["det_even"] for q in q_scan) > 0:
            nt = nb
            break
    if nt is not None and nt > 0.051:
        def f_det(nb):
            xp = beta_eq_xp(edf, nb)
            rn, rp = nb*(1.0-xp), nb*xp
            kTF2 = kTF2_leptons(rn, rp)
            return min(full_skyrme_rpa_exact(edf, rn, rp, q, 0.0, True, kTF2)["det_even"] for q in q_scan)
        nt = brentq(f_det, nt - 0.002, nt, xtol=1e-4)

    def f_pn_beta(nb):
        xp = beta_eq_xp(edf, nb)
        return analytical_bulk_derivatives(edf, nb*(1.0-xp), nb*xp)["f_np"]
    n0_star = brentq(f_pn_beta, 0.10, 0.45, xtol=1e-4) if f_pn_beta(0.10)*f_pn_beta(0.45) < 0 else None

    n_spin = None
    for nb in np.linspace(0.08, 0.36, 57):
        xp = beta_eq_xp(edf, nb)
        rn, rp = nb*(1.0-xp), nb*xp
        kFp = (3.0*np.pi**2*rp)**(1.0/3.0)
        qs = np.linspace(0.01, max(2.0*kFp, 1.2), 25)
        d_min = min(min(full_skyrme_rpa_exact(edf, rn, rp, q, 0.0, False)["det_sL"],
                        full_skyrme_rpa_exact(edf, rn, rp, q, 0.0, False)["det_sT"]) for q in qs)
        if d_min <= 0.0:
            n_spin = nb
            break

    n_lo = max(nt + 0.008, 0.095)
    n_hi = min(n_spin - 0.015, 0.32) if n_spin else 0.32
    def V_full_beta(nb):
        xp = beta_eq_xp(edf, nb)
        return fermi_surface_avg(edf, nb*(1.0-xp), nb*xp, nq=16)["FullC"]
    grid = np.linspace(n_lo, n_hi, 28)
    vals = [V_full_beta(x) for x in grid]
    n_c = None
    for i in range(len(grid)-1):
        if vals[i] < 0 and vals[i+1] > 0:
            n_c = brentq(V_full_beta, grid[i], grid[i+1], xtol=1e-4)
            break
    return dict(n_t=nt, n0_star=n0_star, n_spin=n_spin, n_c=n_c)

# =============================================================================
# Exact Argonne v18 1S0 Potential (2BF-only) & Nonsingular Rank-1 Khodel Solver
# =============================================================================
def av18_1s0_r(r, channel="pp"):
    r = np.asarray(r, dtype=float)
    x0, xa = AV18_MU0 * r, AV18_MUA * r
    cut = 1.0 - np.exp(-AV18_C_CUT * r**2)
    Y0 = (np.exp(-x0) / x0) * cut
    Ta = (1.0 + 3.0/xa + 3.0/xa**2) * (np.exp(-xa) / xa) * cut**2
    W = 1.0 / (1.0 + np.exp((r - AV18_R0) / AV18_A))
    v_ope = -AV18_F2_PI * (AV18_M_PI0 / AV18_M_PIC)**2 * AV18_M_PI0 * Y0
    if channel == "pp":
        I_c, P_c, Q_c = -11.27028, 3346.6874, 1859.5627
    else:
        I_c, P_c, Q_c = -11.27028, 3342.7664, 1857.4367
    return v_ope + I_c * Ta**2 + (P_c + xa * Q_c) * W

_x1, _w1 = leggauss(80)
_x2, _w2 = leggauss(80)
_R_GRID = np.concatenate([1.25*(_x1+1.0), 2.5 + 5.75*(_x2+1.0)])
_WR_GRID = np.concatenate([1.25*_w1, 5.75*_w2])
_VR_PP = av18_1s0_r(_R_GRID, "pp")
_VR_NN = av18_1s0_r(_R_GRID, "nn")

def build_k_mesh(kF, k_max=16.0, n_low=36, n_peak=52, n_mid=36, n_high=32):
    dk = min(0.25 * kF, 0.15)
    def gl_int(a, b, n):
        x, w = leggauss(n)
        return 0.5*(b-a)*x + 0.5*(b+a), 0.5*(b-a)*w
    k1, w1 = gl_int(0.0, max(kF - dk, 1e-4), n_low)
    s = max(1e-3, 0.01 * kF)
    umax = np.arcsinh(dk / s)
    u, wu = gl_int(-umax, umax, n_peak)
    k2, w2 = kF + s * np.sinh(u), wu * s * np.cosh(u)
    k3, w3 = gl_int(kF + dk, max(kF + dk + 0.5, 3.0), n_mid)
    k4, w4 = gl_int(max(kF + dk + 0.5, 3.0), k_max, n_high)
    return np.concatenate([k1, k2, k3, k4]), np.concatenate([w1, w2, w3, w4])

def av18_k_matrix(k_grid, channel="pp"):
    Vr = _VR_PP if channel == "pp" else _VR_NN
    J0 = np.sinc(np.outer(k_grid, _R_GRID) / np.pi)
    return 4.0 * np.pi * (J0 * (_WR_GRID * _R_GRID**2 * Vr)[None, :]) @ J0.T

def solve_av18_nonsing(kF, m_star_ratio=1.0, Z=1.0, V_add_fn=None, channel="pp", tol=1e-9):
    """Exact nonsingular rank-1 Khodel-Khodel-Clark BCS/Gorkov gap solver (AV18 2BF-only)."""
    k, w = build_k_mesh(kF)
    k_all = np.append(k, kF)
    V_all = av18_k_matrix(k_all, channel)
    if V_add_fn is not None:
        V_all = V_all + V_add_fn(k_all)
    V_kk, V_kf, V_ff, V_fk = V_all[:-1, :-1], V_all[:-1, -1], V_all[-1, -1], V_all[-1, :-1]
    M = AV18_M_P if channel == "pp" else AV18_M_N
    xi = (AV18_HBARC**2 / (2.0 * m_star_ratio * M)) * (k**2 - kF**2)
    wt = (Z**2 / (4.0 * np.pi**2)) * w * k**2
    u = np.exp(-0.25 * (k**2 - kF**2))
    W = V_kk - np.outer(V_kf, u)
    W_fk = V_fk - V_ff * u

    def get_psi_chi(dF, chi_in):
        E = np.sqrt(xi**2 + (dF * chi_in)**2) if dF > 0 else np.maximum(np.abs(xi), 1e-12)
        psi = np.linalg.solve(np.eye(len(k)) + W * (wt / E)[None, :], -V_kf)
        psi_F = -V_ff - np.sum(wt * W_fk * psi / E)
        if psi_F <= 1e-12:
            return psi_F, None
        return psi_F, psi / psi_F

    psi_F, chi = get_psi_chi(0.0, np.ones_like(k))
    if chi is None:
        return 0.0
    dF = 0.5
    for _ in range(35):
        def res(log_d):
            dd = np.exp(log_d)
            E = np.sqrt(xi**2 + (dd * chi)**2)
            return 1.0 - psi_F * np.sum(wt * u * chi / E)
        if res(-25.0) * res(4.0) > 0:
            return 0.0
        dF_new = np.exp(brentq(res, -25.0, 4.0, xtol=1e-11))
        psi_F_new, chi_new = get_psi_chi(dF_new, chi)
        if chi_new is None:
            return 0.0
        err = abs(dF_new - dF)/max(dF_new, 1e-12) + np.max(np.abs(chi_new - chi))
        dF, psi_F, chi = dF_new, psi_F_new, chi_new
        if err < tol:
            break
    return dF

def build_exact_q_swave_Vadd(edf, rn, rp, kFp, q_cut=1.5, add_direct_coulomb=False, Z_p_bub=1.0, Z_n_bub=1.0):
    """Exact s-wave projection V_ind,0(k,k') = [I(k+k') - I(|k-k'|)] / (2 k k') of regulated Full Skyrme RPA."""
    kTF2 = kTF2_leptons(rn, rp)
    q_max = max(q_cut * 1.8, 2.2 * kFp)
    q_grid = np.unique(np.concatenate([
        np.linspace(1e-5, min(2.2 * kFp, q_max), 64),
        np.linspace(min(2.2 * kFp, q_max), q_max, 36),
    ]))
    Vq = np.zeros_like(q_grid)
    for i, q in enumerate(q_grid):
        reg = np.exp(-(q / q_cut)**6)
        if reg < 1e-12:
            continue
        P2 = max(kFp**2 - 0.25 * q**2, 0.0)
        r = full_skyrme_rpa_exact(edf, rn, rp, q, P2, True, kTF2, Z_p_bub, Z_n_bub)
        v = r["V_tot"] + (r["Gamma_C"] if add_direct_coulomb else 0.0)
        Vq[i] = v * reg
    I_cs = CubicSpline(q_grid, q_grid * Vq, extrapolate=False).antiderivative()
    I_end, V0_val = float(I_cs(q_grid[-1])), float(Vq[0])

    def eval_I(q_arr):
        q_clip = np.clip(q_arr, q_grid[0], q_grid[-1])
        out = I_cs(q_clip)
        out = np.where(q_arr >= q_grid[-1], I_end, out)
        out = np.where(q_arr <= q_grid[0], 0.5 * (q_arr**2) * V0_val, out)
        return out

    def V_add(k_all):
        k1, k2 = k_all[:, None], k_all[None, :]
        denom = 2.0 * k1 * k2
        return np.where(denom > 1e-12, (eval_I(k1 + k2) - eval_I(np.abs(k1 - k2))) / np.where(denom > 1e-12, denom, 1.0), V0_val)
    return V_add

def _migdal_I_win(kF, m_star_ratio, Z, dF, win_frac):
    """Machine-precision adaptive sinh-quadrature evaluation of the Migdal window pairing integral."""
    m_eff = m_star_ratio * AV18_M_P
    dk = win_frac * kF
    s_df = (m_eff * max(dF, 1e-12)) / (AV18_HBARC**2 * kF)
    s = min(0.005 * kF, max(s_df, 1e-12 * kF))
    umax = np.arcsinh(dk / s)
    xu, wu = leggauss(96)
    ku = kF + s * np.sinh(umax * xu)
    wku = umax * wu * s * np.cosh(umax * xu)
    xi = (AV18_HBARC**2 / (2.0 * m_eff)) * (ku**2 - kF**2)
    return (Z**2 / (4.0 * np.pi**2)) * np.sum(wku * ku**2 / np.sqrt(xi**2 + dF**2))

def solve_gap_migdal_window(kF, m_star_ratio, Z, dV_ind, Delta_0, win_frac=0.15):
    """Migdal Fermi-surface window dressing (Guo et al. 1810.02709 Eqs. 4-5)."""
    if Delta_0 <= 1e-12:
        return 0.0, 0.0
    V0_eff = -1.0 / _migdal_I_win(kF, m_star_ratio, Z, Delta_0, win_frac)
    V_eff = V0_eff + dV_ind
    if V_eff >= -1e-6:
        return 0.0, V0_eff
    target = -1.0 / V_eff
    def res(log_d):
        return _migdal_I_win(kF, m_star_ratio, Z, np.exp(log_d), win_frac) - target
    if res(-35.0) < 0.0:
        return 0.0, V0_eff
    if res(4.0) > 0.0:
        return np.exp(4.0), V0_eff
    return np.exp(brentq(res, -35.0, 4.0, xtol=1e-11)), V0_eff

def migdal_fs_localized_Z(kF, m_star_ratio, D0_z1, Z, dV_ind, win_frac=0.50, dV_3bf=0.0):
    """
    Fermi-surface-localized Z_p treatment (matching 1810.02709 Eqs. 4-5 & Table I):
    - High-k ladder renormalization of bare AV18 (w_>) preserves Z(k)->1 -> yields V0_eff(Z=1).
    - Optional repulsive 3BF effective shift dV_3bf is added to form V0_base = V0_eff + dV_3bf.
    - Quasiparticle depletion Z^2 suppresses the Fermi-surface pairing loop (w_<) for both D0(Z) and Dp(Z).
    """
    V0_2bf = -1.0 / _migdal_I_win(kF, m_star_ratio, 1.0, D0_z1, win_frac)
    V0_base = V0_2bf + dV_3bf

    def solve_V(Vval, Zval):
        if Vval >= -1e-6:
            return 0.0
        target = -1.0 / Vval
        def res(ld):
            return _migdal_I_win(kF, m_star_ratio, Zval, np.exp(ld), win_frac) - target
        if res(-35.0) < 0.0:
            return 0.0
        if res(4.0) > 0.0:
            return np.exp(4.0)
        return np.exp(brentq(res, -35.0, 4.0, xtol=1e-11))

    D0_Z = solve_V(V0_base, Z)
    Dp_Z = solve_V(V0_base + dV_ind, Z)
    return D0_Z, Dp_Z, V0_base

def av18_scattering_length(channel="pp"):
    M = AV18_M_P if channel == "pp" else AV18_M_N
    dr = 0.002
    r_grid = np.arange(dr, 25.0 + dr, dr)
    f = (M / AV18_HBARC**2) * av18_1s0_r(r_grid, channel)
    f0 = (M / AV18_HBARC**2) * av18_1s0_r(np.array([1e-5]), channel)[0]
    u = np.zeros_like(r_grid)
    u[0], u[1] = dr + f0*dr**3/6.0, 2*dr + f0*(2*dr)**3/6.0
    c = dr**2 / 12.0
    for i in range(1, len(r_grid) - 1):
        u[i+1] = (2.0*(1.0 + 5.0*c*f[i])*u[i] - (1.0 - c*f[i-1])*u[i-1]) / (1.0 - c*f[i+1])
    return r_grid[-2] - u[-2] / ((u[-1] - u[-3]) / (2.0 * dr))


# =============================================================================
# VERIFICATION SUITES
# =============================================================================
def main():
    t0 = time.time()

    # -------------------------------------------------------------------------
    # SUITE 1: Exact Mathematical Identities & Published Benchmarks
    # -------------------------------------------------------------------------
    print("=" * 116)
    print("SUITE 1: MATHEMATICAL IDENTITIES, AV18 (2BF) BENCHMARK, PNM URBAN-RAMANAN & q->0 LANDAU CONSISTENCY")
    print("=" * 116)

    a_pp = av18_scattering_length("pp")
    a_nn = av18_scattering_length("nn")
    d_pp_peak = solve_av18_nonsing(0.84, 1.0, 1.0, channel="pp")
    d_nn_peak = solve_av18_nonsing(0.84, 1.0, 1.0, channel="nn")
    d_zero_cross = solve_av18_nonsing(0.70, 0.70, 1.0, channel="pp")
    print(f"  AV18 nuclear a_pp^N = {a_pp:.3f} fm (pub nucl-th/9408016 Table VIII: -17.164 fm), a_nn^N = {a_nn:.3f} fm")
    print(f"  AV18 (2BF) bare BCS peak (kF=0.84, m*=m, Z=1): Delta_pp = {d_pp_peak:.4f} MeV, Delta_nn = {d_nn_peak:.4f} MeV")
    print(f"  Nonsingular Khodel across V_AV18(kF,kF)=0 (kF=0.70, m*=0.70): Delta_pp = {d_zero_cross:.5f} MeV")
    assert abs(a_pp - (-17.164)) < 0.005
    assert abs(d_pp_peak - 2.9158) < 0.005 and abs(d_nn_peak - 3.0022) < 0.005
    assert 0.80 < d_zero_cross < 0.83

    xu, wu = leggauss(48)
    u = 0.5 * (xu + 1.0)
    du = 0.5 * wu
    kF_t = 0.6
    qg = 2.0 * kF_t * (1.0 - u**2)
    wq = 4.0 * u * (1.0 - u**2) * du
    N0_t = (M_AVG * kF_t) / (np.pi**2 * HBARC**2)
    gmb_num = sum(ww * (-lindhard_all(q, kF_t, 1.0)[0] / N0_t) for q, ww in zip(qg, wq))
    gmb_exact = (1.0 + 2.0 * np.log(2.0)) / 3.0
    print(f"  GMB Lindhard average: num={gmb_num:.12f}, exact=(1+2ln2)/3={gmb_exact:.12f}, diff={abs(gmb_num-gmb_exact):.2e}")
    assert abs(gmb_num - gmb_exact) < 1e-12

    for ename in ["SLy4", "LNS"]:
        edf = EDFS[ename]
        rn_t, rp_t = 0.08, 0.0
        mn_r, _ = eff_masses(edf, rn_t, rp_t)
        kFn = (3.0 * np.pi**2 * rn_t)**(1.0/3.0)
        q = 0.7 * kFn
        P2 = kFn**2 - 0.25 * q**2
        Pi0, Pi2, Pi2L, Pi2T, Pi4 = lindhard_all(q, kFn, mn_r)
        B = bare_ph_exact(edf, rn_t, rp_t, q, include_coulomb=False)
        v1_0, v2_0, v3_0 = B["v1"][1,1], B["v2a"][1,1], B["v3"][1,1]
        v4_0, v5_0, v6_0, v8_0 = B["v4"][1,1], B["v5"][1,1], B["v6"][1,1], B["v8"][1,1]
        phi2 = 1.0 / (1.0 - v2_0 * Pi2)
        phi3T = 1.0 / (1.0 - v3_0 * Pi2T)
        phi5 = 1.0 / (1.0 - v5_0 * Pi2)
        phi6T = 1.0 / (1.0 - v6_0 * Pi2T)
        phi_a = 1.0 / (1.0 - Pi0*(v1_0 + v2_0**2*Pi4 + 2.0*q**2*v8_0**2*Pi2T*phi6T)*phi2**2)
        phi_b = 1.0 / (1.0 - v4_0*Pi0 - 2.0*v5_0*Pi2 + v5_0**2*(Pi2**2 - Pi0*Pi4))
        phi_c = 1.0 / (1.0 - q**2*v8_0**2*Pi0*Pi2T*phi3T*phi_b)
        v1, v2, v6 = (phi_a - 1.0)/Pi0, v2_0*phi2*phi_a, v6_0*phi6T
        v10, v18 = v2_0**2*Pi0*phi2**2*phi_a, v8_0**2*Pi0*phi2**2*phi6T**2*phi_a
        v3, v4, v5 = (phi3T*phi_c - 1.0)/Pi2T, (phi_b*phi_c - phi5**2)/(Pi0*phi5**2), v5_0*phi_b*phi_c/phi5
        v7 = -(v8_0**2)*Pi2T*phi3T*phi_b**2*phi_c/phi5**2
        v12 = v5_0**2*Pi0*phi_b*phi_c
        v14 = -v5_0*v8_0**2*Pi0*Pi2T*phi3T*phi_b**2*phi_c/phi5
        v15 = -(v5_0*v8_0)**2*Pi0**2*Pi2T*phi3T*phi_b**2*phi_c
        V_ur = ((v1-v1_0) + 2*P2*(v2-v2_0) + P2**2*v10 + q**2*P2*v18 - P2*(v3-v3_0)
                - 3*(v4-v4_0) - 6*P2*(v5-v5_0) - 3*P2**2*v12 + 3*P2*(v6-v6_0)
                - q**2*v7 - 2*P2*q**2*v14 - P2**2*q**2*v15)
        V_mat = full_skyrme_rpa_exact(edf, 0.0, 0.08, q, P2, include_coulomb=False)["V_tot"]
        diff_ur = abs(V_ur - V_mat)
        print(f"  PNM Urban-Ramanan check ({ename:4s}, C^T={'0' if edf['eta_J']==0 else '!=0'}): analytic={V_ur:+.10f}, matrix={V_mat:+.10f}, diff={diff_ur:.2e}")
        assert diff_ur < 1e-11

    max_q0_diff = 0.0
    for ename, edf in EDFS.items():
        xp = beta_eq_xp(edf, 0.16)
        rn, rp = 0.16*(1.0-xp), 0.16*xp
        ld = analytical_bulk_derivatives(edf, rn, rp)
        qt = 1e-7
        r_L0 = landau_L0_rpa_pp(ld, qt, include_coulomb=False)
        r_full = full_skyrme_rpa_exact(edf, rn, rp, qt, ld["kFp"]**2, include_coulomb=False)
        B0 = bare_ph_exact(edf, rn, rp, qt, include_coulomb=False)
        Pi2T_m = np.diag([lindhard_all(qt, ld["kFp"], ld["mp_r"])[3], lindhard_all(qt, ld["kFn"], ld["mn_r"])[3]])
        dv6 = np.linalg.solve(np.eye(2) - B0["v6"] @ Pi2T_m, B0["v6"]) - B0["v6"]
        V_noL1 = r_full["V_S0"] + (r_full["V_S1"] - 3.0 * ld["kFp"]**2 * dv6[0, 0])
        max_q0_diff = max(max_q0_diff, abs(r_L0["V_tot"] - V_noL1))
    print(f"  Exact q->0 limit (Full-noL1 vs L=0 Schur RPA across all 9 EDFs): max_diff = {max_q0_diff:.2e}")
    assert max_q0_diff < 1e-10

    edf_b20 = EDFS["BSk20"]
    xp16 = beta_eq_xp(edf_b20, 0.16)
    rn16, rp16 = 0.16*(1-xp16), 0.16*xp16
    ld16 = analytical_bulk_derivatives(edf_b20, rn16, rp16)
    kTF2_16 = kTF2_leptons(rn16, rp16)
    q_chk = 0.35
    chi_p = -lindhard_all(q_chk, ld16["kFp"], ld16["mp_r"])[0]
    chi_n = -lindhard_all(q_chk, ld16["kFn"], ld16["mn_r"])[0]
    vC = 4.0 * np.pi * E2_HC / (q_chk**2 + kTF2_16)
    F_mat = np.array([[ld16["f_pp"] + vC, ld16["f_np"]], [ld16["f_np"], ld16["f_nn"]]])
    Gamma_mat = np.linalg.solve(np.eye(2) + F_mat @ np.diag([chi_p, chi_n]), F_mat)
    r_l0c = landau_L0_rpa_pp(ld16, q_chk, True, kTF2_16)
    lhs_id = Gamma_mat[0, 0] - r_l0c["Gamma_C"]
    rhs_id = r_l0c["fpp_t"] / (r_l0c["eps_C"] * (r_l0c["eps_C"] + r_l0c["fpp_t"] * chi_p))
    print(f"  Exact Coulomb dielectric identity: LHS={lhs_id:+.12f}, RHS={rhs_id:+.12f}, diff={abs(lhs_id-rhs_id):.2e}")
    assert abs(lhs_id - rhs_id) < 1e-12

    # -------------------------------------------------------------------------
    # SUITE 2: Calibration & Stability Thresholds Across All 9 Vetted EDFs
    # -------------------------------------------------------------------------
    print("\n" + "=" * 116)
    print("SUITE 2: ALL 9 VETTED EDF SATURATION PROPERTIES & STABILITY / CROSSOVER DENSITIES (fm^-3)")
    print("=" * 116)
    print(f"{'EDF':9s} {'rho0':>6s} {'E/A':>6s} {'Kinf':>5s} {'J':>5s} {'L':>5s} {'ms*':>5s} {'mv*':>5s} {'G0':>5s} {'G0p':>5s} | {'n_t':>6s} {'n0*':>6s} {'n_spin':>6s} {'n_c':>7s}")
    print("-" * 116)
    thresholds = {}
    for name, edf in EDFS.items():
        sp = saturation_properties(edf)
        th = find_thresholds(edf)
        th["sat"] = sp
        thresholds[name] = th
        s_spin = f"{th['n_spin']:.3f}" if th["n_spin"] else " >0.36"
        s_nc = f"{th['n_c']:.4f}" if th["n_c"] else "   none"
        s_n0 = f"{th['n0_star']:.3f}" if th["n0_star"] else "  none"
        print(f"{name:9s} {sp['rho0']:6.4f} {sp['EA']:6.2f} {sp['Kinf']:5.1f} {sp['J']:5.2f} {sp['L']:5.1f} {sp['ms']:5.3f} {sp['mv']:5.3f} {sp['G0']:+5.2f} {sp['G0p']:+5.2f} | {th['n_t']:6.4f} {s_n0:>6s} {s_spin:>6s} {s_nc:>7s}")

    assert abs(thresholds["LNS"]["sat"]["G0"] - 0.83) < 0.02 and abs(thresholds["LNS"]["sat"]["G0p"] - 0.14) < 0.03
    assert abs(thresholds["BSk19"]["sat"]["J"] - 30.0) < 0.05 and abs(thresholds["BSk20"]["sat"]["J"] - 30.0) < 0.05
    assert abs(thresholds["BSk21"]["sat"]["J"] - 30.0) < 0.05
    assert thresholds["BSk19"]["sat"]["L"] < thresholds["BSk20"]["sat"]["L"] < thresholds["BSk21"]["sat"]["L"]
    for sk in ["Skchi414", "Skchi450", "Skchi500"]:
        assert 0.080 < thresholds[sk]["n_t"] < 0.092
    for bsk in ["SLy4", "BSk19", "BSk20", "BSk21"]:
        assert thresholds[bsk]["n_spin"] is None
        assert 0.105 < thresholds[bsk]["n_c"] < 0.155

    # -------------------------------------------------------------------------
    # SUITE 3: Quantitative Dissection of arXiv:1810.02709 Table I (AV18+3BF+Z_p)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 116)
    print("SUITE 3: DISSECTION OF 1810.02709 TABLE I (AV18+3BF, Z_p=0.59-0.65), IMPLIED WINDOW w, 3BF SHIFT & BB RUNAWAY")
    print("=" * 116)
    implied_ws = []
    v3_per_rho = []
    for rho, kFp, ms, Z, V0t, D0_pub, Vt_pub, D_pub in TAB1_1810:
        Np = (ms * M_AVG * kFp) / (np.pi**2 * HBARC**2)
        dlnD = np.log(D_pub / D0_pub)
        pred = (2.0 / Z**2) * (1.0/abs(V0t) - 1.0/abs(Vt_pub))
        Vind_pub = (Vt_pub - V0t) / Np
        rel_err = abs(dlnD - pred) / dlnD

        # Extract implied Migdal window w from V0_tilde and D0_pub
        def res_w(w):
            _, V0_eff = solve_gap_migdal_window(kFp, ms, Z, 0.0, D0_pub, win_frac=w)
            return V0_eff - (V0t / Np)
        w_imp = brentq(res_w, 0.02, 0.95, xtol=1e-6)
        implied_ws.append(w_imp)
        D_mig, _ = solve_gap_migdal_window(kFp, ms, Z, Vind_pub, D0_pub, win_frac=w_imp)

        # Extract effective repulsive 3BF shift relative to AV18 (2BF-only, Z=1 high-k ladder) at w=0.50
        D0_2bf_z1 = solve_av18_nonsing(kFp, ms, 1.0)
        _, V0_2bf = solve_gap_migdal_window(kFp, ms, 1.0, 0.0, D0_2bf_z1, win_frac=0.50)
        V3_eff = (V0t / Np) - V0_2bf
        v3_per_rho.append(V3_eff / rho)
        print(f"  rho={rho:.2f} (Z={Z:.2f}): ln(D/D0)={dlnD:.3f} vs {pred:.3f} (err={100*rel_err:.1f}%), V_ind={Vind_pub:+.1f} MeV fm^3 | "
              f"implied w={w_imp:.3f} kF (D_mig={D_mig:.4f} vs pub {D_pub:.4f}) | V_3BF_eff={V3_eff:+.1f} ({V3_eff/rho:+.0f}*rho)")
        assert rel_err < 0.05
        assert 0.45 < w_imp < 0.55
        assert abs(D_mig - D_pub) / D_pub < 0.03

    # Direct dressing of 1810.02709 Table I (rho=0.10, 0.12) with Full Skyrme RPA at Table I's exact (kFp, m*, Z, w_imp)
    print("\n  Direct dressing of 1810.02709 Table I (exact AV18+3BF+Z_p baseline) with Full Skyrme RPA (Ward vs Z-damped):")
    for idx in (1, 2):
        rho, kFp, ms, Z, V0t, D0_pub, Vt_pub, D_pub = TAB1_1810[idx]
        w_imp = implied_ws[idx]
        rp = kFp**3 / (3.0 * np.pi**2)
        rn = rho - rp
        print(f"    rho={rho:.2f} (kFp={kFp:.3f}, m*={ms:.2f}, Z_p={Z:.2f}, D0={D0_pub:.4f} MeV, pub LNS-BB D={D_pub:.4f}, R={D_pub/D0_pub:.2f}):")
        for ename in ["LNS", "BSk20", "BSk21", "SLy4"]:
            edf = EDFS[ename]
            avg_w = fermi_surface_avg(edf, rn, rp, nq=24, Z_p_bub=1.0, Z_n_bub=1.0)
            avg_z = fermi_surface_avg(edf, rn, rp, nq=24, Z_p_bub=Z, Z_n_bub=0.88)
            dp_w, _ = solve_gap_migdal_window(kFp, ms, Z, avg_w["FullC"], D0_pub, win_frac=w_imp)
            dp_z, _ = solve_gap_migdal_window(kFp, ms, Z, avg_z["FullC"], D0_pub, win_frac=w_imp)
            print(f"      {ename:6s}: Ward <V>={avg_w['FullC']:+7.1f} -> D={dp_w:.4f} (R={dp_w/D0_pub:5.2f}) | "
                  f"Zdamp(Zp={Z:.2f},Zn=0.88) <V>={avg_z['FullC']:+7.1f} -> D={dp_z:.4f} (R={dp_z/D0_pub:5.2f})")

    # Neutral-only Babu-Brown runaway check at Z=1 on empirical-G0' EDF (BSk21 at nb=0.24)
    xp24_b21 = beta_eq_xp(EDFS["BSk21"], 0.24)
    ld24_b21 = analytical_bulk_derivatives(EDFS["BSk21"], 0.24*(1-xp24_b21), 0.24*xp24_b21)
    bb_b21 = babu_brown_anm(ld24_b21, 1e-6, 1.0, 1.0)
    Fnn_bare = ld24_b21["Nn"] * ld24_b21["f_nn"]
    Fnn_bb = ld24_b21["Nn"] * bb_b21["J0"][1, 1]
    print(f"\n  Neutral-only Babu-Brown (1602.04639 Eqs. 2-3) at Z=1 on BSk21 (nb=0.24): bare F0_nn={Fnn_bare:+.2f} -> dressed F0_nn={Fnn_bb:+.2f} (runaway!)")
    assert Fnn_bb > 20.0 * Fnn_bare

    # -------------------------------------------------------------------------
    # SUITE 4: Channel Decomposition & Hybrid AV18 (2BF-Only) Gaps Across EDFs
    # -------------------------------------------------------------------------
    print("\n" + "=" * 116)
    print("SUITE 4: PROTON 1S0 POLARIZATION ACROSS DENSITIES (HYBRID AV18 2BF-ONLY + SKYRME FULL RPA, Z_p=1.0)")
    print("  Shows channel decomposition, transverse-current share cur%=<cur>/<FullC>, Migdal R(w=0.15, w=0.50), Full-q (q_c=1.5)")
    print("=" * 116)
    results_s4 = {}
    for name in ["BSk19", "BSk20", "BSk21", "SLy4", "Skchi450", "LNS"]:
        edf = EDFS[name]
        th = thresholds[name]
        results_s4[name] = {}
        print(f"\n--- {name} (L={th['sat']['L']:.1f} MeV, n_t={th['n_t']:.4f}, n_c={th['n_c'] if th['n_c'] else 0:.4f}) ---")
        print(f"  {'nb':>4s} {'xp':>6s} {'kFp':>5s} {'mp*':>5s} | {'<L0C>':>7s} {'<FullC>':>7s} {'<S0>':>7s} {'<S1>':>6s} {'<cur>':>5s} {'cur%':>6s} {'<GC>':>5s} | {'D0':>5s} {'R_M.15':>6s} {'R_M.50':>6s} {'R_Fq15':>6s} {'D_M15C':>6s}")
        for nb in [0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.24, 0.28]:
            if nb <= th["n_t"] + 0.005:
                continue
            if th["n_spin"] and nb >= th["n_spin"] - 0.005:
                continue
            xp = beta_eq_xp(edf, nb)
            rn, rp = nb*(1.0-xp), nb*xp
            avg = fermi_surface_avg(edf, rn, rp, nq=24)
            kFp, mpr = avg["ld"]["kFp"], avg["ld"]["mp_r"]
            D0 = solve_av18_nonsing(kFp, mpr, 1.0)
            if D0 < 1e-4:
                continue
            D_m15, _ = solve_gap_migdal_window(kFp, mpr, 1.0, avg["FullC"], D0, win_frac=0.15)
            D_m50, _ = solve_gap_migdal_window(kFp, mpr, 1.0, avg["FullC"], D0, win_frac=0.50)
            D_m15c, _ = solve_gap_migdal_window(kFp, mpr, 1.0, avg["FullC"] + avg["Gamma_C"], D0, win_frac=0.15)
            vfn = build_exact_q_swave_Vadd(edf, rn, rp, kFp, q_cut=1.5)
            D_fq = solve_av18_nonsing(kFp, mpr, 1.0, V_add_fn=vfn) if nb >= 0.12 else float("nan")
            r_fq = D_fq / D0 if nb >= 0.12 else float("nan")
            cur_pct = (100.0 * avg["Full_curr"] / avg["FullC"]) if avg["FullC"] > 1.0 else float("nan")
            results_s4[name][nb] = dict(xp=xp, kFp=kFp, mpr=mpr, avg=avg, D0=D0,
                                        D_m15=D_m15, D_m50=D_m50, D_fq=D_fq, D_m15c=D_m15c,
                                        R_m15=D_m15/D0, R_m50=D_m50/D0, R_fq=r_fq, cur_pct=cur_pct)
            s_cur = f"{cur_pct:5.1f}%" if np.isfinite(cur_pct) else "   n/a"
            s_rfq = f"{r_fq:6.2f}" if nb >= 0.12 else "   n/a"
            print(f"  {nb:4.2f} {xp:6.4f} {kFp:5.3f} {mpr:5.3f} | {avg['L0C']:+7.1f} {avg['FullC']:+7.1f} {avg['Full_S0']:+7.1f} {avg['Full_S1']:+6.1f} {avg['Full_curr']:+5.1f} {s_cur} {avg['Gamma_C']:+5.1f} | {D0:5.3f} {D_m15/D0:6.2f} {D_m50/D0:6.2f} {s_rfq} {D_m15c:6.3f}")

    # Reconciled Suite 4 summary block & explicit assertions (prevents any text/table drift!)
    print("\n--- RECONCILED SUITE 4 SUMMARY STATISTICS (0.16-0.20 fm^-3, Z_p=1.0, AV18 2BF-only) ---")
    cur_shares_bsk = {}
    for n in ["BSk19", "BSk20", "BSk21"]:
        vals = [results_s4[n][nb]["cur_pct"] for nb in (0.16, 0.18, 0.20)]
        cur_shares_bsk[n] = (min(vals), max(vals), results_s4[n][0.20]["cur_pct"], results_s4[n][0.24]["cur_pct"])
        print(f"  Transverse-current share {n}: 0.16-0.20 range = {min(vals):.1f}%-{max(vals):.1f}% "
              f"(at 0.20: {results_s4[n][0.20]['cur_pct']:.1f}%; at 0.24: {results_s4[n][0.24]['cur_pct']:.1f}%)")
    all_bsk_cur = [results_s4[n][nb]["cur_pct"] for n in ("BSk19", "BSk20", "BSk21") for nb in (0.16, 0.18, 0.20)]
    all_mid_m15 = [(n, nb, 100.0*(results_s4[n][nb]["R_m15"] - 1.0)) for n in ("BSk19", "BSk20", "BSk21", "SLy4") for nb in (0.16, 0.18, 0.20)]
    all_mid_m50 = [(n, nb, 100.0*(results_s4[n][nb]["R_m50"] - 1.0)) for n in ("BSk19", "BSk20", "BSk21", "SLy4") for nb in (0.16, 0.18, 0.20)]
    all_mid_fq  = [(n, nb, 100.0*(results_s4[n][nb]["R_fq"]  - 1.0)) for n in ("BSk19", "BSk20", "BSk21", "SLy4") for nb in (0.16, 0.18, 0.20)]
    mild_m15 = max(all_mid_m15, key=lambda t: t[2])
    strg_m15 = min(all_mid_m15, key=lambda t: t[2])
    mild_m50 = max(all_mid_m50, key=lambda t: t[2])
    strg_m50 = min(all_mid_m50, key=lambda t: t[2])
    mild_fq  = max(all_mid_fq,  key=lambda t: t[2])
    strg_fq  = min(all_mid_fq,  key=lambda t: t[2])
    print(f"  BSk19-21 transverse-current share overall (0.16-0.20): {min(all_bsk_cur):.1f}% to {max(all_bsk_cur):.1f}%")
    print(f"  BSk19-21 & SLy4 Migdal shift (w=0.15, 0.16-0.20): {mild_m15[2]:+.1f}% ({mild_m15[0]}@{mild_m15[1]:.2f}) to {strg_m15[2]:+.1f}% ({strg_m15[0]}@{strg_m15[1]:.2f})")
    print(f"  BSk19-21 & SLy4 Migdal shift (w=0.50, 0.16-0.20): {mild_m50[2]:+.1f}% ({mild_m50[0]}@{mild_m50[1]:.2f}) to {strg_m50[2]:+.1f}% ({strg_m50[0]}@{strg_m50[1]:.2f})")
    print(f"  BSk19-21 & SLy4 Full-q shift (q_c=1.5, 0.16-0.20): {mild_fq[2]:+.1f}% ({mild_fq[0]}@{mild_fq[1]:.2f}) to {strg_fq[2]:+.1f}% ({strg_fq[0]}@{strg_fq[1]:.2f})")

    # Exact assertions matching reconciled numbers & reviewer checks
    assert 56.5 < results_s4["BSk20"][0.20]["cur_pct"] < 57.5
    assert 68.0 < results_s4["BSk21"][0.20]["cur_pct"] < 69.0
    assert -8.5 < mild_m15[2] < -7.5 and mild_m15[0] == "BSk21"
    assert -81.5 < strg_m15[2] < -80.5 and strg_m15[0] == "BSk19"

    # Controlled L-dependence across BSk19 -> BSk20 -> BSk21
    v10 = [results_s4[n][0.10]["avg"]["FullC"] for n in ["BSk19", "BSk20", "BSk21"]]
    assert v10[0] < v10[1] < v10[2] < 0.0 and v10[0] / v10[2] > 2.8
    for n in ["BSk19", "BSk20", "BSk21", "SLy4", "Skchi450", "LNS"]:
        red_pct = 100.0 * (1.0 - abs(results_s4[n][0.10]["avg"]["FullC"]) / abs(results_s4[n][0.10]["avg"]["L0C"]))
        assert 29.0 < red_pct < 59.0
    for n in ["BSk19", "BSk20", "BSk21", "SLy4"]:
        assert results_s4[n][0.10]["avg"]["FullC"] < 0.0
        assert results_s4[n][0.16]["avg"]["FullC"] > 0.0 and results_s4[n][0.20]["avg"]["FullC"] > 0.0

    # -------------------------------------------------------------------------
    # SUITE 5: Explicit Scale Sensitivity to q_c (Full-q) & Window w (Migdal)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 116)
    print("SUITE 5: SCALE SENSITIVITY TO CUTOFF q_c IN [0.8, 2.0] fm^-1 AND MIGDAL WINDOW w IN [0.05, 0.60] k_Fp")
    print("=" * 116)
    qc_grid = [0.8, 1.0, 1.2, 1.5, 1.8, 2.0]
    w_grid = [0.05, 0.10, 0.15, 0.25, 0.40, 0.50, 0.60]
    scale_res = {}
    for ename in ["BSk19", "BSk20", "BSk21", "SLy4", "Skchi450", "LNS"]:
        edf = EDFS[ename]
        scale_res[ename] = {}
        print(f"\n--- {ename} (Z_p=1.0, AV18 2BF-only) ---")
        for nb in [0.12, 0.16, 0.20]:
            xp = beta_eq_xp(edf, nb)
            rn, rp = nb*(1.0-xp), nb*xp
            avg = results_s4[ename][nb]["avg"]
            kFp, mpr, D0 = avg["ld"]["kFp"], avg["ld"]["mp_r"], results_s4[ename][nb]["D0"]
            kTF2 = kTF2_leptons(rn, rp)
            min_det = min(
                min(r["det_even"], r["det_sL"], r["det_sT"])
                for r in (full_skyrme_rpa_exact(edf, rn, rp, q, max(kFp**2 - 0.25*q**2, 0.0), True, kTF2)
                          for q in np.linspace(0.05, 2.2, 44))
            )
            r_qc = []
            for qc in qc_grid:
                vfn = build_exact_q_swave_Vadd(edf, rn, rp, kFp, q_cut=qc)
                r_qc.append(solve_av18_nonsing(kFp, mpr, 1.0, V_add_fn=vfn) / D0)
            r_w = [solve_gap_migdal_window(kFp, mpr, 1.0, avg["FullC"], D0, win_frac=w)[0] / D0 for w in w_grid]
            # On-shell preserving sub-range: q_c >= max(1.2, 2 k_Fp)
            r_qc_onshell = [r for qc, r in zip(qc_grid, r_qc) if qc >= max(1.2, 2.0*kFp - 0.05)]
            scale_res[ename][nb] = dict(r_qc=r_qc, r_w=r_w, r_qc_onshell=r_qc_onshell, min_det=min_det, kFp=kFp)
            flag = " [UV spin pole at q~1.8!]" if min_det <= 0 else ""
            print(f"  nb={nb:.2f} (2kFp={2*kFp:.2f}, <V>={avg['FullC']:+6.1f}, min_det={min_det:+.2f}){flag}:")
            print(f"    Full-q q_c=[0.8..2.0]: " + " ".join(f"{x:5.2f}" for x in r_qc)
                  + f"  | full [{min(r_qc):.2f}, {max(r_qc):.2f}], on-shell(>=2kF) [{min(r_qc_onshell):.2f}, {max(r_qc_onshell):.2f}]")
            print(f"    Migdal w=[0.05..0.60]: " + " ".join(f"{x:5.2f}" for x in r_w)
                  + f"  | full [{min(r_w):.2f}, {max(r_w):.2f}]  (w=0.50: {r_w[5]:.2f})")

    # Assert exact reviewer-checked sensitivity endpoints
    b20_12 = scale_res["BSk20"][0.12]["r_qc"]
    sly_16 = scale_res["SLy4"][0.16]["r_qc"]
    sly_20_w = scale_res["SLy4"][0.20]["r_w"]
    assert abs(b20_12[0] - 1.68) < 0.01 and abs(b20_12[-1] - 2.65) < 0.01
    assert abs(min(sly_16) - 0.15) < 0.01 and abs(max(sly_16) - 0.42) < 0.01
    assert abs(sly_20_w[0] - 0.81) < 0.01 and abs(sly_20_w[-1] - 0.06) < 0.01

    # Demonstrate Skyrme zero-range q^2 UV breakdown above q ~ 2.0 fm^-1
    print("\n  Zero-range Skyrme UV behavior of V_ind(q) at nb=0.20 fm^-3 (explaining necessity of q_c <= 2.0 fm^-1):")
    for ename in ["BSk20", "SLy4"]:
        edf = EDFS[ename]
        xp = beta_eq_xp(edf, 0.20)
        rn, rp = 0.20*(1-xp), 0.20*xp
        kFp = analytical_bulk_derivatives(edf, rn, rp)["kFp"]
        kTF2 = kTF2_leptons(rn, rp)
        qs = [0.6, 1.2, 1.5, 1.8, 2.0, 2.5]
        vs = [full_skyrme_rpa_exact(edf, rn, rp, q, max(kFp**2 - 0.25*q**2, 0.0), True, kTF2)["V_tot"] for q in qs]
        print(f"    {ename:5s} (2kFp={2*kFp:.2f}): " + "  ".join(f"q={q:.1f}: {v:+7.1f}" for q, v in zip(qs, vs)))
        assert abs(vs[-1]) > 1000.0  # spurious UV growth/pole above 2.0 fm^-1

    # -------------------------------------------------------------------------
    # SUITE 6: 2N+3N Benchmarks — Chiral EFT (1709.08793) & 3BF Sensitivity
    # -------------------------------------------------------------------------
    print("\n" + "=" * 116)
    print("SUITE 6A: CHIRAL EFT 2N+3N PROTON GAPS (1709.08793 Table II) + MATCHING Skchi FULL RPA (WITH w IN [0.05, 0.60])")
    print("=" * 116)
    for name in ["Skchi414", "Skchi450", "Skchi500"]:
        edf = EDFS[name]
        th = thresholds[name]
        print(f"\n--- {name} (n_t={th['n_t']:.4f}, n_spin={th['n_spin']:.3f}) ---")
        print(f"  {'nb':>4s} {'kFp':>5s} {'mp*':>5s} {'<FullC>':>7s} {'<GC>':>5s} | {'D0(e2)':>6s} {'R_nuc[0.05..0.60]':>20s} {'R_nuc(.15,.50)':>15s} | {'R_nuc+C[0.05..0.60]':>20s} {'R+C(.15,.50)':>13s}")
        for nb in [0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.22]:
            if nb <= th["n_t"] + 0.005 or nb >= th["n_spin"] - 0.015:
                continue
            xp = beta_eq_xp(edf, nb)
            rn, rp = nb*(1.0-xp), nb*xp
            avg = fermi_surface_avg(edf, rn, rp, nq=24)
            kFp, mpr = avg["ld"]["kFp"], avg["ld"]["mp_r"]
            d0_e2 = chiral_gap_eval((name, "e2"), kFp)
            if d0_e2 < 1e-4:
                continue
            mp_e2 = min(1.0, mpr * (CHIRAL_GAPS_1709[(name, "e2")]["mp_ref"] / CHIRAL_GAPS_1709[(name, "e1")]["mp_ref"]))
            rn_w = [solve_gap_migdal_window(kFp, mp_e2, 1.0, avg["FullC"], d0_e2, win_frac=w)[0] / d0_e2 for w in w_grid]
            rc_w = [solve_gap_migdal_window(kFp, mp_e2, 1.0, avg["FullC"] + avg["Gamma_C"], d0_e2, win_frac=w)[0] / d0_e2 for w in w_grid]
            print(f"  {nb:4.2f} {kFp:5.3f} {mpr:5.3f} {avg['FullC']:+7.1f} {avg['Gamma_C']:+5.1f} | {d0_e2:6.4f} "
                  f"[{min(rn_w):5.2f}, {max(rn_w):5.2f}] ({rn_w[2]:5.2f},{rn_w[5]:5.2f}) | "
                  f"[{min(rc_w):5.2f}, {max(rc_w):5.2f}] ({rc_w[2]:5.2f},{rc_w[5]:5.2f})")
            if name in ("Skchi414", "Skchi450") and nb == 0.14:
                assert 0.99 < min(rc_w) and max(rc_w) < 1.06  # robust across entire 12x window scan!

    print("\n" + "=" * 116)
    print("SUITE 6B: 3BF SENSITIVITY ESTIMATE ON AV18 (dV_3BF = +650*rho_n MeV fm^3 CALIBRATED TO 1810.02709 TABLE I, Z_p=1.0)")
    print("=" * 116)
    for ename in ["BSk20", "BSk21", "SLy4", "LNS"]:
        edf = EDFS[ename]
        print(f"\n--- {ename} (2BF-only vs 2BF+3BF_est at w=0.15 and w=0.50) ---")
        for nb in [0.12, 0.16, 0.20]:
            xp = beta_eq_xp(edf, nb)
            rn, rp = nb*(1.0-xp), nb*xp
            avg = results_s4[ename][nb]["avg"]
            kFp, mpr, D0_z1 = avg["ld"]["kFp"], avg["ld"]["mp_r"], results_s4[ename][nb]["D0"]
            dv3 = 650.0 * rn
            d0_2_15, dp_2_15, _ = migdal_fs_localized_Z(kFp, mpr, D0_z1, 1.0, avg["FullC"], win_frac=0.15, dV_3bf=0.0)
            d0_3_15, dp_3_15, _ = migdal_fs_localized_Z(kFp, mpr, D0_z1, 1.0, avg["FullC"], win_frac=0.15, dV_3bf=dv3)
            d0_2_50, dp_2_50, _ = migdal_fs_localized_Z(kFp, mpr, D0_z1, 1.0, avg["FullC"], win_frac=0.50, dV_3bf=0.0)
            d0_3_50, dp_3_50, _ = migdal_fs_localized_Z(kFp, mpr, D0_z1, 1.0, avg["FullC"], win_frac=0.50, dV_3bf=dv3)
            r2_15, r3_15 = dp_2_15/d0_2_15, dp_3_15/d0_3_15
            r2_50, r3_50 = dp_2_50/d0_2_50, dp_3_50/d0_3_50
            print(f"  nb={nb:.2f} dV3={dv3:+5.1f} <V>={avg['FullC']:+6.1f} | "
                  f"w=0.15: 2BF {d0_2_15:.3f}->{dp_2_15:.3f} (R={r2_15:.2f}) vs +3BF {d0_3_15:.3f}->{dp_3_15:.3f} (R={r3_15:.2f}) | "
                  f"w=0.50: 2BF {d0_2_50:.3f}->{dp_2_50:.3f} (R={r2_50:.2f}) vs +3BF {d0_3_50:.3f}->{dp_3_50:.3f} (R={r3_50:.2f})")
            if ename in ("BSk20", "BSk21", "SLy4") and nb in (0.16, 0.20):
                assert r3_50 < r2_50  # repulsive 3BF strictly amplifies mid-core screening suppression!

    # -------------------------------------------------------------------------
    # SUITE 7: Sensitivities to x_p and Sourced Z_p (0.59-0.70 vs 0.80-0.90)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 116)
    print("SUITE 7A: PROTON-FRACTION LOGARITHMIC SENSITIVITY S_xp = d ln(R)/d ln(x_p) AT w=0.15 AND w=0.50 (Z_p=1.0)")
    print("=" * 116)
    print(f"{'EDF':9s} {'nb':>4s} {'xp0':>6s} | {'<V(-20%)>':>9s} {'<V(0)>':>8s} {'<V(+20%)>':>9s} | {'S_xp(w=.15)':>11s} {'dlnDp(.15)':>10s} | {'S_xp(w=.50)':>11s} {'dlnDp(.50)':>10s}")
    for name in ["BSk19", "BSk20", "BSk21", "SLy4", "Skchi450"]:
        edf = EDFS[name]
        for nb in [0.12, 0.16, 0.20]:
            xp0 = beta_eq_xp(edf, nb)
            res15, res50, vs = [], [], []
            for fac in (0.8, 1.0, 1.2):
                xp = xp0 * fac
                rn, rp = nb*(1.0-xp), nb*xp
                avg = fermi_surface_avg(edf, rn, rp, nq=24)
                kFp, mpr = avg["ld"]["kFp"], avg["ld"]["mp_r"]
                D0 = solve_av18_nonsing(kFp, mpr, 1.0)
                Dp15, _ = solve_gap_migdal_window(kFp, mpr, 1.0, avg["FullC"], D0, win_frac=0.15)
                Dp50, _ = solve_gap_migdal_window(kFp, mpr, 1.0, avg["FullC"], D0, win_frac=0.50)
                vs.append(avg["FullC"])
                res15.append((Dp15, Dp15 / D0))
                res50.append((Dp50, Dp50 / D0))
            dlnx = np.log(1.2 / 0.8)
            s15 = (np.log(res15[2][1]) - np.log(res15[0][1])) / dlnx
            p15 = (np.log(res15[2][0]) - np.log(res15[0][0])) / dlnx
            if res50[0][0] > 1e-8 and res50[2][0] > 1e-8:
                s50_str = f"{(np.log(res50[2][1]) - np.log(res50[0][1])) / dlnx:+11.3f}"
                p50_str = f"{(np.log(res50[2][0]) - np.log(res50[0][0])) / dlnx:+10.3f}"
            else:
                s50_str, p50_str = "   quenched", "  quenched"
            print(f"{name:9s} {nb:4.2f} {xp0:6.4f} | {vs[0]:+9.1f} {vs[1]:+8.1f} {vs[2]:+9.1f} | {s15:+11.3f} {p15:+10.3f} | {s50_str} {p50_str}")

    print("\n" + "=" * 116)
    print("SUITE 7B: SOURCED Z_p SCAN — PUBLISHED BHF PROTON RANGE Z_p=0.59-0.70 (1810.02709, 1512.02746) vs 0.80-0.90 (1601.01600)")
    print("  Fermi-surface-localized Z_p (Z(k)->1 for high-k AV18 core ladder, matching 1810.02709) vs constant-Z(k) diagnostic")
    print("=" * 116)
    # First show constant-Z(k) artifact at 1810.02709 Table I vs Fermi-surface-localized Z_p
    d0_const_059 = solve_av18_nonsing(0.385, 0.90, 0.59)
    d0_fs_059, _, _ = migdal_fs_localized_Z(0.385, 0.90, solve_av18_nonsing(0.385, 0.90, 1.0), 0.59, 0.0, win_frac=0.50)
    print(f"  Diagnostic at 1810.02709 Tab I rho=0.08 (kFp=0.385, m*=0.90, Z_p=0.59, pub w/3BF D0=0.0157 MeV):")
    print(f"    Constant Z(k)=0.59 across all k in [0,16] fm^-1 -> AV18(2BF) D0 = {d0_const_059:.5f} MeV (unphysical core-ladder kill!)")
    print(f"    Fermi-surface-localized Z_p=0.59 (w=0.50)       -> AV18(2BF) D0 = {d0_fs_059:.5f} MeV (matches Tab I scale before 3BF)")
    assert d0_const_059 == 0.0 and 0.015 < d0_fs_059 < 0.025

    for name in ["BSk20", "BSk21", "SLy4"]:
        edf = EDFS[name]
        print(f"\n--- {name} (Fermi-surface-localized Z_p, AV18 2BF-only, Z_n_bub=0.86 from 1512.02746 for Zdamp) ---")
        print(f"  {'nb':>4s} {'w':>4s} {'Z_p':>4s} | {'D0(Z)':>7s} | {'Ward(Zb=1): <V> -> Dp (R)':>27s} | {'Zdamp: <V> -> Dp (R)':>24s} | {'lnR_W/lnR_1':>11s} {'1/Z_p^2':>7s}")
        for nb in [0.12, 0.16, 0.20]:
            xp = beta_eq_xp(edf, nb)
            rn, rp = nb*(1.0-xp), nb*xp
            avg_w = results_s4[name][nb]["avg"]
            kFp, mpr, D0_z1 = avg_w["ld"]["kFp"], avg_w["ld"]["mp_r"], results_s4[name][nb]["D0"]
            V = avg_w["FullC"]
            for wf in (0.15, 0.50):
                _, dp1, _ = migdal_fs_localized_Z(kFp, mpr, D0_z1, 1.0, V, win_frac=wf)
                lnR_1 = np.log(dp1 / D0_z1)
                for Z in (1.00, 0.85, 0.70, 0.65, 0.59):
                    d0z, dp_w, _ = migdal_fs_localized_Z(kFp, mpr, D0_z1, Z, V, win_frac=wf)
                    if d0z < 1e-6:
                        print(f"  {nb:4.2f} {wf:4.2f} {Z:4.2f} |  <1e-6  | (bare gap below 1e-6 MeV)")
                        continue
                    Zn_b = 1.0 if Z == 1.0 else (0.86 if Z <= 0.70 else min(1.0, Z + 0.08))
                    avg_z = fermi_surface_avg(edf, rn, rp, nq=24, Z_p_bub=Z, Z_n_bub=Zn_b)
                    _, dp_z, _ = migdal_fs_localized_Z(kFp, mpr, D0_z1, Z, avg_z["FullC"], win_frac=wf)
                    Rw = dp_w / d0z
                    Rz = dp_z / d0z
                    if Rw > 1e-8:
                        rat_str = f"{np.log(Rw) / lnR_1:11.3f}"
                    else:
                        rat_str = "   quenched"
                    print(f"  {nb:4.2f} {wf:4.2f} {Z:4.2f} | {d0z:7.4f} | {V:+6.1f} -> {dp_w:7.4f} ({Rw:5.2f}) | {avg_z['FullC']:+6.1f} -> {dp_z:6.4f} ({Rz:4.2f}) | {rat_str} {1.0/Z**2:7.3f}")
                    # Verify analytical 1/Z^2 weak-coupling scaling when both D0 and Dp are well in weak coupling
                    if name == "BSk20" and nb == 0.16 and wf == 0.15 and Z in (0.85, 0.70, 0.65):
                        obs = np.log(Rw) / lnR_1
                        assert abs(obs - 1.0/Z**2) / (1.0/Z**2) < 0.06

    elapsed = time.time() - t0
    print("\n" + "=" * 116)
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f}s (exit code 0).")
    print("=" * 116)

if __name__ == "__main__":
    main()
