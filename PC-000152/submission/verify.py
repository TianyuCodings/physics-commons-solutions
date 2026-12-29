#!/usr/bin/env python3
"""
Independent verification script for Physics Commons PC-000152 (revised):
"Kähler and Supergravity Obstructions to Discrete-Symmetry Solutions of the
SUSY mu and Axion Quality Problems: Two-Term Interference, Phase-Conditioned
Bounds, and Anomaly-Free Classification"

Dependencies: Python 3 stdlib + numpy only (zero network, zero file I/O).
Verifies:
  Part 1 (Theorem 1): 100-digit Decimal exact N=1 SUGRA scalar potential
      verification for holomorphic, non-holomorphic, |Z|^2-coupled, and
      Polonyi (Z_0 = (sqrt(3)-1) M_P) Kähler operators (with 2D Newton
      Z-minimization), PLUS exact complex-phase two-term interference formula
      Delta V_hol(M) = 2 Re[m_{3/2} sum_I (D_I W)^* d_I M], exact cancellation
      at D_X W = D_Y W = 0 (both X^5 Y and X^6 in B_II, and X^4 Y^2 and X^6
      in B_IV, at Z_0 = 0 and Polonyi), and exact two-term superpotential
      formula for Level-II W_0^2 X^2 / M_P^5 and Y^{12} / M_P^9.
  Part 2 (Theorem 2): Universal SU(5) Z_M^R no-go theorem (all M = 3..200),
      exact Hessian/global-min algebra, adversarial 2,200,000-point stress test
      of all B_I..B_IV F_2 lower bounds (rigorous full-sum bounds for
      cos(phi_rel) <= 0, c_Z = 0), universal equal-mass ratio rho_{21},
      exact cancellation locus f|A_f| = m_0^2/|m_{3/2}| + 3|m_{3/2}|,
      full phase-resolved GSPQ benchmark & global-minimum boundary analysis,
      phase/genericity-conditioned gravity-mediation floors & escape limits,
      and complete audit of all 54 SU(5) Z_n^R models of Baer et al.
      (2505.09785 Table IV).
  Part 3 (Theorem 3): 't Hooft instanton Kähler no-go theorem, phase- and
      genericity-conditioned pure-MSSM rho_GS = 0 bound & cancellation tuning
      (Corollary 3a), audit of all 32 rows (all k, k', m branches) of
      Bhattiprolu-Martin (2106.14964) Table 3.6, all 22 rows of Table 3.7,
      all 27 perturbative N_DW = 1 models of Table 2.2, and MBGW Z_22
      (hep-ph/0212339 Table 3).
  Part 4 (Theorem 4): Kähler/SUGRA and matter-parity-flipped proton-safety
      analysis of Bhattiprolu-Martin's (2106.14964 Table 3.3) two non-R Z_36
      base-model symmetries (B_III p_W=p_K=12 vs B_IV p_W=8, p_K=6), modular-
      torsion obstruction gcd(6,n)=1 => D_eff_II <= 12, exhaustive primitive
      GUT-normalized scan up to n = 150, explicit rho_GS != 0 N_DW = 1
      constructions (Z_45^R, Z_75^R), and full two-term Z_36 (B_III, m=1)
      global-minimum benchmark.
"""

import math
import time
from math import gcd
from decimal import Decimal, getcontext
import numpy as np

T0 = time.perf_counter()

# Physical constants (Grilli di Cortona et al. 1511.02867)
MP_GEV = 2.435e18
CHI_QCD = (75.5e-3) ** 4  # 3.2492850625e-5 GeV^4
THETA_LIM = 1e-10

# Base models: ((mu_a, mu_b), (stab_a, stab_b), (qX, qY), qHuHd_unrescaled)
BASE_MODELS = {
    'B_I':   ((1, 1), (3, 1), (-1,  3), -2),
    'B_II':  ((2, 0), (3, 1), ( 1, -3), -2),
    'B_III': ((0, 2), (3, 1), (-1,  3), -6),
    'B_IV':  ((2, 0), (2, 2), ( 1, -1), -2),
}


# ==============================================================================
# PART 1: THEOREM 1 — 100-DIGIT N=1 SUGRA FORMULA & TWO-TERM INTERFERENCE
# ==============================================================================

getcontext().prec = 100
PI_DEC = Decimal('3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679')


class CD:
    """100-digit complex Decimal arithmetic."""
    __slots__ = ('r', 'i')

    def __init__(self, r, i=0):
        self.r = r if isinstance(r, Decimal) else Decimal(str(r))
        self.i = i if isinstance(i, Decimal) else Decimal(str(i))

    def __add__(self, o):
        o = o if isinstance(o, CD) else CD(o)
        return CD(self.r + o.r, self.i + o.i)

    def __sub__(self, o):
        o = o if isinstance(o, CD) else CD(o)
        return CD(self.r - o.r, self.i - o.i)

    def __mul__(self, o):
        o = o if isinstance(o, CD) else CD(o)
        return CD(self.r * o.r - self.i * o.i, self.r * o.i + self.i * o.r)

    def __truediv__(self, o):
        o = o if isinstance(o, CD) else CD(o)
        d = o.r * o.r + o.i * o.i
        return CD((self.r * o.r + self.i * o.i) / d,
                  (self.i * o.r - self.r * o.i) / d)

    def __neg__(self):
        return CD(-self.r, -self.i)

    def conj(self):
        return CD(self.r, -self.i)

    def abs2(self):
        return self.r * self.r + self.i * self.i

    def __pow__(self, n):
        res = CD(1)
        for _ in range(n):
            res = res * self
        return res


def dec_cos_sin(x):
    c = Decimal(1)
    s = x
    tc = Decimal(1)
    ts = x
    x2 = x * x
    for k in range(1, 55):
        tc = -tc * x2 / (Decimal(2 * k - 1) * Decimal(2 * k))
        c += tc
        ts = -ts * x2 / (Decimal(2 * k) * Decimal(2 * k + 1))
        s += ts
    return c, s


def expi_dec(x):
    c, s = dec_cos_sin(x)
    return CD(c, s)


def invert_3x3_hermitian(m):
    """Exact 3x3 matrix inverse K^{Jbar I} for K_{I Jbar}."""
    def det2(a, b, c, d):
        return a * d - b * c

    c00 = det2(m[1][1], m[1][2], m[2][1], m[2][2])
    c01 = -det2(m[1][0], m[1][2], m[2][0], m[2][2])
    c02 = det2(m[1][0], m[1][1], m[2][0], m[2][1])
    c10 = -det2(m[0][1], m[0][2], m[2][1], m[2][2])
    c11 = det2(m[0][0], m[0][2], m[2][0], m[2][2])
    c12 = -det2(m[0][0], m[0][1], m[2][0], m[2][1])
    c20 = det2(m[0][1], m[0][2], m[1][1], m[1][2])
    c21 = -det2(m[0][0], m[0][2], m[1][0], m[1][2])
    c22 = det2(m[0][0], m[0][1], m[1][0], m[1][1])
    detK = m[0][0] * c00 + m[0][1] * c01 + m[0][2] * c02
    return [
        [c00 / detK, c10 / detK, c20 / detK],
        [c01 / detK, c11 / detK, c21 / detK],
        [c02 / detK, c12 / detK, c22 / detK],
    ]


def sugra_V_general(Z, X, Y, MP, W0_val, f_Z, f_pq, kX, kY, a, b, c, d, c_nh, c_Z,
                    dW_op=None):
    """
    Exact N=1 SUGRA scalar potential for:
      W = W0_val + f_Z * Z + f_pq * X^{kX} Y^{kY} / MP [+ dW_op(X,Y)]
      K = |Z|^2 + |X|^2 + |Y|^2 + (M + M^*) + (M_Z + M_Z^*)
    where M = c_nh * MP^{2-p} * X^a Y^b (X^*)^c (Y^*)^d  (p = a+b+c+d),
          M_Z = c_Z * MP^{-p} * |Z|^2 * X^a Y^b (X^*)^c (Y^*)^d.
    dW_op, if given, is (cW_coef, aW, bW) adding cW_coef * X^aW Y^bW to W.
    """
    p = a + b + c + d
    MP2 = MP * MP
    MP_pow_nh = MP ** (p - 2)
    MP_pow_Z = MP ** p

    def mon(ax, by, cx, dy):
        if ax < 0 or by < 0 or cx < 0 or dy < 0:
            return CD(0)
        return (X ** ax) * (Y ** by) * (X.conj() ** cx) * (Y.conj() ** dy)

    M = c_nh * mon(a, b, c, d) / CD(MP_pow_nh)
    base_Z = c_Z * mon(a, b, c, d) / CD(MP_pow_Z)
    ZZ = Z * Z.conj()
    MZ = base_Z * ZZ
    K = Z.abs2() + X.abs2() + Y.abs2() + Decimal(2) * (M.r + MZ.r)

    dX_M = CD(a) * c_nh * mon(a - 1, b, c, d) / CD(MP_pow_nh)
    dY_M = CD(b) * c_nh * mon(a, b - 1, c, d) / CD(MP_pow_nh)
    dX_Ms = CD(c) * c_nh.conj() * mon(c - 1, d, a, b) / CD(MP_pow_nh)
    dY_Ms = CD(d) * c_nh.conj() * mon(c, d - 1, a, b) / CD(MP_pow_nh)

    dX_bZ = CD(a) * c_Z * mon(a - 1, b, c, d) / CD(MP_pow_Z)
    dY_bZ = CD(b) * c_Z * mon(a, b - 1, c, d) / CD(MP_pow_Z)
    dX_bZs = CD(c) * c_Z.conj() * mon(c - 1, d, a, b) / CD(MP_pow_Z)
    dY_bZs = CD(d) * c_Z.conj() * mon(c, d - 1, a, b) / CD(MP_pow_Z)

    KZ = Z.conj() + Z.conj() * (base_Z + base_Z.conj())
    KX = X.conj() + dX_M + dX_Ms + ZZ * (dX_bZ + dX_bZs)
    KY = Y.conj() + dY_M + dY_Ms + ZZ * (dY_bZ + dY_bZs)

    dXXb = (CD(a * c) * c_nh * mon(a - 1, b, c - 1, d)
            + CD(c * a) * c_nh.conj() * mon(c - 1, d, a - 1, b)) / CD(MP_pow_nh)
    dXYb = (CD(a * d) * c_nh * mon(a - 1, b, c, d - 1)
            + CD(c * b) * c_nh.conj() * mon(c - 1, d, a, b - 1)) / CD(MP_pow_nh)
    dYYb = (CD(b * d) * c_nh * mon(a, b - 1, c, d - 1)
            + CD(d * b) * c_nh.conj() * mon(c, d - 1, a, b - 1)) / CD(MP_pow_nh)

    dXXb_Z = (CD(a * c) * c_Z * mon(a - 1, b, c - 1, d)
              + CD(c * a) * c_Z.conj() * mon(c - 1, d, a - 1, b)) / CD(MP_pow_Z)
    dXYb_Z = (CD(a * d) * c_Z * mon(a - 1, b, c, d - 1)
              + CD(c * b) * c_Z.conj() * mon(c - 1, d, a, b - 1)) / CD(MP_pow_Z)
    dYYb_Z = (CD(b * d) * c_Z * mon(a, b - 1, c, d - 1)
              + CD(d * b) * c_Z.conj() * mon(c, d - 1, a, b - 1)) / CD(MP_pow_Z)

    K_ZZ = CD(1) + base_Z + base_Z.conj()
    K_ZX = Z.conj() * (dX_bZ + dX_bZs).conj()
    K_ZY = Z.conj() * (dY_bZ + dY_bZs).conj()
    K_XZ = K_ZX.conj()
    K_YZ = K_ZY.conj()
    K_XX = CD(1) + dXXb + ZZ * dXXb_Z
    K_XY = dXYb + ZZ * dXYb_Z
    K_YX = K_XY.conj()
    K_YY = CD(1) + dYYb + ZZ * dYYb_Z

    Kinv = invert_3x3_hermitian([[K_ZZ, K_ZX, K_ZY],
                                 [K_XZ, K_XX, K_XY],
                                 [K_YZ, K_YX, K_YY]])

    f_c = f_pq if isinstance(f_pq, CD) else CD(f_pq)
    W = W0_val + f_Z * Z + f_c * (X ** kX) * (Y ** kY) / CD(MP)
    WZ = f_Z
    WX = CD(kX) * f_c * (X ** (kX - 1)) * (Y ** kY) / CD(MP)
    WY = CD(kY) * f_c * (X ** kX) * (Y ** (kY - 1)) / CD(MP)
    if dW_op is not None:
        cW_coef, aW, bW = dW_op
        W = W + cW_coef * (X ** aW) * (Y ** bW)
        if aW > 0:
            WX = WX + CD(aW) * cW_coef * (X ** (aW - 1)) * (Y ** bW)
        if bW > 0:
            WY = WY + CD(bW) * cW_coef * (X ** aW) * (Y ** (bW - 1))

    D = [WZ + KZ * W / CD(MP2),
         WX + KX * W / CD(MP2),
         WY + KY * W / CD(MP2)]

    quad = CD(0)
    for I in range(3):
        for J in range(3):
            quad = quad + Kinv[J][I] * D[I] * D[J].conj()
    return (K / MP2).exp() * (quad.r - Decimal(3) * W.abs2() / MP2)


def run_part1_sugra():
    print("=" * 78)
    print("PART 1 (THEOREM 1): 100-DIGIT N=1 SUGRA FORMULA & TWO-TERM INTERFERENCE")
    print("=" * 78)
    MP = Decimal('2.435e18')
    m32 = Decimal('1e4')
    f_pq = Decimal('1')
    vX = Decimal('1e11')
    vY = Decimal('5.773502691896257645e10')
    ang = Decimal('0.7')
    X = CD(vX) * expi_dec(ang)
    Y = CD(vY) * expi_dec(Decimal(-3) * ang)

    # --- 1A. Z_0 = 0 (zero-VEV hidden sector): general holomorphic/non-holomorphic/M_Z ---
    W0 = CD(m32 * MP * MP)
    f_Z = CD(Decimal(3).sqrt() * m32 * MP)
    V0 = sugra_V_general(CD(0), X, Y, MP, W0, f_Z, f_pq, 3, 1, 5, 1, 0, 0, CD(0), CD(0))
    WX = CD(3) * CD(f_pq) * (X ** 2) * Y / CD(MP)
    WY = CD(f_pq) * (X ** 3) / CD(MP)

    test_cases = [
        ("Holomorphic X^5 Y (cK=1)",         5, 1, 0, 0, CD(1), CD(0)),
        ("Holomorphic X^5 Y (cZ=1, |Z|^2)",  5, 1, 0, 0, CD(0), CD(1)),
        ("Non-holomorphic X^4 Y^* (c=1)",    4, 0, 0, 1, CD(1), CD(0)),
        ("Non-holomorphic X^3 Y X^* (c=1)",  3, 1, 1, 0, CD(1), CD(0)),
        ("Non-holomorphic X^3 Y^*^3 (c=1)",  3, 0, 0, 3, CD(1), CD(0)),
        ("Non-holomorphic X^4 Y^* (cZ=1)",   4, 0, 0, 1, CD(0), CD(1)),
    ]
    for label, a, b, c, d, c_nh, c_Z in test_cases:
        h, hb = a + b, c + d
        p = h + hb
        V_exact = sugra_V_general(CD(0), X, Y, MP, W0, f_Z, f_pq, 3, 1, a, b, c, d, c_nh, c_Z)
        dV_num = V_exact - V0

        def mon(ax, by, cx, dy):
            if ax < 0 or by < 0 or cx < 0 or dy < 0:
                return CD(0)
            return (X ** ax) * (Y ** by) * (X.conj() ** cx) * (Y.conj() ** dy)

        M = c_nh * mon(a, b, c, d) / CD(MP ** (p - 2))
        MZ_eff = c_Z * mon(a, b, c, d) / CD(MP ** (p - 2))
        dX_M = CD(a) * c_nh * mon(a - 1, b, c, d) / CD(MP ** (p - 2))
        dY_M = CD(b) * c_nh * mon(a, b - 1, c, d) / CD(MP ** (p - 2))
        dX_Ms = CD(c) * c_nh.conj() * mon(c - 1, d, a, b) / CD(MP ** (p - 2))
        dY_Ms = CD(d) * c_nh.conj() * mon(c, d - 1, a, b) / CD(MP ** (p - 2))
        dXXb = (CD(a * c) * c_nh * mon(a - 1, b, c - 1, d)
                + CD(c * a) * c_nh.conj() * mon(c - 1, d, a - 1, b)) / CD(MP ** (p - 2))
        dXYb = (CD(a * d) * c_nh * mon(a - 1, b, c, d - 1)
                + CD(c * b) * c_nh.conj() * mon(c - 1, d, a, b - 1)) / CD(MP ** (p - 2))
        dYYb = (CD(b * d) * c_nh * mon(a, b - 1, c, d - 1)
                + CD(d * b) * c_nh.conj() * mon(c, d - 1, a, b - 1)) / CD(MP ** (p - 2))

        t1 = Decimal(h + hb - h * hb) * (m32 ** 2) * Decimal(2) * M.r
        t2 = Decimal(2) * (CD(m32) * (
            WX.conj() * (CD(1 - hb) * dX_M + CD(1 - h) * dX_Ms)
            + WY.conj() * (CD(1 - hb) * dY_M + CD(1 - h) * dY_Ms)
        )).r
        t3 = -(WX.conj() * WX * dXXb + WX.conj() * WY * dXYb
               + WY.conj() * WX * dXYb.conj() + WY.conj() * WY * dYYb).r
        tZ = Decimal(-3) * (m32 ** 2) * Decimal(2) * MZ_eff.r
        dV_th = t1 + t2 + t3 + tZ
        rel = abs(dV_num - dV_th) / abs(dV_th)
        assert rel < Decimal('1e-14'), f"SUGRA mismatch for {label}: rel={rel}"
        print(f"  [Z0=0] {label:34s}: dV={float(dV_num):+.6e} GeV^4, rel_err={float(rel):.2e}")

    # --- 1B. Polonyi hidden sector Z_0 = (sqrt(3)-1) M_P with 2D Newton Z-minimization ---
    sqrt3 = Decimal(3).sqrt()
    Z0_r = (sqrt3 - Decimal(1)) * MP
    beta_pol = Decimal(2) - sqrt3
    eK0_half = (Z0_r * Z0_r / (Decimal(2) * MP * MP)).exp()
    m_pol = m32 / eK0_half
    W0_pol = CD(m_pol * beta_pol * MP * MP)
    fZ_pol = CD(m_pol * MP)

    def minimize_Z_pol(c_nh, c_Z, Z_init):
        zr, zi = Z_init.r, Z_init.i
        step = Decimal('1e-10') * MP
        for _ in range(8):
            v0 = sugra_V_general(CD(zr, zi), X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, c_nh, c_Z)
            vrp = sugra_V_general(CD(zr + step, zi), X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, c_nh, c_Z)
            vrm = sugra_V_general(CD(zr - step, zi), X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, c_nh, c_Z)
            vip = sugra_V_general(CD(zr, zi + step), X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, c_nh, c_Z)
            vim = sugra_V_general(CD(zr, zi - step), X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, c_nh, c_Z)
            vpp = sugra_V_general(CD(zr + step, zi + step), X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, c_nh, c_Z)
            vmm = sugra_V_general(CD(zr - step, zi - step), X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, c_nh, c_Z)
            vpm = sugra_V_general(CD(zr + step, zi - step), X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, c_nh, c_Z)
            vmp = sugra_V_general(CD(zr - step, zi + step), X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, c_nh, c_Z)
            gr = (vrp - vrm) / (Decimal(2) * step)
            gi = (vip - vim) / (Decimal(2) * step)
            Hrr = (vrp - Decimal(2) * v0 + vrm) / (step * step)
            Hii = (vip - Decimal(2) * v0 + vim) / (step * step)
            Hri = (vpp - vpm - vmp + vmm) / (Decimal(4) * step * step)
            det = Hrr * Hii - Hri * Hri
            dzr = -(Hii * gr - Hri * gi) / det
            dzi = -(-Hri * gr + Hrr * gi) / det
            zr += dzr
            zi += dzi
            if abs(dzr) < Decimal('1e-35') * MP and abs(dzi) < Decimal('1e-35') * MP:
                break
        Z_fin = CD(zr, zi)
        return Z_fin, sugra_V_general(Z_fin, X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, c_nh, c_Z)

    Z_base, V_pol_base = minimize_Z_pol(CD(0), CD(0), CD(Z0_r, 0))
    for lbl, cK_t, cZ_t in [("Polonyi cK=1, cZ=0", CD(1), CD(0)),
                            ("Polonyi cK=0, cZ=1", CD(0), CD(1)),
                            ("Polonyi cK=1, cZ=0.5", CD(1), CD('0.5'))]:
        V_fix = sugra_V_general(Z_base, X, Y, MP, W0_pol, fZ_pol, f_pq, 3, 1, 5, 1, 0, 0, cK_t, cZ_t) - V_pol_base
        Z_min, V_min = minimize_Z_pol(cK_t, cZ_t, Z_base)
        V_rel = V_min - V_pol_base
        M_sc = (X ** 5) * Y / CD(MP ** 4)
        dX_sc = CD(5) * (X ** 4) * Y / CD(MP ** 4)
        dY_sc = (X ** 5) / CD(MP ** 4)
        v2_base = (CD(m32 * eK0_half) * (WX.conj() * dX_sc + WY.conj() * dY_sc)).r
        dV_pred = (cK_t.r * (Decimal(6) * (m32 ** 2) * Decimal(2) * M_sc.r + Decimal(2) * v2_base)
                   + cZ_t.r * ((Decimal(9) - Decimal(8) * sqrt3) * (m32 ** 2) * Decimal(2) * M_sc.r
                               + (Decimal(2) - Decimal(2) * sqrt3) * v2_base))
        rel = abs(V_rel - dV_pred) / abs(dV_pred)
        backreact = abs(V_rel - V_fix) / abs(V_fix)
        assert rel < Decimal('1e-14') and backreact < Decimal('1e-18')
        print(f"  [{lbl:20s}]: dV={float(V_rel):+.6e} GeV^4, rel_err={float(rel):.2e}, Z-backreact={float(backreact):.2e}")

    det_Z0 = 6 * 0 - 2 * (-3)
    det_pol = float(Decimal(6) * (Decimal(2) - Decimal(2) * sqrt3) - Decimal(2) * (Decimal(9) - Decimal(8) * sqrt3))
    assert det_Z0 == 6 and abs(det_pol - (-6 + 4 * math.sqrt(3))) < 1e-12
    print(f"  UV-coupling determinants (cK vs cZ): det(Z0=0)={det_Z0}, det(Polonyi)={det_pol:.6f} != 0  [PASS]")

    # --- 1C. Complex-phase two-term interference & exact cancellation at D_X W = D_Y W = 0 ---
    print("  [1C] Exact complex-phase two-term interference & D_X W = D_Y W = 0 cancellation:")
    # B_II at |Af| = 4 m0 (u = 1/sqrt(3)), |m32| = m0 = 10 TeV: test BOTH X^5 Y (Thm 2) and X^6 (Cor 3a)
    u_c = Decimal(1) / sqrt3
    vX_c = (u_c * m32 * MP).sqrt()
    vY_c = vX_c / sqrt3
    cK_arb = expi_dec(Decimal('0.29'))
    for op_lbl, kX, kY, vX_t, vY_t, a, b in [
        ("B_II X^5 Y (Thm 2)",   3, 1, vX_c, vY_c, 5, 1),
        ("B_II X^6   (Cor 3a)",  3, 1, vX_c, vY_c, 6, 0),
        ("B_IV X^4 Y^2 (Thm 2)", 2, 2, (Decimal('0.5') * m32 * MP).sqrt(), (Decimal('0.5') * m32 * MP).sqrt(), 4, 2),
        ("B_IV X^6   (Cor 3a)",  2, 2, (Decimal('0.5') * m32 * MP).sqrt(), (Decimal('0.5') * m32 * MP).sqrt(), 6, 0),
    ]:
        thX = Decimal('0.43')
        for mode_lbl, phi_m32, phi_Af in [
            ("constructive (phi_rel=pi)",  Decimal('0'),   PI_DEC),
            ("destructive  (phi_rel=0) ",  Decimal('0.7'), Decimal('-0.7')),
            ("generic      (phi_rel=1.2)", Decimal('0.7'), Decimal('0.5')),
        ]:
            # Minimize +2 Re(f Af X^{kX} Y^{kY} / MP) => kX*thX + kY*thY = pi - phi_Af
            thY = (PI_DEC - phi_Af - Decimal(kX) * thX) / Decimal(kY)
            Xt = CD(vX_t) * expi_dec(thX)
            Yt = CD(vY_t) * expi_dec(thY)
            m32_c = CD(m32) * expi_dec(phi_m32)
            W0_c = m32_c * CD(MP * MP)
            fZ_c = CD(sqrt3) * m32_c * CD(MP)
            V_b = sugra_V_general(CD(0), Xt, Yt, MP, W0_c, fZ_c, f_pq, kX, kY, a, b, 0, 0, CD(0), CD(0))
            V_p = sugra_V_general(CD(0), Xt, Yt, MP, W0_c, fZ_c, f_pq, kX, kY, a, b, 0, 0, cK_arb, CD(0))
            dV_num = V_p - V_b
            M_op = cK_arb * (Xt ** a) * (Yt ** b) / CD(MP ** (a + b - 2))
            dV1_only = Decimal(2) * (CD(a + b) * CD(m32 * m32) * M_op).r
            phi_rel = phi_m32 + phi_Af
            dV_th = Decimal(2) * (CD(a + b) * CD(m32 * m32) * (CD(1) - expi_dec(phi_rel)) * M_op).r
            if abs(dV_th) > Decimal('1e-10'):
                rel = abs(dV_num - dV_th) / abs(dV_th)
                assert rel < Decimal('1e-14'), f"Complex phase mismatch: {op_lbl} {mode_lbl}: rel={rel}"
            else:
                ratio_cancel = abs(dV_num) / abs(dV1_only)
                assert ratio_cancel < Decimal('1e-27'), f"Cancellation not exact: {ratio_cancel}"
        print(f"       {op_lbl:20s}: constructive/generic rel_err<1e-14, destructive |dV/dV1|<1e-27  [PASS]")

    # Also verify Polonyi cancellation of cK while cZ remains nonzero (coeff = 3 - 2*sqrt(3))
    f_bare_pol = Decimal(1) / eK0_half
    thX = Decimal('0.43')
    thY_dest = PI_DEC - Decimal(3) * thX
    Xd = CD(vX_c) * expi_dec(thX)
    Yd = CD(vY_c) * expi_dec(thY_dest)
    V_p0 = sugra_V_general(CD(Z0_r), Xd, Yd, MP, W0_pol, fZ_pol, f_bare_pol, 3, 1, 5, 1, 0, 0, CD(0), CD(0))
    dV_pcK = sugra_V_general(CD(Z0_r), Xd, Yd, MP, W0_pol, fZ_pol, f_bare_pol, 3, 1, 5, 1, 0, 0, CD(1), CD(0)) - V_p0
    dV_pcZ = sugra_V_general(CD(Z0_r), Xd, Yd, MP, W0_pol, fZ_pol, f_bare_pol, 3, 1, 5, 1, 0, 0, CD(0), CD(1)) - V_p0
    M_unit_d = (Xd ** 5) * Yd / CD(MP ** 4)
    dV1_pol = Decimal(6) * (m32 ** 2) * Decimal(2) * M_unit_d.r
    dV_pcZ_pred = (Decimal(3) - Decimal(2) * sqrt3) * (m32 ** 2) * Decimal(2) * M_unit_d.r
    assert abs(dV_pcK) / abs(dV1_pol) < Decimal('1e-14')
    assert abs(dV_pcZ - dV_pcZ_pred) / abs(dV_pcZ_pred) < Decimal('1e-14')
    print(f"       Polonyi at D_X W=D_Y W=0: |dV(cK)/dV1|={float(abs(dV_pcK)/abs(dV1_pol)):.2e}, "
          f"dV(cZ)={float(dV_pcZ):+.4e} GeV^4 (matches 3-2*sqrt(3) to <1e-14)  [PASS]")

    # --- 1D. Superpotential two-term formula: Level-II W_0^2 X^2 / M_P^5 (p=2) & Y^{12}/M_P^9 (p=12) ---
    for lbl, phi_Af in [("phi_rel=pi (Af<0)", PI_DEC), ("phi_rel=0  (Af>0)", Decimal(0))]:
        thY = PI_DEC - phi_Af - Decimal(3) * thX
        Xt = CD(vX_c) * expi_dec(thX)
        Yt = CD(vY_c) * expi_dec(thY)
        V_b = sugra_V_general(CD(0), Xt, Yt, MP, W0, f_Z, f_pq, 3, 1, 5, 1, 0, 0, CD(0), CD(0))
        # W_0^2 X^2 / MP^5 = (m32^2 / MP) X^2
        cW2 = CD(m32 * m32 / MP)
        V_w = sugra_V_general(CD(0), Xt, Yt, MP, W0, f_Z, f_pq, 3, 1, 5, 1, 0, 0, CD(0), CD(0),
                              dW_op=(cW2, 2, 0))
        dV_num = V_w - V_b
        dW_val = cW2 * (Xt ** 2)
        dV_th = Decimal(2) * (CD(m32) * (CD(-1) - CD(2) * expi_dec(phi_Af)) * dW_val).r
        rel = abs(dV_num - dV_th) / abs(dV_th)
        assert rel < Decimal('1e-13'), f"W0^2 X^2 mismatch: {rel}"
        # Y^12 / MP^9 (p=12)
        cW12 = CD(Decimal(1) / (MP ** 9))
        V_w12 = sugra_V_general(CD(0), Xt, Yt, MP, W0, f_Z, f_pq, 3, 1, 5, 1, 0, 0, CD(0), CD(0),
                                dW_op=(cW12, 0, 12))
        dV12_num = V_w12 - V_b
        dW12_val = cW12 * (Yt ** 12)
        dV12_th = Decimal(2) * (CD(m32) * (CD(9) - CD(12) * expi_dec(phi_Af)) * dW12_val).r
        rel12 = abs(dV12_num - dV12_th) / abs(dV12_th)
        assert rel12 < Decimal('1e-13'), f"Y^12 mismatch: {rel12}"
    print("  [1D] Superpotential two-term formula 2 Re[m32^*((p-3)-p*rho21*e^{i phi}) dW] verified for W0^2 X^2 & Y^12 (<1e-13)  [PASS]")


# ==============================================================================
# PART 2: THEOREM 2 — SU(5) Z_M^R NO-GO, PHASE-CONDITIONED BOUNDS & 54-MODEL AUDIT
# ==============================================================================

def lowest_hol(n, x, y, qx, qy, target, max_d=24):
    t = target % n
    for D in range(1, max_d + 1):
        hits = []
        for a in range(D + 1):
            b = D - a
            if (a * x + b * y) % n == t and (a * qx + b * qy) != 0:
                hits.append((a, b))
        if hits:
            return D, hits
    return max_d + 1, []


def lowest_nh(n, x, y, qx, qy, target, max_d=24):
    t = target % n
    for D in range(1, max_d + 1):
        hits = []
        for u in range(-D, D + 1):
            wa = D - abs(u)
            for w in ({wa, -wa}):
                if (u * x + w * y) % n == t and (u * qx + w * qy) != 0:
                    hits.append((u, w))
        if hits:
            return D, hits
    return max_d + 1, []


def compute_quality(n, r, x, y, qx, qy):
    pW, _ = lowest_hol(n, x, y, qx, qy, 2 * r)
    pK, _ = lowest_nh(n, x, y, qx, qy, 0)
    DI = min(pW + 2, pK + 4)
    DII = DI
    if r != 0:
        for k in range(1, 9):
            if 2 * k + 2 >= DII:
                break
            dW, _ = lowest_hol(n, x, y, qx, qy, 2 * r * (1 - k), max_d=DII - 2 * k - 2)
            if dW + 2 * k + 2 < DII:
                DII = dW + 2 * k + 2
        for s in range(1, 9):
            if 2 * s + 4 >= DII:
                break
            dK, _ = lowest_nh(n, x, y, qx, qy, 2 * r * s, max_d=DII - 2 * s - 4)
            if dK + 2 * s + 4 < DII:
                DII = dK + 2 * s + 4
    return pW, pK, DI, DII


def run_part2_su5_nogo():
    print("\n" + "=" * 78)
    print("PART 2 (THEOREM 2): SU(5) Z_M^R NO-GO, PHASE-CONDITIONED BOUNDS & 54-MODEL AUDIT")
    print("=" * 78)

    # 2A. Algebraic verification of R(Hu Hd) = 4r (mod M) for ALL M = 3..200
    rng = np.random.default_rng(42)
    for M in range(3, 201):
        for r in (1, 2 if M > 4 else 1):
            if (2 * r) % M == 0:
                continue
            q10 = [int(rng.integers(0, M)) for _ in range(3)]
            q5b = [int(rng.integers(0, M)) for _ in range(3)]
            for s_HuHd in range(M):
                A3 = (6 * r + sum(3 * q10[i] + q5b[i] - 4 * r for i in range(3))) % M
                A2 = (4 * r + sum(3 * q10[i] + q5b[i] - 4 * r for i in range(3)) + s_HuHd - 2 * r) % M
                assert ((A2 - A3) % M == 0) == ((s_HuHd - 4 * r) % M == 0)
    print("  [2A] SU(5) identity A2 - A3 = R(Hu Hd) - 4r (mod M) verified for M = 3..200  [PASS]")

    # 2B. Exact Hessian algebra, universal equal-mass rho_21 & 2.2M-point F_2 stress test
    N = 2_000_000
    r = 10.0 ** rng.uniform(-6, 4, N)
    u = 10.0 ** rng.uniform(-6, 6, N)
    N_near = 200_000
    r_near = rng.uniform(1e-4, 1.0 / math.sqrt(3.0) - 1e-6, N_near)
    u_crit = r_near / np.sqrt(1.0 - 3.0 * r_near ** 2)
    u_near = u_crit * (1.0 + rng.uniform(-1e-3, 1e-3, N_near))
    r = np.concatenate([r, r_near])
    u = np.concatenate([u, u_near])

    for _ in range(100):
        rt = float(10.0 ** rng.uniform(-2, 1))
        ut = float(10.0 ** rng.uniform(-2, 1))
        mX2_t = 3 * rt ** 2 - 3 * ut ** 2 * (1 - 3 * rt ** 2)
        Af_t = rt * (1 + 9 * ut ** 2) / ut
        vx = math.sqrt(ut)
        vy = rt * vx
        Vxx = 2 * mX2_t - 12 * Af_t * vx * vy + 108 * vx ** 2 * vy ** 2 + 30 * vx ** 4
        Vyy = 2.0 + 18 * vx ** 4
        Vxy = -6 * Af_t * vx ** 2 + 72 * vx ** 3 * vy
        det_exact = Vxx * Vyy - Vxy ** 2
        det_formula = 48.0 * (9 * ut ** 4 + (1 + 3 * rt ** 2) * ut ** 2 - rt ** 2)
        assert abs(det_exact - det_formula) <= 1e-9 * max(1.0, abs(det_formula))
        V_val = mX2_t * vx ** 2 + vy ** 2 - 2 * Af_t * vx ** 3 * vy + 9 * vx ** 4 * vy ** 2 + vx ** 6
        V_formula = 2.0 * ut * (rt ** 2 - ut ** 2)
        assert abs(V_val - V_formula) <= 1e-10 * max(1.0, abs(V_formula))
    print("  [2B-i] Exact X^3 Y Hessian det(H) = 48(9u^4+(1+3r^2)u^2-r^2) and V_stat = 2u(r^2-u^2)  [PASS]")

    for _ in range(100):
        rt = float(10.0 ** rng.uniform(-2, 1))
        ut = float(10.0 ** rng.uniform(-2, 1))
        mX2_t = rt ** 2 + 4 * ut ** 2 * rt ** 2 * (rt ** 2 - 1)
        Af_t = (1.0 / ut + 4 * ut * (1 + 2 * rt ** 2)) / 2.0
        vx = math.sqrt(ut)
        vy = rt * vx
        Vxx = 2 * mX2_t - 4 * Af_t * vy ** 2 + 8 * vy ** 4 + 48 * vx ** 2 * vy ** 2
        Vyy = 2.0 - 4 * Af_t * vx ** 2 + 48 * vx ** 2 * vy ** 2 + 8 * vx ** 4
        Vxy = -8 * Af_t * vx * vy + 32 * vx * vy ** 3 + 32 * vx ** 3 * vy
        det_exact = Vxx * Vyy - Vxy ** 2
        det_formula = 16.0 * rt ** 2 * (64 * ut ** 4 * rt ** 2 - (4 * ut ** 2 - 1) ** 2)
        V_val = mX2_t * vx ** 2 + vy ** 2 - 2 * Af_t * vx ** 2 * vy ** 2 + 4 * (vx ** 2 * vy ** 4 + vx ** 4 * vy ** 2)
        V_formula = ut * rt ** 2 * (1.0 - 4 * ut ** 2)
        assert abs(V_val - V_formula) <= 1e-10 * max(1.0, abs(V_formula))
        assert abs(det_exact - det_formula) <= 1e-9 * max(1.0, abs(det_formula))
    print("  [2B-ii] Exact X^2 Y^2 Hessian det(H) = 16r^2(64u^4 r^2-(4u^2-1)^2) and V_stat = ur^2(1-4u^2)  [PASS]")

    # Verify universal equal-mass ratio rho_21 = F_2 / (6 |m32| F_1) and cancellation locus
    for m0_v, m32_v in [(10e3, 10e3), (5e3, 10e3), (10e3, 6e3)]:
        Af_cancel = m0_v ** 2 / m32_v + 3.0 * m32_v
        # X^3 Y equal-mass (r = 1/sqrt(3)): f|Af| = m0*(1/(sqrt(3) u) + 3*sqrt(3)*u)
        u_123 = m32_v / (math.sqrt(3.0) * m0_v)
        Af_123 = m0_v * (1.0 / (math.sqrt(3.0) * u_123) + 3.0 * math.sqrt(3.0) * u_123)
        assert abs(Af_123 - Af_cancel) < 1e-10
        # X^2 Y^2 equal-mass (r = 1): 2 f|Af| = m0*(1/u + 12 u)
        u_4 = m32_v / (2.0 * m0_v)
        Af_4 = 0.5 * m0_v * (1.0 / u_4 + 12.0 * u_4)
        assert abs(Af_4 - Af_cancel) < 1e-10
        # Verify rho_21 = 1 for ALL monomials X^a Y^b (a+b=6) in all 4 models!
        for a in range(7):
            b = 6 - a
            r123 = 1.0 / math.sqrt(3.0)
            rho_123 = (u_123 * m0_v / (6.0 * m32_v)) * (3 * a * r123 + b / r123)
            rho_4 = (u_4 * m0_v / (3.0 * m32_v)) * (a * 1.0 + b)
            assert abs(rho_123 - 1.0) < 1e-12 and abs(rho_4 - 1.0) < 1e-12
    # Also verify strict phase-independent bound for global minima when m0 > |m32| (rho_21 >= m0/|m32| > 1):
    for m0_rat in (1.2, 1.5, 2.0):
        phis = np.linspace(0.0, 2.0 * math.pi, 1000, endpoint=False)
        assert np.all(np.abs(1.0 - m0_rat * np.exp(1j * phis)) >= (m0_rat - 1.0) - 1e-12)
    print("  [2B-iii] Universal equal-mass ratio rho_21, cancellation locus f|Af|=m0^2/|m32|+3|m32|, & m0>|m32| bound  [PASS]")

    # Adversarial 2.2M-point test of all F_2 bounds (full-sum bounds under cos(phi_rel) <= 0, c_Z = 0)
    mX2 = 3 * r ** 2 - 3 * u ** 2 * (1 - 3 * r ** 2)
    mX_abs = np.sqrt(np.abs(mX2))
    detH = 9 * u ** 4 + (1 + 3 * r ** 2) * u ** 2 - r ** 2
    loc = detH > 0
    glob = loc & (u >= r)

    F2_BI = u * (2 + 12 * r ** 2) / (r ** 2)
    F2_BII = u * (1 + 15 * r ** 2)
    F2_BIII = u * (3 + 9 * r ** 2) / (r ** 4)

    assert np.all(F2_BI[loc] > 2 * math.sqrt(6))
    assert np.all(F2_BI[glob] >= 4 * math.sqrt(6) - 1e-12)
    assert np.all(F2_BII[loc] / np.maximum(mX_abs[loc], 1e-30) >= 1.0 / math.sqrt(3) - 1e-12)
    glob_pos = glob & (mX2 > 0)
    assert np.all(F2_BII[glob_pos] / mX_abs[glob_pos] >= 2 * math.sqrt(15) / 3.0 - 1e-12)
    b3_rhs = np.minimum(18 * math.sqrt(3), 9 * math.sqrt(3) / np.sqrt(np.maximum(mX_abs[glob], 1e-30)))
    assert np.all(F2_BIII[glob] >= b3_rhs - 1e-12)
    assert np.all(F2_BIII[glob & (mX2 <= 0)] > 18 * math.sqrt(3))

    mX2_4 = r ** 2 + 4 * u ** 2 * r ** 2 * (r ** 2 - 1)
    detH_4 = 64 * (u ** 4) * (r ** 2) - (4 * u ** 2 - 1) ** 2
    glob4 = (mX2_4 > 0) & (detH_4 > 0) & (2 * u >= 1.0)
    F2_BIV = u * (4 * r ** 2 + 8 * r ** 4)
    assert np.all(F2_BIV[glob4] / np.sqrt(mX2_4[glob4]) > 2.0)

    print("  [2B-iv] 2.2M-point adversarial F_2 stress test (full-sum bounds for cos(phi_rel)<=0, c_Z=0): ZERO violations!")
    print(f"          B_I   local  min F2/mY   = {F2_BI[loc].min():.5f} (> 2*sqrt(6)={2*math.sqrt(6):.5f})")
    print(f"          B_I   global min F2/mY   = {F2_BI[glob].min():.5f} (>= 4*sqrt(6)={4*math.sqrt(6):.5f})")
    print(f"          B_II  ALL    min F2/|mX| = {(F2_BII[loc]/np.maximum(mX_abs[loc],1e-30)).min():.5f} (>= 1/sqrt(3)={1/math.sqrt(3):.5f})")
    print(f"          B_II  glob+  min F2/mX   = {(F2_BII[glob_pos]/mX_abs[glob_pos]).min():.5f} (>= 2*sqrt(15)/3={2*math.sqrt(15)/3:.5f})")
    print(f"          B_III global min F2/rhs  = {(F2_BIII[glob]/b3_rhs).min():.5f} (>= 1.00000)")
    print(f"          B_IV  global min F2/mX   = {(F2_BIV[glob4]/np.sqrt(mX2_4[glob4])).min():.5f} (> 2.00000)")

    # 2C. Flagship Z_24^R hyCCK/GSPQ benchmark (full phase-resolved analysis) & conditioned floors
    m0 = m32 = 1e4
    a_rat = 3.55
    u_gspq = (a_rat + math.sqrt(a_rat ** 2 - 12.0)) / (6.0 * math.sqrt(3.0))
    rho_gspq = math.sqrt(3.0) * u_gspq
    vX = math.sqrt(u_gspq * m0 * MP_GEV)
    vY = vX / math.sqrt(3.0)
    V_gspq = 2.0 * m0 ** 2 * (vX ** 2) * (1.0 / 3.0 - u_gspq ** 2)
    assert V_gspq > 0 and abs(rho_gspq - 0.721035) < 1e-5
    DV1 = 6.0 * (m32 ** 2) * (vX ** 5) * vY / (MP_GEV ** 4)
    DV2 = DV1 * rho_gspq
    DVZ = 3.0 * (m32 ** 2) * (vX ** 5) * vY / (MP_GEV ** 4)
    dt1 = (2.0 / 3.0) * DV1 / CHI_QCD
    dt2 = (2.0 / 3.0) * DV2 / CHI_QCD
    dt_gspq_max = dt1 + dt2              # phi_rel = pi (Af = -35.5 TeV, m32 > 0)
    dt_gspq_min = abs(dt1 - dt2)         # phi_rel = 0  (worst-case destructive)
    dt_W02_t1 = (2.0 / 3.0) * ((m32 ** 3) * (vX ** 2) / MP_GEV) / CHI_QCD
    dt_W02_min = abs(2 * rho_gspq - 1.0) * dt_W02_t1  # phi_rel = pi
    dt_W02_max = (2 * rho_gspq + 1.0) * dt_W02_t1     # phi_rel = 0
    assert 5.87e4 < dt_gspq_min < 5.88e4 and 3.62e5 < dt_gspq_max < 3.63e5
    assert 3.77e19 < dt_W02_min < 3.78e19 and 2.08e20 < dt_W02_max < 2.09e20

    # Global-minimum boundary |Af| = 40 TeV (u = 1/sqrt(3), rho21 = 1)
    u_glob = 1.0 / math.sqrt(3.0)
    vX_gl = math.sqrt(u_glob * m0 * MP_GEV)
    vY_gl = vX_gl / math.sqrt(3.0)
    dt1_gl = (2.0 / 3.0) * (6.0 * (m32 ** 2) * (vX_gl ** 5) * vY_gl / (MP_GEV ** 4)) / CHI_QCD
    dt_gl_pi = 2.0 * dt1_gl  # constructive (Af = -40 TeV)
    eps_gl = THETA_LIM / dt1_gl
    dtZ_gl_Z0 = 0.5 * dt1_gl
    dtZ_gl_Pol = abs(3.0 - 2.0 * math.sqrt(3.0)) / 6.0 * dt1_gl
    dt_W02_gl_0 = 3.0 * (2.0 / 3.0) * ((m32 ** 3) * (vX_gl ** 2) / MP_GEV) / CHI_QCD

    print(f"  [2C] Z_24^R hyCCK/GSPQ benchmark (m32=m0=10 TeV, |Af|=35.5 TeV, lam=0.036):")
    print(f"       vX={vX:.4e}, vY={vY:.4e} GeV, mu={0.036*vX**2/MP_GEV:.2f} GeV, V_min={V_gspq:+.3e} GeV^4 (>0 metastable), rho21={rho_gspq:.6f}")
    print(f"       O_K=X^5Y (c_Z=0): dV1={DV1:.4f}, dV2={DV2:.4f} GeV^4 => full two-term range over all phi_rel:")
    print(f"         [{dt_gspq_min:.3e} (phi_rel=0), {dt_gspq_max:.3e} (phi_rel=pi)] |c_K sin delta_tot|")
    print(f"       Level-II W0^2 X^2/MP^5 exact two-term range over all phi_rel:")
    print(f"         [{dt_W02_min:.3e} (phi_rel=pi), {dt_W02_max:.3e} (phi_rel=0)] |c_W2 sin delta_W|")
    print(f"       Global-min boundary |Af|=40 TeV (u=1/sqrt(3), rho21=1): vX={vX_gl:.4e} GeV, dt1={dt1_gl:.3e} ({dt1_gl/dt1:.3f}x GSPQ dt1)")
    print(f"         Af=-40 TeV (phi_rel=pi): full dt_K={dt_gl_pi:.3e} ({dt_gl_pi/dt_gspq_max:.3f}x GSPQ constructive)")
    print(f"         Af=+40 TeV (phi_rel=0) : dV1+dV2=0 (requires eps_cancel<{eps_gl:.2e}), while M_Z gives {dtZ_gl_Z0:.3e} (Z0=0) / {dtZ_gl_Pol:.3e} (Pol) and W0^2X^2 gives {dt_W02_gl_0:.3e}")

    # Phase- and genericity-conditioned gravity-mediation floors (m32 = m0 = 2 TeV, |mu| = 100 GeV, lam = 1)
    fac_fl = (2.0 / 3.0) * (100.0 ** 3) / (MP_GEV * CHI_QCD)
    print("       Conditioned floors (|m32|=m0=2 TeV, |mu|=100 GeV, lam=1; cos(phi_rel)<=0, c_Z=0 or kappa_gen>=1):")
    for bname, F1, F2l, F2g in [
        ('B_I',   math.sqrt(3),     6.0,                6 * math.sqrt(3)),
        ('B_II',  1 / math.sqrt(3), 2.0,                2 * math.sqrt(3)),
        ('B_III', 3 * math.sqrt(3), 18.0,               18 * math.sqrt(3)),
        ('B_IV',  1.0,              2 * math.sqrt(3),   6.0),
    ]:
        dt1_f = fac_fl * 6 * F1 * (2e3 ** 2)
        dt_loc_cos = dt1_f * (2.0 / math.sqrt(3.0))
        dt_glob_cos = dt1_f * math.sqrt(2.0)
        dt_glob_pi = 2.0 * dt1_f
        m32_max = math.sqrt(THETA_LIM / (fac_fl * 6 * F1))
        eps_fl = THETA_LIM / dt1_f
        assert dt1_f > 0.1
        print(f"         {bname:5s}: dt_full >= {dt1_f:.4f} (loc>{dt_loc_cos:.4f}, glob>={dt_glob_cos:.4f}, phi=pi glob>={dt_glob_pi:.4f}), "
              f"m32_max={m32_max*1e3:.2f} MeV/sqrt(kappa), cancel tuning eps<{eps_fl:.2e}")
    dt2_BII_gen = fac_fl * (2e3 / math.sqrt(3)) * 2e3
    dt2_BII_geng = fac_fl * (2 * math.sqrt(15) / 3 * 2e3) * 2e3
    assert dt2_BII_gen > 0.019 and dt2_BII_geng > 0.087
    print(f"         B_II general mX!=mY (|mX|=|m32|=2 TeV, cos(phi_rel)<=0, c_Z=0): dt_full(ALL)>={dt2_BII_gen:.3e}, dt_full(glob+)>={dt2_BII_geng:.3e}")

    # 2D. Complete audit of all 54 SU(5) Z_n^R models of Baer et al. (2505.09785 Table IV)
    ZNR = {4: (0, 0), 6: (4, 0), 8: (0, 4), 12: (4, 0), 24: (16, 12)}
    total_54 = deg3_count = pW10_count = 0
    breakdown = {}
    for bname, ((ma, mb), (sa, sb), (qx, qy), _) in BASE_MODELS.items():
        breakdown[bname] = 0
        for M, (qHu, qHd) in ZNR.items():
            rHuHd = (qHu + qHd) % M
            assert rHuHd == 4 % M
            for rx in range(M):
                for ry in range(M):
                    if (ma * rx + mb * ry + rHuHd) % M != 2 % M:
                        continue
                    if (sa * rx + sb * ry) % M != 2 % M:
                        continue
                    if (rx + rHuHd) % M == 2 % M or (ry + rHuHd) % M == 2 % M:
                        continue
                    total_54 += 1
                    breakdown[bname] += 1
                    pW, pK, DI, DII = compute_quality(M, 1, rx, ry, qx, qy)
                    pKh, _ = lowest_hol(M, rx, ry, qx, qy, 0)
                    assert pKh <= 6 and pK <= 6 and DI <= 10 and DII <= 8
                    if pW <= 3:
                        deg3_count += 1
                    if pW >= 10:
                        pW10_count += 1
    assert total_54 == 54 and breakdown == {'B_I': 7, 'B_II': 10, 'B_III': 21, 'B_IV': 16}
    assert deg3_count == 33 and pW10_count == 4
    print(f"  [2D] Complete audit of Baer et al. (2505.09785 Table IV): {total_54} models {breakdown}")
    print("       ALL 54/54 satisfy pK_hol<=6, D_eff_I<=10, D_eff_II<=8; 33/54 allow deg<=3 PQ-violating W; 4/54 have pW=10  [PASS]")


# ==============================================================================
# PART 3: THEOREM 3 — 't HOOFT INSTANTON KÄHLER NO-GO & 2106.14964 / MBGW AUDIT
# ==============================================================================

def run_part3_instanton():
    print("\n" + "=" * 78)
    print("PART 3 (THEOREM 3): 't HOOFT INSTANTON KÄHLER NO-GO & LITERATURE AUDIT")
    print("=" * 78)

    # 3A. Phase- and genericity-conditioned pure-MSSM rho_GS = 0 bound (M_inst = O_mu^3, deg = 6)
    for m32_v, mu_v, lam_v, expect_min in [(1e3, 100.0, 1.0, 0.15),
                                           (2e3, 100.0, 1.0, 0.60),
                                           (1e3, 100.0, 4 * math.pi, 7.6e-5)]:
        dt1 = 12.0 * (m32_v ** 2) * ((mu_v / lam_v) ** 3) / (MP_GEV * CHI_QCD)
        assert dt1 > expect_min
    dt1_1TeV = 12.0 * (1e3 ** 2) * (100.0 ** 3) / (MP_GEV * CHI_QCD)
    dt1_4pi = 12.0 * (1e3 ** 2) * ((100.0 / (4 * math.pi)) ** 3) / (MP_GEV * CHI_QCD)
    m32_max_inst = math.sqrt(THETA_LIM * MP_GEV * CHI_QCD / (12.0 * 100.0 ** 3))
    eps_1TeV = THETA_LIM / dt1_1TeV
    eps_4pi = THETA_LIM / dt1_4pi
    print(f"  [3A] Pure-MSSM rho_GS=0 (M_inst = O_mu^3, conditioned on cos(phi_rel)<=0, c_Z=0 or kappa_gen>=1):")
    print(f"       Delta theta_1(1 TeV, 100 GeV, lam=1) = {dt1_1TeV:.4f}, m32_max = {m32_max_inst*1e3:.2f} MeV/sqrt(kappa_gen)")
    print(f"       At lam=4pi: Delta theta_1 = {dt1_4pi:.3e}; cancellation escape requires kappa_gen < {eps_1TeV:.2e} (lam=1) or < {eps_4pi:.2e} (lam=4pi)  [PASS]")

    # 3B. Audit ALL 32 rows (all k, k', m branches) of Bhattiprolu-Martin (2106.14964) Table 3.6
    BM_TAB36 = [
        ('B_I',   15, 1,  7, [-1], [5], [3 + 5 * m for m in range(3)], 12),
        ('B_I',   20, 1,  8, [9 + 10 * k for k in range(2)], [-5 + 10 * k for k in range(2)], [13], 12),
        ('B_I',   23, 1,  9, [4], [13], [14], 5),
        ('B_I',   30, 1, 10, [-1], [5], [3 + 10 * m for m in range(3)], 12),
        ('B_I',   35, 1, 11, [4], [25], [18], 17),
        ('B_I',   44, 2, 12, [19], [35], [42], 30),
        ('B_I',   50, 1, 14, [29], [15], [23], 32),
        ('B_I',   54, 3,  8, [39], [-3], [1], 0),
        ('B_I',   60, 2, 16, [13], [25], [6 + 20 * m for m in range(3)], 54),
        ('B_I',  108, 3, 10, [21 + 18 * k + 54 * kp for k in range(2) for kp in range(2)],
                             [51 + 54 * k + 54 * kp for k in range(2) for kp in range(2)], [7 + 12 * k for k in range(2)], 0),
        ('B_II',  19, 1,  7, [-3], [11], [0], 1),
        ('B_II',  24, 1, 10, [-1 + 12 * k for k in range(2)], [5 + 12 * k for k in range(2)], [1 + 8 * m for m in range(3)], 18),
        ('B_II',  24, 1, 10, [5 + 12 * k for k in range(2)], [11 + 12 * k for k in range(2)], [1 + 8 * m for m in range(3)], 6),
        ('B_II',  34, 1, 12, [-3], [11], [-5], 16),
        ('B_II',  54, 3,  8, [9], [33], [7], 0),
        ('B_II',  56, 1, 18, [11 + 28 * k for k in range(2)], [25 + 28 * k for k in range(2)], [25], 10),
        ('B_III', 13, 1,  7, [6], [-3], [2], 8),
        ('B_III', 20, 2,  8, [5], [9], [6], 14),
        ('B_III', 24, 1, 10, [5 + 12 * k for k in range(2)], [11 + 12 * k for k in range(2)], [1 + 8 * m for m in range(3)], 18),
        ('B_III', 24, 1, 10, [-1 + 12 * k for k in range(2)], [5 + 12 * k for k in range(2)], [1 + 8 * m for m in range(3)], 6),
        ('B_III', 35, 1, 11, [25], [-3], [18], 17),
        ('B_III', 48, 1, 12, [19 + 24 * k for k in range(2)], [41 - 24 * k for k in range(2)], [1 + 16 * m for m in range(3)], 6),
        ('B_III', 54, 3, 10, [5 + 12 * k for k in range(2)], [-9 + 18 * k for k in range(2)], [1 + 6 * k + 18 * m for k in range(2) for m in range(3)], 0),
        ('B_IV',  12, 1,  7, [-4, -4], [5, 11], [1 + 4 * m for m in range(3)], 0),
        ('B_IV',  12, 1,  7, [5, 11], [-4, -4], [1 + 4 * m for m in range(3)], 6),
        ('B_IV',  16, 1,  8, [5, 13], [-4, -4], [1], 14),
        ('B_IV',  20, 1,  9, [12, 12], [9, 19], [13], 12),
        ('B_IV',  25, 1, 10, [-3], [4], [-2], 7),
        ('B_IV',  28, 1, 11, [4, 4, 18, 18], [11, 25, 11, 25], [-3], 24),
        ('B_IV',  32, 1, 12, [5, 21], [-4, -4], [17], 30),
        ('B_IV',  54, 3,  8, [-9 + 18 * k for k in range(2)], [39 + 9 * k for k in range(2)], [1 + 6 * k for k in range(2)], 0),
        ('B_IV', 108, 3, 10, [90, 90], [21, 75], [7], 0),
    ]
    assert len(BM_TAB36) == 32
    drop_I = drop_II = pass_I = pass_II = pass_II_psafe = pass_II_14 = 0
    for bname, n, r, p_cl, xs, ys, hs, rho in BM_TAB36:
        (ma, mb), (sa, sb), (qx, qy), _ = BASE_MODELS[bname]
        best = None
        for x, y in zip(xs, ys):
            assert (sa * x + sb * y) % n == (2 * r) % n
            pW, pK, DI, DII = compute_quality(n, r, x % n, y % n, qx, qy)
            assert pW == p_cl
            if best is None or (DII, DI) > (best[3], best[2]):
                best = (pW, pK, DI, DII)
        if best[2] < p_cl + 2:
            drop_I += 1
        if best[3] < p_cl + 2:
            drop_II += 1
        if best[2] >= 12:
            pass_I += 1
        if best[3] >= 12:
            pass_II += 1
            if any((-h - r) % n != 0 for h in hs):
                pass_II_psafe += 1
        if best[3] >= 14:
            pass_II_14 += 1
    assert (drop_I, drop_II, pass_I, pass_II, pass_II_psafe, pass_II_14) == (31, 32, 5, 4, 3, 0)
    print(f"  [3B] 2106.14964 Table 3.6 (32 rows, all branches): drop_I={drop_I}/32, drop_II={drop_II}/32, "
          f"DI>=12={pass_I}/32, DII>=12={pass_II}/32, DII>=12+p-safe={pass_II_psafe}/32, DII>=14={pass_II_14}/32  [PASS]")

    # 3C. Audit ALL 22 rho_GS = 0 rows of 2106.14964 Table 3.7
    BM_TAB37 = [
        ('B_I',   54, 3,  8, [39], [-3], []),
        ('B_I',   22, 1,  8, [9], [-3], [(1, (2, 0))]),
        ('B_I',   24, 1,  8, [7, 19], [5, 17], [(1, (1, 1))]),
        ('B_II',  54, 3,  8, [9], [33], []),
        ('B_II',  20, 2,  8, [5], [9], [(1, (2, 0))]),
        ('B_II',  32, 1, 10, [3, 19], [-7, 9], [(1, (0, 2))]),
        ('B_II', 108, 6, 20, [11], [87], [(1, (0, 2))]),
        ('B_II',  24, 1, 10, [5 + 6 * s for s in range(4)], [11 + 6 * s for s in range(4)], [(2, (0, 2)), (1, (2, 0))]),
        ('B_II',  56, 1, 18, [11 + 14 * s for s in range(4)], [25 + 14 * s for s in range(4)], [(2, (0, 2)), (1, (2, 0))]),
        ('B_III', 54, 3, 10, [5, 17], [-9, 9], []),
        ('B_III', 20, 2,  8, [5], [9], [(1, (1, 1))]),
        ('B_III', 24, 1,  8, [9, 21], [-1, 11], [(1, (2, 0))]),
        ('B_III', 24, 1, 10, [5 + 6 * s for s in range(4)], [11 + 6 * s for s in range(4)], [(2, (2, 0)), (1, (0, 2))]),
        ('B_III', 56, 1, 18, [11 + 14 * s for s in range(4)], [25 + 14 * s for s in range(4)], [(2, (2, 0)), (1, (0, 2))]),
        ('B_IV',  12, 1,  7, [-4, -4], [5, 11], []),
        ('B_IV',  54, 3,  8, [-9, 9], [39, 48], []),
        ('B_IV', 108, 3, 10, [90, 90], [21, 75], []),
        ('B_IV',  12, 2,  8, [5], [9], [(1, (0, 2))]),
        ('B_IV',  16, 1,  8, [-4, -4], [5, 13], [(1, (2, 0))]),
        ('B_IV',  24, 4, 10, [5, 5], [-1, 11], [(2, (1, 1)), (1, (0, 2))]),
        ('B_IV',  28, 1, 11, [11 + 7 * s for s in range(4) for _ in range(2)],
                             [4 - 7 * s + 14 * k for s in range(4) for k in range(2)], [(2, (0, 2)), (1, (2, 0))]),
        ('B_IV',  60, 2, 16, [7], [-5], [(2, (0, 2)), (1, (1, 1))]),
    ]
    assert len(BM_TAB37) == 22
    t37_I = t37_II = t37_II_14 = 0
    for bname, n, r, p_cl, xs, ys, c_ops in BM_TAB37:
        (ma, mb), _, (qx, qy), _ = BASE_MODELS[bname]
        u_inst = 3 * ma - sum(t * ax for t, (ax, ay) in c_ops)
        w_inst = 3 * mb - sum(t * ay for t, (ax, ay) in c_ops)
        deg_inst = abs(u_inst) + abs(w_inst)
        best = None
        for x, y in zip(xs, ys):
            assert (u_inst * x + w_inst * y) % n == 0
            assert (u_inst * qx + w_inst * qy) != 0
            pW, pK, DI, DII = compute_quality(n, r, x % n, y % n, qx, qy)
            assert pW == p_cl and pK <= deg_inst
            if best is None or (DII, DI) > (best[3], best[2]):
                best = (pW, pK, DI, DII)
        if best[2] >= 12:
            t37_I += 1
        if best[3] >= 12:
            t37_II += 1
        if best[3] >= 14:
            t37_II_14 += 1
    assert (t37_I, t37_II, t37_II_14) == (5, 5, 0)
    print(f"  [3C] 2106.14964 Table 3.7 (22 rho_GS=0 rows): M_inst verified on all 22; "
          f"DI>=12={t37_I}/22, DII>=12={t37_II}/22, DII>=14={t37_II_14}/22  [PASS]")

    # 3D. Audit ALL 27 perturbative N_DW = 1 models of 2106.14964 Table 2.2
    NDW1_TAB22 = [
        ('B_I',   [(2, (0, 1)), (1, (1, 0))]),
        ('B_I',   [(1, (1, 1)), (1, (0, 1))]),
        ('B_I',   [(1, (0, 2)), (1, (1, 0))]),
        ('B_I',   [(2, (0, 1)), (1, (0, 1)), (1, (2, 0))]),
        ('B_I',   [(2, (0, 1)), (1, (1, 0)), (1, (1, 1))]),
        ('B_I',   [(2, (1, 0)), (1, (0, 1)), (1, (0, 2))]),
        ('B_II',  [(2, (1, 0)), (1, (1, 0)), (1, (2, 0))]),
        ('B_IV',  [(2, (1, 0)), (1, (1, 0)), (1, (2, 0))]),
        ('B_I',   [(2, (1, 1)), (1, (1, 1)), (1, (1, 0))]),
        ('B_I',   [(2, (1, 1)), (1, (2, 0)), (1, (0, 1))]),
        ('B_I',   [(2, (2, 0)), (1, (0, 2)), (1, (0, 1))]),
        ('B_II',  [(2, (2, 0)), (1, (2, 0)), (1, (1, 0))]),
        ('B_III', [(2, (0, 2)), (1, (1, 1)), (1, (0, 1))]),
        ('B_III', [(2, (0, 2)), (1, (0, 2)), (1, (1, 0))]),
        ('B_IV',  [(2, (2, 0)), (1, (1, 1)), (1, (1, 0))]),
        ('B_IV',  [(2, (2, 0)), (1, (2, 0)), (1, (1, 0))]),
        ('B_IV',  [(2, (2, 0)), (1, (2, 0)), (1, (0, 1))]),
        ('B_I',   [(2, (1, 1)), (1, (1, 1)), (2, (1, 0)), (1, (0, 1))]),
        ('B_I',   [(2, (1, 1)), (1, (2, 0)), (2, (0, 1)), (1, (1, 0))]),
        ('B_II',  [(2, (2, 0)), (1, (1, 1)), (2, (1, 0)), (1, (1, 0))]),
        ('B_III', [(2, (1, 1)), (1, (0, 2)), (2, (0, 1)), (1, (0, 1))]),
        ('B_III', [(2, (0, 2)), (1, (1, 1)), (2, (0, 1)), (1, (1, 0))]),
        ('B_IV',  [(2, (1, 1)), (1, (2, 0)), (2, (1, 0)), (1, (1, 0))]),
        ('B_IV',  [(2, (2, 0)), (1, (1, 1)), (2, (1, 0)), (1, (1, 0))]),
        ('B_IV',  [(2, (2, 0)), (1, (1, 1)), (2, (1, 0)), (1, (0, 1))]),
        ('B_II',  [(5, (1, 0))]),
        ('B_IV',  [(5, (1, 0))]),
    ]
    assert len(NDW1_TAB22) == 27
    deg_dist = {1: 0, 3: 0}
    for bname, c_ops in NDW1_TAB22:
        (ma, mb), _, (qx, qy), qHuHd = BASE_MODELS[bname]
        scale = -2.0 / qHuHd
        N_val = 3.0 - sum(0.5 * t * (ax * qx + ay * qy) * scale for t, (ax, ay) in c_ops)
        expected_N = (1.0 / 6.0) if bname == 'B_III' else 0.5
        assert abs(abs(N_val) - expected_N) < 1e-12
        u_inst = 3 * ma - sum(t * ax for t, (ax, ay) in c_ops)
        w_inst = 3 * mb - sum(t * ay for t, (ax, ay) in c_ops)
        deg = abs(u_inst) + abs(w_inst)
        assert deg in (1, 3)
        deg_dist[deg] += 1
    assert deg_dist == {1: 16, 3: 11}
    print(f"  [3D] 2106.14964 Table 2.2 (all 27 N_DW=1 models, rho_GS=0): deg(M_inst)={deg_dist} (all D_eff_I <= 7)  [PASS]")

    # 3E. Audit MBGW Z_22 (hep-ph/0212339 Table 3)
    z_bgw = {'Q': 3, 'Uc': 19, 'Dc': 1, 'L': 11, 'Ec': 15, 'Nc': 11, 'Hu': 0, 'Hd': 18, 'X': 13, 'Y': 20}
    n_b, r_b = 22, 11
    A3_b = (6 * r_b + 3 * (2 * z_bgw['Q'] + z_bgw['Uc'] + z_bgw['Dc'] - 4 * r_b)) % n_b
    A2_b = (4 * r_b + 3 * (3 * z_bgw['Q'] + z_bgw['L'] - 4 * r_b) + (z_bgw['Hu'] + z_bgw['Hd'] - 2 * r_b)) % n_b
    A1_b = (3 * (z_bgw['Q'] + 3 * z_bgw['L'] + 8 * z_bgw['Uc'] + 2 * z_bgw['Dc'] + 6 * z_bgw['Ec'] - 20 * r_b)
            + 3 * (z_bgw['Hu'] + z_bgw['Hd'] - 2 * r_b)) % n_b
    pW_b, _ = lowest_hol(n_b, 13, 20, 1, -1, 0)
    pK_b, _ = lowest_nh(n_b, 13, 20, 1, -1, 0)
    assert A2_b == A3_b == 12 and A1_b == 14 and A1_b != (5 * A3_b) % n_b and (A1_b % 11) != ((5 * A3_b) % 11)
    assert pW_b == 11 and pK_b == 11
    print(f"  [3E] MBGW Z_22 (hep-ph/0212339 Table 3): pW=pK={pW_b} (Deff=13), but A1={A1_b} != 5*A3={(5*A3_b)%22} (mod 22 & mod 11)  [PASS]")


# ==============================================================================
# PART 4: THEOREM 4 — KÄHLER/PROTON ANALYSIS OF Z_36 & EXHAUSTIVE CLASSIFICATION
# ==============================================================================

def get_charges(n, r, x, y, h, bname, parity_flip=False):
    zQ = 0
    zHu = h % n
    zUc = (2 * r - zHu) % n
    zNc = r % n
    zL = (2 * r - zHu - zNc) % n
    (ma, mb), _, _, _ = BASE_MODELS[bname]
    zHd = (2 * r - zHu - ma * x - mb * y) % n
    zDc = (2 * r - zHd) % n
    zEc = (2 * r - zHd - zL) % n
    if parity_flip:
        half = n // 2
        zHu = (zHu + half) % n
        zHd = (zHd + half) % n
        zUc = (zUc + half) % n
        zDc = (zDc + half) % n
        zEc = (zEc + half) % n
        zNc = (zNc + half) % n
    return {'Hu': zHu, 'Hd': zHd, 'Q': zQ, 'L': zL, 'Uc': zUc, 'Dc': zDc, 'Ec': zEc, 'Nc': zNc}


def check_anomalies_full(n, r, z, dA1=0, dA2=0, dA3=0):
    A3 = (6 * r + 3 * (2 * z['Q'] + z['Uc'] + z['Dc'] - 4 * r) + dA3) % n
    A2 = (4 * r + 3 * (3 * z['Q'] + z['L'] - 4 * r) + (z['Hu'] + z['Hd'] - 2 * r) + dA2) % n
    A1 = (3 * (z['Q'] + 3 * z['L'] + 8 * z['Uc'] + 2 * z['Dc'] + 6 * z['Ec'] - 20 * r)
          + 3 * (z['Hu'] + z['Hd'] - 2 * r) + dA1) % n
    return A1, A2, A3


def min_ins_xy(n, x, y, target, nonhol=False, max_d=14):
    t = target % n
    if t == 0:
        return 0
    if not nonhol:
        for d in range(1, max_d + 1):
            for a in range(d + 1):
                if (a * x + (d - a) * y) % n == t:
                    return d
    else:
        for d in range(1, max_d + 1):
            for u in range(-d, d + 1):
                wa = d - abs(u)
                for w in ({wa, -wa}):
                    if (u * x + w * y) % n == t:
                        return d
    return 99


def check_proton_rpv(n, r, x, y, z):
    ops = {
        'LH_u': (z['L'] + z['Hu']) % n,
        'LLE':  (2 * z['L'] + z['Ec']) % n,
        'LQD':  (z['L'] + z['Q'] + z['Dc']) % n,
        'UDD':  (z['Uc'] + 2 * z['Dc']) % n,
        'QQQL': (3 * z['Q'] + z['L']) % n,
        'UUDE': (2 * z['Uc'] + z['Dc'] + z['Ec']) % n,
    }
    gxy = gcd(gcd(x % n, y % n), n)
    out = {}
    for k, qop in ops.items():
        need = (2 * r - qop) % n
        if need % gxy != 0:
            out[k] = 99
        else:
            out[k] = min_ins_xy(n, x, y, need, nonhol=False, max_d=14)
    return out


def solve_linear_mod(coeff, rhs, n):
    g = gcd(coeff, n)
    if rhs % g != 0:
        return []
    n1 = n // g
    x0 = ((rhs // g) * pow(coeff // g, -1, n1)) % n1
    return [(x0 + j * n1) % n for j in range(g)]


def run_part4_classification():
    print("\n" + "=" * 78)
    print("PART 4 (THEOREM 4): Z_36 KÄHLER/PROTON ANALYSIS & EXHAUSTIVE CLASSIFICATION")
    print("=" * 78)

    # 4A. Modular-torsion obstruction: gcd(6, n) = 1 => D_eff_II <= 12 (DI <= 11 for B_I, B_IV)
    for n in range(5, 100):
        if gcd(6, n) != 1:
            continue
        for r in range(1, (n + 1) // 2):
            s = (6 * r) % n
            for bname, ((ma, mb), (sa, sb), (qx, qy), _) in BASE_MODELS.items():
                if bname == 'B_I':
                    xs = solve_linear_mod(2, (s + 2 * r) % n, n)
                elif bname in ('B_II', 'B_IV'):
                    xs = solve_linear_mod(2, (-s) % n, n)
                else:
                    xs = solve_linear_mod(6, (s + 4 * r) % n, n)
                for x in xs:
                    y = (r - x) % n if bname == 'B_IV' else (2 * r - 3 * x) % n
                    if (ma * x + mb * y) % n == 0:
                        continue
                    _, _, DI, DII = compute_quality(n, r, x, y, qx, qy)
                    assert DII <= 12
                    if bname in ('B_I', 'B_IV'):
                        assert DI <= 11
    print("  [4A] Modular-torsion obstruction (gcd(6,n)=1 => D_eff_II<=12, DI<=11 for B_I,B_IV) verified n<100  [PASS]")

    # 4B. Kähler-operator comparison of Bhattiprolu-Martin's (2106.14964 Table 3.3) two non-R Z_36 models
    pW_b3, pK_b3, DI_b3, DII_b3 = compute_quality(36, 0, 1, 33, -1, 3)
    pW_b4, pK_b4, DI_b4, DII_b4 = compute_quality(36, 0, 3, 15, 1, -1)
    assert (pW_b3, pK_b3, DI_b3, DII_b3) == (12, 12, 14, 14)
    assert (pW_b4, pK_b4, DI_b4, DII_b4) == (8, 6, 10, 10)
    # Verify B_IV Z_36 (X=3, Y=15) degree-6 Kähler operators explicitly: (-5,1), (-3,3), (-1,5) and conjugates
    _, b4_k_hits = lowest_nh(36, 3, 15, 1, -1, 0)
    assert set(b4_k_hits) == {(-5, 1), (-3, 3), (-1, 5), (1, -5), (3, -3), (5, -1)}
    print("  [4B-i] Bhattiprolu-Martin (2106.14964 Table 3.3) non-R Z_36 base models under Kähler+SUGRA:")
    print(f"         B_III Z_36 (X=1, Y=33): pW={pW_b3}, pK_nh={pK_b3}, DI={DI_b3}, DII={DII_b3} (W0-immune, survives!)")
    print(f"         B_IV  Z_36 (X=3, Y=15): pW={pW_b4}, pK_nh={pK_b4}, DI={DI_b4}, DII={DII_b4} (deg-6 K: X*^5 Y etc., fails D_eff>=12!)")

    # Exhaustive primitive GUT-normalized scan up to n = 150
    expected_nonR = {
        'B_I':   (None, None, None, None, None),
        'B_II':  (None, None, None, None, None),
        'B_III': (36, 36, 36, 36, 36),
        'B_IV':  (None, None, None, None, None),
    }
    expected_R = {
        'B_I':   (38, 44, 50, 75, 75),
        'B_II':  (32, 40, 40, 76, 76),
        'B_III': (39, 44, 44, 76, 76),
        'B_IV':  (44, 50, 50, 92, 92),
    }
    winners = {}
    for mode, expected in [('non-R', expected_nonR), ('R', expected_R)]:
        print(f"  [4B-ii] Exhaustive primitive GUT-normalized scan ({mode}, 4 <= n <= 150):")
        for bname, ((ma, mb), (sa, sb), (qx, qy), qHuHd) in BASE_MODELS.items():
            f_DI12 = f_DII12 = f_DII12p = f_DII14 = f_DII14p = None
            for n in range(4, 151):
                r_vals = [0] if mode == 'non-R' else list(range(1, (n + 1) // 2))
                for r in r_vals:
                    if mode == 'R' and n % 2 == 0 and r == n // 2:
                        continue
                    s_list = solve_linear_mod(6, (36 * r) % n, n)
                    xy_set = set()
                    for s in s_list:
                        if bname == 'B_I':
                            xs = solve_linear_mod(2, (s + 2 * r) % n, n)
                        elif bname in ('B_II', 'B_IV'):
                            xs = solve_linear_mod(2, (-s) % n, n)
                        else:
                            xs = solve_linear_mod(6, (s + 4 * r) % n, n)
                        for x in xs:
                            if bname == 'B_IV':
                                ys = [(r - x) % n, (r - x + n // 2) % n] if n % 2 == 0 else [(r - x) % n]
                            else:
                                ys = [(2 * r - 3 * x) % n]
                            for y in ys:
                                xy_set.add((x, y, s))
                    for x, y, s in sorted(xy_set):
                        mR = (ma * x + mb * y) % n
                        if mR == 0 or x == mR or y == mR:
                            continue
                        bad_low = False
                        for D in range(1, sa + sb):
                            for a in range(D + 1):
                                if (a * x + (D - a) * y) % n == (2 * r) % n and (a * qx + (D - a) * qy) == 0:
                                    bad_low = True
                                    break
                            if bad_low:
                                break
                        if bad_low:
                            continue
                        hs = solve_linear_mod(3, (4 * s - 5 * r) % n, n)
                        if not hs:
                            continue
                        pW, pK, DI, DII = compute_quality(n, r, x, y, qx, qy)
                        if DI < 12:
                            continue
                        for h in hs:
                            for pflip in ([False, True] if n % 2 == 0 else [False]):
                                z = get_charges(n, r, x, y, h, bname, parity_flip=pflip)
                                A1, A2, A3 = check_anomalies_full(n, r, z)
                                assert A2 == A3 and A1 == (5 * A3) % n
                                g = gcd(n, gcd(r, gcd(x, y)))
                                for v in z.values():
                                    g = gcd(g, v)
                                if g != 1:
                                    continue
                                assert (z['Hu'] + z['Hd']) % n != 0
                                rpv = check_proton_rpv(n, r, x, y, z)
                                psafe = (rpv['LH_u'] >= 2 and rpv['LLE'] >= 1 and rpv['LQD'] >= 1
                                         and rpv['UDD'] >= 1 and (rpv['LQD'] + rpv['UDD'] >= 4)
                                         and rpv['QQQL'] >= 1 and rpv['UUDE'] >= 1)
                                rec = (n, r, x, y, z['Hu'], A3, int(pflip), pW, pK, DI, DII, rpv, z)
                                if f_DI12 is None:
                                    f_DI12 = rec
                                if DII >= 12 and f_DII12 is None:
                                    f_DII12 = rec
                                if DII >= 12 and psafe and f_DII12p is None:
                                    f_DII12p = rec
                                if DII >= 14 and f_DII14 is None:
                                    f_DII14 = rec
                                if DII >= 14 and psafe and f_DII14p is None:
                                    f_DII14p = rec
            got = tuple(rec[0] if rec else None for rec in (f_DI12, f_DII12, f_DII12p, f_DII14, f_DII14p))
            assert got == expected[bname], f"{mode} {bname}: got {got}, expected {expected[bname]}"
            winners[(mode, bname)] = (f_DII12p, f_DII14p)
            print(f"          {bname:5s}: n_min(DI>=12, DII>=12, DII>=12+p, DII>=14, DII>=14+p) = {got}")

    # 4C. Detailed proton/RPV/Higgs-Kähler check for B_III Z_36 (canonical vs matter-parity-flipped) & minimal Z_n^R winners
    print("  [4C] Proton/RPV & Higgs-Kähler verification for B_III Z_36 (m=0,1,2) & minimal Z_n^R winners:")
    for m, h in enumerate([8, 20, 32]):
        z_can = get_charges(36, 0, 1, 33, h, 'B_III', parity_flip=False)
        assert (z_can['L'] + z_can['Hu']) % 36 == 0  # canonical z_Nc = 0 allows bare H_u L
        z = get_charges(36, 0, 1, 33, h, 'B_III', parity_flip=True)
        A1, A2, A3 = check_anomalies_full(36, 0, z)
        assert A2 == A3 == 18 and A1 == (5 * A3) % 36
        rpv = check_proton_rpv(36, 0, 1, 33, z)
        k_lhu = min_ins_xy(36, 1, 33, -(z['L'] + z['Hu']), nonhol=True)
        k_lhd = min_ins_xy(36, 1, 33, -(z['L'] - z['Hd']), nonhol=True)
        assert rpv['LH_u'] == 6 and k_lhu == 6 and k_lhd == 4
        dK_h = 99
        rHuHd = (z['Hu'] + z['Hd']) % 36
        for d in range(0, 12):
            found = False
            for u in range(-d, d + 1):
                wa = d - abs(u)
                for w in ({wa, -wa}):
                    if (u * 1 + w * 33 + rHuHd) % 36 == 0 and (u * (-1) + w * 3 - 6) != 0:
                        dK_h = d
                        found = True
                        break
                if found:
                    break
            if found:
                break
        assert dK_h == 10
        print(f"       Z_36 B_III m={m} (flip z_Nc=18: Hu={z['Hu']:2d}, Hd={z['Hd']:2d}, L={z['L']:2d}): "
              f"W_RPV={rpv}, K(LHu)={k_lhu}, K(LHd*)={k_lhd}, K_PQV(HuHd)={dK_h}")

    for bname in ('B_I', 'B_II', 'B_III', 'B_IV'):
        for tier, rec in [('DII=12', winners[('R', bname)][0]), ('DII=14', winners[('R', bname)][1])]:
            n, r, x, y, hu, rho, pf, pW, pK, DI, DII, rpv, z = rec
            (_, _), _, (qx, qy), qHuHd = BASE_MODELS[bname]
            rHuHd = (z['Hu'] + z['Hd']) % n
            dK_h = 99
            for d in range(0, 12):
                found = False
                for u in range(-d, d + 1):
                    wa = d - abs(u)
                    for w in ({wa, -wa}):
                        if (u * x + w * y + rHuHd) % n == 0 and (u * qx + w * qy + qHuHd) != 0:
                            dK_h = d
                            found = True
                            break
                    if found:
                        break
                if found:
                    break
            assert dK_h >= 4
            print(f"       {tier} {bname:5s} Z_{n:2d}^R (r={r}, x={x:2d}, y={y:2d}, Hu={hu:2d}, rho={rho:2d}): "
                  f"pW={pW:2d}, pK={pK:2d}, DI={DI:2d}, DII={DII:2d}, K_PQV(HuHd)={dK_h:2d}")

    # 4D. Explicit N_DW = 1 with rho_GS != 0 escape models
    print("  [4D] Explicit N_DW = 1 solutions rescued by Green-Schwarz (rho_GS != 0):")
    for label, n, r, x, y, h, exp_rho, exp_DI, exp_DII in [
        ("Z_45^R (DII=12)", 45, 1, 19, 35, 11, 28, 13, 12),
        ("Z_75^R (DII=14)", 75, 1, 29, 65, 11, 48, 15, 14),
    ]:
        z = get_charges(n, r, x, y, h, 'B_I', parity_flip=False)
        dA3 = -(2 * y + x)
        dA2 = -3 * y
        dA1 = -(8 * x + 7 * y)
        A1, A2, A3 = check_anomalies_full(n, r, z, dA1=dA1, dA2=dA2, dA3=dA3)
        assert A2 == A3 == exp_rho and A1 == (5 * A3) % n and A3 != 0
        N_pq = 3.0 - 0.5 * (2 * 3 + 1 * (-1))
        assert abs(N_pq - 0.5) < 1e-12
        pW, pK, DI, DII = compute_quality(n, r, x, y, -1, 3)
        assert (DI, DII) == (exp_DI, exp_DII)
        rpv = check_proton_rpv(n, r, x, y, z)
        assert rpv['LH_u'] >= 2 and rpv['LLE'] >= 1 and rpv['LQD'] >= 1 and rpv['UDD'] >= 1
        assert rpv['QQQL'] >= 1 and rpv['UUDE'] >= 1 and (z['Hu'] + z['Hd']) % n != 0
        print(f"       B_I + 10+10bar@Mint (Y QQbar+X UUbar+Y EEbar) {label}: "
              f"rho_GS={A3}, N_DW=1, pW={pW}, pK={pK}, DI={DI}, DII={DII}, RPV={rpv}  [PASS]")

    # 4E. Quantitative axion quality vs D_eff & full two-term Z_36 (B_III, m=1) benchmark
    print("  [4E] Quantitative axion quality vs D_eff (single-term reference, m32=10 TeV, v=1e11 GeV) & Z_36 benchmark:")
    m32_r, v_r = 1e4, 1e11
    for lbl, kind, deg, dQ_N in [
        ("D_eff=10 (K deg 6, Z_24^R)",        'K',  6,  2.0 / 3.0),
        ("D_eff=12 (W deg 10, Z_40^R B_II)",  'W', 10, 10.0 / 3.0),
        ("D_eff=12 (K deg 8,  Z_40^R B_II)",  'K',  8,  8.0 / 3.0),
        ("D_eff=14 (W deg 12, Z_36 B_III)",   'W', 12,  4.0),
        ("D_eff=16 (K deg 12, Z_36 B_III)",   'K', 12,  4.0),
        ("D_eff=14 (K deg 10, Z_76^R B_II)",  'K', 10, 10.0 / 3.0),
    ]:
        if kind == 'W':
            amp = (deg - 3) * m32_r * (v_r ** deg) / (MP_GEV ** (deg - 3))
            v_max = (THETA_LIM * CHI_QCD * (MP_GEV ** (deg - 3)) / (dQ_N * (deg - 3) * m32_r)) ** (1.0 / deg)
        else:
            amp = deg * (m32_r ** 2) * (v_r ** deg) / (MP_GEV ** (deg - 2))
            v_max = (THETA_LIM * CHI_QCD * (MP_GEV ** (deg - 2)) / (dQ_N * deg * (m32_r ** 2))) ** (1.0 / deg)
        dt = dQ_N * amp / CHI_QCD
        print(f"       {lbl:34s}: dtheta_1(1e11)={dt:.2e}, v_max={v_max:.2e} GeV")

    a36 = 4.2
    u36 = (a36 + math.sqrt(a36 ** 2 - 12.0)) / (6.0 * math.sqrt(3.0))
    rho36 = math.sqrt(3.0) * u36
    vX36 = math.sqrt(u36 * 1e4 * MP_GEV)
    vY36 = vX36 / math.sqrt(3.0)
    V36 = 2.0 * (1e4 ** 2) * (vX36 ** 2) * (1.0 / 3.0 - u36 ** 2)
    assert V36 < 0
    lam36 = 150.0 * MP_GEV / (vY36 ** 2)
    dt_Y12_t1 = 4.0 * (9.0 * 1e4 * (vY36 ** 12) / (MP_GEV ** 9)) / CHI_QCD
    dt_Y12_full_pi = 4.0 * ((9.0 + 12.0 * rho36) * 1e4 * (vY36 ** 12) / (MP_GEV ** 9)) / CHI_QCD
    dt_Y12_full_0 = 4.0 * (abs(9.0 - 12.0 * rho36) * 1e4 * (vY36 ** 12) / (MP_GEV ** 9)) / CHI_QCD
    dt_KY12_t1 = 4.0 * (12.0 * (1e4 ** 2) * (vY36 ** 12) / (MP_GEV ** 10)) / CHI_QCD
    dt_KY12_full_pi = (1.0 + rho36) * dt_KY12_t1
    dt_KY12_full_0 = abs(1.0 - rho36) * dt_KY12_t1
    eps36 = vX36 / MP_GEV
    assert dt_Y12_full_pi < 1e-24 and dt_KY12_full_pi < 1e-38
    print(f"       Z_36 (B_III, m=1, flip z_Nc=18) global-min benchmark (m32=m0=10 TeV, Af=-42 TeV, rho21={rho36:.4f}):")
    print(f"         vX={vX36:.4e}, vY={vY36:.4e} GeV, V_min={V36:+.3e} GeV^4 (<0 global), lam_mu(mu=150)={lam36:.4f}")
    print(f"         Delta theta(W: Y^12): full(phi=pi)={dt_Y12_full_pi:.2e} [full(phi=0)={dt_Y12_full_0:.2e}, t1={dt_Y12_t1:.2e}]")
    print(f"         Delta theta(K: Y^12): full(phi=pi)={dt_KY12_full_pi:.2e} [full(phi=0)={dt_KY12_full_0:.2e}, t1={dt_KY12_t1:.2e}]")
    print(f"         RPV/p-decay (eps=vX/MP={eps36:.2e}): mu_i(LH_u)~{vX36*eps36**5:.2e} GeV, lam'_LQD~{eps36**4:.2e}, "
          f"lam''_UDD~{eps36**10:.2e}, kappa_QQQL~{eps36**8:.2e}, kappa_UUDE~{eps36**4:.2e}")


if __name__ == '__main__':
    run_part1_sugra()
    run_part2_su5_nogo()
    run_part3_instanton()
    run_part4_classification()
    elapsed = time.perf_counter() - T0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED IN {elapsed:.2f} s  (EXIT CODE 0)")
    print("=" * 78)
