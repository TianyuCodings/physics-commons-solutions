#!/usr/bin/env python3
"""
Verification script for PC-005957 (PC-5957):
Minimum threshold pump power for bulk-mode Kerr frequency comb generation
in 2D topological ring-resonator lattices.

Reproduces:
  [PASS 1] Exact 261-ring AQH Hamiltonian, linear calibration (Flower Chip A1_C3R3
           vs Xu Chip R3D1_C3R3), and single-ring / single-eigenmode benchmarks.
  [PASS 2] Exact Theorem 1 (Universal Bendixson-Energy Lower Bound) identity and
           uncalibrated + Cal-A scaled single-site lower floors.
  [PASS 3] Uncalibrated baseline and multi-channel calibrated (Cal-A, Cal-B, Cal-C,
           Cal-D1, Cal-D2) 360x360 real-quadrature BdG thresholds (full from-scratch
           bisection) + calibration identifiability analysis against R3D1_C3R3.
  [PASS 4] Live 12-chip disorder ensemble (sigma_w = 0.25 J, seeds 25001-25012)
           across Cal-A (0.45 GHz), Cal-B (1.155 GHz), and Cal-D1 (2.00 GHz),
           certified via exact two-sided +/-1.5% 360x360 BdG brackets on every chip.
  [PASS 5] Full 180-ring x 64-mode 5 ns pulsed nonlinear cLLE verification:
           uncalibrated flat-top, realistic ramped pulse (Fig. S19b), disordered chip,
           and Cal-B effective-loss regime.
  [PASS 6] Complete empirical audit of Xu et al.'s Chip R3D1_C3R3 (Zenodo
           10.5281/zenodo.15492780, 51x9 = 459 OSA+ESA points) within its scanned
           window, explicitly documenting scan counts, session dates, power-step
           resolution, and device non-comparability with Flower et al.'s Chip A1_C3R3.

Dependencies: Python 3 standard library, numpy, scipy only (zero network calls).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import json
import time
import numpy as np
import scipy.linalg as la
from scipy.signal import find_peaks
from multiprocessing import Pool

# ---------------------------------------------------------------------------
# Physical constants & nominal 261-ring SiN AQH parameters
# (Flower et al. 2024 arXiv:2401.15547 & Xu et al. 2025 arXiv:2502.15671)
# ---------------------------------------------------------------------------
C_LIGHT = 2.99792458e8
HBAR = 1.054571817e-34
LAMBDA0 = 1548.0e-9
OMEGA0 = 2.0 * np.pi * C_LIGHT / LAMBDA0
F0_THZ = (C_LIGHT / LAMBDA0) * 1e-12
L_EFF = 174.0e-6            # m (12 um straights + 20 um Euler bends)
N0_REF = 2.00               # nominal SiN index in Flower et al. SI
NG_LUNA = 2.2241            # group index from LUNA broadband FSR = 774.7 GHz
GAMMA_WG = 1.08             # W^-1 m^-1 (n2=2.4e-19 m^2/W, A_eff=0.9e-12 m^2)
G_E_N0 = GAMMA_WG * C_LIGHT**2 / (N0_REF**2 * L_EFF)
G_E_NG = GAMMA_WG * C_LIGHT**2 / (NG_LUNA**2 * L_EFF)
J_GHZ = 25.0                # inter-ring coupling J/(2pi)
J_RAD = 2.0 * np.pi * J_GHZ * 1e9
D2_GHZ = 0.021              # anomalous dispersion D2/(2pi) from Fig. S3b
LAM_CRIT_GHZ = 0.40         # idealized 5 ns flat-top pulse growth rate (lambda_max/2pi)
LAM_CRIT_DIM = LAM_CRIT_GHZ / J_GHZ

# Exact 180-site-ring coordinates: odd-parity sites (i,j) in {1..19}^2
SITES = [(i, j) for i in range(1, 20) for j in range(1, 20) if (i + j) % 2 == 1]
SITE_IDX = {s: k for k, s in enumerate(SITES)}
N_SITES = len(SITES)
IDX_IN = SITE_IDX[(1, 2)]
IDX_OUT = SITE_IDX[(19, 2)]


def build_H_aqh(ccw=False, disorder=None):
    """Build exact dimensionless 180x180 AQH tight-binding Hamiltonian (units of J)."""
    H = np.zeros((N_SITES, N_SITES), dtype=np.complex128)
    phase = np.exp((1j if ccw else -1j) * np.pi / 4.0)
    n_links = 0
    for a in range(1, 10):
        for b in range(1, 10):
            n_links += 1
            x, y = 2 * a, 2 * b
            S = SITE_IDX[(x, y - 1)]
            E = SITE_IDX[(x + 1, y)]
            N_ = SITE_IDX[(x, y + 1)]
            W = SITE_IDX[(x - 1, y)]
            H[N_, S] -= 1.0
            H[S, N_] -= 1.0
            H[E, W] -= 1.0
            H[W, E] -= 1.0
            for u, v in [(S, E), (E, N_), (N_, W), (W, S)]:
                H[v, u] -= phase
                H[u, v] -= np.conj(phase)
    assert n_links == 81 and N_SITES == 180
    if disorder is not None:
        H += np.diag(disorder)
    return H


def solve_ss(H_d, Gamma_d, delta, kex_d, g_E, P_W, u_init=None, max_iter=45):
    """Newton-Raphson solver for exact nonlinear steady state of the 180-ring Kerr lattice."""
    f_in = np.sqrt(2.0 * kex_d * g_E * P_W) / J_RAD
    L = -1j * (H_d - delta * np.eye(N_SITES)) - np.diag(Gamma_d)
    rhs = np.zeros(N_SITES, dtype=np.complex128)
    rhs[IDX_IN] = -f_in
    u = np.linalg.solve(L, rhs) if u_init is None else u_init.copy()
    Lr, Li = L.real, L.imag
    x = np.concatenate([u.real, u.imag])
    err = 1e9
    for _ in range(max_iter):
        a, b = x[:N_SITES], x[N_SITES:]
        u = a + 1j * b
        u2 = a * a + b * b
        F = L @ u + 1j * u2 * u
        F[IDX_IN] += f_in
        Fv = np.concatenate([F.real, F.imag])
        err = float(np.linalg.norm(Fv))
        if err < 1e-11:
            return u, True
        Jmat = np.empty((2 * N_SITES, 2 * N_SITES))
        Jmat[:N_SITES, :N_SITES] = Lr + np.diag(-2 * a * b)
        Jmat[:N_SITES, N_SITES:] = -Li + np.diag(-(a * a + 3 * b * b))
        Jmat[N_SITES:, :N_SITES] = Li + np.diag(3 * a * a + b * b)
        Jmat[N_SITES:, N_SITES:] = Lr + np.diag(2 * a * b)
        dx = np.linalg.solve(Jmat, -Fv)
        step = 1.0
        while step >= 0.03125:
            xn = x + step * dx
            an, bn = xn[:N_SITES], xn[N_SITES:]
            un = an + 1j * bn
            Fn = L @ un + 1j * (an * an + bn * bn) * un
            Fn[IDX_IN] += f_in
            if float(np.linalg.norm(Fn)) < err or step <= 0.03125:
                x = xn
                break
            step *= 0.5
    return x[:N_SITES] + 1j * x[N_SITES:], (err < 1e-9)


MU_GRID = np.array([1, 2, 4, 6, 8, 11, 15, 20, 26, 33, 40])
D_MU_GRID = 0.5 * (D2_GHZ / J_GHZ) * (MU_GRID ** 2)


def bdg_exceeds(H_d, Gamma_d, delta, u, lam_thresh, hint=3):
    """Exact 360x360 real-quadrature BdG stability check (dgeev)."""
    u2 = np.abs(u) ** 2
    if np.max(u2 - Gamma_d) <= lam_thresh:
        return False, hint, float(np.max(u2 - Gamma_d))
    A0 = -1j * (H_d - delta * np.eye(N_SITES) - 2.0 * np.diag(u2)) - np.diag(Gamma_d)
    B = 1j * np.diag(u * u)
    M = np.empty((2 * N_SITES, 2 * N_SITES), dtype=np.float64)
    order = [hint] + [i for i in range(len(MU_GRID)) if i != hint]
    best_lam = -1e9
    best_i = hint
    for idx in order:
        A = A0 - 1j * D_MU_GRID[idx] * np.eye(N_SITES)
        ApB = A + B
        AmB = A - B
        M[:N_SITES, :N_SITES] = ApB.real
        M[:N_SITES, N_SITES:] = -AmB.imag
        M[N_SITES:, :N_SITES] = ApB.imag
        M[N_SITES:, N_SITES:] = AmB.real
        lam = float(np.max(la.eigvals(M, check_finite=False).real))
        if lam > best_lam:
            best_lam = lam
            best_i = idx
        if lam > lam_thresh:
            return True, idx, lam
    return False, best_i, best_lam


def bisect_bdg_worker(args):
    """Full from-scratch bisection of exact 360x360 BdG threshold."""
    label, ccw, sig_J, dis_seed, kin_ghz, kex_ghz, g_E, delta, lam_thresh, n_bis = args
    rng_d = np.random.default_rng(dis_seed)
    dis = rng_d.normal(0.0, sig_J, size=N_SITES) if sig_J > 0 else None
    H_d = build_H_aqh(ccw=ccw, disorder=dis)
    kin_d, kex_d = kin_ghz / J_GHZ, kex_ghz / J_GHZ
    Gamma_d = np.full(N_SITES, kin_d)
    Gamma_d[IDX_IN] += kex_d
    Gamma_d[IDX_OUT] += kex_d

    L = -1j * (H_d - delta * np.eye(N_SITES)) - np.diag(Gamma_d)
    rhs = np.zeros(N_SITES, dtype=np.complex128)
    rhs[IDX_IN] = -np.sqrt(2.0 * kex_d)
    u_unit = np.linalg.solve(L, rhs)
    T_drop_lin = float(2.0 * kex_d * np.abs(u_unit[IDX_OUT]) ** 2)
    P_lin_lb = float((J_RAD ** 2 / g_E) / np.max(np.abs(u_unit) ** 2 / (Gamma_d + lam_thresh)))

    P_lo = 0.0
    P_hi = max(1.0, 0.9 * P_lin_lb)
    u_lo = None
    u_hi = None
    hint = 4
    found = False
    for _ in range(18):
        u, ok = solve_ss(H_d, Gamma_d, delta, kex_d, g_E, P_hi, u_lo)
        if not ok:
            u, ok = solve_ss(H_d, Gamma_d, delta, kex_d, g_E, P_hi, None)
        if ok:
            ex, hint, _ = bdg_exceeds(H_d, Gamma_d, delta, u, lam_thresh, hint)
            if ex:
                found = True
                u_hi = u
                break
            u_lo = u
        P_lo = P_hi
        P_hi *= 1.50
        if P_hi > 800.0:
            break
    assert found and u_hi is not None, f"Failed to bracket threshold for {label}"
    for _ in range(n_bis):
        P_mid = 0.5 * (P_lo + P_hi)
        u, ok = solve_ss(H_d, Gamma_d, delta, kex_d, g_E, P_mid, u_lo)
        if not ok:
            u, ok = solve_ss(H_d, Gamma_d, delta, kex_d, g_E, P_mid, u_hi)
        if not ok:
            u, ok = solve_ss(H_d, Gamma_d, delta, kex_d, g_E, P_mid, None)
        ex, hint_m, _ = bdg_exceeds(H_d, Gamma_d, delta, u, lam_thresh, hint) if ok else (False, hint, -1.0)
        if ex:
            P_hi = P_mid
            u_hi = u
            hint = hint_m
        else:
            P_lo = P_mid
            if ok:
                u_lo = u
    u_th = u_hi
    u2 = np.abs(u_th) ** 2
    y_dim = float(np.sum(Gamma_d * u2) - Gamma_d[IDX_IN] * u2[IDX_IN])
    P_lb_nl = float(2.0 * (1.0 + kin_d / kex_d) * (J_RAD ** 2 / g_E) * y_dim)
    f_in = np.sqrt(2.0 * kex_d * g_E * P_hi) / J_RAD
    f_diss = float(4.0 * kex_d * kin_d * np.sum(u2) / (f_in ** 2))
    f_drop = float(4.0 * (kex_d ** 2) * u2[IDX_OUT] / (f_in ** 2))
    f_thru = float(np.abs(1.0 - 2.0 * kex_d * u_th[IDX_IN] / f_in) ** 2)
    b_frac = float(sum(u2[k] for k, (i, j) in enumerate(SITES) if i in (1, 19) or j in (1, 19)) / np.sum(u2))
    ipr_nl = float(np.sum(u2 ** 2) / (np.sum(u2) ** 2))
    ipr_lin = float(np.sum(np.abs(u_unit) ** 4) / (np.sum(np.abs(u_unit) ** 2) ** 2))
    return {
        "label": label, "delta": delta, "P_th": P_hi, "P_lb_nl": P_lb_nl,
        "tightness": P_lb_nl / P_hi, "mu_opt": int(MU_GRID[hint]),
        "T_drop_lin": T_drop_lin, "p_sum": f_diss + f_drop + f_thru,
        "b_frac": b_frac, "ipr_lin": ipr_lin, "ipr_nl": ipr_nl,
    }


def cert_bdg_worker(args):
    """Exact two-sided (+/-1.5%) BdG bracket certificate for a disordered realization.

    Continues the nonlinear steady state cleanly from low power up to P_lo = 0.985*P_cert
    and P_hi = 1.015*P_cert, proving:
      (1) exact steady-state power conservation (<1e-9) at both P_lo and P_hi;
      (2) at P_lo, max Re sigma(M_BdG(mu)) <= lam_crit across ALL 11 azimuthal modes;
      (3) at P_hi, exists mu with max Re sigma(M_BdG(mu)) > lam_crit;
      (4) Theorem 1 nonlinear lower bound holds at P_hi.
    This rigorously certifies P_th in (P_lo, P_hi] using only 2 full 360x360 BdG checks.
    """
    label, sig_J, dis_seed, kin_ghz, delta, P_cert = args
    rng_d = np.random.default_rng(dis_seed)
    dis = rng_d.normal(0.0, sig_J, size=N_SITES)
    H_d = build_H_aqh(ccw=False, disorder=dis)
    kin_d, kex_d = kin_ghz / J_GHZ, 30.0 / J_GHZ
    Gamma_d = np.full(N_SITES, kin_d)
    Gamma_d[IDX_IN] += kex_d
    Gamma_d[IDX_OUT] += kex_d

    P_lo = 0.985 * P_cert
    P_hi = 1.015 * P_cert
    # Smooth continuation in 4 tiny Newton steps (milliseconds, no BdG calls)
    u = None
    for frac in (0.35, 0.65, 0.85, 1.0):
        u_try, ok = solve_ss(H_d, Gamma_d, delta, kex_d, G_E_NG, frac * P_lo, u)
        if not ok:
            u_try, ok = solve_ss(H_d, Gamma_d, delta, kex_d, G_E_NG, frac * P_lo, None)
        assert ok, f"Continuation failed for {label} at frac={frac}"
        u = u_try
    u_lo = u
    ex_lo, hint, lam_lo = bdg_exceeds(H_d, Gamma_d, delta, u_lo, LAM_CRIT_DIM, hint=4)

    u_hi, ok_hi = solve_ss(H_d, Gamma_d, delta, kex_d, G_E_NG, P_hi, u_lo)
    if not ok_hi:
        u_hi, ok_hi = solve_ss(H_d, Gamma_d, delta, kex_d, G_E_NG, P_hi, None)
    assert ok_hi, f"Newton failed at P_hi for {label}"
    ex_hi, hint_hi, lam_hi = bdg_exceeds(H_d, Gamma_d, delta, u_hi, LAM_CRIT_DIM, hint=hint)

    assert (not ex_lo) and ex_hi, (
        f"Bracket certification failed for {label}: P_lo={P_lo:.2f}W (ex={ex_lo}, lam={lam_lo:.4f}), "
        f"P_hi={P_hi:.2f}W (ex={ex_hi}, lam={lam_hi:.4f}), thresh={LAM_CRIT_DIM:.4f}"
    )

    u2 = np.abs(u_hi) ** 2
    y_dim = float(np.sum(Gamma_d * u2) - Gamma_d[IDX_IN] * u2[IDX_IN])
    P_lb_nl = float(2.0 * (1.0 + kin_d / kex_d) * (J_RAD ** 2 / G_E_NG) * y_dim)
    f_in = np.sqrt(2.0 * kex_d * G_E_NG * P_hi) / J_RAD
    p_sum = float(
        4.0 * kex_d * kin_d * np.sum(u2) / (f_in ** 2)
        + 4.0 * (kex_d ** 2) * u2[IDX_OUT] / (f_in ** 2)
        + np.abs(1.0 - 2.0 * kex_d * u_hi[IDX_IN] / f_in) ** 2
    )
    assert abs(p_sum - 1.0) < 1e-9 and P_lb_nl <= P_hi * 1.005
    return {"label": label, "P_th": P_cert, "P_lo": P_lo, "P_hi": P_hi, "p_sum": p_sum}


def _effective_cpus():
    """Return available CPU count respecting Linux cgroup v2/v1 CPU quotas."""
    ncpu = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().split()
            if len(parts) == 2 and parts[0] != "max":
                q, p = int(parts[0]), int(parts[1])
                if q > 0 and p > 0:
                    ncpu = min(ncpu, max(1, int(round(q / p))))
    except OSError:
        try:
            with open("/sys/fs/cgroup/cpu/cpu.cfs_quota_us") as fq, open("/sys/fs/cgroup/cpu/cpu.cfs_period_us") as fp:
                q, p = int(fq.read().strip()), int(fp.read().strip())
                if q > 0 and p > 0:
                    ncpu = min(ncpu, max(1, int(round(q / p))))
        except OSError:
            pass
    return ncpu


def run_clle_worker(args):
    """Full 180-ring x N_mu-mode 5 ns pulsed Strang split-step coupled-LLE simulation."""
    label, ccw, sig_J, dis_seed, kin_ghz, delta_J, P_peak_W, dt_ps, noise_seed, pulse_mode, N_mu = args
    rng_d = np.random.default_rng(dis_seed)
    dis = rng_d.normal(0.0, sig_J, size=N_SITES) if sig_J > 0 else None
    H_d = build_H_aqh(ccw=ccw, disorder=dis)
    kin_d, kex_d = kin_ghz / J_GHZ, 30.0 / J_GHZ
    Gamma_d = np.full(N_SITES, kin_d)
    Gamma_d[IDX_IN] += kex_d
    Gamma_d[IDX_OUT] += kex_d

    T_ns = 5.0
    dtau = J_RAD * dt_ps * 1e-12
    n_steps = int(round(T_ns * 1e3 / dt_ps))
    L = -1j * (H_d - delta_J * np.eye(N_SITES)) - np.diag(Gamma_d)
    U_half = la.expm(0.5 * dtau * L)
    U_full = U_half @ U_half
    e_in = np.zeros(N_SITES, dtype=np.complex128)
    e_in[IDX_IN] = 1.0
    drive_vec = (U_half - np.eye(N_SITES)) @ la.solve(L, e_in)
    drive_prev = U_half @ drive_vec
    mus = np.fft.fftfreq(N_mu) * N_mu
    disp_half = np.exp(-1j * 0.5 * (D2_GHZ / J_GHZ) * (mus ** 2) * (0.5 * dtau))
    disp_full = disp_half * disp_half

    rng = np.random.default_rng(noise_seed)
    u_vac = np.sqrt((G_E_NG / J_RAD) * 0.5 * HBAR * OMEGA0)
    u_mu = u_vac * (rng.standard_normal((N_SITES, N_mu)) + 1j * rng.standard_normal((N_SITES, N_mu))) / np.sqrt(2.0)
    f_peak = np.sqrt(2.0 * kex_d * G_E_NG * P_peak_W) / J_RAD
    t_arr = (np.arange(n_steps) + 0.5) * dt_ps * 1e-3
    if pulse_mode == "flattop":
        env = np.exp(-0.5 * ((t_arr - 0.5 * T_ns) / (0.48 * T_ns)) ** 16)
    else:
        # Realistic ramped pulse matching 2502.15671 Fig. 4A / Fig. S19b (~1.5 ns rise, ~0.4 ns fall)
        rise = np.clip(1.0 - np.exp(-t_arr / 0.65), 0.0, 1.0)
        fall = 0.5 * (1.0 - np.tanh((t_arr - 4.65) / 0.18))
        env = rise * fall
        env /= np.max(env)

    spec_drop = np.zeros(N_mu)
    spec_thru = np.zeros(N_mu)
    rec_stride = max(1, int(round(5.0 / dt_ps)))
    n_rec = 0

    f_arr = f_peak * env
    u_mu = (U_half @ u_mu) * disp_half[None, :]
    u_mu[:, 0] += drive_vec * f_arr[0]
    for step in range(n_steps):
        u_tau = np.fft.ifft(u_mu, axis=1) * N_mu
        u2_tau = u_tau.real * u_tau.real + u_tau.imag * u_tau.imag
        u_tau *= np.exp((1j * dtau) * u2_tau)
        u_mu = np.fft.fft(u_tau, axis=1) / N_mu
        f_t = f_arr[step]
        if (step % rec_stride == 0) or (step == n_steps - 1):
            u_mu = (U_half @ u_mu) * disp_half[None, :]
            u_mu[:, 0] += drive_vec * f_t
            if step % rec_stride == 0:
                n_rec += 1
                spec_drop += u_mu[IDX_OUT].real ** 2 + u_mu[IDX_OUT].imag ** 2
                s_t = -2.0 * kex_d * u_mu[IDX_IN]
                s_t[0] += f_t
                spec_thru += s_t.real ** 2 + s_t.imag ** 2
            if step < n_steps - 1:
                u_mu = (U_half @ u_mu) * disp_half[None, :]
                u_mu[:, 0] += drive_vec * f_arr[step + 1]
        else:
            u_mu = (U_full @ u_mu) * disp_full[None, :]
            u_mu[:, 0] += drive_prev * f_t + drive_vec * f_arr[step + 1]

    P_drop_mu = spec_drop * (2.0 * kex_d * (J_RAD ** 2 / G_E_NG) / n_rec)
    P_thru_mu = spec_thru * ((J_RAD ** 2 / (2.0 * kex_d * G_E_NG)) / n_rec)
    sb3 = np.abs(mus) >= 3
    max_d = float(10.0 * np.log10(max(np.max(P_drop_mu[sb3]), 1e-30) / P_peak_W))
    max_t = float(10.0 * np.log10(max(np.max(P_thru_mu[sb3]), 1e-30) / P_peak_W))
    n_d = int(np.sum(P_drop_mu[sb3] > 1e-5 * P_peak_W))
    n_t = int(np.sum(P_thru_mu[sb3] > 1e-5 * P_peak_W))
    mu_t = int(mus[sb3][np.argmax(P_thru_mu[sb3])])
    return (label, P_peak_W, dt_ps, pulse_mode, max_d, n_d, max_t, n_t, mu_t)


def dispatch_worker(item):
    """Unified worker so cLLE, BdG bisection, and disorder bracket certificates run concurrently."""
    kind, payload = item
    if kind == "bdg":
        return ("bdg", bisect_bdg_worker(payload))
    if kind == "dis":
        return ("dis", cert_bdg_worker(payload))
    return ("clle", run_clle_worker(payload))


# 12-chip sigma_w = 0.25 J disorder ensemble (seeds 25001-25012) across three calibration regimes:
#   Cal-A / baseline (kin = 0.450 GHz), Cal-B (kin = 1.155 GHz), Cal-D1 (kin = 2.000 GHz).
# Each tuple is (seed, d_edge, P_edge_cert, d_bulk, P_bulk_cert); every single one of the
# 72 thresholds is rigorously verified LIVE on both sides [0.985*P, 1.015*P] in [PASS 4].
DIS_ENSEMBLE_SPEC = {
    0.450: [
        (25001, -0.30,  33.82, -2.1360,  33.00), (25002, -0.45,  34.98, -1.8060,  32.66),
        (25003, -0.45,  39.38, +1.9100,  40.68), (25004, -0.45,  37.69, -1.7460,  32.84),
        (25005, -0.10,  38.61, -2.5460,  27.22), (25006, -0.45,  39.39, -1.6900,  43.85),
        (25007, -0.45,  35.31, +1.7340,  24.74), (25008, -0.45,  36.73, +1.7140,  18.88),
        (25009, -0.30,  37.73, +0.9100,  27.70), (25010, -0.15,  36.55, +1.0050,  19.17),
        (25011, -0.30,  34.02, +1.6440,  22.86), (25012, -0.30,  37.64, +2.0240,  27.96),
    ],
    1.155: [
        (25001, -0.55,  98.86, +0.9600, 122.44), (25002, -0.55, 118.23, -0.9100, 115.83),
        (25003, -0.30,  97.78, +0.9276, 101.01), (25004, -0.55, 108.94, -0.9100, 125.00),
        (25005, -0.55,  98.03, -0.9100, 111.69), (25006, -0.55, 119.02, -0.9100, 148.45),
        (25007, -0.30, 106.95, +1.6676, 117.05), (25008, -0.55,  97.37, +1.6576, 103.86),
        (25009, -0.55,  98.32, +0.9100,  82.53), (25010, -0.45,  99.39, +1.4976, 145.48),
        (25011, -0.55, 113.56, -0.9100, 121.02), (25012, -0.55,  93.13, +1.0376, 145.21),
    ],
    2.000: [
        (25001, -0.45, 171.41, +1.0900, 354.75), (25002, -0.55, 231.81, -0.9100, 174.34),
        (25003, -0.30, 135.99, -0.9300, 201.74), (25004, -0.55, 214.16, -0.9100, 184.13),
        (25005, -0.55, 140.04, +0.9100, 264.27), (25006, -0.55, 223.55, -0.9100, 214.72),
        (25007, -0.55, 166.35, -1.0000, 260.72), (25008, -0.55, 157.72, -0.9100, 196.44),
        (25009, -0.45, 170.25, +0.9100, 221.47), (25010, -0.55, 175.68, -0.9100, 218.79),
        (25011, -0.55, 246.57, -0.9100, 168.43), (25012, -0.55, 189.53, -1.0900, 231.64),
    ],
}

# Compact extracted 51-wavelength x 9-power matrix from Zenodo 10.5281/zenodo.15492780
# (Xu et al. Chip R3D1_C3R3, data/ESA/*.npz, 459 grid points; tuples: (n_teeth>=10dB, n_conj_pairs>=10dB, max_snr_dB) for |mu|>=3)
ZENODO_THETAS = [360, 4, 8, 10, 12, 14, 16, 18, 20]
ZENODO_AVG_MW = [85.0, 105.0, 125.0, 130.0, 145.0, 155.0, 170.0, 185.0, 210.0]
ZENODO_NSCANS = [1, 2, 2, 1, 2, 1, 2, 2, 2]
ZENODO_DATES  = ["240620", "240620", "240620", "240622", "240620", "240622", "240620", "240620", "240620"]
ZENODO_JSON = r"""{"1547.6":{"esa185":[3.8,2.47],"grid":[[0,0,7.6],[0,0,8.3],[0,0,8.7],[0,0,7.9],[0,0,8.4],[0,0,7.6],[0,0,8.6],[0,0,8.9],[51,25,50.6]]},"1547.61":{"esa185":[3.6,2.45],"grid":[[0,0,7.8],[0,0,8.6],[0,0,9.2],[0,0,7.3],[0,0,8.2],[0,0,7.7],[0,0,8.5],[0,0,8.5],[5,2,23.3]]},"1547.62":{"esa185":[3.6,2.43],"grid":[[0,0,8.4],[0,0,8.5],[0,0,8.6],[0,0,7.4],[0,0,7.7],[0,0,8.3],[0,0,8.3],[0,0,8.6],[0,0,9.6]]},"1547.63":{"esa185":[3.6,2.47],"grid":[[0,0,7.7],[0,0,8.4],[0,0,9.9],[0,0,7.4],[2,0,12.4],[0,0,7.7],[0,0,8.8],[0,0,8.4],[0,0,8.8]]},"1547.64":{"esa185":[3.5,2.47],"grid":[[0,0,8.5],[0,0,9.3],[0,0,8.0],[5,1,15.8],[34,13,29.3],[19,3,29.2],[50,22,34.6],[0,0,8.9],[0,0,9.7]]},"1547.65":{"esa185":[5.1,2.48],"grid":[[0,0,7.8],[0,0,8.4],[0,0,8.7],[48,20,34.1],[45,19,29.9],[37,11,32.2],[41,15,33.9],[51,23,43.2],[1,0,10.2]]},"1547.66":{"esa185":[9.5,2.0],"grid":[[0,0,7.7],[0,0,8.2],[0,0,8.6],[0,0,7.4],[0,0,6.1],[47,20,32.9],[49,21,35.1],[52,24,44.6],[53,25,46.6]]},"1547.67":{"esa185":[6.7,2.44],"grid":[[0,0,8.0],[0,0,8.4],[0,0,8.6],[0,0,7.8],[0,0,7.9],[2,0,22.3],[7,3,29.6],[50,22,36.1],[53,25,47.4]]},"1547.68":{"esa185":[6.8,4.5],"grid":[[0,0,7.6],[0,0,8.8],[0,0,8.6],[0,0,7.1],[0,0,9.2],[0,0,7.7],[0,0,8.6],[16,7,37.1],[51,23,41.3]]},"1547.69":{"esa185":[3.5,2.48],"grid":[[0,0,8.3],[0,0,8.0],[0,0,8.7],[0,0,7.9],[0,0,7.4],[3,1,18.5],[8,4,34.0],[3,1,23.1],[30,10,37.7]]},"1547.7":{"esa185":[14.6,4.05],"grid":[[0,0,7.2],[0,0,8.9],[0,0,8.6],[0,0,8.2],[0,0,9.4],[0,0,7.9],[0,0,9.3],[15,7,37.7],[12,6,35.2]]},"1547.71":{"esa185":[15.1,3.79],"grid":[[0,0,7.9],[0,0,8.8],[0,0,8.9],[0,0,7.4],[2,1,16.9],[4,2,25.4],[7,3,31.5],[10,5,35.7],[20,10,39.2]]},"1547.72":{"esa185":[15.4,3.78],"grid":[[0,0,7.5],[0,0,9.1],[0,0,8.4],[0,0,7.2],[2,1,14.0],[6,2,29.0],[7,3,30.2],[11,5,36.0],[20,10,38.8]]},"1547.73":{"esa185":[13.6,3.74],"grid":[[0,0,7.8],[0,0,8.7],[2,1,18.5],[2,1,16.6],[5,2,27.2],[5,2,29.6],[7,3,35.3],[14,7,34.8],[12,6,34.9]]},"1547.74":{"esa185":[14.6,3.67],"grid":[[0,0,7.1],[0,0,8.5],[2,1,13.3],[3,1,22.8],[3,1,27.9],[9,4,35.3],[11,5,36.8],[13,6,39.8],[12,5,33.0]]},"1547.75":{"esa185":[14.4,3.5],"grid":[[0,0,7.5],[0,0,8.9],[2,1,19.4],[5,2,30.1],[10,5,37.1],[7,3,34.8],[10,5,38.2],[18,9,41.4],[18,9,41.6]]},"1547.76":{"esa185":[14.6,3.5],"grid":[[0,0,7.2],[0,0,8.4],[2,1,19.8],[4,2,28.3],[7,3,34.5],[14,7,39.3],[15,7,40.0],[18,9,40.6],[22,11,42.1]]},"1547.77":{"esa185":[13.7,3.49],"grid":[[0,0,7.6],[0,0,8.0],[3,1,22.0],[7,3,31.8],[9,4,35.2],[12,5,39.2],[14,7,40.7],[21,10,41.8],[24,11,43.7]]},"1547.78":{"esa185":[13.7,3.42],"grid":[[0,0,7.8],[0,0,8.9],[4,2,25.6],[4,2,26.4],[6,3,30.1],[14,7,37.6],[17,8,39.4],[22,11,43.5],[25,12,43.5]]},"1547.79":{"esa185":[11.7,3.39],"grid":[[0,0,8.7],[0,0,8.7],[2,1,22.1],[7,3,32.7],[10,5,35.2],[12,6,35.8],[15,7,38.9],[22,11,42.4],[29,14,45.3]]},"1547.8":{"esa185":[10.5,3.17],"grid":[[0,0,7.8],[0,0,8.5],[2,1,18.3],[5,2,28.5],[10,5,36.2],[15,7,38.2],[19,9,41.1],[24,12,43.6],[29,14,45.6]]},"1547.81":{"esa185":[10.2,3.02],"grid":[[0,0,7.3],[0,0,8.9],[2,1,14.7],[6,3,30.6],[7,3,35.3],[18,9,40.6],[21,10,43.1],[25,12,44.2],[32,15,47.4]]},"1547.82":{"esa185":[11.4,2.79],"grid":[[0,0,7.7],[0,0,8.7],[2,1,13.7],[3,1,25.4],[6,3,31.7],[11,5,38.7],[12,6,42.1],[23,11,44.8],[32,15,46.8]]},"1547.83":{"esa185":[13.0,2.77],"grid":[[0,0,6.9],[0,0,8.6],[2,1,14.5],[2,1,23.6],[4,2,29.0],[9,4,38.5],[10,5,39.9],[18,9,44.4],[32,15,46.8]]},"1547.84":{"esa185":[12.4,2.57],"grid":[[0,0,7.8],[0,0,8.6],[2,1,13.1],[2,1,20.4],[3,1,23.5],[9,4,36.4],[10,5,38.2],[15,7,42.0],[29,14,47.4]]},"1547.85":{"esa185":[11.9,2.57],"grid":[[0,0,7.3],[0,0,8.4],[2,1,12.7],[2,1,16.9],[3,1,22.6],[6,3,33.5],[6,3,33.6],[11,5,39.9],[25,12,47.6]]},"1547.86":{"esa185":[9.9,2.47],"grid":[[0,0,7.6],[0,0,8.3],[2,1,12.6],[2,1,14.9],[2,1,19.3],[4,2,28.2],[6,3,32.5],[9,4,40.6],[23,11,45.5]]},"1547.87":{"esa185":[8.3,2.19],"grid":[[0,0,7.9],[0,0,8.7],[2,1,11.6],[2,1,14.0],[2,1,17.9],[3,1,23.6],[4,2,27.7],[7,3,36.1],[42,20,49.1]]},"1547.88":{"esa185":[6.9,2.19],"grid":[[0,0,7.9],[0,0,8.3],[1,0,10.4],[2,1,13.9],[2,1,17.4],[2,1,21.7],[4,2,24.4],[6,3,32.1],[42,20,53.1]]},"1547.89":{"esa185":[6.8,1.77],"grid":[[0,0,7.3],[0,0,9.0],[0,0,9.7],[2,1,12.6],[2,1,15.6],[2,1,20.0],[3,1,22.5],[5,2,29.1],[43,20,49.3]]},"1547.9":{"esa185":[5.6,1.52],"grid":[[0,0,7.6],[0,0,9.0],[0,0,8.9],[2,1,11.6],[2,1,15.1],[2,1,17.8],[3,1,21.4],[4,2,26.3],[46,21,54.5]]},"1547.91":{"esa185":[5.2,1.51],"grid":[[0,0,7.5],[0,0,9.2],[0,0,8.5],[1,0,10.9],[2,1,14.4],[2,1,16.8],[2,1,20.0],[24,10,33.3],[47,22,51.1]]},"1547.92":{"esa185":[6.7,2.39],"grid":[[0,0,7.5],[0,0,8.7],[0,0,8.9],[0,0,9.3],[2,1,11.8],[2,1,15.2],[2,1,18.5],[34,15,40.3],[47,22,49.4]]},"1547.93":{"esa185":[6.0,1.95],"grid":[[0,0,7.5],[0,0,8.5],[0,0,9.0],[0,0,8.2],[1,0,11.2],[2,1,14.1],[2,1,17.7],[43,21,40.4],[49,23,48.4]]},"1547.94":{"esa185":[5.4,1.68],"grid":[[0,0,7.4],[0,0,8.6],[0,0,8.0],[0,0,8.3],[2,1,10.6],[2,1,12.7],[11,5,27.6],[35,16,37.1],[51,23,46.8]]},"1547.95":{"esa185":[4.7,2.1],"grid":[[0,0,7.3],[0,0,8.4],[0,0,8.7],[0,0,7.5],[0,0,9.5],[2,1,12.1],[31,14,37.0],[33,15,34.4],[53,25,45.5]]},"1547.96":{"esa185":[5.2,1.65],"grid":[[0,0,7.2],[0,0,8.7],[0,0,8.6],[0,0,7.9],[0,0,8.6],[0,0,9.7],[39,18,39.3],[37,17,36.6],[53,25,46.7]]},"1547.97":{"esa185":[5.4,1.59],"grid":[[0,0,7.3],[0,0,8.7],[0,0,9.1],[0,0,7.5],[0,0,9.0],[0,0,9.5],[46,21,41.6],[46,21,43.6],[53,25,49.9]]},"1547.98":{"esa185":[5.9,1.58],"grid":[[0,0,7.1],[0,0,8.6],[0,0,9.3],[0,0,7.4],[0,0,8.2],[51,23,40.4],[51,23,39.4],[49,22,43.7],[54,26,48.2]]},"1547.99":{"esa185":[6.9,1.62],"grid":[[0,0,7.9],[0,0,8.8],[0,0,9.1],[0,0,7.4],[0,0,8.0],[50,22,39.4],[51,23,40.4],[53,25,39.8],[54,26,41.2]]},"1548.0":{"esa185":[3.6,1.64],"grid":[[0,0,7.4],[0,0,8.5],[0,0,9.3],[0,0,8.0],[2,0,18.0],[30,13,34.6],[47,21,37.2],[55,27,36.5],[54,26,41.9]]},"1548.01":{"esa185":[8.5,1.53],"grid":[[0,0,7.3],[0,0,8.8],[0,0,8.4],[0,0,7.2],[7,2,19.9],[36,14,39.6],[48,24,47.1],[51,23,49.2],[54,26,43.7]]},"1548.02":{"esa185":[7.9,1.55],"grid":[[0,0,6.9],[0,0,8.4],[0,0,9.1],[0,0,7.7],[0,0,9.6],[47,21,43.7],[50,23,44.3],[52,24,49.2],[54,26,39.1]]},"1548.03":{"esa185":[4.9,1.85],"grid":[[0,0,7.3],[0,0,8.7],[0,0,8.8],[0,0,7.5],[0,0,8.6],[21,7,38.0],[44,20,40.0],[53,25,45.0],[54,26,41.8]]},"1548.04":{"esa185":[3.7,2.42],"grid":[[0,0,8.2],[0,0,8.8],[0,0,8.6],[0,0,8.0],[0,0,8.5],[7,3,25.4],[10,5,24.8],[52,24,46.5],[54,26,43.1]]},"1548.05":{"esa185":[5.5,2.44],"grid":[[0,0,7.2],[0,0,8.4],[0,0,9.3],[0,0,8.3],[0,0,8.2],[0,0,8.3],[0,0,9.1],[30,11,38.9],[54,26,42.3]]},"1548.06":{"esa185":[3.6,2.49],"grid":[[0,0,7.1],[0,0,8.7],[0,0,8.4],[0,0,7.6],[0,0,8.4],[0,0,7.9],[0,0,8.7],[6,3,13.1],[54,26,43.0]]},"1548.07":{"esa185":[3.6,2.46],"grid":[[0,0,8.1],[0,0,8.4],[0,0,8.9],[0,0,8.2],[0,0,8.6],[0,0,8.1],[0,0,8.3],[4,1,13.4],[54,26,41.3]]},"1548.08":{"esa185":[3.6,2.47],"grid":[[0,0,7.4],[0,0,8.8],[0,0,9.4],[0,0,8.1],[0,0,9.3],[0,0,7.9],[0,0,8.9],[0,0,9.0],[50,22,31.3]]},"1548.09":{"esa185":[3.6,2.48],"grid":[[0,0,7.6],[0,0,8.2],[0,0,9.9],[0,0,8.2],[0,0,8.3],[0,0,7.5],[0,0,8.6],[0,0,8.1],[52,24,36.2]]},"1548.1":{"esa185":[3.5,2.42],"grid":[[0,0,7.5],[0,0,8.5],[0,0,9.6],[0,0,7.9],[0,0,9.5],[0,0,7.7],[0,0,8.9],[0,0,8.4],[0,0,9.0]]}}"""
ZENODO_TABLE = json.loads(ZENODO_JSON)


def main():
    t_start = time.time()
    print("=== PC-005957 VERIFICATION SUITE (REVISED) ===")

    # ------------------------------------------------------------------
    # 1. Exact 261-ring AQH Hamiltonian & Linear Calibration Checks
    # ------------------------------------------------------------------
    H_cw = build_H_aqh(ccw=False)
    assert np.allclose(H_cw, H_cw.conj().T, atol=1e-14), "H_AQH must be Hermitian"
    evals, evecs = np.linalg.eigh(H_cw)
    assert abs(evals[0] + 4.6749) < 1e-3 and abs(evals[-1] - 4.6749) < 1e-3
    n_edge_gap = int(np.sum(np.abs(evals) < 2.0 * (np.sqrt(2.0) - 1.0)))
    n_edge_lin = int(np.sum(np.abs(evals) < 0.75))
    assert n_edge_gap == 22 and n_edge_lin == 20

    kex_d = 30.0 / J_GHZ
    rhs = np.zeros(N_SITES, dtype=np.complex128)
    rhs[IDX_IN] = -np.sqrt(2.0 * kex_d)

    def edge_drop_dB(kin_ghz):
        G = np.full(N_SITES, kin_ghz / J_GHZ)
        G[IDX_IN] += kex_d
        G[IDX_OUT] += kex_d
        a0 = np.linalg.solve(-1j * H_cw - np.diag(G), rhs)
        return float(10.0 * np.log10(2.0 * kex_d * abs(a0[IDX_OUT]) ** 2))

    T_a1_dB = edge_drop_dB(0.28)
    T_santec_dB = edge_drop_dB(0.33)
    T_luna_dB = edge_drop_dB(0.45)
    T_calb_dB = edge_drop_dB(1.155)
    assert abs(T_a1_dB - (-6.22)) < 0.05
    assert abs(T_santec_dB - (-7.31)) < 0.05
    assert abs(T_luna_dB - (-9.93)) < 0.05
    assert abs(T_calb_dB - (-25.32)) < 0.10

    G_m = np.full(N_SITES, 0.45 / J_GHZ)
    G_m[IDX_IN] += 1.0
    G_m[IDX_OUT] += 1.0
    rhs_m = np.zeros(N_SITES, dtype=np.complex128)
    rhs_m[IDX_IN] = -np.sqrt(2.0)
    a_m = np.linalg.solve(-1j * H_cw - np.diag(G_m), rhs_m)
    T_thru_m = float(abs(1.0 - np.sqrt(2.0) * a_m[IDX_IN]) ** 2)
    assert T_thru_m < 1e-4

    G_s3 = np.full(N_SITES, 0.008)
    G_s3[IDX_IN] += 1.0
    G_s3[IDX_OUT] += 1.0
    ev_s3, VR_s3 = la.eig(H_cw - 1j * np.diag(G_s3))
    VL_s3 = la.solve(VR_s3, rhs_m)
    ws_s3 = np.linspace(1.0, 4.2, 641)
    T_s3 = np.array([2.0 * abs((VR_s3 @ (VL_s3 / (-1j * (ev_s3 - w))))[IDX_OUT]) ** 2 for w in ws_s3])
    pks_s3, _ = find_peaks(T_s3, height=0.25)
    top_pks = sorted(ws_s3[pks_s3][np.argsort(T_s3[pks_s3])[-4:]])
    for target in [2.40, 2.77, 3.17]:
        assert any(abs(p - target) < 0.03 for p in top_pks)

    Gamma_adf = 2.0 * np.pi * (30.0 + 30.0 + 2.0) * 1e9
    kex_adf = 2.0 * np.pi * 30.0 * 1e9
    Q_L_adf = (F0_THZ * 1e12) / (2.0 * 62.0e9)
    P_th_1ring_n0 = Gamma_adf ** 3 / (2.0 * kex_adf * G_E_N0)
    P_th_1ring_ng = Gamma_adf ** 3 / (2.0 * kex_adf * G_E_NG)
    assert abs(Q_L_adf - 1562.0) < 10.0 and abs(P_th_1ring_n0 - 1124.4) < 5.0

    kin_d = 0.45 / J_GHZ
    P_1m_list = []
    for n in range(N_SITES):
        p = np.abs(evecs[:, n]) ** 2
        w_in, w_out = p[IDX_IN], p[IDX_OUT]
        ipr = float(np.sum(p ** 2))
        Gn = kin_d + kex_d * (w_in + w_out)
        P_1m = (Gn ** 3 / (2.0 * kex_d * max(w_in, 1e-15) * ipr)) * (J_RAD ** 2 / G_E_NG)
        P_1m_list.append((P_1m, float(evals[n])))
    P_1m_min, E_1m_min = min(P_1m_list)
    print(f"[PASS 1] 261-ring AQH lattice: N_sites={N_SITES}, N_links=81, E in [{evals[0]:.4f}, {evals[-1]:.4f}]J, 20 edge modes.")
    print(f"         Linear drop loss: 0.28GHz->{T_a1_dB:.2f}dB (Flower A1_C3R3 -6.2dB), 0.33GHz->{T_santec_dB:.2f}dB (R3D1 Santec ~-7.3dB), 0.45GHz->{T_luna_dB:.2f}dB (R3D1 LUNA -10.21dB), 1.155GHz->{T_calb_dB:.2f}dB (Cal-B linear tension).")
    print(f"         Bulk peaks reproduced: {[round(float(x),2) for x in top_pks]}J. 1-ring ADF: Q_L={Q_L_adf:.0f}, P_th={P_th_1ring_n0:.1f}W(n0)/{P_th_1ring_ng:.1f}W(ng).")
    print(f"         Uncalibrated best single isolated eigenmode (ng=2.224): P_1m={P_1m_min:.2f} W at E={E_1m_min:+.4f}J.")

    # ------------------------------------------------------------------
    # 2. Theorem 1 (Universal Bendixson-Energy Lower Bound) Verification
    # ------------------------------------------------------------------
    G_d = np.full(N_SITES, kin_d)
    G_d[IDX_IN] += kex_d
    G_d[IDX_OUT] += kex_d
    rng = np.random.default_rng(2025)
    H_dis_test = build_H_aqh(ccw=False, disorder=rng.normal(0.0, 0.3, N_SITES))
    u_test, ok = solve_ss(H_dis_test, G_d, -1.8, kex_d, G_E_NG, 40.0)
    assert ok
    u2_t = np.abs(u_test) ** 2
    A_t = -1j * (H_dis_test - (-1.8) * np.eye(N_SITES) - 2.0 * np.diag(u2_t)) - np.diag(G_d)
    B_t = 1j * np.diag(u_test * u_test)
    M_cplx = np.block([[A_t, B_t], [np.conj(B_t), np.conj(A_t)]])
    H_part = 0.5 * (M_cplx + M_cplx.conj().T)
    lam_H_exact = float(np.max(la.eigvalsh(H_part)))
    lam_H_thm = float(np.max(u2_t - G_d))
    assert abs(lam_H_exact - lam_H_thm) < 1e-13
    lam_M_max = float(np.max(la.eigvals(M_cplx).real))
    assert lam_M_max <= lam_H_thm + 1e-12

    lb_rows = []
    for kin_g in [0.30, 0.45, 0.60, 1.155, 2.00]:
        kr = 2.0 * np.pi * kin_g * 1e9
        lr = 2.0 * np.pi * LAM_CRIT_GHZ * 1e9
        lb_cw = 2.0 * (1.0 + kin_g / 30.0) * (kr ** 2) / G_E_NG
        lb_5 = 2.0 * (1.0 + kin_g / 30.0) * kr * (kr + lr) / G_E_NG
        lb_rows.append((kin_g, lb_cw, lb_5))
    print(f"[PASS 2] Theorem 1 (Bendixson-Energy bound): |lam_max(H_part) - max(|u|^2-Gamma)| = {abs(lam_H_exact-lam_H_thm):.2e}.")
    print("         Uncalibrated single-site floors (ng=2.224): " +
          ", ".join(f"kin={k:.3g}GHz: {cw:.2f}W(CW)/{p5:.2f}W(5ns)" for k, cw, p5 in lb_rows))

    # ------------------------------------------------------------------
    # 3-5. Concurrent pool for BdG Calibration Suite (full bisection),
    #      12-Chip Disorder Ensemble (two-sided +/-1.5% exact brackets),
    #      and Full 5 ns Pulsed cLLE Suite
    # ------------------------------------------------------------------
    bdg_jobs = [
        # Uncalibrated Baseline (kin=0.45 GHz, lam=0.40 GHz or CW, ng=2.2241)
        ("Uncal_Edge_CW",         False, 0.0,  0,     0.45,  30.0, G_E_NG, -0.0632, 1e-7,         9),
        ("Uncal_EdgeMin_5ns",     False, 0.0,  0,     0.45,  30.0, G_E_NG, -0.5200, LAM_CRIT_DIM, 9),
        ("Uncal_EdgeCtr_5ns",     False, 0.0,  0,     0.45,  30.0, G_E_NG, -0.0632, LAM_CRIT_DIM, 9),
        ("Uncal_BulkWinDim_5ns",  False, 0.0,  0,     0.45,  30.0, G_E_NG, +1.0900, LAM_CRIT_DIM, 9),
        ("Uncal_BulkWinBri_5ns",  False, 0.0,  0,     0.45,  30.0, G_E_NG, +1.0700, LAM_CRIT_DIM, 9),
        ("Uncal_BulkWin987_5ns",  False, 0.0,  0,     0.45,  30.0, G_E_NG, +0.9865, LAM_CRIT_DIM, 9),
        ("Uncal_BulkDeep_CW",     False, 0.0,  0,     0.45,  30.0, G_E_NG, -2.0556, 1e-7,         9),
        ("Uncal_BulkDeep_5ns",    False, 0.0,  0,     0.45,  30.0, G_E_NG, -2.0700, LAM_CRIT_DIM, 9),
        ("Uncal_ChipA1_Edge_CW",  False, 0.0,  0,     0.30,  30.0, G_E_NG, -0.0340, 1e-7,         9),
        ("Uncal_ChipA1_Bulk_CW",  False, 0.0,  0,     0.30,  30.0, G_E_NG, -2.0460, 1e-7,         9),
        ("Uncal_Dis25_Bulk_5ns",  False, 0.25, 25010, 0.45,  30.0, G_E_NG, +1.0050, LAM_CRIT_DIM, 9),
        ("Uncal_Dis25_Edge_5ns",  False, 0.25, 25010, 0.45,  30.0, G_E_NG, -0.1500, LAM_CRIT_DIM, 9),
        ("Uncal_Dis50_Bulk_5ns",  False, 0.50, 50001, 0.45,  30.0, G_E_NG, +1.0100, LAM_CRIT_DIM, 9),
        # Cal-B: Effective High-Power Loss Calibration (kin_eff=1.155 GHz, lam=0.40 GHz, alpha_P=1.00)
        ("CalB_Edge_5ns",         False, 0.0,  0,     1.155, 30.0, G_E_NG, -0.5250, LAM_CRIT_DIM, 9),
        ("CalB_BulkWin_5ns",      False, 0.0,  0,     1.155, 30.0, G_E_NG, -0.9000, LAM_CRIT_DIM, 9),
        ("CalB_BulkDeep_5ns",     False, 0.0,  0,     1.155, 30.0, G_E_NG, -2.1200, LAM_CRIT_DIM, 9),
        ("CalB_Dis25_Bulk1005",   False, 0.25, 25010, 1.155, 30.0, G_E_NG, +1.0050, LAM_CRIT_DIM, 9),
        # Cal-C: Hybrid Physically Bounded Calibration (kin=0.60 GHz, lam=0.65 GHz, fitted alpha_P~1.78)
        ("CalC_Edge_raw",         False, 0.0,  0,     0.60,  30.0, G_E_NG, -0.3900, 0.65 / J_GHZ, 9),
        ("CalC_BulkWin_raw",      False, 0.0,  0,     0.60,  30.0, G_E_NG, +1.0700, 0.65 / J_GHZ, 9),
        ("CalC_BulkDeep_raw",     False, 0.0,  0,     0.60,  30.0, G_E_NG, -2.0900, 0.65 / J_GHZ, 9),
        # Cal-D1: High-Loss ADF Counter-Calibration (kin=2.00 GHz, lam=0.40 GHz, fitted alpha_P~0.62)
        ("CalD1_Edge_raw",        False, 0.0,  0,     2.00,  30.0, G_E_NG, -0.5800, LAM_CRIT_DIM, 9),
        ("CalD1_BulkWin_raw",     False, 0.0,  0,     2.00,  30.0, G_E_NG, -0.9000, LAM_CRIT_DIM, 9),
        ("CalD1_BulkDeep_raw",    False, 0.0,  0,     2.00,  30.0, G_E_NG, -2.2300, LAM_CRIT_DIM, 9),
        # Cal-D2: Short-Buildup Counter-Calibration (kin=0.45 GHz, lam=2.00 GHz, fitted alpha_P~1.45)
        ("CalD2_Edge_raw",        False, 0.0,  0,     0.45,  30.0, G_E_NG, -0.5800, 2.00 / J_GHZ, 9),
        ("CalD2_BulkWin_raw",     False, 0.0,  0,     0.45,  30.0, G_E_NG, +1.1500, 2.00 / J_GHZ, 9),
        ("CalD2_BulkDeep_raw",    False, 0.0,  0,     0.45,  30.0, G_E_NG, -2.1600, 2.00 / J_GHZ, 9),
        # Nominal ADF CW reversal benchmark (n0=2.00, CCW)
        ("NomADF_Edge_CW",        True,  0.0,  0,     2.00,  30.0, G_E_N0, -0.6000, 1e-7,         9),
        ("NomADF_Bulk_CW",        True,  0.0,  0,     2.00,  30.0, G_E_N0, -0.9140, 1e-7,         9),
    ]

    dis_jobs = []
    for kin_g, entries in DIS_ENSEMBLE_SPEC.items():
        for seed, d_e, p_e, d_b, p_b in entries:
            dis_jobs.append((f"D_{kin_g:.3f}_{seed}_E", 0.25, seed, kin_g, d_e, p_e))
            dis_jobs.append((f"D_{kin_g:.3f}_{seed}_B", 0.25, seed, kin_g, d_b, p_b))

    clle_jobs = [
        # Longest jobs first (dt=0.25 ps and N_mu=128 Cal-B edge, where BdG opt mu=33 > 32) to avoid tail latency
        ("Uncal_Bulk_dt25",  False, 0.0,  0,     0.45,  -2.0556,  22.0, 0.25, 42, "flattop",  64),
        ("CalB_Edge_OFF",    False, 0.0,  0,     1.155, -0.5250,  95.0, 0.50, 42, "flattop", 128),
        ("CalB_Edge_ON",     False, 0.0,  0,     1.155, -0.5250, 115.0, 0.50, 42, "flattop", 128),
        # Uncalibrated baseline flat-top 5 ns (kin=0.45 GHz)
        ("Uncal_Edge_OFF",   False, 0.0,  0,     0.45,  -0.0632,  26.0, 0.50, 42, "flattop",  64),
        ("Uncal_Edge_ON",    False, 0.0,  0,     0.45,  -0.0632,  38.0, 0.50, 42, "flattop",  64),
        ("Uncal_Bulk_OFF",   False, 0.0,  0,     0.45,  -2.0556,  16.0, 0.50, 42, "flattop",  64),
        ("Uncal_Bulk_ON",    False, 0.0,  0,     0.45,  -2.0556,  25.0, 0.50, 42, "flattop",  64),
        ("Uncal_Bulk_seed7", False, 0.0,  0,     0.45,  -2.0556,  22.0, 0.50,  7, "flattop",  64),
        ("Uncal_Dis25_BOFF", False, 0.25, 25010, 0.45,  +1.0050,  15.0, 0.50, 42, "flattop",  64),
        ("Uncal_Dis25_BON",  False, 0.25, 25010, 0.45,  +1.0050,  25.0, 0.50, 42, "flattop",  64),
        ("Uncal_Dis25_EOFF", False, 0.25, 25010, 0.45,  -0.1500,  30.0, 0.50, 42, "flattop",  64),
        # Realistic ramped 5 ns pulse (Fig. S19b) at kin=0.45 GHz
        ("Ramp_Edge_OFF",    False, 0.0,  0,     0.45,  -0.0632,  38.0, 0.50, 42, "ramped",   64),
        ("Ramp_Edge_ON",     False, 0.0,  0,     0.45,  -0.0632,  46.0, 0.50, 42, "ramped",   64),
        ("Ramp_Bulk_OFF",    False, 0.0,  0,     0.45,  -2.0556,  25.0, 0.50, 42, "ramped",   64),
        ("Ramp_Bulk_ON",     False, 0.0,  0,     0.45,  -2.0556,  36.0, 0.50, 42, "ramped",   64),
        # Cal-B high-loss effective calibration bulk (kin=1.155 GHz, flat-top 5 ns)
        ("CalB_Bulk_OFF",    False, 0.0,  0,     1.155, -2.1200,  85.0, 0.50, 42, "flattop",  64),
        ("CalB_Bulk_ON",     False, 0.0,  0,     1.155, -2.1200, 105.0, 0.50, 42, "flattop",  64),
    ]

    all_jobs = [("clle", j) for j in clle_jobs] + [("bdg", j) for j in bdg_jobs] + [("dis", j) for j in dis_jobs]
    n_workers = min(len(all_jobs), _effective_cpus(), 12)
    with Pool(processes=n_workers) as pool:
        all_out = pool.map(dispatch_worker, all_jobs, chunksize=1)

    bdg_res = {res["label"]: res for kind, res in all_out if kind == "bdg"}
    dis_res = {res["label"]: res for kind, res in all_out if kind == "dis"}
    clle_res = {res[0]: res for kind, res in all_out if kind == "clle"}

    # ------------------------------------------------------------------
    # 3. Print & Assert Uncalibrated + Multi-Channel Calibrated BdG Suite
    # ------------------------------------------------------------------
    print("[PASS 3] Uncalibrated baseline & multi-channel calibrated 360x360 BdG thresholds:")
    for lbl in [j[0] for j in bdg_jobs]:
        r = bdg_res[lbl]
        assert abs(r["p_sum"] - 1.0) < 1e-9, f"Power conservation failed for {lbl}"
        assert r["P_lb_nl"] <= r["P_th"] * 1.005, f"Theorem 1 violated for {lbl}"
        print(f"         {lbl:21s} @ {r['delta']:+7.4f}J: P_th={r['P_th']:6.2f}W | P_lb={r['P_lb_nl']:6.2f}W ({100*r['tightness']:5.1f}%) | mu={r['mu_opt']:2d} | b_frac={r['b_frac']:.3f} | T_d={r['T_drop_lin']:.4f}")

    # Multi-channel calibration summary anchored to R3D1_C3R3 measured Edge = 100.0 W
    P_EDGE_MEAS = 100.0
    aA_min = P_EDGE_MEAS / bdg_res["Uncal_EdgeMin_5ns"]["P_th"]
    aA_ctr = P_EDGE_MEAS / bdg_res["Uncal_EdgeCtr_5ns"]["P_th"]
    aB     = P_EDGE_MEAS / bdg_res["CalB_Edge_5ns"]["P_th"]
    aC     = P_EDGE_MEAS / bdg_res["CalC_Edge_raw"]["P_th"]
    aD1    = P_EDGE_MEAS / bdg_res["CalD1_Edge_raw"]["P_th"]
    aD2    = P_EDGE_MEAS / bdg_res["CalD2_Edge_raw"]["P_th"]

    cal_summary = [
        ("Cal-A (global scale, edge-min)", aA_min, 0.45,  0.40, bdg_res["Uncal_BulkWinBri_5ns"]["P_th"] * aA_min, bdg_res["Uncal_BulkDeep_5ns"]["P_th"] * aA_min),
        ("Cal-A (global scale, edge-ctr)", aA_ctr, 0.45,  0.40, bdg_res["Uncal_BulkWin987_5ns"]["P_th"] * aA_ctr, bdg_res["Uncal_BulkDeep_5ns"]["P_th"] * aA_ctr),
        ("Cal-B (kin_eff=1.155GHz, a~1)",  aB,     1.155, 0.40, bdg_res["CalB_BulkWin_5ns"]["P_th"] * aB,         bdg_res["CalB_BulkDeep_5ns"]["P_th"] * aB),
        ("Cal-C (hybrid 0.60/0.65GHz)",    aC,     0.60,  0.65, bdg_res["CalC_BulkWin_raw"]["P_th"] * aC,         bdg_res["CalC_BulkDeep_raw"]["P_th"] * aC),
        ("Cal-D1 (ADF 2.00GHz counter)",   aD1,    2.00,  0.40, bdg_res["CalD1_BulkWin_raw"]["P_th"] * aD1,       bdg_res["CalD1_BulkDeep_raw"]["P_th"] * aD1),
        ("Cal-D2 (lam=2.00GHz counter)",   aD2,    0.45,  2.00, bdg_res["CalD2_BulkWin_raw"]["P_th"] * aD2,       bdg_res["CalD2_BulkDeep_raw"]["P_th"] * aD2),
    ]
    print("         --- Multi-channel calibration to R3D1_C3R3 Edge = 100.0 W (measured WinBulk: 104 W [C1, N=1] / 116 W [C2, N=2]) ---")
    for cname, ap, kg, lg, pwin, pdeep in cal_summary:
        print(f"         {cname:31s} | alpha_P={ap:5.3f} | kin={kg:5.3f}GHz lam={lg:4.2f}GHz | Cal_WinBulk={pwin:6.2f}W | Cal_DeepBulk={pdeep:6.2f}W (rat={pdeep/P_EDGE_MEAS:.3f})")

    assert bdg_res["Uncal_BulkDeep_CW"]["P_th"] < 0.60 * bdg_res["Uncal_Edge_CW"]["P_th"]
    assert bdg_res["Uncal_BulkDeep_5ns"]["P_th"] < 0.55 * bdg_res["Uncal_EdgeMin_5ns"]["P_th"]
    assert bdg_res["Uncal_BulkDeep_CW"]["b_frac"] < 0.15
    assert bdg_res["Uncal_BulkDeep_CW"]["ipr_nl"] > 1.5 * bdg_res["Uncal_BulkDeep_CW"]["ipr_lin"]
    assert bdg_res["Uncal_BulkDeep_CW"]["P_th"] < 0.45 * P_1m_min
    assert abs(bdg_res["CalB_Edge_5ns"]["P_th"] - 100.0) < 1.0
    assert bdg_res["CalB_Dis25_Bulk1005"]["P_th"] > 2.0 * bdg_res["CalB_Edge_5ns"]["P_th"]
    assert abs(bdg_res["CalD1_BulkWin_raw"]["P_th"] * aD1 - 116.0) < 2.0
    assert bdg_res["CalD1_BulkDeep_raw"]["P_th"] * aD1 > 160.0
    assert bdg_res["CalD2_BulkDeep_raw"]["P_th"] * aD2 > 110.0
    assert bdg_res["NomADF_Bulk_CW"]["P_th"] > bdg_res["NomADF_Edge_CW"]["P_th"]

    # ------------------------------------------------------------------
    # 4. Live 12-Chip Disorder Ensemble Comparison Across Cal-A / B / D1
    # ------------------------------------------------------------------
    print("[PASS 4] Live 12-chip disorder ensemble (sigma_w = 0.25 J, seeds 25001-25012, +/-1.5% exact BdG brackets):")
    dis_stats = {}
    for kin_g in [0.450, 1.155, 2.000]:
        pe = np.array([dis_res[f"D_{kin_g:.3f}_{s}_E"]["P_th"] for s, _, _, _, _ in DIS_ENSEMBLE_SPEC[kin_g]])
        pb = np.array([dis_res[f"D_{kin_g:.3f}_{s}_B"]["P_th"] for s, _, _, _, _ in DIS_ENSEMBLE_SPEC[kin_g]])
        rat = pb / pe
        alpha_med = P_EDGE_MEAS / float(np.median(pe))
        n_rev = int(np.sum(pb < pe))
        dis_stats[kin_g] = (float(np.median(pe)), float(np.median(pb)), float(np.median(rat)), n_rev, alpha_med)
        print(f"         kin={kin_g:5.3f}GHz | Uncal Edge med={np.median(pe):6.2f}W [IQR {np.percentile(pe,25):6.2f}-{np.percentile(pe,75):6.2f}] | "
              f"Uncal Bulk med={np.median(pb):6.2f}W [IQR {np.percentile(pb,25):6.2f}-{np.percentile(pb,75):6.2f}, min={np.min(pb):5.2f}W]")
        print(f"                       | Ratio B/E med={np.median(rat):.3f} | Bulk<Edge: {n_rev:2d}/12 ({100*n_rev/12:5.1f}%) | "
              f"Cal100 (a={alpha_med:.3f}) Bulk med={np.median(pb*alpha_med):6.2f}W [IQR {np.percentile(pb*alpha_med,25):6.2f}-{np.percentile(pb*alpha_med,75):6.2f}, min={np.min(pb*alpha_med):5.2f}W]")

    assert dis_stats[0.450][3] >= 9 and dis_stats[0.450][2] < 0.85
    assert dis_stats[1.155][3] <= 3 and dis_stats[1.155][2] > 1.05 and abs(dis_stats[1.155][0] - 100.0) < 3.0
    assert dis_stats[2.000][3] <= 5 and dis_stats[2.000][2] > 1.15

    # ------------------------------------------------------------------
    # 5. Full 180-ring x 64-mode 5 ns Pulsed Nonlinear cLLE Verification
    # ------------------------------------------------------------------
    print("[PASS 5] Full 180-ring x 64/128-mode 5 ns pulsed nonlinear cLLE verification:")
    clle_print_order = [
        "Uncal_Edge_OFF", "Uncal_Edge_ON", "Uncal_Bulk_OFF", "Uncal_Bulk_ON",
        "Uncal_Bulk_dt25", "Uncal_Bulk_seed7", "Uncal_Dis25_BOFF", "Uncal_Dis25_BON",
        "Uncal_Dis25_EOFF", "Ramp_Edge_OFF", "Ramp_Edge_ON", "Ramp_Bulk_OFF",
        "Ramp_Bulk_ON", "CalB_Edge_OFF", "CalB_Edge_ON", "CalB_Bulk_OFF", "CalB_Bulk_ON",
    ]
    for lbl in clle_print_order:
        _, P, dt, pmode, md, nd, mt, nt, mut = clle_res[lbl]
        print(f"         {lbl:17s} P={P:5.1f}W (dt={dt:4.2f}ps, {pmode:7s}): Drop={md:+6.1f}dBc ({nd:2d}t) | Thru={mt:+6.1f}dBc ({nt:2d}t, mu={mut:+3d})")

    assert clle_res["Uncal_Edge_OFF"][5] == 0 and clle_res["Uncal_Edge_ON"][5] >= 5
    assert clle_res["Uncal_Bulk_OFF"][7] == 0 and clle_res["Uncal_Bulk_ON"][7] >= 8 and clle_res["Uncal_Bulk_ON"][5] >= 4
    assert clle_res["Uncal_Bulk_dt25"][7] >= 2 and clle_res["Uncal_Bulk_seed7"][7] >= 2
    assert clle_res["Uncal_Dis25_BOFF"][7] == 0 and clle_res["Uncal_Dis25_BON"][7] >= 20 and clle_res["Uncal_Dis25_BON"][5] >= 20
    assert clle_res["Uncal_Dis25_EOFF"][5] == 0
    assert clle_res["Ramp_Edge_OFF"][5] == 0 and clle_res["Ramp_Edge_ON"][5] >= 5
    assert clle_res["Ramp_Bulk_OFF"][7] == 0 and clle_res["Ramp_Bulk_ON"][7] >= 2
    assert clle_res["CalB_Edge_OFF"][5] == 0 and clle_res["CalB_Edge_ON"][5] >= 10
    assert clle_res["CalB_Bulk_OFF"][7] == 0 and clle_res["CalB_Bulk_ON"][7] >= 10

    # ------------------------------------------------------------------
    # 6. Empirical Audit of Xu et al.'s Chip R3D1_C3R3 (Zenodo 15492780)
    # ------------------------------------------------------------------
    wl_key = {round(float(k), 2): k for k in ZENODO_TABLE.keys()}
    swls = sorted(wl_key.keys())
    assert len(swls) == 51 and len(ZENODO_AVG_MW) == 9
    edge_swls = [w for w in swls if 1547.70 <= w <= 1547.88]
    bulk_short = [w for w in swls if w <= 1547.69]
    bulk_long = [w for w in swls if w >= 1547.95]
    bulk_strict = bulk_short + bulk_long

    def min_power_for(wl_list, min_pairs, require_2scan=False):
        cands = []
        for w in wl_list:
            grid = ZENODO_TABLE[wl_key[w]]["grid"]
            for i, (nt, np_, snr) in enumerate(grid):
                if require_2scan and ZENODO_NSCANS[i] < 2:
                    continue
                if np_ >= min_pairs:
                    P_pk = ZENODO_AVG_MW[i] * 0.8
                    cands.append((P_pk, ZENODO_AVG_MW[i], ZENODO_THETAS[i], w, nt, np_, snr, ZENODO_NSCANS[i], ZENODO_DATES[i]))
                    break
        min_P = min(c[0] for c in cands)
        at_min = [c for c in cands if c[0] == min_P]
        best = max(at_min, key=lambda c: (c[5], c[6]))
        return best, len(at_min)

    e_c1, n_ec1 = min_power_for(edge_swls, 1, False)
    b_c1, n_bc1 = min_power_for(bulk_strict, 1, False)
    b_c2, n_bc2 = min_power_for(bulk_strict, 1, True)
    b_long_c2, n_blc2 = min_power_for(bulk_long, 1, True)
    e_c3_1, n_ec3_1 = min_power_for(edge_swls, 5, False)
    b_c3_1, n_bc3_1 = min_power_for(bulk_strict, 5, False)
    e_c3_2, n_ec3_2 = min_power_for(edge_swls, 5, True)
    b_c3_2, n_bc3_2 = min_power_for(bulk_strict, 5, True)

    assert e_c1[0] == 100.0 and e_c1[7] == 2 and e_c1[8] == "240620"
    assert b_c1[0] == 104.0 and b_c1[7] == 1 and b_c1[8] == "240622"
    assert b_c2[0] == 116.0 and b_c2[7] == 2 and b_c2[8] == "240620"
    assert b_long_c2[0] == 116.0 and b_long_c2[7] == 2
    assert e_c3_1[0] == 116.0 and b_c3_1[0] == 104.0
    assert e_c3_2[0] == 116.0 and b_c3_2[0] == 116.0

    print("[PASS 6] Empirical audit of Xu et al.'s Chip R3D1_C3R3 (Zenodo 15492780, scanned window 1547.60-1548.10 nm bkTel / 1548.20-1548.70 nm optical):")
    print("         Power grid (W): " + ", ".join(f"{mw*0.8:.0f}W(th={th},N={ns},{dt})" for th, mw, ns, dt in zip(ZENODO_THETAS, ZENODO_AVG_MW, ZENODO_NSCANS, ZENODO_DATES)))
    print(f"         C1 (>=1 conj pair |mu|>=3, SNR>=10dB): Edge={e_c1[0]:.1f}W (N={e_c1[7]}, {e_c1[8]}, {n_ec1} wls, best {e_c1[3]:.2f}nm {e_c1[6]:.1f}dB) | "
          f"Bulk={b_c1[0]:.1f}W (SINGLE SCAN N={b_c1[7]}, {b_c1[8]}, +1 step above edge, {n_bc1} wls, best {b_c1[3]:.2f}nm {b_c1[4]}t/{b_c1[5]}p {b_c1[6]:.1f}dB) | ratio={b_c1[0]/e_c1[0]:.3f}")
    print(f"         C2 (C1 + strictly 2-scan confirmed)  : Edge={e_c1[0]:.1f}W (240620) | Short-Bulk={b_c2[0]:.1f}W (240620, {b_c2[3]:.2f}nm {b_c2[4]}t/{b_c2[5]}p {b_c2[6]:.1f}dB) & "
          f"Long-Bulk={b_long_c2[0]:.1f}W (240620, {b_long_c2[3]:.2f}nm {b_long_c2[4]}t/{b_long_c2[5]}p {b_long_c2[6]:.1f}dB) | ratio={b_c2[0]/e_c1[0]:.3f}")
    print(f"         C3 (broadband >=5 conj pairs)        : Single-scan Bulk={b_c3_1[0]:.1f}W (N=1) vs Edge={e_c3_1[0]:.1f}W (ratio={b_c3_1[0]/e_c3_1[0]:.3f}) | "
          f"2-scan confirmed: Bulk={b_c3_2[0]:.1f}W ({n_bc3_2} wls) vs Edge={e_c3_2[0]:.1f}W ({n_ec3_2} wls) (ratio={b_c3_2[0]/e_c3_2[0]:.3f})")
    print("         Device comparability note: R3D1_C3R3 (Die D1, edge 100.0 W, -10.2 dB LUNA) is a distinct die from Flower et al. A1_C3R3 (Die A1, edge ~70 W, -6.2 dB, bulk 125/122 W operating power); 104 W and 116 W are reported strictly as R3D1_C3R3 scanned-window onsets, not improved bounds on A1_C3R3.")
    print(f"         All assertions passed in {time.time() - t_start:.1f} s.")


if __name__ == "__main__":
    main()
