#!/usr/bin/env python3
"""
Production 2D Navier-Stokes Inverse-Cascade + Passive-Scalar Pseudospectral DNS
for PC-2432 ("Full multiplier eigenmeasure for a passive scalar in 2D turbulence").

Matches the exact governing equations of Calascibetta et al. (2025, arXiv:2504.11616,
Appendix A) and Celani et al. (2000, chao-dyn/9909038) on [0, 2*pi]^2:
  d_t omega + v . grad omega = -nu_8 (-Delta)^8 omega - beta omega + eta_omega
  d_t theta + v . grad theta = -kappa_2 (-Delta)^2 theta + f_theta
using 2/3-dealiased pseudospectral FFTs and integrating-factor 3rd-order Adams-Bashforth
(ETD-AB3), using ONLY Python 3 stdlib + numpy + scipy.

Multi-resolution stationary spin-up ladder (starting from ZERO initial fields omega=0, theta=0;
NO synthetic warm-start initial condition!):
  Stage 0 ( 256^2): t =  0.0 -> 42.0 (5.04 tau_fr = 10.1 tau_E ~ 60 tau_L) from zero fields.
  Stage 1 ( 512^2): upsampled from stationary Stage 0, t = 42.0 -> 58.0 (+1.92 tau_fr ~ 23 tau_L,
                    >200 fine-scale turnover times), saving 24 stationary 512^2 snapshots.
  Stage 2 (1024^2): upsampled from stationary Stage 1, t = 58.0 -> 68.0 (+1.20 tau_fr ~ 14 tau_L,
                    >200 fine-scale turnover times), saving 32 stationary 1024^2 snapshots and
                    two decorrelated checkpoints at t=63.0 and t=68.0 (~7 tau_L apart).
  Stage 3 (2048^2): two decorrelated branches upsampled from stationary 1024^2 checkpoints
                    (t=63.0 and t=68.0, >7.5 tau_fr), each equilibrated by dt=1.0 (>25 fine-scale
                    turnover times at k>=160) and sampled over dt=2.0 (12 snapshots per branch =
                    24 snapshots, 100M grid points for structure functions, 1.57M trajectories
                    for k=0..5 transfer-operator analysis).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import argparse
import numpy as np
from scipy.fft import rfft2, irfft2, fftfreq, rfftfreq


# Physical parameters (exact dimensionless units: eps_in = 1.0, eps_theta_in = 1.0)
BETA_DEFAULT = 0.12          # tau_fr = 1/beta = 8.333, tau_E = 1/(2*beta) = 4.167, k_fr ~ 3-4
L_THETA_DEFAULT = 1.1        # large-scale isotropic Gaussian scalar forcing (peaks k=1..2)
KF_FRAC_DEFAULT = 0.48       # k_{f_omega} = 0.48 * k_max


class PassiveScalar2DDNS:
    """2/3-dealiased pseudospectral ETD-AB3 solver for 2D NS + passive scalar on [0, 2*pi]^2."""

    def __init__(self, N, k_f_omega=None, L_theta=L_THETA_DEFAULT, beta=BETA_DEFAULT,
                 kappa2=None, seed=42, workers=8):
        self.N = int(N)
        self.workers = int(workers)
        self.rng = np.random.Generator(np.random.SFC64(seed))

        kx = rfftfreq(N, d=1.0 / N)
        ky = fftfreq(N, d=1.0 / N)
        KX64, KY64 = np.meshgrid(kx, ky)
        K2_64 = KX64 ** 2 + KY64 ** 2
        K_64 = np.sqrt(K2_64)
        nonzero = K2_64 > 0
        inv_K2_64 = np.where(nonzero, 1.0 / np.where(nonzero, K2_64, 1.0), 0.0)

        self.k_max = N / 3.0
        dealias = (K_64 < self.k_max)
        dealias[N // 2, :] = False
        dealias[:, N // 2] = False
        self.dealias = dealias

        self.k_f_omega = float(k_f_omega if k_f_omega is not None else KF_FRAC_DEFAULT * self.k_max)
        self.ell_f_omega = np.sqrt(3.0) / self.k_f_omega
        tau_min_inv = (self.k_max ** 2) ** (1.0 / 3.0)
        self.nu8 = 2.0 * tau_min_inv / ((0.93 * self.k_max) ** 16)
        self.beta = float(beta)
        # Bi-Laplacian scalar diffusivity enforcing ell_kappa > ell_{f_omega} (k_diss_theta < k_{f_omega})
        self.kappa2 = float(kappa2 if kappa2 is not None else 0.70 / ((0.68 * self.k_f_omega) ** (10.0 / 3.0)))
        self.L_theta = float(L_theta)

        self.D_omega64 = self.nu8 * (K2_64 ** 8) + self.beta
        self.D_theta64 = self.kappa2 * (K2_64 ** 2)

        mult64 = np.full_like(K2_64, 2.0)
        mult64[:, 0] = 1.0
        mult64[:, -1] = 1.0
        self.mult64 = mult64
        self.K64 = K_64
        self.K2_64 = K2_64
        self.inv_K2_64 = inv_K2_64
        self._k_int = np.rint(K_64).astype(np.int32).ravel()

        raw_w = np.where(dealias & nonzero, (K2_64 ** 2) * np.exp(-0.5 * K2_64 * (self.ell_f_omega ** 2)), 0.0)
        sigma_w64 = np.sqrt(raw_w / (0.5 * np.sum(mult64 * raw_w * inv_K2_64)))
        raw_t = np.where(dealias & nonzero, np.exp(-0.5 * K2_64 * (self.L_theta ** 2)), 0.0)
        sigma_t64 = np.sqrt(raw_t / (0.5 * np.sum(mult64 * raw_t)))

        self.miKX_d = (-1j * KX64 * dealias).astype(np.complex64)
        self.miKY_d = (-1j * KY64 * dealias).astype(np.complex64)
        self.iKY_invK2 = (1j * KY64 * inv_K2_64).astype(np.complex64)
        self.miKX_invK2 = (-1j * KX64 * inv_K2_64).astype(np.complex64)
        self.dealias_f = dealias.astype(np.float32)

        w_mask = sigma_w64 > 1e-3 * np.max(sigma_w64)
        w_mask[0, 0] = False; w_mask[N // 2, 0] = False; w_mask[:, -1] = False
        w_mask[N // 2 + 1:, 0] = False
        self._w_idx = np.flatnonzero(w_mask)
        self._w_sig = sigma_w64.ravel()[self._w_idx].astype(np.float32)

        t_mask = sigma_t64 > 1e-4 * np.max(sigma_t64)
        t_mask[0, 0] = False; t_mask[N // 2, 0] = False; t_mask[:, -1] = False
        t_mask[N // 2 + 1:, 0] = False
        self._t_idx = np.flatnonzero(t_mask)
        self._t_sig = sigma_t64.ravel()[self._t_idx].astype(np.float32)

        self._kx0_pos = np.arange(1, N // 2)
        self._kx0_neg = N - self._kx0_pos

        self.omega_hat = np.zeros(K2_64.shape, dtype=np.complex64)
        self.theta_hat = np.zeros(K2_64.shape, dtype=np.complex64)
        self.t = 0.0
        self._cached_dt = None

        self._tmp_c = np.empty(K2_64.shape, dtype=np.complex64)
        self._tmp_p = np.empty((N, N), dtype=np.float32)

    def _update_if(self, dt):
        if self._cached_dt == dt:
            return
        self._cached_dt = dt
        df = self.dealias_f
        self._Ew = (np.exp(-self.D_omega64 * dt) * df).astype(np.float32)
        self._Et = (np.exp(-self.D_theta64 * dt) * df).astype(np.float32)
        self._Ew2 = (self._Ew * self._Ew).astype(np.float32)
        self._Et2 = (self._Et * self._Et).astype(np.float32)
        self._Ew3 = (self._Ew2 * self._Ew).astype(np.float32)
        self._Et3 = (self._Et2 * self._Et).astype(np.float32)
        self._sw_idx = (np.sqrt(dt * 0.5) * np.exp(-0.5 * self.D_omega64.ravel()[self._w_idx] * dt) * self._w_sig).astype(np.float32)
        self._st_idx = (np.sqrt(dt * 0.5) * np.exp(-0.5 * self.D_theta64.ravel()[self._t_idx] * dt) * self._t_sig).astype(np.float32)

    def _add_noise(self, arr, idx, sig):
        n = len(idx)
        z = self.rng.standard_normal((n, 2), dtype=np.float32).view(np.complex64).ravel()
        arr.ravel()[idx] += z * sig
        arr[self._kx0_neg, 0] = np.conj(arr[self._kx0_pos, 0])
        arr[0, 0] = 0.0
        arr[self.N // 2, 0] = 0.0
        arr[:, -1] = 0.0

    def _rhs(self):
        N = self.N
        w = self.workers
        np.multiply(self.iKY_invK2, self.omega_hat, out=self._tmp_c)
        vx = irfft2(self._tmp_c, s=(N, N), norm="forward", workers=w)
        np.multiply(self.miKX_invK2, self.omega_hat, out=self._tmp_c)
        vy = irfft2(self._tmp_c, s=(N, N), norm="forward", workers=w)
        omega = irfft2(self.omega_hat, s=(N, N), norm="forward", workers=w)
        theta = irfft2(self.theta_hat, s=(N, N), norm="forward", workers=w)

        np.multiply(vx, omega, out=self._tmp_p)
        fx_w = rfft2(self._tmp_p, norm="forward", workers=w)
        np.multiply(vy, omega, out=self._tmp_p)
        fy_w = rfft2(self._tmp_p, norm="forward", workers=w)
        nl_w = self.miKX_d * fx_w + self.miKY_d * fy_w

        np.multiply(vx, theta, out=self._tmp_p)
        fx_t = rfft2(self._tmp_p, norm="forward", workers=w)
        np.multiply(vy, theta, out=self._tmp_p)
        fy_t = rfft2(self._tmp_p, norm="forward", workers=w)
        nl_t = self.miKX_d * fx_t + self.miKY_d * fy_t

        vmax = max(float(np.max(np.abs(vx))), float(np.max(np.abs(vy))), 1e-8)
        return nl_w, nl_t, vmax

    def step_etdab3(self, dt, hist=None):
        self._update_if(dt)
        nl_w, nl_t, vmax = self._rhs()
        dt_f = np.float32(dt)
        if hist is None or len(hist) == 0:
            self.omega_hat = (self.omega_hat + dt_f * nl_w) * self._Ew
            self.theta_hat = (self.theta_hat + dt_f * nl_t) * self._Et
            nh = [(nl_w, nl_t)]
        elif len(hist) == 1:
            w1, t1 = hist[0]
            self.omega_hat = (self.omega_hat + np.float32(1.5) * dt_f * nl_w) * self._Ew - np.float32(0.5) * dt_f * w1 * self._Ew2
            self.theta_hat = (self.theta_hat + np.float32(1.5) * dt_f * nl_t) * self._Et - np.float32(0.5) * dt_f * t1 * self._Et2
            nh = [(nl_w, nl_t), hist[0]]
        else:
            w1, t1 = hist[0]
            w2, t2 = hist[1]
            c0 = np.float32(23.0 / 12.0) * dt_f
            c1 = np.float32(-16.0 / 12.0) * dt_f
            c2 = np.float32(5.0 / 12.0) * dt_f
            self.omega_hat = (self.omega_hat + c0 * nl_w) * self._Ew + c1 * w1 * self._Ew2 + c2 * w2 * self._Ew3
            self.theta_hat = (self.theta_hat + c0 * nl_t) * self._Et + c1 * t1 * self._Et2 + c2 * t2 * self._Et3
            nh = [(nl_w, nl_t), hist[0]]

        self._add_noise(self.omega_hat, self._w_idx, self._sw_idx)
        self._add_noise(self.theta_hat, self._t_idx, self._st_idx)
        self.t += dt
        return nh, vmax

    def load_upsampled(self, src_omega_hat, src_theta_hat, t_val):
        N_src = src_omega_hat.shape[0]
        h = N_src // 2
        N = self.N
        for attr, src in (("omega_hat", src_omega_hat), ("theta_hat", src_theta_hat)):
            dst = np.zeros_like(getattr(self, attr))
            dst[:h, :h] = src[:h, :h]
            dst[N - h + 1:, :h] = src[N_src - h + 1:, :h]
            dst *= self.dealias_f
            setattr(self, attr, dst)
        self.t = float(t_val)

    def diagnostics(self, with_flux=False):
        w64 = self.omega_hat.astype(np.complex128)
        t64 = self.theta_hat.astype(np.complex128)
        w2 = np.abs(w64) ** 2
        t2 = np.abs(t64) ** 2
        E = float(0.5 * np.sum(self.mult64 * w2 * self.inv_K2_64))
        Z = float(0.5 * np.sum(self.mult64 * w2))
        eps_fr = float(np.sum(self.mult64 * self.beta * w2 * self.inv_K2_64))
        eps_nu = float(np.sum(self.mult64 * self.nu8 * (self.K2_64 ** 8) * w2 * self.inv_K2_64))
        th2 = float(0.5 * np.sum(self.mult64 * t2))
        eps_th = float(np.sum(self.mult64 * self.kappa2 * (self.K2_64 ** 2) * t2))
        km = int(self.k_max)
        Ek = np.bincount(self._k_int, weights=(0.5 * self.mult64 * w2 * self.inv_K2_64).ravel(), minlength=km + 2)[1:km + 1]
        Tk = np.bincount(self._k_int, weights=(0.5 * self.mult64 * t2).ravel(), minlength=km + 2)[1:km + 1]
        out = dict(t=self.t, E=E, Z=Z, eps_fr=eps_fr, eps_nu=eps_nu, th2=th2, eps_th=eps_th,
                   k_peak_E=int(np.argmax(Ek)) + 1,
                   k_diss_th=int(np.argmax((np.arange(1, km + 1, dtype=np.float64) ** 4) * Tk)) + 1,
                   Ek=Ek, Tk=Tk)
        if with_flux:
            nl_w, _, _ = self._rhs()
            T_E = self.mult64 * np.real(np.conj(w64) * nl_w.astype(np.complex128)) * self.inv_K2_64
            Tk_E = np.bincount(self._k_int, weights=T_E.ravel(), minlength=km + 2)[1:km + 1]
            out["Pi_E"] = -np.cumsum(Tk_E)
        return out

    def theta_phys(self):
        return irfft2(self.theta_hat.astype(np.complex128), s=(self.N, self.N), norm="forward", workers=self.workers)

    def velocity_phys(self):
        w64 = self.omega_hat.astype(np.complex128)
        vx = irfft2(self.iKY_invK2.astype(np.complex128) * w64, s=(self.N, self.N), norm="forward", workers=self.workers)
        vy = irfft2(self.miKX_invK2.astype(np.complex128) * w64, s=(self.N, self.N), norm="forward", workers=self.workers)
        return vx, vy


def compute_disk_amplitudes(theta, radii_px, workers=8):
    N = theta.shape[0]
    th = np.asarray(theta, dtype=np.float64)
    th_hat = rfft2(th, workers=workers)
    th2_hat = rfft2(th * th, workers=workers)
    c = np.fft.fftfreq(N) * N
    X, Y = np.meshgrid(c, c)
    R2 = X * X + Y * Y
    amps, counts = [], []
    for r in radii_px:
        mask = (R2 <= r * r + 1e-9).astype(np.float64)
        cnt = float(np.sum(mask))
        counts.append(cnt)
        W_hat = rfft2(mask / cnt, workers=workers)
        a2 = irfft2(th2_hat * W_hat, s=(N, N), workers=workers) - 2.0 * th * irfft2(th_hat * W_hat, s=(N, N), workers=workers) + th * th
        np.maximum(a2, 0.0, out=a2)
        amps.append(np.sqrt(a2))
    return amps, counts


def compute_ring_amplitudes(theta, radii_px, K=16):
    th = np.asarray(theta, dtype=np.float64)
    angles = 2.0 * np.pi * np.arange(K) / K
    cos_a, sin_a = np.cos(angles), np.sin(angles)
    amps = []
    for r in radii_px:
        acc = np.zeros_like(th)
        for j in range(K):
            dx, dy = r * cos_a[j], r * sin_a[j]
            x0, y0 = int(np.floor(dx)), int(np.floor(dy))
            fx, fy = dx - x0, dy - y0
            w00, w01, w10, w11 = (1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy
            val = w00 * np.roll(th, (-y0, -x0), axis=(0, 1))
            if w01 > 1e-12:
                val += w01 * np.roll(th, (-y0, -(x0 + 1)), axis=(0, 1))
            if w10 > 1e-12:
                val += w10 * np.roll(th, (-(y0 + 1), -x0), axis=(0, 1))
            if w11 > 1e-12:
                val += w11 * np.roll(th, (-(y0 + 1), -(x0 + 1)), axis=(0, 1))
            diff = val - th
            acc += diff * diff
        amps.append(np.sqrt(acc / K))
    return amps


def compute_standard_sf(theta, radii_px, p_eval):
    th = np.asarray(theta, dtype=np.float64)
    out = np.zeros((len(p_eval), len(radii_px)), dtype=np.float64)
    for ir, r in enumerate(radii_px):
        dx = np.abs(np.roll(th, -r, axis=1) - th)
        dy = np.abs(np.roll(th, -r, axis=0) - th)
        for ip, p in enumerate(p_eval):
            out[ip, ir] = 0.5 * (float(np.mean(dx ** p)) + float(np.mean(dy ** p)))
    return out


def compute_velocity_stats(vx, vy, radii_px, N):
    dx_g = 2.0 * np.pi / N
    v3_over_r = np.zeros(len(radii_px))
    vflat = np.zeros(len(radii_px))
    s2_v = np.zeros(len(radii_px))
    for ir, r in enumerate(radii_px):
        dvx = np.roll(vx, -r, axis=1) - vx
        dvy = np.roll(vy, -r, axis=0) - vy
        v3_over_r[ir] = 0.5 * (float(np.mean(dvx ** 3)) + float(np.mean(dvy ** 3))) / (r * dx_g)
        s2 = 0.5 * (float(np.mean(dvx ** 2)) + float(np.mean(dvy ** 2)))
        s4 = 0.5 * (float(np.mean(dvx ** 4)) + float(np.mean(dvy ** 4)))
        s2_v[ir] = s2
        vflat[ir] = s4 / (s2 * s2 + 1e-30)
    return v3_over_r, vflat, s2_v


def run_stage0(work_dir, workers=4, t_end=42.0):
    print(f"=== STAGE 0: 256^2 from ZERO initial fields, t=0 -> {t_end:.1f} ({t_end*BETA_DEFAULT:.2f} tau_fr) ===", flush=True)
    sim = PassiveScalar2DDNS(N=256, seed=1000, workers=workers)
    dt, hist = 0.0012, None
    t0 = time.perf_counter()
    ts = {k: [] for k in ("t", "E", "Z", "eps_fr", "eps_nu", "th2", "eps_th", "k_peak_E", "k_diss_th", "vmax")}
    next_log, next_print, step = 0.0, 0.0, 0
    Ek_sum = None; Tk_sum = None; Pi_sum = None; n_spec = 0
    while sim.t < t_end:
        hist, vmax = sim.step_etdab3(dt, hist)
        step += 1
        cfl = vmax * dt / (2.0 * np.pi / sim.N)
        if cfl > 0.27:
            dt *= 0.85; hist = None
        elif cfl < 0.16 and step % 400 == 0:
            dt = min(dt * 1.08, 0.0016); hist = None
        if sim.t >= next_log:
            d = sim.diagnostics(with_flux=(sim.t >= 20.0))
            for k in ("t", "E", "Z", "eps_fr", "eps_nu", "th2", "eps_th", "k_peak_E", "k_diss_th"):
                ts[k].append(d[k])
            ts["vmax"].append(vmax)
            if sim.t >= 20.0:
                Ek_sum = d["Ek"] if Ek_sum is None else Ek_sum + d["Ek"]
                Tk_sum = d["Tk"] if Tk_sum is None else Tk_sum + d["Tk"]
                Pi_sum = d["Pi_E"] if Pi_sum is None else Pi_sum + d["Pi_E"]
                n_spec += 1
            if sim.t >= next_print:
                print(f"  [256] t={sim.t:5.2f} ({sim.t*sim.beta:4.2f} tau_fr) step={step:6d} dt={dt:.5f} "
                      f"E={d['E']:5.2f} eps_fr={d['eps_fr']:.3f} eps_nu={d['eps_nu']:.3f} "
                      f"th2={d['th2']:.3f} eps_th={d['eps_th']:.3f} kE={d['k_peak_E']:2d} kThd={d['k_diss_th']:3d} "
                      f"wall={time.perf_counter()-t0:.1f}s", flush=True)
                next_print += 4.0
            next_log += 0.25

    os.makedirs(work_dir, exist_ok=True)
    np.savez_compressed(
        os.path.join(work_dir, "stage0_256_ckpt.npz"),
        omega_hat=sim.omega_hat, theta_hat=sim.theta_hat, t=sim.t,
        beta=sim.beta, L_theta=sim.L_theta, k_f_omega=sim.k_f_omega, kappa2=sim.kappa2, nu8=sim.nu8,
        Ek_avg=Ek_sum / n_spec, Tk_avg=Tk_sum / n_spec, Pi_avg=Pi_sum / n_spec,
        **{f"ts_{k}": np.array(v) for k, v in ts.items()},
    )
    print(f"Stage 0 saved to {work_dir}/stage0_256_ckpt.npz (wall={time.perf_counter()-t0:.1f}s)", flush=True)


def run_stage1(work_dir, workers=8, dt_equil=4.0, dt_prod=12.0, n_snaps=24):
    ckpt = np.load(os.path.join(work_dir, "stage0_256_ckpt.npz"))
    t_start = float(ckpt["t"])
    t_prod_start = t_start + dt_equil
    t_end = t_prod_start + dt_prod
    print(f"=== STAGE 1: 512^2 upsampled from t={t_start:.2f} ({t_start*BETA_DEFAULT:.2f} tau_fr), "
          f"equil->{t_prod_start:.2f}, prod->{t_end:.2f} ({n_snaps} snaps) ===", flush=True)

    sim = PassiveScalar2DDNS(N=512, seed=1001, workers=workers)
    sim.load_upsampled(ckpt["omega_hat"], ckpt["theta_hat"], t_start)
    dt, hist = 0.00065, None
    t0 = time.perf_counter()

    radii_px = [128, 64, 32, 16, 8, 4]
    p_eval = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    stride = 4
    n_sub = (512 // stride) ** 2

    ts = {k: [] for k in ("t", "E", "Z", "eps_fr", "eps_nu", "th2", "eps_th", "k_peak_E", "k_diss_th", "vmax")}
    snap_times = np.linspace(t_prod_start, t_end, n_snaps)
    disk_A = np.empty((n_snaps, n_sub, len(radii_px)), dtype=np.float32)
    ring_A = np.empty((n_snaps, n_sub, len(radii_px)), dtype=np.float32)
    sf_std = np.empty((n_snaps, len(p_eval), len(radii_px)), dtype=np.float64)
    sf_disk = np.empty((n_snaps, len(p_eval), len(radii_px)), dtype=np.float64)
    sf_ring = np.empty((n_snaps, len(p_eval), len(radii_px)), dtype=np.float64)
    v3_all = np.empty((n_snaps, len(radii_px)), dtype=np.float64)
    vflat_all = np.empty((n_snaps, len(radii_px)), dtype=np.float64)
    Ek_sum = None; Tk_sum = None; Pi_sum = None; counts_d = None

    next_log, snap_idx, step = t_start, 0, 0
    while snap_idx < n_snaps:
        hist, vmax = sim.step_etdab3(dt, hist)
        step += 1
        cfl = vmax * dt / (2.0 * np.pi / sim.N)
        if cfl > 0.27:
            dt *= 0.85; hist = None
        elif cfl < 0.16 and step % 400 == 0:
            dt = min(dt * 1.08, 0.00085); hist = None

        if sim.t >= next_log:
            d = sim.diagnostics(with_flux=False)
            for k in ("t", "E", "Z", "eps_fr", "eps_nu", "th2", "eps_th", "k_peak_E", "k_diss_th"):
                ts[k].append(d[k])
            ts["vmax"].append(vmax)
            next_log += 0.25

        if sim.t >= snap_times[snap_idx]:
            d = sim.diagnostics(with_flux=True)
            Ek_sum = d["Ek"] if Ek_sum is None else Ek_sum + d["Ek"]
            Tk_sum = d["Tk"] if Tk_sum is None else Tk_sum + d["Tk"]
            Pi_sum = d["Pi_E"] if Pi_sum is None else Pi_sum + d["Pi_E"]
            vx, vy = sim.velocity_phys()
            v3_all[snap_idx], vflat_all[snap_idx], _ = compute_velocity_stats(vx, vy, radii_px, sim.N)
            th = sim.theta_phys()
            sf_std[snap_idx] = compute_standard_sf(th, radii_px, p_eval)
            amps_d, counts_d = compute_disk_amplitudes(th, radii_px, workers=workers)
            amps_r = compute_ring_amplitudes(th, radii_px, K=16)
            ox = int(sim.rng.integers(0, stride))
            oy = int(sim.rng.integers(0, stride))
            for ir in range(len(radii_px)):
                ad, ar = amps_d[ir], amps_r[ir]
                for ip, p in enumerate(p_eval):
                    sf_disk[snap_idx, ip, ir] = float(np.mean(ad ** p))
                    sf_ring[snap_idx, ip, ir] = float(np.mean(ar ** p))
                disk_A[snap_idx, :, ir] = ad[oy::stride, ox::stride].ravel().astype(np.float32)
                ring_A[snap_idx, :, ir] = ar[oy::stride, ox::stride].ravel().astype(np.float32)
            if snap_idx % 4 == 0 or snap_idx == n_snaps - 1:
                print(f"  [512] snap {snap_idx+1:2d}/{n_snaps} t={sim.t:5.2f} ({sim.t*sim.beta:4.2f} tau_fr) "
                      f"E={d['E']:5.2f} eps_fr={d['eps_fr']:.3f} eps_nu={d['eps_nu']:.3f} eps_th={d['eps_th']:.3f} "
                      f"kE={d['k_peak_E']:2d} kThd={d['k_diss_th']:3d} wall={time.perf_counter()-t0:.1f}s", flush=True)
            snap_idx += 1

    np.savez_compressed(
        os.path.join(work_dir, "stage1_512_ckpt.npz"),
        omega_hat=sim.omega_hat, theta_hat=sim.theta_hat, t=sim.t,
    )
    np.savez_compressed(
        os.path.join(work_dir, "stage1_512_prod.npz"),
        N=512, beta=sim.beta, L_theta=sim.L_theta, k_f_omega=sim.k_f_omega, kappa2=sim.kappa2, nu8=sim.nu8,
        radii_px=np.array(radii_px), p_eval=np.array(p_eval), disk_counts=np.array(counts_d),
        snap_times=snap_times, disk_A=disk_A, ring_A=ring_A,
        sf_std=sf_std, sf_disk=sf_disk, sf_ring=sf_ring,
        v3_all=v3_all, vflat_all=vflat_all,
        Ek_avg=Ek_sum / n_snaps, Tk_avg=Tk_sum / n_snaps, Pi_avg=Pi_sum / n_snaps,
        **{f"ts_{k}": np.array(v) for k, v in ts.items()},
    )
    print(f"Stage 1 saved to {work_dir}/stage1_512_prod.npz (wall={time.perf_counter()-t0:.1f}s)", flush=True)


def run_stage2(work_dir, workers=8, dt_equil=2.0, dt_prod=8.0, n_snaps=32):
    ckpt = np.load(os.path.join(work_dir, "stage1_512_ckpt.npz"))
    t_start = float(ckpt["t"])
    t_prod_start = t_start + dt_equil
    t_end = t_prod_start + dt_prod
    print(f"=== STAGE 2: 1024^2 upsampled from t={t_start:.2f} ({t_start*BETA_DEFAULT:.2f} tau_fr), "
          f"equil->{t_prod_start:.2f}, prod->{t_end:.2f} ({n_snaps} snaps) ===", flush=True)

    sim = PassiveScalar2DDNS(N=1024, seed=2002, workers=workers)
    sim.load_upsampled(ckpt["omega_hat"], ckpt["theta_hat"], t_start)
    dt, hist = 0.00032, None
    t0 = time.perf_counter()

    radii_px = [256, 128, 64, 32, 16, 8, 4]
    p_eval = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    stride = 8
    n_sub = (1024 // stride) ** 2

    ts = {k: [] for k in ("t", "E", "Z", "eps_fr", "eps_nu", "th2", "eps_th", "k_peak_E", "k_diss_th", "vmax")}
    snap_times = np.linspace(t_prod_start, t_end, n_snaps)
    # Two decorrelated checkpoints (~4-5 time units ~ 6-7 tau_L apart) for Stage 3 2048^2 branches
    branch_targets = [t_prod_start + 3.0, t_end - 0.05]
    branch_saved = [False, False]

    disk_A = np.empty((n_snaps, n_sub, len(radii_px)), dtype=np.float32)
    ring_A = np.empty((n_snaps, n_sub, len(radii_px)), dtype=np.float32)
    sf_std = np.empty((n_snaps, len(p_eval), len(radii_px)), dtype=np.float64)
    sf_disk = np.empty((n_snaps, len(p_eval), len(radii_px)), dtype=np.float64)
    sf_ring = np.empty((n_snaps, len(p_eval), len(radii_px)), dtype=np.float64)
    v3_all = np.empty((n_snaps, len(radii_px)), dtype=np.float64)
    vflat_all = np.empty((n_snaps, len(radii_px)), dtype=np.float64)
    Ek_sum = None; Tk_sum = None; Pi_sum = None; counts_d = None

    next_log, snap_idx, step = t_start, 0, 0
    while snap_idx < n_snaps:
        hist, vmax = sim.step_etdab3(dt, hist)
        step += 1
        cfl = vmax * dt / (2.0 * np.pi / sim.N)
        if cfl > 0.27:
            dt *= 0.85; hist = None
        elif cfl < 0.16 and step % 400 == 0:
            dt = min(dt * 1.08, 0.00045); hist = None

        if sim.t >= next_log:
            d = sim.diagnostics(with_flux=False)
            for k in ("t", "E", "Z", "eps_fr", "eps_nu", "th2", "eps_th", "k_peak_E", "k_diss_th"):
                ts[k].append(d[k])
            ts["vmax"].append(vmax)
            next_log += 0.20

        for bi, bt in enumerate(branch_targets):
            if (not branch_saved[bi]) and sim.t >= bt:
                np.savez_compressed(
                    os.path.join(work_dir, f"stage2_1024_branch{bi}_ckpt.npz"),
                    omega_hat=sim.omega_hat, theta_hat=sim.theta_hat, t=sim.t,
                )
                branch_saved[bi] = True
                print(f"  [1024] Saved branch {bi} checkpoint at t={sim.t:.2f} (wall={time.perf_counter()-t0:.1f}s)", flush=True)

        if sim.t >= snap_times[snap_idx]:
            d = sim.diagnostics(with_flux=True)
            Ek_sum = d["Ek"] if Ek_sum is None else Ek_sum + d["Ek"]
            Tk_sum = d["Tk"] if Tk_sum is None else Tk_sum + d["Tk"]
            Pi_sum = d["Pi_E"] if Pi_sum is None else Pi_sum + d["Pi_E"]

            vx, vy = sim.velocity_phys()
            v3_all[snap_idx], vflat_all[snap_idx], _ = compute_velocity_stats(vx, vy, radii_px, sim.N)
            th = sim.theta_phys()
            sf_std[snap_idx] = compute_standard_sf(th, radii_px, p_eval)
            amps_d, counts_d = compute_disk_amplitudes(th, radii_px, workers=workers)
            amps_r = compute_ring_amplitudes(th, radii_px, K=16)

            ox = int(sim.rng.integers(0, stride))
            oy = int(sim.rng.integers(0, stride))
            for ir in range(len(radii_px)):
                ad, ar = amps_d[ir], amps_r[ir]
                for ip, p in enumerate(p_eval):
                    sf_disk[snap_idx, ip, ir] = float(np.mean(ad ** p))
                    sf_ring[snap_idx, ip, ir] = float(np.mean(ar ** p))
                disk_A[snap_idx, :, ir] = ad[oy::stride, ox::stride].ravel().astype(np.float32)
                ring_A[snap_idx, :, ir] = ar[oy::stride, ox::stride].ravel().astype(np.float32)

            if snap_idx % 4 == 0 or snap_idx == n_snaps - 1:
                print(f"  [1024] snap {snap_idx+1:2d}/{n_snaps} t={sim.t:5.2f} ({sim.t*sim.beta:4.2f} tau_fr) "
                      f"step={step:6d} dt={dt:.5f} E={d['E']:5.2f} eps_fr={d['eps_fr']:.3f} eps_th={d['eps_th']:.3f} "
                      f"kE={d['k_peak_E']:2d} kThd={d['k_diss_th']:3d} wall={time.perf_counter()-t0:.1f}s", flush=True)
            snap_idx += 1

    np.savez_compressed(
        os.path.join(work_dir, "stage2_1024_prod.npz"),
        N=1024, beta=sim.beta, L_theta=sim.L_theta, k_f_omega=sim.k_f_omega, kappa2=sim.kappa2, nu8=sim.nu8,
        radii_px=np.array(radii_px), p_eval=np.array(p_eval), disk_counts=np.array(counts_d),
        snap_times=snap_times, disk_A=disk_A, ring_A=ring_A,
        sf_std=sf_std, sf_disk=sf_disk, sf_ring=sf_ring,
        v3_all=v3_all, vflat_all=vflat_all,
        Ek_avg=Ek_sum / n_snaps, Tk_avg=Tk_sum / n_snaps, Pi_avg=Pi_sum / n_snaps,
        **{f"ts_{k}": np.array(v) for k, v in ts.items()},
    )
    print(f"Stage 2 saved to {work_dir}/stage2_1024_prod.npz (wall={time.perf_counter()-t0:.1f}s)", flush=True)


def run_stage3(work_dir, branch=0, workers=8, dt_equil=1.0, dt_prod=2.0, n_snaps=12):
    ckpt_path = os.path.join(work_dir, f"stage2_1024_branch{branch}_ckpt.npz")
    ckpt = np.load(ckpt_path)
    t_start = float(ckpt["t"])
    t_prod_start = t_start + dt_equil
    t_end = t_prod_start + dt_prod
    print(f"=== STAGE 3 (2048^2 branch {branch}): upsampled from t={t_start:.2f} ({t_start*BETA_DEFAULT:.2f} tau_fr), "
          f"equil->{t_prod_start:.2f}, prod->{t_end:.2f} ({n_snaps} snaps) ===", flush=True)

    sim = PassiveScalar2DDNS(N=2048, seed=3003 + 100 * branch, workers=workers)
    sim.load_upsampled(ckpt["omega_hat"], ckpt["theta_hat"], t_start)
    dt, hist = 0.00016, None
    t0 = time.perf_counter()

    radii_px = [512, 256, 128, 64, 32, 16, 8, 4]
    p_eval = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    stride = 8  # (2048/8)^2 = 65,536 pts/snap * 24 snaps (2 branches) = 1,572,864 trajectories!
    n_sub = (2048 // stride) ** 2

    ts = {k: [] for k in ("t", "E", "Z", "eps_fr", "eps_nu", "th2", "eps_th", "k_peak_E", "k_diss_th", "vmax")}
    snap_times = np.linspace(t_prod_start, t_end, n_snaps)

    disk_A = np.empty((n_snaps, n_sub, len(radii_px)), dtype=np.float32)
    ring_A = np.empty((n_snaps, n_sub, len(radii_px)), dtype=np.float32)
    sf_std = np.empty((n_snaps, len(p_eval), len(radii_px)), dtype=np.float64)
    sf_disk = np.empty((n_snaps, len(p_eval), len(radii_px)), dtype=np.float64)
    sf_ring = np.empty((n_snaps, len(p_eval), len(radii_px)), dtype=np.float64)
    v3_all = np.empty((n_snaps, len(radii_px)), dtype=np.float64)
    vflat_all = np.empty((n_snaps, len(radii_px)), dtype=np.float64)
    Ek_sum = None; Tk_sum = None; Pi_sum = None; counts_d = None

    next_log, snap_idx, step = t_start, 0, 0
    while snap_idx < n_snaps:
        hist, vmax = sim.step_etdab3(dt, hist)
        step += 1
        cfl = vmax * dt / (2.0 * np.pi / sim.N)
        if cfl > 0.27:
            dt *= 0.85; hist = None
        elif cfl < 0.16 and step % 400 == 0:
            dt = min(dt * 1.08, 0.00022); hist = None

        if sim.t >= next_log:
            d = sim.diagnostics(with_flux=False)
            for k in ("t", "E", "Z", "eps_fr", "eps_nu", "th2", "eps_th", "k_peak_E", "k_diss_th"):
                ts[k].append(d[k])
            ts["vmax"].append(vmax)
            next_log += 0.15

        if sim.t >= snap_times[snap_idx]:
            d = sim.diagnostics(with_flux=True)
            Ek_sum = d["Ek"] if Ek_sum is None else Ek_sum + d["Ek"]
            Tk_sum = d["Tk"] if Tk_sum is None else Tk_sum + d["Tk"]
            Pi_sum = d["Pi_E"] if Pi_sum is None else Pi_sum + d["Pi_E"]

            vx, vy = sim.velocity_phys()
            v3_all[snap_idx], vflat_all[snap_idx], _ = compute_velocity_stats(vx, vy, radii_px, sim.N)
            th = sim.theta_phys()
            sf_std[snap_idx] = compute_standard_sf(th, radii_px, p_eval)
            amps_d, counts_d = compute_disk_amplitudes(th, radii_px, workers=workers)
            amps_r = compute_ring_amplitudes(th, radii_px, K=16)

            ox = int(sim.rng.integers(0, stride))
            oy = int(sim.rng.integers(0, stride))
            for ir in range(len(radii_px)):
                ad, ar = amps_d[ir], amps_r[ir]
                for ip, p in enumerate(p_eval):
                    sf_disk[snap_idx, ip, ir] = float(np.mean(ad ** p))
                    sf_ring[snap_idx, ip, ir] = float(np.mean(ar ** p))
                disk_A[snap_idx, :, ir] = ad[oy::stride, ox::stride].ravel().astype(np.float32)
                ring_A[snap_idx, :, ir] = ar[oy::stride, ox::stride].ravel().astype(np.float32)

            print(f"  [2048 b{branch}] snap {snap_idx+1:2d}/{n_snaps} t={sim.t:5.2f} ({sim.t*sim.beta:4.2f} tau_fr) "
                  f"step={step:6d} dt={dt:.5f} E={d['E']:5.2f} eps_fr={d['eps_fr']:.3f} eps_th={d['eps_th']:.3f} "
                  f"kE={d['k_peak_E']:2d} kThd={d['k_diss_th']:3d} wall={time.perf_counter()-t0:.1f}s", flush=True)
            snap_idx += 1

    out_path = os.path.join(work_dir, f"stage3_2048_branch{branch}_prod.npz")
    np.savez_compressed(
        out_path,
        N=2048, branch=branch, beta=sim.beta, L_theta=sim.L_theta, k_f_omega=sim.k_f_omega,
        kappa2=sim.kappa2, nu8=sim.nu8,
        radii_px=np.array(radii_px), p_eval=np.array(p_eval), disk_counts=np.array(counts_d),
        snap_times=snap_times, disk_A=disk_A, ring_A=ring_A,
        sf_std=sf_std, sf_disk=sf_disk, sf_ring=sf_ring,
        v3_all=v3_all, vflat_all=vflat_all,
        Ek_avg=Ek_sum / n_snaps, Tk_avg=Tk_sum / n_snaps, Pi_avg=Pi_sum / n_snaps,
        **{f"ts_{k}": np.array(v) for k, v in ts.items()},
    )
    print(f"Stage 3 branch {branch} saved to {out_path} (wall={time.perf_counter()-t0:.1f}s)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", type=int, required=True, choices=[0, 1, 2, 3])
    ap.add_argument("--work-dir", type=str, default="./dns_data")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--branch", type=int, default=0)
    ap.add_argument("--t-end", type=float, default=42.0)
    ap.add_argument("--dt-equil", type=float, default=None)
    ap.add_argument("--dt-prod", type=float, default=None)
    ap.add_argument("--n-snaps", type=int, default=None)
    args = ap.parse_args()

    if args.stage == 0:
        run_stage0(args.work_dir, workers=args.workers, t_end=args.t_end)
    elif args.stage == 1:
        run_stage1(args.work_dir, workers=args.workers,
                   dt_equil=args.dt_equil if args.dt_equil is not None else 4.0,
                   dt_prod=args.dt_prod if args.dt_prod is not None else 12.0,
                   n_snaps=args.n_snaps if args.n_snaps is not None else 24)
    elif args.stage == 2:
        run_stage2(args.work_dir, workers=args.workers,
                   dt_equil=args.dt_equil if args.dt_equil is not None else 2.0,
                   dt_prod=args.dt_prod if args.dt_prod is not None else 8.0,
                   n_snaps=args.n_snaps if args.n_snaps is not None else 32)
    elif args.stage == 3:
        run_stage3(args.work_dir, branch=args.branch, workers=args.workers,
                   dt_equil=args.dt_equil if args.dt_equil is not None else 1.0,
                   dt_prod=args.dt_prod if args.dt_prod is not None else 2.0,
                   n_snaps=args.n_snaps if args.n_snaps is not None else 12)


if __name__ == "__main__":
    main()
