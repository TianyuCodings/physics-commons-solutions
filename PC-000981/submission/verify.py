#!/usr/bin/env python3
"""
Verification suite for PC-000981 (Revision 1):
  Exact nonlinear O(M_0^2) accretion law for a tiny black hole hit by an
  arbitrarily strong dispersive exterior scalar wave in 4D spherical
  Einstein-massless-scalar gravity (Theorem 1), late-outgoing-cone gluing onto
  dynamical Choptuik core black holes (repaired Corollary 2), and illustrative
  fixed-delay two-pulse numerical evolutions.

Uses Python 3 stdlib, numpy, and scipy ONLY (no network).

Suites:
  1. Exact 4D Einstein-scalar PDE identities (I1)-(I5) & Corollary 2
     generalizations:
       (I1) 4D Ricci tensor R_ab - 2 d_a phi d_b phi = 0 & Box_g phi = 0 (<1e-14)
       (I2) Exact 3-line Kodama energy identity for arbitrary (g, y, psi) (<1e-11)
       (I3)-(I5) Exact w_v, exact (g y)_v O(1/r)-cancellation, exact Psi-transport,
                 and exact zero-derivative outgoing Bondi n^out identity (2nd-order
                 ~4x grid/timestep convergence on evolved nonlinear BH solution).
       (Cor. 2) Generalized (I3b) & (I5) on a finite moving outgoing null cone
                 r = r_init(v) with nonzero c_tilde(v), c_tilde'(v), and
                 d_v ln g(v, r_init(v)), plus lower outgoing-cone mass-growth
                 and Delta = r - 2m identities (~4x 2nd-order convergence).
  2. Purely analytical constants for Lemma 2.1 (regular-center small-data
     dispersal), Theorem 1 Part II (rescaled Morawetz + middle/far contraction
     at R~ = 2000), and repaired Corollary 2 (x^{-5/8} far-tail damping D_c > 0
     and dominated-convergence contraction factor 1 - (8/13) D_c < 1).
  3. Theorem 1 exact nonlinear scattering law M_f = M_0 + 4 I_ext M_0^2 + o(M_0^2)
     on exact Schwarzschild vacuum seeds across 4 regimes / 3 smooth pulse
     families (linear sin^6; strongly nonlinear sin^6, osc, bump with 4.2x-10.6x
     nonlinear enhancement and r|h_r| in [12.4, 17.4] = 69x-96x #8444's 0.18
     bound) + 3-level grid/timestep convergence & global ADM energy conservation.
  4. Theorem 1(b) exact near-horizon matched asymptotics:
       (phi(v, r_AH) - phi_0(v, 0)) / (M_0 a_dot) ~ 2 ln(1/M_0) + O(1),
       Psi(v, r_AH) / (-4 M_0 a_dot) -> 1.
  5. Corollary 2 domain check & fixed-delay two-pulse numerical evidence:
       5A. Direct numerical contrast on a supercritical core black hole between
           the full slice v = v_1 (where outgoing core radiation keeps total
           energy O(1) for all v_1) and the compact inner segment [r_AH(v_1), r_*]
           of Sigma_{u_T, v_1} (where residual core energy and |Psi| decay
           rapidly as v_1 increases).
       5B. Illustrative fixed-delay two-pulse Choptuik numerical evolutions
           (numerical evidence only, reporting finite-time apparent-horizon mass
           M_AH(v = 4) on r <= 3.2, not final Bondi mass).
"""
import time
import numpy as np
from scipy.linalg import solve_banded
from scipy.interpolate import CubicSpline


# =============================================================================
# Core exact 4D spherical Einstein-scalar (v, r) utilities (4*pi*G = 1)
# =============================================================================

def pulse_profile(v, v1, v2, amp, kind="sin6"):
    s = (v - v1) / (v2 - v1)
    if s <= 0.0 or s >= 1.0:
        return 0.0
    if kind == "sin6":
        return float(amp * (np.sin(np.pi * s) ** 6))
    if kind == "osc":
        return float(amp * (np.sin(np.pi * s) ** 6) * np.cos(2.0 * np.pi * s))
    if kind == "bump":
        return float(amp * np.exp(-1.0 / (s * (1.0 - s)) + 4.0))
    raise ValueError(f"Unknown pulse kind: {kind}")


def make_grid(r_min, r_split, r_max, N_in, N_out):
    if r_min > 0.0:
        r1 = r_min * np.exp(np.linspace(0.0, np.log(r_split / r_min), N_in + 1))
        r2 = np.linspace(r_split, r_max, N_out + 1)[1:]
        return np.concatenate([r1, r2])
    r1 = np.linspace(0.0, r_split, N_in + 1)
    r2 = np.linspace(r_split, r_max, N_out + 1)[1:]
    return np.concatenate([r1, r2])


def make_reg_graded_grid(r_max=3.2, N_tot=850, alpha=0.03):
    xi = np.linspace(0.0, 1.0, N_tot + 1)
    r = r_max * (alpha * xi + (1.0 - alpha) * (xi ** 3))
    r[0] = 0.0
    return r


def compute_wr_coeffs(r):
    hL = r[1:-1] - r[:-2]
    hR = r[2:] - r[1:-1]
    cm = -hR / (hL * (hL + hR))
    c0 = (hR - hL) / (hL * hR)
    cp = hL / (hR * (hL + hR))
    h0, h1 = r[1] - r[0], r[2] - r[1]
    b0 = (
        -(2.0 * h0 + h1) / (h0 * (h0 + h1)),
        (h0 + h1) / (h0 * h1),
        -h0 / (h1 * (h0 + h1)),
    )
    hn1, hn0 = r[-2] - r[-3], r[-1] - r[-2]
    bN = (
        hn0 / (hn1 * (hn1 + hn0)),
        -(hn1 + hn0) / (hn1 * hn0),
        (2.0 * hn0 + hn1) / (hn0 * (hn1 + hn0)),
    )
    return cm, c0, cp, b0, bN


def apply_wr(w, cm, c0, cp, b0, bN):
    wr = np.empty_like(w)
    wr[1:-1] = cm * w[:-2] + c0 * w[1:-1] + cp * w[2:]
    wr[0] = b0[0] * w[0] + b0[1] * w[1] + b0[2] * w[2]
    wr[-1] = bN[0] * w[-3] + bN[1] * w[-2] + bN[2] * w[-1]
    return wr


def rev_trapz(f, r):
    dr = np.diff(r)
    seg = 0.5 * (f[:-1] + f[1:]) * dr
    out = np.zeros_like(f)
    out[:-1] = np.cumsum(seg[::-1])[::-1]
    return out


def fwd_trapz(f, r):
    dr = np.diff(r)
    seg = 0.5 * (f[:-1] + f[1:]) * dr
    return np.concatenate([[0.0], np.cumsum(seg)])


def geom_from_w(w, two_m_inner, r, wc, is_reg):
    wr = apply_wr(w, *wc)
    if is_reg:
        phi = np.empty_like(w)
        phi[0] = wr[0]
        phi[1:] = w[1:] / r[1:]
        Psi = wr - phi
        Psi[0] = 0.0
        ig = np.zeros_like(r)
        ig[1:] = (Psi[1:] ** 2) / r[1:]
        g = np.exp(-rev_trapz(ig, r))
        g2m = fwd_trapz(g * (Psi ** 2), r)
        two_m = g2m / g
        y = np.ones_like(r)
        y[1:] = 1.0 - two_m[1:] / r[1:]
    else:
        phi = w / r
        Psi = wr - phi
        g = np.exp(-rev_trapz((Psi ** 2) / r, r))
        g2m = g[0] * two_m_inner + fwd_trapz(g * (Psi ** 2), r)
        two_m = g2m / g
        y = 1.0 - two_m / r
    return phi, Psi, g, two_m, y


def find_M_AH_cubic(r, two_m):
    f = r - two_m
    idx = np.where(f >= 0.0)[0]
    if len(idx) == 0 or idx[0] == 0:
        return 0.5 * float(two_m[0]), float(r[0])
    k = int(idx[0])
    i0 = max(0, min(k - 2, len(r) - 4))
    cs = CubicSpline(r[i0:i0 + 4], f[i0:i0 + 4])
    x = float(r[k - 1] - f[k - 1] * (r[k] - r[k - 1]) / (f[k] - f[k - 1]))
    for _ in range(6):
        fx = float(cs(x))
        dfx = float(cs(x, 1))
        if abs(dfx) < 1e-30:
            break
        xn = x - fx / dfx
        if abs(xn - x) < 1e-15 * max(1.0, abs(x)):
            x = xn
            break
        x = xn
    return 0.5 * x, x


def build_L_and_step(w, tm0_in, r, wc, is_reg, c1, dv):
    N = len(r)
    M = N - 1
    dr_arr = np.diff(r)
    cm, c0_d, cp, b0, bN = wc

    def build_L(g, tm, y):
        s = np.zeros_like(r)
        if is_reg:
            s[1:] = 0.5 * g[1:] * tm[1:] / (r[1:] ** 3)
        else:
            s = 0.5 * g * tm / (r ** 3)
        a = 0.5 * g * y
        Lm1 = np.zeros(M)
        L0 = np.zeros(M)
        Lp1 = np.zeros(M)
        Lp2 = np.zeros(M)
        L0 -= 0.5 * dr_arr * s[:-1]
        Lp1 -= 0.5 * dr_arr * s[1:]
        L0[0] -= a[0] * b0[0]
        Lp1[0] -= a[0] * b0[1]
        Lp2[0] -= a[0] * b0[2]
        Lm1[1:] -= a[1:-1] * cm
        L0[1:] -= a[1:-1] * c0_d
        Lp1[1:] -= a[1:-1] * cp
        L0[:-1] += a[1:-1] * cm
        Lp1[:-1] += a[1:-1] * c0_d
        Lp2[:-1] += a[1:-1] * cp
        Lm1[M - 1] += a[N - 1] * bN[0]
        L0[M - 1] += a[N - 1] * bN[1]
        Lp1[M - 1] += a[N - 1] * bN[2]
        return Lm1, L0, Lp1, Lp2

    def apply_L(Lm1, L0, Lp1, Lp2, wf):
        out = L0 * wf[:-1] + Lp1 * wf[1:]
        out[1:] += Lm1[1:] * wf[:-2]
        out[:-1] += Lp2[:-1] * wf[2:]
        return out

    _, Psi0, g0, tm0, y0 = geom_from_w(w, tm0_in, r, wc, is_reg)
    Lw0 = apply_L(*build_L(g0, tm0, y0), w)
    Dw0 = w[1:] - w[:-1]
    wn = w.copy()
    wn[-1] = c1
    tm_n = tm0_in
    for _ in range(7):
        _, Psi1, g1, tm1, y1 = geom_from_w(wn, tm_n, r, wc, is_reg)
        Lm1, L0, Lp1, Lp2 = build_L(g1, tm1, y1)
        al = 0.5 * dv
        if is_reg:
            M_in = N - 2
            ab = np.zeros((4, M_in))
            ab[2, :] = -1.0 + al * L0[1:]
            ab[1, 1:] = 1.0 + al * Lp1[1:-1]
            ab[0, 2:] = al * Lp2[1:-2]
            ab[3, :-1] = al * Lm1[2:]
            b = Dw0[1:] - al * Lw0[1:]
            b[-1] -= (1.0 + al * Lp1[M - 1]) * c1
            b[-2] -= (al * Lp2[M - 2]) * c1
            sol = solve_banded((1, 2), ab, b)
            d1 = float(np.max(np.abs(sol - wn[1:-1])))
            wn[0] = 0.0
            wn[1:-1] = sol
            wn[-1] = c1
            d2 = 0.0
        else:
            ab = np.zeros((4, M))
            ab[2, :] = -1.0 + al * L0
            ab[1, 1:] = 1.0 + al * Lp1[:-1]
            ab[0, 2:] = al * Lp2[:-2]
            ab[3, :-1] = al * Lm1[1:]
            b = Dw0 - al * Lw0
            b[M - 1] -= (1.0 + al * Lp1[M - 1]) * c1
            b[M - 2] -= (al * Lp2[M - 2]) * c1
            sol = solve_banded((1, 2), ab, b)
            d1 = float(np.max(np.abs(sol - wn[:-1])))
            wn[:-1] = sol
            wn[-1] = c1
            wv0 = (wn[0] - w[0]) / dv
            gm = 0.5 * (g0[0] + g1[0])
            ym = 0.5 * (y0[0] + y1[0])
            Pm = 0.5 * (Psi0[0] + Psi1[0])
            tm_u = tm0_in + dv * (2.0 / gm) * wv0 * (wv0 + gm * ym * Pm)
            d2 = abs(tm_u - tm_n)
            tm_n = tm_u
        if d1 < 1e-13 and d2 < 1e-15:
            break
    return wn, tm_n


# =============================================================================
# Suite 1: Exact 4D Einstein-scalar PDE identities (I1)-(I5) & Cor. 2 cone laws
# =============================================================================

def suite_1_pde_identities():
    print("=== SUITE 1: Exact 4D Einstein-Scalar PDE Identities (I1)-(I5) & Outgoing-Cone Laws ===")

    # (I1) Direct 4D metric -> Christoffel -> Ricci tensor & Box_g phi
    v0, r0, th0 = 0.7, 1.3, 1.1
    phi0, phi_r, phi_rr, phi_rrr = 0.41, -0.33, 0.57, -0.21
    g0, m0 = 0.83, 0.29
    y0 = 1.0 - 2.0 * m0 / r0
    phi_v, phi_vv = 0.62, -0.45

    Psi0 = r0 * phi_r
    g_r = g0 * (Psi0 ** 2) / r0
    m_r = 0.5 * y0 * (Psi0 ** 2)
    y_r = 2.0 * m0 / (r0 ** 2) - 2.0 * m_r / r0
    Psi_r = phi_r + r0 * phi_rr
    g_rr = g_r * (Psi0 ** 2) / r0 + g0 * (2.0 * Psi0 * Psi_r / r0 - (Psi0 ** 2) / (r0 ** 2))
    m_rr = 0.5 * y_r * (Psi0 ** 2) + y0 * Psi0 * Psi_r
    y_rr = -4.0 * m0 / (r0 ** 3) + 4.0 * m_r / (r0 ** 2) - 2.0 * m_rr / r0

    phi_vr = (-2.0 * r0 * phi_v - g0 * r0 * phi_r - r0 * g0 * y0 * (phi_r + r0 * phi_rr)) / (2.0 * r0 ** 2)
    m_v = (1.0 / g0) * (r0 * phi_v) ** 2 + y0 * (r0 * phi_r) * (r0 * phi_v)
    y_v = -2.0 * m_v / r0
    g_v = -0.37  # arbitrary local gauge value (v-reparametrization invariant)
    g_vr = g0 * (2.0 * r0 * phi_r * phi_vr) + g_v * g_r / g0
    m_vr = (
        -(g_r / (g0 ** 2)) * (r0 * phi_v) ** 2
        + (2.0 / g0) * (r0 * phi_v) * (phi_v + r0 * phi_vr)
        + y_r * (r0 * phi_r) * (r0 * phi_v)
        + y0 * (phi_r + r0 * phi_rr) * (r0 * phi_v)
        + y0 * (r0 * phi_r) * (phi_v + r0 * phi_vr)
    )
    m_rv = 0.5 * y_v * (Psi0 ** 2) + y0 * Psi0 * (r0 * phi_vr)
    assert abs(m_vr - m_rv) < 1e-14
    y_vr = -2.0 * m_vr / r0 + 2.0 * m_v / (r0 ** 2)
    g_vv, y_vv = 12.345, -9.876  # arbitrary (must cancel identically in Ric!)

    def g_at(x):
        dv, dr, r, th = x[0] - v0, x[1] - r0, x[1], x[2]
        gv = g0 + g_v * dv + g_r * dr + 0.5 * g_vv * dv * dv + g_vr * dv * dr + 0.5 * g_rr * dr * dr
        yv = y0 + y_v * dv + y_r * dr + 0.5 * y_vv * dv * dv + y_vr * dv * dr + 0.5 * y_rr * dr * dr
        G = np.zeros((4, 4), dtype=np.complex128)
        G[0, 0] = -(gv ** 2) * yv
        G[0, 1] = G[1, 0] = gv
        G[2, 2] = r * r
        G[3, 3] = (r * np.sin(th)) ** 2
        return G

    def dg_at(x):
        dv, dr, r, th = x[0] - v0, x[1] - r0, x[1], x[2]
        gv = g0 + g_v * dv + g_r * dr + 0.5 * g_vv * dv * dv + g_vr * dv * dr + 0.5 * g_rr * dr * dr
        yv = y0 + y_v * dv + y_r * dr + 0.5 * y_vv * dv * dv + y_vr * dv * dr + 0.5 * y_rr * dr * dr
        dgv = g_v + g_vv * dv + g_vr * dr
        dgr = g_r + g_vr * dv + g_rr * dr
        dyv = y_v + y_vv * dv + y_vr * dr
        dyr = y_r + y_vr * dv + y_rr * dr
        dg = np.zeros((4, 4, 4), dtype=np.complex128)
        dg[0, 0, 0] = -(2.0 * gv * dgv * yv + (gv ** 2) * dyv)
        dg[0, 0, 1] = dg[0, 1, 0] = dgv
        dg[1, 0, 0] = -(2.0 * gv * dgr * yv + (gv ** 2) * dyr)
        dg[1, 0, 1] = dg[1, 1, 0] = dgr
        dg[1, 2, 2] = 2.0 * r
        dg[1, 3, 3] = 2.0 * r * (np.sin(th) ** 2)
        dg[2, 3, 3] = 2.0 * (r ** 2) * np.sin(th) * np.cos(th)
        return dg

    def Gamma_at(x):
        G = g_at(x)
        Gi = np.linalg.inv(G)
        dg = dg_at(x)
        Gam = np.zeros((4, 4, 4), dtype=np.complex128)
        for k in range(4):
            for i in range(4):
                for j in range(4):
                    Gam[k, i, j] = 0.5 * np.sum(Gi[k, :] * (dg[i, :, j] + dg[j, :, i] - dg[:, i, j]))
        return Gam

    x0 = np.array([v0, r0, th0, 0.0], dtype=np.complex128)
    Gam0 = Gamma_at(x0).real
    dGam = np.zeros((4, 4, 4, 4))
    h_cs = 1e-30
    for c in range(4):
        dx = np.zeros(4, dtype=np.complex128)
        dx[c] = 1j * h_cs
        dGam[c] = Gamma_at(x0 + dx).imag / h_cs

    Ric = np.zeros((4, 4))
    for i in range(4):
        for j in range(4):
            val = 0.0
            for k in range(4):
                val += dGam[k, k, i, j] - dGam[j, k, i, k]
                for l in range(4):
                    val += Gam0[k, k, l] * Gam0[l, i, j] - Gam0[k, j, l] * Gam0[l, i, k]
            Ric[i, j] = val

    dphi = np.array([phi_v, phi_r, 0.0, 0.0])
    max_E_err = float(np.max(np.abs(Ric - 2.0 * np.outer(dphi, dphi))))
    ddphi = np.zeros((4, 4))
    ddphi[0, 0], ddphi[0, 1], ddphi[1, 0], ddphi[1, 1] = phi_vv, phi_vr, phi_vr, phi_rr
    Gi0 = np.linalg.inv(g_at(x0).real)
    box_phi = sum(Gi0[a, b] * (ddphi[a, b] - np.dot(Gam0[:, a, b], dphi)) for a in range(4) for b in range(4))
    print(f"  (I1) max|R_ab - 2 d_a phi d_b phi| = {max_E_err:.3e}, |Box_g phi| = {abs(box_phi):.3e}")
    assert max_E_err < 1e-14 and abs(box_phi) < 1e-14

    # (I2) Exact 3-line Kodama energy identity on arbitrary smooth (g, y, psi) (no PDE assumed)
    v0, r0 = 0.5, 1.4
    h_fd = 2e-4
    g_f = lambda v, r: 0.7 + 0.13 * np.sin(1.2 * v + 0.8 * r) + 0.05 * np.cos(v * r)
    y_f = lambda v, r: 0.4 + 0.25 * np.cos(0.9 * v - 1.1 * r) - 0.1 * v * r
    p_f = lambda v, r: np.sin(1.7 * v + 2.1 * r) + 0.3 * np.exp(-0.5 * v + 0.4 * r)
    dv_cs = lambda f, v, r: f(v + 1j * 1e-30, r).imag / 1e-30
    dr_cs = lambda f, v, r: f(v, r + 1j * 1e-30).imag / 1e-30
    dv4 = lambda f, v, r: (-f(v + 2 * h_fd, r) + 8 * f(v + h_fd, r) - 8 * f(v - h_fd, r) + f(v - 2 * h_fd, r)) / (12 * h_fd)
    dr4 = lambda f, v, r: (-f(v, r + 2 * h_fd) + 8 * f(v, r + h_fd) - 8 * f(v, r - h_fd) + f(v, r - 2 * h_fd)) / (12 * h_fd)

    A_f = lambda v, r: 0.5 * g_f(v, r) * y_f(v, r) * (r ** 2) * (dr_cs(p_f, v, r) ** 2)
    B_f = lambda v, r: (r ** 2) * (dv_cs(p_f, v, r) ** 2) + g_f(v, r) * y_f(v, r) * (r ** 2) * dv_cs(p_f, v, r) * dr_cs(p_f, v, r)
    LHS_I2 = dv4(A_f, v0, r0) - dr4(B_f, v0, r0)
    T1 = lambda v, r: (r ** 2) * dr_cs(p_f, v, r)
    T2 = lambda v, r: (r ** 2) * dv_cs(p_f, v, r) + g_f(v, r) * y_f(v, r) * (r ** 2) * dr_cs(p_f, v, r)
    gr2_box = dv4(T1, v0, r0) + dr4(T2, v0, r0)
    gy_f = lambda v, r: g_f(v, r) * y_f(v, r)
    RHS_I2 = -dv_cs(p_f, v0, r0) * gr2_box + 0.5 * dv_cs(gy_f, v0, r0) * (r0 ** 2) * (dr_cs(p_f, v0, r0) ** 2)
    err_I2 = abs(LHS_I2 - RHS_I2)
    print(f"  (I2) Kodama identity error (arbitrary g, y, psi) = {err_I2:.3e} (LHS={LHS_I2:.6f})")
    assert err_I2 < 1e-11

    # (I3a,b), (I4), (I5) at v = 1.50 (post-pulse) AND generalized (I3b), (I5) +
    # lower outgoing-cone mass/Delta laws at v = 0.70 (during pulse, nonzero c_tilde, c_tilde', d_v ln g_b)
    errs_post, errs_cone = {}, {}
    for scale in (1, 2):
        amp, M0, dv = 0.05, 0.01, 0.002 / scale
        r = make_grid(0.8 * M0, 0.3, 6.0, 250 * scale, 500 * scale)
        wc = compute_wr_coeffs(r)
        w = np.zeros(len(r))
        tm0_in = 2.0 * M0
        t_mid = int(round(0.70 / dv))
        t_post = int(round(1.50 / dv))
        snaps = {}
        for step in range(t_post + 2):
            c1 = pulse_profile((step + 1) * dv, 0.0, 1.0, amp, "sin6")
            if (t_mid - 2 <= step <= t_mid + 2) or (t_post - 1 <= step <= t_post + 1):
                _, Psi_s, g_s, tm_s, y_s = geom_from_w(w, tm0_in, r, wc, False)
                snaps[step] = (w.copy(), Psi_s.copy(), g_s.copy(), tm_s.copy(), y_s.copy())
            w, tm0_in = build_L_and_step(w, tm0_in, r, wc, False, c1, dv)

        # Post-pulse (v = 1.50): standard (I3a,b), (I4), (I5)
        wm, Psim, gm, tmm, ym = snaps[t_post - 1]
        w0, Psi0, g0, tm0, y0 = snaps[t_post]
        wp, Psip, gp, tmp, yp = snaps[t_post + 1]
        gy0 = g0 * y0
        J_m = rev_trapz(gm * ym * Psim / r, r)
        J_0 = rev_trapz(gy0 * Psi0 / r, r)
        J_p = rev_trapz(gp * yp * Psip / r, r)
        Pout_m, Pout_0, Pout_p = J_m / (gm * ym), J_0 / gy0, J_p / (gp * yp)
        nout_num = Pout_0 + r * (apply_wr(Pout_0, *wc) + (2.0 / gy0) * (Pout_p - Pout_m) / (2.0 * dv))
        wv_num = (wp - wm) / (2.0 * dv)
        wv_form = -0.5 * gy0 * Psi0 + 0.5 * J_0
        gy_v_num = (gp * yp - gm * ym) / (2.0 * dv)
        gy_v_form = -(2.0 / r) * ((0.5 * J_0) ** 2) + gy0 * rev_trapz((0.5 * g0 * (Psi0 ** 2) + Psi0 * J_0) / (r ** 2), r)
        Psiv_num = (Psip - Psim) / (2.0 * dv)
        Psir_num = apply_wr(Psi0, *wc)
        int_I5 = (
            (gy_v_form / r) * Psi0
            + (0.5 * g0 * tm0 * gy0 / (r ** 3)) * Psi0
            - (gy0 ** 2 / (2.0 * r ** 2)) * (Psi0 + Pout_0)
        )
        nout_form = (1.0 - tm0 / (r * y0) - 2.0 * r * gy_v_form / (gy0 ** 2)) * Pout_0 + (2.0 * r / (gy0 ** 2)) * rev_trapz(int_I5, r)
        sl = (r > 0.12) & (r < 2.5)
        errs_post[scale] = (
            float(np.max(np.abs(wv_num - wv_form)[sl]) / np.max(np.abs(wv_num[sl]))),
            float(np.max(np.abs(gy_v_num - gy_v_form)[sl]) / np.max(np.abs(gy_v_num[sl]))),
            float(np.max(np.abs(Psiv_num + 0.5 * gy0 * Psir_num + 0.5 * g0 * tm0 / (r ** 2) * Psi0 + 0.5 * J_0 / r)[sl]) / np.max(np.abs(Psiv_num[sl]))),
            float(np.max(np.abs(nout_num - nout_form)[sl]) / np.max(np.abs(nout_num[sl]))),
        )
        print(f"  (I3-I5) scale={scale}: I3a(w_v)={errs_post[scale][0]:.3e}, I3b(gy_v)={errs_post[scale][1]:.3e}, I4(Psi_v)={errs_post[scale][2]:.3e}, I5(n_out)={errs_post[scale][3]:.3e}")

        # During pulse (v = 0.70): generalized (I3b), (I5) on finite moving cone r_init(v) & lower cone laws
        def eval_s(arr, rx):
            return float(CubicSpline(r, arr)(rx))

        def get_wv(k):
            return (snaps[k + 1][0] - snaps[k - 1][0]) / (2.0 * dv)

        wm, Psim, gm, tmm, ym = snaps[t_mid - 1]
        w0, Psi0, g0, tm0, y0 = snaps[t_mid]
        wp, Psip, gp, tmp, yp = snaps[t_mid + 1]
        gym, gy0, gyp = gm * ym, g0 * y0, gp * yp
        r_b0 = 1.8
        gy_b0 = eval_s(gy0, r_b0)
        r_bp = r_b0 + 0.5 * gy_b0 * dv
        r_bp = r_b0 + 0.25 * (gy_b0 + eval_s(gyp, r_bp)) * dv
        r_bm = r_b0 - 0.5 * gy_b0 * dv
        r_bm = r_b0 - 0.25 * (gy_b0 + eval_s(gym, r_bm)) * dv

        wv_m, wv_0, wv_p = get_wv(t_mid - 1), get_wv(t_mid), get_wv(t_mid + 1)
        ct_m = eval_s(wv_m + 0.5 * gym * Psim, r_bm)
        ct_0 = eval_s(wv_0 + 0.5 * gy0 * Psi0, r_b0)
        ct_p = eval_s(wv_p + 0.5 * gyp * Psip, r_bp)
        ct_prime = (ct_p - ct_m) / (2.0 * dv)
        d_ln_gb = (np.log(eval_s(gp, r_bp)) - np.log(eval_s(gm, r_bm))) / (2.0 * dv)

        mask = r <= r_b0
        r_sub = r[mask]

        def int_to_rb(arr):
            cs = CubicSpline(r, arr)
            I_rb = cs.integrate(r_sub[0], r_b0)
            return np.array([I_rb - cs.integrate(r_sub[0], rx) for rx in r_sub])

        R_sub = ct_0 + 0.5 * int_to_rb(gy0 * Psi0 / r)
        cs_R = CubicSpline(r, gy0 * Psi0 / r)
        I_R_rb = cs_R.integrate(r[0], r_b0)
        R_full = ct_0 + 0.5 * np.array([I_R_rb - cs_R.integrate(r[0], rx) for rx in r])
        gy_v_num_c = (gyp[mask] - gym[mask]) / (2.0 * dv)
        gy_v_form_c = -(2.0 / r_sub) * (R_sub ** 2) + gy0[mask] * (
            d_ln_gb + int_to_rb((0.5 * g0 * (Psi0 ** 2) + 2.0 * Psi0 * R_full) / (r ** 2))
        )

        Pout_m = Psim + (2.0 / gym) * wv_m
        Pout_0 = Psi0 + (2.0 / gy0) * wv_0
        Pout_p = Psip + (2.0 / gyp) * wv_p
        nout_num_c = Pout_0[mask] + r_sub * (apply_wr(Pout_0, *wc)[mask] + (2.0 / gy0[mask]) * (Pout_p[mask] - Pout_m[mask]) / (2.0 * dv))
        gy_v_full = (gyp - gym) / (2.0 * dv)
        int_I5_c = (
            (gy_v_full / r) * Psi0
            + (0.5 * g0 * tm0 * gy0 / (r ** 3)) * Psi0
            - (gy0 ** 2 / (2.0 * r ** 2)) * (Psi0 + Pout_0)
        )
        nout_form_c = (
            (4.0 * r_sub / (gy0[mask] ** 2)) * ct_prime
            + (1.0 - tm0[mask] / (r_sub * y0[mask]) - 2.0 * r_sub * gy_v_form_c / (gy0[mask] ** 2)) * Pout_0[mask]
            + (2.0 * r_sub / (gy0[mask] ** 2)) * int_to_rb(int_I5_c)
        )

        # Lower outgoing null cone r_in(v) (y > 0) at r_in0 = 0.05
        r_in0 = 0.05
        gy_in0 = eval_s(gy0, r_in0)
        r_inp = r_in0 + 0.5 * gy_in0 * dv
        r_inp = r_in0 + 0.25 * (gy_in0 + eval_s(gyp, r_inp)) * dv
        r_inm = r_in0 - 0.5 * gy_in0 * dv
        r_inm = r_in0 - 0.25 * (gy_in0 + eval_s(gym, r_inm)) * dv
        d2m_num = (eval_s(tmp, r_inp) - eval_s(tmm, r_inm)) / (2.0 * dv)
        d2m_form = (2.0 / eval_s(g0, r_in0)) * (eval_s(wv_0 + 0.5 * gy0 * Psi0, r_in0) ** 2)
        dDel_num = ((r_inp - eval_s(tmp, r_inp)) - (r_inm - eval_s(tmm, r_inm))) / (2.0 * dv)
        dDel_form = (eval_s(g0, r_in0) / (2.0 * r_in0)) * (r_in0 - eval_s(tm0, r_in0)) - d2m_form

        slc = (r_sub > 0.15) & (r_sub < 1.5)
        errs_cone[scale] = (
            float(np.max(np.abs(gy_v_num_c - gy_v_form_c)[slc]) / np.max(np.abs(gy_v_num_c[slc]))),
            float(np.max(np.abs(nout_num_c - nout_form_c)[slc]) / np.max(np.abs(nout_num_c[slc]))),
            abs(d2m_num - d2m_form) / abs(d2m_num),
            abs(dDel_num - dDel_form) / abs(dDel_num),
        )
        print(f"  (Cor.2 cone) scale={scale}: I3b_gen={errs_cone[scale][0]:.3e}, I5_gen={errs_cone[scale][1]:.3e}, d2m_cone={errs_cone[scale][2]:.3e}, dDelta_cone={errs_cone[scale][3]:.3e}")

    r_post = [errs_post[1][k] / errs_post[2][k] for k in range(4)]
    r_cone = [errs_cone[1][k] / errs_cone[2][k] for k in range(4)]
    print(f"  2nd-order ratios (post-pulse): I3a={r_post[0]:.2f}x, I3b={r_post[1]:.2f}x, I4={r_post[2]:.2f}x, I5={r_post[3]:.2f}x")
    print(f"  2nd-order ratios (Cor.2 cone): I3b_gen={r_cone[0]:.2f}x, I5_gen={r_cone[1]:.2f}x, d2m_cone={r_cone[2]:.2f}x, dDelta_cone={r_cone[3]:.2f}x")
    assert all(rt > 3.5 for rt in r_post) and all(rt > 3.5 for rt in r_cone)
    assert errs_post[2][0] < 1e-3 and errs_post[2][1] < 5e-3 and errs_post[2][2] < 5e-4 and errs_post[2][3] < 2e-2
    assert errs_cone[2][0] < 1e-4 and errs_cone[2][1] < 2e-5 and errs_cone[2][2] < 5e-4 and errs_cone[2][3] < 1e-4


# =============================================================================
# Suite 2: Purely analytical Lemma 2.1, Theorem 1 Part II, & Corollary 2 constants
# =============================================================================

def suite_2_analytical_constants():
    print("\n=== SUITE 2: Purely Analytical Constants (Lemma 2.1, Theorem 1 Part II, & Corollary 2) ===")

    # Lemma 2.1 (regular-center small-data dispersal, N0 = 1/4, Nm = 1/3)
    N0_d, Nm_d = 0.25, 1.0 / 3.0
    z = np.geomspace(1e-6, 1e6, 200000)
    psi1 = np.where(z < 1e-4, 0.5 * z - (z ** 2) / 3.0 + (z ** 3) / 4.0, 1.0 - np.log1p(z) / z)
    dz = np.diff(z)
    psi2 = np.zeros_like(z)
    psi2[1:] = np.cumsum(0.5 * (psi1[:-1] ** 2 + psi1[1:] ** 2) * dz) / z[1:]
    G_z = (1.0 + z) ** (Nm_d ** 2)
    m_z = (Nm_d ** 2) * psi2
    y_z = 1.0 - m_z
    a_z = (2.0 * m_z / y_z) / (1.0 + z / G_z)
    dlnz = np.diff(np.log(z))
    A_z = np.concatenate([[0.0], np.cumsum(0.5 * (a_z[:-1] + a_z[1:]) * dlnz)])
    s_z = ((1.0 + z) / z) * (Nm_d * psi1 / y_z) * np.maximum((Nm_d * psi1) ** 2, 3.0 * m_z) / (1.0 + z / G_z)
    rhs_Nm = N0_d * float(np.exp(A_z[-1])) + float(np.trapezoid(s_z * np.exp(A_z), np.log(z)))
    ell_z = np.where(z < 1e-4, 0.5 * z ** 2 - 2.0 / 3.0 * z ** 3, np.log1p(z) - z / (1.0 + z))
    I2_d = float(np.trapezoid(((1.0 + z) ** 2 / z) * (ell_z / (z * y_z)) * np.maximum((Nm_d * psi1) ** 2, 3.0 * m_z) / (1.0 + z / G_z) * np.exp(A_z), np.log(z)))
    print(f"  Lemma 2.1 (N0=1/4, Nm=1/3): A(inf)={A_z[-1]:.5f}, RHS={rhs_Nm:.5f} < {Nm_d:.5f}, I2={I2_d:.5f} < 1")
    assert rhs_Nm < Nm_d and I2_d < 1.0

    # Theorem 1 Part II (Q_tail = 0) and Repaired Corollary 2 (Q_tail = 1e-5 for |n_c| <= 1e-6 x^{-5/8})
    for label, Q_tail in [("Theorem 1 Part II", 0.0), ("Corollary 2 (+far tail)", 1e-5)]:
        rho, mu, r1, R = 1.9, 3.0, 10.0, 2000.0
        N0, N1, delta1, beta = 0.01, 0.03, 0.01, 0.05
        y1_min = 1.0 - mu / r1
        kappa1 = (mu - rho) / (r1 - mu)
        ek1_h, ek1 = float(np.exp(0.5 * kappa1)), float(np.exp(kappa1))
        c_j = mu / (2.0 * y1_min)
        coeff_A = (c_j / r1) + ek1_h * (2.0 * c_j / r1)
        c_xi_r1 = (r1 ** 2) / (rho * y1_min)
        c_n_R = ek1 / (2.0 * y1_min)
        c_E_raw = (ek1_h * c_xi_r1) / ((1.0 - coeff_A) * R)
        c_n_tot = c_n_R / (1.0 - coeff_A)

        P_c = 1.0 + 4.0 * beta / 3.0
        Q_c = 2.0 * N1 * delta1 * P_c + (delta1 ** 2) * (P_c ** 2) + Q_tail
        m2_max = mu / R + (4.0 / 3.0) * Q_c
        m_hat = N1 ** 2 + m2_max
        y_hat = 1.0 - m_hat
        W_hat = 3.0 * (N1 ** 2) + 3.0 * m2_max
        D1 = 1.25 - 2.0 * m_hat / y_hat - (4.0 / 3.0) * W_hat / y_hat
        D2 = D1 - 0.5 * (N1 ** 2 + Q_c)
        D_c = (13.0 / 8.0) - 2.0 * m_hat / y_hat - (8.0 / 3.0) * W_hat / y_hat
        dc_contr = 1.0 - (8.0 / 13.0) * D_c
        beta_req = W_hat / (y_hat * D1)
        beta2 = W_hat / (y_hat * D2)
        k_R = mu / (R - mu)

        factor_n = c_n_tot * (beta2 + k_R)
        c_E = c_E_raw / (1.0 - factor_n)
        xi_contr = (c_E ** 2) * (2.0 * (beta2 + k_R) + delta1 ** 2)

        int_Q_x = 4.0 * Q_c
        int_m2_x = mu / R + (16.0 / 3.0) * Q_c
        y_m = 1.0 - N1 ** 2 - m2_max
        DeltaA = (2.0 / y_m) * int_m2_x
        B_far = (1.0 / y_m) * max(int_Q_x, 3.0 * int_m2_x)
        G_bar = 1.05
        A_far = (2.0 * N1 ** 2 / y_m) * float(np.trapezoid(psi2 / (1.0 + z / G_bar), np.log(z)))
        w_far = (N1 ** 2 / y_m) * float(np.trapezoid(np.maximum(psi1 ** 2, 3.0 * psi2) / (1.0 + z / G_bar), np.log(z))) + B_far
        F_inf = float(np.exp(2.0 * w_far / 3.0) / (1.0 - w_far * np.exp(2.0 * w_far / 3.0)))
        I2_far_closed = float(np.exp(A_far + DeltaA)) * (
            (N1 ** 2 / y_m) * float(np.trapezoid(((1.0 + z) ** 2 / z) * (ell_z / z) * np.maximum(psi1 ** 2, 3.0 * psi2) / (1.0 + z / G_bar), np.log(z)))
            + (3.0 * (mu / R) / y_m) * 9.0
            + (4.0 * Q_c / y_m) * 84.0
        )

        print(f"  [{label}] A_* coeff={coeff_A:.5f}, c_E={c_E:.5f}, D1={D1:.5f}, D2={D2:.5f}, W/(yD1)={beta_req:.5f} < {beta}")
        print(f"    beta2={beta2:.5f}, k(R~)={k_R:.6f}, F(inf)={F_inf:.5f} < 1.05, I2_far<={I2_far_closed:.5f} < 1, xi_contr={xi_contr:.6f} << 1")
        if Q_tail > 0.0:
            print(f"    Cor. 2 x^(-5/8) far-tail damping: D_c={D_c:.5f} > 0, dominated-convergence factor 1-(8/13)D_c={dc_contr:.5f} < 1")
            assert D_c > 1.58 and dc_contr < 0.03
        assert coeff_A < 0.70 and D1 > 1.2 and D2 > 1.2 and beta_req < beta
        assert F_inf < 1.05 and I2_far_closed < 0.35 and xi_contr < 0.001


# =============================================================================
# Suite 3: Theorem 1 exact vacuum-seed nonlinear scattering across 3 families
# =============================================================================

def evolve_single_pulse(M0, amp, kind="sin6", v_end=2.1, dv=0.0012, r_max=2.5, N_in=340, N_out=420, r_split=0.25):
    is_reg = (M0 == 0.0)
    r = make_grid(0.0 if is_reg else 0.7 * M0, r_split, r_max, N_in, N_out)
    wc = compute_wr_coeffs(r)
    w = np.zeros(len(r))
    tm0_in = 2.0 * M0
    steps = int(round(v_end / dv))
    max_comp, min_g0, max_rhr = 0.0, 1.0, 0.0
    a_hist, g0_hist, v_hist = [], [], []
    E_in = 0.0
    c_prev = 0.0
    for step in range(steps):
        v0 = step * dv
        v1 = (step + 1) * dv
        c1 = pulse_profile(v1, 0.0, 1.0, amp, kind)
        cp_mid = (c1 - c_prev) / dv
        E_in += (cp_mid ** 2) * dv
        c_prev = c1
        if is_reg:
            phi0, _, g0, _, y0 = geom_from_w(w, tm0_in, r, wc, True)
            comp = float(np.max(1.0 - y0[1:]))
            if comp > max_comp:
                max_comp = comp
            if g0[0] < min_g0:
                min_g0 = float(g0[0])
            wrr = apply_wr(apply_wr(w, *wc), *wc)
            rhr = float(np.max(r * np.abs(wrr)))
            if rhr > max_rhr:
                max_rhr = rhr
            a_hist.append(float(phi0[0]))
            g0_hist.append(float(g0[0]))
            v_hist.append(v0)
        w, tm0_in = build_L_and_step(w, tm0_in, r, wc, is_reg, c1, dv)

    _, _, _, tm, _ = geom_from_w(w, tm0_in, r, wc, is_reg)
    M_ADM = 0.5 * float(tm[-1])
    if is_reg:
        a_arr, g0_arr, v_arr = np.array(a_hist), np.array(g0_hist), np.array(v_hist)
        da_dv = np.gradient(a_arr, dv)
        I_ext = float(np.trapezoid((da_dv ** 2) / g0_arr, v_arr))
        c_arr = np.array([pulse_profile(vv, 0.0, 1.0, amp, kind) for vv in v_arr])
        cpp = np.gradient(np.gradient(c_arr, dv), dv)
        I_lin = float(np.trapezoid((2.0 * cpp) ** 2, v_arr))
        return {
            "I_ext": I_ext, "I_lin": I_lin, "max_2m_r": max_comp,
            "min_g0": min_g0, "max_rhr": max_rhr, "M_ADM": M_ADM, "E_in": E_in,
        }
    m_ah, r_ah = find_M_AH_cubic(r, tm)
    return {"M_AH": m_ah, "r_AH": r_ah, "M_ADM": M_ADM, "E_in": E_in}


def suite_3_nonlinear_scattering():
    print("\n=== SUITE 3: Theorem 1 Vacuum-Seed Nonlinear O(M_0^2) Accretion Across 3 Families ===")

    # 3A: Weak/linear baseline (sin6, amp=0.001)
    bg_lin = evolve_single_pulse(0.0, 0.001, kind="sin6")
    ie4_lin = 4.0 * bg_lin["I_ext"]
    print(f"  [Baseline linear] sin6 amp=0.001: 4*I_ext={ie4_lin:.5e}, 4*I_lin={4*bg_lin['I_lin']:.5e} (ratio={bg_lin['I_ext']/bg_lin['I_lin']:.4f})")
    ratios_lin = []
    for M0 in (1e-3, 2e-4, 1e-4):
        res = evolve_single_pulse(M0, 0.001, kind="sin6")
        coef = (res["M_AH"] - M0) / (M0 ** 2)
        rat = coef / ie4_lin
        ratios_lin.append(rat)
        print(f"    M0={M0:.1e}: M_AH(v=2.1)/M0={res['M_AH']/M0:.7f}, (M_AH-M0)/M0^2={coef:.5e} (ratio={rat:.4f})")
    assert abs(ratios_lin[-1] - 1.0) < 0.015

    # 3B: 3 strongly nonlinear dispersive families violating #8444's r|h_r| < 0.18 by 69x-96x
    cases = [
        ("sin6", 0.068, [0.40, 0.15, 0.04, 0.012]),
        ("osc", 0.050, [0.40, 0.12, 0.03, 0.010]),
        ("bump", 0.075, [0.40, 0.12, 0.03, 0.010]),
    ]
    for kind, amp, fracs in cases:
        bg = evolve_single_pulse(0.0, amp, kind=kind)
        ie4 = 4.0 * bg["I_ext"]
        M_cat = 1.0 / ie4
        print(f"  [Strong nonlinear] {kind:4s} amp={amp:.3f}: max(2m/r)={bg['max_2m_r']:.4f}, min(g0)={bg['min_g0']:.4f}, "
              f"max(r|h_r|)={bg['max_rhr']:.2f} ({bg['max_rhr']/0.18:.0f}x #8444), 4*I_ext={ie4:.2f} vs 4*I_lin={4*bg['I_lin']:.2f} ({bg['I_ext']/bg['I_lin']:.2f}x), M_cat={M_cat:.3e}")
        assert bg["max_rhr"] > 10.0 and bg["I_ext"] / bg["I_lin"] > 4.0
        cat_ratio = None
        last_rat = None
        for frac in fracs:
            M0 = frac * M_cat
            res = evolve_single_pulse(M0, amp, kind=kind)
            coef = (res["M_AH"] - M0) / (M0 ** 2)
            rat = coef / ie4
            if cat_ratio is None:
                cat_ratio = res["M_AH"] / M0
            last_rat = rat
            print(f"    M0/M_cat={frac:5.3f} (M0={M0:.3e}): M_AH(v=2.1)/M0={res['M_AH']/M0:8.4f}, (M_AH-M0)/M0^2={coef:9.2f} (ratio to 4*I_ext = {rat:.4f})")
        assert cat_ratio > 2.5, f"Expected finite-M0 nonlinear amplification at 0.4*M_cat, got {cat_ratio}"
        assert abs(last_rat - 1.0) < 0.08, f"Expected convergence to 4*I_ext, got ratio {last_rat}"

    # 3C: 3-level grid/timestep convergence + global energy conservation on strong sin6 amp=0.065
    print("  [Grid/timestep convergence] sin6 amp=0.065 (M0=0 and M0=1e-4):")
    conv_I, conv_M = [], []
    for lbl, Nin, Nout, dv in [("coarse", 220, 280, 0.0020), ("medium", 340, 420, 0.0012), ("fine  ", 500, 620, 0.0008)]:
        b = evolve_single_pulse(0.0, 0.065, kind="sin6", dv=dv, N_in=Nin, N_out=Nout)
        s = evolve_single_pulse(1e-4, 0.065, kind="sin6", dv=dv, N_in=Nin, N_out=Nout)
        coef = (s["M_AH"] - 1e-4) / (1e-8)
        e_err = abs(s["M_ADM"] - (1e-4 + s["E_in"])) / s["E_in"]
        conv_I.append(4.0 * b["I_ext"])
        conv_M.append(coef)
        print(f"    {lbl} (N={Nin+Nout:4d}, dv={dv:.4f}): 4*I_ext={4*b['I_ext']:.4f}, (M_AH-M0)/M0^2={coef:.4f} (ratio={coef/(4*b['I_ext']):.4f}), |dE|/E_in={e_err:.2e}")
    assert abs(conv_I[2] - conv_I[1]) / conv_I[2] < 0.01
    assert abs(conv_M[2] - conv_M[1]) / conv_M[2] < 0.01


# =============================================================================
# Suite 4: Theorem 1(b) near-horizon matched asymptotics
# =============================================================================

def suite_4_near_horizon_asymptotics():
    print("\n=== SUITE 4: Theorem 1(b) Near-Horizon Matched Asymptotics (sin6, amp=0.05, at peak |a_dot|) ===")
    amp, dv = 0.05, 0.0005
    r0 = make_grid(0.0, 0.25, 2.5, 450, 600)
    wc0 = compute_wr_coeffs(r0)
    w0 = np.zeros(len(r0))
    a_h, g0_h, v_h = [], [], []
    for step in range(int(round(0.60 / dv))):
        phi0, _, g0, _, _ = geom_from_w(w0, 0.0, r0, wc0, True)
        a_h.append(float(phi0[0]))
        g0_h.append(float(g0[0]))
        v_h.append(step * dv)
        c1 = pulse_profile((step + 1) * dv, 0.0, 1.0, amp, "sin6")
        w0, _ = build_L_and_step(w0, 0.0, r0, wc0, True, c1, dv)
    a_h, g0_h, v_h = np.array(a_h), np.array(g0_h), np.array(v_h)
    adot_h = np.gradient(a_h, dv) / g0_h
    k_pk = int(np.argmax(np.abs(adot_h)))
    v_pk, a_val, g0_val, adot = float(v_h[k_pk]), float(a_h[k_pk]), float(g0_h[k_pk]), float(adot_h[k_pk])
    print(f"  Background peak |a_dot| at v_pk={v_pk:.4f}: a={a_val:.6f}, g0(0)={g0_val:.6f}, a_dot={adot:.6f}")

    M0s = np.array([4e-4, 2e-4, 1e-4, 5e-5])
    phis, phi_shifts, psi_rats = [], [], []
    for M0 in M0s:
        r = make_grid(0.7 * M0, 0.25, 2.5, 450, 600)
        wc = compute_wr_coeffs(r)
        w = np.zeros(len(r))
        tm_in = 2.0 * M0
        for step in range(k_pk):
            c1 = pulse_profile((step + 1) * dv, 0.0, 1.0, amp, "sin6")
            w, tm_in = build_L_and_step(w, tm_in, r, wc, False, c1, dv)
        phi, Psi, _, tm, _ = geom_from_w(w, tm_in, r, wc, False)
        _, r_ah = find_M_AH_cubic(r, tm)
        phi_ah = float(CubicSpline(r, phi)(r_ah))
        psi_ah = float(CubicSpline(r, Psi)(r_ah))
        sh = (phi_ah - a_val) / (M0 * adot)
        pr = psi_ah / (-4.0 * M0 * adot)
        phis.append(phi_ah)
        phi_shifts.append(sh)
        psi_rats.append(pr)
        print(f"  M0={M0:.1e}: r_AH={r_ah:.5e}, (phi(r_AH)-a)/(M0*a_dot)={sh:+.4f}, Psi(r_AH)/(-4*M0*a_dot)={pr:.4f}")

    X = np.column_stack([np.ones_like(M0s), M0s * adot, M0s * adot * np.log(1.0 / M0s)])
    coef, *_ = np.linalg.lstsq(X, np.array(phis), rcond=None)
    a_fit, c_fit, s_fit = float(coef[0]), float(coef[1]), float(coef[2])
    raw_slopes = [round(float((phi_shifts[i + 1] - phi_shifts[i]) / np.log(M0s[i] / M0s[i + 1])), 4) for i in range(len(M0s) - 1)]
    print(f"  Raw pairwise slopes: {raw_slopes}; 3-param fit: a_fit={a_fit:.6f} (|a_fit-a|={abs(a_fit-a_val):.2e}), log-slope s={s_fit:.4f} (pred +2.0000)")
    assert abs(a_fit - a_val) < 2e-4
    assert abs(s_fit - 2.0) < 0.08
    assert abs(psi_rats[2] - 1.0) < 0.02 and abs(psi_rats[3] - 1.0) < 0.03


# =============================================================================
# Suite 5: Corollary 2 domain check & fixed-delay two-pulse numerical evidence
# =============================================================================

def c_twopulse(v, p, A_ext, v_ext1=2.0, v_ext2=3.0):
    val = 0.0
    if 0.0 < v < 1.0:
        val += p * (np.sin(np.pi * v) ** 6)
    if A_ext != 0.0 and v_ext1 < v < v_ext2:
        s = (v - v_ext1) / (v_ext2 - v_ext1)
        val += A_ext * (np.sin(np.pi * s) ** 6)
    return float(val)


def evolve_twopulse(p, A_ext=0.0, v_end=4.0, dv_reg=0.0005, dv_bh=0.001, r_max=3.2):
    r = make_reg_graded_grid(r_max=r_max, N_tot=950, alpha=0.03)
    wc = compute_wr_coeffs(r)
    w = np.zeros(len(r))
    tm0_in = 0.0
    is_reg = True
    formed_bh = False
    v_form = None
    v = 0.0
    while v < v_end - 1e-12:
        dv = dv_reg if is_reg else dv_bh
        if v + dv > v_end:
            dv = v_end - v
        c1 = c_twopulse(v + dv, p, A_ext)
        w, tm0_in = build_L_and_step(w, tm0_in, r, wc, is_reg, c1, dv)
        v += dv
        _, _, _, tm, y = geom_from_w(w, tm0_in, r, wc, is_reg)
        if is_reg:
            neg = np.where(y[1:] <= -0.02)[0]
            if len(neg) > 0:
                k_out = int(neg[-1]) + 1
                k_pos = k_out
                while k_pos < len(r) - 1 and y[k_pos] <= 0.0:
                    k_pos += 1
                r_exc = float(r[k_out])
                cs_w = CubicSpline(r, w)
                cs_tm = CubicSpline(r, tm)
                r = make_grid(r_exc, max(0.25, 5.0 * float(r[k_pos])), r_max, 360, 420)
                w = cs_w(r)
                tm0_in = float(cs_tm(r_exc))
                wc = compute_wr_coeffs(r)
                is_reg = False
                formed_bh = True
                v_form = v
    _, _, _, tm, y = geom_from_w(w, tm0_in, r, wc, is_reg)
    if not formed_bh:
        return {"bh": False, "max_2m_r": float(np.max(1.0 - y[1:]))}
    m_ah, _ = find_M_AH_cubic(r, tm)
    return {"bh": True, "v_form": v_form, "M_AH": m_ah}


def suite_5_cor2_domain_and_twopulse_numerics():
    print("\n=== SUITE 5: Corollary 2 Domain Check & Fixed-Delay Two-Pulse Numerical Evidence ===")
    p_star = 0.0689015405

    # 5A: Direct numerical contrast between full slice v = v1 (O(1) outgoing radiation)
    # and the compact inner segment [r_AH(v1), r_*] of Sigma_{u_T, v1} (rapid decay).
    print("  [5A: Full v=v1 slice vs. compact inner segment N_in = [r_AH(v1), r_*=0.5] for core p=p_*+1e-3]")
    r = make_reg_graded_grid(r_max=5.5, N_tot=1100, alpha=0.025)
    wc = compute_wr_coeffs(r)
    w = np.zeros(len(r))
    tm0_in = 0.0
    is_reg = True
    v = 0.0
    r_star = 0.5
    check_vs = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
    next_i = 0
    full_Es, comp_Es, comp_Ds = [], [], []
    while v < 4.0 - 1e-12:
        dv = 0.0005 if is_reg else 0.001
        if v + dv > 4.0:
            dv = 4.0 - v
        c1 = pulse_profile(v + dv, 0.0, 1.0, p_star + 1e-3, "sin6")
        w, tm0_in = build_L_and_step(w, tm0_in, r, wc, is_reg, c1, dv)
        v += dv
        _, Psi, g, tm, y = geom_from_w(w, tm0_in, r, wc, is_reg)
        if is_reg:
            neg = np.where(y[1:] <= -0.02)[0]
            if len(neg) > 0:
                k_out = int(neg[-1]) + 1
                k_pos = k_out
                while k_pos < len(r) - 1 and y[k_pos] <= 0.0:
                    k_pos += 1
                r_exc = float(r[k_out])
                cs_w = CubicSpline(r, w)
                cs_tm = CubicSpline(r, tm)
                r = make_grid(r_exc, max(0.25, 5.0 * float(r[k_pos])), 5.5, 340, 600)
                w = cs_w(r)
                tm0_in = float(cs_tm(r_exc))
                wc = compute_wr_coeffs(r)
                is_reg = False
        if next_i < len(check_vs) and v >= check_vs[next_i] - 1e-9:
            _, Psi, g, tm, y = geom_from_w(w, tm0_in, r, wc, is_reg)
            m_ah, r_ah = find_M_AH_cubic(r, tm)
            sl_full = r >= r_ah
            sl_comp = (r >= r_ah) & (r <= r_star)
            dens = 0.5 * g[sl_full] * np.maximum(y[sl_full], 0.0) * (Psi[sl_full] ** 2)
            E_full = float(np.trapezoid(dens, r[sl_full]))
            E_comp = float(np.trapezoid(0.5 * g[sl_comp] * np.maximum(y[sl_comp], 0.0) * (Psi[sl_comp] ** 2), r[sl_comp]))
            D_full = float(np.max(np.abs(Psi[sl_full])))
            D_comp = float(np.max(np.abs(Psi[sl_comp])))
            r_pk = float(r[sl_full][np.argmax(dens)])
            full_Es.append(E_full)
            comp_Es.append(E_comp)
            comp_Ds.append(D_comp)
            print(f"    v1={v:.1f}: FULL [r_AH,5.5] E={E_full:.4e}, max|Psi|={D_full:.4e} (r_pk={r_pk:.2f}) | "
                  f"COMPACT [r_AH,{r_star}] E={E_comp:.4e}, max|Psi|={D_comp:.4e}")
            next_i += 1
    assert full_Es[-1] > 0.9 * full_Es[0], "Full-slice outgoing radiation energy must remain O(1)"
    assert comp_Es[-1] < 1e-6 * comp_Es[0] and comp_Ds[-1] < 1e-3, "Compact inner segment must decay rapidly"

    # 5B: Fixed-delay two-pulse Choptuik evolutions (NUMERICAL EVIDENCE ONLY; reports M_AH at v=4, not final Bondi mass)
    print("  [5B: Fixed-delay two-pulse Choptuik runs — NUMERICAL EVIDENCE ONLY, reporting M_AH(v=4) on r<=3.2, NOT final Bondi mass]")
    sub_pure = evolve_twopulse(p_star - 1e-6, A_ext=0.0, v_end=1.4)
    sub_060 = evolve_twopulse(p_star - 1e-6, A_ext=0.060, v_end=4.0)
    sub_065 = evolve_twopulse(p_star - 1e-6, A_ext=0.065, v_end=4.0)
    print(f"    Subcritical core (p_*-1e-6): pure bh={sub_pure['bh']}, +A_ext=0.060 bh={sub_060['bh']}, "
          f"+A_ext=0.065 bh={sub_065['bh']} (secondary BH M_AH(v=4)={sub_065.get('M_AH', 0):.4e})")
    assert (not sub_pure["bh"]) and (not sub_060["bh"]) and sub_065["bh"]

    dps = [1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8]
    M_core_list, M_two_list = [], []
    print("    Supercritical sweep p = p_* + dp (M_AH_core at v=2.2 vs M_AH_twopulse at v=4.0, A_ext=0.060, r|h_r|=11.7):")
    for dp in dps:
        r0 = evolve_twopulse(p_star + dp, A_ext=0.0, v_end=2.2)
        r1 = evolve_twopulse(p_star + dp, A_ext=0.060, v_end=4.0)
        assert r0["bh"] and r1["bh"]
        M_c, M_t = r0["M_AH"], r1["M_AH"]
        M_core_list.append(M_c)
        M_two_list.append(M_t)
        print(f"      dp={dp:.0e}: M_AH_core(v=2.2)={M_c:.4e}, M_AH_two(v=4.0)={M_t:.4e}, ratio={M_t/M_c:7.4f}")

    # Late-time finite-v drift check at dp=1e-8 (v=4.0 vs v=4.5)
    r1_late = evolve_twopulse(p_star + 1e-8, A_ext=0.060, v_end=4.5)
    rel_drift = abs(r1_late["M_AH"] - M_two_list[-1]) / M_two_list[-1]
    print(f"    Finite-v check at dp=1e-8: M_AH_two(v=4.5)={r1_late['M_AH']:.4e} (rel. change from v=4.0: {rel_drift:.2e})")

    gamma_fit = float(np.polyfit(np.log(dps[:5]), np.log(M_core_list[:5]), 1)[0])
    peak_ratio = max(mt / mc for mc, mt in zip(M_core_list, M_two_list))
    final_ratio = M_two_list[-1] / M_core_list[-1]
    print(f"    Pure-core slope gamma_eff (dp in [1e-3,1e-7]) = {gamma_fit:.4f}")
    print(f"    Finite-time M_AH(v=4) amplification peaks at {peak_ratio:.2f}x (dp=1e-6) and drops to {final_ratio:.4f}x (dp=1e-8)")
    assert 0.34 < gamma_fit < 0.43
    assert peak_ratio > 8.0 and final_ratio < 1.20 and rel_drift < 1e-3


if __name__ == "__main__":
    t_start = time.time()
    suite_1_pde_identities()
    suite_2_analytical_constants()
    suite_3_nonlinear_scattering()
    suite_4_near_horizon_asymptotics()
    suite_5_cor2_domain_and_twopulse_numerics()
    print(f"\nALL 5 VERIFICATION SUITES PASSED in {time.time() - t_start:.1f}s!")
