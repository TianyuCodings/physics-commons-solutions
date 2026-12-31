#!/usr/bin/env python3
"""
Independent verification script for PC-004184 (PC-4184):
All-orders high-chi quantum electrodynamics in a constant crossed field.

Uses Python 3 stdlib, numpy, and scipy only (100% offline, single-threaded BLAS).
Reproduces every analytical identity, numerical coefficient, sum rule, zero-cutoff
direct mu_1-contour scaling test, coupled bare-vertex Dyson-Schwinger fixed point,
exact Ward-Takahashi validity diagnostic, and bare-vertex truncation asymptotic
benchmark reported in SOLUTION.md and CHANGES.md.
"""

import os

for _blas_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_blas_var, "1")

import time
import numpy as np
from scipy import optimize, special

t_start = time.time()

# Physical fine-structure constant (CODATA 2018 / 2022)
ALPHA = 1.0 / 137.035999084
GAMMA_E = np.euler_gamma

# Quadrature rules (shared across suites)
XG64, WG64 = np.polynomial.legendre.leggauss(64)
UG64 = 0.5 * (XG64 + 1.0)
WUG64 = 0.5 * WG64

# Hyperbolic v-grid: v = 4 * cosh^2(r), r in [0, 36] (covers v up to ~1.8e31)
RN96, RW96 = np.polynomial.legendre.leggauss(96)
R_G = 0.5 * 36.0 * (RN96 + 1.0)
WR_G = 0.5 * 36.0 * RW96
CH_G = np.cosh(R_G)
V_G = 4.0 * CH_G**2
BASE1_G = (4.0 / (3.0 * np.pi)) * (4.0**(-7.0 / 6.0)) * (CH_G**(-10.0 / 3.0)) * (V_G - 1.0) * WR_G
BASE2_G = (4.0 / (3.0 * np.pi)) * (4.0**(-7.0 / 6.0)) * (CH_G**(-10.0 / 3.0)) * (V_G + 2.0) * WR_G
# dv / (v^(5/2) * sqrt(v-4)) = (1/8) * cosh^(-4)(r) dr; integral_4^inf = 1/12
BASE_HAT_G = -(4.0 / np.pi) * 0.125 * (CH_G**(-4.0)) * WR_G


# ==============================================================================
# Core Ritus and CCF Polarization Evaluators
# ==============================================================================
def fp_complex_lhp(zeta_arr):
    """Exact f'(zeta) = int_0^inf ds s exp(-i*(zeta*s + s^3/3)) for Im(zeta)<=0, Re(zeta)>=-4."""
    c = np.exp(-1j * np.pi / 6.0)
    z_rot = -1j * c * zeta_arr
    decay = np.maximum(0.0, -z_rot.real)
    t_max = np.minimum(9.0, 42.0 / np.maximum(decay, 1e-12))
    t = t_max[:, None] * UG64[None, :]
    dt = t_max[:, None] * WUG64[None, :]
    return (c**2) * np.sum(t * np.exp(-(t**3) / 3.0 + z_rot[:, None] * t) * dt, axis=1)


def fp_lhp_exact(zeta_arr):
    """
    Overflow-free, machine-precision f'(zeta) across the ENTIRE lower half-plane Im(zeta) <= 0
    (including arbitrarily negative Re(zeta)), using the exact Airy connection formula
    int_0^{inf*exp(-i*pi/6)} = int_0^{i*inf} - 2*pi*i * exp(i*4*pi/3) * Ai'(zeta * exp(i*2*pi/3)).
    """
    out = np.empty_like(zeta_arr, dtype=np.complex128)
    mask_pos = zeta_arr.real >= -0.5 * np.abs(zeta_arr.imag)
    if np.any(mask_pos):
        z = zeta_arr[mask_pos]
        c = np.exp(-1j * np.pi / 6.0)
        z_rot = -1j * c * z
        decay = np.maximum(0.0, -z_rot.real)
        t_max = np.minimum(9.0, 42.0 / np.maximum(decay, 1e-12))
        t = t_max[:, None] * UG64[None, :]
        dt = t_max[:, None] * WUG64[None, :]
        out[mask_pos] = (c**2) * np.sum(t * np.exp(-(t**3) / 3.0 + z_rot[:, None] * t) * dt, axis=1)
    mask_neg = ~mask_pos
    if np.any(mask_neg):
        z = zeta_arr[mask_neg]
        decay = np.maximum(0.0, -z.real)
        t_max = np.minimum(9.0, 42.0 / np.maximum(decay, 1e-12))
        t = t_max[:, None] * UG64[None, :]
        dt = t_max[:, None] * WUG64[None, :]
        ray_i = -np.sum(t * np.exp(-(t**3) / 3.0 + z[:, None] * t) * dt, axis=1)
        w = z * np.exp(1j * 2.0 * np.pi / 3.0)
        _, aipe, _, _ = special.airye(w)
        exp_arg = -(2.0 / 3.0) * (w**1.5)
        exp_arg = np.where(exp_arg.real < -700.0, -700.0 + 0.0j, exp_arg)
        aip = aipe * np.exp(exp_arg)
        out[mask_neg] = ray_i - 2.0j * np.pi * np.exp(1j * 4.0 * np.pi / 3.0) * aip
    return out


def f1_complex_lhp(zeta_arr):
    """Exact f_1(zeta) = int_0^inf (ds/s) exp(-i*zeta*s) * (exp(-i*s^3/3) - 1) for Im(zeta) <= 0, Re(zeta) >= 0."""
    c = np.exp(-1j * np.pi / 6.0)
    z_rot = -1j * c * zeta_arr
    T = 9.0
    t0_g = T * UG64
    dt0_g = T * WUG64
    kern0 = np.expm1(-(t0_g**3) / 3.0) / t0_g
    out = np.empty_like(zeta_arr, dtype=np.complex128)
    for idx, zr in enumerate(z_rot):
        dec = -zr.real
        if dec > 5.0:
            tmax = min(T, 45.0 / dec)
            tt = tmax * UG64
            dtt = tmax * WUG64
            out[idx] = np.sum(np.exp(zr * tt) * np.expm1(-(tt**3) / 3.0) / tt * dtt)
            if tmax == T:
                out[idx] -= special.exp1(-zr * T)
        else:
            out[idx] = np.sum(np.exp(zr * t0_g) * kern0 * dt0_g) - special.exp1(-zr * T)
    return out


def fp_eucl_vec(a_arr):
    """Exact strictly positive Euclidean integral int_0^inf dt t exp(-a*t - t^3/3) for a >= 0."""
    t_max = np.minimum(9.0, 42.0 / np.maximum(a_arr, 1e-12))
    t = t_max[:, None] * UG64[None, :]
    dt = t_max[:, None] * WUG64[None, :]
    return np.sum(t * np.exp(-a_arr[:, None] * t - (t**3) / 3.0) * dt, axis=1)


def f1_eucl_vec(a_arr):
    """Exact Euclidean f_1(a*exp(-i*pi/3)) = int_0^inf (dt/t) exp(-a*t) (exp(-t^3/3) - 1) < 0."""
    t = 9.0 * UG64[None, :]
    dt = 9.0 * WUG64[None, :]
    kern = np.expm1(-(t**3) / 3.0) / t
    part1 = np.sum(np.exp(-a_arr[:, None] * t) * kern * dt, axis=1)
    part2 = -special.exp1(9.0 * a_arr)
    return part1 + part2


def pi_mink_uhp(lam, chi_l):
    """Exact Pi_{1,2}(lam*m^2, chi_l)/(alpha*m^2) for Re(lam)<=0, Im(lam)>=0 and real chi_l>0."""
    zeta = (V_G / chi_l)**(2.0 / 3.0) * (1.0 - lam / V_G)
    fp = fp_complex_lhp(zeta)
    p1 = (chi_l**(2.0 / 3.0)) * np.sum(BASE1_G * fp)
    p2 = (chi_l**(2.0 / 3.0)) * np.sum(BASE2_G * fp)
    return p1, p2


def pi_eucl_0(kappa):
    """Exact strictly positive on-shell Euclidean pi_{1,2}^E(0, kappa)."""
    a = (V_G / kappa)**(2.0 / 3.0)
    fp = fp_eucl_vec(a)
    p1 = (kappa**(2.0 / 3.0)) * np.sum(BASE1_G * fp)
    p2 = (kappa**(2.0 / 3.0)) * np.sum(BASE2_G * fp)
    return p1, p2


def compute_B_euclid(omega=0.0, alpha=ALPHA, use_Z=False, dressed_ph_B=0.0,
                     include_mu_term=True, n_kap=14, n_q=20):
    """
    High-precision Euclidean double-Wick-rotation evaluation of the off-shell bubble-chain
    profile B_i(omega; alpha) from Mironov-Fedotov (2109.00634) Eq. (26c):
      B_i(omega; alpha) = (1/(2*pi)) int_0^inf (dkappa/kappa^2) int_{omega*kappa}^inf dQ^2
                          * wt(Q^2, omega*kappa) * [Z^2 * pi_i^E / (Q^2 + alpha * Z * pi_i^E)],
    where wt = 1 - omega*kappa/Q^2 includes the exact MF21 Eq. (26c) mu-linear J_{1,2} term
    (which vanishes identically on-pole at omega = 0).
    """
    xg, wg = np.polynomial.legendre.leggauss(n_q)
    xu, wu = np.polynomial.legendre.leggauss(n_kap)
    u_pts = np.array([-16.0, -8.0, -3.0, 0.0, 4.0, 10.0, 18.0, 28.0, 40.0, 56.0])

    def inner_Q2(kappa):
        Q2_min = omega * kappa
        ts = np.log(max(1.0, kappa**(2.0 / 3.0)))
        if Q2_min == 0.0:
            t_lo = min(-26.0 + min(0.0, ts), 2.0 * np.log(kappa) - 14.0)
            t_pts = np.unique(np.array([t_lo, t_lo + 10.0, -12.0 + ts, -5.0 + ts,
                                        0.0 + ts, 6.0 + ts, 16.0 + ts, 30.0 + ts, 44.0 + ts]))
        else:
            t0 = np.log(Q2_min)
            raw_pts = np.array([t0, t0 + 1.5, t0 + 4.0, t0 + 9.0,
                                max(t0 + 15.0, ts + 6.0),
                                max(t0 + 25.0, ts + 20.0),
                                max(t0 + 36.0, ts + 32.0)])
            t_pts = np.unique(raw_pts)
        Q2_list, W_list = [], []
        for a, b in zip(t_pts[:-1], t_pts[1:]):
            t_arr = 0.5 * (b - a) * xg + 0.5 * (b + a)
            w_arr = 0.5 * (b - a) * wg
            Q2_list.append(np.exp(t_arr))
            W_list.append(w_arr)
        Q2s = np.concatenate(Q2_list)
        Ws = np.concatenate(W_list)
        Q2_eff = Q2s + 2.0 * dressed_ph_B * (alpha**2) * kappa
        a_mat = ((V_G / kappa)**(2.0 / 3.0))[:, None] * (1.0 + Q2_eff[None, :] / V_G[:, None])
        fp_mat = fp_eucl_vec(a_mat.ravel()).reshape(a_mat.shape)
        p1 = (kappa**(2.0 / 3.0)) * np.sum(BASE1_G[:, None] * fp_mat, axis=0)
        p2 = (kappa**(2.0 / 3.0)) * np.sum(BASE2_G[:, None] * fp_mat, axis=0)
        wt = (1.0 - Q2_min / Q2s) if (include_mu_term and Q2_min > 0.0) else np.ones_like(Q2s)
        if use_Z:
            f1_mat = f1_eucl_vec(a_mat.ravel()).reshape(a_mat.shape)
            ph = alpha * np.sum(BASE_HAT_G[:, None] * (f1_mat - np.log1p(Q2_eff[None, :] / V_G[:, None])), axis=0)
            Z = 1.0 / (1.0 - ph)
            s1 = np.sum(Ws * (1.0 / (2.0 * np.pi)) * wt * Q2s * (Z**2) * p1 / (Q2s + alpha * Z * p1))
            s2 = np.sum(Ws * (1.0 / (2.0 * np.pi)) * wt * Q2s * (Z**2) * p2 / (Q2s + alpha * Z * p2))
        else:
            s1 = np.sum(Ws * (1.0 / (2.0 * np.pi)) * wt * Q2s * p1 / (Q2s + alpha * p1))
            s2 = np.sum(Ws * (1.0 / (2.0 * np.pi)) * wt * Q2s * p2 / (Q2s + alpha * p2))
        return s1, s2

    B1, B2 = 0.0, 0.0
    for a, b in zip(u_pts[:-1], u_pts[1:]):
        us = 0.5 * (b - a) * xu + 0.5 * (b + a)
        ws = 0.5 * (b - a) * wu
        for uv, wv in zip(us, ws):
            s1, s2 = inner_Q2(np.exp(uv))
            B1 += wv * np.exp(-uv) * s1
            B2 += wv * np.exp(-uv) * s2
    return B1, B2


# ==============================================================================
# SUITE 1: Exact CCF Baseline Constants, Sum Rules & MMF Cutoff Reproduction
# ==============================================================================
print("=" * 78)
print("SUITE 1: EXACT CCF BASELINE CONSTANTS, SUM RULES & MMF CUTOFF REPRODUCTION")
print("=" * 78)

K1 = np.exp(-1j * np.pi / 3.0) * (4.0 / (6.0**(4.0 / 3.0) * np.sqrt(np.pi))) * (special.gamma(2.0 / 3.0)**2 / special.gamma(13.0 / 6.0))
K2 = 1.5 * K1
C_M0 = np.exp(-1j * np.pi / 3.0) * (28.0 * 3.0**(1.0 / 6.0) / 27.0) * special.gamma(2.0 / 3.0)
C_M2 = np.exp(1j * 5.0 * np.pi / 6.0) * (3.0**(5.0 / 6.0) / (2.0 * np.sqrt(np.pi))) * special.gamma(5.0 / 6.0) * (3.0 * np.sqrt(K1) + np.sqrt(K2))

print(f"  K1   = {K1.real:+.8f}{K1.imag:+.8f}j   (|K1| = {abs(K1):.8f})")
print(f"  K2   = {K2.real:+.8f}{K2.imag:+.8f}j   (K2/K1 = {(K2/K1).real:.6f})")
print(f"  C_M0 = {C_M0.real:+.8f}{C_M0.imag:+.8f}j   (Ritus 1970: 0.843220*(1 - i*sqrt(3)))")
print(f"  C_M2 = {C_M2.real:+.8f}{C_M2.imag:+.8f}j   (MMF 2020:  -0.995012*(1 - i*sqrt(3)))")
print(f"  Leading Re[M^(0) + delta M^(II)] / (alpha*chi^(2/3)*m^2) = {(C_M0 + np.sqrt(ALPHA)*C_M2).real:+.8f}")

xu_s, wu_s = np.polynomial.legendre.leggauss(24)
u_spts = np.array([-18.0, -10.0, -4.0, 0.0, 4.0, 12.0, 24.0, 38.0, 54.0])
sum1, sum2 = 0.0 + 0.0j, 0.0 + 0.0j
mmf_C1, mmf_C2 = 0.0 + 0.0j, 0.0 + 0.0j
for a, b in zip(u_spts[:-1], u_spts[1:]):
    us = 0.5 * (b - a) * xu_s + 0.5 * (b + a)
    ws = 0.5 * (b - a) * wu_s
    for uv, wv in zip(us, ws):
        cl = np.exp(uv)
        p1, p2 = pi_mink_uhp(0.0, cl)
        sum1 += wv * np.exp(-uv) * p1
        sum2 += wv * np.exp(-uv) * p2
        mmf_C1 += (1.0 / (2.0 * np.pi)) * wv * np.exp(-uv) * p1 * special.exp1(1j * ALPHA * p1 / (cl**(2.0 / 3.0)))
        mmf_C2 += (1.0 / (2.0 * np.pi)) * wv * np.exp(-uv) * p2 * special.exp1(1j * ALPHA * p2 / (cl**(2.0 / 3.0)))

exact_s1 = -5.0j / (6.0 * np.sqrt(3.0))
exact_s2 = -4.0j / (3.0 * np.sqrt(3.0))
err_s1 = abs(sum1 - exact_s1)
err_s2 = abs(sum2 - exact_s2)
print(f"  Sum rule 1: num = {sum1.real:+.3e}{sum1.imag:+.8f}j vs exact = {exact_s1.imag:+.8f}j (err = {err_s1:.2e})")
print(f"  Sum rule 2: num = {sum2.real:+.3e}{sum2.imag:+.8f}j vs exact = {exact_s2.imag:+.8f}j (err = {err_s2:.2e})")
print(f"  Sum total:  num = {(sum1+sum2).imag:+.8f}j vs -13i/(6*sqrt(3)) = {(exact_s1+exact_s2).imag:+.8f}j")
print(f"  MMF cutoff C_1^(III) = {mmf_C1.real:+.6f}{mmf_C1.imag:+.6f}j   (MMF Eq. 58: -0.0395 - 0.472j)")
print(f"  MMF cutoff C_2^(III) = {mmf_C2.real:+.6f}{mmf_C2.imag:+.6f}j   (MMF Eq. 58: -0.0634 - 0.703j)")
print(f"  MMF cutoff C_tot     = {(mmf_C1+mmf_C2).real:+.6f}{(mmf_C1+mmf_C2).imag:+.6f}j   (MMF Eq. 59: -0.103 - 1.18j)")

assert err_s1 < 1e-7 and err_s2 < 1e-7, "Exact polarization sum rule failed"
assert abs(mmf_C1.real - (-0.0395)) < 1e-3 and abs(mmf_C2.real - (-0.0634)) < 1e-3
assert abs((mmf_C1 + mmf_C2).imag - (-1.175)) < 2e-3


# ==============================================================================
# SUITE 2: Exact Double-Wick-Rotation Theorem & Cutoff-Free Evaluation
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 2: DOUBLE-WICK-ROTATION THEOREM & CUTOFF-FREE delta M^(III)")
print("=" * 78)

xg_m, wg_m = np.polynomial.legendre.leggauss(20)
xu_m, wu_m = np.polynomial.legendre.leggauss(14)
u_mpts = np.array([-16.0, -8.0, -3.0, 0.0, 4.0, 10.0, 18.0, 28.0, 40.0, 56.0])
C1_mink, C2_mink = 0.0 + 0.0j, 0.0 + 0.0j
for a, b in zip(u_mpts[:-1], u_mpts[1:]):
    us = 0.5 * (b - a) * xu_m + 0.5 * (b + a)
    ws = 0.5 * (b - a) * wu_m
    for uv, wv in zip(us, ws):
        cl = np.exp(uv)
        ts = np.log(max(1.0, cl**(2.0 / 3.0)))
        t_lo = min(-26.0 + min(0.0, ts), 2.0 * uv - 14.0)
        t_pts = np.unique(np.array([t_lo, t_lo + 10.0, -12.0 + ts, -5.0 + ts,
                                    0.0 + ts, 6.0 + ts, 16.0 + ts, 30.0 + ts, 44.0 + ts]))
        ys_l, wy_l = [], []
        for ta, tb in zip(t_pts[:-1], t_pts[1:]):
            t_arr = 0.5 * (tb - ta) * xg_m + 0.5 * (tb + ta)
            w_arr = 0.5 * (tb - ta) * wg_m
            ys_l.append(np.exp(t_arr))
            wy_l.append(w_arr)
        ys = np.concatenate(ys_l)
        wys = np.concatenate(wy_l)
        lams = 1j * ys
        zeta_m = ((V_G / cl)**(2.0 / 3.0))[:, None] * (1.0 - lams[None, :] / V_G[:, None])
        fp_m = fp_complex_lhp(zeta_m.ravel()).reshape(zeta_m.shape)
        p1 = (cl**(2.0 / 3.0)) * np.sum(BASE1_G[:, None] * fp_m, axis=0)
        p2 = (cl**(2.0 / 3.0)) * np.sum(BASE2_G[:, None] * fp_m, axis=0)
        i1 = np.sum(wys * ys * p1 / (lams - ALPHA * p1))
        i2 = np.sum(wys * ys * p2 / (lams - ALPHA * p2))
        C1_mink += (1j / (2.0 * np.pi)) * wv * np.exp(-uv) * i1
        C2_mink += (1j / (2.0 * np.pi)) * wv * np.exp(-uv) * i2

B1_0, B2_0 = compute_B_euclid(omega=0.0, alpha=ALPHA, use_Z=False)
B0 = B1_0 + B2_0
B1_0_Z, B2_0_Z = compute_B_euclid(omega=0.0, alpha=ALPHA, use_Z=True)
B0_Z = B1_0_Z + B2_0_Z

B1_ref, B2_ref = compute_B_euclid(omega=0.0, alpha=ALPHA, use_Z=False, n_kap=18, n_q=24)
B0_ref = B1_ref + B2_ref

diff_wick_1 = abs(C1_mink - (-1j * B1_0))
diff_wick_2 = abs(C2_mink - (-1j * B2_0))
print(f"  Minkowskian UHP (lam=+iy):   C1={C1_mink.real:+.2e}{C1_mink.imag:+.8f}j, C2={C2_mink.real:+.2e}{C2_mink.imag:+.8f}j")
print(f"  Euclidean Wick (-Q^2,+ikap): B1={B1_0:.8f}, B2={B2_0:.8f}, B^(0) = {B0:.8f}")
print(f"  Double-Wick contour agreement: |diff_1|={diff_wick_1:.2e}, |diff_2|={diff_wick_2:.2e}")
print(f"  Quadrature refinement check:   B^(0)_ref={B0_ref:.8f} (|diff|={abs(B0_ref-B0):.2e})")
print(f"  Exact-Z cutoff-free:         B1_Z={B1_0_Z:.8f}, B2_Z={B2_0_Z:.8f}, B^(0)_Z = {B0_Z:.8f} ({(B0_Z/B0-1)*100:+.4f}%)")
print(f"  Increase over MMF Im=1.175:  +{(B0/abs((mmf_C1+mmf_C2).imag)-1)*100:.2f}% (over printed 1.18: +{(B0/1.18-1)*100:.2f}%)")
print(f"  Exact Re C_tot^(III) = 0 identically (vs MMF cutoff artifact Re = -0.103)")

assert diff_wick_1 < 1e-7 and diff_wick_2 < 1e-7, "Double-Wick-rotation contour mismatch"
assert abs(C1_mink.real) < 1e-7 and abs(C2_mink.real) < 1e-7, "Real part must vanish identically"
assert abs(B0_ref - B0) < 1e-7, "Quadrature convergence check failed"

slope_exact = 13.0 / (12.0 * np.pi * np.sqrt(3.0))
print(f"\n  Small-alpha asymptotics B^(0)(alpha) = {slope_exact:.6f} * ln(1/alpha) + b_0:")
b0_vals = []
for alp in [1e-5, 1e-4, 1e-3, ALPHA, 1e-2]:
    b_a = sum(compute_B_euclid(omega=0.0, alpha=alp, use_Z=False, n_kap=12, n_q=16))
    b0_est = b_a - slope_exact * np.log(1.0 / alp)
    b0_vals.append(b0_est)
    print(f"    alpha={alp:.6e} | B^(0)(alpha)={b_a:.6f} | B^(0) - (13/(12*pi*sqrt(3)))*ln(1/alpha) = {b0_est:.6f}")
assert abs(b0_vals[0] - b0_vals[1]) < 2e-3, "Small-alpha log slope mismatch"

print("\n  Finite-chi UHP branch-cut screening (Term 1: lam = -u^2/(1+u) + i*y):")
print(f"    [Perturbative Ritus 1972 Re M^(1)/(alpha^2*chi*m^2) = -13/(36*sqrt(3)) = {-13/(36*np.sqrt(3)):+.6f}]")
kn_f, kw_f = np.polynomial.legendre.leggauss(48)
qn_f, qw_f = np.polynomial.legendre.leggauss(48)
re_list = []
chi_scan = [1e4, 1e5, 1e6, 1e7, 1e8]
for chi in chi_scan:
    lu_min = np.log(1e-4 / chi)
    lu_max = 3.0
    lu = 0.5 * (lu_max - lu_min) * kn_f + 0.5 * (lu_max + lu_min)
    dlu = 0.5 * (lu_max - lu_min) * kw_f
    u_arr = np.exp(lu)
    cl_arr = u_arr * chi / (1.0 + u_arr)
    t1_tot = 0.0 + 0.0j
    for idx in range(len(u_arr)):
        u = u_arr[idx]
        cl = cl_arr[idx]
        lam0 = -(u**2) / (1.0 + u)
        p1_0, _ = pi_mink_uhp(0.0, cl)
        y_scale = max(ALPHA * abs(p1_0), abs(lam0), 1e-20)
        s_max = max(18.0, np.log(max(1e4, 1e4 * cl**(2.0 / 3.0)) / y_scale))
        s_min = -14.0
        s_arr = 0.5 * (s_max - s_min) * qn_f + 0.5 * (s_max + s_min)
        ds_arr = 0.5 * (s_max - s_min) * qw_f
        ys = y_scale * np.exp(s_arr)
        dys = ys * ds_arr
        lams = lam0 + 1j * ys
        zeta_y = ((V_G / cl)**(2.0 / 3.0))[:, None] * (1.0 - lams[None, :] / V_G[:, None])
        fpy = fp_complex_lhp(zeta_y.ravel()).reshape(zeta_y.shape)
        p1_y = (cl**(2.0 / 3.0)) * np.sum(BASE1_G[:, None] * fpy, axis=0)
        p2_y = (cl**(2.0 / 3.0)) * np.sum(BASE2_G[:, None] * fpy, axis=0)
        I_tot = np.sum((p1_y / (lams - ALPHA * p1_y) + p2_y / (lams - ALPHA * p2_y)) * dys)
        w_u = (1.0 / chi) * (u / (1.0 + u)**2) * ((u**2 + 2.0 * u + 2.0) / (2.0 * u**2)) * dlu[idx]
        t1_tot += (1j / (2.0 * np.pi)) * w_u * I_tot
    re_list.append(t1_tot.real)
    print(f"    chi={chi:7.1e} (g={ALPHA*chi**(2/3):7.2f}) | C_tot^(III,cut) = {t1_tot.real:+.6f}{t1_tot.imag:+.6f}j")

slope_re = np.log(abs(re_list[-1] / re_list[0])) / np.log(chi_scan[-1] / chi_scan[0])
print(f"  Verified Re screening exponent d ln|Re C| / d ln chi = {slope_re:+.4f} (analytic -1/3 = -0.3333)")
assert abs(slope_re - (-1.0 / 3.0)) < 0.015, "Re screening exponent mismatch"


# ==============================================================================
# SUITE 3: Zero-Cutoff Direct mu_1-Contour Test of Single-Leg r-Bubble Insertions
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 3: ZERO-CUTOFF 4-LOOP+ SCALING OF SINGLE-LEG r-BUBBLE INSERTIONS IN Pi_{1,2}")
print("=" * 78)
print("  [Scope: single-leg r-bubble self-energy insertions onto one fermion leg of Pi_{1,2};")
print("   ladder, 1PI vertex, crossed-photon, and 3-photon topologies are NOT tested here.]")

# 3a. Exact convergent zero-cutoff Euclidean constants I_r = sum_j int_0^inf (dkap/kap^(r+1)) [pi_j^E(0,kap)]^r
xu_i, wu_i = np.polynomial.legendre.leggauss(24)
u_ipts = np.array([-16.0, -8.0, -3.0, 0.0, 4.0, 10.0, 18.0, 30.0, 46.0])
I_exact = {}
print("  Exact zero-cutoff convergent Euclidean constants I_r = sum_j int (dkap/kap^(r+1)) [pi_j^E(0,kap)]^r:")
for r in [2, 3, 4]:
    I1, I2 = 0.0, 0.0
    for a, b in zip(u_ipts[:-1], u_ipts[1:]):
        us = 0.5 * (b - a) * xu_i + 0.5 * (b + a)
        ws = 0.5 * (b - a) * wu_i
        for uv, wv in zip(us, ws):
            p1, p2 = pi_eucl_0(np.exp(uv))
            I1 += wv * np.exp(-r * uv) * (p1**r)
            I2 += wv * np.exp(-r * uv) * (p2**r)
    I_exact[r] = I1 + I2
    print(f"    r={r} (L={r+2} loops): I1={I1:.8f}, I2={I2:.8f}, I_tot={I_exact[r]:.8f}")

# 3b. Direct zero-cutoff numerical mu_1-contour integration of:
#     delta K_e^(r)(s_1, chi_1) / alpha^(r+1)
#       = i * int_{-inf+i*eta}^{inf+i*eta} (dmu_1 / 2pi) exp(-i*mu_1*s_1) / mu_1^2 * [M_{V2}^(r)(mu_1, chi_1) / alpha^(r+1)]
#     with NO hand-imposed sigma_max, NO sigma_min, NO theta(s_1 - omega_in), and NO pole approximation on Pi_j!
xu_3, wu_3 = np.polynomial.legendre.leggauss(6)
xy_3, wy_3 = np.polynomial.legendre.leggauss(8)


def M_V2_r_exact_uhp(mu1_over_m2, chi1, r_list):
    """Exact cutoff-free UHP branch-cut M_{V2}^(r)(mu1, chi1) / (alpha^(r+1)*m^2) including MF21 Eq. (26c) mu1 term."""
    lk0 = -np.log(chi1)
    u_breaks = np.unique(np.array([lk0 - 8.0, lk0 - 3.0, lk0 + 0.0, lk0 + 3.0, lk0 + 7.0, min(3.0, lk0 + 13.0)]))
    lu_list, dlu_list = [], []
    for a, b in zip(u_breaks[:-1], u_breaks[1:]):
        lu_list.append(0.5 * (b - a) * xu_3 + 0.5 * (b + a))
        dlu_list.append(0.5 * (b - a) * wu_3)
    lu = np.concatenate(lu_list)
    dlu = np.concatenate(dlu_list)
    u_arr = np.exp(lu)
    cl_arr = u_arr * chi1 / (1.0 + u_arr)
    tots = {r: 0.0 + 0.0j for r in r_list}
    for idx in range(len(u_arr)):
        u = u_arr[idx]
        cl = cl_arr[idx]
        lam_star = -(u**2) / (1.0 + u) + (u / (1.0 + u)) * mu1_over_m2
        y_scale = max(abs(lam_star), 1e-20)
        s_pts = np.unique(np.array([-8.0, -2.0, 1.0, 5.0, max(12.0, np.log(max(1e3, 1e3 * cl**(2.0 / 3.0)) / y_scale))]))
        ys_l, dys_l = [], []
        for sa, sb in zip(s_pts[:-1], s_pts[1:]):
            sa_arr = 0.5 * (sb - sa) * xy_3 + 0.5 * (sb + sa)
            ds_arr = 0.5 * (sb - sa) * wy_3
            y_sub = y_scale * np.exp(sa_arr)
            ys_l.append(y_sub)
            dys_l.append(y_sub * ds_arr)
        ys = np.concatenate(ys_l)
        dys = np.concatenate(dys_l)
        lams = lam_star + 1j * ys
        zeta = ((V_G / cl)**(2.0 / 3.0))[:, None] * (1.0 - lams[None, :] / V_G[:, None])
        fp = fp_lhp_exact(zeta.ravel()).reshape(zeta.shape)
        p1 = (cl**(2.0 / 3.0)) * np.sum(BASE1_G[:, None] * fp, axis=0)
        p2 = (cl**(2.0 / 3.0)) * np.sum(BASE2_G[:, None] * fp, axis=0)
        c_tilde = (u**2 + 2.0 * u + 2.0) / (2.0 * u**2)
        c_mu = (u**2 + u + 2.0) / (2.0 * u * (1.0 + u))
        num_fac = c_tilde * lams - c_mu * mu1_over_m2
        w_u = (u / (1.0 + u)**2) * dlu[idx]
        for r in r_list:
            I_y = np.sum(num_fac * (p1**r + p2**r) / (lams**(r + 1)) * dys)
            tots[r] += (1j / (2.0 * np.pi)) * w_u * I_y
    return tots


# First cross-check Minkowski UHP vs Euclidean double-Wick at mu1 = +i*chi1^(2/3)*m^2 (chi1=1e7, r=2):
m_chk_uhp = M_V2_r_exact_uhp(1j * (1e7)**(2.0 / 3.0), 1e7, [2])[2] / 1e7
# Exact Euclidean evaluation at omega = chi1^(-1/3):
xg_e, wg_e = np.polynomial.legendre.leggauss(16)
xu_e, wu_e = np.polynomial.legendre.leggauss(12)
u_epts = np.array([-14.0, -6.0, -2.0, 0.0, 3.0, 8.0, 16.0, 28.0])
m_chk_euc = 0.0
om_chk = (1e7)**(-1.0 / 3.0)
for a, b in zip(u_epts[:-1], u_epts[1:]):
    us = 0.5 * (b - a) * xu_e + 0.5 * (b + a)
    ws = 0.5 * (b - a) * wu_e
    for uv, wv in zip(us, ws):
        kap = np.exp(uv)
        qmin = om_chk * kap
        t0_e = np.log(qmin)
        ts_e = np.log(max(1.0, kap**(2.0 / 3.0)))
        t_pts_e = np.unique(np.array([t0_e, t0_e + 1.5, t0_e + 4.0, t0_e + 9.0,
                                      max(t0_e + 15.0, ts_e + 6.0), max(t0_e + 25.0, ts_e + 20.0)]))
        ql, wl = [], []
        for ta, tb in zip(t_pts_e[:-1], t_pts_e[1:]):
            ql.append(np.exp(0.5 * (tb - ta) * xg_e + 0.5 * (tb + ta)))
            wl.append(0.5 * (tb - ta) * wg_e)
        qs = np.concatenate(ql)
        ws_q = np.concatenate(wl)
        am = ((V_G / kap)**(2.0 / 3.0))[:, None] * (1.0 + qs[None, :] / V_G[:, None])
        fm = fp_eucl_vec(am.ravel()).reshape(am.shape)
        p1e = (kap**(2.0 / 3.0)) * np.sum(BASE1_G[:, None] * fm, axis=0)
        p2e = (kap**(2.0 / 3.0)) * np.sum(BASE2_G[:, None] * fm, axis=0)
        wte = 1.0 - qmin / qs
        m_chk_euc += wv * np.exp(-uv) * np.sum(ws_q * (1.0 / (2.0 * np.pi)) * wte * (p1e**2 + p2e**2) / qs)
rel_chk3 = abs(m_chk_uhp.imag - m_chk_euc) / m_chk_euc
print(f"\n  Off-shell M_V2^(2)(+i*chi1^(2/3), chi1=1e7)/(alpha^3*chi1*m^2) cross-check:")
print(f"    Minkowski UHP = {m_chk_uhp.real:+.3e}{m_chk_uhp.imag:+.6f}j vs Euclidean = {m_chk_euc:+.6f} (rel diff = {rel_chk3:.2e})")
assert rel_chk3 < 2e-3, "Suite 3 Minkowski vs Euclidean off-shell mismatch"

# Direct numerical mu_1-contour integration along mu_1 = (chi1^(2/3)/S_hat)*(xi + i), xi in (-inf, inf):
th_g, wth_g = np.polynomial.legendre.leggauss(20)
thetas = 0.5 * np.pi * th_g
dthetas = 0.5 * np.pi * wth_g
xis = 2.0 * np.tan(thetas)
wxis = 2.0 / (np.cos(thetas)**2) * dthetas


def delta_Ke_direct_contour(chi1, r_list, S_hat=1.0):
    """Direct zero-cutoff mu_1-contour integral for delta K_e^(r)(s_1 = S_hat/(m^2*chi1^(2/3)), chi_1) / alpha^(r+1)."""
    scale = (chi1**(2.0 / 3.0)) / S_hat
    dKe = {r: 0.0 + 0.0j for r in r_list}
    for xi, wxi in zip(xis, wxis):
        mu1 = scale * (xi + 1j)
        Mdict = M_V2_r_exact_uhp(mu1, chi1, r_list)
        # +i * (dmu_1 / 2pi) * exp(-i*mu_1*s_1) / mu_1^2 * M_V2
        ker = 1j * (wxi / (2.0 * np.pi)) * np.exp(-1j * (xi + 1j)) / (scale * (xi + 1j)**2)
        for r in r_list:
            dKe[r] += ker * Mdict[r]
    return dKe


chis_p = [1e5, 1e7, 1e9, 1e11]
r_list = [1, 2, 3]
res_dKe = {r: [] for r in r_list}
print("\n  Direct zero-cutoff mu_1-contour integral delta K_e^(r)(S_hat=1, chi_1) / alpha^(r+1):")
for chi1 in chis_p:
    dKe_c = delta_Ke_direct_contour(chi1, r_list, S_hat=1.0)
    for r in r_list:
        res_dKe[r].append(dKe_c[r])
    ana2 = I_exact[2] / (2.0 * np.pi * 2.0 * 1.0 * special.factorial(2)) * (chi1**(2.0 / 3.0))
    ana3 = -I_exact[3] / (2.0 * np.pi * 3.0 * 2.0 * special.factorial(3)) * chi1
    print(f"    chi_1={chi1:7.1e} | r=1: {dKe_c[1].real:+.4e} | r=2: {dKe_c[2].real:+.4e} (ratio/asym={dKe_c[2].real/ana2:.4f}) | r=3: {dKe_c[3].real:+.4e} (ratio/asym={dKe_c[3].real/ana3:.4f})")

print("  Direct zero-cutoff scaling slopes d ln|delta K_e^(r)| / d ln chi_1 over [1e9, 1e11] (on-shell S_hat=1.0):")
for r in r_list:
    vals = [abs(v) for v in res_dKe[r]]
    slope_hi = np.log(vals[-1] / vals[-2]) / np.log(chis_p[-1] / chis_p[-2])
    expected = r / 3.0
    L_loops = r + 2
    if r == 1:
        print(f"    L={L_loops} loops (r={r}): |dKe(1e5)|={vals[0]:.3e}, |dKe(1e11)|={vals[-1]:.3e} | slope={slope_hi:.4f} (expected 1/3 + O(1/ln chi_1))")
    else:
        print(f"    L={L_loops} loops (r={r}): |dKe(1e5)|={vals[0]:.3e}, |dKe(1e11)|={vals[-1]:.3e} | slope={slope_hi:.4f} (exact r/3={expected:.4f})")
        assert abs(slope_hi - expected) < 0.025, f"Direct zero-cutoff scaling slope mismatch for r={r}"

S_dressed = 1.0 + ALPHA * abs(K1)
dKe_dr_a = delta_Ke_direct_contour(1e9, [2], S_hat=S_dressed)[2]
dKe_dr_b = delta_Ke_direct_contour(1e11, [2], S_hat=S_dressed)[2]
slope_r2_dressed = np.log(abs(dKe_dr_b) / abs(dKe_dr_a)) / np.log(1e11 / 1e9)
print(f"  Dressed-pole (l^2 = Pi_1) 4-loop (r=2) direct zero-cutoff slope: {slope_r2_dressed:.4f} (shift in S_hat = {ALPHA*abs(K1):.4f} << 1)")
assert abs(slope_r2_dressed - 2.0 / 3.0) < 0.025


# ==============================================================================
# SUITE 4: Null-Shift Identity, On-Pole Fixed Point vs Bare-Shell, & Rainbows
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 4: NULL-SHIFT THEOREM, ON-POLE FIXED POINT, & RAINBOW SUPPRESSION")
print("=" * 78)

u_chk = np.logspace(-6, 6, 25)
chi_chk = 1e10
M_lin_q = -1j * B0 * (ALPHA**2) * (chi_chk / (1.0 + u_chk))
M_lin_p = -1j * B0 * (ALPHA**2) * chi_chk
residual_lin = np.max(np.abs(((1.0 + u_chk) / u_chk) * M_lin_q - M_lin_p / u_chk) / np.abs(M_lin_p / u_chk))
print(f"  On-pole linear null-shift phase cancellation max rel residual: {residual_lin:.2e}")
assert residual_lin < 1e-14

wn_r, ww_r = np.polynomial.legendre.leggauss(128)
wu_r = 0.5 * 36.0 * wn_r
dwu_r = 0.5 * 36.0 * ww_r
u_r = np.exp(wu_r)
kern_u = (u_r / (1.0 + u_r)**2) * ((u_r**2 + 2.0 * u_r + 2.0) / (1.0 + u_r)) * (u_r**(-2.0 / 3.0)) * dwu_r
C_eff = C_M0 + np.sqrt(ALPHA) * C_M2
dz_23 = C_eff * ALPHA * ((1.0 + u_r)**(1.0 / 3.0) - 1.0) / (u_r**(1.0 / 3.0))
ratio_rb = np.sum(kern_u * fp_complex_lhp(dz_23)) / np.sum(kern_u * fp_complex_lhp(np.zeros_like(u_r)))
print(f"  On-pole nonlinear chi^(2/3) rainbow shift (chi->inf): M^(0)_rb/M^(0)_bare = {ratio_rb.real:.6f}{ratio_rb.imag:+.6f}j ({(ratio_rb.real-1)*100:+.4f}%)")
assert abs(ratio_rb.real - 1.0) < 0.01 and abs(ratio_rb.imag) < 1e-5

# Bare-shell off-shell fixed point using exact MF21 Eq. (26c) kernel (including (1 - omega*kappa/Q^2)):
B_cur = B0
for _ in range(12):
    b1_it, b2_it = compute_B_euclid(omega=ALPHA**2 * B_cur, alpha=ALPHA, use_Z=False, include_mu_term=True)
    B_prev = B_cur
    B_cur = b1_it + b2_it
    if abs(B_cur - B_prev) < 1e-11:
        break
fp_res_bare = abs(B_cur - B_prev)
B_DS_bare = B_cur
B1_DS_bare, B2_DS_bare = b1_it, b2_it

B_cur_z = B0_Z
for _ in range(12):
    b1_iz, b2_iz = compute_B_euclid(omega=ALPHA**2 * B_cur_z, alpha=ALPHA, use_Z=True, include_mu_term=True)
    B_prev_z = B_cur_z
    B_cur_z = b1_iz + b2_iz
    if abs(B_cur_z - B_prev_z) < 1e-11:
        break
fp_res_bare_Z = abs(B_cur_z - B_prev_z)
B_DS_bare_Z = B_cur_z

B_bare_at_B0 = sum(compute_B_euclid(omega=ALPHA**2 * B0, alpha=ALPHA, use_Z=False, include_mu_term=True))
dw = 1e-4 * ALPHA**2 * B0
bp_w = sum(compute_B_euclid(omega=ALPHA**2 * B0 + dw, alpha=ALPHA, use_Z=False, include_mu_term=True))
bm_w = sum(compute_B_euclid(omega=ALPHA**2 * B0 - dw, alpha=ALPHA, use_Z=False, include_mu_term=True))
dM_dp2 = -(ALPHA**2) * (bp_w - bm_w) / (2.0 * dw)

print(f"  On-pole fixed point (Z=1 / exact Z):       B^(0) = {B0:.6f} / {B0_Z:.6f} (unchanged: omega=0 on pole)")
print(f"  Bare-shell amplitude at on-pole B^(0):     B(alpha^2*B^(0)) = {B_bare_at_B0:.6f} ({(B_bare_at_B0/B0-1)*100:+.3f}%)")
print(f"  Bare-shell iterated FP (Z=1, exact MF21):  B_DS^(bare) = {B_DS_bare:.6f} (B1={B1_DS_bare:.6f}, B2={B2_DS_bare:.6f}, {(B_DS_bare/B0-1)*100:+.3f}%)")
print(f"  Bare-shell iterated FP (ex Z, exact MF21): B_DS^(bare)_Z = {B_DS_bare_Z:.6f} ({(B_DS_bare_Z/B0_Z-1)*100:+.3f}%)")
print(f"  Width-scale residue slope |dM^(III)/dp^2| at omega=alpha^2*B^(0): {abs(dM_dp2):.5f} (chi-independent, O(alpha*ln^2(1/alpha)))")

print("  Exact MF21 Eq. (26c) off-shell profile B(omega; alpha) [Z=1]:")
for om in [0.0, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1]:
    b1_o, b2_o = compute_B_euclid(omega=om, alpha=ALPHA, use_Z=False, include_mu_term=True, n_kap=12, n_q=16)
    print(f"    omega={om:7.1e} | B1={b1_o:.6f} | B2={b2_o:.6f} | B_tot={b1_o+b2_o:.6f}")

assert fp_res_bare < 1e-10 and abs(B_DS_bare - 1.2461) < 5e-4
assert fp_res_bare_Z < 1e-10 and abs(B_DS_bare_Z - 1.2488) < 5e-4
assert abs(dM_dp2) < 0.08


# ==============================================================================
# SUITE 5: Coupled Bare-Vertex Photon Polarization, Exact WTI Diagnostic, &
#          Bare-Vertex Truncation Asymptotics (NOT Physical QED Predictions)
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 5: BARE-VERTEX PHOTON POLARIZATION, EXACT WTI DIAGNOSTIC & TRUNCATION ASYMPTOTICS")
print("=" * 78)


def eval_photon_ds_and_wti(cl, B_val=B0):
    """Exact transverse eigenvalues Pi_{1,2}^DS(0, chi_l) and exact WTI residual -ltil^2 * Pi_hat(ltil^2, chi_l)."""
    ltil = 2j * B_val * (ALPHA**2) * cl
    zeta = (V_G / cl)**(2.0 / 3.0) * (1.0 - ltil / V_G)
    fp = fp_complex_lhp(zeta)
    P1 = ALPHA * (cl**(2.0 / 3.0)) * np.sum(BASE1_G * fp)
    P2 = ALPHA * (cl**(2.0 / 3.0)) * np.sum(BASE2_G * fp)
    f1 = f1_complex_lhp(zeta)
    ph = ALPHA * np.sum(BASE_HAT_G * (f1 - np.log(1.0 - ltil / V_G)))
    wti_res = -ltil * ph
    return P1, P2, wti_res


lcl_01 = optimize.brentq(lambda x: abs(eval_photon_ds_and_wti(10.0**x)[2]) / abs(eval_photon_ds_and_wti(10.0**x)[0]) - 0.1, 6.0, 9.0)
lcl_10 = optimize.brentq(lambda x: abs(eval_photon_ds_and_wti(10.0**x)[2]) / abs(eval_photon_ds_and_wti(10.0**x)[0]) - 1.0, 8.0, 11.0)
lcl_10_Z = optimize.brentq(lambda x: abs(eval_photon_ds_and_wti(10.0**x, B0_Z)[2]) / abs(eval_photon_ds_and_wti(10.0**x, B0_Z)[0]) - 1.0, 8.0, 11.0)
lcl_10_p2 = optimize.brentq(lambda x: abs(eval_photon_ds_and_wti(10.0**x)[2]) / abs(eval_photon_ds_and_wti(10.0**x)[1]) - 1.0, 8.0, 12.0)
chi_wti_01 = 10.0**lcl_01
chi_wti_10 = 10.0**lcl_10
chi_wti_10_Z = 10.0**lcl_10_Z
chi_wti_10_p2 = 10.0**lcl_10_p2
chi_eta1 = (B0 * ALPHA**2)**(-3.0)

print("  Exact Ward-Takahashi breakdown scales for bare-vertex photon loop:")
print(f"    |WTI_res|/|Pi_1^DS| = 0.10 (Z=1):     chi_0.1    = {chi_wti_01:.4e} (g = {ALPHA*chi_wti_01**(2/3):.3e}, eta_q = {B0*ALPHA**2*chi_wti_01**(1/3):.4f})")
print(f"    |WTI_res|/|Pi_1^DS| = 1.00 (Z=1):     chi_WTI    = {chi_wti_10:.4e} (g = {ALPHA*chi_wti_10**(2/3):.3e}, eta_q = {B0*ALPHA**2*chi_wti_10**(1/3):.4f})")
print(f"    |WTI_res|/|Pi_1^DS| = 1.00 (exact Z): chi_WTI_Z  = {chi_wti_10_Z:.4e}")
print(f"    |WTI_res|/|Pi_2^DS| = 1.00 (Z=1):     chi_WTI_P2 = {chi_wti_10_p2:.4e} (chi_3 / chi_WTI_P2 = {chi_eta1/chi_wti_10_p2:.1f})")
print(f"    Ratio chi_3 / chi_WTI = {chi_eta1 / chi_wti_10:.1f}  (WTI breaks down {chi_eta1/chi_wti_10:.0f}x BEFORE bare-vertex Regime IV!)")

plat_im = -1.0 / (6.0 * ALPHA**3 * B0**2)
pref_re = 1.0 / (np.pi * ALPHA**3 * B0**2)
biref_asym = 1.0 / (2.0 * np.pi * ALPHA**3 * B0**2)
c_Pi_1_ana = np.log(2.0) + (2.0 / 3.0) * GAMMA_E + (1.0 / 3.0) * np.log(3.0) - 7.0 / 6.0
c_Pi_2_ana = np.log(2.0) + (2.0 / 3.0) * GAMMA_E + (1.0 / 3.0) * np.log(3.0) - 2.0 / 3.0
plat_im_Z = -1.0 / (6.0 * ALPHA**3 * B0_Z**2)

print(f"\n  Mathematical asymptotics of bare-vertex truncation ONLY (UNCONTROLLED: |WTI_res|/|Pi_1| >> 1, NOT physical QED):")
print(f"    Bare-vertex Im plateau -1/(6*alpha^3*B^(0)^2) = {plat_im:.6e} m^2  [exact Z: {plat_im_Z:.6e} m^2]")
print(f"    Bare-vertex Re prefactor 1/(pi*alpha^3*B^(0)^2) = {pref_re:.6e} m^2")
print(f"    Bare-vertex Re splitting Re[Pi_2 - Pi_1] -> {biref_asym:.6e} m^2")
print(f"    Exact analytic bare-vertex constants: c_Pi_1 = {c_Pi_1_ana:.6f}, c_Pi_2 = {c_Pi_2_ana:.6f}, diff = {c_Pi_2_ana - c_Pi_1_ana:.6f}")

print("\n  Bare-vertex Pi_{1,2}^DS(0, chi_l) and EXACT Ward-Takahashi residual ratio |WTI_res|/|Pi_1^DS|:")
for cl in [1e2, 1e4, 1e6, 1e8, 1e9, 1e10, 1e12, 1e14, 1e16, 1e18]:
    eta_q = B0 * (ALPHA**2) * (cl**(1.0 / 3.0))
    P1, P2, wti_res = eval_photon_ds_and_wti(cl, B0)
    wti_rat = abs(wti_res) / abs(P1)
    c1_n = P1.real / pref_re - np.log(max(eta_q, 1e-30))
    c2_n = P2.real / pref_re - np.log(max(eta_q, 1e-30))
    flag = "CONTROLLED  " if wti_rat < 1.0 else "UNCONTROLLED"
    if cl >= 1e12:
        print(f"    chi_l={cl:7.1e} (eta_q={eta_q:6.2f}) | Im1/plat={P1.imag/plat_im:.5f}, Im2/Im1={P2.imag/P1.imag:.5f} | c1={c1_n:+.5f}, c2={c2_n:+.5f} | |WTI|/|P1|={wti_rat:.2e} [{flag}]")
    else:
        print(f"    chi_l={cl:7.1e} (eta_q={eta_q:6.2e}) | P1={P1.real:+.3e}{P1.imag:+.3e}j | Im2/Im1={P2.imag/P1.imag:.5f} | |WTI|/|P1|={wti_rat:.2e} [{flag}]")
    if cl == 1e18:
        assert abs(P1.imag / plat_im - 1.0) < 2e-4, "Bare-vertex Im plateau check failed"
        assert abs(P2.imag / P1.imag - 1.0) < 2e-4, "Bare-vertex dichroism limit failed"
        assert abs(c1_n - c_Pi_1_ana) < 2e-4 and abs(c2_n - c_Pi_2_ana) < 2e-4, "Bare-vertex c_Pi constants failed"

print("\n  Dressed photon dispersion fixed point l^2 = Pi_1^DS(l^2, chi_l) vs bare-shell Pi_1^DS(0, chi_l):")
max_pole_shift = 0.0
for cl in [1e2, 1e6, 1e8, 1e9, 1e10, 1e12, 1e14, 1e16]:
    ltil0 = 2j * B0 * (ALPHA**2) * cl
    P1_0 = ALPHA * (cl**(2.0 / 3.0)) * np.sum(BASE1_G * fp_complex_lhp((V_G / cl)**(2.0 / 3.0) * (1.0 - ltil0 / V_G)))
    l2 = P1_0
    for _ in range(8):
        l2 = ALPHA * (cl**(2.0 / 3.0)) * np.sum(BASE1_G * fp_complex_lhp((V_G / cl)**(2.0 / 3.0) * (1.0 - (l2 + ltil0) / V_G)))
    rel_s = abs(l2 - P1_0) / abs(P1_0)
    max_pole_shift = max(max_pole_shift, rel_s)
    tag = "(controlled)" if cl < chi_wti_10 else "(bare-vtx trunc only)"
    print(f"    chi_l={cl:7.1e} | Pi1^DS(0)={P1_0.real:+.4e}{P1_0.imag:+.4e}j | pole l^2={l2.real:+.4e}{l2.imag:+.4e}j | rel shift={rel_s:.3e} {tag}")
assert max_pole_shift < 2e-3, "Dressed photon pole shift exceeded bound"

b1_fb, b2_fb = compute_B_euclid(omega=0.0, alpha=ALPHA, use_Z=False, dressed_ph_B=B0)
B_fb = b1_fb + b2_fb
fb_rel = (B_fb / B0 - 1.0)
print(f"\n  Upper-bound photon-to-electron feedback on B^(0): B_fb={B_fb:.8f} vs B^(0)={B0:.8f} (rel diff = {fb_rel*100:+.5f}%)")
print("  [Note: B^(0) is formed at kappa ~ 1 << chi_WTI, so it is insensitive to photon WTI breakdown at chi_l >= chi_WTI.]")
assert abs(fb_rel) < 2e-3, "Photon-to-electron feedback exceeded expected bound"


# ==============================================================================
# SUITE 6: Bare-Vertex Coupled-DS Regime Table with Exact WTI Validity Flag
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 6: BARE-VERTEX COUPLED-DS REGIME TABLE WITH EXACT WTI DIAGNOSTIC")
print("=" * 78)

chi_g1 = ALPHA**(-1.5)
chi_gPi1 = ALPHA**(-3.0)
chi_cross_im = (abs((C_M0 + np.sqrt(ALPHA) * C_M2).imag) / (B0 * ALPHA))**3.0
print("  Characteristic crossover & validity scales:")
print(f"    g = alpha*chi^(2/3) = 1:              chi_1   = alpha^(-3/2)         = {chi_g1:.3e}")
print(f"    |Im delta M^(III)| = |Im(M0+MII)|:    chi_*                          = {chi_cross_im:.3e}  (g_*   = {ALPHA*chi_cross_im**(2/3):.2f})")
print(f"    g_Pi = alpha*chi^(1/3) = 1:           chi_2   = alpha^(-3)           = {chi_gPi1:.3e}  (g_2   = {ALPHA*chi_gPi1**(2/3):.1f})")
print(f"    |WTI_res|/|Pi_1^DS| = 0.10:           chi_0.1                        = {chi_wti_01:.3e}  (g_0.1 = {ALPHA*chi_wti_01**(2/3):.2e})")
print(f"    |WTI_res|/|Pi_1^DS| = 1.00 (BREAKDOWN): chi_WTI                      = {chi_wti_10:.3e}  (g_WTI = {ALPHA*chi_wti_10**(2/3):.2e})")
print(f"    eta_q = 1 (bare-vtx trunc ONLY):      chi_3   = (B^(0)*alpha^2)^(-3) = {chi_eta1:.3e}  (g_3   = {ALPHA*chi_eta1**(2/3):.2e})")

print("\n  chi       | Regime / Status    |    g     |   g_Pi   | |WTI|/P1 | Re[M_e]/m^2 | -Im[M_e]/m^2 | Re[Pi_1]/m^2 | -Im[Pi_1]/m^2")
print("  " + "-" * 124)
for chi in [1e2, 1.6e3, 1e5, 2.57e6, 1e8, 1e9, 1e10, 1e12, 1e14, 1e16]:
    g = ALPHA * chi**(2.0 / 3.0)
    g_Pi = ALPHA * chi**(1.0 / 3.0)
    eta_q = B0 * (ALPHA**2) * chi**(1.0 / 3.0)
    sw = g / (1.0 + g)
    Re_Me = (C_M0.real + sw * np.sqrt(ALPHA) * C_M2.real) * ALPHA * (chi**(2.0 / 3.0))
    Im_M02 = (C_M0.imag + sw * np.sqrt(ALPHA) * C_M2.imag) * ALPHA * (chi**(2.0 / 3.0))
    Im_M3 = -B0 * (ALPHA**2) * chi * (g / (1.0 + g))
    NegIm_Me = -(Im_M02 + Im_M3)

    P1, _, wti_res = eval_photon_ds_and_wti(chi, B0)
    wti_rat = abs(wti_res) / abs(P1)

    if g < 0.5:
        reg = "I   (pert)        "
    elif g_Pi < 0.5:
        reg = "II  (ok, b-vtx)   "
    elif wti_rat < 1.0:
        reg = "IIIa(ok, b-vtx)   "
    elif eta_q < 1.0:
        reg = "IIIb(WTI>=1*)     "
    else:
        reg = "IV* (trunc-only)  "
    print(f"  {chi:9.2e} | {reg} | {g:8.2e} | {g_Pi:8.2e} | {wti_rat:8.2e} | {Re_Me:+11.3e} | {NegIm_Me:12.3e} | {P1.real:+12.3e} | {-P1.imag:13.3e}")

print("  * Entries with |WTI|/P1 >= 1 (chi >= chi_WTI = 3.92e+09) are uncontrolled bare-vertex truncation")
print("    extrapolations, NOT physical QED predictions. Electron columns use smooth g/(1+g) interpolation")
print("    between exact g<<1 and g>>1 asymptotes; photon columns evaluate exact bare-vertex Pi^(1)(ltil).")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL 6 VERIFICATION SUITES PASSED (0 ERRORS) IN {elapsed:.2f} s")
print("=" * 78)
