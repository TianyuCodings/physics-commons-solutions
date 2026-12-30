#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000744 (Revision Round 2, Issue #11582):
"Coexisting energy and enstrophy cascades in two-dimensional quantum turbulence"

Self-contained, offline, deterministic, single-core serial execution (workers=1).
Uses Python 3 stdlib + numpy + scipy ONLY. Runs in under 5 minutes on 1 CPU core.

Reproduces every analytical identity, numerical simulation, budget audit,
forcing-localization audit, Challenge #4548 check, convergence test, breakdown test,
core-baroclinic stability bifurcation, and transparent literature scaling consistency
audit in SOLUTION.md, README.md, and CHANGES.md.
"""
import os
for _env in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

import time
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
    """Plaquette 2*pi phase-winding vortex counter."""
    ang = np.angle(psi.astype(np.complex128, copy=False))
    def wrap(d):
        return (d + np.pi) % (2.0 * np.pi) - np.pi
    a_x = np.roll(ang, -1, axis=0)
    a_xy = np.roll(a_x, -1, axis=1)
    a_y = np.roll(ang, -1, axis=1)
    wind = np.rint(
        (wrap(a_x - ang) + wrap(a_xy - a_x) + wrap(a_y - a_xy) + wrap(ang - a_y)) / (2.0 * np.pi)
    ).astype(np.int32)
    return int(np.sum(wind > 0)), int(np.sum(wind < 0))


def upsample_k(arr, pad_factor):
    arr64 = arr.astype(np.float64 if np.isrealobj(arr) else np.complex128, copy=False)
    if pad_factor == 1:
        return arr64
    N0 = arr64.shape[0]
    N = N0 * pad_factor
    h = N0 // 2
    if np.isrealobj(arr64):
        ah = fft.rfft2(arr64, workers=1)
        ph = np.zeros((N, N // 2 + 1), dtype=np.complex128)
        ph[:h, :h] = ah[:h, :h]
        ph[-h:, :h] = ah[-h:, :h]
        return fft.irfft2(ph, s=(N, N), workers=1) * (pad_factor ** 2)
    ah = fft.fft2(arr64, workers=1)
    ph = np.zeros((N, N), dtype=np.complex128)
    ph[:h, :h] = ah[:h, :h]
    ph[:h, -h:] = ah[:h, -h:]
    ph[-h:, :h] = ah[-h:, :h]
    ph[-h:, -h:] = ah[-h:, -h:]
    return fft.ifft2(ph, workers=1) * (pad_factor ** 2)


def place_periodic_vortices(X, Y, L, positions, charges, xi=1.0):
    """Periodic multi-vortex wavefunction on [0, L)^2 via Jacobi theta_1."""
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


def make_narrow_shell_velocity(N, KX, KY, K, dk, n_f, v_rms, rng, width=0.6):
    """Divergence-free narrow-shell random velocity via real irfft2."""
    nh = N // 2 + 1
    KXr = KX[:, :nh]
    KYr = KY[:, :nh]
    Kr = K[:, :nh]
    mask = (Kr >= (n_f - width) * dk) & (Kr <= (n_f + width) * dk)
    sh = np.zeros((N, nh), dtype=np.complex128)
    idx = np.nonzero(mask)
    sh[idx] = rng.standard_normal(len(idx[0])) + 1j * rng.standard_normal(len(idx[0]))
    sh[N//2 + 1:, 0] = np.conj(sh[1:N//2, 0][::-1])
    sh[0, 0] = sh[0, 0].real
    sh[N//2, 0] = sh[N//2, 0].real
    vx = fft.irfft2((1j * KYr * sh).astype(np.complex64), s=(N, N), workers=1).astype(np.float64)
    vy = fft.irfft2((-1j * KXr * sh).astype(np.complex64), s=(N, N), workers=1).astype(np.float64)
    cur = np.sqrt(np.mean(vx**2 + vy**2))
    if cur > 0:
        vx *= v_rms / cur
        vy *= v_rms / cur
    return vx, vy


def imprint_reeves_vortices(N, L, KX, KY, K2, K, dk, n_f, M_target, rng, argl_steps=45, dt_argl=0.12):
    """
    Reeves-style narrow-shell rejection-sampled 100%-polarized vortex configuration
    with Jacobi theta_1 periodic phase + brief ARGL healing.
    """
    vx_t, vy_t = make_narrow_shell_velocity(N, KX, KY, K, dk, n_f, M_target, rng, width=0.6)
    omega_t = fft.ifft2(
        1j * KX * fft.fft2(vy_t, workers=1) - 1j * KY * fft.fft2(vx_t, workers=1), workers=1
    ).real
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
        psi_ch = fft.fft2(psi_c, workers=1)
        psi_h = np.zeros((N, N), dtype=np.complex128)
        h = Nc // 2
        psi_h[:h, :h] = psi_ch[:h, :h]
        psi_h[:h, -h:] = psi_ch[:h, -h:]
        psi_h[-h:, :h] = psi_ch[-h:, :h]
        psi_h[-h:, -h:] = psi_ch[-h:, -h:]
        psi = (fft.ifft2(psi_h, workers=1) * ((N / Nc) ** 2)).astype(np.complex64)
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
        psi = fft.ifft2(lin_half * fft.fft2(psi, workers=1, overwrite_x=True), workers=1, overwrite_x=True)
        px, py = grad_fd4_fast(psi, inv12dx)
        psi_m = psi + dt_h * (vx_f * px + vy_f * py)
        px_m, py_m = grad_fd4_fast(psi_m, inv12dx)
        psi += dt_c * (vx_f * px_m + vy_f * py_m)
        n0 = psi.real * psi.real + psi.imag * psi.imag
        psi *= np.sqrt(a_f / np.maximum(n0 + (a_f - n0) * exp_f, ceps))
        psi = fft.ifft2(lin_half * fft.fft2(psi, workers=1, overwrite_x=True), workers=1, overwrite_x=True)
    return psi.astype(np.complex128)


def compute_padded_budget(psi, L, dk, gamma=0.0, vfx=None, vfy=None,
                          virx=None, viry=None, Vpot=None, Vpot_ir=None,
                          Lambda=1.0, pad=2):
    """
    Double-precision resolved energy and enstrophy budgets on Fourier-upsampled grid
    (pad=2 suppresses non-polynomial core-division aliasing in w = Im(psi* grad psi)/|psi|).
    Uses rfft2/irfft2 for real fields (algebraically identical for all resolved modes k <= Lambda).
    Normalized per unit area: E^i(Lambda) = 0.5 <|u|^2>, Z(Lambda) = 0.5 <zeta^2>.
    """
    N0 = psi.shape[0]
    psi_p    = upsample_k(psi, pad)
    vfx_p    = upsample_k(vfx, pad)     if vfx     is not None else None
    vfy_p    = upsample_k(vfy, pad)     if vfy     is not None else None
    virx_p   = upsample_k(virx, pad)    if virx    is not None else None
    viry_p   = upsample_k(viry, pad)    if viry    is not None else None
    V_p      = upsample_k(Vpot, pad)    if Vpot    is not None else None
    Vir_p    = upsample_k(Vpot_ir, pad) if Vpot_ir is not None else None
    N = N0 * pad
    nh = N // 2 + 1

    dx = L / N
    k1d = 2.0 * np.pi * fft.fftfreq(N, d=dx)
    k1r = 2.0 * np.pi * fft.rfftfreq(N, d=dx)
    KX, KY = np.meshgrid(k1d, k1d, indexing='ij')
    K2 = KX**2 + KY**2
    KXr, KYr = np.meshgrid(k1d, k1r, indexing='ij')
    K2r = KXr**2 + KYr**2
    Kr = np.sqrt(K2r)
    kshell_r = np.rint(Kr / dk).astype(np.int32)
    invK2r = np.where(K2r > 0, 1.0 / np.where(K2r > 0, K2r, 1.0), 0.0)
    maskLr = (Kr <= Lambda) & (Kr > 0)
    mult = np.full((1, nh), 2.0, dtype=np.float64)
    mult[0, 0] = 1.0
    if N % 2 == 0:
        mult[0, -1] = 1.0
    wnorm = mult / (N**4)

    psih = fft.fft2(psi_p, workers=1)
    px = fft.ifft2(1j * KX * psih, workers=1)
    py = fft.ifft2(1j * KY * psih, workers=1)
    ap = np.abs(psi_p)
    inv = np.where(ap > 1e-12, 1.0 / np.maximum(ap, 1e-12), 0.0)
    jx = np.imag(np.conj(psi_p) * px)
    jy = np.imag(np.conj(psi_p) * py)
    wx, wy = jx * inv, jy * inv

    wxh = fft.rfft2(wx, workers=1)
    wyh = fft.rfft2(wy, workers=1)
    kd = KXr * wxh + KYr * wyh
    wsxh = wxh - KXr * kd * invK2r
    wsyh = wyh - KYr * kd * invK2r
    wcxh, wcyh = wxh - wsxh, wyh - wsyh

    uxh = np.where(maskLr, wsxh, 0.0)
    uyh = np.where(maskLr, wsyh, 0.0)
    ux = fft.irfft2(uxh, s=(N, N), workers=1)
    uy = fft.irfft2(uyh, s=(N, N), workers=1)
    wLxh = np.where(maskLr, wxh, 0.0)
    wLyh = np.where(maskLr, wyh, 0.0)
    wLx = fft.irfft2(wLxh, s=(N, N), workers=1)
    wLy = fft.irfft2(wLyh, s=(N, N), workers=1)

    def T_adv_hat(ax, ay, axh, ayh):
        axx = fft.irfft2(1j * KXr * axh, s=(N, N), workers=1)
        axy = fft.irfft2(1j * KYr * axh, s=(N, N), workers=1)
        ayx = fft.irfft2(1j * KXr * ayh, s=(N, N), workers=1)
        ayy = fft.irfft2(1j * KYr * ayh, s=(N, N), workers=1)
        diva = axx + ayy
        return (fft.rfft2(-(ax * axx + ay * axy) - 0.5 * ax * diva, workers=1),
                fft.rfft2(-(ax * ayx + ay * ayy) - 0.5 * ay * diva, workers=1))

    def projL_sol(fxh, fyh):
        kdf = KXr * fxh + KYr * fyh
        return (np.where(maskLr, fxh - KXr * kdf * invK2r, 0.0),
                np.where(maskLr, fyh - KYr * kdf * invK2r, 0.0))

    Au_raw_xh, Au_raw_yh = T_adv_hat(ux, uy, uxh, uyh)
    Auxh, Auyh = projL_sol(Au_raw_xh, Au_raw_yh)
    TwL_xh, TwL_yh = T_adv_hat(wLx, wLy, wLxh, wLyh)
    Ru_comp_xh, Ru_comp_yh = projL_sol(TwL_xh - Au_raw_xh, TwL_yh - Au_raw_yh)

    def dtw_hat(dt_psi):
        dt_psih = fft.fft2(dt_psi, workers=1)
        dt_px = fft.ifft2(1j * KX * dt_psih, workers=1)
        dt_py = fft.ifft2(1j * KY * dt_psih, workers=1)
        dt_jx = np.imag(np.conj(dt_psi) * px + np.conj(psi_p) * dt_px)
        dt_jy = np.imag(np.conj(dt_psi) * py + np.conj(psi_p) * dt_py)
        dt_abs = np.real(np.conj(psi_p) * dt_psi) * inv
        return (fft.rfft2(dt_jx * inv - jx * dt_abs * (inv**2), workers=1),
                fft.rfft2(dt_jy * inv - jy * dt_abs * (inv**2), workers=1))

    H_GP_psi = fft.ifft2(0.5 * K2 * psih, workers=1) + (ap**2 - 1.0) * psi_p
    dtw_cons_xh, dtw_cons_yh = dtw_hat(-1j * H_GP_psi)
    Ru_uvcore_xh, Ru_uvcore_yh = projL_sol(dtw_cons_xh - TwL_xh, dtw_cons_yh - TwL_yh)
    Ru_baro_xh, Ru_baro_yh = projL_sol(*dtw_hat(-1j * (ap**2 - 1.0) * psi_p))
    Ru_damp_xh, Ru_damp_yh = (
        projL_sol(*dtw_hat(-gamma * H_GP_psi)) if gamma > 0 else (np.zeros_like(uxh), np.zeros_like(uyh))
    )

    if V_p is not None:
        Ru_frc_xh, Ru_frc_yh = projL_sol(*dtw_hat(-1j * V_p * psi_p))
    elif gamma > 0 and vfx_p is not None:
        vf2 = vfx_p**2 + vfy_p**2
        dt_f = -1j * gamma * (vfx_p * px + vfy_p * py) - 0.5 * gamma * (vf2 - np.mean(vf2)) * psi_p
        Ru_frc_xh, Ru_frc_yh = projL_sol(*dtw_hat(dt_f))
    else:
        Ru_frc_xh = Ru_frc_yh = np.zeros_like(uxh)

    if Vir_p is not None:
        Ru_ir_xh, Ru_ir_yh = projL_sol(*dtw_hat(-1j * Vir_p * psi_p))
    elif gamma > 0 and virx_p is not None:
        vir2 = virx_p**2 + viry_p**2
        cross = (vfx_p * virx_p + vfy_p * viry_p) if vfx_p is not None else np.zeros_like(vir2)
        dt_ir = (
            -1j * gamma * (virx_p * px + viry_p * py)
            - gamma * (0.5 * (vir2 - np.mean(vir2)) + (cross - np.mean(cross))) * psi_p
        )
        Ru_ir_xh, Ru_ir_yh = projL_sol(*dtw_hat(dt_ir))
    else:
        Ru_ir_xh = Ru_ir_yh = np.zeros_like(uxh)

    nmax = int(np.floor(Lambda / dk)) + 1
    ks_flat = kshell_r.ravel()
    def ssum(arr):
        return np.bincount(ks_flat, weights=arr.ravel(), minlength=nmax+2)[1:nmax+1]
    def cum_EZ(fxh, fyh):
        tE = np.real(np.conj(uxh) * fxh + np.conj(uyh) * fyh) * wnorm
        return np.cumsum(ssum(tE)), np.cumsum(ssum(K2r * tE))

    ek_i = 0.5 * (np.abs(wsxh)**2 + np.abs(wsyh)**2) * wnorm
    ek_c = 0.5 * (np.abs(wcxh)**2 + np.abs(wcyh)**2) * wnorm
    ek_iL = 0.5 * (np.abs(uxh)**2 + np.abs(uyh)**2) * wnorm
    Ei = ssum(ek_i) / dk
    E_cum = np.cumsum(ssum(ek_iL))
    Z_cum = np.cumsum(ssum(K2r * ek_iL))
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
        'Ei': Ei, 'E_cum': E_cum, 'Z_cum': Z_cum,
        'Pi_E': -neg_PiE, 'Pi_Z': -neg_PiZ,
        'RE_cmp': RE_cmp, 'RZ_cmp': RZ_cmp,
        'RE_uvc': RE_uvc, 'RZ_uvc': RZ_uvc,
        'RE_dmp': RE_dmp, 'RZ_dmp': RZ_dmp,
        'RE_frc': RE_frc, 'RZ_frc': RZ_frc,
        'RE_ir': RE_ir, 'RZ_ir': RZ_ir,
        'RZ_baro': RZ_baro,
        'M': np.sqrt(2.0 * Ei_tot), 'Ec_ratio': Ec_tot / max(Ei_tot, 1e-30),
        'Nv': npos + nneg, 'mean_n': float(np.mean(ap**2))
    }


def fit_slope(n_arr, E_arr, n1, n2):
    m = (n_arr >= n1) & (n_arr <= n2) & (E_arr > 0)
    x, y = np.log(n_arr[m]), np.log(E_arr[m])
    slope, intercept = np.polyfit(x, y, 1)
    yfit = slope * x + intercept
    r2 = 1.0 - np.sum((y - yfit)**2) / np.sum((y - np.mean(y))**2)
    return float(slope), float(r2)


# =============================================================================
# MODULE 1: Exact PDE Identities (Theorem 1), Corrected Eq. (11),
#           Barotropic Padding Convergence, and Challenge #4548
# =============================================================================

def verify_module_1():
    print("=" * 100)
    print("MODULE 1: Theorem 1 Exact Budgets, Corrected Eq. (11), Padding Convergence & Challenge #4548")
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

    lin_err = float(np.max(np.hypot(
        dtw_tot[0] - (dtw_c[0]+dtw_p[0]+dtw_d[0]+dtw_f[0]),
        dtw_tot[1] - (dtw_c[1]+dtw_p[1]+dtw_d[1]+dtw_f[1])
    )))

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
    print(f"       Periodic conservation: |Pi_E(Lam)|/E={PiE_Lam_rel:.2e}, |Pi_Z(Lam)|/Z={PiZ_Lam_rel:.2e}")
    print(f"       RK4 FD dynamic closure (K=0.2..1.0): max rel err E={max_rel_E:.2e}, Z={max_rel_Z:.2e}")
    assert lin_err < 1e-13 and curl_id_err < 1e-13 and alg_closure_err < 1e-13
    assert PiE_Lam_rel < 1e-15 and PiZ_Lam_rel < 1e-15
    assert max_rel_E < 1e-6 and max_rel_Z < 1e-6

    # 1A-Eq11: Direct machine-precision verification of corrected Eq. (11) (1/(4*sqrt(n)) vs old 1/(2*sqrt(n)))
    N11, L11 = 128, 32.0
    dx11, _, KX11, KY11, K211, _, _ = make_grid(N11, L11)
    x11 = np.arange(N11) * dx11
    X11, Y11 = np.meshgrid(x11, x11, indexing='ij')
    n11 = 1.0 + 0.25 * np.cos(2*np.pi*X11/L11) * np.sin(2*np.pi*2*Y11/L11) + 0.15 * np.sin(2*np.pi*(X11+Y11)/L11)
    th11 = 0.4 * np.sin(2*np.pi*X11/L11) + 0.3 * np.cos(2*np.pi*(2*X11-Y11)/L11)
    psi11 = np.sqrt(n11) * np.exp(1j * th11)
    def grad11(f):
        fh = fft.fft2(f)
        return fft.ifft2(1j * KX11 * fh), fft.ifft2(1j * KY11 * fh)
    psh11 = fft.fft2(psi11)
    px11, py11 = fft.ifft2(1j * KX11 * psh11), fft.ifft2(1j * KY11 * psh11)
    dt_psi11 = -1j * (fft.ifft2(0.5 * K211 * psh11) + (n11 - 1.0) * psi11)
    ap11 = np.sqrt(n11)
    jx11, jy11 = np.imag(np.conj(psi11)*px11), np.imag(np.conj(psi11)*py11)
    wx11, wy11 = jx11/ap11, jy11/ap11
    dt_psh11 = fft.fft2(dt_psi11)
    dpx11, dpy11 = fft.ifft2(1j * KX11 * dt_psh11), fft.ifft2(1j * KY11 * dt_psh11)
    djx11 = np.imag(np.conj(dt_psi11)*px11 + np.conj(psi11)*dpx11)
    djy11 = np.imag(np.conj(dt_psi11)*py11 + np.conj(psi11)*dpy11)
    dap11 = np.real(np.conj(psi11)*dt_psi11)/ap11
    dtw11_x = djx11/ap11 - jx11*dap11/(ap11**2)
    dtw11_y = djy11/ap11 - jy11*dap11/(ap11**2)

    n32x, n32y = grad11(n11**1.5)
    baro11_x, baro11_y = -(2.0/3.0)*n32x.real, -(2.0/3.0)*n32y.real
    wxx, wxy = grad11(wx11); wxx, wxy = wxx.real, wxy.real
    wyx, wyy = grad11(wy11); wyx, wyy = wyx.real, wyy.real
    divw = wxx + wyy
    Tadv11_x = -(wx11*wxx + wy11*wxy) - 0.5*wx11*divw
    Tadv11_y = -(wx11*wyx + wy11*wyy) - 0.5*wy11*divw
    lnn11 = np.log(n11)
    gx_lnn, gy_lnn = grad11(lnn11); gx_lnn, gy_lnn = gx_lnn.real, gy_lnn.real
    wdotg = wx11*gx_lnn + wy11*gy_lnn
    extra_x, extra_y = wx11*wdotg/ap11, wy11*wdotg/ap11
    hxx, hxy = grad11(gx_lnn); hxx, hxy = hxx.real, hxy.real
    hyx, hyy = grad11(gy_lnn); hyx, hyy = hyx.real, hyy.real
    sxx_x, _ = grad11(n11*hxx); _, sxy_y = grad11(n11*hxy)
    syx_x, _ = grad11(n11*hyx); _, syy_y = grad11(n11*hyy)
    qp_x = (sxx_x.real + sxy_y.real) / (4.0*ap11)
    qp_y = (syx_x.real + syy_y.real) / (4.0*ap11)

    err_eq11_quarter = float(np.max(np.hypot(
        dtw11_x - (baro11_x + Tadv11_x/ap11 + 0.25*extra_x + qp_x),
        dtw11_y - (baro11_y + Tadv11_y/ap11 + 0.25*extra_y + qp_y)
    )))
    err_eq11_half = float(np.max(np.hypot(
        dtw11_x - (baro11_x + Tadv11_x/ap11 + 0.50*extra_x + qp_x),
        dtw11_y - (baro11_y + Tadv11_y/ap11 + 0.50*extra_y + qp_y)
    )))
    print(f"  [1A-Eq11] Corrected Eq. (11) pointwise check: coeff=1/4 -> err={err_eq11_quarter:.3e} | "
          f"old erroneous coeff=1/2 -> err={err_eq11_half:.3e}")
    assert err_eq11_quarter < 1e-11 and err_eq11_half > 1e-4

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
        bd = compute_padded_budget(psi0, L0, dk0, gamma=0.0, pad=pad)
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
    bd4 = compute_padded_budget(psi4, L, dk, gamma=0.0, pad=2)
    idx4 = int(np.rint(0.30 / dk)) - 1
    dZ4_adv = float(-bd4['Pi_Z'][idx4])
    dZ4_nonadv = float(bd4['RZ_cmp'][idx4] + bd4['RZ_uvc'][idx4])
    adv_frac_4548 = abs(dZ4_adv) / max(abs(dZ4_adv) + abs(dZ4_nonadv), 1e-30)

    ratio_24_2 = Z_d_gpe[24.0] / Z_d_gpe[2.0]
    print(f"  [1C] Challenge #4548 fixed-count (N=2) Z(K=0.25; d): "
          f"d=2:{Z_d_gpe[2.0]:.4f} (PV:{Z_d_pv[2.0]:.4f}), d=8:{Z_d_gpe[8.0]:.4f} (PV:{Z_d_pv[8.0]:.4f}), "
          f"d=24:{Z_d_gpe[24.0]:.4f} (PV:{Z_d_pv[24.0]:.4f}) -> {ratio_24_2:.1f}x variation at fixed N=2")
    print(f"       Dynamic strained 4-vortex state (fixed N={n4p+n4m}, K=0.30): "
          f"-Pi_Z={dZ4_adv:+.3e}, R_nonadv={dZ4_nonadv:+.3e}, |Pi_Z|/(|Pi_Z|+|R|)={adv_frac_4548:.3f}")
    assert ratio_24_2 > 40.0 and abs(Z_d_gpe[24.0] - Z_d_pv[24.0]) / Z_d_pv[24.0] < 0.05
    assert adv_frac_4548 > 0.70
    print(f"  Module 1 PASSED in {time.perf_counter()-t0:.2f} s.\n")


# =============================================================================
# MODULE 2: Theorem 2A & 2B Exact Forcing Identities + Full-Spectrum
#           Localization Audit (Galilean Reservoir vs Core-Baroclinic)
# =============================================================================

def verify_module_2():
    print("=" * 100)
    print("MODULE 2: Theorem 2A/2B Exact Forcing Identities & Full-Spectrum Localization Audit")
    print("=" * 100)
    t0 = time.perf_counter()

    # 2A. Exact pointwise identities for scalar potential (Theorem 2A) and Galilean reservoir (Theorem 2B)
    N, L = 128, 32.0
    dx, dk, KX, KY, K2, K, _ = make_grid(N, L)
    x = np.arange(N) * dx
    X, Y = np.meshgrid(x, x, indexing='ij')
    invK2 = np.where(K2 > 0, 1.0 / np.where(K2 > 0, K2, 1.0), 0.0)
    n = 1.0 + 0.25 * np.cos(2*np.pi*X/L) * np.sin(2*np.pi*2*Y/L) + 0.15 * np.sin(2*np.pi*(X+Y)/L)
    theta = 0.4 * np.sin(2*np.pi*X/L) + 0.3 * np.cos(2*np.pi*(2*X-Y)/L)
    psi = np.sqrt(n) * np.exp(1j * theta)
    V = 0.05 * np.cos(2*np.pi*2*X/L) * np.sin(2*np.pi*3*Y/L)
    sf = 0.20 * np.sin(2*np.pi*(2*X+Y)/L) + 0.15 * np.cos(2*np.pi*(X-3*Y)/L)
    vnx = fft.ifft2(1j * KY * fft.fft2(sf)).real
    vny = fft.ifft2(-1j * KX * fft.fft2(sf)).real
    gamma = 0.01

    def grad_c(f):
        fh = fft.fft2(f)
        return fft.ifft2(1j * KX * fh), fft.ifft2(1j * KY * fh)

    def dtw_exact(dt_ps):
        psh = fft.fft2(psi)
        px, py = fft.ifft2(1j * KX * psh), fft.ifft2(1j * KY * psh)
        dt_psh = fft.fft2(dt_ps)
        dpx, dpy = fft.ifft2(1j * KX * dt_psh), fft.ifft2(1j * KY * dt_psh)
        ap = np.abs(psi)
        jx, jy = np.imag(np.conj(psi)*px), np.imag(np.conj(psi)*py)
        djx = np.imag(np.conj(dt_ps)*px + np.conj(psi)*dpx)
        djy = np.imag(np.conj(dt_ps)*py + np.conj(psi)*dpy)
        dap = np.real(np.conj(psi)*dt_ps)/ap
        return djx/ap - jx*dap/(ap**2), djy/ap - jy*dap/(ap**2)

    gVx, gVy = grad_c(V); gVx, gVy = gVx.real, gVy.real
    dtw_V = dtw_exact(-1j * V * psi)
    err_2A = float(np.max(np.hypot(dtw_V[0] + np.sqrt(n)*gVx, dtw_V[1] + np.sqrt(n)*gVy)))
    gVxh, gVyh = fft.fft2(-gVx), fft.fft2(-gVy)
    kdV = KX * gVxh + KY * gVyh
    err_2A_unif = float(np.max(np.hypot(
        fft.ifft2(gVxh - KX*kdV*invK2).real, fft.ifft2(gVyh - KY*kdV*invK2).real
    )))

    psh = fft.fft2(psi)
    px, py = fft.ifft2(1j * KX * psh), fft.ifft2(1j * KY * psh)
    vn2 = vnx**2 + vny**2
    dt_res = -1j * gamma * (vnx*px + vny*py) - 0.5 * gamma * (vn2 - np.mean(vn2)) * psi
    dtw_res = dtw_exact(dt_res)
    ap = np.sqrt(n)
    jx, jy = np.imag(np.conj(psi)*px), np.imag(np.conj(psi)*py)
    wx, wy = jx/ap, jy/ap
    vx, vy = jx/n, jy/n
    sigma = gamma*(vnx*vx + vny*vy) - 0.5*gamma*(vn2 - np.mean(vn2))
    gx_lnn, gy_lnn = grad_c(np.log(n))
    Phi = 0.5*gamma*(vnx*gx_lnn.real + vny*gy_lnn.real)
    gPx, gPy = grad_c(Phi)
    err_2B = float(np.max(np.hypot(
        dtw_res[0] - (sigma*wx - ap*gPx.real),
        dtw_res[1] - (sigma*wy - ap*gPy.real)
    )))

    # Core-baroclinic Magnus integrals: exact pi/3 (g=1) and 2*pi/15 (g=4*n*(1-n)^2)
    r = np.linspace(0.0, 40.0, 40000)
    b = 1.0 / 0.8249
    nr = (r**2) / (r**2 + b**2)
    dnr = 2.0 * r * b**2 / ((r**2 + b**2)**2)
    C_bare = float(np.pi * np.trapezoid((dnr**2) * r, r))
    C_poly = float(np.pi * np.trapezoid((4.0 * nr * (1.0 - nr)**2) * (dnr**2) * r, r))

    print(f"  [2A] Theorem 2A (scalar V): pointwise err={err_2A:.3e}, uniform-n P_sol(-grad V)={err_2A_unif:.3e}")
    print(f"       Theorem 2B (Galilean F_res = sigma*w - sqrt(n)*grad(Phi)): pointwise err={err_2B:.3e}")
    print(f"       Core Magnus constants: C_bare={C_bare:.6f} (exact pi/3={np.pi/3:.6f}), "
          f"C_poly={C_poly:.6f} (exact 2*pi/15={2*np.pi/15:.6f})")
    assert err_2A < 1e-13 and err_2A_unif < 1e-14 and err_2B < 1e-14
    assert abs(C_bare - np.pi/3.0) < 1e-4 and abs(C_poly - 2.0*np.pi/15.0) < 1e-4

    # 2B. Full-spectrum forcing localization audit on a turbulent multi-vortex 256^2 GPE state (n_f=6, n_max=40)
    Nt, Lt, n_f = 256, 256.0, 6
    dxt, dkt, KXt, KYt, K2t, Kt, _ = make_grid(Nt, Lt)
    rng = np.random.default_rng(42)
    psit = imprint_reeves_vortices(Nt, Lt, KXt, KYt, K2t, Kt, dkt, n_f=n_f, M_target=0.28, rng=rng)
    lin_h = np.exp((-0.5j - 0.004 * 0.5) * K2t * 0.25)
    for _ in range(300):
        psit = fft.ifft2(lin_h * fft.fft2(psit, workers=1), workers=1)
        psit *= np.exp((-1j - 0.004) * (np.abs(psit)**2 - 1.0) * 0.25)
    np_t, nn_t = count_vortices(psit)
    nmax_t = int(np.floor(1.0 / dkt)) + 1  # 41 -> shells 1..40 inside Lambda=1

    # Construct coherent narrow-shell v_f at n_f=6 (as in Galilean reservoir driving)
    psi_p = upsample_k(psit, 2)
    Np = Nt * 2
    dxp = Lt / Np
    k1 = 2.0 * np.pi * fft.fftfreq(Np, d=dxp)
    KXp, KYp = np.meshgrid(k1, k1, indexing='ij')
    K2p = KXp**2 + KYp**2
    Kp = np.sqrt(K2p)
    ks_p = np.rint(Kp / dkt).astype(np.int32)
    invK2p = np.where(K2p > 0, 1.0 / np.where(K2p > 0, K2p, 1.0), 0.0)
    maskL = (Kp <= 1.0) & (Kp > 0)
    norm_p = 1.0 / (Np**4)
    psih_p = fft.fft2(psi_p, workers=1)
    pxp, pyp = fft.ifft2(1j*KXp*psih_p, workers=1), fft.ifft2(1j*KYp*psih_p, workers=1)
    app = np.abs(psi_p)
    np_arr = app * app
    invp = np.where(app > 1e-12, 1.0 / np.maximum(app, 1e-12), 0.0)
    jxp, jyp = np.imag(np.conj(psi_p)*pxp), np.imag(np.conj(psi_p)*pyp)
    wxph, wyph = fft.fft2(jxp*invp, workers=1), fft.fft2(jyp*invp, workers=1)
    kdp = KXp*wxph + KYp*wyph
    uxph = np.where(maskL, wxph - KXp*kdp*invK2p, 0.0)
    uyph = np.where(maskL, wyph - KYp*kdp*invK2p, 0.0)

    mask_fp = (Kp >= (n_f - 0.6)*dkt) & (Kp <= (n_f + 0.6)*dkt)
    vfx_c = fft.ifft2(np.where(mask_fp, uxph, 0.0), workers=1).real
    vfy_c = fft.ifft2(np.where(mask_fp, uyph, 0.0), workers=1).real
    scale_v = 0.30 / np.sqrt(np.mean(vfx_c**2 + vfy_c**2))
    vfx_c *= scale_v
    vfy_c *= scale_v

    def eval_frc_EZ(dt_psi):
        dt_psih = fft.fft2(dt_psi, workers=1)
        dt_px, dt_py = fft.ifft2(1j*KXp*dt_psih, workers=1), fft.ifft2(1j*KYp*dt_psih, workers=1)
        djx = np.imag(np.conj(dt_psi)*pxp + np.conj(psi_p)*dt_px)
        djy = np.imag(np.conj(dt_psi)*pyp + np.conj(psi_p)*dt_py)
        da = np.real(np.conj(psi_p)*dt_psi) * invp
        fxh = fft.fft2(djx*invp - jxp*da*(invp**2), workers=1)
        fyh = fft.fft2(djy*invp - jyp*da*(invp**2), workers=1)
        kdf = KXp*fxh + KYp*fyh
        fxh = np.where(maskL, fxh - KXp*kdf*invK2p, 0.0)
        fyh = np.where(maskL, fyh - KYp*kdf*invK2p, 0.0)
        tE = np.real(np.conj(uxph)*fxh + np.conj(uyph)*fyh) * norm_p
        RE = np.cumsum(np.bincount(ks_p.ravel(), weights=tE.ravel(), minlength=nmax_t+2)[1:nmax_t+1])
        RZ = np.cumsum(np.bincount(ks_p.ravel(), weights=(K2p*tE).ravel(), minlength=nmax_t+2)[1:nmax_t+1])
        return RE, RZ

    gamma_t = 0.005
    vf2_c = vfx_c**2 + vfy_c**2
    dt_gal = -1j * gamma_t * (vfx_c*pxp + vfy_c*pyp) - 0.5 * gamma_t * (vf2_c - np.mean(vf2_c)) * psi_p
    c_N = float(np.mean(np.real(np.conj(psi_p)*dt_gal)) / np.mean(np_arr))
    dt_gal_nbal = dt_gal - c_N * psi_p
    # Core-baroclinic potential V_baro = 0.5*gamma_f*4*ns*(1-ns)^2*(vf.grad ns)
    nh_p = fft.fft2(np_arr, workers=1)
    gfil = np.exp(-0.5 * (0.75**2) * K2p)
    ns_p = np.clip(fft.ifft2(gfil * nh_p, workers=1).real, 0.0, 2.0)
    gnx_p = fft.ifft2(1j * KXp * gfil * nh_p, workers=1).real
    gny_p = fft.ifft2(1j * KYp * gfil * nh_p, workers=1).real
    V_baro = 0.5 * 0.85 * (4.0 * ns_p * ((1.0 - ns_p)**2)) * (vfx_c*gnx_p + vfy_c*gny_p)
    dt_baro = -1j * V_baro * psi_p

    kf2_t = (n_f * dkt)**2
    print(f"  [2B] Turbulent state (N=256^2, L=256 xi, Nv={np_t+nn_t}, n_f={n_f}, n_max=40, c_N={c_N:+.3e}):")
    audit = {}
    for label, dt_op in [
        ("Galilean F_res (original)",       dt_gal),
        ("Galilean F_res - c_N*psi (N-bal)", dt_gal_nbal),
        ("Core-baroclinic V_baro (g=4n(1-n)^2)", dt_baro),
    ]:
        RE, RZ = eval_frc_EZ(dt_op)
        dE_band = float(RE[6] - RE[3])  # shells n=5,6,7
        dZ_band = float(RZ[6] - RZ[3])
        narrow_ratio = (dZ_band / max(dE_band, 1e-30)) / kf2_t
        global_share_Z = dZ_band / max(abs(float(RZ[39])), 1e-30)
        dec_drift = abs(float(RZ[9] - RZ[6])) / max(abs(float(RZ[6])), 1e-30)  # n=7..10 (< 0.55 n_ell)
        uv_ratio = float(RZ[39]) / max(abs(float(RZ[6])), 1e-30)
        audit[label] = (narrow_ratio, global_share_Z, dec_drift, uv_ratio, RZ)
        print(f"    {label:38s}: RZ(4)={RZ[3]:+.2e}, RZ(7)={RZ[6]:+.2e}, RZ(10)={RZ[9]:+.2e}, RZ(15)={RZ[14]:+.2e}, RZ(40)={RZ[39]:+.2e}")
        print(f"      narrow dRZ/(kf^2 dRE)[5..7]={narrow_ratio:.3f} (tautological!) | "
              f"global share dRZ[5..7]/|RZ(40)|={global_share_Z:.3f} | drift[7..10]={dec_drift:.3f} | RZ(40)/RZ(7)={uv_ratio:+.2f}")

    # Assert key localization findings:
    # 1. Original Galilean has narrow ratio ~ 1.0 even though global share < 0.25 and RZ(40) > 4*RZ(7)!
    assert 0.90 < audit["Galilean F_res (original)"][0] < 1.10
    assert audit["Galilean F_res (original)"][1] < 0.25
    assert audit["Galilean F_res (original)"][3] > 4.0
    # 2. Global N-balancing improves share but STILL leaks > 50% outside forcing band and RZ(40) > 2*RZ(7)!
    assert audit["Galilean F_res - c_N*psi (N-bal)"][1] < 0.50
    assert audit["Galilean F_res - c_N*psi (N-bal)"][3] > 2.0
    # 3. Core-baroclinic V_baro removes multiplicative positive UV runaway (RZ(40) < RZ(7)) and cuts drift[7..10] below Galilean!
    assert audit["Core-baroclinic V_baro (g=4n(1-n)^2)"][2] < audit["Galilean F_res (original)"][2]
    assert audit["Core-baroclinic V_baro (g=4n(1-n)^2)"][3] < 0.0
    print(f"  Module 2 PASSED in {time.perf_counter()-t0:.2f} s.\n")


# =============================================================================
# Solvers for Module 3 (Galilean/Scalar dGPE and Core-Baroclinic dGPE)
# =============================================================================

def run_gpe_sim(cfg):
    """Strang-splitting 2D GPE solver (single-core serial, workers=1)."""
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
    use_fast_pade = cfg.get('use_fast_pade', True)

    t0 = time.perf_counter()
    rng = np.random.default_rng(cfg['seed'])
    dx, dk, KX, KY, K2, K, _ = make_grid(N, L)
    inv12dx = 1.0 / (12.0 * dx)
    psi64 = imprint_reeves_vortices(N, L, KX, KY, K2, K, dk, n_f=n_f, M_target=M0,
                                    rng=rng, argl_steps=45, dt_argl=0.12)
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
        vfx_r, vfy_r = make_narrow_shell_velocity(N, KX, KY, K, dk, n_f, vf_amp, rng, width=0.6)
    if has_V:
        sh = np.zeros((N, N), dtype=np.complex128)
        idx = np.nonzero(mask_f)
        sh[idx] = rng.standard_normal(len(idx[0])) + 1j * rng.standard_normal(len(idx[0]))
        Vpot = fft.ifft2(sh, workers=1).real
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
        c12, c36, c2, c1 = np.float32(12.0), np.float32(36.0), np.float32(2.0), np.float32(1.0)
        neg_half_dt, neg_dt, ceps = np.float32(-0.5 * dt), np.float32(-dt), np.float32(1e-20)
        a_const = np.ones((N, N), dtype=np.float32)
        exp_ga_const = np.full((N, N), np.exp(-2.0 * gamma * dt), dtype=np.float32)

    win_acc = {w[0]: {'acc': None, 'n': 0, 'Ef': None, 'Zf': None, 'tf': None, 'El': None, 'Zl': None, 'tl': None}
               for w in windows}
    history = []

    psi = fft.ifft2(lin_half * fft.fft2(psi, workers=1, overwrite_x=True), workers=1, overwrite_x=True)
    for step in range(1, n_steps + 1):
        t_cur = step * dt
        if (step - 1) % refresh == 0:
            if vf_amp > 0:
                nx, ny = make_narrow_shell_velocity(N, KX, KY, K, dk, n_f, vf_amp, rng, width=0.6)
                vfx_r = c_ou * vfx_r + s_ou * nx
                vfy_r = c_ou * vfy_r + s_ou * ny
            if has_V:
                sh = np.zeros((N, N), dtype=np.complex128)
                idx = np.nonzero(mask_f)
                sh[idx] = rng.standard_normal(len(idx[0])) + 1j * rng.standard_normal(len(idx[0]))
                Vn = fft.ifft2(sh, workers=1).real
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
                    wxh = fft.rfft2((psi.real * px_u.imag - psi.imag * px_u.real) * inv, workers=1)
                    wyh = fft.rfft2((psi.real * py_u.imag - psi.imag * py_u.real) * inv, workers=1)
                    kd = KX_r * wxh + KY_r * wyh
                    wsxh = wxh - KX_r * kd * invK2_r
                    wsyh = wyh - KY_r * kd * invK2_r
                    if c_coh > 0.0:
                        vfx += c_coh * fft.irfft2(np.where(mask_f_r, wsxh, 0.0), s=(N, N), workers=1).astype(np.float64)
                        vfy += c_coh * fft.irfft2(np.where(mask_f_r, wsyh, 0.0), s=(N, N), workers=1).astype(np.float64)
                    if lambda_ir > 0.0:
                        virx = -lambda_ir * fft.irfft2(np.where(mask_ir_r, wsxh, 0.0), s=(N, N), workers=1).astype(np.float64)
                        viry = -lambda_ir * fft.irfft2(np.where(mask_ir_r, wsyh, 0.0), s=(N, N), workers=1).astype(np.float64)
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
        is_hist = (step % cfg.get('hist_every', 1200) == 0) or (step == n_steps)
        if active_wins or is_hist:
            psi = fft.ifft2(lin_half * fft.fft2(psi, workers=1, overwrite_x=True), workers=1, overwrite_x=True)
            d = compute_padded_budget(
                psi.astype(np.complex128), L, dk, gamma=gamma,
                vfx=vfx if (has_vn and (vf_amp > 0 or c_coh > 0)) else None,
                vfy=vfy if (has_vn and (vf_amp > 0 or c_coh > 0)) else None,
                virx=virx if lambda_ir > 0 else None,
                viry=viry if lambda_ir > 0 else None,
                Vpot=Vpot if has_V else None,
                pad=pad_diag
            )
            for wn in active_wins:
                slot = win_acc[wn]
                if slot['acc'] is None:
                    slot['acc'] = {k: np.array(v, dtype=np.float64) for k, v in d.items()}
                    slot['Ef'], slot['Zf'], slot['tf'] = d['E_cum'].copy(), d['Z_cum'].copy(), t_cur
                else:
                    for k in slot['acc']:
                        slot['acc'][k] += d[k]
                slot['El'], slot['Zl'], slot['tl'] = d['E_cum'].copy(), d['Z_cum'].copy(), t_cur
                slot['n'] += 1
            if is_hist:
                n_pk = int(np.argmax(d['Ei'][:20]) + 1)
                history.append((t_cur, float(d['M']), int(d['Nv']), float(d['Ec_ratio']), float(d['mean_n']), n_pk))
            if step < n_steps:
                psi = fft.ifft2(lin_half * fft.fft2(psi, workers=1, overwrite_x=True), workers=1, overwrite_x=True)
        else:
            psi = fft.ifft2(lin_full * fft.fft2(psi, workers=1, overwrite_x=True), workers=1, overwrite_x=True)

    avgs = {}
    for wn, slot in win_acc.items():
        avg = {k: v / slot['n'] for k, v in slot['acc'].items()}
        avg['dE_emp'] = (slot['El'] - slot['Ef']) / max(slot['tl'] - slot['tf'], 1e-12)
        avg['dZ_emp'] = (slot['Zl'] - slot['Zf']) / max(slot['tl'] - slot['tf'], 1e-12)
        avgs[wn] = avg
    return {
        'name': name, 'cfg': cfg, 'dk': dk, 'elapsed': time.perf_counter() - t0,
        'Nv_init': Nv_init, 'history': history, 'avgs': avgs
    }


def run_core_baro_sim(cfg):
    """Density-preserving core-localized baroclinic mutual-friction dGPE solver (single-core serial)."""
    name = cfg['name']
    N, L, n_f, M0, gamma0 = cfg['N'], cfg['L'], cfg['n_f'], cfg['M0'], cfg['gamma0']
    gamma_f, gamma_ir = cfg['gamma_f'], cfg['gamma_ir']
    sigma_n, V_max = cfg['sigma_n'], cfg['V_max']
    c_coh, vf_amp, vf_cap, k_ir = cfg['c_coh'], cfg['vf_amp'], cfg['vf_cap'], cfg['k_ir']
    n_steps, dt, dt_ref, tau_f = cfg['n_steps'], cfg['dt'], cfg['dt_ref'], cfg['tau_f']
    refresh = max(int(round(dt_ref / dt)), 1)
    windows = cfg['windows']

    t0 = time.perf_counter()
    rng = np.random.default_rng(cfg['seed'])
    dx, dk, KX, KY, K2, K, _ = make_grid(N, L)
    inv12dx = 1.0 / (12.0 * dx)
    psi64 = imprint_reeves_vortices(N, L, KX, KY, K2, K, dk, n_f=n_f, M_target=M0,
                                    rng=rng, argl_steps=45, dt_argl=0.12)
    n0p, n0m = count_vortices(psi64)
    Nv_init = n0p + n0m

    psi = np.ascontiguousarray(psi64, dtype=np.complex64)
    lin_half = np.exp((-1j - gamma0) * 0.25 * K2 * dt).astype(np.complex64)
    lin_full = np.exp((-1j - gamma0) * 0.5 * K2 * dt).astype(np.complex64)
    nh = N // 2 + 1
    mask_f_r = (K[:, :nh] >= (n_f - 0.6) * dk) & (K[:, :nh] <= (n_f + 0.6) * dk)
    mask_ir_r = (K[:, :nh] <= k_ir * dk) & (K[:, :nh] > 0)
    invK2_r = np.where(K2[:, :nh] > 0, 1.0 / np.where(K2[:, :nh] > 0, K2[:, :nh], 1.0), 0.0).astype(np.float32)
    KX_r, KY_r = KX[:, :nh].astype(np.float32), KY[:, :nh].astype(np.float32)
    gfil_r = np.exp(-0.5 * (sigma_n**2) * K2[:, :nh]).astype(np.float32)
    iKX_gf = (1j * KX_r * gfil_r).astype(np.complex64)
    iKY_gf = (1j * KY_r * gfil_r).astype(np.complex64)

    c_ou = np.exp(-dt_ref / tau_f)
    s_ou = np.sqrt(1.0 - c_ou**2)
    vfx_r, vfy_r = make_narrow_shell_velocity(N, KX, KY, K, dk, n_f, vf_amp, rng, width=0.6)
    vfx = vfy = virx = viry = np.zeros((N, N))
    vfx_f = vfy_f = virx_f = viry_f = np.zeros((N, N), dtype=np.float32)
    exp_g = np.float32(np.exp(-2.0 * gamma0 * dt))
    c0, c1, c2, c4 = np.float32(0.0), np.float32(1.0), np.float32(2.0), np.float32(4.0)
    neg_half_dt, neg_dt = np.float32(-0.5 * dt), np.float32(-dt)
    V_max_f, inv_Vmax_f, ceps = np.float32(V_max), np.float32(1.0 / V_max), np.float32(1e-20)

    win_acc = {w[0]: {'acc': None, 'n': 0, 'Ef': None, 'Zf': None, 'tf': None, 'El': None, 'Zl': None, 'tl': None}
               for w in windows}
    hist_every = max(n_steps // 6, 1)
    history = []

    psi = fft.ifft2(lin_half * fft.fft2(psi, workers=1, overwrite_x=True), workers=1, overwrite_x=True)
    for step in range(1, n_steps + 1):
        t_cur = step * dt
        if (step - 1) % refresh == 0:
            nx, ny = make_narrow_shell_velocity(N, KX, KY, K, dk, n_f, vf_amp, rng, width=0.6)
            vfx_r = c_ou * vfx_r + s_ou * nx
            vfy_r = c_ou * vfy_r + s_ou * ny
            vfx, vfy = vfx_r.copy(), vfy_r.copy()
            px_u, py_u = grad_fd4_fast(psi, inv12dx)
            ap = np.abs(psi)
            inv = np.where(ap > 1e-7, c1 / np.maximum(ap, np.float32(1e-7)), c0)
            wxh = fft.rfft2((psi.real * px_u.imag - psi.imag * px_u.real) * inv, workers=1)
            wyh = fft.rfft2((psi.real * py_u.imag - psi.imag * py_u.real) * inv, workers=1)
            kd = KX_r * wxh + KY_r * wyh
            wsxh = wxh - KX_r * kd * invK2_r
            wsyh = wyh - KY_r * kd * invK2_r
            vfx += c_coh * fft.irfft2(np.where(mask_f_r, wsxh, 0.0), s=(N, N), workers=1).astype(np.float64)
            vfy += c_coh * fft.irfft2(np.where(mask_f_r, wsyh, 0.0), s=(N, N), workers=1).astype(np.float64)
            virx = -fft.irfft2(np.where(mask_ir_r, wsxh, 0.0), s=(N, N), workers=1).astype(np.float64)
            viry = -fft.irfft2(np.where(mask_ir_r, wsyh, 0.0), s=(N, N), workers=1).astype(np.float64)
            vf_rms_cur = np.sqrt(np.mean(vfx**2 + vfy**2))
            if vf_rms_cur > vf_cap:
                vfx *= vf_cap / vf_rms_cur
                vfy *= vf_cap / vf_rms_cur
            vfx_f = (0.5 * gamma_f * vfx).astype(np.float32)
            vfy_f = (0.5 * gamma_f * vfy).astype(np.float32)
            virx_f = (0.5 * gamma_ir * virx).astype(np.float32)
            viry_f = (0.5 * gamma_ir * viry).astype(np.float32)

        n = psi.real * psi.real + psi.imag * psi.imag
        nh_arr = fft.rfft2(n, workers=1)
        ns = np.clip(fft.irfft2(gfil_r * nh_arr, s=(N, N), workers=1), c0, c2)
        gnx = fft.irfft2(iKX_gf * nh_arr, s=(N, N), workers=1)
        gny = fft.irfft2(iKY_gf * nh_arr, s=(N, N), workers=1)
        d1 = c1 - ns
        gn_fac = c4 * ns * (d1 * d1)
        V_frc_step = V_max_f * np.tanh(gn_fac * (vfx_f * gnx + vfy_f * gny) * inv_Vmax_f)
        V_ir_step  = V_max_f * np.tanh(gn_fac * (virx_f * gnx + viry_f * gny) * inv_Vmax_f)
        V_drive = V_frc_step + V_ir_step

        n_new = n / np.maximum(n + (c1 - n) * exp_g, ceps)
        amp_fac = np.sqrt(n_new / np.maximum(n, ceps))
        phase = neg_half_dt * (n + n_new - c2) + neg_dt * V_drive
        psi *= (amp_fac * (np.cos(phase) + 1j * np.sin(phase))).astype(np.complex64)

        active_wins = [w[0] for w in windows if (w[1] <= step <= w[2]) and ((step - w[1]) % w[3] == 0)]
        is_hist = (step % hist_every == 0) or (step == n_steps)
        if active_wins or is_hist:
            psi = fft.ifft2(lin_half * fft.fft2(psi, workers=1, overwrite_x=True), workers=1, overwrite_x=True)
            # Recompute exact V_frc, V_ir on current post-halfstep psi in double precision
            psi128 = psi.astype(np.complex128)
            n64 = psi128.real**2 + psi128.imag**2
            nh64 = fft.rfft2(n64, workers=1)
            gfil64 = np.exp(-0.5 * (sigma_n**2) * K2[:, :nh])
            ns64 = np.clip(fft.irfft2(gfil64 * nh64, s=(N, N), workers=1), 0.0, 2.0)
            gnx64 = fft.irfft2(1j * KX[:, :nh] * gfil64 * nh64, s=(N, N), workers=1)
            gny64 = fft.irfft2(1j * KY[:, :nh] * gfil64 * nh64, s=(N, N), workers=1)
            gn64 = 4.0 * ns64 * ((1.0 - ns64)**2)
            V_frc64 = V_max * np.tanh(0.5 * gamma_f * gn64 * (vfx * gnx64 + vfy * gny64) / V_max)
            V_ir64  = V_max * np.tanh(0.5 * gamma_ir * gn64 * (virx * gnx64 + viry * gny64) / V_max)
            d = compute_padded_budget(psi128, L, dk, gamma=gamma0, Vpot=V_frc64, Vpot_ir=V_ir64, pad=2)
            for wn in active_wins:
                slot = win_acc[wn]
                if slot['acc'] is None:
                    slot['acc'] = {k: np.array(v, dtype=np.float64) for k, v in d.items()}
                    slot['Ef'], slot['Zf'], slot['tf'] = d['E_cum'].copy(), d['Z_cum'].copy(), t_cur
                else:
                    for k in slot['acc']:
                        slot['acc'][k] += d[k]
                slot['El'], slot['Zl'], slot['tl'] = d['E_cum'].copy(), d['Z_cum'].copy(), t_cur
                slot['n'] += 1
            if is_hist:
                history.append((t_cur, float(d['M']), int(d['Nv']), float(d['Ec_ratio']), float(d['mean_n'])))
            if step < n_steps:
                psi = fft.ifft2(lin_half * fft.fft2(psi, workers=1, overwrite_x=True), workers=1, overwrite_x=True)
        else:
            psi = fft.ifft2(lin_full * fft.fft2(psi, workers=1, overwrite_x=True), workers=1, overwrite_x=True)

    avgs = {}
    for wn, slot in win_acc.items():
        avg = {k: v / slot['n'] for k, v in slot['acc'].items()}
        avg['dE_emp'] = (slot['El'] - slot['Ef']) / max(slot['tl'] - slot['tf'], 1e-12)
        avg['dZ_emp'] = (slot['Zl'] - slot['Zf']) / max(slot['tl'] - slot['tf'], 1e-12)
        avgs[wn] = avg
    return {
        'name': name, 'cfg': cfg, 'dk': dk, 'elapsed': time.perf_counter() - t0,
        'Nv_init': Nv_init, 'history': history, 'avgs': avgs
    }


# =============================================================================
# MODULE 4: Quantitative Analytical Coexistence Inequalities, Self-Energy
#           Slope-Moderation Bound, and Published Literature Audit
# =============================================================================

def verify_module_4():
    print("=" * 100)
    print("MODULE 4: Analytical Dual-Cascade Bounds, Self-Energy Slope Moderation & Literature Audit")
    print("=" * 100)

    def pred_M(ell_over_xi, S_iec, S_dec):
        return np.sqrt(np.pi) * (1.0 / ell_over_xi) * S_dec * np.sqrt(3.0 * (S_iec ** (2.0 / 3.0)) - 2.0 - S_dec ** (-2))

    def req_L_N(S_iec, S_dec, M_c=0.30, n_alpha=2.0, chi_star=0.5):
        n_ell = (n_alpha / chi_star) * S_iec * S_dec
        N_v = n_ell ** 2
        ell_over_xi = (np.sqrt(np.pi) / M_c) * S_dec * np.sqrt(3.0 * (S_iec ** (2.0 / 3.0)) - 2.0 - S_dec ** (-2))
        L_over_xi = n_ell * ell_over_xi
        return L_over_xi, ell_over_xi, N_v

    # 1. Order-of-magnitude scaling consistency & sensitivity audit on Muller & Krstulovic (PRL 2024) GP-dir-M03
    #    (Explicitly withdraws the prior hardcoded S_DEC=12 "zero-free-parameter 5.1%" prediction):
    N_mk = 8192.0
    xi_mk_over_dx = 1.5                            # SM Section II: xi_MK = 1.5 * dx, L = 2*pi
    L_over_xi_mk = N_mk / xi_mk_over_dx            # 5461.33 (L/xi_BA = 3861.75)
    L0_over_xi_mk = 2731.0                         # Table 1 => L0 = L/2 => k0 = 2 (box units dk = 2*pi/L = 1)
    ell_over_L0 = 0.036                            # Table 1
    LI_over_L0 = 1.7                               # Table 1 => k_I = k0 / 1.7 = 1.18
    M_mk_pub = 0.290                               # SM Section II: initial Mach number M = 0.29
    ell_over_xi_mk = ell_over_L0 * L0_over_xi_mk   # 98.32
    ell_mk_ba = ell_over_xi_mk / np.sqrt(2.0)      # 69.52 (Bradley-Anderson units xi_BA = sqrt(2) * xi_MK)
    L_over_ell_mk = L_over_xi_mk / ell_over_xi_mk  # 55.55 intervortex spacings per box side (2 / 0.036 = 55.56)
    Nv_mk_est = L_over_ell_mk ** 2                 # ~3086 vortices
    chi_nom = 0.5
    k_star_mk_nom = chi_nom * L_over_ell_mk        # 27.77 in box units

    S_dec_kf2 = k_star_mk_nom / 2.0                # 13.89 (upper edge k_f = k_0 = 2)
    S_dec_kf15 = k_star_mk_nom / 1.5               # 18.52 (initial-band midpoint k_f = 1.5)
    S_dec_kI = k_star_mk_nom / (2.0 / LI_over_L0)  # 23.61 (integral wavenumber k_I = k_0 / 1.7 = 1.18)
    S_dec_kf1 = k_star_mk_nom / 1.0                # 27.77 (lower edge k_f = 1)
    M_mk_kf2 = float(pred_M(ell_mk_ba, S_iec=1.0, S_dec=S_dec_kf2))
    M_mk_kf15 = float(pred_M(ell_mk_ba, S_iec=1.0, S_dec=S_dec_kf15))
    M_mk_kI = float(pred_M(ell_mk_ba, S_iec=1.0, S_dec=S_dec_kI))
    M_mk_kf1 = float(pred_M(ell_mk_ba, S_iec=1.0, S_dec=S_dec_kf1))

    # Inverting Eq. (23) at published M = 0.290 shows sensitivity to (k_f, chi_*):
    S_dec_match = float(np.sqrt(1.0 + (M_mk_pub * ell_mk_ba / np.sqrt(np.pi)) ** 2))
    chi_match_kf2 = S_dec_match * 2.0 / L_over_ell_mk
    chi_match_kf1 = S_dec_match * 1.0 / L_over_ell_mk

    print(f"  [Lit-1] Muller & Krstulovic (2024) GP-dir-M03 order-of-magnitude check (published M={M_mk_pub:.3f}):")
    print(f"          Published scales: L/xi_MK={L_over_xi_mk:.2f} (L/xi_BA={L_over_xi_mk/np.sqrt(2.0):.2f}), "
          f"ell/xi_BA={ell_mk_ba:.2f}, L/ell={L_over_ell_mk:.2f} (Nv~{Nv_mk_est:.0f})")
    print(f"          With chi_*={chi_nom:.2f} (k_*={k_star_mk_nom:.2f} box units) across initial band k_f in [1, 2]:")
    print(f"            k_f=2.0 (k_0):   S_DEC={S_dec_kf2:5.2f} => M_eq23={M_mk_kf2:.3f} ({M_mk_kf2/M_mk_pub:.2f}x pub)")
    print(f"            k_f=1.5 (mid):   S_DEC={S_dec_kf15:5.2f} => M_eq23={M_mk_kf15:.3f} ({M_mk_kf15/M_mk_pub:.2f}x pub)")
    print(f"            k_f=1.18 (k_I):  S_DEC={S_dec_kI:5.2f} => M_eq23={M_mk_kI:.3f} ({M_mk_kI/M_mk_pub:.2f}x pub)")
    print(f"            k_f=1.0 (lower): S_DEC={S_dec_kf1:5.2f} => M_eq23={M_mk_kf1:.3f} ({M_mk_kf1/M_mk_pub:.2f}x pub)")
    print(f"          Inverting Eq. (23) at M={M_mk_pub:.3f} gives S_DEC={S_dec_match:.2f}, "
          f"i.e. chi_*={chi_match_kf2:.3f} (at k_f=2) or {chi_match_kf1:.3f} (at k_f=1).")
    print(f"          => O(1) consistency (M=0.35-0.71 vs 0.29 across k_f in [1,2]); prior hardcoded S_DEC=12 5.1% claim withdrawn.")
    assert 55.0 < L_over_ell_mk < 56.0
    assert 13.5 < S_dec_kf2 < 14.5 and 27.0 < S_dec_kf1 < 28.5
    assert 0.34 < M_mk_kf2 < 0.37 and 0.69 < M_mk_kf1 < 0.73
    assert 1.0 < (M_mk_kf2 / M_mk_pub) < 3.0 and 1.0 < (M_mk_kf1 / M_mk_pub) < 3.0
    assert 11.0 < S_dec_match < 12.0 and 0.38 < chi_match_kf2 < 0.45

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

    # 3. Self-energy slope-moderation bound: s_eff(k) = -1 - 2/(1 + (k/k_*)^2)
    def s_eff(ratio):
        return -1.0 - 2.0 / (1.0 + ratio**2)
    r_27 = float(np.sqrt(3.0 / 17.0))  # s_eff(r_27) = -2.700
    S_dec_clean = 2.6 / r_27           # minimal factor-of-2 band [1.3 k_f, 2.6 k_f] with s_eff <= -2.7
    print(f"  [Slope] Composite E_DEC + E_self local slope s_eff(k) = -1 - 2/(1+(k/k_*)^2):")
    print(f"          s_eff(k_*)={s_eff(1.0):.2f}, s_eff(0.60 k_*)={s_eff(0.60):.2f}, "
          f"s_eff(0.42 k_*)={s_eff(r_27):.2f} -> clean band [1.3, 2.6]k_f needs S_DEC >= {S_dec_clean:.2f}")
    assert abs(s_eff(r_27) - (-2.7)) < 1e-12

    # 4. Quantitative dual-cascade requirements table (M_c = 0.30, n_alpha = 2, chi* = 0.5):
    print("  [Table] Minimum (L/xi, ell/xi, N_v) for simultaneous dual cascades at M_c=0.30 (n_alpha=2, chi*=0.5):")
    req_table = {}
    for label, Si, Sd in [
        ("Flux crossover onset (S=2.5)", 2.5, 2.5),
        ("Half-decade crossover (S=3.16)", 10**0.5, 10**0.5),
        ("Clean -2.7 slope (S_I=3, S_D=6.19)", 3.0, S_dec_clean),
        ("Full decade crossover (S=10)", 10.0, 10.0),
    ]:
        Lreq, ellreq, Nreq = req_L_N(Si, Sd)
        req_table[label] = (Lreq, ellreq, Nreq)
        print(f"    {label:36s}: L/xi >= {Lreq:9.1f}, ell/xi >= {ellreq:6.1f}, N_v >= {Nreq:9.0f}")

    assert req_table["Clean -2.7 slope (S_I=3, S_D=6.19)"][0] > 5.5e3
    assert req_table["Full decade crossover (S=10)"][0] > 8.0e4
    assert req_table["Full decade crossover (S=10)"][2] > 1.5e5
    L_clean_c41, ell_clean_c41, N_clean_c41 = req_L_N(3.0, S_dec_clean, chi_star=chi_match_kf2)
    print(f"    Sensitivity (chi_*={chi_match_kf2:.3f}, GP-dir-M03 k_f=2 match): "
          f"Clean -2.7 slope => L/xi >= {L_clean_c41:7.1f}, ell/xi >= {ell_clean_c41:5.1f}, N_v >= {N_clean_c41:7.0f} "
          f"(chi_*=0.5 is conservative)")
    assert L_clean_c41 > req_table["Clean -2.7 slope (S_I=3, S_D=6.19)"][0]
    print("  Module 4 PASSED.\n")


# =============================================================================
# MAIN
# =============================================================================

def main():
    t_global = time.perf_counter()
    verify_module_1()
    verify_module_2()

    # -------------------------------------------------------------------------
    # MODULE 3A: Honest Re-Audit of PRIMARY_768 (Same Parameters as Previous
    #            Submission, Exposing Non-Stationarity, Broadband Forcing Leak,
    #            and Self-Energy Slope Moderation -> Withdrawing Dual Coexistence)
    # -------------------------------------------------------------------------
    print("=" * 100)
    print("MODULE 3A: Re-Audit of PRIMARY_768 (Stationarity, Full-Spectrum Localization & Slope Check)")
    print("=" * 100)
    p = run_gpe_sim(dict(
        name='PRIMARY_768', N=768, L=768.0, n_f=9, M0=0.32, gamma=0.004,
        c_coh=7.5, vf_amp=0.22, vf_cap=0.55, lambda_ir=6.0, k_ir=2.5,
        n_steps=7200, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2,
        seed=404, hist_every=1200, use_fast_pade=True,
        windows=[('W1_DUAL', 2000, 4000, 400), ('W2_LATE', 4400, 7200, 400)]
    ))
    dk_p = p['dk']
    L_p = p['cfg']['L']
    nf_p = p['cfg']['n_f']
    nmax_p = len(p['avgs']['W1_DUAL']['Ei'])
    print(f"--- PRIMARY_768 (N=768, L=768 xi, dx=1.00 xi, n_f={nf_p}, n_max={nmax_p}, elapsed={p['elapsed']:.1f}s) ---")
    print("  History (t, M, Nv, Ec/Ei, <n>, n_pk) -- monotonic decay:")
    for t_h, M_h, Nv_h, Ec_h, mn_h, pk_h in p['history']:
        print(f"    t={t_h:6.1f}: M={M_h:.3f}, Nv={Nv_h:4d} (n_ell={np.sqrt(Nv_h):.1f}), Ec/Ei={Ec_h:.4f}, <n>={mn_h:.4f}, n_pk={pk_h}")
    assert p['history'][-1][1] < 0.80 * p['history'][0][1]
    assert p['history'][-1][2] < 0.80 * p['history'][0][2]

    for wname in ['W1_DUAL', 'W2_LATE']:
        avg = p['avgs'][wname]
        n_arr = np.arange(1, nmax_p + 1)
        n_ell = float(np.sqrt(avg['Nv']))
        ell = L_p / n_ell
        S_iec_eff = nf_p / 4.0
        n_star_pred = nf_p * (avg['M'] * ell) / (np.sqrt(np.pi) * np.sqrt(3.0 * (S_iec_eff**(2/3)) - 2.0))
        dec_hi = 16 if wname == 'W1_DUAL' else 14
        iec_m = (n_arr >= 4) & (n_arr <= 7)
        dec_m = (n_arr >= 10) & (n_arr <= dec_hi)
        piE_iec = float(np.mean(avg['Pi_E'][iec_m]))
        piZ_dec = float(np.mean(avg['Pi_Z'][dec_m]))
        s_iec48, r2_iec48 = fit_slope(n_arr, avg['Ei'], 4, 8)
        s_dec_lo, r2_dec_lo = fit_slope(n_arr, avg['Ei'], 10, dec_hi)
        s_dec18, r2_dec18 = fit_slope(n_arr, avg['Ei'], 10, 18)
        s_sv, r2_sv = fit_slope(n_arr, avg['Ei'], 42, 85)
        dE_bud = -avg['Pi_E'] + avg['RE_frc'] + avg['RE_ir'] + avg['RE_dmp'] + avg['RE_cmp'] + avg['RE_uvc']
        dZ_bud = -avg['Pi_Z'] + avg['RZ_frc'] + avg['RZ_ir'] + avg['RZ_dmp'] + avg['RZ_cmp'] + avg['RZ_uvc']
        dRZ_inj_8_10 = float(avg['RZ_frc'][9] - avg['RZ_frc'][6])
        dRE_inj_8_10 = float(avg['RE_frc'][9] - avg['RE_frc'][6])
        kf2 = (nf_p * dk_p)**2
        narrow_ratio = (dRZ_inj_8_10 / max(dRE_inj_8_10, 1e-30)) / kf2
        share_n80 = dRZ_inj_8_10 / max(float(avg['RZ_frc'][79]), 1e-30)
        share_nmax = dRZ_inj_8_10 / max(float(avg['RZ_frc'][-1]), 1e-30)
        dRZ_frc_dec = float(avg['RZ_frc'][dec_hi - 1] - avg['RZ_frc'][9])
        s_eff_mid = -1.0 - 2.0 / (1.0 + (13.0 / n_star_pred)**2)

        print(f"\n  [{wname}] M={avg['M']:.3f}, Nv={avg['Nv']:.0f} (n_ell={n_ell:.1f}, ell={ell:.1f} xi), Ec/Ei={avg['Ec_ratio']:.4f}")
        print(f"    Slopes: IEC[4..8]={s_iec48:.2f} (R2={r2_iec48:.3f}) | "
              f"DEC[10..{dec_hi}]={s_dec_lo:.2f} (R2={r2_dec_lo:.3f}), DEC[10..18]={s_dec18:.2f} (R2={r2_dec18:.3f}) | "
              f"SingleV[42..85]={s_sv:.2f} (R2={r2_sv:.3f})")
        print(f"    Self-energy crossover n_*={n_star_pred:.1f} -> composite ideal slope at n=13 is s_eff={s_eff_mid:.2f} (far from -3!)")
        print(f"    Fluxes: <Pi_E>[4..7]={piE_iec:+.3e}, <Pi_Z>[10..{dec_hi}]={piZ_dec:+.3e}")
        print(f"    Stationarity check: max|dZ_bud|/Pi_Z on [10..{dec_hi}]={np.max(np.abs(dZ_bud[dec_m]))/piZ_dec:.2f} "
              f"(emp={np.max(np.abs(avg['dZ_emp'][dec_m]))/piZ_dec:.2f}), "
              f"|dE_bud(6)|/|Pi_E(6)|={abs(dE_bud[5])/abs(avg['Pi_E'][5]):.2f}, "
              f"|dE_bud(8)|/|Pi_E(8)|={abs(dE_bud[7])/abs(avg['Pi_E'][7]):.2f}")
        print(f"    Forcing localization audit: narrow dRZ/(kf^2 dRE)[8..10]={narrow_ratio:.3f} (tautological!), "
              f"RZ_frc(10)={avg['RZ_frc'][9]:+.2e}, RZ_frc(80)={avg['RZ_frc'][79]:+.2e}, RZ_frc({nmax_p})={avg['RZ_frc'][-1]:+.2e}")
        print(f"      True share in [8..10]: {share_n80:.3f} of RZ_frc(80), {share_nmax:.3f} of RZ_frc({nmax_p}); "
              f"in-band leak dRZ_frc[10..{dec_hi}]/<Pi_Z>={dRZ_frc_dec/piZ_dec:.2f}")
        print(f"    {'nk':>3s} | {'Ei':>8s} | {'Pi_E':>9s} | {'dE_bud':>9s} | {'dE_emp':>9s} | "
              f"{'Pi_Z':>9s} | {'dZ_bud':>9s} | {'dZ_emp':>9s} | {'RZ_frc':>9s} | {'RZ_dmp':>9s} | {'RZ_uvc':>9s}")
        for nk in [2, 4, 6, 8, 9, 10, 12, 14, 16, 20, 30, 42, 60, 80, nmax_p]:
            i = nk - 1
            print(f"    {nk:3d} | {avg['Ei'][i]:8.2e} | {avg['Pi_E'][i]:+9.2e} | {dE_bud[i]:+9.2e} | {avg['dE_emp'][i]:+9.2e} | "
                  f"{avg['Pi_Z'][i]:+9.2e} | {dZ_bud[i]:+9.2e} | {avg['dZ_emp'][i]:+9.2e} | "
                  f"{avg['RZ_frc'][i]:+9.2e} | {avg['RZ_dmp'][i]:+9.2e} | {avg['RZ_uvc'][i]:+9.2e}")

        # Assert the THREE audit findings justifying withdrawal of onset dual-cascade coexistence:
        assert avg['RZ_frc'][79] > 6.0 * avg['RZ_frc'][9]
        assert share_nmax < 0.15
        if wname == 'W1_DUAL':
            assert np.max(np.abs(dZ_bud[dec_m])) / piZ_dec > 0.80
            assert s_dec_lo > -2.10 and s_dec18 > -2.10
        if wname == 'W2_LATE':
            assert abs(dE_bud[5]) / abs(avg['Pi_E'][5]) > 4.0
            assert abs(dE_bud[7]) / abs(avg['Pi_E'][7]) > 4.0
            assert s_dec_lo > -1.70 and s_dec18 > -1.70
    print()

    # -------------------------------------------------------------------------
    # MODULE 3B: Precision/Timestep Convergence, 5 Controlled Breakdown Tests,
    #            and Core-Baroclinic Stability Bifurcation (All Serial 1-Core)
    # -------------------------------------------------------------------------
    print("=" * 100)
    print("MODULE 3B: Convergence, Five Breakdown Boundaries & Core-Baroclinic Stability Bifurcation")
    print("=" * 100)

    r_base = run_gpe_sim(dict(
        name='OPT_256_BASE', N=256, L=320.0, n_f=6, M0=0.28, gamma=0.006,
        c_coh=6.0, vf_amp=0.22, vf_cap=0.55, lambda_ir=4.0, k_ir=2.5,
        n_steps=2000, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, seed=707,
        hist_every=1000, use_fast_pade=True,
        windows=[('CONV', 500, 1000, 100), ('AVG', 1000, 2000, 250)]
    ))
    r_ref = run_gpe_sim(dict(
        name='CONV_REF_C128', N=256, L=320.0, n_f=6, M0=0.28, gamma=0.006,
        c_coh=6.0, vf_amp=0.22, vf_cap=0.55, lambda_ir=4.0, k_ir=2.5,
        n_steps=2000, dt=0.125, m_sub=1, dt_ref=5.0, pad_diag=2, seed=707,
        hist_every=1000, use_fast_pade=False,
        windows=[('CONV', 1000, 2000, 200)]
    ))
    c1, c2 = r_base['avgs']['CONV'], r_ref['avgs']['CONV']
    rel_M = abs(c1['M'] - c2['M']) / c2['M']
    rel_Nv = abs(c1['Nv'] - c2['Nv']) / c2['Nv']
    rel_Ec = abs(c1['Ec_ratio'] - c2['Ec_ratio']) / max(c2['Ec_ratio'], 1e-3)
    c1_piE, c2_piE = float(np.mean(c1['Pi_E'][2:5])), float(np.mean(c2['Pi_E'][2:5]))
    c1_piZ, c2_piZ = float(np.mean(c1['Pi_Z'][6:12])), float(np.mean(c2['Pi_Z'][6:12]))
    print(f"--- Convergence (256^2, L=320 xi, dx=1.25 xi, t=125..250; c64 Pade22 dt=0.25 m4 vs c128 exact-exp dt=0.125 m1) ---")
    print(f"  FAST_C64 ({r_base['elapsed']:.1f}s): M={c1['M']:.4f}, Nv={c1['Nv']:.1f}, Ec/Ei={c1['Ec_ratio']:.4f}, PiE={c1_piE:+.3e}, PiZ={c1_piZ:+.3e}")
    print(f"  REF_C128 ({r_ref['elapsed']:.1f}s): M={c2['M']:.4f}, Nv={c2['Nv']:.1f}, Ec/Ei={c2['Ec_ratio']:.4f}, PiE={c2_piE:+.3e}, PiZ={c2_piZ:+.3e}")
    print(f"  Relative diffs: dM={rel_M:.3%}, dNv={rel_Nv:.3%}, dEc={rel_Ec:.3%}, "
          f"dPiZ={abs(c1_piZ-c2_piZ)/max(abs(c2_piZ),1e-30):.2%}")
    assert rel_M < 0.02 and rel_Nv < 0.02

    # 5 Controlled Breakdown Runs (matched seed=707 ceteris-paribus comparisons vs OPT_256_BASE over t=250..500)
    r_hm = run_gpe_sim(dict(
        name='BREAK_HIGH_M', N=256, L=320.0, n_f=6, M0=0.60, gamma=0.006,
        c_coh=6.0, vf_amp=0.35, vf_cap=0.80, lambda_ir=4.0, k_ir=2.5,
        n_steps=2000, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, seed=707,
        hist_every=1000, use_fast_pade=True, windows=[('AVG', 1000, 2000, 250)]
    ))
    r_hg = run_gpe_sim(dict(
        name='BREAK_HIGH_G', N=256, L=320.0, n_f=6, M0=0.28, gamma=0.080,
        c_coh=4.0, vf_amp=0.25, vf_cap=0.85, lambda_ir=2.0, k_ir=2.5,
        n_steps=2000, dt=0.25, m_sub=2, dt_ref=5.0, pad_diag=2, seed=707,
        hist_every=1000, use_fast_pade=True, windows=[('AVG', 1000, 2000, 250)]
    ))
    r_ni = run_gpe_sim(dict(
        name='BREAK_NO_IR', N=256, L=320.0, n_f=6, M0=0.28, gamma=0.006,
        c_coh=6.0, vf_amp=0.22, vf_cap=0.55, lambda_ir=0.0, k_ir=0.0,
        n_steps=2000, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, seed=707,
        hist_every=1000, use_fast_pade=True, windows=[('AVG', 1000, 2000, 250)]
    ))
    r_pv = run_gpe_sim(dict(
        name='BREAK_POT_V', N=256, L=320.0, n_f=6, M0=0.28, gamma=0.006,
        V_amp=0.18,
        n_steps=2000, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, seed=707,
        hist_every=1000, use_fast_pade=True, windows=[('AVG', 1000, 2000, 250)]
    ))
    r_sl = run_gpe_sim(dict(
        name='BREAK_SMALL_L', N=256, L=256.0, n_f=6, M0=0.28, gamma=0.006,
        c_coh=6.0, vf_amp=0.22, vf_cap=0.55, lambda_ir=4.0, k_ir=2.0,
        n_steps=2000, dt=0.25, m_sub=4, dt_ref=5.0, pad_diag=2, seed=707,
        hist_every=1000, use_fast_pade=True, windows=[('AVG', 1000, 2000, 250)]
    ))

    print("\n--- Controlled Breakdown Tests (matched seed=707 vs OPT_256_BASE over t=250..500) ---")
    base = r_base['avgs']['AVG']
    base_piE = float(np.mean(base['Pi_E'][2:5]))
    base_piZ = float(np.mean(base['Pi_Z'][6:12]))
    base_ir_frac = float(base['E_cum'][1] / base['E_cum'][-1])
    print(f"  OPT_256_BASE:  M={base['M']:.3f}, Nv={base['Nv']:.0f}, Ec/Ei={base['Ec_ratio']:.4f}, "
          f"Ei(1)={base['Ei'][0]:.3e}, E(<=2)/Etot={base_ir_frac:.3f}, PiE[3..5]={base_piE:+.2e}, PiZ[7..12]={base_piZ:+.2e}")
    assert base_piE < -2e-6 and base_piZ > 1.5e-8 and base['Ec_ratio'] < 0.08

    hm_avg = r_hm['avgs']['AVG']
    nv_loss_frac = 1.0 - r_hm['history'][-1][2] / r_hm['Nv_init']
    print(f"  BREAK_HIGH_M ({r_hm['elapsed']:.1f}s): Nv_init={r_hm['Nv_init']} -> Nv_end={r_hm['history'][-1][2]} "
          f"({nv_loss_frac:.1%} annihilated), M_avg={hm_avg['M']:.3f}, Ec/Ei={hm_avg['Ec_ratio']:.4f}")
    assert nv_loss_frac > 0.35

    hg = r_hg['avgs']['AVG']
    hg_damp_ratio = abs(float(hg['RZ_dmp'][11] - hg['RZ_dmp'][6])) / max(abs(float(hg['Pi_Z'][9])), 1e-30)
    print(f"  BREAK_HIGH_G ({r_hg['elapsed']:.1f}s): M={hg['M']:.3f}, Ec/Ei={hg['Ec_ratio']:.4f}, Ei(6)={hg['Ei'][5]:.2f}, "
          f"PiZ[7,10,12]={hg['Pi_Z'][6]:+.2e},{hg['Pi_Z'][9]:+.2e},{hg['Pi_Z'][11]:+.2e}, |dRZ_dmp|/|Pi_Z|={hg_damp_ratio:.1f}x")
    assert hg['Ec_ratio'] > 0.15 and hg_damp_ratio > 10.0

    ni = r_ni['avgs']['AVG']
    cond_ratio = float(ni['Ei'][0] / base['Ei'][0])
    ir_ratio = float(ni['E_cum'][1] / base['E_cum'][1])
    ni_ir_frac = float(ni['E_cum'][1] / ni['E_cum'][-1])
    print(f"  BREAK_NO_IR  ({r_ni['elapsed']:.1f}s): Ei(1)={ni['Ei'][0]:.3e} ({cond_ratio:.2f}x BASE), "
          f"E(<=2)={ni['E_cum'][1]:.3e} ({ir_ratio:.2f}x BASE, frac={ni_ir_frac:.3f}), Ec/Ei={ni['Ec_ratio']:.4f}")
    assert cond_ratio > 2.5 and ir_ratio > 2.0 and ni_ir_frac > 2.0 * base_ir_frac

    pv = r_pv['avgs']['AVG']
    pv_piE = float(np.mean(pv['Pi_E'][2:5]))
    pv_piZ = float(np.mean(pv['Pi_Z'][6:12]))
    base_frc_n6 = float(base['RZ_frc'][6] - base['RZ_frc'][3])
    pv_frc_n6 = float(pv['RZ_frc'][6] - pv['RZ_frc'][3])
    print(f"  BREAK_POT_V  ({r_pv['elapsed']:.1f}s): M={pv['M']:.3f}, Ec/Ei={pv['Ec_ratio']:.4f} "
          f"({pv['Ec_ratio']/base['Ec_ratio']:.1f}x BASE), dRZ_frc(n=5..7)={pv_frc_n6:+.2e} (vs BASE {base_frc_n6:+.2e}), "
          f"PiE[3..5]={pv_piE:+.2e}, PiZ[7..12]={pv_piZ:+.2e}")
    assert pv['Ec_ratio'] > 1.0 and pv['Ec_ratio'] > 15.0 * base['Ec_ratio']
    assert abs(pv_piE) < 0.45 * abs(base_piE) and abs(pv_piZ) < 0.65 * base_piZ

    sl = r_sl['avgs']['AVG']
    sl_nell = float(np.sqrt(sl['Nv']))
    sl_n_arr = np.arange(1, len(sl['Ei']) + 1)
    sl_slope, _ = fit_slope(sl_n_arr, sl['Ei'], 7, 16)
    print(f"  BREAK_SMALL_L({r_sl['elapsed']:.1f}s): L=256 xi, n_f=6, n_ell={sl_nell:.1f}, slope[7..16]={sl_slope:.2f}, "
          f"PiZ[7,10,14]={sl['Pi_Z'][6]:+.2e},{sl['Pi_Z'][9]:+.2e},{sl['Pi_Z'][13]:+.2e}")
    assert sl_nell < 20.0 and sl_slope > -1.8 and float(np.min(sl['Pi_Z'][6:14])) < 0.0

    # Core-baroclinic mutual-friction test: sub-threshold localized forcing vs super-threshold core-tearing
    print("\n--- Core-Localized Baroclinic Mutual-Friction Bifurcation (N=256^2, L=256 xi, n_f=6, t=225..450) ---")
    r_bsub = run_core_baro_sim(dict(
        name='BARO_SUB', N=256, L=256.0, n_f=6, M0=0.28, gamma0=0.003,
        gamma_f=0.85, gamma_ir=1.50, sigma_n=0.75, V_max=0.25,
        c_coh=10.0, vf_amp=0.15, vf_cap=0.70, k_ir=1.5, n_steps=1800,
        dt=0.25, dt_ref=2.5, tau_f=25.0, seed=404, windows=[('AVG', 900, 1800, 300)]
    ))
    r_bsup = run_core_baro_sim(dict(
        name='BARO_SUPER', N=256, L=256.0, n_f=6, M0=0.28, gamma0=0.003,
        gamma_f=2.50, gamma_ir=1.50, sigma_n=0.75, V_max=0.50,
        c_coh=10.0, vf_amp=0.15, vf_cap=1.50, k_ir=1.5, n_steps=1800,
        dt=0.25, dt_ref=2.5, tau_f=25.0, seed=404, windows=[('AVG', 900, 1800, 300)]
    ))
    bsub = r_bsub['avgs']['AVG']
    bsup = r_bsup['avgs']['AVG']
    bsub_flat = abs(float(bsub['RZ_frc'][11] - bsub['RZ_frc'][5])) / max(abs(float(bsub['RZ_frc'][5])), 1e-30)
    print(f"  BARO_SUB   ({r_bsub['elapsed']:.1f}s): M={bsub['M']:.3f} ({r_bsub['history'][0][1]:.3f}->{r_bsub['history'][-1][1]:.3f}), "
          f"Nv={bsub['Nv']:.0f} ({r_bsub['history'][0][2]}->{r_bsub['history'][-1][2]}), Ec/Ei={bsub['Ec_ratio']:.4f}, <n>={bsub['mean_n']:.4f}")
    print(f"             RZ_frc[4,6,8,10,12,40]={bsub['RZ_frc'][3]:+.2e},{bsub['RZ_frc'][5]:+.2e},{bsub['RZ_frc'][7]:+.2e},"
          f"{bsub['RZ_frc'][9]:+.2e},{bsub['RZ_frc'][11]:+.2e},{bsub['RZ_frc'][39]:+.2e} (DEC flatness drift={bsub_flat:.1%})")
    print(f"             Still decaying: dZ_emp[7,8,10]={bsub['dZ_emp'][6]:+.2e},{bsub['dZ_emp'][7]:+.2e},{bsub['dZ_emp'][9]:+.2e} "
          f"vs Pi_Z[7,8,10]={bsub['Pi_Z'][6]:+.2e},{bsub['Pi_Z'][7]:+.2e},{bsub['Pi_Z'][9]:+.2e}")
    print(f"  BARO_SUPER ({r_bsup['elapsed']:.1f}s): M={bsup['M']:.3f}, Nv={bsup['Nv']:.0f} ({bsup['Nv']/bsub['Nv']:.1f}x SUB!), "
          f"Ec/Ei={bsup['Ec_ratio']:.4f} ({bsup['Ec_ratio']/bsub['Ec_ratio']:.1f}x SUB!), <n>={bsup['mean_n']:.4f}")
    assert bsub['Ec_ratio'] < 0.05 and bsub['mean_n'] > 0.85 and bsub_flat < 0.15
    assert r_bsub['history'][-1][1] < r_bsub['history'][0][1]
    assert bsup['Nv'] > 5.0 * bsub['Nv'] and bsup['mean_n'] < 0.30 and bsup['Ec_ratio'] > 1.0

    print()
    verify_module_4()

    total_time = time.perf_counter() - t_global
    print("=" * 100)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Single-core wall-clock time: {total_time:.2f} s (< 300 s limit).")
    print("=" * 100)
    assert total_time < 300.0


if __name__ == "__main__":
    main()
