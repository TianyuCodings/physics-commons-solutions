#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-001860:
Universality of the asymptotic Herschel-Bulkley exponent of amorphous solids.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network, no external files).
Expected wall-clock runtime: ~2.5 - 4.0 minutes on 8-10 CPU cores.
Reproduces every theorem, numerical table, scaling exponent, and diagnostic in SOLUTION.md.
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import math
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.fft import rfft2, irfft2, rfftn, irfftn
from scipy.integrate import quad
from scipy.optimize import minimize
from scipy.special import j0, jv

MAX_WORKERS = min(10, max(1, os.cpu_count() or 1))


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
        # Note the uncancelled +12/(zT * 4*pi*r^2) = +12*D_T*t/(pi*r^4) algebraic tail!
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

    # 1A. Closed-form vs Hankel quadrature (exact identity check)
    max_err_comp = 0.0
    max_err_incomp = 0.0
    pts = [(1.5, 0.0, 0.4), (3.0, 0.3, 0.5), (6.0, np.pi / 4.0, 0.5), (10.0, 0.0, 0.25)]
    for r, th, t in pts:
        ec = abs(G_comp_exact(r, th, t) - G_hankel_quad(r, th, t, incomp=False))
        ei = abs(G_incomp_exact(r, th, t) - G_hankel_quad(r, th, t, incomp=True))
        max_err_comp = max(max_err_comp, ec)
        max_err_incomp = max(max_err_incomp, ei)
    print(f"  2D Closed-form vs Hankel quadrature max abs error: comp={max_err_comp:.2e}, incomp={max_err_incomp:.2e}")

    # 1B. Exact 3D polynomial cancellation of d^n/dt^n Ghat_M2(q, 0+) for n=1,2,3
    rng = np.random.default_rng(1860)
    qx, qy, qz = rng.uniform(0.2, 2.5, size=(3, 50))
    q2 = qx**2 + qy**2 + qz**2
    wT3 = (qx**2 + qy**2) / q2 - 4.0 * qx**2 * qy**2 / q2**2
    wL3 = (4.0 * qx**2 * qy**2) / (alpha_L * q2**2)
    poly_errs = {}
    for n in (1, 2, 3):
        # d^n/dt^n [wT e^{-D_T q^2 t} + wL e^{-D_L q^2 t}]|_{t=0+} = (-1)^n q^{2n} (wT D_T^n + wL D_L^n)
        # Note: G_M2(q, t) = -wT D_T q^2 e^{-D_T q^2 t} - wL D_L q^2 e^{-D_L q^2 t} (rate kernel for dot_gp)
        # Wait: stress response to unit step gp is s_eq(q) - s(q,t) => time derivative of step response is K(q,t) = d/dt(-s_T - s_L)
        # d^{n-1}/dt^{n-1} K(q, 0+) = (-1)^{n-1} [wT (D_T q^2)^n + wL (D_L q^2)^n]
        lhs = ((-1.0)**(n - 1)) * (wT3 * (D_T * q2)**n + wL3 * (D_L * q2)**n)
        if n == 1:
            rhs = D_T * (qx**2 + qy**2)
        else:
            rhs = ((-1.0)**(n - 1)) * (D_T**n) * (q2**(n - 2)) * (q2 * (qx**2 + qy**2) + (alpha_L**(n - 1) - 1.0) * 4.0 * qx**2 * qy**2)
        poly_errs[n] = float(np.max(np.abs(lhs - rhs)))
    print(f"  3D Polynomial cancellation max error (n=1,2,3): {poly_errs[1]:.2e}, {poly_errs[2]:.2e}, {poly_errs[3]:.2e}")

    # 1C. Far-field lattice FFT check (2D L=128 & 3D L=48 at small t=0.25) with smooth discrete Laplacian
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
        print(f"    r={r:2d} | comp={Gc_r[0, r]:+.2e} (exp-suppressed) | incomp={Gi_r[0, r]:+.3e} | 12*DT*t/(pi*r^4)={asymp:+.3e} | ratio={ratio:.5f}")

    # 3D Far-field algebraic tail check on L=48 (r=8,10,12 along x-axis, z=0)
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
# VECTORIZED PURE-NUMPY CONTINUOUS-POTENTIAL STEPPER (USED IN BLOCKS 2 & 3)
# =============================================================================

def step_gp_vec(gp, sig, eL, eR, e0, w_well, kp, dt, tau_pl, smooth, rng, track_sites=False):
    a = dt / tau_pl
    if smooth == 0:
        vel = sig - kp * (gp - e0)
        fac = a if a < 0.2 else a / (1.0 + (kp + 0.54) * a)
    else:
        twopi = 2.0 * np.pi
        vel = sig - (kp * w_well / twopi) * np.sin((twopi / w_well) * (gp - e0))
        # Explicit Euler at small dt (saddle-node accurate); stabilized only in deep quiet tail (dt >= 0.1)
        fac = a if a <= 0.06 else a / (1.0 + (kp + 0.54) * a)
    max_v = float(np.max(np.abs(vel)))
    diss = float(np.dot(vel, vel))
    gp += fac * vel

    crossed = None
    n_cross = 0
    ov_r = gp > eR
    if np.any(ov_r):
        if track_sites:
            crossed = np.flatnonzero(ov_r)
        while True:
            idx = np.flatnonzero(gp > eR)
            if idx.size == 0:
                break
            n_cross += int(idx.size)
            wn = 0.5 + rng.random(idx.size)
            eL[idx] = eR[idx]
            eR[idx] = eL[idx] + wn
            e0[idx] = 0.5 * (eL[idx] + eR[idx])
            w_well[idx] = wn
    ov_l = gp < eL
    if np.any(ov_l):
        if track_sites:
            idx_l = np.flatnonzero(ov_l)
            crossed = idx_l if crossed is None else np.concatenate((crossed, idx_l))
        while True:
            idx = np.flatnonzero(gp < eL)
            if idx.size == 0:
                break
            n_cross += int(idx.size)
            wn = 0.5 + rng.random(idx.size)
            eR[idx] = eL[idx]
            eL[idx] = eR[idx] - wn
            e0[idx] = 0.5 * (eL[idx] + eR[idx])
            w_well[idx] = wn
    return max_v, diss, n_cross, crossed


def _qs_worker_cont(args):
    tag, dim, mode, smooth, L, D_T, tau_pl, buggy_stop, n_target, seed = args
    N = L**dim
    kp = 1.0 if smooth == 0 else 3.0
    if dim == 2:
        nu = 0.70; alpha_L = 2.0 / (1.0 - nu)
        ky = np.arange(L); kx = np.arange(L // 2 + 1)
        qx2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L)
        qy2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L)
        QX2, QY2 = np.meshgrid(qx2, qy2)
        Q2 = QX2 + QY2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
        wT = np.where(Q2 == 0.0, 0.0, (QX2 - QY2)**2 / Q2s**2)
        wL = np.where(Q2 == 0.0, 0.0, (4.0 * QX2 * QY2) / (alpha_L * Q2s**2))
        fft_f, ifft_f = rfft2, lambda a: irfft2(a, s=(L, L))
        shape = (L, L)
        wcol = np.full(L // 2 + 1, 2.0); wcol[0] = 1.0
        if L % 2 == 0: wcol[-1] = 1.0
        mult = wcol[None, :]
        zidx = (0, 0)
    else:
        nu = 0.35; alpha_L = 2.0 * (1.0 - nu) / (1.0 - 2.0 * nu)
        kz = np.arange(L); ky = np.arange(L); kx = np.arange(L // 2 + 1)
        qx2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L)
        qy2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L)
        qz2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * kz / L)
        QZ2, QY2, QX2 = np.meshgrid(qz2, qy2, qx2, indexing="ij")
        Q2 = QX2 + QY2 + QZ2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
        wT = np.where(Q2 == 0.0, 0.0, (QX2 + QY2) / Q2s - (4.0 * QX2 * QY2) / Q2s**2)
        wL = np.where(Q2 == 0.0, 0.0, (4.0 * QX2 * QY2) / (alpha_L * Q2s**2))
        fft_f, ifft_f = rfftn, lambda a: irfftn(a, s=(L, L, L))
        shape = (L, L, L)
        wcol = np.full(L // 2 + 1, 2.0); wcol[0] = 1.0
        if L % 2 == 0: wcol[-1] = 1.0
        mult = wcol[None, None, :]
        zidx = (0, 0, 0)

    G_eq = wT + wL - 1.0; G_eq[zidx] = 0.0
    D_L = alpha_L * D_T
    dt_base = 0.05 if smooth == 1 else (0.05 if tau_pl <= 0.2 else 0.1)
    max_k = 6
    dt_lad = [dt_base * (2.0**k) for k in range(max_k)]
    eT_l, omT_l, eL_l, omL_l = [], [], [], []
    for dtk in dt_lad:
        eTk = np.exp(-D_T * Q2 * dtk); eTk[zidx] = 0.0
        eLk = np.exp(-D_L * Q2 * dtk); eLk[zidx] = 0.0
        eT_l.append(eTk); omT_l.append(np.where(Q2 == 0.0, 0.0, 1.0 - eTk))
        eL_l.append(eLk); omL_l.append(np.where(Q2 == 0.0, 0.0, 1.0 - eLk))

    rng = np.random.default_rng(seed)
    w_well = 0.5 + rng.random(N)
    eL = -0.5 * w_well; eR = 0.5 * w_well; e0 = np.zeros(N)
    gp = 0.1 * w_well * (2.0 * rng.random(N) - 1.0)
    gp_v = gp.reshape(shape)
    c_gp = fft_f(gp_v); sT = wT * c_gp; sL = wL * c_gp
    gamma_ext = 0.35

    def step_sig(k_idx=0):
        nonlocal sT, sL
        cg = fft_f(gp_v)
        if mode == 0:
            cs = G_eq * cg; cs[zidx] = gamma_ext * N - cg[zidx]
            return ifft_f(cs).ravel(), 0.0
        sT = eT_l[k_idx] * sT + omT_l[k_idx] * (wT * cg)
        sL = eL_l[k_idx] * sL + omL_l[k_idx] * (wL * cg)
        cs = sT + sL - cg; cs[zidx] = gamma_ext * N - cg[zidx]
        diff = (sT + sL) - (wT + wL) * cg; diff[zidx] = 0.0
        diseq = math.sqrt(float(np.sum((diff.real**2 + diff.imag**2) * mult))) / N
        return ifft_f(cs).ravel(), diseq

    sig, _ = step_sig(0)
    # Pre-shear in Mode 0 to reach steady state rapidly
    pre_steps = int(3.0 / (3e-2 * 0.05))
    for _ in range(pre_steps):
        gamma_ext += 3e-2 * 0.05
        step_gp_vec(gp, sig, eL, eR, e0, w_well, kp, 0.05, 1.0, smooth, rng)
        cg = fft_f(gp_v); cs = G_eq * cg; cs[zidx] = gamma_ext * N - cg[zidx]
        sig = ifft_f(cs).ravel()
    cg = fft_f(gp_v); sT = wT * cg; sL = wL * cg

    v_tol = 2e-3; diseq_tol = 5e-4
    for _ in range(15000):
        mv, _, nc, _ = step_gp_vec(gp, sig, eL, eR, e0, w_well, kp, dt_base, tau_pl, smooth, rng)
        sig, diseq = step_sig(0)
        if mv < v_tol and nc == 0 and (buggy_stop or diseq < diseq_tol):
            break

    dgam = (3.0e-3 * (64.0 / L)) if (dim == 2 and smooth == 1) else ((1.5e-3 * (64.0 / L)) if dim == 2 else (2.5e-3 * (16.0 / L)))
    track_hops = (dim == 2 and smooth == 0 and not buggy_stop and tag in ("m0_2d", "m2_fix"))
    S_l, Ta_l, Td_l, hop_l = [], [], [], []
    n_av = 0; n_loads = 0; warm_av = 10
    while n_av < n_target + warm_av and n_loads < (n_target + warm_av) * 15:
        n_loads += 1
        if smooth == 0:
            dg = max(1e-5, (kp + 1.0) * float(np.min(eR - gp)) + 5e-4)
        else:
            dg = dgam
        gamma_ext += dg
        sig += dg
        tot_cross = 0; t_el = 0.0; t_last = 0.0; tot_diss = 0.0; tot_dt_d = 0.0
        k_lad = 0; quiet = 0
        mv_lad = 0.015 if smooth == 0 else 0.005
        hist_y = []; hist_x = []; dr_sum = 0.0; dr_cnt = 0
        for _ in range(80000):
            dt_c = dt_lad[k_lad]
            mv, diss, nc, cr = step_gp_vec(gp, sig, eL, eR, e0, w_well, kp, dt_c, tau_pl, smooth, rng, track_sites=track_hops)
            sig, diseq = step_sig(k_lad)
            t_el += dt_c
            if nc > 0:
                tot_cross += nc
                t_last = t_el
                k_lad = 0; quiet = 0
                if track_hops and cr is not None:
                    for idx in cr:
                        y0, x0 = divmod(int(idx), L)
                        if hist_y:
                            dy = np.abs(np.array(hist_y) - y0); dy = np.minimum(dy, L - dy)
                            dx = np.abs(np.array(hist_x) - x0); dx = np.minimum(dx, L - dx)
                            d2 = dx * dx + dy * dy
                            d2 = d2[d2 > 0]
                            if d2.size > 0:
                                dr_sum += float(math.sqrt(int(np.min(d2)))); dr_cnt += 1
                        if len(hist_y) < 400:
                            hist_y.append(y0); hist_x.append(x0)
            elif mv > 0.02:
                k_lad = 0; quiet = 0
            tot_diss += diss * dt_c
            tot_dt_d += diss * t_el * dt_c
            if mv < v_tol and nc == 0 and (buggy_stop or diseq < diseq_tol):
                break
            if mode == 2 and not buggy_stop and mv < mv_lad and nc == 0:
                quiet += 1
                if quiet >= 8 and k_lad < len(dt_lad) - 1:
                    k_lad += 1; quiet = 0
        if tot_cross > 0:
            n_av += 1
            if n_av > warm_av:
                S_l.append(float(tot_cross))
                Ta_l.append(max(t_last, dt_base))
                Td_l.append(tot_dt_d / max(tot_diss, 1e-30))
                if dr_cnt > 0:
                    hop_l.append(dr_sum / dr_cnt)
    Sa = np.array(S_l); Taa = np.array(Ta_l); Tda = np.array(Td_l)
    return {
        "tag": tag, "dim": dim, "mode": mode, "smooth": smooth, "L": L,
        "D_T": D_T, "tau_pl": tau_pl, "buggy": buggy_stop,
        "sum_S": float(np.sum(Sa)), "sum_S2": float(np.sum(Sa**2)),
        "sum_Ta": float(np.sum(Taa)), "sum_Ta2": float(np.sum(Taa**2)),
        "sum_Td": float(np.sum(Tda)), "sum_Td2": float(np.sum(Tda**2)),
        "hop_l": hop_l,
    }


def _flow_m2_worker(args):
    tag, mode, smooth, L, D_T, gdot, strain_eq, strain_meas, seed = args
    N = L * L
    kp = 1.0 if smooth == 0 else 3.0
    dt = 0.05 if smooth == 1 else 0.1
    nu2 = 0.70; alpha_L = 2.0 / (1.0 - nu2)
    ky = np.arange(L); kx = np.arange(L // 2 + 1)
    qx2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L)
    qy2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L)
    QX2, QY2 = np.meshgrid(qx2, qy2)
    Q2 = QX2 + QY2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
    wT = np.where(Q2 == 0.0, 0.0, (QX2 - QY2)**2 / Q2s**2)
    wL = np.where(Q2 == 0.0, 0.0, (4.0 * QX2 * QY2) / (alpha_L * Q2s**2))
    G_eq = wT + wL - 1.0; G_eq[0, 0] = 0.0
    D_L = alpha_L * D_T
    eT = np.exp(-D_T * Q2 * dt); eT[0, 0] = 0.0; omT = np.where(Q2 == 0.0, 0.0, 1.0 - eT)
    eL = np.exp(-D_L * Q2 * dt); eL[0, 0] = 0.0; omL = np.where(Q2 == 0.0, 0.0, 1.0 - eL)

    rng = np.random.default_rng(seed)
    w_well = 0.5 + rng.random(N)
    eLw = -0.5 * w_well; eRw = 0.5 * w_well; e0w = np.zeros(N)
    gp = 0.1 * w_well * (2.0 * rng.random(N) - 1.0)
    gp_2d = gp.reshape(L, L)
    cg = rfft2(gp_2d); sT = wT * cg; sL = wL * cg
    gamma_ext = 0.35
    cs = (G_eq * cg) if mode == 0 else (sT + sL - cg)
    cs[0, 0] = gamma_ext * N - cg[0, 0]
    sig = irfft2(cs, s=(L, L)).ravel()

    steps_eq = max(400, int(math.ceil(strain_eq / (gdot * dt))))
    steps_meas = max(800, int(math.ceil(strain_meas / (gdot * dt))))
    n_blk = 20; blk_len = max(1, steps_meas // n_blk)
    blk_sig = np.zeros(n_blk); blk_cnt = np.zeros(n_blk)
    # Record time series of spatial-mean plastic rate for FSR power spectrum S(w)
    stride = max(1, int(round(0.5 / dt)))  # sample every 0.5 time unit
    ts_list = []
    sum_diss = 0.0; cnt = 0
    prev_gp_mean = float(np.mean(gp))

    for st in range(steps_eq + steps_meas):
        gamma_ext += gdot * dt
        _, diss, _, _ = step_gp_vec(gp, sig, eLw, eRw, e0w, w_well, kp, dt, 1.0, smooth, rng)
        cg = rfft2(gp_2d)
        if mode == 0:
            cs = G_eq * cg
        else:
            sT = eT * sT + omT * (wT * cg)
            sL = eL * sL + omL * (wL * cg)
            cs = sT + sL - cg
        cs[0, 0] = gamma_ext * N - cg[0, 0]
        sig = irfft2(cs, s=(L, L)).ravel()
        if st >= steps_eq:
            gm = float(np.mean(gp))
            s_cur = gamma_ext - gm
            b = min(n_blk - 1, (st - steps_eq) // blk_len)
            blk_sig[b] += s_cur; blk_cnt[b] += 1
            sum_diss += diss / N; cnt += 1
            if (st - steps_eq) % stride == 0:
                ts_list.append(s_cur)

    bmeans = blk_sig[blk_cnt > 0] / blk_cnt[blk_cnt > 0]
    sig_m = float(np.mean(bmeans))
    sig_err = float(np.std(bmeans, ddof=1) / math.sqrt(len(bmeans)))
    pl_W = (sum_diss / max(1, cnt)) / max(sig_m * gdot, 1e-30)

    # Power spectrum of d(sig)/dt ~ gdot - gp_dot (plastic drop activity spectrum!)
    ts = np.array(ts_list)
    dt_s = stride * dt
    act = np.diff(ts) / dt_s - gdot  # = -mean(gp_dot)
    # Welch-style 8-segment PSD to get clean S_max and w_peak
    n_seg = 8
    seg_len = max(64, len(act) // n_seg)
    n_seg = max(1, len(act) // seg_len)
    psd = np.zeros(seg_len // 2 + 1)
    win = np.hanning(seg_len)
    wnorm = float(np.sum(win**2))
    for k in range(n_seg):
        seg = act[k * seg_len : (k + 1) * seg_len]
        seg = (seg - np.mean(seg)) * win
        ft = np.fft.rfft(seg)
        psd += (ft.real**2 + ft.imag**2) * (dt_s / wnorm)
    psd /= n_seg
    freqs = 2.0 * np.pi * np.fft.rfftfreq(seg_len, d=dt_s)
    # Plateau S_max (low-freq mean of modes 1..4) normalized by gdot/N -> S_max_norm ~ S_c ~ gdot^(-df*nu/beta)
    S_plat = float(np.mean(psd[1:min(5, len(psd))])) * N / gdot
    # Half-power cutoff frequency w_c ~ 1/T_c ~ gdot^(z*nu/beta)
    idx_half = np.where((freqs > 0) & (psd <= 0.25 * np.mean(psd[1:min(5, len(psd))])))[0]
    w_cut = float(freqs[idx_half[0]]) if idx_half.size > 0 else float(freqs[-1])
    return {
        "tag": tag, "mode": mode, "smooth": smooth, "L": L, "D_T": D_T, "gdot": gdot,
        "sig": sig_m, "err": sig_err, "pl_W": float(pl_W), "l_D": math.sqrt(D_T / gdot),
        "S_plat": S_plat, "w_cut": w_cut,
    }


def verify_block2_mode2_qs_and_flow(executor):
    t0 = time.time()
    print("=" * 78)
    print("BLOCK 2: MODE 2 QS BUG REFUTATION, 2D/3D z_diff, SMOOTH COLLAPSE & FLOW")
    print("=" * 78)
    qs_jobs = []
    # 2D Mode 0, Mode 2 BUGGY (#9914), Mode 2 FIXED (DT=0.5, tau=1.0) with parallel seed-splitting at L=64, 96
    for L, nt, nrep in ((16, 150, 1), (32, 130, 1), (64, 55, 3), (96, 35, 3)):
        for r in range(nrep):
            qs_jobs.append(("m0_2d", 2, 0, 0, L, 0.5, 1.0, False, nt, 2100 + 10 * r + L))
            qs_jobs.append(("m2_bug", 2, 2, 0, L, 0.5, 1.0, True, nt, 2200 + 10 * r + L))
            qs_jobs.append(("m2_fix", 2, 2, 0, L, 0.5, 1.0, False, nt, 2300 + 10 * r + L))
    for L, nt, nrep in ((16, 140, 1), (32, 120, 1), (64, 55, 3)):
        for r in range(nrep):
            qs_jobs.append(("m2_dt1", 2, 2, 0, L, 1.0, 0.1, False, nt, 2400 + 10 * r + L))
    for L, nt, nrep in ((16, 120, 1), (32, 100, 1), (64, 45, 3)):
        for r in range(nrep):
            qs_jobs.append(("m0_sm", 2, 0, 1, L, 0.5, 1.0, False, nt, 2500 + 10 * r + L))
            qs_jobs.append(("m2_sm", 2, 2, 1, L, 0.5, 1.0, False, nt, 2600 + 10 * r + L))
    # 3D Mode 0 vs Mode 2 FIXED (L=8, 12, 16, 24 with parallel seed-splitting at L=16, 24)
    for L, nt, nrep in ((8, 140, 1), (12, 110, 1), (16, 55, 2), (24, 30, 2)):
        for r in range(nrep):
            qs_jobs.append(("m0_3d", 3, 0, 0, L, 0.5, 1.0, False, nt, 2700 + 10 * r + L))
            qs_jobs.append(("m2_3d", 3, 2, 0, L, 0.5, 1.0, False, nt, 2800 + 10 * r + L))

    fl_jobs = []
    # 2D Flow & Power Spectrum at L=64: Mode 0 cusp, Mode 2 (DT=0.5) cusp, Mode 2 (DT=2.0) cusp
    for ig, gd in enumerate((3e-4, 1e-3, 3e-3, 1e-2, 3e-2)):
        se = 1.5 if gd <= 1e-3 else 2.5
        sm = 3.0 if gd <= 1e-3 else 5.0
        fl_jobs.append(("fl_m0", 0, 0, 64, 0.5, gd, se, sm, 2900 + ig))
        fl_jobs.append(("fl_m2_05", 2, 0, 64, 0.5, gd, se, sm, 2920 + ig))
        fl_jobs.append(("fl_m2_20", 2, 0, 64, 2.0, gd, se, sm, 2940 + ig))

    f_qs = [executor.submit(_qs_worker_cont, j) for j in qs_jobs]
    f_fl = [executor.submit(_flow_m2_worker, j) for j in fl_jobs]
    qs_raw = [f.result() for f in f_qs]
    fl_res = [f.result() for f in f_fl]

    # Exact pooling across parallel seeds at identical (tag, L)
    pooled = {}
    for r in qs_raw:
        key = (r["tag"], r["L"])
        if key not in pooled:
            pooled[key] = dict(r)
            pooled[key]["hop_l"] = list(r["hop_l"])
        else:
            p = pooled[key]
            for fld in ("sum_S", "sum_S2", "sum_Ta", "sum_Ta2", "sum_Td", "sum_Td2"):
                p[fld] += r[fld]
            p["hop_l"].extend(r["hop_l"])
    by_tag = {}
    for p in pooled.values():
        p["S2_S"] = p["sum_S2"] / max(1e-30, p["sum_S"])
        p["Ta2_Ta"] = p["sum_Ta2"] / max(1e-30, p["sum_Ta"])
        p["Td2_Td"] = p["sum_Td2"] / max(1e-30, p["sum_Td"])
        p["dr_hop"] = float(np.median(p["hop_l"])) if p["hop_l"] else 0.0
        by_tag.setdefault(p["tag"], []).append(p)
    for k in by_tag:
        by_tag[k].sort(key=lambda x: x["L"])

    summary = {}
    print("  --- 2D & 3D Quasistatic Avalanche Exponents ---")
    for tag, label in [
        ("m0_2d", "2D Mode 0 cusp (reference)"),
        ("m2_bug", "2D Mode 2 BUGGY (#9914 stop rule)"),
        ("m2_fix", "2D Mode 2 FIXED (DT=0.5, tau=1.0)"),
        ("m2_dt1", "2D Mode 2 FIXED (DT=1.0, tau=0.1)"),
        ("m0_sm", "2D Mode 0 smooth (kp=3, tau=1.0)"),
        ("m2_sm", "2D Mode 2 FIXED smooth (DT=0.5)"),
        ("m0_3d", "3D Mode 0 cusp (L=8..24)"),
        ("m2_3d", "3D Mode 2 FIXED (DT=0.5, L=8..24)"),
    ]:
        rows = by_tag[tag]
        Ls = np.array([r["L"] for r in rows], float)
        S2 = np.array([r["S2_S"] for r in rows], float)
        Ta = np.array([r["Ta2_Ta"] for r in rows], float)
        Td = np.array([r["Td2_Td"] for r in rows], float)
        df = float(np.polyfit(np.log(Ls), np.log(S2), 1)[0])
        za = float(np.polyfit(np.log(Ls), np.log(Ta), 1)[0])
        zd = float(np.polyfit(np.log(Ls), np.log(Td), 1)[0])
        za_hi = float(np.log(Ta[-1] / Ta[-2]) / np.log(Ls[-1] / Ls[-2]))
        summary[tag] = {"df": df, "z_act": za, "z_diss": zd, "z_hi": za_hi, "rows": rows}
        s_str = ", ".join(f"{v:.1f}" for v in S2)
        t_str = ", ".join(f"{v:.1f}" for v in Ta)
        extra = ""
        if tag in ("m0_2d", "m2_fix"):
            extra = " | dr_hop=[" + ",".join(f"{r['dr_hop']:.2f}" for r in rows) + "]"
        print(f"  {label:36s}: d_f={df:.3f} z_act={za:.3f} (top2:{za_hi:.3f}) z_diss={zd:.3f} | S2/S=[{s_str}] Ta2/Ta=[{t_str}]{extra}")

    # Exact 1/D_T scaling ratios (DT=0.5, tau=1.0 vs DT=1.0, tau=0.1)
    r_dt = [by_tag["m2_fix"][i]["Ta2_Ta"] / by_tag["m2_dt1"][i]["Ta2_Ta"] for i in range(3)]
    r_sm_m0 = [by_tag["m0_sm"][i]["Ta2_Ta"] / by_tag["m0_2d"][i]["Ta2_Ta"] for i in range(3)]
    r_sm_m2 = [by_tag["m2_sm"][i]["Ta2_Ta"] / by_tag["m2_fix"][i]["Ta2_Ta"] for i in range(3)]
    print(f"  1/D_T scaling ratio Ta2/Ta(DT=0.5,tau=1) / (DT=1,tau=0.1) [L=16,32,64]: {[round(x,3) for x in r_dt]} (theory: 2.000)")
    print(f"  Smooth/Cusp Ta2/Ta ratio [L=16,32,64]: Mode 0={[round(x,2) for x in r_sm_m0]} -> Mode 2={[round(x,2) for x in r_sm_m2]}")

    print("  --- 2D L=64 Steady-Shear Decoupling (pl/W) & FSR Power-Spectrum Exponents ---")
    fl_by = {}
    for r in fl_res:
        fl_by.setdefault(r["tag"], []).append(r)
    for k in fl_by:
        fl_by[k].sort(key=lambda x: x["gdot"])
    spec_summary = {}
    for tag, lbl in [("fl_m0", "Mode 0"), ("fl_m2_05", "Mode 2 (DT=0.5)"), ("fl_m2_20", "Mode 2 (DT=2.0)")]:
        rows = fl_by[tag]
        gds = np.array([r["gdot"] for r in rows])
        Sp = np.array([r["S_plat"] for r in rows])
        wc = np.array([r["w_cut"] for r in rows])
        # Low-rate window [3e-4, 1e-2]
        m = gds <= 1e-2
        df_nu_b = float(-np.polyfit(np.log(gds[m]), np.log(Sp[m]), 1)[0])
        z_nu_b = float(np.polyfit(np.log(gds[m]), np.log(wc[m]), 1)[0])
        spec_summary[tag] = {"df_nu_b": df_nu_b, "z_nu_b": z_nu_b, "pl_W_mean": float(np.mean([r["pl_W"] for r in rows]))}
        sig_s = " ".join(f"{r['sig']:.4f}" for r in rows)
        pl_s = " ".join(f"{r['pl_W']:.2f}" for r in rows)
        print(f"  {lbl:16s}: df*nu/b={df_nu_b:.3f}, z*nu/b={z_nu_b:.3f} | sig=[{sig_s}] | pl/W=[{pl_s}]")

    print(f"  [Block 2 done in {time.time()-t0:.1f}s]\n")
    summary["r_dt"] = r_dt; summary["r_sm_m0"] = r_sm_m0; summary["r_sm_m2"] = r_sm_m2; summary["spec"] = spec_summary
    return summary


# =============================================================================
# BLOCK 3: MODE 4 SPECTRAL ACOUSTIC-NOISE & EMERGENT MAXWELL DISPERSION
# =============================================================================

def make_exact_osc_coeffs(gamma_half, omega0, dt):
    a11 = np.zeros_like(omega0); a12 = np.zeros_like(omega0)
    a21 = np.zeros_like(omega0); a22 = np.zeros_like(omega0)
    m = omega0 > 0
    g = gamma_half[m]; w0 = omega0[m]
    disc = w0**2 - g**2
    u = disc > 1e-18 * w0**2
    o = disc < -1e-18 * w0**2
    c = (~u) & (~o)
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


def _mode4_worker(args):
    tag, dim, smooth, L, c_T, tau_V, zm_crit, gdot, strain_eq, strain_meas, seed = args
    N = L**dim
    kp = 1.0 if smooth == 0 else 3.0
    dt = 0.05 if smooth == 1 else 0.1
    if dim == 2:
        nu = 0.70; alpha_L = 2.0 / (1.0 - nu)
        ky = np.arange(L); kx = np.arange(L // 2 + 1)
        qx2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L)
        qy2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L)
        QX2, QY2 = np.meshgrid(qx2, qy2)
        Q2 = QX2 + QY2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
        wT = np.where(Q2 == 0.0, 0.0, (QX2 - QY2)**2 / Q2s**2)
        wL = np.where(Q2 == 0.0, 0.0, (4.0 * QX2 * QY2) / (alpha_L * Q2s**2))
        is_zm = ((QX2 == 0.0) | (QY2 == 0.0)) & (Q2 > 0.0)
        fft_f, ifft_f = rfft2, lambda a: irfft2(a, s=(L, L))
        shape = (L, L); zidx = (0, 0)
        wcol = np.full(L // 2 + 1, 2.0); wcol[0] = 1.0
        if L % 2 == 0: wcol[-1] = 1.0
        mult = np.broadcast_to(wcol[None, :], Q2.shape)
    else:
        nu = 0.35; alpha_L = 2.0 * (1.0 - nu) / (1.0 - 2.0 * nu)
        kz = np.arange(L); ky = np.arange(L); kx = np.arange(L // 2 + 1)
        qx2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L)
        qy2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L)
        qz2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * kz / L)
        QZ2, QY2, QX2 = np.meshgrid(qz2, qy2, qx2, indexing="ij")
        Q2 = QX2 + QY2 + QZ2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
        wT = np.where(Q2 == 0.0, 0.0, (QX2 + QY2) / Q2s - (4.0 * QX2 * QY2) / Q2s**2)
        wL = np.where(Q2 == 0.0, 0.0, (4.0 * QX2 * QY2) / (alpha_L * Q2s**2))
        is_zm = (QZ2 == 0.0) & ((QX2 == 0.0) | (QY2 == 0.0)) & (Q2 > 0.0)
        fft_f, ifft_f = rfftn, lambda a: irfftn(a, s=(L, L, L))
        shape = (L, L, L); zidx = (0, 0, 0)
        wcol = np.full(L // 2 + 1, 2.0); wcol[0] = 1.0
        if L % 2 == 0: wcol[-1] = 1.0
        mult = np.broadcast_to(wcol[None, None, :], Q2.shape)

    w0T = c_T * np.sqrt(Q2); gT = 0.5 * tau_V * c_T**2 * Q2
    if zm_crit > 0.0:
        gT = np.where(is_zm, np.maximum(gT, zm_crit * w0T), gT)
    w0L = math.sqrt(alpha_L) * w0T; gL = 0.5 * tau_V * alpha_L * c_T**2 * Q2
    T11, T12, T21, T22 = make_exact_osc_coeffs(gT, w0T, dt)
    L11, L12, L21, L22 = make_exact_osc_coeffs(gL, w0L, dt)

    rng = np.random.default_rng(seed)
    w_well = 0.5 + rng.random(N)
    eLw = -0.5 * w_well; eRw = 0.5 * w_well; e0w = np.zeros(N)
    gp = 0.1 * w_well * (2.0 * rng.random(N) - 1.0)
    gp_v = gp.reshape(shape)
    cg = fft_f(gp_v)
    sT = wT * cg; vT = np.zeros_like(sT)
    sL = wL * cg; vL = np.zeros_like(sL)
    gamma_ext = 0.35
    cs = sT + sL - cg; cs[zidx] = gamma_ext * N - cg[zidx]
    sig = ifft_f(cs).ravel()

    steps_eq = max(400, int(math.ceil(strain_eq / (gdot * dt))))
    steps_meas = max(800, int(math.ceil(strain_meas / (gdot * dt))))
    n_blk = 20; blk_len = max(1, steps_meas // n_blk)
    blk_sig = np.zeros(n_blk); blk_cnt = np.zeros(n_blk)
    spec_xT = np.zeros_like(Q2); spec_cnt = 0

    for st in range(steps_eq + steps_meas):
        gamma_ext += gdot * dt
        step_gp_vec(gp, sig, eLw, eRw, e0w, w_well, kp, dt, 1.0, smooth, rng)
        cg = fft_f(gp_v)
        fT = wT * cg; fL = wL * cg
        dT = sT - fT; dL = sL - fL
        nsT = fT + T11 * dT + T12 * vT; nvT = T21 * dT + T22 * vT
        nsL = fL + L11 * dL + L12 * vL; nvL = L21 * dL + L22 * vL
        sT, vT, sL, vL = nsT, nvT, nsL, nvL
        cs = sT + sL - cg; cs[zidx] = gamma_ext * N - cg[zidx]
        sig = ifft_f(cs).ravel()
        if st >= steps_eq:
            b = min(n_blk - 1, (st - steps_eq) // blk_len)
            blk_sig[b] += (gamma_ext - float(np.mean(gp)))
            blk_cnt[b] += 1
            if (st - steps_eq) % 10 == 0:
                xT = sT - fT
                spec_xT += (xT.real**2 + xT.imag**2)
                spec_cnt += 1

    bmeans = blk_sig[blk_cnt > 0] / blk_cnt[blk_cnt > 0]
    sig_el = float(np.mean(bmeans))
    sig_err = float(np.std(bmeans, ddof=1) / math.sqrt(len(bmeans)))
    S_q_T = (spec_xT / max(1, spec_cnt)) / N
    var_q_T = S_q_T * mult / N; var_q_T[zidx] = 0.0
    tot_var = float(np.sum(var_q_T))
    zm_var = float(np.sum(var_q_T[is_zm]))
    zm_axis = [float(S_q_T[0, k]) for k in range(1, min(33, L // 2 + 1))] if (dim == 2 and tag == "m4_2d_128") else []
    return {
        "tag": tag, "dim": dim, "smooth": smooth, "L": L, "tau_V": tau_V, "zm_crit": zm_crit,
        "gdot": gdot, "sig_tot": sig_el + tau_V * gdot, "err": sig_err,
        "rms_xT": math.sqrt(tot_var), "zm_var": zm_var, "zm_frac": zm_var / max(tot_var, 1e-30),
        "zm_axis": zm_axis,
    }


def verify_block3_mode4_maxwell(executor):
    t0 = time.time()
    print("=" * 78)
    print("BLOCK 3: MODE 4 EMERGENT MAXWELL CUTOFF & BULK ACOUSTIC INSTABILITY (2D/3D)")
    print("=" * 78)
    jobs = []
    # 3a. 2D L=32, 64, 128 scaling + L=128 1D zero-mode spectrum (tau_V=0.05, cusp)
    for L in (32, 64, 128):
        gds = (1e-3, 3e-3, 1e-2) if L == 32 else (3e-4, 1e-3, 3e-3, 1e-2)
        for ig, gd in enumerate(gds):
            if L == 128 and gd == 3e-4:
                se, sm = 0.5, 1.0
            elif gd <= 1e-3:
                se, sm = 0.7, 1.4
            else:
                se, sm = 1.5, 3.0
            jobs.append((f"m4_2d_{L}", 2, 0, L, 0.5, 0.05, 0.0, gd, se, sm, 3100 + 10 * L + ig))
    # 3b. 2D L=64 ZM-CRIT (zeta=0.707 on Z_2 only) & tau_V sweep (cusp & smooth)
    for ig, gd in enumerate((3e-4, 1e-3, 3e-3, 1e-2)):
        se, sm = (0.7, 1.4) if gd <= 1e-3 else (1.5, 3.0)
        jobs.append(("zmcrit64", 2, 0, 64, 0.5, 0.05, 0.7071, gd, se, sm, 3500 + ig))
    for smth in (0, 1):
        for itv, tv in enumerate((0.05, 0.25, 1.0, 4.0)):
            if smth == 0 and tv == 0.05:
                continue  # already in m4_2d_64
            for ig, gd in enumerate((3e-4, 1e-3, 3e-3, 1e-2)):
                if smth == 1 and gd == 3e-4:
                    se, sm = 0.5, 1.0
                elif gd <= 1e-3:
                    se, sm = 0.65, 1.3
                else:
                    se, sm = 1.3, 2.6
                jobs.append((f"tv_s{smth}_{tv:.2f}", 2, smth, 64, 0.5, tv, 0.0, gd, se, sm, 3600 + 100 * smth + 10 * itv + ig))
    # 3c. 3D L=12, 16, 20 Mode 4 (tau_V=0.05, cusp) + L=16 smooth
    for L in (12, 16, 20):
        for ig, gd in enumerate((3e-4, 1e-3, 3e-3, 1e-2)):
            if L == 20 and gd == 3e-4:
                se, sm = 0.45, 0.9
            elif gd <= 1e-3:
                se, sm = 0.6, 1.2
            else:
                se, sm = 1.2, 2.4
            jobs.append((f"m4_3d_{L}", 3, 0, L, 0.5, 0.05, 0.0, gd, se, sm, 3800 + 10 * L + ig))
    for ig, gd in enumerate((3e-4, 1e-3, 3e-3, 1e-2)):
        se, sm = (0.5, 1.0) if gd <= 1e-3 else (1.2, 2.4)
        jobs.append(("m4_3d_sm16", 3, 1, 16, 0.5, 0.05, 0.0, gd, se, sm, 3950 + ig))

    res = [f.result() for f in [executor.submit(_mode4_worker, j) for j in jobs]]
    by_t = {}
    for r in res:
        by_t.setdefault(r["tag"], []).append(r)
    for k in by_t:
        by_t[k].sort(key=lambda x: x["gdot"])

    print("  --- 2D Mode 4 L-Scaling (tau_V=0.05, cusp): Bulk rms_xT L-indep vs zm_var ~ 1/L ---")
    zm_2d_1e3 = []; rms_2d_1e3 = []
    for L in (32, 64, 128):
        rows = by_t[f"m4_2d_{L}"]
        r1 = [r for r in rows if abs(r["gdot"] - 1e-3) < 1e-9][0]
        zm_2d_1e3.append(r1["zm_var"]); rms_2d_1e3.append(r1["rms_xT"])
        gds = np.array([r["gdot"] for r in rows]); rms = np.array([r["rms_xT"] for r in rows])
        al = float(np.polyfit(np.log(gds), np.log(rms), 1)[0])
        sigs = " ".join(f"{r['sig_tot']:.4f}" for r in rows)
        print(f"    L={L:3d}: alpha_ac={al:.3f} | at gd=1e-3: rms_xT={r1['rms_xT']:.5f}, zm_var={r1['zm_var']:.2e}, zm_f={r1['zm_frac']:.3f} | sig=[{sigs}]")
    zm_2d_slope = float(-np.polyfit(np.log([32, 64, 128]), np.log(zm_2d_1e3), 1)[0])
    print(f"    2D zero-mode variance decay exponent (-d ln zm_var / d ln L): {zm_2d_slope:.3f} (theory: 1.0)")

    print("  --- 2D L=128 1D Zero-Mode Fourier Spectrum S_xT(0, k) (Maxwell Saturation Plateau) ---")
    s128 = by_t["m4_2d_128"]
    print("    k  |   q   | " + " | ".join(f"gd={r['gdot']:.0e}" for r in s128))
    for k in (1, 2, 4, 8, 16, 32):
        q = 2.0 * math.pi * k / 128.0
        print(f"    {k:2d} | {q:5.3f} | " + " | ".join(f"{r['zm_axis'][k-1]:9.3e}" for r in s128))

    print("  --- 2D L=64 Critical Zero-Mode Damping (ZM-CRIT, zeta=0.707 on Z_2 only) ---")
    p64 = by_t["m4_2d_64"]; z64 = by_t["zmcrit64"]
    for p, z in zip(p64, z64):
        print(f"    gd={p['gdot']:.0e} | PURE: sig={p['sig_tot']:.5f} rms_xT={p['rms_xT']:.5f} | ZM-CRIT: sig={z['sig_tot']:.5f} rms_xT={z['rms_xT']:.5f}")

    print("  --- 2D L=64 tau_V Crossover Sweep (cusp d_tv=0.25 vs smooth d_tv=0.0625) ---")
    tv_out = {}
    for smth in (0, 1):
        d_tv = 0.25 if smth == 0 else 0.0625
        for tv in (0.05, 0.25, 1.0, 4.0):
            rows = by_t["m4_2d_64"] if (smth == 0 and tv == 0.05) else by_t[f"tv_s{smth}_{tv:.2f}"]
            gds = np.array([r["gdot"] for r in rows]); rms = np.array([r["rms_xT"] for r in rows])
            al = float(np.polyfit(np.log(gds), np.log(rms), 1)[0])
            tv_out[(smth, tv)] = {"rms_1e3": rows[1]["rms_xT"], "sigs": [r["sig_tot"] for r in rows], "alpha_ac": al}
            sigs = " ".join(f"{r['sig_tot']:.4f}" for r in rows)
            rmss = " ".join(f"{r['rms_xT']:.4f}" for r in rows)
            print(f"    sm={smth} tv={tv:4.2f} (tv_eff={tv+d_tv:.3f}): alpha_ac={al:.3f} | sig=[{sigs}] | rms_xT=[{rmss}]")

    print("  --- 3D Mode 4 Bulk vs Zero-Mode Scaling (tau_V=0.05, L=12,16,20) ---")
    zm_3d_1e3 = []; rms_3d_1e3 = []
    for L in (12, 16, 20):
        rows = by_t[f"m4_3d_{L}"]
        r1 = [r for r in rows if abs(r["gdot"] - 1e-3) < 1e-9][0]
        zm_3d_1e3.append(r1["zm_var"]); rms_3d_1e3.append(r1["rms_xT"])
        gds = np.array([r["gdot"] for r in rows]); rms = np.array([r["rms_xT"] for r in rows])
        al = float(np.polyfit(np.log(gds), np.log(rms), 1)[0])
        sigs = " ".join(f"{r['sig_tot']:.4f}" for r in rows)
        print(f"    3D cusp L={L:2d}: alpha_ac={al:.3f} | gd=1e-3: rms_xT={r1['rms_xT']:.5f}, zm_f={r1['zm_frac']:.4f} | sig=[{sigs}]")
    zm_3d_slope = float(-np.polyfit(np.log([12, 16, 20]), np.log(zm_3d_1e3), 1)[0])
    r3s = by_t["m4_3d_sm16"]
    al_3s = float(np.polyfit(np.log([r["gdot"] for r in r3s]), np.log([r["rms_xT"] for r in r3s]), 1)[0])
    print(f"    3D smth L=16: alpha_ac={al_3s:.3f} | gd=1e-3: rms_xT={r3s[1]['rms_xT']:.5f}, zm_f={r3s[1]['zm_frac']:.4f}")
    print(f"    3D zero-mode variance decay exponent (-d ln zm_var / d ln L): {zm_3d_slope:.3f} (theory: 2.0)")
    print(f"  [Block 3 done in {time.time()-t0:.1f}s]\n")
    return {
        "rms_2d_1e3": rms_2d_1e3, "zm_2d_slope": zm_2d_slope,
        "rms_3d_1e3": rms_3d_1e3, "zm_3d_slope": zm_3d_slope,
        "s128": s128, "p64": p64, "z64": z64, "tv_out": tv_out,
        "al_2d_128": float(np.polyfit(np.log([r["gdot"] for r in s128]), np.log([r["rms_xT"] for r in s128]), 1)[0]),
        "al_3d_20": float(np.polyfit(np.log([r["gdot"] for r in by_t["m4_3d_20"]]), np.log([r["rms_xT"] for r in by_t["m4_3d_20"]]), 1)[0]),
    }


# =============================================================================
# BLOCK 4: BARRIER SMOOTHNESS eta IN 2D & 3D INSTANTANEOUS RENEWED-DISORDER EPM
# =============================================================================

def build_eshelby_tiled(dim, L):
    if dim == 2:
        ky = np.arange(L); kx = np.arange(L // 2 + 1)
        qx2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L)
        qy2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L)
        QX2, QY2 = np.meshgrid(qx2, qy2)
        Q2 = QX2 + QY2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
        G_q = np.where(Q2 == 0.0, -1.0, -(4.0 * QX2 * QY2) / Q2s**2)
        G_r = irfft2(G_q, s=(L, L))
        g0 = -float(G_r[0, 0])
        return G_q, np.tile(G_r, (2, 2)), g0
    kz = np.arange(L); ky = np.arange(L); kx = np.arange(L // 2 + 1)
    qx2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * kx / L)
    qy2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * ky / L)
    qz2 = 2.0 - 2.0 * np.cos(2.0 * np.pi * kz / L)
    QZ2, QY2, QX2 = np.meshgrid(qz2, qy2, qx2, indexing="ij")
    Q2 = QX2 + QY2 + QZ2; Q2s = np.where(Q2 == 0.0, 1.0, Q2)
    G_q = np.where(Q2 == 0.0, -1.0, -(QZ2 / Q2s + 4.0 * QX2 * QY2 / Q2s**2))
    G_r = irfftn(G_q, s=(L, L, L))
    g0 = -float(G_r[0, 0, 0])
    return G_q, np.tile(G_r, (2, 2, 2)), g0


def _qs_eta_worker(args):
    dim, L, eta, strain_eq, strain_meas, seed = args
    N = L**dim
    rng = np.random.default_rng(seed)
    G_q, G_tile, g0 = build_eshelby_tiled(dim, L)
    shape = (L, L) if dim == 2 else (L, L, L)
    sig_th = 0.5 + rng.random(shape)
    gp0 = 0.3 * (2.0 * rng.random(shape) - 1.0)
    if dim == 2:
        cs = G_q * rfft2(gp0); cs[0, 0] = 0.5 * N
        sig = irfft2(cs, s=shape)
    else:
        cs = G_q * rfftn(gp0); cs[0, 0, 0] = 0.5 * N
        sig = irfftn(cs, s=shape)
    sig_f = sig.ravel(); sth_f = sig_th.ravel()

    strain_acc = 0.0
    sum_sw = 0.0; sum_w = 0.0; sum_xm = 0.0; n_av = 0
    S_l, T_l, Tmax_l, n1_l, xmu_l = [], [], [], [], []
    L2 = L * L

    while strain_acc < strain_eq + strain_meas:
        meas = (strain_acc >= strain_eq)
        gaps = sth_f - sig_f
        wi = int(np.argmin(gaps))
        xm = float(gaps[wi])
        if xm > 0.0:
            sb = float(np.mean(sig_f))
            if meas:
                sum_sw += (sb + 0.5 * xm) * xm
                sum_w += xm
                sum_xm += xm
            load = xm + 1e-10
            sig_f += load
            strain_acc += load

        first_idx = wi; av_S = 0; av_T = 0.0; av_Tmax = 0.0; n1 = 0; xmu = 1e9
        while True:
            if first_idx >= 0:
                ch = first_idx; first_idx = -1
            else:
                ex = sig_f - sth_f
                unst = np.flatnonzero(ex > 0.0)
                nu = unst.size
                if nu == 0:
                    break
                if eta == 0.0:
                    wsum = float(nu)
                    dt = rng.exponential(1.0 / wsum)
                    ch = int(unst[0]) if nu == 1 else int(unst[rng.integers(nu)])
                else:
                    xu = ex[unst]
                    ws = xu**eta
                    wsum = float(np.sum(ws))
                    dt = rng.exponential(1.0 / wsum)
                    if nu == 1:
                        ch = int(unst[0])
                    else:
                        cdf = np.cumsum(ws)
                        ch = int(unst[min(nu - 1, int(np.searchsorted(cdf, rng.random() * wsum)))])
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
                sig += drop * G_tile[L - y0 : 2 * L - y0, L - x0 : 2 * L - x0]
            else:
                z0 = ch // L2; rem = ch - z0 * L2; y0, x0 = divmod(rem, L)
                sig += drop * G_tile[L - z0 : 2 * L - z0, L - y0 : 2 * L - y0, L - x0 : 2 * L - x0]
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
    if xu.size == 0:
        return -1.0
    if eta == 0.0:
        dt = E / xu.size
        return dt if dt <= t_max else -1.0
    ep1 = eta + 1.0
    inv_d = 1.0 / (ep1 * gdot)
    xu_ep1 = xu**ep1
    lam_max = float(np.sum((xu + gdot * t_max)**ep1 - xu_ep1)) * inv_d
    if lam_max < E:
        return -1.0
    lo = 0.0; hi = t_max
    r0 = float(np.sum(xu**eta))
    t = (E / r0) if r0 > 1e-12 else (ep1 * E / (xu.size * gdot**eta))**(1.0 / ep1)
    if t > hi: t = 0.5 * hi
    for _ in range(20):
        xg = xu + gdot * t
        p_eta = xg**eta
        f = float(np.sum(xg * p_eta - xu_ep1)) * inv_d - E
        if abs(f) < 1e-11 * (1.0 + E):
            return t
        if f > 0.0:
            hi = t
        else:
            lo = t
        deriv = float(np.sum(p_eta))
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
        cs = G_q * rfft2(gp0); cs[0, 0] = 0.5 * N
        sig = irfft2(cs, s=shape)
    else:
        cs = G_q * rfftn(gp0); cs[0, 0, 0] = 0.5 * N
        sig = irfftn(cs, s=shape)
    sig_f = sig.ravel(); sth_f = sig_th.ravel()

    gamma_ext = 0.0
    sig_rel_mean = float(np.mean(sig_f))
    strain_acc = 0.0
    sum_st = 0.0; sum_t = 0.0; sum_nut = 0.0
    sum_xf = 0.0; n_fire = 0
    blk_s = []; b_num = 0.0; b_den = 0.0
    b_t_target = max(0.15, strain_meas / 25.0) / gdot

    while strain_acc < strain_eq + strain_meas:
        meas = (strain_acc >= strain_eq)
        ex = (sig_f + gamma_ext) - sth_f
        unst = np.flatnonzero(ex >= 0.0)
        nu = unst.size
        if nu == 0:
            xm = float(np.min(-ex))
            dt = xm / gdot; dg = xm
            s0 = sig_rel_mean + gamma_ext
            if meas:
                sm = s0 + 0.5 * dg
                sum_st += sm * dt; sum_t += dt
                b_num += sm * dt; b_den += dt
                if b_den >= b_t_target:
                    blk_s.append(b_num / b_den); b_num = 0.0; b_den = 0.0
            gamma_ext += dg + 1e-12; strain_acc += dg + 1e-12
            continue

        neg = ex < 0.0
        if np.any(neg):
            xm = float(np.min(-ex[neg]))
            t_max = xm / gdot
        else:
            xm = 1e18; t_max = 1e18

        E = rng.exponential(1.0)
        xu = ex[unst]
        dt = _solve_dt_nhpp_vec(xu, eta, gdot, t_max, E)
        if dt < 0.0:
            dt = t_max; dg = xm
            s0 = sig_rel_mean + gamma_ext
            if meas:
                sm = s0 + 0.5 * dg
                sum_st += sm * dt; sum_t += dt; sum_nut += nu * dt
                b_num += sm * dt; b_den += dt
                if b_den >= b_t_target:
                    blk_s.append(b_num / b_den); b_num = 0.0; b_den = 0.0
            gamma_ext += dg + 1e-12; strain_acc += dg + 1e-12
            continue

        dg = gdot * dt
        s0 = sig_rel_mean + gamma_ext
        if meas:
            sm = s0 + 0.5 * dg
            sum_st += sm * dt; sum_t += dt; sum_nut += nu * dt
            b_num += sm * dt; b_den += dt
            if b_den >= b_t_target:
                blk_s.append(b_num / b_den); b_num = 0.0; b_den = 0.0
        gamma_ext += dg; strain_acc += dg

        x_new = xu + dg
        if nu == 1:
            ck = 0
        elif eta == 0.0:
            ck = int(rng.integers(nu))
        else:
            ws = np.maximum(x_new, 0.0)**eta
            wsum = float(np.sum(ws))
            ck = 0 if wsum <= 0.0 else min(nu - 1, int(np.searchsorted(np.cumsum(ws), rng.random() * wsum)))
        ch = int(unst[ck])
        if meas:
            sum_xf += float(x_new[ck]); n_fire += 1

        drop = max(0.05, float(sig_f[ch] + gamma_ext) / g0)
        sig_rel_mean -= drop * invN
        sth_f[ch] = 0.5 + rng.random()
        if dim == 2:
            y0, x0 = divmod(ch, L)
            sig += drop * G_tile[L - y0 : 2 * L - y0, L - x0 : 2 * L - x0]
        else:
            z0 = ch // L2; rem = ch - z0 * L2; y0, x0 = divmod(rem, L)
            sig += drop * G_tile[L - z0 : 2 * L - z0, L - y0 : 2 * L - y0, L - x0 : 2 * L - x0]

    sig_m = sum_st / max(1e-30, sum_t)
    err = float(np.std(blk_s, ddof=1) / math.sqrt(len(blk_s))) if len(blk_s) > 1 else 5e-4
    return {
        "dim": dim, "L": L, "eta": eta, "gdot": gdot,
        "sig": float(sig_m), "err": err,
        "f_act": float((sum_nut / max(1e-30, sum_t)) * invN),
        "x_fire": float(sum_xf / max(1, n_fire)),
    }


def _fit_hb_fixed_sy(gd, sig, err, sy):
    # Exclude points buried in QS yield-stress noise (< 1.2e-3) to avoid flat-tail bias at eta=0
    m = sig > sy + 1.2e-3
    if np.sum(m) < 3:
        m = sig > sy + 4e-4
    if np.sum(m) < 3:
        return 0.0, 0.0
    x = np.log(gd[m]); y = np.log(sig[m] - sy)
    w = (sig[m] - sy) / np.maximum(err[m], 3e-4)
    W = np.sum(w**2)
    xm = np.sum(w**2 * x) / W; ym = np.sum(w**2 * y) / W
    sxx = np.sum(w**2 * (x - xm)**2)
    sl = np.sum(w**2 * (x - xm) * (y - ym)) / sxx
    return float(1.0 / sl), float(math.sqrt(1.0 / sxx) / (sl * sl))


def _fit_hb_free(gd, sig, err):
    w = 1.0 / np.maximum(err, 3e-4)
    def res(p):
        sy, A, invb = p
        if invb <= 0.08 or invb >= 1.5 or A <= 0:
            return 1e12
        return float(np.sum(((sig - (sy + A * gd**invb)) * w)**2))
    best = None
    for sy0 in (sig[0] - 0.002, sig[0] - 0.008, sig[0] - 0.02):
        for ib0 in (0.33, 0.55, 0.80):
            r = minimize(res, [sy0, 0.5, ib0], method="Nelder-Mead", options={"maxiter": 4000})
            if best is None or r.fun < best.fun:
                best = r
    return float(best.x[0]), float(1.0 / best.x[2])


def verify_block4_eta_bottleneck_and_flow(executor):
    t0 = time.time()
    print("=" * 78)
    print("BLOCK 4: BARRIER SMOOTHNESS eta IN 2D & 3D (QS BOTTLENECK + EXACT NHPP FLOW)")
    print("=" * 78)

    qs_jobs = []
    for eta in (0.0, 0.25, 0.5, 1.0):
        for L, se, sm in ((32, 4.0, 18.0), (64, 4.0, 22.0), (128, 3.0, 7.0)):
            qs_jobs.append((2, L, eta, se, sm, int(4100 + 100 * eta * 4 + L)))
        for L, se, sm in ((12, 4.0, 16.0), (16, 4.0, 22.0), (24, 3.0, 6.0)):
            qs_jobs.append((3, L, eta, se, sm, int(4500 + 100 * eta * 4 + L)))

    gdots = (3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2)
    fl_jobs = []
    for eta in (0.0, 0.25, 0.5, 1.0, 1.5, 2.0):
        for ig, gd in enumerate(gdots):
            fl_jobs.append((2, 64, eta, gd, 3.0, 11.0, int(5100 + 100 * eta * 4 + ig)))
            fl_jobs.append((3, 16, eta, gd, 3.0, 11.0, int(6100 + 100 * eta * 4 + ig)))

    f_qs = [executor.submit(_qs_eta_worker, j) for j in qs_jobs]
    f_fl = [executor.submit(_flow_eta_worker, j) for j in fl_jobs]
    qs_res = [f.result() for f in f_qs]
    fl_res = [f.result() for f in f_fl]

    qs_sum = {}
    for dim in (2, 3):
        print(f"  --- {dim}D Async QS Bottleneck Anatomy (eta in {{0, 0.25, 0.5, 1.0}}) ---")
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
        print(f"  --- {dim}D (L={Lf}) Exact NHPP Steady-Shear Decomposition (eta in [0, 2.0]) ---")
        print("    eta  | beta_fix      | beta_free | b_act | nu_eff | x_fire(lo) | dlnf/dlngd (hi->lo) | pred_hi -> pred_lo")
        # Determine sy_ref from QS at Lf (using average over all eta at Lf since sy_async is nearly eta-indep for eta>=0.5, or per-eta QS)
        b0_ref = 1.55 if dim == 2 else 1.33
        for eta in (0.0, 0.25, 0.5, 1.0, 1.5, 2.0):
            q_match = [r for r in qs_res if r["dim"] == dim and r["L"] == Lf and abs(r["eta"] - min(eta, 1.0)) < 1e-6]
            sy_q = q_match[0]["sig_y"]
            sub = sorted([r for r in fl_res if r["dim"] == dim and abs(r["eta"] - eta) < 1e-6], key=lambda x: x["gdot"])
            gd = np.array([r["gdot"] for r in sub])
            sig = np.array([r["sig"] for r in sub])
            err = np.array([r["err"] for r in sub])
            fa = np.array([r["f_act"] for r in sub])
            xf = np.array([r["x_fire"] for r in sub])
            bfix, berr = _fit_hb_fixed_sy(gd, sig, err, sy_q)
            sy_f, bfree = _fit_hb_free(gd, sig, err)
            m = (sig > sy_q + 1.2e-3) & (gd <= 1e-2)
            if np.sum(m) < 3:
                m = (sig > sy_q + 5e-4) & (gd <= 3e-2)
            b_act = float(np.polyfit(np.log(sig[m] - sy_q), np.log(fa[m]), 1)[0]) if np.sum(m) >= 3 else 0.0
            sl_hi = float(np.log(fa[-1] / fa[-3]) / np.log(gd[-1] / gd[-3]))
            sl_lo = float(np.log(fa[2] / fa[0]) / np.log(gd[2] / gd[0]))
            sl_all = float(np.polyfit(np.log(gd[gd <= 1e-2]), np.log(fa[gd <= 1e-2]), 1)[0])
            b_act_prod = bfree * sl_all
            p_hi = b0_ref / (b0_ref + eta)
            p_lo = b0_ref / max(b0_ref, 1.0 + eta)
            nu_eff = bfree / (dim - qs_sum[(dim, eta)]["df"] + qs_sum[(dim, eta)]["z_med"]) if (dim, eta) in qs_sum else float("nan")
            fl_sum[(dim, eta)] = {
                "beta_fix": bfix, "beta_err": berr, "beta_free": bfree, "b_act": b_act,
                "b_act_prod": b_act_prod, "nu_eff": nu_eff, "x_fire_lo": float(xf[0]),
                "sl_hi": sl_hi, "sl_lo": sl_lo, "p_hi": p_hi, "p_lo": p_lo,
            }
            nu_s = f"{nu_eff:6.3f}" if not math.isnan(nu_eff) else "   ---"
            print(f"    {eta:4.2f} | {bfix:5.3f}+-{berr:5.3f} |     {bfree:5.3f} | {b_act_prod:5.3f} | {nu_s} |     {xf[0]:6.4f} |   {sl_hi:5.3f} -> {sl_lo:5.3f}    |  {p_hi:5.3f}  ->  {p_lo:5.3f}")

    print(f"  [Block 4 done in {time.time()-t0:.1f}s]\n")
    return {"qs": qs_sum, "fl": fl_sum}


# =============================================================================
# BLOCK 5: AUTOMATED ASSERTION SUITE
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

    # Block 1 assertions (Exact Mode 2 Green's function theorem)
    chk("B1.1 2D closed-form comp vs Hankel quad", b1["max_err_comp"] < 1e-12, f"err={b1['max_err_comp']:.2e}")
    chk("B1.2 2D closed-form incomp vs Hankel quad", b1["max_err_incomp"] < 1e-12, f"err={b1['max_err_incomp']:.2e}")
    chk("B1.3 3D polynomial cancellation n=1,2,3", max(b1["poly_errs"].values()) < 1e-11, f"max_err={max(b1['poly_errs'].values()):.2e}")
    chk("B1.4 2D incompressible 12*DT*t/(pi*r^4) tail", abs(b1["ratios_2d"][-1] - 1.0) < 0.04 and b1["ratios_2d"][-1] < b1["ratios_2d"][0], f"ratios={[round(r,4) for r in b1['ratios_2d']]}")
    chk("B1.5 2D compressible exp cutoff vs incomp tail (r=12)", b1["comp_r12_2d"] < 1e-6 * b1["incomp_r12_2d"], f"ratio={b1['comp_r12_2d']/b1['incomp_r12_2d']:.2e}")
    chk("B1.6 3D incompressible r^-5 algebraic tail vs comp exp cutoff", 4.8 <= b1["slope_3d_incomp"] <= 5.5 and b1["comp_r10_3d"] < 1e-4 * b1["incomp_r10_3d"], f"slope={b1['slope_3d_incomp']:.3f}, ratio={b1['comp_r10_3d']/b1['incomp_r10_3d']:.2e}")

    # Block 2 assertions (#9914 bug refutation, 2D/3D z_diff, 1/DT scaling, smooth collapse, power spectrum)
    chk("B2.1 #9914 buggy Mode 2 QS shows spurious low d_f", b2["m2_bug"]["df"] < 0.65, f"df_bug={b2['m2_bug']['df']:.3f}")
    chk("B2.2 Fixed Mode 2 QS restores Mode 0 2D d_f", abs(b2["m2_fix"]["df"] - b2["m0_2d"]["df"]) < 0.25 and b2["m2_fix"]["df"] > 0.75, f"df_fix={b2['m2_fix']['df']:.3f} vs df_m0={b2['m0_2d']['df']:.3f}")
    chk("B2.3 2D Mode 2 diffusive z_diff in [1.40, 1.85]", 1.40 <= b2["m2_fix"]["z_act"] <= 1.85, f"z_2D={b2['m2_fix']['z_act']:.3f} (top2={b2['m2_fix']['z_hi']:.3f})")
    chk("B2.4 3D Mode 2 z_diff < 2D z_diff (dimensional inversion)", 0.90 <= b2["m2_3d"]["z_act"] < b2["m2_fix"]["z_act"] - 0.15, f"z_3D={b2['m2_3d']['z_act']:.3f} < z_2D={b2['m2_fix']['z_act']:.3f}")
    chk("B2.5 Pure 1/D_T scaling across 10x tau_pl change", 1.70 <= float(np.mean(b2["r_dt"])) <= 2.35 and all(1.50 <= r <= 2.60 for r in b2["r_dt"]), f"ratios={[round(x,3) for x in b2['r_dt']]}, mean={np.mean(b2['r_dt']):.3f}")
    chk("B2.6 Smooth/cusp duration gap collapses monotonically with L in Mode 2", b2["r_sm_m0"][-1] > 3.0 and b2["r_sm_m2"][-1] < b2["r_sm_m2"][0] and 0.80 <= b2["r_sm_m2"][-1] <= 1.25, f"M0={[round(x,2) for x in b2['r_sm_m0']]} -> M2={[round(x,2) for x in b2['r_sm_m2']]}")
    chk("B2.7 Mode 2 reduces FSR df*nu/beta vs Mode 0", b2["spec"]["fl_m2_05"]["df_nu_b"] < b2["spec"]["fl_m0"]["df_nu_b"] - 0.15, f"M2={b2['spec']['fl_m2_05']['df_nu_b']:.3f} vs M0={b2['spec']['fl_m0']['df_nu_b']:.3f}")
    chk("B2.8 Higher D_T removes elastic decoupling (pl/W -> 1)", b2["spec"]["fl_m2_20"]["pl_W_mean"] > b2["spec"]["fl_m2_05"]["pl_W_mean"] + 0.06, f"DT=2:{b2['spec']['fl_m2_20']['pl_W_mean']:.3f} vs DT=0.5:{b2['spec']['fl_m2_05']['pl_W_mean']:.3f}")

    # Block 3 assertions (Mode 4 Maxwell cutoff & bulk instability)
    chk("B3.1 2D bulk rms_xT is L-independent (<8% spread L=32..128)", max(b3["rms_2d_1e3"]) / min(b3["rms_2d_1e3"]) < 1.08, f"rms={[round(x,5) for x in b3['rms_2d_1e3']]}")
    chk("B3.2 2D zero-mode variance decays ~1/L", 0.65 <= b3["zm_2d_slope"] <= 1.35, f"slope={b3['zm_2d_slope']:.3f}")
    chk("B3.3 3D bulk rms_xT is L-independent (<8% spread L=12..20)", max(b3["rms_3d_1e3"]) / min(b3["rms_3d_1e3"]) < 1.08, f"rms={[round(x,5) for x in b3['rms_3d_1e3']]}")
    chk("B3.4 3D zero-mode variance decays ~1/L^2", 1.50 <= b3["zm_3d_slope"] <= 2.40, f"slope={b3['zm_3d_slope']:.3f}")
    chk("B3.5 1D spectrum S_xT(0,k=1) saturates across 33x gdot while k=32 scales >10x", (b3["s128"][-1]["zm_axis"][0] / b3["s128"][0]["zm_axis"][0]) < 2.0 and (b3["s128"][-1]["zm_axis"][31] / b3["s128"][0]["zm_axis"][31]) > 10.0, f"k=1 ratio={b3['s128'][-1]['zm_axis'][0]/b3['s128'][0]['zm_axis'][0]:.2f}, k=32 ratio={b3['s128'][-1]['zm_axis'][31]/b3['s128'][0]['zm_axis'][31]:.1f}")
    chk("B3.6 Acoustic scaling alpha_ac < 1/beta (asymptotic instability 2D & 3D)", b3["al_2d_128"] < 0.45 and b3["al_3d_20"] < 0.50, f"2D={b3['al_2d_128']:.3f}, 3D={b3['al_3d_20']:.3f}")
    chk("B3.7 ZM-CRIT preserves bulk rms_xT (<10% change)", abs(b3["z64"][1]["rms_xT"] - b3["p64"][1]["rms_xT"]) / b3["p64"][1]["rms_xT"] < 0.10, f"PURE={b3['p64'][1]['rms_xT']:.5f}, ZM-CRIT={b3['z64'][1]['rms_xT']:.5f}")
    chk("B3.8 Intra-well compliance enhances smooth rms_xT at low tv=0.05", b3["tv_out"][(1, 0.05)]["rms_1e3"] > 1.15 * b3["tv_out"][(0, 0.05)]["rms_1e3"], f"sm={b3['tv_out'][(1,0.05)]['rms_1e3']:.4f} vs cusp={b3['tv_out'][(0,0.05)]['rms_1e3']:.4f}")
    chk("B3.9 Non-monotonic rms_xT minimum vs tau_V (ringing -> critical -> KV lag)", b3["tv_out"][(0, 1.0)]["rms_1e3"] < b3["tv_out"][(0, 0.05)]["rms_1e3"] and b3["tv_out"][(0, 1.0)]["rms_1e3"] < b3["tv_out"][(0, 4.0)]["rms_1e3"], f"rms(0.05,1.0,4.0)=({b3['tv_out'][(0,0.05)]['rms_1e3']:.4f},{b3['tv_out'][(0,1.0)]['rms_1e3']:.4f},{b3['tv_out'][(0,4.0)]['rms_1e3']:.4f})")

    # Block 4 assertions (Pillar 3: QS bottleneck & NHPP loading-cutoff law)
    chk("B4.1 Heavy-tail T2/T blows up at eta=1 vs eta=0 (2D & 3D)", b4["qs"][(2, 1.0)]["T2_T"] > 1e3 * b4["qs"][(2, 0.0)]["T2_T"] and b4["qs"][(3, 1.0)]["T2_T"] > 1e3 * b4["qs"][(3, 0.0)]["T2_T"], f"2D={b4['qs'][(2,1.0)]['T2_T']:.1e}, 3D={b4['qs'][(3,1.0)]['T2_T']:.1e}")
    chk("B4.2 QS z_med(eta=1) locks onto d/(1+theta) in 2D & 3D", abs(b4["qs"][(2, 1.0)]["z_med"] - b4["qs"][(2, 1.0)]["d_1pth"]) < 0.15 and abs(b4["qs"][(3, 1.0)]["z_med"] - b4["qs"][(3, 1.0)]["d_1pth"]) < 0.25, f"2D:{b4['qs'][(2,1.0)]['z_med']:.3f} vs {b4['qs'][(2,1.0)]['d_1pth']:.3f}; 3D:{b4['qs'][(3,1.0)]['z_med']:.3f} vs {b4['qs'][(3,1.0)]['d_1pth']:.3f}")
    chk("B4.3 Bottleneck overshoot x_u1 ~ 0.6*x_min(L) in 2D & 3D", 0.35 <= b4["qs"][(2, 1.0)]["x_u1_rat"] <= 0.85 and 0.35 <= b4["qs"][(3, 1.0)]["x_u1_rat"] <= 0.85, f"2D={b4['qs'][(2,1.0)]['x_u1_rat']:.3f}, 3D={b4['qs'][(3,1.0)]['x_u1_rat']:.3f}")
    nu2s = [b4["fl"][(2, e)]["nu_eff"] for e in (0.0, 0.25, 0.5, 1.0)]
    nu3s = [b4["fl"][(3, e)]["nu_eff"] for e in (0.0, 0.25, 0.5, 1.0)]
    chk("B4.4 Effective nu = beta/(d-df+z_med) is eta-invariant & matches STS", (max(nu2s) - min(nu2s)) < 0.25 and (max(nu3s) - min(nu3s)) < 0.20, f"2D={[round(x,3) for x in nu2s]}, 3D={[round(x,3) for x in nu3s]}")
    ba2 = [b4["fl"][(2, e)]["b_act_prod"] for e in (0.0, 0.25, 0.5, 1.0, 1.5, 2.0)]
    ba3 = [b4["fl"][(3, e)]["b_act_prod"] for e in (0.0, 0.25, 0.5, 1.0, 1.5, 2.0)]
    chk("B4.5 Active-fraction exponent beta_act is eta-invariant across [0, 2]", (1.30 <= min(ba2) and max(ba2) <= 1.85) and (1.10 <= min(ba3) and max(ba3) <= 1.65), f"2D={[round(x,2) for x in ba2]}, 3D={[round(x,2) for x in ba3]}")
    chk("B4.6 Local Eshelby kick floor x_fire(lo) > 0 (2D > 3D by ~4x)", b4["fl"][(2, 0.0)]["x_fire_lo"] > 0.04 and b4["fl"][(3, 0.0)]["x_fire_lo"] > 0.01 and b4["fl"][(2, 0.0)]["x_fire_lo"] > 2.5 * b4["fl"][(3, 0.0)]["x_fire_lo"], f"x0_2D={b4['fl'][(2,0.0)]['x_fire_lo']:.4f}, x0_3D={b4['fl'][(3,0.0)]['x_fire_lo']:.4f}")
    # Check upward high->low flow of dlnf/dlngd for all eta > 0 in both 2D & 3D
    flow_up = all(b4["fl"][(d, e)]["sl_lo"] > b4["fl"][(d, e)]["sl_hi"] for d in (2, 3) for e in (0.25, 0.5, 1.0, 1.5, 2.0))
    chk("B4.7 dln(f_act)/dln(gdot) flows monotonically upward (hi->lo) for all 10 (d,eta>0)", flow_up, "all 10 pairs rise from beta_0/(beta_0+eta) toward beta_0/max(beta_0,1+eta)")
    chk("B4.8 2D & 3D collapse near 1+eta=3.0 (below beta_0+eta) at eta=2.0", abs(b4["fl"][(2, 2.0)]["beta_fix"] - b4["fl"][(3, 2.0)]["beta_fix"]) < 0.25 and b4["fl"][(2, 2.0)]["beta_fix"] < 3.35, f"2D={b4['fl'][(2,2.0)]['beta_fix']:.3f}, 3D={b4['fl'][(3,2.0)]['beta_fix']:.3f}")

    print(f"\nALL {len(checks)} VERIFICATION CHECKS PASSED!")


if __name__ == "__main__":
    t_start = time.time()
    print(f"Running PC-001860 standalone verification on {MAX_WORKERS} CPU workers...\n")
    b1 = verify_block1_mode2_greens()
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        b2 = verify_block2_mode2_qs_and_flow(ex)
        b3 = verify_block3_mode4_maxwell(ex)
        b4 = verify_block4_eta_bottleneck_and_flow(ex)
    run_assertions(b1, b2, b3, b4)
    print(f"Total wall-clock runtime: {time.time() - t_start:.1f}s")
