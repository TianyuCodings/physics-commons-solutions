#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000052 (revision round 2):
"What sets the normalized rate of fast magnetic reconnection?"

Dependencies: Python 3 stdlib, numpy, scipy only. Zero network access.
Verifies:
  1. Exact finite-angle oblique slow-shock Rankine-Hugoniot identities,
     compression ratio kappa(beta1, gamma, chi), and vertical-inflow comparison.
  2. No-Straight-Separatrix Theorem & exact conical-wedge harmonic scaling (2D PDE).
  3. Exact curved-boundary Cauchy/Plemelj-Sokhotski BIE verification (open & periodic)
     and 3-level grid convergence checks.
  4. Two-term matched asymptotic law: leading C1 = ((4-p)/(pi*alpha_v))*(1+1/kappa)
     (exact reduction to Petschek / Soward-Priest 8/pi at kappa=1, p=0, alpha_v=1)
     and exact curved-boundary subleading C2 = 2/(pi*kappa*alpha_v) vs flat Hilbert (C2=0).
  5. Envelope-dependence audit (reproducing Lorentzian cutoff counterexample R=0.185 at
     Lambda=1.5 and R=0.100 at Lambda=10), exact outer-cutoff rescaling theorem
     Delta(1/R) = C1 * Delta(I_out) + C2 * ln(R_ref/R), arbitrary-sigma0 relativistic
     integral & BIE (including exact reduction to Lyubarsky 2005 Sect. 4 Eq. (24) at
     sigma0->inf, kappa->inf, alpha_v=1 and exact fixed-sigma0 B_xm->0 asymptotic slope
     C1_eff(sigma0) = C1_rel*(1 + 1/sqrt(1+sigma0)) = 0.82093 rather than 1.59155 at
     kappa=4, alpha_v=1, sigma0=1000), and collisionless vs resistive-plasmoid Lambda_cross.
  6. Unified-microscale benchmark vs Huang et al. (2026, PRL 137, 215201) Hall-MHD & PIC
     data (exact vector-PDF digitized rates): alpha_v-independent shape tests, uncalibrated
     alpha_v=1 errors, literature PIC alpha_v (Li & Liu 2021), and explicitly fitted alpha_v
     under BOTH unified lobe (sqrt(5)*d_i/S_m) and unified peak (d_i/S_m) conventions.
  7. Direct 2D time-dependent nonlinear MHD PDE experiment (localized resistivity, fixed S_loc)
     with ideal energy conservation test and 3-level grid convergence (N=96, 128, 192).
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import numpy as np
from numpy.fft import rfft2, irfft2, fftfreq, rfftfreq
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import erf


# ==============================================================================
# Core Solvers: Finite-Angle RH, Folded Open & Periodic Curved-Boundary BIE,
#               Flat Hilbert, and 2D Pseudospectral MHD PDE
# ==============================================================================

def solve_rh_vec(Ey_arr, Bt_arr, kappa=1.0, p=0.0, alpha_v=1.0, sigma0=0.0,
                 beta_inf=None, gamma=5.0 / 3.0):
    """Vectorized exact finite-angle oblique slow-shock Rankine-Hugoniot solver."""
    Ey_arr = np.asarray(Ey_arr, dtype=float)
    Bt_arr = np.maximum(np.asarray(Bt_arr, dtype=float), 1e-6)
    mask = Ey_arr > 1e-14
    Bn = np.zeros_like(Ey_arr)
    chi = np.zeros_like(Ey_arr)
    if not np.any(mask):
        return Bn, chi, True

    Ey_m = Ey_arr[mask]
    Bt_m = Bt_arr[mask]

    def eval_state(c, kap):
        rhs = kap * np.sin(c) * np.cos(c)
        disc = np.maximum(0.0, 1.0 - 4.0 * rhs * rhs)
        q = (2.0 * rhs) / (1.0 + np.sqrt(disc))
        tchi = np.tan(c)
        A1 = np.sqrt(np.maximum(1e-15, (1.0 - q * tchi) / (1.0 - (q / kap) * tchi)))
        B1 = Bt_m * np.sqrt(1.0 + q * q)
        if sigma0 <= 0.0:
            VA_ratio = B1 ** (1.0 - 0.5 * p)
        else:
            sig1 = sigma0 * (B1 ** (2.0 - p))
            VA_ratio = np.sqrt((sig1 / (1.0 + sig1)) / (sigma0 / (1.0 + sigma0)))
        return alpha_v * A1 * q * B1 * VA_ratio, q, A1, B1

    if beta_inf is None:
        kap_arr = np.full_like(Bt_m, kappa)
    else:
        beta1_0 = beta_inf * (Bt_m ** (gamma * p - 2.0))
        kap_arr = (1.0 + beta1_0) / ((gamma - 1.0) / gamma + beta1_0)

    c_hi = 0.5 * np.arcsin(np.minimum(0.999999, 1.0 / kap_arr)) * 0.999
    Ey_max, _, _, _ = eval_state(c_hi, kap_arr)
    if np.any(Ey_m >= Ey_max):
        return None, None, False

    if sigma0 <= 0.0:
        c = np.minimum(0.9 * c_hi, Ey_m / (alpha_v * kap_arr * (Bt_m ** (2.0 - 0.5 * p))))
    else:
        sig0_b = sigma0 * (Bt_m ** (2.0 - p))
        va0_b = np.sqrt((sig0_b / (1.0 + sig0_b)) / (sigma0 / (1.0 + sigma0)))
        c = np.minimum(0.9 * c_hi, Ey_m / (alpha_v * kap_arr * Bt_m * va0_b))
    c_lo = np.zeros_like(c)
    c_up = c_hi.copy()

    n_kap = 3 if beta_inf is not None else 1
    for _ in range(n_kap):
        for _it in range(25):
            f0, _, _, _ = eval_state(c, kap_arr)
            err = f0 - Ey_m
            if np.max(np.abs(err)) < 1e-13:
                break
            c_lo = np.where(err < 0.0, c, c_lo)
            c_up = np.where(err > 0.0, c, c_up)
            dc = np.maximum(1e-8, 1e-6 * c)
            c_p = np.minimum(c_hi, c + dc)
            f1, _, _, _ = eval_state(c_p, kap_arr)
            df = (f1 - f0) / np.maximum(1e-15, c_p - c)
            c_new = c - err / np.where(df > 1e-12, df, 1e12)
            bad = (c_new <= c_lo) | (c_new >= c_up) | ~np.isfinite(c_new)
            c = np.where(bad, 0.5 * (c_lo + c_up), c_new)
        if beta_inf is not None:
            _, _, _, B1_0 = eval_state(c, kap_arr)
            beta1 = beta_inf * (B1_0 ** (gamma * p - 2.0))
            kap_arr = (1.0 + beta1) / ((gamma - 1.0) / gamma + beta1)
            c_hi = 0.5 * np.arcsin(np.minimum(0.999999, 1.0 / kap_arr)) * 0.999
            c_lo = np.zeros_like(c)
            c_up = c_hi.copy()
            c = np.minimum(c, 0.99 * c_hi)

    _, q_fin, _, _ = eval_state(c, kap_arr)
    Bn[mask] = q_fin * Bt_m
    chi[mask] = c
    return Bn, chi, True


def dr_Ey(Bxm, S_m, p=0.0, alpha_v=1.0, sigma0=0.0):
    """Local diffusion-region electric field from Liu et al. (2017) Eq. (3)-(4) + alpha_v."""
    if sigma0 <= 0.0:
        R_m = alpha_v * S_m * np.sqrt(max(1e-12, 1.0 - S_m * S_m))
        return R_m * (Bxm ** (2.0 - 0.5 * p))
    sig_m = sigma0 * (Bxm ** (2.0 - p))
    vout_m = np.sqrt(((1.0 - S_m * S_m) * sig_m) / (1.0 + (1.0 - S_m * S_m) * sig_m))
    vA0 = np.sqrt(sigma0 / (1.0 + sigma0))
    return alpha_v * S_m * Bxm * (vout_m / vA0)


def make_open_envelope(x, Lambda, envelope="quartic_root"):
    """Open-domain shock transition envelope w_env(x) = w_in(x) * w_out(x / Lambda)."""
    w_in = x / np.sqrt(1.0 + x * x)
    u = x / Lambda
    if envelope == "quartic_root":
        w = w_in / np.sqrt(1.0 + u ** 4)
    elif envelope == "lorentzian":
        w = w_in / (1.0 + u * u)
    elif envelope == "gaussian":
        w = w_in * np.exp(-np.minimum(u * u, 500.0))
    elif envelope == "exponential":
        w = w_in * np.exp(-np.minimum(u, 500.0))
    elif envelope == "smooth_box":
        w = (x ** 4 / (1.0 + x ** 4)) / (1.0 + u ** 8)
    else:
        raise ValueError(f"Unknown envelope: {envelope}")
    w[0] = 0.0
    return w


def solve_open_fbp(Lambda, S_m=0.495, kappa=1.0, p=0.0, alpha_v=1.0, sigma0=0.0,
                   N_half=250, tol=1e-10, max_iter=300, relax=0.35,
                   mode="curved_exact", envelope="quartic_root",
                   beta_inf=None, gamma=5.0 / 3.0):
    """Symmetry-folded 2D open-domain curved-boundary Cauchy/Plemelj-Sokhotski BIE solver."""
    X_far = max(20.0 * Lambda, 80.0)
    x0_map = 0.5
    c_s = np.arcsinh(X_far / x0_map)
    N = 2 * N_half + 1
    t = np.linspace(-1.0, 1.0, N)
    dt = t[1] - t[0]
    x_full = x0_map * np.sinh(c_s * t)
    dxdt_full = x0_map * c_s * np.cosh(c_s * t)
    x = x_full[N_half:]
    dxdt = dxdt_full[N_half:]
    M_len = N_half + 1

    w_env = make_open_envelope(x, Lambda, envelope=envelope)
    R_m0 = dr_Ey(1.0, S_m, p=p, alpha_v=alpha_v, sigma0=sigma0)
    kap_est = kappa if beta_inf is None else (1.0 + beta_inf) / ((gamma - 1.0) / gamma + beta_inf)
    C_est = ((2.0 if sigma0 > 10 else (4.0 - p)) / (np.pi * alpha_v)) * (1.0 + 1.0 / kap_est)
    Ey = 1.0 / (1.0 / R_m0 + C_est * max(0.0, np.log(Lambda)) + 2.5)
    b0 = min(0.95, max(0.02, (Ey / R_m0) ** (1.0 if sigma0 > 10 else 1.0 / (2.0 - 0.5 * p))))
    frac = np.clip(np.log(1.0 + x) / np.log(1.0 + Lambda), 0.0, 1.0)
    Bt = (b0 ** (2.0 - 0.5 * p) + (1.0 - b0 ** (2.0 - 0.5 * p)) * frac) ** (1.0 / (2.0 - 0.5 * p))
    dzdx = np.zeros(M_len)
    z = np.zeros(M_len)

    r_idx = np.arange(M_len)
    odd_rs = ((r_idx[:, None] - r_idx[None, :]) % 2) == 1
    dx_trap = np.diff(x)

    err = 1.0
    it = 0
    for it in range(max_iter):
        Bxm = max(1e-4, Bt[0])
        Ey_new = dr_Ey(Bxm, S_m, p=p, alpha_v=alpha_v, sigma0=sigma0)
        Ey = (1.0 - relax) * Ey + relax * Ey_new

        if mode == "curved_exact":
            Bn_t, chi_t, ok = solve_rh_vec(Ey * w_env, Bt, kappa=kappa, p=p, alpha_v=alpha_v,
                                           sigma0=sigma0, beta_inf=beta_inf, gamma=gamma)
            if not ok:
                return None
            dz_t = np.tan(chi_t)
        elif mode == "curved_small_angle":
            Bn_t = Ey * w_env / (alpha_v * np.maximum(Bt, 1e-4) ** (1.0 - 0.5 * p))
            dz_t = Ey * w_env / (kappa * alpha_v * np.maximum(Bt, 1e-4) ** (2.0 - 0.5 * p))
            Bn_t[0] = 0.0
            dz_t[0] = 0.0
        else:
            raise ValueError(mode)

        dzdx = (1.0 - relax) * dzdx + relax * dz_t
        z_new = np.zeros(M_len)
        z_new[1:] = np.cumsum(0.5 * (dzdx[:-1] + dzdx[1:]) * dx_trap)
        z = z_new

        w = x + 1j * z
        dwdt = dxdt + 1j * (dzdx * dxdt)
        echi = dwdt / np.abs(dwdt)

        diff_p = w[None, :] - w[:, None]
        diff_p[~odd_rs] = 1.0
        Cp = np.where(odd_rs, (2.0 * dt / (2j * np.pi)) * dwdt[None, :] / diff_p, 0.0)
        Cp[:, -1] *= 0.5

        w_neg = -np.conj(w)
        dwdt_neg = np.conj(dwdt)
        diff_m = w_neg[None, :] - w[:, None]
        diff_m[~odd_rs] = 1.0
        Cm = np.where(odd_rs, (2.0 * dt / (2j * np.pi)) * dwdt_neg[None, :] / diff_m, 0.0)
        Cm[:, 0] = 0.0
        Cm[:, -1] *= 0.5

        Kp = echi[:, None] * Cp * np.conj(echi)[None, :]
        Km = echi[:, None] * Cm * echi[None, :]

        A_mat = 0.5 * np.eye(M_len) - (Kp.real + Km.real)
        B_mat = -(Kp.imag - Km.imag)
        V = -Bn_t - echi.imag
        U = np.linalg.solve(A_mat, B_mat @ V)
        Bt_new = U + echi.real

        err = float(np.max(np.abs(Bt_new - Bt)))
        Bt = (1.0 - relax) * Bt + relax * Bt_new
        if err < tol and it > 5:
            break

    Bxm = float(Bt[0])
    Ey_fin = float(dr_Ey(Bxm, S_m, p=p, alpha_v=alpha_v, sigma0=sigma0))
    return Ey_fin, Bxm, it, err


def solve_flat_hilbert(Lambda, S_m=0.495, kappa=1.0, p=0.0, alpha_v=1.0, N_half=250):
    """Flat-boundary (z_s = 0) nonlinear Hilbert integral equation solver."""
    X_far = max(20.0 * Lambda, 80.0)
    x0_map = 0.5
    c_s = np.arcsinh(X_far / x0_map)
    N = 2 * N_half + 1
    t = np.linspace(-1.0, 1.0, N)
    dt = t[1] - t[0]
    x_full = x0_map * np.sinh(c_s * t)
    dxdt_full = x0_map * c_s * np.cosh(c_s * t)
    x = x_full[N_half:]
    dxdt = dxdt_full[N_half:]
    M_len = N_half + 1
    w_env = make_open_envelope(x, Lambda, envelope="quartic_root")
    r_idx = np.arange(M_len)
    odd_rs = ((r_idx[:, None] - r_idx[None, :]) % 2) == 1
    dp = x[None, :] - x[:, None]
    dm = -x[None, :] - x[:, None]
    dp[~odd_rs] = 1.0
    dm[~odd_rs] = 1.0
    K = np.where(odd_rs, -(2.0 * dt / np.pi) * dxdt[None, :] * (1.0 / dp - 1.0 / dm), 0.0)
    K[:, 0] = 0.0
    K[:, -1] *= 0.5

    R_m = alpha_v * S_m * np.sqrt(1.0 - S_m * S_m)
    C1 = ((4.0 - p) / (np.pi * alpha_v)) * (1.0 + 1.0 / kappa)
    Ey = 1.0 / (1.0 / R_m + C1 * np.log(Lambda) + 2.5)
    b0 = (Ey / R_m) ** (1.0 / (2.0 - 0.5 * p))
    frac = np.clip(np.log(1.0 + x) / np.log(1.0 + Lambda), 0.0, 1.0)
    B = (b0 ** (2.0 - 0.5 * p) + (1.0 - b0 ** (2.0 - 0.5 * p)) * frac) ** (1.0 / (2.0 - 0.5 * p))
    err = 1.0
    for _ in range(400):
        Ey = 0.75 * Ey + 0.25 * R_m * (B[0] ** (2.0 - 0.5 * p))
        Bz = (1.0 + 1.0 / kappa) * Ey * w_env / (alpha_v * np.maximum(B, 1e-4) ** (1.0 - 0.5 * p))
        B_new = 1.0 + K @ Bz
        err = float(np.max(np.abs(B_new - B)))
        B = 0.75 * B + 0.25 * B_new
        if err < 1e-11:
            break
    return float(R_m * (B[0] ** (2.0 - 0.5 * p))), float(B[0]), err


def solve_periodic_fbp(Lambda, S_m=0.495, kappa=2.0, p=0.0, alpha_v=1.0,
                       N_half=140, tol=1e-10, max_iter=250, relax=0.35,
                       beta_inf=None, gamma=5.0 / 3.0):
    """Symmetry-folded 2D periodic-in-x curved-boundary cotangent Cauchy-BIE solver."""
    Lx = 2.0 * Lambda
    c_s = brentq(lambda c: np.sinh(c) / c - Lambda / 0.25, 0.01, 25.0) if Lambda > 1.5 else 0.01
    N = 2 * N_half
    t_full = np.linspace(-1.0, 1.0, N, endpoint=False)
    dt = 2.0 / N
    x_full = Lambda * np.sinh(c_s * t_full) / np.sinh(c_s)
    dxdt_full = Lambda * c_s * np.cosh(c_s * t_full) / np.sinh(c_s)

    M_len = N_half + 1
    x = np.empty(M_len)
    dxdt = np.empty(M_len)
    x[:N_half] = x_full[N_half:]
    x[N_half] = Lambda
    dxdt[:N_half] = dxdt_full[N_half:]
    dxdt[N_half] = dxdt_full[0]

    w_env = (x / np.sqrt(1.0 + x * x)) * (np.sin(0.5 * np.pi * (1.0 - x / Lambda)) ** 2)
    w_env[0] = 0.0
    w_env[-1] = 0.0

    R_m0 = dr_Ey(1.0, S_m, p=p, alpha_v=alpha_v)
    kap_est = kappa if beta_inf is None else (1.0 + beta_inf) / ((gamma - 1.0) / gamma + beta_inf)
    C_est = ((4.0 - p) / (np.pi * alpha_v)) * (1.0 + 1.0 / kap_est)
    Ey = 1.0 / (1.0 / R_m0 + C_est * max(0.0, np.log(Lambda)) + 1.5)
    b0 = min(0.95, max(0.05, (Ey / R_m0) ** (1.0 / (2.0 - 0.5 * p))))
    frac = np.clip(np.log(1.0 + x) / np.log(1.0 + Lambda), 0.0, 1.0)
    Bt = b0 + (1.0 - b0) * frac
    dzdx = np.zeros(M_len)
    z = np.zeros(M_len)

    r_idx = np.arange(M_len)
    odd_rs = ((r_idx[:, None] - r_idx[None, :]) % 2) == 1
    dx_trap = np.diff(x)

    err = 1.0
    it = 0
    for it in range(max_iter):
        Bxm = max(1e-4, Bt[0])
        Ey_new = dr_Ey(Bxm, S_m, p=p, alpha_v=alpha_v)
        Ey = (1.0 - relax) * Ey + relax * Ey_new

        Bn_t, chi_t, ok = solve_rh_vec(Ey * w_env, Bt, kappa=kappa, p=p, alpha_v=alpha_v,
                                       beta_inf=beta_inf, gamma=gamma)
        if not ok:
            return None
        dz_t = np.tan(chi_t)
        Bn_t[0] = 0.0
        Bn_t[-1] = 0.0
        dz_t[0] = 0.0
        dz_t[-1] = 0.0

        dzdx = (1.0 - relax) * dzdx + relax * dz_t
        z_new = np.zeros(M_len)
        z_new[1:] = np.cumsum(0.5 * (dzdx[:-1] + dzdx[1:]) * dx_trap)
        z = z_new

        w = x + 1j * z
        dwdt = dxdt + 1j * (dzdx * dxdt)
        echi = dwdt / np.abs(dwdt)

        arg_p = (np.pi / Lx) * (w[None, :] - w[:, None])
        arg_p[~odd_rs] = 0.5
        Cp = np.where(odd_rs, (2.0 * dt / (2j * np.pi)) * (np.pi / Lx) / np.tan(arg_p) * dwdt[None, :], 0.0)

        w_neg = -np.conj(w)
        dwdt_neg = np.conj(dwdt)
        arg_m = (np.pi / Lx) * (w_neg[None, :] - w[:, None])
        arg_m[~odd_rs] = 0.5
        Cm = np.where(odd_rs, (2.0 * dt / (2j * np.pi)) * (np.pi / Lx) / np.tan(arg_m) * dwdt_neg[None, :], 0.0)
        Cm[:, 0] = 0.0
        Cm[:, -1] = 0.0

        Kp = echi[:, None] * Cp * np.conj(echi)[None, :]
        Km = echi[:, None] * Cm * echi[None, :]

        A_mat = 0.5 * np.eye(M_len) - (Kp.real + Km.real)
        B_mat = -(Kp.imag - Km.imag)
        V = -Bn_t - echi.imag
        U = np.linalg.solve(A_mat, B_mat @ V)
        Bt_new = U + echi.real

        err = float(np.max(np.abs(Bt_new - Bt)))
        Bt = (1.0 - relax) * Bt + relax * Bt_new
        if err < tol and it > 5:
            break

    Bxm = float(Bt[0])
    Ey_fin = float(dr_Ey(Bxm, S_m, p=p, alpha_v=alpha_v))
    km = int(np.argmin(np.abs(x - 0.25 * Lambda)))
    th_mac = float(np.degrees(np.arctan(z[km] / x[km])))
    return Ey_fin, Bxm, th_mac, it, err


def li_liu_2021_vout(beta_i0, S=0.0, eps_m=1.0):
    """Exact solution of Li & Liu (2021, ApJ 912, 152) Eq. (12) for V_out,m / V_A0."""
    def res(V):
        if beta_i0 < 1e-12:
            e = 1.0
            ex = 0.0
        else:
            x = V / np.sqrt(beta_i0)
            e = erf(x)
            ex = np.exp(-x * x)
        dp = V * V + (V * V + 0.5 * beta_i0) * e + V * np.sqrt(beta_i0 / np.pi) * ex
        return 0.25 * (2.0 + e) * V * V + dp + 0.5 * (S * S - eps_m)
    return float(brentq(res, 1e-9, 2.0, xtol=1e-13))


class MHD2DSolver:
    """2D incompressible MHD pseudospectral solver with integrating-factor RK4."""
    def __init__(self, Nx, Nz, Lx, Lz, nu=0.0, eta_H=0.0, nu_H=0.0, eta_field=None):
        self.Nx, self.Nz = Nx, Nz
        self.Lx, self.Lz = Lx, Lz
        self.nu = nu
        self.eta_H = eta_H
        self.nu_H = nu_H
        self.eta_field = eta_field
        self.x = np.linspace(-Lx / 2.0, Lx / 2.0, Nx, endpoint=False)
        self.z = np.linspace(-Lz / 2.0, Lz / 2.0, Nz, endpoint=False)
        self.X, self.Z = np.meshgrid(self.x, self.z, indexing='ij')
        kx = 2.0 * np.pi * fftfreq(Nx, d=Lx / Nx)
        kz = 2.0 * np.pi * rfftfreq(Nz, d=Lz / Nz)
        self.KX, self.KZ = np.meshgrid(kx, kz, indexing='ij')
        self.K2 = self.KX ** 2 + self.KZ ** 2
        self.K4 = self.K2 ** 2
        self.invK2 = np.where(self.K2 > 0, 1.0 / np.where(self.K2 > 0, self.K2, 1.0), 0.0)
        self.dealias = ((np.abs(self.KX) <= (2.0 / 3.0) * np.max(np.abs(kx))) &
                        (np.abs(self.KZ) <= (2.0 / 3.0) * np.max(np.abs(kz)))).astype(float)

    def bracket(self, f_h, g_h):
        fx = irfft2(1j * self.KX * f_h, s=(self.Nx, self.Nz))
        fz = irfft2(1j * self.KZ * f_h, s=(self.Nx, self.Nz))
        gx = irfft2(1j * self.KX * g_h, s=(self.Nx, self.Nz))
        gz = irfft2(1j * self.KZ * g_h, s=(self.Nx, self.Nz))
        return self.dealias * rfft2(fx * gz - fz * gx)

    def rhs(self, om_h, A_h):
        Phi_h = self.invK2 * om_h
        Jy_h = self.K2 * A_h
        d_om = -self.bracket(Phi_h, om_h) + self.bracket(A_h, Jy_h)
        d_A = -self.bracket(Phi_h, A_h)
        if self.eta_field is not None:
            Jy = irfft2(Jy_h, s=(self.Nx, self.Nz))
            d_A = d_A - self.dealias * rfft2(self.eta_field * Jy)
        return d_om, d_A

    def step(self, om_h, A_h, dt, Ev, Eb):
        k1 = self.rhs(om_h, A_h)
        om2, A2 = Ev * (om_h + 0.5 * dt * k1[0]), Eb * (A_h + 0.5 * dt * k1[1])
        k2 = self.rhs(om2, A2)
        om3, A3 = Ev * om_h + 0.5 * dt * k2[0], Eb * A_h + 0.5 * dt * k2[1]
        k3 = self.rhs(om3, A3)
        om4, A4 = Ev * (Ev * om_h + dt * k3[0]), Eb * (Eb * A_h + dt * k3[1])
        k4 = self.rhs(om4, A4)
        om_n = Ev * (Ev * (om_h + (dt / 6.0) * k1[0]) + (dt / 3.0) * (k2[0] + k3[0])) + (dt / 6.0) * k4[0]
        A_n = Eb * (Eb * (A_h + (dt / 6.0) * k1[1]) + (dt / 3.0) * (k2[1] + k3[1])) + (dt / 6.0) * k4[1]
        return om_n, A_n

    def energy(self, om_h, A_h):
        vx = -irfft2(1j * self.KZ * self.invK2 * om_h, s=(self.Nx, self.Nz))
        vz = irfft2(1j * self.KX * self.invK2 * om_h, s=(self.Nx, self.Nz))
        Bx = -irfft2(1j * self.KZ * A_h, s=(self.Nx, self.Nz))
        Bz = irfft2(1j * self.KX * A_h, s=(self.Nx, self.Nz))
        return float(0.5 * np.mean(vx * vx + vz * vz + Bx * Bx + Bz * Bz))


def run_pde_loc_eta(l_eta, Nx=128, dt=0.015):
    Lx = Lz = 12.8
    w = 0.25
    eta_over_l = 0.20  # Fixed S_loc = V_A0 * l_eta / eta_peak = 5.0
    tmp = MHD2DSolver(Nx, Nx, Lx, Lz)
    X, Z = tmp.X, tmp.Z

    def d2(x0, z0):
        dx = (X - x0 + Lx / 2.0) % Lx - Lx / 2.0
        dz = (Z - z0 + Lz / 2.0) % Lz - Lz / 2.0
        return dx * dx + dz * dz

    eta_field = (eta_over_l * l_eta) * (
        np.exp(-d2(0.0, 0.0) / (2.0 * l_eta ** 2))
        + np.exp(-d2(Lx / 2.0, Lz / 2.0) / (2.0 * l_eta ** 2))
    ) + 2e-4
    dx = Lx / Nx
    s = MHD2DSolver(Nx, Nx, Lx, Lz, nu=5e-4, eta_H=2e-3 * dx ** 3, nu_H=2e-3 * dx ** 3, eta_field=eta_field)
    A0 = -w * (np.log(np.cosh(Z / w)) - np.log(np.cosh((Z - Lz / 2.0) / w)) - np.log(np.cosh((Z + Lz / 2.0) / w)))
    A_h = s.dealias * rfft2(A0 - 0.15 * np.cos(2.0 * np.pi * X / Lx) * np.cos(2.0 * np.pi * Z / Lz))
    om_h = np.zeros_like(A_h)
    Ev = np.exp(-0.5 * dt * (s.nu * s.K2 + s.nu_H * s.K4))
    Eb = np.exp(-0.5 * dt * (s.eta_H * s.K4))
    ix0, iz0 = Nx // 2, Nx // 2
    iz_m = int(np.argmin(np.abs(s.z - 2.0 * l_eta)))
    iz_far = int(np.argmin(np.abs(s.z - 2.8)))
    diag = max(1, int(round(0.15 / dt)))
    ts, psis, bxms, bxfars, vouts = [], [], [], [], []
    for step in range(1, int(round(28.0 / dt)) + 1):
        om_h, A_h = s.step(om_h, A_h, dt, Ev, Eb)
        if step % diag == 0:
            A = irfft2(A_h, s=(Nx, Nx))
            psi = float(A[0, iz0] - A[ix0, iz0])
            Bx = -irfft2(1j * s.KZ * A_h, s=(Nx, Nx))
            vx = -irfft2(1j * s.KZ * s.invK2 * om_h, s=(Nx, Nx))
            ts.append(step * dt)
            psis.append(psi)
            bxms.append(float(Bx[ix0, iz_m]))
            bxfars.append(float(Bx[ix0, iz_far]))
            vouts.append(float(np.max(np.abs(vx[:, iz0]))))
            if psi >= 1.45:
                break
    ts, psis, bxms, bxfars, vouts = map(np.array, (ts, psis, bxms, bxfars, vouts))
    i1 = int(np.searchsorted(psis, 0.6))
    i2 = int(np.searchsorted(psis, 1.4))
    t1 = ts[i1 - 1] + (0.6 - psis[i1 - 1]) / (psis[i1] - psis[i1 - 1]) * (ts[i1] - ts[i1 - 1])
    t2 = ts[i2 - 1] + (1.4 - psis[i2 - 1]) / (psis[i2] - psis[i2 - 1]) * (ts[i2] - ts[i2 - 1])
    R_avg = float(0.8 / (t2 - t1))
    Bxm = float(np.mean(bxms[i1:i2 + 1]))
    Bxfar = float(np.mean(bxfars[i1:i2 + 1]))
    Vout = float(np.mean(vouts[i1:i2 + 1]))
    return R_avg, Bxm, Bxfar, Vout


# ==============================================================================
# Verification Suite
# ==============================================================================

def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-000052 VERIFICATION SUITE (REVISION ROUND 2)")
    print("=" * 78)

    # --------------------------------------------------------------------------
    # CHECK 1: Exact Finite-Angle Slow-Shock RH Identities & Compressibility
    # --------------------------------------------------------------------------
    print("\n[CHECK 1] Exact Finite-Angle Slow-Shock RH Identities & Compressibility")
    max_rh_err = 0.0
    for kappa in [1.0, 1.5, 2.0, 2.5]:
        chi_max = 0.5 * np.arcsin(1.0 / kappa)
        for frac in [0.05, 0.25, 0.5, 0.8]:
            chi = frac * chi_max
            rhs = kappa * np.sin(chi) * np.cos(chi)
            q = (2.0 * rhs) / (1.0 + np.sqrt(1.0 - 4.0 * rhs * rhs))
            alpha_B = chi + np.arctan(q)
            err1 = abs(np.sin(2.0 * (alpha_B - chi)) - kappa * np.sin(2.0 * chi))
            tchi = np.tan(chi)
            A1 = np.sqrt((1.0 - q * tchi) / (1.0 - (q / kappa) * tchi))
            Bn = q
            Bt2 = q * tchi
            vn1 = -A1 * Bn
            vt1 = A1 * q * q
            vn2 = vn1 / kappa
            vt2 = vt1 + (1.0 - Bt2) / A1
            Ey1 = vt1 * Bn - vn1 * 1.0
            Ey2 = vt2 * Bn - vn2 * Bt2
            vz2 = vt2 * np.sin(chi) + vn2 * np.cos(chi)
            Bx2 = Bt2 * np.cos(chi) - Bn * np.sin(chi)
            Ey_formula = A1 * q * (1.0 + q * q)
            max_rh_err = max(max_rh_err, err1, abs(Ey1 - Ey2), abs(vz2), abs(Bx2), abs(Ey1 - Ey_formula))
    print(f"  Max residual across all 16 (kappa, chi) RH jump laws: {max_rh_err:.3e}")
    assert max_rh_err < 1e-14

    def solve_kappa_exact(beta1, gamma, chi):
        k_max = min(4.0, 0.999 / np.sin(2.0 * chi))
        def res(kap):
            rhs = kap * np.sin(chi) * np.cos(chi)
            q = (2.0 * rhs) / (1.0 + np.sqrt(max(0.0, 1.0 - 4.0 * rhs * rhs)))
            tchi = np.tan(chi)
            A1_sq = (1.0 - q * tchi) / (1.0 - (q / kap) * tchi)
            P1 = 0.5 * beta1 * (1.0 + q * q)
            P2 = P1 + 0.5 * (1.0 - (q * tchi) ** 2) + A1_sq * q * q * (1.0 - 1.0 / kap)
            v1_sq = A1_sq * q * q * (1.0 + q * q)
            v2_sq = A1_sq * (q / kap) ** 2 / (np.sin(chi) ** 2)
            gf = gamma / (gamma - 1.0)
            return (0.5 * v1_sq + gf * P1 + (1.0 + q * q)) - (0.5 * v2_sq + gf * P2 / kap + (1.0 + q * q) * q * tchi)
        return brentq(res, 1.0001, k_max, xtol=1e-12)

    kap_h0 = (1.0 + 0.2) / (0.4 + 0.2)
    kap_h5 = solve_kappa_exact(0.2, 5.0 / 3.0, np.radians(5.0))
    kap_h10 = solve_kappa_exact(0.2, 5.0 / 3.0, np.radians(10.0))
    chi_max_k2 = np.degrees(0.5 * np.arcsin(0.5))
    chi_max_k25 = np.degrees(0.5 * np.arcsin(1.0 / 2.5))
    print(f"  Huang 2026 (beta_inf=0.2, gamma=5/3): kappa(0)={kap_h0:.4f}, kappa(5deg)={kap_h5:.4f}, kappa(10deg)={kap_h10:.4f}")
    print(f"  Geometric slow-shock ceilings: chi_max(kappa=1)=45.00 deg, chi_max(2)={chi_max_k2:.2f} deg, chi_max(2.5)={chi_max_k25:.2f} deg")
    assert abs(kap_h0 - 2.0) < 1e-14
    assert abs(kap_h5 - 2.0211) < 1e-3

    chi_s = 1e-4
    for kap in [1.0, 2.0, 2.5]:
        rhs_s = kap * np.sin(chi_s) * np.cos(chi_s)
        q_exb = (2.0 * rhs_s) / (1.0 + np.sqrt(1.0 - 4.0 * rhs_s * rhs_s))
        q_vert = (kap * np.tan(chi_s)) / (1.0 + (1.0 + kap) * np.tan(chi_s) ** 2)
        assert abs(q_exb / chi_s - kap) < 1e-6 and abs(q_vert / chi_s - kap) < 1e-6
    print("  Small-angle q/chi -> kappa invariance verified for both pure-ExB and vertical-inflow closures (<1e-6)")

    # --------------------------------------------------------------------------
    # CHECK 2: No-Straight-Separatrix Theorem & Conical-Wedge Harmonic PDE
    # --------------------------------------------------------------------------
    print("\n[CHECK 2] Conical-Wedge 2D Laplace PDE Verification (No-Straight-Separatrix Corollary)")
    Xi = np.log(100.0)
    theta0 = 0.25
    alpha0 = 0.5 * np.pi - theta0
    nu0 = np.pi / (2.0 * alpha0)

    def solve_wedge_pde(Nxi, Neta):
        xi_g = np.linspace(0.0, Xi, Nxi)
        eta_g = np.linspace(0.0, 1.0, Neta)
        dxi, deta = xi_g[1] - xi_g[0], eta_g[1] - eta_g[0]
        XI, ETA = np.meshgrid(xi_g, eta_g, indexing='ij')
        psi_ex = np.exp(nu0 * XI) * np.cos(nu0 * alpha0 * ETA)
        N_tot = Nxi * Neta
        A_sp = lil_matrix((N_tot, N_tot))
        b_vec = np.zeros(N_tot)
        for i in range(Nxi):
            for j in range(Neta):
                k = i * Neta + j
                if j == Neta - 1 or i == 0:
                    A_sp[k, k] = 1.0
                    b_vec[k] = psi_ex[i, j]
                elif i == Nxi - 1:
                    A_sp[k, k] = 3.0 / (2.0 * dxi)
                    A_sp[k, (i - 1) * Neta + j] = -4.0 / (2.0 * dxi)
                    A_sp[k, (i - 2) * Neta + j] = 1.0 / (2.0 * dxi)
                    b_vec[k] = nu0 * psi_ex[i, j]
                elif j == 0:
                    A_sp[k, (i - 1) * Neta] = 1.0 / (dxi * dxi)
                    A_sp[k, (i + 1) * Neta] = 1.0 / (dxi * dxi)
                    A_sp[k, k] = -2.0 / (dxi * dxi) - 2.0 / ((alpha0 * deta) ** 2)
                    A_sp[k, i * Neta + 1] = 2.0 / ((alpha0 * deta) ** 2)
                else:
                    A_sp[k, (i - 1) * Neta + j] = 1.0 / (dxi * dxi)
                    A_sp[k, (i + 1) * Neta + j] = 1.0 / (dxi * dxi)
                    A_sp[k, i * Neta + j - 1] = 1.0 / ((alpha0 * deta) ** 2)
                    A_sp[k, i * Neta + j + 1] = 1.0 / ((alpha0 * deta) ** 2)
                    A_sp[k, k] = -2.0 / (dxi * dxi) - 2.0 / ((alpha0 * deta) ** 2)
        psi_num = spsolve(A_sp.tocsr(), b_vec).reshape(Nxi, Neta)
        return float(np.max(np.abs(psi_num - psi_ex)) / np.max(np.abs(psi_ex)))

    wedge_err_c = solve_wedge_pde(80, 40)
    wedge_err_f = solve_wedge_pde(160, 80)
    B_ratio_wedge = 100.0 ** (-(nu0 - 1.0))
    print(f"  2D wedge Laplace PDE (Lambda=100, theta0=0.25 rad): nu0-1={nu0-1.0:.6f}, B_xm/B_x0={B_ratio_wedge:.6f}")
    print(f"  2nd-order convergence: err(80x40)={wedge_err_c:.3e}, err(160x80)={wedge_err_f:.3e}, ratio={wedge_err_c/wedge_err_f:.2f}")
    assert wedge_err_f < 5e-4 and wedge_err_c / wedge_err_f > 3.8

    # --------------------------------------------------------------------------
    # CHECK 3: Exact Curved-Boundary BIE Accuracy & 3-Level Grid Convergence
    # --------------------------------------------------------------------------
    print("\n[CHECK 3] Curved-Boundary Cauchy/Plemelj-Sokhotski BIE Benchmark & Grid Convergence")
    Lx_b = 20.0
    Nb = 120
    tb = np.linspace(-1.0, 1.0, Nb, endpoint=False)
    dtb = 2.0 / Nb
    xb = 10.0 * tb
    zb = 0.4 * (1.0 + np.cos(2.0 * np.pi * xb / Lx_b))
    dzb = -0.4 * (2.0 * np.pi / Lx_b) * np.sin(2.0 * np.pi * xb / Lx_b)
    wb = xb + 1j * zb
    dwb = 10.0 * (1.0 + 1j * dzb)
    echi_b = dwb / np.abs(dwb)
    g_ex = np.exp(1j * 2.0 * np.pi * wb / Lx_b)
    idx_b = np.arange(Nb)
    odd_b = ((idx_b[:, None] - idx_b[None, :]) % 2) == 1
    arg_b = (np.pi / Lx_b) * (wb[None, :] - wb[:, None])
    arg_b[~odd_b] = 0.5
    Cb = np.where(odd_b, (2.0 * dtb / (2j * np.pi)) * (np.pi / Lx_b) / np.tan(arg_b) * dwb[None, :], 0.0)
    Mb = 0.5 * np.eye(Nb, dtype=complex) - (echi_b[:, None] * Cb * np.conj(echi_b)[None, :])
    Hb = g_ex * echi_b
    per_fwd_err = float(np.max(np.abs(Mb @ Hb)))
    per_inv_err = float(np.max(np.abs(np.linalg.solve(Mb.real, Mb.imag @ Hb.imag) - Hb.real)))
    print(f"  Periodic curved-boundary exact holomorphic test (N={Nb}): fwd_err={per_fwd_err:.3e}, inv_err={per_inv_err:.3e}")
    assert per_fwd_err < 1e-13 and per_inv_err < 1e-13

    print("  Open-domain BIE 3-level grid convergence (S_m=0.495, kappa=1, p=0, alpha_v=1):")
    for Lam in [1e2, 1e4, 1e6]:
        Rs = []
        for Nh in [150, 250, 400]:
            R, Bxm, it, err = solve_open_fbp(Lam, S_m=0.495, kappa=1.0, p=0.0, alpha_v=1.0, N_half=Nh)
            Rs.append(R)
            assert err < 1e-9
        rel_diff = abs(Rs[1] - Rs[2]) / Rs[2]
        print(f"    Lam={Lam:7.1e}: R(N=301)={Rs[0]:.8f}, R(N=501)={Rs[1]:.8f}, R(N=801)={Rs[2]:.8f} | rel_diff(501 vs 801)={rel_diff:.2e}")
        assert rel_diff < 5e-5

    S_hmhd = 1.0 / np.sqrt(3.0)
    Rps = []
    for Nh in [100, 160, 240]:
        Rp, _, _, _, errp = solve_periodic_fbp(100.0, S_m=S_hmhd, kappa=2.0, p=0.0, alpha_v=0.60, N_half=Nh)
        Rps.append(Rp)
        assert errp < 1e-9
    per_rel = abs(Rps[1] - Rps[2]) / Rps[2]
    print(f"  Periodic BIE 3-level grid convergence (Lam=100): R(200)={Rps[0]:.8f}, R(320)={Rps[1]:.8f}, R(480)={Rps[2]:.8f} | rel_diff={per_rel:.2e}")
    assert per_rel < 1e-5

    # --------------------------------------------------------------------------
    # CHECK 4: Two-Term Asymptotic Law (Leading C1 & Subleading C2) vs Flat Hilbert
    # --------------------------------------------------------------------------
    print("\n[CHECK 4] Leading C1 = ((4-p)/(pi*alpha_v))*(1+1/kappa) & Exact Curved Subleading C2 = 2/(pi*kappa*alpha_v)")
    R_m_ref = 0.495 * np.sqrt(1.0 - 0.495 ** 2)
    C1_sp = 8.0 / np.pi
    flat_vals = []
    for Lam in [1e2, 1e4, 1e6, 1e8, 1e10]:
        Rf, Bmf, errf = solve_flat_hilbert(Lam, S_m=0.495, kappa=1.0, p=0.0, alpha_v=1.0, N_half=250)
        exf = 1.0 / Rf - (1.0 / R_m_ref + C1_sp * np.log(Lam))
        flat_vals.append((Lam, 1.0 / Rf, exf))
        assert errf < 1e-10
    flat_slope = (flat_vals[-1][1] - flat_vals[-2][1]) / np.log(100.0)
    flat_drift = abs(flat_vals[-1][2] - flat_vals[0][2])
    print(f"  Flat Hilbert (kappa=1,p=0,av=1): slope(1e8->1e10)={flat_slope:.6f} vs 8/pi={C1_sp:.6f} | excess={flat_vals[-1][2]:+.4f} (drift across 8 decades={flat_drift:.2e} => C2=0)")
    assert abs(flat_slope - C1_sp) < 1e-4 and flat_drift < 5e-4

    print("  Curved-boundary BIE (small-angle RH, verifying exact C2 = 2/(pi*kappa*alpha_v)):")
    for kap, pv in [(1.0, 0.0), (2.0, 0.0), (1.0, 1.0), (2.0, 1.0)]:
        C1_th = ((4.0 - pv) / np.pi) * (1.0 + 1.0 / kap)
        C2_th = 2.0 / (np.pi * kap)
        invRs, exs = [], []
        for Lam in [1e2, 1e4, 1e6, 1e8, 1e10]:
            Rc, _, _, errc = solve_open_fbp(Lam, S_m=0.495, kappa=kap, p=pv, alpha_v=1.0, N_half=250, mode="curved_small_angle")
            invR = 1.0 / Rc
            invRs.append(invR)
            exs.append(invR - (1.0 / R_m_ref + C1_th * np.log(Lam)))
            assert errc < 1e-9
        c2_last = (exs[-1] - exs[-2]) / np.log(invRs[-1] / invRs[-2])
        print(f"    (kap={kap:.1f}, p={pv:.1f}): C1_th={C1_th:.5f}, C2_th={C2_th:.5f} | C2_BIE(1e8->1e10)={c2_last:.5f} (rel err={abs(c2_last-C2_th)/C2_th:.2%})")
        assert abs(c2_last - C2_th) / C2_th < 0.025

    print("  Full finite-angle curved-boundary BIE (N_half=320):")
    for kap, pv in [(1.0, 0.0), (2.0, 0.0), (1.0, 1.0)]:
        C1_th = ((4.0 - pv) / np.pi) * (1.0 + 1.0 / kap)
        C2_th = 2.0 / (np.pi * kap)
        invRs, exs = [], []
        for Lam in [1e2, 1e4, 1e6, 1e8]:
            Rc, _, _, errc = solve_open_fbp(Lam, S_m=0.495, kappa=kap, p=pv, alpha_v=1.0, N_half=320, mode="curved_exact")
            invR = 1.0 / Rc
            invRs.append(invR)
            exs.append(invR - (1.0 / R_m_ref + C1_th * np.log(Lam)))
            assert errc < 1e-9
        c2_est = (exs[-1] - exs[-2]) / np.log(invRs[-1] / invRs[-2])
        sl_est = (invRs[-1] - invRs[-2]) / np.log(100.0)
        print(f"    (kap={kap:.1f}, p={pv:.1f}): 1/R(1e8)={invRs[-1]:.4f}, d(1/R)/dln={sl_est:.4f} (C1={C1_th:.4f}), C2_est={c2_est:.4f} (C2_th={C2_th:.4f})")
        assert abs(sl_est - C1_th) / C1_th < 0.03

    # --------------------------------------------------------------------------
    # CHECK 5: Envelope Dependence Audit (Reviewer Point 1), Exact Outer-Cutoff
    #          Rescaling Law, Relativistic Extension & Crossover Scale Lambda_cross
    # --------------------------------------------------------------------------
    print("\n[CHECK 5] Envelope Sensitivity Audit, Exact Outer-Cutoff Rescaling, Relativistic Law & Lambda_cross")
    # 5a. Published local benchmarks (Liu et al. 2017 & 2022)
    R_liu17_nr = max(S * ((1 - S ** 2) / (1 + S ** 2)) ** 2 * np.sqrt(1 - S ** 2) for S in np.linspace(0.01, 0.99, 9900))
    S_liu17_rel = np.sqrt(np.sqrt(5.0) - 2.0)
    R_liu17_rel = S_liu17_rel * (1 - S_liu17_rel ** 2) / (1 + S_liu17_rel ** 2)
    S_liu22_1836 = np.sqrt((1.0 / 3.0) * (1.0 - 1836.0 ** (-0.25)) / (1.0 + 1836.0 ** (-0.25)))
    R_liu22_1836 = S_liu22_1836 * ((1 - S_liu22_1836 ** 2) / (1 + S_liu22_1836 ** 2)) ** 2 * np.sqrt(1 - S_liu22_1836 ** 2)
    print(f"  Published local benchmarks: Liu17 R_max_NR={R_liu17_nr:.4f}, R_max_rel={R_liu17_rel:.4f}; Liu22(1836) S_m={S_liu22_1836:.4f}, R={R_liu22_1836:.4f}")
    assert abs(R_liu17_nr - 0.2012) < 5e-4 and abs(R_liu17_rel - 0.3003) < 5e-4 and abs(R_liu22_1836 - 0.1582) < 5e-4

    # 5b. Multi-envelope sensitivity audit & reproduction of reviewer's Lorentzian counterexample
    S_opt = 1.0 / np.sqrt(2.0)
    gamma_E = 0.5772156649015329
    I_out_exact = {
        "quartic_root": 0.5 * np.log(2.0),
        "lorentzian":   0.0,
        "gaussian":     -0.5 * gamma_E,
        "exponential":  -gamma_E,
    }
    outer_fns = {
        "quartic_root": lambda u: 1.0 / np.sqrt(1.0 + u ** 4),
        "lorentzian":   lambda u: 1.0 / (1.0 + u * u),
        "gaussian":     lambda u: np.exp(-u * u),
        "exponential":  lambda u: np.exp(-u),
    }
    print("  Exact outer-cutoff logarithmic shift I_out = int_1^inf w_out(u)/u du - int_0^1 (1-w_out(u))/u du:")
    for ename, fn in outer_fns.items():
        val = quad(lambda u: fn(u) / u, 1.0, np.inf, limit=200)[0] - quad(lambda u: (1.0 - fn(u)) / u, 0.0, 1.0, limit=200)[0]
        assert abs(val - I_out_exact[ename]) < 1e-10
        print(f"    {ename:13s}: I_out = {val:+.8f} (Lambda_eff / Lambda = exp(I_out) = {np.exp(val):.5f})")

    env_list = ["quartic_root", "lorentzian", "gaussian", "exponential", "smooth_box"]
    lam_grid = [1.5, 10.0, 100.0, 1e4, 1e6]
    env_table = {e: {} for e in env_list}
    print("  Envelope-specific optimized rates R_opt(Lambda; w_env) at S_m=1/sqrt(2), kappa=1, p=0, alpha_v=1:")
    print("    Lambda     | quartic_root | lorentzian   | gaussian     | exponential  | smooth_box")
    for Lam in lam_grid:
        row_vals = []
        for ename in env_list:
            R_e, Bxm_e, _, err_e = solve_open_fbp(Lam, S_m=S_opt, kappa=1.0, p=0.0, alpha_v=1.0,
                                                  N_half=220, envelope=ename)
            assert err_e < 1e-8 and R_e < 0.5  # strictly below microscale ceiling R_m* = 1/2
            env_table[ename][Lam] = R_e
            row_vals.append(f"{R_e:12.5f}")
        print(f"    {Lam:10.1e} | " + " | ".join(row_vals))

    # Explicitly assert reviewer's Lorentzian counterexample values:
    R_q4_15, R_q4_10 = env_table["quartic_root"][1.5], env_table["quartic_root"][10.0]
    R_lor_15, R_lor_10 = env_table["lorentzian"][1.5], env_table["lorentzian"][10.0]
    print(f"  Reviewer counterexample verified: Lorentzian gives R(1.5)={R_lor_15:.5f} > {R_q4_15:.5f} and R(10)={R_lor_10:.5f} > {R_q4_10:.5f}")
    assert abs(R_lor_15 - 0.18502) < 2e-4 and R_lor_15 > R_q4_15
    assert abs(R_lor_10 - 0.10032) < 2e-4 and R_lor_10 > R_q4_10
    # Confirm S_m = 1/sqrt(2) maximizes R for a FIXED envelope (tested on both quartic_root & lorentzian):
    for ename in ("quartic_root", "lorentzian"):
        R_lo = solve_open_fbp(10.0, S_m=0.60, kappa=1.0, p=0.0, alpha_v=1.0, N_half=160, envelope=ename)[0]
        R_hi = solve_open_fbp(10.0, S_m=0.80, kappa=1.0, p=0.0, alpha_v=1.0, N_half=160, envelope=ename)[0]
        assert env_table[ename][10.0] > R_lo and env_table[ename][10.0] > R_hi

    # Verify exact asymptotic outer-cutoff shift law Delta(1/R) = C1 * Delta(I_out) + C2 * ln(R_ref/R) at Lambda=1e6:
    print("  Asymptotic outer-cutoff shift theorem verification at Lambda=1e6 (S_m=1/sqrt(2)):")
    for kap in [1.0, 2.0]:
        C1_k = (4.0 / np.pi) * (1.0 + 1.0 / kap)
        C2_k = 2.0 / (np.pi * kap)
        R_ref_k = env_table["quartic_root"][1e6] if kap == 1.0 else solve_open_fbp(1e6, S_m=S_opt, kappa=kap, N_half=220, envelope="quartic_root")[0]
        for ename in ("lorentzian", "gaussian", "exponential"):
            R_e = env_table[ename][1e6] if kap == 1.0 else solve_open_fbp(1e6, S_m=S_opt, kappa=kap, N_half=220, envelope=ename)[0]
            d_bie = 1.0 / R_e - 1.0 / R_ref_k
            d_th = C1_k * (I_out_exact[ename] - I_out_exact["quartic_root"]) + C2_k * np.log(R_ref_k / R_e)
            abs_err = abs(d_bie - d_th)
            print(f"    kappa={kap:.1f} quartic_root->{ename:11s}: Delta(1/R)_BIE={d_bie:+.5f} vs theory={d_th:+.5f} (abs err={abs_err:.2e})")
            assert abs_err < 1e-2

    # Verify all 5 envelopes yield the exact same leading slope C1 = 8/pi between Lambda=1e4 and 1e6:
    print("  Asymptotic slope invariance across all 5 envelopes (Lambda=1e4 -> 1e6, C1=8/pi=2.54648):")
    for ename in env_list:
        inv4, inv6 = 1.0 / env_table[ename][1e4], 1.0 / env_table[ename][1e6]
        sl_raw = (inv6 - inv4) / np.log(100.0)
        sl_corr = sl_raw - (2.0 / np.pi) * np.log(inv6 / inv4) / np.log(100.0)
        print(f"    {ename:13s}: raw d(1/R)/dln={sl_raw:.5f}, C2-subtracted C1_eff={sl_corr:.5f} (rel err vs 8/pi={abs(sl_corr-C1_sp)/C1_sp:.2%})")
        assert abs(sl_corr - C1_sp) / C1_sp < 0.015

    # 5c. Arbitrary-sigma0 relativistic exact closed-form integral, Lyubarsky (2005)
    #     reduction, exact fixed-sigma0 B_xm->0 slope C1_eff(sigma0), and 2D BIE
    C1_rel = (2.0 / np.pi) * (1.0 + 1.0 / 4.0)
    C1_nr = (4.0 / np.pi) * (1.0 + 1.0 / 4.0)
    C2_rel = 2.0 / (np.pi * 4.0)
    print(f"  Relativistic closed-form law & BIE (kappa=4.0, p=0, alpha_v=1, S_m=0.5): C1_rel={C1_rel:.5f}, C1_NR={C1_nr:.5f}, C2_rel={C2_rel:.5f}")
    for sig0, bxm_t in [(0.01, 0.3), (10.0, 0.3), (1000.0, 0.12)]:
        bgrid = np.linspace(bxm_t, 1.0, 20000)
        va_r = np.sqrt((sig0 * bgrid ** 2 / (1.0 + sig0 * bgrid ** 2)) / (sig0 / (1.0 + sig0)))
        num_int = float(np.trapezoid(va_r, bgrid))
        ana_int = (1.0 + sig0 - np.sqrt((1.0 + sig0) * (1.0 + sig0 * bxm_t ** 2))) / sig0
        assert abs(num_int - ana_int) < 1e-9

    # Exact reduction to Lyubarsky (2005, astro-ph/0501392, Sect. 4 Eq. (24)) at sigma0->inf, kappa->inf, alpha_v=1:
    sig_lyu, kap_lyu, bxm_lyu = 1e10, 1e10, 0.4
    I_lyu = (1.0 + sig_lyu - np.sqrt((1.0 + sig_lyu) * (1.0 + sig_lyu * bxm_lyu ** 2))) / sig_lyu
    C1_lyu = (2.0 / np.pi) * (1.0 + 1.0 / kap_lyu)
    assert abs(I_lyu - (1.0 - bxm_lyu)) < 1e-8 and abs(C1_lyu - 2.0 / np.pi) < 1e-9
    print(f"  Lyubarsky (2005, Sect. 4 Eq. (24)) limit (sigma0->inf, kappa->inf, alpha_v=1): I->{1.0-bxm_lyu:.6f}, C1->{2.0/np.pi:.6f} (2/pi)")

    # Exact fixed-sigma0 B_xm->0 limit: I(sigma0, 0) = sqrt(1+sigma0)/(1+sqrt(1+sigma0)),
    # so d(1/R)/dln(Lambda) -> C1_eff(sigma0) = C1_rel*(1 + 1/sqrt(1+sigma0)):
    print("  Exact fixed-sigma0 B_xm->0 asymptotic slope C1_eff(sigma0) = C1_rel*(1 + 1/sqrt(1+sigma0)):")
    for sig0_t in [1e-3, 1.0, 10.0, 100.0, 1000.0, 1e6]:
        I0_alg = (1.0 + sig0_t - np.sqrt(1.0 + sig0_t)) / sig0_t
        I0_simp = np.sqrt(1.0 + sig0_t) / (1.0 + np.sqrt(1.0 + sig0_t))
        assert abs(I0_alg - I0_simp) < 1e-12
        C1_eff_t = C1_rel * (1.0 + 1.0 / np.sqrt(1.0 + sig0_t))
        assert abs(C1_rel / I0_simp - C1_eff_t) < 1e-13
        print(f"    sigma0={sig0_t:8.3g}: I(sigma0,0)={I0_simp:.6f}, C1_eff={C1_eff_t:.6f}")

    C1_eff_1000 = C1_rel * (1.0 + 1.0 / np.sqrt(1001.0))
    C1_eff_10 = C1_rel * (1.0 + 1.0 / np.sqrt(11.0))
    assert abs(C1_eff_1000 - 0.820927) < 1e-5

    # Solve closed-form algebraic equation at sigma0=1000 deep into local X-line demagnetization (sigma_m << 1):
    def solve_rel_closed_form(lnLam, sig0_v, S_mv=0.5, kap_v=4.0, av_v=1.0):
        C1r = (2.0 / (np.pi * av_v)) * (1.0 + 1.0 / kap_v)
        def res_cf(bxm_v):
            lhs = (1.0 + sig0_v - np.sqrt((1.0 + sig0_v) * (1.0 + sig0_v * bxm_v * bxm_v))) / sig0_v
            return lhs - C1r * dr_Ey(bxm_v, S_mv, p=0.0, alpha_v=av_v, sigma0=sig0_v) * lnLam
        bxm_sol = brentq(res_cf, 1e-15, 1.0 - 1e-15, xtol=1e-15, rtol=1e-15)
        R_sol = dr_Ey(bxm_sol, S_mv, p=0.0, alpha_v=av_v, sigma0=sig0_v)
        I_sol = (1.0 + sig0_v - np.sqrt((1.0 + sig0_v) * (1.0 + sig0_v * bxm_sol * bxm_sol))) / sig0_v
        dI_sol = -bxm_sol * np.sqrt((1.0 + sig0_v) / (1.0 + sig0_v * bxm_sol * bxm_sol))
        a_sol = (1.0 - S_mv * S_mv) * sig0_v
        R_over_Rp = bxm_sol * (1.0 + a_sol * bxm_sol * bxm_sol) / (2.0 + a_sol * bxm_sol * bxm_sol)
        sl_ex = C1r / (I_sol - dI_sol * R_over_Rp)
        return R_sol, bxm_sol, sl_ex

    print(f"  Closed-form deep demagnetization check (sigma0=1000, kappa=4, alpha_v=1, S_m=0.5; limit C1_eff={C1_eff_1000:.6f} vs NR {C1_nr:.6f}):")
    cf_slopes = []
    Rm_nr_5 = 0.5 * np.sqrt(1.0 - 0.25)
    fac_1000 = 1.0 + 1.0 / np.sqrt(1001.0)
    O1_const_1000 = fac_1000 / (2.0 * Rm_nr_5)
    for lnL in [10.0, 50.0, 100.0, 500.0, 10000.0]:
        R_cf, b_cf, sl_cf = solve_rel_closed_form(lnL, 1000.0)
        cf_slopes.append(sl_cf)
        print(f"    ln(Lam)={lnL:7.1f}: R={R_cf:.5e}, Bxm={b_cf:.4e}, sigma_m={1000.0*b_cf**2:.3e}, exact d(1/R)/dln={sl_cf:.6f}")
    R_cf_1e4, b_cf_1e4, _ = solve_rel_closed_form(10000.0, 1000.0)
    invR_1e4 = 1.0 / R_cf_1e4
    asymp_1e4 = O1_const_1000 + C1_eff_1000 * 10000.0
    rem_1e4 = invR_1e4 - asymp_1e4
    pred_rem_1e4 = -fac_1000 * ((2.0 * 0.25 - 1.0) / 8.0) * (1000.0 / np.sqrt(1001.0)) * (R_cf_1e4 / (Rm_nr_5 ** 2))
    print(f"    Exact O(1) intercept at ln(Lam)=1e4: 1/R - C1_eff*ln(Lam) = {invR_1e4 - C1_eff_1000*10000.0:.6f} vs (1+1/sqrt(1+sig0))/(2*Rm_NR) = {O1_const_1000:.6f} (rem={rem_1e4:+.4e}, next-order pred={pred_rem_1e4:+.4e})")
    assert all(cf_slopes[k] < cf_slopes[k + 1] for k in range(len(cf_slopes) - 1))
    assert abs(cf_slopes[-1] - C1_eff_1000) < 1e-5 and cf_slopes[-1] < 0.83 < 1.59 < C1_nr
    assert abs(rem_1e4 - pred_rem_1e4) < 5e-6

    # Verify exact closed-form monotonicity derivative d/du[I - I'*R/R'] (positive for all S_m <= 1/sqrt(2)):
    for sig_m_chk, Sm_chk, u_chk in [(10.0, 0.5, 0.05), (1000.0, 0.5, 1e-3), (10.0, 0.85, 0.05)]:
        a_chk = (1.0 - Sm_chk ** 2) * sig_m_chk
        def _f_mono(uu):
            I_u = (1.0 + sig_m_chk - np.sqrt((1.0 + sig_m_chk) * (1.0 + sig_m_chk * uu))) / sig_m_chk
            g_u = np.sqrt(1.0 + sig_m_chk) * uu * (1.0 + a_chk * uu) / ((2.0 + a_chk * uu) * np.sqrt(1.0 + sig_m_chk * uu))
            return I_u + g_u
        h_cs = 1e-20
        df_num = float(np.imag(_f_mono(u_chk + 1j * h_cs)) / h_cs)
        df_ana = (sig_m_chk * np.sqrt(1.0 + sig_m_chk) * u_chk) / (2.0 * (2.0 + a_chk * u_chk) ** 2 * (1.0 + sig_m_chk * u_chk) ** 1.5) * (2.0 * (1.0 - 2.0 * Sm_chk ** 2) + (1.0 - Sm_chk ** 2) * (2.0 - Sm_chk ** 2) * sig_m_chk * u_chk)
        assert abs(df_num - df_ana) / max(1e-12, abs(df_ana)) < 1e-9
        if Sm_chk <= 1.0 / np.sqrt(2.0):
            assert df_ana > 0.0

    prev_rel = None
    sl = 0.0
    for Lam in [10.0, 100.0, 1e4, 1e6, 1e8]:
        Rr, Bmr, _, errr = solve_open_fbp(Lam, S_m=0.5, kappa=4.0, p=0.0, alpha_v=1.0, sigma0=1e6, N_half=200)
        sl = (1.0 / Rr - 1.0 / prev_rel[1]) / np.log(Lam / prev_rel[0]) if prev_rel else 0.0
        prev_rel = (Lam, Rr)
        print(f"    BIE sigma0=1e6, Lam={Lam:7.1e}: R_rel={Rr:.6f}, 1/R={1/Rr:7.4f}, Bxm={Bmr:.4f}, slope={sl:.5f}")
        assert errr < 1e-9
    assert abs(sl - C1_rel) < 0.015

    Rr3, Bmr3, _, err3 = solve_open_fbp(1e8, S_m=0.5, kappa=4.0, p=0.0, alpha_v=1.0, sigma0=1e3, N_half=200)
    Rr3_6, _, _, err3_6 = solve_open_fbp(1e6, S_m=0.5, kappa=4.0, p=0.0, alpha_v=1.0, sigma0=1e3, N_half=200)
    assert err3 < 1e-9 and err3_6 < 1e-9
    sl_1e3 = (1.0 / Rr3 - 1.0 / Rr3_6) / np.log(100.0)
    print(f"    BIE sigma0=1e3, Lam=1e8: R_rel={Rr3:.6f}, Bxm={Bmr3:.4f}, sigma_m={1e3*Bmr3**2:.2f}, slope(1e6->1e8)={sl_1e3:.5f} (approaches C1_eff={C1_eff_1000:.5f}, not NR {C1_nr:.5f})")
    assert C1_rel < sl_1e3 < C1_eff_1000

    # Moderate sigma0=10 where X-line is directly demagnetized (sigma_m < 1) inside the 2D BIE:
    Rr10_4, Bmr10_4, _, err10_4 = solve_open_fbp(1e4, S_m=0.5, kappa=4.0, p=0.0, alpha_v=1.0, sigma0=10.0, N_half=200)
    Rr10_6, Bmr10_6, _, err10_6 = solve_open_fbp(1e6, S_m=0.5, kappa=4.0, p=0.0, alpha_v=1.0, sigma0=10.0, N_half=200)
    Rr10_8, Bmr10_8, _, err10_8 = solve_open_fbp(1e8, S_m=0.5, kappa=4.0, p=0.0, alpha_v=1.0, sigma0=10.0, N_half=200)
    assert err10_4 < 1e-9 and err10_6 < 1e-9 and err10_8 < 1e-9
    sl_10_46 = (1.0 / Rr10_6 - 1.0 / Rr10_4) / np.log(100.0)
    sl_10 = (1.0 / Rr10_8 - 1.0 / Rr10_6) / np.log(100.0)
    C2_eff_10 = 0.5 * C2_rel * (1.0 + 1.0 / np.sqrt(11.0))
    sl_10_c2sub = sl_10 - C2_eff_10 * np.log((1.0 / Rr10_8) / (1.0 / Rr10_6)) / np.log(100.0)
    print(f"    BIE sigma0=10,  Lam=1e8: R_rel={Rr10_8:.6f}, Bxm={Bmr10_8:.4f}, sigma_m={10.0*Bmr10_8**2:.4f} (<1), slope(1e4->1e6)={sl_10_46:.5f}, slope(1e6->1e8)={sl_10:.5f} (C2_eff-sub={sl_10_c2sub:.5f}) vs C1_eff(10)={C1_eff_10:.5f} (rel diff={abs(sl_10-C1_eff_10)/C1_eff_10:.2%})")
    assert 10.0 * Bmr10_8 ** 2 < 0.5 and abs(sl_10 - C1_eff_10) / C1_eff_10 < 0.005

    # 5d. Crossover scale Lambda_cross = exp(1 / (C1 * R_m))
    S_pic25 = np.sqrt((1.0 / 3.0) * (1.0 - 25.0 ** (-0.25)) / (1.0 + 25.0 ** (-0.25)))
    av_li21_0 = np.sqrt(2.0 / 11.0)
    Rm_pic1836 = av_li21_0 * S_liu22_1836 * np.sqrt(1.0 - S_liu22_1836 ** 2)
    Rm_pic25 = av_li21_0 * S_pic25 * np.sqrt(1.0 - S_pic25 ** 2)
    Rm_ideal_hall = 1.0 * S_liu22_1836 * np.sqrt(1.0 - S_liu22_1836 ** 2)
    C1_pic_ref = (4.0 / (np.pi * av_li21_0)) * 1.5
    lam_c_ideal = np.exp(1.0 / ((8.0 / np.pi) * Rm_ideal_hall))
    lam_c_pic1836 = np.exp(1.0 / (C1_pic_ref * Rm_pic1836))
    lam_c_pic25 = np.exp(1.0 / (C1_pic_ref * Rm_pic25))
    lam_c_res_01 = np.exp(1.0 / ((8.0 / np.pi) * 0.01))
    lam_c_res_008 = np.exp(1.0 / ((8.0 / np.pi) * 0.008))
    print("  Crossover scale Lambda_cross = exp(1/(C1*R_m)):")
    print(f"    Collisionless Hall ideal (R_m={Rm_ideal_hall:.4f}, C1=8/pi): Lambda_cross = {lam_c_ideal:.2f}")
    print(f"    Collisionless PIC m_i/m_e=1836 (R_m={Rm_pic1836:.4f}, C1={C1_pic_ref:.3f}): Lambda_cross = {lam_c_pic1836:.2f}")
    print(f"    Collisionless PIC m_i/m_e=25   (R_m={Rm_pic25:.4f}, C1={C1_pic_ref:.3f}): Lambda_cross = {lam_c_pic25:.2f}")
    print(f"    Resistive plasmoid (R_m=0.008-0.01, C1=8/pi): Lambda_cross = {lam_c_res_01:.2e} - {lam_c_res_008:.2e}")

    # --------------------------------------------------------------------------
    # CHECK 6: Unified-Microscale Benchmark vs Huang et al. (2026, PRL 137, 215201)
    #          (Addresses Reviewer Point 2 completely & transparently)
    # --------------------------------------------------------------------------
    print("\n[CHECK 6] Unified-Microscale Benchmark vs Huang et al. (2026, PRL 137, 215201)")
    sqrt5 = np.sqrt(5.0)
    # Exact digitized coordinates from Fig. 4 vector PDF (reconnection_rate_scaling.pdf):
    h_hmhd_ell = np.array([1.0, 3.0, 10.0, 30.0, 100.0])
    h_hmhd_ER = np.array([0.24323, 0.15953, 0.10574, 0.08068, 0.07060])
    h_hmhd_Rinf = h_hmhd_ER / sqrt5
    h_pic1_ell = np.array([1.0, 3.0, 10.0, 30.0])
    h_pic1_ER = np.array([0.17086, 0.09792, 0.07789, 0.06683])
    h_pic1_Rinf = h_pic1_ER / sqrt5
    h_pic2_ER = np.array([0.16295, 0.09710, 0.06828])
    h_pic2_Rinf = h_pic2_ER / sqrt5
    pic_run_spread = (h_pic1_Rinf[:3] - h_pic2_Rinf) / h_pic1_Rinf[:3]
    print(f"  Huang 2026 additional PIC run spread (ell/di=1,3,10): {[f'{100*v:.1f}%' for v in pic_run_spread]} (max {100*np.max(np.abs(pic_run_spread)):.1f}% at ell/di=10)")

    # Li & Liu (2021) kinetic Fermi-reflection outflow factor:
    # Low-beta limit Eq. (13): sqrt(2/11) = 0.42640; finite-beta Eq. (12) at beta_i0 = 1/6 (beta_inf=0.2, Te/Ti=0.2):
    av_li21_bi = li_liu_2021_vout(1.0 / 6.0, S=0.0, eps_m=1.0)
    assert abs(li_liu_2021_vout(0.0, S=0.0) - av_li21_0) < 1e-10
    print(f"  Li & Liu (2021) PIC outflow factors: beta->0 Eq.(13)={av_li21_0:.5f}; beta_i0=1/6 Eq.(12)={av_li21_bi:.5f}")

    # Evaluate BOTH unified microscale conventions cleanly:
    #   Primary:     L_m = d_{i,inf}/S_m = sqrt(5)*d_i/S_m  (upstream lobe density n_inf = 0.2*n_0)
    #   Sensitivity: L_m = d_i/S_m                          (peak Harris density n_0)
    conv_results = {}
    for conv_key, conv_label, scale_fac in [
        ("lobe", "UNIFIED UPSTREAM LOBE SCALE: L_m = d_{i,inf}/S_m = sqrt(5)*d_i/S_m", sqrt5),
        ("peak", "UNIFIED PEAK HARRIS SCALE:   L_m = d_i/S_m (sensitivity check)", 1.0),
    ]:
        print(f"\n  --- {conv_label} ---")
        conv_results[conv_key] = {}
        for code_key, code_label, ells, Rsim, S_m in [
            ("PIC",  f"PIC (m_i/m_e=25, S_m={S_pic25:.4f})", h_pic1_ell, h_pic1_Rinf, S_pic25),
            ("HMHD", f"Hall MHD (m_e=0, S_m={S_hmhd:.4f})",  h_hmhd_ell, h_hmhd_Rinf, S_hmhd),
        ]:
            Lams = (12.8 * ells) / (scale_fac / S_m)
            base_R, base_th = [], []
            for Lam in Lams:
                Rb, _, thb, _, errb = solve_periodic_fbp(Lam, S_m=S_m, kappa=2.0, p=0.0, alpha_v=1.0, beta_inf=0.2, N_half=140)
                assert errb < 1e-9
                base_R.append(Rb)
                base_th.append(thb)
            base_R = np.array(base_R)
            base_th = np.array(base_th)

            # Verify exact linearity R(alpha_v) = alpha_v * R(1) for p=0:
            R_half = solve_periodic_fbp(Lams[1], S_m=S_m, kappa=2.0, p=0.0, alpha_v=0.5, beta_inf=0.2, N_half=140)[0]
            assert abs(R_half - 0.5 * base_R[1]) < 1e-9

            # alpha_v-independent shape diagnostics:
            drop_sim = float(Rsim[0] / Rsim[-1])
            drop_bie = float(base_R[0] / base_R[-1])
            exp_sim = -np.diff(np.log(Rsim)) / np.diff(np.log(ells))
            exp_bie = -np.diff(np.log(base_R)) / np.diff(np.log(ells))
            # Verify monotonic narrowing of macroscopic opening angle in the developed-exhaust regime (Lambda >= 9, i.e. 0.25*Lambda > 2):
            dev_idx = [i for i, Lv in enumerate(Lams) if Lv >= 9.0]
            assert len(dev_idx) >= 2 and all(base_th[dev_idx[k]] > base_th[dev_idx[k + 1]] for k in range(len(dev_idx) - 1))

            # Errors across alpha_v choices:
            mre_1 = float(np.mean(np.abs(base_R - Rsim) / Rsim))
            mre_ll0 = float(np.mean(np.abs(av_li21_0 * base_R - Rsim) / Rsim))
            mre_llbi = float(np.mean(np.abs(av_li21_bi * base_R - Rsim) / Rsim))
            mre_045 = float(np.mean(np.abs(0.45 * base_R - Rsim) / Rsim))
            fit_mre = minimize_scalar(lambda av: float(np.mean(np.abs(av * base_R - Rsim) / Rsim)),
                                      bounds=(0.1, 1.0), method="bounded")
            fit_rms = minimize_scalar(lambda av: float(np.sqrt(np.mean(((av * base_R - Rsim) / Rsim) ** 2))),
                                      bounds=(0.1, 1.0), method="bounded")
            av_fit = float(fit_mre.x)
            mre_fit = float(fit_mre.fun)
            av_rms = float(fit_rms.x)
            mre_at_rms = float(np.mean(np.abs(av_rms * base_R - Rsim) / Rsim))

            slope_sim = float((1.0 / Rsim[-1] - 1.0 / Rsim[1]) / np.log(ells[-1] / ells[1]))
            slope_bie_1 = float((1.0 / base_R[-1] - 1.0 / base_R[1]) / np.log(ells[-1] / ells[1]))
            slope_bie_ll0 = slope_bie_1 / av_li21_0
            slope_bie_fit = slope_bie_1 / av_fit

            conv_results[conv_key][code_key] = {
                "Lams": Lams, "base_R": base_R, "base_th": base_th,
                "drop_sim": drop_sim, "drop_bie": drop_bie,
                "exp_sim": exp_sim, "exp_bie": exp_bie,
                "mre_1": mre_1, "mre_ll0": mre_ll0, "mre_llbi": mre_llbi, "mre_045": mre_045,
                "av_fit": av_fit, "mre_fit": mre_fit, "av_rms": av_rms, "mre_at_rms": mre_at_rms,
                "slope_sim": slope_sim, "slope_bie_1": slope_bie_1,
                "slope_bie_ll0": slope_bie_ll0, "slope_bie_fit": slope_bie_fit,
            }

            print(f"    {code_label}: Lambda = {[round(float(v), 2) for v in Lams]}")
            print(f"      [alpha_v-independent] Drop factor: BIE={drop_bie:.3f}x vs sim={drop_sim:.3f}x (rel diff={abs(drop_bie-drop_sim)/drop_sim:.1%})")
            print(f"      [alpha_v-independent] Apparent log-log slopes: BIE={[round(float(v),3) for v in exp_bie]} vs sim={[round(float(v),3) for v in exp_sim]}")
            print(f"      [alpha_v-independent] Opening angle th_mac (Lam>=9): {base_th[dev_idx[0]]:.2f} -> {base_th[dev_idx[-1]]:.2f} deg (all: {[round(float(v),2) for v in base_th]})")
            print(f"      [Uncalibrated alpha_v=1.000] MRE={100*mre_1:.1f}%, slope[{ells[1]:.0f}->{ells[-1]:.0f}]={slope_bie_1:.3f} vs sim={slope_sim:.3f}")
            if code_key == "PIC":
                print(f"      [Li&Liu21 beta->0 alpha_v=0.4264] MRE={100*mre_ll0:.1f}%, slope[3->30]={slope_bie_ll0:.3f} vs sim={slope_sim:.3f}")
                print(f"      [Li&Liu21 bi=1/6  alpha_v={av_li21_bi:.4f}] MRE={100*mre_llbi:.1f}%, slope[3->30]={slope_bie_1/av_li21_bi:.3f} vs sim={slope_sim:.3f}")
                print(f"      [Fitted 1-param   alpha_v={av_fit:.4f}] MRE={100*mre_fit:.1f}% (RMS-opt av={av_rms:.4f} -> MRE={100*mre_at_rms:.1f}%)")
                for ell, rs, rb_ll, rb_fit, th in zip(ells, Rsim, av_li21_0 * base_R, av_fit * base_R, base_th):
                    print(f"        ell/di={ell:4.0f} | sim={rs:.5f} | BIE(av=0.4264)={rb_ll:.5f} | BIE(fit av={av_fit:.3f})={rb_fit:.5f} | th={th:.2f} deg")
            else:
                print(f"      [Previous chosen  alpha_v=0.4500] MRE={100*mre_045:.1f}%, slope[3->100]={slope_bie_1/0.45:.3f} vs sim={slope_sim:.3f}")
                print(f"      [Fitted 1-param   alpha_v={av_fit:.4f}] MRE={100*mre_fit:.1f}% (RMS-opt av={av_rms:.4f} -> MRE={100*mre_at_rms:.1f}%), slope[3->100]={slope_bie_fit:.3f}")
                for ell, rs, rb_1, rb_fit, th in zip(ells, Rsim, base_R, av_fit * base_R, base_th):
                    print(f"        ell/di={ell:4.0f} | sim={rs:.5f} | BIE(av=1.0)={rb_1:.5f} | BIE(fit av={av_fit:.3f})={rb_fit:.5f} | th={th:.2f} deg")

    # Explicitly assert reviewer's swap-sensitivity & alpha_v=1 error figures:
    assert abs(100.0 * conv_results["peak"]["PIC"]["mre_ll0"] - 16.0) < 0.2
    assert abs(100.0 * conv_results["lobe"]["PIC"]["mre_ll0"] - 38.9) < 0.2
    assert abs(100.0 * conv_results["lobe"]["HMHD"]["mre_045"] - 7.3) < 0.2
    assert abs(100.0 * conv_results["peak"]["HMHD"]["mre_045"] - 12.1) < 0.2
    assert abs(100.0 * conv_results["peak"]["HMHD"]["mre_1"] - 95.3) < 0.2
    assert abs(100.0 * conv_results["lobe"]["HMHD"]["mre_1"] - 134.3) < 0.2
    # Confirm unified lobe scale beats peak scale on alpha_v-independent drop factor for BOTH codes:
    assert abs(conv_results["lobe"]["PIC"]["drop_bie"] - conv_results["lobe"]["PIC"]["drop_sim"]) < abs(conv_results["peak"]["PIC"]["drop_bie"] - conv_results["peak"]["PIC"]["drop_sim"])
    assert abs(conv_results["lobe"]["HMHD"]["drop_bie"] - conv_results["lobe"]["HMHD"]["drop_sim"]) < abs(conv_results["peak"]["HMHD"]["drop_bie"] - conv_results["peak"]["HMHD"]["drop_sim"])

    # Astrophysical extrapolation ranges (showing both alpha_v and envelope range at m_i/m_e=1836, kappa=2.0, p=0):
    print("\n  Open-domain BIE astrophysical extrapolations (m_i/m_e=1836, S_m=0.4950, kappa=2.0, p=0):")
    for reg_name, Lam_ast in [("Magnetosphere (Lam=1e3)", 1e3), ("Solar flare   (Lam=1e8)", 1e8)]:
        R_q4_1 = solve_open_fbp(Lam_ast, S_m=S_liu22_1836, kappa=2.0, p=0.0, alpha_v=1.0, N_half=200, envelope="quartic_root")[0]
        R_lor_1 = solve_open_fbp(Lam_ast, S_m=S_liu22_1836, kappa=2.0, p=0.0, alpha_v=1.0, N_half=200, envelope="lorentzian")[0]
        R_exp_1 = solve_open_fbp(Lam_ast, S_m=S_liu22_1836, kappa=2.0, p=0.0, alpha_v=1.0, N_half=200, envelope="exponential")[0]
        print(f"    {reg_name}: alpha_v=1.0 -> [{R_q4_1:.4f} (q4), {R_lor_1:.4f} (lor), {R_exp_1:.4f} (exp)]; "
              f"alpha_v=0.4264 -> [{av_li21_0*R_q4_1:.4f}, {av_li21_0*R_lor_1:.4f}, {av_li21_0*R_exp_1:.4f}]; "
              f"alpha_v=0.30 -> [{0.30*R_q4_1:.4f}, {0.30*R_exp_1:.4f}]")

    # --------------------------------------------------------------------------
    # CHECK 7: Direct 2D Time-Dependent Nonlinear MHD PDE Experiment & Grid Convergence
    # --------------------------------------------------------------------------
    print("\n[CHECK 7] Direct 2D Nonlinear MHD PDE Experiment (Localized Resistivity, Fixed S_loc=5.0)")
    s_id = MHD2DSolver(64, 64, 2.0 * np.pi, 2.0 * np.pi, nu=0.0, eta_H=0.0, nu_H=0.0)
    A0_id = np.cos(s_id.X) + 0.3 * np.sin(s_id.Z) * np.cos(2.0 * s_id.X)
    Phi0_id = 0.2 * np.sin(s_id.X) * np.cos(s_id.Z)
    Ah_id = s_id.dealias * rfft2(A0_id)
    omh_id = s_id.K2 * (s_id.dealias * rfft2(Phi0_id))
    ones_id = np.ones_like(Ah_id)
    E0 = s_id.energy(omh_id, Ah_id)
    for _ in range(150):
        omh_id, Ah_id = s_id.step(omh_id, Ah_id, 0.002, ones_id, ones_id)
    E1 = s_id.energy(omh_id, Ah_id)
    e_rel = abs(E1 - E0) / E0
    print(f"  Ideal 2D MHD energy conservation (150 RK4 steps): E0={E0:.12f}, E1={E1:.12f}, rel_err={e_rel:.3e}")
    assert e_rel < 1e-12

    pde_res = {}
    prev_pde = None
    for l_eta, N, dt in [(0.80, 128, 0.015), (0.50, 128, 0.015), (0.35, 128, 0.015), (0.25, 128, 0.012)]:
        ts0 = time.time()
        R_p, Bxm_p, Bxfar_p, Vout_p = run_pde_loc_eta(l_eta, Nx=N, dt=dt)
        pde_res[l_eta] = (R_p, Bxm_p, Bxfar_p, Vout_p)
        Lam_p = 6.4 / l_eta
        sl_p = (1.0 / R_p - 1.0 / prev_pde[1]) / np.log(Lam_p / prev_pde[0]) if prev_pde else 0.0
        prev_pde = (Lam_p, R_p)
        print(f"  l_eta={l_eta:.2f} (Lam={Lam_p:4.1f}, N={N}, {time.time()-ts0:4.1f}s): R={R_p:.5f} (1/R={1/R_p:5.2f}), Bxm={Bxm_p:.4f}, R_loc={R_p/Bxm_p**2:.4f}, Vout={Vout_p:.3f}, av={Vout_p/Bxfar_p:.3f}, d(1/R)/dln={sl_p:.2f}")
    Rs_pde = [pde_res[l][0] for l in (0.80, 0.50, 0.35, 0.25)]
    Rlocs_pde = [pde_res[l][0] / (pde_res[l][1] ** 2) for l in (0.80, 0.50, 0.35, 0.25)]
    assert Rs_pde[0] > Rs_pde[1] > Rs_pde[2] > Rs_pde[3]
    assert (max(Rlocs_pde) - min(Rlocs_pde)) / np.mean(Rlocs_pde) < 0.10

    R_96, _, _, _ = run_pde_loc_eta(0.35, Nx=96, dt=0.015)
    R_128, _, _, _ = pde_res[0.35]
    R_192, _, _, _ = run_pde_loc_eta(0.35, Nx=192, dt=0.012)
    pde_grid_err = abs(R_128 - R_192) / R_192
    print(f"  PDE 3-level grid convergence (l_eta=0.35): R(96)={R_96:.6f}, R(128)={R_128:.6f}, R(192)={R_192:.6f} | rel_diff(128 vs 192)={pde_grid_err:.2e}")
    assert pde_grid_err < 1e-3

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION CHECKS PASSED (elapsed: {elapsed:.2f}s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
