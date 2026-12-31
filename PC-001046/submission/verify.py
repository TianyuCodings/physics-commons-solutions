#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-001046 (PC-1046):
"Identifiability, 0nubb-Leptogenesis Phase Alignment, Conditional Null-0nubb
Sign Regions, Two-Isotope Inversion Obstructions, and CP-Selection Theorems
for Testable Leptogenesis."

Dependencies: Python 3 standard library, numpy, scipy ONLY.
Zero network calls, zero local file I/O, deterministic execution (< 5 min).
Reproduces every theorem, identity, counterexample, boundary table, NME
uncertainty propagation, and benchmark reported in SOLUTION.md and CHANGES.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import zeta

# =============================================================================
# 0. PUBLISHED CONSTANTS, NuFIT 6.0 DATA, QKE RATES, 2024 chiEFT NMEs
# =============================================================================

M_Pl      = 1.2209e19                                     # GeV (Planck mass)
g_star    = 106.75                                        # SM relativistic d.o.f. at T_EW
M_Pl_star = M_Pl * math.sqrt(45.0 / (4.0 * math.pi**3 * g_star))
T_EW      = 131.7                                         # GeV (SM sphaleron freeze-out)
v_EW      = 174.1                                         # GeV (v = 246.2/sqrt(2))
m_Z       = 91.1876                                       # GeV
m_H       = 125.25                                        # GeV
G_F       = 1.1663788e-5                                  # GeV^-2
kappa     = 9.0 * float(zeta(3)) / math.pi**2
c_H       = math.pi**2 / (18.0 * float(zeta(3)))
YB_CONV   = (28.0 / 79.0) * (1.0 / 6.0) / ((2.0 * math.pi**2 / 45.0) * g_star)
YB_OBS    = 8.66e-11                                      # Planck 2018: (8.66 +/- 0.05)e-11

# Spectator susceptibility matrix C (2207.01651 Sec. 4 Eq. (4.5) / 2305.14427 Sec. 4 Eq. (4.5))
C_diag = 257.0 / 711.0
C_off  = 20.0  / 711.0

# Momentum-averaged relativistic rates (2207.01651 Table 1 / 2305.14427 Table 1 & Eq. (4.27))
g0_bar, g1_bar, g2_bar = 0.0091, 0.0051, -0.0022
s0_bar, s1_bar, s2_bar = 0.0434, 0.0086, -0.0165
om_M_bar = 8.75e-3

# NuFIT 6.0 (arXiv:2410.05380, Table 1, IC24 with SK-atm; IC19 w/o SK-atm NO delta = 177 deg)
# IC24 with SK-atm: NO delta = 212 (+26/-41) deg [1s: 171..238, 3s: 124..364];
#                   IO delta = 274 (+22/-25) deg [1s: 249..296, 3s: 201..335].
NUFIT6 = {
    'NO': dict(
        s12_2=0.308, s13_2=0.02215, s23_2=0.470,
        dm21_2=7.49e-5, dm3l_2=+2.513e-3,
        m1=0.0, m2=math.sqrt(7.49e-5), m3=math.sqrt(2.513e-3),
    ),
    'IO': dict(
        s12_2=0.308, s13_2=0.02231, s23_2=0.550,
        dm21_2=7.49e-5, dm3l_2=-2.484e-3,
        m1=math.sqrt(2.484e-3 - 7.49e-5), m2=math.sqrt(2.484e-3), m3=0.0,
    ),
}

# 2024 chiEFT 0nubb nuclear amplitudes (Dekens et al. 2402.07993; de Vries et al. 2407.10560 Table 1 & App. B)
ISOTOPES = {
    '76Ge':  dict(G01=2.2e-15, MFsd=-2.21, MGTap=-2.26, MGTpp=0.82,
                  MTap=-0.05, MTpp=0.02, ma=0.117, mb=0.218, md=0.139, M0=3.4),
    '136Xe': dict(G01=1.4e-14, MFsd=-1.94, MGTap=-1.99, MGTpp=0.74,
                  MTap=0.05,  MTpp=-0.02, ma=0.157, mb=0.221, md=0.146, M0=2.7),
}
g_A, V_ud, m_e_eV, m_pi, m_c = 1.27, 0.974, 0.51099895e6, 0.13957, 1.0
g_nu_NN0 = -1.01 / (0.19732698**2)     # GeV^-2
g1_NN    = (1.0 + 3.0 * g_A**2) / 4.0
g1_pipi  = 0.36
T12_KLZ800 = 3.8e26                    # yr (KamLAND-Zen 800, 90% CL)
T12_NEXO   = 3.8e28                    # yr (nEXO / LEGEND-1000 IO target)


# =============================================================================
# 1. CORE PHYSICS ROUTINES (PMNS, CONSISTENT SEESAW, chiEFT 0nubb, QKE SOLVER)
# =============================================================================

def pmns(ordering, delta, eta, osc_override=None):
    p = NUFIT6[ordering] if osc_override is None else osc_override
    s12, c12 = math.sqrt(p['s12_2']), math.sqrt(1.0 - p['s12_2'])
    s13, c13 = math.sqrt(p['s13_2']), math.sqrt(1.0 - p['s13_2'])
    s23, c23 = math.sqrt(p['s23_2']), math.sqrt(1.0 - p['s23_2'])
    U23 = np.array([[1, 0, 0], [0, c23, s23], [0, -s23, c23]], dtype=complex)
    U13 = np.array([[c13, 0, s13*np.exp(-1j*delta)], [0, 1, 0],
                    [-s13*np.exp(1j*delta), 0, c13]], dtype=complex)
    U12 = np.array([[c12, s12, 0], [-s12, c12, 0], [0, 0, 1]], dtype=complex)
    P   = np.diag([1.0, np.exp(1j*eta), 1.0])
    return U23 @ U13 @ U12 @ P

def light_pair(ordering, osc_override=None):
    p = NUFIT6[ordering] if osc_override is None else osc_override
    return (1, 2, p['m2'], p['m3']) if ordering == 'NO' else (0, 1, p['m1'], p['m2'])

def jarlskog(ordering, delta):
    p = NUFIT6[ordering]
    s12, c12 = math.sqrt(p['s12_2']), math.sqrt(1.0 - p['s12_2'])
    s13, c13 = math.sqrt(p['s13_2']), math.sqrt(1.0 - p['s13_2'])
    s23, c23 = math.sqrt(p['s23_2']), math.sqrt(1.0 - p['s23_2'])
    return c12 * s12 * c23 * s23 * (c13**2) * s13 * math.sin(delta)

def build_model(ordering, Mbar, mu, Rew, Imw, delta, eta, xi=1, osc_override=None):
    """
    Lagrangian-consistent 3+2 seesaw:
      L = -bar(L) Y tilde(Phi) N_R - (1/2) bar(N_R^c) M N_R + h.c.
      U_nu m_nu^d U_nu^T + Theta M Theta^T = 0,  Theta = +v_EW Y M^{-1}.
      Theta = i U_nu sqrt(m_nu^d) R(omega) M^{-1/2},  Y = (1/v_EW) Theta M.
    """
    M1, M2 = Mbar * (1.0 - 0.5 * mu), Mbar * (1.0 + 0.5 * mu)
    U = pmns(ordering, delta, eta, osc_override=osc_override)
    w = complex(Rew, Imw)
    cw, sw = np.cos(w), np.sin(w)
    a, b, ma, mb = light_pair(ordering, osc_override=osc_override)
    m_eV = np.zeros(3)
    m_eV[a], m_eV[b] = ma, mb
    R = np.zeros((3, 2), dtype=complex)
    R[a, 0], R[a, 1] = cw, sw
    R[b, 0], R[b, 1] = -xi * sw, xi * cw
    Theta = 1j * U @ np.diag(np.sqrt(m_eV * 1e-9)) @ R @ np.diag([1.0/math.sqrt(M1), 1.0/math.sqrt(M2)])
    Y = (1.0 / v_EW) * Theta @ np.diag([M1, M2])
    v_vec = U[:, a] * math.sqrt(ma) - 1j * U[:, b] * math.sqrt(mb)
    u_vec = U[:, a] * math.sqrt(ma) + 1j * U[:, b] * math.sqrt(mb)
    m_light = U[0, a]**2 * ma + U[0, b]**2 * mb
    chi_e = float(np.angle(u_vec[0] * np.conj(v_vec[0])))
    U2_vec = np.sum(np.abs(Theta)**2, axis=1)
    return dict(Y=Y, Theta=Theta, M1=M1, M2=M2, U=U, m_eV=m_eV,
                v=v_vec, u=u_vec, m_light=m_light, chi_e=chi_e, U2=U2_vec)

def alpha_s(mu_GeV):
    if mu_GeV <= 4.18:    nf, Lam = 4, 0.119
    elif mu_GeV <= 173.0: nf, Lam = 5, 0.087
    else:                 nf, Lam = 6, 0.043
    return 2.0 * math.pi / ((11.0 - 2.0 * nf / 3.0) * math.log(mu_GeV / Lam))

def eta_QCD(M_GeV, mu0=2.0):
    mb, mt = 4.18, 173.0
    if M_GeV <= mb:
        return (alpha_s(M_GeV) / alpha_s(mu0))**(6.0 / 25.0)
    if M_GeV <= mt:
        return ((alpha_s(mb) / alpha_s(mu0))**(6.0 / 25.0)
                * (alpha_s(M_GeV) / alpha_s(mb))**(6.0 / 23.0))
    return ((alpha_s(mb) / alpha_s(mu0))**(6.0 / 25.0)
            * (alpha_s(mt) / alpha_s(mb))**(6.0 / 23.0)
            * (alpha_s(M_GeV) / alpha_s(mt))**(2.0 / 7.0))

def _md_match_2GeV(iso, s_M0=1.0, s_mb=1.0, s_MFsd=1.0, s_gnu=1.0, s_g1NN=1.0):
    """Solve Dekens et al. (2402.07993 Eq. (4.3)) matching of g_nu^NN(m_i) to A^(9) at mu_0 = 2.0 GeV."""
    d = ISOTOPES[iso]
    mu0 = 2.0
    bracket = (5.0 / 6.0) * g1_pipi * (d['MGTpp'] + d['MTpp']) - (2.0 / g_A**2) * (s_g1NN * g1_NN) * (s_MFsd * d['MFsd'])
    A9_mu0 = -2.0 * (m_pi**2 / mu0**2) * bracket
    Mint_mu0 = (s_M0 * d['M0']) / (1.0 + mu0 / d['ma'] + (mu0 / (s_mb * d['mb']))**2)
    coeff = 2.0 * (m_pi**2) * (s_MFsd * d['MFsd']) / (g_A**2)
    gnu_needed = (-A9_mu0 - Mint_mu0) / coeff
    q = gnu_needed / (s_gnu * g_nu_NN0)
    sign_md2 = +1.0 if q > 0.0 else -1.0
    rhs = ((1.0 + sign_md2 * (mu0 / m_c)**2) / q) - 1.0
    abs_md = (mu0 / math.sqrt(rhs / (mu0 / m_c)**2)) if rhs > 1e-12 else 10.0
    return sign_md2, abs_md

_MD_MATCH_CENTRAL = {iso: _md_match_2GeV(iso)[1] for iso in ('136Xe', '76Ge')}

def A_chiEFT(M_GeV, iso, s_M0=1.0, s_mb=1.0, s_MFsd=1.0, s_gnu=1.0, s_g1NN=1.0, s_all=1.0):
    """2024 chiEFT 0nubb amplitude with smooth mu_0=2 GeV Dekens et al. matching under NME/LEC rescalings."""
    d = ISOTOPES[iso]
    if M_GeV < 2.0:
        Mint = (s_M0 * d['M0']) / (1.0 + M_GeV / d['ma'] + (M_GeV / (s_mb * d['mb']))**2)
        if s_M0 == 1.0 and s_mb == 1.0 and s_MFsd == 1.0 and s_gnu == 1.0 and s_g1NN == 1.0:
            sign_md2, md_eff = +1.0, d['md']
        else:
            sign_md2, abs_md_match = _md_match_2GeV(iso, s_M0=s_M0, s_mb=s_mb, s_MFsd=s_MFsd, s_gnu=s_gnu, s_g1NN=s_g1NN)
            md_eff = d['md'] * (abs_md_match / _MD_MATCH_CENTRAL[iso])
        gnu = (s_gnu * g_nu_NN0) * (1.0 + sign_md2 * (M_GeV / m_c)**2) / (
            1.0 + (M_GeV / m_c)**2 * (M_GeV / md_eff)**2)
        return s_all * (-Mint - 2.0 * gnu * (m_pi**2) * (s_MFsd * d['MFsd']) / (g_A**2))
    bracket = (5.0 / 6.0) * g1_pipi * (d['MGTpp'] + d['MTpp']) - (2.0 / g_A**2) * (s_g1NN * g1_NN) * (s_MFsd * d['MFsd'])
    return s_all * (-2.0 * eta_QCD(M_GeV) * (m_pi**2 / M_GeV**2) * bracket)

def compute_0nubb(Theta, M1, M2, m_light, iso='136Xe', **nme_kw):
    A0 = A_chiEFT(0.0, iso, **nme_kw)
    A1 = A_chiEFT(M1,  iso, **nme_kw)
    A2 = A_chiEFT(M2,  iso, **nme_kw)
    mbb_bar = m_light + (Theta[0, 0]**2 * (M1 * 1e9) * A1 + Theta[0, 1]**2 * (M2 * 1e9) * A2) / A0
    d = ISOTOPES[iso]
    rate = d['G01'] * (g_A**4) * ((V_ud**2) * abs(mbb_bar) / m_e_eV * abs(A0))**2
    return abs(mbb_bar), (1.0 / rate if rate > 0.0 else float('inf'))

def mbb_from_T12(T12, iso='136Xe'):
    d = ISOTOPES[iso]
    A0 = abs(A_chiEFT(0.0, iso))
    return m_e_eV / ((V_ud**2) * A0 * (g_A**2) * math.sqrt(d['G01'] * T12))

def one_loop_dm_ee_eV(Theta, M1, M2):
    """1-loop EW radiative neutrino-mass shift |delta m_ee^(1-loop)| in eV (Pilaftsis 1992; 2407.10560 Eq. (2.18), v_246 = sqrt(2)*v_EW)."""
    v_246 = math.sqrt(2.0) * v_EW
    def F_1L(M):
        return (M**3 / (4.0 * math.pi * v_246)**2) * (
            (3.0 * m_Z**2 / (M**2 - m_Z**2)) * math.log(M**2 / m_Z**2)
            + (m_H**2 / (M**2 - m_H**2)) * math.log(M**2 / m_H**2)
        )
    dm_GeV = Theta[0, 0]**2 * F_1L(M1) + Theta[0, 1]**2 * F_1L(M2)
    return abs(dm_GeV) * 1e9

def hnl_lifetime_approx_s(M_GeV, U2_tot):
    """Conservative upper bound on HNL lifetime tau_N (s) for BBN check (tau_N << 0.1 s)."""
    hbar_GeV_s = 6.582119569e-25
    Gamma_GeV = 8.0 * (G_F**2) * (M_GeV**5) * U2_tot / (192.0 * math.pi**3)
    return hbar_GeV_s / Gamma_GeV

def flavor_washout_W(m):
    """Integrated dimensionless flavor washout strength W_alpha up to x=1 (T=T_EW)."""
    scale = M_Pl_star / T_EW
    Y = m['Y']
    yyd = np.sum(np.abs(Y)**2, axis=1)
    ym2yd = np.abs(Y[:, 0])**2 * (m['M1'] / T_EW)**2 + np.abs(Y[:, 1])**2 * (m['M2'] / T_EW)**2
    return kappa * C_diag * scale * ((g1_bar - g2_bar) * yyd + (s1_bar - s2_bar) * ym2yd / 3.0)

def exact_M_and_S(ordering, delta):
    """Exact linear operator M(delta) and S(delta) in Theorem 1."""
    p = NUFIT6[ordering]
    s12, c12 = math.sqrt(p['s12_2']), math.sqrt(1.0 - p['s12_2'])
    s13, c13 = math.sqrt(p['s13_2']), math.sqrt(1.0 - p['s13_2'])
    s23, c23 = math.sqrt(p['s23_2']), math.sqrt(1.0 - p['s23_2'])
    cd, sd = math.cos(delta), math.sin(delta)
    if ordering == 'NO':
        m2, m3 = p['m2'], p['m3']
        Se  = m2 * s12**2 * c13**2 + m3 * s13**2
        Smu = m2 * (c12**2 * c23**2 + s12**2 * s23**2 * s13**2 - 2*c12*s12*c23*s23*s13*cd) + m3 * s23**2 * c13**2
        k = -2.0 * math.sqrt(m2 * m3)
        M = k * np.array([
            [s12 * c13 * s13 * cd,                                s12 * c13 * s13 * sd],
            [s23 * c13 * (c12 * c23 - s12 * s23 * s13 * cd),     -s23 * c13 * s12 * s23 * s13 * sd],
        ], dtype=float)
        return Se, Smu, M
    else:
        m1, m2 = p['m1'], p['m2']
        Se  = (m1 * c12**2 + m2 * s12**2) * c13**2
        Smu = (m1 * (s12**2 * c23**2 + c12**2 * s23**2 * s13**2 + 2*c12*s12*c23*s23*s13*cd)
             + m2 * (c12**2 * c23**2 + s12**2 * s23**2 * s13**2 - 2*c12*s12*c23*s23*s13*cd))
        k = +2.0 * math.sqrt(m1 * m2)
        c2_12 = c12**2 - s12**2
        M = k * np.array([
            [c12 * s12 * c13**2,                                                          0.0],
            [-(s12 * c12 * (c23**2 - s23**2 * s13**2) + c2_12 * c23 * s23 * s13 * cd),    c23 * s23 * s13 * sd],
        ], dtype=float)
        return Se, Smu, M

def two_isotope_ABtilde(Mbar, Ue2, m_light_abs, iso, **nme_kw):
    A0 = A_chiEFT(0.0, iso, **nme_kw)
    AM = A_chiEFT(Mbar, iso, **nme_kw)
    h  = 1e-5 * Mbar
    if Mbar < 2.0 and Mbar + h >= 2.0:
        Ap = (A_chiEFT(Mbar, iso, **nme_kw) - A_chiEFT(Mbar - h, iso, **nme_kw)) / h
    elif Mbar >= 2.0 and Mbar - h < 2.0:
        Ap = (A_chiEFT(Mbar + h, iso, **nme_kw) - A_chiEFT(Mbar, iso, **nme_kw)) / h
    else:
        Ap = (A_chiEFT(Mbar + h, iso, **nme_kw) - A_chiEFT(Mbar - h, iso, **nme_kw)) / (2.0 * h)
    A_I  = m_light_abs * abs(1.0 - AM / A0)
    Bt_I = 0.5 * Ue2 * (Mbar * 1e9) * abs(Mbar * Ap / A0)
    R_I  = abs(Mbar * Ap / (A0 - AM))
    return A_I, Bt_I, R_I, abs(A0)

def solve_qke(Y, M1, M2, x_end=1.0, phase_switch=150.0, rtol=1e-7, atol=1e-15, force_full=False):
    """
    Nonlinear momentum-averaged QKE solver in CP-split variables (dp = r_+ - I, r_-, mu_{B/3-L_a})
    from Hernandez, Lopez-Pavon, Rius, Sandner (2207.01651 / 2305.14427 Sec. 4, Eqs. (4.1)-(4.11)).
    """
    scale = M_Pl_star / T_EW
    g0, g1, g2 = g0_bar * scale, g1_bar * scale, g2_bar * scale
    s0, s1, s2 = s0_bar * scale, s1_bar * scale, s2_bar * scale
    om_th, om_M = (c_H / 8.0) * scale, om_M_bar * scale
    m1t, m2t = M1 / T_EW, M2 / T_EW
    m1t2, m2t2 = m1t * m1t, m2t * m2t
    mbart2 = 0.5 * (m1t2 + m2t2)

    YdY = Y.conj().T @ Y
    y00, y11 = float(np.real(YdY[0, 0])), float(np.real(YdY[1, 1]))
    y01r, y01i = float(np.real(YdY[0, 1])), float(np.imag(YdY[0, 1]))
    my00, my11, my01r, my01i = m1t2*y00, m2t2*y11, m1t*m2t*y01r, -m1t*m2t*y01i
    hv00, hv11 = (c_H / 2.0) * scale * m1t2, (c_H / 2.0) * scale * m2t2
    dw_vac = abs(hv11 - hv00)
    ht00, ht11, ht01r, ht01i = om_th*y00, om_th*y11, om_th*y01r, om_th*y01i
    hvm00, hvm11, hvm01r, hvm01i = om_M*mbart2*y00, om_M*mbart2*y11, om_M*mbart2*y01r, -om_M*mbart2*y01i

    a1_00  = np.real(Y[:, 0].conj() * Y[:, 0])
    a1_11  = np.real(Y[:, 1].conj() * Y[:, 1])
    a1_01r = np.real(Y[:, 0].conj() * Y[:, 1])
    a1_01i = np.imag(Y[:, 0].conj() * Y[:, 1])
    a2_00, a2_11, a2_01r, a2_01i = m1t2*a1_00, m2t2*a1_11, m1t*m2t*a1_01r, -m1t*m2t*a1_01i
    yyd_diag, ym2yd_diag = a1_00 + a1_11, a2_00 + a2_11

    rate_scale = g0 * (y00 + y11) + s0 * (my00 + my11)
    hth_scale  = (om_th + om_M * mbart2) * (y00 + y11)
    if force_full or dw_vac == 0.0:
        x_sw = float('inf')
    else:
        x_sw = max((3.0 * phase_switch / dw_vac)**(1.0 / 3.0),
                   math.sqrt(30.0 * max(rate_scale, hth_scale, 1.0) / dw_vac))

    def rhs_full(x, y):
        dp00, dp11, rp01r, rp01i, rm00, rm11, rm01r, rm01i, mB0, mB1, mB2 = y
        rp00, rp11 = dp00 + 1.0, dp11 + 1.0
        msum = mB0 + mB1 + mB2
        ml0 = -((C_diag - C_off) * mB0 + C_off * msum)
        ml1 = -((C_diag - C_off) * mB1 + C_off * msum)
        ml2 = -((C_diag - C_off) * mB2 + C_off * msum)
        x2 = x * x
        hre00, hre11 = x2 * (hv00 + hvm00) + ht00, x2 * (hv11 + hvm11) + ht11
        hre01, him01, dhre = x2 * hvm01r + ht01r, x2 * hvm01i + ht01i, hre00 - hre11
        g0r00, g0r11 = g0*y00 + x2*s0*my00, g0*y11 + x2*s0*my11
        g0r01, g0i01 = g0*y01r + x2*s0*my01r, g0*y01i + x2*s0*my01i
        ymu00  = ml0*a1_00[0]  + ml1*a1_00[1]  + ml2*a1_00[2]
        ymu11  = ml0*a1_11[0]  + ml1*a1_11[1]  + ml2*a1_11[2]
        ymu01r = ml0*a1_01r[0] + ml1*a1_01r[1] + ml2*a1_01r[2]
        ymu01i = ml0*a1_01i[0] + ml1*a1_01i[1] + ml2*a1_01i[2]
        mymu00, mymu11, mymu01r, mymu01i = m1t2*ymu00, m2t2*ymu11, m1t*m2t*ymu01r, -m1t*m2t*ymu01i
        g1r00, g1r11, g1r01, g1i01 = g1*ymu00 - x2*s1*mymu00, g1*ymu11 - x2*s1*mymu11, g1*ymu01r - x2*s1*mymu01r, g1*ymu01i - x2*s1*mymu01i
        g2r00, g2r11, g2r01, g2i01 = g2*ymu00 - x2*s2*mymu00, g2*ymu11 - x2*s2*mymu11, g2*ymu01r - x2*s2*mymu01r, g2*ymu01i - x2*s2*mymu01i
        drp00  = -2*hre01*rp01i + 2*him01*rm01r - g0r00*dp00 - g0r01*rp01r - g0i01*rm01i - g2r00*rm00 - g2r01*rm01r - g2i01*rp01i
        drp11  = +2*hre01*rp01i - 2*him01*rm01r - g0r11*dp11 - g0r01*rp01r - g0i01*rm01i - g2r11*rm11 - g2r01*rm01r - g2i01*rp01i
        drp01r =  dhre*rp01i + him01*(rm11 - rm00) - 0.5*(g0r00 + g0r11)*rp01r - 0.5*g0r01*(dp00 + dp11) - 0.5*(g2r00 + g2r11)*rm01r - 0.5*g2r01*(rm00 + rm11)
        drp01i = -(dhre*rp01r + hre01*(dp11 - dp00)) - 0.5*(g0r00 + g0r11)*rp01i - 0.5*g0i01*(rm00 + rm11) + g1i01 - 0.5*(g2r00 + g2r11)*rm01i - 0.5*g2i01*(rp00 + rp11)
        drm00  = -2*hre01*rm01i + 2*him01*rp01r - g0r00*rm00 - g0r01*rm01r - g0i01*rp01i + g1r00 - g2r00*rp00 - g2r01*rp01r - g2i01*rm01i
        drm11  = +2*hre01*rm01i - 2*him01*rp01r - g0r11*rm11 - g0r01*rm01r - g0i01*rp01i + g1r11 - g2r11*rp11 - g2r01*rp01r - g2i01*rm01i
        drm01r =  dhre*rm01i + him01*(dp11 - dp00) - 0.5*(g0r00 + g0r11)*rm01r - 0.5*g0r01*(rm00 + rm11) + g1r01 - 0.5*(g2r00 + g2r11)*rp01r - 0.5*g2r01*(rp00 + rp11)
        drm01i = -(dhre*rm01r + hre01*(rm11 - rm00)) - 0.5*(g0r00 + g0r11)*rm01i - 0.5*g0i01*(dp00 + dp11) - 0.5*(g2r00 + g2r11)*rp01i - 0.5*g2i01*(rm00 + rm11)
        dmu = [
            -kappa * (g0*(a1_00[a]*rm00 + a1_11[a]*rm11 + 2*a1_01r[a]*rm01r + 2*a1_01i[a]*rp01i)
                      - x2*s0*(a2_00[a]*rm00 + a2_11[a]*rm11 + 2*a2_01r[a]*rm01r + 2*a2_01i[a]*rp01i)
                      - ml*(g1*yyd_diag[a] + x2*s1*ym2yd_diag[a])
                      + g2*ml*(a1_00[a]*rp00 + a1_11[a]*rp11 + 2*a1_01r[a]*rp01r + 2*a1_01i[a]*rm01i)
                      + x2*s2*ml*(a2_00[a]*rp00 + a2_11[a]*rp11 + 2*a2_01r[a]*rp01r + 2*a2_01i[a]*rm01i))
            for a, ml in ((0, ml0), (1, ml1), (2, ml2))
        ]
        return [drp00, drp11, drp01r, drp01i, drm00, drm11, drm01r, drm01i, dmu[0], dmu[1], dmu[2]]

    def rhs_dec(x, y7):
        dp00, dp11, rm00, rm11, mB0, mB1, mB2 = y7
        rp00, rp11 = dp00 + 1.0, dp11 + 1.0
        msum = mB0 + mB1 + mB2
        ml0 = -((C_diag - C_off) * mB0 + C_off * msum)
        ml1 = -((C_diag - C_off) * mB1 + C_off * msum)
        ml2 = -((C_diag - C_off) * mB2 + C_off * msum)
        x2 = x * x
        hre00, hre11 = x2 * (hv00 + hvm00) + ht00, x2 * (hv11 + hvm11) + ht11
        hre01, him01, dhre = x2 * hvm01r + ht01r, x2 * hvm01i + ht01i, hre00 - hre11
        g0r00, g0r11 = g0*y00 + x2*s0*my00, g0*y11 + x2*s0*my11
        g0r01, g0i01 = g0*y01r + x2*s0*my01r, g0*y01i + x2*s0*my01i
        ymu00  = ml0*a1_00[0]  + ml1*a1_00[1]  + ml2*a1_00[2]
        ymu11  = ml0*a1_11[0]  + ml1*a1_11[1]  + ml2*a1_11[2]
        ymu01r = ml0*a1_01r[0] + ml1*a1_01r[1] + ml2*a1_01r[2]
        ymu01i = ml0*a1_01i[0] + ml1*a1_01i[1] + ml2*a1_01i[2]
        mymu00, mymu11, mymu01r, mymu01i = m1t2*ymu00, m2t2*ymu11, m1t*m2t*ymu01r, -m1t*m2t*ymu01i
        g1r00, g1r11, g1r01, g1i01 = g1*ymu00 - x2*s1*mymu00, g1*ymu11 - x2*s1*mymu11, g1*ymu01r - x2*s1*mymu01r, g1*ymu01i - x2*s1*mymu01i
        g2r00, g2r11, g2r01, g2i01 = g2*ymu00 - x2*s2*mymu00, g2*ymu11 - x2*s2*mymu11, g2*ymu01r - x2*s2*mymu01r, g2*ymu01i - x2*s2*mymu01i
        damp = 0.5 * (g0r00 + g0r11)
        denom = damp * damp + dhre * dhre
        sp_r = him01*(rm11 - rm00) - 0.5*g0r01*(dp00 + dp11) - 0.5*g2r01*(rm00 + rm11)
        sp_i = -hre01*(dp11 - dp00) - 0.5*g0i01*(rm00 + rm11) + g1i01 - 0.5*g2i01*(rp00 + rp11)
        rp01r, rp01i = (damp*sp_r + dhre*sp_i) / denom, (damp*sp_i - dhre*sp_r) / denom
        sm_r = him01*(dp11 - dp00) - 0.5*g0r01*(rm00 + rm11) + g1r01 - 0.5*g2r01*(rp00 + rp11)
        sm_i = -hre01*(rm11 - rm00) - 0.5*g0i01*(dp00 + dp11) - 0.5*g2i01*(rm00 + rm11)
        rm01r, rm01i = (damp*sm_r + dhre*sm_i) / denom, (damp*sm_i - dhre*sm_r) / denom
        drp00 = -2*hre01*rp01i + 2*him01*rm01r - g0r00*dp00 - g0r01*rp01r - g0i01*rm01i - g2r00*rm00 - g2r01*rm01r - g2i01*rp01i
        drp11 = +2*hre01*rp01i - 2*him01*rm01r - g0r11*dp11 - g0r01*rp01r - g0i01*rm01i - g2r11*rm11 - g2r01*rm01r - g2i01*rp01i
        drm00 = -2*hre01*rm01i + 2*him01*rp01r - g0r00*rm00 - g0r01*rm01r - g0i01*rp01i + g1r00 - g2r00*rp00 - g2r01*rp01r - g2i01*rm01i
        drm11 = +2*hre01*rm01i - 2*him01*rp01r - g0r11*rm11 - g0r01*rm01r - g0i01*rp01i + g1r11 - g2r11*rp11 - g2r01*rp01r - g2i01*rm01i
        dmu = [
            -kappa * (g0*(a1_00[a]*rm00 + a1_11[a]*rm11 + 2*a1_01r[a]*rm01r + 2*a1_01i[a]*rp01i)
                      - x2*s0*(a2_00[a]*rm00 + a2_11[a]*rm11 + 2*a2_01r[a]*rm01r + 2*a2_01i[a]*rp01i)
                      - ml*(g1*yyd_diag[a] + x2*s1*ym2yd_diag[a])
                      + g2*ml*(a1_00[a]*rp00 + a1_11[a]*rp11 + 2*a1_01r[a]*rp01r + 2*a1_01i[a]*rm01i)
                      + x2*s2*ml*(a2_00[a]*rp00 + a2_11[a]*rp11 + 2*a2_01r[a]*rp01r + 2*a2_01i[a]*rm01i))
            for a, ml in ((0, ml0), (1, ml1), (2, ml2))
        ]
        return [drp00, drp11, drm00, drm11, dmu[0], dmu[1], dmu[2]]

    y0 = [-1.0, -1.0] + [0.0] * 9
    atol11 = [1e-10] * 4 + [atol] * 7
    atol7  = [1e-10] * 2 + [atol] * 5
    if x_sw >= x_end:
        sol = solve_ivp(rhs_full, (0.0, x_end), y0, method='DOP853', rtol=rtol, atol=atol11)
        assert sol.success, f"ODE failed: {sol.message}"
        mu_fin = sol.y[8:11, -1]
    else:
        sol1 = solve_ivp(rhs_full, (0.0, x_sw), y0, method='DOP853', rtol=rtol, atol=atol11)
        assert sol1.success, f"ODE phase 1 failed: {sol1.message}"
        y1 = sol1.y[:, -1]
        y7_0 = [y1[0], y1[1], y1[4], y1[5], y1[8], y1[9], y1[10]]
        sol2 = solve_ivp(rhs_dec, (x_sw, x_end), y7_0, method='Radau', rtol=rtol, atol=atol7)
        assert sol2.success, f"ODE phase 2 failed: {sol2.message}"
        mu_fin = sol2.y[4:7, -1]
    return float(YB_CONV * np.sum(mu_fin)), mu_fin


# --- Top-level worker functions for deterministic multiprocessing ---

def _worker_benchmark(args):
    name, ordering, Mbar, mu, Imw, d_deg, eta, note = args
    delta = math.radians(d_deg)
    Rew_grid8 = np.linspace(0.0, math.pi, 8, endpoint=False)
    ybs = []
    for rw in Rew_grid8:
        m = build_model(ordering, Mbar, mu, float(rw), Imw, delta, eta)
        yb, _ = solve_qke(m['Y'], m['M1'], m['M2'])
        ybs.append(yb)
    ybs = np.array(ybs)
    c_s = float(np.mean(ybs * np.sin(2.0 * Rew_grid8)) * 2.0)
    c_c = float(np.mean(ybs * np.cos(2.0 * Rew_grid8)) * 2.0)
    YBmax = math.hypot(c_s, c_c)
    psi   = math.atan2(c_c, c_s)
    harm_res = float(np.max(np.abs(ybs - YBmax * np.sin(2.0 * Rew_grid8 + psi)))) / YBmax

    m0 = build_model(ordering, Mbar, mu, 0.0, Imw, delta, eta)
    chi_e = m0['chi_e']
    Delta_signed = ((psi - chi_e + math.pi) % (2.0 * math.pi)) - math.pi
    Delta_mod    = ((psi - chi_e + 0.5 * math.pi) % math.pi) - 0.5 * math.pi
    P_sign = (2.0 / math.pi) * math.asin(abs(math.sin(Delta_mod)))

    Rew_fun  = (-0.5 * chi_e) % math.pi
    Rew_peak = (0.5 * (math.pi - chi_e)) % math.pi
    mf = build_model(ordering, Mbar, mu, Rew_fun,  Imw, delta, eta)
    mp = build_model(ordering, Mbar, mu, Rew_peak, Imw, delta, eta)
    m_min_xe, T_max_xe = compute_0nubb(mf['Theta'], mf['M1'], mf['M2'], mf['m_light'], '136Xe')
    m_max_xe, T_min_xe = compute_0nubb(mp['Theta'], mp['M1'], mp['M2'], mp['m_light'], '136Xe')
    YB_fun_qke, _ = solve_qke(mf['Y'], mf['M1'], mf['M2'])

    A_Xe, Bt_Xe, _, _ = two_isotope_ABtilde(Mbar, float(m0['U2'][0]), abs(m0['m_light']), '136Xe')
    B_Xe = mu * Bt_Xe
    dm1L = one_loop_dm_ee_eV(mf['Theta'], mf['M1'], mf['M2'])
    tauN = hnl_lifetime_approx_s(Mbar, float(np.sum(m0['U2'])))
    W = flavor_washout_W(m0)
    f = m0['U2'] / np.sum(m0['U2'])

    # Funnel edge check if accessible under nEXO/LEGEND-1000
    mbb_nexo = mbb_from_T12(T12_NEXO, '136Xe')
    cos_min = (A_Xe**2 + B_Xe**2 - mbb_nexo**2) / (2.0 * A_Xe * B_Xe) if B_Xe > 0 else 2.0
    yb_edges = None
    lam_max = None
    if abs(cos_min) < 1.0:
        lam_max = math.acos(cos_min)
        yb_edges = []
        for lam in (-lam_max, 0.0, +lam_max):
            rw = (0.5 * (lam - chi_e)) % math.pi
            me = build_model(ordering, Mbar, mu, rw, Imw, delta, eta)
            ybe, _ = solve_qke(me['Y'], me['M1'], me['M2'])
            yb_edges.append(ybe)
    return dict(
        name=name, ordering=ordering, Mbar=Mbar, mu=mu, Imw=Imw, d_deg=d_deg, delta=delta, eta=eta, note=note,
        Ue2=float(m0['U2'][0]), f=f, W=W, chi_e=chi_e, YBmax=YBmax, psi=psi, harm_res=harm_res,
        Delta_signed=Delta_signed, Delta_mod=Delta_mod, P_sign=P_sign, A_Xe=A_Xe, B_Xe=B_Xe,
        YB_fun=YB_fun_qke, T_min_xe=T_min_xe, T_max_xe=T_max_xe, m_min_xe=m_min_xe, m_max_xe=m_max_xe,
        dm1L=dm1L, m_light_abs=abs(m0['m_light']), tauN=tauN, lam_max=lam_max, yb_edges=yb_edges,
    )

def _worker_qke_harm(args):
    """Fast 2-point harmonic solve at Rew = 0, pi/4 (valid to O(1e-4))."""
    Mbar, mu, Imw, d_deg, eta = args
    delta = math.radians(d_deg)
    m0 = build_model('IO', Mbar, mu, 0.0, Imw, delta, eta)
    m4 = build_model('IO', Mbar, mu, 0.25 * math.pi, Imw, delta, eta)
    yb0, _ = solve_qke(m0['Y'], m0['M1'], m0['M2'])
    yb4, _ = solve_qke(m4['Y'], m4['M1'], m4['M2'])
    YBmax = math.hypot(yb0, yb4)
    psi   = math.atan2(yb0, yb4)
    chi_e = m0['chi_e']
    Ds = ((psi - chi_e + math.pi) % (2.0 * math.pi)) - math.pi
    Dm = ((psi - chi_e + 0.5 * math.pi) % math.pi) - 0.5 * math.pi
    return YBmax, Ds, Dm, m0

def _worker_find_crit_M(args):
    """Bisect Imw_crit(M) where |Delta_mod| = lam_max_env = arcsin(m_lim/A_Xe), refining mu via exact compute_0nubb when mu > 0.05."""
    Mbar, d_deg, eta, imw_lo, imw_hi = args
    mbb_nexo = mbb_from_T12(T12_NEXO, '136Xe')
    delta = math.radians(d_deg)
    def eval_iw(Imw):
        m_ref = build_model('IO', Mbar, 1e-3, 0.0, Imw, delta, eta)
        A_Xe, Bt_Xe, _, _ = two_isotope_ABtilde(Mbar, float(m_ref['U2'][0]), abs(m_ref['m_light']), '136Xe')
        B_env = math.sqrt(max(1e-12, A_Xe**2 - mbb_nexo**2))
        mu_env = B_env / Bt_Xe
        lam_env = math.asin(min(1.0, mbb_nexo / A_Xe))
        if mu_env > 0.05:
            # Refine mu_c by exact compute_0nubb at Rew_fun so |m_bb^Xe| < m_lim holds beyond O(mu)
            rw_f = (-0.5 * m_ref['chi_e']) % math.pi
            grid = np.linspace(max(1e-4, 0.65 * A_Xe / Bt_Xe), min(1.4, 1.15 * A_Xe / Bt_Xe), 21)
            mvals = [compute_0nubb(*((lambda mm: (mm['Theta'], mm['M1'], mm['M2'], mm['m_light'], '136Xe'))(
                build_model('IO', Mbar, float(mt), rw_f, Imw, delta, eta))))[0] for mt in grid]
            mu_c = float(grid[int(np.argmin(mvals))])
            mu_env = mu_c * math.sqrt(max(0.0, 1.0 - (mbb_nexo / A_Xe)**2))
        YBmax, Ds, Dm, m0 = _worker_qke_harm((Mbar, mu_env, Imw, d_deg, eta))
        return abs(Dm) - lam_env, mu_env, lam_env, YBmax, Ds, Dm, m0

    lo, hi = imw_lo, imw_hi
    assert eval_iw(lo)[0] < 0.0 and eval_iw(hi)[0] > 0.0, f"Bracket failed for M={Mbar}, eta={eta}"
    for _ in range(10):  # precision < 0.001 in Imw
        mid = 0.5 * (lo + hi)
        if eval_iw(mid)[0] > 0.0:
            hi = mid
        else:
            lo = mid
    _, mu_env, lam_env, YBmax, Ds, Dm, m0 = eval_iw(hi)
    W = flavor_washout_W(m0)
    return dict(
        Mbar=Mbar, eta=eta, Imw_crit=hi, mu_env=mu_env, lam_env=lam_env,
        Ue2_crit=float(m0['U2'][0]), Utot2_crit=float(np.sum(m0['U2'])),
        Me2Imw_crit=Mbar * math.exp(2.0 * hi), W_mid=sorted(W)[1], W_slow=sorted(W)[0], YBmax=YBmax,
    )

def _worker_env_scan(args):
    """Evaluate funnel sign & YB range over [-lam_env, +lam_env] at (Mbar, Imw, d_deg, eta)."""
    Mbar, Imw, d_deg, eta = args
    mbb_nexo = mbb_from_T12(T12_NEXO, '136Xe')
    m_ref = build_model('IO', Mbar, 1e-3, 0.0, Imw, math.radians(d_deg), eta)
    A_Xe, Bt_Xe, _, _ = two_isotope_ABtilde(Mbar, float(m_ref['U2'][0]), abs(m_ref['m_light']), '136Xe')
    B_env = math.sqrt(max(1e-12, A_Xe**2 - mbb_nexo**2))
    mu_env = B_env / Bt_Xe
    lam_env = math.asin(min(1.0, mbb_nexo / A_Xe))
    YBmax, Ds, Dm, m0 = _worker_qke_harm((Mbar, mu_env, Imw, d_deg, eta))
    lams = np.linspace(-lam_env, lam_env, 101)
    ybs = YBmax * np.sin(lams + Ds)
    f = m0['U2'] / np.sum(m0['U2'])
    W = flavor_washout_W(m0)
    return dict(
        Mbar=Mbar, Imw=Imw, d_deg=d_deg, eta=eta, mu=mu_env, f=f, W=W,
        lam_env=lam_env, Ds=Ds, Dm=Dm, YBmax=YBmax,
        yb_lo=float(np.min(ybs)), yb_c=YBmax * math.sin(Ds), yb_hi=float(np.max(ybs)),
    )

def _worker_certified_edge(args):
    """Exact compute_0nubb + direct QKE worst-case Y_B check on joint-box boundaries and counterexamples."""
    tag, Mbar, d_deg, eta, W_target, Imw_fixed, want_min, osc = args
    mbb_nexo = mbb_from_T12(T12_NEXO, '136Xe')
    delta = math.radians(d_deg)
    if Imw_fixed is not None:
        Imw = Imw_fixed
    else:
        m_tmp = build_model('IO', Mbar, 1e-3, 0.0, 3.0, delta, eta, osc_override=osc)
        W3 = sorted(flavor_washout_W(m_tmp))[1]
        Imw = 3.0 + 0.5 * math.log(W_target / W3)
    m_ref = build_model('IO', Mbar, 1e-3, 0.0, Imw, delta, eta, osc_override=osc)
    chi_e = m_ref['chi_e']
    rw_f = (-0.5 * chi_e) % math.pi
    A_Xe, Bt_Xe, _, _ = two_isotope_ABtilde(Mbar, float(m_ref['U2'][0]), abs(m_ref['m_light']), '136Xe')
    mu_lin = A_Xe / Bt_Xe
    if mu_lin < 0.04:
        mu_c = mu_lin
    else:
        grid = np.linspace(max(1e-4, 0.65 * mu_lin), min(1.4, 1.15 * mu_lin), 25)
        mvals = [compute_0nubb(*((lambda mm: (mm['Theta'], mm['M1'], mm['M2'], mm['m_light'], '136Xe'))(
            build_model('IO', Mbar, float(mt), rw_f, Imw, delta, eta, osc_override=osc))))[0] for mt in grid]
        mu_c = float(grid[int(np.argmin(mvals))])
    mu_env = mu_c * math.sqrt(max(0.0, 1.0 - (mbb_nexo / A_Xe)**2))
    m0 = build_model('IO', Mbar, mu_env, 0.0, Imw, delta, eta, osc_override=osc)
    m4 = build_model('IO', Mbar, mu_env, 0.25 * math.pi, Imw, delta, eta, osc_override=osc)
    yb0, _ = solve_qke(m0['Y'], m0['M1'], m0['M2'])
    yb4, _ = solve_qke(m4['Y'], m4['M1'], m4['M2'])
    YBmax = math.hypot(yb0, yb4)
    psi   = math.atan2(yb0, yb4)
    Dm    = ((psi - chi_e + 0.5 * math.pi) % math.pi) - 0.5 * math.pi
    W     = flavor_washout_W(m0)
    f     = m0['U2'] / np.sum(m0['U2'])
    lam_est = math.asin(min(0.999, mbb_nexo / max(1e-9, A_Xe)))
    rews = (rw_f + np.linspace(-1.35 * 0.5 * lam_est, 1.35 * 0.5 * lam_est, 61)) % math.pi
    yb_lo_est, yb_hi_est = +1e30, -1e30
    pt_lo = pt_hi = None
    for mt in (mu_env, mu_c):
        for rw in rews:
            mm = build_model('IO', Mbar, mt, float(rw), Imw, delta, eta, osc_override=osc)
            mv, _ = compute_0nubb(mm['Theta'], mm['M1'], mm['M2'], mm['m_light'], '136Xe')
            if mv < mbb_nexo:
                est = YBmax * math.sin(2.0 * float(rw) + psi)
                if est < yb_lo_est:
                    yb_lo_est = est; pt_lo = (mt, float(rw))
                if est > yb_hi_est:
                    yb_hi_est = est; pt_hi = (mt, float(rw))
    # Direct exact QKE evaluation at both extremal allowed points
    m_lo = build_model('IO', Mbar, pt_lo[0], pt_lo[1], Imw, delta, eta, osc_override=osc)
    m_hi = build_model('IO', Mbar, pt_hi[0], pt_hi[1], Imw, delta, eta, osc_override=osc)
    yb_lo, _ = solve_qke(m_lo['Y'], m_lo['M1'], m_lo['M2'])
    yb_hi, _ = solve_qke(m_hi['Y'], m_hi['M1'], m_hi['M2'])
    if yb_lo > yb_hi:
        yb_lo, yb_hi = yb_hi, yb_lo
    return dict(tag=tag, Mbar=Mbar, d_deg=d_deg, eta=eta, Imw=Imw, want_min=want_min,
                W_mid=sorted(W)[1], f=f, Dm=Dm, YBmax=YBmax, yb_lo=yb_lo, yb_hi=yb_hi)


def solve_all_preimages_without_delta(ordering, fe, fmu):
    """Closed-form algebraic solver for ALL preimages (delta, eta) in [0,2pi)^2 of (fe, fmu)."""
    p = NUFIT6[ordering]
    s12, c12 = math.sqrt(p['s12_2']), math.sqrt(1.0 - p['s12_2'])
    s13, c13 = math.sqrt(p['s13_2']), math.sqrt(1.0 - p['s13_2'])
    s23, c23 = math.sqrt(p['s23_2']), math.sqrt(1.0 - p['s23_2'])
    sols = []
    if ordering == 'IO':
        m1, m2 = p['m1'], p['m2']
        msum = m1 + m2
        Se = (m1 * c12**2 + m2 * s12**2) * c13**2
        sin_eta = (fe * msum - Se) / (2.0 * math.sqrt(m1 * m2) * c12 * s12 * c13**2)
        if abs(sin_eta) >= 1.0 - 1e-12:
            return []
        eta_base = math.asin(sin_eta)
        for eta_cand in (eta_base % (2*math.pi), (math.pi - eta_base) % (2*math.pi)):
            se, ce = math.sin(eta_cand), math.cos(eta_cand)
            A0 = (m1 * (s12**2 * c23**2 + c12**2 * s23**2 * s13**2)
                + m2 * (c12**2 * c23**2 + s12**2 * s23**2 * s13**2)
                - 2.0 * math.sqrt(m1 * m2) * s12 * c12 * (c23**2 - s23**2 * s13**2) * se)
            Ac = 2.0 * c23 * s23 * s13 * ((m1 - m2) * c12 * s12 - math.sqrt(m1 * m2) * (c12**2 - s12**2) * se)
            As = 2.0 * math.sqrt(m1 * m2) * c23 * s23 * s13 * ce
            R  = math.hypot(Ac, As)
            rhs = fmu * msum - A0
            if abs(rhs) < R * (1.0 - 1e-12):
                phi = math.atan2(As, Ac)
                ang = math.acos(rhs / R)
                for d_cand in ((phi + ang) % (2*math.pi), (phi - ang) % (2*math.pi)):
                    sols.append((d_cand, eta_cand))
    else:
        m2, m3 = p['m2'], p['m3']
        msum = m2 + m3
        Se = m2 * s12**2 * c13**2 + m3 * s13**2
        sin_psi = (fe * msum - Se) / (-2.0 * math.sqrt(m2 * m3) * s12 * c13 * s13)
        if abs(sin_psi) >= 1.0 - 1e-12:
            return []
        psi_base = math.asin(sin_psi)
        for psi_cand in (psi_base % (2*math.pi), (math.pi - psi_base) % (2*math.pi)):
            sp, cp = math.sin(psi_cand), math.cos(psi_cand)
            B0 = (m2 * (c12**2 * c23**2 + s12**2 * s23**2 * s13**2) + m3 * s23**2 * c13**2
                + 2.0 * math.sqrt(m2 * m3) * s12 * s23**2 * c13 * s13 * sp)
            Bc = -2.0 * m2 * c12 * s12 * c23 * s23 * s13 - 2.0 * math.sqrt(m2 * m3) * c12 * c23 * s23 * c13 * sp
            Bs = +2.0 * math.sqrt(m2 * m3) * c12 * c23 * s23 * c13 * cp
            R  = math.hypot(Bc, Bs)
            rhs = fmu * msum - B0
            if abs(rhs) < R * (1.0 - 1e-12):
                phi = math.atan2(Bs, Bc)
                ang = math.acos(rhs / R)
                for d_cand in ((phi + ang) % (2*math.pi), (phi - ang) % (2*math.pi)):
                    sols.append((d_cand, (psi_cand - d_cand) % (2*math.pi)))
    return sols


def jarlskog_error_prop(ordering, d_deg, eta, sig_f_rel=0.01, sig_d_deg=10.0):
    a, b, ma, mb = light_pair(ordering)
    msum = ma + mb
    delta = math.radians(d_deg)
    sig_d = math.radians(sig_d_deg)
    U = pmns(ordering, delta, eta)
    v = U[:, a] * math.sqrt(ma) - 1j * U[:, b] * math.sqrt(mb)
    f = np.abs(v)**2 / msum
    fe, fmu = float(f[0]), float(f[1])
    def inv_ce(fe_v, fmu_v, d_v):
        Se, Smu, Mmat = exact_M_and_S(ordering, d_v)
        se, ce = np.linalg.solve(Mmat, np.array([fe_v * msum - Se, fmu_v * msum - Smu]))
        return float(se), float(ce)
    eps = 1e-7
    _, ce0 = inv_ce(fe, fmu, delta)
    dce_dfe  = (inv_ce(fe + eps, fmu, delta)[1] - inv_ce(fe - eps, fmu, delta)[1]) / (2 * eps)
    dce_dfmu = (inv_ce(fe, fmu + eps, delta)[1] - inv_ce(fe, fmu - eps, delta)[1]) / (2 * eps)
    dce_dd   = (inv_ce(fe, fmu, delta + eps)[1] - inv_ce(fe, fmu, delta - eps)[1]) / (2 * eps)
    cf = math.hypot(dce_dfe * sig_f_rel * fe, dce_dfmu * sig_f_rel * fmu)
    cd = abs(dce_dd * sig_d)
    sig_ce = math.hypot(cf, cd)
    return fe, fmu, ce0, sig_ce, cf, cd, abs(ce0) / sig_ce


def main():
    t_start = time.time()
    n_workers = min(8, os.cpu_count() or 1)
    rng = np.random.default_rng(20261046)

    # =========================================================================
    # PART 1: THEOREM 1 — IDENTIFIABILITY, JARLSKOG DETERMINANT & CP RULE
    # =========================================================================
    print("=" * 78)
    print("PART 1: THEOREM 1 — IDENTIFIABILITY, JARLSKOG DETERMINANT & CP SELECTION RULE")
    print("=" * 78)

    max_err_ss = max_err_Wp = max_err_Wm = max_err_lin = max_err_det = 0.0
    for ordering in ('NO', 'IO'):
        a, b, ma, mb = light_pair(ordering)
        sign_det = -1.0 if ordering == 'NO' else +1.0
        for _ in range(100):
            Mbar = float(rng.uniform(0.2, 50.0))
            mu   = float(10.0**rng.uniform(-6, -1))
            Rew  = float(rng.uniform(0.0, math.pi))
            Imw  = float(rng.uniform(0.1, 4.5))
            d    = float(rng.uniform(0.0, 2.0 * math.pi))
            eta  = float(rng.uniform(0.0, 2.0 * math.pi))
            m = build_model(ordering, Mbar, mu, Rew, Imw, d, eta)
            ss_res = m['U'] @ np.diag(m['m_eV']) @ m['U'].T + m['Theta'] @ np.diag([m['M1']*1e9, m['M2']*1e9]) @ m['Theta'].T
            max_err_ss = max(max_err_ss, float(np.max(np.abs(ss_res))) / mb)
            u1sq = np.abs(m['Theta'][:, 0])**2
            u2sq = np.abs(m['Theta'][:, 1])**2
            Wp = (m['M1'] * 1e9) * u1sq + (m['M2'] * 1e9) * u2sq
            Wm = (m['M1'] * 1e9) * u1sq - (m['M2'] * 1e9) * u2sq
            sum_Wp_th = (ma + mb) * math.cosh(2.0 * Imw)
            sum_Wm_th = (ma - mb) * math.cos(2.0 * Rew)
            max_err_Wp = max(max_err_Wp, abs(float(np.sum(Wp)) - sum_Wp_th) / sum_Wp_th)
            max_err_Wm = max(max_err_Wm, abs(float(np.sum(Wm)) - sum_Wm_th) / (ma + mb))
            Se, Smu, Mmat = exact_M_and_S(ordering, d)
            lhs = np.array([Wp[0] - Se * math.cosh(2.0 * Imw), Wp[1] - Smu * math.cosh(2.0 * Imw)])
            rhs = math.sinh(2.0 * Imw) * (Mmat @ np.array([math.sin(eta), math.cos(eta)]))
            max_err_lin = max(max_err_lin, float(np.linalg.norm(lhs - rhs)) / sum_Wp_th)
            det_th = sign_det * 4.0 * ma * mb * jarlskog(ordering, d)
            max_err_det = max(max_err_det, abs(float(np.linalg.det(Mmat)) - det_th) / (4.0 * ma * mb))

    print(f"  [1A] Seesaw sum rule max rel err (200 trials)      : {max_err_ss:.2e}")
    print(f"       sum(W_a^+) = (m_a+m_b) cosh(2 Im w) rel err   : {max_err_Wp:.2e}")
    print(f"       sum(W_a^-) = (m_a-m_b) cos(2 Re w)  rel err   : {max_err_Wm:.2e}")
    print(f"       Linear inversion W^+ - S cosh = sinh M [s,c]  : {max_err_lin:.2e}")
    print(f"       det M(delta) = -/+ 4 m_a m_b J_CP   rel err   : {max_err_det:.2e}")
    assert max(max_err_ss, max_err_Wm) < 1e-11 and max(max_err_Wp, max_err_lin, max_err_det) < 1e-14

    m_base = build_model('IO', 1.0, 6e-3, 0.35, 3.7, math.radians(274.0), 1.45, xi=+1)
    yb_base, _ = solve_qke(m_base['Y'], m_base['M1'], m_base['M2'])
    max_fund_Y = 0.0
    for ord_f, d_f in (('NO', math.radians(212.0)), ('IO', math.radians(274.0))):
        m_f0 = build_model(ord_f, 1.0, 6e-3, 0.35, 3.7, d_f, 1.45, xi=+1)
        for xi_v, Imw_v, eta_v, Rew_v in [
            (+1, -3.7, 1.45 + math.pi, -0.35),
            (-1, +3.7, 1.45 + math.pi, +0.35),
            (-1, -3.7, 1.45,           -0.35),
        ]:
            m_eq = build_model(ord_f, 1.0, 6e-3, Rew_v, Imw_v, d_f, eta_v, xi=xi_v)
            # Strictly real Majorana sign flips Y -> +/- Y diag(1, +/-1)
            diff_Y = min(float(np.max(np.abs(m_eq['Y'] - s0 * m_f0['Y'] @ np.diag([1.0, s2]))))
                         for s0 in (1.0, -1.0) for s2 in (1.0, -1.0))
            max_fund_Y = max(max_fund_Y, diff_Y / float(np.max(np.abs(m_f0['Y']))))
    P_swap = np.array([[0.0, 1.0], [1.0, 0.0]])
    w_chk = complex(0.35, 3.7)
    R_p = np.array([[np.cos(w_chk), np.sin(w_chk)], [-np.sin(w_chk), np.cos(w_chk)]])
    w_sw = 0.5 * math.pi - w_chk
    R_m = np.array([[np.cos(w_sw), np.sin(w_sw)], [np.sin(w_sw), -np.cos(w_sw)]])
    assert float(np.max(np.abs(R_p @ P_swap - R_m))) < 1e-13
    yb_swap, _ = solve_qke(m_base['Y'] @ P_swap, m_base['M2'], m_base['M1'])
    rel_swap = abs(yb_swap - yb_base) / abs(yb_base)
    print(f"  [1B] Fundamental domain (NO & IO, all 4 xi,sgn(Im w) real-sign branches) max rel |dY|: {max_fund_Y:.2e}")
    print(f"       N1 <-> N2 permutation invariance in full QKE rel |dYB|                          : {rel_swap:.2e}")
    assert max_fund_Y < 1e-14 and rel_swap < 1e-10

    for ordering in ('NO', 'IO'):
        n_four = 0
        max_rec_err = 0.0
        a, b, ma, mb = light_pair(ordering)
        for _ in range(1000):
            d0 = float(rng.uniform(0.05, 2*math.pi - 0.05))
            e0 = float(rng.uniform(0.05, 2*math.pi - 0.05))
            U0 = pmns(ordering, d0, e0)
            v0 = U0[:, a] * math.sqrt(ma) - 1j * U0[:, b] * math.sqrt(mb)
            f0 = np.abs(v0)**2 / (ma + mb)
            sols = solve_all_preimages_without_delta(ordering, float(f0[0]), float(f0[1]))
            if len(sols) == 4:
                n_four += 1
            for (dc, ec) in sols:
                Uc = pmns(ordering, dc, ec)
                vc = Uc[:, a] * math.sqrt(ma) - 1j * Uc[:, b] * math.sqrt(mb)
                fc = np.abs(vc)**2 / (ma + mb)
                max_rec_err = max(max_rec_err, float(np.max(np.abs(fc - f0))))
        print(f"  [1C] Global 4-to-1 fiber on T^2 ({ordering}): {n_four}/1000 exact 4-preimage points, max |df|={max_rec_err:.2e}")
        assert n_four == 1000 and max_rec_err < 1e-12

    m_cp = build_model('IO', 1.0, 6e-3, -0.35, 3.7, -math.radians(274.0), math.pi - 1.45)
    diff_Uai = float(np.max(np.abs(np.abs(m_cp['Theta'])**2 - np.abs(m_base['Theta'])**2)))
    m_xe_1, _ = compute_0nubb(m_base['Theta'], m_base['M1'], m_base['M2'], m_base['m_light'], '136Xe')
    m_xe_2, _ = compute_0nubb(m_cp['Theta'],   m_cp['M1'],   m_cp['M2'],   m_cp['m_light'],   '136Xe')
    m_ge_1, _ = compute_0nubb(m_base['Theta'], m_base['M1'], m_base['M2'], m_base['m_light'], '76Ge')
    m_ge_2, _ = compute_0nubb(m_cp['Theta'],   m_cp['M1'],   m_cp['M2'],   m_cp['m_light'],   '76Ge')
    yb_cp, _ = solve_qke(m_cp['Y'], m_cp['M1'], m_cp['M2'])
    rel_cp_odd = abs(yb_cp + yb_base) / abs(yb_base)
    print(f"  [1D] C_exact invariance: max|d U_ai^2|={diff_Uai:.2e}, |dm_Xe|={abs(m_xe_1-m_xe_2):.2e}, |dm_Ge|={abs(m_ge_1-m_ge_2):.2e}")
    print(f"       C_exact antisymmetry in full QKE: YB={yb_base:+.6e}, YB(C_exact)={yb_cp:+.6e}, rel|sum|={rel_cp_odd:.2e}")
    assert diff_Uai < 1e-20 and abs(m_xe_1 - m_xe_2) < 1e-15 and abs(m_ge_1 - m_ge_2) < 1e-15 and rel_cp_odd < 1e-6

    print("  [1E] NuFIT 6.0 Jarlskog-determinant sign-SNR table (sig_f/f = 1%, sig_delta = 10 deg, eta = 0.70):")
    for ordering, d_list in [('NO', [177, 185, 195, 212, 240, 270, 309]),
                             ('IO', [201, 249, 274, 296, 335])]:
        print(f"       --- {ordering} ---")
        for d_deg in d_list:
            fe, fmu, ce0, sig_ce, cf, cd, snr = jarlskog_error_prop(ordering, d_deg, 0.70, 0.01, 10.0)
            print(f"       delta={d_deg:3d} deg (|sin d|={abs(math.sin(math.radians(d_deg))):.3f}) | "
                  f"f=({fe:.4f},{fmu:.4f}) | sig(cos eta)={sig_ce:6.3f} [f:{cf:5.3f}, d:{cd:5.3f}] | SNR={snr:5.2f} sigma")
            if ordering == 'NO' and d_deg == 177:
                assert snr < 0.35
            if ordering == 'IO' and d_deg == 274:
                assert snr > 12.0

    # =========================================================================
    # PART 2: QKE SOLVER CALIBRATION & SWITCHING ACCURACY VERIFICATION
    # =========================================================================
    print("\n" + "=" * 78)
    print("PART 2: QKE SOLVER CALIBRATION (2207.01651 EQ. (4.50)) & SWITCHING ACCURACY")
    print("=" * 78)

    W_LN = (1.0 / math.sqrt(2.0)) * np.array([[1.0, 1.0], [-1.0, 1.0]], dtype=complex) @ np.diag([1j, 1.0])
    Mbar_cal, mu_cal = 1.0, 2.0e-9
    M1_c, M2_c = Mbar_cal * (1.0 - 0.5 * mu_cal), Mbar_cal * (1.0 + 0.5 * mu_cal)
    y_vec  = np.array([1.2e-6, 1.8e-6, 2.4e-6])
    yp_vec = np.array([1.0e-8, 1.5e-8, 2.0e-8])
    dbeta  = np.array([0.4, 1.1, 2.3])
    Y_mass_cal = np.column_stack([y_vec, yp_vec * np.exp(1j * dbeta)]) @ W_LN
    yb_qke_cal, _ = solve_qke(Y_mass_cal, M1_c, M2_c, rtol=1e-7, atol=1e-16)
    scale = M_Pl_star / T_EW
    g0, g1, s0, om = g0_bar*scale, g1_bar*scale, s0_bar*scale, (c_H/8.0)*scale
    Delta_dim = (c_H / 2.0) * (M2_c**2 - M1_c**2) * M_Pl_star / (T_EW**3)
    y2 = float(np.sum(y_vec**2))
    Lam_ov_cal = Delta_dim**2 * g0 / (5.0 * y2 * (g0**2 + 4*om**2))
    t1_cal = -(4*kappa*Delta_dim / (6*g0 + kappa*g1)) * (g0**2 / (g0**2 + 4*om**2)) * float(np.sum((y_vec*yp_vec*np.sin(dbeta)/y2) * (1.0/y_vec**2 - 3.0/y2)))
    t2_cal = +(48.0/5.0) * (kappa*s0*Delta_dim / (6*g0 + kappa*g1)) * (g0**2 / (g0**2 + 4*om**2)) * (Mbar_cal/T_EW)**2 * float(np.sum(y_vec*yp_vec*np.sin(dbeta)/y2))
    yb_ana_cal = YB_CONV * (t1_cal + t2_cal)
    ratio_cal = yb_qke_cal / yb_ana_cal
    print(f"  [2A] Overdamped wLNV calibration vs 2207.01651 Eq. (4.50) (Lambda_ov={Lam_ov_cal:.3f}):")
    print(f"       Full QKE = {yb_qke_cal:+.4e}, Analytical = {yb_ana_cal:+.4e}, ratio = {ratio_cal:+.4f}")
    assert 0.70 < ratio_cal < 1.25

    m_sw = build_model('NO', 0.3, 1.0e-6, 0.45, 3.0, math.radians(270.0), 2.30)
    yb_switched, _   = solve_qke(m_sw['Y'], m_sw['M1'], m_sw['M2'], force_full=False)
    yb_unswitched, _ = solve_qke(m_sw['Y'], m_sw['M1'], m_sw['M2'], force_full=True)
    rel_sw = abs(yb_switched - yb_unswitched) / abs(yb_unswitched)
    # Also check phase_switch convergence directly on IO-A funnel center
    m_ioa_chk = build_model('IO', 1.0, 6e-3, (-0.5*m_base['chi_e'])%math.pi, 3.7, math.radians(274.0), 1.45)
    yb_ioa_150, _ = solve_qke(m_ioa_chk['Y'], m_ioa_chk['M1'], m_ioa_chk['M2'], phase_switch=150.0)
    yb_ioa_400, _ = solve_qke(m_ioa_chk['Y'], m_ioa_chk['M1'], m_ioa_chk['M2'], phase_switch=400.0)
    rel_ioa_sw = abs(yb_ioa_150 - yb_ioa_400) / abs(yb_ioa_400)
    print("  [2B] Switched vs unswitched 11-component DOP853 cross-check (NO, M=0.3 GeV, mu=1e-6):")
    print(f"       switched={yb_switched:+.6e}, full={yb_unswitched:+.6e}, rel_err={rel_sw:.2e}")
    print(f"       IO-A switching convergence (phase_switch 150 vs 400): {yb_ioa_150:+.6e} vs {yb_ioa_400:+.6e}, rel_err={rel_ioa_sw:.2e}")
    assert rel_sw < 6e-3 and rel_ioa_sw < 1e-2

    # =========================================================================
    # PART 3: THEOREM 2 — PHASE ALIGNMENT, COUNTEREXAMPLES & SIGN BOUNDARIES
    # =========================================================================
    print("\n" + "=" * 78)
    print("PART 3: THEOREM 2 — 0nubb PHASE ALIGNMENT, COUNTEREXAMPLES & SIGN CONDITIONS")
    print("=" * 78)

    # 3A. Exact algebraic identities
    max_fac_err = max_ilnv_err = max_ilnc_err = max_unit_err = max_etapi2_err = 0.0
    for ordering in ('NO', 'IO'):
        a, b, ma, mb = light_pair(ordering)
        for _ in range(50):
            Mbar, mu = float(rng.uniform(0.5, 5.0)), float(10.0**rng.uniform(-4, -2))
            Rew, Imw = float(rng.uniform(0, math.pi)), float(rng.uniform(0.5, 4.0))
            d, eta   = float(rng.uniform(0, 2*math.pi)), float(rng.uniform(0, 2*math.pi))
            m = build_model(ordering, Mbar, mu, Rew, Imw, d, eta)
            max_fac_err = max(max_fac_err, abs(m['m_light'] - m['v'][0] * m['u'][0]) / mb)
            Y = m['Y']; M1, M2 = m['M1'], m['M2']
            YdY = Y.conj().T @ Y
            I_lnv_num = float(np.imag(YdY[0, 1]**2))
            I_lnv_ana = (M1 * M2 / (2.0 * v_EW**4)) * ((ma*1e-9)**2 - (mb*1e-9)**2) * math.sinh(2*Imw) * math.sin(2*Rew)
            scale_lnv = (M1 * M2 / (2.0 * v_EW**4)) * ((ma + mb)*1e-9)**2 * math.cosh(2*Imw)
            max_ilnv_err = max(max_ilnv_err, abs(I_lnv_num - I_lnv_ana) / scale_lnv)
            I_lnc_sum = 0.0
            for al in range(3):
                I_lnc_num = float(np.imag(YdY[0, 1] * Y[al, 0] * np.conj(Y[al, 1])))
                I_lnc_sum += I_lnc_num
                va, ua = m['v'][al] * math.sqrt(1e-9), m['u'][al] * math.sqrt(1e-9)
                chi_a = float(np.angle(ua * np.conj(va)))
                I_lnc_ana = (M1 * M2 / (8.0 * v_EW**4)) * (
                    +2.0 * ((ma + mb)*1e-9) * math.sinh(2*Imw) * abs(ua * va) * math.sin(2*Rew + chi_a)
                    - ((ma - mb)*1e-9) * (math.exp(2*Imw)*abs(va)**2 - math.exp(-2*Imw)*abs(ua)**2) * math.sin(2*Rew)
                )
                scale_lnc = (M1 * M2 / (4.0 * v_EW**4)) * ((ma + mb)*1e-9)**2 * math.exp(2*Imw)
                max_ilnc_err = max(max_ilnc_err, abs(I_lnc_num - I_lnc_ana) / scale_lnc)
            assert abs(I_lnc_sum) / scale_lnc < 1e-13
            if ordering == 'IO':
                z = m['u'] * np.conj(m['v'])
                lhs_u = float(np.sum(np.imag(z * np.conj(z[0]))))
                rhs_u = -(ma - mb) * abs(z[0]) * math.sin(m['chi_e'])
                max_unit_err = max(max_unit_err, abs(lhs_u - rhs_u) / (mb**2))

    p_io = NUFIT6['IO']
    c12, s12, c13 = math.sqrt(1-p_io['s12_2']), math.sqrt(p_io['s12_2']), math.sqrt(1-p_io['s13_2'])
    for d_deg in (30.0, 140.0, 249.0, 274.0, 335.0):
        d_rad = math.radians(d_deg)
        m_pi2 = build_model('IO', 1.0, 6e-3, 0.0, 3.7, d_rad, 0.5*math.pi)
        z = m_pi2['u'] * np.conj(m_pi2['v'])
        perp_mu  = float(np.imag(z[1] * np.conj(z[0]))) / abs(z[0])
        perp_tau = float(np.imag(z[2] * np.conj(z[0]))) / abs(z[0])
        th_val   = -2.0 * math.sqrt(p_io['m1'] * p_io['m2']) / (c12 * s12 * c13**2) * jarlskog('IO', d_rad)
        max_etapi2_err = max(max_etapi2_err, abs(perp_mu - th_val), abs(perp_tau + th_val))

    etas_scan = np.linspace(0, 2*math.pi, 2000)
    chi_io_max = math.degrees(max(abs(math.atan2(
        2*math.sqrt(p_io['m1']*p_io['m2'])*c12*s12*math.cos(e),
        p_io['m1']*c12**2 - p_io['m2']*s12**2)) for e in etas_scan))
    p_no = NUFIT6['NO']
    c13n, s13n, s12n = math.sqrt(1-p_no['s13_2']), math.sqrt(p_no['s13_2']), math.sqrt(p_no['s12_2'])
    chi_no_max = math.degrees(max(abs(math.atan2(
        2*math.sqrt(p_no['m2']*p_no['m3'])*c13n*s12n*s13n*math.cos(e),
        p_no['m2']*c13n**2*s12n**2 - p_no['m3']*s13n**2)) for e in etas_scan))

    print(f"  [3A] Exact factorization m_bb^light = v_e u_e rel err  : {max_fac_err:.2e}")
    print(f"       Exact I_LNV (psi_LNV = 0) max rel err             : {max_ilnv_err:.2e}")
    print(f"       Exact I_LNC^(alpha)       max rel err             : {max_ilnc_err:.2e}")
    print(f"       Exact IO unitarity sum_a Im(z_a z_e^*) err        : {max_unit_err:.2e}")
    print(f"       Exact IO eta=pi/2 funnel J_CP identity err        : {max_etapi2_err:.2e}")
    print(f"       Max |chi_e|: IO = {chi_io_max:.2f} deg, NO = {chi_no_max:.2f} deg")
    assert max(max_fac_err, max_ilnv_err, max_ilnc_err, max_unit_err, max_etapi2_err) < 1e-13

    # 3B. Benchmark table (including 1-sigma M=2.5 GeV benchmarks + explicitly labeled 3-sigma IO-C/IO-D + counterexamples)
    BENCHMARKS = [
        ("IO-ref",  "IO", 1.0, 5.00e-3, 2.75, 274.0, 0.85, "1s weak-washout solar-aligned baseline"),
        ("IO-CE1",  "IO", 1.0, 2.45e-2, 3.00, 274.0, 1.45, "1s reviewer counterexample (a): W_tau=0.46 < crit"),
        ("IO-CE2",  "IO", 0.5, 2.55e-3, 3.30, 274.0, 1.45, "1s reviewer counterexample (b): W_tau=0.42 < crit"),
        ("IO-A",    "IO", 1.0, 6.00e-3, 3.70, 274.0, 1.45, "1s bfp mu-slow, strong washout (W_tau=1.85)"),
        ("IO-A*",   "IO", 1.0, 7.00e-3, 3.70, 274.0, 1.32, "1s bfp mu-slow, YB(fun) ~ YB_obs"),
        ("IO-B",    "IO", 1.0, 7.20e-3, 3.70, 274.0, 1.85, "1s bfp tau-slow WRONG-SIGN twin (W_mu=2.34)"),
        ("IO-2.5A", "IO", 2.5, 4.44e-2, 3.70, 274.0, 1.35, "1s bfp M=2.5GeV mu-slow (fixed+, |YB|<YB_obs)"),
        ("IO-2.5B", "IO", 2.5, 4.77e-2, 3.70, 274.0, 1.85, "1s bfp M=2.5GeV tau-slow (fixed-)"),
        ("IO-C",    "IO", 2.5, 1.50e-2, 4.20, 335.0, 1.55, "3s-wing (d=335 outside 1s!) mu-slow"),
        ("IO-D",    "IO", 2.5, 1.50e-2, 4.20, 205.0, 1.65, "3s-wing (d=205 outside 1s!) tau-slow"),
        ("NO-A",    "NO", 0.6, 2.00e-3, 3.90, 270.0, 2.30, "NO sub-GeV SHiP benchmark"),
        ("NO-B",    "NO", 2.0, 2.00e-5, 3.50, 212.0, 5.50, "NuFIT6 NO bfp overdamped/sLNV"),
        ("NO-C",    "NO", 2.0, 2.00e-5, 3.50, 270.0, 5.50, "NO maximal-delta overdamped/sLNV"),
    ]

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        b_list = list(ex.map(_worker_benchmark, BENCHMARKS))
    bench = {r['name']: r for r in b_list}

    print("\n  [3B] Full Nonlinear QKE Tilted-Ellipse Verification (8-pt harmonic check per benchmark):")
    print("       Name    | Ord | d(deg) | M(GeV) |   mu    |   Ue2    | W_mid | YB_max   |  Delta  | P_sign | harm_res | B/A  | YB(fun)   | 1L_dm(eV)")
    for r in b_list:
        W_mid = sorted(r['W'])[1]
        print(f"       {r['name']:7s} | {r['ordering']:3s} | {r['d_deg']:6.1f} | {r['Mbar']:6.2f} | {r['mu']:7.2e} | {r['Ue2']:8.2e} | "
              f"{W_mid:5.2f} | {r['YBmax']:8.2e} | {r['Delta_mod']:+7.3f} | {r['P_sign']*100:5.1f}% | "
              f"{r['harm_res']:8.1e} | {r['B_Xe']/r['A_Xe']:4.2f} | {r['YB_fun']:+9.2e} | {r['dm1L']:8.1e}")
        assert r['harm_res'] < 1.5e-3, f"Harmonic purity failed on {r['name']}"
        assert r['dm1L'] < 0.05 * r['m_light_abs'], f"1-loop correction too large on {r['name']}"
        assert r['tauN'] < 0.1, f"BBN lifetime failed on {r['name']}"

    # 3C. Explicit reviewer counterexamples + strong-washout funnel verification + NME widening check
    mbb_nexo = mbb_from_T12(T12_NEXO, '136Xe')
    print(f"\n  [3C] Null-0nubb Cancellation-Funnel Check (T_1/2^Xe > {T12_NEXO:.1e} yr => |m_bb_bar| < {mbb_nexo*1e3:.2f} meV):")
    for name in ("IO-CE1", "IO-CE2", "IO-A", "IO-A*", "IO-B", "IO-2.5A", "IO-2.5B", "IO-C", "IO-D"):
        r = bench[name]
        lam_max = r['lam_max']
        ybe = r['yb_edges']
        # Exact extrema over [-lam_max, +lam_max]
        lams = np.linspace(-lam_max, lam_max, 201)
        ybs_rng = r['YBmax'] * np.sin(lams + r['Delta_signed'])
        yb_min, yb_max = float(np.min(ybs_rng)), float(np.max(ybs_rng))
        same_sign = (yb_min > 0.0) or (yb_max < 0.0)
        W_mid = sorted(r['W'])[1]
        if same_sign:
            verdict = "FIXED YB > 0" if yb_min > 0 else "FIXED YB < 0"
        else:
            verdict = "BOTH SIGNS! (|Delta| < lam_max)"
        tag_s = "[1s]" if 249.0 <= r['d_deg'] <= 296.0 else "[3s-wing!]"
        print(f"       {name:7s} {tag_s:10s} | W_mid={W_mid:5.2f} | lam_max={lam_max:.3f}, |Delta|={abs(r['Delta_mod']):.3f} | "
              f"QKE(-l,0,+l)=({ybe[0]:+.2e},{ybe[1]:+.2e},{ybe[2]:+.2e}) | rng=[{yb_min:+.2e},{yb_max:+.2e}] | {verdict}")
        if name in ("IO-CE1", "IO-CE2"):
            assert (not same_sign) and yb_min < 0.0 and yb_max > 0.0
        else:
            assert same_sign and lam_max < abs(r['Delta_mod'])

    # Verify exact reviewer counterexample numbers
    ce1, ce2 = bench['IO-CE1'], bench['IO-CE2']
    assert -7.0e-12 < min(ce1['yb_edges']) < -6.0e-12 and 2.2e-11 < max(ce1['yb_edges']) < 2.4e-11
    assert -5.2e-11 < min(ce2['yb_edges']) < -4.8e-11 and 1.20e-10 < max(ce2['yb_edges']) < 1.30e-10

    # NME widening robustness on strong-washout IO-A / IO-A* / IO-B
    A_ioa = bench['IO-A']['A_Xe']
    print("       NME robustness of funnel width on IO-A (A_Xe=18.26 meV, |Delta|=0.663 rad):")
    for sc in (1.0, 0.7, 0.5):
        ml = mbb_nexo / sc
        le = math.asin(min(1.0, ml / A_ioa))
        print(f"         |A_Xe(0)| x {sc:.1f} => m_lim={ml*1e3:.2f} meV, lam_env={le:.3f} rad < |Delta_IO-A|=0.663 (sign still fixed)")
        assert le < abs(bench['IO-A']['Delta_mod'])

    # 3D. Explicit quantitative boundary tables: (i) Mass/Mixing threshold, (ii) eta exclusion band, (iii) delta scan + mu-band
    print("\n  [3D-i] Explicit Mass & Mixing Sign-Fixing Threshold |Delta_mod| = lam_env (delta=274 deg, m_lim=3.70 meV):")
    crit_tasks = [
        # (Mbar, d_deg, eta, imw_lo, imw_hi)
        (0.2, 274.0, 1.45, 4.10, 4.55), (0.3, 274.0, 1.45, 3.80, 4.25),
        (0.5, 274.0, 1.45, 3.45, 3.90), (0.7, 274.0, 1.45, 3.25, 3.70),
        (1.0, 274.0, 1.45, 3.05, 3.50), (1.5, 274.0, 1.45, 2.85, 3.30),
        (1.9, 274.0, 1.45, 2.70, 3.15), (2.5, 274.0, 1.45, 2.55, 3.00),
        (3.0, 274.0, 1.45, 2.45, 2.95),
        (0.2, 274.0, 1.85, 4.00, 4.45), (0.3, 274.0, 1.85, 3.70, 4.15),
        (0.5, 274.0, 1.85, 3.35, 3.80), (0.7, 274.0, 1.85, 3.10, 3.55),
        (1.0, 274.0, 1.85, 2.90, 3.35), (1.5, 274.0, 1.85, 2.70, 3.15),
        (1.9, 274.0, 1.85, 2.60, 3.05), (2.5, 274.0, 1.85, 2.45, 2.90),
        (3.0, 274.0, 1.85, 2.35, 2.80),
    ]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        crit_res = list(ex.map(_worker_find_crit_M, crit_tasks))
    for tag, eta_v in (("mu-slow (eta=1.45, fixed YB>0 above)", 1.45),
                       ("tau-slow (eta=1.85, fixed YB<0 above)", 1.85)):
        print(f"       --- {tag} ---")
        print("       M(GeV) | Imw_c |  Ue2_crit |  U2_crit  |  mu_env  | M*e^(2Imw) | W_mid_c | lam_env")
        for r in crit_res:
            if r['eta'] == eta_v:
                print(f"       {r['Mbar']:6.2f} | {r['Imw_crit']:5.3f} | {r['Ue2_crit']:9.2e} | {r['Utot2_crit']:9.2e} | "
                      f"{r['mu_env']:8.2e} | {r['Me2Imw_crit']:10.1f} | {r['W_mid']:7.3f} | {r['lam_env']:7.4f}")

    # [3D-ii] Majorana phase eta exclusion band + [3D-iii] Dirac phase delta scan (all in one parallel batch)
    etas_scan_band = [0.95, 1.15, 1.30, 1.45, 1.55, 1.60, 1.65, 1.70, 1.85, 2.00, 2.20]
    eta_tasks = [(1.0, 3.7, 274.0, e) for e in etas_scan_band]

    etas_opt = np.linspace(0.5, 2.6, 400)
    delta_list = [195, 201, 205, 215, 225, 235, 249, 265, 274, 285, 296, 305, 315, 325, 335, 345]
    delta_tasks = []
    for d_deg in delta_list:
        d_rad = math.radians(d_deg)
        fmu_a, ftau_a = [], []
        for e in etas_opt:
            U = pmns('IO', d_rad, float(e))
            v = U[:, 0]*math.sqrt(p_io['m1']) - 1j*U[:, 1]*math.sqrt(p_io['m2'])
            fv = np.abs(v)**2 / (p_io['m1'] + p_io['m2'])
            fmu_a.append(float(fv[1])); ftau_a.append(float(fv[2]))
        delta_tasks.append((1.0, 3.7, float(d_deg), float(etas_opt[int(np.argmin(fmu_a))])))
        delta_tasks.append((1.0, 3.7, float(d_deg), float(etas_opt[int(np.argmin(ftau_a))])))

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        all_scan = list(ex.map(_worker_env_scan, eta_tasks + delta_tasks))
    eta_res = all_scan[:len(eta_tasks)]
    del_res = all_scan[len(eta_tasks):]

    print("\n  [3D-ii] Majorana-Phase eta Scan & Crossover Exclusion Band (M=1.0 GeV, Imw=3.7, delta=274 deg):")
    print("       eta  | f=(e,mu,tau)      | W_mu  W_ta |  Delta  | lam_env | YB_range               | Sign")
    for r in eta_res:
        sgn = "FIXED+" if r['yb_lo'] > 0 else ("FIXED-" if r['yb_hi'] < 0 else "BOTH!!")
        print(f"       {r['eta']:4.2f} | ({r['f'][0]:.2f},{r['f'][1]:.3f},{r['f'][2]:.3f}) | "
              f"{r['W'][1]:5.2f} {r['W'][2]:5.2f} | {r['Dm']:+7.3f} | {r['lam_env']:7.3f} | "
              f"[{r['yb_lo']:+.2e}, {r['yb_hi']:+.2e}] | {sgn}")
        if r['eta'] in (1.60, 1.65):
            assert sgn == "BOTH!!"
        elif r['eta'] <= 1.55:
            assert sgn == "FIXED+"
        elif r['eta'] >= 1.70:
            assert sgn == "FIXED-"
    # Bisect exact both-sign crossover endpoints eta_lo_cross, eta_hi_cross at (M=1.0, Imw=3.7, d=274)
    def _bisect_eta(lo, hi, want_pos):
        for _ in range(10):
            mid = 0.5 * (lo + hi)
            rm = _worker_env_scan((1.0, 3.7, 274.0, mid))
            is_fixed = (rm['yb_lo'] > 0.0) if want_pos else (rm['yb_hi'] < 0.0)
            if want_pos:
                if is_fixed: lo = mid
                else: hi = mid
            else:
                if is_fixed: hi = mid
                else: lo = mid
        return 0.5 * (lo + hi)
    eta_c_lo = _bisect_eta(1.55, 1.60, True)
    eta_c_hi = _bisect_eta(1.65, 1.70, False)
    print(f"       Bisected both-sign crossover interval at (M=1.0 GeV, Imw=3.7, d=274 deg): eta in [{eta_c_lo:.3f}, {eta_c_hi:.3f}]")
    assert 1.560 < eta_c_lo < 1.575 and 1.650 < eta_c_hi < 1.662

    print("\n  [3D-iii] Dirac-Phase delta Scan across NuFIT 6.0 IO 3-sigma [201,335 deg] (M=1.0 GeV, Imw=3.7):")
    print("       deg  | zone     | mu-slow (eta, Delta, [YB_lo, YB_hi], sgn)        | tau-slow (eta, Delta, [YB_lo, YB_hi], sgn)")
    for i in range(0, len(del_res), 2):
        rm, rt = del_res[i], del_res[i + 1]
        d_int = int(rm['d_deg'])
        zone = "1-sigma" if 249 <= d_int <= 296 else ("3s-low" if d_int < 249 else "3s-high")
        def _fmt(r):
            sgn = "FIX+" if r['yb_lo'] > 0 else ("FIX-" if r['yb_hi'] < 0 else "BOTH")
            return f"e={r['eta']:.2f} D={r['Dm']:+.2f} [{r['yb_lo']:+.1e},{r['yb_hi']:+.1e}] {sgn}"
        print(f"       {d_int:4d} | {zone:8s} | {_fmt(rm):48s} | {_fmt(rt)}")
        if 249 <= d_int <= 296:
            assert rm['yb_lo'] > 0.0 and rt['yb_hi'] < 0.0
        if d_int in (205, 215, 225):
            assert rm['yb_hi'] < 0.0 and rt['yb_hi'] < 0.0
        if d_int in (315, 325, 335):
            assert rm['yb_lo'] > 0.0 and rt['yb_lo'] > 0.0

    # mu-band stability check on IO-A across full |B_Xe(mu) - A_Xe| < 3.70 meV
    A_ioa, Bt_ioa, _, _ = two_isotope_ABtilde(1.0, bench['IO-A']['Ue2'], bench['IO-A']['m_light_abs'], '136Xe')
    mu_lo = (A_ioa - 0.99 * mbb_nexo) / Bt_ioa
    mu_hi = (A_ioa + 0.99 * mbb_nexo) / Bt_ioa
    mu_grid = np.linspace(mu_lo, mu_hi, 5)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        mu_res = list(ex.map(_worker_qke_harm, [(1.0, float(mu_t), 3.7, 274.0, 1.45) for mu_t in mu_grid]))
    print(f"  [3D-iv] Full mu-band stability on IO-A (mu in [{mu_lo:.2e}, {mu_hi:.2e}], B/A in [0.80, 1.20]):")
    for mu_t, (ybm, Ds, Dm, _) in zip(mu_grid, mu_res):
        B_t = mu_t * Bt_ioa
        lm = math.acos(max(-1.0, min(1.0, (A_ioa**2 + B_t**2 - mbb_nexo**2) / (2.0 * A_ioa * B_t))))
        ybs = ybm * np.sin(np.linspace(-lm, lm, 51) + Ds)
        print(f"       mu={mu_t:.4e} (B/A={B_t/A_ioa:.3f}) | lam_max={lm:.3f}, |Delta|={abs(Dm):.3f} | YB in [{np.min(ybs):+.2e}, {np.max(ybs):+.2e}]")
        assert np.min(ybs) > 0.0 and abs(abs(Dm) - abs(bench['IO-A']['Delta_mod'])) < 1e-3

    # [3D-v] Joint Certified Observable Box (M in [0.5,3.0], d in [249,296], fe>=0.91, r>=1.80, W_mid>=1.80)
    #        across Central, NuFIT 6.0 IC24 1-sigma, and 3-sigma oscillation extremes + explicit out-of-box counterexamples!
    print("\n  [3D-v] Joint Certified Observable Domain (M in [0.5,3.0], d in [249,296], fe>=0.91, r>=1.80, W_mid>=1.80):")
    etas_box = np.linspace(0.8, 2.4, 801)
    osc_1s_lo = dict(s12_2=0.297, s13_2=0.02175, s23_2=0.535, m1=math.sqrt(2.484e-3 - 7.49e-5), m2=math.sqrt(2.484e-3))
    osc_1s_hi = dict(s12_2=0.320, s13_2=0.02287, s23_2=0.562, m1=math.sqrt(2.484e-3 - 7.49e-5), m2=math.sqrt(2.484e-3))
    osc_3s_lo = dict(s12_2=0.275, s13_2=0.02060, s23_2=0.440, m1=math.sqrt(2.484e-3 - 7.49e-5), m2=math.sqrt(2.484e-3))
    osc_3s_hi = dict(s12_2=0.345, s13_2=0.02409, s23_2=0.584, m1=math.sqrt(2.484e-3 - 7.49e-5), m2=math.sqrt(2.484e-3))
    osc_ic19  = dict(s12_2=0.308, s13_2=0.02224, s23_2=0.562, m1=math.sqrt(2.510e-3 - 7.49e-5), m2=math.sqrt(2.510e-3))
    box_tasks = []
    for osc_lbl, osc_d in (("central", None), ("1s-lo", osc_1s_lo), ("1s-hi", osc_1s_hi), ("3s-lo", osc_3s_lo), ("3s-hi", osc_3s_hi)):
        for d_deg in (249.0, 274.0, 296.0):
            mu_e, tau_e = [], []
            for e in etas_box:
                U = pmns('IO', math.radians(d_deg), float(e), osc_override=osc_d)
                _, _, m1v, m2v = light_pair('IO', osc_override=osc_d)
                vv = U[:, 0]*math.sqrt(m1v) - 1j*U[:, 1]*math.sqrt(m2v)
                fv = np.abs(vv)**2 / (m1v + m2v)
                if fv[0] >= 0.91:
                    if fv[2] / fv[1] >= 1.80: mu_e.append(float(e))
                    if fv[1] / fv[2] >= 1.80: tau_e.append(float(e))
            for Mbar in (0.5, 1.0, 3.0):
                if mu_e:
                    box_tasks.append((f"{osc_lbl}:mu-out",  Mbar, d_deg, mu_e[0],   1.80, None, True,  osc_d))
                    box_tasks.append((f"{osc_lbl}:mu-in",   Mbar, d_deg, mu_e[-1],  1.80, None, True,  osc_d))
                if tau_e:
                    box_tasks.append((f"{osc_lbl}:tau-in",  Mbar, d_deg, tau_e[0],  1.80, None, False, osc_d))
                    box_tasks.append((f"{osc_lbl}:tau-out", Mbar, d_deg, tau_e[-1], 1.80, None, False, osc_d))
    # Explicit out-of-box counterexamples demonstrating why EVERY cut is necessary:
    ce_tasks = [
        ("CE-sin(eta)<0 (fe=0.04)",  1.0, 274.0, 4.71, None, 3.70, True,  None),
        ("CE-outer-fe (d=296,e=.95)",1.0, 296.0, 0.95, None, 3.70, True,  None),
        ("CE-outer-fe (d=249,e=2.2)",1.0, 249.0, 2.20, None, 3.70, False, None),
        ("CE-IC19-1s (d=310,tau)",   1.0, 310.0, 1.85, None, 3.70, False, osc_ic19),
    ]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        box_all = list(ex.map(_worker_certified_edge, box_tasks + ce_tasks))
    box_res = box_all[:len(box_tasks)]
    ce_res  = box_all[len(box_tasks):]
    for osc_lbl in ("central", "1s-lo", "1s-hi", "3s-lo", "3s-hi"):
        sub = [r for r in box_res if r['tag'].startswith(osc_lbl)]
        n_mu  = sum(1 for r in sub if r['want_min'])
        n_tau = sum(1 for r in sub if not r['want_min'])
        ok_mu  = sum(1 for r in sub if r['want_min'] and r['yb_lo'] > 0.0)
        ok_tau = sum(1 for r in sub if (not r['want_min']) and r['yb_hi'] < 0.0)
        min_margin = min((r['yb_lo']/r['YBmax'] if r['want_min'] else -r['yb_hi']/r['YBmax']) for r in sub)
        print(f"       [{osc_lbl:7s}] boundary corners: mu-slow {ok_mu:2d}/{n_mu:2d} FIXED+, tau-slow {ok_tau:2d}/{n_tau:2d} FIXED- | min signed margin={min_margin:+.4f}")
        assert ok_mu == n_mu and ok_tau == n_tau and min_margin > 0.0
    print("       Out-of-box counterexamples proving necessity of fe>=0.91 (sin eta>0) & IC24 1-sigma:")
    for r in ce_res:
        sgn = "BOTH!!" if (r['yb_lo'] < 0.0 < r['yb_hi']) else ("FLIP+!" if r['yb_lo'] > 0.0 else "FLIP-!")
        print(f"         {r['tag']:26s} | fe={r['f'][0]:.2f}, W_mid={r['W_mid']:5.2f} | Dm={r['Dm']:+.3f} | YB=[{r['yb_lo']:+.2e},{r['yb_hi']:+.2e}] {sgn}")
        if r['want_min']:
            assert r['yb_lo'] < 0.0
        else:
            assert r['yb_hi'] > 0.0

    # =========================================================================
    # PART 4: THEOREM 3 — TWO-ISOTOPE IDENTITY & NUCLEAR-UNCERTAINTY OBSTRUCTION
    # =========================================================================
    print("\n" + "=" * 78)
    print("PART 4: THEOREM 3 — TWO-ISOTOPE LINEAR IDENTITY & NME-UNCERTAINTY OBSTRUCTION")
    print("=" * 78)

    print("  [4A] Nuclear response ratio R_I(M) = |M A_I'(M) / (A_I(0) - A_I(M))| and condition number kappa:")
    # Verify smooth mu_0 = 2.0 GeV matching continuity under NME/LEC perturbations (< 1.1% vs +37% without re-matching)
    for iso_chk in ('136Xe', '76Ge'):
        for kw_chk in ({}, dict(s_g1NN=1.5), dict(s_gnu=1.3), dict(s_M0=1.2), dict(s_MFsd=1.2)):
            a_m = A_chiEFT(2.0 - 1e-12, iso_chk, **kw_chk)
            a_p = A_chiEFT(2.0, iso_chk, **kw_chk)
            assert abs(a_p - a_m) / abs(a_p) < 1.2e-2, f"2 GeV matching jump too large for {iso_chk} {kw_chk}"
    for Mbar in (0.15, 0.20, 0.50, 0.70, 1.00, 1.50, 1.90, 2.50):
        A1, B1, R_xe, _ = two_isotope_ABtilde(Mbar, 7.5e-8, 0.0185, '136Xe')
        A2, B2, R_ge, _ = two_isotope_ABtilde(Mbar, 7.5e-8, 0.0185, '76Ge')
        Mdim = np.array([[1.0, -2.0], [(B2/B1)**2, -2.0*(A2/A1)*(B2/B1)]])
        kappa_M = float(np.linalg.cond(Mdim))
        rel_diff_R = abs(R_xe - R_ge) / R_ge
        print(f"       M={Mbar:4.2f} GeV | R_Xe={R_xe:.4f}, R_Ge={R_ge:.4f} (diff={rel_diff_R*100:5.2f}%) | kappa={kappa_M:6.1f}")
        assert rel_diff_R > 0.04

    T3_BENCH = [
        ("IO-low (0.2GeV, destruct)",  0.2, 2.0e-2, 3.0, 274.0, 1.45, 0.50),
        ("IO-mid (0.5GeV, destruct)",  0.5, 1.0e-2, 3.3, 274.0, 1.45, 0.50),
        ("IO-A   (1.0GeV, destruct)",  1.0, 6.0e-3, 3.7, 274.0, 1.45, 0.30),
        ("IO-A   (1.0GeV, construct)", 1.0, 6.0e-3, 3.7, 274.0, 1.45, 1.10),
        ("IO-C   (2.5GeV, destruct)",  2.5, 1.5e-2, 4.2, 335.0, 1.55, 0.20),
    ]

    print("\n  [4B] Noiseless leading-order recovery, 2D (Xe & Ge) amplitude sensitivity, and analytic mu^2=0 thresholds:")
    t3_cache = {}
    for label, Mbar, mu_true, Imw, d_deg, eta, Rew_true in T3_BENCH:
        m = build_model('IO', Mbar, mu_true, Rew_true, Imw, math.radians(d_deg), eta)
        Ue2 = float(m['U2'][0])
        fe = Ue2 / float(np.sum(m['U2']))
        m1, m2 = p_io['m1'], p_io['m2']
        Se = (m1 * c12**2 + m2 * s12**2) * c13**2
        sin_eta_rec = (fe * (m1 + m2) - Se) / (2.0 * math.sqrt(m1 * m2) * c12 * s12 * c13**2)
        m_light_rec = c13**2 * math.sqrt((m1*c12**2 - m2*s12**2)**2 + 4.0*m1*m2*c12**2*s12**2*max(0.0, 1.0 - sin_eta_rec**2))
        assert abs(m_light_rec - abs(m['m_light'])) / abs(m['m_light']) < 1e-3

        m_xe, _ = compute_0nubb(m['Theta'], m['M1'], m['M2'], m['m_light'], '136Xe')
        m_ge, _ = compute_0nubb(m['Theta'], m['M1'], m['M2'], m['m_light'], '76Ge')
        A1, B1, R1, A01 = two_isotope_ABtilde(Mbar, Ue2, m_light_rec, '136Xe')
        A2, B2, R2, A02 = two_isotope_ABtilde(Mbar, Ue2, m_light_rec, '76Ge')
        Mlin = np.array([[B1**2, -2.0*A1*B1], [B2**2, -2.0*A2*B2]])
        Minv = np.linalg.inv(Mlin)
        X0, Y0 = Minv @ np.array([m_xe**2 - A1**2, m_ge**2 - A2**2])
        mu0, cos0 = math.sqrt(float(X0)), float(Y0) / math.sqrt(float(X0))
        cos_true = math.cos(2.0 * Rew_true + m['chi_e'])
        rel_mu, err_cos = abs(mu0 - mu_true) / mu_true, abs(cos0 - cos_true)
        assert rel_mu < 1e-3 and err_cos < 2e-3

        # Exact finite +1% Xe, +1% Ge, +10% Ge perturbations
        X_x1, Y_x1 = Minv @ np.array([(1.01*m_xe)**2 - A1**2, m_ge**2 - A2**2])
        X_g1, Y_g1 = Minv @ np.array([m_xe**2 - A1**2, (1.01*m_ge)**2 - A2**2])
        X_g10, _   = Minv @ np.array([m_xe**2 - A1**2, (1.10*m_ge)**2 - A2**2])
        mu_x1, cl_x1 = math.sqrt(X_x1), Y_x1 / math.sqrt(X_x1)
        mu_g1, cl_g1 = math.sqrt(X_g1), Y_g1 / math.sqrt(X_g1)
        # Exact analytic mu^2=0 threshold eps_Ge_crit:
        eps_ge_crit_num = math.sqrt(max(0.0, 1.0 - X0 / (Minv[0, 1] * m_ge**2))) - 1.0
        eps_ge_crit_ana = math.sqrt(1.0 + ((mu0 * B2)**2 / m_ge**2) * (R1 / R2 - 1.0)) - 1.0
        assert abs(eps_ge_crit_num - eps_ge_crit_ana) < 1e-4

        # Linearized 2D 1% quadrature (independent 1% on Xe and Ge)
        dX_x, dY_x = Minv[:, 0] * (0.02 * m_xe**2)
        dX_g, dY_g = Minv[:, 1] * (0.02 * m_ge**2)
        dmu_2d = math.hypot(0.5*dX_x/X0, 0.5*dX_g/X0)
        dcl_2d = math.hypot(dY_x/mu0 - cos0*0.5*dX_x/X0, dY_g/mu0 - cos0*0.5*dX_g/X0)

        g10_str = f"mu^2={X_g10:+.2e}<0" if X_g10 < 0 else f"mu={math.sqrt(X_g10):.2e} ({(math.sqrt(X_g10)/mu_true-1)*100:+.1f}%)"
        print(f"       {label:27s} | LO err=({rel_mu:.1e},{err_cos:.1e}) | +1%Xe: dmu={(mu_x1/mu_true-1)*100:+5.1f}%, cos={cl_x1:+.4f} "
              f"| +1%Ge: dmu={(mu_g1/mu_true-1)*100:+5.1f}%, cos={cl_g1:+.4f} | +10%Ge: {g10_str} | eps_Ge^crit={eps_ge_crit_num*100:+5.2f}% | 2D(1%)=({dmu_2d*100:4.1f}%,{dcl_2d:.3f})")

        # Explicitly assert reviewer Point 2 checks!
        if "0.2GeV" in label:
            assert abs(cos_true - 0.28) < 0.01 and abs(cl_g1 - (-0.0425)) < 0.005 and X_g10 < 0
        if "0.5GeV" in label or "1.0GeV" in label:
            assert X_g10 < 0

        t3_cache[label] = dict(m=m, Mbar=Mbar, mu_true=mu_true, cos_true=cos_true,
                               A1=A1, B1=B1, A01=A01, A2=A2, B2=B2, A02=A02, Minv=Minv, m_xe=m_xe, m_ge=m_ge)

    # 4C. Direct NME/LEC shifts from fixed measured half-lives T_1/2^(Xe), T_1/2^(Ge)
    print("\n  [4C] Single-parameter correlated vs uncorrelated chiEFT NME/LEC shifts (fixed measured T_1/2^Xe, T_1/2^Ge):")
    for label in ("IO-low (0.2GeV, destruct)", "IO-mid (0.5GeV, destruct)", "IO-A   (1.0GeV, destruct)", "IO-C   (2.5GeV, destruct)"):
        c = t3_cache[label]
        m = c['m']
        print(f"       --- {label} (true mu={c['mu_true']:.3e}, cos={c['cos_true']:+.4f}) ---")
        for sname, kw_xe, kw_ge in [
            ("Corr M0 +20%",       dict(s_M0=1.2),   dict(s_M0=1.2)),
            ("Corr g1_NN +50%",    dict(s_g1NN=1.5), dict(s_g1NN=1.5)),
            ("Corr g_nu_NN0 +30%", dict(s_gnu=1.3),  dict(s_gnu=1.3)),
            ("Uncorr M0_Ge +5%",   dict(),           dict(s_M0=1.05)),
            ("Uncorr M0_Ge +20%",  dict(),           dict(s_M0=1.20)),
        ]:
            def _minf(iso, A0m, kw):
                a0 = A_chiEFT(0.0, iso, **kw)
                a1 = A_chiEFT(m['M1'], iso, **kw)
                a2 = A_chiEFT(m['M2'], iso, **kw)
                mbb = m['m_light'] + (m['Theta'][0,0]**2*(m['M1']*1e9)*a1 + m['Theta'][0,1]**2*(m['M2']*1e9)*a2)/a0
                return abs(mbb) * abs(a0) / A0m
            m1i = _minf('136Xe', c['A01'], kw_xe)
            m2i = _minf('76Ge',  c['A02'], kw_ge)
            X, Y = c['Minv'] @ np.array([m1i**2 - c['A1']**2, m2i**2 - c['A2']**2])
            if X <= 0:
                out = f"UNPHYSICAL mu^2={X:+.2e} < 0"
            else:
                mr = math.sqrt(X); cr = Y / mr
                fl = " [|cos|>1 UNPHYS]" if abs(cr) > 1.0 else ""
                out = f"mu={mr:.3e} ({(mr/c['mu_true']-1)*100:+6.1f}%), cos={cr:+.4f}{fl}"
            print(f"         {sname:20s}: {out}")

    # 4D. Realistic Correlated chiEFT NME+LEC Monte Carlo (Dekens et al. 2402.07993 scale -> precision threshold)
    print("\n  [4D] Realistic chiEFT NME+LEC Monte Carlo (N=4000 draws; nuclear params M0,MFsd,mb^2 + correlated LECs g_nu,g1_NN):")
    N_MC = 4000
    for label in ("IO-low (0.2GeV, destruct)", "IO-mid (0.5GeV, destruct)", "IO-A   (1.0GeV, destruct)", "IO-C   (2.5GeV, destruct)"):
        c = t3_cache[label]
        m = c['m']
        print(f"       --- {label} ---")
        for desc, sig_nme, rho, sig_gnu, sig_g1 in [
            ("Current 2402.07993 (20% NME, rho=0.00, 30%/50% LEC)",  0.20, 0.00, 0.30, 0.50),
            ("Current + med corr (20% NME, rho=0.50, 30%/50% LEC)",  0.20, 0.50, 0.30, 0.50),
            ("Current + hi corr  (20% NME, rho=0.80, 30%/50% LEC)",  0.20, 0.80, 0.30, 0.50),
            ("Current + vhi corr (20% NME, rho=0.95, 30%/50% LEC)",  0.20, 0.95, 0.30, 0.50),
            ("Future ab-initio   ( 5% NME, rho=0.90, 10%/10% LEC)",  0.05, 0.90, 0.10, 0.10),
            ("GeV-scale target   ( 1% NME, rho=0.90,  2%/ 2% LEC)",  0.01, 0.90, 0.02, 0.02),
            ("Full-mass target   (0.3% NME, rho=0.90, 0.5% LEC)",    0.003, 0.90, 0.005, 0.005),
        ]:
            def _corr_pair(sig):
                zc = rng.normal(0.0, 1.0, N_MC)
                z1 = rng.normal(0.0, 1.0, N_MC)
                z2 = rng.normal(0.0, 1.0, N_MC)
                return np.exp(sig * (math.sqrt(rho)*zc + math.sqrt(1.0-rho)*z1)), np.exp(sig * (math.sqrt(rho)*zc + math.sqrt(1.0-rho)*z2))
            M0_1, M0_2 = _corr_pair(sig_nme)
            MF_1, MF_2 = _corr_pair(sig_nme)
            mb2_1, mb2_2 = _corr_pair(sig_nme)
            mb_1, mb_2 = np.sqrt(mb2_1), np.sqrt(mb2_2)
            s_gnu = np.exp(rng.normal(0.0, sig_gnu, N_MC))
            s_g1  = np.exp(rng.normal(0.0, sig_g1,  N_MC))
            n_neg = n_bad = n_good = 0
            for k in range(N_MC):
                def _mi(iso, A0m, sM0, smb, sMF, sg, sg1):
                    a0 = A_chiEFT(0.0,     iso, s_M0=sM0, s_mb=smb, s_MFsd=sMF, s_gnu=sg, s_g1NN=sg1)
                    a1 = A_chiEFT(m['M1'], iso, s_M0=sM0, s_mb=smb, s_MFsd=sMF, s_gnu=sg, s_g1NN=sg1)
                    a2 = A_chiEFT(m['M2'], iso, s_M0=sM0, s_mb=smb, s_MFsd=sMF, s_gnu=sg, s_g1NN=sg1)
                    mbb = m['m_light'] + (m['Theta'][0,0]**2*(m['M1']*1e9)*a1 + m['Theta'][0,1]**2*(m['M2']*1e9)*a2)/a0
                    return abs(mbb) * abs(a0) / A0m
                m1i = _mi('136Xe', c['A01'], M0_1[k], mb_1[k], MF_1[k], s_gnu[k], s_g1[k])
                m2i = _mi('76Ge',  c['A02'], M0_2[k], mb_2[k], MF_2[k], s_gnu[k], s_g1[k])
                X, Y = c['Minv'] @ np.array([m1i**2 - c['A1']**2, m2i**2 - c['A2']**2])
                if X <= 0:
                    n_neg += 1; n_bad += 1
                else:
                    mr = math.sqrt(X); cr = Y / mr
                    if abs(cr) > 1.0:
                        n_bad += 1
                    elif abs(mr / c['mu_true'] - 1.0) < 0.20 and abs(cr - c['cos_true']) < 0.20:
                        n_good += 1
            print(f"         {desc:52s} | P(mu^2<0)={100*n_neg/N_MC:5.1f}% | P(unphys)={100*n_bad/N_MC:5.1f}% | P(20%,0.2)={100*n_good/N_MC:5.1f}%")
            if "Current 2402.07993" in desc:
                assert 100*n_bad/N_MC > 60.0
            if "Current + vhi corr" in desc:
                assert 100*n_bad/N_MC > 25.0
            if "Full-mass target" in desc:
                assert 100*n_good/N_MC > 95.0

    # =========================================================================
    # PART 5: PROPOSITION 4 — CP-EVEN BLINDNESS OF GW LEPTOGENESIS (2504.07819)
    # =========================================================================
    print("\n" + "=" * 78)
    print("PART 5: PROPOSITION 4 — CP-EVEN BLINDNESS OF GW LEPTOGENESIS (2504.07819 / 1408.2498)")
    print("=" * 78)

    lam_S, lam_SH = 0.382, 0.317
    lam_H = (m_H**2) / (2.0 * (246.22)**2)
    mS0   = 100.0
    mu_S2 = mS0**2 - lam_SH * (246.22)**2
    mN1, mN2 = 1000.0, 1500.0
    h_mat = np.array([
        [1.2e-6 * np.exp(0.3j), 2.5e-6 * np.exp(1.1j)],
        [0.9e-6 * np.exp(1.7j), 1.8e-6 * np.exp(0.2j)],
        [1.5e-6 * np.exp(2.4j), 2.1e-6 * np.exp(0.8j)],
    ], dtype=complex)
    a21 = 0.01 * np.exp(0.7j)
    a11 = 1.0e-4 * np.exp(1.2j)

    def gw_model_observables(h_in, a21_in, a11_in, T=120.0):
        g_w, gp_w, yt = 0.652, 0.357, 0.99
        c_h = (3*g_w**2 + gp_w**2 + 4*yt**2)/16.0 + lam_H/2.0 + lam_SH/12.0
        c_s = lam_S/4.0 + lam_SH/3.0
        mu_s2_T = mu_S2 + c_s * T**2
        ws_int  = math.sqrt(max(0.0, -mu_s2_T / lam_S))
        mS_int  = math.sqrt(max(0.0, -2.0 * mu_s2_T))
        mu_hhs  = 2.0 * lam_SH * ws_int
        hdh = h_in.conj().T @ h_in
        K1, K2, K21 = float(np.real(hdh[0, 0])), float(np.real(hdh[1, 1])), abs(a21_in)**2
        # Exact vertex & self-energy CP invariants from Le Dall & Ritz (1408.2498) / Liu & Wu (2504.07819):
        cp_v_LL = float(np.imag(hdh[0, 1] * mu_hhs * a21_in)) / (K2 * mN2)
        cp_v_RL = float(np.imag(hdh[0, 1] * mu_hhs * np.conj(a21_in))) / (K2 * mN2)
        cp_s_LL = float(np.imag(hdh[0, 1] * a11_in * np.conj(a21_in))) / K2
        cp_s_LR = float(np.imag(hdh[0, 1] * np.conj(a11_in) * np.conj(a21_in))) / K2
        cp_s_RL = float(np.imag(hdh[0, 1] * a11_in * a21_in)) / K2
        cp_s_RR = float(np.imag(hdh[0, 1] * np.conj(a11_in) * a21_in)) / K2
        cp_0    = float(np.imag(hdh[1, 0]**2)) / K2
        return dict(c_h=c_h, c_s=c_s, mS_int=mS_int, mu_hhs=mu_hhs, K1=K1, K2=K2, K21=K21,
                    cp_v_LL=cp_v_LL, cp_v_RL=cp_v_RL,
                    cp_s_LL=cp_s_LL, cp_s_LR=cp_s_LR, cp_s_RL=cp_s_RL, cp_s_RR=cp_s_RR, cp_0=cp_0)

    obs_0  = gw_model_observables(h_mat,        a21,        a11)
    obs_cc = gw_model_observables(h_mat.conj(), a21.conj(), a11.conj())
    obs_z2 = gw_model_observables(h_mat,       -a21,       -a11)

    for label, o in [("CP conjugation (h,a)->(h*,a*)", obs_cc), ("Z2 flip a_ij -> -a_ij", obs_z2)]:
        d_even = max(abs(o[k] - obs_0[k]) for k in ('c_h', 'c_s', 'mS_int', 'mu_hhs', 'K1', 'K2', 'K21'))
        rv = (o['cp_v_LL']/obs_0['cp_v_LL'], o['cp_v_RL']/obs_0['cp_v_RL'])
        rs = (o['cp_s_LL']/obs_0['cp_s_LL'], o['cp_s_LR']/obs_0['cp_s_LR'],
              o['cp_s_RL']/obs_0['cp_s_RL'], o['cp_s_RR']/obs_0['cp_s_RR'])
        r0 = o['cp_0'] / obs_0['cp_0']
        print(f"  [5] {label:32s} | max|d CP-even/GW/K|={d_even:.1e} | v=({rv[0]:+.1f},{rv[1]:+.1f}) | s=({rs[0]:+.1f},{rs[1]:+.1f},{rs[2]:+.1f},{rs[3]:+.1f}) | eps0={r0:+.1f}")
        assert d_even == 0.0
        assert all(abs(x + 1.0) < 1e-14 for x in rv)
        if "CP conjugation" in label:
            assert all(abs(x + 1.0) < 1e-14 for x in rs) and abs(r0 + 1.0) < 1e-14
        else:
            assert all(abs(x - 1.0) < 1e-14 for x in rs) and abs(r0 - 1.0) < 1e-14

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED CLEANLY! Total runtime: {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
