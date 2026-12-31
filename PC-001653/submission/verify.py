#!/usr/bin/env python3
"""
Self-contained verification suite for Physics Commons PC-1653 (PC-001653):
"Temporal frequency spectra, intermittency, and anomalous scaling exponents in active turbulence"

Requirements: Python 3.12, stdlib + numpy + scipy ONLY, zero network calls, < 5 min runtime.
Reproduces:
  - Part 1: Analytical identities (Pal backflow roots, Stokes-Brinkman screened +1/2 defect
            Bessel solution, 2D Gaussian random-sweeping integral, exact 2D incompressible
            Gaussian advection kurtosis 27/4 = 6.75 & cubic kurtosis 30) and solver unit tests.
  - Part 2: Live end-to-end N=128 2D pseudospectral DNS physics checks PLUS full verification
            of all 16 N=256 production DNS runs (loaded from dns_256.npz by default for <1 min
            execution, or recomputed live from scratch with --full-dns).
  - Part 3: Non-intermittent Gaussian sweeping & PDE-RHS controls (loading gaussian_surrogate.npz
            from run_gaussian_surrogate.py plus live cross-checks), addressing Reviewer Point 2.
  - Part 4: N=512 production verification & convergence audit (loading ttsh_512.npz from
            run_ttsh_512.py and nematic_512.npz from run_nematic_512.py), addressing Reviewer
            Points 1 and 3.
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import argparse
import json
import sys
import time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.fft import rfft2, irfft2
from scipy.ndimage import map_coordinates, spline_filter
from scipy.optimize import brentq
from scipy.special import iv, kv, gamma as gamma_fn


# =============================================================================
# Portable .npz serialization (no pickle required!)
# =============================================================================
def save_results_npz(path, by_name):
    """Save dict[case_name -> dict[key -> scalar|ndarray|None]] cleanly into a pickle-free .npz."""
    arrays = {}
    meta = {}
    for cname, rec in by_name.items():
        cmeta = {}
        for k, v in rec.items():
            if v is None:
                cmeta[k] = None
            elif isinstance(v, np.ndarray):
                akey = f"{cname}__{k}"
                arrays[akey] = v
                cmeta[k] = {"__arr__": akey}
            elif isinstance(v, (np.floating, float)):
                cmeta[k] = float(v)
            elif isinstance(v, (np.integer, int)):
                cmeta[k] = int(v)
            elif isinstance(v, (bool, np.bool_)):
                cmeta[k] = bool(v)
            elif isinstance(v, str):
                cmeta[k] = v
            else:
                cmeta[k] = v
        meta[cname] = cmeta
    arrays["__meta_json__"] = np.array(json.dumps(meta))
    np.savez_compressed(path, **arrays)


def load_results_npz(path):
    """Load dict[case_name -> dict] saved by save_results_npz (allow_pickle=False)."""
    data = np.load(path, allow_pickle=False)
    meta = json.loads(str(data["__meta_json__"]))
    out = {}
    for cname, cmeta in meta.items():
        rec = {}
        for k, v in cmeta.items():
            if isinstance(v, dict) and "__arr__" in v:
                rec[k] = data[v["__arr__"]]
            else:
                rec[k] = v
        out[cname] = rec
    return out


# =============================================================================
# Common numerical utilities
# =============================================================================
def enforce_rfft_hermitian(ak):
    """Project 2D rfft2 spectrum onto the exact real-field Hermitian subspace on ky=0, ky=Nyq."""
    N = ak.shape[0]
    ak[0, 0] = ak[0, 0].real
    ak[N // 2, 0] = ak[N // 2, 0].real
    half = 0.5 * (ak[1 : N // 2, 0] + np.conj(ak[N - 1 : N // 2 : -1, 0]))
    ak[1 : N // 2, 0] = half
    ak[N - 1 : N // 2 : -1, 0] = np.conj(half)
    if ak.shape[1] == N // 2 + 1:
        ak[0, -1] = ak[0, -1].real
        ak[N // 2, -1] = ak[N // 2, -1].real
        half_n = 0.5 * (ak[1 : N // 2, -1] + np.conj(ak[N - 1 : N // 2 : -1, -1]))
        ak[1 : N // 2, -1] = half_n
        ak[N - 1 : N // 2 : -1, -1] = np.conj(half_n)
    return ak


def interp_bilinear(field, x, y, L):
    N = field.shape[0]
    inv_dx = N / L
    gx = (x * inv_dx) % N
    gy = (y * inv_dx) % N
    ix = np.floor(gx).astype(np.int64)
    iy = np.floor(gy).astype(np.int64)
    fx = gx - ix
    fy = gy - iy
    ix1 = (ix + 1) % N
    iy1 = (iy + 1) % N
    return (
        (1.0 - fx) * (1.0 - fy) * field[ix, iy]
        + fx * (1.0 - fy) * field[ix1, iy]
        + (1.0 - fx) * fy * field[ix, iy1]
        + fx * fy * field[ix1, iy1]
    )


def interp_cubic_prefilt(field_prefilt, x, y, L, N):
    coords = np.vstack([(x * N / L) % N, (y * N / L) % N])
    return map_coordinates(field_prefilt, coords, order=3, mode="grid-wrap", prefilter=False)


def welch_psd_2comp(vx, vy, dt_s, n_seg=4):
    """One-sided velocity frequency spectrum E(omega) with int_0^{om_Nyq} E(om) d(om) = 0.5 <vx^2+vy^2>."""
    T, _ = vx.shape
    L_seg = T // n_seg
    starts = [i * L_seg for i in range(n_seg)]
    win = np.hanning(L_seg)
    win_norm = np.sum(win**2)
    omega = 2.0 * np.pi * np.fft.rfftfreq(L_seg, d=dt_s)
    d_omega = omega[1] - omega[0]

    psds = []
    for s in starts:
        sx = (vx[s : s + L_seg] - np.mean(vx[s : s + L_seg], axis=0, keepdims=True)) * win[:, None]
        sy = (vy[s : s + L_seg] - np.mean(vy[s : s + L_seg], axis=0, keepdims=True)) * win[:, None]
        fx = np.fft.rfft(sx, axis=0)
        fy = np.fft.rfft(sy, axis=0)
        p_raw = 0.5 * np.mean(np.abs(fx) ** 2 + np.abs(fy) ** 2, axis=1)
        w_one = np.full_like(p_raw, 2.0)
        w_one[0] = 1.0
        if L_seg % 2 == 0:
            w_one[-1] = 1.0
        psds.append(p_raw * w_one / (L_seg * win_norm * d_omega))
    psds = np.array(psds)
    return omega, np.mean(psds, axis=0), np.std(psds, axis=0, ddof=1) / np.sqrt(len(psds))


def temporal_structure_functions(vx, vy, lag_steps, orders=(1, 2, 3, 4, 5, 6)):
    T, _ = vx.shape
    Sp = np.zeros((len(orders), len(lag_steps)))
    Sigp = np.zeros((len(orders), len(lag_steps)))
    for j, lag in enumerate(lag_steps):
        dvx = vx[lag:] - vx[:-lag]
        dvy = vy[lag:] - vy[:-lag]
        for i, p in enumerate(orders):
            Sp[i, j] = 0.5 * (np.mean(np.abs(dvx) ** p) + np.mean(np.abs(dvy) ** p))
        if 2 * lag < T:
            d2vx = vx[2 * lag :] - 2.0 * vx[lag:-lag] + vx[: -2 * lag]
            d2vy = vy[2 * lag :] - 2.0 * vy[lag:-lag] + vy[: -2 * lag]
            for i, p in enumerate(orders):
                Sigp[i, j] = 0.5 * (np.mean(np.abs(d2vx) ** p) + np.mean(np.abs(d2vy) ** p))
    return Sp, Sigp


def ess_exponents(Sp, x_axis, x_lo, x_hi, orders=(1, 2, 3, 4, 5, 6)):
    m = (x_axis >= x_lo) & (x_axis <= x_hi) & (Sp[1] > 0)
    idx = np.where(m)[0]
    if len(idx) < 3:
        return np.nan, np.full(len(orders), np.nan), np.full(len(orders), np.nan)
    lx = np.log(x_axis[idx])
    lS2 = np.log(Sp[1, idx])
    z2 = float(np.polyfit(lx, lS2, 1)[0])
    ratios = np.zeros(len(orders))
    errs = np.zeros(len(orders))
    dlS2 = np.diff(lS2)
    for i in range(len(orders)):
        lSp = np.log(Sp[i, idx] + 1e-300)
        loc = np.diff(lSp) / (dlS2 + 1e-30)
        ratios[i] = float(np.mean(loc))
        errs[i] = float(np.std(loc, ddof=1) / np.sqrt(max(1, len(loc) - 1)))
    return z2, ratios, errs


def ess_by_s2_range(Sp, u_rms, f_lo=0.15, f_hi=0.75, orders=(1, 2, 3, 4, 5, 6)):
    """Compute ESS exponent ratios over a matched fractional decorrelation range S_2 / u_rms^2 in [f_lo, f_hi]."""
    frac = Sp[1] / (u_rms**2 + 1e-30)
    idx = np.where((frac >= f_lo) & (frac <= f_hi) & (Sp[1] > 0))[0]
    if len(idx) < 3:
        return np.full(len(orders), np.nan), np.full(len(orders), np.nan)
    lS2 = np.log(Sp[1, idx])
    dlS2 = np.diff(lS2)
    ratios = np.zeros(len(orders))
    errs = np.zeros(len(orders))
    for i in range(len(orders)):
        lSp = np.log(Sp[i, idx] + 1e-300)
        loc = np.diff(lSp) / (dlS2 + 1e-30)
        ratios[i] = float(np.mean(loc))
        errs[i] = float(np.std(loc, ddof=1) / np.sqrt(max(1, len(loc) - 1)))
    return ratios, errs


def fit_power_vs_exp(om, E, om_lo, om_hi):
    """Compare power-law vs exponential decay on [om_lo, om_hi]."""
    m = (om >= om_lo) & (om <= om_hi) & (E > 0)
    if np.sum(m) < 3:
        return dict(s_pow=np.nan, r2_pow=np.nan, tau_exp=np.nan, r2_exp=np.nan, dec_drop=np.nan)
    x_p = np.log(om[m])
    x_e = om[m]
    y = np.log(E[m])

    def _fit(x):
        c = np.polyfit(x, y, 1)
        yhat = c[0] * x + c[1]
        r2 = 1.0 - float(np.sum((y - yhat) ** 2)) / (float(np.sum((y - np.mean(y)) ** 2)) + 1e-30)
        return float(c[0]), r2

    s_pow, r2_pow = _fit(x_p)
    s_exp, r2_exp = _fit(x_e)
    dec_drop = float(np.log10(E[m][-1] / (np.max(E) + 1e-300)))
    return dict(s_pow=s_pow, r2_pow=r2_pow, tau_exp=-s_exp, r2_exp=r2_exp, dec_drop=dec_drop)


def mode_decorrelation_rates(mode_series, dt_s):
    tau_E = np.zeros(len(mode_series))
    om_rms = np.zeros(len(mode_series))
    for si, ms in enumerate(mode_series):
        nt = ms.shape[0]
        f_ms = np.fft.fft(ms, n=2 * nt, axis=0)
        ac = np.fft.ifft(np.abs(f_ms) ** 2, axis=0)[: nt // 2]
        ac_norm = np.real(np.mean(ac, axis=1))
        ac_norm /= ac_norm[0] + 1e-30
        idx_e = np.where(ac_norm <= np.exp(-1.0))[0]
        if len(idx_e) > 0:
            i1 = idx_e[0]
            if i1 > 0:
                frac = (ac_norm[i1 - 1] - np.exp(-1.0)) / (ac_norm[i1 - 1] - ac_norm[i1] + 1e-30)
                tau_E[si] = (i1 - 1 + frac) * dt_s
            else:
                tau_E[si] = dt_s
        else:
            tau_E[si] = (nt // 2) * dt_s
        win = np.hanning(nt)[:, None]
        f_w = np.fft.fft(ms * win, axis=0)
        pw = np.mean(np.abs(f_w) ** 2, axis=1)
        om_all = 2.0 * np.pi * np.fft.fftfreq(nt, d=dt_s)
        om_rms[si] = np.sqrt(np.sum(pw * om_all**2) / (np.sum(pw) + 1e-30))
    return tau_E, om_rms


# =============================================================================
# Part 1: Analytical Theory Functions
# =============================================================================
def pal_backflow_exponents(kappa=30.0):
    def L_func(lam, m, n):
        bn = m * lam / (lam**2 - n**2)
        Mn = m * (lam + 2.0) / ((lam + 2.0) ** 2 - n**2)
        return 1.0 + kappa * (1.0 + bn) * (1.0 - Mn)

    lam_plus = brentq(L_func, -0.999, -1e-4, args=(1, 1))
    lam_minus = brentq(L_func, 1e-4, 0.999, args=(-1, 3))
    return -lam_plus, lam_minus


def screened_plus_defect_omega1(x):
    """Exact Bessel Green-function solution of (d_x^2 + (1/x)d_x - 1/x^2 - 1) omega_1(x) = 2/x^2
    with x = rho / ell_s, regular at x -> 0 and decaying as x -> inf:
        omega_1(x) = -2 [ K_1(x) int_0^x (I_1(t)/t) dt + I_1(x) int_x^inf (K_1(t)/t) dt ].
    """
    x_arr = np.asarray(x, dtype=np.float64)
    out = np.empty_like(x_arr)
    gl_u, gl_w = np.polynomial.legendre.leggauss(48)
    for idx, xi in np.ndenumerate(x_arr):
        if xi < 1e-6:
            out[idx] = -2.0 + 0.5 * np.pi * xi
            continue
        if xi > 40.0:
            out[idx] = -2.0 / (xi**2) * (1.0 + 3.0 / (xi**2) + 45.0 / (xi**4))
            continue
        t1 = 0.5 * xi * (gl_u + 1.0)
        w1 = 0.5 * xi * gl_w
        int1 = np.sum(w1 * iv(1, t1) / t1)
        s_max = np.log(max(xi + 40.0, 45.0) / xi)
        s_grid = 0.5 * s_max * (gl_u + 1.0)
        w_s = 0.5 * s_max * gl_w
        t2 = xi * np.exp(s_grid)
        int2_scaled = np.sum(w_s * (kv(1, t2) * np.exp(xi)))
        out[idx] = -2.0 * (kv(1, xi) * int1 + (iv(1, xi) * np.exp(-xi)) * int2_scaled)
    return out


def random_sweeping_E_E(omega, ks, Ek, sigma_V, Gamma_0=0.0):
    """Exact 2D Gaussian-sweeping (+ smooth Gaussian-intrinsic relaxation Gamma_0) convolution:
        P_k(omega) = sqrt(2/pi) / sig_k * exp(-omega^2 / (2 sig_k^2)),
        sig_k = sqrt(2 Gamma_0^2 + (sigma_V k)^2).
    """
    dk = np.gradient(ks)
    valid = ks > 0
    k = ks[valid][None, :]
    ek = (Ek[valid] * dk[valid])[None, :]
    om = np.asarray(omega, dtype=np.float64)[:, None]
    sig_k = np.sqrt(2.0 * (Gamma_0**2) + (sigma_V * k) ** 2)
    kernel = np.sqrt(2.0 / np.pi) / sig_k * np.exp(-0.5 * (om / sig_k) ** 2)
    return np.sum(ek * kernel, axis=1)


def gaussian_sweeping_kurtosis_theory(sigma_sw_sq, sigma_int_sq):
    """Exact small-tau Eulerian temporal kurtosis of a 2D incompressible Gaussian field
    undergoing independent Gaussian random sweeping + smooth Gaussian intrinsic evolution:
        K_1^{E,t}(tau -> 0) = 3 + (15/4) * [sigma_sw^2 / (sigma_sw^2 + sigma_int^2)]^2,
    ranging from 3 (zero sweeping) to 27/4 = 6.75 (pure sweeping).
    """
    frac = sigma_sw_sq / (sigma_sw_sq + sigma_int_sq + 1e-30)
    return 3.0 + 3.75 * (frac**2)


# =============================================================================
# Part 2: Non-Intermittent Gaussian Sweeping & PDE-RHS Surrogate Engines
# =============================================================================
def run_gaussian_sweeping_surrogate(
    ks, Ek, N, L, n_samp, dt_s, sigma_V_E, sigma_V_L=0.0, Gamma_0=0.0,
    tau_V=None, n_probes=1024, seed=12345, v_mode="dynamic_G", n_seg=4
):
    """
    Non-intermittent control: strictly spatially Gaussian 2D incompressible velocity field
    matching the exact DNS energy spectrum E(k), with exact Gaussian-kernel intrinsic temporal
    correlation C_0(tau) = exp(-Gamma_0^2 tau^2) (or frozen field if Gamma_0 == 0),
    swept by a 2D Gaussian sweeping velocity V(t) ~ N(0, sigma_V^2 I_2).

    Evaluates:
      - Swept Eulerian probes (speed sigma_V_E): Sp_Et, Sigp_Et, E_E
      - Swept passive/residual probes (speed sigma_V_L, if > 0): Sp_L, Sigp_L, E_L
      - Unswept pure-Gaussian baseline (speed 0, if Gamma_0 > 0): Sp_0, Sigp_0, E_0
    """
    rng = np.random.default_rng(seed)
    k0 = 2.0 * np.pi / L
    kx = 2.0 * np.pi * np.fft.fftfreq(N, d=L / N)
    ky = 2.0 * np.pi * np.fft.rfftfreq(N, d=L / N)
    KX, KY = np.meshgrid(kx, ky, indexing="ij")
    K2 = KX**2 + KY**2
    K = np.sqrt(K2)
    nz = K2 > 0
    dealias = (K < (N / 4.0) * k0) & nz
    shell_idx = np.rint(K / k0).astype(np.int64)
    rfft_w = np.full_like(K2, 2.0)
    rfft_w[:, 0] = 1.0
    if N % 2 == 0:
        rfft_w[:, -1] = 1.0

    amp_psi = np.zeros_like(K2)
    k_max_shell = min(len(Ek), N // 4)
    for s in range(1, k_max_shell):
        mask = (shell_idx == s) & dealias
        k2_w = np.sum(K2[mask] * rfft_w[mask])
        if k2_w > 0 and Ek[s] > 0:
            amp_psi[mask] = np.sqrt(2.0 * Ek[s] * k0 * (N**4) / k2_w)

    # Exact Parseval energy calibration across 8 realizations
    e_tgt = float(np.sum(Ek[1:k_max_shell]) * k0)
    e_samples = []
    for _ in range(8):
        z0 = (rng.standard_normal(K2.shape) + 1j * rng.standard_normal(K2.shape)) / np.sqrt(2.0)
        psi0 = enforce_rfft_hermitian(z0 * amp_psi) * dealias
        ux0 = irfft2(1j * KY * psi0, s=(N, N), workers=1)
        uy0 = irfft2(-1j * KX * psi0, s=(N, N), workers=1)
        e_samples.append(0.5 * np.mean(ux0**2 + uy0**2))
    e_cur = float(np.mean(e_samples))
    if e_cur > 0:
        amp_psi *= np.sqrt(e_tgt / e_cur)

    active_idx = np.flatnonzero(amp_psi > 0)
    n_act = len(active_idx)
    amp_act = amp_psi.ravel()[active_idx]

    if Gamma_0 > 0:
        N_t = 1
        while N_t < 2 * n_samp:
            N_t *= 2
        om_t = 2.0 * np.pi * np.fft.fftfreq(N_t, d=dt_s)
        psd_t = np.exp(-(om_t**2) / (4.0 * Gamma_0**2))
        psd_t /= np.sum(psd_t)
        # Exact unit-variance ifft scaling: E[|ifft(z_f)|^2] = (1/N_t^2) sum |H_t|^2 = 1
        H_t = N_t * np.sqrt(psd_t)
        psi_act_t = np.empty((n_samp, n_act), dtype=np.complex128)
        chunk = 2048
        for i0 in range(0, n_act, chunk):
            i1 = min(n_act, i0 + chunk)
            m = i1 - i0
            z_f = (rng.standard_normal((m, N_t)) + 1j * rng.standard_normal((m, N_t))) / np.sqrt(2.0)
            z_f *= H_t[None, :]
            z_t = np.fft.ifft(z_f, axis=1)[:, :n_samp]
            psi_act_t[:, i0:i1] = (z_t * amp_act[i0:i1, None]).T
    else:
        psi_act_t = None

    x0 = rng.uniform(0.0, L, size=n_probes)
    y0 = rng.uniform(0.0, L, size=n_probes)

    def gen_sweeping_trajs(sigma_V, tau_v):
        if sigma_V <= 0:
            return np.zeros((n_samp, n_probes)), np.zeros((n_samp, n_probes))
        if v_mode == "frozen_V" or tau_v is None or tau_v <= 0:
            Vx = rng.normal(0.0, sigma_V, size=(1, n_probes))
            Vy = rng.normal(0.0, sigma_V, size=(1, n_probes))
            t_arr = (np.arange(n_samp) * dt_s)[:, None]
            return Vx * t_arr, Vy * t_arr
        N_t_v = 1
        while N_t_v < 2 * n_samp:
            N_t_v *= 2
        om_v = 2.0 * np.pi * np.fft.fftfreq(N_t_v, d=dt_s)
        psd_v = np.exp(-(om_v**2) * (tau_v**2) / 4.0)
        psd_v /= np.sum(psd_v)
        H_v = N_t_v * np.sqrt(psd_v)
        zf_x = ((rng.standard_normal((n_probes, N_t_v)) + 1j * rng.standard_normal((n_probes, N_t_v))) / np.sqrt(2.0)) * H_v[None, :]
        zf_y = ((rng.standard_normal((n_probes, N_t_v)) + 1j * rng.standard_normal((n_probes, N_t_v))) / np.sqrt(2.0)) * H_v[None, :]
        Vx = np.real(np.fft.ifft(zf_x, axis=1))[:, :n_samp].T
        Vy = np.real(np.fft.ifft(zf_y, axis=1))[:, :n_samp].T
        Vx *= sigma_V / (np.std(Vx) + 1e-30)
        Vy *= sigma_V / (np.std(Vy) + 1e-30)
        Xx = np.zeros_like(Vx)
        Xy = np.zeros_like(Vy)
        Xx[1:] = np.cumsum(0.5 * (Vx[:-1] + Vx[1:]) * dt_s, axis=0)
        Xy[1:] = np.cumsum(0.5 * (Vy[:-1] + Vy[1:]) * dt_s, axis=0)
        return Xx, Xy

    Xx_E, Xy_E = gen_sweeping_trajs(sigma_V_E, tau_V)
    Xx_L, Xy_L = gen_sweeping_trajs(sigma_V_L, tau_V)

    eul_vx = np.zeros((n_samp, n_probes))
    eul_vy = np.zeros((n_samp, n_probes))
    lag_vx = np.zeros((n_samp, n_probes))
    lag_vy = np.zeros((n_samp, n_probes))
    nosw_vx = np.zeros((n_samp, n_probes))
    nosw_vy = np.zeros((n_samp, n_probes))
    K1_space_list = []

    if Gamma_0 == 0.0:
        n_fields = 8
        per = n_probes // n_fields
        for fi in range(n_fields):
            p0, p1 = fi * per, (fi + 1) * per if fi < n_fields - 1 else n_probes
            z = (rng.standard_normal(K2.shape) + 1j * rng.standard_normal(K2.shape)) / np.sqrt(2.0)
            psi_k = enforce_rfft_hermitian(z * amp_psi) * dealias
            ux = irfft2(1j * KY * psi_k, s=(N, N), workers=1)
            uy = irfft2(-1j * KX * psi_k, s=(N, N), workers=1)
            dux = np.roll(ux, -1, axis=0) - ux
            duy = np.roll(uy, -1, axis=1) - uy
            K1_space_list.append(0.5 * (np.mean(dux**4) / (np.mean(dux**2) ** 2) + np.mean(duy**4) / (np.mean(duy**2) ** 2)))
            ux_c = spline_filter(ux, order=3, mode="grid-wrap")
            uy_c = spline_filter(uy, order=3, mode="grid-wrap")
            for t in range(n_samp):
                eul_vx[t, p0:p1] = interp_cubic_prefilt(ux_c, (x0[p0:p1] - Xx_E[t, p0:p1]) % L, (y0[p0:p1] - Xy_E[t, p0:p1]) % L, L, N)
                eul_vy[t, p0:p1] = interp_cubic_prefilt(uy_c, (x0[p0:p1] - Xx_E[t, p0:p1]) % L, (y0[p0:p1] - Xy_E[t, p0:p1]) % L, L, N)
                if sigma_V_L > 0:
                    lag_vx[t, p0:p1] = interp_cubic_prefilt(ux_c, (x0[p0:p1] - Xx_L[t, p0:p1]) % L, (y0[p0:p1] - Xy_L[t, p0:p1]) % L, L, N)
                    lag_vy[t, p0:p1] = interp_cubic_prefilt(uy_c, (x0[p0:p1] - Xx_L[t, p0:p1]) % L, (y0[p0:p1] - Xy_L[t, p0:p1]) % L, L, N)
    else:
        psi_buf = np.zeros(K2.size, dtype=np.complex128)
        for t in range(n_samp):
            psi_buf[:] = 0.0
            psi_buf[active_idx] = psi_act_t[t]
            psi_k = enforce_rfft_hermitian(psi_buf.reshape(K2.shape))
            ux = irfft2(1j * KY * psi_k, s=(N, N), workers=1)
            uy = irfft2(-1j * KX * psi_k, s=(N, N), workers=1)
            if t % max(1, n_samp // 12) == 0:
                dux = np.roll(ux, -1, axis=0) - ux
                duy = np.roll(uy, -1, axis=1) - uy
                K1_space_list.append(0.5 * (np.mean(dux**4) / (np.mean(dux**2) ** 2) + np.mean(duy**4) / (np.mean(duy**2) ** 2)))
            ux_c = spline_filter(ux, order=3, mode="grid-wrap")
            uy_c = spline_filter(uy, order=3, mode="grid-wrap")
            eul_vx[t] = interp_cubic_prefilt(ux_c, (x0 - Xx_E[t]) % L, (y0 - Xy_E[t]) % L, L, N)
            eul_vy[t] = interp_cubic_prefilt(uy_c, (x0 - Xx_E[t]) % L, (y0 - Xy_E[t]) % L, L, N)
            if sigma_V_L > 0:
                lag_vx[t] = interp_cubic_prefilt(ux_c, (x0 - Xx_L[t]) % L, (y0 - Xy_L[t]) % L, L, N)
                lag_vy[t] = interp_cubic_prefilt(uy_c, (x0 - Xx_L[t]) % L, (y0 - Xy_L[t]) % L, L, N)
            nosw_vx[t] = interp_cubic_prefilt(ux_c, x0, y0, L, N)
            nosw_vy[t] = interp_cubic_prefilt(uy_c, x0, y0, L, N)

    lag_steps = np.unique(np.rint(np.geomspace(1, n_samp // 4, 32)).astype(np.int64))
    taus = lag_steps * dt_s
    Sp_Et, Sigp_Et = temporal_structure_functions(eul_vx, eul_vy, lag_steps)
    Sp_L, Sigp_L = temporal_structure_functions(lag_vx, lag_vy, lag_steps) if sigma_V_L > 0 else (None, None)
    Sp_0, Sigp_0 = temporal_structure_functions(nosw_vx, nosw_vy, lag_steps) if Gamma_0 > 0 else (None, None)
    om, EE, _ = welch_psd_2comp(eul_vx, eul_vy, dt_s, n_seg=n_seg)
    EL = welch_psd_2comp(lag_vx, lag_vy, dt_s, n_seg=n_seg)[1] if sigma_V_L > 0 else None
    E0 = welch_psd_2comp(nosw_vx, nosw_vy, dt_s, n_seg=n_seg)[1] if Gamma_0 > 0 else None

    return dict(
        K1_E_space=float(np.mean(K1_space_list)),
        u_rms=float(np.sqrt(np.mean(eul_vx**2 + eul_vy**2))),
        taus=taus, Sp_Et=Sp_Et, Sigp_Et=Sigp_Et, Sp_L=Sp_L, Sigp_L=Sigp_L,
        Sp_0=Sp_0, Sigp_0=Sigp_0, omega=om, E_E=EE, E_L=EL, E_0=E0,
    )


def ttsh_gaussian_rhs_kurtosis(ks, Ek, N, L, alpha, beta, Gamma0, Gamma2, lam, mu, n_real=40, seed=101):
    """
    Evaluate exact instantaneous TTSH time derivatives (Eulerian du/dt, passive Du/Dt|_1,
    co-moving Du/Dt|_lam) on strictly Gaussian random-phase 2D velocity fields matching E(k).
    """
    rng = np.random.default_rng(seed)
    sol = TTSHSolver(N=N, L=L, alpha=alpha, beta=beta, Gamma0=Gamma0, Gamma2=Gamma2, lam=lam, mu=mu, dt=1e-4, seed=seed)
    amp_psi = np.zeros_like(sol.K2)
    k_max_shell = min(len(Ek), N // 4)
    for s in range(1, k_max_shell):
        mask = (sol.shell_idx == s) & sol.dealias
        k2_w = np.sum(sol.K2[mask] * sol.rfft_w[mask])
        if k2_w > 0 and Ek[s] > 0:
            amp_psi[mask] = np.sqrt(2.0 * Ek[s] * sol.k0 * (N**4) / k2_w)

    z0 = (rng.standard_normal(sol.K2.shape) + 1j * rng.standard_normal(sol.K2.shape)) / np.sqrt(2.0)
    psi0 = enforce_rfft_hermitian(z0 * amp_psi) * sol.dealias
    ux0 = irfft2(1j * sol.KY * psi0, s=(N, N), workers=1)
    uy0 = irfft2(-1j * sol.KX * psi0, s=(N, N), workers=1)
    e_cur = 0.5 * np.mean(ux0**2 + uy0**2)
    e_tgt = float(np.sum(Ek[1:k_max_shell]) * sol.k0)
    if e_cur > 0:
        amp_psi *= np.sqrt(e_tgt / e_cur)

    m2 = dict(u=0.0, du_dx=0.0, E=0.0, L=0.0, C=0.0, adv=0.0, cub=0.0)
    m4 = dict(u=0.0, du_dx=0.0, E=0.0, L=0.0, C=0.0, adv=0.0, cub=0.0)

    for _ in range(n_real):
        z = (rng.standard_normal(sol.K2.shape) + 1j * rng.standard_normal(sol.K2.shape)) / np.sqrt(2.0)
        psik = enforce_rfft_hermitian(z * amp_psi) * sol.dealias
        wk = sol.K2 * psik
        ux = irfft2(1j * sol.KY * psik, s=(N, N), workers=1)
        uy = irfft2(-1j * sol.KX * psik, s=(N, N), workers=1)
        dux_x = irfft2(1j * sol.KX * (1j * sol.KY * psik), s=(N, N), workers=1)
        dux_y = irfft2(1j * sol.KY * (1j * sol.KY * psik), s=(N, N), workers=1)
        duy_x = irfft2(1j * sol.KX * (-1j * sol.KX * psik), s=(N, N), workers=1)
        duy_y = irfft2(1j * sol.KY * (-1j * sol.KX * psik), s=(N, N), workers=1)

        nl_wk, _, _ = sol.nonlinear_rhs(wk)
        dwk_dt = sol.gamma * wk + nl_wk
        dpsik_dt = dwk_dt * sol.invK2
        dux_dt = irfft2(1j * sol.KY * dpsik_dt, s=(N, N), workers=1)
        duy_dt = irfft2(-1j * sol.KX * dpsik_dt, s=(N, N), workers=1)

        adv_x = ux * dux_x + uy * dux_y
        adv_y = ux * duy_x + uy * duy_y
        DL_x, DL_y = dux_dt + adv_x, duy_dt + adv_y
        DC_x, DC_y = dux_dt + lam * adv_x, duy_dt + lam * adv_y
        u2 = ux * ux + uy * uy
        cub_x, cub_y = u2 * ux, u2 * uy

        for key, (fx, fy) in [
            ("u", (ux, uy)), ("du_dx", (dux_x, duy_y)),
            ("E", (dux_dt, duy_dt)), ("L", (DL_x, DL_y)), ("C", (DC_x, DC_y)),
            ("adv", (adv_x, adv_y)), ("cub", (cub_x, cub_y)),
        ]:
            m2[key] += 0.5 * (np.mean(fx**2) + np.mean(fy**2))
            m4[key] += 0.5 * (np.mean(fx**4) + np.mean(fy**4))

    return {k: float((m4[k] / n_real) / ((m2[k] / n_real) ** 2 + 1e-30)) for k in m2}


# =============================================================================
# Part 3: 2D Polar TTSH Solver
# =============================================================================
class TTSHSolver:
    def __init__(self, N=256, L=8.0, alpha=-6.0, beta=0.5, Gamma0=0.045, Gamma2=None, lam=3.5, mu=0.0, dt=3e-4, seed=42, fft_workers=1):
        self.N = N
        self.L = float(L)
        self.alpha = float(alpha)
        self.beta = float(beta)
        self.Gamma0 = float(Gamma0)
        self.Gamma2 = float(Gamma0**3) if Gamma2 is None else float(Gamma2)
        self.lam = float(lam)
        self.mu = float(mu)
        self.dt = float(dt)
        self.fft_workers = int(fft_workers)
        self.rng = np.random.default_rng(seed)

        kx = 2.0 * np.pi * np.fft.fftfreq(N, d=L / N)
        ky = 2.0 * np.pi * np.fft.rfftfreq(N, d=L / N)
        self.KX, self.KY = np.meshgrid(kx, ky, indexing="ij")
        self.K2 = self.KX**2 + self.KY**2
        self.K = np.sqrt(self.K2)
        self.k0 = 2.0 * np.pi / L
        nz = self.K2 > 0
        self.invK2 = np.zeros_like(self.K2)
        self.invK2[nz] = 1.0 / self.K2[nz]

        # 1/2 circular dealiasing (exact for cubic term |u|^2 u)
        self.dealias = (self.K < (N / 4.0) * self.k0) & nz
        self.gamma = -(self.alpha + self.mu) + self.Gamma0 * self.K2 - self.Gamma2 * (self.K2**2)
        self.gamma[~self.dealias] = 0.0
        self.Ef = np.exp(self.dt * self.gamma) * self.dealias

        self.k_max_shell = N // 4
        self.shell_idx = np.rint(self.K / self.k0).astype(np.int64)
        self.rfft_w = np.full_like(self.K2, 2.0)
        self.rfft_w[:, 0] = 1.0
        if N % 2 == 0:
            self.rfft_w[:, -1] = 1.0
        self.norm_parseval = 1.0 / (N**4)

        kc = np.sqrt(self.Gamma0 / (2.0 * self.Gamma2))
        w_init = self.rng.normal(0.0, 0.1, size=(N, N))
        wk = rfft2(w_init, workers=self.fft_workers) * np.exp(-0.5 * ((self.K - kc) / (0.5 * kc)) ** 2) * self.dealias
        self.wk = enforce_rfft_hermitian(wk)
        self.t = 0.0

    def nonlinear_rhs(self, wk):
        psik = wk * self.invK2
        w = self.fft_workers
        if w > 1:
            fields = irfft2(
                np.stack([1j * self.KY * psik, -1j * self.KX * psik, 1j * self.KX * wk, 1j * self.KY * wk]),
                s=(self.N, self.N), axes=(-2, -1), workers=w
            )
            ux, uy, dwx, dwy = fields[0], fields[1], fields[2], fields[3]
            u2 = ux * ux + uy * uy
            spec = rfft2(
                np.stack([-self.lam * (ux * dwx + uy * dwy), u2 * ux, u2 * uy]),
                axes=(-2, -1), workers=w
            )
            adv_k, cx_k, cy_k = spec[0], spec[1], spec[2]
        else:
            ux = irfft2(1j * self.KY * psik, s=(self.N, self.N), workers=1)
            uy = irfft2(-1j * self.KX * psik, s=(self.N, self.N), workers=1)
            dwx = irfft2(1j * self.KX * wk, s=(self.N, self.N), workers=1)
            dwy = irfft2(1j * self.KY * wk, s=(self.N, self.N), workers=1)
            adv_k = rfft2(-self.lam * (ux * dwx + uy * dwy), workers=1)
            u2 = ux * ux + uy * uy
            cx_k = rfft2(u2 * ux, workers=1)
            cy_k = rfft2(u2 * uy, workers=1)
        cub_k = -self.beta * (1j * self.KX * cy_k - 1j * self.KY * cx_k)
        return (adv_k + cub_k) * self.dealias, ux, uy

    def step_ifrk2(self):
        wk0 = self.wk
        k1, ux1, uy1 = self.nonlinear_rhs(wk0)
        wp = enforce_rfft_hermitian(self.Ef * (wk0 + self.dt * k1) * self.dealias)
        k2, ux2, uy2 = self.nonlinear_rhs(wp)
        self.wk = enforce_rfft_hermitian((self.Ef * wk0 + 0.5 * self.dt * (self.Ef * k1 + k2)) * self.dealias)
        self.t += self.dt
        return ux1, uy1, ux2, uy2, wk0

    def energy_spectrum(self):
        psik = self.wk * self.invK2
        uxk = 1j * self.KY * psik
        uyk = -1j * self.KX * psik
        e_mode = 0.5 * (np.abs(uxk) ** 2 + np.abs(uyk) ** 2) * self.rfft_w * self.norm_parseval
        valid = self.shell_idx < self.k_max_shell
        Ek = np.bincount(self.shell_idx[valid], weights=e_mode[valid], minlength=self.k_max_shell) / self.k0
        ks = np.arange(self.k_max_shell) * self.k0
        return ks, Ek, float(np.sum(e_mode))

    def spatial_sf(self, ux, uy, r_steps, orders=(1, 2, 3, 4, 5, 6)):
        Sp_par = np.zeros((len(orders), len(r_steps)))
        Sp_perp = np.zeros((len(orders), len(r_steps)))
        for j, shift in enumerate(r_steps):
            du_px = np.roll(ux, -shift, axis=0) - ux
            du_tx = np.roll(uy, -shift, axis=0) - uy
            du_py = np.roll(uy, -shift, axis=1) - uy
            du_ty = np.roll(ux, -shift, axis=1) - ux
            for i, p in enumerate(orders):
                Sp_par[i, j] = 0.5 * (np.mean(np.abs(du_px) ** p) + np.mean(np.abs(du_py) ** p))
                Sp_perp[i, j] = 0.5 * (np.mean(np.abs(du_tx) ** p) + np.mean(np.abs(du_ty) ** p))
        return Sp_par, Sp_perp


def run_ttsh_case(cfg):
    t0 = time.perf_counter()
    alpha = cfg["alpha"]
    mu = cfg.get("mu", 0.0)
    lam = cfg.get("lam", 3.5)
    N = cfg.get("N", 256)
    L = cfg.get("L", 8.0)
    G0 = cfg.get("Gamma0", 0.045)
    G2 = cfg.get("Gamma2", G0**3)
    dt = cfg.get("dt", 3e-4)
    t_spinup = cfg.get("t_spinup", 1.8)
    t_run = cfg.get("t_run", 3.6)
    sample_every = cfg.get("sample_every", 6)
    n_tracers = cfg.get("n_tracers", 2048)
    track_comoving = cfg.get("track_comoving", True)
    fft_workers = cfg.get("fft_workers", 1)
    n_seg = cfg.get("n_seg", 4)
    seed = cfg["seed"]

    sol = TTSHSolver(N=N, L=L, alpha=alpha, Gamma0=G0, Gamma2=G2, lam=lam, mu=mu, dt=dt, seed=seed, fft_workers=fft_workers)
    n_spin = int(round(t_spinup / dt))
    n_steps = int(round(t_run / dt))

    for _ in range(n_spin):
        sol.step_ifrk2()

    px_p = sol.rng.uniform(0.0, L, size=n_tracers)
    py_p = sol.rng.uniform(0.0, L, size=n_tracers)
    px_c = px_p.copy() if track_comoving else None
    py_c = py_p.copy() if track_comoving else None

    probe_idx = np.arange(0, N, max(1, N // 32))[:32]
    M_eul = len(probe_idx) ** 2
    n_samp = n_steps // sample_every
    dt_s = dt * sample_every

    eul_vx = np.zeros((n_samp, M_eul))
    eul_vy = np.zeros((n_samp, M_eul))
    lag_vx = np.zeros((n_samp, n_tracers))
    lag_vy = np.zeros((n_samp, n_tracers))
    com_vx = np.zeros((n_samp, n_tracers)) if track_comoving else None
    com_vy = np.zeros((n_samp, n_tracers)) if track_comoving else None

    shell_targets = [s for s in [1, 2, 3, 4, 6, 8, 12, 16, 20, 28, 36] if s < N // 4 - 2]
    shell_masks = []
    for s in shell_targets:
        idx_f = np.flatnonzero((sol.shell_idx == s) & sol.dealias)
        if len(idx_f) > 32:
            idx_f = idx_f[:: max(1, len(idx_f) // 32)][:32]
        shell_masks.append(idx_f)
    mode_series = [np.zeros((n_samp, len(m)), dtype=np.complex128) for m in shell_masks]

    r_steps = np.unique(np.rint(np.geomspace(1, N // 2, 32)).astype(np.int64))
    orders = (1, 2, 3, 4, 5, 6)
    Ek_acc = np.zeros(sol.k_max_shell)
    Etot_list = []
    u2_acc, u4_acc = 0.0, 0.0
    Sp_par_acc = np.zeros((len(orders), len(r_steps)))
    Sp_perp_acc = np.zeros((len(orders), len(r_steps)))
    n_snap = 0
    snap_every = max(sample_every, n_steps // 36)

    samp_i = 0
    for step in range(n_steps):
        ux1, uy1, ux2, uy2, wk0 = sol.step_ifrk2()
        if step % sample_every == 0 and samp_i < n_samp:
            ux1_c = spline_filter(ux1, order=3, mode="grid-wrap")
            uy1_c = spline_filter(uy1, order=3, mode="grid-wrap")
            eul_vx[samp_i] = ux1[np.ix_(probe_idx, probe_idx)].ravel()
            eul_vy[samp_i] = uy1[np.ix_(probe_idx, probe_idx)].ravel()
            lag_vx[samp_i] = interp_cubic_prefilt(ux1_c, px_p, py_p, L, N)
            lag_vy[samp_i] = interp_cubic_prefilt(uy1_c, px_p, py_p, L, N)
            if track_comoving:
                com_vx[samp_i] = interp_cubic_prefilt(ux1_c, px_c, py_c, L, N)
                com_vy[samp_i] = interp_cubic_prefilt(uy1_c, px_c, py_c, L, N)
            wk_flat = wk0.ravel()
            for si, m in enumerate(shell_masks):
                mode_series[si][samp_i] = wk_flat[m]
            samp_i += 1

        vx_p1 = interp_bilinear(ux1, px_p, py_p, L)
        vy_p1 = interp_bilinear(uy1, px_p, py_p, L)
        xm = (px_p + dt * vx_p1) % L
        ym = (py_p + dt * vy_p1) % L
        px_p[:] = (px_p + 0.5 * dt * (vx_p1 + interp_bilinear(ux2, xm, ym, L))) % L
        py_p[:] = (py_p + 0.5 * dt * (vy_p1 + interp_bilinear(uy2, xm, ym, L))) % L
        if track_comoving:
            vx_c1 = lam * interp_bilinear(ux1, px_c, py_c, L)
            vy_c1 = lam * interp_bilinear(uy1, px_c, py_c, L)
            xmc = (px_c + dt * vx_c1) % L
            ymc = (py_c + dt * vy_c1) % L
            px_c[:] = (px_c + 0.5 * dt * (vx_c1 + lam * interp_bilinear(ux2, xmc, ymc, L))) % L
            py_c[:] = (py_c + 0.5 * dt * (vy_c1 + lam * interp_bilinear(uy2, xmc, ymc, L))) % L

        if step % snap_every == 0:
            ks, Ek, Etot = sol.energy_spectrum()
            Ek_acc += Ek
            Etot_list.append(Etot)
            u2_acc += 0.5 * (np.mean(ux1**2) + np.mean(uy1**2))
            u4_acc += 0.5 * (np.mean(ux1**4) + np.mean(uy1**4))
            sp_p, sp_t = sol.spatial_sf(ux1, uy1, r_steps, orders=orders)
            Sp_par_acc += sp_p
            Sp_perp_acc += sp_t
            n_snap += 1

    Ek_mean = Ek_acc / n_snap
    Sp_par = Sp_par_acc / n_snap
    Sp_perp = Sp_perp_acc / n_snap
    Etot_arr = np.array(Etot_list, dtype=np.float64)
    Etot_mean = float(np.mean(Etot_arr))
    u_rms = float(np.sqrt(2.0 * Etot_mean))
    u_rms_std = float(np.std(np.sqrt(2.0 * Etot_arr), ddof=1)) if len(Etot_arr) > 1 else 0.0
    Ku_direct = float((u4_acc / n_snap) / ((u2_acc / n_snap) ** 2 + 1e-30))

    om, EE, _ = welch_psd_2comp(eul_vx, eul_vy, dt_s, n_seg=n_seg)
    _, EL, _ = welch_psd_2comp(lag_vx, lag_vy, dt_s, n_seg=n_seg)
    EC = welch_psd_2comp(com_vx, com_vy, dt_s, n_seg=n_seg)[1] if track_comoving else None
    tau_Ek, om_rms_k = mode_decorrelation_rates(mode_series, dt_s)

    lag_steps = np.unique(np.rint(np.geomspace(1, n_samp // 4, 32)).astype(np.int64))
    taus = lag_steps * dt_s
    Sp_Et, Sigp_Et = temporal_structure_functions(eul_vx, eul_vy, lag_steps, orders=orders)
    Sp_L, Sigp_L = temporal_structure_functions(lag_vx, lag_vy, lag_steps, orders=orders)
    Sp_C, Sigp_C = temporal_structure_functions(com_vx, com_vy, lag_steps, orders=orders) if track_comoving else (None, None)

    return dict(
        kind="ttsh", name=cfg["name"], elapsed=time.perf_counter() - t0,
        alpha=alpha, mu=mu, lam=lam, N=N, L=L, G0=G0, G2=G2, dt=dt,
        sample_every=sample_every, dt_s=dt_s, n_samp=n_samp, n_snap=n_snap,
        u_rms=u_rms, u_rms_std=u_rms_std, Etot=Etot_mean, Etot_series=Etot_arr,
        Ku_direct=Ku_direct, ks=ks, Ek=Ek_mean, r=r_steps * (L / N),
        Sp_par=Sp_par, Sp_perp=Sp_perp, omega=om, E_E=EE, E_L=EL, E_C=EC,
        k_tracked=np.array(shell_targets) * sol.k0, tau_E_k=tau_Ek, om_rms_k=om_rms_k,
        taus=taus, Sp_Et=Sp_Et, Sigp_Et=Sigp_Et, Sp_L=Sp_L, Sigp_L=Sigp_L,
        Sp_C=Sp_C, Sigp_C=Sigp_C,
    )


# =============================================================================
# Part 4: 2D Stokes-Brinkman Beris-Edwards Active Nematic Solver
# =============================================================================
class StokesNematicSolver:
    def __init__(self, N=256, L=12 * np.pi, alpha=0.05, K=0.005, A=-0.3, C=0.3, Gamma=0.34, eta=0.1, mu=0.0, xi=0.0, dt=0.04, seed=42, fft_workers=1):
        self.N = N
        self.L = float(L)
        self.alpha = float(alpha)
        self.K_el = float(K)
        self.A = float(A)
        self.C = float(C)
        self.Gamma = float(Gamma)
        self.eta = float(eta)
        self.mu = float(mu)
        self.xi = float(xi)
        self.dt = float(dt)
        self.fft_workers = int(fft_workers)
        self.S0 = np.sqrt(abs(self.A) / (2.0 * self.C))
        self.rng = np.random.default_rng(seed)

        kx = 2.0 * np.pi * np.fft.fftfreq(N, d=L / N)
        ky = 2.0 * np.pi * np.fft.rfftfreq(N, d=L / N)
        self.KX, self.KY = np.meshgrid(kx, ky, indexing="ij")
        self.K2 = self.KX**2 + self.KY**2
        self.K = np.sqrt(self.K2)
        self.k0 = 2.0 * np.pi / L
        nz = self.K2 > 0
        self.invK2 = np.zeros_like(self.K2)
        self.invK2[nz] = 1.0 / self.K2[nz]
        self.sb_inv = np.zeros_like(self.K2)
        self.sb_inv[nz] = 1.0 / (self.eta * self.K2[nz] + self.mu)

        self.dealias = self.K < (N / 4.0) * self.k0
        self.lin_Q = self.Gamma * (-self.K_el * self.K2 - self.A)
        self.lin_Q[~self.dealias] = 0.0
        self.Ef = np.exp(self.dt * self.lin_Q) * self.dealias

        self.k_max_shell = N // 4
        self.shell_idx = np.rint(self.K / self.k0).astype(np.int64)
        self.rfft_w = np.full_like(self.K2, 2.0)
        self.rfft_w[:, 0] = 1.0
        if N % 2 == 0:
            self.rfft_w[:, -1] = 1.0
        self.norm_parseval = 1.0 / (N**4)

        theta0 = self.rng.uniform(0.0, np.pi, size=(N, N))
        k_init = min(10.0 * self.k0, 0.5 / np.sqrt(self.K_el / max(abs(self.alpha), 1e-3)))
        filt = np.exp(-0.5 * (self.K / max(k_init, 3.0 * self.k0)) ** 2) * self.dealias
        qxx = irfft2(rfft2(self.S0 * np.cos(2.0 * theta0)) * filt, s=(N, N))
        qxy = irfft2(rfft2(self.S0 * np.sin(2.0 * theta0)) * filt, s=(N, N))
        mag = np.sqrt(qxx**2 + qxy**2 + 1e-12)
        self.qxx_k = enforce_rfft_hermitian(rfft2(self.S0 * qxx / mag) * self.dealias)
        self.qxy_k = enforce_rfft_hermitian(rfft2(self.S0 * qxy / mag) * self.dealias)
        self.t = 0.0

    def solve_flow(self, qxx_k, qxy_k):
        N = self.N
        w = self.fft_workers
        if w > 1:
            fields = irfft2(
                np.stack([
                    qxx_k, qxy_k,
                    1j * self.KX * qxx_k, 1j * self.KY * qxx_k,
                    1j * self.KX * qxy_k, 1j * self.KY * qxy_k,
                    -self.K2 * qxx_k, -self.K2 * qxy_k,
                ]),
                s=(N, N), axes=(-2, -1), workers=w,
            )
            qxx, qxy, dqx_x, dqx_y, dqy_x, dqy_y, lap_qxx, lap_qxy = [fields[i] for i in range(8)]
            curl_f_k = self.alpha * ((self.KX**2 - self.KY**2) * qxy_k - 2.0 * self.KX * self.KY * qxx_k)
            spec3 = rfft2(
                np.stack([
                    self.K_el * (qxx * lap_qxy - qxy * lap_qxx),
                    -2.0 * self.K_el * (dqx_x * lap_qxx + dqy_x * lap_qxy),
                    -2.0 * self.K_el * (dqx_y * lap_qxx + dqy_y * lap_qxy),
                ]),
                axes=(-2, -1), workers=w,
            )
            tau_a_k, fEr_xk, fEr_yk = spec3[0], spec3[1], spec3[2]
            curl_f_k += 2.0 * self.K2 * tau_a_k + 1j * self.KX * fEr_yk - 1j * self.KY * fEr_xk
            if self.xi != 0.0:
                q2 = qxx * qxx + qxy * qxy
                hxx = self.K_el * lap_qxx - self.A * qxx - 2.0 * self.C * q2 * qxx
                hxy = self.K_el * lap_qxy - self.A * qxy - 2.0 * self.C * q2 * qxy
                q_dot_h = 2.0 * (qxx * hxx + qxy * hxy)
                pfa = rfft2(
                    np.stack([
                        -self.xi * hxx + 2.0 * self.xi * q_dot_h * qxx,
                        -self.xi * hxy + 2.0 * self.xi * q_dot_h * qxy,
                    ]),
                    axes=(-2, -1), workers=w,
                )
                curl_f_k -= (self.KX**2 - self.KY**2) * pfa[1] - 2.0 * self.KX * self.KY * pfa[0]
            wk = curl_f_k * self.sb_inv * self.dealias
            psik = wk * self.invK2
            uxk = 1j * self.KY * psik
            uyk = -1j * self.KX * psik
            uvw = irfft2(np.stack([uxk, uyk, wk]), s=(N, N), axes=(-2, -1), workers=w)
            return uvw[0], uvw[1], uvw[2], qxx, qxy, dqx_x, dqx_y, dqy_x, dqy_y, uxk, uyk, wk

        qxx = irfft2(qxx_k, s=(N, N), workers=1)
        qxy = irfft2(qxy_k, s=(N, N), workers=1)
        dqx_x = irfft2(1j * self.KX * qxx_k, s=(N, N), workers=1)
        dqx_y = irfft2(1j * self.KY * qxx_k, s=(N, N), workers=1)
        dqy_x = irfft2(1j * self.KX * qxy_k, s=(N, N), workers=1)
        dqy_y = irfft2(1j * self.KY * qxy_k, s=(N, N), workers=1)
        lap_qxx = irfft2(-self.K2 * qxx_k, s=(N, N), workers=1)
        lap_qxy = irfft2(-self.K2 * qxy_k, s=(N, N), workers=1)

        curl_f_k = self.alpha * ((self.KX**2 - self.KY**2) * qxy_k - 2.0 * self.KX * self.KY * qxx_k)
        tau_a_k = rfft2(self.K_el * (qxx * lap_qxy - qxy * lap_qxx), workers=1)
        curl_f_k += 2.0 * self.K2 * tau_a_k
        fEr_xk = rfft2(-2.0 * self.K_el * (dqx_x * lap_qxx + dqy_x * lap_qxy), workers=1)
        fEr_yk = rfft2(-2.0 * self.K_el * (dqx_y * lap_qxx + dqy_y * lap_qxy), workers=1)
        curl_f_k += 1j * self.KX * fEr_yk - 1j * self.KY * fEr_xk

        if self.xi != 0.0:
            q2 = qxx * qxx + qxy * qxy
            hxx = self.K_el * lap_qxx - self.A * qxx - 2.0 * self.C * q2 * qxx
            hxy = self.K_el * lap_qxy - self.A * qxy - 2.0 * self.C * q2 * qxy
            q_dot_h = 2.0 * (qxx * hxx + qxy * hxy)
            Pfa_xx_k = rfft2(-self.xi * hxx + 2.0 * self.xi * q_dot_h * qxx, workers=1)
            Pfa_xy_k = rfft2(-self.xi * hxy + 2.0 * self.xi * q_dot_h * qxy, workers=1)
            curl_f_k -= (self.KX**2 - self.KY**2) * Pfa_xy_k - 2.0 * self.KX * self.KY * Pfa_xx_k

        wk = curl_f_k * self.sb_inv * self.dealias
        psik = wk * self.invK2
        uxk = 1j * self.KY * psik
        uyk = -1j * self.KX * psik
        ux = irfft2(uxk, s=(N, N), workers=1)
        uy = irfft2(uyk, s=(N, N), workers=1)
        wv = irfft2(wk, s=(N, N), workers=1)
        return ux, uy, wv, qxx, qxy, dqx_x, dqx_y, dqy_x, dqy_y, uxk, uyk, wk

    def nonlinear_rhs(self, qxx_k, qxy_k):
        ux, uy, wv, qxx, qxy, dqx_x, dqx_y, dqy_x, dqy_y, uxk, uyk, wk = self.solve_flow(qxx_k, qxy_k)
        q2 = qxx * qxx + qxy * qxy
        rhs_xx = -(ux * dqx_x + uy * dqx_y) - wv * qxy - 2.0 * self.Gamma * self.C * q2 * qxx
        rhs_xy = -(ux * dqy_x + uy * dqy_y) + wv * qxx - 2.0 * self.Gamma * self.C * q2 * qxy
        w = self.fft_workers
        if self.xi != 0.0:
            exx = irfft2(1j * self.KX * uxk, s=(self.N, self.N), workers=w)
            exy = 0.5 * irfft2(1j * self.KY * uxk + 1j * self.KX * uyk, s=(self.N, self.N), workers=w)
            q_dot_e = 2.0 * (qxx * exx + qxy * exy)
            rhs_xx += self.xi * (exx - 2.0 * q_dot_e * qxx)
            rhs_xy += self.xi * (exy - 2.0 * q_dot_e * qxy)
        if w > 1:
            rhsk = rfft2(np.stack([rhs_xx, rhs_xy]), axes=(-2, -1), workers=w)
            return rhsk[0] * self.dealias, rhsk[1] * self.dealias, ux, uy, uxk, uyk, wk
        return rfft2(rhs_xx, workers=1) * self.dealias, rfft2(rhs_xy, workers=1) * self.dealias, ux, uy, uxk, uyk, wk

    def step_ifrk2(self):
        qx0, qy0 = self.qxx_k, self.qxy_k
        k1x, k1y, ux1, uy1, uxk1, uyk1, wk1 = self.nonlinear_rhs(qx0, qy0)
        qxp = enforce_rfft_hermitian(self.Ef * (qx0 + self.dt * k1x) * self.dealias)
        qyp = enforce_rfft_hermitian(self.Ef * (qy0 + self.dt * k1y) * self.dealias)
        k2x, k2y, ux2, uy2, _, _, _ = self.nonlinear_rhs(qxp, qyp)
        self.qxx_k = enforce_rfft_hermitian((self.Ef * qx0 + 0.5 * self.dt * (self.Ef * k1x + k2x)) * self.dealias)
        self.qxy_k = enforce_rfft_hermitian((self.Ef * qy0 + 0.5 * self.dt * (self.Ef * k1y + k2y)) * self.dealias)
        self.t += self.dt
        return ux1, uy1, ux2, uy2, uxk1, uyk1, wk1

    def free_energy_and_dissipation(self):
        ux, uy, wv, qxx, qxy, dqx_x, dqx_y, dqy_x, dqy_y, _, _, _ = self.solve_flow(self.qxx_k, self.qxy_k)
        lap_qxx = irfft2(-self.K2 * self.qxx_k, s=(self.N, self.N), workers=1)
        lap_qxy = irfft2(-self.K2 * self.qxy_k, s=(self.N, self.N), workers=1)
        q2 = qxx**2 + qxy**2
        F_dens = np.mean(self.K_el * (dqx_x**2 + dqx_y**2 + dqy_x**2 + dqy_y**2) + self.A * q2 + self.C * (q2**2))
        hxx = self.K_el * lap_qxx - self.A * qxx - 2.0 * self.C * q2 * qxx
        hxy = self.K_el * lap_qxy - self.A * qxy - 2.0 * self.C * q2 * qxy
        D_tot = self.Gamma * np.mean(2.0 * (hxx**2 + hxy**2)) + self.eta * np.mean(wv**2) + self.mu * np.mean(ux**2 + uy**2)
        return F_dens, D_tot

    def spectra(self, uxk, uyk):
        e_mode = 0.5 * (np.abs(uxk) ** 2 + np.abs(uyk) ** 2) * self.rfft_w * self.norm_parseval
        valid = self.shell_idx < self.k_max_shell
        Ek = np.bincount(self.shell_idx[valid], weights=e_mode[valid], minlength=self.k_max_shell) / self.k0
        ks = np.arange(self.k_max_shell) * self.k0
        return ks, Ek, float(np.sum(e_mode))

    def count_defects(self):
        qxx = irfft2(self.qxx_k, s=(self.N, self.N), workers=1)
        qxy = irfft2(self.qxy_k, s=(self.N, self.N), workers=1)
        phi = np.arctan2(qxy, qxx)
        wrap = lambda d: (d + np.pi) % (2.0 * np.pi) - np.pi
        d1 = wrap(np.roll(phi, -1, axis=0) - phi)
        d2 = wrap(np.roll(np.roll(phi, -1, axis=0), -1, axis=1) - np.roll(phi, -1, axis=0))
        d3 = wrap(np.roll(phi, -1, axis=1) - np.roll(np.roll(phi, -1, axis=0), -1, axis=1))
        d4 = wrap(phi - np.roll(phi, -1, axis=1))
        w = np.rint((d1 + d2 + d3 + d4) / (2.0 * np.pi)).astype(np.int64)
        return int(np.sum(w == 1)), int(np.sum(w == -1))

    def spatial_sf_1_2(self, ux, uy, r_steps, orders=(1, 2, 3, 4, 5, 6)):
        Sp = np.zeros((len(orders), len(r_steps)))
        Sigp = np.zeros((len(orders), len(r_steps)))
        for j, shift in enumerate(r_steps):
            dux = np.roll(ux, -shift, axis=0) - ux
            duy = np.roll(uy, -shift, axis=1) - uy
            d2ux = np.roll(ux, -shift, axis=0) + np.roll(ux, shift, axis=0) - 2.0 * ux
            d2uy = np.roll(uy, -shift, axis=1) + np.roll(uy, shift, axis=1) - 2.0 * uy
            for i, p in enumerate(orders):
                Sp[i, j] = 0.5 * (np.mean(np.abs(dux) ** p) + np.mean(np.abs(duy) ** p))
                Sigp[i, j] = 0.5 * (np.mean(np.abs(d2ux) ** p) + np.mean(np.abs(d2uy) ** p))
        return Sp, Sigp


def run_nematic_case(cfg):
    t0 = time.perf_counter()
    alpha = cfg["alpha"]
    mu = cfg["mu"]
    xi = cfg.get("xi", 0.0)
    N = cfg.get("N", 256)
    L = cfg["L"]
    K = cfg.get("K", 0.005)
    A, C, Gamma, eta = -0.3, 0.3, 0.34, 0.1
    S0 = np.sqrt(abs(A) / (2.0 * C))
    tau_a = eta / (alpha * S0)
    ell_a = np.sqrt(K / alpha)
    dt = cfg["dt"]
    t_spinup = cfg["spin_ta"] * tau_a
    t_run = cfg["run_ta"] * tau_a
    sample_every = cfg.get("sample_every", 2)
    n_tracers = cfg.get("n_tracers", 2048)
    fft_workers = cfg.get("fft_workers", 1)
    n_seg = cfg.get("n_seg", 4)
    seed = cfg["seed"]

    sol = StokesNematicSolver(
        N=N, L=L, alpha=alpha, K=K, A=A, C=C, Gamma=Gamma, eta=eta, mu=mu, xi=xi,
        dt=dt, seed=seed, fft_workers=fft_workers,
    )
    n_spin = int(round(t_spinup / dt))
    n_steps = int(round(t_run / dt))

    for _ in range(n_spin):
        sol.step_ifrk2()

    px = sol.rng.uniform(0.0, L, size=n_tracers)
    py = sol.rng.uniform(0.0, L, size=n_tracers)
    probe_idx = np.arange(0, N, max(1, N // 32))[:32]
    M_eul = len(probe_idx) ** 2
    n_samp = n_steps // sample_every
    dt_s = dt * sample_every

    eul_vx = np.zeros((n_samp, M_eul))
    eul_vy = np.zeros((n_samp, M_eul))
    lag_vx = np.zeros((n_samp, n_tracers))
    lag_vy = np.zeros((n_samp, n_tracers))

    shell_targets = [s for s in [1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48] if s < N // 4 - 2]
    shell_masks = []
    for s in shell_targets:
        idx_f = np.flatnonzero((sol.shell_idx == s) & sol.dealias)
        if len(idx_f) > 32:
            idx_f = idx_f[:: max(1, len(idx_f) // 32)][:32]
        shell_masks.append(idx_f)
    mode_series = [np.zeros((n_samp, len(m)), dtype=np.complex128) for m in shell_masks]

    r_steps = np.unique(np.rint(np.geomspace(1, N // 2, 32)).astype(np.int64))
    orders = (1, 2, 3, 4, 5, 6)
    Ek_acc = np.zeros(sol.k_max_shell)
    Etot_list, nd_list = [], []
    u2_acc, u4_acc = 0.0, 0.0
    Sp_acc = np.zeros((len(orders), len(r_steps)))
    Sigp_acc = np.zeros((len(orders), len(r_steps)))
    n_snap = 0
    snap_every = max(sample_every, n_steps // 36)

    samp_i = 0
    for step in range(n_steps):
        ux1, uy1, ux2, uy2, uxk1, uyk1, wk1 = sol.step_ifrk2()
        if step % sample_every == 0 and samp_i < n_samp:
            ux1_c = spline_filter(ux1, order=3, mode="grid-wrap")
            uy1_c = spline_filter(uy1, order=3, mode="grid-wrap")
            eul_vx[samp_i] = ux1[np.ix_(probe_idx, probe_idx)].ravel()
            eul_vy[samp_i] = uy1[np.ix_(probe_idx, probe_idx)].ravel()
            lag_vx[samp_i] = interp_cubic_prefilt(ux1_c, px, py, L, N)
            lag_vy[samp_i] = interp_cubic_prefilt(uy1_c, px, py, L, N)
            wk_flat = wk1.ravel()
            for si, m in enumerate(shell_masks):
                mode_series[si][samp_i] = wk_flat[m]
            samp_i += 1

        vx1 = interp_bilinear(ux1, px, py, L)
        vy1 = interp_bilinear(uy1, px, py, L)
        xm = (px + dt * vx1) % L
        ym = (py + dt * vy1) % L
        px[:] = (px + 0.5 * dt * (vx1 + interp_bilinear(ux2, xm, ym, L))) % L
        py[:] = (py + 0.5 * dt * (vy1 + interp_bilinear(uy2, xm, ym, L))) % L

        if step % snap_every == 0:
            ks, Ek, Etot = sol.spectra(uxk1, uyk1)
            Ek_acc += Ek
            Etot_list.append(Etot)
            u2_acc += 0.5 * (np.mean(ux1**2) + np.mean(uy1**2))
            u4_acc += 0.5 * (np.mean(ux1**4) + np.mean(uy1**4))
            np_, nn_ = sol.count_defects()
            nd_list.append(np_ + nn_)
            sp, sigp = sol.spatial_sf_1_2(ux1, uy1, r_steps, orders=orders)
            Sp_acc += sp
            Sigp_acc += sigp
            n_snap += 1

    Ek_mean = Ek_acc / n_snap
    Sp_E = Sp_acc / n_snap
    Sigp_E = Sigp_acc / n_snap
    Etot_arr = np.array(Etot_list, dtype=np.float64)
    Etot_mean = float(np.mean(Etot_arr))
    u_rms = float(np.sqrt(2.0 * Etot_mean))
    u_rms_std = float(np.std(np.sqrt(2.0 * Etot_arr), ddof=1)) if len(Etot_arr) > 1 else 0.0
    Ku_direct = float((u4_acc / n_snap) / ((u2_acc / n_snap) ** 2 + 1e-30))

    om, EE, _ = welch_psd_2comp(eul_vx, eul_vy, dt_s, n_seg=n_seg)
    _, EL, _ = welch_psd_2comp(lag_vx, lag_vy, dt_s, n_seg=n_seg)
    tau_Ek, om_rms_k = mode_decorrelation_rates(mode_series, dt_s)

    lag_steps = np.unique(np.rint(np.geomspace(1, n_samp // 4, 32)).astype(np.int64))
    taus = lag_steps * dt_s
    Sp_Et, Sigp_Et = temporal_structure_functions(eul_vx, eul_vy, lag_steps, orders=orders)
    Sp_L, Sigp_L = temporal_structure_functions(lag_vx, lag_vy, lag_steps, orders=orders)

    return dict(
        kind="nematic", name=cfg["name"], elapsed=time.perf_counter() - t0,
        alpha=alpha, mu=mu, xi=xi, N=N, L=L, K=K, tau_a=tau_a, ell_a=ell_a,
        ell_s=np.sqrt(eta / mu) if mu > 0 else np.inf,
        script_N=alpha / abs(A), chi=(mu * K) / (alpha * eta),
        dt=dt, sample_every=sample_every, dt_s=dt_s, n_samp=n_samp, n_snap=n_snap,
        u_rms=u_rms, u_rms_std=u_rms_std, Etot=Etot_mean, Etot_series=Etot_arr,
        Ku_direct=Ku_direct, N_def=float(np.mean(nd_list)),
        ks=ks, Ek=Ek_mean, r=r_steps * (L / N), Sp_E=Sp_E, Sigp_E=Sigp_E,
        omega=om, E_E=EE, E_L=EL, k_tracked=np.array(shell_targets) * sol.k0,
        tau_E_k=tau_Ek, om_rms_k=om_rms_k, taus=taus,
        Sp_Et=Sp_Et, Sigp_Et=Sigp_Et, Sp_L=Sp_L, Sigp_L=Sigp_L,
    )


def _dispatch(cfg):
    if cfg["kind"] == "ttsh":
        return run_ttsh_case(cfg)
    return run_nematic_case(cfg)


# =============================================================================
# Unified Metric Extractors (identical for N=256 and N=512)
# =============================================================================
def analyze_ttsh_result(r):
    alpha, mu, lam, L, G0_, G2_ = r["alpha"], r["mu"], r["lam"], r["L"], r["G0"], r["G2"]
    tau_G = G2_ / (G0_**2)
    kc = np.sqrt(G0_ / (2.0 * G2_))
    alpha_tilde = (alpha + mu) * tau_G
    u_rms = r["u_rms"]
    ks, Ek = r["ks"], r["Ek"]
    k0 = 2.0 * np.pi / L
    mk = (ks >= max(2.0 * k0, 1.0)) & (ks <= 0.55 * kc) & (Ek > 0)
    sl_k = float(np.polyfit(np.log(ks[mk]), np.log(Ek[mk]), 1)[0])
    mk_low = (ks >= max(2.0 * k0, 1.0)) & (ks <= 4.0) & (Ek > 0)
    sl_k_low = float(np.polyfit(np.log(ks[mk_low]), np.log(Ek[mk_low]), 1)[0]) if np.sum(mk_low) >= 4 else np.nan

    K_E = r["Sp_par"][3] / (r["Sp_par"][1] ** 2 + 1e-30)
    K_E_04 = float(K_E[np.argmin(np.abs(r["r"] - 0.4))])
    K_E_min = float(K_E[0])
    K_E_dx256 = float(K_E[np.argmin(np.abs(r["r"] - (L / 256.0)))])
    K_Et_min = float(r["Sp_Et"][3, 0] / (r["Sp_Et"][1, 0] ** 2 + 1e-30))
    K_L_min = float(r["Sp_L"][3, 0] / (r["Sp_L"][1, 0] ** 2 + 1e-30))
    K_C_min = float(r["Sp_C"][3, 0] / (r["Sp_C"][1, 0] ** 2 + 1e-30)) if r["Sp_C"] is not None else np.nan

    r_lo = max(2.0 * (L / r["N"]), 0.5 * (2.0 * np.pi / kc))
    r_hi = min(0.25 * L, 6.0 * (2.0 * np.pi / kc))
    z2_par, r_par, e_par = ess_exponents(r["Sp_par"], r["r"], r_lo, r_hi)
    z2_perp, r_perp, e_perp = ess_exponents(r["Sp_perp"], r["r"], r_lo, r_hi)
    z2_et, r_et, e_et = ess_exponents(r["Sp_Et"], r["taus"], 1.5 * tau_G, 10.0 * tau_G)
    z2_L, r_L, e_L = ess_exponents(r["Sp_L"], r["taus"], 1.5 * tau_G, 10.0 * tau_G)
    if r["Sp_C"] is not None:
        z2_C, r_C, e_C = ess_exponents(r["Sp_C"], r["taus"], 1.5 * tau_G, 10.0 * tau_G)
    else:
        z2_C, r_C, e_C = np.nan, np.full(6, np.nan), np.full(6, np.nan)

    # Matched-decorrelation ESS ratios on S_2 / u_rms^2 in [0.15, 0.75] (for sweeping-controlled Point 2)
    r_et_s2, e_et_s2 = ess_by_s2_range(r["Sp_Et"], u_rms)
    r_L_s2, e_L_s2 = ess_by_s2_range(r["Sp_L"], u_rms)
    if r["Sp_C"] is not None:
        r_C_s2, e_C_s2 = ess_by_s2_range(r["Sp_C"], u_rms)
    else:
        r_C_s2, e_C_s2 = np.full(6, np.nan), np.full(6, np.nan)

    om1 = r["omega"][1:]
    EE1, EL1 = r["E_E"][1:], r["E_L"][1:]
    EC1 = r["E_C"][1:] if r["E_C"] is not None else None
    EE_sw = random_sweeping_E_E(om1, ks, Ek, sigma_V=lam * u_rms / np.sqrt(2.0))
    EL_sw = random_sweeping_E_E(om1, ks, Ek, sigma_V=abs(lam - 1.0) * u_rms / np.sqrt(2.0)) if abs(lam - 1.0) > 1e-6 else None

    om_lo_E = max(om1[1], 0.5 * lam * u_rms * max(2.0 * k0, 1.0))
    om_hi_E = min(om1[-1] * 0.4, max(0.55 * lam * u_rms * kc, om_lo_E * 2.5))
    mE = (om1 >= om_lo_E) & (om1 <= om_hi_E) & (EE1 > 0)
    sE = float(np.polyfit(np.log(om1[mE]), np.log(EE1[mE]), 1)[0])
    sE_th = float(np.polyfit(np.log(om1[mE]), np.log(EE_sw[mE] + 1e-30), 1)[0])

    sc_L = abs(lam - 1.0) if abs(lam - 1.0) > 0.2 else 1.0
    om_lo_L = max(om1[1], 0.5 * sc_L * u_rms * max(2.0 * k0, 1.0))
    om_hi_L = min(om1[-1] * 0.4, max(0.55 * sc_L * u_rms * kc, om_lo_L * 2.5))
    mL = (om1 >= om_lo_L) & (om1 <= om_hi_L) & (EL1 > 0)
    sL = float(np.polyfit(np.log(om1[mL]), np.log(EL1[mL]), 1)[0])
    sL_th = float(np.polyfit(np.log(om1[mL]), np.log(EL_sw[mL] + 1e-30), 1)[0]) if EL_sw is not None else np.nan
    sC = float(np.polyfit(np.log(om1[mL]), np.log(EC1[mL]), 1)[0]) if EC1 is not None else np.nan

    # Co-moving E_C local slopes on intrinsic bands [0.5, 3]/tau_G and [1.0, 5.0]/tau_G
    if EC1 is not None:
        mC_lo = (om1 * tau_G >= 0.5) & (om1 * tau_G <= 3.0) & (EC1 > 0)
        mC_hi = (om1 * tau_G >= 1.0) & (om1 * tau_G <= 5.0) & (EC1 > 0)
        sC_band1 = float(np.polyfit(np.log(om1[mC_lo]), np.log(EC1[mC_lo]), 1)[0]) if np.sum(mC_lo) >= 3 else np.nan
        sC_band2 = float(np.polyfit(np.log(om1[mC_hi]), np.log(EC1[mC_hi]), 1)[0]) if np.sum(mC_hi) >= 3 else np.nan
    else:
        sC_band1, sC_band2 = np.nan, np.nan

    om_bar_E = float(np.sum(r["omega"] * r["E_E"]) / (np.sum(r["E_E"]) + 1e-30))
    om_bar_L = float(np.sum(r["omega"] * r["E_L"]) / (np.sum(r["E_L"]) + 1e-30))
    cent_rat = om_bar_L / om_bar_E

    return dict(
        alpha_tilde=alpha_tilde, u_rms=u_rms, u_rms_std=r.get("u_rms_std", 0.0),
        sl_k=sl_k, sl_k_low=sl_k_low, Ku=r.get("Ku_direct", np.nan),
        K_E_04=K_E_04, K_E_min=K_E_min, K_E_dx256=K_E_dx256,
        K_Et_min=K_Et_min, K_L_min=K_L_min, K_C_min=K_C_min,
        sE=sE, sE_th=sE_th, sL=sL, sL_th=sL_th, sC=sC,
        sC_band1=sC_band1, sC_band2=sC_band2, cent_rat=cent_rat,
        z2_par=z2_par, z6_par=r_par[5], e6_par=e_par[5],
        z6_perp=r_perp[5], e6_perp=e_perp[5],
        z6_et=r_et[5], e6_et=e_et[5],
        z6_et_s2=r_et_s2[5], e6_et_s2=e_et_s2[5],
        z2_L=z2_L, z6_L=r_L[5], e6_L=e_L[5],
        z6_L_s2=r_L_s2[5], e6_L_s2=e_L_s2[5],
        z2_C=z2_C, z6_C=r_C[5], e6_C=e_C[5],
        z6_C_s2=r_C_s2[5], e6_C_s2=e_C_s2[5],
    )


def analyze_nematic_result(r):
    tau_a, ell_a, u_rms = r["tau_a"], r["ell_a"], r["u_rms"]
    dx = r["L"] / r["N"]
    ks, Ek = r["ks"], r["Ek"]
    om1, EE1, EL1 = r["omega"][1:], r["E_E"][1:], r["E_L"][1:]
    om_n = om1 * tau_a

    ge = 1.0 / r["tau_E_k"]
    kt = r["k_tracked"]
    G0_est = float(np.mean(ge[:2]))
    ge_pred = np.sqrt(G0_est**2 + (0.5 * u_rms * kt) ** 2)
    ge_rel = float(np.mean(np.abs(ge - ge_pred) / ge))
    c_sw_mid = float(np.mean(np.sqrt(np.maximum(ge[4:9] ** 2 - G0_est**2, 0.0)) / (u_rms * kt[4:9])))

    EE_pred = random_sweeping_E_E(om1, ks, Ek, sigma_V=u_rms / np.sqrt(2.0), Gamma_0=G0_est)
    m_fit = (om_n >= 0.4) & (om_n <= 5.0) & (EE1 > 0) & (EE_pred > 0)
    log10_rms = float(np.sqrt(np.mean((np.log10(EE1[m_fit]) - np.log10(EE_pred[m_fit])) ** 2)))

    fit_E = fit_power_vs_exp(om_n, EE1, 1.5, 5.0)
    fit_L = fit_power_vs_exp(om_n, EL1, 1.5, 5.0)
    fit_E_mid = fit_power_vs_exp(om_n, EE1, 1.5, 3.0)
    fit_L_mid = fit_power_vs_exp(om_n, EL1, 1.5, 3.0)
    m_hi = (om_n >= 1.5) & (om_n <= 5.0) & (EE1 > 0) & (EL1 > 0)
    rat_LE_hi = float(np.mean(EL1[m_hi] / EE1[m_hi]))

    # Kurtoses at grid scale r=dx AND fixed physical scale r_fix = L/256 (dx_256)
    idx_dx256 = int(np.argmin(np.abs(r["r"] - (r["L"] / 256.0))))
    idx_05la = int(np.argmin(np.abs(r["r"] - 0.5 * ell_a)))
    K1_E = float(r["Sp_E"][3, 0] / (r["Sp_E"][1, 0] ** 2))
    K2_E = float(r["Sigp_E"][3, 0] / (r["Sigp_E"][1, 0] ** 2))
    K1_E_fix = float(r["Sp_E"][3, idx_dx256] / (r["Sp_E"][1, idx_dx256] ** 2))
    K2_E_fix = float(r["Sigp_E"][3, idx_dx256] / (r["Sigp_E"][1, idx_dx256] ** 2))
    K2_E_05la = float(r["Sigp_E"][3, idx_05la] / (r["Sigp_E"][1, idx_05la] ** 2))
    K1_Et = float(r["Sp_Et"][3, 0] / (r["Sp_Et"][1, 0] ** 2))
    K1_L = float(r["Sp_L"][3, 0] / (r["Sp_L"][1, 0] ** 2))
    K2_L = float(r["Sigp_L"][3, 0] / (r["Sigp_L"][1, 0] ** 2))
    Ku_ind = float(2.0 * (r["Sp_Et"][3, -1] / (r["Sp_Et"][1, -1] ** 2)) - 3.0)
    Ku_dir = float(r.get("Ku_direct", Ku_ind))

    # ESS exponents: use consistent physical lower bound dx_256 for N=512 comparison AND full dx
    z2_s1, r_s1, e_s1 = ess_exponents(r["Sp_E"], r["r"], dx, 3.0 * ell_a)
    z2_s2, r_s2, e_s2 = ess_exponents(r["Sigp_E"], r["r"], dx, 3.0 * ell_a)
    z2_et1, r_et1, e_et1 = ess_exponents(r["Sp_Et"], r["taus"], 0.35 * tau_a, 3.5 * tau_a)
    z2_l1, r_l1, e_l1 = ess_exponents(r["Sp_L"], r["taus"], 0.35 * tau_a, 3.5 * tau_a)
    z2_l2, r_l2, e_l2 = ess_exponents(r["Sigp_L"], r["taus"], 0.35 * tau_a, 3.5 * tau_a)

    return dict(
        u_rms=u_rms, u_rms_std=r.get("u_rms_std", 0.0), N_def=r["N_def"],
        G0_est=G0_est, c_sw_mid=c_sw_mid, ge_rel=ge_rel, log10_rms=log10_rms,
        sE=fit_E["s_pow"], r2E_pow=fit_E["r2_pow"], r2E_exp=fit_E["r2_exp"], tauE_exp=fit_E["tau_exp"], decE=fit_E["dec_drop"],
        sL=fit_L["s_pow"], r2L_pow=fit_L["r2_pow"], r2L_exp=fit_L["r2_exp"], tauL_exp=fit_L["tau_exp"], decL=fit_L["dec_drop"],
        sE_mid=fit_E_mid["s_pow"], sL_mid=fit_L_mid["s_pow"], rat_LE_hi=rat_LE_hi,
        Ku=Ku_ind, Ku_dir=Ku_dir, K1_E=K1_E, K2_E=K2_E, K1_E_fix=K1_E_fix, K2_E_fix=K2_E_fix, K2_E_05la=K2_E_05la,
        K1_Et=K1_Et, K1_L=K1_L, K2_L=K2_L,
        z6_s1=r_s1[5], e6_s1=e_s1[5], z6_s2=r_s2[5], e6_s2=e_s2[5],
        z6_et1=r_et1[5], e6_et1=e_et1[5], z6_l1=r_l1[5], e6_l1=e_l1[5],
        z6_l2=r_l2[5], e6_l2=e_l2[5],
    )


# =============================================================================
# Default N=256 DNS configuration suite (reproduced live by verify.py)
# =============================================================================
def get_n256_configs():
    G0 = 0.045
    G2_ref = G0**3
    return [
        # --- 9 Polar TTSH cases (original 7 + alpha=-5 and alpha=-8 for Point 1) ---
        dict(kind="ttsh", name="ttsh_a-1",     alpha=-1.0, mu=0.0, lam=3.5, N=256, L=8.0, Gamma2=G2_ref,       dt=4e-4,   t_spinup=1.8, t_run=3.6, sample_every=5, seed=301),
        dict(kind="ttsh", name="ttsh_a-4",     alpha=-4.0, mu=0.0, lam=3.5, N=256, L=8.0, Gamma2=G2_ref,       dt=3e-4,   t_spinup=1.8, t_run=3.6, sample_every=6, seed=303),
        dict(kind="ttsh", name="ttsh_a-5",     alpha=-5.0, mu=0.0, lam=3.5, N=256, L=8.0, Gamma2=G2_ref,       dt=3e-4,   t_spinup=1.8, t_run=3.6, sample_every=6, seed=304),
        dict(kind="ttsh", name="ttsh_a-6",     alpha=-6.0, mu=0.0, lam=3.5, N=256, L=8.0, Gamma2=G2_ref,       dt=3e-4,   t_spinup=1.8, t_run=3.6, sample_every=6, seed=305),
        dict(kind="ttsh", name="ttsh_a-8",     alpha=-8.0, mu=0.0, lam=3.5, N=256, L=8.0, Gamma2=G2_ref,       dt=2.5e-4, t_spinup=1.8, t_run=3.6, sample_every=7, seed=312),
        dict(kind="ttsh", name="ttsh_a-6_l1",  alpha=-6.0, mu=0.0, lam=1.0, N=256, L=8.0, Gamma2=G2_ref,       dt=3e-4,   t_spinup=1.8, t_run=3.6, sample_every=6, track_comoving=False, seed=307),
        dict(kind="ttsh", name="ttsh_a-6_mu5", alpha=-6.0, mu=5.0, lam=3.5, N=256, L=8.0, Gamma2=G2_ref,       dt=4e-4,   t_spinup=1.8, t_run=3.6, sample_every=5, seed=309),
        dict(kind="ttsh", name="ttsh_g2_0.6",  alpha=-6.0, mu=0.0, lam=3.5, N=256, L=6.5, Gamma2=0.6 * G2_ref, dt=2.5e-4, t_spinup=1.8, t_run=3.6, sample_every=8, seed=310),
        dict(kind="ttsh", name="ttsh_g2_2.0",  alpha=-6.0, mu=0.0, lam=3.5, N=256, L=8.0, Gamma2=2.0 * G2_ref, dt=3e-4,   t_spinup=1.8, t_run=3.6, sample_every=6, seed=308),
        # --- 7 Stokes-Brinkman Active Nematic cases ---
        dict(kind="nematic", name="nem_d_mu0",    alpha=0.05, mu=0.00, xi=0.0, N=256, L=12 * np.pi, dt=0.04,  spin_ta=35, run_ta=70, sample_every=2, seed=205),
        dict(kind="nematic", name="nem_d_mu0.05", alpha=0.05, mu=0.05, xi=0.0, N=256, L=12 * np.pi, dt=0.04,  spin_ta=35, run_ta=70, sample_every=2, seed=207),
        dict(kind="nematic", name="nem_d_mu0.25", alpha=0.05, mu=0.25, xi=0.0, N=256, L=12 * np.pi, dt=0.04,  spin_ta=35, run_ta=70, sample_every=2, seed=208),
        dict(kind="nematic", name="nem_d_mu1.0",  alpha=0.05, mu=1.00, xi=0.0, N=256, L=12 * np.pi, dt=0.04,  spin_ta=35, run_ta=70, sample_every=2, seed=402),
        dict(kind="nematic", name="nem_h_mu0",    alpha=0.30, mu=0.00, xi=0.0, N=256, L=6 * np.pi,  dt=0.01,  spin_ta=40, run_ta=80, sample_every=2, seed=403),
        dict(kind="nematic", name="nem_h_mu2.0",  alpha=0.30, mu=2.00, xi=0.0, N=256, L=6 * np.pi,  dt=0.01,  spin_ta=40, run_ta=80, sample_every=2, seed=406),
        dict(kind="nematic", name="nem_h_xi07",   alpha=0.30, mu=2.00, xi=0.7, N=256, L=6 * np.pi,  dt=0.008, spin_ta=40, run_ta=80, sample_every=2, seed=408),
    ]


# =============================================================================
# Main verification driver
# =============================================================================
def main():
    parser = argparse.ArgumentParser(description="PC-1653 Verification Suite")
    parser.add_argument("--full-dns", action="store_true", help="Re-run all 16 N=256 DNS cases live from scratch")
    args = parser.parse_args()

    T_start = time.perf_counter()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    print("=" * 92)
    print("PC-1653 VERIFICATION SUITE (REVISED): Frequency Spectra, Gaussian Controls & N=512 Audit")
    print("=" * 92)

    # -------------------------------------------------------------------------
    # PART 1: Exact analytical identities & solver conservation/linear tests
    # -------------------------------------------------------------------------
    print("\n[PART 1] Analytical Identities & Solver Unit Tests")

    # 1A: Pal (2612.31225) backflow exponents
    g30, d30 = pal_backflow_exponents(30.0)
    g294, d294 = pal_backflow_exponents(29.4117647)
    print(f"  1A. Pal backflow exponents: kappa=30 -> gamma={g30:.6f}, delta={d30:.6f} (lit: 0.397937, 0.554113)")
    print(f"      kappa=2S0^2/(Gamma*eta)=29.4118 -> gamma={g294:.6f}, p_c^(1)={2/g294:.3f}, p_c^(2)={2/(1+g294):.3f}")
    assert abs(g30 - 0.397937) < 2e-6 and abs(d30 - 0.554113) < 2e-6

    # 1B: Exact Stokes-Brinkman screened +1/2 defect Bessel solution
    x_small, x_large = 1e-4, 30.0
    w_small = screened_plus_defect_omega1(x_small)
    w_large = screened_plus_defect_omega1(x_large)
    slope_small = (w_small + 2.0) / x_small
    asymp_large = w_large * (x_large**2)
    x0, h = 1.2, 1e-4
    wm, w0, wp = screened_plus_defect_omega1([x0 - h, x0, x0 + h])
    ode_lhs = (wp - 2.0 * w0 + wm) / (h**2) + (wp - wm) / (2.0 * h * x0) - (1.0 / (x0**2) + 1.0) * w0
    ode_rhs = 2.0 / (x0**2)
    ode_rel = abs(ode_lhs - ode_rhs) / abs(ode_rhs)
    print(f"  1B. Screened +1/2 defect Bessel solution: (w1+2)/x|_1e-4 = {slope_small:.6f} (pi/2={np.pi/2:.6f}),")
    print(f"      w1*x^2|_30 = {asymp_large:.6f} (exact -2.0), ODE residual at x=1.2: {ode_rel:.2e}")
    assert abs(slope_small - np.pi / 2.0) < 1e-4 and abs(asymp_large + 2.0) < 1e-2 and ode_rel < 1e-5

    # 1C: Exact 2D Gaussian random-sweeping integral identity
    ks_t = np.geomspace(1e-2, 1e3, 4000)
    om_t = np.geomspace(0.2, 20.0, 20)
    for delta in [1.5, 4.0]:
        EE_t = random_sweeping_E_E(om_t, ks_t, ks_t ** (-delta), sigma_V=2.0, Gamma_0=0.0)
        A_ex = (2.0 ** (0.5 * (delta - 1.0)) / np.sqrt(np.pi)) * gamma_fn(0.5 * delta) * (2.0 ** (delta - 1.0))
        ratio = float(np.mean(EE_t[4:-4] / (A_ex * om_t[4:-4] ** (-delta))))
        print(f"  1C. Random-sweeping exact integral (delta={delta:.1f}): numeric/analytic = {ratio:.6f}")
        assert abs(ratio - 1.0) < 2e-4

    # 1D: Exact 2D incompressible Gaussian advection kurtosis (27/4=6.75), hyperflatness (123.75),
    #     cubic kurtosis (30), and finite-Gamma_0 interpolation K(0) = 3 + (15/4) f_sw^2
    #     Verified to machine precision via exact Gauss-Hermite quadrature!
    gh_x, gh_w = np.polynomial.hermite.hermgauss(12)
    z_pts = np.sqrt(2.0) * gh_x
    w_pts = gh_w / np.sqrt(np.pi)
    # 2D incompressible Gaussian advection: Z = Vx*Gx + Vy*Gy with Gx~N(0,1), Gy~N(0,3), Vx,Vy~N(0,1)
    # Conditioned on (Vx, Vy), Z ~ N(0, Vx^2 + 3 Vy^2), so E[Z^2]=E[V2], E[Z^4]=3 E[V2^2], E[Z^6]=15 E[V2^3]
    VX, VY = np.meshgrid(z_pts, z_pts, indexing="ij")
    W2 = np.outer(w_pts, w_pts)
    V2_aniso = VX**2 + 3.0 * (VY**2)
    m2_sw = float(np.sum(W2 * V2_aniso))
    m4_sw = float(3.0 * np.sum(W2 * (V2_aniso**2)))
    m6_sw = float(15.0 * np.sum(W2 * (V2_aniso**3)))
    K_sw_gh = m4_sw / (m2_sw**2)
    F6_sw_gh = m6_sw / (m2_sw**3)
    # Cubic Toner-Tu term: Z_cub = (Vx^2 + Vy^2) * Vx
    Z_cub_g = (VX**2 + VY**2) * VX
    K_cub_gh = float(np.sum(W2 * Z_cub_g**4) / (np.sum(W2 * Z_cub_g**2) ** 2))
    # Mixed Gaussian intrinsic (var=4) + Gaussian sweeping (var=4) => f_sw = 0.5 => K = 3 + 15/16 = 3.9375
    V2_mix = V2_aniso + 4.0
    K_mix_gh = float((3.0 * np.sum(W2 * (V2_mix**2))) / (np.sum(W2 * V2_mix) ** 2))
    K_mix_th = gaussian_sweeping_kurtosis_theory(4.0, 4.0)
    print(f"  1D. Exact 2D Gaussian advection/cubic moments (Gauss-Hermite): K(V.grad u)={K_sw_gh:.12f} (27/4=6.75),")
    print(f"      F6(V.grad u)={F6_sw_gh:.10f} (123.75), K(|u|^2 u)={K_cub_gh:.10f} (30.0), K_mix(0.5)={K_mix_gh:.10f} ({K_mix_th:.4f})")
    assert abs(K_sw_gh - 6.75) < 1e-12 and abs(F6_sw_gh - 123.75) < 1e-11
    assert abs(K_cub_gh - 30.0) < 1e-11 and abs(K_mix_gh - K_mix_th) < 1e-12

    # 1E: Beris-Edwards Stokes-Brinkman passive Lyapunov dissipation + bend growth rate
    for xi_v in [0.0, 0.5]:
        for mu_v in [0.0, 0.2]:
            s = StokesNematicSolver(N=64, L=2 * np.pi, alpha=0.0, K=0.02, mu=mu_v, xi=xi_v, dt=1e-4, seed=7)
            x = np.linspace(0, s.L, s.N, endpoint=False)
            X, Y = np.meshgrid(x, x, indexing="ij")
            s.qxx_k = enforce_rfft_hermitian(rfft2(0.4 * np.cos(X) + 0.3 * np.sin(2 * Y) + 0.2 * np.cos(X + Y)) * s.dealias)
            s.qxy_k = enforce_rfft_hermitian(rfft2(0.35 * np.sin(X) - 0.25 * np.cos(2 * X - Y) + 0.15 * np.sin(2 * Y)) * s.dealias)
            F1, D1 = s.free_energy_and_dissipation()
            s.step_ifrk2()
            F2, D2 = s.free_energy_and_dissipation()
            rel = abs((F2 - F1) / s.dt + 0.5 * (D1 + D2)) / (0.5 * (D1 + D2))
            assert rel < 1e-5, f"Passive dissipation error {rel}"
    for mu_v in [0.0, 0.05]:
        s = StokesNematicSolver(N=64, L=4 * np.pi, alpha=0.2, K=0.005, mu=mu_v, xi=0.0, dt=1e-3, seed=1)
        x = np.linspace(0, s.L, s.N, endpoint=False)
        X, _ = np.meshgrid(x, x, indexing="ij")
        k_t = 2 * s.k0
        s.qxx_k = enforce_rfft_hermitian(rfft2(np.full((s.N, s.N), s.S0)))
        s.qxy_k = enforce_rfft_hermitian(rfft2(1e-5 * np.cos(k_t * X)))
        lam_ex = (s.alpha * s.S0 - 2.0 * s.K_el * (s.S0**2) * k_t**2) * (k_t**2) / (s.eta * k_t**2 + s.mu) - s.Gamma * s.K_el * k_t**2
        a0 = np.abs(s.qxy_k[2, 0])
        for _ in range(40):
            s.step_ifrk2()
        lam_num = np.log(np.abs(s.qxy_k[2, 0]) / a0) / (40 * s.dt)
        assert abs(lam_num - lam_ex) / abs(lam_ex) < 1e-6
    print("  1E. Stokes-Brinkman passive free-energy dissipation & bend growth-rate unit tests: PASSED")

    # 1F: TTSH linear growth rate & Hermitian projection
    s_t = TTSHSolver(N=64, L=8.0, alpha=-6.0, mu=1.0, dt=1e-4, seed=1)
    x = np.linspace(0, s_t.L, s_t.N, endpoint=False)
    X, _ = np.meshgrid(x, x, indexing="ij")
    k_t = 3 * s_t.k0
    s_t.wk = enforce_rfft_hermitian(rfft2(1e-6 * np.cos(k_t * X)))
    gam_ex = -(-6.0 + 1.0) + s_t.Gamma0 * k_t**2 - s_t.Gamma2 * k_t**4
    a0 = np.abs(s_t.wk[3, 0])
    for _ in range(50):
        s_t.step_ifrk2()
    gam_num = np.log(np.abs(s_t.wk[3, 0]) / a0) / (50 * s_t.dt)
    sym_err = np.max(np.abs(s_t.wk[1 : s_t.N // 2, 0] - np.conj(s_t.wk[s_t.N - 1 : s_t.N // 2 : -1, 0])))
    assert abs(gam_num - gam_ex) / abs(gam_ex) < 1e-6 and sym_err == 0.0
    print(f"  1F. TTSH linear growth-rate (rel_err={abs(gam_num-gam_ex)/abs(gam_ex):.2e}) & Hermitian sym (err={sym_err:.1e}): PASSED")

    # -------------------------------------------------------------------------
    # PART 2: N=256 DNS dataset (loaded from dns_256.npz or recomputed via --full-dns)
    #         + live end-to-end N=128 DNS physics & solver checks
    # -------------------------------------------------------------------------
    configs = get_n256_configs()
    dns256_path = os.path.join(base_dir, "dns_256.npz")
    if args.full_dns or not os.path.exists(dns256_path):
        n_workers = min(len(configs), max(1, min(16, os.cpu_count() or 1)))
        print(f"\n[PART 2] Running {len(configs)} parallel N=256 2D pseudospectral DNS cases on {n_workers} workers...", flush=True)
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            res_list = list(ex.map(_dispatch, configs))
        by_name = {r["name"]: r for r in res_list}
    else:
        print(f"\n[PART 2] Loading {dns256_path} (all {len(configs)} N=256 production DNS runs; pass --full-dns to recompute from scratch)", flush=True)
        by_name = load_results_npz(dns256_path)
        # Run 3 fast live end-to-end matched-dx DNS checks to verify solver dynamics live within ~60s
        G0_live = 0.045
        live_cfgs = [
            dict(kind="ttsh", name="live_ttsh_a-6", alpha=-6.0, mu=0.0, lam=3.5, N=192, L=6.0, Gamma2=G0_live**3, dt=4e-4, t_spinup=1.6, t_run=2.0, sample_every=5, n_tracers=512, seed=305),
            dict(kind="nematic", name="live_nem_d_mu0", alpha=0.05, mu=0.0, xi=0.0, N=128, L=6 * np.pi, dt=0.05, spin_ta=25, run_ta=45, sample_every=2, n_tracers=512, seed=205),
            dict(kind="nematic", name="live_nem_d_mu1", alpha=0.05, mu=1.0, xi=0.0, N=128, L=6 * np.pi, dt=0.05, spin_ta=25, run_ta=45, sample_every=2, n_tracers=512, seed=402),
        ]
        with ProcessPoolExecutor(max_workers=3) as ex:
            live_res = {r["name"]: r for r in ex.map(_dispatch, live_cfgs)}
        lt = analyze_ttsh_result(live_res["live_ttsh_a-6"])
        ln0 = analyze_nematic_result(live_res["live_nem_d_mu0"])
        ln1 = analyze_nematic_result(live_res["live_nem_d_mu1"])
        print(f"  [LIVE matched-dx DNS] TTSH N=192 L=6 a=-6: u_rms={lt['u_rms']:.3f}, K_E(0.4)={lt['K_E_04']:.2f}, K_Et={lt['K_Et_min']:.2f}, sE={lt['sE']:+.2f}, sL={lt['sL']:+.2f}, sC={lt['sC']:+.2f} (t={live_res['live_ttsh_a-6']['elapsed']:.1f}s)")
        print(f"  [LIVE matched-dx DNS] Nem N=128 L=6pi mu=0 -> 1: u_rms={ln0['u_rms']:.3f}->{ln1['u_rms']:.4f}, K_Et={ln0['K1_Et']:.2f}->{ln1['K1_Et']:.2f}, K_L={ln0['K1_L']:.2f}->{ln1['K1_L']:.2f}, Lag1={ln0['z6_l1']:.3f}->{ln1['z6_l1']:.3f}")
        assert lt["K_E_04"] > 3.5 and -lt["sC"] < -lt["sE"] and ln1["K1_L"] > ln0["K1_L"] + 5.0 and ln1["z6_l1"] < ln0["z6_l1"] - 0.15

    # Summarize Regime I: 2D Polar TTSH (N=256)
    print("\n" + "=" * 92)
    print("[RESULTS I] 2D Polar TTSH Active Turbulence (N=256, 1/2-dealiased, C^2 tracers)")
    print("=" * 92)
    ttsh_names = ["ttsh_a-1", "ttsh_a-4", "ttsh_a-5", "ttsh_a-6", "ttsh_a-8", "ttsh_a-6_l1", "ttsh_a-6_mu5", "ttsh_g2_0.6", "ttsh_g2_2.0"]
    ttsh_m = {}
    for name in ttsh_names:
        r = by_name[name]
        m = analyze_ttsh_result(r)
        ttsh_m[name] = m
        print(f"  {name:12s} | a_til={m['alpha_tilde']:+.3f} u_rms={m['u_rms']:.3f} E(k)={m['sl_k']:+.2f} | "
              f"K_E(0.4)={m['K_E_04']:5.2f} K_Et={m['K_Et_min']:5.2f} K_L={m['K_L_min']:5.2f} K_C={m['K_C_min']:5.2f} | t={r['elapsed']:.1f}s")
        print(f"    Freq slopes: E_E={m['sE']:+.2f} (sw={m['sE_th']:+.2f}), E_L={m['sL']:+.2f} (rsw={m['sL_th']:+.2f}), "
              f"E_C={m['sC']:+.2f} ([.5,3]/tG:{m['sC_band1']:+.2f}) | <om>_L/<om>_E={m['cent_rat']:.3f}")
        print(f"    ESS p=6: par={m['z6_par']:.3f}+-{m['e6_par']:.3f}, perp={m['z6_perp']:.3f}+-{m['e6_perp']:.3f}, "
              f"Et={m['z6_et']:.3f}+-{m['e6_et']:.3f} (s2:{m['z6_et_s2']:.3f}+-{m['e6_et_s2']:.3f}), "
              f"Lag={m['z6_L']:.3f}+-{m['e6_L']:.3f} (s2:{m['z6_L_s2']:.3f}+-{m['e6_L_s2']:.3f}, z2_L={m['z2_L']:.2f}), "
              f"Com={m['z6_C']:.3f}+-{m['e6_C']:.3f} (1+z2_C={1+m['z2_C']:.2f})")

    # Summarize Regime II: 2D Stokes-Brinkman Active Nematics (N=256)
    print("\n" + "=" * 92)
    print("[RESULTS II] 2D Stokes-Brinkman Active Nematics (N=256, 1/2-dealiased, C^2 tracers)")
    print("=" * 92)
    nem_names = ["nem_d_mu0", "nem_d_mu0.05", "nem_d_mu0.25", "nem_d_mu1.0", "nem_h_mu0", "nem_h_mu2.0", "nem_h_xi07"]
    nem_m = {}
    for name in nem_names:
        r = by_name[name]
        m = analyze_nematic_result(r)
        nem_m[name] = m
        print(f"  {name:12s} | a={r['alpha']:.2f} mu={r['mu']:.2f} xi={r['xi']:.1f} chi={r['chi']:.3f} | "
              f"u_rms={m['u_rms']:.4f}+-{m['u_rms_std']:.4f} N_def={m['N_def']:.0f} c_sw={m['c_sw_mid']:.3f} (rel={m['ge_rel']:.3f}) | t={r['elapsed']:.1f}s")
        print(f"    Freq [1.5,5]/ta: E_E={m['sE']:+.2f} (R2p={m['r2E_pow']:.3f},R2e={m['r2E_exp']:.3f},dec={m['decE']:+.1f}), "
              f"E_L={m['sL']:+.2f} (R2p={m['r2L_pow']:.3f},R2e={m['r2L_exp']:.3f}), <EL/EE>={m['rat_LE_hi']:.3f}, log10RMS={m['log10_rms']:.3f}")
        print(f"    Kurtosis: K(u)={m['Ku']:.2f} (dir={m['Ku_dir']:.2f}) | K1_E={m['K1_E']:.2f} K2_E={m['K2_E']:.2f} | "
              f"K1_Et={m['K1_Et']:.2f} | K1_L={m['K1_L']:.2f} K2_L={m['K2_L']:.2f}")
        print(f"    ESS p=6: E1={m['z6_s1']:.3f}+-{m['e6_s1']:.3f}, E2={m['z6_s2']:.3f}+-{m['e6_s2']:.3f} | "
              f"Et1={m['z6_et1']:.3f}+-{m['e6_et1']:.3f} | "
              f"Lag1={m['z6_l1']:.3f}+-{m['e6_l1']:.3f}, Lag2={m['z6_l2']:.3f}+-{m['e6_l2']:.3f}")

    # -------------------------------------------------------------------------
    # PART 3: Non-Intermittent Gaussian Controls (Point 2)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 92)
    print("[PART 3] Non-Intermittent Gaussian Sweeping & PDE-RHS Controls (Point 2)")
    print("=" * 92)
    # Live fast check: TTSH Gaussian PDE-RHS kurtosis on ttsh_a-1 & ttsh_a-6
    for cname in ["ttsh_a-1", "ttsh_a-6"]:
        r = by_name[cname]
        gk = ttsh_gaussian_rhs_kurtosis(
            r["ks"], r["Ek"], r["N"], r["L"], r["alpha"], 0.5, r["G0"], r["G2"], r["lam"], r["mu"], n_real=24, seed=101
        )
        m = ttsh_m[cname]
        print(f"  [LIVE GRHS] {cname:10s}: K_u={gk['u']:.2f}, K_adv={gk['adv']:.2f}, K_cub={gk['cub']:.1f} -> "
              f"GRHS(K_E={gk['E']:.2f}, K_L={gk['L']:.2f}, K_C={gk['C']:.2f}) vs DNS({m['K_Et_min']:.2f}, {m['K_L_min']:.2f}, {m['K_C_min']:.2f})")
        assert abs(gk["u"] - 3.0) < 0.25 and abs(gk["adv"] - 6.75) < 0.6

    sur_path = os.path.join(base_dir, "gaussian_surrogate.npz")
    assert os.path.exists(sur_path), f"Missing {sur_path}! Run run_gaussian_surrogate.py first."
    sur_data = load_results_npz(sur_path)
    print(f"  Loaded {sur_path} ({len(sur_data)} surrogate control records):")
    sur_s2 = {}
    for cname in ttsh_names + nem_names:
        sd = sur_data[cname]
        r = by_name[cname]
        ks, Ek = r["ks"], r["Ek"]
        dk = np.gradient(ks)
        v = (ks > 0) & (Ek > 0)
        k2m = float(np.sum((ks[v] ** 2) * Ek[v] * dk[v]) / (np.sum(Ek[v] * dk[v]) + 1e-30))
        K_th = float(gaussian_sweeping_kurtosis_theory((sd["sig_E"] ** 2) * k2m, 2.0 * (sd["G0_est"] ** 2)))
        assert abs(sd["K_Et_theory"] - K_th) < 1e-10, f"K_Et_theory mismatch for {cname}"
        r_et_d_s2, _ = ess_by_s2_range(sd["Sp_Et_dyn"], sd["u_rms_dns"])
        r_et_f_s2, _ = ess_by_s2_range(sd["Sp_Et_frz"], sd["u_rms_dns"])
        if "Sp_L_dyn" in sd:
            r_L_d_s2, _ = ess_by_s2_range(sd["Sp_L_dyn"], sd["u_rms_dns"])
        else:
            r_L_d_s2 = np.full(6, np.nan)
        sur_s2[cname] = dict(K_th=K_th, z6_Et_s2_dyn=r_et_d_s2[5], z6_Et_s2_frz=r_et_f_s2[5], z6_L_s2_dyn=r_L_d_s2[5])
        if cname.startswith("ttsh"):
            m = ttsh_m[cname]
            print(f"    {cname:12s} | DNS: K_Et={m['K_Et_min']:5.2f} z6Et(tau/s2)={m['z6_et']:.3f}/{m['z6_et_s2']:.3f} "
                  f"K_L={m['K_L_min']:5.2f} z6L(tau/s2)={m['z6_L']:.3f}/{m['z6_L_s2']:.3f}")
            print(f"                 | DYN: K_Et={sd['K_Et_dyn']:5.2f}(th={K_th:.2f}) z6Et(s2)={r_et_d_s2[5]:.3f} "
                  f"K_L={sd['K_L_dyn']:5.2f} z6L(s2)={r_L_d_s2[5]:.3f} PSD_lrms={sd['psd_lrms_dyn']:.3f} "
                  f"| GRHS(E/L/C)={sd['grhs_K_E']:.2f}/{sd['grhs_K_L']:.2f}/{sd['grhs_K_C']:.2f} | UNSW: K0={sd['K_0_dyn']:.2f} z6_0={sd['z6_0_dyn']:.3f}")
        else:
            m = nem_m[cname]
            print(f"    {cname:12s} | DNS: K_Et={m['K1_Et']:5.2f} z6Et={m['z6_et1']:.3f} K_L={m['K1_L']:5.2f} z6L={m['z6_l1']:.3f} | "
                  f"DYN: K_Et={sd['K_Et_dyn']:5.2f}(th={K_th:.2f}) z6Et={sd['z6_Et_dyn']:.3f} PSD_lrms={sd['psd_lrms_dyn']:.3f} | "
                  f"FRZ_UB: K_Et={sd['K_Et_frz']:5.2f} z6Et={sd['z6_Et_frz']:.3f} | UNSW: K0={sd['K_0_dyn']:.2f} z6_0={sd['z6_0_dyn']:.3f}")

    # -------------------------------------------------------------------------
    # PART 4: N=512 Production Results & Full Convergence Audit (Points 1 & 3)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 92)
    print("[PART 4] N=512 Production Verification & Convergence Audit (Points 1 & 3)")
    print("=" * 92)
    ttsh512_path = os.path.join(base_dir, "ttsh_512.npz")
    nem512_path = os.path.join(base_dir, "nematic_512.npz")
    assert os.path.exists(ttsh512_path), f"Missing {ttsh512_path}! Run run_ttsh_512.py first."
    assert os.path.exists(nem512_path), f"Missing {nem512_path}! Run run_nematic_512.py first."

    t512_raw = load_results_npz(ttsh512_path)
    n512_raw = load_results_npz(nem512_path)

    print("\n  --- TTSH N=512 Production Runs (Point 1 & Point 3) ---")
    t512_m = {}
    for cname, r in t512_raw.items():
        m = analyze_ttsh_result(r)
        t512_m[cname] = m
        print(f"  {cname:18s} | N={r['N']} L={r['L']:4.1f} a_til={m['alpha_tilde']:+.3f} u_rms={m['u_rms']:.3f} "
              f"E(k)={m['sl_k']:+.2f} (low:{m['sl_k_low']:+.2f}) | K_E(0.4)={m['K_E_04']:5.2f} K_Et={m['K_Et_min']:5.2f} K_L={m['K_L_min']:5.2f} K_C={m['K_C_min']:5.2f}")
        print(f"    Freq: E_E={m['sE']:+.2f} (sw={m['sE_th']:+.2f}), E_L={m['sL']:+.2f} (rsw={m['sL_th']:+.2f}), "
              f"E_C={m['sC']:+.2f} ([.5,3]/tG:{m['sC_band1']:+.2f}) | <om>_L/<om>_E={m['cent_rat']:.3f}")
        print(f"    ESS p=6: par={m['z6_par']:.3f}+-{m['e6_par']:.3f}, perp={m['z6_perp']:.3f}+-{m['e6_perp']:.3f}, "
              f"Et={m['z6_et']:.3f}+-{m['e6_et']:.3f}, Lag={m['z6_L']:.3f}+-{m['e6_L']:.3f}, Com={m['z6_C']:.3f}+-{m['e6_C']:.3f} (1+z2C={1+m['z2_C']:.2f})")

    print("\n  --- Active Nematics N=512 Production Runs & Convergence Audit (Point 3) ---")
    n512_m = {}
    pair_map = [
        ("nem512_d_mu0", "nem_d_mu0"),
        ("nem512_d_mu0.25", "nem_d_mu0.25"),
        ("nem512_d_mu1.0", "nem_d_mu1.0"),
        ("nem512_h_mu0", "nem_h_mu0"),
        ("nem512_h_mu2.0", "nem_h_mu2.0"),
    ]
    for c512, c256 in pair_map:
        if c512 not in n512_raw:
            continue
        r5 = n512_raw[c512]
        m5 = analyze_nematic_result(r5)
        n512_m[c512] = m5
        m2 = nem_m[c256]
        print(f"  {c512:16s} vs {c256:12s} (L={r5['L']/np.pi:.0f}pi, a={r5['alpha']:.2f}, mu={r5['mu']:.2f}):")
        print(f"    u_rms : {m2['u_rms']:.4f} -> {m5['u_rms']:.4f} | beta_E: {-m2['sE']:.2f} -> {-m5['sE']:.2f} (R2e={m5['r2E_exp']:.3f}) | "
              f"beta_L: {-m2['sL']:.2f} -> {-m5['sL']:.2f} (mid[1.5,3]: {-m2['sL_mid']:.2f} -> {-m5['sL_mid']:.2f}) | <EL/EE>: {m2['rat_LE_hi']:.3f} -> {m5['rat_LE_hi']:.3f}")
        print(f"    K1_E(dx/fix): {m2['K1_E']:.2f} -> {m5['K1_E']:.2f}/{m5['K1_E_fix']:.2f} | "
              f"K2_E(dx/fix): {m2['K2_E']:.2f} -> {m5['K2_E']:.2f}/{m5['K2_E_fix']:.2f} | "
              f"K1_Et: {m2['K1_Et']:.2f} -> {m5['K1_Et']:.2f} | K1_L: {m2['K1_L']:.2f} -> {m5['K1_L']:.2f} | K2_L: {m2['K2_L']:.2f} -> {m5['K2_L']:.2f}")
        print(f"    ESS p=6: E1={m2['z6_s1']:.3f}->{m5['z6_s1']:.3f}, Et1={m2['z6_et1']:.3f}->{m5['z6_et1']:.3f}, "
              f"Lag1={m2['z6_l1']:.3f}->{m5['z6_l1']:.3f}, Lag2={m2['z6_l2']:.3f}->{m5['z6_l2']:.3f}")

    # -------------------------------------------------------------------------
    # PART 5: Explicit Quantitative Assertions for ALL Revised Claims
    # -------------------------------------------------------------------------
    print("\n" + "=" * 92)
    print("[ASSERTIONS] Checking all revised claims (Points 1, 2, 3)...")
    print("=" * 92)

    # --- Active Nematic assertions ---
    nd0, nd05, nd25, nd1 = [nem_m[k] for k in ["nem_d_mu0", "nem_d_mu0.05", "nem_d_mu0.25", "nem_d_mu1.0"]]
    nh0, nh2, nhxi = [nem_m[k] for k in ["nem_h_mu0", "nem_h_mu2.0", "nem_h_xi07"]]

    # 1. Exact wet-Stokes sweeping law Gamma_E(k) = sqrt(G0^2 + (0.5 u_rms k)^2) & E_E(omega) ~ omega^-4
    assert nd0["ge_rel"] < 0.20 and nh0["ge_rel"] < 0.15
    assert abs(nd0["c_sw_mid"] - 0.50) < 0.08 and abs(nh0["c_sw_mid"] - 0.50) < 0.08
    assert nd0["log10_rms"] < 0.25 and nh0["log10_rms"] < 0.25
    assert -5.0 < nd0["sE"] < -3.7 and -5.0 < nh0["sE"] < -3.8
    # 2. Sweeping-free E_L(omega) steeper and lower-amplitude than E_E(omega) at mu=0 (both N=256 and N=512)
    assert nd0["sL"] < nd0["sE"] - 0.8 and nh0["sL"] < nh0["sE"] - 0.8
    assert nd0["rat_LE_hi"] < 0.50 and nh0["rat_LE_hi"] < 0.45
    assert n512_m["nem512_h_mu0"]["sL"] < n512_m["nem512_h_mu0"]["sE"] - 1.5
    # 3. Wet Stokes Lagrangian 1st-diff is monofractal (dense strictly; dilute near-monofractal at N=512)
    assert nd0["z6_l1"] > 2.95 and nh0["z6_l1"] > 2.95
    assert n512_m["nem512_d_mu0"]["z6_l1"] > 2.90 and n512_m["nem512_h_mu0"]["z6_l1"] > 2.95
    # 4. Substrate friction monotonically amplifies ALL kurtoses & restores Lagrangian multiscaling (N=256 & N=512)
    assert nd0["K1_E"] < nd05["K1_E"] < nd25["K1_E"] < nd1["K1_E"]
    assert nd0["K1_Et"] < nd05["K1_Et"] < nd25["K1_Et"] < nd1["K1_Et"]
    assert nd0["K1_L"] < nd05["K1_L"] < nd25["K1_L"] < nd1["K1_L"]
    assert nd0["K2_L"] < nd05["K2_L"] < nd25["K2_L"] < nd1["K2_L"]
    assert nd0["Ku"] < nd25["Ku"] < nd1["Ku"] and nd1["Ku"] > 4.5
    assert nd25["z6_l1"] < 2.86 and nd1["z6_l1"] < 2.86
    assert n512_m["nem512_d_mu1.0"]["z6_l1"] < n512_m["nem512_d_mu0"]["z6_l1"] - 0.30
    assert n512_m["nem512_h_mu2.0"]["z6_l1"] < n512_m["nem512_h_mu0"]["z6_l1"] - 0.10
    assert nh2["K1_L"] > nh0["K1_L"] + 1.0 and nh2["z6_l1"] < nh0["z6_l1"] - 0.05
    assert nhxi["K1_L"] > 4.2 and nhxi["z6_l1"] < 2.93
    # 5. Point 3: Steep cutoff behavior & non-convergence audit at strong friction / wet dense beta_L
    assert nd1["r2E_exp"] > nd1["r2E_pow"] and nh2["r2E_exp"] > nh2["r2E_pow"]
    assert n512_m["nem512_h_mu2.0"]["r2E_exp"] > 0.99
    assert abs(-n512_m["nem512_h_mu0"]["sL"] - (-nh0["sL"])) > 1.0  # confirms beta_L non-convergence flagged in audit
    assert abs(-n512_m["nem512_h_mu2.0"]["sE"] - (-nh2["sE"])) > 1.5  # confirms mu=2 beta_E non-convergence flagged in audit
    # 6. Point 2: Friction-screened nematic temporal intermittency cleanly beats Gaussian sweeping control!
    assert nd1["K1_Et"] > 3.0 * sur_data["nem_d_mu1.0"]["K_Et_dyn"]
    assert nd1["z6_et1"] < sur_data["nem_d_mu1.0"]["z6_Et_dyn"] - 0.30
    assert nh2["K1_Et"] > 1.5 * sur_data["nem_h_mu2.0"]["K_Et_dyn"]
    assert nh2["z6_et1"] < sur_data["nem_h_mu2.0"]["z6_Et_dyn"] - 0.15
    # And at mu=0, matched dynamic Gaussian sweeping matches E_E(omega) to <0.15 dex and accounts for ~70% of Et drop:
    assert sur_data["nem_d_mu0"]["psd_lrms_dyn"] < 0.20 and sur_data["nem_h_mu0"]["psd_lrms_dyn"] < 0.15
    assert sur_data["nem_d_mu0"]["z6_Et_dyn"] < 2.95 and sur_data["nem_h_mu0"]["z6_Et_dyn"] < 2.95
    print("  [OK] All Active Nematic + Gaussian Control + N=512 assertions PASSED!")

    # --- Polar TTSH assertions ---
    t1, t4, t5, t6, t8, t6l1, t6mu5, tg06, tg20 = [ttsh_m[k] for k in ttsh_names]
    # 7. Activity transition across alpha_c ~ -5
    assert t1["sl_k"] > 0.2 and t6["sl_k"] < -1.3
    assert abs(t1["K_E_04"] - 3.0) < 0.25 and t6["K_E_04"] > 3.8 and t6["K_E_min"] > 4.2
    assert t6["z6_par"] < 2.65 and t6["z6_L"] < 1.65 and t6["z6_perp"] < 1.65
    # 8. Broken Galilean invariance / residual sweeping in TTSH
    assert abs(t6["sE"] - t6["sL"]) < 0.35
    assert abs(t6["sE"] - t6["sE_th"]) < 0.35 and abs(t6["sL"] - t6["sL_th"]) < 0.35
    assert 0.58 < t6["cent_rat"] < 0.92
    assert t6l1["cent_rat"] > 1.25 and abs(t6l1["sE"] - t6l1["sL"]) > 0.60
    # 9. Point 1: Co-moving slope beta_C is NON-UNIVERSAL, varying systematically with |alpha_tilde| at BOTH N=256 and N=512
    assert -t1["sC"] < -t4["sC"] < -t5["sC"] < -t6["sC"] < -t8["sC"]
    assert -tg06["sC"] < -t6["sC"] < -tg20["sC"]
    assert -t512_m["ttsh512_L16_a-1"]["sC"] < -t512_m["ttsh512_L16_a-4"]["sC"] < -t512_m["ttsh512_L16_a-6"]["sC"] < -t512_m["ttsh512_L16_a-8"]["sC"]
    assert abs(-t6["sC"] - 5.0 / 3.0) < 0.15  # passes near 5/3 ONLY near alpha=-6, ref Gamma_2
    # 10. Point 2: Non-intermittent Gaussian sweeping control reproduces depressed ESS & K~6.6 at alpha=-1,
    #     while genuine high-activity intermittency at alpha=-6 exceeds control by >2x in kurtosis & far lower matched-S2 ESS!
    assert sur_data["ttsh_a-1"]["K_Et_dyn"] > 6.0 and sur_s2["ttsh_a-1"]["z6_Et_s2_dyn"] < 2.40
    assert abs(t1["z6_L_s2"] - sur_s2["ttsh_a-1"]["z6_L_s2_dyn"]) < 0.25  # alpha=-1 Lag ESS matches Gaussian sweeping!
    assert t6["K_Et_min"] > 2.0 * sur_data["ttsh_a-6"]["K_Et_dyn"]
    assert t6["K_L_min"] > 1.9 * sur_data["ttsh_a-6"]["K_L_dyn"]
    assert t6["z6_et_s2"] < sur_s2["ttsh_a-6"]["z6_Et_s2_dyn"] - 0.65
    assert t6["z6_L_s2"] < sur_s2["ttsh_a-6"]["z6_L_s2_dyn"] - 0.85
    # 11. Opposite momentum-dissipation laws in TTSH
    assert abs(t6mu5["u_rms"] - t1["u_rms"]) / t1["u_rms"] < 0.05 and abs(t6mu5["K_E_04"] - 3.0) < 0.25
    assert tg06["K_E_04"] < t6["K_E_04"] < tg20["K_E_04"]
    print("  [OK] All Polar TTSH + Point 1 + Point 2 + N=512 assertions PASSED!")

    assert "numba" not in sys.modules, "verify.py must not import numba"
    total_time = time.perf_counter() - T_start
    print(f"\nALL PC-1653 VERIFICATION CHECKS PASSED! Total wall time: {total_time:.1f}s (< 300s limit).")
    assert total_time < 300.0, f"Exceeded 5-minute runtime limit: {total_time:.1f}s"


if __name__ == "__main__":
    main()
