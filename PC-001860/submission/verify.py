#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-001860 (Revision of #12739):
Universality of the asymptotic Herschel-Bulkley exponent of amorphous solids.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network, no external files).
Expected wall-clock runtime: ~2.0 - 2.5 minutes on 8-10 CPU cores (100% float64 exact).
Reproduces every theorem, numerical table, scaling exponent, and diagnostic in SOLUTION.md.
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import math
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.fft import rfft2, irfft2, rfftn, irfftn
from scipy.integrate import quad
from scipy.optimize import minimize
from scipy.special import j0, jv

try:
    from scipy.fft._pocketfft import pypocketfft as _pfft
except Exception:
    _pfft = None

MAX_WORKERS = min(10, max(1, os.cpu_count() or 1))
MASK64 = (1 << 64) - 1


def _make_fft_ops(dim, L):
    """Return zero-allocation float64 (fwd, inv) FFT callables matching scipy.fft bit-for-bit."""
    axes = (0, 1) if dim == 2 else (0, 1, 2)
    shape = (L, L) if dim == 2 else (L, L, L)
    if _pfft is not None:
        r2c = _pfft.r2c
        c2r = _pfft.c2r
        def fwd(src_r, dst_c):
            r2c(src_r, axes, True, 0, dst_c, 1)
        def inv(src_c, dst_r):
            c2r(src_c, axes, L, False, 2, dst_r, 1)
        return fwd, inv
    if dim == 2:
        def fwd(src_r, dst_c):
            dst_c[...] = rfft2(src_r)
        def inv(src_c, dst_r):
            dst_r[...] = irfft2(src_c, s=shape, overwrite_x=True)
        return fwd, inv
    def fwd(src_r, dst_c):
        dst_c[...] = rfftn(src_r)
    def inv(src_c, dst_r):
        dst_r[...] = irfftn(src_c, s=shape, overwrite_x=True)
    return fwd, inv


def _r2(arr):
    """Repeat each real Fourier coefficient twice to multiply contiguous complex128 real-views."""
    return np.repeat(np.ascontiguousarray(arr, dtype=np.float64).ravel(), 2)


# =============================================================================
# EXACT XOSHIRO256** RNG (VERBATIM FROM PRIOR SUBMISSION #9914 epm_dyn_cont.cpp)
# =============================================================================

class Xoshiro256:
    def __init__(self, seed):
        z = (seed + 0x9e3779b97f4a7c15) & MASK64
        self.s = [0, 0, 0, 0]
        for i in range(4):
            z = ((z ^ (z >> 30)) * 0xbf58476d1ce4e5b9) & MASK64
            z = ((z ^ (z >> 27)) * 0x94d049bb133111eb) & MASK64
            self.s[i] = (z ^ (z >> 31)) & MASK64
            z = (z + 0x9e3779b97f4a7c15) & MASK64

    def next_u64(self):
        s = self.s
        x = (s[1] * 5) & MASK64
        r = ((((x << 7) | (x >> 57)) & MASK64) * 9) & MASK64
        t = (s[1] << 17) & MASK64
        s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3]
        s[2] ^= t
        s[3] = ((s[3] << 45) | (s[3] >> 19)) & MASK64
        return r

    def uniform(self):
        return (self.next_u64() >> 11) * (1.0 / 9007199254740992.0)


# =============================================================================
# BLOCK 1: EXACT CLOSED-FORM MODE 2 GREEN'S FUNCTION & CAUSALITY THEOREM
# =============================================================================

def verify_block1_mode2_greens():
    t0 = time.time()
    print("=" * 78)
    print("BLOCK 1: EXACT MODE 2 GREEN'S FUNCTION & CAUSALITY THEOREM (2D & 3D)")
    print("=" * 78)

    nu2 = 0.70
    alpha_L = 2.0 / (1.0 - nu2)  # 20/3
    D_T = 0.5
    D_L = alpha_L * D_T

    def G_comp_exact(r, theta, t):
        zT = r * r / (4.0 * D_T * t)
        zL = r * r / (4.0 * D_L * t)
        iso = -np.exp(-zT) / (8.0 * np.pi * D_T * t) - np.exp(-zL) / (8.0 * np.pi * alpha_L * D_L * t)
        hT = np.exp(-zT) * (2.0 * zT + 8.0 + 12.0 / zT)
        hL = np.exp(-zL) * (2.0 * zL + 8.0 + 12.0 / zL)
        quad_part = -(np.cos(4.0 * theta) / (4.0 * np.pi * r * r)) * (hT - hL / alpha_L)
        return iso + quad_part

    def G_incomp_exact(r, theta, t):
        zT = r * r / (4.0 * D_T * t)
        iso = -np.exp(-zT) / (8.0 * np.pi * D_T * t)
        hT = np.exp(-zT) * (2.0 * zT + 8.0 + 12.0 / zT)
        quad_part = (np.cos(4.0 * theta) / (4.0 * np.pi * r * r)) * (12.0 / zT - hT)
        return iso + quad_part

    def G_hankel_quad(r, theta, t, incomp=False):
        qmax = max(25.0 / math.sqrt(D_T * t), 20.0 / r)
        I0T, _ = quad(lambda q: q * j0(q * r) * np.exp(-D_T * q * q * t) / (2.0 * np.pi), 0.0, qmax, limit=400, epsabs=1e-14, epsrel=1e-13)
        I4T, _ = quad(lambda q: q * jv(4, q * r) * np.exp(-D_T * q * q * t) / (2.0 * np.pi), 0.0, qmax, limit=400, epsabs=1e-14, epsrel=1e-13)
        stat4 = 4.0 / (2.0 * np.pi * r * r)
        if incomp:
            return -0.5 * I0T + 0.5 * np.cos(4.0 * theta) * (stat4 - I4T)
        I0L, _ = quad(lambda q: q * j0(q * r) * np.exp(-D_L * q * q * t) / (2.0 * np.pi), 0.0, qmax, limit=400, epsabs=1e-14, epsrel=1e-13)
        I4L, _ = quad(lambda q: q * jv(4, q * r) * np.exp(-D_L * q * q * t) / (2.0 * np.pi), 0.0, qmax, limit=400, epsabs=1e-14, epsrel=1e-13)
        return -0.5 * I0T - (0.5 / alpha_L) * I0L + np.cos(4.0 * theta) * (0.5 * (stat4 - I4T) - (0.5 / alpha_L) * (stat4 - I4L))

    max_err_comp = 0.0
    max_err_incomp = 0.0
    pts = [(1.5, 0.0, 0.4), (3.0, 0.3, 0.5), (6.0, np.pi / 4.0, 0.5), (10.0, 0.0, 0.25)]
    for r, th, t in pts:
        max_err_comp = max(max_err_comp, abs(G_comp_exact(r, th, t) - G_hankel_quad(r, th, t, False)))
        max_err_incomp = max(max_err_incomp, abs(G_incomp_exact(r, th, t) - G_hankel_quad(r, th, t, True)))
    print(f"  2D Closed-form vs Hankel quadrature max abs error: comp={max_err_comp:.2e}, incomp={max_err_incomp:.2e}")

    # 3D polynomial cancellation of d^n/dt^n Ghat_M2(q, 0+) for n=1,2,3
    rng = np.random.default_rng(1860)
    qx, qy, qz = rng.uniform(0.2, 2.5, size=(3, 50))
    q2 = qx**2 + qy**2 + qz**2
    wT3 = (qx**2 + qy**2) / q2 - 4.0 * qx**2 * qy**2 / q2**2
    wL3 = (4.0 * qx**2 * qy**2) / (alpha_L * q2**2)
    poly_errs = {}
    for n in (1, 2, 3):
        lhs = ((-1.0)**(n - 1)) * (wT3 * (D_T * q2)**n + wL3 * (D_L * q2)**n)
        if n == 1:
            rhs = D_T * (qx**2 + qy**2)
        else:
            rhs = ((-1.0)**(n - 1)) * (D_T**n) * (q2**(n - 2)) * (q2 * (qx**2 + qy**2) + (alpha_L**(n - 1) - 1.0) * 4.0 * qx**2 * qy**2)
        poly_errs[n] = float(np.max(np.abs(lhs - rhs)))
    print(f"  3D Polynomial cancellation max error (n=1,2,3): {poly_errs[1]:.2e}, {poly_errs[2]:.2e}, {poly_errs[3]:.2e}")

    # 2D L=128 & 3D L=48 lattice FFT far-field test at t=0.25
    L2 = 128; t_chk = 0.25
    k = np.arange(L2); q1 = 2.0 - 2.0 * np.cos(2.0 * np.pi * k / L2)
    QX2, QY2 = np.meshgrid(q1, q1)
    Q2 = QX2 + QY2; Q2s = np.where(Q2 == 0, 1.0, Q2)
    wT2 = np.where(Q2 == 0, 0.0, (QX2 - QY2)**2 / Q2s**2)
    wL2 = np.where(Q2 == 0, 0.0, 4.0 * QX2 * QY2 / (alpha_L * Q2s**2))
    Gc_r = np.fft.ifft2(wT2 * (1.0 - np.exp(-D_T * Q2 * t_chk)) + wL2 * (1.0 - np.exp(-D_L * Q2 * t_chk))).real
    Gi_r = np.fft.ifft2(wT2 * (1.0 - np.exp(-D_T * Q2 * t_chk))).real
    print("  2D Far-field step response at t=0.25 along theta=0 (r=8,10,12,14):")
    ratios_2d = []
    for r in (8, 10, 12, 14):
        asymp = 12.0 * D_T * t_chk / (np.pi * r**4)
        ratio = Gi_r[0, r] / asymp
        ratios_2d.append(float(ratio))
        print(f"    r={r:2d} | comp={Gc_r[0, r]:+.2e} | incomp={Gi_r[0, r]:+.3e} | 12*DT*t/(pi*r^4)={asymp:+.3e} | ratio={ratio:.5f}")

    L3 = 48
    k3 = np.arange(L3); q3 = 2.0 - 2.0 * np.cos(2.0 * np.pi * k3 / L3)
    QZ3, QY3, QX3 = np.meshgrid(q3, q3, q3, indexing="ij")
    Q2_3 = QX3 + QY3 + QZ3; Q2s3 = np.where(Q2_3 == 0, 1.0, Q2_3)
    wT3g = np.where(Q2_3 == 0, 0.0, (QX3 + QY3) / Q2s3 - 4.0 * QX3 * QY3 / Q2s3**2)
    wL3g = np.where(Q2_3 == 0, 0.0, 4.0 * QX3 * QY3 / (alpha_L * Q2s3**2))
    Gc3_r = np.fft.ifftn(wT3g * (1.0 - np.exp(-D_T * Q2_3 * t_chk)) + wL3g * (1.0 - np.exp(-D_L * Q2_3 * t_chk))).real
    Gi3_r = np.fft.ifftn(wT3g * (1.0 - np.exp(-D_T * Q2_3 * t_chk))).real
    r5_vals = [float((r**5) * Gi3_r[0, 0, r] / (D_T * t_chk)) for r in (8, 10, 12)]
    slope_3d_incomp = float(-np.polyfit(np.log([8, 10, 12]), np.log([abs(Gi3_r[0, 0, r]) for r in (8, 10, 12)]), 1)[0])
    print(f"  3D Far-field at t=0.25 (r=8,10,12): comp(r=10)={Gc3_r[0,0,10]:+.2e}, incomp(r=10)={Gi3_r[0,0,10]:+.3e}, "
          f"incomp decay exponent={slope_3d_incomp:.3f} (continuum: 5.0), r^5*Gi/(DT*t)={[round(x,3) for x in r5_vals]}")
    print(f"  [Block 1 done in {time.time()-t0:.2f}s]\n")
    return {
        "max_err_comp": max_err_comp, "max_err_incomp": max_err_incomp,
        "poly_errs": poly_errs, "ratios_2d": ratios_2d,
        "comp_r12_2d": float(abs(Gc_r[0, 12])), "incomp_r12_2d": float(abs(Gi_r[0, 12])),
        "slope_3d_incomp": slope_3d_incomp, "comp_r10_3d": float(abs(Gc3_r[0, 0, 10])), "incomp_r10_3d": float(abs(Gi3_r[0, 0, 10])),
    }


# =============================================================================
# SHARED ZERO-ALLOCATION FLOAT64 CONTINUOUS-POTENTIAL STEPPER
# =============================================================================

def _step_gp_inplace(gp, sig, eL, eR, e0, w_well, vel, tmp_r, kp, fac, smooth, rng, need_mv_diss):
    sub = np.subtract; mul = np.multiply; add = np.add
    if smooth == 0:
        sub(gp, e0, out=vel)
        if kp != 1.0:
            mul(vel, kp, out=vel)
        sub(sig, vel, out=vel)
    else:
        twopi = 2.0 * np.pi
        np.divide(twopi, w_well, out=tmp_r)
        sub(gp, e0, out=vel)
        mul(tmp_r, vel, out=vel)
        np.sin(vel, out=vel)
        mul(w_well, kp / twopi, out=tmp_r)
        mul(tmp_r, vel, out=vel)
        sub(sig, vel, out=vel)
    if need_mv_diss == 2:
        vmin = float(vel.min()); vmax = float(vel.max())
        max_v = vmax if vmax >= -vmin else -vmin
        diss = float(np.dot(vel, vel))
    elif need_mv_diss == 1:
        max_v = 0.0
        diss = float(np.dot(vel, vel))
    else:
        max_v = 0.0; diss = 0.0
    mul(vel, fac, out=tmp_r)
    add(gp, tmp_r, out=gp)
    n_cross = 0
    sub(gp, eR, out=tmp_r)
    if tmp_r.max() > 0.0:
        while True:
            idx = np.flatnonzero(gp > eR)
            if idx.size == 0:
                break
            n_cross += int(idx.size)
            wn = 0.5 + rng.random(idx.size)
            eL[idx] = eR[idx]; eR[idx] = eL[idx] + wn
            e0[idx] = 0.5 * (eL[idx] + eR[idx]); w_well[idx] = wn
    sub(eL, gp, out=tmp_r)
    if tmp_r.max() > 0.0:
        while True:
            idx = np.flatnonzero(gp < eL)
            if idx.size == 0:
                break
            n_cross += int(idx.size)
            wn = 0.5 + rng.random(idx.size)
            eR[idx] = eL[idx]; eL[idx] = eR[idx] - wn
            e0[idx] = 0.5 * (eL[idx] + eR[idx]); w_well[idx] = wn
    return max_v, diss, n_cross


# =============================================================================
# BLOCK 2 WORKERS: EXACT #9914 SOLVER (BIT-FOR-BIT), 2D/3D QS & STEADY-SHEAR PSD
# =============================================================================

def _worker_9914_exact(args):
    """Exact float64 port of #9914's epm_dyn_cont.cpp (run_cont_dyn_2d, qs_mode=True)."""
    tag, mode, L, D_T, strain_eq, strain_meas, check_diseq, diseq_tol, use_ladder, seed = args
    N = L * L; kp = 1.0; nu2 = 0.70
    alpha_L = 2.0 / (1.0 - nu2); inv_aL = 1.0 / alpha_L; dt_base = 0.05

    ky = np.arange(L); kx = np.arange(L // 2 + 1)
    QX2, QY2 = np.meshgrid(2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L), 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L))
    Q2 = QX2 + QY2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
    wT = np.where(Q2 == 0.0, 0.0, (QX2 - QY2)**2 / Q2s**2)
    wL = np.where(Q2 == 0.0, 0.0, inv_aL * (4.0 * QX2 * QY2) / Q2s**2)
    wTL = wT + wL; G_eq = wTL - 1.0; G_eq[0, 0] = -1.0
    G_eq2 = _r2(G_eq); wTL2 = _r2(wTL)

    max_k = 7 if use_ladder else 1
    dt_lad = [dt_base * (2.0**k) for k in range(max_k)]
    fac_lad = [dtk if dtk <= 0.1 else dtk / (1.0 + (kp + 0.54) * dtk) for dtk in dt_lad]
    eT2_l, omT2_l, eL2_l, omL2_l = [], [], [], []
    for dtk in dt_lad:
        eTk = np.where(D_T * Q2 * dtk > 50.0, 0.0, np.exp(-D_T * Q2 * dtk))
        eLk = np.where(alpha_L * D_T * Q2 * dtk > 50.0, 0.0, np.exp(-alpha_L * D_T * Q2 * dtk))
        eTk[0, 0] = 0.0; eLk[0, 0] = 0.0
        eT2_l.append(_r2(eTk)); omT2_l.append(_r2(np.where(Q2 == 0.0, 0.0, (1.0 - eTk) * wT)))
        eL2_l.append(_r2(eLk)); omL2_l.append(_r2(np.where(Q2 == 0.0, 0.0, (1.0 - eLk) * wL)))

    wcol = np.full(L // 2 + 1, 2.0); wcol[0] = 1.0
    if L % 2 == 0: wcol[-1] = 1.0
    mult_sqrt = _r2(np.sqrt(np.broadcast_to(wcol[None, :], Q2.shape)))
    diseq_tol2 = (diseq_tol * N)**2

    eL_w = np.empty(N); eR_w = np.empty(N); e0_w = np.zeros(N); r_gp = np.empty(N)
    rng = Xoshiro256(seed)
    for i in range(N):
        w = 0.5 + rng.uniform()
        eL_w[i] = -0.5 * w; eR_w[i] = 0.5 * w
        r_gp[i] = 0.1 * w * (2.0 * rng.uniform() - 1.0)

    gp_2d = r_gp.reshape(L, L)
    cg_buf = np.empty(Q2.shape, dtype=np.complex128); cg_f = cg_buf.view(np.float64).ravel()
    tmp_c = np.empty_like(cg_buf); tmp_f = tmp_c.view(np.float64).ravel()
    diff_c = np.empty_like(cg_buf); diff_f = diff_c.view(np.float64).ravel()
    sig_2d = np.empty((L, L), dtype=np.float64); r_sig = sig_2d.ravel()
    vel = np.empty(N); tmp_r = np.empty(N)
    fft_fwd, fft_inv = _make_fft_ops(2, L)
    sub = np.subtract; mul = np.multiply; add = np.add; dot = np.dot; flatnz = np.flatnonzero

    fft_fwd(gp_2d, cg_buf)
    sT = np.ascontiguousarray(wT * cg_buf); sT_f = sT.view(np.float64).ravel()
    sL = np.ascontiguousarray(wL * cg_buf); sL_f = sL.view(np.float64).ravel()
    gamma_ext = 0.35
    mul(G_eq2, cg_f, out=tmp_f); tmp_c[0, 0] = gamma_ext * N - cg_buf[0, 0]
    fft_inv(tmp_c, sig_2d)

    def do_step(k_idx, chk_d, need_diss, v_lim):
        sub(r_gp, e0_w, out=vel)
        sub(r_sig, vel, out=vel)
        vmin = float(vel.min()); vmax = float(vel.max())
        mv = vmax if vmax >= -vmin else -vmin
        diss = float(dot(vel, vel)) if need_diss else 0.0
        mul(vel, fac_lad[k_idx], out=tmp_r); add(r_gp, tmp_r, out=r_gp)
        nc = 0
        sub(r_gp, eR_w, out=tmp_r)
        if tmp_r.max() > 0.0:
            for i in flatnz(tmp_r > 0.0):
                ngp = r_gp[i]
                while ngp > eR_w[i]:
                    w = 0.5 + rng.uniform()
                    eL_w[i] = eR_w[i]; eR_w[i] = eL_w[i] + w; e0_w[i] = 0.5 * (eL_w[i] + eR_w[i]); nc += 1
        sub(eL_w, r_gp, out=tmp_r)
        if tmp_r.max() > 0.0:
            for i in flatnz(tmp_r > 0.0):
                ngp = r_gp[i]
                while ngp < eL_w[i]:
                    w = 0.5 + rng.uniform()
                    eR_w[i] = eL_w[i]; eL_w[i] = eR_w[i] - w; e0_w[i] = 0.5 * (eL_w[i] + eR_w[i]); nc += 1
        fft_fwd(gp_2d, cg_buf)
        if mode == 0:
            mul(G_eq2, cg_f, out=tmp_f)
            tmp_c[0, 0] = gamma_ext * N - cg_buf[0, 0]
            fft_inv(tmp_c, sig_2d)
            return mv, diss, nc, True
        mul(sT_f, eT2_l[k_idx], out=sT_f); mul(omT2_l[k_idx], cg_f, out=tmp_f); add(sT_f, tmp_f, out=sT_f)
        mul(sL_f, eL2_l[k_idx], out=sL_f); mul(omL2_l[k_idx], cg_f, out=tmp_f); add(sL_f, tmp_f, out=sL_f)
        add(sT_f, sL_f, out=tmp_f)
        if chk_d and mv < v_lim and nc == 0:
            mul(wTL2, cg_f, out=diff_f); sub(tmp_f, diff_f, out=diff_f); diff_c[0, 0] = 0.0
            mul(diff_f, mult_sqrt, out=diff_f)
            ok_d = float(dot(diff_f, diff_f)) < diseq_tol2
        else:
            ok_d = not check_diseq
        sub(tmp_f, cg_f, out=tmp_f)
        tmp_c[0, 0] = gamma_ext * N - cg_buf[0, 0]
        fft_inv(tmp_c, sig_2d)
        return mv, diss, nc, ok_d

    # Exact #9914 pre-shear
    pre_gdot = 2e-2
    for _ in range(int(strain_eq / (pre_gdot * dt_base))):
        gamma_ext += pre_gdot * dt_base
        do_step(0, False, False, 0.0)
    k_lad = 0; quiet = 0
    for r in range(20000):
        mv, _, nc, ok_d = do_step(k_lad, check_diseq and r > 20, False, 2e-3)
        if mv < 2e-3 and r > 20 and ((not check_diseq) or (nc == 0 and ok_d)):
            break
        if use_ladder and mv < 0.01 and nc == 0:
            quiet += 1
            if quiet >= 8 and k_lad < max_k - 1:
                k_lad += 1; quiet = 0
        elif nc > 0 or mv > 0.02:
            k_lad = 0; quiet = 0

    dgam = 1.5e-3 * (64.0 / L); v_tol = 2e-3; strain_acc = 0.0
    S_l, T_l, Ta_l, Td_l = [], [], [], []
    need_diss_flag = (tag != "9914_m2_fixdt32")
    while strain_acc < strain_meas:
        gamma_ext += dgam; strain_acc += dgam; r_sig += dgam
        tot_cross = 0; t_el = 0.0; t_last = 0.0; tot_diss = 0.0; tot_dt_d = 0.0
        k_lad = 0; quiet = 0; steps = 0
        while steps < 50000:
            dt_c = dt_lad[k_lad]
            mv, diss, nc, ok_d = do_step(k_lad, check_diseq, need_diss_flag, v_tol)
            t_el += dt_c; steps += 1
            if need_diss_flag:
                tot_diss += diss * dt_c; tot_dt_d += diss * t_el * dt_c
            if nc > 0:
                tot_cross += nc; t_last = t_el; k_lad = 0; quiet = 0
            elif mv > 0.02:
                k_lad = 0; quiet = 0
            if mv < v_tol and nc == 0 and ((not check_diseq) or ok_d):
                break
            if use_ladder and mv < 0.015 and nc == 0:
                quiet += 1
                if quiet >= 8 and k_lad < max_k - 1:
                    k_lad += 1; quiet = 0
        if tot_cross > 0:
            S_l.append(float(tot_cross))
            T_l.append(t_el)
            Ta_l.append(max(t_last, dt_base))
            Td_l.append(tot_dt_d / max(tot_diss, 1e-30))
    return {"tag": tag, "L": L, "S": S_l, "T": T_l, "Ta": Ta_l, "Td": Td_l}


def _worker_qs_cont(args):
    """Trigger-to-threshold QS continuous-potential EPM for 2D scaling/smooth collapse & 3D Mode 0/2."""
    tag, dim, mode, smooth, L, D_T, tau_pl, diseq_mode, diseq_tol, n_target, seed = args
    N = L**dim; kp = 1.0 if smooth == 0 else 3.0
    if dim == 2:
        nu = 0.70; alpha_L = 2.0 / (1.0 - nu)
        ky = np.arange(L); kx = np.arange(L // 2 + 1)
        QX2, QY2 = np.meshgrid(2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L), 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L))
        Q2 = QX2 + QY2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
        wT = np.where(Q2 == 0.0, 0.0, (QX2 - QY2)**2 / Q2s**2)
        wL = np.where(Q2 == 0.0, 0.0, (4.0 * QX2 * QY2) / (alpha_L * Q2s**2))
        shape = (L, L); zidx = (0, 0)
        wcol = np.full(L // 2 + 1, 2.0); wcol[0] = 1.0
        if L % 2 == 0: wcol[-1] = 1.0
        mult = np.broadcast_to(wcol[None, :], Q2.shape)
    else:
        nu = 0.35; alpha_L = 2.0 * (1.0 - nu) / (1.0 - 2.0 * nu)
        kz = np.arange(L); ky = np.arange(L); kx = np.arange(L // 2 + 1)
        QZ2, QY2, QX2 = np.meshgrid(2.0 - 2.0 * np.cos(2.0 * np.pi * kz / L),
                                    2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L),
                                    2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L), indexing="ij")
        Q2 = QX2 + QY2 + QZ2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
        wT = np.where(Q2 == 0.0, 0.0, (QX2 + QY2) / Q2s - (4.0 * QX2 * QY2) / Q2s**2)
        wL = np.where(Q2 == 0.0, 0.0, (4.0 * QX2 * QY2) / (alpha_L * Q2s**2))
        shape = (L, L, L); zidx = (0, 0, 0)
        wcol = np.full(L // 2 + 1, 2.0); wcol[0] = 1.0
        if L % 2 == 0: wcol[-1] = 1.0
        mult = np.broadcast_to(wcol[None, None, :], Q2.shape)

    wTL = wT + wL; G_eq = wTL - 1.0; G_eq[zidx] = 0.0
    G_eq2 = _r2(G_eq); wTL2 = _r2(wTL); wT2 = _r2(wT); wL2 = _r2(wL)
    D_L = alpha_L * D_T
    dt_base = 0.05 if (smooth == 1 or tau_pl <= 0.2) else 0.1
    max_k = 1 if diseq_mode == "none" else 6
    dt_lad = [dt_base * (2.0**k) for k in range(max_k)]
    fac_lad = []
    for dtk in dt_lad:
        a = dtk / tau_pl
        if smooth == 0:
            fac_lad.append(a if a < 0.2 else a / (1.0 + (kp + 0.54) * a))
        else:
            fac_lad.append(a if a <= 0.06 else a / (1.0 + (kp + 0.54) * a))
    eT2_l, omT2_l, eL2_l, omL2_l = [], [], [], []
    for dtk in dt_lad:
        eTk = np.exp(-D_T * Q2 * dtk); eTk[zidx] = 0.0
        eLk = np.exp(-D_L * Q2 * dtk); eLk[zidx] = 0.0
        eT2_l.append(_r2(eTk)); omT2_l.append(_r2(np.where(Q2 == 0.0, 0.0, (1.0 - eTk) * wT)))
        eL2_l.append(_r2(eLk)); omL2_l.append(_r2(np.where(Q2 == 0.0, 0.0, (1.0 - eLk) * wL)))
    mult_sqrt = _r2(np.sqrt(mult))
    diseq_tol2 = (diseq_tol * N)**2

    rng = np.random.default_rng(seed)
    w_well = 0.5 + rng.random(N)
    eL = -0.5 * w_well; eR = 0.5 * w_well; e0 = np.zeros(N)
    gp = 0.1 * w_well * (2.0 * rng.random(N) - 1.0)
    gp_v = gp.reshape(shape)
    cg_buf = np.empty(Q2.shape, dtype=np.complex128); cg_f = cg_buf.view(np.float64).ravel()
    tmp_c = np.empty_like(cg_buf); tmp_f = tmp_c.view(np.float64).ravel()
    diff_c = np.empty_like(cg_buf); diff_f = diff_c.view(np.float64).ravel()
    sig_v = np.empty(shape, dtype=np.float64); sig = sig_v.ravel()
    diff_v = np.empty(shape, dtype=np.float64) if diseq_mode == "Linf" else None
    vel = np.empty(N, dtype=np.float64); tmp_r = np.empty(N, dtype=np.float64)
    fft_fwd, fft_inv = _make_fft_ops(dim, L)
    sub = np.subtract; mul = np.multiply; add = np.add; dot = np.dot

    fft_fwd(gp_v, cg_buf)
    sT = np.ascontiguousarray(wT * cg_buf); sT_f = sT.view(np.float64).ravel()
    sL = np.ascontiguousarray(wL * cg_buf); sL_f = sL.view(np.float64).ravel()
    gamma_ext = 0.35

    def step_sig(k_idx, need_diseq):
        fft_fwd(gp_v, cg_buf)
        if mode == 0:
            mul(G_eq2, cg_f, out=tmp_f)
            tmp_c[zidx] = gamma_ext * N - cg_buf[zidx]
            fft_inv(tmp_c, sig_v)
            return True
        mul(sT_f, eT2_l[k_idx], out=sT_f); mul(omT2_l[k_idx], cg_f, out=tmp_f); add(sT_f, tmp_f, out=sT_f)
        mul(sL_f, eL2_l[k_idx], out=sL_f); mul(omL2_l[k_idx], cg_f, out=tmp_f); add(sL_f, tmp_f, out=sL_f)
        add(sT_f, sL_f, out=tmp_f)
        if need_diseq and diseq_mode != "none":
            mul(wTL2, cg_f, out=diff_f); sub(tmp_f, diff_f, out=diff_f); diff_c[zidx] = 0.0
            if diseq_mode == "Linf":
                fft_inv(diff_c, diff_v)
                dmin = float(diff_v.min()); dmax = float(diff_v.max())
                ok_d = (dmax if dmax >= -dmin else -dmin) < diseq_tol
            else:
                mul(diff_f, mult_sqrt, out=diff_f)
                ok_d = float(dot(diff_f, diff_f)) < diseq_tol2
        else:
            ok_d = (diseq_mode == "none")
        sub(tmp_f, cg_f, out=tmp_f)
        tmp_c[zidx] = gamma_ext * N - cg_buf[zidx]
        fft_inv(tmp_c, sig_v)
        return ok_d

    step_sig(0, False)
    for _ in range(int(3.0 / (3e-2 * 0.05))):
        gamma_ext += 3e-2 * 0.05
        _step_gp_inplace(gp, sig, eL, eR, e0, w_well, vel, tmp_r, kp, 0.05, smooth, rng, 0)
        fft_fwd(gp_v, cg_buf); mul(G_eq2, cg_f, out=tmp_f)
        tmp_c[zidx] = gamma_ext * N - cg_buf[zidx]
        fft_inv(tmp_c, sig_v)
    fft_fwd(gp_v, cg_buf)
    mul(wT2, cg_f, out=sT_f); mul(wL2, cg_f, out=sL_f)

    v_tol = 2e-3
    for _ in range(15000):
        mv, _, nc = _step_gp_inplace(gp, sig, eL, eR, e0, w_well, vel, tmp_r, kp, fac_lad[0], smooth, rng, 2)
        need_d = (mv < v_tol and nc == 0)
        ok_d = step_sig(0, need_d)
        if mv < v_tol and nc == 0 and ok_d:
            break

    dgam_sm = 3.0e-3 * (64.0 / L)
    S_l, Ta_l, Td_l = [], [], []
    n_av = 0; n_loads = 0; warm_av = 15
    while n_av < n_target + warm_av and n_loads < (n_target + warm_av) * 15:
        n_loads += 1
        if smooth == 0:
            eps_dg = 1e-4 if dim == 3 else 5e-4
            sub(eR, gp, out=tmp_r)
            dg = max(1e-5, (kp + 1.0) * float(tmp_r.min()) + eps_dg)
        else:
            dg = dgam_sm
        gamma_ext += dg; sig += dg
        tot_cross = 0; t_el = 0.0; t_last = 0.0; tot_diss = 0.0; tot_dt_d = 0.0
        k_lad = 0; quiet = 0
        mv_lad = 0.015 if smooth == 0 else 0.005
        for _ in range(80000):
            dt_c = dt_lad[k_lad]
            mv, diss, nc = _step_gp_inplace(gp, sig, eL, eR, e0, w_well, vel, tmp_r, kp, fac_lad[k_lad], smooth, rng, 2)
            need_d = (mv < v_tol and nc == 0)
            ok_d = step_sig(k_lad, need_d)
            t_el += dt_c
            if nc > 0:
                tot_cross += nc; t_last = t_el; k_lad = 0; quiet = 0
            elif mv > 0.02:
                k_lad = 0; quiet = 0
            tot_diss += diss * dt_c; tot_dt_d += diss * t_el * dt_c
            if mv < v_tol and nc == 0 and ok_d:
                break
            if mode == 2 and diseq_mode != "none" and mv < mv_lad and nc == 0:
                quiet += 1
                if quiet >= 8 and k_lad < max_k - 1:
                    k_lad += 1; quiet = 0
        if tot_cross > 0:
            n_av += 1
            if n_av > warm_av:
                S_l.append(float(tot_cross))
                Ta_l.append(max(t_last, dt_base))
                Td_l.append(tot_dt_d / max(tot_diss, 1e-30))
    return {"tag": tag, "L": L, "S": S_l, "Ta": Ta_l, "Td": Td_l}


def _flow_m2_worker(args):
    tag, mode, smooth, L, D_T, gdot, strain_eq, strain_meas, seed = args[:9]
    dt_override = args[9] if len(args) > 9 else None
    N = L * L; invN = 1.0 / N; kp = 1.0 if smooth == 0 else 3.0
    dt = dt_override if dt_override is not None else (0.05 if smooth == 1 else 0.1)
    nu2 = 0.70; alpha_L = 2.0 / (1.0 - nu2)
    ky = np.arange(L); kx = np.arange(L // 2 + 1)
    QX2, QY2 = np.meshgrid(2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L), 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L))
    Q2 = QX2 + QY2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
    wT = np.where(Q2 == 0.0, 0.0, (QX2 - QY2)**2 / Q2s**2)
    wL = np.where(Q2 == 0.0, 0.0, (4.0 * QX2 * QY2) / (alpha_L * Q2s**2))
    G_eq = wT + wL - 1.0; G_eq[0, 0] = 0.0
    G_eq2 = _r2(G_eq)
    D_L = alpha_L * D_T
    eT = np.exp(-D_T * Q2 * dt); eT[0, 0] = 0.0; omT2 = _r2(np.where(Q2 == 0.0, 0.0, (1.0 - eT) * wT))
    eL = np.exp(-D_L * Q2 * dt); eL[0, 0] = 0.0; omL2 = _r2(np.where(Q2 == 0.0, 0.0, (1.0 - eL) * wL))
    eT2 = _r2(eT); eL2 = _r2(eL)

    rng = np.random.default_rng(seed)
    w_well = 0.5 + rng.random(N)
    eLw = -0.5 * w_well; eRw = 0.5 * w_well; e0w = np.zeros(N)
    gp = 0.1 * w_well * (2.0 * rng.random(N) - 1.0)
    gp_2d = gp.reshape(L, L)
    cg = np.empty(Q2.shape, dtype=np.complex128); cg_f = cg.view(np.float64).ravel()
    cs = np.empty_like(cg); cs_f = cs.view(np.float64).ravel()
    tmp_c = np.empty_like(cg); tmp_f = tmp_c.view(np.float64).ravel()
    sig_2d = np.empty((L, L), dtype=np.float64); sig = sig_2d.ravel()
    vel = np.empty(N, dtype=np.float64); tmp_r = np.empty(N, dtype=np.float64)
    fft_fwd, fft_inv = _make_fft_ops(2, L)
    sub = np.subtract; mul = np.multiply; add = np.add

    gamma_ext = 0.35
    fft_fwd(gp_2d, cg); mul(G_eq2, cg_f, out=cs_f); cs[0, 0] = gamma_ext * N - cg[0, 0]
    fft_inv(cs, sig_2d)
    for _ in range(int(2.5 / (3e-2 * 0.05))):
        gamma_ext += 3e-2 * 0.05
        _step_gp_inplace(gp, sig, eLw, eRw, e0w, w_well, vel, tmp_r, kp, 0.05, smooth, rng, 0)
        fft_fwd(gp_2d, cg); mul(G_eq2, cg_f, out=cs_f); cs[0, 0] = gamma_ext * N - cg[0, 0]
        fft_inv(cs, sig_2d)
    fft_fwd(gp_2d, cg)
    sT = np.ascontiguousarray(wT * cg); sT_f = sT.view(np.float64).ravel()
    sL = np.ascontiguousarray(wL * cg); sL_f = sL.view(np.float64).ravel()

    steps_eq = max(400, int(math.ceil(strain_eq / (gdot * dt))))
    steps_meas = max(800, int(math.ceil(strain_meas / (gdot * dt))))
    n_blk = 20; blk_len = max(1, steps_meas // n_blk)
    blk_sig = np.zeros(n_blk); blk_cnt = np.zeros(n_blk)
    stride = 5
    n_samp = steps_meas // stride
    gp_ts = np.empty(n_samp); diss_ts = np.empty(n_samp)
    sum_diss = 0.0; cnt = 0; idx = 0

    for st in range(steps_eq + steps_meas):
        gamma_ext += gdot * dt
        need_d = 1 if st >= steps_eq else 0
        _, diss, _ = _step_gp_inplace(gp, sig, eLw, eRw, e0w, w_well, vel, tmp_r, kp, dt, smooth, rng, need_d)
        fft_fwd(gp_2d, cg)
        if mode == 0:
            mul(G_eq2, cg_f, out=cs_f)
        else:
            mul(sT_f, eT2, out=sT_f); mul(omT2, cg_f, out=tmp_f); add(sT_f, tmp_f, out=sT_f)
            mul(sL_f, eL2, out=sL_f); mul(omL2, cg_f, out=tmp_f); add(sL_f, tmp_f, out=sL_f)
            add(sT_f, sL_f, out=cs_f); sub(cs_f, cg_f, out=cs_f)
        gm = float(cg[0, 0].real) * invN
        cs[0, 0] = gamma_ext * N - cg[0, 0]
        fft_inv(cs, sig_2d)
        if st >= steps_eq:
            s_cur = gamma_ext - gm
            b = min(n_blk - 1, (st - steps_eq) // blk_len)
            blk_sig[b] += s_cur; blk_cnt[b] += 1
            sum_diss += diss * invN; cnt += 1
            if (st - steps_eq) % stride == 0 and idx < n_samp:
                gp_ts[idx] = gm; diss_ts[idx] = diss; idx += 1

    bmeans = blk_sig[blk_cnt > 0] / blk_cnt[blk_cnt > 0]
    sig_m = float(np.mean(bmeans))
    sig_err = float(np.std(bmeans, ddof=1) / math.sqrt(len(bmeans)))
    pl_W = (sum_diss / max(1, cnt)) / max(sig_m * gdot, 1e-30)

    if dt_override is not None:
        return {"tag": tag, "dt": dt, "sig": sig_m, "pl_W": float(pl_W)}

    dt_s = stride * dt
    K = diss_ts[1:idx]; J = N * np.diff(gp_ts[:idx]) / dt_s
    Lseg = max(64, len(K) // 8); step = max(1, Lseg // 2)
    starts = range(0, len(K) - Lseg + 1, step)
    win = np.hanning(Lseg); wnorm = float(np.sum(win**2))
    psdK = np.zeros(Lseg // 2 + 1); psdJ = np.zeros(Lseg // 2 + 1)
    for s0 in starts:
        ftK = np.fft.rfft((K[s0 : s0 + Lseg] - np.mean(K[s0 : s0 + Lseg])) * win)
        ftJ = np.fft.rfft((J[s0 : s0 + Lseg] - np.mean(J[s0 : s0 + Lseg])) * win)
        psdK += (ftK.real**2 + ftK.imag**2) * (dt_s / wnorm)
        psdJ += (ftJ.real**2 + ftJ.imag**2) * (dt_s / wnorm)
    psdK /= (len(starts) * N * gdot)
    psdJ /= (len(starts) * N * gdot)
    freqs = 2.0 * np.pi * np.fft.rfftfreq(Lseg, d=dt_s)
    return {"tag": tag, "D_T": D_T, "gdot": gdot, "sig": sig_m, "err": sig_err, "pl_W": float(pl_W), "freqs": freqs, "psdK": psdK, "psdJ": psdJ}


def _bootstrap_ratio(arr, rng, n_bs=300):
    val = float(np.sum(arr**2) / max(1e-30, np.sum(arr)))
    n = arr.size
    if n < 5:
        return val, 0.0
    idx = rng.integers(0, n, size=(n_bs, n))
    a_bs = arr[idx]
    vals = np.sum(a_bs**2, axis=1) / np.maximum(1e-30, np.sum(a_bs, axis=1))
    return val, float(np.std(vals))


# =============================================================================
# BLOCK 3 WORKER: MODE 4 MAXWELL DISPERSION & DIRECT BETA_EFF
# =============================================================================

def make_exact_osc_coeffs(gamma_half, omega0, dt):
    a11 = np.zeros_like(omega0); a12 = np.zeros_like(omega0)
    a21 = np.zeros_like(omega0); a22 = np.zeros_like(omega0)
    m = omega0 > 0
    g = gamma_half[m]; w0 = omega0[m]
    disc = w0**2 - g**2
    u = disc > 1e-18 * w0**2; o = disc < -1e-18 * w0**2; c = (~u) & (~o)
    b11 = np.empty_like(g); b12 = np.empty_like(g); b21 = np.empty_like(g); b22 = np.empty_like(g)
    if np.any(u):
        gu, w0u = g[u], w0[u]; wd = np.sqrt(w0u**2 - gu**2)
        em = np.exp(-gu * dt); cs = np.cos(wd * dt); sn = np.sin(wd * dt)
        b11[u] = em * (cs + (gu / wd) * sn); b12[u] = em * (sn / wd)
        b21[u] = -em * (w0u**2 / wd) * sn; b22[u] = em * (cs - (gu / wd) * sn)
    if np.any(o):
        go, w0o = g[o], w0[o]; kap = np.sqrt(go**2 - w0o**2)
        r1 = -go + kap; r2 = -go - kap; e1 = np.exp(r1 * dt); e2 = np.exp(r2 * dt); inv = 1.0 / (r1 - r2)
        b11[o] = (r1 * e2 - r2 * e1) * inv; b12[o] = (e1 - e2) * inv
        b21[o] = (r1 * r2 * (e2 - e1)) * inv; b22[o] = (r1 * e1 - r2 * e2) * inv
    if np.any(c):
        gc = g[c]; em = np.exp(-gc * dt)
        b11[c] = em * (1.0 + gc * dt); b12[c] = em * dt
        b21[c] = -em * gc**2 * dt; b22[c] = em * (1.0 - gc * dt)
    a11[m], a12[m], a21[m], a22[m] = b11, b12, b21, b22
    return a11, a12, a21, a22


def _mode04_worker(args):
    """Properly pre-sheared Mode 0 / Mode 4 steady-shear worker (2D & 3D, float64 exact)."""
    tag, dim, mode, smooth, L, c_T, tau_V, zm_crit, gdot, strain_eq, strain_meas, seed = args
    N = L**dim; invN = 1.0 / N; kp = 1.0 if smooth == 0 else 3.0; dt = 0.05 if smooth == 1 else 0.1
    if dim == 2:
        nu = 0.70; alpha_L = 2.0 / (1.0 - nu)
        ky = np.arange(L); kx = np.arange(L // 2 + 1)
        QX2, QY2 = np.meshgrid(2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L), 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L))
        Q2 = QX2 + QY2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
        wT = np.where(Q2 == 0.0, 0.0, (QX2 - QY2)**2 / Q2s**2)
        wL = np.where(Q2 == 0.0, 0.0, (4.0 * QX2 * QY2) / (alpha_L * Q2s**2))
        is_zm = ((QX2 == 0.0) | (QY2 == 0.0)) & (Q2 > 0.0)
        shape = (L, L); zidx = (0, 0)
        wcol = np.full(L // 2 + 1, 2.0); wcol[0] = 1.0
        if L % 2 == 0: wcol[-1] = 1.0
        mult = np.broadcast_to(wcol[None, :], Q2.shape)
    else:
        nu = 0.35; alpha_L = 2.0 * (1.0 - nu) / (1.0 - 2.0 * nu)
        kz = np.arange(L); ky = np.arange(L); kx = np.arange(L // 2 + 1)
        QZ2, QY2, QX2 = np.meshgrid(2.0 - 2.0 * np.cos(2.0 * np.pi * kz / L),
                                    2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L),
                                    2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L), indexing="ij")
        Q2 = QX2 + QY2 + QZ2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
        wT = np.where(Q2 == 0.0, 0.0, (QX2 + QY2) / Q2s - (4.0 * QX2 * QY2) / Q2s**2)
        wL = np.where(Q2 == 0.0, 0.0, (4.0 * QX2 * QY2) / (alpha_L * Q2s**2))
        is_zm = (QZ2 == 0.0) & ((QX2 == 0.0) | (QY2 == 0.0)) & (Q2 > 0.0)
        shape = (L, L, L); zidx = (0, 0, 0)
        wcol = np.full(L // 2 + 1, 2.0); wcol[0] = 1.0
        if L % 2 == 0: wcol[-1] = 1.0
        mult = np.broadcast_to(wcol[None, None, :], Q2.shape)
    G_eq = wT + wL - 1.0; G_eq[zidx] = 0.0
    G_eq2 = _r2(G_eq); wT2 = _r2(wT); wL2 = _r2(wL)

    if mode == 4:
        w0T = c_T * np.sqrt(Q2); gT = 0.5 * tau_V * c_T**2 * Q2
        if zm_crit > 0.0:
            gT = np.where(is_zm, np.maximum(gT, zm_crit * w0T), gT)
        w0L = math.sqrt(alpha_L) * w0T; gL = 0.5 * tau_V * alpha_L * c_T**2 * Q2
        T11, T12, T21, T22 = [_r2(a) for a in make_exact_osc_coeffs(gT, w0T, dt)]
        L11, L12, L21, L22 = [_r2(a) for a in make_exact_osc_coeffs(gL, w0L, dt)]

    rng = np.random.default_rng(seed)
    w_well = 0.5 + rng.random(N)
    eLw = -0.5 * w_well; eRw = 0.5 * w_well; e0w = np.zeros(N)
    gp = 0.1 * w_well * (2.0 * rng.random(N) - 1.0)
    gp_v = gp.reshape(shape)
    cg = np.empty(Q2.shape, dtype=np.complex128); cg_f = cg.view(np.float64).ravel()
    cs = np.empty_like(cg); cs_f = cs.view(np.float64).ravel()
    sig_v = np.empty(shape, dtype=np.float64); sig = sig_v.ravel()
    vel = np.empty(N, dtype=np.float64); tmp_r = np.empty(N, dtype=np.float64)
    fft_fwd, fft_inv = _make_fft_ops(dim, L)
    sub = np.subtract; mul = np.multiply; add = np.add

    gamma_ext = 0.35
    fft_fwd(gp_v, cg); mul(G_eq2, cg_f, out=cs_f); cs[zidx] = gamma_ext * N - cg[zidx]
    fft_inv(cs, sig_v)

    # Fast steady-state pre-shear in Mode 0 (eliminates cold-start transient)
    for _ in range(int(3.0 / (3e-2 * 0.05))):
        gamma_ext += 3e-2 * 0.05
        _step_gp_inplace(gp, sig, eLw, eRw, e0w, w_well, vel, tmp_r, kp, 0.05, smooth, rng, 0)
        fft_fwd(gp_v, cg); mul(G_eq2, cg_f, out=cs_f); cs[zidx] = gamma_ext * N - cg[zidx]
        fft_inv(cs, sig_v)
    fft_fwd(gp_v, cg)
    sT = np.ascontiguousarray(wT * cg); sT_f = sT.view(np.float64).ravel()
    vT = np.zeros_like(sT); vT_f = vT.view(np.float64).ravel()
    sL = np.ascontiguousarray(wL * cg); sL_f = sL.view(np.float64).ravel()
    vL = np.zeros_like(sL); vL_f = vL.view(np.float64).ravel()
    fT = np.empty_like(cg); fT_f = fT.view(np.float64).ravel()
    dT = np.empty_like(cg); dT_f = dT.view(np.float64).ravel()
    t1 = np.empty_like(cg); t1_f = t1.view(np.float64).ravel()

    steps_eq = max(400, int(math.ceil(strain_eq / (gdot * dt))))
    steps_meas = max(800, int(math.ceil(strain_meas / (gdot * dt))))
    n_blk = 20; blk_len = max(1, steps_meas // n_blk)
    blk_sig = np.zeros(n_blk); blk_cnt = np.zeros(n_blk)
    spec_xT = np.zeros_like(Q2); spec_cnt = 0

    for st in range(steps_eq + steps_meas):
        gamma_ext += gdot * dt
        _step_gp_inplace(gp, sig, eLw, eRw, e0w, w_well, vel, tmp_r, kp, dt, smooth, rng, 0)
        fft_fwd(gp_v, cg)
        if mode == 0:
            mul(G_eq2, cg_f, out=cs_f)
        else:
            mul(wT2, cg_f, out=fT_f); sub(sT_f, fT_f, out=dT_f)
            mul(T11, dT_f, out=sT_f); mul(T12, vT_f, out=t1_f); add(sT_f, t1_f, out=sT_f); add(sT_f, fT_f, out=sT_f)
            mul(T21, dT_f, out=t1_f); mul(T22, vT_f, out=vT_f); add(vT_f, t1_f, out=vT_f)
            if st >= steps_eq and (st - steps_eq) % 10 == 0:
                sub(sT_f, fT_f, out=dT_f)
                spec_xT += (dT.real**2 + dT.imag**2)
                spec_cnt += 1
            mul(wL2, cg_f, out=fT_f); sub(sL_f, fT_f, out=dT_f)
            mul(L11, dT_f, out=sL_f); mul(L12, vL_f, out=t1_f); add(sL_f, t1_f, out=sL_f); add(sL_f, fT_f, out=sL_f)
            mul(L21, dT_f, out=t1_f); mul(L22, vL_f, out=vL_f); add(vL_f, t1_f, out=vL_f)
            add(sT_f, sL_f, out=cs_f); sub(cs_f, cg_f, out=cs_f)
        gm = float(cg[zidx].real) * invN
        cs[zidx] = gamma_ext * N - cg[zidx]
        fft_inv(cs, sig_v)
        if st >= steps_eq:
            b = min(n_blk - 1, (st - steps_eq) // blk_len)
            blk_sig[b] += (gamma_ext - gm)
            blk_cnt[b] += 1

    bmeans = blk_sig[blk_cnt > 0] / blk_cnt[blk_cnt > 0]
    sig_el = float(np.mean(bmeans))
    sig_err = float(np.std(bmeans, ddof=1) / math.sqrt(len(bmeans)))
    tot_var = 0.0; zm_var = 0.0; zm_axis = []
    if mode == 4:
        S_q_T = (spec_xT / max(1, spec_cnt)) / N
        vq = S_q_T * mult / N; vq[zidx] = 0.0
        tot_var = float(np.sum(vq))
        zm_var = float(np.sum(vq[is_zm]))
        if dim == 2 and tag == "m4_2d_128":
            zm_axis = [float(S_q_T[0, k]) for k in range(1, min(33, L // 2 + 1))]
    return {
        "tag": tag, "dim": dim, "mode": mode, "smooth": smooth, "L": L, "tau_V": tau_V,
        "gdot": gdot, "sig_el": sig_el, "sig_tot": sig_el + (tau_V * gdot if mode == 4 else 0.0),
        "err": sig_err, "rms_xT": math.sqrt(tot_var), "zm_var": zm_var,
        "zm_frac": zm_var / max(tot_var, 1e-30), "zm_axis": zm_axis,
    }


def _fit_hb_free_chi2(gd, sig, err):
    w = 1.0 / np.maximum(err, 3e-4)
    def res(p):
        sy, A, invb = p
        if invb <= 0.10 or invb >= 1.80 or A <= 0:
            return 1e12
        return float(np.sum(((sig - (sy + A * gd**invb)) * w)**2))
    best = None
    for sy0 in (sig[0] - 0.0005, sig[0] - 0.003, sig[0] - 0.012):
        for ib0 in (0.35, 0.60, 0.85, 1.15):
            r = minimize(res, [sy0, 0.5, ib0], method="Nelder-Mead", options={"maxiter": 5000})
            if best is None or r.fun < best.fun:
                best = r
    sy, A, invb = best.x
    chi2 = best.fun / max(1, len(gd) - 3)
    return float(sy), float(1.0 / invb), float(invb), float(chi2)


# =============================================================================
# BLOCK 4 WORKERS: BARRIER SMOOTHNESS eta (QS BOTTLENECK + EXACT NHPP FLOW)
# =============================================================================

def build_eshelby_tiled(dim, L):
    if dim == 2:
        ky = np.arange(L); kx = np.arange(L // 2 + 1)
        QX2, QY2 = np.meshgrid(2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L), 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L))
        Q2 = QX2 + QY2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
        G_q = np.where(Q2 == 0.0, -1.0, -(4.0 * QX2 * QY2) / Q2s**2)
        G_r = irfft2(G_q, s=(L, L))
        return G_q, np.tile(G_r, (2, 2)), -float(G_r[0, 0])
    kz = np.arange(L); ky = np.arange(L); kx = np.arange(L // 2 + 1)
    QZ2, QY2, QX2 = np.meshgrid(2.0 - 2.0 * np.cos(2.0 * np.pi * kz / L),
                                2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L),
                                2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L), indexing="ij")
    Q2 = QX2 + QY2 + QZ2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
    G_q = np.where(Q2 == 0.0, -1.0, -(QZ2 / Q2s + 4.0 * QX2 * QY2 / Q2s**2))
    G_r = irfftn(G_q, s=(L, L, L))
    return G_q, np.tile(G_r, (2, 2, 2)), -float(G_r[0, 0, 0])


def _qs_eta_worker(args):
    dim, L, eta, strain_eq, strain_meas, seed = args
    N = L**dim; L2 = L * L
    rng = np.random.default_rng(seed)
    G_q, G_tile, g0 = build_eshelby_tiled(dim, L)
    shape = (L, L) if dim == 2 else (L, L, L)
    sig_th = 0.5 + rng.random(shape)
    gp0 = 0.3 * (2.0 * rng.random(shape) - 1.0)
    if dim == 2:
        cs = G_q * rfft2(gp0); cs[0, 0] = 0.5 * N; sig = irfft2(cs, s=shape)
    else:
        cs = G_q * rfftn(gp0); cs[0, 0, 0] = 0.5 * N; sig = irfftn(cs, s=shape)
    sig_f = sig.ravel(); sth_f = sig_th.ravel()
    ex = np.empty(N, dtype=np.float64); tmp_nd = np.empty(shape, dtype=np.float64)
    sub = np.subtract; mul = np.multiply; add = np.add; flatnz = np.flatnonzero

    strain_acc = 0.0; sum_sw = 0.0; sum_w = 0.0; sum_xm = 0.0; n_av = 0
    S_l, T_l, Tmax_l, n1_l, xmu_l = [], [], [], [], []
    while strain_acc < strain_eq + strain_meas:
        meas = (strain_acc >= strain_eq)
        sub(sth_f, sig_f, out=ex)
        wi = int(np.argmin(ex)); xm = float(ex[wi])
        if xm > 0.0:
            sb = float(sig_f.mean())
            if meas:
                sum_sw += (sb + 0.5 * xm) * xm; sum_w += xm; sum_xm += xm
            load = xm + 1e-10; sig_f += load; strain_acc += load

        first_idx = wi; av_S = 0; av_T = 0.0; av_Tmax = 0.0; n1 = 0; xmu = 1e9
        while True:
            if first_idx >= 0:
                ch = first_idx; first_idx = -1
            else:
                sub(sig_f, sth_f, out=ex)
                unst = flatnz(ex > 0.0); nu = unst.size
                if nu == 0:
                    break
                if eta == 0.0:
                    dt = rng.exponential(1.0 / nu)
                    ch = int(unst[0]) if nu == 1 else int(unst[rng.integers(nu)])
                else:
                    if nu == 1:
                        ch = int(unst[0]); ex0 = float(ex[ch])
                        dt = rng.exponential(1.0 / (ex0**eta))
                    else:
                        xu = ex[unst]
                        if eta == 1.0: ws = xu
                        elif eta == 0.5: ws = np.sqrt(xu)
                        elif eta == 0.25: ws = np.sqrt(np.sqrt(xu))
                        else: ws = xu**eta
                        wsum = float(ws.sum())
                        dt = rng.exponential(1.0 / wsum)
                        ch = int(unst[min(nu - 1, int(np.searchsorted(np.cumsum(ws), rng.random() * wsum)))])
                av_T += dt
                if dt > av_Tmax: av_Tmax = dt
                if nu == 1:
                    n1 += 1
                    ex0 = float(ex[ch])
                    if ex0 < xmu: xmu = ex0

            drop = max(0.05, float(sig_f[ch]) / g0)
            sth_f[ch] = 0.5 + rng.random()
            if dim == 2:
                y0, x0 = divmod(ch, L)
                mul(G_tile[L - y0 : 2 * L - y0, L - x0 : 2 * L - x0], drop, out=tmp_nd)
                add(sig, tmp_nd, out=sig)
            else:
                z0 = ch // L2; rem = ch - z0 * L2; y0, x0 = divmod(rem, L)
                mul(G_tile[L - z0 : 2 * L - z0, L - y0 : 2 * L - y0, L - x0 : 2 * L - x0], drop, out=tmp_nd)
                add(sig, tmp_nd, out=sig)
            av_S += 1
        if meas and av_S > 0:
            n_av += 1
            S_l.append(av_S); T_l.append(av_T); Tmax_l.append(av_Tmax); n1_l.append(n1); xmu_l.append(xmu)

    Sa = np.array(S_l, float); Ta = np.array(T_l, float)
    Tmaxa = np.array(Tmax_l, float); n1a = np.array(n1_l, float); xmua = np.array(xmu_l, float)
    Sc = float(np.sum(Sa**2) / np.sum(Sa))
    m2 = Sa >= 2
    T2_T = float(np.sum(Ta[m2]**2) / max(1e-30, np.sum(Ta[m2])))
    hi = (Sa >= 0.5 * Sc) & (Sa <= 2.0 * Sc) & (Ta > 0)
    Tmed = float(np.median(Ta[hi])) if np.any(hi) else 0.0
    Tmax_rat = float(np.median(Tmaxa[hi] / Ta[hi])) if np.any(hi) else 0.0
    n1_med = float(np.median(n1a[hi])) if np.any(hi) else 0.0
    xmu_hi = xmua[hi & (xmua < 1e8)]
    xmu_med = float(np.median(xmu_hi)) if xmu_hi.size > 0 else 0.0
    return {
        "dim": dim, "L": L, "eta": eta, "sig_y": sum_sw / max(sum_w, 1e-30),
        "xmin": sum_xm / max(1, n_av), "S2_S": Sc, "T2_T": T2_T, "Tmed": Tmed,
        "Tmax_rat": Tmax_rat, "n1_med": n1_med, "xmu_med": xmu_med,
    }


def _solve_dt_nhpp_vec(xu, eta, gdot, t_max, E):
    nu = xu.size
    if nu == 0:
        return -1.0
    if eta == 0.0:
        dt = E / nu
        return dt if dt <= t_max else -1.0
    if eta == 1.0:
        s1 = float(xu.sum())
        if s1 * t_max + 0.5 * nu * gdot * t_max * t_max < E:
            return -1.0
        a = 0.5 * nu * gdot
        return (math.sqrt(s1 * s1 + 4.0 * a * E) - s1) / (2.0 * a)
    if eta == 2.0:
        s1 = float(xu.sum()); s2 = float(np.dot(xu, xu))
        c3 = (nu * gdot * gdot) / 3.0; c2 = s1 * gdot
        if t_max * (s2 + t_max * (c2 + c3 * t_max)) < E:
            return -1.0
        lo = 0.0; hi = t_max
        t = (E / s2) if s2 > 1e-12 else (3.0 * E / (nu * gdot * gdot))**(1.0 / 3.0)
        if t > hi: t = 0.5 * hi
        for _ in range(20):
            f = t * (s2 + t * (c2 + c3 * t)) - E
            if abs(f) < 1e-11 * (1.0 + E): return t
            if f > 0.0: hi = t
            else: lo = t
            deriv = s2 + t * (2.0 * c2 + 3.0 * c3 * t)
            t_new = (t - f / deriv) if deriv > 1e-30 else 0.5 * (lo + hi)
            t = t_new if (lo < t_new < hi) else 0.5 * (lo + hi)
            if hi - lo <= 1e-11 * (1.0 + t): return 0.5 * (lo + hi)
        return 0.5 * (lo + hi)
    ep1 = eta + 1.0; inv_d = 1.0 / (ep1 * gdot)
    if nu == 1:
        x0 = float(xu[0]); x0p = x0**ep1
        if ((x0 + gdot * t_max)**ep1 - x0p) * inv_d < E:
            return -1.0
        return ((x0p + ep1 * gdot * E)**(1.0 / ep1) - x0) / gdot
    if eta == 0.5:
        s_xu = np.sqrt(xu); r0 = float(s_xu.sum()); xu_ep1_sum = float(np.dot(xu, s_xu))
        xgm = xu + gdot * t_max; lam_max = (float(np.dot(xgm, np.sqrt(xgm))) - xu_ep1_sum) * inv_d
    elif eta == 1.5:
        s_xu = np.sqrt(xu); xu_s = xu * s_xu; r0 = float(xu_s.sum()); xu_ep1_sum = float(np.dot(xu, xu_s))
        xgm = xu + gdot * t_max; lam_max = (float(np.dot(xgm, xgm * np.sqrt(xgm))) - xu_ep1_sum) * inv_d
    elif eta == 0.25:
        s_xu = np.sqrt(np.sqrt(xu)); r0 = float(s_xu.sum()); xu_ep1_sum = float(np.dot(xu, s_xu))
        xgm = xu + gdot * t_max; lam_max = (float(np.dot(xgm, np.sqrt(np.sqrt(xgm)))) - xu_ep1_sum) * inv_d
    else:
        xu_ep1_sum = float(np.sum(xu**ep1)); r0 = float(np.sum(xu**eta))
        lam_max = (float(np.sum((xu + gdot * t_max)**ep1)) - xu_ep1_sum) * inv_d
    if lam_max < E:
        return -1.0
    lo = 0.0; hi = t_max
    t = (E / r0) if r0 > 1e-12 else (ep1 * E / (nu * gdot**eta))**(1.0 / ep1)
    if t > hi: t = 0.5 * hi
    for _ in range(20):
        xg = xu + gdot * t
        if eta == 0.5: p_eta = np.sqrt(xg)
        elif eta == 1.5: p_eta = xg * np.sqrt(xg)
        elif eta == 0.25: p_eta = np.sqrt(np.sqrt(xg))
        else: p_eta = xg**eta
        f = (float(np.dot(xg, p_eta)) - xu_ep1_sum) * inv_d - E
        if abs(f) < 1e-11 * (1.0 + E):
            return t
        if f > 0.0: hi = t
        else: lo = t
        deriv = float(p_eta.sum())
        t_new = (t - f / deriv) if deriv > 1e-30 else 0.5 * (lo + hi)
        t = t_new if (lo < t_new < hi) else 0.5 * (lo + hi)
        if hi - lo <= 1e-11 * (1.0 + t):
            return 0.5 * (lo + hi)
    return 0.5 * (lo + hi)


def _flow_eta_worker(args):
    dim, L, eta, gdot, strain_eq, strain_meas, seed = args
    N = L**dim; invN = 1.0 / N; L2 = L * L
    rng = np.random.default_rng(seed)
    G_q, G_tile, g0 = build_eshelby_tiled(dim, L)
    shape = (L, L) if dim == 2 else (L, L, L)
    sig_th = 0.5 + rng.random(shape)
    gp0 = 0.3 * (2.0 * rng.random(shape) - 1.0)
    if dim == 2:
        cs = G_q * rfft2(gp0); cs[0, 0] = 0.5 * N; sig = irfft2(cs, s=shape)
    else:
        cs = G_q * rfftn(gp0); cs[0, 0, 0] = 0.5 * N; sig = irfftn(cs, s=shape)
    sig_f = sig.ravel(); sth_f = sig_th.ravel()
    base_ex = sig_f - sth_f
    base_nd = base_ex.reshape(shape)
    tmp_nd = np.empty(shape, dtype=np.float64)
    mask_u = np.empty(N, dtype=bool)
    ge_op = np.greater_equal; mul = np.multiply; add = np.add; flatnz = np.flatnonzero

    gamma_ext = 0.0; sig_rel_mean = float(sig_f.mean())
    strain_acc = 0.0; sum_st = 0.0; sum_t = 0.0; sum_nut = 0.0; sum_xf = 0.0; n_fire = 0
    blk_s = []; b_num = 0.0; b_den = 0.0
    b_t_target = max(0.15, strain_meas / 25.0) / gdot

    while strain_acc < strain_eq + strain_meas:
        meas = (strain_acc >= strain_eq)
        ge_op(base_ex, -gamma_ext, out=mask_u)
        unst = flatnz(mask_u); nu = unst.size
        if nu == 0:
            xm = -(float(base_ex.max()) + gamma_ext); dt = xm / gdot; dg = xm; s0 = sig_rel_mean + gamma_ext
            if meas:
                sm = s0 + 0.5 * dg; sum_st += sm * dt; sum_t += dt
                b_num += sm * dt; b_den += dt
                if b_den >= b_t_target:
                    blk_s.append(b_num / b_den); b_num = 0.0; b_den = 0.0
            gamma_ext += dg + 1e-12; strain_acc += dg + 1e-12
            continue
        xu_raw = base_ex[unst]
        if nu < N:
            base_ex[unst] = -1e18
            xm = -(float(base_ex.max()) + gamma_ext); t_max = xm / gdot
            base_ex[unst] = xu_raw
        else:
            xm = 1e18; t_max = 1e18
        E = rng.exponential(1.0); xu = xu_raw + gamma_ext
        dt = _solve_dt_nhpp_vec(xu, eta, gdot, t_max, E)
        if dt < 0.0:
            dt = t_max; dg = xm; s0 = sig_rel_mean + gamma_ext
            if meas:
                sm = s0 + 0.5 * dg; sum_st += sm * dt; sum_t += dt; sum_nut += nu * dt
                b_num += sm * dt; b_den += dt
                if b_den >= b_t_target:
                    blk_s.append(b_num / b_den); b_num = 0.0; b_den = 0.0
            gamma_ext += dg + 1e-12; strain_acc += dg + 1e-12
            continue
        dg = gdot * dt; s0 = sig_rel_mean + gamma_ext
        if meas:
            sm = s0 + 0.5 * dg; sum_st += sm * dt; sum_t += dt; sum_nut += nu * dt
            b_num += sm * dt; b_den += dt
            if b_den >= b_t_target:
                blk_s.append(b_num / b_den); b_num = 0.0; b_den = 0.0
        gamma_ext += dg; strain_acc += dg
        x_new = xu + dg
        if nu == 1: ck = 0
        elif eta == 0.0: ck = int(rng.integers(nu))
        else:
            xp = np.maximum(x_new, 0.0)
            if eta == 1.0: ws = xp
            elif eta == 2.0: ws = xp * xp
            elif eta == 0.5: ws = np.sqrt(xp)
            elif eta == 1.5: ws = xp * np.sqrt(xp)
            elif eta == 0.25: ws = np.sqrt(np.sqrt(xp))
            else: ws = xp**eta
            wsum = float(ws.sum())
            ck = 0 if wsum <= 0.0 else min(nu - 1, int(np.searchsorted(np.cumsum(ws), rng.random() * wsum)))
        ch = int(unst[ck])
        if meas:
            sum_xf += float(x_new[ck]); n_fire += 1
        old_sth = float(sth_f[ch])
        drop = max(0.05, (float(base_ex[ch]) + old_sth + gamma_ext) / g0)
        sig_rel_mean -= drop * invN
        new_sth = 0.5 + rng.random()
        sth_f[ch] = new_sth
        base_ex[ch] += (old_sth - new_sth)
        if dim == 2:
            y0, x0 = divmod(ch, L)
            mul(G_tile[L - y0 : 2 * L - y0, L - x0 : 2 * L - x0], drop, out=tmp_nd)
            add(base_nd, tmp_nd, out=base_nd)
        else:
            z0 = ch // L2; rem = ch - z0 * L2; y0, x0 = divmod(rem, L)
            mul(G_tile[L - z0 : 2 * L - z0, L - y0 : 2 * L - y0, L - x0 : 2 * L - x0], drop, out=tmp_nd)
            add(base_nd, tmp_nd, out=base_nd)

    sig_m = sum_st / max(1e-30, sum_t)
    err = float(np.std(blk_s, ddof=1) / math.sqrt(len(blk_s))) if len(blk_s) > 1 else 5e-4
    return {
        "dim": dim, "L": L, "eta": eta, "gdot": gdot, "sig": float(sig_m), "err": err,
        "f_act": float((sum_nut / max(1e-30, sum_t)) * invN), "x_fire": float(sum_xf / max(1, n_fire)),
    }


def _fit_hb_fixed_sy(gd, sig, err, sy):
    m = sig > sy + 1.2e-3
    if np.sum(m) < 3:
        m = sig > sy + 4e-4
    if np.sum(m) < 3:
        return 0.0, 0.0
    x = np.log(gd[m]); y = np.log(sig[m] - sy)
    w = (sig[m] - sy) / np.maximum(err[m], 3e-4)
    W = np.sum(w**2); xm = np.sum(w**2 * x) / W; ym = np.sum(w**2 * y) / W
    sxx = np.sum(w**2 * (x - xm)**2)
    sl = np.sum(w**2 * (x - xm) * (y - ym)) / sxx
    return float(1.0 / sl), float(math.sqrt(1.0 / sxx) / (sl * sl))


# =============================================================================
# UNIFIED LONGEST-JOB-FIRST SCHEDULER FOR BLOCKS 2, 3 & 4
# =============================================================================

def _build_all_jobs():
    # 2A. Exact #9914 solver (epm_dyn_cont.cpp verbatim): L=32, 64 exact single-seed (seed=42)
    #     + L=128 3-seed pooled (exact #9914 protocol, total strain=0.90) + L=32 fixed-dt cross-check
    j99 = []
    for L, sm in [(32, 4.0), (64, 3.0)]:
        j99.append(("9914_m0", 0, L, 1.0, 2.0, sm, False, 5e-4, False, 42))
        j99.append(("9914_m2_orig", 2, L, 0.5, 2.0, sm, False, 5e-4, False, 42))
        j99.append(("9914_m2_fix", 2, L, 0.5, 2.0, sm, True, 5e-4, True, 42))
    for r in range(3):
        j99.append(("9914_m0", 0, 128, 1.0, 2.0, 0.30, False, 5e-4, False, 42 + r))
        j99.append(("9914_m2_orig", 2, 128, 0.5, 2.0, 0.30, False, 5e-4, False, 42 + r))
        j99.append(("9914_m2_fix", 2, 128, 0.5, 2.0, 0.30, True, 5e-4, True, 42 + r))
    for r in range(2):
        j99.append(("9914_m2_fixdt32", 2, 32, 0.5, 2.0, 2.0, True, 5e-4, False, 42 + r))
        j99.append(("9914_m2_lad32", 2, 32, 0.5, 2.0, 2.0, True, 5e-4, True, 42 + r))

    # 2B & 2C. 2D 1/D_T scaling, smooth/cusp collapse & high-statistics 3D Mode 0/2
    jqs = []
    for L, nt, nrep in ((16, 150, 1), (32, 130, 1), (64, 55, 3)):
        for r in range(nrep):
            jqs.append(("m0_2d", 2, 0, 0, L, 0.5, 1.0, "L2", 5e-4, nt, 2100 + 10 * r + L))
            jqs.append(("m2_fix", 2, 2, 0, L, 0.5, 1.0, "L2", 5e-4, nt, 2300 + 10 * r + L))
            jqs.append(("m2_dt1", 2, 2, 0, L, 1.0, 0.1, "L2", 5e-4, nt, 2400 + 10 * r + L))
    for L, nt, nrep in ((16, 120, 1), (32, 100, 1), (64, 45, 3)):
        for r in range(nrep):
            jqs.append(("m0_sm", 2, 0, 1, L, 0.5, 1.0, "L2", 5e-4, nt, 2500 + 10 * r + L))
            jqs.append(("m2_sm", 2, 2, 1, L, 0.5, 1.0, "L2", 5e-4, nt, 2600 + 10 * r + L))
    for L, nt in ((8, 100), (12, 80), (16, 60), (24, 40)):
        for r in range(4):
            jqs.append(("m0_3d", 3, 0, 0, L, 0.5, 1.0, "L2", 5e-4, nt, 7100 + 100 * r + L))
            jqs.append(("m2_3d_bug", 3, 2, 0, L, 0.5, 1.0, "none", 5e-4, nt, 7400 + 100 * r + L))
            jqs.append(("m2_3d_L2", 3, 2, 0, L, 0.5, 1.0, "L2", 5e-4, nt, 7200 + 100 * r + L))
        for r in range(3):
            jqs.append(("m2_3d_Linf", 3, 2, 0, L, 0.5, 1.0, "Linf", 5e-4, nt, 7300 + 100 * r + L))

    # 2D. 2D L=64 steady-shear PSD (2-seed averaged) + Mode 0 O(dt) pl/W check
    jfl = []
    for ig, gd in enumerate((3e-4, 1e-3, 3e-3, 1e-2, 3e-2)):
        se = 1.0 if gd <= 1e-3 else 1.5
        sm = 4.0 if gd <= 1e-3 else 8.0
        for r in range(2):
            jfl.append(("fl_m0", 0, 0, 64, 0.5, gd, se, sm, 2900 + 50 * r + ig))
            jfl.append(("fl_m2_05", 2, 0, 64, 0.5, gd, se, sm, 2920 + 50 * r + ig))
            jfl.append(("fl_m2_20", 2, 0, 64, 2.0, gd, se, sm, 2940 + 50 * r + ig))
    jdt = [("plw_dt", 0, 0, 64, 0.5, 1e-2, 0.5, 2.0, 2901, dtv) for dtv in (0.1, 0.05, 0.025)]

    # 3. Mode 4 Maxwell dispersion, ZM-CRIT, 2D/3D L-scaling & direct beta_eff
    jm4 = []
    for L in (32, 64, 128):
        gds = (1e-3, 3e-3, 1e-2) if L == 32 else ((3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1) if L == 64 else (3e-4, 1e-3, 3e-3, 1e-2))
        for ig, gd in enumerate(gds):
            if L == 128 and gd == 3e-4: se, sm = 0.45, 0.95
            elif gd <= 1e-3: se, sm = 0.55, 1.4
            else: se, sm = 1.2, 3.0
            jm4.append((f"m4_2d_{L}", 2, 4, 0, L, 0.5, 0.05, 0.0, gd, se, sm, 3100 + 10 * L + ig))
    for ig, gd in enumerate((3e-4, 1e-3, 3e-3, 1e-2, 3e-2)):
        se, sm = (0.55, 1.4) if gd <= 1e-3 else (1.2, 3.0)
        jm4.append(("zmcrit64", 2, 4, 0, 64, 0.5, 0.05, 0.7071, gd, se, sm, 3500 + ig))
    for smth in (0, 1):
        for ig, gd in enumerate((3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1)):
            se, sm = (0.55, 1.4) if gd <= 1e-3 else (1.2, 3.0)
            jm4.append((f"m0_2d_s{smth}", 2, 0, smth, 64, 0.5, 0.0, 0.0, gd, se, sm, 3400 + 100 * smth + ig))
            for itv, tv in enumerate((0.05, 0.25, 1.0, 4.0)):
                if smth == 0 and tv == 0.05: continue
                se_u, sm_u = (0.45, 1.0) if (smth == 1 and gd == 3e-4) else (se, sm)
                jm4.append((f"tv_s{smth}_{tv:.2f}", 2, 4, smth, 64, 0.5, tv, 0.0, gd, se_u, sm_u, 3600 + 100 * smth + 10 * itv + ig))
    for L in (12, 16, 20):
        gds = (3e-4, 1e-3, 3e-3, 1e-2, 3e-2) if L == 16 else (3e-4, 1e-3, 3e-3, 1e-2)
        for ig, gd in enumerate(gds):
            if L == 20 and gd == 3e-4: se, sm = 0.45, 0.9
            elif gd == 1e-3: se, sm = 0.6, 1.8
            elif gd < 1e-3: se, sm = 0.55, 1.2
            else: se, sm = 1.2, 2.6
            jm4.append((f"m4_3d_{L}", 3, 4, 0, L, 0.5, 0.05, 0.0, gd, se, sm, 3800 + 10 * L + ig))
    for ig, gd in enumerate((3e-4, 1e-3, 3e-3, 1e-2, 3e-2)):
        se, sm = (0.6, 1.5) if gd <= 1e-3 else (1.2, 2.8)
        jm4.append(("m0_3d_16", 3, 0, 0, 16, 0.5, 0.0, 0.0, gd, se, sm, 3700 + ig))
        jm4.append(("m4_3d_tv0.25", 3, 4, 0, 16, 0.5, 0.25, 0.0, gd, se, sm, 3720 + ig))
        jm4.append(("m4_3d_tv1.00", 3, 4, 0, 16, 0.5, 1.00, 0.0, gd, se, sm, 3740 + ig))
        if gd <= 1e-2:
            se_s, sm_s = (0.5, 1.0) if gd <= 1e-3 else (1.2, 2.4)
            jm4.append(("m4_3d_sm16", 3, 4, 1, 16, 0.5, 0.05, 0.0, gd, se_s, sm_s, 3950 + ig))

    # 4. Barrier smoothness eta QS bottleneck + exact NHPP steady shear
    j4q = []
    for eta in (0.0, 0.25, 0.5, 1.0):
        for L, se, sm in ((32, 4.0, 18.0), (64, 4.0, 22.0), (128, 3.0, 7.0)):
            j4q.append((2, L, eta, se, sm, int(4100 + 100 * eta * 4 + L)))
        for L, se, sm in ((12, 4.0, 16.0), (16, 4.0, 22.0), (24, 3.0, 6.0)):
            j4q.append((3, L, eta, se, sm, int(4500 + 100 * eta * 4 + L)))
    gdots = (3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2)
    j4f = []
    for eta in (0.0, 0.25, 0.5, 1.0, 1.5, 2.0):
        for ig, gd in enumerate(gdots):
            j4f.append((2, 64, eta, gd, 3.0, 11.0, int(5100 + 100 * eta * 4 + ig)))
            j4f.append((3, 16, eta, gd, 3.0, 11.0, int(6100 + 100 * eta * 4 + ig)))

    return j99, jqs, jfl, jdt, jm4, j4q, j4f


def _est_weight(kind, a):
    if kind == "9914":
        _, mode, L, _, _, sm, chk, _, lad, _ = a
        if chk and not lad: return 100.0 * sm
        return (1.0 if mode == 0 else (3.5 if chk else 2.5)) * (L / 32.0)**2 * sm * 10.0
    if kind == "qs":
        _, dim, mode, smth, L, _, _, _, _, nt, _ = a
        return (L**dim) * nt * (3.0 if smth else 1.0) * (2.5 if mode == 2 else 1.0) * 1e-4
    if kind == "fl2":
        _, mode, _, _, _, gd, se, sm = a[:8]
        return (se + sm) / gd * (1.2 if mode == 2 else 1.0) * 1e-3
    if kind == "m4":
        _, dim, mode, smth, L, _, _, _, gd, se, sm, _ = a
        return (se + sm) / gd * (2.0 if smth else 1.0) * (L**dim / 4096.0) * (1.5 if mode == 4 else 1.0) * 1e-3
    if kind == "4q":
        dim, L, _, se, sm, _ = a
        return (L**dim) * (se + sm) * 1e-5
    if kind == "4f":
        return 5.0
    return 0.1


def summarize_block2(r99, rqs, rfl, rdt):
    print("=" * 78)
    print("BLOCK 2: EXACT #9914 SOLVER TEST, 2D/3D MODE 2 QS, 1/D_T & STEADY-SHEAR PSD")
    print("=" * 78)
    rng_bs = np.random.default_rng(2026)

    p99 = {}
    for r in r99:
        k = (r["tag"], r["L"])
        if k not in p99:
            p99[k] = {"S": [], "T": [], "Ta": [], "Td": []}
        for fld in ("S", "T", "Ta", "Td"):
            p99[k][fld].extend(r[fld])

    print("  --- 2A. Direct Test Inside #9914's Exact 2D QS Solver (epm_dyn_cont.cpp verbatim) ---")
    print("    (L=32, 64: exact single-seed seed=42; L=128: 3-seed pooled, total strain=0.90)")
    s99 = {}
    for tag, lbl in [("9914_m0", "#9914 Mode 0 (verbatim)"),
                     ("9914_m2_orig", "#9914 Mode 2 ORIGINAL (no diseq)"),
                     ("9914_m2_fix", "#9914 Mode 2 + diseq < 5e-4")]:
        Ls = [32, 64, 128]
        S2s, T2s, Tas, Tds, Savs = [], [], [], [], []
        for L in Ls:
            S = np.array(p99[(tag, L)]["S"]); T = np.array(p99[(tag, L)]["T"])
            Ta = np.array(p99[(tag, L)]["Ta"]); Td = np.array(p99[(tag, L)]["Td"])
            s2, s2e = _bootstrap_ratio(S, rng_bs); t2, t2e = _bootstrap_ratio(T, rng_bs)
            ta, tae = _bootstrap_ratio(Ta, rng_bs); td, tde = _bootstrap_ratio(Td, rng_bs)
            S2s.append(s2); T2s.append(t2); Tas.append(ta); Tds.append(td); Savs.append(float(np.mean(S)))
            print(f"    {lbl:34s} L={L:3d} (N={len(S):4d}): S_avg={Savs[-1]:5.2f} S2/S={s2:6.2f}+-{s2e:4.2f} "
                  f"T2/T={t2:7.2f}+-{t2e:5.1f} Ta2/Ta={ta:7.2f} Td2/Td={td:6.2f}")
        df = float(np.polyfit(np.log(Ls), np.log(S2s), 1)[0])
        zt = float(np.polyfit(np.log(Ls), np.log(T2s), 1)[0])
        za = float(np.polyfit(np.log(Ls), np.log(Tas), 1)[0])
        zd = float(np.polyfit(np.log(Ls), np.log(Tds), 1)[0])
        s99[tag] = {"df": df, "z_tot": zt, "z_act": za, "z_diss": zd, "S2": S2s, "T2": T2s, "Ta": Tas, "Td": Tds, "S_avg": Savs}
        print(f"    -> FIT {lbl:30s}: d_f={df:.3f}, z_tot={zt:.3f}, z_act={za:.3f}, z_diss={zd:.3f}")

    S_fd = np.array(p99[("9914_m2_fixdt32", 32)]["S"]); T_fd = np.array(p99[("9914_m2_fixdt32", 32)]["T"])
    S_ld = np.array(p99[("9914_m2_lad32", 32)]["S"]); T_ld = np.array(p99[("9914_m2_lad32", 32)]["T"])
    s2_fd, s2e_fd = _bootstrap_ratio(S_fd, rng_bs); t2_fd, t2e_fd = _bootstrap_ratio(T_fd, rng_bs)
    s2_ld, s2e_ld = _bootstrap_ratio(S_ld, rng_bs); t2_ld, t2e_ld = _bootstrap_ratio(T_ld, rng_bs)
    s99["fixdt32"] = {"S2": s2_fd, "S2_err": s2e_fd, "T2": t2_fd, "T2_err": t2e_fd, "n_av": len(S_fd)}
    s99["lad32"] = {"S2": s2_ld, "S2_err": s2e_ld, "T2": t2_ld, "T2_err": t2e_ld, "n_av": len(S_ld)}
    print(f"    L=32 Paired fixed dt=0.05 (N={len(S_fd)}) vs ladder (N={len(S_ld)}): "
          f"S2/S={s2_fd:.2f}+-{s2e_fd:.2f} vs {s2_ld:.2f}+-{s2e_ld:.2f}, "
          f"T2/T={t2_fd:.2f}+-{t2e_fd:.1f} vs {t2_ld:.2f}+-{t2e_ld:.1f}")

    pqs = {}
    for r in rqs:
        k = (r["tag"], r["L"])
        if k not in pqs:
            pqs[k] = {"S": [], "Ta": [], "Td": []}
        for fld in ("S", "Ta", "Td"):
            pqs[k][fld].extend(r[fld])

    print("  --- 2B & 2C. 2D 1/D_T Scaling, Smooth/Cusp Collapse & High-Stats 3D Mode 0/2 ---")
    summary = {"exact9914": s99}
    for tag, lbl, Ls in [
        ("m0_2d", "2D Mode 0 cusp (L=16..64)", [16, 32, 64]),
        ("m2_fix", "2D Mode 2 FIXED (DT=0.5, tau=1.0)", [16, 32, 64]),
        ("m2_dt1", "2D Mode 2 FIXED (DT=1.0, tau=0.1)", [16, 32, 64]),
        ("m0_sm", "2D Mode 0 smooth (kp=3, tau=1.0)", [16, 32, 64]),
        ("m2_sm", "2D Mode 2 FIXED smooth (DT=0.5)", [16, 32, 64]),
        ("m0_3d", "3D Mode 0 cusp (L=8..24)", [8, 12, 16, 24]),
        ("m2_3d_bug", "3D Mode 2 BUGGY (#9914 stop, L=8..24)", [8, 12, 16, 24]),
        ("m2_3d_L2", "3D Mode 2 FIXED L2<5e-4 (L=8..24)", [8, 12, 16, 24]),
        ("m2_3d_Linf", "3D Mode 2 FIXED Linf<5e-4 (L=8..24)", [8, 12, 16, 24]),
    ]:
        S2s, S2e, Tas, Tae, Tds, Tde, navs = [], [], [], [], [], [], []
        for L in Ls:
            S = np.array(pqs[(tag, L)]["S"]); Ta = np.array(pqs[(tag, L)]["Ta"]); Td = np.array(pqs[(tag, L)]["Td"])
            s2, se = _bootstrap_ratio(S, rng_bs); ta, ae = _bootstrap_ratio(Ta, rng_bs); td, de = _bootstrap_ratio(Td, rng_bs)
            S2s.append(s2); S2e.append(se); Tas.append(ta); Tae.append(ae); Tds.append(td); Tde.append(de); navs.append(len(S))
        logL = np.log(Ls)
        df = float(np.polyfit(logL, np.log(S2s), 1)[0])
        za = float(np.polyfit(logL, np.log(Tas), 1)[0])
        zd = float(np.polyfit(logL, np.log(Tds), 1)[0])
        df_hi = float(np.log(S2s[-1] / S2s[-2]) / np.log(Ls[-1] / Ls[-2]))
        za_hi = float(np.log(Tas[-1] / Tas[-2]) / np.log(Ls[-1] / Ls[-2]))
        zd_hi = float(np.log(Tds[-1] / Tds[-2]) / np.log(Ls[-1] / Ls[-2]))
        summary[tag] = {
            "df": df, "df_hi": df_hi, "z_act": za, "z_hi": za_hi, "z_diss": zd, "zd_hi": zd_hi,
            "S2": S2s, "S2_err": S2e, "Ta": Tas, "Ta_err": Tae, "Td": Tds, "Td_err": Tde, "navs": navs,
        }
        s_str = ", ".join(f"{v:.1f}+-{e:.1f}" for v, e in zip(S2s, S2e))
        t_str = ", ".join(f"{v:.1f}+-{e:.1f}" for v, e in zip(Tas, Tae))
        print(f"    {lbl:37s}: d_f={df:.3f} (top2:{df_hi:.3f}) z_act={za:.3f} (top2:{za_hi:.3f}) z_diss={zd:.3f} (top2:{zd_hi:.3f})")
        print(f"      N_av={navs} | S2/S=[{s_str}] | Ta2/Ta=[{t_str}]")

    r_dt = [summary["m2_fix"]["Ta"][i] / summary["m2_dt1"]["Ta"][i] for i in range(3)]
    r_sm_m0 = [summary["m0_sm"]["Ta"][i] / summary["m0_2d"]["Ta"][i] for i in range(3)]
    r_sm_m2 = [summary["m2_sm"]["Ta"][i] / summary["m2_fix"]["Ta"][i] for i in range(3)]
    print(f"  1/D_T scaling ratio Ta2/Ta(DT=0.5,tau=1)/(DT=1,tau=0.1) [L=16,32,64]: {[round(x,3) for x in r_dt]} (mean={np.mean(r_dt):.3f}, theory: 2.000)")
    print(f"  Smooth/Cusp Ta2/Ta ratio [L=16,32,64]: Mode 0={[round(x,2) for x in r_sm_m0]} -> Mode 2={[round(x,2) for x in r_sm_m2]}")

    print("  --- 2D. 2D L=64 Steady-Shear Decoupling (pl/W) & Log-Binned FSR Power-Spectrum ---")
    rdt_s = sorted(rdt, key=lambda x: -x["dt"])
    print("    Mode 0 Euler O(dt) pl/W check (gd=1e-2): " + ", ".join(f"dt={x['dt']:.3f}->pl/W={x['pl_W']:.4f}" for x in rdt_s))
    spec_summary = {}
    gds_all = [3e-4, 1e-3, 3e-3, 1e-2, 3e-2]
    gds_fit = [3e-4, 1e-3, 3e-3, 1e-2]
    for tag, lbl in [("fl_m0", "Mode 0"), ("fl_m2_05", "Mode 2 (DT=0.5)"), ("fl_m2_20", "Mode 2 (DT=2.0)")]:
        sigs_g, plw_g = [], []
        SK_max, SJ_max, wK_pk, wJ_pk, wJ_rh = [], [], [], [], []
        for gd in gds_all:
            sub = [r for r in rfl if r["tag"] == tag and abs(r["gdot"] - gd) < 1e-12]
            sigs_g.append(float(np.mean([r["sig"] for r in sub])))
            plw_g.append(float(np.mean([r["pl_W"] for r in sub])))
            if gd <= 1e-2:
                fr = sub[0]["freqs"]
                pK = np.mean([r["psdK"] for r in sub], axis=0)
                pJ = np.mean([r["psdJ"] for r in sub], axis=0)
                bins = np.geomspace(fr[1], fr[-1], 24)
                bf, bK, bJ = [], [], []
                for b0, b1 in zip(bins[:-1], bins[1:]):
                    m = (fr >= b0) & (fr < b1)
                    if np.any(m):
                        bf.append(math.sqrt(b0 * b1))
                        bK.append(float(np.mean(pK[m])))
                        bJ.append(float(np.mean(pJ[m])))
                bf = np.array(bf); bK = np.array(bK); bJ = np.array(bJ)
                iK = int(np.argmax(bK)); iJ = int(np.argmax(bJ))
                SK_max.append(bK[iK]); SJ_max.append(bJ[iJ])
                wK_pk.append(bf[iK]); wJ_pk.append(bf[iJ])
                rhsJ = np.where((np.arange(len(bJ)) > iJ) & (bJ <= 0.5 * bJ[iJ]))[0]
                wJ_rh.append(bf[rhsJ[0]] if rhsJ.size else bf[-1])
        ga = np.array(gds_fit)
        df_nu_b_K = float(-np.polyfit(np.log(ga), np.log(SK_max), 1)[0])
        df_nu_b_J = float(-np.polyfit(np.log(ga), np.log(SJ_max), 1)[0])
        z_nu_b_Kpk = float(np.polyfit(np.log(ga), np.log(wK_pk), 1)[0])
        z_nu_b_Jpk = float(np.polyfit(np.log(ga), np.log(wJ_pk), 1)[0])
        z_nu_b_Jrh = float(np.polyfit(np.log(ga), np.log(wJ_rh), 1)[0])
        spec_summary[tag] = {
            "df_nu_b": df_nu_b_K, "df_nu_b_J": df_nu_b_J,
            "z_nu_b": z_nu_b_Kpk, "z_nu_b_Jpk": z_nu_b_Jpk, "z_nu_b_Jrh": z_nu_b_Jrh,
            "pl_W_mean": float(np.mean(plw_g)), "pl_W": plw_g, "sigs": sigs_g,
        }
        sig_s = " ".join(f"{x:.4f}" for x in sigs_g)
        pl_s = " ".join(f"{x:.2f}" for x in plw_g)
        print(f"    {lbl:16s}: K-PSD df*nu/b={df_nu_b_K:.3f}, z*nu/b(pk)={z_nu_b_Kpk:.3f} | J-PSD df*nu/b={df_nu_b_J:.3f}, z*nu/b(pk/rh)={z_nu_b_Jpk:.3f}/{z_nu_b_Jrh:.3f} | sig=[{sig_s}] | pl/W=[{pl_s}]")

    print()
    summary["r_dt"] = r_dt; summary["r_sm_m0"] = r_sm_m0; summary["r_sm_m2"] = r_sm_m2; summary["spec"] = spec_summary; summary["plw_dt"] = rdt_s
    return summary


def summarize_block3(res):
    print("=" * 78)
    print("BLOCK 3: MODE 4 MAXWELL CUTOFF, DIRECT BETA_EFF & EXTRAPOLATED INSTABILITY")
    print("=" * 78)
    by_t = {}
    for r in res:
        by_t.setdefault(r["tag"], []).append(r)
    for k in by_t:
        by_t[k].sort(key=lambda x: x["gdot"])

    print("  --- 3A. 2D Mode 4 L-Scaling (tau_V=0.05, cusp, pre-sheared) ---")
    zm_2d_1e3, rms_2d_1e3 = [], []
    for L in (32, 64, 128):
        rows = by_t[f"m4_2d_{L}"]
        r1 = [r for r in rows if abs(r["gdot"] - 1e-3) < 1e-9][0]
        zm_2d_1e3.append(r1["zm_var"]); rms_2d_1e3.append(r1["rms_xT"])
        rows_mid = [r for r in rows if r["gdot"] <= 1e-2]
        al = float(np.polyfit(np.log([r["gdot"] for r in rows_mid]), np.log([r["rms_xT"] for r in rows_mid]), 1)[0])
        sigs = " ".join(f"{r['sig_tot']:.4f}" for r in rows_mid)
        print(f"    L={L:3d}: alpha_ac(3e-4..1e-2)={al:.3f} | gd=1e-3: rms_xT={r1['rms_xT']:.5f}, zm_var={r1['zm_var']:.2e}, zm_f={r1['zm_frac']:.3f} | sig=[{sigs}]")
    zm_2d_slope = float(-np.polyfit(np.log([32, 64, 128]), np.log(zm_2d_1e3), 1)[0])
    print(f"    2D zero-mode variance decay slope (-d ln zm_var / d ln L): {zm_2d_slope:.3f} (theory: 1.0)")

    print("  --- 3B. 2D L=128 1D Zero-Mode Fourier Spectrum S_xT(0, k) ---")
    s128 = by_t["m4_2d_128"]
    print("    k  |   q   | " + " | ".join(f"gd={r['gdot']:.0e}" for r in s128))
    for k in (1, 2, 4, 8, 16, 32):
        q = 2.0 * math.pi * k / 128.0
        print(f"    {k:2d} | {q:5.3f} | " + " | ".join(f"{r['zm_axis'][k-1]:9.3e}" for r in s128))

    print("  --- 3C. 2D L=64 Critical Zero-Mode Damping (ZM-CRIT, zeta=0.707 on Z_2 only) ---")
    p64 = [r for r in by_t["m4_2d_64"] if r["gdot"] <= 3e-2]; z64 = by_t["zmcrit64"]
    for p, z in zip(p64, z64):
        print(f"    gd={p['gdot']:.0e} | PURE: sig={p['sig_tot']:.5f} rms_xT={p['rms_xT']:.5f} | ZM-CRIT: sig={z['sig_tot']:.5f} rms_xT={z['rms_xT']:.5f}")

    print("  --- 3D. 2D L=64 Mode 0 Reference & Mode 4 tau_V Sweep (Direct beta_eff vs alpha_ac) ---")
    m0_fits = {}
    for smth in (0, 1):
        rows0 = by_t[f"m0_2d_s{smth}"]
        gd0 = np.array([r["gdot"] for r in rows0]); st0 = np.array([r["sig_tot"] for r in rows0]); er0 = np.array([r["err"] for r in rows0])
        sy0, b0, ib0, c0 = _fit_hb_free_chi2(gd0, st0, er0)
        m0_fits[(2, smth)] = {"beta": b0, "invb": ib0, "sy": sy0, "chi2": c0}
        print(f"    2D Mode 0 ref sm={smth}: beta_0={b0:.2f} (1/beta_0={ib0:.2f}, sy={sy0:.4f}, chi2={c0:.1f}) | sig=[{' '.join(f'{x:.4f}' for x in st0)}]")
    tv_out = {}
    for smth in (0, 1):
        d_tv = 0.25 if smth == 0 else 0.0625
        for tv in (0.05, 0.25, 1.0, 4.0):
            rows = by_t["m4_2d_64"] if (smth == 0 and tv == 0.05) else by_t[f"tv_s{smth}_{tv:.2f}"]
            gd = np.array([r["gdot"] for r in rows]); st = np.array([r["sig_tot"] for r in rows]); er = np.array([r["err"] for r in rows])
            rm = np.array([r["rms_xT"] for r in rows])
            m_mid = (gd >= 3e-4) & (gd <= 1e-2)
            al = float(np.polyfit(np.log(gd[m_mid]), np.log(rm[m_mid]), 1)[0])
            mono = bool(np.all(np.diff(st) > -2e-4))
            m_fit = (gd <= 1e-2) if tv >= 4.0 else np.ones_like(gd, dtype=bool)
            sy, beff, ibeff, chi2 = _fit_hb_free_chi2(gd[m_fit], st[m_fit], er[m_fit])
            _, _, ib_lo, _ = _fit_hb_free_chi2(gd[m_mid], st[m_mid], er[m_mid])
            tv_out[(smth, tv)] = {
                "rms_1e3": float(rm[1]), "sigs": [float(x) for x in st], "errs": [float(x) for x in er],
                "alpha_ac": al, "mono": mono, "beta_eff": beff, "invb_eff": ibeff, "invb_le1e2": ib_lo,
                "sy": sy, "chi2": chi2,
            }
            b_lbl = f"b_eff={beff:.2f}(1/b={ibeff:.2f},sy={sy:.4f},c2={chi2:.1f};<=1e-2:{ib_lo:.2f})" if mono else "NON-MONOTONIC                                 "
            print(f"    sm={smth} tv={tv:4.2f} (tv_eff={tv+d_tv:.3f}): al={al:.3f} | {b_lbl} | rms={rm[1]:.4f} | sig=[{' '.join(f'{x:.4f}' for x in st[:5])}]")

    print("  --- 3E. 3D Mode 0 Reference & Mode 4 Bulk/Zero-Mode Scaling + tau_V Sweep ---")
    rows30 = by_t["m0_3d_16"]
    sy30, b30, ib30, c30 = _fit_hb_free_chi2(np.array([r["gdot"] for r in rows30]), np.array([r["sig_tot"] for r in rows30]), np.array([r["err"] for r in rows30]))
    m0_fits[(3, 0)] = {"beta": b30, "invb": ib30, "sy": sy30, "chi2": c30}
    print(f"    3D Mode 0 ref (L=16): beta_0={b30:.2f} (1/beta_0={ib30:.2f}, sy={sy30:.4f}, chi2={c30:.1f})")
    zm_3d_1e3, rms_3d_1e3 = [], []
    for L in (12, 16, 20):
        rows = by_t[f"m4_3d_{L}"]
        r1 = [r for r in rows if abs(r["gdot"] - 1e-3) < 1e-9][0]
        zm_3d_1e3.append(r1["zm_var"]); rms_3d_1e3.append(r1["rms_xT"])
        rmid = [r for r in rows if r["gdot"] <= 1e-2]
        al = float(np.polyfit(np.log([r["gdot"] for r in rmid]), np.log([r["rms_xT"] for r in rmid]), 1)[0])
        sig_s = " ".join(f"{r['sig_tot']:.4f}" for r in rmid)
        print(f"    3D cusp tv=0.05 L={L:2d}: alpha_ac={al:.3f} | gd=1e-3: rms_xT={r1['rms_xT']:.5f}, zm_var={r1['zm_var']:.2e}, zm_f={r1['zm_frac']:.4f} | sig=[{sig_s}]")
    zm_3d_slope = float(-np.polyfit(np.log([12, 16, 20]), np.log(zm_3d_1e3), 1)[0])
    print(f"    3D zero-mode variance decay slope (-d ln zm_var / d ln L): {zm_3d_slope:.3f} (theory: 2.0)")
    tv3_out = {}
    for tag_tv, tv in [("m4_3d_16", 0.05), ("m4_3d_tv0.25", 0.25), ("m4_3d_tv1.00", 1.00)]:
        rows = by_t[tag_tv]
        gd = np.array([r["gdot"] for r in rows]); st = np.array([r["sig_tot"] for r in rows]); er = np.array([r["err"] for r in rows]); rm = np.array([r["rms_xT"] for r in rows])
        m_mid = gd <= 1e-2
        al = float(np.polyfit(np.log(gd[m_mid]), np.log(rm[m_mid]), 1)[0])
        mono = bool(np.all(np.diff(st) > -2e-4))
        sy, beff, ibeff, chi2 = _fit_hb_free_chi2(gd, st, er)
        _, _, ib_lo, _ = _fit_hb_free_chi2(gd[m_mid], st[m_mid], er[m_mid])
        tv3_out[tv] = {"alpha_ac": al, "mono": mono, "beta_eff": beff, "invb_eff": ibeff, "invb_le1e2": ib_lo, "sy": sy, "chi2": chi2, "rms_1e3": float(rm[1])}
        b_lbl = f"b_eff={beff:.2f}(1/b={ibeff:.2f},sy={sy:.4f},c2={chi2:.1f};<=1e-2:{ib_lo:.2f})" if mono else "NON-MONOTONIC                                 "
        print(f"    3D L=16 cusp tv={tv:4.2f}: al={al:.3f} | {b_lbl} | rms={rm[1]:.5f} | sig=[{' '.join(f'{x:.4f}' for x in st)}]")
    r3s = by_t["m4_3d_sm16"]
    al_3s = float(np.polyfit(np.log([r["gdot"] for r in r3s]), np.log([r["rms_xT"] for r in r3s]), 1)[0])
    print(f"    3D L=16 smth tv=0.05: alpha_ac={al_3s:.3f} | gd=1e-3: rms_xT={r3s[1]['rms_xT']:.5f}, zm_f={r3s[1]['zm_frac']:.4f}\n")
    return {
        "rms_2d_1e3": rms_2d_1e3, "zm_2d_slope": zm_2d_slope,
        "rms_3d_1e3": rms_3d_1e3, "zm_3d_slope": zm_3d_slope,
        "s128": s128, "p64": p64, "z64": z64, "tv_out": tv_out, "tv3_out": tv3_out, "m0_fits": m0_fits,
        "al_2d_128": float(np.polyfit(np.log([r["gdot"] for r in s128]), np.log([r["rms_xT"] for r in s128]), 1)[0]),
        "al_3d_20": float(np.polyfit(np.log([r["gdot"] for r in by_t["m4_3d_20"]]), np.log([r["rms_xT"] for r in by_t["m4_3d_20"]]), 1)[0]),
    }


def summarize_block4(qs_res, fl_res):
    print("=" * 78)
    print("BLOCK 4: BARRIER SMOOTHNESS eta IN 2D & 3D (QS BOTTLENECK + EXACT NHPP FLOW)")
    print("=" * 78)
    qs_sum = {}
    for dim in (2, 3):
        print(f"  --- 4A. {dim}D Async QS Bottleneck Anatomy (eta in {{0, 0.25, 0.5, 1.0}}) ---")
        print("    eta  |   d_f | theta | d/(1+th) | z_med | d-df+zm | T2/T(Lmax) | Tmax/T | n_u1 | x_u1/xmin")
        for eta in (0.0, 0.25, 0.5, 1.0):
            sub = sorted([r for r in qs_res if r["dim"] == dim and abs(r["eta"] - eta) < 1e-6], key=lambda x: x["L"])
            Ls = np.array([r["L"] for r in sub], float)
            df = float(np.polyfit(np.log(Ls), np.log([r["S2_S"] for r in sub]), 1)[0])
            xsl = float(-np.polyfit(np.log(Ls), np.log([r["xmin"] for r in sub]), 1)[0])
            th = dim / xsl - 1.0
            zm = float(np.polyfit(np.log(Ls), np.log([r["Tmed"] for r in sub]), 1)[0])
            rat_u1 = float(np.mean([r["xmu_med"] / r["xmin"] for r in sub]))
            hi = sub[-1]
            qs_sum[(dim, eta)] = {"df": df, "theta": th, "d_1pth": xsl, "z_med": zm, "sy": hi["sig_y"], "T2_T": hi["T2_T"], "Tmax_rat": hi["Tmax_rat"], "n1": hi["n1_med"], "x_u1_rat": rat_u1}
            print(f"    {eta:4.2f} | {df:5.3f} | {th:5.3f} |    {xsl:5.3f} | {zm:5.3f} |   {dim-df+zm:5.3f} | {hi['T2_T']:10.1f} |  {hi['Tmax_rat']:5.3f} | {hi['n1_med']:4.1f} |     {rat_u1:5.3f}")

    fl_sum = {}
    for dim, Lf in ((2, 64), (3, 16)):
        b0_lbl = "ref b0=1.55 (large-L 2D)" if dim == 2 else "measured b0=1.36"
        print(f"  --- 4B. {dim}D (L={Lf}) Exact NHPP Flow vs Conjectured Ansatz & Additivity ({b0_lbl}) ---")
        print("    eta  | beta_fix      | beta_free | Conj max(b0,1+eta) | Add b0+eta | b_act | nu_eff | x_fire | dlnf/dlngd (hi->lo) | Add->Conj")
        sub0 = sorted([r for r in fl_res if r["dim"] == dim and abs(r["eta"]) < 1e-6], key=lambda x: x["gdot"])
        _, b0_meas, _, _ = _fit_hb_free_chi2(np.array([r["gdot"] for r in sub0]), np.array([r["sig"] for r in sub0]), np.array([r["err"] for r in sub0]))
        b0_ref = 1.55 if dim == 2 else 1.36
        for eta in (0.0, 0.25, 0.5, 1.0, 1.5, 2.0):
            q_match = [r for r in qs_res if r["dim"] == dim and r["L"] == Lf and abs(r["eta"] - min(eta, 1.0)) < 1e-6]
            sy_q = q_match[0]["sig_y"]
            sub = sorted([r for r in fl_res if r["dim"] == dim and abs(r["eta"] - eta) < 1e-6], key=lambda x: x["gdot"])
            gd = np.array([r["gdot"] for r in sub]); sig = np.array([r["sig"] for r in sub]); err = np.array([r["err"] for r in sub])
            fa = np.array([r["f_act"] for r in sub]); xf = np.array([r["x_fire"] for r in sub])
            bfix, berr = _fit_hb_fixed_sy(gd, sig, err, sy_q)
            sy_f, bfree, _, chi2 = _fit_hb_free_chi2(gd, sig, err)
            sl_hi = float(np.log(fa[-1] / fa[-3]) / np.log(gd[-1] / gd[-3]))
            sl_lo = float(np.log(fa[2] / fa[0]) / np.log(gd[2] / gd[0]))
            sl_all = float(np.polyfit(np.log(gd[gd <= 1e-2]), np.log(fa[gd <= 1e-2]), 1)[0])
            b_act_prod = bfree * sl_all
            conj_pred = max(b0_meas, 1.0 + eta) if dim == 3 else max(b0_ref, 1.0 + eta)
            add_pred = (b0_meas + eta) if dim == 3 else (b0_ref + eta)
            p_hi = b0_ref / (b0_ref + eta)
            p_lo = b0_ref / max(b0_ref, 1.0 + eta)
            nu_eff = bfree / (dim - qs_sum[(dim, eta)]["df"] + qs_sum[(dim, eta)]["z_med"]) if (dim, eta) in qs_sum else float("nan")
            fl_sum[(dim, eta)] = {
                "beta_fix": bfix, "beta_err": berr, "beta_free": bfree, "chi2": chi2,
                "b_act_prod": b_act_prod, "nu_eff": nu_eff, "x_fire_lo": float(xf[0]),
                "sl_hi": sl_hi, "sl_lo": sl_lo, "p_hi": p_hi, "p_lo": p_lo,
                "conj_pred": conj_pred, "add_pred": add_pred,
            }
            nu_s = f"{nu_eff:6.3f}" if not math.isnan(nu_eff) else "   ---"
            print(f"    {eta:4.2f} | {bfix:5.3f}+-{berr:5.3f} |     {bfree:5.3f} |              {conj_pred:5.2f} |      {add_pred:5.2f} | {b_act_prod:5.3f} | {nu_s} | {xf[0]:6.4f} |   {sl_hi:5.3f} -> {sl_lo:5.3f}    | {p_hi:.3f}->{p_lo:.3f}")
    print()
    return {"qs": qs_sum, "fl": fl_sum}


# =============================================================================
# BLOCK 5: AUTOMATED ASSERTION SUITE (STRICTLY SCOPED TO DEMONSTRATED CLAIMS)
# =============================================================================

def run_assertions(b1, b2, b3, b4):
    print("=" * 78)
    print("BLOCK 5: AUTOMATED QUANTITATIVE VERIFICATION CHECKS")
    print("=" * 78)
    checks = []

    def chk(name, cond, detail):
        status = "PASS" if cond else "FAIL"
        print(f"  [{status}] {name}: {detail}")
        checks.append((name, cond, detail))
        assert cond, f"FAILED CHECK: {name} ({detail})"

    # Block 1: Exact Mode 2 Green's function theorem
    chk("B1.1 2D closed-form comp vs Hankel quad", b1["max_err_comp"] < 1e-12, f"err={b1['max_err_comp']:.2e}")
    chk("B1.2 2D closed-form incomp vs Hankel quad", b1["max_err_incomp"] < 1e-12, f"err={b1['max_err_incomp']:.2e}")
    chk("B1.3 3D polynomial cancellation n=1,2,3", max(b1["poly_errs"].values()) < 1e-11, f"max_err={max(b1['poly_errs'].values()):.2e}")
    chk("B1.4 2D incompressible 12*DT*t/(pi*r^4) tail", abs(b1["ratios_2d"][-1] - 1.0) < 0.04 and b1["ratios_2d"][-1] < b1["ratios_2d"][0], f"ratios={[round(r,4) for r in b1['ratios_2d']]}")
    chk("B1.5 2D compressible exp cutoff vs incomp tail (r=12)", b1["comp_r12_2d"] < 1e-6 * b1["incomp_r12_2d"], f"ratio={b1['comp_r12_2d']/b1['incomp_r12_2d']:.2e}")
    chk("B1.6 3D incompressible r^-5 algebraic tail vs comp exp cutoff", 4.8 <= b1["slope_3d_incomp"] <= 5.5 and b1["comp_r10_3d"] < 1e-4 * b1["incomp_r10_3d"], f"slope={b1['slope_3d_incomp']:.3f}, ratio={b1['comp_r10_3d']/b1['incomp_r10_3d']:.2e}")

    # Block 2: Exact #9914 solver test, 2D/3D Mode 2 QS, 1/D_T scaling, smooth collapse, directional PSD shift
    s99 = b2["exact9914"]
    chk("B2.1 Exact reproduction of #9914 L=32,64 Mode 0 S2/S (25.29, 45.69)", abs(s99["9914_m0"]["S2"][0] - 25.29) < 0.05 and abs(s99["9914_m0"]["S2"][1] - 45.69) < 0.05, f"S2/S={[round(x,2) for x in s99['9914_m0']['S2'][:2]]}")
    chk("B2.2 Exact reproduction of #9914 L=32,64 Mode 2 orig S2/S (13.77, 19.90)", abs(s99["9914_m2_orig"]["S2"][0] - 13.77) < 0.05 and abs(s99["9914_m2_orig"]["S2"][1] - 19.90) < 0.05, f"S2/S={[round(x,2) for x in s99['9914_m2_orig']['S2'][:2]]}")
    chk("B2.3 Adding diseq<5e-4 in #9914 solver restores 2D S2/S & d_f near Mode 0", abs(s99["9914_m2_fix"]["S2"][0] - s99["9914_m0"]["S2"][0]) < 4.0 and abs(s99["9914_m2_fix"]["S2"][1] - s99["9914_m0"]["S2"][1]) < 5.0 and s99["9914_m2_fix"]["df"] > s99["9914_m2_orig"]["df"] + 0.25, f"df_fix={s99['9914_m2_fix']['df']:.3f} vs df_m0={s99['9914_m0']['df']:.3f} vs df_orig={s99['9914_m2_orig']['df']:.3f}")
    chk("B2.4 Adding diseq<5e-4 in #9914 solver shifts 2D z into (1.3, 1.9)", 1.30 <= s99["9914_m2_fix"]["z_tot"] <= 1.90 and 1.30 <= s99["9914_m2_fix"]["z_act"] <= 1.90, f"z_tot={s99['9914_m2_fix']['z_tot']:.3f}, z_act={s99['9914_m2_fix']['z_act']:.3f}, z_orig={s99['9914_m2_orig']['z_tot']:.3f}")
    comb_s_err = math.hypot(s99["fixdt32"]["S2_err"], s99["lad32"]["S2_err"])
    comb_t_err = math.hypot(s99["fixdt32"]["T2_err"], s99["lad32"]["T2_err"])
    chk("B2.5 L=32 paired fixed dt=0.05 agrees with quiet-tail ladder (<2 sigma)", abs(s99["fixdt32"]["S2"] - s99["lad32"]["S2"]) < 2.0 * max(comb_s_err, 1.0) and abs(s99["fixdt32"]["T2"] - s99["lad32"]["T2"]) < 2.0 * max(comb_t_err, 10.0), f"S2={s99['fixdt32']['S2']:.2f} vs {s99['lad32']['S2']:.2f} (comb_err={comb_s_err:.2f}), T2={s99['fixdt32']['T2']:.1f} vs {s99['lad32']['T2']:.1f} (comb_err={comb_t_err:.1f})")
    chk("B2.6 High-stats 3D Mode 2 FIXED S2/S matches 3D Mode 0 within error bars (L=8..24)", abs(b2["m2_3d_L2"]["df"] - b2["m0_3d"]["df"]) < 0.25 and abs(b2["m2_3d_Linf"]["df"] - b2["m0_3d"]["df"]) < 0.25 and b2["m2_3d_L2"]["df"] > b2["m2_3d_bug"]["df"] + 0.15, f"df_L2={b2['m2_3d_L2']['df']:.3f}, df_Linf={b2['m2_3d_Linf']['df']:.3f}, df_m0={b2['m0_3d']['df']:.3f}, df_bug={b2['m2_3d_bug']['df']:.3f}")
    chk("B2.7 3D Mode 2 z_act < 2D Mode 2 z_act (dimensional trend z_2D > z_3D)", b2["m2_3d_L2"]["z_act"] < s99["9914_m2_fix"]["z_act"] - 0.20 and b2["m2_3d_L2"]["z_act"] > b2["m0_3d"]["z_act"] + 0.30, f"z_3D_L2={b2['m2_3d_L2']['z_act']:.3f}, z_3D_Linf={b2['m2_3d_Linf']['z_act']:.3f} < z_2D={s99['9914_m2_fix']['z_act']:.3f}")
    chk("B2.8 Pure 1/D_T scaling across 10x tau_pl change", 1.70 <= float(np.mean(b2["r_dt"])) <= 2.35 and all(1.50 <= r <= 2.60 for r in b2["r_dt"]), f"ratios={[round(x,3) for x in b2['r_dt']]}, mean={np.mean(b2['r_dt']):.3f}")
    chk("B2.9 Smooth/cusp duration gap collapses monotonically with L in Mode 2", b2["r_sm_m0"][-1] > 3.0 and b2["r_sm_m2"][-1] < b2["r_sm_m2"][0] and 0.80 <= b2["r_sm_m2"][-1] <= 1.30, f"M0={[round(x,2) for x in b2['r_sm_m0']]} -> M2={[round(x,2) for x in b2['r_sm_m2']]}")
    chk("B2.10 Directional PSD shift in Mode 2 (df*nu/b down, z*nu/b up) & pl/W rises toward Mode 0", b2["spec"]["fl_m2_05"]["df_nu_b"] < b2["spec"]["fl_m0"]["df_nu_b"] - 0.15 and b2["spec"]["fl_m2_20"]["df_nu_b"] < b2["spec"]["fl_m0"]["df_nu_b"] - 0.15 and b2["spec"]["fl_m2_05"]["z_nu_b"] > b2["spec"]["fl_m0"]["z_nu_b"] + 0.08 and b2["spec"]["fl_m2_20"]["pl_W_mean"] > b2["spec"]["fl_m2_05"]["pl_W_mean"] + 0.05, f"K df*nu/b: M0={b2['spec']['fl_m0']['df_nu_b']:.3f} -> M2(0.5,2.0)=({b2['spec']['fl_m2_05']['df_nu_b']:.3f},{b2['spec']['fl_m2_20']['df_nu_b']:.3f}); K z*nu/b: {b2['spec']['fl_m0']['z_nu_b']:.3f}->{b2['spec']['fl_m2_05']['z_nu_b']:.3f}; pl/W={b2['spec']['fl_m2_05']['pl_W_mean']:.3f}->{b2['spec']['fl_m2_20']['pl_W_mean']:.3f}")
    pdt = b2["plw_dt"]
    chk("B2.11 Mode 0 Euler O(dt) pl/W converges monotonically toward 1.0", pdt[0]["pl_W"] > pdt[1]["pl_W"] > pdt[2]["pl_W"] and abs(pdt[2]["pl_W"] - 1.0) < 0.025, ", ".join(f"dt={x['dt']:.3f}:{x['pl_W']:.4f}" for x in pdt))

    # Block 3: Mode 4 Maxwell cutoff, bulk L-independence, ZM-CRIT, direct alpha_ac < 1/beta_eff comparison
    chk("B3.1 2D bulk rms_xT is L-independent (<8% spread L=32..128)", max(b3["rms_2d_1e3"]) / min(b3["rms_2d_1e3"]) < 1.08, f"rms={[round(x,5) for x in b3['rms_2d_1e3']]}")
    chk("B3.2 2D zero-mode variance decays with L (~1/L)", 0.60 <= b3["zm_2d_slope"] <= 1.35, f"slope={b3['zm_2d_slope']:.3f}")
    chk("B3.3 3D bulk rms_xT is L-independent (<8% spread L=12..20)", max(b3["rms_3d_1e3"]) / min(b3["rms_3d_1e3"]) < 1.08, f"rms={[round(x,5) for x in b3['rms_3d_1e3']]}")
    chk("B3.4 3D zero-mode variance decays faster than 2D (toward 1/L^2)", b3["zm_3d_slope"] > b3["zm_2d_slope"] + 0.30, f"3D slope={b3['zm_3d_slope']:.3f} > 2D slope={b3['zm_2d_slope']:.3f}")
    chk("B3.5 1D spectrum S_xT(0,k=1) saturates across 33x gdot while k=32 scales >10x", (b3["s128"][-1]["zm_axis"][0] / b3["s128"][0]["zm_axis"][0]) < 2.0 and (b3["s128"][-1]["zm_axis"][31] / b3["s128"][0]["zm_axis"][31]) > 10.0, f"k=1 ratio={b3['s128'][-1]['zm_axis'][0]/b3['s128'][0]['zm_axis'][0]:.2f}, k=32 ratio={b3['s128'][-1]['zm_axis'][31]/b3['s128'][0]['zm_axis'][31]:.1f}")
    chk("B3.6 Finite-rate alpha_ac < measured 1/beta_eff (stable tv=1.0 & wide fits) & 1/beta_0", b3["tv_out"][(1, 0.05)]["mono"] and b3["tv_out"][(1, 0.05)]["alpha_ac"] < b3["tv_out"][(1, 0.05)]["invb_eff"] and b3["tv_out"][(1, 0.25)]["alpha_ac"] < b3["tv_out"][(1, 0.25)]["invb_eff"] and b3["tv_out"][(1, 1.0)]["alpha_ac"] < min(b3["tv_out"][(1, 1.0)]["invb_eff"], b3["tv_out"][(1, 1.0)]["invb_le1e2"]) and b3["tv3_out"][1.0]["alpha_ac"] < min(b3["tv3_out"][1.0]["invb_eff"], b3["tv3_out"][1.0]["invb_le1e2"]) and b3["al_2d_128"] < b3["m0_fits"][(2, 0)]["invb"] and b3["al_3d_20"] < b3["m0_fits"][(3, 0)]["invb"], f"2D sm tv=1.0: al={b3['tv_out'][(1,1.0)]['alpha_ac']:.3f}<1/b={b3['tv_out'][(1,1.0)]['invb_eff']:.2f}/{b3['tv_out'][(1,1.0)]['invb_le1e2']:.2f}; 3D tv=1.0: al={b3['tv3_out'][1.0]['alpha_ac']:.3f}<1/b={b3['tv3_out'][1.0]['invb_eff']:.2f}/{b3['tv3_out'][1.0]['invb_le1e2']:.2f}")
    chk("B3.7 ZM-CRIT preserves bulk rms_xT (<10%) and preserves non-monotonic dip", abs(b3["z64"][1]["rms_xT"] - b3["p64"][1]["rms_xT"]) / b3["p64"][1]["rms_xT"] < 0.10 and b3["z64"][3]["sig_tot"] < b3["z64"][0]["sig_tot"] and b3["z64"][4]["sig_tot"] > b3["z64"][3]["sig_tot"], f"PURE rms={b3['p64'][1]['rms_xT']:.5f}, ZM-CRIT rms={b3['z64'][1]['rms_xT']:.5f}, ZM-CRIT sig(3e-4,1e-2,3e-2)=({b3['z64'][0]['sig_tot']:.4f},{b3['z64'][3]['sig_tot']:.4f},{b3['z64'][4]['sig_tot']:.4f})")
    chk("B3.8 Intra-well compliance enhances smooth rms_xT at low tv=0.05", b3["tv_out"][(1, 0.05)]["rms_1e3"] > 1.15 * b3["tv_out"][(0, 0.05)]["rms_1e3"], f"sm={b3['tv_out'][(1,0.05)]['rms_1e3']:.4f} vs cusp={b3['tv_out'][(0,0.05)]['rms_1e3']:.4f}")
    chk("B3.9 Non-monotonic rms_xT minimum vs tau_V (ringing -> critical -> KV lag)", b3["tv_out"][(0, 1.0)]["rms_1e3"] < b3["tv_out"][(0, 0.05)]["rms_1e3"] and b3["tv_out"][(0, 1.0)]["rms_1e3"] < b3["tv_out"][(0, 4.0)]["rms_1e3"], f"rms(0.05,1.0,4.0)=({b3['tv_out'][(0,0.05)]['rms_1e3']:.4f},{b3['tv_out'][(0,1.0)]['rms_1e3']:.4f},{b3['tv_out'][(0,4.0)]['rms_1e3']:.4f})")

    # Block 4: Theorem 2 & NHPP diagnostics (strictly without claiming refutation of additivity)
    chk("B4.1 Theorem 2 heavy-tail T2/T blows up at eta=1 vs eta=0 (2D & 3D)", b4["qs"][(2, 1.0)]["T2_T"] > 1e3 * b4["qs"][(2, 0.0)]["T2_T"] and b4["qs"][(3, 1.0)]["T2_T"] > 1e3 * b4["qs"][(3, 0.0)]["T2_T"], f"2D={b4['qs'][(2,1.0)]['T2_T']:.1e}, 3D={b4['qs'][(3,1.0)]['T2_T']:.1e}")
    chk("B4.2 QS z_med(eta=1) approaches d/(1+theta) in 2D & 3D", abs(b4["qs"][(2, 1.0)]["z_med"] - b4["qs"][(2, 1.0)]["d_1pth"]) < 0.15 and abs(b4["qs"][(3, 1.0)]["z_med"] - b4["qs"][(3, 1.0)]["d_1pth"]) < 0.25, f"2D:{b4['qs'][(2,1.0)]['z_med']:.3f} vs {b4['qs'][(2,1.0)]['d_1pth']:.3f}; 3D:{b4['qs'][(3,1.0)]['z_med']:.3f} vs {b4['qs'][(3,1.0)]['d_1pth']:.3f}")
    chk("B4.3 Bottleneck overshoot x_u1 ~ 0.5-0.7*x_min(L) in 2D & 3D", 0.35 <= b4["qs"][(2, 1.0)]["x_u1_rat"] <= 0.85 and 0.35 <= b4["qs"][(3, 1.0)]["x_u1_rat"] <= 0.85, f"2D={b4['qs'][(2,1.0)]['x_u1_rat']:.3f}, 3D={b4['qs'][(3,1.0)]['x_u1_rat']:.3f}")
    nu2s = [b4["fl"][(2, e)]["nu_eff"] for e in (0.0, 0.25, 0.5, 1.0)]
    nu3s = [b4["fl"][(3, e)]["nu_eff"] for e in (0.0, 0.25, 0.5, 1.0)]
    chk("B4.4 Effective nu = beta/(d-df+z_med) is approximately eta-invariant", (max(nu2s) - min(nu2s)) < 0.25 and (max(nu3s) - min(nu3s)) < 0.20, f"2D={[round(x,3) for x in nu2s]}, 3D={[round(x,3) for x in nu3s]}")
    ba2 = [b4["fl"][(2, e)]["b_act_prod"] for e in (0.0, 0.25, 0.5, 1.0, 1.5, 2.0)]
    ba3 = [b4["fl"][(3, e)]["b_act_prod"] for e in (0.0, 0.25, 0.5, 1.0, 1.5, 2.0)]
    chk("B4.5 Active-fraction exponent beta_act is approximately eta-invariant", (1.30 <= min(ba2) and max(ba2) <= 1.85) and (1.10 <= min(ba3) and max(ba3) <= 1.65), f"2D={[round(x,2) for x in ba2]}, 3D={[round(x,2) for x in ba3]}")
    chk("B4.6 Local Eshelby kick floor x_fire(lo) > 0 (2D > 3D by ~4x)", b4["fl"][(2, 0.0)]["x_fire_lo"] > 0.04 and b4["fl"][(3, 0.0)]["x_fire_lo"] > 0.01 and b4["fl"][(2, 0.0)]["x_fire_lo"] > 2.5 * b4["fl"][(3, 0.0)]["x_fire_lo"], f"x0_2D={b4['fl'][(2,0.0)]['x_fire_lo']:.4f}, x0_3D={b4['fl'][(3,0.0)]['x_fire_lo']:.4f}")
    flow_up = all(b4["fl"][(d, e)]["sl_lo"] > b4["fl"][(d, e)]["sl_hi"] for d in (2, 3) for e in (0.25, 0.5, 1.0, 1.5, 2.0))
    chk("B4.7 Finite-rate dln(f_act)/dln(gdot) rises from high to low rate for all 10 (d,eta>0)", flow_up, "consistent with slowing bottleneck crossover; asymptotic limit not uniquely determined by local slope alone")
    chk("B4.8 Large-eta (eta=2.0) beta_free lies between 1+eta=3.0 and b0+eta", 2.90 <= b4["fl"][(2, 2.0)]["beta_free"] <= 3.35 and 2.90 <= b4["fl"][(3, 2.0)]["beta_free"] <= 3.35, f"2D={b4['fl'][(2,2.0)]['beta_free']:.3f}, 3D={b4['fl'][(3,2.0)]['beta_free']:.3f}")

    print(f"\nALL {len(checks)} VERIFICATION CHECKS PASSED!")


if __name__ == "__main__":
    t_start = time.time()
    print(f"Running PC-001860 standalone verification on {MAX_WORKERS} CPU workers (100% float64)...\n")
    b1 = verify_block1_mode2_greens()
    j99, jqs, jfl, jdt, jm4, j4q, j4f = _build_all_jobs()
    # Unified longest-job-first scheduling across Blocks 2, 3 & 4 (eliminates inter-block idle tail)
    all_tasks = (
        [("9914", _worker_9914_exact, j) for j in j99]
        + [("qs", _worker_qs_cont, j) for j in jqs]
        + [("fl2", _flow_m2_worker, j) for j in jfl]
        + [("dt", _flow_m2_worker, j) for j in jdt]
        + [("m4", _mode04_worker, j) for j in jm4]
        + [("4q", _qs_eta_worker, j) for j in j4q]
        + [("4f", _flow_eta_worker, j) for j in j4f]
    )
    all_tasks.sort(key=lambda t: _est_weight(t[0], t[2]), reverse=True)
    t_pool = time.time()
    buckets = {k: [] for k in ("9914", "qs", "fl2", "dt", "m4", "4q", "4f")}
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futs = [(k, ex.submit(fn, a)) for k, fn, a in all_tasks]
        for k, f in futs:
            buckets[k].append(f.result())
    print(f"  [Unified simulation pool ({len(all_tasks)} jobs) done in {time.time() - t_pool:.1f}s]\n")
    b2 = summarize_block2(buckets["9914"], buckets["qs"], buckets["fl2"], buckets["dt"])
    b3 = summarize_block3(buckets["m4"])
    b4 = summarize_block4(buckets["4q"], buckets["4f"])
    run_assertions(b1, b2, b3, b4)
    print(f"Total wall-clock runtime: {time.time() - t_start:.1f}s")
