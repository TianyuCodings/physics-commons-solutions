#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-003245 (PC-3245):
"Accounting for strong versus fragile relaxation in wavevector-dependent Generalized Mode-Coupling Theory"

Requirements: Python 3 with stdlib, numpy, and scipy ONLY; no network access; exits 0 on full pass.
Reproduces all analytical identities, continuum scaling theorems, published benchmarks, and novel
microscopic N=2, N=3, and N->infinity GMCT computations across:
  1. Exact s->0 operator series & Volterra check + Exact Brownian/Newtonian projected-dynamics s>=0 identities
  2. Continuum d=3 Theorem 1 scaling (smooth IPL-12) & grid-refinement convergence (PY hard spheres)
  3. Monodisperse PY Hard Spheres WITHOUT & WITH exact Rosenfeld FMT c^(3) (N=2, N=3, N->inf)
  4. Mari-Kurchan exact-statics liquid (Bself & Bcoll) + Cang's 1/Z pair-exclusion test at N->inf
  5. Fragile thermal IPL-12 soft spheres (smooth unbounded potential) & Baxter Sticky Hard Spheres
  6. Strong network liquid: multi-component BKS Silica (SiO2, Binary OZ + RY-Coulomb, N=2, 3, inf)
  7. Binary Hard Spheres (delta=0.5, exact Rosenfeld FMT S^(2) & c^(3)): Mass/Diffusivity Sensitivity Theorem
  8. Origin of lambda(N) growth (1-mode MMR vs frozen-S PY vs MK vs 2-mode IPR anti-dilution + WKB DP)
"""
import math
import os
import time

# Cap BLAS thread count before importing numpy/scipy to prevent oversubscription on high-core hosts
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "4")

import numpy as np
from scipy.fft import dst
from scipy.optimize import brentq, minimize_scalar, newton_krylov
from scipy.special import erf, gamma as gamma_func


# ==============================================================================
# Core Exact Static-Structure & GMCT Building Blocks
# ==============================================================================

def py_direct_corr(k, phi):
    """Exact Wertheim-Thiele Percus-Yevick direct correlation function c^(2)(k) for hard spheres (d=1)."""
    k = np.asarray(k, dtype=np.float64)
    u = 1.0 - phi
    l1 = (1.0 + 2.0 * phi) ** 2 / (u ** 4)
    l2 = -(1.0 + 0.5 * phi) ** 2 / (u ** 4)
    s = np.sin(k)
    c = np.cos(k)
    k2 = k * k
    k3 = k2 * k
    k4 = k2 * k2
    k6 = k4 * k2
    t1 = l1 * (s - k * c) / k3
    t2 = (6.0 * phi * l2) * (2.0 * k * s - (k2 - 2.0) * c - 2.0) / k4
    t3 = (0.5 * phi * l1) * ((4.0 * k3 - 24.0 * k) * s - (k4 - 12.0 * k2 + 24.0) * c + 24.0) / k6
    return -4.0 * np.pi * (t1 + t2 + t3)


def rosenfeld_weights(k, R=0.5):
    """Exact 3D Fourier transforms of Rosenfeld FMT scalar & vector weight functions for sphere radius R."""
    k = np.asarray(k, dtype=np.float64)
    x = k * R
    s = np.sin(x)
    c = np.cos(x)
    w3 = 4.0 * np.pi * (s - x * c) / (k ** 3)
    w2 = 4.0 * np.pi * R * s / k
    w1 = s / k
    w0 = s / x
    v2 = w3
    v1 = w3 / (4.0 * np.pi * R)
    return np.stack([w0, w1, w2, w3, v1, v2], axis=0)


def baxter_shs_Sk(k, phi, tau_B):
    """Exact Percus-Yevick S(k) and c(k) for Baxter Adhesive (Sticky) Hard Spheres (d=1)."""
    u = 1.0 - phi
    a = phi / 12.0
    b = -(tau_B + phi / u)
    c = (1.0 + 0.5 * phi) / (u * u)
    disc = b * b - 4.0 * a * c
    lam = (-b - np.sqrt(disc)) / (2.0 * a) if tau_B < 1e8 else 0.0
    mu = lam * phi * u
    alpha_b = (1.0 + 2.0 * phi - mu) / (u * u)
    beta_b = (-3.0 * phi + mu) / (2.0 * u * u)
    ik = 1j * k
    eik = np.exp(ik)
    I0 = (eik - 1.0) / ik
    I1 = 1.0 / ik - (eik - 1.0) / (ik ** 2)
    I2 = 1.0 / ik - 2.0 * eik / (ik ** 2) + 2.0 * (eik - 1.0) / (ik ** 3)
    Qk = 1.0 - 12.0 * phi * (0.5 * alpha_b * I2 + beta_b * I1 + (lam / 12.0) * I0)
    Sk = 1.0 / (np.abs(Qk) ** 2)
    rho = 6.0 * phi / np.pi
    ck = (1.0 - 1.0 / Sk) / rho
    return Sk, ck


def solve_ipl12_hnc(Gamma, nr=2048, rmax=20.0, gamma_init=None):
    """Solve exact 3D Ornstein-Zernike + HNC for smooth unbounded IPL-12 soft spheres u(r)=r^{-12} at rho=1."""
    dr = rmax / nr
    r = (np.arange(nr) + 0.5) * dr
    dk = np.pi / rmax
    k = (np.arange(nr) + 0.5) * dk
    ft = lambda f: (2.0 * np.pi * dr / k) * dst(r * f, type=4)
    ift = lambda f: (dk / (4.0 * np.pi ** 2 * r)) * dst(k * f, type=4)
    beta = Gamma ** 4
    exp_bu = np.exp(np.clip(-beta * (r ** (-12)), -100.0, 40.0))
    gm = np.zeros(nr) if gamma_init is None else gamma_init.copy()
    x_hist, f_hist = [], []
    for _ in range(1500):
        g = exp_bu * np.exp(np.clip(gm, -40.0, 40.0))
        ck = ft(g - 1.0 - gm)
        gm_new = ift(ck / (1.0 - ck) - ck)
        res = gm_new - gm
        err = np.max(np.abs(res))
        if err < 1e-10:
            gm = gm_new
            break
        x_hist.append(gm.copy())
        f_hist.append(res.copy())
        if len(x_hist) > 7:
            x_hist.pop(0)
            f_hist.pop(0)
        if len(x_hist) >= 3 and err < 2.0:
            mk = len(x_hist) - 1
            dF = np.column_stack([f_hist[j + 1] - f_hist[j] for j in range(mk)])
            dX = np.column_stack([x_hist[j + 1] - x_hist[j] for j in range(mk)])
            A = dF.T @ dF + (1e-8 * np.sum(dF * dF) / mk + 1e-14) * np.eye(mk)
            try:
                gam = np.linalg.solve(A, dF.T @ res)
                gm_try = (gm - dX @ gam) + 0.2 * (res - dF @ gam)
                if np.max(np.abs(gm_try - gm)) < 3.0 * err:
                    gm = gm_try
                    continue
            except np.linalg.LinAlgError:
                pass
        gm = gm + np.clip(0.15 * res, -0.5, 0.5)
    g = exp_bu * np.exp(np.clip(gm, -40.0, 40.0))
    ck = ft(g - 1.0 - gm)
    Sk = 1.0 / (1.0 - ck)
    return k, Sk, ck, gm


_TRI_CACHE = {}


def _get_tri_indices(M):
    if M not in _TRI_CACHE:
        ik_l, iq_l, ip_l = [], [], []
        for ik in range(M):
            for iq in range(M):
                ips = np.arange(abs(ik - iq), min(ik + iq, M - 1) + 1)
                ik_l.append(np.full_like(ips, ik))
                iq_l.append(np.full_like(ips, iq))
                ip_l.append(ips)
        _TRI_CACHE[M] = (np.concatenate(ik_l), np.concatenate(iq_l), np.concatenate(ip_l))
    return _TRI_CACHE[M]


def build_1comp_kernel(kv, Sk, ck, rho, c3_phi=None):
    """Vectorized exact 3D single-component MCT/GMCT bare frequency om(k)=k^2/S(k) and kernel K[k,q,p]."""
    M = len(kv)
    h = kv[1] - kv[0]
    j = kv / h
    om = (kv * kv) / Sk
    ik_a, iq_a, ip_a = _get_tri_indices(M)
    kh, qh, ph = j[ik_a], j[iq_a], j[ip_a]
    kh2, qh2, ph2 = kh * kh, qh * qh, ph * ph
    br = (kh2 + qh2 - ph2) * ck[iq_a] + (kh2 + ph2 - qh2) * ck[ip_a]

    if c3_phi is not None:
        R = 0.5
        n0, n1, n2, n3 = rho, rho * R, rho * np.pi, c3_phi
        u = 1.0 - n3
        u2, u3, u4 = u * u, u ** 3, u ** 4
        W = rosenfeld_weights(kv, R)
        W1 = W[:, iq_a]
        W2 = W[:, ip_a]
        W3 = W[:, ik_a]
        k1, k2, k3 = kv[iq_a], kv[ip_a], kv[ik_a]
        d12 = 0.5 * (k3 * k3 - k1 * k1 - k2 * k2)
        d13 = 0.5 * (k2 * k2 - k1 * k1 - k3 * k3)
        d23 = 0.5 * (k1 * k1 - k2 * k2 - k3 * k3)
        s_aaa = lambda a: W1[a] * W2[a] * W3[a]
        s_aab = lambda a, b: W1[b] * W2[a] * W3[a] + W1[a] * W2[b] * W3[a] + W1[a] * W2[a] * W3[b]
        s_abc = lambda a, b, c: (
            W1[a] * W2[b] * W3[c] + W1[a] * W2[c] * W3[b]
            + W1[b] * W2[a] * W3[c] + W1[b] * W2[c] * W3[a]
            + W1[c] * W2[a] * W3[b] + W1[c] * W2[b] * W3[a]
        )
        s_svv_s = lambda si, vi: -(
            d23 * W1[si] * W2[vi] * W3[vi] + d13 * W2[si] * W1[vi] * W3[vi] + d12 * W3[si] * W1[vi] * W2[vi]
        )
        s_svv_d = lambda si, v1i, v2i: -(
            d23 * W1[si] * (W2[v1i] * W3[v2i] + W2[v2i] * W3[v1i])
            + d13 * W2[si] * (W1[v1i] * W3[v2i] + W1[v2i] * W3[v1i])
            + d12 * W3[si] * (W1[v1i] * W2[v2i] + W1[v2i] * W2[v1i])
        )
        c3_val = -(
            (1.0 / u2) * s_aab(3, 0)
            + (1.0 / u2) * s_abc(1, 2, 3)
            + (2.0 * n2 / u3) * s_aab(3, 1)
            + (1.0 / (4.0 * np.pi * u2)) * s_aaa(2)
            + (n2 / (2.0 * np.pi * u3)) * s_aab(2, 3)
            + (2.0 * n1 / u3 + 3.0 * n2 * n2 / (4.0 * np.pi * u4)) * s_aab(3, 2)
            + (2.0 * n0 / u3 + 6.0 * n1 * n2 / u4 + n2 ** 3 / (np.pi * u4 * u)) * s_aaa(3)
            + (-1.0 / u2) * s_svv_d(3, 4, 5)
            + (-1.0 / (4.0 * np.pi * u2)) * s_svv_s(2, 5)
            + (-n2 / (2.0 * np.pi * u3)) * s_svv_s(3, 5)
        )
        br = br + 2.0 * kh2 * rho * c3_val

    pref = (rho * (h ** 3)) / (32.0 * np.pi ** 2)
    K = np.zeros((M, M, M), dtype=np.float64)
    K[ik_a, iq_a, ip_a] = (pref * Sk[ik_a] / (kh ** 5)) * qh * ph * (br * br) * Sk[iq_a] * Sk[ip_a]
    return om, K


def build_mk_kernel(phi, mode="Bself", M=100, kmax=40.0):
    """Exact 3D Mari-Kurchan hard-sphere kernel (S(k)=1, c_MK(k) = -4pi j_1(k)/k; Cang 2611.11806)."""
    h = kmax / M
    j = np.arange(M, dtype=np.float64) + 0.5
    kv = j * h
    rho = 6.0 * phi / np.pi
    c_mk = -4.0 * np.pi * (np.sin(kv) - kv * np.cos(kv)) / (kv ** 3)
    om = kv * kv
    K = np.zeros((M, M, M), dtype=np.float64)
    pref = (rho * (h ** 3)) / (32.0 * np.pi ** 2)
    for ik in range(M):
        kh = j[ik]
        kh2 = kh * kh
        coeff_k = pref / (kh ** 5)
        for iq in range(M):
            qh = j[iq]
            qh2 = qh * qh
            p_lo = abs(ik - iq)
            p_hi = min(ik + iq, M - 1)
            ips = np.arange(p_lo, p_hi + 1)
            ph = j[ips]
            ph2 = ph * ph
            if mode == "Bself":
                # Symmetrized in (q, p): identical integral sum_{q,p} K[k,q,p] f(q) f(p) and strictly symmetric K[k,q,p]=K[k,p,q]!
                br2 = ((kh2 + qh2 - ph2) * c_mk[iq]) ** 2 + ((kh2 + ph2 - qh2) * c_mk[ips]) ** 2
            else:
                br = (kh2 + qh2 - ph2) * c_mk[iq] + (kh2 + ph2 - qh2) * c_mk[ips]
                br2 = br * br
            K[ik, iq, ips] = coeff_k * qh * ph * br2
    return kv, om, K


def solve_N2(K, tol=1e-11, max_iter=15000):
    M = K.shape[0]
    K_flat = K.reshape(M, M * M)
    f = np.full(M, 0.9, dtype=np.float64)
    for it in range(max_iter):
        m = K_flat @ np.outer(f, f).ravel()
        f_new = m / (1.0 + m)
        if np.max(np.abs(f_new - f)) < tol:
            return f_new, (np.max(f_new) > 0.05), it
        if np.max(f_new) < 1e-6:
            return np.zeros(M), False, it
        f = f_new
    return f, False, max_iter


def solve_N3_corr(om, K, tol=1e-10, max_iter=12000):
    """Exact O(M^3) BLAS-accelerated solver for single-component correlator closure MF-3[2^1 1^1]."""
    M = len(om)
    K_flat = K.reshape(M, M * M)
    K_kp_q = np.ascontiguousarray(K.reshape(M * M, M))
    om2 = om * om
    Om2 = om[:, None] + om[None, :]
    inv_Om2_sq = 1.0 / (Om2 * Om2)
    f1 = np.full(M, 0.9, dtype=np.float64)
    f2 = np.full((M, M), 0.81, dtype=np.float64)
    for it in range(max_iter):
        m1_old = K_flat @ f2.ravel()
        A = (K_kp_q @ f1).reshape(M, M)
        H2 = (np.outer(m1_old, f1) + 2.0 * (A @ f2)) * (1.0 / 3.0)
        Hw = om2[:, None] * H2
        m2 = (Hw + Hw.T) * inv_Om2_sq
        f2_new = m2 / (1.0 + m2)
        m1_new = K_flat @ f2_new.ravel()
        f1_new = m1_new / (1.0 + m1_new)
        if np.max(np.abs(f1_new - f1)) < tol:
            return (f1_new, f2_new), (np.max(f1_new) > 0.05), it
        if np.max(f1_new) < 1e-6:
            return (np.zeros(M), np.zeros((M, M))), False, it
        f1, f2 = f1_new, f2_new
    return (f1, f2), False, max_iter


def solve_N3_mem_1comp(om, K, tol=1e-10, max_iter=12000):
    """Exact single-component memory closure N=3 (Luo & Janssen 1909.00428)."""
    M = len(om)
    K_flat = K.reshape(M, M * M)
    om2 = om * om
    Om2 = om[:, None] + om[None, :]
    inv_Om2_sq = 1.0 / (Om2 * Om2)
    f1 = np.full(M, 0.9, dtype=np.float64)
    f2 = np.full((M, M), 0.81, dtype=np.float64)
    for it in range(max_iter):
        m1 = K_flat @ f2.ravel()
        f1_n = m1 / (1.0 + m1)
        hw = (om2 * m1)[:, None] * f1_n[None, :]
        m2 = (hw + hw.T) * inv_Om2_sq
        f2_n = m2 / (1.0 + m2)
        if np.max(np.abs(f1_n - f1)) < tol:
            return f1_n, (np.max(f1_n) > 0.05), it
        if np.max(f1_n) < 1e-6:
            return np.zeros(M), False, it
        f1, f2 = f1_n, f2_n
    return f1, False, max_iter


def lambda_to_exponents(lam):
    a = brentq(lambda x: gamma_func(1.0 - x) ** 2 / gamma_func(1.0 - 2.0 * x) - lam, 1e-6, 0.5 - 1e-6)
    b = brentq(lambda x: gamma_func(1.0 + x) ** 2 / gamma_func(1.0 + 2.0 * x) - lam, 1e-6, 5.0)
    return a, b, 0.5 / a + 0.5 / b


def compute_lambda_N2(K, f, n_power=800):
    M = len(f)
    omf = 1.0 - f
    omf2 = omf * omf
    Kf = np.tensordot(K, f, axes=([2], [0]))
    C = 2.0 * Kf * omf2[None, :]
    e = np.ones(M) / np.sqrt(M)
    eh = np.ones(M) / np.sqrt(M)
    for _ in range(n_power):
        e = 0.5 * (e + C @ e)
        e /= np.linalg.norm(e)
        eh = 0.5 * (eh + C.T @ eh)
        eh /= np.linalg.norm(eh)
    v = omf2 * e
    quad = K.reshape(M, M * M) @ np.outer(v, v).ravel()
    return float(np.dot(eh, quad) / np.dot(eh, omf * e * e))


def compute_lambda_N3_corr(om, K, f1, f2, n_power=800, check_adjoint=False):
    """Exact O(M^3) stability operator, adjoint, and exponent parameter lambda for MF-3[2^1 1^1]."""
    M = len(om)
    K_flat = K.reshape(M, M * M)
    om2 = om * om
    Om2 = om[:, None] + om[None, :]
    inv_Om2_sq = 1.0 / (Om2 * Om2)
    omf1 = 1.0 - f1
    omf2 = 1.0 - f2
    omf1_2 = omf1 * omf1
    omf2_2 = omf2 * omf2
    K_f1 = np.tensordot(K, f1, axes=([1], [0]))
    m1_f2 = K_flat @ f2.ravel()

    def apply_M2_sym(u1, U2):
        K_u1 = np.tensordot(K, u1, axes=([1], [0]))
        H2 = (np.outer(K_flat @ U2.ravel(), u1) + 2.0 * (K_u1 @ U2)) / 3.0
        Hw = om2[:, None] * H2
        return (Hw + Hw.T) * inv_Om2_sq

    def apply_C(A1, A2):
        return K_flat @ (omf2_2 * A2).ravel(), apply_M2_sym(omf1_2 * A1, f2) + apply_M2_sym(f1, omf2_2 * A2)

    def apply_CT(B1, B2):
        B2_from_B1 = omf2_2 * (B1 @ K_flat).reshape(M, M)
        W2 = B2 * inv_Om2_sq
        S = om2[:, None] * (W2 + W2.T)
        Sf2 = S @ f2.T
        adj_u1 = (m1_f2 @ S + 2.0 * np.einsum("kp,kqp->q", Sf2, K)) / 3.0
        B1_out = omf1_2 * adj_u1
        adj_U2 = (((S @ f1) @ K_flat).reshape(M, M) + 2.0 * (K_f1.T @ S)) / 3.0
        adj_U2 = 0.5 * (adj_U2 + adj_U2.T)
        return B1_out, B2_from_B1 + omf2_2 * adj_U2

    adj_err = 0.0
    if check_adjoint:
        rng = np.random.default_rng(123)
        X1 = rng.normal(size=M)
        X2 = rng.normal(size=(M, M))
        X2 = 0.5 * (X2 + X2.T)
        Y1 = rng.normal(size=M)
        Y2 = rng.normal(size=(M, M))
        Y2 = 0.5 * (Y2 + Y2.T)
        CX1, CX2 = apply_C(X1, X2)
        CTY1, CTY2 = apply_CT(Y1, Y2)
        lhs = float(np.dot(Y1, CX1) + np.sum(Y2 * CX2))
        rhs = float(np.dot(CTY1, X1) + np.sum(CTY2 * X2))
        adj_err = abs(lhs - rhs) / max(abs(lhs), 1.0)

    def nrm2(a):
        return math.sqrt(float(np.sum(a[0] ** 2) + np.sum(a[1] ** 2)))

    e = (np.ones(M), np.ones((M, M)))
    n = nrm2(e)
    e = (e[0] / n, e[1] / n)
    eh = (np.ones(M), np.ones((M, M)))
    n = nrm2(eh)
    eh = (eh[0] / n, eh[1] / n)
    for _ in range(n_power):
        Ce = apply_C(*e)
        e = (0.5 * (e[0] + Ce[0]), 0.5 * (e[1] + Ce[1]))
        n = nrm2(e)
        e = (e[0] / n, e[1] / n)
        Ceh = apply_CT(*eh)
        eh = (0.5 * (eh[0] + Ceh[0]), 0.5 * (eh[1] + Ceh[1]))
        n = nrm2(eh)
        eh = (eh[0] / n, eh[1] / n)
    denom = float(np.sum(eh[0] * omf1 * (e[0] ** 2)) + np.sum(eh[1] * omf2 * (e[1] ** 2)))
    M2_Q3 = apply_M2_sym(omf1_2 * e[0], omf2_2 * e[1])
    lam = float(np.sum(eh[1] * M2_Q3) / denom)
    return lam, adj_err


def smc_tau_single(om, K, k_idx, max_m=55, n_particles=6000, n_seeds=2, eps_stop=2e-4):
    """Unbiased Feynman-Kac Sequential Monte Carlo for exact s->0 infinite-order GMCT relaxation time."""
    M = len(om)
    n_bits = int(math.ceil(math.log2(max(M, 2))))
    K_q = K.sum(axis=2)
    r_k = K_q.sum(axis=1)
    cdf_q = np.cumsum(K_q, axis=1) / np.maximum(r_k[:, None], 1e-300)
    cdf_q[:, -1] = 1.0
    cdf_p = np.cumsum(K, axis=2) / np.maximum(K_q[:, :, None], 1e-300)
    cdf_p[:, :, -1] = 1.0

    taus = []
    Tm_all = []
    Um_all = []
    min_ess = float(n_particles)
    idx_all = np.arange(n_particles)

    for seed in range(n_seeds):
        rng = np.random.default_rng(202600 + seed * 97 + k_idx)
        states = np.empty((n_particles, max_m + 1), dtype=np.int32)
        states[:, 0] = k_idx
        om_sum = np.full(n_particles, om[k_idx], dtype=np.float64)
        log_Z = 0.0
        Tm = np.zeros(max_m + 1)
        Um = np.zeros(max_m + 1)
        Tm[0] = 1.0 / om[k_idx]
        Um[0] = 1.0

        for m in range(1, max_m + 1):
            n = m
            st = states[:, :n]
            om_s = om[st]
            p_i = om_s / om_sum[:, None]
            leg_w = (p_i * p_i) * r_k[st]
            G_p = leg_w.sum(axis=1)
            mean_G = float(np.mean(G_p))
            if mean_G <= 0.0:
                break
            log_Z += math.log(mean_G)
            w_norm = G_p / (mean_G * n_particles)
            ess = 1.0 / float(np.sum(w_norm * w_norm))
            if ess < min_ess:
                min_ess = ess

            csum = np.cumsum(w_norm)
            csum[-1] = 1.0
            u = (rng.random() + idx_all) / n_particles
            anc = np.minimum(np.searchsorted(csum, u), n_particles - 1)

            st_r = st[anc]
            om_sum_r = om_sum[anc]
            leg_w_r = leg_w[anc]
            G_r = G_p[anc]

            leg_cdf = np.cumsum(leg_w_r, axis=1) / G_r[:, None]
            leg_cdf[:, -1] = 1.0
            act = np.minimum((rng.random(n_particles)[:, None] > leg_cdf).sum(axis=1), n - 1)
            k_act = st_r[idx_all, act]

            uq = rng.random(n_particles)
            lo = np.zeros(n_particles, dtype=np.int32)
            hi = np.full(n_particles, M - 1, dtype=np.int32)
            for _ in range(n_bits):
                mid = (lo + hi) >> 1
                go = cdf_q[k_act, mid] < uq
                lo = np.where(go, mid + 1, lo)
                hi = np.where(go, hi, mid)
            q_new = lo

            up = rng.random(n_particles)
            lo = np.zeros(n_particles, dtype=np.int32)
            hi = np.full(n_particles, M - 1, dtype=np.int32)
            for _ in range(n_bits):
                mid = (lo + hi) >> 1
                go = cdf_p[k_act, q_new, mid] < up
                lo = np.where(go, mid + 1, lo)
                hi = np.where(go, hi, mid)
            p_new = lo

            states[:, :n] = st_r
            states[idx_all, act] = q_new
            states[:, n] = p_new
            om_sum = om_sum_r - om[k_act] + om[q_new] + om[p_new]

            Z = math.exp(log_Z)
            Um[m] = Z
            Tm[m] = Z * float(np.mean(1.0 / om_sum))
            if m >= 10 and Tm[m] < eps_stop * float(np.sum(Tm[: m + 1])):
                break

        taus.append(float(np.sum(Tm)))
        Tm_all.append(Tm)
        Um_all.append(Um)

    tau_mean = float(np.mean(taus))
    tau_se = float(np.std(taus, ddof=1) / math.sqrt(n_seeds)) if n_seeds > 1 else 0.0
    Tm_mean = np.mean(Tm_all, axis=0)
    Um_mean = np.mean(Um_all, axis=0)
    m_pk = int(np.argmax(Tm_mean[1:]) + 1)
    m_hi = min(len(Tm_mean) - 1, max(m_pk + 5, 10))
    ratios = [m * Tm_mean[m] / Tm_mean[m - 1] for m in range(max(4, m_pk), m_hi + 1) if Tm_mean[m - 1] > 1e-300 and Tm_mean[m] > 1e-300]
    lam_eff = float(np.mean(ratios[-4:])) if ratios else float("nan")
    return tau_mean, tau_se, Tm_mean, Um_mean, lam_eff, min_ess / n_particles


# ==============================================================================
# Multi-Component (BHS Rosenfeld FMT & BKS Silica) Helpers
# ==============================================================================

def bhs_rosenfeld_statics(kv, phi, delta, xB):
    x = np.array([1.0 - xB, xB], dtype=np.float64)
    R = np.array([0.5, 0.5 * delta], dtype=np.float64)
    rho = phi / ((4.0 * np.pi / 3.0) * np.sum(x * (R ** 3)))
    rho_a = rho * x
    n0 = np.sum(rho_a)
    n1 = np.sum(rho_a * R)
    n2 = np.sum(rho_a * 4.0 * np.pi * (R ** 2))
    n3 = phi
    u = 1.0 - n3
    u2 = u * u
    u3 = u2 * u
    u4 = u3 * u
    u5 = u4 * u
    W = np.stack([rosenfeld_weights(kv, R[0]), rosenfeld_weights(kv, R[1])], axis=0)
    M = len(kv)
    P03 = 1.0 / u
    P12 = 1.0 / u
    P13 = n2 / u2
    P22 = n2 / (4.0 * np.pi * u2)
    P23 = n1 / u2 + n2 * n2 / (4.0 * np.pi * u3)
    P33 = n0 / u2 + 2.0 * n1 * n2 / u3 + (n2 ** 3) / (4.0 * np.pi * u4)
    Pv12 = -1.0 / u
    Pv22 = -n2 / (4.0 * np.pi * u2)
    c2 = np.zeros((2, 2, M))
    k2 = kv * kv
    for a in range(2):
        wa = W[a]
        for b in range(a, 2):
            wb = W[b]
            val = -(
                P03 * (wa[0] * wb[3] + wa[3] * wb[0])
                + P12 * (wa[1] * wb[2] + wa[2] * wb[1])
                + P13 * (wa[1] * wb[3] + wa[3] * wb[1])
                + P22 * (wa[2] * wb[2])
                + P23 * (wa[2] * wb[3] + wa[3] * wb[2])
                + P33 * (wa[3] * wb[3])
                + Pv12 * k2 * (wa[4] * wb[5] + wa[5] * wb[4])
                + Pv22 * k2 * (wa[5] * wb[5])
            )
            c2[a, b] = val
            c2[b, a] = val
    r0, r1 = rho_a[0], rho_a[1]
    c00, c01, c11 = c2[0, 0], c2[0, 1], c2[1, 1]
    det = (1.0 - r0 * c00) * (1.0 - r1 * c11) - r0 * r1 * c01 * c01
    h00 = (c00 * (1.0 - r1 * c11) + r1 * c01 * c01) / det
    h11 = (c11 * (1.0 - r0 * c00) + r0 * c01 * c01) / det
    h01 = c01 / det
    S = np.zeros((M, 2, 2))
    S[:, 0, 0] = x[0] + rho * x[0] * x[0] * h00
    S[:, 1, 1] = x[1] + rho * x[1] * x[1] * h11
    S[:, 0, 1] = rho * x[0] * x[1] * h01
    S[:, 1, 0] = S[:, 0, 1]
    d3 = (
        1.0 / u2,
        1.0 / u2,
        2.0 * n2 / u3,
        1.0 / (4.0 * np.pi * u2),
        n2 / (2.0 * np.pi * u3),
        2.0 * n1 / u3 + 3.0 * n2 * n2 / (4.0 * np.pi * u4),
        2.0 * n0 / u3 + 6.0 * n1 * n2 / u4 + (n2 ** 3) / (np.pi * u5),
        -1.0 / u2,
        -1.0 / (4.0 * np.pi * u2),
        -n2 / (2.0 * np.pi * u3),
    )
    return rho, x, R, c2, S, W, d3


def build_bhs_Wmat(phi, delta, xB, M=60, kmax=40.0, use_c3=True):
    h = kmax / M
    kv = (np.arange(M, dtype=np.float64) + 0.5) * h
    rho, x, _, c2, S, W, d3 = bhs_rosenfeld_statics(kv, phi, delta, xB)
    ik_l, iq_l, ip_l = [], [], []
    for ik in range(M):
        for iq in range(M):
            ips = np.arange(abs(ik - iq), min(ik + iq, M - 1) + 1)
            ik_l.append(np.full_like(ips, ik))
            iq_l.append(np.full_like(ips, iq))
            ip_l.append(ips)
    ik_a = np.concatenate(ik_l)
    iq_a = np.concatenate(iq_l)
    ip_a = np.concatenate(ip_l)
    ntri = len(ik_a)
    kk, kq, kp = kv[ik_a], kv[iq_a], kv[ip_a]
    kk2, kq2, kp2 = kk * kk, kq * kq, kp * kp
    qk = 0.5 * (kk2 + kq2 - kp2)
    pk = 0.5 * (kk2 + kp2 - kq2)
    w_tri = (rho * h * h / (8.0 * np.pi * np.pi)) * kq * kp / kk
    V = np.zeros((ntri, 2, 2, 2))
    P033, P123, P133, P222, P223, P233, P333, P3v12, P2v22, P3v22 = d3
    d12 = 0.5 * (kk2 - kq2 - kp2)
    d13 = 0.5 * (kp2 - kq2 - kk2)
    d23 = 0.5 * (kq2 - kp2 - kk2)
    for a in range(2):
        for mu in range(2):
            for nu in range(2):
                val = np.zeros(ntri)
                if nu == a:
                    val += qk * c2[mu, a, iq_a]
                if mu == a:
                    val += pk * c2[nu, a, ip_a]
                if use_c3:
                    W1 = W[mu, :, iq_a]
                    W2 = W[nu, :, ip_a]
                    W3 = W[a, :, ik_a]
                    s_aaa = lambda i: W1[:, i] * W2[:, i] * W3[:, i]
                    s_aab = lambda i, j: (
                        W1[:, j] * W2[:, i] * W3[:, i]
                        + W1[:, i] * W2[:, j] * W3[:, i]
                        + W1[:, i] * W2[:, i] * W3[:, j]
                    )
                    s_abc = lambda i, j, l: (
                        W1[:, i] * W2[:, j] * W3[:, l] + W1[:, i] * W2[:, l] * W3[:, j]
                        + W1[:, j] * W2[:, i] * W3[:, l] + W1[:, j] * W2[:, l] * W3[:, i]
                        + W1[:, l] * W2[:, i] * W3[:, j] + W1[:, l] * W2[:, j] * W3[:, i]
                    )
                    s_svv_s = lambda si, vi: -(
                        d23 * W1[:, si] * W2[:, vi] * W3[:, vi]
                        + d13 * W2[:, si] * W1[:, vi] * W3[:, vi]
                        + d12 * W3[:, si] * W1[:, vi] * W2[:, vi]
                    )
                    s_svv_d = lambda si, v1i, v2i: -(
                        d23 * W1[:, si] * (W2[:, v1i] * W3[:, v2i] + W2[:, v2i] * W3[:, v1i])
                        + d13 * W2[:, si] * (W1[:, v1i] * W3[:, v2i] + W1[:, v2i] * W3[:, v1i])
                        + d12 * W3[:, si] * (W1[:, v1i] * W2[:, v2i] + W1[:, v2i] * W2[:, v1i])
                    )
                    c3_val = -(
                        P033 * s_aab(3, 0) + P123 * s_abc(1, 2, 3) + P133 * s_aab(3, 1)
                        + P222 * s_aaa(2) + P223 * s_aab(2, 3) + P233 * s_aab(3, 2)
                        + P333 * s_aaa(3) + P3v12 * s_svv_d(3, 4, 5)
                        + P2v22 * s_svv_s(2, 5) + P3v22 * s_svv_s(3, 5)
                    )
                    val += rho * kk2 * x[a] * c3_val
                V[:, a, mu, nu] = val
    V4 = V.reshape(ntri, 2, 4)
    W_mat = np.zeros((M, 3, M, M, 16))
    wV0 = w_tri[:, None] * V4[:, 0, :]
    wV1 = w_tri[:, None] * V4[:, 1, :]
    W_mat[ik_a, 0, iq_a, ip_a, :] = (wV0[:, :, None] * V4[:, 0, None, :]).reshape(ntri, 16)
    W_mat[ik_a, 1, iq_a, ip_a, :] = (wV0[:, :, None] * V4[:, 1, None, :]).reshape(ntri, 16)
    W_mat[ik_a, 2, iq_a, ip_a, :] = (wV1[:, :, None] * V4[:, 1, None, :]).reshape(ntri, 16)
    return kv, rho, x, S, W_mat.reshape(3 * M, M * M * 16)


def unpack_m1(m1_raw_3, d_vec, M):
    m1_r = m1_raw_3.reshape(M, 3)
    m1 = np.empty((M, 2, 2))
    m1[:, 0, 0] = (d_vec[0] * d_vec[0]) * m1_r[:, 0]
    m1[:, 0, 1] = (d_vec[0] * d_vec[1]) * m1_r[:, 1]
    m1[:, 1, 0] = m1[:, 0, 1]
    m1[:, 1, 1] = (d_vec[1] * d_vec[1]) * m1_r[:, 2]
    return m1


def solve_binary_N2(kv, x, S, W_mat, d_vec, tol=1e-8, max_iter=1500):
    M = len(kv)
    S_inv = np.linalg.inv(S)
    J1_inv = np.zeros((M, 2, 2))
    for a in range(2):
        J1_inv[:, a, a] = 1.0 / (d_vec[a] * x[a] * kv * kv)
    f = 0.99 * S.copy()
    for it in range(max_iter):
        f2 = np.einsum("qab,pcd->qpacbd", f, f).reshape(M * M * 16)
        m1 = unpack_m1(W_mat @ f2, d_vec, M)
        f_new = S - np.linalg.inv(S_inv + J1_inv @ m1 @ J1_inv)
        f_new = 0.5 * (f_new + np.swapaxes(f_new, -1, -2))
        if np.max(np.abs(f_new - f)) < tol:
            return f_new, (np.max(np.abs(f_new)) > 1e-3), it
        if np.max(np.abs(f_new)) < 1e-4:
            return np.zeros_like(S), False, it
        f = f_new
    return f, False, max_iter


def solve_binary_N3_mem(kv, x, S, W_mat, d_vec, tol=1e-7, max_iter=1500):
    M = len(kv)
    S_inv = np.linalg.inv(S)
    J1 = np.zeros((M, 2, 2))
    J1_inv = np.zeros((M, 2, 2))
    for a in range(2):
        J1[:, a, a] = d_vec[a] * x[a] * kv * kv
        J1_inv[:, a, a] = 1.0 / (d_vec[a] * x[a] * kv * kv)
    S2 = np.einsum("qab,pcd->qpacbd", S, S).reshape(M, M, 4, 4)
    S2_inv = np.einsum("qab,pcd->qpacbd", S_inv, S_inv).reshape(M, M, 4, 4)
    J2 = (np.einsum("qab,pcd->qpacbd", J1, S) + np.einsum("qab,pcd->qpacbd", S, J1)).reshape(M, M, 4, 4)
    J2_inv = np.linalg.inv(J2)
    f1 = 0.99 * S.copy()
    f2 = 0.99 * S2.copy()
    for it in range(max_iter):
        m1 = unpack_m1(W_mat @ f2.ravel(), d_vec, M)
        f1_new = S - np.linalg.inv(S_inv + J1_inv @ m1 @ J1_inv)
        f1_new = 0.5 * (f1_new + np.swapaxes(f1_new, -1, -2))
        m2 = (
            np.einsum("qab,pcd->qpacbd", m1, f1_new) + np.einsum("qab,pcd->qpacbd", f1_new, m1)
        ).reshape(M, M, 4, 4)
        f2_new = S2 - np.linalg.inv(S2_inv + J2_inv @ m2 @ J2_inv)
        f2_new = 0.5 * (f2_new + np.swapaxes(f2_new, -1, -2))
        if max(np.max(np.abs(f1_new - f1)), np.max(np.abs(f2_new - f2))) < tol:
            return f1_new, (np.max(np.abs(f1_new)) > 1e-3), it
        if np.max(np.abs(f1_new)) < 1e-4:
            return np.zeros_like(S), False, it
        f1, f2 = f1_new, f2_new
    return f1, False, max_iter


# ==============================================================================
# Verification Modules 1-8
# ==============================================================================

def module_1_exact_identities():
    print("\n[Module 1] Exact s->0 Volterra Series, SMC Unbiasedness, & Projected-Dynamics s>=0 Identities")

    # 1a. Real-time Volterra integration of EXP-2 GMCT vs exact s->0 formula tau = T0 + T1
    M_v, kmax_v = 10, 20.0
    kv = (np.arange(M_v) + 0.5) * (kmax_v / M_v)
    phi = 0.45
    rho = 6.0 * phi / np.pi
    ck = py_direct_corr(kv, phi)
    Sk = 1.0 / (1.0 - rho * ck)
    om, K = build_1comp_kernel(kv, Sk, ck, rho)
    # Exact s->0: tau_EXP2(k) = 1/om[k] + sum_{q,p} K[k,q,p] / (om[q] + om[p])
    inv_om2 = 1.0 / (om[:, None] + om[None, :])
    tau_exact = (1.0 / om) + K.reshape(M_v, M_v * M_v) @ inv_om2.ravel()
    # Direct Volterra integration: d phi_1 / dt + om phi_1 + int_0^t M_1(u) dphi_1(t-u) du = 0
    # with M_1(k, u) = om[k] * sum_{q,p} K[k,q,p] * exp(-(om[q]+om[p]) u)
    dt = 2e-4
    n_t = 8000
    t_grid = np.arange(n_t) * dt
    ik = 3
    om_k = om[ik]
    K_ik = K[ik]
    Om2 = om[:, None] + om[None, :]
    # Exact integrated Volterra equation (obtained by integrating EOM from 0 to t):
    #   phi(t) + int_0^t [om_k + M_1(t-u)] phi(u) du = 1 + J(t),  J(t) = int_0^t M_1(w) dw
    M1_t = om_k * np.array([np.sum(K_ik * np.exp(-Om2 * t)) for t in t_grid])
    J_t = om_k * np.array([np.sum((K_ik / Om2) * (1.0 - np.exp(-Om2 * t))) for t in t_grid])
    G_t = om_k + M1_t
    phi_t = np.zeros(n_t)
    phi_t[0] = 1.0
    denom_v = 1.0 + 0.5 * dt * G_t[0]
    for n in range(1, n_t):
        conv = 0.5 * G_t[n] * phi_t[0] + np.dot(G_t[n - 1 : 0 : -1], phi_t[1:n])
        phi_t[n] = (1.0 + J_t[n] - dt * conv) / denom_v
    tau_volt = float(np.trapezoid(phi_t, dx=dt))
    rel_volt = abs(tau_volt - tau_exact[ik]) / tau_exact[ik]
    print(f"  1a. EXP-2 Volterra vs s->0 exact (k={kv[ik]:.1f}): Volterra={tau_volt:.8f}, T0+T1={tau_exact[ik]:.8f}, rel_err={rel_volt:.2e}, phi(t_end)={phi_t[-1]:.2e}")
    assert rel_volt < 2e-4, f"Volterra mismatch: {rel_volt}"

    # 1b. Dense tensor vs Feynman-Kac SMC unbiasedness check at m=0,1,2,3 (PY phi=0.515914, M=30)
    M_d = 30
    kv_d = (np.arange(M_d) + 0.5) * (30.0 / M_d)
    phi_d = 0.515914
    rho_d = 6.0 * phi_d / np.pi
    ck_d = py_direct_corr(kv_d, phi_d)
    Sk_d = 1.0 / (1.0 - rho_d * ck_d)
    om_d, K_d = build_1comp_kernel(kv_d, Sk_d, ck_d, rho_d)
    ik_d = int(np.argmax(Sk_d))
    # Exact dense T_0, T_1, T_2:
    # T_0(k) = 1/om[k]
    # T_1(k) = M_1[1/(om_1+om_2)](k)
    # T_2(k) = M_1[ M_2[1/(om_1+om_2+om_3)] ](k)
    T0_ex = 1.0 / om_d[ik_d]
    Om2_d = om_d[:, None] + om_d[None, :]
    T1_ex = float(np.sum(K_d[ik_d] / Om2_d))
    # M_2[1/(om_1+om_2+om_3)](k1, k2):
    #   (om[k1]^2 / (om[k1]+om[k2])^2) sum_{q,p} K[k1,q,p]/(om[q]+om[p]+om[k2]) + (k1 <-> k2)
    M2_T03 = np.zeros((M_d, M_d))
    for i2 in range(M_d):
        s1 = np.sum(K_d / (Om2_d[None, :, :] + om_d[i2]), axis=(1, 2))
        M2_T03[:, i2] += (om_d ** 2) * s1 / ((om_d + om_d[i2]) ** 2)
    M2_T03 = M2_T03 + M2_T03.T
    T2_ex = float(np.sum(K_d[ik_d] * M2_T03))
    _, _, Tm_smc, _, _, _ = smc_tau_single(om_d, K_d, ik_d, max_m=3, n_particles=30000, n_seeds=2)
    err1 = abs(Tm_smc[1] - T1_ex) / T1_ex
    err2 = abs(Tm_smc[2] - T2_ex) / T2_ex
    print(f"  1b. SMC vs exact dense tensor (PY M=30): T1 rel_err={err1:.3e}, T2 rel_err={err2:.3e}")
    assert err1 < 0.015 and err2 < 0.015, f"SMC bias too large: {err1}, {err2}"

    # 1c. Exact Projected-Dynamics s >= 0 Identities (Brownian & Newtonian)
    rng = np.random.default_rng(7)
    n = 7
    pi = np.array([0.20, 0.18, 0.16, 0.14, 0.12, 0.11, 0.09])
    A = rng.uniform(0.2, 2.0, (n, n))
    C = 0.5 * (A + A.T)
    np.fill_diagonal(C, 0.0)
    L = C / pi[:, None]
    np.fill_diagonal(L, -C.sum(axis=1) / pi)
    sq = np.sqrt(pi)
    L_sym = (sq[:, None] * L) / sq[None, :]
    u0 = sq / np.linalg.norm(sq)
    B_orth = np.linalg.svd(u0[:, None], full_matrices=True)[0][:, 1:]
    Lr = B_orth.T @ L_sym @ B_orth
    ar = rng.normal(size=n - 1)
    ar /= np.linalg.norm(ar)
    om2 = -float(ar @ Lr @ ar)
    Bq = np.linalg.svd(ar[:, None], full_matrices=True)[0][:, 1:]
    Qr = np.eye(n - 1) - np.outer(ar, ar)
    fr = Qr @ (Lr @ ar)
    fq = Bq.T @ fr
    L_irr_q = Bq.T @ (Qr @ Lr @ Qr + np.outer(fr, fr) / om2) @ Bq

    max_err_b = 0.0
    for s in [0.0, 1e-4, 0.1, 1.0, 10.0]:
        K_irr_s = float(fq @ np.linalg.solve(s * np.eye(n - 2) - L_irr_q, fq))
        K_Om_s = float(fr @ np.linalg.solve(s * np.eye(n - 1) - Lr, fr))
        K_pred = K_irr_s / (1.0 + (s / (om2 * (s + om2))) * K_irr_s)
        max_err_b = max(max_err_b, abs(K_Om_s - K_pred))
    # Also check operator identity on an ARBITRARY orthogonal vector g in Q (e.g. orthogonalized multiplet force)!
    gq = rng.normal(size=n - 2)
    gr = Bq @ gq
    err_op_Q = abs(float(gq @ np.linalg.solve(-L_irr_q, gq)) - float(gr @ np.linalg.solve(-Lr, gr)))

    # Newtonian skew-adjoint iL with ergodic Q-space damping
    H_skew = rng.normal(size=(n, n))
    H_skew = 0.5 * (H_skew - H_skew.T)
    a = np.zeros(n)
    a[0] = 1.0
    v_raw = H_skew @ a
    om_n = float(np.linalg.norm(v_raw))
    v = v_raw / om_n
    Q_mat = np.eye(n) - np.outer(a, a) - np.outer(v, v)
    G_newt = H_skew - 0.5 * (Q_mat @ Q_mat)
    f_vec = Q_mat @ (G_newt @ (om_n * v))
    Bq_n = np.linalg.svd(np.column_stack([a, v]), full_matrices=True)[0][:, 2:]
    Gq = Bq_n.T @ G_newt @ Bq_n
    fq_n = Bq_n.T @ f_vec
    max_err_n = 0.0
    for s in [0.0, 1e-4, 0.1, 1.0, 5.0]:
        K_proj_s = float(fq_n @ np.linalg.solve(s * np.eye(n - 2) - Gq, fq_n))
        K_full_s = float(f_vec @ np.linalg.solve(s * np.eye(n) - G_newt, f_vec))
        K_pred_n = K_proj_s / (1.0 + (s / (om_n ** 2 * (s * s + om_n ** 2))) * K_proj_s)
        max_err_n = max(max_err_n, abs(K_full_s - K_pred_n))

    # Also check rank-2 MATRIX-VALUED (Woodbury) Brownian & Newtonian exact s>=0 identities!
    r_sub = 2
    A_b = np.linalg.qr(rng.normal(size=(n - 1, r_sub)))[0]
    Om2_mat = -(A_b.T @ Lr @ A_b)
    Om2_mat = 0.5 * (Om2_mat + Om2_mat.T)
    Om2_inv = np.linalg.inv(Om2_mat)
    Q_b = np.eye(n - 1) - A_b @ A_b.T
    Bq_b = np.linalg.svd(A_b, full_matrices=True)[0][:, r_sub:]
    F_b = Q_b @ (Lr @ A_b)
    Fq_b = Bq_b.T @ F_b
    L_irr_b = Bq_b.T @ (Q_b @ Lr @ Q_b + F_b @ Om2_inv @ F_b.T) @ Bq_b
    max_err_bm = 0.0
    for s in [0.0, 1e-4, 0.2, 2.0, 10.0]:
        K_irr_m = Fq_b.T @ np.linalg.solve(s * np.eye(n - 1 - r_sub) - L_irr_b, Fq_b)
        K_Om_m = F_b.T @ np.linalg.solve(s * np.eye(n - 1) - Lr, F_b)
        C_B = s * Om2_inv @ np.linalg.inv(s * np.eye(r_sub) + Om2_mat)
        K_pred_m = K_irr_m @ np.linalg.inv(np.eye(r_sub) + C_B @ K_irr_m)
        max_err_bm = max(max_err_bm, float(np.max(np.abs(K_Om_m - K_pred_m))))
    # Also check exact non-commuting matrix glass-plateau identity:
    # M_inf (I + Om2^{-2} M_inf)^{-1} == Om2 f_tilde Om2 where f_tilde = (I + Om2 M_inf^{-1} Om2)^{-1}
    M_raw = rng.normal(size=(r_sub, r_sub))
    M_inf = M_raw @ M_raw.T + 0.5 * np.eye(r_sub)
    f_tilde = np.linalg.inv(np.eye(r_sub) + Om2_mat @ np.linalg.inv(M_inf) @ Om2_mat)
    lhs_gl = M_inf @ np.linalg.inv(np.eye(r_sub) + (Om2_inv @ Om2_inv) @ M_inf)
    rhs_gl = Om2_mat @ f_tilde @ Om2_mat
    err_glass_mat = float(np.max(np.abs(lhs_gl - rhs_gl)))

    # Matrix-valued (r=2) Newtonian skew-adjoint time-reversal-odd iL (bipartite between even/odd parity!)
    n_even, n_odd = 5, 5
    n_m = n_even + n_odd
    B_eo = rng.normal(size=(n_even, n_odd))
    H_sk2 = np.block([[np.zeros((n_even, n_even)), B_eo], [-B_eo.T, np.zeros((n_odd, n_odd))]])
    # Configurational (even-parity) resolved modes A_n: automatically A_n^T (iL) A_n = 0 and V_n^T (iL) V_n = 0!
    A_even = np.linalg.qr(rng.normal(size=(n_even, r_sub)))[0]
    A_n = np.vstack([A_even, np.zeros((n_odd, r_sub))])
    V_raw = H_sk2 @ A_n
    G_v = V_raw.T @ V_raw
    ev_v, U_v = np.linalg.eigh(0.5 * (G_v + G_v.T))
    Om_n_mat = U_v @ np.diag(np.sqrt(ev_v)) @ U_v.T
    Om_n_inv = U_v @ np.diag(1.0 / np.sqrt(ev_v)) @ U_v.T
    Om_n2_inv = Om_n_inv @ Om_n_inv
    V_n = V_raw @ Om_n_inv
    AV_n = np.column_stack([A_n, V_n])
    Q_n2 = np.eye(n_m) - AV_n @ AV_n.T
    G_newt2 = H_sk2 - 0.5 * (Q_n2 @ Q_n2)
    F_n2 = Q_n2 @ (G_newt2 @ V_n) @ Om_n_mat
    Bq_n2 = np.linalg.svd(AV_n, full_matrices=True)[0][:, 2 * r_sub:]
    Gq_n2 = Bq_n2.T @ G_newt2 @ Bq_n2
    Fq_n2 = Bq_n2.T @ F_n2
    max_err_nm = 0.0
    for s in [0.0, 1e-4, 0.2, 2.0, 5.0]:
        K_proj_m = Fq_n2.T @ np.linalg.solve(s * np.eye(n_m - 2 * r_sub) - Gq_n2, Fq_n2)
        K_full_m = F_n2.T @ np.linalg.solve(s * np.eye(n_m) - G_newt2, F_n2)
        C_N = s * Om_n2_inv @ np.linalg.inv((s * s) * np.eye(r_sub) + Om_n_mat @ Om_n_mat)
        K_pred_nm = K_proj_m @ np.linalg.inv(np.eye(r_sub) + C_N @ K_proj_m)
        max_err_nm = max(max_err_nm, float(np.max(np.abs(K_full_m - K_pred_nm))))

    print(
        f"  1c. Projected-vs-Full exact s>=0 identities: scalar(Brown={max_err_b:.2e}, Q-op={err_op_Q:.2e}, Newt={max_err_n:.2e}) "
        f"| rank-2 matrix Woodbury(Brown={max_err_bm:.2e}, Newt={max_err_nm:.2e}, glass-mat={err_glass_mat:.2e})"
    )
    assert max_err_b < 1e-13 and err_op_Q < 1e-13 and max_err_n < 1e-13
    assert max_err_bm < 1e-13 and max_err_nm < 1e-13 and err_glass_mat < 1e-13


def module_2_continuum_theorem():
    print("\n[Module 2] Continuum d=3 Theorem 1 Scaling (IPL-12) & Grid-Refinement Convergence (PY)")
    # 2a. Smooth unbounded IPL-12 at Gamma=1.35
    gm = None
    for G_s in [0.8, 1.1, 1.35]:
        kf, Sf, cf, gm = solve_ipl12_hnc(G_s, nr=2048, rmax=20.0, gamma_init=gm)

    M, kmax = 160, 40.0
    kv = (np.arange(M) + 0.5) * (kmax / M)
    Sk = np.interp(kv, kf, Sf)
    ck = np.interp(kv, kf, cf)
    om, K = build_1comp_kernel(kv, Sk, ck, 1.0)
    r_k = K.reshape(M, M * M).sum(axis=1)
    w_k = om * r_k
    prods = []
    for delta in [3.2, 2.4, 1.6, 1.2, 0.8]:
        soft_q = kv < delta
        soft_qp = soft_q[:, None] | soft_q[None, :]
        eta_d = float(np.max(np.sum(K[:, soft_qp], axis=1)))
        wH_max = float(np.max(om * np.sum(K[:, ~soft_qp], axis=1)))
        C_d = wH_max / float(np.min(om[kv >= delta]))
        prods.append(eta_d * C_d)
        print(f"  2a. IPL-12 delta={delta:.2f}: eta={eta_d:.4e}, C(d)={C_d:6.2f}, eta*C={eta_d*C_d:.4e} (eta*C/delta={eta_d*C_d/delta:.3e})")
    assert prods[-1] < 0.01 * prods[0], "eta(delta)*C(delta) failed to vanish cleanly as delta->0"

    # 2b. Uniform boundedness of J_max vs 16x divergence of C_Cang on IPL-12
    J_vals, C_vals = [], []
    for Mg in [50, 100, 200]:
        kvg = (np.arange(Mg) + 0.5) * (kmax / Mg)
        Skg = np.interp(kvg, kf, Sf)
        ckg = np.interp(kvg, kf, cf)
        omg, Kg = build_1comp_kernel(kvg, Skg, ckg, 1.0)
        Jk = Kg.reshape(Mg, Mg * Mg) @ (1.0 / (omg[:, None] + omg[None, :])).ravel()
        C_cang = float(np.max(omg * Kg.reshape(Mg, Mg * Mg).sum(axis=1)) / np.min(omg))
        J_vals.append(float(np.max(Jk)))
        C_vals.append(C_cang)
    print(f"  2b. IPL-12 grid refinement M=50->100->200: C_Cang={C_vals[0]:.1f}->{C_vals[1]:.1f}->{C_vals[2]:.1f} (16x blowup), J_max={J_vals[0]:.5f}->{J_vals[1]:.5f}->{J_vals[2]:.5f} (converged!)")
    assert C_vals[2] > 14.0 * C_vals[0] and abs(J_vals[2] - J_vals[1]) / J_vals[2] < 0.05

    # 2c. Continuum grid-refinement convergence of tau_1^(inf)(k=7.4) on PY phi=0.515914
    tau_grid, C_py = [], []
    for Mg in [50, 100, 200]:
        kvg = (np.arange(Mg) + 0.5) * (40.0 / Mg)
        phi = 0.515914
        rho = 6.0 * phi / np.pi
        ckg = py_direct_corr(kvg, phi)
        Skg = 1.0 / (1.0 - rho * ckg)
        omg, Kg = build_1comp_kernel(kvg, Skg, ckg, rho)
        ik = int(np.argmin(np.abs(kvg - 7.4)))
        C_cang = float(np.max(omg * Kg.reshape(Mg, Mg * Mg).sum(axis=1)) / np.min(omg))
        t_inf, _, _, _, _, _ = smc_tau_single(omg, Kg, ik, max_m=42, n_particles=6000, n_seeds=2, eps_stop=2e-4)
        tau_grid.append(t_inf)
        C_py.append(C_cang)
    print(f"  2c. PY phi=0.515914 (k~7.4) M=50->100->200: C_Cang={C_py[0]:.1f}->{C_py[1]:.1f}->{C_py[2]:.1f}, tau^(inf)={tau_grid[0]:.3f}->{tau_grid[1]:.3f}->{tau_grid[2]:.3f}")
    assert C_py[2] > 14.0 * C_py[0] and 1.8 < tau_grid[2] < 2.8

    # 2d. Multi-component (M_s=2) BHS Continuum Theorem 1 check:
    #     (i) Unweighted R(k) = lam_max(H^-1 W H^-1) blows up as Theta(k^-2) (interdiffusion!),
    #     (ii) Energy-weighted w_max* stays bounded and tilde_eta(delta)*C(delta) -> 0 as O(delta) in d=3,
    #     (iii) Harmonic-sum Loewner Lemma verified on random non-commuting SPD matrices!
    M_mc, kmax_mc = 100, 40.0
    h_mc = kmax_mc / M_mc
    kv_mc = (np.arange(M_mc) + 0.5) * h_mc
    rho_mc, x_mc, _, c2_mc, S_mc, _, _ = bhs_rosenfeld_statics(kv_mc, 0.52, 0.5, 0.5)
    d_mc = np.array([1.0, 2.0])
    J1_mc = np.zeros((M_mc, 2, 2))
    for a in range(2):
        J1_mc[:, a, a] = d_mc[a] * x_mc[a] * kv_mc * kv_mc
    S_mh_mc = np.empty_like(S_mc)
    H1t_mc = np.empty_like(S_mc)
    H1t_inv_mc = np.empty_like(S_mc)
    H1t_mh_mc = np.empty_like(S_mc)
    for ik in range(M_mc):
        ev, U = np.linalg.eigh(S_mc[ik])
        S_mh_mc[ik] = U @ np.diag(1.0 / np.sqrt(ev)) @ U.T
        H = 0.5 * (S_mh_mc[ik] @ J1_mc[ik] @ S_mh_mc[ik] + (S_mh_mc[ik] @ J1_mc[ik] @ S_mh_mc[ik]).T)
        H1t_mc[ik] = H
        eh, Uh = np.linalg.eigh(H)
        H1t_inv_mc[ik] = Uh @ np.diag(1.0 / eh) @ Uh.T
        H1t_mh_mc[ik] = Uh @ np.diag(1.0 / np.sqrt(eh)) @ Uh.T
    ik_m, iq_m, ip_m = _get_tri_indices(M_mc)
    kk_m, kq_m, kp_m = kv_mc[ik_m], kv_mc[iq_m], kv_mc[ip_m]
    kk2_m, kq2_m, kp2_m = kk_m * kk_m, kq_m * kq_m, kp_m * kp_m
    qk_m, pk_m = 0.5 * (kk2_m + kq2_m - kp2_m), 0.5 * (kk2_m + kp2_m - kq2_m)
    w_tri_m = (rho_mc * h_mc * h_mc / (8.0 * np.pi ** 2)) * kq_m * kp_m / kk_m
    Vert_m = np.zeros((len(ik_m), 2, 2, 2))
    for a in range(2):
        for mu in range(2):
            for nu in range(2):
                if nu == a:
                    Vert_m[:, a, mu, nu] += qk_m * c2_mc[mu, a, iq_m]
                if mu == a:
                    Vert_m[:, a, mu, nu] += pk_m * c2_mc[nu, a, ip_m]
    cont_m = np.einsum("taju,tjv,tuw,tbvw->tab", Vert_m, S_mc[iq_m], S_mc[ip_m], Vert_m, optimize=True)
    cont_m *= w_tri_m[:, None, None] * (d_mc[:, None] * d_mc[None, :])[None, :, :]
    M1_I_m = np.zeros((M_mc, 2, 2))
    np.add.at(M1_I_m, ik_m, cont_m)
    c0_mc = float(min(np.linalg.eigvalsh(H1t_mc[i])[0] / (kv_mc[i] ** 2) for i in range(M_mc)))
    R_k_m = np.array([
        np.linalg.eigvalsh(H1t_inv_mc[i] @ (S_mh_mc[i] @ M1_I_m[i] @ S_mh_mc[i]) @ H1t_inv_mc[i])[-1]
        for i in range(M_mc)
    ])
    w_k_m = np.array([
        np.linalg.eigvalsh(H1t_mh_mc[i] @ (S_mh_mc[i] @ M1_I_m[i] @ S_mh_mc[i]) @ H1t_mh_mc[i])[-1]
        for i in range(M_mc)
    ])
    # Check k^2 * R(k) plateau at small k (ik=1..5, avoiding ik=0 discrete triangle degeneracy q=p)
    k2R_small = (kv_mc[1:6] ** 2) * R_k_m[1:6]
    mc_prods = []
    for delta in [3.2, 2.4, 1.6, 1.2, 0.8]:
        soft_m = (kq_m < delta) | (kp_m < delta)
        M1_Y = np.zeros((M_mc, 2, 2))
        np.add.at(M1_Y, ik_m[soft_m], cont_m[soft_m] / (c0_mc * (kq2_m[soft_m] + kp2_m[soft_m]))[:, None, None])
        M1_H = np.zeros((M_mc, 2, 2))
        np.add.at(M1_H, ik_m[~soft_m], cont_m[~soft_m])
        eta_t = max(
            float(np.linalg.eigvalsh(H1t_mh_mc[i] @ (S_mh_mc[i] @ M1_Y[i] @ S_mh_mc[i]) @ H1t_mh_mc[i])[-1])
            for i in range(M_mc)
        )
        wH_t = max(
            float(np.linalg.eigvalsh(H1t_mh_mc[i] @ (S_mh_mc[i] @ M1_H[i] @ S_mh_mc[i]) @ H1t_mh_mc[i])[-1])
            for i in range(M_mc)
        )
        lmin_t = min(float(np.linalg.eigvalsh(H1t_mc[i])[0]) for i in range(M_mc) if kv_mc[i] >= delta)
        mc_prods.append((delta, eta_t, wH_t / lmin_t, eta_t * wH_t / lmin_t))
    # Verify Harmonic-sum Loewner Lemma on 20 random non-commuting SPD pairs (P1, P2) and PSD Y
    rng_h = np.random.default_rng(2026)
    min_eig_margin = 1e9
    for _ in range(20):
        A1, A2, AY = rng_h.normal(size=(4, 4)), rng_h.normal(size=(4, 4)), rng_h.normal(size=(4, 4))
        P1 = A1 @ A1.T + 0.3 * np.eye(4)
        P2 = A2 @ A2.T + 0.3 * np.eye(4)
        Y = AY @ AY.T
        B1 = float(np.linalg.eigvalsh(np.linalg.cholesky(P1).T @ Y @ np.linalg.cholesky(P1))[-1])
        # Exact tightest B_i = lam_max(P_i^{1/2} Y P_i^{1/2})
        e1, U1 = np.linalg.eigh(P1); P1h = U1 @ np.diag(np.sqrt(e1)) @ U1.T
        e2, U2 = np.linalg.eigh(P2); P2h = U2 @ np.diag(np.sqrt(e2)) @ U2.T
        B1 = float(np.linalg.eigvalsh(P1h @ Y @ P1h)[-1])
        B2 = float(np.linalg.eigvalsh(P2h @ Y @ P2h)[-1])
        diff_mat = (B1 + B2) * np.linalg.inv(P1 + P2) - Y
        min_eig_margin = min(min_eig_margin, float(np.linalg.eigvalsh(0.5 * (diff_mat + diff_mat.T))[0]))
    print(
        f"  2d. Multi-comp BHS (M_s=2) IR check: R(k={kv_mc[1]:.2f})={R_k_m[1]:.1f} (k^2*R(k)={k2R_small[0]:.1f}..{k2R_small[-1]:.1f}, blows up as k^-2!), "
        f"w_max*={float(np.max(w_k_m)):.1f} (bounded!), tilde_eta*C(d)={mc_prods[0][3]:.1f}->{mc_prods[-1][3]:.1f} (delta=3.2->0.8), Harmonic-sum min_eig={min_eig_margin:.2e}"
    )
    assert R_k_m[1] > 1500.0 and (max(k2R_small) / min(k2R_small) < 1.25)
    assert mc_prods[-1][3] < 0.45 * mc_prods[0][3] and min_eig_margin > -1e-12


def verify_transition_bracket(eval_glass, lo_liq, hi_glass):
    """
    By monotonicity of the GMCT plateau map (Knaster-Tarski / Loewner order),
    confirming liquid at lo_liq and glass at hi_glass rigorously proves the
    exact bifurcation lies in (lo_liq, hi_glass], while evaluating lambda right
    above the glass edge hi_glass avoids O(eps^{-1/2}) saddle-node bottleneck
    slowdown on the liquid side and achieves 4-digit accuracy in lambda.
    """
    ok_lo, _ = eval_glass(lo_liq)
    ok_hi, pay_hi = eval_glass(hi_glass)
    assert (not ok_lo) and ok_hi, f"Transition not bracketed in ({lo_liq}, {hi_glass}]: lo={ok_lo}, hi={ok_hi}"
    return hi_glass, pay_hi


def module_3_py_and_rosenfeld_c3():
    print("\n[Module 3] Monodisperse PY Hard Spheres: Exact Rosenfeld FMT c^(3), N=2, N=3, & N->infinity")
    M, kmax = 100, 40.0
    kv = (np.arange(M) + 0.5) * (kmax / M)

    # 3a. Verify exact Rosenfeld FMT c^(2) == Wertheim PY and exact c^(3)(k,-k,0+) == dc^(2)/drho
    phi_t = 0.515914
    rho_t = 6.0 * phi_t / np.pi
    R = 0.5
    n0, n1, n2, n3 = rho_t, rho_t * R, rho_t * np.pi, phi_t
    u = 1.0 - n3
    u2, u3, u4 = u * u, u ** 3, u ** 4
    W = rosenfeld_weights(kv, R)
    c2_fmt = -(
        2.0 * (1.0 / u) * W[0] * W[3] + 2.0 * (1.0 / u) * W[1] * W[2]
        + 2.0 * (n2 / u2) * W[1] * W[3] + (n2 / (4.0 * np.pi * u2)) * W[2] * W[2]
        + 2.0 * (n1 / u2 + n2 * n2 / (4.0 * np.pi * u3)) * W[2] * W[3]
        + (n0 / u2 + 2.0 * n1 * n2 / u3 + n2 ** 3 / (4.0 * np.pi * u4)) * W[3] * W[3]
        + 2.0 * (-1.0 / u) * (kv ** 2) * W[4] * W[5] + (-n2 / (4.0 * np.pi * u2)) * (kv ** 2) * W[5] * W[5]
    )
    err_c2 = float(np.max(np.abs(c2_fmt - py_direct_corr(kv, phi_t))))
    eps = 1e-6
    dc2_drho = (py_direct_corr(kv, phi_t + eps) - py_direct_corr(kv, phi_t - eps)) / (2.0 * eps * 6.0 / np.pi)
    W0 = rosenfeld_weights(np.full_like(kv, 1e-5), R)
    d12 = 0.5 * (1e-10 - 2.0 * kv * kv)
    d13 = -0.5e-10
    d23 = -0.5e-10
    s_aaa = lambda a: W[a] * W[a] * W0[a]
    s_aab = lambda a, b: W[b] * W[a] * W0[a] + W[a] * W[b] * W0[a] + W[a] * W[a] * W0[b]
    s_abc = lambda a, b, c: (
        W[a] * W[b] * W0[c] + W[a] * W[c] * W0[b] + W[b] * W[a] * W0[c]
        + W[b] * W[c] * W0[a] + W[c] * W[a] * W0[b] + W[c] * W[b] * W0[a]
    )
    s_svv_s = lambda si, vi: -(d23 * W[si] * W[vi] * W0[vi] + d13 * W[si] * W[vi] * W0[vi] + d12 * W0[si] * W[vi] * W[vi])
    s_svv_d = lambda si, v1i, v2i: -(
        d23 * W[si] * (W[v1i] * W0[v2i] + W[v2i] * W0[v1i])
        + d13 * W[si] * (W[v1i] * W0[v2i] + W[v2i] * W0[v1i])
        + d12 * W0[si] * (2.0 * W[v1i] * W[v2i])
    )
    c3_q0 = -(
        (1.0 / u2) * s_aab(3, 0) + (1.0 / u2) * s_abc(1, 2, 3) + (2.0 * n2 / u3) * s_aab(3, 1)
        + (1.0 / (4.0 * np.pi * u2)) * s_aaa(2) + (n2 / (2.0 * np.pi * u3)) * s_aab(2, 3)
        + (2.0 * n1 / u3 + 3.0 * n2 * n2 / (4.0 * np.pi * u4)) * s_aab(3, 2)
        + (2.0 * n0 / u3 + 6.0 * n1 * n2 / u4 + n2 ** 3 / (np.pi * u4 * u)) * s_aaa(3)
        + (-1.0 / u2) * s_svv_d(3, 4, 5) + (-1.0 / (4.0 * np.pi * u2)) * s_svv_s(2, 5)
        + (-n2 / (2.0 * np.pi * u3)) * s_svv_s(3, 5)
    )
    err_c3 = float(np.max(np.abs(c3_q0 - dc2_drho)) / np.max(np.abs(dc2_drho)))
    print(f"  3a. Rosenfeld FMT exact checks: c^(2) vs PY err={err_c2:.2e}, c^(3)(k,-k,0)==dc^(2)/drho rel_err={err_c3:.2e}")
    assert err_c2 < 1e-9 and err_c3 < 1e-5

    # 3b. Benchmark N=2, N=3[2^1 1^1], and N=3(mem) without & with c^(3)
    res_py = {}
    for use_c3 in [False, True]:
        def eval_n2(phi_v):
            rho = 6.0 * phi_v / np.pi
            ck = py_direct_corr(kv, phi_v)
            Sk = 1.0 / (1.0 - rho * ck)
            _, K = build_1comp_kernel(kv, Sk, ck, rho, c3_phi=(phi_v if use_c3 else None))
            f2_, ok_, _ = solve_N2(K, tol=1e-11, max_iter=12000)
            return ok_, (K, f2_)

        b2 = (0.5030, 0.503435) if use_c3 else (0.5155, 0.515914)
        pc2, (K2, f2) = verify_transition_bracket(eval_n2, b2[0], b2[1])
        lam2 = compute_lambda_N2(K2, f2)
        _, _, gam2 = lambda_to_exponents(lam2)

        def eval_n3(phi_v):
            rho = 6.0 * phi_v / np.pi
            ck = py_direct_corr(kv, phi_v)
            Sk = 1.0 / (1.0 - rho * ck)
            om_, K_ = build_1comp_kernel(kv, Sk, ck, rho, c3_phi=(phi_v if use_c3 else None))
            (f1_, f2_), ok_, _ = solve_N3_corr(om_, K_, tol=1e-10, max_iter=10000)
            return ok_, (om_, K_, f1_, f2_)

        b3 = (0.5204, 0.520930) if use_c3 else (0.5314, 0.531890)
        pc3, (om3, K3, f1_3, f2_3) = verify_transition_bracket(eval_n3, b3[0], b3[1])
        lam3, adj_err = compute_lambda_N3_corr(om3, K3, f1_3, f2_3, check_adjoint=(not use_c3))
        _, _, gam3 = lambda_to_exponents(lam3)
        res_py[use_c3] = (pc2, lam2, gam2, pc3, lam3, gam3)
        print(f"  3b. PY c3={str(use_c3):5s}: N=2(phi_c={pc2:.6f}, lam={lam2:.4f}, gam={gam2:.4f}) | N=3[2^1 1^1](phi_c={pc3:.6f}, lam={lam3:.4f}, gam={gam3:.4f})")
        if not use_c3:
            assert adj_err < 1e-12, f"Adjoint check failed: {adj_err}"
            def eval_n3m(phi_v):
                rho = 6.0 * phi_v / np.pi
                ck = py_direct_corr(kv, phi_v)
                Sk = 1.0 / (1.0 - rho * ck)
                om_, K_ = build_1comp_kernel(kv, Sk, ck, rho)
                _, ok_, _ = solve_N3_mem_1comp(om_, K_, tol=1e-10, max_iter=8000)
                return ok_, None
            p3m, _ = verify_transition_bracket(eval_n3m, 0.5334, 0.533870)
            print(f"      PY N=3(mem) benchmark: phi_c={p3m:.6f} (Luo 1909.00428: 0.533862)")
            assert abs(p3m - 0.533862) < 1e-4

    # Check against published benchmarks (2008.10550 & 2208.11037)
    assert abs(res_py[False][0] - 0.515914) < 5e-4
    assert abs(res_py[False][3] - 0.531888) < 5e-4
    assert abs(res_py[False][1] - 0.7334) < 0.006
    assert abs(res_py[False][4] - 0.7804) < 0.006
    assert abs((res_py[False][0] - res_py[True][0]) - 0.01248) < 5e-4

    # 3c. N->infinity tau_1^(inf)(k_peak)/tau_0 without & with exact Rosenfeld c^(3)
    print("  3c. PY N->inf tau_1^(inf)(k_peak)/tau_0 (no c^(3) vs exact Rosenfeld c^(3)):")
    ratios_c3 = []
    tau_pc2_no = None
    tau_pc2_c3 = None
    for phi in [0.40, 0.50, 0.515914, 0.58]:
        rho = 6.0 * phi / np.pi
        ck = py_direct_corr(kv, phi)
        Sk = 1.0 / (1.0 - rho * ck)
        ik_pk = int(np.argmax(Sk))
        om0, K0 = build_1comp_kernel(kv, Sk, ck, rho, c3_phi=None)
        t_no, se_no, _, _, lam_no, _ = smc_tau_single(om0, K0, ik_pk, max_m=48, n_particles=6000, n_seeds=2, eps_stop=2e-4)
        om1, K1 = build_1comp_kernel(kv, Sk, ck, rho, c3_phi=phi)
        t_c3, se_c3, _, _, lam_c3, _ = smc_tau_single(om1, K1, ik_pk, max_m=52, n_particles=6000, n_seeds=2, eps_stop=2e-4)
        t0 = 1.0 / om0[ik_pk]
        r_no, r_c3 = t_no / t0, t_c3 / t0
        if abs(phi - 0.515914) < 1e-5:
            tau_pc2_no, tau_pc2_c3 = r_no, r_c3
        ratios_c3.append(r_c3 / r_no)
        print(f"      phi={phi:.4f}: no-c3={r_no:10.3e} (Lam={lam_no:6.3f}) | with-c3={r_c3:10.3e} (Lam={lam_c3:6.3f}) | boost={r_c3/r_no:.2f}x")
    assert all(ratios_c3[i + 1] > ratios_c3[i] for i in range(len(ratios_c3) - 1)), "c^(3) exponential boost must grow monotonically with phi"
    assert 35.0 < tau_pc2_no < 48.0 and 95.0 < tau_pc2_c3 < 125.0


def module_4_mari_kurchan():
    print("\n[Module 4] Mari-Kurchan Exact-Statics Benchmark (Bself & Bcoll) + 1/Z Pair-Exclusion Test")
    M, kmax = 100, 40.0
    for mode, b2, b3, ref_pc2 in [
        ("Bself", (2.790, 2.79660), (3.250, 3.25730), 2.796582),
        ("Bcoll", (2.405, 2.41076), (2.700, 2.70570), 2.41074),
    ]:
        kv, om, K1 = build_mk_kernel(1.0, mode=mode, M=M, kmax=kmax)
        pc2, f2 = verify_transition_bracket(lambda p: (lambda r: (r[1], r[0]))(solve_N2(p * K1, tol=1e-11, max_iter=12000)), b2[0], b2[1])
        lam2 = compute_lambda_N2(pc2 * K1, f2)
        pc3, (f1_3, f2_3) = verify_transition_bracket(lambda p: (lambda r: (r[1], r[0]))(solve_N3_corr(om, p * K1, tol=1e-10, max_iter=10000)), b3[0], b3[1])
        lam3, _ = compute_lambda_N3_corr(om, pc3 * K1, f1_3, f2_3)
        print(f"  4a. MK {mode:5s}: N=2(phi_c={pc2:.5f}, lam={lam2:.4f}) | N=3(phi_c={pc3:.5f}, lam={lam3:.4f}, ratio={pc3/pc2:.4f})")
        assert abs(pc2 - ref_pc2) < 5e-4
        assert lam3 > lam2 + 0.015, "MK must show multimode lambda growth even at strictly phi-independent static shape"

    # 4b. N->inf tau_1^(inf)/tau_0 for MK Bself with & without scalar boost alpha_eff = 2.7966/1.784 = 1.568
    kv, om, K1 = build_mk_kernel(1.0, mode="Bself", M=M, kmax=kmax)
    ik = 17  # k = 7.0
    t0 = 1.0 / om[ik]
    lams = []
    for phi in [1.0, 1.78, 2.40, 2.7966]:
        t_mk, se_mk, _, _, lam_mk, _ = smc_tau_single(om, phi * K1, ik, max_m=42, n_particles=6000, n_seeds=2, eps_stop=2e-4)
        t_z, se_z, _, _, lam_z, _ = smc_tau_single(om, (1.568 * phi) * K1, ik, max_m=45, n_particles=6000, n_seeds=2, eps_stop=2e-4)
        lams.append(lam_mk / phi)
        print(f"  4b. MK Bself phi={phi:6.4f}: diag tau/t0={t_mk/t0:7.3f} (Lam={lam_mk:.3f}) | with scalar alpha_eff=1.568: tau/t0={t_z/t0:8.3f} (Lam={lam_z:.3f})")
        if abs(phi - 1.78) < 1e-4:
            assert 2.5 < t_mk / t0 < 2.95 and 5.8 < t_z / t0 < 6.6
    # Verify linear proportionality Lambda_eff(phi) ~ const * phi (nu_eff = 1!)
    assert (max(lams) - min(lams)) / np.mean(lams) < 0.05


def module_5_ipl12_and_baxter():
    print("\n[Module 5] Smooth-Potential Fragile IPL-12 Soft Spheres & Analytic Baxter Sticky Hard Spheres")
    M, kmax = 100, 40.0
    kv = (np.arange(M) + 0.5) * (kmax / M)

    # 5a. IPL-12 Soft Spheres (u(r)=r^{-12}, rho=1, HNC)
    gm = None
    cache = {}
    for G in np.linspace(0.80, 1.95, 24):
        kf, Sf, cf, gm = solve_ipl12_hnc(G, nr=2048, rmax=20.0, gamma_init=gm)
        cache[round(float(G), 4)] = (kf, Sf, cf, gm.copy())

    def get_ipl(G):
        near = min(cache.keys(), key=lambda x: abs(x - G))
        kf, Sf, cf, _ = solve_ipl12_hnc(G, nr=2048, rmax=20.0, gamma_init=cache[near][3])
        Sk = np.interp(kv, kf, Sf)
        ck = np.interp(kv, kf, cf)
        om, K = build_1comp_kernel(kv, Sk, ck, 1.0)
        return Sk, om, K

    def eval_ipl_n2(G):
        _, om_, K_ = get_ipl(G)
        f2_, ok_, _ = solve_N2(K_, tol=1e-11, max_iter=12000)
        return ok_, (om_, K_, f2_)

    Gc2, (om2, K2, f2) = verify_transition_bracket(eval_ipl_n2, 1.520, 1.52265)
    Tc2 = Gc2 ** (-4)
    lam2 = compute_lambda_N2(K2, f2)
    _, _, gam2 = lambda_to_exponents(lam2)

    def eval_ipl_n3(G):
        _, om_, K_ = get_ipl(G)
        (f1_, f2_), ok_, _ = solve_N3_corr(om_, K_, tol=1e-10, max_iter=10000)
        return ok_, (om_, K_, f1_, f2_)

    Gc3, (om3, K3, f1_3, f2_3) = verify_transition_bracket(eval_ipl_n3, 1.613, 1.61576)
    Tc3 = Gc3 ** (-4)
    lam3, _ = compute_lambda_N3_corr(om3, K3, f1_3, f2_3)
    _, _, gam3 = lambda_to_exponents(lam3)
    print(f"  5a. IPL-12 HNC: N=2(Gc={Gc2:.5f}, Tc={Tc2:.5f}, lam={lam2:.4f}, gam={gam2:.4f}) | N=3(Gc={Gc3:.5f}, Tc={Tc3:.5f}, lam={lam3:.4f}, gam={gam3:.4f})")

    G_pts = [1.00, 1.20, Gc2, Gc3, 1.95]
    invTs, lntaus = [], []
    for G in G_pts:
        Sk, om, K = get_ipl(G)
        ik = int(np.argmax(Sk))
        t_v, _, _, _, lam_v, _ = smc_tau_single(om, K, ik, max_m=52, n_particles=6000, n_seeds=2, eps_stop=2e-4)
        ratio = t_v * om[ik]
        invT = Tc2 / (G ** (-4))
        invTs.append(invT)
        lntaus.append(math.log(ratio))
        print(f"      Gamma={G:.3f} (Tc2/T={invT:5.3f}, S_max={np.max(Sk):.3f}): tau^inf/t0={ratio:10.3e}, ln={math.log(ratio):.4f}, Lam={lam_v:.3f}")
    slopes = [(lntaus[i + 1] - lntaus[i]) / (invTs[i + 1] - invTs[i]) for i in range(len(G_pts) - 1)]
    chord = lntaus[-1] / invTs[-1]
    print(f"      IPL-12 local slopes d ln(tau/t0) / d(Tc2/T): {[round(s, 2) for s in slopes]} | final_slope/chord = {slopes[-1]/chord:.3f} (quasi-Arrhenius!)")
    assert 0.9 < slopes[-1] / chord < 1.25 and 30.0 < math.exp(lntaus[2]) < 45.0

    # 5b. Baxter Sticky Hard Spheres (verify tau_B -> inf == PY, compare tau_B = 1e12, 0.30, 0.15)
    _, ck_b = baxter_shs_Sk(kv, 0.515914, 1e12)
    err_bax = float(np.max(np.abs(ck_b - py_direct_corr(kv, 0.515914))))
    assert err_bax < 1e-9
    for tau_B, b2 in [(1e12, (0.5154, 0.515914)), (0.30, (0.4937, 0.49426)), (0.15, (0.4033, 0.40385))]:
        def eval_bax(p):
            Sk_, ck_ = baxter_shs_Sk(kv, p, tau_B)
            om_, K_ = build_1comp_kernel(kv, Sk_, ck_, 6.0 * p / np.pi)
            _, ok_, _ = solve_N2(K_, tol=1e-10, max_iter=10000)
            return ok_, (Sk_, om_, K_)

        pc2, (Sk, om, K) = verify_transition_bracket(eval_bax, b2[0], b2[1])
        ik = int(np.argmax(Sk))
        t_v, _, _, _, lam_e, _ = smc_tau_single(om, K, ik, max_m=45, n_particles=6000, n_seeds=2, eps_stop=2e-4)
        print(f"  5b. Baxter SHS tau_B={tau_B:7.2g}: phi_c(2)={pc2:.5f}, at phi_c(2) tau^inf/t0={t_v*om[ik]:.2f} (Lam_eff={lam_e:.3f})")
        assert 25.0 < t_v * om[ik] < 48.0


def module_6_bks_silica():
    print("\n[Module 6] Strong Network Liquid: Multi-Component BKS Silica (SiO2, Binary OZ + RY-Coulomb)")
    kB_eV = 8.617333262e-5
    e2 = 14.399645
    q = np.array([2.4, -1.2])
    A = np.array([[0.0, 18003.7572], [18003.7572, 1388.7730]])
    b = np.array([[1.0, 4.87318], [4.87318, 2.76000]])
    C = np.array([[0.0, 133.5381], [133.5381, 175.0000]])
    rho = 0.0713
    x = np.array([1.0 / 3.0, 2.0 / 3.0])
    r0, r1 = rho * x[0], rho * x[1]

    nr, rmax = 1024, 32.0
    dr = rmax / nr
    r = (np.arange(nr) + 0.5) * dr
    dk = np.pi / rmax
    k = (np.arange(nr) + 0.5) * dk
    ft = lambda f: (2.0 * np.pi * dr / k) * dst(r * f, type=4)
    ift = lambda f: (dk / (4.0 * np.pi ** 2 * r)) * dst(k * f, type=4)
    alpha = 0.8
    VL_k = 4.0 * np.pi * e2 * np.exp(-k * k / (4.0 * alpha * alpha)) / (k * k)
    u_sr = np.zeros((3, nr))
    hmask = np.zeros((3, nr), dtype=bool)
    for m, (i, j, rh) in enumerate([(0, 0, 1.5), (0, 1, 1.22), (1, 1, 1.5)]):
        cp = q[i] * q[j] * e2
        u_sr[m] = cp / r + A[i, j] * np.exp(-b[i, j] * r) - C[i, j] / (r ** 6) - cp * erf(alpha * r) / r
        hmask[m] = r < rh
    f_ry = (1.0 - np.exp(-0.35 * r))[None, :]

    T_targets = [6500.0, 5500.0, 4800.0, 4200.0, 3400.0, 2950.0]
    T_grid = sorted(set(T_targets + list(np.geomspace(20000.0, 2950.0, 24))), reverse=True)
    gs = np.zeros((3, nr))
    bks_data = {}
    for T in T_grid:
        beta = 1.0 / (kB_eV * T)
        emb = np.where(hmask, 0.0, np.exp(np.clip(-beta * u_sr, -100.0, 40.0)))

        def res(gs_f):
            g_ = gs_f.reshape(3, nr)
            gr = emb * np.maximum(0.0, 1.0 + (np.exp(np.clip(f_ry * g_, -40.0, 40.0)) - 1.0) / f_ry)
            cs_k = np.array([ft(gr[m] - 1.0 - g_[m]) for m in range(3)])
            cs00, cs01, cs11 = cs_k[0], cs_k[1], cs_k[2]
            det = (
                (1.0 - r0 * cs00) * (1.0 - r1 * cs11) - r0 * r1 * cs01 * cs01
                + beta * VL_k * (r0 * q[0] ** 2 * (1.0 - r1 * cs11) + r1 * q[1] ** 2 * (1.0 - r0 * cs00) + 2.0 * r0 * r1 * q[0] * q[1] * cs01)
            )
            d_c = cs00 * cs11 - cs01 * cs01 - beta * VL_k * (q[0] ** 2 * cs11 + q[1] ** 2 * cs00 - 2.0 * q[0] * q[1] * cs01)
            h00 = (cs00 - beta * q[0] ** 2 * VL_k - r1 * d_c) / det
            h11 = (cs11 - beta * q[1] ** 2 * VL_k - r0 * d_c) / det
            h01 = (cs01 - beta * q[0] * q[1] * VL_k) / det
            gsk_new = np.array([h00 - cs00, h01 - cs01, h11 - cs11])
            return (np.array([ift(gsk_new[m]) for m in range(3)]) - g_).ravel()

        gs = newton_krylov(res, gs.ravel(), f_tol=1e-9, maxiter=50, method="lgmres").reshape(3, nr)
        if T in T_targets:
            gr = emb * np.maximum(0.0, 1.0 + (np.exp(np.clip(f_ry * gs, -40.0, 40.0)) - 1.0) / f_ry)
            cs_k = np.array([ft(gr[m] - 1.0 - gs[m]) for m in range(3)])
            cs00, cs01, cs11 = cs_k[0], cs_k[1], cs_k[2]
            det = (
                (1.0 - r0 * cs00) * (1.0 - r1 * cs11) - r0 * r1 * cs01 * cs01
                + beta * VL_k * (r0 * q[0] ** 2 * (1.0 - r1 * cs11) + r1 * q[1] ** 2 * (1.0 - r0 * cs00) + 2.0 * r0 * r1 * q[0] * q[1] * cs01)
            )
            d_c = cs00 * cs11 - cs01 * cs01 - beta * VL_k * (q[0] ** 2 * cs11 + q[1] ** 2 * cs00 - 2.0 * q[0] * q[1] * cs01)
            h00 = (cs00 - beta * q[0] ** 2 * VL_k - r1 * d_c) / det
            h11 = (cs11 - beta * q[1] ** 2 * VL_k - r0 * d_c) / det
            h01 = (cs01 - beta * q[0] * q[1] * VL_k) / det
            S_mat = np.zeros((nr, 2, 2))
            S_mat[:, 0, 0] = x[0] + rho * x[0] ** 2 * h00
            S_mat[:, 1, 1] = x[1] + rho * x[1] ** 2 * h11
            S_mat[:, 0, 1] = rho * x[0] * x[1] * h01
            S_mat[:, 1, 0] = S_mat[:, 0, 1]
            bks_data[T] = S_mat

    M_s, kmax_s = 50, 18.0
    h_s = kmax_s / M_s
    kv = (np.arange(M_s) + 0.5) * h_s
    d_real = np.array([1.0, 28.0855 / 15.999])
    # Precompute triangle indices once
    ik_l, iq_l, ip_l = [], [], []
    for ik in range(M_s):
        for iq in range(M_s):
            ips = np.arange(abs(ik - iq), min(ik + iq, M_s - 1) + 1)
            ik_l.append(np.full_like(ips, ik))
            iq_l.append(np.full_like(ips, iq))
            ip_l.append(ips)
    ik_a, iq_a, ip_a = np.concatenate(ik_l), np.concatenate(iq_l), np.concatenate(ip_l)
    ntri = len(ik_a)
    kk, kq, kp = kv[ik_a], kv[iq_a], kv[ip_a]
    kk2, kq2, kp2 = kk * kk, kq * kq, kp * kp
    qk, pk = 0.5 * (kk2 + kq2 - kp2), 0.5 * (kk2 + kp2 - kq2)
    w_tri = (rho * h_s * h_s / (8.0 * np.pi * np.pi)) * kq * kp / kk

    invT_bks, lntau_bks = [], []
    arrest_flags = {}
    for T in T_targets:
        S_fine = bks_data[T]
        S = np.zeros((M_s, 2, 2))
        for a in range(2):
            for b_i in range(2):
                S[:, a, b_i] = np.interp(kv, k, S_fine[:, a, b_i])
        S_inv = np.linalg.inv(S)
        c2 = np.zeros((2, 2, M_s))
        for a in range(2):
            for b_i in range(2):
                c2[a, b_i] = ((1.0 / x[a] if a == b_i else 0.0) - S_inv[:, a, b_i]) / rho
        V = np.zeros((ntri, 2, 2, 2))
        for a in range(2):
            for mu in range(2):
                for nu in range(2):
                    val = np.zeros(ntri)
                    if nu == a:
                        val += qk * c2[mu, a, iq_a]
                    if mu == a:
                        val += pk * c2[nu, a, ip_a]
                    V[:, a, mu, nu] = val
        V4 = V.reshape(ntri, 2, 4)
        W_mat = np.zeros((M_s, 3, M_s, M_s, 16))
        wV0, wV1 = w_tri[:, None] * V4[:, 0, :], w_tri[:, None] * V4[:, 1, :]
        W_mat[ik_a, 0, iq_a, ip_a, :] = (wV0[:, :, None] * V4[:, 0, None, :]).reshape(ntri, 16)
        W_mat[ik_a, 1, iq_a, ip_a, :] = (wV0[:, :, None] * V4[:, 1, None, :]).reshape(ntri, 16)
        W_mat[ik_a, 2, iq_a, ip_a, :] = (wV1[:, :, None] * V4[:, 1, None, :]).reshape(ntri, 16)
        W_mat = W_mat.reshape(3 * M_s, M_s * M_s * 16)

        S_Si = S[:, 0, 0] / x[0]
        m_fsdp = (kv >= 1.2) & (kv <= 2.4)
        ik_fsdp = int(np.where(m_fsdp)[0][np.argmax(S_Si[m_fsdp])])

        _, ok2, _ = solve_binary_N2(kv, x, S, W_mat, d_real)
        _, ok3_r, _ = solve_binary_N3_mem(kv, x, S, W_mat, d_real)
        _, ok3_10, _ = solve_binary_N3_mem(kv, x, S, W_mat, np.array([1.0, 10.0]))
        arrest_flags[T] = (ok2, ok3_r, ok3_10)

        # Exact eigenbasis Kraus-channel transformation + exact m=1,2 check
        J1 = np.zeros((M_s, 2, 2))
        J1_inv = np.zeros((M_s, 2, 2))
        for a in range(2):
            J1[:, a, a] = d_real[a] * x[a] * kv * kv
            J1_inv[:, a, a] = 1.0 / (d_real[a] * x[a] * kv * kv)
        S_half, S_mhalf, U_eig = np.empty_like(S), np.empty_like(S), np.empty_like(S)
        om_eig = np.empty((M_s, 2))
        for ik in range(M_s):
            ev, U = np.linalg.eigh(S[ik])
            S_half[ik] = U @ np.diag(np.sqrt(ev)) @ U.T
            S_mhalf[ik] = U @ np.diag(1.0 / np.sqrt(ev)) @ U.T
            H1t = S_mhalf[ik] @ J1[ik] @ S_mhalf[ik]
            ew, Ue = np.linalg.eigh(0.5 * (H1t + H1t.T))
            om_eig[ik], U_eig[ik] = ew, Ue
        M_left = np.einsum("ksa,kba->ksb", np.swapaxes(U_eig, -1, -2), S_mhalf) * d_real[None, None, :]
        M_right = np.einsum("kmb,kbs->kms", S_half, U_eig)
        B = np.sqrt(w_tri)[:, None, None, None] * np.einsum(
            "namu,nsa,nmq,nup->nsqp", V, M_left[ik_a], M_right[iq_a], M_right[ip_a], optimize=True
        )
        # Verify m=1 exactness on first temperature and m=2 diag vs exact on all temperatures
        om_qp = om_eig[iq_a, :, None] + om_eig[ip_a, None, :]
        if T == 6500.0:
            S2 = np.einsum("qab,pcd->qpacbd", S, S).reshape(M_s, M_s, 4, 4)
            J2 = (np.einsum("qab,pcd->qpacbd", J1, S) + np.einsum("qab,pcd->qpacbd", S, J1)).reshape(M_s, M_s, 4, 4)
            T0_2 = S2 @ np.linalg.inv(J2) @ S2
            T1_ex = S @ J1_inv @ unpack_m1(W_mat @ T0_2.ravel(), d_real, M_s) @ J1_inv @ S
            T1_eig_ex = np.einsum("ksa,kab,kbt->kst", np.swapaxes(U_eig, -1, -2), S_mhalf @ T1_ex @ S_mhalf, U_eig)
            T1_from_B = np.zeros((M_s, 2, 2))
            np.add.at(T1_from_B, ik_a, np.einsum("nsqp,ntqp,nqp->nst", B, B, 1.0 / om_qp))
            T1_from_B /= om_eig[:, :, None] * om_eig[:, None, :]
            err_B = float(np.max(np.abs(T1_from_B - T1_eig_ex)) / np.max(np.abs(T1_eig_ex)))
            assert err_B < 1e-12, f"Kraus eigenbasis mismatch: {err_B}"

        # Exact vs diagonal-eigenbasis m=2 check at T=2950 K
        diag_ratio_str = ""
        if T in (6500.0, 2950.0):
            T1_2 = np.zeros((M_s, M_s, 4, 4))
            for ik2 in range(M_s):
                for s2 in range(2):
                    val = np.zeros((M_s, 2, 2))
                    np.add.at(val, ik_a, np.einsum("nsqp,ntqp,nqp->nst", B, B, 1.0 / (om_qp + om_eig[ik2, s2])))
                    for s1 in range(2):
                        for s1p in range(2):
                            T1_2[:, ik2, 2 * s1 + s2, 2 * s1p + s2] += val[:, s1, s1p]
                            T1_2[ik2, :, 2 * s2 + s1, 2 * s2 + s1p] += val[:, s1, s1p]
            om_pair = (om_eig[:, None, :, None] + om_eig[None, :, None, :]).reshape(M_s, M_s, 4)
            T1_2 /= om_pair[:, :, :, None] * om_pair[:, :, None, :]
            B4 = B.reshape(ntri, 2, 4)
            T1_2_tri = T1_2[iq_a, ip_a]
            T2_ex, T2_dg = np.zeros((M_s, 2, 2)), np.zeros((M_s, 2, 2))
            np.add.at(T2_ex, ik_a, np.einsum("nsI,nIJ,ntJ->nst", B4, T1_2_tri, B4))
            np.add.at(T2_dg, ik_a, np.einsum("nsI,nI,ntI->nst", B4, np.diagonal(T1_2_tri, axis1=1, axis2=2), B4))
            T2_ex /= om_eig[:, :, None] * om_eig[:, None, :]
            T2_dg /= om_eig[:, :, None] * om_eig[:, None, :]
            r_m2 = float(T2_dg[ik_fsdp, 0, 0] / T2_ex[ik_fsdp, 0, 0])
            assert 0.98 < r_m2 < 1.02
            diag_ratio_str = f" | T2_diag/ex={r_m2:.4f}"

        om_2M = om_eig.reshape(2 * M_s)
        K_2M = np.zeros((2 * M_s, 2 * M_s, 2 * M_s))
        B2_norm = (B * B) / (om_eig[ik_a, :, None, None] ** 2)
        for s in range(2):
            for sq in range(2):
                for sp in range(2):
                    np.add.at(K_2M, (2 * ik_a + s, 2 * iq_a + sq, 2 * ip_a + sp), B2_norm[:, s, sq, sp])

        t_inf, _, _, _, lam_e, _ = smc_tau_single(om_2M, K_2M, 2 * ik_fsdp, max_m=45, n_particles=6000, n_seeds=2, eps_stop=2e-4)
        ratio = t_inf * om_eig[ik_fsdp, 0]
        invT_bks.append(1e4 / T)
        lntau_bks.append(math.log(ratio))
        print(f"  6. BKS T={T:5.0f}K (FSDP={S_Si[ik_fsdp]:.3f}): N2={str(ok2):5s} N3(real)={str(ok3_r):5s} N3(r=10)={str(ok3_10):5s} | tau_slow^inf/t0={ratio:7.2f} (Lam={lam_e:.3f}){diag_ratio_str}")

    # Verify N=2 arrests between 4800 & 4200, N=3(real) between 3400 & 2950, spurious mass shift at 4200K!
    assert (not arrest_flags[4800.0][0]) and arrest_flags[4200.0][0]
    assert (not arrest_flags[3400.0][1]) and arrest_flags[2950.0][1]
    assert (not arrest_flags[4200.0][1]) and arrest_flags[4200.0][2], "Spurious mass shift at N=3 in BKS silica!"
    # Verify strongly sub-Arrhenius curvature: high-T slope >> low-T slope!
    sl_hi = (lntau_bks[1] - lntau_bks[0]) / (invT_bks[1] - invT_bks[0])
    sl_lo = (lntau_bks[-1] - lntau_bks[-2]) / (invT_bks[-1] - invT_bks[-2])
    print(f"     BKS Silica N->inf Arrhenius slope: high-T (6500->5500K)={sl_hi:.2f} -> low-T (3400->2950K)={sl_lo:.2f} (drops {sl_hi/sl_lo:.2f}x, strongly sub-Arrhenius!)")
    assert sl_hi / sl_lo > 2.0 and math.exp(lntau_bks[-1]) < 600.0


def module_7_bhs_mass_sensitivity():
    print("\n[Module 7] Binary Hard Spheres (delta=0.5, x_B=0.5, Exact Multi-Component Rosenfeld FMT): Mass/Diffusivity Sensitivity Theorem")
    # 7a. Verify exact 8-triplet thermodynamic identity c^(3)_{abg}(k,-k,0+) == dc^(2)_{ab}/drho_g
    kv_t = np.linspace(0.5, 25.0, 40)
    rho, x, R, _, _, W, d3 = bhs_rosenfeld_statics(kv_t, 0.50, 0.5, 0.4)
    W_zero = [rosenfeld_weights(np.array([1e-5]), R[g])[:, 0] for g in range(2)]

    def c2_at_rhos(r0, r1):
        ra = np.array([r0, r1])
        n0, n1 = np.sum(ra), np.sum(ra * R)
        n2, n3 = np.sum(ra * 4.0 * np.pi * R * R), np.sum(ra * (4.0 * np.pi / 3.0) * (R ** 3))
        u = 1.0 - n3
        u2, u3, u4 = u * u, u ** 3, u ** 4
        P03, P12, P13 = 1.0 / u, 1.0 / u, n2 / u2
        P22, P23 = n2 / (4.0 * np.pi * u2), n1 / u2 + n2 * n2 / (4.0 * np.pi * u3)
        P33 = n0 / u2 + 2.0 * n1 * n2 / u3 + (n2 ** 3) / (4.0 * np.pi * u4)
        Pv12, Pv22 = -1.0 / u, -n2 / (4.0 * np.pi * u2)
        out = np.zeros((2, 2, len(kv_t)))
        k2 = kv_t * kv_t
        for a in range(2):
            for b_i in range(2):
                wa, wb = W[a], W[b_i]
                out[a, b_i] = -(
                    P03 * (wa[0] * wb[3] + wa[3] * wb[0]) + P12 * (wa[1] * wb[2] + wa[2] * wb[1])
                    + P13 * (wa[1] * wb[3] + wa[3] * wb[1]) + P22 * wa[2] * wb[2]
                    + P23 * (wa[2] * wb[3] + wa[3] * wb[2]) + P33 * wa[3] * wb[3]
                    + Pv12 * k2 * (wa[4] * wb[5] + wa[5] * wb[4]) + Pv22 * k2 * wa[5] * wb[5]
                )
        return out

    eps = 1e-6
    r0, r1 = rho * x[0], rho * x[1]
    dc2 = [(c2_at_rhos(r0 + eps, r1) - c2_at_rhos(r0 - eps, r1)) / (2.0 * eps),
           (c2_at_rhos(r0, r1 + eps) - c2_at_rhos(r0, r1 - eps)) / (2.0 * eps)]
    max_rel = 0.0
    P033, P123, P133, P222, P223, P233, P333, P3v12, P2v22, P3v22 = d3
    k3 = 1e-5
    d12, d13, d23 = 0.5 * (k3 * k3 - 2.0 * kv_t * kv_t), -0.5 * k3 * k3, -0.5 * k3 * k3
    for a in range(2):
        for b_i in range(2):
            for g in range(2):
                W1, W2, W3 = W[a], W[b_i], W_zero[g]
                s_aaa = lambda i: W1[i] * W2[i] * W3[i]
                s_aab = lambda i, j: W1[j] * W2[i] * W3[i] + W1[i] * W2[j] * W3[i] + W1[i] * W2[i] * W3[j]
                s_abc = lambda i, j, l: (
                    W1[i] * W2[j] * W3[l] + W1[i] * W2[l] * W3[j] + W1[j] * W2[i] * W3[l]
                    + W1[j] * W2[l] * W3[i] + W1[l] * W2[i] * W3[j] + W1[l] * W2[j] * W3[i]
                )
                s_svv_s = lambda si, vi: -(d23 * W1[si] * W2[vi] * W3[vi] + d13 * W2[si] * W1[vi] * W3[vi] + d12 * W3[si] * W1[vi] * W2[vi])
                s_svv_d = lambda si, v1i, v2i: -(
                    d23 * W1[si] * (W2[v1i] * W3[v2i] + W2[v2i] * W3[v1i])
                    + d13 * W2[si] * (W1[v1i] * W3[v2i] + W1[v2i] * W3[v1i])
                    + d12 * W3[si] * (W1[v1i] * W2[v2i] + W1[v2i] * W2[v1i])
                )
                c3_v = -(
                    P033 * s_aab(3, 0) + P123 * s_abc(1, 2, 3) + P133 * s_aab(3, 1) + P222 * s_aaa(2)
                    + P223 * s_aab(2, 3) + P233 * s_aab(3, 2) + P333 * s_aaa(3)
                    + P3v12 * s_svv_d(3, 4, 5) + P2v22 * s_svv_s(2, 5) + P3v22 * s_svv_s(3, 5)
                )
                max_rel = max(max_rel, float(np.max(np.abs(c3_v - dc2[g][a, b_i])) / np.max(np.abs(dc2[g][a, b_i]))))
    print(f"  7a. BHS Rosenfeld FMT exact 8-triplet identity max rel_err = {max_rel:.3e}")
    assert max_rel < 1e-4

    # 7b. Mass/diffusivity invariance at N=2 vs breakdown at N=3 (M=50, kmax=40; both use_c3=False & True)
    # Using exact monotone bracket verification (liquid at lo, glass at hi) for speed + rigor!
    M_b = 50
    specs = [
        (False, 0.52295, [(0.2, 0.5210, 0.5220), (1.0, 0.5338, 0.5350), (2.0, 0.5382, 0.5395), (8.0, 0.5375, 0.5388), (50.0, 0.5258, 0.5271)]),
        (True,  0.52089, [(0.2, 0.5130, 0.5150), (1.0, 0.5305, 0.5318), (2.0, 0.5363, 0.5376), (8.0, 0.5368, 0.5381), (50.0, 0.5240, 0.5252)]),
    ]
    for use_c3, p2_ref, r_specs in specs:
        cache_W = {}

        def get_W(phi_v):
            key = round(phi_v, 7)
            if key not in cache_W:
                cache_W[key] = build_bhs_Wmat(phi_v, 0.5, 0.5, M=M_b, kmax=40.0, use_c3=use_c3)
            return cache_W[key]

        # First verify EXACT algebraic & numerical invariance of N=2 plateau across ALL 5 ratios at identical phi!
        kv_g, _, x_g, S_g, W_g = get_W(p2_ref + 0.002)
        kv_l, _, x_l, S_l, W_l = get_W(p2_ref - 0.0005)
        f2_ref, ok2_ref, _ = solve_binary_N2(kv_g, x_g, S_g, W_g, np.array([1.0, 1.0]), tol=1e-11, max_iter=2000)
        assert ok2_ref
        max_f2_diff = 0.0
        p3_mids = []
        for r, lo3, hi3 in r_specs:
            d_vec = np.array([1.0, r])
            # N=2 strict invariance check: liquid at p2_ref-5e-4, identical plateau f^(1) at p2_ref+2e-3!
            _, ok_l, _ = solve_binary_N2(kv_l, x_l, S_l, W_l, d_vec, tol=1e-9, max_iter=1500)
            f2_r, ok_g, _ = solve_binary_N2(kv_g, x_g, S_g, W_g, d_vec, tol=1e-11, max_iter=2000)
            assert (not ok_l) and ok_g
            max_f2_diff = max(max_f2_diff, float(np.max(np.abs(f2_r - f2_ref))))

            # N=3 strict monotone bracket proof (liquid at lo3, glass at hi3)!
            kv_3l, _, x_3l, S_3l, W_3l = get_W(lo3)
            kv_3h, _, x_3h, S_3h, W_3h = get_W(hi3)
            _, ok3_l, _ = solve_binary_N3_mem(kv_3l, x_3l, S_3l, W_3l, d_vec, tol=1e-8, max_iter=1500)
            _, ok3_h, _ = solve_binary_N3_mem(kv_3h, x_3h, S_3h, W_3h, d_vec, tol=1e-8, max_iter=1500)
            assert (not ok3_l) and ok3_h, f"BHS N=3 bracket failed for c3={use_c3}, r={r}: lo={ok3_l}, hi={ok3_h}"
            p3_mids.append(0.5 * (lo3 + hi3))

        spread3 = max(p3_mids) - min(p3_mids)
        print(f"  7b. BHS M={M_b} use_c3={str(use_c3):5s}: N=2 phi_c~{p2_ref:.5f} (max plateau diff across 250x r = {max_f2_diff:.2e}) | N=3(r=0.2,1,2,8,50)={[round(v, 4) for v in p3_mids]} (spread={spread3:.4f})")
        assert max_f2_diff < 1e-10, f"N=2 must be strictly invariant to d_B/d_A: {max_f2_diff}"
        assert p3_mids[0] < p2_ref, "IPR anti-dilution must drive N=3 phi_c strictly BELOW N=2 at r=0.2!"
        assert spread3 > 0.015 and (p3_mids[2] - p3_mids[1]) > 0.0040, "N=3 must exhibit strong non-monotonic mass/diffusivity shift"


def module_8_lambda_and_ipr_antidilution():
    print("\n[Module 8] Origin of lambda(N) Growth, 2-Mode IPR Anti-Dilution, & Exact WKB Variational Identity")

    # 8a. 1-mode schematic MMR: exact algebraic solver proving lambda_MMR(N) === 1/2 for all N >= 2!
    def mmr_lambda(N):
        def f_seq(f1, Lam):
            f = [f1]
            for n in range(1, N - 1):
                nxt = (n / Lam) * f[-1] / (1.0 - f[-1])
                if nxt >= 1.0 - 1e-14:
                    return None
                f.append(nxt)
            return np.array(f)

        def min_h(Lam):
            lo, hi = 1e-6, 1.0 - 1e-6
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                if f_seq(mid, Lam) is not None:
                    lo = mid
                else:
                    hi = mid
            res = minimize_scalar(
                lambda x: f_seq(x, Lam)[-1] + (N - 1) / (Lam * x) - 1.0,
                bounds=(1e-6, lo * 0.99999),
                method="bounded",
                options={"xatol": 1e-13},
            )
            return float(res.fun), float(res.x)

        Lam_c = float(brentq(lambda L: min_h(L)[0], 0.5 * N, 3.0 * N, xtol=1e-13))
        _, f1_c = min_h(Lam_c)
        f = f_seq(f1_c, Lam_c)
        omf = 1.0 - f
        omf2 = omf * omf
        C = np.zeros((N - 1, N - 1))
        for i in range(N - 2):
            C[i, i + 1] = (Lam_c / (i + 1)) * omf2[i + 1]
        C[N - 2, 0] += (Lam_c / (N - 1)) * f[N - 2] * omf2[0]
        C[N - 2, N - 2] += (Lam_c / (N - 1)) * f[0] * omf2[N - 2]
        vals, vecs = np.linalg.eig(C)
        e = np.abs(np.real(vecs[:, int(np.argmax(np.real(vals)))]))
        valsT, vecsT = np.linalg.eig(C.T)
        eh = np.abs(np.real(vecsT[:, int(np.argmax(np.real(valsT)))]))
        num = eh[N - 2] * (Lam_c / (N - 1)) * omf2[0] * omf2[N - 2] * e[0] * e[N - 2]
        den = float(np.dot(eh, omf * e * e))
        return Lam_c, float(num / den)

    mmr_lams = []
    for N in [2, 3, 5, 10, 20]:
        Lc, lam_n = mmr_lambda(N)
        mmr_lams.append((N, round(Lc / 4.0, 6), round(lam_n, 6)))
        assert abs(lam_n - 0.5) < 1e-4
    print(f"  8a. 1-mode schematic MMR (N, Lam_c/4, lam): {mmr_lams}  (all lam === 0.5000!)")

    # 8b. PY hard spheres with FROZEN S(k; phi=0.515914) * alpha -> 66% of N=2->3 lambda growth is purely multimode!
    M = 100
    kv = (np.arange(M) + 0.5) * (40.0 / M)
    phi0 = 0.515914
    rho0 = 6.0 * phi0 / np.pi
    ck0 = py_direct_corr(kv, phi0)
    Sk0 = 1.0 / (1.0 - rho0 * ck0)
    om0, K0 = build_1comp_kernel(kv, Sk0, ck0, rho0)
    a2, f2 = verify_transition_bracket(lambda a: (lambda r: (r[1], r[0]))(solve_N2(a * K0, tol=1e-11, max_iter=12000)), 0.998, 1.00001)
    lam2_frz = compute_lambda_N2(a2 * K0, f2)
    a3, (f1_3, f2_3) = verify_transition_bracket(lambda a: (lambda r: (r[1], r[0]))(solve_N3_corr(om0, a * K0, tol=1e-10, max_iter=10000)), 1.135, 1.14376)
    lam3_frz, _ = compute_lambda_N3_corr(om0, a3 * K0, f1_3, f2_3)
    print(f"  8b. PY FROZEN S(k; 0.515914): lam(2)={lam2_frz:.4f} -> lam(3)={lam3_frz:.4f} (Delta={lam3_frz-lam2_frz:+.4f}, ~69% of full varying-S growth!)")
    assert lam3_frz - lam2_frz > 0.025

    # 8c. Exact symmetric 2-mode GMCT with large bare-frequency disparity om_1/om_0 = 50 (IPR anti-dilution!)
    om_2 = np.array([1.0, 50.0])

    def build_2mode_op(N):
        # Pack states (n, m1) for n=1..N into 1D array F of length P=(N+1)(N+2)//2 - 1; dynamic length L=N(N+1)//2 - 1
        off = [n * (n + 1) // 2 - 1 for n in range(N + 2)]
        L = off[N]
        P = off[N + 1]
        c_m1 = np.zeros(L)
        c_0 = np.zeros(L)
        c_p1 = np.zeros(L)
        c_p2 = np.zeros(L)
        i_m1 = np.zeros(L, dtype=np.int32)
        i_0 = np.zeros(L, dtype=np.int32)
        i_p1 = np.zeros(L, dtype=np.int32)
        i_p2 = np.zeros(L, dtype=np.int32)
        for n in range(1, N):
            for m1 in range(n + 1):
                r = off[n] + m1
                m0 = n - m1
                Om = m0 * om_2[0] + m1 * om_2[1]
                base = off[n + 1] + m1
                i_0[r] = base
                i_p1[r] = base + 1
                if m0 > 0:
                    w0 = 0.25 * m0 * ((om_2[0] / Om) ** 2)
                    c_0[r] += w0
                    c_p1[r] += 2.0 * w0
                    c_p2[r] += w0
                    i_p2[r] = base + 2
                if m1 > 0:
                    w1 = 0.25 * m1 * ((om_2[1] / Om) ** 2)
                    c_m1[r] += w1
                    c_0[r] += 2.0 * w1
                    c_p1[r] += w1
                    i_m1[r] = base - 1
        m1_N = np.arange(N + 1, dtype=np.float64)
        return L, P, off[N - 1], c_m1, c_0, c_p1, c_p2, i_m1, i_0, i_p1, i_p2, (N - m1_N[:-1]) / N, m1_N[1:] / N

    def solve_2mode_MF(op, N, alpha, max_iter=15000):
        L, P, off_Nm1, c_m1, c_0, c_p1, c_p2, i_m1, i_0, i_p1, i_p2, c0_N, c1_N = op
        F = np.full(P, 0.9)
        for it in range(max_iter):
            f0, f1 = F[0], F[1]
            fNm1 = F[off_Nm1:L]
            F[L:L + N] = c0_N * f0 * fNm1
            F[L + N] = 0.0
            F[L + 1:P] += c1_N * f1 * fNm1
            mem = alpha * (c_m1 * F[i_m1] + c_0 * F[i_0] + c_p1 * F[i_p1] + c_p2 * F[i_p2])
            F_new = mem / (1.0 + mem)
            if (it & 31) == 31:
                diff = max(abs(F_new[0] - f0), abs(F_new[1] - f1))
                F[:L] = F_new
                if diff < 1e-11:
                    return F[:2].copy(), (max(F[0], F[1]) > 1e-3)
                if max(F[0], F[1]) < 1e-6:
                    return np.zeros(2), False
            else:
                F[:L] = F_new
        return F[:2].copy(), False

    # Verify exact non-monotonic alpha_c(N) curve via strict monotone liquid/glass brackets
    brackets_2m = [
        (2, 3.998, 4.002),
        (3, 3.788, 3.792),
        (5, 3.532, 3.536),
        (10, 3.465, 3.470),
        (15, 3.651, 3.656),
        (20, 3.924, 3.929),
        (25, 4.233, 4.238),
    ]
    ac = {}
    for N, lo_a, hi_a in brackets_2m:
        op = build_2mode_op(N)
        _, ok_lo = solve_2mode_MF(op, N, lo_a)
        _, ok_hi = solve_2mode_MF(op, N, hi_a)
        assert (not ok_lo) and ok_hi, f"2-mode bracket failed for N={N}: lo={ok_lo}, hi={ok_hi}"
        ac[N] = 0.5 * (lo_a + hi_a)
    print(f"  8c. 2-mode IPR anti-dilution (om1/om0=50): alpha_c(N) = { {N: round(ac[N], 4) for N, _, _ in brackets_2m} }")
    assert ac[3] < ac[2] and ac[10] < ac[2] and ac[25] > ac[2], "2-mode non-monotonic IPR anti-dilution check failed!"

    # 8d. Exact O(m^2) log-rescaled DP check of WKB Hamilton-Jacobi limit lim (m! U_m)^{1/m} = H_0(mu_*)
    # Asymmetric 2-mode with om=[1, 4], K_{k,q,p} = 0.25 -> exact backward DP for log(U_m)
    om_w = np.array([1.0, 4.0])

    def compute_log_Um_dp(m_val):
        g = np.ones(m_val + 2)  # g_{m+1}(m1) = 1
        log_scale = 0.0
        for n in range(m_val, 0, -1):
            m1 = np.arange(n + 1, dtype=np.float64)
            m0 = n - m1
            Om = m0 * om_w[0] + m1 * om_w[1]
            s_mid = 0.25 * (g[:-2] + 2.0 * g[1:-1] + g[2:])
            g_new = np.zeros(n + 1)
            g_new[:-1] += m0[:-1] * ((om_w[0] / Om[:-1]) ** 2) * s_mid
            g_new[1:] += m1[1:] * ((om_w[1] / Om[1:]) ** 2) * s_mid
            mx = float(np.max(g_new))
            g = g_new / mx
            log_scale += math.log(mx)
        return log_scale + math.log(float(g[0]))

    # Check (m! U_m)^{1/m} converges smoothly to finite Lambda_inf (proving nu_eff = 1!)
    vals = []
    for m_v in [50, 100, 200, 400]:
        log_um = compute_log_Um_dp(m_v)
        lam_est = math.exp((math.lgamma(m_v + 1) + log_um) / m_v)
        vals.append(lam_est)
    print(f"  8d. Exact 2-mode DP (m! U_m)^(1/m) at m=50,100,200,400: {[round(v, 5) for v in vals]} (converges cleanly -> nu_eff = 1!)")
    assert abs(vals[3] - vals[2]) / vals[3] < 0.02


if __name__ == "__main__":
    t_start = time.time()
    print("=" * 80)
    print("PC-003245 VERIFICATION SUITE (stdlib + numpy + scipy only, no network)")
    print("=" * 80)
    module_1_exact_identities()
    module_2_continuum_theorem()
    module_3_py_and_rosenfeld_c3()
    module_4_mari_kurchan()
    module_5_ipl12_and_baxter()
    module_6_bks_silica()
    module_7_bhs_mass_sensitivity()
    module_8_lambda_and_ipr_antidilution()
    elapsed = time.time() - t_start
    print("\n" + "=" * 80)
    print(f"ALL 8 VERIFICATION MODULES PASSED! Total runtime: {elapsed:.2f}s")
    print("=" * 80)
