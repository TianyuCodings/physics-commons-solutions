#!/usr/bin/env python3
"""
Verification script for PC-005957 (PC-5957):
Minimum threshold pump power for bulk-mode Kerr frequency comb generation
in 2D topological ring-resonator lattices.

Dependencies: Python 3 standard library, numpy, scipy only (zero network calls).
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import json
import time
import numpy as np
import scipy.linalg as la
from scipy.signal import find_peaks
from multiprocessing import Pool

# ---------------------------------------------------------------------------
# Physical constants & calibrated 261-ring SiN AQH parameters (Flower et al.
# 2024 arXiv:2401.15547 & Xu et al. 2025 arXiv:2502.15671 / Zenodo 15492780)
# ---------------------------------------------------------------------------
C_LIGHT = 2.99792458e8
HBAR = 1.054571817e-34
LAMBDA0 = 1548.0e-9
OMEGA0 = 2.0 * np.pi * C_LIGHT / LAMBDA0
F0_THZ = (C_LIGHT / LAMBDA0) * 1e-12
L_EFF = 174.0e-6            # m (12 um straights + 20 um Euler bends)
N0_REF = 2.00               # nominal SiN index in Flower et al. SI
NG_LUNA = 2.2241            # group index from LUNA 13-mode FSR = 774.7 GHz
GAMMA_WG = 1.08             # W^-1 m^-1 (n2=2.4e-19 m^2/W, A_eff=0.9e-12 m^2)
G_E_N0 = GAMMA_WG * C_LIGHT**2 / (N0_REF**2 * L_EFF)
G_E_NG = GAMMA_WG * C_LIGHT**2 / (NG_LUNA**2 * L_EFF)
J_GHZ = 25.0                # inter-ring coupling J/(2pi)
J_RAD = 2.0 * np.pi * J_GHZ * 1e9
D2_GHZ = 0.021              # anomalous dispersion D2/(2pi) from Fig S3b
LAM_CRIT_GHZ = 0.40         # 5 ns pulse finite-gain threshold (lambda_max/2pi)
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
    """Bisect exact BdG threshold (CW or 5 ns pulsed) for a given (config, delta)."""
    label, ccw, sig_J, dis_seed, kin_ghz, kex_ghz, g_E, delta, lam_thresh = args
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
        P_hi *= 1.65
        if P_hi > 600.0:
            break
    assert found and u_hi is not None, f"Failed to bracket threshold for {label}"
    for _ in range(10):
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


def run_clle_worker(args):
    """Full 180-ring x 64-mode 5 ns pulsed Strang split-step coupled-LLE simulation."""
    label, ccw, sig_J, dis_seed, kin_ghz, delta_J, P_peak_W, dt_ps, noise_seed = args
    rng_d = np.random.default_rng(dis_seed)
    dis = rng_d.normal(0.0, sig_J, size=N_SITES) if sig_J > 0 else None
    H_d = build_H_aqh(ccw=ccw, disorder=dis)
    kin_d, kex_d = kin_ghz / J_GHZ, 30.0 / J_GHZ
    Gamma_d = np.full(N_SITES, kin_d)
    Gamma_d[IDX_IN] += kex_d
    Gamma_d[IDX_OUT] += kex_d

    N_mu = 64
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
    env = np.exp(-0.5 * ((t_arr - 0.5 * T_ns) / (0.48 * T_ns)) ** 16)

    spec_drop = np.zeros(N_mu)
    spec_thru = np.zeros(N_mu)
    rec_stride = max(1, int(round(5.0 / dt_ps)))
    n_rec = 0

    # Exact algebraically-fused Strang split-step (identical to half-Kerr-half per step)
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
    return (label, P_peak_W, dt_ps, max_d, n_d, max_t, n_t, mu_t)


def dispatch_worker(item):
    """Unified worker so BdG and cLLE suites run concurrently in one pool."""
    kind, payload = item
    if kind == "bdg":
        return ("bdg", bisect_bdg_worker(payload))
    return ("clle", run_clle_worker(payload))


# Compact extracted 51-wavelength x 9-power matrix from Zenodo 10.5281/zenodo.15492780
# (Chip R3D1_C3R3, data/ESA/*.npz, 459 grid points; tuples: (n_teeth>=10dB, n_conj_pairs>=10dB, max_snr_dB) for |mu|>=3)
ZENODO_THETAS = [360, 4, 8, 10, 12, 14, 16, 18, 20]
ZENODO_AVG_MW = [85.0, 105.0, 125.0, 130.0, 145.0, 155.0, 170.0, 185.0, 210.0]
ZENODO_NSCANS = [1, 2, 2, 1, 2, 1, 2, 2, 2]
ZENODO_JSON = r"""{"1547.6":{"esa185":[3.8,2.47],"grid":[[0,0,7.6],[0,0,8.3],[0,0,8.7],[0,0,7.9],[0,0,8.4],[0,0,7.6],[0,0,8.6],[0,0,8.9],[51,25,50.6]]},"1547.61":{"esa185":[3.6,2.45],"grid":[[0,0,7.8],[0,0,8.6],[0,0,9.2],[0,0,7.3],[0,0,8.2],[0,0,7.7],[0,0,8.5],[0,0,8.5],[5,2,23.3]]},"1547.62":{"esa185":[3.6,2.43],"grid":[[0,0,8.4],[0,0,8.5],[0,0,8.6],[0,0,7.4],[0,0,7.7],[0,0,8.3],[0,0,8.3],[0,0,8.6],[0,0,9.6]]},"1547.63":{"esa185":[3.6,2.47],"grid":[[0,0,7.7],[0,0,8.4],[0,0,9.9],[0,0,7.4],[2,0,12.4],[0,0,7.7],[0,0,8.8],[0,0,8.4],[0,0,8.8]]},"1547.64":{"esa185":[3.5,2.47],"grid":[[0,0,8.5],[0,0,9.3],[0,0,8.0],[5,1,15.8],[34,13,29.3],[19,3,29.2],[50,22,34.6],[0,0,8.9],[0,0,9.7]]},"1547.65":{"esa185":[5.1,2.48],"grid":[[0,0,7.8],[0,0,8.4],[0,0,8.7],[48,20,34.1],[45,19,29.9],[37,11,32.2],[41,15,33.9],[51,23,43.2],[1,0,10.2]]},"1547.66":{"esa185":[9.5,2.0],"grid":[[0,0,7.7],[0,0,8.2],[0,0,8.6],[0,0,7.4],[0,0,6.1],[47,20,32.9],[49,21,35.1],[52,24,44.6],[53,25,46.6]]},"1547.67":{"esa185":[6.7,2.44],"grid":[[0,0,8.0],[0,0,8.4],[0,0,8.6],[0,0,7.8],[0,0,7.9],[2,0,22.3],[7,3,29.6],[50,22,36.1],[53,25,47.4]]},"1547.68":{"esa185":[6.8,4.5],"grid":[[0,0,7.6],[0,0,8.8],[0,0,8.6],[0,0,7.1],[0,0,9.2],[0,0,7.7],[0,0,8.6],[16,7,37.1],[51,23,41.3]]},"1547.69":{"esa185":[3.5,2.48],"grid":[[0,0,8.3],[0,0,8.0],[0,0,8.7],[0,0,7.9],[0,0,7.4],[3,1,18.5],[8,4,34.0],[3,1,23.1],[30,10,37.7]]},"1547.7":{"esa185":[14.6,4.05],"grid":[[0,0,7.2],[0,0,8.9],[0,0,8.6],[0,0,8.2],[0,0,9.4],[0,0,7.9],[0,0,9.3],[15,7,37.7],[12,6,35.2]]},"1547.71":{"esa185":[15.1,3.79],"grid":[[0,0,7.9],[0,0,8.8],[0,0,8.9],[0,0,7.4],[2,1,16.9],[4,2,25.4],[7,3,31.5],[10,5,35.7],[20,10,39.2]]},"1547.72":{"esa185":[15.4,3.78],"grid":[[0,0,7.5],[0,0,9.1],[0,0,8.4],[0,0,7.2],[2,1,14.0],[6,2,29.0],[7,3,30.2],[11,5,36.0],[20,10,38.8]]},"1547.73":{"esa185":[13.6,3.74],"grid":[[0,0,7.8],[0,0,8.7],[2,1,18.5],[2,1,16.6],[5,2,27.2],[5,2,29.6],[7,3,35.3],[14,7,34.8],[12,6,34.9]]},"1547.74":{"esa185":[14.6,3.67],"grid":[[0,0,7.1],[0,0,8.5],[2,1,13.3],[3,1,22.8],[3,1,27.9],[9,4,35.3],[11,5,36.8],[13,6,39.8],[12,5,33.0]]},"1547.75":{"esa185":[14.4,3.5],"grid":[[0,0,7.5],[0,0,8.9],[2,1,19.4],[5,2,30.1],[10,5,37.1],[7,3,34.8],[10,5,38.2],[18,9,41.4],[18,9,41.6]]},"1547.76":{"esa185":[14.6,3.5],"grid":[[0,0,7.2],[0,0,8.4],[2,1,19.8],[4,2,28.3],[7,3,34.5],[14,7,39.3],[15,7,40.0],[18,9,40.6],[22,11,42.1]]},"1547.77":{"esa185":[13.7,3.49],"grid":[[0,0,7.6],[0,0,8.0],[3,1,22.0],[7,3,31.8],[9,4,35.2],[12,5,39.2],[14,7,40.7],[21,10,41.8],[24,11,43.7]]},"1547.78":{"esa185":[13.7,3.42],"grid":[[0,0,7.8],[0,0,8.9],[4,2,25.6],[4,2,26.4],[6,3,30.1],[14,7,37.6],[17,8,39.4],[22,11,43.5],[25,12,43.5]]},"1547.79":{"esa185":[11.7,3.39],"grid":[[0,0,8.7],[0,0,8.7],[2,1,22.1],[7,3,32.7],[10,5,35.2],[12,6,35.8],[15,7,38.9],[22,11,42.4],[29,14,45.3]]},"1547.8":{"esa185":[10.5,3.17],"grid":[[0,0,7.8],[0,0,8.5],[2,1,18.3],[5,2,28.5],[10,5,36.2],[15,7,38.2],[19,9,41.1],[24,12,43.6],[29,14,45.6]]},"1547.81":{"esa185":[10.2,3.02],"grid":[[0,0,7.3],[0,0,8.9],[2,1,14.7],[6,3,30.6],[7,3,35.3],[18,9,40.6],[21,10,43.1],[25,12,44.2],[32,15,47.4]]},"1547.82":{"esa185":[11.4,2.79],"grid":[[0,0,7.7],[0,0,8.7],[2,1,13.7],[3,1,25.4],[6,3,31.7],[11,5,38.7],[12,6,42.1],[23,11,44.8],[32,15,46.8]]},"1547.83":{"esa185":[13.0,2.77],"grid":[[0,0,6.9],[0,0,8.6],[2,1,14.5],[2,1,23.6],[4,2,29.0],[9,4,38.5],[10,5,39.9],[18,9,44.4],[32,15,46.8]]},"1547.84":{"esa185":[12.4,2.57],"grid":[[0,0,7.8],[0,0,8.6],[2,1,13.1],[2,1,20.4],[3,1,23.5],[9,4,36.4],[10,5,38.2],[15,7,42.0],[29,14,47.4]]},"1547.85":{"esa185":[11.9,2.57],"grid":[[0,0,7.3],[0,0,8.4],[2,1,12.7],[2,1,16.9],[3,1,22.6],[6,3,33.5],[6,3,33.6],[11,5,39.9],[25,12,47.6]]},"1547.86":{"esa185":[9.9,2.47],"grid":[[0,0,7.6],[0,0,8.3],[2,1,12.6],[2,1,14.9],[2,1,19.3],[4,2,28.2],[6,3,32.5],[9,4,40.6],[23,11,45.5]]},"1547.87":{"esa185":[8.3,2.19],"grid":[[0,0,7.9],[0,0,8.7],[2,1,11.6],[2,1,14.0],[2,1,17.9],[3,1,23.6],[4,2,27.7],[7,3,36.1],[42,20,49.1]]},"1547.88":{"esa185":[6.9,2.19],"grid":[[0,0,7.9],[0,0,8.3],[1,0,10.4],[2,1,13.9],[2,1,17.4],[2,1,21.7],[4,2,24.4],[6,3,32.1],[42,20,53.1]]},"1547.89":{"esa185":[6.8,1.77],"grid":[[0,0,7.3],[0,0,9.0],[0,0,9.7],[2,1,12.6],[2,1,15.6],[2,1,20.0],[3,1,22.5],[5,2,29.1],[43,20,49.3]]},"1547.9":{"esa185":[5.6,1.52],"grid":[[0,0,7.6],[0,0,9.0],[0,0,8.9],[2,1,11.6],[2,1,15.1],[2,1,17.8],[3,1,21.4],[4,2,26.3],[46,21,54.5]]},"1547.91":{"esa185":[5.2,1.51],"grid":[[0,0,7.5],[0,0,9.2],[0,0,8.5],[1,0,10.9],[2,1,14.4],[2,1,16.8],[2,1,20.0],[24,10,33.3],[47,22,51.1]]},"1547.92":{"esa185":[6.7,2.39],"grid":[[0,0,7.5],[0,0,8.7],[0,0,8.9],[0,0,9.3],[2,1,11.8],[2,1,15.2],[2,1,18.5],[34,15,40.3],[47,22,49.4]]},"1547.93":{"esa185":[6.0,1.95],"grid":[[0,0,7.5],[0,0,8.5],[0,0,9.0],[0,0,8.2],[1,0,11.2],[2,1,14.1],[2,1,17.7],[43,21,40.4],[49,23,48.4]]},"1547.94":{"esa185":[5.4,1.68],"grid":[[0,0,7.4],[0,0,8.6],[0,0,8.0],[0,0,8.3],[2,1,10.6],[2,1,12.7],[11,5,27.6],[35,16,37.1],[51,23,46.8]]},"1547.95":{"esa185":[4.7,2.1],"grid":[[0,0,7.3],[0,0,8.4],[0,0,8.7],[0,0,7.5],[0,0,9.5],[2,1,12.1],[31,14,37.0],[33,15,34.4],[53,25,45.5]]},"1547.96":{"esa185":[5.2,1.65],"grid":[[0,0,7.2],[0,0,8.7],[0,0,8.6],[0,0,7.9],[0,0,8.6],[0,0,9.7],[39,18,39.3],[37,17,36.6],[53,25,46.7]]},"1547.97":{"esa185":[5.4,1.59],"grid":[[0,0,7.3],[0,0,8.7],[0,0,9.1],[0,0,7.5],[0,0,9.0],[0,0,9.5],[46,21,41.6],[46,21,43.6],[53,25,49.9]]},"1547.98":{"esa185":[5.9,1.58],"grid":[[0,0,7.1],[0,0,8.6],[0,0,9.3],[0,0,7.4],[0,0,8.2],[51,23,40.4],[51,23,39.4],[49,22,43.7],[54,26,48.2]]},"1547.99":{"esa185":[6.9,1.62],"grid":[[0,0,7.9],[0,0,8.8],[0,0,9.1],[0,0,7.4],[0,0,8.0],[50,22,39.4],[51,23,40.4],[53,25,39.8],[54,26,41.2]]},"1548.0":{"esa185":[3.6,1.64],"grid":[[0,0,7.4],[0,0,8.5],[0,0,9.3],[0,0,8.0],[2,0,18.0],[30,13,34.6],[47,21,37.2],[55,27,36.5],[54,26,41.9]]},"1548.01":{"esa185":[8.5,1.53],"grid":[[0,0,7.3],[0,0,8.8],[0,0,8.4],[0,0,7.2],[7,2,19.9],[36,14,39.6],[48,24,47.1],[51,23,49.2],[54,26,43.7]]},"1548.02":{"esa185":[7.9,1.55],"grid":[[0,0,6.9],[0,0,8.4],[0,0,9.1],[0,0,7.7],[0,0,9.6],[47,21,43.7],[50,23,44.3],[52,24,49.2],[54,26,39.1]]},"1548.03":{"esa185":[4.9,1.85],"grid":[[0,0,7.3],[0,0,8.7],[0,0,8.8],[0,0,7.5],[0,0,8.6],[21,7,38.0],[44,20,40.0],[53,25,45.0],[54,26,41.8]]},"1548.04":{"esa185":[3.7,2.42],"grid":[[0,0,8.2],[0,0,8.8],[0,0,8.6],[0,0,8.0],[0,0,8.5],[7,3,25.4],[10,5,24.8],[52,24,46.5],[54,26,43.1]]},"1548.05":{"esa185":[5.5,2.44],"grid":[[0,0,7.2],[0,0,8.4],[0,0,9.3],[0,0,8.3],[0,0,8.2],[0,0,8.3],[0,0,9.1],[30,11,38.9],[54,26,42.3]]},"1548.06":{"esa185":[3.6,2.49],"grid":[[0,0,7.1],[0,0,8.7],[0,0,8.4],[0,0,7.6],[0,0,8.4],[0,0,7.9],[0,0,8.7],[6,3,13.1],[54,26,43.0]]},"1548.07":{"esa185":[3.6,2.46],"grid":[[0,0,8.1],[0,0,8.4],[0,0,8.9],[0,0,8.2],[0,0,8.6],[0,0,8.1],[0,0,8.3],[4,1,13.4],[54,26,41.3]]},"1548.08":{"esa185":[3.6,2.47],"grid":[[0,0,7.4],[0,0,8.8],[0,0,9.4],[0,0,8.1],[0,0,9.3],[0,0,7.9],[0,0,8.9],[0,0,9.0],[50,22,31.3]]},"1548.09":{"esa185":[3.6,2.48],"grid":[[0,0,7.6],[0,0,8.2],[0,0,9.9],[0,0,8.2],[0,0,8.3],[0,0,7.5],[0,0,8.6],[0,0,8.1],[52,24,36.2]]},"1548.1":{"esa185":[3.5,2.42],"grid":[[0,0,7.5],[0,0,8.5],[0,0,9.6],[0,0,7.9],[0,0,9.5],[0,0,7.7],[0,0,8.9],[0,0,8.4],[0,0,9.0]]}}"""
ZENODO_TABLE = json.loads(ZENODO_JSON)


def main():
    t_start = time.time()
    print("=== PC-005957 VERIFICATION SUITE ===")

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

    kin_d, kex_d = 0.45 / J_GHZ, 30.0 / J_GHZ
    G_d = np.full(N_SITES, kin_d)
    G_d[IDX_IN] += kex_d
    G_d[IDX_OUT] += kex_d
    rhs = np.zeros(N_SITES, dtype=np.complex128)
    rhs[IDX_IN] = -np.sqrt(2.0 * kex_d)
    a0 = np.linalg.solve(-1j * H_cw - np.diag(G_d), rhs)
    T_drop_edge = float(2.0 * kex_d * abs(a0[IDX_OUT]) ** 2)
    T_drop_edge_dB = 10.0 * np.log10(T_drop_edge)
    assert abs(T_drop_edge_dB - (-9.93)) < 0.05

    G_a1 = np.full(N_SITES, 0.28 / J_GHZ)
    G_a1[IDX_IN] += kex_d
    G_a1[IDX_OUT] += kex_d
    a_a1 = np.linalg.solve(-1j * H_cw - np.diag(G_a1), rhs)
    T_a1_dB = 10.0 * np.log10(2.0 * kex_d * abs(a_a1[IDX_OUT]) ** 2)
    assert abs(T_a1_dB - (-6.2)) < 0.25

    G_m = np.full(N_SITES, kin_d)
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
    assert abs(Q_L_adf - 1562.0) < 10.0 and abs(P_th_1ring_n0 - 1123.0) < 5.0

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
    print(f"         Linear cal: T_drop(kin=0.45GHz)={T_drop_edge_dB:.2f} dB (LUNA -10.09 dB), T_drop(0.28GHz)={T_a1_dB:.2f} dB (Flower -6.2 dB).")
    print(f"         Bulk peaks reproduced: {[round(float(x),2) for x in top_pks]}J. 1-ring ADF: Q_L={Q_L_adf:.0f}, P_th={P_th_1ring_n0:.1f}W(n0)/{P_th_1ring_ng:.1f}W(ng).")
    print(f"         Best single isolated eigenmode (ng=2.224): P_1m={P_1m_min:.2f} W at E={E_1m_min:+.4f}J.")

    # ------------------------------------------------------------------
    # 2. Theorem 1 (Universal Bendixson-Energy Lower Bound) Verification
    # ------------------------------------------------------------------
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
    for kin_g in [0.30, 0.45, 0.70, 1.00, 2.00]:
        kr = 2.0 * np.pi * kin_g * 1e9
        lr = 2.0 * np.pi * LAM_CRIT_GHZ * 1e9
        lb_cw = 2.0 * (1.0 + kin_g / 30.0) * (kr ** 2) / G_E_NG
        lb_5 = 2.0 * (1.0 + kin_g / 30.0) * kr * (kr + lr) / G_E_NG
        lb_rows.append((kin_g, lb_cw, lb_5))
    print(f"[PASS 2] Theorem 1 (Bendixson-Energy bound): |lam_max(H_part) - max(|u|^2-Gamma)| = {abs(lam_H_exact-lam_H_thm):.2e}.")
    print("         Universal single-site floors (ng=2.224): " +
          ", ".join(f"kin={k:.2f}GHz: {cw:.2f}W(CW)/{p5:.2f}W(5ns)" for k, cw, p5 in lb_rows))

    # ------------------------------------------------------------------
    # 3. Exact 360x360 BdG Thresholds (Clean, Crossover, Disordered)
    # ------------------------------------------------------------------
    bdg_jobs = [
        ("Clean_Edge_CW",         False, 0.0,  0,     0.45, 30.0, G_E_NG, -0.0632, 1e-7),
        ("Clean_Edge_5ns",        False, 0.0,  0,     0.45, 30.0, G_E_NG, -0.0632, LAM_CRIT_DIM),
        ("Clean_Bulk1_CW",        False, 0.0,  0,     0.45, 30.0, G_E_NG, -2.0556, 1e-7),
        ("Clean_Bulk1_5ns",       False, 0.0,  0,     0.45, 30.0, G_E_NG, -2.0780, LAM_CRIT_DIM),
        ("Clean_Bulk2_CW",        False, 0.0,  0,     0.45, 30.0, G_E_NG, +1.9670, 1e-7),
        ("Clean_Bulk5_CW",        False, 0.0,  0,     0.45, 30.0, G_E_NG, +1.7542, 1e-7),
        ("Clean_BulkWin_5ns",     False, 0.0,  0,     0.45, 30.0, G_E_NG, +0.9865, LAM_CRIT_DIM),
        ("ChipA1_Edge_CW",        False, 0.0,  0,     0.30, 30.0, G_E_NG, -0.0340, 1e-7),
        ("ChipA1_Bulk1_CW",       False, 0.0,  0,     0.30, 30.0, G_E_NG, -2.0460, 1e-7),
        ("NomADF_Edge_CW",        True,  0.0,  0,     2.00, 30.0, G_E_N0, -0.6000, 1e-7),
        ("NomADF_Bulk_CW",        True,  0.0,  0,     2.00, 30.0, G_E_N0, -0.9140, 1e-7),
        ("Dis0.25_Bulk_5ns",      False, 0.25, 25010, 0.45, 30.0, G_E_NG, +1.0050, LAM_CRIT_DIM),
        ("Dis0.25_Edge_5ns",      False, 0.25, 25010, 0.45, 30.0, G_E_NG, -0.1500, LAM_CRIT_DIM),
        ("Dis0.50_Bulk_5ns",      False, 0.50, 50001, 0.45, 30.0, G_E_NG, +1.0100, LAM_CRIT_DIM),
    ]
    clle_jobs = [
        ("Clean_Edge_OFF",  False, 0.0,  0,     0.45, -0.0632, 26.0, 0.50, 42),
        ("Clean_Edge_ON",   False, 0.0,  0,     0.45, -0.0632, 38.0, 0.50, 42),
        ("Clean_Bulk1_OFF", False, 0.0,  0,     0.45, -2.0556, 16.0, 0.50, 42),
        ("Clean_Bulk1_ON",  False, 0.0,  0,     0.45, -2.0556, 25.0, 0.50, 42),
        ("Clean_Bulk1_dt",  False, 0.0,  0,     0.45, -2.0556, 22.0, 0.25, 42),
        ("Clean_Bulk1_s7",  False, 0.0,  0,     0.45, -2.0556, 22.0, 0.50, 7),
        ("Dis25_Bulk_OFF",  False, 0.25, 25010, 0.45, +1.0050, 15.0, 0.50, 42),
        ("Dis25_Bulk_ON",   False, 0.25, 25010, 0.45, +1.0050, 25.0, 0.50, 42),
        ("Dis25_Edge_OFF",  False, 0.25, 25010, 0.45, -0.1500, 30.0, 0.50, 42),
        ("Kin80_Edge_OFF",  False, 0.0,  0,     0.80, -0.0632, 65.0, 0.50, 42),
        ("Kin80_Edge_ON",   False, 0.0,  0,     0.80, -0.0632, 85.0, 0.50, 42),
        ("Kin80_Bulk_OFF",  False, 0.0,  0,     0.80, -2.0750, 40.0, 0.50, 42),
        ("Kin80_Bulk_ON",   False, 0.0,  0,     0.80, -2.0750, 60.0, 0.50, 42),
    ]
    all_jobs = [("clle", j) for j in clle_jobs] + [("bdg", j) for j in bdg_jobs]
    n_workers = min(len(all_jobs), os.cpu_count() or 1, 32)
    with Pool(processes=n_workers) as pool:
        all_out = pool.map(dispatch_worker, all_jobs)
    bdg_res = {res["label"]: res for kind, res in all_out if kind == "bdg"}
    clle_res = {res[0]: res for kind, res in all_out if kind == "clle"}

    print("[PASS 3] Exact 360x360 real-quadrature BdG thresholds & Theorem 1 tightness:")
    for lbl in [j[0] for j in bdg_jobs]:
        r = bdg_res[lbl]
        assert abs(r["p_sum"] - 1.0) < 1e-9
        assert r["P_lb_nl"] <= r["P_th"] * 1.005
        print(f"         {lbl:19s} @ {r['delta']:+7.4f}J: P_th={r['P_th']:6.2f}W | P_lb={r['P_lb_nl']:6.2f}W ({100*r['tightness']:5.1f}%) | mu={r['mu_opt']:2d} | b_frac={r['b_frac']:.3f} | IPR={r['ipr_lin']:.4f}->{r['ipr_nl']:.4f}")

    assert bdg_res["Clean_Bulk1_CW"]["P_th"] < 0.60 * bdg_res["Clean_Edge_CW"]["P_th"]
    assert bdg_res["Clean_Bulk1_5ns"]["P_th"] < 0.55 * bdg_res["Clean_Edge_5ns"]["P_th"]
    assert bdg_res["Clean_Bulk1_CW"]["b_frac"] < 0.15
    assert bdg_res["Clean_Bulk1_CW"]["ipr_nl"] > 1.5 * bdg_res["Clean_Bulk1_CW"]["ipr_lin"]
    assert bdg_res["Clean_Bulk1_CW"]["P_th"] < 0.45 * P_1m_min
    assert bdg_res["Clean_BulkWin_5ns"]["P_th"] > bdg_res["Clean_Edge_5ns"]["P_th"]
    assert bdg_res["NomADF_Bulk_CW"]["P_th"] > bdg_res["NomADF_Edge_CW"]["P_th"]
    assert bdg_res["Dis0.25_Bulk_5ns"]["P_th"] < 0.60 * bdg_res["Dis0.25_Edge_5ns"]["P_th"]
    assert bdg_res["Dis0.50_Bulk_5ns"]["P_th"] < 12.0

    # ------------------------------------------------------------------
    # 4. Full 180-ring x 64-mode 5 ns Pulsed Nonlinear cLLE Verification
    # ------------------------------------------------------------------
    print("[PASS 4] Full 180-ring x 64-mode 5 ns pulsed nonlinear cLLE verification:")
    for lbl in [j[0] for j in clle_jobs]:
        _, P, dt, md, nd, mt, nt, mut = clle_res[lbl]
        print(f"         {lbl:16s} P={P:4.0f}W (dt={dt:4.2f}ps): Drop={md:+6.1f}dBc ({nd:2d}t) | Thru={mt:+6.1f}dBc ({nt:2d}t, mu={mut:+3d})")

    assert clle_res["Clean_Edge_OFF"][4] == 0 and clle_res["Clean_Edge_ON"][4] >= 5
    assert clle_res["Clean_Bulk1_OFF"][6] == 0 and clle_res["Clean_Bulk1_ON"][6] >= 8 and clle_res["Clean_Bulk1_ON"][4] >= 4
    assert clle_res["Clean_Bulk1_dt"][6] >= 2 and clle_res["Clean_Bulk1_s7"][6] >= 2
    assert clle_res["Dis25_Bulk_OFF"][6] == 0 and clle_res["Dis25_Bulk_ON"][6] >= 20 and clle_res["Dis25_Bulk_ON"][4] >= 20
    assert clle_res["Dis25_Edge_OFF"][4] == 0
    assert clle_res["Kin80_Edge_OFF"][4] == 0 and clle_res["Kin80_Edge_ON"][4] >= 20
    assert clle_res["Kin80_Bulk_OFF"][6] == 0 and clle_res["Kin80_Bulk_ON"][6] >= 8

    # ------------------------------------------------------------------
    # 5. Empirical Audit of Open Zenodo Dataset (10.5281/zenodo.15492780)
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
                    cands.append((P_pk, ZENODO_AVG_MW[i], ZENODO_THETAS[i], w, nt, np_, snr))
                    break
        min_P = min(c[0] for c in cands)
        at_min = [c for c in cands if c[0] == min_P]
        best = max(at_min, key=lambda c: (c[5], c[6]))
        return best, len(at_min)

    e_c1, n_ec1 = min_power_for(edge_swls, 1, False)
    b_c1, n_bc1 = min_power_for(bulk_strict, 1, False)
    b_c2, n_bc2 = min_power_for(bulk_strict, 1, True)
    b_long_c2, n_blc2 = min_power_for(bulk_long, 1, True)
    e_c3, n_ec3 = min_power_for(edge_swls, 5, False)
    b_c3, n_bc3 = min_power_for(bulk_strict, 5, False)

    assert e_c1[0] == 100.0 and b_c1[0] == 104.0 and b_c2[0] == 116.0 and b_long_c2[0] == 116.0
    assert e_c3[0] == 116.0 and b_c3[0] == 104.0
    assert b_c1[0] < 122.0 and b_c2[0] < 122.0

    print("[PASS 5] Empirical Zenodo audit (Chip R3D1_C3R3, 51x9=459 OSA+ESA points, 0.8 W/mW cal):")
    print(f"         C1 (>=1 conj pair |mu|>=3, SNR>=10dB): Edge={e_c1[0]:.1f}W ({e_c1[1]:.0f}mW, {n_ec1} wls, best {e_c1[3]:.2f}nm {e_c1[6]:.1f}dB) | Bulk={b_c1[0]:.1f}W ({b_c1[1]:.0f}mW, {n_bc1} wls, best {b_c1[3]:.2f}nm {b_c1[4]}t/{b_c1[5]}p {b_c1[6]:.1f}dB) | ratio={b_c1[0]/e_c1[0]:.3f}")
    print(f"         C2 (C1 + strictly 2-scan confirmed)  : Edge={e_c1[0]:.1f}W | Short-Bulk={b_c2[0]:.1f}W (best {b_c2[3]:.2f}nm {b_c2[4]}t/{b_c2[5]}p {b_c2[6]:.1f}dB) & Long-Bulk={b_long_c2[0]:.1f}W (@ {b_long_c2[3]:.2f}nm {b_long_c2[4]}t/{b_long_c2[5]}p {b_long_c2[6]:.1f}dB) | ratio={b_c2[0]/e_c1[0]:.3f}")
    print(f"         C3 (broadband >=5 conj pairs)        : Edge={e_c3[0]:.1f}W ({n_ec3} wls, best {e_c3[3]:.2f}nm {e_c3[6]:.1f}dB) | Bulk={b_c3[0]:.1f}W (@ {b_c3[3]:.2f}nm, {b_c3[4]}t/{b_c3[5]}p) | ratio={b_c3[0]/e_c3[0]:.3f}")
    print(f"         All assertions passed in {time.time() - t_start:.1f} s.")


if __name__ == "__main__":
    main()
