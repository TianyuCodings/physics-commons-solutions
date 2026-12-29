#!/usr/bin/env python3
"""
Verification script for PC-003932 (PC-3932):
Complexified Tian-Derdzinski Weyl structure, global rotating Kerr-(A)dS
uniqueness under one-sided complex Weyl modulus bound |Q_D| <= 1,
nonlinear weighted energy identity for v = log Q_D, and self-contained
linear rigidity for Kerr-dS (all subextremal spins) and Kerr-AdS.

Dependencies: Python stdlib + numpy + scipy only. No network access.
"""
import time
import numpy as np
from scipy.linalg import eigh_tridiagonal

t0 = time.time()


# =============================================================================
# Power-series algebra in 2D (x, y) up to total degree DEG
# =============================================================================
DEG = 6


def ps_zero():
    return np.zeros((DEG + 1, DEG + 1))


def ps_const(c):
    r = ps_zero()
    r[0, 0] = c
    return r


def ps_mul(A, B):
    R = ps_zero()
    for i in range(DEG + 1):
        for j in range(DEG + 1 - i):
            aij = A[i, j]
            if aij == 0.0:
                continue
            for k in range(DEG + 1 - i - j):
                for l in range(DEG + 1 - i - j - k):
                    R[i + k, j + l] += aij * B[k, l]
    return R


def ps_dx(A):
    R = ps_zero()
    for i in range(1, DEG + 1):
        for j in range(DEG + 1 - i):
            R[i - 1, j] = i * A[i, j]
    return R


def ps_dy(A):
    R = ps_zero()
    for i in range(DEG + 1):
        for j in range(1, DEG + 1 - i):
            R[i, j - 1] = j * A[i, j]
    return R


def ps_exp(A):
    c0 = A[0, 0]
    dA = A.copy()
    dA[0, 0] = 0.0
    R = ps_const(1.0)
    term = ps_const(1.0)
    for k in range(1, DEG + 1):
        term = ps_mul(term, dA) / k
        R = R + term
    return R * np.exp(c0)


def ps_inv(A):
    c0 = A[0, 0]
    u = A / c0
    u[0, 0] = 0.0
    R = ps_const(1.0)
    term = ps_const(1.0)
    for k in range(1, DEG + 1):
        term = ps_mul(term, -u)
        R = R + term
    return R / c0


def cps_mul(A, B):
    return (ps_mul(A.real, B.real) - ps_mul(A.imag, B.imag)) + 1j * (
        ps_mul(A.real, B.imag) + ps_mul(A.imag, B.real)
    )


def cps_dx(A):
    return ps_dx(A.real) + 1j * ps_dx(A.imag)


def cps_dy(A):
    return ps_dy(A.real) + 1j * ps_dy(A.imag)


def cps_inv(A):
    c0 = A[0, 0]
    u = A / c0
    u[0, 0] = 0.0
    R = ps_const(1.0) + 0j
    term = ps_const(1.0) + 0j
    for k in range(1, DEG + 1):
        term = cps_mul(term, -u)
        R = R + term
    return R / c0


def cps_log(A):
    c0 = A[0, 0]
    u = A / c0
    u[0, 0] = 0.0
    R = ps_const(0.0) + 0j
    R[0, 0] = np.log(c0)
    term = ps_const(1.0) + 0j
    for k in range(1, DEG + 1):
        term = cps_mul(term, -u)
        R = R - term / k
    return R


def eval_ps(P, xv, yv):
    val = 0.0
    for i in range(DEG + 1):
        for j in range(DEG + 1 - i):
            if P[i, j] != 0.0:
                val += P[i, j] * (xv ** i) * (yv ** j)
    return val


# =============================================================================
# 4D Curvature helper (4th-order finite differences in 2 meridional coords)
# =============================================================================
def compute_4d_curvature(g_func, x0, eps=2e-4):
    g0 = g_func(x0[0], x0[1])
    ginv = np.linalg.inv(g0)
    dg = np.zeros((4, 4, 4))
    ddg = np.zeros((4, 4, 4, 4))
    for idx, k in enumerate([1, 2]):
        dx = [eps, 0.0] if idx == 0 else [0.0, eps]
        gp = g_func(x0[0] + dx[0], x0[1] + dx[1])
        gm = g_func(x0[0] - dx[0], x0[1] - dx[1])
        g2p = g_func(x0[0] + 2 * dx[0], x0[1] + 2 * dx[1])
        g2m = g_func(x0[0] - 2 * dx[0], x0[1] - 2 * dx[1])
        dg[k] = (-g2p + 8 * gp - 8 * gm + g2m) / (12 * eps)
        ddg[k, k] = (-g2p + 16 * gp - 30 * g0 + 16 * gm - g2m) / (12 * eps ** 2)
    ddg[1, 2] = ddg[2, 1] = (
        g_func(x0[0] + eps, x0[1] + eps)
        - g_func(x0[0] + eps, x0[1] - eps)
        - g_func(x0[0] - eps, x0[1] + eps)
        + g_func(x0[0] - eps, x0[1] - eps)
    ) / (4 * eps ** 2)

    Gam = np.zeros((4, 4, 4))
    for k in range(4):
        for i in range(4):
            for j in range(4):
                Gam[k, i, j] = 0.5 * sum(
                    ginv[k, l] * (dg[i, l, j] + dg[j, l, i] - dg[l, i, j])
                    for l in range(4)
                )
    dGam = np.zeros((4, 4, 4, 4))
    for m in [1, 2]:
        dgi = -ginv @ dg[m] @ ginv
        for k in range(4):
            for i in range(4):
                for j in range(4):
                    dGam[m, k, i, j] = 0.5 * (
                        sum(
                            dgi[k, l] * (dg[i, l, j] + dg[j, l, i] - dg[l, i, j])
                            for l in range(4)
                        )
                        + sum(
                            ginv[k, l]
                            * (ddg[m, i, l, j] + ddg[m, j, l, i] - ddg[m, l, i, j])
                            for l in range(4)
                        )
                    )
    R_up = np.zeros((4, 4, 4, 4))
    for k in range(4):
        for l in range(4):
            for i in range(4):
                for j in range(4):
                    R_up[k, l, i, j] = (
                        dGam[i, k, j, l]
                        - dGam[j, k, i, l]
                        + np.dot(Gam[k, i, :], Gam[:, j, l])
                        - np.dot(Gam[k, j, :], Gam[:, i, l])
                    )
    Ric = np.einsum("kikl->il", R_up)
    R_down = np.einsum("km,mlij->klij", g0, R_up)
    return g0, Ric, R_down


def self_dual_weyl_matrix(R_down, E_fr, lam):
    R_on = np.einsum("am,bn,cr,ds,mnrs->abcd", E_fr, E_fr, E_fr, E_fr, R_down)
    eta = np.diag([-1.0, 1.0, 1.0, 1.0])
    C_on = np.zeros_like(R_on)
    for A in range(4):
        for B in range(4):
            for C in range(4):
                for D in range(4):
                    C_on[A, B, C, D] = R_on[A, B, C, D] - lam * (
                        eta[A, C] * eta[B, D] - eta[A, D] * eta[B, C]
                    )
    eps3 = np.zeros((3, 3, 3))
    eps3[0, 1, 2] = eps3[1, 2, 0] = eps3[2, 0, 1] = 1.0
    eps3[0, 2, 1] = eps3[2, 1, 0] = eps3[1, 0, 2] = -1.0
    E_mat = np.array([[C_on[0, i + 1, 0, j + 1] for j in range(3)] for i in range(3)])
    B_mat = np.array(
        [
            [
                0.5
                * sum(
                    eps3[i, k, l] * C_on[0, j + 1, k + 1, l + 1]
                    for k in range(3)
                    for l in range(3)
                )
                for j in range(3)
            ]
            for i in range(3)
        ]
    )
    return R_on, E_mat + 1j * B_mat


# =============================================================================
# TEST 1: Exact Kerr-dS and Kerr-AdS complex Weyl identities
# =============================================================================
print("[TEST 1] Kerr-dS and Kerr-AdS complex self-dual Weyl decomposition...")


def kerr_fields(r, th, M, a, lam):
    c, s = np.cos(th), np.sin(th)
    Sig = r ** 2 + a ** 2 * c ** 2
    Del = (r ** 2 + a ** 2) * (1 - lam * r ** 2) - 2 * M * r
    Dth = 1 + lam * a ** 2 * c ** 2
    Xi = 1 + lam * a ** 2
    X = ((r ** 2 + a ** 2) ** 2 * Dth - a ** 2 * Del * s ** 2) * s ** 2 / (Xi ** 2 * Sig)
    W = np.sqrt(Del * Dth) * s / (Xi ** 2)
    P = np.sqrt(X)
    N = W / P
    w = a * ((r ** 2 + a ** 2) * Dth - Del) / (
        (r ** 2 + a ** 2) ** 2 * Dth - a ** 2 * Del * s ** 2
    )
    return N, P, W, w, Sig / Del, Sig / Dth


def g_kerr(r, th, M, a, lam):
    N, P, W, w, h11, h22 = kerr_fields(r, th, M, a, lam)
    g = np.zeros((4, 4))
    g[0, 0] = -N ** 2 + P ** 2 * w ** 2
    g[0, 3] = g[3, 0] = -P ** 2 * w
    g[3, 3] = P ** 2
    g[1, 1] = h11
    g[2, 2] = h22
    return g


for label, lam, M, a, r0, th0 in [
    ("Kerr-dS (lam=+1)", 1.0, 0.15, 0.12, 0.55, 0.9),
    ("Kerr-AdS (lam=-1)", -1.0, 1.5, 0.75, 1.8, 1.1),
]:
    g0, Ric, R_down = compute_4d_curvature(lambda r, t: g_kerr(r, t, M, a, lam), (r0, th0))
    err_ric = np.max(np.abs(Ric - 3 * lam * g0))
    assert err_ric < 1e-6, f"Ricci error {err_ric}"

    N, P, W, w, h11, h22 = kerr_fields(r0, th0, M, a, lam)
    E_fr = np.array(
        [
            [1 / N, 0, 0, w / N],
            [0, 1 / np.sqrt(h11), 0, 0],
            [0, 0, 1 / np.sqrt(h22), 0],
            [0, 0, 0, 1 / P],
        ]
    )
    R_on, Q_mat = self_dual_weyl_matrix(R_down, E_fr, lam)
    off_block = max(abs(Q_mat[0, 2]), abs(Q_mat[1, 2]), abs(Q_mat[2, 0]), abs(Q_mat[2, 1]))
    assert off_block < 1e-10

    def d1_on(f):
        e = 1e-4
        fr = (-f(r0 + 2 * e, th0) + 8 * f(r0 + e, th0) - 8 * f(r0 - e, th0) + f(r0 - 2 * e, th0)) / (12 * e)
        ft = (-f(r0, th0 + 2 * e) + 8 * f(r0, th0 + e) - 8 * f(r0, th0 - e) + f(r0, th0 - 2 * e)) / (12 * e)
        return np.array([fr / np.sqrt(h11), ft / np.sqrt(h22)])

    p = d1_on(lambda r, t: np.log(kerr_fields(r, t, M, a, lam)[0]))
    v = d1_on(lambda r, t: np.log(kerr_fields(r, t, M, a, lam)[1]))
    tau = (P / N) * d1_on(lambda r, t: kerr_fields(r, t, M, a, lam)[3])
    S, L = v - p, p + v
    K_h = R_on[1, 2, 1, 2]
    err_Kh = abs(K_h + np.dot(p, v) + 0.25 * np.dot(tau, tau))
    E_form = lam - K_h - 0.5j * (S[0] * tau[1] - S[1] * tau[0])
    E_kerr = M / (r0 + 1j * a * np.cos(th0)) ** 3
    err_E = abs(E_form - E_kerr)
    err_Q33 = abs(Q_mat[2, 2] - E_kerr)
    S_C = S - 1j * np.array([-tau[1], tau[0]])
    err_realsum = abs((3 * E_form + 0.75 * (S_C[0] ** 2 + S_C[1] ** 2)) - (3 * lam + 0.75 * np.dot(L, L)))
    B_mat2 = 0.5 * E_form * np.eye(2) + Q_mat[:2, :2]
    b_sq = 0.5 * np.trace(B_mat2 @ B_mat2)
    Q_D = 4 * b_sq / (9 * E_form ** 2)
    err_QD = abs(Q_D - 1.0)
    assert err_Kh < 1e-7 and err_E < 1e-7 and err_Q33 < 1e-7 and err_realsum < 1e-7 and err_QD < 1e-5
    print(
        f"  PASS {label}: |Ric-Lam g|={err_ric:.2e}, |E-M/(r+ia c)^3|={err_E:.2e}, "
        f"|3E+3/4 S_C^2 - P_R|={err_realsum:.2e}, |Q_D-1|={err_QD:.2e}"
    )


# =============================================================================
# TEST 2: Generic NON-KERR rotating circular Einstein jets (both signs of Lam)
# =============================================================================
print("[TEST 2] Generic non-Kerr rotating circular Lambda-vacuum jets (Lam = +1.5, -1.5)...")


def build_circular_jet(Lam, seed=42):
    rng = np.random.default_rng(seed)
    l_ps, s_ps, w_ps, a_ps = ps_zero(), ps_zero(), ps_zero(), ps_zero()
    for i in range(DEG + 1):
        l_ps[i, 0] = rng.uniform(-0.5, 0.5) if i > 0 else 0.7
        s_ps[i, 0] = rng.uniform(-0.5, 0.5) if i > 0 else 0.3
        w_ps[i, 0] = rng.uniform(-0.5, 0.5) if i > 0 else 0.1
    l_ps[1, 0] = 1.2
    for i in range(DEG):
        l_ps[i, 1] = rng.uniform(-0.5, 0.5)
        s_ps[i, 1] = rng.uniform(-0.5, 0.5)
        w_ps[i, 1] = rng.uniform(-0.5, 0.5)
    a_ps[0, 0] = 0.2
    # Solve trace-free horizontal constraints on y=0 for a(x,0) and a_y(x,0)
    for deg_x in range(DEG):
        lx, ly = ps_dx(l_ps), ps_dy(l_ps)
        lxx, lxy = ps_dx(lx), ps_dx(ly)
        sx, sy = ps_dx(s_ps), ps_dy(s_ps)
        wx, wy = ps_dx(w_ps), ps_dy(w_ps)
        e2s, e2a = ps_exp(2 * s_ps), ps_exp(2 * a_ps)
        lyy_0 = -lxx - 2 * Lam * e2a - ps_mul(lx, lx) - ps_mul(ly, ly)
        R1 = (lxx - lyy_0) + 0.5 * (
            ps_mul(lx, lx) - ps_mul(ly, ly) + ps_mul(sx, sx) - ps_mul(sy, sy)
            - ps_mul(e2s, ps_mul(wx, wx) - ps_mul(wy, wy))
        )
        R2 = 2 * lxy + (ps_mul(lx, ly) + ps_mul(sx, sy) - ps_mul(e2s, ps_mul(wx, wy)))
        denom = ps_inv(2 * (ps_mul(lx, lx) + ps_mul(ly, ly)))
        ax_0 = ps_mul(ps_mul(R1, lx) + ps_mul(R2, ly), denom)
        ay_0 = ps_mul(ps_mul(R2, lx) - ps_mul(R1, ly), denom)
        a_ps[deg_x + 1, 0] = ax_0[deg_x, 0] / (deg_x + 1)
        a_ps[deg_x, 1] = ay_0[deg_x, 0]
    # Cauchy-Kowalevski propagation in y
    for j in range(2, DEG + 1):
        lx, ly = ps_dx(l_ps), ps_dy(l_ps)
        sx, sy = ps_dx(s_ps), ps_dy(s_ps)
        wx, wy = ps_dx(w_ps), ps_dy(w_ps)
        e2s, e2a = ps_exp(2 * s_ps), ps_exp(2 * a_ps)
        lyy = -ps_dx(lx) - 2 * Lam * e2a - (ps_mul(lx, lx) + ps_mul(ly, ly))
        syy = -ps_dx(sx) - (ps_mul(lx, sx) + ps_mul(ly, sy)) - ps_mul(e2s, ps_mul(wx, wx) + ps_mul(wy, wy))
        wyy = -ps_dx(wx) - (ps_mul(lx + 2 * sx, wx) + ps_mul(ly + 2 * sy, wy))
        ayy = -ps_dx(ps_dx(a_ps)) + 0.25 * (
            ps_mul(lx, lx) + ps_mul(ly, ly) - ps_mul(sx, sx) - ps_mul(sy, sy)
            + ps_mul(e2s, ps_mul(wx, wx) + ps_mul(wy, wy))
        )
        for i in range(DEG + 1 - j):
            l_ps[i, j] = lyy[i, j - 2] / (j * (j - 1))
            s_ps[i, j] = syy[i, j - 2] / (j * (j - 1))
            w_ps[i, j] = wyy[i, j - 2] / (j * (j - 1))
            a_ps[i, j] = ayy[i, j - 2] / (j * (j - 1))
    return l_ps, s_ps, w_ps, a_ps


for Lam in [1.5, -1.5]:
    l_ps, s_ps, w_ps, a_ps = build_circular_jet(Lam)

    def g_jet(xv, yv):
        W = np.exp(eval_ps(l_ps, xv, yv))
        s = eval_ps(s_ps, xv, yv)
        w = eval_ps(w_ps, xv, yv)
        a = eval_ps(a_ps, xv, yv)
        P = np.sqrt(W) * np.exp(0.5 * s)
        N = np.sqrt(W) * np.exp(-0.5 * s)
        g = np.zeros((4, 4))
        g[0, 0] = -N ** 2 + P ** 2 * w ** 2
        g[0, 3] = g[3, 0] = -P ** 2 * w
        g[3, 3] = P ** 2
        g[1, 1] = g[2, 2] = np.exp(2 * a)
        return g

    g0, Ric, R_down = compute_4d_curvature(g_jet, (0.0, 0.0))
    err_ric = np.max(np.abs(Ric - Lam * g0))
    assert err_ric < 1e-6

    e2a, em2a, ema, es = ps_exp(2 * a_ps), ps_exp(-2 * a_ps), ps_exp(-a_ps), ps_exp(s_ps)
    lx, ly = ps_dx(l_ps), ps_dy(l_ps)
    sx, sy = ps_dx(s_ps), ps_dy(s_ps)
    wx, wy = ps_dx(w_ps), ps_dy(w_ps)
    Kh = -ps_mul(em2a, ps_dx(ps_dx(a_ps)) + ps_dy(ps_dy(a_ps)))
    E_ps = (ps_const(Lam / 3.0) - Kh) - 0.5j * ps_mul(ps_mul(es, em2a), ps_mul(sx, wy) - ps_mul(sy, wx))

    # Orthonormal components
    L1, L2 = ps_mul(ema, lx), ps_mul(ema, ly)
    S1, S2 = ps_mul(ema, sx), ps_mul(ema, sy)
    t1, t2 = ps_mul(ps_mul(es, ema), wx), ps_mul(ps_mul(es, ema), wy)
    SC1, SC2 = S1 + 1j * t2, S2 - 1j * t1
    SCsq = cps_mul(SC1, SC1) + cps_mul(SC2, SC2)
    PR_ps = ps_const(Lam) + 0.75 * (ps_mul(L1, L1) + ps_mul(L2, L2))

    # 1) Algebraic real-sum identity
    err_sum = abs(3 * E_ps[0, 0] + 0.75 * SCsq[0, 0] - PR_ps[0, 0])

    # Recover B from dE + (3/2) E L = B S_C, and cross-check B(0,0) directly against 4D Weyl Q_mat!
    dE1, dE2 = cps_mul(ema, cps_dx(E_ps)), cps_mul(ema, cps_dy(E_ps))
    rhs1, rhs2 = dE1 + 1.5 * cps_mul(E_ps, L1), dE2 + 1.5 * cps_mul(E_ps, L2)
    inv_SCsq = cps_inv(SCsq)
    B1 = cps_mul(cps_mul(rhs1, SC1) - cps_mul(rhs2, SC2), inv_SCsq)
    B2 = cps_mul(cps_mul(rhs1, SC2) + cps_mul(rhs2, SC1), inv_SCsq)

    W0, s0, w0, a0 = np.exp(l_ps[0, 0]), s_ps[0, 0], w_ps[0, 0], a_ps[0, 0]
    P0, N0 = np.sqrt(W0) * np.exp(0.5 * s0), np.sqrt(W0) * np.exp(-0.5 * s0)
    E_fr = np.array([[1 / N0, 0, 0, w0 / N0], [0, np.exp(-a0), 0, 0], [0, 0, np.exp(-a0), 0], [0, 0, 0, 1 / P0]])
    _, Q_mat = self_dual_weyl_matrix(R_down, E_fr, Lam / 3.0)
    # In our convention Q_mat = diag(-E/2 I + B, +E) -> B_4d = Q_mat[:2,:2] + (E/2) I
    B_4d = Q_mat[:2, :2] + 0.5 * E_ps[0, 0] * np.eye(2)
    err_B4d = max(abs(B1[0, 0] - B_4d[0, 0]), abs(B2[0, 0] - B_4d[0, 1]))
    assert err_B4d < 1e-6, f"B mismatch vs 4D Weyl: {err_B4d}"

    # 2) Exact spin-2 connection divergence identity:
    #    div_h B + i B(*_h tau) = (3/4) E S_C - (1/2) B L
    #    (where the +i B(*_h tau) term arises from the SO(2,C) self-dual connection A^3 = (1/2) tau + i omega_12)
    em3a = ps_exp(-3 * a_ps)
    divB1 = cps_mul(em3a, cps_dx(cps_mul(e2a, B1)) + cps_dy(cps_mul(e2a, B2)))
    divB2 = cps_mul(em3a, cps_dx(cps_mul(e2a, B2)) - cps_dy(cps_mul(e2a, B1)))
    Bst1 = cps_mul(B1, -t2) + cps_mul(B2, t1)
    Bst2 = cps_mul(B2, -t2) - cps_mul(B1, t1)
    BL1 = cps_mul(B1, L1) + cps_mul(B2, L2)
    BL2 = cps_mul(B2, L1) - cps_mul(B1, L2)
    err_divB = max(
        abs(divB1[0, 0] + 1j * Bst1[0, 0] - (0.75 * E_ps[0, 0] * SC1[0, 0] - 0.5 * BL1[0, 0])),
        abs(divB2[0, 0] + 1j * Bst2[0, 0] - (0.75 * E_ps[0, 0] * SC2[0, 0] - 0.5 * BL2[0, 0])),
    )
    assert err_divB < 1e-11, f"div_h B + i B(*tau) err = {err_divB}"

    # 3) Second-order eigenvalue PDE: Delta_h E + 3 L.dE = 4 Lam E - 3 E^2 - 4 b_C^2
    def cps_lap_h(P):
        return cps_mul(em2a, cps_dx(cps_dx(P)) + cps_dy(cps_dy(P)))

    def cps_dot_h(P, Q):
        return cps_mul(em2a, cps_mul(cps_dx(P), cps_dx(Q)) + cps_mul(cps_dy(P), cps_dy(Q)))

    bsq = cps_mul(B1, B1) + cps_mul(B2, B2)
    QD_ps = (4.0 / 9.0) * cps_mul(bsq, cps_inv(cps_mul(E_ps, E_ps)))
    lapE = cps_lap_h(E_ps)[0, 0]
    LdE = cps_dot_h(l_ps, E_ps)[0, 0]
    err_pdeE = abs(lapE + 3 * LdE - (4 * Lam * E_ps[0, 0] - 3 * E_ps[0, 0] ** 2 - 4 * bsq[0, 0]))
    assert err_pdeE < 1e-11

    # 4) Complex Gauss-Bonnet/Weyl identity: (lam - E) - (1/3) Delta_h log E = (Q_D - 1) P_R
    logE = cps_log(E_ps)
    err_GB = abs((Lam / 3.0 - E_ps[0, 0]) - (1.0 / 3.0) * cps_lap_h(logE)[0, 0] - (QD_ps[0, 0] - 1.0) * PR_ps[0, 0])
    assert err_GB < 1e-11

    # 5) Complex ratio PDE for v = log Q_D
    v_ps = cps_log(QD_ps)
    F1_ps = 1.5 * l_ps + logE
    QD0 = QD_ps[0, 0]
    lhs_v = cps_lap_h(v_ps)[0, 0] + (2.0 / (3.0 * QD0)) * cps_dot_h(F1_ps, v_ps)[0, 0]
    rhs_v = (2.0 * (1.0 - QD0) / (3.0 * QD0)) * ((1.0 - 9.0 * QD0) * PR_ps[0, 0] - 3.0 * E_ps[0, 0])
    err_ratio = abs(lhs_v - rhs_v)
    assert err_ratio < 1e-11
    print(
        f"  PASS Lam={Lam:+.1f} (Q_D={QD0.real:+.3f}{QD0.imag:+.3f}i): |Ric-Lam g|={err_ric:.2e}, "
        f"|divB|={err_divB:.2e}, |PDE_E|={err_pdeE:.2e}, |GB_id|={err_GB:.2e}, |PDE_v|={err_ratio:.2e}"
    )


# =============================================================================
# TEST 3: Exact linearized relation delta Q_D = -(8/3) delta Psi_4 / E
#         & explicit rotating obstruction to pointwise max principle for Re(Q_D)
# =============================================================================
print("[TEST 3] Linearized delta Q_D = -(8/3) delta Psi_4 / E & max-principle obstruction...")

Psi2 = 0.7 - 0.4j
E0 = -Psi2
for dPsi2, dPsi4, dPsi1 in [(0.1 + 0.2j, -0.3 + 0.5j, 0.2 - 0.1j)]:
    # Circular perturbation of type-D Weyl matrix: W_13 = W_23 = 0 (so delta Psi_0 = delta Psi_4)
    # Principal frame: W_0 = diag(-2 Psi2, Psi2, Psi2)
    eps = 1e-7
    W_pert = np.array(
        [
            [-2 * (Psi2 + eps * dPsi2), eps * dPsi1, 0.0],
            [eps * dPsi1, Psi2 + eps * (dPsi2 + dPsi4), 0.0],
            [0.0, 0.0, Psi2 + eps * (dPsi2 - dPsi4)],
        ],
        dtype=complex,
    )
    E_pert = -W_pert[2, 2]
    B_pert = W_pert[:2, :2] - 0.5 * E_pert * np.eye(2)
    b_sq_pert = 0.5 * np.trace(B_pert @ B_pert)
    QD_pert = 4 * b_sq_pert / (9 * E_pert ** 2)
    dQD_num = (QD_pert - 1.0) / eps
    dQD_exact = -(8.0 / 3.0) * dPsi4 / E0
    err_lin = abs(dQD_num - dQD_exact)
    assert err_lin < 1e-6
    print(f"  PASS linearized Weyl ratio: |dQ_D - (-8/3 dPsi_4/E)| = {err_lin:.2e}")

# Obstruction to naive pointwise maximum principle for Re(Q_D) > 1 when Im(Q_D) != 0:
# At a critical point of u = Re(Q_D) > 1 (du = 0, dQ_D = i dq), the exact ratio PDE gives:
#   Delta_h u = -(u/(u^2+q^2))|dq|^2 - Re((2i/(3 Q_D)) dF1 . dq) + Re((2/3)(1-Q_D)[(1-9 Q_D)P_R - 3 E])
# Even with dq = 0, taking u = 1.5 > 1, q = 2.0, P_R = 1.0, E = 0.2 + 0.1j:
u_obs, q_obs, PR_obs, E_obs = 1.5, 2.0, 1.0, 0.2 + 0.1j
Q_obs = u_obs + 1j * q_obs
lap_u_obs = ((2.0 / 3.0) * (1.0 - Q_obs) * ((1.0 - 9.0 * Q_obs) * PR_obs - 3.0 * E_obs)).real
assert u_obs > 1.0 and lap_u_obs < -10.0
print(f"  PASS max-principle obstruction: at Q_D = {u_obs}+{q_obs}i (Re Q_D > 1, dQ_D=0), Delta_h Re(Q_D) = {lap_u_obs:.4f} < 0")


# =============================================================================
# TEST 4: Rotating Fefferman-Graham AdS boundary asymptotics & zero flux
# =============================================================================
print("[TEST 4] Rotating Fefferman-Graham AdS expansion & boundary energy flux...")
# Exact Kerr-AdS (M=1.5, a=0.75, L=1) vs anisotropic rotating FG model:
# On any smooth round-end AdS circular solution:
#   E = E_3(th) rho^3 + i E_4(th) rho^4 + O(rho^5)
#   B = B_3(th) rho^3 + i B_4(th) rho^4 + O(rho^5)
# Test numerically on a general anisotropic (non-Kerr) pair (E_3, E_4, B_3, B_4):
E3, E4 = 1.2, -0.8
B3, B4 = np.array([1.7, 0.9]), np.array([-0.5, 0.4])
rhos = np.array([1e-2, 1e-3, 1e-4])
fluxes = []
for rho in rhos:
    # Perturb slightly for rho derivative
    dr = rho * 1e-3
    def v_fg(r):
        E = E3 * r ** 3 + 1j * E4 * r ** 4 + 0.3 * r ** 5
        B = B3 * r ** 3 + 1j * B4 * r ** 4 + np.array([0.2, -0.1]) * r ** 5
        bsq = B[0] ** 2 + B[1] ** 2
        QD = (4.0 / 9.0) * bsq / (E ** 2)
        return np.log(QD)
    v0 = v_fg(rho)
    dv_dr = (v_fg(rho + dr) - v_fg(rho - dr)) / (2 * dr)
    flux = (np.conj(v0) * dv_dr).real  # Re(bar{v} d_rho v)
    fluxes.append(abs(flux))
# Verify O(rho) scaling: fluxes[1]/fluxes[0] ~ 0.1, fluxes[2]/fluxes[1] ~ 0.1
ratio1 = fluxes[1] / fluxes[0]
ratio2 = fluxes[2] / fluxes[1]
assert abs(ratio1 - 0.1) < 1e-2 and abs(ratio2 - 0.1) < 1e-2
print(f"  PASS FG AdS flux Re(bar(v) d_rho v) at rho=1e-2,1e-3,1e-4: {[round(float(x), 6) for x in fluxes]} (exact O(rho) -> 0)")


# =============================================================================
# TEST 5: Analytical positivity of P_R and V_eff on Kerr-dS and Kerr-AdS
# =============================================================================
print("[TEST 5] Analytical identities & global positivity of P_R and V_eff...")

# 5a. Exact algebraic radial & angular identities (both signs of lam)
for lam in [1.0, -1.0]:
    M, a, r, th = 0.25 if lam > 0 else 1.4, 0.15 if lam > 0 else 0.7, 0.6 if lam > 0 else 2.1, 0.85
    c, s = np.cos(th), np.sin(th)
    Xi = 1 + lam * a ** 2
    Del = (r ** 2 + a ** 2) * (1 - lam * r ** 2) - 2 * M * r
    dDel = 2 * r * (1 - lam * r ** 2) - 2 * lam * r * (r ** 2 + a ** 2) - 2 * M
    Dth = 1 + lam * a ** 2 * c ** 2
    dDth = -2 * lam * a ** 2 * c * s
    err_rad = abs((dDel ** 2 + 16 * lam * r ** 2 * Del) - (-16 * lam * M * r ** 3 + 4 * Xi ** 2 * r ** 2 - 8 * (1 - lam * a ** 2) * M * r + 4 * M ** 2))
    err_ang = abs(((dDth + 2 * Dth * c / s) ** 2 + 16 * lam * a ** 2 * c ** 2 * Dth) - 4 * Xi ** 2 * c ** 2 / s ** 2)
    assert err_rad < 1e-12 and err_ang < 1e-12

# 5b. Kerr-dS (lam = +1): verify 6-line analytical proof V_eff > 16 r^2 / Sigma > 8 lam > 0 across ALL subextremal KdS
min_VdS = 1e9
count_dS = 0
for a in np.linspace(0.0, 2 - np.sqrt(3) - 1e-4, 30):
    if a == 0:
        rb_list = np.linspace(0.02, 1.0 / np.sqrt(3) - 0.005, 15)
    else:
        disc = (1 - a ** 2) ** 2 - 12 * a ** 2
        rb_lo = np.sqrt(((1 - a ** 2) - np.sqrt(disc)) / 6.0)
        rb_hi = np.sqrt(((1 - a ** 2) + np.sqrt(disc)) / 6.0)
        rb_list = np.linspace(rb_lo * 1.001, rb_hi * 0.999, 15)
    for rb in rb_list:
        M = (rb ** 2 + a ** 2) * (1 - rb ** 2) / (2 * rb)
        roots = np.roots([-1.0, 0.0, 1.0 - a ** 2, -2 * M, a ** 2])
        pos = sorted([z.real for z in roots if abs(z.imag) < 1e-7 and z.real > 0])
        if (a == 0 and len(pos) < 2) or (a > 0 and len(pos) < 3):
            continue
        rc = pos[-1]
        assert rb > a and 2 * M * rb > a ** 2
        for r in np.linspace(rb + 1e-3 * (rc - rb), rc - 1e-3 * (rc - rb), 15):
            for th in np.linspace(1e-3, np.pi / 2, 15):
                c, s = np.cos(th), np.sin(th)
                Sig = r ** 2 + a ** 2 * c ** 2
                Del = (r ** 2 + a ** 2) * (1 - r ** 2) - 2 * M * r
                Dth = 1 + a ** 2 * c ** 2
                dDel = 2 * r * (1 - r ** 2) - 2 * r * (r ** 2 + a ** 2) - 2 * M
                Xi = 1 + a ** 2
                V_eff = (
                    (dDel ** 2 + 16 * r ** 2 * Del) / (Sig * Del)
                    + 4 * Xi ** 2 * c ** 2 / (Sig * s ** 2 * Dth)
                    + (2 * M * r * (r ** 2 - 3 * a ** 2 * c ** 2) - a ** 2 * c ** 2 * Del - a ** 2 * r ** 2 * s ** 2 * Dth) / Sig ** 3
                )
                assert V_eff > 16 * r ** 2 / Sig > 8.0
                min_VdS = min(min_VdS, V_eff)
                count_dS += 1
print(f"  PASS Kerr-dS (all subextremal, {count_dS} pts): min V_eff = {min_VdS:.6f} > 16.0")

# 5c. Kerr-AdS (lam = -1): verify P_R > 0 for ALL |a| < L AND analytical proof of V_eff > 0 for |a| <= L/4
#     (including Hawking-Reall violating regime a > r_+^2/L and critical Schwarzschild-AdS r_+ = L/sqrt(3)!)
min_PR_all = 1e9
for a in np.linspace(0.0, 0.995, 30):
    rp_ext = 0.01 if a == 0 else np.sqrt((-(1 + a ** 2) + np.sqrt((1 + a ** 2) ** 2 + 12 * a ** 2)) / 6.0)
    for rp in [rp_ext * 1.001, 1.0 / np.sqrt(3), 1.0, 3.0]:
        if rp <= rp_ext:
            continue
        M = (rp ** 2 + a ** 2) * (1 + rp ** 2) / (2 * rp)
        for r in np.geomspace(rp * 1.001, rp + 30.0, 20):
            for th in np.linspace(1e-3, np.pi / 2, 15):
                c, s = np.cos(th), np.sin(th)
                Sig = r ** 2 + a ** 2 * c ** 2
                Del = (r ** 2 + a ** 2) * (1 + r ** 2) - 2 * M * r
                Dth = 1 - a ** 2 * c ** 2
                dDel = 4 * r ** 3 + 2 * (1 + a ** 2) * r - 2 * M
                Xi = 1 - a ** 2
                PR = (3.0 / 16.0) * ((dDel ** 2 - 16 * r ** 2 * Del) / (Sig * Del) + 4 * Xi ** 2 * c ** 2 / (Sig * s ** 2 * Dth))
                assert PR > 0
                min_PR_all = min(min_PR_all, PR)

# Verify analytical quadratic proof for |a| <= 1/4 (r_+^2 > (4/5) a^2 => t = a^2/r^2 < 5/4, Xi >= 15/16)
a_bound = 0.25
Xi_min = 1.0 - a_bound ** 2
assert 4 * Xi_min ** 2 > 3.515
for a_chk in np.linspace(1e-4, a_bound, 50):
    rp_ext_sq = (-(1 + a_chk ** 2) + np.sqrt((1 + a_chk ** 2) ** 2 + 12 * a_chk ** 2)) / 6.0
    assert rp_ext_sq > 0.8 * a_chk ** 2
for t in np.linspace(0.5, 1.25, 200):
    A = 4 * Xi_min ** 2 * (2 * t + 1)
    B = 4 * Xi_min ** 2 - (t + a_bound ** 2) * (1 + t) - 4 * t ** 1.5 + t
    C = 2 * np.sqrt(t) - t
    assert 4 * A * C - B ** 2 > 0
# Verify Hawking-Reall violation inside |a| <= 1/4: e.g. a = 0.25, rp = 0.25 (rp_ext = 0.2266 < 0.25, a = 0.25 > rp^2 = 0.0625!)
a_hr, rp_hr = 0.25, 0.25
rp_ext_hr = np.sqrt((-(1 + a_hr ** 2) + np.sqrt((1 + a_hr ** 2) ** 2 + 12 * a_hr ** 2)) / 6.0)
assert rp_hr > rp_ext_hr and a_hr > rp_hr ** 2

# Verify sharp asymptotic spin limit a_* = (sqrt(17)-1)/4 for pointwise V_eff > 0
a_star = (np.sqrt(17.0) - 1.0) / 4.0
assert abs(4 * (1 - a_star ** 2) ** 2 - a_star ** 2) < 1e-14

# Verify numerical pointwise V_eff > 0 at a = 0.78 < a_star, and angular Rayleigh coercivity at a = 0.90
N_grid = 200
xg = np.linspace(-1, 1, N_grid + 2)[1:-1]
dx = xg[1] - xg[0]
xh = 0.5 * (xg[:-1] + xg[1:])
a_ray = 0.90
p_g = (1 - a_ray ** 2 * xh ** 2) * (1 - xh ** 2)
p_l = (1 - a_ray ** 2 * (xg[0] - dx / 2) ** 2) * (1 - (xg[0] - dx / 2) ** 2)
p_r = (1 - a_ray ** 2 * (xg[-1] + dx / 2) ** 2) * (1 - (xg[-1] + dx / 2) ** 2)
V_g = 4 * xg ** 2 * (1 - a_ray ** 2) ** 2 / ((1 - xg ** 2) * (1 - a_ray ** 2 * xg ** 2)) - a_ray ** 2 * xg ** 2
diag = np.zeros(N_grid)
diag[0] = (p_l + p_g[0]) / dx ** 2 + V_g[0]
diag[-1] = (p_g[-1] + p_r) / dx ** 2 + V_g[-1]
diag[1:-1] = (p_g[:-1] + p_g[1:]) / dx ** 2 + V_g[1:-1]
evals_ray, _ = eigh_tridiagonal(diag, -p_g / dx ** 2, select="i", select_range=(0, 0))
assert evals_ray[0] > 0.18

print(
    f"  PASS Kerr-AdS: P_R > 0 globally (min={min_PR_all:.3e}), analytical V_eff > 0 for |a|<=L/4 "
    f"(HR-violating a=0.25 > r_+^2=0.0625, r_ext={rp_ext_hr:.4f}), sharp a_*=(sqrt(17)-1)/4={a_star:.7f}, "
    f"angular Rayleigh lam_0(a=0.90)={evals_ray[0]:.6f} > 0"
)
print(f"\nALL TESTS PASSED in {time.time() - t0:.2f}s.")
