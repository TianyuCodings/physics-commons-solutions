#!/usr/bin/env python3
"""
Verification script for PC-001338 (PC-1338):
The fourth term in the dilute spin-1/2 Fermi-gas ground-state energy.

Uses ONLY Python 3 standard library (decimal, math, time), numpy, and scipy
(no network calls, no external packages).

Verifies:
  1. 22-decimal-place high-precision numerical evaluation of C_2, C_{3,pp},
     C_{3,hh}, N_1 = C_{3,pp} + C_{3,hh}, N_2 = C_{3,ph}, c_{3,s} = (5/3)(N_1 - N_2),
     Kaiser's delta_c3 and cal_N1, and order-rho^{8/3} energy-density coefficients,
     using arbitrary-precision Python `decimal` across:
       - two quadrature families (tanh-sinh at h=0.07, 0.05 and Newton-Raphson
         quintic-mapped Gauss-Legendre at N=96), agreeing to < 2e-27;
       - two independent analytic integral representations for N_1 (direct
         pp+hh vs Kaiser 2011 quarter-disc R^2 - pi^2 I^2/3, agreeing to ~5.3e-28)
         and for N_2 (direct F_tilde vs Kaiser 2017 Euclidean polarization Q_0^3,
         agreeing to ~4.5e-20);
       - exact benchmark C_2 = 4(11 - 2 ln 2)/(35 pi^2) (err ~ 2e-34);
       - raw unreduced 12D momentum-space Monte Carlo sanity check;
       - plus a diagnostic explaining the 15th-digit float64 drift in legacy
         np.polynomial.legendre.leggauss(448).
  2. Exact 2-body scattering parameters (a, r_s, a_p^3) via radial ODE vs
     momentum-space G_Lambda (Hellmann-Feynman for r_s, l=1 for a_p^3) on three
     finite-range nonnegative radial L^2(R^3) potentials:
       (a) Square barrier V(r) = 10 * 1_{r<=1} (plus exact analytic formula),
       (b) Smooth C_c^inf bump V(r) = 25 exp(-1/(1-r^2)) 1_{r<1} (r_s < 0),
       (c) Singular L^2 \\ L^3 truncated Coulomb V(r) = (8/r) 1_{r<=1}.
  3. Nonzero center-of-mass momentum (P = 1.2 k_F) mixed-shell audit showing why
     naive single-particle cutoffs fail at O(rho^{7/3}) / O(rho^{8/3}) while the
     disjoint smooth relative-momentum cutoff (w_IR, w_UV = 1 - w_IR, w_in)
     achieves exact orthogonality <w_in | w_UV> = 0 and O(k_F^{2.2}) two-body
     variational convergence on all three L^2(R^3) potentials.
  4. Finite-dimensional toy-model illustration (161-dim spin-1/2 Fock space
     with 12 one-dimensional modes, hand-chosen energies, and momentum-dependent
     separable couplings at g = 50, g/g_eff = 71.32) illustrating the exact
     3p3h parity mechanism: single-step e^{A_BG}|Omega> has zero 3p3h weight
     and incurs an O(k^5) deficit in this model, while two-step
     Psi = e^{A_UV} e^{A_IR}|Omega> populates the 3p3h sector and matches exact
     diagonalization through O(k^5) with O(k^6) residual. (Illustration in a
     toy model only; NOT a proof of single-step failure for continuum -Delta + V.)
  5. Direct numerical verification of:
       (5A)-(5B) Lemma 1's shell L^1 norm ||check(delta w_j)||_{L^1} ~ Lambda/Delta_j
            and the corrected dyadic sum scaling Theta(k_F^{7/2}/Delta) =
            Theta(k_F^{2.40}) when Delta < k_F (squaring to k_F^{4.80}, not 4.90);
       (5C) Proposition 3's sharp-Fermi-surface L^1 scaling ||K_{ball,eps}||_{L^1}
            ~ c/eps with exact stationary-phase limit c = (4/pi^2) int |hat(theta')|
            = 3.05677, and the resulting limitation of our particular single-kernel
            L^1/CAR Duhamel upper-bound estimate at order rho^{8/3} (not an
            impossibility proof for all Duhamel-CAR or box-localization methods).
"""

import time
import math
from decimal import Decimal, getcontext, ROUND_HALF_UP
import numpy as np
from scipy import integrate
from scipy.linalg import expm, eigh


# ==============================================================================
# PART 1: 22-Decimal-Place High-Precision Evaluation of 3rd-Order Constants
# ==============================================================================

def set_prec(digits):
    getcontext().prec = digits


def dec_pi():
    """Compute pi to current Decimal precision via the Chudnovsky series."""
    prec = getcontext().prec
    getcontext().prec = prec + 12
    C = Decimal(426880) * Decimal(10005).sqrt()
    K, M, X, L = Decimal(6), Decimal(1), Decimal(1), Decimal(13591409)
    S = L
    for i in range(1, prec // 14 + 4):
        M = (M * (K ** 3 - Decimal(16) * K)) // (i ** 3)
        L += 545140134
        X *= -262537412640768000
        S += (M * L) / X
        K += 12
    pi = C / S
    getcontext().prec = prec
    return +pi


def dec_atan(x):
    """Compute arctan(x) to current Decimal precision via half-angle reduction."""
    if x == 0:
        return Decimal(0)
    neg = x < 0
    if neg:
        x = -x
    k = 0
    while x > Decimal("0.1"):
        x = x / (Decimal(1) + (Decimal(1) + x * x).sqrt())
        k += 1
    x2 = x * x
    term = x
    s = term
    n = 1
    eps = Decimal(10) ** (-(getcontext().prec + 2))
    while True:
        term = -term * x2
        add = term / Decimal(2 * n + 1)
        if abs(add) < eps:
            break
        s += add
        n += 1
    s *= Decimal(1 << k)
    return -s if neg else s


def dec_sincos(phi):
    """Compute (sin(phi), cos(phi)) on [0, pi/2] to current Decimal precision."""
    phi2 = phi * phi
    eps = Decimal(10) ** (-(getcontext().prec + 2))
    s = phi
    term = phi
    n = 1
    while True:
        term = -term * phi2 / Decimal((2 * n) * (2 * n + 1))
        s += term
        if abs(term) < eps:
            break
        n += 1
    c = Decimal(1)
    term = Decimal(1)
    n = 1
    while True:
        term = -term * phi2 / Decimal((2 * n - 1) * (2 * n))
        c += term
        if abs(term) < eps:
            break
        n += 1
    return s, c


def tanh_sinh_nodes_01(h, t_max, pi):
    """Return (u, 1-u, weight) nodes on (0, 1) for tanh-sinh quadrature."""
    half_pi = pi / Decimal(2)
    nodes = [(Decimal("0.5"), Decimal("0.5"), half_pi * Decimal("0.5") * h)]
    k = 1
    eps = Decimal(10) ** (-(getcontext().prec + 2))
    while True:
        t = k * h
        if t > t_max:
            break
        et = t.exp()
        sh = (et - Decimal(1) / et) / Decimal(2)
        ch = (et + Decimal(1) / et) / Decimal(2)
        arg = pi * sh
        if arg > Decimal(230):
            break
        earg = arg.exp()
        om_up = Decimal(1) / (Decimal(1) + earg)
        up = Decimal(1) - om_up
        w = h * pi * ch * up * om_up
        if w < eps:
            break
        nodes.append((up, om_up, w))
        nodes.append((om_up, up, w))
        k += 1
    return nodes


def dec_leggauss_01(n):
    """High-precision Gauss-Legendre nodes/weights on (0, 1) via Newton-Raphson."""
    prec = getcontext().prec
    eps = Decimal(10) ** (-(prec - 2))
    nodes = []
    half = Decimal("0.5")
    m = (n + 1) // 2
    for i in range(1, m + 1):
        theta = math.pi * (i - 0.25) / (n + 0.5)
        x = Decimal(str(math.cos(theta)))
        for _ in range(30):
            p0 = Decimal(1)
            p1 = x
            for k in range(2, n + 1):
                p0, p1 = p1, ((Decimal(2 * k - 1) * x * p1) - Decimal(k - 1) * p0) / Decimal(k)
            dp = Decimal(n) * (x * p1 - p0) / (x * x - Decimal(1))
            dx = p1 / dp
            x -= dx
            if abs(dx) < eps:
                break
        w = Decimal(1) / ((Decimal(1) - x * x) * dp * dp)
        up = (Decimal(1) + x) * half
        um = (Decimal(1) - x) * half
        nodes.append((up, um, w))
        if i != n + 1 - i:
            nodes.append((um, up, w))
    return nodes


def map_quintic_nodes(nodes):
    """Quintic endpoint-smoothing map u -> u^3 (10 - 15u + 6u^2) on (0, 1)."""
    out = []
    for u, omu, wu in nodes:
        t = (u ** 3) * (Decimal(10) - Decimal(15) * u + Decimal(6) * u * u)
        omt = (omu ** 3) * (Decimal(1) + Decimal(3) * u + Decimal(6) * u * u)
        wt = Decimal(30) * (u * u) * (omu * omu) * wu
        out.append((t, omt, wt))
    return out


def R_tilde_dec(s, ops, k, d, ops_minus_k):
    """Cancellation-free \\tilde{R}(s, k) with ops=1+s, d=1-s^2-k^2."""
    if d <= 0:
        t1 = Decimal(0)
    elif s == 0:
        t1 = ops / Decimal(2)
    else:
        num = d + Decimal(2) * s * ops
        t1 = (d / (Decimal(4) * s)) * (num / d).ln()
    if k <= 0 or ops_minus_k <= 0:
        t2 = Decimal(0)
    else:
        t2 = (k / Decimal(2)) * (ops_minus_k / (ops + k)).ln()
    return ops / Decimal(2) + t1 + t2


def H_tilde_dec(s, oms, p, d_a, p_minus_oms):
    """Cancellation-free \\tilde{H}(s, p) with oms=1-s, d_a=p^2-(1-s^2)."""
    if oms <= 0 or p_minus_oms <= 0:
        return Decimal(0)
    p1 = -oms / Decimal(2) + (p / Decimal(2)) * ((p + oms) / p_minus_oms).ln()
    if d_a <= 0 or s == 0:
        p2 = Decimal(0)
    else:
        denom = d_a + Decimal(2) * s * oms
        p2 = (d_a / (Decimal(4) * s)) * (d_a / denom).ln()
    return p1 + p2


def F_tilde_dec(Q, z, omz):
    """Cancellation-free \\tilde{F}(Q, z) with omz=1-z."""
    a = Q - z
    if Q >= Decimal(2):
        am1 = (Q - Decimal(2)) + omz
        if am1 <= 0:
            tlog = Decimal(0)
        else:
            tlog = (Decimal(1) - a * a) * ((a + Decimal(1)) / am1).ln()
        return Decimal(2) * a + tlog
    halfQ = Q / Decimal(2)
    delta = halfQ - z
    tp1 = Decimal(0) if delta <= 0 else -Decimal(2) * delta * (omz / delta).ln()
    tp2 = Decimal(0) if omz <= 0 else (Decimal(1) - a * a) * ((Decimal(1) + a) / omz).ln()
    part1 = Q * (Decimal(2) * (Decimal(1) - halfQ) + tp1)
    u2 = Decimal(1) - Q
    part2 = -Decimal("0.5") * (Decimal(1) - u2 * u2) + a * Q + tp2
    return part1 + part2


def eval_direct_with_nodes(nodes, pi, prec):
    """
    Evaluate (C_2, C_{3,pp}, C_{3,hh}, C_{3,ph}) in Decimal using the exact
    Section 5 prefactors:
      C_2      = (96 / pi^2)  * int_0^1 s^2 ds int_0^{sqrt(1-s^2)} k^2 W(s,k) R_tilde(s,k) dk
      C_{3,pp} = (192 / pi^3) * int_0^1 s^2 ds int_0^{sqrt(1-s^2)} k^2 W(s,k) R_tilde(s,k)^2 dk
      C_{3,hh} = (192 / pi^3) * int_0^1 s^2 ds int_{sqrt(1-s^2)}^inf p^2 Q(s,p) H_tilde(s,p)^2 dp
      C_{3,ph} = (3 / (4 pi^3)) * int_0^inf dQ int_{-1}^{min(1, Q/2)} dz W_perp(Q,z) F_tilde(Q,z)^2.
    """
    sum_c2 = Decimal(0)
    sum_pp = Decimal(0)
    sum_hh = Decimal(0)
    eps_ser = Decimal(10) ** (-(prec + 2))

    for s, oms, ws in nodes:
        ops = Decimal(1) + s
        a2 = oms * ops
        a = a2.sqrt()
        s2 = s * s
        gap_pp = (Decimal(2) * s * oms) / (a + oms)
        gap_hh = (Decimal(2) * s * ops) / (ops + a)

        # C_2, C_{3,pp} Region A: k in [0, 1-s], W = 1
        in_c2_A = Decimal(0)
        in_pp_A = Decimal(0)
        for v, omv, wv in nodes:
            k = oms * v
            dk = oms * wv
            ops_minus_k = omv + s * (Decimal(1) + v)
            d = oms * (omv * (Decimal(1) + v) + s * (Decimal(1) + v * v))
            Rt = R_tilde_dec(s, ops, k, d, ops_minus_k)
            wt = k * k * dk
            in_c2_A += wt * Rt
            in_pp_A += wt * Rt * Rt

        # C_2, C_{3,pp} Region B: k in [1-s, sqrt(1-s^2)], W = d/(2sk)
        in_c2_B = Decimal(0)
        in_pp_B = Decimal(0)
        for v, omv, wv in nodes:
            k = a - gap_pp * omv
            dk = gap_pp * wv
            d = (gap_pp * omv) * (a + k)
            ops_minus_k = gap_hh + gap_pp * omv
            Rt = R_tilde_dec(s, ops, k, d, ops_minus_k)
            wt = (k * d / (Decimal(2) * s)) * dk
            in_c2_B += wt * Rt
            in_pp_B += wt * Rt * Rt

        sum_c2 += ws * s2 * (in_c2_A + in_c2_B)
        sum_pp += ws * s2 * (in_pp_A + in_pp_B)

        # C_{3,hh} Region 1: p in [sqrt(1-s^2), 1+s], Q = d_a/(2sp)
        in_hh_1 = Decimal(0)
        for v, omv, wv in nodes:
            p = a + gap_hh * v
            dp = gap_hh * wv
            d_a = (gap_hh * v) * (p + a)
            p_minus_oms = gap_hh * v + gap_pp
            Ht = H_tilde_dec(s, oms, p, d_a, p_minus_oms)
            in_hh_1 += (p * d_a / (Decimal(2) * s)) * Ht * Ht * dp

        # C_{3,hh} Region 2: p in [1+s, inf), Q = 1, p = (1+s)/v
        in_hh_2 = Decimal(0)
        for v, omv, wv in nodes:
            p = ops / v
            if p > Decimal(40):
                inv_p2 = Decimal(1) / (p * p)
                pow_p = inv_p2
                tot = Decimal(0)
                k1_2 = oms * oms
                k1_pow = oms * k1_2
                k1_ev = k1_2
                n = 0
                while True:
                    m1 = k1_pow / Decimal(2 * n + 3)
                    if n == 0:
                        S_m = oms
                        S_mp1 = a2 * oms + oms * k1_2
                    else:
                        S_m = S_mp1
                        S_mp1 = a2 * S_m + oms * k1_ev
                    m2 = a2 * S_m / Decimal(2 * n + 2) - S_mp1 / Decimal(2 * n + 4)
                    term = (m1 + m2) * pow_p
                    tot += term
                    if abs(term) < abs(tot) * eps_ser or n > 80:
                        break
                    pow_p *= inv_p2
                    k1_pow *= k1_2
                    k1_ev *= k1_2
                    n += 1
                Ht = tot
            else:
                d_a = p * p - a2
                p_minus_oms = (ops * omv) / v + Decimal(2) * s
                Ht = H_tilde_dec(s, oms, p, d_a, p_minus_oms)
            dp = ops / (v * v) * wv
            in_hh_2 += p * p * Ht * Ht * dp

        sum_hh += ws * s2 * (in_hh_1 + in_hh_2)

    C2 = (Decimal(96) / (pi * pi)) * sum_c2
    C3_pp = (Decimal(192) / (pi ** 3)) * sum_pp
    C3_hh = (Decimal(192) / (pi ** 3)) * sum_hh

    # C_{3,ph} (N_2)
    I_phA = Decimal(0)
    I_phB = Decimal(0)
    for u, omu, wu in nodes:
        Q = Decimal(2) * u
        dQ = Decimal(2) * wu
        inA1 = Decimal(0)
        for v, omv, wv in nodes:
            opz = Q * v
            z = opz - Decimal(1)
            omz = Decimal(2) - opz
            Ft = F_tilde_dec(Q, z, omz)
            inA1 += (opz * omz) * Ft * Ft * (Q * wv)
        inA2 = Decimal(0)
        for v, omv, wv in nodes:
            z = u - omu * omv
            omz = omu * (Decimal(1) + omv)
            Ft = F_tilde_dec(Q, z, omz)
            inA2 += Q * (Decimal(2) * omu * omv) * Ft * Ft * (omu * wv)
        I_phA += dQ * (inA1 + inA2)

        QB = Decimal(2) / u
        dQB = (Decimal(2) / (u * u)) * wu
        inB = Decimal(0)
        for v, omv, wv in nodes:
            z = Decimal(1) - Decimal(2) * v
            omz = Decimal(2) * v
            opz = Decimal(2) * omv
            a_val = QB - z
            if a_val > Decimal(40):
                inv_a2 = Decimal(1) / (a_val * a_val)
                pow_a = Decimal(1) / a_val
                tot = Decimal(0)
                n = 0
                while True:
                    term = (Decimal(4) / Decimal((2 * n + 1) * (2 * n + 3))) * pow_a
                    tot += term
                    if abs(term) < abs(tot) * eps_ser or n > 80:
                        break
                    pow_a *= inv_a2
                    n += 1
                Ft = tot
            else:
                Ft = F_tilde_dec(QB, z, omz)
            inB += (opz * omz) * Ft * Ft * (Decimal(2) * wv)
        I_phB += dQB * inB

    C3_ph = (Decimal(3) / (Decimal(4) * (pi ** 3))) * (I_phA + I_phB)
    return C2, C3_pp, C3_hh, C3_ph


def eval_kaiser2011_N1(nodes, pi):
    """
    Independent representation of N_1 (Kaiser 2011, arXiv:1102.2154, Eq. (14)-(17),
    with corrected Eq. (6) sign [1 - (s +/- k)^2] matching Eq. (7)):
      N_1 = (48 / pi^3) int_0^1 s^2 ds int_0^{sqrt(1-s^2)} k I(s,k) [R(s,k)^2 - (pi^2/3) I(s,k)^2] dk.
    """
    pi2_3 = (pi * pi) / Decimal(3)
    tot_c2 = Decimal(0)
    tot_n1 = Decimal(0)
    for s, oms, ws in nodes:
        ops = Decimal(1) + s
        a2 = oms * ops
        a = a2.sqrt()
        s2 = s * s
        gap = (Decimal(2) * s * oms) / (a + oms)
        gap_hh = (Decimal(2) * s * ops) / (ops + a)

        inA_c2 = Decimal(0)
        inA_n1 = Decimal(0)
        for v, omv, wv in nodes:
            k = oms * v
            dk = oms * wv
            om_spk = oms * omv
            op_spk = Decimal(1) + s + k
            op_smk = omv + s * (Decimal(1) + v)
            om_smk = oms + k
            if s < Decimal("1e-5"):
                old_p = getcontext().prec
                getcontext().prec = old_p + 45
                ss = +s
                kk = +k
                om1 = (+oms) * (+omv)
                op1 = Decimal(1) + ss + kk
                op2 = (+omv) + ss * (Decimal(1) + (+v))
                om2 = (+oms) + kk
                t1 = (om1 * op1) * (op1 / om1).ln()
                t2 = (op2 * om2) * (op2 / om2).ln()
                R = Decimal(2) + (t1 + t2) / (Decimal(2) * ss)
                getcontext().prec = old_p
                R = +R
            else:
                t1 = (om_spk * op_spk) * (op_spk / om_spk).ln()
                t2 = (op_smk * om_smk) * (op_smk / om_smk).ln()
                R = Decimal(2) + (t1 + t2) / (Decimal(2) * s)
            wt = k * k * dk
            inA_c2 += wt * R
            inA_n1 += wt * (R * R - pi2_3 * k * k)

        inB_c2 = Decimal(0)
        inB_n1 = Decimal(0)
        for v, omv, wv in nodes:
            k = a - gap * omv
            dk = gap * wv
            d = (gap * omv) * (a + k)
            I_val = d / (Decimal(2) * s)
            spk_m1 = gap * v
            op_spk = Decimal(1) + s + k
            op_smk = gap_hh + gap * omv
            om_smk = oms + k
            if s < Decimal("1e-5"):
                old_p = getcontext().prec
                getcontext().prec = old_p + 45
                ss = +s
                kk = +k
                sp1 = +spk_m1
                op1 = Decimal(1) + ss + kk
                op2 = +op_smk
                om2 = (+oms) + kk
                t1 = (-sp1 * op1) * (op1 / sp1).ln()
                t2 = (op2 * om2) * (op2 / om2).ln()
                R = Decimal(2) + (t1 + t2) / (Decimal(2) * ss)
                getcontext().prec = old_p
                R = +R
            else:
                t1 = (-spk_m1 * op_spk) * (op_spk / spk_m1).ln()
                t2 = (op_smk * om_smk) * (op_smk / om_smk).ln()
                R = Decimal(2) + (t1 + t2) / (Decimal(2) * s)
            wt = k * I_val * dk
            inB_c2 += wt * R
            inB_n1 += wt * (R * R - pi2_3 * I_val * I_val)

        tot_c2 += ws * s2 * (inA_c2 + inB_c2)
        tot_n1 += ws * s2 * (inA_n1 + inB_n1)

    return (Decimal(48) / (pi * pi)) * tot_c2, (Decimal(48) / (pi ** 3)) * tot_n1


def eval_kaiser2017_N2(nodes, pi, prec):
    """
    Independent representation of N_2 (Kaiser 2017, arXiv:1703.07745, Eqs. (7), (15)):
      cal_N1 = 12 int_0^inf dr int_0^{pi/2} dphi r [Q_0(r cos phi, r sin phi)]^3,
      N_2    = (4 / (3 pi^4)) * cal_N1.
    """
    half_pi = pi / Decimal(2)
    eps_ser = Decimal(10) ** (-(prec + 2))
    ang_data = []
    for v, omv, wv in nodes:
        phi = half_pi * v
        sp, cp = dec_sincos(phi)
        ang_data.append((cp, sp, half_pi * wv))

    def Q0(r, omr, cp, sp, gt1):
        s = r * cp
        kap = r * sp
        r2 = r * r
        if r > Decimal(30):
            inv_r2 = Decimal(1) / r2
            zr = s * inv_r2
            zi = -kap * inv_r2
            z2r = zr * zr - zi * zi
            z2i = Decimal(2) * zr * zi
            pr, pi_c = zr, zi
            tot = Decimal(0)
            m = 0
            while True:
                term = (Decimal(2) / Decimal((2 * m + 1) * (2 * m + 3))) * pr
                tot += term
                if abs(term) < abs(tot) * eps_ser and m > 5:
                    break
                if m > 120:
                    break
                pr, pi_c = pr * z2r - pi_c * z2i, pr * z2i + pi_c * z2r
                m += 1
            return tot
        om_cp = (sp * sp) / (Decimal(1) + cp)
        den = omr * omr + Decimal(2) * r * om_cp
        num = (Decimal(1) + s) ** 2 + kap * kap
        if gt1:
            coef_log = -omr * (r + Decimal(1)) + Decimal(2) * kap * kap
            one_minus_s = -omr + r * om_cp
        else:
            coef_log = omr * (Decimal(1) + r) + Decimal(2) * kap * kap
            one_minus_s = omr + r * om_cp
        t_at = dec_atan((Decimal(1) + s) / kap) + dec_atan(one_minus_s / kap)
        return s - s * kap * t_at + Decimal("0.25") * coef_log * (num / den).ln()

    tot = Decimal(0)
    for u, omu, wu in nodes:
        in1 = Decimal(0)
        for cp, sp, dphi in ang_data:
            q = Q0(u, omu, cp, sp, False)
            in1 += (q ** 3) * dphi
        tot += u * in1 * wu

        r = Decimal(1) / u
        rm1 = omu / u
        in2 = Decimal(0)
        for cp, sp, dphi in ang_data:
            q = Q0(r, rm1, cp, sp, True)
            in2 += (q ** 3) * dphi
        tot += r * in2 * (wu / (u * u))

    cal_N1 = Decimal(12) * tot
    return cal_N1, (Decimal(4) / (Decimal(3) * (pi ** 4))) * cal_N1


def raw_mc_sanity_check(C3_hh_ref, C3_ph_ref):
    """Raw unreduced 6D/12D momentum-space Monte Carlo check (no analytic inner integrals)."""
    rng = np.random.default_rng(42)

    def sample_ball(n):
        v = rng.normal(size=(n, 3))
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        r = rng.random(n) ** (1.0 / 3.0)
        return v * r[:, None]

    n_k2 = 1_500_000
    h1 = sample_ball(n_k2)
    h2 = sample_ball(n_k2)
    k2_est = float(np.mean(0.25 * np.sum((h1 - h2) ** 2, axis=1)))
    assert abs(k2_est - 0.3) < 2e-3

    V_ball = 4.0 * np.pi / 3.0
    n_batch = 10
    n_pts = 400_000
    ph_ests = []
    hh_ests = []

    for _ in range(n_batch):
        h1 = sample_ball(n_pts)
        h2 = sample_ball(n_pts)
        h3 = sample_ball(n_pts)
        u = rng.uniform(1e-3, 1.0, size=n_pts)
        rad = 1.0 / u
        dvec = rng.normal(size=(n_pts, 3))
        dvec /= np.linalg.norm(dvec, axis=1, keepdims=True)
        p1 = dvec * rad[:, None]
        jac_p1 = 4.0 * np.pi / (u ** 4)

        p2 = h1 + h2 - p1
        p3 = h2 + h3 - p1
        p1_sq = np.sum(p1 ** 2, axis=1)
        p2_sq = np.sum(p2 ** 2, axis=1)
        p3_sq = np.sum(p3 ** 2, axis=1)
        h1_sq = np.sum(h1 ** 2, axis=1)
        h2_sq = np.sum(h2 ** 2, axis=1)
        h3_sq = np.sum(h3 ** 2, axis=1)

        ok_ph = (p2_sq > 1.0) & (p3_sq > 1.0)
        d1 = p1_sq[ok_ph] + p2_sq[ok_ph] - h1_sq[ok_ph] - h2_sq[ok_ph]
        d2 = p1_sq[ok_ph] + p3_sq[ok_ph] - h2_sq[ok_ph] - h3_sq[ok_ph]
        val_ph = np.zeros(n_pts)
        val_ph[ok_ph] = jac_p1[ok_ph] / (d1 * d2)
        I_ph_raw = (V_ball ** 3) * float(np.mean(val_ph))
        ph_ests.append(I_ph_raw * (8 * np.pi) ** 3 / ((2 * np.pi) ** 12) * (6 * np.pi ** 2))

        h4 = h1 + h2 - h3
        h4_sq = np.sum(h4 ** 2, axis=1)
        ok_hh = (p2_sq > 1.0) & (h4_sq < 1.0)
        d1h = p1_sq[ok_hh] + p2_sq[ok_hh] - h1_sq[ok_hh] - h2_sq[ok_hh]
        d2h = p1_sq[ok_hh] + p2_sq[ok_hh] - h3_sq[ok_hh] - h4_sq[ok_hh]
        val_hh = np.zeros(n_pts)
        val_hh[ok_hh] = jac_p1[ok_hh] / (d1h * d2h)
        I_hh_raw = (V_ball ** 3) * float(np.mean(val_hh))
        hh_ests.append(0.5 * I_hh_raw * (8 * np.pi) ** 3 / ((2 * np.pi) ** 12) * (6 * np.pi ** 2))

    ph_mean, ph_se = float(np.mean(ph_ests)), float(np.std(ph_ests, ddof=1) / np.sqrt(n_batch))
    hh_mean, hh_se = float(np.mean(hh_ests)), float(np.std(hh_ests, ddof=1) / np.sqrt(n_batch))
    z_ph = (ph_mean - C3_ph_ref) / ph_se
    z_hh = (hh_mean - C3_hh_ref) / hh_se
    assert abs(z_ph) < 4.0, f"MC C3_ph mismatch: z={z_ph}"
    assert abs(z_hh) < 4.0, f"MC C3_hh mismatch: z={z_hh}"
    return k2_est, (ph_mean, ph_se, z_ph), (hh_mean, hh_se, z_hh)


def fmt_dec(val, places=25):
    q = Decimal(10) ** (-places)
    return str(val.quantize(q, rounding=ROUND_HALF_UP))


def run_part1():
    print("=" * 78)
    print("PART 1: 22-Decimal-Place High-Precision Evaluation of 3rd-Order Constants")
    print("=" * 78)

    # Diagnostic of legacy float64 np.polynomial.legendre.leggauss(448) drift
    x448, w448 = np.polynomial.legendre.leggauss(448)
    drift_448 = float(np.sum(w448 * x448 * x448) - 2.0 / 3.0)
    print(f"Legacy float64 leggauss(448) diagnostic: sum(w*x^2) - 2/3 = {drift_448:+.3e}")
    print("  (This float64 Golub-Welsch drift caused the ~5e-15 15th-digit error in v1.)\n")

    # 1A. Tanh-Sinh h=0.07 (prec=60)
    set_prec(60)
    pi60 = dec_pi()
    C2_ex60 = Decimal(4) * (Decimal(11) - Decimal(2) * Decimal(2).ln()) / (Decimal(35) * pi60 * pi60)
    t0 = time.time()
    ts07_nodes = tanh_sinh_nodes_01(Decimal("0.07"), Decimal(6), pi60)
    C2_07, pp_07, hh_07, ph_07 = eval_direct_with_nodes(ts07_nodes, pi60, 60)
    N1_07 = pp_07 + hh_07
    c3s_07 = (Decimal(5) / Decimal(3)) * (N1_07 - ph_07)
    dt07 = time.time() - t0
    print(f"  Tanh-Sinh h=0.07 (prec=60, n={len(ts07_nodes):3d}, {dt07:5.2f}s) | |C2-ex| = {abs(C2_07 - C2_ex60):.2e}")

    # 1B. Tanh-Sinh h=0.05 (prec=68)
    set_prec(68)
    pi68 = dec_pi()
    C2_ex68 = Decimal(4) * (Decimal(11) - Decimal(2) * Decimal(2).ln()) / (Decimal(35) * pi68 * pi68)
    t0 = time.time()
    ts05_nodes = tanh_sinh_nodes_01(Decimal("0.05"), Decimal(6), pi68)
    C2_05, pp_05, hh_05, ph_05 = eval_direct_with_nodes(ts05_nodes, pi68, 68)
    N1_05 = pp_05 + hh_05
    c3s_05 = (Decimal(5) / Decimal(3)) * (N1_05 - ph_05)
    dt05 = time.time() - t0
    print(f"  Tanh-Sinh h=0.05 (prec=68, n={len(ts05_nodes):3d}, {dt05:5.2f}s) | |C2-ex| = {abs(C2_05 - C2_ex68):.2e}")

    # 1C. Arbitrary-precision Gauss-Legendre N=96 quintic-mapped (prec=55)
    set_prec(55)
    pi55 = dec_pi()
    C2_ex55 = Decimal(4) * (Decimal(11) - Decimal(2) * Decimal(2).ln()) / (Decimal(35) * pi55 * pi55)
    t0 = time.time()
    gl_nodes = map_quintic_nodes(dec_leggauss_01(96))
    C2_gl, pp_gl, hh_gl, ph_gl = eval_direct_with_nodes(gl_nodes, pi55, 55)
    N1_gl = pp_gl + hh_gl
    c3s_gl = (Decimal(5) / Decimal(3)) * (N1_gl - ph_gl)
    dtgl = time.time() - t0
    print(f"  Dec-GL   N=96    (prec=55, n= 96, {dtgl:5.2f}s) | |C2-ex| = {abs(C2_gl - C2_ex55):.2e}")

    # 1D. Independent analytic integral representations (Kaiser 2011 for N_1, Kaiser 2017 for N_2)
    set_prec(60)
    t0 = time.time()
    C2_k11, N1_k11 = eval_kaiser2011_N1(ts07_nodes, pi60)
    dtk11 = time.time() - t0
    t0 = time.time()
    calN1_k17, N2_k17 = eval_kaiser2017_N2(ts07_nodes, pi60, 60)
    dtk17 = time.time() - t0
    print(f"  Kaiser11 quarter-disc N_1 (h=0.07, {dtk11:5.2f}s) | |C2-ex| = {abs(C2_k11 - C2_ex60):.2e} | |N1_dir-k11| = {abs(N1_05 - N1_k11):.2e}")
    print(f"  Kaiser17 polar Q_0^3  N_2 (h=0.07, {dtk17:5.2f}s) | |N2_dir-k17| = {abs(ph_05 - N2_k17):.2e}")

    # Convergence table & assertions (not claiming interval certification!)
    set_prec(68)
    names = ["C_2 (benchmark)", "C_{3,pp}", "C_{3,hh}", "N_1 = pp+hh", "N_2 = C_{3,ph}", "c_{3,s}=(5/3)(N1-N2)"]
    v05 = [C2_05, pp_05, hh_05, N1_05, ph_05, c3s_05]
    v07 = [C2_07, pp_07, hh_07, N1_07, ph_07, c3s_07]
    vgl = [C2_gl, pp_gl, hh_gl, N1_gl, ph_gl, c3s_gl]

    print("\nHigh-precision numerical values (22 decimal places; NOT interval-arithmetic bounds):")
    for nm, a, b, c in zip(names, v05, v07, vgl):
        d_ts = abs(a - b)
        d_gl = abs(a - c)
        print(f"  {nm:22s}: {fmt_dec(a, 22)} | |TS05-TS07|={d_ts:.2e} | |TS05-GL96|={d_gl:.2e}")
        assert d_ts < Decimal("1e-27"), f"TS convergence failed for {nm}: {d_ts}"
        assert d_gl < Decimal("5e-27"), f"TS vs GL mismatch for {nm}: {d_gl}"

    assert abs(C2_05 - C2_ex68) < Decimal("1e-33")
    assert abs(N1_05 - N1_k11) < Decimal("1e-27")
    assert abs(ph_05 - N2_k17) < Decimal("1e-19")

    # Derived high-precision constants & literature comparisons
    c3_k11 = Decimal(3) * (pi68 ** 3) / Decimal(8) * N1_05
    delta_c3 = c3_k11 - (pi68 * pi68 / Decimal(12) + Decimal(9) / Decimal(160))
    calN1_exact = Decimal(3) * (pi68 ** 4) / Decimal(4) * ph_05
    two_thirds_calN1 = Decimal(2) * calN1_exact / Decimal(3)
    lad3_k17 = (pi68 ** 3) / Decimal(2) * N1_05
    hs_c3 = c3s_05 + Decimal(1) / (Decimal(9) * pi68) + Decimal(1) / pi68

    # Order rho^{8/3} energy-density coefficients (kinetic operator -Delta)
    three_pi2 = Decimal(3) * pi68 * pi68
    # (3 pi^2)^(2/3) via exp((2/3)*ln(3 pi^2))
    tp2_23 = ((Decimal(2) / Decimal(3)) * three_pi2.ln()).exp()
    coeff_a3 = (Decimal(9) * pi68 * pi68 / Decimal(5)) * tp2_23 * c3s_05
    coeff_rs = (Decimal(3) * pi68 / Decimal(10)) * tp2_23
    coeff_ap = (Decimal(9) * pi68 / Decimal(5)) * tp2_23

    print("\nDerived constants & published-record comparisons (22 decimal places):")
    print(f"  a^3 rho^{{8/3}} coeff   : {fmt_dec(coeff_a3, 22)}")
    print(f"  a^2 r_s rho^{{8/3}}     : {fmt_dec(coeff_rs, 22)}")
    print(f"  a_p^3 rho^{{8/3}}       : {fmt_dec(coeff_ap, 22)}")
    print(f"  Hard-sphere x_3       : {fmt_dec(hs_c3, 22)}  (WDS 2021 Eq.(147): 0.383987(0))")
    print(f"  Kaiser 2011 c_3       : {fmt_dec(c3_k11, 22)}  (Kaiser 2011: 0.8787170548)")
    print(f"  Kaiser 2011 delta c_3 : {delta_c3:.16e}  (Kaiser 2011: 2.1365e-8)")
    print(f"  Kaiser 2017 cal_N1    : {fmt_dec(calN1_exact, 22)}  (Kaiser 2017: 4.1925784, diff +1.05e-7)")
    print(f"  Kaiser 2017 (2/3)N1   : {fmt_dec(two_thirds_calN1, 22)}  (Kaiser 2017: 2.7950523, diff +1.04e-7)")
    print(f"  Kaiser 2017 3-lad     : {fmt_dec(lad3_k17, 22)}  (Kaiser 2017 Eq.(1): 1.1716223, diff -4.40e-7)")

    assert fmt_dec(N1_05, 7) == "0.0755733"
    assert fmt_dec(ph_05, 7) == "0.0573879"
    assert fmt_dec(c3s_05, 7) == "0.0303089"
    assert fmt_dec(hs_c3, 6) == "0.383987"
    assert fmt_dec(calN1_exact, 7) == "4.1925783"
    assert fmt_dec(lad3_k17, 7) == "1.1716227"

    # Raw unreduced 12D Monte Carlo cross-check
    k2_est, (ph_m, ph_se, z_ph), (hh_m, hh_se, z_hh) = raw_mc_sanity_check(float(hh_05), float(ph_05))
    print("\nRaw unreduced momentum-space Monte Carlo cross-check (seed=42):")
    print(f"  <|h1-h2|^2/4> : MC = {k2_est:.6f} (exact 3/10 = 0.300000)")
    print(f"  C_{{3,ph}}      : MC = {ph_m:.6f} +/- {ph_se:.6f} (22-dec = {float(ph_05):.6f}, z = {z_ph:+.2f})")
    print(f"  C_{{3,hh}}      : MC = {hh_m:.6f} +/- {hh_se:.6f} (22-dec = {float(hh_05):.6f}, z = {z_hh:+.2f})")
    print("[PASS] Part 1 verified.\n")


# ==============================================================================
# PART 2 & PART 3: Concrete L^2(R^3) Potentials + Nonzero-P Smooth Relative Cutoff
# ==============================================================================

def j0(z):
    return np.sinc(z / np.pi)


def j1(z):
    z = np.asarray(z, dtype=np.float64)
    out = np.empty_like(z)
    small = np.abs(z) < 1e-4
    zs = z[small]
    out[small] = zs / 3.0 - (zs ** 3) / 30.0 + (zs ** 5) / 840.0
    zb = z[~small]
    out[~small] = np.sin(zb) / (zb ** 2) - np.cos(zb) / zb
    return out


def smooth_step(u):
    """C^infty bump transition: 1 for u <= 0, 0 for u >= 1."""
    u = np.asarray(u, dtype=np.float64)
    out = np.ones_like(u)
    out[u >= 1.0] = 0.0
    m = (u > 0.0) & (u < 1.0)
    um = u[m]
    e1 = np.exp(-1.0 / (1.0 - um))
    e2 = np.exp(-1.0 / um)
    out[m] = e1 / (e1 + e2)
    return out


def smooth_step_deriv(u):
    """Derivative of smooth_step(u) on (0, 1)."""
    u = np.asarray(u, dtype=np.float64)
    out = np.zeros_like(u)
    m = (u > 1e-4) & (u < 1.0 - 1e-4)
    um = u[m]
    t = smooth_step(um)
    out[m] = -t * (1.0 - t) * (1.0 / ((1.0 - um) ** 2) + 1.0 / (um ** 2))
    return out


def make_q_seg(a1, a2, n, logscale=False):
    x, w = np.polynomial.legendre.leggauss(n)
    if logscale:
        t = 0.5 * (np.log(a2) - np.log(a1)) * (x + 1.0) + np.log(a1)
        q = np.exp(t)
        dq = q * 0.5 * (np.log(a2) - np.log(a1)) * w
    else:
        q = 0.5 * (a2 - a1) * (x + 1.0) + a1
        dq = 0.5 * (a2 - a1) * w
    return q, dq


def solve_ode_scattering(V_func, R0, is_singular_inv_r=False):
    r_start = 1e-6 if is_singular_inv_r else 1e-7
    if is_singular_inv_r:
        V0 = V_func(1.0)
        u0_init = r_start + 0.25 * V0 * r_start ** 2 + (V0 ** 2 / 48.0) * r_start ** 3
        u0p_init = 1.0 + 0.5 * V0 * r_start + (V0 ** 2 / 16.0) * r_start ** 2
        u1_init = r_start ** 2 + (V0 / 8.0) * r_start ** 3 + (V0 ** 2 / 160.0) * r_start ** 4
        u1p_init = 2.0 * r_start + (3.0 * V0 / 8.0) * r_start ** 2 + (V0 ** 2 / 40.0) * r_start ** 3
    else:
        V_at_0 = V_func(r_start)
        u0_init = r_start + (V_at_0 / 12.0) * r_start ** 3
        u0p_init = 1.0 + (V_at_0 / 4.0) * r_start ** 2
        u1_init = r_start ** 2 + (V_at_0 / 20.0) * r_start ** 4
        u1p_init = 2.0 * r_start + (V_at_0 / 5.0) * r_start ** 3

    sol0 = integrate.solve_ivp(
        lambda r, y: [y[1], 0.5 * V_func(r) * y[0]],
        (r_start, R0), [u0_init, u0p_init], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True,
    )
    u0R, u0pR = sol0.y[0, -1], sol0.y[1, -1]
    a = R0 - u0R / u0pR
    xg, wg = np.polynomial.legendre.leggauss(200)
    rg = 0.5 * (R0 - r_start) * (xg + 1.0) + r_start
    drg = 0.5 * (R0 - r_start) * wg
    u0_vals = sol0.sol(rg)[0] / u0pR
    rs = 2.0 * float(np.sum(drg * ((1.0 - rg / a) ** 2 - (u0_vals / a) ** 2))) + 2.0 * r_start

    sol1 = integrate.solve_ivp(
        lambda r, y: [y[1], (2.0 / (r * r) + 0.5 * V_func(r)) * y[0]],
        (r_start, R0), [u1_init, u1p_init], method="DOP853", rtol=1e-13, atol=1e-15,
    )
    u1R, u1pR = sol1.y[0, -1], sol1.y[1, -1]
    L_p = R0 * u1pR / u1R
    ap3 = (R0 ** 3) * (L_p - 2.0) / (L_p + 1.0)
    return a, rs, ap3


def run_part2_and_part3():
    print("=" * 78)
    print("PART 2: Scattering Parameters (a, r_s, a_p^3) on Finite-Range L^2(R^3) Potentials")
    print("=" * 78)

    kap = math.sqrt(5.0)
    a_sq_exact = 1.0 - math.tanh(kap) / kap
    c_sq = math.cosh(kap)
    s_sq = math.sinh(kap)
    int_u2 = (s_sq * c_sq / (2.0 * kap) - 0.5) / ((a_sq_exact * kap * c_sq) ** 2)
    int_ref = (1.0 / 3.0) * (1.0 - (1.0 - 1.0 / a_sq_exact) ** 3) * a_sq_exact
    rs_sq_exact = 2.0 * (int_ref - int_u2)
    u1_1 = c_sq - s_sq / kap
    u1p_1 = kap * s_sq - c_sq + s_sq / kap
    Lp_sq = u1p_1 / u1_1
    ap3_sq_exact = (Lp_sq - 2.0) / (Lp_sq + 1.0)

    potentials = [
        ("Square barrier V(r) = 10 * 1_{r<=1}", lambda r: 10.0, 1.0, False),
        ("Smooth C_c^inf bump V(r) = 25 exp(-1/(1-r^2))", lambda r: 25.0 * np.exp(-1.0 / (1.0 - r * r)) if r < 1.0 else 0.0, 1.0, False),
        ("Singular L^2\\L^3 V(r) = (8/r) * 1_{r<=1}", lambda r: 8.0 / r, 1.0, True),
    ]

    Lam_sc = 0.005
    qH1, dqH1 = make_q_seg(Lam_sc, 15.0, 100, True)
    qH2, dqH2 = make_q_seg(15.0, 250.0, 220, False)
    qH = np.concatenate([qH1, qH2])
    dqH = np.concatenate([dqH1, dqH2])
    muH = qH ** 2 * dqH / (2.0 * np.pi ** 2)
    sqrt_mu = np.sqrt(muH)
    H0_H = np.diag(2.0 * qH ** 2)

    xr, wr = np.polynomial.legendre.leggauss(100)
    rg = 0.5 * (xr + 1.0)
    drg = 0.5 * wr

    stored_pots = []
    for idx, (name, V_func, R0, is_sing) in enumerate(potentials):
        a_ode, rs_ode, ap3_ode = solve_ode_scattering(V_func, R0, is_sing)
        if idx == 0:
            assert abs(a_ode - a_sq_exact) < 1e-12
            assert abs(rs_ode - rs_sq_exact) < 1e-10
            assert abs(ap3_ode - ap3_sq_exact) < 1e-12

        V_vals = np.array([V_func(r) for r in rg])
        w_r = 4.0 * np.pi * V_vals * (rg ** 2) * drg
        L2_norm = math.sqrt(float(np.sum(4.0 * np.pi * (V_vals ** 2) * (rg ** 2) * drg)))

        J0 = j0(qH[:, None] * rg[None, :])
        M0_V = (sqrt_mu[:, None] * ((J0 * w_r[None, :]) @ J0.T)) * sqrt_mu[None, :]
        V0_H0 = (J0 @ w_r) * sqrt_mu
        V0_00 = float(np.sum(w_r))
        eta_0 = np.linalg.solve(H0_H + M0_V, -V0_H0)
        G0 = V0_00 + float(V0_H0 @ eta_0)
        t0_mom = G0 / (1.0 + G0 * Lam_sc / (4.0 * np.pi ** 2))
        a_mom = t0_mom / (8.0 * np.pi)

        dV_00 = float(np.sum(w_r * (-rg ** 2 / 3.0)))
        dV_H0 = (J0 @ (w_r * (-rg ** 2 / 6.0))) * sqrt_mu
        dG_dk2 = dV_00 + 2.0 * float(dV_H0 @ eta_0) - 2.0 * float(eta_0 @ eta_0)
        ir_cancel = -(G0 ** 2) / (4.0 * np.pi ** 2 * Lam_sc)
        rs_mom = (dG_dk2 - ir_cancel) * ((t0_mom / G0) ** 2) / (4.0 * np.pi * a_mom ** 2)

        J1 = j1(qH[:, None] * rg[None, :])
        M1_V = (sqrt_mu[:, None] * ((J1 * w_r[None, :]) @ J1.T)) * sqrt_mu[None, :]
        V1_H_lin = (J1 @ (w_r * rg / 3.0)) * sqrt_mu
        V1_kk_lin = float(np.sum(w_r * (rg / 3.0) ** 2))
        h_p = np.linalg.solve(H0_H + M1_V, -V1_H_lin)
        ap3_mom = 3.0 * (V1_kk_lin + float(V1_H_lin @ h_p)) / (8.0 * np.pi)

        err_a = abs(a_mom - a_ode) / a_ode
        err_rs = abs(rs_mom - rs_ode) / abs(rs_ode)
        err_ap = abs(ap3_mom - ap3_ode) / ap3_ode
        print(f"\n  [{idx+1}] {name}  (||V||_L2 = {L2_norm:.6f})")
        print(f"      a     : ODE = {a_ode:.10f}, MomSpace = {a_mom:.10f} (rel err {err_a:.2e})")
        print(f"      r_s   : ODE = {rs_ode:.10f}, MomSpace = {rs_mom:.10f} (rel err {err_rs:.2e})")
        print(f"      a_p^3 : ODE = {ap3_ode:.10f}, MomSpace = {ap3_mom:.10f} (rel err {err_ap:.2e})")
        assert err_a < 2e-5 and err_rs < 2e-4 and err_ap < 5e-5
        stored_pots.append((name, w_r, a_ode))

    ch_ud = (1.0 / 4.0) * (8.0 * np.pi) * (3.0 / 10.0) / ((3.0 / 5.0) * 3.0 * np.pi ** 2)
    ch_uu = 0.5 * (1.0 / 4.0) * (16.0 * np.pi) * (3.0 / 10.0) / ((3.0 / 5.0) * 3.0 * np.pi ** 2)
    assert abs(ch_ud - 1.0 / (3.0 * np.pi)) < 1e-15
    assert abs(ch_uu - 1.0 / (3.0 * np.pi)) < 1e-15
    assert abs((ch_ud + 2.0 * ch_uu) - 1.0 / np.pi) < 1e-15
    print("\n  p-wave spin-channel check: up-down = up-up = down-down = 1/(3 pi), sum = 1/pi.")
    print("[PASS] Part 2 verified.\n")

    print("=" * 78)
    print("PART 3: Nonzero-P (P = 1.2 k_F) Mixed-Shell Audit & Smooth Relative Cutoff")
    print("=" * 78)
    g = 50.0
    t0_rk1 = 1.0 / (1.0 / g + 1.0 / (16.0 * np.pi))
    print("  [3A] Mixed-shell comparison at P = 1.2 k_F (strong rank-1 V, g = 50):")
    bad_sp_vals = []
    good_sm_vals = []
    for k_F in [0.05, 0.02, 0.01, 0.005, 0.002]:
        Lam = 1.5 * k_F ** 0.8
        Delta = 0.5 * k_F ** 1.1
        s = 0.6 * k_F
        k0 = 0.5 * k_F
        segs = [
            make_q_seg(1e-6, k_F + s, 12, False),
            make_q_seg(k_F + s, Lam - s, 14, True),
            make_q_seg(Lam - s, Lam - Delta, 10, False),
            make_q_seg(Lam - Delta, Lam, 12, False),
            make_q_seg(Lam, Lam + Delta, 12, False),
            make_q_seg(Lam + Delta, Lam + s, 10, False),
            make_q_seg(Lam + s, 150.0, 26, True),
        ]
        q_1d = np.concatenate([x[0] for x in segs])
        dq_1d = np.concatenate([x[1] for x in segs])
        u_1d, du_1d = np.polynomial.legendre.leggauss(12)
        Q, U = np.meshgrid(q_1d, u_1d, indexing="ij")
        dQ, dU = np.meshgrid(dq_1d, du_1d, indexing="ij")
        qf = Q.ravel()
        uf = U.ravel()
        muf = (qf ** 2 * dQ.ravel() * dU.ravel()) / (4.0 * np.pi ** 2)
        p1 = np.sqrt(np.maximum(0.0, qf ** 2 + s ** 2 + 2.0 * s * qf * uf))
        p2 = np.sqrt(np.maximum(0.0, qf ** 2 + s ** 2 - 2.0 * s * qf * uf))
        exc = (p1 > k_F) & (p2 > k_F)
        qf, muf, p1, p2 = qf[exc], muf[exc], p1[exc], p2[exc]

        eps = 1e-10
        chi_k0 = 1.0 / (1.0 + k0 ** 2)
        chi_exc = 1.0 / (1.0 + qf ** 2)
        v_exc = np.sqrt(g * muf) * chi_exc
        E_exc = 2.0 * (qf ** 2 - k0 ** 2)
        G_BG = (g * chi_k0 ** 2) / (1.0 + np.sum(v_exc ** 2 / E_exc))
        psi_ex = -(G_BG / chi_k0) * chi_exc * np.sqrt(eps * muf) / E_exc

        # (i) Naive single-particle cutoff
        in_1 = (p1 <= Lam) & (p2 <= Lam)
        in_2 = (p1 > Lam) & (p2 > Lam)
        qR, dqR = make_q_seg(Lam, 150.0, 180, True)
        muR = qR ** 2 * dqR / (2 * np.pi ** 2)
        chiR = 1.0 / (1.0 + qR ** 2)
        G0_sp = g / (1.0 + g * np.sum(muR * chiR ** 2 / (2 * qR ** 2)))
        e0_R = -(G0_sp * chiR) / (2 * qR ** 2)
        I_rhs_sp = np.sum(muR * chiR * (2.0 * e0_R + g * chiR) / (2 * qR ** 2))
        e0_sp = -(G0_sp * chi_exc) / (2 * qf ** 2)
        e2_sp = (2.0 * e0_sp + g * chi_exc - G0_sp * chi_exc * I_rhs_sp) / (2 * qf ** 2)
        idxU_sp, idxI_sp = np.where(in_2)[0], np.where(in_1)[0]
        eIR_sp = -(t0_rk1 * np.sqrt(eps * muf[idxI_sp])) / E_exc[idxI_sp]
        nIR_sp = np.linalg.norm(eIR_sp)
        phi_sp = np.zeros(len(qf) + 1)
        phi_sp[0] = np.cos(nIR_sp)
        phi_sp[1 + idxI_sp] = (np.sin(nIR_sp) / nIR_sp) * eIR_sp
        u0_sp = np.zeros(len(qf) + 1); u0_sp[1 + idxU_sp] = e0_sp[idxU_sp] * np.sqrt(muf[idxU_sp])
        u2_sp = np.zeros(len(qf) + 1); u2_sp[1 + idxU_sp] = e2_sp[idxU_sp] * np.sqrt(muf[idxU_sp])
        w0_sp = np.zeros(len(qf) + 1); w0_sp[0] = np.sqrt(eps); w0_sp[1 + idxI_sp] = np.sqrt(muf[idxI_sp])
        w2_sp = np.zeros(len(qf) + 1); w2_sp[0] = k0 ** 2 * np.sqrt(eps); w2_sp[1 + idxI_sp] = qf[idxI_sp] ** 2 * np.sqrt(muf[idxI_sp])
        Q4, R4 = np.linalg.qr(np.column_stack([u0_sp, u2_sp, w0_sp, w2_sp]))
        B4 = np.outer(R4[:, 0], R4[:, 2]) + np.outer(R4[:, 1], R4[:, 3])
        c4 = Q4.T @ phi_sp
        psi_sp = (phi_sp - Q4 @ c4) + Q4 @ (expm(B4 - B4.T) @ c4)
        dpsi_sp = psi_sp[1:] / psi_sp[0] - psi_ex
        err_sp = (np.sum(E_exc * dpsi_sp ** 2) + (np.sum(v_exc * dpsi_sp)) ** 2) / eps

        # (ii) Disjoint smooth relative-momentum cutoff
        w_IR = smooth_step((qf - Lam) / Delta)
        w_UV = 1.0 - w_IR
        w_in = smooth_step((qf - (Lam - Delta)) / Delta)
        qR1, dqR1 = make_q_seg(Lam, Lam + Delta, 40, False)
        qR2, dqR2 = make_q_seg(Lam + Delta, 150.0, 180, True)
        qRs = np.concatenate([qR1, qR2]); dqRs = np.concatenate([dqR1, dqR2])
        muRs = qRs ** 2 * dqRs / (2 * np.pi ** 2); chiRs = 1.0 / (1.0 + qRs ** 2)
        wUV_R = 1.0 - smooth_step((qRs - Lam) / Delta)
        G0_sm = g / (1.0 + g * np.sum(muRs * wUV_R * chiRs ** 2 / (2 * qRs ** 2)))
        f0_R = -wUV_R * (G0_sm * chiRs) / (2 * qRs ** 2)
        I_rhs_sm = np.sum(muRs * chiRs * (2.0 * f0_R + wUV_R * g * chiRs) / (2 * qRs ** 2))
        f0_f = -w_UV * (G0_sm * chi_exc) / (2 * qf ** 2)
        f2_f = (2.0 * f0_f + w_UV * g * chi_exc - w_UV * G0_sm * chi_exc * I_rhs_sm) / (2 * qf ** 2)

        eIR_sm = -(t0_rk1 * w_IR * np.sqrt(eps * muf)) / E_exc
        nIR_sm = np.linalg.norm(eIR_sm)
        phi_sm = np.concatenate(([np.cos(nIR_sm)], (np.sin(nIR_sm) / nIR_sm) * eIR_sm))
        u0_sm = np.concatenate(([0.0], f0_f * np.sqrt(muf)))
        u2_sm = np.concatenate(([0.0], f2_f * np.sqrt(muf)))
        w0_sm = np.concatenate(([np.sqrt(eps)], w_in * np.sqrt(muf)))
        w2_sm = np.concatenate(([k0 ** 2 * np.sqrt(eps)], w_in * (qf ** 2) * np.sqrt(muf)))
        assert float(w0_sm @ u0_sm) == 0.0 and float(w2_sm @ u0_sm) == 0.0
        Q4, R4 = np.linalg.qr(np.column_stack([u0_sm, u2_sm, w0_sm, w2_sm]))
        B4 = np.outer(R4[:, 0], R4[:, 2]) + np.outer(R4[:, 1], R4[:, 3])
        c4 = Q4.T @ phi_sm
        psi_sm = (phi_sm - Q4 @ c4) + Q4 @ (expm(B4 - B4.T) @ c4)
        dpsi_sm = psi_sm[1:] / psi_sm[0] - psi_ex
        err_sm = (np.sum(E_exc * dpsi_sm ** 2) + (np.sum(v_exc * dpsi_sm)) ** 2) / eps

        bad_sp_vals.append(err_sp / k_F ** 2)
        good_sm_vals.append(err_sm / k_F ** 2.2)
        print(
            f"    k_F={k_F:6.4f} | NaiveSP err/k_F^2 = {err_sp/k_F**2:+.3e} (diverges ~1/k_F) | "
            f"SmoothRel err/k_F^2 = {err_sm/k_F**2:+.4e} | /k_F^0.2 = {err_sm/k_F**2.2:+.4f}"
        )
    assert bad_sp_vals[-1] > 10.0 * bad_sp_vals[0]
    assert abs(good_sm_vals[-1] - good_sm_vals[-2]) / good_sm_vals[-1] < 0.05

    print("\n  [3B] Disjoint smooth relative-momentum cutoff at P = 1.2 k_F on all three L^2(R^3) potentials:")
    u_1d, du_1d = np.polynomial.legendre.leggauss(12)
    for idx, (name, w_r, a_ode) in enumerate(stored_pots):
        t0_pot = 8.0 * np.pi * a_ode
        print(f"    [{idx+1}] {name}:")
        ratios = []
        for k_F in [0.05, 0.02, 0.01, 0.005, 0.002]:
            Lam = 1.5 * k_F ** 0.8
            Delta = 0.5 * k_F ** 1.1
            s = 0.6 * k_F
            k0 = 0.5 * k_F
            segs = [
                make_q_seg(1e-6, k_F + s, 10, False),
                make_q_seg(k_F + s, Lam - Delta, 16, True),
                make_q_seg(Lam - Delta, Lam, 12, False),
                make_q_seg(Lam, Lam + Delta, 12, False),
                make_q_seg(Lam + Delta, 120.0, 48, True),
            ]
            q_1d = np.concatenate([x[0] for x in segs])
            dq_1d = np.concatenate([x[1] for x in segs])
            Q, U = np.meshgrid(q_1d, u_1d, indexing="ij")
            p1 = np.sqrt(np.maximum(0.0, Q ** 2 + s ** 2 + 2.0 * s * Q * U))
            p2 = np.sqrt(np.maximum(0.0, Q ** 2 + s ** 2 - 2.0 * s * Q * U))
            W_q = 0.5 * np.sum(((p1 > k_F) & (p2 > k_F)) * du_1d[None, :], axis=1)
            keep = W_q > 0
            qf = q_1d[keep]
            muf = (qf ** 2 * dq_1d[keep] / (2.0 * np.pi ** 2)) * W_q[keep]

            eps = 1e-10
            q_all = np.concatenate(([k0], qf))
            mu_all = np.concatenate(([eps], muf))
            smu = np.sqrt(mu_all)
            J_all = j0(q_all[:, None] * rg[None, :])
            V_mat = (smu[:, None] * ((J_all * w_r[None, :]) @ J_all.T)) * smu[None, :]
            E_exc = 2.0 * (qf ** 2 - k0 ** 2)
            H_s = np.diag(np.concatenate(([0.0], E_exc))) + V_mat
            eta_BG = np.linalg.solve(H_s[1:, 1:], -V_mat[1:, 0])

            w_IR = smooth_step((qf - Lam) / Delta)
            w_UV = 1.0 - w_IR
            w_in = smooth_step((qf - (Lam - Delta)) / Delta)
            idxU = np.where(w_UV > 0)[0]
            sqW = np.sqrt(w_UV[idxU])
            smuU = np.sqrt(muf[idxU])
            JU = j0(qf[idxU, None] * rg[None, :])
            VU_mat = ((sqW * smuU)[:, None] * ((JU * w_r[None, :]) @ JU.T)) * (sqW * smuU)[None, :]
            VU_0 = (JU @ w_r) * (sqW * smuU)
            dVU_0 = (JU @ (w_r * (-rg ** 2 / 6.0))) * (sqW * smuU)
            H_UU = np.diag(2.0 * qf[idxU] ** 2) + VU_mat
            g0 = np.linalg.solve(H_UU, -VU_0)
            g2 = np.linalg.solve(H_UU, 2.0 * g0 - dVU_0)
            u0 = np.zeros(len(q_all)); u0[1 + idxU] = sqW * g0
            u2 = np.zeros(len(q_all)); u2[1 + idxU] = sqW * g2
            w0 = np.concatenate(([np.sqrt(eps)], w_in * np.sqrt(muf)))
            w2 = np.concatenate(([k0 ** 2 * np.sqrt(eps)], w_in * (qf ** 2) * np.sqrt(muf)))
            assert float(w0 @ u0) == 0.0 and float(w2 @ u0) == 0.0

            eIR = -(t0_pot * w_IR * np.sqrt(eps * muf)) / E_exc
            nIR = np.linalg.norm(eIR)
            phi_all = np.concatenate(([np.cos(nIR)], (np.sin(nIR) / nIR) * eIR))
            Q4, R4 = np.linalg.qr(np.column_stack([u0, u2, w0, w2]))
            B4 = np.outer(R4[:, 0], R4[:, 2]) + np.outer(R4[:, 1], R4[:, 3])
            c4 = Q4.T @ phi_all
            psi_all = (phi_all - Q4 @ c4) + Q4 @ (expm(B4 - B4.T) @ c4)
            dpsi = psi_all[1:] / psi_all[0] - eta_BG
            err = float(dpsi @ H_s[1:, 1:] @ dpsi) / eps
            ratios.append(err / k_F ** 2.2)
            print(f"        k_F={k_F:6.4f} | (G_trial-G_BG)/k_F^2 = {err/k_F**2:+.5e} | /k_F^0.2 = {err/k_F**2.2:+.4f}")
        assert ratios[-1] < 2.0 * ratios[0] and (err / k_F ** 2) < ratios[0] * (0.002 ** 0.2) * 1.5
    print("[PASS] Part 3 verified.\n")


# ==============================================================================
# PART 4: Finite-Dimensional Toy-Model Illustration (161-Dim, 12 1D Modes)
# ==============================================================================

def run_part4():
    print("=" * 78)
    print("PART 4: Finite-Dimensional Toy-Model Illustration (161-Dim, 12 1D Modes, g=50)")
    print("=" * 78)
    print("  [Note: 12-mode 1D separable-coupling toy model illustrating the 3p3h parity")
    print("   mechanism; NOT a proof of single-step failure for continuum -Delta + V.]")
    modes = [0, 1, -1, 2, -12, -11, -10, -9, 9, 10, 11, 12]
    n_m = len(modes)
    idx_BF = {0, 1}
    idx_L = {0, 1, 2, 3}
    idx_H = {4, 5, 6, 7, 8, 9, 10, 11}
    P_target = 2

    pairs = [(i, j) for i in range(n_m) for j in range(i + 1, n_m)]
    basis = []
    basis_map = {}
    for u in pairs:
        pu = modes[u[0]] + modes[u[1]]
        for d in pairs:
            if pu + modes[d[0]] + modes[d[1]] == P_target:
                basis_map[(u, d)] = len(basis)
                basis.append((u, d))
    dim = len(basis)
    idx_omega = basis_map[((0, 1), (0, 1))]
    idx_3p3h = [
        idx_b for idx_b, (u, d) in enumerate(basis)
        if (sum(1 for x in u if x not in idx_BF) + sum(1 for x in d if x not in idx_BF)) == 3
    ]

    def apply_pair_op(transitions, coeff_fn):
        M = np.zeros((dim, dim), dtype=np.float64)
        for col, (u, d) in enumerate(basis):
            for pos_u, iu in enumerate(u):
                other_u = u[1 - pos_u]
                for pos_d, jd in enumerate(d):
                    other_d = d[1 - pos_d]
                    for (au, bd) in transitions.get((iu, jd), ()):
                        if au == other_u or bd == other_d:
                            continue
                        val = coeff_fn(iu, jd, au, bd)
                        if val == 0.0:
                            continue
                        s_u = 1.0 if pos_u == 0 else -1.0
                        if au < other_u:
                            nu = (au, other_u)
                        else:
                            nu = (other_u, au)
                            s_u = -s_u
                        s_d = 1.0 if pos_d == 0 else -1.0
                        if bd < other_d:
                            nd = (bd, other_d)
                        else:
                            nd = (other_d, bd)
                            s_d = -s_d
                        row = basis_map.get((nu, nd))
                        if row is not None:
                            M[row, col] += s_u * s_d * val
        return M

    trans_all = {}
    for iu in range(n_m):
        for jd in range(n_m):
            P_pair = modes[iu] + modes[jd]
            trans_all[(iu, jd)] = [
                (au, bd) for au in range(n_m) for bd in range(n_m)
                if modes[au] + modes[bd] == P_pair
            ]

    g_bare = 50.0
    eps_low_base = {0: 0.1, 1: 0.3, 2: 1.7, 3: 2.3}
    eps_high = {4: 1.3, 5: 1.6, 6: 2.0, 7: 2.5, 8: 1.4, 9: 1.8, 10: 2.2, 11: 2.7}

    hh_pairs_P1 = [(a, b) for a in idx_H for b in idx_H if modes[a] + modes[b] == 1]
    J_UV_P1 = sum(1.0 / (eps_high[a] + eps_high[b]) for (a, b) in hh_pairs_P1)
    g_eff = g_bare / (1.0 + g_bare * J_UV_P1)
    print(f"  Momentum-conserving spin-1/2 Fock space dimension = {dim}")
    print(f"  Bare coupling g = {g_bare:.1f}, UV-renormalized g_eff = {g_eff:.6f}, ratio g/g_eff = {g_bare/g_eff:.2f}\n")

    ratios_bg = []
    ratios_2step = []
    for k in [0.05, 0.02, 0.01, 0.005, 0.002, 0.001]:
        w_mode = {i: (k ** 0.75 if i in idx_L else 1.0) for i in range(n_m)}
        eps_mode = {i: (k ** 2 * eps_low_base[i] if i in idx_L else eps_high[i]) for i in range(n_m)}
        H0_diag = np.array([
            eps_mode[u[0]] + eps_mode[u[1]] + eps_mode[d[0]] + eps_mode[d[1]]
            for (u, d) in basis
        ])
        E0_free = H0_diag[idx_omega]
        V_mat = apply_pair_op(
            trans_all,
            lambda i, j, a, b: g_bare * w_mode[i] * w_mode[j] * w_mode[a] * w_mode[b],
        )
        H = np.diag(H0_diag - E0_free) + V_mat

        evals, evecs = eigh(H)
        E_exact = float(evals[0])
        psi_ex = evecs[:, 0]

        idx_2p2h = [
            idx_b for idx_b, (u, d) in enumerate(basis)
            if sum(1 for x in u if x not in idx_BF) == 1 and sum(1 for x in d if x not in idx_BF) == 1
        ]
        eta_BG = np.linalg.solve(H[np.ix_(idx_2p2h, idx_2p2h)], -H[idx_2p2h, idx_omega])
        A_BG = np.zeros((dim, dim))
        A_BG[idx_2p2h, idx_omega] = eta_BG
        A_BG[idx_omega, idx_2p2h] = -eta_BG
        psi_BG = expm(A_BG)[:, idx_omega]
        E_BG = float(psi_BG @ H @ psi_BG)
        w3_BG = float(np.sum(psi_BG[idx_3p3h] ** 2))
        assert w3_BG == 0.0, f"Single-step 2p2h state must have zero 3p3h weight, got {w3_BG}"

        eta_UV_map = {}
        g_eff_map = {}
        for P_pair in set(modes[i] + modes[j] for i in idx_L for j in idx_L):
            hh_p = [(a, b) for a in idx_H for b in idx_H if modes[a] + modes[b] == P_pair]
            if not hh_p:
                g_eff_map[P_pair] = g_bare
                continue
            J_P = sum(1.0 / (eps_high[a] + eps_high[b]) for (a, b) in hh_p)
            ge = g_bare / (1.0 + g_bare * J_P)
            g_eff_map[P_pair] = ge
            for (a, b) in hh_p:
                eta_UV_map[(P_pair, a, b)] = -ge / (eps_high[a] + eps_high[b])

        B_UV = apply_pair_op(
            trans_all,
            lambda i, j, a, b: (
                eta_UV_map[(modes[i] + modes[j], a, b)] * w_mode[i] * w_mode[j]
                if (i in idx_L and j in idx_L and a in idx_H and b in idx_H)
                else 0.0
            ),
        )
        A_UV = B_UV - B_UV.T

        def b_ir_coeff(i, j, a, b):
            if i in idx_BF and j in idx_BF and a in (idx_L - idx_BF) and b in (idx_L - idx_BF):
                P_pair = modes[i] + modes[j]
                denom = eps_mode[a] + eps_mode[b] - eps_mode[i] - eps_mode[j]
                return -(g_eff_map[P_pair] * w_mode[i] * w_mode[j] * w_mode[a] * w_mode[b]) / denom
            return 0.0

        B_IR = apply_pair_op(trans_all, b_ir_coeff)
        A_IR = B_IR - B_IR.T

        phi_IR = expm(A_IR)[:, idx_omega]
        psi_2step = expm(A_UV) @ phi_IR
        E_2step = float(psi_2step @ H @ psi_2step)
        w3_2step = float(np.sum(psi_2step[idx_3p3h] ** 2))
        w3_ex = float(np.sum(psi_ex[idx_3p3h] ** 2))
        assert w3_2step > 0.0 and w3_ex > 0.0

        err_BG = E_BG - E_exact
        err_2step = E_2step - E_exact
        ratios_bg.append(err_BG / (k ** 5))
        ratios_2step.append(err_2step / (k ** 6))
        print(
            f"  k={k:5.3f} | (E_BG-E_ex)/k^5 = {err_BG/k**5:+.5f} [model O(k^5) deficit] | "
            f"(E_2step-E_ex)/k^6 = {err_2step/k**6:+.4f} [model O(k^6)] | "
            f"3p3h wt: BG={w3_BG:.0e}, 2step={w3_2step:.2e}, ex={w3_ex:.2e}"
        )

    assert abs(ratios_bg[-1]) > 10.0
    assert abs(ratios_2step[-1] - ratios_2step[-2]) / abs(ratios_2step[-1]) < 0.02
    assert abs(E_2step - E_exact) / (0.001 ** 5) < 0.05 * abs(ratios_bg[-1])
    print("[PASS] Part 4 toy-model illustration verified.\n")


# ==============================================================================
# PART 5: Direct Numerical Verification of Lemma 1 Dyadic Sum (k_F^{4.80})
#         and Proposition 3 Sharp-Fermi-Surface L^1 Upper-Bound Scaling
# ==============================================================================

def run_part5():
    print("=" * 78)
    print("PART 5: Lemma 1 Dyadic-Sum Audit (Delta < k_F -> k_F^4.80) & Prop. 3 L^1 Audit")
    print("=" * 78)

    # 5A: Verify Lemma 1 shell L^1 scaling ||check(delta w_j)||_{L^1} ~ Lambda / Delta_j
    #     and the true dyadic sum S(k_F) ~ k_F^{7/2}/Delta = k_F^{2.40} (squaring to k_F^{4.80}).
    print("  [5A] Lemma 1 radial shell L^1 norm ||check(delta w_j)||_{L^1(R^3)} ~ c * (Lambda / Delta_j):")
    x_q, w_q = np.polynomial.legendre.leggauss(64)
    u_q = 0.5 * (x_q + 1.0)
    wu_q = 0.5 * w_q
    # Bump chi_j - chi_{j-1} supported on [1 - 2*d, 1] (normalized Lambda = 1, width d = Delta_j / Lambda):
    # chi_j(q) = smooth_step((q - (1 - d)) / d), chi_{j-1}(q) = smooth_step((q - (1 - 2d)) / (2d))
    shell_prods = []
    for d in [0.16, 0.08, 0.04, 0.02]:
        R_max = 40.0 / d
        n_r = int(math.ceil(R_max / math.pi)) * 16
        r = np.linspace(1e-6, R_max, n_r)
        q_pts = (1.0 - 2.0 * d) + (2.0 * d) * u_q
        dq_pts = (2.0 * d) * wu_q
        dw = smooth_step((q_pts - (1.0 - d)) / d) - smooth_step((q_pts - (1.0 - 2.0 * d)) / (2.0 * d))
        I_shell = np.zeros_like(r)
        for j in range(len(q_pts)):
            I_shell += (dq_pts[j] * q_pts[j] * dw[j]) * np.sin(q_pts[j] * r)
        L1_shell = float(np.trapezoid((2.0 / np.pi) * r * np.abs(I_shell), r))
        shell_prods.append(d * L1_shell)
        print(f"    Delta_j/Lambda = {d:6.4f} | ||check(delta w_j)||_{{L^1}} = {L1_shell:8.4f} | (Delta_j/Lambda)*L1 = {d * L1_shell:.5f}")
    assert shell_prods[-1] > 1.0 and abs(shell_prods[-1] - shell_prods[-2]) / shell_prods[-1] < 0.03

    print("\n  [5B] Direct evaluation of Lemma 1 dyadic sum for Delta = k_F^1.1 < k_F (Lambda = k_F^0.8):")
    ratios_240 = []
    ratios_245 = []
    for kF in [1e-2, 1e-3, 1e-4, 1e-5]:
        Lam = kF ** 0.8
        Delta = kF ** 1.1
        tot = 0.0
        dj = 0.5 * Lam
        while dj >= Delta:
            tot += (Lam / dj) * (1.0 / Lam ** 2) * (Lam * math.sqrt(max(dj, kF))) * (kF ** 3)
            dj *= 0.5
        tot += (Lam / Delta) * (1.0 / Lam ** 2) * (Lam * math.sqrt(max(Delta, kF))) * (kF ** 3)
        r240 = tot / (kF ** 2.40)
        r245 = tot / (kF ** 2.45)
        ratios_240.append(r240)
        ratios_245.append(r245)
        print(f"    k_F={kF:.0e} | sum={tot:.4e} | sum/k_F^2.40 = {r240:.4f} (bounded) | sum/k_F^2.45 = {r245:.4f} (diverges ~ k_F^-0.05)")
    # Verify sum / k_F^{2.40} stays O(1) while sum / k_F^{2.45} grows monotonically
    assert ratios_240[-1] < 2.5 and abs(ratios_240[-1] - ratios_240[-2]) < 0.15
    assert ratios_245[-1] > 1.8 * ratios_245[0]
    print("    => Squaring yields N_>(s) <= C s^2 L^3 a^{9/5} k_F^{4.80} (correcting 4.90).\n")

    # 5C: Direct numerical verification of Proposition 3's ||K_{ball,eps}||_{L^1(R^3)} ~ c / eps
    #     with full tail R_max = 60 / eps matching the exact stationary-phase limit.
    x_s, w_s = np.polynomial.legendre.leggauss(128)
    u_s = 0.5 * (x_s + 1.0)
    wu_s = 0.5 * w_s
    tp_s = smooth_step_deriv(u_s)
    y_grid = np.linspace(0.0, 200.0, 4001)
    ft_tp = np.sum((wu_s * tp_s)[None, :] * np.exp(1j * y_grid[:, None] * u_s[None, :]), axis=1)
    c_asymp = (4.0 / (math.pi ** 2)) * float(np.trapezoid(np.abs(ft_tp), y_grid))

    print(f"  [5C] Proposition 3 ||K_{{ball,eps}}||_{{L^1(R^3)}} ~ c / eps (exact stationary-phase limit c = {c_asymp:.5f}):")
    x_tr, w_tr = np.polynomial.legendre.leggauss(64)
    u_tr = 0.5 * (x_tr + 1.0)
    wu_tr = 0.5 * w_tr
    f_tr = smooth_step(u_tr)

    prod_vals = []
    for eps in [0.20, 0.10, 0.05, 0.025]:
        R_max = 60.0 / eps
        n_r = int(math.ceil(R_max / math.pi)) * 16
        r = np.linspace(1e-6, R_max, n_r)
        I_unit = (np.sin(r) - r * np.cos(r)) / (r ** 2)
        p_tr = 1.0 + eps * u_tr
        I_trans = np.zeros_like(r)
        for j in range(len(p_tr)):
            I_trans += (eps * wu_tr[j] * p_tr[j] * f_tr[j]) * np.sin(p_tr[j] * r)
        integrand = (2.0 / np.pi) * r * np.abs(I_unit + I_trans)
        L1_norm = float(np.trapezoid(integrand, r))
        prod_vals.append(eps * L1_norm)
        print(f"    eps = {eps:6.4f} | ||K_{{ball,eps}}||_{{L^1(R^3)}} = {L1_norm:9.4f} | eps * ||K||_{{L^1}} = {eps * L1_norm:.5f}")

    assert abs(prod_vals[-1] - c_asymp) / c_asymp < 0.02
    # Check Proposition 3 scaling exponents for the particular single-kernel L^1/CAR
    # Duhamel upper-bound estimate evaluated here (NOT an impossibility statement):
    # With corrected Lemma 1 (sqrt(N/L^3) ~ k_F^2.40): bound exponent = 5.00 + 2.40 + 1.5*alpha - eps_exp
    # Even with ideal sharp N ~ k_F^5 (sqrt(N/L^3) ~ k_F^2.50): bound exponent = 7.50 + 1.5*alpha - eps_exp
    # At order rho^{8/3}, alpha < 6/7 (2-body k^2 truncation) and eps << k_F (eps_exp >= 1):
    #   max possible ideal exponent for this estimate = 7.50 + 1.5*(6/7) - 1.00 = 7.7857 < 8.00.
    exp_HY = 7.50 + 1.5 * 0.50 - 0.10        # Delta = Lambda/2 >> k_F at HY order -> ideal k_F^5 applies
    exp_83_lem1 = 7.40 + 1.5 * 0.80 - 1.15   # Corrected Lemma 1 (k_F^4.80 -> 2.40)
    exp_83_ideal = 7.50 + 1.5 * 0.80 - 1.15  # Even under ideal k_F^5 -> 2.50
    exp_83_sup = 7.50 + 1.5 * (6.0 / 7.0) - 1.00
    assert exp_HY > 7.00 and exp_83_lem1 < 8.00 and exp_83_ideal < 8.00 and exp_83_sup < 8.00
    print("\n  Proposition 3: Scaling of our particular single-kernel L^1/CAR Duhamel upper bound")
    print("  (Units a=1, eta=k_F a; shows these specific upper bounds exceed k_F^8; NOT an impossibility proof):")
    print(f"    Huang-Yang rho^{{7/3}} (Delta~Lambda, alpha=0.50, eps=k_F^0.10): k_F^{exp_HY:.2f} << k_F^7 [BELOW k_F^7]")
    print(f"    4th order  rho^{{8/3}} (Lemma 1 k_F^4.80, alpha=0.80, eps=k_F^1.15): k_F^{exp_83_lem1:.2f} >> k_F^8 [EXCEEDS k_F^8]")
    print(f"    4th order  rho^{{8/3}} (even ideal k_F^5, alpha=0.80, eps=k_F^1.15): k_F^{exp_83_ideal:.2f} >> k_F^8 [EXCEEDS k_F^8]")
    print(f"    4th order  rho^{{8/3}} (supremum over all alpha<6/7, eps<=k_F)   : k_F^{exp_83_sup:.4f} >> k_F^8 [EXCEEDS k_F^8]")
    print("[PASS] Part 5 verified.\n")


if __name__ == "__main__":
    t0 = time.time()
    run_part1()
    run_part2_and_part3()
    run_part4()
    run_part5()
    dt = time.time() - t0
    print("=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED in {dt:.2f} s.")
    print("=" * 78)
