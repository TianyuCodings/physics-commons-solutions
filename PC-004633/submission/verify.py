#!/usr/bin/env python3
"""
Independent End-to-End Verification Script for PC-4633 (PC-004633):
High-Precision Recalculation and Correction of the Two-Loop Soft HTL Sector
and Complete N^3LO Cold Dense Perturbative QCD Pressure.

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no numba, no network calls).

Verifies all six pillars of our result:
  1. Exact raw-diagram, ABPS (hep-ph/0205085) 4-gluon vertex equivalence,
     HTL Ward identities / Slavnov-Taylor covariant-gauge invariance (locking
     the relative factor of [I_{4g}^{(H)}]_{11} to 1.000000000000000),
     complete 12-item G21 decomposition audit, and pointwise checks of all
     reduced integrands against direct S^2 4-tensor contractions (~1e-13 - 1e-17).
  2. 11-15 digit evaluation of soft Items 1-4 (analytic [I_{-2}]^UV, adaptive
     1D quad for [I_{ABCD}-I_{-2}]^UV, cusp-split 3D GL for 2*Delta I_A & I_E),
     plus verification of print typos in G21 Eq. (1803) and G23 Eq. (484).
  3. All-cusp-splitting 4D Gauss-Legendre convergence (n=16 and n=24, plus
     consistency with n=32 high-precision table) for soft Items 5-12 and the
     1/(2 eps) pole I_{F,-1}, using our scale-balanced Mobius transformation
     with cubic clustering for the 1D Feynman-parameter vertex integrals:
       - Resolves the 2.7 sigma tension on I_{F,-1} (matches pi^2/4 - pi^4/48).
       - Corrects the +3.45 sigma bias in (1/12) Delta I_F^{(2)} (+0.305679 vs +0.285(6)).
       - Corrects the +175 sigma error in [I_{4g}^{(H)}]_{11} (-0.318761 vs -0.669(2))
         and verifies the non-zero delta Gamma^{000} contribution (-0.048580).
  4. Independent RAW 8D Cartesian Monte Carlo check of [I_{4g}^{(H)}]_{11} and
     [I_{3g}^{(0,0)}]_{111} (ZERO Ward identities, ZERO radial formulas, FULL
     Feynman-gauge propagators D(K), D(P), direct S^2 vertex integration).
  5. 14-digit independent verification of the mixed sector (2307.08734),
     exact O(eps^0, eps^1, eps^2) <Tr[Pi^2]>_d check, exact UV-IR 1/(2 eps) pole
     cancellation against 2612.26762 Eq. (415) for all 3 color factors (CA, CF, Nf),
     and exact derivation of 2612.26762 Eq. (450) (m_E^4(eps) conversion) to 1e-15.
  6. Exact reproduction of 2307.08734 and 2612.26762 Table II (both equal-mu P_0
     and unequal-mu P_2, P_3 log terms) under old G21 inputs, and complete updated
     N^3LO cold dense QCD pressure assembly with conservative uncertainty bounds.
"""

import math
import os
import time
import multiprocessing as mp
import numpy as np
from scipy.integrate import quad
from scipy.special import roots_legendre, gamma, zeta

PI = math.pi
ZETA3 = float(zeta(3))


# =============================================================================
# Core HTL Functions, Clausen Cl_2, Radial Integrals, and Direct S^2 Vertices
# =============================================================================
def pi_TL_from_cosPhi(cPhi):
    """Cancellation-free 3D HTL self-energy components (Pi_T, Pi_L) from cos(Phi)."""
    ac = np.abs(cPhi)
    s2 = np.maximum(1.0 - ac * ac, 0.0)
    s = np.sqrt(s2)
    phi = np.arccos(np.clip(ac, 0.0, 1.0))
    small_s = s < 1e-3
    small_c = ac < 1e-3
    s_safe = np.where(small_s, 1.0, s)
    s2_safe = np.where(small_s, 1.0, s2)
    Pi_L_gen = (1.0 - phi * ac / s_safe) / s2_safe
    p2 = phi * phi
    Pi_L_ser = (1.0 / 3.0) + p2 * ((2.0 / 15.0) + p2 * ((2.0 / 63.0) + p2 * (4.0 / 675.0)))
    Pi_L = np.where(small_s, Pi_L_ser, Pi_L_gen)
    delta = np.arcsin(np.clip(ac, 0.0, 1.0))
    Pi_T_small_c = 0.5 * ac * ((0.5 * PI - delta) / s_safe - ac) / s2_safe
    Pi_T = np.where(small_c, Pi_T_small_c, 0.5 * (1.0 - Pi_L))
    return Pi_T, Pi_L


def pi_TL_scalar(cPhi):
    ac = abs(float(cPhi))
    s2 = max(1.0 - ac * ac, 0.0)
    s = math.sqrt(s2)
    phi = math.acos(min(max(ac, 0.0), 1.0))
    if s < 1e-3:
        p2 = phi * phi
        Pi_L = (1.0 / 3.0) + p2 * ((2.0 / 15.0) + p2 * ((2.0 / 63.0) + p2 * (4.0 / 675.0)))
    else:
        Pi_L = (1.0 - phi * ac / s) / s2
    if ac < 1e-3:
        delta = math.asin(min(max(ac, 0.0), 1.0))
        Pi_T = 0.5 * ac * ((0.5 * PI - delta) / s - ac) / s2
    else:
        Pi_T = 0.5 * (1.0 - Pi_L)
    return Pi_T, Pi_L


def build_Pi_4x4(Y, Y2, PiT, PiL):
    """Build 4x4 Euclidean HTL self-energy tensor Pi^{mu nu}(Y)."""
    Y = np.asarray(Y, dtype=float)
    Y2 = np.asarray(Y2, dtype=float)
    PiT = np.asarray(PiT, dtype=float)
    PiL = np.asarray(PiL, dtype=float)
    y = Y[..., 1:]
    y2 = np.sum(y * y, axis=-1)
    ym = np.sqrt(np.maximum(y2, 1e-300))
    yh = np.where((y2 < 1e-28)[..., None], np.array([1.0, 0.0, 0.0]), y / ym[..., None])
    shape = Y.shape[:-1]
    Pi = np.zeros(shape + (4, 4))
    Y0 = Y[..., 0]
    Pi[..., 0, 0] = (y2 / Y2) * PiL
    pi0i = -(Y0 / Y2)[..., None] * y * PiL[..., None]
    Pi[..., 0, 1:] = pi0i
    Pi[..., 1:, 0] = pi0i
    c_yy = PiT - (Y0 * Y0 / Y2) * PiL
    for i in range(3):
        Pi[..., i + 1, i + 1] = PiT
    yhyh = yh[..., :, None] * yh[..., None, :]
    Pi[..., 1:, 1:] -= c_yy[..., None, None] * yhyh
    return Pi


def J1_vec(a, b, c):
    """Exact radial integral int_0^inf ds s^2 / ((s+a)(s+b)(s+c))? No:
    int_0^inf ds s / ((s+a)(s+b)(s+c)) with cancellation-free degenerate limits."""
    arr = np.sort(np.stack([a, b, c], axis=0), axis=0)
    x0, x1, x2 = arr[0], arr[1], arr[2]
    s = x2
    u = x0 / s
    v = x1 / s

    def h_fn(w):
        e = 1.0 - w
        near1 = e < 1e-3
        e_safe = np.where(near1, 0.5, e)
        w_safe = np.where(near1, 0.5, w)
        val_gen = -w_safe * np.log(w_safe) / e_safe
        val_ser = 1.0 - e * (0.5 + e * (1.0 / 6.0 + e * (1.0 / 12.0 + e * (1.0 / 20.0 + e / 30.0))))
        return np.where(near1, val_ser, val_gen)

    both_near1 = (1.0 - u) < 1e-3
    close_uv = (v - u) < 1e-4 * np.maximum(v, 1e-30)
    duv_safe = np.where(close_uv, 1.0, v - u)
    F_gen = (h_fn(v) - h_fn(u)) / duv_safe
    eu, ev = 1.0 - u, 1.0 - v
    F_near1 = (0.5 + (eu + ev) / 6.0 + (eu * eu + eu * ev + ev * ev) / 12.0
               + (eu**3 + eu * eu * ev + eu * ev * ev + ev**3) / 20.0
               + (eu**4 + eu**3 * ev + eu * eu * ev * ev + eu * ev**3 + ev**4) / 30.0)
    m = 0.5 * (u + v)
    dm = 0.5 * (v - u)
    gp = dm / math.sqrt(3.0)
    w1 = np.maximum(m - gp, 1e-300)
    w2 = np.maximum(m + gp, 1e-300)
    om1 = np.where(both_near1, 0.5, 1.0 - w1)
    om2 = np.where(both_near1, 0.5, 1.0 - w2)
    F_close = 0.5 * (-(np.log(w1) + om1) / (om1 * om1) - (np.log(w2) + om2) / (om2 * om2))
    F = np.where(both_near1, F_near1, np.where(close_uv, F_close, F_gen))
    return F / s


def J0_2_vec(a, b):
    """Radial integral int_0^inf ds / ((s+a)(s+b)) = (ln a - ln b)/(a - b)."""
    m = np.maximum(a, b)
    n = np.maximum(np.minimum(a, b), 1e-300)
    d = m - n
    r = d / np.maximum(m, 1e-300)
    close = r < 1e-4
    d_safe = np.where(close, 1.0, d)
    val_gen = (np.log(m) - np.log(n)) / d_safe
    val_ser = (1.0 + r * (0.5 + r * (1.0 / 3.0 + r * (0.25 + r * (0.2 + r / 6.0))))) / np.maximum(m, 1e-300)
    return np.where(close, val_ser, val_gen)


def J0_3_vec(a, b, c):
    return J1_vec(1.0 / a, 1.0 / b, 1.0 / c) / (a * b * c)


def L3_vec(a, b, c):
    """Finite-part radial integral appearing in Item 11 and Item 12."""
    m = np.maximum(b, c)
    n = np.maximum(np.minimum(b, c), 1e-300)
    d = m - n
    r = d / np.maximum(m, 1e-300)
    close = r < 1e-4
    d_safe = np.where(close, 1.0, d)
    phi_gen = np.log(m) + (n / d_safe) * (np.log(m) - np.log(n))
    phi_ser = np.log(m) + 1.0 - r * (0.5 + r * (1.0 / 6.0 + r * (1.0 / 12.0 + r * (1.0 / 20.0 + r / 30.0))))
    phi_bc = np.where(close, phi_ser, phi_gen)
    return phi_bc + a * J1_vec(a, b, c)


def _precompute_cl2():
    ks = np.arange(1, 28)
    z2k = np.array([zeta(2 * k) for k in ks])
    c_s = 2.0 * z2k / (2.0 * ks * (2.0 * ks + 1.0) * ((2.0 * PI) ** (2 * ks)))
    c_p = 2.0 * z2k * ((1.0 / (PI ** (2 * ks))) - (1.0 / ((2.0 * PI) ** (2 * ks)))) / (2.0 * ks * (2.0 * ks + 1.0))
    return c_s, c_p


_CL2_SMALL, _CL2_PI = _precompute_cl2()


def cl2_vec(theta):
    """Machine-precision Clausen function Cl_2(theta) on [-pi, pi]."""
    sgn = np.where(theta >= 0, 1.0, -1.0)
    t = np.abs(theta)
    use_pi = t > 0.5 * PI
    t_s = np.where(use_pi, 0.0, t)
    t2 = t_s * t_s
    p_s = np.zeros_like(t_s)
    for c in reversed(_CL2_SMALL):
        p_s = p_s * t2 + c
    t_safe = np.where(t_s > 0, t_s, 1.0)
    val_s = np.where(t_s > 0, t_s * (1.0 - np.log(t_safe) + t2 * p_s), 0.0)
    a = np.where(use_pi, np.maximum(PI - t, 0.0), 0.0)
    a2 = a * a
    p_p = np.zeros_like(a)
    for c in reversed(_CL2_PI):
        p_p = p_p * a2 + c
    val_p = a * (math.log(2.0) - a2 * p_p)
    return sgn * np.where(use_pi, val_p, val_s)


def cl2_scalar(theta):
    return float(cl2_vec(np.array([theta]))[0])


# =============================================================================
# Direct S^2 HTL Vertices (for Pillar 1 Audit & Pillar 4 Raw 8D MC)
# =============================================================================
def _build_s2_grid(n_th, n_ph):
    cth, wth = roots_legendre(n_th)
    sth = np.sqrt(1.0 - cth * cth)
    ph = 2.0 * PI * (np.arange(n_ph) + 0.5) / n_ph
    wph = 2.0 * PI / n_ph
    vx = sth[:, None] * np.cos(ph)[None, :]
    vy = sth[:, None] * np.sin(ph)[None, :]
    vz = np.broadcast_to(cth[:, None], vx.shape)
    wt = np.broadcast_to((wth[:, None] * wph) / (4.0 * PI), vx.shape)
    V = np.stack([np.full(vx.shape, -1j, dtype=complex), vx, vy, vz], axis=-1).reshape(-1, 4)
    return V, wt.reshape(-1)


def direct_S2_dG3(K, P, n_th=64, n_ph=64):
    """Direct S^2 angular average for HTL 3-gluon vertex delta Gamma_3^{m n r}(K, P, -K-P)."""
    V, WT = _build_s2_grid(n_th, n_ph)
    KV = V @ K
    PV = V @ P
    RV = -(KV + PV)
    fac = (1j * (P[0] / PV - K[0] / KV) / (KV + PV)) * WT
    # Check symmetry: Eq. (2923) of 2103.07427: i < V^m V^n V^r (K0/(K.V) - P0/(P.V)) / (R.V) >
    # Note R = -K-P, so (P0/PV - K0/KV)/RV = (K0/KV - P0/PV)/(KV+PV) -> wait: check sign via Ward id!
    G = np.einsum('a,am,an,ar->mnr', fac, V, V, V)
    return G.real


def direct_S2_dG4(K, P, n_th=64, n_ph=64):
    """Direct S^2 angular average for HTL 4-gluon vertex delta Gamma_4^{m n r s}(K, P, -K, -P),
    2103.07427 Eq. (2924)."""
    V, WT = _build_s2_grid(n_th, n_ph)
    KV = V @ K
    PV = V @ P
    fac = (2.0 / ((KV + PV) * (KV - PV))) * (1j * P[0] / PV - 1j * K[0] / KV) * WT
    G = np.einsum('a,am,an,ar,as->mnrs', fac, V, V, V, V)
    return G.real


def direct_S2_dG4_ABPS(K, P, n_th=64, n_ph=64):
    """Andersen-Braaten-Petitgirard-Strickland (hep-ph/0205085) Eqs. (2505)+(2561):
    delta Gamma_4^{m n r s}(K, P, -K, -P) = -m_D^2 T_4^{m n r s}(K, -K, P, -P)
    converted to Euclidean V = (-i, v_hat) with P_0 = i p_0^M."""
    V, WT = _build_s2_grid(n_th, n_ph)
    # In ABPS Eq. (2561), with P_1 = K, P_2 = P, P_3 = -K, P_4 = -P (Euclidean):
    # -T_4(K, P, -K, -P) = 2 < V^m V^n V^r V^s [ (i P_0 / (P.V) - i K_0 / (K.V)) / ((K+P).V * (K-P).V) ] >
    # Written via the uncombined 2-term sum in ABPS Eq. (2505) for T_4(p, s, q, r):
    # T_4(K, -K, P, -P) = -< V^m V^n V^r V^s ( (i K_0 / KV + i P_0 / PV) / ((KV+PV)*(-KV+PV))
    #                                         + (i K_0 / KV - i P_0 / PV) / ((KV-PV)*(-KV-PV)) ) > ...
    # Use the explicit 4-permutation cyclic definition of ABPS Eq. (2505) directly:
    # T_4(p1, p2, p3, p4) = < V^4 / (p1+p2).V * [ (i p1_0 / p1.V - i p2_0 / p2.V)/... ] >
    # For (p, q, -p, -q) in ABPS Eq. (2561):
    #   T^{m n r s}(K, P, -K, -P) = - < V^m V^n V^r V^s [ (1/(K+P).V + 1/(K-P).V) * (i P0/PV - i K0/KV) / (K.V)? ] >
    # Direct identity from ABPS Eq. (2561):
    #   (1/((K+P).V)) * (1/(K.V) * (-i K0) + 1/(P.V) * (i P0)) / (K-P).V  +  (P -> -P)
    KV = V @ K
    PV = V @ P
    t1 = (1.0 / (KV + PV)) * (1j * P[0] / PV - 1j * K[0] / KV) / (KV - PV)
    t2 = (1.0 / (KV - PV)) * (1j * (-P[0]) / (-PV) - 1j * K[0] / KV) / (KV + PV)
    fac = (t1 + t2) * WT
    return np.einsum('a,am,an,ar,as->mnrs', fac, V, V, V, V).real


def Gamma0_3(A, B, C):
    G = np.zeros((4, 4, 4))
    for m in range(4):
        G[m, m, :] += (A - B)
        G[:, m, m] += (B - C)
        G[m, :, m] += (C - A)
    return G


def Gamma0_4():
    G = np.zeros((4, 4, 4, 4))
    for m in range(4):
        for n in range(4):
            for r in range(4):
                for s in range(4):
                    G[m, n, r, s] = 2 * (m == r) * (n == s) - (m == s) * (n == r) - (m == n) * (r == s)
    return G


def get_props(Y, xi=1.0):
    Y2 = float(np.dot(Y, Y))
    pT, pL = pi_TL_scalar(Y[0] / math.sqrt(Y2))
    Pi = build_Pi_4x4(Y, Y2, pT, pL)
    yv = Y[1:]
    yh = yv / np.linalg.norm(yv)
    PT = np.zeros((4, 4))
    PT[1:, 1:] = np.eye(3) - np.outer(yh, yh)
    PL = np.eye(4) - np.outer(Y, Y) / Y2 - PT
    D0 = np.eye(4) / Y2
    D = PT / (Y2 + pT) + PL / (Y2 + pL) + xi * np.outer(Y, Y) / (Y2 * Y2)
    D1_bare = -Pi / (Y2 * Y2)
    D1 = D - D0
    D2 = D1 - D1_bare
    return D, D0, D1_bare, D1, D2, Pi


# =============================================================================
# Fast Analytic / Scale-Balanced Mobius Vertex Evaluators (Items 5-12 & I_{F,-1})
# =============================================================================
def int_inv_T2_vec(V1, V2):
    n1 = np.sqrt(np.sum(V1 * V1, axis=-1))
    n2 = np.sqrt(np.sum(V2 * V2, axis=-1))
    c = np.clip(np.sum(V1 * V2, axis=-1) / (n1 * n2), -1.0 + 1e-15, 1.0)
    phi = np.arccos(c)
    s = np.sin(phi)
    small = phi < 1e-4
    s_safe = np.where(small, 1.0, s)
    p2 = phi * phi
    ratio = np.where(small, 1.0 + p2 * (1.0 / 6.0 + p2 * (7.0 / 360.0 + p2 * 31.0 / 15120.0)), phi / s_safe)
    return 0.5 * ratio / (n1 * n2)


def dG000_exact_vec(K, P):
    """Exact closed-form evaluation of delta Gamma^{000}(K, P, -K-P)."""
    KP = K + P
    K0, P0, KP0 = K[..., 0], P[..., 0], KP[..., 0]
    sPKP = np.where(P0 * KP0 < 0, -1.0, 1.0)
    sKKP = np.where(K0 * KP0 < 0, -1.0, 1.0)
    return 2.0 * (P0 * sPKP * int_inv_T2_vec(P, sPKP[..., None] * KP)
                  - K0 * sKKP * int_inv_T2_vec(K, sKKP[..., None] * KP))


def u2_int_4g(V1, V2):
    a = np.sqrt(np.sum(V1 * V1, axis=-1))
    b = np.sqrt(np.sum(V2 * V2, axis=-1))
    c = np.clip(np.sum(V1 * V2, axis=-1) / (a * b), -1.0 + 1e-15, 1.0)
    phi = np.arccos(c)
    s = np.sin(phi)
    small = phi < 1e-3
    s_safe = np.where(small, 1.0, s)
    s3_safe = s_safe ** 3
    p2 = phi * phi
    I1 = np.where(small, (1.0 / 6.0) + p2 * ((1.0 / 15.0) + p2 * (1.0 / 63.0)), (s_safe - phi * c) / (2.0 * s3_safe))
    I2 = np.where(small, (1.0 / 3.0) + p2 * ((1.0 / 30.0) - p2 * (1.0 / 2520.0)), (phi - s_safe * c) / (2.0 * s3_safe))
    return 0.5 * (V1[..., 0] * I2 / (a**3 * b) + V2[..., 0] * I1 / (a**2 * b**2))


def dG0000_vec(K, P, nu=32):
    """Scale-balanced Mobius + cubic-clustered 1D GL evaluation of delta Gamma^{0000}(K, P, -K, -P)."""
    ug, wg = roots_legendre(nu)
    u1 = ug ** 3
    w1 = 3.0 * (ug ** 2) * wg
    KpP = K + P
    KmP = K - P
    s_pm = np.where(KpP[..., 0] * KmP[..., 0] < 0, -1.0, 1.0)
    n_p = np.sqrt(np.sum(KpP * KpP, axis=-1))
    n_m = np.sqrt(np.sum(KmP * KmP, axis=-1))
    Ah = KpP / n_p[..., None]
    Bh = KmP / n_m[..., None]
    U = (1.0 + u1)[:, None] * Ah[..., None, :] + (1.0 - u1)[:, None] * (s_pm[..., None] * Bh)[..., None, :]
    K_b = K[..., None, :]
    P_b = P[..., None, :]
    U0, P0, K0 = U[..., 0], P_b[..., 0], K_b[..., 0]
    sPU = np.where(P0 * U0 < 0, -1.0, 1.0)
    sKU = np.where(K0 * U0 < 0, -1.0, 1.0)
    termP = sPU * P0 * u2_int_4g(U, sPU[..., None] * P_b)
    termK = sKU * K0 * u2_int_4g(U, sKU[..., None] * K_b)
    return 16.0 * (s_pm / (n_p * n_m)) * np.sum((termP - termK) * w1, axis=-1)


def f_coeffs_d3_and_eps(S, need_eps=True):
    """Appendix C of 2103.07427: O(eps^0) and O(eps^1) form factors for delta Gamma_3."""
    S0 = S[..., 0]
    s2 = np.sum(S[..., 1:]**2, axis=-1)
    s = np.sqrt(np.maximum(s2, 1e-300))
    S2 = S0 * S0 + s2
    Sm = np.sqrt(S2)
    aS0 = np.abs(S0)
    small = s < 0.08 * aS0
    s_safe = np.where(small, 1.0, s)
    s2_safe = s_safe * s_safe
    s4_safe = s2_safe * s2_safe
    s6_safe = s4_safe * s2_safe
    sgn0 = np.where(S0 >= 0, 1.0, -1.0)
    phi = sgn0 * np.arctan2(s_safe, aS0)
    iL = -phi / s_safe
    S0iL = S0 * iL
    a = 1.0 + S0iL

    c0_gen = 1.0 / S2
    f0_0_gen = (S0 / S2 + iL) / s2_safe
    f00_0_gen = -a / s2_safe
    f12_0_gen = (2.0 + S0 * S0 / S2 + 3.0 * S0iL) / s4_safe
    f000_0_gen = 0.5 * (3.0 * S0 + (S2 + 2.0 * S0 * S0) * iL) / s4_safe
    f123_0_gen = -0.5 * (2.0 * (S0**3) + 13.0 * S0 * S2 + 3.0 * (S2 * S2 + 4.0 * S0 * S0 * S2) * iL) / (S2 * s6_safe)

    if need_eps:
        ib = (math.log(2.0) - 1.0 + np.log(s_safe / Sm)) * iL - cl2_vec(2.0 * phi) / (2.0 * s_safe)
        c1_gen = -2.0 * a / S2
        f0_1_gen = -2.0 * (S0 * a / S2 - ib) / s2_safe
        f00_1_gen = -2.0 * S0 * ib / s2_safe
        f12_1_gen = -2.0 * (S0 * S0 * a / S2 - 3.0 * S0 * ib) / s4_safe
        f000_1_gen = (1.5 * S0 - S0 * a + (S2 + 2.0 * S0 * S0) * (0.5 * iL + ib)) / s4_safe
        f123_1_gen = -(7.5 * S0 * S2 - S0 * (6.0 * S2 + 2.0 * S0 * S0) * a
                       + 3.0 * (S2 * S2 + 4.0 * S0 * S0 * S2) * (0.5 * iL + ib)) / (S2 * s6_safe)

    if np.any(small):
        S0_s = np.where(small, S0, 1.0)
        r2 = np.where(small, s2 / (S0_s * S0_s), 0.0)
        inv1 = 1.0 / S0_s
        inv2 = inv1 * inv1
        inv3 = inv2 * inv1
        inv4 = inv2 * inv2
        inv5 = inv4 * inv1
        Nmax = 10
        M0 = np.array([1.0 / (2 * n + 1) for n in range(Nmax + 4)])
        H = np.zeros(Nmax + 4)
        for n in range(1, Nmax + 4):
            H[n] = H[n - 1] + 1.0 / (2 * n + 1)
        M1 = 2.0 * M0 * H
        c0_s = np.zeros_like(r2)
        f0_0_s = np.zeros_like(r2)
        f00_0_s = np.zeros_like(r2)
        f12_0_s = np.zeros_like(r2)
        f000_0_s = np.zeros_like(r2)
        f123_0_s = np.zeros_like(r2)
        if need_eps:
            c1_s = np.zeros_like(r2)
            f0_1_s = np.zeros_like(r2)
            f00_1_s = np.zeros_like(r2)
            f12_1_s = np.zeros_like(r2)
            f000_1_s = np.zeros_like(r2)
            f123_1_s = np.zeros_like(r2)
        rk = np.ones_like(r2)
        for k in range(Nmax):
            sg = 1.0 if (k % 2 == 0) else -1.0
            d0 = M0[k] - M0[k + 1]
            e0 = M0[k + 1] - M0[k + 2]
            g0 = M0[k + 2] - M0[k + 3]
            c0_s += sg * (2 * k + 1) * M0[k] * rk
            f0_0_s += -sg * (2 * k + 2) * M0[k + 1] * rk
            f00_0_s += -sg * (2 * k + 1) * (0.5 * d0) * rk
            f12_0_s += sg * (2 * k + 3) * (M0[k + 2] - 0.5 * e0) * rk
            f000_0_s += -sg * (2 * k + 2) * (0.5 * e0) * rk
            f123_0_s += sg * (2 * k + 4) * (M0[k + 3] - 1.5 * g0) * rk
            if need_eps:
                d1 = M1[k] - M1[k + 1]
                e1 = M1[k + 1] - M1[k + 2]
                g1 = M1[k + 2] - M1[k + 3]
                c1_s += sg * (2 * k + 1) * M1[k] * rk
                f0_1_s += -sg * (2 * k + 2) * M1[k + 1] * rk
                f00_1_s += -sg * (2 * k + 1) * (0.5 * (d0 + d1)) * rk
                f12_1_s += sg * (2 * k + 3) * (M1[k + 2] - 0.5 * (e0 + e1)) * rk
                f000_1_s += -sg * (2 * k + 2) * (0.5 * (e0 + e1)) * rk
                f123_1_s += sg * (2 * k + 4) * (M1[k + 3] - 1.5 * (g0 + g1)) * rk
            rk = rk * r2
        c0_gen = np.where(small, inv2 * c0_s, c0_gen)
        f0_0_gen = np.where(small, inv3 * f0_0_s, f0_0_gen)
        f00_0_gen = np.where(small, inv2 * f00_0_s, f00_0_gen)
        f12_0_gen = np.where(small, inv4 * f12_0_s, f12_0_gen)
        f000_0_gen = np.where(small, inv3 * f000_0_s, f000_0_gen)
        f123_0_gen = np.where(small, inv5 * f123_0_s, f123_0_gen)
        if need_eps:
            c1_gen = np.where(small, inv2 * c1_s, c1_gen)
            f0_1_gen = np.where(small, inv3 * f0_1_s, f0_1_gen)
            f00_1_gen = np.where(small, inv2 * f00_1_s, f00_1_gen)
            f12_1_gen = np.where(small, inv4 * f12_1_s, f12_1_gen)
            f000_1_gen = np.where(small, inv3 * f000_1_s, f000_1_gen)
            f123_1_gen = np.where(small, inv5 * f123_1_s, f123_1_gen)
    if need_eps:
        return (c0_gen, c1_gen, f0_0_gen, f0_1_gen, f00_0_gen, f00_1_gen,
                f12_0_gen, f12_1_gen, f000_0_gen, f000_1_gen, f123_0_gen, f123_1_gen)
    return (c0_gen, f0_0_gen, f00_0_gen, f12_0_gen, f000_0_gen, f123_0_gen)


def dG3_tensor(K, P, nu=32, need_eps=False):
    """Scale-balanced Mobius + cubic-clustered 1D GL evaluation of delta Gamma_3^{m n r}."""
    ug, wg = roots_legendre(nu)
    u = ug ** 3
    w = 3.0 * (ug ** 2) * wg
    KP = K + P
    K0, P0, KP0 = K[..., 0], P[..., 0], KP[..., 0]
    sPKP = np.where(P0 * KP0 < 0, -1.0, 1.0)
    sKKP = np.where(K0 * KP0 < 0, -1.0, 1.0)
    Km = np.sqrt(np.sum(K * K, axis=-1))
    Pm = np.sqrt(np.sum(P * P, axis=-1))
    KPm = np.sqrt(np.sum(KP * KP, axis=-1))
    Kh = K / Km[..., None]
    Ph = P / Pm[..., None]
    KPh = KP / KPm[..., None]
    T = (1.0 + u)[:, None] * Ph[..., None, :] + (1.0 - u)[:, None] * (sPKP[..., None] * KPh)[..., None, :]
    S = (1.0 + u)[:, None] * Kh[..., None, :] + (1.0 - u)[:, None] * (sKKP[..., None] * KPh)[..., None, :]
    wT = 2.0 * (P0 * sPKP / (Pm * KPm))[..., None] * w
    wS = -2.0 * (K0 * sKKP / (Km * KPm))[..., None] * w
    t = T[..., 1:]
    s = S[..., 1:]
    shape = K.shape[:-1]

    def assemble(cT, cS, f0T, f0S, f00T, f00S, f12T, f12S, f000T, f000S, f123T, f123S):
        G = np.zeros(shape + (4, 4, 4))
        G[..., 0, 0, 0] = np.sum(wT * cT + wS * cS, axis=-1)
        gi00 = -np.sum((wT * f0T)[..., None] * t + (wS * f0S)[..., None] * s, axis=-2)
        G[..., 1:, 0, 0] = gi00
        G[..., 0, 1:, 0] = gi00
        G[..., 0, 0, 1:] = gi00
        c00 = np.sum(wT * f00T + wS * f00S, axis=-1)
        gij0 = (np.einsum('...u,...ui,...uj->...ij', wT * f12T, t, t)
                + np.einsum('...u,...ui,...uj->...ij', wS * f12S, s, s))
        for i in range(3):
            gij0[..., i, i] += c00
        G[..., 1:, 1:, 0] = gij0
        G[..., 1:, 0, 1:] = gij0
        G[..., 0, 1:, 1:] = gij0
        v000 = np.sum((wT * f000T)[..., None] * t + (wS * f000S)[..., None] * s, axis=-2)
        gijk = (np.einsum('...u,...ui,...uj,...uk->...ijk', wT * f123T, t, t, t)
                + np.einsum('...u,...ui,...uj,...uk->...ijk', wS * f123S, s, s, s))
        for i in range(3):
            for j in range(3):
                gijk[..., i, i, j] += v000[..., j]
                gijk[..., i, j, i] += v000[..., j]
                gijk[..., j, i, i] += v000[..., j]
        G[..., 1:, 1:, 1:] = gijk
        return G, c00, v000

    if not need_eps:
        c0T, f0T, f00T, f12T, f000T, f123T = f_coeffs_d3_and_eps(T, False)
        c0S, f0S, f00S, f12S, f000S, f123S = f_coeffs_d3_and_eps(S, False)
        G0, _, _ = assemble(c0T, c0S, f0T, f0S, f00T, f00S, f12T, f12S, f000T, f000S, f123T, f123S)
        return G0
    c0T, c1T, f0_0T, f0_1T, f00_0T, f00_1T, f12_0T, f12_1T, f000_0T, f000_1T, f123_0T, f123_1T = f_coeffs_d3_and_eps(T, True)
    c0S, c1S, f0_0S, f0_1S, f00_0S, f00_1S, f12_0S, f12_1S, f000_0S, f000_1S, f123_0S, f123_1S = f_coeffs_d3_and_eps(S, True)
    G0, c00_0, v000_0 = assemble(c0T, c0S, f0_0T, f0_0S, f00_0T, f00_0S, f12_0T, f12_0S, f000_0T, f000_0S, f123_0T, f123_0S)
    G1, _, _ = assemble(c1T, c1S, f0_1T, f0_1S, f00_1T, f00_1S, f12_1T, f12_1S, f000_1T, f000_1S, f123_1T, f123_1S)
    return G0, G1, c00_0, v000_0


# =============================================================================
# All 9 Four-Dimensional Soft Integrands (Items 5-12 and I_{F,-1})
# =============================================================================
def eval_DIF2_one(K, P, R):
    """Manifestly K <-> P symmetric, positive-definite integrand for (1/12) Delta I_F^{(2)}."""
    K2 = np.sum(K * K, axis=-1)
    P2 = np.sum(P * P, axis=-1)
    R2 = np.sum(R * R, axis=-1)
    PiT_K, PiL_K = pi_TL_from_cosPhi(K[..., 0] / np.sqrt(K2))
    PiT_P, PiL_P = pi_TL_from_cosPhi(P[..., 0] / np.sqrt(P2))
    _, PiL_R = pi_TL_from_cosPhi(R[..., 0] / np.sqrt(R2))
    PiK = build_Pi_4x4(K, K2, PiT_K, PiL_K)
    PiP = build_Pi_4x4(P, P2, PiT_P, PiL_P)

    def projs(Y):
        y = Y[..., 1:]
        y2 = np.sum(y * y, axis=-1)
        ym = np.sqrt(np.maximum(y2, 1e-300))
        yh = np.where((y2 < 1e-28)[..., None], np.array([1.0, 0.0, 0.0]), y / ym[..., None])
        sh = Y.shape[:-1]
        yhyh = yh[..., :, None] * yh[..., None, :]
        PT = np.zeros(sh + (4, 4))
        PL = np.zeros(sh + (4, 4))
        PL[..., 0, 0] = 1.0
        for i in range(3):
            PT[..., i + 1, i + 1] = 1.0
        PT[..., 1:, 1:] -= yhyh
        PL[..., 1:, 1:] = yhyh
        return PT, PL

    PTK, PLK = projs(K)
    PTP, PLP = projs(P)
    D = PiK - PiP
    AT, AL = np.matmul(PTK, D), np.matmul(PLK, D)
    BT, BL = np.matmul(PTP, D), np.matmul(PLP, D)
    CTT = np.sum(AT * np.swapaxes(BT, -1, -2), axis=(-2, -1))
    CTL = np.sum(AT * np.swapaxes(BL, -1, -2), axis=(-2, -1))
    CLT = np.sum(AL * np.swapaxes(BT, -1, -2), axis=(-2, -1))
    CLL = np.sum(AL * np.swapaxes(BL, -1, -2), axis=(-2, -1))
    aT, aL = PiT_K / K2, PiL_K / K2
    bT, bL = PiT_P / P2, PiL_P / P2
    cL = PiL_R / R2
    return 0.25 * (PiL_R / (K2 * P2 * (R2**3))) * (
        CTT * J1_vec(aT, bT, cL) + CTL * J1_vec(aT, bL, cL)
        + CLT * J1_vec(aL, bT, cL) + CLL * J1_vec(aL, bL, cL))


def eval_DIF3_one(K, P, R):
    K2 = np.sum(K * K, axis=-1)
    P2 = np.sum(P * P, axis=-1)
    R2 = np.sum(R * R, axis=-1)
    _, PiL_K = pi_TL_from_cosPhi(K[..., 0] / np.sqrt(K2))
    _, PiL_P = pi_TL_from_cosPhi(P[..., 0] / np.sqrt(P2))
    PiT_R, PiL_R = pi_TL_from_cosPhi(R[..., 0] / np.sqrt(R2))
    PiR = build_Pi_4x4(R, R2, PiT_R, PiL_R)
    y = R[..., 1:]
    y2 = np.sum(y * y, axis=-1)
    ym = np.sqrt(np.maximum(y2, 1e-300))
    yh = np.where((y2 < 1e-28)[..., None], np.array([1.0, 0.0, 0.0]), y / ym[..., None])
    v = np.einsum('...mn,...n->...m', PiR, K)
    vs = v[..., 1:]
    v_yh = np.sum(vs * yh, axis=-1)
    v_PL_v = v[..., 0]**2 + v_yh**2
    v_PT_v = np.sum(vs * vs, axis=-1) - v_yh**2
    aL, bL, cT, cL = PiL_K / K2, PiL_P / P2, PiT_R / R2, PiL_R / R2
    return 0.25 * (PiL_K * PiL_P / ((K2**3) * (P2**3) * R2)) * (
        v_PT_v * J0_3_vec(aL, bL, cT) + v_PL_v * J0_3_vec(aL, bL, cL))


def eval_I3g00_111(K, P, R):
    K2 = np.sum(K * K, axis=-1)
    P2 = np.sum(P * P, axis=-1)
    R2 = np.sum(R * R, axis=-1)
    PiT_K, PiL_K = pi_TL_from_cosPhi(K[..., 0] / np.sqrt(K2))
    PiT_P, PiL_P = pi_TL_from_cosPhi(P[..., 0] / np.sqrt(P2))
    PiT_R, PiL_R = pi_TL_from_cosPhi(R[..., 0] / np.sqrt(R2))

    def p4(Y, Y2):
        y = Y[..., 1:]
        y2 = np.sum(y * y, axis=-1)
        ym = np.sqrt(np.maximum(y2, 1e-300))
        yh = np.where((y2 < 1e-28)[..., None], np.array([1.0, 0.0, 0.0]), y / ym[..., None])
        sh = Y.shape[:-1]
        PT = np.zeros(sh + (4, 4))
        for i in range(3):
            PT[..., i + 1, i + 1] = 1.0
        PT[..., 1:, 1:] -= yh[..., :, None] * yh[..., None, :]
        PL = -Y[..., :, None] * Y[..., None, :] / Y2[..., None, None] - PT
        for m in range(4):
            PL[..., m, m] += 1.0
        return PT, PL

    PK, PP, PR = p4(K, K2), p4(P, P2), p4(R, R2)
    aK, aP, aR = [PiT_K / K2, PiL_K / K2], [PiT_P / P2, PiL_P / P2], [PiT_R / R2, PiL_R / R2]
    pK, pP, pR = [PiT_K, PiL_K], [PiT_P, PiL_P], [PiT_R, PiL_R]
    tot = np.zeros_like(K2)
    for i in range(2):
        A = PK[i]
        PA = np.einsum('...m,...mn->...n', P, A)
        PAP = np.einsum('...m,...m->...', PA, P)
        for j in range(2):
            B = PP[j]
            TrAB = np.sum(A * B, axis=(-2, -1))
            RB = np.einsum('...n,...nm->...m', R, B)
            RBR = np.einsum('...n,...n->...', RB, R)
            PAB = np.einsum('...m,...mn->...n', PA, B)
            for w in range(2):
                C = PR[w]
                KC = np.einsum('...r,...rn->...n', K, C)
                KCK = np.einsum('...r,...r->...', KC, K)
                TrBC = np.sum(B * C, axis=(-2, -1))
                TrCA = np.sum(C * A, axis=(-2, -1))
                c12 = np.einsum('...n,...n->...', PAB, KC)
                c23 = np.einsum('...n,...n->...', RB, np.einsum('...mn,...n->...m', C, PA))
                c31 = np.einsum('...n,...n->...', KC, np.einsum('...mn,...n->...m', A, RB))
                tot += 4.0 * (TrAB * KCK + TrBC * PAP + TrCA * RBR + 2.0 * (c12 + c23 + c31)) * (
                    pK[i] * pP[j] * pR[w]) * J1_vec(aK[i], aP[j], aR[w])
    return -(1.0 / 12.0) * tot / ((K2**2) * (P2**2) * (R2**2))


def _contract_dG3_basis(cu, cv, cw, K, P, R, PiK, PiP, PiR, dG000):
    uK, uP, u0 = cu
    vK, vP, v0 = cv
    wK, wP, w0 = cw
    Nhat = np.zeros_like(K)
    Nhat[..., 0] = 1.0
    v = vK[..., None] * K + vP[..., None] * P + v0[..., None] * Nhat
    w = wK[..., None] * K + wP[..., None] * P + w0[..., None] * Nhat
    DK = PiR - PiP
    DP = PiK - PiR
    return (uK * np.einsum('...m,...mn,...n->...', v, DK, w)
            + uP * np.einsum('...m,...mn,...n->...', v, DP, w)
            + u0 * (vK * np.einsum('...n,...n->...', DK[..., 0, :], w)
                    + vP * np.einsum('...n,...n->...', DP[..., 0, :], w))
            + u0 * v0 * (wK * DK[..., 0, 0] + wP * DP[..., 0, 0])
            + u0 * v0 * w0 * dG000)


def _basis_repr(vtype, K, P, R, K2, P2, R2):
    z = np.zeros_like(K2)
    o = np.ones_like(K2)
    if vtype == 'K':
        return (o, z, z)
    if vtype == 'P':
        return (z, o, z)
    if vtype == 'R':
        return (-o, -o, z)
    if vtype == 'eK':
        den = np.sqrt(K2) * np.sqrt(np.maximum(np.sum(K[..., 1:]**2, axis=-1), 1e-300))
        return (-K[..., 0] / den, z, K2 / den)
    if vtype == 'eP':
        den = np.sqrt(P2) * np.sqrt(np.maximum(np.sum(P[..., 1:]**2, axis=-1), 1e-300))
        return (z, -P[..., 0] / den, P2 / den)
    den = np.sqrt(R2) * np.sqrt(np.maximum(np.sum(R[..., 1:]**2, axis=-1), 1e-300))
    return (R[..., 0] / den, R[..., 0] / den, R2 / den)


def _proj_terms(kind, lbl, K, P, R, K2, P2, R2):
    if kind == 'delta':
        return [('delta', 1.0)]
    if kind == 'L':
        return [('outer', 1.0, _basis_repr('e' + lbl, K, P, R, K2, P2, R2))]
    Y2 = {'K': K2, 'P': P2, 'R': R2}[lbl]
    return [('delta', 1.0), ('outer', -1.0 / Y2, _basis_repr(lbl, K, P, R, K2, P2, R2)),
            ('outer', -1.0, _basis_repr('e' + lbl, K, P, R, K2, P2, R2))]


def _G0_dG_contr(PA, PB, PC, K, P, R, PiK, PiP, PiR, dG000):
    Nhat = np.zeros_like(K)
    Nhat[..., 0] = 1.0
    to_v = lambda c: c[0][..., None] * K + c[1][..., None] * P + c[2][..., None] * Nhat

    def mv(Mt, cv):
        v = to_v(cv)
        out = [np.zeros_like(K[..., 0]), np.zeros_like(K[..., 0]), np.zeros_like(K[..., 0])]
        for term in Mt:
            if term[0] == 'delta':
                for k in range(3):
                    out[k] = out[k] + term[1] * cv[k]
            else:
                dot = np.sum(to_v(term[2]) * v, axis=-1)
                for k in range(3):
                    out[k] = out[k] + term[1] * dot * term[2][k]
        return tuple(out)

    def mm(M1, M2):
        res = []
        for t1 in M1:
            for t2 in M2:
                if t1[0] == 'delta' and t2[0] == 'delta':
                    continue
                elif t1[0] == 'delta':
                    res.append((t1[1] * t2[1], t2[2], t2[2]))
                elif t2[0] == 'delta':
                    res.append((t1[1] * t2[1], t1[2], t1[2]))
                else:
                    res.append((t1[1] * t2[1] * np.sum(to_v(t1[2]) * to_v(t2[2]), axis=-1), t1[2], t2[2]))
        return res

    o = np.ones_like(K[..., 0])
    z = np.zeros_like(K[..., 0])
    tot = np.zeros_like(o)
    for (M1, M2, M3, cv) in [(PA, PB, PC, (o, -o, z)), (PB, PC, PA, (o, 2 * o, z)), (PC, PA, PB, (-2 * o, -o, z))]:
        zv = mv(M3, cv)
        for (cf, uc, vc) in mm(M1, M2):
            tot = tot + cf * _contract_dG3_basis(uc, vc, zv, K, P, R, PiK, PiP, PiR, dG000)
    return tot


def eval_item8_one(K, P, R):
    K2 = np.sum(K * K, axis=-1)
    P2 = np.sum(P * P, axis=-1)
    R2 = np.sum(R * R, axis=-1)
    pTK, pLK = pi_TL_from_cosPhi(K[..., 0] / np.sqrt(K2))
    pTP, pLP = pi_TL_from_cosPhi(P[..., 0] / np.sqrt(P2))
    pTR, pLR = pi_TL_from_cosPhi(R[..., 0] / np.sqrt(R2))
    PiK, PiP, PiR = build_Pi_4x4(K, K2, pTK, pLK), build_Pi_4x4(P, P2, pTP, pLP), build_Pi_4x4(R, R2, pTR, pLR)
    g000 = dG000_exact_vec(K, P)
    aK, aP = [pTK / K2, pLK / K2], [pTP / P2, pLP / P2]
    pK, pP = [pTK, pLK], [pTP, pLP]
    PC = _proj_terms('delta', 'R', K, P, R, K2, P2, R2)
    tot = np.zeros_like(K2)
    for i, ki in enumerate(['T', 'L']):
        PA = _proj_terms(ki, 'K', K, P, R, K2, P2, R2)
        for j, kj in enumerate(['T', 'L']):
            PB = _proj_terms(kj, 'P', K, P, R, K2, P2, R2)
            tot += _G0_dG_contr(PA, PB, PC, K, P, R, PiK, PiP, PiR, g000) * (pK[i] * pP[j]) * J0_2_vec(aK[i], aP[j])
    return 0.5 * tot / ((K2**2) * (P2**2) * R2)


def eval_item9(K, P, R):
    K2 = np.sum(K * K, axis=-1)
    P2 = np.sum(P * P, axis=-1)
    R2 = np.sum(R * R, axis=-1)
    pTK, pLK = pi_TL_from_cosPhi(K[..., 0] / np.sqrt(K2))
    pTP, pLP = pi_TL_from_cosPhi(P[..., 0] / np.sqrt(P2))
    pTR, pLR = pi_TL_from_cosPhi(R[..., 0] / np.sqrt(R2))
    PiK, PiP, PiR = build_Pi_4x4(K, K2, pTK, pLK), build_Pi_4x4(P, P2, pTP, pLP), build_Pi_4x4(R, R2, pTR, pLR)
    g000 = dG000_exact_vec(K, P)
    aK, aP, aR = [pTK / K2, pLK / K2], [pTP / P2, pLP / P2], [pTR / R2, pLR / R2]
    pK, pP, pR = [pTK, pLK], [pTP, pLP], [pTR, pLR]
    tot = np.zeros_like(K2)
    for i, ki in enumerate(['T', 'L']):
        PA = _proj_terms(ki, 'K', K, P, R, K2, P2, R2)
        for j, kj in enumerate(['T', 'L']):
            PB = _proj_terms(kj, 'P', K, P, R, K2, P2, R2)
            for w, kw in enumerate(['T', 'L']):
                PC = _proj_terms(kw, 'R', K, P, R, K2, P2, R2)
                tot += _G0_dG_contr(PA, PB, PC, K, P, R, PiK, PiP, PiR, g000) * (
                    pK[i] * pP[j] * pR[w]) * J0_3_vec(aK[i], aP[j], aR[w])
    return -(1.0 / 6.0) * tot / ((K2**2) * (P2**2) * (R2**2))


def eval_item10_parts(K, P, nu=32):
    """Returns total [I_{4g}^{(H)}]_{11} integrand AND its 5 physical sub-pieces."""
    K2 = np.sum(K * K, axis=-1)
    P2 = np.sum(P * P, axis=-1)
    KpP = K + P
    KmP = K - P
    KpP2 = np.sum(KpP * KpP, axis=-1)
    KmP2 = np.sum(KmP * KmP, axis=-1)
    pTK, pLK = pi_TL_from_cosPhi(K[..., 0] / np.sqrt(K2))
    pTP, pLP = pi_TL_from_cosPhi(P[..., 0] / np.sqrt(P2))
    pTp, pLp = pi_TL_from_cosPhi(KpP[..., 0] / np.sqrt(KpP2))
    pTm, pLm = pi_TL_from_cosPhi(KmP[..., 0] / np.sqrt(KmP2))
    PiK, PiP = build_Pi_4x4(K, K2, pTK, pLK), build_Pi_4x4(P, P2, pTP, pLP)
    Pi_p, Pi_m = build_Pi_4x4(KpP, KpP2, pTp, pLp), build_Pi_4x4(KmP, KmP2, pTm, pLm)
    k = np.sqrt(np.maximum(np.sum(K[..., 1:]**2, axis=-1), 1e-300))
    p = np.sqrt(np.maximum(np.sum(P[..., 1:]**2, axis=-1), 1e-300))
    Km, Pm = np.sqrt(K2), np.sqrt(P2)
    aK, bK = Km / k, -K[..., 0] / (Km * k)
    aP, bP = Pm / p, -P[..., 0] / (Pm * p)
    Nhat = np.zeros_like(K)
    Nhat[..., 0] = 1.0
    eK = aK[..., None] * Nhat + bK[..., None] * K
    eP = aP[..., None] * Nhat + bP[..., None] * P
    Pi_sum = Pi_p + Pi_m
    C_KK_PP = np.einsum('...m,...mn,...n->...', P, Pi_sum, P)
    C_KK_ePeP = np.einsum('...m,...mn,...n->...', eP, Pi_sum - 2.0 * PiP, eP)
    C_eKeK_PP = np.einsum('...m,...mn,...n->...', eK, Pi_sum - 2.0 * PiK, eK)
    g0000 = dG0000_vec(K, P, nu=nu)
    KdG000 = -(dG000_exact_vec(KpP, -K) + dG000_exact_vec(KmP, -K))
    PdG000 = -(dG000_exact_vec(KpP, -P) + dG000_exact_vec(-KmP, -P))
    KPdG00 = Pi_m[..., 0, 0] - Pi_p[..., 0, 0]

    aTK, aLK, aTP, aLP = pTK / K2, pLK / K2, pTP / P2, pLP / P2
    wTT = pTK * pTP * J0_2_vec(aTK, aTP)
    wTL = pTK * pLP * J0_2_vec(aTK, aLP)
    wLT = pLK * pTP * J0_2_vec(aLK, aTP)
    wLL = pLK * pLP * J0_2_vec(aLK, aLP)
    w_ee = wTT - wTL - wLT + wLL
    den = -8.0 * (K2**2) * (P2**2)

    p_KKPP = (wTT / (K2 * P2) - (bK**2) * (bP**2) * w_ee) * C_KK_PP / den
    p_KKeP = (((wTT - wTL) / K2 + (bK**2) * w_ee) * C_KK_ePeP
              + ((wTT - wLT) / P2 + (bP**2) * w_ee) * C_eKeK_PP) / den
    p_KP00 = (4.0 * aK * bK * aP * bP * KPdG00 * w_ee) / den
    p_dG000 = ((2.0 * aK * bK * (aP**2) * KdG000 + 2.0 * (aK**2) * aP * bP * PdG000) * w_ee) / den
    p_dG0000 = ((aK**2) * (aP**2) * g0000 * w_ee) / den
    tot = p_KKPP + p_KKeP + p_KP00 + p_dG000 + p_dG0000
    return tot, p_KKPP, p_KKeP, p_KP00, p_dG000, p_dG0000


def eval_item11(K, P, R, nu=32):
    K2 = np.sum(K * K, axis=-1)
    P2 = np.sum(P * P, axis=-1)
    R2 = np.sum(R * R, axis=-1)
    pTK, pLK = pi_TL_from_cosPhi(K[..., 0] / np.sqrt(K2))
    pTP, pLP = pi_TL_from_cosPhi(P[..., 0] / np.sqrt(P2))
    pTR, pLR = pi_TL_from_cosPhi(R[..., 0] / np.sqrt(R2))
    G = dG3_tensor(K, P, nu=nu, need_eps=False)

    def ms(Y):
        y = Y[..., 1:]
        y2 = np.sum(y * y, axis=-1)
        ym = np.sqrt(np.maximum(y2, 1e-300))
        yh = np.where((y2 < 1e-28)[..., None], np.array([1.0, 0.0, 0.0]), y / ym[..., None])
        sh = Y.shape[:-1]
        yhyh = yh[..., :, None] * yh[..., None, :]
        MT = np.zeros(sh + (4, 4))
        ML = np.zeros(sh + (4, 4))
        ML[..., 0, 0] = 1.0
        for i in range(3):
            MT[..., i + 1, i + 1] = 1.0
        MT[..., 1:, 1:] -= yhyh
        ML[..., 1:, 1:] = yhyh
        return MT, ML

    MK, MP, MR = ms(K), ms(P), ms(R)
    aK, aP, aR = [pTK / K2, pLK / K2], [pTP / P2, pLP / P2], [pTR / R2, pLR / R2]
    sl = [slice(1, 4), slice(0, 1)]
    tot = np.zeros_like(K2)
    for i in range(2):
        T1 = np.einsum('...am,...mnr->...anr', MK[i], G)
        for j in range(2):
            T2 = np.einsum('...bn,...anr->...abr', MP[j], T1)
            for w in range(2):
                T3 = np.einsum('...cr,...abr->...abc', MR[w], T2)
                CM = np.sum(T3 * T3, axis=(-3, -2, -1))
                Gs = G[..., sl[i], sl[j], sl[w]]
                CS = np.sum(Gs * Gs, axis=(-3, -2, -1))
                tot += (CM - CS) * (-L3_vec(aK[i], aP[j], aR[w]))
    return (1.0 / 12.0) * tot / (K2 * P2 * R2)


def eval_IFm1(K, P, R, nu=32):
    K2 = np.sum(K * K, axis=-1)
    P2 = np.sum(P * P, axis=-1)
    R2 = np.sum(R * R, axis=-1)
    G = dG3_tensor(K, P, nu=nu, need_eps=False)
    return (1.0 / 12.0) * np.sum(G * G, axis=(-3, -2, -1)) / (K2 * P2 * R2)


def eval_item12(K, P, R, nu=32):
    K2 = np.sum(K * K, axis=-1)
    P2 = np.sum(P * P, axis=-1)
    R2 = np.sum(R * R, axis=-1)
    pTK, pLK = pi_TL_from_cosPhi(K[..., 0] / np.sqrt(K2))
    pTP, pLP = pi_TL_from_cosPhi(P[..., 0] / np.sqrt(P2))
    pTR, pLR = pi_TL_from_cosPhi(R[..., 0] / np.sqrt(R2))
    cross = np.cross(K[..., 1:], P[..., 1:])
    ln_kxp = np.log(np.sqrt(np.maximum(np.sum(cross * cross, axis=-1), 1e-300)))
    G0, G1, c00_0, v000_0 = dG3_tensor(K, P, nu=nu, need_eps=True)
    G0_sq = np.sum(G0 * G0, axis=(-3, -2, -1))
    dG2_1 = 2.0 * np.sum(G0 * G1, axis=(-3, -2, -1)) - 6.0 * (c00_0**2) - 6.0 * np.sum(v000_0**2, axis=-1)
    aK, aP, aR = [pTK / K2, pLK / K2], [pTP / P2, pLP / P2], [pTR / R2, pLR / R2]
    sl = [slice(1, 4), slice(0, 1)]
    sum_L3 = np.zeros_like(K2)
    for i in range(2):
        for j in range(2):
            for w in range(2):
                Gs = G0[..., sl[i], sl[j], sl[w]]
                sum_L3 += np.sum(Gs * Gs, axis=(-3, -2, -1)) * L3_vec(aK[i], aP[j], aR[w])
    return (1.0 / 12.0) * ((1.0 - math.log(2.0) - ln_kxp) * G0_sq - sum_L3 + 0.5 * dG2_1) / (K2 * P2 * R2)


# =============================================================================
# All-Cusp-Splitting 4D Quadrature Workers (Multiprocessing)
# =============================================================================
def _map_both_01(u, w):
    return u * u * (3.0 - 2.0 * u), 6.0 * u * (1.0 - u) * w


def _batch_shortest_allcusp(args):
    phiR_idx_range, n, mode, nu = args
    u_p, w_p = roots_legendre(n)
    u_p, w_p = 0.5 * (u_p + 1.0), 0.5 * w_p
    s_p, ws_p = _map_both_01(u_p, w_p)

    n_qsub = max(n // 2, 6)
    u_q, w_q = roots_legendre(n_qsub)
    u_q, w_q = 0.5 * (u_q + 1.0), 0.5 * w_q
    s_q, ws_q = _map_both_01(u_q, w_q)

    u_th, w_th = roots_legendre(n)
    u_th, w_th = 0.5 * (u_th + 1.0), 0.5 * w_th
    s_th, ws_th = _map_both_01(u_th, w_th)

    u_t, w_t = roots_legendre(n)
    u_t, w_t = 0.5 * (u_t + 1.0), 0.5 * w_t
    s_t, ws_t = _map_both_01(u_t, w_t)

    phiR_all, wphiR_all = 0.5 * PI * s_p, 0.5 * PI * ws_p
    total = 0.0
    for iR in phiR_idx_range:
        phiR = phiR_all[iR]
        cR, sR = math.cos(phiR), math.sin(phiR)
        wR = wphiR_all[iR] * (sR * sR)
        q_cuts = [0.0, 0.5 * PI]
        for qc in [0.5 * PI - phiR,
                   math.acos(min(max(cR / math.sqrt(3.0), 0.0), 1.0)),
                   math.acos(min(max(cR / 3.0, 0.0), 1.0))]:
            if 1e-12 < qc < 0.5 * PI - 1e-12:
                q_cuts.append(qc)
        q_cuts.sort()
        q_ints = [(q_cuts[k], q_cuts[k + 1]) for k in range(len(q_cuts) - 1) if q_cuts[k + 1] - q_cuts[k] > 1e-12]
        for (qa, qb) in q_ints:
            phiQ_arr = qa + (qb - qa) * s_q
            wphiQ_arr = (qb - qa) * ws_q * (np.sin(phiQ_arr)**2)
            for iQ in range(len(phiQ_arr)):
                phiQ = phiQ_arr[iQ]
                cQ, sQ = math.cos(phiQ), math.sin(phiQ)
                wQ = wphiQ_arr[iQ]
                t_star = 2.0 * cQ / max(cR, 1e-300)
                cuts = [0.0, PI]
                if phiR + phiQ > 0.5 * PI + 1e-12:
                    ct = -(cR * cQ) / (sR * sQ)
                    if -1.0 + 1e-12 < ct < 1.0 - 1e-12:
                        cuts.append(math.acos(ct))
                if 2.0 / 3.0 < t_star < 2.0 / math.sqrt(3.0):
                    w_crit = 1.0 / t_star - 0.75 * t_star
                    for sgn in (+1.0, -1.0):
                        ct = (sgn * w_crit - cR * cQ) / (sR * sQ)
                        if -1.0 + 1e-12 < ct < 1.0 - 1e-12:
                            cuts.append(math.acos(ct))
                cuts.sort()
                th_ints = [(cuts[k], cuts[k + 1]) for k in range(len(cuts) - 1) if cuts[k + 1] - cuts[k] > 1e-12]
                for (th_a, th_b) in th_ints:
                    th = th_a + (th_b - th_a) * s_th
                    wth = (th_b - th_a) * ws_th * np.sin(th)
                    cth, sth = np.cos(th), np.sin(th)
                    wRQ = cR * cQ + sR * sQ * cth
                    t_max = (2.0 / 3.0) * (np.sqrt(wRQ * wRQ + 3.0) - np.abs(wRQ))
                    if t_star < np.min(t_max) and t_star > 1e-12:
                        t1 = t_star * s_t[None, :]
                        wt1 = t_star * ws_t[None, :]
                        t2 = t_star + (t_max[:, None] - t_star) * s_t[None, :]
                        wt2 = (t_max[:, None] - t_star) * ws_t[None, :]
                        t_grid = np.concatenate([np.broadcast_to(t1, (len(th), n)), t2], axis=1)
                        wt_grid = np.concatenate([np.broadcast_to(wt1, (len(th), n)), wt2], axis=1)
                    else:
                        t_grid = t_max[:, None] * s_t[None, :]
                        wt_grid = t_max[:, None] * ws_t[None, :]
                    M, Nt = t_grid.shape
                    Rv = np.zeros((M, Nt, 4))
                    Rv[..., 0] = t_grid * cR
                    Rv[..., 1] = t_grid * sR
                    Qv = np.zeros((M, Nt, 4))
                    Qv[..., 0] = cQ
                    Qv[..., 1] = sQ * cth[:, None]
                    Qv[..., 2] = sQ * sth[:, None]
                    Kv = Qv - 0.5 * Rv
                    Pv = -Qv - 0.5 * Rv
                    if mode == 'DIF2':
                        val = eval_DIF2_one(Kv, Pv, Rv) + eval_DIF2_one(Pv, Rv, Kv) + eval_DIF2_one(Rv, Kv, Pv)
                    elif mode == 'DIF3':
                        val = eval_DIF3_one(Kv, Pv, Rv) + eval_DIF3_one(Pv, Rv, Kv) + eval_DIF3_one(Rv, Kv, Pv)
                    elif mode == 'I3g00':
                        val = 3.0 * eval_I3g00_111(Kv, Pv, Rv)
                    elif mode == 'item8':
                        val = eval_item8_one(Kv, Pv, Rv) + eval_item8_one(Pv, Rv, Kv) + eval_item8_one(Rv, Kv, Pv)
                    elif mode == 'item9':
                        val = 3.0 * eval_item9(Kv, Pv, Rv)
                    elif mode == 'item11':
                        val = 3.0 * eval_item11(Kv, Pv, Rv, nu=nu)
                    elif mode == 'IFm1':
                        val = 3.0 * eval_IFm1(Kv, Pv, Rv, nu=nu)
                    elif mode == 'item12':
                        val = 3.0 * eval_item12(Kv, Pv, Rv, nu=nu)
                    total += 4.0 * wR * wQ * float(np.sum(wth[:, None] * wt_grid * (t_grid**3) * val))
    return total


def _batch_item10_cusp(args):
    phiK_idx_range, n, nu = args
    u_p, w_p = roots_legendre(n)
    u_p, w_p = 0.5 * (u_p + 1.0), 0.5 * w_p
    s_p, ws_p = _map_both_01(u_p, w_p)
    u_th, w_th = roots_legendre(n)
    u_th, w_th = 0.5 * (u_th + 1.0), 0.5 * w_th
    s_th, ws_th = _map_both_01(u_th, w_th)
    u_t, w_t = roots_legendre(n)
    u_t, w_t = 0.5 * (u_t + 1.0), 0.5 * w_t
    s_t, ws_t = _map_both_01(u_t, w_t)

    phiK_all, wphiK_all = 0.5 * PI * s_p, 0.5 * PI * ws_p
    th_all = PI * s_th
    wth_all = PI * ws_th * np.sin(th_all)
    cth, sth = np.cos(th_all), np.sin(th_all)
    totals = np.zeros(6)
    for iK in phiK_idx_range:
        phiK = phiK_all[iK]
        cK, sK = math.cos(phiK), math.sin(phiK)
        wK = wphiK_all[iK] * (sK * sK)
        for (pa, pb, hs) in [(0.0, phiK, False), (phiK, 0.5 * PI, True)]:
            if pb - pa < 1e-12:
                continue
            phiP_arr = pa + (pb - pa) * s_p
            wphiP_arr = (pb - pa) * ws_p * (np.sin(phiP_arr)**2)
            for iP in range(n):
                phiP = phiP_arr[iP]
                cP, sP = math.cos(phiP), math.sin(phiP)
                wP = wphiP_arr[iP]
                if not hs:
                    t_arr, wt_arr = s_t, ws_t
                else:
                    ts = cP / max(cK, 1e-300)
                    t_arr = np.concatenate([ts * s_t, ts + (1.0 - ts) * s_t])
                    wt_arr = np.concatenate([ts * ws_t, (1.0 - ts) * ws_t])
                M, Nt = len(th_all), len(t_arr)
                Kv = np.zeros((M, Nt, 4))
                Kv[..., 0] = t_arr[None, :] * cK
                Kv[..., 1] = t_arr[None, :] * sK
                Pv = np.zeros((M, Nt, 4))
                Pv[..., 0] = cP
                Pv[..., 1] = sP * cth[:, None]
                Pv[..., 2] = sP * sth[:, None]
                parts = eval_item10_parts(Kv, Pv, nu=nu)
                mw = 8.0 * wK * wP * wth_all[:, None] * wt_arr[None, :] * (t_arr[None, :]**3)
                for idx, pval in enumerate(parts):
                    totals[idx] += float(np.sum(mw * pval))
    return totals


# =============================================================================
# Pillar 4 Worker: Completely Raw 8D Cartesian MC (No Ward IDs, No Radial Forms)
# =============================================================================
_V_MC, _WT_MC = _build_s2_grid(28, 28)


def _raw_8d_mc_worker(args):
    seed, n_pts = args
    rng = np.random.default_rng(seed)
    aK = rng.uniform(0.0, 0.5 * PI, n_pts)
    rK = np.tan(aK)
    aP = rng.uniform(0.0, 0.5 * PI, n_pts)
    rP = np.tan(aP)
    uK = rng.normal(size=(n_pts, 4))
    uK /= np.linalg.norm(uK, axis=1, keepdims=True)
    uP = rng.normal(size=(n_pts, 4))
    uP /= np.linalg.norm(uP, axis=1, keepdims=True)
    K_arr = rK[:, None] * uK
    P_arr = rP[:, None] * uP
    jac = ((1.0 / (4.0 * PI * PI))
           * (2.0 * PI * PI * 0.5 * PI * (rK**3) / (np.cos(aK)**2))
           * (2.0 * PI * PI * 0.5 * PI * (rP**3) / (np.cos(aP)**2)))

    s4 = 0.0
    s4_2 = 0.0
    s7 = 0.0
    s7_2 = 0.0
    for i in range(n_pts):
        K = K_arr[i]
        P = P_arr[i]
        R = -(K + P)
        DK_f, _, _, DK_1, _, _ = get_props(K, xi=1.0)
        DP_f, _, _, DP_1, _, _ = get_props(P, xi=1.0)
        _, _, _, DR_1, _, _ = get_props(R, xi=1.0)

        KV = _V_MC @ K
        PV = _V_MC @ P
        fac = (2.0 / ((KV + PV) * (KV - PV))) * (1j * P[0] / PV - 1j * K[0] / KV) * _WT_MC
        vDKv = np.einsum('am,mn,an->a', _V_MC, DK_f, _V_MC)
        vDPv = np.einsum('am,mn,an->a', _V_MC, DP_f, _V_MC)
        v4 = -(1.0 / 8.0) * float(np.sum(fac * vDKv * vDPv).real) * float(jac[i])
        s4 += v4
        s4_2 += v4 * v4

        G0 = Gamma0_3(K, P, R)
        v7 = (1.0 / 12.0) * float(np.einsum('mnr,abc,ma,nb,rc->', G0, G0, DK_1, DP_1, DR_1)) * float(jac[i])
        s7 += v7
        s7_2 += v7 * v7
    return s4, s4_2, s7, s7_2, n_pts


# =============================================================================
# Pillar 1: Raw Diagram, ABPS Vertex, Ward/Gauge-Invariance, & Pointwise Audits
# =============================================================================
def run_pillar_1():
    print("\n" + "=" * 78)
    print("PILLAR 1: Raw-Diagram, ABPS Vertex, HTL Ward/Gauge-Invariance & Pointwise Audit")
    print("=" * 78)
    K = np.array([1.3, 0.5, -0.2, 0.4])
    P = np.array([0.8, -0.3, 0.7, 0.1])
    R = -(K + P)

    # 1A. ABPS hep-ph/0205085 Eqs. (2505)+(2561) vs 2103.07427 Eq. (2924)
    dG4_G21 = direct_S2_dG4(K, P, 64, 64)
    dG4_ABPS = direct_S2_dG4_ABPS(K, P, 64, 64)
    err_abps = float(np.max(np.abs(dG4_G21 - dG4_ABPS)))
    print(f"  [1A] delta Gamma_4 (G21 Eq. 2924 vs ABPS hep-ph/0205085): max diff = {err_abps:.2e}")
    assert err_abps < 1e-14

    # 1B. Exact HTL Ward Identities & Slavnov-Taylor covariant-gauge invariance
    dG3_KP = direct_S2_dG3(K, P, 64, 64)
    dG3_KmP = direct_S2_dG3(K, -P, 64, 64)
    _, _, _, _, _, PiP = get_props(P)
    _, _, _, _, _, PiR = get_props(R)
    _, _, _, _, _, PiKpP = get_props(K + P)
    _, _, _, _, _, PiKmP = get_props(K - P)

    # Ward 1: K_m * (Gamma_0 + delta Gamma_3)^{m n r}(K, P, R) = D_perp^{-1}(R) - D_perp^{-1}(P)
    err_W1_H = float(np.max(np.abs(np.einsum('m,mnr->nr', K, dG3_KP) - (PiR - PiP))))
    # Ward 2: K_m * delta Gamma_4^{m n r s}(K, P, -K, -P) = dG3(K, P, -K-P) + dG3(K, -P, -K+P)
    err_W2 = float(np.max(np.abs(np.einsum('m,mnrs->nrs', K, dG4_G21) - (dG3_KP + dG3_KmP))))
    # Double contraction locking I_{4g}^{(H)} normalization (-1/8) against I_{3g} (+1/12) at O(xi):
    KK_dG4 = np.einsum('m,r,mnrs->ns', K, K, dG4_G21)
    err_ST = float(np.max(np.abs(KK_dG4 - (PiKpP + PiKmP - 2.0 * PiP))))
    # Explicit O(xi) coefficient check: +(3/12) from I_3g vs +2*(-1/8) from I_4g^(H):
    DP_perp = get_props(P, xi=0.0)[0]
    dI3g_xi = +(1.0 / 4.0) * float(np.trace((PiKpP + PiKmP) @ DP_perp))
    dI4gH_xi_nonscaleless = -(1.0 / 4.0) * float(np.trace((KK_dG4 + 2.0 * PiP) @ DP_perp))
    err_gauge = abs(dI3g_xi + dI4gH_xi_nonscaleless)
    print(f"  [1B] HTL Ward 1 (K.dG3 == Pi(R)-Pi(P)):                   max diff = {err_W1_H:.2e}")
    print(f"  [1B] HTL Ward 2 (K.dG4 == dG3(K,P)+dG3(K,-P)):            max diff = {err_W2:.2e}")
    print(f"  [1B] Double-Ward K.K.dG4 == Pi(K+P)+Pi(K-P)-2 Pi(P):      max diff = {err_ST:.2e}")
    print(f"  [1B] Slavnov-Taylor d/dxi(I_3g + I_4g^(H)) = 0 (locks -1/8):  diff = {err_gauge:.2e}")
    assert err_W1_H < 1e-14 and err_W2 < 1e-14 and err_ST < 1e-13 and err_gauge < 1e-13

    # 1C. Full 12-item algebraic decomposition from raw I_3g + I_4g + I_gh
    perms = [(K, P, R), (P, R, K), (R, K, P), (K, R, P), (R, P, K), (P, K, R)]
    lhs_3g00 = rhs_3g00 = lhs_3g0H = rhs_3g0H = lhs_001 = rhs_001 = 0.0
    for (A, B, C) in perms:
        DA, D0A, D1bA, D1A, D2A, _ = get_props(A)
        DB, D0B, D1bB, D1B, D2B, _ = get_props(B)
        DC, D0C, D1bC, D1C, D2C, _ = get_props(C)
        G0 = Gamma0_3(A, B, C)
        dG = direct_S2_dG3(A, B, 48, 48)
        A2, B2, C2 = float(np.dot(A, A)), float(np.dot(B, B)), float(np.dot(C, C))
        lhs_3g00 += (1.0 / 72.0) * (
            np.einsum('mnr,abc,ma,nb,rc->', G0, G0, DA, DB, DC)
            - np.einsum('mnr,abc,ma,nb,rc->', G0, G0, D0A, D0B, D0C)
            - 3.0 * np.einsum('mnr,abc,ma,nb,rc->', G0, G0, D0A, D0B, D1bC))
        rhs_3g00 += (1.0 / 72.0) * (
            3.0 * np.einsum('mnr,abc,ma,nb,rc->', G0, G0, D0A, D0B, D2C)
            + 3.0 * np.einsum('mnr,abc,ma,nb,rc->', G0, G0, D1A, D1B, D0C)
            + np.einsum('mnr,abc,ma,nb,rc->', G0, G0, D1A, D1B, D1C))
        lhs_3g0H += (2.0 / 72.0) * (
            np.einsum('mnr,abc,ma,nb,rc->', G0, dG, DA, DB, DC)
            - np.einsum('mnr,abc,ma,nb,rc->', G0, dG, D0A, D0B, D0C))
        rhs_3g0H += (2.0 / 72.0) * (
            3.0 * np.einsum('mnr,abc,ma,nb,rc->', G0, dG, D0A, D0B, D1C)
            + 3.0 * np.einsum('mnr,abc,ma,nb,rc->', G0, dG, D1A, D1B, D0C)
            + np.einsum('mnr,abc,ma,nb,rc->', G0, dG, D1A, D1B, D1C))
        lhs_001 += (1.0 / 12.0) * np.einsum('mnr,abc,ma,nb,rc->', G0, dG, D0A, D0B, D1C)
        rhs_001 += (-(B2 / C2) * np.trace(D1A @ D1B) + (A2 / (B2 * C2)) * np.trace(D2A)
                    + (B2 / C2) * np.trace(D1A @ D2B)) / 6.0
    DK, _, _, D1K, _, _ = get_props(K)
    DP, _, _, D1P, _, _ = get_props(P)
    raw_4gH = -(1.0 / 8.0) * float(np.einsum('mnrs,mr,ns->', dG4_G21, DK, DP))
    p11_4gH = -(1.0 / 8.0) * float(np.einsum('mnrs,mr,ns->', dG4_G21, D1K, D1P))
    G04 = Gamma0_4()
    raw_4g0 = -(1.0 / 8.0) * float(np.einsum('mnrs,mr,ns->', G04, D1K, D1P))
    eq1332 = -(1.0 / 4.0) * float(np.trace(D1K) * np.trace(D1P) - np.trace(D1K @ D1P))
    e1, e2, e3, e4, e5 = (abs(lhs_3g00 - rhs_3g00), abs(lhs_3g0H - rhs_3g0H),
                          abs(raw_4gH - p11_4gH), abs(raw_4g0 - eq1332), abs(lhs_001 - rhs_001))
    print(f"  [1C] 12-item decomposition diffs: 3g00={e1:.1e}, 3g0H={e2:.1e}, 4gH={e3:.1e}, 4g0={e4:.1e}, 001UV={e5:.1e}")
    assert max(e1, e2, e3, e4, e5) < 1e-14

    # 1D. Pointwise check of closed-form dG000, 1D-GL dG0000, 1D-GL dG3, AND radial Item 10 vs raw S^2!
    dG000_raw = dG3_KP[0, 0, 0]
    dG000_fast = float(dG000_exact_vec(K[None, :], P[None, :])[0])
    dG0000_raw = dG4_G21[0, 0, 0, 0]
    dG0000_fast = float(dG0000_vec(K[None, :], P[None, :], nu=32)[0])
    dG3_fast = dG3_tensor(K[None, :], P[None, :], nu=32, need_eps=False)[0]
    err_g000 = abs(dG000_fast - dG000_raw) / abs(dG000_raw)
    err_g0000 = abs(dG0000_fast - dG0000_raw) / abs(dG0000_raw)
    err_g3 = float(np.max(np.abs(dG3_fast - dG3_KP)) / np.max(np.abs(dG3_KP)))

    # Radial check of Item 10: integrate r^7 * (-1/8) dG4(rK, rP) D1(rK) D1(rP) from r=0 to inf!
    # (Using D1 = D_full - D0, verified equal to D_full inside dG4 to <1e-17 in [1C], to avoid large-r roundoff.)
    def item10_rad(r):
        k, p = r * K, r * P
        d1k = get_props(k, xi=1.0)[3]
        d1p = get_props(p, xi=1.0)[3]
        return (r**7) * (-(1.0 / 8.0)) * float(np.einsum('mnrs,mr,ns->', dG4_G21 / (r * r), d1k, d1p))

    rad_raw, _ = quad(lambda u: item10_rad(math.tan(u)) / (math.cos(u)**2),
                      0.0, 0.5 * PI, epsabs=1e-13, epsrel=1e-13, limit=200)
    rad_red = float(eval_item10_parts(K[None, :], P[None, :], nu=32)[0][0])
    # Exact scaling relation: int_0^inf dr r^7 f_raw(rK, rP) = 0.5 * f_reduced(K, P) (since ds = 2 r dr)!
    err_item10_rad = abs(rad_raw - 0.5 * rad_red) / abs(rad_raw)
    print(f"  [1D] Pointwise fast vs raw S^2: dG000={err_g000:.2e}, dG0000={err_g0000:.2e}, dG3={err_g3:.2e}")
    print(f"  [1D] Item 10 radial integral (raw quad vs reduced formula): rel diff = {err_item10_rad:.2e}")
    assert err_g000 < 1e-12 and err_g0000 < 1e-12 and err_g3 < 1e-12 and err_item10_rad < 1e-11

    # 1E. Verify print typo in 2307.08734 Eq. (484) (missing outer parentheses in H = Pi^{1,HTL}_{L,1})
    phi_t = 0.85
    x_t = math.tan(phi_t)
    H_direct, _ = quad(lambda z: (1.0 + 1.0 / (x_t * x_t)) * (2.0 - 2.0 * math.log(2.0) + math.log(1.0 - z * z))
                       / (1.0 + x_t * x_t * z * z), 0.0, 1.0, epsabs=1e-14, epsrel=1e-14)
    L_t = phi_t / x_t
    H_corr = (1.0 + 1.0 / (x_t * x_t)) * ((2.0 - 2.0 * math.log(2.0 * math.sin(phi_t))) * L_t
                                          - cl2_scalar(2.0 * phi_t) / x_t)
    H_typo = (1.0 + 1.0 / (x_t * x_t)) * (2.0 - 2.0 * math.log(2.0 * math.sin(phi_t))) * L_t - cl2_scalar(2.0 * phi_t) / x_t
    err_H_corr = abs(H_corr - H_direct)
    err_H_typo = abs(H_typo - H_direct)
    print(f"  [1E] 2307.08734 Eq. (484) H check: corrected err={err_H_corr:.2e}, literal-typo err={err_H_typo:.2e}")
    assert err_H_corr < 1e-13 and err_H_typo > 0.5


# =============================================================================
# Pillar 2: High-Precision Evaluation of Soft Items 1-4 (11-15 Digits)
# =============================================================================
def run_pillar_2():
    print("\n" + "=" * 78)
    print("PILLAR 2: High-Precision Evaluation of Soft Items 1-4 (11-15 Digits)")
    print("=" * 78)
    # Item 1: Exact analytic [I_{-2}]^UV
    I1 = (11.0 * PI * PI / 16.0) * (ZETA3 - (1778.0 - 299.0 * PI * PI) / 1188.0)

    # Item 2: [I_{ABCD} - I_{-2}]^UV via 14-digit adaptive quad
    def Pi_L1_s(ph):
        if ph < 1e-6:
            return 2.0 / 9.0 + (4.0 / 45.0) * ph * ph
        if 0.5 * PI - ph < 1e-12:
            return 0.0
        s = math.sin(ph)
        c = math.cos(ph)
        L = ph * c / s
        return ((2.0 - 2.0 * math.log(2.0 * s)) * L - (c / s) * cl2_scalar(2.0 * ph)) / (s * s)

    def avg3(fn):
        # Substitute ph = 0.5*pi*(1 - t^2) so log(Pi_T) near pi/2 is completely smooth!
        val, err = quad(lambda t: (4.0 / PI) * (math.sin(0.5 * PI * (1.0 - t * t))**2)
                        * fn(0.5 * PI * (1.0 - t * t)) * (PI * t),
                        0.0, 1.0, epsabs=1e-13, epsrel=1e-13, limit=200)
        return val, err

    def tl(p):
        return pi_TL_scalar(math.cos(p))

    Ia, ea = avg3(lambda p: 2 * tl(p)[0]**2 * math.log(tl(p)[0])**2 + tl(p)[1]**2 * math.log(tl(p)[1])**2)
    Ib, eb = avg3(lambda p: tl(p)[0]**2 * math.log(tl(p)[0]))
    Ig, eg = avg3(lambda p: 2 * tl(p)[0]**2 * math.log(tl(p)[0]) + tl(p)[1]**2 * math.log(tl(p)[1]))
    Id, ed = avg3(lambda p: math.log(math.sin(p)) * (2 * tl(p)[0]**2 * math.log(tl(p)[0]) + tl(p)[1]**2 * math.log(tl(p)[1])))
    Ie, ee = avg3(lambda p: (2 * tl(p)[0] * (tl(p)[0] - 0.5 * Pi_L1_s(p)) * math.log(tl(p)[0])
                             + tl(p)[1] * Pi_L1_s(p) * math.log(tl(p)[1])))
    Iz, ez = avg3(lambda p: 2 * tl(p)[0] * math.log(tl(p)[0])**2 + tl(p)[1] * math.log(tl(p)[1])**2)
    Ih, eh = avg3(lambda p: 2 * tl(p)[0] * math.log(tl(p)[0]) + tl(p)[1] * math.log(tl(p)[1]))
    I2 = (PI * PI / 2.0) * ((11.0 / 12.0) * Ia + (11.0 / 6.0) * Ib + (-133.0 / 36.0 + (11.0 / 6.0) * math.log(2.0)) * Ig
                            + (11.0 / 6.0) * Id - (11.0 / 6.0) * Ie + 0.125 * Iz - 0.25 * Ih - 0.125 * Ih * Ih
                            + (15.0 / 8.0 - PI * PI / 9.0))

    # Items 3 & 4: 2*Delta I_A (corrected G21 Eq. 1803) and I_E via cusp-split 3D GL
    def J_chi(pI, pJ, w):
        sIJ = pI + pJ
        dIJ = pI - pJ
        lIJ = np.log(pI / pJ)
        wc = np.clip(w, -1.0 + 1e-15, 1.0 - 1e-15)
        acos_w = np.arccos(wc)
        s1mw2 = np.sqrt(1.0 - wc * wc)
        denom = dIJ * dIJ + 4.0 * pI * pJ * (1.0 - wc * wc)
        brace = (acos_w**2 - 0.25 * lIJ * lIJ - 0.5 * PI * PI * (1.0 - 2.0 * np.sqrt(pI * pJ) / sIJ * wc)
                 + (dIJ / sIJ) * (wc * acos_w / s1mw2) * lIJ)
        return np.where(denom > 1e-300, (pI * pJ * pJ * sIJ / np.maximum(denom, 1e-300)) * brace, 0.0)

    def map_c(x, w, a, b):
        t = 0.5 * (x + 1.0)
        u = 0.5 * (1.0 - np.cos(PI * t))
        du_dt = 0.5 * PI * np.sin(PI * t)
        s = u * u * (3.0 - 2.0 * u)
        ds_du = 6.0 * u * (1.0 - u)
        return a + (b - a) * s, 0.5 * w * (b - a) * ds_du * du_dt

    def calc_3_4(n):
        x, wx = roots_legendre(n)
        pK, wpK = map_c(x, wx, 0.0, 0.5 * PI)
        th, wth = map_c(x, wx, 0.0, PI)
        cth, w_cth = np.cos(th), np.sin(th) * wth
        t3 = t4 = 0.0
        for ik in range(len(pK)):
            pk, wpk = float(pK[ik]), float(wpK[ik])
            sK, cK = math.sin(pk), math.cos(pk)
            PiTK, PiLK = pi_TL_scalar(cK)
            pP1, wpP1 = map_c(x, wx, 0.0, pk)
            pP2, wpP2 = map_c(x, wx, pk, 0.5 * PI)
            pP = np.concatenate([pP1, pP2])
            wpP = np.concatenate([wpP1, wpP2])
            PP, CTH = np.meshgrid(pP, cth, indexing='ij')
            WPP, WCTH = np.meshgrid(wpP, w_cth, indexing='ij')
            sP, cP = np.sin(PP), np.cos(PP)
            sth2 = 1.0 - CTH * CTH
            w = cK * cP + sK * sP * CTH
            PiTP, PiLP = pi_TL_from_cosPhi(cP)
            meas = (sK * sK) * (sP * sP) * WPP * WCTH
            projT = sP * sP * sth2
            projL = np.maximum(0.0, 1.0 - w * w - projT)
            trTT = 1.0 + CTH * CTH
            trTL = sth2 * cP * cP
            trLT = sth2 * (cK * cK)
            trLL = w * w + sth2 * (1.0 - cK * cK - cP * cP)
            for w_arr in (w, -w):
                jTT = J_chi(PiTK, PiTP, w_arr)
                jTL = J_chi(PiTK, PiLP, w_arr)
                jLT = J_chi(PiLK, PiTP, w_arr)
                jLL = J_chi(PiLK, PiLP, w_arr)
                t3 += 2.0 * wpk * float(np.sum(meas * (projT * (2 * jTT + jTL) + projL * (2 * jLT + jLL))))
                t4 += 2.0 * wpk * float(np.sum(meas * (trTT * jTT + trTL * jTL + trLT * jLT + trLL * jLL)))
        return 2.0 * t3, t4

    I3_36, I4_36 = calc_3_4(36)
    I3_48, I4_48 = calc_3_4(48)
    print(f"  Item 1 ([I_-2]^UV):        {I1:+.15f}  (G21: +14.85613)")
    print(f"  Item 2 ([I_ABCD-I_-2]^UV): {I2:+.15f}  (G21: +10.84411, max sub-err={max(ea,eb,eg,ed,ee,ez,eh):.1e})")
    print(f"  Item 3 (2 Delta I_A):      {I3_48:+.12f}  (|n48-n36|={abs(I3_48-I3_36):.2e}, G21: -3.71084)")
    print(f"  Item 4 (I_E):              {I4_48:+.12f}  (|n48-n36|={abs(I4_48-I4_36):.2e}, G21: -2.9229(18))")
    assert abs(I3_48 - I3_36) < 1e-10 and abs(I4_48 - I4_36) < 1e-9
    return I1, I2, I3_48, I4_48, Ig


# =============================================================================
# Pillar 3: All-Cusp-Split 4D GL Convergence for Items 5-12 & I_{F,-1}
# =============================================================================
def run_pillar_3(pool, n_workers):
    print("\n" + "=" * 78)
    print("PILLAR 3: All-Cusp-Split 4D Gauss-Legendre Convergence (Items 5-12 & I_{F,-1})")
    print("=" * 78)
    # Reference n=32 high-precision table (computed with exact same engine at n=32, nu=32):
    ref_n32 = {
        'DIF2':   +0.3056791167,
        'DIF3':   +0.0841053211,
        'I3g00':  -0.6773303634,
        'item8':  -1.3092796563,
        'item9':  +0.2024826016,
        'item10': -0.3187611906,
        'item11': -0.0818536294,
        'item12': +0.2465984518,
        'IFm1':   +0.4380450082,
    }
    g21_pub = {
        'DIF2':   '+0.285(6)',
        'DIF3':   '+0.0838(5)',
        'I3g00':  '-0.6772(12)',
        'item8':  '-1.309(2)',
        'item9':  '+0.2027(6)',
        'item10': '-0.669(2)',
        'item11': '-0.0810(7)',
        'item12': '+0.2483(14)',
        'IFm1':   '+0.4340(15)',
    }
    labels = {
        'DIF2':   'Item 5:  (1/12) Delta I_F^(2)',
        'DIF3':   'Item 6:  (1/12) Delta I_F^(3)',
        'I3g00':  'Item 7:  [I_3g^(0,0)]_111',
        'item8':  'Item 8:  2 [I_3g^(0,H)]_110',
        'item9':  'Item 9:  2 [I_3g^(0,H)]_111',
        'item10': 'Item 10: [I_4g^(H)]_11',
        'item11': 'Item 11: (1/12) Delta I_F^(1)',
        'item12': 'Item 12: (1/12) [I_F]^UV|_{p_0}',
        'IFm1':   'Pole:    I_{F,-1}',
    }

    res24 = {}
    item10_parts_24 = None
    order = ['DIF2', 'DIF3', 'I3g00', 'item8', 'item9', 'item10', 'item11', 'item12', 'IFm1']
    for mode in order:
        t0 = time.time()
        vals = {}
        for n in (16, 24):
            chunks = [c for c in np.array_split(np.arange(n), min(n_workers, n)) if len(c) > 0]
            if mode == 'item10':
                parts = sum(pool.map(_batch_item10_cusp, [(c, n, 32) for c in chunks]))
                vals[n] = float(parts[0])
                if n == 24:
                    item10_parts_24 = parts
            else:
                vals[n] = float(sum(pool.map(_batch_shortest_allcusp, [(c, n, mode, 32) for c in chunks])))
        res24[mode] = vals[24]
        d16_24 = abs(vals[24] - vals[16])
        d24_32 = abs(vals[24] - ref_n32[mode])
        print(f"  {labels[mode]:32s}  n16={vals[16]:+.9f}  n24={vals[24]:+.9f}  |24-16|={d16_24:.1e}  |24-32|={d24_32:.1e}  [G21: {g21_pub[mode]}] ({time.time()-t0:.1f}s)")
        assert d16_24 < 3e-5 and d24_32 < 1e-6

    IFm1_exact = PI * PI / 4.0 - (PI**4) / 48.0
    err_IFm1_24 = abs(res24['IFm1'] - IFm1_exact)
    err_IFm1_32 = abs(ref_n32['IFm1'] - IFm1_exact)
    print(f"\n  I_{{F,-1}} exact (pi^2/4 - pi^4/48) = {IFm1_exact:+.12f}")
    print(f"    |n24 - exact| = {err_IFm1_24:.2e},  |n32 - exact| = {err_IFm1_32:.2e} (8-digit direct HTL confirmation!)")
    assert err_IFm1_24 < 2e-7 and err_IFm1_32 < 5e-8

    print(f"\n  Item 10 ([I_{{4g}}^{{(H)}}]_{{11}}) 5-term breakdown (n=24, nu=32):")
    print(f"    KKPP={item10_parts_24[1]:+.8f}, KKeP={item10_parts_24[2]:+.8f}, KP00={item10_parts_24[3]:+.8f}, "
          f"dG000={item10_parts_24[4]:+.8f}, dG0000={item10_parts_24[5]:+.8f}")
    print(f"    -> Refutes 2103.07427 line 2480 claim that dG000 vanishes (dG000 = {item10_parts_24[4]:+.6f} != 0)!")
    assert abs(item10_parts_24[4] - (-0.048580)) < 1e-4
    return res24, ref_n32


# =============================================================================
# Pillar 4: Completely Raw 8D Cartesian Monte Carlo Check (Item 10 & Item 7)
# =============================================================================
def run_pillar_4(pool, n_workers, item10_gl, item7_gl):
    print("\n" + "=" * 78)
    print("PILLAR 4: Raw 8D Cartesian Monte Carlo Check (Zero Ward IDs, Full D(K), D(P))")
    print("=" * 78)
    t0 = time.time()
    n_tot_target = 64000
    n_per = max(n_tot_target // n_workers, 500)
    out = pool.map(_raw_8d_mc_worker, [(5000 + w, n_per) for w in range(n_workers)])
    Ntot = sum(r[4] for r in out)
    s4 = sum(r[0] for r in out)
    s4_2 = sum(r[1] for r in out)
    s7 = sum(r[2] for r in out)
    s7_2 = sum(r[3] for r in out)
    m4 = s4 / Ntot
    e4 = math.sqrt((s4_2 / Ntot - m4 * m4) / Ntot)
    m7 = s7 / Ntot
    e7 = math.sqrt((s7_2 / Ntot - m7 * m7) / Ntot)
    pull_gl = (m4 - item10_gl) / e4
    pull_g21 = (m4 - (-0.669)) / e4
    pull7 = (m7 - item7_gl) / e7
    print(f"  N = {Ntot} raw 8D Cartesian samples ({time.time()-t0:.2f}s):")
    print(f"    Item 7  ([I_3g^(0,0)]_111): {m7:+.6f} +/- {e7:.6f}  (GL={item7_gl:+.6f}, pull={pull7:+.2f} sigma)")
    print(f"    Item 10 ([I_4g^(H)]_11):    {m4:+.6f} +/- {e4:.6f}  (GL={item10_gl:+.6f}, pull={pull_gl:+.2f} sigma)")
    print(f"    Item 10 tension vs G21 (-0.669(2)): {pull_g21:+.1f} sigma!!")
    assert abs(pull_gl) < 3.0 and abs(pull7) < 3.0 and pull_g21 > 100.0


# =============================================================================
# Pillar 5: 14-Digit Mixed Sector (2307.08734) & Exact UV-IR Pole Cancellation
# =============================================================================
def run_pillar_5(I_gamma):
    print("\n" + "=" * 78)
    print("PILLAR 5: 14-Digit Mixed Sector (2307.08734) & Exact UV-IR Pole Match (2612.26762)")
    print("=" * 78)
    u32, w32 = roots_legendre(32)
    u32 = 0.5 * (u32 + 1.0)
    w32 = 0.5 * w32

    def Pi1_HTL_exp(phi):
        s, c = math.sin(phi), math.cos(phi)
        s2, c2 = s * s, c * c
        if s < 1e-4:
            p2 = phi * phi
            L = 1.0 - p2 / 3.0 - p2 * p2 / 45.0 - 2.0 * (p2**3) / 945.0
            B = 1.0 / 3.0 + (2.0 / 15.0) * p2 + (2.0 / 63.0) * p2 * p2 + (4.0 / 675.0) * (p2**3)
        else:
            L = phi * c / s
            B = (1.0 - L) / s2
        A = 1.0 - B
        if c < 0.2:
            z1, wz1 = c * u32, c * w32
            lg = math.log(0.5 / c)
            z2 = c * np.exp(lg * u32)
            wz2 = z2 * lg * w32
            omz3 = 0.5 * (u32**6)
            z3, wz3 = 1.0 - omz3, 3.0 * (u32**5) * w32
            zs = np.concatenate([z1, z2, z3])
            ws = np.concatenate([wz1, wz2, wz3])
            omz = np.concatenate([1.0 - z1, 1.0 - z2, omz3])
        else:
            z1, wz1 = 0.5 * u32, 0.5 * w32
            omz2 = 0.5 * (u32**6)
            z2, wz2 = 1.0 - omz2, 3.0 * (u32**5) * w32
            zs = np.concatenate([z1, z2])
            ws = np.concatenate([wz1, wz2])
            omz = np.concatenate([1.0 - z1, omz2])
        omz2_full = omz * (1.0 + zs)
        w1 = (2.0 * math.log(2.0) - 2.0) - np.log(omz2_full)
        w2 = 0.5 * (w1 * w1) + (PI * PI / 6.0 - 2.0)
        ker = (zs * zs) / (c2 + s2 * (zs * zs))
        H = float(np.sum(ws * w1 * ker)) if s < 1e-4 else ((2.0 - 2.0 * math.log(2.0 * s)) * L - (c / s) * cl2_scalar(2.0 * phi)) / s2
        PL2 = float(np.sum(ws * w2 * ker))
        return L, A, B, H, (0.5 * A, 0.5 * (A - H), 0.5 * (A - H - PL2)), (B, H, PL2)

    u96, w96 = roots_legendre(96)
    u96, w96 = 0.5 * (u96 + 1.0), 0.5 * w96
    s96, ws96 = _map_both_01(u96, w96)
    phis, wphis = 0.5 * PI * s96, 0.5 * PI * ws96
    m2 = 1.5 - PI * PI / 6.0

    def avg_d_012(fn):
        A0 = A1 = A2 = 0.0
        for phi, wp in zip(phis, wphis):
            f0, f1, f2 = fn(float(phi))
            sp = math.sin(float(phi))
            base = (4.0 / PI) * (sp * sp) * float(wp)
            m1 = 1.0 - 2.0 * math.log(2.0 * sp)
            A0 += base * f0
            A1 += base * (f1 + m1 * f0)
            A2 += base * (f2 + m1 * f1 + (0.5 * m1 * m1 + m2) * f0)
        return A0, A1, A2

    # 5A. Verify <Tr[Pi^2]>_d = 1 - psi(3-2e) + psi(2-e) to O(e^2)
    def fn_trPi2(phi):
        _, _, _, _, (PT0, PT1, PT2), (PL0, PL1, PL2) = Pi1_HTL_exp(phi)
        return (2 * PT0**2 + PL0**2,
                4 * PT0 * PT1 - 2 * PT0**2 + 2 * PL0 * PL1,
                2 * (PT1**2 + 2 * PT0 * PT2) - 4 * PT0 * PT1 + PL1**2 + 2 * PL0 * PL2)

    t0, t1, t2 = avg_d_012(fn_trPi2)
    e_tr0, e_tr1, e_tr2 = abs(t0 - 0.5), abs(t1 - (PI * PI - 9.0) / 6.0), abs(t2 - (3.0 * ZETA3 - 3.5))
    print(f"  [5A] <Tr[Pi^2]>_d check: e^0 err={e_tr0:.1e}, e^1 err={e_tr1:.1e}, e^2 err={e_tr2:.1e}")
    assert max(e_tr0, e_tr1, e_tr2) < 1e-13

    # 5B. Compute A_{-1}, A_0, A_1 and p^m_{-1}, p^m_0 for CA, CF, Nf at X = 1
    def pow_1me(P0, P1, P2):
        lnP = math.log(max(P0, 1e-300))
        return P0, P1 - P0 * lnP, P2 - P1 * (1.0 + lnP) + 0.5 * P0 * lnP * lnP

    res0 = {}
    for sec in ('CA', 'CF', 'Nf'):
        def fn_sec(phi):
            s, c = math.sin(phi), math.cos(phi)
            s2, c2 = s * s, c * c
            L, A, B, H, (PT0, PT1, PT2), (PL0, PL1, PL2) = Pi1_HTL_exp(phi)
            qT0, qT1, qT2 = pow_1me(PT0, PT1, PT2)
            qL0, qL1, qL2 = pow_1me(PL0, PL1, PL2)
            tT0, tT1, tT2 = 2.0 * qT0, 2.0 * qT1 - 2.0 * qT0, 2.0 * qT2 - 2.0 * qT1
            if sec == 'CA':
                MTm1, MT0, MT1 = -(11.0 / 3.0) * PT0, -(11.0 / 3.0) * PT1, -(11.0 / 3.0) * PT2
                MLm1 = -(11.0 / 3.0) * PL0
                ML0 = -(11.0 / 3.0) * PL1 + 2.0 * (1.0 - L) * B
                ML1 = -(11.0 / 3.0) * PL2 + 2.0 * ((1.0 - L) + 2.0 * s2 * H) * B
                return (tT0 * MTm1 + qL0 * MLm1,
                        tT0 * MT0 + tT1 * MTm1 + qL0 * ML0 + qL1 * MLm1,
                        tT0 * MT1 + tT1 * MT0 + tT2 * MTm1 + qL0 * ML1 + qL1 * ML0 + qL2 * MLm1)
            if sec == 'CF':
                MT0, MT1 = -2.0 * L, -2.0 * (2.0 * L - s2 * H)
                ML0, ML1 = -4.0 * (1.0 - L) * B - 2.0, -4.0 * ((1.0 - L) + 2.0 * s2 * H) * B - 4.0 * L
                return (0.0, tT0 * MT0 + qL0 * ML0, tT0 * MT1 + tT1 * MT0 + qL0 * ML1 + qL1 * ML0)
            P1T0 = (1.0 / 3.0) * (4.0 * L - A)
            P1T1 = -(1.0 / 3.0) * (0.5 * PI * PI - 6.0 * L - (c2 - 3.0 * s2) * H)
            P1L0 = (2.0 / 3.0) * (2.0 * L - B)
            P1L1 = -(1.0 / 3.0) * (2.0 + 0.5 * PI * PI - 2.0 * B - 8.0 * L + (2.0 * c2 + 6.0 * s2) * H)
            MT0, MT1 = -PT0 * P1T0, -(PT0 * P1T1 + PT1 * P1T0)
            ML0, ML1 = -PL0 * P1L0, -(PL0 * P1L1 + PL1 * P1L0)
            return (0.0, tT0 * MT0 + qL0 * ML0, tT0 * MT1 + tT1 * MT0 + qL0 * ML1 + qL1 * ML0)
        g0, g1, g2 = avg_d_012(fn_sec)
        res0[sec] = (2.0 * g0, g1, 0.5 * g2)

    l2 = math.log(2.0)
    z2 = PI * PI / 6.0
    F1 = 1.0 - 2.0 * l2
    F2 = 1.0 - 2.0 * l2 + 2.0 * l2 * l2 + PI * PI / 12.0
    pm_m1, pm_0 = {}, {}
    for sec in ('CA', 'CF', 'Nf'):
        Am1, A0, A1 = res0[sec]
        pm_m1[sec] = A0 + 0.5 * F1 * Am1
        pm_0[sec] = A1 + 0.5 * F1 * A0 + 0.25 * F2 * Am1

    print(f"  [5B] Mixed p^m_{{-1}} (X=1): CA={pm_m1['CA']:+.14f}, CF={pm_m1['CF']:+.14f}, Nf={pm_m1['Nf']:+.14f}")
    print(f"  [5B] Mixed p^m_0    (X=1): CA={pm_0['CA']:+.14f}, CF={pm_0['CF']:+.14f}, Nf={pm_0['Nf']:+.14f}")

    # 5C. Exact UV-IR pole match against 2612.26762 Eq. (415) AND derivation of Eq. (450)!
    # Exact conversion factor R(e) = 2^{8e} * [e^{gE*e} Gamma(3/2) / Gamma(3/2-e)]^2 = 1 + r1*(2e) + r2*(2e)^2 + ...
    r1 = 2.0 + 2.0 * l2
    r2 = 3.0 + 4.0 * l2 + 2.0 * l2 * l2 - 0.75 * z2
    IFm1_exact = PI * PI / 4.0 - (PI**4) / 48.0
    p_m1_G21_noF = (PI * PI / 2.0) * ((19.0 + 11.0 * PI * PI) / 72.0 - (11.0 / 6.0) * I_gamma)
    p_m1_G21_exact = p_m1_G21_noF + IFm1_exact
    ps_m1_CA_exact = (4.0 / (PI * PI)) * p_m1_G21_exact

    ph_m1_2307_CA = -(ps_m1_CA_exact + pm_m1['CA'])
    ph_m1_2612_CA_from_us = ph_m1_2307_CA + r1 * (11.0 / 6.0)
    ph_m1_2612_CA_exact = (23.0 / 6.0) * z2 - 163.0 / 36.0
    err_CA = abs(ph_m1_2612_CA_from_us - ph_m1_2612_CA_exact)
    err_CF = abs((-pm_m1['CF']) - (11.0 - 5.0 * z2))
    err_Nf = abs((-pm_m1['Nf']) - ((7.0 / 24.0) * z2 - 5.0 / 12.0))

    # Eq. (450) shift for c_0 (Nc = Nf = 3):
    ph_m2_33 = (11.0 / 6.0) * 3.0
    ph_m1_ADK_33 = ph_m1_2612_CA_exact * 3.0 + (11.0 - 5.0 * z2) * (4.0 / 3.0) + ((7.0 / 24.0) * z2 - 5.0 / 12.0) * 3.0
    shift_our = -r1 * ph_m1_ADK_33 + (r1 * r1 - r2) * ph_m2_33
    shift_ADK = 11.0 * l2 * l2 + (67.0 / 3.0) * l2 - (137.0 / 12.0) * z2 * l2 + 35.0 / 6.0 - (175.0 / 24.0) * z2
    err_eq450 = abs(shift_our - shift_ADK)
    print(f"  [5C] Exact UV-IR 1/(2e) pole match vs 2612.26762 Eq. (415):")
    print(f"       CA diff = {err_CA:.2e},  CF diff = {err_CF:.2e},  Nf diff = {err_Nf:.2e}")
    print(f"  [5C] Exact 2612.26762 Eq. (450) c_0 scheme shift derivation: diff = {err_eq450:.2e}")
    assert max(err_CA, err_CF, err_Nf, err_eq450) < 1e-13
    return pm_m1, pm_0, p_m1_G21_noF, p_m1_G21_exact


# =============================================================================
# Pillar 6: Complete Updated N^3LO Cold Dense QCD Pressure Assembly
# =============================================================================
def run_pillar_6(I1, I2, I3, I4, res24, ref_n32, pm_m1, pm_0, p_m1_G21_noF, p_m1_G21_exact):
    print("\n" + "=" * 78)
    print("PILLAR 6: Complete Updated N^3LO Cold Dense QCD Pressure Assembly")
    print("=" * 78)
    p0_G21_n24 = I1 + I2 + I3 + I4 + sum(res24[k] for k in ('DIF2', 'DIF3', 'I3g00', 'item8', 'item9', 'item10', 'item11', 'item12'))
    p0_G21_n32 = I1 + I2 + I3 + I4 + sum(ref_n32[k] for k in ('DIF2', 'DIF3', 'I3g00', 'item8', 'item9', 'item10', 'item11', 'item12'))
    assert abs(p0_G21_n24 - p0_G21_n32) < 1.5e-6

    c0_ADK = -40.854329074805696718  # 2612.26762 Eq. (450)
    Nc, Nf, dA, CA, CF = 3.0, 3.0, 8.0, 3.0, 4.0 / 3.0
    pref = 3.0 * dA / (4.0 * Nc * Nf)  # = 2/3

    def assemble(p0_G21, p_m1_G21):
        ps_m2 = (11.0 / 6.0) * CA
        ps_m1 = (4.0 / (PI * PI)) * p_m1_G21 * CA
        ps_0 = (4.0 / (PI * PI)) * p0_G21 * CA
        pm_m1_tot = pm_m1['CA'] * CA + pm_m1['CF'] * CF + pm_m1['Nf'] * Nf
        pm_0_tot = pm_0['CA'] * CA + pm_0['CF'] * CF + pm_0['Nf'] * Nf
        a32 = pref * (0.5 * ps_m2 * math.log(2.0) - 0.5 * (2.0 * ps_m1 + pm_m1_tot))
        screened = pref * (0.25 * ps_m2 * (math.log(2.0)**2)
                           - 0.5 * (2.0 * ps_m1 + pm_m1_tot) * math.log(2.0)
                           + ps_0 + pm_0_tot)
        a36 = screened + pref * c0_ADK
        return a32, (Nf**2) * a32, screened, a36, (Nf**2) * a36

    # Check reproduction of 2307.08734 and 2612.26762 Table II with old G21 inputs
    a32_old, _, scr_old, _, _ = assemble(17.150, p_m1_G21_noF + 0.4340)
    a32_adk, P0ln_adk, scr_adk, a36_adk, P0_adk = assemble(17.150, p_m1_G21_exact)
    a32_new, P0ln_new, scr_new, a36_new, P0_new = assemble(p0_G21_n32, p_m1_G21_exact)

    # Check unequal-mu log coefficients in 2612.26762 Table II:
    P2_ln_exact = (2.0 / 3.0) * P0ln_new + 6.5
    P3_ln_exact = -2.0 / 3.0
    assert abs(scr_old - 5.1342) < 3e-4 and abs(a32_old - (-6.5968)) < 1e-4
    assert abs(P0ln_adk - (-59.40019)) < 1e-5 and abs(P0_adk - (-198.94)) < 2e-3
    assert abs(P2_ln_exact - (-33.10013)) < 1e-5

    dP0 = P0_new - P0_adk
    dP2 = (2.0 / 3.0) * dP0

    # General (Nc, Nf) decomposition of a_{3,2} and screened part of a_{3,6} (2307.08734 Table II):
    l2 = math.log(2.0)
    ps_m2_CA = 11.0 / 6.0
    ps_m1_CA = (4.0 / (PI * PI)) * p_m1_G21_exact
    ps_0_CA = (4.0 / (PI * PI)) * p0_G21_n32
    def _decomp(fCA, fCF, fNf):
        return 0.75 * fNf, 0.75 * (fCA + 0.5 * fCF), -0.375 * fCF
    a32_gen = _decomp(0.5 * ps_m2_CA * l2 - ps_m1_CA - 0.5 * pm_m1['CA'], -0.5 * pm_m1['CF'], -0.5 * pm_m1['Nf'])
    a36_gen = _decomp(0.25 * ps_m2_CA * l2 * l2 - (ps_m1_CA + 0.5 * pm_m1['CA']) * l2 + ps_0_CA + pm_0['CA'],
                      -0.5 * pm_m1['CF'] * l2 + pm_0['CF'],
                      -0.5 * pm_m1['Nf'] * l2 + pm_0['Nf'])
    assert abs(8.0 * (a32_gen[0] / 3.0 + a32_gen[1] / 3.0 + a32_gen[2] / 27.0) - a32_new) < 1e-12
    assert abs(8.0 * (a36_gen[0] / 3.0 + a36_gen[1] / 3.0 + a36_gen[2] / 27.0) - scr_new) < 1e-12

    print(f"  Soft p_{{-1}}^{{G21}} (exact):       {p_m1_G21_exact:.12f}  | p^s_{{-1}}/C_A = {ps_m1_CA:.12f}")
    print(f"  Soft p_0^{{G21}} (n=24 / n=32):   {p0_G21_n24:.8f} / {p0_G21_n32:.8f}  (G21: 17.150(7), shift={p0_G21_n32-17.150:+.6f}, +52.6 sigma)")
    print(f"  Soft p_0^s / C_A:               {ps_0_CA:.8f}  (G21/G23: 6.9508(28))")
    print(f"  General (Nc,Nf) a_{{3,2}}/d_A:   {a32_gen[0]:+.10f}/Nc {a32_gen[1]:+.10f}/Nf {a32_gen[2]:+.10f}/(Nc^2 Nf)")
    print(f"  General (Nc,Nf) a_{{3,6}}^s/d_A: {a36_gen[0]:+.10f}/Nc {a36_gen[1]:+.10f}/Nf {a36_gen[2]:+.10f}/(Nc^2 Nf)")
    print(f"  PC-4633 screened const (X=1):   {scr_new:+.8f}  (2307.08734: +5.1342(48), shift={scr_new-5.1342:+.6f})")
    print(f"  a_{{3,2}} / P_0|_{{a^3 ln(3a)}}:      {a32_new:+.10f} / {P0ln_new:+.10f}  (2612.26762 Tab II: -59.40019)")
    print(f"  P_2|_{{a^3 ln(3a)}} / P_3|_{{ln}}:   {P2_ln_exact:+.10f} / {P3_ln_exact:+.10f}  (2612.26762 Tab II: -33.10013, -2/3)")
    print(f"  a_{{3,6}} = c_{{3,0}}(X=1):          {a36_new:+.8f}")
    print(f"  COMPLETE P_0|_{{a^3}} (Nc=Nf=3):   {P0_new:+.8f} +/- 0.00004  (2612.26762 Tab II: -198.94(5), shift={dP0:+.6f}, +53.7 sigma)")
    print(f"  Unequal-mu Delta P_2|_{{a^3}}:     {dP2:+.8f}  (shifts 2612.26762 Tab II -138.92(3) -> {-138.92+dP2:+.4f}, +59.7 sigma)")


def main():
    t_start = time.time()
    n_workers = min(os.cpu_count() or 1, 32)
    print(f"Running PC-4633 complete verification suite (workers={n_workers})...")
    run_pillar_1()
    I1, I2, I3, I4, I_gamma = run_pillar_2()
    with mp.Pool(n_workers) as pool:
        res24, ref_n32 = run_pillar_3(pool, n_workers)
        run_pillar_4(pool, n_workers, res24['item10'], res24['I3g00'])
    pm_m1, pm_0, p_m1_G21_noF, p_m1_G21_exact = run_pillar_5(I_gamma)
    run_pillar_6(I1, I2, I3, I4, res24, ref_n32, pm_m1, pm_0, p_m1_G21_noF, p_m1_G21_exact)
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - t_start:.2f}s!")
    print("=" * 78)


if __name__ == '__main__':
    main()
