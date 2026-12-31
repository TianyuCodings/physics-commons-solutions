#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-000111 (PC-111):
  "Do primordial inflation and late-time acceleration have a common origin?"
  (Revision Round 2 of Issue #11493)

Verifies all analytical proofs, nonlinear ODE integrations, converged Bunch-Davies
QFT mode integrations across smooth inflation-to-kination transitions, and DESI DR2
+ compressed CMB + ACT DR6 + CMB-SPA likelihood results reported in SOLUTION.md
and CHANGES.md across four theorems:
  - Module 0: 2025-2026 Delta N_eff bounds (ACT DR6, CMB-SPA) & DESI DR2 + CMB calibration
  - Module 1 (Theorem 1): Model-by-model quintessential-inflation application & refinement
                          of Eroncel et al. (arXiv:2501.17226) across 5 QI universality
                          classes, presenting BOTH slow-roll sharp-transition estimates
                          AND converged smooth-transition Bunch-Davies mode-integrated
                          corrections (kappa_s, kappa_t, H_kin,c) & recomputed bounds:
                            * Explicit 3-level convergence verification on tanh alpha=7/3
                              (QFT/SR_s = 0.98 < 1) and alpha=4 (QFT/SR_s = 0.76 < 1),
                              plus Palatini k=4 phi_s=6.0 (QFT/SR_s = 0.96 < 1),
                              disproving any universal slow-roll lower-bound claim
                            * Full smooth-transition mode integrations across tanh,
                              Alg-Sigmoid (2612.31547), NMC Exp (2608.05079), exact Holst
                              quasi-pole (2603.15776), and Palatini F(R,X) PV (2503.21610),
                              including the C^1 curvature-jump UV-tail check for k=2 vs
                              UV-finite C^3/C^7 k=4,8 and non-kination check for NMC f0>=1
                            * Updated 2612.31547 Table 1 audit (3/6 SR-sharp vs 4/6 QFT
                              Model II rows excluded)
                            * Full unbroken inflation-to-z=0 late-time & DESI DR2 + CMB
                              audit of Palatini F(R,X) PV k=q=4 (SR & QFT corridors)
  - Module 2 (Theorem 2): Restricted continuity & forbidden-barrier theorem for Luminal
                          Braided QI (arXiv:2612.31547) + viable smooth C^inf exp(-1/x)
                          post-freeze-out bump switch with O(0.01 M_Pl) placement tuning
  - Module 3 (Theorem 3): Uncoupled EGB QI (arXiv:2604.14659; cf. Geng et al., 1705.01329)
                          late-time no-go & NMC double-exp QI (arXiv:2608.05079)
                          graceful-exit / non-kination / DESI DR2 audit
  - Module 4 (Theorem 4): Unbroken inflation-to-z=0 Steep-Wall Tracker Lock-In, survival
                          fractions, worst-case exponent n_worst = (ln c)/2, and critical
                          immunity scale N_crit(n) for Mishra-Sahni oscillatory plateaus
                          (arXiv:2402.04316; resolving Issue #10353 Referee Comment #1)

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network access.
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import time
import numpy as np
from scipy.integrate import solve_ivp, trapezoid
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, least_squares
from scipy.special import erf, erfinv, hankel2

T_START_GLOBAL = time.time()

# ==============================================================================
# PHYSICAL & COSMOLOGICAL CONSTANTS (natural units M_Pl = 1 where noted)
# ==============================================================================
MPL_GEV = 2.435e18
HBAR_C_GEV_M = 1.973269804e-16
HBAR_GEV_S = 6.582119569e-25
MPC_M = 3.08567758149e22
C_KMS = 299792.458
GEV_TO_MPC_INV = MPC_M / HBAR_C_GEV_M
K_PIVOT_MPL = (0.05 / GEV_TO_MPC_INV) / MPL_GEV
T_CMB = 2.7255
T0_GEV = T_CMB * 8.617333262e-14
T0_MPL = T0_GEV / MPL_GEV
A_S_OBS = 2.10e-9

NEFF_SM = 3.044
G_STAR_0 = 2.0 + (7.0 / 4.0) * (4.0 / 11.0)**(4.0 / 3.0) * NEFF_SM
G_S_0    = 2.0 + (7.0 / 4.0) * (4.0 / 11.0) * NEFF_SM
G_STAR_REH = 106.75
G_S_REH    = 106.75
RATIO_G = (G_STAR_REH / G_STAR_0) * (G_S_0 / G_STAR_REH)**(4.0 / 3.0)
C_NEFF = (8.0 / 7.0) * (11.0 / 4.0)**(4.0 / 3.0) * (G_STAR_REH / 2.0) * (G_S_0 / G_STAR_REH)**(4.0 / 3.0)
FT_COEFF = (8.0 / 7.0) * (11.0 / 4.0)**(4.0 / 3.0) * (G_STAR_0 / 2.0) * (10.75 / 106.75)**(1.0 / 3.0) / (3.0 * np.pi**3)

OMEGA_G = 2.469e-5
OMEGA_R = OMEGA_G * (1.0 + 0.2271073 * NEFF_SM)
OMEGA_NU0 = 0.06 / 93.14
OM_NU_REL1 = OMEGA_G * 0.2271073 * (NEFF_SM / 3.0)
OM_R_2NU = OMEGA_G * (1.0 + 0.2271073 * (2.0 * NEFF_SM / 3.0))
H100_MPL = (100.0 * 1e3 / MPC_M * HBAR_GEV_S) / MPL_GEV

# Official DESI DR2 13-point BAO data & block-diagonal 13x13 covariance
# (arXiv:2503.14738 Table IV & CobayaSampler/bao_data/desi_bao_dr2)
DESI_Z = np.array([0.295, 0.51, 0.51, 0.706, 0.706, 0.934, 0.934, 1.321, 1.321, 1.484, 1.484, 2.33, 2.33])
DESI_VAL = np.array([
    7.94167639, 13.58758434, 21.86294686, 17.35069094, 19.45534918,
    21.57563956, 17.64149464, 27.60085612, 14.17602155, 30.51190063,
    12.81699964, 8.631545674846294, 38.988973961958784
])
DESI_KIND = [
    "DV_over_rs", "DM_over_rs", "DH_over_rs", "DM_over_rs", "DH_over_rs",
    "DM_over_rs", "DH_over_rs", "DM_over_rs", "DH_over_rs", "DM_over_rs",
    "DH_over_rs", "DH_over_rs", "DM_over_rs"
]
_COV_ENTRIES = [
    (0, 0, 5.789986870000e-03),
    (1, 1, 2.834737420000e-02), (1, 2, -3.260620070000e-02), (2, 2, 1.839280400000e-01),
    (3, 3, 3.237524420000e-02), (3, 4, -2.374456460000e-02), (4, 4, 1.114691980000e-01),
    (5, 5, 2.617328160000e-02), (5, 6, -1.129380060000e-02), (6, 6, 4.041838780000e-02),
    (7, 7, 1.053365160000e-01), (7, 8, -2.903084180000e-02), (8, 8, 5.042330920000e-02),
    (9, 9, 5.830202770000e-01), (9, 10, -1.952155620000e-01), (10, 10, 2.683361930000e-01),
    (11, 11, 1.021361940000e-02), (11, 12, -2.313952160000e-02), (12, 12, 2.826857790000e-01),
]
DESI_COV = np.zeros((13, 13))
for _i, _j, _v in _COV_ENTRIES:
    DESI_COV[_i, _j] = _v
    DESI_COV[_j, _i] = _v
L_DESI_INV = np.linalg.inv(np.linalg.cholesky(DESI_COV))

# Compressed CMB prior from arXiv:2503.14738 Eqs. (A1)-(A2) (CamSpec)
CMB_MU = np.array([0.01041, 0.02223, 0.14208])
CMB_COV = 1e-9 * np.array([
    [0.006621,  0.12444, -1.1929],
    [0.12444,  21.344,  -94.001],
    [-1.1929, -94.001,  1488.4],
])
L_CMB_INV = np.linalg.inv(np.linalg.cholesky(CMB_COV))

_GL_X, _GL_W = np.polynomial.legendre.leggauss(32)

def r_d_2503(ob, obc):
    return 147.05 * (ob / 0.02236)**(-0.13) * (obc / 0.1432)**(-0.23) * (NEFF_SM / 3.04)**(-0.1)

def r_star_cal(ob, obc):
    g1 = 0.0783 * ob**(-0.238) / (1.0 + 39.5 * ob**0.763)
    g2 = 0.560 / (1.0 + 21.1 * ob**1.81)
    z_star = 1048.0 * (1.0 + 0.00124 * ob**(-0.738)) * (1.0 + g1 * obc**g2) - 1.93
    a_star = 1.0 / (1.0 + z_star)
    R_fac = 31500.0 * ob * (T_CMB / 2.7)**(-4)
    t = 0.5 * (_GL_X + 1.0)
    a = a_star * t * t
    integrand = 2.0 * a_star * t / (np.sqrt(3.0 * (1.0 + R_fac * a)) * np.sqrt(obc * a + OMEGA_R))
    return z_star, (C_KMS / 100.0) * 0.5 * float(np.dot(_GL_W, integrand))

# ==============================================================================
# MODULE 0: OBSERVATIONAL CONSTRAINTS & LIKELIHOOD CALIBRATION
# ==============================================================================
print("=" * 78, flush=True)
print("MODULE 0: 2025-2026 OBSERVATIONAL BENCHMARKS & DESI DR2 + CMB CALIBRATION", flush=True)
print("=" * 78, flush=True)

def trunc_gauss_ub(mu, sigma, cl=0.95):
    z0 = (NEFF_SM - mu) / (sigma * np.sqrt(2.0))
    cdf0 = 0.5 * (1.0 + erf(z0))
    z_ub = erfinv(2.0 * (cdf0 + cl * (1.0 - cdf0)) - 1.0)
    return mu + sigma * np.sqrt(2.0) * z_ub - NEFF_SM

DLIM_CMBSPA = trunc_gauss_ub(2.82, 0.12)
DLIM_PACT_DHE = trunc_gauss_ub(2.89, 0.11)
DLIM_PACT = trunc_gauss_ub(2.86, 0.13)
DLIM_PLANCK = trunc_gauss_ub(2.99, 0.17)
print("  Exact one-sided 95% CL Delta N_eff >= 0 upper limits:")
print(f"    CMB-SPA (2506.20707 v2, 2.82 +/- 0.12)      : < {DLIM_CMBSPA:.5f}")
print(f"    P-ACT-LB-D-He (2503.14454, 2.89 +/- 0.11)   : < {DLIM_PACT_DHE:.5f}")
print(f"    P-ACT-LB (2503.14454, 2.86 +/- 0.13)        : < {DLIM_PACT:.5f}")
print(f"    Planck 2018 (2.99 +/- 0.17)                 : < {DLIM_PLANCK:.5f}")
assert abs(DLIM_CMBSPA - 0.13095) < 1e-4
assert abs(DLIM_PACT_DHE - 0.13738) < 1e-4
assert DLIM_CMBSPA < DLIM_PACT_DHE

def res_cpl(params, use_cpl=True):
    if use_cpl:
        ob, obc, h, w0, wa = params
    else:
        ob, obc, h = params
        w0, wa = -1.0, 0.0
    om_de_h2 = h**2 - obc - np.sqrt(OMEGA_NU0**2 + OM_NU_REL1**2) - OM_R_2NU
    def inv_H(z):
        a = 1.0 / (1.0 + z)
        f_de = a**(-3.0 * (1.0 + w0 + wa)) * np.exp(-3.0 * wa * (1.0 - a))
        h2 = obc * a**(-3) + OM_R_2NU * a**(-4) + a**(-4) * np.sqrt((OMEGA_NU0 * a)**2 + OM_NU_REL1**2) + om_de_h2 * f_de
        return 1.0 / np.sqrt(h2)
    z_star, r_star = r_star_cal(ob, obc)
    z_evals = sorted(set(list(DESI_Z) + [z_star]))
    y_evals = [np.log(1.0 + z) for z in z_evals]
    sol_dm = solve_ivp(lambda y, dm: [(C_KMS / 100.0) * np.exp(y) * inv_H(np.exp(y) - 1.0)],
                       [0.0, y_evals[-1]], [0.0], t_eval=y_evals, method="DOP853", rtol=1e-10, atol=1e-12)
    dm_map = {z: sol_dm.y[0, i] for i, z in enumerate(z_evals)}
    rd = r_d_2503(ob, obc)
    pred = np.zeros(13)
    for i, (z, k) in enumerate(zip(DESI_Z, DESI_KIND)):
        dm = dm_map[z]; dh = (C_KMS / 100.0) * inv_H(z)
        pred[i] = ((z * dm**2 * dh)**(1.0 / 3.0) if k == "DV_over_rs" else (dm if k == "DM_over_rs" else dh)) / rd
    rb = L_DESI_INV @ (pred - DESI_VAL)
    rc = L_CMB_INV @ (np.array([r_star / dm_map[z_star], ob, obc]) - CMB_MU)
    return np.concatenate([rb, rc])

ls_lcdm = least_squares(lambda p: res_cpl(p, False), [0.0224, 0.140, 0.683],
                        bounds=([0.019, 0.11, 0.50], [0.025, 0.17, 0.80]), xtol=1e-10, ftol=1e-10)
ls_cpl  = least_squares(lambda p: res_cpl(p, True),  [0.0222, 0.142, 0.635, -0.43, -1.72],
                        bounds=([0.019, 0.11, 0.50, -2.5, -4.0], [0.025, 0.17, 0.80, 0.5, 2.0]), xtol=1e-9, ftol=1e-9)
CHI2_LCDM = float(np.dot(ls_lcdm.fun, ls_lcdm.fun))
CHI2_CPL  = float(np.dot(ls_cpl.fun, ls_cpl.fun))
DCHI2_CPL = CHI2_CPL - CHI2_LCDM
OB_FID, OBC_FID, H_FID = ls_lcdm.x
print(f"  DESI DR2 + CMB LCDM: chi2 = {CHI2_LCDM:.4f}, (ob={OB_FID:.5f}, obc={OBC_FID:.5f}, h={H_FID:.4f})")
print(f"  DESI DR2 + CMB CPL : chi2 = {CHI2_CPL:.4f}, dchi2 = {DCHI2_CPL:.4f}, w0={ls_cpl.x[3]:.4f}, wa={ls_cpl.x[4]:.4f}, h={ls_cpl.x[2]:.4f}")
assert abs(CHI2_LCDM - 15.9373) < 0.01
assert abs(DCHI2_CPL - (-8.8218)) < 0.02
assert abs(ls_cpl.x[3] - (-0.4244)) < 0.01 and abs(ls_cpl.x[4] - (-1.7205)) < 0.02

H0_FID_MPL = (H_FID * 100.0 * 1e3 / MPC_M * HBAR_GEV_S) / MPL_GEV
OM_M_FID = (OBC_FID + OMEGA_NU0) / H_FID**2
OM_R_FID = OMEGA_R / H_FID**2
OM_DE_FID = 1.0 - OM_M_FID - OM_R_FID
RHO_DE0_MPL = OM_DE_FID * 3.0 * H0_FID_MPL**2

# ==============================================================================
# MODULE 1 (THEOREM 1): SLOW-ROLL SHARP-TRANSITION & MODE-INTEGRATED QI BOUNDS
#                       + FULL LATE-TIME AUDIT OF PALATINI F(R,X) PV k=q=4
# ==============================================================================
print("\n" + "=" * 78, flush=True)
print("MODULE 1 (THEOREM 1): QI APPLICATION OF ERONCEL ET AL. (2501.17226)", flush=True)
print("                      SLOW-ROLL SHARP-TRANSITION vs MODE-INTEGRATED QFT", flush=True)
print("=" * 78, flush=True)

NS_PACT_LB  = (0.9743, 0.0034)  # arXiv:2503.14452
NS_SPA_DESI = (0.9726, 0.0028)  # arXiv:2506.20707 v2 Table cmb_desi_lcdm
NS_SPA      = (0.9679, 0.0033)  # arXiv:2506.20707 v2 Table lcdm_main

# 1A(i). Starobinsky Mukhanov-Sasaki vs Slow-Roll P_R(k) (super-horizon exit enhancement)
s23 = np.sqrt(2.0 / 3.0)
dlnV_staro = lambda phi: 2.0 * s23 * np.exp(-s23 * phi) / (1.0 - np.exp(-s23 * phi))
Vn_staro   = lambda phi: (1.0 - np.exp(-s23 * phi))**2

def rhs_staro(N, y):
    phi, v = y; eps = 0.5 * v * v
    return [v, -(3.0 - eps) * (v + dlnV_staro(phi))]
_ev_end = lambda N, y: 0.5 * y[1]**2 - 1.0
_ev_end.terminal = True; _ev_end.direction = 1
_sol_st1 = solve_ivp(rhs_staro, [0, 200], [6.0, -dlnV_staro(6.0)], events=_ev_end, method="DOP853", rtol=1e-12, atol=1e-14)
_N_end_st = _sol_st1.t_events[0][0]
_sol_st = solve_ivp(rhs_staro, [0, _N_end_st], [6.0, -dlnV_staro(6.0)], dense_output=True, method="DOP853", rtol=1e-12, atol=1e-14)

print("  1A(i). Bunch-Davies Mukhanov-Sasaki vs Slow-Roll P_R(k) (Starobinsky inflation exit):")
C_SL = -2.0 + np.log(2.0) + 0.5772156649
for Nk_test in [50.0, 20.0, 10.0, 5.0, 3.0, 2.0]:
    N_c = _N_end_st - Nk_test
    pc, vc = _sol_st.sol(N_c); ec = 0.5 * vc**2
    dvc = -(3.0 - ec) * (vc + dlnV_staro(pc)); e2c = 2.0 * dvc / vc
    Hnc = np.sqrt(Vn_staro(pc) / (3.0 - ec))
    k_v = np.exp(-Nk_test) * Hnc
    N_i = N_c - 4.5
    pi, vi = _sol_st.sol(N_i); ei = 0.5 * vi**2
    e2i = 2.0 * (-(3.0 - ei) * (vi + dlnV_staro(pi))) / vi
    Hni = np.sqrt(Vn_staro(pi) / (3.0 - ei))
    xi_v = k_v / (np.exp(N_i - _N_end_st) * Hni)
    def rhs_ms(N, y):
        Qr, Qi, Pr, Pi = y
        p, v = _sol_st.sol(N); ep = 0.5 * v**2
        e2 = 2.0 * (-(3.0 - ep) * (v + dlnV_staro(p))) / v
        Hn = np.sqrt(Vn_staro(p) / (3.0 - ep))
        x = k_v / (np.exp(N - _N_end_st) * Hn)
        fr = 3.0 - ep + e2
        return [Pr, Pi, -fr * Pr - x * x * Qr, -fr * Pi - x * x * Qi]
    sol_ms = solve_ivp(rhs_ms, [N_i, min(_N_end_st, N_c + 5.0)], [1.0, 0.0, -(1.0 + 0.5 * e2i), -xi_v],
                       method="DOP853", rtol=1e-10, atol=1e-12)
    Q2 = sol_ms.y[0, -1]**2 + sol_ms.y[1, -1]**2
    ratio_ms = (xi_v**2) * (Hni**2 / ei) * Q2 / (Hnc**2 / ec)
    sl_pred = 1.0 - 2.0 * (C_SL + 1.0) * ec - C_SL * e2c
    print(f"    Nk={Nk_test:4.1f}: MS/SR = {ratio_ms:.5f} (Stewart-Lyth NLO = {sl_pred:.5f})")
    if Nk_test == 50.0:
        assert abs(ratio_ms - sl_pred) < 0.0015
    assert ratio_ms > 1.0

# 1A(ii). General Smooth-Transition Bunch-Davies QFT Mode Integrator
# Supports canonical potentials (dchi/dphi = 1), non-canonical kinetic functions
# dchi/dphi = sqrt_k(phi) (e.g. NMC Exp, Holst quasi-pole), and piecewise C^3/C^7
# potentials vanishing for phi >= 0 (Palatini F(R,X) PV).
def build_qi_background(dlnV_chi_of_phi, Vn_of_phi, phi_st, sqrt_k_of_phi=None, zero_after_zero=False):
    if sqrt_k_of_phi is None:
        sqrt_k = lambda p: 1.0
    else:
        sqrt_k = sqrt_k_of_phi
    def rhs_inf(N, y):
        phi, v = y; ep = 0.5 * v * v
        if ep >= 2.99:
            return [v / sqrt_k(phi), 0.0]
        return [v / sqrt_k(phi), -(3.0 - ep) * (v + dlnV_chi_of_phi(phi))]
    ev = lambda N, y: 0.5 * y[1]**2 - 1.0
    ev.terminal = True; ev.direction = 1
    v0 = -dlnV_chi_of_phi(phi_st)
    s_inf = solve_ivp(rhs_inf, [0.0, 400.0], [phi_st, v0], events=ev, dense_output=True,
                      method="DOP853", rtol=1e-12, atol=1e-14)
    N_end = s_inf.t_events[0][0]
    p_e, v_e = s_inf.y_events[0][0]
    H2_e = Vn_of_phi(p_e) / 2.0

    def get_kin(dN, phi, q):
        pdot = q * np.exp(-3.0 * dN)
        if zero_after_zero and phi >= 0.0:
            Vnrm = 0.0; Vp = 0.0
        else:
            Vnrm = Vn_of_phi(phi) / H2_e
            Vp = Vnrm * dlnV_chi_of_phi(phi) if Vnrm > 1e-300 else 0.0
        H = np.sqrt((0.5 * pdot * pdot + Vnrm) / 3.0)
        v = pdot / H; eps = 0.5 * v * v
        e2 = 2.0 * (-3.0 - Vp / (H * pdot) + eps)
        return H, pdot, v, eps, e2, Vp, sqrt_k(phi)

    if zero_after_zero:
        ev0 = lambda dN, y: y[0]; ev0.terminal = True; ev0.direction = 1
        s_kin1 = solve_ivp(lambda dN, y: [get_kin(dN, y[0], y[1])[2] / get_kin(dN, y[0], y[1])[6],
                                          -(get_kin(dN, y[0], y[1])[5] / get_kin(dN, y[0], y[1])[0]) * np.exp(3.0 * dN)],
                           [0.0, 14.0], [p_e, v_e], events=ev0, dense_output=True, method="DOP853", rtol=1e-12, atol=1e-14)
        dN0 = s_kin1.t_events[0][0]; q0 = s_kin1.y_events[0][0][1]
        Hkin_c = abs(q0) / np.sqrt(6.0)
        def bg_qft(dN):
            if dN <= 0.0:
                p, v = s_inf.sol(N_end + dN); ep = 0.5 * v * v
                H = np.sqrt((Vn_of_phi(p) / H2_e) / (3.0 - ep))
                return H, ep, 2.0 * (-(3.0 - ep) * (v + dlnV_chi_of_phi(p))) / v
            if dN < dN0:
                p, q = s_kin1.sol(dN); H, _, _, ep, e2, _, _ = get_kin(dN, p, q)
                return H, ep, e2
            return Hkin_c * np.exp(-3.0 * dN), 3.0, 0.0
        dN_2999 = dN0
    else:
        s_kin = solve_ivp(lambda dN, y: [get_kin(dN, y[0], y[1])[2] / get_kin(dN, y[0], y[1])[6],
                                         -(get_kin(dN, y[0], y[1])[5] / get_kin(dN, y[0], y[1])[0]) * np.exp(3.0 * dN)],
                          [0.0, 14.0], [p_e, v_e], dense_output=True, method="DOP853", rtol=1e-12, atol=1e-14)
        def bg_qft(dN):
            if dN <= 0.0:
                p, v = s_inf.sol(N_end + dN); ep = 0.5 * v * v
                H = np.sqrt((Vn_of_phi(p) / H2_e) / (3.0 - ep))
                return H, ep, 2.0 * (-(3.0 - ep) * (v + dlnV_chi_of_phi(p))) / v
            p, q = s_kin.sol(dN); H, _, _, ep, e2, _, _ = get_kin(dN, p, q)
            return H, ep, e2
        Hkin_c = bg_qft(10.0)[0] * np.exp(30.0)
        dN_grid = np.linspace(0.0, 10.0, 1001)
        eps_post = np.array([bg_qft(dn)[1] for dn in dN_grid])
        dN_2999 = dN_grid[min(np.searchsorted(eps_post, 2.999), len(dN_grid) - 1)]
        dN0 = None

    def bg_inf(Nk):
        p, v = s_inf.sol(N_end - Nk); ep = 0.5 * v * v
        dv = -(3.0 - ep) * (v + dlnV_chi_of_phi(p))
        return p, v, ep, 2.0 * dv / v, Vn_of_phi(p) / (3.0 - ep)

    return {"N_end": N_end, "p_e": p_e, "v_e": v_e, "H2_e": H2_e, "Hkin_c": Hkin_c,
            "dN_2999": dN_2999, "dN0": dN0, "bg_qft": bg_qft, "bg_inf": bg_inf}

def integrate_qft_modes(bg_data, ln_k, ni_off=4.5, xf_min=40.0, rtol=1e-9, atol=1e-11,
                        use_ds_ic=True, add_ir_tail=True, check_t10=False,
                        use_spline=False, early_uv_stop=False):
    N_end = bg_data["N_end"]; Hkin_c = bg_data["Hkin_c"]; dN_2999 = bg_data["dN_2999"]
    bg_qft = bg_data["bg_qft"]; dN0 = bg_data["dN0"]
    Nk_g = np.linspace(0.0, min(35.0, N_end - 2.0), 3501)
    H_rat = np.zeros_like(Nk_g); eps_a = np.zeros_like(Nk_g)
    for i, nk in enumerate(Nk_g):
        H, ep, _ = bg_qft(-nk); H_rat[i] = H; eps_a[i] = ep
    w_ex = np.maximum(1.0 - eps_a, 0.0) * (H_rat**3) * np.exp(-Nk_g)
    It_sr = trapezoid(w_ex, Nk_g); Is_sr = trapezoid(w_ex / eps_a, Nk_g)
    Om_s_sr = (1.0 / (2.0 * np.pi**3)) * Is_sr
    Om_t_b  = (1.0 / (3.0 * np.pi**3)) * It_sr

    if use_spline and dN0 is None:
        dN_lo = max(-(N_end - 1.5), float(ln_k[0]) - ni_off - 0.5)
        dN_mid_hi = min(6.0, max(3.5, dN_2999 + 1.5))
        if dN_2999 < 0.6:
            dN_hi_fine = max(0.35, 2.5 * dN_2999)
            dN_t = np.concatenate([
                np.linspace(dN_lo, -3.0, 501)[:-1],
                np.linspace(-3.0, -0.35, 501)[:-1],
                np.linspace(-0.35, dN_hi_fine, 701)[:-1],
                np.linspace(dN_hi_fine, dN_mid_hi, 501)[:-1],
                np.linspace(dN_mid_hi, 13.6, 305),
            ])
        else:
            dN_t = np.concatenate([
                np.linspace(dN_lo, -3.0, 501)[:-1],
                np.linspace(-3.0, dN_mid_hi, 1201)[:-1],
                np.linspace(dN_mid_hi, 13.6, 305),
            ])
        vals = np.array([bg_qft(d) for d in dN_t])
        cs_lnH = CubicSpline(dN_t, np.log(vals[:, 0]))
        cs_f1  = CubicSpline(dN_t, 3.0 - vals[:, 1] + vals[:, 2])
        cs_f2  = CubicSpline(dN_t, 3.0 - vals[:, 1])
        def rhs_m(kv):
            def _rhs(dN, y):
                Qr, Qi, Qpr, Qpi, Tr, Ti, Tpr, Tpi = y
                x2 = (kv * np.exp(-dN - float(cs_lnH(dN))))**2
                f1 = float(cs_f1(dN)); f2 = float(cs_f2(dN))
                return [Qpr, Qpi, -f1 * Qpr - x2 * Qr, -f1 * Qpi - x2 * Qi,
                        Tpr, Tpi, -f2 * Tpr - x2 * Tr, -f2 * Tpi - x2 * Ti]
            return _rhs
    elif use_spline and dN0 is not None:
        dN_lo = max(-(N_end - 1.5), float(ln_k[0]) - ni_off - 0.5)
        # Piecewise-smooth spline strictly on [dN_lo, dN0] (never crossing dN0), analytic pure kination for dN >= dN0
        dN_t = np.concatenate([
            np.linspace(dN_lo, -3.0, 401)[:-1],
            np.linspace(-3.0, 0.0, 601)[:-1],
            np.linspace(0.0, dN0, 501),
        ])
        vals = np.array([bg_qft(min(d, dN0 - 1e-13)) if d >= dN0 else bg_qft(d) for d in dN_t])
        cs_lnH = CubicSpline(dN_t, np.log(vals[:, 0]))
        cs_f1  = CubicSpline(dN_t, 3.0 - vals[:, 1] + vals[:, 2])
        cs_f2  = CubicSpline(dN_t, 3.0 - vals[:, 1])
        ln_Hc  = np.log(Hkin_c)
        def rhs_m(kv):
            def _rhs(dN, y):
                Qr, Qi, Qpr, Qpi, Tr, Ti, Tpr, Tpi = y
                if dN >= dN0:
                    x2 = (kv * np.exp(2.0 * dN - ln_Hc))**2
                    return [Qpr, Qpi, -x2 * Qr, -x2 * Qi, Tpr, Tpi, -x2 * Tr, -x2 * Ti]
                x2 = (kv * np.exp(-dN - float(cs_lnH(dN))))**2
                f1 = float(cs_f1(dN)); f2 = float(cs_f2(dN))
                return [Qpr, Qpi, -f1 * Qpr - x2 * Qr, -f1 * Qpi - x2 * Qi,
                        Tpr, Tpi, -f2 * Tpr - x2 * Tr, -f2 * Tpi - x2 * Ti]
            return _rhs
    else:
        def rhs_m(kv):
            def _rhs(dN, y):
                Qr, Qi, Qpr, Qpi, Tr, Ti, Tpr, Tpi = y; H, ep, e2 = bg_qft(dN)
                x = kv / (np.exp(dN) * H)
                return [Qpr, Qpi, -(3.0 - ep + e2) * Qpr - x * x * Qr, -(3.0 - ep + e2) * Qpi - x * x * Qi,
                        Tpr, Tpi, -(3.0 - ep) * Tpr - x * x * Tr, -(3.0 - ep) * Tpi - x * x * Ti]
            return _rhs

    t10_rat = None
    if check_t10:
        H10, _, _ = bg_qft(-10.0); k10 = np.exp(-10.0) * H10
        dNi10 = -14.5; Hi10, _, e2i10 = bg_qft(dNi10); xi10 = k10 / (np.exp(dNi10) * Hi10)
        dNf10 = 0.5 * np.log(35.0 * Hkin_c / k10)
        sm10 = solve_ivp(rhs_m(k10), [dNi10, dNf10],
                         [1.0, 0.0, -(1.0 + 0.5 * e2i10), -xi10, 1.0, 0.0, -1.0, -xi10],
                         method="DOP853", rtol=1e-9, atol=1e-11)
        _, _, _, _, Tr10, Ti10, Tpr10, Tpi10 = sm10.y[:, -1]
        Hf10, _, _ = bg_qft(dNf10); xf10 = k10 / (np.exp(dNf10) * Hf10)
        Om_t10 = (1.0 / (12.0 * np.pi**2)) * (xi10**2 * Hi10**2) * (Tpr10**2 + Tpi10**2 + xf10**2 * (Tr10**2 + Ti10**2))
        t10_rat = Om_t10 / ((1.0 / (6.0 * np.pi)) * xf10 * (2.0 / np.pi**2) * H10**2)

    dNf_floor = max(0.45, min(4.5, dN_2999 + 0.45))
    ds = np.zeros_like(ln_k); dt = np.zeros_like(ln_k)
    ds_hk = np.zeros_like(ln_k); dt_hk = np.zeros_like(ln_k)
    ds_peak = 0.0; dt_peak = 0.0; n_zero_uv = 0; last_idx = len(ln_k) - 1
    for idx, lk in enumerate(ln_k):
        kv = np.exp(lk)
        dNi = max(-(N_end - 2.0), min(-3.5, lk - ni_off))
        Hi, ei, e2i = bg_qft(dNi); x_i = kv / (np.exp(dNi) * Hi)
        dNf = min(13.5, max(dNf_floor, 0.5 * np.log(xf_min * Hkin_c / kv)))
        if use_ds_ic:
            re_add = 1.0 / (1.0 + x_i * x_i); im_v = -x_i * (1.0 - re_add); ic_fac = 1.0 + 1.0 / (x_i * x_i)
            y0 = [1.0, 0.0, -(1.0 + 0.5 * e2i) + re_add, im_v, 1.0, 0.0, -1.0 + re_add, im_v]
        else:
            ic_fac = 1.0
            y0 = [1.0, 0.0, -(1.0 + 0.5 * e2i), -x_i, 1.0, 0.0, -1.0, -x_i]
        if dN0 is not None and dNi < dN0 < dNf:
            s1 = solve_ivp(rhs_m(kv), [dNi, dN0], y0, method="DOP853", rtol=rtol, atol=atol)
            sm = solve_ivp(rhs_m(kv), [dN0, dNf], s1.y[:, -1], method="DOP853", rtol=rtol, atol=atol)
        else:
            sm = solve_ivp(rhs_m(kv), [dNi, dNf], y0, method="DOP853", rtol=rtol, atol=atol)
        Qr, Qi, Qpr, Qpi, Tr, Ti, Tpr, Tpi = sm.y[:, -1]
        Hf, epf, e2f = bg_qft(dNf); xf = kv / (np.exp(dNf) * Hf)
        vQr = Qpr + (1.0 + 0.5 * e2f) * Qr; vQi = Qpi + (1.0 + 0.5 * e2f) * Qi
        vTr = Tpr + Tr; vTi = Tpi + Ti
        vQ = 2.0 * xf**2 * np.exp(2.0 * (dNi - dNf)) * (ei / epf) / ic_fac
        vT = 2.0 * xf**2 * np.exp(2.0 * (dNi - dNf)) / ic_fac
        Os = (1.0 / (8.0 * np.pi**2)) * (x_i**2 * Hi**2 / ei) * ic_fac * (epf / 3.0) * max(vQr**2 + vQi**2 + xf**2 * (Qr**2 + Qi**2) - vQ, 0.0)
        Ot = (1.0 / (12.0 * np.pi**2)) * (x_i**2 * Hi**2) * ic_fac * max(vTr**2 + vTi**2 + xf**2 * (Tr**2 + Ti**2) - vT, 0.0)
        ds[idx] = (Os / xf) * kv * (Hkin_c**(-1.0 / 3.0))
        dt[idx] = (Ot / xf) * kv * (Hkin_c**(-1.0 / 3.0))
        # Exact pure-kination Hankel H_0^(2) Bogoliubov cross-check (zero adiabatic-order residual)
        z_hk = 0.5 * xf; H0_hk = hankel2(0, z_hk); H1_hk = hankel2(1, z_hk)
        vv_hk = np.sqrt(0.5 * np.pi * z_hk) * H0_hk
        vp_hk = np.sqrt(0.5 * np.pi / z_hk) * (0.5 * H0_hk - z_hk * H1_hk)
        W_hk = vv_hk * np.conj(vp_hk) - np.conj(vv_hk) * vp_hk
        fs_hk = np.exp(dNf - dNi) * np.sqrt(epf / ei) * np.sqrt(ic_fac)
        nb_s = abs((vv_hk * ((fs_hk / xf) * (vQr + 1j * vQi)) - vp_hk * (fs_hk * (Qr + 1j * Qi))) / W_hk)**2
        ft_hk = np.exp(dNf - dNi) * np.sqrt(ic_fac)
        nb_t = abs((vv_hk * ((ft_hk / xf) * (vTr + 1j * vTi)) - vp_hk * (ft_hk * (Tr + 1j * Ti))) / W_hk)**2
        ds_hk[idx] = ((1.0 / (6.0 * np.pi**2)) * (xf**3) * (Hf**2) * nb_s) * kv * (Hkin_c**(-1.0 / 3.0))
        dt_hk[idx] = ((2.0 / (6.0 * np.pi**2)) * (xf**3) * (Hf**2) * nb_t) * kv * (Hkin_c**(-1.0 / 3.0))
        if ds[idx] > ds_peak: ds_peak = ds[idx]
        if dt[idx] > dt_peak: dt_peak = dt[idx]
        last_idx = idx
        if early_uv_stop and lk >= 1.0 and ds_peak > 0.0 and dt_peak > 0.0:
            if ds[idx] < 1e-4 * ds_peak and dt[idx] < 1e-4 * dt_peak:
                n_zero_uv += 1
                if n_zero_uv >= 2:
                    break
            else:
                n_zero_uv = 0

    ir_s = 0.0; ir_t = 0.0
    if add_ir_tail:
        mask_ir = (H_rat * np.exp(-Nk_g)) < np.exp(ln_k[0])
        if np.sum(mask_ir) >= 2:
            ir_s = (1.0 / (2.0 * np.pi**3)) * trapezoid((w_ex / eps_a)[mask_ir], Nk_g[mask_ir]) * (Hkin_c**(-1.0 / 3.0))
            ir_t = (1.0 / (3.0 * np.pi**3)) * trapezoid(w_ex[mask_ir], Nk_g[mask_ir]) * (Hkin_c**(-1.0 / 3.0))
    Oq_s = trapezoid(ds[:last_idx + 1], ln_k[:last_idx + 1]) + ir_s
    Oq_t = trapezoid(dt[:last_idx + 1], ln_k[:last_idx + 1]) + ir_t
    Oq_s_hk = trapezoid(ds_hk[:last_idx + 1], ln_k[:last_idx + 1]) + ir_s
    Oq_t_hk = trapezoid(dt_hk[:last_idx + 1], ln_k[:last_idx + 1]) + ir_t
    return {
        "ks": Oq_s / Om_s_sr, "kt": Oq_t / Om_t_b,
        "ks_hk": Oq_s_hk / Om_s_sr, "kt_hk": Oq_t_hk / Om_t_b,
        "R_qft": Oq_s / Oq_t, "R_sr": 1.5 * Is_sr / It_sr,
        "Om_s_sr": Om_s_sr, "Om_t_b": Om_t_b, "Oq_s": Oq_s, "Oq_t": Oq_t,
        "Hkin_c": Hkin_c, "delay": Hkin_c**(-1.0 / 3.0),
        "ks_nodelay": (Oq_s / Om_s_sr) * (Hkin_c**(1.0 / 3.0)),
        "uv_tail": ds[last_idx] / ds_peak if ds_peak > 0 else 0.0,
        "t10_rat": t10_rat, "ds": ds[:last_idx + 1], "dt": dt[:last_idx + 1],
    }

print("\n  1A(ii). Reviewer Counterexample & Grid/Tolerance Convergence Study (tanh gamma=125):")
_gb = 125.0
orig_lk  = np.concatenate([np.linspace(-8.0, -4.0, 5)[:-1], np.linspace(-4.0, 2.2, 22)])
fine_lk  = np.concatenate([np.arange(-10.0, -4.0, 0.5), np.arange(-4.0, 3.01, 0.125)])
ultra_lk = np.concatenate([np.arange(-12.0, -4.0, 0.5), np.arange(-4.0, 3.01, 0.08)])

conv_cache = {}
for alpha_chk, ks_tgt in [(7.0 / 3.0, 0.98), (4.0, 0.76)]:
    s6a = np.sqrt(6.0 * alpha_chk)
    dlnV_t = lambda p, s6a=s6a: -(_gb / s6a) / np.cosh(p / s6a)**2
    Vn_t   = lambda p, s6a=s6a: np.exp(-_gb * (1.0 + np.tanh(p / s6a)))
    phi_st = -0.5 * s6a * np.log(4.0 * _gb * 90.0 / (3.0 * alpha_chk))
    bg_t = build_qi_background(dlnV_t, Vn_t, phi_st)
    r_o = integrate_qft_modes(bg_t, orig_lk,  ni_off=3.8, xf_min=30.0, rtol=1e-8,  atol=1e-10, use_ds_ic=False, add_ir_tail=False, early_uv_stop=True)
    r_f = integrate_qft_modes(bg_t, fine_lk,  ni_off=4.3, xf_min=40.0, rtol=1e-10, atol=1e-12, use_ds_ic=True,  add_ir_tail=False, use_spline=True, early_uv_stop=True)
    r_u = integrate_qft_modes(bg_t, ultra_lk, ni_off=4.8, xf_min=55.0, rtol=1e-11, atol=1e-13, use_ds_ic=True,  add_ir_tail=True,  use_spline=False, early_uv_stop=True)
    conv_cache[round(alpha_chk, 2)] = (bg_t, r_u)
    print(f"    tanh alpha={alpha_chk:.4f} (Hkin_c={bg_t['Hkin_c']:.4f}, delay={bg_t['Hkin_c']**(-1/3):.4f}, dN_2999={bg_t['dN_2999']:.2f}):")
    print(f"      orig  ([-8,2.2], 26pts, rtol=1e-8, 0th IC) : QFT/SR_s={r_o['ks']:.5f}, QFT/Bess_t={r_o['kt']:.5f}, R_qft={r_o['R_qft']:.2f}")
    print(f"      fine  ([-10,3.0],69pts, rtol=1e-10, dS IC) : QFT/SR_s={r_f['ks']:.5f}, QFT/Bess_t={r_f['kt']:.5f}, R_qft={r_f['R_qft']:.2f}")
    print(f"      ultra ([-12,3.0]+IR,104pts,rtol=1e-11,xf=55): QFT/SR_s={r_u['ks']:.5f} (nodel={r_u['ks_nodelay']:.4f}), QFT/Bess_t={r_u['kt']:.5f}, R_qft={r_u['R_qft']:.2f}")
    assert abs(r_o["ks"] - ks_tgt) < 0.005
    assert abs(r_u["ks"] - ks_tgt) < 0.008
    assert r_o["ks"] < 1.0 and r_f["ks"] < 1.0 and r_u["ks"] < 1.0

# Also verify k=2 Palatini PV C^1 curvature-jump UV tail (k^4 |beta_k|^2 = const) vs k=4 UV decay
print("\n  1A(iii). Palatini PV k=2 C^1 Curvature-Jump UV Tail (k^4 |beta_k|^2 = const) vs k=4 UV Decay:")
for k_chk in [2, 4]:
    dlnV_p = lambda phi, k=k_chk: -k / (abs(phi) * (1.0 + abs(phi)**k))
    Vn_p   = lambda phi, k=k_chk: (abs(phi)**k) / (1.0 + abs(phi)**k)
    phi_st = -((100.0 * k_chk * (k_chk + 2.0))**(1.0 / (k_chk + 2.0)))
    bg_p = build_qi_background(dlnV_p, Vn_p, phi_st, zero_after_zero=True)
    lk_uv = np.array([2.0, 3.0, 3.5, 4.0, 4.5])
    r_uv = integrate_qft_modes(bg_p, lk_uv, ni_off=4.5, xf_min=40.0, rtol=1e-10, atol=1e-12, use_ds_ic=True, add_ir_tail=False)
    print(f"    Palatini PV k={k_chk} ds(ln k = 2.0, 3.0, 3.5, 4.0, 4.5): " +
          ", ".join(f"{val:.3e}" for val in r_uv["ds"]))
    if k_chk == 2:
        assert r_uv["ds"][-1] > 0.5 and abs(r_uv["ds"][-1] / r_uv["ds"][1] - 1.0) < 0.05
    else:
        assert r_uv["ds"][-1] == 0.0 and r_uv["ds"][-2] == 0.0

# 1B. Five QI Universality Classes: BOTH Slow-Roll Sharp-Transition Estimates & Converged Mode-Integrated Bounds
def analyze_t1_class(name, dlnV_chi_of_phi, Vn_of_phi, phi_st, sqrt_k_of_phi=None,
                     zero_after_zero=False, run_qft=True, lk_max=3.0, check_t10=False,
                     extra_logT_checks=None, show_inst=False, precomputed_qft=None):
    if run_qft:
        if precomputed_qft is not None:
            bg_data, qft = precomputed_qft
        else:
            bg_data = build_qi_background(dlnV_chi_of_phi, Vn_of_phi, phi_st,
                                          sqrt_k_of_phi=sqrt_k_of_phi, zero_after_zero=zero_after_zero)
            ln_k = np.concatenate([np.arange(-10.0, -4.0, 0.75), np.arange(-4.0, lk_max + 1e-9, 0.20)])
            qft = integrate_qft_modes(bg_data, ln_k, ni_off=4.2, xf_min=35.0, rtol=1e-9, atol=1e-11,
                                      use_ds_ic=True, add_ir_tail=True, check_t10=check_t10,
                                      use_spline=True, early_uv_stop=True)
        N_end = bg_data["N_end"]; phi_end = bg_data["p_e"]; v_end = bg_data["v_e"]
        Hkin_c = bg_data["Hkin_c"]; bg_inf = bg_data["bg_inf"]
        ks, kt, R_qft = qft["ks"], qft["kt"], qft["R_qft"]
    else:
        # Inflation-only background (for SR-sharp-only benchmarks like k=2 UV-divergent or oscillatory Exp-Plateau)
        sqrt_k = (lambda p: 1.0) if sqrt_k_of_phi is None else sqrt_k_of_phi
        v0 = -dlnV_chi_of_phi(phi_st)
        def rhs(N, y):
            phi, v = y; eps = 0.5 * v * v
            if eps >= 2.99:
                return [v / sqrt_k(phi), 0.0]
            return [v / sqrt_k(phi), -(3.0 - eps) * (v + dlnV_chi_of_phi(phi))]
        ev = lambda N, y: 0.5 * y[1]**2 - 1.0; ev.terminal = True; ev.direction = 1
        s1 = solve_ivp(rhs, [0, 300], [phi_st, v0], events=ev, method="DOP853", rtol=1e-11, atol=1e-13)
        N_end = s1.t_events[0][0]; phi_end, v_end = s1.y_events[0][0]
        sd = solve_ivp(rhs, [0, N_end], [phi_st, v0], dense_output=True, method="DOP853", rtol=1e-11, atol=1e-13)
        def bg_inf(Nk):
            p, v = sd.sol(N_end - Nk); ep = 0.5 * v * v
            dv = -(3.0 - ep) * (v + dlnV_chi_of_phi(p))
            return p, v, ep, 2.0 * dv / v, Vn_of_phi(p) / (3.0 - ep)
        Hkin_c = 1.0; qft = None; ks = kt = R_qft = None

    N_avail = min(N_end - 2.0, 72.0)
    _, _, _, _, H2n_e = bg_inf(0.0)
    rho_end_n = 3.0 * H2n_e
    Nk_g = np.linspace(0.0, min(35.0, N_avail), 3501)
    H_rat = np.zeros_like(Nk_g); eps_a = np.zeros_like(Nk_g)
    for i, nk in enumerate(Nk_g):
        _, _, ep, _, h2n = bg_inf(nk)
        H_rat[i] = np.sqrt(h2n / H2n_e); eps_a[i] = ep
    w_ex = np.maximum(1.0 - eps_a, 0.0) * (H_rat**3) * np.exp(-Nk_g)
    It_f = trapezoid(w_ex, Nk_g); Is_f = trapezoid(w_ex / eps_a, Nk_g)
    R_st = 1.5 * (Is_f / It_f)

    def eval_T(logT, use_qft=False):
        Tm = (10.0**logT) / MPL_GEV
        rr = (np.pi**2 / 30.0) * G_STAR_REH * Tm**4
        dN_h = ((1.0 / 3.0) * np.log(Hkin_c)) if use_qft else 0.0
        def res(Ns):
            _, _, ep, _, h2n = bg_inf(Ns)
            M4 = A_S_OBS * 8.0 * np.pi**2 * ep / h2n
            return Ns - (np.log(np.sqrt(M4 * h2n) / K_PIVOT_MPL) + (1.0 / 6.0) * np.log(rr / (M4 * rho_end_n))
                         - dN_h + np.log(T0_MPL / Tm) + (1.0 / 3.0) * np.log(G_S_0 / G_S_REH))
        Ns = brentq(res, 45.0, N_avail)
        _, _, ep, e2, h2n = bg_inf(Ns)
        M4 = A_S_OBS * 8.0 * np.pi**2 * ep / h2n
        He = np.sqrt(M4 * H2n_e)
        Nkin = (1.0 / 6.0) * np.log((M4 * rho_end_n) / rr)
        Nkin_true = Nkin + dN_h
        ns = 1.0 - 2.0 * ep - e2; r = 16.0 * ep
        mask = (H_rat * np.exp(-Nk_g)) >= np.exp(-2.0 * Nkin)
        It = trapezoid(w_ex[mask], Nk_g[mask])
        Is = trapezoid((w_ex / eps_a)[mask], Nk_g[mask])
        dNt_sr = C_NEFF * (1.0 / (6.0 * np.pi)) * (2.0 / np.pi**2) * (He**2) * np.exp(2.0 * Nkin) * It
        dNs_sr = C_NEFF * (4.0 / np.pi) * (1.0 / (8.0 * np.pi**2)) * (He**2) * np.exp(2.0 * Nkin) * Is
        dNt = (kt * dNt_sr) if use_qft else dNt_sr
        dNs = (ks * dNs_sr) if use_qft else dNs_sr
        dNt_FT = FT_COEFF * (He**2) * np.exp(2.0 * Nkin)
        return Ns, Nkin, ns, r, dNt, dNs, dNt + dNs, dNt_FT, He, M4, Nkin_true

    def eval_inst():
        def res_i(Ns):
            _, _, ep, _, h2n = bg_inf(Ns)
            M4 = A_S_OBS * 8.0 * np.pi**2 * ep / h2n
            Tm_i = (30.0 * M4 * rho_end_n / (np.pi**2 * G_STAR_REH))**0.25
            return Ns - (np.log(np.sqrt(M4 * h2n) / K_PIVOT_MPL) + np.log(T0_MPL / Tm_i)
                         + (1.0 / 3.0) * np.log(G_S_0 / G_S_REH))
        Ns_i = brentq(res_i, 45.0, N_avail)
        _, _, ep, e2, h2n = bg_inf(Ns_i)
        M4_i = A_S_OBS * 8.0 * np.pi**2 * ep / h2n
        logT_i = np.log10(MPL_GEV * (30.0 * M4_i * rho_end_n / (np.pi**2 * G_STAR_REH))**0.25)
        return Ns_i, 1.0 - 2.0 * ep - e2, 16.0 * ep, logT_i

    lt_t   = brentq(lambda lt: np.log(eval_T(lt, False)[4] / DLIM_CMBSPA),   3.0, 13.0)
    lt_p   = brentq(lambda lt: np.log(eval_T(lt, False)[6] / DLIM_PACT_DHE), 3.0, 13.0)
    lt_spa = brentq(lambda lt: np.log(eval_T(lt, False)[6] / DLIM_CMBSPA),   3.0, 13.0)
    rt, rp, rs = eval_T(lt_t, False), eval_T(lt_p, False), eval_T(lt_spa, False)
    z_pact = (rp[2] - NS_PACT_LB[0])  / NS_PACT_LB[1]
    z_spad = (rs[2] - NS_SPA_DESI[0]) / NS_SPA_DESI[1]
    z_spa  = (rs[2] - NS_SPA[0])      / NS_SPA[1]

    lt_q_spa = lt_q_p = qs = qp = zq_pact = zq_spad = zq_spa = None
    if run_qft:
        lt_q_p   = brentq(lambda lt: np.log(eval_T(lt, True)[6] / DLIM_PACT_DHE), 3.0, 13.0)
        lt_q_spa = brentq(lambda lt: np.log(eval_T(lt, True)[6] / DLIM_CMBSPA),   3.0, 13.0)
        qp, qs = eval_T(lt_q_p, True), eval_T(lt_q_spa, True)
        zq_pact = (qp[2] - NS_PACT_LB[0])  / NS_PACT_LB[1]
        zq_spad = (qs[2] - NS_SPA_DESI[0]) / NS_SPA_DESI[1]
        zq_spa  = (qs[2] - NS_SPA[0])      / NS_SPA[1]

    inst_res = eval_inst()
    if show_inst:
        ni, nsi, ri, _ = inst_res
        print(f"  {name:34s} | inst(w=1/3): N*={ni:5.2f} ns={nsi:.4f} r={ri:.4f} | "
              f"stiff-cap(SR-sharp SPA): N*<={rs[0]:5.2f} ns<={rs[2]:.4f} r={rs[3]:.4f}")
    elif run_qft:
        t10_str = f" [t10/Bess={qft['t10_rat']:.4f}]" if check_t10 else ""
        print(f"  {name:30s} | Hc={Hkin_c:4.2f} ks={ks:6.3f} kt={kt:5.3f} uv={qft['uv_tail']:.1e}{t10_str}")
        print(f"    SR-sharp : R={R_st:5.1f} | T-only: logT>={lt_t:4.2f} ns<={rt[2]:.4f} | "
              f"S+T(SPA): logT>={lt_spa:4.2f} N*<={rs[0]:5.2f} Nkin<={rs[1]:5.2f} ns<={rs[2]:.4f} r={rs[3]:.4f} [z:{z_pact:+5.2f},{z_spad:+5.2f},{z_spa:+5.2f}]")
        print(f"    QFT-mode : R={R_qft:7.1f} | S+T(SPA): logT>={lt_q_spa:4.2f} N*<={qs[0]:5.2f} "
              f"Nkin<={qs[1]:5.2f}(tr={qs[10]:5.2f}) ns<={qs[2]:.4f} r={qs[3]:.4f} [z:{zq_pact:+5.2f},{zq_spad:+5.2f},{zq_spa:+5.2f}]")
    else:
        print(f"  {name:30s} | SR-sharp ONLY (C^1 UV jump at phi=0):")
        print(f"    SR-sharp : R={R_st:5.1f} | T-only: logT>={lt_t:4.2f} ns<={rt[2]:.4f} | "
              f"S+T(SPA): logT>={lt_spa:4.2f} N*<={rs[0]:5.2f} Nkin<={rs[1]:5.2f} ns<={rs[2]:.4f} r={rs[3]:.4f} [z:{z_pact:+5.2f},{z_spad:+5.2f},{z_spa:+5.2f}]")

    extra_sr  = {lt_c: eval_T(lt_c, False) for lt_c in (extra_logT_checks or [])}
    extra_qft = {lt_c: eval_T(lt_c, True)  for lt_c in (extra_logT_checks or [])} if run_qft else {}
    return {
        "R_st": R_st, "R_qft": R_qft, "ks": ks, "kt": kt, "Hkin_c": Hkin_c, "qft": qft,
        "lt_t": lt_t, "lt_p": lt_p, "lt_spa": lt_spa, "lt_q_spa": lt_q_spa, "lt_q_p": lt_q_p,
        "rt": rt, "rp": rp, "rs": rs, "qs": qs, "qp": qp, "inst": inst_res, "eval_T": eval_T,
        "phi_end": phi_end, "v_end": v_end, "rho_end_n": rho_end_n,
        "z_pact": z_pact, "z_spad": z_spad, "z_spa": z_spa,
        "zq_pact": zq_pact, "zq_spad": zq_spad, "zq_spa": zq_spa,
        "extra": extra_sr, "extra_qft": extra_qft,
    }

print("\n  1B. Slow-Roll Sharp-Transition Estimates vs Converged Mode-Integrated Bounds Across 5 QI Classes:", flush=True)
t1_results = {}
gamma_b = 125.0
for alpha, lkm, chk10 in [(0.1, 4.0, False), (1.0 / 3.0, 3.5, False), (1.0, 3.0, True), (7.0 / 3.0, 3.0, False), (4.0, 3.0, False)]:
    s6a = np.sqrt(6.0 * alpha)
    dlnV = lambda phi, s6a=s6a: -(gamma_b / s6a) / np.cosh(phi / s6a)**2
    Vn   = lambda phi, s6a=s6a: np.exp(-gamma_b * (1.0 + np.tanh(phi / s6a)))
    phi_st = -0.5 * s6a * np.log(4.0 * gamma_b * 90.0 / (3.0 * alpha))
    t1_results[f"tanh_{alpha:.2f}"] = analyze_t1_class(
        f"tanh alpha={alpha:.3f} (2605/2612)", dlnV, Vn, phi_st, lk_max=lkm, check_t10=chk10,
        precomputed_qft=conv_cache.get(round(alpha, 2)))

lam_b = 0.8
for phi0, lkm, chk10, ex in [(0.02, 5.8, False, [7.0, 9.0]), (0.15, 4.2, False, [7.0, 9.0]),
                             (0.40, 3.5, True, [8.0]), (1.00, 3.0, False, [8.0])]:
    dlnV = lambda phi, phi0=phi0: -gamma_b * (phi0**2) / ((phi**2 + phi0**2)**1.5) - 0.5 * lam_b * (1.0 + phi / np.sqrt(phi**2 + phi0**2))
    Vn   = lambda phi, phi0=phi0: np.exp(-gamma_b * (1.0 + phi / np.sqrt(phi**2 + phi0**2)) - 0.5 * lam_b * (phi + np.sqrt(phi**2 + phi0**2)))
    phi_st = -((4.0 * 110.0 * gamma_b * phi0**2)**0.25)
    t1_results[f"alg_{phi0:.2f}"] = analyze_t1_class(
        f"Alg-Sigmoid p=3 phi0={phi0:.2f}", dlnV, Vn, phi_st, lk_max=lkm, check_t10=chk10, extra_logT_checks=ex)

# NMC Exponential integrated directly in Jordan-frame phi (viable kination window f0 < sqrt(2/3) = 0.8165)
for f0, lkm in [(0.1, 4.2), (0.2, 3.8), (0.3, 3.5)]:
    def J_f(phi, f0=f0):
        u = np.exp(-np.clip(phi / f0, -100, 100))
        return np.sqrt((1.0 / (1.0 + u)) * (1.0 + 1.5 / (f0**2) * u * u / (1.0 + u)))
    dlnV_nmc = lambda phi, f0=f0: -(2.0 / f0) / (1.0 + np.exp(-np.clip(phi / f0, -100, 100))) / J_f(phi, f0)
    Vn_nmc   = lambda phi, f0=f0: (1.0 + np.exp(np.clip(phi / f0, -100, 100)))**(-2)
    phi_tgt = brentq(lambda p: 0.5 * f0 * (-p) + 0.75 * np.exp(-p / f0) - 95.0, -20.0 * f0, -0.01)
    t1_results[f"nmc_{f0:.1f}"] = analyze_t1_class(
        f"NMC Exp f0={f0:.1f} (2608.05079)", dlnV_nmc, Vn_nmc, phi_tgt, sqrt_k_of_phi=lambda p, f0=f0: J_f(p, f0), lk_max=lkm)

# Exact Metric-Affine Holst Quasi-Pole (arXiv:2603.15776 Eqs. 5 & 7, Table 1, delta_beta=70)
for pp, kap in [(5.1, 24.937), (10.4, 12.224)]:
    d_b = 70.0; xi_h = -np.sqrt(1.0 + 4.0 * d_b**4) / (2.0 * pp**2)
    def sk_h(phi, xi_h=xi_h, d_b=d_b):
        return np.sqrt(1.0 + 24.0 * (xi_h**2) * (phi**2) / (1.0 + 4.0 * (d_b**2 + xi_h * phi**2)**2))
    dlnV_h = lambda phi, kap=kap, sk=sk_h: -kap / sk(phi)
    Vn_h   = lambda phi, kap=kap, pp=pp: np.exp(np.clip(-kap * (phi + pp), -700.0, 50.0))
    phi_st_h = -pp + 0.0003
    t1_results[f"holst_{pp:.1f}"] = analyze_t1_class(
        f"Holst QP phi_p={pp:4.1f} (2603.15776)", dlnV_h, Vn_h, phi_st_h, sqrt_k_of_phi=sk_h, lk_max=3.0)

# Palatini F(R,X) Peebles-Vilenkin (arXiv:2503.21610): k=2 (SR-sharp only due to C^1 UV jump), k=4,8 (UV-finite QFT)
dlnV_p2 = lambda phi: -2.0 / (abs(phi) * (1.0 + abs(phi)**2))
Vn_p2   = lambda phi: (abs(phi)**2) / (1.0 + abs(phi)**2)
t1_results["pal_2"] = analyze_t1_class("Palatini PV k=2 ps=1.0", dlnV_p2, Vn_p2, -((100.0 * 8.0)**0.25), run_qft=False)

for k_pow, ps, lkm, key in [(4, 0.3, 4.5, "pal4_0.3"), (4, 1.0, 3.8, "pal_4"),
                            (4, 3.0, 3.2, "pal4_3.0"), (4, 6.0, 3.0, "pal4_6.0"), (8, 1.0, 4.5, "pal_8")]:
    dlnV = lambda phi, k=k_pow, ps=ps: -k * (ps**k) / (abs(phi) * (ps**k + abs(phi)**k))
    Vn   = lambda phi, k=k_pow, ps=ps: (abs(phi)**k) / (ps**k + abs(phi)**k)
    phi_st = -((100.0 * k_pow * (k_pow + 2.0) * (ps**k_pow))**(1.0 / (k_pow + 2.0)))
    t1_results[key] = analyze_t1_class(
        f"Palatini PV k={k_pow} ps={ps:.1f}", dlnV, Vn, phi_st, zero_after_zero=True, lk_max=lkm)

# Assertions on 1A/1B:
assert abs(t1_results["tanh_1.00"]["qft"]["t10_rat"] - 1.0) < 0.03
assert abs(t1_results["alg_0.40"]["qft"]["t10_rat"] - 1.0) < 0.03
assert t1_results["tanh_2.33"]["ks"] < 1.0 and abs(t1_results["tanh_2.33"]["ks"] - 0.982) < 0.01
assert t1_results["tanh_4.00"]["ks"] < 1.0 and abs(t1_results["tanh_4.00"]["ks"] - 0.764) < 0.01
assert t1_results["pal4_6.0"]["ks"] < 1.0  and abs(t1_results["pal4_6.0"]["ks"] - 0.959) < 0.01
assert t1_results["tanh_0.10"]["R_st"] > 55.0 and t1_results["alg_0.02"]["R_st"] > 135.0 and t1_results["pal_8"]["R_st"] > 180.0
for k_key, val in t1_results.items():
    if val["qft"] is not None:
        assert val["qft"]["uv_tail"] < 1e-3, f"UV tail not converged on {k_key}: {val['qft']['uv_tail']}"
        assert val["R_qft"] > val["R_st"], f"R_qft <= R_st on {k_key}"
        hk_rel = abs(val["qft"]["ks_hk"] / val["ks"] - 1.0)
        hkt_rel = abs(val["qft"]["kt_hk"] / val["kt"] - 1.0)
        assert hk_rel < 1.5e-3, f"Hankel vs 0th-adiabatic scalar mismatch on {k_key}: {hk_rel:.4e}"
        assert hkt_rel < 3e-3, f"Hankel vs 0th-adiabatic tensor mismatch on {k_key}: {hkt_rel:.4e}"
_max_hk_rel  = max(abs(v["qft"]["ks_hk"] / v["ks"] - 1.0) for v in t1_results.values() if v["qft"] is not None)
_max_hkt_rel = max(abs(v["qft"]["kt_hk"] / v["kt"] - 1.0) for v in t1_results.values() if v["qft"] is not None)
print(f"    Hankel H_0^(2) Bogoliubov cross-check (all 19 UV-finite models): max |ks_hk/ks-1|={_max_hk_rel:.2e}, max |kt_hk/kt-1|={_max_hkt_rel:.2e} (EXACT!)")
for a_key in ["tanh_0.10", "tanh_0.33", "tanh_1.00", "tanh_2.33", "tanh_4.00"]:
    assert t1_results[a_key]["z_pact"] < -2.05 and t1_results[a_key]["zq_pact"] < -2.10

# 1C. Audit of arXiv:2612.31547 Table 1 (both SR sharp-transition AND mode-integrated QFT)
print("\n  1C. arXiv:2612.31547 Table 1 Audit (SR sharp-transition: 3/6 excluded; mode-integrated QFT: 4/6 excluded):")
for phi0, lt_row, tab1_gw in [(0.02, 7.0, "0.014"), (0.02, 9.0, "<1e-4"),
                              (0.15, 7.0, "0.079"), (0.15, 9.0, "0.0002"),
                              (0.40, 8.0, "0.0046"), (1.00, 8.0, "0.0026")]:
    r_sr  = t1_results[f"alg_{phi0:.2f}"]["extra"][lt_row]
    r_qft = t1_results[f"alg_{phi0:.2f}"]["extra_qft"][lt_row]
    om_end = t1_results[f"alg_{phi0:.2f}"]["qft"]["Oq_s"] * (r_qft[8]**2) * (t1_results[f"alg_{phi0:.2f}"]["Hkin_c"]**(-2.0 / 3.0))
    st_sr  = "EXCLUDED" if r_sr[6]  > DLIM_CMBSPA else "survives"
    st_qft = "EXCLUDED" if r_qft[6] > DLIM_CMBSPA else "survives"
    print(f"    Model II phi0={phi0:4.2f}, logT={lt_row:.1f}: dNeff_t(FT)={r_sr[7]:.4f} (Tab1:{tab1_gw:6s}) | "
          f"SR tot={r_sr[6]:7.4f} ({st_sr:8s}) | QFT tot={r_qft[6]:9.4f} ({st_qft:8s}) [Om_s(end)={om_end:.2e}]")

assert t1_results["alg_0.02"]["extra"][7.0][6] > DLIM_CMBSPA
assert t1_results["alg_0.02"]["extra"][9.0][6] < DLIM_CMBSPA and t1_results["alg_0.02"]["extra_qft"][9.0][6] > DLIM_CMBSPA
assert t1_results["alg_0.15"]["extra"][7.0][6] > DLIM_CMBSPA
assert t1_results["alg_0.15"]["extra_qft"][9.0][6] < DLIM_CMBSPA
assert t1_results["alg_0.40"]["extra"][8.0][6] > DLIM_PACT_DHE and t1_results["alg_0.40"]["extra_qft"][8.0][6] > DLIM_PACT_DHE
assert t1_results["alg_1.00"]["extra"][8.0][6] < DLIM_CMBSPA and t1_results["alg_1.00"]["extra_qft"][8.0][6] < DLIM_CMBSPA

# 1D. Full Inflation-to-z=0 Late-Time Evolution & DESI DR2 + CMB Audit for Palatini F(R,X) PV k=q=4
print("\n  1D. Palatini F(R,X) Peebles-Vilenkin k=q=4 (2503.21610) Late-Time DE & DESI DR2 + CMB Audit:", flush=True)

def palatini_inv_pow_profile(phi_F, q=4):
    def inv_res(p):
        ob, obc, V_F_h2 = p
        z_star, r_star = r_star_cal(ob, obc)
        dN_in = -np.log(5001.0)
        def rhs(dN, y):
            phi, v, D = y; a = np.exp(dN)
            Vh2 = V_F_h2 * (phi_F / phi)**q
            dln = -q / phi
            nu = a**(-4) * np.sqrt((OMEGA_NU0 * a)**2 + OM_NU_REL1**2)
            h2mr = obc * a**(-3) + OM_R_2NU * a**(-4) + nu
            pnu3 = (OM_NU_REL1**2) * a**(-8) / nu
            v2 = min(v * v, 5.999999); E2 = (h2mr + Vh2) / (1.0 - v2 / 6.0)
            HpH = -0.5 * (3.0 * obc * a**(-3) + 4.0 * OM_R_2NU * a**(-4) + 3.0 * nu + pnu3 + E2 * v2) / E2
            return [v, -(3.0 + HpH) * v - (3.0 * Vh2 / E2) * dln, (C_KMS / 100.0) * np.exp(-dN) / np.sqrt(E2)]
        dN_ev = sorted(set([-np.log(1.0 + z) for z in list(DESI_Z) + [z_star, 0.5]] + [0.0]))
        sol = solve_ivp(rhs, [dN_in, 0.0], [phi_F, 0.0, 0.0], t_eval=dN_ev, method="LSODA", rtol=1e-9, atol=1e-12)
        idx = {t: i for i, t in enumerate(sol.t)}; D0 = sol.y[2, -1]
        def E100(dNk):
            i = idx[dNk]; ph, vv = sol.y[0, i], sol.y[1, i]; a = np.exp(dNk)
            Vh2 = V_F_h2 * (phi_F / ph)**q
            h2mr = obc * a**(-3) + OM_R_2NU * a**(-4) + a**(-4) * np.sqrt((OMEGA_NU0 * a)**2 + OM_NU_REL1**2)
            E2 = (h2mr + Vh2) / (1.0 - vv * vv / 6.0)
            return np.sqrt(E2), Vh2, E2 * (vv * vv / 6.0), ph
        E0, V0h2, K0h2, _ = E100(0.0)
        w0 = (K0h2 - V0h2) / (K0h2 + V0h2)
        _, V05, K05, _ = E100(-np.log(1.5))
        wa = 3.0 * ((K05 - V05) / (K05 + V05) - w0)
        Om_de0 = (K0h2 + V0h2) / (E0**2)
        rd = r_d_2503(ob, obc)
        pred = np.zeros(13)
        for i, (z, k) in enumerate(zip(DESI_Z, DESI_KIND)):
            dNk = -np.log(1.0 + z); dm = D0 - sol.y[2, idx[dNk]]; Ez, _, _, _ = E100(dNk); dh = (C_KMS / 100.0) / Ez
            pred[i] = ((z * dm**2 * dh)**(1.0 / 3.0) if k == "DV_over_rs" else (dm if k == "DM_over_rs" else dh)) / rd
        rb = L_DESI_INV @ (pred - DESI_VAL)
        rc = L_CMB_INV @ (np.array([r_star / (D0 - sol.y[2, idx[-np.log(1.0 + z_star)]]), ob, obc]) - CMB_MU)
        return np.concatenate([rb, rc]), w0, wa, Om_de0, E0, V_F_h2
    ls = least_squares(lambda p: inv_res(p)[0], [OB_FID, OBC_FID, 0.326],
                       bounds=([0.019, 0.12, 0.10], [0.025, 0.17, 5.0]), diff_step=1e-4, xtol=1e-7, ftol=1e-7)
    rv, w0, wa, Om_de0, h_eff, VFh2 = inv_res(ls.x)
    c2 = float(np.dot(rv, rv))
    return c2, c2 - CHI2_LCDM, w0, wa, Om_de0, h_eff, VFh2

phi_F_crit_pal = brentq(lambda pf: palatini_inv_pow_profile(pf, 4)[1] - 4.0, 3.0, 5.0, xtol=1e-3)
c2_pc, dc2_pc, w0_pc, wa_pc, om_pc, h_pc, vfh_pc = palatini_inv_pow_profile(phi_F_crit_pal, 4)
print(f"    2-sigma (dchi2=+4.0) freeze-out floor (q=4): phi_F_crit = {phi_F_crit_pal:.4f} M_Pl "
      f"(cf. 2503.21610 Tab.1: 4.01 M_Pl) | w0={w0_pc:.4f}, wa_eff={wa_pc:.4f}, OmDE0={om_pc:.4f}, h={h_pc:.4f}")
assert abs(phi_F_crit_pal - 3.962) < 0.01

pf_kin0 = np.sqrt(6.0) * np.arcsinh(1.0)
_, dc_kin0, w0_kin0, wa_kin0, _, _, _ = palatini_inv_pow_profile(pf_kin0, 4)
print(f"    Universal kination-onset instant reheating (rho_r=rho_phi at phi=0): phi_F={pf_kin0:.4f} M_Pl, w0={w0_kin0:.4f}, wa={wa_kin0:.4f}, dchi2={dc_kin0:+.2f} (EXCLUDED!)")
assert dc_kin0 > 40.0

for ps, key in [(0.3, "pal4_0.3"), (1.0, "pal_4"), (3.0, "pal4_3.0"), (6.0, "pal4_6.0")]:
    res_p = t1_results[key]
    phi_end, v_end, rho_end_n = res_p["phi_end"], res_p["v_end"], res_p["rho_end_n"]
    dlnV_p = lambda phi, ps=ps: -4.0 * (ps**4) / (abs(phi) * (ps**4 + abs(phi)**4))
    Vn_p   = lambda phi, ps=ps: (abs(phi)**4) / (ps**4 + abs(phi)**4)
    def run_early_pal(lrr0):
        rr0 = np.exp(lrr0)
        v0 = v_end * np.sqrt(rho_end_n / (rho_end_n + rr0))
        def rhs(dN, y):
            phi, v = y; Vnrm = Vn_p(phi) if phi < 0.0 else 0.0
            Vp = (Vnrm * dlnV_p(phi)) if phi < -1e-7 else 0.0
            rr = rr0 * np.exp(-4.0 * dN); v2 = min(v * v, 5.999999)
            H2 = (Vnrm + rr) / (3.0 - 0.5 * v2); HpH = -0.5 * ((4.0 / 3.0) * rr + H2 * v2) / H2
            return [v, -(3.0 + HpH) * v - Vp / H2]
        def ev_eq(dN, y):
            phi, v = y; Vnrm = Vn_p(phi) if phi < 0.0 else 0.0
            rr = rr0 * np.exp(-4.0 * dN); v2 = min(v * v, 5.999999)
            H2 = (Vnrm + rr) / (3.0 - 0.5 * v2)
            return rr - (0.5 * H2 * v2 + Vnrm)
        ev_eq.direction = 1
        Nmax = max(25.0, 0.5 * max(0.0, np.log(rho_end_n) - lrr0) + 22.0)
        sol = solve_ivp(rhs, [0.0, Nmax], [phi_end, v0], events=ev_eq, method="DOP853", rtol=1e-10, atol=1e-12)
        if len(sol.t_events[0]) == 0:
            return sol.y[0, -1], rr0
        return sol.y[0, -1], rr0 * np.exp(-4.0 * sol.t_events[0][0])

    lt_min_sr  = res_p["lt_spa"]
    lt_min_qft = res_p["lt_q_spa"]
    lt_inst = res_p["inst"][3]
    lrr_crit = brentq(lambda l: run_early_pal(l)[0] - phi_F_crit_pal, np.log(rho_end_n) - 15.0, np.log(0.999 * rho_end_n), xtol=1e-5)
    pf_c, rho_eq_c_n = run_early_pal(lrr_crit)
    lt_max = brentq(lambda lt: np.log((np.pi**2 / 30.0) * G_STAR_REH * ((10.0**lt) / MPL_GEV)**4 / (res_p["eval_T"](lt, True)[9] * rho_eq_c_n)), 12.0, 15.5, xtol=1e-4)

    # Mode-integrated S+T ceiling, interior logT=9.0 (both SR & QFT dNeff), DE ceiling, and prompt reheating
    ev_lo = res_p["eval_T"](lt_min_qft, True); M4_lo = ev_lo[9]; lam_lo = (M4_lo / (ps**4))**0.25
    rho_lo_n = (np.pi**2 / 30.0) * G_STAR_REH * ((10.0**lt_min_qft) / MPL_GEV)**4 / M4_lo
    lrr_lo = brentq(lambda l: np.log(run_early_pal(l)[1] / rho_lo_n), np.log(rho_end_n) - 30.0, np.log(rho_end_n) - 8.0, xtol=1e-5)
    pf_lo, _ = run_early_pal(lrr_lo)
    _, dc_lo, w0_lo, wa_lo, om_lo, _, vfh_lo = palatini_inv_pow_profile(pf_lo, 4)
    M_lo = MPL_GEV * (vfh_lo * 3.0 * H100_MPL**2 * pf_lo**4 / lam_lo**4)**(1.0 / 8.0)

    ev_9_sr  = res_p["eval_T"](9.0, False)
    ev_9_qft = res_p["eval_T"](9.0, True); M4_9 = ev_9_qft[9]; lam_9 = (M4_9 / (ps**4))**0.25
    rho_9_n = (np.pi**2 / 30.0) * G_STAR_REH * (1e9 / MPL_GEV)**4 / M4_9
    lrr_9 = brentq(lambda l: np.log(run_early_pal(l)[1] / rho_9_n), np.log(rho_end_n) - 25.0, np.log(rho_end_n) - 5.0, xtol=1e-5)
    pf_9, _ = run_early_pal(lrr_9)
    _, dc_9, w0_9, wa_9, om_9, _, vfh_9 = palatini_inv_pow_profile(pf_9, 4)
    M_9 = MPL_GEV * (vfh_9 * 3.0 * H100_MPL**2 * pf_9**4 / lam_9**4)**(1.0 / 8.0)
    zp9 = (ev_9_qft[2] - NS_PACT_LB[0]) / NS_PACT_LB[1]
    zsd9 = (ev_9_qft[2] - NS_SPA_DESI[0]) / NS_SPA_DESI[1]
    zs9 = (ev_9_qft[2] - NS_SPA[0]) / NS_SPA[1]

    ev_m = res_p["eval_T"](lt_max, True); M4_m = ev_m[9]; lam_m = (M4_m / (ps**4))**0.25
    M_max = MPL_GEV * (vfh_pc * 3.0 * H100_MPL**2 * phi_F_crit_pal**4 / lam_m**4)**(1.0 / 8.0)

    pf_inst, _ = run_early_pal(np.log(rho_end_n))
    _, dc_inst, w0_inst, wa_inst, _, _, _ = palatini_inv_pow_profile(pf_inst, 4)
    print(f"    phi_s={ps:3.1f}: viable logT QFT:[{lt_min_qft:.2f}, {lt_max:.2f}] ({lt_max-lt_min_qft:.2f} dec) | SR:[{lt_min_sr:.2f}, {lt_max:.2f}] ({lt_max-lt_min_sr:.2f} dec; inst={lt_inst:.2f})")
    print(f"      QFT ceil ({lt_min_qft:.2f}): phi_F={pf_lo:5.2f}, w0={w0_lo:.4f}, wa={wa_lo:.4f}, OmDE0={om_lo:.4f}, dchi2={dc_lo:+.4f}, M={M_lo:.2e} GeV")
    print(f"      Interior ( 9.00): dNeff_QFT={ev_9_qft[6]:.2e} (SR={ev_9_sr[6]:.2e}), ns={ev_9_qft[2]:.4f} [PACT={zp9:+.2f}, SPAD={zsd9:+.2f}, SPA={zs9:+.2f}], r={ev_9_qft[3]:.4f}, "
          f"phi_F={pf_9:5.2f}, w0={w0_9:.4f}, dchi2={dc_9:+.4f}, M={M_9:.2e} GeV")
    print(f"      DE  ceil ({lt_max:.2f}): Nkin={ev_m[1]:4.2f}, ns={ev_m[2]:.4f}, phi_F={pf_c:5.2f}, w0={w0_pc:.4f}, dchi2=+4.00, M={M_max:.2e} GeV")
    print(f"      Inst reh ({lt_inst:.2f}): phi_F={pf_inst:5.2f}, w0={w0_inst:.4f}, dchi2={dc_inst:+.2f} (EXCLUDED!)")
    assert lt_max - lt_min_qft > 5.7 and dc_lo < 0.02 and dc_9 < 0.02 and ev_9_qft[6] < 0.06 and dc_inst > 15.0

# Complete unbroken inflation-exit -> reheating -> BBN (z=1e9) -> CMB (z=1090) -> z=0 check at phi_s=1.0
print("    Unbroken inflation-exit -> BBN -> CMB -> z=0 verification (Palatini k=q=4, phi_s=1.0):")
res_p1 = t1_results["pal_4"]
phi_end1, v_end1, rho_end_n1 = res_p1["phi_end"], res_p1["v_end"], res_p1["rho_end_n"]
M4_1 = res_p1["qs"][9]; alpha_1 = 1.0 / (8.0 * M4_1); lam_1 = M4_1**0.25
rho_end_1 = M4_1 * rho_end_n1
for logT_u in [res_p1["lt_q_spa"], 9.0, 11.0, 13.0, 14.0]:
    rho_reh_tgt = (np.pi**2 / 30.0) * G_STAR_REH * ((10.0**logT_u) / MPL_GEV)**4
    def run_to_reh_u(lrr0):
        rr0 = np.exp(lrr0)
        v0 = v_end1 * np.sqrt(rho_end_1 / (rho_end_1 + rr0))
        def rhs(N, y):
            phi, v = y
            V = (M4_1 * (abs(phi)**4) / (1.0 + abs(phi)**4)) if phi < 0.0 else 0.0
            Vp = (V * (-4.0 / (abs(phi) * (1.0 + abs(phi)**4)))) if phi < -1e-7 else 0.0
            rr = rr0 * np.exp(-4.0 * N); v2 = min(v * v, 5.999999)
            H2 = (V + rr) / (3.0 - 0.5 * v2); HpH = -0.5 * ((4.0 / 3.0) * rr + H2 * v2) / H2
            return [v, -(3.0 + HpH) * v - Vp / H2]
        def ev_r(N, y):
            phi, v = y; V = (M4_1 * (abs(phi)**4) / (1.0 + abs(phi)**4)) if phi < 0.0 else 0.0
            rr = rr0 * np.exp(-4.0 * N); v2 = min(v * v, 5.999999)
            H2 = (V + rr) / (3.0 - 0.5 * v2); return rr - (0.5 * H2 * v2 + V)
        ev_r.terminal = True; ev_r.direction = 1
        s = solve_ivp(rhs, [0, 50], [phi_end1, v0], events=ev_r, method="DOP853", rtol=1e-10, atol=1e-12)
        if len(s.t_events[0]) == 0: return None
        Nr = s.t_events[0][0]
        return Nr, rr0 * np.exp(-4.0 * Nr), s.y_events[0][0]
    est = np.log(rho_end_1) + (1.0 / 3.0) * np.log(rho_reh_tgt / rho_end_1)
    lrr_s = brentq(lambda x: np.log(run_to_reh_u(x)[1] / rho_reh_tgt), est - 4.0, min(est + 4.0, np.log(0.99 * rho_end_1)), xtol=1e-6)
    Nr_u, rr_eq_u, (pr_u, vr_u) = run_to_reh_u(lrr_s)
    Treh_u = MPL_GEV * (30.0 * rr_eq_u / (np.pi**2 * G_STAR_REH))**0.25
    dN0_u = np.log(Treh_u / T0_GEV) + (1.0 / 3.0) * np.log(G_STAR_REH / G_S_0)
    phi_F_est = max(pr_u + np.sqrt(6.0) * np.arcsinh(1.0), 0.5)
    M_est = (RHO_DE0_MPL * (phi_F_est**4) / lam_1**4)**(1.0 / 8.0)
    def run_late_u(logM):
        M_m = np.exp(logM)
        def U_and_dU(phi):
            if phi <= 0.0:
                V = (lam_1**4) * (phi**4 + M_m**4); Vp = 4.0 * (lam_1**4) * (phi**3)
            else:
                d = phi**4 + M_m**4; V = (lam_1**4) * (M_m**8) / d; Vp = -4.0 * (lam_1**4) * (M_m**8) * (phi**3) / (d * d)
            denom = 1.0 + 8.0 * alpha_1 * V
            return V / denom, Vp / (denom * denom)
        def rhs_l(dN, y):
            phi, v = y; U, Up = U_and_dU(phi)
            Ub = U / (3.0 * H0_FID_MPL**2); Upb = Up / (3.0 * H0_FID_MPL**2)
            fg = RATIO_G + (1.0 - RATIO_G) * 0.5 * (1.0 + np.tanh((dN + 26.0) / 3.0))
            rr = fg * OM_R_FID * np.exp(-4.0 * dN); rm = OM_M_FID * np.exp(-3.0 * dN)
            v2 = min(v * v, 5.999999); E2 = (rm + rr + Ub) / (1.0 - v2 / 6.0)
            HpH = -0.5 * (3.0 * rm + 4.0 * rr + E2 * v2) / E2
            return [v, -(3.0 + HpH) * v - (3.0 * Upb / E2)]
        ev_pts = [-np.log(1e9), -np.log(1091.0), -np.log(10.0), -np.log(1.5), 0.0]
        s2 = solve_ivp(rhs_l, [-dN0_u, 0.0], [pr_u, vr_u], t_eval=ev_pts, method="LSODA", rtol=1e-9, atol=1e-12)
        def diag(i):
            dNk = ev_pts[i]; p, v = s2.y[0, i], s2.y[1, i]; U, _ = U_and_dU(p); Ub = U / (3.0 * H0_FID_MPL**2)
            fg = RATIO_G + (1.0 - RATIO_G) * 0.5 * (1.0 + np.tanh((dNk + 26.0) / 3.0))
            rr = fg * OM_R_FID * np.exp(-4.0 * dNk); rm = OM_M_FID * np.exp(-3.0 * dNk)
            E2 = (rm + rr + Ub) / (1.0 - v * v / 6.0); Kb = E2 * (v * v / 6.0)
            return E2, (Kb + Ub) / E2, (Kb - Ub) / (Kb + Ub), p
        return diag(4)[0] - 1.0, diag(0), diag(1), diag(2), diag(3), diag(4)
    lM_u = brentq(lambda lm: run_late_u(lm)[0], np.log(M_est) - 1.0, np.log(M_est) + 1.0, xtol=1e-7)
    _, d_bbn, d_cmb, d_z9, d_z05, d_0 = run_late_u(lM_u)
    print(f"      logT={logT_u:5.2f}: phi_F(z=9)={d_z9[3]:6.3f}->phi_0={d_0[3]:6.3f} | "
          f"Om(BBN)={d_bbn[1]:.2e}, Om(CMB)={d_cmb[1]:.2e}, OmDE0={d_0[1]:.4f} | w0={d_0[2]:+.4f}, w(0.5)={d_z05[2]:+.4f} | M={np.exp(lM_u)*MPL_GEV:.2e} GeV")
    assert d_bbn[1] < 1e-20 and d_cmb[1] < 1e-8 and abs(d_0[1] - OM_DE_FID) < 1e-3

# ==============================================================================
# MODULE 2 (THEOREM 2): LUMINAL BRAIDED QI (2612.31547) -- RESTRICTED OBSTRUCTION
#                       & VIABLE SMOOTH POST-FREEZE-OUT BUMP SWITCH
# ==============================================================================
print("\n" + "=" * 78, flush=True)
print("MODULE 2 (THEOREM 2): LUMINAL BRAIDED QI (2612.31547) BARRIER & POST-FREEZE-OUT SWITCH", flush=True)
print("=" * 78, flush=True)

H0_DES_MPL = (67.52 * 1e3 / MPC_M * HBAR_GEV_S) / MPL_GEV
c3_bf = 10.0**(-0.58)
print("  2A. Restricted Shortfall of 2612.31547's Stated Eq. (12)-(13) Global-Slope Prescription")
print("      (Note: G_S = 1 + 2u(3 - phi'*g'/g) + (3/2)(phi')^2 u^2 > 0 does NOT bound g'/g where u << 1):")
for u_tiny, g_slope in [(1e-10, 1e6), (1e-20, 1e15), (0.0, 1e30)]:
    gs_test = 1.0 + 2.0 * u_tiny * (3.0 - np.sqrt(6.0) * g_slope) + 1.5 * 6.0 * u_tiny**2
    assert gs_test > 0.99
print("      Verified: G_S > 0.99 even for g'/g = 1e6..1e15 M_Pl^-1 whenever u <= 1e-10..1e-20 (or g == 0).")

for phi0 in [0.02, 0.15, 0.40, 1.00]:
    r_m = t1_results[f"alg_{phi0:.2f}"]
    Nkin_sr = r_m["rs"][1]; H_end_sr = r_m["rs"][8]
    Nkin_q  = r_m["qs"][10]; H_end_q = r_m["qs"][8]
    req_sr = np.log(c3_bf * np.sqrt(6.0) * (H_end_sr / H0_DES_MPL)**2 / 1e-2)
    dphi_sr = np.sqrt(6.0) * (Nkin_sr + np.log(2.0))
    req_q = np.log(c3_bf * np.sqrt(6.0) * (H_end_q / H0_DES_MPL)**2 / 1e-2)
    dphi_q = np.sqrt(6.0) * (Nkin_q + np.log(2.0))
    print(f"    phi0={phi0:4.2f}: SR gap Eq.(12)={req_sr-np.sqrt(1.5)*dphi_sr:5.1f} / u-indep={req_sr-np.sqrt(6.0)*dphi_sr:5.1f} | "
          f"QFT gap Eq.(12)={req_q-np.sqrt(1.5)*dphi_q:5.1f} / u-indep={req_q-np.sqrt(6.0)*dphi_q:5.1f}")
    assert req_sr - np.sqrt(6.0) * dphi_sr > 175.0 and req_q - np.sqrt(6.0) * dphi_q > 175.0

print("\n  2B. Exact Pre-Freeze-Out General-Background Forbidden Barrier Theorem:")
for wb, label in [(0.0, "MD (w_b=0)"), (1.0 / 6.0, "w_b=1/6"), (1.0 / 3.0, "RD (w_b=1/3)")]:
    eps_H = 1.5 * (1.0 + wb)
    for u in [0.08, 1.0 / 9.0, 0.112702, 1.0 / 6.0, 0.3, 0.5, 0.8]:
        gN_star = (1.0 + (6.0 + 2.0 * eps_H) * u) / (3.0 * u)
        num_direct = (-eps_H + gN_star) * (1.0 + 6.0 * u - 2.0 * u * gN_star) - 3.0 - 3.0 * (3.0 - eps_H) * u + 0.5 * u * (gN_star**2)
        num_closed = (1.0 - 3.0 * (3.0 + wb) * u + 9.0 * wb * (3.0 + wb) * u**2) / (6.0 * u)
        assert abs(num_direct - num_closed) < 1e-12
    val_at_16 = (1.0 - 3.0 * (3.0 + wb) * (1.0 / 6.0) + 9.0 * wb * (3.0 + wb) * (1.0 / 36.0))
    assert abs(val_at_16 - (wb - 1.0) * (wb + 2.0) / 4.0) < 1e-12 and val_at_16 < 0.0
    u_lo = (3.0 * (3.0 + wb) - np.sqrt(9.0 * (3.0 + wb)**2 - 36.0 * wb * (3.0 + wb))) / (18.0 * wb * (3.0 + wb)) if wb > 0 else 1.0 / 9.0
    u_hi = (3.0 * (3.0 + wb) + np.sqrt(9.0 * (3.0 + wb)**2 - 36.0 * wb * (3.0 + wb))) / (18.0 * wb * (3.0 + wb)) if wb > 0 else np.inf
    if abs(wb - 1.0 / 3.0) < 1e-12:
        assert abs(u_lo - (5.0 - np.sqrt(15.0)) / 10.0) < 1e-12
        assert abs(u_hi - (5.0 + np.sqrt(15.0)) / 10.0) < 1e-12
    print(f"    {label:14s}: u in ({u_lo:.6f}, {u_hi:.6f}) contains 1/6; Num_max(1/6)*6u = {val_at_16:+.6f} < 0 (EXACT)")

print("\n  2C. Direct Continuous Pre-Freeze-Out RD ODE & Single-Width Logistic Switch Check:")
phi_f_rd = np.sqrt(6.0) * np.arcsinh(1.0)
R_H_test = 1e10

def sim_braided_rd(R_H, c3, mu, phi_t, d_S, phi_c=None, d_c=0.05, N_max=18.0):
    g0 = c3 * (R_H**2)
    def eval_st(N, phi, pdot):
        x = (phi - phi_t) / d_S
        if x < -40.0: S, Sp, Spp = 0.0, 0.0, 0.0
        elif x > 40.0: S, Sp, Spp = 1.0, 0.0, 0.0
        else:
            sig = 1.0 / (1.0 + np.exp(-2.0 * x))
            S = sig; Sp = (2.0 / d_S) * sig * (1.0 - sig); Spp = (4.0 / d_S**2) * sig * (1.0 - sig) * (1.0 - 2.0 * sig)
        em = np.exp(mu * (phi - phi_f_rd))
        g = g0 * em * S; gp = g0 * em * (mu * S + Sp); gpp = g0 * em * (mu * mu * S + 2.0 * mu * Sp + Spp)
        if phi_c is None: k, kp = 1.0, 0.0
        else:
            th = np.tanh(np.clip((phi - phi_c) / d_c, -40.0, 40.0))
            k = -th; kp = -(1.0 - th * th) / d_c
        rho_r = 1.5 * np.exp(-4.0 * N)
        rhs_H = rho_r + 0.5 * k * pdot**2 - 0.5 * (pdot**4) * gp
        b = 0.5 * (pdot**3) * g; disc = b * b + rhs_H / 3.0
        if disc <= 0: return None
        H = b + np.sqrt(disc)
        if H <= 0: return None
        A = k + 6.0 * H * pdot * g - 2.0 * (pdot**2) * gp
        Gs = A + 1.5 * (pdot**4) * (g**2)
        if abs(Gs) < 1e-30: return None
        R1 = -((4.0 / 3.0) * rho_r + (pdot**2) * (k - (pdot**2) * gp + 3.0 * H * pdot * g))
        R2 = -(3.0 * H * k * pdot + 0.5 * kp * (pdot**2) + 9.0 * (H**2) * (pdot**2) * g - 0.5 * (pdot**4) * gpp)
        pddot = (2.0 * R2 - 3.0 * (pdot**2) * g * R1) / (2.0 * Gs)
        Fs = k + 4.0 * H * pdot * g + 2.0 * pddot * g - 0.5 * (pdot**4) * (g**2)
        rho_phi = 0.5 * k * pdot**2 + 3.0 * H * (pdot**3) * g - 0.5 * (pdot**4) * gp
        p_phi   = 0.5 * k * pdot**2 - (pdot**2) * pddot * g - 0.5 * (pdot**4) * gp
        return H, pddot, Gs, Fs, rho_phi / (3.0 * H**2), (p_phi / rho_phi if abs(rho_phi) > 1e-40 else np.nan), H * pdot * g
    def rhs(N, y):
        st = eval_st(N, y[0], y[1])
        return [0.0, 0.0] if st is None else [y[1] / st[0], st[1] / st[0]]
    ev_g = lambda N, y: -1.0 if eval_st(N, y[0], y[1]) is None else eval_st(N, y[0], y[1])[2]
    ev_g.terminal = True; ev_g.direction = -1
    sol = solve_ivp(rhs, [0.0, N_max], [0.0, np.sqrt(3.0)], events=ev_g, method="Radau", rtol=1e-9, atol=1e-12, max_step=0.05)
    Gs_min = min(eval_st(Ni, pi, di)[2] for Ni, pi, di in zip(sol.t, sol.y[0], sol.y[1]) if eval_st(Ni, pi, di) is not None)
    st_e = eval_st(sol.t[-1], sol.y[0, -1], sol.y[1, -1])
    return sol.t[-1], Gs_min, st_e[4], st_e[5], st_e[6], st_e[3] / st_e[2]

r_early = sim_braided_rd(R_H_test, 0.25, 1.0, 1.0, 0.3)
r_mid   = sim_braided_rd(R_H_test, 0.25, 1.0, phi_f_rd - 8e-4, 2e-4)
r_safe  = sim_braided_rd(R_H_test, 0.25, 1.0, phi_f_rd - 1.8e-4, 5e-5)
r_cross = sim_braided_rd(R_H_test, 0.25, 1.0, phi_f_rd - 1.8e-4, 5e-5, phi_c=phi_f_rd - 1e-4, d_c=2e-5)
print(f"    Early switch (phi_t=1.0, k=+1)     : N_end={r_early[0]:5.2f}, Om_end={r_early[2]:.4f}, w_end={r_early[3]:.4f}, cs2={r_early[5]:.6f} (w=1/5, cs2=23/75 RE-DOMINATION!)")
print(f"    Mid-RD switch (N~8, k=+1)          : N_end={r_mid[0]:5.2f}, Gs_min={r_mid[1]:.2e} (GHOST CRASH!)")
print(f"    Post-N_safe (N~9.5, k=+1)          : N_end={r_safe[0]:5.2f}, Gs_min={r_safe[1]:.3f}, u_end={r_safe[4]:.2e} (healthy, frozen)")
print(f"    Post-N_safe + k:+1->-1 before thaw : N_end={r_cross[0]:5.2f}, Gs_min={r_cross[1]:.2e} (GHOST CRASH!)")
assert abs(r_early[2] - 1.0) < 1e-3 and abs(r_early[3] - 0.2) < 1e-3 and abs(r_early[5] - 23.0 / 75.0) < 1e-3
assert r_mid[1] < 1e-5 and r_mid[0] < 10.0
assert r_safe[1] > 0.5 and r_safe[0] >= 17.99
assert r_cross[1] < 1e-5 and r_cross[0] < 12.0

H_r_reh_1e8 = np.sqrt((np.pi**2 / 90.0) * G_STAR_REH) * (1e8 / MPL_GEV)**2
dphi_pre_1e8 = np.sqrt(6.0) * ((np.sqrt(6.0) * c3_bf)**(-0.2)) * (H0_DES_MPL / H_r_reh_1e8)**0.4
print(f"    Pre-freeze-out switch interval at T_reh=1e8 GeV: phi_F - phi(N_safe) <= {dphi_pre_1e8:.2e} M_Pl (applies ONLY if S->O(1) before phi_F)")
assert 1e-16 < dphi_pre_1e8 < 4e-16

def sim_late_kgb_gen(phi_in, phi_c, d_c, switch_kind="const", phi_on=None, width=0.05):
    lam, c3, mu, Om_m, Om_r, V0 = 0.8, 0.25, 1.0, 0.315, 9e-5, 3.0 * (1.0 - 0.315)
    def S_eval(phi):
        if switch_kind == "const":
            return 1.0, 0.0, 0.0
        elif switch_kind == "bump":
            t = (phi - phi_on) / width
            if t <= 0.0: return 0.0, 0.0, 0.0
            if t >= 1.0: return 1.0, 0.0, 0.0
            qv = 1.0 / t - 1.0 / (1.0 - t)
            if qv > 60.0: return 0.0, 0.0, 0.0
            if qv < -60.0: return 1.0, 0.0, 0.0
            qpv = -1.0 / t**2 - 1.0 / (1.0 - t)**2
            qppv = 2.0 / t**3 - 2.0 / (1.0 - t)**3
            Sv = 1.0 / (1.0 + np.exp(qv))
            return Sv, (-Sv * (1.0 - Sv) * qpv) / width, (Sv * (1.0 - Sv) * ((1.0 - 2.0 * Sv) * qpv**2 - qppv)) / width**2
        elif switch_kind == "logistic":
            x = (phi - phi_on) / width
            if x < -40.0: return 0.0, 0.0, 0.0
            if x > 40.0: return 1.0, 0.0, 0.0
            sig = 1.0 / (1.0 + np.exp(-2.0 * x))
            return sig, (2.0 / width) * sig * (1.0 - sig), (4.0 / width**2) * sig * (1.0 - sig) * (1.0 - 2.0 * sig)
    def eval_st(N, phi, pdot):
        th = np.tanh(np.clip((phi - phi_c) / d_c, -40.0, 40.0))
        k = -th; kp = -(1.0 - th * th) / d_c
        Sv, Sp, Spp = S_eval(phi); em = np.exp(mu * phi)
        g = c3 * em * Sv; gp = c3 * em * (mu * Sv + Sp); gpp = c3 * em * (mu * mu * Sv + 2.0 * mu * Sp + Spp)
        V = V0 * np.exp(-lam * phi); Vp = -lam * V
        rm = 3.0 * Om_m * np.exp(-3.0 * N); rr = 3.0 * Om_r * np.exp(-4.0 * N)
        rhs_H = rm + rr + V + 0.5 * k * pdot**2 - 0.5 * (pdot**4) * gp
        b = 0.5 * (pdot**3) * g; disc = b * b + rhs_H / 3.0
        if disc <= 0.0: return None
        H = b + np.sqrt(disc)
        Gs = k + 6.0 * H * pdot * g - 2.0 * (pdot**2) * gp + 1.5 * (pdot**4) * g * g
        if Gs <= 1e-12: return None
        R1 = -(rm + (4.0 / 3.0) * rr + (pdot**2) * (k - (pdot**2) * gp + 3.0 * H * pdot * g))
        R2 = -(3.0 * H * k * pdot + 0.5 * kp * (pdot**2) + 9.0 * (H**2) * (pdot**2) * g - 0.5 * (pdot**4) * gpp + Vp)
        pddot = (2.0 * R2 - 3.0 * (pdot**2) * g * R1) / (2.0 * Gs)
        Fs = k + 4.0 * H * pdot * g + 2.0 * pddot * g - 0.5 * (pdot**4) * g * g
        rphi = 0.5 * k * pdot**2 + V + 3.0 * H * (pdot**3) * g - 0.5 * (pdot**4) * gp
        pphi = 0.5 * k * pdot**2 - V - (pdot**2) * pddot * g - 0.5 * (pdot**4) * gp
        return H, pddot, Gs, Fs, pphi / rphi, k, Sv, rphi / (3.0 * H**2), Fs / Gs, (H - 0.5 * (pdot**3) * g) / H
    ev_g = lambda N, y: -1.0 if eval_st(N, y[0], y[1]) is None else eval_st(N, y[0], y[1])[2]
    ev_g.terminal = True; ev_g.direction = -1
    ev_f = lambda N, y: -1.0 if eval_st(N, y[0], y[1]) is None else eval_st(N, y[0], y[1])[3]
    ev_f.terminal = True; ev_f.direction = -1
    N_in = -np.log(13.0)
    sol = solve_ivp(lambda N, y: [0.0, 0.0] if eval_st(N, y[0], y[1]) is None else [y[1] / eval_st(N, y[0], y[1])[0], eval_st(N, y[0], y[1])[1] / eval_st(N, y[0], y[1])[0]],
                    [N_in, 0.0], [phi_in, 0.0], events=[ev_g, ev_f], method="Radau", rtol=1e-10, atol=1e-13, max_step=0.005, dense_output=True)
    N_chk = np.unique(np.concatenate([sol.t, np.linspace(N_in, sol.t[-1], 2001)]))
    Y_chk = sol.sol(N_chk)
    sts = [eval_st(N, p, d) for N, p, d in zip(N_chk, Y_chk[0], Y_chk[1]) if eval_st(N, p, d) is not None]
    crashed = (len(sol.t_events[0]) > 0) or (len(sol.t_events[1]) > 0) or (sol.t[-1] < -1e-4)
    return crashed, sol.t[-1], min(s[2] for s in sts), min(s[3] for s in sts), min(s[4] for s in sts), sts[-1][4], sts[-1][5], sts[-1][6], sts[-1][7], min(s[8] for s in sts), min(s[9] for s in sts)

log_post = sim_late_kgb_gen(-0.10, -0.07, 0.005, "logistic", phi_on=-0.09, width=1.3e-4)
print(f"    Single-width post-freeze-out logistic (dphi_t=0.01, w=1.3e-4): crashed={log_post[0]}, N_crash={log_post[1]:.3f}, Gs_min={log_post[2]:.2e}")
assert log_post[0]

print("\n  2D. Viable Smooth C^inf Post-Freeze-Out Switch (exp(-1/x) Step):")
_ts = np.linspace(1e-4, 1.0 - 1e-4, 10000)
_q = 1.0 / _ts - 1.0 / (1.0 - _ts); _qp = -1.0 / _ts**2 - 1.0 / (1.0 - _ts)**2; _qpp = 2.0 / _ts**3 - 2.0 / (1.0 - _ts)**3
_Sv = np.where(_q > 50, 0.0, np.where(_q < -50, 1.0, 1.0 / (1.0 + np.exp(np.clip(_q, -50, 50)))))
_br = _Sv * _qp**2 + _qpp
print(f"    Log-concavity of S_bump(t) on (0,1): min[S*(q')^2 + q''] = {np.min(_br):.4f} > 0 => (ln S)'' < 0 everywhere.")
assert np.min(_br) > 30.0

bm_rev  = sim_late_kgb_gen(-0.10, -0.01, 0.01,  "bump", phi_on=-0.095, width=0.05)
bm_off1 = sim_late_kgb_gen(-0.10, -0.01, 0.01,  "bump", phi_on=-0.090, width=0.05)
bm_off2 = sim_late_kgb_gen(-0.10, -0.01, 0.01,  "bump", phi_on=-0.088, width=0.05)
bm_desi = sim_late_kgb_gen(-0.10, -0.085, 0.003, "bump", phi_on=-0.099, width=0.01)
print(f"    Smooth C^inf bump (off=0.005, W=0.05, dphi_c=0.09, d_c=0.01): crashed={bm_rev[0]}, "
      f"Gs_min={bm_rev[2]:.4f}, Fs_min={bm_rev[3]:.4f}, w_min={bm_rev[4]:.4f}, w0={bm_rev[5]:.4f}, k0={bm_rev[6]:+.4f}, S0={bm_rev[7]:.4f}")
print(f"    Placement test    (off=0.010, W=0.05, dphi_c=0.09, d_c=0.01): crashed={bm_off1[0]}, "
      f"Gs_min={bm_off1[2]:.4f}, Fs_min={bm_off1[3]:.4f}, w0={bm_off1[5]:.4f}, k0={bm_off1[6]:+.4f}")
print(f"    Placement test    (off=0.012, W=0.05, dphi_c=0.09, d_c=0.01): crashed={bm_off2[0]}, N_crash={bm_off2[1]:.3f}, Gs_min={bm_off2[2]:.2e} (O(0.01) ghost edge)")
print(f"    DESI-like bump    (off=0.001, W=0.01, dphi_c=0.015,d_c=0.003): crashed={bm_desi[0]}, "
      f"Gs_min={bm_desi[2]:.4f}, Fs_min={bm_desi[3]:.4f}, w_min={bm_desi[4]:.4f}, w0={bm_desi[5]:.4f}, k0={bm_desi[6]:+.4f}")
assert (not bm_rev[0]) and abs(bm_rev[2] - 0.5095) < 0.005 and abs(bm_rev[3] - 0.8769) < 0.005 and bm_rev[6] < -0.999 and abs(bm_rev[5] - (-0.9238)) < 0.005 and bm_rev[9] > 0.50 and bm_rev[10] > 0.60
assert (not bm_off1[0]) and bm_off1[2] > 0.20 and bm_off1[9] > 0.50 and bm_off2[0]
assert (not bm_desi[0]) and bm_desi[2] > 0.35 and bm_desi[3] > 0.90 and bm_desi[6] < -0.999 and (-1.35 < bm_desi[4] < -1.15) and bm_desi[9] > 0.45 and bm_desi[10] > 0.60

lk_ok   = sim_late_kgb_gen(-0.02, -0.005, 0.003, "const")
lk_wild = sim_late_kgb_gen(-0.10, +0.05,  0.01,  "const")
lk_miss = sim_late_kgb_gen(-0.20, +0.05,  0.01,  "const")
print(f"    Frozen-IC k-crossing (S=1, phi_c-phi_F=0.015): Gs_min={lk_ok[2]:.3f}, Fs_min={lk_ok[3]:.3f}, w_min={lk_ok[4]:.3f}, w0={lk_ok[5]:.3f}, k0={lk_ok[6]:+.2f}")
print(f"    Frozen-IC k-crossing (S=1, phi_c-phi_F=0.150): Gs_min={lk_wild[2]:.3f}, w_min={lk_wild[4]:.3f}, w0={lk_wild[5]:.3f}, k0={lk_wild[6]:+.2f}")
print(f"    Frozen-IC k-crossing (S=1, phi_c-phi_F=0.250): Gs_min={lk_miss[2]:.3f}, w_min={lk_miss[4]:.3f}, w0={lk_miss[5]:.3f}, k0={lk_miss[6]:+.2f} (NO CROSSING)")
assert (not lk_ok[0]) and lk_ok[2] > 0.5 and lk_ok[6] < -0.99 and lk_ok[4] < -1.0
assert lk_wild[4] < -4.0 and lk_miss[6] > 0.99

# ==============================================================================
# MODULE 3 (THEOREM 3): EGB QI (2604.14659; cf. Geng et al. 1705.01329) &
#                       NMC DOUBLE-EXP QI (2608.05079)
# ==============================================================================
print("\n" + "=" * 78, flush=True)
print("MODULE 3 (THEOREM 3): EGB QI (2604.14659 / 1705.01329) & NMC QI (2608.05079)", flush=True)
print("=" * 78, flush=True)

print("  3A. Uncoupled Einstein-Gauss-Bonnet QI (2604.14659) Audit (cf. Geng et al., 1705.01329):")
def audit_egb(n, lam, xi1, kind):
    def f_funcs(phi):
        if kind == "exp":
            e = np.exp(-xi1 * phi); return e, -xi1 * e, (xi1**2) * e
        x = xi1 * phi; s = 1.0 / np.cosh(x); t = np.tanh(x)
        return s, -xi1 * s * t, (xi1**2) * s * (2.0 * t * t - 1.0)
    def sr(phi):
        arg = -lam * (phi**n); v = np.exp(arg) if arg > -700.0 else 0.0
        g = -n * lam * (phi**(n - 1)); gp = -n * (n - 1) * lam * (phi**(n - 2))
        f, fp, fpp = f_funcs(phi)
        v_veffp = 0.25 * g + (v * fp) / 3.0
        dv_veffp = 0.25 * gp + v * (g * fp + fpp) / 3.0
        veffpp_veffp = (dv_veffp - g * v_veffp) / v_veffp if abs(v_veffp) > 1e-40 else 0.0
        vpp_vp = g + gp / g if abs(g) > 1e-40 else 0.0
        dphidN = -4.0 * v_veffp
        eps1 = 2.0 * g * v_veffp
        eps2 = -4.0 * v_veffp * (vpp_vp + veffpp_veffp)
        d1 = -(16.0 / 3.0) * v * fp * v_veffp
        d2 = -4.0 * v_veffp * (2.0 * g + veffpp_veffp + (fpp / fp if abs(fp) > 1e-40 else 0.0))
        r = 8.0 * abs(2.0 * eps1 - d1)
        ns = 1.0 - 2.0 * eps1 - (2.0 * eps1 * eps2 - d1 * d2) / (2.0 * eps1 - d1)
        cT2 = (1.0 - d1 * (1.0 - eps1 + d2)) / (1.0 - d1)
        return dphidN, eps1, ns, r, cT2, v
    phi_gr = (np.sqrt(2.0) / (n * lam))**(1.0 / (n - 1.0))
    phi_end = brentq(lambda p: sr(p)[1] - 1.0, 1e-3, 1.5 * phi_gr)
    sol = solve_ivp(lambda Nb, y: [-sr(y[0])[0]], [0.0, 60.0], [phi_end], method="DOP853", rtol=1e-10, atol=1e-12)
    phi_60 = sol.y[0, -1]
    _, _, ns, r, _, v60 = sr(phi_60)
    V0 = 1.5 * np.pi**2 * A_S_OBS * r / v60
    D_req = np.log(V0 / RHO_DE0_MPL)
    phi_DE = (D_req / lam)**(1.0 / n)
    lam_eff = n * (D_req**(1.0 - 1.0 / n)) * (lam**(1.0 / n))
    print(f"    EGB {kind:4s} (n={n:2d}, lam={lam:.0e}, xi1={xi1:.3f}): ns={ns:.4f}, r={r:.4f}, "
          f"D_req={D_req:.1f}, phi_DE-phi_end={phi_DE-phi_end:.2f}, lam_eff(DE)={lam_eff:.2f}")
    return ns, r, lam_eff, phi_DE - phi_end

egb_b1 = audit_egb(7, 1e-4, 0.003, "exp")
egb_b2 = audit_egb(7, 1e-3, 0.070, "sech")
egb_c1 = audit_egb(4, 1e-4, 0.003, "exp")
lam_eff_min_250 = 4.0 * (250.0**0.75) * (1e-8**0.25)
D_req_thresh_sqrt3 = (100.0 * np.sqrt(3.0) / 4.0)**(4.0 / 3.0)
print(f"    Global min lam_eff across n in [4,12], lam in [1e-8,1e-3] (D_req=250): {lam_eff_min_250:.4f} (> sqrt(3)={np.sqrt(3):.4f}; lam_eff<sqrt(3) needs D_req<{D_req_thresh_sqrt3:.1f})")
assert egb_b1[2] > 210.0 and egb_b2[2] > 290.0 and lam_eff_min_250 > 2.5 and D_req_thresh_sqrt3 < 153.0

om_nu_006 = OMEGA_NU0 / H_FID**2
beta_req_b1 = egb_b1[2] * (OM_DE_FID / om_nu_006)
beta_req_corner = lam_eff_min_250 * (OM_DE_FID / om_nu_006)
print(f"    Geng et al. (1705.01329) neutrino-trapping coupling needed for sum(m_nu)=0.06 eV: beta >= {beta_req_corner:.1f} (corner), {beta_req_b1:.1e} (n=7,lam=1e-4)")
assert beta_req_corner > 1e3 and beta_req_b1 > 1e5

for n_e, lam_e in [(4, 1e-8), (7, 1e-4)]:
    D0 = np.log(1e-10 / RHO_DE0_MPL)
    phi_DE = (D0 / lam_e)**(1.0 / n_e)
    dp_lo = -10.0 / (n_e * lam_e * phi_DE**(n_e - 1))
    def rhs_egb_late(N, y):
        phi, v = y; rm = 3.0 * 0.315 * np.exp(-3.0 * N); rr = 3.0 * 9e-5 * np.exp(-4.0 * N)
        arg = np.clip(-lam_e * (phi**n_e - phi_DE**n_e), -500.0, 500.0)
        V = 3.0 * 0.685 * np.exp(arg); dlnV = -n_e * lam_e * (phi**(n_e - 1))
        H2 = (rm + rr + V) / (3.0 - 0.5 * v * v)
        HpH = -0.5 * (rm + (4.0 / 3.0) * rr + H2 * v * v) / H2
        return [v, -(3.0 + HpH) * v - (V / H2) * dlnV]
    sol = solve_ivp(rhs_egb_late, [-np.log(101.0), 0.0], [phi_DE + dp_lo, 0.0], method="LSODA", rtol=1e-10, atol=1e-12)
    pf, vf = sol.y[0, -1], sol.y[1, -1]
    Vf = 3.0 * 0.685 * np.exp(np.clip(-lam_e * (pf**n_e - phi_DE**n_e), -500.0, 500.0))
    H2_0 = (3.0 * 0.315 + 3.0 * 9e-5 + Vf) / (3.0 - 0.5 * vf * vf); K0 = 0.5 * H2_0 * vf * vf
    Om0 = (K0 + Vf) / (3.0 * H2_0); w0 = (K0 - Vf) / (K0 + Vf)
    print(f"    Uncoupled late-time ODE (n={n_e}, lam={lam_e:.0e}): scaling H^2/H0^2={H2_0:.4f} (< 1!), Om_phi0={Om0:.4f}, w0={w0:+.4f}")
    assert H2_0 < 0.60 and w0 > 0.0

# Global frozen-IC amplitude scan at flattest corner lam_eff = 2.5149 (rules out thawing acceleration too!)
_egb_max_om, _egb_max_h2, _egb_min_q0 = 0.0, 0.0, 10.0
for _lvf in np.linspace(-1.0, 5.0, 31):
    _VF = 10.0**_lvf
    def _rhs_thaw(N, y, VF=_VF):
        phi, v = y; rm = 3.0 * 0.315 * np.exp(-3.0 * N); rr = 3.0 * 9e-5 * np.exp(-4.0 * N)
        V = 3.0 * VF * np.exp(-lam_eff_min_250 * phi); v2 = min(v * v, 5.999999)
        H2 = (rm + rr + V) / (3.0 - 0.5 * v2); HpH = -0.5 * (rm + (4.0 / 3.0) * rr + H2 * v2) / H2
        return [v, -(3.0 + HpH) * v + (V / H2) * lam_eff_min_250]
    _st = solve_ivp(_rhs_thaw, [-np.log(1001.0), 0.0], [0.0, 0.0], method="LSODA", rtol=1e-9, atol=1e-12)
    _pf, _vf = _st.y[0, -1], _st.y[1, -1]; _Vf = 3.0 * _VF * np.exp(-lam_eff_min_250 * _pf)
    _H2 = (3.0 * 0.315 + 3.0 * 9e-5 + _Vf) / (3.0 - 0.5 * _vf * _vf); _K0 = 0.5 * _H2 * _vf * _vf
    _Om = (_K0 + _Vf) / (3.0 * _H2); _w0 = (_K0 - _Vf) / (_K0 + _Vf); _q0 = 0.5 * (1.0 + 3.0 * _Om * _w0)
    _egb_max_om = max(_egb_max_om, _Om); _egb_max_h2 = max(_egb_max_h2, _H2); _egb_min_q0 = min(_egb_min_q0, _q0)
print(f"    Global frozen-IC scan at lam_eff={lam_eff_min_250:.4f}: max Om_phi0={_egb_max_om:.4f} (<0.685), max H^2/H0^2={_egb_max_h2:.4f} (<1), min q0={_egb_min_q0:+.4f} (>0, ZERO acceleration!)")
assert _egb_max_om < 0.57 and _egb_max_h2 < 0.73 and _egb_min_q0 > 0.18

print("\n  3B. Nonminimally Coupled Double-Exponential QI (2608.05079) Audit:")
for f0_t1 in [1.5, 2.0, 5.0, 7.5]:
    assert 2.0 / (f0_t1**2) < 1.0
print(f"    Graceful-exit obstruction: sup eps_V = 2/f0^2 < 1 for ALL f0 > sqrt(2) = {np.sqrt(2):.4f} M_Pl -> ALL 16 rows of Table 1 invalid!")
print(f"    Non-kination intermediate regime sqrt(2/3) = {np.sqrt(2/3):.4f} < f0 < sqrt(2): asymptotic power-law w = -1 + 4/(3 f0^2) < 1:")
for f0_ode in [0.3, 1.0, 1.3, 1.5, 2.0]:
    def _J_nmc(phi, f0=f0_ode):
        u = np.exp(-np.clip(phi / f0, -100.0, 100.0))
        return np.sqrt((1.0 / (1.0 + u)) * (1.0 + 1.5 / (f0**2) * u * u / (1.0 + u)))
    def _rhs_nmc(N, y, f0=f0_ode):
        phi, v = y; eps = 0.5 * v * v; u = np.exp(-np.clip(phi / f0, -100.0, 100.0))
        J = _J_nmc(phi, f0); return [v / J, -(3.0 - eps) * (v - (2.0 / f0) / (1.0 + u) / J)]
    _ev_nmc = lambda N, y: 0.5 * y[1]**2 - 1.0; _ev_nmc.direction = 1
    _s_nmc = solve_ivp(_rhs_nmc, [0.0, 80.0], [-2.5 * f0_ode, 0.05], events=_ev_nmc, method="DOP853", rtol=1e-11, atol=1e-13)
    _exited = len(_s_nmc.t_events[0]) > 0; _eps_f = 0.5 * _s_nmc.y[1, -1]**2; _w_f = -1.0 + (2.0 / 3.0) * _eps_f
    _N_ex = _s_nmc.t_events[0][0] if _exited else np.nan
    print(f"    Direct ODE (f0={f0_ode:.1f} M_Pl): exited={str(_exited):5s}, N_exit={_N_ex:6.2f}, eps_asymp={_eps_f:.5f}, w_asymp={_w_f:+.5f}")
    if f0_ode < np.sqrt(2.0):
        assert _exited and abs(_eps_f - min(3.0, 2.0 / f0_ode**2)) < 1e-3
    else:
        assert (not _exited) and abs(_eps_f - 2.0 / f0_ode**2) < 1e-4

def exp_quint_residuals(lam1, ob, obc, V_f_h2):
    z_star, r_star = r_star_cal(ob, obc)
    dN_in = -np.log(2001.0)
    def rhs(dN, y):
        phi, v, D = y; a = np.exp(dN)
        Vh2 = V_f_h2 * np.exp(-lam1 * phi)
        nu = a**(-4) * np.sqrt((OMEGA_NU0 * a)**2 + OM_NU_REL1**2)
        h2mr = obc * a**(-3) + OM_R_2NU * a**(-4) + nu
        pnu3 = (OM_NU_REL1**2) * a**(-8) / nu
        E2 = (h2mr + Vh2) / (1.0 - v * v / 6.0)
        HpH = -0.5 * (3.0 * obc * a**(-3) + 4.0 * OM_R_2NU * a**(-4) + 3.0 * nu + pnu3 + E2 * v * v) / E2
        return [v, -(3.0 + HpH) * v + (3.0 * Vh2 / E2) * lam1, (C_KMS / 100.0) * np.exp(-dN) / np.sqrt(E2)]
    dN_ev = sorted(set([-np.log(1.0 + z) for z in list(DESI_Z) + [z_star]] + [0.0]))
    sol = solve_ivp(rhs, [dN_in, 0.0], [0.0, 0.0, 0.0], t_eval=dN_ev, method="LSODA", rtol=1e-9, atol=1e-12)
    idx = {t: i for i, t in enumerate(sol.t)}
    D0 = sol.y[2, -1]; p0, v0 = sol.y[0, -1], sol.y[1, -1]
    def E100(dNk):
        i = idx[dNk]; ph, vv = sol.y[0, i], sol.y[1, i]; a = np.exp(dNk)
        Vh2 = V_f_h2 * np.exp(-lam1 * ph)
        h2mr = obc * a**(-3) + OM_R_2NU * a**(-4) + a**(-4) * np.sqrt((OMEGA_NU0 * a)**2 + OM_NU_REL1**2)
        return np.sqrt((h2mr + Vh2) / (1.0 - vv * vv / 6.0)), Vh2
    E0, V0h2 = E100(0.0); K0h2 = (E0**2) * (v0 * v0 / 6.0)
    w0 = (K0h2 - V0h2) / (K0h2 + V0h2)
    rd = r_d_2503(ob, obc)
    pred = np.zeros(13)
    for i, (z, k) in enumerate(zip(DESI_Z, DESI_KIND)):
        dNk = -np.log(1.0 + z); dm = D0 - sol.y[2, idx[dNk]]; Ez, _ = E100(dNk); dh = (C_KMS / 100.0) / Ez
        pred[i] = ((z * dm**2 * dh)**(1.0 / 3.0) if k == "DV_over_rs" else (dm if k == "DM_over_rs" else dh)) / rd
    rb = L_DESI_INV @ (pred - DESI_VAL)
    rc = L_CMB_INV @ (np.array([r_star / (D0 - sol.y[2, idx[-np.log(1.0 + z_star)]]), ob, obc]) - CMB_MU)
    return np.concatenate([rb, rc]), w0, E0

nmc_dchi2 = {}
for lam1 in [0.0, 0.4, 0.6, 0.7, 0.8, 1.0, 1.2]:
    ls = least_squares(lambda p: exp_quint_residuals(lam1, *p)[0], [OB_FID, OBC_FID, 0.326],
                       bounds=([0.019, 0.12, 0.15], [0.025, 0.17, 0.65]), diff_step=1e-4, xtol=1e-7, ftol=1e-7)
    rv, w0, h_eff = exp_quint_residuals(lam1, *ls.x)
    c2 = float(np.dot(rv, rv)); dc2 = c2 - CHI2_LCDM
    nmc_dchi2[lam1] = (c2, dc2, w0, h_eff)
    print(f"    NMC Double-Exp lam1={lam1:3.1f}: chi2={c2:7.4f}, dchi2={dc2:+7.4f}, w0={w0:+.4f}, h={h_eff:.4f}")
assert abs(nmc_dchi2[0.0][1]) < 0.01
assert nmc_dchi2[0.6][1] > 0.55 and nmc_dchi2[0.7][1] > 1.0 and nmc_dchi2[0.8][1] > 1.7

# ==============================================================================
# MODULE 4 (THEOREM 4): MISHRA-SAHNI OSCILLATORY PLATEAUS (2402.04316)
# ==============================================================================
print("\n" + "=" * 78, flush=True)
print("MODULE 4 (THEOREM 4): MISHRA-SAHNI STEEP-WALL TRACKER LOCK-IN & N_crit(n)", flush=True)
print("=" * 78, flush=True)

c_ref = 254.0
n_worst_exact = 0.5 * np.log(c_ref)
denom_n = {n: 4.0 * (n**2) * (c_ref**(1.0 / n)) for n in [1, 2, 3, 4, 5]}
print(f"  4A. Analytical Tracker Denominator 4 n^2 c^(1/n) (c={c_ref:.0f}, n_worst = ln(c)/2 = {n_worst_exact:.4f}):")
print("      " + ", ".join(f"n={n}: {v:.1f}" for n, v in denom_n.items()))
assert denom_n[3] < denom_n[2] and denom_n[3] < denom_n[4] and denom_n[3] < denom_n[1]

def tracker_residuals(n, N_s, c_val, ob, obc, V_f_h2, z_start=5000.0):
    z_star, r_star = r_star_cal(ob, obc)
    dN_s = -np.log(1.0 + z_start); a_s = np.exp(dN_s)
    h2_s = obc * a_s**(-3) + OMEGA_R * a_s**(-4)
    u_s = 20.0
    for _ in range(4):
        om_tr = 3.0 * (N_s**2) / (4.0 * (n**2) * (c_val**(1.0 / n)) * (max(u_s, 5.0)**(2.0 - 1.0 / n)))
        u_s = np.clip(np.log(om_tr * h2_s / V_f_h2), 8.0, c_val - 5.0)
    phi_s = N_s * (u_s / (c_val - u_s))**(1.0 / (2.0 * n))
    def rhs(dN, y):
        phi, v, D = y; a = np.exp(dN)
        x = abs(phi) / N_s; x2n = x**(2 * n); d = 1.0 + x2n; u = c_val * x2n / d
        Vh2 = V_f_h2 * np.exp(u)
        dlnV = (1.0 if phi >= 0 else -1.0) * c_val * (2.0 * n / N_s) * (x**(2 * n - 1)) / (d * d)
        nu = a**(-4) * np.sqrt((OMEGA_NU0 * a)**2 + OM_NU_REL1**2)
        h2mr = obc * a**(-3) + OM_R_2NU * a**(-4) + nu
        pnu3 = (OM_NU_REL1**2) * a**(-8) / nu
        v2 = min(v * v, 5.999999); E2 = (h2mr + Vh2) / (1.0 - v2 / 6.0)
        HpH = -0.5 * (3.0 * obc * a**(-3) + 4.0 * OM_R_2NU * a**(-4) + 3.0 * nu + pnu3 + E2 * v2) / E2
        return [v, -(3.0 + HpH) * v - (3.0 * Vh2 / E2) * dlnV, (C_KMS / 100.0) * np.exp(-dN) / np.sqrt(E2)]
    dN_ev = sorted(set([-np.log(1.0 + z) for z in list(DESI_Z) + [z_star]] + [0.0]))
    sol = solve_ivp(rhs, [dN_s, 0.0], [phi_s, 0.0, 0.0], t_eval=dN_ev, method="LSODA", rtol=1e-8, atol=1e-11)
    idx = {t: i for i, t in enumerate(sol.t)}
    D0 = sol.y[2, -1]; p0, v0 = sol.y[0, -1], sol.y[1, -1]
    def E100(dNk):
        i = idx[dNk]; ph, vv = sol.y[0, i], sol.y[1, i]; a = np.exp(dNk)
        x = abs(ph) / N_s; x2n = x**(2 * n); Vh2 = V_f_h2 * np.exp(c_val * x2n / (1.0 + x2n))
        h2mr = obc * a**(-3) + OM_R_2NU * a**(-4) + a**(-4) * np.sqrt((OMEGA_NU0 * a)**2 + OM_NU_REL1**2)
        return np.sqrt((h2mr + Vh2) / (1.0 - vv * vv / 6.0)), Vh2
    E0, V0h2 = E100(0.0); K0h2 = (E0**2) * (v0 * v0 / 6.0)
    w0 = (K0h2 - V0h2) / (K0h2 + V0h2)
    rd = r_d_2503(ob, obc)
    pred = np.zeros(13)
    for i, (z, k) in enumerate(zip(DESI_Z, DESI_KIND)):
        dNk = -np.log(1.0 + z); dm = D0 - sol.y[2, idx[dNk]]; Ez, _ = E100(dNk); dh = (C_KMS / 100.0) / Ez
        pred[i] = ((z * dm**2 * dh)**(1.0 / 3.0) if k == "DV_over_rs" else (dm if k == "DM_over_rs" else dh)) / rd
    rb = L_DESI_INV @ (pred - DESI_VAL)
    rc = L_CMB_INV @ (np.array([r_star / (D0 - sol.y[2, idx[-np.log(1.0 + z_star)]]), ob, obc]) - CMB_MU)
    return np.concatenate([rb, rc]), w0, E0

def profile_tracker(n, N_s, z_start=5000.0):
    ls = least_squares(lambda p: tracker_residuals(n, N_s, c_ref, *p, z_start=z_start)[0],
                       [OB_FID, OBC_FID, 0.31 if N_s < 4.0 else 0.23],
                       bounds=([0.019, 0.12, 0.08], [0.025, 0.17, 0.60]),
                       diff_step=1e-4, xtol=1e-6, ftol=1e-6)
    rv, w0, h_eff = tracker_residuals(n, N_s, c_ref, *ls.x, z_start=z_start)
    c2 = float(np.dot(rv, rv))
    return c2, c2 - CHI2_LCDM, w0, h_eff

print("\n  4B. Profiled DESI DR2 + CMB chi^2 of Universal Steep-Wall Tracker Attractor:")
tr_table = {}
for n, N_s in [(1, 0.5), (1, 0.8), (1, 1.5), (1, 2.0), (1, 3.0),
               (2, 0.5), (2, 0.8), (2, 1.0), (2, 1.5), (2, 3.0),
               (3, 0.5), (3, 0.8), (3, 1.0), (3, 1.5), (3, 3.0), (3, 4.0), (3, 5.41),
               (4, 0.5), (4, 1.0), (4, 1.5), (4, 3.0)]:
    c2, dc2, w0, h_eff = profile_tracker(n, N_s)
    tr_table[(n, N_s)] = (c2, dc2, w0, h_eff)
    print(f"    (n={n}, N={N_s:4.2f}): chi2={c2:7.2f}, dchi2={dc2:+7.2f}, w0={w0:+.4f}, h_eff={h_eff:.4f}")

c2_1e5 = profile_tracker(3, 4.0, z_start=1e5)[0]
assert abs(c2_1e5 - tr_table[(3, 4.0)][0]) < 0.06

print("\n  4C. Phase-Immunity Critical Scales N_crit(n) (profiled tracker dchi2 = 4.0):")
ncrit = {}
for n, (lo, hi) in [(1, (1.8, 2.8)), (2, (0.8, 1.4)), (3, (0.7, 1.2)), (4, (0.7, 1.2))]:
    nc = brentq(lambda N_s: profile_tracker(n, N_s)[1] - 4.0, lo, hi, xtol=1e-3)
    ncrit[n] = nc
    print(f"    n={n}: N_crit({n}) = {nc:.3f} M_Pl")

assert tr_table[(1, 0.8)][1] < 0.5 and tr_table[(1, 0.8)][2] < -0.9995
assert ncrit[1] > 2.1 and ncrit[3] < ncrit[2] and ncrit[3] < ncrit[4]
assert tr_table[(3, 3.0)][1] > tr_table[(2, 3.0)][1] and tr_table[(3, 3.0)][1] > tr_table[(4, 3.0)][1]
assert tr_table[(3, 4.0)][1] > 85.0 and tr_table[(3, 5.41)][1] > 160.0

print("\n  4D. Unbroken Continuous Inflation->z=0 Basin-II Lock-In & Survival Fractions (31 pts logT in [6.5, 9.5]):")
def exp_plateau_unbroken_scan(n, N_s, n_pts=31):
    c = 254.0
    for _ in range(3):
        def dlnV(phi):
            x = abs(phi) / N_s
            if x > 40.0: return (1.0 if phi >= 0 else -1.0) * c * (2.0 * n / N_s) * (x**(-2 * n - 1))
            x2n = x**(2 * n)
            return (1.0 if phi >= 0 else -1.0) * c * (2.0 * n / N_s) * (x**(2 * n - 1)) / ((1.0 + x2n)**2)
        def Vn(phi):
            x = abs(phi) / N_s
            return 1.0 if x > 40.0 else np.exp(-c / (1.0 + x**(2 * n)))
        phi_st = (90.0 * 2.0 * n * (2.0 * n + 2.0) * c * (N_s**(2 * n)))**(1.0 / (2.0 * n + 2.0))
        ev = lambda N, y: 0.5 * y[1]**2 - 1.0; ev.terminal = True; ev.direction = 1
        sol = solve_ivp(lambda N, y: [y[1], -(3.0 - 0.5 * y[1]**2) * (y[1] + dlnV(y[0]))],
                        [0, 200], [phi_st, -dlnV(phi_st)], events=ev, method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True)
        N_end = sol.t_events[0][0]; p60, v60 = sol.sol(N_end - 60.0); ep60 = 0.5 * v60**2
        V0 = A_S_OBS * 8.0 * np.pi**2 * ep60 / (Vn(p60) / (3.0 - ep60))
        c = np.log(V0 / RHO_DE0_MPL)
    phi_end, v_end = sol.y_events[0][0]
    rho_end = 1.5 * V0 * Vn(phi_end)
    phi_wall = N_s * (c**(-1.0 / (2.0 * n)))

    def dlnV_u(phi):
        x = abs(phi) / N_s; sgn = 1.0 if phi >= 0 else -1.0
        if x > 30.0:
            inv = x**(-2 * n); return c * (1.0 - inv), sgn * c * (2.0 * n / N_s) * (inv / x)
        x2n = x**(2 * n); d = 1.0 + x2n
        return c * x2n / d, sgn * c * (2.0 * n / N_s) * (x**(2 * n - 1)) / (d * d)

    def run_to_reh(lrr):
        rr0 = np.exp(lrr)
        def rhs(N, y):
            phi, v = y; u, dln = dlnV_u(phi); V = RHO_DE0_MPL * np.exp(u); rr = rr0 * np.exp(-4.0 * N)
            v2 = min(v * v, 5.999999); H2 = (V + rr) / (3.0 - 0.5 * v2)
            HpH = -0.5 * ((4.0 / 3.0) * rr + H2 * v2) / H2
            return [v, -(3.0 + HpH) * v - (V / H2) * dln]
        def ev_r(N, y):
            phi, v = y; u, _ = dlnV_u(phi); V = RHO_DE0_MPL * np.exp(u); rr = rr0 * np.exp(-4.0 * N)
            v2 = min(v * v, 5.999999); H2 = (V + rr) / (3.0 - 0.5 * v2)
            return rr - (0.5 * H2 * v2 + V)
        ev_r.terminal = True; ev_r.direction = 1
        s = solve_ivp(rhs, [0, 50], [phi_end, v_end], events=ev_r, method="DOP853", rtol=1e-9, atol=1e-12)
        if len(s.t_events[0]) == 0: return None
        Nr = s.t_events[0][0]
        return Nr, rr0 * np.exp(-4.0 * Nr), s.y_events[0][0]

    def find_lrr(logT_tgt):
        rtgt = (np.pi**2 / 30.0) * G_STAR_REH * ((10.0**logT_tgt) / MPL_GEV)**4
        est = np.log(rho_end) + (1.0 / 3.0) * np.log(rtgt / rho_end)
        lo, hi = est - 3.0, est + 3.0
        f = lambda x: -100.0 if run_to_reh(x) is None else np.log(run_to_reh(x)[1] / rtgt)
        while f(lo) > 0: lo -= 4.0
        while f(hi) < 0: hi += 4.0
        return brentq(f, lo, hi, xtol=1e-5)

    lrr_g = np.linspace(find_lrr(6.5), find_lrr(9.5), n_pts)
    n_tr = 0; n_fl = 0; w0s = []
    for lrr in lrr_g:
        Nr, rho_r, (pr, vr) = run_to_reh(lrr)
        Treh_G = MPL_GEV * (30.0 * rho_r / (np.pi**2 * G_STAR_REH))**0.25
        dN0 = np.log(Treh_G / T0_GEV) + (1.0 / 3.0) * np.log(G_STAR_REH / G_S_0)
        def rhs_l(dN, y):
            phi, v = y; u, dln = dlnV_u(phi); Vb = OM_DE_FID * np.exp(u)
            fg = RATIO_G + (1.0 - RATIO_G) * 0.5 * (1.0 + np.tanh((dN + 26.0) / 3.0))
            rr = fg * OM_R_FID * np.exp(-4.0 * dN); rm = OM_M_FID * np.exp(-3.0 * dN)
            v2 = min(v * v, 5.999999); E2 = (rm + rr + Vb) / (1.0 - v2 / 6.0)
            HpH = -0.5 * (3.0 * rm + 4.0 * rr + E2 * v2) / E2
            return [v, -(3.0 + HpH) * v - (3.0 * Vb / E2) * dln]
        s2 = solve_ivp(rhs_l, [-dN0, 0.0], [pr, vr], t_eval=[-np.log(11.0), 0.0], method="LSODA", rtol=1e-8, atol=1e-11)
        pz10 = abs(s2.y[0, 0]); p0, v0 = s2.y[0, 1], s2.y[1, 1]
        u0, _ = dlnV_u(p0); V0b = OM_DE_FID * np.exp(u0)
        E2_0 = (OM_M_FID + OM_R_FID + V0b) / (1.0 - v0 * v0 / 6.0); K0b = E2_0 * (v0 * v0 / 6.0)
        w0s.append((K0b - V0b) / (K0b + V0b))
        if pz10 > phi_wall: n_tr += 1
        elif pz10 < 0.8 * phi_wall: n_fl += 1
    f_tr = 100.0 * n_tr / n_pts; f_fl = 100.0 * n_fl / n_pts
    print(f"    (n={n}, N={N_s:3.1f}): c={c:.2f}, phi_wall={phi_wall:.3f} | Basin-II tracker={f_tr:5.1f}%, Basin-I flat={f_fl:5.1f}% | w0 in [{min(w0s):.4f}, {max(w0s):.4f}]")
    return f_tr, f_fl, min(w0s), max(w0s)

s23 = exp_plateau_unbroken_scan(2, 3.0, 31)
s33 = exp_plateau_unbroken_scan(3, 3.0, 31)
s34 = exp_plateau_unbroken_scan(3, 4.0, 31)
s43 = exp_plateau_unbroken_scan(4, 3.0, 31)
assert s23[0] > 60.0 and s33[0] > 65.0 and s34[0] > 65.0 and s43[0] > 45.0
assert abs(s34[3] - (-0.938)) < 0.02

print("\n  4E. Exp-Plateau Small-N Surviving Phase-Immune Corridor (N <= min(N_BK18, N_crit(n))):")
for n_c, N_s in [(1, 0.10), (1, 0.50), (1, 0.68), (1, 0.79), (2, 0.50), (2, 1.05), (3, 0.50), (3, 0.93), (4, 0.50), (4, 0.95)]:
    c_1 = 254.0
    def _dlnV_e(phi, n_c=n_c, N_s=N_s):
        x = abs(phi) / N_s
        if x > 40.0: return c_1 * (2.0 * n_c / N_s) * (x**(-2 * n_c - 1))
        x2n = x**(2 * n_c)
        return c_1 * (2.0 * n_c / N_s) * (x**(2 * n_c - 1)) / ((1.0 + x2n)**2)
    def _Vn_e(phi, n_c=n_c, N_s=N_s):
        x = abs(phi) / N_s
        return 1.0 if x > 40.0 else np.exp(-c_1 / (1.0 + x**(2 * n_c)))
    phi_st = (95.0 * 2.0 * n_c * (2.0 * n_c + 2.0) * c_1 * (N_s**(2 * n_c)))**(1.0 / (2.0 * n_c + 2.0))
    res_e = analyze_t1_class(f"Exp-Plat n={n_c}, N={N_s:.2f} (2402)", _dlnV_e, _Vn_e, phi_st, run_qft=False, show_inst=True)
    if (n_c, N_s) == (1, 0.68):
        assert res_e["inst"][2] < 0.036
    if (n_c, N_s) == (1, 0.79):
        assert res_e["inst"][2] > 0.036 and res_e["rs"][3] < 0.0365
    if (n_c, N_s) == (1, 0.10):
        assert res_e["inst"][1] > 0.972 and res_e["rs"][2] > 0.974

elapsed = time.time() - T_START_GLOBAL
print("\n" + "=" * 78)
print(f"ALL MODULES & ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s (exit 0).")
print("=" * 78)
