#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-1653 (PC-001653):
"Temporal frequency spectra, intermittency, and anomalous scaling exponents in active turbulence"

Requirements: Python 3.12, stdlib + numpy + scipy ONLY, zero network calls, < 5 min runtime.
Reproduces all analytical identities, solver conservation/stability tests, published benchmarks,
and novel computational predictions across both documented low-Re regimes:
  (I)  2D Polar Toner-Tu-Swift-Hohenberg (TTSH) active turbulence
  (II) 2D Stokes-Brinkman Beris-Edwards active nematics (wet-to-dry friction crossover)
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.fft import rfft2, irfft2
from scipy.ndimage import map_coordinates, spline_filter
from scipy.optimize import brentq
from scipy.special import iv, kv, gamma as gamma_fn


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
    z2 = np.polyfit(lx, lS2, 1)[0]
    ratios = np.zeros(len(orders))
    errs = np.zeros(len(orders))
    dlS2 = np.diff(lS2)
    for i in range(len(orders)):
        lSp = np.log(Sp[i, idx] + 1e-300)
        loc = np.diff(lSp) / (dlS2 + 1e-30)
        ratios[i] = np.mean(loc)
        errs[i] = np.std(loc, ddof=1) / np.sqrt(max(1, len(loc) - 1))
    return z2, ratios, errs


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


# =============================================================================
# Part 2: 2D Polar TTSH Solver
# =============================================================================
class TTSHSolver:
    def __init__(self, N=256, L=8.0, alpha=-6.0, beta=0.5, Gamma0=0.045, Gamma2=None, lam=3.5, mu=0.0, dt=3e-4, seed=42):
        self.N = N
        self.L = float(L)
        self.alpha = float(alpha)
        self.beta = float(beta)
        self.Gamma0 = float(Gamma0)
        self.Gamma2 = float(Gamma0**3) if Gamma2 is None else float(Gamma2)
        self.lam = float(lam)
        self.mu = float(mu)
        self.dt = float(dt)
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
        wk = rfft2(w_init, workers=1) * np.exp(-0.5 * ((self.K - kc) / (0.5 * kc)) ** 2) * self.dealias
        self.wk = enforce_rfft_hermitian(wk)
        self.t = 0.0

    def nonlinear_rhs(self, wk):
        psik = wk * self.invK2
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
    seed = cfg["seed"]

    sol = TTSHSolver(N=N, L=L, alpha=alpha, Gamma0=G0, Gamma2=G2, lam=lam, mu=mu, dt=dt, seed=seed)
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
            sp_p, sp_t = sol.spatial_sf(ux1, uy1, r_steps, orders=orders)
            Sp_par_acc += sp_p
            Sp_perp_acc += sp_t
            n_snap += 1

    Ek_mean = Ek_acc / n_snap
    Sp_par = Sp_par_acc / n_snap
    Sp_perp = Sp_perp_acc / n_snap
    Etot_mean = float(np.mean(Etot_list))
    u_rms = np.sqrt(2.0 * Etot_mean)
    om, EE, _ = welch_psd_2comp(eul_vx, eul_vy, dt_s, n_seg=4)
    _, EL, _ = welch_psd_2comp(lag_vx, lag_vy, dt_s, n_seg=4)
    EC = welch_psd_2comp(com_vx, com_vy, dt_s, n_seg=4)[1] if track_comoving else None
    tau_Ek, om_rms_k = mode_decorrelation_rates(mode_series, dt_s)

    lag_steps = np.unique(np.rint(np.geomspace(1, n_samp // 4, 32)).astype(np.int64))
    taus = lag_steps * dt_s
    Sp_Et, _ = temporal_structure_functions(eul_vx, eul_vy, lag_steps, orders=orders)
    Sp_L, _ = temporal_structure_functions(lag_vx, lag_vy, lag_steps, orders=orders)
    Sp_C = temporal_structure_functions(com_vx, com_vy, lag_steps, orders=orders)[0] if track_comoving else None

    return dict(
        kind="ttsh", name=cfg["name"], elapsed=time.perf_counter() - t0,
        alpha=alpha, mu=mu, lam=lam, N=N, L=L, G0=G0, G2=G2,
        u_rms=u_rms, Etot=Etot_mean, ks=ks, Ek=Ek_mean, r=r_steps * (L / N),
        Sp_par=Sp_par, Sp_perp=Sp_perp, omega=om, E_E=EE, E_L=EL, E_C=EC,
        k_tracked=np.array(shell_targets) * sol.k0, tau_E_k=tau_Ek, om_rms_k=om_rms_k,
        taus=taus, Sp_Et=Sp_Et, Sp_L=Sp_L, Sp_C=Sp_C,
    )


# =============================================================================
# Part 3: 2D Stokes-Brinkman Beris-Edwards Active Nematic Solver
# =============================================================================
class StokesNematicSolver:
    def __init__(self, N=256, L=12 * np.pi, alpha=0.05, K=0.005, A=-0.3, C=0.3, Gamma=0.34, eta=0.1, mu=0.0, xi=0.0, dt=0.04, seed=42):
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
        w = irfft2(wk, s=(N, N), workers=1)
        return ux, uy, w, qxx, qxy, dqx_x, dqx_y, dqy_x, dqy_y, uxk, uyk, wk

    def nonlinear_rhs(self, qxx_k, qxy_k):
        ux, uy, w, qxx, qxy, dqx_x, dqx_y, dqy_x, dqy_y, uxk, uyk, wk = self.solve_flow(qxx_k, qxy_k)
        q2 = qxx * qxx + qxy * qxy
        rhs_xx = -(ux * dqx_x + uy * dqx_y) - w * qxy - 2.0 * self.Gamma * self.C * q2 * qxx
        rhs_xy = -(ux * dqy_x + uy * dqy_y) + w * qxx - 2.0 * self.Gamma * self.C * q2 * qxy
        if self.xi != 0.0:
            exx = irfft2(1j * self.KX * uxk, s=(self.N, self.N), workers=1)
            exy = 0.5 * irfft2(1j * self.KY * uxk + 1j * self.KX * uyk, s=(self.N, self.N), workers=1)
            q_dot_e = 2.0 * (qxx * exx + qxy * exy)
            rhs_xx += self.xi * (exx - 2.0 * q_dot_e * qxx)
            rhs_xy += self.xi * (exy - 2.0 * q_dot_e * qxy)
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
        ux, uy, w, qxx, qxy, dqx_x, dqx_y, dqy_x, dqy_y, _, _, _ = self.solve_flow(self.qxx_k, self.qxy_k)
        lap_qxx = irfft2(-self.K2 * self.qxx_k, s=(self.N, self.N), workers=1)
        lap_qxy = irfft2(-self.K2 * self.qxy_k, s=(self.N, self.N), workers=1)
        q2 = qxx**2 + qxy**2
        F_dens = np.mean(self.K_el * (dqx_x**2 + dqx_y**2 + dqy_x**2 + dqy_y**2) + self.A * q2 + self.C * (q2**2))
        hxx = self.K_el * lap_qxx - self.A * qxx - 2.0 * self.C * q2 * qxx
        hxy = self.K_el * lap_qxy - self.A * qxy - 2.0 * self.C * q2 * qxy
        D_tot = self.Gamma * np.mean(2.0 * (hxx**2 + hxy**2)) + self.eta * np.mean(w**2) + self.mu * np.mean(ux**2 + uy**2)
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
    seed = cfg["seed"]

    sol = StokesNematicSolver(N=N, L=L, alpha=alpha, K=K, A=A, C=C, Gamma=Gamma, eta=eta, mu=mu, xi=xi, dt=dt, seed=seed)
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
            np_, nn_ = sol.count_defects()
            nd_list.append(np_ + nn_)
            sp, sigp = sol.spatial_sf_1_2(ux1, uy1, r_steps, orders=orders)
            Sp_acc += sp
            Sigp_acc += sigp
            n_snap += 1

    Ek_mean = Ek_acc / n_snap
    Sp_E = Sp_acc / n_snap
    Sigp_E = Sigp_acc / n_snap
    Etot_mean = float(np.mean(Etot_list))
    u_rms = np.sqrt(2.0 * Etot_mean)
    om, EE, _ = welch_psd_2comp(eul_vx, eul_vy, dt_s, n_seg=4)
    _, EL, _ = welch_psd_2comp(lag_vx, lag_vy, dt_s, n_seg=4)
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
        u_rms=u_rms, Etot=Etot_mean, N_def=float(np.mean(nd_list)),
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
# Main verification driver
# =============================================================================
def main():
    T_start = time.perf_counter()
    print("=" * 84)
    print("PC-1653 VERIFICATION SUITE: Temporal Frequency Spectra & Intermittency in Active Turbulence")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # STEP 1: Exact analytical identities & solver conservation/linear tests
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
    # Check ODE residual at x = 1.2 via centered 2nd-order FD (h=1e-4)
    x0, h = 1.2, 1e-4
    wm, w0, wp = screened_plus_defect_omega1([x0 - h, x0, x0 + h])
    ode_lhs = (wp - 2.0 * w0 + wm) / (h**2) + (wp - wm) / (2.0 * h * x0) - (1.0 / (x0**2) + 1.0) * w0
    ode_rhs = 2.0 / (x0**2)
    ode_rel = abs(ode_lhs - ode_rhs) / abs(ode_rhs)
    print(f"  1B. Screened +1/2 defect Bessel solution: (w1+2)/x|_1e-4 = {slope_small:.6f} (pi/2={np.pi/2:.6f}),")
    print(f"      w1*x^2|_30 = {asymp_large:.6f} (exact -2.0), ODE residual at x=1.2: {ode_rel:.2e}")
    assert abs(slope_small - np.pi / 2.0) < 1e-4
    assert abs(asymp_large + 2.0) < 1e-2
    assert ode_rel < 1e-5

    # 1C: Exact 2D Gaussian random-sweeping integral identity
    ks_t = np.geomspace(1e-2, 1e3, 4000)
    om_t = np.geomspace(0.2, 20.0, 20)
    for delta in [1.5, 4.0]:
        EE_t = random_sweeping_E_E(om_t, ks_t, ks_t ** (-delta), sigma_V=2.0, Gamma_0=0.0)
        A_ex = (2.0 ** (0.5 * (delta - 1.0)) / np.sqrt(np.pi)) * gamma_fn(0.5 * delta) * (2.0 ** (delta - 1.0))
        ratio = float(np.mean(EE_t[4:-4] / (A_ex * om_t[4:-4] ** (-delta))))
        print(f"  1C. Random-sweeping exact integral (delta={delta:.1f}): numeric/analytic = {ratio:.6f}")
        assert abs(ratio - 1.0) < 2e-4

    # 1D: Beris-Edwards Stokes-Brinkman passive Lyapunov dissipation + bend growth rate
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
        rel_g = abs(lam_num - lam_ex) / abs(lam_ex)
        assert rel_g < 1e-6, f"Bend growth mismatch {rel_g}"
    print("  1D. Stokes-Brinkman passive free-energy dissipation & bend growth-rate unit tests: PASSED")

    # 1E: TTSH linear growth rate & Hermitian projection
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
    print(f"  1E. TTSH linear growth-rate (rel_err={abs(gam_num-gam_ex)/abs(gam_ex):.2e}) & Hermitian sym (err={sym_err:.1e}): PASSED")

    # -------------------------------------------------------------------------
    # STEP 2: Launch 14 parallel 2D pseudospectral DNS runs (7 TTSH + 7 Nematic)
    # -------------------------------------------------------------------------
    G0 = 0.045
    G2_ref = G0**3
    configs = [
        # --- 7 Polar TTSH cases ---
        dict(kind="ttsh", name="ttsh_a-1",     alpha=-1.0, mu=0.0, lam=3.5, N=256, L=8.0, Gamma2=G2_ref,       dt=4e-4, t_spinup=1.8, t_run=3.6, sample_every=5, seed=301),
        dict(kind="ttsh", name="ttsh_a-4",     alpha=-4.0, mu=0.0, lam=3.5, N=256, L=8.0, Gamma2=G2_ref,       dt=3e-4, t_spinup=1.8, t_run=3.6, sample_every=6, seed=303),
        dict(kind="ttsh", name="ttsh_a-6",     alpha=-6.0, mu=0.0, lam=3.5, N=256, L=8.0, Gamma2=G2_ref,       dt=3e-4, t_spinup=1.8, t_run=3.6, sample_every=6, seed=305),
        dict(kind="ttsh", name="ttsh_a-6_l1",  alpha=-6.0, mu=0.0, lam=1.0, N=256, L=8.0, Gamma2=G2_ref,       dt=3e-4, t_spinup=1.8, t_run=3.6, sample_every=6, track_comoving=False, seed=307),
        dict(kind="ttsh", name="ttsh_a-6_mu5", alpha=-6.0, mu=5.0, lam=3.5, N=256, L=8.0, Gamma2=G2_ref,       dt=4e-4, t_spinup=1.8, t_run=3.6, sample_every=5, seed=309),
        dict(kind="ttsh", name="ttsh_g2_0.6",  alpha=-6.0, mu=0.0, lam=3.5, N=256, L=6.5, Gamma2=0.6 * G2_ref, dt=2.5e-4, t_spinup=1.8, t_run=3.6, sample_every=8, seed=310),
        dict(kind="ttsh", name="ttsh_g2_2.0",  alpha=-6.0, mu=0.0, lam=3.5, N=256, L=8.0, Gamma2=2.0 * G2_ref, dt=3e-4, t_spinup=1.8, t_run=3.6, sample_every=6, seed=308),
        # --- 7 Stokes-Brinkman Active Nematic cases ---
        dict(kind="nematic", name="nem_d_mu0",    alpha=0.05, mu=0.00, xi=0.0, N=256, L=12 * np.pi, dt=0.04,  spin_ta=35, run_ta=70, sample_every=2, seed=205),
        dict(kind="nematic", name="nem_d_mu0.05", alpha=0.05, mu=0.05, xi=0.0, N=256, L=12 * np.pi, dt=0.04,  spin_ta=35, run_ta=70, sample_every=2, seed=207),
        dict(kind="nematic", name="nem_d_mu0.25", alpha=0.05, mu=0.25, xi=0.0, N=256, L=12 * np.pi, dt=0.04,  spin_ta=35, run_ta=70, sample_every=2, seed=208),
        dict(kind="nematic", name="nem_d_mu1.0",  alpha=0.05, mu=1.00, xi=0.0, N=256, L=12 * np.pi, dt=0.04,  spin_ta=35, run_ta=70, sample_every=2, seed=402),
        dict(kind="nematic", name="nem_h_mu0",    alpha=0.30, mu=0.00, xi=0.0, N=256, L=6 * np.pi,  dt=0.01,  spin_ta=40, run_ta=80, sample_every=2, seed=403),
        dict(kind="nematic", name="nem_h_mu2.0",  alpha=0.30, mu=2.00, xi=0.0, N=256, L=6 * np.pi,  dt=0.01,  spin_ta=40, run_ta=80, sample_every=2, seed=406),
        dict(kind="nematic", name="nem_h_xi07",   alpha=0.30, mu=2.00, xi=0.7, N=256, L=6 * np.pi,  dt=0.008, spin_ta=40, run_ta=80, sample_every=2, seed=408),
    ]

    n_workers = min(len(configs), max(1, min(14, os.cpu_count() or 1)))
    print(f"\n[PART 2 & 3] Running {len(configs)} parallel 2D pseudospectral DNS cases on {n_workers} workers...", flush=True)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        res_list = list(ex.map(_dispatch, configs))
    by_name = {r["name"]: r for r in res_list}

    # -------------------------------------------------------------------------
    # Summarize & Assert Regime I: 2D Polar TTSH
    # -------------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("[RESULTS I] 2D Polar TTSH Active Turbulence (N=256, 1/2-dealiased, C^2 tracers)")
    print("=" * 84)
    ttsh_metrics = {}
    for name in ["ttsh_a-1", "ttsh_a-4", "ttsh_a-6", "ttsh_a-6_l1", "ttsh_a-6_mu5", "ttsh_g2_0.6", "ttsh_g2_2.0"]:
        r = by_name[name]
        alpha, mu, lam, L, G0_, G2_ = r["alpha"], r["mu"], r["lam"], r["L"], r["G0"], r["G2"]
        tau_G = G2_ / (G0_**2)
        kc = np.sqrt(G0_ / (2.0 * G2_))
        alpha_tilde = (alpha + mu) * tau_G
        u_rms = r["u_rms"]
        ks, Ek = r["ks"], r["Ek"]
        k0 = 2.0 * np.pi / L
        mk = (ks >= max(2.0 * k0, 1.0)) & (ks <= 0.55 * kc) & (Ek > 0)
        sl_k = float(np.polyfit(np.log(ks[mk]), np.log(Ek[mk]), 1)[0])

        K_E = r["Sp_par"][3] / (r["Sp_par"][1] ** 2 + 1e-30)
        K_E_04 = float(K_E[np.argmin(np.abs(r["r"] - 0.4))])
        K_E_min = float(K_E[0])
        K_Et_min = float(r["Sp_Et"][3, 0] / (r["Sp_Et"][1, 0] ** 2 + 1e-30))
        K_L_min = float(r["Sp_L"][3, 0] / (r["Sp_L"][1, 0] ** 2 + 1e-30))

        # Structure function ESS ratios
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

        # Frequency spectra vs zero-parameter sweeping theory
        om1 = r["omega"][1:]
        EE1, EL1 = r["E_E"][1:], r["E_L"][1:]
        EC1 = r["E_C"][1:] if r["E_C"] is not None else None
        EE_sw = random_sweeping_E_E(om1, ks, Ek, sigma_V=lam * u_rms / np.sqrt(2.0))
        EL_sw = random_sweeping_E_E(om1, ks, Ek, sigma_V=abs(lam - 1.0) * u_rms / np.sqrt(2.0)) if abs(lam - 1.0) > 1e-6 else None

        # Fit frequency power law across the sweeping band (ensuring >= 4 bins even at lam=1)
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

        om_bar_E = float(np.sum(r["omega"] * r["E_E"]) / (np.sum(r["E_E"]) + 1e-30))
        om_bar_L = float(np.sum(r["omega"] * r["E_L"]) / (np.sum(r["E_L"]) + 1e-30))
        om_bar_C = float(np.sum(r["omega"] * r["E_C"]) / (np.sum(r["E_C"]) + 1e-30)) if r["E_C"] is not None else np.nan
        cent_rat = om_bar_L / om_bar_E

        ttsh_metrics[name] = dict(
            u_rms=u_rms, sl_k=sl_k, K_E_04=K_E_04, K_E_min=K_E_min, K_Et_min=K_Et_min, K_L_min=K_L_min,
            sE=sE, sE_th=sE_th, sL=sL, sL_th=sL_th, sC=sC, cent_rat=cent_rat,
            z6_par=r_par[5], z6_perp=r_perp[5], z6_et=r_et[5], z6_L=r_L[5], z6_C=r_C[5], z2_L=z2_L,
        )
        print(f"  {name:12s} | a_til={alpha_tilde:+.3f} u_rms={u_rms:.3f} E(k)={sl_k:+.2f} | K_E(0.4)={K_E_04:5.2f} K_Et={K_Et_min:5.2f} K_L={K_L_min:5.2f} | t={r['elapsed']:.1f}s")
        print(f"    Freq slopes: E_E={sE:+.2f} (sw={sE_th:+.2f}), E_L={sL:+.2f} (rsw={sL_th:+.2f}), E_C={sC:+.2f} | <om>_L/<om>_E={cent_rat:.3f} (|l-1|/l={abs(lam-1)/lam:.3f})")
        print(f"    ESS p=6: par={r_par[5]:.3f}+-{e_par[5]:.3f}, perp={r_perp[5]:.3f}+-{e_perp[5]:.3f}, Et={r_et[5]:.3f}+-{e_et[5]:.3f}, Lag={r_L[5]:.3f}+-{e_L[5]:.3f} (z2_L={z2_L:.2f}), Com={r_C[5]:.3f}+-{e_C[5]:.3f}")

    # -------------------------------------------------------------------------
    # Summarize & Assert Regime II: 2D Stokes-Brinkman Active Nematics
    # -------------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("[RESULTS II] 2D Stokes-Brinkman Active Nematics (N=256, 1/2-dealiased, C^2 tracers)")
    print("=" * 84)
    nem_metrics = {}
    for name in ["nem_d_mu0", "nem_d_mu0.05", "nem_d_mu0.25", "nem_d_mu1.0", "nem_h_mu0", "nem_h_mu2.0", "nem_h_xi07"]:
        r = by_name[name]
        tau_a, ell_a, u_rms = r["tau_a"], r["ell_a"], r["u_rms"]
        dx = r["L"] / r["N"]
        ks, Ek = r["ks"], r["Ek"]
        om1, EE1, EL1 = r["omega"][1:], r["E_E"][1:], r["E_L"][1:]
        om_n = om1 * tau_a

        # Mode decorrelation rate vs exact sqrt(Gamma_0^2 + (0.5 u_rms k)^2)
        ge = 1.0 / r["tau_E_k"]
        kt = r["k_tracked"]
        G0_est = float(np.mean(ge[:2]))
        ge_pred = np.sqrt(G0_est**2 + (0.5 * u_rms * kt) ** 2)
        ge_rel = float(np.mean(np.abs(ge - ge_pred) / ge))
        # Sweeping coefficient c_sw = sqrt(max(Gamma_E^2 - Gamma_0^2, 0)) / (u_rms * k) in sweeping subrange
        c_sw_mid = float(np.mean(np.sqrt(np.maximum(ge[4:9] ** 2 - G0_est**2, 0.0)) / (u_rms * kt[4:9])))

        # Zero-free-parameter Gaussian-sweeping prediction for E_E(omega)
        EE_pred = random_sweeping_E_E(om1, ks, Ek, sigma_V=u_rms / np.sqrt(2.0), Gamma_0=G0_est)
        m_fit = (om_n >= 0.4) & (om_n <= 5.0) & (EE1 > 0) & (EE_pred > 0)
        log10_rms = float(np.sqrt(np.mean((np.log10(EE1[m_fit]) - np.log10(EE_pred[m_fit])) ** 2)))
        m_hi = (om_n >= 1.5) & (om_n <= 5.0) & (EE1 > 0) & (EL1 > 0)
        sE = float(np.polyfit(np.log(om1[m_hi]), np.log(EE1[m_hi]), 1)[0])
        sL = float(np.polyfit(np.log(om1[m_hi]), np.log(EL1[m_hi]), 1)[0])
        rat_LE_hi = float(np.mean(EL1[m_hi] / EE1[m_hi]))

        # Kurtoses
        K1_E = float(r["Sp_E"][3, 0] / (r["Sp_E"][1, 0] ** 2))
        K2_E = float(r["Sigp_E"][3, 0] / (r["Sigp_E"][1, 0] ** 2))
        K1_Et = float(r["Sp_Et"][3, 0] / (r["Sp_Et"][1, 0] ** 2))
        K1_L = float(r["Sp_L"][3, 0] / (r["Sp_L"][1, 0] ** 2))
        K2_L = float(r["Sigp_L"][3, 0] / (r["Sigp_L"][1, 0] ** 2))
        Ku = float(2.0 * (r["Sp_Et"][3, -1] / (r["Sp_Et"][1, -1] ** 2)) - 3.0)

        # ESS exponents
        z2_s1, r_s1, e_s1 = ess_exponents(r["Sp_E"], r["r"], dx, 3.0 * ell_a)
        z2_s2, r_s2, e_s2 = ess_exponents(r["Sigp_E"], r["r"], dx, 3.0 * ell_a)
        z2_et1, r_et1, e_et1 = ess_exponents(r["Sp_Et"], r["taus"], 0.35 * tau_a, 3.5 * tau_a)
        z2_l1, r_l1, e_l1 = ess_exponents(r["Sp_L"], r["taus"], 0.35 * tau_a, 3.5 * tau_a)
        z2_l2, r_l2, e_l2 = ess_exponents(r["Sigp_L"], r["taus"], 0.35 * tau_a, 3.5 * tau_a)

        nem_metrics[name] = dict(
            u_rms=u_rms, N_def=r["N_def"], c_sw_mid=c_sw_mid, ge_rel=ge_rel, log10_rms=log10_rms,
            sE=sE, sL=sL, rat_LE_hi=rat_LE_hi, Ku=Ku, K1_E=K1_E, K2_E=K2_E, K1_Et=K1_Et, K1_L=K1_L, K2_L=K2_L,
            z6_s1=r_s1[5], z6_s2=r_s2[5], z6_et1=r_et1[5], z6_l1=r_l1[5], z6_l2=r_l2[5],
        )
        print(f"  {name:12s} | a={r['alpha']:.2f} mu={r['mu']:.2f} xi={r['xi']:.1f} chi={r['chi']:.3f} | u_rms={u_rms:.4f} N_def={r['N_def']:.0f} | c_sw={c_sw_mid:.3f} (rel={ge_rel:.3f}) | t={r['elapsed']:.1f}s")
        print(f"    Freq [1.5,5]/ta: E_E={sE:+.2f}, E_L={sL:+.2f}, <EL/EE>={rat_LE_hi:.3f}, log10RMS(EE vs th)={log10_rms:.3f}")
        print(f"    Kurtosis: K(u)={Ku:.2f} | K1_E={K1_E:.2f}, K2_E={K2_E:.2f} | K1_Et={K1_Et:.2f} | K1_L={K1_L:.2f}, K2_L={K2_L:.2f}")
        print(f"    ESS p=6: E1={r_s1[5]:.3f}+-{e_s1[5]:.3f}, E2={r_s2[5]:.3f}+-{e_s2[5]:.3f} | Et1={r_et1[5]:.3f}+-{e_et1[5]:.3f} | Lag1={r_l1[5]:.3f}+-{e_l1[5]:.3f}, Lag2={r_l2[5]:.3f}+-{e_l2[5]:.3f}")

    # -------------------------------------------------------------------------
    # STEP 3: Explicit Quantitative Assertions for ALL Key Claims
    # -------------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("[ASSERTIONS] Checking all theoretical & numerical claims...")
    print("=" * 84)

    # --- Active Nematic assertions ---
    nd0, nd05, nd25, nd1 = [nem_metrics[k] for k in ["nem_d_mu0", "nem_d_mu0.05", "nem_d_mu0.25", "nem_d_mu1.0"]]
    nh0, nh2, nhxi = [nem_metrics[k] for k in ["nem_h_mu0", "nem_h_mu2.0", "nem_h_xi07"]]

    # 1. Exact wet-Stokes sweeping law Gamma_E(k) = sqrt(G0^2 + (0.5 u_rms k)^2) & E_E(omega) ~ omega^-4
    assert nd0["ge_rel"] < 0.20 and nh0["ge_rel"] < 0.15, "Wet Stokes Gamma_E(k) sweeping mismatch"
    assert abs(nd0["c_sw_mid"] - 0.50) < 0.08 and abs(nh0["c_sw_mid"] - 0.50) < 0.08, "Sweeping constant != 0.5"
    assert nd0["log10_rms"] < 0.25 and nh0["log10_rms"] < 0.25, "Zero-param sweeping E_E(omega) mismatch"
    assert -5.0 < nd0["sE"] < -3.7 and -5.0 < nh0["sE"] < -3.8, "Wet Stokes E_E(omega) not near -4"
    # 2. Sweeping-free E_L(omega) is steeper and lower-amplitude than E_E(omega) at mu=0
    assert nd0["sL"] < nd0["sE"] - 0.8 and nh0["sL"] < nh0["sE"] - 0.8, "E_L not steeper than E_E at mu=0"
    assert nd0["rat_LE_hi"] < 0.50 and nh0["rat_LE_hi"] < 0.45, "E_L/E_E ratio not suppressed at mu=0"
    # 3. Wet Stokes Lagrangian 1st-diff is monofractal, whereas Eulerian temporal 1st-diff is anomalous
    assert nd0["z6_l1"] > 2.95 and nh0["z6_l1"] > 2.95, "Wet Stokes Lag 1st-diff should be monofractal"
    assert nd0["z6_et1"] < 2.90 and nh0["z6_et1"] < 2.92, "Wet Stokes Eul-temp 1st-diff should be anomalous"
    # 4. Substrate friction monotonically amplifies ALL kurtoses (dilute) & restores Lagrangian multiscaling
    assert nd0["K1_E"] < nd05["K1_E"] < nd25["K1_E"] < nd1["K1_E"], "Dilute spatial K1_E must increase with mu"
    assert nd0["K1_Et"] < nd05["K1_Et"] < nd25["K1_Et"] < nd1["K1_Et"], "Dilute Eul-temp K1_Et must increase with mu"
    assert nd0["K1_L"] < nd05["K1_L"] < nd25["K1_L"] < nd1["K1_L"], "Dilute Lag K1_L must increase with mu"
    assert nd0["K2_L"] < nd05["K2_L"] < nd25["K2_L"] < nd1["K2_L"], "Dilute Lag K2_L must increase with mu"
    assert nd0["Ku"] < nd25["Ku"] < nd1["Ku"] and nd1["Ku"] > 4.5, "Single-point K(u) must grow with mu"
    assert nd25["z6_l1"] < 2.86 and nd1["z6_l1"] < 2.86, "Friction must induce Lag 1st-diff multiscaling (dilute)"
    assert nd25["z6_s1"] < nd0["z6_s1"] - 0.10, "Friction must strengthen spatial 1st-diff multiscaling"
    # 5. Same friction-induced Lagrangian & Eulerian intermittency in dense (N=1) and flow-aligning (xi=0.7) regimes
    assert nh2["K1_L"] > nh0["K1_L"] + 1.0 and nh2["z6_l1"] < nh0["z6_l1"] - 0.05, "Dense friction must induce Lag intermittency"
    assert nhxi["K1_L"] > 4.2 and nhxi["z6_l1"] < 2.93, "Flow-aligning xi=0.7 must retain friction-induced Lag intermittency"
    # 6. Friction quenches sweeping so E_E and E_L converge at high mu
    assert abs(nd1["sE"] - nd1["sL"]) < abs(nd0["sE"] - nd0["sL"]), "E_E and E_L slopes must converge with friction"
    print("  [OK] All 14 Stokes-Brinkman active nematic assertions PASSED!")

    # --- Polar TTSH assertions ---
    t1, t4, t6, t6l1, t6mu5, tg06, tg20 = [
        ttsh_metrics[k] for k in ["ttsh_a-1", "ttsh_a-4", "ttsh_a-6", "ttsh_a-6_l1", "ttsh_a-6_mu5", "ttsh_g2_0.6", "ttsh_g2_2.0"]
    ]
    # 7. Activity transition across alpha_c ~ -5 (benchmark reproduction)
    assert t1["sl_k"] > 0.2 and t6["sl_k"] < -1.3, "TTSH E(k) must switch from positive to negative across alpha_c"
    assert abs(t1["K_E_04"] - 3.0) < 0.25 and t6["K_E_04"] > 3.8 and t6["K_E_min"] > 4.2, "TTSH spatial kurtosis transition failed"
    assert t6["z6_par"] < 2.65 and t6["z6_L"] < 1.65 and t6["z6_perp"] < 1.65, "TTSH Eulerian & Lagrangian multiscaling failed"
    assert t6["z6_et"] < 1.95 and t6["z6_C"] < 1.80, "TTSH Eulerian-temporal & co-moving multiscaling failed"
    # 8. Broken Galilean invariance / residual sweeping in TTSH
    assert abs(t6["sE"] - t6["sL"]) < 0.35, "TTSH lam=3.5 E_E and E_L must share residual-sweeping slope"
    assert abs(t6["sE"] - t6["sE_th"]) < 0.35 and abs(t6["sL"] - t6["sL_th"]) < 0.35, "TTSH E_E/E_L must match sweeping theory"
    assert 0.58 < t6["cent_rat"] < 0.92, "TTSH lam=3.5 centroid ratio must reflect |lam-1|/lam = 0.714"
    assert t6l1["cent_rat"] > 1.25 and abs(t6l1["sE"] - t6l1["sL"]) > 0.60, "Galilean control lam=1.0 must cleanly separate E_L from E_E"
    # 9. Opposite momentum-dissipation laws in TTSH
    assert abs(t6mu5["u_rms"] - t1["u_rms"]) / t1["u_rms"] < 0.05 and abs(t6mu5["K_E_04"] - 3.0) < 0.25, "TTSH linear friction mu=5 must match alpha=-1 and suppress intermittency"
    assert tg06["K_E_04"] < t6["K_E_04"] < tg20["K_E_04"], "TTSH hyperviscous Gamma2 must monotonically amplify intermittency via |alpha_tilde|"
    print("  [OK] All 10 Polar TTSH assertions PASSED!")

    total_time = time.perf_counter() - T_start
    print(f"\nALL PC-1653 VERIFICATION CHECKS PASSED! Total wall time: {total_time:.1f}s (< 300s limit).")
    assert total_time < 300.0, f"Exceeded 5-minute runtime limit: {total_time:.1f}s"


if __name__ == "__main__":
    main()
