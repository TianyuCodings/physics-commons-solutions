#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-001046 (PC-1046):
"Exact Identifiability, 0nubb-Leptogenesis Phase Alignment, and CP-Selection
Theorems for Testable Minimal 2-RHN Leptogenesis vs Gravitational-Wave Probes."

Dependencies: Python 3 standard library, numpy, scipy ONLY.
Zero network calls, zero local file I/O, deterministic execution (< 60 s).
Reproduces every theorem, identity, benchmark, and bound reported in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import zeta

T_START = time.time()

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

# Spectator susceptibility matrix C (2207.01651 Sec. 2 / 2305.14427 Eq. (2.6))
C_diag = 257.0 / 711.0
C_off  = 20.0  / 711.0

# Momentum-averaged relativistic rates (2207.01651 Table 1)
g0_bar, g1_bar, g2_bar = 0.0091, 0.0051, -0.0022
s0_bar, s1_bar, s2_bar = 0.0434, 0.0086, -0.0165
om_M_bar = 8.75e-3

# NuFIT 6.0 (arXiv:2410.05380, Table 1, IC24 with SK-atm; IC19 w/o SK-atm NO delta = 177 deg)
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

# 2024 chiEFT 0nubb nuclear amplitudes (de Vries et al., arXiv:2407.10560 Table 1 & App. B)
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

def pmns(ordering, delta, eta):
    p = NUFIT6[ordering]
    s12, c12 = math.sqrt(p['s12_2']), math.sqrt(1.0 - p['s12_2'])
    s13, c13 = math.sqrt(p['s13_2']), math.sqrt(1.0 - p['s13_2'])
    s23, c23 = math.sqrt(p['s23_2']), math.sqrt(1.0 - p['s23_2'])
    U23 = np.array([[1, 0, 0], [0, c23, s23], [0, -s23, c23]], dtype=complex)
    U13 = np.array([[c13, 0, s13*np.exp(-1j*delta)], [0, 1, 0],
                    [-s13*np.exp(1j*delta), 0, c13]], dtype=complex)
    U12 = np.array([[c12, s12, 0], [-s12, c12, 0], [0, 0, 1]], dtype=complex)
    P   = np.diag([1.0, np.exp(1j*eta), 1.0])
    return U23 @ U13 @ U12 @ P

def light_pair(ordering):
    p = NUFIT6[ordering]
    return (1, 2, p['m2'], p['m3']) if ordering == 'NO' else (0, 1, p['m1'], p['m2'])

def jarlskog(ordering, delta):
    p = NUFIT6[ordering]
    s12, c12 = math.sqrt(p['s12_2']), math.sqrt(1.0 - p['s12_2'])
    s13, c13 = math.sqrt(p['s13_2']), math.sqrt(1.0 - p['s13_2'])
    s23, c23 = math.sqrt(p['s23_2']), math.sqrt(1.0 - p['s23_2'])
    return c12 * s12 * c23 * s23 * (c13**2) * s13 * math.sin(delta)

def build_model(ordering, Mbar, mu, Rew, Imw, delta, eta, xi=1):
    """
    Exact Lagrangian-consistent 3+2 seesaw:
      L = -bar(L) Y tilde(Phi) N_R - (1/2) bar(N_R^c) M N_R + h.c.
      U_nu m_nu^d U_nu^T + Theta M Theta^T = 0,  Theta = +v_EW Y M^{-1}.
      Theta = i U_nu sqrt(m_nu^d) R(omega) M^{-1/2},  Y = (1/v_EW) Theta M.
    """
    M1, M2 = Mbar * (1.0 - 0.5 * mu), Mbar * (1.0 + 0.5 * mu)
    U = pmns(ordering, delta, eta)
    w = complex(Rew, Imw)
    cw, sw = np.cos(w), np.sin(w)
    a, b, ma, mb = light_pair(ordering)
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

def A_chiEFT(M_GeV, iso):
    d = ISOTOPES[iso]
    if M_GeV < 2.0:
        Mint = d['M0'] / (1.0 + M_GeV / d['ma'] + (M_GeV / d['mb'])**2)
        gnu  = g_nu_NN0 * (1.0 + (M_GeV / m_c)**2) / (1.0 + (M_GeV / m_c)**2 * (M_GeV / d['md'])**2)
        return -Mint - 2.0 * gnu * (m_pi**2) * d['MFsd'] / (g_A**2)
    bracket = (5.0 / 6.0) * g1_pipi * (d['MGTpp'] + d['MTpp']) - (2.0 / g_A**2) * g1_NN * d['MFsd']
    return -2.0 * eta_QCD(M_GeV) * (m_pi**2 / M_GeV**2) * bracket

def compute_0nubb(Theta, M1, M2, m_light, iso='136Xe'):
    A0, A1, A2 = A_chiEFT(0.0, iso), A_chiEFT(M1, iso), A_chiEFT(M2, iso)
    mbb_bar = m_light + (Theta[0, 0]**2 * (M1 * 1e9) * A1 + Theta[0, 1]**2 * (M2 * 1e9) * A2) / A0
    d = ISOTOPES[iso]
    rate = d['G01'] * (g_A**4) * ((V_ud**2) * abs(mbb_bar) / m_e_eV * abs(A0))**2
    return abs(mbb_bar), (1.0 / rate if rate > 0.0 else float('inf'))

def mbb_from_T12(T12, iso='136Xe'):
    d = ISOTOPES[iso]
    A0 = abs(A_chiEFT(0.0, iso))
    return m_e_eV / ((V_ud**2) * A0 * (g_A**2) * math.sqrt(d['G01'] * T12))

def one_loop_dm_ee_eV(Theta, M1, M2):
    """Exact 1-loop EW radiative neutrino-mass shift |delta m_ee^(1-loop)| in eV (Pilaftsis / 2407.10560)."""
    def F_1L(M):
        return (M**3 / (4.0 * math.pi * v_EW)**2) * (
            (3.0 * m_Z**2 / (M**2 - m_Z**2)) * math.log(M**2 / m_Z**2)
            + (m_H**2 / (M**2 - m_H**2)) * math.log(M**2 / m_H**2)
        )
    dm_GeV = Theta[0, 0]**2 * F_1L(M1) + Theta[0, 1]**2 * F_1L(M2)
    return abs(dm_GeV) * 1e9

def hnl_lifetime_approx_s(M_GeV, U2_tot):
    """Conservative upper bound on HNL lifetime tau_N (GeV^-1 -> s) for BBN check (tau_N << 0.1 s)."""
    # Leading leptonic + semi-leptonic width Gamma_N >= ~8 * G_F^2 M^5 U^2 / (192 pi^3) for M >= 0.5 GeV
    hbar_GeV_s = 6.582119569e-25
    Gamma_GeV = 8.0 * (G_F**2) * (M_GeV**5) * U2_tot / (192.0 * math.pi**3)
    return hbar_GeV_s / Gamma_GeV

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

def solve_qke(Y, M1, M2, x_end=1.0, phase_switch=150.0, rtol=1e-7, atol=1e-15, force_full=False):
    """
    Full nonlinear momentum-averaged QKE solver in CP-split variables (dp = r_+ - I, r_-, mu_{B/3-L_a})
    from Hernandez, Lopez-Pavon, Rius, Sandner (2207.01651 / 2305.14427 Eqs. (2.1)-(2.11)).
    Uses DOP853 up to x_sw and Radau with quasi-static off-diagonal elimination beyond x_sw.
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


# =============================================================================
# PART 1: THEOREM 1 — FUNDAMENTAL DOMAIN, GLOBAL 4-TO-1 FIBER, JARLSKOG
#         DETERMINANT INVERSION, RESOLVED SUM RULE & CP-CONJUGATION RULE
# =============================================================================

print("=" * 78)
print("PART 1: THEOREM 1 — IDENTIFIABILITY, JARLSKOG DETERMINANT & CP SELECTION RULE")
print("=" * 78)
rng = np.random.default_rng(20261046)

# 1A. Seesaw sum rule, W_alpha^+/- exact identities, and det M(delta) = -/+ 4 m_a m_b J_CP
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
        # Seesaw sum rule: U m_nu^d U^T + Theta M Theta^T = 0
        ss_res = m['U'] @ np.diag(m['m_eV']) @ m['U'].T + m['Theta'] @ np.diag([m['M1']*1e9, m['M2']*1e9]) @ m['Theta'].T
        max_err_ss = max(max_err_ss, float(np.max(np.abs(ss_res))) / mb)
        # Exact W_alpha^+ and W_alpha^- (in eV)
        u1sq = np.abs(m['Theta'][:, 0])**2
        u2sq = np.abs(m['Theta'][:, 1])**2
        Wp = (m['M1'] * 1e9) * u1sq + (m['M2'] * 1e9) * u2sq
        Wm = (m['M1'] * 1e9) * u1sq - (m['M2'] * 1e9) * u2sq
        sum_Wp_th = (ma + mb) * math.cosh(2.0 * Imw)
        sum_Wm_th = (ma - mb) * math.cos(2.0 * Rew)
        max_err_Wp = max(max_err_Wp, abs(float(np.sum(Wp)) - sum_Wp_th) / sum_Wp_th)
        max_err_Wm = max(max_err_Wm, abs(float(np.sum(Wm)) - sum_Wm_th) / (ma + mb))
        # Exact Jarlskog-determinant linear system
        Se, Smu, Mmat = exact_M_and_S(ordering, d)
        lhs = np.array([Wp[0] - Se * math.cosh(2.0 * Imw), Wp[1] - Smu * math.cosh(2.0 * Imw)])
        rhs = math.sinh(2.0 * Imw) * (Mmat @ np.array([math.sin(eta), math.cos(eta)]))
        max_err_lin = max(max_err_lin, float(np.linalg.norm(lhs - rhs)) / (sum_Wp_th))
        det_th = sign_det * 4.0 * ma * mb * jarlskog(ordering, d)
        max_err_det = max(max_err_det, abs(float(np.linalg.det(Mmat)) - det_th) / (4.0 * ma * mb))

print(f"  [1A] Seesaw sum rule max rel err (200 trials)      : {max_err_ss:.2e}")
print(f"       sum(W_a^+) = (m_a+m_b) cosh(2 Im w) rel err   : {max_err_Wp:.2e}")
print(f"       sum(W_a^-) = (m_a-m_b) cos(2 Re w)  rel err   : {max_err_Wm:.2e}")
print(f"       Linear inversion W^+ - S cosh = sinh M [s,c]  : {max_err_lin:.2e}")
print(f"       det M(delta) = -/+ 4 m_a m_b J_CP   rel err   : {max_err_det:.2e}")
assert max(max_err_ss, max_err_Wm) < 1e-11 and max(max_err_Wp, max_err_lin, max_err_det) < 1e-14

# 1B. Exact Casas-Ibarra fundamental-domain equivalence & N1 <-> N2 invariance
m_base = build_model('IO', 1.0, 6e-3, 0.35, 3.7, math.radians(274.0), 1.45, xi=+1)
yb_base, _ = solve_qke(m_base['Y'], m_base['M1'], m_base['M2'])
max_fund_Y = 0.0
for xi_v, Imw_v, eta_v, Rew_v in [
    (+1, -3.7, 1.45 + math.pi, -0.35),
    (-1, +3.7, 1.45 + math.pi, +0.35),
    (-1, -3.7, 1.45,           -0.35),
]:
    m_eq = build_model('IO', 1.0, 6e-3, Rew_v, Imw_v, math.radians(274.0), eta_v, xi=xi_v)
    diff_Y = min(float(np.max(np.abs(m_eq['Y'] - s0 * m_base['Y'] @ np.diag([1.0, s2]))))
                 for s0 in (1, -1, 1j, -1j) for s2 in (1, -1))
    max_fund_Y = max(max_fund_Y, diff_Y / float(np.max(np.abs(m_base['Y']))))
P_swap = np.array([[0.0, 1.0], [1.0, 0.0]])
yb_swap, _ = solve_qke(m_base['Y'] @ P_swap, m_base['M2'], m_base['M1'])
rel_swap = abs(yb_swap - yb_base) / abs(yb_base)
print(f"  [1B] Fundamental domain (all 4 xi,sgn(Im w) branches) max rel |dY|: {max_fund_Y:.2e}")
print(f"       N1 <-> N2 permutation invariance in full QKE rel |dYB|       : {rel_swap:.2e}")
assert max_fund_Y < 1e-14 and rel_swap < 1e-10

# 1C. Global 4-to-1 Fiber Theorem on T^2 (without delta) — closed-form preimage solver
def solve_all_preimages_without_delta(ordering, fe, fmu):
    """
    Closed-form algebraic solver for ALL preimages (delta, eta) in [0,2pi)^2 of (fe, fmu)
    at large Im(omega) (f_alpha = |v_alpha|^2 / (m_a + m_b)).
    """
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
            # fmu*msum = A0 + A_c cos(d) + A_s sin(d)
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
        # fe*msum - Se = -2 sqrt(m2 m3) s12 c13 s13 sin(eta + delta)  -> fixes psi = eta + delta!
        sin_psi = (fe * msum - Se) / (-2.0 * math.sqrt(m2 * m3) * s12 * c13 * s13)
        if abs(sin_psi) >= 1.0 - 1e-12:
            return []
        psi_base = math.asin(sin_psi)
        for psi_cand in (psi_base % (2*math.pi), (math.pi - psi_base) % (2*math.pi)):
            sp, cp = math.sin(psi_cand), math.cos(psi_cand)
            # Substitute eta = psi - delta into fmu*msum:
            # sin(eta) = sp cos(d) - cp sin(d); sin(eta - d)? No: fmu*msum = B0 + Bc cos(d) + Bs sin(d)!
            # Check: Smu(d) = m2*(c12^2 c23^2 + s12^2 s23^2 s13^2) + m3 s23^2 c13^2 - 2 m2 c12 s12 c23 s23 s13 cos(d)
            # and M_mu(d)@[sin(eta), cos(eta)] = -2 sqrt(m2 m3) s23 c13 [c12 c23 sin(eta) - s12 s23 s13 sin(psi)]!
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

# 1D. Exact CP-conjugation selection rule C_exact: (delta, eta, Rew, Imw) -> (-delta, pi-eta, -Rew, +Imw)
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

# 1E. NuFIT 6.0 Jarlskog-determinant precision bound table (sig_f/f = 1%, sig_delta = 10 deg; eta = 0.7)
print("  [1E] NuFIT 6.0 Jarlskog-determinant sign-SNR table (sig_f/f = 1%, sig_delta = 10 deg, eta = 0.70):")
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


# =============================================================================
# PART 2: QKE SOLVER CALIBRATION & SWITCHING ACCURACY VERIFICATION
# =============================================================================

print("\n" + "=" * 78)
print("PART 2: QKE SOLVER CALIBRATION (2207.01651 EQ. (3.24)) & SWITCHING ACCURACY")
print("=" * 78)

# 2A. Exact sign & magnitude calibration against Hernandez et al. (2207.01651) overdamped wLNV formula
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
print(f"  [2A] Overdamped wLNV calibration vs 2207.01651 Eq. (3.24) (Lambda_ov={Lam_ov_cal:.3f}):", flush=True)
print(f"       Full QKE = {yb_qke_cal:+.4e}, Analytical = {yb_ana_cal:+.4e}, ratio = {ratio_cal:+.4f}", flush=True)
assert ratio_cal > 0.70 and ratio_cal < 1.25

# 2B. Switched (DOP853 -> Radau) vs Unswitched full 11-component DOP853 cross-check
m_sw = build_model('NO', 0.3, 1.0e-5, 0.45, 3.0, math.radians(270.0), 2.30)
yb_switched, _   = solve_qke(m_sw['Y'], m_sw['M1'], m_sw['M2'], force_full=False)
yb_unswitched, _ = solve_qke(m_sw['Y'], m_sw['M1'], m_sw['M2'], force_full=True)
rel_sw = abs(yb_switched - yb_unswitched) / abs(yb_unswitched)
print(f"  [2B] Switched vs unswitched 11-component DOP853 cross-check:", flush=True)
print(f"       switched={yb_switched:+.6e}, full={yb_unswitched:+.6e}, rel_err={rel_sw:.2e}", flush=True)
assert rel_sw < 5e-3


# =============================================================================
# PART 3: THEOREM 2 — 0nubb-LEPTOGENESIS PHASE ALIGNMENT, TILTED-ELLIPSE
#         SIGN BANDS, IO UNITARITY OPPOSITION & NULL-0nubb FUNNEL COROLLARY
# =============================================================================

print("\n" + "=" * 78)
print("PART 3: THEOREM 2 — 0nubb PHASE FACTORIZATION, TILTED ELLIPSES & FUNNEL SIGN")
print("=" * 78)

# 3A. Exact factorization m_bb^light = v_e u_e, exact CP-invariant formulas, exact IO unitarity identity
max_fac_err = max_ilnv_err = max_ilnc_err = max_unit_err = max_etapi2_err = 0.0
for ordering in ('NO', 'IO'):
    a, b, ma, mb = light_pair(ordering)
    for _ in range(50):
        Mbar, mu = float(rng.uniform(0.5, 5.0)), float(10.0**rng.uniform(-4, -2))
        Rew, Imw = float(rng.uniform(0, math.pi)), float(rng.uniform(0.5, 4.0))
        d, eta   = float(rng.uniform(0, 2*math.pi)), float(rng.uniform(0, 2*math.pi))
        m = build_model(ordering, Mbar, mu, Rew, Imw, d, eta)
        # Factorization m_bb^light = v_e * u_e
        max_fac_err = max(max_fac_err, abs(m['m_light'] - m['v'][0] * m['u'][0]) / mb)
        # Exact LNV invariant I_LNV = Im[((Y^dag Y)_12)^2]
        Y = m['Y']; M1, M2 = m['M1'], m['M2']
        YdY = Y.conj().T @ Y
        I_lnv_num = float(np.imag(YdY[0, 1]**2))
        I_lnv_ana = (M1 * M2 / (2.0 * v_EW**4)) * ((ma*1e-9)**2 - (mb*1e-9)**2) * math.sinh(2*Imw) * math.sin(2*Rew)
        scale_lnv = (M1 * M2 / (2.0 * v_EW**4)) * ((ma + mb)*1e-9)**2 * math.cosh(2*Imw)
        max_ilnv_err = max(max_ilnv_err, abs(I_lnv_num - I_lnv_ana) / scale_lnv)
        # Exact flavored LNC invariant I_LNC^(alpha) = Im[(Y^dag Y)_12 Y_{a1} Y_{a2}^*] (sums identically to 0!)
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

# Check exact eta = pi/2 IO identity: |u_mu v_mu| sin(chi_mu - chi_e) = -|u_tau v_tau| sin(chi_tau - chi_e) = -2 sqrt(m1 m2)/(c12 s12 c13^2) J_CP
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

# Exact maxima of |chi_e| in IO and NO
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

# 3B. Full Nonlinear QKE 12-Point Harmonic Purity, Tilted-Ellipse & Null-0nubb Funnel Benchmarks
BENCHMARKS = [
    # (name, ordering, Mbar, mu, Imw, d_deg, eta, note)
    ("IO-ref", "IO", 1.0, 5.0e-3, 2.75, 274.0, 0.85, "weak-washout solar-aligned baseline (KLZ800-safe)"),
    ("IO-A",   "IO", 1.0, 6.0e-3, 3.70, 274.0, 1.45, "NuFIT6 IO bfp mu-slow, KLZ800-safe everywhere"),
    ("IO-A*",  "IO", 1.0, 7.0e-3, 3.70, 274.0, 1.32, "NuFIT6 IO bfp mu-slow, YB(fun) ~ YB_obs"),
    ("IO-B",   "IO", 1.0, 7.2e-3, 3.70, 274.0, 1.85, "NuFIT6 IO bfp tau-slow WRONG-SIGN twin"),
    ("IO-C",   "IO", 2.5, 1.5e-2, 4.20, 335.0, 1.55, "above CHARM (>2GeV) mu-slow, right-sign funnel"),
    ("IO-D",   "IO", 2.5, 1.5e-2, 4.20, 205.0, 1.65, "above CHARM (>2GeV) tau-slow WRONG-SIGN funnel"),
    ("NO-A",   "NO", 0.6, 2.0e-3, 3.90, 270.0, 2.30, "NO sub-GeV SHiP benchmark"),
    ("NO-B",   "NO", 2.0, 2.0e-5, 3.50, 212.0, 5.50, "NuFIT6 NO bfp overdamped/sLNV"),
    ("NO-C",   "NO", 2.0, 2.0e-5, 3.50, 270.0, 5.50, "NO maximal-delta overdamped/sLNV"),
]

print("\n  [3B] Full Nonlinear QKE Tilted-Ellipse Verification (8-pt harmonic check per benchmark):")
print("       Name   | Ord | M(GeV) |   mu    |   Ue2    | f=(e,mu,tau)      | YB_max   |  Delta  | P_sign | harm_res | B/A  | T_Xe [min, max] yr   | YB(fun)   | 1L_dm(eV)")
mbb_nexo = mbb_from_T12(T12_NEXO, '136Xe')
Rew_grid8 = np.linspace(0.0, math.pi, 8, endpoint=False)

bench_results = {}
for name, ordering, Mbar, mu, Imw, d_deg, eta, note in BENCHMARKS:
    delta = math.radians(d_deg)
    ybs = []
    for rw in Rew_grid8:
        m = build_model(ordering, Mbar, mu, float(rw), Imw, delta, eta)
        yb, _ = solve_qke(m['Y'], m['M1'], m['M2'])
        ybs.append(yb)
    ybs = np.array(ybs)
    # Discrete Fourier fit YB(Rew) = c_s sin(2 Rew) + c_c cos(2 Rew)
    c_s = float(np.mean(ybs * np.sin(2.0 * Rew_grid8)) * 2.0)
    c_c = float(np.mean(ybs * np.cos(2.0 * Rew_grid8)) * 2.0)
    YBmax = math.hypot(c_s, c_c)
    psi   = math.atan2(c_c, c_s)
    fit   = YBmax * np.sin(2.0 * Rew_grid8 + psi)
    harm_res = float(np.max(np.abs(ybs - fit))) / YBmax

    m0 = build_model(ordering, Mbar, mu, 0.0, Imw, delta, eta)
    chi_e = m0['chi_e']
    Delta_signed = ((psi - chi_e + math.pi) % (2.0 * math.pi)) - math.pi
    Delta_mod    = ((psi - chi_e + 0.5 * math.pi) % math.pi) - 0.5 * math.pi
    P_sign = (2.0 / math.pi) * math.asin(abs(math.sin(Delta_mod)))
    YB_fun_ana = YBmax * math.sin(Delta_signed)

    # Exact 0nubb extremes (funnel center & constructive peak)
    Rew_fun  = (-0.5 * chi_e) % math.pi
    Rew_peak = (0.5 * (math.pi - chi_e)) % math.pi
    mf = build_model(ordering, Mbar, mu, Rew_fun,  Imw, delta, eta)
    mp = build_model(ordering, Mbar, mu, Rew_peak, Imw, delta, eta)
    m_min_xe, T_max_xe = compute_0nubb(mf['Theta'], mf['M1'], mf['M2'], mf['m_light'], '136Xe')
    m_max_xe, T_min_xe = compute_0nubb(mp['Theta'], mp['M1'], mp['M2'], mp['m_light'], '136Xe')
    # Direct QKE solve at exact funnel center
    YB_fun_qke, _ = solve_qke(mf['Y'], mf['M1'], mf['M2'])

    # Analytic A_Xe, B_Xe
    A0 = A_chiEFT(0.0, '136Xe'); AM = A_chiEFT(Mbar, '136Xe')
    h  = 1e-5 * Mbar
    Ap = (A_chiEFT(Mbar + h, '136Xe') - A_chiEFT(Mbar - h, '136Xe')) / (2.0 * h)
    A_Xe = abs(m0['m_light']) * abs(1.0 - AM / A0)
    B_Xe = 0.5 * mu * float(m0['U2'][0]) * (Mbar * 1e9) * abs(Mbar * Ap / A0)
    dm1L = one_loop_dm_ee_eV(mf['Theta'], mf['M1'], mf['M2'])
    tauN = hnl_lifetime_approx_s(Mbar, float(np.sum(m0['U2'])))
    f = m0['U2'] / np.sum(m0['U2'])

    print(f"       {name:6s} | {ordering:3s} | {Mbar:6.2f} | {mu:7.1e} | {m0['U2'][0]:8.2e} | "
          f"({f[0]:.2f},{f[1]:.3f},{f[2]:.3f}) | {YBmax:8.2e} | {Delta_mod:+7.3f} | {P_sign*100:5.1f}% | "
          f"{harm_res:8.1e} | {B_Xe/A_Xe:4.2f} | [{T_min_xe:.1e},{T_max_xe:.1e}] | {YB_fun_qke:+9.2e} | {dm1L:8.1e}")

    assert harm_res < 1.5e-3, f"Harmonic purity failed on {name}: {harm_res}"
    assert abs(YB_fun_qke - YB_fun_ana) / YBmax < 2e-3, f"Funnel analytic mismatch on {name}"
    assert dm1L < 0.05 * abs(m0['m_light']), f"1-loop correction too large on {name}"
    assert tauN < 0.1, f"BBN lifetime failed on {name}: {tauN}"
    bench_results[name] = dict(
        ordering=ordering, Mbar=Mbar, mu=mu, Imw=Imw, delta=delta, eta=eta,
        chi_e=chi_e, YBmax=YBmax, psi=psi, Delta_signed=Delta_signed, Delta_mod=Delta_mod,
        P_sign=P_sign, A_Xe=A_Xe, B_Xe=B_Xe, YB_fun=YB_fun_qke, T_min_xe=T_min_xe, T_max_xe=T_max_xe,
        m_min_xe=m_min_xe, m_max_xe=m_max_xe,
    )

# 3C. Explicit Null-0nubb Cancellation-Funnel Verification at nEXO/LEGEND-1000 (T_Xe > 3.8e28 yr)
print(f"\n  [3C] Null-0nubb Cancellation-Funnel Sign Corollary (T_1/2^Xe > {T12_NEXO:.1e} yr => |m_bb_bar| < {mbb_nexo*1e3:.2f} meV):")
for name in ("IO-A", "IO-A*", "IO-B", "IO-C", "IO-D"):
    b = bench_results[name]
    A_Xe, B_Xe = b['A_Xe'], b['B_Xe']
    # Condition |m_bb_bar| < mbb_nexo => cos(lambda) > (A^2 + B^2 - mbb_nexo^2) / (2 A B)
    cos_min = (A_Xe**2 + B_Xe**2 - mbb_nexo**2) / (2.0 * A_Xe * B_Xe)
    assert abs(cos_min) < 1.0, f"Funnel not accessible for {name}"
    lam_max = math.acos(cos_min)
    # Direct full-QKE evaluation at BOTH edges lambda = -lam_max, 0, +lam_max!
    yb_edges = []
    for lam in (-lam_max, 0.0, +lam_max):
        rw = (0.5 * (lam - b['chi_e'])) % math.pi
        me = build_model(b['ordering'], b['Mbar'], b['mu'], rw, b['Imw'], b['delta'], b['eta'])
        ybe, _ = solve_qke(me['Y'], me['M1'], me['M2'])
        yb_edges.append(ybe)
    same_sign = (all(v > 0 for v in yb_edges) or all(v < 0 for v in yb_edges))
    verdict = "PREDICTS YB > 0 (VIABLE)" if yb_edges[1] > 0 else "PREDICTS YB < 0 (FALSIFIED!)"
    # Also compute exact sign-prediction band [m_low, m_high] and max 2-branch ratio outside band
    u_crit = abs(math.cos(b['Delta_mod']))
    m_band_hi = math.sqrt(max(0.0, A_Xe**2 + B_Xe**2 - 2.0 * A_Xe * B_Xe * u_crit))
    T_band_lo = T12_NEXO * (mbb_nexo / m_band_hi)**2 if m_band_hi > 0 else float('inf')
    print(f"       {name:5s} | lam_max={lam_max:.3f} rad << |Delta|={abs(b['Delta_mod']):.3f} rad | "
          f"YB(-lam, 0, +lam)=({yb_edges[0]:+.2e}, {yb_edges[1]:+.2e}, {yb_edges[2]:+.2e}) | "
          f"Sign band T_Xe > {T_band_lo:.2e} yr | {verdict}")
    assert lam_max < abs(b['Delta_mod']) and same_sign

# 3D. NuFIT 6.0 IO 1-sigma & 3-sigma mu-slow vs tau-slow funnel sign scan (Mbar=1.0 GeV, mu=6e-3, Imw=3.7)
print("\n  [3D] NuFIT 6.0 IO 1-sigma [249,296 deg] & 3-sigma [201,335 deg] funnel-sign scan (M=1.0GeV, mu=6e-3, Imw=3.7):")
etas_opt = np.linspace(0.5, 2.6, 400)
p_io = NUFIT6['IO']
for d_deg in (201, 225, 249, 274, 296, 315, 335):
    d_rad = math.radians(d_deg)
    fmu_arr, ftau_arr = [], []
    for e in etas_opt:
        U = pmns('IO', d_rad, float(e))
        v = U[:, 0]*math.sqrt(p_io['m1']) - 1j*U[:, 1]*math.sqrt(p_io['m2'])
        fv = np.abs(v)**2 / (p_io['m1'] + p_io['m2'])
        fmu_arr.append(float(fv[1])); ftau_arr.append(float(fv[2]))
    e_mu  = float(etas_opt[int(np.argmin(fmu_arr))])
    e_tau = float(etas_opt[int(np.argmin(ftau_arr))])
    parts = []
    for tag, e_opt in (("mu-slow", e_mu), ("tau-slow", e_tau)):
        m0 = build_model('IO', 1.0, 6e-3, 0.0, 3.7, d_rad, e_opt)
        m4 = build_model('IO', 1.0, 6e-3, 0.25*math.pi, 3.7, d_rad, e_opt)
        yb0, _ = solve_qke(m0['Y'], m0['M1'], m0['M2'])
        yb4, _ = solve_qke(m4['Y'], m4['M1'], m4['M2'])
        YBmax = math.hypot(yb0, yb4)
        psi   = math.atan2(yb0, yb4)
        Ds    = ((psi - m0['chi_e'] + math.pi) % (2*math.pi)) - math.pi
        Dm    = ((psi - m0['chi_e'] + 0.5*math.pi) % math.pi) - 0.5*math.pi
        Ps    = (2.0/math.pi)*math.asin(abs(math.sin(Dm)))
        ybf   = YBmax * math.sin(Ds)
        parts.append(f"{tag}(eta={e_opt:.2f}): D={Dm:+.2f}, P={Ps*100:4.1f}%, YB_fun={ybf:+.2e}")
        if d_deg in (249, 274, 296):
            if tag == "mu-slow":  assert ybf > 0.0
            if tag == "tau-slow": assert ybf < 0.0
    print(f"       delta={d_deg:3d} deg | {parts[0]} | {parts[1]}")


# =============================================================================
# PART 4: THEOREM 3 — TWO-ISOTOPE (136Xe + 76Ge) chiEFT LINEAR EXTRACTION
#         OF (mu, cos lambda) WITHOUT COLLIDER DELTA-M RESOLUTION
# =============================================================================

print("\n" + "=" * 78)
print("PART 4: THEOREM 3 — TWO-ISOTOPE (136Xe + 76Ge) LINEAR EXTRACTION OF (mu, cos lam)")
print("=" * 78)

def two_isotope_ABtilde(Mbar, Ue2, m_light_abs, iso):
    A0 = A_chiEFT(0.0, iso)
    AM = A_chiEFT(Mbar, iso)
    h  = 1e-5 * Mbar
    Ap = (A_chiEFT(Mbar + h, iso) - A_chiEFT(Mbar - h, iso)) / (2.0 * h)
    A_I  = m_light_abs * abs(1.0 - AM / A0)
    Bt_I = 0.5 * Ue2 * (Mbar * 1e9) * abs(Mbar * Ap / A0)
    R_I  = abs(Mbar * Ap / (A0 - AM))
    return A_I, Bt_I, R_I

print("  [4A] Nuclear response ratio R_I(M) = |M A_I'(M) / (A_I(0) - A_I(M))| and condition number kappa:")
for Mbar in (0.15, 0.20, 0.50, 0.70, 1.00, 1.50, 1.90, 2.50):
    A1, B1, R_xe = two_isotope_ABtilde(Mbar, 7.5e-8, 0.0185, '136Xe')
    A2, B2, R_ge = two_isotope_ABtilde(Mbar, 7.5e-8, 0.0185, '76Ge')
    # Dimensionless normalized 2x2 matrix for (X, Y) in units of (A1/B1)^2 and (A1/B1)
    Mdim = np.array([[1.0, -2.0], [(B2/B1)**2, -2.0*(A2/A1)*(B2/B1)]])
    kappa_M = float(np.linalg.cond(Mdim))
    rel_diff_R = abs(R_xe - R_ge) / R_ge
    print(f"       M={Mbar:4.2f} GeV | R_Xe={R_xe:.4f}, R_Ge={R_ge:.4f} (diff={rel_diff_R*100:5.2f}%) | kappa={kappa_M:6.1f}")
    assert rel_diff_R > 0.04

print("\n  [4B] Exact noiseless recovery & 1% |m_Xe| error propagation on IO benchmarks:")
for label, Mbar, mu_true, Imw, d_deg, eta, Rew_true in [
    ("IO-low (0.2GeV, destruct)",  0.2, 2.0e-2, 3.0, 274.0, 1.45, 0.50),
    ("IO-mid (0.5GeV, destruct)",  0.5, 1.0e-2, 3.3, 274.0, 1.45, 0.50),
    ("IO-A   (1.0GeV, destruct)",  1.0, 6.0e-3, 3.7, 274.0, 1.45, 0.30),
    ("IO-A   (1.0GeV, construct)", 1.0, 6.0e-3, 3.7, 274.0, 1.45, 1.10),
    ("IO-C   (2.5GeV, destruct)",  2.5, 1.5e-2, 4.2, 335.0, 1.55, 0.20),
]:
    m = build_model('IO', Mbar, mu_true, Rew_true, Imw, math.radians(d_deg), eta)
    Ue2 = float(m['U2'][0])
    # Exact independent determination of |m_bb^light| from f_e = Ue2 / U^2 alone (2407.10560 Eq. 1011, NO delta needed!)
    fe = Ue2 / float(np.sum(m['U2']))
    p_io = NUFIT6['IO']
    c12, s12, c13 = math.sqrt(1-p_io['s12_2']), math.sqrt(p_io['s12_2']), math.sqrt(1-p_io['s13_2'])
    m1, m2 = p_io['m1'], p_io['m2']
    Se = (m1 * c12**2 + m2 * s12**2) * c13**2
    sin_eta_rec = (fe * (m1 + m2) - Se) / (2.0 * math.sqrt(m1 * m2) * c12 * s12 * c13**2)
    cos2_eta_rec = max(0.0, 1.0 - sin_eta_rec**2)
    m_light_rec = c13**2 * math.sqrt((m1*c12**2 - m2*s12**2)**2 + 4.0*m1*m2*c12**2*s12**2*cos2_eta_rec)
    assert abs(m_light_rec - abs(m['m_light'])) / abs(m['m_light']) < 1e-3

    m_xe, T_xe = compute_0nubb(m['Theta'], m['M1'], m['M2'], m['m_light'], '136Xe')
    m_ge, T_ge = compute_0nubb(m['Theta'], m['M1'], m['M2'], m['m_light'], '76Ge')
    A1, B1, _ = two_isotope_ABtilde(Mbar, Ue2, m_light_rec, '136Xe')
    A2, B2, _ = two_isotope_ABtilde(Mbar, Ue2, m_light_rec, '76Ge')
    Mlin = np.array([[B1**2, -2.0*A1*B1], [B2**2, -2.0*A2*B2]])
    X_rec, Y_rec = np.linalg.solve(Mlin, np.array([m_xe**2 - A1**2, m_ge**2 - A2**2]))
    mu_rec   = math.sqrt(max(0.0, float(X_rec)))
    cosl_rec = float(Y_rec) / mu_rec
    cosl_true = math.cos(2.0 * Rew_true + m['chi_e'])
    rel_mu = abs(mu_rec - mu_true) / mu_true
    err_cos = abs(cosl_rec - cosl_true)
    # 1% relative shift in |m_Xe| (=> 2% in m_Xe^2)
    Mlin_inv = np.linalg.inv(Mlin)
    dX, dY = Mlin_inv[:, 0] * (0.02 * m_xe**2)
    dmu_rel  = abs(0.5 * dX / X_rec)
    dcos_abs = abs(dY / mu_rec - cosl_rec * 0.5 * dX / X_rec)
    print(f"       {label:27s} | true=({mu_true:.4e},{cosl_true:+.4f}) -> rec=({mu_rec:.4e},{cosl_rec:+.4f}) "
          f"[err:{rel_mu:.1e},{err_cos:.1e}] | 1% m_Xe => dmu/mu={dmu_rel*100:4.1f}%, dcos={dcos_abs:.3f}")
    assert rel_mu < 1e-3 and err_cos < 2e-3


# =============================================================================
# PART 5: PROPOSITION 4 — CP-EVEN BLINDNESS OF SCALAR-ASSISTED EWPT GW
#         LEPTOGENESIS (Liu & Wu, PRD 114, 055025 (2026), arXiv:2504.07819)
# =============================================================================

print("\n" + "=" * 78)
print("PART 5: PROPOSITION 4 — CP-EVEN BLINDNESS OF GW LEPTOGENESIS (2504.07819)")
print("=" * 78)

# Benchmark from Liu & Wu (2504.07819 Fig. 2):
lam_S, lam_SH = 0.382, 0.317
lam_H = (m_H**2) / (2.0 * (246.22)**2)
mu_H2 = -lam_H * (246.22)**2
mS0   = 100.0
mu_S2 = mS0**2 - lam_SH * (246.22)**2
mN1, mN2 = 1000.0, 1500.0
# Representative complex Yukawas matching |a21|=0.01, |a11|=1e-4, K_i ~ O(1)
h_mat = np.array([
    [1.2e-6 * np.exp(0.3j), 2.5e-6 * np.exp(1.1j)],
    [0.9e-6 * np.exp(1.7j), 1.8e-6 * np.exp(0.2j)],
    [1.5e-6 * np.exp(2.4j), 2.1e-6 * np.exp(0.8j)],
], dtype=complex)
a21 = 0.01 * np.exp(0.7j)
a11 = 1.0e-4 * np.exp(1.2j)

def gw_model_observables(h_in, a21_in, a11_in, T=120.0):
    # Thermal potential V(wh, ws, T) & intermediate-phase masses (2504.07819 Eqs. (2)-(5)):
    g_w, gp_w, yt = 0.652, 0.357, 0.99
    c_h = (3*g_w**2 + gp_w**2 + 4*yt**2)/16.0 + lam_H/2.0 + lam_SH/12.0
    c_s = lam_S/4.0 + lam_SH/3.0
    mu_s2_T = mu_S2 + c_s * T**2
    ws_int  = math.sqrt(max(0.0, -mu_s2_T / lam_S))
    mS_int  = math.sqrt(max(0.0, -2.0 * mu_s2_T))
    mu_hhs  = 2.0 * lam_SH * ws_int
    # CP-even decay widths K_i, K_21 (2504.07819 Eq. (14)):
    hdh = h_in.conj().T @ h_in
    K1  = float(np.real(hdh[0, 0]))
    K2  = float(np.real(hdh[1, 1]))
    K21 = abs(a21_in)**2
    # CP-odd vertex & self-energy asymmetry factors (Le Dall & Ritz 2014 / 2504.07819 Eqs. (6)-(7)):
    # eps_2^v ~ Im[(h^dag h)_21 a_21^*] / (h^dag h)_22 * (mu_hhs / mN2) * ...
    # eps_2^s ~ Im[(h^dag h)_21 a_11^* a_21] / (h^dag h)_22 * ...
    # eps_2^0 ~ Im[((h^dag h)_21)^2] / (h^dag h)_22
    cp_v = float(np.imag(hdh[1, 0] * np.conj(a21_in))) / K2 * (mu_hhs / mN2)
    cp_s = float(np.imag(hdh[1, 0] * np.conj(a11_in) * a21_in)) / K2
    cp_0 = float(np.imag(hdh[1, 0]**2)) / K2
    return dict(c_h=c_h, c_s=c_s, mS_int=mS_int, mu_hhs=mu_hhs, K1=K1, K2=K2, K21=K21,
                cp_v=cp_v, cp_s=cp_s, cp_0=cp_0)

obs_0   = gw_model_observables(h_mat,        a21,        a11)
obs_cc  = gw_model_observables(h_mat.conj(), a21.conj(), a11.conj())   # CP conjugation
obs_z2  = gw_model_observables(h_mat,       -a21,       -a11)          # Z2 Yukawa sign flip

for label, o in [("CP conjugation (h,a)->(h*,a*)", obs_cc), ("Z2 flip a_ij -> -a_ij", obs_z2)]:
    d_even = max(abs(o[k] - obs_0[k]) for k in ('c_h', 'c_s', 'mS_int', 'mu_hhs', 'K1', 'K2', 'K21'))
    r_v = o['cp_v'] / obs_0['cp_v']
    r_s = o['cp_s'] / obs_0['cp_s']
    r_0 = o['cp_0'] / obs_0['cp_0']
    print(f"  [5] {label:32s} | max |d CP-even/GW/K|={d_even:.1e} | ratios (eps_v, eps_s, eps_0)=({r_v:+.1f}, {r_s:+.1f}, {r_0:+.1f})")
    assert d_even == 0.0
    assert abs(r_v + 1.0) < 1e-14
    if "CP conjugation" in label:
        assert abs(r_s + 1.0) < 1e-14 and abs(r_0 + 1.0) < 1e-14

elapsed = time.time() - T_START
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED CLEANLY! Total runtime: {elapsed:.2f} s")
print("=" * 78)
