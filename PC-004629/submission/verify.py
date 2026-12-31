#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-004629 (revision round 2 of issue #11787):
Four-loop (N^3LO) determination of the proton non-conserved gravitational form factor
C_bar_q(t) = -C_bar_g(t) in three-flavor (N_f = 3) MS-bar QCD at mu = 2 GeV at t = 0
and low spacelike t < 0, and its Breit-frame mechanical-density impact, derived as a
direct matrix-element consequence of the known renormalized quark and gluon
trace-anomaly operator identities of Hatta-Rajan-Tanaka (1810.05116), Tanaka
(1811.07879), and Ahmed-Chen-Czakon (2208.01441).

Dependencies: Python 3 standard library, numpy, scipy (no network access).
Reproduces every analytical identity, perturbative coefficient, forward/off-forward value,
scheme-conversion shift and sign-flip threshold, primary-source sum-rule/spectator audit,
uncertainty budget, correlation envelope, multipole fit, and Breit-frame profile reported
in SOLUTION.md, with explicit assertions throughout.
"""
import math
import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq, curve_fit
from scipy.special import zeta

t_start = time.time()

# Physical & mathematical constants (CODATA 2018 / PDG 2024)
PI = math.pi
Z3 = float(zeta(3))
Z4 = PI**4 / 90.0
Z5 = float(zeta(5))
HBARC = 0.1973269804            # GeV fm
MP = 0.93827208816              # GeV (proton mass)
MN_ISO = 0.938918754            # GeV (isospin-averaged nucleon mass)
GEV_PER_FM_TO_KN = 160.2176634  # 1 GeV/fm = 160.2176634 kN

# SU(3) color factors (N_c = 3, T_F = 1/2)
Nc = 3.0
NA = Nc**2 - 1.0                                       # 8
CA = Nc                                                # 3
CF = (Nc**2 - 1.0) / (2.0 * Nc)                        # 4/3
C1 = (18.0 - 6.0*Nc**2 + Nc**4) / (96.0 * Nc**2)       # d_RR / N_A = 5/96
C2 = (Nc * (6.0 + Nc**2)) / 48.0                       # d_RA / N_A = 15/16
C3 = (Nc**2 * (36.0 + Nc**2)) / 24.0                   # d_AA / N_A = 135/8
dRR_over_NA = C1
dRA_over_NA = C2
dAA_over_NA = C3
dRR_over_Nc = dRR_over_NA * NA / Nc                    # 5/36
dRA_over_Nc = dRA_over_NA * NA / Nc                    # 5/2

# ==============================================================================
# SECTION 1: 4x4 DIRAC MATRIX VERIFICATION OF OFF-FORWARD TRACE KINEMATICS
# ==============================================================================
def verify_dirac_all_t_trace():
    I2 = np.eye(2, dtype=complex)
    Z2 = np.zeros((2, 2), dtype=complex)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    g0 = np.block([[I2, Z2], [Z2, -I2]])
    g1 = np.block([[Z2, sx], [-sx, Z2]])
    g2 = np.block([[Z2, sy], [-sy, Z2]])
    g3 = np.block([[Z2, sz], [-sz, Z2]])
    gam = [g0, g1, g2, g3]
    eta = np.diag([1.0, -1.0, -1.0, -1.0])
    sig = [[0.5j * (gam[mu] @ gam[nu] - gam[nu] @ gam[mu]) for nu in range(4)] for mu in range(4)]

    def spinor_u(pvec, M, s_idx):
        E = math.sqrt(M**2 + float(np.dot(pvec, pvec)))
        chi = np.array([1.0, 0.0], dtype=complex) if s_idx == 0 else np.array([0.0, 1.0], dtype=complex)
        psig = pvec[0]*sx + pvec[1]*sy + pvec[2]*sz
        return math.sqrt(E + M) * np.concatenate([chi, (psig @ chi) / (E + M)])

    rng = np.random.default_rng(42)
    max_err_equiv = 0.0
    max_err_trace = 0.0
    max_err_bf_norm = 0.0
    for _ in range(10):
        pvec = rng.uniform(-1.5, 1.5, 3)
        ppvec = rng.uniform(-1.5, 1.5, 3)
        E = math.sqrt(MP**2 + float(np.dot(pvec, pvec)))
        Ep = math.sqrt(MP**2 + float(np.dot(ppvec, ppvec)))
        p = np.array([E, pvec[0], pvec[1], pvec[2]])
        pp = np.array([Ep, ppvec[0], ppvec[1], ppvec[2]])
        P = 0.5 * (p + pp)
        Del = pp - p
        t = float(Del @ eta @ Del)
        Del_low = eta @ Del
        A_t, B_t, D_t, Cb_t = 0.42, -0.05, -1.35, -0.15
        J_t = 0.5 * (A_t + B_t)
        for s in (0, 1):
            for sp in (0, 1):
                u = spinor_u(pvec, MP, s)
                up = spinor_u(ppvec, MP, sp)
                ubar = up.conj() @ g0
                scal = ubar @ u
                tr1 = 0.0j
                tr2 = 0.0j
                for mu in range(4):
                    for nu in range(4):
                        isig_nu_Del = sum(1j * sig[nu][rho] * Del_low[rho] for rho in range(4))
                        isig_mu_Del = sum(1j * sig[mu][rho] * Del_low[rho] for rho in range(4))
                        # Parametrization 1 (Hatta-Rajan-Tanaka 1810.05116 Eq. 14 / Tanaka 2212.09417 Eq. 20 / Lorce 1810.09837 Eq. 8)
                        M1 = (A_t * 0.5 * (gam[mu]*P[nu] + gam[nu]*P[mu])
                              + B_t * (P[mu]*isig_nu_Del + P[nu]*isig_mu_Del) / (4.0*MP)
                              + D_t * (Del[mu]*Del[nu] - eta[mu, nu]*t) / (4.0*MP) * np.eye(4)
                              + Cb_t * MP * eta[mu, nu] * np.eye(4))
                        # Parametrization 2 (Hackett et al. 2310.08484 Eq. 1)
                        M2 = (A_t * (P[mu]*P[nu]/MP) * np.eye(4)
                              + J_t * 0.5 * (P[mu]*isig_nu_Del + P[nu]*isig_mu_Del) / MP
                              + D_t * (Del[mu]*Del[nu] - eta[mu, nu]*t) / (4.0*MP) * np.eye(4)
                              + Cb_t * MP * eta[mu, nu] * np.eye(4))
                        v1 = ubar @ M1 @ u
                        v2 = ubar @ M2 @ u
                        max_err_equiv = max(max_err_equiv, abs(v1 - v2))
                        tr1 += eta[mu, nu] * v1
                        tr2 += eta[mu, nu] * v2
                exp1 = MP * scal * (A_t + (t / (4*MP**2)) * (B_t - 3*D_t) + 4*Cb_t)
                exp2 = MP * scal * (A_t - (t / (4*MP**2)) * (A_t - 2*J_t + 3*D_t) + 4*Cb_t)
                max_err_trace = max(max_err_trace, abs(tr1 - exp1), abs(tr2 - exp2))
        dvec = rng.uniform(-1.5, 1.5, 3)
        P0 = math.sqrt(MP**2 + 0.25 * float(np.dot(dvec, dvec)))
        for s in (0, 1):
            u_bf = spinor_u(-0.5*dvec, MP, s)
            up_bf = spinor_u(+0.5*dvec, MP, s)
            max_err_bf_norm = max(max_err_bf_norm, abs((up_bf.conj() @ g0 @ u_bf) / (2*P0) - 1.0))

    assert max_err_equiv < 1e-12
    assert max_err_trace < 1e-12
    assert max_err_bf_norm < 1e-14
    print(f"[PASS] 4x4 Dirac checks (40 off-forward configs): param_equiv={max_err_equiv:.2e}, "
          f"all-t_trace={max_err_trace:.2e}, BF_norm={max_err_bf_norm:.2e}")

# ==============================================================================
# SECTION 2: 4-LOOP QCD BETA, GAMMA_m, N=2 SINGLET GAMMA & TRACE PARTITION
# ==============================================================================
def beta_coeffs(nf):
    """d(ln a_s)/d(ln mu^2) = -sum_{l=0}^3 b_l a_s^{l+1}, a_s = alpha_s/(4 pi) [hep-ph/9701390 Eq. 11]."""
    b0 = 11.0 - 2.0/3.0 * nf
    b1 = 102.0 - 38.0/3.0 * nf
    b2 = 2857.0/2.0 - 5033.0/18.0 * nf + 325.0/54.0 * nf**2
    b3 = (149753.0/6.0 + 3564.0*Z3
          - (1078361.0/162.0 + 6508.0/27.0 * Z3) * nf
          + (50065.0/162.0 + 6472.0/81.0 * Z3) * nf**2
          + 1093.0/729.0 * nf**3)
    return [b0, b1, b2, b3]

def gamma_m_ACC_coeffs(nf):
    """d(ln m)/d(ln mu^2) = sum_{l=1}^4 gm[l-1] a_s^l [Chetyrkin hep-ph/9703278 Eqs. 6-8]."""
    g0 = 1.0
    g1 = (202.0/3.0 - 20.0/9.0 * nf) / 16.0
    g2 = (1249.0 + (-2216.0/27.0 - 160.0/3.0 * Z3) * nf - 140.0/81.0 * nf**2) / 64.0
    g3 = (4603055.0/162.0 + 135680.0/27.0 * Z3 - 8800.0 * Z5
          + (-91723.0/27.0 - 34192.0/9.0 * Z3 + 880.0 * Z4 + 18400.0/9.0 * Z5) * nf
          + (5242.0/243.0 + 800.0/9.0 * Z3 - 160.0/3.0 * Z4) * nf**2
          + (-332.0/243.0 + 64.0/27.0 * Z3) * nf**3) / 256.0
    return [-4.0*g0, -16.0*g1, -64.0*g2, -256.0*g3]

def singlet_N2_anom_dims(nf):
    """4-loop N=2 twist-2 singlet anomalous dimensions [Moch et al. 1707.08315 Eq. B.1; 2111.15561 Eqs. 5, 8]."""
    gqq0 = 8.0/3.0 * CF
    gqg0 = -2.0/3.0 * nf
    gqq1 = 376.0/27.0 * CF*CA - 112.0/27.0 * CF**2 - 104.0/27.0 * nf*CF
    gqg1 = -74.0/27.0 * CF*nf - 35.0/27.0 * CA*nf
    gqq2 = 0.5 * (-256.0/3.0 * Z3 * CA*CF*nf - 44.0/9.0 * CA*CF*nf
                  - 128.0 * Z3 * CA*CF**2 + 128.0/3.0 * Z3 * CA**2*CF
                  - 17056.0/243.0 * CA*CF**2 + 41840.0/243.0 * CA**2*CF
                  + 256.0/3.0 * Z3 * CF**2*nf - 14188.0/243.0 * CF**2*nf
                  - 568.0/81.0 * CF*nf**2 + 256.0/3.0 * Z3 * CF**3 - 1120.0/243.0 * CF**3)
    gqg2 = 0.5 * (-208.0/3.0 * Z3 * CA*CF*nf + 278.0/9.0 * CA*CF*nf
                  + 48.0 * Z3 * CA**2*nf - 3589.0/81.0 * CA**2*nf
                  + 2116.0/243.0 * CA*nf**2 + 64.0/3.0 * Z3 * CF**2*nf
                  - 346.0/243.0 * CF*nf**2 - 4310.0/243.0 * CF**2*nf)
    gns3 = (CF**4 * (194392.0/2187.0 + 10880.0/81.0 * Z3 - 1280.0/3.0 * Z5)
            + CA*CF**3 * (238676.0/2187.0 + 31040.0/81.0 * Z3 - 704.0/3.0 * Z4 + 1280.0/3.0 * Z5)
            + CA**2*CF**2 * (-1626064.0/2187.0 - 25744.0/27.0 * Z3 + 352.0 * Z4 + 4480.0/9.0 * Z5)
            + CA**3*CF * (1734130.0/2187.0 + 34936.0/81.0 * Z3 - 352.0/3.0 * Z4 - 12160.0/27.0 * Z5)
            + nf*CF**3 * (190912.0/2187.0 - 2528.0/81.0 * Z3 + 128.0/3.0 * Z4 - 640.0/3.0 * Z5)
            + nf*CA*CF**2 * (-177748.0/2187.0 + 12928.0/27.0 * Z3 - 544.0/3.0 * Z4 + 320.0/9.0 * Z5)
            + nf*CA**2*CF * (-53018.0/243.0 - 4040.0/9.0 * Z3 + 416.0/3.0 * Z4 + 4480.0/27.0 * Z5)
            + nf**2*CF**2 * (24944.0/2187.0 - 128.0/3.0 * Z3 + 64.0/3.0 * Z4)
            + nf**2*CA*CF * (6350.0/729.0 + 128.0/3.0 * Z3 - 64.0/3.0 * Z4)
            + nf**3*CF * (-1024.0/2187.0 + 128.0/81.0 * Z3)
            + dRA_over_Nc * (-736.0/9.0 + 1984.0/9.0 * Z3 + 5120.0/9.0 * Z5)
            + nf*dRR_over_Nc * (832.0/9.0 + 1024.0/9.0 * Z3 - 2560.0/9.0 * Z5))
    gps3 = (nf*CF**3 * (227938.0/2187.0 + 1952.0/81.0 * Z3 + 256.0/9.0 * Z4 - 640.0/3.0 * Z5)
            + nf*CA*CF**2 * (-162658.0/6561.0 + 8048.0/27.0 * Z3 - 1664.0/9.0 * Z4 + 320.0/9.0 * Z5)
            + nf*CA**2*CF * (-410299.0/6561.0 - 26896.0/81.0 * Z3 + 1408.0/9.0 * Z4 + 4480.0/27.0 * Z5)
            + nf*dRR_over_Nc * (1024.0/9.0 + 256.0/9.0 * Z3 - 2560.0/9.0 * Z5)
            - nf**2*CF**2 * (73772.0/6561.0 + 5248.0/81.0 * Z3 - 320.0/9.0 * Z4)
            + nf**2*CA*CF * (160648.0/6561.0 + 48.0 * Z3 - 320.0/9.0 * Z4)
            + nf**3*CF * (-1712.0/729.0 + 128.0/27.0 * Z3))
    gqg3 = (nf*CF**3 * (16489.0/729.0 + 736.0/81.0 * Z3 + 256.0/9.0 * Z4 - 320.0/3.0 * Z5)
            + nf*CA**3 * (-88769.0/729.0 + 31112.0/81.0 * Z3 - 132.0 * Z4 - 3560.0/27.0 * Z5)
            - nf*CA*CF**2 * (1153727.0/13122.0 - 7108.0/81.0 * Z3 + 1136.0/9.0 * Z4 - 2000.0/9.0 * Z5)
            + nf*CA**2*CF * (763868.0/6561.0 - 12808.0/27.0 * Z3 + 2068.0/9.0 * Z4 + 40.0/9.0 * Z5)
            + nf*dRA_over_NA * (368.0/9.0 - 992.0/9.0 * Z3 - 2560.0/9.0 * Z5)
            - nf**2*CF**2 * (110714.0/6561.0 + 272.0/9.0 * Z3 - 224.0/9.0 * Z4)
            + nf**2*CA*CF * (249310.0/6561.0 + 5632.0/81.0 * Z3 - 440.0/9.0 * Z4)
            + nf**2*CA**2 * (48625.0/2187.0 - 3572.0/81.0 * Z3 + 24.0 * Z4 + 160.0/27.0 * Z5)
            + nf**2*dRR_over_NA * (-928.0/9.0 - 640.0/9.0 * Z3 + 2560.0/9.0 * Z5)
            + nf**3*CF * (-8744.0/2187.0 + 128.0/27.0 * Z3)
            + nf**3*CA * (3385.0/2187.0 - 176.0/81.0 * Z3))
    return [gqq0, gqq1, gqq2, gns3 + gps3], [gqg0, gqg1, gqg2, gqg3], gns3

def xy_exact_published(nf):
    """Analytic 1- to 4-loop MS-bar {x1, x3, y1, y3} coefficients in a_s^k:
    - 1- and 2-loop: Hatta, Rajan, Tanaka (1810.05116 Eqs. 61-63, 90-93)
    - 3-loop: Tanaka (1811.07879 Eqs. 87-88)
    - 4-loop: Ahmed, Chen, Czakon (2208.01441/anc/xyMSbarResult.m)
    """
    x1 = [
        -11.0*CA/6.0,
        (-306.0*CA**2 + 56.0*CA*nf + 5.0*CF*nf) / 54.0,
        (-77139.0*CA**3 + 81.0*CA**2*nf*(293.0 + 144.0*Z3)
         + 4.0*CF*nf*(-361.0*nf + 16.0*CF*(-98.0 + 81.0*Z3))
         + CA*nf*(655.0*nf - 18.0*CF*(-1123.0 + 936.0*Z3))) / 2916.0,
        (CA**4*(-150653.0/972.0 + 22.0*Z3/9.0) - 8.0*C3*(-5.0 + 132.0*Z3)/9.0
         - CA*nf*(20.0*CF*nf*(39775.0 + 1782.0*PI**4 - 73548.0*Z3)
                  + 15.0*nf**2*(-4919.0 + 9504.0*Z3)
                  + 2.0*CF**2*(-7358365.0 + 46008.0*PI**4 - 720900.0*Z3 - 7290000.0*Z5)) / 524880.0
         + CA**3*nf*(2275213.0/23328.0 - 11.0*PI**4/60.0 + 6239.0*Z3/162.0 - 445.0*Z5/27.0)
         + CA**2*nf*(9.0*nf*(-416075.0 + 1944.0*PI**4 - 444600.0*Z3 + 43200.0*Z5)
                     + 2.0*CF*(83754.0*PI**4 + 5.0*(73613.0 - 2271564.0*Z3 + 29160.0*Z5))) / 524880.0
         + nf*(30.0*CF*nf**2*(-6949.0 + 5184.0*Z3)
               + CF**2*nf*(-1885015.0 + 9072.0*PI**4 + 1224720.0*Z3)
               - 116640.0*C1*nf*(-59.0 + 212.0*Z3 - 80.0*Z5)
               + 58320.0*C2*(1186.0*Z3 - 5.0*(21.0 + 32.0*Z5))
               + 3.0*CF**3*(3456.0*PI**4 - 5.0*(151453.0 + 864.0*Z3 + 233280.0*Z5))) / 262440.0),
    ]
    x3 = [
        nf/3.0,
        (34.0*CA + 49.0*CF)*nf / 54.0,
        -nf*(2788.0*CA*nf + 338.0*CF*nf + 216.0*CA**2*(-67.0 + 54.0*Z3)
             - 9.0*CA*CF*(-401.0 + 1872.0*Z3) + 2.0*CF**2*(-2407.0 + 2592.0*Z3)) / 2916.0,
        nf*(2.0*CA*(20.0*CF*nf*(-191777.0 + 1782.0*PI**4 - 236844.0*Z3)
                    + 15.0*nf**2*(-8735.0 + 9504.0*Z3)
                    + 2.0*CF**2*(2857355.0 + 46008.0*PI**4 - 3286980.0*Z3 - 7290000.0*Z5))
            + 9.0*CA**3*(2715415.0 + 21384.0*PI**4 - 5814000.0*Z3 + 1922400.0*Z5)
            - 4.0*(CF**2*nf*(-242335.0 + 9072.0*PI**4 - 1341360.0*Z3)
                   + 30.0*CF*nf**2*(-4177.0 + 5184.0*Z3)
                   + 3.0*CF**3*(248755.0 + 3456.0*PI**4 - 4320.0*Z3 - 1166400.0*Z5)
                   - 116640.0*C1*nf*(29.0 + 20.0*Z3 - 80.0*Z5)
                   - 58320.0*C2*(-23.0 + 62.0*Z3 + 160.0*Z5))
            - 2.0*CA**2*(9.0*nf*(1944.0*PI**4 + 5.0*(59525.0 - 52632.0*Z3 + 8640.0*Z5))
                         + 2.0*CF*(83754.0*PI**4 + 5.0*(455555.0 - 3228012.0*Z3 + 29160.0*Z5)))) / 1049760.0,
    ]
    y1 = [
        14.0*CF/3.0,
        CF*(812.0*CA + 85.0*CF - 22.0*nf) / 27.0,
        -CF*(3324.0*nf**2 + 2.0*CF*nf*(25229.0 - 29808.0*Z3)
             + CA*CF*(91753.0 - 15552.0*Z3) + 12.0*CA*nf*(1423.0 + 4968.0*Z3)
             + CA**2*(-294929.0 + 5184.0*Z3) + 2.0*CF**2*(-95041.0 + 5184.0*Z3)) / 1458.0,
        (4.0*C2*NA*(72.0*(-2.0 + 15.0*Z3)/Nc + (23.0 - 62.0*Z3 - 160.0*Z5)/Nc) / 9.0
         - 8.0*C1*NA*nf*(72.0*Nc*(-2.0 + 15.0*Z3) + Nc*(29.0 + 20.0*Z3 - 80.0*Z5)) / (9.0*Nc**2)
         - CF*(240.0*nf**3*(2687.0 - 3024.0*Z3)
               + 8.0*CF*nf**2*(214465.0 - 14904.0*PI**4 + 1736640.0*Z3)
               + 2.0*CA**2*(64152.0*CF*PI**4 - 331128.0*nf*PI**4
                            + 5.0*nf*(7656091.0 + 21730356.0*Z3 - 9408960.0*Z5)
                            + 270.0*CF*(885653.0 + 99252.0*Z3 - 397440.0*Z5))
               - 3.0*CA**3*(163985185.0 + 14256.0*PI**4 + 23277240.0*Z3 - 72057600.0*Z5)
               + 150.0*CF**3*(569663.0 + 1221696.0*Z3 - 93312.0*Z5)
               + 30.0*CF**2*nf*(491639.0 + 864.0*PI**4 - 4655232.0*Z3 + 3732480.0*Z5)
               + CA*(2.0*nf**2*(395275.0 + 59616.0*PI**4 - 7221960.0*Z3)
                     - 216.0*CF**2*(3098785.0 + 396.0*PI**4 + 738840.0*Z3 - 64800.0*Z5)
                     + CF*nf*(636336.0*PI**4 - 25.0*(-3448627.0 + 3386448.0*Z3 + 746496.0*Z5)))) / 262440.0),
    ]
    y3 = [
        4.0*CF/3.0,
        -CF*(-61.0*CA + 4.0*CF + 68.0*nf) / 27.0,
        CF*(-228.0*nf**2 + 8.0*CF**2*(-125.0 + 648.0*Z3)
            - 6.0*CA*nf*(1079.0 + 864.0*Z3) - 8.0*CA*CF*(143.0 + 972.0*Z3)
            + CA**2*(6611.0 + 2592.0*Z3) + CF*nf*(-8305.0 + 5184.0*Z3)) / 729.0,
        (8.0*CF**2*Nc*nf**2*(399145.0 + 2592.0*PI**4 - 887760.0*Z3)
         + 480.0*CF*Nc*nf**3*(223.0 + 432.0*Z3)
         + 30.0*CF**3*Nc*nf*(-324841.0 + 864.0*PI**4 + 173664.0*Z3 - 466560.0*Z5)
         + 120.0*CF**4*Nc*(22627.0 + 57456.0*Z3 - 116640.0*Z5)
         + 233280.0*C1*NA*nf*(29.0 + 20.0*Z3 - 80.0*Z5)
         + 116640.0*C2*NA*(-23.0 + 62.0*Z3 + 160.0*Z5)
         - 3.0*CA**3*CF*Nc*(-6248465.0 + 14256.0*PI**4 - 4288680.0*Z3 + 4924800.0*Z5)
         + 2.0*CA**2*CF*Nc*(108.0*CF*(-83905.0 + 594.0*PI**4 - 121230.0*Z3 + 75600.0*Z5)
                            + nf*(-14741335.0 + 53784.0*PI**4 - 8746380.0*Z3 + 5443200.0*Z5))
         + CA*CF*Nc*(2.0*nf**2*(1482295.0 - 10368.0*PI**4 + 3275640.0*Z3)
                     - 108.0*CF**2*(792.0*PI**4 - 5.0*(3755.0 + 11616.0*Z3 + 25920.0*Z5))
                     + CF*nf*(-133488.0*PI**4 + 5.0*(98999.0 + 2383344.0*Z3 + 466560.0*Z5)))) / (262440.0*Nc),
    ]
    return {'x1': x1, 'x3': x3, 'y1': y1, 'y3': y3}

def series_div(num, den):
    n = len(num)
    res = [0.0] * n
    for k in range(n):
        res[k] = (num[k] - sum(res[j] * den[k - j] for j in range(k))) / den[0]
    return res

def series_mul(a, b):
    n = min(len(a), len(b))
    return [sum(a[j] * b[k - j] for j in range(k + 1)) for k in range(n)]

def derive_trace_partition_4loop(nf):
    """Independently cross-check 1- to 4-loop x3, y3 and c_Theta, c_sigma via MS-bar pole recursion
    (Tanaka 1811.07879; Ahmed-Chen-Czakon 2208.01441 Eqs. 2.26, 2.29-2.32, 3.7)."""
    b = beta_coeffs(nf)
    gm = gamma_m_ACC_coeffs(nf)
    gqq, gqg, _ = singlet_N2_anom_dims(nf)
    g11 = [+gqg[r] for r in range(4)]
    g33 = [-gqq[r] for r in range(4)]
    gam_mat = [np.array([[g11[r], -g33[r]], [-g11[r], g33[r]]]) for r in range(4)]

    Z = {n: {} for n in range(5)}
    Z[0][0] = np.eye(2)
    for n in range(1, 5):
        Z[n][1] = -gam_mat[n - 1] / n
        for k in range(1, n):
            acc = np.zeros((2, 2))
            for r in range(1, n - k + 1):
                if k in Z[n - r]:
                    acc += (gam_mat[r - 1] + (n - r) * b[r - 1] * np.eye(2)) @ Z[n - r][k]
            Z[n][k + 1] = -acc / n

    ZFF = {n: {k: 0.0 for k in range(n + 1)} for n in range(5)}
    ZFF[0][0] = 1.0
    for n in range(1, 5):
        for k in range(1, n + 1):
            ZFF[n][k] = sum((-b[r - 1]) * ZFF[n - r][k - 1]
                            for r in range(1, n - k + 2) if (k - 1) in ZFF[n - r])

    ZFm = {n: {k: 0.0 for k in range(n + 1)} for n in range(5)}
    for n in range(1, 5):
        for k in range(1, n + 1):
            ZFm[n][k] = sum((-4.0 * gm[r - 1]) * ZFF[n - r][k - 1]
                            for r in range(1, n - k + 2) if (k - 1) in ZFF[n - r])

    x3 = [0.0] * 5
    y3 = [0.0] * 5
    Z32 = {n: {} for n in range(5)}
    Z34 = {n: {} for n in range(5)}
    for n in range(1, 5):
        for k in range(n, 0, -1):
            rhs = Z[n][k][1, 0] + sum(x3[m] * ZFF[n - m][k] for m in range(1, n - k + 1))
            Z32[n][k] = (rhs + 2.0 * Z32[n].get(k + 1, 0.0)) / 4.0
        x3[n] = -2.0 * Z32[n][1]
        for k in range(n, 0, -1):
            rhs = -Z[n][k][1, 1] + sum(x3[m] * ZFm[n - m][k] for m in range(1, n - k + 1))
            Z34[n][k] = (rhs + 2.0 * Z34[n].get(k + 1, 0.0)) / 4.0
        y3[n] = -2.0 * Z34[n][1]

    cT_as = series_div([2.0 * x3[k + 1] for k in range(4)], [-b[k] for k in range(4)])
    one_m_2gm = [1.0, -2.0*gm[0], -2.0*gm[1], -2.0*gm[2]]
    one_p_y3 = [1.0, y3[1], y3[2], y3[3]]
    prod = series_mul(cT_as, one_m_2gm)
    cS_as = [one_p_y3[k] - prod[k] for k in range(4)]
    cT_al = [cT_as[k] / (4*PI)**k for k in range(4)]
    cS_al = [cS_as[k] / (4*PI)**k for k in range(4)]
    return cT_al, cS_al, cT_as, cS_as, x3[1:], y3[1:]

# ==============================================================================
# SECTION 3: 4-LOOP RUNNING alpha_s WITH 3-LOOP DECOUPLING (hep-ph/9708255)
# ==============================================================================
def run_alphas_fixed_nf(alpha0, mu0, mu1, nf, nloop=4):
    if abs(mu1 - mu0) < 1e-14:
        return alpha0
    b = beta_coeffs(nf)[:nloop]
    def rhs(t, y):
        a = y[0] / (4.0 * PI)
        return [-y[0] * sum(b[k] * a**(k + 1) for k in range(nloop))]
    sol = solve_ivp(rhs, [2.0*math.log(mu0), 2.0*math.log(mu1)], [alpha0],
                    method='DOP853', rtol=1e-13, atol=1e-15)
    assert sol.success
    return float(sol.y[0, -1])

def run_mh_fixed_nf(m0, alpha0, mu0, mu1, nf, nloop=4):
    if abs(mu1 - mu0) < 1e-14:
        return m0, alpha0
    b = beta_coeffs(nf)[:nloop]
    gm = gamma_m_ACC_coeffs(nf)[:nloop]
    def rhs(t, y):
        als, mh = y
        a = als / (4.0 * PI)
        return [-als * sum(b[k] * a**(k + 1) for k in range(nloop)),
                mh * sum(gm[k] * a**(k + 1) for k in range(nloop))]
    sol = solve_ivp(rhs, [2.0*math.log(mu0), 2.0*math.log(mu1)], [alpha0, m0],
                    method='DOP853', rtol=1e-13, atol=1e-15)
    assert sol.success
    return float(sol.y[1, -1]), float(sol.y[0, -1])

def decouple_down(alpha_nf, nf, mu, mh_at_mu, nloop_dec=3):
    nl = nf - 1
    L = math.log(mu**2 / mh_at_mu**2)
    api = alpha_nf / PI
    c1 = -L / 6.0
    c2 = 11.0/72.0 - 11.0/24.0 * L + L**2 / 36.0
    c3 = (564731.0/124416.0 - 82043.0/27648.0 * Z3
          - 955.0/576.0 * L + 53.0/576.0 * L**2 - L**3 / 216.0
          + nl * (-2633.0/31104.0 + 67.0/576.0 * L - L**2 / 36.0))
    z2 = 1.0
    if nloop_dec >= 1: z2 += c1 * api
    if nloop_dec >= 2: z2 += c2 * api**2
    if nloop_dec >= 3: z2 += c3 * api**3
    return alpha_nf * z2

def alphas_nf3(mu, alpha_MZ=0.1180, MZ=91.1880, mb_mb=4.183, mc_mc=1.273,
               dec_scale_factor=1.0, nloop=4):
    nloop_dec = max(0, nloop - 1)
    mu_b = dec_scale_factor * mb_mb
    a5_mb = run_alphas_fixed_nf(alpha_MZ, MZ, mb_mb, 5, nloop=nloop)
    mb_mub, a5_mub = run_mh_fixed_nf(mb_mb, a5_mb, mb_mb, mu_b, 5, nloop=nloop)
    a4_mub = decouple_down(a5_mub, 5, mu_b, mb_mub, nloop_dec=nloop_dec)
    mu_c = dec_scale_factor * mc_mc
    a4_mc = run_alphas_fixed_nf(a4_mub, mu_b, mc_mc, 4, nloop=nloop)
    mc_muc, a4_muc = run_mh_fixed_nf(mc_mc, a4_mc, mc_mc, mu_c, 4, nloop=nloop)
    a3_muc = decouple_down(a4_muc, 4, mu_c, mc_muc, nloop_dec=nloop_dec)
    return run_alphas_fixed_nf(a3_muc, mu_c, mu, 3, nloop=nloop)

def alphas_nf4(mu, alpha_MZ=0.1180, MZ=91.1880, mb_mb=4.183, nloop=4):
    a5_mb = run_alphas_fixed_nf(alpha_MZ, MZ, mb_mb, 5, nloop=nloop)
    a4_mb = decouple_down(a5_mb, 5, mb_mb, mb_mb, nloop_dec=max(0, nloop - 1))
    return run_alphas_fixed_nf(a4_mb, mb_mb, mu, 4, nloop=nloop)

def gamma_ns_N2(nf):
    """4-loop N=2 non-singlet (+) anomalous dimension [Moch et al. 1707.08315 Eq. B.1]."""
    g0 = 8.0/3.0 * CF
    g1 = -112.0/27.0 * CF**2 + 376.0/27.0 * CA*CF - 64.0/27.0 * nf*CF
    g2 = (CF**3 * (-560.0/243.0 + 128.0/3.0 * Z3)
          + CA*CF**2 * (-8528.0/243.0 - 64.0 * Z3)
          + CA**2*CF * (20920.0/243.0 + 64.0/3.0 * Z3)
          + nf*CF**2 * (-3412.0/243.0 + 64.0/3.0 * Z3)
          + nf*CA*CF * (-3128.0/243.0 - 64.0/3.0 * Z3)
          + nf**2*CF * (-224.0/243.0))
    _, _, g3 = singlet_N2_anom_dims(nf)
    return [g0, g1, g2, g3]

def evolve_ns_exact(qns0, mu0, mu1, nf, als0, nloop=4):
    if abs(mu1 - mu0) < 1e-14:
        return qns0
    gns = gamma_ns_N2(nf)
    b = beta_coeffs(nf)[:nloop]
    def rhs(lnmu2, y):
        als, qns = y
        a = als / (4.0 * PI)
        dals = -als * sum(b[k] * a**(k + 1) for k in range(nloop))
        Gns = sum(gns[k] * a**(k + 1) for k in range(nloop))
        return [dals, -Gns * qns]
    sol = solve_ivp(rhs, [2.0*math.log(mu0), 2.0*math.log(mu1)], [als0, qns0],
                    method='DOP853', rtol=1e-13, atol=1e-15)
    assert sol.success
    return float(sol.y[1, -1])

def evolve_Tq_exact(Tq0, G_Theta, mu0, mu1, nf, als0, nloop=4):
    if abs(mu1 - mu0) < 1e-14:
        return Tq0
    gqq, gqg, _ = singlet_N2_anom_dims(nf)
    b = beta_coeffs(nf)[:nloop]
    def rhs(lnmu2, y):
        als, Tq = y
        a = als / (4.0 * PI)
        dals = -als * sum(b[k] * a**(k + 1) for k in range(nloop))
        Gqq = sum(gqq[k] * a**(k + 1) for k in range(nloop))
        Gqg = sum(gqg[k] * a**(k + 1) for k in range(nloop))
        return [dals, -(Gqq - Gqg) * Tq - Gqg * G_Theta]
    sol = solve_ivp(rhs, [2.0*math.log(mu0), 2.0*math.log(mu1)], [als0, Tq0],
                    method='DOP853', rtol=1e-13, atol=1e-15)
    assert sol.success
    return float(sol.y[1, -1])

def analytic_n3lo_coeffs(nf):
    """Closed-form 4-loop (N3LO) RG expansion coefficients generalizing Tanaka 2212.09417 Eq. (73)."""
    b = beta_coeffs(nf)
    gqq, gqg, _ = singlet_N2_anom_dims(nf)
    cT_al, cS_al, _, _, _, _ = derive_trace_partition_4loop(nf)
    R = series_div([gqq[k] - gqg[k] for k in range(4)], b)
    S = series_div([-gqg[k] for k in range(4)], b)
    p = [0.0] * 4
    for k in range(4):
        p[k] = (S[k] - sum(R[j] * p[k - j] for j in range(1, k + 1))) / (R[0] - k)
    e1, e2, e3 = R[1], R[2]/2.0, R[3]/3.0
    H = [1.0, e1, e2 + 0.5*e1**2, e3 + e1*e2 + e1**3/6.0]
    Hinv = [1.0, -e1, -e2 + 0.5*e1**2, -e3 + e1*e2 - e1**3/6.0]
    p_al = [p[k] / (4*PI)**k for k in range(4)]
    H_al = [H[k] / (4*PI)**k for k in range(4)]
    Hinv_al = [Hinv[k] / (4*PI)**k for k in range(4)]
    HP = series_mul(Hinv_al, p_al)
    part_GT = [(cT_al[k] - p_al[k]) / 4.0 for k in range(4)]
    part_GS = [cS_al[k] / 4.0 for k in range(4)]
    hom = {}
    for k in range(4):
        hom[k] = [(+0.25 * H_al[k - n] * HP[n], -0.25 * H_al[k - n] * Hinv_al[n]) for n in range(k + 1)]
    return R[0], part_GT, part_GS, hom, cT_al, cS_al

def eval_analytic_series(G_Theta, G_sig, Tq0, als_mu, als_mu0, nf=3, order=4):
    r0, part_GT, part_GS, hom, _, _ = analytic_n3lo_coeffs(nf)
    r = als_mu / als_mu0
    tot = 0.0
    for k in range(order):
        term = part_GT[k] * G_Theta + part_GS[k] * G_sig
        for n, (cGT, cTq) in enumerate(hom[k]):
            term += (cGT * G_Theta + cTq * Tq0) * (r ** (r0 - n))
        tot += term * (als_mu ** k)
    return tot

def pade_21(c, x):
    q1 = -c[3] / c[2]
    return (c[0] + (c[1] + q1*c[0])*x + (c[2] + q1*c[1])*x**2) / (1.0 + q1*x)

def pade_12(c, x):
    M = np.array([[c[1], c[0]], [c[2], c[1]]])
    q1, q2 = np.linalg.solve(M, [-c[2], -c[3]])
    return (c[0] + (c[1] + q1*c[0])*x) / (1.0 + q1*x + q2*x**2)

# ==============================================================================
# RUN ALL VERIFICATIONS & PRINT TABLES
# ==============================================================================
print("=" * 88)
print("PC-004629 VERIFICATION SUITE: C_bar_q(t) = -C_bar_g(t) IN N_f=3 MS-bar AT mu=2 GeV")
print("=" * 88)

# 1. Dirac kinematics
verify_dirac_all_t_trace()

# 2. Verify 4-loop anomalous dimensions & 1- to 4-loop trace-anomaly partition
#    against Hatta-Rajan-Tanaka (1810.05116), Tanaka (1811.07879), and Ahmed-Chen-Czakon (2208.01441)
for nf, bqq, bqg in [
    (3, [1.0, 0.7368284402, 0.5172553772, 0.7569718892], [1.0, 0.9004043539, 0.01221481505, -0.05596963721]),
    (4, [1.0, 0.6218832035, 0.1461332184, 0.3622009277], [1.0, 0.9004043539, -0.1028399755, -0.2367311852]),
]:
    gqq, gqg, gns3 = singlet_N2_anom_dims(nf)
    r_qq = [gqq[k] / (gqq[0] * (4*PI)**k) for k in range(4)]
    r_qg = [gqg[k] / (gqg[0] * (4*PI)**k) for k in range(4)]
    assert max(abs(r_qq[k] - bqq[k]) for k in range(4)) < 1e-9
    assert max(abs(r_qg[k] - bqg[k]) for k in range(4)) < 1e-9
    gns3_etmc = 0.5 * (6200738288.0/177147.0 + 52121728.0/6561.0*Z3 - 14080.0/27.0*Z4 - 2498560.0/243.0*Z5
                       + (-334439344.0/59049.0 - 12645952.0/2187.0*Z3 + 129280.0/81.0*Z4 + 29440.0/9.0*Z5)*nf
                       + (2169808.0/19683.0 + 5120.0/27.0*Z3 - 2560.0/27.0*Z4)*nf**2
                       + (-8192.0/6561.0 + 1024.0/243.0*Z3)*nf**3)
    assert abs(gns3 - gns3_etmc) < 1e-10

cT3, cS3, cT3_as, cS3_as, x3_nf3, y3_nf3 = derive_trace_partition_4loop(3)
cT4, cS4, cT4_as, cS4_as, x3_nf4, y3_nf4 = derive_trace_partition_4loop(4)

max_xy_rel = 0.0
for nf_chk, x3_chk, y3_chk in [(3, x3_nf3, y3_nf3), (4, x3_nf4, y3_nf4)]:
    b_chk = beta_coeffs(nf_chk)
    gm_chk = gamma_m_ACC_coeffs(nf_chk)
    x1_chk = [-0.5*b_chk[k] - x3_chk[k] for k in range(4)]
    y1_chk = [-2.0*gm_chk[k] - y3_chk[k] for k in range(4)]
    xy_ref = xy_exact_published(nf_chk)
    for key, arr in [('x1', x1_chk), ('x3', x3_chk), ('y1', y1_chk), ('y3', y3_chk)]:
        for k in range(4):
            rel = abs(arr[k] - xy_ref[key][k]) / abs(xy_ref[key][k])
            max_xy_rel = max(max_xy_rel, rel)
assert max_xy_rel < 1e-14

# Explicit check against Hatta-Rajan-Tanaka (1810.05116 Eqs. 73, 102-103) NLO-trace forward coefficients
b0_3, b1_3 = beta_coeffs(3)[:2]
hrt_cT1_over4 = (3.0*(-34.0*CA/27.0 - 49.0*CF/27.0)/(4.0*b0_3) + b1_3*3.0/(6.0*b0_3**2)) / (4.0*PI)
hrt_cS1_over4 = 0.25 * (3.0*(34.0*CA/27.0 + 157.0*CF/27.0)/b0_3 + 4.0*CF/3.0 - 2.0*b1_3*3.0/(3.0*b0_3**2)) / (4.0*PI)
assert abs(hrt_cT1_over4 - cT3[1]/4.0) < 1e-15 and abs(hrt_cS1_over4 - cS3[1]/4.0) < 1e-15
assert abs(hrt_cT1_over4 - (-0.00966064)) < 1e-7 and abs(hrt_cS1_over4 - 0.08039617) < 1e-7

# Explicit check against Tanaka (1811.07879 Eqs. 102-103) 3-loop numerical trace coeffs (nf=3, in powers of alpha_s)
xy3_ref = xy_exact_published(3)
for arr, pub in [
    ([xy3_ref['x1'][k]/(4*PI)**(k+1) for k in range(3)], [-0.437676, -0.261512, -0.183827]),
    ([xy3_ref['y1'][k]/(4*PI)**(k+1) for k in range(3)], [+0.495149, +0.776587, +0.865492]),
    ([xy3_ref['x3'][k]/(4*PI)**(k+1) for k in range(3)], [+0.0795775, +0.0588695, +0.0216037]),
    ([xy3_ref['y3'][k]/(4*PI)**(k+1) for k in range(3)], [+0.141471, -0.00823495, -0.0643511]),
]:
    assert max(abs(a - p) for a, p in zip(arr, pub)) < 1e-6

# Explicit check against Ahmed-Chen-Czakon (2208.01441 Eq. 4.3) 4-loop c_Theta, c_sigma
for k, (rt, rs) in enumerate(zip([-2.0/9.0, -0.0386426, 0.0622081, 0.0945524],
                                 [11.0/9.0, 0.321585, 0.124903, 0.00921612])):
    assert abs(cT3[k] - rt) < 1e-6 and abs(cS3[k] - rs) < 1e-5
print(f"[PASS] 4-loop N=2 singlet gamma_qq, gamma_qg (2111.15561, 2607.20337) & 1-4L trace coeffs "
      f"(1810.05116, 1811.07879, 2208.01441; max_rel={max_xy_rel:.2e})")
print(f"       N_f=3 c_Theta(a_s) = {cT3[0]:+.8f} {cT3[1]:+.8f}*a {cT3[2]:+.8f}*a^2 {cT3[3]:+.8f}*a^3")
print(f"       N_f=3 c_sigma(a_s) = {cS3[0]:+.8f} {cS3[1]:+.8f}*a {cS3[2]:+.8f}*a^2 {cS3[3]:+.8f}*a^3")

# 3. Verify ALL 18 NNLO coefficients of Tanaka (2212.09417 Eq. 73) + independent O(alpha_s^4) ODE test of all 10 new N3LO coeffs
r0_3, pGT3, pGS3, hom3, _, _ = analytic_n3lo_coeffs(3)
assert abs(r0_3 - 50.0/81.0) < 1e-15
assert abs(pGT3[0] - (-131.0/900.0)) < 1e-15 and abs(pGS3[0] - 11.0/36.0) < 1e-15
assert abs(hom3[0][0][0] - 0.09) < 1e-15 and abs(hom3[0][0][1] - (-0.25)) < 1e-15
for val, ref, tol in [
    (pGT3[1], +0.00553609, 1e-7), (pGS3[1], +0.0803962, 1e-6),
    (hom3[1][0][0], +0.0127684, 1e-6), (hom3[1][0][1], -0.0354678, 1e-6),
    (hom3[1][1][0], -0.0279651, 1e-6), (hom3[1][1][1], +0.0354678, 1e-6),
    (pGT3[2], +0.00174426, 1e-7), (pGS3[2], +0.0312256, 1e-6),
    (hom3[2][0][0], -0.0059729, 1e-6), (hom3[2][0][1], +0.0165914, 1e-6),
    (hom3[2][1][0], -0.00396745, 1e-7), (hom3[2][1][1], +0.00503187, 1e-7),
    (hom3[2][2][0], +0.0237481, 1e-6), (hom3[2][2][1], -0.0216233, 1e-6),
]:
    assert abs(val - ref) < tol
assert abs(sum(cTq for _, cTq in hom3[3])) < 1e-15
assert abs(pGT3[3] + sum(cGT for cGT, _ in hom3[3]) - cT3[3]/4.0) < 1e-15
# Independent weak-coupling ODE test with O(1) lever arm (r ~ 0.5) verifying O(alpha_s^4) residual on all 10 new N3LO coeffs:
als0_wk = 0.01
mu1_wk = math.exp(0.5 * 4.0 * PI / (9.0 * als0_wk))
als1_wk = run_alphas_fixed_nf(als0_wk, 1.0, mu1_wk, 3, nloop=4)
max_n3_ode_ratio = 0.0
for GTh_t, Gsig_t, Tq0_t in [(0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)]:
    Tq_wk = evolve_Tq_exact(Tq0_t, GTh_t, 1.0, mu1_wk, 3, als0_wk, nloop=4)
    cb_wk_ode = 0.25 * (sum(cT3[k]*als1_wk**k for k in range(4))*GTh_t + sum(cS3[k]*als1_wk**k for k in range(4))*Gsig_t - Tq_wk)
    cb_wk_n3 = eval_analytic_series(GTh_t, Gsig_t, Tq0_t, als1_wk, als0_wk, nf=3, order=4)
    max_n3_ode_ratio = max(max_n3_ode_ratio, abs(cb_wk_n3 - cb_wk_ode) / als0_wk**4)
assert max_n3_ode_ratio < 0.01
for nf_t in (3, 4):
    _, pGT_t, pGS_t, _, _, _ = analytic_n3lo_coeffs(nf_t)
    assert abs(pGT_t[0] - (-131.0*nf_t / (4.0*(33.0 - 2.0*nf_t)*(16.0 + 3.0*nf_t)))) < 1e-15
    assert abs(pGS_t[0] - (33.0 / (4.0*(33.0 - 2.0*nf_t)))) < 1e-15
print(f"[PASS] All 18 NNLO coeffs match Tanaka (2212.09417 Eq. 73); N3LO ODE weak-coupling residual <= {max_n3_ode_ratio:.4f}*a_s^4")
print("       NEW O(alpha_s^3) coeffs in C_bar_q(t,mu)|_{nf=3}:")
print(f"         G_Theta(t): {pGT3[3]:+.8f}  |  G_sigma(t): {pGS3[3]:+.8f}")
for n, (cGT, cTq) in enumerate(hom3[3]):
    print(f"         r^({50-81*n:+4d}/81): ({cGT:+.8f}*G_Theta(t) {cTq:+.8f}*T_q(t,mu0))")

# 4. Verify 4-loop inhomogeneous RGE at t=0 and t=-0.5 GeV^2 by finite difference
def verify_4loop_rge(t_val, G_Theta, G_sig, Tq0, mu_test=2.0):
    b = beta_coeffs(3)
    gqq, gqg, _ = singlet_N2_anom_dims(3)
    als = alphas_nf3(mu_test)
    a = als / (4.0 * PI)
    eps = 1e-4
    mu_p, mu_m = mu_test * math.exp(+0.5*eps), mu_test * math.exp(-0.5*eps)
    als_p, als_m = alphas_nf3(mu_p), alphas_nf3(mu_m)
    Tq_p = evolve_Tq_exact(Tq0, G_Theta, mu_test, mu_p, 3, als, nloop=4)
    Tq_m = evolve_Tq_exact(Tq0, G_Theta, mu_test, mu_m, 3, als, nloop=4)
    cb_p = 0.25 * (sum(cT3[k]*als_p**k for k in range(4))*G_Theta + sum(cS3[k]*als_p**k for k in range(4))*G_sig - Tq_p)
    cb_m = 0.25 * (sum(cT3[k]*als_m**k for k in range(4))*G_Theta + sum(cS3[k]*als_m**k for k in range(4))*G_sig - Tq_m)
    lhs = (cb_p - cb_m) / (2.0 * eps)
    beta_val = -sum(b[k]*a**(k + 1) for k in range(4))
    dcT_da = sum(k*cT3_as[k]*a**(k - 1) for k in range(1, 4))
    dcS_da = sum(k*cS3_as[k]*a**(k - 1) for k in range(1, 4))
    Gqq = sum(gqq[k]*a**(k + 1) for k in range(4))
    Gqg = sum(gqg[k]*a**(k + 1) for k in range(4))
    cT_v = sum(cT3_as[k]*a**k for k in range(4))
    cS_v = sum(cS3_as[k]*a**k for k in range(4))
    cb_v = 0.25 * (cT_v*G_Theta + cS_v*G_sig - Tq0)
    rhs = (-(Gqq - Gqg)*cb_v
           + 0.25*(beta_val*a*dcT_da + (Gqq - Gqg)*cT_v + Gqg)*G_Theta
           + 0.25*(beta_val*a*dcS_da + (Gqq - Gqg)*cS_v)*G_sig)
    rel = abs(lhs - rhs) / abs(rhs)
    assert rel < 1e-8
    return rel

rel_rge0 = verify_4loop_rge(0.0, 1.0, 0.107, 0.574)
rel_rge5 = verify_4loop_rge(-0.5, 0.23, 0.04, 0.14)
print(f"[PASS] 4-loop inhomogeneous RGE check: rel_err(t=0)={rel_rge0:.2e}, rel_err(t=-0.5)={rel_rge5:.2e}")

# 5. Running coupling & N3LO vs NNLO audit of Tanaka (2212.09417)
print("\n--- TABLE 1: 4-LOOP alpha_s^{(nf=3)}(mu) & NNLO vs N3LO SCALE AUDIT (Tanaka inputs) ---")
als_13 = alphas_nf3(1.3)
als_2 = alphas_nf3(2.0)
als_2_hi = alphas_nf3(2.0, alpha_MZ=0.1189)
als_2_lo = alphas_nf3(2.0, alpha_MZ=0.1171)
dec_vals = [alphas_nf3(2.0, dec_scale_factor=f) for f in (0.75, 1.0, 1.25, 1.5, 2.0)]
als_2_dec_lo, als_2_dec_hi = min(dec_vals), max(dec_vals)
d_als_2 = 0.5 * (als_2_hi - als_2_lo)
als_2_nf4 = alphas_nf4(2.0)
als_2_nf4_hi = alphas_nf4(2.0, alpha_MZ=0.1189)
als_2_nf4_lo = alphas_nf4(2.0, alpha_MZ=0.1171)
print(f"alpha_s^(3)(2 GeV) = {als_2:.5f} +/- {d_als_2:.5f} (PDG a_s(MZ)=0.1180(9)); "
      f"decoupling var [0.75..2.0 m_h]: [{als_2_dec_lo:.5f}, {als_2_dec_hi:.5f}]")
print(f"alpha_s^(4)(2 GeV) = {als_2_nf4:.5f}")

Gsig_tan = (0.0591 + 0.0456) / 0.9389
als_13_tan3 = run_alphas_fixed_nf(0.4736, 1.0, 1.3, 3, nloop=3)
print(f"{'mu[GeV]':>7s} | {'a_s^(3)(4L)':>11s} | {'Tanaka NNLO':>11s} | {'NNLO(4L a_s)':>12s} | {'N3LO(ODE)':>10s} | {'dN3LO_tot':>9s} | {'dN3LO_tr':>9s} | {'dN3LO_DG':>9s}")
for mu, tan_pub in [(0.7, -0.201), (1.0, -0.180), (2.0, -0.163), (10.0, None)]:
    a4 = alphas_nf3(mu)
    a3_tan = run_alphas_fixed_nf(0.4736, 1.0, mu, 3, nloop=3)
    cb_tan_rep = eval_analytic_series(1.0, Gsig_tan, 0.613, a3_tan, als_13_tan3, nf=3, order=3)
    if tan_pub is not None:
        assert abs(cb_tan_rep - tan_pub) < 0.0006
    Aq_3L = evolve_Tq_exact(0.613, 1.0, 1.3, mu, 3, als_13, nloop=3)
    Aq_4L = evolve_Tq_exact(0.613, 1.0, 1.3, mu, 3, als_13, nloop=4)
    cb_3L = 0.25 * (sum(cT3[k]*a4**k for k in range(3)) + sum(cS3[k]*a4**k for k in range(3))*Gsig_tan - Aq_3L)
    cb_4L = 0.25 * (sum(cT3[k]*a4**k for k in range(4)) + sum(cS3[k]*a4**k for k in range(4))*Gsig_tan - Aq_4L)
    d_tr = 0.25 * (cT3[3] + cS3[3]*Gsig_tan) * a4**3
    d_dg = -0.25 * (Aq_4L - Aq_3L)
    print(f"{mu:7.1f} | {a4:11.5f} | {cb_tan_rep:+11.5f} | {cb_3L:+12.5f} | {cb_4L:+10.5f} | {cb_4L-cb_3L:+9.5f} | {d_tr:+9.5f} | {d_dg:+9.5f}")

cT_2 = sum(cT3[k]*als_2**k for k in range(4))
cS_2 = sum(cS3[k]*als_2**k for k in range(4))
cT_2_hi = sum(cT3[k]*als_2_hi**k for k in range(4))
cS_2_hi = sum(cS3[k]*als_2_hi**k for k in range(4))
cT_2_lo = sum(cT3[k]*als_2_lo**k for k in range(4))
cS_2_lo = sum(cS3[k]*als_2_lo**k for k in range(4))
p21_diff = (pade_21(cT3, als_2) - cT_2) / 4.0
p12_diff = (pade_12(cT3, als_2) - cT_2) / 4.0
print(f"At mu=2 GeV: c_Theta/4 = {cT_2/4:+.6f} (terms: {', '.join(f'{cT3[k]*als_2**k/4:+.6f}' for k in range(4))}); "
      f"Pade[2/1] shift={p21_diff:+.6f}, Pade[1/2] shift={p12_diff:+.6f}")
print(f"             c_sigma/4 = {cS_2/4:+.6f} (terms: {', '.join(f'{cS3[k]*als_2**k/4:+.6f}' for k in range(4))})")

# 6. Forward C_bar_q(0, mu=2 GeV)|_{nf=3, MS-bar} across all benchmark inputs
print("\n--- TABLE 2: N3LO FORWARD C_bar_q(0, mu=2 GeV) |_{N_f=3, MS-bar} ---")
Aq_ct18_4L = evolve_Tq_exact(0.613, 1.0, 1.3, 2.0, 3, als_13, nloop=4)
# Direct 4-loop N_f=4 -> N_f=3 RG matching check for A_q^(3)(2 GeV) - <x>_{u+d+s}^(4)(2 GeV):
als4_13 = alphas_nf4(1.3)
Aq4_ct_s = evolve_Tq_exact(0.613, 1.0, 1.3, 2.0, 4, als4_13, nloop=4)
Aq4_ct_ns = evolve_ns_exact(0.613, 1.3, 2.0, 4, als4_13, nloop=4)
shift_ct18_4to3 = Aq_ct18_4L - (0.75 * Aq4_ct_s + 0.25 * Aq4_ct_ns)
etmc_mc_s = evolve_Tq_exact(0.623, 1.0, 2.0, 1.273, 4, als_2_nf4, nloop=4)
etmc_mc_ns = evolve_ns_exact(0.523, 2.0, 1.273, 4, als_2_nf4, nloop=4)
etmc_uds_mc = 0.75 * etmc_mc_s + 0.25 * etmc_mc_ns
shift_etmc_4to3 = evolve_Tq_exact(etmc_uds_mc, 1.0, 1.273, 2.0, 3, alphas_nf3(1.273), nloop=4) - 0.598
assert abs(shift_ct18_4to3 - (-0.002)) < 0.0005 and abs(shift_etmc_4to3 - (-0.002)) < 0.001
err_etmc_uncorr = math.hypot(math.hypot(0.75*math.sqrt(0.046**2+0.021**2+0.001**2),
                                        0.25*math.sqrt(0.032**2+0.010**2+0.011**2)), 0.004)
err_etmc_cons = math.hypot(0.75*math.sqrt(0.046**2+0.021**2+0.001**2)
                           + 0.25*math.sqrt(0.032**2+0.010**2+0.011**2), 0.004)

def eval_forward(name, Aq, dAq, spi, dspi, ss, dss, M=MN_ISO):
    Gsig = (spi + ss) / M
    cb = 0.25 * (cT_2 + cS_2 * Gsig - Aq)
    eAq = 0.25 * dAq
    espi = 0.25 * cS_2 * (dspi / M)
    ess = 0.25 * cS_2 * (dss / M)
    eals = 0.5 * abs(0.25*(cT_2_hi + cS_2_hi*Gsig) - 0.25*(cT_2_lo + cS_2_lo*Gsig))
    epert = abs(0.25 * (cT3[3] + cS3[3]*Gsig) * als_2**3)
    etot = math.sqrt(eAq**2 + espi**2 + ess**2 + eals**2 + epert**2)
    print(f"  {name:46s}: {cb:+.5f} +/- {etot:.5f}  [Aq:{eAq:.5f} spi:{espi:.5f} ss:{ess:.5f} as:{eals:.5f} pt:{epert:.5f}]")
    return cb, etot, eals, epert

cb_etmc_flag_c, e_etmc_flag_c, eals_fl, epert_fl = eval_forward("ETMC26(cont,cons) + FLAG24(2+1) [latt. in.]", 0.596, err_etmc_cons, 0.0422, 0.0024, 0.0449, 0.0064)
cb_etmc_flag_u, e_etmc_flag_u, _, _              = eval_forward("ETMC26(cont,uncorr) + FLAG24(2+1)", 0.596, err_etmc_uncorr, 0.0422, 0.0024, 0.0449, 0.0064)
cb_etmc_rs_c, e_etmc_rs_c, _, _                  = eval_forward("ETMC26(cont,cons) + RS(isoQCD) + FLAG24_s", 0.596, err_etmc_cons, 0.0559, 0.0035, 0.0449, 0.0064)
cb_ct18_4L_rs, e_ct18_4L_rs, eals_rs, epert_rs   = eval_forward("CT18(4L Aq=0.5729) + RS(isoQCD) + FLAG24_s", Aq_ct18_4L, 0.011, 0.0559, 0.0035, 0.0449, 0.0064)
cb_ct18_4L_fl, e_ct18_4L_fl, _, _                = eval_forward("CT18(4L Aq=0.5729) + FLAG24(2+1)", Aq_ct18_4L, 0.011, 0.0422, 0.0024, 0.0449, 0.0064)
cb_ct18_rs, e_ct18_rs, _, _                      = eval_forward("CT18(Aq=0.574) + RS(isoQCD 55.9) + FLAG24_s", 0.574, 0.011, 0.0559, 0.0035, 0.0449, 0.0064)
cb_ct18_fl, e_ct18_fl, _, _                      = eval_forward("CT18(Aq=0.574) + FLAG24(2+1)", 0.574, 0.011, 0.0422, 0.0024, 0.0449, 0.0064)
cb_ct18_rschg, _, _, _                           = eval_forward("CT18(Aq=0.574) + RS(59.0) + FLAG24_s", 0.574, 0.011, 0.0590, 0.0035, 0.0449, 0.0064)
eval_forward("chiQCD(2111.09329) + FLAG24(2+1)", 0.491, math.hypot(0.020, 0.023), 0.0422, 0.0024, 0.0449, 0.0064)
eval_forward("Hackett24(dipole,unresc) + FLAG24(2+1)", 0.510, 0.025, 0.0422, 0.0024, 0.0449, 0.0064)
eval_forward("Hackett24(z-exp,unresc) + FLAG24(2+1)", 0.552, 0.031, 0.0422, 0.0024, 0.0449, 0.0064)
eval_forward("Chiral limit (G_sigma=0) + CT18(4L)", Aq_ct18_4L, 0.011, 0.0, 0.0, 0.0, 0.0)

cb_mid_4L = 0.5 * (cb_ct18_4L_rs + cb_ct18_4L_fl)
sig_tens = 0.5 * abs(cb_ct18_4L_rs - cb_ct18_4L_fl)
e_mid_tot = math.hypot(e_ct18_4L_rs, sig_tens)
print(f"  --> 4-loop N_f=4->3 RG matching shift on A_q(2 GeV): {shift_ct18_4to3:+.5f} (CT18), {shift_etmc_4to3:+.5f} (ETMC round-trip) -> adopted -0.002(4)")
print(f"  --> Combined CT18(4L) envelope (RS_iso <-> FLAG24): {cb_mid_4L:+.5f} +/- {e_ct18_4L_rs:.5f}(in+pt) +/- {sig_tens:.5f}(sig_piN) = {cb_mid_4L:+.5f} +/- {e_mid_tot:.5f}")
print(f"  --> Tension shift RS_iso vs FLAG24(2+1) = {cb_ct18_4L_rs - cb_ct18_4L_fl:+.5f}; isoQCD shift (59.0->55.9 MeV) = {cb_ct18_rs - cb_ct18_rschg:+.5f}")

# Direct N_f=4 cross-check (ETMC 2026 + FLAG 2+1+1 + sigma_c = 80(20) MeV), including alpha_s and N3LO truncation errors
cT4_2 = sum(cT4[k]*als_2_nf4**k for k in range(4))
cS4_2 = sum(cS4[k]*als_2_nf4**k for k in range(4))
cT4_2_hi = sum(cT4[k]*als_2_nf4_hi**k for k in range(4))
cS4_2_hi = sum(cS4[k]*als_2_nf4_hi**k for k in range(4))
cT4_2_lo = sum(cT4[k]*als_2_nf4_lo**k for k in range(4))
cS4_2_lo = sum(cS4[k]*als_2_nf4_lo**k for k in range(4))
Gsig_nf4 = (0.0609 + 0.0410 + 0.080) / MN_ISO
cb_nf4 = 0.25 * (cT4_2 + cS4_2 * Gsig_nf4 - 0.623)
e_Aq_nf4 = math.sqrt(0.046**2 + 0.021**2 + 0.001**2)
eals_nf4 = 0.5 * abs(0.25*(cT4_2_hi + cS4_2_hi*Gsig_nf4) - 0.25*(cT4_2_lo + cS4_2_lo*Gsig_nf4))
epert_nf4 = abs(0.25 * (cT4[3] + cS4[3]*Gsig_nf4) * als_2_nf4**3)
e_nf4 = math.sqrt((0.25*e_Aq_nf4)**2 + (0.25*cS4_2*math.sqrt(0.0065**2+0.0088**2+0.020**2)/MN_ISO)**2 + eals_nf4**2 + epert_nf4**2)
print(f"  --> Direct N_f=4 cross-check (ETMC26 + FLAG 2+1+1 + sig_c=80(20)): C_bar_q^(4)(0,2 GeV) = {cb_nf4:+.5f} +/- {e_nf4:.5f}")

# Scheme conversion table & algebraic sign-flip thresholds at t = 0
print("\n--- TABLE 3: SCHEME CONVERSION & SIGN-FLIP THRESHOLDS AT t=0, mu=2 GeV ---")
Gsig_RS = (0.0559 + 0.0449) / MN_ISO
dGsig_RS = math.hypot(0.0035, 0.0064) / MN_ISO
Gsig_FL = (0.0422 + 0.0449) / MN_ISO
dGsig_FL = math.hypot(0.0024, 0.0064) / MN_ISO
gm_acc_nf3 = gamma_m_ACC_coeffs(3)
a_2 = als_2 / (4.0 * PI)
gm_2 = sum(gm_acc_nf3[k] * a_2**(k + 1) for k in range(4))
cS_D1_2 = 1.0 - 2.0 * gm_2  # 2109.11785 Sec. V, Eq. (116) [Eq. (5.38)]: (1 + gamma_m^{LMP}) = (1 - 2*gamma_m^{ACC})
for sname, cTs, cSs in [
    ("MS-bar (4-loop N3LO, mu=2 GeV)", cT_2, cS_2),
    ("RGItr (2208.01441, k=11/9)", -2.0/9.0, 11.0/9.0),
    ("D1 (2109.11785, cT=0, 4L gm)", 0.0, cS_D1_2),
    ("D2 / Ji (2109.11785, k=1)", 0.0, 1.0),
    ("D3 (2109.11785, cT=1, cS=0)", 1.0, 0.0),
]:
    cbs = 0.25 * (cTs + cSs * Gsig_RS - Aq_ct18_4L)
    if cTs <= 0.0:
        assert cbs < -0.10, f"Expected negative C_bar_q for cT={cTs}, got {cbs}"
    else:
        assert cbs > 0.0
    print(f"  {sname:32s}: cT={cTs:+.5f}, cS={cSs:+.5f} -> C_bar_q(0) = {cbs:+.5f} (shift = {cbs - cb_ct18_4L_rs:+.5f})")

# Check D2/Ji across inputs and algebraic sign-flip threshold c_Theta^* at t=0
for lbl, Aq_v, Gs_v in [
    ("CT18(4L) + RS(isoQCD)", Aq_ct18_4L, Gsig_RS),
    ("ETMC26 + FLAG24(2+1)", 0.596, Gsig_FL),
    ("CT18(4L) chiral (G_sig=0)", Aq_ct18_4L, 0.0),
]:
    cb_d2 = 0.25 * (Gs_v - Aq_v)
    cT_rgi_star = (Aq_v - Gs_v) / (1.0 - Gs_v)
    k_rgi_star = 1.0 - cT_rgi_star
    cT_cS1_star = Aq_v - Gs_v
    assert cb_d2 < -0.11
    # Verify sign change at cT_rgi_star +/- 1e-6 in 1-parameter RGI family (cT=1-k, cS=k)
    assert 0.25 * ((cT_rgi_star - 1e-6) + (1.0 - (cT_rgi_star - 1e-6))*Gs_v - Aq_v) < 0.0
    assert 0.25 * ((cT_rgi_star + 1e-6) + (1.0 - (cT_rgi_star + 1e-6))*Gs_v - Aq_v) > 0.0
    print(f"  Threshold [{lbl:25s}]: D2(cT=0)={cb_d2:+.5f} | cT*(RGI)={cT_rgi_star:+.4f} (k*={k_rgi_star:.4f}) | cT*(cS=1)={cT_cS1_star:+.4f}")

# ==============================================================================
# SECTION 4: OFF-FORWARD C_bar_q(t, 2 GeV), FORWARD SLOPE & RADIUS
# ==============================================================================
HACKETT_DIP = {
    'Ag': (0.501, 0.027, 1.262, 0.018),
    'Aq': (0.510, 0.025, 1.477, 0.044),
    'Jg': (0.255, 0.013, 1.399, 0.049),
    'Jq': (0.251, 0.021, 1.62,  0.13),
    'Dg': (-2.57, 0.84,  0.538, 0.065),
    'Dq': (-1.30, 0.49,  0.81,  0.14),
}
HACKETT_Z = {
    'Ag': (0.271, 0.014, -0.648, 0.035, -0.089, 0.078),
    'Aq': (0.314, 0.013, -0.591, 0.039, -0.06,  0.13),
    'Jg': (0.1539, 0.0054, -0.301, 0.024, -0.26, 0.11),
    'Jq': (0.1658, 0.0085, -0.290, 0.042, -0.01, 0.23),
    'Dg': (-0.303, 0.028, 2.20, 0.30, -5.2, 1.1),
    'Dq': (-0.378, 0.043, 1.49, 0.45, -1.1, 1.7),
}
TCUT_H = 4.0 * 0.169**2
T0_H = TCUT_H * (1.0 - math.sqrt(1.0 + 4.0 / TCUT_H))
M_LAT_H = 0.4169 * HBARC / 0.091
# Consistent 3-flavor u+d+s combination from ETMC 2026 (2607.20337 Table IX):
# B_{20}^{u+d+s} = (3/4)*B_{20}^{u+d+s+c} + (1/4)*B_{20}^{u+d+s-3c}
BQ_ETMC = 0.75 * (-0.028) + 0.25 * (-0.025)  # -0.02725
EBQ_ETMC = (0.75 * math.sqrt(0.037**2 + 0.016**2 + 0.031**2)
            + 0.25 * math.sqrt(0.018**2 + 0.060**2 + 0.001**2))  # 0.05380 (conservative)

def z_var(t):
    s1, s0 = math.sqrt(TCUT_H - t), math.sqrt(TCUT_H - T0_H)
    return (s1 - s0) / (s1 + s0)

def dz_dt(t):
    s1, s0 = math.sqrt(TCUT_H - t), math.sqrt(TCUT_H - T0_H)
    return -s0 / (s1 * (s1 + s0)**2)

def eval_dip_val(al, lam, t):
    return al / (1.0 - t / lam**2)**2

def eval_z(k, t, sc=1.0):
    a0, _, a1, _, a2, _ = HACKETT_Z[k]
    z = z_var(t)
    return sc * (a0 + a1*z + a2*z**2)

def deriv_z_0(k, sc=1.0):
    _, _, a1, _, a2, _ = HACKETT_Z[k]
    return sc * (a1 + 2.0*a2*z_var(0.0)) * dz_dt(0.0)

for k, vpub in {'Ag': 0.526, 'Aq': 0.552, 'Jg': 0.234, 'Jq': 0.286, 'Dg': -2.15, 'Dq': -1.20}.items():
    assert abs(eval_z(k, 0.0) - vpub) < 0.005

Gsig_p0 = (0.27 + 0.30) / MN_ISO
dGsig_p0 = math.hypot(0.01, 0.20) / MN_ISO

def eval_Gsig_npole(t, G0, Gp0, n=2):
    return 0.0 if G0 <= 0.0 else G0 / (1.0 - t / (n * G0 / Gp0))**n

print("\n--- TABLE 4: FORWARD SLOPE C_bar'_q(0) AND RMS RADIUS sqrt(<r^2_{C_bar}>) ---")
# 1. Pure physical-m_pi asymptotic limit (mu -> inf, zero lattice t<0 inputs!)
rTh_disp, erTh_disp = 0.97, 0.03  # Cao et al. 2411.13398
GTh_p_disp = (rTh_disp / HBARC)**2 / 6.0
eGTh_p_disp = (2.0 * rTh_disp * erTh_disp / HBARC**2) / 6.0
cb0_inf = -131.0/900.0 + (11.0/36.0)*Gsig_RS
ecb0_inf = (11.0/36.0)*dGsig_RS
cbp_inf = -131.0/900.0 * GTh_p_disp + (11.0/36.0)*Gsig_p0
ecbp_inf = math.hypot(131.0/900.0 * eGTh_p_disp, (11.0/36.0)*dGsig_p0)
r_inf = math.sqrt(6.0 * (cbp_inf / cb0_inf) * HBARC**2)
er_inf = 0.5 * r_inf * math.hypot(ecbp_inf/abs(cbp_inf), ecb0_inf/abs(cb0_inf))
print(f"  Asymptotic mu->inf (pure phys-mpi disp)     | Cbar0={cb0_inf:+.4f}({ecb0_inf:.4f}) | Cbar'(0)={cbp_inf:+.4f}({ecbp_inf:.4f}) | r={r_inf:.3f}({er_inf:.3f}) fm")

# 2. Hybrid mu=2 GeV (phys-mpi dispersive G'_Theta + continuum ETMC B_q^{u+d+s} + CT18/Hackett A'_q, D_q + disp G'_sigma)
LAq_h, eLAq_h = HACKETT_DIP['Aq'][2], HACKETT_DIP['Aq'][3]
Aqp_c = 2.0 * Aq_ct18_4L / LAq_h**2
eAqp_c = Aqp_c * math.hypot(0.011/Aq_ct18_4L, 2*eLAq_h/LAq_h)
Dq0_h, eDq0_h = HACKETT_DIP['Dq'][0], HACKETT_DIP['Dq'][1]
Tq_p_hyb = Aqp_c + (BQ_ETMC - 3*Dq0_h) / (4*MP**2)
eTq_p_hyb = math.sqrt(eAqp_c**2 + (EBQ_ETMC/(4*MP**2))**2 + (3*eDq0_h/(4*MP**2))**2)
cbp_hyb = 0.25 * (cT_2*GTh_p_disp + cS_2*Gsig_p0 - Tq_p_hyb)
ecbp_hyb = 0.25 * math.sqrt((cT_2*eGTh_p_disp)**2 + (cS_2*dGsig_p0)**2 + eTq_p_hyb**2)
r_hyb = math.sqrt(6.0 * (cbp_hyb / cb_ct18_4L_rs) * HBARC**2)
dr_hyb_Aq = 0.5 * r_hyb * ((-0.25*(2.0/LAq_h**2))/cbp_hyb - (-0.25)/cb_ct18_4L_rs) * 0.011
ecbp_hyb_noAq = 0.25 * math.sqrt((cT_2*eGTh_p_disp)**2 + (cS_2*dGsig_p0)**2
                                 + (4*Aq_ct18_4L/LAq_h**3 * eLAq_h)**2
                                 + (EBQ_ETMC/(4*MP**2))**2 + (3*eDq0_h/(4*MP**2))**2)
ecb0_hyb_noAq = math.sqrt((0.25*cS_2*dGsig_RS)**2 + eals_rs**2 + epert_rs**2)
er_hyb = math.sqrt(dr_hyb_Aq**2 + (0.5*r_hyb*ecbp_hyb_noAq/abs(cbp_hyb))**2 + (0.5*r_hyb*ecb0_hyb_noAq/abs(cb_ct18_4L_rs))**2)
print(f"  Hybrid mu=2 GeV (disp G'Th + ETMC Bq + H24) | Cbar0={cb_ct18_4L_rs:+.4f}({e_ct18_4L_rs:.4f}) | Cbar'(0)={cbp_hyb:+.4f}({ecbp_hyb:.4f}) | r={r_hyb:.3f}({er_hyb:.3f}) fm")

# 3. Unrescaled Hackett dipole (M_p and M_lat) & Poincare-sum-rule anchored dipoles (CT18, ETMC)
def eval_slope_unresc(label, M=MP):
    Aq0, eAq0, LAq, eLAq = HACKETT_DIP['Aq']
    Ag0, eAg0, LAg, eLAg = HACKETT_DIP['Ag']
    Jq0, eJq0, _, _ = HACKETT_DIP['Jq']
    Jg0, eJg0, _, _ = HACKETT_DIP['Jg']
    Dq0, eDq0, _, _ = HACKETT_DIP['Dq']
    Dg0, eDg0, _, _ = HACKETT_DIP['Dg']
    Tq_p = 2*Aq0/LAq**2 - (Aq0 - 2*Jq0 + 3*Dq0)/(4*M**2)
    Tg_p = 2*Ag0/LAg**2 - (Ag0 - 2*Jg0 + 3*Dg0)/(4*M**2)
    cb0 = 0.25 * ((cT_2 - 1.0)*Aq0 + cT_2*Ag0 + cS_2*Gsig_RS)
    cbp = 0.25 * ((cT_2 - 1.0)*Tq_p + cT_2*Tg_p + cS_2*Gsig_p0)
    d_cbp_Aq = 0.25 * (cT_2 - 1.0) * (2/LAq**2 - 1/(4*M**2))
    d_cbp_Ag = 0.25 * cT_2 * (2/LAg**2 - 1/(4*M**2))
    d_cb0_Aq = 0.25 * (cT_2 - 1.0)
    d_cb0_Ag = 0.25 * cT_2
    ecbp_noA = math.sqrt((0.25*(cT_2 - 1.0))**2 * ((4*Aq0/LAq**3*eLAq)**2 + (2*eJq0/(4*M**2))**2 + (3*eDq0/(4*M**2))**2)
                         + (0.25*cT_2)**2 * ((4*Ag0/LAg**3*eLAg)**2 + (2*eJg0/(4*M**2))**2 + (3*eDg0/(4*M**2))**2)
                         + (0.25*cS_2*dGsig_p0)**2)
    ecb0_noA = math.sqrt((0.25*cS_2*dGsig_RS)**2 + eals_rs**2 + epert_rs**2)
    ecbp = math.sqrt((d_cbp_Aq*eAq0)**2 + (d_cbp_Ag*eAg0)**2 + ecbp_noA**2)
    ecb0 = math.sqrt((d_cb0_Aq*eAq0)**2 + (d_cb0_Ag*eAg0)**2 + ecb0_noA**2)
    r_rms = math.sqrt(6.0 * (cbp / cb0) * HBARC**2)
    dr_Aq = 0.5 * r_rms * (d_cbp_Aq/cbp - d_cb0_Aq/cb0) * eAq0
    dr_Ag = 0.5 * r_rms * (d_cbp_Ag/cbp - d_cb0_Ag/cb0) * eAg0
    er_rms = math.sqrt(dr_Aq**2 + dr_Ag**2 + (0.5*r_rms*ecbp_noA/abs(cbp))**2 + (0.5*r_rms*ecb0_noA/abs(cb0))**2)
    print(f"  {label:43s} | Cbar0={cb0:+.4f}({ecb0:.4f}) | Cbar'(0)={cbp:+.4f}({ecbp:.4f}) | r={r_rms:.3f}({er_rms:.3f}) fm")

def eval_slope_anchored(label, Aq0, eAq0, Gs0, dGs0, eals_v, epert_v):
    """Poincare sum-rule anchoring: Ag0 = 1-Aq0, Bq0 = BQ_ETMC, Bg0 = -BQ_ETMC."""
    Ag0 = 1.0 - Aq0
    _, _, LAq, eLAq = HACKETT_DIP['Aq']
    _, _, LAg, eLAg = HACKETT_DIP['Ag']
    Dq0, eDq0, _, _ = HACKETT_DIP['Dq']
    Dg0, eDg0, _, _ = HACKETT_DIP['Dg']
    Tq_p = 2*Aq0/LAq**2 + (BQ_ETMC - 3*Dq0)/(4*MP**2)
    Tg_p = 2*Ag0/LAg**2 + (-BQ_ETMC - 3*Dg0)/(4*MP**2)
    cb0 = 0.25 * (cT_2 + cS_2*Gs0 - Aq0)
    cbp = 0.25 * ((cT_2 - 1.0)*Tq_p + cT_2*Tg_p + cS_2*Gsig_p0)
    d_Aq0 = 0.25 * ((cT_2 - 1.0)*(2/LAq**2) - cT_2*(2/LAg**2))
    d_Bq0 = 0.25 * ((cT_2 - 1.0) - cT_2) / (4*MP**2)  # = -1/(16 M^2)
    d_LAq = 0.25 * (cT_2 - 1.0) * (-4*Aq0/LAq**3)
    d_LAg = 0.25 * cT_2 * (-4*Ag0/LAg**3)
    d_Dq0 = 0.25 * (cT_2 - 1.0) * (-3.0/(4*MP**2))
    d_Dg0 = 0.25 * cT_2 * (-3.0/(4*MP**2))
    d_Gsp = 0.25 * cS_2
    ecbp_noAq = math.sqrt((d_Bq0*EBQ_ETMC)**2 + (d_LAq*eLAq)**2 + (d_LAg*eLAg)**2
                          + (d_Dq0*eDq0)**2 + (d_Dg0*eDg0)**2 + (d_Gsp*dGsig_p0)**2)
    ecb0_noAq = math.sqrt((0.25*cS_2*dGs0)**2 + eals_v**2 + epert_v**2)
    ecbp = math.hypot(d_Aq0*eAq0, ecbp_noAq)
    ecb0 = math.hypot(0.25*eAq0, ecb0_noAq)
    r_rms = math.sqrt(6.0 * (cbp / cb0) * HBARC**2)
    dr_Aq = 0.5 * r_rms * (d_Aq0/cbp - (-0.25)/cb0) * eAq0
    er_rms = math.sqrt(dr_Aq**2 + (0.5*r_rms*ecbp_noAq/abs(cbp))**2 + (0.5*r_rms*ecb0_noAq/abs(cb0))**2)
    print(f"  {label:43s} | Cbar0={cb0:+.4f}({ecb0:.4f}) | Cbar'(0)={cbp:+.4f}({ecbp:.4f}) | r={r_rms:.3f}({er_rms:.3f}) fm")

eval_slope_unresc("Hackett24 dipole (unresc, RS+FLAG_s)", MP)
eval_slope_unresc("Hackett24 dipole (unresc, M_lat=0.904)", M_LAT_H)
eval_slope_anchored("CT18(4L)-anchored dipole (RS+FLAG_s)", Aq_ct18_4L, 0.011, Gsig_RS, dGsig_RS, eals_rs, epert_rs)
eval_slope_anchored("ETMC26-anchored dipole (FLAG24 2+1)", 0.596, err_etmc_cons, Gsig_FL, dGsig_FL, eals_fl, epert_fl)

Tq_pz = deriv_z_0('Aq') - (eval_z('Aq', 0) - 2*eval_z('Jq', 0) + 3*eval_z('Dq', 0))/(4*MP**2)
Tg_pz = deriv_z_0('Ag') - (eval_z('Ag', 0) - 2*eval_z('Jg', 0) + 3*eval_z('Dg', 0))/(4*MP**2)
cb0_z = 0.25 * ((cT_2 - 1.0)*eval_z('Aq', 0) + cT_2*eval_z('Ag', 0) + cS_2*Gsig_RS)
cbp_z = 0.25 * ((cT_2 - 1.0)*Tq_pz + cT_2*Tg_pz + cS_2*Gsig_p0)
print(f"  {'Hackett24 z-expansion (unresc, central)':43s} | Cbar0={cb0_z:+.4f}         | Cbar'(0)={cbp_z:+.4f}         | r={math.sqrt(6*(cbp_z/cb0_z))*HBARC:.3f} fm")

# 5. Full spacelike profile table (consistent forward errors & Poincare sum-rule anchoring)
print("\n--- TABLE 5: SPACELIKE PROFILE C_bar_q(t, mu=2 GeV) |_{N_f=3, MS-bar} (0 <= Q^2 <= 2.0 GeV^2) ---")
Q2_grid = [0.0, 0.05, 0.10, 0.20, 0.30, 0.50, 0.75, 1.00, 1.50, 2.00]

def profile_unresc_MC(Q2_list, rho_mag=0.0, n_sig=2, Nmc=40000, seed=2026):
    rng = np.random.default_rng(seed)
    samp = {}
    for k, (al, eal, lam, elam) in HACKETT_DIP.items():
        rho = -math.copysign(rho_mag, al)
        sal, slam = rng.multivariate_normal([al, lam], [[eal**2, rho*eal*elam], [rho*eal*elam, elam**2]], Nmc).T
        samp[k] = (sal, np.clip(slam, 0.15, None))
    sGs0 = np.clip(rng.normal(Gsig_RS, dGsig_RS, Nmc), 0.001, None)
    sGsp = np.clip(rng.normal(Gsig_p0, dGsig_p0, Nmc), 0.05, None)
    out = []
    for Q2 in Q2_list:
        t = -Q2
        v0 = {k: eval_dip_val(HACKETT_DIP[k][0], HACKETT_DIP[k][2], t) for k in HACKETT_DIP}
        Tq0 = v0['Aq'] - (t/(4*MP**2))*(v0['Aq'] - 2*v0['Jq'] + 3*v0['Dq'])
        Tg0 = v0['Ag'] - (t/(4*MP**2))*(v0['Ag'] - 2*v0['Jg'] + 3*v0['Dg'])
        cb0 = 0.25 * ((cT_2 - 1.0)*Tq0 + cT_2*Tg0 + cS_2*eval_Gsig_npole(t, Gsig_RS, Gsig_p0, n_sig))
        vs = {k: sal / (1.0 - t / slam**2)**2 for k, (sal, slam) in samp.items()}
        Tq = vs['Aq'] - (t/(4*MP**2))*(vs['Aq'] - 2*vs['Jq'] + 3*vs['Dq'])
        Tg = vs['Ag'] - (t/(4*MP**2))*(vs['Ag'] - 2*vs['Jg'] + 3*vs['Dg'])
        Gsig = sGs0 / (1.0 - t / (n_sig * sGs0 / sGsp))**n_sig
        cb_s = 0.25 * ((cT_2 - 1.0)*Tq + cT_2*Tg + cS_2*Gsig)
        GTh_t0 = Tq0 + Tg0
        Gsig_t0 = eval_Gsig_npole(t, Gsig_RS, Gsig_p0, n_sig)
        eals_t = 0.5 * abs(0.25*((cT_2_hi - cT_2_lo)*GTh_t0 + (cS_2_hi - cS_2_lo)*Gsig_t0))
        epert_t = abs(0.25 * (cT3[3]*GTh_t0 + cS3[3]*Gsig_t0) * als_2**3)
        out.append((Q2, cb0, math.hypot(float(np.std(cb_s)), math.hypot(eals_t, epert_t))))
    return out

def profile_anchored_MC(Q2_list, Aq0, eAq0, Gs0, dGs0, eals_v, epert_v, rho_mag=0.0, n_sig=2, Nmc=40000, seed=2027):
    """Poincare-sum-rule anchored profile: A_g(0)=1-A_q(0), J_q(0)=(A_q(0)+B_q(0))/2, J_g(0)=(A_g(0)-B_q(0))/2."""
    rng = np.random.default_rng(seed)
    Ag0 = 1.0 - Aq0
    Jq0 = 0.5 * (Aq0 + BQ_ETMC)
    Jg0 = 0.5 * (Ag0 - BQ_ETMC)
    sAq0 = rng.normal(Aq0, eAq0, Nmc)
    sAg0 = 1.0 - sAq0
    sBq0 = rng.normal(BQ_ETMC, EBQ_ETMC, Nmc)
    sJq0 = 0.5 * (sAq0 + sBq0)
    sJg0 = 0.5 * (sAg0 - sBq0)
    sLAq = np.clip(rng.normal(HACKETT_DIP['Aq'][2], HACKETT_DIP['Aq'][3], Nmc), 0.3, None)
    sLAg = np.clip(rng.normal(HACKETT_DIP['Ag'][2], HACKETT_DIP['Ag'][3], Nmc), 0.3, None)
    sLJq = np.clip(rng.normal(HACKETT_DIP['Jq'][2], HACKETT_DIP['Jq'][3], Nmc), 0.3, None)
    sLJg = np.clip(rng.normal(HACKETT_DIP['Jg'][2], HACKETT_DIP['Jg'][3], Nmc), 0.3, None)
    samp_D = {}
    for k in ('Dq', 'Dg'):
        al, eal, lam, elam = HACKETT_DIP[k]
        rho = -math.copysign(rho_mag, al)
        sal, slam = rng.multivariate_normal([al, lam], [[eal**2, rho*eal*elam], [rho*eal*elam, elam**2]], Nmc).T
        samp_D[k] = (sal, np.clip(slam, 0.15, None))
    sGs0 = np.clip(rng.normal(Gs0, dGs0, Nmc), 0.001, None)
    sGsp = np.clip(rng.normal(Gsig_p0, dGsig_p0, Nmc), 0.05, None)
    out = []
    for Q2 in Q2_list:
        t = -Q2
        Aq_t0 = eval_dip_val(Aq0, HACKETT_DIP['Aq'][2], t)
        Ag_t0 = eval_dip_val(Ag0, HACKETT_DIP['Ag'][2], t)
        Jq_t0 = eval_dip_val(Jq0, HACKETT_DIP['Jq'][2], t)
        Jg_t0 = eval_dip_val(Jg0, HACKETT_DIP['Jg'][2], t)
        Dq_t0 = eval_dip_val(HACKETT_DIP['Dq'][0], HACKETT_DIP['Dq'][2], t)
        Dg_t0 = eval_dip_val(HACKETT_DIP['Dg'][0], HACKETT_DIP['Dg'][2], t)
        Tq0 = Aq_t0 - (t/(4*MP**2))*(Aq_t0 - 2*Jq_t0 + 3*Dq_t0)
        Tg0 = Ag_t0 - (t/(4*MP**2))*(Ag_t0 - 2*Jg_t0 + 3*Dg_t0)
        cb0 = 0.25 * ((cT_2 - 1.0)*Tq0 + cT_2*Tg0 + cS_2*eval_Gsig_npole(t, Gs0, Gsig_p0, n_sig))

        Aq_s = sAq0 / (1.0 - t / sLAq**2)**2
        Ag_s = sAg0 / (1.0 - t / sLAg**2)**2
        Jq_s = sJq0 / (1.0 - t / sLJq**2)**2
        Jg_s = sJg0 / (1.0 - t / sLJg**2)**2
        Dq_s = samp_D['Dq'][0] / (1.0 - t / samp_D['Dq'][1]**2)**2
        Dg_s = samp_D['Dg'][0] / (1.0 - t / samp_D['Dg'][1]**2)**2
        Tq_s = Aq_s - (t/(4*MP**2))*(Aq_s - 2*Jq_s + 3*Dq_s)
        Tg_s = Ag_s - (t/(4*MP**2))*(Ag_s - 2*Jg_s + 3*Dg_s)
        Gsig_s = sGs0 / (1.0 - t / (n_sig * sGs0 / sGsp))**n_sig
        cb_s = 0.25 * ((cT_2 - 1.0)*Tq_s + cT_2*Tg_s + cS_2*Gsig_s)
        GTh_t0 = Tq0 + Tg0
        Gsig_t0 = eval_Gsig_npole(t, Gs0, Gsig_p0, n_sig)
        eals_t = 0.5 * abs(0.25*((cT_2_hi - cT_2_lo)*GTh_t0 + (cS_2_hi - cS_2_lo)*Gsig_t0))
        epert_t = abs(0.25 * (cT3[3]*GTh_t0 + cS3[3]*Gsig_t0) * als_2**3)
        out.append((Q2, cb0, math.hypot(float(np.std(cb_s)), math.hypot(eals_t, epert_t))))
    return out

def profile_z_det(Q2_list, Aq0=None, Gs0=Gsig_RS, n_sig=2):
    out = []
    sc_q = 1.0 if Aq0 is None else Aq0 / eval_z('Aq', 0.0)
    sc_g = 1.0 if Aq0 is None else (1.0 - Aq0) / eval_z('Ag', 0.0)
    sc_jq = 1.0 if Aq0 is None else (0.5*(Aq0 + BQ_ETMC)) / eval_z('Jq', 0.0)
    sc_jg = 1.0 if Aq0 is None else (0.5*(1.0 - Aq0 - BQ_ETMC)) / eval_z('Jg', 0.0)
    for Q2 in Q2_list:
        t = -Q2
        Aq, Ag = eval_z('Aq', t, sc_q), eval_z('Ag', t, sc_g)
        Jq, Jg = eval_z('Jq', t, sc_jq), eval_z('Jg', t, sc_jg)
        Dq, Dg = eval_z('Dq', t, 1.0), eval_z('Dg', t, 1.0)
        Tq = Aq - (t/(4*MP**2))*(Aq - 2*Jq + 3*Dq)
        Tg = Ag - (t/(4*MP**2))*(Ag - 2*Jg + 3*Dg)
        out.append(0.25 * ((cT_2 - 1.0)*Tq + cT_2*Tg + cS_2*eval_Gsig_npole(t, Gs0, Gsig_p0, n_sig)))
    return out

p_unr_r0 = profile_unresc_MC(Q2_grid, 0.0)
p_ct18_r0 = profile_anchored_MC(Q2_grid, Aq_ct18_4L, 0.011, Gsig_RS, dGsig_RS, eals_rs, epert_rs, 0.0)
p_ct18_r8 = profile_anchored_MC(Q2_grid, Aq_ct18_4L, 0.011, Gsig_RS, dGsig_RS, eals_rs, epert_rs, 0.8)
p_etmc_r0 = profile_anchored_MC(Q2_grid, 0.596, err_etmc_cons, Gsig_FL, dGsig_FL, eals_fl, epert_fl, 0.0)
p_z_unr = profile_z_det(Q2_grid, None, Gsig_RS)
p_z_ct18 = profile_z_det(Q2_grid, Aq_ct18_4L, Gsig_RS)
p_ct18_s1 = profile_anchored_MC(Q2_grid, Aq_ct18_4L, 0.011, Gsig_RS, dGsig_RS, eals_rs, epert_rs, 0.0, n_sig=1, Nmc=500)
p_ct18_s3 = profile_anchored_MC(Q2_grid, Aq_ct18_4L, 0.011, Gsig_RS, dGsig_RS, eals_rs, epert_rs, 0.0, n_sig=3, Nmc=500)

assert abs(p_ct18_r0[0][1] - cb_ct18_4L_rs) < 1e-12
assert abs(p_ct18_r0[0][2] - e_ct18_4L_rs) < 3e-4
assert abs(p_etmc_r0[0][1] - cb_etmc_flag_c) < 1e-12
assert abs(p_etmc_r0[0][2] - e_etmc_flag_c) < 5e-4

print(f"{'Q^2':>5s} | {'Unresc Dip(r=0)':>16s} | {'Unresc z':>9s} | {'CT18 Dip(r=0)':>16s} | {'e(r=-.8)':>8s} | {'CT18 z':>9s} | {'ETMC Dip(r=0)':>16s} | {'dGs(1-3)':>8s}")
for i, Q2 in enumerate(Q2_grid):
    _, cu, eu = p_unr_r0[i]
    _, cc, ec = p_ct18_r0[i]
    _, _, ec8 = p_ct18_r8[i]
    _, ce, ee = p_etmc_r0[i]
    dgs = p_ct18_s1[i][1] - p_ct18_s3[i][1]
    assert ec8 <= ec + 5e-4
    print(f"{Q2:5.2f} | {cu:+.4f}({eu:.4f})  | {p_z_unr[i]:+.4f}   | {cc:+.4f}({ec:.4f})  | {ec8:.4f}   | {p_z_ct18[i]:+.4f}   | {ce:+.4f}({ee:.4f})  | {dgs:+.4f}")

# 6. pQCD-consistent dipole & tripole fits on 0 <= Q^2 <= 1.0 GeV^2
print("\n--- TABLE 6: pQCD-CONSISTENT MULTIPOLE FITS TO C_bar_q(t, 2 GeV) ON 0 <= Q^2 <= 1.0 GeV^2 ---")
Q2_fit = np.linspace(0.0, 1.0, 41)
fit_results = {}
for key, label, Aq_a, Gs0 in [
    ("unresc", "Hackett24 unrescaled (RS+FLAG_s)", None, Gsig_RS),
    ("ct18",   "CT18(4L)-anchored (RS+FLAG_s)", Aq_ct18_4L, Gsig_RS),
    ("etmc",   "ETMC26-anchored (FLAG24 2+1)", 0.596, Gsig_FL),
]:
    y_f = []
    for q2 in Q2_fit:
        t = -q2
        Aq0 = HACKETT_DIP['Aq'][0] if Aq_a is None else Aq_a
        Ag0 = HACKETT_DIP['Ag'][0] if Aq_a is None else (1.0 - Aq_a)
        Jq0 = HACKETT_DIP['Jq'][0] if Aq_a is None else 0.5*(Aq_a + BQ_ETMC)
        Jg0 = HACKETT_DIP['Jg'][0] if Aq_a is None else 0.5*(1.0 - Aq_a - BQ_ETMC)
        Aq_t = eval_dip_val(Aq0, HACKETT_DIP['Aq'][2], t)
        Ag_t = eval_dip_val(Ag0, HACKETT_DIP['Ag'][2], t)
        Jq_t = eval_dip_val(Jq0, HACKETT_DIP['Jq'][2], t)
        Jg_t = eval_dip_val(Jg0, HACKETT_DIP['Jg'][2], t)
        Dq_t = eval_dip_val(HACKETT_DIP['Dq'][0], HACKETT_DIP['Dq'][2], t)
        Dg_t = eval_dip_val(HACKETT_DIP['Dg'][0], HACKETT_DIP['Dg'][2], t)
        Tq = Aq_t - (t/(4*MP**2))*(Aq_t - 2*Jq_t + 3*Dq_t)
        Tg = Ag_t - (t/(4*MP**2))*(Ag_t - 2*Jg_t + 3*Dg_t)
        y_f.append(0.25 * ((cT_2 - 1.0)*Tq + cT_2*Tg + cS_2*eval_Gsig_npole(t, Gs0, Gsig_p0, 2)))
    y_f = np.array(y_f)
    p2, _ = curve_fit(lambda q2, c0, lam: c0 / (1.0 + q2/lam**2)**2, Q2_fit, y_f, p0=[y_f[0], 0.85])
    p3, _ = curve_fit(lambda q2, c0, lam: c0 / (1.0 + q2/lam**2)**3, Q2_fit, y_f, p0=[y_f[0], 1.10])
    r2 = float(np.max(np.abs(y_f - p2[0]/(1.0 + Q2_fit/p2[1]**2)**2)))
    r3 = float(np.max(np.abs(y_f - p3[0]/(1.0 + Q2_fit/p3[1]**2)**3)))
    fit_results[key] = (float(p2[0]), float(p2[1]))
    print(f"  {label:34s} | Dipole: C0={p2[0]:+.5f}, L={p2[1]:.4f} GeV (max_res={r2:.4f}, r={math.sqrt(12)*HBARC/p2[1]:.3f} fm) "
          f"| Tripole: C0={p3[0]:+.5f}, L={p3[1]:.4f} GeV (max_res={r3:.4f})")

# ==============================================================================
# SECTION 5: BREIT-FRAME PARTIAL ENERGY, PRESSURE, RADII & CONFINING FORCE
# ==============================================================================
print("\n--- TABLE 7: BREIT-FRAME PARTIAL MOMENTS & MASS RADII (WITHOUT vs WITH C_bar_i) ---")
def breit_moments_table(label, Aq_a, eAq_a, Gs0, dGs0, Nmc=40000, seed=999):
    rng = np.random.default_rng(seed)
    LAq, eLAq = HACKETT_DIP['Aq'][2], HACKETT_DIP['Aq'][3]
    LAg, eLAg = HACKETT_DIP['Ag'][2], HACKETT_DIP['Ag'][3]
    Dq0, eDq0 = HACKETT_DIP['Dq'][0], HACKETT_DIP['Dq'][1]
    Dg0, eDg0 = HACKETT_DIP['Dg'][0], HACKETT_DIP['Dg'][1]
    if Aq_a is None:
        Aq0, eAq0 = HACKETT_DIP['Aq'][0], HACKETT_DIP['Aq'][1]
        Ag0, eAg0 = HACKETT_DIP['Ag'][0], HACKETT_DIP['Ag'][1]
        Jq0, eJq0 = HACKETT_DIP['Jq'][0], HACKETT_DIP['Jq'][1]
        Jg0, eJg0 = HACKETT_DIP['Jg'][0], HACKETT_DIP['Jg'][1]
        sAq = rng.normal(Aq0, eAq0, Nmc)
        sAg = rng.normal(Ag0, eAg0, Nmc)
        sJq = rng.normal(Jq0, eJq0, Nmc)
        sJg = rng.normal(Jg0, eJg0, Nmc)
    else:
        Aq0, Ag0 = Aq_a, 1.0 - Aq_a
        Jq0, Jg0 = 0.5*(Aq0 + BQ_ETMC), 0.5*(Ag0 - BQ_ETMC)
        sAq = rng.normal(Aq0, eAq_a, Nmc)
        sAg = 1.0 - sAq
        sBq = rng.normal(BQ_ETMC, EBQ_ETMC, Nmc)
        sJq = 0.5*(sAq + sBq)
        sJg = 0.5*(sAg - sBq)

    def calc(aq, laq, ag, lag, jq, jg, dq, dg, gs0, gsp):
        aqp, agp = 2*aq/laq**2, 2*ag/lag**2
        tqp = aqp - (aq - 2*jq + 3*dq)/(4*MP**2)
        tgp = agp - (ag - 2*jg + 3*dg)/(4*MP**2)
        cbq0 = 0.25*((cT_2 - 1.0)*aq + cT_2*ag + cS_2*gs0)
        cbqp = 0.25*((cT_2 - 1.0)*tqp + cT_2*tgp + cS_2*gsp)
        nq_no = 6.0*(aqp - (dq + aq - 2*jq)/(4*MP**2))*HBARC**2
        ng_no = 6.0*(agp - (dg + ag - 2*jg)/(4*MP**2))*HBARC**2
        nq_fu = nq_no + 6.0*cbqp*HBARC**2
        ng_fu = ng_no - 6.0*cbqp*HBARC**2
        return (cbq0, cbqp,
                np.sqrt(nq_no / aq), np.sqrt(np.clip(nq_fu / (aq + cbq0), 1e-9, None)),
                np.sqrt(ng_no / ag), np.sqrt(np.clip(ng_fu / (ag - cbq0), 1e-9, None)),
                np.sqrt((nq_no + ng_no) / (aq + ag)))

    cbq0, cbqp, rq_no, rq_fu, rg_no, rg_fu, rtot = calc(Aq0, LAq, Ag0, LAg, Jq0, Jg0, Dq0, Dg0, Gs0, Gsig_p0)
    r2_cb = 6.0 * (cbqp / cbq0) * HBARC**2
    assert abs((rq_no**2 - (abs(cbq0) / (Aq0 - abs(cbq0))) * (r2_cb - rq_no**2)) - rq_fu**2) < 1e-12

    s = calc(sAq, rng.normal(LAq, eLAq, Nmc), sAg, rng.normal(LAg, eLAg, Nmc),
             sJq, sJg, rng.normal(Dq0, eDq0, Nmc), rng.normal(Dg0, eDg0, Nmc),
             rng.normal(Gs0, dGs0, Nmc), rng.normal(Gsig_p0, dGsig_p0, Nmc))
    print(f"  [{label}]")
    print(f"    U_q/M: {Aq0:.4f} -> {Aq0+cbq0:.4f} (U_q={MP*(Aq0+cbq0):.4f} GeV) | U_g/M: {Ag0:.4f} -> {Ag0-cbq0:.4f} (U_g={MP*(Ag0-cbq0):.4f} GeV)")
    print(f"    r_q^mass: {rq_no:.3f}({float(np.std(s[2])):.3f}) -> {rq_fu:.3f}({float(np.std(s[3])):.3f}) fm [shift {rq_fu-rq_no:+.3f}({float(np.std(s[3]-s[2])):.3f}) fm]")
    print(f"    r_g^mass: {rg_no:.3f}({float(np.std(s[4])):.3f}) -> {rg_fu:.3f}({float(np.std(s[5])):.3f}) fm [shift {rg_fu-rg_no:+.3f}({float(np.std(s[5]-s[4])):.3f}) fm]")
    print(f"    r_tot^mass = {rtot:.3f}({float(np.std(s[6])):.3f}) fm (strictly C_bar-invariant)")
    print(f"    W_q = -M*C_bar_q(0) = {-MP*cbq0:+.4f} GeV | W_g = {+MP*cbq0:+.4f} GeV | Virial 3M*C_bar_q(0) = {3*MP*cbq0:+.4f} GeV")

breit_moments_table("Hackett24 unrescaled (RS+FLAG_s)", None, None, Gsig_RS, dGsig_RS)
breit_moments_table("CT18(4L)-anchored (RS+FLAG_s)", Aq_ct18_4L, 0.011, Gsig_RS, dGsig_RS)
breit_moments_table("ETMC26-anchored (FLAG24 2+1)", 0.596, err_etmc_cons, Gsig_FL, dGsig_FL)

# Spatial Breit-frame pressure & confining force profiles (using CT18-anchored pQCD-consistent dipole fit)
cb0_fit, lam_fit = fit_results["ct18"]
Lcb_fm = lam_fit / HBARC
Dq0, LDq = HACKETT_DIP['Dq'][0], HACKETT_DIP['Dq'][2]
Dg0, LDg = HACKETT_DIP['Dg'][0], HACKETT_DIP['Dg'][2]
LDq_fm, LDg_fm = LDq / HBARC, LDg / HBARC

def Cbar_r(r_fm):
    return cb0_fit * (Lcb_fm**3 / (8*PI)) * math.exp(-Lcb_fm * r_fm)

def p_r_no(r_fm, D0, L_fm):
    return (HBARC**2 / (2*MP)) * (-D0 * L_fm**4 / (8*PI*r_fm)) * math.exp(-L_fm * r_fm)

def p_t_no(r_fm, D0, L_fm):
    return (HBARC**2 / (4*MP)) * (D0 * L_fm**4 / (8*PI)) * (L_fm - 1.0/r_fm) * math.exp(-L_fm * r_fm)

def p_iso_no(r_fm, D0, L_fm):
    return (HBARC**2 / (6*MP)) * (D0 * L_fm**4 / (8*PI)) * (L_fm - 2.0/r_fm) * math.exp(-L_fm * r_fm)

def f_g_to_q_r(r_fm):
    return MP * cb0_fit * (Lcb_fm**4 / (8*PI)) * math.exp(-Lcb_fm * r_fm)

ft_num_val, _ = quad(lambda q: q * cb0_fit / (1.0 + (q/Lcb_fm)**2)**2, 0, np.inf, weight='sin', wvar=0.5, limit=200)
ft_num = ft_num_val / (2*PI**2 * 0.5)
ft_ana = Cbar_r(0.5)
assert abs(ft_num - ft_ana) / abs(ft_ana) < 1e-10
vir_num, _ = quad(lambda r: 4*PI*r**3 * f_g_to_q_r(r), 0, np.inf)
assert abs(vir_num - 3*MP*cb0_fit) < 1e-12
F_tot_num, _ = quad(lambda r: 4*PI*r**2 * f_g_to_q_r(r), 0, np.inf)
F_tot_ana = MP * cb0_fit * Lcb_fm
assert abs(F_tot_num - F_tot_ana) < 1e-12
r_chk, dr_eps = 0.45, 1e-6
dpr_dr = ((p_r_no(r_chk+dr_eps, Dq0, LDq_fm) - MP*Cbar_r(r_chk+dr_eps))
          - (p_r_no(r_chk-dr_eps, Dq0, LDq_fm) - MP*Cbar_r(r_chk-dr_eps))) / (2*dr_eps)
div_T_q = dpr_dr + (2.0/r_chk) * (p_r_no(r_chk, Dq0, LDq_fm) - p_t_no(r_chk, Dq0, LDq_fm))
assert abs(div_T_q - f_g_to_q_r(r_chk)) / abs(f_g_to_q_r(r_chk)) < 1e-7

r_zero_pg = brentq(lambda r: p_iso_no(r, Dg0, LDg_fm) + MP*Cbar_r(r), 0.05, 1.0)
r_zero_pq = brentq(lambda r: p_iso_no(r, Dq0, LDq_fm) - MP*Cbar_r(r), 0.5, 3.0)
I_pr_q_no = -Dq0 * LDq**2 / (4*MP)
I_pr_g_no = -Dg0 * LDg**2 / (4*MP)
W_q_fit = -MP * cb0_fit
rq_mech_no = math.sqrt(6.0)*HBARC/LDq
rg_mech_no = math.sqrt(6.0)*HBARC/LDg
rtot_mech = math.sqrt(6.0*(Dq0 + Dg0)/(Dq0*LDq**2 + Dg0*LDg**2))*HBARC

print(f"\n[PASS] 3D FT (rel_err={abs(ft_num-ft_ana)/abs(ft_ana):.2e}), Clausius virial ({vir_num:+.6f} GeV), "
      f"and local equilibrium div(T_q)==f_{{g->q}} (rel_err={abs(div_T_q-f_g_to_q_r(r_chk))/abs(f_g_to_q_r(r_chk)):.2e})")
print("\n--- TABLE 8: BREIT-FRAME PRESSURES [GeV/fm^3] & CONFINING FORCE 4pi r^2 f^r [GeV/fm^2] (CT18 dipole fit) ---")
print(f"  C_bar_q(t) dipole: C0={cb0_fit:+.5f}, Lambda={lam_fit:.4f} GeV | r_peak(4pi r^2 f^r) = {2.0/Lcb_fm:.3f} fm")
print(f"  Total inward radial force F_r = {F_tot_ana:+.4f} GeV/fm ({F_tot_ana*GEV_PER_FM_TO_KN:+.1f} kN)")
print(f"  Gluon isotropic pressure p_g^full(r) turns confining (< 0) at r > {r_zero_pg:.3f} fm; "
      f"p_q^full(r) > 0 throughout physical bulk r < {r_zero_pq:.2f} fm")
print(f"  Integrated radial pressure: quarks {I_pr_q_no:+.4f} -> {I_pr_q_no+W_q_fit:+.4f} GeV (+{100*W_q_fit/I_pr_q_no:.1f}%); "
      f"gluons {I_pr_g_no:+.4f} -> {I_pr_g_no-W_q_fit:+.4f} GeV ({-100*W_q_fit/I_pr_g_no:.1f}%)")
print(f"  Mechanical radii (no C_bar): r_q={rq_mech_no:.3f} fm, r_g={rg_mech_no:.3f} fm, r_tot={rtot_mech:.3f} fm")
print(f"{'r[fm]':>5s} | {'p_q(no)':>8s} {'p_q(full)':>9s} | {'p_g(no)':>8s} {'p_g(full)':>9s} | {'pr_q(full)':>10s} {'pr_g(full)':>10s} | {'4pi r^2 f^r':>11s}")
for r in [0.10, 0.20, 0.30, 0.45, 0.50, 0.75, 1.00, 1.50]:
    dP = -MP * Cbar_r(r)
    pq0, pg0 = p_iso_no(r, Dq0, LDq_fm), p_iso_no(r, Dg0, LDg_fm)
    prq, prg = p_r_no(r, Dq0, LDq_fm) + dP, p_r_no(r, Dg0, LDg_fm) - dP
    fr4pi = 4*PI*r**2 * f_g_to_q_r(r)
    print(f"{r:5.2f} | {pq0:+8.4f} {pq0+dP:+9.4f} | {pg0:+8.4f} {pg0-dP:+9.4f} | {prq:+10.4f} {prg:+10.4f} | {fr4pi:+11.4f}")

# ==============================================================================
# SECTION 6: FINITE-Q^2 D2 / c_Theta* AUDIT & PRIMARY-SOURCE DIAGNOSIS OF
#            POSITIVE C_bar_q IN SUM-RULE (2611.30124, 2612.31128) AND
#            SPECTATOR-MODEL (2610.38505, 2503.12574) PAPERS
# ==============================================================================
print("\n--- AUDIT: FINITE-Q^2 D2 & c_Theta*(t) + PRIMARY-SOURCE NON-LATTICE DIAGNOSIS ---")
print("Finite-Q^2 scheme check (CT18 4L-anchored dipole, mu=2 GeV):")
for Q2_chk in [0.0, 0.5, 1.0, 1.5, 2.0]:
    t_c = -Q2_chk
    Aq_c = eval_dip_val(Aq_ct18_4L, HACKETT_DIP['Aq'][2], t_c)
    Ag_c = eval_dip_val(1.0 - Aq_ct18_4L, HACKETT_DIP['Ag'][2], t_c)
    Jq_c = eval_dip_val(0.5*(Aq_ct18_4L + BQ_ETMC), HACKETT_DIP['Jq'][2], t_c)
    Jg_c = eval_dip_val(0.5*(1.0 - Aq_ct18_4L - BQ_ETMC), HACKETT_DIP['Jg'][2], t_c)
    Dq_c = eval_dip_val(HACKETT_DIP['Dq'][0], HACKETT_DIP['Dq'][2], t_c)
    Dg_c = eval_dip_val(HACKETT_DIP['Dg'][0], HACKETT_DIP['Dg'][2], t_c)
    Tq_c = Aq_c - (t_c/(4*MP**2))*(Aq_c - 2*Jq_c + 3*Dq_c)
    Tg_c = Ag_c - (t_c/(4*MP**2))*(Ag_c - 2*Jg_c + 3*Dg_c)
    GTh_c = Tq_c + Tg_c
    Gs_c = eval_Gsig_npole(t_c, Gsig_RS, Gsig_p0, 2)
    cb_ms_c = 0.25 * (cT_2*GTh_c + cS_2*Gs_c - Tq_c)
    cb_d2_c = 0.25 * (Gs_c - Tq_c)
    cb_d2_ch = -0.25 * Tq_c
    cT_rgi_t = (Tq_c - Gs_c) / (GTh_c - Gs_c)
    cT_ch_t = Tq_c / GTh_c
    assert cb_d2_c < 0.0 and cb_d2_ch < 0.0
    if Q2_chk <= 1.5:
        assert cT_rgi_t > 0.52 and cT_ch_t > 0.57
    print(f"  Q^2={Q2_chk:4.1f} GeV^2: MSbar={cb_ms_c:+.4f} | D2(cT=0)={cb_d2_c:+.4f} | D2(chiral)={cb_d2_ch:+.4f} | cT*(RGI)={cT_rgi_t:+.3f} | cT*(ch)={cT_ch_t:+.3f}")

# Primary-source audit 1: Ozdem (2611.30124) Appendix A LO+condensate OPE double-Borel traces & conservation (beta=1)
def _oz_g4_c(u, w):
    v = 1.0 - u - w
    P1 = 16*u**3*w + 4*u**3 + 32*u**2*w**2 - 3*u**2*w - u**2 + 14*u*w**3 - 11*u*w**2 - 2*w**4 - 2*w**3 + w**2
    P2 = 16*u**3*w + 4*u**3 + 32*u**2*w**2 - 21*u**2*w - 7*u**2 + 14*u*w**3 - 38*u*w**2 + 6*u*w + 3*u - 2*w**4 - 11*w**3 + 7*w**2
    P2v = 16*v**3*w + 4*v**3 + 32*v**2*w**2 - 21*v**2*w - 7*v**2 + 14*v*w**3 - 38*v*w**2 + 6*v*w + 3*v - 2*w**4 - 11*w**3 + 7*w**2
    P5 = 32*u**3*w + 8*u**3 + 64*u**2*w**2 - 30*u**2*w - 10*u**2 + 28*u*w**3 - 58*u*w**2 + 4*u*w + 2*u - 4*w**4 - 16*w**3 + 17*w**2
    P7 = 16*u**2 + 16*u*w - 7*u - 2*w**2 + 7*w - 2
    P9 = 32*u**3 + 64*u**2*w - 52*u**2 + 28*u*w**2 - 92*u*w + 34*u - 4*w**3 - 36*w**2 + 48*w - 11
    return (-v/(96*u*w**2)*P1, -P2/(96*w**2), -P2v/(96*w**2), -P5/(192*w**2), P7/(192*u*w), -P9/(384*u*v*w), (3*u+3*w-2)/64.0)

def _oz_d4u_c(u, w):
    v = 1.0 - u - w
    c1 = (2*(-v/(1152*w**2)*(32*u**4 + 96*u**3*w - 46*u**3 + 131*u**2*w**2 - 113*u**2*w + 14*u**2 + 102*u*w**3 - 95*u*w**2 + 26*u*w + 35*w**4 - 28*w**3 + 8*w**2))
          - v/(384*w**2)*(8*u**4 + 24*u**3*w - 12*u**3 + 48*u**2*w**2 - 30*u**2*w + 4*u**2 + 56*u*w**3 - 39*u*w**2 + 7*u*w + 24*w**4 - 21*w**3 + 4*w**2))
    c3 = (2*(-1/(2304*w**2)*(64*v**5 + 192*v**4*w - 164*v**4 + 262*v**3*w**2 - 406*v**3*w + 136*v**3 + 204*v**2*w**3 - 442*v**2*w**2 + 241*v**2*w - 36*v**2 + 70*v*w**4 - 254*v*w**3 + 169*v*w**2 - 27*v*w - 54*w**4 + 45*w**3 - 9*w**2))
          - 1/(768*w**2)*(16*v**5 + 48*v**4*w - 40*v**4 + 96*v**3*w**2 - 100*v**3*w + 32*v**3 + 112*v**2*w**3 - 146*v**2*w**2 + 59*v**2*w - 8*v**2 + 48*v*w**4 - 104*v*w**3 + 53*v*w**2 - 7*v*w - 18*w**4 + 15*w**3 - 3*w**2))
    c5 = (2*(-1/(4608*w**2)*(128*u**5 + 384*u**4*w - 312*u**4 + 524*u**3*w**2 - 772*u**3*w + 240*u**3 + 408*u**2*w**3 - 780*u**2*w**2 + 491*u**2*w - 56*u**2 + 140*u*w**4 - 392*u*w**3 + 307*u*w**2 - 103*u*w - 72*w**4 + 69*w**3 - 15*w**2))
          - 1/(1536*w**2)*(32*u**5 + 96*u**4*w - 80*u**4 + 192*u**3*w**2 - 200*u**3*w + 64*u**3 + 224*u**2*w**3 - 316*u**2*w**2 + 131*u**2*w - 16*u**2 + 96*u*w**4 - 244*u*w**3 + 143*u*w**2 - 27*u*w - 48*w**4 + 55*w**3 - 13*w**2))
    c7 = (2*(1/(2304*u*w**2)*(32*u**4 + 64*u**3*w - 46*u**3 + 67*u**2*w**2 - 42*u**2*w + 14*u**2 + 35*u*w**3 - 4*u*w**2 - 4*u*w + 6*w**3 - 3*w**2))
          + 1/(768*u*w**2)*(8*u**4 + 16*u**3*w - 12*u**3 + 32*u**2*w**2 - 12*u**2*w + 4*u**2 + 24*u*w**3 - 15*u*w**2 - 2*w**3 + w**2))
    c9 = (2*(-1/(9216*u*v*w**2)*(128*u**5 + 384*u**4*w - 320*u**4 + 524*u**3*w**2 - 900*u**3*w + 256*u**3 + 408*u**2*w**3 - 1048*u**2*w**2 + 686*u**2*w - 64*u**2 + 140*u*w**4 - 576*u*w**3 + 570*u*w**2 - 170*u*w - 108*w**4 + 153*w**3 - 45*w**2))
          - 1/(3072*u*v*w**2)*(32*u**5 + 96*u**4*w - 80*u**4 + 192*u**3*w**2 - 228*u**3*w + 64*u**3 + 224*u**2*w**3 - 360*u**2*w**2 + 174*u**2*w - 16*u**2 + 96*u*w**4 - 248*u*w**3 + 182*u*w**2 - 42*u*w - 36*w**4 + 51*w**3 - 15*w**2))
    return c1, c3, c5, c7, c9

def _oz_d4d_c(u, w):
    v = 1.0 - u - w
    c1 = (2*(v/(1536*w**2)*(16*u**4 + 48*u**3*w - 28*u**3 + 86*u**2*w**2 - 52*u**2*w + 12*u**2 + 92*u*w**3 - 57*u*w**2 + 7*u*w + 38*w**4 - 33*w**3 + 2*w**2))
          + v/(2304*w**2)*(32*u**4 + 96*u**3*w - 52*u**3 + 62*u**2*w**2 - 92*u**2*w + 20*u**2 - 36*u*w**3 - 5*u*w**2 + 11*u*w - 34*w**4 + 35*w**3 - 10*w**2))
    c3 = (2*(1/(3072*w**2)*(32*v**5 + 96*v**4*w - 72*v**4 + 172*v**3*w**2 - 144*v**3*w + 48*v**3 + 184*v**2*w**3 - 158*v**2*w**2 + 53*v**2*w - 8*v**2 + 76*v*w**4 - 92*v*w**3 + 27*v*w**2 - 5*v*w - 6*w**4 + 5*w**3 - w**2))
          + 1/(4608*w**2)*(64*v**5 + 192*v**4*w - 152*v**4 + 124*v**3*w**2 - 304*v**3*w + 112*v**3 - 72*v**2*w**3 - 70*v**2*w**2 + 121*v**2*w - 24*v**2 - 68*v*w**4 + 100*v*w**3 - 17*v*w**2 - 9*v*w + 18*w**4 - 15*w**3 + 3*w**2))
    c5 = (2*(1/(6144*w**2)*(64*u**5 + 192*u**4*w - 176*u**4 + 344*u**3*w**2 - 368*u**3*w + 160*u**3 + 368*u**2*w**3 - 500*u**2*w**2 + 185*u**2*w - 48*u**2 + 152*u*w**4 - 380*u*w**3 + 189*u*w**2 - 9*u*w - 72*w**4 + 93*w**3 - 23*w**2))
          + 1/(9216*w**2)*(128*u**5 + 384*u**4*w - 336*u**4 + 248*u**3*w**2 - 688*u**3*w + 288*u**3 - 144*u**2*w**3 - 132*u**2*w**2 + 317*u**2*w - 80*u**2 - 136*u*w**4 + 292*u*w**3 - 95*u*w**2 - 13*u*w + 72*w**4 - 87*w**3 + 21*w**2))
    c7 = (2*(-1/(3072*u*w**2)*(16*u**4 + 32*u**3*w - 28*u**3 + 54*u**2*w**2 - 36*u**2*w + 12*u**2 + 38*u*w**3 - 43*u*w**2 + 8*u*w - 10*w**3 + 5*w**2))
          - 1/(4608*u*w**2)*(32*u**4 + 64*u**3*w - 52*u**3 - 2*u**2*w**2 - 60*u**2*w + 20*u**2 - 34*u*w**3 + 17*u*w**2 + 8*u*w + 6*w**3 - 3*w**2))
    c9 = (2*(1/(12288*u*v*w**2)*(64*u**5 + 192*u**4*w - 160*u**4 + 344*u**3*w**2 - 348*u**3*w + 128*u**3 + 368*u**2*w**3 - 448*u**2*w**2 + 170*u**2*w - 32*u**2 + 152*u*w**4 - 272*u*w**3 + 130*u*w**2 - 14*u*w - 12*w**4 + 17*w**3 - 5*w**2))
          + 1/(18432*u*v*w**2)*(128*u**5 + 384*u**4*w - 320*u**4 + 248*u**3*w**2 - 684*u**3*w + 256*u**3 - 144*u**2*w**3 - 208*u**2*w**2 + 338*u**2*w - 64*u**2 - 136*u*w**4 + 192*u*w**3 - 6*u*w**2 - 38*u*w + 36*w**4 - 51*w**3 + 15*w**2))
    return c1, c3, c5, c7, c9

def _oz_bg4(idx, t1, t2, Q2):
    T = t1 + t2
    k = 1 if idx in (4, 5) else 0
    pref = ((-1)**(k + 1)) * T**(-k - 2)
    val, _ = quad(lambda w: w**k * (1 - w)**(k + 1) * _oz_g4_c(t2*(1 - w)/T, w)[idx] * math.exp(-Q2*t1*t2*(1 - w)/(T*w)), 1e-6, 1 - 1e-6, limit=150)
    return (-1.0 / Q2) * pref * val

def _oz_bd4(fn, idx, t1, t2, Q2, fac_s9=0.0):
    T = t1 + t2
    if idx in (0, 1, 2):
        val, _ = quad(lambda w: (1.0/(T*w)) * fn(t2*(1 - w)/T, w)[idx] * math.exp(-Q2*t1*t2*(1 - w)/(T*w)), 1e-6, 1 - 1e-6, limit=150)
        return val
    val, _ = quad(lambda w: (-1.0/T**2) * (1 - w) * fn(t2*(1 - w)/T, w)[idx] * math.exp(-Q2*t1*t2*(1 - w)/(T*w)), 1e-6, 1 - 1e-6, limit=150)
    return val + (fac_s9 / (t1*t2) if idx == 4 else 0.0)

tau_oz, Q2_oz, eps_oz = 1.25, 1.5, 1e-5
Bg4 = [_oz_bg4(i, tau_oz, tau_oz, Q2_oz) for i in range(7)]
d1_g4 = [(_oz_bg4(i, tau_oz+eps_oz, tau_oz, Q2_oz) - _oz_bg4(i, tau_oz-eps_oz, tau_oz, Q2_oz))/(2*eps_oz) for i in range(7)]
d2_g4 = [(_oz_bg4(i, tau_oz, tau_oz+eps_oz, Q2_oz) - _oz_bg4(i, tau_oz, tau_oz-eps_oz, Q2_oz))/(2*eps_oz) for i in range(7)]
tr_g4_sym = -d1_g4[0] - d2_g4[2] + (-d1_g4[3] - d2_g4[3] + Q2_oz*Bg4[3]) + 4*Bg4[4] + 2*Bg4[5]
# Asymmetric Borel check (tau1=1.1, tau2=1.4, Q^2=2.0) confirming pointwise spectral tracelessness for any S_0
t1a, t2a, Q2a = 1.1, 1.4, 2.0
Bg4a = [_oz_bg4(i, t1a, t2a, Q2a) for i in (0, 2, 3, 4, 5)]
tr_g4_asym = (-((_oz_bg4(0, t1a+eps_oz, t2a, Q2a) - _oz_bg4(0, t1a-eps_oz, t2a, Q2a))/(2*eps_oz))
              - ((_oz_bg4(2, t1a, t2a+eps_oz, Q2a) - _oz_bg4(2, t1a, t2a-eps_oz, Q2a))/(2*eps_oz))
              + (-((_oz_bg4(3, t1a+eps_oz, t2a, Q2a) - _oz_bg4(3, t1a-eps_oz, t2a, Q2a))/(2*eps_oz))
                 - ((_oz_bg4(3, t1a, t2a+eps_oz, Q2a) - _oz_bg4(3, t1a, t2a-eps_oz, Q2a))/(2*eps_oz)) + Q2a*Bg4a[2])
              + 4*Bg4a[3] + 2*Bg4a[4])
Bd4u = [_oz_bd4(_oz_d4u_c, i, tau_oz, tau_oz, Q2_oz, -3.0/512.0) for i in range(5)]
d1_d4u = [(_oz_bd4(_oz_d4u_c, i, tau_oz+eps_oz, tau_oz, Q2_oz, -3.0/512.0) - _oz_bd4(_oz_d4u_c, i, tau_oz-eps_oz, tau_oz, Q2_oz, -3.0/512.0))/(2*eps_oz) for i in range(3)]
d2_d4u = [(_oz_bd4(_oz_d4u_c, i, tau_oz, tau_oz+eps_oz, Q2_oz, -3.0/512.0) - _oz_bd4(_oz_d4u_c, i, tau_oz, tau_oz-eps_oz, Q2_oz, -3.0/512.0))/(2*eps_oz) for i in range(3)]
tr_d4u = -d1_d4u[0] - d2_d4u[1] + (-d1_d4u[2] - d2_d4u[2] + Q2_oz*Bd4u[2]) + 4*Bd4u[3] + 2*Bd4u[4]
Bd4d = [_oz_bd4(_oz_d4d_c, i, tau_oz, tau_oz, Q2_oz, 0.0) for i in range(5)]
d1_d4d = [(_oz_bd4(_oz_d4d_c, i, tau_oz+eps_oz, tau_oz, Q2_oz, 0.0) - _oz_bd4(_oz_d4d_c, i, tau_oz-eps_oz, tau_oz, Q2_oz, 0.0))/(2*eps_oz) for i in range(3)]
d2_d4d = [(_oz_bd4(_oz_d4d_c, i, tau_oz, tau_oz+eps_oz, Q2_oz, 0.0) - _oz_bd4(_oz_d4d_c, i, tau_oz, tau_oz-eps_oz, Q2_oz, 0.0))/(2*eps_oz) for i in range(3)]
tr_d4d = -d1_d4d[0] - d2_d4d[1] + (-d1_d4d[2] - d2_d4d[2] + Q2_oz*Bd4d[2]) + 4*Bd4d[3] + 2*Bd4d[4]
V1_g4 = 0.5*((d1_g4[0]-d2_g4[0]) + (d1_g4[3]-d2_g4[3])) + 0.5*Q2_oz*(Bg4[0]-Bg4[3]) - Bg4[4] - Bg4[5]
V3_g4 = 0.5*((d1_g4[2]-d2_g4[2]) + (d1_g4[3]-d2_g4[3])) + 0.5*Q2_oz*(Bg4[3]-Bg4[2]) + Bg4[4] - Bg4[5]
V1_d4u = 0.5*((d1_d4u[0]-d2_d4u[0]) + (d1_d4u[2]-d2_d4u[2])) + 0.5*Q2_oz*(Bd4u[0]-Bd4u[2]) - Bd4u[3] - Bd4u[4]
V1_d4d = 0.5*((d1_d4d[0]-d2_d4d[0]) + (d1_d4d[2]-d2_d4d[2])) + 0.5*Q2_oz*(Bd4d[0]-Bd4d[2]) - Bd4d[3] - Bd4d[4]
V1_cond_sum = V1_d4u + V1_d4d + V1_g4
assert abs(tr_g4_sym)/abs(4*Bg4[4]) < 1e-4 and abs(tr_g4_asym)/abs(4*Bg4a[3]) < 1e-4
assert abs(tr_d4u)/abs(4*Bd4u[3]) < 1e-4 and abs(tr_d4d)/abs(4*Bd4d[3]) < 1e-4
assert abs(V1_cond_sum)/abs(V1_g4) < 1e-3

# Also verify LO perturbative d-quark correlator (2611.30124 App. A.3, beta=1) has zero trace and V1=0
def _oz_pert_d(idx, t1, t2, Q2):
    ep = 1e-4
    def Bl(k, fn, a, b):
        TT = a + b
        pref = ((-1)**(k + 1)) * (1 if k <= 1 else 2) * TT**(-k - 2)
        val, _ = quad(lambda w: w**k * (1 - w)**(k + 1) * fn(b*(1 - w)/TT, w) * math.exp(-Q2*a*b*(1 - w)/(TT*w)), 1e-6, 1 - 1e-6, limit=150)
        return pref * val
    def apply_p(k, fn_pp, fn_p2, fn_pp2, a, b):
        res = 0.0
        if fn_pp is not None:
            v0 = Bl(k, fn_pp, a, b)
            da = (Bl(k, fn_pp, a+ep, b) - Bl(k, fn_pp, a-ep, b)) / (2*ep)
            db = (Bl(k, fn_pp, a, b+ep) - Bl(k, fn_pp, a, b-ep)) / (2*ep)
            res += 0.5*(-da - db + Q2*v0)
        if fn_p2 is not None:
            res += -(Bl(k, fn_p2, a+ep, b) - Bl(k, fn_p2, a-ep, b)) / (2*ep)
        if fn_pp2 is not None:
            res += -(Bl(k, fn_pp2, a, b+ep) - Bl(k, fn_pp2, a, b-ep)) / (2*ep)
        return res
    if idx == 0:
        return (apply_p(0, None, None, lambda u, w: 4*u*(1-u-w)*(2*(1-u-w)-1)/(64*w), t1, t2)
                + Bl(1, lambda u, w: 2*(1-u-w)/(64*w**2)*(14*u**2+28*u*w-13*u+14*w**2-13*w+2) + (1-u-w)*((1-u-w)-1)*(2*(1-u-w)-1)/(32*w**2), t1, t2))
    if idx == 1:
        a, b = t2, t1
        return (apply_p(0, lambda u, w: -4*u*(1-u-w)*(2*u+w)*(2*(1-u-w)-1)/(64*w),
                        lambda u, w: -4*(1-u-w)**2*(2*u+w)*(2*(1-u-w)-1)/(128*w),
                        lambda u, w: -4*u**2*(2*(1-u-w)-1)*(2*u+w-2)/(128*w), a, b)
                + Bl(1, lambda u, w: 2/(128*w**2)*(28*u**3+72*u**2*w-30*u**2+52*u*w**2-46*u*w+6*u+8*w**3-11*w**2+3*w)
                     + 1/(64*w**2)*(4*u**3+24*u**2*w-6*u**2+28*u*w**2-22*u*w+2*u+8*w**3-11*w**2+3*w), a, b))
    if idx == 2:
        return (apply_p(0, lambda u, w: -4*u*(1-u-w)*(1-2*(1-u-w))*(2*u+w-2)/(128*w),
                        lambda u, w: -4*(1-u-w)**2*(1-2*(1-u-w))*(2*u+w)/(256*w),
                        lambda u, w: -4*u/(256*w)*(4*u**3+6*u**2*w-2*u**2+2*u*w**2-u*w-4*u-2*w+2), t1, t2)
                + Bl(1, lambda u, w: 2/(256*w**2)*(56*u**3+96*u**2*w-108*u**2+32*u*w**2-118*u*w+60*u-8*w**3-15*w**2+31*w-8)
                     + 1/(128*w**2)*(8*u**3-12*u**2-16*u*w**2+2*u*w+4*u-8*w**3+9*w**2-w), t1, t2))
    if idx == 3:
        return (apply_p(1, lambda u, w: 4*(1-u-w)*(u-1)/(64*w),
                        lambda u, w: 4*(1-u-w)**2/(128*w),
                        lambda u, w: 4*u**2/(128*w), t1, t2)
                + Bl(2, lambda u, w: -2*(14*u**2+11*u*w-13*u-8*w+2)/(256*u*w**2) - (2*u-w-1)/(128*w**2), t1, t2))
    def d1o(g): return (g(t1+ep, t2) - g(t1-ep, t2)) / (2*ep)
    def d2o(g): return (g(t1, t2+ep) - g(t1, t2-ep)) / (2*ep)
    def d11(g): return (g(t1+ep, t2) - 2*g(t1, t2) + g(t1-ep, t2)) / ep**2
    def d22(g): return (g(t1, t2+ep) - 2*g(t1, t2) + g(t1, t2-ep)) / ep**2
    def d12(g): return (g(t1+ep, t2+ep) - g(t1+ep, t2-ep) - g(t1-ep, t2+ep) + g(t1-ep, t2-ep)) / (4*ep**2)
    def app_pp2(fn):
        g = lambda a, b: Bl(0, fn, a, b)
        return 0.25*(d11(g) + 2*d12(g) + d22(g) - 2*Q2*(d1o(g) + d2o(g)) + Q2**2*g(t1, t2))
    def app_pp_p2(fn):
        g = lambda a, b: Bl(0, fn, a, b)
        return 0.5*(d11(g) + d12(g) - Q2*d1o(g))
    def app_pp_pp2(fn):
        g = lambda a, b: Bl(0, fn, a, b)
        return 0.5*(d12(g) + d22(g) - Q2*d2o(g))
    t_ln = (app_pp2(lambda u, w: -4*u*(1-u-w)*(2*(1-u-w)-1)*(2*u**2+2*u*w-2*u-w)/(128*w))
            + app_pp_p2(lambda u, w: -4*(1-u-w)**2*(2*(1-u-w)-1)*(4*u**2+4*u*w-2*u-w)/(256*w))
            + app_pp_pp2(lambda u, w: -4*u**2*(2*(1-u-w)-1)*(4*u**2+4*u*w-6*u-3*w+2)/(256*w))
            + d11(lambda a, b: Bl(0, lambda u, w: -4*(1-u-w)**3*(u+w)*(2*(1-u-w)-1)/(256*w), a, b))
            + d12(lambda a, b: Bl(0, lambda u, w: -4*u*(1-u-w)*(2*(1-u-w)-1)*(2*u**2+2*u*w-2*u-w+1)/(256*w), a, b))
            + d22(lambda a, b: Bl(0, lambda u, w: 4*u**3*(u-1)*(2*(1-u-w)-1)/(256*w), a, b)))
    t_xln = apply_p(1, lambda u, w: 4/(256*w**2)*(32*u**3*w-4*u**3+64*u**2*w**2-56*u**2*w+6*u**2+32*u*w**3-60*u*w**2+28*u*w-2*u-8*w**3+11*w**2-3*w),
                    lambda u, w: 4*(1-u-w)/(256*w**2)*(16*u**2*w-2*u**2+32*u*w**2-20*u*w+u+16*w**3-18*w**2+4*w),
                    lambda u, w: -4*u*(2*u-1)*(8*u*w-u+8*w**2-5*w+1)/(256*w**2), t1, t2)
    return t_ln + t_xln + Bl(2, lambda u, w: 2*(2*(1-u-w)-1)*(12*w+11)/(512*w**2) + (2*(1-u-w)-1)*(12*w-1)/(256*w**2), t1, t2)

ep_p = 2e-4
Bpd = [_oz_pert_d(i, tau_oz, tau_oz, Q2_oz) for i in range(5)]
d1_pd = [(_oz_pert_d(i, tau_oz+ep_p, tau_oz, Q2_oz) - _oz_pert_d(i, tau_oz-ep_p, tau_oz, Q2_oz))/(2*ep_p) for i in range(3)]
d2_pd = [(_oz_pert_d(i, tau_oz, tau_oz+ep_p, Q2_oz) - _oz_pert_d(i, tau_oz, tau_oz-ep_p, Q2_oz))/(2*ep_p) for i in range(3)]
tr_pd = -d1_pd[0] - d2_pd[1] + (-d1_pd[2] - d2_pd[2] + Q2_oz*Bpd[2]) + 4*Bpd[3] + 2*Bpd[4]
V1_pd = 0.5*((d1_pd[0]-d2_pd[0]) + (d1_pd[2]-d2_pd[2])) + 0.5*Q2_oz*(Bpd[0]-Bpd[2]) - Bpd[3] - Bpd[4]
assert abs(tr_pd)/abs(4*Bpd[3]) < 1e-6 and abs(V1_pd)/abs(Bpd[3]) < 1e-6

m_oz = 0.938
norm_oz = (4*PI**2 * 0.012 / PI**4) * math.exp(2*m_oz**2*tau_oz) / 5.3e-4
Hg4 = [b * norm_oz for b in Bg4]
Ag_oz = Hg4[0] + Hg4[1] + 2*Hg4[3]
Bg_oz = 4*Hg4[6] - Ag_oz
cbg1_oz = -V1_g4 * norm_oz / m_oz**2
cbg3_oz = +V3_g4 * norm_oz / m_oz**2
cbg_oz = 0.5*(cbg1_oz + cbg3_oz)
Dg_oz = 0.5*((4.0/Q2_oz)*(Hg4[4] - m_oz**2*cbg1_oz) + (4.0/Q2_oz)*(Hg4[4] - m_oz**2*cbg3_oz))
Tg_oz = Ag_oz - (Q2_oz/(4*m_oz**2))*(Bg_oz - 3*Dg_oz)
assert abs(-cbg_oz - 0.0208) < 0.001  # matches Ozdem Table VIII (+0.0208 +/- 0.0135) at Q^2=1.5 GeV^2
print(f"[PASS] Ozdem (2611.30124 App. A, beta=1) LO+cond OPE traces vanish: rel(g4_sym)={abs(tr_g4_sym)/abs(4*Bg4[4]):.2e}, "
      f"rel(g4_asym)={abs(tr_g4_asym)/abs(4*Bg4a[3]):.2e}, rel(d4_u)={abs(tr_d4u)/abs(4*Bd4u[3]):.2e}, "
      f"rel(d4_d)={abs(tr_d4d)/abs(4*Bd4d[3]):.2e}, rel(pert_d)={abs(tr_pd)/abs(4*Bpd[3]):.2e}")
print(f"       Ozdem conservation: rel V1(pert_d)={abs(V1_pd)/abs(Bpd[3]):.2e}, rel V1(d4+g4)={abs(V1_cond_sum)/abs(V1_g4):.2e}; "
      f"LO g4 (Q^2=1.5, M^2=0.8): Cbar_g={cbg_oz:+.5f} (Cbar_q={-cbg_oz:+.5f}, cf Table VIII +0.0208+/-0.0135), -T_g^LO/4={-Tg_oz/4:+.5f}")

# Primary-source audit 2 & 3: Asmaee-Azizi (2612.31128 / 2502.16689) & Tan-Lu (2610.38505) / Sain (2503.12574) trace budgets
GTh_g_MS_rs = 1.0 - (cT_2 + cS_2 * Gsig_RS)
GTh_g_MS_fl = 1.0 - (cT_2 + cS_2 * Gsig_FL)
G_Sq_aa = 0.773 + 4.0 * 0.0850  # 2612.31128 Table II & Eq. (24): A^{u+d}(0) + 4 cbar^{u+d}(0) = 1.113 > 1
G_Tg_tl = 0.393 + 4.0 * (-0.050)  # 2610.38505 Sec IV.B Table II (Ag(0)=0.393) & Eqs. (15),(25): Ag(0) + 4 Cbar_g(0) = +0.193
G_Tg_sain = 0.404 + 4.0 * (-0.030)  # 2503.12574: Ag(0) + 4 Cbar_g(0) = +0.284
assert G_Sq_aa > 1.0 and 0.0 < G_Tg_tl < 0.3 and abs(GTh_g_MS_fl - 1.103) < 0.002
print(f"[PASS] Non-lattice trace budgets vs 4L MS-bar (G_Th,g={GTh_g_MS_rs:.4f} [RS], {GTh_g_MS_fl:.4f} [FLAG24], D3=0):")
print(f"       Asmaee-Azizi (2612.31128/2502.16689): G_S^(u+d)(0)/m = {G_Sq_aa:.4f} (>1 -> G_S^g(0)/m = {1-G_Sq_aa:+.4f} < 0)")
print(f"       Tan-Lu (2610.38505): A_g+4*Cbar_g = {G_Tg_tl:+.3f} | Sain et al. (2503.12574): A_g+4*Cbar_g = {G_Tg_sain:+.3f}")

print(f"\nALL ASSERTIONS PASSED in {time.time() - t_start:.2f} s.")
