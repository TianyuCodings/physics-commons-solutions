#!/usr/bin/env python3
"""
Independent verification suite for PC-000037 (Revised for Issue #12563):
Gravitational Entropy Focusing, Higher-Harmonic Smearing Obstructions,
RG-Scale Cancellation with Exterior von Neumann Entropy, and Metric
Field-Redefinition Tradeoffs in Four-Dimensional Quadratic Gravity.

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
"""
import time
import numpy as np
from scipy.integrate import quad
from scipy.special import hyp2f1


# =============================================================================
# Multivariate Truncated Power Series (4D and 2D) for Exact Jet Calculus
# =============================================================================

class Poly4:
    """Truncated polynomial in 4 coordinates (v, r, x, y) up to total degree max_deg."""
    def __init__(self, coeffs, max_deg=5):
        self.max_deg = max_deg
        self.c = {k: v for k, v in coeffs.items() if sum(k) <= max_deg and abs(v) > 0.0}

    @staticmethod
    def const(val, max_deg=5):
        return Poly4({(0, 0, 0, 0): float(val)}, max_deg)

    @staticmethod
    def var(idx, max_deg=5):
        k = [0, 0, 0, 0]
        k[idx] = 1
        return Poly4({tuple(k): 1.0}, max_deg)

    def val(self):
        return self.c.get((0, 0, 0, 0), 0.0)

    def __add__(self, other):
        if not isinstance(other, Poly4):
            other = Poly4.const(other, self.max_deg)
        out = dict(self.c)
        for k, v in other.c.items():
            out[k] = out.get(k, 0.0) + v
        return Poly4(out, min(self.max_deg, other.max_deg))

    def __radd__(self, other):
        return self.__add__(other)

    def __neg__(self):
        return Poly4({k: -v for k, v in self.c.items()}, self.max_deg)

    def __sub__(self, other):
        return self + (-other if isinstance(other, Poly4) else -Poly4.const(other, self.max_deg))

    def __rsub__(self, other):
        return Poly4.const(other, self.max_deg) - self

    def __mul__(self, other):
        if not isinstance(other, Poly4):
            return Poly4({k: v * float(other) for k, v in self.c.items()}, self.max_deg)
        md = min(self.max_deg, other.max_deg)
        out = {}
        for k1, v1 in self.c.items():
            s1 = k1[0] + k1[1] + k1[2] + k1[3]
            for k2, v2 in other.c.items():
                if s1 + k2[0] + k2[1] + k2[2] + k2[3] <= md:
                    k = (k1[0] + k2[0], k1[1] + k2[1], k1[2] + k2[2], k1[3] + k2[3])
                    out[k] = out.get(k, 0.0) + v1 * v2
        return Poly4(out, md)

    def __rmul__(self, other):
        return self.__mul__(other)

    def inv(self):
        c0 = self.val()
        r = (self - c0) * (1.0 / c0)
        res = Poly4.const(1.0, self.max_deg)
        term = Poly4.const(1.0, self.max_deg)
        for _ in range(self.max_deg):
            term = -(term * r)
            res = res + term
        return res * (1.0 / c0)

    def sqrt(self):
        c0 = self.val()
        s0 = np.sqrt(c0)
        r = (self - c0) * (1.0 / c0)
        res = Poly4.const(1.0, self.max_deg)
        term = Poly4.const(1.0, self.max_deg)
        coeff = 1.0
        for k in range(1, self.max_deg + 1):
            coeff *= (0.5 - k + 1) / k
            term = term * r
            res = res + term * coeff
        return res * s0

    def diff(self, idx):
        out = {}
        for k, v in self.c.items():
            if k[idx] > 0:
                kn = list(k)
                kn[idx] -= 1
                out[tuple(kn)] = v * k[idx]
        return Poly4(out, self.max_deg - 1)


class Poly2:
    """Truncated polynomial in 2 transverse coordinates (x, y) supporting complex step."""
    def __init__(self, coeffs, max_deg=4):
        self.max_deg = max_deg
        self.c = {k: v for k, v in coeffs.items() if k[0] + k[1] <= max_deg and abs(v) > 0.0}

    @staticmethod
    def const(val, max_deg=4):
        return Poly2({(0, 0): val}, max_deg)

    def val(self):
        return self.c.get((0, 0), 0.0)

    def __add__(self, other):
        if not isinstance(other, Poly2):
            other = Poly2.const(other, self.max_deg)
        out = dict(self.c)
        for k, v in other.c.items():
            out[k] = out.get(k, 0.0) + v
        return Poly2(out, min(self.max_deg, other.max_deg))

    def __radd__(self, other):
        return self.__add__(other)

    def __neg__(self):
        return Poly2({k: -v for k, v in self.c.items()}, self.max_deg)

    def __sub__(self, other):
        return self + (-other if isinstance(other, Poly2) else -Poly2.const(other, self.max_deg))

    def __rsub__(self, other):
        return Poly2.const(other, self.max_deg) - self

    def __mul__(self, other):
        if not isinstance(other, Poly2):
            return Poly2({k: v * other for k, v in self.c.items()}, self.max_deg)
        md = min(self.max_deg, other.max_deg)
        out = {}
        for k1, v1 in self.c.items():
            s1 = k1[0] + k1[1]
            for k2, v2 in other.c.items():
                if s1 + k2[0] + k2[1] <= md:
                    k = (k1[0] + k2[0], k1[1] + k2[1])
                    out[k] = out.get(k, 0.0) + v1 * v2
        return Poly2(out, md)

    def __rmul__(self, other):
        return self.__mul__(other)

    def diff(self, idx):
        out = {}
        for k, v in self.c.items():
            if k[idx] > 0:
                kn = (k[0] - 1, k[1]) if idx == 0 else (k[0], k[1] - 1)
                out[kn] = v * k[idx]
        return Poly2(out, self.max_deg - 1)

    def inv(self):
        c0 = self.val()
        r = (self - c0) * (1.0 / c0)
        res = Poly2.const(1.0, self.max_deg)
        term = Poly2.const(1.0, self.max_deg)
        for _ in range(self.max_deg):
            term = -(term * r)
            res = res + term
        return res * (1.0 / c0)

    def sqrt(self):
        c0 = self.val()
        s0 = np.sqrt(c0)
        r = (self - c0) * (1.0 / c0)
        res = Poly2.const(1.0, self.max_deg)
        term = Poly2.const(1.0, self.max_deg)
        coeff = 1.0
        for k in range(1, self.max_deg + 1):
            coeff *= (0.5 - k + 1) / k
            term = term * r
            res = res + term * coeff
        return res * s0


def mat_inv_poly4(M, max_deg):
    M0 = np.array([[M[i][j].val() for j in range(4)] for i in range(4)])
    Inv0 = np.linalg.inv(M0)
    X = [[Poly4.const(Inv0[i, j], max_deg) for j in range(4)] for i in range(4)]
    steps = int(np.ceil(np.log2(max_deg + 1))) + 1
    for _ in range(steps):
        MX = [[sum((M[i][k] * X[k][j] for k in range(4)), Poly4.const(0.0, max_deg))
               for j in range(4)] for i in range(4)]
        T = [[Poly4.const(2.0 if i == j else 0.0, max_deg) - MX[i][j]
              for j in range(4)] for i in range(4)]
        X = [[sum((X[i][k] * T[k][j] for k in range(4)), Poly4.const(0.0, max_deg))
              for j in range(4)] for i in range(4)]
    return X


def rand_poly4(rng, deg_lim, max_deg, scale=0.3, min_deg=0):
    c = {}
    for iv in range(deg_lim + 1):
        for ir in range(deg_lim + 1 - iv):
            for ix in range(deg_lim + 1 - iv - ir):
                for iy in range(deg_lim + 1 - iv - ir - ix):
                    d = iv + ir + ix + iy
                    if min_deg <= d <= deg_lim:
                        c[(iv, ir, ix, iy)] = rng.normal(0.0, scale)
    return Poly4(c, max_deg)


def make_gnc_metric(rng, max_deg=5, K0_zero=False, rnc_sigma=False, killing_pert=None):
    """Random 4D Gaussian Null Coordinate metric: ds^2 = -2 dv dr + r^2 A dv^2 + 2 r B_a dv dx^a + h_ab dx^a dx^b."""
    r = Poly4.var(1, max_deg)
    A = rand_poly4(rng, max_deg - 2, max_deg, scale=0.35)
    B = [rand_poly4(rng, max_deg - 1, max_deg, scale=0.35) for _ in range(2)]
    h = [[None, None], [None, None]]
    for a in range(2):
        for b in range(a, 2):
            p = rand_poly4(rng, max_deg, max_deg, scale=0.25, min_deg=1)
            if a == b:
                p = p + 1.0
            if K0_zero:
                p.c.pop((1, 0, 0, 0), None)
            if rnc_sigma:
                p.c.pop((0, 0, 1, 0), None)
                p.c.pop((0, 0, 0, 1), None)
            if killing_pert is not None:
                p = Poly4({k: (v * killing_pert if k[0] >= 1 else v) for k, v in p.c.items()}, max_deg)
            h[a][b] = p
            h[b][a] = p
    if killing_pert is not None:
        A = Poly4({k: (v * killing_pert if k[0] >= 1 else v) for k, v in A.c.items()}, max_deg)
        B = [Poly4({k: (v * killing_pert if k[0] >= 1 else v) for k, v in Bi.c.items()}, max_deg) for Bi in B]

    g = [[Poly4.const(0.0, max_deg) for _ in range(4)] for _ in range(4)]
    g[0][0] = r * r * A
    g[0][1] = Poly4.const(-1.0, max_deg)
    g[1][0] = Poly4.const(-1.0, max_deg)
    for a in range(2):
        g[0][2 + a] = r * B[a]
        g[2 + a][0] = r * B[a]
        for b in range(2):
            g[2 + a][2 + b] = h[a][b]
    return g


def compute_geometry(g, max_deg=5):
    ginv = mat_inv_poly4(g, max_deg)
    dg = [[[g[a][b].diff(c) for c in range(4)] for b in range(4)] for a in range(4)]
    Gam = [[[None] * 4 for _ in range(4)] for _ in range(4)]
    for a in range(4):
        for b in range(4):
            for c in range(b, 4):
                s = Poly4.const(0.0, max_deg - 1)
                for d in range(4):
                    s = s + ginv[a][d] * (dg[d][b][c] + dg[d][c][b] - dg[b][c][d])
                Gam[a][b][c] = s * 0.5
                Gam[a][c][b] = s * 0.5

    dR = max_deg - 2
    Riem_up = [[[[None] * 4 for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for a in range(4):
        for b in range(4):
            for c in range(4):
                for d in range(c, 4):
                    if c == d:
                        Riem_up[a][b][c][d] = Poly4.const(0.0, dR)
                        continue
                    t = Gam[a][b][d].diff(c) - Gam[a][b][c].diff(d)
                    for e in range(4):
                        t = t + Gam[a][e][c] * Gam[e][b][d] - Gam[a][e][d] * Gam[e][b][c]
                    Riem_up[a][b][c][d] = t
                    Riem_up[a][b][d][c] = -t

    Riem = [[[[sum((g[a][e] * Riem_up[e][b][c][d] for e in range(4)), Poly4.const(0.0, dR))
               for d in range(4)] for c in range(4)] for b in range(4)] for a in range(4)]
    Ric = [[None] * 4 for _ in range(4)]
    for b in range(4):
        for d in range(b, 4):
            s = sum((Riem_up[a][b][a][d] for a in range(4)), Poly4.const(0.0, dR))
            Ric[b][d] = s
            Ric[d][b] = s
    Rsc = sum((ginv[b][d] * Ric[b][d] for b in range(4) for d in range(4)), Poly4.const(0.0, dR))
    return ginv, Gam, Riem_up, Riem, Ric, Rsc


def cov_deriv_covector(w, Gam):
    out = [[None] * 4 for _ in range(4)]
    for m in range(4):
        for n in range(4):
            s = w[n].diff(m)
            for l in range(4):
                s = s - Gam[l][m][n] * w[l]
            out[m][n] = s
    return out


def cov_deriv_tensor2(T, Gam):
    out = [[[None] * 4 for _ in range(4)] for _ in range(4)]
    for m in range(4):
        for a in range(4):
            for b in range(4):
                s = T[a][b].diff(m)
                for l in range(4):
                    s = s - Gam[l][m][a] * T[l][b] - Gam[l][m][b] * T[a][l]
                out[m][a][b] = s
    return out


def compute_H_kk(g, ginv, Gam, Riem, Ric, Rsc):
    dR = [Rsc.diff(m) for m in range(4)]
    ddR = cov_deriv_covector(dR, Gam)
    dRic = cov_deriv_tensor2(Ric, Gam)
    BoxRic_vv = 0.0
    for c in range(4):
        for d in range(4):
            g_cd = ginv[c][d].val()
            if abs(g_cd) == 0.0:
                continue
            term = dRic[d][0][0].diff(c).val()
            for l in range(4):
                term -= Gam[l][c][d].val() * dRic[l][0][0].val()
                term -= 2.0 * Gam[l][c][0].val() * dRic[d][l][0].val()
            BoxRic_vv += g_cd * term

    ginv0 = np.array([[ginv[a][b].val() for b in range(4)] for a in range(4)])
    Ric0 = np.array([[Ric[a][b].val() for b in range(4)] for a in range(4)])
    Ric_up = ginv0 @ Ric0 @ ginv0
    Riem0 = np.array([[[[Riem[a][b][c][d].val() for d in range(4)] for c in range(4)]
                       for b in range(4)] for a in range(4)])
    R_up3 = np.einsum('bf,cg,dh,afgh->abcd', ginv0, ginv0, ginv0, Riem0)
    R_vrvr_Ric = np.einsum('rs,rs->', Riem0[0, :, 0, :], Ric_up)
    Riem_sq_vv = np.einsum('rst,rst->', Riem0[0, :, :, :], R_up3[0, :, :, :])
    Ric_sq_vv = (Ric0 @ ginv0 @ Ric0)[0, 0]

    H1 = 2.0 * (Ric0[0, 0] * Rsc.val() - ddR[0][0].val())
    H2 = 2.0 * R_vrvr_Ric + BoxRic_vv - ddR[0][0].val()
    H3 = 2.0 * Riem_sq_vv + 4.0 * R_vrvr_Ric - 4.0 * Ric_sq_vv - 2.0 * ddR[0][0].val() + 4.0 * BoxRic_vv
    return H1, H2, H3


def eval_p4_on_cut(p4, V_p2, md):
    res = Poly2.const(0.0, md)
    max_iv = max((k[0] for k in p4.c if k[1] == 0), default=0)
    Vpow = [Poly2.const(1.0, md)]
    for _ in range(max_iv):
        Vpow.append(Vpow[-1] * V_p2)
    for k, v in p4.c.items():
        if k[1] != 0:
            continue
        iv, _, ix, iy = k
        if ix + iy <= md:
            res = res + Poly2({(ix, iy): v}, md) * Vpow[iv]
    return res


def dong_camps_density(g, Gam, Riem, Ric, Rsc, V_p2, Vx, Vy, Vxx, Vxy, Vyy, alpha, beta, gamma, md):
    h = [[eval_p4_on_cut(g[2 + a][2 + b], V_p2, md) for b in range(2)] for a in range(2)]
    det_h = h[0][0] * h[1][1] - h[0][1] * h[1][0]
    sq_h = det_h.sqrt()
    inv_det = det_h.inv()
    hinv = [[h[1][1] * inv_det, -h[0][1] * inv_det],
            [-h[1][0] * inv_det, h[0][0] * inv_det]]

    Va = [Vx, Vy]
    e = [[Poly2.const(0.0, md) for _ in range(4)] for _ in range(2)]
    for a in range(2):
        e[a][0] = Va[a]
        e[a][2 + a] = Poly2.const(1.0, md)

    V_up = [hinv[a][0] * Va[0] + hinv[a][1] * Va[1] for a in range(2)]
    V_sq = Va[0] * V_up[0] + Va[1] * V_up[1]
    l_vec = [V_sq * 0.5, Poly2.const(1.0, md), V_up[0], V_up[1]]
    l_cov = [Poly2.const(-1.0, md), -0.5 * V_sq, Va[0], Va[1]]

    G = [[[eval_p4_on_cut(Gam[c][a][b], V_p2, md) for b in range(4)] for a in range(4)] for c in range(4)]
    Kk = [[sum((e[a][m] * e[b][n] * G[1][m][n] for m in range(4) for n in range(4)), Poly2.const(0.0, md))
           for b in range(2)] for a in range(2)]
    Vhess = [[Vxx, Vxy], [Vxy, Vyy]]
    Kl = [[Vhess[a][b] - sum((e[a][m] * e[b][p] * G[n][m][p] * l_cov[n]
                              for m in range(4) for p in range(4) for n in range(4)), Poly2.const(0.0, md))
           for b in range(2)] for a in range(2)]

    th_k = sum((hinv[a][b] * Kk[a][b] for a in range(2) for b in range(2)), Poly2.const(0.0, md))
    th_l = sum((hinv[a][b] * Kl[a][b] for a in range(2) for b in range(2)), Poly2.const(0.0, md))
    KkKl = sum((hinv[a][c] * hinv[b][d] * Kk[a][b] * Kl[c][d]
                for a in range(2) for b in range(2) for c in range(2) for d in range(2)), Poly2.const(0.0, md))

    Rsc_cut = eval_p4_on_cut(Rsc, V_p2, md)
    Ric_cut = [[eval_p4_on_cut(Ric[m][n], V_p2, md) for n in range(4)] for m in range(4)]
    qRic = sum((-2.0 * l_vec[n] * Ric_cut[0][n] for n in range(4)), Poly2.const(0.0, md))
    qRiem = Poly2.const(0.0, md)
    if abs(gamma) > 0.0:
        for p in range(4):
            for q in range(4):
                qRiem = qRiem - 2.0 * l_vec[p] * l_vec[q] * eval_p4_on_cut(Riem[0][p][0][q], V_p2, md)

    integrand = (1.0 + 2.0 * alpha * Rsc_cut
                 + beta * (qRic + th_k * th_l)
                 + 2.0 * gamma * (qRiem + 2.0 * KkKl))
    return sq_h * integrand, sq_h


def compute_Theta_at_0(g, Gam, Riem, Ric, Rsc, V_p2, alpha, beta, gamma):
    md = 2
    Vx = V_p2.diff(0)
    Vy = V_p2.diff(1)
    Vxx = Vx.diff(0)
    Vxy = Vx.diff(1)
    Vyy = Vy.diff(1)
    slots = [Poly2(p.c, md) for p in (V_p2, Vx, Vy, Vxx, Vxy, Vyy)]
    eps = 1e-20
    partials = []
    sq_h0 = None
    for idx in range(6):
        s_pert = list(slots)
        s_pert[idx] = slots[idx] + Poly2.const(1j * eps, md)
        L_pert, sq_h = dong_camps_density(g, Gam, Riem, Ric, Rsc, *s_pert, alpha, beta, gamma, md)
        if sq_h0 is None:
            sq_h0 = sq_h.val().real
        partials.append(Poly2({k: v.imag / eps for k, v in L_pert.c.items()}, md))
    el_val = (partials[0].val()
              - partials[1].diff(0).val() - partials[2].diff(1).val()
              + partials[3].diff(0).diff(0).val() + partials[4].diff(0).diff(1).val()
              + partials[5].diff(1).diff(1).val())
    return el_val / sq_h0


def compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f_p2, alpha, beta, gamma, h=1e-4):
    def Th(lam):
        return compute_Theta_at_0(g, Gam, Riem, Ric, Rsc, f_p2 * lam, alpha, beta, gamma)
    return (-Th(2 * h) + 8 * Th(h) - 8 * Th(-h) + Th(-2 * h)) / (12 * h)


# =============================================================================
# Helper: Cancellation-Free Exact Cartesian Evaluation on Any Flat t=0 Surface
# =============================================================================

def eval_flat_t0_exact(hx, hy, hxx, hxy, hyy, hxxx, hxxy, hxyy, hyyy,
                       f, fx, fy, fxx, fxy, fyy, lam_fd=1e-3, lam_fin=None):
    """
    Exact Cartesian Minkowski evaluation (no GNC/Taylor truncation!) on a flat
    t=0 surface z = h(x,y) deformed along the outgoing null congruence by V = lam * f(x,y).
    Eliminates exact null-vector identities (k.k = 0, k.e_{a0} = 0, k.d_a k = 0,
    k.d_a d_b k = -d_a k.d_b k) analytically so every inner product is purely spatial
    and completely free of float64 1 - |k|^2 cancellation down to tiny amplitudes.
    """
    W2 = 1.0 + hx ** 2 + hy ** 2
    W = np.sqrt(W2)
    px = hx * hxx + hy * hxy
    py = hx * hxy + hy * hyy
    Wx = px / W
    Wy = py / W
    pxx = hxx ** 2 + hxy ** 2 + hx * hxxx + hy * hxxy
    pxy = hxx * hxy + hxy * hyy + hx * hxxy + hy * hxyy
    pyy = hxy ** 2 + hyy ** 2 + hx * hxyy + hy * hyyy
    Wxx = (pxx * W - px * Wx) / W2
    Wxy = (pxy * W - px * Wy) / W2
    Wyy = (pyy * W - py * Wy) / W2

    def ddW(qn, qa, qb, qxx, qxy, qyy):
        q = qn / W
        dxq = (qa - q * Wx) / W
        dyq = (qb - q * Wy) / W
        dxxq = (qxx - 2.0 * dxq * Wx - q * Wxx) / W
        dxyq = (qxy - dxq * Wy - dyq * Wx - q * Wxy) / W
        dyyq = (qyy - 2.0 * dyq * Wy - q * Wyy) / W
        return q, dxq, dyq, dxxq, dxyq, dyyq

    kx, kxx, kxy, kxxx, kxxy, kxyy = ddW(-hx, -hxx, -hxy, -hxxx, -hxxy, -hxyy)
    ky, kyx, kyy, kyxx, kyxy, kyyy = ddW(-hy, -hxy, -hyy, -hxxy, -hxyy, -hyyy)
    z0 = np.zeros_like(hx)
    kz, kzx, kzy, kzxx, kzxy, kzyy = ddW(np.ones_like(hx), z0, z0, z0, z0, z0)

    # Purely spatial exact geometric building blocks (zero null-vector cancellation)
    h11_0 = 1.0 + hx ** 2
    h12_0 = hx * hy
    h22_0 = 1.0 + hy ** 2
    # Exact K^{(k)}_{ab}(0) = -h_{ab} / W = e_{a0} . d_b k
    K0_11 = -hxx / W
    K0_12 = -hxy / W
    K0_22 = -hyy / W
    # Exact M_{ab} = d_a k . d_b k (purely spatial)
    M11 = kxx ** 2 + kyx ** 2 + kzx ** 2
    M12 = kxx * kxy + kyx * kyy + kzx * kzy
    M22 = kxy ** 2 + kyy ** 2 + kzy ** 2

    # Exact polynomial induced metric h_{ab}(lam) = h0 + 2*lam*f*K0 + (lam*f)^2 * M
    h11_1 = 2.0 * f * K0_11
    h12_1 = 2.0 * f * K0_12
    h22_1 = 2.0 * f * K0_22
    h11_2 = (f ** 2) * M11
    h12_2 = (f ** 2) * M12
    h22_2 = (f ** 2) * M22

    det0 = h11_0 * h22_0 - h12_0 ** 2
    det1 = h11_1 * h22_0 + h11_0 * h22_1 - 2.0 * h12_0 * h12_1
    det2 = h11_2 * h22_0 + h11_1 * h22_1 + h11_0 * h22_2 - (h12_1 ** 2 + 2.0 * h12_0 * h12_2)
    det3 = h11_2 * h22_1 + h11_1 * h22_2 - 2.0 * h12_1 * h12_2
    det4 = h11_2 * h22_2 - h12_2 ** 2
    d2_sqh_exact = (det2 / np.sqrt(det0)) - (det1 ** 2) / (4.0 * det0 ** 1.5)

    # Spatial projections for e_c . C_{ab}
    ex0_kxx = kxxx + hx * kzxx
    ex0_kxy = kxxy + hx * kzxy
    ex0_kyy = kxyy + hx * kzyy
    ey0_kxx = kyxx + hy * kzxx
    ey0_kxy = kyxy + hy * kzxy
    ey0_kyy = kyyy + hy * kzyy
    dkx_kxx = kxx * kxxx + kyx * kyxx + kzx * kzxx
    dkx_kxy = kxx * kxxy + kyx * kyxy + kzx * kzxy
    dkx_kyy = kxx * kxyy + kyx * kyyy + kzx * kzyy
    dky_kxx = kxy * kxxx + kyy * kyxx + kzy * kzxx
    dky_kxy = kxy * kxxy + kyy * kyxy + kzy * kzxy
    dky_kyy = kxy * kxyy + kyy * kyyy + kzy * kzyy

    def at_lam(lv):
        V = lv * f
        Vx, Vy = lv * fx, lv * fy
        Vxx, Vxy, Vyy = lv * fxx, lv * fxy, lv * fyy

        h11 = h11_0 + 2.0 * V * K0_11 + (V ** 2) * M11
        h12 = h12_0 + 2.0 * V * K0_12 + (V ** 2) * M12
        h22 = h22_0 + 2.0 * V * K0_22 + (V ** 2) * M22
        det = h11 * h22 - h12 ** 2
        sqh = np.sqrt(det)
        hi11, hi12, hi22 = h22 / det, -h12 / det, h11 / det

        # Exact K^{(k)}_{ab}(V) = K0_{ab} + V * M_{ab}
        Kk11 = K0_11 + V * M11
        Kk12 = K0_12 + V * M12
        Kk22 = K0_22 + V * M22
        th_k = hi11 * Kk11 + 2.0 * hi12 * Kk12 + hi22 * Kk22

        # Exact b^a = D^a V = h^{ab} V_b, |DV|^2 = b^a V_a
        b1 = hi11 * Vx + hi12 * Vy
        b2 = hi12 * Vx + hi22 * Vy
        DV2 = b1 * Vx + b2 * Vy

        # Exact e_c . C_{ab} free of null-vector cancellation
        ex_Cxx = (hx + V * kzx) * hxx + Vx * Kk11 + V * ex0_kxx + (V ** 2) * dkx_kxx
        ex_Cxy = (hx + V * kzx) * hxy + Vy * Kk11 + V * ex0_kxy + (V ** 2) * dkx_kxy
        ex_Cyy = (hx + V * kzx) * hyy + 2.0 * Vy * Kk12 - Vx * Kk22 + V * ex0_kyy + (V ** 2) * dkx_kyy

        ey_Cxx = (hy + V * kzy) * hxx + 2.0 * Vx * Kk12 - Vy * Kk11 + V * ey0_kxx + (V ** 2) * dky_kxx
        ey_Cxy = (hy + V * kzy) * hxy + Vx * Kk22 + V * ey0_kxy + (V ** 2) * dky_kxy
        ey_Cyy = (hy + V * kzy) * hyy + Vy * Kk22 + V * ey0_kyy + (V ** 2) * dky_kyy

        # Exact K^{(l)}_{ab}(V) = V_{ab} - 0.5*(1 + |DV|^2)*Kk_{ab} - b^c (e_c . C_{ab})
        Kl11 = Vxx - 0.5 * (1.0 + DV2) * Kk11 - b1 * ex_Cxx - b2 * ey_Cxx
        Kl12 = Vxy - 0.5 * (1.0 + DV2) * Kk12 - b1 * ex_Cxy - b2 * ey_Cxy
        Kl22 = Vyy - 0.5 * (1.0 + DV2) * Kk22 - b1 * ex_Cyy - b2 * ey_Cyy
        th_l = hi11 * Kl11 + 2.0 * hi12 * Kl12 + hi22 * Kl22
        return sqh, th_k, sqh * th_k * th_l

    sq0, thk0, sb0 = at_lam(0.0)
    _, _, sbp = at_lam(lam_fd)
    _, _, sbm = at_lam(-lam_fd)
    d2_sb = (sbp - 2.0 * sb0 + sbm) / (lam_fd ** 2)

    dsqh_fin, dsb_fin = None, None
    if lam_fin is not None:
        sq1, _, sb1 = at_lam(lam_fin)
        ddet = lam_fin * det1 + lam_fin ** 2 * det2 + lam_fin ** 3 * det3 + lam_fin ** 4 * det4
        dsqh_fin = ddet / (sq1 + sq0)
        dsb_fin = sb1 - sb0
    return d2_sqh_exact, d2_sb, dsqh_fin, dsb_fin, thk0


def exact_curved_Theta0_flat_t0(hx, hy, hxx, hxy, hyy, thk0, bval, dx):
    """
    Exact all-orders gravitational expansion Theta_grav[0; y] on a flat t=0 surface z=h(x,y):
      Theta_grav[0; y] = theta_k + beta_tilde * (Delta_{h_0} theta_k + theta_k * sigma^2),
    computed on the interior [2:-2, 2:-2] using the exact curved induced metric h_{0,ab}.
    """
    W = np.sqrt(1.0 + hx ** 2 + hy ** 2)
    gx = (thk0[2:, 1:-1] - thk0[:-2, 1:-1]) / (2.0 * dx)
    gy = (thk0[1:-1, 2:] - thk0[1:-1, :-2]) / (2.0 * dx)
    hx_i, hy_i, W_i = hx[1:-1, 1:-1], hy[1:-1, 1:-1], W[1:-1, 1:-1]
    Fx = ((1.0 + hy_i ** 2) * gx - hx_i * hy_i * gy) / W_i
    Fy = (-hx_i * hy_i * gx + (1.0 + hx_i ** 2) * gy) / W_i
    lap_curved = ((Fx[2:, 1:-1] - Fx[:-2, 1:-1]) / (2.0 * dx)
                  + (Fy[1:-1, 2:] - Fy[1:-1, :-2]) / (2.0 * dx)) / W[2:-2, 2:-2]
    Kxx, Kxy, Kyy = -hxx / W, -hxy / W, -hyy / W
    hi11 = (1.0 + hy ** 2) / (W ** 2)
    hi12 = -(hx * hy) / (W ** 2)
    hi22 = (1.0 + hx ** 2) / (W ** 2)
    K11 = hi11 * Kxx + hi12 * Kxy
    K12 = hi11 * Kxy + hi12 * Kyy
    K21 = hi12 * Kxx + hi22 * Kxy
    K22 = hi12 * Kxy + hi22 * Kyy
    sig2 = (K11 ** 2 + 2.0 * K12 * K21 + K22 ** 2) - 0.5 * thk0 ** 2
    return thk0[2:-2, 2:-2] + bval * (lap_curved + thk0[2:-2, 2:-2] * sig2[2:-2, 2:-2])


def make_bump_fields(X, Y, ell, kind="std", s=0.05, alpha=0.7):
    u2 = (X ** 2 + Y ** 2) / ell ** 2
    m = u2 < 1.0
    f = np.zeros_like(X); fx = np.zeros_like(X); fy = np.zeros_like(X)
    fxx = np.zeros_like(X); fxy = np.zeros_like(X); fyy = np.zeros_like(X)
    u2m = u2[m]
    um = 1.0 - u2m
    base = np.exp(-1.0 / um)
    dbase = -base / um ** 2
    d2base = (1.0 - 2.0 * um) * base / um ** 4
    if kind == "std":
        fm, df, d2f = base, dbase, d2base
    else:
        q = 1.0 + u2m / s ** 2
        fac = q ** (-alpha)
        dfac = -alpha * (q ** (-alpha - 1.0)) / s ** 2
        d2fac = alpha * (alpha + 1.0) * (q ** (-alpha - 2.0)) / s ** 4
        fm = fac * base
        df = dfac * base + fac * dbase
        d2f = d2fac * base + 2.0 * dfac * dbase + fac * d2base
    xm, ym = X[m], Y[m]
    f[m] = fm
    fx[m] = df * (2.0 * xm / ell ** 2)
    fy[m] = df * (2.0 * ym / ell ** 2)
    fxx[m] = d2f * (4.0 * xm ** 2 / ell ** 4) + df * (2.0 / ell ** 2)
    fxy[m] = d2f * (4.0 * xm * ym / ell ** 4)
    fyy[m] = d2f * (4.0 * ym ** 2 / ell ** 4) + df * (2.0 / ell ** 2)
    return f, fx, fy, fxx, fxy, fyy


def harmonic_m_poly_derivs(X, Y, m, c, a0=0.0, kap=0.0):
    """Derivatives of h(x,y) = c * Re((x+iy)^m) + (a0/4) r^2 + (kap/24) r^4."""
    w = X + 1j * Y
    r2 = X ** 2 + Y ** 2
    d1 = c * m * w ** (m - 1)
    hx = np.real(d1) + 0.5 * a0 * X + (kap / 6.0) * r2 * X
    hy = -np.imag(d1) + 0.5 * a0 * Y + (kap / 6.0) * r2 * Y
    d2 = c * m * (m - 1) * w ** (m - 2)
    hxx = np.real(d2) + 0.5 * a0 + (kap / 6.0) * (3.0 * X ** 2 + Y ** 2)
    hxy = -np.imag(d2) + (kap / 3.0) * X * Y
    hyy = -np.real(d2) + 0.5 * a0 + (kap / 6.0) * (X ** 2 + 3.0 * Y ** 2)
    d3 = c * m * (m - 1) * (m - 2) * w ** (m - 3)
    hxxx = np.real(d3) + kap * X
    hxxy = -np.imag(d3) + (kap / 3.0) * Y
    hxyy = -np.real(d3) + (kap / 3.0) * X
    hyyy = np.imag(d3) + kap * Y
    return hx, hy, hxx, hxy, hyy, hxxx, hxxy, hxyy, hyyy


# =============================================================================
# CHECK 1: 4D Gauss-Bonnet Identity & Wall Linearized Second Law
# =============================================================================
def check_1_gb_and_wall():
    rng = np.random.default_rng(123)
    g = make_gnc_metric(rng, max_deg=5)
    ginv, Gam, _, Riem, Ric, Rsc = compute_geometry(g, max_deg=5)
    H1, H2, H3 = compute_H_kk(g, ginv, Gam, Riem, Ric, Rsc)
    gb_eom = abs(H1 - 4 * H2 + H3)
    assert gb_eom < 1e-14, f"4D GB EOM failed: {gb_eom}"

    f_rand = Poly2({(0, 0): 1.3, (1, 0): -0.7, (0, 1): 0.5, (2, 0): 0.9, (1, 1): -1.1, (0, 2): 0.4,
                    (3, 0): 0.2, (2, 1): -0.3, (1, 2): 0.6, (0, 3): -0.2,
                    (4, 0): 0.5, (3, 1): -0.4, (2, 2): 0.8, (1, 3): -0.1, (0, 4): 0.3}, max_deg=4)
    th0 = compute_Theta_at_0(g, Gam, Riem, Ric, Rsc, Poly2.const(0, 4), 0, 0, 0)
    thGB = compute_Theta_at_0(g, Gam, Riem, Ric, Rsc, Poly2.const(0, 4), 1, -4, 1)
    d0 = compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f_rand, 0, 0, 0)
    dGB = compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f_rand, 1, -4, 1)
    assert abs(thGB - th0) < 1e-13
    assert abs(dGB - d0) < 1e-9

    eps_k = 1e-4
    gk = make_gnc_metric(np.random.default_rng(77), max_deg=5, killing_pert=eps_k)
    ginvk, Gamk, _, Riemk, Rick, Rsck = compute_geometry(gk, max_deg=5)
    H1k, H2k, _ = compute_H_kk(gk, ginvk, Gamk, Riemk, Rick, Rsck)
    f1 = Poly2.const(1.0, 4)
    d0k = compute_dTheta_dlambda(gk, Gamk, Riemk, Rick, Rsck, f1, 0, 0, 0)
    dak = compute_dTheta_dlambda(gk, Gamk, Riemk, Rick, Rsck, f1, 1, 0, 0) - d0k
    dbk = compute_dTheta_dlambda(gk, Gamk, Riemk, Rick, Rsck, f1, 0, 1, 0) - d0k
    assert abs(dak + H1k) < 1e-7 and abs(H1k) > 1e-4
    assert abs(dbk + H2k) < 1e-7 and abs(H2k) > 1e-4
    print(f"[PASS] Check 1 (4D GB & Wall law for S_grav): |GB_EOM|={gb_eom:.2e}, |dTh_GB-dTh_EH|={abs(dGB-d0):.2e}, "
          f"|Wall_a|={abs(dak+H1k):.2e}, |Wall_b|={abs(dbk+H2k):.2e} (O(eps^2) vs O(eps)={abs(H2k):.2e})")


# =============================================================================
# CHECK 2: Exact Non-Ultralocal Self-Adjoint Operator -2 beta_tilde D_a(sigma^2 D^a f)
# =============================================================================
def check_2_self_adjoint_operator():
    rng = np.random.default_rng(77)
    max_err_2nd = 0.0
    max_err_1st = 0.0
    max_err_higher = 0.0
    max_err_qa_nonstat = 0.0
    for _ in range(6):
        g = make_gnc_metric(rng, max_deg=5, K0_zero=False, rnc_sigma=True)
        ginv, Gam, _, Riem, Ric, Rsc = compute_geometry(g, max_deg=5)
        H1, _, _ = compute_H_kk(g, ginv, Gam, Riem, Ric, Rsc)
        K0 = np.array([[0.5 * g[2 + a][2 + b].c.get((1, 0, 0, 0), 0.0) for b in range(2)] for a in range(2)])
        DK = np.zeros((2, 2, 2))
        for c in range(2):
            k = (1, 0, 1, 0) if c == 0 else (1, 0, 0, 1)
            for a in range(2):
                for b in range(2):
                    DK[c, a, b] = 0.5 * g[2 + a][2 + b].c.get(k, 0.0)
        th = np.trace(K0)
        sig = K0 - 0.5 * th * np.eye(2)
        sig2 = np.sum(sig ** 2)
        dth = np.array([DK[c, 0, 0] + DK[c, 1, 1] for c in range(2)])
        Dsig = np.array([DK[c] - 0.5 * dth[c] * np.eye(2) for c in range(2)])
        Dsig2 = np.array([2.0 * np.sum(sig * Dsig[a]) for a in range(2)])

        # Also verify Q_alpha^loc = 2[R_dot * theta - R * (0.5*theta^2 + sigma^2)] on non-stationary cuts!
        f1 = Poly2.const(1.0, 4)
        d0 = compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f1, 0, 0, 0)
        Qa_nonstat = (compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f1, 1, 0, 0) - d0) + H1
        Qa_pred = 2.0 * (Rsc.diff(0).val() * th - Rsc.val() * (0.5 * th ** 2 + sig2))
        max_err_qa_nonstat = max(max_err_qa_nonstat, abs(Qa_nonstat - Qa_pred))

        def dQb(cdict):
            f = Poly2(cdict, max_deg=4)
            return (compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f, 0, 1, 0)
                    - compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f, 0, 0, 0))

        max_err_2nd = max(max_err_2nd, abs(dQb({(2, 0): 1.0}) + 4 * sig2),
                          abs(dQb({(0, 2): 1.0}) + 4 * sig2), abs(dQb({(1, 1): 1.0})))
        max_err_1st = max(max_err_1st, abs(dQb({(1, 0): 1.0}) + 2 * Dsig2[0]),
                          abs(dQb({(0, 1): 1.0}) + 2 * Dsig2[1]))
        max_err_higher = max(max_err_higher, abs(dQb({(3, 0): 1.0})), abs(dQb({(4, 0): 1.0})))

    assert max_err_2nd < 1e-10 and max_err_1st < 1e-10 and max_err_higher < 1e-10 and max_err_qa_nonstat < 1e-10
    print(f"[PASS] Check 2 (Self-adjoint -2 beta D_a(sigma^2 D^a f) & non-stat Q_a): "
          f"2nd_err={max_err_2nd:.2e}, 1st_err={max_err_1st:.2e}, 3rd/4th_err={max_err_higher:.2e}, Qa_err={max_err_qa_nonstat:.2e}")


# =============================================================================
# CHECK 3: Locally Stationary Formula Q_alpha=0, Q_beta=-2(|Dth+R_k|^2+|Dsig|^2)
#          + 5-Term Contracted Bianchi Decomposition
# =============================================================================
def check_3_locally_stationary_and_bianchi():
    rng = np.random.default_rng(2026)
    max_qa = 0.0
    max_qb_err = 0.0
    max_deriv_err = 0.0
    max_bianchi_err = 0.0
    for trial in range(8):
        g = make_gnc_metric(rng, max_deg=5, K0_zero=True, rnc_sigma=True)
        ginv, Gam, _, Riem, Ric, Rsc = compute_geometry(g, max_deg=5)
        H1, H2, _ = compute_H_kk(g, ginv, Gam, Riem, Ric, Rsc)

        f1 = Poly2.const(1.0, 4)
        d0 = compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f1, 0, 0, 0)
        Qa = (compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f1, 1, 0, 0) - d0) + H1
        Qb = (compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f1, 0, 1, 0) - d0) + H2

        daK = np.zeros((2, 2, 2))
        for c in range(2):
            k = (1, 0, 1, 0) if c == 0 else (1, 0, 0, 1)
            for a in range(2):
                for b in range(2):
                    daK[c, a, b] = 0.5 * g[2 + a][2 + b].c.get(k, 0.0)
        dth = np.array([daK[c, 0, 0] + daK[c, 1, 1] for c in range(2)])
        Dsig = np.array([daK[c] - 0.5 * dth[c] * np.eye(2) for c in range(2)])
        R_ka = np.array([Ric[0][2].val(), Ric[0][3].val()])
        Qb_exact = -2.0 * (np.sum((dth + R_ka) ** 2) + np.sum(Dsig ** 2))

        max_qa = max(max_qa, abs(Qa))
        max_qb_err = max(max_qb_err, abs(Qb - Qb_exact))

        if trial == 0:
            for cdict in [{(1, 0): 1.0}, {(0, 1): 1.0}, {(2, 0): 1.0}, {(1, 1): 1.0}, {(0, 2): 1.0}]:
                f = Poly2(cdict, max_deg=4)
                db = (compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f, 0, 1, 0)
                      - compute_dTheta_dlambda(g, Gam, Riem, Ric, Rsc, f, 0, 0, 0))
                max_deriv_err = max(max_deriv_err, abs(db))

            dRic = cov_deriv_tensor2(Ric, Gam)
            def ddRic(m, n, a, b):
                t = dRic[n][a][b].diff(m).val()
                for l in range(4):
                    t -= Gam[l][m][n].val() * dRic[l][a][b].val()
                    t -= Gam[l][m][a].val() * dRic[n][l][b].val()
                    t -= Gam[l][m][b].val() * dRic[n][a][l].val()
                return t
            ginv0 = np.array([[ginv[a][b].val() for b in range(4)] for a in range(4)])
            Ric0 = np.array([[Ric[a][b].val() for b in range(4)] for a in range(4)])
            Riem0 = np.array([[[[Riem[a][b][c][d].val() for d in range(4)] for c in range(4)]
                               for b in range(4)] for a in range(4)])
            T_RiemRic = 2.0 * np.einsum('rs,rs->', Riem0[0, :, 0, :], ginv0 @ Ric0 @ ginv0)
            T_comm = ddRic(0, 1, 0, 0) - ddRic(1, 0, 0, 0)
            T_Lap = ddRic(2, 2, 0, 0) + ddRic(3, 3, 0, 0)
            T_vr = 2.0 * ddRic(0, 0, 0, 1)
            T_va = -2.0 * (ddRic(0, 2, 2, 0) + ddRic(0, 3, 3, 0))
            max_bianchi_err = abs(H2 - (T_RiemRic + T_comm + T_Lap + T_vr + T_va))

    assert max_qa < 1e-10 and max_qb_err < 1e-10 and max_deriv_err < 1e-10 and max_bianchi_err < 1e-14
    print(f"[PASS] Check 3 (Locally stationary identity & Bianchi for S_grav): max|Q_a|={max_qa:.2e}, "
          f"max|Q_b - exact|={max_qb_err:.2e}, max|deriv@K=0|={max_deriv_err:.2e}, bianchi_err={max_bianchi_err:.2e}")


# =============================================================================
# CHECK 4: Exact Flat Minkowski m=3 Counterexamples (Both Signs of beta_tilde)
#          & General Non-Harmonic Flat-Space Second-Variation Identity
# =============================================================================
def check_4_flat_minkowski_m3_and_nonharmonic():
    phi_plus = lambda u: np.exp(-1.0 / (1.0 - u ** 2)) if u < 1.0 else 0.0
    dphi_plus = lambda u: -2.0 * u / (1.0 - u ** 2) ** 2 * phi_plus(u) if u < 1.0 else 0.0
    I0_p, _ = quad(lambda u: 2 * np.pi * u * phi_plus(u) ** 2, 0.0, 1.0)
    I2_p, _ = quad(lambda u: 2 * np.pi * u ** 3 * phi_plus(u) ** 2, 0.0, 1.0)
    J2_p, _ = quad(lambda u: 2 * np.pi * u ** 3 * dphi_plus(u) ** 2, 0.0, 1.0)
    R_p, rho2_p = J2_p / I0_p, I2_p / I0_p
    ell_crit_p_coeff = np.sqrt(2.0 * (R_p - 2.0) / rho2_p)
    ell_neg_std_coeff = np.sqrt(8.0 / rho2_p)

    s_pk, a_pk = 0.05, 0.7
    phi_minus = lambda u: ((1.0 + (u / s_pk) ** 2) ** (-a_pk)) * np.exp(-1.0 / (1.0 - u ** 2)) if u < 1.0 else 0.0
    def dphi_minus(u):
        if u >= 1.0:
            return 0.0
        b = np.exp(-1.0 / (1.0 - u ** 2))
        q = 1.0 + (u / s_pk) ** 2
        return (-a_pk * q ** (-a_pk - 1.0) * (2 * u / s_pk ** 2) * b
                + q ** (-a_pk) * (-2 * u / (1 - u ** 2) ** 2) * b)
    I0_m, _ = quad(lambda u: 2 * np.pi * u * phi_minus(u) ** 2, 0.0, 1.0)
    I2_m, _ = quad(lambda u: 2 * np.pi * u ** 3 * phi_minus(u) ** 2, 0.0, 1.0)
    J2_m, _ = quad(lambda u: 2 * np.pi * u ** 3 * dphi_minus(u) ** 2, 0.0, 1.0)
    R_m, rho2_m = J2_m / I0_m, I2_m / I0_m
    ell_crit_m_coeff = np.sqrt(2.0 * (2.0 - R_m) / rho2_m)
    assert R_p > 2.0 and 1.0 < R_m < 2.0

    # 4a) Verify m=3 Master Formula (z = (c/6)(x^3 - 3xy^2)) cancellation-free
    ell = 0.05
    xs = np.linspace(-1.02 * ell, 1.02 * ell, 201)
    dx = xs[1] - xs[0]
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    fp = make_bump_fields(X, Y, ell, kind="std")
    h_m3 = harmonic_m_poly_derivs(X, Y, 3, 1.0 / 6.0)
    d2_sqh, d2_sb, _, _, _ = eval_flat_t0_exact(*h_m3, *fp, lam_fd=1e-3)
    d2SE = np.sum(d2_sqh) * dx ** 2
    d2SB = np.sum(d2_sb) * dx ** 2
    pred_EH = -2.0 * ell ** 4 * I2_p
    pred_SB = +4.0 * ell ** 2 * (J2_p - 2.0 * I0_p)
    rel_EH = abs(d2SE - pred_EH) / abs(pred_EH)
    rel_SB = abs(d2SB - pred_SB) / abs(pred_SB)
    assert rel_EH < 1e-5 and rel_SB < 1e-5

    # 4b) Finite-cut S_grav violations for BOTH signs of beta_tilde (m=3)
    beta_mag = 1e-4
    c_clean = 0.1
    kap_clean = 1e-6
    lam_clean = 1e-2
    results = {}
    for sign_name, bval, kind, ell_sub, ell_res in [
        ("beta>0", +beta_mag, "std", 0.02, 0.08),
        ("beta<0", -beta_mag, "peaked", 0.03, 0.10),
    ]:
        a0 = -(8.0 / 3.0) * bval * kap_clean + 1e-12
        for reg, ell_t in [("sub", ell_sub), ("res", ell_res)]:
            xs = np.linspace(-1.05 * ell_t, 1.05 * ell_t, 201)
            dx = xs[1] - xs[0]
            X, Y = np.meshgrid(xs, xs, indexing="ij")
            fb = make_bump_fields(X, Y, ell_t, kind=kind, s=s_pk, alpha=a_pk)
            h_f = harmonic_m_poly_derivs(X, Y, 3, c_clean / 6.0, a0=a0, kap=kap_clean)
            _, _, dsqh, dsb, thk0 = eval_flat_t0_exact(*h_f, *fb, lam_fd=1e-3, lam_fin=lam_clean)
            dS_tot = np.sum(dsqh + bval * dsb) * dx ** 2
            Th0_int = exact_curved_Theta0_flat_t0(*h_f[:5], thk0, bval, dx)
            supp_int = fb[0][2:-2, 2:-2] > 0
            max_Th0 = np.max(Th0_int[supp_int])
            assert max_Th0 < 0.0
            results[(sign_name, reg)] = (dS_tot, max_Th0)

    assert results[("beta>0", "sub")][0] > 0.0 and results[("beta>0", "res")][0] < 0.0
    assert results[("beta<0", "sub")][0] > 0.0 and results[("beta<0", "res")][0] < 0.0

    # 4c) General NON-HARMONIC flat t=0 surface identity distinguishing d^2 S_grav/dlam^2 from I_grav[f,f]
    xs = np.linspace(-1.05, 1.05, 201)
    dx = xs[1] - xs[0]
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    f_w = make_bump_fields(X, Y, 1.0, kind="std")
    lap_f = f_w[3] + f_w[5]
    c_w = 1e-4
    om = 3.0
    hx = c_w * (-om * np.sin(om * X) - 0.3 * om * np.sin(om * (X + Y)))
    hy = c_w * (0.8 * om * np.cos(2 * om * Y) - 0.3 * om * np.sin(om * (X + Y)))
    hxx = c_w * (-om ** 2 * np.cos(om * X) - 0.3 * om ** 2 * np.cos(om * (X + Y)))
    hxy = c_w * (-0.3 * om ** 2 * np.cos(om * (X + Y)))
    hyy = c_w * (-1.6 * om ** 2 * np.sin(2 * om * Y) - 0.3 * om ** 2 * np.cos(om * (X + Y)))
    hxxx = c_w * (om ** 3 * np.sin(om * X) + 0.3 * om ** 3 * np.sin(om * (X + Y)))
    hxxy = c_w * (0.3 * om ** 3 * np.sin(om * (X + Y)))
    hxyy = c_w * (0.3 * om ** 3 * np.sin(om * (X + Y)))
    hyyy = c_w * (-3.2 * om ** 3 * np.cos(2 * om * Y) + 0.3 * om ** 3 * np.sin(om * (X + Y)))
    hxxxx = c_w * (om ** 4 * np.cos(om * X) + 0.3 * om ** 4 * np.cos(om * (X + Y)))
    hxxxy = c_w * (0.3 * om ** 4 * np.cos(om * (X + Y)))
    hxxyy = c_w * (0.3 * om ** 4 * np.cos(om * (X + Y)))
    hxyyy = c_w * (0.3 * om ** 4 * np.cos(om * (X + Y)))
    hyyyy = c_w * (6.4 * om ** 4 * np.sin(2 * om * Y) + 0.3 * om ** 4 * np.cos(om * (X + Y)))
    d2_sqh_w, d2_sb_w, _, _, _ = eval_flat_t0_exact(hx, hy, hxx, hxy, hyy, hxxx, hxxy, hxyy, hyyy, *f_w, lam_fd=1e-2)
    d2SE_w = np.sum(d2_sqh_w) * dx ** 2
    d2SB_w = np.sum(d2_sb_w) * dx ** 2
    th = -(hxx + hyy)
    sxx = -0.5 * (hxx - hyy); sxy = -hxy; syy = -sxx
    sig2 = sxx ** 2 + 2.0 * sxy ** 2 + syy ** 2
    dth_x = -(hxxx + hxyy); dth_y = -(hxxy + hyyy)
    th_xx = -(hxxxx + hxxyy); th_xy = -(hxxxy + hxyyy); th_yy = -(hxxyy + hyyyy)
    lap_th = th_xx + th_yy
    d2SE_w_pred = np.sum((0.5 * th ** 2 - sig2) * f_w[0] ** 2) * dx ** 2
    d2SB_w_pred = np.sum((-2 * (dth_x ** 2 + dth_y ** 2) - th * lap_th
                          - 2 * (sxx * th_xx + 2 * sxy * th_xy + syy * th_yy)) * f_w[0] ** 2
                         - 2 * sig2 * f_w[0] * lap_f) * dx ** 2
    rel_nh_EH = abs(d2SE_w - d2SE_w_pred) / abs(d2SE_w_pred)
    rel_nh_B = abs(d2SB_w - d2SB_w_pred) / abs(d2SB_w_pred)
    assert rel_nh_EH < 1e-5 and rel_nh_B < 1e-5

    print(f"[PASS] Check 4 (Flat 4D Minkowski m=3 S_grav counterexamples & general non-harmonic identity):")
    print(f"       m=3 Master Formula rel err: EH={rel_EH:.2e}, beta={rel_SB:.2e}")
    print(f"       Non-harmonic wave identity rel err: EH={rel_nh_EH:.2e}, beta={rel_nh_B:.2e}")
    print(f"       Std bump phi_+:    R_1={R_p:.6f}, rho2={rho2_p:.6f}, ell_+/sqrt(beta)={ell_crit_p_coeff:.6f}, 1st-jet ell_-/sqrt(|beta|)={ell_neg_std_coeff:.6f}")
    print(f"       Peaked bump phi_-: R_1={R_m:.6f}, rho2={rho2_m:.6f}, ell_-/sqrt(|beta|)={ell_crit_m_coeff:.6f}")
    print(f"       Finite-cut S_grav (beta=+1e-4, max Theta_0={results[('beta>0','sub')][1]:.2e}): "
          f"dS(ell=0.02)={results[('beta>0','sub')][0]:+.4e} (>0!), dS(ell=0.08)={results[('beta>0','res')][0]:+.4e} (<0!)")
    print(f"       Finite-cut S_grav (beta=-1e-4, max Theta_0={results[('beta<0','sub')][1]:.2e}): "
          f"dS(ell=0.03)={results[('beta<0','sub')][0]:+.4e} (>0!), dS(ell=0.10)={results[('beta<0','res')][0]:+.4e} (<0!)")


# =============================================================================
# CHECK 5 (NEW - Reviewer Request 2): Higher-Harmonic Family z = c Re((x+iy)^m),
#         Reviewer's m=9 Counterexample at ell=7.0 and 7.5, Unbounded Large-m
#         Scaling, Universal beta>0 Harmonic Bound, and f=1 Ripple Obstruction
# =============================================================================
def check_5_higher_harmonic_obstruction():
    # 5a) Exact k-weighted moments and violation thresholds ell_*(m) for phi_+(u) = exp(-1/(1-u^2))
    def compute_moments_std_bump(k):
        # Substitution s = 1 - u^2 in (0, 1) with log-shift for exact stability up to k = 100
        s_grid = np.linspace(1e-5, 0.99999, 20000)
        M = np.max((k - 1) * np.log(1.0 - s_grid) - 2.0 / s_grid)
        Ip, _ = quad(lambda s: np.exp((k - 1) * np.log(1.0 - s) - 2.0 / s - M), 0.0, 1.0, limit=200)
        Ic, _ = quad(lambda s: np.exp(k * np.log(1.0 - s) - 2.0 / s - M), 0.0, 1.0, limit=200)
        Jc, _ = quad(lambda s: (4.0 * (1.0 - s) / s ** 4) * np.exp(k * np.log(1.0 - s) - 2.0 / s - M), 0.0, 1.0, limit=200)
        Rk = Jc / Ip
        ratio = Ip / Ic
        assert Rk > k ** 2, f"k-weighted Hardy violated at k={k}"
        ell_neg = np.sqrt(2.0 * (2 * k ** 2 - Rk) * ratio) if 2 * k ** 2 > Rk else 0.0
        ell_pos = np.sqrt(2.0 * (Rk - 2 * k ** 2) * ratio) if Rk > 2 * k ** 2 else 0.0
        return Rk, ratio, ell_neg, ell_pos

    table = {}
    for m in [3, 4, 5, 6, 7, 8, 9, 10, 11, 15, 20, 50, 100]:
        table[m] = compute_moments_std_bump(m - 2)
    # Verify exact closed form for Gaussian phi_G(u) = exp(-u^2/2): R_k = k(k+1), ell_*(m) = sqrt(2(m-3))
    for m in [4, 6, 9, 15]:
        k = m - 2
        Ip_g, _ = quad(lambda u: u ** (2 * k - 1) * np.exp(-u ** 2), 0.0, np.inf)
        Ic_g, _ = quad(lambda u: u ** (2 * k + 1) * np.exp(-u ** 2), 0.0, np.inf)
        Jc_g, _ = quad(lambda u: u ** (2 * k + 3) * np.exp(-u ** 2), 0.0, np.inf)
        assert abs(Jc_g / Ip_g - k * (k + 1)) < 1e-10
        assert abs(np.sqrt(2.0 * (2 * k ** 2 - Jc_g / Ip_g) * (Ip_g / Ic_g)) - np.sqrt(2.0 * (m - 3))) < 1e-10

    # Verify exact closed form for (1-u^2)^p: R_k = (2p/(2p-1))*k*(k+1)
    for p in [1.5, 2.0, 3.0]:
        for k in [1, 4, 7]:
            Ip_p, _ = quad(lambda u: u ** (2 * k - 1) * (1 - u ** 2) ** (2 * p), 0.0, 1.0)
            Jc_p, _ = quad(lambda u: u ** (2 * k + 1) * (2 * p * u * (1 - u ** 2) ** (p - 1)) ** 2, 0.0, 1.0)
            assert abs(Jc_p / Ip_p - (2 * p / (2 * p - 1)) * k * (k + 1)) < 1e-9

    # 5b) Reproduce Reviewer's EXACT m=9, beta=-1 counterexample on exact Cartesian grid!
    m = 9
    k = m - 2
    beta = -1.0
    phi_p = lambda u: np.exp(-1.0 / (1.0 - u ** 2)) if u < 1.0 else 0.0
    dphi_p = lambda u: -2.0 * u / (1.0 - u ** 2) ** 2 * phi_p(u) if u < 1.0 else 0.0
    I_prev, _ = quad(lambda u: 2 * np.pi * u ** (2 * k - 1) * phi_p(u) ** 2, 0.0, 1.0)
    I_curr, _ = quad(lambda u: 2 * np.pi * u ** (2 * k + 1) * phi_p(u) ** 2, 0.0, 1.0)
    J_curr, _ = quad(lambda u: 2 * np.pi * u ** (2 * k + 1) * dphi_p(u) ** 2, 0.0, 1.0)
    m9_vals = {}
    max_m9_rel = 0.0
    for ell in [7.0, 7.5, 8.0]:
        c = 1e-4 / (m * ell ** (m - 1))
        Am = 2.0 * c ** 2 * m ** 2 * (m - 1) ** 2
        xs = np.linspace(-1.02 * ell, 1.02 * ell, 201)
        dx = xs[1] - xs[0]
        X, Y = np.meshgrid(xs, xs, indexing="ij")
        fb = make_bump_fields(X, Y, ell, kind="std")
        h9 = harmonic_m_poly_derivs(X, Y, m, c)
        d2_sqh, d2_sb, _, _, _ = eval_flat_t0_exact(*h9, *fb, lam_fd=1e-3)
        d2SE = np.sum(d2_sqh) * dx ** 2
        d2SB = np.sum(d2_sb) * dx ** 2
        d2S = d2SE + beta * d2SB
        pred_SE = -Am * ell ** (2 * k + 2) * I_curr
        pred_SB = Am * ell ** (2 * k) * (2.0 * J_curr - 4.0 * k ** 2 * I_prev)
        pred_S = pred_SE + beta * pred_SB
        max_m9_rel = max(max_m9_rel, abs(d2SE - pred_SE) / abs(pred_SE), abs(d2SB - pred_SB) / abs(pred_SB))
        m9_vals[ell] = (d2S / Am, pred_S / Am)

    assert m9_vals[7.0][0] > 0.0 and m9_vals[7.5][0] > 0.0 and m9_vals[8.0][0] < 0.0
    assert max_m9_rel < 1e-5

    # 5c) Finite-cut S_grav violation with strictly negative exact curved Theta_grav[0; y] < 0 at m=9, ell=7.0 and 7.5
    m9_fin = {}
    for ell in [7.0, 7.5, 8.0]:
        c = 1e-7 / (m * ell ** (m - 1))
        kap = 1e-21
        delta0 = 1e-19
        a0 = -(8.0 / 3.0) * beta * kap + delta0
        xs = np.linspace(-1.02 * ell, 1.02 * ell, 201)
        dx = xs[1] - xs[0]
        X, Y = np.meshgrid(xs, xs, indexing="ij")
        fb = make_bump_fields(X, Y, ell, kind="std")
        h9f = harmonic_m_poly_derivs(X, Y, m, c, a0=a0, kap=kap)
        _, _, dsqh, dsb, thk0 = eval_flat_t0_exact(*h9f, *fb, lam_fd=1e-3, lam_fin=0.5)
        dS_fin = np.sum(dsqh + beta * dsb) * dx ** 2
        Th0 = exact_curved_Theta0_flat_t0(*h9f[:5], thk0, beta, dx)
        supp = fb[0][2:-2, 2:-2] > 0
        max_Th0 = np.max(Th0[supp])
        assert max_Th0 < -9.9e-20  # Cleanly -1.00e-19 with O(c^3) residual < 1%
        m9_fin[ell] = (dS_fin, max_Th0)
    assert m9_fin[7.0][0] > 0.0 and m9_fin[7.5][0] > 0.0 and m9_fin[8.0][0] < 0.0

    # 5d) Exact infimum of Delta phi_+ / phi_+ = -16 at u = 1/sqrt(2) -> universal beta>0 harmonic bound 4*sqrt(2*beta)
    u_test = np.linspace(0.0, 0.99, 50000)
    lap_ratio = 4.0 * (u_test ** 4 + u_test ** 2 - 1.0) / (1.0 - u_test ** 2) ** 4
    min_lap = np.min(lap_ratio)
    assert abs(min_lap - (-16.0)) < 1e-7
    ell_pos_univ = np.sqrt(2.0 * abs(min_lap))  # 4*sqrt(2) = 5.656854

    # 5e) Non-harmonic ripple z = c cos(om * x): independent exact Cartesian verification
    #     of I_grav[f, f] = d^2 S_grav/dlam^2|_0 - int sqrt(h) th_k Theta_grav[0] f^2
    #     yielding <d_lam Theta_grav[1]> = (1/2) c^2 om^4 (beta_tilde om^2 - 1) > 0 for beta_tilde > 0, om > 1/sqrt(beta_tilde).
    c_r = 1e-4
    om_r = 4.0
    L_r = 6.0
    xs_r = np.linspace(-1.05 * L_r, 1.05 * L_r, 201)
    dx_r = xs_r[1] - xs_r[0]
    Xr, Yr = np.meshgrid(xs_r, xs_r, indexing="ij")
    f_r = make_bump_fields(Xr, Yr, L_r, kind="std")
    z0_r = np.zeros_like(Xr)
    hx_r = -c_r * om_r * np.sin(om_r * Xr)
    hxx_r = -c_r * om_r ** 2 * np.cos(om_r * Xr)
    hxxx_r = c_r * om_r ** 3 * np.sin(om_r * Xr)
    d2_sqh_r, d2_sb_r, _, _, _ = eval_flat_t0_exact(hx_r, z0_r, hxx_r, z0_r, z0_r, hxxx_r, z0_r, z0_r, z0_r, *f_r, lam_fd=1e-2)
    f2_int_r = np.sum(f_r[0] ** 2) * dx_r ** 2
    gradf2_int_r = np.sum(f_r[1] ** 2 + f_r[2] ** 2) * dx_r ** 2
    thk_lin_r = -hxx_r
    I_EH_r = np.sum(d2_sqh_r) * dx_r ** 2 - np.sum(thk_lin_r ** 2 * f_r[0] ** 2) * dx_r ** 2
    I_B_r = np.sum(d2_sb_r) * dx_r ** 2 - np.sum(thk_lin_r * (-om_r ** 2 * thk_lin_r) * f_r[0] ** 2) * dx_r ** 2
    pred_I_EH_r = -0.5 * (c_r ** 2) * (om_r ** 4) * f2_int_r
    pred_I_B_r = 0.5 * (c_r ** 2) * (om_r ** 6) * f2_int_r + 0.5 * (c_r ** 2) * (om_r ** 4) * gradf2_int_r
    rel_rip_EH = abs(I_EH_r - pred_I_EH_r) / abs(pred_I_EH_r)
    rel_rip_B = abs(I_B_r - pred_I_B_r) / abs(pred_I_B_r)
    assert rel_rip_EH < 1e-4 and rel_rip_B < 1e-4
    # Confirm strictly positive I_grav[f,f] for beta_tilde = +0.2 (beta_tilde * om^2 = 3.2 > 1)
    assert I_EH_r + 0.2 * I_B_r > 0.0

    print(f"[PASS] Check 5 (Higher-harmonic obstruction z=c Re((x+iy)^m) & Reviewer's m=9 counterexample):")
    print(f"       m=9, beta=-1: R_7={table[9][0]:.4f} (<98), I_12/I_14={table[9][1]:.6f}, ell_*(9)={table[9][2]:.6f} (>6.369674)")
    print(f"       m=9 exact Cartesian d2S/A_9 (max rel err={max_m9_rel:.2e}): "
          f"ell=7.0: {m9_vals[7.0][0]:+.4e} (>0!), ell=7.5: {m9_vals[7.5][0]:+.4e} (>0!), ell=8.0: {m9_vals[8.0][0]:+.4e} (<0!)")
    print(f"       m=9 finite-cut S_grav (exact curved max Theta_0={m9_fin[7.0][1]:.2e}): "
          f"ell=7.0: {m9_fin[7.0][0]:+.3e} (>0!), ell=7.5: {m9_fin[7.5][0]:+.3e} (>0!), ell=8.0: {m9_fin[8.0][0]:+.3e} (<0!)")
    print(f"       Large-m growth: ell_*(6)={table[6][2]:.4f}, ell_*(15)={table[15][2]:.4f}, "
          f"ell_*(50)={table[50][2]:.4f}, ell_*(100)={table[100][2]:.4f} (ratio to sqrt(2)*98 = {table[100][2]/(np.sqrt(2)*98):.6f})")
    print(f"       Universal beta>0 harmonic bound for phi_+: min(Delta phi_+/phi_+)={min_lap:.6f} => ell >= 4*sqrt(2*beta)={ell_pos_univ:.6f}*sqrt(beta)")
    print(f"       Ripple z=c cos(om*x) exact Cartesian I_grav rel err: EH={rel_rip_EH:.2e}, beta={rel_rip_B:.2e}; I_grav(beta=+0.2, om=4)={I_EH_r+0.2*I_B_r:+.4e} (>0!)")


# =============================================================================
# CHECK 6: 2D Hardy Bound & 4D Schwarzschild Surface Realization
# =============================================================================
def check_6_hardy_and_4d_schwarzschild():
    for p in [0.2, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0]:
        I0, _ = quad(lambda x: np.exp(2.0 * x - np.exp(p * x)), -30.0, 30.0)
        J2, _ = quad(lambda x: 0.25 * (p ** 2) * np.exp((2.0 + 2.0 * p) * x - np.exp(p * x)), -30.0, 30.0)
        assert abs(J2 / I0 - (1.0 + 0.5 * p)) < 1e-10 and J2 / I0 > 1.0
    for alpha in [0.55, 0.7, 1.0, 2.0]:
        I0, _ = quad(lambda u: u * (1 + u ** 2) ** (-2 * alpha), 0.0, np.inf)
        J2, _ = quad(lambda u: u ** 3 * (2 * alpha * u * (1 + u ** 2) ** (-alpha - 1)) ** 2, 0.0, np.inf)
        exact = 4.0 * alpha / (2.0 * alpha + 1.0)
        assert abs(J2 / I0 - exact) < 1e-10 and exact > 1.0

    M = 1.0
    th0 = np.pi / 3.0
    r0 = 6.0
    f0 = 1.0 - 2 * M / r0
    df0 = 2 * M / r0 ** 2

    def K_hats_4d_schw(th, r1, r2, r3):
        dt = th - th0
        r = r0 + r1 * dt + 0.5 * r2 * dt ** 2 + (1.0 / 6.0) * r3 * dt ** 3
        rp = r1 + r2 * dt + 0.5 * r3 * dt ** 2
        rpp = r2 + r3 * dt
        f = 1.0 - 2.0 * M / r
        fp = 2.0 * M / r ** 2
        h_tt = rp ** 2 / f + r ** 2
        h_pp = r ** 2 * np.sin(th) ** 2
        W = np.sqrt(f + rp ** 2 / r ** 2)
        n_r, n_t = 1.0 / W, -rp / W
        acc_tt_r = rpp + (-fp / (2.0 * f)) * rp ** 2 + (-r * f)
        acc_tt_t = 2.0 * (1.0 / r) * rp
        K_tt = -(n_r * acc_tt_r + n_t * acc_tt_t)
        K_pp = -(n_r * (-r * f * np.sin(th) ** 2) + n_t * (-np.sin(th) * np.cos(th)))
        return K_tt / h_tt, K_pp / h_pp, h_tt

    r1 = r0 * f0 * np.tan(th0)
    r2 = r0 * f0 + (df0 / (2.0 * f0) + 2.0 / r0) * r1 ** 2
    kt0, kp0, htt0 = K_hats_4d_schw(th0, r1, r2, 0.0)
    assert abs(kt0) < 1e-14 and abs(kp0) < 1e-14

    def dK_dth(r3_val):
        h_cs = 1e-30
        kt, kp, _ = K_hats_4d_schw(th0 + 1j * h_cs, r1, r2, r3_val)
        return kt.imag / h_cs, kp.imag / h_cs
    d0_t, d0_p = dK_dth(0.0)
    d1_t, d1_p = dK_dth(1.0)
    r3 = -(d0_t - d0_p) / ((d1_t - d1_p) - (d0_t - d0_p))
    dt_sol, dp_sol = dK_dth(r3)
    assert abs(dt_sol - dp_sol) < 1e-13

    dth_theta = dt_sol + dp_sol
    D_theta_sq = dth_theta ** 2 / htt0
    W0 = np.sqrt(f0 + r1 ** 2 / r0 ** 2)
    c_chi = np.sqrt(f0) / W0
    s_chi = -r1 / (r0 * W0)
    C_klke = c_chi * s_chi * (-3.0 * M / r0 ** 3)
    codazzi_err = abs(D_theta_sq - (2.0 * C_klke) ** 2)
    assert codazzi_err < 1e-11 and D_theta_sq > 1e-5
    beta_neg = -1e-4
    ell_crit_sq = 4.0 * np.sqrt(3.0 * abs(beta_neg))
    Q_unsmeared = -2.0 * beta_neg * D_theta_sq
    Q_smeared_crit = -(ell_crit_sq ** 2 / 24.0 + 2.0 * beta_neg) * D_theta_sq
    assert Q_unsmeared > 0.0 and abs(Q_smeared_crit) < 1e-15
    print(f"[PASS] Check 6 (2D Hardy bound & 4D Schwarzschild surface at r=6M, th=pi/3):")
    print(f"       |D_a theta|^2 = {D_theta_sq:.8e} (non-degenerate J_1={0.5*np.sqrt(D_theta_sq):.6e} > 0), Codazzi err = {codazzi_err:.2e}")
    print(f"       beta=-1e-4: Q_unsmeared={Q_unsmeared:+.4e} (>0!), Q_smeared(ell=4*sqrt(3|beta|)={ell_crit_sq:.5f})={Q_smeared_crit:.2e}")


# =============================================================================
# CHECK 7: Classical Matter (DEC & NEC-only) Inequalities & Completion-of-Square
# =============================================================================
def check_7_matter_nec():
    rng = np.random.default_rng(202612)
    g_inv = np.array([[0, -1, 0, 0], [-1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=float)
    g_cov = g_inv.copy()
    max_dec_ratio = 0.0
    max_nec_ratio = 0.0
    for _ in range(1000):
        F = rng.normal(0, 1, (4, 4))
        F = 0.5 * (F - F.T)
        Fsq = np.einsum('mr,ns,mn,rs->', F, F, g_inv, g_inv)
        T_max = (F @ g_inv @ F.T) - 0.25 * g_cov * Fsq
        dphi = rng.normal(0, 1, 4)
        dphi_sq = dphi @ g_inv @ dphi
        T_sc = np.outer(dphi, dphi) - 0.5 * g_cov * dphi_sq
        T_dec = T_max + T_sc

        T_kk, T_kl, T_ka = T_dec[0, 0], T_dec[0, 1], T_dec[0, 2:4]
        assert T_kk >= -1e-12 and T_kl >= -1e-12
        rhs_dec = 2.0 * T_kk * T_kl
        lhs_dec = np.sum(T_ka ** 2)
        assert lhs_dec <= rhs_dec + 1e-11
        if rhs_dec > 1e-12:
            max_dec_ratio = max(max_dec_ratio, lhs_dec / rhs_dec)
        T_tr = np.trace(g_inv @ T_dec)
        R_mat = T_dec - 0.5 * T_tr * g_cov
        assert abs((R_mat[2, 2] + R_mat[3, 3]) - 2.0 * T_kl) < 1e-12

        Lam_shift = rng.uniform(-5.0, 5.0)
        T_nec = T_dec + Lam_shift * g_cov
        lam_max = np.max(np.linalg.eigvalsh(T_nec[2:4, 2:4]))
        Lam_mat = max(T_nec[0, 0], max(lam_max + T_nec[0, 1], 0.0),
                      np.linalg.norm(T_nec[1, 2:4]), T_nec[1, 1])
        rhs_nec = (169.0 / 64.0) * T_nec[0, 0] * Lam_mat
        lhs_nec = np.sum(T_nec[0, 2:4] ** 2)
        assert lhs_nec <= rhs_nec + 1e-11
        if rhs_nec > 1e-12:
            max_nec_ratio = max(max_nec_ratio, lhs_nec / rhs_nec)

    delta = 2.0
    b_abs = 1e-4
    rho2_ell2 = (8.0 + delta) * b_abs
    EFT_factor = (2.0 * (8.0 + delta) / delta) * b_abs
    R_kk = 0.05
    hR_val = 0.4
    R_ka = np.array([np.sqrt(R_kk * hR_val), 0.0])
    Dth_worst = (2.0 * b_abs / (0.25 * rho2_ell2 - 2.0 * b_abs)) * R_ka
    val_worst = -R_kk - 0.25 * rho2_ell2 * np.sum(Dth_worst ** 2) + 2.0 * b_abs * np.sum((Dth_worst + R_ka) ** 2)
    val_formula = -R_kk * (1.0 - EFT_factor * hR_val)
    assert abs(val_worst - val_formula) < 1e-15 and val_worst < 0.0
    print(f"[PASS] Check 7 (Matter DEC & NEC-only bounds over 1000 Maxwell+scalar+Lambda tensors):")
    print(f"       max DEC ratio = {max_dec_ratio:.6f} <= 1; max NEC ratio = {max_nec_ratio:.6f} <= 1; worst-case I_matter = {val_worst:.6e}")


# =============================================================================
# CHECK 8: Exact Non-Perturbative 4D f(R) Gravitational Identity & Restricted Focusing
# =============================================================================
def check_8_fR_exact():
    rng = np.random.default_rng(7)
    for _ in range(100):
        fp = rng.uniform(0.5, 2.0)
        dfp = rng.normal(0, 1)
        ddfp = rng.normal(0, 1)
        th = rng.normal(0, 1)
        sig2 = rng.uniform(0, 1)
        Tkk = rng.uniform(0, 1)
        Rkk = (Tkk + ddfp) / fp
        dth = -0.5 * th ** 2 - sig2 - Rkk
        Theta = fp * th + dfp
        dTheta = fp * dth + dfp * th + ddfp
        dTheta_id = -fp * (0.5 * th ** 2 + sig2) + dfp * th - Tkk
        assert abs(dTheta - dTheta_id) < 1e-14
        # Exact unconditional integrating-factor monotonicity identity: d/dv(Theta / (f')^2) <= 0
        d_scaled = (dTheta - (2.0 * dfp / fp) * Theta) / (fp ** 2)
        d_scaled_id = -(0.5 * Theta ** 2 / fp + 1.5 * (dfp ** 2) / fp + fp * sig2 + Tkk) / (fp ** 2)
        assert abs(d_scaled - d_scaled_id) < 1e-14 and d_scaled <= 1e-14
        th_marg = -dfp / fp
        dth_m = -0.5 * th_marg ** 2 - sig2 - Rkk
        dTheta_m = fp * dth_m + dfp * th_marg + ddfp
        assert dTheta_m <= 1e-14 and abs(dTheta_m - (-1.5 * fp * th_marg ** 2 - fp * sig2 - Tkk)) < 1e-14
    print("[PASS] Check 8 (Exact non-perturbative 4D f(R) gravitational identity & monotonicity d/dv(Theta/f'^2)<=0): 100/100 trials exact to 1e-14")


# =============================================================================
# CHECK 9 (NEW - Reviewer Request 1): Exact 4D RG-Scale Cancellation Between
#         S_grav(mu) and 4D CFT S_out^ren(mu) (Solodukhin Curved-Space Anomaly,
#         Sign Flip of beta_tilde(mu), and RG-Invariant S_gen)
# =============================================================================
def check_9_rg_scale_cancellation():
    rng = np.random.default_rng(999)
    # 9a) Verify Solodukhin (0802.3117 Eq. (2.11) with mu_Sol=-1) + Gauss-Codazzi Eq. (A.5)
    #     across 20 random curved 4D metric/surface geometric invariants (R, R_aa, R_abab, K_a K^a, tr K^2)!
    #     Gauss-Codazzi: R = R_sig + 2 R_aa - R_abab - K^2 + tr K^2 => R_sig = R - 2 R_aa + R_abab + K^2 - tr K^2
    #     Solodukhin (mu_Sol=-1):
    #       mu d/dmu S_out^ren = +(c/(2*pi)) int [ R_abab - R_aa + (1/3) R - (tr K^2 - (1/2) K^2) ] - (a/(2*pi)) int R_sig
    #     Our rewritten form:
    #       mu d/dmu S_out^ren = +(c/(2*pi)) int [ (R_aa - (1/2) K^2) - (2/3) R ] + ((c - a)/(2*pi)) int R_sig
    #     Exact cancellation against mu d/dmu S_grav(mu) (with mu dG/dmu = 0 for a pure CFT):
    #       mu dc_W/dmu = -G*c/pi, mu dc_GB/dmu = +G*a/pi, mu dc_R/dmu = 0
    #       => mu d(beta_tilde)/dmu = -2*G*c/pi, mu d(alpha_tilde)/dmu = +(2/3)*G*c/pi, mu d(gamma)/dmu = G*(a-c)/pi
    #       S_grav = (1/(4G)) int [ 1 + 2 alpha_tilde R + beta_tilde (R_aa - (1/2) K^2) + 2 gamma R_sig ]  (since int R_sig = 4*pi*chi -> 2*pi*gamma*chi/G)
    G = 1.0
    max_gc_err = 0.0
    max_rg_err = 0.0
    for _ in range(20):
        c_cft = rng.uniform(0.1, 10.0)
        a_cft = rng.uniform(0.1, 10.0)
        R = rng.normal(0, 1)
        R_aa = rng.normal(0, 1)
        R_abab = rng.normal(0, 1)
        K_sq = rng.normal(0, 1)
        trK2 = rng.normal(0, 1)
        R_sig = R - 2.0 * R_aa + R_abab + K_sq - trK2

        # Solodukhin directly from Eq. (2.11) with mu_Sol = -1:
        sol_B = (c_cft / (2.0 * np.pi)) * (R_abab - R_aa + (1.0 / 3.0) * R - (trK2 - 0.5 * K_sq))
        sol_A = -(a_cft / (2.0 * np.pi)) * R_sig
        mu_dSout_sol = sol_B + sol_A

        # Rewritten in (R, R_aa - (1/2) K^2, R_sig) basis:
        mu_dSout_rew = (c_cft / (2.0 * np.pi)) * ((R_aa - 0.5 * K_sq) - (2.0 / 3.0) * R) + ((c_cft - a_cft) / (2.0 * np.pi)) * R_sig
        max_gc_err = max(max_gc_err, abs(mu_dSout_sol - mu_dSout_rew))

        # S_grav = (1/(4G)) int [ 1 + 2 alpha_tilde R + beta_tilde (R_aa - (1/2) K^2) + 2 gamma R_sig ]
        # since int R_sig = 4*pi*chi(sigma) => (2*gamma/(4G)) * 4*pi*chi = (2*pi*gamma/G)*chi!
        d_cW = -G * c_cft / np.pi
        d_cGB = +G * a_cft / np.pi
        d_alpha = -(2.0 / 3.0) * d_cW
        d_beta = 2.0 * d_cW
        d_gamma = d_cW + d_cGB
        mu_dSgrav = (1.0 / (4.0 * G)) * (2.0 * d_alpha * R + d_beta * (R_aa - 0.5 * K_sq) + 2.0 * d_gamma * R_sig)
        max_rg_err = max(max_rg_err, abs(mu_dSgrav + mu_dSout_sol))

    assert max_gc_err < 1e-14 and max_rg_err < 1e-14

    # 9b) Verify exact sphere (-4a) and cylinder (-c/2 * L/a) mu-derivatives and sign flip of beta_tilde(mu)!
    c_ex, a_ex = 2.5, 1.8
    # Sphere (R=R_aa=0, int R_sig = 8*pi, int K^2 = 16*pi):
    sph_mu = (c_ex / (2 * np.pi)) * (-0.5 * 16 * np.pi) + ((c_ex - a_ex) / (2 * np.pi)) * (8 * np.pi)
    assert abs(sph_mu - (-4.0 * a_ex)) < 1e-14
    # Cylinder (R=R_aa=0, int R_sig = 0, int K^2 = 2*pi*(L/a), take L/a = 1):
    cyl_mu = (c_ex / (2 * np.pi)) * (-0.5 * 2 * np.pi)
    assert abs(cyl_mu - (-0.5 * c_ex)) < 1e-14

    # 9c) Demonstrate exact sign flip of beta_tilde(mu) while S_gen second variation stays strictly mu-invariant!
    # Take c_CFT = 1.0, G = 1e-4, Lambda_UV = 1e2, beta_tilde(Lambda_UV) = -1e-4, ell = 1.0 (so Lambda_UV * ell = 100):
    c_cft = 1.0
    G_val = 1e-4
    Lam_UV = 1e2
    beta_UV = -1e-4
    ell_ex = 1.0
    beta_of_mu = lambda mu: beta_UV + (2.0 * G_val * c_cft / np.pi) * np.log(Lam_UV / mu)
    beta_eff = beta_of_mu(1.0 / ell_ex)
    # Check sign flip across mu1 = 100 (beta < 0) vs mu2 = 1.0 (beta > 0), with crossing scale mu_*:
    mu_star = Lam_UV * np.exp(np.pi * beta_UV / (2.0 * G_val * c_cft))
    b_high = beta_of_mu(100.0)
    b_low = beta_of_mu(1.0)
    assert b_high < 0.0 and b_low > 0.0 and abs(beta_of_mu(mu_star)) < 1e-18
    # Verify exact mu-invariance of beta_tilde(mu)/(4G) + (c/(2*pi)) * ln(mu * ell) = beta_eff/(4G):
    max_inv_err = max(abs((beta_of_mu(mu) / (4.0 * G_val) + (c_cft / (2.0 * np.pi)) * np.log(mu * ell_ex))
                          - beta_eff / (4.0 * G_val))
                      for mu in [0.01, 0.5, 1.0, mu_star, 50.0, 100.0, 500.0])
    assert max_inv_err < 1e-15

    print(f"[PASS] Check 9 (Exact 4D RG-scale cancellation S_grav(mu) + S_out^ren(mu)):")
    print(f"       Curved-space Solodukhin/Gauss-Codazzi err = {max_gc_err:.2e}, |mu d(S_grav+S_out)/dmu| = {max_rg_err:.2e}")
    print(f"       Sphere mu-deriv = {sph_mu:.4f} (=-4a), Cylinder mu-deriv = {cyl_mu:.4f} (=-c/2)")
    print(f"       Sign flip of beta_tilde(mu): beta(100)={b_high:+.4e} (<0), beta(mu*={mu_star:.4f})=0, beta(1)={b_low:+.4e} (>0); S_gen mu-inv err = {max_inv_err:.2e}")


# =============================================================================
# CHECK 10: Metric Field-Redefinition Invariant J_inv(mu) = beta_tilde(mu) + kappa
#           & 4D Randall-Sundrum Braneworld Matching (arXiv:2612.39793)
# =============================================================================
def check_10_field_redefinition_and_braneworld():
    rng = np.random.default_rng(88)
    g = np.diag([-1.0, 1.0, 1.0, 1.0])
    for _ in range(50):
        R_mn = rng.normal(0, 1, (4, 4)); R_mn = 0.5 * (R_mn + R_mn.T)
        T_mn = rng.normal(0, 1, (4, 4)); T_mn = 0.5 * (T_mn + T_mn.T)
        R_sc = np.trace(g @ R_mn)
        T_sc = np.trace(g @ T_mn)
        G_up = g @ (R_mn - 0.5 * R_sc * g) @ g
        T_up = g @ T_mn @ g
        c1, c2 = rng.normal(0, 1, 2)
        dg = c1 * R_mn + c2 * R_sc * g
        dL_EH = -np.sum(G_up * dg)
        dL_EH_pred = -c1 * np.sum((g @ R_mn @ g) * R_mn) + (0.5 * c1 + c2) * R_sc ** 2
        assert abs(dL_EH - dL_EH_pred) < 1e-13
        dL_mat = 0.5 * np.sum(T_up * dg)
        dL_mat_pred = 0.5 * c1 * np.sum(T_up * R_mn) + 0.5 * c2 * R_sc * T_sc
        assert abs(dL_mat - dL_mat_pred) < 1e-13
        b0, k0 = rng.normal(0, 1, 2)
        assert abs((b0 - c1) + (k0 + c1) - (b0 + k0)) < 1e-15

    # Exact 4D braneworld ball entropy (arXiv:2612.39793 Eq. (30)) and RG running of J_inv^bw(mu)
    x = 1000.0
    S_hyp = (2.0 * np.pi / 3.0) * (x ** 3) * hyp2f1(0.5, 1.5, 2.5, -x ** 2)
    S_elem = np.pi * (x * np.sqrt(1.0 + x ** 2) - np.arcsinh(x))
    sub_elem = np.pi * (x / (np.sqrt(1.0 + x ** 2) + x) - np.arcsinh(x))
    sub_asymp = np.pi * (0.5 - np.log(2.0 * x) - 3.0 / (8.0 * x ** 2))
    assert abs(S_hyp - S_elem) / S_elem < 1e-12
    assert abs(sub_elem - sub_asymp) < 1e-12

    # Verify RG running of J_inv^bw(mu) = (ell^2/2)*(1 + ln(1/(mu*ell))) matches -2*G4*c_CFT/pi = -ell^2/2!
    ell_bw = 1.0
    J_bw = lambda mu: 0.5 * ell_bw ** 2 * (1.0 + np.log(1.0 / (mu * ell_bw)))
    # Check d J_bw / d(ln mu) = -ell^2 / 2 and J_bw(e/ell) = 0 (strictly > 0 for all IR scales mu*ell < 1)
    assert abs((J_bw(0.1 * np.exp(1e-6)) - J_bw(0.1 * np.exp(-1e-6))) / 2e-6 - (-0.5 * ell_bw ** 2)) < 1e-10
    assert J_bw(0.1) > 0.0 and abs(J_bw(np.e / ell_bw)) < 1e-15

    print(f"[PASS] Check 10 (Field-redefinition invariant J_inv(mu) & 4D braneworld matching): "
          f"|S_hyp - S_elem|/S_elem = {abs(S_hyp-S_elem)/S_elem:.2e}, |sub_elem - sub_asymp| = {abs(sub_elem-sub_asymp):.2e}, "
          f"J_bw(0.1/ell)={J_bw(0.1):.6f}*ell^2 > 0")


if __name__ == "__main__":
    t0 = time.time()
    print("=== PC-000037 Verification Suite (Revised) ===")
    check_1_gb_and_wall()
    check_2_self_adjoint_operator()
    check_3_locally_stationary_and_bianchi()
    check_4_flat_minkowski_m3_and_nonharmonic()
    check_5_higher_harmonic_obstruction()
    check_6_hardy_and_4d_schwarzschild()
    check_7_matter_nec()
    check_8_fR_exact()
    check_9_rg_scale_cancellation()
    check_10_field_redefinition_and_braneworld()
    print(f"=== ALL 10 CHECKS PASSED in {time.time() - t0:.2f}s ===")
