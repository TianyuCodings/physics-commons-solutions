#!/usr/bin/env python3
"""Self-contained verification suite for PC-002333 (PC-2333):
Transverse phase coherence of an ultradilute self-bound dipolar stripe liquid.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Deterministic fixed seeds; matched-dt multi-seed Ewald-DMC + dual-start (uniform
and striped) long-equilibration coherence and IMS (#9964) verification.
"""
import os
# Prevent BLAS thread oversubscription inside forked ProcessPoolExecutor workers
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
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
    in the even-even (cos(2m phi)) parity sector using exact symmetric log-grid FD + banded solver."""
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
# MODULE 2: Exact Inter-Stripe Analytic Theorems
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
        z_st = 2.0 * np.pi * 23.4
        bragg = 2.0 * (np.cos(th) ** 2 * z_st * kn(1, z_st) + np.sin(th) ** 2 * z_st ** 2 * kn(0, z_st)) / (np.cos(th) ** 2)
        print(f"  theta={th:.2f} rad: (b/a)_c = {uc:.5f}  |  |m=1|/m=0 at b/a=23.4: {bragg:.2e}")
    assert abs(uc_108 - 0.70140) < 1e-4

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

    for label, th_w, nu_w, sy_w, ds_w in [
        ("theta=1.08, nu=2.0, sigma_y=3.60 r_0", 1.08, 2.0, 3.60, [12.0, 16.0, 20.0, 24.0, 30.0]),
        ("theta=1.12, nu=2.5, sigma_y=1.85 r_0", 1.12, 2.5, 1.85, [8.0, 12.0, 16.0]),
    ]:
        cH_w = (np.pi ** 2 / 3.0) * (np.cos(th_w) ** 2) * nu_w
        c4_w = (2.0 * np.pi ** 4 / 15.0) * (np.cos(th_w) ** 2) * nu_w * (sy_w ** 2)
        print(f"\nFinite-width Hartree expansion ({label}):")
        for dv in ds_w:
            eH2 = cH_w / (dv ** 2)
            eH4 = eH2 + c4_w / (dv ** 4)
            print(f"  d={dv:4.1f}: leading c_H/d^2 = +{eH2:.5f} E_0,  with O(d^-4) width corr = +{eH4:.5f} E_0")


# ==============================================================================
# EXACT 2D DIPOLAR EWALD / 1D IMAGE KERNEL + SMOOTH ANISOTROPIC JASTROW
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


class FastImageTable:
    """Fast vectorized bilinear lookup table built from exact 2D Ewald / 1D periodic splines."""
    def __init__(self, Lx, Ly, theta, Ch, n_coarse=36, nx=160, ny=160, ymax_1d=60.0):
        self.Lx = Lx; self.Ly = Ly; self.theta = theta; self.Ch = Ch; self.Ch12 = Ch ** 12
        self.nx = nx; self.ny = ny
        if Lx is not None and Ly is not None:
            self.mode = '2D'
            gx0 = np.linspace(0.0, 0.5 * Lx, n_coarse)
            gy0 = np.linspace(0.0, 0.5 * Ly, n_coarse)
            X0, Y0 = np.meshgrid(gx0, gy0, indexing='ij')
            V0 = ewald_2d_image_raw(X0, Y0, Lx, Ly, theta)
            for mx in (-1, 0, 1):
                for my in (-1, 0, 1):
                    if mx == 0 and my == 0:
                        continue
                    r2m = (X0 + mx * Lx) ** 2 + (Y0 + my * Ly) ** 2
                    V0 += self.Ch12 / (r2m ** 6)
            self.v_self = float(V0[0, 0])
            spl = RectBivariateSpline(gx0, gy0, V0, kx=3, ky=3)
            gx = np.linspace(0.0, 0.5 * Lx, nx)
            gy = np.linspace(0.0, 0.5 * Ly, ny)
            X, Y = np.meshgrid(gx, gy, indexing='ij')
            V = spl.ev(X, Y)
            self.inv_dx = (nx - 1) / (0.5 * Lx)
            self.inv_dy = (ny - 1) / (0.5 * Ly)
        elif Lx is not None and Ly is None:
            self.mode = '1D'
            gx0 = np.linspace(0.0, 0.5 * Lx, n_coarse)
            gy0 = np.linspace(0.0, ymax_1d, 72)
            X0, Y0 = np.meshgrid(gx0, gy0, indexing='ij')
            V0 = image_1d_raw(X0, Y0, Lx, theta, M_dir=12)
            for mx in (-1, 1):
                r2m = (X0 + mx * Lx) ** 2 + Y0 ** 2
                V0 += self.Ch12 / (r2m ** 6)
            self.v_self = float(V0[0, 0])
            spl = RectBivariateSpline(gx0, gy0, V0, kx=3, ky=3)
            gx = np.linspace(0.0, 0.5 * Lx, nx)
            gy = np.linspace(0.0, ymax_1d, ny)
            X, Y = np.meshgrid(gx, gy, indexing='ij')
            V = spl.ev(X, Y)
            self.inv_dx = (nx - 1) / (0.5 * Lx)
            self.inv_dy = (ny - 1) / ymax_1d
        else:
            self.mode = '0D'; self.v_self = 0.0
            V = np.zeros((2, 2)); self.inv_dx = 1.0; self.inv_dy = 1.0
        self.V_flat = np.ascontiguousarray(V, dtype=np.float64).ravel()

    def eval_img(self, dx, dy):
        if self.mode == '0D':
            return 0.0
        fx = np.abs(dx); fx *= self.inv_dx
        fy = np.abs(dy); fy *= self.inv_dy
        ix = fx.astype(np.intp); np.minimum(ix, self.nx - 2, out=ix)
        iy = fy.astype(np.intp); np.minimum(iy, self.ny - 2, out=iy)
        tx = fx; tx -= ix; np.minimum(tx, 1.0, out=tx)
        ty = fy; ty -= iy; np.minimum(ty, 1.0, out=ty)
        base = ix; base *= self.ny; base += iy
        V = self.V_flat
        omty = 1.0 - ty
        r0 = omty * V[base]; r0 += ty * V[base + 1]
        base += self.ny
        r1 = omty * V[base]; r1 += ty * V[base + 1]
        r0 *= (1.0 - tx); r1 *= tx; r0 += r1
        return r0


class SmoothAnisoJastrow:
    """Smooth exact-2-body-cusp anisotropic pair Jastrow with wide C^2 quintic switching window
    [0.50 R_m, R_m] (eliminating the r~0.94 local-energy spike of tight R_m=1.7 cutoffs)."""
    def __init__(self, theta, Ch, R_m=2.8, R_in_frac=0.50, M=4, Nr=500, rmin=0.09, rmax_2b=40.0, n_seg=512, pre_2b=None):
        self.theta = float(theta); self.Ch = float(Ch); self.R_m = float(R_m); self.M = int(M)
        self.Rm2 = self.R_m * self.R_m
        if pre_2b is not None:
            r_grid, g = pre_2b
        else:
            _, _, r_grid, g = solve_two_body_ground(theta, Ch, M=max(M, 6), Nr=Nr, rmin=rmin, rmax=rmax_2b, return_vec=True)
        u_grid = np.log(r_grid)
        f = g[:, :M] / r_grid[:, None]
        if f[np.argmin(np.abs(r_grid - 1.0)), 0] < 0.0:
            f = -f
        c = np.zeros_like(f)
        c[:, 0] = f[:, 0] / np.sqrt(2.0 * np.pi)
        for m in range(1, M):
            c[:, m] = f[:, m] / np.sqrt(np.pi)
        c /= c[np.argmin(np.abs(r_grid - R_m)), 0]

        R_in = R_in_frac * R_m
        t = np.clip((u_grid - np.log(R_in)) / (np.log(R_m) - np.log(R_in)), 0.0, 1.0)
        sw = 1.0 - 10.0 * t ** 3 + 15.0 * t ** 4 - 6.0 * t ** 5
        c_mod = np.zeros_like(c)
        c_mod[:, 0] = 1.0 + sw * (c[:, 0] - 1.0)
        for m in range(1, M):
            c_mod[:, m] = sw * c[:, m]

        self.u_min = float(u_grid[0]); self.u_max = float(np.log(R_m))
        self.du = (self.u_max - self.u_min) / n_seg
        self.inv_du = 1.0 / self.du; self.n_seg = int(n_seg)
        u_tab = np.linspace(self.u_min, self.u_max, n_seg + 1)
        self.c3 = np.empty((n_seg, M)); self.c2 = np.empty((n_seg, M))
        self.c1 = np.empty((n_seg, M)); self.c0 = np.empty((n_seg, M))
        for m in range(M):
            sp_o = CubicSpline(u_grid, c_mod[:, m])
            sp_t = CubicSpline(u_tab, sp_o(u_tab))
            self.c3[:, m] = sp_t.c[0]; self.c2[:, m] = sp_t.c[1]
            self.c1[:, m] = sp_t.c[2]; self.c0[:, m] = sp_t.c[3]
        self.c3T = tuple(np.ascontiguousarray(self.c3[:, m]) for m in range(M))
        self.c2T = tuple(np.ascontiguousarray(self.c2[:, m]) for m in range(M))
        self.c1T = tuple(np.ascontiguousarray(self.c1[:, m]) for m in range(M))
        self.c0T = tuple(np.ascontiguousarray(self.c0[:, m]) for m in range(M))

    def eval_pairs(self, dx, dy, r2):
        ord_k = 'F' if dx.flags.f_contiguous else 'C'
        shape = dx.shape
        dx_f = dx.ravel(order=ord_k); dy_f = dy.ravel(order=ord_k); r2_f = r2.ravel(order=ord_k)
        idx_act = np.flatnonzero(r2_f < self.Rm2)
        n = dx_f.size
        log_f = np.zeros(n, dtype=np.float64)
        gx = np.zeros(n, dtype=np.float64)
        gy = np.zeros(n, dtype=np.float64)
        lap_f_over_f = np.zeros(n, dtype=np.float64)
        if idx_act.size == 0:
            return (log_f.reshape(shape, order=ord_k), gx.reshape(shape, order=ord_k),
                    gy.reshape(shape, order=ord_k), lap_f_over_f.reshape(shape, order=ord_k))
        xa = dx_f[idx_act]; ya = dy_f[idx_act]; r2a = r2_f[idx_act]
        inv_r2 = 1.0 / r2a
        ua = np.maximum(r2a, 1e-24); np.log(ua, out=ua); ua *= 0.5
        np.clip(ua, self.u_min, self.u_max - 1e-12, out=ua)
        pos = ua; pos -= self.u_min; pos *= self.inv_du
        idx = pos.astype(np.intp); np.minimum(idx, self.n_seg - 1, out=idx)
        dt = pos; dt -= idx; dt *= self.du

        c3 = self.c3T[0][idx]; c2 = self.c2T[0][idx]; c1 = self.c1T[0][idx]; c0 = self.c0T[0][idx]
        f_val = ((c3 * dt + c2) * dt + c1) * dt + c0
        fu = (3.0 * c3 * dt + 2.0 * c2) * dt + c1
        fuu = 6.0 * c3 * dt + 2.0 * c2

        c2p = (xa * xa - ya * ya) * inv_r2
        s2p = (2.0 * xa * ya) * inv_r2
        fphi = np.zeros_like(dt); fpp = np.zeros_like(dt)
        cm = c2p; sm = s2p
        for m in range(1, self.M):
            if m > 1:
                cm, sm = cm * c2p - sm * s2p, sm * c2p + cm * s2p
            twom = 2.0 * m
            c3 = self.c3T[m][idx]; c2 = self.c2T[m][idx]; c1 = self.c1T[m][idx]; c0 = self.c0T[m][idx]
            vm = ((c3 * dt + c2) * dt + c1) * dt + c0
            d1m = (3.0 * c3 * dt + 2.0 * c2) * dt + c1
            d2m = 6.0 * c3 * dt + 2.0 * c2
            f_val += vm * cm
            fu += d1m * cm
            fuu += d2m * cm
            fphi -= twom * vm * sm
            fpp -= (twom * twom) * vm * cm

        f_safe = np.maximum(f_val, 1e-30)
        inv_f = 1.0 / f_safe
        log_f[idx_act] = np.log(f_safe)
        gx[idx_act] = ((xa * fu - ya * fphi) * inv_r2) * inv_f
        gy[idx_act] = ((ya * fu + xa * fphi) * inv_r2) * inv_f
        lap_f_over_f[idx_act] = ((fuu + fpp) * inv_r2) * inv_f
        return (log_f.reshape(shape, order=ord_k), gx.reshape(shape, order=ord_k),
                gy.reshape(shape, order=ord_k), lap_f_over_f.reshape(shape, order=ord_k))


def build_pair_inc(N):
    iu, ju = np.triu_indices(N, k=1)
    M_inc = np.zeros((N, len(iu)), dtype=np.float64)
    M_inc[iu, np.arange(len(iu))] = 1.0
    M_inc[ju, np.arange(len(iu))] = -1.0
    return iu, ju, np.ascontiguousarray(M_inc.T)


def eval_ewald(R, jas, img_tab, theta, Ch, Lx=None, Ly=None,
               alpha_y=0.0, kappa_y=0.0, ay_soft=2.5,
               eta_s=0.0, Q_s=0.0, eps_pin=0.0, Q_pin=0.0,
               iu=None, ju=None, M_inc_T=None):
    """Vectorized evaluation of log_psi, drift F, and local energy per particle E_L/N."""
    W, N, _ = R.shape
    s2 = math.sin(theta) ** 2; Ch12 = Ch ** 12
    if iu is None and N > 1:
        iu, ju, M_inc_T = build_pair_inc(N)

    if jas is not None and N > 1:
        dx = R[:, iu, 0] - R[:, ju, 0]
        dy = R[:, iu, 1] - R[:, ju, 1]
        if Lx is not None:
            dx -= Lx * np.round(dx / Lx)
        if Ly is not None:
            dy -= Ly * np.round(dy / Ly)
        dx2 = dx * dx
        r2 = dy * dy; r2 += dx2
        log_f, g_fx, g_fy, lap_f_f = jas.eval_pairs(dx, dy, r2)
        grad_x = g_fx @ M_inc_T
        grad_y = g_fy @ M_inc_T
        g2 = g_fx * g_fx; g2 += g_fy * g_fy
        lap_f_f -= g2
        lap_pair = 2.0 * np.sum(lap_f_f, axis=1)
        log_pair = np.sum(log_f, axis=1)
        inv_r2 = 1.0 / r2
        r = np.sqrt(r2)
        r6 = r2 * r2; r6 *= r2
        dx2 *= inv_r2; dx2 *= (3.0 * s2); np.subtract(1.0, dx2, out=dx2)
        v_bare = dx2; v_bare *= (inv_r2 / r)
        r6 *= r6
        v_bare += Ch12 / r6
        if img_tab is not None:
            v_bare += img_tab.eval_img(dx, dy)
        e_pot = np.sum(v_bare, axis=1) + 0.5 * N * (img_tab.v_self if img_tab is not None else 0.0)
    else:
        grad_x = np.zeros((W, N)); grad_y = np.zeros((W, N))
        lap_pair = np.zeros(W); log_pair = np.zeros(W); e_pot = np.zeros(W)

    log_1b = np.zeros(W); lap_1b = np.zeros(W)
    if alpha_y > 0.0:
        y_rel = R[:, :, 1] - R[:, :, 1].mean(axis=1, keepdims=True)
        log_1b += -0.5 * alpha_y * np.sum(y_rel ** 2, axis=1)
        grad_y += -alpha_y * y_rel
        lap_1b += -alpha_y * (N - 1.0)
    if kappa_y > 0.0:
        y_rel = R[:, :, 1] - R[:, :, 1].mean(axis=1, keepdims=True)
        a2 = ay_soft * ay_soft
        s = np.sqrt(y_rel * y_rel + a2)
        log_1b += -kappa_y * np.sum(s, axis=1)
        g = y_rel / s
        grad_y += -kappa_y * (g - g.mean(axis=1, keepdims=True))
        lap_1b += -kappa_y * (1.0 - 1.0 / N) * np.sum(a2 / (s * s * s), axis=1)
    if eta_s != 0.0:
        cQ = np.cos(Q_s * R[:, :, 1]); sQ = np.sin(Q_s * R[:, :, 1])
        log_1b += eta_s * np.sum(cQ, axis=1)
        grad_y += -eta_s * Q_s * sQ
        lap_1b += -eta_s * (Q_s ** 2) * np.sum(cQ, axis=1)
    if eps_pin != 0.0:
        e_pot += -eps_pin * np.sum(np.cos(Q_pin * R[:, :, 1]), axis=1)

    log_psi = log_1b + log_pair
    e_kin = -0.5 * (lap_pair + lap_1b + np.sum(grad_x * grad_x + grad_y * grad_y, axis=1))
    F = np.stack((grad_x, grad_y), axis=-1)
    return log_psi, F, (e_kin + e_pot) / N


def init_stripe_config(W, N, Lx, Ly, M_stripes, sy=2.0, seed=0):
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
# MODULE 3: Ewald Accuracy, Jastrow Smoothness, FD Audit, and 1D Mathieu Check
# ==============================================================================

def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: Ewald Kernel, Jastrow Variance Audit, FD Check, 1D Mathieu Benchmark")
    print("=" * 78)
    v_a1 = float(ewald_2d_image_raw(1.3, 2.1, 6.0, 12.0, 1.08, alpha=0.25))
    v_a2 = float(ewald_2d_image_raw(1.3, 2.1, 6.0, 12.0, 1.08, alpha=0.45))
    v_a3 = float(ewald_2d_image_raw(1.3, 2.1, 6.0, 12.0, 1.08, alpha=0.70))
    alpha_spread = max(abs(v_a1 - v_a2), abs(v_a2 - v_a3))
    print(f"2D Ewald alpha-independence (alpha=0.25,0.45,0.70): spread = {alpha_spread:.2e}")
    assert alpha_spread < 1e-13

    v2d_raw = float(ewald_2d_image_raw(2.0, 1.5, 6.0, 100.0, 1.08))
    v1d_raw = float(image_1d_raw(2.0, 1.5, 6.0, 1.08))
    diff_100 = v2d_raw - v1d_raw
    tail_exact = 2.0 * (np.cos(1.08) ** 2) * (np.pi ** 2 / 6.0) * 2.0 / (6.0 * 100.0 ** 2)
    print(f"2D (Ly=100) - 1D kernel diff: {diff_100:+.6e} vs exact Hartree tail +{tail_exact:.6e}")
    assert abs(diff_100 - tail_exact) / tail_exact < 2e-2

    tab2d_chk = FastImageTable(6.0, 24.0, 1.08, 0.33)
    spl_err = abs(float(tab2d_chk.eval_img(np.array([1.7]), np.array([3.3]))[0])
                  - float(ewald_2d_image_raw(1.7, 3.3, 6.0, 24.0, 1.08)))
    print(f"2D Ewald bilinear-table interpolation error (Lx=6, Ly=24): {spl_err:.2e}")
    assert spl_err < 2e-6

    r_chk = np.linspace(0.40, 3.60, 300)
    V90 = 1.0 / (r_chk ** 3) + (0.33 ** 12) / (r_chk ** 12)
    _, _, r_g108, g_108 = solve_two_body_ground(1.08, 0.33, M=6, Nr=500, rmin=0.09, rmax=40.0, return_vec=True)
    jas_old = SmoothAnisoJastrow(1.08, 0.33, R_m=1.7, R_in_frac=0.50, M=6, pre_2b=(r_g108, g_108))
    jas_mid = SmoothAnisoJastrow(1.08, 0.33, R_m=2.8, R_in_frac=0.50, M=4, pre_2b=(r_g108, g_108))
    jas_new = SmoothAnisoJastrow(1.08, 0.33, R_m=3.5, R_in_frac=0.50, M=4, pre_2b=(r_g108, g_108))
    _, _, _, lap_o = jas_old.eval_pairs(np.zeros_like(r_chk), r_chk, r_chk ** 2)
    _, _, _, lap_m = jas_mid.eval_pairs(np.zeros_like(r_chk), r_chk, r_chk ** 2)
    _, _, _, lap_n = jas_new.eval_pairs(np.zeros_like(r_chk), r_chk, r_chk ** 2)
    spike_old = float(np.max(np.abs(-lap_o + V90)))
    spike_mid = float(np.max(np.abs(-lap_m + V90)))
    spike_new = float(np.max(np.abs(-lap_n + V90)))
    print(f"2-body local-energy spike audit (phi=90 deg): old Rm=1.7 max|e_2b|={spike_old:.3f} -> Rm=2.8: {spike_mid:.3f} ({spike_old/spike_mid:.1f}x) -> Rm=3.5: {spike_new:.3f} ({spike_old/spike_new:.1f}x)")
    assert spike_mid < 0.85 and spike_new < 0.45

    N = 6; Lx = 5.0; Ly = 10.0; Q = 2.0 * np.pi / 5.0
    jas = SmoothAnisoJastrow(1.08, 0.33, R_m=2.3, M=4, pre_2b=(r_g108, g_108))
    itab = FastImageTable(Lx, Ly, 1.08, 0.33)
    R = np.zeros((1, N, 2))
    R[0, :, 0] = np.linspace(0.4, 4.4, N)
    R[0, :, 1] = np.array([0.1, 0.4, -0.3, 5.2, 4.8, 5.4]) % Ly
    lp0, F0, el0 = eval_ewald(R, jas, itab, 1.08, 0.33, Lx, Ly, kappa_y=0.05, ay_soft=2.0, eta_s=0.3, Q_s=Q, eps_pin=0.01, Q_pin=Q)
    eps = 1e-5; F_fd = np.zeros_like(F0); lap_fd = 0.0
    for i in range(N):
        for c in range(2):
            Rp = R.copy(); Rp[0, i, c] += eps
            Rm_ = R.copy(); Rm_[0, i, c] -= eps
            lpp, _, _ = eval_ewald(Rp, jas, itab, 1.08, 0.33, Lx, Ly, kappa_y=0.05, ay_soft=2.0, eta_s=0.3, Q_s=Q, eps_pin=0.01, Q_pin=Q)
            lpm, _, _ = eval_ewald(Rm_, jas, itab, 1.08, 0.33, Lx, Ly, kappa_y=0.05, ay_soft=2.0, eta_s=0.3, Q_s=Q, eps_pin=0.01, Q_pin=Q)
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
    print(f"N=6 FD audit of eval_ewald (with kappa_y & eta_s): max|grad err| = {g_err:.2e}, |E_L/N err| = {e_err:.2e}")
    assert g_err < 1e-8 and e_err < 1e-4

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
        y_g = np.linspace(0.0, d_m, 400, endpoint=False)
        psi_y = np.sum(vec0[:, 0][:, None] * np.exp(1j * (ns[:, None] * Q_m) * y_g[None, :]), axis=0)
        ny_ex = np.abs(psi_y) ** 2; ny_ex /= np.mean(ny_ex)
        f_leg_ex = float(1.0 / np.mean(1.0 / ny_ex))
        n1_val_ex = float(np.sum((vec0[:, 0] ** 2) * np.cos(ns * Q_m * 0.5 * d_m)))
        W = 600; Nm = 4; dt = 0.01; rng_m = np.random.default_rng(100 + int(100 * eps_m))
        Rm = rng_m.uniform(0.0, 2.0 * d_m, (W, Nm, 2))
        _, _, el = eval_ewald(Rm, None, None, 1.08, 0.33, 6.0, 2.0 * d_m, eps_pin=eps_m, Q_pin=Q_m)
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
# UNIFIED WORKER FOR MODULES 4, 5, AND 6 (READ-ONLY FORK CoW TABLES)
# ==============================================================================

def compute_ims_fast(R, w_desc, Lx, Ly, M_stripes, theta, Ch, img_tab, tab_1d, w_list, phase_align=False):
    """Evaluate Qingyun Qian's (#9964) IMS cross-strip energy B, valley fraction eta, and K_cut."""
    W, N, _ = R.shape
    d = Ly / M_stripes
    Q = 2.0 * np.pi * M_stripes / Ly
    s2 = math.sin(theta) ** 2; Ch12 = Ch ** 12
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
    r2_0 = dx_s * dx_s + dy_s * dy_s
    lf0, _, _, _ = jas.eval_pairs(dx_s.reshape(W, -1), dy_s.reshape(W, -1), r2_0.reshape(W, -1))
    s0 = np.sum(np.where(eye, 0.0, lf0.reshape(W, N, N)), axis=2)
    out = []
    for ds in (0.5 * d, d):
        dyn = dy + ds; dyn -= Ly * np.round(dyn / Ly)
        dyn_s = np.where(eye, 1e6, dyn)
        r2_1 = dx_s * dx_s + dyn_s * dyn_s
        lf1, _, _, _ = jas.eval_pairs(dx_s.reshape(W, -1), dyn_s.reshape(W, -1), r2_1.reshape(W, -1))
        s1 = np.sum(np.where(eye, 0.0, lf1.reshape(W, N, N)), axis=2)
        out.append(float(np.mean(np.exp(np.clip(s1 - s0, -50.0, 30.0)))))
    return out[0], out[1]


def unr_clip_drift(F, dt, v_cap=20.0):
    Fn2 = np.sum(F * F, axis=-1, keepdims=True)
    v2dt = np.maximum(Fn2 * dt, 1e-30)
    unr_fac = (-1.0 + np.sqrt(1.0 + 2.0 * v2dt)) / v2dt
    Fc = F * np.where(Fn2 * dt > 1e-10, unr_fac, 1.0)
    Fcm = np.sqrt(np.sum(Fc * Fc, axis=-1, keepdims=True))
    return np.where(Fcm > v_cap, Fc * (v_cap / np.maximum(Fcm, 1e-12)), Fc)


# Read-only module-level caches populated BEFORE fork (instant CoW, zero pickling!)
_G_JAS = {}
_G_ITAB = {}


def run_qmc_task(task):
    kind = task['kind']
    seed = task['seed']
    rng = np.random.default_rng(seed)
    jas = _G_JAS[task['jas_key']]
    itab = _G_ITAB[task['itab_key']]

    if kind == 'vmc_1str':
        th, Ch, N, nu, ay = task['theta'], task['Ch'], task['N'], task['nu'], task['ay']
        Lx = N / nu; W = task['W']; n_th, n_me = task['n_th'], task['n_me']
        iu, ju, M_inc_T = build_pair_inc(N)
        R = np.zeros((W, N, 2))
        R[:, :, 0] = (((np.arange(N) + 0.5) * Lx / N)[None, :] + rng.uniform(-0.1, 0.1, (W, N))) % Lx
        R[:, :, 1] = rng.normal(0.0, 0.8, (W, N))
        lp, _, el = eval_ewald(R, jas, itab, th, Ch, Lx, None, alpha_y=ay, iu=iu, ju=ju, M_inc_T=M_inc_T)
        step = 0.15; vals = []; yrms = []
        for it in range(n_th + n_me):
            Rp = R + rng.normal(0.0, step, R.shape)
            Rp[:, :, 0] %= Lx
            Rp[:, :, 1] -= np.mean(Rp[:, :, 1], axis=1, keepdims=True)
            lpp, _, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, None, alpha_y=ay, iu=iu, ju=ju, M_inc_T=M_inc_T)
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
        return {'tag': task['tag'], 'group': task['group'], 'kind': kind, 'theta': th, 'Ch': Ch, 'nu': nu,
                'e': float(bs.mean()), 'se_blk': float(bs.std(ddof=1) / np.sqrt(len(bs))), 'y_rms': float(np.mean(yrms))}

    if kind == 'dmc_energy':
        th, Ch, N, Lx, Ly = task['theta'], task['Ch'], task['N'], task['Lx'], task['Ly']
        kap = task.get('kappa_y', 0.0); M_s = task.get('M_s', None); sy_init = task.get('sy', 2.5)
        dt_th = task.get('dt_th', task['dt']); dt_me = task['dt']
        n_th1 = task['n_th1']; n_th2 = task['n_th2']; n_me = task['n_me']; Wt = task['W']
        iu, ju, M_inc_T = build_pair_inc(N)

        if M_s is not None and Ly is not None:
            R = init_stripe_config(Wt, N, Lx, Ly, M_s, sy=min(sy_init, 0.35 * (Ly / M_s)), seed=seed + 1000)
        elif Ly is not None:
            R = np.zeros((Wt, N, 2))
            R[:, :, 0] = rng.uniform(0.0, Lx, (Wt, N))
            R[:, :, 1] = rng.uniform(0.0, Ly, (Wt, N))
        else:
            R = np.zeros((Wt, N, 2))
            R[:, :, 0] = (((np.arange(N) + 0.5) * Lx / N)[None, :] + rng.uniform(-0.1, 0.1, (Wt, N))) % Lx
            R[:, :, 1] = rng.normal(0.0, sy_init, (Wt, N))
            R[:, :, 1] -= np.mean(R[:, :, 1], axis=1, keepdims=True)

        lp, F, el = eval_ewald(R, jas, itab, th, Ch, Lx, Ly, kappa_y=kap, ay_soft=2.5, iu=iu, ju=ju, M_inc_T=M_inc_T)
        for _ in range(120):
            Rp = R + rng.normal(0.0, 0.14, R.shape)
            Rp[:, :, 0] %= Lx
            if Ly is not None: Rp[:, :, 1] %= Ly
            else: Rp[:, :, 1] -= np.mean(Rp[:, :, 1], axis=1, keepdims=True)
            lpp, Fp, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, Ly, kappa_y=kap, ay_soft=2.5, iu=iu, ju=ju, M_inc_T=M_inc_T)
            acc = np.log(rng.uniform(size=len(R))) < 2.0 * (lpp - lp)
            R[acc] = Rp[acc]; lp[acc] = lpp[acc]; F[acc] = Fp[acc]; el[acc] = elp[acc]

        E_avg = float(el.mean()) * N; E_ref = E_avg
        n_th = n_th1 + n_th2
        es = np.empty(n_me); accs = np.empty(n_me); yrs = []; sqs = []
        Q_box = 2.0 * np.pi / Ly if Ly is not None else 0.0
        for it in range(n_th + n_me):
            dt = dt_th if it < n_th1 else dt_me
            sqdt = math.sqrt(dt)
            W = len(R)
            Fc = unr_clip_drift(F, dt)
            Rp = R + Fc * dt + rng.normal(0.0, sqdt, R.shape)
            Rp[:, :, 0] %= Lx
            if Ly is not None: Rp[:, :, 1] %= Ly
            lpp, Fp, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, Ly, kappa_y=kap, ay_soft=2.5, iu=iu, ju=ju, M_inc_T=M_inc_T)
            Fpc = unr_clip_drift(Fp, dt)
            dR = Rp - R
            dR[:, :, 0] -= Lx * np.round(dR[:, :, 0] / Lx)
            if Ly is not None: dR[:, :, 1] -= Ly * np.round(dR[:, :, 1] / Ly)
            la = (2.0 * (lpp - lp)
                  - np.sum((-dR - Fpc * dt) ** 2, axis=(1, 2)) / (2.0 * dt)
                  + np.sum((dR - Fc * dt) ** 2, axis=(1, 2)) / (2.0 * dt))
            acc = np.log(rng.uniform(size=W)) < la; ar = float(acc.mean())
            prop_r2 = float(np.sum(dR * dR))
            acc_r2 = float(np.sum(dR[acc] ** 2)) if np.any(acc) else 0.0
            dte = dt * (acc_r2 / prop_r2) if prop_r2 > 0.0 else dt * ar
            elo = el.copy()
            R[acc] = Rp[acc]; lp[acc] = lpp[acc]; F[acc] = Fp[acc]; el[acc] = elp[acc]
            if Ly is None:
                R[:, :, 1] -= np.mean(R[:, :, 1], axis=1, keepdims=True)
            dE = 0.5 * N * (elo + el) - E_ref
            cap = 0.4 * math.sqrt(N / max(dte, 1e-6))
            dE_c = np.clip(dE, -cap, cap)
            nc = np.clip(np.floor(np.exp(-dte * dE_c) + rng.uniform(size=W)).astype(np.int64), 0, 5)
            if nc.sum() == 0: nc[np.argmin(el)] = Wt
            idx = np.repeat(np.arange(W), nc)
            if len(idx) > 3 * Wt: idx = rng.choice(idx, size=Wt, replace=False)
            R = R[idx]; lp = lp[idx]; F = F[idx]; el = el[idx]
            E_avg = 0.98 * E_avg + 0.02 * float(el.mean()) * N
            E_ref = E_avg - (0.1 / max(dte, 1e-5)) * math.log(len(R) / Wt)
            if it >= n_th:
                im = it - n_th
                es[im] = float(el.mean()); accs[im] = ar
                if im % 40 == 0:
                    if Ly is None:
                        yr = R[:, :, 1] - np.mean(R[:, :, 1], axis=1, keepdims=True)
                        yrs.append(float(np.sqrt(np.mean(yr * yr))))
                    else:
                        rhoQ = np.sum(np.exp(-1j * Q_box * R[:, :, 1]), axis=1)
                        sqs.append(float(np.mean(np.abs(rhoQ) ** 2) / N))
        return {
            'tag': task['tag'], 'group': task['group'], 'kind': kind, 'seed': seed,
            'e': float(es.mean()), 'acc': float(accs.mean()),
            'y_rms': float(np.mean(yrs)) if yrs else 0.0,
            'Sq': float(np.mean(sqs)) if sqs else 0.0,
        }

    if kind == 'dmc_pinned':
        d, N, M_s, Lx, eps_p = task['d'], task['N'], task['M_s'], task['Lx'], task['eps']
        th, Ch = task['theta'], task['Ch']
        Ly = M_s * d; Q = 2.0 * np.pi * M_s / Ly; Q1 = 2.0 * np.pi / Ly
        dt_th = task['dt_th']; dt_me = task['dt_me']
        n_th1 = task['n_th1']; n_th2 = task['n_th2']; n_me = task['n_me']; Wt = task['W']
        sy_init = task['sy']
        do_ims = (M_s >= 2)
        tab1 = _G_ITAB[task['tab1_key']] if do_ims else None
        iu, ju, M_inc_T = build_pair_inc(N)

        if sy_init is None:
            R = np.zeros((Wt, N, 2))
            R[:, :, 0] = rng.uniform(0.0, Lx, (Wt, N))
            R[:, :, 1] = rng.uniform(0.0, Ly, (Wt, N))
        else:
            R = init_stripe_config(Wt, N, Lx, Ly, M_s, sy=min(sy_init, 0.35 * d), seed=seed + 2000)

        lp, F, el = eval_ewald(R, jas, itab, th, Ch, Lx, Ly, eps_pin=eps_p, Q_pin=Q, iu=iu, ju=ju, M_inc_T=M_inc_T)
        for _ in range(120):
            Rp = R + rng.normal(0.0, 0.14, R.shape); Rp[:, :, 0] %= Lx; Rp[:, :, 1] %= Ly
            lpp, Fp, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, Ly, eps_pin=eps_p, Q_pin=Q, iu=iu, ju=ju, M_inc_T=M_inc_T)
            acc = np.log(rng.uniform(size=len(R))) < 2.0 * (lpp - lp)
            R[acc] = Rp[acc]; lp[acc] = lpp[acc]; F[acc] = Fp[acc]; el[acc] = elp[acc]

        E_avg = float(el.mean()) * N; E_ref = E_avg
        n_th = n_th1 + n_th2
        fw_steps = 200; snap_R = None; snap_id = None
        hl_l = []; hr_l = []; Sq_l = []; S1_l = []; cQ_l = []; es = []
        w_list = [0.2 * d, 0.3 * d, 0.4 * d]
        ims_l = {w: [] for w in w_list}
        mix_obdm = None

        for it in range(n_th + n_me):
            dt = dt_th if it < n_th1 else dt_me
            sqdt = math.sqrt(dt)
            W = len(R)
            Fc = unr_clip_drift(F, dt)
            Rp = R + Fc * dt + rng.normal(0.0, sqdt, R.shape); Rp[:, :, 0] %= Lx; Rp[:, :, 1] %= Ly
            lpp, Fp, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, Ly, eps_pin=eps_p, Q_pin=Q, iu=iu, ju=ju, M_inc_T=M_inc_T)
            Fpc = unr_clip_drift(Fp, dt)
            dR = Rp - R; dR[:, :, 0] -= Lx * np.round(dR[:, :, 0] / Lx); dR[:, :, 1] -= Ly * np.round(dR[:, :, 1] / Ly)
            la = (2.0 * (lpp - lp)
                  - np.sum((-dR - Fpc * dt) ** 2, axis=(1, 2)) / (2.0 * dt)
                  + np.sum((dR - Fc * dt) ** 2, axis=(1, 2)) / (2.0 * dt))
            acc = np.log(rng.uniform(size=W)) < la; ar = float(acc.mean())
            prop_r2 = float(np.sum(dR * dR))
            acc_r2 = float(np.sum(dR[acc] ** 2)) if np.any(acc) else 0.0
            dte = dt * (acc_r2 / prop_r2) if prop_r2 > 0.0 else dt * ar
            elo = el.copy()
            R[acc] = Rp[acc]; lp[acc] = lpp[acc]; F[acc] = Fp[acc]; el[acc] = elp[acc]
            dE = 0.5 * N * (elo + el) - E_ref
            cap = 0.4 * math.sqrt(N / max(dte, 1e-6))
            dE_c = np.clip(dE, -cap, cap)
            nc = np.clip(np.floor(np.exp(-dte * dE_c) + rng.uniform(size=W)).astype(np.int64), 0, 5)
            if nc.sum() == 0: nc[np.argmin(el)] = Wt
            idx = np.repeat(np.arange(W), nc)
            if len(idx) > 3 * Wt: idx = rng.choice(idx, size=Wt, replace=False)
            R = R[idx]; lp = lp[idx]; F = F[idx]; el = el[idx]
            if snap_id is not None: snap_id = snap_id[idx]
            E_avg = 0.98 * E_avg + 0.02 * float(el.mean()) * N
            E_ref = E_avg - (0.1 / max(dte, 1e-5)) * math.log(len(R) / Wt)

            if it >= n_th:
                im = it - n_th
                es.append(float(el.mean()))
                if im % fw_steps == 0:
                    if snap_R is not None:
                        wd = np.bincount(snap_id, minlength=len(snap_R)).astype(float)
                        if wd.sum() > 0:
                            wt = wd / wd.sum()
                            rhoQ = np.sum(np.exp(-1j * Q * snap_R[:, :, 1]), axis=1)
                            rho1 = np.sum(np.exp(-1j * Q1 * snap_R[:, :, 1]), axis=1)
                            Sq_l.append(float(np.sum(wt * (np.abs(rhoQ) ** 2)) / N))
                            S1_l.append(float(np.sum(wt * (np.abs(rho1) ** 2)) / N))
                            cQ_l.append(float(np.sum(wt * np.mean(np.cos(Q * snap_R[:, :, 1]), axis=1))))
                            yf = (snap_R[:, :, 1] + 0.5 * d) % d - 0.5 * d
                            hl, _ = np.histogram(yf.ravel(), bins=24, range=(-0.5 * d, 0.5 * d),
                                                 weights=np.repeat(wd, N), density=True)
                            hl_l.append(hl)
                            yr = (snap_R[:, :, 1] + (np.angle(rhoQ) / Q)[:, None] + 0.5 * d) % d - 0.5 * d
                            hr, _ = np.histogram(yr.ravel(), bins=24, range=(-0.5 * d, 0.5 * d),
                                                 weights=np.repeat(wd, N), density=True)
                            hr_l.append(hr)
                            if do_ims:
                                il = compute_ims_fast(snap_R, wd, Lx, Ly, M_s, th, Ch, itab, tab1, w_list, False)
                                for wv in w_list:
                                    ims_l[wv].append(il[wv])
                    snap_R = R.copy(); snap_id = np.arange(len(R))
                if it == n_th + n_me - 1 and task.get('do_mix_obdm', False):
                    mix_obdm = eval_mixed_obdm_y(R[:min(80, len(R))], jas, Lx, Ly, d)

        hl = np.mean(hl_l, axis=0); hr = np.mean(hr_l, axis=0); nb = 1.0 / d
        f_leg_lab = float(1.0 / np.mean(nb / np.maximum(hl, 1e-12))) if hl.min() > 1e-8 else 0.0
        f_leg_rel = float(1.0 / np.mean(nb / np.maximum(hr, 1e-12))) if hr.min() > 1e-8 else 0.0
        cs_val = float(np.mean(np.sqrt(np.maximum(hr, 0.0) * np.maximum(np.roll(hr, 12), 0.0)) / nb))
        e_tot = float(np.mean(es)); cQ_m = float(np.mean(cQ_l))
        res = {
            'tag': task['tag'], 'group': task['group'], 'kind': kind, 'seed': seed,
            'd': d, 'M_s': M_s, 'eps': eps_p, 'init': 'uni' if sy_init is None else 'str',
            'e_unpin': e_tot + eps_p * cQ_m, 'Sq': float(np.mean(Sq_l)), 'S1': float(np.mean(S1_l)),
            'cosQ': cQ_m, 'nmin_lab': float(hl.min() / nb), 'f_leg_lab': f_leg_lab,
            'nmin_rel': float(hr.min() / nb), 'f_leg_rel': f_leg_rel, 'cs_val': cs_val,
            'mix_obdm': mix_obdm,
        }
        if do_ims:
            bw = max(w_list, key=lambda wv: np.mean([x['ims_rhs'] for x in ims_l[wv]]))
            res['ims_w_over_d'] = bw / d
            res['ims_B'] = float(np.mean([x['B'] for x in ims_l[bw]]))
            res['ims_eta'] = float(np.mean([x['eta'] for x in ims_l[bw]]))
            res['ims_K'] = float(np.mean([x['K_cut'] for x in ims_l[bw]]))
            res['ims_rhs'] = float(np.mean([x['ims_rhs'] for x in ims_l[bw]]))
        return res


def stats_group(rs, key='e'):
    vals = np.array([r[key] for r in rs], dtype=float)
    mean = float(vals.mean())
    sd = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
    se = sd / math.sqrt(len(vals)) if len(vals) > 1 else 0.0
    return mean, se, sd, vals


def main():
    t_start = time.time()
    print("PC-002333 Verification Suite — Exact Analytical Bounds + Multi-Seed Dual-Start Ewald VMC/DMC")
    print(f"CPU count available: {os.cpu_count()}")

    ch2_vals, dimer_E2 = run_module_1()
    run_module_2()
    run_module_3()

    tasks = []

    # --------------------------------------------------------------------------
    # MODULE 4: Pure VMC Rayleigh-Ritz Upper Bounds (Isolated 1D Stripe, N=24)
    # --------------------------------------------------------------------------
    vmc_specs = [
        ("VMC Ch=0.33 th=1.06", 1.06, 0.33, 24, 1.4, 0.002, 2.2, 401),
        ("VMC Ch=0.33 th=1.08", 1.08, 0.33, 24, 1.5, 0.001, 1.8, 402),
        ("VMC Ch=0.33 th=1.10", 1.10, 0.33, 24, 1.5, 0.001, 1.6, 403),
        ("VMC Ch=0.33 th=1.12", 1.12, 0.33, 24, 1.8, 0.001, 1.4, 404),
        ("VMC Ch=0.33 th=1.14", 1.14, 0.33, 24, 2.0, 0.001, 1.2, 405),
        ("VMC Ch=0.29 th=1.06", 1.06, 0.29, 24, 1.6, 0.001, 1.3, 406),
    ]
    for tag, th, ch, N, nu, ay, Rm, sd in vmc_specs:
        Lx = N / nu
        tasks.append({'kind': 'vmc_1str', 'group': tag, 'tag': tag, 'theta': th, 'Ch': ch, 'N': N, 'nu': nu,
                      'Lx': Lx, 'Ly': None, 'ay': ay, 'Rm': min(Rm, 0.46 * Lx), 'W': 120, 'n_th': 250, 'n_me': 500,
                      'seed': sd, 'est_cost': 4})

    # --------------------------------------------------------------------------
    # MODULE 5A: Matched-dt Multi-Seed Array vs Isolated Stripe (theta=1.08, Ch=0.33)
    # Uses smooth Rm=3.5 (13.5x lower 2-body spike) & W=155 to suppress population-control bias!
    # Covers all spacings d = 6, 8, 12, 16, 20, 24, inf (n=4 independent seeds each).
    # --------------------------------------------------------------------------
    arr108_specs = [(6.0, 4), (8.0, 4), (12.0, 4), (16.0, 4), (20.0, 4), (24.0, 4)]
    for d, ns in arr108_specs:
        for s in range(ns):
            tasks.append({
                'kind': 'dmc_energy', 'group': f'ARR108 d={d:4.1f}', 'tag': f'ARR108 d={d:4.1f} s{s}',
                'theta': 1.08, 'Ch': 0.33, 'N': 16, 'Lx': 8.0, 'Ly': d, 'M_s': 1,
                'sy': min(3.4, 0.35 * d), 'dt_th': 0.0040, 'dt': 0.0025,
                'n_th1': 750, 'n_th2': 250, 'n_me': 2000,
                'W': 160, 'Rm': min(3.5, 0.48 * min(8.0, d)), 'seed': 5000 + int(d) * 10 + s, 'est_cost': 11
            })
    for s in range(4):
        tasks.append({
            'kind': 'dmc_energy', 'group': 'ARR108 d= inf', 'tag': f'ARR108 d=inf s{s}',
            'theta': 1.08, 'Ch': 0.33, 'N': 16, 'Lx': 8.0, 'Ly': None, 'kappa_y': 0.0,
            'sy': 3.4, 'dt_th': 0.0040, 'dt': 0.0025, 'n_th1': 750, 'n_th2': 250, 'n_me': 2000,
            'W': 160, 'Rm': 3.5, 'seed': 5200 + s, 'est_cost': 11
        })
    for s in range(2):
        tasks.append({
            'kind': 'dmc_energy', 'group': 'ARR108 d= inf (kap=0.04)', 'tag': f'ARR108 inf_kap s{s}',
            'theta': 1.08, 'Ch': 0.33, 'N': 16, 'Lx': 8.0, 'Ly': None, 'kappa_y': 0.04,
            'sy': 3.4, 'dt_th': 0.0040, 'dt': 0.0025, 'n_th1': 750, 'n_th2': 250, 'n_me': 2000,
            'W': 160, 'Rm': 3.5, 'seed': 5250 + s, 'est_cost': 11
        })
    for label_dt, Ly_dt, Ms_dt, base_sd in [
        ('DT001 d=24.0', 24.0, 1, 5320),
        ('DT001 d= inf', None, None, 5340),
    ]:
        for s in range(2):
            tasks.append({
                'kind': 'dmc_energy', 'group': label_dt, 'tag': f'{label_dt} s{s}',
                'theta': 1.08, 'Ch': 0.33, 'N': 16, 'Lx': 8.0, 'Ly': Ly_dt, 'M_s': Ms_dt,
                'sy': 3.4, 'dt_th': 0.0040, 'dt': 0.0010, 'n_th1': 700, 'n_th2': 300, 'n_me': 2200,
                'W': 150, 'Rm': 3.5, 'seed': base_sd + s, 'est_cost': 11
            })
    for N_v in [12, 20, 24]:
        for s in range(2):
            tasks.append({
                'kind': 'dmc_energy', 'group': f'NUX8 N={N_v}', 'tag': f'NUX8 N={N_v} s{s}',
                'theta': 1.08, 'Ch': 0.33, 'N': N_v, 'Lx': 8.0, 'Ly': None,
                'sy': 3.4, 'dt_th': 0.0040, 'dt': 0.0025, 'n_th1': 600, 'n_th2': 250, 'n_me': 1600,
                'W': 140, 'Rm': 3.5, 'seed': 5400 + N_v * 10 + s, 'est_cost': 10
            })

    # --------------------------------------------------------------------------
    # MODULE 5B: Second Matched-dt Array Curve (theta=1.12) & Phase Diagram
    # --------------------------------------------------------------------------
    for d in [6.0, 12.0, 16.0]:
        for s in range(3):
            tasks.append({
                'kind': 'dmc_energy', 'group': f'ARR112 d={d:4.1f}', 'tag': f'ARR112 d={d:4.1f} s{s}',
                'theta': 1.12, 'Ch': 0.33, 'N': 16, 'Lx': 6.4, 'Ly': d, 'M_s': 1,
                'sy': min(1.8, 0.35 * d), 'dt_th': 0.0020, 'dt': 0.0010,
                'n_th1': 1000, 'n_th2': 300, 'n_me': 2200,
                'W': 160, 'Rm': 2.2, 'seed': 5600 + int(d) * 10 + s, 'est_cost': 12
            })
    pd_specs = [
        # (pfx, theta, Ch, nu1, rho2, dt_k, rm_k, sy1, n_sd, W_k, nth1, nth2, nme)
        ("Ch0.33 th1.06", 1.06, 0.33, 1.5, 0.100,  0.0025, 3.2,  3.0, 3, 135,  750, 250, 1800),
        ("Ch0.33 th1.08", 1.08, 0.33, 2.0, 0.2023, 0.0025, 3.5,  3.4, 4, 155,  700, 250, 1900),
        ("Ch0.33 th1.10", 1.10, 0.33, 2.2, 0.312,  0.0018, 2.5,  2.0, 3, 135,  750, 250, 1800),
        ("Ch0.33 th1.12", 1.12, 0.33, 2.5, 0.413,  0.0010, 2.2,  1.8, 4, 180, 1200, 400, 2600),
        ("Ch0.33 th1.16", 1.16, 0.33, 3.0, 0.649,  0.0007, 1.45, 1.2, 3, 135,  750, 250, 1800),
        ("Ch0.33 th1.24", 1.24, 0.33, 3.8, 1.350,  0.0005, 1.0,  1.0, 3, 135,  750, 250, 1800),
        ("Ch0.29 th1.06", 1.06, 0.29, 2.0, 0.300,  0.0012, 1.4,  1.2, 3, 135,  750, 250, 1800),
    ]
    for k, (pfx, th, ch, nu1, rho2, dt_k, rm_k, sy1, n_sd, W_k, nth1, nth2, nme) in enumerate(pd_specs):
        N_p = 16
        L_sq = math.sqrt(N_p / rho2)
        Lx1 = N_p / nu1
        cost_k = 15 if pfx == "Ch0.33 th1.12" else 8
        sd_base1 = 6100 if pfx == "Ch0.33 th1.12" else 6000 + k * 30
        sd_base2 = 6110 if pfx == "Ch0.33 th1.12" else 6015 + k * 30
        if pfx != "Ch0.33 th1.08":
            for s in range(n_sd):
                tasks.append({
                    'kind': 'dmc_energy', 'group': f'PD {pfx} 1-str', 'tag': f'PD {pfx} 1-str s{s}',
                    'theta': th, 'Ch': ch, 'N': N_p, 'Lx': Lx1, 'Ly': None,
                    'sy': sy1, 'dt_th': 2.0 * dt_k, 'dt': dt_k, 'n_th1': nth1, 'n_th2': nth2, 'n_me': nme,
                    'W': W_k, 'Rm': min(rm_k, 0.48 * Lx1), 'seed': sd_base1 + s, 'est_cost': cost_k
                })
        for s in range(n_sd):
            tasks.append({
                'kind': 'dmc_energy', 'group': f'PD {pfx} 2D-box', 'tag': f'PD {pfx} 2D-box s{s}',
                'theta': th, 'Ch': ch, 'N': N_p, 'Lx': L_sq, 'Ly': L_sq,
                'dt_th': 2.0 * dt_k, 'dt': dt_k, 'n_th1': nth1, 'n_th2': nth2, 'n_me': nme,
                'W': W_k, 'Rm': min(rm_k, 0.48 * L_sq), 'seed': sd_base2 + s, 'est_cost': cost_k
            })

    # --------------------------------------------------------------------------
    # MODULE 6A: Dual-Start (Uniform vs Striped) Long-Time Coherence (M=1, N=12, Lx=6.0)
    # Multi-seed across all four spacings d = 12, 16, 20, 24 requested by reviewers.
    # At d=24, tau_diff = d^2/8 = 72, so we thermalize to tau_th = 85.0 (> tau_diff).
    # --------------------------------------------------------------------------
    m1_specs = [
        # (d, dt_th, n_th1, n_th2, n_me, Wp, n_sd, sd_base)
        (12.0, 0.0050,  6500, 400, 3000, 70, 2, 7240),
        (16.0, 0.0060,  9000, 400, 3200, 70, 3, 7320),
        (20.0, 0.0060, 11500, 400, 3200, 70, 3, 7400),
        (24.0, 0.0060, 14000, 400, 3200, 70, 3, 7500),
    ]
    for d_v, dt_t, nth1, nth2, nme, Wp, n_sd, sdb in m1_specs:
        for sy_v, lbl in [(min(2.5, 0.35 * d_v), 'str'), (None, 'uni')]:
            for s in range(n_sd):
                tasks.append({
                    'kind': 'dmc_pinned', 'group': f'M1 d={d_v:4.1f} [{lbl}]',
                    'tag': f'M1 d={d_v:4.1f} [{lbl}] s{s}',
                    'theta': 1.08, 'Ch': 0.33, 'd': d_v, 'N': 12, 'M_s': 1, 'Lx': 6.0, 'Ly': d_v,
                    'eps': 0.010, 'sy': sy_v, 'dt_th': dt_t, 'dt_me': 0.0025,
                    'n_th1': nth1, 'n_th2': nth2, 'n_me': nme,
                    'W': Wp, 'Rm': 2.8, 'seed': sdb + (0 if lbl == 'str' else 10) + s,
                    'est_cost': 13 if d_v < 24 else 21,
                })

    # --------------------------------------------------------------------------
    # MODULE 6B: Dual-Start M=2, N=24 IMS (#9964) Audit & Mixed-OBDM Diagnostic
    # Multi-seed (n=2 each) across all four spacings d = 12, 16, 20, 24.
    # --------------------------------------------------------------------------
    m2_specs = [(12.0, 2), (16.0, 2), (20.0, 2), (24.0, 2)]
    for d_v, n_sd in m2_specs:
        for sy_v, lbl in [(min(2.5, 0.35 * d_v), 'str'), (None, 'uni')]:
            for s in range(n_sd):
                tasks.append({
                    'kind': 'dmc_pinned', 'group': f'M2 d={d_v:4.1f} [{lbl}]',
                    'tag': f'M2 d={d_v:4.1f} [{lbl}] s{s}',
                    'theta': 1.08, 'Ch': 0.33, 'd': d_v, 'N': 24, 'M_s': 2, 'Lx': 6.0, 'Ly': 2.0 * d_v,
                    'eps': 0.010, 'sy': sy_v, 'dt_th': 0.0060, 'dt_me': 0.0025,
                    'n_th1': 5000, 'n_th2': 300, 'n_me': 2200,
                    'W': 55, 'Rm': 2.6, 'seed': 8000 + int(d_v) * 20 + (0 if lbl == 'str' else 10) + s,
                    'do_mix_obdm': (d_v >= 24.0 and lbl == 'str' and s == 0),
                    'est_cost': 24,
                })

    # Precompute unique 2-body solutions, SmoothAnisoJastrow splines, and FastImageTable lookups ONCE before fork!
    t_pre = time.time()
    two_body_cache = {}
    for t in tasks:
        th, ch = t['theta'], t['Ch']
        rm_r = round(float(t['Rm']), 6)
        jk = (th, ch, rm_r)
        if jk not in _G_JAS:
            if (th, ch) not in two_body_cache:
                _, _, r_g, g_v = solve_two_body_ground(th, ch, M=6, Nr=420, rmin=0.09, rmax=40.0, return_vec=True)
                two_body_cache[(th, ch)] = (r_g, g_v)
            _G_JAS[jk] = SmoothAnisoJastrow(th, ch, R_m=rm_r, R_in_frac=0.50, M=4, pre_2b=two_body_cache[(th, ch)])
        t['jas_key'] = jk
        Lx_r = round(float(t['Lx']), 6)
        Ly_r = None if t['Ly'] is None else round(float(t['Ly']), 6)
        ik = (Lx_r, Ly_r, th, ch)
        if ik not in _G_ITAB:
            _G_ITAB[ik] = FastImageTable(t['Lx'], t['Ly'], th, ch)
        t['itab_key'] = ik
        if t['kind'] == 'dmc_pinned' and t['M_s'] >= 2:
            ik1 = (Lx_r, None, th, ch)
            if ik1 not in _G_ITAB:
                _G_ITAB[ik1] = FastImageTable(t['Lx'], None, th, ch)
            t['tab1_key'] = ik1

    print(f"\nPrecomputed {len(_G_JAS)} unique Jastrow tables and {len(_G_ITAB)} Ewald/1D image tables in {time.time() - t_pre:.1f}s")

    # Fork CoW pool matched to container CPU quota (no pickling, LPT longest-first scheduling!)
    tasks_sorted = sorted(tasks, key=lambda t: -t['est_cost'])
    n_workers = min(len(tasks_sorted), 10, max(1, os.cpu_count() or 1))
    print(f"Executing {len(tasks_sorted)} deterministic VMC/DMC jobs across {n_workers} forked CoW workers...")
    t_qmc = time.time()
    results = []
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(run_qmc_task, t) for t in tasks_sorted]
        done_n = 0
        for f in as_completed(futs):
            results.append(f.result())
            done_n += 1
            if done_n % 25 == 0 or done_n == len(tasks_sorted):
                print(f"  progress: {done_n}/{len(tasks_sorted)} jobs done ({time.time() - t_qmc:.1f}s)", flush=True)
    print(f"QMC pool completed in {time.time() - t_qmc:.1f}s")

    by_group = {}
    for r in results:
        by_group.setdefault(r['group'], []).append(r)

    # ==========================================================================
    # MODULE 4 REPORT & ASSERTIONS
    # ==========================================================================
    print("\n" + "=" * 78)
    print("MODULE 4: Rigorous Pure VMC Rayleigh-Ritz Upper Bounds (Isolated 1D Stripe, N=24)")
    print("=" * 78)
    for tag, th, ch, N, nu, ay, Rm, _ in vmc_specs:
        r = by_group[tag][0]
        print(f"  {tag} (nu={nu:.1f}): e_VMC = {r['e']:+.5f} +/- {r['se_blk']:.5f} E_0  (y_rms={r['y_rms']:.2f} r_0)")
        assert r['e'] + 3.0 * r['se_blk'] < 0.0
    ratio_dim = abs(by_group["VMC Ch=0.33 th=1.08"][0]['e']) / abs(0.5 * dimer_E2[1.08])
    print(f"  At theta=1.08, Ch=0.33: |e_1str^VMC| / |E_2/2| = {ratio_dim:.1e} (> 10^4x deeper than dimer)")
    assert ratio_dim > 1e4

    # ==========================================================================
    # MODULE 5 REPORT & ASSERTIONS (Matched-dt Multi-Seed)
    # ==========================================================================
    print("\n" + "=" * 78)
    print("MODULE 5: Matched-dt Multi-Seed Ewald-DMC — Array vs Isolated Stripe vs 2D Bulk")
    print("=" * 78)
    print("(a) Periodic array e(d) vs isolated stripe d=inf at theta=1.08, Ch=0.33, nu=2.0 (N=16, Lx=8.0, matched dt=0.0025):")
    e_iso, se_iso, sd_iso, _ = stats_group(by_group['ARR108 d= inf'])
    y_iso = float(np.mean([r['y_rms'] for r in by_group['ARR108 d= inf']]))
    cH_108 = (np.pi ** 2 / 3.0) * (np.cos(1.08) ** 2) * 2.0
    c4_108 = (2.0 * np.pi ** 4 / 15.0) * (np.cos(1.08) ** 2) * 2.0 * (y_iso ** 2)
    arr_means = {}
    for d, ns in arr108_specs:
        em, se, sd, _ = stats_group(by_group[f'ARR108 d={d:4.1f}'])
        arr_means[d] = (em, se)
        de = em - e_iso; se_de = math.hypot(se, se_iso); z = de / max(se_de, 1e-12)
        eH = cH_108 / (d ** 2) + c4_108 / (d ** 4)
        print(f"  d={d:4.1f} (n={ns}): e={em:+.5f}+/-{se:.5f} (SD={sd:.5f}) | e(d)-e_iso={de:+.5f}+/-{se_de:.5f} ({z:+.1f}sig) | Hartree=+{eH:.5f}")
    print(f"  d= inf (n=4): e={e_iso:+.5f}+/-{se_iso:.5f} (SD={sd_iso:.5f}, y_rms={y_iso:.2f} r_0)")
    e_kap, se_kap, _, _ = stats_group(by_group['ARR108 d= inf (kap=0.04)'])
    y_kap = float(np.mean([r['y_rms'] for r in by_group['ARR108 d= inf (kap=0.04)']]))
    print(f"  d= inf (kap=0.04, n=2): e={e_kap:+.5f}+/-{se_kap:.5f} (y_rms={y_kap:.2f} r_0) [guiding-envelope check]")
    # Assert statistically resolved destabilization at d=6, 8, 12, 16 and no statistically significant bound minimum below e_iso anywhere
    assert arr_means[6.0][0] > arr_means[8.0][0] > e_iso
    assert arr_means[12.0][0] > e_iso
    for d, _ in arr108_specs:
        em, se = arr_means[d]
        assert em + 2.0 * math.hypot(se, se_iso) > e_iso, f"Unexpected bound array minimum at d={d}"
    assert abs(e_kap - e_iso) < 3.0 * math.hypot(se_kap, se_iso) + 0.004

    print("\n  Matched dt=0.0010 time-step convergence check (n=2 seeds each):")
    e_dt_iso, se_dt_iso, _, _ = stats_group(by_group['DT001 d= inf'])
    for lb in ['DT001 d=24.0', 'DT001 d= inf']:
        em, se, sd, _ = stats_group(by_group[lb])
        print(f"    {lb}: e={em:+.5f}+/-{se:.5f} (SD={sd:.5f})")
    assert abs(e_dt_iso - e_iso) < 3.0 * math.hypot(se_dt_iso, se_iso) + 0.005

    print("\n  Fixed-Lx=8.0 isolated-stripe linear-density scan (theta=1.08, Ch=0.33, dt=0.0025):")
    for N_v, grp in [(12, 'NUX8 N=12'), (16, 'ARR108 d= inf'), (20, 'NUX8 N=20'), (24, 'NUX8 N=24')]:
        em, se, sd, _ = stats_group(by_group[grp])
        ym = float(np.mean([r['y_rms'] for r in by_group[grp]]))
        print(f"    N={N_v:2d} (nu={N_v/8.0:.1f}): e={em:+.5f}+/-{se:.5f} (SD={sd:.5f}, y_rms={ym:.2f} r_0)")

    print("\n(b) Matched-dt array e(d) vs isolated stripe at theta=1.12, Ch=0.33, nu=2.5 (N=16, Lx=6.4, dt=0.0010, n=3-4 seeds):")
    e112_iso, se112_iso, sd112_iso, _ = stats_group(by_group['PD Ch0.33 th1.12 1-str'])
    y112_iso = float(np.mean([r['y_rms'] for r in by_group['PD Ch0.33 th1.12 1-str']]))
    cH_112 = (np.pi ** 2 / 3.0) * (np.cos(1.12) ** 2) * 2.5
    c4_112 = (2.0 * np.pi ** 4 / 15.0) * (np.cos(1.12) ** 2) * 2.5 * (y112_iso ** 2)
    for d in [6.0, 12.0, 16.0]:
        em, se, sd, _ = stats_group(by_group[f'ARR112 d={d:4.1f}'])
        de = em - e112_iso; se_de = math.hypot(se, se112_iso); z = de / max(se_de, 1e-12)
        eH = cH_112 / (d ** 2) + c4_112 / (d ** 4)
        print(f"  d={d:4.1f} (n=3): e={em:+.5f}+/-{se:.5f} (SD={sd:.5f}) | e(d)-e_iso={de:+.5f}+/-{se_de:.5f} ({z:+.1f}sig) | Hartree=+{eH:.5f}")
        assert em + 2.0 * se_de > e112_iso
    assert stats_group(by_group['ARR112 d= 6.0'])[0] > e112_iso
    print(f"  d= inf (n=4): e={e112_iso:+.5f}+/-{se112_iso:.5f} (SD={sd112_iso:.5f}, y_rms={y112_iso:.2f} r_0)")

    print("\n(c) Isolated 1D stripe vs 2D periodic square box across Staudinger et al. (2023) phase diagram (N=16, multi-seed):")
    for pfx, th, ch, nu1, rho2, dt_k, rm_k, _, n_sd, _, _, _, _ in pd_specs:
        g1 = 'ARR108 d= inf' if pfx == 'Ch0.33 th1.08' else f'PD {pfx} 1-str'
        g2 = f'PD {pfx} 2D-box'
        e1, se1, _, _ = stats_group(by_group[g1])
        e2, se2, _, _ = stats_group(by_group[g2])
        y1 = float(np.mean([r['y_rms'] for r in by_group[g1]]))
        sq2 = float(np.mean([r['Sq'] for r in by_group[g2]]))
        de = e1 - e2; sed = math.hypot(se1, se2); z = de / max(sed, 1e-12)
        print(f"  {pfx} (dt={dt_k:.4f}, Rm={rm_k:.2f}, n={n_sd}): 1-str={e1:+.5f}+/-{se1:.5f} (y={y1:.2f}) | 2D-box={e2:+.5f}+/-{se2:.5f} (Sq={sq2:.2f}) | Delta={de:+.5f}+/-{sed:.5f} ({z:+.1f}sig)")
        if (ch == 0.33 and th <= 1.12) or (ch == 0.29 and th == 1.06):
            assert e1 < e2, f"Expected 1-str < 2D-box at {pfx}"

    # ==========================================================================
    # MODULE 6 REPORT & ASSERTIONS (Dual-Start Uniform vs Striped Convergence)
    # ==========================================================================
    print("\n" + "=" * 78)
    print("MODULE 6: Dual-Start (Uniform vs Striped) Coherence & IMS (#9964) Audit")
    print("=" * 78)
    print("(a) M=1 periodic cell (theta=1.08, Ch=0.33, N=12, Lx=6.0, nu=2.0, eps=0.010, eta_s=0, tau_th=33.5-85.0):")
    m1_f_by_d = {}
    for d_v, dt_t, nth1, nth2, _, _, n_sd, _ in m1_specs:
        tau_t = dt_t * nth1 + 0.0025 * nth2
        r_s = by_group[f'M1 d={d_v:4.1f} [str]']
        r_u = by_group[f'M1 d={d_v:4.1f} [uni]']
        for lbl, rs in [('str', r_s), ('uni', r_u)]:
            eu, seu, _, _ = stats_group(rs, 'e_unpin')
            sq, _, _, _ = stats_group(rs, 'Sq')
            cq, _, _, _ = stats_group(rs, 'cosQ')
            fl, sfl, _, _ = stats_group(rs, 'f_leg_lab')
            fr, sfr, _, _ = stats_group(rs, 'f_leg_rel')
            nm, _, _, _ = stats_group(rs, 'nmin_lab')
            cs, _, _, _ = stats_group(rs, 'cs_val')
            print(f"  d={d_v:4.1f} [{lbl}] (n={n_sd}, tau_th={tau_t:4.1f}): e_unp={eu:+.5f}+/-{seu:.5f} | Sq={sq:5.2f} <cQ>={cq:+.3f} | f_lab={fl:.3f}+/-{sfl:.3f} f_rel={fr:.3f}+/-{sfr:.3f} nmin={nm:.3f} CS<={cs:.3f}")
        fl_s, sfl_s, _, _ = stats_group(r_s, 'f_leg_lab')
        fl_u, sfl_u, _, _ = stats_group(r_u, 'f_leg_lab')
        fr_s, sfr_s, _, _ = stats_group(r_s, 'f_leg_rel')
        fr_u, sfr_u, _, _ = stats_group(r_u, 'f_leg_rel')
        m1_f_by_d[d_v] = (fl_s, fl_u, fr_s, fr_u, sfr_s, sfr_u)
    for d_v in [12.0, 16.0, 20.0, 24.0]:
        fl_s, fl_u, fr_s, fr_u, sfr_s, sfr_u = m1_f_by_d[d_v]
        tol = max(0.20, 2.5 * math.hypot(sfr_s, sfr_u))
        assert abs(fr_s - fr_u) <= tol, f"Dual-start mismatch at M1 d={d_v}: rel {fr_s:.3f} vs {fr_u:.3f} (tol={tol:.3f})"
    assert min(m1_f_by_d[12.0][0], m1_f_by_d[12.0][1]) > 0.65
    assert max(m1_f_by_d[24.0][2], m1_f_by_d[24.0][3]) < min(m1_f_by_d[12.0][2], m1_f_by_d[12.0][3]) - 0.10

    print("\n(b) M=2 IMS (#9964) dual-start audit (theta=1.08, Ch=0.33, N=24, Lx=6.0, eps=0.010, eta_s=0, tau_th=30.8):")
    for d_v, n_sd in m2_specs:
        for lbl in ['str', 'uni']:
            rs = by_group[f'M2 d={d_v:4.1f} [{lbl}]']
            eu, seu, _, _ = stats_group(rs, 'e_unpin')
            sq, _, _, _ = stats_group(rs, 'Sq')
            s1, _, _, _ = stats_group(rs, 'S1')
            cq, _, _, _ = stats_group(rs, 'cosQ')
            fl, sfl, _, _ = stats_group(rs, 'f_leg_lab')
            fr, sfr, _, _ = stats_group(rs, 'f_leg_rel')
            nm, _, _, _ = stats_group(rs, 'nmin_lab')
            cs, _, _, _ = stats_group(rs, 'cs_val')
            iB, _, _, _ = stats_group(rs, 'ims_B')
            iK, _, _, _ = stats_group(rs, 'ims_K')
            ir, sir, _, _ = stats_group(rs, 'ims_rhs')
            pin_pen = 0.010 * cq
            net_ims = ir - pin_pen
            print(f"  d={d_v:4.1f} [{lbl}] (n={n_sd}): e_unp={eu:+.5f}+/-{seu:.5f} | Sq={sq:5.2f} S1={s1:4.2f} <cQ>={cq:+.3f} | f_lab={fl:.3f}+/-{sfl:.3f} f_rel={fr:.3f}+/-{sfr:.3f} nmin={nm:.3f} CS<={cs:.3f}")
            print(f"      IMS(#9964): B={iB:+.5f}, K_cut={iK:.5f}, B-K_cut={ir:+.5f}+/-{sir:.5f}, eps*<cQ>={pin_pen:+.5f}, (B-K_cut-eps*<cQ>)={net_ims:+.5f}")
            if d_v in (12.0, 16.0):
                assert ir < 0.0, f"Expected equilibrated B - K_cut < 0 at M2 d={d_v} [{lbl}], got {ir}"
            assert net_ims < 0.0, f"Expected unpinned IMS bound B-K_cut-eps*<cQ> < 0 at M2 d={d_v} [{lbl}], got {net_ims}"
            if d_v == 24.0 and lbl == 'str':
                mos = [r['mix_obdm'] for r in rs if r['mix_obdm'] is not None]
                if mos:
                    mo = mos[0]
                    print(f"      Mixed-DMC OBDM bias diagnostic (eta_s=0): mixed n1(d/2)={mo[0]:.3f}, mixed n1(d)={mo[1]:.3f} vs CS<={cs:.3f}")
                    assert mo[0] > 0.85 and mo[0] > cs + 0.15

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
