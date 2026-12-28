#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000744:
"Coexisting energy and enstrophy cascades in two-dimensional quantum turbulence"

Self-contained, offline, uses Python 3 stdlib + numpy + scipy ONLY.
Reproduces every analytical identity, numerical simulation result, budget closure,
Challenge #4548 diagnostic, convergence test, breakdown test, and literature audit in SOLUTION.md.
"""
import os
# Prevent OpenBLAS/OMP from spawning 256 idle spin-wait threads per worker process
for _env in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import fft
from scipy.special import j1


# =============================================================================
# Core periodic 2D GPE utilities (dimensionless Bradley-Anderson / Reeves units:
# hbar = m = n0 = g = c = xi = 1, circulation quantum kappa = 2*pi, Lambda = 1/xi = 1)
# =============================================================================

def make_grid(N, L):
    dx = L / N
    k1d = 2.0 * np.pi * fft.fftfreq(N, d=dx)
    KX, KY = np.meshgrid(k1d, k1d, indexing='ij')
    K2 = KX**2 + KY**2
    K = np.sqrt(K2)
    dk = 2.0 * np.pi / L
    kshell = np.rint(K / dk).astype(np.int32)
    return dx, dk, KX, KY, K2, K, kshell


def grad_fd4_fast(psi, inv12dx):
    """Zero-roll 4th-order periodic centered finite-difference gradient."""
    N = psi.shape[0]
    px = np.empty_like(psi)
    py = np.empty_like(psi)
    c8 = psi.real.dtype.type(8.0)
    c = psi.real.dtype.type(inv12dx)
    px[2:N-2, :] = (-psi[4:N, :] + c8 * psi[3:N-1, :] - c8 * psi[1:N-3, :] + psi[0:N-4, :]) * c
    px[0, :]     = (-psi[2, :]   + c8 * psi[1, :]     - c8 * psi[N-1, :]   + psi[N-2, :])   * c
    px[1, :]     = (-psi[3, :]   + c8 * psi[2, :]     - c8 * psi[0, :]     + psi[N-1, :])   * c
    px[N-2, :]   = (-psi[0, :]   + c8 * psi[N-1, :]   - c8 * psi[N-3, :]   + psi[N-4, :])   * c
    px[N-1, :]   = (-psi[1, :]   + c8 * psi[0, :]     - c8 * psi[N-2, :]   + psi[N-3, :])   * c
    py[:, 2:N-2] = (-psi[:, 4:N] + c8 * psi[:, 3:N-1] - c8 * psi[:, 1:N-3] + psi[:, 0:N-4]) * c
    py[:, 0]     = (-psi[:, 2]   + c8 * psi[:, 1]     - c8 * psi[:, N-1]   + psi[:, N-2])   * c
    py[:, 1]     = (-psi[:, 3]   + c8 * psi[:, 2]     - c8 * psi[:, 0]     + psi[:, N-1])   * c
    py[:, N-2]   = (-psi[:, 0]   + c8 * psi[:, N-1]   - c8 * psi[:, N-3]   + psi[:, N-4])   * c
    py[:, N-1]   = (-psi[:, 1]   + c8 * psi[:, 0]     - c8 * psi[:, N-2]   + psi[:, N-3])   * c
    return px, py


def count_vortices(psi):
    """Exact plaquette 2*pi phase-winding vortex counter."""
    ang = np.angle(psi.astype(np.complex128, copy=False))
    def wrap(d):
        return (d + np.pi) % (2.0 * np.pi) - np.pi
    a_x = np.roll(ang, -1, axis=0)
    a_xy = np.roll(a_x, -1, axis=1)
    a_y = np.roll(ang, -1, axis=1)
    wind = np.rint((wrap(a_x - ang) + wrap(a_xy - a_x) + wrap(a_y - a_xy) + wrap(ang - a_y)) / (2.0 * np.pi)).astype(np.int32)
    return int(np.sum(wind > 0)), int(np.sum(wind < 0))


def upsample_k(arr, pad_factor, workers=2):
    arr64 = arr.astype(np.float64 if np.isrealobj(arr) else np.complex128, copy=False)
    if pad_factor == 1:
        return arr64
    N0 = arr64.shape[0]
    N = N0 * pad_factor
    ah = fft.fft2(arr64, workers=workers)
    ph = np.zeros((N, N), dtype=np.complex128)
    h = N0 // 2
    ph[:h, :h] = ah[:h, :h]
    ph[:h, -h:] = ah[:h, -h:]
    ph[-h:, :h] = ah[-h:, :h]
    ph[-h:, -h:] = ah[-h:, -h:]
    out = fft.ifft2(ph, workers=workers) * (pad_factor ** 2)
    return out.real if np.isrealobj(arr64) else out


def place_periodic_vortices(X, Y, L, positions, charges, xi=1.0):
    """Exact periodic multi-vortex wavefunction on [0, L)^2 via Jacobi theta_1."""
    assert sum(charges) == 0
    q_th = np.exp(-np.pi)
    coeffs = [2.0 * ((-1.0) ** m) * (q_th ** ((m + 0.5) ** 2)) for m in range(5)]
    def theta1(z):
        res = np.zeros_like(z, dtype=np.complex128)
        for m, c in enumerate(coeffs):
            res += c * np.sin((2 * m + 1) * z)
        return res

    Z = (np.pi / L) * (X + 1j * Y)
    lam_core = 0.8249
    b = xi / lam_core
    amp = np.ones_like(X, dtype=np.float64)
    psi_phase = np.ones_like(X, dtype=np.complex128)
    dipole_x = 0.0
    for (xv, yv), ch in zip(positions, charges):
        dx = (X - xv + 0.5 * L) % L - 0.5 * L
        dy = (Y - yv + 0.5 * L) % L - 0.5 * L
        r = np.hypot(dx, dy)
        amp *= r / np.sqrt(r**2 + b**2)
        zv = (np.pi / L) * (xv + 1j * yv)
        th = theta1(Z - zv)
        th_unit = th / np.maximum(np.abs(th), 1e-30)
        psi_phase *= th_unit if ch > 0 else np.conj(th_unit)
        dipole_x += ch * xv
    psi_phase *= np.exp(-1j * (2.0 * np.pi * dipole_x / (L * L)) * Y)
    return amp * psi_phase


def make_narrow_shell_velocity(N, KX, KY, K, dk, n_f, v_rms, rng, width=0.6, workers=2):
    """Fast divergence-free narrow-shell random velocity via real irfft2."""
    nh = N // 2 + 1
    KXr = KX[:, :nh]
    KYr = KY[:, :nh]
    Kr = K[:, :nh]
    mask = (Kr >= (n_f - width) * dk) & (Kr <= (n_f + width) * dk)
    sh = np.zeros((N, nh), dtype=np.complex128)
    idx = np.nonzero(mask)
    sh[idx] = rng.standard_normal(len(idx[0])) + 1j * rng.standard_normal(len(idx[0]))
    # Enforce exact Hermitian symmetry on ky = 0 column
    sh[N//2 + 1:, 0] = np.conj(sh[1:N//2, 0][::-1])
    sh[0, 0] = sh[0, 0].real
    sh[N//2, 0] = sh[N//2, 0].real
    vx = fft.irfft2((1j * KYr * sh).astype(np.complex64), s=(N, N), workers=workers).astype(np.float64)
    vy = fft.irfft2((-1j * KXr * sh).astype(np.complex64), s=(N, N), workers=workers).astype(np.float64)
    cur = np.sqrt(np.mean(vx**2 + vy**2))
    if cur > 0:
        vx *= v_rms / cur
        vy *= v_rms / cur
    return vx, vy


def imprint_reeves_vortices(N, L, KX, KY, K2, K, dk, n_f, M_target, rng, argl_steps=45, dt_argl=0.12, workers=2):
    """
    Reeves-style narrow-shell rejection-sampled 100%-polarized vortex configuration
    with exact Jacobi theta_1 periodic phase + brief ARGL healing.
    """
    vx_t, vy_t = make_narrow_shell_velocity(N, KX, KY, K, dk, n_f, M_target, rng, width=0.6, workers=workers)
    omega_t = fft.ifft2(1j * KX * fft.fft2(vy_t, workers=workers) - 1j * KY * fft.fft2(vx_t, workers=workers),
                        workers=workers).real
    dx = L / N
    omega_pos = np.maximum(omega_t, 0.0)
    omega_neg = np.maximum(-omega_t, 0.0)
    N_half = max(int(np.rint(np.sum(omega_pos) * dx * dx / (2.0 * np.pi))), 10)

    p_pos = (omega_pos / np.sum(omega_pos)).ravel()
    p_neg = (omega_neg / np.sum(omega_neg)).ravel()
    idx_pos = rng.choice(N * N, size=N_half, replace=True, p=p_pos)
    idx_neg = rng.choice(N * N, size=N_half, replace=True, p=p_neg)
    xp = ((idx_pos // N) + rng.random(N_half)) * dx
    yp = ((idx_pos % N) + rng.random(N_half)) * dx
    xn = ((idx_neg // N) + rng.random(N_half)) * dx
    yn = ((idx_neg % N) + rng.random(N_half)) * dx

    Nc = min(256, N)
    xc = np.arange(Nc) * (L / Nc)
    Xc, Yc = np.meshgrid(xc, xc, indexing='ij')
    Zc = ((np.pi / L) * (Xc + 1j * Yc)).astype(np.complex64)
    q_th = np.exp(-np.pi)
    c0 = np.float32(2.0 * (q_th ** 0.25))
    c1 = np.float32(-2.0 * (q_th ** 2.25))
    c2 = np.float32(2.0 * (q_th ** 6.25))
    c3 = np.float32(3.0)
    c5 = np.float32(5.0)

    def theta1_fast(z):
        return c0 * np.sin(z) + c1 * np.sin(c3 * z) + c2 * np.sin(c5 * z)

    phase_c = np.zeros((Nc, Nc), dtype=np.float64)
    for s in range(0, N_half, 64):
        e = min(s + 64, N_half)
        zp = ((np.pi / L) * (xp[s:e] + 1j * yp[s:e])).astype(np.complex64)
        zn = ((np.pi / L) * (xn[s:e] + 1j * yn[s:e])).astype(np.complex64)
        thp = theta1_fast(Zc[:, :, None] - zp[None, None, :])
        thn = theta1_fast(Zc[:, :, None] - zn[None, None, :])
        phase_c += np.sum(np.angle(thp * np.conj(thn)), axis=2, dtype=np.float64)

    dipole_x = float(np.sum(xp) - np.sum(xn))
    phase_c -= (2.0 * np.pi * dipole_x / (L * L)) * Yc
    psi_c = np.exp(1j * phase_c)

    if Nc < N:
        psi_ch = fft.fft2(psi_c, workers=workers)
        psi_h = np.zeros((N, N), dtype=np.complex128)
        h = Nc // 2
        psi_h[:h, :h] = psi_ch[:h, :h]
        psi_h[:h, -h:] = psi_ch[:h, -h:]
        psi_h[-h:, :h] = psi_ch[-h:, :h]
        psi_h[-h:, -h:] = psi_ch[-h:, -h:]
        psi = (fft.ifft2(psi_h, workers=workers) * ((N / Nc) ** 2)).astype(np.complex64)
    else:
        psi = psi_c.astype(np.complex64)

    v2_t = vx_t**2 + vy_t**2
    v2_mean = float(np.mean(v2_t))
    a_f = np.maximum(1.0 + 0.5 * (v2_mean - v2_t), 0.15).astype(np.float32)
    exp_f = np.exp(-2.0 * a_f * dt_argl).astype(np.float32)
    vx_f = vx_t.astype(np.float32)
    vy_f = vy_t.astype(np.float32)
    lin_half = np.exp(-0.25 * K2 * dt_argl).astype(np.complex64)
    inv12dx = 1.0 / (12.0 * dx)
    dt_c = np.complex64(-1j * dt_argl)
    dt_h = np.complex64(-0.5j * dt_argl)
    ceps = np.float32(1e-20)
    for _ in range(argl_steps):
        psi = fft.ifft2(lin_half * fft.fft2(psi, workers=workers, overwrite_x=True), workers=workers, overwrite_x=True)
        px, py = grad_fd4_fast(psi, inv12dx)
        psi_m = psi + dt_h * (vx_f * px + vy_f * py)
        px_m, py_m = grad_fd4_fast(psi_m, inv12dx)
        psi += dt_c * (vx_f * px_m + vy_f * py_m)
        n0 = psi.real * psi.real + psi.imag * psi.imag
        psi *= np.sqrt(a_f / np.maximum(n0 + (a_f - n0) * exp_f, ceps))
        psi = fft.ifft2(lin_half * fft.fft2(psi, workers=workers, overwrite_x=True), workers=workers, overwrite_x=True)
    return psi.astype(np.complex128)


def compute_padded_budget(psi, L, dk, gamma=0.0, vfx=None, vfy=None,
                          virx=None, viry=None, Vpot=None, Lambda=1.0, pad=2, workers=2):
    """
    Exact double-precision resolved energy and enstrophy budgets on Fourier-upsampled grid
    (pad=2 eliminates non-polynomial core-division aliasing in w = Im(psi* grad psi)/|psi|).
    Normalized per unit area: E^i(Lambda) = 0.5 <|u|^2>, Z(Lambda) = 0.5 <zeta^2>.
    """
    N0 = psi.shape[0]
    psi_p  = upsample_k(psi, pad, workers=workers)
    vfx_p  = upsample_k(vfx, pad, workers=workers)  if vfx  is not None else None
    vfy_p  = upsample_k(vfy, pad, workers=workers)  if vfy  is not None else None
    virx_p = upsample_k(virx, pad, workers=workers) if virx is not None else None
    viry_p = upsample_k(viry, pad, workers=workers) if viry is not None else None
    V_p    = upsample_k(Vpot, pad, workers=workers) if Vpot is not None else None
    N = N0 * pad

    dx = L / N
    k1d = 2.0 * np.pi * fft.fftfreq(N, d=dx)
    KX, KY = np.meshgrid(k1d, k1d, indexing='ij')
    K2 = KX**2 + KY**2
    K = np.sqrt(K2)
    kshell = np.rint(K / dk).astype(np.int32)
    invK2 = np.where(K2 > 0, 1.0 / np.where(K2 > 0, K2, 1.0), 0.0)
    maskL = (K <= Lambda) & (K > 0)
    norm = 1.0 / (N**4)

    psih = fft.fft2(psi_p, workers=workers)
    px = fft.ifft2(1j * KX * psih, workers=workers)
    py = fft.ifft2(1j * KY * psih, workers=workers)
    ap = np.abs(psi_p)
    inv = np.where(ap > 1e-12, 1.0 / np.maximum(ap, 1e-12), 0.0)
    jx = np.imag(np.conj(psi_p) * px)
    jy = np.imag(np.conj(psi_p) * py)
    wx, wy = jx * inv, jy * inv

    wxh = fft.fft2(wx, workers=workers)
    wyh = fft.fft2(wy, workers=workers)
    kd = KX * wxh + KY * wyh
    wsxh = wxh - KX * kd * invK2
    wsyh = wyh - KY * kd * invK2
    wcxh, wcyh = wxh - wsxh, wyh - wsyh

    uxh = np.where(maskL, wsxh, 0.0)
    uyh = np.where(maskL, wsyh, 0.0)
    ux = fft.ifft2(uxh, workers=workers).real
    uy = fft.ifft2(uyh, workers=workers).real
    wLxh = np.where(maskL, wxh, 0.0)
    wLyh = np.where(maskL, wyh, 0.0)
    wLx = fft.ifft2(wLxh, workers=workers).real
    wLy = fft.ifft2(wLyh, workers=workers).real

    def T_adv_hat(ax, ay, axh, ayh):
        axx = fft.ifft2(1j * KX * axh, workers=workers).real
        axy = fft.ifft2(1j * KY * axh, workers=workers).real
        ayx = fft.ifft2(1j * KX * ayh, workers=workers).real
        ayy = fft.ifft2(1j * KY * ayh, workers=workers).real
        diva = axx + ayy
        return (fft.fft2(-(ax * axx + ay * axy) - 0.5 * ax * diva, workers=workers),
                fft.fft2(-(ax * ayx + ay * ayy) - 0.5 * ay * diva, workers=workers))

    def projL_sol(fxh, fyh):
        kdf = KX * fxh + KY * fyh
        return (np.where(maskL, fxh - KX * kdf * invK2, 0.0),
                np.where(maskL, fyh - KY * kdf * invK2, 0.0))

    Au_raw_xh, Au_raw_yh = T_adv_hat(ux, uy, uxh, uyh)
    Auxh, Auyh = projL_sol(Au_raw_xh, Au_raw_yh)
    TwL_xh, TwL_yh = T_adv_hat(wLx, wLy, wLxh, wLyh)
    Ru_comp_xh, Ru_comp_yh = projL_sol(TwL_xh - Au_raw_xh, TwL_yh - Au_raw_yh)

    def dtw_hat(dt_psi):
        dt_psih = fft.fft2(dt_psi, workers=workers)
        dt_px = fft.ifft2(1j * KX * dt_psih, workers=workers)
        dt_py = fft.ifft2(1j * KY * dt_psih, workers=workers)
        dt_jx = np.imag(np.conj(dt_psi) * px + np.conj(psi_p) * dt_px)
        dt_jy = np.imag(np.conj(dt_psi) * py + np.conj(psi_p) * dt_py)
        dt_abs = np.real(np.conj(psi_p) * dt_psi) * inv
        return (fft.fft2(dt_jx * inv - jx * dt_abs * (inv**2), workers=workers),
                fft.fft2(dt_jy * inv - jy * dt_abs * (inv**2), workers=workers))

    H_GP_psi = fft.ifft2(0.5 * K2 * psih, workers=workers) + (ap**2 - 1.0) * psi_p
    dtw_cons_xh, dtw_cons_yh = dtw_hat(-1j * H_GP_psi)
    Ru_uvcore_xh, Ru_uvcore_yh = projL_sol(dtw_cons_xh - TwL_xh, dtw_cons_yh - TwL_yh)
    Ru_baro_xh, Ru_baro_yh = projL_sol(*dtw_hat(-1j * (ap**2 - 1.0) * psi_p))
    Ru_damp_xh, Ru_damp_yh = projL_sol(*dtw_hat(-gamma * H_GP_psi)) if gamma > 0 else (np.zeros_like(uxh), np.zeros_like(uyh))

    if gamma > 0 and vfx_p is not None:
        vf2 = vfx_p**2 + vfy_p**2
        dt_f = -1j * gamma * (vfx_p * px + vfy_p * py) - 0.5 * gamma * (vf2 - np.mean(vf2)) * psi_p
        Ru_frc_xh, Ru_frc_yh = projL_sol(*dtw_hat(dt_f))
    elif V_p is not None:
        Ru_frc_xh, Ru_frc_yh = projL_sol(*dtw_hat(-1j * V_p * psi_p))
    else:
        Ru_frc_xh = Ru_frc_yh = np.zeros_like(uxh)

    if gamma > 0 and virx_p is not None:
        vir2 = virx_p**2 + viry_p**2
        cross = (vfx_p * virx_p + vfy_p * viry_p) if vfx_p is not None else np.zeros_like(vir2)
        dt_ir = -1j * gamma * (virx_p * px + viry_p * py) - gamma * (0.5 * (vir2 - np.mean(vir2)) + (cross - np.mean(cross))) * psi_p
        Ru_ir_xh, Ru_ir_yh = projL_sol(*dtw_hat(dt_ir))
    else:
        Ru_ir_xh = Ru_ir_yh = np.zeros_like(uxh)

    nmax = int(np.floor(Lambda / dk)) + 1
    def ssum(arr):
        return np.bincount(kshell.ravel(), weights=arr.ravel(), minlength=nmax+2)[1:nmax+1]
    def cum_EZ(fxh, fyh):
        tE = np.real(np.conj(uxh) * fxh + np.conj(uyh) * fyh) * norm
        return np.cumsum(ssum(tE)), np.cumsum(ssum(K2 * tE))

    ek_i = 0.5 * (np.abs(wsxh)**2 + np.abs(wsyh)**2) * norm
    ek_c = 0.5 * (np.abs(wcxh)**2 + np.abs(wcyh)**2) * norm
    Ei = ssum(ek_i) / dk
    neg_PiE, neg_PiZ = cum_EZ(Auxh, Auyh)
    RE_cmp, RZ_cmp = cum_EZ(Ru_comp_xh, Ru_comp_yh)
    RE_uvc, RZ_uvc = cum_EZ(Ru_uvcore_xh, Ru_uvcore_yh)
    RE_dmp, RZ_dmp = cum_EZ(Ru_damp_xh, Ru_damp_yh)
    RE_frc, RZ_frc = cum_EZ(Ru_frc_xh, Ru_frc_yh)
    RE_ir,  RZ_ir  = cum_EZ(Ru_ir_xh, Ru_ir_yh)
    RE_baro, RZ_baro = cum_EZ(Ru_baro_xh, Ru_baro_yh)

    Ei_tot = 0.5 * np.mean(ux**2 + uy**2)
    Ec_tot = float(np.sum(ek_c))
    npos, nneg = count_vortices(psi)
    return {
        'Ei': Ei, 'Pi_E': -neg_PiE, 'Pi_Z': -neg_PiZ,
        'RE_cmp': RE_cmp, 'RZ_cmp': RZ_cmp,
        'RE_uvc': RE_uvc, 'RZ_uvc': RZ_uvc,
        'RE_dmp': RE_dmp, 'RZ_dmp': RZ_dmp,
        'RE_frc': RE_frc, 'RZ_frc': RZ_frc,
        'RE_ir': RE_ir, 'RZ_ir': RZ_ir,
        'RZ_baro': RZ_baro,
        'M': np.sqrt(2.0 * Ei_tot), 'Ec_ratio': Ec_tot / max(Ei_tot, 1e-30),
        'Nv': npos + nneg, 'mean_n': float(np.mean(ap**2))
    }


# =============================================================================
# MODULE 1: Exact PDE Identities, Dynamic Budget Closure, Core-Padding Convergence,
#           and Direct Challenge #4548 Verification (Static + Dynamic Strain)
# =============================================================================

def verify_module_1():
    print("=" * 100)
    print("MODULE 1: Exact GPE Resolved Vorticity/Energy Budget Closure, Padding Convergence & Challenge #4548")
    print("=" * 100)
    t0 = time.perf_counter()

    N, L, xi = 256, 64.0, 1.0
    Lambda = 1.0 / xi
    dx, dk, KX, KY, K2, K, _ = make_grid(N, L)
    x = np.arange(N) * dx
    X, Y = np.meshgrid(x, x, indexing='ij')
    dA = dx * dx
    invK2 = np.where(K2 > 0, 1.0 / np.where(K2 > 0, K2, 1.0), 0.0)

    def proj_sol(fx, fy):
        fxh, fyh = fft.fft2(fx), fft.fft2(fy)
        kd = KX * fxh + KY * fyh
        return fft.ifft2(fxh - KX * kd * invK2).real, fft.ifft2(fyh - KY * kd * invK2).real

    def lp(f, Kcut):
        return fft.ifft2(np.where(K <= Kcut, fft.fft2(f), 0.0)).real

    def grad_sp(f):
        fh = fft.fft2(f)
        return fft.ifft2(1j * KX * fh).real, fft.ifft2(1j * KY * fh).real

    def curl_sp(fx, fy):
        return fft.ifft2(1j * KX * fft.fft2(fy) - 1j * KY * fft.fft2(fx)).real

    def compute_w(ps):
        psh = fft.fft2(ps)
        px, py = fft.ifft2(1j * KX * psh), fft.ifft2(1j * KY * psh)
        ap = np.abs(ps)
        inv = np.where(ap > 1e-30, 1.0 / np.maximum(ap, 1e-30), 0.0)
        return np.imag(np.conj(ps) * px) * inv, np.imag(np.conj(ps) * py) * inv

    def dt_w(ps, dt_ps):
        psh, dt_psh = fft.fft2(ps), fft.fft2(dt_ps)
        px, py = fft.ifft2(1j * KX * psh), fft.ifft2(1j * KY * psh)
        dpx, dpy = fft.ifft2(1j * KX * dt_psh), fft.ifft2(1j * KY * dt_psh)
        ap = np.abs(ps)
        inv = np.where(ap > 1e-30, 1.0 / np.maximum(ap, 1e-30), 0.0)
        jx, jy = np.imag(np.conj(ps) * px), np.imag(np.conj(ps) * py)
        djx = np.imag(np.conj(dt_ps) * px + np.conj(ps) * dpx)
        djy = np.imag(np.conj(dt_ps) * py + np.conj(ps) * dpy)
        dap = np.real(np.conj(ps) * dt_ps) * inv
        return djx * inv - jx * dap * (inv**2), djy * inv - jy * dap * (inv**2)

    pos = [(16.13, 32.27), (24.41, 32.19), (45.37, 18.63), (48.21, 44.79), (12.83, 14.17), (52.09, 51.31)]
    psi = place_periodic_vortices(X, Y, L, pos, [+1, -1, +1, -1, +1, -1], xi=xi)
    psi = psi * (1.0 + 0.08 * np.cos(2 * np.pi * (2 * X + Y) / L)) * np.exp(0.12j * np.sin(2 * np.pi * (X - 2 * Y) / L))
    V = 0.05 * np.cos(2 * np.pi * 2 * X / L) * np.sin(2 * np.pi * 3 * Y / L)
    gamma = 0.01
    sf = 0.03 * np.sin(2 * np.pi * (2 * X + 2 * Y) / L)
    vfx = fft.ifft2(1j * KY * fft.fft2(sf)).real
    vfy = fft.ifft2(-1j * KX * fft.fft2(sf)).real
    vf2 = vfx**2 + vfy**2

    def gpe_rhs_split(ps):
        psh = fft.fft2(ps)
        Hgp = fft.ifft2(0.5 * K2 * psh) + (np.abs(ps)**2 - 1.0) * ps
        px, py = fft.ifft2(1j * KX * psh), fft.ifft2(1j * KY * psh)
        dt_cons = -1j * Hgp
        dt_pot  = -1j * V * ps
        dt_dmp  = -gamma * Hgp
        dt_frc  = -1j * gamma * (vfx * px + vfy * py) - 0.5 * gamma * (vf2 - np.mean(vf2)) * ps
        return dt_cons, dt_pot, dt_dmp, dt_frc

    dt_cons, dt_pot, dt_dmp, dt_frc = gpe_rhs_split(psi)
    dt_tot = dt_cons + dt_pot + dt_dmp + dt_frc
    dtw_tot = dt_w(psi, dt_tot)
    dtw_c, dtw_p, dtw_d, dtw_f = dt_w(psi, dt_cons), dt_w(psi, dt_pot), dt_w(psi, dt_dmp), dt_w(psi, dt_frc)

    lin_err = float(np.max(np.hypot(dtw_tot[0] - (dtw_c[0]+dtw_p[0]+dtw_d[0]+dtw_f[0]),
                                    dtw_tot[1] - (dtw_c[1]+dtw_p[1]+dtw_d[1]+dtw_f[1]))))
    gVx, gVy = grad_sp(V)
    pot_id_err = float(np.max(np.hypot(dtw_p[0] + np.abs(psi)*gVx, dtw_p[1] + np.abs(psi)*gVy)))
    pot_unif_err = float(np.max(np.hypot(*proj_sol(-gVx, -gVy))))

    wx, wy = compute_w(psi)
    wsx, wsy = proj_sol(wx, wy)
    ux, uy = lp(wsx, Lambda), lp(wsy, Lambda)
    wLx, wLy = lp(wx, Lambda), lp(wy, Lambda)
    zeta = curl_sp(ux, uy)

    def T_adv(ax, ay):
        axx, axy = grad_sp(ax)
        ayx, ayy = grad_sp(ay)
        diva = axx + ayy
        return -(ax * axx + ay * axy) - 0.5 * ax * diva, -(ax * ayx + ay * ayy) - 0.5 * ay * diva

    Au_raw = T_adv(ux, uy)
    Au_x, Au_y = proj_sol(lp(Au_raw[0], Lambda), lp(Au_raw[1], Lambda))
    A_curl = curl_sp(Au_x, Au_y)
    zx, zy = grad_sp(zeta)
    A_dir = lp(-(ux * zx + uy * zy), Lambda)
    curl_id_err = float(np.max(np.abs(A_curl - A_dir)))

    E_Lam = 0.5 * float(np.sum(ux**2 + uy**2)) * dA
    Z_Lam = 0.5 * float(np.sum(zeta**2)) * dA
    PiE_Lam_rel = abs(float(np.sum(ux * Au_x + uy * Au_y)) * dA) / E_Lam
    PiZ_Lam_rel = abs(float(np.sum(zeta * A_dir)) * dA) / Z_Lam

    TwL = T_adv(wLx, wLy)
    Ru_cmp = proj_sol(lp(TwL[0] - Au_raw[0], Lambda), lp(TwL[1] - Au_raw[1], Lambda))
    Ru_uvc = proj_sol(lp(dtw_c[0] - TwL[0], Lambda), lp(dtw_c[1] - TwL[1], Lambda))
    Ru_pot = proj_sol(lp(dtw_p[0], Lambda), lp(dtw_p[1], Lambda))
    Ru_dmp = proj_sol(lp(dtw_d[0], Lambda), lp(dtw_d[1], Lambda))
    Ru_frc = proj_sol(lp(dtw_f[0], Lambda), lp(dtw_f[1], Lambda))
    dtu_ex = proj_sol(lp(dtw_tot[0], Lambda), lp(dtw_tot[1], Lambda))
    alg_closure_err = float(np.max(np.hypot(
        dtu_ex[0] - (Au_x + Ru_cmp[0] + Ru_uvc[0] + Ru_pot[0] + Ru_dmp[0] + Ru_frc[0]),
        dtu_ex[1] - (Au_y + Ru_cmp[1] + Ru_uvc[1] + Ru_pot[1] + Ru_dmp[1] + Ru_frc[1])
    )))

    def rk4(ps, h):
        def rhs(p):
            c, pt, dm, fr = gpe_rhs_split(p)
            return c + pt + dm + fr
        k1 = rhs(ps)
        k2 = rhs(ps + 0.5 * h * k1)
        k3 = rhs(ps + 0.5 * h * k2)
        k4 = rhs(ps + h * k3)
        return ps + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

    dt_fd = 1e-4
    psi_p, psi_m = rk4(psi, +dt_fd), rk4(psi, -dt_fd)
    def get_uz(ps):
        w = compute_w(ps)
        u = proj_sol(lp(w[0], Lambda), lp(w[1], Lambda))
        return u[0], u[1], curl_sp(u[0], u[1])
    ux_p, uy_p, z_p = get_uz(psi_p)
    ux_m, uy_m, z_m = get_uz(psi_m)

    R_tot_u = (Ru_cmp[0]+Ru_uvc[0]+Ru_pot[0]+Ru_dmp[0]+Ru_frc[0],
               Ru_cmp[1]+Ru_uvc[1]+Ru_pot[1]+Ru_dmp[1]+Ru_frc[1])
    R_tot_z = curl_sp(R_tot_u[0], R_tot_u[1])

    max_rel_Z = max_rel_E = 0.0
    for Kcut in [0.2, 0.4, 0.6, 0.8, 1.0]:
        zK = lp(zeta, Kcut)
        dZ_fd = 0.5 * (float(np.sum(lp(z_p, Kcut)**2)) - float(np.sum(lp(z_m, Kcut)**2))) * dA / (2.0 * dt_fd)
        dZ_ex = float(np.sum(zK * lp(A_dir + R_tot_z, Kcut))) * dA
        max_rel_Z = max(max_rel_Z, abs(dZ_fd - dZ_ex) / max(abs(dZ_fd), 1e-12))

        uxK, uyK = lp(ux, Kcut), lp(uy, Kcut)
        dE_fd = 0.5 * (float(np.sum(lp(ux_p, Kcut)**2 + lp(uy_p, Kcut)**2))
                       - float(np.sum(lp(ux_m, Kcut)**2 + lp(uy_m, Kcut)**2))) * dA / (2.0 * dt_fd)
        dE_ex = float(np.sum(uxK * lp(Au_x + R_tot_u[0], Kcut) + uyK * lp(Au_y + R_tot_u[1], Kcut))) * dA
        max_rel_E = max(max_rel_E, abs(dE_fd - dE_ex) / max(abs(dE_fd), 1e-12))

    print(f"  [1A] Linearity err={lin_err:.2e}, curl(A_u)-A err={curl_id_err:.2e}, alg closure err={alg_closure_err:.2e}")
    print(f"       Exact conservation: |Pi_E(Lam)|/E={PiE_Lam_rel:.2e}, |Pi_Z(Lam)|/Z={PiZ_Lam_rel:.2e}")
    print(f"       Potential identity err={pot_id_err:.2e}, uniform-n P_sol(grad V)={pot_unif_err:.2e}")
    print(f"       RK4 FD dynamic closure (K=0.2..1.0): max rel err E={max_rel_E:.2e}, Z={max_rel_Z:.2e}")
    assert lin_err < 1e-13 and curl_id_err < 1e-13 and alg_closure_err < 1e-13
    assert PiE_Lam_rel < 1e-15 and PiZ_Lam_rel < 1e-15
    assert pot_id_err < 1e-6 and pot_unif_err < 1e-14
    assert max_rel_E < 1e-6 and max_rel_Z < 1e-6

    # 1B. Barotropic pressure cancellation & Fourier-padding convergence
    N0, L0 = 128, 128.0
    dx0, dk0, KX0, KY0, K20, _, _ = make_grid(N0, L0)
    x0 = np.arange(N0) * dx0
    X0, Y0 = np.meshgrid(x0, x0, indexing='ij')
    pos0 = [(32.3, 40.7), (52.1, 41.2), (80.4, 90.3), (98.7, 88.9), (25.1, 95.2), (44.8, 96.1)]
    psi0 = place_periodic_vortices(X0, Y0, L0, pos0, [+1, -1, +1, -1, +1, -1], xi=1.0)
    for _ in range(20):
        psi0 = fft.ifft2(np.exp(-0.05 * K20) * fft.fft2(psi0))
        nn = np.abs(psi0)**2
        psi0 *= np.sqrt(1.0 / np.maximum(nn + (1.0 - nn) * np.exp(-0.2), 1e-30))
    for _ in range(30):
        psi0 = fft.ifft2(np.exp(-0.05j * K20) * fft.fft2(psi0))
        psi0 *= np.exp(-0.1j * (np.abs(psi0)**2 - 1.0))

    baro_vals = {}
    for pad in [1, 2, 4]:
        bd = compute_padded_budget(psi0, L0, dk0, gamma=0.0, pad=pad, workers=4)
        idx_k = int(np.rint(0.35 / dk0)) - 1
        baro_vals[pad] = abs(float(bd['RZ_baro'][idx_k]))
    ratio_12 = baro_vals[1] / max(baro_vals[2], 1e-30)
    ratio_14 = baro_vals[1] / max(baro_vals[4], 1e-30)
    print(f"  [1B] Barotropic pressure aliasing |RZ_baro(K=0.35)|: "
          f"pad=1:{baro_vals[1]:.3e}, pad=2:{baro_vals[2]:.3e} ({ratio_12:.1f}x drop), "
          f"pad=4:{baro_vals[4]:.3e} ({ratio_14:.1f}x drop)")
    assert ratio_12 > 15.0 and ratio_14 > 300.0

    # 1C. Challenge #4548: Static pair-separation dependence + Dynamic straining allocation to Pi_Z
    Gamma = 2.0 * np.pi
    K_test = 0.25
    Z_d_gpe = {}
    Z_d_pv = {}
    for d_sep in [2.0, 4.0, 8.0, 16.0, 24.0]:
        pos2 = [(L/2 - d_sep/2 + 0.13, L/2 + 0.17), (L/2 + d_sep/2 + 0.13, L/2 + 0.17)]
        psi2 = place_periodic_vortices(X, Y, L, pos2, [+1, -1], xi=xi)
        w2x, w2y = compute_w(psi2)
        u2x, u2y = proj_sol(lp(w2x, Lambda), lp(w2y, Lambda))
        z2 = curl_sp(u2x, u2y)
        Z_d_gpe[d_sep] = 0.5 * float(np.sum(lp(z2, K_test)**2)) * dA
        Z_d_pv[d_sep] = (Gamma**2 * K_test**2 / (4.0 * np.pi)) * (1.0 - 2.0 * j1(K_test * d_sep) / (K_test * d_sep))

    pos4 = [(L/2 - 4.0 + 0.13, L/2 + 0.17), (L/2 + 4.0 + 0.13, L/2 + 0.17),
            (L/2 + 0.13, L/2 - 14.0 + 0.17), (L/2 + 0.13, L/2 + 14.0 + 0.17)]
    psi4 = place_periodic_vortices(X, Y, L, pos4, [+1, -1, +1, -1], xi=xi)
    for _ in range(15):
        psi4 = fft.ifft2(np.exp(-0.04 * K2) * fft.fft2(psi4))
        nn4 = np.abs(psi4)**2
        psi4 *= np.sqrt(1.0 / np.maximum(nn4 + (1.0 - nn4) * np.exp(-0.16), 1e-30))
    for _ in range(25):
        psi4 = fft.ifft2(np.exp(-0.05j * K2) * fft.fft2(psi4))
        psi4 *= np.exp(-0.1j * (np.abs(psi4)**2 - 1.0))
    n4p, n4m = count_vortices(psi4)
    assert n4p == 2 and n4m == 2
    bd4 = compute_padded_budget(psi4, L, dk, gamma=0.0, pad=2, workers=4)
    idx4 = int(np.rint(0.30 / dk)) - 1
    dZ4_adv = float(-bd4['Pi_Z'][idx4])
    dZ4_nonadv = float(bd4['RZ_cmp'][idx4] + bd4['RZ_uvc'][idx4])
    adv_frac_4548 = abs(dZ4_adv) / max(abs(dZ4_adv) + abs(dZ4_nonadv), 1e-30)

    ratio_24_2 = Z_d_gpe[24.0] / Z_d_gpe[2.0]
    print(f"  [1C] Challenge #4548 fixed-count (N=2) Z(K=0.25; d): "
          f"d=2:{Z_d_gpe[2.0]:.4f} (PV:{Z_d_pv[2.0]:.4f}), d=8:{Z_d_gpe[8.0]:.4f} (PV:{Z_d_pv[8.0]:.4f}), "
          f"d=24:{Z_d_gpe[24.0]:.4f} (PV:{Z_d_pv[24.0]:.4f}) -> {ratio_24_2:.1f}x variation at fixed N=2!")
    print(f"       Dynamic strained 4-vortex state (fixed N={n4p+n4m}, K=0.30): "
          f"-Pi_Z={dZ4_adv:+.3e}, R_nonadv={dZ4_nonadv:+.3e}, |Pi_Z|/(|Pi_Z|+|R|)={adv_frac_4548:.3f}")
    assert ratio_24_2 > 40.0 and abs(Z_d_gpe[24.0] - Z_d_pv[24.0]) / Z_d_pv[24.0] < 0.05
    assert adv_frac_4548 > 0.70
    print(f"  Module 1 PASSED in {time.perf_counter()-t0:.2f} s.\n")


# =============================================================================
# Fast Exact-Unitary Zero-Alloc Pade(2,2) Strang-SSFM 2D GPE Solver (Modules 2 & 3)
# =============================================================================

def run_gpe_sim(cfg):
    """
    Strang-splitting 2D Galilean-covariant forced-damped GPE solver:
      dt psi = (-i - gamma)*(-0.5*lap(psi) + (|psi|^2 - 1)*psi) - i*V*psi
               - i*gamma*(v_n . grad(psi)) - 0.5*gamma*(|v_n|^2 - <|v_n|^2>)*psi
    Supports both zero-allocation exact-unitary Pade(2,2) complex64 stepping (use_fast_pade=True)
    and reference exact-exp complex128 stepping (use_fast_pade=False) with matched physical
    forcing refresh interval dt_ref for strict precision/timestep convergence validation.
    All budget diagnostics are ALWAYS computed in double precision (complex128) with pad=2.
    """
    name = cfg['name']
    N, L, n_f, M0, gamma = cfg['N'], cfg['L'], cfg['n_f'], cfg['M0'], cfg['gamma']
    c_coh = cfg.get('c_coh', 0.0)
    vf_amp = cfg.get('vf_amp', 0.0)
    vf_cap = cfg.get('vf_cap', 0.55)
    lambda_ir = cfg.get('lambda_ir', 0.0)
    k_ir = cfg.get('k_ir', 2.5)
    V_amp = cfg.get('V_amp', 0.0)
    n_steps = cfg['n_steps']
    dt = cfg['dt']
    m_sub = cfg.get('m_sub', 4)
    dt_ref = cfg.get('dt_ref', 5.0)
    refresh = max(int(round(dt_ref / dt)), 1)
    windows = cfg['windows']
    pad_diag = cfg.get('pad_diag', 2)
    tau_f = cfg.get('tau_f', 40.0)
    workers = cfg.get('workers', 1)
    use_fast_pade = cfg.get('use_fast_pade', True)

    t0 = time.perf_counter()
    rng = np.random.default_rng(cfg['seed'])
    dx, dk, KX, KY, K2, K, _ = make_grid(N, L)
    inv12dx = 1.0 / (12.0 * dx)
    psi64 = imprint_reeves_vortices(N, L, KX, KY, K2, K, dk, n_f=n_f, M_target=M0,
                                    rng=rng, argl_steps=45, dt_argl=0.12, workers=workers)
    n0p, n0m = count_vortices(psi64)
    Nv_init = n0p + n0m

    ctype = np.complex64 if use_fast_pade else np.complex128
    rtype = np.float32 if use_fast_pade else np.float64

    psi = np.ascontiguousarray(psi64, dtype=ctype)
    lin_half = np.exp((-1j - gamma) * 0.25 * K2 * dt).astype(ctype)
    lin_full = np.exp((-1j - gamma) * 0.5 * K2 * dt).astype(ctype)
    nh = N // 2 + 1
    mask_f = (K >= (n_f - 0.6) * dk) & (K <= (n_f + 0.6) * dk)
    mask_f_r = (K[:, :nh] >= (n_f - 0.6) * dk) & (K[:, :nh] <= (n_f + 0.6) * dk)
    mask_ir_r = (K[:, :nh] <= k_ir * dk) & (K[:, :nh] > 0) if lambda_ir > 0 else None
    invK2_r = np.where(K2[:, :nh] > 0, 1.0 / np.where(K2[:, :nh] > 0, K2[:, :nh], 1.0), 0.0).astype(rtype)
    KX_r = KX[:, :nh].astype(rtype)
    KY_r = KY[:, :nh].astype(rtype)

    has_vn = (vf_amp > 0.0) or (c_coh > 0.0) or (lambda_ir > 0.0)
    has_V = (V_amp > 0.0)
    c_ou = np.exp(-dt_ref / tau_f)
    s_ou = np.sqrt(1.0 - c_ou**2)

    vfx_r = vfy_r = Vpot = None
    if vf_amp > 0:
        vfx_r, vfy_r = make_narrow_shell_velocity(N, KX, KY, K, dk, n_f, vf_amp, rng, width=0.6, workers=workers)
    if has_V:
        sh = np.zeros((N, N), dtype=np.complex128)
        idx = np.nonzero(mask_f)
        sh[idx] = rng.standard_normal(len(idx[0])) + 1j * rng.standard_normal(len(idx[0]))
        Vpot = fft.ifft2(sh, workers=workers).real
        Vpot *= V_amp / max(np.std(Vpot), 1e-12)

    vfx = vfy = virx = viry = None
    vnx_f = vny_f = a_field = exp_ga_f = Vpot_f = None
    adv_c = ctype(-1j * gamma * (m_sub * dt))

    if use_fast_pade:
        n_buf = np.empty((N, N), dtype=np.float32)
        nnew_buf = np.empty((N, N), dtype=np.float32)
        th_buf = np.empty((N, N), dtype=np.float32)
        th2_buf = np.empty((N, N), dtype=np.float32)
        t2_buf = np.empty((N, N), dtype=np.float32)
        t22_buf = np.empty((N, N), dtype=np.float32)
        den_buf = np.empty((N, N), dtype=np.float32)
        cr_buf = np.empty((N, N), dtype=np.float32)
        ci_buf = np.empty((N, N), dtype=np.float32)
        pr_buf = np.empty((N, N), dtype=np.float32)
        pi_buf = np.empty((N, N), dtype=np.float32)
        tmp_buf = np.empty((N, N), dtype=np.float32)
        c12 = np.float32(12.0)
        c36 = np.float32(36.0)
        c2  = np.float32(2.0)
        c1  = np.float32(1.0)
        neg_half_dt = np.float32(-0.5 * dt)
        neg_dt = np.float32(-dt)
        ceps = np.float32(1e-20)
        a_const = np.ones((N, N), dtype=np.float32)
        exp_ga_const = np.full((N, N), np.exp(-2.0 * gamma * dt), dtype=np.float32)

    win_acc = {w[0]: {'acc': None, 'n': 0} for w in windows}
    history = []

    psi = fft.ifft2(lin_half * fft.fft2(psi, workers=workers, overwrite_x=True), workers=workers, overwrite_x=True)
    for step in range(1, n_steps + 1):
        if (step - 1) % refresh == 0:
            if vf_amp > 0:
                nx, ny = make_narrow_shell_velocity(N, KX, KY, K, dk, n_f, vf_amp, rng, width=0.6, workers=workers)
                vfx_r = c_ou * vfx_r + s_ou * nx
                vfy_r = c_ou * vfy_r + s_ou * ny
            if has_V:
                sh = np.zeros((N, N), dtype=np.complex128)
                idx = np.nonzero(mask_f)
                sh[idx] = rng.standard_normal(len(idx[0])) + 1j * rng.standard_normal(len(idx[0]))
                Vn = fft.ifft2(sh, workers=workers).real
                Vn *= V_amp / max(np.std(Vn), 1e-12)
                Vpot = c_ou * Vpot + s_ou * Vn
                Vpot_f = Vpot.astype(rtype)
            if has_vn:
                vfx = vfx_r.copy() if vf_amp > 0 else np.zeros((N, N))
                vfy = vfy_r.copy() if vf_amp > 0 else np.zeros((N, N))
                virx = np.zeros((N, N))
                viry = np.zeros((N, N))
                if c_coh > 0.0 or lambda_ir > 0.0:
                    px_u, py_u = grad_fd4_fast(psi, inv12dx)
                    ap = np.abs(psi)
                    tol = rtype(1e-7 if use_fast_pade else 1e-12)
                    inv = np.where(ap > tol, rtype(1.0) / np.maximum(ap, tol), rtype(0.0))
                    wxh = fft.rfft2((psi.real * px_u.imag - psi.imag * px_u.real) * inv, workers=workers)
                    wyh = fft.rfft2((psi.real * py_u.imag - psi.imag * py_u.real) * inv, workers=workers)
                    kd = KX_r * wxh + KY_r * wyh
                    wsxh = wxh - KX_r * kd * invK2_r
                    wsyh = wyh - KY_r * kd * invK2_r
                    if c_coh > 0.0:
                        vfx += c_coh * fft.irfft2(np.where(mask_f_r, wsxh, 0.0), s=(N, N), workers=workers).astype(np.float64)
                        vfy += c_coh * fft.irfft2(np.where(mask_f_r, wsyh, 0.0), s=(N, N), workers=workers).astype(np.float64)
                    if lambda_ir > 0.0:
                        virx = -lambda_ir * fft.irfft2(np.where(mask_ir_r, wsxh, 0.0), s=(N, N), workers=workers).astype(np.float64)
                        viry = -lambda_ir * fft.irfft2(np.where(mask_ir_r, wsyh, 0.0), s=(N, N), workers=workers).astype(np.float64)
                vf_rms_cur = np.sqrt(np.mean(vfx**2 + vfy**2))
                if vf_rms_cur > vf_cap:
                    vfx *= vf_cap / vf_rms_cur
                    vfy *= vf_cap / vf_rms_cur
                vnx = vfx + virx
                vny = vfy + viry
                vn2 = vnx**2 + vny**2
                vn2_mean = float(np.mean(vn2))
                a_64 = np.maximum(1.0 + 0.5 * (vn2_mean - vn2), 0.25)
                a_field = a_64.astype(rtype)
                if use_fast_pade and gamma > 0:
                    exp_ga_f = np.exp(-2.0 * gamma * a_64 * dt).astype(np.float32)
                vnx_f = vnx.astype(rtype)
                vny_f = vny.astype(rtype)

        # Real-space nonlinear + Galilean potential step
        if use_fast_pade:
            np.copyto(pr_buf, psi.real)
            np.copyto(pi_buf, psi.imag)
            np.multiply(pr_buf, pr_buf, out=n_buf)
            np.multiply(pi_buf, pi_buf, out=tmp_buf)
            n_buf += tmp_buf
            if gamma > 0:
                af = a_field if has_vn else a_const
                ef = exp_ga_f if has_vn else exp_ga_const
                np.subtract(af, n_buf, out=tmp_buf)
                tmp_buf *= ef
                tmp_buf += n_buf
                np.maximum(tmp_buf, ceps, out=tmp_buf)
                np.multiply(af, n_buf, out=nnew_buf)
                nnew_buf /= tmp_buf
                np.maximum(n_buf, ceps, out=den_buf)
                np.divide(nnew_buf, den_buf, out=tmp_buf)
                np.sqrt(tmp_buf, out=tmp_buf)
                np.add(n_buf, nnew_buf, out=th_buf)
                th_buf -= c2
                th_buf *= neg_half_dt
                if has_V:
                    np.multiply(Vpot_f, neg_dt, out=den_buf)
                    th_buf += den_buf
            else:
                tmp_buf.fill(c1)
                np.subtract(n_buf, c1, out=th_buf)
                th_buf *= neg_dt
                if has_V:
                    np.multiply(Vpot_f, neg_dt, out=den_buf)
                    th_buf += den_buf

            np.multiply(th_buf, th_buf, out=th2_buf)
            np.subtract(c12, th2_buf, out=t2_buf)
            np.multiply(t2_buf, t2_buf, out=t22_buf)
            np.multiply(c36, th2_buf, out=den_buf)
            np.subtract(t22_buf, den_buf, out=cr_buf)
            t22_buf += den_buf
            np.divide(tmp_buf, t22_buf, out=den_buf)
            cr_buf *= den_buf
            np.multiply(th_buf, t2_buf, out=ci_buf)
            ci_buf *= c12
            ci_buf *= den_buf

            np.multiply(pr_buf, cr_buf, out=tmp_buf)
            np.multiply(pi_buf, ci_buf, out=t2_buf)
            tmp_buf -= t2_buf
            psi.real = tmp_buf
            np.multiply(pr_buf, ci_buf, out=tmp_buf)
            np.multiply(pi_buf, cr_buf, out=t2_buf)
            tmp_buf += t2_buf
            psi.imag = tmp_buf
        else:
            n = psi.real * psi.real + psi.imag * psi.imag
            a = a_field if has_vn else 1.0
            if gamma > 0:
                exp_ga = np.exp(-2.0 * gamma * a * dt)
                n_new = a * n / np.maximum(n + (a - n) * exp_ga, 1e-30)
                phase = -0.5 * (n + n_new - 2.0) * dt - (Vpot_f * dt if has_V else 0.0)
                psi *= np.sqrt(n_new / np.maximum(n, 1e-30)) * np.exp(1j * phase)
            else:
                psi *= np.exp(-1j * ((n - 1.0) + (Vpot_f if has_V else 0.0)) * dt)

        if has_vn and gamma > 0 and (step % m_sub == 0):
            px, py = grad_fd4_fast(psi, inv12dx)
            psi += adv_c * (vnx_f * px + vny_f * py)

        active_wins = [w[0] for w in windows if (w[1] <= step <= w[2]) and ((step - w[1]) % w[3] == 0)]
        is_hist = (step % cfg.get('hist_every', 2100) == 0) or (step == n_steps)
        if active_wins or is_hist:
            psi = fft.ifft2(lin_half * fft.fft2(psi, workers=workers, overwrite_x=True), workers=workers, overwrite_x=True)
            d = compute_padded_budget(psi.astype(np.complex128), L, dk, gamma=gamma,
                                      vfx=vfx if (has_vn and (vf_amp > 0 or c_coh > 0)) else None,
                                      vfy=vfy if (has_vn and (vf_amp > 0 or c_coh > 0)) else None,
                                      virx=virx if lambda_ir > 0 else None,
                                      viry=viry if lambda_ir > 0 else None,
                                      Vpot=Vpot if has_V else None,
                                      pad=pad_diag, workers=workers)
            for wn in active_wins:
                slot = win_acc[wn]
                if slot['acc'] is None:
                    slot['acc'] = {k: np.array(v, dtype=np.float64) for k, v in d.items()}
                else:
                    for k in slot['acc']:
                        slot['acc'][k] += d[k]
                slot['n'] += 1
            if is_hist:
                n_pk = int(np.argmax(d['Ei'][:20]) + 1)
                history.append((step * dt, float(d['M']), int(d['Nv']), float(d['Ec_ratio']), float(d['mean_n']), n_pk))
            if step < n_steps:
                psi = fft.ifft2(lin_half * fft.fft2(psi, workers=workers, overwrite_x=True), workers=workers, overwrite_x=True)
        else:
            psi = fft.ifft2(lin_full * fft.fft2(psi, workers=workers, overwrite_x=True), workers=workers, overwrite_x=True)

    avgs = {wn: {k: v / slot['n'] for k, v in slot['acc'].items()} for wn, slot in win_acc.items()}
    return {
        'name': name, 'cfg': cfg, 'dk': dk, 'elapsed': time.perf_counter() - t0,
        'Nv_init': Nv_init, 'history': history, 'avgs': avgs
    }


def fit_slope(n_arr, E_arr, n1, n2):
    m = (n_arr >= n1) & (n_arr <= n2) & (E_arr > 0)
    x, y = np.log(n_arr[m]), np.log(E_arr[m])
    slope, intercept = np.polyfit(x, y, 1)
    yfit = slope * x + intercept
    r2 = 1.0 - np.sum((y - yfit)**2) / np.sum((y - np.mean(y))**2)
    return float(slope), float(r2)


# =============================================================================
# MODULE 4: Quantitative Analytical Coexistence Inequalities & Literature Audit
# =============================================================================

def verify_module_4():
    print("=" * 100)
    print("MODULE 4: Analytical Dual-Cascade Coexistence Bounds & Published Literature Audit")
    print("=" * 100)

    def pred_M(ell_over_xi, S_iec, S_dec):
        return np.sqrt(np.pi) * (1.0 / ell_over_xi) * S_dec * np.sqrt(3.0 * (S_iec ** (2.0 / 3.0)) - 2.0 - S_dec ** (-2))

    def req_L_N(S_iec, S_dec, M_c=0.30, n_alpha=2.0, chi_star=0.5):
        n_ell = (n_alpha / chi_star) * S_iec * S_dec
        N_v = n_ell ** 2
        ell_over_xi = (np.sqrt(np.pi) / M_c) * S_dec * np.sqrt(3.0 * (S_iec ** (2.0 / 3.0)) - 2.0 - S_dec ** (-2))
        L_over_xi = n_ell * ell_over_xi
        return L_over_xi, ell_over_xi, N_v

    # 1. Zero-free-parameter check against Muller & Krstulovic (PRL 2024) GP-dir-M03:
    ell_mk_ba = (0.036 * 2731.0) / np.sqrt(2.0)
    M_mk_pred = pred_M(ell_mk_ba, S_iec=1.0, S_dec=12.0)
    print(f"  [Lit-1] Muller & Krstulovic (2024) GP-dir-M03: ell/xi={ell_mk_ba:.1f}, S_DEC=12, S_IEC=1 "
          f"=> predicted M={M_mk_pred:.3f} vs published M=0.290 (rel diff {abs(M_mk_pred-0.29)/0.29:.1%})")
    assert abs(M_mk_pred - 0.29) / 0.29 < 0.08

    # 2. Hall-Vinen vs sound damping Goldilocks window check:
    C_Om = 1.6
    chi_s = 0.5
    pref_hv = np.sqrt(C_Om / np.pi) / chi_s
    pref_snd = pref_hv / (2.0 * np.pi)
    gamma_opt = 0.004
    snd_ratio = pref_snd * gamma_opt * (21.0 ** 2)
    hv_ratio = pref_hv * gamma_opt
    print(f"  [Lit-2] Hall-Vinen vs sound damping at ell/xi=21, gamma={gamma_opt}: "
          f"alpha_HV/beta^(1/3)={hv_ratio:.4f} << 1, Gamma_sound/beta^(1/3)={snd_ratio:.2f} (ratio {snd_ratio/hv_ratio:.0f}x)")
    assert hv_ratio < 0.02 and snd_ratio > 0.3

    # 3. Quantitative dual-cascade requirements table (M_c = 0.30, n_alpha = 2, chi* = 0.5):
    print("  [Table] Minimum (L/xi, ell/xi, N_v) for simultaneous dual cascades at M_c=0.30 (n_alpha=2, chi*=0.5):")
    req_table = {}
    for label, Si, Sd in [("Onset (S=2.5)", 2.5, 2.5), ("Half-decade (S=3.16)", 10**0.5, 10**0.5),
                          ("Asym (S_I=4, S_D=4)", 4.0, 4.0), ("Full decade (S=10)", 10.0, 10.0)]:
        Lreq, ellreq, Nreq = req_L_N(Si, Sd)
        req_table[label] = (Lreq, ellreq, Nreq)
        print(f"    {label:22s}: L/xi >= {Lreq:9.1f}, ell/xi >= {ellreq:6.1f}, N_v >= {Nreq:9.0f}")

    assert req_table["Full decade (S=10)"][0] > 8.0e4
    assert req_table["Full decade (S=10)"][2] > 1.5e5
    assert req_table["Half-decade (S=3.16)"][0] > 1.5e3
    print("  Module 4 PASSED.\n")


# =============================================================================
# MAIN
# =============================================================================

def main():
    t_global = time.perf_counter()
    verify_module_1()

    print("=" * 100)
    print("MODULES 2 & 3: Concurrent 768^2 (L=768 xi, dx=1.0 xi) Dual-Cascade GPE + Convergence + 5 Breakdown Runs")
    print("=" * 100)

    # Balanced thread budget (OPENBLAS_NUM_THREADS=1): PRIMARY_768 gets 4 FFT threads,
    # 7 smaller runs get 1 thread each (zero spin-wait thrashing).
    jobs = [
        dict(name='PRIMARY_768', N=768, L=768.0, n_f=9, M0=0.32, gamma=0.004,
             c_coh=7.5, vf_amp=0.22, vf_cap=0.55, lambda_ir=6.0, k_ir=2.5,
             n_steps=7200, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, workers=4,
             seed=404, hist_every=1200, use_fast_pade=True,
             windows=[('W1_DUAL', 2000, 4000, 400), ('W2_LATE', 4400, 7200, 400)]),
        dict(name='CONV_FAST_C64', N=512, L=640.0, n_f=8, M0=0.28, gamma=0.006,
             c_coh=6.0, vf_amp=0.22, vf_cap=0.55, lambda_ir=4.0, k_ir=2.5,
             n_steps=3600, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, workers=1, seed=707, hist_every=1800,
             use_fast_pade=True,
             windows=[('CONV', 1200, 2000, 200), ('AVG', 1600, 3600, 400)]),
        dict(name='CONV_REF_C128', N=512, L=640.0, n_f=8, M0=0.28, gamma=0.006,
             c_coh=6.0, vf_amp=0.22, vf_cap=0.55, lambda_ir=4.0, k_ir=2.5,
             n_steps=4000, dt=0.125, m_sub=1, dt_ref=5.0, pad_diag=2, workers=1, seed=707, hist_every=2000,
             use_fast_pade=False,
             windows=[('CONV', 2400, 4000, 400)]),
        dict(name='BREAK_HIGH_M', N=512, L=640.0, n_f=8, M0=0.60, gamma=0.006,
             c_coh=6.0, vf_amp=0.35, vf_cap=0.80, lambda_ir=4.0, k_ir=2.5,
             n_steps=3600, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, workers=1, seed=2026, hist_every=1200,
             use_fast_pade=True,
             windows=[('AVG', 1600, 3600, 400)]),
        dict(name='BREAK_HIGH_G', N=512, L=640.0, n_f=8, M0=0.28, gamma=0.080,
             c_coh=4.0, vf_amp=0.25, vf_cap=0.85, lambda_ir=2.0, k_ir=2.5,
             n_steps=3600, dt=0.25, m_sub=2, dt_ref=5.0, pad_diag=2, workers=1, seed=2026, hist_every=1200,
             use_fast_pade=True,
             windows=[('AVG', 1600, 3600, 400)]),
        dict(name='BREAK_NO_IR', N=512, L=640.0, n_f=8, M0=0.28, gamma=0.004,
             c_coh=6.0, vf_amp=0.25, vf_cap=0.55, lambda_ir=0.0, k_ir=0.0,
             n_steps=3600, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, workers=1, seed=2026, hist_every=1200,
             use_fast_pade=True,
             windows=[('AVG', 1600, 3600, 400)]),
        dict(name='BREAK_POT_V', N=512, L=640.0, n_f=8, M0=0.28, gamma=0.006,
             V_amp=0.18,
             n_steps=3600, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, workers=1, seed=2026, hist_every=1200,
             use_fast_pade=True,
             windows=[('AVG', 1600, 3600, 400)]),
        dict(name='BREAK_SMALL_L', N=256, L=256.0, n_f=6, M0=0.28, gamma=0.006,
             c_coh=6.0, vf_amp=0.25, vf_cap=0.55, lambda_ir=4.0, k_ir=2.0,
             n_steps=3600, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, workers=1, seed=2026, hist_every=1200,
             use_fast_pade=True,
             windows=[('AVG', 1600, 3600, 400)]),
    ]

    t_sim = time.perf_counter()
    with ProcessPoolExecutor(max_workers=8) as ex:
        res_list = list(ex.map(run_gpe_sim, jobs))
    res = {r['name']: r for r in res_list}
    print(f"All 8 concurrent 2D GPE runs completed in {time.perf_counter()-t_sim:.1f} s "
          f"(per-job: " + ", ".join(f"{r['name']}={r['elapsed']:.1f}s" for r in res_list) + ").\n")

    # --- PRIMARY_768 ---
    p = res['PRIMARY_768']
    dk_p = p['dk']
    L_p = p['cfg']['L']
    dx_p = L_p / p['cfg']['N']
    nf_p = p['cfg']['n_f']
    print(f"--- PRIMARY_768 (N={p['cfg']['N']}, L={L_p:.0f} xi, dx={dx_p:.2f} xi, n_f={nf_p}, elapsed={p['elapsed']:.1f}s) ---")
    print("  History (t, M, Nv, Ec/Ei, <n>, n_pk):")
    for t_h, M_h, Nv_h, Ec_h, mn_h, pk_h in p['history']:
        print(f"    t={t_h:6.1f}: M={M_h:.3f}, Nv={Nv_h:4d} (n_ell={np.sqrt(Nv_h):.1f}), Ec/Ei={Ec_h:.4f}, <n>={mn_h:.4f}, n_pk={pk_h}")

    for wname in ['W1_DUAL', 'W2_LATE']:
        avg = p['avgs'][wname]
        n_arr = np.arange(1, len(avg['Ei']) + 1)
        n_ell = float(np.sqrt(avg['Nv']))
        ell = L_p / n_ell
        S_iec_eff = nf_p / 4.0
        n_star_pred = nf_p * (avg['M'] * ell) / (np.sqrt(np.pi) * np.sqrt(3.0 * (S_iec_eff**(2/3)) - 2.0))
        dec_hi = 16 if wname == 'W1_DUAL' else 14  # strictly below predicted crossover n_*
        iec_m = (n_arr >= 4) & (n_arr <= 7)
        dec_m = (n_arr >= 10) & (n_arr <= dec_hi)
        piE_iec = float(np.mean(avg['Pi_E'][iec_m]))
        piE_std = float(np.std(avg['Pi_E'][iec_m]))
        piZ_dec = float(np.mean(avg['Pi_Z'][dec_m]))
        piZ_std = float(np.std(avg['Pi_Z'][dec_m]))
        s_iec47, r2_iec47 = fit_slope(n_arr, avg['Ei'], 4, 7)
        s_iec48, r2_iec48 = fit_slope(n_arr, avg['Ei'], 4, 8)
        s_dec16, r2_dec16 = fit_slope(n_arr, avg['Ei'], 10, dec_hi)
        s_dec18, r2_dec18 = fit_slope(n_arr, avg['Ei'], 10, 18)
        s_sv,  r2_sv  = fit_slope(n_arr, avg['Ei'], 42, 85)
        C_E = float(np.mean(((n_arr[iec_m]*dk_p)**(5/3)) * avg['Ei'][iec_m])) / (abs(piE_iec)**(2/3))
        C_Om = float(np.mean(((n_arr[dec_m]*dk_p)**3) * avg['Ei'][dec_m])) / (max(piZ_dec, 1e-30)**(2/3))
        baro_rel = float(np.max(np.abs(avg['RZ_baro'][dec_m]))) / max(abs(piZ_dec), 1e-30)
        dRZ_uvc_dec = float(avg['RZ_uvc'][dec_hi - 1] - avg['RZ_uvc'][9])
        dRZ_frc_inj = float(avg['RZ_frc'][9] - avg['RZ_frc'][6])
        dRE_frc_inj = float(avg['RE_frc'][9] - avg['RE_frc'][6])
        kf2 = (nf_p * dk_p) ** 2

        print(f"\n  [{wname}] M={avg['M']:.3f}, Nv={avg['Nv']:.0f} (n_ell={n_ell:.1f}, ell={ell:.1f} xi), "
              f"<n>={avg['mean_n']:.4f}, Ec/Ei={avg['Ec_ratio']:.4f}")
        print(f"    Slopes: IEC[4..7]={s_iec47:.2f} (R2={r2_iec47:.3f}), IEC[4..8]={s_iec48:.2f} (R2={r2_iec48:.3f}) | "
              f"DEC[10..{dec_hi}]={s_dec16:.2f} (R2={r2_dec16:.3f}), DEC[10..18]={s_dec18:.2f} (R2={r2_dec18:.3f}) | "
              f"SingleV[42..85]={s_sv:.2f} (R2={r2_sv:.3f})")
        print(f"    Fluxes: <Pi_E>[4..7]={piE_iec:+.3e} +/- {piE_std:.2e} (CV={piE_std/abs(piE_iec):.2f}, C_E={C_E:.2f})")
        print(f"            <Pi_Z>[10..{dec_hi}]={piZ_dec:+.3e} +/- {piZ_std:.2e} (CV={piZ_std/abs(piZ_dec):.2f}, C_Om={C_Om:.2f})")
        print(f"    Forcing injection [n=7..10]: dRE_frc={dRE_frc_inj:+.3e}, dRZ_frc={dRZ_frc_inj:+.3e}, "
              f"ratio/(k_f^2)={(dRZ_frc_inj/max(dRE_frc_inj,1e-30))/kf2:.2f}")
        print(f"    DEC band residuals [10..{dec_hi}]: |dRZ_uvc|/|Pi_Z|={abs(dRZ_uvc_dec)/abs(piZ_dec):.3f}, "
              f"baro alias={baro_rel:.2e}, pred crossover n_*={n_star_pred:.1f}")
        print(f"    {'nk':>3s} | {'Ei(k)':>8s} | {'k^5/3E':>8s} | {'k^3 E':>8s} | {'Pi_E':>9s} | {'Pi_Z':>9s} | "
              f"{'RZ_frc':>9s} | {'RZ_ir':>9s} | {'RZ_dmp':>9s} | {'RZ_cmp':>9s} | {'RZ_uvc':>9s}")
        for nk in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 18, 20, 24, 30, 42, 60, 80]:
            i = nk - 1
            kv = nk * dk_p
            print(f"    {nk:3d} | {avg['Ei'][i]:8.2e} | {(kv**(5/3))*avg['Ei'][i]:8.2e} | {(kv**3)*avg['Ei'][i]:8.2e} | "
                  f"{avg['Pi_E'][i]:+9.2e} | {avg['Pi_Z'][i]:+9.2e} | {avg['RZ_frc'][i]:+9.2e} | {avg['RZ_ir'][i]:+9.2e} | "
                  f"{avg['RZ_dmp'][i]:+9.2e} | {avg['RZ_cmp'][i]:+9.2e} | {avg['RZ_uvc'][i]:+9.2e}")

        print(f"    [ENERGY BUDGET {wname}]")
        print(f"    {'nk':>3s} | {'Pi_E':>9s} | {'RE_frc':>9s} | {'RE_ir':>9s} | {'RE_dmp':>9s} | {'RE_cmp':>9s} | {'RE_uvc':>9s}")
        for nk in [1, 2, 3, 4, 6, 8, 9, 10, 12, 16, 24, 42, 80]:
            i = nk - 1
            print(f"    {nk:3d} | {avg['Pi_E'][i]:+9.2e} | {avg['RE_frc'][i]:+9.2e} | {avg['RE_ir'][i]:+9.2e} | "
                  f"{avg['RE_dmp'][i]:+9.2e} | {avg['RE_cmp'][i]:+9.2e} | {avg['RE_uvc'][i]:+9.2e}")

        assert avg['Ec_ratio'] < 0.08
        assert 0.22 < avg['M'] < 0.34
        assert np.all(avg['Pi_E'][iec_m] < 0) and piE_std / abs(piE_iec) < 0.25
        assert np.all(avg['Pi_Z'][dec_m] > 0) and piZ_std / piZ_dec < 0.25
        assert baro_rel < 1e-2
        assert -1.30 < s_sv < -0.85
        assert -2.2 < s_iec48 < -1.30 and r2_iec48 > 0.85
        if wname == 'W1_DUAL':
            assert piE_iec < -5.0e-6 and piZ_dec > 3.0e-8
            assert abs(dRZ_uvc_dec) / piZ_dec < 0.30
            assert -3.3 < s_dec18 < -1.75 and r2_dec18 > 0.85
        if wname == 'W2_LATE':
            assert piE_iec < -7.0e-7 and piZ_dec > 7.0e-9
            assert abs(dRZ_uvc_dec) / piZ_dec < 0.40
            assert -1.90 < s_iec48 < -1.45 and r2_iec48 > 0.94

    # --- Precision + Timestep + Substep Convergence (exact matched forcing realization) ---
    c1 = res['CONV_FAST_C64']['avgs']['CONV']
    c2 = res['CONV_REF_C128']['avgs']['CONV']
    rel_M = abs(c1['M'] - c2['M']) / c2['M']
    rel_Nv = abs(c1['Nv'] - c2['Nv']) / c2['Nv']
    rel_Ec = abs(c1['Ec_ratio'] - c2['Ec_ratio']) / max(c2['Ec_ratio'], 1e-3)
    c1_piE = float(np.mean(c1['Pi_E'][3:7]))
    c2_piE = float(np.mean(c2['Pi_E'][3:7]))
    c1_piZ = float(np.mean(c1['Pi_Z'][8:18]))
    c2_piZ = float(np.mean(c2['Pi_Z'][8:18]))
    print(f"\n--- Convergence (c64 Pade22 dt=0.25 m4 vs c128 exact-exp dt=0.125 m1, matched dt_ref=5 & seed) ---")
    print(f"  FAST_C64: M={c1['M']:.4f}, Nv={c1['Nv']:.1f}, Ec/Ei={c1['Ec_ratio']:.4f}, PiE={c1_piE:+.3e}, PiZ={c1_piZ:+.3e}")
    print(f"  REF_C128: M={c2['M']:.4f}, Nv={c2['Nv']:.1f}, Ec/Ei={c2['Ec_ratio']:.4f}, PiE={c2_piE:+.3e}, PiZ={c2_piZ:+.3e}")
    print(f"  Relative diffs: dM={rel_M:.3%}, dNv={rel_Nv:.3%}, dEc={rel_Ec:.3%}")
    assert rel_M < 0.02 and rel_Nv < 0.02

    # --- 5 Controlled Breakdown Tests ---
    print("\n--- Controlled Breakdown Tests (compared against CONV_FAST_C64 optimal 512^2 baseline, t=400..900) ---")
    base = res['CONV_FAST_C64']['avgs']['AVG']
    base_piE = float(np.mean(base['Pi_E'][3:7]))
    base_piZ = float(np.mean(base['Pi_Z'][8:18]))
    print(f"  OPT_512_BASE:  M={base['M']:.3f}, Nv={base['Nv']:.0f}, Ec/Ei={base['Ec_ratio']:.4f}, "
          f"Ei(1)={base['Ei'][0]:.3e}, PiE[4..7]={base_piE:+.2e}, PiZ[9..18]={base_piZ:+.2e}")
    assert base_piE < -2e-6 and base_piZ > 1.5e-8 and base['Ec_ratio'] < 0.08

    hm = res['BREAK_HIGH_M']
    hm_avg = hm['avgs']['AVG']
    nv_loss_frac = 1.0 - hm['history'][-1][2] / hm['Nv_init']
    print(f"  BREAK_HIGH_M:  Nv_init={hm['Nv_init']} -> Nv_end={hm['history'][-1][2]} ({nv_loss_frac:.1%} annihilated!), "
          f"M_avg={hm_avg['M']:.3f}, Ec/Ei={hm_avg['Ec_ratio']:.4f}, PiZ(22)={hm_avg['Pi_Z'][21]:+.2e}")
    assert nv_loss_frac > 0.45

    hg = res['BREAK_HIGH_G']['avgs']['AVG']
    hg_damp_ratio = abs(float(hg['RZ_dmp'][13] - hg['RZ_dmp'][8])) / max(abs(float(hg['Pi_Z'][11])), 1e-30)
    print(f"  BREAK_HIGH_G:  M={hg['M']:.3f}, Ec/Ei={hg['Ec_ratio']:.4f}, Ei(8)={hg['Ei'][7]:.2f} (bottleneck), "
          f"PiZ[9,12,14]={hg['Pi_Z'][8]:+.2e},{hg['Pi_Z'][11]:+.2e},{hg['Pi_Z'][13]:+.2e}, "
          f"|dRZ_dmp|/|Pi_Z|={hg_damp_ratio:.1f}x")
    assert hg['Ec_ratio'] > 0.20 and hg_damp_ratio > 10.0 and hg['Pi_Z'][13] < 0.25 * hg['Pi_Z'][8]

    ni = res['BREAK_NO_IR']['avgs']['AVG']
    cond_ratio = float(ni['Ei'][0] / base['Ei'][0])
    piE1_ratio = float(abs(ni['Pi_E'][0]) / max(abs(base['Pi_E'][0]), 1e-30))
    print(f"  BREAK_NO_IR:   Ei(1)={ni['Ei'][0]:.3e} ({cond_ratio:.2f}x OPT_BASE), "
          f"PiE(1)={ni['Pi_E'][0]:+.2e} ({piE1_ratio:.2f}x OPT_BASE), Ec/Ei={ni['Ec_ratio']:.4f}")
    assert cond_ratio > 2.5 and piE1_ratio > 3.0

    pv = res['BREAK_POT_V']['avgs']['AVG']
    pv_piE = float(np.mean(pv['Pi_E'][3:7]))
    pv_piZ = float(np.mean(pv['Pi_Z'][8:18]))
    base_frc_n8 = float(base['RZ_frc'][8] - base['RZ_frc'][5])
    pv_frc_n8 = float(pv['RZ_frc'][8] - pv['RZ_frc'][5])
    print(f"  BREAK_POT_V:   M={pv['M']:.3f}, Ec/Ei={pv['Ec_ratio']:.4f} ({pv['Ec_ratio']/base['Ec_ratio']:.1f}x OPT_BASE!), "
          f"dRZ_frc(n=6..9)={pv_frc_n8:+.2e} (vs OPT {base_frc_n8:+.2e}), "
          f"PiE[4..7]={pv_piE:+.2e}, PiZ[9..18]={pv_piZ:+.2e}")
    assert pv['Ec_ratio'] > 1.0 and abs(pv_piE) < 0.05 * abs(base_piE) and abs(pv_piZ) < 0.25 * base_piZ

    sl = res['BREAK_SMALL_L']['avgs']['AVG']
    sl_nell = float(np.sqrt(sl['Nv']))
    sl_n_arr = np.arange(1, len(sl['Ei']) + 1)
    sl_slope, _ = fit_slope(sl_n_arr, sl['Ei'], 7, 16)
    print(f"  BREAK_SMALL_L: L=256 xi, n_f=6, n_ell={sl_nell:.1f}, slope[7..16]={sl_slope:.2f}, "
          f"PiZ[7,10,14]={sl['Pi_Z'][6]:+.2e},{sl['Pi_Z'][9]:+.2e},{sl['Pi_Z'][13]:+.2e}")
    assert sl_nell < 20.0 and sl_slope > -1.8 and sl['Pi_Z'][13] < 0.25 * max(sl['Pi_Z'][6], 1e-30)

    print()
    verify_module_4()

    total_time = time.perf_counter() - t_global
    print("=" * 100)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total wall-clock time: {total_time:.2f} s (< 300 s limit).")
    print("=" * 100)
    assert total_time < 300.0


if __name__ == "__main__":
    main()
