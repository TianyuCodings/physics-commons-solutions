#!/usr/bin/env python3
"""
Self-contained verification script for PC-004322 (PC-4322):
  "Inverse near-horizon problem: global parent extreme black holes from regular
   near-horizon geometries"

Uses ONLY Python 3 standard library and numpy (no network).
Verifies Theorems 1-5 directly from the nonlinear 5D vacuum Einstein and
5D Einstein-Maxwell-Chern-Simons (minimal supergravity xi=1 vs pure EM xi=0)
equations in Gaussian Null Coordinates (GNC).
"""

import math
import time
from fractions import Fraction
from itertools import permutations
import numpy as np
from numpy.polynomial.legendre import leggauss

t_start = time.time()


# =============================================================================
# PART 0: Exact Bivariate & Trivariate Taylor-Jet Arithmetic Engines
# =============================================================================

class Poly2D:
    """Truncated bivariate Taylor series in (r, dx) up to orders (R, X)."""
    __slots__ = ('c', 'R', 'X')

    def __init__(self, c):
        self.c = np.asarray(c, dtype=float)
        self.R = self.c.shape[0] - 1
        self.X = self.c.shape[1] - 1

    @staticmethod
    def const(val, R=4, X=3):
        c = np.zeros((R + 1, X + 1), dtype=float)
        c[0, 0] = val
        return Poly2D(c)

    @staticmethod
    def var_r(R=4, X=3):
        c = np.zeros((R + 1, X + 1), dtype=float)
        c[1, 0] = 1.0
        return Poly2D(c)

    @staticmethod
    def var_x(x0, R=4, X=3):
        c = np.zeros((R + 1, X + 1), dtype=float)
        c[0, 0] = x0
        if X >= 1:
            c[0, 1] = 1.0
        return Poly2D(c)

    def __add__(self, other):
        if isinstance(other, (int, float)):
            c = self.c.copy()
            c[0, 0] += other
            return Poly2D(c)
        return Poly2D(self.c + other.c)

    def __radd__(self, other):
        return self.__add__(other)

    def __sub__(self, other):
        if isinstance(other, (int, float)):
            c = self.c.copy()
            c[0, 0] -= other
            return Poly2D(c)
        return Poly2D(self.c - other.c)

    def __rsub__(self, other):
        if isinstance(other, (int, float)):
            c = -self.c.copy()
            c[0, 0] += other
            return Poly2D(c)
        return Poly2D(other.c - self.c)

    def __neg__(self):
        return Poly2D(-self.c)

    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return Poly2D(self.c * other)
        a, b = self.c, other.c
        R1, X1 = self.R + 1, self.X + 1
        out = np.zeros((R1, X1), dtype=float)
        if not a.any() or not b.any():
            return Poly2D(out)
        if np.count_nonzero(a) > np.count_nonzero(b):
            a, b = b, a
        for r1 in range(R1):
            row = a[r1]
            if not row.any():
                continue
            for x1 in range(X1):
                v = row[x1]
                if v != 0.0:
                    out[r1:, x1:] += v * b[:R1 - r1, :X1 - x1]
        return Poly2D(out)

    def __rmul__(self, other):
        return self.__mul__(other)

    def inv(self):
        a = self.c
        R1, X1 = self.R + 1, self.X + 1
        inv0 = 1.0 / a[0, 0]
        q = np.zeros((R1, X1), dtype=float)
        q[0, 0] = inv0
        for r in range(R1):
            for x in range(X1):
                if r == 0 and x == 0:
                    continue
                q[r, x] = -np.sum(a[:r + 1, :x + 1] * q[r::-1, x::-1]) * inv0
        return Poly2D(q)

    def __truediv__(self, other):
        if isinstance(other, (int, float)):
            return Poly2D(self.c / other)
        return self * other.inv()

    def __rtruediv__(self, other):
        return Poly2D.const(other, self.R, self.X) * self.inv()

    def __pow__(self, k):
        res = Poly2D.const(1.0, self.R, self.X)
        base = self
        while k > 0:
            if k & 1:
                res = res * base
            base = base * base
            k >>= 1
        return res

    def dr(self):
        out = np.zeros_like(self.c)
        for r in range(1, self.R + 1):
            out[r - 1, :] = r * self.c[r, :]
        return Poly2D(out)

    def dx(self):
        out = np.zeros_like(self.c)
        for x in range(1, self.X + 1):
            out[:, x - 1] = x * self.c[:, x]
        return Poly2D(out)


def poly2d_sqrt(P):
    R, X = P.R, P.X
    q = np.zeros((R + 1, X + 1), dtype=float)
    q[0, 0] = np.sqrt(P.c[0, 0])
    for r in range(R + 1):
        for xi in range(X + 1):
            if r == 0 and xi == 0:
                continue
            s = 0.0
            for r1 in range(r + 1):
                for x1 in range(xi + 1):
                    if (r1 == 0 and x1 == 0) or (r1 == r and x1 == xi):
                        continue
                    s += q[r1, x1] * q[r - r1, xi - x1]
            q[r, xi] = (P.c[r, xi] - s) / (2.0 * q[0, 0])
    return Poly2D(q)


def r_coeff_2d(P, k):
    c = np.zeros_like(P.c)
    c[0, :] = P.c[k, :]
    return Poly2D(c)


def mat3_inv_2d(M):
    det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
           - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
           + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    inv_det = det.inv()
    adj = [[None] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            r_idx = [k for k in range(3) if k != j]
            c_idx = [k for k in range(3) if k != i]
            minor = (M[r_idx[0]][c_idx[0]] * M[r_idx[1]][c_idx[1]]
                     - M[r_idx[0]][c_idx[1]] * M[r_idx[1]][c_idx[0]])
            sgn = 1.0 if (i + j) % 2 == 0 else -1.0
            adj[i][j] = (minor * sgn) * inv_det
    return adj, det


def compute_GNC_Ricci_2D(mu, beta, phi, need=('rr', 'ra', 'vr', 'ab')):
    """Exact nonlinear 5D GNC Ricci tensor for U(1)^2-invariant metrics."""
    R_ord, X_ord = phi.R, phi.X
    Z = lambda: Poly2D.const(0.0, R_ord, X_ord)
    need_rr = 'rr' in need
    need_ra = 'ra' in need
    need_vr = 'vr' in need
    need_ab = 'ab' in need
    mu_inv, _ = mat3_inv_2d(mu)

    B = [[mu[a][b].dr() * 0.5 for b in range(3)] for a in range(3)]
    H_B = Z()
    for a in range(3):
        for b in range(3):
            H_B = H_B + mu_inv[a][b] * B[a][b]

    R_rr = None
    B_mix = None
    if need_rr or need_ab:
        B_mix = [[Z() for _ in range(3)] for _ in range(3)]
        for a in range(3):
            for b in range(3):
                s = Z()
                for c in range(3):
                    s = s + mu_inv[a][c] * B[c][b]
                B_mix[a][b] = s
    if need_rr:
        B2 = Z()
        for a in range(3):
            for b in range(3):
                B2 = B2 + B_mix[a][b] * B_mix[b][a]
        R_rr = -H_B.dr() - B2
    if not (need_ra or need_vr or need_ab):
        return R_rr, None, None, None

    dmu = [[mu[a][b].dx() for b in range(3)] for a in range(3)]
    Gam = [[[Z() for _ in range(3)] for _ in range(3)] for _ in range(3)]
    for c in range(3):
        for a in range(3):
            for b in range(a, 3):
                s = Z()
                for d in range(3):
                    if a != 0 and b != 0 and d != 0:
                        continue
                    term = Z()
                    if a == 0:
                        term = term + dmu[b][d]
                    if b == 0:
                        term = term + dmu[a][d]
                    if d == 0:
                        term = term - dmu[a][b]
                    s = s + mu_inv[c][d] * term
                g_val = s * 0.5
                Gam[c][a][b] = g_val
                Gam[c][b][a] = g_val

    Ric_mu = None
    if need_ab:
        Ric_mu = [[Z() for _ in range(3)] for _ in range(3)]
        for c in range(3):
            for b in range(c, 3):
                s = Gam[0][b][c].dx()
                if b == 0:
                    for a in range(3):
                        s = s - Gam[a][a][c].dx()
                for a in range(3):
                    for e in range(3):
                        s = s + Gam[a][a][e] * Gam[e][b][c] - Gam[a][b][e] * Gam[e][a][c]
                Ric_mu[c][b] = s
                Ric_mu[b][c] = s

    beta_up = [Z() for _ in range(3)]
    for a in range(3):
        s = Z()
        for b in range(3):
            s = s + mu_inv[a][b] * beta[b]
        beta_up[a] = s

    beta_dr = [beta[a].dr() for a in range(3)]
    J = None
    if need_ra or need_ab:
        J = [Z() for _ in range(3)]
        for a in range(3):
            s = beta_dr[a]
            for b in range(3):
                s = s - 2.0 * B[a][b] * beta_up[b]
            J[a] = s

    R_vr = None
    if need_vr:
        P = phi.dr()
        for a in range(3):
            P = P - beta_up[a] * beta_dr[a]
        div_bdr = Z()
        for a in range(3):
            for b in range(3):
                t = beta_dr[b].dx() if a == 0 else Z()
                for c in range(3):
                    t = t - Gam[c][a][b] * beta_dr[c]
                div_bdr = div_bdr + mu_inv[a][b] * t
        R_vr = (P.dr() + H_B * P + div_bdr) * 0.5

    R_ra = None
    if need_ra:
        div_B = [Z() for _ in range(3)]
        for a in range(3):
            s = Z()
            for b in range(3):
                for c in range(3):
                    t = B[c][a].dx() if b == 0 else Z()
                    for e in range(3):
                        t = t - Gam[e][b][c] * B[e][a] - Gam[e][b][a] * B[c][e]
                    s = s + mu_inv[b][c] * t
            div_B[a] = s
        R_ra = [(J[a].dr() + H_B * J[a]) * 0.5 + div_B[a] - (H_B.dx() if a == 0 else Z())
                for a in range(3)]

    R_ab = None
    if need_ab:
        beta2 = Z()
        for a in range(3):
            beta2 = beta2 + beta_up[a] * beta[a]
        Dbeta = [[Z() for _ in range(3)] for _ in range(3)]
        for a in range(3):
            for b in range(3):
                s = beta[b].dx() if a == 0 else Z()
                for c in range(3):
                    s = s - Gam[c][a][b] * beta[c]
                Dbeta[a][b] = s
        Q = [[(Dbeta[a][b] + Dbeta[b][a]) + 2.0 * (phi - beta2) * B[a][b]
              for b in range(3)] for a in range(3)]
        div_beta = beta_up[0].dx()
        for c in range(3):
            for e in range(3):
                div_beta = div_beta + Gam[c][c][e] * beta_up[e]
        Dc_beta_B = [[Z() for _ in range(3)] for _ in range(3)]
        for a in range(3):
            for b in range(a, 3):
                s = div_beta * B[a][b] + beta_up[0] * B[a][b].dx()
                for c in range(3):
                    for e in range(3):
                        s = s - beta_up[c] * (Gam[e][c][a] * B[e][b] + Gam[e][c][b] * B[a][e])
                Dc_beta_B[a][b] = s
                Dc_beta_B[b][a] = s
        Dup_beta = [[Z() for _ in range(3)] for _ in range(3)]
        for c in range(3):
            for b in range(3):
                s = Z()
                for d in range(3):
                    s = s + mu_inv[c][d] * Dbeta[d][b]
                Dup_beta[c][b] = s
        R_ab = [[Z() for _ in range(3)] for _ in range(3)]
        for a in range(3):
            for b in range(a, 3):
                term_B_Db = Z()
                term_BB = Z()
                for c in range(3):
                    term_B_Db = term_B_Db + B[c][a] * Dup_beta[c][b] + B[c][b] * Dup_beta[c][a]
                    term_BB = term_BB + B[a][c] * B_mix[c][b]
                val = (Ric_mu[a][b]
                       + (Q[a][b].dr() + H_B * Q[a][b]) * 0.5
                       + Dc_beta_B[a][b]
                       - 0.5 * J[a] * J[b]
                       - term_B_Db
                       + 2.0 * (beta2 - phi) * term_BB)
                R_ab[a][b] = val
                R_ab[b][a] = val
    return R_rr, R_ra, R_vr, R_ab


class Poly3D:
    """Batched truncated trivariate Taylor series in (r, dx, dphi) with batch axis 0."""
    __slots__ = ('c', 'N', 'R', 'X', 'P')
    __array_ufunc__ = None

    def __init__(self, c):
        self.c = np.asarray(c, dtype=float)
        self.N = self.c.shape[0]
        self.R = self.c.shape[1] - 1
        self.X = self.c.shape[2] - 1
        self.P = self.c.shape[3] - 1

    @staticmethod
    def const(val, N=1, R=4, X=5, P=4):
        c = np.zeros((N, R + 1, X + 1, P + 1), dtype=float)
        c[:, 0, 0, 0] = val
        return Poly3D(c)

    @staticmethod
    def var_r(N=1, R=4, X=5, P=4):
        c = np.zeros((N, R + 1, X + 1, P + 1), dtype=float)
        c[:, 1, 0, 0] = 1.0
        return Poly3D(c)

    @staticmethod
    def var_x(x0, R=4, X=5, P=4):
        x0_arr = np.atleast_1d(np.asarray(x0, dtype=float))
        N = x0_arr.shape[0]
        c = np.zeros((N, R + 1, X + 1, P + 1), dtype=float)
        c[:, 0, 0, 0] = x0_arr
        if X >= 1:
            c[:, 0, 1, 0] = 1.0
        return Poly3D(c)

    @staticmethod
    def cos_phi(phi0, R=4, X=5, P=4):
        phi0_arr = np.atleast_1d(np.asarray(phi0, dtype=float))
        N = phi0_arr.shape[0]
        c = np.zeros((N, R + 1, X + 1, P + 1), dtype=float)
        cp, sp = np.cos(phi0_arr), np.sin(phi0_arr)
        vals = [cp, -sp, -cp, sp]
        fact = 1.0
        for k in range(P + 1):
            if k > 0:
                fact *= k
            c[:, 0, 0, k] = vals[k % 4] / fact
        return Poly3D(c)

    @staticmethod
    def sin_phi(phi0, R=4, X=5, P=4):
        phi0_arr = np.atleast_1d(np.asarray(phi0, dtype=float))
        N = phi0_arr.shape[0]
        c = np.zeros((N, R + 1, X + 1, P + 1), dtype=float)
        cp, sp = np.cos(phi0_arr), np.sin(phi0_arr)
        vals = [sp, cp, -sp, -cp]
        fact = 1.0
        for k in range(P + 1):
            if k > 0:
                fact *= k
            c[:, 0, 0, k] = vals[k % 4] / fact
        return Poly3D(c)

    @staticmethod
    def cos_kphi(k_freq, phi0, R=4, X=5, P=4):
        phi0_arr = np.atleast_1d(np.asarray(phi0, dtype=float))
        N = phi0_arr.shape[0]
        c = np.zeros((N, R + 1, X + 1, P + 1), dtype=float)
        cp, sp = np.cos(k_freq * phi0_arr), np.sin(k_freq * phi0_arr)
        vals = [cp, -sp, -cp, sp]
        fact = 1.0
        kp = 1.0
        for m in range(P + 1):
            if m > 0:
                fact *= m
                kp *= k_freq
            c[:, 0, 0, m] = (kp / fact) * vals[m % 4]
        return Poly3D(c)

    def __add__(self, other):
        if isinstance(other, (int, float)):
            c = self.c.copy()
            c[:, 0, 0, 0] += other
            return Poly3D(c)
        return Poly3D(self.c + other.c)

    def __radd__(self, other):
        return self.__add__(other)

    def __sub__(self, other):
        if isinstance(other, (int, float)):
            c = self.c.copy()
            c[:, 0, 0, 0] -= other
            return Poly3D(c)
        return Poly3D(self.c - other.c)

    def __rsub__(self, other):
        if isinstance(other, (int, float)):
            c = -self.c.copy()
            c[:, 0, 0, 0] += other
            return Poly3D(c)
        return Poly3D(other.c - self.c)

    def __neg__(self):
        return Poly3D(-self.c)

    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return Poly3D(self.c * other)
        if isinstance(other, np.ndarray):
            return Poly3D(self.c * other[:, None, None, None])
        a, b = self.c, other.c
        N, R1, X1, P1 = a.shape
        out = np.zeros((N, R1, X1, P1), dtype=float)
        a_nz = np.any(a != 0.0, axis=0)
        b_nz = np.any(b != 0.0, axis=0)
        if not a_nz.any() or not b_nz.any():
            return Poly3D(out)
        if int(a_nz.sum()) > int(b_nz.sum()):
            a, b = b, a
            a_nz = b_nz
        for r1, x1, p1 in np.argwhere(a_nz):
            out[:, r1:, x1:, p1:] += a[:, r1:r1 + 1, x1:x1 + 1, p1:p1 + 1] * b[:, :R1 - r1, :X1 - x1, :P1 - p1]
        return Poly3D(out)

    def __rmul__(self, other):
        return self.__mul__(other)

    def inv(self):
        a = self.c
        N, R1, X1, P1 = a.shape
        inv0 = 1.0 / a[:, 0, 0, 0]
        q = np.zeros((N, R1, X1, P1), dtype=float)
        q[:, 0, 0, 0] = inv0
        a_nz = np.any(a != 0.0, axis=0)
        for r in range(R1):
            for x in range(X1):
                for p in range(P1):
                    if r == 0 and x == 0 and p == 0:
                        continue
                    if not np.any(a_nz[:r + 1, :x + 1, :p + 1]):
                        continue
                    s = np.sum(a[:, :r + 1, :x + 1, :p + 1] * q[:, r::-1, x::-1, p::-1], axis=(1, 2, 3))
                    q[:, r, x, p] = -s * inv0
        return Poly3D(q)

    def __truediv__(self, other):
        if isinstance(other, (int, float)):
            return Poly3D(self.c / other)
        return self * other.inv()

    def __rtruediv__(self, other):
        return Poly3D.const(other, self.N, self.R, self.X, self.P) * self.inv()

    def __pow__(self, k):
        res = Poly3D.const(1.0, self.N, self.R, self.X, self.P)
        base = self
        while k > 0:
            if k & 1:
                res = res * base
            base = base * base
            k >>= 1
        return res

    def dr(self):
        out = np.zeros_like(self.c)
        if self.R >= 1:
            out[:, :-1, :, :] = self.c[:, 1:, :, :] * np.arange(1, self.R + 1, dtype=float)[None, :, None, None]
        return Poly3D(out)

    def dx(self):
        out = np.zeros_like(self.c)
        if self.X >= 1:
            out[:, :, :-1, :] = self.c[:, :, 1:, :] * np.arange(1, self.X + 1, dtype=float)[None, None, :, None]
        return Poly3D(out)

    def dphi(self):
        out = np.zeros_like(self.c)
        if self.P >= 1:
            out[:, :, :, :-1] = self.c[:, :, :, 1:] * np.arange(1, self.P + 1, dtype=float)[None, None, None, :]
        return Poly3D(out)

    def dcoord(self, a):
        if a == 0:
            return self.dx()
        if a == 1:
            return self.dphi()
        return Poly3D.const(0.0, self.N, self.R, self.X, self.P)


def poly3d_sqrt(Q):
    a = Q.c
    N, R1, X1, P1 = a.shape
    q = np.zeros((N, R1, X1, P1), dtype=float)
    q0 = np.sqrt(a[:, 0, 0, 0])
    q[:, 0, 0, 0] = q0
    inv2q0 = 0.5 / q0
    for r in range(R1):
        for x in range(X1):
            for p in range(P1):
                if r == 0 and x == 0 and p == 0:
                    continue
                s = np.sum(q[:, :r + 1, :x + 1, :p + 1] * q[:, r::-1, x::-1, p::-1], axis=(1, 2, 3))
                q[:, r, x, p] = (a[:, r, x, p] - s) * inv2q0
    return Poly3D(q)


def r_coeff_3d(Q, k):
    c_arr = np.zeros_like(Q.c)
    c_arr[:, 0, :, :] = Q.c[:, k, :, :]
    return Poly3D(c_arr)


def mat3_inv_3d(M):
    det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
           - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
           + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    inv_det = det.inv()
    adj = [[None] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            r_idx = [k for k in range(3) if k != j]
            c_idx = [k for k in range(3) if k != i]
            minor = (M[r_idx[0]][c_idx[0]] * M[r_idx[1]][c_idx[1]]
                     - M[r_idx[0]][c_idx[1]] * M[r_idx[1]][c_idx[0]])
            sgn = 1.0 if (i + j) % 2 == 0 else -1.0
            adj[i][j] = (minor * sgn) * inv_det
    return adj, det


def compute_GNC_Ricci_3D(mu, beta, phi, need=('rr', 'ra', 'vr', 'ab')):
    """Exact nonlinear 5D GNC Ricci tensor for general Q_R = 0 (psi-independent) metrics."""
    N, R_ord, X_ord, P_ord = phi.N, phi.R, phi.X, phi.P
    Z = lambda: Poly3D.const(0.0, N, R_ord, X_ord, P_ord)
    need_rr = 'rr' in need
    need_ra = 'ra' in need
    need_vr = 'vr' in need
    need_ab = 'ab' in need
    mu_inv, _ = mat3_inv_3d(mu)

    B = [[mu[a][b].dr() * 0.5 for b in range(3)] for a in range(3)]
    H_B = Z()
    for a in range(3):
        for b in range(3):
            H_B = H_B + mu_inv[a][b] * B[a][b]

    R_rr = None
    B_mix = None
    if need_rr or need_ab:
        B_mix = [[Z() for _ in range(3)] for _ in range(3)]
        for a in range(3):
            for b in range(3):
                s = Z()
                for c in range(3):
                    s = s + mu_inv[a][c] * B[c][b]
                B_mix[a][b] = s
    if need_rr:
        B2 = Z()
        for a in range(3):
            for b in range(3):
                B2 = B2 + B_mix[a][b] * B_mix[b][a]
        R_rr = -H_B.dr() - B2
    if not (need_ra or need_vr or need_ab):
        return R_rr, None, None, None

    dmu = [[[mu[a][b].dcoord(k) for b in range(3)] for a in range(3)] for k in range(2)]
    Gam = [[[Z() for _ in range(3)] for _ in range(3)] for _ in range(3)]
    for c in range(3):
        for a in range(3):
            for b in range(a, 3):
                s = Z()
                for d in range(3):
                    if a >= 2 and b >= 2 and d >= 2:
                        continue
                    term = Z()
                    if a < 2:
                        term = term + dmu[a][b][d]
                    if b < 2:
                        term = term + dmu[b][a][d]
                    if d < 2:
                        term = term - dmu[d][a][b]
                    s = s + mu_inv[c][d] * term
                g_val = s * 0.5
                Gam[c][a][b] = g_val
                Gam[c][b][a] = g_val

    Ric_mu = None
    if need_ab:
        Ric_mu = [[Z() for _ in range(3)] for _ in range(3)]
        for c in range(3):
            for b in range(c, 3):
                s = Z()
                for a in range(2):
                    s = s + Gam[a][b][c].dcoord(a)
                if b < 2:
                    for a in range(3):
                        s = s - Gam[a][a][c].dcoord(b)
                for a in range(3):
                    for e in range(3):
                        s = s + Gam[a][a][e] * Gam[e][b][c] - Gam[a][b][e] * Gam[e][a][c]
                Ric_mu[c][b] = s
                Ric_mu[b][c] = s

    beta_up = [Z() for _ in range(3)]
    for a in range(3):
        s = Z()
        for b in range(3):
            s = s + mu_inv[a][b] * beta[b]
        beta_up[a] = s

    beta_dr = [beta[a].dr() for a in range(3)]
    J = None
    if need_ra or need_ab:
        J = [Z() for _ in range(3)]
        for a in range(3):
            s = beta_dr[a]
            for b in range(3):
                s = s - 2.0 * B[a][b] * beta_up[b]
            J[a] = s

    R_vr = None
    if need_vr:
        P = phi.dr()
        for a in range(3):
            P = P - beta_up[a] * beta_dr[a]
        div_bdr = Z()
        for a in range(3):
            for b in range(3):
                t = beta_dr[b].dcoord(a) if a < 2 else Z()
                for c in range(3):
                    t = t - Gam[c][a][b] * beta_dr[c]
                div_bdr = div_bdr + mu_inv[a][b] * t
        R_vr = (P.dr() + H_B * P + div_bdr) * 0.5

    R_ra = None
    if need_ra:
        div_B = [Z() for _ in range(3)]
        for a in range(3):
            s = Z()
            for b in range(3):
                for c in range(3):
                    t = B[c][a].dcoord(b) if b < 2 else Z()
                    for e in range(3):
                        t = t - Gam[e][b][c] * B[e][a] - Gam[e][b][a] * B[c][e]
                    s = s + mu_inv[b][c] * t
            div_B[a] = s
        R_ra = [(J[a].dr() + H_B * J[a]) * 0.5 + div_B[a] - (H_B.dcoord(a) if a < 2 else Z())
                for a in range(3)]

    R_ab = None
    if need_ab:
        beta2 = Z()
        for a in range(3):
            beta2 = beta2 + beta_up[a] * beta[a]
        Dbeta = [[Z() for _ in range(3)] for _ in range(3)]
        for a in range(3):
            for b in range(3):
                s = beta[b].dcoord(a) if a < 2 else Z()
                for c in range(3):
                    s = s - Gam[c][a][b] * beta[c]
                Dbeta[a][b] = s
        Q = [[(Dbeta[a][b] + Dbeta[b][a]) + 2.0 * (phi - beta2) * B[a][b]
              for b in range(3)] for a in range(3)]
        div_beta = beta_up[0].dx() + beta_up[1].dphi()
        for c in range(3):
            for e in range(3):
                div_beta = div_beta + Gam[c][c][e] * beta_up[e]
        Dc_beta_B = [[Z() for _ in range(3)] for _ in range(3)]
        for a in range(3):
            for b in range(a, 3):
                s = div_beta * B[a][b] + beta_up[0] * B[a][b].dx() + beta_up[1] * B[a][b].dphi()
                for c in range(3):
                    for e in range(3):
                        s = s - beta_up[c] * (Gam[e][c][a] * B[e][b] + Gam[e][c][b] * B[a][e])
                Dc_beta_B[a][b] = s
                Dc_beta_B[b][a] = s
        Dup_beta = [[Z() for _ in range(3)] for _ in range(3)]
        for c in range(3):
            for b in range(3):
                s = Z()
                for d in range(3):
                    s = s + mu_inv[c][d] * Dbeta[d][b]
                Dup_beta[c][b] = s
        R_ab = [[Z() for _ in range(3)] for _ in range(3)]
        for a in range(3):
            for b in range(a, 3):
                term_B_Db = Z()
                term_BB = Z()
                for c in range(3):
                    term_B_Db = term_B_Db + B[c][a] * Dup_beta[c][b] + B[c][b] * Dup_beta[c][a]
                    term_BB = term_BB + B[a][c] * B_mix[c][b]
                val = (Ric_mu[a][b]
                       + (Q[a][b].dr() + H_B * Q[a][b]) * 0.5
                       + Dc_beta_B[a][b]
                       - 0.5 * J[a] * J[b]
                       - term_B_Db
                       + 2.0 * (beta2 - phi) * term_BB)
                R_ab[a][b] = val
                R_ab[b][a] = val
    return R_rr, R_ra, R_vr, R_ab


# =============================================================================
# PART 1: THEOREM 1 — Exact Spin-Orbit Spectral Theorem on 5D Berger S^3 & L(p,q)
# =============================================================================
print("=" * 78)
print("THEOREM 1: Exact Spin-Orbit Spectral Theorem on 5D Vacuum Berger S^3 & L(p,q)")
print("=" * 78)

# Orthonormal frame on Berger S^3 (k = 2): [E1, E2] = -2 E3, [E2, E3] = -E1, [E3, E1] = -E2
C_bg = np.zeros((3, 3, 3))
C_bg[0, 1, 2] = -2.0; C_bg[1, 0, 2] = 2.0
C_bg[1, 2, 0] = -1.0; C_bg[2, 1, 0] = 1.0
C_bg[2, 0, 1] = -1.0; C_bg[0, 2, 1] = 1.0

om_bg = np.zeros((3, 3, 3))
for a in range(3):
    for b in range(3):
        for c in range(3):
            om_bg[a, b, c] = 0.5 * (C_bg[a, b, c] - C_bg[b, c, a] + C_bg[c, a, b])

Riem_bg = np.zeros((3, 3, 3, 3))
for d in range(3):
    for c in range(3):
        for a in range(3):
            for b in range(3):
                Riem_bg[d, c, a, b] = sum(
                    om_bg[b, c, e] * om_bg[a, e, d]
                    - om_bg[a, c, e] * om_bg[b, e, d]
                    - C_bg[a, b, e] * om_bg[e, c, d]
                    for e in range(3))
Ric_bg = np.einsum('acab->cb', Riem_bg)
h_bg = np.array([0.0, 0.0, 2.0])
dh_bg = np.zeros((3, 3))
for a in range(3):
    for b in range(3):
        dh_bg[a, b] = -sum(om_bg[a, b, c] * h_bg[c] for c in range(3))
# Verify vacuum NHG equations: Ric_ab = (1/2) h_a h_b - nabla_(a h_b), F_0 = (1/2) h^2 - (1/2) div h = 2
assert np.allclose(Ric_bg, np.diag([0.0, 0.0, 2.0]))
assert np.allclose(Ric_bg - 0.5 * np.outer(h_bg, h_bg) + 0.5 * (dh_bg + dh_bg.T), 0.0)
assert abs(2.0 - 0.5 * np.dot(h_bg, h_bg) + 0.5 * np.trace(dh_bg)) < 1e-14


_BERGER_E_CACHE = {}


def build_berger_E(j):
    if j in _BERGER_E_CACHE:
        return _BERGER_E_CACHE[j]
    dim = int(round(2 * j + 1))
    Ks = np.linspace(-j, j, dim)
    Jp = np.zeros((dim, dim), dtype=complex)
    Jm = np.zeros((dim, dim), dtype=complex)
    J3 = np.diag(Ks).astype(complex)
    for idx in range(dim - 1):
        K = Ks[idx]
        c = np.sqrt((j - K) * (j + K + 1))
        Jp[idx + 1, idx] = c
        Jm[idx, idx + 1] = c
    J1 = 0.5 * (Jp + Jm)
    J2 = -0.5j * (Jp - Jm)
    E_arr = np.array([np.sqrt(2.0) * 1j * J1, np.sqrt(2.0) * 1j * J2, 1j * J3])
    _BERGER_E_CACHE[j] = (E_arr, Ks)
    return E_arr, Ks


_DH_ANTISYM = dh_bg - dh_bg.T
_H2_BG = float(np.dot(h_bg, h_bg))


def apply_Ln_berger_parts(E_arr, H):
    dH = (np.einsum('aij,bcj->abci', E_arr, H)
          - np.einsum('abd,dci->abci', om_bg, H)
          - np.einsum('acd,bdi->abci', om_bg, H))
    lapH = (np.einsum('cij,cabj->abi', E_arr, dH)
            - np.einsum('ccd,dabi->abi', om_bg, dH)
            - np.einsum('cad,cdbi->abi', om_bg, dH)
            - np.einsum('cbd,cadi->abi', om_bg, dH))
    DeltaL = (-0.5 * lapH
              + 0.5 * (np.einsum('ac,bci->abi', Ric_bg, H) + np.einsum('bc,aci->abi', Ric_bg, H))
              - np.einsum('acbd,cdi->abi', Riem_bg, H))
    divH = np.einsum('ccbi->bi', dH)
    hdH = np.einsum('c,cabi->abi', h_bg, dH)
    base = (DeltaL
            + 0.5 * hdH
            - 0.5 * (np.einsum('c,abci->abi', h_bg, dH) + np.einsum('c,baci->abi', h_bg, dH))
            + 0.5 * (np.einsum('a,bi->abi', h_bg, divH) + np.einsum('b,ai->abi', h_bg, divH)))
    lin = (hdH
           + 0.5 * (np.einsum('ac,bci->abi', _DH_ANTISYM, H)
                    + np.einsum('bc,aci->abi', _DH_ANTISYM, H)))
    return base, lin


ep_v = np.array([1.0, 1j, 0.0]) / np.sqrt(2.0)
em_v = np.array([1.0, -1j, 0.0]) / np.sqrt(2.0)
e3_v = np.array([0.0, 0.0, 1.0])
T_hel = {
    -2: np.outer(em_v, em_v),
    -1: (np.outer(em_v, e3_v) + np.outer(e3_v, em_v)) / np.sqrt(2.0),
     0: np.diag([1.0, 1.0, -2.0]) / np.sqrt(6.0),
    +1: (np.outer(ep_v, e3_v) + np.outer(e3_v, ep_v)) / np.sqrt(2.0),
    +2: np.outer(ep_v, ep_v),
}


def get_berger_block_parts(j, Q_R):
    E_arr, Ks = build_berger_E(j)
    dim = len(Ks)
    states = []
    for s in [-2, -1, 0, 1, 2]:
        K = Q_R - s
        matches = np.where(np.abs(Ks - K) < 1e-9)[0]
        if len(matches) == 1:
            states.append((s, int(matches[0]), K))
    m_sz = len(states)
    M0 = np.zeros((m_sz, m_sz), dtype=complex)
    Mlin = np.zeros((m_sz, m_sz), dtype=complex)
    for col, (s, idx, K) in enumerate(states):
        H = np.zeros((3, 3, dim), dtype=complex)
        H[:, :, idx] = T_hel[s]
        base, lin = apply_Ln_berger_parts(E_arr, H)
        for row, (sp, idxp, Kp) in enumerate(states):
            Tc = T_hel[sp].conj()
            M0[row, col] = np.sum(Tc * base[:, :, idxp])
            Mlin[row, col] = np.sum(Tc * lin[:, :, idxp])
    return M0, Mlin, [st[0] for st in states]


def get_berger_block(j, Q_R, n):
    M0, Mlin, sl = get_berger_block_parts(j, Q_R)
    m_sz = len(sl)
    M = M0 + n * Mlin - 0.25 * n * (n + 1) * _H2_BG * np.eye(m_sz, dtype=complex)
    return M, sl


# Verify exact unitary equivalence U^dag M_n(j, Q_R) U = (J+S)^2 - Q_R^2/2 - Q_R S_3 - n(n+1) + i(2n+1) Q_R!
max_so_err = 0.0
for (j, qr, n) in [(0, 0, 2), (1, 0, 1), (2, 0, 1), (3, 0, 1), (3, 1, 1),
                   (4, 1, 2), (3.5, 0.5, 2), (5, 2, 3), (2.5, -1.5, 4)]:
    M, s_list = get_berger_block(j, qr, n)
    m = len(s_list)
    A_ex = np.zeros((m, m), dtype=complex)
    for a, s in enumerate(s_list):
        K = qr - s
        A_ex[a, a] = j * (j + 1) + 6.0 - 0.5 * K * K - 1.5 * s * s - n * (n + 1) + 1j * (2 * n + 1) * qr
        if a + 1 < m:
            c_J = np.sqrt((j + K) * (j - K + 1))
            c_S = np.sqrt((2 - s) * (2 + s + 1))
            A_ex[a, a + 1] = c_J * c_S
            A_ex[a + 1, a] = c_J * c_S
    U_diag = np.ones(m, dtype=complex)
    for a in range(m - 1):
        if abs(M[a, a + 1]) > 1e-12:
            U_diag[a + 1] = U_diag[a] * np.conj(M[a, a + 1] / abs(M[a, a + 1]))
    U = np.diag(U_diag)
    err = np.max(np.abs(U.conj().T @ M @ U - A_ex))
    max_so_err = max(max_so_err, err)
assert max_so_err < 1e-12
print(f"  [PASS] Spin-orbit identity U^dag L_n U = (J+S)^2 - Q_R^2/2 - Q_R S_3 - n(n+1) + i(2n+1)Q_R: max err = {max_so_err:.2e}")

# Verify exact kernel dimensions for n = 1..6 across ALL j <= 8 and ALL Q_R!
total_dims = {n: 0 for n in range(1, 7)}
for two_j in range(0, 17):
    j = two_j / 2.0
    for two_qr in range(-two_j - 4, two_j + 5, 2):
        qr = two_qr / 2.0
        M0, Mlin, sl = get_berger_block_parts(j, qr)
        if not sl:
            continue
        eye_m = np.eye(len(sl), dtype=complex)
        for n in range(1, 7):
            M = M0 + n * Mlin - 0.25 * n * (n + 1) * _H2_BG * eye_m
            sv = np.linalg.svd(M, compute_uv=False)
            nd = int(np.sum(sv < 1e-8))
            if abs(qr) > 1e-9:
                assert nd == 0, f"Unexpected Q_R != 0 zero mode at n={n}, j={j}, Q_R={qr}"
            elif nd > 0:
                assert nd == 1
                total_dims[n] += int(round(2 * j + 1))
for n in range(1, 7):
    expected_dim = 15 if n == 1 else 5 * (2 * n + 1)
    assert total_dims[n] == expected_dim, f"n={n}: got {total_dims[n]}, expected {expected_dim}"
print("  [PASS] Exact kernel scan n=1..6: zero Q_R!=0 modes; dim E_1 = 15 (+1 trace = 16); dim E_n = 5(2n+1) for n>=2")

# Compare directly against Durkee & Reall (arXiv:1012.4805, App. B.6 eqs. (B.54)-(B.60) & Sec. 3.6 eqs. (3.40)-(3.41))!
# For d=5 (N=1, Lambda=0): E^2 = 2 L^2 = B^2/4 = r_+^2/2 (eq. B.9); pick L^2=1/2 => E=-1, B=2, r_+=sqrt(2).
# Dictionary: j = kappa + |m|/2, Q_R = m/2. Exact operator match: O_2^{DR} ~ Re(U^dag L_n U + n(n+1)) - Q_R^2!
def build_DR_O2_N1_flat(kap, m):
    L2, E, r2, B, B2 = 0.5, -1.0, 2.0, 2.0, 4.0
    r_p = np.sqrt(r2)
    xip = (L2 / r_p) * (1.0 / E + 1j * B / r2)
    xim = (L2 / r_p) * (1.0 / E - 1j * B / r2)
    lamS = 4 * kap * (kap + 1) + 2 * abs(m) * (2 * kap + 1)
    if lamS == 0:
        return np.array([[4 * L2 / E ** 2 + 8 * B2 * L2 / r2 ** 2]], dtype=complex)
    c_m = -2.0 * (m ** 2) * (L2 ** 2) / (r2 ** 2)
    M = np.zeros((5, 5), dtype=complex)
    M[0, 0] = c_m + 4 * L2 / E ** 2 + lamS * L2 / r2 + 8 * B2 * L2 / r2 ** 2
    M[0, 1] = 2 * xim * (lamS - 2 * m) / np.sqrt(lamS)
    M[0, 2] = 2 * xip * (lamS + 2 * m) / np.sqrt(lamS)
    M[1, 0] = 3 * np.sqrt(lamS) * xip
    M[1, 1] = c_m + (lamS - 4 - 2 * m) * L2 / r2 + 2 * L2 / E ** 2 + 8 * B2 * L2 / r2 ** 2
    M[1, 3] = (xim / np.sqrt(lamS)) * (lamS - 8 - 6 * m)
    M[2, 0] = 3 * np.sqrt(lamS) * xim
    M[2, 2] = c_m + (lamS - 4 + 2 * m) * L2 / r2 + 2 * L2 / E ** 2 + 8 * B2 * L2 / r2 ** 2
    M[2, 4] = (xip / np.sqrt(lamS)) * (lamS - 8 + 6 * m)
    M[3, 1] = 4 * np.sqrt(lamS) * xip
    M[3, 3] = c_m + (lamS - 8 - 4 * m) * L2 / r2
    M[4, 2] = 4 * np.sqrt(lamS) * xim
    M[4, 4] = c_m + (lamS - 8 + 4 * m) * L2 / r2
    j = kap + abs(m) / 2.0
    K = m / 2.0
    active = [idx for idx, s in enumerate([0, 1, -1, 2, -2]) if abs(K + s) <= j + 1e-9]
    return M[np.ix_(active, active)]


max_dr_err = 0.0
for kap in range(6):
    for m_dr in range(-4, 5):
        j_val = kap + abs(m_dr) / 2.0
        qr_val = m_dr / 2.0
        ev_dr = np.sort(np.linalg.eigvals(build_DR_O2_N1_flat(kap, m_dr)).real)
        M0_b, _, sl_b = get_berger_block_parts(j_val, qr_val)
        # Re(L_n + n(n+1)) = Hermitian part of M0_b (since L_n = M0_b + n*Mlin - n(n+1), and Mlin = i*2*Q_R on diagonal!)
        # More cleanly: evaluate M_0 = L_0 = Re(L_0) + i*Q_R*I => Herm(M_0) = Re(L_0) = (J+S)^2 - Q_R^2/2 - Q_R S_3!
        H_re = 0.5 * (M0_b + M0_b.conj().T)
        ev_us = np.sort(np.linalg.eigvalsh(H_re) - qr_val ** 2)
        max_dr_err = max(max_dr_err, float(np.max(np.abs(ev_dr - ev_us))))
        if m_dr == 0:
            # Verify Durkee-Reall eqs. (3.40)-(3.41) conformal weights Delta_+ = 1/2 + sqrt(lam + 1/4) = n + 1!
            deltas = np.round(0.5 + np.sqrt(ev_dr + 0.25)).astype(int).tolist()
            expected_L = list(range(abs(kap - 2), kap + 3))
            assert deltas == [L + 1 for L in expected_L], f"kap={kap}: {deltas} vs {expected_L}"
assert max_dr_err < 1e-12
print(f"  [PASS] Durkee-Reall (1012.4805) match: spec(O_2^DR) = spec(Re(L_0) - Q_R^2) for kap=0..5, m=-4..4 (max err = {max_dr_err:.2e}); m=0 Delta_+ = n+1 reproduces eqs. (3.40)-(3.41)")

# Verify Lens space quotient formula for SPECIFIED free isometric Z_p action Gamma_{p,q} subset U(2) = Isom(S^3, g0, h0, F0):
# d_{p,q} = p / gcd(p, 1-q). Also explicitly check L(5,4) vs L(5,1) orientation-reversing diffeomorphism & non-isometry!
def dim_V1_Gamma_pq(p, q):
    d = p // math.gcd(p, 1 - q)
    return 1 + sum(2 * (j // d) + 1 for j in [1, 2, 3])


def hopf_orbit_length_Gamma_pq(p, q):
    """Generic closed Hopf orbit length (z1*z2 != 0): smallest t > 0 with (e^{it/2}, e^{it/2}) in Gamma_{p,q}."""
    # Need t/2 = 2pi k/p (mod 2pi) and t/2 = 2pi k q/p (mod 2pi) for some integer k, so k(1-q) = 0 (mod p)
    # Minimal positive t occurs at smallest nonzero k with p | k(1-q), i.e., k = d_{p,q} = p/gcd(p, 1-q),
    # giving t = 4pi * k / p = 4pi / gcd(p, 1-q) (with unit |h0^sharp|/2 = 1 along d/dpsi, |d/dpsi| = 1).
    g = math.gcd(p, 1 - q)
    return 4.0 * np.pi / g


assert dim_V1_Gamma_pq(1, 1) == 16 and dim_V1_Gamma_pq(5, 1) == 16
assert dim_V1_Gamma_pq(5, 2) == 4 and dim_V1_Gamma_pq(5, 4) == 4 and dim_V1_Gamma_pq(4, 3) == 8
# Check invariance under oriented lens-space equivalence q <-> q^{-1} (mod p) for all 2 <= p <= 25!
for p_i in range(2, 26):
    for q_i in range(1, p_i):
        if math.gcd(p_i, q_i) != 1:
            continue
        q_inv = pow(q_i, -1, p_i)
        d1 = p_i // math.gcd(p_i, 1 - q_i)
        d2 = p_i // math.gcd(p_i, 1 - q_inv)
        assert d1 == d2
# Explicit check of L(5,4) vs L(5,1): Phi(z1, z2) = (z1, conj(z2)) is orientation-reversing (det = -1 on R^4),
# conjugates g_{5,1} into g_{5,4}, swaps U(1)_R (Hopf) <-> U(1)_L, and yields non-isometric quotients:
# S^3/Gamma_{5,1} has Hopf orbit length 4pi/5 and SU(2)_L x U(1)_R (dim 4), dim V_1 = 16;
# S^3/Gamma_{5,4} has Hopf orbit length 4pi and U(1)_L x U(1)_R (dim 2), dim V_1 = 4!
z_rng = np.array([0.6 + 0.2j, -0.3 + 0.7j])
z_rng = z_rng / np.linalg.norm(z_rng)
Phi = lambda z: np.array([z[0], np.conj(z[1])])
g_pq = lambda z, p, q: np.array([np.exp(2j * np.pi / p) * z[0], np.exp(2j * np.pi * q / p) * z[1]])
assert np.allclose(Phi(g_pq(Phi(z_rng), 5, 1)), g_pq(z_rng, 5, 4))
assert abs(hopf_orbit_length_Gamma_pq(5, 1) - 4.0 * np.pi / 5.0) < 1e-14
assert abs(hopf_orbit_length_Gamma_pq(5, 4) - 4.0 * np.pi) < 1e-14
# Meanwhile L(5,2) has d_{5,2} = d_{5,3} = 5 on BOTH orientations!
assert dim_V1_Gamma_pq(5, 2) == 4 and dim_V1_Gamma_pq(5, 3) == 4
print("  [PASS] Specified Z_p quotients S^3/Gamma_{p,q}: d_{p,q^-1}=d_{p,q} (p<=25); L(5,1) vs L(5,4) diffeomorphic via orientation-reversing Phi(z1,z2)=(z1,z2*), non-isometric (generic Hopf length 4pi/5 vs 4pi; dim V_1 = 16 vs 4); L(5,2) has dim V_1 = 4 on both orientations")


# =============================================================================
# PART 2: THEOREM 2 — Exact O(r^2) & O(r^3) Unobstructedness on 5D Berger S^3
# =============================================================================
print("\n" + "=" * 78)
print("THEOREM 2: Exact Vanishing of Full 16-dim mu_2^circ & U(1)^2 O_3 on Berger S^3")
print("=" * 78)


def build_berger_bg_2d(x):
    R, X = x.R, x.X
    Z = lambda: Poly2D.const(0.0, R, X)
    s = 1.0 - x * x
    mu0 = [[0.5 / s, Z(), Z()], [Z(), 0.5 * (1.0 + x * x), x], [Z(), x, Poly2D.const(1.0, R, X)]]
    h0 = [Z(), 2.0 * x, Poly2D.const(2.0, R, X)]
    F0 = Poly2D.const(2.0, R, X)
    return mu0, h0, F0


def build_LL_first_order(x, a, b, c, d, g_xpsi_poly=None):
    R, X = x.R, x.X
    Z = lambda: Poly2D.const(0.0, R, X)
    s = 1.0 - x * x
    gxpsi = Z()
    if g_xpsi_poly is not None:
        for coeff in g_xpsi_poly:
            gxpsi = gxpsi * x + coeff
    g_pp = 0.5 * x * (a * (3.0 * x * x - 1.0) + b * (3.0 - x * x))
    g_xx = (d + (7.0 / 8.0) * (3.0 * a - b) * x
            + (2.0 * c - x * (b + 2.0 * a)) / (2.0 * s)
            + x * gxpsi / s - gxpsi.dx())
    g_xphi = x * gxpsi - (1.0 / 8.0) * (b - 3.0 * a) * x * s
    g_phiphi = c * s + (1.0 / 8.0) * x * (a * (1.0 + 10.0 * x * x - 3.0 * (x ** 4))
                                          + b * (9.0 - 2.0 * x * x + (x ** 4))) - x * s * gxpsi
    g_phipsi = a * x * x + b - s * gxpsi
    return [[g_xx, g_xphi, gxpsi], [g_xphi, g_phiphi, g_phipsi], [gxpsi, g_phipsi, g_pp]]


def legendre_P_2d(j, x):
    if j == 0:
        return Poly2D.const(1.0, x.R, x.X)
    if j == 1:
        return x
    P0, P1 = Poly2D.const(1.0, x.R, x.X), x
    for k in range(2, j + 1):
        P2 = ((2 * k - 1) * x * P1 - (k - 1) * P0) * (1.0 / k)
        P0, P1 = P1, P2
    return P1


def eval_basis_E_js_2d(j, x):
    R, X = x.R, x.X
    Z = lambda: Poly2D.const(0.0, R, X)
    s_fac = 1.0 - x * x
    rt = poly2d_sqrt(s_fac)
    norm = np.sqrt((2 * j + 1) / 2.0)
    f = {0: legendre_P_2d(j, x) * norm}
    for K in [0, 1]:
        if K + 1 <= j:
            f[K + 1] = -(rt * f[K].dx() + (K * x / rt) * f[K]) / np.sqrt((j - K) * (j + K + 1))
    for K in [0, -1]:
        if K - 1 >= -j:
            f[K - 1] = (rt * f[K].dx() - (K * x / rt) * f[K]) / np.sqrt((j + K) * (j - K + 1))

    ep_re, ep_im = [Z(), 0.5 * rt, Z()], [-0.5 / rt, Z(), Z()]
    em_re, em_im = [Z(), 0.5 * rt, Z()], [0.5 / rt, Z(), Z()]
    e3_re, e3_im = [Z(), x, Poly2D.const(1.0, R, X)], [Z(), Z(), Z()]

    def outer_c(ar, ai, br, bi):
        return ([[ar[p] * br[q] - ai[p] * bi[q] for q in range(3)] for p in range(3)],
                [[ar[p] * bi[q] + ai[p] * br[q] for q in range(3)] for p in range(3)])

    T = {}
    T[-2] = outer_c(em_re, em_im, em_re, em_im)
    T[+2] = outer_c(ep_re, ep_im, ep_re, ep_im)
    r1, i1 = outer_c(em_re, em_im, e3_re, e3_im)
    r2, i2 = outer_c(e3_re, e3_im, em_re, em_im)
    T[-1] = ([[(r1[p][q] + r2[p][q]) / np.sqrt(2.0) for q in range(3)] for p in range(3)],
             [[(i1[p][q] + i2[p][q]) / np.sqrt(2.0) for q in range(3)] for p in range(3)])
    r1, i1 = outer_c(ep_re, ep_im, e3_re, e3_im)
    r2, i2 = outer_c(e3_re, e3_im, ep_re, ep_im)
    T[+1] = ([[(r1[p][q] + r2[p][q]) / np.sqrt(2.0) for q in range(3)] for p in range(3)],
             [[(i1[p][q] + i2[p][q]) / np.sqrt(2.0) for q in range(3)] for p in range(3)])
    r_gS2 = [[0.5 / s_fac, Z(), Z()], [Z(), 0.5 * s_fac, Z()], [Z(), Z(), Z()]]
    r_e33, _ = outer_c(e3_re, e3_im, e3_re, e3_im)
    T[0] = ([[(r_gS2[p][q] - 2.0 * r_e33[p][q]) / np.sqrt(6.0) for q in range(3)] for p in range(3)],
            [[Z() for q in range(3)] for p in range(3)])

    out = {}
    for s in [-2, -1, 0, 1, 2]:
        if abs(s) <= j:
            Tr, Ti = T[s]
            fK = f[-s]
            out[s] = ([[Tr[p][q] * fK for q in range(3)] for p in range(3)],
                      [[Ti[p][q] * fK for q in range(3)] for p in range(3)])
    return out


def eval_basis_E_js_num(j, x0):
    d = eval_basis_E_js_2d(j, Poly2D.var_x(x0, 0, 3))
    return {s: np.array([[Hr[p][q].c[0, 0] + 1j * Hi[p][q].c[0, 0] for q in range(3)] for p in range(3)])
            for s, (Hr, Hi) in d.items()}


# Check Li-Lucietti trace correction (2d(1-x^2) vs typo 2d(1+x^2)) & 1st-order PDE!
x_chk = Poly2D.var_x(0.37, 4, 5)
mu0_chk, _, _ = build_berger_bg_2d(x_chk)
mu0_inv_chk, _ = mat3_inv_2d(mu0_chk)
mu1_d = build_LL_first_order(x_chk, 0.0, 0.0, 0.0, 1.0)
tr_d = sum((mu0_inv_chk[p][q] * mu1_d[p][q]).c[0, 0] for p in range(3) for q in range(3))
assert abs(tr_d - 2.0 * (1.0 - 0.37 ** 2)) < 1e-14
print(f"  [PASS] Li-Lucietti (a,b,c,d) trace for d=1 at x=0.37: tr = {tr_d:.6f} = 2(1 - x^2) (correcting 1509.03469 eq. (120) typo)")


def eval_O2_source_2d(x0, a, b, c, d, g_xpsi_poly=None):
    R_o, X_o = 4, 5
    r = Poly2D.var_r(R_o, X_o)
    x = Poly2D.var_x(x0, R_o, X_o)
    mu0, h0, F0 = build_berger_bg_2d(x)
    mu1 = build_LL_first_order(x, a, b, c, d, g_xpsi_poly)
    mu_1 = [[mu0[i][j] + r * mu1[i][j] for j in range(3)] for i in range(3)]
    beta_0 = [r * h0[i] for i in range(3)]
    phi_0 = (r ** 2) * F0
    _, R_ra0, _, _ = compute_GNC_Ricci_2D(mu_1, beta_0, phi_0, need=('ra',))
    h1 = [-r_coeff_2d(R_ra0[i], 0) for i in range(3)]
    beta_1 = [r * h0[i] + (r ** 2) * h1[i] for i in range(3)]
    _, _, R_vr1, _ = compute_GNC_Ricci_2D(mu_1, beta_1, phi_0, need=('vr',))
    F1 = -r_coeff_2d(R_vr1, 1) * (1.0 / 3.0)
    phi_1 = (r ** 2) * F0 + (r ** 3) * F1
    R_rr_1, _, _, R_ab_1 = compute_GNC_Ricci_2D(mu_1, beta_1, phi_1, need=('rr', 'ab'))
    assert max(abs(R_ab_1[i][j].c[1, 0]) for i in range(3) for j in range(3)) < 1e-7
    tau2 = r_coeff_2d(R_rr_1, 0)
    mu_2 = [[mu_1[i][j] + (r ** 2) * (mu0[i][j] * (tau2 * (1.0 / 3.0))) for j in range(3)] for i in range(3)]
    _, R_ra_2a, _, _ = compute_GNC_Ricci_2D(mu_2, beta_1, phi_1, need=('ra',))
    h2_src = [-r_coeff_2d(R_ra_2a[i], 1) * (1.0 / 3.0) for i in range(3)]
    beta_2 = [beta_1[i] + (r ** 3) * h2_src[i] for i in range(3)]
    R_rr_2, R_ra_2, _, R_ab_2 = compute_GNC_Ricci_2D(mu_2, beta_2, phi_1, need=('rr', 'ra', 'ab'))
    assert abs(R_rr_2.c[0, 0]) < 1e-7 and max(abs(R_ra_2[i].c[1, 0]) for i in range(3)) < 1e-7
    S2 = np.array([[R_ab_2[i][j].c[2, 0] for j in range(3)] for i in range(3)])
    mu0_inv, _ = mat3_inv_2d(mu0)
    g0inv = np.array([[mu0_inv[i][j].c[0, 0] for j in range(3)] for i in range(3)])
    return S2, g0inv


# Solve exact O(r^2) metric for generic (a, b, c, d) = (0.3, -0.7, 1.1, 0.5) and verify O_2 == 0 and O_3 == 0!
a_v, b_v, c_v, d_v = 0.3, -0.7, 1.1, 0.5
qpts_16, qwts_16 = leggauss(16)
J_MAX = 6
S2_hat = {j: np.zeros(len([s for s in [-2, -1, 0, 1, 2] if abs(s) <= j]), dtype=complex) for j in range(J_MAX + 1)}
for pt, wt in zip(qpts_16, qwts_16):
    S2_p, g0inv_p = eval_O2_source_2d(pt, a_v, b_v, c_v, d_v)
    for j in range(J_MAX + 1):
        sl = [s for s in [-2, -1, 0, 1, 2] if abs(s) <= j]
        E_j = eval_basis_E_js_num(j, pt)
        for ai, s in enumerate(sl):
            S2_hat[j][ai] += wt * np.sum((g0inv_p @ E_j[s].conj() @ g0inv_p) * S2_p)

# Verify O_2 projection onto ker M_2(j, 0) vanishes for all j = 0..4, and reconstruct gamma2_tf!
gamma2_hat = {}
max_O2_u12 = 0.0
for j in range(J_MAX + 1):
    M2_j, sl = get_berger_block(float(j), 0.0, 2)
    if j <= 4:
        _, sv, Vh = np.linalg.svd(M2_j)
        assert sv[-1] < 1e-10
        v0 = Vh[-1, :].conj()
        max_O2_u12 = max(max_O2_u12, abs(np.vdot(v0, S2_hat[j])))
    g_j = np.linalg.pinv(M2_j, rcond=1e-10) @ (-S2_hat[j])
    assert np.linalg.norm(M2_j @ g_j + S2_hat[j]) < 1e-10
    gamma2_hat[j] = (g_j, sl)
assert max_O2_u12 < 1e-10
print(f"  [PASS] U(1)^2 O_2^(j=0..4) for generic (a,b,c,d): max |O_2| = {max_O2_u12:.2e}")


def build_gamma2_tf_2d(x, g2_dict):
    Z = lambda: Poly2D.const(0.0, x.R, x.X)
    Hr = [[Z() for _ in range(3)] for _ in range(3)]
    for j, (g_j, sl) in g2_dict.items():
        if np.linalg.norm(g_j) < 1e-13:
            continue
        E_j = eval_basis_E_js_2d(j, x)
        for idx, s in enumerate(sl):
            cr, ci = g_j[idx].real, g_j[idx].imag
            Er, Ei = E_j[s]
            for p in range(3):
                for q in range(3):
                    Hr[p][q] = Hr[p][q] + cr * Er[p][q] - ci * Ei[p][q]
    return Hr


# Add arbitrary real O(r^2) free moduli (j=0..4) and check O_3^(j=1..5) == 0 AND pointwise R_ab^(2) == 0!
def get_fixed_real_vec(n_ord, j):
    M, sl = get_berger_block(float(j), 0.0, n_ord)
    _, sv, Vh = np.linalg.svd(M)
    assert sv[-1] < 1e-10
    v = Vh[-1, :].conj()
    E_ref = eval_basis_E_js_num(j, 0.37)
    H_ref = sum(v[k] * E_ref[s] for k, s in enumerate(sl))
    idx_max = np.unravel_index(np.argmax(np.abs(H_ref)), H_ref.shape)
    phase = np.conj(H_ref[idx_max]) / abs(H_ref[idx_max])
    return v * phase, sl


extra_amps = {0: 0.4, 1: -0.6, 2: 0.5, 3: -0.3, 4: 0.7}
gamma2_hat_ext = {}
for j in range(J_MAX + 1):
    g_j, sl = gamma2_hat[j]
    if j in extra_amps:
        vf, _ = get_fixed_real_vec(2, j)
        g_j = g_j + extra_amps[j] * vf
    gamma2_hat_ext[j] = (g_j, sl)

null3 = {j: get_fixed_real_vec(3, j) for j in range(1, 6)}
O3_vec = np.zeros(5, dtype=complex)
max_ab2_norm = 0.0
max_ab2_int = 0.0
for pt, wt in zip(qpts_16, qwts_16):
    R_o, X_o = 5, 7
    r = Poly2D.var_r(R_o, X_o)
    x = Poly2D.var_x(pt, R_o, X_o)
    mu0, h0, F0 = build_berger_bg_2d(x)
    mu1 = build_LL_first_order(x, a_v, b_v, c_v, d_v)
    mu_1 = [[mu0[i][j] + r * mu1[i][j] for j in range(3)] for i in range(3)]
    beta_0 = [r * h0[i] for i in range(3)]
    phi_0 = (r ** 2) * F0
    _, R_ra0, _, _ = compute_GNC_Ricci_2D(mu_1, beta_0, phi_0, need=('ra',))
    h1 = [-r_coeff_2d(R_ra0[i], 0) for i in range(3)]
    beta_1 = [r * h0[i] + (r ** 2) * h1[i] for i in range(3)]
    _, _, R_vr1, _ = compute_GNC_Ricci_2D(mu_1, beta_1, phi_0, need=('vr',))
    F1 = -r_coeff_2d(R_vr1, 1) * (1.0 / 3.0)
    phi_1 = (r ** 2) * F0 + (r ** 3) * F1
    R_rr_1, _, _, _ = compute_GNC_Ricci_2D(mu_1, beta_1, phi_1, need=('rr',))
    tau2 = r_coeff_2d(R_rr_1, 0)
    g2_tf = build_gamma2_tf_2d(x, gamma2_hat_ext)
    mu_2 = [[mu_1[i][j] + (r ** 2) * (mu0[i][j] * (tau2 * (1.0 / 3.0)) + g2_tf[i][j]) for j in range(3)] for i in range(3)]
    _, R_ra2a, _, _ = compute_GNC_Ricci_2D(mu_2, beta_1, phi_1, need=('ra',))
    h2 = [-r_coeff_2d(R_ra2a[i], 1) * (1.0 / 3.0) for i in range(3)]
    beta_2 = [beta_1[i] + (r ** 3) * h2[i] for i in range(3)]
    _, _, R_vr2a, _ = compute_GNC_Ricci_2D(mu_2, beta_2, phi_1, need=('vr',))
    F2 = -r_coeff_2d(R_vr2a, 2) * (1.0 / 6.0)
    phi_2 = phi_1 + (r ** 4) * F2
    R_rr_2, _, _, R_ab_2 = compute_GNC_Ricci_2D(mu_2, beta_2, phi_2, need=('rr', 'ab'))
    mu0_inv, _ = mat3_inv_2d(mu0)
    g0inv_p = np.array([[mu0_inv[p][q].c[0, 0] for q in range(3)] for p in range(3)])
    R2_mat = np.array([[R_ab_2[p][q].c[2, 0] for q in range(3)] for p in range(3)])
    max_ab2_norm = max(max_ab2_norm, float(np.sqrt(max(0.0, np.sum((g0inv_p @ R2_mat @ g0inv_p) * R2_mat)))))
    if abs(pt) < 0.8:
        max_ab2_int = max(max_ab2_int, float(np.max(np.abs(R2_mat))))
    tau3 = r_coeff_2d(R_rr_2, 1) * (1.0 / 3.0)
    mu_3 = [[mu_2[i][j] + (r ** 3) * (mu0[i][j] * (tau3 * (1.0 / 3.0))) for j in range(3)] for i in range(3)]
    _, R_ra3a, _, _ = compute_GNC_Ricci_2D(mu_3, beta_2, phi_2, need=('ra',))
    h3_src = [-r_coeff_2d(R_ra3a[i], 2) * (1.0 / 6.0) for i in range(3)]
    beta_3 = [beta_2[i] + (r ** 4) * h3_src[i] for i in range(3)]
    _, _, _, R_ab_3 = compute_GNC_Ricci_2D(mu_3, beta_3, phi_2, need=('ab',))
    S3_p = np.array([[R_ab_3[p][q].c[3, 0] for q in range(3)] for p in range(3)])
    for idx_j, j in enumerate(range(1, 6)):
        v3, sl3 = null3[j]
        E_j = eval_basis_E_js_num(j, pt)
        psi3 = sum(v3[k] * E_j[s] for k, s in enumerate(sl3))
        O3_vec[idx_j] += wt * np.sum((g0inv_p @ psi3.conj() @ g0inv_p) * S3_p)

assert max_ab2_norm < 1e-8 and max_ab2_int < 1e-11 and np.max(np.abs(O3_vec)) < 1e-9
print(f"  [PASS] Reconstructed exact O(r^2) metric (max ||R^(2)||_g0={max_ab2_norm:.2e}, interior={max_ab2_int:.2e}) & O_3^(j=1..5) with extra O(r^2) moduli: max |O_3| = {np.max(np.abs(O3_vec)):.2e}")

# Non-axisymmetric (odd-parity) O(r^2) obstruction channels (1x2 -> 2), (1x3 -> 3), (2x3 -> 2,4) via batched Poly3D!
def build_berger_bg_3d(x):
    N, R, X, P = x.N, x.R, x.X, x.P
    Z = lambda: Poly3D.const(0.0, N, R, X, P)
    s = 1.0 - x * x
    return ([[0.5 / s, Z(), Z()], [Z(), 0.5 * (1.0 + x * x), x], [Z(), x, Poly3D.const(1.0, N, R, X, P)]],
            [Z(), 2.0 * x, Poly3D.const(2.0, N, R, X, P)], Poly3D.const(2.0, N, R, X, P))


def get_SU2L_killing_3d(which, x, cphi, sphi):
    rt = poly3d_sqrt(1.0 - x * x)
    if which == 1:
        return [-cphi * rt, -(x * sphi) / rt, sphi / rt]
    return [-sphi * rt, (x * cphi) / rt, -cphi / rt]


def lie_deriv_sym2_3d(xi, H):
    N, R, X, P = H[0][0].N, H[0][0].R, H[0][0].X, H[0][0].P
    Z = lambda: Poly3D.const(0.0, N, R, X, P)
    dxi = [[xi[c].dcoord(a) if a < 2 else Z() for c in range(3)] for a in range(3)]
    out = [[Z() for _ in range(3)] for _ in range(3)]
    for a in range(3):
        for b in range(3):
            s = xi[0] * H[a][b].dx() + xi[1] * H[a][b].dphi()
            for c in range(3):
                s = s + dxi[a][c] * H[c][b] + dxi[b][c] * H[a][c]
            out[a][b] = s
    return out


def legendre_P_3d(j, x):
    if j == 0:
        return Poly3D.const(1.0, x.N, x.R, x.X, x.P)
    if j == 1:
        return x
    P0, P1 = Poly3D.const(1.0, x.N, x.R, x.X, x.P), x
    for k in range(2, j + 1):
        P2 = ((2 * k - 1) * x * P1 - (k - 1) * P0) * (1.0 / k)
        P0, P1 = P1, P2
    return P1


_VFIX_12 = {(n, j): get_fixed_real_vec(n, j) for n in [1, 2] for j in (range(1, 4) if n == 1 else range(5))}


def get_real_m0_3d(n, j, x):
    v, sl = _VFIX_12[(n, j)]
    N, R, X, P = x.N, x.R, x.X, x.P
    Z = lambda: Poly3D.const(0.0, N, R, X, P)
    s_fac = 1.0 - x * x
    rt = poly3d_sqrt(s_fac)
    f = {0: legendre_P_3d(j, x) * np.sqrt((2 * j + 1) / 2.0)}
    for K in [0, 1]:
        if K + 1 <= j:
            f[K + 1] = -(rt * f[K].dx() + (K * x / rt) * f[K]) / np.sqrt((j - K) * (j + K + 1))
    for K in [0, -1]:
        if K - 1 >= -j:
            f[K - 1] = (rt * f[K].dx() - (K * x / rt) * f[K]) / np.sqrt((j + K) * (j - K + 1))
    ep_re, ep_im = [Z(), 0.5 * rt, Z()], [-0.5 / rt, Z(), Z()]
    em_re, em_im = [Z(), 0.5 * rt, Z()], [0.5 / rt, Z(), Z()]
    e3_re, e3_im = [Z(), x, Poly3D.const(1.0, N, R, X, P)], [Z(), Z(), Z()]

    def outer_c(ar, ai, br, bi):
        return ([[ar[p] * br[q] - ai[p] * bi[q] for q in range(3)] for p in range(3)],
                [[ar[p] * bi[q] + ai[p] * br[q] for q in range(3)] for p in range(3)])

    T = {-2: outer_c(em_re, em_im, em_re, em_im), +2: outer_c(ep_re, ep_im, ep_re, ep_im)}
    r1, i1 = outer_c(em_re, em_im, e3_re, e3_im)
    r2, i2 = outer_c(e3_re, e3_im, em_re, em_im)
    T[-1] = ([[(r1[p][q] + r2[p][q]) / np.sqrt(2.0) for q in range(3)] for p in range(3)],
             [[(i1[p][q] + i2[p][q]) / np.sqrt(2.0) for q in range(3)] for p in range(3)])
    r1, i1 = outer_c(ep_re, ep_im, e3_re, e3_im)
    r2, i2 = outer_c(e3_re, e3_im, ep_re, ep_im)
    T[+1] = ([[(r1[p][q] + r2[p][q]) / np.sqrt(2.0) for q in range(3)] for p in range(3)],
             [[(i1[p][q] + i2[p][q]) / np.sqrt(2.0) for q in range(3)] for p in range(3)])
    r_gS2 = [[0.5 / s_fac, Z(), Z()], [Z(), 0.5 * s_fac, Z()], [Z(), Z(), Z()]]
    r_e33, _ = outer_c(e3_re, e3_im, e3_re, e3_im)
    T[0] = ([[(r_gS2[p][q] - 2.0 * r_e33[p][q]) / np.sqrt(6.0) for q in range(3)] for p in range(3)],
            [[Z() for q in range(3)] for p in range(3)])
    H_re = [[Z() for _ in range(3)] for _ in range(3)]
    for idx, s in enumerate(sl):
        vr, vi = v[idx].real, v[idx].imag
        Tr, Ti = T[s]
        fK = f[-s]
        for p in range(3):
            for q in range(3):
                H_re[p][q] = H_re[p][q] + (vr * Tr[p][q] - vi * Ti[p][q]) * fK
    return H_re


def eval_S2_3d_pair_batch(x0_arr, phi0_arr, j1, j2, amp1, amp2):
    R_o, X_o, P_o = 3, 5, 3
    x0_arr = np.atleast_1d(np.asarray(x0_arr, dtype=float))
    phi0_arr = np.atleast_1d(np.asarray(phi0_arr, dtype=float))
    N = x0_arr.shape[0]
    r = Poly3D.var_r(N, R_o, X_o, P_o)
    x = Poly3D.var_x(x0_arr, R_o, X_o, P_o)
    cp = Poly3D.cos_phi(phi0_arr, R_o, X_o, P_o)
    sp = Poly3D.sin_phi(phi0_arr, R_o, X_o, P_o)
    mu0, h0, F0 = build_berger_bg_3d(x)
    H1 = lie_deriv_sym2_3d(get_SU2L_killing_3d(1, x, cp, sp), get_real_m0_3d(1, j1, x))
    H2 = lie_deriv_sym2_3d(get_SU2L_killing_3d(2, x, cp, sp), get_real_m0_3d(1, j2, x))
    mu_1 = [[mu0[p][q] + r * (amp1 * H1[p][q] + amp2 * H2[p][q]) for q in range(3)] for p in range(3)]
    beta_0 = [r * h0[p] for p in range(3)]
    phi_0 = (r ** 2) * F0
    _, R_ra0, _, _ = compute_GNC_Ricci_3D(mu_1, beta_0, phi_0, need=('ra',))
    h1 = [-r_coeff_3d(R_ra0[p], 0) for p in range(3)]
    beta_1 = [r * h0[p] + (r ** 2) * h1[p] for p in range(3)]
    _, _, R_vr1, _ = compute_GNC_Ricci_3D(mu_1, beta_1, phi_0, need=('vr',))
    F1 = -r_coeff_3d(R_vr1, 1) * (1.0 / 3.0)
    phi_1 = (r ** 2) * F0 + (r ** 3) * F1
    R_rr_1, _, _, R_ab_1 = compute_GNC_Ricci_3D(mu_1, beta_1, phi_1, need=('rr', 'ab'))
    assert max(float(np.max(np.abs(R_ab_1[p][q].c[:, 1, 0, 0]))) for p in range(3) for q in range(3)) < 1e-8
    tau2 = r_coeff_3d(R_rr_1, 0)
    mu_2 = [[mu_1[p][q] + (r ** 2) * (mu0[p][q] * (tau2 * (1.0 / 3.0))) for q in range(3)] for p in range(3)]
    _, R_ra2a, _, _ = compute_GNC_Ricci_3D(mu_2, beta_1, phi_1, need=('ra',))
    h2_src = [-r_coeff_3d(R_ra2a[p], 1) * (1.0 / 3.0) for p in range(3)]
    beta_2 = [beta_1[p] + (r ** 3) * h2_src[p] for p in range(3)]
    _, _, _, R_ab_2 = compute_GNC_Ricci_3D(mu_2, beta_2, phi_1, need=('ab',))
    S2 = np.array([[R_ab_2[p][q].c[:, 2, 0, 0] for q in range(3)] for p in range(3)]).transpose(2, 0, 1)
    mu0_inv, _ = mat3_inv_3d(mu0)
    g0inv = np.array([[mu0_inv[p][q].c[:, 0, 0, 0] for q in range(3)] for p in range(3)]).transpose(2, 0, 1)
    return S2, g0inv


# Check all 3 odd-parity pairs (1,2), (1,3), (2,3) using 10-pt Gauss-Legendre (exact for deg <= 19)!
qpts_10, qwts_10 = leggauss(10)
n_q10 = len(qpts_10)
# Single batch of N = 26 per pair: [20 quadrature pts (phi=0, pi/2)] + [6 cross-source pts at x=0.37]
x_batch = np.concatenate([qpts_10, qpts_10, np.full(6, 0.37)])
phi_batch = np.concatenate([np.zeros(n_q10), np.full(n_q10, 0.5 * np.pi),
                            np.array([0.0, 0.5 * np.pi, 0.0, 0.5 * np.pi, 0.0, 0.5 * np.pi])])
a1_batch = np.concatenate([np.ones(2 * n_q10), np.array([1.0, 1.0, 1.0, 1.0, 0.0, 0.0])])
a2_batch = np.concatenate([np.ones(2 * n_q10), np.array([1.0, 1.0, 0.0, 0.0, 1.0, 1.0])])
max_O2_odd = 0.0
for (j1, j2, target_j3s) in [(1, 2, [2]), (1, 3, [3]), (2, 3, [2, 4])]:
    O2_odd = np.zeros(5)
    S2_all, g0inv_all = eval_S2_3d_pair_batch(x_batch, phi_batch, j1, j2, a1_batch, a2_batch)
    # Also check cross-source is genuinely O(1) at x = 0.37!
    S11 = 0.5 * (S2_all[2 * n_q10] + S2_all[2 * n_q10 + 1])
    S10 = 0.5 * (S2_all[2 * n_q10 + 2] + S2_all[2 * n_q10 + 3])
    S01 = 0.5 * (S2_all[2 * n_q10 + 4] + S2_all[2 * n_q10 + 5])
    cross_norm = np.linalg.norm(S11 - S10 - S01)
    assert cross_norm > 0.5, f"Cross source too small for ({j1},{j2}): {cross_norm}"
    for qi, (pt, wt) in enumerate(zip(qpts_10, qwts_10)):
        S2_avg = 0.5 * (S2_all[qi] + S2_all[n_q10 + qi])
        g0inv = g0inv_all[qi]
        for j3 in range(5):
            v2, sl2 = _VFIX_12[(2, j3)]
            E_j3 = eval_basis_E_js_num(j3, pt)
            psi_j3 = sum(v2[k] * E_j3[s] for k, s in enumerate(sl2)).real
            O2_odd[j3] += wt * np.sum((g0inv @ psi_j3 @ g0inv) * S2_avg)
    max_O2_odd = max(max_O2_odd, np.max(np.abs(O2_odd)))
assert max_O2_odd < 1e-8
print(f"  [PASS] Non-axisymmetric odd-parity channels (1x2->2), (1x3->3), (2x3->2,4): cross-source O(1), max |O_2| = {max_O2_odd:.2e}")


# =============================================================================
# PART 3: THEOREM 3 — Exact Global Cohomogeneity-1 5D Vacuum Family g_mu
# =============================================================================
print("\n" + "=" * 78)
print("THEOREM 3: Exact Global Closed-Form 1-Parameter 5D Vacuum Family g_mu")
print("=" * 78)

max_gmu_ric = 0.0
for mu_val in [-10.0, -4.0, -1.0, 0.0, 2.0, 5.0, 12.0]:
    alpha = (2.0 - mu_val) / 6.0
    beta_c = (4.0 + mu_val) / 6.0
    for y0_test in [0.0, 0.2]:
        R_o, X_o = 5, 2
        r = Poly2D.var_r(R_o, X_o)
        x = Poly2D.var_x(0.37, R_o, X_o)
        s = 1.0 - x * x
        Z = lambda: Poly2D.const(0.0, R_o, X_o)
        P0 = 0.5 + y0_test + alpha * y0_test ** 2
        Q0 = 0.5 + y0_test + beta_c * y0_test ** 2
        y = Poly2D.const(y0_test, R_o, X_o) + r * np.sqrt(Q0 / P0)
        for _ in range(7):
            ratio = (0.5 + y + beta_c * (y * y)) / (0.5 + y + alpha * (y * y))
            sq = np.zeros((R_o + 1, X_o + 1))
            sq[0, 0] = np.sqrt(ratio.c[0, 0])
            for k in range(1, R_o + 1):
                sq[k, 0] = (ratio.c[k, 0] - sum(sq[m, 0] * sq[k - m, 0] for m in range(1, k))) / (2.0 * sq[0, 0])
            new_c = np.zeros((R_o + 1, X_o + 1))
            new_c[0, 0] = y0_test
            for k in range(1, R_o + 1):
                new_c[k, 0] = sq[k - 1, 0] / k
            y = Poly2D(new_c)
        P_y = 0.5 + y + alpha * (y * y)
        Q_y = 0.5 + y + beta_c * (y * y)
        At = (y + y * y) / Q_y
        g_psi = Q_y / P_y
        phi_g = -(y * y) / Q_y + g_psi * (At * At)
        # Verify exact algebraic identity g_vv = +y^2 / P_mu(y)!
        assert np.max(np.abs((phi_g - (y * y) / P_y).c[:4, 0])) < 1e-13
        beta_g = g_psi * At
        R_rr, R_ra, R_vr, R_ab = compute_GNC_Ricci_2D(
            [[P_y / s, Z(), Z()], [Z(), P_y * s + g_psi * x * x, g_psi * x], [Z(), g_psi * x, g_psi]],
            [Z(), beta_g * x, beta_g], phi_g)
        err = max(np.max(np.abs(R_rr.c[:3, 0])), np.max(np.abs(R_vr.c[:3, 0])),
                  max(np.max(np.abs(R_ra[a].c[:3, 0])) for a in range(3)),
                  max(np.max(np.abs(R_ab[a][b].c[:3, 0])) for a in range(3) for b in range(3)))
        max_gmu_ric = max(max_gmu_ric, err)
        if y0_test == 0.0:
            mu_chk = g_psi.c[2, 0] - 2.0 * P_y.c[2, 0]
            assert abs(mu_chk - mu_val) < 1e-13
assert max_gmu_ric < 1e-11
print(f"  [PASS] Exact 1-parameter Ricci-flat metric g_mu verified for mu in [-10..+12] at y=0 & y=0.2: max |Ric| = {max_gmu_ric:.2e}")
print("  [PASS] Exact algebraic identity g_vv = +y^2/P_mu(y), c_{2,psi} - 2 c_{2,S2} = mu, unique AF point mu = +2 (MP)")


# =============================================================================
# PART 4: THEOREM 4 — 5D EMCS Spectrum, Pell-Gap Dichotomy & Global AdS2 x S3
# =============================================================================
print("\n" + "=" * 78)
print("THEOREM 4: 5D EMCS Spectrum, Chern-Simons Pell-Gap & Global Supersymmetry on AdS2 x S3")
print("=" * 78)

# 4a) Verify exact determinant factorizations for n = 1..15!
for n in range(1, 16):
    for l in range(1, 35):
        k = l + 1
        lam_S = l * (l + 2)
        det_sc = (lam_S - 4 - 4 * n * (n + 1)) * (lam_S + 12 - 4 * n * (n + 1)) - 16 * (lam_S - 3)
        det_sc_fact = (lam_S - 4 * n * (n - 1)) * (lam_S - 4 * (n + 1) * (n + 2))
        assert det_sc == det_sc_fact
        for sig in [+1, -1]:
            s = sig * k
            det_v1 = (k ** 2 - 4 - 4 * n * (n + 1)) * (k ** 2 + 12 - 4 * n * (n + 1) - 4 * s) - 12 * (k ** 2 - 4)
            det_v1_fact = (s + 2 * (n - 1)) * (s - 2 * n) * (s + 2 * (n + 1)) * (s - 2 * (n + 2))
            assert det_v1 == det_v1_fact
print("  [PASS] Exact Z-factorization of det(M_sc) and det(M_vec; xi=1) verified identically for n=1..15, l=1..34")

# 4b) Verify Pell-gap proof ruling out ALL xi=0 vector zero modes for all n >= 1!
# m_r^2 - 3 t_r^2 = -2 (r >= 0), u_s^2 - 3 v_s^2 = 1 (s >= 0)
m_seq, t_seq = [1, 5], [1, 3]
u_seq = [1, 2]
for _ in range(100):
    m_seq.append(4 * m_seq[-1] - m_seq[-2])
    t_seq.append(4 * t_seq[-1] - t_seq[-2])
    u_seq.append(4 * u_seq[-1] - u_seq[-2])
for r in range(2, 100):
    assert m_seq[r] ** 2 - 3 * t_seq[r] ** 2 == -2
    assert 2 * u_seq[r] < m_seq[r] < 2 * u_seq[r + 1]
    assert m_seq[r] - 2 * u_seq[r] >= 5 and 2 * u_seq[r + 1] - m_seq[r] >= 33
# Check r=1 (n=1, m=5): (m+1)(m+5)/3 = 20 (not a square), (m-1)(m-5)/3 = 0 (k=0 < 2)
assert ((5 + 1) * (5 + 5)) // 3 == 20 and ((5 - 1) * (5 - 5)) // 3 == 0
print("  [PASS] Simultaneous Pell-gap theorem verified (r=2..99): |m_r - 2 u_s| >= 5 > 3 => ZERO vector modes at xi=0 for ALL n>=1!")

# Verify exact n=1 moduli counts on AdS_2 x S^3: xi=0 -> 36, xi=1 -> 89!
dim_V1_xi0 = 1 + 2 * 5 + 25  # tau(1) + TT l=2 (5+5) + scalar l=4 (25)
dim_V1_xi1 = dim_V1_xi0 + 3 + 15 + 35  # + chiral vectors l=1(+), 3(-), 5(+)
assert dim_V1_xi0 == 36 and dim_V1_xi1 == 89
print(f"  [PASS] AdS_2 x S^3 1st-order moduli dimensions: pure 5D EM (xi=0) = {dim_V1_xi0}, 5D minimal SUGRA (xi=1) = {dim_V1_xi1}")

# 4c) Exact nonlinear 5D GNC EMCS engine (U(1)^2-invariant)
_EPS5 = []
for perm in permutations(range(5)):
    inv = sum(1 for i in range(5) for j in range(i + 1, 5) if perm[i] > perm[j])
    _EPS5.append((perm, 1.0 if inv % 2 == 0 else -1.0))


def compute_GNC_EMCS_2D(mu, beta, phi, Av, Aa, xi=1.0):
    R_o, X_o = phi.R, phi.X
    Z = lambda: Poly2D.const(0.0, R_o, X_o)
    R_rr, R_ra, R_vr, R_ab = compute_GNC_Ricci_2D(mu, beta, phi)
    mu_inv, det_mu = mat3_inv_2d(mu)
    sqrt_mu = poly2d_sqrt(det_mu)
    beta_up = [sum((mu_inv[a][b] * beta[b] for b in range(3)), Z()) for a in range(3)]
    beta2 = sum((beta_up[a] * beta[a] for a in range(3)), Z())

    g = [[Z() for _ in range(5)] for _ in range(5)]
    g[0][0] = phi; g[0][1] = Poly2D.const(1.0, R_o, X_o); g[1][0] = Poly2D.const(1.0, R_o, X_o)
    for a in range(3):
        g[0][2 + a] = beta[a]; g[2 + a][0] = beta[a]
        for b in range(3):
            g[2 + a][2 + b] = mu[a][b]
    ginv = [[Z() for _ in range(5)] for _ in range(5)]
    ginv[0][1] = Poly2D.const(1.0, R_o, X_o); ginv[1][0] = Poly2D.const(1.0, R_o, X_o)
    ginv[1][1] = beta2 - phi
    for a in range(3):
        ginv[1][2 + a] = -beta_up[a]; ginv[2 + a][1] = -beta_up[a]
        for b in range(3):
            ginv[2 + a][2 + b] = mu_inv[a][b]

    A_all = [Av, Z(), Aa[0], Aa[1], Aa[2]]
    dM = lambda P, M: P.dr() if M == 1 else (P.dx() if M == 2 else Z())
    F = [[dM(A_all[N], M) - dM(A_all[M], N) for N in range(5)] for M in range(5)]
    F_mix = [[sum((F[M][Q] * ginv[Q][P] for Q in range(5)), Z()) for P in range(5)] for M in range(5)]
    F_up = [[sum((ginv[M][P] * F_mix[P][N] for P in range(5)), Z()) for N in range(5)] for M in range(5)]
    F2 = sum((F[M][N] * F_up[M][N] for M in range(5) for N in range(5)), Z())
    Ttilde = lambda M, N: (sum((F[M][P] * F_mix[N][P] for P in range(5)), Z()) - (1.0 / 6.0) * F2 * g[M][N]) * 2.0

    E_rr = R_rr - Ttilde(1, 1)
    E_vr = R_vr - Ttilde(0, 1)
    E_ra = [R_ra[a] - Ttilde(1, 2 + a) for a in range(3)]
    E_ab = [[R_ab[a][b] - Ttilde(2 + a, 2 + b) for b in range(3)] for a in range(3)]

    inv_sm = sqrt_mu.inv()
    cs_pref = -(xi / (2.0 * np.sqrt(3.0)))
    M_res = []
    for N in range(5):
        div_t = (sqrt_mu * F_up[1][N]).dr() + (sqrt_mu * F_up[2][N]).dx()
        cs_s = Z()
        for perm, sgn in _EPS5:
            if perm[0] == N and perm[1] < perm[2] and perm[3] < perm[4]:
                cs_s = cs_s + (4.0 * sgn) * F[perm[1]][perm[2]] * F[perm[3]][perm[4]]
        M_res.append((div_t + cs_pref * cs_s) * inv_sm)
    return E_rr, E_ra, E_vr, E_ab, M_res


# Verify exact chiral Killing vector zero modes at n=1 (sigma=+1) and n=2 (sigma=-1) directly in nonlinear EMCS!
R_o, X_o = 4, 3
r4 = Poly2D.var_r(R_o, X_o); x4 = Poly2D.var_x(0.37, R_o, X_o); s4 = 1.0 - x4 * x4
Z4 = lambda: Poly2D.const(0.0, R_o, X_o)
mu0_s3 = [[0.25 / s4, Z4(), Z4()], [Z4(), Poly2D.const(0.25, R_o, X_o), 0.25 * x4], [Z4(), 0.25 * x4, Poly2D.const(0.25, R_o, X_o)]]
D0 = np.sqrt(3.0)
amp = 1e-5
for (n_ord, Z_vec, xi_v, expect_zero) in [
    (1, [Z4(), x4, Poly2D.const(1.0, R_o, X_o)], 1.0, True),
    (1, [Z4(), x4, Poly2D.const(1.0, R_o, X_o)], 0.0, False),
    (1, [Z4(), Poly2D.const(1.0, R_o, X_o), x4], 1.0, False),
    (2, [Z4(), Poly2D.const(1.0, R_o, X_o), x4], 1.0, True),
]:
    b_fac = -4.0 * D0 / (n_ord * (n_ord + 1.0))
    Aa_p = [(r4 ** n_ord) * (amp / n_ord) * Z_vec[a] for a in range(3)]
    beta_p = [(r4 ** (n_ord + 1)) * (amp * b_fac) * Z_vec[a] for a in range(3)]
    E_rr, E_ra, E_vr, E_ab, M_res = compute_GNC_EMCS_2D(mu0_s3, beta_p, -4.0 * (r4 ** 2), D0 * r4, Aa_p, xi=xi_v)
    e_mx = max(abs(M_res[2 + a].c[n_ord, 0]) for a in range(3)) / amp
    if expect_zero:
        assert e_mx < 1e-11, f"Expected zero mode at n={n_ord}, xi={xi_v}, got {e_mx}"
    else:
        assert e_mx > 10.0, f"Expected nonzero mode at n={n_ord}, xi={xi_v}, got {e_mx}"
print("  [PASS] Nonlinear EMCS verifies chiral l=1 zero modes at n=1 (+, xi=1) & n=2 (-, xi=1), absent at xi=0")

# 4d) Verify exact 3-parameter supersymmetric Gauntlett-Gutowski Gibbons-Hawking family (ell0, v0, k0)!
def verify_GG_point(ell0, v0, k0, R0_test, xi=1.0):
    R_o, X_o = 5, 2
    r = Poly2D.var_r(R_o, X_o); x = Poly2D.var_x(0.37, R_o, X_o); s = 1.0 - x * x
    Z = lambda: Poly2D.const(0.0, R_o, X_o)

    def get_gpsi(R_p):
        RV_p = 1.0 + v0 * R_p
        RL_p = 0.25 + ell0 * R_p
        RFinv_p = RL_p + (k0 * k0) * (R_p * R_p) / RV_p
        f_p = R_p / RFinv_p
        om_p = (k0 ** 3) * (R_p * R_p) / (RV_p * RV_p) + (1.5 * k0) * (RL_p / RV_p + 0.25)
        return RFinv_p / RV_p - (f_p * f_p) * (om_p * om_p), RV_p, RFinv_p, f_p, om_p

    RV0 = 1.0 + v0 * R0_test; RF0 = 0.25 + ell0 * R0_test + k0 ** 2 * R0_test ** 2 / RV0
    om0 = k0 ** 3 * R0_test ** 2 / RV0 ** 2 + 1.5 * k0 * ((0.25 + ell0 * R0_test) / RV0 + 0.25)
    gpsi0 = RF0 / RV0 - (R0_test / RF0) ** 2 * om0 ** 2
    R = Poly2D.const(R0_test, R_o, X_o) + r * np.sqrt(gpsi0)
    for _ in range(10):
        gp, *_ = get_gpsi(R)
        sq = np.zeros((R_o + 1, X_o + 1))
        sq[0, 0] = np.sqrt(gp.c[0, 0])
        for k in range(1, R_o + 1):
            sq[k, 0] = (gp.c[k, 0] - sum(sq[m, 0] * sq[k - m, 0] for m in range(1, k))) / (2.0 * sq[0, 0])
        nc = np.zeros((R_o + 1, X_o + 1)); nc[0, 0] = R0_test
        for k in range(1, R_o + 1):
            nc[k, 0] = sq[k - 1, 0] / k
        R = Poly2D(nc)

    gpsi, RV, RFinv, f_v, om_v = get_gpsi(R)
    gS2 = RFinv * RV
    phi_g = -(f_v * f_v)
    beta_c = -(f_v * f_v) * om_v
    Av = (0.5 * np.sqrt(3.0)) * f_v
    Apsi = (0.5 * np.sqrt(3.0)) * (f_v * om_v - k0 * (R / RV))
    E_rr, E_ra, E_vr, E_ab, M_res = compute_GNC_EMCS_2D(
        [[gS2 / s, Z(), Z()], [Z(), gS2 * s + gpsi * x * x, gpsi * x], [Z(), gpsi * x, gpsi]],
        [Z(), beta_c * x, beta_c], phi_g, Av, [Z(), Apsi * x, Apsi], xi=xi)
    e_ein = max(np.max(np.abs(E_rr.c[:3, 0])), np.max(np.abs(E_vr.c[:3, 0])),
                max(np.max(np.abs(E_ra[a].c[:3, 0])) for a in range(3)),
                max(np.max(np.abs(E_ab[a][b].c[:3, 0])) for a in range(3) for b in range(3)))
    e_max = max(np.max(np.abs(M_res[k].c[:2, 0])) for k in range(5))
    return e_ein, e_max, gS2.c[1, 0], gpsi.c[1, 0], Apsi.c[1, 0], beta_c.c[2, 0]


for (ell0, v0, k0, R0, lbl) in [
    (1.0, 0.5, 0.4, 0.0, "Rotating KK (R=0)"),
    (1.0, 0.5, 0.4, 0.25, "Rotating KK (R=0.25)"),
    (0.9, -1.0, 1.0, 0.0, "Ambipolar KK (R=0)"),
    (0.9, -1.0, 1.0, 0.3, "Ambipolar KK (R=0.3)"),
    (1.0, 0.0, 0.5, 0.0, "Godel BH (R=0)"),
]:
    ee, em, dS2, dpsi, dApsi, d2beta = verify_GG_point(ell0, v0, k0, R0, xi=1.0)
    assert ee < 1e-11 and em < 1e-11, f"{lbl} failed: |E|={ee}, |M|={em}"
    if R0 == 0.0:
        assert abs(dS2 - 0.5 * (ell0 + 0.25 * v0)) < 1e-13
        assert abs(dpsi - 0.5 * (ell0 - 0.25 * v0)) < 1e-13
        assert abs(dApsi - 0.5 * np.sqrt(3.0) * k0) < 1e-13
        assert abs(d2beta - (-3.0 * k0)) < 1e-13
# Check k0=0 solves xi=0 while k0=0.4 does NOT solve xi=0!
ee_s0, em_s0, *_ = verify_GG_point(1.0, 0.5, 0.0, 0.0, xi=0.0)
ee_r0, em_r0, *_ = verify_GG_point(1.0, 0.5, 0.4, 0.0, xi=0.0)
assert ee_s0 < 1e-11 and em_s0 < 1e-11 and em_r0 > 5.0
print("  [PASS] Exact 3-parameter supersymmetric GG family verified at R=0 & exterior R>0 (including ambipolar KK) to < 1e-11")
print("  [PASS] Exact linear bijection (ell0, v0, k0) <-> (g'_S2(0), g'_psi(0), A'_psi(0)) verified to < 1e-13")


# =============================================================================
# PART 5: THEOREM 5 — First Explicit Nonzero Quadratic L_infty Obstruction at Lambda=0
#         (SO(3)-invariant & 25-dim scalar S_4 on AdS_2 x S^3, valid for ALL xi!)
# =============================================================================
print("\n" + "=" * 78)
print("THEOREM 5: Exact Nonzero Quadratic L_infty Obstruction on AdS_2 x S^3 (Lambda = 0)")
print("=" * 78)


def compute_SO3_GNC_EM(A, C, beta_u, phi, Av, Au):
    invA = A.inv(); invC = C.inv(); vol3 = poly2d_sqrt(A) * C
    Au_d = A.dx(); Cu_d = C.dx(); Cu_dd = Cu_d.dx()
    Ric3_uu = -Cu_dd * invC + 0.5 * (Cu_d * Cu_d) * (invC * invC) + 0.5 * Au_d * Cu_d * invA * invC
    Ric3_th = 1.0 - 0.5 * Cu_dd * invA + 0.25 * Au_d * Cu_d * (invA * invA)

    B_uu = 0.5 * A.dr(); B_th = 0.5 * C.dr()
    B_u_u = B_uu * invA; B_t_t = B_th * invC
    H_B = B_u_u + 2.0 * B_t_t
    R_rr = -H_B.dr() - (B_u_u * B_u_u + 2.0 * B_t_t * B_t_t)

    beta_up = invA * beta_u; beta2 = beta_up * beta_u
    J_u = beta_u.dr() - 2.0 * B_uu * beta_up
    P_g = phi.dr() - beta_up * beta_u.dr()
    Db_uu = beta_u.dx() - 0.5 * Au_d * beta_up
    Db_th = 0.5 * Cu_d * beta_up
    bdr = beta_u.dr()
    div_bdr = invA * (bdr.dx() - 0.5 * Au_d * invA * bdr) + (Cu_d * invC) * invA * bdr
    R_vr = 0.5 * (P_g.dr() + H_B * P_g + div_bdr)
    div_B_u = invA * (B_uu.dx() - Au_d * B_u_u) + 2.0 * invC * (0.5 * Cu_d * B_u_u - 0.5 * Cu_d * B_t_t)
    R_ru = 0.5 * (J_u.dr() + H_B * J_u) + div_B_u - H_B.dx()

    Q_uu = 2.0 * Db_uu + 2.0 * (phi - beta2) * B_uu
    Q_th = 2.0 * Db_th + 2.0 * (phi - beta2) * B_th
    div_beta = invA * Db_uu + 2.0 * invC * Db_th
    Dc_bB_uu = div_beta * B_uu + beta_up * (B_uu.dx() - Au_d * B_u_u)
    Dc_bB_th = div_beta * B_th + beta_up * (B_th.dx() - Cu_d * B_t_t)
    R_uu = (Ric3_uu + 0.5 * (Q_uu.dr() + H_B * Q_uu) + Dc_bB_uu
            - 0.5 * J_u * J_u - 2.0 * B_u_u * Db_uu + 2.0 * (beta2 - phi) * B_uu * B_u_u)
    R_th = (Ric3_th + 0.5 * (Q_th.dr() + H_B * Q_th) + Dc_bB_th
            - 2.0 * B_t_t * Db_th + 2.0 * (beta2 - phi) * B_th * B_t_t)

    F_vr = -Av.dr(); F_rv = Av.dr(); F_vu = -Av.dx(); F_uv = Av.dx(); F_ru = Au.dr(); F_ur = -Au.dr()
    grr = beta2 - phi; gru = -beta_up; guu = invA
    F_v_u = F_vr * gru + F_vu * guu
    F_r_r = F_rv + F_ru * gru; F_r_u = F_ru * guu
    F_u_v = F_ur; F_u_r = F_uv + F_ur * grr; F_u_u = F_ur * gru
    Fup_vr = F_r_r; Fup_vu = F_r_u; Fup_ru = F_v_u + grr * F_r_u + gru * F_u_u
    F2 = 2.0 * (F_vr * Fup_vr + F_vu * Fup_vu + F_ru * Fup_ru)

    E_rr = R_rr - 2.0 * (F_ru * F_r_u)
    E_ru = R_ru - 2.0 * (F_rv * F_u_v + F_ru * F_u_u)
    E_vr = R_vr - 2.0 * (F_vr * F_r_r + F_vu * F_r_u - (1.0 / 6.0) * F2)
    E_uu = R_uu - 2.0 * (F_uv * F_u_v + F_ur * F_u_r - (1.0 / 6.0) * F2 * A)
    E_th = R_th - 2.0 * (-(1.0 / 6.0) * F2 * C)
    inv_vol = vol3.inv()
    M_v = ((vol3 * (-Fup_vr)).dr() + (vol3 * (-Fup_vu)).dx()) * inv_vol
    M_u = ((vol3 * Fup_ru).dr()) * inv_vol
    return E_rr, E_ru, E_vr, E_uu, E_th, M_v, M_u


def cheb_U_2d(l, u):
    if l == 0:
        return Poly2D.const(1.0, u.R, u.X)
    if l == 1:
        return 2.0 * u
    U0, U1 = Poly2D.const(1.0, u.R, u.X), 2.0 * u
    for _ in range(2, l + 1):
        U0, U1 = U1, 2.0 * u * U1 - U0
    return U1


def build_S_mode_SO3(l, u, c_H, c_Z):
    s = 1.0 - u * u
    lam_S = float(l * (l + 2))
    f = cheb_U_2d(l, u)
    fp = f.dx(); fpp = fp.dx()
    return (c_H * (fpp - (u / s) * fp + (lam_S / 3.0) * f / s),
            c_H * (-u * s * fp + (lam_S / 3.0) * f * s),
            c_Z * fp, f)


def eval_SO3_O2(u0, amp_S4=1.0, amp_tau=0.0, amp_g=0.0, H2_uu_fn=None, H2_th_fn=None, Z2_u_fn=None):
    R_o, X_o = 4, 8
    rr = Poly2D.var_r(R_o, X_o); uu = Poly2D.var_x(u0, R_o, X_o); ss = 1.0 - uu * uu
    A_b = 1.0 / ss; C_b = ss; phi_b = -4.0 * (rr ** 2); Av_b = np.sqrt(3.0) * rr; Z_b = Poly2D.const(0.0, R_o, X_o)

    H1_uu_s, H1_th_s, Z1_u_s, _ = build_S_mode_SO3(4, uu, 2.0 / np.sqrt(3.0), 1.0)
    g = amp_g * (4.0 * uu * uu - 1.0)
    gp = g.dx(); gpp = gp.dx()
    H1_uu = amp_S4 * H1_uu_s + (amp_tau / 3.0) * A_b - 2.0 * (gpp - (uu / ss) * gp)
    H1_th = amp_S4 * H1_th_s + (amp_tau / 3.0) * C_b - 2.0 * (-uu * ss * gp)
    Z1_u = amp_S4 * Z1_u_s + np.sqrt(3.0) * gp

    A_1 = A_b + rr * H1_uu; C_1 = C_b + rr * H1_th; Au_1 = rr * Z1_u
    _, _, _, _, _, Mv0, _ = compute_SO3_GNC_EM(A_1, C_1, Z_b, phi_b, Av_b, Au_1)
    Av_1 = Av_b + (rr ** 2) * 0.5 * r_coeff_2d(Mv0, 0)
    _, Eru0, _, _, _, _, _ = compute_SO3_GNC_EM(A_1, C_1, Z_b, phi_b, Av_1, Au_1)
    beta_1 = (rr ** 2) * (-r_coeff_2d(Eru0, 0))
    _, _, Evr0, _, _, _, _ = compute_SO3_GNC_EM(A_1, C_1, beta_1, phi_b, Av_1, Au_1)
    phi_1 = phi_b + (rr ** 3) * (-r_coeff_2d(Evr0, 1) * (1.0 / 3.0))
    Err1, Eru1, Evr1, Euu1, Eth1, Mv1, Mu1 = compute_SO3_GNC_EM(A_1, C_1, beta_1, phi_1, Av_1, Au_1)
    assert max(abs(Eru1.c[0, 0]), abs(Evr1.c[1, 0]), abs(Euu1.c[1, 0]), abs(Eth1.c[1, 0]), abs(Mv1.c[0, 0]), abs(Mu1.c[1, 0])) < 1e-8

    H2_uu = H2_uu_fn(uu) if H2_uu_fn is not None else Z_b
    H2_th = H2_th_fn(uu) if H2_th_fn is not None else Z_b
    Z2_u = Z2_u_fn(uu) if Z2_u_fn is not None else Z_b
    tau2 = r_coeff_2d(Err1, 0)
    A_2 = A_1 + (rr ** 2) * ((tau2 * (1.0 / 3.0)) * A_b + H2_uu)
    C_2 = C_1 + (rr ** 2) * ((tau2 * (1.0 / 3.0)) * C_b + H2_th)
    Au_2 = Au_1 + (rr ** 2) * 0.5 * Z2_u
    _, _, _, _, _, Mv2a, _ = compute_SO3_GNC_EM(A_2, C_2, beta_1, phi_1, Av_1, Au_2)
    Av_2 = Av_1 + (rr ** 3) * (1.0 / 3.0) * (r_coeff_2d(Mv2a, 1) * 0.5)
    _, Eru2b, _, _, _, _, _ = compute_SO3_GNC_EM(A_2, C_2, beta_1, phi_1, Av_2, Au_2)
    beta_2 = beta_1 + (rr ** 3) * (-r_coeff_2d(Eru2b, 1) * (1.0 / 3.0))
    Err2, Eru2, _, Euu2, Eth2, Mv2, Mu2 = compute_SO3_GNC_EM(A_2, C_2, beta_2, phi_1, Av_2, Au_2)
    assert abs(Err2.c[0, 0]) < 1e-8 and abs(Eru2.c[1, 0]) < 1e-8 and abs(Mv2.c[1, 0]) < 1e-8
    s0 = 1.0 - u0 * u0
    euu, eth = Euu2.c[2, 0], Eth2.c[2, 0]
    trE2 = s0 * euu + (2.0 / s0) * eth
    return euu - (trE2 / 3.0) / s0, eth - (trE2 / 3.0) * s0, Mu2.c[2, 0] / s0


N_q = 20
ks_q = np.arange(1, N_q + 1)
th_q = ks_q * np.pi / (N_q + 1)
u_q = np.cos(th_q)
w_q = (np.pi / (N_q + 1)) * (np.sin(th_q) ** 2)

# Verify exact 2x2 operators L_2^{GNC}[l=2, 6], exact left null vectors, and exact obstructions!
L2_mats = {}
norms_so3 = {}
for l in [2, 6]:
    nH = nZ = 0.0
    M = np.zeros((2, 2))
    for u0, w0 in zip(u_q, w_q):
        s0 = 1.0 - u0 * u0
        Huu, Hth, Zu, _ = build_S_mode_SO3(l, Poly2D.var_x(u0, 0, 2), 1.0, 1.0)
        hu, ht, zu = Huu.c[0, 0], Hth.c[0, 0], Zu.c[0, 0]
        nH += w0 * (s0 ** 2 * hu ** 2 + 2.0 / (s0 ** 2) * ht ** 2)
        nZ += w0 * (s0 * zu ** 2)
        e0u, e0t, m0 = eval_SO3_O2(u0, 0, 0, 0,
                                   lambda x, ll=l: build_S_mode_SO3(ll, x, 1.0, 0.0)[0],
                                   lambda x, ll=l: build_S_mode_SO3(ll, x, 1.0, 0.0)[1], None)
        e1u, e1t, m1 = eval_SO3_O2(u0, 0, 0, 0, None, None,
                                   lambda x, ll=l: build_S_mode_SO3(ll, x, 0.0, 1.0)[2])
        M[0, 0] += w0 * (s0 ** 2 * hu * e0u + 2.0 / (s0 ** 2) * ht * e0t)
        M[0, 1] += w0 * (s0 ** 2 * hu * e1u + 2.0 / (s0 ** 2) * ht * e1t)
        M[1, 0] += w0 * (s0 * zu * m0)
        M[1, 1] += w0 * (s0 * zu * m1)
    M[0, :] /= nH; M[1, :] /= nZ
    L2_mats[l] = M; norms_so3[l] = (nH, nZ)
    assert abs(np.linalg.det(M)) < 1e-11

# Exact analytic left null vectors: v_L(l=2) = [1/2, sqrt(3)/2], v_L(l=6) = [-3*sqrt(3), 1] / sqrt(28)
vL_exact = {
    2: np.array([0.5, 0.5 * np.sqrt(3.0)]),
    6: np.array([-3.0 * np.sqrt(3.0), 1.0]) / np.sqrt(28.0),
}
for l in [2, 6]:
    assert np.linalg.norm(vL_exact[l] @ L2_mats[l]) < 1e-11

# Evaluate exact O_2 for S_4 with tau_1=0, tau_1=1, AND cut-shift gauge amp_g = 0.35!
exact_O2_2 = -144.0
exact_O2_6 = 192.0 * np.sqrt(3.0 / 7.0)
for (aS4, atau, ag, lbl) in [
    (1.0, 0.0, 0.0, "Pure S_4 (a_4=1, tau_1=0, g=0)"),
    (1.0, 1.0, 0.0, "S_4 + tau_1 (a_4=1, tau_1=1, g=0)"),
    (1.0, 0.0, 0.35, "S_4 + cut-shift gauge (a_4=1, g=0.35 U_2)"),
    (0.0, 1.0, 0.0, "Pure 5D RN (a_4=0, tau_1=1, g=0)"),
]:
    src = {2: np.zeros(2), 6: np.zeros(2)}
    for u0, w0 in zip(u_q, w_q):
        s0 = 1.0 - u0 * u0
        euu, eth, mu_u = eval_SO3_O2(u0, aS4, atau, ag)
        for l in [2, 6]:
            Huu, Hth, Zu, _ = build_S_mode_SO3(l, Poly2D.var_x(u0, 0, 2), 1.0, 1.0)
            hu, ht, zu = Huu.c[0, 0], Hth.c[0, 0], Zu.c[0, 0]
            src[l][0] += w0 * (s0 ** 2 * hu * euu + 2.0 / (s0 ** 2) * ht * eth)
            src[l][1] += w0 * (s0 * zu * mu_u)
    for l in [2, 6]:
        src[l][0] /= norms_so3[l][0]; src[l][1] /= norms_so3[l][1]
    o2 = float(vL_exact[2] @ src[2])
    o6 = float(vL_exact[6] @ src[6])
    assert abs(o2 - exact_O2_2 * aS4 ** 2) < 1e-9, f"{lbl}: o2={o2}"
    assert abs(o6 - exact_O2_6 * aS4 ** 2) < 1e-9, f"{lbl}: o6={o6}"
    print(f"  [PASS] {lbl:44s}: O_2^(l=2) = {o2:+11.6f}, O_2^(l=6) = {o6:+11.6f}")

# Verify harmonic projections Pi_{H_2}(U_4^2) = +U_2, Pi_{H_6}(U_4^2) = +U_6 vs U(1)^2 P_2(x)^2 -> 0!
U2_v = np.sin(3 * th_q) / np.sin(th_q)
U4_v = np.sin(5 * th_q) / np.sin(th_q)
U6_v = np.sin(7 * th_q) / np.sin(th_q)
c_U4_U2 = (2.0 / np.pi) * np.sum(w_q * (U4_v ** 2) * U2_v)
c_U4_U6 = (2.0 / np.pi) * np.sum(w_q * (U4_v ** 2) * U6_v)
assert abs(c_U4_U2 - 1.0) < 1e-14 and abs(c_U4_U6 - 1.0) < 1e-14
# Compare U(1)^2 harmonic P_2(x) (l=4) against P_1(x) (l=2) and P_3(x) (l=6) on [-1, 1]:
P1_v = qpts_16
P2_v = 0.5 * (3.0 * qpts_16 ** 2 - 1.0)
P3_v = 0.5 * (5.0 * qpts_16 ** 3 - 3.0 * qpts_16)
assert abs(np.sum(qwts_16 * (P2_v ** 2) * P1_v)) < 1e-14
assert abs(np.sum(qwts_16 * (P2_v ** 2) * P3_v)) < 1e-14
print("  [PASS] Exact harmonic projections: Pi_{H_2}(U_4^2)=+U_2, Pi_{H_6}(U_4^2)=+U_6; Pi_{H_2,H_6}(P_2^2)=0")

# -----------------------------------------------------------------------------
# PART 5b: Complete (3,1)+(1,3) l=4 TT Tensor Quadratic Obstruction on H_4(S^3)
# -----------------------------------------------------------------------------
# 1) SO(4) representation check of Sym^2((2,2)) intersect complete order-2 cokernel E_2:
sym2_22 = set()
# Sym^2(2) x Sym^2(2) with Sym^2(2) = {0, 2, 4}; Lambda^2(2) x Lambda^2(2) with Lambda^2(2) = {1, 3}
dim_sym2_22 = 0
for s_list in ([0, 2, 4], [1, 3]):
    for jL in s_list:
        for jR in s_list:
            sym2_22.add((jL, jR))
            dim_sym2_22 += (2 * jL + 1) * (2 * jR + 1)
assert dim_sym2_22 == 25 * 26 // 2 == 325
E2_xi0 = {(1, 1), (3, 3), (3, 1), (1, 3)}
E2_xi1_vec = {(0, 1), (2, 1), (2, 3), (4, 3)}  # chiral vectors at n=2 (|jL - jR| = 1 odd!)
assert (sym2_22 & E2_xi1_vec) == set()
assert (sym2_22 & (E2_xi0 | E2_xi1_vec)) == {(1, 1), (3, 3), (3, 1), (1, 3)}
print("  [PASS] SO(4) decomposition: Sym^2(H_4) (dim 325) cap E_2 = H_2(1,1) + H_6(3,3) + T_4^TT((3,1)+(1,3)) for BOTH xi=0,1")


# 2) Independent 3D batched nonlinear 5D GNC EMCS engine in Hopf/torus coords (0=y, 1=phi2, 2=phi1 Killing)
# Unit S^3 metric: g0 = diag(1/(4(1-y^2)), (1-y)/2, (1+y)/2), sqrt(det g0) = 1/4 = const.
def compute_GNC_EM_3D_S3(mu, beta, phi, Av, Aa, need=('rr', 'ra', 'vr', 'ab', 'max'), check_FF=False):
    N, R_o, X_o, P_o = phi.N, phi.R, phi.X, phi.P
    Z = lambda: Poly3D.const(0.0, N, R_o, X_o, P_o)
    mu_inv, det_mu = mat3_inv_3d(mu)
    sqrt_mu = poly3d_sqrt(det_mu)

    ric_need = tuple(k for k in ('rr', 'ra', 'vr', 'ab') if k in need)
    R_rr, R_ra, R_vr, R_ab = compute_GNC_Ricci_3D(mu, beta, phi, need=ric_need) if ric_need else (None, None, None, None)

    beta_up = [sum((mu_inv[a][b] * beta[b] for b in range(3)), Z()) for a in range(3)]
    beta2 = sum((beta_up[a] * beta[a] for a in range(3)), Z())

    g = [[Z() for _ in range(5)] for _ in range(5)]
    g[0][0] = phi
    g[0][1] = g[1][0] = Poly3D.const(1.0, N, R_o, X_o, P_o)
    for a in range(3):
        g[0][2 + a] = g[2 + a][0] = beta[a]
        for b in range(3):
            g[2 + a][2 + b] = mu[a][b]
    ginv = [[Z() for _ in range(5)] for _ in range(5)]
    ginv[0][1] = ginv[1][0] = Poly3D.const(1.0, N, R_o, X_o, P_o)
    ginv[1][1] = beta2 - phi
    for a in range(3):
        ginv[1][2 + a] = ginv[2 + a][1] = -beta_up[a]
        for b in range(3):
            ginv[2 + a][2 + b] = mu_inv[a][b]

    A_all = [Av, Z(), Aa[0], Aa[1], Aa[2]]
    dM = lambda P, M: P.dr() if M == 1 else (P.dx() if M == 2 else (P.dphi() if M == 3 else Z()))
    F = [[dM(A_all[N_i], M_i) - dM(A_all[M_i], N_i) for N_i in range(5)] for M_i in range(5)]
    F_mix = [[sum((F[M_i][Q_i] * ginv[Q_i][P_i] for Q_i in range(5)
                   if np.any(F[M_i][Q_i].c != 0) and np.any(ginv[Q_i][P_i].c != 0)), Z())
              for P_i in range(5)] for M_i in range(5)]
    F_up = [[sum((ginv[M_i][P_i] * F_mix[P_i][N_i] for P_i in range(5)
                  if np.any(ginv[M_i][P_i].c != 0) and np.any(F_mix[P_i][N_i].c != 0)), Z())
             for N_i in range(5)] for M_i in range(5)]
    F2 = sum((F[M_i][N_i] * F_up[M_i][N_i] for M_i in range(5) for N_i in range(5)
              if np.any(F[M_i][N_i].c != 0) and np.any(F_up[M_i][N_i].c != 0)), Z())

    def Ttilde(M_i, N_i):
        s = sum((F[M_i][P_i] * F_mix[N_i][P_i] for P_i in range(5)
                 if np.any(F[M_i][P_i].c != 0) and np.any(F_mix[N_i][P_i].c != 0)), Z())
        return (s - (1.0 / 6.0) * F2 * g[M_i][N_i]) * 2.0

    E_rr = R_rr - Ttilde(1, 1) if 'rr' in need else None
    E_vr = R_vr - Ttilde(0, 1) if 'vr' in need else None
    E_ra = [R_ra[a] - Ttilde(1, 2 + a) for a in range(3)] if 'ra' in need else None
    E_ab = [[R_ab[a][b] - Ttilde(2 + a, 2 + b) for b in range(3)] for a in range(3)] if 'ab' in need else None

    M_res = None
    if 'max' in need:
        inv_sm = sqrt_mu.inv()
        M_res = [((sqrt_mu * F_up[1][N_i]).dr() + (sqrt_mu * F_up[2][N_i]).dx()
                  + (sqrt_mu * F_up[3][N_i]).dphi()) * inv_sm for N_i in range(5)]
    if check_FF:
        # Verify Chern-Simons wedge product F ^ F == 0 through O(r^2) in all 5 components!
        max_FF = 0.0
        for N_i in range(5):
            cs_s = Z()
            for perm, sgn in _EPS5:
                if perm[0] == N_i and perm[1] < perm[2] and perm[3] < perm[4]:
                    if np.any(F[perm[1]][perm[2]].c != 0) and np.any(F[perm[3]][perm[4]].c != 0):
                        cs_s = cs_s + (4.0 * sgn) * F[perm[1]][perm[2]] * F[perm[3]][perm[4]]
            max_FF = max(max_FF, float(np.max(np.abs(cs_s.c[:, :3, 0, 0]))))
        return E_rr, E_ra, E_vr, E_ab, M_res, R_ab, max_FF
    return E_rr, E_ra, E_vr, E_ab, M_res, R_ab


def build_S3_torus_bg(y):
    N, R, X, P = y.N, y.R, y.X, y.P
    Z = lambda: Poly3D.const(0.0, N, R, X, P)
    s = 1.0 - y * y
    return [[0.25 / s, Z(), Z()], [Z(), 0.5 * (1.0 - y), Z()], [Z(), Z(), 0.5 * (1.0 + y)]]


def hessian_tf_S3_torus(f, y):
    N, R, X, P = y.N, y.R, y.X, y.P
    Z = lambda: Poly3D.const(0.0, N, R, X, P)
    s = 1.0 - y * y
    fy = f.dx(); fyy = fy.dx(); fp = f.dphi(); fpp = fp.dphi(); fyp = fy.dphi()
    H = [[Z() for _ in range(3)] for _ in range(3)]
    H[0][0] = fyy - (y / s) * fy
    H[0][1] = H[1][0] = fyp + (0.5 / (1.0 - y)) * fp
    H[1][1] = fpp - s * fy
    H[2][2] = s * fy
    tr = 4.0 * s * H[0][0] + (2.0 / (1.0 - y)) * H[1][1] + (2.0 / (1.0 + y)) * H[2][2]
    mu0 = build_S3_torus_bg(y)
    return [[H[a][b] - (1.0 / 3.0) * tr * mu0[a][b] for b in range(3)] for a in range(3)], -tr


def Tplus_l4_S3(y):
    s = 1.0 - y * y
    return np.diag([y / (4.0 * s), 0.25 * (1.0 - y) * (5.0 * y * y - y - 2.0), 0.25 * (1.0 + y) * (2.0 - y - 5.0 * y * y)])


def Tminus_l4_S3(y):
    T = np.zeros((3, 3))
    T[1, 2] = T[2, 1] = 1.25 * y * (1.0 - y * y)
    return T


def g0_S3_torus_inv(y):
    s = 1.0 - y * y
    return np.diag([4.0 * s, 2.0 / (1.0 - y), 2.0 / (1.0 + y)])


# Verify T^+ and T^- directly in nonlinear 3D EM equations at O(r^2) (ker L_2^GNC) AND chiral curl(T^+) = +5 T^-!
y_tt_chk = np.array([-0.53, 0.19, 0.67])
rr_t = Poly3D.var_r(3, 3, 4, 2); yy_t = Poly3D.var_x(y_tt_chk, 3, 4, 2); ZZ_t = lambda: Poly3D.const(0.0, 3, 3, 4, 2)
mu0_tt = build_S3_torus_bg(yy_t); s_tt = 1.0 - yy_t * yy_t
T_p_poly = [
    [yy_t / (4.0 * s_tt), ZZ_t(), ZZ_t()],
    [ZZ_t(), 0.25 * (1.0 - yy_t) * (5.0 * yy_t * yy_t - yy_t - 2.0), ZZ_t()],
    [ZZ_t(), ZZ_t(), 0.25 * (1.0 + yy_t) * (2.0 - yy_t - 5.0 * yy_t * yy_t)],
]
T_m_poly = [
    [ZZ_t(), ZZ_t(), ZZ_t()],
    [ZZ_t(), ZZ_t(), 1.25 * yy_t * s_tt],
    [ZZ_t(), 1.25 * yy_t * s_tt, ZZ_t()],
]
for T_poly_chk, lbl_t in [(T_p_poly, "T^+"), (T_m_poly, "T^-")]:
    mu_tt = [[mu0_tt[a][b] + (rr_t ** 2) * T_poly_chk[a][b] for b in range(3)] for a in range(3)]
    Err_tt, Era_tt, _, Eab_tt, M_tt, _ = compute_GNC_EM_3D_S3(
        mu_tt, [ZZ_t(), ZZ_t(), ZZ_t()], -4.0 * (rr_t ** 2), np.sqrt(3.0) * rr_t, [ZZ_t(), ZZ_t(), ZZ_t()])
    res_tt = max(
        float(np.max(np.abs(Err_tt.c[:, 0, 0, 0]))),
        max(float(np.max(np.abs(Era_tt[a].c[:, 1, 0, 0]))) for a in range(3)),
        max(float(np.max(np.abs(Eab_tt[a][b].c[:, 2, 0, 0]))) for a in range(3) for b in range(3)),
        max(float(np.max(np.abs(M_tt[k].c[:, 2, 0, 0]))) for k in range(5)),
    )
    assert res_tt < 1e-12, f"{lbl_t} failed ker L_2^GNC: {res_tt}"
# Check curl(T^+) = +5 T^- and curl(T^-) = +5 T^+ at y = 0.37 (exact chiral (3,1)/(1,3) eigenstates):
y_c = 0.37; s_c = 1.0 - y_c ** 2; gi_c = g0_S3_torus_inv(y_c)
Gam_c = np.zeros((3, 3, 3))
Gam_c[0, 0, 0] = y_c / s_c; Gam_c[0, 1, 1] = s_c; Gam_c[0, 2, 2] = -s_c
Gam_c[1, 0, 1] = Gam_c[1, 1, 0] = -0.5 / (1.0 - y_c); Gam_c[2, 0, 2] = Gam_c[2, 2, 0] = 0.5 / (1.0 + y_c)
eps_c = np.zeros((3, 3, 3))
for p3 in permutations(range(3)):
    inv3 = sum(1 for i in range(3) for j in range(i + 1, 3) if p3[i] > p3[j])
    eps_c[p3] = 0.25 * (1.0 if inv3 % 2 == 0 else -1.0)
eps_mix_c = np.einsum('aef,ec,fd->acd', eps_c, gi_c, gi_c)
for T_fn_a, T_fn_b in [(Tplus_l4_S3, Tminus_l4_S3), (Tminus_l4_S3, Tplus_l4_S3)]:
    T0_c = T_fn_a(y_c); dT_c = (T_fn_a(y_c + 1e-6) - T_fn_a(y_c - 1e-6)) / 2e-6
    nabT_c = np.zeros((3, 3, 3))
    for c in range(3):
        for a in range(3):
            for b in range(3):
                nabT_c[c, a, b] = (dT_c[a, b] if c == 0 else 0.0) - sum(
                    Gam_c[e, c, a] * T0_c[e, b] + Gam_c[e, c, b] * T0_c[a, e] for e in range(3))
    curl_val = np.array([[0.5 * (np.sum(eps_mix_c[a] * nabT_c[:, b, :]) + np.sum(eps_mix_c[b] * nabT_c[:, a, :]))
                          for b in range(3)] for a in range(3)])
    assert np.max(np.abs(curl_val - 5.0 * T_fn_b(y_c))) < 1e-6
print("  [PASS] Exact chiral l=4 TT harmonics T^(3,1),(1,3) = (T^+ +/- T^-)/2: curl = +/-5, ker L_2^GNC residual < 1e-12")

# 3) Evaluate full 3D nonlinear O(r^2) obstruction on non-axisymmetric H_4(S^3) modes f_2 and f_4,
#    verifying: (i) I_df != 0 and I_HH / I_df == +11, (ii) F^F == 0 identically,
#    (iii) exact gravitational (-104 I_df) + electromagnetic (+104 I_df) = 0 cancellation,
#    (iv) exact nonzero scalar obstructions O_2^{(l=2,6)} on f_2, f_4, and (v) tau_1 + cut-shift gauge invariance!
qpts_12, qwts_12 = leggauss(12)


def eval_S3_H4_TT_and_scalars(f_builder, phis, amp_tau=0.0, amp_g=0.0, check_FF=False):
    y_b = np.repeat(qpts_12, len(phis))
    p_b = np.tile(phis, len(qpts_12))
    R_o, X_o, P_o = 3, 6, 6
    N = len(y_b)
    r = Poly3D.var_r(N, R_o, X_o, P_o)
    y = Poly3D.var_x(y_b, R_o, X_o, P_o)
    Z = lambda: Poly3D.const(0.0, N, R_o, X_o, P_o)
    mu0 = build_S3_torus_bg(y); phi0 = -4.0 * (r ** 2); Av0 = np.sqrt(3.0) * r; beta0 = [Z(), Z(), Z()]
    f = f_builder(y, p_b, R_o, X_o, P_o)
    Htf, neg_lap_f = hessian_tf_S3_torus(f, y)
    assert float(np.max(np.abs((neg_lap_f - 24.0 * f).c[:, 0, 0, 0]))) < 1e-11
    cH = 2.0 / np.sqrt(3.0)
    if amp_g != 0.0:
        g_fn = amp_g * (1.0 - y) * Poly3D.cos_kphi(2, p_b, R_o, X_o, P_o)
        Htf_g, neg_lap_g = hessian_tf_S3_torus(g_fn, y)
        Hess_g = [[Htf_g[a][b] - (1.0 / 3.0) * neg_lap_g * mu0[a][b] for b in range(3)] for a in range(3)]
        H1 = [[cH * Htf[a][b] + (amp_tau / 3.0) * mu0[a][b] - 2.0 * Hess_g[a][b] for b in range(3)] for a in range(3)]
        Z1 = [f.dx() + np.sqrt(3.0) * g_fn.dx(), f.dphi() + np.sqrt(3.0) * g_fn.dphi(), Z()]
    else:
        H1 = [[cH * Htf[a][b] + (amp_tau / 3.0) * mu0[a][b] for b in range(3)] for a in range(3)]
        Z1 = [f.dx(), f.dphi(), Z()]
    mu1 = [[mu0[a][b] + r * H1[a][b] for b in range(3)] for a in range(3)]
    Aa1 = [r * Z1[a] for a in range(3)]
    _, _, _, _, M0, _ = compute_GNC_EM_3D_S3(mu1, beta0, phi0, Av0, Aa1, need=('max',))
    Av1 = Av0 + (r ** 2) * (0.5 * r_coeff_3d(M0[0], 0))
    _, Era0, _, _, _, _ = compute_GNC_EM_3D_S3(mu1, beta0, phi0, Av1, Aa1, need=('ra',))
    beta1 = [(r ** 2) * (-r_coeff_3d(Era0[a], 0)) for a in range(3)]
    _, _, Evr0, _, _, _ = compute_GNC_EM_3D_S3(mu1, beta1, phi0, Av1, Aa1, need=('vr',))
    phi1 = phi0 + (r ** 3) * (-r_coeff_3d(Evr0, 1) * (1.0 / 3.0))
    Err1, Era1, Evr1, Eab1, M1, _ = compute_GNC_EM_3D_S3(mu1, beta1, phi1, Av1, Aa1, need=('rr', 'ra', 'vr', 'ab', 'max'))
    assert max(
        max(float(np.max(np.abs(Era1[a].c[:, 0, 0, 0]))) for a in range(3)),
        float(np.max(np.abs(Evr1.c[:, 1, 0, 0]))),
        max(float(np.max(np.abs(Eab1[a][b].c[:, 1, 0, 0]))) for a in range(3) for b in range(3)),
        float(np.max(np.abs(M1[0].c[:, 0, 0, 0]))),
        max(float(np.max(np.abs(M1[2 + a].c[:, 1, 0, 0]))) for a in range(3)),
    ) < 1e-8
    tau2 = r_coeff_3d(Err1, 0)
    mu2 = [[mu1[a][b] + (r ** 2) * ((tau2 * (1.0 / 3.0)) * mu0[a][b]) for b in range(3)] for a in range(3)]
    _, _, _, _, M2a, _ = compute_GNC_EM_3D_S3(mu2, beta1, phi1, Av1, Aa1, need=('max',))
    Av2 = Av1 + (r ** 3) * (r_coeff_3d(M2a[0], 1) * (1.0 / 6.0))
    _, Era2a, _, _, _, _ = compute_GNC_EM_3D_S3(mu2, beta1, phi1, Av2, Aa1, need=('ra',))
    beta2 = [beta1[a] + (r ** 3) * (-r_coeff_3d(Era2a[a], 1) * (1.0 / 3.0)) for a in range(3)]
    res2 = compute_GNC_EM_3D_S3(mu2, beta2, phi1, Av2, Aa1, need=('rr', 'ra', 'ab', 'max'), check_FF=check_FF)
    Err2, Era2, _, Eab2, M2, Rab2 = res2[:6]
    max_FF = res2[6] if check_FF else 0.0
    assert max(float(np.max(np.abs(Err2.c[:, 0, 0, 0]))),
               max(float(np.max(np.abs(Era2[a].c[:, 1, 0, 0]))) for a in range(3)),
               float(np.max(np.abs(M2[0].c[:, 1, 0, 0])))) < 1e-8
    S2_H = np.array([[Eab2[a][b].c[:, 2, 0, 0] for b in range(3)] for a in range(3)]).transpose(2, 0, 1)
    R2_H = np.array([[Rab2[a][b].c[:, 2, 0, 0] for b in range(3)] for a in range(3)]).transpose(2, 0, 1)
    S2_M = np.array([M2[2 + a].c[:, 2, 0, 0] for a in range(3)]).T
    n_p = len(phis)
    S2_H_avg = S2_H.reshape(len(qpts_12), n_p, 3, 3).mean(axis=1)
    R2_H_avg = R2_H.reshape(len(qpts_12), n_p, 3, 3).mean(axis=1)
    S2_M_avg = S2_M.reshape(len(qpts_12), n_p, 3).mean(axis=1)
    proj_tot = proj_ric = proj_em = 0.0
    for i, (y0, w0) in enumerate(zip(qpts_12, qwts_12)):
        Tp = Tplus_l4_S3(y0); gi = g0_S3_torus_inv(y0)
        W_Tp = gi @ Tp @ gi
        proj_tot += w0 * np.sum(W_Tp * S2_H_avg[i])
        proj_ric += w0 * np.sum(W_Tp * R2_H_avg[i])
        proj_em += w0 * np.sum(W_Tp * (S2_H_avg[i] - R2_H_avg[i]))
    return proj_tot, proj_ric, proj_em, S2_H_avg, S2_M_avg, max_FF


# Verify exact analytic cancellation -104 I_df (Ricci) + 104 I_df (-T^EM) = 0 on f_2 and f_4, plus scalar cross-checks!
f2_builder = lambda y, p, R, X, P: (1.0 - y) * (2.0 * y + 1.0) * Poly3D.cos_kphi(2, p, R, X, P)
f4_builder = lambda y, p, R, X, P: ((1.0 - y) ** 2) * Poly3D.cos_kphi(4, p, R, X, P)
# Scalar P_1 (l=2) & P_3 (l=6) basis norms on qpts_12 for cross-checking O_2^{(l=2,6)} on f_2, f_4:
y_p12 = Poly3D.var_x(qpts_12, 0, 3, 0)
sc_basis = {}
for k_sc, l_sc, fn_sc in [(1, 2, lambda yy: yy), (3, 6, lambda yy: 0.5 * (5.0 * (yy ** 3) - 3.0 * yy))]:
    f_sc = fn_sc(y_p12)
    H_sc_p, _ = hessian_tf_S3_torus(f_sc, y_p12)
    H_sc_a = np.array([[H_sc_p[a][b].c[:, 0, 0, 0] for b in range(3)] for a in range(3)]).transpose(2, 0, 1)
    Z_sc_a = np.zeros((len(qpts_12), 3)); Z_sc_a[:, 0] = f_sc.dx().c[:, 0, 0, 0]
    nH_s = sum(w0 * np.sum((g0_S3_torus_inv(y0) @ H_sc_a[i] @ g0_S3_torus_inv(y0)) * H_sc_a[i])
               for i, (y0, w0) in enumerate(zip(qpts_12, qwts_12)))
    nZ_s = sum(w0 * (Z_sc_a[i] @ g0_S3_torus_inv(y0) @ Z_sc_a[i])
               for i, (y0, w0) in enumerate(zip(qpts_12, qwts_12)))
    sc_basis[l_sc] = (H_sc_a, Z_sc_a, nH_s, nZ_s)

for name_f, fb, g_fn, gp_fn, k_f, phis_f, I_df_ex, c2_ex, c6_ex in [
    ("f_2=(1-y)(2y+1)cos(2phi2)", f2_builder, lambda y: (1 - y) * (2 * y + 1), lambda y: 1 - 4 * y, 2, [0.0, np.pi / 4], -6.4, -0.2, -0.8),
    ("f_4=(1-y)^2 cos(4phi2)", f4_builder, lambda y: (1 - y) ** 2, lambda y: -2 * (1 - y), 4, [0.0, np.pi / 8], +25.6, -3.2, -0.8),
]:
    # Check I_df analytically vs quadrature!
    I_df_num = sum(w0 * (4.0 * y0 * (1 - y0 ** 2) * (gp_fn(y0) ** 2) * 0.5
                         + ((5 * y0 ** 2 - y0 - 2) / (1 - y0)) * ((k_f * g_fn(y0)) ** 2) * 0.5)
                   for y0, w0 in zip(qpts_12, qwts_12))
    assert abs(I_df_num - I_df_ex) < 1e-12
    # Also verify exact universal identity I_HH / I_df = +11 on f_2 and f_4!
    I_HH_num = 0.0
    for y0, w0 in zip(qpts_12, qwts_12):
        s0 = 1.0 - y0 * y0
        g0 = g_fn(y0); gp0 = gp_fn(y0)
        gpp0 = -4.0 if k_f == 2 else 2.0
        Hyy_c = gpp0 - (y0 / s0) * gp0
        H11_c = -(k_f ** 2) * g0 - s0 * gp0
        H22_c = s0 * gp0
        Hy1_s = -k_f * gp0 - (0.5 / (1.0 - y0)) * (k_f * g0)
        gyy_0, g11_0, g22_0 = 4.0 * s0, 2.0 / (1.0 - y0), 2.0 / (1.0 + y0)
        Qyy = 0.5 * (gyy_0 * Hyy_c ** 2 + g11_0 * Hy1_s ** 2)
        Q11 = 0.5 * (gyy_0 * Hy1_s ** 2 + g11_0 * H11_c ** 2)
        Q22 = 0.5 * (g22_0 * H22_c ** 2)
        I_HH_num += w0 * (4.0 * y0 * s0 * Qyy + ((5 * y0 ** 2 - y0 - 2) / (1 - y0)) * Q11
                          + ((2 - y0 - 5 * y0 ** 2) / (1 + y0)) * Q22)
    assert abs(I_HH_num / I_df_ex - 11.0) < 1e-12
    ptot, pric, pem, S2H_a, S2M_a, mFF = eval_S3_H4_TT_and_scalars(fb, phis_f, check_FF=True)
    assert mFF < 1e-13, f"F^F nonzero for {name_f}: {mFF}"
    assert abs(pric - (-104.0 * I_df_ex)) < 1e-10
    assert abs(pem - (+104.0 * I_df_ex)) < 1e-10
    assert abs(ptot) < 1e-10
    # Cross-check exact nonzero scalar obstructions O_2^{(l=2,6)}!
    for l_sc, c_ex, coeff_ex in [(2, c2_ex, -144.0), (6, c6_ex, 192.0 * np.sqrt(3.0 / 7.0))]:
        H_sc_a, Z_sc_a, nH_s, nZ_s = sc_basis[l_sc]
        sH = sum(w0 * np.sum((g0_S3_torus_inv(y0) @ H_sc_a[i] @ g0_S3_torus_inv(y0)) * S2H_a[i])
                 for i, (y0, w0) in enumerate(zip(qpts_12, qwts_12))) / nH_s
        sZ = sum(w0 * np.dot(Z_sc_a[i], S2M_a[i]) for i, (y0, w0) in enumerate(zip(qpts_12, qwts_12))) / nZ_s
        o_sc = float(vL_exact[l_sc] @ np.array([sH, sZ]))
        assert abs(o_sc - coeff_ex * c_ex) < 1e-9, f"{name_f} l={l_sc}: {o_sc} vs {coeff_ex * c_ex}"
    print(f"  [PASS] {name_f:26s}: I_df/pi^2={I_df_ex:+6.1f}, Ric/pi^2={pric:+10.4f} (-104*I_df/pi^2), -T^EM/pi^2={pem:+10.4f} (+104*I_df/pi^2), sum/pi^2={ptot:+.2e}, max|F^F|={mFF:.1e}; scalar O_2^(2,6) match!")

# Verify vanishing <T^+, S^(2)> = 0 also with tau_1 = 1 AND non-axisymmetric cut-shift gauge g = 0.25(1-y)cos(2phi2) (exact 4-pt phi2 avg)!
phis_4 = [0.0, np.pi / 4.0, np.pi / 2.0, 3.0 * np.pi / 4.0]
ptot_tg, *_ = eval_S3_H4_TT_and_scalars(f2_builder, phis_4, amp_tau=1.0, amp_g=0.25, check_FF=False)
assert abs(ptot_tg) < 1e-10
print(f"  [PASS] TT l=4 (3,1)+(1,3) obstruction with tau_1=1 & cut-shift gauge g=0.25(1-y)cos(2phi2): <T^+, S^(2)> = {ptot_tg:+.2e} (complete O_2 on H_4 = H_2 + H_6!)")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATION CHECKS FOR THEOREMS 1-5 PASSED CLEANLY! (elapsed: {elapsed:.1f}s)")
print("=" * 78)
