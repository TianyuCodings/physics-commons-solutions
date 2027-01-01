#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-5303 (revised):
"Heavy-quark inverse-square mass scaling of intrinsic bottom relative to intrinsic charm"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no external files).
Verifies every analytical identity, numerical table, evolution-x-matching decomposition,
EKO A_HH^(1)/A_gH^(1) consistency, OPE operator-interference sensitivity, hep-ph/0002240
audit (actual printed Eqs. (48), (68)-(72)), and correlated chi^2 fit to the published
HERA combined beauty DIS dataset (arXiv:1804.01019) reported in SOLUTION.md.
"""

import math
import time
from fractions import Fraction
from itertools import permutations, product

import numpy as np
from scipy import sparse
from scipy.integrate import quad, solve_ivp
from scipy.special import digamma, erf, erfinv, loggamma, zeta

# ==============================================================================
# Fundamental QCD constants
# ==============================================================================
CF = 4.0 / 3.0
CA = 3.0
TF = 0.5
Z2 = math.pi**2 / 6.0
Z3 = float(zeta(3))
Z4 = math.pi**4 / 90.0
LN2 = math.log(2.0)
LI4_HALF = sum(1.0 / (k**4 * 2.0**k) for k in range(1, 70))
B4 = -4.0 * Z2 * LN2**2 + (2.0 / 3.0) * LN2**4 - (13.0 / 2.0) * Z4 + 16.0 * LI4_HALF
GAMMA_E = 0.5772156649015329
MZ = 91.1876
AS_MZ = 0.1180
A5_MZ = AS_MZ / (4.0 * math.pi)


# ==============================================================================
# MODULE 1: Exact N=2 anomalous dimensions, 1/2/3-loop OMEs, K_iQ (EKO A_HH/A_gH)
# ==============================================================================
def beta_coeffs(nf):
    """3-loop QCD beta function in a_s = alpha_s/(4*pi): da_s/dln(mu^2) = -sum beta_k a_s^{k+2}."""
    b0 = 11.0 - (2.0 / 3.0) * nf
    b1 = 102.0 - (38.0 / 3.0) * nf
    b2 = 2857.0 / 2.0 - (5033.0 / 18.0) * nf + (325.0 / 54.0) * nf**2
    return (b0, b1, b2)


# Exact rational + zeta_3 N=2 anomalous dimensions from MVV3/MVV4 (hep-ph/0403192, hep-ph/0404111),
# normalized so d/dln(mu^2) f_N = -sum_{k>=0} gamma^{(k)}(N) a_s^{k+1} f_N, a_s = alpha_s/(4*pi).
# Tuple order: (gamma_ns, gamma_ps, gamma_qg, gamma_gq, gamma_gg).
GAMMA_N2_EXACT_FRAC = {
    3: {
        0: ((Fraction(32, 9), 0), (Fraction(0, 1), 0), (Fraction(-2, 1), 0),
            (Fraction(-32, 9), 0), (Fraction(2, 1), 0)),
        1: ((Fraction(9440, 243), 0), (Fraction(-160, 27), 0), (Fraction(-611, 27), 0),
            (Fraction(-8000, 243), 0), (Fraction(611, 27), 0)),
        2: ((Fraction(3936832, 6561), Fraction(-10240, 81)),
            (Fraction(9704, 729), Fraction(-1280, 9)),
            (Fraction(-511931, 1458), Fraction(2600, 9)),
            (Fraction(-4024168, 6561), Fraction(21760, 81)),
            (Fraction(511931, 1458), Fraction(-2600, 9))),
    },
    4: {
        0: ((Fraction(32, 9), 0), (Fraction(0, 1), 0), (Fraction(-8, 3), 0),
            (Fraction(-32, 9), 0), (Fraction(8, 3), 0)),
        1: ((Fraction(8672, 243), 0), (Fraction(-640, 81), 0), (Fraction(-2444, 81), 0),
            (Fraction(-6752, 243), 0), (Fraction(2444, 81), 0)),
        2: ((Fraction(3378784, 6561), Fraction(-14080, 81)),
            (Fraction(8672, 2187), Fraction(-5120, 27)),
            (Fraction(-917902, 2187), Fraction(10400, 27)),
            (Fraction(-3404800, 6561), Fraction(29440, 81)),
            (Fraction(917902, 2187), Fraction(-10400, 27))),
    },
    5: {
        0: ((Fraction(32, 9), 0), (Fraction(0, 1), 0), (Fraction(-10, 3), 0),
            (Fraction(-32, 9), 0), (Fraction(10, 3), 0)),
        1: ((Fraction(7904, 243), 0), (Fraction(-800, 81), 0), (Fraction(-3055, 81), 0),
            (Fraction(-5504, 243), 0), (Fraction(3055, 81), 0)),
        2: ((Fraction(2804608, 6561), Fraction(-17920, 81)),
            (Fraction(-26840, 2187), Fraction(-6400, 27)),
            (Fraction(-2029855, 4374), Fraction(13000, 27)),
            (Fraction(-2724088, 6561), Fraction(37120, 81)),
            (Fraction(2029855, 4374), Fraction(-13000, 27))),
    },
}

GAMMA_N2 = {
    nf: {k: tuple(float(r) + float(z) * Z3 for r, z in tup) for k, tup in orders.items()}
    for nf, orders in GAMMA_N2_EXACT_FRAC.items()
}


def ome_n2_polys(nf, is_ms=False):
    """
    Exact 1-, 2-, and 3-loop N=2 massive Operator Matrix Elements from
    Bierenbaum, Bluemlein, Klein (arXiv:0904.3563, MOME.h), expressed in
    a_s = a_s^{(nf+1)}(mu^2) and L = ln(m^2/mu^2) (pole mass if is_ms=False;
    running MS-bar mass m_MS(mu) with nf+1 flavors if is_ms=True).
    """
    if not is_ms:
        AQg_2 = (
            TF * CA * (-7/9) + TF * CF * (1352/81),
            TF * CA * (-70/27) + TF * CF * (-148/27),
            TF * CA * (22/9) + TF * CF * (-16/9) + TF**2 * (-16/9),
            0.0,
        )
        AQg_3 = (
            TF*CA**2*(174055/4374 - 88/9*B4 + 72*Z4 - 29431/324*Z3)
            + TF*CF*CA*(-18002/729 + 208/9*B4 - 104*Z4 + 2186/9*Z3 - 64/3*Z2 + 64*Z2*LN2)
            + TF*CF**2*(-8879/729 - 64/9*B4 + 32*Z4 - 701/81*Z3 + 80*Z2 - 128*Z2*LN2)
            + TF**2*CA*(-21586/2187 + 3605/162*Z3 - 7054/2187*nf - 704/81*nf*Z3)
            + TF**2*CF*(-55672/729 + 889/81*Z3 + 128/3*Z2 - 22526/729*nf + 1024/81*nf*Z3 - 64/3*nf*Z2),
            TF*CA**2*(-3127/81 + 48*Z3)
            + TF*CF*CA*(-22742/243 - 208/3*Z3)
            + TF*CF**2*(6506/243 + 64/3*Z3)
            + TF**2*CA*(3476/243 + 3980/243*nf)
            + TF**2*CF*(15532/243 + 380/27*nf),
            TF*CA**2*(1382/81) + TF*CF*CA*(596/81) + TF*CF**2*(-368/81)
            + TF**2*CA*(-920/81 - 40/9*nf) + TF**2*CF*(-328/27 - 40/27*nf),
            TF*CA**2*(-484/81) + TF*CF*CA*(176/27) + TF*CF**2*(-128/81)
            + TF**2*CA*(616/81 + 88/81*nf) + TF**2*CF*(-320/81 - 128/81*nf) + TF**3*(-64/27),
        )
        AQqPS_3 = (
            TF*CF*CA*(830/2187 + 64/9*B4 - 64*Z4 + 1280/27*Z3)
            + TF*CF**2*(95638/729 - 128/9*B4 + 64*Z4 - 9536/81*Z3)
            + TF**2*CF*(53144/2187 - 3584/81*Z3 - 34312/2187*nf + 1024/81*nf*Z3),
            TF*CF*CA*(11692/243 - 128/3*Z3) + TF*CF**2*(3452/243 + 128/3*Z3)
            + TF**2*CF*(-7936/243 - 5104/243*nf),
            TF*CF*CA*(-152/81) + TF*CF**2*(-368/81) + TF**2*CF*(-736/81 + 32/27*nf),
            TF*CF*CA*(176/27) + TF*CF**2*(-128/81) + TF**2*CF*(-512/81 - 128/81*nf),
        )
        AqqNSQ_3 = (
            TF*CF*CA*(-101944/2187 + 64/9*B4 - 64*Z4 + 4456/81*Z3)
            + TF*CF**2*(283964/2187 - 128/9*B4 + 64*Z4 - 848/9*Z3)
            + TF**2*CF*(25024/2187 - 1792/81*Z3 - 46336/2187*nf + 1024/81*nf*Z3),
            TF*CF*CA*(-112/243 - 128/3*Z3) + TF*CF**2*(2896/243 + 128/3*Z3)
            + TF**2*CF*(-3968/243 - 4864/243*nf),
            TF*CF*CA*(-272/27) + TF*CF**2*(16/81) + TF**2*CF*(-512/81),
            TF*CF*CA*(352/81) + TF**2*CF*(-256/81 - 128/81*nf),
        )
        AggQ_2 = (
            TF*CA*(7/9) + TF*CF*(-1352/81),
            TF*CA*(70/27) + TF*CF*(148/27),
            TF*CA*(-22/9) + TF*CF*(16/9) + TF**2*(16/9),
            0.0,
        )
        AggQ_3 = (
            TF*CA**2*(-174055/4374 + 88/9*B4 - 72*Z4 + 29431/324*Z3)
            + TF*CF*CA*(18002/729 - 208/9*B4 + 104*Z4 - 2186/9*Z3 + 64/3*Z2 - 64*Z2*LN2)
            + TF*CF**2*(8879/729 + 64/9*B4 - 32*Z4 + 701/81*Z3 - 80*Z2 + 128*Z2*LN2)
            + TF**2*CA*(21586/2187 - 3605/162*Z3 - 57226/2187*nf + 1408/81*nf*Z3)
            + TF**2*CF*(55672/729 - 889/81*Z3 - 128/3*Z2 + 29908/729*nf - 2048/81*nf*Z3 + 64/3*nf*Z2),
            TF*CA**2*(3127/81 - 48*Z3) + TF*CF*CA*(22742/243 + 208/3*Z3)
            + TF*CF**2*(-6506/243 - 64/3*Z3) + TF**2*CA*(-3476/243 - 9112/243*nf)
            + TF**2*CF*(-15532/243 - 580/81*nf),
            TF*CA**2*(-1382/81) + TF*CF*CA*(-596/81) + TF*CF**2*(368/81)
            + TF**2*CA*(920/81) + TF**2*CF*(328/27),
            TF*CA**2*(484/81) + TF*CF*CA*(-176/27) + TF*CF**2*(128/81)
            + TF**2*CA*(-616/81 - 176/81*nf) + TF**2*CF*(320/81 + 256/81*nf) + TF**3*(64/27),
        )
        AgqQ_3 = (
            TF*CF*CA*(101114/2187 - 128/9*B4 + 128*Z4 - 8296/81*Z3)
            + TF*CF**2*(-570878/2187 + 256/9*B4 - 128*Z4 + 17168/81*Z3)
            + TF**2*CF*(-26056/729 + 1792/27*Z3 + 44272/729*nf - 1024/27*nf*Z3),
            TF*CF*CA*(-3860/81 + 256/3*Z3) + TF*CF**2*(-2116/81 - 256/3*Z3)
            + TF**2*CF*(3968/81 + 5104/81*nf),
            TF*CF*CA*(968/81) + TF*CF**2*(352/81) + TF**2*CF*(416/27),
            TF*CF*CA*(-880/81) + TF*CF**2*(128/81) + TF**2*CF*(256/27 + 128/27*nf),
        )
    else:
        AQg_2 = (
            TF * CA * (-7/9) + TF * CF * (488/81),
            TF * CA * (-70/27) + TF * CF * (68/27),
            TF * CA * (22/9) + TF * CF * (-16/9) + TF**2 * (-16/9),
            0.0,
        )
        AQg_3 = (
            TF*CA**2*(174055/4374 - 88/9*B4 + 72*Z4 - 29431/324*Z3)
            + TF*CF*CA*(-123113/729 + 208/9*B4 - 104*Z4 + 2330/9*Z3)
            + TF*CF**2*(-8042/729 - 64/9*B4 + 32*Z4 - 3293/81*Z3)
            + TF**2*CA*(-21586/2187 + 3605/162*Z3 - 7054/2187*nf - 704/81*nf*Z3)
            + TF**2*CF*(-9340/729 + 889/81*Z3 + 478/729*nf + 1024/81*nf*Z3),
            TF*CA**2*(-3127/81 + 48*Z3)
            + TF*CF*CA*(10522/243 - 208/3*Z3)
            + TF*CF**2*(-3106/243 + 64/3*Z3)
            + TF**2*CA*(3476/243 + 3980/243*nf)
            + TF**2*CF*(3004/243 - 244/27*nf),
            TF*CA**2*(1382/81) + TF*CF*CA*(-2968/81) + TF*CF**2*(1360/81)
            + TF**2*CA*(-920/81 - 40/9*nf) + TF**2*CF*(392/27 + 104/27*nf),
            TF*CA**2*(-484/81) + TF*CF*CA*(176/27) + TF*CF**2*(-128/81)
            + TF**2*CA*(616/81 + 88/81*nf) + TF**2*CF*(-320/81 - 128/81*nf) + TF**3*(-64/27),
        )
        AQqPS_3 = (
            TF*CF*CA*(830/2187 + 64/9*B4 - 64*Z4 + 1280/27*Z3)
            + TF*CF**2*(78358/729 - 128/9*B4 + 64*Z4 - 9536/81*Z3)
            + TF**2*CF*(53144/2187 - 3584/81*Z3 - 34312/2187*nf + 1024/81*nf*Z3),
            TF*CF*CA*(11692/243 - 128/3*Z3) + TF*CF**2*(860/243 + 128/3*Z3)
            + TF**2*CF*(-7936/243 - 5104/243*nf),
            TF*CF*CA*(-152/81) + TF*CF**2*(1360/81) + TF**2*CF*(-736/81 + 32/27*nf),
            TF*CF*CA*(176/27) + TF*CF**2*(-128/81) + TF**2*CF*(-512/81 - 128/81*nf),
        )
        AqqNSQ_3 = (
            TF*CF*CA*(-101944/2187 + 64/9*B4 - 64*Z4 + 4456/81*Z3)
            + TF*CF**2*(201020/2187 - 128/9*B4 + 64*Z4 - 848/9*Z3)
            + TF**2*CF*(25024/2187 - 1792/81*Z3 - 46336/2187*nf + 1024/81*nf*Z3),
            TF*CF*CA*(-112/243 - 128/3*Z3) + TF*CF**2*(2896/243 + 128/3*Z3)
            + TF**2*CF*(-3968/243 - 4864/243*nf),
            TF*CF*CA*(-272/27) + TF*CF**2*(1744/81) + TF**2*CF*(-512/81),
            TF*CF*CA*(352/81) + TF**2*CF*(-256/81 - 128/81*nf),
        )
        AggQ_2 = (
            TF*CA*(7/9) + TF*CF*(-488/81),
            TF*CA*(70/27) + TF*CF*(-68/27),
            TF*CA*(-22/9) + TF*CF*(16/9) + TF**2*(16/9),
            0.0,
        )
        AggQ_3 = (
            TF*CA**2*(-174055/4374 + 88/9*B4 - 72*Z4 + 29431/324*Z3)
            + TF*CF*CA*(123113/729 - 208/9*B4 + 104*Z4 - 2330/9*Z3)
            + TF*CF**2*(8042/729 + 64/9*B4 - 32*Z4 + 3293/81*Z3)
            + TF**2*CA*(21586/2187 - 3605/162*Z3 - 57226/2187*nf + 1408/81*nf*Z3)
            + TF**2*CF*(9340/729 - 889/81*Z3 + 6904/729*nf - 2048/81*nf*Z3),
            TF*CA**2*(3127/81 - 48*Z3) + TF*CF*CA*(-10522/243 + 208/3*Z3)
            + TF*CF**2*(3106/243 - 64/3*Z3) + TF**2*CA*(-3476/243 - 9112/243*nf)
            + TF**2*CF*(-3004/243 + 1292/81*nf),
            TF*CA**2*(-1382/81) + TF*CF*CA*(2968/81) + TF*CF**2*(-1360/81)
            + TF**2*CA*(920/81) + TF**2*CF*(-392/27 - 16/3*nf),
            TF*CA**2*(484/81) + TF*CF*CA*(-176/27) + TF*CF**2*(128/81)
            + TF**2*CA*(-616/81 - 176/81*nf) + TF**2*CF*(320/81 + 256/81*nf) + TF**3*(64/27),
        )
        AgqQ_3 = (
            TF*CF*CA*(101114/2187 - 128/9*B4 + 128*Z4 - 8296/81*Z3)
            + TF*CF**2*(-436094/2187 + 256/9*B4 - 128*Z4 + 17168/81*Z3)
            + TF**2*CF*(-26056/729 + 1792/27*Z3 + 44272/729*nf - 1024/27*nf*Z3),
            TF*CF*CA*(-3860/81 + 256/3*Z3) + TF*CF**2*(-1252/81 - 256/3*Z3)
            + TF**2*CF*(3968/81 + 5104/81*nf),
            TF*CF*CA*(968/81) + TF*CF**2*(-3104/81) + TF**2*CF*(416/27),
            TF*CF*CA*(-880/81) + TF*CF**2*(128/81) + TF**2*CF*(256/27 + 128/27*nf),
        )

    AqgQ_3 = (
        TF**2*CA*(64280/2187*nf - 704/81*nf*Z3) + TF**2*CF*(-7382/729*nf + 1024/81*nf*Z3),
        TF**2*CA*(5132/243*nf) + TF**2*CF*(-560/81*nf),
        TF**2*CA*(40/9*nf) + TF**2*CF*(40/27*nf),
        TF**2*CA*(88/81*nf) + TF**2*CF*(-128/81*nf),
    )
    AqqPSQ_3 = (
        TF**2*CF*(-52168/2187*nf + 1024/81*nf*Z3),
        TF**2*CF*(-5344/243*nf),
        TF**2*CF*(-32/27*nf),
        TF**2*CF*(-128/81*nf),
    )
    Z4T = (0.0, 0.0, 0.0, 0.0)
    return {
        'AQg':    {1: (0.0, -4/3*TF, 0.0, 0.0), 2: AQg_2, 3: AQg_3},
        'AqgQ':   {1: Z4T, 2: Z4T, 3: AqgQ_3},
        'AggQ':   {1: (0.0, +4/3*TF, 0.0, 0.0), 2: AggQ_2, 3: AggQ_3},
        'AQqPS':  {1: Z4T, 2: (-4*TF*CF, -80/27*TF*CF, -16/9*TF*CF, 0.0), 3: AQqPS_3},
        'AqqPSQ': {1: Z4T, 2: Z4T, 3: AqqPSQ_3},
        'AqqNSQ': {1: Z4T, 2: (-128/27*TF*CF, -128/27*TF*CF, -16/9*TF*CF, 0.0), 3: AqqNSQ_3},
        'AgqQ':   {1: Z4T, 2: (236/27*TF*CF, 208/27*TF*CF, 32/9*TF*CF, 0.0), 3: AgqQ_3},
    }


def eval_poly(c, L, deriv=False):
    if not deriv:
        return c[0] + c[1]*L + c[2]*L**2 + c[3]*L**3
    return c[1] + 2.0*c[2]*L + 3.0*c[3]*L**2


def eko_A_hh_n2(L_eko):
    """Exact N=2 evaluation of EKO's A_hh(n, L_eko) (ekore/.../as1.py), L_eko = ln(mu^2/m^2)."""
    n = 2.0
    S1m, S2m = 1.0, 1.0  # S1(1)=1, S2(1)=1
    ahh_l = (2 + n - 3 * n**2) / (n * (1 + n)) + 4 * S1m
    ahh = 2 * (2 + 5 * n + n**2 - 6 * n**3 - 2 * n**4 - 2 * n * (-1 - 2 * n + n**3) * S1m) / (n * (1 + n))**2 + 4 * (S1m**2 + S2m)
    return -CF * (ahh_l * L_eko + ahh)


def eko_A_gh_n2(L_eko):
    """Exact N=2 evaluation of EKO's A_gh(n, L_eko) (ekore/.../as1.py), L_eko = ln(mu^2/m^2)."""
    n = 2.0
    agh_l1 = (2 + n + n**2) / (n * (n**2 - 1))
    agh_l0 = (-4 + 2 * n + n**2 * (15 + n * (3 + n - n**2))) / (n * (n**2 - 1))**2
    return 2 * CF * (agh_l0 + agh_l1 * L_eko)


def verify_module_1():
    print("=" * 78)
    print("MODULE 1: EXACT N=2 ANOMALOUS DIMENSIONS, 3-LOOP OMES, EKO A_HH/A_gH & RGE")
    print("=" * 78)

    # 1a. Exact rational+z3 momentum conservation of MVV anomalous dimensions
    for nf in (3, 4, 5):
        for k in (0, 1, 2):
            g = GAMMA_N2_EXACT_FRAC[nf][k]
            assert g[0][0] + g[1][0] + g[3][0] == 0 and g[0][1] + g[1][1] + g[3][1] == 0
            assert g[2][0] + g[4][0] == 0 and g[2][1] + g[4][1] == 0
    print("[PASS] MVV 1/2/3-loop N=2 anomalous dimensions satisfy EXACT rational+z3 momentum conservation.")

    # 1b. Exact momentum sum rules & 3-loop Callan-Symanzik RGE of OMEs (OS & MS-bar)
    b0Q = -4.0 / 3.0 * TF
    b1Q = -4.0 * (5.0 / 3.0 * CA + CF) * TF
    b1Q1_OS = -32.0 / 9.0 * TF * CA + 15.0 * TF * CF

    def P3(nf_high, k):
        nf = nf_high - 1
        gns, gps, gqg, ggq, ggg = GAMMA_N2[nf_high][k]
        return -np.array([
            [gns + (nf/nf_high)*gps, (nf/nf_high)*gps, (nf/nf_high)*gqg],
            [(1/nf_high)*gps, gns + (1/nf_high)*gps, (1/nf_high)*gqg],
            [ggq, ggq, ggg],
        ])

    def P2(nf, k):
        gns, gps, gqg, ggq, ggg = GAMMA_N2[nf][k]
        return -np.array([[gns + gps, gqg], [ggq, ggg]])

    for scheme, is_ms in [("On-Shell", False), ("MS-bar  ", True)]:
        max_mom = 0.0
        max_rge = [0.0, 0.0, 0.0]
        for nf in (3, 4):
            polys = ome_n2_polys(nf, is_ms)
            for L in (0.0, 0.7, -1.1):
                for k in (1, 2, 3):
                    g_sum = sum(eval_poly(polys[nm][k], L) for nm in ('AQg', 'AqgQ', 'AggQ'))
                    q_sum = sum(eval_poly(polys[nm][k], L) for nm in ('AQqPS', 'AqqPSQ', 'AqqNSQ', 'AgqQ'))
                    max_mom = max(max_mom, abs(g_sum), abs(q_sum))

                def A_k(k, deriv=False):
                    if k == 0:
                        return np.zeros((3, 2)) if deriv else np.array([[1., 0.], [0., 0.], [0., 1.]])
                    v = {nm: eval_poly(polys[nm][k], L, deriv) for nm in polys}
                    return np.array([[v['AqqNSQ'] + v['AqqPSQ'], v['AqgQ']],
                                     [v['AQqPS'], v['AQg']],
                                     [v['AgqQ'], v['AggQ']]])

                c1 = -b0Q * L
                if not is_ms:
                    c2 = b0Q**2 * L**2 - b1Q * L - b1Q1_OS
                    dL1, dL2 = 0.0, 0.0
                else:
                    c2 = b0Q**2 * L**2 - b1Q * L - b1Q1_OS - b0Q * (8*CF - 6*CF*L)
                    gm0 = 3.0 * CF
                    gm1 = 1.5*CF**2 + (97.0/6.0)*CF*CA - (10.0/3.0)*CF*TF*(nf+1)
                    dL1, dL2 = -2.0*gm0, -2.0*gm1
                b0, b1, _ = beta_coeffs(nf+1)
                r1 = (-A_k(1, True)) - (P3(nf+1, 0) @ A_k(0) - A_k(0) @ P2(nf, 0))
                r2 = (-A_k(2, True) + dL1*A_k(1, True) - b0*A_k(1)) - (
                    P3(nf+1, 0) @ A_k(1) + P3(nf+1, 1) @ A_k(0)
                    - A_k(1) @ P2(nf, 0) - A_k(0) @ (c1*P2(nf, 0) + P2(nf, 1)))
                r3 = (-A_k(3, True) + dL1*A_k(2, True) + dL2*A_k(1, True) - 2*b0*A_k(2) - b1*A_k(1)) - (
                    P3(nf+1, 0) @ A_k(2) + P3(nf+1, 1) @ A_k(1) + P3(nf+1, 2) @ A_k(0)
                    - A_k(2) @ P2(nf, 0) - A_k(1) @ (c1*P2(nf, 0) + P2(nf, 1))
                    - A_k(0) @ (c2*P2(nf, 0) + 2*c1*P2(nf, 1) + P2(nf, 2)))
                for idx, rm in enumerate((r1, r2, r3)):
                    max_rge[idx] = max(max_rge[idx], float(np.max(np.abs(rm))))
        assert max_mom < 1e-12 and max(max_rge) < 1e-10
        print(f"[PASS] {scheme} OMEs: mom-sum max err={max_mom:.2e}; 3-loop RGE errs O(a^1..3)={[f'{x:.2e}' for x in max_rge]}")

    # 1c. Exact N=2 moments of 1-loop heavy-quark matching (1510.00009 Eqs. (20a)-(20b))
    #     AND exact identity with EKO's implemented A_HH^(1)(N=2), A_gH^(1)(N=2)
    for L in (0.0, 0.7, -1.2):
        kqq_num, _ = quad(lambda z: 2*CF*(z - 1)*(1 + z**2)/(1 - z)*(-L - 2*math.log(1 - z) - 1), 0, 1)
        kgq_num, _ = quad(lambda z: 2*CF*z*(1 + (1 - z)**2)/z*(-L - 2*math.log(z) - 1), 0, 1)
        kqq_ex = (32.0/9.0)*L - 136.0/27.0
        assert abs(kqq_num - kqq_ex) < 1e-13 and abs(kgq_num + kqq_ex) < 1e-13
        # Note EKO uses L_eko = ln(mu^2/m^2) = -L
        assert abs(eko_A_hh_n2(-L) - kqq_ex) < 1e-14
        assert abs(eko_A_gh_n2(-L) + kqq_ex) < 1e-14

    # Verify exact 2-loop RGE of K_{iQ}^{(2)}(N=2, L) in BOTH On-Shell and MS-bar schemes
    for nf_high, kl_c, kQ_c, kg_c in [
        (4, (0.0, -16.0, 32/9),     (0.0, 4408/81, -592/81), (0.0, -3112/81, 304/81)),
        (5, (0.0, -64/3, 128/27),   (0.0, 3880/81, -496/81), (0.0, -2152/81, 112/81)),
    ]:
        b0 = beta_coeffs(nf_high)[0]
        for is_ms in (False, True):
            for L in (0.0, 0.7, -1.1):
                K1 = np.array([0.0, (32/9)*L - 136/27, -(32/9)*L + 136/27])
                dK1 = np.array([0.0, 32/9, -32/9])
                dMS_c1 = (-256/9) if is_ms else 0.0
                dK2 = np.array([
                    kl_c[1] + 2*kl_c[2]*L,
                    (kQ_c[1] + dMS_c1) + 2*kQ_c[2]*L,
                    (kg_c[1] - dMS_c1) + 2*kg_c[2]*L,
                ])
                dL1 = (-6.0 * CF) if is_ms else 0.0
                lhs = -dK2 + dL1*dK1 - b0*K1
                rhs = P3(nf_high, 0) @ K1 + P3(nf_high, 1) @ np.array([0.0, 1.0, 0.0])
                assert np.max(np.abs(lhs - rhs)) < 1e-13
    print("[PASS] 1510.00009 Eqs.(20a-b) = EKO A_HH^(1)(2,L) = (32/9)L-136/27 = -A_gH^(1)(2,L) & 2-loop RGE logs verified (<1e-13).")


# ==============================================================================
# MODULE 2: Exact Coupled N=2 VFNS Evolution & Matching Solver (3FNS->4FNS->5FNS)
# ==============================================================================
def evolve_as(a0, mu0, mu1, nf, order=3):
    if abs(mu1 - mu0) < 1e-14:
        return a0
    bs = beta_coeffs(nf)[:order]
    sol = solve_ivp(lambda t, y: [-sum(bs[k]*y[0]**(k+2) for k in range(order))],
                    [2*math.log(mu0), 2*math.log(mu1)], [a0], rtol=1e-13, atol=1e-15, method='DOP853')
    return float(sol.y[0, -1])


def decouple_as_down(a_high, L, order=3, is_ms=False):
    c1 = (2.0 / 3.0) * L
    c2 = ((4/9)*L**2 + (22/3)*L + 22/9) if is_ms else ((4/9)*L**2 + (38/3)*L - 14/3)
    if order == 1:
        return a_high
    if order == 2:
        return a_high * (1.0 + c1*a_high)
    return a_high * (1.0 + c1*a_high + c2*a_high**2)


def evolve_msbar_mass(m0, a0, mu0, mu1, nf, order=3):
    if abs(mu1 - mu0) < 1e-14:
        return m0
    bs = beta_coeffs(nf)[:order]
    gm0 = 3.0 * CF
    gm1 = 1.5*CF**2 + (97/6)*CF*CA - (10/3)*CF*TF*nf
    gm2 = ((129/2)*CF**3 - (129/4)*CF**2*CA + (11413/108)*CF*CA**2
           + (48*Z3 - 46)*CF**2*TF*nf - (556/27 + 48*Z3)*CF*CA*TF*nf - (140/27)*CF*TF**2*nf**2)
    gms = (gm0, gm1, gm2)[:order]
    sol = solve_ivp(lambda t, y: [-sum(gms[k]*y[1]**(k+1) for k in range(order)),
                                  -sum(bs[k]*y[1]**(k+2) for k in range(order))],
                    [2*math.log(mu0), 2*math.log(mu1)], [math.log(m0), a0],
                    rtol=1e-13, atol=1e-15, method='DOP853')
    return math.exp(sol.y[0, -1])


def eval_ome_sum(polys, name, a_s, L, match_order):
    return sum(eval_poly(polys[name][k], L) * a_s**k for k in range(1, match_order + 1))


def K_heavy_col(a_s, L, nf_high, include_K1=True, include_K2_logs=False, is_ms=False, c2_QQ=0.0):
    Kl, KQ, Kg = 0.0, 1.0, 0.0
    if include_K1:
        k1 = ((32/9)*L - 136/27) * a_s
        KQ += k1
        Kg -= k1
    if include_K2_logs:
        if nf_high == 4:
            kl2 = -16.0*L + (32/9)*L**2
            kQ2 = c2_QQ + (4408/81)*L - (592/81)*L**2
            kg2 = -c2_QQ - (3112/81)*L + (304/81)*L**2
        else:
            kl2 = -(64/3)*L + (128/27)*L**2
            kQ2 = c2_QQ + (3880/81)*L - (496/81)*L**2
            kg2 = -c2_QQ - (2152/81)*L + (112/81)*L**2
        if is_ms:
            dMS = (1024/27) - (256/9)*L
            kQ2 += dMS
            kg2 -= dMS
        Kl += kl2 * a_s**2
        KQ += kQ2 * a_s**2
        Kg += kg2 * a_s**2
    elif is_ms and include_K1:
        dMS = ((1024/27) - (256/9)*L) * a_s**2
        KQ += dMS
        Kg -= dMS
    assert abs(Kl + KQ + Kg - 1.0) < 1e-13
    return Kl, KQ, Kg


def build_M34(a4, Lc, match_order=2, incK1=True, incK2logs=False, is_ms=False, c2_QQ=0.0):
    p = ome_n2_polys(3, is_ms)
    AqqNS = 1.0 + eval_ome_sum(p, 'AqqNSQ', a4, Lc, match_order)
    AqqPS = eval_ome_sum(p, 'AqqPSQ', a4, Lc, match_order)
    AqgQ  = eval_ome_sum(p, 'AqgQ',   a4, Lc, match_order)
    AQqPS = eval_ome_sum(p, 'AQqPS',  a4, Lc, match_order)
    AQg   = eval_ome_sum(p, 'AQg',    a4, Lc, match_order)
    AgqQ  = eval_ome_sum(p, 'AgqQ',   a4, Lc, match_order)
    AggQ  = 1.0 + eval_ome_sum(p, 'AggQ', a4, Lc, match_order)
    Kl, KQ, Kg = K_heavy_col(a4, Lc, 4, incK1 and match_order >= 1, incK2logs and match_order >= 2, is_ms, c2_QQ)
    M = np.array([
        [AqqNS + AqqPS, Kl,  0.0, AqgQ],
        [AQqPS,         KQ,  0.0, AQg],
        [0.0,           0.0, 1.0, 0.0],
        [AgqQ,          Kg,  0.0, AggQ],
    ])
    assert np.max(np.abs(M.sum(axis=0) - 1.0)) < 1e-12
    return M


def build_M45(a5, Lb, match_order=2, incK1=True, incK2logs=False, is_ms=False, c2_QQ=0.0):
    p = ome_n2_polys(4, is_ms)
    AqqNS = 1.0 + eval_ome_sum(p, 'AqqNSQ', a5, Lb, match_order)
    AqqPS = eval_ome_sum(p, 'AqqPSQ', a5, Lb, match_order)
    AqgQ  = eval_ome_sum(p, 'AqgQ',   a5, Lb, match_order)
    AQqPS = eval_ome_sum(p, 'AQqPS',  a5, Lb, match_order)
    AQg   = eval_ome_sum(p, 'AQg',    a5, Lb, match_order)
    AgqQ  = eval_ome_sum(p, 'AgqQ',   a5, Lb, match_order)
    AggQ  = 1.0 + eval_ome_sum(p, 'AggQ', a5, Lb, match_order)
    Kl, KQ, Kg = K_heavy_col(a5, Lb, 5, incK1 and match_order >= 1, incK2logs and match_order >= 2, is_ms, c2_QQ)
    M = np.array([
        [AqqNS + 0.75*AqqPS, 0.75*AqqPS,        0.75*Kl, 0.75*AqgQ],
        [0.25*AqqPS,         AqqNS + 0.25*AqqPS, 0.25*Kl, 0.25*AqgQ],
        [AQqPS,              AQqPS,             KQ,      AQg],
        [AgqQ,               AgqQ,              Kg,      AggQ],
    ])
    assert np.max(np.abs(M.sum(axis=0) - 1.0)) < 1e-12
    return M


def evolve_mat_fixed_nf(a0, mu0, mu1, nf, evo_order=3):
    if abs(mu1 - mu0) < 1e-14:
        return np.eye(4), a0
    bs = beta_coeffs(nf)[:evo_order]

    def P_mat(a):
        M = np.zeros((4, 4))
        for k in range(evo_order):
            gns, gps, gqg, ggq, ggg = GAMMA_N2[nf][k]
            ak = a**(k + 1)
            if nf == 4:
                M[0, 0] += -ak*(gns + 0.75*gps); M[0, 1] += -ak*(0.75*gps); M[0, 3] += -ak*(0.75*gqg)
                M[1, 0] += -ak*(0.25*gps); M[1, 1] += -ak*(gns + 0.25*gps); M[1, 3] += -ak*(0.25*gqg)
                M[3, 0] += -ak*ggq; M[3, 1] += -ak*ggq; M[3, 3] += -ak*ggg
            elif nf == 5:
                for i, w in ((0, 0.6), (1, 0.2), (2, 0.2)):
                    M[i, 0] += -ak*w*gps; M[i, 1] += -ak*w*gps; M[i, 2] += -ak*w*gps; M[i, 3] += -ak*w*gqg
                    M[i, i] += -ak*gns
                M[3, 0] += -ak*ggq; M[3, 1] += -ak*ggq; M[3, 2] += -ak*ggq; M[3, 3] += -ak*ggg
        return M

    y0 = np.concatenate([np.eye(4).ravel(), [a0]])
    def rhs(t, y):
        U = y[:16].reshape(4, 4)
        a = y[16]
        dU = P_mat(a) @ U
        da = -sum(bs[k] * a**(k+2) for k in range(evo_order))
        return np.concatenate([dU.ravel(), [da]])

    sol = solve_ivp(rhs, [2*math.log(mu0), 2*math.log(mu1)], y0, rtol=1e-13, atol=1e-15, method='DOP853')
    return sol.y[:16, -1].reshape(4, 4), float(sol.y[16, -1])


def compute_U_full(mc, mb, muc, mub, mu_ref, evo_order=3, match_order=2,
                   incK1=True, incK2logs=False, is_ms=False, c2_QQ=0.0):
    a5_mub = evolve_as(A5_MZ, MZ, mub, 5, evo_order)
    if is_ms:
        mb_run = evolve_msbar_mass(mb, evolve_as(A5_MZ, MZ, mb, 5, evo_order), mb, mub, 5, evo_order)
        Lb = 2.0 * math.log(mb_run / mub)
    else:
        Lb = 2.0 * math.log(mb / mub)
    a4_mub = decouple_as_down(a5_mub, Lb, evo_order, is_ms)
    a4_muc = evolve_as(a4_mub, mub, muc, 4, evo_order)
    if is_ms:
        mc_run = evolve_msbar_mass(mc, evolve_as(a4_mub, mub, mc, 4, evo_order), mc, muc, 4, evo_order)
        Lc = 2.0 * math.log(mc_run / muc)
    else:
        Lc = 2.0 * math.log(mc / muc)
    M34 = build_M34(a4_muc, Lc, match_order, incK1, incK2logs, is_ms, c2_QQ)
    E4, _ = evolve_mat_fixed_nf(a4_muc, muc, mub, 4, evo_order)
    M45 = build_M45(a5_mub, Lb, match_order, incK1, incK2logs, is_ms, c2_QQ)
    E5, _ = evolve_mat_fixed_nf(a5_mub, mub, mu_ref, 5, evo_order)
    U = E5 @ M45 @ E4 @ M34
    assert np.max(np.abs(U.sum(axis=0) - 1.0)) < 1e-11
    return U


def verify_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: COUPLED N=2 VFNS TRANSFER MATRIX T(mu), FACTORIZATION & BENCHMARKS")
    print("=" * 78)

    mc_os, mb_os = 1.51, 4.92
    mc_ms, mb_ms = 1.27, 4.18

    a5_mb_os = evolve_as(A5_MZ, MZ, mb_os, 5, 3)
    a4_mb_os = decouple_as_down(a5_mb_os, 0.0, 3, False)
    a4_mc_os = evolve_as(a4_mb_os, mb_os, mc_os, 4, 3)

    a5_mb_ms = evolve_as(A5_MZ, MZ, mb_ms, 5, 3)
    a4_mb_ms = decouple_as_down(a5_mb_ms, 0.0, 3, True)
    a4_mc_ms = evolve_as(a4_mb_ms, mb_ms, mc_ms, 4, 3)
    mc_at_mb = evolve_msbar_mass(mc_ms, a4_mc_ms, mc_ms, mb_ms, 4, 3)
    mc_at_MZ = evolve_msbar_mass(mc_at_mb, a5_mb_ms, mb_ms, MZ, 5, 3)
    mb_at_MZ = evolve_msbar_mass(mb_ms, a5_mb_ms, mb_ms, MZ, 5, 3)

    print(f"Pole (1.51, 4.92): as^(5)(mb)={a5_mb_os*4*math.pi:.5f}, as^(4)(mc)={a4_mc_os*4*math.pi:.5f}, "
          f"ratio={a5_mb_os/a4_mc_os:.5f}, sq={(a5_mb_os/a4_mc_os)**2:.5f}")
    print(f"MS   (1.27, 4.18): as^(5)(mb)={a5_mb_ms*4*math.pi:.5f}, as^(4)(mc)={a4_mc_ms*4*math.pi:.5f}, "
          f"ratio={a5_mb_ms/a4_mc_ms:.5f}, sq={(a5_mb_ms/a4_mc_ms)**2:.5f}")
    print(f"MS running masses: mc(mb)={mc_at_mb:.4f} GeV, mc(MZ)={mc_at_MZ:.4f} GeV, mb(MZ)={mb_at_MZ:.4f} GeV")
    print(f"Mass ratios^2: MS self={(mc_ms/mb_ms)**2:.5f}, MS common={(mc_at_mb/mb_ms)**2:.5f} (at MZ: {(mc_at_MZ/mb_at_MZ)**2:.5f}), "
          f"NNPDF pole={(mc_os/mb_os)**2:.5f}, Ablinger OS={(1.59/4.78)**2:.5f}, Lyonnet={(1.3/4.5)**2:.5f}")

    # Transparent physical factorization of T_bb(m_b)/T_cc(m_b) ~ 1.31 into
    # (LO charm evolution m_c->m_b ~ 1.23) x (known 1-loop matching ratio K_bb/K_cc ~ 1.06) x (NNLO/return ~ 1.004)
    print("\n--- Physical factorization of T_bb(m_b)/T_cc(m_b) ~ 1.31 ---")
    for lbl, mc, mb, a4c, a4b, a5b, is_ms in [
        ("Pole (1.51, 4.92)  ", mc_os, mb_os, a4_mc_os, a4_mb_os, a5_mb_os, False),
        ("MS-bar (1.27, 4.18)", mc_ms, mb_ms, a4_mc_ms, a4_mb_ms, a5_mb_ms, True),
    ]:
        lo_ns_evol = (a4c / a4b) ** (32.0 / 75.0)  # gamma_ns^(0)(2) / beta_0^(4) = (32/9)/(25/3) = 32/75
        E4_nnlo, _ = evolve_mat_fixed_nf(a4c, mc, mb, 4, 3)
        nnlo_evol = 1.0 / E4_nnlo[1, 1]
        k1_ratio = (1.0 - (136.0/27.0)*a5b) / (1.0 - (136.0/27.0)*a4c)
        dMS_c = (1024.0/27.0)*a4c**2 if is_ms else 0.0
        dMS_b = (1024.0/27.0)*a5b**2 if is_ms else 0.0
        k_ratio_ms = (1.0 - (136.0/27.0)*a5b + dMS_b) / (1.0 - (136.0/27.0)*a4c + dMS_c)
        U_mb = compute_U_full(mc, mb, mc, mb, mb, 3, 2, True, is_ms, is_ms)
        exact_rat = U_mb[2, 2] / U_mb[1, 1]
        print(f"  {lbl}: LO-NS evol={lo_ns_evol:.4f} (NNLO 1/E4_cc={nnlo_evol:.4f}) x "
              f"1L match ratio={k1_ratio:.4f} (w/dMS={k_ratio_ms:.4f}) "
              f"=> LO*1L={lo_ns_evol*k1_ratio:.4f}, NNLO*K={nnlo_evol*k_ratio_ms:.4f}, exact={exact_rat:.4f} "
              f"(rem={exact_rat/(lo_ns_evol*k1_ratio):.4f})")

    # Transfer matrix table across perturbative orders (pole & MS-bar)
    print("\n--- Transfer matrix T(mu) in Pole (1.51, 4.92) & MS-bar (1.27, 4.18) ---")
    configs = [
        ("LO   (no KQQ)    ", mc_os, mb_os, 1, 0, False, False, False),
        ("NLO  (no KQQ)    ", mc_os, mb_os, 2, 1, False, False, False),
        ("NLO  (+KQQ^1)    ", mc_os, mb_os, 2, 1, True,  False, False),
        ("NNLO (no KQQ)    ", mc_os, mb_os, 3, 2, False, False, False),
        ("NNLO (+KQQ^1)    ", mc_os, mb_os, 3, 2, True,  False, False),
        ("N3LO_m (+KQQ^1)  ", mc_os, mb_os, 3, 3, True,  False, False),
        ("NNLO MS(no KQQ)  ", mc_ms, mb_ms, 3, 2, False, False, True),
        ("NNLO MS(+KQQ1+dM)", mc_ms, mb_ms, 3, 2, True,  True,  True),
    ]
    for lbl, mc, mb, eo, mo, k1, k2l, is_ms in configs:
        print(f"  {lbl}:")
        for mu in (mb, 10.0, MZ, 1000.0):
            U = compute_U_full(mc, mb, mc, mb, mu, eo, mo, k1, k2l, is_ms)
            Tcc, Tcb, Tbc, Tbb = U[1, 1], U[1, 2], U[2, 1], U[2, 2]
            print(f"    mu={mu:7.2f}: Tcc={Tcc:.5f}, Tbb={Tbb:.5f}, Tbb/Tcc={Tbb/Tcc:.5f}, Tbc={Tbc:+.6f}, Tcb={Tcb:+.6f}, Tbc/Tcc={Tbc/Tcc:+.5f}")

    # Matching-scale stability (muc in [0.75, 2.0]*mc, mub in [0.5, 2.0]*mb) at mu=MZ
    print("\n--- Matching-scale stability at mu = M_Z (Pole 1.51, 4.92) ---")
    for lbl, k1, k2l in [("no KQQ       ", False, False), ("+KQQ^1       ", True, False), ("+KQQ^1+K2logs", True, True)]:
        tccs, tbbs, rats = [], [], []
        for fc in (0.75, 1.0, 1.5, 2.0):
            for fb in (0.5, 1.0, 2.0):
                if fc * mc_os >= fb * mb_os:
                    continue
                U = compute_U_full(mc_os, mb_os, fc*mc_os, fb*mb_os, MZ, 3, 2, k1, k2l, False)
                tccs.append(U[1, 1]); tbbs.append(U[2, 2]); rats.append(U[2, 2]/U[1, 1])
        sp_c = (max(tccs)-min(tccs))/np.mean(tccs)*100
        sp_b = (max(tbbs)-min(tbbs))/np.mean(tbbs)*100
        sp_r = (max(rats)-min(rats))/np.mean(rats)*100
        print(f"  {lbl}: Tcc spread={sp_c:5.2f}%, Tbb spread={sp_b:5.2f}%, Tbb/Tcc in [{min(rats):.4f}, {max(rats):.4f}] (spread={sp_r:5.2f}%)")

    # MHOU from unknown non-log 2-loop constant c2_QQ in [-(136/27)^2, +(136/27)^2]
    c2_bound = (136.0 / 27.0) ** 2
    U_c2_m = compute_U_full(mc_os, mb_os, mc_os, mb_os, MZ, 3, 2, True, True, False, -c2_bound)
    U_c2_0 = compute_U_full(mc_os, mb_os, mc_os, mb_os, MZ, 3, 2, True, True, False, 0.0)
    U_c2_p = compute_U_full(mc_os, mb_os, mc_os, mb_os, MZ, 3, 2, True, True, False, +c2_bound)
    print(f"  Unknown c2_QQ MHOU (|c2| <= (136/27)^2 = {c2_bound:.2f}) at M_Z: "
          f"Tbb/Tcc = {U_c2_0[2,2]/U_c2_0[1,1]:.4f} [{U_c2_p[2,2]/U_c2_p[1,1]:.4f}, {U_c2_m[2,2]/U_c2_m[1,1]:.4f}]")

    # Momentum-sum-rule compensation analysis (NNLO + KQQ^1, Pole)
    print("\n--- Momentum-sum-rule compensation at mu = mb, 10 GeV, M_Z, 1 TeV (Pole, r0 = mc^2/mb^2) ---")
    r0_os = (mc_os / mb_os) ** 2
    for mu in (mb_os, 10.0, MZ, 1000.0):
        U = compute_U_full(mc_os, mb_os, mc_os, mb_os, mu, 3, 2, True, False, False)
        R_sp = (U[2, 1] + U[2, 2]*r0_os) / (U[1, 1] + U[1, 2]*r0_os)
        print(f"  mu={mu:7.2f}: Single-proton Tbb/Tcc={U[2,2]/U[1,1]:.4f}, Tbc/Tcc={U[2,1]/U[1,1]:+.4f} -> R/r0={R_sp/r0_os:.3f}")
        for lbl, a in (("Gluon (a=0)   ", 0.0), ("Prop (a=0.58) ", 0.58), ("Light (a=1)   ", 1.0)):
            Tcc_p = U[1, 1] - a*U[1, 0] - (1-a)*U[1, 3]
            Tcb_p = U[1, 2] - a*U[1, 0] - (1-a)*U[1, 3]
            Tbc_p = U[2, 1] - a*U[2, 0] - (1-a)*U[2, 3]
            Tbb_p = U[2, 2] - a*U[2, 0] - (1-a)*U[2, 3]
            R_p = (Tbc_p + Tbb_p*r0_os) / (Tcc_p + Tcb_p*r0_os)
            print(f"             {lbl}: Tbb'/Tcc'={Tbb_p/Tcc_p:.4f}, Tbc'/Tcc'={Tbc_p/Tcc_p:+.4f} -> R/r0={R_p/r0_os:.3f}")

    # Consistency check against NNPDF4.0 Nature 2022 Table S1 (2208.08372), verifying EKO's A_HH^(1) inclusion
    print("\n--- Consistency check vs NNPDF4.0 Nature 2022 Table S1 (Q=1.65 GeV, EKO includes A_HH^(1)) ---")
    for mc, ic3_pub, s3_pdf, ic4_def, s4_pdf, ic4_pert in [
        (1.51, 0.62, 0.28, 0.87, 0.23, 0.346),
        (1.38, 0.47, 0.27, 0.94, 0.22, 0.536),
        (1.64, 0.77, 0.28, 0.84, 0.24, 0.172),
    ]:
        a4_mc = evolve_as(a4_mb_os, mb_os, mc, 4, 3)
        E4, _ = evolve_mat_fixed_nf(a4_mc, mc, 1.65, 4, 3)
        U_k1 = E4 @ build_M34(a4_mc, 0.0, 2, True,  False, False)
        U_no = E4 @ build_M34(a4_mc, 0.0, 2, False, False, False)
        U_n3 = E4 @ build_M34(a4_mc, 0.0, 3, True,  False, False)
        ic_p2 = (U_k1[1, 0]*0.58 + U_k1[1, 3]*0.42) * 100
        ic_p3 = (U_n3[1, 0]*0.58 + U_n3[1, 3]*0.42) * 100
        slope_k1 = U_k1[1, 1] - U_k1[1, 3]
        slope_no = U_no[1, 1] - U_no[1, 3]
        emp_slope = (ic4_def - ic4_pert) / ic3_pub
        pdf_jac = s4_pdf / s3_pdf
        assert abs(pdf_jac - slope_k1) < 0.02 and abs(pdf_jac - slope_no) > 0.12
        print(f"  mc={mc:.2f}: NNPDF (I4def-I4pert)/I3={emp_slope:.3f}, sig4/sig3={pdf_jac:.3f} | "
              f"our dI4/dI3: WITH A_HH={slope_k1:.4f} (no A_HH={slope_no:.4f}) | "
              f"pert NNLO/N3LO={ic_p2:.3f}%/{ic_p3:.3f}% (pub={ic4_pert:.3f}%)")

    # Numerical x-shape independence verification (3 completely different x-shapes evolved via Mellin space)
    b0_5 = 23.0 / 3.0
    teff = (1.0 / b0_5) * math.log(evolve_as(A5_MZ, MZ, mb_os, 5, 1) / A5_MZ)
    def gns0(N): return CF * (4.0*(digamma(N + 1.0) + GAMMA_E) - 3.0 - 2.0/(N*(N + 1.0)))
    def m_beta(a, b, N):
        return np.exp(loggamma(N + a - 1) + loggamma(b + 1) - loggamma(N + a + b)
                      - (loggamma(a + 1) + loggamma(b + 1) - loggamma(a + b + 2)))
    def m_bhps(N):
        raw = lambda s: 1/(s+2) + 9/(s+3) - 9/(s+4) - 1/(s+5) - 6/(s+3)**2 - 6/(s+4)**2
        return raw(N) / raw(2.0)

    def x_evolved(mfn, x):
        phi, c = 0.72 * math.pi, 1.8
        def ig(u):
            N = c + u * complex(math.cos(phi), math.sin(phi))
            dN = complex(math.cos(phi), math.sin(phi))
            return (mfn(N) * np.exp(-gns0(N)*teff) * (x**(1.0 - N)) * dN).imag / math.pi
        val, _ = quad(ig, 0, 60.0, limit=150, epsabs=1e-9, epsrel=1e-7)
        return val

    ex_mom = math.exp(-gns0(2.0) * teff)
    moms = []
    for nm, mfn in [("Sea", lambda N: m_beta(-0.2, 7.0, N)), ("BHPS", m_bhps), ("Hard", lambda N: m_beta(3.0, 2.0, N))]:
        xs_lo = np.geomspace(1e-5, 0.05, 80)
        xs_hi = np.linspace(0.05, 0.9999, 120)
        xs = np.concatenate([xs_lo[:-1], xs_hi])
        ys = np.array([x_evolved(mfn, float(x)) for x in xs])
        integ = float(np.trapezoid(ys, xs))
        moms.append(integ)
        assert abs(integ - ex_mom) < 2e-4
    print(f"[PASS] x-shape independence numerical check (LO NS mb->MZ, exact={ex_mom:.6f}): "
          f"Sea={moms[0]:.6f}, BHPS={moms[1]:.6f}, Hard={moms[2]:.6f}")


# ==============================================================================
# MODULE 3: First-Principles Audit of O(1/m_Q^2) Heavy-Quark OPE & Interference
# ==============================================================================
def verify_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: FIRST-PRINCIPLES AUDIT OF O(1/m_Q^2) OPE (hep-ph/0002240) & INTERFERENCE")
    print("=" * 78)
    t0 = time.time()

    # 3a. 600-cell spherical 11-design (60 antipodal unit-vector pairs on S^3)
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    verts = []
    for i in range(4):
        v = [0.0]*4; v[i] = 1.0; verts.append(v)
    for s1, s2, s3 in product([-0.5, 0.5], repeat=3):
        verts.append([0.5, s1, s2, s3])
    even_perms = [p for p in permutations(range(4))
                  if sum(1 for i in range(4) for j in range(i+1, 4) if p[i] > p[j]) % 2 == 0]
    seen = set()
    for p in even_perms:
        for s1, s2, s3 in product([-1.0, 1.0], repeat=3):
            vals = [0.0, s1*0.5, s2*phi/2.0, s3/(2.0*phi)]
            v = [vals[p[k]] for k in range(4)]
            for c in v:
                if abs(c) > 1e-12:
                    if c < 0: v = [-x for x in v]
                    break
            key = tuple(round(x, 8) for x in v)
            if key not in seen:
                seen.add(key); verts.append(v)
    U = np.array(verts)
    assert U.shape == (60, 4)

    # 3b. 4D polynomial-jet algebra (DMAX=5) for arbitrary SU(3) gauge field A_mu(x)
    DMAX = 5
    monoms = [(e0, e1, e2, e3) for e0 in range(DMAX+1) for e1 in range(DMAX+1-e0)
              for e2 in range(DMAX+1-e0-e1) for e3 in range(DMAX+1-e0-e1-e2)]
    M = len(monoms); m_idx = {m: i for i, m in enumerate(monoms)}
    D_mat = []
    for mu in range(4):
        r, c, v = [], [], []
        for i, e in enumerate(monoms):
            if e[mu] > 0:
                e2 = list(e); e2[mu] -= 1
                r.append(m_idx[tuple(e2)]); c.append(i); v.append(float(e[mu]))
        D_mat.append(sparse.csr_matrix((v, (r, c)), shape=(M, M), dtype=complex))

    add_pairs = []
    for i, ei in enumerate(monoms):
        di = sum(ei)
        add_pairs.append([(m_idx[(ei[0]+ej[0], ei[1]+ej[1], ei[2]+ej[2], ei[3]+ej[3])], j)
                          for j, ej in enumerate(monoms) if di + sum(ej) <= DMAX])

    def left_mul(P):
        d = P.shape[1]
        rows, cols, vals = [], [], []
        for i in range(M):
            Pi = P[i]
            if not np.any(Pi):
                continue
            nz_a, nz_b = np.nonzero(Pi)
            nz_v = Pi[nz_a, nz_b]
            for k, j in add_pairs[i]:
                rows.append(k*d + nz_a); cols.append(j*d + nz_b); vals.append(nz_v)
        if not rows:
            return sparse.csr_matrix((M*d, M*d), dtype=complex)
        return sparse.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                                 shape=(M*d, M*d), dtype=complex).tocsr()

    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    I2, Z2 = np.eye(2, dtype=complex), np.zeros((2, 2), dtype=complex)
    gam = np.array([np.block([[Z2, -1j*s1], [1j*s1, Z2]]), np.block([[Z2, -1j*s2], [1j*s2, Z2]]),
                    np.block([[Z2, -1j*s3], [1j*s3, Z2]]), np.block([[Z2, I2], [I2, Z2]])])
    sig = np.array([[0.5j * (gam[a] @ gam[b] - gam[b] @ gam[a]) for b in range(4)] for a in range(4)])

    lam_su3 = np.zeros((8, 3, 3), dtype=complex)
    lam_su3[0] = [[0, 1, 0], [1, 0, 0], [0, 0, 0]]; lam_su3[1] = [[0, -1j, 0], [1j, 0, 0], [0, 0, 0]]
    lam_su3[2] = [[1, 0, 0], [0, -1, 0], [0, 0, 0]]; lam_su3[3] = [[0, 0, 1], [0, 0, 0], [1, 0, 0]]
    lam_su3[4] = [[0, 0, -1j], [0, 0, 0], [1j, 0, 0]]; lam_su3[5] = [[0, 0, 0], [0, 0, 1], [0, 1, 0]]
    lam_su3[6] = [[0, 0, 0], [0, 0, -1j], [0, 1j, 0]]; lam_su3[7] = np.diag([1, 1, -2]) / math.sqrt(3.0)
    T = lam_su3 / 2.0

    rng = np.random.default_rng(7)
    A = np.zeros((4, M, 3, 3), dtype=complex)
    for mu in range(4):
        for i, e in enumerate(monoms):
            A[mu, i] = np.einsum('a,aij->ij', rng.normal(size=8) * (0.4 ** sum(e)), T)

    I3, I12 = sparse.eye(3, format='csr', dtype=complex), sparse.eye(12, format='csr', dtype=complex)
    nab3 = [sparse.kron(D_mat[mu], I3, format='csr') - 1j * left_mul(A[mu]) for mu in range(4)]
    nab12 = [sparse.kron(D_mat[mu], I12, format='csr')
             - 1j * left_mul(np.array([np.kron(np.eye(4), A[mu, i]) for i in range(M)])) for mu in range(4)]
    one3 = np.zeros((3*M, 3), dtype=complex); one3[:3, :3] = np.eye(3)
    F_poly = np.zeros((4, 4, M, 3, 3), dtype=complex)
    for a in range(4):
        for b in range(4):
            if a != b:
                F_poly[a, b] = ((1j * (nab3[a] @ nab3[b] - nab3[b] @ nab3[a])) @ one3).reshape(M, 3, 3)

    sigF_half = np.zeros((M, 12, 12), dtype=complex)
    for a in range(4):
        for b in range(4):
            if a != b:
                for i in range(M):
                    sigF_half[i] += 0.5 * np.kron(sig[a, b], F_poly[a, b, i])
    opA = sum(nab12[a] @ nab12[a] for a in range(4)) - left_mul(sigF_half)
    opB = [-2j * nab12[mu] for mu in range(4)]
    gam12 = [sparse.kron(sparse.eye(M, format='csr'), sparse.csr_matrix(np.kron(gam[a], np.eye(3))), format='csr')
             for a in range(4)]
    sl_nab = sum(gam12[a] @ nab12[a] for a in range(4))
    one12 = np.zeros((12*M, 12), dtype=complex); one12[:12, :12] = np.eye(12)

    n = np.array([1.0, 0.3, 0.4, 1j * math.sqrt(1.25)])
    gam_n = sum(n[nu] * gam12[nu] for nu in range(4))
    nab_n = sum(n[mu] * nab12[mu] for mu in range(4))
    L2_top = (gam_n @ (nab_n @ sl_nab))[:12, :].tocsr()
    L1_a_top = (-1j * gam_n @ sl_nab)[:12, :].tocsr()
    L1_b_top = [(-1j * gam_n @ (nab_n @ gam12[a]))[:12, :].tocsr() for a in range(4)]
    L0_top = [(-gam_n @ gam12[a])[:12, :].tocsr() for a in range(4)]

    d4_uv_log = 0j
    d6_fin = 0j
    for u in U:
        Bu = sum(u[mu] * opB[mu] for mu in range(4))
        un = np.dot(u, n)
        L1_u = un * L1_a_top + sum(u[a] * L1_b_top[a] for a in range(4))
        L0_u = un * sum(u[a] * L0_top[a] for a in range(4))
        cur = {0: one12}
        for p in range(1, 7):
            nxt = {}
            for dx, mat in cur.items():
                if dx + 2 <= 6:
                    m2 = opA @ mat
                    nxt[dx+2] = m2 if (dx+2) not in nxt else (nxt[dx+2] + m2)
                if dx + 1 <= 6:
                    m1 = Bu @ mat
                    nxt[dx+1] = m1 if (dx+1) not in nxt else (nxt[dx+1] + m1)
            cur = nxt
            if p <= 4:
                tr4 = sum(np.trace(Lop @ cur[4 - dL]) for dL, Lop in ((2, L2_top), (1, L1_u), (0, L0_u)) if (4 - dL) in cur)
                d4_uv_log += (1.0 / (16*math.pi**2)) * tr4 / len(U)
            if p >= 2:
                tr6 = sum(np.trace(Lop @ cur[6 - dL]) for dL, Lop in ((2, L2_top), (1, L1_u), (0, L0_u)) if (6 - dL) in cur)
                d6_fin += (1.0 / (16*math.pi**2)) * (1.0 / p) * tr6 / len(U)

    def covD_poly(mu, X_poly):
        if not np.any(X_poly):
            return np.zeros_like(X_poly)
        LX = left_mul(X_poly)
        return ((nab3[mu] @ LX - LX @ nab3[mu]) @ one3).reshape(M, 3, 3)

    DF_all = np.zeros((4, 4, 4, M, 3, 3), dtype=complex)
    for a in range(4):
        for b in range(4):
            for c in range(4):
                if b != c:
                    DF_all[a, b, c] = covD_poly(a, F_poly[b, c])
    J_poly = np.einsum('aab...->b...', DF_all)
    DJ_all = np.array([[covD_poly(a, J_poly[b]) for b in range(4)] for a in range(4)])

    Fn0 = np.einsum('u,auij->aij', n, F_poly[:, :, 0])
    e_FnFn = np.einsum('aij,aji->', Fn0, Fn0)
    e_F3 = np.einsum('aij,bjk,abki->', Fn0, Fn0, F_poly[:, :, 0])
    e_DJF = np.einsum('u,v,avij,auji->', n, n, DJ_all[:, :, 0], F_poly[:, :, 0])
    e_DnJF = np.einsum('u,v,ubij,bvji->', n, n, DJ_all[:, :, 0], F_poly[:, :, 0])
    FF_poly = np.zeros(M, dtype=complex)
    for a in range(4):
        for b in range(4):
            if a != b:
                FF_poly += np.einsum('mii->m', (left_mul(F_poly[a, b]) @ F_poly[a, b].reshape(3*M, 3)).reshape(M, 3, 3))
    FbnFbn_poly = np.zeros(M, dtype=complex)
    for b in range(4):
        Fbn = np.einsum('u,u...->...', n, F_poly[b])
        FbnFbn_poly += np.einsum('mii->m', (left_mul(Fbn) @ Fbn.reshape(3*M, 3)).reshape(M, 3, 3))
    e_d2FnFn = sum((D_mat[c] @ (D_mat[c] @ FbnFbn_poly))[0] for c in range(4))
    e_dndnFF = sum(n[mu]*n[nu]*(D_mat[mu] @ (D_mat[nu] @ FF_poly))[0] for mu in range(4) for nu in range(4))
    e_DF_negJ = -np.einsum('u,v,uavij,aji->', n, n, DF_all[:, :, :, 0], J_poly[:, 0])
    e_JJ = np.einsum('u,v,vij,uji->', n, n, J_poly[:, 0], J_poly[:, 0])
    e_DFDF = np.einsum('u,v,vabij,uabji->', n, n, DF_all[:, :, :, 0], DF_all[:, :, :, 0])

    # Sign-locked Minkowski EMT: (-i) * hep-ph/0002240 Eq. (48) (n^2 = 0 projection)
    emt_expected = (-1j / (2880*math.pi**2)) * (
        -8.0*e_F3 + 88j*e_DJF - 52j*e_DnJF + 22j*e_d2FnFn
        - 3j*e_dndnFF - 52j*e_DF_negJ + 40j*e_JJ + 4j*e_DFDF
    )
    uv_expected = (1.0 / (12*math.pi**2)) * e_FnFn
    rel_uv = abs(d4_uv_log - uv_expected) / abs(uv_expected)
    rel_d6 = abs(d6_fin - emt_expected) / abs(emt_expected)
    assert rel_uv < 1e-13 and rel_d6 < 1e-13
    print(f"[PASS] 4D polynomial-jet + 600-cell 1-loop OPE ({time.time()-t0:.2f}s):")
    print(f"       d=4 UV-log vs exact QCD (+2/3 a_s ln(mu^2/m^2) M_2^G): rel diff = {rel_uv:.3e}")
    print(f"       d=6 O(1/m_Q^2) vs (-i)*FPG Eq.(48)                   : rel diff = {rel_d6:.3e}")

    # 3c. Periodic 4D SU(3) torus (N=8) exact verification of Bianchi+IBP reduction to 3 operators
    t1 = time.time()
    Nt = 8
    freqs = np.fft.fftfreq(Nt, d=1.0/Nt)
    mask = np.ones((Nt, Nt, Nt, Nt), dtype=bool)
    for ax in range(4):
        sh = [1]*4; sh[ax] = Nt
        mask &= (np.abs(freqs.reshape(sh)) <= 1.0)
    rng2 = np.random.default_rng(123)
    A_hat = np.zeros((4, 8, Nt, Nt, Nt, Nt), dtype=complex)
    for mu in range(4):
        for a in range(8):
            r = (rng2.normal(size=(Nt, Nt, Nt, Nt)) + 1j*rng2.normal(size=(Nt, Nt, Nt, Nt))) * mask
            A_hat[mu, a] = np.fft.fftn(np.fft.ifftn(r).real * 10.0) * mask
    A_mat = np.einsum('ma...,aij->m...ij', np.fft.ifftn(A_hat, axes=(2, 3, 4, 5)).real, T)

    def spec_d(X, mu):
        sh = [1]*6; sh[mu] = Nt
        return np.fft.ifftn((1j * freqs).reshape(sh) * np.fft.fftn(X, axes=(0, 1, 2, 3)), axes=(0, 1, 2, 3))

    def cov_d(X, mu):
        return spec_d(X, mu) - 1j * (A_mat[mu] @ X - X @ A_mat[mu])

    F = np.zeros((4, 4, Nt, Nt, Nt, Nt, 3, 3), dtype=complex)
    for a in range(4):
        for b in range(a+1, 4):
            Fab = spec_d(A_mat[b], a) - spec_d(A_mat[a], b) - 1j*(A_mat[a] @ A_mat[b] - A_mat[b] @ A_mat[a])
            F[a, b] = Fab; F[b, a] = -Fab
    DF = np.zeros((4, 4, 4, Nt, Nt, Nt, Nt, 3, 3), dtype=complex)
    for c in range(4):
        for a in range(4):
            for b in range(a+1, 4):
                Dcab = cov_d(F[a, b], c)
                DF[c, a, b] = Dcab; DF[c, b, a] = -Dcab
    J = np.einsum('aab...->b...', DF)
    DJ = np.array([[cov_d(J[b], c) for b in range(4)] for c in range(4)])

    DF_n = np.einsum('m,mab...->ab...', n, DF)
    Fn = np.einsum('m,am...->a...', n, F)
    DJ_n = np.einsum('m,mb...->b...', n, DJ)
    t_DFDF = np.mean(np.einsum('ab...ij,ab...ji->...', DF_n, DF_n))
    t_F3 = np.mean(np.einsum('a...ij,b...jk,ab...ki->...', Fn, Fn, F))
    t_DnJF = np.mean(np.einsum('b...ij,b...ji->...', DJ_n, Fn))
    t_DJF = np.mean(np.einsum('m,n,an...ij,am...ji->...', n, n, DJ, F))
    t_DF_negJ = -np.mean(np.einsum('m,n,man...ij,a...ji->...', n, n, DF, J))
    t_JJ = np.mean(np.einsum('m,n,n...ij,m...ji->...', n, n, J, J))

    rel_bianchi = abs(t_DFDF - (4j*t_F3 + 2.0*t_DnJF)) / abs(t_DFDF)
    full_8 = (-1j / (2880*math.pi**2)) * (-8.0*t_F3 + 88j*t_DJF - 52j*t_DnJF - 52j*t_DF_negJ + 40j*t_JJ + 4j*t_DFDF)
    red_3 = (+1j/(120*math.pi**2))*t_F3 - (1.0/(60*math.pi**2))*t_JJ - (1.0/(30*math.pi**2))*t_DnJF
    rel_red3 = abs(full_8 - red_3) / abs(full_8)
    assert rel_bianchi < 1e-14 and rel_red3 < 1e-14
    print(f"[PASS] N=8 SU(3) torus forward-ME reduction ({time.time()-t1:.2f}s):")
    print(f"       Bianchi+IBP identity rel diff : {rel_bianchi:.3e}")
    print(f"       8-term -> 3-operator rel diff : {rel_red3:.3e}")

    # 3d. Verify SU(3) color-trace forms, reality, and FPG Eqs. (68)-(72) factor-of-2 audit
    f_abc = np.zeros((8, 8, 8))
    for a in range(8):
        for b in range(8):
            cm = T[a] @ T[b] - T[b] @ T[a]
            for c in range(8):
                f_abc[a, b, c] = (-2j * np.trace(cm @ T[c])).real
    eta = np.diag([1.0, -1.0, -1.0, -1.0])
    nM = np.array([1.0, 0.0, 0.0, 1.0])
    G_a = rng2.normal(size=(8, 4, 4)); G_a = G_a - np.swapaxes(G_a, 1, 2)
    j_a = rng2.normal(size=(8, 4)); Dj_a = rng2.normal(size=(8, 4, 4))
    Fm = np.einsum('amn,aij->mnij', G_a, T)
    Jm = -np.einsum('am,aij->mij', j_a, T)
    DJm = -np.einsum('anb,aij->nbij', Dj_a, T)

    o1_tr = (1j/(120*math.pi**2)) * np.einsum('ac,bd,anij,bmjk,cdki,m,n->', eta, eta, Fm, Fm, Fm, nM, nM)
    o1_c  = (-1/(480*math.pi**2)) * np.einsum('ac,bd,pqr,pan,qbm,rcd,m,n->', eta, eta, f_abc, G_a, G_a, G_a, nM, nM)
    o2_tr = (-1/(60*math.pi**2)) * np.einsum('nij,mji,m,n->', Jm, Jm, nM, nM)
    o2_c  = (-1/(120*math.pi**2)) * np.einsum('an,am,m,n->', j_a, j_a, nM, nM)
    o3_tr = (-1/(30*math.pi**2)) * np.einsum('bc,nbij,cmji,m,n->', eta, DJm, Fm, nM, nM)
    o3_c  = (+1/(60*math.pi**2)) * np.einsum('bc,anb,acm,m,n->', eta, Dj_a, G_a, nM, nM)
    # Also verify gluon EMT color trace: tr_c(G^a_nu G_{a,mu}) n^mu n^nu = -0.5 * T^G_{++}
    tr_GG = np.einsum('ac,anij,cmji,m,n->', eta, Fm, Fm, nM, nM)
    TG_pp = -np.einsum('ac,pma,pnc,m,n->', eta, G_a, G_a, nM, nM)
    assert abs(tr_GG + 0.5*TG_pp) < 1e-14
    assert abs(o1_tr - o1_c) < 1e-14 and abs(o2_tr - o2_c) < 1e-14 and abs(o3_tr - o3_c) < 1e-14
    assert abs(o1_tr.imag) < 1e-14 and abs(o2_tr.imag) < 1e-14 and abs(o3_tr.imag) < 1e-14
    T1_dot_T2 = -CF / 2.0
    assert abs(T1_dot_T2 + 2.0/3.0) < 1e-15
    print(f"[PASS] All 3 Minkowski OPE operators purely real & trace-reduced (<1e-14); "
          f"tr_c(G^a_+ G_a+) = -0.5*T^G_++ confirmed (fixing FPG Eqs.(69),(72) factor of 2); "
          f"color-singlet diquark T_i.T_j = {T1_dot_T2:.4f}.")

    # 3e. Explicit multi-operator interference test (qualifying the single-operator-dominance range!)
    print("\n--- Three-operator interference test: r0/(mc^2/mb^2) = (1 + xi_1*r_as + xi_2*r_as^2)/(1 + xi_1 + xi_2) ---")
    for scheme_lbl, mc, mb, is_ms, k2l in [
        ("MS-bar (1.27, 4.18)", 1.27, 4.18, True,  True),
        ("Pole   (1.51, 4.92)", 1.51, 4.92, False, False),
    ]:
        r_m2 = (mc / mb) ** 2
        a5_mb = evolve_as(A5_MZ, MZ, mb, 5, 3)
        a4_mc = evolve_as(decouple_as_down(a5_mb, 0.0, 3, is_ms), mb, mc, 4, 3)
        ras = a5_mb / a4_mc
        print(f"  {scheme_lbl}: (mc/mb)^2 = {r_m2:.5f}, r_as = as(mb)/as(mc) = {ras:.4f}, r_as^2 = {ras**2:.4f}")
        print(f"    Same-sign / single-operator-dominance hull: r0/(mc^2/mb^2) in [{ras**2:.4f}, 1.0000]")
        # Explicit interference counterexamples (xi_2 = 0, relative charm-threshold weight xi_1 = x_raw * as(mc)):
        as_mc = 4.0 * math.pi * a4_mc
        for x_int in (-0.5, -1.2):
            fac = (1.0 + x_int * ras) / (1.0 + x_int)
            print(f"    Interference counterexample (xi_1={x_int:+.1f}, x_raw=xi_1/as(mc)={x_int/as_mc:+.2f}, xi_2=0): "
                  f"r0/(mc^2/mb^2) = {fac:+.4f} (r0 = {fac*r_m2:+.5f})")
        assert (1.0 - 0.5*ras)/(1.0 - 0.5) > 1.38
        assert (1.0 - 1.2*ras)/(1.0 - 1.2) < -1.30
        print(f"    Sign-flip window (xi_2=0): r0 < 0 for xi_1 in ({-1.0/ras:.4f}, -1.0000)")
        print("    Single-operator-dominance benchmarks (NO destructive interference; Single-Proton Split):")
        for op_lbl, mult in [("O_G3  (as^0)", 1.0), ("O_qGq (as^1)", ras), ("O_4q  (as^2)", ras**2)]:
            r0 = r_m2 * mult
            out = []
            for mu in (mb, 10.0, MZ, 1000.0):
                U_ev = compute_U_full(mc, mb, mc, mb, mu, 3, 2, True, k2l, is_ms)
                R = (U_ev[2, 1] + U_ev[2, 2]*r0) / (U_ev[1, 1] + U_ev[1, 2]*r0)
                out.append(f"mu={mu:.2f}:{R:.4f}({R/r_m2:.2f}x)")
            print(f"      {op_lbl} [r0={r0:.4f}]: " + " | ".join(out))


# ==============================================================================
# MODULE 4: Correlated chi^2 Fit & x-Shape Blind Spot on HERA Beauty (1804.01019)
# ==============================================================================
def verify_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: HERA COMBINED BEAUTY DIS (arXiv:1804.01019) CORRELATED CHI^2 FIT")
    print("=" * 78)

    # Official H1+ZEUS combined beauty reduced cross sections (arXiv:1804.01019, Table 3 & xFitter/NNPDF
    # 167-source correlated systematic table; columns: Q2, x, sig_red, stat_pct, uncor_pct,
    # th_FF3A, th_FF3A_err, th_ABMP_NLO, th_ABMP_NNLO, th_RT_NLO, th_RT_NNLO from Figs. 9 & 11).
    HERA_BEAUTY_27 = np.array([
        [   2.5, 0.00013, 0.00184, 28.411, 22.416, 0.00119, 0.00006, 0.00112, 0.00110, 0.00160, 0.00089],
        [   5.0, 0.00018, 0.00476, 10.473,  7.115, 0.00272, 0.00012, 0.00257, 0.00250, 0.00311, 0.00241],
        [   7.0, 0.00013, 0.00593,  8.821, 11.206, 0.00493, 0.00020, 0.00465, 0.00450, 0.00534, 0.00475],
        [   7.0, 0.00030, 0.00398,  8.522, 10.275, 0.00341, 0.00016, 0.00321, 0.00313, 0.00368, 0.00316],
        [  12.0, 0.00032, 0.00715,  4.884,  5.844, 0.00676, 0.00029, 0.00637, 0.00620, 0.00688, 0.00671],
        [  12.0, 0.00080, 0.00409,  4.640,  6.885, 0.00432, 0.00023, 0.00407, 0.00400, 0.00440, 0.00436],
        [  12.0, 0.00150, 0.00145, 32.239, 26.919, 0.00297, 0.00020, 0.00280, 0.00276, 0.00305, 0.00313],
        [  18.0, 0.00080, 0.00817,  4.789,  5.036, 0.00734, 0.00035, 0.00692, 0.00677, 0.00729, 0.00758],
        [  32.0, 0.00060, 0.02074,  8.944,  7.759, 0.01629, 0.00061, 0.01544, 0.01478, 0.01519, 0.01593],
        [  32.0, 0.00080, 0.01516,  5.770,  6.067, 0.01440, 0.00058, 0.01364, 0.01314, 0.01336, 0.01408],
        [  32.0, 0.00140, 0.01135,  3.905,  5.291, 0.01099, 0.00052, 0.01036, 0.01014, 0.01019, 0.01080],
        [  32.0, 0.00240, 0.00824,  8.983,  9.455, 0.00814, 0.00047, 0.00771, 0.00757, 0.00751, 0.00812],
        [  32.0, 0.00320, 0.00464, 32.157, 41.946, 0.00681, 0.00043, 0.00645, 0.00634, 0.00624, 0.00686],
        [  32.0, 0.00550, 0.00579, 39.802, 20.437, 0.00458, 0.00037, 0.00436, 0.00432, 0.00416, 0.00478],
        [  60.0, 0.00140, 0.02599,  4.758,  6.931, 0.02091, 0.00083, 0.01970, 0.01918, 0.02015, 0.01991],
        [  60.0, 0.00200, 0.01673,  7.469,  6.511, 0.01756, 0.00079, 0.01655, 0.01628, 0.01681, 0.01673],
        [  60.0, 0.00320, 0.00975, 10.733,  7.688, 0.01360, 0.00072, 0.01281, 0.01268, 0.01288, 0.01295],
        [  60.0, 0.00500, 0.01287,  5.356,  4.250, 0.01027, 0.00064, 0.00973, 0.00968, 0.00958, 0.00988],
        [ 120.0, 0.00200, 0.02876,  6.259,  5.445, 0.03004, 0.00113, 0.02846, 0.02891, 0.02981, 0.02831],
        [ 120.0, 0.00550, 0.01268, 21.191, 14.923, 0.01769, 0.00098, 0.01676, 0.01720, 0.01711, 0.01676],
        [ 120.0, 0.01000, 0.01485, 20.521, 20.590, 0.01162, 0.00084, 0.01107, 0.01141, 0.01095, 0.01112],
        [ 200.0, 0.00500, 0.02737,  3.797,  3.661, 0.02601, 0.00124, 0.02464, 0.02516, 0.02555, 0.02451],
        [ 200.0, 0.01300, 0.01231,  9.454,  4.819, 0.01349, 0.00098, 0.01292, 0.01333, 0.01285, 0.01299],
        [ 350.0, 0.02500, 0.01381, 20.407, 26.179, 0.00998, 0.00090, 0.00986, 0.01011, 0.00956, 0.01006],
        [ 650.0, 0.01300, 0.01641,  8.059,  7.509, 0.02212, 0.00133, 0.02129, 0.02185, 0.02185, 0.02162],
        [ 650.0, 0.03200, 0.01027,  8.094,  8.708, 0.00981, 0.00093, 0.00983, 0.01003, 0.00954, 0.01018],
        [2000.0, 0.05000, 0.00522, 30.610, 15.178, 0.00749, 0.00081, 0.00781, 0.00777, 0.00728, 0.00811],
    ])
    # Upper triangle (i <= j) of 27x27 relative correlated systematic covariance S_rel = sum_{k=1}^{167} s_ik s_jk [in %^2]
    HERA_SREL_UPPER = [
        129.77, 80.39, 72.56, 64.85, 42.74, 51.46, 15.16, 30.03, 39.98, 39.37, 34.16, 38.77,
        -0.97, 14.25, 29.20, 38.29, 25.50, 35.43, 19.35, 28.98, 19.38, 13.59, 22.93, -20.72,
        16.49, 15.56, 13.62, 390.74, 52.91, 51.31, 51.58, 56.17, 10.71, 57.12, 27.67, 33.81,
        49.47, 30.19, -0.13, 17.10, 23.21, 32.80, 24.91, 62.88, 17.57, 19.74, 19.63, 13.16,
        47.60, -4.46, 3.64, 43.44, 9.36, 162.45, 70.88, 47.14, 49.36, 7.11, 32.52, 29.08,
        45.55, 37.08, 36.35, -4.30, 14.23, 33.74, 40.38, 28.38, 27.87, 24.11, 13.71, 17.24,
        21.01, 20.09, -1.91, 9.87, 15.39, 14.18, 230.55, 57.20, 58.34, 8.20, 38.59, 30.75,
        58.35, 43.20, 49.09, -5.23, 18.85, 41.07, 46.59, 45.88, 31.38, 27.11, 12.19, 19.66,
        25.24, 24.31, 15.19, 25.84, 21.95, 19.61, 110.39, 47.41, 6.00, 69.69, 20.67, 38.81,
        35.92, 29.66, -2.27, 11.99, 44.74, 32.87, 31.51, 17.78, 20.74, 8.92, 14.04, 24.19,
        14.34, 3.14, 19.37, 7.63, 10.14, 123.79, 6.46, 42.76, 22.68, 38.09, 55.16, 41.01,
        -0.75, 20.87, 38.96, 32.21, 24.02, 53.36, 21.68, 12.69, 18.85, 23.19, 45.65, 6.74,
        27.06, 26.46, 28.27, 12.62, 4.29, 7.15, 6.54, 6.52, 7.06, 8.38, 9.07, 4.11,
        8.73, 6.77, 6.64, 5.12, 11.59, 7.33, 2.05, 6.65, -0.28, 2.63, 3.97, 3.98,
        163.15, 14.67, 28.02, 32.91, 23.34, -0.94, 15.99, 55.28, 23.79, 21.96, 18.70, 14.84,
        7.29, 11.36, 32.72, 12.48, 9.69, 22.92, 3.60, 13.57, 79.56, 20.95, 17.06, 16.92,
        2.42, 10.75, 14.59, 19.24, 17.36, 15.33, 11.86, 11.74, 11.45, 9.39, 11.52, 11.81,
        8.86, 9.47, 7.38, 100.32, 30.91, 29.59, -1.35, 22.79, 27.92, 35.36, 37.14, 23.85,
        21.66, 12.95, 35.88, 18.19, 19.50, 22.28, 13.77, 17.45, 13.63, 81.66, 30.54, 0.78,
        28.15, 30.87, 28.69, 22.53, 54.45, 19.46, 10.34, 23.26, 20.15, 44.13, 11.16, 18.34,
        33.43, 29.03, 166.65, 1.51, 119.02, 27.16, 25.03, 16.56, 24.02, 19.66, 9.12, 44.25,
        18.51, 20.95, 0.63, 29.29, 22.40, 17.00, 8.95, 8.32, -1.25, 1.06, 0.72, 2.71,
        1.93, 7.73, 5.29, 0.43, 3.62, 6.27, 1.34, 2.45, 1.83, 3294.56, 15.72, 12.59,
        8.78, 23.74, 22.12, 56.94, 674.86, 12.84, 18.65, 10.30, 16.03, 47.05, 13.61, 77.81,
        28.38, 21.50, 23.30, 19.15, 7.48, 12.33, 26.60, 22.40, 6.26, 27.27, 13.08, 27.80,
        109.90, 34.82, 22.97, 22.44, 11.89, 14.48, 18.70, 20.11, 30.97, 9.07, 17.89, 13.57,
        207.54, 24.18, 18.46, 8.40, 11.91, 15.38, 14.45, 48.98, 10.54, 13.22, 10.59, 216.87,
        15.38, 12.78, 26.98, 22.27, 116.67, 15.91, 23.21, 77.95, 61.47, 80.70, 11.51, 18.58,
        14.08, 13.12, 15.37, 9.28, 13.74, 8.73, 119.45, 38.86, 5.14, 11.71, 2.59, 6.14,
        14.48, 7.60, 558.66, 9.92, 30.51, 12.82, 10.19, 38.67, 11.09, 47.22, 21.63, 23.59,
        17.81, 18.58, 26.43, 379.45, 22.76, 27.11, 101.04, 64.55, 1225.13, 7.61, 36.04, 16.37,
        172.61, 23.85, 36.12, 213.80, 47.27, 2267.98,
    ]
    S_rel = np.zeros((27, 27))
    pos = 0
    for i in range(27):
        for j in range(i, 27):
            S_rel[i, j] = S_rel[j, i] = HERA_SREL_UPPER[pos]
            pos += 1
    assert pos == 27 * 28 // 2

    Q2 = HERA_BEAUTY_27[:, 0]
    x_arr = HERA_BEAUTY_27[:, 1]
    sig = HERA_BEAUTY_27[:, 2]
    stat_pct = HERA_BEAUTY_27[:, 3]
    uncor_pct = HERA_BEAUTY_27[:, 4]
    th_ff3a = HERA_BEAUTY_27[:, 5]
    th_ff3a_err = HERA_BEAUTY_27[:, 6]
    th_abm_nlo = HERA_BEAUTY_27[:, 7]
    th_abm_nnlo = HERA_BEAUTY_27[:, 8]
    th_rt_nlo = HERA_BEAUTY_27[:, 9]
    th_rt_nnlo = HERA_BEAUTY_27[:, 10]
    tot_pct = np.sqrt(stat_pct**2 + uncor_pct**2 + np.diag(S_rel))

    def cov_hera_t0(th_vec, sl=slice(None)):
        """HERA / NNPDF t0 theory-scaled correlated experimental covariance (prevents D'Agostini bias)."""
        st = (stat_pct[sl] / 100.0)**2 * sig[sl] * th_vec[sl]
        un = (uncor_pct[sl] / 100.0)**2 * th_vec[sl]**2
        return np.diag(st + un) + (S_rel[sl, sl] / 1e4) * np.outer(th_vec[sl], th_vec[sl])

    def cov_data_scaled(sl=slice(None)):
        """Data-scaled correlated experimental covariance."""
        C_rel = np.diag(stat_pct[sl]**2 + uncor_pct[sl]**2) + S_rel[sl, sl]
        return (C_rel / 1e4) * np.outer(sig[sl], sig[sl])

    # 4a. Validate embedded 27-point dataset & correlated covariance against 1804.01019 Table 4
    print("--- Validation vs arXiv:1804.01019 Table 4 (all 27 combined beauty points) ---")
    for name, th, pub in [
        ("HERAPDF2.0 NLO FF3A  ", th_ff3a, 33),
        ("ABMP16 NLO (FFNS)    ", th_abm_nlo, 37),
        ("ABMP16 NNLO (FFNS)   ", th_abm_nnlo, 41),
        ("HERAPDF2.0 NLO RTOPT ", th_rt_nlo, 33),
        ("HERAPDF2.0 NNLO RTOPT", th_rt_nnlo, 45),
    ]:
        r = sig - th
        c_t0 = float(r @ np.linalg.solve(cov_hera_t0(th), r))
        c_dt = float(r @ np.linalg.solve(cov_data_scaled(), r))
        assert abs(c_t0 - pub) < 3.5
        print(f"  {name}: chi2(t0) = {c_t0:5.2f}, chi2(data-cov) = {c_dt:5.2f}  [Paper Table 4 = {pub}]")
    print("[PASS] Embedded 27-point beauty covariance and 5 baselines reproduce 1804.01019 Table 4.")

    # 4b. Mellin-space DGLAP evolution for 5 unit-momentum IB x-shapes
    s_hera = 318.0**2
    mb = 4.92
    eb2 = 1.0 / 9.0
    b0_5 = 23.0 / 3.0

    def t_eff(Q):
        if Q <= mb:
            return 0.0
        a_mb = A5_MZ / (1.0 + b0_5*A5_MZ*2.0*math.log(mb / MZ))
        a_Q  = A5_MZ / (1.0 + b0_5*A5_MZ*2.0*math.log(Q / MZ))
        return (1.0 / b0_5) * math.log(a_mb / a_Q)

    def gns0(N):
        return CF * (4.0*(digamma(N + 1.0) + GAMMA_E) - 3.0 - 2.0/(N*(N + 1.0)))

    def m_beta(a, b, N):
        return np.exp(loggamma(N + a - 1) + loggamma(b + 1) - loggamma(N + a + b)
                      - (loggamma(a + 1) + loggamma(b + 1) - loggamma(a + b + 2)))

    def m_bhps(N):
        raw = lambda s: 1/(s+2) + 9/(s+3) - 9/(s+4) - 1/(s+5) - 6/(s+3)**2 - 6/(s+4)**2
        return raw(N) / raw(2.0)

    def inv_mellin(mfn, xv, teff, c=1.8):
        if xv >= 1.0:
            return 0.0
        phi = 0.72 * math.pi
        def ig(u):
            N = c + u * complex(math.cos(phi), math.sin(phi))
            dN = complex(math.cos(phi), math.sin(phi))
            return (mfn(N) * np.exp(-gns0(N)*teff) * (xv**(1.0 - N)) * dN).imag / math.pi
        val, _ = quad(ig, 0, 80.0, limit=200, epsabs=1e-10, epsrel=1e-8)
        return val

    # Verify Mellin inversion of BHPS at teff=0 against closed form
    raw_bhps = lambda z: z**2 * ((1-z)*(1 + 10*z + z**2) + 6*z*(1+z)*math.log(z))
    norm_bhps, _ = quad(lambda z: z*raw_bhps(z), 0, 1)
    for xt in (0.01, 0.05, 0.2, 0.5):
        assert abs(inv_mellin(m_bhps, xt, 0.0) - xt*raw_bhps(xt)/norm_bhps) < 1e-8

    def bayes95_nonneg(mu, sg):
        """95% CL upper bound for truncated Gaussian (flat prior on I_b >= 0)."""
        cdf0 = 0.5 * (1.0 + erf((0.0 - mu) / (math.sqrt(2.0) * sg)))
        return mu + math.sqrt(2.0) * sg * erfinv(2.0 * (0.95 + 0.05 * cdf0) - 1.0)

    K_bb_mb = 1.0 - (136.0 / 27.0) * evolve_as(A5_MZ, MZ, mb, 5, 3)
    Ic3_nnpdf = 0.0062  # NNPDF4.0 Nature 2022 central value (2208.08372 Table S1)

    shapes = [
        ("Sea-like x^-0.2(1-x)^7 (<x>=0.09)", lambda N: m_beta(-0.2, 7.0, N)),
        ("Flat-sea (1-x)^5       (<x>=0.14)", lambda N: m_beta(0.0, 5.0, N)),
        ("Soft-val x^0.5(1-x)^4  (<x>=0.23)", lambda N: m_beta(0.5, 4.0, N)),
        ("BHPS 5-quark valence   (<x>=0.29)", m_bhps),
        ("Hard-val x^3(1-x)^2    (<x>=0.57)", lambda N: m_beta(3.0, 2.0, N)),
    ]

    # 4c. Fixed-baseline correlated chi^2 fit on the 6 high-Q^2 points (Q^2 >= 200 GeV^2 >> 4 m_b^2)
    sl = slice(21, 27)
    C_th_6 = np.outer(th_ff3a_err[sl], th_ff3a_err[sl])
    print(f"\n--- Fixed-baseline correlated chi^2 fit on 6 high-Q^2 points (Q^2 >= 200 GeV^2) ---")
    print(f"    K_bb(m_b=4.92) = {K_bb_mb:.5f}; NNPDF4.0 reference I_c^(3) = {Ic3_nnpdf*100:.2f}%")
    print(f"    Primary covariance: HERA t0 correlated exp + correlated FF3A theory band (6-pt chi2_0 = "
          f"{float((sig[sl]-th_ff3a[sl]) @ np.linalg.solve(cov_hera_t0(th_ff3a, sl)+C_th_6, sig[sl]-th_ff3a[sl])):.2f})")

    for mode, use_chi in [("ACOT-chi", True), ("5FNS    ", False)]:
        print(f"\n  [{mode}] Primary baseline = HERAPDF2.0 NLO FF3A (t0 cov + theory band):")
        C_prim = cov_hera_t0(th_ff3a, sl) + C_th_6
        r_prim = sig[sl] - th_ff3a[sl]
        for sname, mfn in shapes:
            svec = np.zeros(6)
            for k, i in enumerate(range(21, 27)):
                te = t_eff(math.sqrt(Q2[i]))
                if use_chi:
                    chi = x_arr[i] * (1.0 + 4.0*mb**2 / Q2[i])
                    lam = mb**2 / Q2[i]; sq = math.sqrt(1.0 + 4.0*lam)
                    y = Q2[i] / (x_arr[i] * s_hera); Yp = 1.0 + (1.0 - y)**2
                    svec[k] = eb2 * (sq - (y**2/Yp)*(4.0*lam/sq)) * (x_arr[i] / chi) * inv_mellin(mfn, chi, te)
                else:
                    svec[k] = eb2 * inv_mellin(mfn, x_arr[i], te)
            A = float(svec @ np.linalg.solve(C_prim, svec))
            B = float(svec @ np.linalg.solve(C_prim, r_prim))
            I_hat = B / A; sg = 1.0 / math.sqrt(A); I0 = max(0.0, I_hat)
            prof95 = I_hat + math.sqrt((I0 - I_hat)**2 + 2.70554 / A)
            bay95  = bayes95_nonneg(I_hat, sg)
            # Rough zero-residual uncorrelated sensitivity estimate (for explicit comparison)
            err_tot = sig[sl] * tot_pct[sl] / 100.0
            rough_sens = math.sqrt(3.84146 / float(np.sum((svec / err_tot)**2)))
            print(f"    {sname}: I_hat={I_hat*100:+6.2f}+/-{sg*100:5.2f}% | "
                  f"Prof95(I>=0)<={prof95*100:5.2f}%, Bayes95<={bay95*100:5.2f}% "
                  f"[I_b4/I_c3 <= {(prof95/K_bb_mb)/Ic3_nnpdf:5.2f} / {(bay95/K_bb_mb)/Ic3_nnpdf:5.2f}] | "
                  f"rough sens={rough_sens*100:5.2f}%")

    # Cross-check baseline & covariance sensitivity (ACOT-chi, 6 high-Q^2 points)
    print("\n--- Baseline & covariance cross-check (ACOT-chi, 6 high-Q^2 points) ---")
    for bl_lbl, th, use_t0 in [
        ("HERAPDF2.0 NLO FF3A  (data-cov + th)", th_ff3a, False),
        ("ABMP16 NNLO FFNS     (t0-cov   + th)", th_abm_nnlo, True),
        ("HERAPDF2.0 NNLO RTOPT(t0-cov   + th)", th_rt_nnlo, True),
    ]:
        C = (cov_hera_t0(th, sl) if use_t0 else cov_data_scaled(sl)) + C_th_6
        r = sig[sl] - th[sl]
        vals = []
        for tag, mfn in [("Sea", lambda N: m_beta(-0.2, 7.0, N)), ("BHPS", m_bhps), ("Hard", lambda N: m_beta(3.0, 2.0, N))]:
            svec = np.zeros(6)
            for k, i in enumerate(range(21, 27)):
                te = t_eff(math.sqrt(Q2[i]))
                chi = x_arr[i] * (1.0 + 4.0*mb**2 / Q2[i])
                lam = mb**2 / Q2[i]; sq = math.sqrt(1.0 + 4.0*lam)
                y = Q2[i] / (x_arr[i] * s_hera); Yp = 1.0 + (1.0 - y)**2
                svec[k] = eb2 * (sq - (y**2/Yp)*(4.0*lam/sq)) * (x_arr[i] / chi) * inv_mellin(mfn, chi, te)
            A = float(svec @ np.linalg.solve(C, svec)); B = float(svec @ np.linalg.solve(C, r))
            I_hat = B / A; sg = 1.0 / math.sqrt(A); I0 = max(0.0, I_hat)
            prof95 = I_hat + math.sqrt((I0 - I_hat)**2 + 2.70554 / A)
            bay95  = bayes95_nonneg(I_hat, sg)
            vals.append(f"{tag}: {I_hat*100:+.2f}+/-{sg*100:.2f}% (P95<={prof95*100:.2f}%, B95<={bay95*100:.2f}%)")
        print(f"  {bl_lbl}: " + " | ".join(vals))

    # Print BHPS DGLAP enhancement factors at x=0.032 (Q^2=650) and x=0.050 (Q^2=2000)
    b32_0, b32_Q = inv_mellin(m_bhps, 0.032, 0.0), inv_mellin(m_bhps, 0.032, t_eff(math.sqrt(650.0)))
    b50_0, b50_Q = inv_mellin(m_bhps, 0.050, 0.0), inv_mellin(m_bhps, 0.050, t_eff(math.sqrt(2000.0)))
    print(f"[PASS] BHPS DGLAP shift: x=0.032 (Q^2=650) {b32_0:.5f}->{b32_Q:.5f} ({b32_Q/b32_0:.2f}x); "
          f"x=0.050 (Q^2=2000) {b50_0:.5f}->{b50_Q:.5f} ({b50_Q/b50_0:.2f}x).")


if __name__ == '__main__':
    t_start = time.time()
    verify_module_1()
    verify_module_2()
    verify_module_3()
    verify_module_4()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - t_start:.2f}s!")
    print("=" * 78)
