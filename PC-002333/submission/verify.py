#!/usr/bin/env python3
"""Self-contained verification suite for PC-002333 (PC-2333):
Transverse phase coherence of an ultradilute self-bound dipolar stripe liquid.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Deterministic fixed seeds; target wall-clock runtime < 2 minutes.
"""
import os
# Prevent BLAS thread oversubscription inside ProcessPoolExecutor workers
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import eigvals_banded, eig_banded
from scipy.interpolate import CubicSpline, RectBivariateSpline
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import erfc, erf, kn, kv, gamma as sp_gamma


# ==============================================================================
# MODULE 1: Exact Two-Body Bound-State Threshold C_{h,2}(theta) & Dimer Energies
# ==============================================================================

def solve_two_body_ground(theta, Ch, M=6, Nr=500, rmin=0.09, rmax=40.0, neumann=False, return_vec=False):
    """Solve 2D relative Hamiltonian H_rel = -nabla^2 + (1 - 3 sin^2(theta) cos^2(phi))/r^3 + Ch^12/r^12
    in the even-even (cos(2m phi)) parity sector using exact symmetric log-grid FD + banded solver.
    When neumann=True, enforces zero radial derivative dpsi/dr = 0 at rmax so E_0 crosses zero at the
    exact 2D zero-energy bound-state threshold (a_0 -> inf) without O(1/rmax^2) box confinement shift."""
    umax = np.log(rmax / rmin)
    u = np.linspace(0.0, umax, Nr + 2)[1:-1]
    du = u[1] - u[0]
    r = rmin * np.exp(u)
    inv_r2 = 1.0 / (r * r)
    s2 = np.sin(theta) ** 2
    V_iso = 1.0 / (r ** 3) + (Ch ** 12) / (r ** 12)
    V_ani = -3.0 * s2 / (r ** 3)

    N_tot = Nr * M
    ab = np.zeros((M + 1, N_tot))
    diag_fac = np.full(Nr, 2.0 / (du * du))
    if neumann:
        # Removing the last boundary link (psi_{Nr} - psi_{Nr-1})^2/du^2 enforces psi_{Nr} = psi_{Nr-1} (dpsi/dr = 0)
        diag_fac[-1] = 1.0 / (du * du)
    for m in range(M):
        ab[0, m::M] = (diag_fac + (2 * m) ** 2) * inv_r2 + V_iso + 0.5 * V_ani
    if M > 1:
        ab[1, 0::M] = (0.5 / np.sqrt(2.0)) * V_ani
        for m in range(1, M - 1):
            ab[1, m::M] = 0.25 * V_ani
    rad_off = -1.0 / (du * du * r[:-1] * r[1:])
    for m in range(M):
        ab[M, m:(Nr - 1) * M:M] = rad_off

    if not return_vec:
        ev = eigvals_banded(ab, lower=True, select='i', select_range=(0, 0))
        return float(ev[0])
    ev, vec = eig_banded(ab, lower=True, select='i', select_range=(0, 0))
    return float(ev[0]), u, r, vec[:, 0].reshape(Nr, M)


def run_module_1():
    print("=" * 78)
    print("MODULE 1: Two-Body Bound-State Threshold C_{h,2}(theta) and Dimer Energies")
    print("=" * 78)
    gamma_e = 0.5772156649015329
    a0_exact = np.exp(2.0 * gamma_e)
    r_test = np.geomspace(0.05, 50.0, 2000)
    u_t = np.log(r_test); du_t = u_t[1] - u_t[0]
    psi_ex = kn(0, 2.0 / np.sqrt(r_test))
    res_ode = -(psi_ex[2:] - 2.0 * psi_ex[1:-1] + psi_ex[:-2]) / (du_t ** 2 * r_test[1:-1] ** 2) + psi_ex[1:-1] / (r_test[1:-1] ** 3)
    rel_ode_err = np.max(np.abs(res_ode[50:-50])) / np.max(np.abs(psi_ex[50:-50] / r_test[50:-50] ** 3))
    print(f"Pure-dipole exact K_0(2/sqrt(r)) ODE residual: {rel_ode_err:.2e} (exact a_0/r_0 = e^(2*gamma) = {a0_exact:.6f})")
    assert rel_ode_err < 1e-4

    print("\nTwo-body bound-state threshold C_{h,2}(theta)/r_0 (cf. Staudinger et al. 2023 Fig. 6 gas-liquid boundary):")
    staudinger_ref = {1.00: 0.289, 1.04: 0.333, 1.06: 0.354, 1.08: 0.376, 1.11: 0.407}
    ch2_vals = {}
    for th in [1.00, 1.04, 1.06, 1.08, 1.11]:
        ch_c = brentq(lambda ch: solve_two_body_ground(th, ch, M=6, Nr=600, rmin=0.09, rmax=1e4, neumann=True), 0.20, 0.50, xtol=1e-5)
        ch2_vals[th] = ch_c
        print(f"  theta = {th:.2f} rad ({np.degrees(th):5.1f} deg): C_{{h,2}}/r_0 = {ch_c:.5f}  (Staudinger Fig. 6 ~{staudinger_ref[th]:.3f})")
        assert abs(ch_c - staudinger_ref[th]) < 0.004

    print("\nDimer ground-state energy E_2 and per-particle energy E_2/2 at C_h = 0.33 r_0 (rmax=1e4):")
    dimer_E2 = {}
    for th in [1.06, 1.08, 1.10, 1.12, 1.14, 1.16, 1.20]:
        e2 = solve_two_body_ground(th, 0.33, M=6, Nr=800, rmin=0.09, rmax=1e4, neumann=False)
        dimer_E2[th] = e2
        print(f"  theta = {th:.2f}: E_2 = {e2:+.6e} E_0,  E_2/2 = {0.5*e2:+.6e} E_0")
    assert dimer_E2[1.08] < 0.0 and abs(dimer_E2[1.08] - (-8.03e-7)) < 2e-7
    assert dimer_E2[1.20] < -0.044
    return ch2_vals, dimer_E2


# ==============================================================================
# MODULE 2: Exact Inter-Stripe Analytic Theorems (Fourier Positivity, Staggered
#           Chains, Luttinger van der Waals Closed Form, Finite-Width Hartree)
# ==============================================================================

def V_tilde_analytic(kx, b, theta, Ch=0.33):
    """Exact longitudinal Fourier transform int_{-inf}^{inf} e^{-i kx x} V(x, b) dx."""
    c2 = np.cos(theta) ** 2
    s2 = np.sin(theta) ** 2
    z = abs(kx) * b
    if z < 1e-10:
        v_dd = 2.0 * c2 / (b ** 2)
        v_core = (63.0 * np.pi / 256.0) * (Ch ** 12) / (b ** 11)
    else:
        v_dd = (2.0 / (b ** 2)) * (c2 * z * kn(1, z) + s2 * (z ** 2) * kn(0, z))
        v_core = (2.0 * np.sqrt(np.pi) * (Ch ** 12) / sp_gamma(6.0)) * ((abs(kx) / (2.0 * b)) ** 5.5) * kv(5.5, z)
    return float(v_dd + v_core)


def run_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: Analytic Inter-Stripe Interaction Theorems")
    print("=" * 78)
    # 2a. Verify Longitudinal Fourier Positivity Theorem against direct numerical quadrature
    max_rel_err = 0.0
    for th in [0.80, 1.08, 1.25, 1.45]:
        s2 = np.sin(th) ** 2
        for b in [1.5, 4.0]:
            for kx in [0.0, 0.3, 1.2, 3.0]:
                ana = V_tilde_analytic(kx, b, th, Ch=0.33)
                assert ana > 0.0
                def integrand_base(x):
                    r2 = x * x + b * b
                    return 2.0 * ((1.0 - 3.0 * s2 * x * x / r2) / (r2 ** 1.5) + (0.33 ** 12) / (r2 ** 6))
                if kx == 0.0:
                    num, _ = quad(integrand_base, 0.0, np.inf, limit=300, epsabs=1e-13, epsrel=1e-11)
                else:
                    num, _ = quad(integrand_base, 0.0, np.inf, weight='cos', wvar=kx, limit=300, epsabs=1e-13, epsrel=1e-11)
                rel = abs(ana - num) / max(abs(ana), 1e-12)
                max_rel_err = max(max_rel_err, rel)
    print(f"Longitudinal Fourier Positivity Theorem V_tilde(k_x, b) > 0 verified vs scipy.quad:")
    print(f"  Max relative error across 32 (theta, b, k_x) test points: {max_rel_err:.2e}")
    assert max_rel_err < 1e-7

    # 2b. Exact Staggered-Chain Repulsion Threshold (b/a)_c(theta)
    def F_staggered(u, theta):
        c2 = np.cos(theta) ** 2; s2 = np.sin(theta) ** 2
        val = c2
        for m in range(1, 45):
            z = 2.0 * np.pi * m * u
            if z > 100.0:
                break
            val += 2.0 * ((-1) ** m) * (c2 * z * kn(1, z) + s2 * (z ** 2) * kn(0, z))
        return val

    print("\nExact staggered periodic-chain repulsion threshold (b/a)_c(theta) (dipolar part > 0 for all b/a > (b/a)_c):")
    uc_108 = None
    for th in [0.70, 0.90, 1.08, 1.12, 1.20, 1.30, 1.45]:
        uc = brentq(lambda u: F_staggered(u, th), 0.05, 5.0)
        if abs(th - 1.08) < 1e-9:
            uc_108 = uc
        z_st = 2.0 * np.pi * 23.4  # Staudinger lambda=11.70, a=1/nu=0.5
        bragg = 2.0 * (np.cos(th) ** 2 * z_st * kn(1, z_st) + np.sin(th) ** 2 * z_st ** 2 * kn(0, z_st)) / (np.cos(th) ** 2)
        print(f"  theta={th:.2f} rad: (b/a)_c = {uc:.5f}  |  |m=1|/m=0 at b/a=23.4: {bragg:.2e}")
    assert abs(uc_108 - 0.70140) < 1e-4

    # 2c. Exact Closed-Form Luttinger-Liquid Inter-Stripe van der Waals Integral
    print("\nExact Luttinger-liquid van der Waals integral I_vdW(theta) = 2/3 + (2/5) sin^4(theta):")
    max_vdw_err = 0.0
    for th in [0.80, 1.08, 1.12, 1.20, 1.40]:
        I_num, _ = quad(lambda z: z * (np.cos(th) ** 2 * z * kn(1, z) + np.sin(th) ** 2 * z ** 2 * kn(0, z)) ** 2, 0.0, np.inf)
        I_ex = 2.0 / 3.0 + 0.4 * (np.sin(th) ** 4)
        err = abs(I_num - I_ex)
        max_vdw_err = max(max_vdw_err, err)
        print(f"  theta={th:.2f}: quad = {I_num:.12f}, exact = {I_ex:.12f} (diff={err:.2e})")
    assert max_vdw_err < 1e-10

    th = 1.08; nu = 2.0; d_st = 11.70
    c_H = (np.pi ** 2 / 3.0) * (np.cos(th) ** 2) * nu
    I_108 = 2.0 / 3.0 + 0.4 * (np.sin(th) ** 4)
    print(f"\nHartree (+c_H/d^2) vs Luttinger vdW (-c_vdW/d^6) at theta=1.08, nu=2.0 (c_H = {c_H:.6f}):")
    for K in [2.0, 5.0, 10.0, 20.0]:
        c_vdw = (np.pi ** 2 / 1890.0) * I_108 * (K ** 3) / (nu ** 2)
        ratio = (c_vdw / (d_st ** 6)) / (c_H / (d_st ** 2))
        d_cross = (c_vdw / c_H) ** 0.25
        print(f"  K={K:4.1f}: c_vdW={c_vdw:9.5f}, |vdW|=H at d_x={d_cross:.2f} r_0, |vdW|/H at d=11.70: {ratio:.3e}")
        assert ratio < 5e-4

    # 2d. Finite-width Hartree expansion check (at equilibrated single-stripe width sigma_y = 3.0 r_0)
    sigma_y = 3.00
    c4 = (2.0 * np.pi ** 4 / 15.0) * (np.cos(th) ** 2) * nu * (sigma_y ** 2)
    print(f"\nFinite-width Hartree expansion (theta=1.08, nu=2.0, sigma_y={sigma_y:.2f} r_0):")
    for d in [10.0, 12.0, 16.0, 20.0, 24.0]:
        eH2 = c_H / (d ** 2)
        eH4 = eH2 + c4 / (d ** 4)
        print(f"  d={d:4.1f}: leading c_H/d^2 = +{eH2:.5f} E_0,  with O(d^-4) width corr = +{eH4:.5f} E_0")


# ==============================================================================
# EXACT 2D DIPOLAR EWALD & 1D PERIODIC IMAGE POTENTIAL + ANISOTROPIC JASTROW
# ==============================================================================

def ewald_2d_image_raw(x, y, Lx, Ly, theta, alpha=None, n_real=7, n_recip=20):
    """Exact vectorized 2D dipolar Ewald image potential sum_{m != 0} v_dd(r + m.L)."""
    s2 = np.sin(theta) ** 2
    c2 = np.cos(theta) ** 2
    if alpha is None:
        alpha = 2.0 / np.sqrt(Lx * Ly)
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    val = np.zeros_like(x)

    r2 = x * x + y * y
    r = np.sqrt(r2)
    zero_mask = r < 1e-10
    r_s = np.where(zero_mask, 1.0, r)
    r2_s = np.where(zero_mask, 1.0, r2)
    ar = alpha * r_s
    small = ar < 1e-3
    g_ratio = np.where(
        small,
        (2.0 / np.sqrt(np.pi)) * (-2.0 / 3.0 + 0.4 * ar ** 2 - (1.0 / 7.0) * ar ** 4) * (alpha ** 3),
        (-erf(ar) + (2.0 / np.sqrt(np.pi)) * ar * np.exp(-ar * ar)) / (r2_s * r_s),
    )
    cphi2 = np.where(zero_mask, 0.0, (x * x) / r2_s)
    m0_term = (1.0 - 3.0 * s2 * cphi2) * g_ratio - s2 * (4.0 * alpha ** 3 / np.sqrt(np.pi)) * cphi2 * np.exp(-ar * ar)
    m0_term = np.where(zero_mask, -4.0 * alpha ** 3 / (3.0 * np.sqrt(np.pi)), m0_term)
    val += m0_term

    nr_x = max(n_real, int(np.ceil(7.0 / (alpha * Lx))) + 1)
    nr_y = max(n_real, int(np.ceil(7.0 / (alpha * Ly))) + 1)
    for mx in range(-nr_x, nr_x + 1):
        for my in range(-nr_y, nr_y + 1):
            if mx == 0 and my == 0:
                continue
            xm = x + mx * Lx
            ym = y + my * Ly
            r2m = xm * xm + ym * ym
            rm = np.sqrt(r2m)
            arm = alpha * rm
            if np.min(arm) > 6.8:
                continue
            em = np.exp(-arm * arm)
            c2m = (xm * xm) / r2m
            val += ((1.0 - 3.0 * s2 * c2m) / (r2m * rm)) * (erfc(arm) + (2.0 / np.sqrt(np.pi)) * arm * em) \
                   - s2 * (4.0 * alpha ** 3 / np.sqrt(np.pi)) * c2m * em

    area = Lx * Ly
    val += (2.0 * np.pi / area) * c2 * (2.0 * alpha / np.sqrt(np.pi))
    nk_x = max(n_recip, int(np.ceil(6.8 * 2.0 * alpha * Lx / (2.0 * np.pi))) + 1)
    nk_y = max(n_recip, int(np.ceil(6.8 * 2.0 * alpha * Ly / (2.0 * np.pi))) + 1)
    for nx in range(-nk_x, nk_x + 1):
        for ny in range(-nk_y, nk_y + 1):
            if nx == 0 and ny == 0:
                continue
            kx = 2.0 * np.pi * nx / Lx
            ky = 2.0 * np.pi * ny / Ly
            k2 = kx * kx + ky * ky
            k = np.sqrt(k2)
            ka = k / (2.0 * alpha)
            if ka > 6.8:
                continue
            fk = c2 * (2.0 * alpha / np.sqrt(np.pi)) * np.exp(-ka * ka) + ((s2 * kx * kx - c2 * k2) / k) * erfc(ka)
            val += (2.0 * np.pi / area) * fk * np.cos(kx * x + ky * y)
    return val


def image_1d_raw(x, y, Lx, theta, M_dir=12):
    """Exact 1D periodic x-image sum with analytic antiderivative tail."""
    s2 = np.sin(theta) ** 2
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    val = np.zeros_like(x)
    for m in range(1, M_dir + 1):
        for sgn in (-1.0, 1.0):
            xm = x + sgn * m * Lx
            r2 = xm * xm + y * y
            val += (1.0 - 3.0 * s2 * (xm * xm / r2)) / (r2 * np.sqrt(r2))
    for sgn in (-1.0, 1.0):
        a = (M_dir + 0.5) * Lx + sgn * x
        r2a = a * a + y * y
        ra = np.sqrt(r2a)
        ua = a / ra
        val += (1.0 - s2 * (1.0 + ua + ua * ua)) / (ra * (ra + a)) / Lx
    return val


class PeriodicImageTable:
    """Fast C^3 spline table for exact 2D dipolar Ewald (or 1D x-periodic) image potential."""
    def __init__(self, Lx, Ly, theta, Ch, n_grid=36):
        self.Lx = Lx; self.Ly = Ly; self.theta = theta; self.Ch = Ch; self.Ch12 = Ch ** 12
        if Lx is not None and Ly is not None:
            self.mode = '2D'
            gx = np.linspace(0.0, 0.5 * Lx, n_grid)
            gy = np.linspace(0.0, 0.5 * Ly, n_grid)
            X, Y = np.meshgrid(gx, gy, indexing='ij')
            V = ewald_2d_image_raw(X, Y, Lx, Ly, theta)
            for mx in (-1, 0, 1):
                for my in (-1, 0, 1):
                    if mx == 0 and my == 0:
                        continue
                    r2m = (X + mx * Lx) ** 2 + (Y + my * Ly) ** 2
                    V += self.Ch12 / (r2m ** 6)
            self.v_self = float(V[0, 0])
            self.spl = RectBivariateSpline(gx, gy, V, kx=3, ky=3)
        elif Lx is not None and Ly is None:
            self.mode = '1D'
            gx = np.linspace(0.0, 0.5 * Lx, n_grid)
            self.ymax = 40.0
            gy = np.linspace(0.0, self.ymax, 64)
            X, Y = np.meshgrid(gx, gy, indexing='ij')
            V = image_1d_raw(X, Y, Lx, theta, M_dir=12)
            for mx in (-1, 1):
                r2m = (X + mx * Lx) ** 2 + Y ** 2
                V += self.Ch12 / (r2m ** 6)
            self.v_self = float(V[0, 0])
            self.spl = RectBivariateSpline(gx, gy, V, kx=3, ky=3)
        else:
            self.mode = '0D'; self.v_self = 0.0

    def eval_img(self, dx, dy):
        if self.mode == '0D':
            return np.zeros_like(dx)
        ax = np.abs(dx); ay = np.abs(dy)
        if self.mode == '2D':
            return self.spl.ev(ax, ay)
        return self.spl.ev(ax, np.minimum(ay, self.ymax))


class FastAnisoJastrow:
    """Exact-2-body-cusp anisotropic pair Jastrow factor matched with C^2 quintic switch at R_m."""
    def __init__(self, theta, Ch, R_m=1.7, M=6, Nr=500, rmin=0.09, rmax_2b=40.0, n_seg=256):
        self.theta = theta; self.Ch = Ch; self.R_m = R_m; self.M = M
        _, _, r_grid, g = solve_two_body_ground(theta, Ch, M=M, Nr=Nr, rmin=rmin, rmax=rmax_2b, return_vec=True)
        u_grid = np.log(r_grid)
        f = g / r_grid[:, None]
        idx1 = np.argmin(np.abs(r_grid - 1.0))
        if f[idx1, 0] < 0.0:
            f = -f
        c = np.zeros_like(f)
        c[:, 0] = f[:, 0] / np.sqrt(2.0 * np.pi)
        for m in range(1, M):
            c[:, m] = f[:, m] / np.sqrt(np.pi)
        idx_m = np.argmin(np.abs(r_grid - R_m))
        c /= c[idx_m, 0]

        R_in = min(0.50 * R_m, 1.2)
        u_in = np.log(R_in); u_Rm = np.log(R_m)
        t = np.clip((u_grid - u_in) / (u_Rm - u_in), 0.0, 1.0)
        sw = 1.0 - 10.0 * t ** 3 + 15.0 * t ** 4 - 6.0 * t ** 5
        c_mod = np.zeros_like(c)
        c_mod[:, 0] = 1.0 + sw * (c[:, 0] - 1.0)
        for m in range(1, M):
            c_mod[:, m] = sw * c[:, m]

        self.u_min = float(u_grid[0]); self.u_max = float(u_Rm)
        self.du = (self.u_max - self.u_min) / n_seg
        self.inv_du = 1.0 / self.du; self.n_seg = n_seg
        u_tab = np.linspace(self.u_min, self.u_max, n_seg + 1)
        self.coef = np.zeros((4, n_seg, M))
        for m in range(M):
            sp_o = CubicSpline(u_grid, c_mod[:, m])
            sp_t = CubicSpline(u_tab, sp_o(u_tab))
            self.coef[:, :, m] = sp_t.c

    def eval_pairs(self, dx, dy):
        r2 = dx * dx + dy * dy
        r = np.sqrt(np.maximum(r2, 1e-24))
        active = r < self.R_m
        log_f = np.zeros_like(dx)
        gx = np.zeros_like(dx)
        gy = np.zeros_like(dx)
        lap_f_over_f = np.zeros_like(dx)
        if not np.any(active):
            return log_f, gx, gy, lap_f_over_f

        xa = dx[active]; ya = dy[active]; r2a = r2[active]; ra = r[active]
        ua = np.clip(np.log(ra), self.u_min, self.u_max - 1e-12)
        pos = (ua - self.u_min) * self.inv_du
        idx = np.minimum(pos.astype(np.int64), self.n_seg - 1)
        dt = (pos - idx) * self.du

        c3 = self.coef[0, idx, :]; c2 = self.coef[1, idx, :]
        c1 = self.coef[2, idx, :]; c0 = self.coef[3, idx, :]
        dt_c = dt[:, None]
        val = ((c3 * dt_c + c2) * dt_c + c1) * dt_c + c0
        d1 = (3.0 * c3 * dt_c + 2.0 * c2) * dt_c + c1
        d2 = 6.0 * c3 * dt_c + 2.0 * c2

        inv_r2 = 1.0 / r2a
        c2p = (xa * xa - ya * ya) * inv_r2
        s2p = (2.0 * xa * ya) * inv_r2
        f_val = val[:, 0].copy(); fu = d1[:, 0].copy(); fuu = d2[:, 0].copy()
        fphi = np.zeros_like(ua); fpp = np.zeros_like(ua)
        cm, sm = c2p, s2p
        for m in range(1, self.M):
            if m > 1:
                cm, sm = cm * c2p - sm * s2p, sm * c2p + cm * s2p
            twom = 2.0 * m
            vm = val[:, m]
            f_val += vm * cm
            fu += d1[:, m] * cm
            fuu += d2[:, m] * cm
            fphi -= twom * vm * sm
            fpp -= (twom * twom) * vm * cm

        f_safe = np.maximum(f_val, 1e-30)
        log_f[active] = np.log(f_safe)
        gx[active] = ((xa * fu - ya * fphi) * inv_r2) / f_safe
        gy[active] = ((ya * fu + xa * fphi) * inv_r2) / f_safe
        lap_f_over_f[active] = ((fuu + fpp) * inv_r2) / f_safe
        return log_f, gx, gy, lap_f_over_f


def eval_ewald(R, jas, img_tab, theta, Ch, Lx=None, Ly=None,
               alpha_y=0.0, eta_s=0.0, Q_s=0.0, eps_pin=0.0, Q_pin=0.0, iu=None, ju=None):
    """Evaluate log_psi, drift F = grad log_psi, and local energy per particle E_L/N."""
    W, N, _ = R.shape
    s2 = np.sin(theta) ** 2; Ch12 = Ch ** 12
    if iu is None and N > 1:
        iu, ju = np.triu_indices(N, k=1)

    if jas is not None and N > 1:
        dx = R[:, iu, 0] - R[:, ju, 0]
        dy = R[:, iu, 1] - R[:, ju, 1]
        if Lx is not None:
            dx -= Lx * np.round(dx / Lx)
        if Ly is not None:
            dy -= Ly * np.round(dy / Ly)
        log_f, g_fx, g_fy, lap_f_f = jas.eval_pairs(dx, dy)
        gx_T = np.zeros((N, W)); gy_T = np.zeros((N, W))
        np.add.at(gx_T, iu, g_fx.T); np.add.at(gx_T, ju, -g_fx.T)
        np.add.at(gy_T, iu, g_fy.T); np.add.at(gy_T, ju, -g_fy.T)
        grad_x = gx_T.T; grad_y = gy_T.T
        lap_pair = 2.0 * np.sum(lap_f_f - (g_fx ** 2 + g_fy ** 2), axis=1)
        log_pair = np.sum(log_f, axis=1)
        r2 = dx * dx + dy * dy
        v_bare = (1.0 - 3.0 * s2 * (dx * dx / r2)) / (r2 * np.sqrt(r2)) + Ch12 / (r2 ** 6)
        v_img = img_tab.eval_img(dx, dy) if img_tab is not None else 0.0
        e_pot = np.sum(v_bare + v_img, axis=1) + 0.5 * N * (img_tab.v_self if img_tab is not None else 0.0)
    else:
        grad_x = np.zeros((W, N)); grad_y = np.zeros((W, N))
        lap_pair = np.zeros(W); log_pair = np.zeros(W); e_pot = np.zeros(W)

    log_1b = np.zeros(W); lap_1b = np.zeros(W)
    if alpha_y > 0.0:
        y_rel = R[:, :, 1] - R[:, :, 1].mean(axis=1, keepdims=True)
        log_1b += -0.5 * alpha_y * np.sum(y_rel ** 2, axis=1)
        grad_y += -alpha_y * y_rel
        lap_1b += -alpha_y * (N - 1.0)
    if eta_s != 0.0:
        cQ = np.cos(Q_s * R[:, :, 1]); sQ = np.sin(Q_s * R[:, :, 1])
        log_1b += eta_s * np.sum(cQ, axis=1)
        grad_y += -eta_s * Q_s * sQ
        lap_1b += -eta_s * (Q_s ** 2) * np.sum(cQ, axis=1)
    if eps_pin != 0.0:
        e_pot += -eps_pin * np.sum(np.cos(Q_pin * R[:, :, 1]), axis=1)

    log_psi = log_1b + log_pair
    e_kin = -0.5 * (lap_pair + lap_1b + np.sum(grad_x ** 2 + grad_y ** 2, axis=1))
    F = np.stack([grad_x, grad_y], axis=-1)
    return log_psi, F, (e_kin + e_pot) / N


def init_stripe_config(W, N, Lx, Ly, M_stripes, sy=0.55, seed=0):
    rng = np.random.default_rng(seed)
    R = np.zeros((W, N, 2))
    per = N // M_stripes
    d = Ly / M_stripes
    for s in range(M_stripes):
        i0, i1 = s * per, (s + 1) * per
        R[:, i0:i1, 0] = (((np.arange(per) + 0.5) * Lx / per)[None, :] + rng.uniform(-0.1, 0.1, (W, per))) % Lx
        R[:, i0:i1, 1] = (s * d + rng.normal(0.0, sy, (W, per))) % Ly
    return R


# ==============================================================================
# MODULE 3: Ewald Accuracy, Local-Energy FD Audit, and 1D Mathieu Validation
# ==============================================================================

def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: Ewald Kernel, Local-Energy FD Audit, and 1D Mathieu Benchmark")
    print("=" * 78)
    # 3a. 2D Dipolar Ewald alpha-independence and 2D -> 1D (Ly -> inf) consistency
    v_a1 = float(ewald_2d_image_raw(1.3, 2.1, 6.0, 12.0, 1.08, alpha=0.25))
    v_a2 = float(ewald_2d_image_raw(1.3, 2.1, 6.0, 12.0, 1.08, alpha=0.45))
    v_a3 = float(ewald_2d_image_raw(1.3, 2.1, 6.0, 12.0, 1.08, alpha=0.70))
    alpha_spread = max(abs(v_a1 - v_a2), abs(v_a2 - v_a3))
    print(f"2D Ewald alpha-independence (alpha=0.25,0.45,0.70): spread = {alpha_spread:.2e}")
    assert alpha_spread < 1e-13

    # Direct 2D-to-1D (Ly -> inf) consistency + spline table accuracy on Lx=6, Ly=24
    v2d_raw = float(ewald_2d_image_raw(2.0, 1.5, 6.0, 100.0, 1.08))
    v1d_raw = float(image_1d_raw(2.0, 1.5, 6.0, 1.08))
    diff_100 = v2d_raw - v1d_raw
    tail_exact = 2.0 * (np.cos(1.08) ** 2) * (np.pi ** 2 / 6.0) * 2.0 / (6.0 * 100.0 ** 2)
    print(f"2D (Ly=100) - 1D kernel diff: {diff_100:+.6e} vs exact Hartree tail +{tail_exact:.6e}")
    assert abs(diff_100 - tail_exact) / tail_exact < 2e-2
    tab2d_chk = PeriodicImageTable(6.0, 24.0, 1.08, 0.33)
    spl_err = abs(float(tab2d_chk.eval_img(np.array([1.7]), np.array([3.3]))[0])
                  - float(ewald_2d_image_raw(1.7, 3.3, 6.0, 24.0, 1.08)))
    print(f"2D Ewald spline interpolation error (Lx=6, Ly=24): {spl_err:.2e}")
    assert spl_err < 1e-6

    # 3b. Finite-difference audit of FastAnisoJastrow + eval_ewald on N=6
    N = 6; Lx = 5.0; Ly = 10.0; Q = 2.0 * np.pi / 5.0
    jas = FastAnisoJastrow(1.08, 0.33, R_m=1.7, M=6)
    itab = PeriodicImageTable(Lx, Ly, 1.08, 0.33)
    rng = np.random.default_rng(7)
    R = np.zeros((1, N, 2))
    R[0, :, 0] = np.linspace(0.4, 4.4, N)
    R[0, :, 1] = np.array([0.1, 0.4, -0.3, 5.2, 4.8, 5.4]) % Ly
    lp0, F0, el0 = eval_ewald(R, jas, itab, 1.08, 0.33, Lx, Ly, eta_s=0.4, Q_s=Q, eps_pin=0.01, Q_pin=Q)
    eps = 1e-5
    F_fd = np.zeros_like(F0); lap_fd = 0.0
    for i in range(N):
        for c in range(2):
            Rp = R.copy(); Rp[0, i, c] += eps
            Rm = R.copy(); Rm[0, i, c] -= eps
            lpp, _, _ = eval_ewald(Rp, jas, itab, 1.08, 0.33, Lx, Ly, eta_s=0.4, Q_s=Q, eps_pin=0.01, Q_pin=Q)
            lpm, _, _ = eval_ewald(Rm, jas, itab, 1.08, 0.33, Lx, Ly, eta_s=0.4, Q_s=Q, eps_pin=0.01, Q_pin=Q)
            F_fd[0, i, c] = (lpp[0] - lpm[0]) / (2.0 * eps)
            lap_fd += (lpp[0] - 2.0 * lp0[0] + lpm[0]) / (eps * eps)
    iu, ju = np.triu_indices(N, k=1)
    dx = R[0, iu, 0] - R[0, ju, 0]; dx -= Lx * np.round(dx / Lx)
    dy = R[0, iu, 1] - R[0, ju, 1]; dy -= Ly * np.round(dy / Ly)
    r2 = dx * dx + dy * dy
    v_tot = np.sum((1.0 - 3.0 * np.sin(1.08) ** 2 * dx * dx / r2) / (r2 ** 1.5) + 0.33 ** 12 / (r2 ** 6) + itab.eval_img(dx, dy)) + 0.5 * N * itab.v_self - 0.01 * np.sum(np.cos(Q * R[0, :, 1]))
    el_fd = (-0.5 * (lap_fd + np.sum(F_fd ** 2)) + v_tot) / N
    g_err = float(np.max(np.abs(F0 - F_fd)))
    e_err = abs(float(el0[0]) - float(el_fd))
    print(f"N=6 FD audit of eval_ewald: max|grad err| = {g_err:.2e}, |E_L/N err| = {e_err:.2e}")
    assert g_err < 1e-8 and e_err < 1e-4

    # 3c. Exact 1D Mathieu validation of forward-walked Leggett bound & pinned ZKC f_perp
    d_m = 6.0; Q_m = 2.0 * np.pi / d_m
    ns = np.arange(-20, 21)
    print("\n1D Mathieu benchmark (d=6.0, N=4 non-interacting bosons in -eps*cos(Qy)):")
    for eps_m in [0.25, 1.00]:
        def E_mathieu(q):
            H = np.diag(0.5 * (ns * Q_m + q) ** 2)
            for i in range(len(ns) - 1):
                H[i, i + 1] = H[i + 1, i] = -0.5 * eps_m
            return np.linalg.eigh(H)
        ev0, vec0 = E_mathieu(0.0)
        dq = 1e-4
        f_exact = float((E_mathieu(dq)[0][0] - 2.0 * ev0[0] + E_mathieu(-dq)[0][0]) / (dq * dq))
        # Exact ground-state density profile -> Leggett bound equals f_exact identically in 1D!
        y_g = np.linspace(0.0, d_m, 400, endpoint=False)
        psi_y = np.sum(vec0[:, 0][:, None] * np.exp(1j * (ns[:, None] * Q_m) * y_g[None, :]), axis=0)
        ny_ex = np.abs(psi_y) ** 2; ny_ex /= np.mean(ny_ex)
        f_leg_ex = float(1.0 / np.mean(1.0 / ny_ex))
        n1_val_ex = float(np.sum((vec0[:, 0] ** 2) * np.cos(ns * Q_m * 0.5 * d_m)))
        # Run short DMC with eta_s=0 and forward walking to validate our Leggett + ZKC estimators
        W = 600; Nm = 4; dt = 0.01; rng_m = np.random.default_rng(100 + int(100 * eps_m))
        Rm = rng_m.uniform(0.0, 2.0 * d_m, (W, Nm, 2))
        lp, F, el = eval_ewald(Rm, None, None, 1.08, 0.33, 6.0, 2.0 * d_m, eps_pin=eps_m, Q_pin=Q_m)
        E_ref = float(el.mean()) * Nm
        Ycm = np.zeros(W); Yref = np.zeros(W); tau_c = 0.0
        snap_R = None; snap_id = None; h_acc = []; cm_pts = []
        for it in range(4500):
            Wn = len(Rm)
            chi = rng_m.normal(0.0, np.sqrt(dt), Rm.shape)
            Rp = Rm + chi; Rp[:, :, 0] %= 6.0; Rp[:, :, 1] %= (2.0 * d_m)
            _, _, elp = eval_ewald(Rp, None, None, 1.08, 0.33, 6.0, 2.0 * d_m, eps_pin=eps_m, Q_pin=Q_m)
            if it >= 1000:
                Ycm += np.mean(chi[:, :, 1], axis=1); tau_c += dt
            w = np.exp(-dt * np.clip(0.5 * Nm * (el + elp) - E_ref, -4.0 / dt, 4.0 / dt))
            nc = np.clip(np.floor(w + rng_m.uniform(size=Wn)).astype(int), 0, 4)
            if nc.sum() == 0: nc[np.argmin(elp)] = W
            idx = np.repeat(np.arange(Wn), nc)
            if len(idx) > 2 * W: idx = rng_m.choice(idx, size=W, replace=False)
            Rm = Rp[idx]; el = elp[idx]; Ycm = Ycm[idx]; Yref = Yref[idx]
            if snap_id is not None: snap_id = snap_id[idx]
            E_ref = float(el.mean()) * Nm - (0.2 / dt) * np.log(len(Rm) / W)
            if it == 999:
                Yref = Ycm.copy(); tau_c = 0.0
            if it >= 1000:
                if (it - 999) % 50 == 0:
                    cm_pts.append((tau_c, float(Nm * np.mean((Ycm - Yref) ** 2))))
                if (it - 1000) % 350 == 0:
                    if snap_R is not None:
                        wd = np.bincount(snap_id, minlength=len(snap_R)).astype(float)
                        if wd.sum() > 0:
                            yf = (snap_R[:, :, 1] + 0.5 * d_m) % d_m - 0.5 * d_m
                            hp, _ = np.histogram(yf.ravel(), bins=24, range=(-0.5 * d_m, 0.5 * d_m), weights=np.repeat(wd, Nm), density=True)
                            h_acc.append(hp)
                    snap_R = Rm.copy(); snap_id = np.arange(len(Rm))
        h_m = np.mean(h_acc, axis=0); nb = 1.0 / d_m
        f_leg_dmc = float(1.0 / np.mean(nb / np.maximum(h_m, 1e-12)))
        cm_a = np.array(cm_pts); k0 = len(cm_a) // 3
        f_zkc_dmc = float(np.polyfit(cm_a[k0:, 0], cm_a[k0:, 1], 1)[0])
        print(f"  eps={eps_m:.2f}: exact f_perp={f_exact:.4f} (Leggett={f_leg_ex:.4f}, n1(d/2)={n1_val_ex:.4f}) | DMC f_Leg={f_leg_dmc:.4f}, ZKC f_perp={f_zkc_dmc:.4f}")
        assert abs(f_exact - f_leg_ex) < 1e-4
        assert abs(f_leg_dmc - f_exact) < 0.05


# ==============================================================================
# UNIFIED WORKER FOR MODULES 4, 5, AND 6 (VMC, EWALD-DMC, PINNED COHERENCE/IMS)
# ==============================================================================

def compute_ims_fast(R, w_desc, Lx, Ly, M_stripes, theta, Ch, img_tab, tab_1d, w_list, phase_align=False):
    W, N, _ = R.shape
    d = Ly / M_stripes
    Q = 2.0 * np.pi * M_stripes / Ly
    s2 = np.sin(theta) ** 2; Ch12 = Ch ** 12
    iu, ju = np.triu_indices(N, k=1)
    wt = w_desc / np.sum(w_desc)

    dx = R[:, iu, 0] - R[:, ju, 0]; dx -= Lx * np.round(dx / Lx)
    dy = R[:, iu, 1] - R[:, ju, 1]; dy -= Ly * np.round(dy / Ly)
    r2 = dx * dx + dy * dy
    v_bare = (1.0 - 3.0 * s2 * (dx * dx / r2)) / (r2 * np.sqrt(r2)) + Ch12 / (r2 ** 6)
    v_img = img_tab.eval_img(dx, dy)
    v_pair_tot = v_bare + v_img
    dv_img_cross = v_img - tab_1d.eval_img(dx, dy)
    dv_self_cross = 0.5 * (img_tab.v_self - tab_1d.v_self)

    if phase_align:
        rhoQ = np.sum(np.exp(-1j * Q * R[:, :, 1]), axis=1)
        y_all = (R[:, :, 1] + (np.angle(rhoQ) / Q)[:, None]) % Ly
    else:
        y_all = R[:, :, 1] % Ly

    j_near = np.round(y_all / d).astype(int) % M_stripes
    y_loc = (y_all - j_near * d + 0.5 * d) % d - 0.5 * d
    res = {}
    for w in w_list:
        core_half = 0.5 * (d - w)
        u2 = np.zeros((W, N, M_stripes))
        for j in range(M_stripes):
            dist = np.abs((y_all - j * d + 0.5 * Ly) % Ly - 0.5 * Ly)
            t = np.clip((dist - core_half) / w, 0.0, 1.0)
            u2[:, :, j] = np.where(dist <= core_half, 1.0, np.where(dist < core_half + w, np.cos(0.5 * np.pi * t) ** 2, 0.0))
        eta_w = float(np.sum(wt * np.mean((np.abs(y_loc) > core_half).astype(float), axis=1)))
        K_cut = (np.pi ** 2 / (8.0 * w * w)) * eta_w
        same_lbl = np.sum(u2[:, iu, :] * u2[:, ju, :], axis=2)
        B_w = (np.sum((1.0 - same_lbl) * v_pair_tot + same_lbl * dv_img_cross, axis=1) / N) + dv_self_cross
        B_val = float(np.sum(wt * B_w))
        res[w] = {'eta': eta_w, 'K_cut': K_cut, 'B': B_val, 'ims_rhs': B_val - K_cut}
    return res


def eval_mixed_obdm_y(R, jas, Lx, Ly, d):
    """Evaluate mixed DMC OBDM ratio <Psi_T(r_i + dy e_y)/Psi_T(r_i)> at dy=d/2 and dy=d (eta_s=0)."""
    W, N, _ = R.shape
    eye = np.eye(N, dtype=bool)[None, :, :]
    dx = R[:, :, None, 0] - R[:, None, :, 0]; dx -= Lx * np.round(dx / Lx)
    dy = R[:, :, None, 1] - R[:, None, :, 1]; dy -= Ly * np.round(dy / Ly)
    dx_s = np.where(eye, 1e6, dx); dy_s = np.where(eye, 1e6, dy)
    lf0, _, _, _ = jas.eval_pairs(dx_s.reshape(W, -1), dy_s.reshape(W, -1))
    s0 = np.sum(np.where(eye, 0.0, lf0.reshape(W, N, N)), axis=2)
    out = []
    for ds in (0.5 * d, d):
        dyn = dy + ds; dyn -= Ly * np.round(dyn / Ly)
        lf1, _, _, _ = jas.eval_pairs(dx_s.reshape(W, -1), np.where(eye, 1e6, dyn).reshape(W, -1))
        s1 = np.sum(np.where(eye, 0.0, lf1.reshape(W, N, N)), axis=2)
        out.append(float(np.mean(np.exp(np.clip(s1 - s0, -50.0, 30.0)))))
    return out[0], out[1]


def run_qmc_task(task):
    kind = task['kind']
    seed = task['seed']
    rng = np.random.default_rng(seed)

    if kind == 'vmc_1str':
        th, Ch, N, nu, ay, Rm = task['theta'], task['Ch'], task['N'], task['nu'], task['ay'], task['Rm']
        Lx = N / nu; W = task['W']; n_th, n_me = task['n_th'], task['n_me']
        jas = FastAnisoJastrow(th, Ch, R_m=min(Rm, 0.46 * Lx), M=6)
        itab = PeriodicImageTable(Lx, None, th, Ch)
        iu, ju = np.triu_indices(N, k=1)
        R = np.zeros((W, N, 2))
        R[:, :, 0] = (((np.arange(N) + 0.5) * Lx / N)[None, :] + rng.uniform(-0.1, 0.1, (W, N))) % Lx
        R[:, :, 1] = rng.normal(0.0, 0.5, (W, N))
        lp, _, el = eval_ewald(R, jas, itab, th, Ch, Lx, None, alpha_y=ay, iu=iu, ju=ju)
        step = 0.15; vals = []; yrms = []
        for it in range(n_th + n_me):
            Rp = R + rng.normal(0.0, step, R.shape)
            Rp[:, :, 0] %= Lx
            Rp[:, :, 1] -= np.mean(Rp[:, :, 1], axis=1, keepdims=True)
            lpp, _, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, None, alpha_y=ay, iu=iu, ju=ju)
            acc = np.log(rng.uniform(size=W)) < 2.0 * (lpp - lp)
            R[acc] = Rp[acc]; lp[acc] = lpp[acc]; el[acc] = elp[acc]
            if it < n_th // 2:
                ar = float(np.mean(acc))
                if ar < 0.35: step *= 0.92
                elif ar > 0.55: step *= 1.08
            if it >= n_th and it % 2 == 0:
                vals.append(float(np.mean(el)))
                if it % 20 == 0:
                    yrms.append(float(np.sqrt(np.mean(R[:, :, 1] ** 2))))
        bs = np.array([b.mean() for b in np.array_split(vals, 12)])
        return {'tag': task['tag'], 'kind': kind, 'theta': th, 'Ch': Ch, 'nu': nu,
                'e': float(bs.mean()), 'se': float(bs.std() / np.sqrt(len(bs))), 'y_rms': float(np.mean(yrms))}

    if kind == 'dmc_energy':
        th, Ch, N, Lx, Ly = task['theta'], task['Ch'], task['N'], task['Lx'], task['Ly']
        ay = task.get('ay', 0.0); M_s = task.get('M_s', None); sy_init = task.get('sy', 1.8)
        dt = task['dt']; n_th = task['n_th']; n_me = task['n_me']; Wt = task['W']; Rm = task['Rm']
        Lmin = min([L for L in (Lx, Ly) if L is not None])
        jas = FastAnisoJastrow(th, Ch, R_m=min(Rm, 0.46 * Lmin), M=6)
        itab = PeriodicImageTable(Lx, Ly, th, Ch)
        iu, ju = np.triu_indices(N, k=1)
        if M_s is not None and Ly is not None:
            R = init_stripe_config(Wt, N, Lx, Ly, M_s, sy=min(sy_init, 0.35 * (Ly / M_s)), seed=seed + 1000)
        elif Ly is not None:
            nx = max(1, int(np.round(np.sqrt(N * Lx / Ly)))); ny = int(np.ceil(N / nx))
            pts = [[(ix + 0.5) * Lx / nx, (iy + 0.5) * Ly / ny] for ix in range(nx) for iy in range(ny)][:N]
            R = np.array(pts)[None, :, :] + rng.uniform(-0.1, 0.1, (Wt, N, 2))
            R[:, :, 0] %= Lx; R[:, :, 1] %= Ly
        else:
            R = np.zeros((Wt, N, 2))
            R[:, :, 0] = (((np.arange(N) + 0.5) * Lx / N)[None, :] + rng.uniform(-0.1, 0.1, (Wt, N))) % Lx
            R[:, :, 1] = rng.normal(0.0, sy_init, (Wt, N))

        lp, F, el = eval_ewald(R, jas, itab, th, Ch, Lx, Ly, alpha_y=ay, iu=iu, ju=ju)
        for _ in range(150):
            Rp = R + rng.normal(0.0, 0.14, R.shape)
            Rp[:, :, 0] %= Lx
            if Ly is not None: Rp[:, :, 1] %= Ly
            lpp, Fp, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, Ly, alpha_y=ay, iu=iu, ju=ju)
            acc = np.log(rng.uniform(size=len(R))) < 2.0 * (lpp - lp)
            R[acc] = Rp[acc]; lp[acc] = lpp[acc]; F[acc] = Fp[acc]; el[acc] = elp[acc]
        y_init_post = float(np.sqrt(np.mean((R[:, :, 1] - R[:, :, 1].mean(1, keepdims=True)) ** 2))) if Ly is None else 0.0

        E_ref = float(el.mean()) * N; sqdt = np.sqrt(dt); es = []; accs = []; yrs = []
        for it in range(n_th + n_me):
            W = len(R)
            Fn = np.sqrt(np.sum(F ** 2, axis=-1, keepdims=True))
            Fc = np.where(Fn > 25.0, F * (25.0 / np.maximum(Fn, 1e-12)), F)
            Rp = R + Fc * dt + rng.normal(0.0, sqdt, R.shape)
            Rp[:, :, 0] %= Lx
            if Ly is not None: Rp[:, :, 1] %= Ly
            lpp, Fp, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, Ly, alpha_y=ay, iu=iu, ju=ju)
            Fpn = np.sqrt(np.sum(Fp ** 2, axis=-1, keepdims=True))
            Fpc = np.where(Fpn > 25.0, Fp * (25.0 / np.maximum(Fpn, 1e-12)), Fp)
            dR = Rp - R
            dR[:, :, 0] -= Lx * np.round(dR[:, :, 0] / Lx)
            if Ly is not None: dR[:, :, 1] -= Ly * np.round(dR[:, :, 1] / Ly)
            la = 2.0 * (lpp - lp) - np.sum((-dR - Fpc * dt) ** 2, axis=(1, 2)) / (2.0 * dt) + np.sum((dR - Fc * dt) ** 2, axis=(1, 2)) / (2.0 * dt)
            acc = np.log(rng.uniform(size=W)) < la; ar = float(acc.mean())
            elo = el.copy()
            R[acc] = Rp[acc]; lp[acc] = lpp[acc]; F[acc] = Fp[acc]; el[acc] = elp[acc]
            dte = dt * ar
            ec = np.clip(0.5 * N * (elo + el) - E_ref, -4.0 / max(dte, 1e-6), 4.0 / max(dte, 1e-6))
            nc = np.clip(np.floor(np.exp(-dte * ec) + rng.uniform(size=W)).astype(int), 0, 4)
            if nc.sum() == 0: nc[np.argmin(el)] = Wt
            idx = np.repeat(np.arange(W), nc)
            if len(idx) > 2 * Wt: idx = rng.choice(idx, size=Wt, replace=False)
            R = R[idx]; lp = lp[idx]; F = F[idx]; el = el[idx]
            E_ref = float(el.mean()) * N - (0.2 / max(dte, 1e-5)) * np.log(len(R) / Wt)
            if it >= n_th:
                es.append(float(el.mean())); accs.append(ar)
                if Ly is None and it % 20 == 0:
                    yr = R[:, :, 1] - np.mean(R[:, :, 1], axis=1, keepdims=True)
                    yrs.append(float(np.sqrt(np.mean(yr ** 2))))
        bs = np.array([b.mean() for b in np.array_split(es, 10)])
        return {'tag': task['tag'], 'kind': kind, 'e': float(bs.mean()), 'se': float(bs.std() / np.sqrt(10)),
                'acc': float(np.mean(accs)), 'y_rms': float(np.mean(yrs)) if yrs else 0.0, 'y_init': y_init_post}

    if kind == 'dmc_pinned':
        d, N, M_s, Lx, eps_p = task['d'], task['N'], task['M_s'], task['Lx'], task['eps']
        th, Ch = 1.08, 0.33; Ly = M_s * d; Q = 2.0 * np.pi * M_s / Ly
        dt, n_th, n_me, Wt = task['dt'], task['n_th'], task['n_me'], task['W']
        sy_init = task.get('sy', 2.0)
        jas = FastAnisoJastrow(th, Ch, R_m=1.7, M=6)
        itab = PeriodicImageTable(Lx, Ly, th, Ch)
        tab1 = PeriodicImageTable(Lx, None, th, Ch)
        iu, ju = np.triu_indices(N, k=1)
        if sy_init is None:
            R = np.zeros((Wt, N, 2))
            R[:, :, 0] = rng.uniform(0.0, Lx, (Wt, N))
            R[:, :, 1] = rng.uniform(0.0, Ly, (Wt, N))
        else:
            R = init_stripe_config(Wt, N, Lx, Ly, M_s, sy=min(sy_init, 0.35 * d), seed=seed + 2000)
        lp, F, el = eval_ewald(R, jas, itab, th, Ch, Lx, Ly, eta_s=0.0, eps_pin=eps_p, Q_pin=Q, iu=iu, ju=ju)
        for _ in range(120):
            Rp = R + rng.normal(0.0, 0.14, R.shape); Rp[:, :, 0] %= Lx; Rp[:, :, 1] %= Ly
            lpp, Fp, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, Ly, eta_s=0.0, eps_pin=eps_p, Q_pin=Q, iu=iu, ju=ju)
            acc = np.log(rng.uniform(size=len(R))) < 2.0 * (lpp - lp)
            R[acc] = Rp[acc]; lp[acc] = lpp[acc]; F[acc] = Fp[acc]; el[acc] = elp[acc]
        E_ref = float(el.mean()) * N; sqdt = np.sqrt(dt)
        fw_steps = 200; snap_R = None; snap_id = None
        hl_l = []; hr_l = []; Sq_l = []; cQ_l = []; es = []; mix_obdm = []
        w_list = [0.2 * d, 0.3 * d, 0.4 * d]
        ims_l = {w: [] for w in w_list}
        for it in range(n_th + n_me):
            W = len(R)
            Fn = np.sqrt(np.sum(F ** 2, axis=-1, keepdims=True))
            Fc = np.where(Fn > 25.0, F * (25.0 / np.maximum(Fn, 1e-12)), F)
            Rp = R + Fc * dt + rng.normal(0.0, sqdt, R.shape); Rp[:, :, 0] %= Lx; Rp[:, :, 1] %= Ly
            lpp, Fp, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, Ly, eta_s=0.0, eps_pin=eps_p, Q_pin=Q, iu=iu, ju=ju)
            Fpn = np.sqrt(np.sum(Fp ** 2, axis=-1, keepdims=True))
            Fpc = np.where(Fpn > 25.0, Fp * (25.0 / np.maximum(Fpn, 1e-12)), Fp)
            dR = Rp - R; dR[:, :, 0] -= Lx * np.round(dR[:, :, 0] / Lx); dR[:, :, 1] -= Ly * np.round(dR[:, :, 1] / Ly)
            la = 2.0 * (lpp - lp) - np.sum((-dR - Fpc * dt) ** 2, axis=(1, 2)) / (2.0 * dt) + np.sum((dR - Fc * dt) ** 2, axis=(1, 2)) / (2.0 * dt)
            acc = np.log(rng.uniform(size=W)) < la; ar = float(acc.mean())
            elo = el.copy()
            R[acc] = Rp[acc]; lp[acc] = lpp[acc]; F[acc] = Fp[acc]; el[acc] = elp[acc]
            dte = dt * ar
            ec = np.clip(0.5 * N * (elo + el) - E_ref, -4.0 / max(dte, 1e-6), 4.0 / max(dte, 1e-6))
            nc = np.clip(np.floor(np.exp(-dte * ec) + rng.uniform(size=W)).astype(int), 0, 4)
            if nc.sum() == 0: nc[np.argmin(el)] = Wt
            idx = np.repeat(np.arange(W), nc)
            if len(idx) > 2 * Wt: idx = rng.choice(idx, size=Wt, replace=False)
            R = R[idx]; lp = lp[idx]; F = F[idx]; el = el[idx]
            if snap_id is not None: snap_id = snap_id[idx]
            E_ref = float(el.mean()) * N - (0.2 / max(dte, 1e-5)) * np.log(len(R) / Wt)
            if it >= n_th:
                es.append(float(el.mean()))
                if (it - n_th) % fw_steps == 0:
                    if snap_R is not None:
                        wd = np.bincount(snap_id, minlength=len(snap_R)).astype(float)
                        if wd.sum() > 0:
                            wt = wd / wd.sum()
                            rhoQ = np.sum(np.exp(-1j * Q * snap_R[:, :, 1]), axis=1)
                            Sq_l.append(float(np.sum(wt * (np.abs(rhoQ) ** 2)) / N))
                            cQ_l.append(float(np.sum(wt * np.mean(np.cos(Q * snap_R[:, :, 1]), axis=1))))
                            yf = (snap_R[:, :, 1] + 0.5 * d) % d - 0.5 * d
                            hl, _ = np.histogram(yf.ravel(), bins=24, range=(-0.5 * d, 0.5 * d), weights=np.repeat(wd, N), density=True)
                            hl_l.append(hl)
                            yr = (snap_R[:, :, 1] + (np.angle(rhoQ) / Q)[:, None] + 0.5 * d) % d - 0.5 * d
                            hr, _ = np.histogram(yr.ravel(), bins=24, range=(-0.5 * d, 0.5 * d), weights=np.repeat(wd, N), density=True)
                            hr_l.append(hr)
                            il = compute_ims_fast(snap_R, wd, Lx, Ly, M_s, th, Ch, itab, tab1, w_list, False)
                            for wv in w_list:
                                ims_l[wv].append(il[wv])
                    snap_R = R.copy(); snap_id = np.arange(len(R))
                if it == n_th + n_me - 1 and d >= 20.0:
                    mix_obdm.append(eval_mixed_obdm_y(R[:min(80, len(R))], jas, Lx, Ly, d))
        eb = np.array([b.mean() for b in np.array_split(es, 10)])
        hl = np.mean(hl_l, axis=0); hr = np.mean(hr_l, axis=0); nb = 1.0 / d
        f_leg_lab = float(1.0 / np.mean(nb / np.maximum(hl, 1e-12))) if hl.min() > 1e-8 else 0.0
        f_leg_rel = float(1.0 / np.mean(nb / np.maximum(hr, 1e-12))) if hr.min() > 1e-8 else 0.0
        cs_val = float(np.mean(np.sqrt(np.maximum(hr, 0.0) * np.maximum(np.roll(hr, 12), 0.0)) / nb))
        bw = max(w_list, key=lambda wv: np.mean([x['ims_rhs'] for x in ims_l[wv]]))
        return {
            'tag': task['tag'], 'kind': kind, 'd': d, 'eps': eps_p,
            'e_tot': float(eb.mean()), 'se': float(eb.std() / np.sqrt(10)),
            'e_unpin': float(eb.mean()) + eps_p * float(np.mean(cQ_l)),
            'Sq': float(np.mean(Sq_l)), 'cosQ': float(np.mean(cQ_l)),
            'nmin_lab': float(hl.min() / nb), 'f_leg_lab': f_leg_lab,
            'nmin_rel': float(hr.min() / nb), 'f_leg_rel': f_leg_rel, 'cs_val': cs_val,
            'ims_w_over_d': bw / d,
            'ims_B': float(np.mean([x['B'] for x in ims_l[bw]])),
            'ims_eta': float(np.mean([x['eta'] for x in ims_l[bw]])),
            'ims_K': float(np.mean([x['K_cut'] for x in ims_l[bw]])),
            'ims_rhs': float(np.mean([x['ims_rhs'] for x in ims_l[bw]])),
            'mix_obdm': mix_obdm[0] if mix_obdm else None,
        }


def main():
    t_start = time.time()
    print("PC-002333 Verification Suite — Exact Analytical Bounds + Ewald VMC/DMC Checks")
    print(f"CPU count available: {os.cpu_count()}")

    ch2_vals, dimer_E2 = run_module_1()
    run_module_2()
    run_module_3()

    # Build unified parallel job list for Modules 4, 5, and 6
    tasks = []
    # Module 4: Rigorous Rayleigh-Ritz pure VMC upper bounds (isolated 1D stripe, N=24)
    vmc_specs = [
        ("VMC Ch=0.33 th=1.06", 1.06, 0.33, 24, 1.4, 0.002, 2.2, 401),
        ("VMC Ch=0.33 th=1.08", 1.08, 0.33, 24, 1.5, 0.001, 1.8, 402),
        ("VMC Ch=0.33 th=1.10", 1.10, 0.33, 24, 1.5, 0.001, 1.6, 403),
        ("VMC Ch=0.33 th=1.12", 1.12, 0.33, 24, 1.8, 0.001, 1.4, 404),
        ("VMC Ch=0.33 th=1.14", 1.14, 0.33, 24, 2.0, 0.001, 1.2, 405),
        ("VMC Ch=0.29 th=1.06", 1.06, 0.29, 24, 1.6, 0.001, 1.3, 406),
    ]
    for tag, th, ch, N, nu, ay, Rm, sd in vmc_specs:
        tasks.append({'kind': 'vmc_1str', 'tag': tag, 'theta': th, 'Ch': ch, 'N': N, 'nu': nu,
                      'ay': ay, 'Rm': Rm, 'W': 160, 'n_th': 300, 'n_me': 550, 'seed': sd})

    # Module 5: Exact-Ewald DMC — (a) Periodic array e(d) vs isolated stripe at theta=1.08, Ch=0.33, nu=2.0, N=16, Lx=8.0
    # Initialized near equilibrium stripe width sy=2.0 with tau_th = 3.0 to remove narrow-start transients!
    for idx_d, d in enumerate([4.0, 6.0, 8.0, 12.0, 16.0, 24.0]):
        tasks.append({'kind': 'dmc_energy', 'tag': f'ARR d={d:4.1f}', 'theta': 1.08, 'Ch': 0.33,
                      'N': 16, 'Lx': 8.0, 'Ly': d, 'M_s': 1, 'sy': 2.0, 'dt': 0.0025, 'n_th': 1200, 'n_me': 1200,
                      'W': 140, 'Rm': 1.7, 'seed': 500 + idx_d})
    # Isolated 1-stripe at same Lx=8.0: dt=0.0025 and dt=0.0010 convergence audit!
    tasks.append({'kind': 'dmc_energy', 'tag': 'ARR d= inf (sy=2.0, dt=0.0025)', 'theta': 1.08, 'Ch': 0.33,
                  'N': 16, 'Lx': 8.0, 'Ly': None, 'ay': 0.001, 'sy': 2.0, 'dt': 0.0025, 'n_th': 1200, 'n_me': 1200,
                  'W': 140, 'Rm': 1.7, 'seed': 510})
    tasks.append({'kind': 'dmc_energy', 'tag': 'ARR d= inf (sy=2.0, dt=0.0010)', 'theta': 1.08, 'Ch': 0.33,
                  'N': 16, 'Lx': 8.0, 'Ly': None, 'ay': 0.001, 'sy': 2.0, 'dt': 0.0010, 'n_th': 1800, 'n_me': 1400,
                  'W': 140, 'Rm': 1.7, 'seed': 511})
    # Two-sided contraction check at theta=1.12 (deep stripe): wide start sy=3.0 contracts rapidly inward!
    tasks.append({'kind': 'dmc_energy', 'tag': 'CONTR th1.12 wide (sy=3.0)', 'theta': 1.12, 'Ch': 0.33,
                  'N': 16, 'Lx': 6.4, 'Ly': None, 'ay': 0.001, 'sy': 3.0, 'dt': 0.0015, 'n_th': 1200, 'n_me': 1200,
                  'W': 140, 'Rm': 1.5, 'seed': 512})

    # Module 5b: Isolated single stripe vs 2D homogeneous bulk across phase diagram (Ch=0.33 & Ch=0.29)
    pd_specs = [
        # (tag_prefix, theta, Ch, nu_1str, rho_2d, dt, Rm, sy1)
        ("Ch0.33 th1.06", 1.06, 0.33, 1.4, 0.150, 0.0025, 1.7, 2.2),
        ("Ch0.33 th1.08", 1.08, 0.33, 2.0, 0.202, 0.0025, 1.7, 2.0),
        ("Ch0.33 th1.12", 1.12, 0.33, 2.5, 0.413, 0.0015, 1.5, 1.3),
        ("Ch0.33 th1.14", 1.14, 0.33, 2.5, 0.530, 0.0012, 1.4, 1.2),
        ("Ch0.33 th1.18", 1.18, 0.33, 3.0, 0.850, 0.0010, 1.2, 1.0),
        ("Ch0.33 th1.24", 1.24, 0.33, 3.8, 1.350, 0.0008, 1.0, 0.9),
        ("Ch0.29 th1.06", 1.06, 0.29, 2.0, 0.300, 0.0015, 1.4, 1.2),
    ]
    for k, (pfx, th, ch, nu1, rho2, dt_k, rm_k, sy1) in enumerate(pd_specs):
        N_p = 16
        L_sq = np.sqrt(N_p / rho2)
        tasks.append({'kind': 'dmc_energy', 'tag': f'PD {pfx} 1-str', 'theta': th, 'Ch': ch,
                      'N': N_p, 'Lx': N_p / nu1, 'Ly': None, 'ay': 0.001, 'sy': sy1, 'dt': dt_k,
                      'n_th': 1100, 'n_me': 1100, 'W': 140, 'Rm': rm_k, 'seed': 600 + 2 * k})
        tasks.append({'kind': 'dmc_energy', 'tag': f'PD {pfx} 2D-hom', 'theta': th, 'Ch': ch,
                      'N': N_p, 'Lx': L_sq, 'Ly': L_sq, 'dt': dt_k,
                      'n_th': 1100, 'n_me': 1100, 'W': 140, 'Rm': rm_k, 'seed': 601 + 2 * k})

    # Module 6: Unbiased (eta_s=0) equilibrated pinned-frame pure density, Leggett, CS-OBDM, and IMS (#9964)
    # Initialized at sy=2.0 (with uniform starts at d=12, 16 to verify lower energy of stripes!) and tau_th = 3.0!
    pin_specs = [
        (6.0,  0.010, 2.0,  701),
        (8.0,  0.010, 2.0,  702),
        (10.0, 0.010, 2.0,  703),
        (12.0, 0.010, 2.0,  704),
        (12.0, 0.010, None, 714),
        (12.0, 0.003, 2.0,  705),
        (16.0, 0.010, 2.0,  706),
        (16.0, 0.010, None, 716),
        (16.0, 0.003, 2.0,  707),
        (20.0, 0.010, 2.0,  708),
        (24.0, 0.010, 2.0,  709),
    ]
    for d_v, ep_v, sy_v, sd in pin_specs:
        lbl_init = "uni" if sy_v is None else "str"
        tasks.append({'kind': 'dmc_pinned', 'tag': f'PIN d={d_v:4.1f} eps={ep_v:.3f} [{lbl_init}]',
                      'd': d_v, 'N': 24, 'M_s': 2, 'Lx': 6.0, 'eps': ep_v, 'sy': sy_v,
                      'dt': 0.0025, 'n_th': 1100, 'n_me': 1100, 'W': 120, 'seed': sd})

    n_workers = min(len(tasks), max(1, os.cpu_count() or 1))
    print(f"\nExecuting {len(tasks)} deterministic VMC/DMC jobs across {n_workers} workers...")
    t_qmc = time.time()
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        results = list(ex.map(run_qmc_task, tasks))
    by_tag = {r['tag']: r for r in results}
    print(f"QMC pool completed in {time.time() - t_qmc:.1f}s")

    # Report & assert Module 4
    print("\n" + "=" * 78)
    print("MODULE 4: Rigorous Pure VMC Rayleigh-Ritz Upper Bounds (Isolated 1D Stripe, N=24)")
    print("=" * 78)
    for tag, th, ch, N, nu, ay, Rm, _ in vmc_specs:
        r = by_tag[tag]
        print(f"  {tag} (nu={nu:.1f}): e_VMC = {r['e']:+.5f} +/- {r['se']:.5f} E_0  (y_rms={r['y_rms']:.2f} r_0)")
        assert r['e'] + 3.0 * r['se'] < 0.0, f"Expected strict negative bound for {tag}"
    # Verify single-stripe VMC upper bound at theta=1.08 is >10^4x deeper than exact dimer E_2/2!
    ratio_dim = abs(by_tag["VMC Ch=0.33 th=1.08"]['e']) / abs(0.5 * dimer_E2[1.08])
    print(f"  At theta=1.08, Ch=0.33: |e_1str^VMC| / |E_2/2| = {ratio_dim:.1e} (> 10^4x deeper than dimer!)")
    assert ratio_dim > 1e4

    # Report & assert Module 5
    print("\n" + "=" * 78)
    print("MODULE 5: Ewald-DMC Stability — Multi-Stripe Array vs Isolated Stripe vs 2D Bulk")
    print("=" * 78)
    print("(a) Periodic stripe array e_array(d) vs isolated stripe d=inf (theta=1.08, Ch=0.33, nu=2.0, N=16, Lx=8.0):")
    arr_tags = [f'ARR d={d:4.1f}' for d in [4.0, 6.0, 8.0, 12.0, 16.0, 24.0]]
    e_inf_sy2 = by_tag['ARR d= inf (sy=2.0, dt=0.0025)']
    e_inf_dt = by_tag['ARR d= inf (sy=2.0, dt=0.0010)']
    e_contr = by_tag['CONTR th1.12 wide (sy=3.0)']
    for tg in arr_tags:
        r = by_tag[tg]
        print(f"  {tg}: e_DMC = {r['e']:+.5f} +/- {r['se']:.5f} E_0 (acc={r['acc']:.3f})")
    print(f"  ARR d= inf (sy=2.0, dt=0.0025): e_DMC = {e_inf_sy2['e']:+.5f} +/- {e_inf_sy2['se']:.5f} E_0 (y_rms: {e_inf_sy2['y_init']:.2f} -> {e_inf_sy2['y_rms']:.2f})")
    print(f"  ARR d= inf (sy=2.0, dt=0.0010): e_DMC = {e_inf_dt['e']:+.5f} +/- {e_inf_dt['se']:.5f} E_0 (y_rms: {e_inf_dt['y_init']:.2f} -> {e_inf_dt['y_rms']:.2f})")
    print(f"  Two-sided contraction (th=1.12, sy=3.0): e_DMC = {e_contr['e']:+.5f} +/- {e_contr['se']:.5f} E_0 (y_rms: {e_contr['y_init']:.2f} -> {e_contr['y_rms']:.2f})")
    # Assert monotonic destabilization at small d, contraction from wide sy=3.0 start at th=1.12, and dt consistency!
    assert by_tag['ARR d= 4.0']['e'] > by_tag['ARR d= 6.0']['e'] > by_tag['ARR d= 8.0']['e'] > e_inf_sy2['e']
    assert by_tag['ARR d=12.0']['e'] > e_inf_sy2['e']
    assert e_contr['y_rms'] < e_contr['y_init'] and e_contr['e'] < -0.20
    assert abs(e_inf_sy2['e'] - e_inf_dt['e']) < 3.0 * np.hypot(e_inf_sy2['se'], e_inf_dt['se']) + 0.008

    print("\n(b) Isolated 1D stripe vs 2D homogeneous bulk across Staudinger et al. (2023) phase diagram (N=16):")
    for pfx, th, ch, nu1, rho2, _, _, _ in pd_specs:
        r1 = by_tag[f'PD {pfx} 1-str']
        r2 = by_tag[f'PD {pfx} 2D-hom']
        de = r1['e'] - r2['e']
        se_de = np.hypot(r1['se'], r2['se'])
        print(f"  {pfx}: 1-str={r1['e']:+.5f}({int(round(r1['se']*1e5)):04d}) vs 2D-hom={r2['e']:+.5f}({int(round(r2['se']*1e5)):04d}) | Delta={de:+.5f}+/-{se_de:.5f}")
        if th <= 1.18:
            assert r1['e'] < r2['e'], f"Expected 1-stripe below 2D homogeneous bulk at {pfx}"

    # Report & assert Module 6
    print("\n" + "=" * 78)
    print("MODULE 6: Unbiased (eta_s=0) Equilibrated Pinned-Frame Leggett, CS-OBDM, IMS (#9964)")
    print("=" * 78)
    print("(theta=1.08, Ch=0.33, M=2 stripes, N=24, Lx=6.0 -> nu=2.0; ZERO one-body trial bias, tau_th=3.0!)")
    for d_v, ep_v, sy_v, _ in pin_specs:
        lbl_init = "uni" if sy_v is None else "str"
        r = by_tag[f'PIN d={d_v:4.1f} eps={ep_v:.3f} [{lbl_init}]']
        print(f"  d={d_v:4.1f} eps={ep_v:.3f} [{lbl_init}]: e_unpin={r['e_unpin']:+.5f} | S_p(Q)={r['Sq']:5.2f} <cosQ>={r['cosQ']:.3f}")
        print(f"     LAB nmin/n={r['nmin_lab']:.4f} f_Leg={r['f_leg_lab']:.4f} | REL nmin/n={r['nmin_rel']:.4f} f_Leg={r['f_leg_rel']:.4f} CS_n1(d/2)<={r['cs_val']:.4f}")
        print(f"     IMS(#9964, w/d={r['ims_w_over_d']:.1f}): B={r['ims_B']:+.5f}, eta={r['ims_eta']:.4f}, K_cut={r['ims_K']:.5f}, B-K_cut={r['ims_rhs']:+.5f}")
        if r['mix_obdm'] is not None:
            print(f"     Mixed-DMC OBDM bias diagnostic (eta_s=0): mixed n1(d/2)={r['mix_obdm'][0]:.3f}, mixed n1(d)={r['mix_obdm'][1]:.3f} vs CS_n1(d/2)<={r['cs_val']:.4f}!")
            assert r['mix_obdm'][0] > 0.7 and r['mix_obdm'][0] > 2.0 * r['cs_val']

    # Core assertions on Module 6:
    # 1. Stripe state beats uniform initialization in energy at d=12 and d=16 (density < rho_c)
    assert by_tag['PIN d=12.0 eps=0.010 [str]']['e_unpin'] < by_tag['PIN d=12.0 eps=0.010 [uni]']['e_unpin']
    assert by_tag['PIN d=16.0 eps=0.010 [str]']['e_unpin'] < by_tag['PIN d=16.0 eps=0.010 [uni]']['e_unpin']
    # 2. Spontaneous stripe order persists as eps drops 0.010 -> 0.003 at d=12 and d=16
    assert by_tag['PIN d=12.0 eps=0.003 [str]']['Sq'] > 2.5
    assert by_tag['PIN d=16.0 eps=0.003 [str]']['Sq'] > 5.0
    # 3. IMS (#9964) certificate B - K_cut > 0 for all d >= 16 r_0 even at full tau_th=4.5 equilibration
    for d_v, ep_v, sy_v, _ in pin_specs:
        if d_v >= 16.0 and sy_v is not None:
            assert by_tag[f'PIN d={d_v:4.1f} eps={ep_v:.3f} [str]']['ims_rhs'] > 0.0, f"Expected B-K_cut > 0 at d={d_v}"
    # 4. Leggett bound drops from coherent bridge at d=6,12 to vanishing at d=20,24
    assert by_tag['PIN d= 6.0 eps=0.010 [str]']['f_leg_lab'] > 0.85
    assert by_tag['PIN d=12.0 eps=0.010 [str]']['f_leg_lab'] > 0.40
    assert by_tag['PIN d=20.0 eps=0.010 [str]']['f_leg_lab'] < 0.10
    assert by_tag['PIN d=24.0 eps=0.010 [str]']['f_leg_lab'] < 0.01
    # 5. Pure DMC cross-strip energy B(d) matches exact finite-width Hartree expansion at d=20, 24 within 8%
    c_H = (np.pi ** 2 / 3.0) * (np.cos(1.08) ** 2) * 2.0
    c_4 = (2.0 * np.pi ** 4 / 15.0) * (np.cos(1.08) ** 2) * 2.0 * (3.0 ** 2)
    for d_v in [20.0, 24.0]:
        B_num = by_tag[f'PIN d={d_v:4.1f} eps=0.010 [str]']['ims_B']
        B_ana = c_H / (d_v ** 2) + c_4 / (d_v ** 4)
        assert abs(B_num - B_ana) / B_ana < 0.08, f"B mismatch at d={d_v}: num={B_num}, ana={B_ana}"

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
