#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000831:
  "Self-tuning mechanisms for critical avalanche dynamics in cortical networks"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no numba).
Reproduces every analytical identity, threshold, and numerical verification reported in
SOLUTION.md and asserts all quantitative claims.
"""

import math
import time
import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ==============================================================================
# MODULE 1: Exact Mathematical & 2D SPDE Audit of MILRO (Sun et al. 2025 / 2604.21071)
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
    # Exact Lyapunov solution for additive noise (sigma, -sigma/tau_D) when uncorrelated:
    # S_rho(k) = [sigma^2 / (2*(gamma_k + nu))] * [1 + (r_s/(tau_D * (P' + D*mu_k))) * (1 + r_s/(tau_D * (gamma_k + nu))?)]
    # Wait: check EXACT 2x2 continuous Lyapunov equation J Sigma + Sigma J^T = -Q with
    # Q = diag(sigma^2, sigma^2/tau_D^2), J = [[-gamma_k, r_s], [-R_s/tau_D, -nu]]!
    # Let's solve the 2x2 Lyapunov equation DIRECTLY AND verify against the closed-form formula!
    # Exact closed-form:
    #   Sigma_11(k) = [Q11*(det_k + J22^2) + Q22*J12^2] / [2 * (-tr_k) * det_k]
    # where det_k = (r_s/tau_D)*(P' + D*mu_k) + (gamma_k)*nu? Wait:
    #   J11 = -gamma_k, J12 = r_s, J21 = -R_s/tau_D, J22 = -nu = -r_s/tau_D
    #   det_k = gamma_k * nu + R_s * r_s / tau_D = (r_s/tau_D)*(gamma_k + R_s)
    #   Note: gamma_k + R_s = (2c r_s^2 - b r_s + h/r_s + D mu_k) + (c r_s^2 - b r_s + a - h/r_s)
    #                       = 3c r_s^2 - 2b r_s + a + D mu_k = P'(r_s) + D mu_k  (EXACT!)
    #   So:
    #     det_k = nu * (P' + D*mu_k)
    #     -tr_k = gamma_k + nu
    #     Q11 * (det_k + J22^2) + Q22 * J12^2 = sigma^2 * (det_k + nu^2) + (sigma^2/tau_D^2) * r_s^2
    #                                         = sigma^2 * (det_k + 2 * nu^2)
    #   Dividing by 2 * (gamma_k + nu) * det_k:
    #     S_rho(k) = [sigma^2 / (2*(gamma_k + nu))] * [1 + 2*nu^2 / (nu*(P' + D*mu_k))]
    #              = [sigma^2 / (2*(gamma_k + nu))] * [1 + 2*nu / (P' + D*mu_k)]   (EXACT!)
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
    deprive_at=None, a_dep=1.30, h_dep=None,
):
    """2D periodic Euler-Maruyama solver for Sun et al. (2025) Eqs. (1)-(2) with optional finite ceiling."""
    rng = np.random.default_rng(seed)
    r_s, R_s, _, _ = fixed_point_sun(tau_D, b, a=a, c=c, h=h, delta=delta, xi_cap=xi_cap)
    rho = np.clip(rng.normal(min(r_s, 0.3), 0.05, (L, L)), 0.0, None)
    R = np.clip(rng.normal(min(R_s, 1.0), 0.05, (L, L)), 0.0, None)
    dt = 0.02
    sdt = math.sqrt(dt)
    inv_tau_R = 0.0 if xi_cap is None else (delta / xi_cap)
    sig_rho = sigma * sdt
    sig_R = (sigma / tau_D) * sdt

    def step_once(rho, R, a_cur, h_cur):
        lap = (
            np.roll(rho, 1, 0) + np.roll(rho, -1, 0)
            + np.roll(rho, 1, 1) + np.roll(rho, -1, 1)
            - 4.0 * rho
        )
        drho = (
            (-a_cur + R) * rho + b * rho * rho - c * rho * rho * rho + h_cur + D * lap
        ) * dt + sig_rho * rng.standard_normal((L, L), dtype=np.float32)
        dR = (
            delta - inv_tau_R * R - R * rho / tau_D
        ) * dt - sig_R * rng.standard_normal((L, L), dtype=np.float32)
        return np.maximum(0.0, rho + drho), np.maximum(0.0, R + dR)

    for _ in range(n_warm):
        rho, R = step_once(rho, R, a, h)

    Sk = np.zeros((L, L))
    n_sk = 0
    m_rho = np.empty(n_steps)
    m_R = np.empty(n_steps)
    m_Rrho = np.empty(n_steps)
    for t in range(n_steps):
        a_cur = a_dep if (deprive_at is not None and t >= deprive_at) else a
        h_cur = h_dep if (deprive_at is not None and h_dep is not None and t >= deprive_at) else h
        rho, R = step_once(rho, R, a_cur, h_cur)
        m_rho[t] = rho.mean()
        m_R[t] = R.mean()
        m_Rrho[t] = (R * rho).mean()
        if deprive_at is None and t % 20 == 0:
            fk = np.fft.fft2(rho - rho.mean())
            Sk += (fk.real**2 + fk.imag**2) / (L * L)
            n_sk += 1

    if deprive_at is None:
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
    return m_rho, m_R, m_Rrho


def run_module_1():
    banner("MODULE 1: Exact Mathematical & 2D SPDE Audit of MILRO (Sun et al. 2025 / 2604.21071)")

    # --- Theorem 1A: Exact collapse of Sun et al. Sec. III simplified PDE ---
    print("[1A] Simplified Sun et al. PDE: drho/dt = R*rho + D*lap(rho), dR/dt = -(1/tau_D)*R*rho")
    L, tau_D, D, dt = 32, 51.0, 1.0, 0.005
    rng = np.random.default_rng(123)
    rho0 = rng.uniform(0.05, 0.15, (L, L))
    R0 = rng.uniform(0.4, 0.6, (L, L))
    M0 = float(rho0.mean() + tau_D * R0.mean())
    rho = rho0.copy()
    R = R0.copy()
    Phi = np.zeros((L, L))
    for step in range(1, 20001):
        lap = (
            np.roll(rho, 1, 0) + np.roll(rho, -1, 0)
            + np.roll(rho, 1, 1) + np.roll(rho, -1, 1)
            - 4.0 * rho
        )
        # Midpoint update for Phi so O(dt^2) matches continuous R = R0 * exp(-Phi/tau_D)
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
    assert R.max() < 1e-18
    assert rho.std() < 1e-2
    assert err_R < 1e-18
    assert err_M < 1e-12

    # --- Theorem 1B: Exact Hopf threshold b_H(tau_D=51) and b=0 structure factor scaling ---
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
        assert lin["tr"] < 0.0
        assert lin["xi_1"] < xi1_prev
        xi1_prev = lin["xi_1"]

    # --- 2D SPDE sweep across b_H at tau_D = 51 ---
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
    # Verify exact match of b=0.0 to linear theory and sharp jump above b_H
    lin0 = exact_Sk_sun(32, 51.0, 0.0)
    for idx in range(3):
        assert abs(spde_results[0.0]["C_r"][idx] - lin0["C_r"][idx]) < 0.025
    assert spde_results[0.0]["C_r"][3] < 0.05
    assert spde_results[1.50]["C_r"][3] > 0.25
    assert spde_results[1.50]["std_rho"] > 20.0 * spde_results[0.0]["std_rho"]
    assert R_SN < spde_results[1.50]["mean_R"] < 1.0
    assert spde_results[1.50]["min_acf"] < -0.15

    # Verify b=0.0 shrinking correlation at larger tau_D = 88
    res_b0_88 = sim_sun_2d(L=32, tau_D=88.0, b=0.0, n_warm=6000, n_steps=6000, seed=7)
    lin0_88 = exact_Sk_sun(32, 88.0, 0.0)
    print(
        f"  b=0.00, tau_D=88: sim C(1,2,4,8)={[round(v, 3) for v in res_b0_88['C_r']]} "
        f"| lin {[round(v, 3) for v in lin0_88['C_r']]} (shrinks vs tau_D=51!)"
    )
    assert res_b0_88["C_r"][2] < spde_results[0.0]["C_r"][2]

    # --- Finite Tsodyks-Markram Resource Ceiling Audit ---
    print("\n[1B-iii] Finite Tsodyks-Markram Resource Ceiling Audit (xi_cap/tau_R = delta = 0.004 fixed, b=1.5, tau_D=51):")
    cap_res = {}
    for xi_cap in (0.95, 1.20, 2.00, None):
        r_s, R_s, tr, _ = fixed_point_sun(51.0, 1.5, xi_cap=xi_cap)
        if xi_cap is None:
            res = spde_results[1.50]
        else:
            res = sim_sun_2d(L=32, tau_D=51.0, b=1.5, xi_cap=xi_cap, n_warm=6000, n_steps=6000, seed=11)
        cap_res[xi_cap] = res
        lbl = "inf (Sun25)" if xi_cap is None else f"{xi_cap:.2f} (tauR={xi_cap/0.004:.0f})"
        print(
            f"  xi_cap={lbl:17s} | FP rho*={r_s:.4f} R*={R_s:.4f} Tr={tr:+.4f} "
            f"| sim <rho>={res['mean_rho']:.4f}+/-{res['std_rho']:.4f} C(8)={res['C_r'][3]:+.4f}"
        )
    assert abs(cap_res[0.95]["C_r"][3]) < 0.03
    assert abs(cap_res[1.20]["C_r"][3]) < 0.03
    assert cap_res[None]["C_r"][3] > 0.25

    # --- Non-Perturbative Stationary Flux Identity & Sensory Deprivation Audit ---
    print("\n[1B-iv] Non-Perturbative Flux Identity <R*rho>=delta*tau_D & Deprivation Audit (b=1.5, tau_D=51):")
    r_pre, R_pre, tr_pre, _ = fixed_point_sun(51.0, 1.5, a=1.0, h=1e-7)
    r_dep, R_dep, tr_dep, _ = fixed_point_sun(51.0, 1.5, a=1.30, h=1e-7)
    m_rho_a, m_R_a, _ = sim_sun_2d(
        L=32, tau_D=51.0, b=1.5, a=1.0, h=1e-7, n_warm=4000, n_steps=12000,
        seed=19, deprive_at=4000, a_dep=1.30, h_dep=1e-7
    )
    pre_a, late_a = float(m_rho_a[:4000].mean()), float(m_rho_a[8000:].mean())
    print(
        f"  Case A (a: 1.00->1.30, h=1e-7): FP rho* {r_pre:.4f}->{r_dep:.4f} ({100*(r_dep/r_pre-1):+.1f}%), "
        f"sim <rho> {pre_a:.4f}->{late_a:.4f} ({100*(late_a/pre_a-1):+.1f}%, permanent depression)"
    )
    assert r_dep < 0.65 * r_pre and late_a < 0.5 * pre_a

    r_ph, R_ph, tr_ph, _ = fixed_point_sun(51.0, 1.5, a=1.0, h=0.08)
    r_dh, R_dh, tr_dh, _ = fixed_point_sun(51.0, 1.5, a=1.0, h=0.04)
    m_rho_h, m_R_h, _ = sim_sun_2d(
        L=32, tau_D=51.0, b=1.5, a=1.0, h=0.08, n_warm=4000, n_steps=12000,
        seed=19, deprive_at=4000, a_dep=1.0, h_dep=0.04
    )
    std_pre_h, std_late_h = float(m_rho_h[:4000].std()), float(m_rho_h[8000:].std())
    print(
        f"  Case B (h: 0.08->0.04, a=1.00): FP rho* {r_ph:.4f}->{r_dh:.4f} ({100*(r_dh/r_ph-1):+.1f}%), "
        f"Tr {tr_ph:+.4f}->{tr_dh:+.4f}, sim std(rho) {std_pre_h:.4f}->{std_late_h:.4f} (stronger oscillations!)"
    )
    assert tr_dh > 5.0 * tr_ph and std_late_h > 1.75 * std_pre_h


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
        # Automatic ISN check (Theorem 2.4): Re(lp) < WEE strictly
        assert lp < WEE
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

    # Sweep kappa across 10x physiological drive range [0.2, 2.0]
    kappas = [0.2, 0.5, 0.95, 1.0, 1.5, 2.0]
    for name, fE, fI in [
        ("Push-pull sum rule (fE=0.5, fI=0.5)", 0.5, 0.5),
        ("Ma-like topology   (fE=1.0, fI=0.0)", 1.0, 0.0),
        ("Diagonal-only      (fE=0.0, fI=0.0)", 0.0, 0.0),
        ("Off-diagonal-only  (fE=1.0, fI=1.0)", 1.0, 1.0),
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
            assert lps[1] > 1.20  # supercritical at kappa=0.5
        elif fE == 1.0 and fI == 1.0:
            assert lps[1] < 0.90 and lps[-1] > 1.20  # subcritical at 0.5, supercritical at 2.0

    # --- Theorem 2.3: Codimension-1 Disinhibitory Masking Manifold ---
    delta_tol = 0.25
    eps_E = 0.50
    eps_I_exact = eps_E * (1.0 + D0 * rE_s / (WEI0 * hI0))
    strip_width = 2.0 * delta_tol * (D0 * rE_s) / (WEI0 * hI0)
    dr_acute = np.linalg.solve(np.eye(2) - W0, np.array([-eps_E * hE0, -eps_I_exact * hI0]))
    drI_formula = -eps_E * hE0 / (WEI0 * rI_s)
    print(f"\n[2.3] Codimension-1 Disinhibitory Masking Manifold (delta_tol={delta_tol}, eps_E={eps_E}):")
    print(f"  Exact masking eps_I = {eps_I_exact:.5f} (excess {100*(eps_I_exact-eps_E):.2f}% over eps_E)")
    print(f"  Admissible strip width Delta(eps_I - eps_E) = {100*strip_width:.3f}% (matches Ma et al. <0.5%!)")
    print(f"  On manifold: acute drE/rE* = {dr_acute[0]/rE_s:+.2e}, acute drI/rI* = {dr_acute[1]/rI_s:+.4f} (exact {drI_formula:+.4f})")
    assert abs(dr_acute[0]) < 1e-13
    assert abs(dr_acute[1] / rI_s - drI_formula) < 1e-13
    assert 0.004 < strip_width < 0.008

    # --- Theorem 2.4: Hurwitz Ceiling, Deprivation Shrinkage, Knockout Dichotomy & MD ODE ---
    WEE_05 = WEE0 + 0.5 * 0.5 * hE0 / rE_s
    WII_05 = WII0 - 0.5 * 0.5 * hI0 / rI_s
    ceil_post_sym = (1.0 + WII_05) / (WEE_05 - 1.0)
    ceil_post_ma = (1.0 + (WII0 - 0.5 * hI0 / rI_s)) / (WEE0 - 1.0)

    # Exact linearized eigenvalues for intact, no_ESS (gE=0), and no_ISS (gI=0)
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
    print(f"  Post-MD ceiling (kappa=0.5, fE=1.0, fI=0.0)  = {ceil_post_ma:.3f}")
    print(f"  Intact (gE={gE_t}, gI={gI_t}): tau_fast={tau_fast:.2f}h, tau_slow={tau_slow:.1f}h (ratio {tau_slow/tau_fast:.1f}x ~ O((1-lp)^-1))")
    print(f"  no_ESS (gE=0): evals = [{ev_noESS[0]:+.6f}, {ev_noESS[1]:+.6f}] (exact unstable +{mu_noESS_th:.6f} > 0)")
    print(f"  no_ISS (gI=0): evals = [{ev_noISS[0]:+.6f}, {ev_noISS[1]:+.6f}] (exact stable {mu_noISS_th:.6f}, zero mode 0)")
    assert abs(ev_noESS[1] - mu_noESS_th) < 1e-12 and ev_noESS[1] > 0.0
    assert abs(ev_noISS[0] - mu_noISS_th) < 1e-12 and abs(ev_noISS[1]) < 1e-12
    assert ceil_post_sym < ceil_pre and tau_slow / tau_fast > 35.0
    # Verify exact O((1-lp)^-1) scaling of tau_slow/tau_fast across lp in {0.95, 0.99, 0.995}
    ratios_sc = []
    for lp_sc in (0.95, 0.99, 0.995):
        WIE_sc = (WEE0 - lp_sc) * (lp_sc + WII0) / WEI0
        W_sc = np.array([[WEE0, -WEI0], [WIE_sc, -WII0]])
        ev_sc = np.sort(np.linalg.eigvals(-np.linalg.inv(np.eye(2) - W_sc) @ np.diag([gE_t, gI_t])).real)
        ratios_sc.append((1.0 - lp_sc) * (ev_sc[0] / ev_sc[1]))
    print(f"  O((1-lp)^-1) splitting check: (1-lp)*(tau_slow/tau_fast) at lp=(0.95,0.99,0.995) = {[round(float(v), 4) for v in ratios_sc]}")
    assert abs(ratios_sc[2] - ratios_sc[1]) / ratios_sc[2] < 0.05

    # Verify exact sign-symmetric exponential divergence of no_ESS (upward runaway vs downward collapse)
    def run_noESS_kick(kick_I, t_end=10.0):
        # Biological quasi-steady neural timescale (tau_r = 1e-4 h << homeostatic hours)
        tau_r = 1e-4
        sat = lambda x: x if x < 4.0 else 4.0 + 6.0 * math.tanh((x - 4.0) / 6.0)
        # In an ISN (WEE > 1), (I-W)^-1_{22} = (1 - WEE)/D < 0 (paradoxical response):
        # so d(rI)/d(WIE) = -(WEE - 1)*rE / D < 0 => dWIE_0 = -kick_I * D / ((WEE - 1)*rE) gives drI(0) = +kick_I!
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

    # Small-kick check of exact unstable eigenvalue mu_2 = +gI*(WEE-1)/D0
    _, rI0_sm, _, rI1_sm = run_noESS_kick(+1e-4, t_end=1.0)
    mu_obs = math.log((rI1_sm - rI_s) / (rI0_sm - rI_s)) / 1.0
    _, _, rE_up, rI_up = run_noESS_kick(+0.02, t_end=10.0)
    _, _, rE_dn, rI_dn = run_noESS_kick(-0.02, t_end=10.0)
    print(f"  no_ESS linear growth rate check: mu_obs={mu_obs:+.5f} vs exact +{mu_noESS_th:.5f}")
    print(f"  no_ESS paradoxical ISN divergence at t=10h: +0.02 kick -> rE={rE_up:.2f} (runaway!); -0.02 kick -> rE={rE_dn:.3f} (collapse!)")
    assert abs(mu_obs - mu_noESS_th) / mu_noESS_th < 0.02
    assert rE_up > 5.0 and rE_dn < 0.50

    # Closed-loop post-MD ODE trajectories + deprivation-induced Hopf bifurcation
    def run_md_ode(mode="intact", fE=0.5, fI=0.5, gE=0.008, gI=0.016, ltd_E=0.04, tau_ltd=8.0, t_max=140.0):
        dhE = -eps_E * hE0
        dhI = -eps_I_exact * hI0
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
        sol = solve_ivp(rhs, (0.0, t_max), [rE_s, rI_s, WEE0, WEI0, WIE0, WII0],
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

    # Deprivation-induced Hopf bifurcation test (ltd_E=0, pure input drop):
    t_h, rE_h, _, _ = run_md_ode(mode="intact", gE=0.008, gI=0.024, ltd_E=0.0, t_max=300.0)
    t_s, rE_s_tr, _, _ = run_md_ode(mode="intact", gE=0.008, gI=0.016, ltd_E=0.0, t_max=300.0)
    std_hopf = float(rE_h[t_h > 150.0].std())
    std_stab = float(rE_s_tr[t_s > 150.0].std())
    print(f"  Deprivation-induced Hopf test (t in [150,300]h): gI/gE=3.0 -> std(rE)={std_hopf:.4f} (Hopf!); gI/gE=2.0 -> std(rE)={std_stab:.2e} (stable)")
    assert std_hopf > 1.0 and std_stab < 0.01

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
    print(f"  hE/rE* = {hE_m/r_t:.3f} vs 1-lp = {1-lp_t:.4f} (breaks 1-pop bound by {(hE_m/r_t)/(1-lp_t):.1f}x!)")
    print(f"  True:     lp={lp_t:.4f}, tau={true_tau:.1f}")
    print(f"  Full E:   m_hat={m_all:.4f}, tau_hat={tau_all:.1f}")
    print(f"  2% sub:   m_hat={m_sub:.4f}, tau_hat={tau_sub:.1f} (n=50 of N=2500)")
    print(f"  Diag/Off: tau_diag={tau_diag:.1f}, tau_off={tau_off:.1f}, ratio={tau_diag/tau_off:.3f} (branching invariance ~1.00!)")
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
    # Numerical Jacobian cross-check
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
    print(f"  Exact focus-to-node h_quench        = {h_q:.6e} /ms ({1000*h_q:.4f} Hz/neuron)")
    print(f"  Self-consistent 2*sqrt(u*W*)*(r*)^(3/2) = {h_q_asymp:.6e} /ms ({1000*h_q_asymp:.4f} Hz/neuron)")
    assert abs(h_q - h_q_asymp) / h_q < 0.05

    prev_rho, prev_m = -1.0, 2.0
    for hv in (0.0, 1e-6, 1e-5, h_q, 5e-5, 1e-4, 5e-4):
        rho, W, m_eff, disc, mod_max, om = kinouchi_exact(hv, A, u, tau)
        reg = "FOCUS (quasicycles)" if disc < -1e-12 else ("BOUNDARY" if abs(disc) <= 1e-12 else "NODE (overdamped)")
        print(f"  h={1000*hv:7.4f} Hz | r*={1000*rho:6.3f} Hz | W*={W:.5f} | m_eff={m_eff:.5f} | |lam|={mod_max:.5f} | om={om:.5f} | {reg}")
        assert rho > prev_rho and m_eff < prev_m  # strict d(rho*)/dh > 0, d(m_eff)/dh < 0
        prev_rho, prev_m = rho, m_eff

    # N=50,000 stochastic verification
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
    banner("MODULE 4: Exact Hermite/Mehler Factor-of-2 MR Breakdown in Morrell et al. (2024)")
    print("[4A] Exact Hermite mode weights & crossover with mean coupling mu_J (eps=12, eta=4, N_F=5):")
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
            f"| th tau_diag/tau_off [50..200]={td_th:.1f}/{to_th:.1f}={td_th/to_th:.3f}"
        )
        if mu_J == 0.0:
            assert wo[0] == 0.0 and wo[2] == 0.0 and wo[4] == 0.0
            assert wo[1] / wo.sum() > 0.95
            assert td_th / to_th > 1.65
        elif mu_J == 0.5:
            assert 0.90 < td_th / to_th < 1.10

    # Asymptotic ratio check at large lags (k in [300, 600]) for mu_J = 0.0
    wd0, wo0 = morrell_exact_moments(eps=12.0, eta=4.0, N_F=5, mu_J=0.0)
    fl_as = np.arange(300, 601, 20)
    td_as = -1.0 / np.polyfit(fl_as, np.log([np.sum(wd0 * phi ** (ma * k)) for k in fl_as]), 1)[0]
    to_as = -1.0 / np.polyfit(fl_as, np.log([np.sum(wo0 * phi ** (ma * k)) for k in fl_as]), 1)[0]
    print(f"  Asymptotic lags [300..600] at mu_J=0.0: tau_diag={td_as:.2f}, tau_off={to_as:.2f}, ratio={td_as/to_as:.4f} (exact limit 2.0000)")
    assert abs(td_as / to_as - 2.0) < 0.03

    # Direct stochastic simulation (N=256 x 4 realizations, T=100000, eps=6, eta=2, N_F=5, tau_F=100)
    fl_sim = np.arange(30, 151, 5)
    print("\n[4B] Direct Stochastic Morrell (2024) Simulation (N=256x4, T=100000, eps=6, eta=2, N_F=5, tau_F=100, lags 30..150):")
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
            f"| exact theory {td_th:.1f}/{to_th:.1f} = {td_th/to_th:.3f}"
        )
        assert abs((td / to) - (td_th / to_th)) / (td_th / to_th) < 0.12
        if mu_J == 0.0:
            assert td / to > 1.45
        else:
            assert 0.90 < td / to < 1.15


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
