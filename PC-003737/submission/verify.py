#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-003737 (Revised for issue #12834):
  "Order of the continuum thermal chiral phase transition for three or more
   massless quark flavors"

Standalone Python 3 script using ONLY stdlib, numpy, and scipy (zero network
access, zero external file dependencies). Reproduces and asserts every theorem,
full-vs-reduced stability audit, Hopf bifurcation, large-Nf asymptotics, direct
IR RG-flow runaway, O(phi^8) homotopy-path fold and full-system multi-start
investigation (including disconnected Nf=5,6 branches), running-minimum 3D FRG
(LPA & LPA') critical curve n^+(m, d=3), convex-tangent elasticity bounds,
Wilson-clover scaling-variable & renormalization sensitivity matrix, synthetic
first-order compatibility example, and unimproved staggered elasticities
reported in SOLUTION.md.
"""

import os
for _env_var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import root, brentq, curve_fit
from scipy.integrate import solve_ivp, dblquad
from scipy.interpolate import CubicSpline, PchipInterpolator

PI2 = np.pi ** 2
T_START = time.time()


# =============================================================================
# SHARED NUMERICAL UTILITIES
# =============================================================================
def jac_num(f, x, eps=1e-7):
    n = len(x)
    J = np.zeros((n, n))
    for j in range(n):
        h = eps * max(1.0, abs(x[j]))
        xp = x.copy(); xp[j] += h
        xm = x.copy(); xm[j] -= h
        J[:, j] = (f(xp) - f(xm)) / (2.0 * h)
    return J


def ps_mul(a, b):
    K = len(a) - 1
    c = np.zeros(K + 1)
    for k in range(K + 1):
        c[k] = np.dot(a[:k + 1], b[k::-1])
    return c


def ps_inv(a):
    K = len(a) - 1
    b = np.zeros(K + 1)
    inv0 = 1.0 / a[0]
    b[0] = inv0
    for k in range(1, K + 1):
        b[k] = -np.dot(a[1:k + 1], b[k - 1::-1]) * inv0
    return b


def ps_mul_batch(a, b):
    """Truncated power-series multiplication along axis 0 for arrays of shape (K+1, ...)."""
    Kp1 = a.shape[0]
    c = np.empty(np.broadcast_shapes(a.shape, b.shape), dtype=np.result_type(a, b))
    for k in range(Kp1):
        c[k] = np.sum(a[:k + 1] * b[k::-1], axis=0)
    return c


def ps_inv_batch(a):
    """Truncated power-series inversion along axis 0 for arrays of shape (K+1, ...)."""
    Kp1 = a.shape[0]
    b = np.empty_like(a)
    inv0 = 1.0 / a[0]
    b[0] = inv0
    for k in range(1, Kp1):
        b[k] = -np.sum(a[1:k + 1] * b[k - 1::-1], axis=0) * inv0
    return b


def ps_mat_inv_trace_batch(A):
    """Batched trace of truncated power-series matrix inverse for A of shape (nr, K+1, m, m)."""
    nr, Kp1, m, _ = A.shape
    X = np.empty_like(A)
    A0_inv = np.linalg.inv(A[:, 0])
    X[:, 0] = A0_inv
    for k in range(1, Kp1):
        S = A[:, 1] @ X[:, k - 1]
        for j in range(2, k + 1):
            S = S + A[:, j] @ X[:, k - j]
        X[:, k] = -A0_inv @ S
    return np.trace(X, axis1=2, axis2=3)


def _run_parallel(fn, items, max_workers):
    n_workers = min(os.cpu_count() or 1, max_workers, len(items))
    if n_workers <= 1:
        return [fn(item) for item in items]
    try:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            return list(ex.map(fn, items))
    except (PermissionError, OSError):
        return [fn(item) for item in items]


# =============================================================================
# EMBEDDED ANOMALOUS BETA FUNCTIONS FROM Fejos & Hatsuda (arXiv:2404.00554)
# Supplemental Material (Nf_3.nb, Nf_4.nb, Nf_5.nb [with -2*M2 fix], Nf_6.nb).
# Note: Nf_5.nb in 2404.00554 Supplemental Material contains a literal typo
# "-M2" instead of "-2*M2" in betaM2; Table III of 2404.00554 used "-2*M2".
# =============================================================================
ANOMALOUS_BETAS = {
    3: {
        'betaM2': '- 2 * M2 - ((4 * ( 15 * G1 + 4 * G2 ))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) + ((4 * ((A)**(2)))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaA': '- ((3 * A)/(2)) - ((4 * B)/(((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) + ((4 * A * ( 3 * G1 - 4 * G2 ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaG1': '- G1 - ((2 * A2 + 99 * LAMBDA1 + 16 * LAMBDA2)/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) + ((4 * ( 24 * A * B + 117 * ((G1)**(2)) + 48 * G1 * G2 + 16 * ((G2)**(2)) ))/(27 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) - ((16 * ((A)**(2)) * ( 6 * G1 + G2 ))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4)))) + ((8 * ((A)**(4)))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(5))))',
        'betaG2': '- G2 + ((A2 - 5 * G3 - 13 * LAMBDA2)/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) - ((4 * A * B - 8 * G2 * ( 3 * G1 + 2 * G2 ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) + ((4 * ((A)**(2)) * ( 3 * G1 + 5 * G2 ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4)))) + ((2 * ((A)**(4)))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(5))))',
        'betaB': '- ((B)/(2)) + ((4 * ( B * ( 66 * G1 - 4 * G2 ) + 3 * A * ( 5 * A2 + 9 * LAMBDA1 - 4 * LAMBDA2 ) ))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) + ((8 * A * ( - 3 * A * B - 18 * ((G1)**(2)) + 12 * G1 * G2 + 4 * ((G2)**(2)) ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4)))) + ((32 * ((A)**(3)) * ( 3 * G1 - G2 ))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(5))))',
        'betaLAMBDA1': '((8 * ( 9 * ((B)**(2)) + 3 * A2 * G1 + 24 * G1 * ( 9 * LAMBDA1 + LAMBDA2 ) + 4 * G2 * ( 9 * LAMBDA1 + 4 * LAMBDA2 ) ))/(27 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) - ((4 * ( 72 * A * B * ( 9 * G1 + G2 ) + 4 * ( 297 * ((G1)**(3)) + 108 * ((G1)**(2)) * G2 + 72 * G1 * ((G2)**(2)) + 16 * ((G2)**(3)) ) + 9 * ((A)**(2)) * ( 2 * A2 + 45 * LAMBDA1 + 4 * LAMBDA2 ) ))/(81 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4)))) + ((32 * ((A)**(2)) * ( 15 * A * B + 171 * ((G1)**(2)) + 36 * G1 * G2 + 8 * ((G2)**(2)) ))/(81 * ((np.pi)**(2)) * ((( 1 + M2 ))**(5)))) - ((80 * ((A)**(4)) * ( 15 * G1 + G2 ))/(81 * ((np.pi)**(2)) * ((( 1 + M2 ))**(6)))) + ((8 * ((A)**(6)))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(7))))',
        'betaLAMBDA2': '- ((2 * ( 9 * ((B)**(2)) + 2 * G2 * ( 2 * A2 - 25 * G3 - 54 * LAMBDA1 - 44 * LAMBDA2 ) + 6 * G1 * ( A2 - 5 * G3 - 28 * LAMBDA2 ) ))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) + ((36 * A * B * ( 2 * G1 + G2 ) - 8 * G2 * ( 36 * ((G1)**(2)) + 21 * G1 * G2 + 7 * ((G2)**(2)) ) + ((A)**(2)) * ( 6 * A2 + 5 * G3 + 36 * LAMBDA1 ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4)))) - ((8 * ((A)**(2)) * ( 9 * A * B + 180 * ((G1)**(2)) + 132 * G1 * G2 + 26 * ((G2)**(2)) ))/(27 * ((np.pi)**(2)) * ((( 1 + M2 ))**(5)))) + ((20 * ((A)**(4)) * ( 3 * G1 + 2 * G2 ))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(6))))',
        'betaA2': '((4 * ( 6 * ((B)**(2)) + 15 * A2 * G1 - 8 * A2 * G2 ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) + ((16 * A * B * ( - 3 * G1 + G2 ))/(((np.pi)**(2)) * ((( 1 + M2 ))**(4)))) + ((16 * ((A)**(2)) * ( 9 * ((G1)**(2)) + 2 * ((G2)**(2)) ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(5))))',
        'betaG3': '((4 * ( 15 * G1 * G3 + G2 * ( 2 * A2 + G3 + 12 * LAMBDA2 ) ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) + ((4 * A * B * G2 + 8 * ((G2)**(2)) * ( - 9 * G1 + G2 ) + ((A)**(2)) * ( - 2 * A2 + G3 + 8 * LAMBDA2 ))/(((np.pi)**(2)) * ((( 1 + M2 ))**(4)))) + ((16 * ((A)**(2)) * ( 3 * A * B + 2 * G2 * ( - 12 * G1 + 7 * G2 ) ))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(5)))) + ((20 * ((A)**(4)) * ( - 6 * G1 + 5 * G2 ))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(6)))) + ((2 * ((A)**(6)))/(((np.pi)**(2)) * ((( 1 + M2 ))**(7))))',
    },
    4: {
        'betaM2': '- 2 * M2 - ((68 * G1 + 15 * G2)/(6 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2))))',
        'betaG1': '- G1 - ((36 * LAMBDA1 + 5 * LAMBDA2)/(2 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) + ((3 * ((A)**(2)) + 160 * ((G1)**(2)) + 60 * G1 * G2 + 15 * ((G2)**(2)))/(6 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaG2': '- G2 - ((9 * G3 + 20 * LAMBDA2)/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) - ((2 * ( ((A)**(2)) - G2 * ( 12 * G1 + 13 * G2 ) ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaA': '- A - ((20 * B)/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) + ((2 * A * ( 4 * G1 - 5 * G2 ))/(((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaB': '((140 * B * G1 - 15 * B * G2 + 72 * A * LAMBDA1 - 30 * A * LAMBDA2)/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) + ((3 * A * ( - 32 * ((G1)**(2)) + 20 * G1 * G2 + 5 * ((G2)**(2)) ))/(((np.pi)**(2)) * ((( 1 + M2 ))**(4))))',
        'betaL1': '((5 * A * B + 20 * G2 * ( 3 * LAMBDA1 + LAMBDA2 ) + 8 * G1 * ( 46 * LAMBDA1 + 5 * LAMBDA2 ))/(4 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) - ((9 * ((A)**(2)) * ( 44 * G1 + 5 * G2 ) + 16 * ( 464 * ((G1)**(3)) + 180 * ((G1)**(2)) * G2 + 90 * G1 * ((G2)**(2)) + 15 * ((G2)**(3)) ))/(96 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4))))',
        'betaL2': '((- 7 * A * B + 4 * G1 * ( 9 * G3 + 35 * LAMBDA2 ) + G2 * ( 45 * G3 + 72 * LAMBDA1 + 79 * LAMBDA2 ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) + ((((A)**(2)) * ( 68 * G1 + 31 * G2 ) - 4 * G2 * ( 192 * ((G1)**(2)) + 140 * G1 * G2 + 49 * ((G2)**(2)) ))/(8 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4))))',
        'betaG3': '((4 * A * B + 60 * G1 * G3 + 45 * G2 * G3 + 48 * G2 * LAMBDA2)/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) - ((4 * ((G2)**(2)) * ( 108 * G1 + 5 * G2 ) + ((A)**(2)) * ( 36 * G1 + 39 * G2 ))/(6 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4))))',
    },
    5: {
        'betaM2': '- 2 * M2 - ((4 * ( 65 * G1 + 12 * G2 ))/(15 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2))))',
        'betaG1': '- G1 - ((135 * LAMBDA1 + 16 * LAMBDA2)/(5 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) + ((4 * ( 725 * ((G1)**(2)) + 240 * G1 * G2 + 48 * ((G2)**(2)) ))/(75 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaG2': '- G2 - ((63 * G3 + 145 * LAMBDA2)/(15 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) + ((8 * G2 * ( 15 * G1 + 22 * G2 ))/(15 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaA': '- ((A)/(2)) + ((8 * A * ( 5 * G1 - 6 * G2 ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaLAMBDA1': '((8 * ( ((A)**(2)) + 120 * G1 * ( 10 * LAMBDA1 + LAMBDA2 ) + 12 * G2 * ( 15 * LAMBDA1 + 4 * LAMBDA2 ) ))/(75 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) - ((16 * ( 2375 * ((G1)**(3)) + 900 * ((G1)**(2)) * G2 + 360 * G1 * ((G2)**(2)) + 48 * ((G2)**(3)) ))/(375 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4))))',
        'betaLAMBDA2': '((- 6 * ((A)**(2)) + 4 * ( 63 * G1 * G3 + 63 * G2 * G3 + 90 * G2 * LAMBDA1 + 220 * G1 * LAMBDA2 + 124 * G2 * LAMBDA2 ))/(15 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) - ((8 * G2 * ( 60 * ((G1)**(2)) + 53 * G1 * G2 + 17 * ((G2)**(2)) ))/(5 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4))))',
        'betaG3': '((4 * ( 5 * ((A)**(2)) + 9 * ( 25 * G1 * G3 + 33 * G2 * G3 + 20 * G2 * LAMBDA2 ) ))/(45 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) - ((8 * ((G2)**(2)) * ( 135 * G1 + 23 * G2 ))/(15 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4))))',
    },
    6: {
        'betaM2': '- 2 * M2 + ((- 222 * G1 - 35 * G2)/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2))))',
        'betaG1': '- G1 + ((- 342 * LAMBDA1 - 35 * LAMBDA2)/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) + ((10 * ( 144 * ((G1)**(2)) + 42 * G1 * G2 + 7 * ((G2)**(2)) ))/(27 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaG2': '- G2 - ((8 * ( 2 * G3 + 5 * LAMBDA2 ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(2)))) + ((4 * ( 6 * G1 * G2 + 11 * ((G2)**(2)) ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaA': '((10 * A * ( 6 * G1 - 7 * G2 ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3))))',
        'betaLAMBDA1': '((2 * ( 9 * ( 258 * G1 + 35 * G2 ) * LAMBDA1 + 70 * ( 3 * G1 + G2 ) * LAMBDA2 ))/(27 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) - ((28 * ( 378 * ((G1)**(3)) + 135 * ((G1)**(2)) * G2 + 45 * G1 * ((G2)**(2)) + 5 * ((G2)**(3)) ))/(81 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4))))',
        'betaLAMBDA2': '((2 * ( 96 * G1 * G3 + 80 * G2 * G3 + 108 * G2 * LAMBDA1 + 330 * G1 * LAMBDA2 + 179 * G2 * LAMBDA2 ))/(9 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) - ((2 * G2 * ( 144 * ((G1)**(2)) + 150 * G1 * G2 + 43 * ((G2)**(2)) ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(4))))',
        'betaG3': '((2 * ( 30 * G1 * G3 + 55 * G2 * G3 + 24 * G2 * LAMBDA2 ))/(3 * ((np.pi)**(2)) * ((( 1 + M2 ))**(3)))) - ((4 * ((G2)**(2)) * ( 18 * G1 + 5 * G2 ))/(((np.pi)**(2)) * ((( 1 + M2 ))**(4))))',
    },
}


def make_anomalous_func(nf, bnames, vnames):
    defs = ANOMALOUS_BETAS[nf]
    codes = [compile(defs[b], b, "eval") for b in bnames]
    def f(z):
        env = {"np": np}
        for vn, val in zip(vnames, z):
            env[vn] = float(val)
        return np.array([eval(c, {"__builtins__": {}}, env) for c in codes], dtype=float)
    return f


def nf2_anomalous_linear_jac(g5):
    """Exact 7x7 linearized anomalous stability block of 2404.00554 Nf_2.nb at A=B1=A3=B2=B4=A2=B3=0.
    Basis order: odd-anomalous [A, B1, A3, B2, B4], even-anomalous [A2, B3].
    """
    m2, g1, g2, l1, l2 = g5
    D = 1.0 + m2
    denom = PI2 * (D ** 5)
    J = np.zeros((7, 7))
    J[0, 0] = -2.0 + ((4.0 / 3.0) * g1 * D**2 - 2.0 * g2 * D**2) / denom
    J[0, 1] = (-2.0 * D**3) / denom
    J[1, 0] = (-16.0 * g1**2 * D + 12.0 * g1 * g2 * D + 6.0 * g2**2 * D + 4.0 * l1 * D**2 - 2.0 * l2 * D**2) / denom
    J[1, 1] = -1.0 + (16.0 * g1 * D**2) / denom
    J[1, 2] = (-2.0 * D**3) / denom
    J[1, 3] = (-(14.0 / 3.0) * D**3) / denom
    J[1, 4] = (-1.0 * D**3) / denom
    J[2, 2] = (20.0 * g1 * D**2 - 6.0 * g2 * D**2) / denom
    J[3, 0] = ((416.0 / 3.0) * g1**3 - 48.0 * g1**2 * g2 - 48.0 * g1 * g2**2 - 16.0 * g2**3
               - 84.0 * g1 * l1 * D + 12.0 * g1 * l2 * D + 18.0 * g2 * l1 * D + 12.0 * g2 * l2 * D) / denom
    J[3, 1] = (-120.0 * g1**2 * D + 36.0 * l1 * D**2) / denom
    J[3, 2] = (8.0 * g1 * D**2) / denom
    J[3, 3] = ((116.0 / 3.0) * g1 * D**2 + 2.0 * g2 * D**2) / denom
    J[3, 4] = (4.0 * g1 * D**2 + 4.0 * g2 * D**2) / denom
    J[4, 0] = (64.0 * g1**2 * g2 - 16.0 * g1 * g2**2 - (8.0 / 3.0) * g2**3
               - 20.0 * g1 * l2 * D + 14.0 * g2 * l2 * D) / denom
    J[4, 1] = (-72.0 * g1 * g2 * D - 16.0 * g2**2 * D + 12.0 * l2 * D**2) / denom
    J[4, 2] = (-8.0 * g2 * D**2) / denom
    J[4, 3] = (8.0 * g2 * D**2) / denom
    J[4, 4] = (20.0 * g1 * D**2 + (10.0 / 3.0) * g2 * D**2) / denom
    J[5, 5] = -1.0 + (8.0 * g1 * D**2 - 4.0 * g2 * D**2) / denom
    J[5, 6] = (-(8.0 / 3.0) * D**3) / denom
    J[6, 5] = (-96.0 * g1**2 * D + 24.0 * g1 * g2 * D + 12.0 * g2**2 * D + 24.0 * l1 * D**2 - 4.0 * l2 * D**2) / denom
    J[6, 6] = ((92.0 / 3.0) * g1 * D**2 - 2.0 * g2 * D**2) / denom
    return J


# =============================================================================
# EXACT ANOMALY-FREE 6D BETA FUNCTIONS (arXiv:2404.00554 Eq. 17a-f)
# g = [m2, g1, g2, l1, l2, g3]
# =============================================================================
def beta_af(g, Nf):
    m2, g1, g2, l1, l2, g3 = g
    D = 1.0 + m2
    D2, D3, D4 = D * D, D ** 3, D ** 4
    N = float(Nf); N2 = N * N; N3 = N2 * N
    bm2 = -2.0 * m2 - 2.0 * (g1 * N * (N2 + 1.0) + g2 * (N2 - 1.0)) / (3.0 * PI2 * N * D2)
    bg1 = -g1 \
          + 4.0 * (g1 * g1 * N2 * (N2 + 4.0) + 2.0 * g1 * g2 * N * (N2 - 1.0) + 2.0 * g2 * g2 * (N2 - 1.0)) / (3.0 * PI2 * N2 * D3) \
          - (3.0 * l1 * N * (N2 + 2.0) + 2.0 * l2 * (N2 - 1.0)) / (3.0 * PI2 * N * D2)
    bg2 = -g2 \
          + 8.0 * (3.0 * g1 * g2 * N + g2 * g2 * (N2 - 3.0)) / (3.0 * PI2 * N * D3) \
          - (3.0 * g3 * (N2 - 4.0) + l2 * N * (N2 + 4.0)) / (3.0 * PI2 * N * D2)
    bl1 = 4.0 * (g1 * N2 * (3.0 * l1 * N * (N2 + 7.0) + 2.0 * l2 * (N2 - 1.0))
                 + g2 * N * (N2 - 1.0) * (3.0 * N * l1 + 4.0 * l2)) / (3.0 * PI2 * N3 * D3) \
          - 4.0 * (2.0 * g1 ** 3 * N3 * (N2 + 13.0) + 6.0 * g1 * g1 * g2 * N2 * (N2 - 1.0)
                   + 12.0 * g1 * g2 * g2 * N * (N2 - 1.0) + 8.0 * g2 ** 3 * (N2 - 1.0)) / (3.0 * PI2 * N3 * D4)
    bl2 = 4.0 * (g1 * N * (l2 * N * (N2 + 19.0) + 3.0 * g3 * (N2 - 4.0))
                 + g2 * (15.0 * g3 * (N2 - 4.0) + N * (18.0 * l1 * N + l2 * (5.0 * N2 - 1.0)))) / (3.0 * PI2 * N2 * D3) \
          - 4.0 * (72.0 * N2 * g1 * g1 * g2 + 6.0 * g1 * g2 * g2 * N * (2.0 * N2 + 3.0) + g2 ** 3 * (24.0 * N2 - 90.0)) / (3.0 * PI2 * N2 * D4)
    bg3 = 4.0 * (5.0 * N * g1 * g3 + 4.0 * N * g2 * l2 + (2.0 * N2 - 17.0) * g2 * g3) / (PI2 * N * D3) \
          - 4.0 * (54.0 * g1 * g2 * g2 * N + g2 ** 3 * (4.0 * N2 - 54.0)) / (3.0 * PI2 * N * D4)
    return np.array([bm2, bg1, bg2, bl1, bl2, bg3])


def beta_inf(G):
    """Exact Nf -> inf limit of Eq. (17a-f) with G1=N^2 g1, G2=N g2, L1=N^4 l1, L2=N^3 l2, G3=N^2 g3."""
    m2, G1, G2, L1, L2, G3 = G
    D = 1.0 + m2; D2, D3, D4 = D * D, D ** 3, D ** 4
    bm2 = -2.0 * m2 - 2.0 * (G1 + G2) / (3.0 * PI2 * D2)
    bG1 = -G1 + 4.0 * (G1 ** 2 + 2.0 * G1 * G2 + 2.0 * G2 ** 2) / (3.0 * PI2 * D3) - (3.0 * L1 + 2.0 * L2) / (3.0 * PI2 * D2)
    bG2 = -G2 + 8.0 * G2 ** 2 / (3.0 * PI2 * D3) - (3.0 * G3 + L2) / (3.0 * PI2 * D2)
    bL1 = 4.0 * (G1 * (3.0 * L1 + 2.0 * L2) + G2 * (3.0 * L1 + 4.0 * L2)) / (3.0 * PI2 * D3) \
          - 4.0 * (2.0 * G1 ** 3 + 6.0 * G1 ** 2 * G2 + 12.0 * G1 * G2 ** 2 + 8.0 * G2 ** 3) / (3.0 * PI2 * D4)
    bL2 = 4.0 * (G1 * (L2 + 3.0 * G3) + G2 * (15.0 * G3 + 5.0 * L2)) / (3.0 * PI2 * D3) \
          - 4.0 * (12.0 * G1 * G2 ** 2 + 24.0 * G2 ** 3) / (3.0 * PI2 * D4)
    bG3 = 8.0 * G2 * G3 / (PI2 * D3) - 16.0 * G2 ** 3 / (3.0 * PI2 * D4)
    return np.array([bm2, bG1, bG2, bL1, bL2, bG3])


# =============================================================================
# DIRECT WETTERICH TRACE ENGINE AT Phi = 0 (ARBITRARY K & FULL INVARIANT RING)
# =============================================================================
def build_phi0_system(Nf, K=4):
    m = Nf; r_max = min(m, K)
    mons = []
    def rec(r, cur, deg):
        if r > r_max:
            if 1 <= deg <= K:
                mons.append(tuple(cur))
            return
        for p in range((K - deg) // r + 1):
            rec(r + 1, cur + [p], deg + r * p)
    rec(1, [], 0)
    mons.sort(key=lambda t: (sum((i + 1) * t[i] for i in range(r_max)), tuple(-x for x in t)))
    by_deg = {d: [] for d in range(1, K + 1)}
    for idx, t in enumerate(mons):
        by_deg[sum((i + 1) * t[i] for i in range(r_max))].append((idx, t))

    rng = np.random.default_rng(777 + 10 * m + K)
    cand = [np.ones(m)]
    for _ in range(30):
        d = rng.uniform(0.2, 3.0, m); d /= np.mean(d)
        cand.append(d)

    def inv_vals(d):
        I1 = np.sum(d); dx = d - I1 / m
        return [I1] + [np.sum(dx ** r) for r in range(2, r_max + 1)]

    def eval_M(rays, deg):
        ms = by_deg[deg]
        M = np.zeros((len(rays), len(ms)))
        for i, d in enumerate(rays):
            iv = inv_vals(d)
            for j, (_, tup) in enumerate(ms):
                v = 1.0
                for ri, p in enumerate(tup):
                    if p: v *= iv[ri] ** p
                M[i, j] = v
        return M

    d_max_n = max(range(1, K + 1), key=lambda d: len(by_deg[d]))
    n_use = len(by_deg[d_max_n]) + 2
    chosen = [cand[0]]; pool = cand[1:]
    while len(chosen) < n_use and pool:
        best_sc = -1.0; best_i = 0
        for idx_p, d in enumerate(pool):
            s = np.linalg.svd(eval_M(chosen + [d], d_max_n), compute_uv=False)
            sc = s[-1] / s[0]
            if sc > best_sc:
                best_sc = sc; best_i = idx_p
        chosen.append(pool.pop(best_i))

    pinvs = {deg: (np.linalg.pinv(eval_M(chosen, deg)), [idx for idx, _ in by_deg[deg]]) for deg in range(1, K + 1)}
    ray_data = []
    for d in chosen:
        I1 = np.sum(d); dx = d - I1 / m
        dp = np.array([dx ** p for p in range(r_max + 1)])
        T = np.array([np.sum(dp[r]) for r in range(r_max + 1)])
        iv = [I1] + [T[r] for r in range(2, r_max + 1)]
        dI = np.zeros((r_max, m)); dI[0, :] = 1.0
        for r in range(2, r_max + 1): dI[r - 1] = r * (dp[r - 1] - T[r - 1] / m)
        qdI = np.zeros((r_max, m, m))
        for r in range(2, r_max + 1):
            S = np.zeros((m, m))
            for s in range(r - 1): S += np.outer(dp[s], dp[r - 2 - s])
            qdI[r - 1] = r * S
        d2I = np.zeros((r_max, m, m))
        for r in range(2, r_max + 1):
            v = dp[r - 2]
            d2I[r - 1] = r * (r - 1) * (np.diag(v) - (v[:, None] + v[None, :]) / m + T[r - 2] / (m * m))
        ray_data.append((d, np.sqrt(d), iv, dI, qdI, d2I))
    degs = np.array([sum((i + 1) * t[i] for i in range(r_max)) for t in mons])
    nc = len(mons); nr = len(ray_data)
    T_Ua = np.zeros((nr, nc, K + 1, m))
    T_Uab = np.zeros((nr, nc, K + 1, m, m))
    T_qab = np.zeros((nr, nc, K + 1, m, m))
    for ri, (d, sd, iv, dI, qdI, d2I) in enumerate(ray_data):
        for ci, (tup, tot_deg) in enumerate(zip(mons, degs)):
            for i in range(r_max):
                pi = tup[i]
                if pi == 0: continue
                fi = pi * (iv[i] ** (pi - 1))
                for j in range(r_max):
                    if j != i and tup[j] > 0: fi *= iv[j] ** tup[j]
                T_Ua[ri, ci, tot_deg - 1] += fi * dI[i]
                if i >= 1 and tot_deg >= 2:
                    T_qab[ri, ci, tot_deg - 2] += fi * qdI[i]
                    T_Uab[ri, ci, tot_deg - 2] += fi * d2I[i]
                if tot_deg >= 2:
                    for j in range(r_max):
                        pj = tup[j]
                        if j == i:
                            if pi < 2: continue
                            fij = pi * (pi - 1) * (iv[i] ** (pi - 2))
                            for l in range(r_max):
                                if l != i and tup[l] > 0: fij *= iv[l] ** tup[l]
                        else:
                            if pj == 0: continue
                            fij = pi * pj * (iv[i] ** (pi - 1)) * (iv[j] ** (pj - 1))
                            for l in range(r_max):
                                if l != i and l != j and tup[l] > 0: fij *= iv[l] ** tup[l]
                        T_Uab[ri, ci, tot_deg - 2] += fij * np.outer(dI[i], dI[j])
    sds_arr = np.array([r[1] for r in ray_data])
    iu, ju = np.triu_indices(m, 1)
    sd_out = 2.0 * sds_arr[:, :, None] * sds_arr[:, None, :]
    sd_i = sds_arr[:, iu]; sd_j = sds_arr[:, ju]; sd_sum = sd_i + sd_j
    w_i = sd_i / sd_sum; w_j = sd_j / sd_sum; q_coef = sd_j * sd_sum
    return dict(m=m, K=K, r_max=r_max, mons=mons, degs=degs, pinvs=pinvs,
                nr=nr, iu=iu, ju=ju, sd_out=sd_out, w_i=w_i, w_j=w_j, q_coef=q_coef,
                T_Ua=T_Ua, T_Uab=T_Uab, T_qab=T_qab)


def beta_phi0_raw(g, sys):
    m = sys["m"]; K = sys["K"]; nr = sys["nr"]; degs = sys["degs"]
    pref = 1.0 / (6.0 * PI2)
    U_a_nr = np.tensordot(sys["T_Ua"], g, axes=([1], [0]))
    U_ab_nr = np.tensordot(sys["T_Uab"], g, axes=([1], [0]))
    q_ab_nr = np.tensordot(sys["T_qab"], g, axes=([1], [0]))
    U_a = np.swapaxes(U_a_nr, 0, 1)

    w_diag = U_a.copy(); w_diag[0] += 1.0
    tr = np.sum(ps_inv_batch(w_diag), axis=2)

    A = np.zeros((nr, K + 1, m, m))
    A[:, 0] = np.eye(m)[None, :, :]
    idx_m = np.arange(m)
    A[:, :, idx_m, idx_m] += U_a_nr
    A[:, 1:] += sys["sd_out"][:, None, :, :] * U_ab_nr[:, :-1]
    tr += ps_mat_inv_trace_batch(A).T

    iu, ju = sys["iu"], sys["ju"]
    if len(iu) > 0:
        Ua_i = U_a[:, :, iu]; Ua_j = U_a[:, :, ju]
        wp = sys["w_i"][None, :, :] * Ua_i + sys["w_j"][None, :, :] * Ua_j
        wp[0] += 1.0
        wm = Ua_i.copy()
        q_ij = np.swapaxes(q_ab_nr[:, :-1, iu, ju], 0, 1)
        wm[1:] += sys["q_coef"][None, :, :] * q_ij
        wm[0] += 1.0
        tr += 2.0 * np.sum(ps_inv_batch(wp) + ps_inv_batch(wm), axis=2)

    tr_mat = pref * tr.T
    flow = np.zeros(len(sys["mons"]))
    for deg in range(1, K + 1):
        pinv, idxs = sys["pinvs"][deg]
        flow[idxs] = pinv @ tr_mat[:, deg]
    return (-3.0 + degs) * g + flow


def beta_phi0_homotopy(g, sys, alpha):
    degs = sys["degs"]
    b_full = beta_phi0_raw(g, sys)
    if alpha == 1.0:
        return b_full
    g_lo = g.copy(); g_lo[degs == 4] = 0.0
    b_lo = beta_phi0_raw(g_lo, sys)
    out = b_full.copy()
    mask = degs <= 3
    out[mask] = (1.0 - alpha) * b_lo[mask] + alpha * b_full[mask]
    return out


# =============================================================================
# RUNNING-MINIMUM NONPERTURBATIVE FRG ENGINE FOR GENERAL U(m) x U(n) (LPA/LPA')
# =============================================================================
def build_running_min_system(m, K):
    r_max = min(m, K)
    mons = []
    def rec(r, cur, deg):
        if r > r_max:
            if 2 <= deg <= K: mons.append(tuple(cur))
            return
        for p in range((K - deg) // r + 1):
            rec(r + 1, cur + [p], deg + r * p)
    rec(1, [], 0)
    mons.sort(key=lambda t: (sum((i + 1) * t[i] for i in range(r_max)), tuple(-x for x in t)))
    all_mons = [(1,) + (0,) * (r_max - 1)] + mons
    by_deg = {d: [] for d in range(1, K + 1)}
    for idx, t in enumerate(all_mons):
        by_deg[sum((i + 1) * t[i] for i in range(r_max))].append((idx, t))

    n_rays = max(len(v) for v in by_deg.values())
    rng = np.random.default_rng(12345 + 100 * m + K)
    cand = [np.ones(m) / m]
    for j in range(1, n_rays + 20):
        if j <= m - 1:
            d = np.zeros(m); d[:j] = 1.0; d[j] = -j; d /= np.linalg.norm(d)
            if j % 2 == 1: d = d + 0.5 / m
        else:
            d = rng.normal(0, 1, m); d /= np.linalg.norm(d)
        cand.append(d)

    def inv_vals(d):
        R1 = np.sum(d); dx = d - R1 / m
        return [R1] + [np.sum(dx ** r) for r in range(2, r_max + 1)]

    def eval_M(rays, deg):
        ms = by_deg[deg]
        M = np.zeros((len(rays), len(ms)))
        for i, d in enumerate(rays):
            iv = inv_vals(d)
            for j, (_, tup) in enumerate(ms):
                v = 1.0
                for ri, p in enumerate(tup):
                    if p: v *= iv[ri] ** p
                M[i, j] = v
        return M

    d_max_n = max(range(1, K + 1), key=lambda d: len(by_deg[d]))
    n_use = n_rays + 2 if n_rays > 1 else 1
    chosen = [cand[0]]; pool = cand[1:]
    while len(chosen) < n_use and pool:
        best_sc = -1.0; best_i = 0
        for idx_p, d in enumerate(pool[:25]):
            s = np.linalg.svd(eval_M(chosen + [d], d_max_n), compute_uv=False)
            sc = s[-1] / s[0]
            if sc > best_sc:
                best_sc = sc; best_i = idx_p
        chosen.append(pool.pop(best_i))

    pinvs = {deg: (np.linalg.pinv(eval_M(chosen, deg)), [idx for idx, _ in by_deg[deg]]) for deg in range(1, K + 1)}
    b_half = np.zeros(K + 1); b_half[0] = 1.0
    for k in range(1, K + 1): b_half[k] = b_half[k - 1] * (0.5 - (k - 1)) / k

    ray_data = []
    for d in chosen:
        R1 = np.sum(d); delta = d - R1 / m
        dp = np.array([delta ** p for p in range(r_max + 1)])
        T = np.array([np.sum(dp[r]) for r in range(r_max + 1)])
        iv = [R1] + [T[r] for r in range(2, r_max + 1)]
        dI = np.zeros((r_max, m)); dI[0, :] = 1.0
        for r in range(2, r_max + 1): dI[r - 1] = r * (dp[r - 1] - T[r - 1] / m)
        qdI = np.zeros((r_max, m, m))
        for r in range(2, r_max + 1):
            S = np.zeros((m, m))
            for s in range(r - 1): S += np.outer(dp[s], dp[r - 2 - s])
            qdI[r - 1] = r * S
        d2I = np.zeros((r_max, m, m))
        for r in range(2, r_max + 1):
            v = dp[r - 2]
            d2I[r - 1] = r * (r - 1) * (np.diag(v) - (v[:, None] + v[None, :]) / m + T[r - 2] / (m * m))
        ray_data.append((d, iv, dI, qdI, d2I))

    mon_to_idx = {t: idx for idx, t in enumerate(all_mons)}
    degs = [sum((i + 1) * t[i] for i in range(r_max)) for t in mons]
    nc = len(mons); nr = len(ray_data)
    T_Ua = np.zeros((nr, nc, K + 1, m))
    T_Uab = np.zeros((nr, nc, K + 1, m, m))
    T_qab = np.zeros((nr, nc, K + 1, m, m))
    for ri, (d, iv, dI, qdI, d2I) in enumerate(ray_data):
        for ci, (tup, tot_deg) in enumerate(zip(mons, degs)):
            for i in range(r_max):
                pi = tup[i]
                if pi == 0: continue
                fi = pi * (iv[i] ** (pi - 1))
                for j in range(r_max):
                    if j != i and tup[j] > 0: fi *= iv[j] ** tup[j]
                T_Ua[ri, ci, tot_deg - 1] += fi * dI[i]
                if i >= 1 and tot_deg >= 2:
                    T_qab[ri, ci, tot_deg - 2] += fi * qdI[i]
                    T_Uab[ri, ci, tot_deg - 2] += fi * d2I[i]
                if tot_deg >= 2:
                    for j in range(r_max):
                        pj = tup[j]
                        if j == i:
                            if pi < 2: continue
                            fij = pi * (pi - 1) * (iv[i] ** (pi - 2))
                            for l in range(r_max):
                                if l != i and tup[l] > 0: fij *= iv[l] ** tup[l]
                        else:
                            if pj == 0: continue
                            fij = pi * pj * (iv[i] ** (pi - 1)) * (iv[j] ** (pj - 1))
                            for l in range(r_max):
                                if l != i and l != j and tup[l] > 0: fij *= iv[l] ** tup[l]
                        T_Uab[ri, ci, tot_deg - 2] += fij * np.outer(dI[i], dI[j])
    ds_arr = np.array([r[0] for r in ray_data])
    ks = np.arange(K + 1)
    f_pow = b_half[:, None, None] * (ds_arr[None, :, :] ** ks[:, None, None])
    P_ab = 2.0 * ps_mul_batch(f_pow[:, :, :, None], f_pow[:, :, None, :])
    iu, ju = np.triu_indices(m, 1)
    if len(iu) > 0:
        fi = f_pow[:, :, iu]; fj = f_pow[:, :, ju]; fsum = fi + fj
        R_i = ps_mul_batch(fi, ps_inv_batch(fsum))
        Q_ij = ps_mul_batch(fj, fsum)
    else:
        R_i = np.zeros((K + 1, nr, 0)); Q_ij = np.zeros((K + 1, nr, 0))
    return dict(m=m, K=K, r_max=r_max, mons=mons, all_mons=all_mons, mon_to_idx=mon_to_idx,
                degs=degs, pinvs=pinvs, nr=nr, ks=ks, iu=iu, ju=ju, P_ab=P_ab, R_i=R_i, Q_ij=Q_ij,
                T_Ua=T_Ua, T_Uab=T_Uab, T_qab=T_qab)


def running_min_beta(v, n, sys, eta_mode="none"):
    m = sys["m"]; K = sys["K"]; nr = sys["nr"]
    kap = v[0]; coeffs = v[1:]
    g1 = coeffs[0]; g2 = coeffs[1] if len(coeffs) > 1 else 0.0
    if eta_mode == "none":
        eta = 0.0
    elif eta_mode == "singlet":
        eta = (8.0 * kap / (3.0 * PI2)) * (g1 ** 2 / (1.0 + 4.0 * kap * g1) ** 2
                                           + ((m * m - 1.0) / (m * m)) * g2 ** 2 / (1.0 + 4.0 * kap * g2 / m) ** 2)
    elif eta_mode == "adjoint":
        eta = (8.0 * kap / (3.0 * PI2)) * (g1 ** 2 / (1.0 + 4.0 * kap * g1) ** 2
                                           + ((m * m - 2.0) / (2.0 * m * m)) * g2 ** 2 / (1.0 + 4.0 * kap * g2 / m) ** 2)
    else:
        raise ValueError(eta_mode)

    pref = (1.0 / (6.0 * PI2)) * (1.0 - eta / 5.0)
    x0 = kap / m
    ks = sys["ks"]
    pow_neg_k = x0 ** (-ks)
    pow_1_neg_k = x0 * pow_neg_k
    mult_a = 1.0 + 2.0 * (n - m)

    U_a_nr = np.tensordot(sys["T_Ua"], coeffs, axes=([1], [0]))
    U_ab_nr = np.tensordot(sys["T_Uab"], coeffs, axes=([1], [0]))
    q_ab_nr = np.tensordot(sys["T_qab"], coeffs, axes=([1], [0]))
    U_a = np.swapaxes(U_a_nr, 0, 1)
    U_ab = np.swapaxes(U_ab_nr, 0, 1)

    w_diag = U_a.copy(); w_diag[0] += 1.0
    tr = mult_a * np.sum(ps_inv_batch(w_diag), axis=2)

    P_scaled = pow_1_neg_k[:, None, None, None] * sys["P_ab"]
    A_k = ps_mul_batch(P_scaled, U_ab)
    A = np.swapaxes(A_k, 0, 1)
    A[:, 0] += np.eye(m)[None, :, :]
    idx_m = np.arange(m)
    A[:, :, idx_m, idx_m] += U_a_nr
    tr += ps_mat_inv_trace_batch(A).T

    iu, ju = sys["iu"], sys["ju"]
    if len(iu) > 0:
        Ua_i = U_a[:, :, iu]; Ua_j = U_a[:, :, ju]
        R_scaled = pow_neg_k[:, None, None] * sys["R_i"]
        wp = Ua_j + ps_mul_batch(R_scaled, Ua_i - Ua_j)
        wp[0] += 1.0
        Q_scaled = pow_1_neg_k[:, None, None] * sys["Q_ij"]
        q_ij = np.swapaxes(q_ab_nr[:, :, iu, ju], 0, 1)
        wm = Ua_i + ps_mul_batch(Q_scaled, q_ij)
        wm[0] += 1.0
        tr += 2.0 * np.sum(ps_inv_batch(wp) + ps_inv_batch(wm), axis=2)

    tr_mat = pref * tr.T
    rhs = np.zeros(len(sys["all_mons"]))
    for deg in range(1, K + 1):
        pinv, idxs = sys["pinvs"][deg]
        rhs[idxs] += pinv @ tr_mat[:, deg]
    mon_to_idx = sys["mon_to_idx"]
    for k, (tup, d) in enumerate(zip(sys["mons"], sys["degs"])):
        c = coeffs[k]
        rhs[k + 1] += (-3.0 + (1.0 + eta) * d) * c
        if tup[0] >= 1:
            rhs[mon_to_idx[(tup[0] - 1,) + tup[1:]]] += (1.0 + eta) * kap * tup[0] * c

    dt_kap = -rhs[0] / (2.0 * g1)
    dt_c = np.zeros_like(coeffs)
    for k, tup in enumerate(sys["mons"]):
        dt_c[k] = rhs[k + 1]
        t_up = (tup[0] + 1,) + tup[1:]
        if t_up in mon_to_idx:
            dt_c[k] += dt_kap * (tup[0] + 1) * coeffs[mon_to_idx[t_up] - 1]
    return np.concatenate([[dt_kap], dt_c]), eta


def solve_rm_fp(n, sys_k, v_init, eta_mode="none", tol=1e-11, maxfev=0):
    y0 = v_init.copy(); y0[0] = np.log(max(v_init[0], 1e-6))
    m = sys_k["m"]
    def f_y(y):
        if y[0] < -18.0 or y[0] > 8.0 or abs(y[1]) < 1e-8:
            return np.full_like(y, 1e6)
        kap = np.exp(y[0])
        g1 = y[1]; g2 = y[2] if len(y) > 2 else 0.0
        if (1.0 + 4.0 * kap * g1) <= 1e-3 or (1.0 + 4.0 * kap * g2 / m) <= 1e-3:
            return np.full_like(y, 1e6)
        v = y.copy(); v[0] = kap
        return running_min_beta(v, n, sys_k, eta_mode)[0]
    opts = {"maxfev": maxfev} if maxfev > 0 else None
    sol = root(f_y, y0, method="hybr", tol=tol, options=opts)
    if sol.x[0] < -18.0 or sol.x[0] > 8.0 or abs(sol.x[1]) < 1e-8:
        return False, v_init, 0.0
    v_sol = sol.x.copy(); v_sol[0] = np.exp(v_sol[0])
    g1 = v_sol[1]; g2 = v_sol[2] if len(v_sol) > 2 else 0.0
    if (1.0 + 4.0 * v_sol[0] * g1) <= 1e-3 or (1.0 + 4.0 * v_sol[0] * g2 / m) <= 1e-3:
        return False, v_sol, 0.0
    res_fin, eta_fin = running_min_beta(v_sol, n, sys_k, eta_mode)
    return (bool(np.all(np.isfinite(res_fin))) and np.max(np.abs(res_fin)) < 1e-8 and v_sol[0] > 0), v_sol, eta_fin


def track_n_plus_fast(m, K, eta_mode="none"):
    sys_k = build_running_min_system(m, K)
    n_start = max(10.0, 2.75 * m)
    kap0 = m * n_start / (3.0 * PI2)
    v_init = np.zeros(1 + len(sys_k["mons"]))
    v_init[0], v_init[1], v_init[2] = kap0, 1.0 / (4.0 * kap0), m / (4.0 * kap0)
    if K > 2:
        sys2 = build_running_min_system(m, 2)
        ok2, v2, _ = solve_rm_fp(n_start, sys2, v_init[:3], eta_mode)
        assert ok2
        v_init[:3] = v2
    ok, v_cur, eta_cur = solve_rm_fp(n_start, sys_k, v_init, eta_mode)
    assert ok
    n_cur = n_start
    dn = max(0.8, 0.25 * m)
    v_prev = None; n_prev = None
    J0 = jac_num(lambda z: running_min_beta(z, n_cur, sys_k, eta_mode)[0], v_cur, eps=1e-6)
    last = (n_cur, v_cur.copy(), eta_cur, np.sort(np.linalg.eigvals(J0).real))
    while dn > 1e-3:
        n_try = n_cur - dn
        if n_try < 1.2 * m:
            dn *= 0.5; continue
        v_pred = v_cur + (v_cur - v_prev) * (n_try - n_cur) / (n_cur - n_prev) if (v_prev is not None and abs(n_cur - n_prev) > 1e-12) else v_cur.copy()
        if v_pred[0] <= 0 or v_pred[2] <= 0: v_pred = v_cur.copy()
        ok, v_new, eta_new = solve_rm_fp(n_try, sys_k, v_pred, eta_mode)
        if ok and v_new[2] > 0 and np.linalg.norm(v_new[:3] - v_cur[:3]) < 0.5 * (1.0 + np.linalg.norm(v_cur[:3])):
            if dn <= 0.25 or n_try < 2.6 * m:
                J = jac_num(lambda z: running_min_beta(z, n_try, sys_k, eta_mode)[0], v_new, eps=1e-6)
                eigs = np.sort(np.linalg.eigvals(J).real)
                if int(np.sum(eigs < -1e-7)) != 1:
                    dn *= 0.5
                    continue
                v_prev, n_prev = v_cur, n_cur
                v_cur, n_cur, eta_cur = v_new, n_try, eta_new
                last = (n_cur, v_cur.copy(), eta_cur, eigs)
                if eigs[1] < 0.12: dn = min(dn, 0.1)
                if eigs[1] < 0.04: dn = min(dn, 0.02)
            else:
                v_prev, n_prev = v_cur, n_cur
                v_cur, n_cur, eta_cur = v_new, n_try, eta_new
                last = (n_cur, v_cur.copy(), eta_cur, last[3])
            continue
        dn *= 0.5
    n_fin, v_fin, eta_fin, eigs_fin = last
    ok2, v2, _ = solve_rm_fp(n_fin + 0.004, sys_k, v_fin, eta_mode)
    if ok2:
        w1 = eigs_fin[1]
        w2 = np.sort(np.linalg.eigvals(jac_num(lambda z: running_min_beta(z, n_fin + 0.004, sys_k, eta_mode)[0], v2, eps=1e-6)).real)[1]
        n_c = n_fin - 0.004 * (w1 ** 2) / (w2 ** 2 - w1 ** 2) if w2 > w1 > 0 else n_fin
    else:
        n_c = n_fin
    return n_c, eta_fin, eigs_fin[0], eigs_fin[1]


# =============================================================================
# SECTION 1: DIRECT WETTERICH TRACE CROSS-CHECK
# =============================================================================
def run_section_1():
    print("=" * 78)
    print("SECTION 1: DIRECT WETTERICH TRACE CROSS-CHECK (2404.00554 EQ. 17 & Nf_3)")
    print("=" * 78)
    g_test = np.array([-0.31, 0.42, -0.53, 0.27, -0.35, 0.19])
    for Nf in [2, 3, 4, 5, 6]:
        sys_k = build_phi0_system(Nf, K=3)
        n_lo = 5 if Nf == 2 else 6
        b_fp = beta_phi0_raw(g_test[:n_lo], sys_k)
        b_eq = beta_af([*g_test[:5], 0.0], 2)[:5] if Nf == 2 else beta_af(g_test, Nf)
        diff = np.max(np.abs(b_fp - b_eq))
        print(f"  Nf={Nf}: max|DirectTrace - Eq.(17)| = {diff:.3e}")
        assert diff < 1e-13

    # Verify full 9D anomalous Nf=3 beta functions via exact 18x18 matrix Hessian
    T = [np.eye(3, dtype=complex) / np.sqrt(6.0)]
    lams = [
        np.array([[0,1,0],[1,0,0],[0,0,0]], complex), np.array([[0,-1j,0],[1j,0,0],[0,0,0]], complex),
        np.array([[1,0,0],[0,-1,0],[0,0,0]], complex), np.array([[0,0,1],[0,0,0],[1,0,0]], complex),
        np.array([[0,0,-1j],[0,0,0],[1j,0,0]], complex), np.array([[0,0,0],[0,0,1],[0,1,0]], complex),
        np.array([[0,0,0],[0,0,-1j],[0,1j,0]], complex), np.array([[1,0,0],[0,1,0],[0,0,-2]], complex) / np.sqrt(3.0),
    ]
    for L in lams: T.append(0.5 * L)
    E = np.array(T + [1j * t for t in T]); Ed = np.conj(np.swapaxes(E, 1, 2))
    S_ab = np.einsum("aik,bkj->abij", Ed, E) + np.einsum("bik,akj->abij", Ed, E)
    eps3 = np.zeros((3, 3, 3))
    eps3[0,1,2] = eps3[1,2,0] = eps3[2,0,1] = 1.0
    eps3[0,2,1] = eps3[2,1,0] = eps3[1,0,2] = -1.0

    def hess18(phi, z):
        m2, g1, g2, a, b, l1, l2, g3, a2 = z
        Phi = np.tensordot(phi, E, axes=(0, 0)); Phid = np.tensordot(phi, Ed, axes=(0, 0))
        M = Phid @ Phi; I1 = np.trace(M); Mh = M - (I1 / 3.0) * np.eye(3); Mh2 = Mh @ Mh; I2 = np.trace(Mh2)
        dM = np.einsum("aik,kj->aij", Ed, Phi) + np.einsum("ik,akj->aij", Phid, E)
        dI1 = np.trace(dM, axis1=1, axis2=2); dMh = dM - (dI1[:, None, None] / 3.0) * np.eye(3)
        dI2 = 2.0 * np.einsum("aij,ji->a", dMh, Mh); d2I1 = np.eye(18, dtype=complex)
        d2I2 = 2.0 * (np.einsum("aij,bji->ab", dMh, dMh) + np.einsum("abij,ji->ab", S_ab, Mh))
        d2I3 = 3.0 * (np.einsum("ij,ajk,bki->ab", Mh, dMh, dMh) + np.einsum("ij,bjk,aki->ab", Mh, dMh, dMh)
                      + np.einsum("abij,ji->ab", S_ab, Mh2) - (I2 / 3.0) * d2I1)
        def ddet(X, B):
            C = np.array([
                [X[1,1]*X[2,2]-X[1,2]*X[2,1], X[1,2]*X[2,0]-X[1,0]*X[2,2], X[1,0]*X[2,1]-X[1,1]*X[2,0]],
                [X[2,1]*X[0,2]-X[2,2]*X[0,1], X[2,2]*X[0,0]-X[2,0]*X[0,2], X[2,0]*X[0,1]-X[2,1]*X[0,0]],
                [X[0,1]*X[1,2]-X[0,2]*X[1,1], X[0,2]*X[1,0]-X[0,0]*X[1,2], X[0,0]*X[1,1]-X[0,1]*X[1,0]]])
            detX = X[0,0]*C[0,0] + X[0,1]*C[0,1] + X[0,2]*C[0,2]
            d1 = np.einsum("ij,aij->a", C, B)
            K3 = np.einsum("ijk,lmn,kn->iljm", eps3, eps3, X)
            return detX, d1, np.einsum("iljm,ail,bjm->ab", K3, B, B)
        dP, d1P, d2P = ddet(Phi, E); dPd, d1Pd, d2Pd = ddet(Phid, Ed)
        Idet = dP + dPd; dIdet = d1P + d1Pd; d2Idet = d2P + d2Pd
        return ((m2 + 2*g1*I1 + 3*l1*I1**2 + l2*I2 + b*Idet) * d2I1 + (2*g1 + 6*l1*I1) * np.outer(dI1, dI1)
                + (g2 + l2*I1) * d2I2 + l2 * (np.outer(dI1, dI2) + np.outer(dI2, dI1)) + g3 * d2I3
                + (a + b*I1 + 2*a2*Idet) * d2Idet + b * (np.outer(dI1, dIdet) + np.outer(dIdet, dI1)) + 2*a2 * np.outer(dIdet, dIdet))

    rays = []
    for vec in [(0, 1.0), (9, 1.0), (8, 1.0), (8, 1.0, 9, 1.0)]:
        p = np.zeros(18)
        for k in range(0, len(vec), 2): p[vec[k]] = vec[k + 1]
        rays.append(p)
    z_t = np.array([-0.31, 0.42, -0.53, -0.25, -0.37, 0.27, -0.35, 0.19, 0.14])
    R = 0.10; Npts = 48; ang = 2 * np.pi * np.arange(Npts) / Npts; ts = R * np.exp(1j * ang); pref = 1.0 / (6.0 * PI2)
    ck = [{d: pref * np.mean(np.array([np.trace(np.linalg.inv(np.eye(18, dtype=complex) + hess18(t * p, z_t))) for t in ts]) * np.exp(-1j * d * ang)).real / (R ** d) for d in range(2, 7)} for p in rays]
    invs = []
    for p in rays:
        Phi = np.tensordot(p, E, axes=(0, 0)); M = Phi.conj().T @ Phi; I1 = np.trace(M).real; Mh = M - (I1 / 3.0) * np.eye(3)
        invs.append((I1, np.trace(Mh @ Mh).real, np.trace(Mh @ Mh @ Mh).real, 2.0 * np.linalg.det(Phi).real))
    fm2 = ck[0][2] / invs[0][0]; fa = ck[0][3] / invs[0][3]
    fg1 = ck[0][4] / invs[0][0] ** 2; fg2 = (ck[2][4] - fg1 * invs[2][0] ** 2) / invs[2][1]
    fb = ck[0][5] / (invs[0][0] * invs[0][3]); fl1 = ck[1][6] / invs[1][0] ** 3
    fa2 = (ck[0][6] - fl1 * invs[0][0] ** 3) / invs[0][3] ** 2
    A6 = np.array([[invs[2][0] * invs[2][1], invs[2][2]], [invs[3][0] * invs[3][1], invs[3][2]]])
    fl2, fg3 = np.linalg.solve(A6, [ck[2][6] - fl1 * invs[2][0] ** 3 - fa2 * invs[2][3] ** 2,
                                    ck[3][6] - fl1 * invs[3][0] ** 3 - fa2 * invs[3][3] ** 2])
    m2, g1, g2, a, b, l1, l2, g3, a2 = z_t
    b_fp9 = np.array([-2*m2 + fm2, -g1 + fg1, -g2 + fg2, -1.5*a + fa, -0.5*b + fb, fl1, fl2, fg3, fa2])
    f3 = make_anomalous_func(3, ["betaM2","betaG1","betaG2","betaA","betaB","betaLAMBDA1","betaLAMBDA2","betaG3","betaA2"],
                             ["M2","G1","G2","A","B","LAMBDA1","LAMBDA2","G3","A2"])
    diff9 = np.max(np.abs(b_fp9 - f3(z_t)))
    print(f"  Nf=3 full 9D anomalous (18x18 Wetterich vs Nf_3.nb): max diff = {diff9:.3e}")
    assert diff9 < 1e-6


# =============================================================================
# SECTION 2: FULL STABILITY-MATRIX AUDIT vs SCHUR COMPLEMENT + HOPF BIFURCATION
# =============================================================================
def audit_system(name, f, x_rel_guess, n_rel, n_tot):
    n_m = n_tot - n_rel
    b0 = f(np.concatenate([x_rel_guess, np.zeros(n_m)]))[n_rel:]
    M = np.column_stack([f(np.concatenate([x_rel_guess, np.eye(n_m)[j]]))[n_rel:] - b0 for j in range(n_m)])
    y0 = np.linalg.solve(M, -b0) if np.linalg.cond(M) < 1e12 else np.zeros(n_m)
    sol = root(f, np.concatenate([x_rel_guess, y0]), tol=1e-13)
    if np.max(np.abs(sol.fun)) > 1e-8:
        sm = root(lambda y: f(np.concatenate([x_rel_guess, y]))[n_rel:], y0, tol=1e-13)
        sol = root(f, np.concatenate([x_rel_guess, sm.x]), tol=1e-13)
    assert np.max(np.abs(sol.fun)) < 1e-8, f"{name} residual {np.max(np.abs(sol.fun))}"
    z = sol.x
    J = jac_num(f, z)
    A, B, C, D = J[:n_rel, :n_rel], J[:n_rel, n_rel:], J[n_rel:, :n_rel], J[n_rel:, n_rel:]
    ef = np.linalg.eigvals(J); ef = ef[np.argsort(ef.real)]
    if abs(np.linalg.det(D)) > 1e-10:
        er = np.linalg.eigvals(A - B @ np.linalg.solve(D, C)); er = er[np.argsort(er.real)]
        rd_r = int(np.sum(er.real < -1e-9))
    else:
        er = np.array([np.nan]); rd_r = -1
    rd_f = int(np.sum(ef.real < -1e-9))
    return z, rd_r, rd_f, er, ef, J, np.linalg.det(D)


def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: SCHUR-COMPLEMENT vs FULL STABILITY-MATRIX AUDIT & HOPF BIFURCATION")
    print("=" * 78)
    print("  [2a] Nf -> inf limit (6D):")
    for name, x0, exp_r, exp_f in [
        ("B^inf_2", [0.039812, -7.32668, 6.05216], 2, 3),
        ("C^inf_1", [-0.37351, 4.89039, -0.54978], 1, 4),
    ]:
        z, rd_r, rd_f, er, ef, _, detD = audit_system(name, beta_inf, x0, 3, 6)
        print(f"    {name:8s}: RD_red={rd_r} -> RD_full={rd_f} | det(D)={detD:+.3f} | eigs_full={np.round(ef, 4)}")
        assert rd_r == exp_r and rd_f == exp_f and detD < 0

    print("  [2b] Anomaly-free U(Nf)xU(Nf) (5D for Nf=2, 6D for Nf>=3):")
    af_checks = [
        (2, "~C^2",  [-0.20599, 1.33367, -1.88211], 1, 1),
        (2, "^C^2",  [-0.26318, 0.33093, +1.71728], 1, 1),
        (3, "~C^3",  [-0.38262, 0.59725, -0.62042], 1, 1),
        (4, "~C^4",  [-0.38129, 0.31042, -0.25480], 1, 3),
        (5, "~C^5",  [-0.36068, 0.19128, -0.12675], 1, 3),
        (6, "~C^6",  [-0.34848, 0.12934, -0.069536], 1, 3),
        (6, "C^6_1", [1.09084, -6.45942, 16.76628], 1, 4),
        (6, "B^6_2", [0.40276, -1.23414, 3.80527],  2, 3),
        (10, "~C^10", [-0.33641, 0.044669, -0.012667], 1, 3),
        (10, "C^10_1", [-0.43356, 0.048876, -0.082581], 1, 4),
        (20, "~C^20", [-0.33393, 0.011010, -0.0014253], 1, 3),
        (20, "C^20_1", [-0.38411, 0.012287, -0.030728], 1, 4),
        (50, "~C^50", [-0.33342, 0.0017556, -0.000088291], 1, 3),
        (50, "C^50_1", [-0.37509, 0.0019579, -0.011198], 1, 4),
    ]
    nf2_roots = {}
    for Nf, name, x0, exp_r, exp_f in af_checks:
        if Nf == 2:
            f = lambda z: beta_af([z[0], z[1], z[2], z[3], z[4], 0.0], 2)[:5]
            z, rd_r, rd_f, er, ef, _, detD = audit_system(name, f, x0, 3, 5)
            nf2_roots[name] = (z, rd_f, ef)
        else:
            f = lambda z, N=Nf: beta_af(z, N)
            z, rd_r, rd_f, er, ef, _, detD = audit_system(name, f, x0, 3, 6)
        cx = [e for e in ef if abs(e.imag) > 1e-4]
        status = "RETAINS RD_full=1 (U(Nf)^2)" if rd_f == 1 else f"UNSTABLE RD_full={rd_f}"
        print(f"    Nf={Nf:2d} {name:6s}: RD_red={rd_r} -> RD_full={rd_f} [{status}] | det(D)={detD:+.3e} | yt_red={er[0].real:+.4f}, yt_full={ef[0].real:+.4f} | cx={np.round(cx[0], 4) if cx else None}")
        assert rd_r == exp_r and rd_f == exp_f
        if name == "~C^3":
            assert abs(er[0].real - (-1.2064)) < 1e-3 and abs(ef[0].real - (-1.1181)) < 1e-3
            assert len(cx) == 2 and abs(cx[0].real - 0.3546) < 1e-3 and abs(abs(cx[0].imag) - 4.2880) < 1e-3

    # Exact Hopf bifurcation for ~C^{Nf}
    z3, _, _, _, _, _, _ = audit_system("~C^3", lambda z: beta_af(z, 3.0), [-0.38262, 0.59725, -0.62042], 3, 6)
    state = [z3]
    def hopf_re(nf_val):
        sol = root(lambda z: beta_af(z, nf_val), state[0], tol=1e-14)
        state[0] = sol.x
        ef = np.linalg.eigvals(jac_num(lambda z: beta_af(z, nf_val), sol.x))
        return [e for e in ef if abs(e.imag) > 0.1][0].real
    for nf_s in np.linspace(3.0, 4.0, 11): hopf_re(nf_s)
    nf_hopf = brentq(hopf_re, 3.3, 3.7, xtol=1e-12)
    print(f"  Exact Hopf bifurcation for ~C^{{Nf}}: N_f,Hopf = {nf_hopf:.8f}")
    assert abs(nf_hopf - 3.51446951) < 1e-6

    print("  [2c] Full anomalous SU(Nf)xSU(Nf) systems (Nf=2..6):")
    # Nf=2 12D (5D af + exact 7D linearized anomalous block from Nf_2.nb)
    for name, exp_an_rd in [("~C^2", 1), ("^C^2", 4)]:
        z5, rd_af, e_af = nf2_roots[name]
        J_an = nf2_anomalous_linear_jac(z5)
        e_an = np.linalg.eigvals(J_an); e_an = e_an[np.argsort(e_an.real)]
        rd_an = int(np.sum(e_an.real < -1e-9))
        rd_tot = rd_af + rd_an
        print(f"    {name+'(12D)':11s}: RD_red=2 -> RD_full={rd_tot} (af={rd_af}, anom={rd_an}) | anom_eigs[:4]={np.round(e_an[:4], 4)}")
        assert rd_an == exp_an_rd

    f6 = make_anomalous_func(6, ["betaM2","betaG1","betaG2","betaLAMBDA1","betaLAMBDA2","betaG3","betaA"], ["M2","G1","G2","LAMBDA1","LAMBDA2","G3","A"])
    f5 = make_anomalous_func(5, ["betaM2","betaG1","betaG2","betaA","betaLAMBDA1","betaLAMBDA2","betaG3"], ["M2","G1","G2","A","LAMBDA1","LAMBDA2","G3"])
    f4 = make_anomalous_func(4, ["betaM2","betaG1","betaG2","betaA","betaL1","betaL2","betaG3","betaB"], ["M2","G1","G2","A","LAMBDA1","LAMBDA2","G3","B"])
    f3 = make_anomalous_func(3, ["betaM2","betaG1","betaG2","betaA","betaB","betaLAMBDA1","betaLAMBDA2","betaG3","betaA2"], ["M2","G1","G2","A","B","LAMBDA1","LAMBDA2","G3","A2"])

    anom_checks = [
        ("C^6_1(7D)",  f6, [1.09084, -6.45942, 16.76628], 3, 7, 1, 5),
        ("~C^6(7D)",   f6, [-0.34848, 0.12934, -0.069536], 3, 7, 1, 3),
        ("~C^5(7D)",   f5, [-0.36068, 0.19128, -0.12675, 0.0], 4, 7, 1, 3),
        ("A^5_3(7D)",  f5, [-0.17023, 0.14387, -0.056313, -2.79735], 4, 7, 3, 3),
        ("~C^4(8D)",   f4, [-0.38129, 0.31042, -0.25480, 0.0], 4, 8, 2, 4),
        ("A^4_2(8D)",  f4, [-0.34949, 0.63992, -1.73326, -3.82052], 4, 8, 2, 3),
        ("~A^4_2(8D)", f4, [-0.40273, 0.21168, 0.17473, -0.73657], 4, 8, 2, 2),
        ("~C^3(9D)",   f3, [-0.38262, 0.59725, -0.62042, 0.0, 0.0], 5, 9, 2, 2),
        ("A^3_4(9D)",  f3, [-0.01786, 0.091631, -0.14148, -0.11900, 0.39087], 5, 9, 4, 5),
        ("A^3_1*(9D)", f3, [-0.41126, 0.73099, -0.88199, -0.46585, -0.91131], 5, 9, 1, 3),
        ("A^3_I(9D)",  f3, [0.37351, 1.99157, -6.25259, -4.06874, -2.18673], 5, 9, 2, 4),
        ("A^3_II(9D)", f3, [-0.032418, 1.30564, -2.77284, -1.51808, -2.58886], 5, 9, 3, 4),
        ("A^3_III(9D)",f3, [0.28064, 1.31444, -5.19186, -2.87708, -1.04123], 5, 9, 3, 5),
        ("A^3_IV(9D)", f3, [0.020235, -0.024330, -0.13143, -0.12344, 0.45727], 5, 9, 4, 6),
        ("A^3_V(9D)",  f3, [-0.028401, 0.095684, -0.051203, -0.11338, 0.37701], 5, 9, 4, 4),
    ]
    saved = {}
    for name, fn, x0, nr, nt, exp_r, exp_f in anom_checks:
        z, rd_r, rd_f, er, ef, J, detD = audit_system(name, fn, x0, nr, nt)
        print(f"    {name:11s}: RD_red={rd_r} -> RD_full={rd_f} | det(D)={detD:+.3e} | eigs_full[:3]={np.round(ef[:3], 4)}")
        assert rd_r == exp_r and rd_f == exp_f
        saved[name] = (fn, z, J)
    return saved


# =============================================================================
# SECTION 3: EXACT ANALYTICAL LARGE-Nf THEOREM FOR ~C^{Nf}
# =============================================================================
def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: EXACT ANALYTICAL LARGE-Nf THEOREM FOR ~C^{Nf}")
    print("=" * 78)
    u = np.array([-1/3, 4*PI2/9, -10*PI2/9, 64*PI2**2/243, -8*PI2**2/81, 8*PI2**2/243])
    for N in [10, 50, 200, 1000]:
        Nf = float(N)
        def b_res(uv):
            g = np.array([uv[0], uv[1]/Nf**2, uv[2]/Nf**3, uv[3]/Nf**4, uv[4]/Nf**3, uv[5]/Nf**2])
            b = beta_af(g, Nf)
            return np.array([b[0], b[1]*Nf**2, b[2]*Nf**3, b[3]*Nf**4, b[4]*Nf**5, b[5]*Nf**4])
        sol = root(b_res, u, tol=1e-12)
        assert np.max(np.abs(sol.fun)) < 1e-8
        u = sol.x
        def flow_u(uv):
            g = np.array([uv[0], uv[1]/Nf**2, uv[2]/Nf**3, uv[3]/Nf**4, uv[4]/Nf**3, uv[5]/Nf**2])
            b = beta_af(g, Nf)
            return np.array([b[0], b[1]*Nf**2, b[2]*Nf**3, b[3]*Nf**4, b[4]*Nf**3, b[5]*Nf**2])
        ef = np.linalg.eigvals(jac_num(flow_u, u, eps=1e-6))
        cx = [e for e in ef if abs(e.imag) > 1e-10][0]
        delta_pi4 = (u[4] + 3.0 * u[5]) * (Nf ** 2) / (PI2 ** 2)
        print(f"  N={N:4d}: G1/pi^2={u[1]/PI2:.6f} (4/9), G2/pi^2={u[2]/PI2:+.6f} (-10/9), "
              f"L1/pi^4={u[3]/PI2**2:.6f} (64/243), G3/pi^4={u[5]/PI2**2:.6f} (8/243), "
              f"Delta/pi^4={delta_pi4:.5f} (184/81)")
        print(f"          N^2*Re(lam_+-)={Nf**2*cx.real:+.6f} (-15), (N*Im)^2={(Nf*abs(cx.imag))**2:.6f} (60)")
    assert abs(u[1]/PI2 - 4/9) < 1e-5
    assert abs(u[2]/PI2 - (-10/9)) < 1e-4
    assert abs(u[3]/PI2**2 - 64/243) < 1e-5
    assert abs(u[5]/PI2**2 - 8/243) < 1e-5
    assert abs((u[4] + 3.0*u[5])*1e6/PI2**2 - 184/81) < 1e-3
    assert abs(1e6*cx.real - (-15.0)) < 1e-2
    assert abs((1e3*abs(cx.imag))**2 - 60.0) < 1e-2


# =============================================================================
# SECTION 4: DIRECT IR RG-FLOW ODE VERIFICATION OF COMPLEX INSTABILITY
# (Negative adjoint mass at the truncated critical potential is explicitly
#  dropped as a ground for exclusion; only dynamical RG runaway is asserted.)
# =============================================================================
def run_section_4(saved):
    print("\n" + "=" * 78)
    print("SECTION 4: DIRECT IR RG-FLOW ODE VERIFICATION OF COMPLEX INSTABILITY")
    print("=" * 78)
    for label in ["~C^5(7D)", "A^3_1*(9D)"]:
        fn, z_star, J_star = saved[label]
        evals, evecs = np.linalg.eig(J_star)
        cx_i = [i for i, e in enumerate(evals) if e.real < -1e-6 and abs(e.imag) > 0.1][0]
        v_sp = evecs[:, cx_i].real; v_sp /= np.linalg.norm(v_sp)
        Le, Lv = np.linalg.eig(J_star.T)
        real_rel = [i for i, e in enumerate(Le) if e.real < -1e-6 and abs(e.imag) < 1e-6]
        max_ov = max(abs(np.dot(Lv[:, i].real, v_sp)) for i in real_rel)
        def ev_div(t, z): return 1.0 - np.linalg.norm(z - z_star)
        ev_div.terminal = True
        sol = solve_ivp(lambda t, z: fn(z), [0.0, -50.0], z_star + 1e-4 * v_sp,
                        method="Radau", rtol=1e-10, atol=1e-12, events=ev_div)
        dist = np.linalg.norm(sol.y - z_star[:, None], axis=0)
        flips = int(np.sum(np.diff(np.sign((sol.y - z_star[:, None]).T @ v_sp)) != 0))
        print(f"  IR ODE {label:10s}: real-rel overlap={max_ov:.2e}, escaped ||dz||=1e-4 -> {dist[-1]:.4f} at t={sol.t[-1]:.3f} ({flips} half-turns)")
        assert max_ov < 1e-12 and dist[-1] > 0.99 and flips >= 5


# =============================================================================
# SECTION 5: O(phi^8) CONTINUATION PATHS & FULL-SYSTEM INVESTIGATION (INCL. I4)
# =============================================================================
def _section5_fold_worker(target):
    Nf, name, x0, exp_ac = target
    sys_k = build_phi0_system(Nf, K=4)
    nc = len(sys_k["mons"]); n_lo = 5 if Nf == 2 else 6; n4 = nc - n_lo
    b_lo = lambda z_lo: beta_phi0_raw(np.concatenate([z_lo, np.zeros(n4)]), sys_k)[:n_lo]
    g_lo, *_ = audit_system(name, b_lo, x0, 3, n_lo)
    g_z4 = np.concatenate([g_lo, np.zeros(n4)])
    b4_0 = beta_phi0_raw(g_z4, sys_k)[n_lo:]
    M4 = np.column_stack([beta_phi0_raw(g_z4 + np.eye(nc)[n_lo + j], sys_k)[n_lo:] - b4_0 for j in range(n4)])
    g_cur = np.concatenate([g_lo, np.linalg.solve(M4, -b4_0)])
    assert np.max(np.abs(beta_phi0_homotopy(g_cur, sys_k, 0.0))) < 1e-10
    alpha = 0.0; da = 0.02; g_prev = None; a_prev = None
    while alpha < 1.0 and da > 1e-6:
        a_try = min(1.0, alpha + da)
        g_pred = g_cur + (g_cur - g_prev) * (a_try - alpha) / (alpha - a_prev) if (g_prev is not None and abs(alpha - a_prev) > 1e-12) else g_cur.copy()
        sol = root(lambda z: beta_phi0_homotopy(z, sys_k, a_try), g_pred, tol=1e-12)
        if np.max(np.abs(sol.fun)) < 1e-8 and np.linalg.norm(sol.x[:3] - g_cur[:3]) < 0.2 and abs(sol.x[2]) > 1e-5:
            g_prev, a_prev = g_cur, alpha; g_cur, alpha = sol.x, a_try
        else:
            da *= 0.5
    min_eig = np.min(np.abs(np.linalg.eigvals(jac_num(lambda z: beta_phi0_homotopy(z, sys_k, alpha), g_cur, eps=1e-6))))
    return Nf, name, nc, alpha, min_eig, exp_ac


def _section5_search_worker(args):
    Nf, seed, n_starts = args
    sys_k = build_phi0_system(Nf, K=4)
    nc = len(sys_k["mons"]); n_lo = 5 if Nf == 2 else 6; n4 = nc - n_lo
    rng = np.random.default_rng(seed)

    def f_full(g):
        if 1.0 + g[0] <= 1e-3:
            return np.full(nc, 1e6)
        return beta_phi0_raw(g, sys_k)

    def init_g4(g_lo):
        g_z = np.concatenate([g_lo, np.zeros(n4)])
        b4_0 = beta_phi0_raw(g_z, sys_k)[n_lo:]
        M4 = np.column_stack([beta_phi0_raw(g_z + np.eye(nc)[n_lo + j], sys_k)[n_lo:] - b4_0 for j in range(n4)])
        if np.linalg.cond(M4) > 1e10:
            return np.zeros(n4)
        return np.clip(np.linalg.solve(M4, -b4_0), -50.0, 50.0)

    found = []
    scale = 1.0 / (Nf ** 2)
    for i in range(n_starts):
        mode = i % 4
        if mode == 0:
            m2 = rng.uniform(-0.70, 0.25)
            g1 = rng.uniform(-1.5, 6.0) * max(scale, 0.05)
            g2 = rng.uniform(-6.0, 6.0) * max(scale, 0.05)
            rest = rng.normal(0, 1.0, n_lo - 3) * max(scale, 0.05)
        elif mode == 1:
            m2 = rng.uniform(-0.55, -0.10)
            g1 = rng.uniform(0.0, 12.0) / (Nf ** 2)
            g2 = rng.uniform(-20.0, 20.0) / (Nf ** 2)
            rest = rng.normal(0, 2.0, n_lo - 3) / (Nf ** 2)
        elif mode == 2:
            m2 = rng.uniform(-0.80, 0.80)
            g1 = rng.normal(0, 2.0)
            g2 = rng.normal(0, 3.0)
            rest = rng.normal(0, 3.0, n_lo - 3)
        else:
            m2 = rng.uniform(-0.50, -0.15)
            g1 = rng.uniform(0.02, 2.0)
            g2 = rng.uniform(-3.0, 3.0)
            rest = rng.normal(0, 1.0, n_lo - 3)
        g_lo0 = np.concatenate([[m2, g1, g2], rest])
        g0 = np.concatenate([g_lo0, init_g4(g_lo0)])
        sol = root(f_full, g0, method="hybr", tol=1e-10, options={"maxfev": 250})
        if np.max(np.abs(sol.fun)) < 1e-8 and 1.0 + sol.x[0] > 1e-3 and np.linalg.norm(sol.x) > 1e-5:
            sol2 = root(f_full, sol.x, method="hybr", tol=1e-13)
            if np.max(np.abs(sol2.fun)) < 1e-10 and 1.0 + sol2.x[0] > 1e-3 and np.linalg.norm(sol2.x) > 1e-5:
                found.append(sol2.x)
    return Nf, found


def run_section_5():
    print("\n" + "=" * 78)
    print("SECTION 5: O(phi^8) CONTINUATION PATHS & FULL-SYSTEM INVESTIGATION (INCL. I4)")
    print("=" * 78)
    # 5a. Control O(2Nf^2) continuation
    for Nf in [2, 3, 4, 5, 6]:
        N = 2 * Nf * Nf
        def b_on(c, alpha):
            def eb(cv):
                up = np.array([(k + 1) * cv[k] for k in range(4)] + [0.0])
                upp = np.array([(k + 2) * (k + 1) * cv[k + 1] for k in range(3)] + [0.0, 0.0])
                wp = up.copy(); wp[0] += 1.0
                ws = up.copy(); ws[0] += 1.0; ws[1:] += 2.0 * upp[:-1]
                tr = (1.0 / (6.0 * PI2)) * ((N - 1.0) * ps_inv(wp) + ps_inv(ws))
                return (-3.0 + np.arange(1, 5)) * cv + tr[1:5]
            bf = eb(c); bl = eb(np.array([c[0], c[1], c[2], 0.0]))
            out = bf.copy(); out[:3] = (1.0 - alpha) * bl[:3] + alpha * bf[:3]
            return out
        c_cur = np.array([-0.27094, 0.85280, 1.0, 1.0]) if Nf == 2 else np.array([-0.31, 4.386/(N/2), 19.2/(N/2)**2, 0.05])
        c_cur = root(lambda c: b_on(c, 0.0), c_cur, tol=1e-13).x
        for a in np.linspace(0.0, 1.0, 21):
            sol = root(lambda c: b_on(c, a), c_cur, tol=1e-13)
            assert np.max(np.abs(sol.fun)) < 1e-10
            c_cur = sol.x
        print(f"  Control O({N:2d}): survives smoothly alpha=0 -> 1 (m2={c_cur[0]:+.5f}, g4={c_cur[3]:+.5f})")

    # 5b. Loss of tracked branches along the alpha in [0,1] feedback homotopy path
    targets = [
        (2, "~C^2", [-0.20599, 1.33367, -1.88211], 0.1845),
        (2, "^C^2", [-0.26318, 0.33093, +1.71728], 0.0843),
        (3, "~C^3", [-0.38262, 0.59725, -0.62042], 0.0492),
        (4, "~C^4", [-0.38129, 0.31042, -0.25480], 0.0324),
        (5, "~C^5", [-0.36068, 0.19128, -0.12675], 0.0488),
        (6, "~C^6", [-0.34848, 0.12934, -0.069536], 0.0782),
    ]
    print("  Feedback homotopy path (branch fold/loss along this path):")
    for Nf, name, nc, alpha, min_eig, exp_ac in _run_parallel(_section5_fold_worker, targets, max_workers=6):
        print(f"    Nf={Nf} {name:5s} ({nc:2d}c): branch folds/terminates at alpha_c = {alpha:.5f} (min|eig|={min_eig:.4f})")
        assert abs(alpha - exp_ac) < 0.002 and min_eig < 0.03

    # 5c. Direct verification of disconnected g2 < 0 branches in full O(phi^8) (alpha=1) at Nf=5, 6
    print("  Full O(phi^8) (alpha=1) disconnected g2<0 branches at Nf=5, 6 (both RD_full = 3):")
    disc_seeds = [
        (5, [-0.37174, 0.21268, -0.24689, 0.02675, 0.12866, 0.04473, -0.02325, 0.09822, -0.60379, 0.08218, 0.62228], 0.1828),
        (6, [-0.37082, 0.13982, -0.14174, 0.01328, 0.05118, 0.01644, -0.00394, 0.02219, -0.12274, 0.01515, 0.15956], 0.0323),
    ]
    for Nf, g_init, exp_amin in disc_seeds:
        sys_k = build_phi0_system(Nf, K=4)
        sol = root(lambda g: beta_phi0_raw(g, sys_k), np.array(g_init), tol=1e-13)
        assert np.max(np.abs(sol.fun)) < 1e-11
        g_star = sol.x
        J = jac_num(lambda g: beta_phi0_raw(g, sys_k), g_star)
        ef = np.linalg.eigvals(J); ef = ef[np.argsort(ef.real)]
        rd = int(np.sum(ef.real < -1e-7))
        # Trace backward alpha=1 -> 0 to confirm it is disconnected from alpha=0 along the feedback path
        g_cur = g_star.copy(); alpha = 1.0; da = 0.02; g_prev = None; a_prev = None
        while alpha > 0.0 and da > 1e-5:
            a_try = max(0.0, alpha - da)
            g_pred = g_cur + (g_cur - g_prev)*(a_try - alpha)/(alpha - a_prev) if (g_prev is not None and abs(alpha - a_prev) > 1e-12) else g_cur.copy()
            s_b = root(lambda g: beta_phi0_homotopy(g, sys_k, a_try), g_pred, tol=1e-12)
            if np.max(np.abs(s_b.fun)) < 1e-8 and np.linalg.norm(s_b.x[:3] - g_cur[:3]) < 0.2:
                g_prev, a_prev = g_cur, alpha; g_cur, alpha = s_b.x, a_try
            else:
                da *= 0.5
        print(f"    Nf={Nf} (11c): m2={g_star[0]:+.5f}, g1={g_star[1]:+.5f}, g2={g_star[2]:+.5f} | RD_full={rd} | eigs[:3]={np.round(ef[:3], 4)} | backward alpha_min={alpha:.4f}")
        assert rd == 3 and abs(alpha - exp_amin) < 0.005

    # 5d. Deterministic multi-start search on full O(phi^8) (alpha=1) across Nf=2..6
    print("  Deterministic multi-start search on full O(phi^8) (alpha=1, 400 starts/Nf):")
    search_tasks = [(Nf, 300000 * Nf + c, 100) for Nf in [2, 3, 4, 5, 6] for c in range(4)]
    by_nf = {Nf: [] for Nf in [2, 3, 4, 5, 6]}
    for Nf, fnd in _run_parallel(_section5_search_worker, search_tasks, max_workers=10):
        by_nf[Nf].extend(fnd)
    for Nf in [2, 3, 4, 5, 6]:
        sys_k = build_phi0_system(Nf, K=4)
        uniq = []
        for g in by_nf[Nf]:
            if not any(np.linalg.norm(g - u) < 1e-3 * (1.0 + np.linalg.norm(u)) for u in uniq):
                uniq.append(g)
        rds = []
        for g in uniq:
            ef = np.linalg.eigvals(jac_num(lambda z: beta_phi0_raw(z, sys_k), g))
            rds.append(int(np.sum(ef.real < -1e-7)))
        min_rd = min(rds) if rds else -1
        print(f"    Nf={Nf}: {len(by_nf[Nf]):3d} converged hits -> {len(uniq):2d} unique nontrivial FPs, min(RD_full) = {min_rd} (zero RD_full=1 found)")
        assert min_rd >= 2


def _section6_worker(task):
    m, K, eta_mode = task
    return task, track_n_plus_fast(m, K, eta_mode)


def _section6_rm_search_worker(args):
    m, K, eta_mode, n_starts, seed = args
    sys_k = build_running_min_system(m, K)
    nc = len(sys_k["mons"])
    rng = np.random.default_rng(seed)
    uniq = []
    for i in range(n_starts):
        kap0 = 10.0 ** rng.uniform(-1.8, 0.4)
        g1 = rng.uniform(0.05, 4.0) / max(kap0, 0.1)
        g2 = rng.uniform(0.05, 4.0) * m / max(kap0, 0.1) if (i % 3 != 0) else rng.uniform(-0.5, 4.0)
        v0 = np.zeros(1 + nc)
        v0[0], v0[1], v0[2] = kap0, g1, g2
        if nc > 2:
            v0[3:] = rng.normal(0, 0.3, nc - 2)
        ok, v, eta = solve_rm_fp(float(m), sys_k, v0, eta_mode, tol=1e-10, maxfev=250)
        if ok and v[0] > 1e-5 and (1.0 + 4.0 * v[0] * v[1]) > 0.05 and (1.0 + 4.0 * v[0] * v[2] / m) > 0.05:
            if not any(np.linalg.norm(v - u[0]) < 1e-3 * (1.0 + np.linalg.norm(u[0])) for u in uniq):
                uniq.append((v, eta))
    rds = []
    for v, eta in uniq:
        ef = np.linalg.eigvals(jac_num(lambda z: running_min_beta(z, float(m), sys_k, eta_mode)[0], v, eps=1e-6))
        rds.append(int(np.sum(ef.real < -1e-6)))
    return m, eta_mode, len(uniq), min(rds) if rds else -1


# =============================================================================
# SECTION 6: RUNNING-MINIMUM NONPERTURBATIVE FRG (LPA & LPA') FOR U(m) x U(n)
# =============================================================================
def run_section_6():
    print("\n" + "=" * 78)
    print("SECTION 6: RUNNING-MINIMUM NONPERTURBATIVE 3D FRG (LPA & LPA') FOR U(m)xU(n)")
    print("=" * 78)
    # 6a. 2D quadrature check of the d=3 Litim bubble integral
    wi, wj, P = 0.37, 0.0, 1e-4
    def integrand(u, r):
        qp2 = r*r + P*P + 2.0*r*P*u
        if qp2 <= 1.0: return 0.0
        return (r*r / (4.0 * PI2)) * (2.0 / (1.0 + wi)**2) * (1.0 / (qp2 + wj) - 1.0 / (1.0 + wj))
    val, _ = dblquad(integrand, 1.0 - P, 1.0,
                     lambda r: (1.0 - r*r - P*P) / (2.0 * r * P),
                     lambda r: 1.0, epsabs=1e-13, epsrel=1e-11)
    exact_bub = -1.0 / (6.0 * PI2 * (1.0 + wi)**2 * (1.0 + wj)**2)
    rel_bub = abs(val / (P * P) - exact_bub) / abs(exact_bub)
    print(f"  2D quadrature Litim bubble check (P=1e-4): rel_err = {rel_bub:.2e}")
    assert rel_bub < 1e-4

    # 6b. 8-point finite-difference verification of Goldstone eta coefficients for m=2, 3, 4
    kap_t, g1_t, g2_t = 0.45, 0.73, 1.15
    for m in [2, 3, 4]:
        n = m + 1
        Phi0 = np.zeros((m, n), dtype=complex)
        for a in range(m): Phi0[a, a] = np.sqrt(kap_t / m)
        def V_m(Phi):
            M = Phi @ Phi.conj().T; I1 = np.trace(M).real; Mh = M - (I1 / m) * np.eye(m)
            return g1_t * (I1 - kap_t)**2 + g2_t * np.trace(Mh @ Mh).real
        H_basis = [np.pad(np.eye(m, dtype=complex) / np.sqrt(2.0 * m), ((0, 0), (0, n - m)))]
        for k in range(1, m):
            D = np.zeros((m, m), dtype=complex); D[:k, :k] = np.eye(k); D[k, k] = -k
            D /= np.sqrt(2.0 * np.trace(D @ D).real)
            H_basis.append(np.pad(D, ((0, 0), (0, n - m))))
        for a in range(m):
            for b in range(a + 1, m):
                S = np.zeros((m, m), dtype=complex); S[a, b] = S[b, a] = 0.5
                A = np.zeros((m, m), dtype=complex); A[a, b] = -0.5j; A[b, a] = 0.5j
                H_basis.append(np.pad(S, ((0, 0), (0, n - m))))
                H_basis.append(np.pad(A, ((0, 0), (0, n - m))))
        G_basis = [1j * h for h in H_basis]
        for a in range(m):
            for b in range(m, n):
                W1 = np.zeros((m, n), dtype=complex); W1[a, b] = 1.0 / np.sqrt(2.0)
                W2 = np.zeros((m, n), dtype=complex); W2[a, b] = 1j / np.sqrt(2.0)
                G_basis.extend([W1, W2])
        ALL = H_basis + G_basis
        eps = 1e-3
        m2_all = np.array([(V_m(Phi0 + eps*E) - 2*V_m(Phi0) + V_m(Phi0 - eps*E)) / eps**2 for E in ALL])
        def d3(E1, E2, E3):
            tot = 0.0
            for s1 in (-1, 1):
                for s2 in (-1, 1):
                    for s3 in (-1, 1):
                        tot += s1 * s2 * s3 * V_m(Phi0 + eps*(s1*E1 + s2*E2 + s3*E3))
            return tot / (8.0 * eps**3)
        for label, g_idx, cm_exp in [("pi0", m*m, (m*m - 1.0)/(m*m)), ("W", 2*m*m, (m*m - 1.0)/(m*m)), ("adj", m*m + 1, (m*m - 2.0)/(2.0*m*m))]:
            s0 = 0.0; sa = 0.0
            for i in range(len(ALL)):
                for j in range(len(ALL)):
                    if (i < m*m) == (j < m*m): continue
                    v3 = d3(ALL[g_idx], ALL[i], ALL[j])
                    if abs(v3) < 1e-8: continue
                    term = (v3 ** 2) / ((1.0 + m2_all[i])**2 * (1.0 + m2_all[j])**2)
                    if i == 0 or j == 0: s0 += term
                    else: sa += term
            c1 = s0 / (16.0 * kap_t * g1_t**2 / (1.0 + 4.0*kap_t*g1_t)**2)
            cm = sa / (16.0 * kap_t * g2_t**2 / (1.0 + 4.0*kap_t*g2_t/m)**2)
            assert abs(c1 - 1.0) < 1e-4 and abs(cm - cm_exp) < 1e-4
    print("  8-point matrix finite-difference check of Goldstone eta vertices (m=2,3,4): PASS (<1e-4)")

    # 6c. Benchmark O(1) Litim LPA' eta = 0.044260
    K_b = 6
    fact = np.array([float(np.prod(np.arange(1, j + 1))) for j in range(K_b + 2)])
    def res_o1(v):
        kap = v[0]; us = np.zeros(K_b + 1); us[2:] = v[1:]
        up = np.array([us[j + 1] / fact[j] if j + 1 <= K_b else 0.0 for j in range(K_b + 1)])
        upp = np.array([us[j + 2] / fact[j] if j + 2 <= K_b else 0.0 for j in range(K_b + 1)])
        ws = up.copy(); ws[0] += 1.0; ws += 2.0 * kap * upp; ws[1:] += 2.0 * upp[:-1]
        eta = (2.0 / (3.0 * PI2)) * kap * us[2] ** 2 / (1.0 + 2.0 * kap * us[2]) ** 2
        ft = (1.0 / (6.0 * PI2)) * (1.0 - eta / 5.0) * ps_inv(ws)
        u_ser = np.array([us[k] / fact[k] for k in range(K_b + 1)])
        dt_u = -3.0 * u_ser + (1.0 + eta) * kap * up + ft
        dt_u[1:] += (1.0 + eta) * up[:-1]
        return dt_u[1:K_b + 1] * fact[1:K_b + 1]
    s_o1 = root(res_o1, [0.03, 6.0, 0, 0, 0, 0], tol=1e-13)
    eta_o1 = (2.0 / (3.0 * PI2)) * s_o1.x[0] * s_o1.x[1] ** 2 / (1.0 + 2.0 * s_o1.x[0] * s_o1.x[1]) ** 2
    print(f"  Benchmark O(1) Litim LPA': eta = {eta_o1:.6f} (Goldstone formula check)")
    assert abs(eta_o1 - 0.04426) < 2e-4

    # 6d. Benchmark O(18) convergence K = 2..5
    for K in [2, 3, 4, 5]:
        sys3 = build_running_min_system(3, K)
        v0 = np.zeros(1 + len(sys3["mons"])); v0[0] = 0.305; v0[1] = 0.78
        ok, vs, _ = solve_rm_fp(3.0, sys3, v0, "none")
        assert ok
        eigs = np.sort(np.linalg.eigvals(jac_num(lambda z: running_min_beta(z, 3.0, sys3, "none")[0], vs)).real)
        print(f"  Benchmark O(18) K={K} ({len(vs):2d}c): kap={vs[0]:.6f}, nu={-1/eigs[0]:.5f}, w1={eigs[2]:.4f}")
        if K == 5: assert abs(-1 / eigs[0] - 0.95610) < 5e-4

    # 6e. Full critical curve n^+(m, d=3) for m = 2..6 vs 6-loop eps-exp (2104.12195)
    tasks = [
        (3, 5, "singlet"), (3, 5, "none"), (6, 4, "singlet"), (6, 4, "none"),
        (5, 4, "singlet"), (5, 4, "none"), (2, 5, "singlet"), (2, 5, "none"),
        (4, 4, "singlet"), (4, 4, "none"), (3, 4, "adjoint"), (3, 4, "singlet"),
        (3, 4, "none"), (6, 3, "singlet"), (6, 3, "none"), (5, 3, "singlet"),
        (5, 3, "none"), (4, 3, "singlet"), (4, 3, "none"), (2, 4, "singlet"),
        (2, 4, "none"), (3, 3, "singlet"), (3, 3, "none"), (2, 3, "singlet"), (2, 3, "none"),
    ]
    res = dict(_run_parallel(_section6_worker, tasks, max_workers=8))

    eps6 = {2: 4.373, 3: 7.230, 4: 10.012, 5: 12.74, 6: 15.44}
    print("  U(m) x U(n) critical curve n^+(m, d=3) [LPA (eta=0) & canonical LPA' (eta_pi0=eta_W)]:")
    for m in [2, 3, 4, 5, 6]:
        nc_lpa3, _, _, _ = res[(m, 3, "none")]
        nc_lpa4, _, _, _ = res[(m, 4, "none")]
        nc_lp3, eta3, _, _ = res[(m, 3, "singlet")]
        nc_lp4, eta4, _, _ = res[(m, 4, "singlet")]
        if m in (2, 3):
            nc_lpa5, _, _, _ = res[(m, 5, "none")]
            nc_lp5, eta5, _, _ = res[(m, 5, "singlet")]
            ratio = nc_lp5 / eps6[m]
            print(f"    m={m}: LPA(K=3,4,5)=({nc_lpa3:.4f}, {nc_lpa4:.4f}, {nc_lpa5:.4f}) "
                  f"| LPA'(K=3,4,5)=({nc_lp3:.4f}, {nc_lp4:.4f}, {nc_lp5:.4f}) "
                  f"| eta*(K=5)={eta5:.4f} | 6-loop eps={eps6[m]:.3f} (ratio={ratio:.3f})", flush=True)
            if m == 2:
                assert abs(nc_lpa5 - 3.5607) < 0.005 and abs(nc_lp5 - 4.1179) < 0.005
            else:
                assert abs(nc_lpa5 - 5.8490) < 0.005 and abs(nc_lp5 - 6.7848) < 0.005
        else:
            ratio = nc_lp4 / eps6[m]
            print(f"    m={m}: LPA(K=3,4)=({nc_lpa3:.4f}, {nc_lpa4:.4f}) "
                  f"| LPA'(K=3,4)=({nc_lp3:.4f}, {nc_lp4:.4f}) "
                  f"| eta*(K=4)={eta4:.4f} | 6-loop eps={eps6[m]:.3f} (ratio={ratio:.3f})", flush=True)
        assert nc_lpa4 > 1.75 * m and nc_lp4 > 2.0 * m
        assert 0.90 < ratio < 0.96
    nc_adj3, eta_adj3, _, _ = res[(3, 4, "adjoint")]
    print(f"    Sensitivity check m=3 K=4 (eta_adj={eta_adj3:.4f}): n^+(3) = {nc_adj3:.4f}")
    assert 6.20 < nc_adj3 < 6.40

    # 6f. Deterministic multi-start search at m=n=2,3,4,5 (K=4, LPA & LPA')
    print("  Running-minimum K=4 multi-start search at m=n=2,3,4,5 (LPA & LPA'):")
    rm_tasks = [(m, 4, mode, 60, 9000 + 10 * m + (0 if mode == "none" else 1))
                for m in [2, 3, 4, 5] for mode in ["none", "singlet"]]
    for m, mode, n_uniq, min_rd in _run_parallel(_section6_rm_search_worker, rm_tasks, max_workers=8):
        print(f"    m=n={m} ({mode:7s}): {n_uniq:2d} unique physical FPs found, min(RD) = {min_rd} (zero RD=1 found)")
        assert min_rd >= 2


# =============================================================================
# SECTIONS 7 & 8: CONVEX-TANGENT THEOREM + WILSON-CLOVER SENSITIVITY & STAGGERED
# =============================================================================
def run_sections_7_8():
    print("\n" + "=" * 78)
    print("SECTION 7: EXACT CONVEX-TANGENT / ELASTICITY THEOREM")
    print("=" * 78)
    def thresholds(gamma, p):
        den = gamma * (p + 1) - 1.0
        u_tan = (1.0 - gamma) / den if den > 0 else np.inf
        mr = 1.0 - 1.0 / (gamma * (p + 1))
        A = gamma * (p + 1) ** 2 - (p + 1); B = 2 * gamma * (p + 1) - (p + 2) + p ** 2; C = gamma - 1.0
        u_infl = (-B + np.sqrt(B * B - 4 * A * C)) / (2 * A) if A > 0 else np.inf
        return u_infl, u_tan, mr

    for label, gam, p, exp_ut in [
        ("CPS Wilson proxy (a m_PS)^(4/5), O(a)  ", 4/5, 1, 1/3),
        ("CPS Wilson proxy (a m_PS)^(4/5), O(a^2)", 4/5, 2, 1/7),
        ("Bare quark mass  (a m_q)^(2/5),  O(a)  ", 2/5, 1, np.inf),
        ("Bare quark mass  (a m_q)^(2/5),  O(a^2)", 2/5, 2, 3.0),
        ("Bare quark mass  (a m_q)^(2/5),  O(a^4)", 2/5, 4, 0.6),
    ]:
        ui, ut, mr = thresholds(gam, p)
        print(f"  {label}: u_infl={ui:6.4f}, u_tan={ut:6.4f}, max(a_app/a)={mr:+.4f}")
        if np.isfinite(exp_ut): assert abs(ut - exp_ut) < 1e-12
        else: assert np.isinf(ut)

    print("\n" + "=" * 78)
    print("SECTION 8: WILSON-CLOVER Nf=3 SENSITIVITY ANALYSIS & STAGGERED ELASTICITIES")
    print("=" * 78)
    kc_table = np.array([
        [1.60, 0.1467630, 0.0000360,  7.61, 0.17, 0.7064, 0.0013],
        [1.65, 0.1450000, 0.0000290,  7.60, 0.11, 0.7409, 0.0012],
        [1.70, 0.1424880, 0.0000220, 11.02, 0.25, 0.8360, 0.0026],
        [1.73, 0.1411461, 0.0000064, 15.62, 0.34, 0.9944, 0.0042],
        [1.75, 0.1405835, 0.0000088, 10.55, 0.25, 1.0504, 0.0041],
        [1.76, 0.1402760, 0.0000170, 10.56, 0.62, 1.1090, 0.0120],
        [1.77, 0.1400313, 0.0000072,  9.00, 0.27, 1.1814, 0.0069],
        [1.78, 0.1397915, 0.0000029,  8.12, 0.23, 1.2380, 0.0043],
        [1.79, 0.1395550, 0.0000130,  6.52, 0.52, 1.2870, 0.0110],
        [1.80, 0.1393740, 0.0000140,  5.02, 0.34, 1.3353, 0.0082],
        [1.81, 0.1391557, 0.0000099,  4.98, 0.29, 1.3673, 0.0062],
    ])
    cep_data = np.array([
        [ 4, 1.60990, 0.00170, 0.1430048, 0.0000013, -0.0430, 0.6545, 0.0024, 0.16409, 0.00013, 0.9970, 0.0030],
        [ 6, 1.72462, 0.00040, 0.1406334, 0.0000014, -0.0370, 0.5282, 0.0012, 0.13328, 0.00023, 0.6605, 0.0011],
        [ 8, 1.74953, 0.00033, 0.1402512, 0.0000010, -0.0292, 0.3977, 0.0019, 0.11845, 0.00020, 0.4196, 0.0020],
        [10, 1.77545, 0.00053, 0.1397274, 0.0000017, -0.0241, 0.3023, 0.0017, 0.11154, 0.00026, 0.2711, 0.0017],
        [12, 1.81050, 0.00400, 0.1390230, 0.0000016, -0.0203, 0.2287, 0.0057, 0.10900, 0.00100, 0.1749, 0.0055],
    ])
    mps_over_T = np.array([3.987, 3.9630, 3.357, 2.711, 2.099])
    mps_over_Te = np.array([0.012, 0.0063, 0.016, 0.017, 0.066])

    # GMOR slope decomposition: b0(beta) * a1(beta) = sqrt(t0)*B0_R * Z_m^VWI(beta) + O(a)
    b0a1_173 = kc_table[3, 5] * kc_table[3, 3]
    b0a1_181 = kc_table[-1, 5] * kc_table[-1, 3]
    a_ratio = kc_table[-1, 5] / kc_table[3, 5]
    zm_ratio = b0a1_173 / b0a1_181
    print(f"  GMOR slope decomposition (beta=1.73 -> 1.81): a1 drops {kc_table[3,3]/kc_table[-1,3]:.2f}x = "
          f"(a/sqrt(t0) drops {a_ratio:.3f}x) * (b0*a1 ~ sqrt(t0)*B0*Z_m^VWI drops {zm_ratio:.2f}x: {b0a1_173:.2f} -> {b0a1_181:.2f})")
    assert abs(zm_ratio - 2.281) < 0.01

    rng = np.random.default_rng(20261228)
    N_mc = 10000
    betas_k, kcs_k, kces_k = kc_table[:, 0], kc_table[:, 1], kc_table[:, 2]
    kc_mc = kcs_k[None, :] + rng.normal(0, 1, (N_mc, len(betas_k))) * kces_k[None, :]
    d_beta = rng.normal(0, 1, (N_mc, 5)) * cep_data[:, 2][None, :]
    d_kap = rng.normal(0, 1, (N_mc, 5)) * cep_data[:, 4][None, :]
    t0T_mc = cep_data[:, 8][None, :] + rng.normal(0, 1, (N_mc, 5)) * cep_data[:, 9][None, :]

    def run_mc(kind):
        def mk(y):
            if kind == "pchip": return PchipInterpolator(betas_k, y, extrapolate=True)
            if kind == "cubic": return CubicSpline(betas_k, y, extrapolate=True)
            slope_hi = (y[-1] - y[-2]) / (betas_k[-1] - betas_k[-2])
            return lambda x: np.where(x > betas_k[-1], y[-1] + slope_hi * (x - betas_k[-1]), np.interp(x, betas_k, y))
        f0 = mk(kcs_k)
        amq_c = 0.5 / cep_data[:, 3] - 0.5 / f0(cep_data[:, 1])
        t0mq_c = (cep_data[:, 0] * cep_data[:, 8]) * amq_c
        amq_s = np.zeros((N_mc, 5)); t0mq_s = np.zeros((N_mc, 5))
        for s in range(N_mc):
            fs = mk(kc_mc[s])
            bE = cep_data[:, 1] + d_beta[s]
            kE = cep_data[:, 3] + cep_data[:, 5] * d_beta[s] + d_kap[s]
            amq_s[s] = 0.5 / kE - 0.5 / fs(bE)
            t0mq_s[s] = (cep_data[:, 0] * t0T_mc[s]) * amq_s[s]
        return amq_c, np.std(amq_s, axis=0, ddof=1), t0mq_c, np.std(t0mq_s, axis=0, ddof=1)

    amq_c, amq_e, t0mq_c, t0mq_e = run_mc("pchip")
    amq_cub, _, t0mq_cub, _ = run_mc("cubic")
    amq_lin, _, t0mq_lin, _ = run_mc("linear")
    amq_tot = np.sqrt(amq_e ** 2 + np.maximum(np.abs(amq_c - amq_cub), np.abs(amq_c - amq_lin)) ** 2)
    t0mq_tot = np.sqrt(t0mq_e ** 2 + np.maximum(np.abs(t0mq_c - t0mq_cub), np.abs(t0mq_c - t0mq_lin)) ** 2)

    print("  Reconstructed Wilson-clover Nf=3 bare quark masses (PCHIP central +/- total stat+sys):")
    for i, Nt in enumerate([4, 6, 8, 10, 12]):
        gmor_eff = (cep_data[i, 6] ** 2) / (2.0 * t0mq_c[i])
        print(f"    Nt={Nt:2d}: am_q={amq_c[i]:.6f} +/- {amq_tot[i]:.6f} | unren sqrt(t0)*m_q={t0mq_c[i]:.6f} +/- {t0mq_tot[i]:.6f} | (t0*mPS^2)/(2*sqrt(t0)*mq)={gmor_eff:.3f}")

    def fit_lin(x, y, ye):
        w = 1.0 / (ye ** 2); X = np.column_stack([np.ones_like(x), x])
        cov = np.linalg.inv(X.T @ (w[:, None] * X)); a, b = cov @ (X.T @ (w * y))
        xt = -a / b; grad = np.array([-1.0 / b, a / (b * b)])
        return xt, np.sqrt(grad @ cov @ grad), b, np.sum(w * (y - (a + b * x)) ** 2), len(x) - 2

    def fit_quad(x, y, ye):
        popt, pcov = curve_fit(lambda xv, x0, h1, h2: h1 * (xv - x0) + h2 * (xv - x0) ** 2,
                               x, y, p0=[0.0, 5.0, 0.0], sigma=ye, absolute_sigma=True, maxfev=15000)
        chi2 = np.sum(((y - (popt[1] * (x - popt[0]) + popt[2] * (x - popt[0]) ** 2)) / ye) ** 2)
        return popt[0], np.sqrt(pcov[0, 0]), popt[1], popt[2], chi2, len(x) - 3

    aT = 1.0 / cep_data[:, 0]
    a_t0 = 1.0 / (cep_data[:, 0] * cep_data[:, 8]); x2 = a_t0 ** 2
    pw = lambda z, ze, p: (z ** p, p * (z ** (p - 1.0)) * ze)
    y_cps, ye_cps = pw(cep_data[:, 10], cep_data[:, 11], 4/5)
    y_amq, ye_amq = pw(amq_c, amq_tot, 2/5)
    y_t0mq, ye_t0mq = pw(t0mq_c, t0mq_tot, 2/5)
    y_t0mps, ye_t0mps = pw(cep_data[:, 6], cep_data[:, 7], 4/5)
    y_mpst, ye_mpst = pw(mps_over_T, mps_over_Te, 4/5)

    # Full sensitivity matrix
    xt_cps, xte_cps, _, c2_cps, _ = fit_lin(aT[2:], y_cps[2:], ye_cps[2:])
    xt_cps_nlo, xte_cps_nlo, _, _, c2_cps_nlo, _ = fit_quad(aT[1:], y_cps[1:], ye_cps[1:])
    xt_amq, xte_amq, _, c2_amq, _ = fit_lin(aT[2:], y_amq[2:], ye_amq[2:])
    xt_amq_nlo, xte_amq_nlo, _, _, c2_amq_nlo, _ = fit_quad(aT[1:], y_amq[1:], ye_amq[1:])
    xt_t0mps_aT, xte_t0mps_aT, _, c2_t0mps_aT, _ = fit_lin(aT[2:], y_t0mps[2:], ye_t0mps[2:])
    xt_t0mps_aT_nlo, xte_t0mps_aT_nlo, _, _, c2_t0mps_aT_nlo, _ = fit_quad(aT[1:], y_t0mps[1:], ye_t0mps[1:])
    xt_t0mps_a, xte_t0mps_a, _, c2_t0mps_a, _ = fit_lin(a_t0[2:], y_t0mps[2:], ye_t0mps[2:])
    xt_t0mps_a_nlo, xte_t0mps_a_nlo, _, _, c2_t0mps_a_nlo, _ = fit_quad(a_t0[1:], y_t0mps[1:], ye_t0mps[1:])
    xt_sym_lo, xte_sym_lo, _, c2_sym_lo, _ = fit_lin(x2[2:], y_t0mps[2:], ye_t0mps[2:])
    xt_sym_nlo, xte_sym_nlo, h1_sn, h2_sn, c2_sn, _ = fit_quad(x2[1:], y_t0mps[1:], ye_t0mps[1:])
    m0_sym_nlo = (-h1_sn * xt_sym_nlo + h2_sn * xt_sym_nlo ** 2) ** (5/4)
    xt_mpst_aT, xte_mpst_aT, _, c2_mpst_aT, _ = fit_lin(aT[2:], y_mpst[2:], ye_mpst[2:])
    xt_mpst_aT_nlo, xte_mpst_aT_nlo, _, _, c2_mpst_aT_nlo, _ = fit_quad(aT[1:], y_mpst[1:], ye_mpst[1:])
    xt_mpst_x2_lo, xte_mpst_x2_lo, _, c2_mpst_x2_lo, _ = fit_lin(x2[2:], y_mpst[2:], ye_mpst[2:])
    xt_mpst_x2_nlo, xte_mpst_x2_nlo, _, _, c2_mpst_x2_nlo, _ = fit_quad(x2[1:], y_mpst[1:], ye_mpst[1:])
    xt_t0mq, xte_t0mq, _, c2_t0mq, _ = fit_lin(aT[2:], y_t0mq[2:], ye_t0mq[2:])
    xt_t0mq_nlo, xte_t0mq_nlo, _, _, c2_t0mq_nlo, _ = fit_quad(aT[1:], y_t0mq[1:], ye_t0mq[1:])

    print("  Sensitivity matrix across scaling variables & cutoff variables:")
    print(f"    CPS proxy (a m_PS)^(4/5) vs aT       | LO[8..12]: {xt_cps:+.5f}({xte_cps:.5f}) chi2={c2_cps:.3f} | NLO[6..12]: {xt_cps_nlo:+.5f}({xte_cps_nlo:.5f}) chi2={c2_cps_nlo:.3f}")
    print(f"    Bare (a m_q)^(2/5) vs aT             | LO[8..12]: {xt_amq:+.5f}({xte_amq:.5f}) chi2={c2_amq:.3f} | NLO[6..12]: {xt_amq_nlo:+.5f}({xte_amq_nlo:.5f}) chi2={c2_amq_nlo:.3f}")
    print(f"    RG-inv (sqrt(t0)m_PS)^(4/5) vs aT    | LO[8..12]: {xt_t0mps_aT:+.5f}({xte_t0mps_aT:.5f}) chi2={c2_t0mps_aT:.3f} | NLO[6..12]: {xt_t0mps_aT_nlo:+.5f}({xte_t0mps_aT_nlo:.5f}) chi2={c2_t0mps_aT_nlo:.3f}")
    print(f"    RG-inv (sqrt(t0)m_PS)^(4/5) vs a/t0^1/2| LO[8..12]: {xt_t0mps_a:+.5f}({xte_t0mps_a:.5f}) chi2={c2_t0mps_a:.3f} | NLO[6..12]: {xt_t0mps_a_nlo:+.5f}({xte_t0mps_a_nlo:.5f}) chi2={c2_t0mps_a_nlo:.3f}")
    print(f"    RG-inv (sqrt(t0)m_PS)^(4/5) vs (a/t0^1/2)^2 | LO[8..12]: {xt_sym_lo:+.4f}({xte_sym_lo:.4f}) chi2={c2_sym_lo:.3f} | NLO[6..12]: {xt_sym_nlo:+.4f}({xte_sym_nlo:.4f}) chi2={c2_sn:.3f} (m0={m0_sym_nlo:.4f} ~{m0_sym_nlo*1347:.0f} MeV)")
    print(f"    RG-inv (m_PS/T)^(4/5) vs aT          | LO[8..12]: {xt_mpst_aT:+.5f}({xte_mpst_aT:.5f}) chi2={c2_mpst_aT:.3f} | NLO[6..12]: {xt_mpst_aT_nlo:+.5f}({xte_mpst_aT_nlo:.5f}) chi2={c2_mpst_aT_nlo:.3f}")
    print(f"    RG-inv (m_PS/T)^(4/5) vs (a/t0^1/2)^2| LO[8..12]: {xt_mpst_x2_lo:+.4f}({xte_mpst_x2_lo:.4f}) chi2={c2_mpst_x2_lo:.3f} | NLO[6..12]: {xt_mpst_x2_nlo:+.4f}({xte_mpst_x2_nlo:.4f}) chi2={c2_mpst_x2_nlo:.3f}")
    print(f"    Unren (sqrt(t0)m_q)^(2/5) vs aT [omits Z_m(beta)] | LO[8..12]: {xt_t0mq:+.5f}({xte_t0mq:.5f}) chi2={c2_t0mq:.3f} | NLO[6..12]: {xt_t0mq_nlo:+.5f}({xte_t0mq_nlo:.5f}) chi2={c2_t0mq_nlo:.3f}")

    assert abs(xt_cps - 0.04071) < 2e-4 and abs(xte_cps - 0.00113) < 2e-4
    assert xt_amq > 0.015 and abs(xt_amq - 0.01888) < 2e-4
    assert abs(xt_t0mps_aT) < 0.005 and xt_t0mps_aT_nlo > 0.020
    assert xt_t0mps_a > 0.20 and xt_sym_lo < -0.35 and xt_sym_nlo < -0.15 and m0_sym_nlo > 0.04

    # Synthetic 1st-order compatibility example
    popt_fo, _ = curve_fit(lambda x, c2, c4: 0.050 + c2 * x + c4 * x ** 2, x2[1:], cep_data[1:, 6], sigma=cep_data[1:, 7], absolute_sigma=True)
    chi2_fo = np.sum(((cep_data[1:, 6] - (0.050 + popt_fo[0] * x2[1:] + popt_fo[1] * x2[1:] ** 2)) / cep_data[1:, 7]) ** 2)
    amps_syn = a_t0[2:] * (0.050 + popt_fo[0] * x2[2:] + popt_fo[1] * x2[2:] ** 2)
    xt_syn, xte_syn, _, c2_syn, _ = fit_lin(aT[2:], amps_syn ** (4/5), ye_cps[2:])
    print(f"  Synthetic 1st-order compatibility model (m0=0.050 ~ 67 MeV, chi2/dof={chi2_fo:.2f}/2):")
    print(f"    -> Under CPS proxy on Nt=[8,10,12]: apparent aT_tric = {xt_syn:+.5f} +/- {xte_syn:.5f} (Nt_tric={1/xt_syn:.1f}, chi2={c2_syn:.3f})")
    assert chi2_fo < 2.5 and abs(xt_syn - 0.0397) < 0.001 and c2_syn < 0.2

    stag_pairs = [
        (3, 4, 0.02638654, 0.00044527, 6, 0.00250347, 0.00032365),
        (4, 4, 0.05505267, 0.00064677, 6, 0.01391539, 0.00015581),
        (5, 6, 0.02613629, 0.00027726, 8, 0.00608329, 0.00012658),
        (6, 6, 0.04012285, 0.00025915, 8, 0.01250000, 0.00250000),
        (7, 6, 0.05372048, 0.00026624, 8, 0.01750000, 0.00250000),
    ]
    print("  Staggered local elasticities E = d ln(a m_c)^(2/5) / d ln(aT) [O(a^2) ceiling = 1.200]:")
    for nf, n1, m1, e1, n2, m2, e2 in stag_pairs:
        E = 0.4 * np.log(m1 / m2) / np.log(n2 / n1)
        Ee = 0.4 * np.sqrt((e1 / m1) ** 2 + (e2 / m2) ** 2) / np.log(n2 / n1)
        print(f"    Staggered Nf={nf} (Nt={n1}->{n2}): E = {E:.3f} +/- {Ee:.3f} (> 1.200 ceiling)")
        assert E > 1.20


def main():
    run_section_1()
    saved = run_section_2()
    run_section_3()
    run_section_4(saved)
    run_section_5()
    run_section_6()
    run_sections_7_8()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - T_START:.1f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
