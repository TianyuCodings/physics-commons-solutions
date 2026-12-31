#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000831 (Revision Round 2):
  "Self-tuning mechanisms for critical avalanche dynamics in cortical networks"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no numba).
Reproduces every analytical identity, threshold, phase boundary, avalanche perturbation
test, counterexample, fixed-J vs J-averaged audit, ODE trajectory, and stochastic spiking
simulation reported in SOLUTION.md and asserts all quantitative claims.
"""

import math
import time
import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.stats import chi2


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ==============================================================================
# MODULE 1: Exact Mathematical & 2D SPDE Structural Audit of Sun et al. (2025) /
#           di Santo et al. (2018) / Sipling, Zhang & Di Ventra (2026, 2604.21071)
# ==============================================================================

def fixed_point_sun(tau_D, b, a=1.0, c=1.0, h=1e-7, delta=0.004, xi_cap=None):
    """Exact homogeneous steady state and k=0 Jacobian of Sun et al. (2025) / di Santo et al. (2018)."""
    if xi_cap is None:
        f = lambda r: c * r**3 - b * r**2 + a * r - (delta * tau_D + h)
        r_s = brentq(f, 1e-12, 100.0)
        R_s = delta * tau_D / r_s
        inv_tau_R = 0.0
    else:
        inv_tau_R = delta / xi_cap
        R_of = lambda r: delta / (inv_tau_R + r / tau_D)
        f = lambda r: c * r**3 - b * r**2 + (a - R_of(r)) * r - h
        r_s = brentq(f, 1e-12, 100.0)
        R_s = R_of(r_s)
    J11 = b * r_s - 2.0 * c * r_s**2 - h / r_s
    J12 = r_s
    J21 = -R_s / tau_D
    J22 = -(inv_tau_R + r_s / tau_D)
    tr = J11 + J22
    det = J11 * J22 - J12 * J21
    return r_s, R_s, tr, det


def exact_Sk_sun(L, tau_D, b, a=1.0, c=1.0, D=1.0, h=1e-7, sigma=0.1, delta=0.004):
    """Exact linearized Lyapunov static structure factor S_rho(k) for Tr J(0) < 0."""
    r_s, R_s, tr, det = fixed_point_sun(tau_D, b, a=a, c=c, h=h, delta=delta)
    if tr >= 0.0:
        return None
    kx = 2.0 * np.pi * np.fft.fftfreq(L)
    ky = 2.0 * np.pi * np.fft.fftfreq(L)
    KX, KY = np.meshgrid(kx, ky, indexing="ij")
    mu_k = 2.0 * (1.0 - np.cos(KX)) + 2.0 * (1.0 - np.cos(KY))
    gamma_0 = 2.0 * c * r_s**2 - b * r_s + h / r_s
    nu = r_s / tau_D
    P_prime = 3.0 * c * r_s**2 - 2.0 * b * r_s + a
    gamma_k = gamma_0 + D * mu_k
    Sk = (sigma**2 / (2.0 * (gamma_k + nu))) * (1.0 + 2.0 * nu / (P_prime + D * mu_k))
    Cr = np.fft.ifft2(Sk).real
    Cn = Cr / Cr[0, 0]
    xi_1 = np.sqrt(D / (gamma_0 + nu))
    xi_2 = np.sqrt(D / P_prime)
    return {
        "r_s": r_s,
        "R_s": R_s,
        "tr": tr,
        "det": det,
        "xi_1": xi_1,
        "xi_2": xi_2,
        "var0": Cr[0, 0],
        "C_r": [float(Cn[r, 0]) for r in (1, 2, 4, 8)],
    }


def sim_sun_2d(
    L=32, tau_D=51.0, b=1.5, a=1.0, c=1.0, D=1.0, h=1e-7, delta=0.004,
    sigma=0.1, xi_cap=None, n_warm=6000, n_steps=9000, seed=7,
):
    """
    2D periodic Euler-Maruyama solver for Sun et al. (2025) Eqs. (1)-(2) with optional
    finite Tsodyks-Markram ceiling xi_cap (fixed delta = xi_cap / tau_R).
    Preserves the exact RNG sequence and discretization of the original submission.
    """
    rng = np.random.default_rng(seed)
    r_s, R_s, _, _ = fixed_point_sun(tau_D, b, a=a, c=c, h=h, delta=delta, xi_cap=xi_cap)
    rho = np.clip(rng.normal(min(r_s, 0.3), 0.05, (L, L)), 0.0, None)
    R = np.clip(rng.normal(min(R_s, 1.0), 0.05, (L, L)), 0.0, None)
    dt = 0.02
    sdt = math.sqrt(dt)
    inv_tau_R = 0.0 if xi_cap is None else (delta / xi_cap)
    sig_rho = sigma * sdt
    sig_R = (sigma / tau_D) * sdt

    buf = np.empty((L + 2, L + 2), dtype=np.float64)

    def step_once(rho, R):
        buf[1:-1, 1:-1] = rho
        buf[0, 1:-1] = rho[-1, :]
        buf[-1, 1:-1] = rho[0, :]
        buf[1:-1, 0] = rho[:, -1]
        buf[1:-1, -1] = rho[:, 0]
        lap = buf[:-2, 1:-1] + buf[2:, 1:-1] + buf[1:-1, :-2] + buf[1:-1, 2:] - 4.0 * rho
        drho = (
            (-a + R) * rho + b * rho * rho - c * rho * rho * rho + h + D * lap
        ) * dt + sig_rho * rng.standard_normal((L, L), dtype=np.float32)
        dR = (
            delta - inv_tau_R * R - R * rho / tau_D
        ) * dt - sig_R * rng.standard_normal((L, L), dtype=np.float32)
        return np.maximum(0.0, rho + drho), np.maximum(0.0, R + dR)

    for _ in range(n_warm):
        rho, R = step_once(rho, R)

    Sk = np.zeros((L, L))
    n_sk = 0
    m_rho = np.empty(n_steps)
    m_R = np.empty(n_steps)
    m_Rrho = np.empty(n_steps)
    for t in range(n_steps):
        rho, R = step_once(rho, R)
        m_rho[t] = rho.mean()
        m_R[t] = R.mean()
        m_Rrho[t] = (R * rho).mean()
        if t % 20 == 0:
            fk = np.fft.fft2(rho - rho.mean())
            Sk += (fk.real**2 + fk.imag**2) / (L * L)
            n_sk += 1

    Sk /= n_sk
    Cr = np.fft.ifft2(Sk).real
    Cn = Cr / Cr[0, 0] if Cr[0, 0] > 1e-12 else Cr
    x = m_rho - m_rho.mean()
    vx = np.var(x)
    max_lag = min(4500, n_steps // 2)
    lags = np.arange(1, max_lag + 1, 20)
    acf = np.array([np.mean(x[:-l] * x[l:]) / vx for l in lags]) if vx > 1e-14 else np.zeros(len(lags))
    return {
        "mean_rho": float(m_rho.mean()),
        "std_rho": float(m_rho.std()),
        "mean_R": float(m_R.mean()),
        "mean_Rrho": float(m_Rrho.mean()),
        "var0": float(Cr[0, 0]),
        "C_r": [float(Cn[r, 0]) for r in (1, 2, 4, 8)],
        "min_acf": float(acf.min()),
        "lag_min_acf": float(lags[np.argmin(acf)] * dt),
    }


def extract_avalanches(events_list, L, dt_sample, delta_tw=0.3):
    """
    Exact Sun et al. (2025) Sec. VI.B spatiotemporal avalanche extractor via union-find:
    upward threshold crossings (rho >= eps_th) chained across 4 nearest neighbors (and same site)
    within temporal window Delta_tw, returning sizes, durations, and percolation correlation
    length xi (Sun et al. Eq. 10).
    """
    n_ev = len(events_list)
    if n_ev == 0:
        return np.array([], dtype=np.int64), np.array([], dtype=np.float64), 0.0

    parent = list(range(n_ev))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj

    max_step_gap = int(round(delta_tw / dt_sample))
    last_ev = {}
    nbrs = ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0))
    for idx, (st, x, y) in enumerate(events_list):
        for dx, dy in nbrs:
            nx, ny = (x + dx) % L, (y + dy) % L
            prev = last_ev.get((nx, ny))
            if prev is not None and (st - prev[0]) <= max_step_gap:
                union(idx, prev[1])
        last_ev[(x, y)] = (st, idx)

    clusters = {}
    for idx, (st, x, y) in enumerate(events_list):
        clusters.setdefault(find(idx), []).append((st, x, y))

    sizes = []
    durs = []
    num_xi = 0.0
    den_xi = 0.0
    two_pi_over_L = 2.0 * math.pi / L
    for evs in clusters.values():
        s = len(evs)
        sizes.append(s)
        durs.append((evs[-1][0] - evs[0][0]) * dt_sample)
        if s >= 2:
            xs = np.array([e[1] for e in evs], dtype=np.float64)
            ys = np.array([e[2] for e in evs], dtype=np.float64)
            ang_x = two_pi_over_L * xs
            ang_y = two_pi_over_L * ys
            mx = math.atan2(float(np.sin(ang_x).mean()), float(np.cos(ang_x).mean())) / two_pi_over_L
            my = math.atan2(float(np.sin(ang_y).mean()), float(np.cos(ang_y).mean())) / two_pi_over_L
            dx = (xs - mx + 0.5 * L) % L - 0.5 * L
            dy = (ys - my + 0.5 * L) % L - 0.5 * L
            Rs2 = float(np.mean(dx * dx + dy * dy))
            num_xi += 2.0 * Rs2 * (s * s)
            den_xi += float(s * s)
        else:
            den_xi += 1.0
    xi = math.sqrt(num_xi / den_xi) if den_xi > 0.0 else 0.0
    return np.array(sizes, dtype=np.int64), np.array(durs, dtype=np.float64), xi


def fit_power_law_mle(sizes, smin=5):
    """Discrete Clauset-Shalizi-Newman approximate MLE exponent on sizes >= smin."""
    x = sizes[sizes >= smin]
    if len(x) < 20:
        return float("nan"), len(x)
    alpha = 1.0 + len(x) / float(np.sum(np.log(x / (smin - 0.5))))
    return float(alpha), int(len(x))


def sim_sun_2d_equilibrated(
    L=32, tau_D=51.0, b=1.5, a=1.0, c=1.0, D=1.0, h=1e-7, delta=0.004,
    sigma=0.1, xi_cap=None, dt=0.02, t_warm=500.0, t_meas=400.0,
    rho_init=0.1, R_init=0.7, eps_th=0.5, delta_tw=0.3, seed=11, perturb=None,
):
    """
    Equilibrated 2D SPDE runner computing spatial C(8), flux <R*rho>, and Sun et al. (2025)
    Sec. VI.B spatiotemporal avalanche statistics (with optional mid-run perturbation).
    """
    rng = np.random.default_rng(seed)
    R0_val = min(R_init, xi_cap) if xi_cap is not None else R_init
    rho = np.clip(rng.normal(rho_init, 0.05, (L, L)), 0.0, None)
    R = np.clip(rng.normal(R0_val, 0.05, (L, L)), 0.0, None)
    sdt = math.sqrt(dt)
    inv_tau_R = 0.0 if xi_cap is None else (delta / xi_cap)
    sig_rho = sigma * sdt
    sig_R = (sigma / tau_D) * sdt
    n_warm = int(round(t_warm / dt))
    n_meas = int(round(t_meas / dt))
    buf = np.empty((L + 2, L + 2), dtype=np.float64)
    a_cur, h_cur = a, h

    def step_once(rho, R, a_v, h_v):
        buf[1:-1, 1:-1] = rho
        buf[0, 1:-1] = rho[-1, :]
        buf[-1, 1:-1] = rho[0, :]
        buf[1:-1, 0] = rho[:, -1]
        buf[1:-1, -1] = rho[:, 0]
        lap = buf[:-2, 1:-1] + buf[2:, 1:-1] + buf[1:-1, :-2] + buf[1:-1, 2:] - 4.0 * rho
        drho = (
            (-a_v + R) * rho + b * rho * rho - c * rho * rho * rho + h_v + D * lap
        ) * dt + sig_rho * rng.standard_normal((L, L), dtype=np.float32)
        dR = (
            delta - inv_tau_R * R - R * rho / tau_D
        ) * dt - sig_R * rng.standard_normal((L, L), dtype=np.float32)
        rho_raw = rho + drho
        R_raw = R + dR
        l_rho = float(np.maximum(0.0, -rho_raw).mean()) / dt
        l_R = float(np.maximum(0.0, -R_raw).mean()) / dt
        return np.maximum(0.0, rho_raw), np.maximum(0.0, R_raw), l_rho, l_R

    for _ in range(n_warm):
        rho, R, _, _ = step_once(rho, R, a_cur, h_cur)

    above_prev = (rho >= eps_th)
    events = []
    Sk = np.zeros((L, L))
    n_sk = 0
    m_rho = np.empty(n_meas)
    m_R = np.empty(n_meas)
    m_Rrho = np.empty(n_meas)
    m_minR = np.empty(n_meas)
    m_lrho = np.empty(n_meas)
    m_lR = np.empty(n_meas)
    pert_step = int(round(perturb["t_pert"] / dt)) if perturb is not None else -1

    for t in range(n_meas):
        if t == pert_step:
            mode = perturb["mode"]
            if mode == "R_shock":
                R = R * perturb["val"]
            elif mode == "a_step":
                a_cur = perturb["val"]
            elif mode == "h_step":
                h_cur = perturb["val"]
        rho, R, l_rho, l_R = step_once(rho, R, a_cur, h_cur)
        m_rho[t] = rho.mean()
        m_R[t] = R.mean()
        m_Rrho[t] = (R * rho).mean()
        m_minR[t] = float(R.min())
        m_lrho[t] = l_rho
        m_lR[t] = l_R
        if perturb is None and t % 20 == 0:
            fk = np.fft.fft2(rho - rho.mean())
            Sk += (fk.real**2 + fk.imag**2) / (L * L)
            n_sk += 1
        above = (rho >= eps_th)
        cross = above & (~above_prev)
        if np.any(cross):
            xs, ys = np.nonzero(cross)
            for x, y in zip(xs.tolist(), ys.tolist()):
                events.append((t, x, y))
        above_prev = above

    if perturb is None:
        Sk /= n_sk
        Cr = np.fft.ifft2(Sk).real
        Cn = Cr / Cr[0, 0] if Cr[0, 0] > 1e-12 else Cr
        sz, _, xi = extract_avalanches(events, L, dt, delta_tw)
        al, _ = fit_power_law_mle(sz, smin=5)
        return {
            "mean_rho": float(m_rho.mean()),
            "std_rho": float(m_rho.std()),
            "mean_R": float(m_R.mean()),
            "mean_Rrho": float(m_Rrho.mean()),
            "C8": float(Cn[8, 0]),
            "n_av": int(len(sz)),
            "smax": int(sz.max()) if len(sz) else 0,
            "xi": float(xi),
            "alpha": float(al),
        }
    return events, m_rho, m_R, m_Rrho, m_minR, m_lrho, m_lR


def run_module_1():
    banner("MODULE 1: Structural & Avalanche Audit of Sun et al. (2025) / 2604.21071 (MILRO)")

    # --- Theorem 1A: Exact collapse of Sun et al. Sec. III truncated PDE (without replenishment) ---
    print("[1A] Truncated replenishment-free PDE (Sun et al. Sec. III Eq. 3): drho/dt = R*rho + D*lap(rho), dR/dt = -(1/tau_D)*R*rho")
    L, tau_D, D, dt = 32, 51.0, 1.0, 0.005
    rng = np.random.default_rng(123)
    rho0 = rng.uniform(0.05, 0.15, (L, L))
    R0 = rng.uniform(0.4, 0.6, (L, L))
    M0 = float(rho0.mean() + tau_D * R0.mean())
    rho = rho0.copy()
    R = R0.copy()
    Phi = np.zeros((L, L))
    for _ in range(20000):
        lap = (
            np.roll(rho, 1, 0) + np.roll(rho, -1, 0)
            + np.roll(rho, 1, 1) + np.roll(rho, -1, 1)
            - 4.0 * rho
        )
        drho = (R * rho + D * lap) * dt
        dR = -(R * rho / tau_D) * dt
        Phi += (rho + 0.5 * drho) * dt
        rho += drho
        R += dR
    R_id = R0 * np.exp(-Phi / tau_D)
    err_R = float(np.max(np.abs(R - R_id)))
    M_end = float(rho.mean() + tau_D * R.mean())
    err_M = abs(M_end - M0)
    print(f"  t=100.0: <rho>={rho.mean():.6f} (M0={M0:.6f}), std(rho)={rho.std():.3e}, max(R)={R.max():.3e}")
    print(f"  Exact identity max|R - R0*exp(-Phi/tau_D)| = {err_R:.3e}, conservation |M(t)-M0| = {err_M:.3e}")
    assert R.max() < 1e-18 and rho.std() < 1e-2 and err_R < 1e-18 and err_M < 1e-12

    # --- Theorem 1B-i: Exact Hopf threshold b_H(tau_D=51) and b=0 correlation-length shrinkage ---
    b_H = brentq(lambda bv: fixed_point_sun(51.0, bv)[2], 0.0, 1.0)
    R_SN = 1.0 - 1.5**2 / 4.0
    R_M = 1.0 - 2.0 * 1.5**2 / 9.0
    print(f"\n[1B-i] Bistable Landau potential (a=1, b=1.5, c=1): R_SN={R_SN:.4f}, R_M={R_M:.4f}, R_TC=1.0000")
    print(f"  Exact Hopf threshold at tau_D=51: b_H(51) = {b_H:.6f}")
    assert abs(fixed_point_sun(51.0, b_H)[2]) < 1e-12 and 0.449 < b_H < 0.450

    print("  Exact linearized correlation lengths at b=0.0 across tau_D (uniformly bounded, shrink as tau_D^-1/3):")
    xi1_prev = np.inf
    for td in (15.0, 30.0, 51.0, 77.0, 88.0):
        lin = exact_Sk_sun(32, td, 0.0)
        print(f"    tau_D={td:4.1f} | rho*={lin['r_s']:.4f} R*={lin['R_s']:.4f} | xi_1={lin['xi_1']:.4f} xi_2={lin['xi_2']:.4f} | C_lin(8)={lin['C_r'][3]:.4f}")
        assert lin["tr"] < 0.0 and lin["xi_1"] < xi1_prev
        xi1_prev = lin["xi_1"]

    # --- 2D SPDE b-sweep across b_H at tau_D = 51 ---
    print(f"\n[1B-ii] 2D SPDE (L=32, dt=0.02, tau_D=51) b-sweep across Hopf boundary b_H={b_H:.4f}:")
    spde_results = {}
    for bv in (0.0, 0.30, 0.60, 1.50):
        nw, ns = (7500, 10000) if bv >= 1.0 else (6000, 6000)
        res = sim_sun_2d(L=32, tau_D=51.0, b=bv, n_warm=nw, n_steps=ns, seed=7)
        lin = exact_Sk_sun(32, 51.0, bv)
        spde_results[bv] = res
        lin_str = f"{[round(v, 3) for v in lin['C_r']]}" if lin else "UNSTABLE (Tr>0)"
        print(
            f"  b={bv:4.2f} | <rho>={res['mean_rho']:.4f}+/-{res['std_rho']:.4f} <R>={res['mean_R']:.4f} "
            f"| sim C(1,2,4,8)={[round(v, 3) for v in res['C_r']]} | lin {lin_str} | min_ACF={res['min_acf']:+.3f}"
        )
    lin0 = exact_Sk_sun(32, 51.0, 0.0)
    for idx in range(3):
        assert abs(spde_results[0.0]["C_r"][idx] - lin0["C_r"][idx]) < 0.025
    assert spde_results[0.0]["C_r"][3] < 0.05
    assert spde_results[1.50]["C_r"][3] > 0.25
    assert spde_results[1.50]["std_rho"] > 20.0 * spde_results[0.0]["std_rho"]
    assert R_SN < spde_results[1.50]["mean_R"] < 1.0
    assert spde_results[1.50]["min_acf"] < -0.15

    res_b0_88 = sim_sun_2d(L=32, tau_D=88.0, b=0.0, n_warm=6000, n_steps=6000, seed=7)
    lin0_88 = exact_Sk_sun(32, 88.0, 0.0)
    print(
        f"  b=0.00, tau_D=88: sim C(1,2,4,8)={[round(v, 3) for v in res_b0_88['C_r']]} "
        f"| lin {[round(v, 3) for v in lin0_88['C_r']]} (shrinks vs tau_D=51)"
    )
    assert res_b0_88["C_r"][2] < spde_results[0.0]["C_r"][2]

    # --- Theorem 1B-iii: Exact finite-ceiling tau_D renormalization & 2D (xi_cap, tau_D) phase diagram ---
    print("\n[1B-iii] Finite Tsodyks-Markram Resource Ceiling: Exact tau_D-Renormalization & Pinch-Off Law:")
    sig2 = 0.1**2 / (8.0 * 1.0)
    R_mf = lambda r: r**2 - 1.5 * r + 1.0 + 3.0 * sig2 - (1e-7 + 1.5 * sig2) / r
    dR_mf = lambda r: 2.0 * r - 1.5 + (1e-7 + 1.5 * sig2) / (r * r)
    r1 = brentq(dR_mf, 1e-4, 0.2)
    r2 = brentq(dR_mf, 0.2, 1.5)
    R1, R2 = R_mf(r1), R_mf(r2)
    td_low_inf = R1 * r1 / 0.004
    td_high_inf = R2 * r2 / 0.004
    xi_pinch = (R1 * R2 * (r2 - r1)) / (R2 * r2 - R1 * r1)
    td_pinch = td_high_inf / (1.0 - R2 / xi_pinch)
    print(f"  Sun et al. MF turning points (sigma=0.1): down (rho_1={r1:.4f}, R_1={R1:.4f}, tau_D_low={td_low_inf:.2f}); up (rho_2={r2:.4f}, R_2={R2:.4f}, tau_D_high={td_high_inf:.2f})")
    print(f"  Exact MF ceiling pinch-off: xi_cap^min = {xi_pinch:.4f} (at tau_D* = {td_pinch:.2f})")
    for xi_v in (None, 5.0, 2.0, 1.2, 0.95):
        if xi_v is None:
            tl, th = td_low_inf, td_high_inf
            lbl = "inf"
        else:
            tl = td_low_inf / (1.0 - R1 / xi_v)
            th = td_high_inf / (1.0 - R2 / xi_v)
            lbl = f"{xi_v:.2f}"
        print(f"    xi_cap={lbl:4s} -> MF [tau_D_low, tau_D_high] = [{tl:6.2f}, {th:6.2f}]")
    assert 0.94 < xi_pinch < 0.96

    # (a) Direct reproduction of reviewer check using original n_warm=6000, n_steps=6000, seeds 11 & 1:
    print("\n  (a) Direct check with original protocol (n_warm=6000, n_steps=6000, seeds 11 & 1):")
    rev_check = {}
    for xi_v, td_v in ((2.0, 51.0), (2.0, 75.0), (5.0, 51.0), (5.0, 60.0)):
        c8s = []
        for s in (11, 1):
            r = sim_sun_2d(L=32, tau_D=td_v, b=1.5, xi_cap=xi_v, n_warm=6000, n_steps=6000, seed=s)
            c8s.append(r["C_r"][3])
        rev_check[(xi_v, td_v)] = c8s
        print(f"    xi_cap={xi_v:3.1f}, tau_D={td_v:4.1f} | C(8): seed11={c8s[0]:+.4f}, seed1={c8s[1]:+.4f}")
    assert abs(rev_check[(2.0, 51.0)][0]) < 0.02 and abs(rev_check[(2.0, 51.0)][1]) < 0.02
    assert rev_check[(2.0, 75.0)][0] > 0.12 and rev_check[(2.0, 75.0)][1] > 0.15
    assert rev_check[(5.0, 60.0)][0] > 0.12 and rev_check[(5.0, 60.0)][1] > 0.08

    # (b) Properly equilibrated (t_warm=500, t_meas=400) 2D (xi_cap, tau_D) phase-boundary & avalanche scan:
    print("\n  (b) Equilibrated 2D (xi_cap, tau_D) phase-boundary & avalanche audit (t_warm=500, t_meas=400, seed=11):")
    eq_cases = [
        (None,  15.0, "down"),
        (None,  51.0, "active"),
        (None,  88.0, "up"),
        (5.00,  60.0, "active"),
        (5.00,  95.0, "up"),
        (2.00,  51.0, "active"),
        (2.00,  75.0, "active"),
        (2.00, 115.0, "up"),
        (1.20, 120.0, "active"),
        (1.20, 150.0, "up"),
        (0.80, 175.0, "down"),
    ]
    eq_res = {}
    for xi_v, td_v, expect in eq_cases:
        res = sim_sun_2d_equilibrated(tau_D=td_v, xi_cap=xi_v, t_warm=500.0, t_meas=400.0, seed=11)
        eq_res[(xi_v, td_v)] = res
        lbl = "inf " if xi_v is None else f"{xi_v:4.2f}"
        print(
            f"    xi={lbl} tau_D={td_v:5.1f} ({expect:6s}) | <rho>={res['mean_rho']:.3f}+/-{res['std_rho']:.3f} "
            f"<R>={res['mean_R']:.3f} | C(8)={res['C8']:+.3f} | n_av={res['n_av']:4d} smax={res['smax']:4d} xi={res['xi']:5.2f}"
        )
        if expect == "active":
            assert res["xi"] > 12.0 and res["smax"] > 1000
        elif expect == "up":
            assert res["mean_rho"] > 0.70 and res["xi"] < 1.0
        elif expect == "down":
            assert res["mean_rho"] < 0.12 and res["xi"] < 1.0

    # Bistability hysteresis verification below xi_cap^min = 0.95 (at xi_cap = 0.80, tau_D = 220):
    hyst_lo = sim_sun_2d_equilibrated(tau_D=220.0, xi_cap=0.80, t_warm=500.0, t_meas=300.0, rho_init=0.1, R_init=0.8, seed=11)
    hyst_hi = sim_sun_2d_equilibrated(tau_D=220.0, xi_cap=0.80, t_warm=500.0, t_meas=300.0, rho_init=0.9, R_init=0.8, seed=11)
    print(
        f"    Hysteresis below pinch-off (xi=0.80, tau_D=220): "
        f"low IC -> <rho>={hyst_lo['mean_rho']:.3f} (xi={hyst_lo['xi']:.2f}); "
        f"high IC -> <rho>={hyst_hi['mean_rho']:.3f} (xi={hyst_hi['xi']:.2f})"
    )
    assert hyst_lo["mean_rho"] < 0.12 and hyst_hi["mean_rho"] > 0.75 and hyst_lo["xi"] < 1.0 and hyst_hi["xi"] < 1.0

    # --- Theorem 1B-iv: Stationary Flux Identity & Equilibrated Post-Perturbation Avalanche Recovery Audit ---
    print("\n[1B-iv] Stationary Flux Identity <R*rho>=delta*tau_D & Equilibrated Post-Perturbation Avalanche Audit")
    print("        (L=32, tau_D=51, delta*tau_D=0.204, t_warm=600, t_meas=1000, t_pert=400, seed=11):")
    r_pre, _, _, _ = fixed_point_sun(51.0, 1.5, a=1.0, h=1e-7)
    r_dep, _, _, _ = fixed_point_sun(51.0, 1.5, a=1.30, h=1e-7)
    r_ph, _, tr_ph, _ = fixed_point_sun(51.0, 1.5, a=1.0, h=0.08)
    r_dh, _, tr_dh, _ = fixed_point_sun(51.0, 1.5, a=1.0, h=0.04)
    print(f"  Deterministic FP: a:1.00->1.30 shifts rho* {r_pre:.4f}->{r_dep:.4f} ({100*(r_dep/r_pre-1):+.1f}%)")
    print(f"  Deterministic FP: h:0.08->0.04 shifts rho* {r_ph:.4f}->{r_dh:.4f} ({100*(r_dh/r_ph-1):+.1f}%), Tr J(0) {tr_ph:+.4f}->{tr_dh:+.4f}")

    windows = [("PRE  [0,400]  ", 0, 400), ("MID  [480,600]", 480, 600), ("LATE [600,1000]", 600, 1000)]
    pert_cases = [
        ("Transient R-shock (R->0.15*R, 2604.21071 Sec. III.3)", dict(a=1.0, h=1e-7), dict(t_pert=400.0, mode="R_shock", val=0.15)),
        ("Sustained a-step (a: 1.00->1.30, fixed delta,tau_D)", dict(a=1.0, h=1e-7), dict(t_pert=400.0, mode="a_step", val=1.30)),
        ("Sustained high-h step (h: 0.08->0.04)",               dict(a=1.0, h=0.08), dict(t_pert=400.0, mode="h_step", val=0.04)),
        ("Sustained low-h step (h: 1e-7->5e-8)",                dict(a=1.0, h=1e-7), dict(t_pert=400.0, mode="h_step", val=5e-8)),
    ]
    pert_out = {}
    for pname, kw, pert in pert_cases:
        evs, mr, mR, mRr, mMinR, mLrho, mLR = sim_sun_2d_equilibrated(
            tau_D=51.0, t_warm=600.0, t_meas=1000.0, seed=11, perturb=pert, **kw
        )
        print(f"  [{pname}]")
        wstats = {}
        for wlbl, t0w, t1w in windows:
            i0, i1 = int(t0w / 0.02), int(t1w / 0.02)
            wevs = [(st, x, y) for (st, x, y) in evs if i0 <= st < i1]
            sz, _, xi = extract_avalanches(wevs, 32, 0.02, 0.3)
            al, _ = fit_power_law_mle(sz, smin=5)
            smax = int(sz.max()) if len(sz) else 0
            st_d = {
                "rho": float(mr[i0:i1].mean()),
                "std": float(mr[i0:i1].std()),
                "R": float(mR[i0:i1].mean()),
                "Rrho": float(mRr[i0:i1].mean()),
                "minR": float(mMinR[i0:i1].min()),
                "lrho": float(mLrho[i0:i1].mean()),
                "lR": float(mLR[i0:i1].mean()),
                "n_av": int(len(sz)),
                "smax": smax,
                "xi": float(xi),
                "alpha": float(al),
            }
            wstats[wlbl.split()[0]] = st_d
            print(
                f"    {wlbl}: <rho>={st_d['rho']:.3f}+/-{st_d['std']:.3f} <R>={st_d['R']:.3f} "
                f"<Rrho>={st_d['Rrho']:.4f} (minR={st_d['minR']:.3f}, l_rho={st_d['lrho']:.2e}, l_R={st_d['lR']:.1e}) "
                f"| n_av={st_d['n_av']:4d} smax={st_d['smax']:5d} xi={st_d['xi']:5.2f} alpha={st_d['alpha']:.2f}"
            )
        pert_out[pname] = wstats

    # Assert key findings:
    # 1. Transient R-shock disrupts avalanches in MID (xi=0) and recovers BOTH avalanches (xi>15) and <rho> in LATE:
    rs = pert_out["Transient R-shock (R->0.15*R, 2604.21071 Sec. III.3)"]
    assert rs["MID"]["n_av"] == 0 and rs["LATE"]["xi"] > 15.0 and abs(rs["LATE"]["rho"] - rs["PRE"]["rho"]) / rs["PRE"]["rho"] < 0.15
    assert rs["PRE"]["lR"] == 0.0 and rs["LATE"]["lR"] == 0.0 and rs["PRE"]["minR"] > 0.30
    # 2. Sustained a-step disrupts avalanches in MID and recovers avalanches in LATE (xi>15),
    #    while <R> shifts up (~+0.30) and <rho> remains permanently depressed by >25% under <R*rho> ~ delta*tau_D:
    ast = pert_out["Sustained a-step (a: 1.00->1.30, fixed delta,tau_D)"]
    assert ast["MID"]["n_av"] == 0 and ast["LATE"]["xi"] > 15.0
    assert ast["LATE"]["R"] > ast["PRE"]["R"] + 0.20 and ast["LATE"]["rho"] < 0.75 * ast["PRE"]["rho"]
    assert ast["LATE"]["lR"] == 0.0 and ast["LATE"]["minR"] > 0.50
    # 3. Sustained high-h step lowers <rho> while nearly doubling std(rho), with negligible boundary flux l_rho:
    hh = pert_out["Sustained high-h step (h: 0.08->0.04)"]
    assert tr_dh > 5.0 * tr_ph and hh["LATE"]["rho"] < 0.85 * hh["PRE"]["rho"] and hh["LATE"]["std"] > 1.7 * hh["PRE"]["std"]
    assert hh["PRE"]["lR"] == 0.0 and hh["LATE"]["lR"] == 0.0 and hh["PRE"]["minR"] > 0.25 and hh["LATE"]["lrho"] < 5e-4
    # 4. Sustained low-h step causes negligible disruption:
    lh = pert_out["Sustained low-h step (h: 1e-7->5e-8)"]
    assert lh["MID"]["xi"] > 12.0 and lh["LATE"]["xi"] > 15.0


# ==============================================================================
# MODULE 2: Exact E-I Spectral-Homeostatic Theory & Microscopic Verification
# ==============================================================================

def ei_evals(WEE, WEI, WIE, WII):
    tr = WEE - WII
    det = WEI * WIE - WEE * WII
    disc = tr * tr - 4.0 * det
    if disc >= 0.0:
        s = math.sqrt(disc)
        return 0.5 * (tr + s), 0.5 * (tr - s)
    return 0.5 * tr, 0.5 * tr


def run_module_2():
    banner("MODULE 2: Exact E-I Spectral-Homeostatic Theory (Zierenberg 2018 / Ma 2019 / WP 2018)")

    # --- Theorems 2.1 & 2.2: Perron-Frobenius Locking & Dual Exact E-I Identities ---
    rng = np.random.default_rng(2026)
    pf_ok = 0
    for _ in range(200):
        W_exc = rng.uniform(0.01, 0.25, (6, 6))
        lam = float(np.max(np.linalg.eigvals(W_exc).real))
        W_exc *= rng.uniform(0.5, 0.99) / lam
        lam = float(np.max(np.linalg.eigvals(W_exc).real))
        h = rng.uniform(0.05, 1.0, 6)
        r = np.linalg.solve(np.eye(6) - W_exc, h)
        ratios = h / r
        assert ratios.min() - 1e-12 <= (1.0 - lam) <= ratios.max() + 1e-12
        pf_ok += 1

    err_left = 0.0
    err_off = 0.0
    err_diag = 0.0
    err_tr = 0.0
    err_sum = 0.0
    n_ei = 0
    for _ in range(2000):
        WEE, WEI, WIE, WII = rng.uniform(0.2, 2.5, 4)
        W = np.array([[WEE, -WEI], [WIE, -WII]])
        ev = np.linalg.eigvals(W)
        if np.any(np.iscomplex(ev)):
            continue
        lp, lm = np.sort(ev.real)[::-1]
        if lp >= 0.999 or lm <= -0.999:
            continue
        # Automatic ISN identity: WEE = lp + WEI*WIE / (lp + WII) > lp strictly
        assert abs(WEE - (lp + WEI * WIE / (lp + WII))) < 1e-12 and lp < WEE
        rE, rI = rng.uniform(0.5, 4.0, 2)
        hE, hI = (np.eye(2) - W) @ np.array([rE, rI])
        if hE <= 0.0 or hI <= 0.0:
            continue
        gamma_I = WEI / (WII + lp)
        err_left = max(err_left, abs((1.0 - lp) - (hE - gamma_I * hI) / (rE - gamma_I * rI)))
        D = float(np.linalg.det(np.eye(2) - W))
        D_off = WIE * hE / rI - WEI * hI / rE + (hE * hI) / (rE * rI)
        D_diag = (1.0 + WII) * hE / rE - (WEE - 1.0) * hI / rI - (hE * hI) / (rE * rI)
        tr_id = hE / rE + hI / rI + WIE * rE / rI - WEI * rI / rE
        err_off = max(err_off, abs(D - D_off))
        err_diag = max(err_diag, abs(D - D_diag))
        err_tr = max(err_tr, abs((2.0 - lp - lm) - tr_id))

        fE, fI = rng.uniform(0.0, 1.0, 2)
        kappa = rng.uniform(0.2, 2.0)
        dhE, dhI = (1.0 - kappa) * hE, (1.0 - kappa) * hI
        W_k = np.array([
            [WEE + (1.0 - fE) * dhE / rE, -(WEI - fE * dhE / rI)],
            [WIE + fI * dhI / rE,         -(WII - (1.0 - fI) * dhI / rI)],
        ])
        D_k_act = float(np.linalg.det(np.eye(2) - W_k))
        D_k_th = kappa * D + kappa * (1.0 - kappa) * (fE + fI - 1.0) * (hE * hI) / (rE * rI)
        err_sum = max(err_sum, abs(D_k_act - D_k_th))
        n_ei += 1

    print(f"[2.1-2.2] Verified PF locking on {pf_ok} positive networks & exact E-I identities on {n_ei} networks:")
    print(f"  max |left-eigenvector error| = {err_left:.3e}")
    print(f"  max |D - D_off|              = {err_off:.3e}")
    print(f"  max |D - D_diag|             = {err_diag:.3e}")
    print(f"  max |Tr(I-W) - exact|        = {err_tr:.3e}")
    print(f"  max |D(kappa) - sum rule|    = {err_sum:.3e}")
    assert max(err_left, err_off, err_diag, err_tr, err_sum) < 1e-12

    # --- Concrete balanced ISN baseline for Corollaries 2.2a-c, Theorems 2.3 & 2.4 ---
    WEE0, WEI0, WII0, lp0 = 1.25, 0.90, 0.55, 0.99
    WIE0 = (WEE0 - lp0) * (lp0 + WII0) / WEI0
    rE_s, rI_s = 1.0, 1.0
    W0 = np.array([[WEE0, -WEI0], [WIE0, -WII0]])
    hE0, hI0 = (np.eye(2) - W0) @ np.array([rE_s, rI_s])
    D0 = float(np.linalg.det(np.eye(2) - W0))
    A0 = (hE0 * hI0) / (rE_s * rI_s)
    ceil_pre = (1.0 + WII0) / (WEE0 - 1.0)
    print(f"\n[2.2a-c] Baseline ISN: W=({WEE0}, {WEI0}, {WIE0:.4f}, {WII0}), lp0={lp0}, D0={D0:.5f}, h0=({hE0:.4f}, {hI0:.4f})")
    print(f"  A = hE*hI/(rE*rI) = {A0:.5f}; diagonal-only instability threshold kappa_c = 1 - D0/A = {1.0 - D0/A0:.4f}")

    kappas = [0.2, 0.5, 0.95, 1.0, 1.5, 2.0]
    for name, fE, fI in [
        ("Symmetric push-pull    (fE=0.5, fI=0.5)", 0.5, 0.5),
        ("Disinhibitory boundary (fE=1.0, fI=0.0)", 1.0, 0.0),
        ("Diagonal-only          (fE=0.0, fI=0.0)", 0.0, 0.0),
        ("Off-diagonal-only      (fE=1.0, fI=1.0)", 1.0, 1.0),
    ]:
        lps = []
        for k in kappas:
            dhE, dhI = (1.0 - k) * hE0, (1.0 - k) * hI0
            lp_k, _ = ei_evals(
                WEE0 + (1.0 - fE) * dhE / rE_s,
                WEI0 - fE * dhE / rI_s,
                WIE0 + fI * dhI / rE_s,
                WII0 - (1.0 - fI) * dhI / rI_s,
            )
            lps.append(lp_k)
        lp_str = ", ".join(f"{k}:{v:.4f}" for k, v in zip(kappas, lps))
        print(f"  {name}: lp(kappa) = [{lp_str}]")
        if abs(fE + fI - 1.0) < 1e-12:
            assert all(0.980 < v < 0.998 for v in lps)
        elif fE == 0.0 and fI == 0.0:
            assert lps[1] > 1.20
        elif fE == 1.0 and fI == 1.0:
            assert lps[1] < 0.90 and lps[-1] > 1.20

    # --- Theorem 2.2d: Exact Trace/lambda_- Stability & Near-Criticality Conditions on fE+fI=1 ---
    print("\n[2.2d] Push-Pull Trace/lambda_- Stability Conditions & Counterexample Audit (fE + fI = 1):")
    rng_tr = np.random.default_rng(202602)
    err_Tk = 0.0
    err_lp_id = 0.0
    err_ceil_eq = 0.0
    n_tr_real = 0
    n_tr_complex_stab = 0
    n_tr_unstab = 0
    for _ in range(12000):
        WEE, WEI, WIE, WII = rng_tr.uniform(0.3, 3.5, 4)
        W = np.array([[WEE, -WEI], [WIE, -WII]])
        ev = np.linalg.eigvals(W)
        if np.any(np.iscomplex(ev)):
            continue
        lp, lm = np.sort(ev.real)[::-1]
        if lp >= 0.999 or lm <= -0.999:
            continue
        rE, rI = rng_tr.uniform(0.5, 3.0, 2)
        hE, hI = (np.eye(2) - W) @ np.array([rE, rI])
        if hE <= 0.0 or hI <= 0.0:
            continue
        D = float(np.linalg.det(np.eye(2) - W))
        T0 = float(np.trace(np.eye(2) - W))
        fE = float(rng_tr.uniform(0.0, 1.0))
        fI = 1.0 - fE
        kappa = float(rng_tr.uniform(0.10, 1.5))
        ST = (1.0 - fE) * hE / rE + (1.0 - fI) * hI / rI
        dhE, dhI = (1.0 - kappa) * hE, (1.0 - kappa) * hI
        WEE_k = WEE + (1.0 - fE) * dhE / rE
        WEI_k = WEI - fE * dhE / rI
        WIE_k = WIE + fI * dhI / rE
        WII_k = WII - (1.0 - fI) * dhI / rI
        Wk = np.array([[WEE_k, -WEI_k], [WIE_k, -WII_k]])
        Dk = float(np.linalg.det(np.eye(2) - Wk))
        Tk = float(np.trace(np.eye(2) - Wk))
        Tk_th = T0 - (1.0 - kappa) * ST
        err_Tk = max(err_Tk, abs(Tk - Tk_th))
        err_ceil_eq = max(err_ceil_eq, abs(Tk - ((1.0 + WII_k) - (WEE_k - 1.0))))
        assert abs(Dk - kappa * D) < 1e-12
        evk = np.linalg.eigvals(Wk)
        max_re = float(np.max(evk.real))
        if Tk > 2.0 * math.sqrt(Dk) + 1e-10:
            assert np.all(np.abs(evk.imag) < 1e-10)
            lpk, lmk = np.sort(evk.real)[::-1]
            assert lpk < 1.0 and lmk < lpk
            err_lp_id = max(err_lp_id, abs((1.0 - lpk) - Dk / (1.0 - lmk)))
            assert (Dk / Tk) - 1e-12 <= (1.0 - lpk) <= (2.0 * Dk / Tk) + 1e-12
            n_tr_real += 1
        elif 1e-10 < Tk < 2.0 * math.sqrt(Dk) - 1e-10:
            assert np.all(np.abs(evk.imag) > 1e-12) and max_re < 1.0
            assert abs((1.0 - max_re) - 0.5 * Tk) < 1e-12
            n_tr_complex_stab += 1
        elif Tk < -1e-10:
            assert max_re > 1.0
            n_tr_unstab += 1

    print(
        f"  Random E-I ensemble on fE+fI=1: {n_tr_real} real-stable, "
        f"{n_tr_complex_stab} complex-stable, {n_tr_unstab} unstable (T(kappa)<0)"
    )
    print(f"  max |T(kappa) - (T0-(1-kappa)*S_T)|  = {err_Tk:.3e}")
    print(f"  max |(1-lp(k)) - k*D0/(1-lm(k))|     = {err_lp_id:.3e}")
    print(f"  max |T(k) - ((1+W_II)-(W_EE-1))|     = {err_ceil_eq:.3e}")
    assert max(err_Tk, err_lp_id, err_ceil_eq) < 1e-12 and n_tr_real > 50 and n_tr_unstab > 5

    # Explicit counterexample (W_EE=2.5, W_EI=4, W_IE=0.751225, W_II=1, r*=(1,1), lp=0.99, fE=fI=0.5):
    WEE_c, WEI_c, WIE_c, WII_c = 2.5, 4.0, 0.751225, 1.0
    W_c = np.array([[WEE_c, -WEI_c], [WIE_c, -WII_c]])
    ev_c0 = np.sort(np.linalg.eigvals(W_c).real)[::-1]
    hE_c, hI_c = (np.eye(2) - W_c) @ np.array([1.0, 1.0])
    D0_c = float(np.linalg.det(np.eye(2) - W_c))
    T0_c = float(np.trace(np.eye(2) - W_c))
    ST_c = 0.5 * hE_c + 0.5 * hI_c
    k_hopf_c = 1.0 - T0_c / ST_c
    # Roots of T(k)^2 - 4*k*D0 = 0
    aq_c = ST_c * ST_c
    bq_c = 2.0 * ST_c * (T0_c - ST_c) - 4.0 * D0_c
    cq_c = (T0_c - ST_c) ** 2
    dq_c = bq_c * bq_c - 4.0 * aq_c * cq_c
    k_osc_lo_c = (-bq_c - math.sqrt(dq_c)) / (2.0 * aq_c)
    k_osc_hi_c = (-bq_c + math.sqrt(dq_c)) / (2.0 * aq_c)

    def scaled_W_ce(k, WIE_val=WIE_c):
        W_base = np.array([[WEE_c, -WEI_c], [WIE_val, -WII_c]])
        h_base = (np.eye(2) - W_base) @ np.array([1.0, 1.0])
        dhE_b, dhI_b = (1.0 - k) * h_base[0], (1.0 - k) * h_base[1]
        return np.array([
            [WEE_c + 0.5 * dhE_b, -(WEI_c - 0.5 * dhE_b)],
            [WIE_val + 0.5 * dhI_b, -(WII_c - 0.5 * dhI_b)],
        ])

    W_c_hopf = scaled_W_ce(k_hopf_c)
    ev_c_hopf = np.linalg.eigvals(W_c_hopf)
    W_c_05 = scaled_W_ce(0.5)
    ev_c_05 = np.sort(np.linalg.eigvals(W_c_05).real)[::-1]
    D_c_05 = float(np.linalg.det(np.eye(2) - W_c_05))
    T_c_05 = float(np.trace(np.eye(2) - W_c_05))
    weights_c_05 = [W_c_05[0, 0], -W_c_05[0, 1], W_c_05[1, 0], -W_c_05[1, 1]]

    print(
        f"  Counterexample W=(2.5, 4, 0.751225, 1), r*=(1,1), fE=fI=0.5: "
        f"ev0=({ev_c0[0]:.4f}, {ev_c0[1]:.4f}), h0=({hE_c:.4f}, {hI_c:.6f})"
    )
    print(
        f"    D0={D0_c:.6f}, T0={T0_c:.6f} < S_T={ST_c:.6f} -> "
        f"kappa_osc+={k_osc_hi_c:.6f}, kappa_Hopf={k_hopf_c:.6f}, kappa_osc-={k_osc_lo_c:.6f}"
    )
    print(
        f"    At kappa_Hopf={k_hopf_c:.6f}: evals = {ev_c_hopf[0].real:.6f} +/- {abs(ev_c_hopf[0].imag):.6f}i"
    )
    print(
        f"    At kappa=0.5: weights={[round(float(x), 4) for x in weights_c_05]} (all > 0), "
        f"D(0.5)={D_c_05:.6f} (=0.5*D0), T(0.5)={T_c_05:+.6f} (Tr W={2.0-T_c_05:.6f} > 2)"
    )
    print(f"    At kappa=0.5: evals = ({ev_c_05[0]:.6f}, {ev_c_05[1]:.6f}) -- BOTH REAL AND > 1 (UNSTABLE!)")
    assert abs(ev_c0[0] - 0.99) < 1e-12 and abs(ev_c0[1] - 0.51) < 1e-12
    assert abs(ev_c_hopf[0].real - 1.0) < 1e-12 and abs(abs(ev_c_hopf[0].imag) - math.sqrt(k_hopf_c * D0_c)) < 1e-12
    assert min(weights_c_05) > 0.0 and abs(D_c_05 - 0.5 * D0_c) < 1e-12 and T_c_05 < 0.0
    assert ev_c_05[0] > 1.43 and ev_c_05[1] > 1.005

    # Exact criticality (D0 = 0) counterexample: W_IE = 0.75 gives lp=1.0, lm=0.5, D0=0
    W_c0_05 = scaled_W_ce(0.5, WIE_val=0.75)
    ev_c0_05 = np.sort(np.linalg.eigvals(W_c0_05).real)[::-1]
    print(
        f"    Exact criticality (D0=0, W_IE=0.75) at kappa=0.5: D(0.5)={np.linalg.det(np.eye(2)-W_c0_05):.2e}, "
        f"evals=({ev_c0_05[0]:.6f}, {ev_c0_05[1]:.6f}) -- second eval 1-T(0.5)>1 overtakes 1!"
    )
    assert abs(np.linalg.det(np.eye(2) - W_c0_05)) < 1e-14 and abs(ev_c0_05[1] - 1.0) < 1e-12 and ev_c0_05[0] > 1.43

    # Corollary 2 check: pure off-diagonal fE=fI=1 on W_c at kappa=0.5 has T=T0=0.50 < 2*sqrt(D(0.5))=1.7697 (complex pair, Schur-unstable):
    W_c_off = np.array([[WEE_c, -(WEI_c - 0.5 * hE_c)], [WIE_c + 0.5 * hI_c, -WII_c]])
    ev_c_off = np.linalg.eigvals(W_c_off)
    D_c_off = float(np.linalg.det(np.eye(2) - W_c_off))
    T_c_off = float(np.trace(np.eye(2) - W_c_off))
    print(
        f"    Off-diagonal fE=fI=1 check on W_c at kappa=0.5: T={T_c_off:.4f} < 2*sqrt(D)={2*math.sqrt(D_c_off):.4f} "
        f"-> complex damped pair {ev_c_off[0].real:.4f}+/-{abs(ev_c_off[0].imag):.4f}i (|lam|={abs(ev_c_off[0]):.4f} > 1)"
    )
    assert abs(T_c_off - T0_c) < 1e-12 and T_c_off < 2.0 * math.sqrt(D_c_off) and ev_c_off[0].real < 1.0 and abs(ev_c_off[0]) > 1.0

    # Baseline ISN trace margins, discrete-time Schur limit, and Dale-positivity windows:
    T0_base = float(np.trace(np.eye(2) - W0))
    for lbl_b, fEb, fIb in (("fE=fI=0.5", 0.5, 0.5), ("fE=1.0, fI=0.0", 1.0, 0.0)):
        ST_b = (1.0 - fEb) * hE0 / rE_s + (1.0 - fIb) * hI0 / rI_s
        kh_b = 1.0 - T0_base / ST_b
        k_pd_b = 1.0 + (2.0 - T0_base + 0.5 * D0) / (ST_b - 0.5 * D0)
        # Dale positivity bounds W_ab(k) >= 0:
        k_lo_bounds = [0.0]
        k_hi_bounds = [float("inf")]
        if (1.0 - fEb) > 0:
            k_hi_bounds.append(1.0 + WEE0 * rE_s / ((1.0 - fEb) * hE0))
        if fEb > 0:
            k_lo_bounds.append(1.0 - WEI0 * rI_s / (fEb * hE0))
        if fIb > 0:
            k_hi_bounds.append(1.0 + WIE0 * rE_s / (fIb * hI0))
        if (1.0 - fIb) > 0:
            k_lo_bounds.append(1.0 - WII0 * rI_s / ((1.0 - fIb) * hI0))
        k_dale_lo, k_dale_hi = max(k_lo_bounds), min(k_hi_bounds)
        T_min_02 = T0_base - (1.0 - 0.2) * ST_b
        print(
            f"  Baseline ISN ({lbl_b}): T0={T0_base:.4f} > S_T={ST_b:.4f} (kappa_Hopf={kh_b:+.4f} < 0, "
            f"T(0.2)={T_min_02:.4f} >> 2*sqrt(0.2*D0)={2*math.sqrt(0.2*D0):.4f}); "
            f"Schur kappa_PD={k_pd_b:.3f}; Dale-pos [{k_dale_lo:.3f}, {k_dale_hi:.3f}]"
        )
        assert T0_base > ST_b and kh_b < 0.0 and T_min_02 > 2.0 * math.sqrt(0.2 * D0)

    # --- Theorem 2.3: Acute Disinhibitory Masking Sensitivity in Linear E-I Circuits ---
    delta_tol = 0.25
    eps_E = 0.50
    eps_I_exact = eps_E * (1.0 + D0 * rE_s / (WEI0 * hI0))
    strip_width = 2.0 * delta_tol * (D0 * rE_s) / (WEI0 * hI0)
    dr_acute = np.linalg.solve(np.eye(2) - W0, np.array([-eps_E * hE0, -eps_I_exact * hI0]))
    drI_formula = -eps_E * hE0 / (WEI0 * rI_s)
    print(f"\n[2.3] Acute Disinhibitory Masking Sensitivity (illustrative weights, delta_tol={delta_tol}, eps_E={eps_E}):")
    print(f"  Exact masking eps_I = {eps_I_exact:.5f} (excess {100*(eps_I_exact-eps_E):.2f}% over eps_E)")
    print(f"  Input-mismatch strip width Delta(eps_I - eps_E) = {100*strip_width:.3f}% (scales as 2*delta_tol*D*rE*/(W_EI*h_I) ~ O(1-lp))")
    print(f"  On manifold: acute drE/rE* = {dr_acute[0]/rE_s:+.2e}, acute drI/rI* = {dr_acute[1]/rI_s:+.4f} (exact {drI_formula:+.4f})")
    assert abs(dr_acute[0]) < 1e-13
    assert abs(dr_acute[1] / rI_s - drI_formula) < 1e-13
    assert 0.004 < strip_width < 0.008

    # --- Theorem 2.4: Hurwitz Ceiling, Deprivation Shrinkage, Knockout Dichotomy & MD ODE ---
    WEE_05 = WEE0 + 0.5 * 0.5 * hE0 / rE_s
    WII_05 = WII0 - 0.5 * 0.5 * hI0 / rI_s
    ceil_post_sym = (1.0 + WII_05) / (WEE_05 - 1.0)
    k_dale_dis = 1.0 - WII0 * rI_s / hI0
    ceil_post_dis_dale = (1.0 + 0.0) / (WEE0 - 1.0)
    ceil_post_dis = (1.0 + (WII0 - 0.5 * hI0 / rI_s)) / (WEE0 - 1.0)

    gE_t, gI_t = 0.008, 0.016
    J_intact = -np.linalg.inv(np.eye(2) - W0) @ np.diag([gE_t, gI_t])
    ev_intact = np.sort(np.linalg.eigvals(J_intact).real)
    tau_fast, tau_slow = -1.0 / ev_intact[0], -1.0 / ev_intact[1]

    J_noESS = -np.linalg.inv(np.eye(2) - W0) @ np.diag([0.0, gI_t])
    ev_noESS = np.sort(np.linalg.eigvals(J_noESS).real)
    mu_noESS_th = gI_t * (WEE0 - 1.0) / D0

    J_noISS = -np.linalg.inv(np.eye(2) - W0) @ np.diag([gE_t, 0.0])
    ev_noISS = np.sort(np.linalg.eigvals(J_noISS).real)
    mu_noISS_th = -gE_t * (1.0 + WII0) / D0

    print(f"\n[2.4] Automatic ISN, Hurwitz Ceiling Shrinkage & Knockout Spectrum:")
    print(f"  Pre-MD Hurwitz ceiling (gI/gE)_max(1.0)      = {ceil_pre:.3f}")
    print(f"  Post-MD ceiling (kappa=0.5, fE=fI=0.5)       = {ceil_post_sym:.3f}")
    print(f"  Post-MD ceiling (fE=1.0, fI=0.0): Dale floor kappa={k_dale_dis:.4f} -> {ceil_post_dis_dale:.3f} (formal kappa=0.50 -> {ceil_post_dis:.3f})")
    print(f"  Intact (gE={gE_t}, gI={gI_t}): tau_fast={tau_fast:.2f}h, tau_slow={tau_slow:.1f}h (ratio {tau_slow/tau_fast:.1f}x ~ O((1-lp)^-1))")
    print(f"  no_ESS (gE=0): evals = [{ev_noESS[0]:+.6f}, {ev_noESS[1]:+.6f}] (exact unstable +{mu_noESS_th:.6f} > 0)")
    print(f"  no_ISS (gI=0): evals = [{ev_noISS[0]:+.6f}, {ev_noISS[1]:+.6f}] (exact stable {mu_noISS_th:.6f}, zero mode 0)")
    assert abs(ev_noESS[1] - mu_noESS_th) < 1e-12 and ev_noESS[1] > 0.0
    assert abs(ev_noISS[0] - mu_noISS_th) < 1e-12 and abs(ev_noISS[1]) < 1e-12
    assert ceil_post_sym < ceil_pre and ceil_post_dis < ceil_pre and tau_slow / tau_fast > 35.0

    ratios_sc = []
    for lp_sc in (0.95, 0.99, 0.995):
        WIE_sc = (WEE0 - lp_sc) * (lp_sc + WII0) / WEI0
        W_sc = np.array([[WEE0, -WEI0], [WIE_sc, -WII0]])
        ev_sc = np.sort(np.linalg.eigvals(-np.linalg.inv(np.eye(2) - W_sc) @ np.diag([gE_t, gI_t])).real)
        ratios_sc.append((1.0 - lp_sc) * (ev_sc[0] / ev_sc[1]))
    print(f"  O((1-lp)^-1) splitting check: (1-lp)*(tau_slow/tau_fast) at lp=(0.95,0.99,0.995) = {[round(float(v), 4) for v in ratios_sc]}")
    assert abs(ratios_sc[2] - ratios_sc[1]) / ratios_sc[2] < 0.05

    def run_noESS_kick(kick_I, t_end=10.0):
        tau_r = 1e-4
        sat = lambda x: x if x < 4.0 else 4.0 + 6.0 * math.tanh((x - 4.0) / 6.0)
        dWIE_0 = -kick_I * D0 / ((WEE0 - 1.0) * rE_s)
        W_init = np.array([[WEE0, -WEI0], [WIE0 + dWIE_0, -WII0]])
        r_init = np.linalg.solve(np.eye(2) - W_init, np.array([hE0, hI0]))

        def rhs(t, y):
            rE, rI, WIE, WII = y
            WIE = max(WIE, 0.01); WII = max(WII, 0.01)
            drE = (-rE + sat(max(0.0, WEE0 * rE - WEI0 * rI + hE0))) / tau_r
            drI = (-rI + sat(max(0.0, WIE * rE - WII * rI + hI0))) / tau_r
            uI = gI_t * (rI_s - rI)
            return [drE, drI, 0.5 * uI / rE_s, -0.5 * uI / rI_s]

        sol = solve_ivp(rhs, (0.0, t_end), [r_init[0], r_init[1], WIE0 + dWIE_0, WII0],
                        method="Radau", rtol=1e-8, atol=1e-10)
        return float(r_init[0]), float(r_init[1]), float(sol.y[0, -1]), float(sol.y[1, -1])

    _, rI0_sm, _, rI1_sm = run_noESS_kick(+1e-4, t_end=1.0)
    mu_obs = math.log((rI1_sm - rI_s) / (rI0_sm - rI_s)) / 1.0
    _, _, rE_up, _ = run_noESS_kick(+0.02, t_end=10.0)
    _, _, rE_dn, _ = run_noESS_kick(-0.02, t_end=10.0)
    print(f"  no_ESS linear growth rate check: mu_obs={mu_obs:+.5f} vs exact +{mu_noESS_th:.5f}")
    print(f"  no_ESS paradoxical ISN divergence at t=10h: +0.02 kick -> rE={rE_up:.2f} (runaway); -0.02 kick -> rE={rE_dn:.3f} (collapse)")
    assert abs(mu_obs - mu_noESS_th) / mu_noESS_th < 0.02
    assert rE_up > 5.0 and rE_dn < 0.50

    def run_md_ode(mode="intact", fE=0.5, fI=0.5, gE=0.008, gI=0.016, ltd_E=0.04, tau_ltd=8.0, t_max=140.0, deprived=True, rE_kick=0.0):
        dhE = -eps_E * hE0 if deprived else 0.0
        dhI = -eps_I_exact * hI0 if deprived else 0.0
        tau_r = 0.05

        def rhs(t, y):
            rE, rI, WEE, WEI, WIE, WII = y
            WEE = max(WEE, 0.05); WEI = max(WEI, 0.05); WIE = max(WIE, 0.05); WII = max(WII, 0.01)
            s_md = 1.0 - math.exp(-t) if t > 0.0 else 0.0
            hE = hE0 + dhE * s_md
            hI = hI0 + dhI * s_md
            sat = lambda x: x if x < 4.0 else 4.0 + 6.0 * math.tanh((x - 4.0) / 6.0)
            drE = (-rE + sat(max(0.0, WEE * rE - WEI * rI + hE))) / tau_r
            drI = (-rI + sat(max(0.0, WIE * rE - WII * rI + hI))) / tau_r
            dltd_E = (ltd_E / tau_ltd) * math.exp(-t / tau_ltd) if (t > 0.0 and ltd_E > 0.0) else 0.0
            uE = gE * (rE_s - rE) if mode != "no_ESS" else 0.0
            uI = gI * (rI_s - rI) if mode != "no_ISS" else 0.0
            fE_eff, fI_eff = (0.0, 0.0) if mode == "diag_only" else (fE, fI)
            return [
                drE, drI,
                (1.0 - fE_eff) * uE / rE_s - dltd_E,
                -fE_eff * uE / rI_s,
                fI_eff * uI / rE_s,
                -(1.0 - fI_eff) * uI / rI_s,
            ]

        t_eval = np.linspace(0.0, t_max, int(5 * t_max) + 1)
        sol = solve_ivp(rhs, (0.0, t_max), [rE_s + rE_kick, rI_s, WEE0, WEI0, WIE0, WII0],
                        method="Radau", t_eval=t_eval, rtol=1e-7, atol=1e-9)
        lps = np.array([ei_evals(*sol.y[2:, i])[0] for i in range(len(sol.t))])
        return sol.t, sol.y[0], sol.y[1], lps

    print("\n  Closed-loop post-MD trajectories (gE=0.008, gI=0.016 < post-MD ceiling 3.088):")
    for mode in ("intact", "no_ESS", "no_ISS", "diag_only"):
        t, rE, rI, lp = run_md_ode(mode=mode)
        i_min_rE, i_min_lp = int(np.argmin(rE)), int(np.argmin(lp))
        idx_lp = np.where((t > t[i_min_lp]) & (lp >= 0.96))[0]
        t_lp = float(t[idx_lp[0]]) if len(idx_lp) else float("nan")
        idx_rE = np.where((t > t[i_min_rE]) & (rE >= 0.75))[0]
        t_rE = float(t[idx_rE[0]]) if len(idx_rE) else float("nan")
        print(
            f"    {mode:9s} | min rE={rE[i_min_rE]:.3f}@{t[i_min_rE]:4.1f}h (rec>=0.75@{t_rE:5.1f}h) "
            f"| min lp={lp[i_min_lp]:.4f}@{t[i_min_lp]:4.1f}h (rec>=0.96@{t_lp:5.1f}h) "
            f"| end: rE={rE[-1]:.3f}, rI={rI[-1]:.3f}, lp={lp[-1]:.4f}"
        )
        if mode == "intact":
            assert t_rE - t_lp > 25.0 and rE[-1] > 0.95 and 0.97 < lp[-1] < 0.995
        elif mode == "no_ESS":
            assert rE[-1] < 0.05
        elif mode == "no_ISS":
            assert rE[-1] > 0.98 and rI[-1] < 0.70
        elif mode == "diag_only":
            assert lp[-1] > 1.5

    # Deprivation-induced Hopf test: gI/gE=4.0 lies strictly inside (3.088, 6.200) -> stable pre-MD, Hopf post-MD;
    # gI/gE=2.0 lies below both ceilings -> stable pre-MD and post-MD.
    t_hp, rE_hp, _, _ = run_md_ode(mode="intact", gE=0.008, gI=0.032, ltd_E=0.0, t_max=300.0, deprived=False, rE_kick=0.05)
    t_h, rE_h, _, _ = run_md_ode(mode="intact", gE=0.008, gI=0.032, ltd_E=0.0, t_max=300.0, deprived=True)
    t_sp, rE_sp, _, _ = run_md_ode(mode="intact", gE=0.008, gI=0.016, ltd_E=0.0, t_max=300.0, deprived=False, rE_kick=0.05)
    t_s, rE_s_tr, _, _ = run_md_ode(mode="intact", gE=0.008, gI=0.016, ltd_E=0.0, t_max=300.0, deprived=True)
    std_hopf_pre = float(rE_hp[t_hp > 150.0].std())
    std_hopf = float(rE_h[t_h > 150.0].std())
    std_stab_pre = float(rE_sp[t_sp > 150.0].std())
    std_stab = float(rE_s_tr[t_s > 150.0].std())
    print(
        f"  Deprivation-induced Hopf test (t in [150,300]h; post-MD ceil 3.088 < 4.0 < pre-MD ceil 6.200): "
        f"gI/gE=4.0 -> pre-MD std={std_hopf_pre:.2e} (stable), post-MD std={std_hopf:.4f} (Hopf); "
        f"gI/gE=2.0 -> pre-MD std={std_stab_pre:.2e}, post-MD std={std_stab:.2e} (both stable)"
    )
    assert std_hopf_pre < 1e-4 and std_hopf > 1.0 and std_stab_pre < 1e-4 and std_stab < 0.01

    # --- Microscopic N=2500 Stochastic E-I Branching Network ---
    print("\n[2.5] Microscopic Stochastic E-I Network (N=2500: 2000 E, 500 I; balanced awake drive):")
    rng_m = np.random.default_rng(42)
    N_E, N_I = 2000, 500
    lp_t = 0.985
    WIE_m = (WEE0 - lp_t) * (lp_t + WII0) / WEI0
    W_m = np.array([[WEE0, -WEI0], [WIE_m, -WII0]])
    r_t = 0.25
    hE_m, hI_m = (np.eye(2) - W_m) @ np.array([r_t, r_t])
    n_rec = 120
    N_E_rem = N_E - n_rec
    T_m, warm_m = 60000, 4000
    s_rec = (rng_m.random(n_rec) < r_t).astype(np.int8)
    k_E_rem = rng_m.binomial(N_E_rem, r_t)
    k_I = rng_m.binomial(N_I, r_t)
    A_E = np.empty(T_m, dtype=np.float64)
    A_sub = np.empty(T_m, dtype=np.float64)
    S_rec = np.empty((T_m, n_rec), dtype=np.float32)
    clips = 0
    for step in range(T_m + warm_m):
        rE_c = (s_rec.sum() + k_E_rem) / N_E
        rI_c = k_I / N_I
        rawE = WEE0 * rE_c - WEI0 * rI_c + hE_m
        rawI = WIE_m * rE_c - WII0 * rI_c + hI_m
        if step >= warm_m and (rawE < 0.0 or rawE > 1.0 or rawI < 0.0 or rawI > 1.0):
            clips += 1
        pE = min(1.0, max(0.0, rawE))
        pI = min(1.0, max(0.0, rawI))
        s_rec = (rng_m.random(n_rec) < pE).astype(np.int8)
        k_E_rem = rng_m.binomial(N_E_rem, pE)
        k_I = rng_m.binomial(N_I, pI)
        if step >= warm_m:
            i = step - warm_m
            A_E[i] = s_rec.sum() + k_E_rem
            A_sub[i] = s_rec[:50].sum()
            S_rec[i] = s_rec

    def acov_fft(x, max_lag=200):
        x = x - x.mean()
        n = len(x)
        nfft = 1 << int(math.ceil(math.log2(2 * n)))
        fx = np.fft.rfft(x, n=nfft)
        return np.fft.irfft(fx * np.conj(fx), n=nfft)[: max_lag + 1] / np.arange(n, n - max_lag - 1, -1)

    lags = np.arange(15, 161, 5)
    c_all = acov_fft(A_E)
    c_sub = acov_fft(A_sub)
    S_zm = S_rec - S_rec.mean(axis=0, keepdims=True)
    c_tot = acov_fft(S_zm.sum(axis=1))
    nfft = 1 << int(math.ceil(math.log2(2 * T_m)))
    fS = np.fft.rfft(S_zm, n=nfft, axis=0)
    c_diag = np.fft.irfft(np.sum(fS.real**2 + fS.imag**2, axis=1), n=nfft)[:201] / np.arange(T_m, T_m - 201, -1)
    c_off = c_tot - c_diag

    def fit_mr(cov):
        y = cov[lags]
        slope, _ = np.polyfit(lags[y > 0], np.log(y[y > 0]), 1)
        return float(math.exp(slope)), float(-1.0 / slope)

    m_all, tau_all = fit_mr(c_all)
    m_sub, tau_sub = fit_mr(c_sub)
    _, tau_diag = fit_mr(c_diag)
    _, tau_off = fit_mr(c_off)
    true_tau = -1.0 / math.log(lp_t)
    print(f"  clip_frac = {clips/T_m:.2e}, mean rE = {A_E.mean()/N_E:.5f} (target {r_t:.5f})")
    print(f"  hE/rE* = {hE_m/r_t:.3f} vs 1-lp = {1-lp_t:.4f} (exceeds 1-pop bound by {(hE_m/r_t)/(1-lp_t):.1f}x)")
    print(f"  True:     lp={lp_t:.4f}, tau={true_tau:.1f}")
    print(f"  Full E:   m_hat={m_all:.4f}, tau_hat={tau_all:.1f}")
    print(f"  2% sub:   m_hat={m_sub:.4f}, tau_hat={tau_sub:.1f} (n=50 of N=2500)")
    print(f"  Diag/Off: tau_diag={tau_diag:.1f}, tau_off={tau_off:.1f}, ratio={tau_diag/tau_off:.3f} (branching invariance ~1.00)")
    assert clips / T_m < 1e-3
    assert abs(m_all - lp_t) < 0.005 and abs(m_sub - lp_t) < 0.005
    assert 0.90 < tau_diag / tau_off < 1.10


# ==============================================================================
# MODULE 3: Exact Driven Extension of Kinouchi et al. (2019) STP / SOqC (h >= 0)
# ==============================================================================

def kinouchi_exact(h, A=1.1, u=0.2, tau=500.0):
    qa = u * tau * (1.0 + 2.0 * h) + 2.0 * A
    qb = (1.0 - A) + h * (2.0 - u * tau)
    qc = -h
    rho = (A - 1.0) / (2.0 * A + u * tau) if h == 0.0 else (-qb + math.sqrt(qb * qb - 4.0 * qa * qc)) / (2.0 * qa)
    W = A / (1.0 + u * tau * rho)
    res_rho = (1.0 - rho) * (W * rho + h) / (1.0 + W * rho + h) - rho
    res_W = (A - W) / tau - u * W * rho
    assert abs(res_rho) < 1e-14 and abs(res_W) < 1e-14
    m_eff = 1.0 - 2.0 * rho / (1.0 - rho) - h * (1.0 - 2.0 * rho) ** 2 / (rho * (1.0 - rho))
    J11 = m_eff
    J12 = (1.0 - 2.0 * rho) ** 2 * rho / (1.0 - rho)
    J21 = -u * W
    J22 = 1.0 - 1.0 / tau - u * rho
    J = np.array([[J11, J12], [J21, J22]])
    eps = 1e-8
    f_r = lambda r, w: (1.0 - r) * (w * r + h) / (1.0 + w * r + h)
    assert abs((f_r(rho + eps, W) - f_r(rho - eps, W)) / (2.0 * eps) - J11) < 1e-8
    assert abs((f_r(rho, W + eps) - f_r(rho, W - eps)) / (2.0 * eps) - J12) < 1e-8
    evals = np.linalg.eigvals(J)
    disc = (J11 - J22) ** 2 + 4.0 * J12 * J21
    omega = float(abs(np.angle(evals[0]))) if disc < 0.0 else 0.0
    return rho, W, m_eff, disc, float(np.max(np.abs(evals))), omega


def run_module_3():
    banner("MODULE 3: Exact Driven Kinouchi et al. (2019) STP / SOqC Quasicycle-Quenching Law")
    A, u, tau = 1.1, 0.2, 500.0
    h_q = brentq(lambda hv: kinouchi_exact(hv, A, u, tau)[3], 1e-8, 1e-2)
    rho_q, W_q, _, _, _, _ = kinouchi_exact(h_q, A, u, tau)
    h_q_asymp = 2.0 * (rho_q ** 1.5) * math.sqrt(u * W_q)
    print(f"Parameters: A={A}, u={u}, tau={tau} ms (dt=1 ms)")
    print(f"  Exact focus-to-node h_quench            = {h_q:.6e} /ms ({1000*h_q:.4f} Hz/neuron)")
    print(f"  Self-consistent 2*sqrt(u*W*)*(r*)^(3/2) = {h_q_asymp:.6e} /ms ({1000*h_q_asymp:.4f} Hz/neuron)")
    assert abs(h_q - h_q_asymp) / h_q < 0.05

    prev_rho, prev_m = -1.0, 2.0
    for hv in (0.0, 1e-6, 1e-5, h_q, 5e-5, 1e-4, 5e-4):
        rho, W, m_eff, disc, mod_max, om = kinouchi_exact(hv, A, u, tau)
        reg = "FOCUS (quasicycles)" if disc < -1e-12 else ("BOUNDARY" if abs(disc) <= 1e-12 else "NODE (overdamped)")
        print(f"  h={1000*hv:7.4f} Hz | r*={1000*rho:6.3f} Hz | W*={W:.5f} | m_eff={m_eff:.5f} | |lam|={mod_max:.5f} | om={om:.5f} | {reg}")
        assert rho > prev_rho and m_eff < prev_m
        prev_rho, prev_m = rho, m_eff

    print("\n  Stochastic N=50,000 verification (in vitro h=0.001 Hz vs in vivo h=0.1 Hz):")
    for hv, lbl in ((1e-6, "in vitro (h=0.001 Hz < h_quench)"), (1e-4, "in vivo  (h=0.100 Hz > h_quench)")):
        rng = np.random.default_rng(42)
        N, T, warm = 50000, 40000, 10000
        rho, W, _, _, _, om_th = kinouchi_exact(hv, A, u, tau)
        rhos = np.empty(T)
        for t in range(T + warm):
            n_sil = int(round(N * (1.0 - rho)))
            p_f = (W * rho + hv) / (1.0 + W * rho + hv)
            rho_n = rng.binomial(n_sil, p_f) / N
            W = W + (A - W) / tau - u * W * rho
            rho = rho_n
            if t >= warm:
                rhos[t - warm] = rho
        x = rhos - rhos.mean()
        vx = np.var(x)
        lags = np.arange(1, 401)
        acf = np.array([np.mean(x[:-l] * x[l:]) / vx for l in lags])
        cv = float(rhos.std() / rhos.mean())
        amin, tmin = float(acf.min()), int(lags[np.argmin(acf)])
        print(f"    {lbl}: <r>={1000*rhos.mean():.3f} Hz, CV={cv:.3f}, min_ACF={amin:+.3f} @ lag={tmin} ms (om_th={om_th:.4f})")
        if hv < h_q:
            assert cv > 1.2 and amin < -0.15 and abs(tmin - math.pi / om_th) / (math.pi / om_th) < 0.15
        else:
            assert cv < 0.45 and -0.15 < amin < -0.03


# ==============================================================================
# MODULE 4: Exact Hermite/Mehler Factor-of-2 MR Breakdown in Morrell et al. (2024)
# ==============================================================================

def morrell_exact_moments(eps=12.0, eta=4.0, N_F=5, mu_J=0.0):
    """Exact Gauss-Hermite + tensor Frobenius norm weights for diagonal vs off-diagonal covariances."""
    u_pts, u_wts = hermegauss(40)
    u_wts = u_wts / math.sqrt(2.0 * math.pi)
    He = [np.ones_like(u_pts), u_pts]
    for m in range(2, 7):
        He.append(u_pts * He[-1] - (m - 1) * He[-2])
    He_norm = [He[m] / math.sqrt(float(math.factorial(m))) for m in range(7)]

    rng = np.random.default_rng(1234)
    M = 40000
    if mu_J == 0.0:
        Jh = rng.standard_normal((M // 2, N_F))
        J = np.vstack([Jh, -Jh])
    else:
        J = mu_J + rng.standard_normal((M, N_F))
    norms = np.linalg.norm(J, axis=1)
    uhat = J / norms[:, None]
    p = 1.0 / (1.0 + np.exp(np.clip(eps + eta * norms[:, None] * u_pts[None, :], -50.0, 50.0)))
    cm = np.array([(p * He_norm[m][None, :]) @ u_wts for m in range(1, 7)])

    w_diag = np.mean(cm**2, axis=1)
    if mu_J == 0.0:
        ecos = np.array([
            0.0,
            1.0 / N_F,
            0.0,
            3.0 / (N_F * (N_F + 2)),
            0.0,
            15.0 / (N_F * (N_F + 2) * (N_F + 4)),
        ])
        w_off = (np.mean(cm, axis=1) ** 2) * ecos
    else:
        w_off = np.zeros(6)
        v1 = np.mean(cm[0][:, None] * uhat, axis=0)
        w_off[0] = float(np.sum(v1**2))
        T2 = np.einsum("n,ni,nj->ij", cm[1], uhat, uhat) / M
        w_off[1] = float(np.sum(T2**2))
        T3 = np.einsum("n,ni,nj,nk->ijk", cm[2], uhat, uhat, uhat) / M
        w_off[2] = float(np.sum(T3**2))
        T4 = np.einsum("n,ni,nj,nk,nl->ijkl", cm[3], uhat, uhat, uhat, uhat) / M
        w_off[3] = float(np.sum(T4**2))
    return w_diag, w_off


def run_module_4():
    banner("MODULE 4: Exact Hermite/Mehler Factor-of-2 MR Breakdown (J-Averaged vs Fixed-J) in Morrell et al. (2024)")
    print("[4A] J-averaged Hermite mode weights & crossover with mean coupling mu_J (eps=12, eta=4, N_F=5):")
    tau_F = 100.0
    phi = math.exp(-1.0 / tau_F)
    fl = np.arange(50, 201, 5)
    ma = np.arange(1, 7)

    for mu_J in (0.0, 0.2, 0.5, 1.0):
        wd, wo = morrell_exact_moments(eps=12.0, eta=4.0, N_F=5, mu_J=mu_J)
        cd_th = np.array([np.sum(wd * phi ** (ma * k)) for k in fl])
        co_th = np.array([np.sum(wo * phi ** (ma * k)) for k in fl])
        td_th = -1.0 / np.polyfit(fl, np.log(cd_th), 1)[0]
        to_th = -1.0 / np.polyfit(fl, np.log(co_th), 1)[0]
        print(
            f"  mu_J={mu_J:.1f} | diag(m1,m2)=({wd[0]/wd.sum():.3f},{wd[1]/wd.sum():.3f}) "
            f"| off(m1,m2)=({wo[0]/wo.sum():.4f},{wo[1]/wo.sum():.4f}) "
            f"| J-avg tau_diag/tau_off [50..200]={td_th:.1f}/{to_th:.1f}={td_th/to_th:.3f}"
        )
        if mu_J == 0.0:
            assert wo[0] == 0.0 and wo[2] == 0.0 and wo[4] == 0.0
            assert wo[1] / wo.sum() > 0.95
            assert td_th / to_th > 1.65
        elif mu_J == 0.5:
            assert 0.90 < td_th / to_th < 1.10

    wd0, wo0 = morrell_exact_moments(eps=12.0, eta=4.0, N_F=5, mu_J=0.0)
    fl_as = np.arange(300, 601, 20)
    td_as = -1.0 / np.polyfit(fl_as, np.log([np.sum(wd0 * phi ** (ma * k)) for k in fl_as]), 1)[0]
    to_as = -1.0 / np.polyfit(fl_as, np.log([np.sum(wo0 * phi ** (ma * k)) for k in fl_as]), 1)[0]
    print(f"  J-averaged asymptotic lags [300..600] at mu_J=0.0: tau_diag={td_as:.2f}, tau_off={to_as:.2f}, ratio={td_as/to_as:.4f} (exact limit 2.0000)")
    assert abs(td_as / to_as - 2.0) < 0.03

    fl_sim = np.arange(30, 151, 5)
    print("\n[4B] Direct Stochastic Morrell (2024) Simulation (4-network J-avg, N=256x4, T=100000, eps=6, eta=2, N_F=5, tau_F=100, finite lags 30..150):")
    for mu_J in (0.0, 0.5):
        rng = np.random.default_rng(7)
        N, n_ens, NF, T = 256, 4, 5, 100000
        s_noise = math.sqrt(1.0 - phi * phi)
        nfft = 1 << int(math.ceil(math.log2(2 * T)))
        denom = np.arange(T, T - 201, -1)
        c_diag_sum = np.zeros(201)
        c_off_sum = np.zeros(201)
        for _ in range(n_ens):
            J = mu_J + rng.standard_normal((N, NF))
            H = np.zeros((T, NF))
            H[0] = rng.standard_normal(NF)
            xi = rng.standard_normal((T, NF))
            for t in range(1, T):
                H[t] = phi * H[t - 1] + s_noise * xi[t]
            S = np.empty((T, N), dtype=np.float32)
            for t0 in range(0, T, 10000):
                t1 = min(T, t0 + 10000)
                p = 1.0 / (1.0 + np.exp(np.clip(6.0 + 2.0 * (H[t0:t1] @ J.T), -50.0, 50.0)))
                S[t0:t1] = (rng.random(p.shape) < p).astype(np.float32)
            S -= S.mean(axis=0, keepdims=True)
            fA = np.fft.rfft(S.sum(axis=1), n=nfft)
            c_tot = np.fft.irfft(fA * np.conj(fA), n=nfft)[:201] / denom
            c_diag = np.zeros(201)
            for j0 in range(0, N, 64):
                fS = np.fft.rfft(S[:, j0 : j0 + 64], n=nfft, axis=0)
                c_diag += np.fft.irfft(np.sum(fS.real**2 + fS.imag**2, axis=1), n=nfft)[:201] / denom
            c_diag_sum += c_diag
            c_off_sum += c_tot - c_diag

        cd, co = c_diag_sum[fl_sim], c_off_sum[fl_sim]
        td = -1.0 / np.polyfit(fl_sim[cd > 0], np.log(cd[cd > 0]), 1)[0]
        to = -1.0 / np.polyfit(fl_sim[co > 0], np.log(co[co > 0]), 1)[0]
        wd, wo = morrell_exact_moments(eps=6.0, eta=2.0, N_F=NF, mu_J=mu_J)
        td_th = -1.0 / np.polyfit(fl_sim, np.log([np.sum(wd * phi ** (ma * k)) for k in fl_sim]), 1)[0]
        to_th = -1.0 / np.polyfit(fl_sim, np.log([np.sum(wo * phi ** (ma * k)) for k in fl_sim]), 1)[0]
        print(
            f"  mu_J={mu_J:.1f} | sim tau_diag={td:.1f}, tau_off={to:.1f}, ratio={td/to:.3f} "
            f"| Hermite J-avg theory {td_th:.1f}/{to_th:.1f} = {td_th/to_th:.3f}"
        )
        assert abs((td / to) - (td_th / to_th)) / (td_th / to_th) < 0.12
        if mu_J == 0.0:
            assert td / to > 1.45
        else:
            assert 0.90 < td / to < 1.15

    # --- [4C] Single Fixed-J Network Audit (Exact m=1 Residual, Crossover Lag k*, Long-Lag Failure) ---
    print("\n[4C] Single Fixed-J Network Audit (mu_J=0): Exact A_off^(1)(J) Residual, Crossover Lag k*, and Long-Lag Behavior:")
    u_pts, u_wts = hermegauss(40)
    u_wts = u_wts / math.sqrt(2.0 * math.pi)
    He = [np.ones_like(u_pts), u_pts]
    for m in range(2, 7):
        He.append(u_pts * He[-1] - (m - 1) * He[-2])
    He_norm = [He[m] / math.sqrt(float(math.factorial(m))) for m in range(7)]

    def fixed_J_m12_fast(J, eps, eta):
        norms = np.linalg.norm(J, axis=1)
        uhat = J / norms[:, None]
        p = 1.0 / (1.0 + np.exp(np.clip(eps + eta * norms[:, None] * u_pts[None, :], -50.0, 50.0)))
        c1 = (p * He_norm[1][None, :]) @ u_wts
        c2 = (p * He_norm[2][None, :]) @ u_wts
        T1 = np.einsum("n,ni->i", c1, uhat)
        T2 = np.einsum("n,ni,nj->ij", c2, uhat, uhat)
        A1_off = float(np.sum(T1**2) - np.sum(c1**2))
        A2_off = float(np.sum(T2**2) - np.sum(c2**2))
        return A1_off, A2_off

    def fixed_J_exact_m6(J, eps, eta):
        norms = np.linalg.norm(J, axis=1)
        uhat = J / norms[:, None]
        p = 1.0 / (1.0 + np.exp(np.clip(eps + eta * norms[:, None] * u_pts[None, :], -50.0, 50.0)))
        cm = np.array([(p * He_norm[m][None, :]) @ u_wts for m in range(1, 7)])
        Ad = np.sum(cm**2, axis=1)
        cos_mat = uhat @ uhat.T
        np.fill_diagonal(cos_mat, 0.0)
        Ao = np.array([float(cm[m - 1] @ (cos_mat**m) @ cm[m - 1]) for m in range(1, 7)])
        return Ad, Ao

    # Cross-check tensor identity ||sum c_{m,i} u_i^(\otimes m)||_F^2 - sum c_{m,i}^2 against pairwise sum
    rng_chk = np.random.default_rng(99)
    J_chk = rng_chk.standard_normal((64, 5))
    A1_f, A2_f = fixed_J_m12_fast(J_chk, 6.0, 2.0)
    _, Ao_p = fixed_J_exact_m6(J_chk, 6.0, 2.0)
    err_fixed_id = max(abs(A1_f - Ao_p[0]), abs(A2_f - Ao_p[1]))
    print(f"  Exact fixed-J identity check (N=64, m=1,2 vs pairwise sum): max error = {err_fixed_id:.3e}")
    assert err_fixed_id < 1e-12

    NF_c = 5
    p_pos_chi2 = float(1.0 - chi2.cdf(NF_c, NF_c))
    fl_fin = np.arange(30, 151, 5)
    fl_lng = np.arange(1200, 1601, 20)

    for lbl_c, eps_c, eta_c, N_c in (
        ("N=256 (eps=6, eta=2)", 6.0, 2.0, 256),
        ("N=1024 (eps=12, eta=4)", 12.0, 4.0, 1024),
    ):
        wd_c, wo_c = morrell_exact_moments(eps=eps_c, eta=eta_c, N_F=NF_c, mu_J=0.0)
        std_A1_th = math.sqrt(2.0 * N_c * (N_c - 1) / NF_c) * wd_c[0]
        mean_A2_th = N_c * (N_c - 1) * wo_c[1]
        k_typ = tau_F * math.log(mean_A2_th / std_A1_th)

        rng_ens = np.random.default_rng(12345)
        A1_arr = np.empty(400)
        A2_arr = np.empty(400)
        J_pos_ex, J_neg_ex = None, None
        for tr in range(400):
            J_tr = rng_ens.standard_normal((N_c, NF_c))
            a1, a2 = fixed_J_m12_fast(J_tr, eps_c, eta_c)
            A1_arr[tr] = a1
            A2_arr[tr] = a2
            if J_pos_ex is None and a1 > 0.0:
                J_pos_ex = (tr, J_tr)
            if J_neg_ex is None and a1 < 0.0:
                J_neg_ex = (tr, J_tr)

        med_ks = float(np.median(tau_F * np.log(A2_arr / np.abs(A1_arr))))
        p_pos_emp = float(np.mean(A1_arr > 0.0))
        print(f"  {lbl_c}, NF={NF_c} (400 fixed-J draws):")
        print(
            f"    A_off^(1): emp mean={A1_arr.mean():+.3e} (th 0), emp std={A1_arr.std():.4e} (analytical th {std_A1_th:.4e})"
        )
        print(
            f"    A_off^(2): emp mean={A2_arr.mean():.4e} (th {mean_A2_th:.4e}), emp std={A2_arr.std():.3e} (rel {A2_arr.std()/A2_arr.mean():.4f} ~ O(N^-1/2)); "
            f"P(A1>0)={p_pos_emp:.3f} (chi2_{NF_c} th {p_pos_chi2:.3f}); k_typ={k_typ:.1f}, med k*={med_ks:.1f}"
        )
        assert abs(A1_arr.std() - std_A1_th) / std_A1_th < 0.15
        assert abs(A2_arr.mean() - mean_A2_th) / mean_A2_th < 0.05
        assert abs(p_pos_emp - p_pos_chi2) < 0.08

        for tag_ex, (tr_id, J_ex) in (("POS (A1>0)", J_pos_ex), ("NEG (A1<0)", J_neg_ex)):
            Ad_ex, Ao_ex = fixed_J_exact_m6(J_ex, eps_c, eta_c)
            ks_ex = tau_F * math.log(Ao_ex[1] / abs(Ao_ex[0]))
            cd_f = np.array([np.sum(Ad_ex * phi ** (ma * k)) for k in fl_fin])
            co_f = np.array([np.sum(Ao_ex * phi ** (ma * k)) for k in fl_fin])
            td_f = -1.0 / np.polyfit(fl_fin, np.log(cd_f), 1)[0]
            to_f = -1.0 / np.polyfit(fl_fin, np.log(co_f), 1)[0]
            cd_l = np.array([np.sum(Ad_ex * phi ** (ma * k)) for k in fl_lng])
            co_l = np.array([np.sum(Ao_ex * phi ** (ma * k)) for k in fl_lng])
            td_l = -1.0 / np.polyfit(fl_lng, np.log(cd_l), 1)[0]
            if Ao_ex[0] > 0.0:
                to_l = -1.0 / np.polyfit(fl_lng, np.log(co_l), 1)[0]
                print(
                    f"    {tag_ex} trial {tr_id}: A1={Ao_ex[0]:+.4e}, A2={Ao_ex[1]:+.4e}, k*={ks_ex:.1f} | "
                    f"finite [30..150] ratio={td_f/to_f:.4f}; long [1200..1600] ratio={td_l/to_l:.4f} (->1, NOT 2)"
                )
                assert td_f / to_f > 1.50 and abs(td_l / to_l - 1.0) < 0.01
            else:
                print(
                    f"    {tag_ex} trial {tr_id}: A1={Ao_ex[0]:+.4e}, A2={Ao_ex[1]:+.4e}, k*={ks_ex:.1f} | "
                    f"finite [30..150] ratio={td_f/to_f:.4f} (C_off>0); long [1200..1600] C_off<0 everywhere "
                    f"(sign changed! range [{co_l.min():.3e}, {co_l.max():.3e}])"
                )
                assert td_f / to_f > 1.50 and np.all(co_l < 0.0)

    # Direct single fixed-J stochastic spiking simulation (N=24, tau_F=20, 4 OU trajectories per fixed J):
    print("  Direct single fixed-J stochastic simulation (N=24, NF=5, tau_F=20, T=200000x4 OU trajectories per fixed J):")
    rng_fj = np.random.default_rng(2026)
    N_fj, NF_fj, tau_fj, T_fj, n_traj = 24, 5, 20.0, 200000, 4
    phi_fj = math.exp(-1.0 / tau_fj)
    s_noise_fj = math.sqrt(1.0 - phi_fj * phi_fj)
    J_fj_pos, J_fj_neg = None, None
    for _ in range(50):
        J_cand = rng_fj.standard_normal((N_fj, NF_fj))
        Ad_c, Ao_c = fixed_J_exact_m6(J_cand, 6.0, 2.0)
        ks_c = tau_fj * math.log(Ao_c[1] / abs(Ao_c[0]))
        if J_fj_pos is None and Ao_c[0] > 0.35 * Ao_c[1]:
            J_fj_pos = (J_cand, Ad_c, Ao_c, ks_c)
        if J_fj_neg is None and Ao_c[0] < -0.25 * Ao_c[1]:
            J_fj_neg = (J_cand, Ad_c, Ao_c, ks_c)

    nfft_fj = 1 << int(math.ceil(math.log2(2 * T_fj)))
    max_lag_fj = 100
    denom_fj = np.arange(T_fj, T_fj - max_lag_fj - 1, -1)
    fl_fj = np.arange(35, 81, 5)
    for tag_fj, (J_s, Ad_s, Ao_s, ks_s) in (("Fixed-J POS (A1>0)", J_fj_pos), ("Fixed-J NEG (A1<0)", J_fj_neg)):
        cd_acc = np.zeros(max_lag_fj + 1)
        co_acc = np.zeros(max_lag_fj + 1)
        for _ in range(n_traj):
            H = np.zeros((T_fj, NF_fj))
            H[0] = rng_fj.standard_normal(NF_fj)
            xi = rng_fj.standard_normal((T_fj, NF_fj))
            for t in range(1, T_fj):
                H[t] = phi_fj * H[t - 1] + s_noise_fj * xi[t]
            p = 1.0 / (1.0 + np.exp(np.clip(6.0 + 2.0 * (H @ J_s.T), -50.0, 50.0)))
            S = (rng_fj.random(p.shape) < p).astype(np.float32)
            S -= S.mean(axis=0, keepdims=True)
            fA = np.fft.rfft(S.sum(axis=1), n=nfft_fj)
            c_tot = np.fft.irfft(fA * np.conj(fA), n=nfft_fj)[: max_lag_fj + 1] / denom_fj
            fS = np.fft.rfft(S, n=nfft_fj, axis=0)
            c_diag = np.fft.irfft(np.sum(fS.real**2 + fS.imag**2, axis=1), n=nfft_fj)[: max_lag_fj + 1] / denom_fj
            cd_acc += c_diag / n_traj
            co_acc += (c_tot - c_diag) / n_traj
        cd_e = np.array([np.sum(Ad_s * phi_fj ** (ma * k)) for k in fl_fj])
        co_e = np.array([np.sum(Ao_s * phi_fj ** (ma * k)) for k in fl_fj])
        if Ao_s[0] > 0.0:
            td_s = -1.0 / np.polyfit(fl_fj, np.log(cd_acc[fl_fj]), 1)[0]
            to_s = -1.0 / np.polyfit(fl_fj, np.log(co_acc[fl_fj]), 1)[0]
            td_e = -1.0 / np.polyfit(fl_fj, np.log(cd_e), 1)[0]
            to_e = -1.0 / np.polyfit(fl_fj, np.log(co_e), 1)[0]
            print(
                f"    {tag_fj}: A1={Ao_s[0]:+.4f}, A2={Ao_s[1]:+.4f}, k*={ks_s:.1f} | "
                f"lags [35..80]: sim ratio={td_s:.2f}/{to_s:.2f}={td_s/to_s:.3f} (6-mode th {td_e:.2f}/{to_e:.2f}={td_e/to_e:.3f})"
            )
            assert 0.90 < td_s / to_s < 1.30
        else:
            print(
                f"    {tag_fj}: A1={Ao_s[0]:+.4f}, A2={Ao_s[1]:+.4f}, k*={ks_s:.1f} | "
                f"sim C_off(5)={co_acc[5]:+.4f} -> C_off(50)={co_acc[50]:+.4f} (sign change! "
                f"min on [35..80] sim={co_acc[fl_fj].min():+.4f}, 6-mode th={co_e.min():+.4f})"
            )
            assert co_acc[5] > 0.30 and co_acc[fl_fj].min() < -0.015 and np.all(co_e < 0.0)


def main():
    t_start = time.time()
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    elapsed = time.time() - t_start
    banner(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.1f} s")


if __name__ == "__main__":
    main()
