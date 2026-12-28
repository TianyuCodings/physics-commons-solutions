#!/usr/bin/env python3
"""
Standalone verification suite for PC-001700:
4D Spin-Resolved Hawking Evaporation in Dimension-6 and Dimension-8
Gravitational Effective Field Theory.

Uses only Python stdlib, numpy, and scipy. Runs cleanly under `python3 -W error`.
"""
import time
from fractions import Fraction
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


# ==============================================================================
# Core Metric & Potential Functions (Natural Units: G = hbar = c = 1, M = 1)
# ==============================================================================

def metric_Nf(r, eta9=0.0, eta58=0.0, gam1=0.0):
    """
    Horizon-factorized static spherically symmetric EFT metric:
        ds^2 = -N(r)^2 f(r) dt^2 + f(r)^{-1} dr^2 + r^2 dOmega^2
    Exact to O(eta9, eta58, gam1) with A(r)=N^2 f, B(r)=f sharing exact root f(r_H)=0.
      - Dimension-6 (de Rham-Francfort-Zhang 2005.13923, r_g=2M=2):
          eta9  = eps * d_9  (= pi * c_6 / (2 M^4) in Calmet-Kuipers 2108.06824,
                              = lambda_ev * l^4 / (32 M^4) in Cano et al. 2110.11378)
          eta58 = eps * (4 d_5 + d_8) (= 0 in R^3 frame; = -2*eta9 in Weyl^3 C^3 frame)
      - Dimension-8 (Cano et al. 2110.11378; Cardoso et al. 1808.08962 with eps1=-gam1):
          gam1  = epsilon_1 * l^6 / M^6 > 0 (positivity bound, Bellazzini et al. 1509.00851)
    """
    invr = 1.0 / r
    r2 = invr * invr
    r6 = r2 * r2 * r2
    r7 = r6 * invr
    r8 = r7 * invr
    r9 = r8 * invr
    r10 = r9 * invr
    r11 = r10 * invr
    r12 = r11 * invr

    n6 = -(21.0 * eta58 + 54.0 * eta9) * 64.0
    n9 = -1792.0 * gam1
    N = 1.0 + n6 * r6 + n9 * r9
    Np = -6.0 * n6 * r7 - 9.0 * n9 * r10
    Npp = 42.0 * n6 * r8 + 90.0 * n9 * r11

    b6 = (36.0 * eta58 + 108.0 * eta9) * 64.0
    b7 = (-33.0 * eta58 - 98.0 * eta9) * 128.0
    b9 = 4608.0 * gam1
    b10 = -8576.0 * gam1
    f = 1.0 - 2.0 * invr + b6 * r6 + b7 * r7 + b9 * r9 + b10 * r10
    fp = 2.0 * r2 - 6.0 * b6 * r7 - 7.0 * b7 * r8 - 9.0 * b9 * r10 - 10.0 * b10 * r11
    fpp = -4.0 * r2 * invr + 42.0 * b6 * r8 + 56.0 * b7 * r9 + 90.0 * b9 * r11 + 110.0 * b10 * r12
    return N, Np, Npp, f, fp, fpp


def ricci_Nf(r, N, Np, Npp, f, fp, fpp):
    """Exact Ricci scalar of ds^2 = -N^2 f dt^2 + f^{-1} dr^2 + r^2 dOmega^2."""
    return (
        -2.0 * f * Npp / N
        - 3.0 * fp * Np / N
        - fpp
        - 4.0 * f * Np / (N * r)
        - 4.0 * fp / r
        + 2.0 * (1.0 - f) / (r * r)
    )


def curvature_invariants_Nf(r, N, Np, Npp, f, fp, fpp):
    """Orthonormal-frame invariants R, C = R_{abcd}^2, R3 = R_{ab}^{cd}R_{cd}^{ef}R_{ef}^{ab}, C3 = Weyl^3."""
    A = N * N * f
    Ap = 2.0 * N * Np * f + N * N * fp
    App = 2.0 * (Np * Np + N * Npp) * f + 4.0 * N * Np * fp + N * N * fpp
    ap = Ap / (2.0 * A)
    app = (App * A - Ap * Ap) / (2.0 * A * A)
    K1 = f * (app + ap * ap) + 0.5 * fp * ap
    K2 = f * Ap / (2.0 * A * r)
    K3 = -fp / (2.0 * r)
    K4 = (1.0 - f) / (r * r)
    R = -2.0 * K1 - 4.0 * K2 + 4.0 * K3 + 2.0 * K4
    C = 4.0 * K1**2 + 8.0 * K2**2 + 8.0 * K3**2 + 4.0 * K4**2
    R3 = 8.0 * ((-K1)**3 + 2.0 * (-K2)**3 + 2.0 * (K3)**3 + K4**3)
    W = (-K1 + K4 + K2 - K3) / 6.0
    C3 = 96.0 * (W**3)
    return R, C, R3, C3


def find_rH_T(eta9=0.0, eta58=0.0, gam1=0.0):
    if eta9 == 0.0 and eta58 == 0.0 and gam1 == 0.0:
        return 2.0, 1.0 / (8.0 * np.pi)
    rH = brentq(lambda rr: metric_Nf(rr, eta9, eta58, gam1)[3], 1.5, 2.5, xtol=1e-15, rtol=1e-15)
    N, _, _, _, fp, _ = metric_Nf(rH, eta9, eta58, gam1)
    return rH, N * fp / (4.0 * np.pi)


def effective_k2_Nf(s, ell, r, omegas, parity='odd', xi=0.0, eta9=0.0, eta58=0.0, gam1=0.0, gam2=0.0):
    """Return k2 = V_eff(r, omega) - omega^2/c_s^2(r) in true tortoise dr/dr_* = N*f."""
    N, Np, Npp, f, fp, fpp = metric_Nf(r, eta9, eta58, gam1)
    A = N * N * f
    F = N * f
    Fp = Np * f + N * fp
    w2 = omegas * omegas

    if s == 0:
        V = A * (ell * (ell + 1.0)) / (r * r) + F * Fp / r
        if xi != 0.0:
            V = V + xi * A * ricci_Nf(r, N, Np, Npp, f, fp, fpp)
        return V - w2
    elif s == 1:
        return A * (ell * (ell + 1.0)) / (r * r) - w2
    elif s == 0.5:
        kap = float(ell)
        sqf = np.sqrt(f)
        W2 = kap * kap * A / (r * r)
        FdW = kap * N * sqf * (Np * f / r + 0.5 * N * fp / r - N * f / (r * r))
        return (W2 + FdW if parity == 'plus' else W2 - FdW) - w2
    elif s == 2:
        J = ell * (ell + 1.0)
        x = r / 2.0
        lam = J - 2.0
        if parity == 'odd':
            V_GR = J / (r * r) - 6.0 / (r**3)
            dV6 = 0.0
            if eta9 != 0.0 or eta58 != 0.0:
                # de Rham-Francfort-Zhang (2005.13923) Appendix B.3, r_g=2, d_10=0
                dV6 = (3.0 / (4.0 * x**9)) * (
                    eta58 * (24.0 - 7.0 * J * x)
                    + 6.0 * eta9 * (80.0 * (J - 6.0) * x * x + 5.0 * (230.0 - 19.0 * J) * x - 662.0)
                )
            dV8_1 = 0.0
            if gam1 != 0.0:
                # Cardoso et al. (1808.08962v4) Appendix A.1 with eps1_Cardoso = -gam1
                dV8_1 = gam1 * (256.0 / r**12) * (
                    15561.0 + r * (146.0 * J - 13509.0) + 9.0 * r * r * (324.0 - 8.0 * J + 7.0 * r * r * w2)
                )
            # Cano et al. (2110.11378) Appendix C.1, tilde{R} = (1/2) eps R
            dV8_2 = -gam2 * 1152.0 * lam * J / (r**10) if gam2 != 0.0 else 0.0
            cs2_inv = 1.0 / (1.0 - 288.0 * eta9 * (x - 1.0) / (x**6)) if eta9 != 0.0 else 1.0
            return F * (V_GR + dV6 + dV8_1 + dV8_2) - w2 * cs2_inv
        else:
            denom = lam * r + 6.0
            V_GR = (lam * lam * (lam + 2.0) * r**3 + 6.0 * lam * lam * r * r + 36.0 * lam * r + 72.0) / (
                r**3 * denom * denom
            )
            dV6 = 0.0
            if eta9 != 0.0 or eta58 != 0.0:
                # de Rham-Francfort-Zhang (2005.13923) Appendix B.3, r_g=2, d_10=0
                Dx = lam * x + 3.0
                term58 = eta58 * (
                    14.0 * lam**3 * J * x**4
                    + 6.0 * lam**2 * (13.0 * J - 16.0) * x**3
                    + 270.0 * lam**2 * x * x
                    + 558.0 * lam * x
                    + 432.0
                )
                term9 = eta9 * (
                    480.0 * (J - 6.0) * lam**3 * x**5
                    - 36.0 * lam**2 * (15.0 * J * J - 336.0 * J + 836.0) * x**4
                    - 60.0 * lam * (147.0 * J * J - 1304.0 * J + 2164.0) * x**3
                    - 36.0 * lam * (1073.0 * J - 3988.0) * x * x
                    - 12.0 * (5407.0 * J - 13460.0) * x
                    - 36648.0
                )
                dV6 = (-3.0 / (8.0 * x**9 * Dx**3)) * (term58 + term9)
            dV8_1 = 0.0
            if gam1 != 0.0:
                # Cardoso et al. (1808.08962v4) Appendix A.1 with eps1_Cardoso = -gam1
                dV8_1 = -gam1 * (128.0 / (r**12 * denom**3)) * (
                    -126.0 * r**4 * w2 * denom**3
                    + 230688.0
                    + 144.0 * (1984.0 * J - 4643.0) * r
                    + 36.0 * lam * (2249.0 * J - 10132.0) * r * r
                    + 18.0 * lam * (J * (321.0 * J - 4982.0) + 10696.0) * r**3
                    - 10.0 * lam * lam * (J * (13.0 * J + 469.0) - 2502.0) * r**4
                    + 9.0 * lam**3 * (J * (J + 14.0) + 144.0) * r**5
                )
            cs2_inv = 1.0 / (1.0 - 288.0 * eta9 * (x - 1.0) / (x**6)) if eta9 != 0.0 else 1.0
            return F * (V_GR + dV6 + dV8_1) - w2 * cs2_inv
    raise ValueError("Invalid spin")


def cano_V_odd(ell, r, w, lam_ev=0.0, eps1=0.0, eps2=0.0):
    """Independent static graviton odd potential from Cano et al. (2110.11378) Sec. 3.3 & Appendix C.1."""
    L = ell * (ell + 1.0)
    w2 = w * w
    V = (1.0 - 2.0 / r) * (L / r**2 - 6.0 / r**3)
    if lam_ev != 0.0:
        V = V + lam_ev * (
            102720.0 / r**10
            + 4.0 * (-34609.0 + 1754.0 * L) / r**9
            - 2.0 * (-30469.0 + 3204.0 * L) / r**8
            + 5.0 * (-1729.0 + 288.0 * L) / r**7
            - 2.5 / r**6 - 12.5 / r**5 + 1.25 * (-3.0 + 2.0 * L) / r**4
            + (752.0 / r**6 - 308.0 / r**5 - 10.0 / r**4 - 5.0 / r**3 - 2.5 / r**2) * w2
        )
    if eps1 != 0.0:
        V = V + eps1 * (
            -7502976.0 / r**13
            - 64.0 * (-162809.0 + 1090.0 * L) / r**12
            + 32.0 * (-150773.0 + 2232.0 * L) / r**11
            - 16.0 * (-46651.0 + 1152.0 * L) / r**10
            - 40.0 / r**9 - 20.0 / r**8 - 10.0 / r**7 - 5.0 / r**6 - 25.0 / r**5 + 2.5 * (-3.0 + 2.0 * L) / r**4
            + (-27264.0 / r**9 + 15808.0 / r**8 - 160.0 / r**7 - 80.0 / r**6
               - 40.0 / r**5 - 20.0 / r**4 - 10.0 / r**3 - 5.0 / r**2) * w2
        )
    if eps2 != 0.0:
        V = V + eps2 * (2304.0 * (L - 2.0) * L / r**11 - 1152.0 * (L - 2.0) * L / r**10)
    return V


def cano_V_even(ell, r, w, lam_ev=0.0, eps1=0.0):
    """Independent static graviton even potential from Cano et al. (2110.11378) Sec. 3.3 & Appendix C.2."""
    L = ell * (ell + 1.0)
    mu = L - 2.0
    Lam = mu + 6.0 / r
    w2 = w * w
    V = ((1.0 - 2.0 / r) / (Lam * Lam)) * (
        mu * mu * ((mu + 2.0) / r**2 + 6.0 / r**3) + (36.0 / r**4) * (mu + 2.0 / r)
    )
    if lam_ev != 0.0:
        num1 = (
            8364238848.0
            + 248832.0 * (-92541.0 + 19150.0 * L) * r
            + 20736.0 * (1308448.0 - 548805.0 * L + 42964.0 * L**2) * r**2
            + 3456.0 * (-5132084.0 + 3258299.0 * L - 516962.0 * L**2 + 13188.0 * L**3) * r**3
            - 1728.0 * (-4019168.0 + 3414047.0 * L - 812084.0 * L**2 + 37754.0 * L**3 + 2108.0 * L**4) * r**4
            - 96.0 * (16952832.0 - 17894441.0 * L + 5520092.0 * L**2 - 278082.0 * L**3 - 73184.0 * L**4 + 4736.0 * L**5) * r**5
            - 16.0 * (-13181184.0 + 16225522.0 * L - 5626732.0 * L**2 - 92978.0 * L**3 + 321100.0 * L**4 - 37831.0 * L**5 + 766.0 * L**6) * r**6
            + 8.0 * (-1451520.0 + 1816690.0 * L - 360884.0 * L**2 - 390702.0 * L**3 + 210364.0 * L**4 - 33683.0 * L**5 + 1476.0 * L**6) * r**7
            - 20.0 * L * (-17072.0 + 32584.0 * L - 25860.0 * L**2 + 10372.0 * L**3 - 2015.0 * L**4 + 144.0 * L**5) * r**8
            - 10.0 * (L - 2.0)**2 * L * (592.0 - 172.0 * L + L**2) * r**9
            + 10.0 * (L - 2.0)**3 * L * (-50.0 + 19.0 * L) * r**10
            + 5.0 * (L - 2.0)**4 * L * (-3.0 + 2.0 * L) * r**11
        )
        num2 = (
            1693440.0
            + 1152.0 * (-1899.0 + 341.0 * L) * r
            + 96.0 * (9864.0 - 3811.0 * L + 188.0 * L**2) * r**2
            + 16.0 * (-8640.0 + 5575.0 * L - 838.0 * L**2 + 94.0 * L**3) * r**3
            - 8.0 * L * (293.0 - 278.0 * L + 77.0 * L**2) * r**4
            - 20.0 * L * (1.0 + L)**2 * r**5
            - 10.0 * L * (-8.0 + 2.0 * L + L**2) * r**6
            - 5.0 * (L - 2.0)**2 * L * r**7
        )
        V = V + lam_ev * (num1 / (4.0 * L * r**15 * Lam**4) + w2 * num2 / (2.0 * L * r**9 * Lam**2))
    if eps1 != 0.0:
        num1 = (
            355663872000.0
            + 331776.0 * (-3019888.0 + 597283.0 * L) * r
            + 55296.0 * (21835984.0 - 8823125.0 * L + 685122.0 * L**2) * r**2
            + 9216.0 * (-87570496.0 + 54127539.0 * L - 8660268.0 * L**2 + 296918.0 * L**3) * r**3
            + 4608.0 * (70120960.0 - 58846013.0 * L + 14509004.0 * L**2 - 1028218.0 * L**3 + 9732.0 * L**4) * r**4
            - 768.0 * (100874496.0 - 107609577.0 * L + 36206620.0 * L**2 - 3932118.0 * L**3 + 56604.0 * L**4 + 2179.0 * L**5) * r**5
            - 128.0 * (-80416512.0 + 104530213.0 * L - 44699404.0 * L**2 + 6417646.0 * L**3 - 23804.0 * L**4 - 27265.0 * L**5 + 1042.0 * L**6) * r**6
            + 64.0 * (-9123840.0 + 13984507.0 * L - 7132820.0 * L**2 + 1105890.0 * L**3 + 112684.0 * L**4 - 34901.0 * L**5 + 2232.0 * L**6 + 72.0 * L**7) * r**7
            - 32.0 * L * (-27643.0 + 83732.0 * L - 97122.0 * L**2 + 54164.0 * L**3 - 14203.0 * L**4 + 1200.0 * L**5 + 72.0 * L**6) * r**8
            - 80.0 * L * (-566.0 + 4.0 * L + 6.0 * L**2 + 4.0 * L**3 + L**4) * r**9
            - 40.0 * L * (2134.0 - 860.0 * L + 6.0 * L**2 + 4.0 * L**3 + L**4) * r**10
            - 20.0 * L * (-3248.0 + 2632.0 * L - 516.0 * L**2 + 4.0 * L**3 + L**4) * r**11
            - 10.0 * (L - 2.0)**2 * L * (592.0 - 172.0 * L + L**2) * r**12
            + 10.0 * (L - 2.0)**3 * L * (-50.0 + 19.0 * L) * r**13
            + 5.0 * (L - 2.0)**4 * L * (-3.0 + 2.0 * L) * r**14
        )
        num2 = (
            -39518208.0
            - 23040.0 * (-2240.0 + 279.0 * L) * r
            + 2304.0 * (-9728.0 + 2389.0 * L + 190.0 * L**2) * r**2
            + 384.0 * (8448.0 - 2425.0 * L - 1146.0 * L**2 + 127.0 * L**3) * r**3
            - 320.0 * L * (335.0 - 338.0 * L + 83.0 * L**2) * r**4
            + 160.0 * L * (1.0 + L)**2 * r**5
            + 80.0 * L * (1.0 + L)**2 * r**6
            + 40.0 * L * (1.0 + L)**2 * r**7
            + 20.0 * L * (1.0 + L)**2 * r**8
            + 10.0 * L * (-8.0 + 2.0 * L + L**2) * r**9
            + 5.0 * (L - 2.0)**2 * L * r**10
        )
        V = V + eps1 * (num1 / (2.0 * L * r**18 * Lam**4) - w2 * num2 / (L * r**12 * Lam**2))
    return V


def schw_V_asymp(s, ell, parity='odd'):
    L = ell * (ell + 1.0)
    if s == 0:
        return {2: L, 3: 2.0 - 2.0 * L, 4: -4.0}
    if s == 1:
        return {2: L, 3: -2.0 * L}
    if s == 0.5:
        k = float(ell)
        sg = 1.0 if parity == 'plus' else -1.0
        return {2: k * k - sg * k, 3: -2.0 * k * k + 4.0 * sg * k, 4: -2.5 * sg * k,
                5: -sg * k, 6: -0.875 * sg * k, 7: -sg * k}
    if parity == 'odd':
        return {2: L, 3: -6.0 - 2.0 * L, 4: 12.0}
    lam = L - 2.0
    c_fnum = np.convolve([lam**2 * (lam + 2.0), 6.0 * lam**2, 36.0 * lam, 72.0], [1.0, -2.0])
    a = 6.0 / lam
    c_inv = np.array([((-1)**k) * (k + 1) * (a**k) for k in range(7)]) / (lam**2)
    c_tot = np.convolve(c_fnum, c_inv)
    return {2 + k: float(c_tot[k]) for k in range(6)}


def asymp_c_vec(omegas, vc, K=6, v2_override=None):
    c = np.zeros((K + 1, len(omegas)), dtype=np.complex128)
    c[0] = 1.0
    for m in range(1, K + 1):
        rhs = (4j * omegas * (m - 1) + (m - 1) * m) * c[m - 1]
        if m >= 2:
            rhs -= 2 * (m - 2) * (2 * m - 1) * c[m - 2]
        if m >= 3:
            rhs += 4 * (m - 3) * (m - 1) * c[m - 3]
        for j, vj in vc.items():
            if m + 1 - j >= 0:
                val = v2_override if (j == 2 and v2_override is not None) else vj
                rhs -= val * c[m + 1 - j]
        c[m] = rhs / (2j * omegas * m)
    return c


def greybody_vec(s, ell, omegas, parity='odd', xi=0.0, eta9=0.0, eta58=0.0, gam1=0.0, gam2=0.0,
                 rtol=1e-10, atol=1e-12):
    omegas = np.asarray(omegas, dtype=np.float64)
    gammas = np.zeros_like(omegas)
    w_min_thresh = 0.0 if ell <= 1 else 0.02 * (ell - 1.0)
    keep = omegas >= w_min_thresh
    if not np.any(keep):
        return gammas
    om_k = omegas[keep]
    n = len(om_k)
    rH, _ = find_rH_T(eta9, eta58, gam1)
    y0 = (1e-12 if s == 0.5 else 1e-8) * rH
    rstar_req = np.maximum(75.0, 12.0 * (ell + 1.5) / om_k)
    order = np.argsort(rstar_req)
    w_sorted = om_k[order]
    req_sorted = rstar_req[order]

    active_idx = np.arange(n)
    y_cur = y0
    psi_cur = np.ones(n, dtype=np.complex128)
    dpsi_cur = -1j * w_sorted
    gammas_sorted = np.empty(n, dtype=np.float64)
    vc = schw_V_asymp(s, ell, parity=parity)
    ks = np.arange(7)[:, None]

    max_req = float(np.max(req_sorted))
    stages = [st for st in [75.0, 140.0, 280.0, 600.0, 1400.0, 3500.0, 9000.0] if st < max_req] + [max_req]
    rs_cur = 0.0
    for rs_next in stages:
        if len(active_idx) == 0:
            break
        w_act = w_sorted[active_idx]
        m = len(w_act)
        st0 = np.empty(1 + 4 * m, dtype=np.float64)
        st0[0] = y_cur
        st0[1:1 + m] = psi_cur[active_idx].real
        st0[1 + m:1 + 2 * m] = psi_cur[active_idx].imag
        st0[1 + 2 * m:1 + 3 * m] = dpsi_cur[active_idx].real
        st0[1 + 3 * m:1 + 4 * m] = dpsi_cur[active_idx].imag

        def rhs(rs, st):
            rr = rH + st[0]
            N, _, _, f, _, _ = metric_Nf(rr, eta9, eta58, gam1)
            k2 = effective_k2_Nf(s, ell, rr, w_act, parity, xi, eta9, eta58, gam1, gam2)
            out = np.empty_like(st)
            out[0] = N * f
            out[1:1 + m] = st[1 + 2 * m:1 + 3 * m]
            out[1 + m:1 + 2 * m] = st[1 + 3 * m:1 + 4 * m]
            out[1 + 2 * m:1 + 3 * m] = k2 * st[1:1 + m]
            out[1 + 3 * m:1 + 4 * m] = k2 * st[1 + m:1 + 2 * m]
            return out

        sol = solve_ivp(rhs, (rs_cur, rs_next), st0, method='DOP853', rtol=rtol, atol=atol)
        st_end = sol.y[:, -1]
        y_cur = st_end[0]
        r_end = rH + y_cur
        psi_end = st_end[1:1 + m] + 1j * st_end[1 + m:1 + 2 * m]
        dpsi_end = st_end[1 + 2 * m:1 + 3 * m] + 1j * st_end[1 + 3 * m:1 + 4 * m]
        psi_cur[active_idx] = psi_end
        dpsi_cur[active_idx] = dpsi_end
        rs_cur = rs_next

        done_mask = req_sorted[active_idx] <= rs_next + 1e-9
        if np.any(done_mask):
            dp = np.where(done_mask)[0]
            w_d = w_act[dp]
            p_d = psi_end[dp]
            dp_d = dpsi_end[dp]
            N_e, _, _, f_e, _, _ = metric_Nf(r_end, eta9, eta58, gam1)
            ck = asymp_c_vec(w_d, vc, K=6)
            u_out = np.sum(ck * r_end**(-ks), axis=0)
            du_out = np.sum(-ks * ck * r_end**(-ks - 1), axis=0)
            d_out = 1j * w_d * u_out + N_e * f_e * du_out
            u_in, d_in = np.conj(u_out), np.conj(d_out)
            A_in = (p_d * d_out - dp_d * u_out) / (u_in * d_out - d_in * u_out)
            gammas_sorted[active_idx[dp]] = 1.0 / (np.abs(A_in)**2)
            active_idx = active_idx[~done_mask]

    g_k = np.empty(n, dtype=np.float64)
    g_k[order] = gammas_sorted
    gammas[keep] = g_k
    return gammas


def greybody_cano_vec(ell, omegas, parity='odd', lam_ev=0.0, eps1=0.0, eps2=0.0, rtol=1e-10, atol=1e-12):
    """Independent spin-2 greybody solver using Cano et al. (2110.11378) pseudo-tortoise equations."""
    omegas = np.asarray(omegas, dtype=np.float64)
    gammas = np.zeros_like(omegas)
    keep = omegas >= 0.02 * (ell - 1.0)
    if not np.any(keep):
        return gammas
    om_k = omegas[keep]
    n = len(om_k)
    r_plus = 2.0 * (1.0 - 5.0 / 16.0 * lam_ev - 5.0 / 8.0 * eps1)
    fac_H = np.sqrt(1.0 - 0.25 * lam_ev - 1.0 * eps1)
    y0 = 1e-8 * r_plus
    rstar_req = np.maximum(110.0, 14.0 * (ell + 1.5) / om_k)
    order = np.argsort(rstar_req)
    w_sorted = om_k[order]
    req_sorted = rstar_req[order]

    active_idx = np.arange(n)
    y_cur = y0
    psi_cur = np.ones(n, dtype=np.complex128)
    dpsi_cur = -1j * fac_H * w_sorted
    gammas_sorted = np.empty(n, dtype=np.float64)
    vc = schw_V_asymp(2, ell, parity=parity)
    ks = np.arange(7)[:, None]

    max_req = float(np.max(req_sorted))
    stages = [st for st in [110.0, 220.0, 450.0, 1000.0, 2500.0] if st < max_req] + [max_req]
    rs_cur = 0.0
    for rs_next in stages:
        if len(active_idx) == 0:
            break
        w_act = w_sorted[active_idx]
        m = len(w_act)
        st0 = np.empty(1 + 4 * m, dtype=np.float64)
        st0[0] = y_cur
        st0[1:1 + m] = psi_cur[active_idx].real
        st0[1 + m:1 + 2 * m] = psi_cur[active_idx].imag
        st0[1 + 2 * m:1 + 3 * m] = dpsi_cur[active_idx].real
        st0[1 + 3 * m:1 + 4 * m] = dpsi_cur[active_idx].imag

        def rhs(rs, st):
            y = st[0]
            rr = r_plus + y
            drdrs = y / (y + 2.0)
            V = cano_V_odd(ell, rr, w_act, lam_ev, eps1, eps2) if parity == 'odd' else cano_V_even(ell, rr, w_act, lam_ev, eps1)
            k2 = V - w_act * w_act
            out = np.empty_like(st)
            out[0] = drdrs
            out[1:1 + m] = st[1 + 2 * m:1 + 3 * m]
            out[1 + m:1 + 2 * m] = st[1 + 3 * m:1 + 4 * m]
            out[1 + 2 * m:1 + 3 * m] = k2 * st[1:1 + m]
            out[1 + 3 * m:1 + 4 * m] = k2 * st[1 + m:1 + 2 * m]
            return out

        sol = solve_ivp(rhs, (rs_cur, rs_next), st0, method='DOP853', rtol=rtol, atol=atol)
        st_end = sol.y[:, -1]
        y_cur = st_end[0]
        r_end = r_plus + y_cur
        drdrs_e = y_cur / (y_cur + 2.0)
        psi_end = st_end[1:1 + m] + 1j * st_end[1 + m:1 + 2 * m]
        dpsi_end = st_end[1 + 2 * m:1 + 3 * m] + 1j * st_end[1 + 3 * m:1 + 4 * m]
        psi_cur[active_idx] = psi_end
        dpsi_cur[active_idx] = dpsi_end
        rs_cur = rs_next

        done_mask = req_sorted[active_idx] <= rs_next + 1e-9
        if np.any(done_mask):
            dp = np.where(done_mask)[0]
            w_d = w_act[dp]
            p_d = psi_end[dp]
            dp_d = dpsi_end[dp]
            v2_ov = vc[2] + (-2.5 * lam_ev - 5.0 * eps1) * w_d * w_d
            ck = asymp_c_vec(w_d, vc, K=6, v2_override=v2_ov)
            u_out = np.sum(ck * r_end**(-ks), axis=0)
            du_out = np.sum(-ks * ck * r_end**(-ks - 1), axis=0)
            d_out = 1j * w_d * u_out + drdrs_e * du_out
            u_in, d_in = np.conj(u_out), np.conj(d_out)
            A_in = (p_d * d_out - dp_d * u_out) / (u_in * d_out - d_in * u_out)
            gammas_sorted[active_idx[dp]] = fac_H / (np.abs(A_in)**2)
            active_idx = active_idx[~done_mask]

    g_k = np.empty(n, dtype=np.float64)
    g_k[order] = gammas_sorted
    gammas[keep] = g_k
    return gammas


# ==============================================================================
# Verification Suites
# ==============================================================================

def suite_1_action_and_thermodynamics():
    print("=" * 92)
    print("SUITE 1: Reduced-Action Sign Audit, Daas-Laporte-Saueressig T_H Check, and Exact NNLO C^2")
    print("=" * 92)
    # 1a. Reduced-action stationarity on [3, 12] via 64-pt Gauss-Legendre with compactly supported bump
    xg, wg = np.polynomial.legendre.leggauss(64)
    a, b = 3.0, 12.0
    r = 0.5 * (b - a) * xg + 0.5 * (a + b)
    w = 0.5 * (b - a) * wg
    u, v = r - a, b - r
    p = u**4 * v**4
    pp = 4.0 * u**3 * v**4 - 4.0 * u**4 * v**3
    ppp = 12.0 * u**2 * v**4 - 32.0 * u**3 * v**3 + 12.0 * u**4 * v**2
    sc = 1.0 / np.max(p)
    p, pp, ppp = p * sc, pp * sc, ppp * sc

    def check_stationarity(label, eta9, eta58, gam1, alpha_R3, lam_C3, gam_C2):
        N0, N0p, N0pp, f0, f0p, f0pp = metric_Nf(r, eta9, eta58, gam1)

        def eval_S(dN, df):
            R, C, R3, C3 = curvature_invariants_Nf(
                r, N0 + dN * p, N0p + dN * pp, N0pp + dN * ppp,
                f0 + df * p, f0p + df * pp, f0pp + df * ppp,
            )
            return float(np.sum(w * (N0 + dN * p) * r * r * (R + alpha_R3 * R3 + lam_C3 * C3 + gam_C2 * C * C)))

        h = 1e-7
        dN = (eval_S(h, 0.0) - eval_S(-h, 0.0)) / (2.0 * h)
        df = (eval_S(0.0, h) - eval_S(0.0, -h)) / (2.0 * h)
        print(f"  {label:46s}: |dS/dN| = {abs(dN):.2e},  |dS/df| = {abs(df):.2e}")
        return abs(dN), abs(df)

    e_test = 1e-5
    dN_r3, df_r3 = check_stationarity("R + (32*eta9)*R^3   [Calmet-Kuipers 2108.06824]", e_test, 0.0, 0.0, 32.0 * e_test, 0.0, 0.0)
    dN_c3, df_c3 = check_stationarity("R + (32*eta9)*C^3   [Weyl^3, eta58 = -2*eta9]  ", e_test, -2.0 * e_test, 0.0, 0.0, 32.0 * e_test, 0.0)
    dN_c2, df_c2 = check_stationarity("R + gam1*C^2 (gam1>0) [Cano 2110.11378/Posit.] ", 0.0, 0.0, e_test, 0.0, 0.0, e_test)
    dN_bad, df_bad = check_stationarity("R + gam1*C^2 with Cardoso +eps1 sign [WRONG]   ", 0.0, 0.0, -e_test, 0.0, 0.0, e_test)
    assert max(dN_r3, df_r3, dN_c3, df_c3, dN_c2, df_c2) < 5e-9
    assert max(dN_bad, df_bad) > 1e-7  # Confirms opposite sign fails EOM by > 100x

    # 1b. Daas-Laporte-Saueressig (2311.15739) surface-gravity factor-of-4 check
    # In DLS, tilde_lambda = 32 * eta9 (at M=1): h(r) = N^2 f, f(r) = f with eta58 = -2*eta9.
    lam_dls = 1e-4
    rH_dls, T_dls = find_rH_T(eta9=lam_dls / 32.0, eta58=-2.0 * lam_dls / 32.0)
    T0 = 1.0 / (8.0 * np.pi)
    N_dls, _, _, _, fp_dls, _ = metric_Nf(rH_dls, eta9=lam_dls / 32.0, eta58=-2.0 * lam_dls / 32.0)
    rel_T_exact = (T_dls - T0) / T0
    rel_T_fp_only = (fp_dls / (4.0 * np.pi) - T0) / T0
    print(f"  DLS Weyl^3 (lam={lam_dls:g}): (T_exact-T0)/T0 = {rel_T_exact:.8e} (lam/8={lam_dls/8:.8e}), "
          f"f'/(4pi) only = {rel_T_fp_only:.8e} (lam/2={lam_dls/2:.8e})")
    assert abs(rel_T_exact / (lam_dls / 8.0) - 1.0) < 1e-3
    assert abs(rel_T_fp_only / (lam_dls / 2.0) - 1.0) < 1e-3

    # 1c. Rational NNLO O(gam1^2) C^2 thermodynamics (Cardoso 1808.08962v4 Appendix B)
    r1 = Fraction(-5, 8)
    ft_g2 = Fraction(-16384, 17 * 2**19) * (198305 - 231709 * 2 + 64584 * 4)
    fr_g2 = Fraction(-16384, 17 * 2**19) * (2513399 - 2370222 * 2 + 554472 * 4)
    r2_t = r1**2 - Fraction(-17, 4) * r1 - ft_g2
    r2_r = r1**2 - Fraction(11, 4) * r1 - fr_g2
    assert r2_t == r2_r == Fraction(-16019, 1088)
    dft_g2 = 2 * Fraction(-16384, 17) * (Fraction(-19 * 198305, 2**20) + Fraction(18 * 231709, 2**19) - Fraction(17 * 64584, 2**18))
    dfr_g2 = 2 * Fraction(-16384, 17) * (Fraction(-19 * 2513399, 2**20) + Fraction(18 * 2370222, 2**19) - Fraction(17 * 554472, 2**18))
    at1 = -2 * r1 + Fraction(-17, 4)
    at2 = (3 * r1**2 - 2 * r2_t) + Fraction(115, 4) * r1 + dft_g2
    ar1 = -2 * r1 + Fraction(11, 4)
    ar2 = (3 * r1**2 - 2 * r2_r) + Fraction(-445, 4) * r1 + dfr_g2
    p1 = at1 + ar1
    p2 = at2 + ar2 + at1 * ar1
    t1_ex = p1 / 2
    t2_ex = p2 / 2 - p1**2 / 8
    s1_ex = t1_ex / 2
    s2_ex = (t2_ex - t1_ex**2) / 5
    assert t1_ex == Fraction(1, 2) and t2_ex == Fraction(3367, 1088)
    assert s1_ex == Fraction(1, 4) and s2_ex == Fraction(619, 1088)
    print(f"  Exact NNLO C^2 (gam1>0): r_H/(2M) = 1 {r1}*g {r2_t}*g^2  ({float(r2_t):+.6f})")
    print(f"                           T_H/T_0  = 1 +{t1_ex}*g +{t2_ex}*g^2 ({float(t2_ex):+.6f})")
    print(f"                           S_W/S_0  = 1 +{s1_ex}*g +{s2_ex}*g^2 ({float(s2_ex):+.6f})")
    print("  [PASS] Suite 1 verified.\n")


def suite_2_conformal_go_and_ir():
    print("=" * 92)
    print("SUITE 2: Conformal Weyl Theorem, Exact Geometric Optics, and Das-Gibbons-Mathur IR Limit")
    print("=" * 92)
    # 2a. Exact rational geometric optics (r_ph = 3M = 3):
    #     delta(sigma_geo)/sigma_geo = -3 * delta_A(3),  delta(T_H^4)/T_H^4 = 4 * delta_T_H/T_H
    # Dim-6 R^3 (eta9 = pi*c6/2, eta58 = 0): delta_A(3) = 10*(pi*c6/2)*(2/3)^7 = 640*pi*c6/2187
    dA3_d58 = Fraction(-6, 1) * Fraction(2, 3)**6 + Fraction(9, 1) * Fraction(2, 3)**7
    assert dA3_d58 == 0
    dsig_R3 = -3 * Fraction(640, 2187)       # coeff of pi*c6
    dL_GO_R3 = Fraction(8, 1) + dsig_R3      # = +5192/729
    assert dsig_R3 == Fraction(-640, 729) and dL_GO_R3 == Fraction(5192, 729)
    # Dim-8 C^2 (gam1 > 0): delta_A(3) = 1024/3^9 - 1408/3^10 = 1664/59049
    dsig_C2 = -3 * (Fraction(1024, 3**9) - Fraction(1408, 3**10))
    dL_GO_C2 = Fraction(2, 1) + dsig_C2      # = +37702/19683
    assert dsig_C2 == Fraction(-1664, 19683) and dL_GO_C2 == Fraction(37702, 19683)
    print(f"  Conformal photon-sphere identity: dA_d58(3M) = {dA3_d58} (exact zero!)")
    print(f"  Dim-6 R^3/C^3 GO: d(ln sigma_geo) = {dsig_R3} ({float(dsig_R3):+.6f}), "
          f"d(ln L_GO)/d(pi c6) = {dL_GO_R3} ({float(dL_GO_R3):+.6f})  [Niehof SB: -2.0]")
    print(f"  Dim-8 C^2     GO: d(ln sigma_geo) = {dsig_C2} ({float(dsig_C2):+.6f}), "
          f"d(ln L_GO)/d(gam1)  = {dL_GO_C2} ({float(dL_GO_C2):+.6f})")

    # 2b. Das-Gibbons-Mathur IR universality (s=0, ell=0, w=0.002)
    w_ir = np.array([0.002])
    eps = 1e-5
    g0 = greybody_vec(0, 0, w_ir, 'odd', xi=0.0, rtol=1e-11, atol=1e-13)[0]
    for lbl, kw, exact_dA in [
        ("eta9 ", dict(eta9=eps), -20.0),
        ("eta58", dict(eta58=eps), -6.0),
        ("gam1 ", dict(gam1=eps), -1.25),
    ]:
        kw_m = {k: -v for k, v in kw.items()}
        gp = greybody_vec(0, 0, w_ir, 'odd', xi=0.0, rtol=1e-11, atol=1e-13, **kw)[0]
        gm = greybody_vec(0, 0, w_ir, 'odd', xi=0.0, rtol=1e-11, atol=1e-13, **kw_m)[0]
        dlnG = (gp - gm) / (2.0 * eps * g0)
        print(f"  IR s=0(xi=0,l=0,w=0.002) d(ln G)/d({lbl}) = {dlnG:+.6f}  (exact dA_H/A_H = {exact_dA:+.6f})")
        assert abs(dlnG - exact_dA) < 1e-2
    gp_c = greybody_vec(0, 0, w_ir, 'odd', xi=1.0 / 6.0, eta58=+eps, rtol=1e-11, atol=1e-13)[0]
    gm_c = greybody_vec(0, 0, w_ir, 'odd', xi=1.0 / 6.0, eta58=-eps, rtol=1e-11, atol=1e-13)[0]
    d_ir_conf = (gp_c - gm_c) / (2.0 * eps * g0)
    print(f"  IR s=0(xi=1/6,l=0,w=0.002) d(ln G)/d(eta58) = {d_ir_conf:+.3e}  (exact conformal = 0)")
    assert abs(d_ir_conf) < 1e-5
    print("  [PASS] Suite 2 verified.\n")


def suite_3_and_4_full_4d_greybody():
    print("=" * 92)
    print("SUITE 3: 4D Spin-Resolved Greybody Factors & Linear-Response Page Coefficients")
    print("=" * 92)
    T0 = 1.0 / (8.0 * np.pi)
    xg1, wg1 = np.polynomial.legendre.leggauss(28)
    xg2, wg2 = np.polynomial.legendre.leggauss(20)
    x_grid = np.concatenate([0.5 * 12.0 * (xg1 + 1.0), 12.0 + 0.5 * 20.0 * (xg2 + 1.0)])
    w_grid = np.concatenate([0.5 * 12.0 * wg1, 0.5 * 20.0 * wg2])
    om_grid = x_grid * T0

    def eval_P(s, ells, mfn, fer, par='odd', xi=0.0, eta9=0.0, eta58=0.0, gam1=0.0, gam2=0.0):
        tot_G = np.zeros_like(om_grid)
        for ell in ells:
            tot_G += mfn(ell) * greybody_vec(s, ell, om_grid, par, xi, eta9, eta58, gam1, gam2)
        stat = np.exp(x_grid) + 1.0 if fer else np.exp(x_grid) - 1.0
        P = (T0**2 / (2.0 * np.pi)) * np.sum(w_grid * x_grid * tot_G / stat)
        dPdlnT = (T0**2 / (2.0 * np.pi)) * np.sum(w_grid * x_grid**2 * tot_G * np.exp(x_grid) / (stat * stat))
        return float(P), float(dPdlnT / P)

    channels = [
        ("Scalar s=0 (xi=0)",     0,   range(0, 7), lambda l: 2 * l + 1, False, 'odd',   0.0),
        ("Scalar s=0 (xi=1/6)",   0,   range(0, 7), lambda l: 2 * l + 1, False, 'odd',   1.0 / 6.0),
        ("Fermion s=1/2 (+)",     0.5, range(1, 7), lambda k: 2 * k,     True,  'plus',  0.0),
        ("Fermion s=1/2 (-)",     0.5, range(1, 7), lambda k: 2 * k,     True,  'minus', 0.0),
        ("Vector s=1",            1,   range(1, 7), lambda l: 2 * l + 1, False, 'odd',   0.0),
        ("Graviton s=2 (odd)",    2,   range(2, 7), lambda l: 2 * l + 1, False, 'odd',   0.0),
        ("Graviton s=2 (even)",   2,   range(2, 7), lambda l: 2 * l + 1, False, 'even',  0.0),
    ]

    eps = 1e-5
    res = {}
    hdr = f"  {'Channel':20s} | {'P0*M^2':>12s} | {'c_T':>8s} | {'K6[R3]':>9s} | {'K6_pot':>9s} | {'d/d(eta58)':>10s} | {'K8[C2]':>9s} | {'K8_pot':>8s} | {'K8[Ct2]':>8s}"
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))

    for name, s, ells, mfn, fer, par, xi in channels:
        P0, cT = eval_P(s, ells, mfn, fer, par, xi)
        dp6 = 0.5 * (eval_P(s, ells, mfn, fer, par, xi, eta9=+eps)[0] - eval_P(s, ells, mfn, fer, par, xi, eta9=-eps)[0]) / (2.0 * eps * P0)
        dt6 = 2.0 * cT + dp6
        d58 = (eval_P(s, ells, mfn, fer, par, xi, eta58=+eps)[0] - eval_P(s, ells, mfn, fer, par, xi, eta58=-eps)[0]) / (2.0 * eps * P0)
        dp8 = (eval_P(s, ells, mfn, fer, par, xi, gam1=+eps)[0] - eval_P(s, ells, mfn, fer, par, xi, gam1=-eps)[0]) / (2.0 * eps * P0)
        dt8 = 0.5 * cT + dp8
        dt8_2 = (
            (eval_P(s, ells, mfn, fer, par, xi, gam2=+eps)[0] - eval_P(s, ells, mfn, fer, par, xi, gam2=-eps)[0]) / (2.0 * eps * P0)
            if (s == 2 and par == 'odd') else 0.0
        )
        res[name] = dict(P0=P0, cT=cT, d6=dt6, d6_pot=dp6, d58=d58, d8_1=dt8, d8_1_pot=dp8, d8_2=dt8_2)
        print(f"  {name:20s} | {P0:12.6e} | {cT:8.5f} | {dt6:+9.5f} | {dp6:+9.5f} | {d58:+10.2e} | {dt8:+9.5f} | {dp8:+8.5f} | {dt8_2:+8.5f}")

    # Assert exact physical & symmetry checks
    # 1. Fermion SUSY isospectrality (+ vs -)
    fp, fm = res["Fermion s=1/2 (+)"], res["Fermion s=1/2 (-)"]
    assert abs(fp['P0'] - fm['P0']) / fp['P0'] < 1e-7
    assert abs(fp['d6'] - fm['d6']) < 1e-5
    assert abs(fp['d8_1'] - fm['d8_1']) < 1e-5
    # 2. GR Graviton odd-even isospectrality
    go, ge = res["Graviton s=2 (odd)"], res["Graviton s=2 (even)"]
    assert abs(go['P0'] - ge['P0']) / go['P0'] < 1e-8
    # 3. Exact Conformal Field-Redefinition Invariance (d58 = 0 for xi=1/6, s=1/2, s=1, s=2 odd/even; nonzero for xi=0!)
    assert abs(res["Scalar s=0 (xi=0)"]['d58'] + 1.406) < 0.01
    for cname in ["Scalar s=0 (xi=1/6)", "Fermion s=1/2 (+)", "Fermion s=1/2 (-)",
                  "Vector s=1", "Graviton s=2 (odd)", "Graviton s=2 (even)"]:
        assert abs(res[cname]['d58']) < 2e-6, f"Conformal invariance failed for {cname}: {res[cname]['d58']}"
    # 4. Dimension-8 Positivity-Bound Anti-Freeze-Out: EVERY channel strictly positive for C^2 (gam1>0) and >=0 for Ct^2 (gam2>0)
    for cname, rdict in res.items():
        assert rdict['d8_1'] > 0.0, f"Dim-8 C^2 failed positivity for {cname}"
        assert rdict['d8_2'] >= 0.0
    assert go['d8_2'] > 7.3

    # Graviton total & parity asymmetry
    K6_g_tot = 0.5 * (go['d6'] + ge['d6'])
    K6_g_asy = 0.5 * (ge['d6'] - go['d6'])
    K8_1_g_tot = 0.5 * (go['d8_1'] + ge['d8_1'])
    K8_1_g_asy = 0.5 * (ge['d8_1'] - go['d8_1'])
    K8_2_g_tot = 0.5 * (go['d8_2'] + ge['d8_2'])
    print(f"\n  Graviton (2 pol): Dim-6 tot = {K6_g_tot:+.5f}, even-odd asym = {K6_g_asy:+.5f} (* pi c6 / M^4)")
    print(f"                    Dim-8 C^2 tot = {K8_1_g_tot:+.5f}, even-odd asym = {K8_1_g_asy:+.5f} (* gam1 / M^6)")
    print(f"                    Dim-8 Ct^2 tot = {K8_2_g_tot:+.5f}, odd-even asym = {K8_2_g_tot:+.5f} (* gam2 / M^6)")
    assert K6_g_tot > 5.0

    # Standard Model + Graviton Regimes
    print("\n  Standard Model + Graviton Aggregated Evaporation Coefficients:")
    s0m, s0c, s12, s1 = res["Scalar s=0 (xi=0)"], res["Scalar s=0 (xi=1/6)"], fp, res["Vector s=1"]
    regimes = [
        ("Pure Gravity (g only)",        0,  0,  0, 1, s0m),
        ("IR massless (gamma+g)",        0,  0,  2, 1, s0m),
        ("IR massless (3nu+gamma+g)",    0,  6,  2, 1, s0m),
        ("MeV regime (3nu+e+gamma+g)",   0, 10,  2, 1, s0m),
        ("Full UV SM + g (xi=0 Higgs)",  4, 90, 24, 1, s0m),
        ("Full UV SM + g (xi=1/6 Higgs)",4, 90, 24, 1, s0c),
    ]
    print(f"  {'Regime':30s} | {'alpha_0':>11s} | {'c_T^eff':>8s} | {'K6[R3]':>9s} | {'K6[C3]':>9s} | {'rho_eff':>9s} | {'K8[C2]':>8s} | {'K8[Ct2]':>9s}")
    print("  " + "-" * 109)
    sm_coeffs = {}
    for rname, n0, n12, n1, n2, sc in regimes:
        Pt = n0 * sc['P0'] + n12 * s12['P0'] + n1 * s1['P0'] + n2 * (go['P0'] + ge['P0'])
        cTe = (n0 * sc['P0'] * sc['cT'] + n12 * s12['P0'] * s12['cT'] + n1 * s1['P0'] * s1['cT']
               + n2 * (go['P0'] * go['cT'] + ge['P0'] * ge['cT'])) / Pt
        K6_R3 = (n0 * sc['P0'] * sc['d6'] + n12 * s12['P0'] * s12['d6'] + n1 * s1['P0'] * s1['d6']
                 + n2 * (go['P0'] * go['d6'] + ge['P0'] * ge['d6'])) / Pt
        K6_C3 = (n0 * sc['P0'] * (sc['d6'] - sc['d58']) + n12 * s12['P0'] * s12['d6'] + n1 * s1['P0'] * s1['d6']
                 + n2 * (go['P0'] * go['d6'] + ge['P0'] * ge['d6'])) / Pt
        K8_1 = (n0 * sc['P0'] * sc['d8_1'] + n12 * s12['P0'] * s12['d8_1'] + n1 * s1['P0'] * s1['d8_1']
                + n2 * (go['P0'] * go['d8_1'] + ge['P0'] * ge['d8_1'])) / Pt
        K8_2 = (n2 * go['P0'] * go['d8_2']) / Pt
        rho_eff = -0.5 * K6_R3  # Direct comparison to Niehof et al. (2506.15886v6) Sec. 7.1 (rho = +1)
        sm_coeffs[rname] = (K6_R3, K8_1)
        print(f"  {rname:30s} | {Pt:11.6e} | {cTe:8.5f} | {K6_R3:+9.5f} | {K6_C3:+9.5f} | {rho_eff:+9.5f} | {K8_1:+8.5f} | {K8_2:+9.6f}")
        assert K6_R3 > 5.0 and K6_C3 > 5.0 and rho_eff < -2.5 and K8_1 > 1.9 and K8_2 > 0.0
    print("  [PASS] Suite 3 verified.\n")

    # SUITE 4: Independent Full-Spectrum Spin-2 Cross-Check vs Cano et al. (2110.11378)
    print("=" * 92)
    print("SUITE 4: Independent Full-Spectrum Spin-2 Cross-Check vs Cano et al. (2110.11378)")
    print("=" * 92)
    stat_b = np.exp(x_grid) - 1.0
    for par in ['odd', 'even']:
        def P_cn(lam_ev=0.0, eps1=0.0, eps2=0.0):
            G = sum((2 * l + 1) * greybody_cano_vec(l, om_grid, par, lam_ev, eps1, eps2) for l in range(2, 7))
            return float((T0**2 / (2.0 * np.pi)) * np.sum(w_grid * x_grid * G / stat_b))

        P0_cn = P_cn()
        d6_cn = 16.0 * (P_cn(lam_ev=+32 * eps) - P_cn(lam_ev=-32 * eps)) / (2.0 * 32 * eps * P0_cn)
        d8_cn = (P_cn(eps1=+eps) - P_cn(eps1=-eps)) / (2.0 * eps * P0_cn)
        ref = go if par == 'odd' else ge
        rel6 = abs(ref['d6_pot'] - d6_cn) / abs(d6_cn)
        rel8 = abs(ref['d8_1_pot'] - d8_cn) / abs(d8_cn)
        print(f"  Graviton ({par:4s}) Dim-6 pot: deRham = {ref['d6_pot']:+10.6f}, Cano = {d6_cn:+10.6f}, rel_diff = {rel6:.2e}")
        print(f"  Graviton ({par:4s}) Dim-8 pot: Cardos = {ref['d8_1_pot']:+10.6f}, Cano = {d8_cn:+10.6f}, rel_diff = {rel8:.2e}")
        assert rel6 < 1e-5 and rel8 < 1e-5
    print("  [PASS] Suite 4 verified.\n")

    # SUITE 5: Spin-Ordered Perturbative Breakdown Mass Hierarchy & Niehof et al. (2506.15886) Audit
    print("=" * 92)
    print("SUITE 5: Spin-Ordered Perturbative Breakdown Thresholds (Dimension-6 & Dimension-8)")
    print("=" * 92)
    # Dim-6 (in units of |c6|^{1/4} M_P): condition |K6 * pi * c6 / M^4| = 1 => M_brk / (|c6|^{1/4} M_P) = (|K6|*pi)^{1/4}
    M_crit_N = (2.0 * np.pi)**0.25
    M_T_max = (10.0 * np.pi)**0.25
    K6_sm_val, K8_sm_val = sm_coeffs["Full UV SM + g (xi=0 Higgs)"]
    M_brk_6 = {
        "Even graviton (|dP/P|=1)": (abs(ge['d6']) * np.pi)**0.25,
        "Odd graviton  (|dP/P|=1)": (abs(go['d6']) * np.pi)**0.25,
        "Temp. maximum M_T^- (c6<0)": M_T_max,
        "Vector s=1    (|dP/P|=1)": (abs(s1['d6']) * np.pi)**0.25,
        "Full UV SM+g  (|dP/P|=1)": (abs(K6_sm_val) * np.pi)**0.25,
        "Fermion s=1/2 (|dP/P|=1)": (abs(fp['d6']) * np.pi)**0.25,
        "Scalar s=0    (|dP/P|=1)": (abs(s0m['d6']) * np.pi)**0.25,
        "Niehof M_crit (T_H=0)   ": M_crit_N,
    }
    print("  Dimension-6 Breakdown Hierarchy M_brk / (|c_6|^{1/4} M_P):")
    for k, v in M_brk_6.items():
        print(f"    {k:28s}: {v:.5f}  ({v/M_crit_N:.3f} x M_crit)")
    assert M_brk_6["Even graviton (|dP/P|=1)"] > M_brk_6["Odd graviton  (|dP/P|=1)"] > M_T_max > M_brk_6["Full UV SM+g  (|dP/P|=1)"] > M_crit_N

    # Dim-8 (in units of gamma1^{1/6} where gamma1 = eps1 * l^6): |K8 * gamma1 / M^6| = 1 => M_brk / gamma1^{1/6} = K8^{1/6}
    print("\n  Dimension-8 Breakdown Hierarchy M_brk / gamma1^{1/6}  (gamma1 = eps1 * l^6 > 0):")
    for k, coeff in [
        ("NNLO r_H  (|r2/r1| g = 1)", 16019.0 / (1088.0 * 0.625)),
        ("Even graviton  (|dP/P|=1)", ge['d8_1']),
        ("Graviton tot   (|dP/P|=1)", K8_1_g_tot),
        ("NNLO T_H  (|t2/t1| g = 1)", 3367.0 / (1088.0 * 0.5)),
        ("Odd graviton   (|dP/P|=1)", go['d8_1']),
        ("Vector s=1     (|dP/P|=1)", s1['d8_1']),
        ("Full UV SM+g   (|dP/P|=1)", K8_sm_val),
        ("Fermion s=1/2  (|dP/P|=1)", fp['d8_1']),
        ("Scalar s=0     (|dP/P|=1)", s0m['d8_1']),
        ("Naive |dT_H/T_H| = 1     ", 0.5),
    ]:
        print(f"    {k:28s}: gam1_hat_brk = {1.0/coeff:.5f},  M_brk/gamma1^(1/6) = {coeff**(1.0/6.0):.5f}")
    assert ge['d8_1'] > go['d8_1'] > s1['d8_1'] > fp['d8_1'] > s0m['d8_1'] > 0.5
    print("  [PASS] Suite 5 verified.\n")


if __name__ == "__main__":
    t_start = time.time()
    suite_1_action_and_thermodynamics()
    suite_2_conformal_go_and_ir()
    suite_3_and_4_full_4d_greybody()
    print("=" * 92)
    print(f"ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
    print("=" * 92)
