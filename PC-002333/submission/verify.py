#!/usr/bin/env python3
"""Self-contained verification suite for PC-002333 (Revision Round 3).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runs live exact analytic & numerical audits (Modules 1-3), live pure-NumPy VMC
Rayleigh-Ritz bounds and live pure-NumPy DMC cross-checks (Module 4), and
independently audits and analyzes all 381 deterministic multi-seed Ewald-DMC
records in `qmc_production_data.json` (Modules 5-6).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import json
import math
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from scipy.linalg import eigvals_banded, eig_banded
from scipy.interpolate import CubicSpline, RectBivariateSpline
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import erfc, erf, kn, kv, gamma as sp_gamma, zeta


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
# MODULE 2: Exact Fourier Positivity, Hartree Upper Bound, Conditional 1D-Line
#           Lower Bound, and Heuristic Luttinger-Liquid vdW Scaling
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
    print("MODULE 2: Exact Hartree Identities (Variational Upper Bound),")
    print("          Conditional 1D-Line Lower Bound, & Heuristic Luttinger vdW Estimate")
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
    print(f"[Proposition 1] Longitudinal Fourier Positivity V_tilde(k_x, b) > 0 vs scipy.quad:")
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

    print("\n[Corollary 1b] Staggered periodic-chain threshold (b/a)_c(theta) (positive above, NEGATIVE below):")
    uc_108 = None
    for th in [0.70, 0.90, 1.08, 1.12, 1.20, 1.30, 1.45]:
        uc = brentq(lambda u: F_staggered(u, th), 0.05, 5.0)
        if abs(th - 1.08) < 1e-9:
            uc_108 = uc
        z_st = 2.0 * np.pi * 23.4
        bragg = 2.0 * (np.cos(th) ** 2 * z_st * kn(1, z_st) + np.sin(th) ** 2 * z_st ** 2 * kn(0, z_st)) / (np.cos(th) ** 2)
        print(f"  theta={th:.2f} rad: (b/a)_c = {uc:.5f}  |  |m=1|/m=0 at b/a=23.4: {bragg:.2e}")
    assert abs(uc_108 - 0.70140) < 1e-4
    f_stag_below = F_staggered(0.50, 1.08)
    print(f"  Check attractive staggered regime at theta=1.08, b/a=0.50 < (b/a)_c: F_stag = {f_stag_below:+.5f} (< 0)")
    assert f_stag_below < 0.0

    # Proposition 2: Exact conditional rigid-1D-line correlation lower bound audit
    print("\n[Proposition 2] Conditional rigid-1D-line correlation lower bound audit (does NOT decide 2D continuum):")
    th = 1.08; Ch = 0.33; Lx_t = 12.0; b_t = 4.0; N1 = 24
    rng = np.random.default_rng(2026)
    # Anti-correlated 2-wire sample (wire 2 biased away from wire 1 by half-wavelength)
    x1 = rng.uniform(0.0, Lx_t, N1)
    x2 = (x1 + 0.5 * Lx_t / 3.0 + rng.normal(0.0, 0.3, N1)) % Lx_t
    # Direct periodic real-space pair sum V_12
    s2 = np.sin(th) ** 2; Ch12 = Ch ** 12
    dx_mat = x1[:, None] - x2[None, :]
    dx_mat -= Lx_t * np.round(dx_mat / Lx_t)
    v_direct = 0.0
    for m in range(-60, 61):
        xm = dx_mat + m * Lx_t
        r2 = xm * xm + b_t * b_t
        v_direct += float(np.sum((1.0 - 3.0 * s2 * (xm * xm / r2)) / (r2 * np.sqrt(r2)) + Ch12 / (r2 ** 6)))
    # Add analytic tail beyond |m| = 60
    for sgn in (-1.0, 1.0):
        a = 60.5 * Lx_t + sgn * dx_mat
        ra = np.sqrt(a * a + b_t * b_t)
        ua = a / ra
        v_direct += float(np.sum((1.0 - s2 * (1.0 + ua + ua * ua)) / (ra * (ra + a)) / Lx_t))
    # Fourier-space sum and operator lower bound
    v_fourier = (N1 * N1 / Lx_t) * V_tilde_analytic(0.0, b_t, th, Ch)
    lb_k_neq0 = 0.0
    sum_V_k = 0.0
    for n in range(1, 200):
        kx = 2.0 * np.pi * n / Lx_t
        Vk = V_tilde_analytic(kx, b_t, th, Ch)
        if Vk < 1e-18:
            break
        r1 = np.sum(np.exp(-1j * kx * x1))
        r2 = np.sum(np.exp(-1j * kx * x2))
        v_fourier += (2.0 / Lx_t) * Vk * float(np.real(r1 * np.conj(r2)))
        lb_k_neq0 -= (1.0 / Lx_t) * Vk * float(abs(r1) ** 2 + abs(r2) ** 2)
        sum_V_k += (2.0 / Lx_t) * Vk
    fourier_err = abs(v_direct - v_fourier) / max(abs(v_direct), 1.0)
    e12_exact = v_fourier / (2.0 * N1)
    e12_lb = ((N1 * N1 / Lx_t) * V_tilde_analytic(0.0, b_t, th, Ch) + lb_k_neq0) / (2.0 * N1)
    v0_b = 1.0 / (b_t ** 3) + Ch12 / (b_t ** 12)
    inv_err = abs((V_tilde_analytic(0.0, b_t, th, Ch) / Lx_t + sum_V_k) - v0_b)
    d_star_1d = 3.0 * float(zeta(3)) * 2.0 / (np.pi ** 2 * np.cos(1.08) ** 2 * 3.0)
    print(f"  2-wire Fourier identity rel err: {fourier_err:.2e} | e_12={e12_exact:+.6f} >= op-LB={e12_lb:+.6f}")
    print(f"  Fourier inversion (1/Lx)sum_k V_tilde(k,b) vs V(0,b): diff={inv_err:.2e} (finite-Lx tail O(Lx^-3))")
    print(f"  Conditional infinite-array 1D-line threshold (S_max=2, theta=1.08, nu=3.0): d > {d_star_1d:.2f} r_0")
    assert fourier_err < 1e-7 and e12_exact >= e12_lb - 1e-12

    print("\n[Heuristic Estimate] Exact Luttinger-liquid vdW integral I_vdW(theta) = 2/3 + (2/5) sin^4(theta):")
    max_vdw_err = 0.0
    for th in [0.80, 1.08, 1.12, 1.20, 1.40]:
        I_num, _ = quad(lambda z: z * (np.cos(th) ** 2 * z * kn(1, z) + np.sin(th) ** 2 * z ** 2 * kn(0, z)) ** 2, 0.0, np.inf)
        I_ex = 2.0 / 3.0 + 0.4 * (np.sin(th) ** 4)
        err = abs(I_num - I_ex)
        max_vdw_err = max(max_vdw_err, err)
        print(f"  theta={th:.2f}: quad = {I_num:.12f}, exact = {I_ex:.12f} (diff={err:.2e})")
    assert max_vdw_err < 1e-10

    th = 1.08; d_st = 11.70
    I_108 = 2.0 / 3.0 + 0.4 * (np.sin(th) ** 4)
    for nu in [2.0, 3.0]:
        c_H = (np.pi ** 2 / 3.0) * (np.cos(th) ** 2) * nu
        print(f"\nProduct-state Hartree upper bound (+c_H/d^2) vs heuristic Luttinger vdW (-c_vdW/d^6) at theta=1.08, nu={nu:.1f} (c_H={c_H:.6f}):")
        for K in [2.0, 5.0, 10.0, 20.0]:
            c_vdw = (np.pi ** 2 / 1890.0) * I_108 * (K ** 3) / (nu ** 2)
            ratio = (c_vdw / (d_st ** 6)) / (c_H / (d_st ** 2))
            d_cross = (c_vdw / c_H) ** 0.25
            print(f"  K={K:4.1f}: c_vdW={c_vdw:9.5f}, |vdW|=H at d_x={d_cross:.2f} r_0, |vdW|/H at d=11.70: {ratio:.3e}")
            assert ratio < 5e-4

    print("\nFinite-width Hartree variational upper bound Delta e_H (theta=1.08, nu=3.0, sigma_y=4.08 r_0):")
    cH_w = (np.pi ** 2 / 3.0) * (np.cos(1.08) ** 2) * 3.0
    c4_w = (2.0 * np.pi ** 4 / 15.0) * (np.cos(1.08) ** 2) * 3.0 * (4.08 ** 2)
    for dv in [12.0, 16.0, 20.0, 24.0, 30.0]:
        eH2 = cH_w / (dv ** 2)
        eH4 = eH2 + c4_w / (dv ** 4)
        print(f"  d={dv:4.1f}: leading c_H/d^2 = +{eH2:.5f} E_0,  with O(d^-4) width corr = +{eH4:.5f} E_0")


# ==============================================================================
# PURE-NUMPY 2D DIPOLAR EWALD / 1D IMAGE KERNEL + SMOOTH ANISOTROPIC JASTROW
# ==============================================================================

def ewald_2d_image_raw(x, y, Lx, Ly, theta, alpha=None, n_real=7, n_recip=20):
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


def unr_clip_drift(F, dt, v_cap=20.0):
    Fn2 = np.sum(F * F, axis=-1, keepdims=True)
    v2dt = np.maximum(Fn2 * dt, 1e-30)
    unr_fac = (-1.0 + np.sqrt(1.0 + 2.0 * v2dt)) / v2dt
    Fc = F * np.where(Fn2 * dt > 1e-10, unr_fac, 1.0)
    Fcm = np.sqrt(np.sum(Fc * Fc, axis=-1, keepdims=True))
    return np.where(Fcm > v_cap, Fc * (v_cap / np.maximum(Fcm, 1e-12)), Fc)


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

    # Exact 1D self-image check: 0.5 * v_self(Lx) == (1 - 3 sin^2(theta)) * zeta(3) / Lx^3
    tab1d_8 = FastImageTable(8.0, None, 1.08, 0.33)
    tab1d_12 = FastImageTable(12.0, None, 1.08, 0.33)
    vs8_ex = (1.0 - 3.0 * np.sin(1.08) ** 2) * float(zeta(3)) / (8.0 ** 3)
    vs12_ex = (1.0 - 3.0 * np.sin(1.08) ** 2) * float(zeta(3)) / (12.0 ** 3)
    print(f"1D self-image check: Lx=8: {0.5*tab1d_8.v_self:+.6f} (exact {vs8_ex:+.6f}) | Lx=12: {0.5*tab1d_12.v_self:+.6f} (exact {vs12_ex:+.6f})")
    assert abs(0.5 * tab1d_8.v_self - vs8_ex) < 1e-6 and abs(0.5 * tab1d_12.v_self - vs12_ex) < 1e-6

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
# MODULE 4: Live Pure-NumPy VMC Upper Bounds + Pure-NumPy DMC Spot-Checks
# ==============================================================================

_G_JAS = {}
_G_ITAB = {}


def run_live_numpy_task(task):
    kind = task['kind']
    rng = np.random.default_rng(task['seed'])
    jas = _G_JAS[task['jas_key']]
    itab = _G_ITAB[task['itab_key']]
    th, Ch, N, Lx, Ly = task['theta'], task['Ch'], task['N'], task['Lx'], task['Ly']
    iu, ju, M_inc_T = build_pair_inc(N)

    if kind == 'vmc_1str':
        ay = task['ay']; W = task['W']; n_th, n_me = task['n_th'], task['n_me']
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
        return {'tag': task['tag'], 'kind': kind, 'nu': task['nu'],
                'e': float(bs.mean()), 'se_blk': float(bs.std(ddof=1) / np.sqrt(len(bs))), 'y_rms': float(np.mean(yrms))}

    # Live pure-NumPy DMC cross-check
    Wt = task['W']; dt_th = task['dt_th']; dt_me = task['dt']; n_th1, n_th2, n_me = task['n_th1'], task['n_th2'], task['n_me']
    sy = task['sy']
    R = np.zeros((Wt, N, 2))
    R[:, :, 0] = (((np.arange(N) + 0.5) * Lx / N)[None, :] + rng.uniform(-0.1, 0.1, (Wt, N))) % Lx
    if Ly is not None:
        R[:, :, 1] = rng.normal(0.0, min(sy, 0.35 * Ly), (Wt, N)) % Ly
    else:
        R[:, :, 1] = rng.normal(0.0, sy, (Wt, N))
        R[:, :, 1] -= np.mean(R[:, :, 1], axis=1, keepdims=True)
    lp, F, el = eval_ewald(R, jas, itab, th, Ch, Lx, Ly, iu=iu, ju=ju, M_inc_T=M_inc_T)
    for _ in range(100):
        Rp = R + rng.normal(0.0, 0.14, R.shape)
        Rp[:, :, 0] %= Lx
        if Ly is not None: Rp[:, :, 1] %= Ly
        else: Rp[:, :, 1] -= np.mean(Rp[:, :, 1], axis=1, keepdims=True)
        lpp, Fp, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, Ly, iu=iu, ju=ju, M_inc_T=M_inc_T)
        acc = np.log(rng.uniform(size=len(R))) < 2.0 * (lpp - lp)
        R[acc] = Rp[acc]; lp[acc] = lpp[acc]; F[acc] = Fp[acc]; el[acc] = elp[acc]

    E_avg = float(el.mean()) * N; E_ref = E_avg
    n_th = n_th1 + n_th2; es = np.empty(n_me)
    for it in range(n_th + n_me):
        dt = dt_th if it < n_th1 else dt_me
        sqdt = math.sqrt(dt); W = len(R)
        Fc = unr_clip_drift(F, dt)
        Rp = R + Fc * dt + rng.normal(0.0, sqdt, R.shape)
        Rp[:, :, 0] %= Lx
        if Ly is not None: Rp[:, :, 1] %= Ly
        lpp, Fp, elp = eval_ewald(Rp, jas, itab, th, Ch, Lx, Ly, iu=iu, ju=ju, M_inc_T=M_inc_T)
        Fpc = unr_clip_drift(Fp, dt)
        dR = Rp - R; dR[:, :, 0] -= Lx * np.round(dR[:, :, 0] / Lx)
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
        nc = np.clip(np.floor(np.exp(-dte * np.clip(dE, -cap, cap)) + rng.uniform(size=W)).astype(np.int64), 0, 5)
        if nc.sum() == 0: nc[np.argmin(el)] = Wt
        idx = np.repeat(np.arange(W), nc)
        if len(idx) > 3 * Wt: idx = rng.choice(idx, size=Wt, replace=False)
        R = R[idx]; lp = lp[idx]; F = F[idx]; el = el[idx]
        E_avg = 0.98 * E_avg + 0.02 * float(el.mean()) * N
        E_ref = E_avg - (0.1 / max(dte, 1e-5)) * math.log(len(R) / Wt)
        if it >= n_th:
            es[it - n_th] = float(el.mean())
    bs = np.array([b.mean() for b in np.array_split(es, 8)])
    return {'tag': task['tag'], 'kind': kind, 'e': float(bs.mean()), 'se_blk': float(bs.std(ddof=1) / math.sqrt(len(bs)))}


def stats_group(rs, key='e'):
    vals = np.array([r[key] for r in rs], dtype=float)
    mean = float(vals.mean())
    sd = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
    se = sd / math.sqrt(len(vals)) if len(vals) > 1 else 0.0
    return mean, se, sd, vals


def main():
    t_start = time.time()
    print("PC-002333 Verification Suite (Round 3) — Pure-NumPy Analytic/VMC/DMC + Production Audit")
    print(f"CPU count available: {os.cpu_count()}")

    ch2_vals, dimer_E2 = run_module_1()
    run_module_2()
    run_module_3()

    # --------------------------------------------------------------------------
    # MODULE 4: Live Pure-NumPy VMC Upper Bounds + Pure-NumPy DMC Spot-Checks
    # --------------------------------------------------------------------------
    vmc_specs = [
        ("VMC Ch=0.33 th=1.06", 1.06, 0.33, 24, 1.4, 0.002, 2.2, 401),
        ("VMC Ch=0.33 th=1.08", 1.08, 0.33, 24, 1.5, 0.001, 1.8, 402),
        ("VMC Ch=0.33 th=1.10", 1.10, 0.33, 24, 1.5, 0.001, 1.6, 403),
        ("VMC Ch=0.33 th=1.12", 1.12, 0.33, 24, 1.8, 0.001, 1.4, 404),
        ("VMC Ch=0.33 th=1.14", 1.14, 0.33, 24, 2.0, 0.001, 1.2, 405),
        ("VMC Ch=0.29 th=1.06", 1.06, 0.29, 24, 1.6, 0.001, 1.3, 406),
    ]
    live_tasks = []
    for tag, th, ch, N, nu, ay, Rm, sd in vmc_specs:
        Lx = N / nu
        live_tasks.append({'kind': 'vmc_1str', 'tag': tag, 'theta': th, 'Ch': ch, 'N': N, 'nu': nu,
                           'Lx': Lx, 'Ly': None, 'ay': ay, 'Rm': min(Rm, 0.46 * Lx), 'W': 120, 'n_th': 250, 'n_me': 500, 'seed': sd})

    # Live pure-NumPy DMC cross-checks at equilibrium nu=3.0 (theta=1.08, Ch=0.33, N=24, Lx=8.0)
    dmc_chk_specs = [
        ("NP-DMC nu=3.0 d= 6.0", 6.0, 2.88, 9001),
        ("NP-DMC nu=3.0 d=12.0", 12.0, 3.50, 9002),
        ("NP-DMC nu=3.0 d= inf", None, 3.50, 9003),
    ]
    for tag, Ly_c, Rm_c, sd in dmc_chk_specs:
        live_tasks.append({
            'kind': 'dmc_chk', 'tag': tag, 'theta': 1.08, 'Ch': 0.33, 'N': 24, 'Lx': 8.0, 'Ly': Ly_c,
            'Rm': Rm_c, 'sy': 3.6, 'dt_th': 0.0040, 'dt': 0.0025, 'n_th1': 600, 'n_th2': 200, 'n_me': 1200, 'W': 80, 'seed': sd
        })

    tb = {}
    for t in live_tasks:
        th, ch, rm = t['theta'], t['Ch'], round(float(t['Rm']), 6)
        jk = (th, ch, rm)
        if jk not in _G_JAS:
            if (th, ch) not in tb:
                _, _, r_g, g_v = solve_two_body_ground(th, ch, M=6, Nr=420, rmin=0.09, rmax=40.0, return_vec=True)
                tb[(th, ch)] = (r_g, g_v)
            _G_JAS[jk] = SmoothAnisoJastrow(th, ch, R_m=rm, R_in_frac=0.50, M=4, pre_2b=tb[(th, ch)])
        t['jas_key'] = jk
        Ly_r = None if t['Ly'] is None else round(float(t['Ly']), 6)
        ik = (round(float(t['Lx']), 6), Ly_r, th, ch)
        if ik not in _G_ITAB:
            _G_ITAB[ik] = FastImageTable(t['Lx'], t['Ly'], th, ch)
        t['itab_key'] = ik

    t_live = time.time()
    n_workers = min(len(live_tasks), 4, max(1, os.cpu_count() or 1))
    live_res = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for f in as_completed([ex.submit(run_live_numpy_task, t) for t in live_tasks]):
            r = f.result()
            live_res[r['tag']] = r

    print("\n" + "=" * 78)
    print(f"MODULE 4: Live Pure-NumPy VMC Upper Bounds & DMC Cross-Checks ({time.time() - t_live:.1f}s)")
    print("=" * 78)
    for tag, th, ch, N, nu, ay, Rm, _ in vmc_specs:
        r = live_res[tag]
        print(f"  {tag} (nu={nu:.1f}): e_VMC = {r['e']:+.5f} +/- {r['se_blk']:.5f} E_0  (y_rms={r['y_rms']:.2f} r_0)")
        assert r['e'] + 3.0 * r['se_blk'] < 0.0
    ratio_dim = abs(live_res["VMC Ch=0.33 th=1.08"]['e']) / abs(0.5 * dimer_E2[1.08])
    print(f"  At theta=1.08, Ch=0.33: |e_1str^VMC| / |E_2/2| = {ratio_dim:.1e} (> 10^4x deeper than dimer)")
    assert ratio_dim > 1e4

    # --------------------------------------------------------------------------
    # LOAD AND AUDIT SAVED MULTI-SEED PRODUCTION QMC DATA
    # --------------------------------------------------------------------------
    data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qmc_production_data.json")
    with open(data_path, "r") as f:
        prod = json.load(f)
    recs = prod['records']
    assert len(recs) == 381, f"Expected 381 records, got {len(recs)}"
    by_g = {}
    seen_keys = set()
    for r in recs:
        assert math.isfinite(r['e']) and r['acc'] > 0.90
        uk = (r['dataset'], r['group'], r['seed'])
        assert uk not in seen_keys, f"Duplicate seed key {uk}"
        seen_keys.add(uk)
        by_g.setdefault((r['dataset'], r['group']), []).append(r)

    # Check live pure-NumPy DMC cross-checks against saved production dataset
    print("\n  Live pure-NumPy DMC independent cross-check vs saved multi-seed production data (nu=3.0, Lx=8.0):")
    for tag, p_key in [
        ("NP-DMC nu=3.0 d= 6.0", ('C_arr108_nu30', 'ARR108 nu=3.0 d= 6.0')),
        ("NP-DMC nu=3.0 d=12.0", ('C_arr108_nu30', 'ARR108 nu=3.0 d=12.0')),
        ("NP-DMC nu=3.0 d= inf", ('A_eos108_Lx8', 'EOS108 Lx8 nu= 3.0')),
    ]:
        r_np = live_res[tag]
        em_p, se_p, sd_p, _ = stats_group(by_g[p_key])
        diff = r_np['e'] - em_p
        print(f"    {tag}: pure-NumPy = {r_np['e']:+.5f}+/-{r_np['se_blk']:.5f} | prod (n=6) = {em_p:+.5f}+/-{se_p:.5f} (SD={sd_p:.5f}) | diff={diff:+.5f}")
        assert abs(diff) < 3.0 * math.hypot(r_np['se_blk'], sd_p) + 0.004
    assert live_res["NP-DMC nu=3.0 d= 6.0"]['e'] > live_res["NP-DMC nu=3.0 d=12.0"]['e'] > live_res["NP-DMC nu=3.0 d= inf"]['e']

    # ==========================================================================
    # MODULE 5: Equilibrium Linear-Density EOS, Array Comparison at nu*, & Phase Diagram
    # ==========================================================================
    print("\n" + "=" * 78)
    print(f"MODULE 5: Multi-Seed Ewald-DMC EOS, Equilibrium-nu* Arrays, & Phase Diagram ({len(recs)} records)")
    print("=" * 78)
    print("(a) Isolated-stripe linear-density EOS e_iso(nu) at theta=1.08, Ch=0.33, Lx=8.0 (matched dt=0.0025, Rm=3.5):")
    eos108 = {}
    for nu in [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0]:
        rs = by_g[('A_eos108_Lx8', f'EOS108 Lx8 nu={nu:4.1f}')]
        em, se, sd, _ = stats_group(rs)
        yp = float(np.mean([r['y_rms_pure'] for r in rs]))
        ku = float(np.mean([r['kurt_pure'] for r in rs]))
        eos108[nu] = (em, se, sd, yp, ku, len(rs))
        print(f"  nu={nu:3.1f} (N={rs[0]['N']:2d}, n={len(rs)}): e={em:+.5f}+/-{se:.5f} (SD={sd:.5f}) | y_pure={yp:.2f} r_0, kurt={ku:.2f}")

    # Weighted quadratic fit around minimum nu in [2.0, 4.5]
    nu_fit = np.array([2.0, 2.5, 3.0, 3.5, 4.0, 4.5])
    e_fit = np.array([eos108[x][0] for x in nu_fit])
    se_fit = np.array([eos108[x][1] for x in nu_fit])
    W_diag = np.diag(1.0 / (se_fit ** 2))
    X_des = np.column_stack([nu_fit ** 2, nu_fit, np.ones_like(nu_fit)])
    cov = np.linalg.inv(X_des.T @ W_diag @ X_des)
    beta = cov @ (X_des.T @ W_diag @ e_fit)
    a_q, b_q, c_q = beta
    nu_star = -b_q / (2.0 * a_q)
    e_star = a_q * nu_star ** 2 + b_q * nu_star + c_q
    # Propagate uncertainty on nu* = -b / (2a)
    grad_nu = np.array([b_q / (2.0 * a_q ** 2), -1.0 / (2.0 * a_q), 0.0])
    se_nu_star = float(math.sqrt(grad_nu @ cov @ grad_nu))
    z_low = (eos108[3.0][0] - eos108[2.0][0]) / math.hypot(eos108[3.0][1], eos108[2.0][1])
    z_high5 = (eos108[3.0][0] - eos108[5.0][0]) / math.hypot(eos108[3.0][1], eos108[5.0][1])
    z_high6 = (eos108[3.0][0] - eos108[6.0][0]) / math.hypot(eos108[3.0][1], eos108[6.0][1])
    print(f"  Weighted quadratic EOS minimum (nu in [2.0,4.5]): nu* = {nu_star:.2f} +/- {se_nu_star:.2f} r_0^-1, e(nu*) = {e_star:+.5f} E_0 (a={a_q:+.5f})")
    print(f"  Minimum significance at nu=3.0: vs nu=2.0: {z_low:+.1f}sig | vs nu=5.0: {z_high5:+.1f}sig | vs nu=6.0: {z_high6:+.1f}sig")
    assert a_q > 0.0 and 2.8 < nu_star < 3.8 and z_low < -3.0 and z_high5 < -3.0 and z_high6 < -3.0

    # Systematics & 2-stripe fission
    e_dt_24, se_dt_24, _, _ = stats_group(by_g[('A_sys108', 'SYS108 nu=3.0 d=24.0 dt=.0010')])
    e_dt_inf, se_dt_inf, _, _ = stats_group(by_g[('A_sys108', 'SYS108 nu=3.0 d=inf dt=.0010')])
    e_kap, se_kap, _, _ = stats_group(by_g[('A_sys108', 'SYS108 nu=3.0 d=inf kap=.06')])
    e_f1, se_f1, _, _ = stats_group(by_g[('A_fission', 'FISS108 nu=6.0 1-stripe')])
    e_f2, se_f2, _, _ = stats_group(by_g[('A_fission', 'FISS108 nu=6.0 2-stripes d0=20')])
    print(f"  Systematics (nu=3.0): dt=0.0010 d=inf={e_dt_inf:+.5f}+/-{se_dt_inf:.5f}, d=24={e_dt_24:+.5f}+/-{se_dt_24:.5f} | kap=0.06 d=inf={e_kap:+.5f}+/-{se_kap:.5f}")
    print(f"  Fission check (nu=6.0, Rm=2.7, dt=0.0015): 1-stripe={e_f1:+.5f}+/-{se_f1:.5f} vs 2-stripes(d0=20)={e_f2:+.5f}+/-{se_f2:.5f}")
    assert abs(e_dt_inf - eos108[3.0][0]) < 3.0 * math.hypot(se_dt_inf, eos108[3.0][1]) + 0.002
    assert e_dt_24 > e_dt_inf and e_f2 < e_f1

    print("\n  Finite-Lx=12.0 isolated-stripe EOS check (theta=1.08, Ch=0.33, dt=0.0025, Rm=3.5, n=3):")
    eos12 = {}
    for nu in [1.5, 2.0, 2.5, 3.0, 3.5, 4.0]:
        rs = by_g[('B_eos108_Lx12', f'EOS108 Lx12 nu={nu:4.1f}')]
        em, se, sd, _ = stats_group(rs)
        vs = rs[0]['v_self_half']
        yp = float(np.mean([r['y_rms_pure'] for r in rs]))
        eos12[nu] = (em, se, em - vs)
        print(f"    nu={nu:3.1f} (N={rs[0]['N']:2d}): e={em:+.5f}+/-{se:.5f} (e - v_self/2 = {em-vs:+.5f}, y_pure={yp:.2f} r_0)")
    assert eos12[3.5][0] < eos12[2.0][0] and eos12[3.5][0] < eos12[4.0][0]

    print("\n(b) Matched-dt multi-seed periodic array vs isolated stripe AT equilibrium nu=3.0 (theta=1.08, Lx=8.0, n=6):")
    e_iso3, se_iso3, sd_iso3, yp3, _, _ = eos108[3.0]
    cH3 = (np.pi ** 2 / 3.0) * (np.cos(1.08) ** 2) * 3.0
    c43 = (2.0 * np.pi ** 4 / 15.0) * (np.cos(1.08) ** 2) * 3.0 * (yp3 ** 2)
    arr3_e = []
    for d in [6.0, 8.0, 12.0, 16.0, 20.0, 24.0]:
        rs = by_g[('C_arr108_nu30', f'ARR108 nu=3.0 d={d:4.1f}')]
        em, se, sd, _ = stats_group(rs)
        arr3_e.append(em)
        de = em - e_iso3; sed = math.hypot(se, se_iso3); z = de / sed
        eH = cH3 / (d ** 2) + c43 / (d ** 4)
        sq = float(np.mean([r['Sq'] for r in rs]))
        print(f"  d={d:4.1f} (n={len(rs)}): e={em:+.5f}+/-{se:.5f} (SD={sd:.5f}) | e-e_iso={de:+.5f}+/-{sed:.5f} ({z:+.1f}sig) | Hartree_ub=+{eH:.5f} | Sq={sq:.2f}")
        assert z > 3.0, f"Expected >3sig destabilization at nu=3.0 d={d}, got {z:.2f}"
    print(f"  d= inf (n=6): e={e_iso3:+.5f}+/-{se_iso3:.5f} (SD={sd_iso3:.5f}, y_pure={yp3:.2f} r_0)")
    # Strictly monotonic decrease from d=6 to d=24 to d=inf!
    for i in range(len(arr3_e) - 1):
        assert arr3_e[i] > arr3_e[i + 1], f"Non-monotonic array energy at index {i}"
    assert arr3_e[-1] > e_iso3

    print("\n  Surrounding 2D (nu, d) array grid at theta=1.08, Lx=8.0 (all compared against e_iso(nu) and e_iso(3.0)):")
    grid_keys = sorted([k for k in by_g if k[0] == 'C_arr108_grid'])
    for ds_k, g_k in grid_keys:
        rs = by_g[(ds_k, g_k)]
        em, se, _, _ = stats_group(rs)
        nu = rs[0]['nu']
        ei, sei = eos108[nu][0], eos108[nu][1]
        de_n = em - ei; z_n = de_n / math.hypot(se, sei)
        de_3 = em - e_iso3; z_3 = de_3 / math.hypot(se, se_iso3)
        print(f"    {g_k:22s} (n={len(rs)}): e={em:+.5f}+/-{se:.5f} | vs iso(nu): {de_n:+.5f} ({z_n:+.1f}sig) | vs iso(3.0): {de_3:+.5f} ({z_3:+.1f}sig)")
        assert em > ei and em > e_iso3 and z_3 > 2.0

    print("\n(c) Second parameter point theta=1.12, Ch=0.33, Lx=6.4 (dt=0.0010, Rm=2.2, n=4):")
    eos112 = {}
    for nu in [1.25, 1.875, 2.50, 3.125, 3.75, 5.00, 6.25]:
        rs = by_g[('D_eos112_Lx64', f'EOS112 Lx6.4 nu={nu:4.2f}')]
        em, se, sd, _ = stats_group(rs)
        yp = float(np.mean([r['y_rms_pure'] for r in rs]))
        eos112[nu] = (em, se, yp)
        print(f"  EOS nu={nu:5.2f} (N={rs[0]['N']:2d}): e={em:+.5f}+/-{se:.5f} (SD={sd:.5f}, y_pure={yp:.2f} r_0)")
    assert eos112[5.00][0] < eos112[2.50][0] and eos112[5.00][0] < eos112[6.25][0]
    e112_min, se112_min = eos112[5.00][0], eos112[5.00][1]
    for nu in [1.875, 2.50]:
        ei, sei, _ = eos112[nu]
        for d in [6.0, 8.0, 12.0, 16.0, 20.0]:
            rs = by_g[('D_arr112', f'ARR112 nu={nu:4.2f} d={d:4.1f}')]
            em, se, _, _ = stats_group(rs)
            de = em - ei; z = de / math.hypot(se, sei)
            de5 = em - e112_min; z5 = de5 / math.hypot(se, se112_min)
            print(f"  ARR nu={nu:4.2f} d={d:4.1f}: e={em:+.5f}+/-{se:.5f} | vs iso(nu): {de:+.5f} ({z:+.1f}sig) | vs iso(5.0): {de5:+.5f} ({z5:+.1f}sig)")
            assert em > e112_min

    print("\n(d) Isolated 1D stripe vs 2D periodic square box across Staudinger et al. (2023) phase diagram (N=16, n=4):")
    for pfx in ['Ch0.33 th1.06', 'Ch0.33 th1.08', 'Ch0.33 th1.10', 'Ch0.33 th1.12', 'Ch0.33 th1.16', 'Ch0.33 th1.24', 'Ch0.29 th1.06']:
        r1 = by_g[('F_phase_diag', f'PD {pfx} 1-str')]
        r2 = by_g[('F_phase_diag', f'PD {pfx} 2D-box')]
        e1, s1, _, _ = stats_group(r1); e2, s2, _, _ = stats_group(r2)
        y1 = float(np.mean([r['y_rms_pure'] for r in r1])); sq2 = float(np.mean([r['Sq'] for r in r2]))
        de = e1 - e2; sed = math.hypot(s1, s2); z = de / sed
        print(f"  {pfx} (dt={r1[0]['dt']:.4f}, Rm={r1[0]['Rm']:.2f}): 1-str={e1:+.5f}+/-{s1:.5f} (y={y1:.2f}) | 2D-box={e2:+.5f}+/-{s2:.5f} (Sq={sq2:.2f}) | Delta={de:+.5f}+/-{sed:.5f} ({z:+.1f}sig)")
        if pfx in ('Ch0.33 th1.06', 'Ch0.33 th1.08', 'Ch0.33 th1.10', 'Ch0.33 th1.12', 'Ch0.29 th1.06'):
            assert e1 < e2

    # ==========================================================================
    # MODULE 6: Dual-Start Coherence (nu=2.0 and nu=3.0) & M=2 IMS (#9964) Audit
    # ==========================================================================
    print("\n" + "=" * 78)
    print("MODULE 6: Dual-Start (Uniform vs Striped) Coherence (nu=2.0 & nu=3.0) & IMS (#9964) Audit")
    print("=" * 78)
    for label, ds_name, nu_str, N_m in [
        ("(a) M=1 periodic cell at nu=2.0 (N=12, Lx=6.0, eps=0.010, eta_s=0, tau_th=33.5-85.0, n=3):", 'G_coh108_nu20', '2.0', 12),
        ("(b) M=1 periodic cell at equilibrium nu=3.0 (N=18, Lx=6.0, eps=0.010, eta_s=0, tau_th=33.5-85.0, n=3):", 'E_coh108_nu30', '3.0', 18),
    ]:
        print(label)
        f_by_d = {}
        for d_v in [12.0, 16.0, 20.0, 24.0]:
            for lbl in ['str', 'uni']:
                rs = by_g[(ds_name, f'M1 nu={nu_str} d={d_v:4.1f} [{lbl}]')]
                eu, seu, _, _ = stats_group(rs, 'e_unpin')
                fl, sfl, _, _ = stats_group(rs, 'f_leg_lab')
                fr, sfr, _, _ = stats_group(rs, 'f_leg_rel')
                sq = float(np.mean([r['Sq_pure'] for r in rs]))
                cq = float(np.mean([r['cosQ'] for r in rs]))
                nm = float(np.mean([r['nmin_rel'] for r in rs]))
                cs = float(np.mean([r['cs_val'] for r in rs]))
                print(f"  d={d_v:4.1f} [{lbl}]: e_unp={eu:+.5f}+/-{seu:.5f} | Sq={sq:5.2f} <cQ>={cq:+.3f} | f_lab={fl:.3f}+/-{sfl:.3f} f_rel={fr:.3f}+/-{sfr:.3f} nmin={nm:.3f} CS<={cs:.3f}")
                f_by_d[(d_v, lbl)] = (fr, sfr)
        for d_v in [12.0, 16.0, 20.0, 24.0]:
            fs, sfs = f_by_d[(d_v, 'str')]; fu, sfu = f_by_d[(d_v, 'uni')]
            tol = max(0.24, 3.0 * math.hypot(sfs, sfu))
            assert abs(fs - fu) <= tol, f"Dual-start mismatch at {ds_name} d={d_v}: {fs:.3f} vs {fu:.3f}"
        assert f_by_d[(24.0, 'str')][0] < f_by_d[(12.0, 'str')][0] - 0.15

    print("\n(c) M=2 IMS (#9964) dual-start audit (nu=2.0, N=24, Lx=6.0, eps=0.010, eta_s=0, tau_th=30.8, n=3):")
    for d_v in [12.0, 16.0, 20.0, 24.0]:
        for lbl in ['str', 'uni']:
            rs = by_g[('H_ims108_M2', f'M2 nu=2.0 d={d_v:4.1f} [{lbl}]')]
            eu, seu, _, _ = stats_group(rs, 'e_unpin')
            fl, sfl, _, _ = stats_group(rs, 'f_leg_lab')
            fr, sfr, _, _ = stats_group(rs, 'f_leg_rel')
            sq = float(np.mean([r['Sq_pure'] for r in rs]))
            s1 = float(np.mean([r['S1_pure'] for r in rs]))
            cq = float(np.mean([r['cosQ'] for r in rs]))
            nm = float(np.mean([r['nmin_rel'] for r in rs]))
            cs = float(np.mean([r['cs_val'] for r in rs]))
            iB, _, _, _ = stats_group(rs, 'ims_B')
            iK, _, _, _ = stats_group(rs, 'ims_K')
            ir, sir, _, _ = stats_group(rs, 'ims_rhs')
            pin_pen = 0.010 * cq
            net_ims = ir - pin_pen
            print(f"  d={d_v:4.1f} [{lbl}]: e_unp={eu:+.5f}+/-{seu:.5f} | Sq={sq:5.2f} S1={s1:4.2f} <cQ>={cq:+.3f} | f_lab={fl:.3f}+/-{sfl:.3f} f_rel={fr:.3f}+/-{sfr:.3f} nmin={nm:.3f} CS<={cs:.3f}")
            print(f"      IMS(#9964): B={iB:+.5f}, K_cut={iK:.5f}, B-K_cut={ir:+.5f}+/-{sir:.5f}, eps*<cQ>={pin_pen:+.5f}, (B-K_cut-eps*<cQ>)={net_ims:+.5f}")
            assert ir < 0.0 and net_ims < 0.0
            mos = [r['mix_obdm'] for r in rs if 'mix_obdm' in r]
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
