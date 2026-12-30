#!/usr/bin/env python3
"""
Verification suite for PC-003244 (revision round 2):
First-principles prediction of glass-forming fragility solely from microscopic static structure.

Pure Python 3 + stdlib + numpy + scipy ONLY (no numba, no network, no external files).
Reproduces every quantitative result, numerical bound, off-diagonal pair-mode overlap &
low-density g(r) diagnostic for Derivation 3.1, exact-sum-rule FMT triplet closure,
pair+triplet hard-sphere fragility (under the uncontrolled 3-wavevector/disconnected-norm/
Gaussian-propagator closure), pair-only integral-equation benchmark (IPL RY vs De Michele
et al. 2004, BW HNC), and strictly equilibrated independent MD validation (BW, KA-LJ vs
KA-WCA, SW) quoted in SOLUTION.md.
"""
import base64
import io
import time
import zlib
import numpy as np
from scipy.fft import dst
from scipy.optimize import brentq
from scipy.special import gamma as gamma_fn

R_HS = 0.5  # hard-sphere radius for unit diameter d = 1


# =============================================================================
# Core Microscopic Hard-Sphere Structure & Exact-Sum-Rule FMT (RF, T, WBII, WBIIt)
# =============================================================================

def py_c2(k, phi):
    """Exact 3D Percus-Yevick direct correlation c(k) for hard spheres (d=1)."""
    denom = (1.0 - phi) ** 4
    l1 = (1.0 + 2.0 * phi) ** 2 / denom
    l2 = -(1.0 + 0.5 * phi) ** 2 / denom
    k = np.asarray(k, dtype=float)
    small = np.abs(k) < 1e-4
    ks = np.where(small, 1.0, k)
    s, c = np.sin(ks), np.cos(ks)
    I1_k = np.where(small, 1.0 / 3.0 - k ** 2 / 30.0 + k ** 4 / 840.0, (s - ks * c) / ks ** 3)
    I2_k = np.where(small, 1.0 / 4.0 - k ** 2 / 36.0 + k ** 4 / 960.0,
                    (2.0 * ks * s - (ks ** 2 - 2.0) * c - 2.0) / ks ** 4)
    I4_k = np.where(small, 1.0 / 6.0 - k ** 2 / 48.0 + k ** 4 / 1200.0,
                    ((4.0 * ks ** 3 - 24.0 * ks) * s - (ks ** 4 - 12.0 * ks ** 2 + 24.0) * c + 24.0) / ks ** 6)
    return 4.0 * np.pi * (-l1 * I1_k - 6.0 * phi * l2 * I2_k - 0.5 * phi * l1 * I4_k)


def py_ck_sk(k, phi):
    rho = 6.0 * phi / np.pi
    ck = py_c2(k, phi)
    return ck, 1.0 / (1.0 - rho * ck)


def sph_j(kR):
    """Spherical Bessel functions j0, j1, j2 with small-argument Taylor expansions."""
    x = np.asarray(kR, dtype=float)
    small = np.abs(x) < 1e-4
    xs = np.where(small, 1.0, x)
    j0 = np.where(small, 1.0 - x ** 2 / 6.0 + x ** 4 / 120.0, np.sin(xs) / xs)
    j1 = np.where(small, x / 3.0 - x ** 3 / 30.0 + x ** 5 / 840.0, (np.sin(xs) - xs * np.cos(xs)) / xs ** 2)
    j2 = np.where(small, x ** 2 / 15.0 - x ** 4 / 210.0 + x ** 6 / 7560.0,
                  ((3.0 - xs ** 2) * np.sin(xs) - 3.0 * xs * np.cos(xs)) / xs ** 3)
    return j0, j1, j2


def fmt_weights(k):
    """Fourier-space FMT weight amplitudes (R=0.5, d=1; Pihlajamaa et al. arXiv:2508.14642)."""
    k = np.asarray(k, dtype=float)
    x = k * R_HS
    j0, j1, j2 = sph_j(x)
    small = np.abs(x) < 1e-4
    xs = np.where(small, 1.0, x)
    j1_x = np.where(small, 1.0 / 3.0 - x ** 2 / 30.0 + x ** 4 / 840.0, j1 / xs)
    w0 = j0
    w1 = R_HS * j0
    w2 = 4.0 * np.pi * R_HS ** 2 * j0
    w3 = 4.0 * np.pi * R_HS ** 3 * j1_x
    v1 = R_HS * j1
    v2 = 4.0 * np.pi * R_HS ** 2 * j1
    m2 = -4.0 * np.pi * R_HS ** 2 * j2
    return w0, w1, w2, w3, v1, v2, m2


def _wb2_f_derivs(eta):
    x = eta
    om = 1.0 - x
    L = np.log(om)
    f2_0 = (5.0 - x) / 3.0 + (2.0 / 3.0) * (1.0 / x - 1.0) * L
    f2_1 = -1.0 / 3.0 + (2.0 / 3.0) * (-L / x ** 2 - 1.0 / x)
    f2_2 = (2.0 / 3.0) * (2.0 * L / x ** 3 + 1.0 / (x ** 2 * om) + 1.0 / x ** 2)
    f2_3 = (2.0 / 3.0) * (-6.0 * L / x ** 4 - 4.0 / (x ** 3 * om) + 1.0 / (x ** 2 * om ** 2) - 2.0 / x ** 3)
    f3_0 = 2.0 - (2.0 / 3.0) * (1.0 / x + x) - (2.0 / 3.0) * ((om / x) ** 2) * L
    f3_1 = (2.0 / 3.0) * (2.0 / x ** 2 - 1.0 / x - 1.0 + (2.0 / x ** 3 - 2.0 / x ** 2) * L)
    f3_2 = (2.0 / 3.0) * (-6.0 / x ** 3 + 1.0 / x ** 2 + (-6.0 / x ** 4 + 4.0 / x ** 3) * L)
    f3_3 = (2.0 / 3.0) * (18.0 / x ** 4 - 2.0 / x ** 3 + (24.0 / x ** 5 - 12.0 / x ** 4) * L
                          + (6.0 / x ** 4 - 4.0 / x ** 3) / om)
    return (f2_0, f2_1, f2_2, f2_3), (f3_0, f3_1, f3_2, f3_3)


def fmt_phi_derivs(eta, wb2=False):
    """Exact 2nd and 3rd partial derivatives of Rosenfeld/Tarazona (wb2=False) or WBII/WBIIt (wb2=True) Phi."""
    rho = 6.0 * eta / np.pi
    n0, n1, n2, n3 = rho, rho * R_HS, 4.0 * np.pi * R_HS ** 2 * rho, eta
    om = 1.0 - n3
    r0, r1, r2, r3 = 1.0 / om, 1.0 / om ** 2, 2.0 / om ** 3, 6.0 / om ** 4
    c24 = 1.0 / (24.0 * np.pi)
    s0, s1, s2, s3 = c24 / om ** 2, 2.0 * c24 / om ** 3, 6.0 * c24 / om ** 4, 24.0 * c24 / om ** 5
    if wb2:
        (f2_0, f2_1, f2_2, f2_3), (f3_0, f3_1, f3_2, f3_3) = _wb2_f_derivs(eta)
    else:
        f2_0, f2_1, f2_2, f2_3 = 1.0, 0.0, 0.0, 0.0
        f3_0, f3_1, f3_2, f3_3 = 1.0, 0.0, 0.0, 0.0
    g2_0 = f2_0 * r0
    g2_1 = f2_1 * r0 + f2_0 * r1
    g2_2 = f2_2 * r0 + 2.0 * f2_1 * r1 + f2_0 * r2
    g2_3 = f2_3 * r0 + 3.0 * f2_2 * r1 + 3.0 * f2_1 * r2 + f2_0 * r3
    g3_0 = f3_0 * s0
    g3_1 = f3_1 * s0 + f3_0 * s1
    g3_2 = f3_2 * s0 + 2.0 * f3_1 * s1 + f3_0 * s2
    g3_3 = f3_3 * s0 + 3.0 * f3_2 * s1 + 3.0 * f3_1 * s2 + f3_0 * s3

    P2 = np.zeros((4, 4))
    P2[0, 3] = P2[3, 0] = r0
    P2[1, 2] = P2[2, 1] = g2_0
    P2[1, 3] = P2[3, 1] = g2_1 * n2
    P2[2, 2] = 6.0 * g3_0 * n2
    P2[2, 3] = P2[3, 2] = g2_1 * n1 + 3.0 * g3_1 * n2 ** 2
    P2[3, 3] = n0 * r1 + g2_2 * n1 * n2 + g3_2 * n2 ** 3
    C_v1v2 = -g2_0
    C_v2v2 = -6.0 * g3_0 * n2

    P3 = np.zeros((4, 4, 4))
    def set_sym(i, j, l, val):
        for p in {(i, j, l), (i, l, j), (j, i, l), (j, l, i), (l, i, j), (l, j, i)}:
            P3[p] = val
    set_sym(0, 3, 3, r1)
    set_sym(1, 2, 3, g2_1)
    set_sym(1, 3, 3, g2_2 * n2)
    set_sym(2, 2, 2, 6.0 * g3_0)
    set_sym(2, 2, 3, 6.0 * g3_1 * n2)
    set_sym(2, 3, 3, g2_2 * n1 + 3.0 * g3_2 * n2 ** 2)
    set_sym(3, 3, 3, n0 * r2 + g2_3 * n1 * n2 + g3_3 * n2 ** 3)
    D_3_v1v2 = -g2_1
    D_2_v2v2 = -6.0 * g3_0
    D_3_v2v2 = -6.0 * g3_1 * n2
    C_T = 4.5 * g3_0
    return P2, C_v1v2, C_v2v2, P3, D_3_v1v2, D_2_v2v2, D_3_v2v2, C_T


def c2_fmt(k, eta, wb2=False):
    w0, w1, w2, w3, v1, v2, _ = fmt_weights(k)
    W = np.stack([w0, w1, w2, w3], axis=0)
    P2, C_v1v2, C_v2v2, *_ = fmt_phi_derivs(eta, wb2=wb2)
    return -(np.einsum('ab,a...,b...->...', P2, W, W) + 2.0 * C_v1v2 * v1 * v2 + C_v2v2 * v2 ** 2)


def c3_fmt(q_mag, p_mag, mu, eta, wb2=False, tensorial=False):
    """Fourier-space c3(q, p, mu) from exact FMT functional differentiation."""
    q = np.asarray(q_mag, dtype=float)
    p = np.asarray(p_mag, dtype=float)
    mu = np.asarray(mu, dtype=float)
    k = np.sqrt(np.maximum(q ** 2 + p ** 2 + 2.0 * q * p * mu, 0.0))
    ksafe = np.where(k > 1e-12, k, 1.0)
    d12 = mu
    d13 = np.where(k > 1e-12, -(q + p * mu) / ksafe, 0.0)
    d23 = np.where(k > 1e-12, -(p + q * mu) / ksafe, 0.0)
    wq, wp, wk = fmt_weights(q), fmt_weights(p), fmt_weights(k)
    Wq = np.stack(wq[:4], axis=0)
    Wp = np.stack(wp[:4], axis=0)
    Wk = np.stack(wk[:4], axis=0)
    _, _, _, P3, D_3_v1v2, D_2_v2v2, D_3_v2v2, C_T = fmt_phi_derivs(eta, wb2=wb2)
    sc = np.einsum('abc,a...,b...,c...->...', P3, Wq, Wp, Wk)
    v1q, v2q, m2q = wq[4], wq[5], wq[6]
    v1p, v2p, m2p = wp[4], wp[5], wp[6]
    v1k, v2k, m2k = wk[4], wk[5], wk[6]
    w2q, w3q, w2p, w3p, w2k, w3k = wq[2], wq[3], wp[2], wp[3], wk[2], wk[3]
    sv_3v1v2 = D_3_v1v2 * (
        w3q * (-d23) * (v1p * v2k + v2p * v1k)
        + w3p * (-d13) * (v1q * v2k + v2q * v1k)
        + w3k * (-d12) * (v1q * v2p + v2q * v1p)
    )
    sv_v2v2 = (
        (D_2_v2v2 * w2q + D_3_v2v2 * w3q) * (-d23 * v2p * v2k)
        + (D_2_v2v2 * w2p + D_3_v2v2 * w3p) * (-d13 * v2q * v2k)
        + (D_2_v2v2 * w2k + D_3_v2v2 * w3k) * (-d12 * v2q * v2p)
    )
    total = sc + sv_3v1v2 + sv_v2v2
    if tensorial:
        t_vMv = 2.0 * C_T * (
            -v2p * v2k * m2q * (d12 * d13 - d23 / 3.0)
            - v2q * v2k * m2p * (d12 * d23 - d13 / 3.0)
            - v2q * v2p * m2k * (d13 * d23 - d12 / 3.0)
        )
        trMMM = d12 * d23 * d13 - (d12 ** 2 + d23 ** 2 + d13 ** 2) / 3.0 + 2.0 / 9.0
        t_MMM = -6.0 * C_T * m2q * m2p * m2k * trMMM
        total = total + t_vMv + t_MMM
    return -total


def _phi_raw_3d(n0, n1, n2, n3, nv1, nv2, nm2, mode):
    om = 1.0 - n3
    v12 = np.dot(nv1, nv2)
    v22 = np.dot(nv2, nv2)
    t_base = n2 ** 3 - 3.0 * n2 * v22
    t_tens = 4.5 * (nv2 @ nm2 @ nv2 - np.trace(nm2 @ nm2 @ nm2)) if mode in ('T', 'WBIIt') else 0.0
    if mode in ('RF', 'T'):
        return -n0 * np.log(om) + (n1 * n2 - v12) / om + (t_base + t_tens) / (24.0 * np.pi * om ** 2)
    eta2 = (6.0 * n3 - 3.0 * n3 ** 2 + 6.0 * om * np.log(om)) / (n3 ** 3)
    eta3 = (6.0 * n3 - 9.0 * n3 ** 2 + 6.0 * n3 ** 3 + 6.0 * om ** 2 * np.log(om)) / (4.0 * n3 ** 3)
    f2 = 1.0 + (n3 ** 2 / 9.0) * eta2
    f3 = 1.0 - (4.0 * n3 / 9.0) * eta3
    return -n0 * np.log(om) + f2 * (n1 * n2 - v12) / om + f3 * (t_base + t_tens) / (24.0 * np.pi * om ** 2)


def c3_fmt_fd_rich(qvec, pvec, eta, mode):
    """Independent 3D Richardson-extrapolated functional finite-difference check of FMT c3."""
    kvec = -(qvec + pvec)
    rho = 6.0 * eta / np.pi
    n0b, n1b, n2b, n3b = rho, rho * R_HS, 4.0 * np.pi * R_HS ** 2 * rho, eta
    def w3d(kv):
        km = np.linalg.norm(kv)
        w0, w1, w2, w3, v1, v2, m2 = fmt_weights(km)
        u = kv / km if km > 1e-12 else np.zeros(3)
        return float(w0), float(w1), float(w2), float(w3), -1j * u * v1, -1j * u * v2, m2 * (np.outer(u, u) - np.eye(3) / 3.0)
    wq, wp, wk = w3d(qvec), w3d(pvec), w3d(kvec)
    def eval_h(h):
        val = 0.0j
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                for s3 in (-1, 1):
                    e1, e2, e3 = s1 * h, s2 * h, s3 * h
                    val += (s1 * s2 * s3) * _phi_raw_3d(
                        n0b + e1 * wq[0] + e2 * wp[0] + e3 * wk[0],
                        n1b + e1 * wq[1] + e2 * wp[1] + e3 * wk[1],
                        n2b + e1 * wq[2] + e2 * wp[2] + e3 * wk[2],
                        n3b + e1 * wq[3] + e2 * wp[3] + e3 * wk[3],
                        e1 * wq[4] + e2 * wp[4] + e3 * wk[4],
                        e1 * wq[5] + e2 * wp[5] + e3 * wk[5],
                        e1 * wq[6] + e2 * wp[6] + e3 * wk[6],
                        mode,
                    )
        return float(np.real(-val / (8.0 * h ** 3)))
    h = 4e-3
    return (4.0 * eval_h(h / 2.0) - eval_h(h)) / 3.0


# =============================================================================
# Suite 1: Result 1 — 3D PY MCT Critical Point & Finite-Order GMCT Blowup
# =============================================================================

def run_suite1_mct_gmct():
    print("=" * 78)
    print("SUITE 1: Result 1 — 3D PY Hard-Sphere MCT & Finite-Order GMCT Blowup Law")
    print("=" * 78)
    M = 100
    dk = 0.4
    k = (np.arange(M) + 0.5) * dk
    idx = np.arange(M)
    I, J, L = np.meshgrid(idx, idx, idx, indexing='ij')
    mask = (np.abs(J - L) <= I) & (I <= J + L)
    K, Q, P = k[:, None, None], k[None, :, None], k[None, None, :]

    def mct_at(phi, max_iter=6000):
        rho = 6.0 * phi / np.pi
        ck, sk = py_ck_sk(k, phi)
        pref = rho * sk / (32.0 * np.pi ** 2 * k ** 5) * (dk ** 2)
        V = (K ** 2 + Q ** 2 - P ** 2) * ck[None, :, None] + (K ** 2 + P ** 2 - Q ** 2) * ck[None, None, :]
        W = np.where(mask, (Q * P) * (V ** 2) * sk[None, :, None] * sk[None, None, :], 0.0)
        W2d = W.reshape(M * M, M)
        f = np.ones(M) * 0.9
        for _ in range(max_iter):
            m = pref * ((W2d @ f).reshape(M, M) @ f)
            fn = m / (1.0 + m)
            if np.max(np.abs(fn - f)) < 1e-12:
                f = fn
                break
            f = fn
        return f, pref, W

    f_liq, _, _ = mct_at(0.515900, max_iter=6000)
    assert np.max(f_liq) < 1e-10
    phi_c = 0.515912
    fc, pref, W = mct_at(phi_c, max_iter=6000)
    assert np.max(fc) > 0.80

    W2d = W.reshape(M * M, M)
    dM = 2.0 * pref[:, None] * (W2d @ fc).reshape(M, M)
    Cmat = ((1.0 - fc) ** 2)[:, None] * dM
    evals, evecs = np.linalg.eig(Cmat)
    imax = np.argmax(evals.real)
    ev_max = float(evals[imax].real)
    h_raw = np.abs(evecs[:, imax].real)
    evals_T, evecs_T = np.linalg.eig(Cmat.T)
    l_raw = np.abs(evecs_T[:, np.argmax(evals_T.real)].real)

    Whh = ((W2d @ h_raw).reshape(M, M)) @ h_raw
    lam = float(np.sum(l_raw * ((1.0 - fc) ** 2) * pref * Whh) / np.sum(l_raw * (h_raw ** 2) / (1.0 - fc)))
    S1 = np.sum(l_raw * h_raw)
    S2 = np.sum(l_raw * (h_raw ** 2) / (1.0 - fc))
    l_hat = (S2 / S1 ** 2) * l_raw
    a_exp = brentq(lambda a: gamma_fn(1.0 - a) ** 2 / gamma_fn(1.0 - 2.0 * a) - lam, 0.01, 0.49)
    b_exp = brentq(lambda b: gamma_fn(1.0 + b) ** 2 / gamma_fn(1.0 + 2.0 * b) - lam, 0.01, 0.99)
    gam1 = 0.5 / a_exp + 0.5 / b_exp

    _, pref_p, W_p = mct_at(phi_c + 1e-5, max_iter=1)
    _, pref_m, W_m = mct_at(phi_c - 1e-5, max_iter=1)
    dM_dphi = (pref_p * ((W_p.reshape(M * M, M) @ fc).reshape(M, M) @ fc)
               - pref_m * ((W_m.reshape(M * M, M) @ fc).reshape(M, M) @ fc)) / 2e-5
    C_sep = float(phi_c * np.sum(l_hat * ((1.0 - fc) ** 2) * dM_dphi))

    print(f"  3D PY Hard-Sphere MCT (M=100, dk=0.4):")
    print(f"    liquid max(f)@0.515900 = {np.max(f_liq):.2e}, glass max(f)@0.515912 = {np.max(fc):.5f}, eval_max = {ev_max:.6f}")
    print(f"    phi_c = {phi_c:.6f}, lambda = {lam:.5f}, a = {a_exp:.5f}, b = {b_exp:.5f}, gamma_1 = {gam1:.5f}, C_sep = {C_sep:.4f}")
    assert abs(ev_max - 1.0) < 0.002 and abs(lam - 0.735) < 0.005 and abs(gam1 - 2.465) < 0.01

    # Published Luo & Janssen (JCP 153, 214507 (2020), Table I) finite-N GMCT exponents
    print("\n  Finite-order GMCT Angell fragility using Luo & Janssen (2020) Table I exponents (c_N=A_N=1 baseline):")
    print(f"    {'Closure (Luo & Janssen 2020)':30s} | {'phi_c':>8s} {'gamma':>6s} | {'Delta=3':>7s} | {'Delta=4':>7s} | {'Delta=16':>11s}")
    gmct_cases = [
        ("MF-2[1^2] (standard MCT)", 0.515914, gam1),
        ("MF-3[1^3]",                0.526624, 2.58),
        ("MF-3[2^1 1^1]",            0.533862, 2.71),
        ("MF-4[1^4]",                0.535382, 2.71),
        ("MF-4[3^1 1^1]",            0.546851, 2.95),
        ("MF-5[4^1 1^1]",            0.556824, 3.15),
    ]
    for label, pc_lit, gN in gmct_cases:
        m3 = (gN / np.log(10.0)) * (1.0 + 10.0 ** (3.0 / gN))
        m4 = (gN / np.log(10.0)) * (1.0 + 10.0 ** (4.0 / gN))
        m16 = (gN / np.log(10.0)) * (1.0 + 10.0 ** (16.0 / gN))
        print(f"    {label:30s} | {pc_lit:8.6f} {gN:6.2f} | {m3:7.2f} | {m4:7.2f} | {m16:11.3e}")
        assert m16 > 1.0e5
    m16_csep = (gam1 / np.log(10.0)) * (1.0 + 10.0 ** (16.0 / gam1) / C_sep)
    print(f"    MF-2[1^2] with computed PY C_sep={C_sep:.4f} at Delta=16: m = {m16_csep:.3e}")
    assert m16_csep > 2.0e6
    print("  [PASS] Suite 1 assertions passed.\n")


# =============================================================================
# Suite 2: Numerical Sensitivity Bound of Universal Scalar-S0 PY HS-ECNLE
# =============================================================================

def run_suite2_s0_bound():
    print("=" * 78)
    print("SUITE 2: Numerical Sensitivity Bound of Universal Scalar-S0 PY HS-ECNLE")
    print("=" * 78)
    # Fully UV-converged k-grid (k_max = 800, verified identical to k_max = 400 to 0.01)
    k_hs = np.concatenate([np.linspace(0.02, 100.0, 4000), np.geomspace(100.0, 800.0, 4000)[1:]])

    def hs_ecnle(phi, ac=1.0, r_cage=1.3):
        rho = 6.0 * phi / np.pi
        ck, sk = py_ck_sk(k_hs, phi)
        rck = rho * ck
        A = k_hs ** 2 * (1.0 + 1.0 / sk) / 6.0
        W = (1.0 / (2.0 * np.pi ** 2 * rho)) * k_hs ** 2 * (rck ** 2 * sk) / (1.0 + 1.0 / sk)
        def F(r): return -3.0 * np.log(r) - np.trapezoid(W * np.exp(-A * r ** 2), k_hs)
        def dF(r): return -3.0 / r + 2.0 * r * np.trapezoid(W * A * np.exp(-A * r ** 2), k_hs)
        def d2F(r): return 3.0 / r ** 2 + 2.0 * np.trapezoid(W * A * (1.0 - 2.0 * A * r ** 2) * np.exp(-A * r ** 2), k_hs)
        rs = np.geomspace(5e-4, 0.8, 300)
        dfs = np.array([dF(x) for x in rs])
        idx = np.where(np.diff(np.sign(dfs)) != 0)[0]
        if len(idx) < 2:
            return None
        rL = brentq(dF, rs[idx[0]], rs[idx[0] + 1])
        rB = brentq(dF, rs[idx[1]], rs[idx[1] + 1])
        FB = F(rB) - F(rL)
        K0, KB = d2F(rL), -d2F(rB)
        dr_eff = (3.0 / 32.0) * ((rB - rL) ** 2 / r_cage)
        Fel = ac * 2.0 * np.pi * rho * K0 * (r_cage ** 3) * (dr_eff ** 2)
        S0 = (1.0 - phi) ** 4 / (1.0 + 2.0 * phi) ** 2
        lt = np.log10(2.0 * np.pi / np.sqrt(K0 * KB)) + (FB + Fel) / np.log(10.0)
        return lt, FB, Fel, S0, rL, rB

    phi_c_nle = next(p for p in np.linspace(0.4310, 0.4330, 21) if hs_ecnle(p) is not None)
    print(f"  Verified PY hard-sphere NLE localization onset: phi_c^NLE = {phi_c_nle:.4f} (published: 0.432)")
    assert abs(phi_c_nle - 0.4316) < 0.001

    print(f"\n  Converged (k_max=800) sensitivity m_S0 = -d log10(tau/tau_s)/d ln S0 (conditional on d ln S0/d ln T >= 1):")
    print(f"  {'r_cage':>6s} {'a_c':>4s} {'Delta':>5s} | {'phi_g':>8s} {'rL':>7s} {'FB':>6s} {'Fel':>6s} | {'m_S0':>7s} | {'m_P(HS-PY)':>10s}")
    bounds = {}
    for r_cage in [1.3, 1.5]:
        for ac in [1.0, 0.0]:
            for Delta in [14.0, 16.0]:
                phi_hi = 0.72 if ac == 0.0 else 0.65
                phi_g = brentq(lambda p: hs_ecnle(p, ac=ac, r_cage=r_cage)[0] - Delta, 0.50, phi_hi, xtol=1e-6)
                dp = 2e-4
                lp, _, _, S0p, *_ = hs_ecnle(phi_g + dp, ac=ac, r_cage=r_cage)
                lm, _, _, S0m, *_ = hs_ecnle(phi_g - dp, ac=ac, r_cage=r_cage)
                _, FB, Fel, S00, rL, _ = hs_ecnle(phi_g, ac=ac, r_cage=r_cage)
                m_s0 = -(lp - lm) / np.log(S0p / S0m)
                Z_pyc = (1.0 + phi_g + phi_g ** 2) / (1.0 - phi_g) ** 3
                m_P_hs = ((lp - lm) / np.log((phi_g + dp) / (phi_g - dp))) * (Z_pyc * S00)
                bounds[(r_cage, ac, Delta)] = (m_s0, m_P_hs, phi_g, FB, Fel)
                print(f"  {r_cage:6.1f} {ac:4.1f} {Delta:5.0f} | {phi_g:8.5f} {rL:7.5f} {FB:6.2f} {Fel:6.2f} | {m_s0:7.2f} | {m_P_hs:10.2f}")

    assert 47.0 < bounds[(1.3, 1.0, 16.0)][0] < 48.0
    assert 48.3 < bounds[(1.5, 1.0, 16.0)][0] < 49.2
    assert 41.6 < bounds[(1.3, 1.0, 14.0)][0] < 42.5
    assert 17.2 < bounds[(1.3, 0.0, 16.0)][0] < 18.2
    print("  Note: bound m >= m_S0 holds strictly ONLY when d ln S0/d ln T >= 1; it can fail for")
    print("        anomalous liquids such as SiO2 where dK_T/dT > 0 (d kappa_T/dT < 0).")
    print("  [PASS] Suite 2 assertions passed.\n")
    return bounds


# =============================================================================
# Core Multi-Component & Single-Component Anderson-Accelerated OZ Solvers
# =============================================================================

def solve_oz_1c(r, u_beta, rho, closure='RY', alpha_ry=0.5, gamma_init=None,
                tol=1e-8, max_iter=1000, mix=0.18, m_and=5):
    M = len(r)
    dr = r[1] - r[0]
    dk = np.pi / ((M + 1) * dr)
    k = np.arange(1, M + 1) * dk
    def ft_3d(fr): return (2.0 * np.pi * dr / k) * dst(r * fr, type=1)
    def ift_3d(fk): return (dk / (4.0 * np.pi ** 2 * r)) * dst(k * fk, type=1)
    exp_neg_u = np.exp(-np.clip(u_beta, -50.0, 500.0))
    gamma = np.zeros(M) if gamma_init is None else gamma_init.copy()

    def eval_F(gam):
        if closure == 'HNC':
            g = exp_neg_u * np.exp(np.clip(gam, -50.0, 50.0))
        elif closure == 'PY':
            g = exp_neg_u * (1.0 + gam)
        else:
            f_ry = 1.0 - np.exp(-alpha_ry * r)
            arg = f_ry * gam
            small = np.abs(arg) < 1e-8
            safe_arg = np.where(small, 1.0, arg)
            ratio = np.where(small, 1.0 + 0.5 * arg + arg ** 2 / 6.0,
                             np.expm1(np.clip(arg, -50.0, 50.0)) / safe_arg)
            g = exp_neg_u * (1.0 + gam * ratio)
        c = g - 1.0 - gam
        ck = ft_3d(c)
        denom = 1.0 - rho * ck
        if np.any(denom <= 1e-6):
            return None, g, c, ck
        hk = ck / denom
        return ift_3d(hk - ck) - gam, g, c, ck

    X_hist, R_hist = [], []
    err = 1e9
    for _ in range(max_iter):
        res, g, c, ck = eval_F(gamma)
        if res is None:
            gamma *= 0.85
            X_hist.clear(); R_hist.clear()
            continue
        err = np.max(np.abs(res))
        if err < tol:
            break
        X_hist.append(gamma.copy()); R_hist.append(res.copy())
        if len(X_hist) > m_and:
            X_hist.pop(0); R_hist.pop(0)
        if len(R_hist) >= 2:
            n_h = len(R_hist)
            dR = np.column_stack([R_hist[i + 1] - R_hist[i] for i in range(n_h - 1)])
            dX = np.column_stack([X_hist[i + 1] - X_hist[i] for i in range(n_h - 1)])
            coef, _, _, _ = np.linalg.lstsq(dR, R_hist[-1], rcond=1e-12)
            gam_cand = X_hist[-1] - dX @ coef + mix * (R_hist[-1] - dR @ coef)
            res_c, _, _, _ = eval_F(gam_cand)
            if res_c is None or np.max(np.abs(res_c)) > 10.0 * err:
                gamma = gamma + 0.05 * res
                X_hist.clear(); R_hist.clear()
            else:
                gamma = gam_cand
        else:
            gamma = gamma + mix * res
    _, g, c, ck = eval_F(gamma)
    sk = 1.0 / (1.0 - rho * ck)
    c0 = 4.0 * np.pi * np.trapezoid(r ** 2 * c, r)
    return dict(r=r, k=k, g=g, c=c, ck=ck, sk=sk, s0=1.0 / (1.0 - rho * c0), gamma=gamma, err=err)


def solve_multicomp_oz(r, u_beta, rho_vec, closure='HNC', gamma_init=None,
                       tol=1e-7, max_iter=800, mix=0.15, m_and=6):
    nu, _, M = u_beta.shape
    dr = r[1] - r[0]
    dk = np.pi / ((M + 1) * dr)
    k = np.arange(1, M + 1) * dk
    sq_rho = np.sqrt(rho_vec)
    sq_rho_mat = np.outer(sq_rho, sq_rho)
    def ft_3d(fr): return (2.0 * np.pi * dr / k)[None, None, :] * dst(r[None, None, :] * fr, type=1, axis=-1)
    def ift_3d(fk): return (dk / (4.0 * np.pi ** 2 * r))[None, None, :] * dst(k[None, None, :] * fk, type=1, axis=-1)
    exp_neg_u = np.exp(-np.clip(u_beta, -60.0, 500.0))
    gam = np.zeros((nu, nu, M)) if gamma_init is None else gamma_init.copy()
    iu = np.triu_indices(nu)
    def pack(arr): return arr[iu[0], iu[1], :].ravel()
    def unpack(vec):
        arr = np.zeros((nu, nu, M))
        vals = vec.reshape(-1, M)
        for idx_p, (a, b) in enumerate(zip(iu[0], iu[1])):
            arr[a, b, :] = vals[idx_p]; arr[b, a, :] = vals[idx_p]
        return arr
    I_nu = np.eye(nu)[None, :, :]

    def eval_F(g_in):
        g = exp_neg_u * np.exp(np.clip(g_in, -60.0, 60.0)) if closure == 'HNC' else exp_neg_u * (1.0 + g_in)
        c = g - 1.0 - g_in
        ck = ft_3d(c)
        Ctil = (sq_rho_mat[:, :, None] * ck).transpose(2, 0, 1)
        Amat = I_nu - Ctil
        dets = np.linalg.det(Amat)
        if np.any(dets <= 1e-10) or np.any(np.isnan(dets)):
            return None, g, c, ck, None
        Htil = np.linalg.solve(Amat, Ctil)
        Stil = I_nu + Htil
        hk = (Htil.transpose(1, 2, 0)) / sq_rho_mat[:, :, None]
        return ift_3d(hk - ck) - g_in, g, c, ck, Stil

    X_hist, R_hist = [], []
    err = 1e9
    for _ in range(max_iter):
        res, g, c, ck, Stil = eval_F(gam)
        if res is None:
            gam *= 0.8
            X_hist.clear(); R_hist.clear()
            continue
        err = np.max(np.abs(res))
        if err < tol:
            break
        X_hist.append(pack(gam)); R_hist.append(pack(res))
        if len(X_hist) > m_and:
            X_hist.pop(0); R_hist.pop(0)
        if len(R_hist) >= 2:
            n_h = len(R_hist)
            dR = np.column_stack([R_hist[i + 1] - R_hist[i] for i in range(n_h - 1)])
            dX = np.column_stack([X_hist[i + 1] - X_hist[i] for i in range(n_h - 1)])
            coef, _, _, _ = np.linalg.lstsq(dR, R_hist[-1], rcond=1e-12)
            g_cand = unpack(X_hist[-1] - dX @ coef + mix * (R_hist[-1] - dR @ coef))
            res_c, _, _, _, _ = eval_F(g_cand)
            if res_c is None or np.max(np.abs(res_c)) > 10.0 * err:
                gam = gam + 0.05 * res
                X_hist.clear(); R_hist.clear()
            else:
                gam = g_cand
        else:
            gam = gam + mix * res
    _, g, c, ck, Stil = eval_F(gam)
    rho_tot = np.sum(rho_vec)
    sq_x = np.sqrt(rho_vec / rho_tot)
    S_NN = np.einsum('a,kab,b->k', sq_x, Stil, sq_x)
    return dict(r=r, k=k, g=g, c=c, ck=ck, Stil=Stil, S_NN=S_NN, S0=S_NN[0], gam=gam, err=err, rho_vec=rho_vec)


def direct_ecnle_1c(res, rho):
    k, sk, ck = res['k'], res['sk'], res['ck']
    rck = rho * ck
    r_grid, g = res['r'], res['g']
    i_pk = np.argmax(g)
    i_min = i_pk + 1
    while i_min < len(g) - 1 and g[i_min + 1] <= g[i_min]:
        i_min += 1
    r_cage = r_grid[i_min]
    A = k ** 2 * (1.0 + 1.0 / sk) / 6.0
    W = (1.0 / (2.0 * np.pi ** 2 * rho)) * k ** 2 * (rck ** 2 * sk) / (1.0 + 1.0 / sk)
    def F(x): return -3.0 * np.log(x) - np.trapezoid(W * np.exp(-A * x ** 2), k)
    def dF(x): return -3.0 / x + 2.0 * x * np.trapezoid(W * A * np.exp(-A * x ** 2), k)
    def d2F(x): return 3.0 / x ** 2 + 2.0 * np.trapezoid(W * A * (1.0 - 2.0 * A * x ** 2) * np.exp(-A * x ** 2), k)
    rs = np.geomspace(1e-3, 1.0, 260)
    dfs = np.array([dF(x) for x in rs])
    idx = np.where(np.diff(np.sign(dfs)) != 0)[0]
    if len(idx) < 2:
        return None
    rL = brentq(dF, rs[idx[0]], rs[idx[0] + 1])
    rB = brentq(dF, rs[idx[1]], rs[idx[1] + 1])
    FB = F(rB) - F(rL)
    K0, KB = d2F(rL), -d2F(rB)
    dr_eff = (3.0 / 32.0) * ((rB - rL) ** 2 / r_cage)
    Fel = 2.0 * np.pi * rho * K0 * (r_cage ** 3) * (dr_eff ** 2)
    ltau = np.log10(2.0 * np.pi / np.sqrt(K0 * KB)) + (FB + Fel) / np.log(10.0)
    return dict(r_cage=r_cage, S0=res['s0'], FB=FB, Fel=Fel, log10_tau=ltau)


def direct_ecnle_mc(res, r_lo_per_sp=None):
    k, Stil, ck = res['k'], res['Stil'], res['ck']
    r_grid, g, rho_vec = res['r'], res['g'], res['rho_vec']
    rho_tot = np.sum(rho_vec)
    x_vec = rho_vec / rho_tot
    nu = len(rho_vec)
    sq_rho = np.sqrt(rho_vec)
    evals, evecs = np.linalg.eigh(Stil)
    evals = np.maximum(evals, 1e-10)
    inv_lam = 1.0 / evals
    A_ka = (k[:, None] ** 2) * (1.0 + inv_lam) / 6.0

    sp_out = []
    for alpha in range(nu):
        w = (sq_rho[:, None] * ck[alpha, :, :]).T
        uTw = np.einsum('mga,mg->ma', evecs, w)
        W_ka = (1.0 / (2.0 * np.pi ** 2)) * (k[:, None] ** 2) * (uTw ** 2) * evals / (1.0 + inv_lam)
        def F(x): return -3.0 * np.log(x) - np.trapezoid(np.sum(W_ka * np.exp(-A_ka * x ** 2), axis=1), k)
        def dF(x): return -3.0 / x + 2.0 * x * np.trapezoid(np.sum(W_ka * A_ka * np.exp(-A_ka * x ** 2), axis=1), k)
        def d2F(x): return 3.0 / x ** 2 + 2.0 * np.trapezoid(np.sum(W_ka * A_ka * (1.0 - 2.0 * A_ka * x ** 2) * np.exp(-A_ka * x ** 2), axis=1), k)
        rs = np.geomspace(1e-3, 1.5, 260)
        dfs = np.array([dF(x) for x in rs])
        idx = np.where(np.diff(np.sign(dfs)) != 0)[0]
        if len(idx) < 2:
            return None
        rL = brentq(dF, rs[idx[0]], rs[idx[0] + 1])
        rB = brentq(dF, rs[idx[1]], rs[idx[1] + 1])
        FB = F(rB) - F(rL)
        K0, KB = d2F(rL), -d2F(rB)
        g_a = np.tensordot(x_vec, g[alpha, :, :], axes=(0, 0))
        if r_lo_per_sp is None:
            i_pk = np.argmax(g_a)
            i_min = i_pk + 1
            while i_min < len(g_a) - 1 and g_a[i_min + 1] <= g_a[i_min]:
                i_min += 1
            r_cage = r_grid[i_min]
        else:
            m_srch = (r_grid >= r_lo_per_sp[alpha]) & (r_grid <= 2.15)
            r_cage = r_grid[m_srch][np.argmin(g_a[m_srch])]
        Z_a = 4.0 * np.pi * rho_tot * np.trapezoid(r_grid[r_grid <= r_cage] ** 2 * g_a[r_grid <= r_cage],
                                                   r_grid[r_grid <= r_cage])
        dr_eff = (3.0 / 32.0) * ((rB - rL) ** 2 / r_cage)
        sp_out.append(dict(rL=rL, rB=rB, FB=FB, K0=K0, KB=KB, r_cage=r_cage, Z=Z_a, dr_eff=dr_eff))
    K0_mix = sum(x_vec[a] * sp_out[a]['K0'] for a in range(nu))
    for a in range(nu):
        s = sp_out[a]
        s['Fel'] = 2.0 * np.pi * rho_tot * K0_mix * (s['r_cage'] ** 3) * (s['dr_eff'] ** 2)
        s['log10_tau'] = np.log10(2.0 * np.pi / np.sqrt(s['K0'] * s['KB'])) + (s['FB'] + s['Fel']) / np.log(10.0)
    return sp_out


# =============================================================================
# Suite 3: Result 3 — Uncontrolled 3-Wavevector Projection Diagnostic, FMT & HS m^(2+3)
# =============================================================================

def run_suite3_triplet_fmt():
    print("=" * 78)
    print("SUITE 3: Result 3 — 3-Wavevector Projection Audit, Exact-Sum-Rule FMT & HS Fragility")
    print("=" * 78)
    # 3A: Algebraic cancellation of [S(q)-1][S(p)-1] inside the 3-wavevector truncation (k' in {k, q, p})
    rng = np.random.default_rng(2026)
    Sq = rng.uniform(0.2, 4.0, 1000)
    Sp = rng.uniform(0.2, 4.0, 1000)
    Sk = rng.uniform(0.2, 4.0, 1000)
    rho2_c3 = rng.uniform(-3.0, 3.0, 1000)
    S3 = Sk * Sq * Sp * (1.0 + rho2_c3)
    residual = (S3 - Sq - Sp + 1.0) - ((Sk - 1.0) / Sk) * S3 - (Sq - 1.0) * (Sp - 1.0)
    max_alg_err = float(np.max(np.abs(residual - Sq * Sp * rho2_c3)))
    print(f"  3A. 3-wavevector truncation algebraic cancellation max error (1000 triples): {max_alg_err:.3e}")
    assert max_alg_err < 1e-13

    # 3A2: Explicit audit of omitted O(1) off-diagonal pair-mode overlaps & low-density g(r) mismatch
    # (1) Exact overlap identity <A(k')|B(q,p)> = S^(4)(k',-q,-p) - S^(3)(k',-p) - S^(3)(k',-q) + S(k')
    #     and exact pair-mode Gram matrix G_{k',k} = (N S(k) - S(k)^2) delta_{k',k} + (S^(3)(k',-k) - S(k')S(k))(1 - delta_{k',k})
    rng_ov = np.random.default_rng(42)
    N_ov = 20; L_ov = 5.0; pos_ov = rng_ov.uniform(0.0, L_ov, (N_ov, 3))
    ku = 2.0 * np.pi / L_ov
    qv_ov = ku * np.array([1.0, 0.0, 0.0]); pv_ov = ku * np.array([0.0, 1.0, 0.0]); kv_ov = qv_ov + pv_ov
    def _rk(kv): return np.sum(np.exp(1j * (pos_ov @ kv)))
    max_ov_err = 0.0
    max_gram_err = 0.0
    Sk_ov = float(abs(_rk(kv_ov)) ** 2 / N_ov)
    for kv_p in [ku * np.array([1.0, 1.0, 1.0]), kv_ov, qv_ov, pv_ov]:
        Skp_ov = float(abs(_rk(kv_p)) ** 2 / N_ov)
        lv = []; gv = []
        for i in range(N_ov):
            A_kp = np.exp(-1j * np.dot(kv_p, pos_ov[i])) * _rk(kv_p)
            A_k  = np.exp(-1j * np.dot(kv_ov, pos_ov[i])) * _rk(kv_ov)
            B_qp = np.exp(-1j * np.dot(kv_ov, pos_ov[i])) * (_rk(qv_ov) - np.exp(1j * np.dot(qv_ov, pos_ov[i]))) * (_rk(pv_ov) - np.exp(1j * np.dot(pv_ov, pos_ov[i])))
            lv.append(A_kp * np.conj(B_qp))
            gv.append((A_kp - Skp_ov) * np.conj(A_k - Sk_ov))
        lhs_ov = np.mean(lv)
        rhs_ov = (_rk(kv_ov - kv_p) * _rk(kv_p) * _rk(-qv_ov) * _rk(-pv_ov)
                  - _rk(pv_ov - kv_p) * _rk(kv_p) * _rk(-pv_ov)
                  - _rk(qv_ov - kv_p) * _rk(kv_p) * _rk(-qv_ov)
                  + _rk(-kv_p) * _rk(kv_p)) / N_ov
        max_ov_err = max(max_ov_err, float(abs(lhs_ov - rhs_ov)))
        lhs_g = np.mean(gv)
        rhs_g = (N_ov * Sk_ov - Sk_ov ** 2) if np.allclose(kv_p, kv_ov) else (_rk(kv_ov - kv_p) * _rk(kv_p) * _rk(-kv_ov) / N_ov - Skp_ov * Sk_ov)
        max_gram_err = max(max_gram_err, float(abs(lhs_g - rhs_g)))
    assert max_ov_err < 1e-13 and max_gram_err < 1e-13

    # (2) Low-density diagonal-in-k force projection P_2^diag F_1 = g(r) f(r) & IPL M_s^(2)(0)/M_s^exact(0) = 2^{-(2-1/n)}
    r_ld = np.linspace(1e-4, 6.0, 4000)
    u_gc = 3.0 * np.exp(-r_ld ** 2); du_gc = -6.0 * r_ld * np.exp(-r_ld ** 2)
    g_gc = np.exp(-u_gc); h_gc = g_gc - 1.0; h2_gc = h_gc ** 2
    k_ld = np.linspace(0.01, 40.0, 2000)
    hk_ld = np.array([4.0 * np.pi * np.trapezoid(r_ld ** 2 * h_gc * np.sin(kv * r_ld) / (kv * r_ld), r_ld) for kv in k_ld])
    r_pr = 0.7; f_ex_pr = -6.0 * r_pr * np.exp(-r_pr ** 2); g_pr = float(np.exp(-3.0 * np.exp(-r_pr ** 2)))
    j1_pr = (np.sin(k_ld * r_pr) - k_ld * r_pr * np.cos(k_ld * r_pr)) / (k_ld * r_pr) ** 2
    f_dg_pr = float((1.0 / (2.0 * np.pi ** 2)) * np.trapezoid(k_ld ** 3 * hk_ld * j1_pr, k_ld))
    assert abs(f_dg_pr - g_pr * f_ex_pr) / abs(g_pr * f_ex_pr) < 1e-4

    rr_n = np.linspace(0.4, 3.0, 12000)
    uu_12 = np.minimum((1.0 / rr_n) ** 12, 200.0)
    du_12 = np.where((1.0 / rr_n) ** 12 < 200.0, -12.0 * (1.0 / rr_n) ** 13, 0.0)
    gg_12 = np.exp(-uu_12)
    ratio_m12_num = float(np.trapezoid(rr_n ** 2 * (gg_12 ** 2) * du_12 ** 2, rr_n) / np.trapezoid(rr_n ** 2 * gg_12 * du_12 ** 2, rr_n))
    ratio_m12_ana = 2.0 ** (-(2.0 - 1.0 / 12.0))
    assert abs(ratio_m12_num - ratio_m12_ana) < 1e-3
    # Hard-sphere limit (n -> inf): <P_2^diag F_1 | A> / <F_1 | A> -> 1/2
    rr_hs = np.linspace(0.5, 2.5, 16000)
    hs_half_vals = []
    for n_h in [24, 96]:
        uu_h = np.minimum((1.0 / rr_hs) ** n_h, 200.0)
        du_h = np.where((1.0 / rr_hs) ** n_h < 200.0, -n_h * (1.0 / rr_hs) ** (n_h + 1), 0.0)
        gg_h = np.exp(-uu_h)
        j1_h = (np.sin(7.0 * rr_hs) - 7.0 * rr_hs * np.cos(7.0 * rr_hs)) / (7.0 * rr_hs) ** 2
        hs_half_vals.append(float(np.trapezoid(rr_hs ** 2 * (gg_h ** 2) * (-du_h) * j1_h, rr_hs) / np.trapezoid(rr_hs ** 2 * gg_h * (-du_h) * j1_h, rr_hs)))
    assert abs(hs_half_vals[-1] - 0.5) < 0.04

    # (3) O(rho^2) B_dist residual vs V_kept for Gaussian core (equilateral q=p=k=3.0)
    k_c3 = np.linspace(0.0, 25.0, 1251)
    def _ft_rad(fr):
        out = np.empty_like(k_c3)
        out[0] = 4.0 * np.pi * np.trapezoid(r_ld ** 2 * fr, r_ld)
        for ii in range(1, len(k_c3)):
            kr = k_c3[ii] * r_ld
            out[ii] = 4.0 * np.pi * np.trapezoid(r_ld ** 2 * fr * np.sin(kr) / kr, r_ld)
        return out
    hk_c3, h2k_c3 = _ft_rad(h_gc), _ft_rad(h2_gc)
    Q0 = 3.0
    qv0 = np.array([Q0 * np.sqrt(3.0) / 2.0, 0.0, 0.5 * Q0])
    pv0 = np.array([-Q0 * np.sqrt(3.0) / 2.0, 0.0, 0.5 * Q0])
    s1 = np.linspace(-10.0, 10.0, 51); ds1 = s1[1] - s1[0]
    SX, SY, SZ = np.meshgrid(s1, s1, s1, indexing='ij')
    sm = np.sqrt(SX ** 2 + SY ** 2 + SZ ** 2)
    qms = np.sqrt((qv0[0] - SX) ** 2 + (qv0[1] - SY) ** 2 + (qv0[2] - SZ) ** 2)
    pps = np.sqrt((pv0[0] + SX) ** 2 + (pv0[1] + SY) ** 2 + (pv0[2] + SZ) ** 2)
    hs_v = np.interp(sm, k_c3, hk_c3, right=0.0)
    hq_v = np.interp(qms, k_c3, hk_c3, right=0.0)
    hp_v = np.interp(pps, k_c3, hk_c3, right=0.0)
    h2q_v = np.interp(qms, k_c3, h2k_c3, right=0.0)
    c3_ring_gc = float(np.sum(hs_v * hq_v * hp_v) * ds1 ** 3 / (2.0 * np.pi) ** 3)
    V_kept_gc = Q0 * c3_ring_gc
    hQ = float(np.interp(Q0, k_c3, hk_c3)); h2Q = float(np.interp(Q0, k_c3, h2k_c3))
    p1_z = -0.5 * qv0[2] * h2Q * hQ
    p2_z = -0.5 * Q0 * h2Q * hQ
    p3_z = -0.5 * float(np.sum((qv0[2] - SZ) * h2q_v * hs_v * hp_v) * ds1 ** 3 / (2.0 * np.pi) ** 3)
    res_dist_gc = 2.0 * (p1_z + p2_z + p3_z)
    ratio_gc_off = abs(V_kept_gc - res_dist_gc) / abs(V_kept_gc)
    assert ratio_gc_off > 0.5

    # (4) 2-particle coincidence piece Delta_off^(IIa) vs V_kept for PY hard spheres at phi=0.05 & 0.50
    # Evaluate exact UV-converged value via Parseval's real-space identity (c_PY(r)=0 for r>1, h_PY(r)=-1 for r<1,
    # Dirichlet midpoint [h(1-) + h(1+)]/2 at the r=1 jump), cross-checked against direct 2D Fourier quadrature.
    rr_rs = np.linspace(1e-6, 1.0, 20000)
    kp_ov = np.concatenate([np.linspace(0.05, 60.0, 400), np.linspace(60.0, 200.0, 200)[1:]])
    dkp_ov = np.gradient(kp_ov); mun_ov, muw_ov = np.polynomial.legendre.leggauss(48)
    KP_ov, MU_ov = np.meshgrid(kp_ov, mun_ov, indexing='ij')
    DKP_ov, WMU_ov = np.meshgrid(dkp_ov, muw_ov, indexing='ij')
    hs_ov_ratios = {}
    for phi_ov in [0.05, 0.50]:
        rho_ov = 6.0 * phi_ov / np.pi
        denom_ov = (1.0 - phi_ov) ** 4
        l1_ov = (1.0 + 2.0 * phi_ov) ** 2 / denom_ov
        l2_ov = -(1.0 + 0.5 * phi_ov) ** 2 / denom_ov
        c_1m = -l1_ov - 6.0 * phi_ov * l2_ov - 0.5 * phi_ov * l1_ov
        g_1p = (1.0 + 0.5 * phi_ov) / (1.0 - phi_ov) ** 2
        dcdr_in = -6.0 * phi_ov * l2_ov - 1.5 * phi_ov * l1_ov * rr_rs ** 2
        h_avg_1 = 0.5 * (-1.0 + (g_1p - 1.0))
        ckp_ov = py_c2(KP_ov, phi_ov)
        hs_ov_ratios[phi_ov] = {}
        for kv_t in [3.0, 7.0, 10.0, 13.0]:
            j1_in = (np.sin(kv_t * rr_rs) - kv_t * rr_rs * np.cos(kv_t * rr_rs)) / (kv_t * rr_rs) ** 2
            j1_1 = (np.sin(kv_t) - kv_t * np.cos(kv_t)) / kv_t ** 2
            I_iia = float(-4.0 * np.pi * rho_ov * (np.trapezoid(rr_rs ** 2 * j1_in * dcdr_in * (-1.0), rr_rs) + j1_1 * (-c_1m) * h_avg_1))
            km_ov = np.sqrt(np.maximum(kv_t ** 2 + KP_ov ** 2 - 2.0 * kv_t * KP_ov * MU_ov, 1e-12))
            _, skm_ov = py_ck_sk(km_ov, phi_ov)
            I_iia_ft = float((1.0 / (4.0 * np.pi ** 2)) * np.sum(KP_ov ** 3 * MU_ov * ckp_ov * (skm_ov - 1.0) * DKP_ov * WMU_ov))
            assert abs(I_iia_ft - I_iia) / abs(I_iia) < 0.10
            c3_t = float(c3_fmt(kv_t, kv_t, -0.5, phi_ov, wb2=False, tensorial=False))
            _, sk_t = py_ck_sk(kv_t, phi_ov)
            Vk_t = kv_t * (sk_t ** 2) * (rho_ov ** 2) * c3_t
            hs_ov_ratios[phi_ov][kv_t] = (Vk_t, I_iia, abs(I_iia / Vk_t))
    assert hs_ov_ratios[0.05][7.0][2] > 50.0 and hs_ov_ratios[0.50][7.0][2] > 0.5
    print(f"  3A2. Uncontrolled projection / O(1) off-diagonal overlap diagnostic:")
    print(f"      Exact <A(k')|B(q,p)> = S^(4)-S^(3)-S^(3)+S max err = {max_ov_err:.3e}; Gram matrix G_{{k',k}} max err = {max_gram_err:.3e}")
    print(f"      Low-density P_2^diag F_1 = g(r)f(r) check (Gaussian core r=0.7): g*f={g_pr*f_ex_pr:.6f}, Fourier={f_dg_pr:.6f}")
    print(f"      Low-density IPL n=12 M_s^(2),diag(0)/M_s^exact(0): num={ratio_m12_num:.6f}, exact 2^-(2-1/12)={ratio_m12_ana:.6f} (n->inf: 0.25); <P_2^diag F_1|A>/<F_1|A> at k=7: n=24 -> {hs_half_vals[0]:.3f}, n=96 -> {hs_half_vals[1]:.3f} (HS limit: 0.500)")
    print(f"      Low-density O(rho^2) B_dist (Gaussian core, q=p=k=3): V_kept={V_kept_gc:+.4f}, exact_res={res_dist_gc:+.4f}, |Delta_off/V_kept|={ratio_gc_off:.3f}")
    print(f"      PY HS exact Parseval |Delta_off^(IIa)/V_kept| at q=p=k=(3,7,10,13): phi=0.05 -> ({hs_ov_ratios[0.05][3.0][2]:.2f}, {hs_ov_ratios[0.05][7.0][2]:.2f}, {hs_ov_ratios[0.05][10.0][2]:.2f}, {hs_ov_ratios[0.05][13.0][2]:.2f}); phi=0.50 -> ({hs_ov_ratios[0.50][3.0][2]:.2f}, {hs_ov_ratios[0.50][7.0][2]:.3f}, {hs_ov_ratios[0.50][10.0][2]:.2f}, {hs_ov_ratios[0.50][13.0][2]:.2f})")

    # 3B: Exact multi-component 50:50 species-splitting invariance
    M = 512; dr = 0.025; r = np.arange(1, M + 1) * dr
    u_hs = np.where(r < 1.0, 1e6, 0.0)
    rho_hs = 6.0 * 0.58 / np.pi
    r1 = solve_multicomp_oz(r, u_hs[None, None, :], np.array([rho_hs]), closure='PY')
    r2 = solve_multicomp_oz(r, np.broadcast_to(u_hs, (2, 2, M)).copy(), np.array([0.5 * rho_hs, 0.5 * rho_hs]), closure='PY')
    o1, o2 = direct_ecnle_mc(r1)[0], direct_ecnle_mc(r2)[0]
    rel_fb = abs(o1['FB'] - o2['FB']) / o1['FB']
    rel_fel = abs(o1['Fel'] - o2['Fel']) / o1['Fel']
    print(f"  3B. 50:50 species-splitting invariance (PY HS phi=0.58): FB err={rel_fb:.2e}, Fel err={rel_fel:.2e}")
    assert rel_fb < 1e-5 and rel_fel < 1e-5

    # 3C: Exact sum-rule audit c3(q,0) == dc2(q)/drho at phi=0.58 + 3D FD certification of FMT
    phi_sr = 0.58; dphi = 1e-6
    qs = np.array([0.0, 0.5, 1.0, 2.0, 4.0, 7.0, 10.0, 14.0, 20.0])
    dc2_py = ((py_c2(qs, phi_sr + dphi) - py_c2(qs, phi_sr - dphi)) / (2.0 * dphi)) * (np.pi / 6.0)
    dc2_wb = ((c2_fmt(qs, phi_sr + dphi, True) - c2_fmt(qs, phi_sr - dphi, True)) / (2.0 * dphi)) * (np.pi / 6.0)
    c3_rf_0 = c3_fmt(qs, np.zeros_like(qs), np.ones_like(qs), phi_sr, False, False)
    c3_t_0  = c3_fmt(qs, np.zeros_like(qs), np.ones_like(qs), phi_sr, False, True)
    c3_wb_0 = c3_fmt(qs, np.zeros_like(qs), np.ones_like(qs), phi_sr, True, False)
    c3_wbt_0 = c3_fmt(qs, np.zeros_like(qs), np.ones_like(qs), phi_sr, True, True)
    # Previous non-sum-rule ansatz: (c'q c'p + c'q c'k + c'p c'k)/(3 c'0) at p=0 => c'q * (2/3 + c'q/(3 c'0))
    ratio_prev = (2.0 / 3.0) + (dc2_py / (3.0 * dc2_py[0]))

    print(f"\n  3C. Exact Sum-Rule Test c3(q, 0) vs dc2(q)/drho at phi = {phi_sr}:")
    print(f"      {'q':>5s} | {'dc2_PY/drho':>11s} | {'RF err':>9s} {'T err':>9s} {'WBII err':>9s} {'WBIIt err':>9s} | {'prev/exact':>10s}")
    for i, qv in enumerate(qs):
        e_rf = abs(c3_rf_0[i] - dc2_py[i]) / abs(dc2_py[i])
        e_t  = abs(c3_t_0[i]  - dc2_py[i]) / abs(dc2_py[i])
        e_wb = abs(c3_wb_0[i] - dc2_wb[i]) / abs(dc2_wb[i])
        e_wt = abs(c3_wbt_0[i] - dc2_wb[i]) / abs(dc2_wb[i])
        print(f"      {qv:5.1f} | {dc2_py[i]:11.5f} | {e_rf:9.2e} {e_t:9.2e} {e_wb:9.2e} {e_wt:9.2e} | {ratio_prev[i]:10.4f}")
        assert max(e_rf, e_t, e_wb, e_wt) < 1e-8
    assert abs(ratio_prev[4] - 0.7769) < 1e-3 and abs(ratio_prev[5] - 0.6685) < 1e-3 and abs(ratio_prev[7] - 0.6663) < 1e-3

    # Independent 3D functional finite-difference certification of all 4 FMT c3 formulas
    rng_fd = np.random.default_rng(7)
    fd_errs = {}
    for mode, wb2, tens in [('RF', False, False), ('T', False, True), ('WBII', True, False), ('WBIIt', True, True)]:
        errs = []
        for _ in range(8):
            qv = rng_fd.normal(size=3) * 3.0; pv = rng_fd.normal(size=3) * 3.0
            qm, pm = np.linalg.norm(qv), np.linalg.norm(pv)
            mu = float(np.dot(qv, pv) / (qm * pm))
            ref = c3_fmt_fd_rich(qv, pv, 0.49, mode)
            ana = float(c3_fmt(qm, pm, mu, 0.49, wb2=wb2, tensorial=tens))
            errs.append(abs(ref - ana) / max(abs(ref), 1.0))
        fd_errs[mode] = max(errs)
        assert fd_errs[mode] < 1e-6
    print(f"      3D Richardson functional-FD max rel errs (eta=0.49): RF={fd_errs['RF']:.2e}, T={fd_errs['T']:.2e}, WBII={fd_errs['WBII']:.2e}, WBIIt={fd_errs['WBIIt']:.2e}")

    # 3D: Exact asymptotic UV logarithmic slope C3(phi) & threshold phi_UV where C3(phi)=3
    # Measure c_RF, c_T directly at Q in [4000, 8000]
    Qs = np.linspace(4000.0, 8000.0, 21); Qm = 0.5 * (Qs[:-1] + Qs[1:]); dQ = np.diff(Qs)
    als = np.linspace(0.02, np.pi / 2.0 - 0.02, 31); alm = 0.5 * (als[:-1] + als[1:]); dal = np.diff(als)
    mun, muw = np.polynomial.legendre.leggauss(18)
    QQ, AA, MU = np.meshgrid(Qm, alm, mun, indexing='ij')
    DQ, DA, WMU = np.meshgrid(dQ, dal, muw, indexing='ij')
    Q_uv, P_uv = QQ * np.cos(AA), QQ * np.sin(AA)
    K2_uv = np.maximum(Q_uv ** 2 + P_uv ** 2 + 2.0 * Q_uv * P_uv * MU, 1e-10)
    phi_ref = 0.50; rho_ref = 6.0 * phi_ref / np.pi
    c3_rf_uv = c3_fmt(Q_uv, P_uv, MU, phi_ref, False, False)
    c3_t_uv  = c3_fmt(Q_uv, P_uv, MU, phi_ref, False, True)
    pref_uv = (1.0 / (16.0 * np.pi ** 4 * rho_ref ** 2)) * (Q_uv ** 2 * P_uv ** 2) * K2_uv / (K2_uv + Q_uv ** 2 + P_uv ** 2) * QQ * DQ * DA * WMU
    C3_rf_050 = float(np.sum(pref_uv * ((rho_ref ** 2 * c3_rf_uv) ** 2))) / np.log(2.0)
    C3_t_050  = float(np.sum(pref_uv * ((rho_ref ** 2 * c3_t_uv) ** 2))) / np.log(2.0)
    c_rf_const = C3_rf_050 * ((1.0 - phi_ref) ** 4) / (phi_ref ** 2)
    c_t_const  = C3_t_050  * ((1.0 - phi_ref) ** 4) / (phi_ref ** 2)
    def f3_wb(x): return 2.0 - (2.0 / 3.0) * (1.0 / x + x) - (2.0 / 3.0) * ((1.0 - x) / x) ** 2 * np.log(1.0 - x)
    phi_uv = {}
    print(f"\n  3D. Singular Hard-Sphere FMT UV Logarithmic Slope C3(phi) (r_L -> 0 collapse threshold C3=3):")
    for nm, c0, use_f3 in [('RF', c_rf_const, False), ('Tarazona', c_t_const, False),
                           ('WBII', c_rf_const, True), ('WBIIt', c_t_const, True)]:
        fn = (lambda p, cc=c0, uf=use_f3: (f3_wb(p) ** 2 if uf else 1.0) * cc * p ** 2 / (1.0 - p) ** 4)
        p_uv = brentq(lambda p: fn(p) - 3.0, 0.35, 0.65)
        phi_uv[nm] = p_uv
        print(f"      {nm:10s}: phi_UV(C3=3) = {p_uv:.4f} | c0={c0:.3f}, C3(0.50)={fn(0.50):.3f}, C3(0.58)={fn(0.58):.3f}")
    assert abs(phi_uv['RF'] - 0.5404) < 0.002 and abs(phi_uv['WBII'] - 0.5824) < 0.002

    # 3E: UV-converged barriers at phi=0.48, 0.50 (below phi_UV for ALL closures) AND UV-converged HS pair+triplet fragility at Delta=16!
    k1_hs = np.concatenate([np.linspace(0.02, 100.0, 3000), np.geomspace(100.0, 1500.0, 3000)[1:]])
    # Alias-free piecewise-uniform non-commensurate grid (avoids sin(q/2) aliasing at high q!)
    q_e_fmt = np.concatenate([
        np.linspace(0.1, 40.0, 51),
        np.linspace(40.0, 220.0, 79)[1:],
        np.linspace(220.0, 1000.0, 167)[1:],
    ])
    qg_fmt = 0.5 * (q_e_fmt[:-1] + q_e_fmt[1:]); dqv_fmt = np.diff(q_e_fmt)
    mun12, muw12 = np.polynomial.legendre.leggauss(12)
    Q_f, P_f, MU_f = np.meshgrid(qg_fmt, qg_fmt, mun12, indexing='ij')
    DQ_f, DP_f, WMU_f = np.meshgrid(dqv_fmt, dqv_fmt, muw12, indexing='ij')
    K2_f = np.maximum(Q_f ** 2 + P_f ** 2 + 2.0 * Q_f * P_f * MU_f, 1e-10)
    VOL_f = DQ_f * DP_f * WMU_f

    q_e_pr = np.concatenate([np.linspace(0.1, 40.0, 61), np.geomspace(40.0, 160.0, 21)[1:]])
    qg_pr = 0.5 * (q_e_pr[:-1] + q_e_pr[1:]); dqv_pr = np.diff(q_e_pr)
    Q_p, P_p, MU_p = np.meshgrid(qg_pr, qg_pr, mun12, indexing='ij')
    DQ_p, DP_p, WMU_p = np.meshgrid(dqv_pr, dqv_pr, muw12, indexing='ij')
    K2_p = np.maximum(Q_p ** 2 + P_p ** 2 + 2.0 * Q_p * P_p * MU_p, 1e-10)
    Kmag_p = np.sqrt(K2_p)
    VOL_p = DQ_p * DP_p * WMU_p

    def eval_hs_23(phi, cl, r_cage=1.3):
        rho = 6.0 * phi / np.pi
        is_wb = cl in ('pair_WBII', 'WBII', 'WBIIt')
        ck1 = c2_fmt(k1_hs, phi, True) if is_wb else py_c2(k1_hs, phi)
        sk1 = 1.0 / (1.0 - rho * ck1)
        c0 = float(c2_fmt(0.0, phi, True) if is_wb else py_c2(0.0, phi))
        S0 = 1.0 / (1.0 - rho * c0)
        Z = (1.0 + phi + phi ** 2 - phi ** 3) / (1.0 - phi) ** 3 if is_wb else (1.0 + phi + phi ** 2) / (1.0 - phi) ** 3
        A2 = k1_hs ** 2 * (1.0 + 1.0 / sk1) / 6.0
        W2 = (1.0 / (2.0 * np.pi ** 2 * rho)) * k1_hs ** 2 * ((rho * ck1) ** 2 * sk1) / (1.0 + 1.0 / sk1)
        if cl.startswith('pair'):
            W3 = A3 = None
        elif cl == 'prev_ansatz':
            ckq = py_c2(qg_pr, phi); sq = 1.0 / (1.0 - rho * ckq)
            SQ, SP = sq[:, None, None], sq[None, :, None]
            cpq = ((py_c2(qg_pr, phi + 1e-6) - py_c2(qg_pr, phi - 1e-6)) / 2e-6) * (np.pi / 6.0)
            cpk = (((py_c2(Kmag_p.ravel(), phi + 1e-6) - py_c2(Kmag_p.ravel(), phi - 1e-6)) / 2e-6) * (np.pi / 6.0)).reshape(K2_p.shape)
            dc0 = float(((py_c2(0.0, phi + 1e-6) - py_c2(0.0, phi - 1e-6)) / 2e-6) * (np.pi / 6.0))
            c3 = (cpq[:, None, None] * cpq[None, :, None] + cpq[:, None, None] * cpk + cpq[None, :, None] * cpk) / (3.0 * dc0)
            A3 = (K2_p + Q_p ** 2 / SQ + P_p ** 2 / SP) / 6.0
            W3 = (1.0 / (16.0 * np.pi ** 4 * rho ** 2)) * (Q_p ** 2 * P_p ** 2) * K2_p * SQ * SP * ((rho ** 2 * c3) ** 2) / (6.0 * A3) * VOL_p
        else:
            ckq = c2_fmt(qg_fmt, phi, True) if is_wb else py_c2(qg_fmt, phi)
            sq = 1.0 / (1.0 - rho * ckq)
            SQ, SP = sq[:, None, None], sq[None, :, None]
            c3 = c3_fmt(Q_f, P_f, MU_f, phi, wb2=is_wb, tensorial=(cl in ('Tarazona', 'WBIIt')))
            A3 = (K2_f + Q_f ** 2 / SQ + P_f ** 2 / SP) / 6.0
            W3 = (1.0 / (16.0 * np.pi ** 4 * rho ** 2)) * (Q_f ** 2 * P_f ** 2) * K2_f * SQ * SP * ((rho ** 2 * c3) ** 2) / (6.0 * A3) * VOL_f
        assert W3 is None or np.all(W3 >= 0.0)
        def F(x): return -3.0 * np.log(x) - np.trapezoid(W2 * np.exp(-A2 * x ** 2), k1_hs) - (0.0 if W3 is None else float(np.sum(W3 * np.exp(-A3 * x ** 2))))
        def dF(x): return -3.0 / x + 2.0 * x * np.trapezoid(W2 * A2 * np.exp(-A2 * x ** 2), k1_hs) + (0.0 if W3 is None else 2.0 * x * float(np.sum(W3 * A3 * np.exp(-A3 * x ** 2))))
        def d2F(x): return 3.0 / x ** 2 + 2.0 * np.trapezoid(W2 * A2 * (1.0 - 2.0 * A2 * x ** 2) * np.exp(-A2 * x ** 2), k1_hs) + (0.0 if W3 is None else 2.0 * float(np.sum(W3 * A3 * (1.0 - 2.0 * A3 * x ** 2) * np.exp(-A3 * x ** 2))))
        rs = np.geomspace(1.5e-3, 0.8, 220)
        dfs = np.array([dF(x) for x in rs])
        idx = np.where(np.diff(np.sign(dfs)) != 0)[0]
        rL = brentq(dF, rs[idx[0]], rs[idx[0] + 1])
        rB = brentq(dF, rs[idx[1]], rs[idx[1] + 1])
        FB = F(rB) - F(rL); K0, KB = d2F(rL), -d2F(rB)
        Fel = 2.0 * np.pi * rho * K0 * (r_cage ** 3) * ((3.0 / 32.0 * (rB - rL) ** 2 / r_cage) ** 2)
        lt = np.log10(2.0 * np.pi / np.sqrt(K0 * KB)) + (FB + Fel) / np.log(10.0)
        return dict(FB=FB, Fel=Fel, lt=lt, rL=rL, rB=rB, S0=S0, Z=Z)

    closures = ['pair_PY', 'prev_ansatz', 'RF', 'Tarazona', 'pair_WBII', 'WBII', 'WBIIt']
    print("\n  3E. UV-Converged Hard-Sphere Barriers at phi = 0.50 (under uncontrolled 3-wavevector/disconnected-norm/Gaussian closure):")
    print(f"      {'Closure':12s} | {'FB':>7s} | {'Fel':>7s} | {'log10_tau':>9s} | {'rL':>7s} {'rB':>6s}")
    b50 = {}
    for cl in closures:
        o = eval_hs_23(0.50, cl)
        b50[cl] = o
        print(f"      {cl:12s} | {o['FB']:7.3f} | {o['Fel']:7.3f} | {o['lt']:9.3f} | {o['rL']:7.5f} {o['rB']:6.4f}")
    assert b50['RF']['FB'] > b50['prev_ansatz']['FB'] > b50['pair_PY']['FB']
    assert b50['WBII']['FB'] > b50['pair_WBII']['FB']

    print("\n  3F. UV-Converged Hard-Sphere Pair-Only vs Pair+Triplet Fragility at Delta = 16 (uncontrolled triplet closure; r_cage=1.3, a_c=1):")
    print(f"      {'Closure':12s} | {'phi_g':>8s} | {'rL':>7s} | {'FB_g':>6s} {'Fel_g':>6s} | {'m_S0':>7s} | {'m_P(HS)':>8s}")
    brackets = [
        ('pair_PY',     0.618, 0.625),
        ('prev_ansatz', 0.600, 0.610),
        ('RF',          0.495, 0.506),
        ('Tarazona',    0.491, 0.503),
        ('pair_WBII',   0.698, 0.710),
        ('WBII',        0.538, 0.552),
        ('WBIIt',       0.532, 0.546),
    ]
    hs_frag = {}
    for cl, lo, hi in brackets:
        pg = brentq(lambda p: eval_hs_23(p, cl)['lt'] - 16.0, lo, hi, xtol=5e-5)
        dp = 5e-4
        op = eval_hs_23(pg + dp, cl); om = eval_hs_23(pg - dp, cl); o0 = eval_hs_23(pg, cl)
        m_s0 = -(op['lt'] - om['lt']) / np.log(op['S0'] / om['S0'])
        m_P = ((op['lt'] - om['lt']) / np.log((pg + dp) / (pg - dp))) * o0['Z'] * o0['S0']
        hs_frag[cl] = (pg, m_s0, m_P)
        print(f"      {cl:12s} | {pg:8.5f} | {o0['rL']:7.5f} | {o0['FB']:6.2f} {o0['Fel']:6.2f} | {m_s0:7.2f} | {m_P:8.2f}")
        if cl in phi_uv:
            assert pg < phi_uv[cl], f"Expected phi_g < phi_UV for {cl}"
    assert hs_frag['RF'][0] < hs_frag['prev_ansatz'][0] < hs_frag['pair_PY'][0]
    assert hs_frag['RF'][2] > hs_frag['pair_PY'][2]
    assert hs_frag['WBII'][2] > hs_frag['pair_WBII'][2]
    print("  [PASS] Suite 3 assertions passed.\n")


# =============================================================================
# Suite 4: Benchmark 1 — Pair-Only Rogers-Young IPL Soft Spheres (m_V vs m_P)
# =============================================================================

def run_suite4_ipl_ry(hs_mP_16):
    print("=" * 78)
    print("SUITE 4: Pair-Only Benchmark — Rogers-Young IPL Soft Spheres (Casalini-Roland m_V vs m_P)")
    print("=" * 78)
    M = 768; dr = 0.018; r = np.arange(1, M + 1) * dr

    def solve_ipl_ry(n, Gamma, alpha_init=0.5, gamma_init=None):
        T = Gamma ** (-n / 3.0)
        u_beta = (1.0 / T) * (1.0 / r) ** n
        def vir_diff(alpha, gam_s):
            res0 = solve_oz_1c(r, u_beta, rho=1.0, closure='RY', alpha_ry=alpha, gamma_init=gam_s, tol=1e-7, max_iter=500)
            if res0['err'] > 1e-4:
                return None, res0, np.nan, np.nan
            dG = 1e-3 * Gamma
            T_p = (Gamma + dG) ** (-n / 3.0)
            res_p = solve_oz_1c(r, (1.0 / T_p) * (1.0 / r) ** n, rho=1.0, closure='RY', alpha_ry=alpha, gamma_init=res0['gamma'], tol=1e-7, max_iter=300)
            if res_p['err'] > 1e-4:
                return None, res0, np.nan, np.nan
            Z0 = 1.0 + (2.0 * np.pi * n / 3.0) * (1.0 / T) * np.trapezoid(r ** (2.0 - n) * res0['g'], r)
            Zp = 1.0 + (2.0 * np.pi * n / 3.0) * (1.0 / T_p) * np.trapezoid(r ** (2.0 - n) * res_p['g'], r)
            dZ = (Zp - Z0) / dG
            return (Z0 + Gamma * dZ) - 1.0 / res0['s0'], res0, Z0, (Gamma / Z0) * dZ
        lo_t, hi_t = max(0.08, 0.75 * alpha_init), min(2.4, 1.35 * alpha_init)
        v_lo, v_hi = vir_diff(lo_t, gamma_init), vir_diff(hi_t, gamma_init)
        if v_lo[0] is not None and v_hi[0] is not None and v_lo[0] * v_hi[0] <= 0.0:
            a_opt = brentq(lambda a: vir_diff(a, gamma_init)[0], lo_t, hi_t, xtol=3e-3)
            _, res, Z0, zeta = vir_diff(a_opt, gamma_init)
            return res, a_opt, Z0, zeta
        prev_a = prev_d = prev_v = None
        for a_try in sorted(set([0.12, 0.25, 0.45, 0.75, 1.15, 1.75, alpha_init])):
            v = vir_diff(a_try, gamma_init)
            if v[0] is not None:
                if prev_d is not None and prev_d * v[0] <= 0.0:
                    a_opt = brentq(lambda a: vir_diff(a, gamma_init)[0], prev_a, a_try, xtol=3e-3)
                    _, res, Z0, zeta = vir_diff(a_opt, gamma_init)
                    return res, a_opt, Z0, zeta
                prev_a, prev_d, prev_v = a_try, v[0], v
        return (prev_v[1], prev_a, prev_v[2], prev_v[3]) if prev_v is not None else (vir_diff(alpha_init, gamma_init)[1], alpha_init, np.nan, np.nan)

    mV_4, mP_4, mV_16, mP_16 = {}, {}, {}, {}
    print(f"  {'n':>4s} | {'Delta':>5s} | {'Gamma_g':>7s} {'S0_g':>8s} {'zeta':>5s} {'ratio_id':>8s} | {'m_Gamma':>7s} {'m_V':>6s} | {'m_P':>6s}")
    for n, G_lo, G_hi, a0 in [(6, 5.2, 8.6, 0.8), (8, 2.2, 4.3, 0.5), (12, 1.4, 2.35, 0.5), (18, 1.1, 1.75, 0.5), (36, 0.95, 1.38, 0.5)]:
        gam = None; alpha = a0; pts = []
        for Gw in np.linspace(0.7, G_lo, 6 if n <= 8 else 5)[:-1]:
            gam = solve_oz_1c(r, (Gw ** (n / 3.0)) * (1.0 / r) ** n, rho=1.0, closure='RY', alpha_ry=alpha, gamma_init=gam, tol=1e-6, max_iter=400)['gamma']
        for G in np.linspace(G_lo, G_hi, 18):
            res, alpha, Z0, zeta = solve_ipl_ry(n, G, alpha_init=alpha, gamma_init=gam)
            if res['err'] > 1e-4:
                break
            gam = res['gamma']
            out = direct_ecnle_1c(res, rho=1.0)
            if out is not None:
                pts.append((G, G ** (-n / 3.0), out, Z0, zeta))
                if out['log10_tau'] > 17.5:
                    break
        ts = np.array([p[1] for p in pts]); ls = np.array([p[2]['log10_tau'] for p in pts])
        for target in [4.0, 16.0]:
            if len(ls) >= 2 and ls[0] < target < ls[-1]:
                idx = np.searchsorted(ls, target) - 1
                invT = 1.0 / ts
                frac = (target - ls[idx]) / (ls[idx + 1] - ls[idx])
                invTg = invT[idx] + frac * (invT[idx + 1] - invT[idx])
                mV = (ls[idx + 1] - ls[idx]) / (invT[idx + 1] - invT[idx]) * invTg
                mG = (n / 3.0) * mV
                Gg = (1.0 / invTg) ** (-3.0 / n)
                zeta_g = pts[idx][4] + frac * (pts[idx + 1][4] - pts[idx][4])
                Z_g = pts[idx][3] + frac * (pts[idx + 1][3] - pts[idx][3])
                S0_g = pts[idx][2]['S0'] + frac * (pts[idx + 1][2]['S0'] - pts[idx][2]['S0'])
                ratio_1 = (1.0 + n / 3.0) / (1.0 + zeta_g)
                ratio_2 = (1.0 + n / 3.0) * Z_g * S0_g
                assert abs(ratio_1 - ratio_2) / ratio_1 < 0.03
                mP = mV * ratio_1
                print(f"  {n:4d} | {target:5.0f} | {Gg:7.3f} {S0_g:8.5f} {zeta_g:5.2f} {ratio_1:8.3f} | {mG:7.2f} {mV:6.2f} | {mP:6.2f}")
                if target == 4.0:
                    mV_4[n], mP_4[n] = mV, mP
                else:
                    mV_16[n], mP_16[n] = mV, mP
    print(f"   inf |    16 | (PY-HS exact compressibility EOS limit)         |     ---   0.00 | {hs_mP_16:6.2f}")
    assert mV_16[6] > mV_16[8] > mV_16[12] > mV_16[18] > mV_16[36] > 0.0
    assert mP_16[6] > mP_16[8] > mP_16[12] and mP_16[12] < mP_16[18] < mP_16[36] < hs_mP_16
    assert mV_4[6] > mV_4[8] > mV_4[12] > mV_4[18] > mV_4[36]
    print("  Note: Pair-only RY-ECNLE predicts monotonically decreasing m_V(n) across n=6..18,")
    print("        DISAGREEING with purely repulsive IPL MD (De Michele, Sciortino & Coniglio 2004,")
    print("        arXiv:cond-mat/0405282), which found n-independent m_V (m_V ~ 130) for n=6,8,12,18.")
    print("        (Sengupta et al. 2011 simulated attractive modified-LJ (q,p) mixtures, not IPL fluids.)")
    print("  [PASS] Suite 4 assertions passed (Casalini-Roland identity verified; IPL MD disagreement documented).\n")


# =============================================================================
# Suite 5: Benchmark 2 — Pair-Only Berthier-Witten Binary Harmonic Spheres (HNC)
# =============================================================================

def run_suite5_bw_hnc(s0_bound_16):
    print("=" * 78)
    print("SUITE 5: Pair-Only Benchmark — Berthier-Witten 50:50 Binary Harmonic Spheres (Live HNC)")
    print("=" * 78)
    M = 512; dr = 0.025; r = np.arange(1, M + 1) * dr
    sig_bw = np.array([[1.0, 1.2], [1.2, 1.4]])
    u_bw = np.zeros((2, 2, M))
    for a in range(2):
        for b in range(2):
            u_bw[a, b] = np.where(r < sig_bw[a, b], 0.5 * (1.0 - r / sig_bw[a, b]) ** 2, 0.0)
    v_mean = (np.pi / 12.0) * (1.0 + 1.4 ** 3)

    m4_map, m16_map = {}, {}
    print(f"  {'phi':>5s} | {'D=4: Tg':>9s} {'m(D=4)':>7s} | {'D=16: Tg':>9s} {'m(D=16)':>8s} {'r_cage':>6s} {'Z':>5s} {'FB':>5s} {'Fel':>5s}")
    for phi in [0.64, 0.68, 0.72, 0.76, 0.80]:
        rho_tot = phi / v_mean
        rho_bw = np.array([0.5 * rho_tot, 0.5 * rho_tot])
        gam = None; pts = []
        for T in np.geomspace(0.015, 6e-5, 36):
            res = solve_multicomp_oz(r, u_bw / T, rho_bw, closure='HNC', gamma_init=gam, tol=1e-7, max_iter=700, mix=0.14)
            if res['err'] > 1e-4:
                break
            gam = res['gam']
            out = direct_ecnle_mc(res, r_lo_per_sp=[1.35, 1.50])
            if out is not None:
                pts.append((T, out))
                if out[1]['log10_tau'] > 17.5:
                    break
        ts = np.array([p[0] for p in pts]); ls1 = np.array([p[1][1]['log10_tau'] for p in pts]); invT = 1.0 / ts
        res_row = {}
        for target in [4.0, 16.0]:
            idx = np.searchsorted(ls1, target) - 1
            frac = (target - ls1[idx]) / (ls1[idx + 1] - ls1[idx])
            invTg = invT[idx] + frac * (invT[idx + 1] - invT[idx])
            res_row[target] = (1.0 / invTg, (ls1[idx + 1] - ls1[idx]) / (invT[idx + 1] - invT[idx]) * invTg, pts[idx][1][1])
        Tg4, m4, _ = res_row[4.0]; Tg16, m16, s16 = res_row[16.0]
        m4_map[phi], m16_map[phi] = m4, m16
        print(f"  {phi:5.2f} | {Tg4:9.5f} {m4:7.2f} | {Tg16:9.5f} {m16:8.2f} {s16['r_cage']:6.2f} {s16['Z']:5.1f} {s16['FB']:5.1f} {s16['Fel']:5.1f}")
    assert m16_map[0.64] < 22.0 < s0_bound_16
    assert m16_map[0.80] > m16_map[0.76] > m16_map[0.72] > m16_map[0.64]
    assert m4_map[0.80] > m4_map[0.72] > m4_map[0.64]
    print("  [PASS] Suite 5 assertions passed (pair-only strong-to-fragile crossover verified!).\n")


# =============================================================================
# Suite 6: Strictly Equilibrated Independent MD Validation (BW, KA-LJ/WCA, SW)
# =============================================================================

MD_PAYLOAD_B64 = (
    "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"
    "jI5yMP0aB8/nstHaEo/4zSwsymHB1jIaV4KiIDEtCo8ORmLd9AgkG0VhLR0CB5EQ3GAEQic7EPkn/REu7Q8zvyA8jAlAqHIQ4q2C"
    "sNIgBNPywmA5IxSXeGHIqQ0FMTcKE4ejkIxQRK+LRPOXaNyZzsLihjjMaWNhVDgTDmDhQhkLNVwmfmqx0bOfiYBWJoZVWEiREEgH"
    "Izb8FrNw7jkTkr0sLHFmo/ke82/xiMq3OwydtCRx3fZZVTr052rdW9X5ul5digzRK/sZnadWEjYn4gjX2UeIoF2ypJK+MZluXUia"
    "cJ6Qd2oVMGM7Cc0J4ZDR2AGp99XgL7wNR8M+eLwSplwipajZTFnKYrcslZUrTa11FaZ8y99ilNAjjDO5isHMWtjpVYJTVIIdy3Og"
    "EZGC0FTBfX0cgoMXfDHQbA89ZUtEu25GeNlG5B5ejbmKemip10P/QwZkvjMgJELh3EoCQzdI9F3Rx+lJepDkGeEsyxBv127CtO9m"
    "eCJsjdGvtsFlvAvIWR640+uLoCUheBAVAd5tJnyOs7EKiTCgOMgz4mJpWxLOxydBJTkVF5rS0LIvBdVP01EbxcMR2zQknUuDpkAm"
    "VY1Nw/Nwwej5PQn6s1Ngbp2Cb8cEUul9MhYHcsAMScSsURzImSQgIokFnc9MHKiIg15nFPx+RMHheTjcwyIhPByCI/2hUDUIArUp"
    "CLPUg5EzNgw26/xxLiMYj94HQS8kBPuigmCdHYrakjAsS4qClEQEalYLuBkfhfol0XjRGY3OaCZu3I5D2r04zGhhosiPhfFH2FAW"
    "YSPInoUAm0Ts7Gfj9IREfBSL/82/3/z7/z3//nX9g3//iAL+6Tz9lq7T1rhe9/OkDt01vqMY636JMp7/XMVI1MhhZCYMMpQUw4mC"
    "nnri+uOzxJOw6SRz/nayZqiStE65RW6x+EEOzFaD6xYL3GIIRp916QirP4BLWmdxsf4ZtC514ZPbEK5bSVBhHZJU6lxxalhWgjoZ"
    "KUL5hg/AQewV8pObsf5SI8bN2g8Juhxz63LxK4GDNXeZkCUC4TzfG7MPWALZJuhbLRiv3+rDv2IlQjIJqMcugmjzMnQt1oK7/hJ4"
    "Zi+C5rOl6BVfCtuzupDqIjFaai1O7FuNgdVmOHjNAhv2W2LRY0d8k3RF6EI/GKkEofRsDIoGo2FsLdjP5gruVxYHj6MTYEzyUBaY"
    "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"
    "SpDqvzGRurRoJj07zFzSwy+v+o3pUNVneirSQrIUP4pyFY3NqxU/ehxWpFckKY79MFZs2Ruo8C5poPhbv/95/aTSI4LyVmOMKl8J"
    "zxq9FmZ2ey6YyuqFE/fqhUbe6myZ0IFaeW8arx/OqyaTWbNjFm3qrVht6ciJnQHM9o1BmZFMh3ZZvNiVThenNLwq4/GNDeZtNwfW"
    "jzFGdssEr3mrOO0fwpYRMTTRi+aBXhRWM8MJ7B+CcN4bw6JAItf40VrlKMdT3fnl5oVZfxlbT/rxaIQ3b2xlaEwPosVQVV9VyngS"
    "GMi8yzL6q3Kgdz85D8v8kXb2xztexnOlnE/uQfQ6G0y2QwAnfOQkn5eh+TwII/1A1PfKiFohI3+6N81P+VF2KoC9cf7EuMnpURHA"
    "wse+9IoKpLxrANdfBzJqrz+XXgYyxUXGvU7+zMuW07Ppv/rfr2AnyabgeEmLAxWS3fUFkvaHyiTPP2+V1Py+Knne46nk9dCG0lMp"
    "3aQPNutI7U7MkybOlUu/O5RL084ckpbXfJS+WT5GCE1YJVS2zRS6jTwjbFrfjqPeUq63jGHqnyM8aNhVlBhKxDu/JeJ4i9YikYdZ"
    "2DueujGm5BaN5M61TiTqNeTp23rhuXGdsCe8Trh05YswsGtjWjp0JDtpkMrBJVRttKbPvlB2Hchmp1Y58dW7kU/ey8YFuxhZV85y"
    "7SLKatLpphbPhtORhKgcek2fdUQW2ZMWtZCkzSZcrNCnJE0Xo7c6XHPR58pqI9R/LaB48DIM9rji1zoIg77h9JgXzwmHFGxapnP+"
    "dRpubpkIm5LwCYrlolMUd30jcVn/r3uuDJrdS9FUbZnCt0Go4ka9k+LXZGdFYp5MMdOmUPHkQb5i6PwqxfGEc4qJ2WpKx4rmynYX"
    "ByofNJ+jzLi9Qjm8R4jyxqJNyrxup5WHL79R1s5oXvMxs1tNg/x+NSa5Q2pmRXStGa5WpRwaOUtY2UCdaHE0ted7YvqpEbanTgkJ"
    "HwoF+gcJi5eLwrbY3sLrRS+ljwbbSU3HtJQGd8nQDvcdrIh/XaL4LLukWHhpivLH0fnKBNc1Snmtp9Ku20rlGtORyo1WDZTDRxUq"
    "nMfNV/x+/bz6yL1J1Y1qRknfjukgXXh4r/Tjw7PSu5tuStOq/0hNJ3+Qdr34Q3rjfr001PSitMymQvq6dbq0yeIF0rO//ki0a/Wr"
    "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"
    "fto9Mq+JvWVtmdfEfr94a9KBpPxfvOXxz94Kqf9zz7/s/8xbY0b8D93VOKDNKr3b/hFs6Rb5dNqWQvJy/9yW8mzan6+slebAZW6a"
    "jTcz0Cz5j3cDdlAubV0q28PoUX9u+5C+KP3PAabXdXCYO/5/dniUut3cTsiOwmn0b//5jzOk1L3hLHXdXjpH9z8/ttsFbOq2i/w5"
    "mjarLvH+z27fXUaoG8BV6naLrOHE8T+3a9QNu80N6oZldlP2+bdk77sl47gte/8d6j7+9h1ZP3dlPPdk/d3DvW6892lb1+8DmT8e"
    "yPp/KON4JON/JON5LPPTYxnXE+rcMuqpjO8pP/37TMZZy746f9XKeJ/L/PtCxv1CNq6Xsve9lI3vpez9r2TjfCXr55VsvK9l/b2W"
    "jfu1rN83svG/kfX/RsbxVuavtzKetzK/vZVxvZP5752M753Mj+9lnO9l/nwv4/0g8+sHGfcHGcdHGcdHGcdHGccnGccnGccnGcdn"
    "bOs4Pss4Pss4vsg4vsg4vvxjTvzJ8VXG8VXG8VXG8U3G8U3G8U3G8V3G8V3G8V3G8UPG8UPG8UOmMznx5/vkxJ9+lhN/vl9O/DlO"
    "OfGn7uXEn+OVF3+eH/Liz3HLi1F1/cqLP8cvL16u6/+v2ameOKhux3riT5564k+/1RN/ctUT69x3vJ74k6+eWPex3RTEn5wK4s/z"
    "TUH8yasg/jwvFcSf3AriTw5FGYeijENRxqEo41CUcSjKOOrLOOrLOOrLOOrLOOrLOOrLOBrIOBrIOBrIOBrIOBrIOBrIOBrIOJRk"
    "HEoyDiUZh5KMQ0nGoSTjaCjjaCjjaCjjaCjjaCjjaCjjaCTjaCTjaCTjaPTL7D1iZ9yHv2bvRj9nb0eVv6buNfV+7vaX/R9N3WNH"
    "/C8FunuyU+GZzL7mXwPgZ5n9/ktAVJDZ+r8EyEYy2+RfA6ZcC1lgbPlLAG0ls61/CahtZbbdLwG2g8x2/CXgdpbZLv8agEO6yWz3"
    "XwKyzIo9fwnQsrRmT69fArbMin1+CeCytGdP338E9J9tmRX7y9oyKw6QtWVWHChry6w4SNaWWXGwrC2z4hBZW2bFobK2zIrDZG2Z"
    "FYfL2jLbY8RPayGzxTJ7S2Z7qMj+L7PFMntL5Repr3O6PuQvqbeQSn2G8XyVccPGqs6f+Y98uFq2c/X/Rmb3P06H/8pVNshiywpZ"
    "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"
    "qzP/chelx9yQODWeNn+G+btzED8nFKWOWy1cV45DF2Q9wPOGLuxtT6SXEyjtkjvBurRkWLNtJBgFTgXoH0U2tkeBTc8VdD3pyV+L"
    "Pwt9vH+iXO1+/P4rQ3jUtYLyG0+RNWsvoMMetbj5h5qgfPgGdNvdAnHjI+BKhh5Pq++QTUWXYcpwgGTbDTTgspIwpagOTXjjC2eM"
    "jeiw1i3oXvYC0m6lJKwU+kCefi6UeK9F8fkR1KUmGlKCLCjLbyzdrjyKkH7bbpAc+JXSlRX14s377wXvCcOF8UqHpEXbZ0lZvovF"
    "x1djYNK9d1C0zJTf/t88qWFDsuiT90D4m6PJ15oE8x5OFH/VUBOtn3ymgW7jOZPRU2B95StkJlMQVPRP82Fgg37fcQHjnapUMeIs"
    "ueIxgTZzLTD2zT4Y03xBdtmrljx/cQsWq1TCl2ODiYldLJ2BVkCfDERH9W2jV+yK4MfrAjq2YBc8+JlAL96+jZ/YKPLnMhVg6tiR"
    "FPWtJKvHuiAvrbu0fx99WhAzGm+270bH16fR6Lxi2eHuV+ixODsSErmUq2vIgu/uFnSLby617OsFOp2TyYndN+gxEwXaXzuBanb0"
    "odV97mPBOAJqMjcTVk5ZfmPphjX0Jb8eL8RULAh2rV+g6hnhI8tv03IDdSlu1WBxQ84AYdO6cXzTbUP+4tWD5PmHj/RvtTF906kA"
    "Rq9VYYxHb1jmuYm6+Q/hdy7YT56nFiFLyQh8VjoT2xv6kN69H79hsynM7byLzm80BMf8/vTcvRgQ3vhAYowK6CcdRSGl50hS8E35"
    "aL9n3MHcKvIqeySE5kyAppD7aJnZZMqR6eir5mPy8tonMn7/dnhZpIM+VV0ie05o0o+bh5CTw41o1ksfmnbqJ9ewR6PyyApnUmF2"
    "EZn+rcTaf0qJlpk5aCTfw93tirBechx57LeK2B+IJOV2IkpvGgTTgz0Q674xc8rwG0u37ndeCCu3TRWmr/mJe+uZQy+l7gCB+vSk"
    "vJpOmaZF6yr2kx45Vmikwz3UdLuI/PCtgR3T07kt++Vy+4CrKKGyQ3a1sSeKbV4NkZsz0IcKPeg2XRffsCqSX381Be1y6wY9JwxF"
    "rh+d0ZmdSwh/2JhM01lOHG47ICO1CqJ7LYMs7L2Ki31fzh0ZnoJSr+bgdxMGk62zupO3X3aiWp1w5Pl8GN10JYZzfJ5O3vw8icxD"
    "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"
    "cDvwCPhDC7UD7pKdU4Vfs/PWPyjFDsLaJ0UKh6ds+wNT7GClzlJP4bB5YJ9LFi7KW1Il14TDo7f3gYWLsjpbVkw4rLbjD0yxg8u7"
    "p1UKh6V29oH/T+3gW1+YYge2YI2VcDt4tesPTbeDoXERFcLtoGX3H55qB0v9Hk8T/ubrg/pIi2IHjQ0pYsLt4ELwH1qoHZRILwwQ"
    "bgd7jv5BhdqBTLZXXcWvZxX/ZQe2jf+DWplS7CAjUy/jN9v/Tk9q+sNS7KByt9LO33D/Yk1s7gcLtYOAURXbhNPGLf1ooXbwbLPM"
    "1d90/3rpP/5DC7WD9x+dpgq/5uGtf1CaHRiX7xIOqz35A1Ps4D42XyccVmzrc8nCRXk0f6eucFi6vQ8sXJS3wPEtwmGxp39gih1U"
    "vn1VLxzu7gsLP7ODZU2k8Nv8saMPTLEDnSeOY37T/e3gzbM/NN0OFl3RfPGb728HL5//4al2cGWTrLTwN//0RR9pUezghHZcV7De"
    "r1fr/bNHW17+oYXawXKO1Ingab9eOu2faIa86N+oUDvoGm3wmv/r2V+P/mvGsvmiIrMnr7CfRTEDzVXSX3+T/U+6dMFvkmIFl093"
    "W/9G+3vQkoV9UKFG8AQlvqewi/qwQm3APHdX/G92UH928W9WqAmcNcq/JvxaFy75DVIs4NmZXjnh6IKlv1GKATiXjFUUjs53/ftS"
    "hYswc3b1YuGoy7K/UeESbKqYvkE46rz8N0qR/qJjeVXC0Xkr/kaFnzVXLVZb+G11Wvk3SpE9W7VX4zfbX3dObr9Zuuh1sqqzf9P/"
    "yHurftNUydvHFiUKf9su7n/LhyL4Wr3A9mCDX681+Gc3unj8ZoXK/cIPFdHgub9eOPef4OCY36BQsU88fOTRr3kn8vi/7s/1pv+A"
    "C+0mU9Te0nPg+2+0/4V2Nv+NUuSu8zUi5Tfbv8Jyj/uyQvU+RZOzVzg8rrUvLFTwxqDx7W+4v7s5PvkbFqr4IOXRD4Rfr0/b3yRF"
    "8rV4XZtwNqb9b5aieXcTTDnvmad/Lle4/Oy911Du0bWOP6xw/fn93DGXcn+f/c1SZN9wzUBZOCv34g8r/LxtO14NEX57jV/+YSnC"
    "1zucin7D/ef1nFd/w3Tlvxvi4/Ab7+8bm17/jVOlfz1i8wzh7zyh84+YKNrPyhi55XeA79+Y5978DQsVf0448zT41y7516M/6TdG"
    "7DcpVP2k7euur7+eff2v22SaIybiv3XFphWrPdauFir/oIR7w7t+Pev6LyGtO/4/7P/xn2Mm5/6HpP45pimO/FIk9mu7+vWQ7u+P"
    "p/9Degk1jGLvprEnfz07+V/3BRWK/fVxoPFW4yzNKTannnqr5zfcvyUMivrAFKPb1tt87zfdvx+Vzvanhb5znbNarcLxnn/gQs2O"
    "I8oT/Y33v7/Pi/vgQu1ui7n9YuHXfbOkD0sxvNxUdoJwuupcH5pieRzFKR3C6ZzSvpct3HweLmwvEk7HlvWlhdvPNO870sLpbeV9"
    "aIrxZSxUCxZOr6roSws/d1SwHvubHtKPtq/sQ9P9q3rx867fP6D/umNd1ecHUB3sJtReKLzfRlX3VQrFw+Y2T5YQfnpFXh/cz91t"
    "rdCueUNO5X795Qp/PfpX70df3nm80Isv9gqe/Z8QI/dPmVuc70OvFVp6YAdTVrqKiPz16H/qrTf7wO4TJwujNy/tei+c1jAW70vb"
    "CqM7aubUb1MTEfnr0b9s1RF96L8/rvhfy563/syUX89S/svfth4T//NxR+H+lu254/ZvuP9bn5vVB6b42x59xR+/6f4NY5Tdnxbq"
    "bwsHzTgsHB+Q0x8X6m8zD5P033h/f3vcFxfqb4mjNa8Kv+6K431Yir+lqM3SEE7H5/ahKf42x+J0u3Da+0TfyxbuMSecjh0STk87"
    "2ZcW7jFPjwX0Cqd18vrQFH+zOqMxSDj9vR8t/NxD5MPQb7q/v9051Yem+9vcGpVXv39Af6Wcze/zA6j+psXZLiG832JO91UKxd9e"
    "Kj18Ifz06870wan+FrOke/VlcRGRvx79qzeloA9P8Tdt5+eHRKR+PZX6p8znFPehhfvbgeLpHX99fclfj/6njqsS7/ulJ0L97a8v"
    "SRFOb3ov/l9fmfJP+q8PYP/1seq/Hv3L5mwkIeTj2HNnD5D86//v+fXXRG0RkRYriV//9r8A6wt+lg=="
)


def sw_potential_and_forces_numpy(pos, L, lam):
    """Exact pure-numpy Stillinger-Weber 2-body + 3-body potential and forces (for live gradient check)."""
    A = 7.049556277; B = 0.6022245584; a = 1.80; gam = 1.20; cos0 = -1.0 / 3.0
    N = pos.shape[0]; f = np.zeros_like(pos); pe = 0.0
    nbs = [[] for _ in range(N)]
    for i in range(N - 1):
        for j in range(i + 1, N):
            dvec = pos[j] - pos[i]; dvec -= L * np.round(dvec / L)
            r = float(np.linalg.norm(dvec))
            if r < a:
                rm = r - a; ex = np.exp(1.0 / rm); br4 = B / (r ** 4)
                pe += A * (br4 - 1.0) * ex
                fij = (A * (-4.0 * br4 / r - (br4 - 1.0) / (rm * rm)) * ex / r) * dvec
                f[i] += fij; f[j] -= fij
                nbs[i].append((j, dvec, r)); nbs[j].append((i, -dvec, r))
    for i in range(N):
        lst = nbs[i]
        for u in range(len(lst) - 1):
            j, r1v, r1 = lst[u]; rm1 = r1 - a; ex1 = np.exp(gam / rm1); dex1 = -gam / (rm1 * rm1); u1 = r1v / r1
            for v in range(u + 1, len(lst)):
                k_idx, r2v, r2 = lst[v]; rm2 = r2 - a; ex2 = np.exp(gam / rm2); dex2 = -gam / (rm2 * rm2); u2 = r2v / r2
                cth = float(np.dot(u1, u2)); dcos = cth - cos0; e12 = lam * ex1 * ex2; h = e12 * dcos * dcos
                pe += h
                g1 = h * dex1 * u1 + 2.0 * e12 * dcos * (u2 - cth * u1) / r1
                g2 = h * dex2 * u2 + 2.0 * e12 * dcos * (u1 - cth * u2) / r2
                f[j] -= g1; f[k_idx] -= g2; f[i] += g1 + g2
    return f, pe


def run_suite6_md_validation():
    print("=" * 78)
    print("SUITE 6: Strictly Equilibrated Independent MD Validation (BW, KA-LJ/WCA, SW)")
    print("=" * 78)
    # 6A. Live pure-numpy Stillinger-Weber 3-body force gradient certification
    rng = np.random.default_rng(7)
    pos0 = rng.uniform(0.0, 4.0, (12, 3))
    f0, _ = sw_potential_and_forces_numpy(pos0, 4.0, 23.15)
    eps_fd = 1e-6; max_fd_err = 0.0
    for i in range(4):
        for d in range(3):
            pp = pos0.copy(); pp[i, d] += eps_fd
            pm = pos0.copy(); pm[i, d] -= eps_fd
            _, pep = sw_potential_and_forces_numpy(pp, 4.0, 23.15)
            _, pem = sw_potential_and_forces_numpy(pm, 4.0, 23.15)
            max_fd_err = max(max_fd_err, abs(-(pep - pem) / (2.0 * eps_fd) - f0[i, d]))
    print(f"  6A. Live pure-numpy Stillinger-Weber 3-body force gradient check: max err = {max_fd_err:.3e}")
    assert max_fd_err < 1e-7

    raw = zlib.decompress(base64.b64decode(MD_PAYLOAD_B64))
    md = np.load(io.BytesIO(raw))

    # 6B. Strictly Equilibrated Binary Harmonic Spheres (N=500) & KA-LJ vs KA-WCA (N=500) — Pair-Only Direct-S(k) ECNLE
    print("\n  6B. Pair-Only Direct-S_{ab}(k,T) ECNLE vs Strictly Equilibrated CSVR MD (N=500):")
    k_mid = md['bw_k_mid']; r_mid = md['bw_r_mid']
    v_bw = (np.pi / 12.0) * (1.0 + 1.4 ** 3)
    configs = [
        ('BW_0.64', np.array([0.5 * 0.64 / v_bw] * 2), 1, [1.35, 1.50]),
        ('BW_0.72', np.array([0.5 * 0.72 / v_bw] * 2), 1, [1.35, 1.50]),
        ('BW_0.80', np.array([0.5 * 0.80 / v_bw] * 2), 1, [1.35, 1.50]),
        ('KA_LJ',   np.array([0.8 * 1.2, 0.2 * 1.2]),  0, [1.15, 1.05]),
        ('KA_WCA',  np.array([0.8 * 1.2, 0.2 * 1.2]),  0, [1.15, 1.05]),
    ]
    bw_ka_res = {}
    for name, rho_vec, sp_t, r_lo_srch in configs:
        Ts = md[f'{name}_Ts']; tau = md[f'{name}_tau']; D = md[f'{name}_D']
        teq = md[f'{name}_teq']; tpr = md[f'{name}_tpr']; fse = md[f'{name}_fse']; msd = md[f'{name}_msd']
        S_all = md[f'{name}_S'].astype(np.float64); g_all = md[f'{name}_g'].astype(np.float64)
        # Strict structural equilibration filter (drops KA_WCA T=0.30 where teq/tau = 3.8!)
        eq_mask = (teq >= 9.5 * tau) & (np.abs(fse) < 0.03) & (msd >= 2.0) & np.isfinite(tau)
        Ts_e, tau_e, D_e = Ts[eq_mask], tau[eq_mask], D[eq_mask]
        assert np.all(np.isfinite(tau_e)) and np.all(np.diff(tau_e) > 0), f"Non-monotonic or NaN tau in {name}"
        nu = len(rho_vec); rho_tot = np.sum(rho_vec); x_vec = rho_vec / rho_tot; sq_rho = np.sqrt(rho_vec)

        lt_pred = []
        for it in np.where(eq_mask)[0]:
            Stil_raw = S_all[it].transpose(2, 0, 1)
            valid = np.all(np.diagonal(Stil_raw, axis1=1, axis2=2) > 1e-3, axis=1) & (k_mid >= 1.0) & (k_mid <= 18.0)
            kk = k_mid[valid]
            Stil = 0.5 * (Stil_raw[valid] + Stil_raw[valid].transpose(0, 2, 1))
            evals, evecs = np.linalg.eigh(Stil); evals = np.maximum(evals, 0.015); inv_lam = 1.0 / evals
            Ctil = np.eye(nu)[None, :, :] - np.einsum('mij,mj,mkj->mik', evecs, inv_lam, evecs)
            sp_out, rc_meas = [], []
            for alpha in range(nu):
                w = Ctil[:, alpha, :] / sq_rho[alpha]
                uTw = np.einsum('mga,mg->ma', evecs, w)
                A2 = (kk[:, None] ** 2) * (1.0 + inv_lam) / 6.0
                W2 = (1.0 / (2.0 * np.pi ** 2)) * (kk[:, None] ** 2) * (uTw ** 2) * evals / (1.0 + inv_lam)
                def F(x): return -3.0 * np.log(x) - np.trapezoid(np.sum(W2 * np.exp(-A2 * x ** 2), axis=1), kk)
                def dF(x): return -3.0 / x + 2.0 * x * np.trapezoid(np.sum(W2 * A2 * np.exp(-A2 * x ** 2), axis=1), kk)
                def d2F(x): return 3.0 / x ** 2 + 2.0 * np.trapezoid(np.sum(W2 * A2 * (1.0 - 2.0 * A2 * x ** 2) * np.exp(-A2 * x ** 2), axis=1), kk)
                rs = np.geomspace(1e-3, 1.2, 220); dfs = np.array([dF(x) for x in rs])
                idx = np.where(np.diff(np.sign(dfs)) != 0)[0]
                if len(idx) < 2:
                    sp_out.append(None)
                else:
                    rL = brentq(dF, rs[idx[0]], rs[idx[0] + 1]); rB = brentq(dF, rs[idx[1]], rs[idx[1] + 1])
                    sp_out.append((F(rB) - F(rL), d2F(rL), -d2F(rB), rB - rL))
                g_a = x_vec[0] * g_all[it, alpha, 0] + x_vec[1] * g_all[it, alpha, 1]
                ms = (r_mid >= r_lo_srch[alpha]) & (r_mid <= 2.15)
                rc_meas.append(float(r_mid[ms][np.argmin(g_a[ms])]))
            if any(s is None for s in sp_out):
                lt_pred.append(np.nan)
            else:
                K0_mix = sum(x_vec[a] * sp_out[a][1] for a in range(nu))
                FB, K0, KB, dr_j = sp_out[sp_t]; rc_g = rc_meas[sp_t]
                Fel_g = 2.0 * np.pi * rho_tot * K0_mix * (rc_g ** 3) * ((3.0 / 32.0 * dr_j ** 2 / rc_g) ** 2)
                lt_pred.append(np.log10(2.0 * np.pi / np.sqrt(K0 * KB)) + (FB + Fel_g) / np.log(10.0))

        lt_pred = np.array(lt_pred); ltau = np.log10(tau_e); lDi = np.log10(1.0 / D_e)
        ok = np.isfinite(lt_pred)
        r_tau = float(np.corrcoef(lt_pred[ok], ltau[ok])[0, 1])
        r_D = float(np.corrcoef(lt_pred[ok], lDi[ok])[0, 1])
        xT = Ts_e[ok][-1] / Ts_e[ok]
        sl_tau = float(np.polyfit(xT[-4:], ltau[ok][-4:], 1)[0])
        sl_pg = float(np.polyfit(xT[-4:], lt_pred[ok][-4:], 1)[0])
        # Exact isochronic slope at log10(tau) = 2.5
        invT = 1.0 / Ts_e; idx25 = np.searchsorted(ltau, 2.5) - 1
        frac25 = (2.5 - ltau[idx25]) / (ltau[idx25 + 1] - ltau[idx25])
        invTg25 = invT[idx25] + frac25 * (invT[idx25 + 1] - invT[idx25])
        m25_md = float((ltau[idx25 + 1] - ltau[idx25]) / (invT[idx25 + 1] - invT[idx25]) * invTg25)
        m25_pg = float((lt_pred[idx25 + 1] - lt_pred[idx25]) / (invT[idx25 + 1] - invT[idx25]) * invTg25)
        bw_ka_res[name] = dict(Ts=Ts_e, tau=tau_e, lt_pred=lt_pred, r_tau=r_tau, r_D=r_D,
                               sl_tau=sl_tau, sl_pg=sl_pg, m25_md=m25_md, m25_pg=m25_pg,
                               min_teq_ratio=float(np.min(teq[eq_mask] / tau_e)))
        print(f"    {name:7s} ({int(np.sum(eq_mask))}/{len(Ts)} eq, min teq/tau={bw_ka_res[name]['min_teq_ratio']:4.1f}) | r(pred,tau)={r_tau:.4f} r(1/D)={r_D:.4f} | m_2.5: MD={m25_md:.2f}, pred={m25_pg:.2f} | low-T slope: MD={sl_tau:.2f}, pred={sl_pg:.2f}")

    # Assert BW monotonic strong-to-fragile crossover in BOTH MD and pair-only direct-S(k) ECNLE!
    assert bw_ka_res['BW_0.80']['m25_md'] > bw_ka_res['BW_0.72']['m25_md'] > bw_ka_res['BW_0.64']['m25_md']
    assert bw_ka_res['BW_0.80']['m25_pg'] > bw_ka_res['BW_0.72']['m25_pg'] > bw_ka_res['BW_0.64']['m25_pg']
    assert all(bw_ka_res[s]['r_tau'] > 0.99 for s in ['BW_0.64', 'BW_0.72', 'BW_0.80'])
    # Assert KA-LJ vs KA-WCA exact matched-T comparison at T = 0.47 (47.8x slower in MD!)
    lj_047_i = int(np.argmin(np.abs(bw_ka_res['KA_LJ']['Ts'] - 0.47)))
    wca_047_i = int(np.argmin(np.abs(bw_ka_res['KA_WCA']['Ts'] - 0.47)))
    ratio_md_047 = bw_ka_res['KA_LJ']['tau'][lj_047_i] / bw_ka_res['KA_WCA']['tau'][wca_047_i]
    dlog_pred_047 = bw_ka_res['KA_LJ']['lt_pred'][lj_047_i] - bw_ka_res['KA_WCA']['lt_pred'][wca_047_i]
    print(f"    KA matched T=0.47: MD tau_LJ={bw_ka_res['KA_LJ']['tau'][lj_047_i]:.2f} vs tau_WCA={bw_ka_res['KA_WCA']['tau'][wca_047_i]:.2f} (ratio={ratio_md_047:.1f}x, +{np.log10(ratio_md_047):.2f} dec); pair-only pred gap = +{dlog_pred_047:.2f} dec")
    assert ratio_md_047 > 45.0 and dlog_pred_047 > 0.30

    # 6C. Strictly Equilibrated, Verified-Amorphous Stillinger-Weber (N=512, 2 independent replicas A & B)
    print("\n  6C. Strictly Equilibrated Amorphous Stillinger-Weber (N=512, cross-replica unbiased c3_A * c3_B, q,p <= 10.0):")
    k1 = md['sw_k1']; qe = md['sw_q_edges']; qm = md['sw_q_mid']; dq = qe[1] - qe[0]
    mum = np.linspace(-1.0 + 1.0 / 6.0, 1.0 - 1.0 / 6.0, 6); dmu = 2.0 / 6.0
    Q, P, MU = np.meshgrid(qm, qm, mum, indexing='ij')
    K2 = np.maximum(Q ** 2 + P ** 2 + 2.0 * Q * P * MU, 0.01)

    for name, rho in [('SW_18.75', 0.52), ('SW_23.15', 0.48)]:
        Ts = md[f'{name}_Ts']; tau = md[f'{name}_tau']; t1 = md[f'{name}_tau1']; t2 = md[f'{name}_tau2']
        teq = md[f'{name}_teq']; tpr = md[f'{name}_tpr']; smax = md[f'{name}_smax3d']
        fse = md[f'{name}_fse']; msd = md[f'{name}_msd']; rc = md[f'{name}_rcage']
        S1d = md[f'{name}_S1d'].astype(np.float64); c3A = md[f'{name}_c3A'].astype(np.float64)
        c3B = md[f'{name}_c3B'].astype(np.float64); val = md[f'{name}_valid']
        assert np.all(teq / tau >= 20.0) and np.all(smax < 3.5) and np.all(np.diff(tau) > 0)
        print(f"    --- {name} (rho={rho:.2f}, N=512, 2 independent replicas) ---")
        fbs_10 = []
        for it, T in enumerate(Ts):
            Sk = np.maximum(S1d[it], 0.02); rck = 1.0 - 1.0 / Sk; Sq = np.interp(qm, k1, Sk)
            SQ, SP, _ = np.meshgrid(Sq, Sq, mum, indexing='ij')
            A3 = (K2 + Q ** 2 / SQ + P ** 2 / SP) / 6.0
            A2 = k1 ** 2 * (1.0 + 1.0 / Sk) / 6.0
            W2 = (1.0 / (2.0 * np.pi ** 2 * rho)) * k1 ** 2 * (rck ** 2 * Sk) / (1.0 + 1.0 / Sk)
            mc = (Q <= 10.0) & (P <= 10.0) & val[it]
            W3 = np.where(mc, (1.0 / (16.0 * np.pi ** 4 * rho ** 2)) * (Q ** 2 * P ** 2) * K2 * SQ * SP * (c3A[it] * c3B[it]) / (6.0 * A3) * (dq * dq * dmu), 0.0)
            corr = float(np.corrcoef(c3A[it][mc], c3B[it][mc])[0, 1])
            M2 = 2.0 * float(np.trapezoid(W2 * A2, k1)); M3 = 2.0 * float(np.sum(W3 * A3))
            def dF(x, f3): return -3.0 / x + 2.0 * x * np.trapezoid(W2 * A2 * np.exp(-A2 * x ** 2), k1) + f3 * 2.0 * x * float(np.sum(W3 * A3 * np.exp(-A3 * x ** 2)))
            def F(x, f3): return -3.0 * np.log(x) - np.trapezoid(W2 * np.exp(-A2 * x ** 2), k1) - f3 * float(np.sum(W3 * np.exp(-A3 * x ** 2)))
            def d2F(x): return 3.0 / x ** 2 + 2.0 * np.trapezoid(W2 * A2 * (1.0 - 2.0 * A2 * x ** 2) * np.exp(-A2 * x ** 2), k1) + 2.0 * float(np.sum(W3 * A3 * (1.0 - 2.0 * A3 * x ** 2) * np.exp(-A3 * x ** 2)))
            rs = np.geomspace(0.01, 1.0, 220)
            i2 = np.where(np.diff(np.sign([dF(x, 0.0) for x in rs])) != 0)[0]
            i23 = np.where(np.diff(np.sign([dF(x, 1.0) for x in rs])) != 0)[0]
            assert len(i2) < 2, f"Expected pair-only delocalization in {name} T={T}"
            rL = brentq(lambda x: dF(x, 1.0), rs[i23[0]], rs[i23[0] + 1])
            rB = brentq(lambda x: dF(x, 1.0), rs[i23[1]], rs[i23[1] + 1])
            fb = F(rB, 1.0) - F(rL, 1.0); K0 = d2F(rL)
            fel = 2.0 * np.pi * rho * K0 * (rc[it] ** 3) * ((3.0 / 32.0 * (rB - rL) ** 2 / rc[it]) ** 2)
            fbs_10.append(fb)
            print(f"      T={T:.3f} | teq/t={teq[it]/tau[it]:4.1f} tau={tau[it]:5.2f} [H1={t1[it]:5.2f},H2={t2[it]:5.2f}] Smax3D={smax[it]:4.2f} | corr={corr:+.3f} | M2={M2:5.1f} M3={M3:5.1f} | FB2=0 FB23={fb:4.2f} Fel={fel:5.3f} ({100*fel/fb:3.1f}%)")
            assert corr > 0.90
        assert all(fbs_10[j + 1] > fbs_10[j] for j in range(len(fbs_10) - 1)), f"Expected monotonic FB23 in {name}: {fbs_10}"
        if name == 'SW_18.75':
            it = len(Ts) - 1
            Sk = np.maximum(S1d[it], 0.02); rck = 1.0 - 1.0 / Sk; Sq = np.interp(qm, k1, Sk)
            SQ, SP, _ = np.meshgrid(Sq, Sq, mum, indexing='ij')
            A3 = (K2 + Q ** 2 / SQ + P ** 2 / SP) / 6.0; A2 = k1 ** 2 * (1.0 + 1.0 / Sk) / 6.0
            W2 = (1.0 / (2.0 * np.pi ** 2 * rho)) * k1 ** 2 * (rck ** 2 * Sk) / (1.0 + 1.0 / Sk)
            q_fbs = []
            for qcut in [8.5, 9.25, 10.0]:
                mc_c = (Q <= qcut) & (P <= qcut) & val[it]
                W3_c = np.where(mc_c, (1.0 / (16.0 * np.pi ** 4 * rho ** 2)) * (Q ** 2 * P ** 2) * K2 * SQ * SP * (c3A[it] * c3B[it]) / (6.0 * A3) * (dq * dq * dmu), 0.0)
                def dF_c(x): return -3.0 / x + 2.0 * x * np.trapezoid(W2 * A2 * np.exp(-A2 * x ** 2), k1) + 2.0 * x * float(np.sum(W3_c * A3 * np.exp(-A3 * x ** 2)))
                def F_c(x): return -3.0 * np.log(x) - np.trapezoid(W2 * np.exp(-A2 * x ** 2), k1) - float(np.sum(W3_c * np.exp(-A3 * x ** 2)))
                rs_c = np.geomspace(0.01, 1.0, 220)
                ic = np.where(np.diff(np.sign([dF_c(x) for x in rs_c])) != 0)[0]
                rL_c = brentq(dF_c, rs_c[ic[0]], rs_c[ic[0] + 1]); rB_c = brentq(dF_c, rs_c[ic[1]], rs_c[ic[1] + 1])
                q_fbs.append(F_c(rB_c) - F_c(rL_c))
            print(f"      SW_18.75 T=0.033 q_max cutoff sensitivity (8.5, 9.25, 10.0): FB23 = ({q_fbs[0]:.2f}, {q_fbs[1]:.2f}, {q_fbs[2]:.2f})")
            assert q_fbs[0] < q_fbs[1] < q_fbs[2]
    print("  [PASS] Suite 6 assertions passed.\n")


def main():
    t0 = time.time()
    run_suite1_mct_gmct()
    bounds = run_suite2_s0_bound()
    run_suite3_triplet_fmt()
    run_suite4_ipl_ry(hs_mP_16=bounds[(1.3, 1.0, 16.0)][1])
    run_suite5_bw_hnc(s0_bound_16=bounds[(1.3, 1.0, 16.0)][0])
    run_suite6_md_validation()
    print("=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY in {time.time() - t0:.2f}s!")
    print("=" * 78)


if __name__ == '__main__':
    main()
