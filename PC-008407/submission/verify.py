#!/usr/bin/env python3
"""
Verification script for PC-008407 (PC-8407):
Hard three-loop spin-independent two-photon-exchange contribution with one-loop
radiative insertions in BOTH fermion lines simultaneously (Gauge-Invariant Set 6)
to positronium S-state energies, the 1^3S_1 - 2^3S_1 interval, and general
two-body bound states of arbitrary mass ratio x = m / M in (0, 1].

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
"""

import math
import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import zeta

# =============================================================================
# 1. Explicit 4x4 Dirac Matrices (Dirac rep, metric g = diag(+1, -1, -1, -1))
# =============================================================================
I2 = np.eye(2, dtype=np.complex128)
Z2 = np.zeros((2, 2), dtype=np.complex128)
s1 = np.array([[0, 1], [1, 0]], dtype=np.complex128)
s2 = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
s3 = np.array([[1, 0], [0, -1]], dtype=np.complex128)

g0 = np.block([[I2, Z2], [Z2, -I2]])
g1 = np.block([[Z2, s1], [-s1, Z2]])
g2 = np.block([[Z2, s2], [-s2, Z2]])
g3 = np.block([[Z2, s3], [-s3, Z2]])
G_UP = np.array([g0, g1, g2, g3])
METRIC = np.array([1.0, -1.0, -1.0, -1.0])
G_DN = np.array([g0, -g1, -g2, -g3])
I4 = np.eye(4, dtype=np.complex128)
P_PROJ = 0.25 * (I4 + g0)


def int_xm_over_dn_safe(A, B):
    """Exact analytic int_0^1 x^m / (A x + B)^n dx for m=0..3, n=1..3."""
    D0 = B
    D1 = A + B
    small = np.abs(A) < 5e-3 * np.abs(B)
    A_safe = np.where(small, 1.0, A)
    J = {
        (0, 0): np.ones_like(A),
        (1, 0): np.full_like(A, 0.5),
        (2, 0): np.full_like(A, 1.0 / 3.0),
        (3, 0): np.full_like(A, 0.25),
        (0, 1): np.log(D1 / D0) / A_safe,
        (0, 2): 1.0 / (D0 * D1),
        (0, 3): (D0 + D1) / (2.0 * (D0**2) * (D1**2)),
    }
    for nn in (1, 2, 3):
        for mm in (1, 2, 3):
            J[(mm, nn)] = (J[(mm - 1, nn - 1)] - B * J[(mm - 1, nn)]) / A_safe

    if np.any(small):
        xi, wi = leggauss(20)
        xs = 0.5 * (xi + 1.0)
        ws = 0.5 * wi
        As = A[small][..., None]
        Bs = B[small][..., None]
        Ds = As * xs + Bs
        for nn in (1, 2, 3):
            for mm in (0, 1, 2, 3):
                J[(mm, nn)][small] = np.sum(ws * (xs**mm) / (Ds**nn), axis=-1)
    return J


def make_z_grid(K, nz_seg=24):
    """Composite Gauss-Legendre grid on z in [0, 1] adapted to K."""
    if K <= 0.5:
        pts = [0.0, 0.05, 0.3, 1.0]
    elif K <= 5.0:
        pts = [0.0, 0.05, 0.25, 0.6, 0.9, 1.0]
    else:
        b1 = min(0.05, 0.2 / K)
        b2 = min(0.2, 1.0 / K)
        b3 = min(0.5, 4.0 / K)
        b4 = max(0.8, 1.0 - 2.0 / K)
        b5 = max(0.95, 1.0 - 0.3 / K)
        pts = sorted(set([0.0, b1, b2, b3, b4, b5, 1.0]))
    xi, wi = leggauss(nz_seg)
    zs_all, ws_all = [], []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        if a == 0.0:
            ts = 0.5 * (xi + 1.0)
            wts = 0.5 * wi
            zs_all.append(b * ts**4)
            ws_all.append(wts * 4.0 * b * ts**3)
        elif b == 1.0:
            ts = 0.5 * (xi + 1.0)
            wts = 0.5 * wi
            zs_all.append(1.0 - (1.0 - a) * ts**4)
            ws_all.append(wts * 4.0 * (1.0 - a) * ts**3)
        else:
            zs_all.append(0.5 * (b - a) * xi + 0.5 * (a + b))
            ws_all.append(0.5 * (b - a) * wi)
    return np.concatenate(zs_all), np.concatenate(ws_all)


# =============================================================================
# 2. Yennie-Gauge (xi = 3) Spin-Averaged 1-Loop Forward Compton Tensor C_{mu nu}
# =============================================================================
def eval_C_yennie(K, c_arr, nz_seg=24):
    """
    Evaluate symmetrized spin-averaged 1-loop forward Compton tensor
      C_{mu nu}(k/m) = (1/4) Tr[(1 + gamma_0) (L_{mu nu}(k) + L_{nu mu}(-k))] / (alpha / (pi m))
    in Yennie gauge (xi = 3) at Euclidean momentum k = (i K c, 0, 0, K sqrt(1-c^2)),
    using exact analytic x-integration and exact integer trace polynomials.
    """
    c_arr = np.atleast_1d(np.asarray(c_arr, dtype=np.float64))
    s_arr = np.sqrt(np.maximum(0.0, 1.0 - c_arr**2))
    k0 = 1j * K * c_arr
    kz = K * s_arr
    k2 = -(K**2)
    denom_prop = k2 - 2.0 * k0

    # Self-energy Sigma (exact analytic)
    B1 = 2.0 * k0 - k2
    A1 = 1.0 - B1
    I_sig = -3.0 * int_xm_over_dn_safe(A1, B1)[(1, 1)]
    Ls00 = 0.25 * I_sig * (1.0 - k0)
    Ls11 = Ls00.copy()
    Ls33 = Ls00.copy()
    Ls03 = 0.25 * I_sig * kz

    # Vertex 2*Lambda and Spanning Photon Xi (exact x-integral, vectorized z-quad)
    zs, wzs = make_z_grid(K, nz_seg=nz_seg)
    k0_2d = k0[:, None]
    z = zs[None, :]
    A = 1.0 - 2.0 * k0_2d * z + k2 * (z**2)
    B = z * (2.0 * k0_2d - k2)
    J = int_xm_over_dn_safe(A, B)

    j01, j11, j21 = J[(0, 1)], J[(1, 1)], J[(2, 1)]
    j12, j22, j32 = J[(1, 2)], J[(2, 2)], J[(3, 2)]
    jf2 = j12 - j22
    j3a = J[(1, 3)] - J[(2, 3)]
    j3b = J[(2, 3)] - J[(3, 3)]

    k02 = k0_2d**2
    k03 = k0_2d**3
    k22 = k2**2
    z2 = z**2
    z3 = z**3
    wz_v = wzs[None, :]
    wz_x = (wzs * (1.0 - zs))[None, :]

    V00 = ((12*k2 - 24*k2*z - 24*k0_2d + 48*k0_2d*z - 6*k0_2d*k2 + 12*k0_2d*k2*z + 12*k02 - 24*k02*z) * j01
         + (4*k2 + 4*k2*z + 24*k2*z2 + 48*k0_2d - 96*k0_2d*z + 6*k0_2d*k2*z - 12*k0_2d*k2*z2 - 28*k02 + 32*k02*z) * j11
         + (8*k2*z - 16*k2*z2 - 8*k02*z + 16*k02*z2) * j21
         + (32*k2*z - 32*k2*z2 + 8*k22*z2 - 16*k0_2d*k2*z - 32*k02*z + 32*k02*z2 - 8*k02*k2*z2 + 16*k03*z) * jf2)
    X00 = ((-18 + 6*k0_2d) * j11 + (12 - 12*k0_2d*z) * j21 + (4*k2*z + 24*k0_2d*z - 16*k02*z) * j12
         + (6 + 4*k2*z + 6*k2*z2 - 24*k0_2d*z - 8*k0_2d*k2*z2 - 4*k02*z + 12*k02*z2 + 8*k03*z2) * j22
         + (-8*k2*z2 + 8*k0_2d*k2*z3 + 8*k02*z2 - 8*k03*z3) * j32
         + (32*k2*z2 - 16*k0_2d*k2*z2 - 32*k02*z2 + 16*k03*z2) * j3a
         + (-16*k2*z2 + 16*k0_2d*k2*z3 + 16*k02*z2 - 16*k03*z3) * j3b)

    V11 = ((-6*k0_2d*k2 + 12*k0_2d*k2*z + 12*k02 - 24*k02*z) * j01
         + (4*k2 - 16*k0_2d - 2*k0_2d*k2*z - 12*k0_2d*k2*z2 - 20*k02 + 40*k02*z) * j11
         + (8*k0_2d + 8*k0_2d*k2*z2 - 16*k02*z) * j21
         + (8*k22*z2 - 16*k0_2d*k2*z - 8*k02*k2*z2 + 16*k03*z) * jf2)
    X11 = ((-2 + 6*k0_2d) * j11 + (4 - 4*k0_2d*z) * j21 + (-4*k2*z - 8*k02*z) * j12
         + (-6 - 4*k2*z + 2*k2*z2 + 4*k02*z + 4*k02*z2) * j22
         + (-16*k0_2d*k2*z2 + 16*k03*z2) * j3a
         + (-16*k2*z2 + 16*k0_2d*k2*z3 + 16*k02*z2 - 16*k03*z3) * j3b)

    V33 = ((-6*k0_2d*k2 + 12*k0_2d*k2*z + 12*k02 - 24*k02*z) * j01
         + (12*k2 - 8*k2*z - 16*k0_2d - 2*k0_2d*k2*z - 12*k0_2d*k2*z2 - 28*k02 + 48*k02*z) * j11
         + (-8*k2*z + 8*k0_2d + 8*k0_2d*k2*z2 - 8*k02*z) * j21
         + (8*k22*z2 - 16*k0_2d*k2*z - 8*k02*k2*z2 + 16*k03*z) * jf2)
    X33 = ((-2 + 6*k0_2d) * j11 + (4 - 4*k0_2d*z) * j21 + (4*k2*z - 16*k02*z) * j12
         + (-6 + 4*k2*z - 6*k2*z2 - 8*k0_2d*k2*z2 - 4*k02*z + 12*k02*z2 + 8*k03*z2) * j22
         + (-8*k2*z2 + 8*k0_2d*k2*z3 + 8*k02*z2 - 8*k03*z3) * j32
         + (-16*k0_2d*k2*z2 + 16*k03*z2) * j3a
         + (-16*k2*z2 + 16*k0_2d*k2*z3 + 16*k02*z2 - 16*k03*z3) * j3b)

    V03 = ((6*k2 - 12*k2*z - 12*k0_2d + 24*k0_2d*z) * j01
         + (-4 + 8*z - 2*k2*z + 12*k2*z2 + 28*k0_2d - 40*k0_2d*z) * j11
         + (-4 + 8*z - 4*k2*z2 + 8*k0_2d*z - 8*k0_2d*z2) * j21
         + (8*k2*z - 16*k2*z2 + 16*k0_2d*z + 8*k0_2d*k2*z2 - 16*k02*z) * jf2)
    X03 = ((-6) * j11 + (8*z) * j21 + (4*z + 16*k0_2d*z) * j12
         + (-8*z + 4*k2*z2 + 4*k0_2d*z - 12*k0_2d*z2 - 8*k02*z2) * j22
         + (4*z - 4*k2*z3 - 8*k0_2d*z2 + 8*k02*z3) * j32
         + (16*k2*z2 - 16*k02*z2) * j3a + (-16*k2*z3 + 16*k02*z3) * j3b)

    Ll00 = 0.25 * np.sum(wz_v * V00, axis=1) / denom_prop
    Ll11 = 0.25 * np.sum(wz_v * V11, axis=1) / denom_prop
    Ll33 = 0.25 * np.sum(wz_v * V33, axis=1) / denom_prop
    Ll03 = 0.25 * np.sum(wz_v * V03, axis=1) * kz / denom_prop

    Lx00 = 0.25 * np.sum(wz_x * X00, axis=1)
    Lx11 = 0.25 * np.sum(wz_x * X11, axis=1)
    Lx33 = 0.25 * np.sum(wz_x * X33, axis=1)
    Lx03 = 0.25 * np.sum(wz_x * X03, axis=1) * kz

    def symm(a00, a11, a33, a03):
        return np.stack([2.0*a00.real, 2.0*a11.real, 2.0*a33.real, 2.0j*a03.imag], axis=-1)

    Cs = symm(Ls00, Ls11, Ls33, Ls03)
    Cl = symm(Ll00, Ll11, Ll33, Ll03)
    Cx = symm(Lx00, Lx11, Lx33, Lx03)
    Ct = Cs + Cl + Cx

    w0 = k0 * Ct[:, 0] + kz * Ct[:, 3]
    w3 = k0 * Ct[:, 3] + kz * Ct[:, 2]
    ward_err = np.sqrt(np.abs(w0)**2 + np.abs(w3)**2)

    s2 = s_arr**2
    T1 = Ct[:, 1].real
    s2_safe = np.where(s2 > 1e-14, s2, 1.0)
    T2 = np.where(s2 > 1e-14, (Ct[:, 0].real / s2_safe + T1) / s2_safe, 0.0)
    return {'Cs': Cs, 'Cl': Cl, 'Cx': Cx, 'Ct': Ct, 'T1': T1, 'T2': T2, 'ward_err': ward_err}


# =============================================================================
# 3. Independent First-Principles Feynman-Gauge (xi = 1) 4x4 Dirac Evaluator
# =============================================================================
def eval_C_feynman(K, th, lam=4e-6, nx=72, nz=48):
    """
    Completely independent first-principles 1-loop forward Compton tensor in
    Feynman gauge (xi = 1) with on-shell renormalization and photon mass lam,
    evaluated directly via 4x4 Dirac matrix traces.
    """
    c, s = np.cos(th), np.sin(th)
    k0, kz, k2 = 1j * K * c, K * s, -(K**2)
    p_sl = G_DN[0]
    k_sl = k0 * G_DN[0] + kz * G_DN[3]
    q_sl = p_sl - k_sl
    q2_m1 = k2 - 2.0 * k0
    one_m_q2 = -q2_m1

    eps = lam**2
    umax = np.log(1.0 + 1.0 / eps)
    ui, wui = leggauss(nx)
    u = 0.5 * umax * (ui + 1.0)
    wu = 0.5 * umax * wui
    xs = eps * np.expm1(u)
    wxs = wu * eps * np.exp(u)

    zi, wzi = leggauss(nz)
    uz = 0.5 * umax * (zi + 1.0)
    wuz = 0.5 * umax * wzi
    zs = eps * np.expm1(uz)
    wzs = wuz * eps * np.exp(uz)

    pairs = [(0, 0), (1, 1), (3, 3), (0, 3)]
    D0 = xs**2 + (1.0 - xs) * (lam**2)
    Dsig = D0 + xs * (1.0 - xs) * one_m_q2
    log_r = np.log(Dsig / D0)
    c_I = np.sum(wxs * (-4.0 * log_r + 4.0 * xs * (1.0 - xs**2) / D0))
    c_q = np.sum(wxs * (2.0 * (1.0 - xs) * log_r - 4.0 * xs * (1.0 - xs**2) / D0))
    prop_q = (q_sl + I4) / q2_m1
    ins_sig = prop_q @ (c_I * I4 + c_q * q_sl) @ prop_q
    Ls = np.array([0.25 * np.trace(P_PROJ @ G_DN[mu] @ ins_sig @ G_DN[nu]) for mu, nu in pairs])

    X, Z = np.meshgrid(xs, zs, indexing='ij')
    W = wxs[:, None] * wzs[None, :]
    Xf, Zf, Wf = X.ravel(), Z.ravel(), W.ravel()
    D0f = Xf**2 + (1.0 - Xf) * (lam**2)
    DLf = (Xf**2) * (1.0 - 2.0 * k0 * Zf + k2 * Zf**2) + Xf * Zf * one_m_q2 + (1.0 - Xf) * (lam**2)
    A_sl = (1.0 - Xf)[:, None, None] * p_sl + (Xf * Zf)[:, None, None] * k_sl + I4
    B_sl = (1.0 - Xf)[:, None, None] * p_sl - (1.0 - Xf * Zf)[:, None, None] * k_sl + I4

    c_log_L = np.sum(Wf * Xf * (-2.0 * np.log(DLf / D0f) + (4.0 - 4.0 * Xf - 2.0 * Xf**2) / D0f))
    M_lam_dir = {}
    for mu in (0, 1, 3):
        gm = G_DN[mu]
        AB = np.einsum('nij,jk,nkl->nil', A_sl, gm, B_sl)
        N0_sum = np.einsum('n,nij->ij', -Wf * Xf / DLf, AB)
        Lam_mu = c_log_L * gm + sum(G_DN[a] @ N0_sum @ G_UP[a] for a in range(4))
        Fprop = Lam_mu @ prop_q
        for nu in (0, 1, 3):
            M_lam_dir[(mu, nu)] = 0.25 * np.trace(P_PROJ @ Fprop @ G_DN[nu])
    Ll = np.array([M_lam_dir[(mu, nu)] + M_lam_dir[(nu, mu)] for mu, nu in pairs])

    w0 = Wf * (Xf**2) * (1.0 - Zf) / (DLf**2)
    w2 = -0.5 * Wf * (Xf**2) * (1.0 - Zf) / DLf
    Lx = np.zeros(4, dtype=np.complex128)
    for idx, (mu, nu) in enumerate(pairs):
        gm, gn = G_DN[mu], G_DN[nu]
        M0 = np.einsum('n,nij,jk,nkl,lm,nmp->ip', w0, A_sl, gm, B_sl, gn, A_sl)
        A_w2 = np.einsum('n,nij->ij', w2, A_sl)
        B_w2 = np.einsum('n,nij->ij', w2, B_sl)
        M2 = (-2.0 * gm @ gn @ A_w2
              + sum(G_DN[r] @ gm @ B_w2 @ gn @ G_UP[r] for r in range(4))
              - 2.0 * A_w2 @ gm @ gn)
        Xtot = sum(G_DN[a] @ (M0 + M2) @ G_UP[a] for a in range(4))
        Lx[idx] = 0.25 * np.trace(P_PROJ @ Xtot)

    def symm(L):
        return np.array([2.0 * L[0].real, 2.0 * L[1].real, 2.0 * L[2].real, 2.0j * L[3].imag], dtype=np.complex128)
    Cs, Cl, Cx = symm(Ls), symm(Ll), symm(Lx)
    Ct = Cs + Cl + Cx
    T1 = Ct[1].real
    T2 = (Ct[0].real / (s**2) + T1) / (s**2)
    return T1, T2, Cs, Cl, Cx, Ct


# =============================================================================
# 4. Set 6 Angular & Radial Integrators (sqrt-free phi mapping)
# =============================================================================
def set6_F_at_K(K, x_ratio, nphi=48, nz_seg=28, return_decomp=False):
    """
    Evaluate F(K; x) = (4/pi) int_0^1 dc sqrt(1-c^2) C_{mu nu}(K, c) C^{mu nu}(x K, c),
    using peak-resolving c = a tan(phi) with sqrt-free phi = phi_max - (phi_max - phi_mid) t^2.
    """
    a = 0.5 * x_ratio * K
    phi_max = np.arctan(1.0 / a)
    if a < 0.5:
        c_mid = min(0.5, max(4.0 * a, 2.0 * np.sqrt(x_ratio) * 0.5 * K))
        phi_mid = np.arctan(c_mid / a)
        p1, w1 = leggauss(nphi // 2)
        phis1 = 0.5 * phi_mid * (p1 + 1.0)
        wphis1 = 0.5 * phi_mid * w1
        p2, w2 = leggauss(nphi - nphi // 2)
        t2 = 0.5 * (p2 + 1.0)
        wt2 = 0.5 * w2
        phis2 = phi_max - (phi_max - phi_mid) * (t2**2)
        wphis2 = wt2 * 2.0 * (phi_max - phi_mid) * t2
        phis = np.concatenate([phis1, phis2])
        wphis = np.concatenate([wphis1, wphis2])
    else:
        p, w = leggauss(nphi)
        t = 0.5 * (p + 1.0)
        wt = 0.5 * w
        phis = phi_max * (1.0 - t**2)
        wphis = wt * 2.0 * phi_max * t

    c = a * np.tan(phis)
    s = np.sqrt(np.maximum(0.0, 1.0 - c**2))
    dc = wphis * a / (np.cos(phis)**2)
    r1 = eval_C_yennie(K, c, nz_seg=nz_seg)
    r2 = r1 if abs(x_ratio - 1.0) < 1e-15 else eval_C_yennie(x_ratio * K, c, nz_seg=nz_seg)

    def dot_CC(A, B):
        return (A[:, 0]*B[:, 0] + 2.0*A[:, 1]*B[:, 1] + A[:, 2]*B[:, 2] - 2.0*A[:, 3]*B[:, 3]).real

    C1, C2 = r1['Ct'], r2['Ct']
    val_C = (4.0 / np.pi) * np.sum(dc * s * dot_CC(C1, C2))
    if not return_decomp:
        return val_C

    s2 = s**2
    T1a, T2a = r1['T1'], r1['T2']
    T1b, T2b = r2['T1'], r2['T2']
    pT = np.array([
        (4.0 / np.pi) * np.sum(dc * s * (3.0 * T1a * T1b)),
        (4.0 / np.pi) * np.sum(dc * s * (-s2 * (T1a * T2b + T2a * T1b))),
        (4.0 / np.pi) * np.sum(dc * s * ((s2**2) * T2a * T2b)),
    ])
    Cs, Cl, Cx = r1['Cs'], r1['Cl'], r1['Cx']
    pD = np.array([
        (4.0 / np.pi) * np.sum(dc * s * dot_CC(Cs, r2['Cs'])),
        (4.0 / np.pi) * np.sum(dc * s * (dot_CC(Cs, r2['Cl']) + dot_CC(Cl, r2['Cs']))),
        (4.0 / np.pi) * np.sum(dc * s * (dot_CC(Cs, r2['Cx']) + dot_CC(Cx, r2['Cs']))),
        (4.0 / np.pi) * np.sum(dc * s * dot_CC(Cl, r2['Cl'])),
        (4.0 / np.pi) * np.sum(dc * s * (dot_CC(Cl, r2['Cx']) + dot_CC(Cx, r2['Cl']))),
        (4.0 / np.pi) * np.sum(dc * s * dot_CC(Cx, r2['Cx'])),
    ])
    return val_C, pT, pD


def compute_I_set6(x_ratio, Kmin=1e-6, nK_seg=24, nphi=48, nz_seg=28, return_decomp=False):
    Kmin_eff = max(Kmin, 1e-7 / x_ratio)
    Kmax_eff = 200.0 / x_ratio
    pts = [Kmin_eff, 1e-3, 0.02, 0.2, 1.0, 5.0]
    if x_ratio < 0.2:
        pts += [0.2 / x_ratio, 1.0 / x_ratio, 5.0 / x_ratio]
    pts.append(Kmax_eff)
    pts = sorted(set(p for p in pts if Kmin_eff <= p <= Kmax_eff))

    xi, wi = leggauss(nK_seg)
    t = 0.5 * (xi + 1.0)
    wt = 0.5 * wi

    tot_C = 0.0
    tot_T = np.zeros(3)
    tot_D = np.zeros(6)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L = np.log(b / a)
        for K, w in zip(a * np.exp(L * t), wt * L):
            if return_decomp:
                vC, pT, pD = set6_F_at_K(K, x_ratio, nphi=nphi, nz_seg=nz_seg, return_decomp=True)
                tot_C += w * vC
                tot_T += w * pT
                tot_D += w * pD
            else:
                tot_C += w * set6_F_at_K(K, x_ratio, nphi=nphi, nz_seg=nz_seg)

    # Analytic IR tail on [0, Kmin_eff] via 3-pt ln^2(K) fit
    K0 = Kmin_eff
    L0, L1, L2 = np.log(K0), np.log(2.0 * K0), np.log(4.0 * K0)
    M = np.array([[L0**2, L0, 1.0], [L1**2, L1, 1.0], [L2**2, L2, 1.0]])

    def fit_tail(v0, v1, v2):
        abc = np.linalg.solve(M, [v0 / K0, v1 / (2.0 * K0), v2 / (4.0 * K0)])
        return K0 * (abc[0] * (L0**2 - 2.0 * L0 + 2.0) + abc[1] * (L0 - 1.0) + abc[2])

    if return_decomp:
        v0, t0_, d0_ = set6_F_at_K(K0, x_ratio, nphi, nz_seg, True)
        v1, t1_, d1_ = set6_F_at_K(2*K0, x_ratio, nphi, nz_seg, True)
        v2, t2_, d2_ = set6_F_at_K(4*K0, x_ratio, nphi, nz_seg, True)
        tail_C = fit_tail(v0, v1, v2)
        for j in range(3):
            tot_T[j] += fit_tail(t0_[j], t1_[j], t2_[j])
        for j in range(6):
            tot_D[j] += fit_tail(d0_[j], d1_[j], d2_[j])
        return tot_C + tail_C, tot_T, tot_D, tail_C
    else:
        v0 = set6_F_at_K(K0, x_ratio, nphi, nz_seg)
        v1 = set6_F_at_K(2*K0, x_ratio, nphi, nz_seg)
        v2 = set6_F_at_K(4*K0, x_ratio, nphi, nz_seg)
        tail_C = fit_tail(v0, v1, v2)
        return tot_C + tail_C, tail_C


# =============================================================================
# 5. Main Verification Suite
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-008407 VERIFICATION SUITE: Hard 3-Loop Spin-Independent Set 6 (1L x 1L)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # CHECK 1: Ward Identity k^mu C_{mu nu}(k) = 0 across 6 decades of K
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] QED Ward Identity k^mu C_{mu nu}(k) = 0 (Yennie gauge, xi=3)")
    max_rel_ward = 0.0
    for K in [1e-4, 1e-2, 0.3, 1.0, 5.0, 100.0]:
        r = eval_C_yennie(K, np.array([np.cos(0.85)]), nz_seg=28)
        k0_t = 1j * K * np.cos(0.85)
        kz_t = K * np.sin(0.85)
        ws = np.sqrt(abs(k0_t*r['Cs'][0,0] + kz_t*r['Cs'][0,3])**2 + abs(k0_t*r['Cs'][0,3] + kz_t*r['Cs'][0,2])**2)
        rel = r['ward_err'][0] / ws
        max_rel_ward = max(max_rel_ward, rel)
        print(f"  K={K:8.4g}: T1={r['T1'][0]:+14.7e}, T2={r['T2'][0]:+14.7e}, |k^m C|/|k^m C_Sig|={rel:.2e}")
    assert max_rel_ward < 1e-9, f"Ward identity failed: {max_rel_ward}"
    print(f"  PASS: max relative Ward cancellation |k^m C|/|k^m C_Sig| = {max_rel_ward:.2e} (< 1e-9)")

    # -------------------------------------------------------------------------
    # CHECK 2: Independent Gauge Invariance (Feynman xi=1 vs Yennie xi=3)
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Exact Covariant Gauge Invariance: Feynman (xi=1) vs Yennie (xi=3)")
    for K, th in [(0.7, 0.9), (2.3, 1.2)]:
        ry = eval_C_yennie(K, np.array([np.cos(th)]), nz_seg=28)
        T1y, T2y = ry['T1'][0], ry['T2'][0]
        T1a, T2a, Csa, Cla, Cxa, _ = eval_C_feynman(K, th, lam=4e-6, nx=96, nz=64)
        T1b, T2b, Csb, Clb, Cxb, _ = eval_C_feynman(K, th, lam=2e-6, nx=96, nz=64)
        T1r = 2.0 * T1b - T1a
        T2r = 2.0 * T2b - T2a
        d1 = abs(T1r - T1y) / abs(T1y)
        d2 = abs(T2r - T2y) / abs(T2y)
        print(f"  (K={K}, th={th}):")
        print(f"    Yennie C00 pieces: Sig={ry['Cs'][0,0].real:+.4f}, 2Lam={ry['Cl'][0,0].real:+.4f}, Xi={ry['Cx'][0,0].real:+.4f}")
        print(f"    Feyn   C00 pieces: Sig={Csb[0].real:+.4f}, 2Lam={Clb[0].real:+.4f}, Xi={Cxb[0].real:+.4f}")
        print(f"    T1: Yennie={T1y:+.10e}, Feyn(extrap)={T1r:+.10e} (rel diff={d1:.2e})")
        print(f"    T2: Yennie={T2y:+.10e}, Feyn(extrap)={T2r:+.10e} (rel diff={d2:.2e})")
        assert d1 < 1e-5 and d2 < 2e-5, f"Gauge invariance failed: {d1}, {d2}"
    print("  PASS: Independent Feynman-gauge and Yennie-gauge form factors agree!")

    # -------------------------------------------------------------------------
    # CHECK 3: Exact Small-K Pinch Theorem & Low's Magnetic-Moment Theorem
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Exact Small-K Pinch Formula & Low's Theorem (K = 1e-5)")
    K_ir = 1e-5
    for u in [0.0, 0.5, 1.0, 2.0, 5.0]:
        r = eval_C_yennie(K_ir, np.array([0.5 * u * K_ir]), nz_seg=28)
        c00_num = r['Ct'][0, 0].real
        c11_num = r['Ct'][0, 1].real
        c00_th = (-(16.0/3.0)*np.log(K_ir) + 20.0/9.0 - (4.0/3.0)*np.log(1.0 + u**2) - (8.0/3.0)*u*np.arctan(u)) / (1.0 + u**2)
        c11_th = -1.0 / (1.0 + u**2)
        e00 = abs(c00_num - c00_th) / abs(c00_th)
        e11 = abs(c11_num - c11_th) / abs(c11_th)
        print(f"  u={u:3.1f}: C00={c00_num:+11.6f} (th={c00_th:+11.6f}, rel={e00:.2e}) | C11={c11_num:+.8f} (th={c11_th:+.8f}, rel={e11:.2e})")
        assert e00 < 1e-5 and e11 < 1e-5
    print("  PASS: Exact off-shell virtuality log & Low's theorem verified!")

    # -------------------------------------------------------------------------
    # CHECK 4: Published QED Benchmarks (A_50, EGS_P linear recoil, 2203.07515)
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Reproduction of Published QED Benchmarks")
    # 4a. Static limit A_50 = (139/32 - 2 ln 2) pi
    c0_ex = 20.0 / 9.0
    Ka, Kb = 2e-3, 4e-3
    da = (eval_C_yennie(Ka, np.array([0.0]), 28)['Ct'][0, 0].real - (-16.0/3.0*np.log(Ka) + c0_ex)) / Ka**2
    db = (eval_C_yennie(Kb, np.array([0.0]), 28)['Ct'][0, 0].real - (-16.0/3.0*np.log(Kb) + c0_ex)) / Kb**2
    a_f = (db - da) / np.log(Kb / Ka)
    b_f = da - a_f * np.log(Ka)
    I_tiny = Ka * (a_f * (np.log(Ka) - 1.0) + b_f)
    xi, wi = leggauss(40)
    t = 0.5 * (xi + 1.0)
    wt = 0.5 * wi
    L1 = np.log(1.0 / Ka)
    K_lo = Ka * np.exp(L1 * t)
    wK_lo = wt * L1 * K_lo
    I_lo = sum((dK / K**2) * (eval_C_yennie(K, np.array([0.0]), 28)['Ct'][0, 0].real - (-16.0/3.0*np.log(K) + c0_ex))
               for K, dK in zip(K_lo, wK_lo))
    K_hi = 1.0 / (t**2)
    wK_hi = wt * 2.0 / (t**3)
    I_hi = sum((dK / K**2) * eval_C_yennie(K, np.array([0.0]), 28)['Ct'][0, 0].real for K, dK in zip(K_hi, wK_hi))
    A50_num = (4.0 / np.pi) * (I_tiny + I_lo + I_hi + (16.0 / 3.0 - c0_ex))
    A50_ex = (139.0 / 32.0 - 2.0 * np.log(2.0)) * np.pi
    err_A50 = abs(A50_num - A50_ex) / A50_ex
    print(f"  4a. Static Lamb shift A_50:         num={A50_num:+.9f}, exact={A50_ex:+.9f} (rel err={err_A50:.2e})")
    assert err_A50 < 1e-6

    # 4b. Eides-Grotch-Shelyuto (2001) hep-ph/0012372 linear radiative recoil
    A_rec, B_rec = 64.0 / 3.0, -176.0 / 9.0
    def egs_g(K, nphi=64, nz=24):
        ah = 0.5 * K
        phi_max = np.arctan(1.0 / ah)
        pi_, wpi_ = leggauss(nphi)
        phis = 0.5 * phi_max * (pi_ + 1.0)
        wphis = 0.5 * phi_max * wpi_
        c = np.minimum(ah * np.tan(phis), 1.0 - 1e-15)
        s = np.sqrt(np.maximum(0.0, 1.0 - c**2))
        dc = wphis * ah / (np.cos(phis)**2)
        res = eval_C_yennie(K, c, nz_seg=nz)
        r0 = eval_C_yennie(K, np.array([0.0]), nz_seg=nz)
        C = res['Ct']
        C00_0 = r0['Ct'][0, 0].real
        Sg = (C[:, 0] - 2.0 * C[:, 1] - C[:, 2]).real
        return (4.0 / np.pi) * (np.sum(dc * (s * C[:, 0].real - C00_0) / (c**2)) - C00_0 + np.sum(dc * s * Sg))

    Kmin_r = 0.002
    K1 = Kmin_r * np.exp(np.log(1.0 / Kmin_r) * t)
    wK1 = wt * np.log(1.0 / Kmin_r) * K1
    K2 = np.exp(np.log(20.0) * t)
    wK2 = wt * np.log(20.0) * K2
    K3 = 20.0 / (t**2)
    wK3 = wt * 40.0 / (t**3)
    I1 = sum((dK / K) * (egs_g(K) - (A_rec * np.log(K) + B_rec) / K) for K, dK in zip(K1, wK1))
    I2 = sum((dK / K) * egs_g(K) for K, dK in zip(K2, wK2))
    I3 = sum((dK / K) * egs_g(K) for K, dK in zip(K3, wK3))
    r1_ = (egs_g(Kmin_r) - (A_rec * np.log(Kmin_r) + B_rec) / Kmin_r) / Kmin_r
    r2_ = (egs_g(2*Kmin_r) - (A_rec * np.log(2*Kmin_r) + B_rec) / (2*Kmin_r)) / (2*Kmin_r)
    a_t = (r2_ - r1_) / np.log(2.0)
    b_t = r1_ - a_t * np.log(Kmin_r)
    tail_r = Kmin_r * (a_t * (np.log(Kmin_r) - 1.0) + b_t)
    I_rec_num = I1 + I2 + I3 + tail_r - (A_rec + B_rec)
    I_rec_ex = 6.0 * zeta(3) - 2.0 * (np.pi**2) * np.log(2.0) + 0.75 * (np.pi**2) - 14.0
    err_rec = abs(I_rec_num - I_rec_ex) / abs(I_rec_ex)
    print(f"  4b. EGS (2001) linear rad-recoil:   num={I_rec_num:+.7f}, exact={I_rec_ex:+.7f} (rel err={err_rec:.2e})")
    assert err_rec < 5e-4

    # 4c. Eides & Shelyuto (2022) arXiv:2203.07515: Positronium 1L e-factor + 1L VP
    vi, wvi = leggauss(48)
    vs = 0.5 * (vi + 1.0)
    wvs = 0.5 * wvi
    def I1_vp(K):
        return np.sum(wvs * (vs**2) * (1.0 - vs**2 / 3.0) / (4.0 + (1.0 - vs**2) * K**2))

    xi_p, wi_p = leggauss(36)
    tp = 0.5 * (xi_p + 1.0)
    wtp = 0.5 * wi_p
    Ks_vp = np.concatenate([tp**3, 1.0 / (tp**2)])
    dKs_vp = np.concatenate([wtp * 3.0 * tp**2, wtp * 2.0 / (tp**3)])
    pi_n, wpi_n = leggauss(56)
    Js = Jl = Jx = 0.0
    for K, dK in zip(Ks_vp, dKs_vp):
        ah = 0.5 * K
        phi_max = np.arctan(1.0 / ah)
        ts_p = 0.5 * (pi_n + 1.0)
        wts_p = 0.5 * wpi_n
        phis = phi_max * (1.0 - ts_p**2)
        wphis = wts_p * 2.0 * phi_max * ts_p
        c = ah * np.tan(phis)
        s = np.sqrt(np.maximum(0.0, 1.0 - c**2))
        w_ang = 2.0 * s * wphis / (2.0 * K)
        res = eval_C_yennie(K, c, nz_seg=24)
        def contr_DM(C):
            return 0.5 * (C[:, 0]*(4*s**2) + 2*C[:, 1]*(-4*c**2) + C[:, 2]*(-4*c**2) + 2*C[:, 3]*(4j*c*s)).real
        wt_ = 0.25 * (4.0 / np.pi) * (dK / K) * (2.0 * K**2 * I1_vp(K)) * w_ang
        Js += np.sum(wt_ * contr_DM(res['Cs']))
        Jl += np.sum(wt_ * contr_DM(res['Cl']))
        Jx += np.sum(wt_ * contr_DM(res['Cx']))
    Jtot = Js + Jl + Jx
    print(f"  4c. Eides-Shelyuto (2022) 2203.07515: Js={Js:+.6f} (-0.114395), 2Jl={Jl:+.6f} (+0.977677), Jx={Jx:+.6f} (-0.293172), Tot={Jtot:+.6f} (+0.5701(2))")
    assert abs(Js - (-0.114395)) < 2e-6 and abs(Jtot - 0.5701) < 2e-4
    print("  PASS: All three published QED benchmarks reproduced!")

    # -------------------------------------------------------------------------
    # CHECK 5: NEW RESULT -- Positronium Set 6 (x = 1) with Mesh Refinement
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] NEW RESULT: Positronium (x = 1) Gauge-Invariant Set 6 (1L x 1L)")
    grid_vals = []
    for nK, nphi, nz in [(20, 32, 22), (28, 48, 28), (36, 64, 32)]:
        I_val, pT, pD, tail = compute_I_set6(1.0, Kmin=1e-6, nK_seg=nK, nphi=nphi, nz_seg=nz, return_decomp=True)
        c_Ps = -I_val / 8.0
        grid_vals.append((I_val, c_Ps, pT, pD, tail))
        print(f"  Grid ({nK},{nphi},{nz}): I_Set6(1)={I_val:.12f}, c_Ps(1S)={c_Ps:+.12f}, |sum(T)-C|={abs(np.sum(pT)-I_val):.2e}, |sum(D)-C|={abs(np.sum(pD)-I_val):.2e}")

    I_fin, c_Ps_fin, pT_fin, pD_fin, _ = grid_vals[-1]
    conv_diff = abs(grid_vals[-1][0] - grid_vals[-2][0])
    assert conv_diff < 1e-8, f"Convergence check failed: {conv_diff}"
    assert abs(np.sum(pT_fin) - I_fin) < 1e-11
    assert abs(np.sum(pD_fin) - I_fin) < 1e-11

    print("\n  Gauge-invariant (T1, T2) decomposition of Delta E_avg^{Set6,Ps}(1S) [m alpha^7 / pi^3]:")
    for lb, v in zip(["3 T1^2", "-2 sin^2 T1 T2", "+sin^4 T2^2"], pT_fin):
        print(f"    {lb:18s}: {-v/8.0:+.10f}  ({100.0*v/I_fin:6.2f}%)")
    print(f"    {'TOTAL':18s}: {c_Ps_fin:+.10f}")

    # Verify individual (T1, T2) pieces are IR-finite (independent of Kmin=1e-5 vs 1e-6),
    # whereas individual Yennie diagram pairs diverge as ln(1/Kmin) and cancel in the sum!
    I_k5, pT_k5, pD_k5, _ = compute_I_set6(1.0, Kmin=1e-5, nK_seg=28, nphi=48, nz_seg=28, return_decomp=True)
    max_pT_shift = np.max(np.abs(pT_k5 - pT_fin)) / 8.0
    sig_sig_shift = abs(pD_k5[0] - pD_fin[0]) / 8.0
    print(f"\n  IR-finiteness check (Kmin=1e-5 vs 1e-6):")
    print(f"    Individual Yennie Sigma-Sigma shifts by {sig_sig_shift:.4f} (diverges as ln(1/Kmin))")
    print(f"    Gauge-invariant sum & all (T1, T2) pieces shift by <= {max_pT_shift:.2e} (IR-finite!)")
    assert max_pT_shift < 1e-8 and sig_sig_shift > 1.0

    # CODATA 2022 conversions
    alpha = 7.2973525643e-3
    R_inf_c = 3.2898419602500e15
    u_pi3_kHz = (2.0 * R_inf_c / (alpha**2)) * (alpha**7) / ((np.pi**3) * 1e3)
    dE_1S_kHz = c_Ps_fin * u_pi3_kHz
    dE_2S_kHz = dE_1S_kHz / 8.0
    dE_1S2S_kHz = -7.0 / 8.0 * dE_1S_kHz
    print(f"\n  CODATA 2022 unit: m_e c^2 alpha^7 / (pi^3 h) = {u_pi3_kHz:.6f} kHz")
    print(f"  Positronium Set 6 Delta E_avg(1S)          = {dE_1S_kHz:+.6f} kHz")
    print(f"  Positronium Set 6 Delta E_avg(2S)          = {dE_2S_kHz:+.6f} kHz")
    print(f"  Positronium Set 6 Delta E(2^3S_1 - 1^3S_1) = {dE_1S2S_kHz:+.6f} kHz")

    # Updated total of ALL known hard 3-loop spin-independent 2-photon exchange sets (Sets 1-4b + Set 6):
    c_set1 = (np.pi**2 / 4.0) * (-3.510424737926344)  # 2611.25154
    c_set2 = -0.028848                                # 2110.13279
    c_set3 = +0.393966                                # 2110.13279
    c_set4a = +0.570173                               # 2203.07515 (+0.5701(2))
    c_set4b = -0.12947                                # 2306.07748
    c_prev = c_set1 + c_set2 + c_set3 + 0.5701 + c_set4b
    c_new_tot = c_prev + c_Ps_fin
    print(f"  Previous subtotal (Sets 1-4b): 1S = {c_prev:+.5f} m a^7/pi^3 ({c_prev*u_pi3_kHz:+.3f} kHz), 2S-1S = {-7/8*c_prev*u_pi3_kHz:+.3f} kHz")
    print(f"  Updated subtotal (Sets 1-4b+6):1S = {c_new_tot:+.5f} m a^7/pi^3 ({c_new_tot*u_pi3_kHz:+.3f} kHz), 2S-1S = {-7/8*c_new_tot*u_pi3_kHz:+.3f} kHz")

    # -------------------------------------------------------------------------
    # CHECK 6: General Mass-Ratio Function I_Set6(x) & Exact Small-x Theorem
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] General Mass-Ratio Function I_Set6(x) & Exact Small-x Asymptotic")
    # Compute exact analytic leading-log slope c_1 = (8/3) int_0^inf dK C_{00}(K, 0)
    xi_c, wi_c = leggauss(48)
    tc = 0.5 * (xi_c + 1.0)
    wtc = 0.5 * wi_c
    int_C00 = (sum(dK * eval_C_yennie(K, np.array([0.0]), 28)['Ct'][0, 0].real
                   for K, dK in zip(tc**3, wtc * 3.0 * tc**2))
               + sum(dK * eval_C_yennie(K, np.array([0.0]), 28)['Ct'][0, 0].real
                     for K, dK in zip(1.0 / tc**2, wtc * 2.0 / tc**3)))
    c1_exact = (8.0 / 3.0) * int_C00
    print(f"  Analytic leading-log slope c_1 = (8/3) int_0^inf dK C_00(K,0) = {c1_exact:.9f}")

    x_H = 1.0 / 1836.152673426
    x_Mu = 1.0 / 206.7682827
    table_x = [
        ("1/2000", 1.0 / 2000.0),
        ("m_e/m_p (H)", x_H),
        ("1/1000", 1.0 / 1000.0),
        ("m_e/m_mu (Mu)", x_Mu),
        ("1/100", 0.01),
        ("1/20", 0.05),
        ("1/10", 0.1),
        ("1/5", 0.2),
        ("1/2", 0.5),
        ("1 (Ps)", 1.0),
    ]
    rows = []
    for name, xv in table_x:
        val, tail = compute_I_set6(xv, Kmin=1e-5, nK_seg=20, nphi=48, nz_seg=24)
        Ix = val / xv
        c0_eff = Ix - c1_exact * np.log(1.0 / xv)
        # Physical energy shift for Z=1, n=1 in units of m_e alpha^7 / pi^3:
        # Delta E(1S) = - (m_r/m_e)^3 * (m_e/M) * I_Set6(x) * (m_e alpha^7 / pi^3) = - (1/(1+x))^3 * x * I_Set6(x)
        c_1S_ma7 = -((1.0 / (1.0 + xv))**3) * xv * val
        rows.append((name, xv, val, Ix, c0_eff, c_1S_ma7))
        print(f"  {name:14s} (x={xv:.6e}): I_Set6={val:12.8f}, I/x={Ix:11.6f}, I/x-c1*ln(1/x)={c0_eff:+10.5f}, DeltaE(1S)={c_1S_ma7*u_pi3_kHz:+.6f} kHz")

    # Verify small-x slope between x=1/1000 and x=1/2000 matches c1_exact to < 1%!
    slope_small = (rows[0][3] - rows[2][3]) / np.log(2.0)
    rel_slope = abs(slope_small - c1_exact) / c1_exact
    print(f"  Small-x slope check [1/2000..1/1000]: num={slope_small:.6f}, c_1={c1_exact:.6f} (rel diff={rel_slope:.2e})")
    assert rel_slope < 0.01

    # Muonium 1S-2S shift (kHz)
    c_Mu_1S = rows[3][5]
    print(f"  Muonium Set 6 Delta E_avg(1S) = {c_Mu_1S*u_pi3_kHz:+.6f} kHz, 1S-2S = {-7/8*c_Mu_1S*u_pi3_kHz:+.6f} kHz")

    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED! Total runtime: {time.time() - t_start:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
