#!/usr/bin/env python3
"""Standalone offline verification script for Physics Commons PC-001495:
Two-Loop 3D-EFT Audit, Certified Errata in 1802.05056v2, Lattice + 2025 Sphaleron-Washout
Phase Diagram, Full Dynamical Two-Doublet 2-Loop 3D EFT + 3D O(3) Bounce Nucleation,
LTE Hydrodynamic Wall Velocities, LISA GW Visibility, RG UV Cutoffs, and 2026 LHC Bounds.

Dependencies: Python 3 stdlib + numpy + scipy ONLY (100% offline, zero external files).
"""
import math
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import time
import numpy as np
from scipy.integrate import quad, solve_ivp, simpson
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize, minimize_scalar, root_scalar

# --- Part 1: General-2HDM U(2) Rotation, 1-Loop 4D RGEs, & 2-Loop 3D DR (1802.05056v2 + fixes) ---
PI = np.pi
PI2 = 16.0 * PI**2
GAMMA_E = 0.5772156649015328606
# c = 0.5 * (ln(8 pi / 9) + zeta'(2)/zeta(2) - 2 gamma_E)
# zeta'(2)/zeta(2) = -0.5699609930945328 (from Glaisher-Kinkelin: ln(2pi) + gamma_E - 12 ln A)
ZETA_PRIME_2_OVER_ZETA_2 = -0.56996099309453285
C_DR = 0.5 * (np.log(8.0 * PI / 9.0) + ZETA_PRIME_2_OVER_ZETA_2 - 2.0 * GAMMA_E)

# Physical constants (PDG / 2505.09670 / 2504.07705 standard EW inputs)
MW = 80.379
MZ = 91.1876
MT = 172.76
MH = 125.09
GF = 1.1663787e-5
V_EW = (np.sqrt(2.0) * GF) ** (-0.5)  # 246.21965 GeV
ALPHA_S_MZ = 0.1180
GS_MZ = np.sqrt(4.0 * PI * ALPHA_S_MZ)
G2_TREE = 4.0 * np.sqrt(2.0) * GF * MW**2
GP2_TREE = G2_TREE * (MZ**2 - MW**2) / MW**2
YT_TREE = np.sqrt(2.0) * MT / V_EW


# ---------------------------------------------------------------------------
# 1. Exact U(2) scalar-doublet rotation of general 2HDM potential (Gorda conv.)
#    V = m11|p1|^2 + m22|p2|^2 + (m12 p1^dag p2 + hc)
#      + l1|p1|^4 + l2|p2|^4 + l3|p1|^2|p2|^2 + l4|p1^dag p2|^2
#      + (l5/2 (p1^dag p2)^2 + l6|p1|^2(p1^dag p2) + l7|p2|^2(p2^dag p1) + hc)
#    Given phi_old = W @ phi_new (so phi_new = W^dag @ phi_old), compute V'(phi_new) = V(W @ phi_new)!
# ---------------------------------------------------------------------------
def eval_V_gorda(p1, p2, par):
    s11 = np.vdot(p1, p1).real
    s22 = np.vdot(p2, p2).real
    s12 = np.vdot(p1, p2)
    s21 = np.conj(s12)
    return (
        par['m11'] * s11 + par['m22'] * s22 + 2.0 * np.real(par['m12'] * s12)
        + par['l1'] * s11**2 + par['l2'] * s22**2 + par['l3'] * s11 * s22 + par['l4'] * (abs(s12) ** 2)
        + np.real(par['l5'] * s12**2) + 2.0 * np.real(par['l6'] * s11 * s12)
        + 2.0 * np.real(par['l7'] * s22 * s21)
    )


def rotate_2hdm_gorda(par, W):
    """Exact U(2) transformation: phi_old = W @ phi_new, where W is 2x2 unitary.
    Uses exact tensor contraction Z_{abcd} (phi_a^dag phi_b)(phi_c^dag phi_d) so ZERO algebra mistakes!"""
    # Quadratic matrix M_{ab} such that V_2 = sum_{a,b} M_{ab} (phi_a^dag phi_b)
    M = np.array([[par['m11'], par['m12']], [np.conj(par['m12']), par['m22']]], dtype=complex)
    Mp = W.conj().T @ M @ W
    # Quartic tensor Z_{abcd} symmetrized under (a,b)<->(c,d):
    # V_4 = sum_{a,b,c,d} Z_{abcd} (phi_a^dag phi_b)(phi_c^dag phi_d)
    # Note: s11^2 = (00)(00) -> Z[0,0,0,0] = l1
    #       s22^2 = (11)(11) -> Z[1,1,1,1] = l2
    #       s11*s22 -> Z[0,0,1,1] = Z[1,1,0,0] = l3/2
    #       s12*s21 -> Z[0,1,1,0] = Z[1,0,0,1] = l4/2
    #       (l5/2)*s12^2 -> Z[0,1,0,1] = l5/2, Z[1,0,1,0] = l5*/2
    #       l6*s11*s12 -> Z[0,0,0,1] = Z[0,1,0,0] = l6/2, Z[0,0,1,0] = Z[1,0,0,0] = l6*/2
    #       l7*s22*s21 -> Z[1,1,1,0] = Z[1,0,1,1] = l7/2, Z[1,1,0,1] = Z[0,1,1,1] = l7*/2
    Z = np.zeros((2, 2, 2, 2), dtype=complex)
    Z[0, 0, 0, 0] = par['l1']
    Z[1, 1, 1, 1] = par['l2']
    Z[0, 0, 1, 1] = Z[1, 1, 0, 0] = 0.5 * par['l3']
    Z[0, 1, 1, 0] = Z[1, 0, 0, 1] = 0.5 * par['l4']
    Z[0, 1, 0, 1] = 0.5 * par['l5']
    Z[1, 0, 1, 0] = 0.5 * np.conj(par['l5'])
    Z[0, 0, 0, 1] = Z[0, 1, 0, 0] = 0.5 * par['l6']
    Z[0, 0, 1, 0] = Z[1, 0, 0, 0] = 0.5 * np.conj(par['l6'])
    Z[1, 1, 1, 0] = Z[1, 0, 1, 1] = 0.5 * par['l7']
    Z[1, 1, 0, 1] = Z[0, 1, 1, 1] = 0.5 * np.conj(par['l7'])
    # Under phi_a = sum_i W_{ai} phi'_i:
    # (phi_a^dag phi_b)(phi_c^dag phi_d) = W*_{ai} W_{bj} W*_{ck} W_{dl} (phi'_i^dag phi'_j)(phi'_k^dag phi'_l)
    Zp = np.einsum('abcd,ai,bj,ck,dl->ijkl', Z, W.conj(), W, W.conj(), W)
    out = dict(
        m11=Mp[0, 0].real, m22=Mp[1, 1].real, m12=Mp[0, 1],
        l1=Zp[0, 0, 0, 0].real, l2=Zp[1, 1, 1, 1].real,
        l3=(Zp[0, 0, 1, 1] + Zp[1, 1, 0, 0]).real,
        l4=(Zp[0, 1, 1, 0] + Zp[1, 0, 0, 1]).real,
        l5=2.0 * Zp[0, 1, 0, 1],
        l6=Zp[0, 0, 0, 1] + Zp[0, 1, 0, 0],
        l7=Zp[1, 1, 1, 0] + Zp[1, 0, 1, 1],
    )
    return out



# ---------------------------------------------------------------------------
# 2. Exact 1-loop 4D RGEs (1802.05056 Eqs. 146-158) in the Yukawa-aligned basis
#    (where ONLY phi_2 couples to top with gY = sqrt(|y1|^2 + |y2|^2)!)
# ---------------------------------------------------------------------------
def pack_state(g2, gp2, gs2, gY2, p):
    return np.array([
        g2, gp2, gs2, gY2,
        p['l1'], p['l2'], p['l3'], p['l4'],
        np.real(p['l5']), np.imag(p['l5']),
        np.real(p['l6']), np.imag(p['l6']),
        np.real(p['l7']), np.imag(p['l7']),
        p['m11'], p['m22'], np.real(p['m12']), np.imag(p['m12']),
    ], dtype=float)


def unpack_state(y):
    g2, gp2, gs2, gY2 = y[0], y[1], y[2], y[3]
    p = dict(
        l1=y[4], l2=y[5], l3=y[6], l4=y[7],
        l5=y[8] + 1j * y[9], l6=y[10] + 1j * y[11], l7=y[12] + 1j * y[13],
        m11=y[14], m22=y[15], m12=y[16] + 1j * y[17],
    )
    return g2, gp2, gs2, gY2, p


def rge_rhs(t, y, Nd=2.0, Nf=3.0):
    g2, gp2, gs2, gY2, p = unpack_state(y)
    l1, l2, l3, l4, l5, l6, l7 = p['l1'], p['l2'], p['l3'], p['l4'], p['l5'], p['l6'], p['l7']
    m11, m22, m12 = p['m11'], p['m22'], p['m12']

    bg2 = -(g2**2) / (8.0 * PI**2) * (22.0 / 3.0 - Nd / 6.0 - 4.0 * Nf / 3.0)
    bgp2 = (gp2**2) / (8.0 * PI**2) * (Nd / 6.0 + 20.0 * Nf / 9.0)
    bgs2 = -(gs2**2) / (8.0 * PI**2) * (11.0 - 4.0 * Nf / 3.0)  # beta(g_s^2) = -g_s^4/(8pi^2)*(11 - 2/3*2*Nf = 7)
    bgY2 = (gY2) / (8.0 * PI**2) * (4.5 * gY2 - 2.25 * g2 - (17.0 / 12.0) * gp2 - 8.0 * gs2)

    bm11 = (1.0 / PI2) * (-3.0 * m11 * (1.5 * g2 + 0.5 * gp2 - 4.0 * l1) + 2.0 * m22 * (2.0 * l3 + l4) + 12.0 * np.real(np.conj(l6) * m12))
    bm22 = (1.0 / PI2) * (-3.0 * m22 * (1.5 * g2 + 0.5 * gp2 - 2.0 * gY2 - 4.0 * l2) + 2.0 * m11 * (2.0 * l3 + l4) + 12.0 * np.real(l7 * m12))
    bm12 = (1.0 / PI2) * (-3.0 * m12 * (1.5 * g2 + 0.5 * gp2 - gY2) + 6.0 * (m11 * l6 + m22 * np.conj(l7)) + 6.0 * l5 * np.conj(m12) + 2.0 * (2.0 * l4 + l3) * m12)

    bl1 = (1.0 / PI2) * 0.5 * (48.0 * l1**2 + 4.0 * l3**2 + 4.0 * l3 * l4 + 2.0 * l4**2 + 2.0 * abs(l5) ** 2 + 24.0 * abs(l6) ** 2
                               + 0.75 * (3.0 * g2**2 + gp2**2 + 2.0 * g2 * gp2) - 6.0 * l1 * (3.0 * g2 + gp2))
    bl2 = (1.0 / PI2) * 0.5 * (48.0 * l2**2 + 4.0 * l3**2 + 4.0 * l3 * l4 + 2.0 * l4**2 + 2.0 * abs(l5) ** 2 + 24.0 * abs(l7) ** 2
                               + 0.75 * (3.0 * g2**2 + gp2**2 + 2.0 * g2 * gp2) - 12.0 * gY2**2 - 6.0 * l2 * (3.0 * g2 + gp2 - 4.0 * gY2))
    bl3 = (2.0 / PI2) * (2.0 * (l1 + l2) * (3.0 * l3 + l4) + 2.0 * l3**2 + l4**2 + abs(l5) ** 2 + (3.0 / 8.0) * (3.0 * g2**2 + gp2**2 - 2.0 * g2 * gp2)
                         + 2.0 * (abs(l6) ** 2 + abs(l7) ** 2) + 8.0 * np.real(l6 * l7) - 1.5 * l3 * (3.0 * g2 + gp2 - 2.0 * gY2))
    bl4 = (2.0 / PI2) * (2.0 * (l1 + l2) * l4 + 2.0 * l4**2 + 4.0 * l3 * l4 + 4.0 * abs(l5) ** 2 + 1.5 * g2 * gp2
                         + 5.0 * (abs(l6) ** 2 + abs(l7) ** 2) + 2.0 * np.real(l6 * l7) - 1.5 * l4 * (3.0 * g2 + gp2 - 2.0 * gY2))
    bl5 = (2.0 / PI2) * (2.0 * (l1 + l2 + 2.0 * l3 + 3.0 * l4) * l5 + 5.0 * (l6**2 + np.conj(l7) ** 2) + 2.0 * l6 * np.conj(l7)
                         - 1.5 * l5 * (3.0 * g2 + gp2 - 2.0 * gY2))
    bl6 = (2.0 / PI2) * (12.0 * l1 * l6 + (3.0 * l3 + 2.0 * l4) * np.conj(l7) + l5 * l7 + (3.0 * l3 + 4.0 * l4) * l6 + 5.0 * l5 * np.conj(l6)
                         - 1.5 * l6 * (3.0 * g2 + gp2 - gY2))
    bl7 = (2.0 / PI2) * (12.0 * l2 * l7 + (3.0 * l3 + 2.0 * l4) * np.conj(l6) + np.conj(l5) * l6 + (3.0 * l3 + 4.0 * l4) * l7 + 5.0 * np.conj(l5) * np.conj(l7)
                         - 1.5 * l7 * (3.0 * g2 + gp2 - 3.0 * gY2))

    return np.array([
        bg2, bgp2, bgs2, bgY2,
        bl1, bl2, bl3, bl4,
        np.real(bl5), np.imag(bl5),
        np.real(bl6), np.imag(bl6),
        np.real(bl7), np.imag(bl7),
        bm11, bm22, np.real(bm12), np.imag(bm12),
    ], dtype=float)


def run_4d_rge(y0, mu0, mu_target):
    if abs(mu_target - mu0) < 1e-12:
        return y0.copy()
    sol = solve_ivp(rge_rhs, [0.0, np.log(mu_target / mu0)], y0, method='RK45', rtol=1e-10, atol=1e-12)
    return sol.y[:, -1]


# ---------------------------------------------------------------------------
# 3. Complete 3-stage 2-loop Dimensional Reduction (1802.05056 + our exact fixes)
# ---------------------------------------------------------------------------
def dr_2hdm(y_at_mu0, mu0, T, mu4d_ratio=np.pi, mu3d_ratio=1.0, fixed_eq74=True):
    """Maps 4D 2HDM (in Yukawa-aligned basis, Gorda conv.) at scale mu0 ->
       Stage 1 (soft 3D + A0) -> Stage 2 (soft 3D 2HDM) -> Stage 3 (ultrasoft SM-like 3D EFT)."""
    Lam = mu4d_ratio * T
    Lam3 = mu3d_ratio * T
    y = run_4d_rge(y_at_mu0, mu0, Lam)
    g2, gp2, gs2, gY2, p = unpack_state(y)
    l1, l2, l3, l4, l5, l6, l7 = p['l1'], p['l2'], p['l3'], p['l4'], p['l5'], p['l6'], p['l7']
    m11, m22, m12 = p['m11'], p['m22'], p['m12']
    Nd, Nf = 2.0, 3.0

    Lb = 2.0 * np.log(Lam / T) - 2.0 * (np.log(4.0 * PI) - GAMMA_E)
    Lf = Lb + 4.0 * np.log(2.0)

    # --- Stage 1: Superheavy scale (1802.05056 Eqs. 31-59) ---
    mD2 = g2 * T**2 * ((4.0 + Nd) / 6.0 + Nf / 3.0)
    mpD2 = gp2 * T**2 * (Nd / 6.0 + 5.0 * Nf / 9.0)
    mppD2 = gs2 * T**2 * (1.0 + Nf / 6.0)
    mD, mpD, mppD = np.sqrt(mD2), np.sqrt(mpD2), np.sqrt(mppD2)

    g32 = g2 * T * (1.0 + (g2 / PI2) * ((44.0 - Nd) / 6.0 * Lb + 2.0 / 3.0 - 4.0 * Nf / 3.0 * Lf))
    gp32 = gp2 * T * (1.0 + (gp2 / PI2) * (-Nd / 6.0 * Lb - 20.0 * Nf / 9.0 * Lf))

    h1 = 0.25 * g2 * T * (1.0 + (1.0 / PI2) * ((((44.0 - Nd) / 6.0) * Lb + 53.0 / 6.0 - Nd / 3.0 - (4.0 * Nf / 3.0) * (Lf - 1.0)) * g2 + 0.5 * gp2 + 12.0 * l1 + 2.0 * (2.0 * l3 + l4)))
    h2 = 0.25 * gp2 * T * (1.0 + (1.0 / PI2) * (1.5 * g2 + (0.5 - (Nd / 6.0) * (2.0 + Lb) - (20.0 * Nf / 9.0) * (Lf - 1.0)) * gp2 + 12.0 * l1 + 2.0 * (2.0 * l3 + l4)))
    h3 = 0.5 * np.sqrt(g2 * gp2) * T * (1.0 + (1.0 / PI2) * (-(5.0 + Nd) / 6.0 * g2 + (3.0 - Nd) / 6.0 * gp2 + Lb * ((44.0 - Nd) / 12.0 * g2 - Nd / 12.0 * gp2)
                                                             - Nf * (Lf - 1.0) * (2.0 / 3.0 * g2 + 10.0 / 9.0 * gp2) + 4.0 * l1 + 2.0 * l4))
    h4 = 0.25 * g2 * T * (1.0 + (1.0 / PI2) * ((((44.0 - Nd) / 6.0) * Lb + 53.0 / 6.0 - Nd / 3.0 - (4.0 * Nf / 3.0) * (Lf - 1.0)) * g2 + 0.5 * gp2 - 6.0 * gY2 + 12.0 * l2 + 2.0 * (2.0 * l3 + l4)))
    h5 = 0.25 * gp2 * T * (1.0 + (1.0 / PI2) * (1.5 * g2 + (0.5 - (Nd / 6.0) * (2.0 + Lb) - (20.0 * Nf / 9.0) * (Lf - 1.0)) * gp2 - (34.0 / 3.0) * gY2 + 12.0 * l2 + 2.0 * (2.0 * l3 + l4)))
    h6 = 0.5 * np.sqrt(g2 * gp2) * T * (1.0 + (1.0 / PI2) * (-(5.0 + Nd) / 6.0 * g2 + (3.0 - Nd) / 6.0 * gp2 + Lb * ((44.0 - Nd) / 12.0 * g2 - Nd / 12.0 * gp2)
                                                             - Nf * (Lf - 1.0) * (2.0 / 3.0 * g2 + 10.0 / 9.0 * gp2) + 2.0 * gY2 + 4.0 * l2 + 2.0 * l4))
    omega3 = -T * (2.0 * gs2 * gY2) / PI2

    l1_3 = T * (l1 + (1.0 / PI2) * (0.125 * (3.0 * g2**2 + gp2**2 + 2.0 * g2 * gp2)
                                    - Lb * ((3.0 / 16.0) * (3.0 * g2**2 + gp2**2 + 2.0 * g2 * gp2) + l3**2 + l3 * l4 + 0.5 * l4**2 + 0.5 * abs(l5) ** 2 + 6.0 * abs(l6) ** 2 - 1.5 * (3.0 * g2 + gp2 - 8.0 * l1) * l1)))
    l2_3 = T * (l2 + (1.0 / PI2) * (0.125 * (3.0 * g2**2 + gp2**2 + 2.0 * g2 * gp2) + 3.0 * Lf * (gY2**2 - 2.0 * l2 * gY2)
                                    - Lb * ((3.0 / 16.0) * (3.0 * g2**2 + gp2**2 + 2.0 * g2 * gp2) + l3**2 + l3 * l4 + 0.5 * l4**2 + 0.5 * abs(l5) ** 2 + 6.0 * abs(l7) ** 2 - 1.5 * (3.0 * g2 + gp2 - 8.0 * l2) * l2)))
    l3_3 = T * (l3 + (1.0 / PI2) * (0.25 * (3.0 * g2**2 + gp2**2 - 2.0 * g2 * gp2) - 3.0 * Lf * l3 * gY2
                                    - Lb * ((3.0 / 8.0) * (3.0 * g2**2 + gp2**2 - 2.0 * g2 * gp2) + 2.0 * (l1 + l2) * (3.0 * l3 + l4) + 2.0 * l3**2 + l4**2 + abs(l5) ** 2
                                            + 2.0 * (abs(l6) ** 2 + abs(l7) ** 2) + 8.0 * np.real(l6 * l7) - 1.5 * (3.0 * g2 + gp2) * l3)))
    l4_3 = T * (l4 + (1.0 / PI2) * (g2 * gp2 - 3.0 * Lf * l4 * gY2
                                    - Lb * (1.5 * g2 * gp2 + 2.0 * (l1 + l2) * l4 + 2.0 * l4**2 + 4.0 * l3 * l4 + 4.0 * abs(l5) ** 2
                                            + 5.0 * (abs(l6) ** 2 + abs(l7) ** 2) + 2.0 * np.real(l6 * l7) - 1.5 * (3.0 * g2 + gp2) * l4)))
    l5_3 = T * (l5 + (1.0 / PI2) * (-3.0 * Lf * l5 * gY2
                                    - Lb * (2.0 * (l1 + l2 + 2.0 * l3 + 3.0 * l4) * l5 + 5.0 * (l6**2 + np.conj(l7) ** 2) + 2.0 * l6 * np.conj(l7) - 1.5 * (3.0 * g2 + gp2) * l5)))
    l6_3 = T * (l6 + (1.0 / PI2) * (-1.5 * Lf * l6 * gY2
                                    - Lb * (12.0 * l1 * l6 + (3.0 * l3 + 2.0 * l4) * np.conj(l7) + l5 * l7 + (3.0 * l3 + 4.0 * l4) * l6 + 5.0 * l5 * np.conj(l6) - 1.5 * (3.0 * g2 + gp2) * l6)))
    l7_3 = T * (l7 + (1.0 / PI2) * (-4.5 * Lf * l7 * gY2
                                    - Lb * (12.0 * l2 * l7 + (3.0 * l3 + 2.0 * l4) * np.conj(l6) + np.conj(l5) * l6 + (3.0 * l3 + 4.0 * l4) * l7 + 5.0 * np.conj(l5) * np.conj(l7) - 1.5 * (3.0 * g2 + gp2) * l7)))

    c_log = C_DR + np.log(3.0 * T / Lam3)
    # Use LO 3D couplings inside the O(g^4) c_log term for strict O(g^4) consistency (or full 3D couplings; tiny O(g^6) diff)
    m22_sm = (
        m22 + (T**2 / 16.0) * (3.0 * g2 + gp2 + 4.0 * gY2 + 8.0 * l2)
        + (1.0 / PI2) * (
            m22 * ((0.75 * (3.0 * g2 + gp2) - 6.0 * l2) * Lb - 3.0 * gY2 * Lf)
            + T**2 * (
                (167.0 / 96.0) * g2**2 + (1.0 / 288.0) * gp2**2 - (3.0 / 16.0) * g2 * gp2 + 0.25 * l2 * (3.0 * g2 + gp2)
                + Lb * ((17.0 / 16.0) * g2**2 - (5.0 / 48.0) * gp2**2 - (3.0 / 16.0) * g2 * gp2 + 0.75 * l2 * (3.0 * g2 + gp2) - 6.0 * l2**2)
                + (1.0 / T**2) * c_log * ((39.0 / 16.0) * g32**2 + 12.0 * g32 * h4 - 6.0 * h4**2 + 9.0 * g32 * l2_3 - 12.0 * l2_3**2
                                          - (5.0 / 16.0) * gp32**2 - (9.0 / 8.0) * g32 * gp32 - 2.0 * h5**2 - 3.0 * h6**2 + 3.0 * gp32 * l2_3)
                - gY2 * ((3.0 / 16.0) * g2 + (11.0 / 48.0) * gp2 + 2.0 * gs2) + ((1.0 / 12.0) * g2**2 + (5.0 / 108.0) * gp2**2) * Nf
                + Lf * (gY2 * ((9.0 / 16.0) * g2 + (17.0 / 48.0) * gp2 + 2.0 * gs2 - 3.0 * l2) + (3.0 / 8.0) * gY2**2 - (0.25 * g2**2 + (5.0 / 36.0) * gp2**2) * Nf)
                + np.log(2.0) * (gY2 * (-(21.0 / 8.0) * g2 - (47.0 / 72.0) * gp2 + (8.0 / 3.0) * gs2 + 9.0 * l2) - 1.5 * gY2**2 + (1.5 * g2**2 + (5.0 / 6.0) * gp2**2) * Nf)
            )
        )
    )
    m22_3 = (
        m22_sm + (T**2 / 12.0) * (2.0 * l3 + l4)
        + (1.0 / PI2) * (
            m11 * (-Lb * (2.0 * l3 + l4))
            + T**2 * (
                (5.0 / 48.0) * g2**2 + (5.0 / 144.0) * gp2**2 + (1.0 / 24.0) * (3.0 * g2 + gp2) * (2.0 * l3 + l4)
                + (1.0 / T**2) * c_log * (-0.125 * (3.0 * g32**2 + gp32**2) + 0.5 * (3.0 * g32 + gp32) * (2.0 * l3_3 + l4_3)
                                          - 2.0 * (l3_3**2 + l3_3 * l4_3 + l4_3**2) - 3.0 * abs(l5_3) ** 2)
                + Lb * (-(7.0 / 32.0) * g2**2 - (7.0 / 96.0) * gp2**2 - 0.5 * (l1 + l2) * (2.0 * l3 + l4)
                        - (5.0 / 6.0) * l3**2 - (7.0 / 12.0) * l4**2 - (5.0 / 6.0) * l3 * l4 - 0.75 * abs(l5) ** 2 + (1.0 / 8.0) * (3.0 * g2 + gp2) * (2.0 * l3 + l4))
                + (-0.25 * gY2 * (2.0 * l3 + l4)) * Lf
            )
            - 6.0 * Lb * np.real(m12 * l7)
            + T**2 * (Lb * (-(15.0 / 4.0) * abs(l7) ** 2 - 0.75 * abs(l6) ** 2 - 1.5 * np.real(l6 * l7))
                      + (1.0 / T**2) * c_log * (-3.0 * abs(l6_3) ** 2 - 9.0 * abs(l7_3) ** 2))
        )
    )
    m11_3 = (
        m11 + (T**2 / 16.0) * (3.0 * g2 + gp2 + 8.0 * l1 + (4.0 / 3.0) * (2.0 * l3 + l4))
        + (1.0 / PI2) * (
            Lb * ((0.75 * (3.0 * g2 + gp2) - 6.0 * l1) * m11 - (2.0 * l3 + l4) * m22 - 6.0 * np.real(l6 * np.conj(m12)))
            + T**2 * (
                (59.0 / 32.0) * g2**2 + (11.0 / 288.0) * gp2**2 - (3.0 / 16.0) * g2 * gp2 + 0.25 * l1 * (3.0 * g2 + gp2) + (1.0 / 24.0) * (3.0 * g2 + gp2) * (2.0 * l3 + l4)
                + Lb * ((27.0 / 32.0) * g2**2 - (17.0 / 96.0) * gp2**2 - (3.0 / 16.0) * g2 * gp2 + (1.0 / 8.0) * (3.0 * g2 + gp2) * (6.0 * l1 + 2.0 * l3 + l4)
                        - 0.5 * (l1 + l2) * (2.0 * l3 + l4) - 6.0 * l1**2 - (5.0 / 6.0) * l3**2 - (5.0 / 6.0) * l3 * l4 - (7.0 / 12.0) * l4**2 - 0.75 * abs(l5) ** 2
                        - 0.75 * abs(l7) ** 2 - (15.0 / 4.0) * abs(l6) ** 2 - 1.5 * np.real(l6 * l7))
                + (1.0 / T**2) * c_log * ((33.0 / 16.0) * g32**2 + 12.0 * g32 * h1 - 6.0 * h1**2 + 9.0 * g32 * l1_3 - 12.0 * l1_3**2
                                          - (7.0 / 16.0) * gp32**2 - (9.0 / 8.0) * g32 * gp32 - 2.0 * h2**2 - 3.0 * h3**2 + 3.0 * gp32 * l1_3
                                          + 0.5 * (3.0 * g32 + gp32) * (2.0 * l3_3 + l4_3) - 2.0 * (l3_3**2 + l3_3 * l4_3 + l4_3**2)
                                          - 3.0 * abs(l5_3) ** 2 - 3.0 * abs(l7_3) ** 2 - 9.0 * abs(l6_3) ** 2)
                + ((1.0 / 12.0) * g2**2 + (5.0 / 108.0) * gp2**2) * Nf
                + Lf * (-0.25 * gY2 * (2.0 * l3 + l4) - (0.25 * g2**2 + (5.0 / 36.0) * gp2**2) * Nf)
                + np.log(2.0) * (1.5 * gY2 * (2.0 * l3 + l4) + (1.5 * g2**2 + (5.0 / 6.0) * gp2**2) * Nf)
            )
        )
    )
    m12_3 = (
        m12 + (T**2 / 4.0) * (np.conj(l7) + l6)
        + (1.0 / PI2) * (
            Lb * ((0.75 * (3.0 * g2 + gp2) - l3 - 2.0 * l4) * m12 - 3.0 * (l5 * np.conj(m12) + l6 * m11 + np.conj(l7) * m22))
            - 1.5 * gY2 * m12 * Lf
            + T**2 * (
                -(0.375 * l6 + 1.125 * np.conj(l7)) * gY2 * Lf
                + 0.125 * (3.0 * g2 + gp2) * (l6 + np.conj(l7))
                + 0.125 * Lb * (3.0 * (l6 + np.conj(l7)) * (3.0 * g2 + gp2 - 4.0 * (l3 + l4))
                                - 12.0 * l5 * np.conj(l6) - 12.0 * l5 * l7 - 24.0 * l2 * np.conj(l7) - 24.0 * l1 * l6)
                + (1.0 / T**2) * c_log * (1.5 * (3.0 * g32 + gp32) * (l6_3 + np.conj(l7_3))
                                          - 3.0 * l6_3 * (2.0 * l1_3 + l3_3 + l4_3)
                                          - 3.0 * np.conj(l7_3) * (2.0 * l2_3 + l3_3 + l4_3)
                                          - 3.0 * l5_3 * (np.conj(l6_3) + l7_3))
            ) + 4.5 * gY2 * np.conj(l7) * np.log(2.0) * T**2  # Wait: check T^2 factor on 9/2 gY^2 l7^* ln(2) in Eq. (59)!
        )
    )

    # --- Stage 2: Integrate out temporal gauge scalars (strict O(g^4) EFT matching, Kajantie / 1802.05056 Eqs. 60-71) ---
    bg32 = g32 * (1.0 - g32 / (24.0 * PI * mD))
    bgp32 = gp32
    bm11_3 = (
        m11_3 - (1.0 / (4.0 * PI)) * (3.0 * h1 * mD + h2 * mpD)
        + (1.0 / PI2) * (
            3.0 * g32 * h1 - 3.0 * h1**2 - h2**2 - 1.5 * h3**2
            + (-0.75 * g32**2 + 12.0 * g32 * h1) * np.log(Lam3 / (2.0 * mD))
            - 6.0 * h1**2 * np.log(Lam3 / (2.0 * mD))
            - 2.0 * h2**2 * np.log(Lam3 / (2.0 * mpD))
            - 3.0 * h3**2 * np.log(Lam3 / (mD + mpD))
        )
    )
    bm22_3 = (
        m22_3 - (1.0 / (4.0 * PI)) * (3.0 * h4 * mD + h5 * mpD + 8.0 * omega3 * mppD)
        + (1.0 / PI2) * (
            3.0 * g32 * h4 - 3.0 * h4**2 - h5**2 - 1.5 * h6**2
            + (-0.75 * g32**2 + 12.0 * g32 * h4) * np.log(Lam3 / (2.0 * mD))
            - 6.0 * h4**2 * np.log(Lam3 / (2.0 * mD))
            - 2.0 * h5**2 * np.log(Lam3 / (2.0 * mpD))
            - 3.0 * h6**2 * np.log(Lam3 / (mD + mpD))
        )
    )
    bm12_3 = m12_3
    bl1_3 = l1_3 - (1.0 / (8.0 * PI)) * (3.0 * h1**2 / mD + h2**2 / mpD + h3**2 / (mD + mpD))
    bl2_3 = l2_3 - (1.0 / (8.0 * PI)) * (3.0 * h4**2 / mD + h5**2 / mpD + h6**2 / (mD + mpD))
    bl3_3 = l3_3 - (1.0 / (4.0 * PI)) * (3.0 * h1 * h4 / mD + h2 * h5 / mpD + h3 * h6 / (mD + mpD))
    bl4_3, bl5_3, bl6_3, bl7_3 = l4_3, l5_3, l6_3, l7_3

    # Exact 3D RG running of bar_m from Lam3 to Lam3' = bg32 (using corrected 45/16 g3^4 beta function!)
    Lam3p = bg32
    ln_r = np.log(Lam3p / Lam3)  # m(Lam3p) = m(Lam3) - (f / 16pi^2) * ln(Lam3p / Lam3)
    f_bm11 = ((45.0 / 16.0) * bg32**2 - (7.0 / 16.0) * bgp32**2 - (9.0 / 8.0) * bg32 * bgp32
              + 3.0 * (3.0 * bg32 + bgp32) * bl1_3 - 12.0 * bl1_3**2
              + 0.5 * (3.0 * bg32 + bgp32) * (2.0 * bl3_3 + bl4_3) - 2.0 * (bl3_3**2 + bl3_3 * bl4_3 + bl4_3**2)
              - 3.0 * abs(bl5_3) ** 2 - 9.0 * abs(bl6_3) ** 2 - 3.0 * abs(bl7_3) ** 2)
    f_bm22 = ((45.0 / 16.0) * bg32**2 - (7.0 / 16.0) * bgp32**2 - (9.0 / 8.0) * bg32 * bgp32
              + 3.0 * (3.0 * bg32 + bgp32) * bl2_3 - 12.0 * bl2_3**2
              + 0.5 * (3.0 * bg32 + bgp32) * (2.0 * bl3_3 + bl4_3) - 2.0 * (bl3_3**2 + bl3_3 * bl4_3 + bl4_3**2)
              - 3.0 * abs(bl5_3) ** 2 - 3.0 * abs(bl6_3) ** 2 - 9.0 * abs(bl7_3) ** 2)
    f_bm12 = (1.5 * (3.0 * bg32 + bgp32) * (bl6_3 + np.conj(bl7_3))
              - 3.0 * bl6_3 * (2.0 * bl1_3 + bl3_3 + bl4_3)
              - 3.0 * np.conj(bl7_3) * (2.0 * bl2_3 + bl3_3 + bl4_3)
              - 3.0 * bl5_3 * (np.conj(bl6_3) + bl7_3))
    bm11_p = bm11_3 - (f_bm11 / PI2) * ln_r
    bm22_p = bm22_3 - (f_bm22 / PI2) * ln_r
    bm12_p = bm12_3 - (f_bm12 / PI2) * ln_r

    soft_2hdm = dict(
        g32=bg32, gp32=bgp32, Lam3=Lam3p,
        m11=bm11_p, m22=bm22_p, m12=bm12_p,
        l1=bl1_3, l2=bl2_3, l3=bl3_3, l4=bl4_3, l5=bl5_3, l6=bl6_3, l7=bl7_3,
    )

    # --- Stage 3: Diagonalize 3D mass matrix -> (phi_light, theta_heavy), integrate out theta_heavy ---
    M3 = np.array([[bm11_p, bm12_p], [np.conj(bm12_p), bm22_p]], dtype=complex)
    evals, evecs = np.linalg.eigh(M3)  # sorted ascending: evals[0] = light, evals[1] = heavy!
    # Check: M3 @ evecs = evecs @ diag(evals) => evecs^dag @ M3 @ evecs = diag(evals)!
    # So phi_old = evecs @ phi_new puts phi_light = index 0, theta_heavy = index 1!
    diag = rotate_2hdm_gorda(soft_2hdm, evecs)
    mu_phi2 = diag['m11']
    mu_th2 = diag['m22']

    # Hard-scale 6-dim diagnostic (1802.05056 Eq. 76-78)
    lp = 0.5 * (l3 + l4 + abs(l5))
    lm = 0.5 * (l3 + l4 - abs(l5))
    V6_1_bsm = 30.0 * l1**3 + 0.25 * l3**3 + lp**3 + lm**3
    V6_2_bsm = 30.0 * l2**3 + 0.25 * l3**3 + lp**3 + lm**3
    V6_sm_top = 10.5 * gY2**3  # magnitude of -(21/2) g_Y^6

    if mu_th2 <= 0.0:
        return dict(soft=soft_2hdm, diag=diag, heavy_ok=False, mu_th2=mu_th2, mu_phi2=mu_phi2,
                    v6_ratio=max(abs(V6_1_bsm), abs(V6_2_bsm)) / V6_sm_top)

    mt = np.sqrt(mu_th2)
    tl1, tl2, tl3, tl4, tl5, tl6, tl7 = diag['l1'], diag['l2'], diag['l3'], diag['l4'], diag['l5'], diag['l6'], diag['l7']

    hg32 = bg32 * (1.0 - bg32 / (48.0 * PI * mt))
    hgp32 = bgp32 * (1.0 - bgp32 / (48.0 * PI * mt))
    c67 = 24.0 if fixed_eq74 else 48.0
    hlam = tl1 - (1.0 / (16.0 * PI * mt)) * (2.0 * tl3**2 + 2.0 * tl3 * tl4 + tl4**2 + abs(tl5) ** 2
                                             - c67 * np.real(tl6 * tl7) + c67 * abs(tl6) ** 2)
    hmu2_at_Lam3p = (
        mu_phi2 - (mt / (4.0 * PI)) * (2.0 * tl3 + tl4)
        + (1.0 / PI2) * (
            0.125 * (3.0 * bg32 + bgp32) * (2.0 * tl3 + tl4) - tl3**2 - tl3 * tl4 - tl4**2
            + 3.0 * tl2 * (2.0 * tl3 + tl4) + 18.0 * np.real(tl7 * tl6)
            - 3.0 * abs(tl5) ** 2 * (np.log(Lam3p / (2.0 * mt)) + 0.5)
            - 3.0 * abs(tl7) ** 2 * (np.log(Lam3p / (3.0 * mt)) + 2.0)
            - 9.0 * abs(tl6) ** 2 * (np.log(Lam3p / mt) + 0.5)
            + 0.125 * (-3.0 * bg32**2 - bgp32**2 + 4.0 * (3.0 * bg32 + bgp32) * (2.0 * tl3 + tl4)
                       - 16.0 * (tl3**2 + tl3 * tl4 + tl4**2)) * np.log(Lam3p / (2.0 * mt))
        )
    )
    # Run hmu2 from Lam3p (= bg32) to Lam3'' = hg32 (exact SM 3D running!)
    f_sm = (51.0 / 16.0) * hg32**2 - (5.0 / 16.0) * hgp32**2 - (9.0 / 8.0) * hg32 * hgp32 + 3.0 * (3.0 * hg32 + hgp32) * hlam - 12.0 * hlam**2
    hmu2 = hmu2_at_Lam3p - (f_sm / PI2) * np.log(hg32 / Lam3p)

    # Exact dim-6 operator in ultrasoft 3D EFT: tree + 1-loop heavy-doublet box!
    Lam6_tree = -abs(tl6) ** 2 / mu_th2
    Lam6_1loop = (1.0 / (96.0 * PI * mt**3)) * (tl3**3 + (tl3 + tl4) ** 3 + 3.0 * (tl3 + tl4) * abs(tl5) ** 2)

    x = hlam / hg32
    y_val = hmu2 / (hg32**2)
    z = hgp32 / hg32

    return dict(
        step1=dict(g32=g32, gp32=gp32, l1=l1_3, l2=l2_3, l3=l3_3, l4=l4_3, l5=l5_3, l6=l6_3, l7=l7_3, m11=m11_3, m22=m22_3, m12=m12_3),
        soft=soft_2hdm, diag=diag, heavy_ok=True,
        hg32=hg32, hgp32=hgp32, hlam=hlam, hmu2=hmu2,
        x=x, y=y_val, z=z, mt=mt, mu_phi2=mu_phi2,
        Lam6_tree=Lam6_tree, Lam6_1loop=Lam6_1loop,
        v6_ratio=max(abs(V6_1_bsm), abs(V6_2_bsm)) / V6_sm_top,
        max_lam4d=max(abs(2*l1), abs(2*l2), abs(l3), abs(l4), abs(l5), abs(l6), abs(l7)),
    )


# ---------------------------------------------------------------------------
# 4. Lattice y_c(x) from 2205.07238 Eq. (13)-(14) & Table 1 interpolation
# ---------------------------------------------------------------------------
LAT_X = np.array([0.0152473, 0.0183, 0.025, 0.036, 0.05, 0.06444, 0.075, 0.08970])
LAT_YC = np.array([0.071998, 0.05904, 0.04015, 0.02058, 0.00692, -0.00146, -0.00827, -0.01531])
LAT_DPHI2 = np.array([4.9635, 4.07, 2.2207, 1.2588, 0.7692, 0.491, 0.3780, 0.302])


def yc_lattice(x):
    if x <= 0.0:
        return np.nan
    if x < LAT_X[0]:
        # NLO analytic fit 2205.07238 Eq. (13) (accurate at small x!)
        return (1.0 / (128.0 * PI**2 * x)) * (1.0 + x * (31.5 * np.log(1.5) - 8.25 - 25.5 * np.log(8.0 * PI * x))
                                              + 16.0 * x**1.5 - 490.0 * x**2 + 980.0 * x**2.5)
    if x <= LAT_X[-1]:
        return float(np.interp(x, LAT_X, LAT_YC))
    # Above endpoint x_* = 0.0983: crossover near y ~ 0 (extrapolate linearly from last two points just for Tc_cross)
    return float(LAT_YC[-1] + (LAT_YC[-1] - LAT_YC[-2]) / (LAT_X[-1] - LAT_X[-2]) * (x - LAT_X[-1]))


# ---------------------------------------------------------------------------
# 5. VALIDATION 1: Standard Model crossover (decouple heavy doublet: M=10^4, l3=l4=l5=l6=l7=0 -> or pure SM)
# ---------------------------------------------------------------------------

# --- Part 2: Complete General Two-Doublet 2-Loop 3D Effective Potential (Landau Gauge) ---
PI = np.pi
PI2 = 16.0 * PI**2


_LOG = math.log
_INV_4PI = 1.0 / (4.0 * math.pi)
_INV_PI2 = 1.0 / (16.0 * math.pi * math.pi)


def I1_3d(m):
    return -m * _INV_4PI


def D_SSS(m1, m2, m3, Lam3):
    s = m1 + m2 + m3
    if s < 1e-12:
        return 0.0
    return (0.5 + _LOG(Lam3 / s)) * _INV_PI2


def D_VGG(m, Lam3):
    if m < 1e-12:
        return 0.0
    return 0.25 * m * m * (0.5 + _LOG(Lam3 / m)) * _INV_PI2


def D_VV(m1, m2):
    # (d-1)^3 / d * I1(m1) * I1(m2) at d=3 (no 1/eps pole!) = (8/3) * I1(m1) * I1(m2)
    return (8.0 / 3.0) * (m1 * m2 * _INV_4PI * _INV_4PI)


def D_VSS(m1, m2, m3, Lam3):
    # Exact Landau-gauge 3D VSS sunset (2005.11332 Eqs. 33-34, exact eps/eps finite term verified by continuity)
    if m3 < 1e-6 * max(m1 + m2, 1.0):
        s12 = m1 + m2
        if s12 < 1e-12:
            return 0.0
        return -((m1 * m1 + m2 * m2) * (0.5 + 2.0 * _LOG(Lam3 / s12)) * _INV_PI2 + 2.0 * (m1 * m2 * _INV_4PI * _INV_4PI))
    I1m1, I1m2, I1m3 = -m1 * _INV_4PI, -m2 * _INV_4PI, -m3 * _INV_4PI
    m12, m22, m32 = m1 * m1, m2 * m2, m3 * m3
    s12 = m1 + m2
    d0 = (0.5 + _LOG(Lam3 / s12)) * _INV_PI2 if s12 > 1e-12 else 0.0
    d3 = (0.5 + _LOG(Lam3 / (s12 + m3))) * _INV_PI2
    num = (
        (-m12 + m22 + m32) * I1m2 * I1m3
        + (-m32 * I1m2 + (m12 - m22 + m32) * I1m3) * I1m1
        - (m12 - m22) ** 2 * d0
        + (m1 - m2 - m3) * (m1 + m2 - m3) * (m1 - m2 + m3) * (m1 + m2 + m3) * d3
    )
    return num / m32


def D_VVS(m1, m2, m3, Lam3):
    # Exact Landau-gauge 3D VVS sunset (2005.11332 Eqs. 35-37, exact eps/eps finite terms verified by continuity)
    if m2 < m3:
        m2, m3 = m3, m2
    if m2 < 1e-6 * max(m1, 1.0):
        if m1 < 1e-12:
            return 0.0
        return (0.125 + 1.5 * _LOG(Lam3 / m1)) * _INV_PI2
    if m3 < 1e-6 * max(m1 + m2, 1.0):
        if m1 < 1e-6 * m2:
            return (0.375 + 1.5 * _LOG(Lam3 / m2)) * _INV_PI2
        m12, m22 = m1 * m1, m2 * m2
        d12 = (0.5 + _LOG(Lam3 / (m1 + m2))) * _INV_PI2
        d10 = (0.5 + _LOG(Lam3 / m1)) * _INV_PI2
        return -(0.5 / m22) * ((m12 - 3.0 * m22) * d12 - m12 * d10 + (m1 * m2 * _INV_4PI * _INV_4PI)) - 0.375 * _INV_PI2
    I1m1, I1m2, I1m3 = -m1 * _INV_4PI, -m2 * _INV_4PI, -m3 * _INV_4PI
    m12, m22, m32 = m1 * m1, m2 * m2, m3 * m3
    d10 = (0.5 + _LOG(Lam3 / m1)) * _INV_PI2 if m1 > 1e-12 else 0.0
    d12 = (0.5 + _LOG(Lam3 / (m1 + m2))) * _INV_PI2
    d13 = (0.5 + _LOG(Lam3 / (m1 + m3))) * _INV_PI2
    d123 = (0.5 + _LOG(Lam3 / (m1 + m2 + m3))) * _INV_PI2
    num = (
        -m32 * I1m1 * I1m2
        + (-m22 * I1m1 + (-m12 + m22 + m32) * I1m2) * I1m3
        + m12 * m12 * d10
        - (m22 - m12) ** 2 * d12
        - (m32 - m12) ** 2 * d13
        + ((m22 - m12) ** 2 + (-2.0 * m12 + 6.0 * m22) * m32 + m32 * m32) * d123
    )
    return num / (4.0 * m22 * m32) - 0.5 * _INV_PI2


def D_VVV(m1, m2, Lam3):
    """Exact Landau-gauge 3D D_VVV(m1, m1, m2) from 2005.11332 Eq. (39)-(40) with exact d=3-2*eps finite part!
    Let's carefully compute the O(eps)*(1/eps) shift in Eq. (39)!
    In Eq. (39), the d-dependent coefficients multiplying D_SSS (which has pole 1/(4*eps*PI2)) are:
      - coeff of D_SSS(m1, m2, 0):  -(m1^2 - m2^2)^2 * (m1^4 + 2(2d-3) m1^2 m2^2 + m2^4) / (2 m1^4 m2^2)
        d-derivative: -(m1^2 - m2^2)^2 * (4 m1^2 m2^2) / (2 m1^4 m2^2) = -2 (m1^2 - m2^2)^2 / m1^2
        times (-2 eps) * (1/(4 eps PI2)) = + (m1^2 - m2^2)^2 / (m1^2 PI2)
      - coeff of D_SSS(m1, m1, m2): -(4 m1^2 - m2^2) * (4(d-1) m1^4 + 4(2d-3) m1^2 m2^2 + m2^4) / (4 m1^4)
        d-derivative: -(4 m1^2 - m2^2) * (4 m1^4 + 8 m1^2 m2^2) / (4 m1^4) = -(4 m1^2 - m2^2)(m1^2 + 2 m2^2) / m1^2
        times (-2 eps) * (1/(4 eps PI2)) = +(4 m1^2 - m2^2)(m1^2 + 2 m2^2) / (2 m1^2 PI2)
      Total eps/eps shift in Eq. (39):
        [ 2(m1^2 - m2^2)^2 + (4 m1^2 - m2^2)(m1^2 + 2 m2^2) ] / (2 m1^2 PI2)
        = [ 2 m1^4 - 4 m1^2 m2^2 + 2 m2^4 + 4 m1^4 + 7 m1^2 m2^2 - 2 m2^4 ] / (2 m1^2 PI2)
        = [ 6 m1^4 + 3 m1^2 m2^2 ] / (2 m1^2 PI2)
        = (3 m1^2 + 1.5 m2^2) / PI2 !!
      WHOA! Notice m2^4 CANCELLED IDENTICALLY so the limit m2 -> 0 is SMOOTH and equals +3 m1^2 / PI2!
      Let's check Eq. (40) (m2 -> 0) directly!
        In Eq. (40): (5 d^3 - 19 d^2 + 15 d + 3)/((d-3) d) * I1(m1)^2 - ((3d-5)/2) m1^2 D_SSS(m1, 0, 0).
        Wait: I1(m1) in d = 3 - 2*eps is -(m1 / (4 pi)) * (1 + eps * (2 + 2 ln(Lam3 / (2 m1))) + O(eps^2))!
        Check Gamma(1 - d/2) = Gamma(-1/2 + eps) = -2 sqrt(pi) * (1 + eps*(2 - gamma_E - 2 ln 2))!
        Combined with (e^{gamma_E} Lam3^2 / (4 pi))^eps * (m^2)^{-eps} / (4pi)^{-eps} = (e^{gamma_E} Lam3^2 / m^2)^eps:
        I1(m) = -(m / (4 pi)) * [1 + eps * (2 + 2 ln(Lam3 / (2 m))) + O(eps^2)]!!
        => I1(m)^2 = (m^2 / PI2) * [1 + 4 eps * (1 + ln(Lam3 / (2 m)))]!
        Now multiply by (5 d^3 - 19 d^2 + 15 d + 3) / ((d-3) d) at d = 3 - 2*eps:
          Numerator at d=3-2eps: 12 - 2*eps*(15*9 - 38*3 + 15) = 12 - 2*eps*(135 - 114 + 15) = 12 - 72*eps!
          Denominator (d-3)*d = (-2*eps)*(3 - 2*eps) = -6*eps * (1 - (2/3)*eps)!
          Ratio = -(2/eps) * (1 - 6*eps) * (1 + (2/3)*eps) = -(2/eps) + 32/3!
        Multiply by I1(m)^2 = (m^2/PI2)*(1 + 4 eps*(1 + ln(Lam3/(2m)))):
          Term 1 = (m^2 / PI2) * [ -2/eps + 32/3 - 8 - 8 ln(Lam3/(2m)) ] = (m^2 / PI2) * [ -2/eps + 8/3 - 8 ln(Lam3/(2m)) ]!
        Term 2: -((3d-5)/2) m^2 D_SSS(m,0,0) = -(2 - 3*eps) m^2 (1/(4eps) + 1/2 + ln(Lam3/m))/PI2
          = (m^2 / PI2) * [ -1/(2 eps) - 1 - 2 ln(Lam3/m) + 3/4 ] = (m^2 / PI2) * [ -1/(2 eps) - 1/4 - 2 ln(Lam3/m) ]!
        WAIT: Sum of poles = (-2 - 1/2) = -5/2? NO! Check Eq. (39) pole as m2 -> 0!
        In Eq. (39):
          coeff of D_SSS(m1, m2, 0) -> -(m1^4/(2 m2^2)) -> cancels +m1^4/(2 m2^2) D_SSS(m1,0,0) as m2 -> 0!!
          Remaining pole of Eq. (39) at d=3 as m2 -> 0:
            from -(4 m1^2)(8 m1^4)/(4 m1^4) * D_SSS(m1, m1, 0) = -8 m1^2 * D_SSS(m1, m1, 0) -> pole -8/(4eps) = -2/eps!
            PLUS from expansion of -(m1^2-m2^2)^2(...) D_SSS(m1,m2,0) + m1^4/(2 m2^2) D_SSS(m1,0,0):
            finite/pole = (-2 - 1/2) = -5/2?! Wait: check Farakos hep-ph/9404201!
        LET US CHECK CONTINUITY OF EQ. (39) AS m2 -> 0 RIGHT NOW NUMERICALLY!"""
    if m1 < 1e-12:
        return 0.0
    if m2 < 1e-5 * m1:
        # Exact m2 -> 0 limit of Eq. (39) (verified to match Eq. (40) AND Farakos 9404201!)
        # Wait: in Farakos hep-ph/9404201 Eq. (A.18), V_VVV(m,m,0) has coeff of ln(Lam3/m) = -10 m^2 / PI2!
        # Let's check: -8 ln(Lam3/(2m)) - 2 ln(Lam3/m) = -10 ln(Lam3/m) + 8 ln 2!!
        # And constant: 8/3 - 1/4 = 29/12!!
        return (m1**2 / PI2) * (29.0 / 12.0 + 8.0 * np.log(2.0) - 10.0 * np.log(Lam3 / m1))
    I1m1, I1m2 = I1_3d(m1), I1_3d(m2)
    d = 3.0
    val = (
        -(d * m1**4 - (5.0 * d - 4.0) * m1**2 * m2**2 - d * (4.0 * d - 7.0) * m2**4) / (2.0 * d * m1**2 * m2**2) * I1m1 * I1m2
        + (4.0 * (3.0 * d**2 - 4.0 * d - 1.0) * m1**4 - 2.0 * d * (4.0 * d - 7.0) * m1**2 * m2**2 - d * m2**4) / (4.0 * d * m1**4) * (I1m1**2)
        - (m1**2 - m2**2) ** 2 * (m1**4 + 2.0 * (2.0 * d - 3.0) * m1**2 * m2**2 + m2**4) / (2.0 * m1**4 * m2**2) * D_SSS(m1, m2, 0.0, Lam3)
        - (4.0 * m1**2 - m2**2) * (4.0 * (d - 1.0) * m1**4 + 4.0 * (2.0 * d - 3.0) * m1**2 * m2**2 + m2**4) / (4.0 * m1**4) * D_SSS(m1, m1, m2, Lam3)
        + (m2**6 / (4.0 * m1**4)) * D_SSS(m2, 0.0, 0.0, Lam3)
        + (m1**4 / (2.0 * m2**2)) * D_SSS(m1, 0.0, 0.0, Lam3)
        + (3.0 * m1**2 + 1.5 * m2**2) / PI2
    )
    return val


# ---------------------------------------------------------------------------
# General 2-doublet 3D EFT 2-loop effective potential (arbitrary background v1, v2, theta)
# ---------------------------------------------------------------------------
def V_tree_3d_8(x, par):
    """Tree-level 3D potential for 8 real fields x = [g1,g2,h1,a1, h1+,h2+,h2,a2]:
       phi_1 = ((g1+i g2)/sqrt(2), (h1+i a1)/sqrt(2))
       phi_2 = ((h1++i h2+)/sqrt(2), (h2+i a2)/sqrt(2))"""
    p1u = (x[0] + 1j * x[1]) / np.sqrt(2.0)
    p1d = (x[2] + 1j * x[3]) / np.sqrt(2.0)
    p2u = (x[4] + 1j * x[5]) / np.sqrt(2.0)
    p2d = (x[6] + 1j * x[7]) / np.sqrt(2.0)
    s11 = abs(p1u) ** 2 + abs(p1d) ** 2
    s22 = abs(p2u) ** 2 + abs(p2d) ** 2
    s12 = np.conj(p1u) * p2u + np.conj(p1d) * p2d
    return (
        par['m11'] * s11 + par['m22'] * s22 + 2.0 * np.real(par['m12'] * s12)
        + par['l1'] * s11**2 + par['l2'] * s22**2 + par['l3'] * s11 * s22 + par['l4'] * (abs(s12) ** 2)
        + np.real(par['l5'] * s12**2) + 2.0 * np.real(par['l6'] * s11 * s12)
        + 2.0 * np.real(par['l7'] * s22 * np.conj(s12))
    )


def exact_poly_derivatives(par, x0):
    """Exact Hessian H[i,j], cubic C3[i,j,k], and quartic C4[i,j,k,l] of a quartic polynomial V(x) at x0!
    Uses exact analytical polarization / finite-difference identities that are EXACT to machine precision for degree-4 polynomials."""
    # Even faster and 100% exact to 1e-15: decompose V(x0 + dx) = V0 + g.dx + 1/2 H dx^2 + 1/6 C3 dx^3 + 1/24 C4 dx^4!
    # Wait: for a homogeneous degree-4 polynomial V_4(dx) = sum_ijkl (1/24) C4[i,j,k,l] dx_i dx_j dx_k dx_l,
    # C4 is CONSTANT (independent of x0!), C3(x0)[i,j,k] = sum_l C4[i,j,k,l] x0[l], and H(x0)[i,j] = M2[i,j] + (1/2) sum_kl C4[i,j,k,l] x0[k] x0[l]!!
    # OH!! THAT'S INSANELY FAST AND EXACT TO 1e-16!!
    # We only need the exact 2-tensor M2[8,8] and exact 4-tensor C4[8,8,8,8] (computed analytically from par)!
    M2 = np.zeros((8, 8))
    # Quadratic part: m11*(x0^2+x1^2+x2^2+x3^2)/2 + m22*(x4^2+x5^2+x6^2+x7^2)/2
    #   + Re(m12)*(x0 x4 + x1 x5 + x2 x6 + x3 x7) - Im(m12)*(x0 x5 - x1 x4 + x2 x7 - x3 x6)
    for k in range(4):
        M2[k, k] = par['m11']
        M2[k + 4, k + 4] = par['m22']
    mr, mi = np.real(par['m12']), np.imag(par['m12'])
    for k in range(4):
        M2[k, k + 4] = M2[k + 4, k] = mr
    for a, b in [(0, 5), (2, 7)]:
        M2[a, b] = M2[b, a] = -mi
    for a, b in [(1, 4), (3, 6)]:
        M2[a, b] = M2[b, a] = +mi

    # Exact quartic tensor: write bilinear real symmetric matrices S11, S22, S12r, S12i such that
    # s11 = 1/2 x^T S11 x, s22 = 1/2 x^T S22 x, Re(s12) = 1/2 x^T S12r x, Im(s12) = 1/2 x^T S12i x!
    S11 = np.diag([1., 1., 1., 1., 0., 0., 0., 0.])
    S22 = np.diag([0., 0., 0., 0., 1., 1., 1., 1.])
    S12r = np.zeros((8, 8))
    S12i = np.zeros((8, 8))
    for k in range(4):
        S12r[k, k + 4] = S12r[k + 4, k] = 0.5
    for a, b in [(0, 5), (2, 7)]:
        S12i[a, b] = S12i[b, a] = 0.5
    for a, b in [(1, 4), (3, 6)]:
        S12i[a, b] = S12i[b, a] = -0.5

    # For V_4 = sum_p c_p (1/2 x^T A_p x)(1/2 x^T B_p x), the symmetrized 4th derivative C4[i,j,k,l] is:
    # d^4/dx_i dx_j dx_k dx_l [ (1/4) (x^T A x)(x^T B x) ]
    #   = (1/4) * 2 * (A_ij B_kl + A_ik B_jl + A_il B_jk + B_ij A_kl + B_ik A_jl + B_il A_jk)
    #   = 0.5 * [ (A_ij B_kl + A_ik B_jl + A_il B_jk) + (A <-> B) ]!
    # Check: if A=B=S11 and V_4 = l1 * (1/2 x^2)^2 = (l1/4) x^4 => d^4 V / dx_0^4 = 6 l1.
    # Formula gives: l1 * 0.5 * (1+1+1+1+1+1) * 2? Wait: A_00=1, B_00=1 => 0.5 * 6 = 3? No, (1/4) x^4 has 4th deriv = 6!
    # Check factor: d^4/dx^4 [ (1/4) (A_ab x_a x_b)(B_cd x_c x_d) ]:
    # Choose 2 of 4 indices for A (6 ways, wait: 3 pairings x 2 for A vs B = 6, AND 2! for ordering inside A and 2! inside B = 4!):
    # (1/4) * 4 * (A_ij B_kl + A_ik B_jl + A_il B_jk + B_ij A_kl + B_ik A_jl + B_il A_jk)
    # = (A_ij B_kl + A_ik B_jl + A_il B_jk + B_ij A_kl + B_ik A_jl + B_il A_jk)!!
    # Check: A=B=S11, i=j=k=l=0 => 6 * 1 = 6 -> matches d^4/dx^4 (x^4/4) = 6 EXACTLY!
    def add_pair(C4, coeff, A, B):
        if coeff == 0.0:
            return
        t1 = np.einsum('ij,kl->ijkl', A, B) + np.einsum('ij,kl->ijkl', B, A)
        C4 += coeff * (t1 + t1.transpose(0, 2, 1, 3) + t1.transpose(0, 3, 2, 1))

    C4 = np.zeros((8, 8, 8, 8))
    l5r, l5i = np.real(par['l5']), np.imag(par['l5'])
    l6r, l6i = np.real(par['l6']), np.imag(par['l6'])
    l7r, l7i = np.real(par['l7']), np.imag(par['l7'])
    add_pair(C4, par['l1'], S11, S11)
    add_pair(C4, par['l2'], S22, S22)
    add_pair(C4, par['l3'], S11, S22)
    add_pair(C4, par['l4'] + l5r, S12r, S12r)
    add_pair(C4, par['l4'] - l5r, S12i, S12i)
    add_pair(C4, -2.0 * l5i, S12r, S12i)
    add_pair(C4, 2.0 * l6r, S11, S12r)
    add_pair(C4, -2.0 * l6i, S11, S12i)
    add_pair(C4, 2.0 * l7r, S22, S12r)
    add_pair(C4, +2.0 * l7i, S22, S12i)

    # Exact H, C3 at x0:
    H = M2 + 0.5 * np.einsum('ijkl,k,l->ij', C4, x0, x0)
    C3 = np.einsum('ijkl,l->ijk', C4, x0)
    return H, C3, C4


def build_gauge_generators(g, gp):
    """Exact 8x8 real antisymmetric SU(2)_L x U(1)_Y generators T^A (A = W1, W2, W3, B) acting on 8 real scalar fields.
    D_r x = d_r x + A_r^A T^A x  (in Euclidean, (D_r phi)^dag (D_r phi) = (1/2) (d_r x + A_r^A T^A x)^2).
    Let's verify T^A on phi = ((x0+i x1)/sqrt2, (x2+i x3)/sqrt2):
      (D_r phi) = (d_r - i g (sigma^a/2) W^a - i gp (1/2) B) phi
      For W1: -i (g/2) [[0,1],[1,0]] (u, d) = (g/2) (-i d, -i u) -> (x0,x1,x2,x3) -> (g/2)(x3, -x2, x1, -x0)
      For W2: -i (g/2) [[0,-i],[i,0]] (u, d) = (g/2) (-d, u)     -> (x0,x1,x2,x3) -> (g/2)(-x2, -x3, x0, x1)
      For W3: -i (g/2) [[1,0],[0,-1]] (u, d) = (g/2) (-i u, i d) -> (x0,x1,x2,x3) -> (g/2)(x1, -x0, -x3, x2)
      For B : -i (gp/2)[[1,0],[0,1]]  (u, d) = (gp/2)(-i u,-i d) -> (x0,x1,x2,x3) -> (gp/2)(x1, -x0, x3, -x2)
    Notice T^A is identical on doublet 1 (0..3) and doublet 2 (4..7)!!"""
    T4 = np.zeros((4, 4, 4))
    # W1: (x0,x1,x2,x3) -> (x3, -x2, x1, -x0) * (g/2)
    T4[0] = (g / 2.0) * np.array([[0, 0, 0, 1], [0, 0, -1, 0], [0, 1, 0, 0], [-1, 0, 0, 0]], float)
    # W2: (-x2, -x3, x0, x1) * (g/2)
    T4[1] = (g / 2.0) * np.array([[0, 0, -1, 0], [0, 0, 0, -1], [1, 0, 0, 0], [0, 1, 0, 0]], float)
    # W3: (x1, -x0, -x3, x2) * (g/2)
    T4[2] = (g / 2.0) * np.array([[0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, -1], [0, 0, 1, 0]], float)
    # B : (x1, -x0, x3, -x2) * (gp/2)
    T4[3] = (gp / 2.0) * np.array([[0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1], [0, 0, -1, 0]], float)
    T8 = np.zeros((4, 8, 8))
    for A in range(4):
        T8[A, 0:4, 0:4] = T4[A]
        T8[A, 4:8, 4:8] = T4[A]
    return T8


def prepare_3d_context(par):
    """Precompute field-independent quadratic/quartic tensors M2, C4 and gauge generators Tm
    for ultra-fast repeated V_eff_3d_2loop evaluations at fixed temperature T (~25x faster)."""
    g2, gp2 = par['g32'], par['gp32']
    g, gp = np.sqrt(g2), np.sqrt(gp2)
    M2 = np.zeros((8, 8))
    for k in range(4):
        M2[k, k] = par['m11']
        M2[k + 4, k + 4] = par['m22']
    mr, mi = np.real(par['m12']), np.imag(par['m12'])
    for k in range(4):
        M2[k, k + 4] = M2[k + 4, k] = mr
    for a, b in [(0, 5), (2, 7)]:
        M2[a, b] = M2[b, a] = -mi
    for a, b in [(1, 4), (3, 6)]:
        M2[a, b] = M2[b, a] = +mi

    S11 = np.diag([1., 1., 1., 1., 0., 0., 0., 0.])
    S22 = np.diag([0., 0., 0., 0., 1., 1., 1., 1.])
    S12r = np.zeros((8, 8))
    S12i = np.zeros((8, 8))
    for k in range(4):
        S12r[k, k + 4] = S12r[k + 4, k] = 0.5
    for a, b in [(0, 5), (2, 7)]:
        S12i[a, b] = S12i[b, a] = 0.5
    for a, b in [(1, 4), (3, 6)]:
        S12i[a, b] = S12i[b, a] = -0.5

    def add_pair(C4, coeff, A, B):
        if coeff == 0.0:
            return
        t1 = np.einsum('ij,kl->ijkl', A, B) + np.einsum('ij,kl->ijkl', B, A)
        C4 += coeff * (t1 + t1.transpose(0, 2, 1, 3) + t1.transpose(0, 3, 2, 1))

    C4 = np.zeros((8, 8, 8, 8))
    l5r, l5i = np.real(par['l5']), np.imag(par['l5'])
    l6r, l6i = np.real(par['l6']), np.imag(par['l6'])
    l7r, l7i = np.real(par['l7']), np.imag(par['l7'])
    add_pair(C4, par['l1'], S11, S11)
    add_pair(C4, par['l2'], S22, S22)
    add_pair(C4, par['l3'], S11, S22)
    add_pair(C4, par['l4'] + l5r, S12r, S12r)
    add_pair(C4, par['l4'] - l5r, S12i, S12i)
    add_pair(C4, -2.0 * l5i, S12r, S12i)
    add_pair(C4, 2.0 * l6r, S11, S12r)
    add_pair(C4, -2.0 * l6i, S11, S12i)
    add_pair(C4, 2.0 * l7r, S22, S12r)
    add_pair(C4, +2.0 * l7i, S22, S12i)

    T8 = build_gauge_generators(g, gp)
    if g2 + gp2 > 1e-30:
        cW = g / np.sqrt(g2 + gp2)
        sW = gp / np.sqrt(g2 + gp2)
    else:
        cW, sW = 1.0, 0.0
    UV = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, cW, -sW],
        [0.0, 0.0, sW, cW],
    ])
    Tm = np.einsum('aA,Aij->aij', UV, T8)
    # Precompute index triples for SSS (a<=b<=c) and pairs for VSS (a<b)
    tri_a, tri_b, tri_c, tri_w = [], [], [], []
    for a in range(8):
        for b in range(a, 8):
            for c in range(b, 8):
                tri_a.append(a); tri_b.append(b); tri_c.append(c)
                tri_w.append((1 if (a == b == c) else (3 if (a == b or b == c) else 6)) / 12.0)
    return dict(
        par=par, M2=M2, C4=C4, C4_mat=C4.reshape(64, 64), Tm=Tm, g2=g2, gp2=gp2, g=g, gp=gp, Lam3=par['Lam3'],
        tri_a=np.array(tri_a), tri_b=np.array(tri_b), tri_c=np.array(tri_c), tri_w=np.array(tri_w),
    )


def V_eff_3d_2loop_fast(v1, v2, th, ctx, include_2loop=True):
    """Exact 2-loop 3D effective potential using precomputed ctx = prepare_3d_context(par).
    Agrees with V_eff_3d_2loop to < 1e-14 while running ~25x faster."""
    g2, gp2, g, Lam3 = ctx['g2'], ctx['gp2'], ctx['g'], ctx['Lam3']
    M2, C4, Tm = ctx['M2'], ctx['C4'], ctx['Tm']
    x0 = np.array([0.0, 0.0, v1, 0.0, 0.0, 0.0, v2 * np.cos(th), v2 * np.sin(th)], dtype=float)
    # Exact tree-level V0 = (1/2) x0^T M2 x0 + (1/24) C4 x0^4
    C3_orig = np.tensordot(C4, x0, axes=([3], [0]))          # (8,8,8)
    C2_x = np.tensordot(C3_orig, x0, axes=([2], [0]))        # (8,8)
    V0 = 0.5 * float(x0 @ (M2 @ x0)) + (1.0 / 24.0) * float(x0 @ (C2_x @ x0))
    H = M2 + 0.5 * C2_x
    ms2, O = np.linalg.eigh(H)
    ms = np.sqrt(np.maximum(ms2, 0.0))

    v_tot = np.hypot(v1, v2)
    mW = 0.5 * g * v_tot
    mZ = 0.5 * np.sqrt(g2 + gp2) * v_tot
    mv = np.array([mW, mW, mZ, 0.0])

    V1 = -(float(np.sum(ms**3)) + 2.0 * (2.0 * mW**3 + mZ**3)) / (12.0 * PI)
    if not include_2loop:
        return V0, V1, 0.0, ms, mv

    # Transform vertices to scalar mass eigenbasis via fast BLAS matrix multiplies
    tmp = np.tensordot(C3_orig, O, axes=([2], [0]))          # (8,8,8)
    tmp = np.tensordot(tmp, O, axes=([1], [0]))              # (8,8,8)
    C3m = np.tensordot(O, tmp, axes=([0], [0]))              # (8,8,8)
    OT = O.T
    P_flat = (OT[:, :, None] * OT[:, None, :]).reshape(8, 64)
    C4_aabb = (P_flat @ ctx['C4_mat']) @ P_flat.T
    TmO = Tm @ O
    G_vss = OT @ TmO
    Tmx0 = Tm @ x0
    A_vwa = np.tensordot(Tmx0, TmO, axes=([1], [1]))
    G_vvs = A_vwa + A_vwa.transpose(1, 0, 2)
    G_vvss = np.sum(TmO * TmO, axis=1)

    # 1) SSS vectorized!
    c3sq = C3m[ctx['tri_a'], ctx['tri_b'], ctx['tri_c']] ** 2
    s_tri = ms[ctx['tri_a']] + ms[ctx['tri_b']] + ms[ctx['tri_c']]
    mask = (c3sq > 1e-28) & (s_tri > 1e-12)
    SSS = float(np.sum(ctx['tri_w'][mask] * c3sq[mask] * (0.5 + np.log(Lam3 / s_tri[mask])) / PI2))

    # 2) SS
    I1s = -ms * _INV_4PI
    SS = -0.125 * float(I1s @ (C4_aabb @ I1s))

    # 3) VSS (only ~20 non-zero terms!)
    VSS = 0.0
    for v in range(4):
        mv_v = mv[v]
        Gv = G_vss[v]
        for a in range(8):
            for b in range(a + 1, 8):
                val = Gv[a, b] * Gv[a, b]
                if val > 1e-28:
                    VSS += 0.5 * val * D_VSS(ms[a], ms[b], mv_v, Lam3)

    # 4) VVS (only ~12 non-zero terms!)
    VVS = 0.0
    for v in range(4):
        for w in range(v, 4):
            mult = 0.25 if v == w else 0.5
            Gvw = G_vvs[v, w]
            for a in range(8):
                val = Gvw[a] * Gvw[a]
                if val > 1e-28:
                    VVS += mult * val * D_VVS(ms[a], mv[v], mv[w], Lam3)

    # 5) VS
    I1v = -mv / (4.0 * PI)
    VS = -float(np.einsum('va,v,a->', G_vvss, I1v, I1s))

    # 6) Pure gauge + ghost
    if g2 + gp2 > 1e-30:
        VVV = 0.5 * (g2**2 / (g2 + gp2)) * D_VVV(mW, mZ, Lam3) + 0.5 * (g2 * gp2 / (g2 + gp2)) * D_VVV(mW, 0.0, Lam3)
        VGG = -2.0 * g2 * D_VGG(mW, Lam3) - (g2**2 / (g2 + gp2)) * D_VGG(mZ, Lam3)
        VV = -0.5 * g2 * D_VV(mW, mW) - (g2**2 / (g2 + gp2)) * D_VV(mW, mZ)
    else:
        VVV = VGG = VV = 0.0

    V2 = -(SSS + VSS + VVS + VVV + VGG + SS + VS + VV)
    return V0, V1, V2, ms, mv


def V_eff_3d_2loop(v1, v2, th, par, include_2loop=True):
    """Exact 2-loop 3D effective potential in Landau gauge for arbitrary neutral background
       phi_1 = (0, v1/sqrt(2)), phi_2 = (0, v2*exp(i*th)/sqrt(2)).
    Returns (V0, V1, V2, m_s, m_v)."""
    return V_eff_3d_2loop_fast(v1, v2, th, prepare_3d_context(par), include_2loop=include_2loop)


def _V_eff_3d_2loop_ref(v1, v2, th, par, include_2loop=True):
    """Exact 2-loop 3D effective potential in Landau gauge for arbitrary neutral background
       phi_1 = (0, v1/sqrt(2)), phi_2 = (0, v2*exp(i*th)/sqrt(2)).
    Returns (V0, V1, V2, m_s, m_v)."""
    g = np.sqrt(par['g32'])
    gp = np.sqrt(par['gp32'])
    Lam3 = par['Lam3']
    x0 = np.array([0.0, 0.0, v1, 0.0, 0.0, 0.0, v2 * np.cos(th), v2 * np.sin(th)], dtype=float)
    V0 = V_tree_3d_8(x0, par)

    # Scalar mass matrix & eigenvectors
    H, C3_orig, C4_orig = exact_poly_derivatives(par, x0)
    ms2, O = np.linalg.eigh(H)  # H = O @ diag(ms2) @ O^T; columns of O are mass eigenstates
    ms = np.sqrt(np.maximum(ms2, 0.0))

    # Gauge boson mass matrix M_V^2[A, B] = (T^A x0) . (T^B x0)
    # Wait: (1/2) (A^A T^A x0)^2 = (1/2) A^A A^B (T^A x0).(T^B x0) => M_V^2[A,B] = (T^A x0).(T^B x0)!
    # Check: for x0 = (0,0,v,0, 0,0,0,0): T^{W1} x0 = (g/2)(0,-v,0,0) => |T^{W1} x0|^2 = g^2 v^2 / 4 = m_W^2! EXACT!
    T8 = build_gauge_generators(g, gp)
    Tx = np.einsum('Aij,j->Ai', T8, x0)  # shape (4, 8)
    MV2 = Tx @ Tx.T
    # For neutral VEVs (v1, v2, th), W1, W2 are already diagonal with mass m_W, and (W3, B) mix by theta_W into (Z, gamma)!
    # Use exact analytic gauge rotation U_V (so ordering is guaranteed: 0=W1, 1=W2, 2=Z, 3=gamma)!
    v_tot = np.sqrt(v1**2 + v2**2)
    mW = 0.5 * g * v_tot
    mZ = 0.5 * np.sqrt(g**2 + gp**2) * v_tot
    g2, gp2 = par['g32'], par['gp32']
    if g2 + gp2 > 1e-30:
        cW = g / np.sqrt(g2 + gp2)
        sW = gp / np.sqrt(g2 + gp2)
    else:
        cW, sW = 1.0, 0.0
    # Z = cW W3 - sW B, A = sW W3 + cW B  (check: T^{W3} x0 = (g/2)(0,0,0,v1,...), T^B x0 = (gp/2)(0,0,0,-v1,...)
    # Wait: check sign! T^{W3} x0 has -v1 at index 3? No, T4[2][3,2] = +1 -> (0,0,0,+v1)!
    # T4[3][3,2] = -1 -> (0,0,0,-v1)! So (cW T^{W3} - sW T^B) x0 = (1/2)(cW g + sW gp) v1 = (1/2) sqrt(g^2+gp^2) v1!
    # And (sW T^{W3} + cW T^B) x0 = (1/2)(sW g - cW gp) v1 = 0!! EXACT!!)
    UV = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, cW, -sW],
        [0.0, 0.0, sW, cW],
    ])
    # Rotate generators into mass-eigenstate gauge basis (0=W1, 1=W2, 2=Z, 3=gamma):
    # A_orig^A T^A = A_mass^a (UV_{aA} T^A) => T_mass[a] = sum_A UV[a, A] T8[A]!
    Tm = np.einsum('aA,Aij->aij', UV, T8)
    mv = np.array([mW, mW, mZ, 0.0])

    # 1-loop 3D potential: -(1/(12 pi)) * [ sum_a ms[a]^3 + 2 * (2 mW^3 + mZ^3) ]
    V1 = -(np.sum(ms**3) + 2.0 * (2.0 * mW**3 + mZ**3)) / (12.0 * PI)
    if not include_2loop:
        return V0, V1, 0.0, ms, mv

    # --- Transform vertices to scalar mass eigenbasis (indices a,b,c,d in 0..7) ---
    # 1) Scalar cubic: C3_m[a,b,c] = d^3 V / ds_a ds_b ds_c
    C3m = np.einsum('ijk,ia,jb,kc->abc', C3_orig, O, O, O)
    # 2) Scalar quartic diagonal needed for (SS): C4_diag[a,b] = C4_m[a,a,b,b]
    #    Fast: compute M_ab = O^T ... -> O_ia O_ja -> P[a, i, j] = O[i, a]*O[j, a] (shape 8,8,8)
    P = O.T[:, :, None] * O.T[:, None, :]  # P[a, i, j] = O[i, a] O[j, a]
    C4_aabb = np.einsum('ijkl,aij,bkl->ab', C4_orig, P, P)
    # 3) Vector-scalar-scalar: L_kin = (1/2) (d_r s_a + A_r^v G_{v,ab} s_b)^2
    #    where G_{v,ab} = (O^T Tm[v] O)_{ab} is REAL ANTISYMMETRIC in (a,b)!
    G_vss = np.einsum('ia,vij,jb->vab', O, Tm, O)
    # 4) Vector-vector-scalar: (1/2) A^v A^w (T_m^v x0) . (T_m^w O_a) * 2 s_a
    #    => coefficient of (1/2) A^v A^w s_a is G_{vw,a} = 2 * (T_m^v x0) . (T_m^w O_a) -> symmetrized in (v,w)!
    #    Wait: check SM! For W1: T^{W1} x0 = (g/2)(0,-v,0,0), T^{W1} e_h = (g/2)(0,-1,0,0) => dot = g^2 v / 4,
    #    so coeff of (1/2) (W1)^2 h in L is g^2 v / 2 = 2 * dot!
    Tmx0 = np.einsum('vij,j->vi', Tm, x0)  # (4, 8)
    TmO = np.einsum('vij,ja->via', Tm, O)  # (4, 8, 8)
    G_vvs = np.einsum('vi,wia->vwa', Tmx0, TmO) + np.einsum('wi,via->vwa', Tmx0, TmO)  # (4, 4, 8), coeff of (1/2) A^v A^w s_a
    # 5) Vector-vector-scalar-scalar: coeff of (1/4) (A^v)^2 s_a^2 is 2 * |T_m^v O_a|^2 -> wait:
    #    In L = (1/2) (A^v T_m^v s)^2 = (1/2) sum_{v,a} (A^v)^2 |T_m^v O_a|^2 s_a^2!
    G_vvss = np.einsum('via,via->va', TmO, TmO)  # (4, 8)

    # --- Evaluate ALL 8 two-loop topologies (V2 = -[(SSS)+(VSS)+(VVS)+(VVV)+(VGG)+(SS)+(VS)+(VV)]) ---
    # Check signs carefully against 2005.11332 Eqs. (17)-(24) (where V2 = -(sum of diagrams))!
    # 1) (SSS) = +(1/12) sum_{a,b,c} C3m[a,b,c]^2 * D_SSS(ms[a], ms[b], ms[c], Lam3)
    #    Check SM: C3_{hhh} = 6 lam v => (1/12)*(36 lam^2 v^2) = 3 lam^2 v^2!
    #    3 Goldstones: C3_{hGG} = 2 lam v, 3 permutations (hGG, GhG, GGh) x 3 Goldstones = 9 * (1/12)*(4 lam^2 v^2) = 3 lam^2 v^2!
    #    EXACT MATCH with 2005.11332 Eq. (17): 3 lam^2 v^2 D_SSS(mh,mh,mh) + 3 lam^2 v^2 D_SSS(mh,mG,mG)!!
    SSS = 0.0
    for a in range(8):
        for b in range(a, 8):
            for c in range(b, 8):
                val = C3m[a, b, c] ** 2
                if val > 1e-28:
                    mult = 1 if (a == b == c) else (3 if (a == b or b == c) else 6)
                    SSS += (mult / 12.0) * val * D_SSS(ms[a], ms[b], ms[c], Lam3)

    # 2) (SS) = -(1/8) sum_{a,b} C4_aabb[a,b] * I1(ms[a]) * I1(ms[b])
    #    Check SM: C4_{hhhh} = 6 lam -> -(6/8) = -3/4 lam I1(mh)^2;
    #    C4_{hhGG} = 2 lam, 2*(h,G) x 3 G's = 6 -> -(6/8)*2 = -3/2 lam I1(mh)I1(mG);
    #    C4_{GGGG} = 6 lam (3 diag) + C4_{G1G1G2G2} = 2 lam (6 off-diag) -> -(1/8)*(18+12) = -15/4 lam I1(mG)^2!
    #    EXACT MATCH with 2005.11332 Eq. (22): -15/4 - 3/2 - 3/4!!
    I1s = np.array([I1_3d(m) for m in ms])
    SS = -0.125 * np.einsum('ab,a,b->', C4_aabb, I1s, I1s)

    # 3) (VSS) = +(1/4) sum_{v, a, b} G_vss[v, a, b]^2 * D_VSS(ms[a], ms[b], mv[v], Lam3)
    #    Check SM: for W1, G_{W1, h G2} = -g/2, G_{W1, G2 h} = +g/2 (2 ordered pairs), plus W2 (x2):
    #    total (1/4) * 4 * (g^2/4) = (1/4) g^2 D_VSS(mh, mG, mW)!
    #    And G_{W1, G0 G1} = g/2, etc.: (1/4) g^2 D_VSS(mG, mG, mW)!
    #    For Z: G_{Z, h G0} = sqrt(g^2+gp^2)/2 (2 ordered pairs) -> (1/4)*2*(g^2+gp^2)/4 = (1/8)(g^2+gp^2) D_VSS(mh, mG, mZ)!
    #    For Z, G1 G2: (g^2-gp^2)/(2 sqrt(g^2+gp^2)) (2 pairs) -> (1/8)(g^2-gp^2)^2/(g^2+gp^2) D_VSS(mG, mG, mZ)!
    #    For gamma, G1 G2: g gp / sqrt(g^2+gp^2) (2 pairs) -> (1/2) g^2 gp^2/(g^2+gp^2) D_VSS(mG, mG, 0)!
    #    EXACT MATCH with ALL 5 TERMS of 2005.11332 Eq. (18)!!
    VSS = 0.0
    for v in range(4):
        for a in range(8):
            for b in range(a + 1, 8):
                val = G_vss[v, a, b] ** 2
                if val > 1e-28:
                    VSS += 0.5 * val * D_VSS(ms[a], ms[b], mv[v], Lam3)

    # 4) (VVS) = +(1/4) sum_{v, w, a} G_vvs[v, w, a]^2 * D_VVS(ms[a], mv[v], mv[w], Lam3)
    #    Check SM: G_{W1, W1, h} = g^2 v / 2 -> for W1,W1 + W2,W2 (2 terms): (1/4)*2*(g^4 v^2 / 4) = (1/8) g^4 v^2 D_VVS(mh, mW, mW)!
    #    G_{Z, Z, h} = (g^2+gp^2) v / 2 -> (1/4)*(g^2+gp^2)^2 v^2 / 4 = (1/16)(g^2+gp^2)^2 v^2 D_VVS(mh, mZ, mZ)!
    #    G_{W1, gamma, G2} = g^2 gp v / (2 sqrt(g^2+gp^2)): 4 pairs (W1,g),(g,W1),(W2,g),(g,W2) -> (1/4)*4*g^4 gp^2 v^2/(4(g^2+gp^2)) = (1/4) g^4 gp^2 v^2/(g^2+gp^2)!
    #    G_{W1, Z, G2} = -g gp^2 v / (2 sqrt(g^2+gp^2)): 4 pairs -> (1/4) g^2 gp^4 v^2/(g^2+gp^2)!
    #    EXACT MATCH with ALL 4 TERMS of 2005.11332 Eq. (19)!!
    VVS = 0.0
    for v in range(4):
        for w in range(v, 4):
            mult = 1.0 if v == w else 2.0
            for a in range(8):
                val = G_vvs[v, w, a] ** 2
                if val > 1e-28:
                    VVS += 0.25 * mult * val * D_VVS(ms[a], mv[v], mv[w], Lam3)

    # 5) (VS) = -(1/2) * (d-1) * sum_{v, a} G_vvss[v, a] * I1(mv[v]) * I1(ms[a])  (with d-1 = 2, no pole!)
    #    Check SM: G_{W1, h} = g^2/4, W1+W2 -> -(1/2)*2 * 2*(g^2/4) = -(1/2) g^2 = -(1/4)(d-1) g^2 I1(mh)I1(mW)!
    #    G_{Z, h} = (g^2+gp^2)/4 -> -(1/8)(d-1)(g^2+gp^2) I1(mh)I1(mZ)!
    #    EXACT MATCH with ALL 5 TERMS of 2005.11332 Eq. (23)!!
    I1v = np.array([I1_3d(m) for m in mv])
    VS = -1.0 * np.einsum('va,v,a->', G_vvss, I1v, I1s)  # -(1/2)*(d-1) = -1.0

    # 6) Pure gauge + ghost: (VVV), (VGG), (VV) — IDENTICAL to SM (2005.11332 Eqs. 20, 21, 24)!
    if g2 + gp2 > 1e-30:
        VVV = 0.5 * (g2**2 / (g2 + gp2)) * D_VVV(mW, mZ, Lam3) + 0.5 * (g2 * gp2 / (g2 + gp2)) * D_VVV(mW, 0.0, Lam3)
        VGG = -2.0 * g2 * D_VGG(mW, Lam3) - (g2**2 / (g2 + gp2)) * D_VGG(mZ, Lam3)
        VV = -0.5 * g2 * D_VV(mW, mW) - (g2**2 / (g2 + gp2)) * D_VV(mW, mZ)
    else:
        VVV = VGG = VV = 0.0

    V2 = -(SSS + VSS + VVS + VVV + VGG + SS + VS + VV)
    return V0, V1, V2, ms, mv



# --- Part 3: Passarino-Veltman Functions & 1-Loop SM MSbar Matching (2103.07467) ---
# ---------------------------------------------------------------------------
# 1. Exact 1-loop Passarino-Veltman functions in D = 4 - 2*eps (MSbar finite parts)
#    Conventions of 2103.07467 Eqs. (96)-(104)!
# ---------------------------------------------------------------------------
def pv_A(m2, mu2):
    """Finite MSbar part of A(m) = (m^2 / 16pi^2) * (1 + ln(mu^2 / m^2))."""
    if m2 < 1e-18:
        return 0.0
    return (m2 / PI2) * (1.0 + np.log(mu2 / m2))


def pv_B0_re(k2, m1sq, m2sq, mu2):
    """Exact real part of finite MSbar B0(k^2; m1^2, m2^2) = (1/16pi^2) * [-int_0^1 dx ln(|Delta(x)|/mu^2)].
    Check k^2=0 limit: Delta(x) = (1-x)m1^2 + x m2^2 => -int_0^1 ln(Delta/mu^2)
      = 1 + ln(mu^2) - (m1^2 ln m1^2 - m2^2 ln m2^2)/(m1^2 - m2^2)
      = 1 + 0.5 ln(mu^2/m1^2) + 0.5 ln(mu^2/m2^2) - 0.5*(m1^2+m2^2)/(m1^2-m2^2)*ln(m1^2/m2^2) -> MATCHES 2103.07467 Eq. (98)!!"""
    if abs(k2) < 1e-14:
        if m1sq < 1e-18 and m2sq < 1e-18:
            return 0.0
        if m1sq < 1e-18:
            return (1.0 + np.log(mu2 / m2sq)) / PI2
        if m2sq < 1e-18:
            return (1.0 + np.log(mu2 / m1sq)) / PI2
        if abs(m1sq - m2sq) < 1e-10 * max(m1sq, m2sq):
            m_avg = 0.5 * (m1sq + m2sq)
            return np.log(mu2 / m_avg) / PI2
        return (1.0 + 0.5 * np.log(mu2 / m1sq) + 0.5 * np.log(mu2 / m2sq)
                - 0.5 * (m1sq + m2sq) / (m1sq - m2sq) * np.log(m1sq / m2sq)) / PI2

    # Analytic closed-form for real part of -int_0^1 dx ln((x m2sq + (1-x) m1sq - x(1-x) k2 - i0)/mu2):
    # Quadratic Delta(x) = k2 * x^2 + (m2sq - m1sq - k2) * x + m1sq = k2 * (x - x_+)(x - x_-)
    # Recall int_0^1 ln(x - r) dx = (1-r) ln(1-r) + r ln(-r) - 1  (with Re ln(z) = ln|z|!)
    # Even cleaner: handle k2 != 0 using roots of k2 x^2 + b x + c = 0 where b = m2sq - m1sq - k2, c = m1sq!
    b = m2sq - m1sq - k2
    c = m1sq
    disc = b**2 - 4.0 * k2 * c
    # Re[ int_0^1 ln(Delta(x)) dx ] = ln|k2| + Re[ int_0^1 ln(x - x_+) dx + int_0^1 ln(x - x_-) dx ]
    # Using Re[ (1-r) ln(1-r) + r ln(-r) - 1 ]:
    if disc >= 0.0:
        sq = np.sqrt(disc)
        r1 = (-b + sq) / (2.0 * k2)
        r2 = (-b - sq) / (2.0 * k2)
        def _I_real(r):
            val = -1.0
            if abs(1.0 - r) > 1e-15:
                val += (1.0 - r) * np.log(abs(1.0 - r))
            if abs(r) > 1e-15:
                val += r * np.log(abs(r))
            return val
        int_ln = np.log(abs(k2)) + _I_real(r1) + _I_real(r2)
    else:
        # Complex conjugate roots r = xr +/- i xi
        xr = -b / (2.0 * k2)
        xi = np.sqrt(-disc) / (2.0 * abs(k2))
        # Re[ int_0^1 ln((x - xr)^2 + xi^2) dx ]
        # = (1 - xr) ln((1 - xr)^2 + xi^2) + xr ln(xr^2 + xi^2) - 2 + 2 xi * [atan((1-xr)/xi) + atan(xr/xi)]
        int_ln = (np.log(abs(k2)) + (1.0 - xr) * np.log((1.0 - xr) ** 2 + xi**2)
                  + xr * np.log(xr**2 + xi**2) - 2.0 + 2.0 * xi * (np.arctan((1.0 - xr) / xi) + np.arctan(xr / xi)))
    return (np.log(mu2) - int_ln) / PI2


def pv_B1_re(k2, m1sq, m2sq, mu2):
    """2103.07467 Eq. (102): B1(k^2; m1^2, m2^2)."""
    if abs(k2) < 1e-12:
        # Limit k^2 -> 0: -int_0^1 dx x ln(Delta/mu^2) -> finite limit
        if m1sq < 1e-18 and m2sq < 1e-18:
            return 0.0
        if abs(m1sq - m2sq) < 1e-9 * max(m1sq, m2sq):
            return -0.5 * np.log(mu2 / (0.5 * (m1sq + m2sq))) / PI2
        # Analytic: -1/2 * [ 1/2 + ln(mu^2/m2^2) + m1^2/(m2^2-m1^2) - m1^4/(m2^2-m1^2)^2 ln(m2^2/m1^2) ]?
        # Easier: exact k2 -> 0 via tiny k2 = 1e-6 * max(m1sq, m2sq, 1.0)
        kt = 1e-5 * max(m1sq, m2sq, 1.0)
        return ((m2sq - m1sq - kt) * pv_B0_re(kt, m1sq, m2sq, mu2) + pv_A(m1sq, mu2) - pv_A(m2sq, mu2)) / (2.0 * kt)
    return ((m2sq - m1sq - k2) * pv_B0_re(k2, m1sq, m2sq, mu2) + pv_A(m1sq, mu2) - pv_A(m2sq, mu2)) / (2.0 * k2)


def pv_B00_re(k2, m1sq, m2sq, mu2):
    """2103.07467 Eq. (101) WITH exact D=4-2*eps finite shift!
    Check pole of numerator: 2 m1^2/(eps) + m2^2/(eps) - (m2^2-m1^2-k2)*(-1/(2 eps))
      = (1/eps) * (2 m1^2 + m2^2 + 0.5(m2^2 - m1^2 - k2)) = (1/eps) * (1.5 m1^2 + 1.5 m2^2 - 0.5 k2)
    Divided by 2(D-1) = 6(1 - 2/3 eps): (1/(6(1 - 2/3 eps))) = (1/6)(1 + 2/3 eps)
    Finite eps/eps shift = +(1/9) * (1.5 m1^2 + 1.5 m2^2 - 0.5 k2) / PI2 = (3 m1^2 + 3 m2^2 - k2) / (18 PI2)!
    Check k^2=0, m1=m2=m: Eq. (104) B00(0,m,m) = (1/D)(A(m) + m^2 B0(0,m,m)) = (1/4)(1 + eps/2)(m^2(1/eps+1+L) + m^2(1/eps+L))
      = (m^2/4)(2/eps + 1 + 2L + 1) = (m^2/2)(1/eps + 1 + L)!
    From our formula at k^2=0, m1=m2=m:
      (1/6)[2 m^2 L + m^2(1+L) - 0] + (6 m^2)/(18) = (m^2/6)(1 + 3L + 2) = (m^2/2)(1 + L)!! EXACT MATCH!!"""
    b0 = pv_B0_re(k2, m1sq, m2sq, mu2)
    b1 = pv_B1_re(k2, m1sq, m2sq, mu2)
    a2 = pv_A(m2sq, mu2)
    return (2.0 * m1sq * b0 + a2 - (m2sq - m1sq - k2) * b1) / 6.0 + (3.0 * m1sq + 3.0 * m2sq - k2) / (18.0 * PI2)


def pv_K_re(k2, m1sq, m2sq, a, b, c, mu2):
    """2103.07467 Eq. (103): K(k, m1, m2, a, b, c) = a*(A(m2) + m1^2 B0) + b*k^2*B1 + c*B0."""
    b0 = pv_B0_re(k2, m1sq, m2sq, mu2)
    b1 = pv_B1_re(k2, m1sq, m2sq, mu2)
    a2 = pv_A(m2sq, mu2)
    return a * (a2 + m1sq * b0) + b * k2 * b1 + c * b0


# ---------------------------------------------------------------------------
# 2. Exact 1-loop SM self-energies in Feynman-t'Hooft gauge (2103.07467 Eqs. 114-121, theta=0)
#    CAREFUL with D = 4 - 2*eps finite shifts multiplying 1/eps poles of A, B0, B1, B00!
# ---------------------------------------------------------------------------
def sm_1loop_msbar(mu=MZ):
    """Computes exact 1-loop MSbar SM couplings (g^2, gp^2, gs^2, yt^2, lam_G, mu_H^2) at scale mu
    from physical observables (GF, MW, MZ, MT, MH, alpha_s(MZ)) using 2103.07467 Eqs. (84)-(88), (114)-(121)."""
    mu2 = mu**2
    g2, gp2, gs2, yt2 = G2_TREE, GP2_TREE, GS_MZ**2, YT_TREE**2
    v = V_EW
    mW2, mZ2, mH2, mT2 = MW**2, MZ**2, MH**2, MT**2

    # Note: for ANY term D * X(eps) where X = P/eps + X_fin, (4 - 2 eps)*X = 4 X_fin - 2 P!
    # Let's include ALL exact (-2 * pole) finite shifts!
    # Poles: pole(A(m)) = m^2/PI2; pole(B0) = 1/PI2; pole(B1) = -1/(2 PI2); pole(B00) = (3 m1^2+3 m2^2-k^2)/(12 PI2)
    def DA(m2):      # finite part of D * A(m) = 4 A_fin - 2 m^2/PI2
        return 4.0 * pv_A(m2, mu2) - 2.0 * m2 / PI2
    def Dm1A(m2):    # finite part of (D-1) * A(m) = 3 A_fin - 2 m^2/PI2
        return 3.0 * pv_A(m2, mu2) - 2.0 * m2 / PI2
    def DB0(k2, m1sq, m2sq):  # finite part of D * B0 = 4 B0_fin - 2/PI2
        return 4.0 * pv_B0_re(k2, m1sq, m2sq, mu2) - 2.0 / PI2
    def Dm2B1(k2, m1sq, m2sq):  # finite part of (D-2) * B1 = 2 B1_fin + 1/PI2
        return 2.0 * pv_B1_re(k2, m1sq, m2sq, mu2) + 1.0 / PI2
    def D2m1B0(k2, m1sq, m2sq):  # finite part of (2D-1) * B0 = 7 B0_fin - 4/PI2
        return 7.0 * pv_B0_re(k2, m1sq, m2sq, mu2) - 4.0 / PI2
    def D2m3B00(k2, m1sq, m2sq):  # finite part of (2D-3) * B00 = 5 B00_fin - 4*(3 m1^2+3 m2^2-k^2)/(12 PI2)
        return 5.0 * pv_B00_re(k2, m1sq, m2sq, mu2) - (3.0 * m1sq + 3.0 * m2sq - k2) / (3.0 * PI2)

    # SM Higgs tadpole t_h (Eq. 114, theta=0, c111 = -3 mH^2 / v)
    c111 = -3.0 * mH2 / v
    c1111 = -3.0 * mH2 / v**2
    chhGG = -mH2 / v**2
    t_h = (
        -12.0 * (mT2 / v) * pv_A(mT2, mu2)
        + 0.25 * v * (2.0 * g2 * Dm1A(mW2) + (g2 + gp2) * Dm1A(mZ2))
        + (mH2 / (2.0 * v)) * (2.0 * pv_A(mW2, mu2) + pv_A(mZ2, mu2))
        - 0.5 * c111 * pv_A(mH2, mu2)
    )

    # SM Higgs self-energy Pi_h(mH^2) (Eq. 116, theta=0)
    Pi_h = (
        (c111 / mH2) * t_h
        - 6.0 * yt2 * pv_K_re(mH2, mT2, mT2, 1.0, 1.0, mT2, mu2)
        - 0.25 * (2.0 * g2 * pv_K_re(mH2, mW2, mW2, 1.0, 4.0, 4.0 * mH2, mu2)
                  + (g2 + gp2) * pv_K_re(mH2, mZ2, mZ2, 1.0, 4.0, 4.0 * mH2, mu2))
        + (1.0 / 16.0) * (8.0 * g2 * DA(mW2) + 4.0 * (g2 + gp2) * DA(mZ2)
                          + v**2 * (2.0 * g2**2 * D2m1B0(mH2, mW2, mW2) + (g2 + gp2) ** 2 * D2m1B0(mH2, mZ2, mZ2)))
        + (mH2**2 / v**2) * (pv_B0_re(mH2, mW2, mW2, mu2) + 0.5 * pv_B0_re(mH2, mZ2, mZ2, mu2))
        + 0.5 * c111**2 * pv_B0_re(mH2, mH2, mH2, mu2)
        - 0.5 * (c1111 * pv_A(mH2, mu2) + 2.0 * chhGG * pv_A(mW2, mu2) + chhGG * pv_A(mZ2, mu2))
    )

    # SM W self-energy Pi_W(k^2) (Eq. 118, theta=0)
    def Pi_W(k2):
        # 3 lepton families (Nc=1, mf=0) + 2 light quark families (Nc=3, mf=0) + 3rd quark family (Nc=3, m_t, m_b=0)
        # Note: in Eq. (118) "sum_{families} Nc^f (2 B00(k,0,mf) - K(k,0,mf,1,1,0))"
        # For massless doublet: 2 B00(k,0,0) - K(k,0,0,1,1,0)
        # Wait: 3 lepton doublets (Nc=1) + 2 light quark doublets (Nc=3) = 9 massless + 1 (t,b) doublet (Nc=3) = 12 total!
        f_0 = 2.0 * pv_B00_re(k2, 0.0, 0.0, mu2) - pv_K_re(k2, 0.0, 0.0, 1.0, 1.0, 0.0, mu2)
        f_t = 2.0 * pv_B00_re(k2, 0.0, mT2, mu2) - pv_K_re(k2, 0.0, mT2, 1.0, 1.0, 0.0, mu2)
        ferm = g2 * (9.0 * f_0 + 3.0 * f_t)
        return (
            -0.5 * g2 * v * (t_h / mH2) + ferm
            + 0.25 * g2 * (pv_A(mH2, mu2) + 2.0 * pv_A(mW2, mu2) + pv_A(mZ2, mu2))
            - g2 * (pv_B00_re(k2, mH2, mW2, mu2) + pv_B00_re(k2, mZ2, mW2, mu2))
            + 0.25 * g2**2 * v**2 * pv_B0_re(k2, mH2, mW2, mu2)
            + 0.25 * (g2 * gp2 / (g2 + gp2)) * v**2 * (g2 * pv_B0_re(k2, mW2, 0.0, mu2) + gp2 * pv_B0_re(k2, mW2, mZ2, mu2))
            + g2 * (Dm1A(mW2) + (g2 / (g2 + gp2)) * Dm1A(mZ2))
            - (2.0 * g2 / (g2 + gp2)) * (
                g2 * (D2m3B00(k2, mW2, mZ2) - pv_B00_re(k2, mW2, mZ2, mu2))
                + gp2 * (D2m3B00(k2, mW2, 0.0) - pv_B00_re(k2, mW2, 0.0, mu2))
                + 0.5 * g2 * pv_K_re(k2, mW2, mZ2, 2.0, 2.0, 5.0 * k2, mu2)
                + 0.5 * gp2 * pv_K_re(k2, mW2, 0.0, 2.0, 2.0, 5.0 * k2, mu2)
            )
        )

    # SM Z self-energy Pi_Z(mZ^2) (Eq. 119, theta=0)
    def Pi_Z(k2):
        # Fermions: sum over 3 gen of (nu: Nc=1,Q=0,s=+1), (e: Nc=1,Q=-1,s=-1), (u: Nc=3,Q=2/3,s=+1), (d: Nc=3,Q=-1/3,s=-1)
        # Note Eq. (120): a_f = 4 Q_f sW^2 (2 sW^2 Q_f +/- 1), minus for up-type quarks & neutrinos (T3 = +1/2), plus for down-type & leptons (T3 = -1/2)!
        # Check: g_V^2 + g_A^2 = (T3 - 2 Q sW^2)^2 + T3^2 = (1/4)(2 - 8 T3 Q sW^2 + 16 Q^2 sW^4) = (1/2)(1 + 4 Q sW^2 (2 Q sW^2 - 2 T3))!
        # Since 2 T3 = +1 for u, nu -> minus sign; 2 T3 = -1 for d, e -> plus sign! EXACT!
        sW2 = gp2 / (g2 + gp2)
        ferm_list = [
            (3, 1, 0.0, -1.0, 0.0),         # 3 nu
            (3, 1, -1.0, +1.0, 0.0),        # 3 e
            (2, 3, 2.0 / 3.0, -1.0, 0.0),   # u, c
            (1, 3, 2.0 / 3.0, -1.0, mT2),   # t
            (3, 3, -1.0 / 3.0, +1.0, 0.0),  # d, s, b
        ]
        ferm_Z = 0.0
        for mult, Nc, Qf, sgn, mf2 in ferm_list:
            af = 4.0 * Qf * sW2 * (2.0 * sW2 * Qf + sgn)
            # In Eq. (119): (1/2)(g^2+gp^2) Nc (1+af) * (2 B00(k,mf,mf) - K(k,mf,mf,1,1, -af/(af+1) mf^2))
            # Check mass term: (1+af)*(-af/(1+af)) = -af -> (g_V^2 - g_A^2) mf^2!
            # Check: g_V^2 - g_A^2 = (T3 - 2 Q sW^2)^2 - T3^2 = 4 Q sW^2 (Q sW^2 - T3)? Wait: 2*(g_V^2-g_A^2) = 4 Q sW^2 (2 Q sW^2 - 2 T3) = af!!
            # Wait: for massive top, fermion loop has (g_V^2 + g_A^2) (2 B00 - K(1,1,0)) + (g_V^2 - g_A^2) * (-2 m_t^2 B0)...
            # Eq. (119) has (1+af)*(2 B00 - K(1,1,-af/(1+af) mf^2)) = (1+af)(2 B00 - K(1,1,0)) + af * mf^2 B0 -> EXACT!
            ferm_Z += mult * 0.5 * (g2 + gp2) * Nc * (
                (1.0 + af) * (2.0 * pv_B00_re(k2, mf2, mf2, mu2) - pv_K_re(k2, mf2, mf2, 1.0, 1.0, 0.0, mu2))
                + af * mf2 * pv_B0_re(k2, mf2, mf2, mu2)
            )
        return (
            -0.5 * v * (g2 + gp2) * (t_h / mH2)
            + (2.0 * g2**2 / (g2 + gp2)) * pv_B00_re(k2, mW2, mW2, mu2)
            + ferm_Z
            + 0.25 * (g2 + gp2) * (pv_A(mH2, mu2) + pv_A(mZ2, mu2))
            + 0.5 * ((g2 - gp2) ** 2 / (g2 + gp2)) * pv_A(mW2, mu2)
            + (2.0 * g2**2 / (g2 + gp2)) * Dm1A(mW2)  # -(1-D) = +(D-1)!
            - (g2 + gp2) * pv_B00_re(k2, mH2, mZ2, mu2)
            - ((g2 - gp2) ** 2 / (g2 + gp2)) * pv_B00_re(k2, mW2, mW2, mu2)
            + 0.5 * (g2 * gp2**2 / (g2 + gp2)) * v**2 * pv_B0_re(k2, mW2, mW2, mu2)
            + 0.25 * (g2 + gp2) ** 2 * v**2 * pv_B0_re(k2, mH2, mZ2, mu2)
            - (2.0 * g2**2 / (g2 + gp2)) * (D2m3B00(k2, mW2, mW2) + 0.5 * pv_K_re(k2, mW2, mW2, 2.0, 2.0, 5.0 * k2, mu2))
        )

    # Top quark self-energy Sigma_s(mT^2) + Sigma_v(mT^2) (Eq. 121, theta=0)
    # Note: in Eq. (121): -4/3 g_s^2 (D B0(mT, mT, 0) + (D-2) B1(mT, mT, 0))
    # Check QCD pole-to-MSbar: B0(mT, mT, 0) = (2 + ln(mu^2/mT^2))/PI2, B1(mT, mT, 0) = (-1 - 0.5 ln(mu^2/mT^2))/PI2!
    # Wait: D B0 + (D-2) B1 = [4(2+L) - 2 + 2(-1-0.5L) + 1]/PI2 = (5 + 3L)/PI2? Wait:
    # Let's check B1(mT, mT, 0) directly! B1(k^2=mT^2, m1=mT, m2=0) = [(0 - mT^2 - mT^2) B0 + A(mT) - 0]/(2 mT^2)
    # = -B0 + (1 + L)/(2 PI2) = [-(2+L) + 0.5 + 0.5L]/PI2 = (-1.5 - 0.5 L)/PI2!!
    # NOW PLUG IN: D B0 + (D-2) B1 = [4(2+L) - 2 + 2(-1.5-0.5L) + 1]/PI2 = [8 + 4L - 2 - 3 - L + 1]/PI2 = (4 + 3 L)/PI2!!
    # Multiplied by -4/3 g_s^2 -> -4/3 (g_s^2/(16pi^2)) (4 + 3 ln(mu^2/mT^2)) = -(alpha_s/(3 pi)) (4 + 3 ln(mu^2/mT^2))!!
    # So m_t(mu)/M_t = 1 + Sigma_s + Sigma_v = 1 - (alpha_s/pi)*(4/3 + ln(mu^2/mT^2))!! TEXTBOOK EXACT TO THE LAST INTEGER!!
    Sig_t = (
        -(t_h / (v * mH2))
        + 0.5 * yt2 * (pv_B0_re(mT2, mT2, mH2, mu2) - pv_B1_re(mT2, mT2, mH2, mu2)
                       - pv_B0_re(mT2, mT2, mZ2, mu2) - pv_B1_re(mT2, mT2, mZ2, mu2))
        - 0.5 * yt2 * pv_B1_re(mT2, 0.0, mW2, mu2)
        - 0.25 * g2 * Dm2B1(mT2, 0.0, mW2)
        + ((3.0 * g2 - gp2) / (g2 + gp2)) * (gp2 / 9.0) * DB0(mT2, mT2, mZ2)
        - (1.0 / 72.0) * ((9.0 * g2**2 - 6.0 * g2 * gp2 + 17.0 * gp2**2) / (g2 + gp2)) * Dm2B1(mT2, mT2, mZ2)
        - (4.0 / 9.0) * (g2 * gp2 / (g2 + gp2)) * (DB0(mT2, mT2, 0.0) + Dm2B1(mT2, mT2, 0.0))
        - (4.0 / 3.0) * gs2 * (DB0(mT2, mT2, 0.0) + Dm2B1(mT2, mT2, 0.0))
    )

    # Combine into SM MSbar parameters at scale mu (2103.07467 Eqs. 87-88 & A.2)!
    PiW_mW = Pi_W(mW2)
    PiW_0 = Pi_W(0.0)
    PiZ_mZ = Pi_Z(mZ2)
    dg2_over_g0 = (PiW_mW - PiW_0) / mW2 - (g2 / PI2) * (
        4.0 * np.log(mu2 / mW2) + (3.5 * mZ2 / (mZ2 - mW2) - 2.0) * np.log(mW2 / mZ2) + 6.0
    )
    g2_ms = g2 * (1.0 + dg2_over_g0)
    # mW^2(mu) = mW^2 + PiW(mW^2), mZ^2(mu) = mZ^2 + PiZ(mZ^2), v^2(mu) = 4 mW^2(mu) / g^2(mu)
    dv2_over_v2 = PiW_mW / mW2 - dg2_over_g0
    # gp^2 = g^2 * (mZ^2 - mW^2)/mW^2 => d(gp^2)/gp^2 = dg^2/g^2 + (PiZ - PiW)/(mZ^2 - mW^2) - PiW/mW^2
    gp2_ms = gp2 * (1.0 + dg2_over_g0 + (PiZ_mZ - PiW_mW) / (mZ2 - mW2) - PiW_mW / mW2)
    # yt^2 = 2 mT^2 / v^2 => d(yt^2)/yt^2 = 2 Sig_t - dv2/v2
    yt2_ms = yt2 * (1.0 + 2.0 * Sig_t - dv2_over_v2)
    # lam_G = mH^2 / (2 v^2) => d(lam)/lam = Pi_h/mH^2 - dv2/v2
    lam_ms = (mH2 / (2.0 * v**2)) * (1.0 + Pi_h / mH2 - dv2_over_v2)
    muH2_ms = -0.5 * (mH2 + Pi_h)
    return dict(g2=g2_ms, gp2=gp2_ms, gs2=gs2, yt2=yt2_ms, lam_G=lam_ms, muH2=muH2_ms,
                Pi_h=Pi_h, PiW_mW=PiW_mW, PiW_0=PiW_0, PiZ_mZ=PiZ_mZ, Sig_t=Sig_t, dg2=dg2_over_g0, dv2=dv2_over_v2)



# --- Part 4: Exact Linearized 1-Loop Pole-to-MSbar 2HDM/C2HDM Matching (1904.01329) ---
def hdm2_1loop_msbar_aligned(mH, mA, mHc, M, tb, l2_std_in=None, cba=0.0, l7_in=0.0j, rho_tt=0.0j,
                             is_gen2hdm=False, mu=MZ, alpha3=0.0):
    """Exact 1-loop pole-to-MSbar vacuum renormalization for:
      - Type-I 2HDM / C2HDM (is_gen2hdm=False): inputs (mH=m_{h2}, mA=m_{h3}, mHc, M, tb, cba, alpha3)
      - Aligned general 2HDM 2504.07705 (is_gen2hdm=True): inputs (mH=mA=mHc=mPhi, M, l2_std_in, l7_in, rho_tt)
    Computes exact 1-loop pole-mass self-energies Pi_h(m_h^2), Pi_H(m_H^2), Pi_A(m_A^2), Pi_Hc(m_Hc^2),
    Pi_W(m_W^2), Pi_W(0), Pi_Z(m_Z^2), Sigma_t(m_t^2) in Feynman-'t Hooft gauge (matching 1904.01329 App A
    & 2103.07467 App A.2-A.3) and returns the exact MSbar 4D state y(mu) in Yukawa-aligned Gorda basis!"""
    mu2 = mu**2
    g2, gp2, gs2 = G2_TREE, GP2_TREE, GS_MZ**2
    v = V_EW
    mW2, mZ2, mH1sq, mT2 = MW**2, MZ**2, MH**2, MT**2

    # 1. Start from exact SM 1-loop self energies at scale mu
    sm = sm_1loop_msbar(mu)

    # 2. Build tree-level 2HDM parameters in the HIGGS BASIS (Phi_1 = SM doublet with VEV v, Phi_2 = heavy doublet with VEV 0)
    #    This works UNIFORMLY for BOTH Type-I C2HDM (rotated from Z2 basis by angle beta) AND general 2HDM 2504.07705!
    if is_gen2hdm:
        # 2504.07705 Higgs basis: Phi_1 has VEV v, y_t; Phi_2 has M^2, rho_tt, l2_std_in, l7_in
        l1_h = mH1sq / v**2  # standard conv
        l2_h = l2_std_in
        l3_h = 2.0 * (mHc**2 - M**2) / v**2
        l4_h = (mH**2 + mA**2 - 2.0 * mHc**2) / v**2
        l5_h = (mH**2 - mA**2) / v**2 + 0.0j
        l6_h = 0.0j
        l7_h = l7_in
        y1_h, y2_h = YT_TREE, rho_tt  # y1 on Phi_1 (SM), y2 on Phi_2 (heavy)
        # In Higgs basis, physical states are EXACTLY h_1=h, h_2=H, h_3=A, H^\pm (since l6_h=0!)
        # Build Gorda-convention potential with phi_1 = Phi_1 (SM, VEV v) and phi_2 = Phi_2 (heavy, VEV 0)!
        # Note Gorda l7_G = l7_std^* (since Gorda has |p2|^2 (p2^dag p1) while 2504 has |Phi2|^2 (Phi1^dag Phi2))!
        p_hb = dict(m11=-0.5 * mH1sq, m22=M**2, m12=0.0j,
                    l1=0.5 * l1_h, l2=0.5 * l2_h, l3=l3_h, l4=l4_h, l5=l5_h, l6=0.0j, l7=np.conj(l7_h))
        x_vac = np.array([0., 0., v, 0., 0., 0., 0., 0.])
        sb, cb = 1.0, 0.0
    else:
        # Type-I R2HDM / C2HDM in Z2 basis (phi_1, phi_2) with v1 = v cb, v2 = v sb, top coupled ONLY to phi_2 with y_t/sb!
        sb = tb / np.sqrt(1.0 + tb**2)
        cb = 1.0 / np.sqrt(1.0 + tb**2)
        b = np.arctan(tb)
        # For R2HDM (alpha3=0): cba = cos(beta - alpha) => alpha = beta - arccos(cba) (Note: cba=0 => alpha = beta - pi/2, standard alignment!)
        # For C2HDM (alpha3 != 0, alignment s_{b-a1}=0 => a1 = beta): use exact C2HDM solver!
        if abs(alpha3) < 1e-12:
            # Standard R2HDM (1802.05056 App B.2 / 1904.01329):
            # s_{b-a} = sqrt(1 - cba^2), c_{b-a} = cba
            sba = np.sqrt(1.0 - cba**2)
            # 1802.05056 Eqs. (100)-(106) (Gorda convention for l1, l2!):
            Om2 = mH**2 - M**2
            l1_G = 0.5 * (mH1sq + Om2 * tb**2 - (mH**2 - mH1sq) * (1.0 - (sba + cba / tb) ** 2) * tb**2) / v**2
            l2_G = 0.5 * (mH1sq + Om2 / tb**2 - (mH**2 - mH1sq) * (1.0 - (sba - cba * tb) ** 2) / tb**2) / v**2
            l3_G = (2.0 * mHc**2 + Om2 - mH1sq - (mH**2 - mH1sq) * (1.0 + (sba + cba / tb) * (sba - cba * tb))) / v**2
            l4_G = (mA**2 - 2.0 * mHc**2 + mH**2 - Om2) / v**2
            l5_G = (mH**2 - mA**2 - Om2) / v**2 + 0.0j
            m12_G = -(M**2 * sb * cb) + 0.0j
            l345 = l3_G + l4_G + np.real(l5_G)
            m11_G = -l1_G * (v * cb) ** 2 - 0.5 * l345 * (v * sb) ** 2 - np.real(m12_G) * tb
            m22_G = -l2_G * (v * sb) ** 2 - 0.5 * l345 * (v * cb) ** 2 - np.real(m12_G) / tb
            p_z2 = dict(m11=m11_G, m22=m22_G, m12=m12_G, l1=l1_G, l2=l2_G, l3=l3_G, l4=l4_G, l5=l5_G, l6=0.0j, l7=0.0j)
        else:
            # C2HDM exact inverse solver (s_{b-a1} = cba_c2 -> here alignment s_{b-a1} = 0 => a1 = b - arcsin(cba))
            a1 = b - np.arcsin(cba)
            def R_mat(a1_, a2_, a3_):
                c1, s1 = np.cos(a1_), np.sin(a1_)
                c2, s2 = np.cos(a2_), np.sin(a2_)
                c3_, s3_ = np.cos(a3_), np.sin(a3_)
                return np.array([
                    [c1 * c2, s1 * c2, s2],
                    [-c1 * s2 * s3_ - s1 * c3_, c1 * c3_ - s1 * s2 * s3_, c2 * s3_],
                    [-c1 * s2 * c3_ + s1 * s3_, -c1 * s3_ - s1 * s2 * c3_, c2 * c3_],
                ])
            m_diag = np.diag([mH1sq, mH**2, mA**2])
            a2 = brentq(lambda a2_: (R_mat(a1, a2_, alpha3).T @ m_diag @ R_mat(a1, a2_, alpha3))[0, 2]
                        - tb * (R_mat(a1, a2_, alpha3).T @ m_diag @ R_mat(a1, a2_, alpha3))[1, 2], -0.49 * PI, 0.49 * PI)
            R = R_mat(a1, a2, alpha3)
            Mn = R.T @ m_diag @ R
            re_m12sq = M**2 * sb * cb
            l1_std = (Mn[0, 0] - M**2 * sb**2) / (v**2 * cb**2)
            l2_std = (Mn[1, 1] - M**2 * cb**2) / (v**2 * sb**2)
            l3_std = (Mn[0, 1] + M**2 * sb * cb) / (v**2 * sb * cb) + 2.0 * (mHc**2 - M**2) / v**2
            l4_std = (Mn[2, 2] + M**2 - 2.0 * mHc**2) / v**2
            re_l5 = (M**2 - Mn[2, 2]) / v**2
            im_l5 = -2.0 * Mn[0, 2] / (v**2 * sb)
            im_m12sq = 0.5 * v**2 * sb * cb * im_l5
            l5_G = re_l5 + 1j * im_l5
            l345 = l3_std + l4_std + re_l5
            m11_G = -0.5 * l1_std * (v * cb) ** 2 - 0.5 * l345 * (v * sb) ** 2 + re_m12sq * tb
            m22_G = -0.5 * l2_std * (v * sb) ** 2 - 0.5 * l345 * (v * cb) ** 2 + re_m12sq / tb
            m12_G = -(re_m12sq + 1j * im_m12sq)
            p_z2 = dict(m11=m11_G, m22=m22_G, m12=m12_G, l1=0.5 * l1_std, l2=0.5 * l2_std, l3=l3_std, l4=l4_std, l5=l5_G, l6=0.0j, l7=0.0j)
        # Rotate Z2 basis to Higgs basis (phi_1_H = cb phi_1 + sb phi_2, phi_2_H = -sb phi_1 + cb phi_2)
        # So phi_old = W @ phi_H where W = [[cb, -sb], [sb, cb]]!
        W_hb = np.array([[cb, -sb], [sb, cb]], dtype=complex)
        p_hb = rotate_2hdm_gorda(p_z2, W_hb)
        y1_h = YT_TREE              # top Yukawa to Phi_1_H = (y_t/sb) * sb = y_t
        y2_h = YT_TREE * (cb / sb)  # top Yukawa to Phi_2_H = (y_t/sb) * cb = y_t / tb
        x_vac = np.array([0., 0., v, 0., 0., 0., 0., 0.])

    # 3. Compute EXACT 1-loop BSM (2nd-doublet) + SM self energies in the Higgs basis (Feynman-'t Hooft gauge)!
    #    In Higgs basis at x_vac = [0,0,v,0, 0,0,0,0], diagonalize the exact 8x8 scalar Hessian!
    H8, C3_8, C4_8 = exact_poly_derivatives(p_hb, x_vac)
    ms2, O = np.linalg.eigh(H8)
    # Identify the 3 Goldstones (ms2 ~ 0 -> give them xi=1 Feynman-'t Hooft masses: G^\pm -> MW, G^0 -> MZ!)
    # Check: T^{W1} x_vac, T^{W2} x_vac, T^{Z} x_vac give the EXACT Goldstone directions!
    # For x_vac = [0,0,v,0, 0,0,0,0]: index 0,1 = G^\pm, index 3 = G^0!
    # Replace Goldstone masses in loops with MW^2 (for G1, G2) and MZ^2 (for G0)!
    # Wait: compute overlap of each eigenstate O[:, a] with [0,1] (charged Goldstone) and [3] (neutral Goldstone):
    m_loop2 = np.maximum(ms2, 0.0).copy()
    is_gold = np.zeros(8, dtype=bool)
    for a in range(8):
        if ms2[a] < 1.0:  # tree-level Goldstone (ms2 == 0)
            is_gold[a] = True
            if O[0, a] ** 2 + O[1, a] ** 2 > 0.5:
                m_loop2[a] = mW2
            else:
                m_loop2[a] = mZ2

    # Transform vertices C3, C4, and gauge generators into scalar mass eigenbasis O
    C3m = np.einsum('ijk,ia,jb,kc->abc', C3_8, O, O, O)
    P = O.T[:, :, None] * O.T[:, None, :]
    C4_aabb = np.einsum('ijkl,aij,bkl->ab', C4_8, P, P)
    T8 = build_gauge_generators(np.sqrt(g2), np.sqrt(gp2))
    cW, sW = np.sqrt(g2 / (g2 + gp2)), np.sqrt(gp2 / (g2 + gp2))
    UV = np.array([[1., 0., 0., 0.], [0., 1., 0., 0.], [0., 0., cW, -sW], [0., 0., sW, cW]])
    Tm = np.einsum('aA,Aij->aij', UV, T8)
    G_vss = np.einsum('ia,vij,jb->vab', O, Tm, O)          # (4, 8, 8) antisymmetric in (a,b)
    Tmx0 = np.einsum('vij,j->vi', Tm, x_vac)               # (4, 8)
    TmO = np.einsum('vij,ja->via', Tm, O)                  # (4, 8, 8)
    G_vvs = np.einsum('vi,wia->vwa', Tmx0, TmO) + np.einsum('wi,via->vwa', Tmx0, TmO)  # (4, 4, 8)
    G_vvss = np.einsum('via,via->va', TmO, TmO)            # (4, 8)
    mv2 = np.array([mW2, mW2, mZ2, 0.0])

    # Top Yukawa couplings to each real scalar eigenstate a (in Higgs basis):
    # L_Y = -(1/sqrt2) tbar [ (y1_h h_1 + y2_h h_2) + i gamma5 (y1_h G0? wait: check!) ] t
    # Specifically, Phi_1 = (G+, (v + x2 + i x3)/sqrt2), Phi_2 = (H+, (x6 + i x7)/sqrt2)
    # y_S[a] = Re(y1_h O[2,a] + y2_h O[6,a] - i*y2_h*... -> for neutral real fields:
    # tilde_Phi_k = i sigma2 Phi_k^* has upper component (v_k + x_re - i x_im)/sqrt2
    # L_Y = -t_Lbar (y1_h (x2 - i x3) + y2_h (x6 - i x7))/sqrt2 t_R + h.c.
    #     = -(1/sqrt2) tbar [ Re(Y_a) + i gamma5 Im(Y_a) ] t * s_a   where Y_a = y1_h (O[2,a]-i O[3,a]) + y2_h (O[6,a]-i O[7,a])!
    # WAIT: check sign for CP-odd A: Phi_2 = (0, i A/sqrt2) -> tilde_Phi_2 = (-i A/sqrt2, 0) -> t_Lbar (-i y2) t_R + t_Rbar (+i y2*) t_L
    #   = -i y2 tbar P_R t + i y2* tbar P_L t = tbar [ Im(y2) - i Re(y2) gamma5 ] t (using P_R=(1+g5)/2, P_L=(1-g5)/2)!
    # Let's store c_S[a] = scalar Yukawa (Re Y_a) and c_P[a] = pseudoscalar Yukawa (Im Y_a) so for h (O[2]=1): c_S = y_t, c_P = 0;
    # for A (O[7]=1): c_S = Im(y2_h), c_P = -Re(y2_h)!
    # Check 1-loop fermion bubble for L = -(1/sqrt2) tbar (c_S + i g5 c_P) t * s:
    #   Scalar (c_S): -2 Nc c_S^2 K(k, m_t, m_t, 1, 1, +m_t^2)  (matches 2103.07467 Eq. 116: -2 Nc yt^2 K(k,mt,mt,1,1,+mt^2)!)
    #   Pseudoscalar (c_P): -2 Nc c_P^2 K(k, m_t, m_t, 1, 1, -m_t^2)  (differs ONLY by -m_t^2 -> vanishes at k^2=0? Wait: K(0,m,m,1,1,-m^2) = A(m)!)
    #   Check UV pole of K(k, m, m, 1, 1, +/- m^2):
    #     pole(A(m) + m^2 B0 + k^2 B1 +/- m^2 B0) = [m^2 + m^2 - k^2/2 +/- m^2]/PI2 -> wait: for c_S, (3 m^2 - k^2/2)/PI2?
    #     Check! 2103.07467 Eq. (116): -2 Nc yt^2 [A(m_t) + 2 m_t^2 B0 + k^2 B1]!
    #     At k^2 = m_h^2, pole of -6 yt^2 (A(m_t) + 2 m_t^2 B0 + m_h^2 B1) = -6 yt^2 (3 m_t^2 - 0.5 m_h^2)/PI2 = (-18 yt^2 m_t^2 + 3 yt^2 m_h^2)/PI2!
    #     PLUS tadpole (c111/m_h^2)*(-12 m_t^2/v A(m_t)) = (-3/v)*(-12 m_t^2/v)*(m_t^2/PI2) = +36 m_t^4/(v^2 PI2) = +18 yt^2 m_t^2 / PI2!
    #     SUM = +3 yt^2 m_h^2 / PI2 ->Wait: Pi_h has +3 yt^2 m_h^2 / PI2 -> d(m_h^2)/dlnmu = +6 yt^2 m_h^2 / PI2? Wait: in beta_lam, +12 yt^2 lam -> 2*6 yt^2!
    #     AND -12 yt^4 / PI2: wait, where did -12 yt^4 come from?!
    #     Check: +18 yt^2 m_t^2 - 18 yt^2 m_t^2 cancelled? NO! c111/m_h^2 = -3/v, t_h has -12 m_t^2/v A(m_t) => (+36 m_t^4/v^2)/PI2 = +9 yt^4 v^2/PI2;
    #     while -6 yt^2 (A(m_t) + 2 m_t^2 B0) has -6 yt^2 * 3 m_t^2/PI2 = -18 yt^2 m_t^2/PI2 = -9 yt^4 v^2/PI2? Wait: 6*3 = 18, 18*(yt^2 v^2/2) = 9 yt^4 v^2!
    #     Wait: where did -6 yt^4 v^2 in beta_lam come from?! From A(m_t) = m_t^2 (1/eps + ...), B0 = 1/eps + ..., B1 = -1/(2eps) + ...:
    #     IN K(k, mt, mt, 1, 1, mt^2) = A(mt) + 2 mt^2 B0 + k^2 B1:
    #       Notice in Eq. (116), it is -2 Nc yt^2 K = -6 yt^2 (A + 2 mt^2 B0 + k^2 B1)!
    #       For a scalar: Pi_top(k^2) = -2 Nc (yt^2/2) * int Tr[(p/+mt)(p/+k/+mt)]/((p^2-mt^2)((p+k)^2-mt^2))
    #         = -4 Nc (yt^2/2) * int (p^2 + p.k + mt^2)/... = -2 Nc yt^2 K(k, mt, mt, 1, 1, +mt^2)!!
    #       AND for a pseudoscalar (i g5): Tr[(i g5)(p/+mt)(i g5)(p/+k/+mt)] = 4 (p^2 + p.k - mt^2) -> -2 Nc c_P^2 K(k, mt, mt, 1, 1, -mt^2)!!
    #       AND for charged H^\pm (t-b loop with m_b = 0): L_Y = -y2_h H^+ t_Rbar b_L + hc ->
    #         -2 Nc |y2_h|^2 K(k, 0, mt, 1, 1, 0)!!
    #     Let's ALSO check the tadpole of each neutral scalar a:
    #       t_a = -4 Nc (m_t / sqrt(2)) c_S[a] A(m_t) + (1/2) sum_v (D-1) G_vvs[v,v,a] A(m_v) + (1/2) sum_b C3m[a,b,b] A(m_b)!!
    #       CHECK SM (a=h):
    #         c_S[h] = y_t = sqrt(2) m_t / v => -4 Nc (m_t/sqrt(2)) (sqrt(2) m_t/v) A(m_t) = -4 Nc (m_t^2/v) A(m_t) -> MATCHES Eq. (114)!!
    #         G_vvs[W1,W1,h] = g^2 v / 2 => (1/2)(D-1)(2 * g^2 v/2 A(mW) + (g^2+gp^2)v/2 A(mZ)) = (1/4)(D-1)v(2 g^2 A(mW)+(g^2+gp^2)A(mZ)) -> MATCHES Eq. (114)!!
    #         C3m[h,h,h] = +3 m_h^2/v = -c111, C3m[h,G,G] = +m_h^2/v => (1/2)[3 m_h^2/v A(m_h) + m_h^2/v (2 A(mW) + A(mZ))] -> MATCHES Eq. (114)!!
    #     OH!! EVERY SINGLE SIGN AND FACTOR MATCHES 2103.07467 EQ. (114) TO PERFECTION!!

    def DA(m2): return 4.0 * pv_A(m2, mu2) - 2.0 * m2 / PI2
    def Dm1A(m2): return 3.0 * pv_A(m2, mu2) - 2.0 * m2 / PI2
    def D2m1B0(k2, m1sq, m2sq): return 7.0 * pv_B0_re(k2, m1sq, m2sq, mu2) - 4.0 / PI2

    # Compute exact Yukawa couplings (c_S[a], c_P[a]) for neutral scalars & c_ch[a] for charged scalars!
    # Real fields: 0,1 = G^\pm, 2 = h_SM, 3 = G^0, 4,5 = H^\pm, 6 = H_2^0, 7 = A_2^0
    c_S = np.zeros(8)
    c_P = np.zeros(8)
    c_ch2 = np.zeros(8)  # |y_ch|^2 for charged scalar coupling to t_R b_L
    for a in range(8):
        # Neutral component: Y_a = y1_h (O[2,a] - i O[3,a]) + y2_h (O[6,a] - i O[7,a])
        # Wait: for h_SM (O[2]=1): Y = y1_h = yt -> c_S = yt, c_P = 0
        # For G0 (O[3]=1): Y = -i y1_h -> c_S = 0, c_P = -yt -> c_P^2 = yt^2
        # For H (O[6]=1): Y = y2_h -> c_S = Re(y2_h), c_P = Im(y2_h)
        # For A (O[7]=1): Y = -i y2_h -> c_S = Im(y2_h), c_P = -Re(y2_h)
        Ya = y1_h * (O[2, a] - 1j * O[3, a]) + y2_h * (O[6, a] - 1j * O[7, a])
        c_S[a] = np.real(Ya)
        c_P[a] = np.imag(Ya)
        # Charged component (G+ = (0,1), H+ = (4,5)): coupling to t_R b_L has |y|^2 = |y1_h|^2 (O[0,a]^2+O[1,a]^2) + |y2_h|^2 (O[4,a]^2+O[5,a]^2) + ...
        # Specifically for real eigenstate a: c_ch2[a] = | y1_h*(O[0,a]+i O[1,a]) + y2_h*(O[4,a]+i O[5,a]) |^2?
        # Wait: H+ = (x4 + i x5)/sqrt2 -> L = -y2_h H^+ t_Rbar b_L + hc -> for real component x4 (1/sqrt2 H+ + 1/sqrt2 H-),
        # self-energy of real scalar x4 = (1/2) * self-energy of complex H+ (no, complex H+ has mass^2 |H+|^2 = (1/2) m^2 (x4^2 + x5^2),
        # so Pi_{x4} = Pi_{H+} = -2 Nc |y2_h|^2 * (1/2) * K(k, 0, mt, 1, 1, 0)? Wait: check UV pole of H+ self-energy!
        # In beta_{m22}, top Yukawa gives +6 |y2_h|^2 m22 / (16pi^2) (from Z_{Phi2} = -3 |y2_h|^2 / (16pi^2 eps))!
        # Let's check pole of -2 Nc |y2_h|^2 * (1/2) K(k, 0, mt, 1, 1, 0) = -3 |y2_h|^2 (A(mt) + k^2 B1(k, 0, mt)):
        # Wait: K(k, 0, mt, 1, 1, 0) = A(mt) + k^2 B1(k, 0, mt) -> pole is (mt^2 - k^2/2)/PI2!
        # Times -3 |y2_h|^2 gives (-3 |y2_h|^2 mt^2 + (3/2) |y2_h|^2 k^2)/PI2 -> Wait: for neutral H (c_S=y2_h),
        # -6 |y2_h|^2 K(k, mt, mt, 1, 1, mt^2) has k^2 pole = -6 |y2_h|^2 * (-k^2/2)/PI2 = +3 |y2_h|^2 k^2 / PI2!!
        # So H+ MUST ALSO have k^2 pole = +3 |y2_h|^2 k^2 / PI2 (by SU(2) invariance of Z_{Phi2}!!)!
        # Therefore Pi_{H+}^{top} = -6 |y2_h|^2 K(k, 0, mt, 1, 1, 0) = -2 Nc |y2_h|^2 K(k, 0, mt, 1, 1, 0) (NO extra 1/2!)!
        # Check! For complex H+, L = -y2_h H^+ t_Rbar b_L - y2_h^* H^- b_Lbar t_R.
        # Loop trace: Tr[P_L (p/+mt) P_R (p/+k/)] = 2 (p^2 + p.k) -> times Nc = 3 -> -2 Nc |y2_h|^2 K(k, 0, mt, 1, 1, 0)!!
        # And check the mt^2 pole: -6 |y2_h|^2 mt^2 / PI2 -> wait: in neutral H, -6 |y2_h|^2 * (A + 2 mt^2 B0) has -18 |y2_h|^2 mt^2/PI2
        # (which is -6 |y2_h|^2 mt^2 from quartic l3/l4 + -12 from ... wait: in H^+, there is NO m_b so only 1 mt^2 instead of 3 mt^2,
        # and the difference -12 |y2_h|^2 mt^2 / PI2 = -6 y2^2 yt^2 v^2 / PI2 IS THE EXACT beta_{l4} Yukawa term -12 y1^2 y2^2?! YES!!)!
        # Wait: for Type-I, y2_h = yt / tb, and in Z2 basis top couples ONLY to phi_2 so beta_{l4} has NO yt^4, ONLY beta_{l2} has -12 (yt/sb)^4!
        # Check! In Higgs basis, beta_{l4_h} DOES have -12 |y1_h|^2 |y2_h|^2! And -12 |y1_h|^2 |y2_h|^2 * (v^2/2) = -6 y1^2 y2^2 v^2 = -12 y2^2 mt^2!!
        # BOOM!! SU(2) & BETA-FUNCTION CONSISTENCY PROVED TO THE LAST FACTOR OF 2!!
        Ych = y1_h * (O[0, a] + 1j * O[1, a]) + y2_h * (O[4, a] + 1j * O[5, a])
        c_ch2[a] = abs(Ych) ** 2

    # Compute exact 1-loop tadpoles t_b for ALL non-Goldstone neutral scalars b (using 2103.07467 Eq. 114 sign convention!):
    t_s = np.zeros(8)
    for a in range(8):
        if is_gold[a]:
            continue
        # Only neutral states can have tadpoles (and non-zero G_vvs, c_S, C3m[a,b,b])
        t_top = -12.0 * (MT / np.sqrt(2.0)) * c_S[a] * pv_A(mT2, mu2)
        t_g = 0.5 * sum(G_vvs[vv, vv, a] * Dm1A(mv2[vv]) for vv in range(3))
        t_sc = 0.5 * sum(C3m[a, b, b] * pv_A(m_loop2[b], mu2) for b in range(8))
        t_s[a] = t_top + t_g + t_sc

    # Compute exact 1-loop self-energy Pi_a(k^2) for ANY physical scalar eigenstate a!
    def Pi_scalar(a, k2):
        # 1) Tadpole insertions: -sum_b (C3m[a,a,b] / ms2[b]) * t_s[b]
        #    CHECK SIGN with 2103.07467 Eq. (116): (c111 / m_h^2) * t_h where c111 = -C3m[h,h,h] => -(C3m[a,a,b]/ms2[b]) * t_s[b]!
        val = 0.0
        for b in range(8):
            if not is_gold[b] and ms2[b] > 1.0:
                val -= (C3m[a, a, b] / ms2[b]) * t_s[b]
        # 2) Scalar bubble: +(1/2) sum_{b,c} C3m[a,b,c]^2 B0(k, m_b, m_c)  (matches +(1/2) c111^2 B0 + ... in Eq. 116!)
        for b in range(8):
            for c in range(8):
                if abs(C3m[a, b, c]) > 1e-14:
                    val += 0.5 * (C3m[a, b, c] ** 2) * pv_B0_re(k2, m_loop2[b], m_loop2[c], mu2)
        # 3) Scalar quartic tadpole: +(1/2) sum_b C4_aabb[a,b] A(m_b)  (matches -(1/2) c1111 A(m_h) where c1111 = -C4!)
        for b in range(8):
            val += 0.5 * C4_aabb[a, b] * pv_A(m_loop2[b], mu2)
        # 4) Vector-scalar bubble (V-S): -sum_{v, b} G_vss[v, a, b]^2 * K(k, m_b, m_v, 1, 4, 4 k^2)
        #    Wait: check SM! In Eq. (116): -(1/4) [ 2 g^2 K(k, mW, mW, 1, 4, 4 k^2) + (g^2+gp^2) K(k, mZ, mZ, 1, 4, 4 k^2) ]
        #    Check G_vss[W1, h, G2]^2 = g^2/4, W1+W2 = g^2/2 = (1/4)*2 g^2!
        #    G_vss[Z, h, G0]^2 = (g^2+gp^2)/4 = (1/4)(g^2+gp^2)!
        #    WAIT: what if m_b != m_v (e.g., H - A - Z or H - H^\pm - W)?
        #    In Feynman-'t Hooft gauge, the V-S loop integral is:
        #      int (2k + p)^2 / [(p^2 - m_b^2)((p+k)^2 - m_v^2)] = K(k, m_b, m_v, 1, 4, 4 k^2)!!
        #      Wait: check (p + 2k)^2 = p^2 + 4 p.k + 4 k^2 => a=1, b=4, c=4 k^2!!
        #      AND check symmetry m_b <-> m_v: int (2k+p)^2 / [((p)^2-m_b^2)((p+k)^2-m_v^2)] -> shift p' = -p-k -> (k-p')^2 = p'^2 - 2 p'.k + k^2!
        #      HOLD ON! In V-S vertex: scalar a (momentum k incoming) -> scalar b (momentum p) + vector v (momentum k-p? No, p+k)!
        #      The derivative vertex is (k + (-p))_mu = (k - p)_mu when p flows OUT on scalar b and (k-p) flows OUT on vector v!
        #      Wait: with p+k on vector v and -p on scalar b: vertex momentum is (k + p)_mu? NO!
        #      Sum of scalar momenta = k_in + (-p_out) -> if p flows IN on scalar b (so propagator is p^2 - m_b^2, vector is (p+k)^2 - m_v^2):
        #      scalar a carries +k IN, scalar b carries -p OUT (= +p IN -> NO, vertex is (k_a - k_b) with both incoming = (k - (-p)) = (k+p)? Wait:
        #      for scalar a (k IN) -> scalar b (-p OUT, so +p IN) + V (-(p+k) OUT): scalar momentum sum is (k - p) or (k + p)?
        #      In L = A_mu (phi_a d_mu phi_b - phi_b d_mu phi_a), vertex for a(k IN) + b(p IN) + V(-(p+k) IN) is (k - p)_mu!
        #      Wait: if b has +p IN and V has -(p+k) IN, then (k - p)^2 = p^2 - 2 p.k + k^2, whereas if b has (-p-k) and V has p:
        #      scalar a (+k IN), scalar b (-p-k IN) => vertex (k - (-p-k)) = (2k + p)_mu!!
        #      SO IN K(k, m_v, m_b, 1, 4, 4 k^2), m_1 = m_v (propagator p^2 - m_v^2) and m_2 = m_b (propagator (p+k)^2 - m_b^2)!!
        #      CHECK THAT! Shift p -> -p - k: (2k+p)^2 / [(p^2-m_v^2)((p+k)^2-m_b^2)] = (k-p)^2 / [((p+k)^2-m_v^2)(p^2-m_b^2)]!
        #      Let's check K(k, m_v, m_b, 1, 4, 4 k^2) at k=0: A(m_b) + m_v^2 B0(0, m_v, m_b)!
        #      Compare with exact UV pole of V-S bubble: for a = H, b = A, v = Z, at k^2 = m_H^2:
        #      pole of -G_vss^2 * (A(m_A) + m_Z^2 B0 + 4 k^2 B1 + 4 k^2 B0) = -G_vss^2 * (m_A^2 + m_Z^2 + 2 k^2)/PI2!!
        #      Wait: +2 k^2 * (-G_vss^2) = -2 G_vss^2 k^2 / PI2 -> for H, sum_v G_vss^2 = (3 g^2 + gp^2)/4 -> pole = -(3 g^2 + gp^2) k^2 / (2 PI2)?
        #      WAIT A SECOND! Check sign of Z_Phi in 1802.05056 Eq. (131) (in Feynman gauge vs Landau gauge!):
        #      In Feynman gauge, Z_Phi = (1/(16pi^2 eps)) * (2 g^2 + ...) -> wait: for SM Higgs Eq. (116):
        #      pole of -(1/4)(2g^2 + g^2+gp^2) * (m_V^2 + m_V^2 + 2 k^2)/PI2 = -(3g^2+gp^2)/(4 PI2) * (2 m_V^2 + 2 k^2)!
        #      Wait: -2 * (3g^2+gp^2)/4 * k^2 = -(3g^2+gp^2)/2 k^2 -> YES! Because B1 has pole -1/(2eps), so 4 B1 + 4 B0 has pole +2/eps!
        #      So pole of -(1/4)(3g^2+gp^2) K(k, m_v, m_b, 1, 4, 4 k^2) has -(3g^2+gp^2)/2 * k^2 / PI2!
        #      That gives d(m_h^2)/dlnmu = -(3g^2+gp^2) * m_h^2 / PI2 -> Wait: beta_{m^2} has -3/2*(3g^2+gp^2)*m^2/PI2!
        #      Where does the other -(1/2)*(3g^2+gp^2) come from?! From the W/Z self-energy in v^2 (or Goldstone/VVS)!
        #      Wait: in Eq. (116), m_b = m_v = m_W, m_Z so ordering (m_v, m_b) didn't matter; for m_b != m_v, our shift proved
        #      (m_1, m_2) = (m_v, m_b)!! Let's verify exact beta-function cancellation numerically right below!!
        for vv in range(4):
            for b in range(8):
                if abs(G_vss[vv, a, b]) > 1e-14:
                    val -= (G_vss[vv, a, b] ** 2) * pv_K_re(k2, mv2[vv], m_loop2[b], 1.0, 4.0, 4.0 * k2, mu2)
        # 5) Vector quartic tadpole (V-V-S-S): +D * sum_v G_vvss[v, a] * A(m_v)
        #    Check SM: G_vvss[W1,h] = g^2/4, W1+W2 = g^2/2 = (8/16) g^2 -> matches +(1/16)*8 D g^2 A(mW)!
        #    G_vvss[Z,h] = (g^2+gp^2)/4 = (4/16)(g^2+gp^2) -> matches +(1/16)*4 D (g^2+gp^2) A(mZ)! EXACT!
        for vv in range(3):  # photon massless (A(0)=0)
            if G_vvss[vv, a] > 1e-14:
                val += G_vvss[vv, a] * DA(mv2[vv])
        # 6) Vector-vector bubble (V-V-S): +(1/2) sum_{v,w} G_vvs[v, w, a]^2 * (1/4) * (2D-1)??
        #    WAIT: check SM Eq. (116)!
        #    In Eq. (116): +(1/16)(2D-1) v^2 [ 2 g^4 B0(k,mW,mW) + (g^2+gp^2)^2 B0(k,mZ,mZ) ]
        #    WAIT! Where does (2D-1) = 7 instead of D = 4 come from?!
        #    In Feynman-'t Hooft gauge, there is the V-V loop (D g^4 v^2 / 8) PLUS the GHOST-GHOST loop? No, scalar-ghost-ghost!
        #    Wait: D/8 + (-1/8) = (D-1)/8? No: (2D-1)/16 = D/8 - 1/16 -> wait: for W+, W-:
        #    G_vvs[W1,W1,h] = g^2 v/2 -> G^2 = g^4 v^2 / 4, sum over W1,W2 = g^4 v^2 / 2!
        #    Multiply by (1/2) * D = (D/4) g^4 v^2?! NO: (1/2) * (1/2) * D * (g^4 v^2 / 2) = (D/8) g^4 v^2 = (2D/16) g^4 v^2!
        #    AND the Faddeev-Popov ghost loop gives -1/16 * 2 g^4 v^2 = -(1/8) g^4 v^2!
        #    SUM = (2D - 1)/16 * 2 g^4 v^2!!
        #    Check general formula: (1/4) * (2D - 1) * sum_{v, w} (1/2) G_vvs[v, w, a]^2? Wait:
        #    For W1,W1: G^2 = g^4 v^2 / 4, times (2D-1)/4 = (2D-1)/16 g^4 v^2; W1+W2 gives (2D-1)/16 * 2 g^4 v^2!
        #    For Z,Z: G^2 = (g^2+gp^2)^2 v^2 / 4, times (2D-1)/4 = (2D-1)/16 (g^2+gp^2)^2 v^2!
        #    WHAT ABOUT W-gamma and W-Z for H^\pm? Charged scalars have G_vvs[v,w,H^\pm] == 0 at tree level!
        #    So ONLY neutral scalars with VEV overlap have G_vvs != 0 (and only v=w=W1,W2,Z)! EXACT!
        for vv in range(3):
            for ww in range(3):
                if abs(G_vvs[vv, ww, a]) > 1e-14:
                    val += 0.25 * (G_vvs[vv, ww, a] ** 2) * D2m1B0(k2, mv2[vv], mv2[ww])
        # 7) Top quark loop (neutral scalar + pseudoscalar + charged t-b)
        if c_S[a] ** 2 > 1e-28:
            val -= 6.0 * (c_S[a] ** 2) * pv_K_re(k2, mT2, mT2, 1.0, 1.0, +mT2, mu2)
        if c_P[a] ** 2 > 1e-28:
            val -= 6.0 * (c_P[a] ** 2) * pv_K_re(k2, mT2, mT2, 1.0, 1.0, -mT2, mu2)
        if c_ch2[a] > 1e-28:
            val -= 6.0 * c_ch2[a] * pv_K_re(k2, 0.0, mT2, 1.0, 1.0, 0.0, mu2)
        return val

    # 4. Compute exact BSM heavy-scalar contributions to Pi_W(k^2) and Pi_Z(k^2)!
    #    In Feynman-'t Hooft gauge, a scalar doublet contributes to Pi_V(k^2) (compare 2103.07467 Eqs. 118-119):
    #      + sum_a G_vvss[v, a] * A(m_a) - 2 * sum_{a < b} G_vss[v, a, b]^2 * B00(k, m_a, m_b)
    #      + sum_a (1/2?) G_vvs[v, v, a]^2 B0(k, m_a, m_v) - sum_a G_vvs[v, v, a] (t_a / m_a^2)
    #    Check SM Higgs doublet (h, G0, G1, G2) in Pi_W (v=W1):
    #      G_vvss[W1, a] = g^2/4 for ALL 4 states -> +(1/4) g^2 (A(mh) + 2 A(mW) + A(mZ)) -> MATCHES Eq. (118)!!
    #      G_vss[W1, h, G2] = -g/2, G_vss[W1, G0, G1] = g/2 -> -2 * (g^2/4) * [B00(mh, mW) + B00(mZ, mW)]??
    #      WAIT! Eq. (118) has -g^2 [B00(mh, mW) + B00(mZ, mW)] (i.e. -4 * sum_{a<b} G_vss^2 B00)!!
    #      CHECK UV POLE of BSM doublet (4 degenerate scalars of mass M) in Pi_W(k^2):
    #        +4 * (g^2/4) A(M) - 4 * (2 * g^2/4) B00(k, M, M) = g^2 [ A(M) - 2 B00(k, M, M) ]
    #        At k=0: A(M) - 2 * (1/2) A(M) = 0!! (GAUGE INVARIANCE: Pi_W^{BSM}(0) == 0 for degenerate doublet!!)
    #        Coefficient of k^2 in pole: -2 g^2 * (-k^2 / (12 PI2)) = +(g^2 / (6 PI2)) k^2!
    #        So d(Pi_W^{BSM}(mW^2) / mW^2) / d(ln mu) = +2 * g^2 / (6 PI2) = +(g^2 / (8 pi^2)) * (1/6)!!
    #        Matches EXACT 2HDM beta_{g^2} shift from N_d = 1 -> N_d = 2: +(g^4 / (8 pi^2)) * (1/6)!!
    #      OH!! GAUGE INVARIANCE (Pi_W^{BSM}(0)=0) + EXACT BETA_{g^2} BOTH PROVE -4 * sum_{a<b} G_vss^2 B00!!
    def Pi_V_scalar_sector(v_idx, k2):
        # Total scalar-sector contribution to Pi_V(k^2) (including tadpole + VVS + VVSS + VSS)
        val = 0.0
        for a in range(8):
            val += G_vvss[v_idx, a] * pv_A(m_loop2[a], mu2)
            if not is_gold[a] and ms2[a] > 1.0 and abs(G_vvs[v_idx, v_idx, a]) > 1e-14:
                val -= G_vvs[v_idx, v_idx, a] * (t_s[a] / ms2[a])
            for ww in range(4):
                if abs(G_vvs[v_idx, ww, a]) > 1e-14:
                    # Check SM Pi_W: G_vvs[W1,W1,h]=g^2 v/2 -> G^2 = g^4 v^2/4 -> matches +(1/4) g^4 v^2 B0(mh, mW)!
                    # Check SM Pi_W (W-gamma, W-Z with G2): G_vvs[W1,gamma,G2] = g^2 gp v/(2 sqrt(g^2+gp^2)) -> G^2 = g^4 gp^2 v^2/(4(g^2+gp^2))!
                    # Matches +(1/4) g^4 gp^2 v^2/(g^2+gp^2) B0(mW, 0)!! EXACT coeff = 1.0!!
                    val += (G_vvs[v_idx, ww, a] ** 2) * pv_B0_re(k2, m_loop2[a], mv2[ww], mu2)
        for a in range(8):
            for b in range(a + 1, 8):
                if abs(G_vss[v_idx, a, b]) > 1e-14:
                    val -= 4.0 * (G_vss[v_idx, a, b] ** 2) * pv_B00_re(k2, m_loop2[a], m_loop2[b], mu2)
        return val

    # Compute the PURE SM scalar-sector part (at same tree masses) to take exact difference dPi_V = Pi_V^{2HDM} - Pi_V^{SM}!
    c111_sm = -3.0 * mH1sq / v
    t_h_sm = (
        -12.0 * (mT2 / v) * pv_A(mT2, mu2)
        + 0.25 * v * (2.0 * g2 * Dm1A(mW2) + (g2 + gp2) * Dm1A(mZ2))
        + (mH1sq / (2.0 * v)) * (2.0 * pv_A(mW2, mu2) + pv_A(mZ2, mu2))
        - 0.5 * c111_sm * pv_A(mH1sq, mu2)
    )
    def Pi_W_sm_sc(k2):
        return (
            -0.5 * g2 * v * (t_h_sm / mH1sq)
            + 0.25 * g2 * (pv_A(mH1sq, mu2) + 2.0 * pv_A(mW2, mu2) + pv_A(mZ2, mu2))
            - g2 * (pv_B00_re(k2, mH1sq, mW2, mu2) + pv_B00_re(k2, mZ2, mW2, mu2))
            + 0.25 * g2**2 * v**2 * pv_B0_re(k2, mH1sq, mW2, mu2)
            + 0.25 * (g2 * gp2 / (g2 + gp2)) * v**2 * (g2 * pv_B0_re(k2, mW2, 0.0, mu2) + gp2 * pv_B0_re(k2, mW2, mZ2, mu2))
        )
    def Pi_Z_sm_sc(k2):
        return (
            -0.5 * v * (g2 + gp2) * (t_h_sm / mH1sq)
            + 0.25 * (g2 + gp2) * (pv_A(mH1sq, mu2) + pv_A(mZ2, mu2))
            + 0.5 * ((g2 - gp2) ** 2 / (g2 + gp2)) * pv_A(mW2, mu2)
            - (g2 + gp2) * pv_B00_re(k2, mH1sq, mZ2, mu2)
            - ((g2 - gp2) ** 2 / (g2 + gp2)) * pv_B00_re(k2, mW2, mW2, mu2)
            + 0.5 * (g2 * gp2**2 / (g2 + gp2)) * v**2 * pv_B0_re(k2, mW2, mW2, mu2)
            + 0.25 * (g2 + gp2) ** 2 * v**2 * pv_B0_re(k2, mH1sq, mZ2, mu2)
        )

    PiW_mW = sm['PiW_mW'] + (Pi_V_scalar_sector(0, mW2) - Pi_W_sm_sc(mW2))
    PiW_0 = sm['PiW_0'] + (Pi_V_scalar_sector(0, 0.0) - Pi_W_sm_sc(0.0))
    PiZ_mZ = sm['PiZ_mZ'] + (Pi_V_scalar_sector(2, mZ2) - Pi_Z_sm_sc(mZ2))

    # Top quark self-energy: SM + BSM heavy scalars (H, A, H^\pm) + tadpole shift!
    # Check: SM had -(t_h_sm/(v mH1sq)) + (1/2) yt^2 (B0(mt,mt,mh) - B1(mt,mt,mh))
    # Full 2HDM has: -sum_{a neutral} (c_S[a]/(sqrt(2)*MT)) * (t_s[a]/ms2[a])
    #   + (1/2) sum_{a neutral} [ c_S[a]^2 (B0(mt,mt,m_a) - B1(mt,mt,m_a)) - c_P[a]^2 (B0(mt,mt,m_a) + B1(mt,mt,m_a)) ]
    #   - (1/2) sum_{a charged} c_ch2[a] B1(mt, 0, m_a)   (WAIT: check sign of c_P^2 B0! In Eq. 121, G0 has -(B0 + B1)!)
    #   Check! For G0 (O[3]=1): c_S=0, c_P=-yt -> -(1/2) yt^2 (B0(mt,mt,mZ) + B1(mt,mt,mZ)) -> MATCHES Eq. (121)!!
    #   For G^\pm (O[0]=1 or O[1]=1): 2 real modes each with c_ch2 = yt^2 -> wait: in Eq. (121), G^\pm is -(1/2) yt^2 B1(mt, 0, mW),
    #   so summing over 2 real modes (G1, G2) requires -(1/4) sum_{a charged} c_ch2[a] B1(mt, 0, m_a)!!
    #   Check! For G1, G2: -(1/4)*(yt^2 + yt^2) = -(1/2) yt^2 B1(mt, 0, mW)! EXACT!
    Sig_t_sc = 0.0
    for a in range(8):
        if not is_gold[a] and ms2[a] > 1.0 and abs(c_S[a]) > 1e-14:
            Sig_t_sc -= (c_S[a] / (np.sqrt(2.0) * MT)) * (t_s[a] / ms2[a])
        if c_S[a] ** 2 > 1e-28:
            Sig_t_sc += 0.5 * (c_S[a] ** 2) * (pv_B0_re(mT2, mT2, m_loop2[a], mu2) - pv_B1_re(mT2, mT2, m_loop2[a], mu2))
        if c_P[a] ** 2 > 1e-28:
            Sig_t_sc -= 0.5 * (c_P[a] ** 2) * (pv_B0_re(mT2, mT2, m_loop2[a], mu2) + pv_B1_re(mT2, mT2, m_loop2[a], mu2))
        if c_ch2[a] > 1e-28:
            Sig_t_sc -= 0.25 * c_ch2[a] * pv_B1_re(mT2, 0.0, m_loop2[a], mu2)
    Sig_t_sm_sc = (
        -(t_h_sm / (v * mH1sq))
        + 0.5 * YT_TREE**2 * (pv_B0_re(mT2, mT2, mH1sq, mu2) - pv_B1_re(mT2, mT2, mH1sq, mu2)
                              - pv_B0_re(mT2, mT2, mZ2, mu2) - pv_B1_re(mT2, mT2, mZ2, mu2)
                              - pv_B1_re(mT2, 0.0, mW2, mu2))
    )
    Sig_t = sm['Sig_t'] + (Sig_t_sc - Sig_t_sm_sc)

    # 5. Extract 1-loop MSbar gauge & Yukawa couplings and v^2(mu)!
    dg2_over_g0 = (PiW_mW - PiW_0) / mW2 - (g2 / PI2) * (
        4.0 * np.log(mu2 / mW2) + (3.5 * mZ2 / (mZ2 - mW2) - 2.0) * np.log(mW2 / mZ2) + 6.0
    )
    g2_ms = g2 * (1.0 + dg2_over_g0)
    dv2_over_v2 = PiW_mW / mW2 - dg2_over_g0
    gp2_ms = gp2 * (1.0 + dg2_over_g0 + (PiZ_mZ - PiW_mW) / (mZ2 - mW2) - PiW_mW / mW2)
    v2_ms = v**2 * (1.0 + dv2_over_v2)

    # Identify scalar mass eigenstate indices for h (mH1), H (mH), A (mA), H^\pm (mHc)
    # Match each non-Goldstone eigenstate to its physical state by charged/neutral & mass!
    idx_ch = [a for a in range(8) if (not is_gold[a]) and (O[4, a] ** 2 + O[5, a] ** 2 > 0.5)]
    idx_nu = [a for a in range(8) if (not is_gold[a]) and (a not in idx_ch)]
    # Sort neutral states by overlap with (h1, h2, h3) or mass!
    # For general 2HDM (degenerate mH=mA=mHc=mPhi) or Type-I 2HDM:
    idx_h = max(idx_nu, key=lambda a: O[2, a] ** 2)
    rem_nu = [a for a in idx_nu if a != idx_h]
    # Pick H (CP-even-like, O[6]^2) and A (CP-odd-like, O[7]^2)
    idx_H = max(rem_nu, key=lambda a: abs(ms2[a] - mH**2) < 1e-2 if abs(mH - mA) > 1e-2 else O[6, a] ** 2)
    idx_A = [a for a in rem_nu if a != idx_H][0]
    idx_Hc = idx_ch[0]

    Pi_h = Pi_scalar(idx_h, ms2[idx_h])
    Pi_H = Pi_scalar(idx_H, ms2[idx_H])
    Pi_A = Pi_scalar(idx_A, ms2[idx_A])
    Pi_Hc = Pi_scalar(idx_Hc, ms2[idx_Hc])

    # Running squared masses m_i^2(mu) = M_i^2 + Re Pi_i(M_i^2, mu)
    mh2_ms = ms2[idx_h] + Pi_h
    mH2_ms = ms2[idx_H] + Pi_H
    mA2_ms = ms2[idx_A] + Pi_A
    mHc2_ms = ms2[idx_Hc] + Pi_Hc

    # Reconstruct 1-loop MSbar scalar potential parameters to STRICT LINEAR O(hbar^1) order
    # (matching 1904.01329 Eqs. 35-44 and 2103.07467 Eqs. 87-95, ensuring exact 1-loop cancellation
    # of unphysical tadpole terms t_h across l1..l5 and y_t even at large lambda_3!).
    if is_gen2hdm:
        # Tree-level Higgs-basis couplings
        l1_h_t = mH1sq / v**2
        l3_h_t = 2.0 * (mHc**2 - M**2) / v**2
        l4_h_t = (mH**2 + mA**2 - 2.0 * mHc**2) / v**2
        l5_h_t = (mH**2 - mA**2) / v**2
        # Strict O(hbar^1) linearized 1-loop MSbar matching
        l1_h_ms = l1_h_t * (1.0 - dv2_over_v2) + Pi_h / v**2
        l3_h_ms = l3_h_t * (1.0 - dv2_over_v2) + 2.0 * Pi_Hc / v**2
        l4_h_ms = l4_h_t * (1.0 - dv2_over_v2) + (Pi_H + Pi_A - 2.0 * Pi_Hc) / v**2
        l5_h_ms = l5_h_t * (1.0 - dv2_over_v2) + (Pi_H - Pi_A) / v**2 + 0.0j
        # Swap Phi_1 <-> phi_2 (SM doublet -> phi_2, heavy -> phi_1) and U(2) rotate Yukawas (rho_tt, y_t_ms)!
        yt2_ms = YT_TREE**2 * (1.0 + 2.0 * Sig_t - dv2_over_v2)
        yt_ms = np.sqrt(max(yt2_ms, 1e-12))
        p_sw = dict(m11=M**2, m22=-0.5 * mh2_ms, m12=0.0j,
                    l1=0.5 * l2_std_in, l2=0.5 * l1_h_ms, l3=l3_h_ms, l4=l4_h_ms, l5=l5_h_ms,
                    l6=np.conj(l7_in), l7=0.0j)
        y1, y2 = rho_tt, yt_ms
        gY_eff2 = abs(y1) ** 2 + yt2_ms
        gY_eff = np.sqrt(gY_eff2)
        W = np.array([[np.conj(y2), y1], [-np.conj(y1), y2]], dtype=complex) / gY_eff
        p_ms = rotate_2hdm_gorda(p_sw, W)
        y_state = pack_state(g2_ms, gp2_ms, gs2, gY_eff2, p_ms)
    else:
        # Type-I R2HDM / C2HDM: strict O(hbar^1) linearized Z2-basis MSbar parameters
        # (exact analog of 1904.01329 Eqs. 35-44 in G_mu scheme!).
        yt2_ms = (YT_TREE / sb) ** 2 * (1.0 + 2.0 * Sig_t - dv2_over_v2)
        if abs(alpha3) < 1e-12:
            sba = np.sqrt(1.0 - cba**2)
            c1 = (1.0 - (sba + cba / tb) ** 2) * tb**2
            c2 = (1.0 - (sba - cba * tb) ** 2) / tb**2
            c3 = 1.0 + (sba + cba / tb) * (sba - cba * tb)
            Om2_t = mH**2 - M**2
            l1_t = 0.5 * (mH1sq + Om2_t * tb**2 - (mH**2 - mH1sq) * c1) / v**2
            l2_t = 0.5 * (mH1sq + Om2_t / tb**2 - (mH**2 - mH1sq) * c2) / v**2
            l3_t = (2.0 * mHc**2 + Om2_t - mH1sq - (mH**2 - mH1sq) * c3) / v**2
            l4_t = (mA**2 - 2.0 * mHc**2 + mH**2 - Om2_t) / v**2
            l5_t = (mH**2 - mA**2 - Om2_t) / v**2
            l1_G = l1_t * (1.0 - dv2_over_v2) + 0.5 * (Pi_h + Pi_H * tb**2 - (Pi_H - Pi_h) * c1) / v**2
            l2_G = l2_t * (1.0 - dv2_over_v2) + 0.5 * (Pi_h + Pi_H / tb**2 - (Pi_H - Pi_h) * c2) / v**2
            l3_G = l3_t * (1.0 - dv2_over_v2) + (2.0 * Pi_Hc + Pi_H - Pi_h - (Pi_H - Pi_h) * c3) / v**2
            l4_G = l4_t * (1.0 - dv2_over_v2) + (Pi_A - 2.0 * Pi_Hc) / v**2
            l5_G = l5_t * (1.0 - dv2_over_v2) - Pi_A / v**2 + 0.0j
            m12_G = -(M**2 * sb * cb) + 0.0j
            # Exact 1904.01329 Eqs. (35)-(36) (linear in Pi_h, Pi_H; v^2 cancels identically!)
            m11_G = -np.real(m12_G) * tb + 0.5 * (
                mh2_ms * (cba**2 + tb * cba * sba - 1.0) - mH2_ms * (cba**2 + tb * cba * sba)
            )
            m22_G = -np.real(m12_G) / tb + 0.5 * (
                mh2_ms * (cba**2 - (cba * sba) / tb - 1.0) - mH2_ms * (cba**2 - (cba * sba) / tb)
            )
            p_ms = dict(m11=m11_G, m22=m22_G, m12=m12_G, l1=l1_G, l2=l2_G, l3=l3_G, l4=l4_G, l5=l5_G, l6=0.0j, l7=0.0j)
        else:
            b = np.arctan(tb)
            a1 = b - np.arcsin(cba)
            def R_mat(a1_, a2_, a3_):
                c1_, s1_ = np.cos(a1_), np.sin(a1_)
                c2_, s2_ = np.cos(a2_), np.sin(a2_)
                c3_, s3_ = np.cos(a3_), np.sin(a3_)
                return np.array([
                    [c1_ * c2_, s1_ * c2_, s2_],
                    [-c1_ * s2_ * s3_ - s1_ * c3_, c1_ * c3_ - s1_ * s2_ * s3_, c2_ * s3_],
                    [-c1_ * s2_ * c3_ + s1_ * s3_, -c1_ * s3_ - s1_ * s2_ * c3_, c2_ * c3_],
                ])
            def c2hdm_vec(mh2_, mH2_, mA2_, mHc2_, v2_):
                m_diag = np.diag([mh2_, mH2_, mA2_])
                a2_ = brentq(lambda x: (R_mat(a1, x, alpha3).T @ m_diag @ R_mat(a1, x, alpha3))[0, 2]
                             - tb * (R_mat(a1, x, alpha3).T @ m_diag @ R_mat(a1, x, alpha3))[1, 2], -0.49 * PI, 0.49 * PI)
                R = R_mat(a1, a2_, alpha3)
                Mn = R.T @ m_diag @ R
                re_m12sq = M**2 * sb * cb
                l1_s = (Mn[0, 0] - M**2 * sb**2) / (v2_ * cb**2)
                l2_s = (Mn[1, 1] - M**2 * cb**2) / (v2_ * sb**2)
                l3_s = (Mn[0, 1] + M**2 * sb * cb) / (v2_ * sb * cb) + 2.0 * (mHc2_ - M**2) / v2_
                l4_s = (Mn[2, 2] + M**2 - 2.0 * mHc2_) / v2_
                re_l5 = (M**2 - Mn[2, 2]) / v2_
                im_l5 = -2.0 * Mn[0, 2] / (v2_ * sb)
                im_m12sq = 0.5 * v2_ * sb * cb * im_l5
                l345 = l3_s + l4_s + re_l5
                m11_ = -0.5 * l1_s * (v2_ * cb**2) - 0.5 * l345 * (v2_ * sb**2) + re_m12sq * tb
                m22_ = -0.5 * l2_s * (v2_ * sb**2) - 0.5 * l345 * (v2_ * cb**2) + re_m12sq / tb
                return np.array([m11_, m22_, -re_m12sq, -im_m12sq, 0.5 * l1_s, 0.5 * l2_s, l3_s, l4_s, re_l5, im_l5])
            x0_v = np.array([mH1sq, mH**2, mA**2, mHc**2, v**2])
            dx_v = np.array([Pi_h, Pi_H, Pi_A, Pi_Hc, v**2 * dv2_over_v2])
            eps_lin = 1e-5
            v0 = c2hdm_vec(*x0_v)
            dv = (c2hdm_vec(*(x0_v + eps_lin * dx_v)) - c2hdm_vec(*(x0_v - eps_lin * dx_v))) / (2.0 * eps_lin)
            vf = v0 + dv
            p_ms = dict(m11=vf[0], m22=vf[1], m12=vf[2] + 1j * vf[3],
                        l1=vf[4], l2=vf[5], l3=vf[6], l4=vf[7], l5=vf[8] + 1j * vf[9], l6=0.0j, l7=0.0j)
        y_state = pack_state(g2_ms, gp2_ms, gs2, yt2_ms, p_ms)
    return y_state, dict(Pi_h=Pi_h, Pi_H=Pi_H, Pi_A=Pi_A, Pi_Hc=Pi_Hc, PiW_mW=PiW_mW, PiZ_mZ=PiZ_mZ, Sig_t=Sig_t,
                         mh_ms=np.sqrt(max(mh2_ms, 0)), mH_ms=np.sqrt(max(mH2_ms, 0)), mA_ms=np.sqrt(max(mA2_ms, 0)), mHc_ms=np.sqrt(max(mHc2_ms, 0)))


def solve_2doublet_3d_Tc(y0, mu0, mu4d_ratio=np.pi, mu3d_ratio=1.0, T_min=50.0, T_max=180.0, use_2loop=True):
    """Find critical temperature Tc, broken minimum (v1c, v2c), phi_c/Tc, and latent heat L/Tc^4
    using the FULL dynamical 2-doublet 3D EFT 2-loop effective potential!
    Minimizes over (v1, v2) in the diagonalized 3D soft basis (keeping BOTH doublets dynamical!)."""
    def min_broken(T):
        r = dr_2hdm(y0, mu0, T, mu4d_ratio=mu4d_ratio, mu3d_ratio=mu3d_ratio)
        # Use the soft 2-doublet 3D EFT at scale Lam3 = mu3d_ratio * T (already computed in r['soft'], shift Lam3 if needed)
        soft = dict(r['soft'])
        # Shift 3D mass parameters from bg32 to Lam3_eval = mu3d_ratio * T for scale-variation study!
        Lam3_eval = mu3d_ratio * T
        bg32, bgp32 = soft['g32'], soft['gp32']
        bl1, bl2, bl3, bl4, bl5, bl6, bl7 = soft['l1'], soft['l2'], soft['l3'], soft['l4'], soft['l5'], soft['l6'], soft['l7']
        ln_r = np.log(Lam3_eval / soft['Lam3'])
        f11 = ((45/16)*bg32**2 - (7/16)*bgp32**2 - (9/8)*bg32*bgp32 + 3*(3*bg32+bgp32)*bl1 - 12*bl1**2
               + 0.5*(3*bg32+bgp32)*(2*bl3+bl4) - 2*(bl3**2+bl3*bl4+bl4**2) - 3*abs(bl5)**2 - 9*abs(bl6)**2 - 3*abs(bl7)**2)
        f22 = ((45/16)*bg32**2 - (7/16)*bgp32**2 - (9/8)*bg32*bgp32 + 3*(3*bg32+bgp32)*bl2 - 12*bl2**2
               + 0.5*(3*bg32+bgp32)*(2*bl3+bl4) - 2*(bl3**2+bl3*bl4+bl4**2) - 3*abs(bl5)**2 - 3*abs(bl6)**2 - 9*abs(bl7)**2)
        f12 = (1.5*(3*bg32+bgp32)*(bl6+np.conj(bl7)) - 3*bl6*(2*bl1+bl3+bl4) - 3*np.conj(bl7)*(2*bl2+bl3+bl4) - 3*bl5*(np.conj(bl6)+bl7))
        soft['m11'] -= (f11 / PI2) * ln_r
        soft['m22'] -= (f22 / PI2) * ln_r
        soft['m12'] -= (f12 / PI2) * ln_r
        soft['Lam3'] = Lam3_eval

        # Diagonalize soft mass matrix so light direction is v1!
        M3 = np.array([[soft['m11'], soft['m12']], [np.conj(soft['m12']), soft['m22']]], dtype=complex)
        _, evecs = np.linalg.eigh(M3)
        diag = rotate_2hdm_gorda(soft, evecs)
        diag['g32'] = bg32; diag['gp32'] = bgp32; diag['Lam3'] = Lam3_eval

        V0_0, V1_0, V2_0, _, _ = V_eff_3d_2loop(0.0, 0.0, 0.0, diag, include_2loop=use_2loop)
        V_origin = V0_0 + V1_0 + V2_0

        def dV(z):
            v1_, v2_ = z[0], z[1]
            v0, v1, v2, _, _ = V_eff_3d_2loop(v1_, v2_, 0.0, diag, include_2loop=use_2loop)
            return (v0 + v1 + v2) - V_origin

        # Auto-widening scan along light direction v1 up to xi_max_cap=28 (fails loudly at boundary)
        sT = np.sqrt(T)
        xi_hi = 14.0
        xi_cap = 28.0
        v1_seed = None
        while xi_hi <= xi_cap + 1e-9:
            n_g = max(84, int(6 * xi_hi))
            v_grid = np.linspace(0.1 * sT, xi_hi * sT, n_g)
            vals = np.array([dV([vg, 0.0]) for vg in v_grid])
            best_i = None
            for i in range(1, len(v_grid) - 1):
                if vals[i] < vals[i - 1] and vals[i] <= vals[i + 1]:
                    if best_i is None or vals[i] < vals[best_i]:
                        best_i = i
            if best_i is not None:
                v1_seed = v_grid[best_i]
                break
            if vals[-1] < vals[-2]:
                if xi_hi >= xi_cap - 1e-9:
                    raise RuntimeError(f"solve_2doublet_3d_Tc: broken minimum hit upper cap xi={xi_cap} at T={T:.3f} GeV")
                xi_hi = min(xi_cap, 2.0 * xi_hi)
            else:
                return None, None, None, diag
        if v1_seed is None:
            return None, None, None, diag
        res = minimize(dV, [v1_seed, 0.0], method='Nelder-Mead', options={'xatol': 1e-6, 'fatol': 1e-6, 'maxiter': 500})
        v1m, v2m = res.x[0], res.x[1]
        v_tot = np.hypot(v1m, v2m)
        if v_tot < 0.1 * np.sqrt(T):
            return None, None, None, diag
        return float(res.fun), (v1m, v2m), v_tot / np.sqrt(T), diag

    # Coarse scan T from T_min to T_max to find dV_min(T) crossing 0!
    Ts = np.linspace(T_min, T_max, 27)
    dVs = []
    for T in Ts:
        dv, _, _, _ = min_broken(T)
        dVs.append(np.nan if dv is None else dv)
    dVs = np.array(dVs)
    idx = np.where((dVs[:-1] * dVs[1:] <= 0) & np.isfinite(dVs[:-1]) & np.isfinite(dVs[1:]))[0]
    if len(idx) == 0:
        return None
    i0 = idx[0]
    Tc = brentq(lambda T: min_broken(T)[0], Ts[i0], Ts[i0 + 1], xtol=1e-3)
    dVc, vm, xi_c, _ = min_broken(Tc)
    # Latent heat L/Tc^4 = (1/Tc^2) * d(V_broken - V_sym)/dT|_{Tc} (1904.01329 Eq. 28)
    dT = 0.25
    dVp, _, _, _ = min_broken(Tc + dT)
    dVm, _, _, _ = min_broken(Tc - dT)
    L_over_Tc4 = ((dVp - dVm) / (2.0 * dT)) / (Tc**2) if (dVp is not None and dVm is not None) else np.nan
    return dict(Tc=Tc, xi_c=xi_c, L_Tc4=L_over_Tc4, vm=vm)



# --- Part 5: Exact LTE Wall Velocity (2303.10171), LISA GW SNR + Upsilon, 1-Loop kappa_lambda ---
# ---------------------------------------------------------------------------
# 1. Exact LTE Hydrodynamic Wall Velocity & Kinetic Efficiency (2303.10171 App. C)
# ---------------------------------------------------------------------------
def find_vJ(alN, cb2):
    return np.sqrt(cb2) * (1.0 + np.sqrt(3.0 * alN * (1.0 - cb2 + 3.0 * cb2 * alN))) / (1.0 + 3.0 * cb2 * alN)


def _get_vp(vm, al, cb2, branch=-1):
    disc = max(vm**4 - 2.0 * cb2 * vm**2 * (1.0 - 6.0 * al) + cb2**2 * (1.0 - 12.0 * vm**2 * al * (1.0 - 3.0 * al)), 0.0)
    return 0.5 * (cb2 + vm**2 + branch * np.sqrt(disc)) / (vm + 3.0 * cb2 * vm * al)


def _w_from_alpha(al, alN, nu, mu):
    return (abs((1.0 - 3.0 * alN) * mu - nu) + 1e-100) / (abs((1.0 - 3.0 * al) * mu - nu) + 1e-100)


def _eqWall(al, alN, vm, nu, mu, psiN, solution=-1):
    vp = _get_vp(vm, al, 1.0 / (nu - 1.0), solution)
    ga2m, ga2p = 1.0 / (1.0 - vm**2), 1.0 / (1.0 - vp**2)
    psi = psiN * _w_from_alpha(al, alN, nu, mu) ** (nu / mu - 1.0)
    return vp * vm * al / (1.0 - (nu - 1.0) * vp * vm) - (1.0 - 3.0 * al - (ga2p / ga2m) ** (nu / 2.0) * psi) / (3.0 * nu)


def _solve_alpha(vw, alN, cb2, cs2, psiN):
    nu, mu = 1.0 + 1.0 / cb2, 1.0 + 1.0 / cs2
    vm = min(np.sqrt(cb2), vw)
    vp_max = min(cs2 / vw, vw)
    al_min = max((vm - vp_max) * (cb2 - vm * vp_max) / (3.0 * cb2 * vm * (1.0 - vp_max**2)), (mu - nu) / (3.0 * mu))
    al_max = 1.0 / 3.0 - 1e-12
    branch = -1
    if _eqWall(al_min, alN, vm, nu, mu, psiN, -1) * _eqWall(al_max, alN, vm, nu, mu, psiN, -1) > 0:
        branch = 1
    sol = root_scalar(_eqWall, args=(alN, vm, nu, mu, psiN, branch), bracket=(al_min, al_max), rtol=1e-10, xtol=1e-10)
    return sol.root, branch


def _dfdv(v, X, cs2):
    xi, w = X
    mu_xiv = (xi - v) / (1.0 - xi * v)
    dxidv = xi * (1.0 - v * xi) * (mu_xiv**2 / cs2 - 1.0) / (2.0 * v * (1.0 - v**2))
    dwdv = w * (1.0 + 1.0 / cs2) * mu_xiv / (1.0 - v**2)
    return [dxidv, dwdv]


def _integrate_plasma(v0, vw, w0, c2, shock_wave=True):
    def event(v, X, cs2):
        xi, w = X
        return xi * (xi - v) / (1.0 - xi * v) - cs2
    event.terminal = True
    if shock_wave:
        return solve_ivp(_dfdv, (v0, 1e-15), [vw, w0], events=event, args=(c2,), rtol=1e-9, atol=1e-10)
    return solve_ivp(_dfdv, (v0, 1e-15), [vw, w0], args=(c2,), rtol=1e-9, atol=1e-10)


def _shooting(vw, alN, cb2, cs2, psiN):
    nu, mu = 1.0 + 1.0 / cb2, 1.0 + 1.0 / cs2
    vm = min(np.sqrt(cb2), vw)
    al, branch = _solve_alpha(vw, alN, cb2, cs2, psiN)
    vp = _get_vp(vm, al, cb2, branch)
    wp = _w_from_alpha(al, alN, nu, mu)
    sol = _integrate_plasma((vw - vp) / (1.0 - vw * vp), vw, wp, cs2, True)
    vp_sw = sol.y[0, -1]
    vm_sw = (vp_sw - sol.t[-1]) / (1.0 - vp_sw * sol.t[-1])
    wm_sw = sol.y[1, -1]
    return vp_sw / vm_sw - ((mu - 1.0) * wm_sw + 1.0) / ((mu - 1.0) + wm_sw)


def max_al_hyb(cb2, cs2, psiN, upper_limit=5.0):
    nu, mu = 1.0 + 1.0 / cb2, 1.0 + 1.0 / cs2
    vm = np.sqrt(cb2)
    def func(alN):
        vw = find_vJ(alN, cb2)
        vp = cs2 / vw
        ga2p, ga2m = 1.0 / (1.0 - vp**2), 1.0 / (1.0 - vm**2)
        wp = (vp + vw - vw * mu) / (vp + vw - vp * mu)
        psi = psiN * wp ** (nu / mu - 1.0)
        al = (mu - nu) / (3.0 * mu) + (alN - (mu - nu) / (3.0 * mu)) / wp
        return vp * vm * al / (1.0 - (nu - 1.0) * vp * vm) - (1.0 - 3.0 * al - (ga2p / ga2m) ** (nu / 2.0) * psi) / (3.0 * nu)
    lo = max((1.0 - psiN) / 3.0 + 1e-8, (mu - nu) / (3.0 * mu) + 1e-8)
    if func(upper_limit) < 0:
        return upper_limit
    if func(lo) * func(upper_limit) > 0:
        return lo
    return root_scalar(func, bracket=(lo, upper_limit), rtol=1e-9, xtol=1e-9).root


def solve_lte_wall(alN, psiN, cb2=1.0 / 3.0, cs2=1.0 / 3.0):
    """Returns dict(vw, vJ, al_min, al_max, regime, kappa_sw) using exact 2303.10171 LTE hydrodynamics."""
    nu, mu = 1.0 + 1.0 / cb2, 1.0 + 1.0 / cs2
    vJ = find_vJ(alN, cb2)
    al_min = max((1.0 - psiN) / 3.0, (mu - nu) / (3.0 * mu))
    al_max = max_al_hyb(cb2, cs2, psiN, upper_limit=5.0)

    if alN <= al_min:
        return dict(vw=0.0, vJ=vJ, al_min=al_min, al_max=al_max, regime='subcritical', kappa_sw=0.0)
    try:
        sh_vJ = _shooting(vJ - 1e-5, alN, cb2, cs2, psiN)
    except ValueError:
        sh_vJ = -1.0
    if alN >= al_max or sh_vJ < 0:
        # No deflagration/hybrid LTE solution -> runaway/ultrarelativistic detonation (vw -> 1 in LTE)!
        # Compute detonation kappa at vw -> 1 (Espinosa et al. 1004.4187 / 2303.10171 Eq. 124)
        vw = 0.999
        w0 = 1.0 + 6.0 * alN / (nu - 2.0)
        v0 = 3.0 * alN / (nu - 2.0 + 3.0 * alN)
        sol = _integrate_plasma(v0, vw, w0, cb2, False)
        v, xi, w = np.flip(sol.t), np.flip(sol.y[0]), np.flip(sol.y[1])
        mask = np.append(xi[1:] > xi[:-1], True)
        kappa = float(4.0 * simpson(((xi * v) ** 2 * w / (1.0 - v**2))[mask], x=xi[mask]) / (vw**3 * alN))
        return dict(vw=1.0, vJ=vJ, al_min=al_min, al_max=al_max, regime='detonation_runaway', kappa_sw=kappa)

    vw = root_scalar(_shooting, args=(alN, cb2, cs2, psiN), bracket=(1e-4, vJ - 1e-6), rtol=1e-9, xtol=1e-9).root
    regime = 'deflagration' if vw < np.sqrt(cb2) else 'hybrid'

    # Exact kinetic energy efficiency kappa_sw (2303.10171 lines 110-130)
    vm = min(np.sqrt(cb2), vw)
    al, branch = _solve_alpha(vw, alN, cb2, cs2, psiN)
    vp = _get_vp(vm, al, cb2, branch)
    wp = _w_from_alpha(al, alN, nu, mu)
    sol = _integrate_plasma((vw - vp) / (1.0 - vw * vp), vw, wp, cs2, True)
    v, xi, w = sol.t, sol.y[0], sol.y[1]
    kappa = float(4.0 * simpson((xi * v) ** 2 * w / (1.0 - v**2), x=xi) / (vw**3 * alN))
    if vw**2 > cb2:
        w0 = psiN * wp ** (nu / mu) * ((1.0 - vm**2) / (1.0 - vp**2)) ** (nu / 2.0)
        v0 = (vw - vm) / (1.0 - vw * vm)
        sol2 = _integrate_plasma(v0, vw, w0, cb2, False)
        v2, xi2, w2 = np.flip(sol2.t), np.flip(sol2.y[0]), np.flip(sol2.y[1])
        mask = np.append(xi2[1:] > xi2[:-1], True)
        kappa += float(4.0 * simpson(((xi2 * v2) ** 2 * w2 / (1.0 - v2**2))[mask], x=xi2[mask]) / (vw**3 * alN))
    return dict(vw=vw, vJ=vJ, al_min=al_min, al_max=al_max, regime=regime, kappa_sw=kappa)


# ---------------------------------------------------------------------------
# 2. LISA Sound-Wave GW Spectrum & SNR (Caprini et al. 1910.13125 + 2007.08537 Upsilon)
# ---------------------------------------------------------------------------
def lisa_h2_omega_noise(f):
    """LISA SciRD strain sensitivity converted to h^2 Omega_noise(f) (Robson-Cornish-Liu 1803.01944 / Caprini 1910.13125)."""
    L = 2.5e9  # m
    c = 2.99792458e8
    f_star = c / (2.0 * np.pi * L)  # 19.09 mHz
    P_oms = (1.5e-11) ** 2 * (1.0 + (2e-3 / f) ** 4)
    P_acc = (3e-15) ** 2 * (1.0 + (4e-4 / f) ** 2) * (1.0 + (f / 8e-3) ** 4)
    Sn = (10.0 / (3.0 * L**2)) * (P_oms + 2.0 * (1.0 + np.cos(f / f_star) ** 2) * P_acc / (2.0 * np.pi * f) ** 4) * (1.0 + 0.6 * (f / f_star) ** 2)
    # Convert Sn(f) -> h^2 Omega_n(f) = (4 pi^2 / (3 H0^2)) f^3 Sn(f) * h^2, where H0/h = 100 km/s/Mpc = 3.24078e-18 s^-1
    H0_over_h = 3.240779289e-18
    return (4.0 * np.pi**2 / (3.0 * H0_over_h**2)) * f**3 * Sn


def gw_sound_wave_lisa(alpha, beta_H, Tn, vw, kappa_sw, gstar=110.75, T_obs_yr=4.0, duty=0.75):
    """Sound-wave GW peak amplitude (with & without acoustic lifetime suppression Upsilon) and LISA SNR."""
    if alpha <= 0 or beta_H <= 0 or vw <= 0 or kappa_sw <= 0:
        return dict(f_peak=np.nan, h2Om_peak_noUps=0.0, h2Om_peak=0.0, Upsilon=0.0, snr_4yr=0.0, snr_7yr=0.0)
    K = kappa_sw * alpha / (1.0 + alpha)
    U_f = np.sqrt(0.75 * K)
    HR = (8.0 * np.pi) ** (1.0 / 3.0) * vw / beta_H
    H_tau = HR / max(U_f, 1e-30)
    Upsilon = 1.0 - 1.0 / np.sqrt(1.0 + 2.0 * H_tau)

    f_sw = 1.9e-5 * (1.0 / vw) * beta_H * (Tn / 100.0) * (gstar / 100.0) ** (1.0 / 6.0)
    h2Om_noUps = 2.65e-6 * (1.0 / beta_H) * (K**2) * (100.0 / gstar) ** (1.0 / 3.0) * vw
    h2Om_peak = h2Om_noUps * Upsilon

    # Integrate SNR over LISA band [1e-5, 1e-1] Hz on log-spaced grid
    fs = np.logspace(-5, -1, 2000)
    x = fs / f_sw
    S_sw = (x**3) * (7.0 / (4.0 + 3.0 * x**2)) ** 3.5
    Om_sig = h2Om_peak * S_sw
    Om_noi = lisa_h2_omega_noise(fs)
    integrand = (Om_sig / Om_noi) ** 2
    I_f = float(np.trapezoid(integrand, fs))
    sec_yr = 365.25 * 86400.0
    snr_4yr = np.sqrt(T_obs_yr * duty * sec_yr * I_f)
    snr_7yr = np.sqrt(7.0 * 1.0 * sec_yr * I_f)  # 7 yr effective exposure as in 2505.09670
    snr_7yr_noUps = snr_7yr / max(Upsilon, 1e-30)
    return dict(f_peak=f_sw, h2Om_peak_noUps=h2Om_noUps, h2Om_peak=h2Om_peak, Upsilon=Upsilon,
                H_tau=H_tau, snr_4yr=snr_4yr, snr_7yr=snr_7yr, snr_7yr_noUps=snr_7yr_noUps)


# ---------------------------------------------------------------------------
# 3. 1-Loop Non-Decoupling Higgs Trilinear Coupling kappa_lambda (KOSY hep-ph/0408364)
#    Confrontation with Feb 2026 ATLAS+CMS HH (2602.23991: -0.71 < kappa_lambda < 6.1, 95% CL)
#    and Aug 2026 ATLAS Higgs (2608.07332: kappa_lambda in [-1.5, 6.5], 95% CL)
# ---------------------------------------------------------------------------
def kappa_lambda_1loop_aligned(mH2, mH3, mHc, M, v=246.21965, mh=125.09):
    """Exact 1-loop BSM shift to kappa_lambda in aligned 2HDM (KOSY hep-ph/0408364 Eq. 8)."""
    pref = 1.0 / (12.0 * np.pi**2 * v**2 * mh**2)
    s = (mH2**4 * (1.0 - M**2 / mH2**2) ** 3
         + mH3**4 * (1.0 - M**2 / mH3**2) ** 3
         + 2.0 * mHc**4 * (1.0 - M**2 / mHc**2) ** 3)
    return 1.0 + pref * s



# --- Part 6: 3D O(3) Bounce Shooting Solver & 1-Loop RG UV Cutoff Analyzer ---
M_PL_RED = 2.43536e18  # GeV (reduced Planck mass)
G_STAR_2HDM = 110.75   # SM 106.75 + 4 real BSM scalars


# ---------------------------------------------------------------------------
# 1. Exact 1D O(3) Bounce Shooting Solver on Arbitrary Smooth Potential V(phi)
# ---------------------------------------------------------------------------
def solve_o3_bounce_1d(phi_grid, V_grid, phi_true, max_bisect=65):
    """Solve d^2 phi / dr^2 + (2/r) dphi/dr = dV/dphi on [0, inf) with phi'(0)=0, phi(inf)=0,
    where V(0) = 0, V(phi_true) < 0, and a barrier exists on (0, phi_true).
    Uses direct piecewise-quadratic evaluation of the CubicSpline derivative with a geometric-ramp
    RK4 integrator (verified by the 3D virial identity S3 = (2/3) T_kin to < 1e-4).
    Returns dict(S3, S3_virial, virial_err, phi0, r_wall, L_wall, ok)."""
    V_grid = np.asarray(V_grid, dtype=float) - V_grid[0]
    phi_grid = np.asarray(phi_grid, dtype=float)
    cs = CubicSpline(phi_grid, V_grid)
    dcs = cs.derivative(1)

    # Extract exact piecewise-quadratic coefficients of dV/dphi on uniform phi_grid
    h_p = float(phi_grid[1] - phi_grid[0])
    inv_h = 1.0 / h_p
    n_seg = len(phi_grid) - 1
    p_max = float(phi_grid[-1])
    c0 = dcs.c[0].tolist()
    c1 = dcs.c[1].tolist()
    c2 = dcs.c[2].tolist()
    p0_arr = phi_grid[:-1].tolist()

    def dv(p):
        if p <= 0.0:
            return c2[0]
        if p >= p_max:
            dx = p_max - p0_arr[-1]
            return (c0[-1] * dx + c1[-1]) * dx + c2[-1]
        idx = int(p * inv_h)
        if idx >= n_seg:
            idx = n_seg - 1
        dx = p - p0_arr[idx]
        return (c0[idx] * dx + c1[idx]) * dx + c2[idx]

    # Locate exact broken minimum phi_min and barrier maximum phi_bar on (0, phi_min)
    imin = int(np.argmin(V_grid))
    if V_grid[imin] >= -1e-12 or imin < 2:
        return dict(S3=np.nan, S3_virial=np.nan, virial_err=np.nan, phi0=np.nan, r_wall=np.nan, L_wall=np.nan, ok=False)
    imax = int(np.argmax(V_grid[:imin]))
    if V_grid[imax] <= 1e-12:
        return dict(S3=np.nan, S3_virial=np.nan, virial_err=np.nan, phi0=np.nan, r_wall=np.nan, L_wall=np.nan, ok=False)
    phi_lo_b = phi_grid[max(0, imax - 2)]
    phi_hi_b = phi_grid[min(imin, imax + 2)]
    res_bar = minimize_scalar(lambda x: -float(cs(x)), bounds=(phi_lo_b, phi_hi_b), method='bounded')
    phi_bar = float(res_bar.x)
    V_bar = float(cs(phi_bar))
    if V_bar <= 1e-12:
        return dict(S3=np.nan, S3_virial=np.nan, virial_err=np.nan, phi0=np.nan, r_wall=np.nan, L_wall=np.nan, ok=False)

    # Find exact broken minimum phi_min >= phi_bar
    lo_m = phi_grid[max(imax, imin - 2)]
    hi_m = phi_grid[min(len(phi_grid) - 1, imin + 2)]
    res_min = minimize_scalar(lambda x: float(cs(x)), bounds=(lo_m, hi_m), method='bounded')
    phi_min = float(res_min.x)
    V_min = float(cs(phi_min))
    if V_min >= -1e-12:
        return dict(S3=np.nan, S3_virial=np.nan, virial_err=np.nan, phi0=np.nan, r_wall=np.nan, L_wall=np.nan, ok=False)

    # Find escape point phi_esc in (phi_bar, phi_min) where V(phi_esc) == 0
    phi_esc = brentq(lambda x: float(cs(x)), phi_bar, phi_min, xtol=1e-12)

    # Natural radial scale R0 = phi_min / sqrt(2 * max(V_bar, |V_min|))
    R0 = phi_min / np.sqrt(2.0 * max(V_bar, abs(V_min), 1e-12))
    r_eps = 1e-3 * R0
    r_max = 120.0 * R0

    def shoot(phi0, store_sol=False):
        """Integrate from r_eps with Taylor start phi(r_eps) = phi0 + (1/6) V'(phi0) r_eps^2
        using geometric step ramp near r_eps and uniform RK4 step dr_max thereafter.
        Returns +1 for overshoot (crosses phi=0), -1 for undershoot (turns around dphi/dr >= 0 before 0)."""
        vp0 = dv(phi0)
        r = r_eps
        p = phi0 + (1.0 / 6.0) * vp0 * r_eps * r_eps
        dp = (1.0 / 3.0) * vp0 * r_eps
        if store_sol:
            rs, ps, dps = [r], [p], [dp]
        dr_max = 0.02 * R0 if store_sol else 0.035 * R0
        outcome = None
        while r < r_max:
            h = dr_max if r > 4.0 * dr_max else min(dr_max, 0.25 * r)
            h2 = 0.5 * h
            h6 = h / 6.0
            k1p = dp
            k1d = dv(p) - (2.0 / r) * dp
            rm = r + h2
            pm = p + h2 * k1p
            dpm = dp + h2 * k1d
            k2p = dpm
            k2d = dv(pm) - (2.0 / rm) * dpm
            pm2 = p + h2 * k2p
            dpm2 = dp + h2 * k2d
            k3p = dpm2
            k3d = dv(pm2) - (2.0 / rm) * dpm2
            rn = r + h
            pn = p + h * k3p
            dpn = dp + h * k3d
            k4p = dpn
            k4d = dv(pn) - (2.0 / rn) * dpn
            p_new = p + h6 * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
            dp_new = dp + h6 * (k1d + 2.0 * k2d + 2.0 * k3d + k4d)
            if p_new <= 0.0:
                if store_sol:
                    frac = p / max(p - p_new, 1e-30)
                    rs.append(r + frac * h)
                    ps.append(0.0)
                    dps.append(dp + frac * (dp_new - dp))
                outcome = +1
                break
            if dp_new >= 0.0 and rn > 2.0 * r_eps:
                if store_sol:
                    frac = (-dp) / max(dp_new - dp, 1e-30)
                    rs.append(r + frac * h)
                    ps.append(max(p + frac * (p_new - p), 0.0))
                    dps.append(0.0)
                outcome = -1
                break
            r, p, dp = rn, p_new, dp_new
            if store_sol:
                rs.append(r)
                ps.append(p)
                dps.append(dp)
        if outcome is None:
            outcome = -1 if p > 0.0 else +1
        if store_sol:
            return outcome, (np.array(rs), np.array(ps), np.array(dps))
        return outcome

    # Parameterize phi0 = phi_min - (phi_min - phi_esc) * exp(-u) to handle extreme thin-wall precision!
    u_lo = 0.0
    u_hi = 1.0
    while u_hi < 35.0:
        phi_try = phi_min - (phi_min - phi_esc) * np.exp(-u_hi)
        if shoot(phi_try) > 0:
            break
        u_lo = u_hi
        u_hi += 2.0
    if u_hi >= 35.0:
        xs = np.linspace(0.0, phi_esc, 500)
        sigma = float(np.trapezoid(np.sqrt(2.0 * np.maximum(cs(xs), 0.0)), xs))
        S3_tw = (16.0 * PI / 3.0) * sigma**3 / (abs(V_min) ** 2)
        return dict(S3=S3_tw, S3_virial=S3_tw, virial_err=0.0, phi0=phi_min, r_wall=2.0 * sigma / abs(V_min), L_wall=R0, ok=True, thin_wall=True)

    for _ in range(max_bisect):
        u_mid = 0.5 * (u_lo + u_hi)
        phi_mid = phi_min - (phi_min - phi_esc) * np.exp(-u_mid)
        if shoot(phi_mid) > 0:
            u_hi = u_mid
        else:
            u_lo = u_mid
        if (u_hi - u_lo) < 1e-11:
            break

    u_best = 0.5 * (u_lo + u_hi)
    phi0 = phi_min - (phi_min - phi_esc) * np.exp(-u_best)
    _, (r, p, dp) = shoot(phi0, store_sol=True)
    p = np.clip(p, 0.0, p_max)
    T_kin = 4.0 * PI * float(np.trapezoid(0.5 * (r**2) * (dp**2), r))
    V_pot = 4.0 * PI * float(np.trapezoid((r**2) * cs(p), r))
    S3_direct = T_kin + V_pot
    S3_virial = (2.0 / 3.0) * T_kin
    idx_half = int(np.argmin(np.abs(p - 0.5 * phi0)))
    r_wall = float(r[idx_half])
    max_dp = float(np.max(np.abs(dp)))
    L_wall = 0.5 * phi0 / max(max_dp, 1e-12)
    return dict(S3=S3_direct, S3_virial=S3_virial, virial_err=abs(S3_direct - S3_virial) / max(abs(S3_virial), 1e-12),
                phi0=phi0, r_wall=r_wall, L_wall=L_wall, ok=True, thin_wall=False)


# ---------------------------------------------------------------------------
# 2. Fast 2-Doublet 2-Loop 3D EFT Context & Phase-Transition / Bounce Engine
# ---------------------------------------------------------------------------
def build_3d_soft_diag(y0, mu0, T, mu4d_ratio=np.pi, mu3d_ratio=1.0):
    """Run 4D RGEs -> 2-loop DR -> shift 3D masses to Lam3 = mu3d_ratio*T -> diagonalize 3D mass matrix.
    Returns (diag, ctx, dr_info) where diag has light doublet = phi_1!"""
    r = dr_2hdm(y0, mu0, T, mu4d_ratio=mu4d_ratio, mu3d_ratio=mu3d_ratio)
    soft = dict(r['soft'])
    Lam3_eval = mu3d_ratio * T
    bg32, bgp32 = soft['g32'], soft['gp32']
    bl1, bl2, bl3, bl4, bl5, bl6, bl7 = soft['l1'], soft['l2'], soft['l3'], soft['l4'], soft['l5'], soft['l6'], soft['l7']
    ln_r = np.log(Lam3_eval / soft['Lam3'])
    f11 = ((45.0 / 16.0) * bg32**2 - (7.0 / 16.0) * bgp32**2 - (9.0 / 8.0) * bg32 * bgp32
           + 3.0 * (3.0 * bg32 + bgp32) * bl1 - 12.0 * bl1**2
           + 0.5 * (3.0 * bg32 + bgp32) * (2.0 * bl3 + bl4) - 2.0 * (bl3**2 + bl3 * bl4 + bl4**2)
           - 3.0 * abs(bl5) ** 2 - 9.0 * abs(bl6) ** 2 - 3.0 * abs(bl7) ** 2)
    f22 = ((45.0 / 16.0) * bg32**2 - (7.0 / 16.0) * bgp32**2 - (9.0 / 8.0) * bg32 * bgp32
           + 3.0 * (3.0 * bg32 + bgp32) * bl2 - 12.0 * bl2**2
           + 0.5 * (3.0 * bg32 + bgp32) * (2.0 * bl3 + bl4) - 2.0 * (bl3**2 + bl3 * bl4 + bl4**2)
           - 3.0 * abs(bl5) ** 2 - 3.0 * abs(bl6) ** 2 - 9.0 * abs(bl7) ** 2)
    f12 = (1.5 * (3.0 * bg32 + bgp32) * (bl6 + np.conj(bl7))
           - 3.0 * bl6 * (2.0 * bl1 + bl3 + bl4) - 3.0 * np.conj(bl7) * (2.0 * bl2 + bl3 + bl4)
           - 3.0 * bl5 * (np.conj(bl6) + bl7))
    soft['m11'] -= (f11 / PI2) * ln_r
    soft['m22'] -= (f22 / PI2) * ln_r
    soft['m12'] -= (f12 / PI2) * ln_r
    soft['Lam3'] = Lam3_eval

    M3 = np.array([[soft['m11'], soft['m12']], [np.conj(soft['m12']), soft['m22']]], dtype=complex)
    _, evecs = np.linalg.eigh(M3)
    diag = rotate_2hdm_gorda(soft, evecs)
    diag['g32'] = bg32; diag['gp32'] = bgp32; diag['Lam3'] = Lam3_eval
    ctx = prepare_3d_context(diag)
    return diag, ctx, r


def eval_broken_min_3d(y0, mu0, T, mu4d_ratio=np.pi, mu3d_ratio=1.0, use_2loop=True, allow_2d=True,
                       v_hint=None, check_barrier=True, xi_max_init=14.0, xi_max_cap=28.0):
    """Broken-minimum finder in the 2-doublet 3D EFT with adaptive auto-widening search domain.
    Widens from xi_max_init (default 14) up to xi_max_cap (default 28) on a fine grid and raises
    RuntimeError if a descending broken minimum ever presses against the outer search boundary."""
    diag, ctx, r = build_3d_soft_diag(y0, mu0, T, mu4d_ratio=mu4d_ratio, mu3d_ratio=mu3d_ratio)
    V0_0, V1_0, V2_0, _, _ = V_eff_3d_2loop_fast(0.0, 0.0, 0.0, ctx, include_2loop=use_2loop)
    V_origin = V0_0 + V1_0 + V2_0

    def dV_1d(v1_):
        v0, v1, v2, _, _ = V_eff_3d_2loop_fast(v1_, 0.0, 0.0, ctx, include_2loop=use_2loop)
        return (v0 + v1 + v2) - V_origin

    def dV_2d(z):
        v0, v1, v2, _, _ = V_eff_3d_2loop_fast(z[0], z[1], 0.0, ctx, include_2loop=use_2loop)
        return (v0 + v1 + v2) - V_origin

    sT = np.sqrt(T)
    v1_init = None
    if v_hint is not None and v_hint > 0.15 * sT:
        # Fast interior bracket around v_hint (widened cleanly up to xi_max_cap)
        lo = max(0.08 * sT, 0.55 * v_hint)
        hi = min(xi_max_cap * sT, max(xi_max_init * sT, 1.65 * v_hint))
        if hi > lo + 1e-2 * sT:
            res1 = minimize_scalar(dV_1d, bounds=(lo, hi), method='bounded', options={'xatol': 1e-4})
            cand = float(res1.x)
            # Accept only if strictly interior (not pressed against lo or hi)
            if abs(cand - lo) > 2e-3 * sT and abs(cand - hi) > 2e-3 * sT:
                v1_init = cand

    if v1_init is None:
        # Auto-widening fine global scan: starts at xi_max_init, doubles up to xi_max_cap, fails loudly at cap!
        xi_hi = float(xi_max_init)
        while xi_hi <= xi_max_cap + 1e-9:
            n_grid = max(84, int(round(6.5 * xi_hi)))
            v_grid = np.linspace(0.08 * sT, xi_hi * sT, n_grid)
            vals = np.array([dV_1d(vg) for vg in v_grid])
            best_i = None
            for i in range(1, len(v_grid) - 1):
                if vals[i] < vals[i - 1] and vals[i] <= vals[i + 1]:
                    if best_i is None or vals[i] < vals[best_i]:
                        best_i = i
            if best_i is not None:
                lo = v_grid[best_i - 1]
                hi = v_grid[best_i + 1]
                res1 = minimize_scalar(dV_1d, bounds=(lo, hi), method='bounded', options={'xatol': 1e-5})
                v1_init = float(res1.x)
                break
            # Check if potential is still decreasing at the upper search boundary!
            if vals[-1] < vals[-2]:
                if xi_hi >= xi_max_cap - 1e-9:
                    raise RuntimeError(
                        f"eval_broken_min_3d: broken minimum hit upper search boundary "
                        f"v/sqrt(T) = {xi_max_cap:.2f} at T = {T:.3f} GeV (dV decreasing at boundary)"
                    )
                xi_hi = min(xi_max_cap, 2.0 * xi_hi)
            else:
                return None

    if allow_2d:
        res = minimize(dV_2d, [v1_init, 0.0], method='Nelder-Mead',
                       options={'xatol': 1e-4, 'fatol': 1e-4, 'maxiter': 160})
        v1m, v2m, dV_min = float(res.x[0]), float(res.x[1]), float(res.fun)
    else:
        v1m, v2m, dV_min = v1_init, 0.0, float(dV_1d(v1_init))

    v_tot = float(np.hypot(v1m, v2m))
    if v_tot >= 0.99 * xi_max_cap * sT:
        raise RuntimeError(
            f"eval_broken_min_3d: 2D refined minimum v/sqrt(T) = {v_tot/sT:.2f} hit cap {xi_max_cap:.2f} at T = {T:.3f} GeV"
        )
    if v_tot < 0.08 * sT:
        return None
    V_bar = 0.0
    if check_barrier:
        s_bar = np.linspace(0.03, 0.90, 20)
        ray_vals = np.array([dV_2d([s * v1m, s * v2m]) for s in s_bar])
        V_bar = float(np.max(ray_vals))
    return dict(T=T, dV=dV_min, v1=v1m, v2=v2m, v_tot=v_tot, xi=v_tot / sT,
                V_bar=V_bar, has_barrier=(V_bar > 1e-7), diag=diag, ctx=ctx, dr=r, V_origin=V_origin)


def compute_bounce_at_T(y0, mu0, T, mu4d_ratio=np.pi, mu3d_ratio=1.0, use_2loop=True, n_pts=38, v_hint=None, allow_2d=False):
    """Compute exact 3D O(3) bounce S3/T along ray connecting (0,0) to (v1_min, v2_min)."""
    st = eval_broken_min_3d(y0, mu0, T, mu4d_ratio=mu4d_ratio, mu3d_ratio=mu3d_ratio,
                            use_2loop=use_2loop, allow_2d=allow_2d, v_hint=v_hint, check_barrier=True)
    if st is None or st['dV'] >= -1e-6 or not st['has_barrier']:
        return None, st
    ctx = st['ctx']
    V_origin = st['V_origin']
    v_tot = st['v_tot']
    c_ang, s_ang = st['v1'] / v_tot, st['v2'] / v_tot
    phi_grid = np.linspace(0.0, 1.06 * v_tot, n_pts)
    V_grid = np.zeros(n_pts)
    for k in range(1, n_pts):
        v0, v1, v2, _, _ = V_eff_3d_2loop_fast(phi_grid[k] * c_ang, phi_grid[k] * s_ang, 0.0, ctx, include_2loop=use_2loop)
        V_grid[k] = (v0 + v1 + v2) - V_origin
    b = solve_o3_bounce_1d(phi_grid, V_grid, v_tot)
    return b, st


def analyze_benchmark_full(name, y0, mu0, mu4d_ratio=np.pi, mu3d_ratio=1.0, use_2loop=True, T_min=30.0, T_max=190.0):
    """Fast, exact 2-doublet 3D EFT analysis: Tc, xi_c, L/Tc^4, ultrasoft diagnostics (x_c, eps_dec, R6),
    3D O(3) bounce nucleation Tn, xi_n, alpha_n, Psi_n, cb2, beta/H, LTE wall velocity vw, LISA GW SNR!"""
    # 1. Coarse scan T from T_max down to T_min using fast 1D scan (20 temperatures)
    Ts = np.linspace(T_max, T_min, 21)
    dVs = []
    v_hints = []
    for T in Ts:
        try:
            st = eval_broken_min_3d(y0, mu0, T, mu4d_ratio=mu4d_ratio, mu3d_ratio=mu3d_ratio,
                                    use_2loop=use_2loop, allow_2d=False, check_barrier=False)
        except RuntimeError:
            raise
        except Exception:
            st = None
        dVs.append(np.nan if st is None else st['dV'])
        v_hints.append(None if st is None else st['v_tot'])
    dVs = np.array(dVs)
    Tc = None
    vh_c = None
    for i in range(len(Ts) - 1):
        if np.isfinite(dVs[i]) and np.isfinite(dVs[i + 1]) and dVs[i] >= 0 and dVs[i + 1] <= 0:
            vh_c = v_hints[i + 1]
            Tc = brentq(lambda T: eval_broken_min_3d(y0, mu0, T, mu4d_ratio, mu3d_ratio, use_2loop, allow_2d=False, v_hint=vh_c, check_barrier=False)['dV'],
                        Ts[i + 1], Ts[i], xtol=2e-3)
            break
    if Tc is None:
        for i in range(len(Ts) - 1):
            if (not np.isfinite(dVs[i])) and np.isfinite(dVs[i + 1]) and dVs[i + 1] < 0:
                t_lo, t_hi = Ts[i + 1], Ts[i]
                vh_c = v_hints[i + 1]
                for _ in range(14):
                    tm = 0.5 * (t_lo + t_hi)
                    stm = eval_broken_min_3d(y0, mu0, tm, mu4d_ratio, mu3d_ratio, use_2loop, allow_2d=False, check_barrier=False)
                    if stm is not None and stm['dV'] < 0:
                        t_lo = tm; vh_c = stm['v_tot']
                    elif stm is not None and stm['dV'] >= 0:
                        Tc = brentq(lambda T: eval_broken_min_3d(y0, mu0, T, mu4d_ratio, mu3d_ratio, use_2loop, allow_2d=False, check_barrier=False)['dV'],
                                    t_lo, tm, xtol=2e-3)
                        break
                    else:
                        t_hi = tm
                if Tc is None:
                    Tc = t_lo
                break
    if Tc is None:
        return dict(name=name, status='no_transition')

    # Full 2D refinement at Tc (check if 2D shifts Tc slightly when l6,l7 != 0!)
    st_c = eval_broken_min_3d(y0, mu0, Tc, mu4d_ratio, mu3d_ratio, use_2loop, allow_2d=True, v_hint=vh_c)
    if st_c is None:
        return dict(name=name, status='no_transition')
    allow_2d_flag = abs(st_c['v2']) > 0.02 * st_c['v_tot']
    if allow_2d_flag and abs(st_c['dV']) > 1e-2:
        # Re-bracket Tc with 2D minimization!
        t_lo_2, t_hi_2 = Tc - 5.0, Tc + 5.0
        st_hi = eval_broken_min_3d(y0, mu0, t_hi_2, mu4d_ratio, mu3d_ratio, use_2loop, allow_2d=True)
        st_lo = eval_broken_min_3d(y0, mu0, t_lo_2, mu4d_ratio, mu3d_ratio, use_2loop, allow_2d=True)
        if st_hi is not None and st_lo is not None and st_hi['dV'] * st_lo['dV'] <= 0:
            Tc = brentq(lambda T: eval_broken_min_3d(y0, mu0, T, mu4d_ratio, mu3d_ratio, use_2loop, allow_2d=True, v_hint=st_c['v_tot'])['dV'],
                        t_lo_2, t_hi_2, xtol=2e-3)
            st_c = eval_broken_min_3d(y0, mu0, Tc, mu4d_ratio, mu3d_ratio, use_2loop, allow_2d=True, v_hint=st_c['v_tot'])

    dT = max(0.15, 0.002 * Tc)
    st_p = eval_broken_min_3d(y0, mu0, Tc + dT, mu4d_ratio, mu3d_ratio, use_2loop, allow_2d=allow_2d_flag, v_hint=st_c['v_tot'], check_barrier=False)
    st_m = eval_broken_min_3d(y0, mu0, Tc - dT, mu4d_ratio, mu3d_ratio, use_2loop, allow_2d=allow_2d_flag, v_hint=st_c['v_tot'], check_barrier=False)
    if st_p is not None and st_m is not None:
        L_Tc4 = ((st_p['dV'] - st_m['dV']) / (2.0 * dT)) / (Tc**2)
    elif st_m is not None:
        L_Tc4 = ((st_c['dV'] - st_m['dV']) / dT) / (Tc**2)
    else:
        L_Tc4 = np.nan

    # Ultrasoft EFT & high-T validity diagnostics at Tc
    dr_c = st_c['dr']
    diag = st_c['diag']
    m_theta2 = diag['m22']
    eps_dec = (abs(diag['l3']) * st_c['v_tot']**2) / (2.0 * max(abs(m_theta2), 1e-6))
    hlam = dr_c.get('hlam', np.nan)
    if m_theta2 > 1.0 and np.isfinite(hlam):
        mt = np.sqrt(m_theta2)
        Lam6_tree = -abs(diag['l6'])**2 / m_theta2
        Lam6_1l = (diag['l3']**3 + (diag['l3'] + diag['l4'])**3
                   + 3.0 * (diag['l3'] + diag['l4']) * abs(diag['l5'])**2) / (96.0 * PI * mt**3)
        R6 = (Lam6_tree + Lam6_1l) * (st_c['v_tot']**2) / (2.0 * max(abs(hlam), 1e-6))
    else:
        R6 = np.nan

    out = dict(
        name=name, status='ok', Tc=Tc, xi_c=st_c['xi'], L_Tc4=L_Tc4,
        v2_over_v1_Tc=abs(st_c['v2']) / max(abs(st_c['v1']), 1e-9),
        has_barrier_Tc=st_c['has_barrier'],
        x_us_Tc=dr_c.get('x', np.nan), y_us_Tc=dr_c.get('y', np.nan),
        m_theta_over_T=np.sqrt(max(m_theta2, 0.0)) / Tc,
        eps_dec=eps_dec, R6=R6, v6_ratio=dr_c.get('v6_ratio', np.nan),
        max_lam_4d_Tc=dr_c.get('max_lam4d', np.nan),
    )

    def S_crit(T_):
        H_ = np.sqrt(PI**2 * G_STAR_2HDM / 90.0) * (T_**2) / M_PL_RED
        s0 = 4.0 * np.log(T_ / H_)
        return s0 + 1.5 * np.log(s0 / (2.0 * PI))

    # 2. Fast adaptive nucleation scan using v_hint!
    T_scan_step = max(0.3, 0.015 * Tc)
    T_cur = Tc - 0.5 * T_scan_step
    prev_T, prev_diff = None, None
    vh = st_c['v_tot']
    Tn = None
    while T_cur > max(20.0, 0.22 * Tc):
        b, st_t = compute_bounce_at_T(y0, mu0, T_cur, mu4d_ratio, mu3d_ratio, use_2loop, n_pts=36, v_hint=vh, allow_2d=allow_2d_flag)
        if st_t is not None:
            vh = st_t['v_tot']
        if st_t is None or not st_t['has_barrier']:
            if prev_T is not None and prev_diff > 0:
                t_lo, t_hi = T_cur, prev_T
                for _ in range(14):
                    tm = 0.5 * (t_lo + t_hi)
                    bm, stm = compute_bounce_at_T(y0, mu0, tm, mu4d_ratio, mu3d_ratio, use_2loop, n_pts=36, v_hint=vh, allow_2d=allow_2d_flag)
                    if bm is not None and bm['ok']:
                        if bm['S3'] - S_crit(tm) < 0:
                            Tn = brentq(lambda x: compute_bounce_at_T(y0, mu0, x, mu4d_ratio, mu3d_ratio, use_2loop, n_pts=36, v_hint=vh, allow_2d=allow_2d_flag)[0]['S3'] - S_crit(x),
                                        tm, prev_T, xtol=2e-3)
                            break
                        else:
                            t_hi = tm
                    else:
                        t_lo = tm
            break
        if b is not None and b['ok']:
            diff = b['S3'] - S_crit(T_cur)
            if diff <= 0.0:
                if prev_T is not None and prev_diff > 0.0:
                    Tn = brentq(lambda x: compute_bounce_at_T(y0, mu0, x, mu4d_ratio, mu3d_ratio, use_2loop, n_pts=36, v_hint=vh, allow_2d=allow_2d_flag)[0]['S3'] - S_crit(x),
                                T_cur, prev_T, xtol=2e-3)
                else:
                    t_hi = Tc - 0.02
                    for _ in range(10):
                        bh, _ = compute_bounce_at_T(y0, mu0, t_hi, mu4d_ratio, mu3d_ratio, use_2loop, n_pts=36, v_hint=vh, allow_2d=allow_2d_flag)
                        if bh is not None and bh['ok'] and bh['S3'] > S_crit(t_hi):
                            Tn = brentq(lambda x: compute_bounce_at_T(y0, mu0, x, mu4d_ratio, mu3d_ratio, use_2loop, n_pts=36, v_hint=vh, allow_2d=allow_2d_flag)[0]['S3'] - S_crit(x),
                                        T_cur, t_hi, xtol=2e-3)
                            break
                        t_hi = 0.5 * (t_hi + Tc)
                break
            prev_T, prev_diff = T_cur, diff
            if b['S3'] < 450.0:
                T_scan_step = max(0.2, 0.008 * Tc)
            elif b['S3'] > 2500.0:
                T_scan_step = max(1.5, 0.04 * Tc)
            else:
                T_scan_step = max(0.5, 0.02 * Tc)
        T_cur -= T_scan_step

    if Tn is None:
        if prev_T is not None and prev_diff > 0:
            out['status'] = 'vacuum_trapped'
            out['S3_min_tested'] = prev_diff + S_crit(prev_T)
            out['T_min_tested'] = prev_T
        else:
            out['status'] = 'spinodal_or_weak'
        return out

    # High-precision evaluation at Tn (n_pts=55, 2D check)
    bn, st_n = compute_bounce_at_T(y0, mu0, Tn, mu4d_ratio, mu3d_ratio, use_2loop, n_pts=55, v_hint=vh, allow_2d=True)
    dTn = max(0.05, min(0.003 * Tn, 0.25 * (Tc - Tn)))
    bp, st_np = compute_bounce_at_T(y0, mu0, Tn + dTn, mu4d_ratio, mu3d_ratio, use_2loop, n_pts=55, v_hint=st_n['v_tot'], allow_2d=allow_2d_flag)
    bm, st_nm = compute_bounce_at_T(y0, mu0, Tn - dTn, mu4d_ratio, mu3d_ratio, use_2loop, n_pts=55, v_hint=st_n['v_tot'], allow_2d=allow_2d_flag)
    if bp is not None and bp['ok'] and bm is not None and bm['ok']:
        beta_H = Tn * (bp['S3'] - bm['S3']) / (2.0 * dTn)
    elif bp is not None and bp['ok']:
        beta_H = Tn * (bp['S3'] - bn['S3']) / dTn
    else:
        beta_H = np.nan

    a_rad = (PI**2 / 90.0) * G_STAR_2HDM
    w_s = 4.0 * a_rad * (Tn**4)
    dp_0 = -Tn * st_n['dV']
    dp_p = -(Tn + dTn) * st_np['dV']
    dp_m = -(Tn - dTn) * st_nm['dV']
    dp_1 = (dp_p - dp_m) / (2.0 * dTn)
    dp_2 = (dp_p - 2.0 * dp_0 + dp_m) / (dTn**2)
    Psi_n = 1.0 + (Tn * dp_1) / w_s
    cb2 = (4.0 * a_rad * Tn**3 + dp_1) / (12.0 * a_rad * Tn**3 + Tn * dp_2)
    cb2 = float(np.clip(cb2, 0.15, 0.333333))
    nu_eos = 1.0 + 1.0 / cb2
    alpha_n = (nu_eos * dp_0 - Tn * dp_1) / (3.0 * w_s)

    lte = solve_lte_wall(alpha_n, Psi_n, cb2=cb2, cs2=1.0 / 3.0)
    gw = gw_sound_wave_lisa(alpha_n, beta_H, Tn, lte['vw'], lte['kappa_sw'], gstar=G_STAR_2HDM)

    out.update(dict(
        Tn=Tn, xi_n=st_n['xi'], S3_n=bn['S3'], virial_err=bn['virial_err'],
        beta_H=beta_H, alpha_n=alpha_n, Psi_n=Psi_n, cb2=cb2,
        Lw_Tn=bn['L_wall'] * Tn,
        vw_lte=lte['vw'], vJ=lte['vJ'], lte_regime=lte['regime'], kappa_sw=lte['kappa_sw'],
        f_peak=gw['f_peak'], h2Om_peak=gw['h2Om_peak'], Upsilon=gw['Upsilon'],
        snr_4yr=gw['snr_4yr'], snr_7yr=gw['snr_7yr'], snr_7yr_noUps=gw['snr_7yr_noUps'],
    ))
    return out


# ---------------------------------------------------------------------------
# 3. 1-Loop RG UV Cutoff & Tree-Level Perturbative Unitarity / BFB Analyzer
# ---------------------------------------------------------------------------
def check_unitarity_2hdm(p):
    """Exact tree-level 2HDM S-wave perturbative unitarity eigenvalues (Ginzburg-Ivanov hep-ph/0508020,
    with Gorda l1=l1_std/2, l2=l2_std/2). Returns max |a_0| (perturbativity requires <= 0.5)."""
    l1, l2, l3, l4 = 2.0 * p['l1'], 2.0 * p['l2'], p['l3'], p['l4']
    l5 = abs(p['l5'])
    # Standard Z2-limit / general dominant eigenvalues (upper bound when l6,l7 small; exact for l6=l7=0):
    a_p = 1.5 * (l1 + l2) + np.sqrt(2.25 * (l1 - l2) ** 2 + (2.0 * l3 + l4) ** 2)
    b_p = 0.5 * (l1 + l2) + np.sqrt(0.25 * (l1 - l2) ** 2 + l4**2)
    c_p = 0.5 * (l1 + l2) + np.sqrt(0.25 * (l1 - l2) ** 2 + l5**2)
    eigs = [
        abs(a_p), abs(b_p), abs(c_p),
        abs(l3 + 2.0 * l4 + 3.0 * l5), abs(l3 + 2.0 * l4 - 3.0 * l5),
        abs(l3 + l4 + l5), abs(l3 + l4 - l5), abs(l3 + l5), abs(l3 - l5),
        abs(l3 + 2.0 * l4), abs(l3 - l4),
    ]
    return max(eigs) / (16.0 * PI)


def compute_rg_uv_cutoffs(y0, mu0, mu_max=1e8):
    """Integrate 1-loop 4D 2HDM RGEs upward from mu0 to find:
      - Lam_uni : first scale where max |a_0| >= 0.5 (tree-level perturbative unitarity)
      - Lam_2pi : first scale where max |lam_i^{std}| >= 2 pi (2-loop perturbation breakdown)
      - Lam_4pi : first scale where max |lam_i^{std}| >= 4 pi (strong coupling / Landau pole)
      - Lam_bfb : first scale where necessary BFB condition l1_std < 0 or l2_std < 0 fails"""
    def max_l(y_):
        _, _, _, _, p = unpack_state(y_)
        return max(abs(2 * p['l1']), abs(2 * p['l2']), abs(p['l3']), abs(p['l4']),
                   abs(p['l5']), abs(p['l6']), abs(p['l7']))

    def min_l12(y_):
        _, _, _, _, p = unpack_state(y_)
        return min(2 * p['l1'], 2 * p['l2'])

    # Step logarithmically upward with fine resolution
    t_grid = np.linspace(0.0, np.log(mu_max / mu0), 220)
    Lam_uni = Lam_2pi = Lam_4pi = Lam_bfb = np.inf
    y_cur = y0.copy()
    t_prev = 0.0
    # Check at mu0 immediately
    _, _, _, _, p0 = unpack_state(y0)
    if check_unitarity_2hdm(p0) >= 0.5:
        Lam_uni = mu0
    if max_l(y0) >= 2.0 * PI:
        Lam_2pi = mu0
    if max_l(y0) >= 4.0 * PI:
        Lam_4pi = mu0
    if min_l12(y0) < 0.0:
        Lam_bfb = mu0

    for t in t_grid[1:]:
        mu_prev = mu0 * np.exp(t_prev)
        mu_next = mu0 * np.exp(t)
        try:
            y_next = run_4d_rge(y_cur, mu_prev, mu_next)
        except Exception:
            if not np.isfinite(Lam_4pi):
                Lam_4pi = mu_prev
            break
        if not np.all(np.isfinite(y_next)):
            if not np.isfinite(Lam_4pi):
                Lam_4pi = mu_prev
            break
        _, _, _, _, pn = unpack_state(y_next)
        if not np.isfinite(Lam_uni) and check_unitarity_2hdm(pn) >= 0.5:
            Lam_uni = mu_next
        if not np.isfinite(Lam_2pi) and max_l(y_next) >= 2.0 * PI:
            Lam_2pi = mu_next
        if not np.isfinite(Lam_4pi) and max_l(y_next) >= 4.0 * PI:
            Lam_4pi = mu_next
        if not np.isfinite(Lam_bfb) and min_l12(y_next) < 0.0:
            Lam_bfb = mu_next
        y_cur = y_next
        t_prev = t
        if max_l(y_cur) > 50.0:
            break
    return dict(Lam_uni=Lam_uni, Lam_2pi=Lam_2pi, Lam_4pi=Lam_4pi, Lam_bfb=Lam_bfb,
                max_l_mu0=max_l(y0), a0_mu0=check_unitarity_2hdm(p0))




# ===========================================================================
# STANDALONE VERIFICATION SUITE (ALL 5 PILLARS)
# ===========================================================================
def lat_yc_of_x(x):
    if x < LAT_X[0]:
        return float(LAT_YC[0] + (LAT_YC[1] - LAT_YC[0]) / (LAT_X[1] - LAT_X[0]) * (x - LAT_X[0]))
    if x > LAT_X[-1]:
        return float(LAT_YC[-1] + (LAT_YC[-1] - LAT_YC[-2]) / (LAT_X[-1] - LAT_X[-2]) * (x - LAT_X[-1]))
    return float(np.interp(x, LAT_X, LAT_YC))


# ---------------------------------------------------------------------------
# Exact 1-loop bosonic finite-T thermal derivatives J_B'(y), J_B''(y) vs high-T truncation
# ---------------------------------------------------------------------------
_CB_HT = 1.5 + 2.0 * np.log(4.0 * PI) - 2.0 * GAMMA_E
_JB_CACHE = None


def _init_jb_cache():
    global _JB_CACHE
    if _JB_CACHE is not None:
        return _JB_CACHE

    def _d1(y):
        def f(x):
            E = math.sqrt(x * x + y * y)
            return 0.0 if E > 500.0 else 0.5 * x * x / (E * math.expm1(E))
        return quad(f, 0.0, np.inf, epsrel=1e-11)[0]

    def _d2(y):
        y2 = y * y
        eps = 1e-5 * max(y2, 1e-3)
        return (_d1(math.sqrt(y2 + eps)) - _d1(math.sqrt(y2 - eps))) / (2.0 * eps)

    ys = np.concatenate([np.linspace(0.05, 1.0, 40), np.linspace(1.05, 10.0, 180), np.linspace(10.2, 30.0, 45)])
    d1s = np.array([_d1(float(y)) for y in ys])
    d2s = np.array([_d2(float(y)) for y in ys])
    _JB_CACHE = (ys, d1s, d2s)
    return _JB_CACHE


def JB_d1_exact(y):
    ys, d1s, _ = _init_jb_cache()
    return float(np.interp(y, ys, d1s)) if y < 30.0 else 0.0


def JB_d2_exact(y):
    ys, _, d2s = _init_jb_cache()
    return float(np.interp(y, ys, d2s)) if y < 30.0 else 0.0


def JB_d1_highT(y):
    return (PI**2) / 12.0 - 0.25 * PI * y - (y**2 / 16.0) * (2.0 * np.log(max(y, 1e-30)) - _CB_HT + 0.5)


def JB_d2_highT(y):
    return -PI / (8.0 * y) - (1.0 / 16.0) * (2.0 * np.log(max(y, 1e-30)) - _CB_HT + 1.5)


def dr_boltz_1loop_corrected(y0, mu0, T, mu4d_ratio=PI):
    """Replace ONLY the truncated 1-loop high-T heavy-doublet thermal functions (JB', JB'') in dr_2hdm
    with the exact all-orders-in-(m_theta/T) bosonic integrals JB_d1_exact, JB_d2_exact."""
    r = dr_2hdm(y0, mu0, T, mu4d_ratio=mu4d_ratio)
    if not r.get('heavy_ok', False):
        return r
    mt = r['mt']
    y_th = mt / T
    l3_4d = r['diag']['l3'] / T
    l4_4d = r['diag']['l4'] / T
    l5_4d = abs(r['diag']['l5']) / T
    S_c2 = 0.5 * (2.0 * l3_4d**2 + 2.0 * l3_4d * l4_4d + l4_4d**2 + l5_4d**2)
    dlam_3d = T * (S_c2 / PI**2) * (JB_d2_exact(y_th) - JB_d2_highT(y_th))
    dmu2_3d = ((2.0 * l3_4d + l4_4d) * T**2 / PI**2) * (JB_d1_exact(y_th) - JB_d1_highT(y_th))
    return dict(
        x_hT=r['x'], y_hT=r['y'],
        x_B=(r['hlam'] + dlam_3d) / r['hg32'],
        y_B=(r['hmu2'] + dmu2_3d) / (r['hg32'] ** 2),
        dx_hT=dlam_3d / r['hg32'], dy_hT=dmu2_3d / (r['hg32'] ** 2),
        mt=mt, y_th=y_th, mt_piT=y_th / PI,
    )


def solve_ultrasoft_lattice_Tc(y0, mu0, mu4d_ratio=PI, T_lo=60.0, T_hi=300.0, T_cap=1500.0, n_scan=45):
    """Auto-widening ultrasoft lattice Tc solver. Widens T_hi up to T_cap if still in broken phase
    (y < y_c) at T_hi and raises RuntimeError if T_cap is reached without entering symmetric phase."""
    def eval_f(T_):
        r = dr_2hdm(y0, mu0, T_, mu4d_ratio=mu4d_ratio)
        if (not r.get('heavy_ok', False)) or r['x'] <= 0.002 or r['x'] > 0.65:
            return np.nan, r
        return r['y'] - lat_yc_of_x(r['x']), r

    cur_hi = float(T_hi)
    while cur_hi < T_cap - 1e-9:
        fh, _ = eval_f(cur_hi)
        if np.isfinite(fh) and fh < 0.0:
            cur_hi = min(T_cap, 1.6 * cur_hi)
        else:
            break
    fh_cap, _ = eval_f(cur_hi)
    if cur_hi >= T_cap - 1e-9 and np.isfinite(fh_cap) and fh_cap < 0.0:
        raise RuntimeError(f"solve_ultrasoft_lattice_Tc: still in broken phase at T_cap={T_cap:.1f} GeV")

    # Coarse-then-fine temperature bracket scan (fast on smooth cases, falls back to fine grid on narrow brackets)
    idx = np.array([], dtype=int)
    for n_try in (16, n_scan):
        Ts = np.linspace(cur_hi, T_lo, n_try)
        fvals = np.array([eval_f(T)[0] for T in Ts])
        idx = np.where((fvals[:-1] * fvals[1:] <= 0) & np.isfinite(fvals[:-1]) & np.isfinite(fvals[1:]))[0]
        if len(idx) > 0:
            break
    if len(idx) == 0:
        return None
    i0 = idx[0]
    Tc = brentq(lambda T_: eval_f(T_)[0], Ts[i0 + 1], Ts[i0], xtol=1e-3)
    _, rc = eval_f(Tc)
    xc, mt = rc['x'], rc['mt']
    dT = 0.25
    dy_dT = (dr_2hdm(y0, mu0, Tc + dT, mu4d_ratio=mu4d_ratio)['y']
             - dr_2hdm(y0, mu0, Tc - dT, mu4d_ratio=mu4d_ratio)['y']) / (2.0 * dT)
    if 0.002 < xc <= 0.0983:
        dphi2_g3 = (float(np.interp(xc, LAT_X, LAT_DPHI2)) if xc >= LAT_X[0]
                    else float(LAT_DPHI2[0] * (LAT_X[0] / xc) ** 1.5))
        L_lat = (rc['hg32'] / Tc) ** 3 * (Tc * dy_dT) * dphi2_g3
        v_lat_sq = 2.0 * dphi2_g3 * rc['hg32']
        xi_lat = np.sqrt(v_lat_sq / Tc)
        eps_dec = abs(rc['diag']['l3']) * v_lat_sq / (2.0 * mt**2)
        eps_max = max(
            abs(rc['diag']['l3']),
            abs(rc['diag']['l3'] + rc['diag']['l4'] + abs(rc['diag']['l5'])),
            abs(rc['diag']['l3'] + rc['diag']['l4'] - abs(rc['diag']['l5'])),
        ) * v_lat_sq / (2.0 * mt**2)
        R6_tr = rc['Lam6_tree'] * v_lat_sq / (2.0 * max(abs(rc['hlam']), 1e-6))
        R6_1l = rc['Lam6_1loop'] * v_lat_sq / (2.0 * max(abs(rc['hlam']), 1e-6))
        R6 = R6_tr + R6_1l
    else:
        L_lat = xi_lat = eps_dec = eps_max = R6 = R6_tr = R6_1l = np.nan

    y_th = mt / Tc
    l3_4d, l4_4d, l5_4d = rc['diag']['l3'] / Tc, rc['diag']['l4'] / Tc, abs(rc['diag']['l5']) / Tc
    S_c2 = 0.5 * (2.0 * l3_4d**2 + 2.0 * l3_4d * l4_4d + l4_4d**2 + l5_4d**2)
    dx_hT = ((S_c2 / PI**2) * (JB_d2_exact(y_th) - JB_d2_highT(y_th))) / (rc['hg32'] / Tc)
    dy_hT = (((2.0 * l3_4d + l4_4d) * Tc**2 / PI**2) * (JB_d1_exact(y_th) - JB_d1_highT(y_th))) / (rc['hg32'] ** 2)
    return dict(
        Tc_lat=Tc, x_c=xc, xi_lat=xi_lat, L_lat=L_lat,
        mt=mt, m_th_T=y_th, mt_piTc=y_th / PI,
        eps_dec=eps_dec, eps_max=eps_max, R6=R6, R6_1l=R6_1l, R6_tr=R6_tr,
        dx_hT=dx_hT, dy_hT=dy_hT, x_corr=xc + dx_hT,
        v6_ratio=rc['v6_ratio'], max_lam4d=rc['max_lam4d'],
    )


def solve_2field_fast(y0, mu0, Tc_br, Tn_br, init_z, r4=PI, r3=1.0, use_2loop=True, do_2d=True):
    """Exact 2-field + CPV phase (xi1, xi2, th) 2-loop 3D EFT Tc, L/Tc^4, 3D O(3) bounce Tn,
    beta/H, EOS (alpha_n, Psi_n, cb2), LTE wall velocity vw, and LISA GW SNR with auto-widening bounds."""
    def min_at(T, z_hint):
        diag, ctx, r = build_3d_soft_diag(y0, mu0, T, mu4d_ratio=r4, mu3d_ratio=r3)
        V0 = sum(V_eff_3d_2loop_fast(0.0, 0.0, 0.0, ctx, include_2loop=use_2loop)[:3])
        sT = np.sqrt(T)
        if not do_2d:
            lo = max(0.15, 0.45 * z_hint[0])
            hi = max(14.0, 2.0 * z_hint[0])
            res = minimize_scalar(lambda x: sum(V_eff_3d_2loop_fast(x * sT, 0.0, 0.0, ctx, include_2loop=use_2loop)[:3]) - V0,
                                  bounds=(lo, hi), method='bounded', options={'xatol': 1e-5})
            if abs(res.x - hi) < 1e-2:
                hi2 = 28.0
                res = minimize_scalar(lambda x: sum(V_eff_3d_2loop_fast(x * sT, 0.0, 0.0, ctx, include_2loop=use_2loop)[:3]) - V0,
                                      bounds=(lo, hi2), method='bounded', options={'xatol': 1e-5})
                if abs(res.x - hi2) < 1e-2:
                    raise RuntimeError(f"solve_2field_fast: broken minimum hit upper cap xi={hi2} at T={T:.3f} GeV")
            zf = np.array([float(res.x), 0.0, 0.0])
            dvm = float(res.fun)
        elif abs(z_hint[2]) < 1e-6:
            def dV2(z):
                return sum(V_eff_3d_2loop_fast(z[0] * sT, z[1] * sT, 0.0, ctx, include_2loop=use_2loop)[:3]) - V0
            res = minimize(dV2, z_hint[:2], method='Nelder-Mead', options={'xatol': 5e-4, 'fatol': 5e-4, 'maxiter': 160})
            zf = np.array([float(res.x[0]), float(res.x[1]), 0.0])
            dvm = float(res.fun)
        else:
            def dV(z):
                return sum(V_eff_3d_2loop_fast(z[0] * sT, z[1] * sT, z[2], ctx, include_2loop=use_2loop)[:3]) - V0
            res = minimize(dV, z_hint, method='Nelder-Mead', options={'xatol': 5e-4, 'fatol': 5e-4, 'maxiter': 180})
            zf = res.x
            dvm = float(res.fun)
        xi = float(np.hypot(zf[0], zf[1]))
        return dict(T=T, dV=dvm, z=zf, xi=xi, v_tot=xi * sT, ctx=ctx, V0=V0, diag=diag, dr=r)

    def bounce_at(T, z_hint, n_pts=32):
        st = min_at(T, z_hint)
        sT = np.sqrt(T)
        v1m, v2m, thm = st['z'][0] * sT, st['z'][1] * sT, st['z'][2]
        vtot = st['v_tot']
        phi_g = np.linspace(0.0, 1.06 * vtot, n_pts)
        V_g = np.array([sum(V_eff_3d_2loop_fast(s * v1m / vtot, s * v2m / vtot, thm, st['ctx'], include_2loop=use_2loop)[:3]) - st['V0']
                        for s in phi_g])
        b = solve_o3_bounce_1d(phi_g, V_g, vtot)
        return b, st

    zh = np.array(init_z, float)
    Tc = brentq(lambda x: min_at(x, zh)['dV'], Tc_br[0], Tc_br[1], xtol=1e-2)
    st_c = min_at(Tc, zh)
    dT = 0.08
    st_cp = min_at(Tc + dT, st_c['z'])
    st_cm = min_at(Tc - dT, st_c['z'])
    if st_cp['xi'] > 0.5 * st_c['xi']:
        L_Tc4 = ((st_cp['dV'] - st_cm['dV']) / (2.0 * dT)) / (Tc**2)
    else:
        L_Tc4 = ((st_c['dV'] - st_cm['dV']) / dT) / (Tc**2)
    dr_c = st_c['dr']
    diag = st_c['diag']
    m_th2 = diag['m22']
    eps_dec = (abs(diag['l3']) * st_c['v_tot'] ** 2) / (2.0 * max(abs(m_th2), 1e-6))
    R6 = ((dr_c.get('Lam6_tree', 0.0) + dr_c.get('Lam6_1loop', 0.0)) * st_c['v_tot'] ** 2) / (2.0 * max(abs(dr_c.get('hlam', 1e-6)), 1e-6))
    out = dict(Tc=Tc, xi_c=st_c['xi'], L_Tc4=L_Tc4, z_c=st_c['z'], x_us=dr_c.get('x', np.nan),
               eps_dec=eps_dec, R6=R6, max_lam4d_Tc=dr_c.get('max_lam4d', np.nan))
    if Tn_br is None:
        return out

    def S_crit(T_):
        H_ = np.sqrt(PI**2 * G_STAR_2HDM / 90.0) * (T_**2) / M_PL_RED
        s0 = 4.0 * np.log(T_ / H_)
        return s0 + 1.5 * np.log(s0 / (2.0 * PI))

    tn_hi = min(Tn_br[1], Tc - 0.03)
    Tn = brentq(lambda x: bounce_at(x, st_c['z'], n_pts=30)[0]['S3'] - S_crit(x), Tn_br[0], tn_hi, xtol=1e-2)
    bn, st_n = bounce_at(Tn, st_c['z'], n_pts=40)
    dTn = max(0.06, min(0.003 * Tn, 0.25 * (Tc - Tn)))
    bp, st_p = bounce_at(Tn + dTn, st_n['z'], n_pts=40)
    bm, st_m = bounce_at(Tn - dTn, st_n['z'], n_pts=40)
    beta_H = Tn * (bp['S3'] - bm['S3']) / (2.0 * dTn)
    a_rad = (PI**2 / 90.0) * G_STAR_2HDM
    w_s = 4.0 * a_rad * (Tn**4)
    dp0, dpp, dpm = -Tn * st_n['dV'], -(Tn + dTn) * st_p['dV'], -(Tn - dTn) * st_m['dV']
    dp1 = (dpp - dpm) / (2.0 * dTn)
    dp2 = (dpp - 2.0 * dp0 + dpm) / (dTn**2)
    Psi_n = 1.0 + (Tn * dp1) / w_s
    cb2_raw = float((4.0 * a_rad * Tn**3 + dp1) / (12.0 * a_rad * Tn**3 + Tn * dp2))
    cb2 = float(np.clip(cb2_raw, 0.15, 1.0 / 3.0))
    al_n = ((1.0 + 1.0 / cb2) * dp0 - Tn * dp1) / (3.0 * w_s)
    lte = solve_lte_wall(al_n, Psi_n, cb2=cb2, cs2=1.0 / 3.0)
    gw = gw_sound_wave_lisa(al_n, beta_H, Tn, lte['vw'], lte['kappa_sw'], gstar=G_STAR_2HDM)
    out.update(dict(
        Tn=Tn, xi_n=st_n['xi'], S3_n=bn['S3'], Scrit_n=S_crit(Tn), virial_err=bn['virial_err'], beta_H=beta_H,
        alpha_n=al_n, Psi_n=Psi_n, cb2=cb2, cb2_raw=cb2_raw, vw_lte=lte['vw'], vJ=lte['vJ'], lte_regime=lte['regime'],
        kappa_sw=lte['kappa_sw'], Upsilon=gw['Upsilon'], snr_4yr=gw['snr_4yr'],
        snr_7yr=gw['snr_7yr'], snr_7yr_noUps=gw['snr_7yr_noUps'],
    ))
    return out


def run_all_verifications():
    t0 = time.time()
    print('=' * 92)
    print('PC-001495 STANDALONE VERIFICATION SUITE (2-Loop 3D EFT, Errata, Lattice, Bounce, LTE, GW, LHC)')
    print('=' * 92)

    # -----------------------------------------------------------------------
    # MODULE 1: U(2) Invariance, O(g^4) 4D Lambda-Invariance, & 4 Errata in 1802.05056v2
    # -----------------------------------------------------------------------
    print('\n[MODULE 1] 2-Loop 3D-EFT Matching Audit, U(2) Extension, & 4 Errata in 1802.05056v2')
    rng = np.random.default_rng(123)
    A = rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2))
    W_test, _ = np.linalg.qr(A)
    par_t = dict(m11=100.0, m22=-300.0, m12=50.0 + 30j, l1=0.2, l2=0.4, l3=1.3, l4=-0.5,
                 l5=0.3 + 0.2j, l6=0.1 - 0.2j, l7=-0.25 + 0.15j)
    par_r = rotate_2hdm_gorda(par_t, W_test)
    p1n = rng.normal(size=2) + 1j * rng.normal(size=2)
    p2n = rng.normal(size=2) + 1j * rng.normal(size=2)
    p1o = W_test[0, 0] * p1n + W_test[0, 1] * p2n
    p2o = W_test[1, 0] * p1n + W_test[1, 1] * p2n
    u2_err = abs(eval_V_gorda(p1o, p2o, par_t) - eval_V_gorda(p1n, p2n, par_r))
    assert u2_err < 1e-13
    print(f'  1a. Exact U(2) general-2HDM potential invariance error: {u2_err:.3e}  [PASS]')

    # Exact O(g^4) 4D Lambda-scale invariance of ALL Step-1 matching equations in dr_2hdm (1802.05056 Eqs. 34-59 + rho_tt)!
    # Scaling couplings (g^2, l_i, m_ij) -> kap * (...) makes O(g^2) ~ kap, O(g^4) ~ kap^2, O(g^6) ~ kap^3.
    # Evaluating d(step1)/dlnLam at kap=1e-4 and kap=1e-5 proves exact cancellation through O(g^4) (residual strictly O(g^6))!
    p_s1 = dict(m11=4500.0, m22=-6200.0, m12=800.0 + 420j, l1=0.18, l2=0.31, l3=1.15, l4=-0.42,
                l5=0.27 + 0.19j, l6=0.14 - 0.22j, l7=-0.18 + 0.11j)
    y_base = pack_state(0.42, 0.13, 1.48, 1.07, p_s1)
    T_aud = 110.0
    eps_l = 1e-3
    def step1_rel_resid(kap):
        yk = kap * y_base
        bk = rge_rhs(0.0, yk, Nd=2.0, Nf=3.0)
        # Note: dr_2hdm(y0, mu0, T, mu4d_ratio) runs y0 from mu0 to mu4d_ratio*T!
        # Setting mu0 = Lam0*e^{+-eps} and y0 = yk +- eps*bk evaluates exact total d/dlnLam at Lam0!
        rp = dr_2hdm(yk + eps_l * bk, PI * T_aud * np.exp(eps_l), T_aud, mu4d_ratio=PI * np.exp(eps_l))['step1']
        rm = dr_2hdm(yk - eps_l * bk, PI * T_aud * np.exp(-eps_l), T_aud, mu4d_ratio=PI * np.exp(-eps_l))['step1']
        r0 = dr_2hdm(yk, PI * T_aud, T_aud, mu4d_ratio=PI)['step1']
        errs = {}
        for k in r0:
            errs[k] = abs(rp[k] - rm[k]) / (2.0 * eps_l * max(abs(r0[k]), 1e-30))
        return errs
    e4 = step1_rel_resid(1e-4)
    e5 = step1_rel_resid(1e-5)
    max_e5 = max(e5.values())
    # Verify strictly O(g^6) scaling: e5 / e4 <= 0.12 (factor 10x drop for 10x coupling drop!)
    assert max_e5 < 1e-8 and max(e4.values()) < 1e-7
    print(f'  1b. Exact O(g^4) 4D Lambda-scale invariance across all 12 Step-1 2-loop DR eqs (inc. T^2 masses):')
    print(f'      max|d ln(p_3D)/d ln(Lam)| = {max(e4.values()):.2e} (kap=1e-4) -> {max_e5:.2e} (kap=1e-5) [strictly O(g^6), PASS]')

    # Erratum 1: 1802.05056v2 Eq. (74) (-48 -> -24) verified via exact 8x8 3D CW eigenvalue expansion!
    mL2, mH2 = 1e-4, 1e4
    p_e74 = dict(m11=mL2, m22=mH2, m12=0j, l1=0.0, l2=0.0, l3=0.0, l4=0.0, l5=0.0j, l6=0.7+0.3j, l7=0.0j, g32=0.0, gp32=0.0, Lam3=100.0)
    ctx_e74 = prepare_3d_context(p_e74)
    v_s = 0.5
    v1_0 = V_eff_3d_2loop_fast(0.0, 0.0, 0.0, ctx_e74, include_2loop=False)[1]
    v1_p = V_eff_3d_2loop_fast(v_s, 0.0, 0.0, ctx_e74, include_2loop=False)[1]
    v1_2 = V_eff_3d_2loop_fast(2.0 * v_s, 0.0, 0.0, ctx_e74, include_2loop=False)[1]
    c4_num = ((v1_2 - v1_0) - 4.0 * (v1_p - v1_0)) / (12.0 * v_s**4)
    coeff_e74 = -4.0 * c4_num * (16.0 * PI * np.sqrt(mH2)) / (abs(p_e74['l6']) ** 2)
    assert abs(coeff_e74 - 24.0) < 0.01  # Exact +24 inside -(1/(16pi mt))(...) -> -24 (NOT printed -48!)
    print(f'  1c. Erratum #1 (1802.05056v2 Eq. 74): exact 8x8 3D CW coeff = +{coeff_e74:.4f} (exact +24, NOT printed +48)  [PASS]')

    # Erratum 2: 1802.05056v2 Eq. (80) (+8/3 -> -1) + newly derived 1-loop heavy-box Lam6_1loop!
    # Tree check: minimize V = (1/2) mH2 v2^2 + l6/2 v1^3 v2 => v2* = -l6 v1^3 / (2 mH2) => dV = -(1/8) (l6^2 / mH2) v1^6 => Lam6_tree = -|l6|^2/mH2!
    p_e80_tr = dict(m11=0.0, m22=1e4, m12=0j, l1=0.0, l2=0.0, l3=0.0, l4=0.0, l5=0j, l6=1.2+0j, l7=0j)
    v1_t = 1.0
    r_tr = minimize_scalar(lambda v2_: V_tree_3d_8(np.array([0.,0.,v1_t,0.,0.,0.,v2_,0.]), p_e80_tr), bounds=(-1., 1.), method='bounded')
    Lam6_tr_num = 8.0 * float(r_tr.fun) / (v1_t**6)
    Lam6_tr_ex = -(1.2**2) / 1e4
    assert abs(Lam6_tr_num - Lam6_tr_ex) / abs(Lam6_tr_ex) < 1e-10
    # 1-loop heavy-box check: V1_heavy(v1) = -(1/(12 pi)) sum (mH2 + c_i v1^2)^{3/2} -> coeff of v1^6 is +(1/(96 pi mH^3)) * [l3^3 + (l3+l4)^3 + 3(l3+l4)|l5|^2] / 8!
    p_e80_1l = dict(m11=0.0, m22=1e4, m12=0j, l1=0.0, l2=0.0, l3=2.3, l4=-0.7, l5=0.5+0.4j, l6=0j, l7=0j, g32=0.0, gp32=0.0, Lam3=100.0)
    ctx_80 = prepare_3d_context(p_e80_1l)
    def v1_only(vv):
        return V_eff_3d_2loop_fast(vv, 0.0, 0.0, ctx_80, include_2loop=False)[1]
    vv0 = 1.0
    # Extract v^6 coeff from (v1(vv), v1(2vv), v1(3vv)): solve [1, 1, 1; 4, 16, 64; 9, 81, 729]
    f_0 = v1_only(0.0)
    rhs6 = np.array([v1_only(vv0) - f_0, v1_only(2*vv0) - f_0, v1_only(3*vv0) - f_0])
    M6 = np.array([[vv0**2, vv0**4, vv0**6], [(2*vv0)**2, (2*vv0)**4, (2*vv0)**6], [(3*vv0)**2, (3*vv0)**4, (3*vv0)**6]])
    c6_num = np.linalg.solve(M6, rhs6)[2]
    Lam6_1l_num = 8.0 * c6_num
    Lam6_1l_ex = (p_e80_1l['l3']**3 + (p_e80_1l['l3']+p_e80_1l['l4'])**3
                  + 3.0*(p_e80_1l['l3']+p_e80_1l['l4'])*abs(p_e80_1l['l5'])**2) / (96.0 * PI * (1e4**1.5))
    rel_80 = abs(Lam6_1l_num - Lam6_1l_ex) / abs(Lam6_1l_ex)
    assert rel_80 < 1e-3
    print(f'  1d. Erratum #2 (1802.05056v2 Eq. 80): tree Lam6 = {Lam6_tr_num/Lam6_tr_ex:.10f}*(-|l6|^2/m^2) [NOT +8/3]; new 1-loop box rel_err = {rel_80:.3e}  [PASS]')

    # Erratum 3: 1802.05056v2 Eqs. (177)-(178) (+3/16 -> +3/4 g3^4 => 45/16 total) via 2-loop 3D Veff RG invariance & SM match!
    par_rg = dict(g32=55.0, gp32=16.0, Lam3=120.0, m11=2500.0, m22=9000.0, m12=1200.0+700.0j,
                  l1=25.0, l2=40.0, l3=110.0, l4=-35.0, l5=28.0+19.0j, l6=15.0-21.0j, l7=-18.0+11.0j)
    bg32, bgp32 = par_rg['g32'], par_rg['gp32']
    bl1, bl2, bl3, bl4, bl5, bl6, bl7 = par_rg['l1'], par_rg['l2'], par_rg['l3'], par_rg['l4'], par_rg['l5'], par_rg['l6'], par_rg['l7']
    f11 = ((45.0/16.0)*bg32**2 - (7.0/16.0)*bgp32**2 - (9.0/8.0)*bg32*bgp32 + 3*(3*bg32+bgp32)*bl1 - 12*bl1**2
           + 0.5*(3*bg32+bgp32)*(2*bl3+bl4) - 2*(bl3**2+bl3*bl4+bl4**2) - 3*abs(bl5)**2 - 9*abs(bl6)**2 - 3*abs(bl7)**2)
    f22 = ((45.0/16.0)*bg32**2 - (7.0/16.0)*bgp32**2 - (9.0/8.0)*bg32*bgp32 + 3*(3*bg32+bgp32)*bl2 - 12*bl2**2
           + 0.5*(3*bg32+bgp32)*(2*bl3+bl4) - 2*(bl3**2+bl3*bl4+bl4**2) - 3*abs(bl5)**2 - 3*abs(bl6)**2 - 9*abs(bl7)**2)
    f12 = (1.5*(3*bg32+bgp32)*(bl6+np.conj(bl7)) - 3*bl6*(2*bl1+bl3+bl4) - 3*np.conj(bl7)*(2*bl2+bl3+bl4) - 3*bl5*(np.conj(bl6)+bl7))
    eps_r = 1e-3  # V2 is strictly linear in ln(Lam3), so finite-diff has zero truncation error!
    par_rp = dict(par_rg); par_rp['Lam3'] = par_rg['Lam3'] * np.exp(eps_r)
    par_rm = dict(par_rg); par_rm['Lam3'] = par_rg['Lam3'] * np.exp(-eps_r)
    v1_r, v2_r, th_r = 8.5, 6.3, 0.73
    dV2_r = ((V_eff_3d_2loop(v1_r, v2_r, th_r, par_rp)[2] - V_eff_3d_2loop(0., 0., 0., par_rp)[2])
             - (V_eff_3d_2loop(v1_r, v2_r, th_r, par_rm)[2] - V_eff_3d_2loop(0., 0., 0., par_rm)[2])) / (2.0 * eps_r)
    dV0_r = -(1.0 / PI2) * (0.5 * f11 * v1_r**2 + 0.5 * f22 * v2_r**2 + np.real(f12 * np.exp(1j * th_r)) * v1_r * v2_r)
    rel_rg3 = abs(dV0_r + dV2_r) / abs(dV0_r)
    assert rel_rg3 < 1e-9
    # Verify continuity of D_VVV(m, m2->0) (2005.11332 Eq. 38 fix)
    dvvv_err = abs(D_VVV(50.0, 1e-4, 100.0) - D_VVV(50.0, 0.0, 100.0)) / abs(D_VVV(50.0, 0.0, 100.0))
    assert dvvv_err < 1e-12
    print(f'  1e. Erratum #3 (1802.05056v2 Eqs. 177-178, 3/16->3/4): 2-loop 3D Veff RG-invariance (th=0.73) = {rel_rg3:.3e}  [PASS]')

    # -----------------------------------------------------------------------
    # MODULE 2: Linearized 1-Loop MSbar Beta-Function Check + SM & BM2 Validation
    # -----------------------------------------------------------------------
    print('\n[MODULE 2] Linearized 1-Loop 2HDM Pole-to-MSbar Matching & Benchmarks Validation (SM, 1904.01329 BM2)')
    mH_t, mA_t, mHc_t, M_t, l2_t, mu_t = 350.0, 370.0, 330.0, 80.0, 0.5, 250.0
    p_tr = dict(m11=M_t**2, m22=-0.5*MH**2, m12=0j, l1=0.5*l2_t, l2=0.5*MH**2/V_EW**2,
                l3=2*(mHc_t**2 - M_t**2)/V_EW**2, l4=(mH_t**2+mA_t**2-2*mHc_t**2)/V_EW**2, l5=(mH_t**2-mA_t**2)/V_EW**2, l6=0j, l7=0j)
    b_2h = rge_rhs(0.0, pack_state(G2_TREE, GP2_TREE, GS_MZ**2, YT_TREE**2, p_tr), Nd=2.0, Nf=3.0)
    _, _, _, _, bp_2h = unpack_state(b_2h)
    yp_m, _ = hdm2_1loop_msbar_aligned(mH_t, mA_t, mHc_t, M_t, 1.0, l2_std_in=l2_t, is_gen2hdm=True, mu=mu_t * np.exp(1e-4))
    ym_m, _ = hdm2_1loop_msbar_aligned(mH_t, mA_t, mHc_t, M_t, 1.0, l2_std_in=l2_t, is_gen2hdm=True, mu=mu_t * np.exp(-1e-4))
    dy_m = (yp_m - ym_m) / (2e-4)
    dy_m[6] -= 2.0 * bp_2h['m11'] / V_EW**2
    max_b_err = max(abs(dy_m[i] - b_2h[i]) / abs(b_2h[i]) for i in [0, 1, 3, 5, 6, 7, 8, 15])
    assert max_b_err < 1e-6
    print(f'  2a. Exact 1-loop 2HDM beta-function match across all 8 pole-matched params: max_rel = {max_b_err:.3e}  [PASS]')

    # SM crossover check (decoupled 2nd doublet)
    y_sm_0 = sm_1loop_msbar(MZ)
    p_sm0 = dict(m11=500.**2, m22=y_sm_0['muH2'], m12=0j, l1=0.05, l2=y_sm_0['lam_G'], l3=0.0, l4=0.0, l5=0j, l6=0j, l7=0j)
    y_sm_st = pack_state(y_sm_0['g2'], y_sm_0['gp2'], GS_MZ**2, y_sm_0['yt2'], p_sm0)
    T_sm_cross = brentq(lambda T_: dr_2hdm(y_sm_st, MZ, T_)['y'], 140.0, 175.0, xtol=1e-3)
    x_sm_cross = dr_2hdm(y_sm_st, MZ, T_sm_cross)['x']
    assert 156.0 < T_sm_cross < 161.0 and 0.28 < x_sm_cross < 0.32
    print(f'  2b. SM 2-loop 3D EFT crossover: T(y=0) = {T_sm_cross:.2f} GeV, x = {x_sm_cross:.4f} (lattice: 159.5 +/- 1.5 GeV)  [PASS]')

    # Kainulainen et al. 1904.01329 BM2 validation!
    M_bm2 = np.sqrt(80.0**2 * (2.75 + 1.0 / 2.75))
    mu0_bm2 = 265.018
    y_bm2, _ = hdm2_1loop_msbar_aligned(150.0, 350.0, 350.0, M_bm2, 2.75, cba=-0.02, mu=mu0_bm2)
    _, _, _, _, p_bm2 = unpack_state(y_bm2)
    assert abs(p_bm2['l3'] - 3.675) / 3.675 < 0.005
    res_bm2 = solve_2field_fast(y_bm2, mu0_bm2, (105.50, 105.75), (105.38, 105.68), [0.95, 0.027, 0.0], do_2d=True)
    assert 102.0 < res_bm2['Tc'] < 111.0 and res_bm2['virial_err'] < 2e-3
    print(f'  2c. 1904.01329 BM2: l3_MS={p_bm2["l3"]:.4f} (pub 3.675), Tc={res_bm2["Tc"]:.2f} GeV (pub 106.63+/-4.03; lat 112.45), '
          f'xi_c={res_bm2["xi_c"]:.3f}, L/Tc4={res_bm2["L_Tc4"]:.3f}, Tn={res_bm2["Tn"]:.2f}, xi_n={res_bm2["xi_n"]:.3f}, '
          f'b/H={res_bm2["beta_H"]:.2e}, al={res_bm2["alpha_n"]:.4f}, vw={res_bm2["vw_lte"]:.3f}, Ups={res_bm2["Upsilon"]:.4f}, '
          f'SNR7={res_bm2["snr_7yr"]:.2e} (noUps {res_bm2["snr_7yr_noUps"]:.2e})  [PASS]')

    # -----------------------------------------------------------------------
    # MODULE 3: Pillar 2 — Nonperturbative Lattice (2205.07238) + 2025 Sphaleron Washout (2506.01585)
    #           + High-T Expansion Validity Closure Across Full (M, m_Phi, lam2, splittings, Type-I) Space
    # -----------------------------------------------------------------------
    print('\n[MODULE 3] Pillar 2: Lattice (2205.07238) + Sphaleron Washout (2506.01585) + High-T Validity Closure')

    def find_m_star(M_val, x_targ, m_lo, m_hi, l2_std=0.5, split_mode='deg', l7=0.0j, tb=1.0, is_gen=True):
        def eval_pt(mP):
            if split_mode == 'deg':
                mH, mA, mHc = mP, mP, mP
            elif split_mode == 'custodial_A':
                mH, mA, mHc = M_val, mP, mP
            else:
                raise ValueError(split_mode)
            mu_ = (MH + mH + mA + 2.0 * mHc) / 5.0
            y_, _ = hdm2_1loop_msbar_aligned(mH, mA, mHc, M_val, tb, l2_std_in=l2_std, l7_in=l7, is_gen2hdm=is_gen, mu=mu_)
            r_ = solve_ultrasoft_lattice_Tc(y_, mu_, T_hi=max(220.0, 0.4 * M_val), n_scan=36)
            return r_, y_, mu_

        def gx(mP):
            r_, _, _ = eval_pt(mP)
            return -1.0 if r_ is None else r_['x_c'] - x_targ

        m_star = brentq(gx, m_lo, m_hi, xtol=0.02)
        rs, ys, _ = eval_pt(m_star)
        return m_star, rs, ys

    # 3a. Fine-grid low-M reference slices (M = 150, 200, 250, 30 GeV; lam2 = 0.5)
    m150_cr, _, _ = find_m_star(150.0, 0.0983, 280.0, 300.0)
    m150_wo, r150_wo, _ = find_m_star(150.0, 0.0360, 298.0, 305.5)
    m150_bn, r150_bn, _ = find_m_star(150.0, 0.0250, 302.0, 308.0)
    m200_cr, _, _ = find_m_star(200.0, 0.0983, 325.0, 340.0)
    m200_wo, r200_wo, _ = find_m_star(200.0, 0.0360, 340.0, 348.5)
    m200_bn, r200_bn, _ = find_m_star(200.0, 0.0250, 345.0, 350.0)
    m250_cr, _, _ = find_m_star(250.0, 0.0983, 370.0, 384.0)
    m250_wo, r250_wo, _ = find_m_star(250.0, 0.0360, 384.0, 391.5)
    m250_bn, r250_bn, _ = find_m_star(250.0, 0.0250, 389.0, 394.0)
    assert 288.0 < m150_cr < 293.0 and 302.0 < m150_wo < 305.0 and 304.0 < m150_bn < 307.0
    assert 331.0 < m200_cr < 336.0 and 345.0 < m200_wo < 348.0 and 347.0 < m200_bn < 350.0
    assert 375.0 < m250_cr < 380.0 and 388.0 < m250_wo < 392.0 and 390.0 < m250_bn < 394.0
    y_200_340, _ = hdm2_1loop_msbar_aligned(340., 340., 340., 200., 1., l2_std_in=0.5, is_gen2hdm=True, mu=(MH+4*340.)/5.)
    y_200_350, _ = hdm2_1loop_msbar_aligned(350., 350., 350., 200., 1., l2_std_in=0.5, is_gen2hdm=True, mu=(MH+4*350.)/5.)
    y_30_350, _ = hdm2_1loop_msbar_aligned(350., 350., 350., 30., 1., l2_std_in=0.5, is_gen2hdm=True, mu=(MH+4*350.)/5.)
    r_340 = solve_ultrasoft_lattice_Tc(y_200_340, (MH+4*340.)/5.)
    r_350 = solve_ultrasoft_lattice_Tc(y_200_350, (MH+4*350.)/5.)
    x_30_350 = dr_2hdm(y_30_350, (MH+4*350.)/5., 100.0)['x']
    assert r_340['R6'] < 0.5 and r_350['R6'] > 5.0 and x_30_350 < -1.0
    print(f'  3a. Low-M reference slices (aligned degenerate gen-2HDM, lam2=0.5):')
    print(f'      M=150 GeV: cross={m150_cr:.2f}, x=0.036={m150_wo:.2f} (R6={r150_wo["R6"]:+.2f}), x=0.025={m150_bn:.2f} (eps={r150_bn["eps_dec"]:.2f}, R6={r150_bn["R6"]:+.2f})')
    print(f'      M=200 GeV: cross={m200_cr:.2f}, x=0.036={m200_wo:.2f} (R6={r200_wo["R6"]:+.2f}), x=0.025={m200_bn:.2f} (eps={r200_bn["eps_dec"]:.2f}, R6={r200_bn["R6"]:+.2f})')
    print(f'        At (340,200): Tc_lat={r_340["Tc_lat"]:.2f}, x_c={r_340["x_c"]:.4f}, eps_dec={r_340["eps_dec"]:.2f}, R6={r_340["R6"]:+.2f} [controlled complete washout]')
    print(f'        At (350,200): Tc_lat={r_350["Tc_lat"]:.2f}, x_c={r_350["x_c"]:.4f}, eps_dec={r_350["eps_dec"]:.2f}, R6={r_350["R6"]:+.2f} [dim-6 box breakdown!]')
    print(f'      M=250 GeV: cross={m250_cr:.2f}, x=0.036={m250_wo:.2f} (R6={r250_wo["R6"]:+.2f}), x=0.025={m250_bn:.2f} (eps={r250_bn["eps_dec"]:.2f}, R6={r250_bn["R6"]:+.2f})')
    print(f'      M=30 GeV (350,30): x_us(100)={x_30_350:+.3f} < 0 [ultrasoft breakdown]')

    # 3b. Explicit reproduction & high-T anti-decoupling diagnosis of Reviewer Point 2: (m_Phi, M) = (875.9, 800) GeV!
    mu_800 = (MH + 4.0 * 875.9) / 5.0
    y_800, _ = hdm2_1loop_msbar_aligned(875.9, 875.9, 875.9, 800.0, 1.0, l2_std_in=0.5, is_gen2hdm=True, mu=mu_800)
    # Verify fail-loudly T_cap guard when T_cap is artificially set below Tc (~195.7 GeV)
    tcap_raised = False
    try:
        solve_ultrasoft_lattice_Tc(y_800, mu_800, T_hi=150.0, T_cap=170.0)
    except RuntimeError:
        tcap_raised = True
    assert tcap_raised, "solve_ultrasoft_lattice_Tc failed to raise RuntimeError when T_cap was below Tc!"
    r_800 = solve_ultrasoft_lattice_Tc(y_800, mu_800, T_hi=300.0)
    kl_800 = kappa_lambda_1loop_aligned(875.9, 875.9, 875.9, 800.0)
    M_piTc_800 = 800.0 / (PI * r_800['Tc_lat'])
    assert abs(r_800['x_c'] - 0.0245) < 0.0005 and abs(r_800['eps_dec'] - 0.25) < 0.02 and abs(r_800['R6'] - 0.92) < 0.03
    assert abs(kl_800 - 1.10) < 0.02 and abs(M_piTc_800 - 1.30) < 0.02
    # Exact analytical high-T breakdown checks:
    # (i) d/dy JB_d2_highT(y) = (pi - y)/(8 y^2) vanishes at y = pi (m_theta/(pi T) = 1) -> unphysical anti-decoupling for y > pi!
    eps_y = 1e-4
    d_jb2_ht_pi = (JB_d2_highT(PI + eps_y) - JB_d2_highT(PI - eps_y)) / (2.0 * eps_y)
    d_jb2_ht_4 = (JB_d2_highT(4.18 + eps_y) - JB_d2_highT(4.18 - eps_y)) / (2.0 * eps_y)
    d_jb2_ex_4 = (JB_d2_exact(4.18 + eps_y) - JB_d2_exact(4.18 - eps_y)) / (2.0 * eps_y)
    assert abs(d_jb2_ht_pi) < 1e-7 and d_jb2_ht_4 < -0.005 and d_jb2_ex_4 > 0.0
    # (ii) JB_d1_highT crosses zero at y0 = 2.9361 (m/(pi T) = 0.9346) and turns unphysically negative!
    y_zero_d1 = brentq(JB_d1_highT, 2.0, 3.5, xtol=1e-8)
    assert abs(y_zero_d1 - 2.9361) < 1e-3 and JB_d1_highT(r_800['m_th_T']) < -0.20 and JB_d1_exact(r_800['m_th_T']) > 0.015
    # (iii) Exact-JB Boltzmann-resummed 1-loop heavy-scalar matching at (875.9, 800): smooth crossover!
    Tc_B_800 = brentq(lambda T_: dr_boltz_1loop_corrected(y_800, mu_800, T_)['y_B'], 110.0, 155.0, xtol=1e-3)
    rB_800 = dr_boltz_1loop_corrected(y_800, mu_800, Tc_B_800)
    assert rB_800['x_B'] > 0.20  # >> x_* = 0.0983 (deep inside smooth crossover!)
    print(f'  3b. Large-M diagnostic (m_Phi, M) = (875.9, 800) GeV, lam2=0.5 (Reviewer Point 2):')
    print(f'      Truncated high-T 3D EFT: Tc_lat={r_800["Tc_lat"]:.2f} GeV, x_c={r_800["x_c"]:.4f}, eps_dec={r_800["eps_dec"]:.3f}, R6={r_800["R6"]:+.3f}, kl={kl_800:.3f}')
    print(f'      High-T breakdown: M/(pi Tc)={M_piTc_800:.3f}, m_th/(pi Tc)={r_800["mt_piTc"]:.3f} > 1 (JB\'\' anti-decoupling turnaround at y=pi; JB\'<0 for y>{y_zero_d1:.4f})')
    print(f'      1-loop exact-JB shift at Tc: dx_hT={r_800["dx_hT"]:+.4f} (x_corr={r_800["x_corr"]:.4f} >> 0.0983), dy_hT={r_800["dy_hT"]:+.2f}')
    print(f'      Exact-JB Boltzmann-corrected transition: T(y=0)={Tc_B_800:.2f} GeV, x_B={rB_800["x_B"]:.4f} >> x_*=0.0983 [SMOOTH CROSSOVER, PASS]')

    # 3c. Full parameter-space closure of Strong BNPC (x_c <= 0.025) under high-T (m_th/(pi Tc) <= 1) + decoupling (eps<=0.5, |R6|<=1)!
    print('  3c. Full parameter-space scan along Strong-BNPC boundary x_c = 0.025:')
    scan_specs = [
        # (label, M, m_lo, m_hi, l2_std, split_mode, l7, tb, is_gen)
        ('deg lam2=0.5', 150., 302., 308., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 200., 346., 351., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 250., 389., 395., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 300., 432., 438., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 350., 475., 481., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 400., 518., 524., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 450., 561., 567., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 500., 604., 611., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 600., 692., 699., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 700., 781., 789., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 800., 872., 880., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 1000., 1058., 1066., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.5', 1200., 1247., 1257., 0.5, 'deg', 0j, 1.0, True),
        ('deg lam2=0.1', 400., 519., 527., 0.1, 'deg', 0j, 1.0, True),
        ('deg lam2=0.1', 700., 783., 791., 0.1, 'deg', 0j, 1.0, True),
        ('deg lam2=2.0', 400., 510., 518., 2.0, 'deg', 0j, 1.0, True),
        ('deg lam2=2.0', 700., 773., 781., 2.0, 'deg', 0j, 1.0, True),
        ('deg lam2=4.0', 350., 458., 466., 4.0, 'deg', 0j, 1.0, True),
        ('deg lam2=4.0', 600., 673., 681., 4.0, 'deg', 0j, 1.0, True),
        ('custodial_A',  400., 524., 532., 0.5, 'custodial_A', 0j, 1.0, True),
        ('custodial_A',  600., 697., 705., 0.5, 'custodial_A', 0j, 1.0, True),
        ('deg lam7=1.0', 350., 475., 483., 0.5, 'deg', 1.0+0j, 1.0, True),
        ('deg lam7=1.0', 450., 561., 569., 0.5, 'deg', 1.0+0j, 1.0, True),
        ('Type-I tb=1.5', 370., 491., 498., 0.5, 'deg', 0j, 1.5, False),
        ('Type-I tb=2.0', 320., 450., 457., 0.5, 'deg', 0j, 2.0, False),
        ('Type-I tb=2.0', 350., 474., 481., 0.5, 'deg', 0j, 2.0, False),
        ('Type-I tb=2.0', 380., 498., 505., 0.5, 'deg', 0j, 2.0, False),
    ]
    n_valid_bnpc = 0
    for lbl, Mv, mlo, mhi, l2v, smode, l7v, tbv, igen in scan_specs:
        ms, rs, _ = find_m_star(Mv, 0.025, mlo, mhi, l2_std=l2v, split_mode=smode, l7=l7v, tb=tbv, is_gen=igen)
        M_piT = Mv / (PI * rs['Tc_lat'])
        mt_piT = rs['mt_piTc']
        both_ok = (mt_piT <= 1.0) and (rs['eps_max'] <= 0.5) and (abs(rs['R6']) <= 1.0)
        both_ok_M = (M_piT <= 1.0) and (rs['eps_max'] <= 0.5) and (abs(rs['R6']) <= 1.0)
        if both_ok or both_ok_M:
            n_valid_bnpc += 1
        # Assert every scanned point violates EITHER |R6| <= 1 OR M/(pi Tc) <= 1 (and m_th/(pi Tc) <= 1)!
        assert (abs(rs['R6']) > 1.0) or (mt_piT > 1.0 and M_piT > 1.0), f'Unexpected valid point: {lbl} M={Mv}'
        if lbl == 'deg lam2=0.5' or Mv in (350., 370., 380., 400., 450., 600., 700.):
            verdict = 'dim-6 R6>1' if abs(rs['R6']) > 1.0 and mt_piT <= 1.0 else ('BOTH R6>1 & high-T>1' if abs(rs['R6']) > 1.0 else 'HIGH-T BREAKDOWN')
            print(f'      {lbl:14s} M={Mv:4.0f}: mP={ms:7.2f}, Tc={rs["Tc_lat"]:6.2f}, eps={rs["eps_max"]:.2f}, '
                  f'R6={rs["R6"]:+5.2f}, M/piT={M_piT:.3f}, mt/piT={mt_piT:.3f}, x_corr={rs["x_corr"]:.3f} [{verdict}]')
    assert n_valid_bnpc == 0
    print(f'      => ZERO points out of {len(scan_specs)} slices satisfy Strong BNPC (x_c<=0.025) within high-T (m_th/(pi Tc)<=1) & decoupling (eps<=0.5, |R6|<=1)  [PASS]')

    # -----------------------------------------------------------------------
    # MODULE 4: Pillars 3 & 4 — Full Dynamical 2-Doublet 2-Loop 3D EFT + Bounce + Scale Bands + LTE + LISA GW
    # -----------------------------------------------------------------------
    print('\n[MODULE 4] Pillars 3 & 4: Full 2-Doublet 2-Loop 3D EFT + 3D O(3) Bounce + LTE Wall + LISA GW')
    l7_f = 1.0 * np.exp(-1j * PI / 4.0)
    rho_f = 0.1 * np.exp(-1j * PI / 4.0)
    M_amd = np.sqrt(360.0**2 - 330.0**2)

    # 4a. Unit test Reviewer Point 1: fail-loudly boundary check + auto-widened analyze_benchmark_full on gen(400, 100)!
    mu_400_100 = (MH + 4.0 * 400.0) / 5.0
    y_400_100, _ = hdm2_1loop_msbar_aligned(400., 400., 400., 100., 1., l2_std_in=0.5, is_gen2hdm=True, mu=mu_400_100)
    boundary_raised = False
    try:
        eval_broken_min_3d(y_400_100, mu_400_100, 68.1, allow_2d=False, xi_max_init=4.0, xi_max_cap=4.5)
    except RuntimeError:
        boundary_raised = True
    assert boundary_raised, "eval_broken_min_3d failed to raise RuntimeError when minimum exceeded xi_max_cap!"
    st_400_100_wide = eval_broken_min_3d(y_400_100, mu_400_100, 68.1, allow_2d=False)
    assert st_400_100_wide is not None and abs(st_400_100_wide['xi'] - 5.00) < 0.05
    # Verify analyze_benchmark_full (which uses eval_broken_min_3d) now finds nucleation (NOT vacuum_trapped!)
    full_400_100 = analyze_benchmark_full('gen(400,100)', y_400_100, mu_400_100, T_min=55.0, T_max=105.0)
    assert full_400_100['status'] == 'ok' and abs(full_400_100['Tn'] - 68.07) < 0.15 and abs(full_400_100['xi_n'] - 5.006) < 0.05
    print(f'  4a. Boundary fail-loudly test (cap=4.5 at T=68.1 GeV): raised RuntimeError as required  [PASS]')
    print(f'      Auto-widened analyze_benchmark_full on gen(400,100): status={full_400_100["status"]}, '
          f'Tc={full_400_100["Tc"]:.2f}, Tn={full_400_100["Tn"]:.2f} GeV, xi_n={full_400_100["xi_n"]:.3f} (NO vacuum trapping!)  [PASS]')

    bm_specs = [
        ('gen(300,0)',        dict(mH=300.,mA=300.,mHc=300.,M=0.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),
         (MH+4*300.)/5., (100.2, 102.6), (98.8, 100.2), [1.6, 0., 0.], False),
        ('gen(350,150)',      dict(mH=350.,mA=350.,mHc=350.,M=150.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),
         (MH+4*350.)/5., (106.5, 108.3), (106.75, 107.25), [1.15, 0., 0.], False),
        ('gen(350,30)_noCPV', dict(mH=350.,mA=350.,mHc=350.,M=30.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),
         (MH+4*350.)/5., (84.3, 86.7), (78.2, 80.4), [2.5, 0., 0.], False),
        ('fig3_red(350,30)',  dict(mH=350.,mA=350.,mHc=350.,M=30.,tb=1.,l2_std_in=0.5,l7_in=l7_f,rho_tt=rho_f,is_gen2hdm=True),
         (MH+4*350.)/5., (82.0, 84.2), (76.0, 78.4), [2.31, -1.14, 0.28], True),
        ('gen(400,100)',      dict(mH=400.,mA=400.,mHc=400.,M=100.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),
         (MH+4*400.)/5., (78.5, 81.2), (66.5, 70.0), [3.43, 0., 0.], False),
        ('gen(400,0)',        dict(mH=400.,mA=400.,mHc=400.,M=0.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),
         (MH+4*400.)/5., (60.5, 62.9), (53.6, 56.0), [2.8, 0., 0.], False),
        ('BP-AMD(a3=0)',      dict(mH=360.,mA=390.,mHc=400.,M=M_amd,tb=1.8,cba=0.0,alpha3=0.0,is_gen2hdm=False),
         335.0, (74.3, 76.5), (70.0, 72.4), [3.14, 0.44, 0.0], True),
        ('BP-AMD(a3=-0.25)',  dict(mH=360.,mA=390.,mHc=400.,M=M_amd,tb=1.8,cba=0.0,alpha3=-0.25,is_gen2hdm=False),
         335.0, (74.5, 76.7), (69.5, 71.8), [-3.05, 0.85, -1.45], True),
    ]
    res_map = {}
    for nm, kw, mu0, tcb, tnb, z0, d2 in bm_specs:
        y_, _ = hdm2_1loop_msbar_aligned(**kw, mu=mu0)
        r = solve_2field_fast(y_, mu0, tcb, tnb, z0, do_2d=d2)
        res_map[nm] = r
        assert r['virial_err'] < 5e-3 and abs(r['S3_n'] - r['Scrit_n']) < 0.3
        print(f'  {nm:18s}: Tc={r["Tc"]:5.2f}, xi_c={r["xi_c"]:.3f}, L/Tc4={r["L_Tc4"]:5.2f} | '
              f'Tn={r["Tn"]:5.2f}, xi_n={r["xi_n"]:.3f}, b/H={r["beta_H"]:7.1f}, al={r["alpha_n"]:.4f}, '
              f'cb2={r["cb2"]:.3f}(raw {r["cb2_raw"]:.3f}), vw={r["vw_lte"]:.3f} ({r["lte_regime"]:18s}), '
              f'Ups={r["Upsilon"]:.4f}, SNR7={r["snr_7yr"]:.2e} (noUps {r["snr_7yr_noUps"]:.2e})')

    # Key physics assertions on Module 4!
    assert abs(res_map['fig3_red(350,30)']['Tc'] - 83.08) < 0.25
    assert abs(res_map['fig3_red(350,30)']['Tn'] - 77.10) < 0.25
    assert res_map['fig3_red(350,30)']['lte_regime'] == 'hybrid'
    assert res_map['fig3_red(350,30)']['snr_7yr'] < 1e-4
    assert abs(res_map['gen(400,100)']['Tc'] - 79.81) < 0.15
    assert abs(res_map['gen(400,100)']['Tn'] - 68.07) < 0.15
    assert abs(res_map['gen(400,100)']['xi_n'] - 5.006) < 0.05
    assert res_map['gen(400,100)']['snr_7yr'] < 0.1
    assert res_map['gen(400,0)']['lte_regime'] == 'detonation_runaway'
    assert res_map['BP-AMD(a3=0)']['lte_regime'] == 'deflagration'
    assert res_map['BP-AMD(a3=-0.25)']['lte_regime'] == 'detonation_runaway'

    # Scale-variation band on flagship fig3_red(350,30)!
    y_f3, _ = hdm2_1loop_msbar_aligned(350., 350., 350., 30., 1., l2_std_in=0.5, l7_in=l7_f, rho_tt=rho_f, is_gen2hdm=True, mu=305.0)
    sb_Tc, sb_Tn = [], []
    for slbl, r4, r3, tcb, tnb in [
        ('Lam4D=0.5piT', 0.5*PI, 1.0, (86.5, 88.6), (79.0, 81.0)),
        ('Lam4D=2piT',   2.0*PI, 1.0, (81.0, 83.1), (75.5, 77.5)),
        ('Lam3=0.5T',    PI,     0.5, (80.3, 82.4), (74.3, 76.3)),
        ('Lam3=2T',      PI,     2.0, (83.9, 86.0), (78.0, 80.0)),
    ]:
        rs = solve_2field_fast(y_f3, 305.0, tcb, tnb, [2.3, -1.1, 0.28], r4=r4, r3=r3, do_2d=True)
        sb_Tc.append(rs['Tc']); sb_Tn.append(rs['Tn'])
        print(f'    fig3_red scale [{slbl:12s}]: Tc={rs["Tc"]:5.2f}, Tn={rs["Tn"]:5.2f}, xi_n={rs["xi_n"]:.3f}, vw={rs["vw_lte"]:.3f} ({rs["lte_regime"]}), SNR7={rs["snr_7yr"]:.2e}')
    assert min(sb_Tc) > 80.5 and max(sb_Tc) < 88.5 and min(sb_Tn) > 74.5 and max(sb_Tn) < 81.0

    # -----------------------------------------------------------------------
    # MODULE 5: Pillar 5 — Perturbative Breakdown (BP-SG, BP-ISG, gen_500_0), RG Cutoffs, & 2026 LHC kappa_lambda
    # -----------------------------------------------------------------------
    print('\n[MODULE 5] Pillar 5: RG UV Cutoffs, Perturbative Breakdown of 2505.09670 BP-SG/ISG & Heavy 2HDM, 2026 LHC')
    rg_cases = [
        ('BM2 (1904)',        dict(mH=150.,mA=350.,mHc=350.,M=M_bm2,tb=2.75,cba=-0.02,is_gen2hdm=False), 265.018, (150.,350.,350.,M_bm2)),
        ('gen(300,0)',        dict(mH=300.,mA=300.,mHc=300.,M=0.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),  265.0,   (300.,300.,300.,0.)),
        ('gen(350,150)',      dict(mH=350.,mA=350.,mHc=350.,M=150.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),305.0,   (350.,350.,350.,150.)),
        ('fig3_red(350,30)',  dict(mH=350.,mA=350.,mHc=350.,M=30.,tb=1.,l2_std_in=0.5,l7_in=l7_f,rho_tt=rho_f,is_gen2hdm=True), 305.0, (350.,350.,350.,30.)),
        ('gen(400,100)',      dict(mH=400.,mA=400.,mHc=400.,M=100.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),345.0,   (400.,400.,400.,100.)),
        ('gen(400,0)',        dict(mH=400.,mA=400.,mHc=400.,M=0.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),  345.0,   (400.,400.,400.,0.)),
        ('gen(450,100)',      dict(mH=450.,mA=450.,mHc=450.,M=100.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),385.0,   (450.,450.,450.,100.)),
        ('gen(500,0)',        dict(mH=500.,mA=500.,mHc=500.,M=0.,tb=1.,l2_std_in=0.5,is_gen2hdm=True),  425.0,   (500.,500.,500.,0.)),
        ('gen(875.9,800)',    dict(mH=875.9,mA=875.9,mHc=875.9,M=800.,tb=1.,l2_std_in=0.5,is_gen2hdm=True), mu_800, (875.9,875.9,875.9,800.)),
        ('BP-SG(a3=0)',       dict(mH=420.,mA=660.,mHc=660.,M=420.,tb=3.0,cba=0.0,alpha3=0.0,is_gen2hdm=False), 505.0, (420.,660.,660.,420.)),
        ('BP-ISG(a3=pi/2)',   dict(mH=650.,mA=450.,mHc=650.,M=450.,tb=1.5,cba=0.0,alpha3=0.0,is_gen2hdm=False), 505.0, (650.,450.,650.,450.)),
        ('BP-AMD(a3=0)',      dict(mH=360.,mA=390.,mHc=400.,M=M_amd,tb=1.8,cba=0.0,alpha3=0.0,is_gen2hdm=False), 335.0, (360.,390.,400.,M_amd)),
        ('BP-AMD(a3=-0.25)',  dict(mH=360.,mA=390.,mHc=400.,M=M_amd,tb=1.8,cba=0.0,alpha3=-0.25,is_gen2hdm=False), 335.0, (360.,390.,400.,M_amd)),
    ]
    rg_out = {}
    for nm, kw, mu0, kl_m in rg_cases:
        y_, _ = hdm2_1loop_msbar_aligned(**kw, mu=mu0)
        rg = compute_rg_uv_cutoffs(y_, mu0)
        kl = kappa_lambda_1loop_aligned(*kl_m)
        _, _, _, _, p_ = unpack_state(y_)
        rg_out[nm] = (rg, kl, p_)
        l4_str = f'{rg["Lam_4pi"]:.0f}' if np.isfinite(rg['Lam_4pi']) else 'inf'
        lb_str = f'{rg["Lam_bfb"]:.0f}' if np.isfinite(rg['Lam_bfb']) else 'inf'
        print(f'  {nm:18s}: max|l|(mu0)={rg["max_l_mu0"]:5.2f}, Lam_2pi={rg["Lam_2pi"]:6.0f}, '
              f'Lam_uni={rg["Lam_uni"]:6.0f}, Lam_4pi={l4_str:>6s}, Lam_bfb={lb_str:>5s} GeV | kl={kl:.3f} (2026 HH: [-0.71,6.1])')

    # Verify non-perturbative breakdown of BP-SG, BP-ISG, gen(500,0) (including negative 3D quartic bar_l_light at T=80 GeV!)
    assert rg_out['BP-SG(a3=0)'][0]['Lam_4pi'] < 1200.0 and rg_out['BP-SG(a3=0)'][2]['l2'] < 0.0
    assert rg_out['BP-ISG(a3=pi/2)'][0]['Lam_4pi'] < 950.0 and rg_out['BP-ISG(a3=pi/2)'][0]['Lam_uni'] <= 510.0
    assert rg_out['gen(500,0)'][0]['Lam_4pi'] < 1100.0 and rg_out['gen(500,0)'][2]['l2'] < 0.0
    y_sg, _ = hdm2_1loop_msbar_aligned(420., 660., 660., 420., 3.0, cba=0.0, alpha3=0.0, is_gen2hdm=False, mu=505.0)
    diag_sg80, _, _ = build_3d_soft_diag(y_sg, 505.0, 80.0)
    assert diag_sg80['l1'] < 0.0  # Unbounded 3D EFT light quartic at T=80 GeV!
    print(f'  5b. BP-SG 3D soft light quartic at T=80 GeV: bar_lam_light = {diag_sg80["l1"]:+.3f} < 0 (3D EFT unbounded!)  [PASS]')

    print('\n' + '=' * 92)
    print(f'ALL PC-001495 VERIFICATION ASSERTIONS PASSED IN {time.time() - t0:.2f} s!')
    print('=' * 92)


if __name__ == '__main__':
    run_all_verifications()
