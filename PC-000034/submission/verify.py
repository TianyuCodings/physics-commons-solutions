#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000034 (Revised):
Exact 4D covariant phase space, bifurcation-surface vs finite-V integrability,
direct metric-computed Kerr vorticity monotonicity threshold (|a|/M = 1/sqrt(2)),
enstrophy Casimir C_2(M,J), and noncompact su(N,N) representation-theoretic checks
on exact Ricci-flat 4D Kerr and Schwarzschild black holes (without dimensional reduction).

Dependencies: Python 3 standard library + numpy + scipy only.
Run with: python3 -W error /workspace/submission/PC-000034/verify.py
"""

import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq, minimize_scalar

# ==============================================================================
# 1. EXACT RICCI-FLAT 4D KERR METRIC IN SMOOTH KRUSKAL-COMOVING COORDINATES
#    Coordinates x^a = (U, V, theta, phi), G = 1, standard Boyer-Lindquist spin
#    orientation J = M * a >= 0.
# ==============================================================================

def kerr_exact_metric(U, V, th, M=1.0, a=0.6):
    """Exact 4D Ricci-flat Kerr (or Schwarzschild for a=0) metric in smooth
    Kruskal-comoving coordinates (U, V, theta, phi) covering H^+, H^-, and B."""
    rp = M + np.sqrt(M**2 - a**2)
    rm = M - np.sqrt(M**2 - a**2)
    kap = (rp - rm) / (2.0 * (rp**2 + a**2))
    OmH = a / (rp**2 + a**2)
    p = (rm**2 + a**2) / (rp**2 + a**2)

    target = -U * V
    r = rp + target
    for _ in range(35):
        s = (r - rm) / (rp - rm)
        ex = np.exp(2.0 * kap * (r - rp))
        G = (s**(-p)) * ex
        F = (r - rp) * G
        dF = G * 2.0 * kap * (r**2 + a**2) / (r - rm)
        dr = (target - F) / dF
        r = r + dr
        if abs(dr) < 1e-15:
            break

    s = (r - rm) / (rp - rm)
    G = (s**(-p)) * np.exp(2.0 * kap * (r - rp))
    Sig = r**2 + (a * np.cos(th))**2
    s2 = np.sin(th)**2
    Del = (r - rp) * (r - rm)

    gtp_over_dr = (a * (r**2 + a**2) * (r + rp) / (rp**2 + a**2)
                   + a * (r - rm) * (1.0 - a**2 * s2 / (rp**2 + a**2))) * s2 / Sig
    gtt_over_dr = -(a**2 * s2 * (r + rp) / (rp**2 + a**2)
                    + (r - rm) * (1.0 - a**2 * s2 / (rp**2 + a**2))) / Sig + OmH * gtp_over_dr

    R0 = rp**2 + a**2
    dr_m = rp - rm
    x = r - rp
    Sig0 = R0 - a**2 * s2
    B = (2.0 * rp + x) * (2.0 * R0 + x * (2.0 * rp + x))
    C = (2.0 * rp + x) * (2.0 * Sig0 + x * (2.0 * rp + x))
    P_over_x = ((-(dr_m + x) * (Sig0**2) * B
                 + ((r**2 + a**2)**2) * a**2 * s2 * ((2.0 * rp + x)**2)) / (R0**2)
                + (dr_m + x) * C)
    denom = 4.0 * (kap**2) * G * Sig * ((r**2 + a**2)**2)
    c12_over_dr = P_over_x / denom

    c1 = gtt_over_dr / (4.0 * kap**2 * G)
    c2 = Sig * (r - rm) / (4.0 * kap**2 * G * (r**2 + a**2)**2)

    g = np.zeros((4, 4), dtype=np.complex128)
    g[0, 0] = (V**2) * c12_over_dr / G
    g[1, 1] = (U**2) * c12_over_dr / G
    g[0, 1] = g[1, 0] = c1 - c2
    g[0, 3] = g[3, 0] = +V * gtp_over_dr / (2.0 * kap * G)
    g[1, 3] = g[3, 1] = -U * gtp_over_dr / (2.0 * kap * G)
    g[2, 2] = Sig
    g[3, 3] = ((r**2 + a**2)**2 - a**2 * Del * s2) * s2 / Sig
    return g


def exact_kerr_jet(U, V, th, M=1.0, a=0.6, h=1e-4):
    """4th-order central-difference 2-jet (g, dg, ddg) of exact 4D Kerr metric."""
    g0 = kerr_exact_metric(U, V, th, M, a)
    dg = np.zeros((4, 4, 4), dtype=np.complex128)
    ddg = np.zeros((4, 4, 4, 4), dtype=np.complex128)
    for m in (0, 1, 2):
        d = [0.0, 0.0, 0.0]
        d[m] = h
        gp1 = kerr_exact_metric(U + d[0], V + d[1], th + d[2], M, a)
        gm1 = kerr_exact_metric(U - d[0], V - d[1], th - d[2], M, a)
        gp2 = kerr_exact_metric(U + 2*d[0], V + 2*d[1], th + 2*d[2], M, a)
        gm2 = kerr_exact_metric(U - 2*d[0], V - 2*d[1], th - 2*d[2], M, a)
        dg[m] = (-gp2 + 8.0*gp1 - 8.0*gm1 + gm2) / (12.0 * h)
        ddg[m, m] = (-gp2 + 16.0*gp1 - 30.0*g0 + 16.0*gm1 - gm2) / (12.0 * h**2)
    for m in (0, 1, 2):
        for n in range(m + 1, 3):
            dm = [0.0, 0.0, 0.0]
            dn = [0.0, 0.0, 0.0]
            dm[m] = h
            dn[n] = h
            gpp = kerr_exact_metric(U + dm[0] + dn[0], V + dm[1] + dn[1], th + dm[2] + dn[2], M, a)
            gpm = kerr_exact_metric(U + dm[0] - dn[0], V + dm[1] - dn[1], th + dm[2] - dn[2], M, a)
            gmp = kerr_exact_metric(U - dm[0] + dn[0], V - dm[1] + dn[1], th - dm[2] + dn[2], M, a)
            gmm = kerr_exact_metric(U - dm[0] - dn[0], V - dm[1] - dn[1], th - dm[2] - dn[2], M, a)
            ddg[m, n] = ddg[n, m] = (gpp - gpm - gmp + gmm) / (4.0 * h**2)
    return g0, dg, ddg


def riemann_and_ricci(g, dg, ddg):
    """Exact Riemann tensor R^a_{bcd}, lowered R_{abcd}, and Ricci tensor R_{bd}."""
    ginv = np.linalg.inv(g)
    dginv = -np.einsum('ae,mef,fb->mab', ginv, dg, ginv)
    Gam = 0.5 * (np.einsum('ad,bdc->abc', ginv, dg)
                 + np.einsum('ad,cbd->abc', ginv, dg)
                 - np.einsum('ad,dbc->abc', ginv, dg))
    dGam = 0.5 * (
        np.einsum('mad,bdc->mabc', dginv, dg) + np.einsum('ad,mbdc->mabc', ginv, ddg)
        + np.einsum('mad,cbd->mabc', dginv, dg) + np.einsum('ad,mcbd->mabc', ginv, ddg)
        - np.einsum('mad,dbc->mabc', dginv, dg) - np.einsum('ad,mdbc->mabc', ginv, ddg)
    )
    R_up = (np.einsum('cabd->abcd', dGam) - np.einsum('dabc->abcd', dGam)
            + np.einsum('ace,ebd->abcd', Gam, Gam) - np.einsum('ade,ebc->abcd', Gam, Gam))
    R_dn = np.einsum('ae,ebcd->abcd', g, R_up)
    Ric = np.einsum('abad->bd', R_up)
    return R_dn, Ric


# ==============================================================================
# 2. EXACT 2-JETS OF NEAR-HORIZON VIRASORO VECTOR FIELDS & COVARIANT PHASE SPACE
# ==============================================================================

def vec_jet_R(n, U, V, ph, al, bal):
    """Exact 2-jet (v^a, d_m v^a, d_m d_k v^a) of right-moving Virasoro vector xi_n."""
    p, q = 1j * n / al, 1j * n
    A0 = -bal * (al + 1j * n) / (al + bal)
    A1 = +al * (bal - 1j * n) / (al + bal)
    A3 = (al + 1j * n) / (al + bal)
    f = (V**p) * np.exp(q * ph)
    v = np.zeros(4, dtype=np.complex128)
    dv = np.zeros((4, 4), dtype=np.complex128)
    ddv = np.zeros((4, 4, 4), dtype=np.complex128)
    v[0], v[1], v[3] = A0 * U * f, A1 * V * f, A3 * f
    dv[0, 0], dv[1, 0], dv[3, 0] = A0 * f, A0 * U * (p / V) * f, A0 * U * q * f
    dv[1, 1], dv[3, 1] = A1 * (p + 1.0) * f, A1 * V * q * f
    dv[1, 3], dv[3, 3] = A3 * (p / V) * f, A3 * q * f
    ddv[0, 1, 0] = ddv[1, 0, 0] = A0 * (p / V) * f
    ddv[0, 3, 0] = ddv[3, 0, 0] = A0 * q * f
    ddv[1, 1, 0] = A0 * U * (p * (p - 1.0) / V**2) * f
    ddv[1, 3, 0] = ddv[3, 1, 0] = A0 * U * (p * q / V) * f
    ddv[3, 3, 0] = A0 * U * (q**2) * f
    ddv[1, 1, 1] = A1 * ((p + 1.0) * p / V) * f
    ddv[1, 3, 1] = ddv[3, 1, 1] = A1 * (p + 1.0) * q * f
    ddv[3, 3, 1] = A1 * V * (q**2) * f
    ddv[1, 1, 3] = A3 * (p * (p - 1.0) / V**2) * f
    ddv[1, 3, 3] = ddv[3, 1, 3] = A3 * (p * q / V) * f
    ddv[3, 3, 3] = A3 * (q**2) * f
    return v, dv, ddv


def vec_jet_L(n, U, V, ph, al, bal):
    """Exact 2-jet (v^a, d_m v^a, d_m d_k v^a) of left-moving Virasoro vector bar_xi_n."""
    p, q = -1j * n / bal, -1j * n
    A0 = -bal * (al + 1j * n) / (al + bal)
    A1 = +al * (bal - 1j * n) / (al + bal)
    A3 = (-bal + 1j * n) / (al + bal)
    f = ((-U)**p) * np.exp(q * ph)
    v = np.zeros(4, dtype=np.complex128)
    dv = np.zeros((4, 4), dtype=np.complex128)
    ddv = np.zeros((4, 4, 4), dtype=np.complex128)
    v[0], v[1], v[3] = A0 * U * f, A1 * V * f, A3 * f
    dv[0, 0], dv[3, 0] = A0 * (p + 1.0) * f, A0 * U * q * f
    dv[0, 1], dv[1, 1], dv[3, 1] = A1 * V * (p / U) * f, A1 * f, A1 * V * q * f
    dv[0, 3], dv[3, 3] = A3 * (p / U) * f, A3 * q * f
    ddv[0, 0, 0] = A0 * ((p + 1.0) * p / U) * f
    ddv[0, 3, 0] = ddv[3, 0, 0] = A0 * (p + 1.0) * q * f
    ddv[3, 3, 0] = A0 * U * (q**2) * f
    ddv[0, 0, 1] = A1 * V * (p * (p - 1.0) / U**2) * f
    ddv[0, 1, 1] = ddv[1, 0, 1] = A1 * (p / U) * f
    ddv[0, 3, 1] = ddv[3, 0, 1] = A1 * V * (p * q / U) * f
    ddv[1, 3, 1] = ddv[3, 1, 1] = A1 * q * f
    ddv[3, 3, 1] = A1 * V * (q**2) * f
    ddv[0, 0, 3] = A3 * (p * (p - 1.0) / U**2) * f
    ddv[0, 3, 3] = ddv[3, 0, 3] = A3 * (p * q / U) * f
    ddv[3, 3, 3] = A3 * (q**2) * f
    return v, dv, ddv


def lie_metric_jet(g, dg, ddg, v, dv, ddv):
    """Exact 1-jet (h_{ab}, d_m h_{ab}) of Lie derivative L_v g_{ab}."""
    h = np.einsum('c,cab->ab', v, dg) + np.einsum('cb,ac->ab', g, dv) + np.einsum('ac,bc->ab', g, dv)
    dh = (np.einsum('mc,cab->mab', dv, dg) + np.einsum('c,mcab->mab', v, ddg)
          + np.einsum('mcb,ac->mab', dg, dv) + np.einsum('cb,mac->mab', g, ddv)
          + np.einsum('mac,bc->mab', dg, dv) + np.einsum('ac,mbc->mab', g, ddv))
    return h, dh


def k_IW_exact(g, dg, v, dv, h, dh):
    """Exact 4D Iyer-Wald 2-form density (dQ_v - i_v theta)_{th,ph} on S = const(U,V)."""
    ginv = np.linalg.inv(g)
    sng = np.sqrt(-np.linalg.det(g))
    Gam = 0.5 * (np.einsum('ad,bdc->abc', ginv, dg)
                 + np.einsum('ad,cbd->abc', ginv, dg)
                 - np.einsum('ad,dbc->abc', ginv, dg))
    nab_v = dv + np.einsum('bcd,d->cb', Gam, v)
    nab_up_v = np.einsum('ac,cb->ab', ginv, nab_v)
    F_up = nab_up_v - nab_up_v.T
    nab_h = dh - np.einsum('dca,db->cab', Gam, h) - np.einsum('dcb,ad->cab', Gam, h)
    dGam = 0.5 * (np.einsum('be,ced->bcd', ginv, nab_h)
                  + np.einsum('be,dce->bcd', ginv, nab_h)
                  - np.einsum('be,ecd->bcd', ginv, nab_h))
    h_up = np.einsum('ae,cf,ef->ac', ginv, ginv, h)
    tr_h = np.einsum('ef,ef->', ginv, h)
    d_nab_up_v = -np.einsum('ac,cb->ab', h_up, nab_v) + np.einsum('ac,bcd,d->ab', ginv, dGam, v)
    dF_up = d_nab_up_v - d_nab_up_v.T
    dQ_23 = -(1.0 / (16.0 * np.pi)) * sng * (0.5 * tr_h * F_up[0, 1] + dF_up[0, 1])
    th_vec = (1.0 / (16.0 * np.pi)) * (np.einsum('ac,bd,bcd->a', ginv, ginv, nab_h)
                                       - np.einsum('ab,cd,bcd->a', ginv, ginv, nab_h))
    it_23 = (th_vec[0] * v[1] - th_vec[1] * v[0]) * sng
    return dQ_23, it_23, dQ_23 - it_23


def symplectic_W(g, dg, h1, dh1, h2, dh2):
    """Exact 4D Lee-Wald / Burnett-Wald symplectic current density W^a = sqrt(-g) omega^a."""
    ginv = np.linalg.inv(g)
    sng = np.sqrt(-np.linalg.det(g))
    Gam = 0.5 * (np.einsum('ad,bdc->abc', ginv, dg)
                 + np.einsum('ad,cbd->abc', ginv, dg)
                 - np.einsum('ad,dbc->abc', ginv, dg))
    nh1 = dh1 - np.einsum('dca,db->cab', Gam, h1) - np.einsum('dcb,ad->cab', Gam, h1)
    nh2 = dh2 - np.einsum('dca,db->cab', Gam, h2) - np.einsum('dcb,ad->cab', Gam, h2)

    def P_contract(hA, nhB):
        t1 = np.einsum('ae,fb,cd,bc,def->a', ginv, ginv, ginv, hA, nhB)
        t2 = -0.5 * np.einsum('ad,be,fc,bc,def->a', ginv, ginv, ginv, hA, nhB)
        t3 = -0.5 * np.einsum('ab,cd,ef,bc,def->a', ginv, ginv, ginv, hA, nhB)
        t4 = -0.5 * np.einsum('bc,ae,fd,bc,def->a', ginv, ginv, ginv, hA, nhB)
        t5 = +0.5 * np.einsum('bc,ad,ef,bc,def->a', ginv, ginv, ginv, hA, nhB)
        return (sng / (16.0 * np.pi)) * (t1 + t2 + t3 + t4 + t5)

    return P_contract(h2, nh1) - P_contract(h1, nh2)


def symplectic_W_alt(g, dg, h1, dh1, h2, dh2):
    """Independent evaluation of Lee-Wald current via delta_1(sqrt(-g) theta^a(h2)) - (1<->2)."""
    def sng_theta(gm, dgm, hm, dhm):
        gi = np.linalg.inv(gm)
        sng = np.sqrt(-np.linalg.det(gm))
        Gam = 0.5 * (np.einsum('ad,bdc->abc', gi, dgm)
                     + np.einsum('ad,cbd->abc', gi, dgm)
                     - np.einsum('ad,dbc->abc', gi, dgm))
        nh = dhm - np.einsum('dca,db->cab', Gam, hm) - np.einsum('dcb,ad->cab', Gam, hm)
        th = (1.0 / (16.0 * np.pi)) * (np.einsum('ac,bd,bcd->a', gi, gi, nh)
                                       - np.einsum('ab,cd,bcd->a', gi, gi, nh))
        return sng * th

    t1 = 2e-4 / max(1.0, np.max(np.abs(h1)), np.max(np.abs(dh1)))
    t2 = 2e-4 / max(1.0, np.max(np.abs(h2)), np.max(np.abs(dh2)))
    d1 = (-sng_theta(g+2*t1*h1, dg+2*t1*dh1, h2, dh2) + 8*sng_theta(g+t1*h1, dg+t1*dh1, h2, dh2)
          - 8*sng_theta(g-t1*h1, dg-t1*dh1, h2, dh2) + sng_theta(g-2*t1*h1, dg-2*t1*dh1, h2, dh2)) / (12*t1)
    d2 = (-sng_theta(g+2*t2*h2, dg+2*t2*dh2, h1, dh1) + 8*sng_theta(g+t2*h2, dg+t2*dh2, h1, dh1)
          - 8*sng_theta(g-t2*h2, dg-t2*dh2, h1, dh1) + sng_theta(g-2*t2*h2, dg-2*t2*dh2, h1, dh1)) / (12*t2)
    return d1 - d2


def null_frame_S(g, frame='H+'):
    """Construct exact null covector frame (l_a, n_a) with fixed l_a = dU (H+) or dV (H-),
    l^a n_a = -1, n^a n_a = 0."""
    ginv = np.linalg.inv(g)
    if frame == 'H+':
        l_dn = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.complex128)
        e_dn = np.array([0.0, 1.0, 0.0, 0.0], dtype=np.complex128)
    else:
        l_dn = np.array([0.0, 1.0, 0.0, 0.0], dtype=np.complex128)
        e_dn = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.complex128)
    l_up = ginv @ l_dn
    e_up = ginv @ e_dn
    c_n = -1.0 / (l_up @ e_dn)
    A_q = l_dn @ l_up
    B_q = 2.0 * c_n * (l_up @ e_dn)
    C_q = (c_n**2) * (e_dn @ e_up)
    if abs(A_q) < 1e-18:
        c_l = -C_q / B_q
    else:
        r1 = (-B_q + np.sqrt(B_q**2 - 4.0 * A_q * C_q)) / (2.0 * A_q)
        r2 = (-B_q - np.sqrt(B_q**2 - 4.0 * A_q * C_q)) / (2.0 * A_q)
        c_l = r1 if abs(r1) < abs(r2) else r2
    n_dn = c_n * e_dn + c_l * l_dn
    n_up = ginv @ n_dn
    return l_dn, l_up, n_dn, n_up, e_dn


def alpha_X0_exact(g, dg, v_xi, h, frame='H+'):
    """HHPS (1810.01847) Wald-Zoupas counterterm 2-form density (i_xi (*X^(0)))_{th,ph}
    on S = const(U,V), with X^(0)_a = -2 h_{ab} varpi^b."""
    ginv = np.linalg.inv(g)
    sng = np.sqrt(-np.linalg.det(g))
    Gam = 0.5 * (np.einsum('ad,bdc->abc', ginv, dg)
                 + np.einsum('ad,cbd->abc', ginv, dg)
                 - np.einsum('ad,dbc->abc', ginv, dg))
    l_dn, l_up, n_dn, n_up, _ = null_frame_S(g, frame)
    q_mix = np.eye(4, dtype=np.complex128) + np.outer(l_dn, n_up) + np.outer(n_dn, l_up)
    nab_l = -np.einsum('dcb,d->cb', Gam, l_dn)
    varpi_dn = -np.einsum('ac,b,cb->a', q_mix, n_up, nab_l)
    varpi_up = ginv @ varpi_dn
    X_dn = -2.0 * np.einsum('ab,b->a', h, varpi_up)
    X_up = ginv @ X_dn
    return (1.0 / (16.0 * np.pi)) * (X_up[0] * v_xi[1] - X_up[1] * v_xi[0]) * sng


def dX0_4th(g, dg, v_xi, h1, dh1, h2, dh2, frame='H+'):
    """4th-order centered variation delta_1 alpha_X0(h2) - delta_2 alpha_X0(h1)."""
    t1 = 2e-4 / max(1.0, np.max(np.abs(h1)), np.max(np.abs(dh1)))
    t2 = 2e-4 / max(1.0, np.max(np.abs(h2)), np.max(np.abs(dh2)))
    d1 = (-alpha_X0_exact(g+2*t1*h1, dg+2*t1*dh1, v_xi, h2, frame)
          + 8*alpha_X0_exact(g+t1*h1, dg+t1*dh1, v_xi, h2, frame)
          - 8*alpha_X0_exact(g-t1*h1, dg-t1*dh1, v_xi, h2, frame)
          + alpha_X0_exact(g-2*t1*h1, dg-2*t1*dh1, v_xi, h2, frame)) / (12*t1)
    d2 = (-alpha_X0_exact(g+2*t2*h2, dg+2*t2*dh2, v_xi, h1, frame)
          + 8*alpha_X0_exact(g+t2*h2, dg+t2*dh2, v_xi, h1, frame)
          - 8*alpha_X0_exact(g-t2*h2, dg-t2*dh2, v_xi, h1, frame)
          + alpha_X0_exact(g-2*t2*h2, dg-2*t2*dh2, v_xi, h1, frame)) / (12*t2)
    return d1 - d2


def dbeta_exact_analytic(g, h1, h2, frame='H+'):
    """Exact analytical variation delta(beta)(h1, h2) of the Harlow-Wu / CS (2009.10739)
    null corner 2-form beta = (1/(16 pi G)) (2 delta mu - (l^a n^b delta g_{ab}) mu).
    Zero finite-difference approximation."""
    ginv = np.linalg.inv(g)
    mu = np.sqrt(g[2, 2]*g[3, 3] - g[2, 3]*g[3, 2])
    l_dn, l_up, n_dn, n_up, e_dn = null_frame_S(g, frame)
    q_sub_inv = np.linalg.inv(g[2:4, 2:4])

    def var_ln_mu(h):
        h_up = ginv @ h @ ginv
        M2 = np.array([[l_up @ e_dn, l_up @ l_dn],
                       [2.0 * (n_up @ e_dn), 2.0 * (n_up @ l_dn)]], dtype=np.complex128)
        rhs = np.array([l_dn @ h_up @ n_dn, n_dn @ h_up @ n_dn], dtype=np.complex128)
        dcn, dcl = np.linalg.solve(M2, rhs)
        dn_dn = dcn * e_dn + dcl * l_dn
        dl_up = -h_up @ l_dn
        dn_up = -h_up @ n_dn + ginv @ dn_dn
        dmu_over_mu = 0.5 * np.einsum('AB,AB->', q_sub_inv, h[2:4, 2:4])
        return (np.outer(dl_up, n_up) + np.outer(l_up, dn_up)
                + dmu_over_mu * np.outer(l_up, n_up)) * mu

    t1 = np.einsum('ab,ab->', var_ln_mu(h1), h2)
    t2 = np.einsum('ab,ab->', var_ln_mu(h2), h1)
    return -(1.0 / (16.0 * np.pi)) * (t1 - t2)


# ==============================================================================
# 3. DIRECT METRIC-COMPUTED KERR VORTICITY EVALUATORS (NO HARDCODED POLYNOMIAL)
# ==============================================================================

def kerr_Pphi_from_metric(th, M=1.0, a=0.6, h=1e-4):
    """Hajicek twist 1-form P_phi(theta) = (d_V g_{U phi} - d_U g_{V phi})/(-g_{UV})|_B
    computed directly from the exact 4D Kerr metric."""
    g, dg, _ = exact_kerr_jet(0.0, 0.0, th, M, a, h=h)
    return float(((dg[1, 0, 3] - dg[0, 1, 3]) / (-g[0, 1])).real)


def kerr_vorticity_from_Pphi(th, M=1.0, a=0.6, hth=1e-5):
    """Dressed vorticity w_bar(theta) = (1 / mu_th) dP_phi/dtheta differentiated directly
    from the exact 4D Kerr metric's Hajicek 1-form P_phi(theta) at B."""
    g0 = kerr_exact_metric(0.0, 0.0, th, M, a)
    mu = float(np.sqrt(g0[2, 2] * g0[3, 3]).real)
    dP = (-kerr_Pphi_from_metric(th + 2*hth, M, a)
          + 8.0 * kerr_Pphi_from_metric(th + hth, M, a)
          - 8.0 * kerr_Pphi_from_metric(th - hth, M, a)
          + kerr_Pphi_from_metric(th - 2*hth, M, a)) / (12.0 * hth)
    return dP / mu


def kerr_vorticity_from_riemann(th, M=1.0, a=0.6, h=2e-4):
    """Dressed vorticity w_bar(theta) = -(2 / g_{UV}) R^{MTW}_{0123} / mu
    computed directly from the exact 4D Kerr Riemann tensor at B."""
    g, dg, ddg = exact_kerr_jet(0.0, 0.0, th, M, a, h=h)
    R_dn, _ = riemann_and_ricci(g, dg, ddg)
    mu = float(np.sqrt(g[2, 2] * g[3, 3]).real)
    return float((-(2.0 / g[0, 1]) * R_dn[0, 1, 2, 3]).real) / mu


def kerr_dw_du_direct(th, M=1.0, a=0.6, hth=2e-4, source='riemann'):
    """Direct numerical derivative dw_bar/du = -(1/sin th) dw_bar/dtheta of the
    metric-computed Kerr vorticity w_bar(theta)."""
    fn = kerr_vorticity_from_riemann if source == 'riemann' else kerr_vorticity_from_Pphi
    dw_dth = (fn(th + hth, M, a) - fn(th - hth, M, a)) / (2.0 * hth)
    return -dw_dth / np.sin(th)


def kerr_dw_du_pole_direct(a, M=1.0, source='riemann'):
    """Extract dw_bar/du at the north pole u = cos(theta) -> 1 directly from the
    metric-computed Kerr vorticity w_bar(theta) by quadratic interpolation in (u - 1)
    at three small polar angles (no hardcoded polynomial)."""
    fn = kerr_vorticity_from_riemann if source == 'riemann' else kerr_vorticity_from_Pphi
    angles = (0.01, 0.02, 0.03)
    us = np.cos(angles)
    ws = np.array([fn(t, M, a) for t in angles])
    V_mat = np.column_stack([np.ones(3), us - 1.0, (us - 1.0)**2])
    coeffs = np.linalg.solve(V_mat, ws)
    return float(coeffs[1])


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================

def main():
    t0 = time.time()
    nodes, weights = leggauss(32)
    ths = 0.5 * np.pi * (nodes + 1.0)
    wts = 0.5 * np.pi * weights

    print("======================================================================")
    print("CHECK 0: EXACT RICCI-FLAT 4D KERR & SCHWARZSCHILD METRIC VERIFICATION")
    print("======================================================================")
    for a_val in (0.0, 0.3, 0.6, 0.95):
        M_val = 1.0
        rp = M_val + np.sqrt(M_val**2 - a_val**2)
        rm = M_val - np.sqrt(M_val**2 - a_val**2)
        max_ric = 0.0
        for (U_pt, V_pt, th_pt) in [(-0.05, 0.07, 0.7), (0.0, 0.0, 1.1), (0.0, 0.2, 0.9)]:
            g, dg, ddg = exact_kerr_jet(U_pt, V_pt, th_pt, M_val, a_val, h=2e-4)
            _, Ric = riemann_and_ricci(g, dg, ddg)
            max_ric = max(max_ric, float(np.max(np.abs(Ric))))
        assert max_ric < 1e-6, f"Ricci-flatness failed: {max_ric}"
        A_num = 0.0
        J_num = 0.0
        max_P_err = 0.0
        for th, w in zip(ths, wts):
            g, dg, _ = exact_kerr_jet(0.0, 0.0, th, M_val, a_val)
            mu = float(np.sqrt(g[2, 2]*g[3, 3]).real)
            P_num = float(((dg[1, 0, 3] - dg[0, 1, 3]) / (-g[0, 1])).real)
            Sig = rp**2 + (a_val * np.cos(th))**2
            P_ex = a_val * (np.sin(th)**2) * (2*rp*(rp**2 + a_val**2) + (rp - rm)*Sig) / (Sig**2)
            max_P_err = max(max_P_err, abs(P_num - P_ex))
            A_num += 2.0 * np.pi * w * mu
            J_num += 2.0 * np.pi * w * mu * P_num / (16.0 * np.pi)
        A_ex = 4.0 * np.pi * (rp**2 + a_val**2)
        J_ex = M_val * a_val
        assert abs(A_num - A_ex) < 1e-12
        assert abs(J_num - J_ex) < 1e-12
        assert max_P_err < 1e-12
        print(f"  a/M={a_val:.2f}: max|R_ab|={max_ric:.2e}, |A-A_ex|={abs(A_num-A_ex):.1e}, "
              f"|J-J_ex|={abs(J_num-J_ex):.1e}, max|P_phi-P_ex|={max_P_err:.1e}  [PASS]")

    al_t, bal_t = 1.3, 1.7
    U_t, V_t, ph_t = -0.04, 0.05, 0.3
    for m, n in [(1, 2), (2, -1), (1, -1)]:
        v1, dv1, _ = vec_jet_R(m, U_t, V_t, ph_t, al_t, bal_t)
        v2, dv2, _ = vec_jet_R(n, U_t, V_t, ph_t, al_t, bal_t)
        v12, _, _ = vec_jet_R(m + n, U_t, V_t, ph_t, al_t, bal_t)
        assert np.max(np.abs((v1 @ dv2 - v2 @ dv1) - 1j*(n - m)*v12)) < 1e-13
        b1, db1, _ = vec_jet_L(m, U_t, V_t, ph_t, al_t, bal_t)
        b2, db2, _ = vec_jet_L(n, U_t, V_t, ph_t, al_t, bal_t)
        b12, _, _ = vec_jet_L(m + n, U_t, V_t, ph_t, al_t, bal_t)
        assert np.max(np.abs((b1 @ db2 - b2 @ db1) - 1j*(n - m)*b12)) < 1e-13
        assert np.max(np.abs(v1 @ db2 - b2 @ dv1)) < 1e-13
    print("  Witt x Witt Lie algebra closure & [xi_m, bar_xi_n]=0: max err < 1e-13  [PASS]")

    print("\n======================================================================")
    print("CHECK 1 (THEOREM 1): EXACT 4D LEFT-RIGHT SYMPLECTIC NON-COMMUTATIVITY,")
    print("         O(eps^2) CONVERGENCE, HHPS X^(0) FAILURE & HARLOW-WU d(beta)")
    print("======================================================================")
    for a_val in (0.0, 0.3, 0.6, 0.95):
        M_val = 1.0
        rp = M_val + np.sqrt(M_val**2 - a_val**2)
        rm = M_val - np.sqrt(M_val**2 - a_val**2)
        A_bh = 4.0 * np.pi * (rp**2 + a_val**2)
        J_bh = M_val * a_val
        if a_val == 0.0:
            al, bal = 1.3, 0.7
            label = "Schwarzschild (al=1.3, bal=0.7)"
        else:
            al, bal = (rp - rm) / (2.0 * a_val), (rp + rm) / (2.0 * a_val)
            label = f"Kerr HHPS (a/M={a_val:.2f})"
        cR_ex = 24.0 / ((al + bal)**2) * (bal * A_bh / (8.0 * np.pi) - J_bh)
        cL_ex = 24.0 / ((al + bal)**2) * (al * A_bh / (8.0 * np.pi) + J_bh)
        if a_val > 0.0:
            assert abs((cR_ex - cL_ex) / 24.0 - (-J_bh * rm / rp)) < 1e-13
            assert abs(cR_ex + cL_ex - 24.0 * J_bh) < 1e-12
        RL1_ex = 1j * ((cR_ex - cL_ex) / 24.0) * 1 * (1 - 1j*al) * (1 + 1j*bal)
        X1_ex = -1j * (J_bh / ((al + bal)**2)) * 1 * (1 - 1j*al) * (1 + 1j*bal)
        dBp1_ex = -(A_bh / (8.0 * np.pi)) * 1 * (1 - 1j*al) * (1 + 1j*bal) / ((al + bal)**2)

        errs_IW = []
        for eps in (1e-2, 3e-3, 1e-3):
            U0, V0 = -eps, eps
            ph1 = (V0**(1j / al)) * ((-U0)**(-1j / bal))
            iw_a, xrl_a, xlr_a, xlr_sw_a, dbp_a, dbm_a = [], [], [], [], [], []
            for th in ths:
                g, dg, ddg = exact_kerr_jet(U0, V0, th, M_val, a_val)
                vR, dvR, ddvR = vec_jet_R(1, U0, V0, 0.0, al, bal)
                vL, dvL, ddvL = vec_jet_L(1, U0, V0, 0.0, al, bal)
                hR, dhR = lie_metric_jet(g, dg, ddg, vR, dvR, ddvR)
                hL, dhL = lie_metric_jet(g, dg, ddg, vL, dvL, ddvL)
                iw_a.append(k_IW_exact(g, dg, vR, dvR, hL, dhL)[2])
                xrl_a.append(alpha_X0_exact(g, dg, vR, hL, 'H+'))
                xlr_a.append(alpha_X0_exact(g, dg, vL, hR, 'H+'))
                xlr_sw_a.append(alpha_X0_exact(g, dg, vL, hR, 'H-'))
                dbp_a.append(-dbeta_exact_analytic(g, hR, hL, 'H+'))
                dbm_a.append(-dbeta_exact_analytic(g, hR, hL, 'H-'))
            IW = 2.0 * np.pi * np.sum(wts * np.array(iw_a)) / ph1
            XRL = 2.0 * np.pi * np.sum(wts * np.array(xrl_a)) / ph1
            XLR = 2.0 * np.pi * np.sum(wts * np.array(xlr_a)) / ph1
            XLR_sw = 2.0 * np.pi * np.sum(wts * np.array(xlr_sw_a)) / ph1
            dBp = 2.0 * np.pi * np.sum(wts * np.array(dbp_a)) / ph1
            dBm = 2.0 * np.pi * np.sum(wts * np.array(dbm_a)) / ph1
            errs_IW.append(abs(IW - RL1_ex))
            if eps == 1e-3:
                assert abs(IW - RL1_ex) < 5e-6
                assert abs(XRL - X1_ex) < 5e-6
                assert abs(XRL - XLR) < 5e-6
                assert abs(XLR_sw + XRL) < 5e-6
                assert abs(dBp - dBp1_ex) < 1e-5
                assert abs(dBp + dBm) < 1e-5
                if a_val > 0.0:
                    assert abs((IW + XRL) - 2.0 * RL1_ex) < 1e-5
                    assert abs((IW + XRL - XLR_sw) - 3.0 * RL1_ex) < 1e-5
        conv_ratio = errs_IW[0] / errs_IW[2]
        assert abs(conv_ratio - 100.0) < 1.0, f"O(eps^2) scaling failed: {conv_ratio}"
        print(f"  {label:32s}: err(1e-3)={errs_IW[2]:.2e}, err(1e-2)/err(1e-3)={conv_ratio:.2f} (exact 100), "
              f"|XRL-XLR|={abs(XRL-XLR):.2e}, |dBp-ex|={abs(dBp-dBp1_ex):.2e}  [PASS]")

    a_val = 0.6; rp = 1.8; rm = 0.2; A_bh = 4.0*np.pi*(rp**2 + a_val**2); J_bh = 0.6
    al_hhps, bal_hhps = (rp - rm)/(2*a_val), (rp + rm)/(2*a_val)
    U0, V0 = -1e-3, 1e-3
    brR, brR_hhps, brL = [], [], []
    for m in (1, 2):
        r_a, rx_a, l_a = [], [], []
        for th in ths:
            g, dg, ddg = exact_kerr_jet(U0, V0, th, 1.0, a_val)
            vR, dvR, _ = vec_jet_R(m, U0, V0, 0.0, al_hhps, bal_hhps)
            vRm, dvRm, ddvRm = vec_jet_R(-m, U0, V0, 0.0, al_hhps, bal_hhps)
            hRm, dhRm = lie_metric_jet(g, dg, ddg, vRm, dvRm, ddvRm)
            iw_v = k_IW_exact(g, dg, vR, dvR, hRm, dhRm)[2]
            x_v = alpha_X0_exact(g, dg, vR, hRm, 'H+')
            r_a.append(iw_v); rx_a.append(iw_v + x_v)
            vL, dvL, _ = vec_jet_L(m, U0, V0, 0.0, al_hhps, bal_hhps)
            vLm, dvLm, ddvLm = vec_jet_L(-m, U0, V0, 0.0, al_hhps, bal_hhps)
            hLm, dhLm = lie_metric_jet(g, dg, ddg, vLm, dvLm, ddvLm)
            l_a.append(k_IW_exact(g, dg, vL, dvL, hLm, dhLm)[2])
        brR.append(2.0 * np.pi * np.sum(wts * np.array(r_a)))
        brR_hhps.append(2.0 * np.pi * np.sum(wts * np.array(rx_a)))
        brL.append(2.0 * np.pi * np.sum(wts * np.array(l_a)))
    cR_num = -2.0 * (brR[1].imag - 2.0 * brR[0].imag)
    cL_num = -2.0 * (brL[1].imag - 2.0 * brL[0].imag)
    cR_hhps_num = -2.0 * (brR_hhps[1].imag - 2.0 * brR_hhps[0].imag)
    assert abs(cR_num - 24.0 * J_bh * al_hhps / (al_hhps + bal_hhps)) < 1e-3
    assert abs(cL_num - 24.0 * J_bh * bal_hhps / (al_hhps + bal_hhps)) < 1e-3
    assert abs(cR_hhps_num - 12.0 * J_bh) < 1e-3

    ph2 = (V0**(2j / al_hhps)) * ((-U0)**(-2j / bal_hhps))
    iw2_a, x2_a, x2l_a, db2_a = [], [], [], []
    for th in ths:
        g, dg, ddg = exact_kerr_jet(U0, V0, th, 1.0, a_val)
        vR, dvR, ddvR = vec_jet_R(2, U0, V0, 0.0, al_hhps, bal_hhps)
        vL, dvL, ddvL = vec_jet_L(2, U0, V0, 0.0, al_hhps, bal_hhps)
        hR, dhR = lie_metric_jet(g, dg, ddg, vR, dvR, ddvR)
        hL, dhL = lie_metric_jet(g, dg, ddg, vL, dvL, ddvL)
        iw2_a.append(k_IW_exact(g, dg, vR, dvR, hL, dhL)[2])
        x2_a.append(alpha_X0_exact(g, dg, vR, hL, 'H+'))
        x2l_a.append(alpha_X0_exact(g, dg, vL, hR, 'H+'))
        db2_a.append(-dbeta_exact_analytic(g, hR, hL, 'H+'))
    IW2 = 2.0 * np.pi * np.sum(wts * np.array(iw2_a)) / ph2
    X2 = 2.0 * np.pi * np.sum(wts * np.array(x2_a)) / ph2
    X2l = 2.0 * np.pi * np.sum(wts * np.array(x2l_a)) / ph2
    dB2 = 2.0 * np.pi * np.sum(wts * np.array(db2_a)) / ph2
    RL2_ex = 1j * (-J_bh * rm / rp) * 2 * (2 - 1j*al_hhps) * (2 + 1j*bal_hhps)
    X2_ex = -1j * (J_bh / ((al_hhps + bal_hhps)**2)) * 2 * (2 - 1j*al_hhps) * (2 + 1j*bal_hhps)
    dB2_ex = -(A_bh / (8.0 * np.pi)) * 4 * (2 - 1j*al_hhps) * (2 + 1j*bal_hhps) / ((al_hhps + bal_hhps)**2)
    assert abs(IW2 - RL2_ex) < 2e-5 and abs(X2 - X2_ex) < 2e-5 and abs(X2 - X2l) < 2e-5
    assert abs(dB2 - dB2_ex) < 2e-5
    print(f"  Exact Kerr a=0.6 central charges: cR^IW={cR_num:.5f} (ex 6.4), cL^IW={cL_num:.5f} (ex 8.0), "
          f"cR^HHPS={cR_hhps_num:.5f} (ex 12J=7.2)  [PASS]")
    print(f"  Exact Kerr a=0.6 m=2 RL scaling:  |IW2-ex|={abs(IW2-RL2_ex):.2e}, |X2-ex|={abs(X2-X2_ex):.2e}, "
          f"|dB2-ex|={abs(dB2-dB2_ex):.2e}  [PASS]")

    for M_val, a_val, al_c, bal_c, tag in [
        (1.0, 0.0, 1.0, 1.0, "Schwarzschild al=bal=1"),
        (1.0, 0.6, 1.5, 1.5 + 16.0*np.pi*0.6/(4.0*np.pi*(1.8**2 + 0.6**2)), "Kerr a=0.6 IW-commuting"),
    ]:
        rp = M_val + np.sqrt(M_val**2 - a_val**2)
        A_bh = 4.0 * np.pi * (rp**2 + a_val**2)
        ph1 = (V0**(1j / al_c)) * ((-U0)**(-1j / bal_c))
        iw_loc, dbp_loc = [], []
        for th in ths:
            g, dg, ddg = exact_kerr_jet(U0, V0, th, M_val, a_val)
            vR, dvR, ddvR = vec_jet_R(1, U0, V0, 0.0, al_c, bal_c)
            vL, dvL, ddvL = vec_jet_L(1, U0, V0, 0.0, al_c, bal_c)
            hR, _ = lie_metric_jet(g, dg, ddg, vR, dvR, ddvR)
            hL, dhL = lie_metric_jet(g, dg, ddg, vL, dvL, ddvL)
            iw_loc.append(k_IW_exact(g, dg, vR, dvR, hL, dhL)[2] / ph1)
            dbp_loc.append(-dbeta_exact_analytic(g, hR, hL, 'H+') / ph1)
        IW_comm = 2.0 * np.pi * np.sum(wts * np.array(iw_loc))
        HW_comm = 2.0 * np.pi * np.sum(wts * np.array(dbp_loc))
        HW_ex = -(A_bh / (8.0 * np.pi)) * 1 * (1 - 1j*al_c) * (1 + 1j*bal_c) / ((al_c + bal_c)**2)
        assert abs(IW_comm) < 5e-6 and abs(HW_comm - HW_ex) < 1e-5 and abs(HW_comm) > 0.5
        if a_val > 0.0:
            assert np.max(np.abs(iw_loc)) > 1e-2
            assert np.min(np.imag(iw_loc)) < -1e-2 and np.max(np.imag(iw_loc)) > 5e-3
        print(f"  {tag:24s}: |IW_RL|={abs(IW_comm):.2e}, max|IW_loc|={np.max(np.abs(iw_loc)):.4f}, "
              f"HW(-int dbeta)={HW_comm:+.6f} (ex {HW_ex:+.6f})  [PASS]")

    print("\n======================================================================")
    print("CHECK 2 (THEOREM 2): CHEN CONTRADICTION, BIFURCATION-SURFACE O(V^0)")
    print("         OBSTRUCTIONS, O(V)->0 VANISHING OF GRAVITON SHEARS AT B,")
    print("         AND FIXED-J MASS VARIATION OBSTRUCTION")
    print("======================================================================")
    g0, dg0, ddg0 = exact_kerr_jet(0.0, 0.2, 0.8, 1.0, 0.6)
    v1, dv1, ddv1 = vec_jet_R(1, 0.0, 0.2, 0.0, 1.5, 1.5 + 2.0/3.0)
    v2, dv2, ddv2 = vec_jet_R(-2, 0.0, 0.2, 0.0, 1.5, 1.5 + 2.0/3.0)
    h1, dh1 = lie_metric_jet(g0, dg0, ddg0, v1, dv1, ddv1)
    h2, dh2 = lie_metric_jet(g0, dg0, ddg0, v2, dv2, ddv2)
    W_err = np.max(np.abs(symplectic_W(g0, dg0, h1, dh1, h2, dh2)
                          - symplectic_W_alt(g0, dg0, h1, dh1, h2, dh2)))
    assert W_err < 1e-10
    print(f"  Lee-Wald current two independent evaluators: max diff = {W_err:.2e}  [PASS]")

    # Chen (2009.11273) eq. (4.26) violation within Virasoro sector:
    M_val, a_val = 1.0, 0.6; rp = 1.8; rm = 0.2
    kap = (rp - rm) / (2.0 * (rp**2 + a_val**2))
    A_bh = 4.0 * np.pi * (rp**2 + a_val**2); J_bh = 0.6
    al_c = 1.5; bal_c = al_c + 16.0 * np.pi * J_bh / A_bh
    V0 = 0.2
    for p in (1, 2, 3):
        O_arr = []
        for th in ths:
            g, dg, ddg = exact_kerr_jet(0.0, V0, th, M_val, a_val)
            vp, dvp, ddvp = vec_jet_R(p, 0.0, V0, 0.0, al_c, bal_c)
            hp, dhp = lie_metric_jet(g, dg, ddg, vp, dvp, ddvp)
            ginv = np.linalg.inv(g)
            Gam = 0.5 * (np.einsum('ad,bdc->abc', ginv, dg)
                         + np.einsum('ad,cbd->abc', ginv, dg)
                         - np.einsum('ad,dbc->abc', ginv, dg))
            l_up = np.array([0.0, kap * V0, 0.0, 0.0], dtype=np.complex128)
            bl_dn = np.array([0.0, 1.0 / (kap * V0), 0.0, 0.0], dtype=np.complex128)
            dbl_dn = np.zeros((4, 4), dtype=np.complex128)
            dbl_dn[1, 1] = -1.0 / (kap * V0**2)
            nab_bl = dbl_dn - np.einsum('dcb,d->cb', Gam, bl_dn)
            om_phi = -np.einsum('c,cb->b', l_up, nab_bl)[3]
            dl_phi = -(kap * V0 / g[3, 3]) * hp[1, 3]
            nhp = dhp - np.einsum('dca,db->cab', Gam, hp) - np.einsum('dcb,ad->cab', Gam, hp)
            dGam = 0.5 * (np.einsum('be,ced->bcd', ginv, nhp)
                          + np.einsum('be,dce->bcd', ginv, nhp)
                          - np.einsum('be,ecd->bcd', ginv, nhp))
            dkap = bl_dn[1] * (np.einsum('a,ac,c->', l_up, dGam[1], l_up)
                               + 2.0 * l_up[1] * Gam[1, 1, 3] * dl_phi)
            tr_dq = hp[2, 2] / g[2, 2] + hp[3, 3] / g[3, 3]
            O_eta = -om_phi * dl_phi + dkap - 0.5 * (dkap + 0.5 * kap * tr_dq)
            O_arr.append(np.sqrt(g[2, 2] * g[3, 3]) * O_eta)
        I_O = np.sum(wts * np.array(O_arr)) / (V0**(1j * p / al_c))
        ex_O = (kap * (p**2) * (al_c + 1j * p) / (2.0 * al_c * (al_c + bal_c))) * (A_bh / (2.0 * np.pi))
        assert abs(I_O - ex_O) < 1e-8 and abs(I_O) > 0.2
    print("  Chen (2009.11273) eq. (4.26) violation p=1,2,3: |I_O - ex_O| < 1e-8 (nonzero O(p^2,p^3))  [PASS]")

    # Perturbation builders parameterized by (U_pt, V_pt):
    def p_vir(p_m, al_u, bal_u):
        def fn(g, dg, ddg, U_pt, V_pt, th):
            v, dv, ddv = vec_jet_R(p_m, U_pt, V_pt, 0.0, al_u, bal_u)
            return lie_metric_jet(g, dg, ddg, v, dv, ddv)
        return fn

    def p_shear(kV, nph, off_diag=False, kU=0.0):
        def fn(g, dg, ddg, U_pt, V_pt, th):
            s2 = np.sin(th)**2; ds2 = 2.0 * np.sin(th) * np.cos(th)
            ex = np.exp(1j * kV * V_pt + 1j * kU * U_pt)
            amp = s2 * ex
            h = np.zeros((4, 4), dtype=np.complex128); dh = np.zeros((4, 4, 4), dtype=np.complex128)
            if not off_diag:
                h[2, 2], h[3, 3] = +g[2, 2] * amp, -g[3, 3] * amp
                dh[0, 2, 2], dh[0, 3, 3] = +g[2, 2] * (1j*kU) * amp, -g[3, 3] * (1j*kU) * amp
                dh[1, 2, 2], dh[1, 3, 3] = +g[2, 2] * (1j*kV) * amp, -g[3, 3] * (1j*kV) * amp
                dh[2, 2, 2] = +(dg[2, 2, 2]*s2 + g[2, 2]*ds2) * ex
                dh[2, 3, 3] = -(dg[2, 3, 3]*s2 + g[3, 3]*ds2) * ex
                dh[3, 2, 2], dh[3, 3, 3] = +g[2, 2] * (1j*nph) * amp, -g[3, 3] * (1j*nph) * amp
            else:
                sq = np.sqrt(g[2, 2] * g[3, 3])
                dsq = 0.5 * (dg[2, 2, 2]*g[3, 3] + g[2, 2]*dg[2, 3, 3]) / sq
                h[2, 3] = h[3, 2] = sq * amp
                dh[0, 2, 3] = dh[0, 3, 2] = sq * (1j*kU) * amp
                dh[1, 2, 3] = dh[1, 3, 2] = sq * (1j*kV) * amp
                dh[2, 2, 3] = dh[2, 3, 2] = (dsq*s2 + sq*ds2) * ex
                dh[3, 2, 3] = dh[3, 3, 2] = sq * (1j*nph) * amp
            return h, dh
        return fn

    def p_boost_ST(nph):
        def fn(g, dg, ddg, U_pt, V_pt, th):
            s2 = np.sin(th)**2; ds2 = 2.0*np.sin(th)*np.cos(th); dds2 = 2.0*(np.cos(th)**2 - np.sin(th)**2)
            v = np.zeros(4, dtype=np.complex128); dv = np.zeros((4, 4), dtype=np.complex128); ddv = np.zeros((4, 4, 4), dtype=np.complex128)
            v[0] = -U_pt * s2; v[1] = V_pt * s2
            dv[0, 0], dv[2, 0], dv[3, 0] = -s2, -U_pt * ds2, -1j*nph*U_pt*s2
            dv[1, 1], dv[2, 1], dv[3, 1] = s2, V_pt * ds2, 1j*nph*V_pt*s2
            ddv[0, 2, 0] = ddv[2, 0, 0] = -ds2
            ddv[0, 3, 0] = ddv[3, 0, 0] = -1j*nph*s2
            ddv[2, 2, 0] = -U_pt * dds2
            ddv[2, 3, 0] = ddv[3, 2, 0] = -1j*nph*U_pt*ds2
            ddv[3, 3, 0] = +(nph**2) * U_pt * s2
            ddv[1, 2, 1] = ddv[2, 1, 1] = ds2
            ddv[1, 3, 1] = ddv[3, 1, 1] = 1j*nph*s2
            ddv[2, 2, 1] = V_pt * dds2
            ddv[2, 3, 1] = ddv[3, 2, 1] = 1j*nph*V_pt*ds2
            ddv[3, 3, 1] = -(nph**2) * V_pt * s2
            return lie_metric_jet(g, dg, ddg, v, dv, ddv)
        return fn

    def p_affine_ST(nph):
        def fn(g, dg, ddg, U_pt, V_pt, th):
            s2 = np.sin(th)**2; ds2 = 2.0*np.sin(th)*np.cos(th); dds2 = 2.0*(np.cos(th)**2 - np.sin(th)**2)
            v = np.zeros(4, dtype=np.complex128); dv = np.zeros((4, 4), dtype=np.complex128); ddv = np.zeros((4, 4, 4), dtype=np.complex128)
            v[1] = s2; dv[2, 1] = ds2; dv[3, 1] = 1j*nph*s2
            ddv[2, 2, 1] = dds2; ddv[2, 3, 1] = ddv[3, 2, 1] = 1j*nph*ds2; ddv[3, 3, 1] = -(nph**2)*s2
            return lie_metric_jet(g, dg, ddg, v, dv, ddv)
        return fn

    def p_area(nph, add_UV_onshell=False):
        def fn(g, dg, ddg, U_pt, V_pt, th):
            s2 = np.sin(th)**2; ds2 = 2.0*np.sin(th)*np.cos(th)
            h = np.zeros((4, 4), dtype=np.complex128); dh = np.zeros((4, 4, 4), dtype=np.complex128)
            h[2, 2], h[3, 3] = g[2, 2]*s2, g[3, 3]*s2
            dh[2, 2, 2], dh[2, 3, 3] = dg[2, 2, 2]*s2 + g[2, 2]*ds2, dg[2, 3, 3]*s2 + g[3, 3]*ds2
            dh[3, 2, 2], dh[3, 3, 3] = 1j*nph*g[2, 2]*s2, 1j*nph*g[3, 3]*s2
            if add_UV_onshell:
                # Arbitrary O(UV) on-shell completion terms at U=0: h_ex = 0, d_U h_ex = V_pt * C_{ab}
                dh[0, 0, 1] = dh[0, 1, 0] = V_pt * 3.7 * g[0, 1]
                dh[0, 2, 2] = V_pt * (-2.1) * g[2, 2]
                dh[0, 3, 3] = V_pt * 1.9 * g[3, 3]
                dh[0, 2, 3] = dh[0, 3, 2] = V_pt * 0.8j * np.sqrt(g[2, 2]*g[3, 3])
            return h, dh
        return fn

    def eval_curls(fn1, fn2, U_pt=0.0, V_pt=0.2, M_u=1.0, a_u=0.6, al_u=al_c, bal_u=bal_c, m_u=1):
        iw_a, x0_a = [], []
        for th in ths:
            g, dg, ddg = exact_kerr_jet(U_pt, V_pt, th, M_u, a_u)
            vm, _, _ = vec_jet_R(m_u, U_pt, V_pt, 0.0, al_u, bal_u)
            h1, dh1 = fn1(g, dg, ddg, U_pt, V_pt, th)
            h2, dh2 = fn2(g, dg, ddg, U_pt, V_pt, th)
            W = symplectic_W(g, dg, h1, dh1, h2, dh2)
            iw_a.append(-(W[0]*vm[1] - W[1]*vm[0]))
            x0_a.append(dX0_4th(g, dg, vm, h1, dh1, h2, dh2, 'H+'))
        return 2.0*np.pi*np.sum(wts*np.array(iw_a)), 2.0*np.pi*np.sum(wts*np.array(x0_a))

    # Vanishing curls: pure Virasoro & Virasoro + affine ST
    cIW_vv, cX_vv = eval_curls(p_vir(1, al_c, bal_c), p_vir(-2, al_c, bal_c), 0.0, V0)
    assert abs(cIW_vv) < 1e-8 and abs(cX_vv) < 1e-8
    cIW_aff, cX_aff = eval_curls(p_vir(1, al_c, bal_c), p_affine_ST(-2), 0.0, V0)
    assert abs(cIW_aff) < 1e-8 and abs(cX_aff) < 1e-8
    print(f"  Pure Virasoro curl:                 |I^IW|={abs(cIW_vv):.1e}, |I^HHPS|={abs(cIW_vv+cX_vv):.1e}  [PASS]")
    print(f"  Virasoro + Affine ST curl:          |I^IW|={abs(cIW_aff):.1e}, |I^HHPS|={abs(cIW_aff+cX_aff):.1e}  [PASS]")

    # --- BIFURCATION-SURFACE O(V^0) = O(eps^0) OBSTRUCTION 1: Virasoro + Boost ST ---
    # Exact closed form: I^IW = -I^X0 = p(m+p)(al+ip)(bal-im)/(8 pi (al+bal)^2) * V^{i(m+p)/al} * int(s mu)
    int_s_mu_06 = 2.0 * np.pi * (rp**2 + a_val**2) * (4.0 / 3.0)
    for V_test in (0.2, 0.02, 0.002):
        cIW_b, cX_b = eval_curls(p_vir(1, al_c, bal_c), p_boost_ST(-2), 0.0, V_test)
        ex_b = (1 * 2 * (al_c + 1j) * (bal_c - 1j) / (8.0*np.pi*(al_c + bal_c)**2)) * (V_test**(2j/al_c)) * int_s_mu_06
        assert abs(cIW_b - ex_b) < 1e-9 and abs(cIW_b + cX_b) < 1e-9
    cIW_be, cX_be = eval_curls(p_vir(1, al_c, bal_c), p_boost_ST(-2), -2e-3, 2e-3)
    ex_be = (1 * 2 * (al_c + 1j) * (bal_c - 1j) / (8.0*np.pi*(al_c + bal_c)**2)) * ((2e-3)**(2j/al_c)) * int_s_mu_06
    assert abs(cIW_be - ex_be) < 5e-4 and abs(cIW_be + cX_be) < 5e-4
    print(f"  Virasoro + Boost ST (O(V^0) at B):  |I^IW-ex|<1e-9 (|I^IW|={abs(ex_b):.4f}), |I^HHPS|<1e-9  [PASS]")

    # --- BIFURCATION-SURFACE O(V^0) = O(eps^0) OBSTRUCTION 2: Virasoro + Conformal Area (Master Formula) ---
    # Exact closed form surviving at B (both V->0 on H^+ and eps->0 on S_eps):
    #   I^HHPS_{xi_m}(xi_p, delta_psi) = p(p-ial)(m+ibal)(m+p+2ibal)/(al+bal)^2 * V^{i(m+p)/al} * (1/(16 pi)) int s mu
    #   I^X0_{xi_m}(xi_p, delta_psi)   = +(ip/al) A1(m) A3(p) * V^{i(m+p)/al} * (1/(16 pi)) int s P_phi mu
    for a_u in (0.0, 0.3, 0.6, 0.9):
        rp_u = 1.0 + np.sqrt(1.0 - a_u**2); rm_u = 1.0 - np.sqrt(1.0 - a_u**2)
        al_u, bal_u = (1.3, 0.7) if a_u == 0.0 else ((rp_u - rm_u)/(2*a_u), (rp_u + rm_u)/(2*a_u))
        int_s_mu = 2.0 * np.pi * (rp_u**2 + a_u**2) * (4.0 / 3.0)
        int_s_P = 0.0
        for th, w in zip(ths, wts):
            gB, dgB, _ = exact_kerr_jet(0.0, 0.0, th, 1.0, a_u)
            muB = float(np.sqrt(gB[2, 2]*gB[3, 3]).real)
            P_ph = float(((dgB[1, 0, 3] - dgB[0, 1, 3]) / (-gB[0, 1])).real)
            int_s_P += 2.0 * np.pi * w * (np.sin(th)**2) * P_ph * muB
        max_e_H = 0.0
        for m_u, p_u in [(1, 1), (1, 2), (2, -1)]:
            n_u = -(m_u + p_u)
            for V_test in (0.2, 0.002):
                cIW_a, cX_a = eval_curls(p_vir(p_u, al_u, bal_u), p_area(n_u), 0.0, V_test, 1.0, a_u, al_u, bal_u, m_u)
                ph = V_test**(1j*(m_u + p_u)/al_u)
                A1_m = al_u*(bal_u - 1j*m_u)/(al_u + bal_u)
                A3_p = (al_u + 1j*p_u)/(al_u + bal_u)
                ex_X0 = +(1j*p_u/al_u) * A1_m * A3_p * ph * (int_s_P / (16.0*np.pi))
                ex_HHPS = (p_u*(p_u - 1j*al_u)*(m_u + 1j*bal_u)*(m_u + p_u + 2j*bal_u) / ((al_u + bal_u)**2)) * ph * (int_s_mu / (16.0*np.pi))
                max_e_H = max(max_e_H, abs((cIW_a + cX_a) - ex_HHPS), abs(cX_a - ex_X0))
                assert abs(ex_HHPS) > 0.1
        # Verify on S_eps convergence as eps -> 0 (ratio err(2e-2)/err(2e-3) ~ 100) AND on-shell O(UV) invariance:
        e_eps = []
        for ep in (2e-2, 2e-3):
            cIW_e, cX_e = eval_curls(p_vir(1, al_u, bal_u), p_area(-2), -ep, ep, 1.0, a_u, al_u, bal_u, 1)
            ph = ep**(2j/al_u)
            ex_HHPS = (1*(1 - 1j*al_u)*(1 + 1j*bal_u)*(2 + 2j*bal_u) / ((al_u + bal_u)**2)) * ph * (int_s_mu / (16.0*np.pi))
            e_eps.append(abs((cIW_e + cX_e) - ex_HHPS))
        assert max_e_H < 1e-9 and abs(e_eps[0]/e_eps[1] - 100.0) < 1.0
        # Verify O(UV) on-shell completion changes H^+ curl by identically 0:
        cIW_0, cX_0 = eval_curls(p_vir(1, al_u, bal_u), p_area(-2, False), 0.0, 2e-3, 1.0, a_u, al_u, bal_u, 1)
        cIW_uv, cX_uv = eval_curls(p_vir(1, al_u, bal_u), p_area(-2, True), 0.0, 2e-3, 1.0, a_u, al_u, bal_u, 1)
        assert abs(cIW_0 - cIW_uv) < 1e-15 and abs(cX_0 - cX_uv) < 1e-15
        print(f"  Vir + Conformal area at B (a/M={a_u:.1f}): max|err|_H+={max_e_H:.2e}, "
              f"S_eps O(eps^2) rat={e_eps[0]/e_eps[1]:.1f}, O(UV) diff=0  [PASS]")

    # --- GRAVITON-SHEAR CURLS: NONZERO AT FINITE V > 0, EXACTLY O(V) -> 0 AT BIFURCATION SURFACE B ---
    k1, k2 = 1.0, -0.3
    A1_m_c = al_c * (bal_c - 1j) / (al_c + bal_c)
    A3_p_c = (al_c + 1j) / (al_c + bal_c)
    A1_m_h = al_hhps * (bal_hhps - 1j) / (al_hhps + bal_hhps)
    A3_p_h = (al_hhps + 1j) / (al_hhps + bal_hhps)

    rr_mags, vr_hhps_mags, vr_iw_mags = [], [], []
    for V_test in (0.2, 0.02, 0.002):
        # 2 smooth radiative graviton shears on Kerr HHPS:
        cIW_rr, cX_rr = eval_curls(p_shear(k1, 1), p_shear(k2, -2), 0.0, V_test, 1.0, a_val, al_hhps, bal_hhps, 1)
        vm1_h = A1_m_h * V_test * (V_test**(1j / al_hhps))
        ex_rr = -(1.0/(16*np.pi)) * vm1_h * 1j*(k1 - k2) * np.exp(1j*(k1+k2)*V_test) * (2*np.pi*(rp**2+a_val**2)) * (16.0/15.0)
        assert abs(cIW_rr - ex_rr) < 1e-9 and abs(cX_rr) < 1e-12
        rr_mags.append(abs(cIW_rr))
        # Virasoro + 1 smooth radiative graviton shear on Kerr HHPS:
        cIW_vr, cX_vr = eval_curls(p_vir(1, al_hhps, bal_hhps), p_shear(1.0, -2), 0.0, V_test, 1.0, a_val, al_hhps, bal_hhps, 1)
        ex_spin2 = +(1.0/(16*np.pi)) * vm1_h * (1.0 * 1 * A3_p_h * (V_test**(1j/al_hhps)) * np.exp(1j*V_test)) * (2*np.pi*(rp**2+a_val**2)) * (4.0/3.0)
        assert abs((cIW_vr + cX_vr) - ex_spin2) < 1e-9
        vr_iw_mags.append(abs(cIW_vr))
        vr_hhps_mags.append(abs(cIW_vr + cX_vr))
    # Verify exact linear O(V) -> 0 vanishing at B (factor of 10.000 per decade of V):
    assert abs(rr_mags[0]/rr_mags[1] - 10.0) < 1e-6 and abs(rr_mags[1]/rr_mags[2] - 10.0) < 1e-6
    assert abs(vr_hhps_mags[0]/vr_hhps_mags[1] - 10.0) < 1e-6 and abs(vr_hhps_mags[1]/vr_hhps_mags[2] - 10.0) < 1e-6
    assert abs(vr_iw_mags[0]/vr_iw_mags[1] - 10.0) < 1e-6 and abs(vr_iw_mags[1]/vr_iw_mags[2] - 10.0) < 1e-6
    # Verify same O(eps) -> 0 vanishing on S_eps = {-eps, +eps} for both diagonal and off-diagonal, kV and kU shears:
    for tag_sh, f_sh in [
        ("diag kV=1,kU=0", p_shear(1.0, -2, False, 0.0)),
        ("diag kV=0,kU=0 (static traceless)", p_shear(0.0, -2, False, 0.0)),
        ("offd kV=1,kU=0.7", p_shear(1.0, -2, True, 0.7)),
        ("diag kV=1,kU=0.7", p_shear(1.0, -2, False, 0.7)),
    ]:
        iw1, x1 = eval_curls(p_vir(1, al_hhps, bal_hhps), f_sh, -2e-2, 2e-2, 1.0, a_val, al_hhps, bal_hhps, 1)
        iw2, x2 = eval_curls(p_vir(1, al_hhps, bal_hhps), f_sh, -2e-3, 2e-3, 1.0, a_val, al_hhps, bal_hhps, 1)
        assert abs(iw2 + x2) < 1e-3 and abs(iw2) < 1e-3
        if abs(iw2 + x2) > 1e-7:
            assert abs(iw1 + x1) / abs(iw2 + x2) > 9.0  # at least O(eps) decay to 0!
    # Also verify Virasoro + 1 shear at finite V=0.2 on CS-commuting Kerr and Schwarzschild:
    cIW_vrc, cX_vrc = eval_curls(p_vir(1, al_c, bal_c), p_shear(1.0, -2), 0.0, V0, 1.0, a_val, al_c, bal_c, 1)
    ex_spin2_c = +(1.0/(16*np.pi)) * (A1_m_c*V0*(V0**(1j/al_c))) * (A3_p_c*(V0**(1j/al_c))*np.exp(1j*V0)) * (2*np.pi*(rp**2+a_val**2)) * (4.0/3.0)
    assert abs((cIW_vrc + cX_vrc) - ex_spin2_c) < 1e-9
    cIW_vrs, cX_vrs = eval_curls(p_vir(1, 1.0, 1.0), p_shear(1.0, -2), 0.0, V0, 1.0, 0.0, 1.0, 1.0, 1)
    ex_spin2_s = +(1.0/(16*np.pi)) * (0.5*(1-1j)*V0*(V0**1j)) * (0.5*(1+1j)*(V0**1j)*np.exp(1j*V0)) * (8.0*np.pi) * (4.0/3.0)
    assert abs(cIW_vrs - ex_spin2_s) < 1e-9 and abs(cX_vrs) < 1e-14
    print(f"  2 Graviton shears (V=0.2,0.02,0.002): {rr_mags[0]:.4f} -> {rr_mags[1]:.5f} -> {rr_mags[2]:.6f} (exact O(V)->0 at B)  [PASS]")
    print(f"  Vir + 1 Shear HHPS (V=0.2,0.02,2e-3): {vr_hhps_mags[0]:.4f} -> {vr_hhps_mags[1]:.5f} -> {vr_hhps_mags[2]:.6f} (exact O(V)->0 at B)  [PASS]")
    print("  All smooth traceless/shear modes on S_eps (kV, kU, diag/offd): vanish as O(eps)->0 at B  [PASS]")

    # --- BIFURCATION-SURFACE O(V^0) OBSTRUCTION 3: Fixed-J Mass Variation ---
    hM = 1e-5
    for M0, J0, al_m, bal_m, tag in [
        (1.0, 0.0, 1.0, 1.0, "Schwarzschild al=bal=1"),
        (1.0, 0.0, 1.3, 0.7, "Schwarzschild al=1.3,bal=0.7"),
        (1.0, 0.6, al_c, bal_c, "Kerr CS-commuting"),
        (1.0, 0.6, al_hhps, bal_hhps, "Kerr HHPS (fixed al,bal)"),
    ]:
        a0 = J0 / M0
        def A_J(Mv):
            av = J0 / Mv; rpv = Mv + np.sqrt(Mv**2 - av**2)
            return 4.0 * np.pi * (rpv**2 + av**2)
        dA_dM = (A_J(M0 + hM) - A_J(M0 - hM)) / (2.0 * hM)
        dcR_dM = (24.0 * bal_m / ((al_m + bal_m)**2)) * (dA_dM / (8.0 * np.pi))
        for m_u in (1, 2):
            for U_t2, V_t2, tol_m in [(0.0, 0.002, 1e-6), (-0.002, 0.002, 3e-4)]:
                iw_m, x0_m = [], []
                for th in ths:
                    g, dg, ddg = exact_kerr_jet(U_t2, V_t2, th, M0, a0)
                    gp, dgp, _ = exact_kerr_jet(U_t2, V_t2, th, M0 + hM, J0 / (M0 + hM))
                    gm, dgm, _ = exact_kerr_jet(U_t2, V_t2, th, M0 - hM, J0 / (M0 - hM))
                    hM_mat, dhM_mat = (gp - gm) / (2.0 * hM), (dgp - dgm) / (2.0 * hM)
                    vm, _, _ = vec_jet_R(m_u, U_t2, V_t2, 0.0, al_m, bal_m)
                    vmm, dvmm, ddvmm = vec_jet_R(-m_u, U_t2, V_t2, 0.0, al_m, bal_m)
                    hmm, dhmm = lie_metric_jet(g, dg, ddg, vmm, dvmm, ddvmm)
                    W = symplectic_W(g, dg, hM_mat, dhM_mat, hmm, dhmm)
                    iw_m.append(-(W[0]*vm[1] - W[1]*vm[0]))
                    x0_m.append(dX0_4th(g, dg, vm, hM_mat, dhM_mat, hmm, dhmm, 'H+'))
                cIW_m = 2.0 * np.pi * np.sum(wts * np.array(iw_m))
                cX0_m = 2.0 * np.pi * np.sum(wts * np.array(x0_m))
                ex_m = -1j * m_u * (m_u + 1j*al_m) * (m_u + 1j*bal_m) / 24.0 * dcR_dM
                assert abs(cIW_m - ex_m) < tol_m and abs(cX0_m) < tol_m
        print(f"  Mass-variation curl at B ({tag:28s}): H+ & S_eps match exact O(V^0)  [PASS]")

    print("\n======================================================================")
    print("CHECK 3 (THEOREM 3): SMOOTH-HORIZON ANOMALY VANISHING, DIRECT KERR")
    print("         VORTICITY MONOTONICITY THRESHOLD |a|/M = 1/sqrt(2), C_2, & su(N,N)")
    print("======================================================================")
    def smooth_B_preserving(c_v, m_ph, V_pt, th_pt):
        s2 = np.sin(th_pt)**2; ds2 = 2.0*np.sin(th_pt)*np.cos(th_pt); dds2 = 2.0*(np.cos(th_pt)**2 - np.sin(th_pt)**2)
        fv = 1.0 + c_v * V_pt
        v = np.zeros(4, dtype=np.complex128); dv = np.zeros((4, 4), dtype=np.complex128); ddv = np.zeros((4, 4, 4), dtype=np.complex128)
        v[1] = V_pt * fv * s2; v[3] = s2
        dv[0, 0] = fv * s2
        dv[1, 1] = (1.0 + 2.0*c_v*V_pt)*s2; dv[2, 1] = V_pt*fv*ds2; dv[3, 1] = 1j*m_ph*V_pt*fv*s2
        dv[2, 3] = ds2; dv[3, 3] = 1j*m_ph*s2
        ddv[0, 1, 0] = ddv[1, 0, 0] = c_v*s2
        ddv[0, 2, 0] = ddv[2, 0, 0] = fv*ds2
        ddv[0, 3, 0] = ddv[3, 0, 0] = 1j*m_ph*fv*s2
        ddv[1, 1, 1] = 2.0*c_v*s2
        ddv[1, 2, 1] = ddv[2, 1, 1] = (1.0 + 2.0*c_v*V_pt)*ds2
        ddv[1, 3, 1] = ddv[3, 1, 1] = 1j*m_ph*(1.0 + 2.0*c_v*V_pt)*s2
        ddv[2, 2, 1] = V_pt*fv*dds2
        ddv[2, 3, 1] = ddv[3, 2, 1] = 1j*m_ph*V_pt*fv*ds2
        ddv[3, 3, 1] = -(m_ph**2)*V_pt*fv*s2
        ddv[2, 2, 3] = dds2; ddv[2, 3, 3] = ddv[3, 2, 3] = 1j*m_ph*ds2; ddv[3, 3, 3] = -(m_ph**2)*s2
        return v, dv, ddv

    def komar_Q_23(g, dg, v, dv):
        ginv = np.linalg.inv(g); sng = np.sqrt(-np.linalg.det(g))
        Gam = 0.5*(np.einsum('ad,bdc->abc', ginv, dg) + np.einsum('ad,cbd->abc', ginv, dg) - np.einsum('ad,dbc->abc', ginv, dg))
        nab_v = dv + np.einsum('bcd,d->cb', Gam, v)
        nab_up_v = np.einsum('ac,cb->ab', ginv, nab_v)
        F_up = nab_up_v - nab_up_v.T
        return -(1.0 / (16.0 * np.pi)) * sng * F_up[0, 1]

    M_s, a_s = 1.0, 0.6; rp_s = 1.8
    K_vals = []
    for Vs in (1e-1, 1e-2, 1e-3):
        diffs = []
        for th in ths:
            g, dg, ddg = exact_kerr_jet(0.0, Vs, th, M_s, a_s)
            v1s, dv1s, ddv1s = smooth_B_preserving(1.0, +1, Vs, th)
            v2s, dv2s, ddv2s = smooth_B_preserving(2.0, -1, Vs, th)
            h2s, dh2s = lie_metric_jet(g, dg, ddg, v2s, dv2s, ddv2s)
            om = k_IW_exact(g, dg, v1s, dv1s, h2s, dh2s)[2]
            vc = v1s @ dv2s - v2s @ dv1s
            dvc = (np.einsum('mc,ca->ma', dv1s, dv2s) + np.einsum('c,mca->ma', v1s, ddv2s)
                   - np.einsum('mc,ca->ma', dv2s, dv1s) - np.einsum('c,mca->ma', v2s, ddv1s))
            diffs.append(om - komar_Q_23(g, dg, vc, dvc))
        val = 2.0 * np.pi * np.sum(wts * np.array(diffs))
        ex_val = -(1.0 / (8.0 * np.pi)) * 0.5 * (2.0 * np.pi * (rp_s**2 + a_s**2)) * (16.0 / 15.0) * Vs
        assert abs(val - ex_val) < 1e-10
        K_vals.append(val.real)
    print(f"  Smooth B-preserving anomaly (V=1e-1,1e-2,1e-3): ({K_vals[0]:+.4f}, {K_vals[1]:+.5f}, {K_vals[2]:+.6f}) = -0.48 V -> 0  [PASS]")

    def C2_exact(M_u, a_u):
        if abs(a_u) < 1e-15:
            return 0.0
        rp_u = M_u + np.sqrt(M_u**2 - a_u**2)
        x = a_u / rp_u
        al0 = np.arctan(x)
        I_t = (1.0 / 32.0) * (6.0*al0 + 3.5*np.sin(2*al0) - 0.5*np.sin(4*al0)
                              - np.sin(6*al0) - 0.5*np.sin(8*al0) - 0.1*np.sin(10*al0))
        return (16.0 * np.pi * ((1.0 + x**2)**3) / (rp_u**2 * x)) * I_t

    # 3A: Direct root-finding for monotonicity threshold from metric-computed vorticity (BOTH Riemann and P_phi):
    a_star_ex = 1.0 / np.sqrt(2.0)
    a_star_riem = brentq(lambda a_t: kerr_dw_du_pole_direct(a_t, 1.0, 'riemann'), 0.5, 0.85, xtol=1e-10)
    a_star_Pphi = brentq(lambda a_t: kerr_dw_du_pole_direct(a_t, 1.0, 'Pphi'), 0.5, 0.85, xtol=1e-10)
    assert abs(a_star_riem - a_star_ex) < 1e-7
    assert abs(a_star_Pphi - a_star_ex) < 1e-7
    print(f"  Direct Kerr vorticity threshold (Riemann):  a_*/M = {a_star_riem:.10f} (exact 1/sqrt(2)={a_star_ex:.10f}, err={abs(a_star_riem-a_star_ex):.2e})  [PASS]")
    print(f"  Direct Kerr vorticity threshold (dP_phi):   a_*/M = {a_star_Pphi:.10f} (exact 1/sqrt(2)={a_star_ex:.10f}, err={abs(a_star_Pphi-a_star_ex):.2e})  [PASS]")

    # 3B: Direct verification of w_bar(th), dw_bar/du vs (1 - 6t^2 + t^4)/(1+t^2)^4, monotonicity,
    #     interior extremum location cos(th_*) = (sqrt(2)-1)*rp/a, and C_2(M, J) across spins!
    for a_val in (0.0, 0.3, 0.6, 2.0/3.0, a_star_ex, 0.8, 0.9, 0.99):
        M_val = 1.0
        rp = M_val + np.sqrt(M_val**2 - a_val**2)
        x = a_val / rp
        w_riem_arr, w_P_arr, w_ex_arr = [], [], []
        max_dw_err = 0.0
        for th in ths:
            w_riem = kerr_vorticity_from_riemann(th, M_val, a_val)
            w_P = kerr_vorticity_from_Pphi(th, M_val, a_val)
            Sig = rp**2 + (a_val * np.cos(th))**2
            w_ex = 4.0 * M_val * a_val * np.cos(th) * (3.0*rp**2 - (a_val*np.cos(th))**2) / (Sig**3)
            Psi2 = -M_val / ((rp - 1j * a_val * np.cos(th))**3)
            assert abs(w_ex - (-4.0 * Psi2.imag)) < 1e-14
            assert abs(w_riem - w_ex) < 1e-6
            assert abs(w_P - w_ex) < 1e-7
            # Directly differentiate the Riemann-computed vorticity w_bar(th) and check against 1 - 6 t^2 + t^4:
            if th > 0.05 and th < np.pi - 0.05:
                dw_num = kerr_dw_du_direct(th, M_val, a_val, hth=2e-4, source='riemann')
                t = x * np.cos(th)
                dw_ex = (12.0 * M_val * x / (rp**3)) * (1.0 - 6.0*t**2 + t**4) / ((1.0 + t**2)**4)
                max_dw_err = max(max_dw_err, abs(dw_num - dw_ex))
            w_riem_arr.append(w_riem); w_P_arr.append(w_P); w_ex_arr.append(w_ex)
        assert max_dw_err < 1e-4, f"Direct dw_bar/du error too large: {max_dw_err}"

        w_riem_arr = np.array(w_riem_arr); w_ex_arr = np.array(w_ex_arr)
        C1_num = 2.0 * np.pi * (rp**2 + a_val**2) * np.sum(wts * np.sin(ths) * w_ex_arr)
        C2_num = 2.0 * np.pi * (rp**2 + a_val**2) * np.sum(wts * np.sin(ths) * (w_riem_arr**2))
        C3_num = 2.0 * np.pi * (rp**2 + a_val**2) * np.sum(wts * np.sin(ths) * (w_ex_arr**3))
        C2_ex = C2_exact(M_val, a_val)
        assert abs(C1_num) < 1e-13 and abs(C3_num) < 1e-13
        rel_err = abs(C2_num - C2_ex) / max(1e-12, C2_ex)
        assert rel_err < 1e-6

        # Direct monotonicity test on w_bar_riemann(th) over theta in [0.01, pi/2 - 0.01]:
        if a_val == 0.0:
            mono_str = "identically 0"
        else:
            dw_pole = kerr_dw_du_pole_direct(a_val, M_val, 'riemann')
            grid = np.linspace(0.01, 0.5*np.pi - 0.01, 80)
            ws_grid = np.array([kerr_vorticity_from_riemann(t, M_val, a_val) for t in grid])
            is_mono = bool(np.all(np.diff(ws_grid) < 0.0))
            if a_val < a_star_ex - 1e-6:
                assert dw_pole > 0.0 and is_mono, f"Expected monotone at a/M={a_val}"
                mono_str = f"monotone (dw/du|pole={dw_pole:+.5f})"
            elif abs(a_val - a_star_ex) < 1e-12:
                assert abs(dw_pole) < 1e-7 and is_mono
                mono_str = f"THRESHOLD (dw/du|pole={dw_pole:+.2e})"
            else:
                assert dw_pole < 0.0 and not is_mono, f"Expected non-monotone at a/M={a_val}"
                # Locate interior maximum directly by maximizing Riemann-computed vorticity:
                res = minimize_scalar(lambda t: -kerr_vorticity_from_riemann(t, M_val, a_val),
                                      bounds=(0.01, 0.5*np.pi - 0.01), method='bounded',
                                      options={'xatol': 1e-9})
                th_star_num = float(res.x)
                th_star_ex = float(np.arccos((np.sqrt(2.0) - 1.0) / x))
                assert abs(th_star_num - th_star_ex) < 1e-6
                mono_str = f"NON-MONO th_*={th_star_num:.5f} (ex {th_star_ex:.5f})"
        print(f"  a/M={a_val:.6f} (x={x:.5f}): C2={C2_num:.6f} (rel {rel_err:.1e}), "
              f"max|dw-ex|={max_dw_err:.1e}, {mono_str}  [PASS]")

    # 3C: Verify Schwarzschild (3 pi a^2 / M^4) and extremal (4 pi (3 pi/2 + 22/5) / M^2) asymptotics of C_2:
    c2_small = C2_exact(1.0, 1e-4)
    c2_schw_asym = 3.0 * np.pi * (1e-4)**2
    assert abs(c2_small - c2_schw_asym) / c2_schw_asym < 1e-7
    # Extremal limit x -> 1^- (take a = sqrt(1 - delta^2) so rp = 1 + delta, x = 1 - O(delta)):
    c2_ext_ex = 4.0 * np.pi * (1.5 * np.pi + 22.0 / 5.0)
    c2_ext_num = C2_exact(1.0, np.sqrt(1.0 - 1e-16))
    assert abs(c2_ext_num - c2_ext_ex) / c2_ext_ex < 1e-7
    print(f"  C2 asymptotics: Schw rel err (a=1e-4)={abs(c2_small-c2_schw_asym)/c2_schw_asym:.2e} (3 pi a^2/M^4), "
          f"Extremal rel err={abs(c2_ext_num-c2_ext_ex)/c2_ext_ex:.2e}  [PASS]")

    # 3D: Explicit su(N, N) noncompact centralizer sl(2,R)^N, compact U(1) J_z, and Mautner root-space generation:
    for N in (2, 3, 4, 5):
        Eta = np.diag(np.concatenate([np.ones(N), -np.ones(N)])).astype(np.complex128)
        D = np.diag(np.arange(N) - 0.5*(N - 1))
        Jz = np.block([[1j * D, np.zeros((N, N))], [np.zeros((N, N)), 1j * D]])
        assert np.max(np.abs(Jz.conj().T @ Eta + Eta @ Jz)) < 1e-15
        # Verify J_z generates compact U(1): exp(4 pi J_z) = I_{2N}
        exp_4pi_Jz = np.diag(np.exp(4.0 * np.pi * np.diag(Jz)))
        assert np.max(np.abs(exp_4pi_Jz - np.eye(2*N))) < 1e-13
        gens = []
        for k in range(N):
            K0 = np.zeros((2*N, 2*N), dtype=np.complex128); K0[k, k] = 0.5j; K0[N+k, N+k] = -0.5j
            K1 = np.zeros((2*N, 2*N), dtype=np.complex128); K1[k, N+k] = 0.5; K1[N+k, k] = 0.5
            K2 = np.zeros((2*N, 2*N), dtype=np.complex128); K2[k, N+k] = -0.5j; K2[N+k, k] = 0.5j
            for X in (K0, K1, K2):
                assert np.max(np.abs(X.conj().T @ Eta + Eta @ X)) < 1e-15
                assert abs(np.trace(X)) < 1e-15
                assert np.max(np.abs(Jz @ X - X @ Jz)) < 1e-15
            assert np.max(np.abs((K0@K1 - K1@K0) + K2)) < 1e-15
            assert np.max(np.abs((K0@K2 - K2@K0) - K1)) < 1e-15
            assert np.max(np.abs((K1@K2 - K2@K1) - K0)) < 1e-15
            assert abs(np.trace(K0@K0) + 0.5) < 1e-15
            assert abs(np.trace(K1@K1) - 0.5) < 1e-15
            assert abs(np.trace(K2@K2) - 0.5) < 1e-15
            gens.append((K0, K1, K2))
        for k in range(N):
            for l in range(k + 1, N):
                for X in gens[k]:
                    for Y in gens[l]:
                        assert np.max(np.abs(X@Y - Y@X)) < 1e-15
        if N <= 4:
            U_b = np.zeros((2*N, 2*N), dtype=np.complex128)
            for k in range(N):
                U_b[k, k] = U_b[N+k, k] = U_b[k, N+k] = 1.0 / np.sqrt(2.0)
                U_b[N+k, N+k] = -1.0 / np.sqrt(2.0)
            Eta_b = U_b.conj().T @ Eta @ U_b
            Hs = []
            for k in range(N):
                Hk = np.zeros((2*N, 2*N), dtype=np.complex128); Hk[k, k] = 1.0; Hk[N+k, N+k] = -1.0
                Hs.append(Hk)
            roots = []
            for j in range(N):
                for l in range(N):
                    if j != l:
                        for c in (1.0, 1j):
                            Mm = np.zeros((2*N, 2*N), dtype=np.complex128)
                            Mm[j, l] = c; Mm[N+l, N+j] = -np.conj(c)
                            roots.append(Mm)
            for j in range(N):
                M1 = np.zeros((2*N, 2*N), dtype=np.complex128); M1[j, N+j] = 1j; roots.append(M1)
                M2 = np.zeros((2*N, 2*N), dtype=np.complex128); M2[N+j, j] = 1j; roots.append(M2)
                for l in range(j + 1, N):
                    for c in (1.0, 1j):
                        M3 = np.zeros((2*N, 2*N), dtype=np.complex128); M3[j, N+l] = c; M3[l, N+j] = -np.conj(c); roots.append(M3)
                        M4 = np.zeros((2*N, 2*N), dtype=np.complex128); M4[N+j, l] = c; M4[N+l, j] = -np.conj(c); roots.append(M4)
            for Mm in roots:
                assert np.max(np.abs(Mm.conj().T @ Eta_b + Eta_b @ Mm)) < 1e-14
                assert abs(np.trace(Mm)) < 1e-14
                assert any(np.max(np.abs(Hk @ Mm - Mm @ Hk)) > 0.5 for Hk in Hs)
            vecs = [np.concatenate([Mm.real.ravel(), Mm.imag.ravel()]) for Mm in roots]
            for i in range(len(roots)):
                for j in range(i + 1, len(roots)):
                    Cm = roots[i] @ roots[j] - roots[j] @ roots[i]
                    vecs.append(np.concatenate([Cm.real.ravel(), Cm.imag.ravel()]))
            rk = int(np.linalg.matrix_rank(np.array(vecs), tol=1e-10))
            assert rk == 4*N**2 - 1
            print(f"  su({N},{N}): sl(2,R)^{N} in Z(J_z) & exp(4pi J_z)=I exact; Mautner root-span dim = {rk}/{4*N**2-1}  [PASS]")
        else:
            print(f"  su({N},{N}): sl(2,R)^{N} in Z(J_z) & exp(4pi J_z)=I exact (err < 1e-15)  [PASS]")

    print(f"\nALL CHECKS PASSED in {time.time() - t0:.2f} s.")


if __name__ == "__main__":
    main()
