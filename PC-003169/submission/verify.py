#!/usr/bin/env python3
"""
verify.py — Complete, self-contained numerical verification suite for Physics Commons PC-003169:
"Fast reconnection onset in dynamically thinning 3D current sheets with oblique tearing
 and diamagnetic drifts."

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no local imports).
Runtime: ~65-90 seconds on a single CPU core. Exit code 0 confirms all analytical identities,
asymptotic scaling laws, literature reductions, PDE cross-checks, and published benchmarks
pass within tolerance.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.integrate import solve_ivp
from scipy.interpolate import RegularGridInterpolator
from scipy.linalg import eig
from scipy.special import gamma as gamma_fn, ive

C_FKR = (gamma_fn(0.25) / (2.0 * np.pi * gamma_fn(0.75))) ** 0.8  # 0.54744...


# ==============================================================================
# PART I: EXACT EQUILIBRIUM FAMILY & OUTER IDEAL-MHD Delta'(ka, theta) ENGINE
# ==============================================================================
def equilibrium_profiles(y, k, theta, bg, alpha_ff=0.0, n_b=0.3, tau_T=1.0,
                         beta_e_ref=None, delta_T=0.0, A_p=0.0):
    """
    Force-balanced 1D current-sheet equilibrium family (normalized to a = 1, B_p = 1):
      B_x(y) = tanh(y)
      B_z(y)^2 = bg^2 + alpha_ff * sech^2(y) - ramp_fac * A_p * tanh(y)
      n(y) = (1 - alpha_ff) * sech^2(y) + n_b * (1 + A_p * tanh(y))   [alpha_ff < 1]
           = 1 + A_p * tanh(y)                                        [alpha_ff = 1]
      T_e(y) = 1 + delta_T * sech^2(y)
    Covers Harris (alpha_ff=0), Force-Free + Joule heating (alpha_ff=1, delta_T>=0),
    mixed low-beta sheets (0 < alpha_ff < 1), and asymmetric ramps (A_p != 0).
    """
    y = np.asarray(y, dtype=float)
    th = np.tanh(y)
    sech2 = 1.0 / np.cosh(y) ** 2

    Bx = th
    Bxp = sech2
    Bxpp = -2.0 * th * sech2

    if beta_e_ref is None:
        beta_e0 = 1.0 / (1.0 + tau_T) if alpha_ff < 0.999 else 0.08
    else:
        beta_e0 = float(beta_e_ref)

    ramp_fac = (n_b if alpha_ff < 0.999 else 1.0) * beta_e0 * (1.0 + tau_T)
    Bz2 = np.maximum(bg**2 + alpha_ff * (1.0 - Bx**2) - ramp_fac * A_p * th, 1e-12)
    Bz = np.sqrt(Bz2)
    dBz2 = -2.0 * alpha_ff * Bx * Bxp - ramp_fac * A_p * sech2
    d2Bz2 = -2.0 * alpha_ff * (Bxp**2 + Bx * Bxpp) + 2.0 * ramp_fac * A_p * th * sech2
    Bzp = 0.5 * dBz2 / Bz
    Bzpp = (0.5 * d2Bz2 - Bzp**2) / Bz

    kx = k * np.cos(theta)
    kz = k * np.sin(theta)
    F = kx * Bx + kz * Bz
    Fp = kx * Bxp + kz * Bzp
    Fpp = kx * Bxpp + kz * Bzpp
    Bmag = np.sqrt(Bx**2 + Bz**2)

    if alpha_ff < 0.999:
        n_prof = (1.0 - alpha_ff) * sech2 + n_b * (1.0 + A_p * th)
        dn = -2.0 * (1.0 - alpha_ff) * th * sech2 + n_b * A_p * sech2
    else:
        n_prof = 1.0 + A_p * th
        dn = A_p * sech2
    dn_n = dn / np.maximum(n_prof, 1e-12)

    Te_prof = 1.0 + delta_T * sech2
    dTe_Te = -2.0 * delta_T * th * sech2 / Te_prof

    return {
        'F': F, 'Fp': Fp, 'Fpp': Fpp,
        'Bx': Bx, 'Bz': Bz, 'Bmag': Bmag,
        'n_prof': n_prof, 'dn_n': dn_n,
        'Te_prof': Te_prof, 'dTe_Te': dTe_Te,
        'beta_e0': beta_e0, 'ramp_fac': ramp_fac,
    }


def find_resonant_surface_vec(theta, bg, alpha_ff=0.0, n_b=0.3, beta_e_ref=None, tau_T=1.0, A_p=0.0):
    """Vectorized exact resonant surface y_s(theta) where cos(theta)*Bx(y_s) + sin(theta)*Bz(y_s) = 0."""
    theta = np.asarray(theta, dtype=float)
    tth = np.tan(theta)
    mu = bg * tth
    if A_p == 0.0:
        valid = np.abs(mu) < 0.9999
        tth_s = np.where(valid, tth, 0.0)
        mu_a = np.sign(tth_s) * np.sqrt((bg**2 + alpha_ff) * tth_s**2 / (1.0 + alpha_ff * tth_s**2))
        valid = valid & (np.abs(mu_a) < 0.9999)
        ys = np.where(valid, -np.arctanh(np.where(valid, mu_a, 0.0)), np.nan)
        return ys, mu, valid

    beta_e0 = (1.0 / (1.0 + tau_T) if alpha_ff < 0.999 else 0.08) if beta_e_ref is None else float(beta_e_ref)
    ramp_fac = (n_b if alpha_ff < 0.999 else 1.0) * beta_e0 * (1.0 + tau_T)
    Bz_p = np.sqrt(max(bg**2 - ramp_fac * A_p, 1e-12))
    Bz_m = np.sqrt(max(bg**2 + ramp_fac * A_p, 1e-12))
    cth, sth = np.cos(theta), np.sin(theta)
    f_p = cth + sth * Bz_p
    f_m = -cth + sth * Bz_m
    valid = (f_p * f_m) < 0.0
    lo = np.full_like(theta, -0.99999)
    hi = np.full_like(theta, +0.99999)
    fm_cur = f_m.copy()
    for _ in range(45):
        mid = 0.5 * (lo + hi)
        Bz_mid = np.sqrt(np.maximum(bg**2 + alpha_ff * (1.0 - mid**2) - ramp_fac * A_p * mid, 1e-12))
        f_mid = cth * mid + sth * Bz_mid
        left = (f_mid * fm_cur) <= 0.0
        hi = np.where(left, mid, hi)
        lo = np.where(left, lo, mid)
        fm_cur = np.where(left, fm_cur, f_mid)
    u_s = 0.5 * (lo + hi)
    valid = valid & (np.abs(u_s) < 0.9999)
    ys = np.where(valid, np.arctanh(np.clip(u_s, -0.9999, 0.9999)), np.nan)
    return ys, mu, valid


def local_resonant_params_vec(k, theta, bg, rho_s, alpha_ff=0.0, n_b=0.3, tau_T=1.0,
                              beta_e_ref=None, delta_T=0.0, A_p=0.0):
    """Exact local dimensionless tearing-layer parameters at y_s(theta) (a = 1, B_p = 1, V_Ap0 = 1)."""
    k = np.asarray(k, dtype=float)
    theta = np.asarray(theta, dtype=float)
    ys, mu, valid = find_resonant_surface_vec(theta, bg, alpha_ff=alpha_ff, n_b=n_b,
                                              beta_e_ref=beta_e_ref, tau_T=tau_T, A_p=A_p)
    ys_s = np.where(valid, ys, 0.0)
    eq = equilibrium_profiles(ys_s, k, theta, bg, alpha_ff=alpha_ff, n_b=n_b, tau_T=tau_T,
                              beta_e_ref=beta_e_ref, delta_T=delta_T, A_p=A_p)
    n_ref = (1.0 - alpha_ff) + n_b if alpha_ff < 0.999 else 1.0
    rho_ratio = eq['n_prof'] / n_ref
    Fp = eq['Fp']
    omega_Ap = Fp / np.sqrt(np.maximum(rho_ratio, 1e-12))

    B_ref = np.sqrt(1.0 + bg**2)
    rho_s_loc = rho_s * np.sqrt(eq['Te_prof']) * (B_ref / eq['Bmag'])
    c_se_s = np.sqrt(0.5 * eq['beta_e0'] * eq['Te_prof'])
    w_sne = k * c_se_s * rho_s_loc * eq['dn_n']
    w_sTe = k * c_se_s * rho_s_loc * eq['dTe_Te']
    w_si = -tau_T * w_sne

    beta_e_loc = eq['beta_e0'] * rho_ratio * eq['Te_prof'] / (eq['Bmag'] ** 2)
    L_s = k * eq['Bmag'] / np.maximum(np.abs(Fp), 1e-12)
    hat_beta_T = 0.5 * beta_e_loc * (L_s * eq['dTe_Te']) ** 2

    return {
        'ys': ys, 'mu': mu, 'valid': valid,
        'Fp': Fp, 'omega_Ap': omega_Ap, 'rho_ratio': rho_ratio,
        'B_s': eq['Bmag'], 'Te_s': eq['Te_prof'],
        'rho_s_loc': rho_s_loc, 'c_se_s': c_se_s,
        'w_sne': w_sne, 'w_sTe': w_sTe, 'w_si': w_si,
        'beta_e_loc': beta_e_loc, 'L_s': L_s, 'hat_beta_T': hat_beta_T,
    }


def compute_delta_prime_exact(k, theta, bg, alpha_ff=0.0, n_b=0.3, beta_e_ref=None,
                              tau_T=1.0, A_p=0.0, ymax=18.0, eps=1e-6):
    """High-precision DOP853 outer ideal-MHD Delta'(ka, theta) from psi'' - (k^2 + F''/F) psi = 0."""
    ys_a, _, val_a = find_resonant_surface_vec(np.array([theta]), bg, alpha_ff=alpha_ff, n_b=n_b,
                                               beta_e_ref=beta_e_ref, tau_T=tau_T, A_p=A_p)
    if not val_a[0]:
        return np.nan
    ys = float(ys_a[0])

    def rhs(y, r):
        eq = equilibrium_profiles(y, k, theta, bg, alpha_ff=alpha_ff, n_b=n_b,
                                  tau_T=tau_T, beta_e_ref=beta_e_ref, A_p=A_p)
        return (k**2 + eq['Fpp'] / eq['F']) - r**2

    y_right = max(ymax, ys + 12.0 / max(k, 0.05))
    y_left = min(-ymax, ys - 12.0 / max(k, 0.05))
    sr = solve_ivp(rhs, [y_right, ys + eps], [-k], method='DOP853', rtol=1e-8, atol=1e-10)
    sl = solve_ivp(rhs, [y_left, ys - eps], [+k], method='DOP853', rtol=1e-8, atol=1e-10)
    if not (sr.success and sl.success):
        return np.nan
    return float(sr.y[0, -1] - sl.y[0, -1])


def compute_delta_prime_vec(k, theta, bg, alpha_ff=0.0, n_b=0.3, beta_e_ref=None,
                            tau_T=1.0, A_p=0.0, n_steps=260):
    """Vectorized 3-zone 2nd-order Magnus outer ideal-MHD Delta'(ka, theta) solver."""
    k, theta = np.broadcast_arrays(np.asarray(k, dtype=float), np.asarray(theta, dtype=float))
    ys, _, valid = find_resonant_surface_vec(theta, bg, alpha_ff=alpha_ff, n_b=n_b,
                                             beta_e_ref=beta_e_ref, tau_T=tau_T, A_p=A_p)
    ys_s = np.where(valid, ys, 0.0)
    k_s = np.maximum(k, 1e-4)

    eps, y_mid_hi, y_mid_lo = 1e-6, 6.0, 0.25
    span = np.maximum(14.0, 10.0 / np.maximum(k_s, 0.05))
    n_tail = max(24, n_steps // 6)
    n_core = max(90, n_steps // 2)
    n_near = max(60, n_steps - n_tail - n_core)

    s_tail = np.linspace(1.0, 0.0, n_tail + 1)
    xi_core = np.linspace(y_mid_hi, y_mid_lo, n_core + 1)
    xi_near = np.geomspace(y_mid_lo, eps, n_near + 1)

    def integrate_side(sign):
        psi = np.ones_like(k_s)
        psip = -sign * k_s

        def do_step(xi0, xi1, geom_mid=False):
            nonlocal psi, psip
            ym = ys_s + sign * (np.sqrt(xi0 * xi1) if geom_mid else 0.5 * (xi0 + xi1))
            dy = sign * (xi1 - xi0)
            eq = equilibrium_profiles(ym, k_s, theta, bg, alpha_ff=alpha_ff, n_b=n_b,
                                      tau_T=tau_T, beta_e_ref=beta_e_ref, A_p=A_p)
            Q = k_s**2 + eq['Fpp'] / eq['F']
            Q_pos = Q >= 0.0
            sq = np.sqrt(np.abs(Q))
            arg = dy * sq
            c = np.where(Q_pos, np.cosh(np.clip(arg, -30.0, 30.0)), np.cos(arg))
            sq_safe = np.where(sq > 1e-12, sq, 1.0)
            s_over_sq = np.where(
                np.abs(arg) < 1e-4, dy * (1.0 + Q * dy**2 / 6.0),
                np.where(Q_pos, np.sinh(np.clip(arg, -30.0, 30.0)) / sq_safe, np.sin(arg) / sq_safe)
            )
            psi_n = c * psi + s_over_sq * psip
            psip_n = (Q * s_over_sq) * psi + c * psip
            nrm = np.maximum(np.abs(psi_n), np.abs(psip_n))
            psi = psi_n / nrm
            psip = psip_n / nrm

        log_ratio = np.log(span / y_mid_hi)
        for i in range(n_tail):
            do_step(y_mid_hi * np.exp(s_tail[i] * log_ratio), y_mid_hi * np.exp(s_tail[i + 1] * log_ratio), True)
        for i in range(n_core):
            do_step(xi_core[i], xi_core[i + 1], False)
        for i in range(n_near):
            do_step(xi_near[i], xi_near[i + 1], True)
        return psip / psi

    return np.where(valid, integrate_side(+1.0) - integrate_side(-1.0), np.nan)


class DeltaPrimeTable:
    """Cached 2D exact numerical outer Delta'(ka, theta) interpolator."""
    def __init__(self, bg, alpha_ff=0.0, n_b=0.3, beta_e_ref=None, tau_T=1.0, A_p=0.0, n_k=24, n_th=21):
        self.symmetric = (A_p == 0.0)
        beta_e0 = (1.0 / (1.0 + tau_T) if alpha_ff < 0.999 else 0.08) if beta_e_ref is None else float(beta_e_ref)
        ramp_fac = (n_b if alpha_ff < 0.999 else 1.0) * beta_e0 * (1.0 + tau_T)
        Bz_p = np.sqrt(max(bg**2 - ramp_fac * A_p, 1e-12))
        Bz_m = np.sqrt(max(bg**2 + ramp_fac * A_p, 1e-12))
        self.th_max = np.arctan(1.0 / Bz_m)
        self.th_min = -np.arctan(1.0 / Bz_p)

        self.k_grid = np.concatenate([np.geomspace(1e-3, 0.2, n_k // 2, endpoint=False),
                                      np.linspace(0.2, 2.5, n_k - n_k // 2)])
        if self.symmetric:
            self.u_grid = np.linspace(0.0, 0.96, n_th)
            th_vals = self.u_grid * self.th_max
        else:
            self.u_grid = np.linspace(-0.95, 0.95, 2 * n_th - 1)
            th_vals = np.where(self.u_grid >= 0, self.u_grid * self.th_max, -self.u_grid * self.th_min)

        KK, TT = np.meshgrid(self.k_grid, th_vals, indexing='ij')
        DP = compute_delta_prime_vec(KK, TT, bg, alpha_ff=alpha_ff, n_b=n_b,
                                     beta_e_ref=beta_e_ref, tau_T=tau_T, A_p=A_p, n_steps=260)
        G = KK * DP + 2.0 * KK**2
        self._interp = RegularGridInterpolator((np.log(self.k_grid), self.u_grid), G,
                                               method='linear', bounds_error=False, fill_value=None)

    def __call__(self, ka, theta):
        ka_b, th_b = np.broadcast_arrays(np.asarray(ka, dtype=float), np.asarray(theta, dtype=float))
        if self.symmetric:
            u = np.abs(th_b) / self.th_max
            valid = u < 0.995
            u_c = np.clip(u, 0.0, 0.96)
        else:
            u = np.where(th_b >= 0, th_b / self.th_max, -th_b / self.th_min)
            valid = (u > -0.99) & (u < 0.99)
            u_c = np.clip(u, -0.95, 0.95)
        logk = np.clip(np.log(np.maximum(ka_b, 1e-4)), np.log(self.k_grid[0]), np.log(self.k_grid[-1]))
        g_val = self._interp(np.stack([logk.ravel(), u_c.ravel()], axis=-1)).reshape(ka_b.shape)
        dp = (g_val - 2.0 * ka_b**2) / np.maximum(ka_b, 1e-12)
        return np.where(valid, dp, -1.0)


# ==============================================================================
# PART II: MASTER LAYER ODE & GLOBAL 1D 3-FIELD / 4-FIELD BRAGINSKII PDE ENGINE
# ==============================================================================
def master_layer_delta_prime_in_vec(omega, omega_Ap, D, rho_s, d_e, w_se, w_si, n_steps=40):
    """
    Fourier p-space 3-field Master Layer ODE solver:
      d/dp[(A0/p^2 + A2) dJ/dp] = (B0/p^2 + B2) J
    Uses closed-form Whittaker Gamma formula at rho_s = 0 and unconditionally stable
    traceless 2nd-order Magnus exponential integration for rho_s > 0.
    """
    omega = np.asarray(omega, dtype=np.complex128)
    gh = -1j * omega
    ghe = -1j * (omega - w_se)
    ghi = -1j * (omega - w_si)
    Deff = D + ghe * (d_e**2)

    if np.all(np.asarray(rho_s) == 0.0):
        Lam32 = ((gh**0.5) * (ghi**0.5) * (ghe**0.5)) / (omega_Ap * (Deff**0.5))
        return -(np.pi / 8.0) * ((ghe**0.75) * (gh**0.25) * (ghi**0.25)) / ((omega_Ap**0.5) * (Deff**0.75)) \
               * (gamma_fn((Lam32 - 1.0) / 4.0) / gamma_fn((Lam32 + 5.0) / 4.0))

    A0 = ghe / (gh * ghi)
    A2 = (rho_s**2) / gh
    inv_wAp2 = 1.0 / (omega_Ap**2)
    B0 = ghe * inv_wAp2
    B2 = Deff * inv_wAp2

    has_rs = np.abs(A2) > 1e-35
    A2_s = np.where(has_rs, A2, 1.0)
    abs_B2 = np.maximum(np.abs(B2), 1e-35)
    p_sc = np.where(has_rs, np.sqrt(np.abs(A2_s) / abs_B2), 0.0)
    p_mhd = (np.abs(A0) / abs_B2) ** 0.25
    p_cross = np.where(has_rs, np.sqrt(np.abs(A0 / A2_s)), np.inf)
    p_hi = np.maximum(p_sc, p_mhd)
    p_lo = np.minimum(p_mhd, p_cross)

    p_max = np.where(p_sc > 0.5 * p_mhd, 24.0 * p_hi, 8.0 * p_hi)
    for _ in range(5):
        pm2 = p_max * p_max
        kap = np.sqrt((B0 / pm2 + B2) / (A0 / pm2 + A2))
        kap = np.where(kap.real < 0, -kap, kap)
        p_max = np.where(kap.real * p_max < 22.0, p_max * 1.8, p_max)

    pm2 = p_max * p_max
    kap = np.sqrt((B0 / pm2 + B2) / (A0 / pm2 + A2))
    kap = np.where(kap.real < 0, -kap, kap)
    R = -(A0 / pm2 + A2) * kap + B0 / p_max

    u_max = np.log(p_max)
    u_min = np.log(np.minimum(1e-4 * p_lo, 1e-5))
    du = (u_min - u_max) / n_steps

    # Vectorize step coefficients in a single batched evaluation; note m11^2 + m12*m21 = B2*p^4/denom identically
    steps = (np.arange(n_steps, dtype=float) + 0.5).reshape((n_steps,) + (1,) * u_max.ndim)
    p = np.exp(u_max[None, ...] + steps * du[None, ...])
    p2 = p * p
    inv_denom = 1.0 / (A0[None, ...] + A2[None, ...] * p2)
    m11 = -B0[None, ...] * p2 * inv_denom
    m12 = (p2 * p) * inv_denom
    m21 = p * (B2[None, ...] - (B0[None, ...] * B0[None, ...]) * inv_denom)
    s = du[None, ...] * p2 * np.sqrt(B2[None, ...] * inv_denom)
    sr = s.real
    s_clip = np.where(np.abs(sr) > 20.0, np.sign(sr) * 20.0 + 1j * s.imag, s)
    small = np.abs(s) < 1e-4
    t_over_s = np.where(small, 1.0 - s * s / 3.0, np.tanh(s_clip) / np.where(small, 1.0, s))
    c = t_over_s * du[None, ...]
    cm11 = c * m11
    a11 = 1.0 - cm11
    a22 = 1.0 + cm11
    a12 = c * m21
    a21 = c * m12

    for step in range(n_steps):
        R = (a12[step] + a11[step] * R) / (a22[step] + a21[step] * R)

    return -np.pi * ghe * inv_wAp2 / R


def connor_hastie_zocco_delta_crit_vec(hat_beta_T, rho_s_loc, delta_T_layer, tau_T=1.0):
    """Connor-Hastie-Zocco (2012) / Stanier (2019) Appendix A thermal-force Delta'_crit."""
    hat_beta_T = np.asarray(hat_beta_T, dtype=float)
    rho_s_loc = np.asarray(rho_s_loc, dtype=float)
    delta_T_layer = np.asarray(delta_T_layer, dtype=float)
    tau = 1.0 / max(tau_T, 1e-6)
    w0_ratio = 1.71 * np.sqrt(1.0 + tau) / (np.sqrt(1.0 + tau) + np.sqrt(2.13 * tau))
    u = np.linspace(1e-4, 1.0 - 1e-4, 50)
    kk = u / (1.0 - u)
    x = 0.5 * kk**2
    Fk = tau * (ive(0, x) - 1.0)
    I_bar = float(np.trapezoid((Fk / (Fk - 1.0) - tau / (1.0 + tau)
                                + tau / (np.sqrt(np.pi) * (1.0 + tau)**2 * (1.0 + kk))) / (1.0 - u)**2, u))
    rho_i = np.maximum(rho_s_loc * np.sqrt(2.0 * max(tau_T, 1e-3)), 1e-12)
    log_arg = np.maximum((rho_i / np.maximum(delta_T_layer, 1e-12)) * np.sqrt(1.0 / (2.0 * w0_ratio)), 1.0)
    term1 = (np.sqrt(np.pi) * hat_beta_T / rho_i) * (w0_ratio**2) * (tau / (1.0 + tau)**2) * np.log(log_arg)
    term2 = -(np.pi * hat_beta_T / rho_i) * (w0_ratio**2) * I_bar
    return np.where((hat_beta_T > 1e-12) & (rho_s_loc > 1e-12), np.maximum(0.0, term1 + term2), 0.0)


def asymptotic_growth_guess(Delta_p, omega_Ap, D, rho_s, d_e):
    """Zero-drift asymptotic growth rate estimate across MHD, semi-collisional, and collisionless."""
    dp = np.maximum(Delta_p, 0.0)
    wp = np.maximum(omega_Ap, 1e-15)
    Dp = np.maximum(D, 0.0)

    def blend(a, b):
        den = np.maximum(a**1.5 + b**1.5, 1e-30)
        return np.where((a > 0) & (b > 0), (a * b) / (den ** (2.0 / 3.0)), 0.0)

    g_mhd = blend(np.where(D > 0, C_FKR * (wp**0.4) * (Dp**0.6) * (dp**0.8), 0.0),
                  np.where(D > 0, (wp**2 * Dp) ** (1.0 / 3.0), 0.0))
    g_sc = blend(np.where((rho_s > 0) & (D > 0), ((wp * rho_s * dp / np.pi) ** 2 * Dp) ** (1.0 / 3.0), 0.0),
                 np.where((rho_s > 0) & (D > 0), ((2.0 / np.pi) ** 2 * (wp**6) * (rho_s**4) * Dp) ** (1.0 / 7.0), 0.0))
    g_cl = blend(np.where((rho_s > 0) & (d_e > 0), wp * rho_s * d_e * dp / np.pi, 0.0),
                 np.where((rho_s > 0) & (d_e > 0), ((2.0 / np.pi) ** (1.0 / 3.0)) * wp * (rho_s ** (2.0 / 3.0)) * (d_e ** (1.0 / 3.0)), 0.0))
    return np.maximum(np.maximum(g_mhd, g_sc), g_cl)


def solve_master_layer_vec(Delta_p, omega_Ap, D, rho_s, d_e, w_se, w_si,
                           w_sTe=0.0, hat_beta_T=0.0, tau_T=1.0,
                           include_thermal_crit=False, w_init=None, n_steps=40, max_iter=14):
    """
    Vectorized root finder for 1 / Delta'_in(omega) = 1 / Delta'_eff using analytic strong-drift
    initialization plus residual-guarded homotopy fallback (zero stray roots).
    """
    bcast = np.broadcast_arrays(Delta_p, omega_Ap, D, rho_s, d_e, w_se, w_si, w_sTe, hat_beta_T)
    orig_shape = bcast[0].shape
    Delta_p, omega_Ap, D, rho_s, d_e, w_se, w_si, w_sTe, hat_beta_T = [
        np.atleast_1d(np.asarray(x, dtype=float)) for x in bcast
    ]

    tau_c = 1.0 / max(tau_T, 1e-6)
    c_T = 1.71 * np.sqrt(1.0 + tau_c) / (np.sqrt(1.0 + tau_c) + np.sqrt(2.13 * tau_c))
    w_se_tot = w_se + c_T * w_sTe

    Delta_eff = Delta_p.copy()
    if include_thermal_crit:
        dT = np.where((rho_s > 1e-12) & (omega_Ap > 1e-12),
                      np.sqrt(np.maximum(np.abs(w_sTe) * D, 1e-30)) / np.maximum(omega_Ap * rho_s, 1e-12), 1e-12)
        Delta_eff = Delta_p - connor_hastie_zocco_delta_crit_vec(hat_beta_T, rho_s, dT, tau_T=tau_T)

    active = (Delta_eff > 1e-8) & (omega_Ap > 1e-12)
    out = w_se_tot.astype(np.complex128).copy()
    if not np.any(active):
        return complex(out[0]) if orig_shape == () else out.reshape(orig_shape)

    dp_a, wp_a, D_a = Delta_eff[active], omega_Ap[active], D[active]
    rs_a, de_a = rho_s[active], d_e[active]
    wse_a, wsi_a = w_se_tot[active], w_si[active]
    g0 = np.maximum(asymptotic_growth_guess(dp_a, wp_a, D_a, rs_a, de_a), 1e-12)

    # Analytic strong-drift initial guess (matches semi-collisional drift-tearing to ~1%!)
    def drift_guess(g_nd, we_v):
        aw = np.abs(we_v)
        # Smooth blend between weak-drift (0.5*we + i*g_nd) and strong-drift SC asymptotic
        # omega = we + (g_nd^(3/2) / sqrt(2*|we|)) * (-sgn(we) + i)
        strong = aw > 1.2 * g_nd
        dw_s = (g_nd**1.5) / np.sqrt(2.0 * np.maximum(aw, g_nd))
        w_strong = we_v + dw_s * (-np.sign(we_v) + 1j)
        w_weak = 0.55 * we_v + 1j * g_nd / np.sqrt(1.0 + 0.5 * (aw / g_nd) ** 2)
        return np.where(strong, w_strong, w_weak)

    def secant_sub(idx_sub, w_start, we_c, wi_c, nit, ns=n_steps):
        dp_s, wp_s, D_s = dp_a[idx_sub], wp_a[idx_sub], D_a[idx_sub]
        rs_s, de_s, g0_s = rs_a[idx_sub], de_a[idx_sub], g0[idx_sub]
        w0 = w_start.copy()
        w1 = w0 + np.maximum(1e-3 * np.abs(w0), 1e-6) * (0.3 + 1j)
        f0 = 1.0 / master_layer_delta_prime_in_vec(w0, wp_s, D_s, rs_s, de_s, we_c, wi_c, n_steps=ns) - 1.0 / dp_s
        f1 = np.empty_like(f0)
        conv = np.zeros_like(w0, dtype=bool)
        for _ in range(nit):
            rem = ~conv
            if not np.any(rem):
                break
            f1_r = 1.0 / master_layer_delta_prime_in_vec(
                w1[rem], wp_s[rem], D_s[rem], rs_s[rem], de_s[rem], we_c[rem], wi_c[rem], n_steps=ns
            ) - 1.0 / dp_s[rem]
            f1[rem] = f1_r
            conv[np.where(rem)[0][(np.abs(f1_r) * dp_s[rem]) < 1e-5]] = True
            upd = ~conv
            if not np.any(upd):
                break
            df = f1[upd] - f0[upd]
            safe = np.abs(df) > 1e-30
            dw = np.where(safe, f1[upd] * (w1[upd] - w0[upd]) / np.where(safe, df, 1.0), 0.0)
            mag = np.abs(dw)
            lim = 0.35 * np.maximum(np.abs(w1[upd]), g0_s[upd])
            dw = np.where(mag > lim, dw * (lim / np.where(mag > 0, mag, 1.0)), dw)
            wn = w1[upd] - dw
            wn = np.where(wn.imag < 1e-8 * g0_s[upd], wn.real + 1j * np.maximum(0.3 * w1[upd].imag, 1e-8 * g0_s[upd]), wn)
            w0[upd], f0[upd], w1[upd] = w1[upd], f1[upd], wn
        return w1, np.abs(f1) * dp_s

    all_idx = np.arange(len(dp_a))
    if w_init is not None:
        wi_a = np.atleast_1d(np.asarray(w_init, dtype=np.complex128))[active]
        use_i = (wi_a.imag > 1e-7 * g0) & np.isfinite(wi_a)
        w_start = np.where(use_i, wi_a, drift_guess(g0, wse_a))
    else:
        w_start = drift_guess(g0, wse_a)

    w_sol, res = secant_sub(all_idx, w_start, wse_a, wsi_a, max_iter)
    # Clamp modes that already converged to tiny growth under strong drift without wasting homotopy
    already_stab = (res > 1e-2) & (w_sol.imag < 0.03 * g0) & (np.abs(wse_a) > 5.0 * g0)
    w_sol = np.where(already_stab, w_sol.real + 0.0j, w_sol)
    bad = (~already_stab) & ((res > 1e-2) | (w_sol.imag > 1.8 * g0) | (~np.isfinite(w_sol)))
    if np.any(bad):
        b_idx = np.where(bad)[0]
        # Clean short homotopy on ONLY genuinely non-converged active modes
        w_c, _ = secant_sub(b_idx, 1j * g0[b_idx], np.zeros(len(b_idx)), np.zeros(len(b_idx)), 7, ns=30)
        g_nd = np.maximum(w_c.imag, g0[b_idx])
        max_r = float(np.max(np.abs(wse_a[b_idx]) / np.maximum(g_nd, 1e-12)))
        if max_r > 1e-8:
            n_hom = min(5, max(2, int(np.ceil(np.log2(max_r + 1.0) * 1.3))))
            for fi, frac in enumerate(np.linspace(0.0, 1.0, n_hom + 1)[1:]):
                w_p = w_c + (0.75 / n_hom) * wse_a[b_idx]
                w_c, res_c = secant_sub(b_idx, w_p, frac * wse_a[b_idx], frac * wsi_a[b_idx],
                                        6 if fi < n_hom - 1 else 12, ns=30 if fi < n_hom - 1 else n_steps)
        else:
            res_c = np.abs(1.0 / master_layer_delta_prime_in_vec(
                w_c, wp_a[b_idx], D_a[b_idx], rs_a[b_idx], de_a[b_idx], wse_a[b_idx], wsi_a[b_idx], n_steps=n_steps
            ) - 1.0 / dp_a[b_idx]) * dp_a[b_idx]
        w_c = np.where((res_c > 3e-2) | (w_c.imag > 1.3 * g_nd) | (~np.isfinite(w_c)), w_c.real + 0.0j, w_c)
        w_sol[b_idx] = w_c

    out[active] = np.where(w_sol.imag > 0, w_sol, w_sol.real + 0.0j)
    return complex(out[0]) if orig_shape == () else out.reshape(orig_shape)


def effective_inner_layer_width(omega, omega_Ap, D, rho_s, d_e, w_se=0.0):
    """Unified inner current-channel width delta_layer = delta_MHD / sqrt(1 + (rho_s/delta_MHD)^2)."""
    Deff_abs = np.abs(D - 1j * (omega - w_se) * (d_e**2))
    w_abs = np.maximum(np.abs(omega), 1e-15)
    delta_mhd = (w_abs * Deff_abs / np.maximum(omega_Ap**2, 1e-30)) ** 0.25
    delta_layer = delta_mhd / np.sqrt(1.0 + (rho_s / np.maximum(delta_mhd, 1e-15)) ** 2)
    return delta_layer, np.maximum(delta_layer, d_e)


def solve_global_pde(k, theta, S_a, rho_s, d_e, bg, alpha_ff=0.0, tau_T=1.0, n_b=0.3,
                     beta_e_ref=None, delta_T=0.0, A_p=0.0, alpha_T=0.71, c_chi=2.13,
                     include_drifts=True, four_field=False, spitzer_D=False, N=140, L=14.0, stretch=4.0):
    """Global 1D conservative-FD dense eigenvalue solver (3-field isothermal or 4-field Braginskii)."""
    ys_a, _, val_a = find_resonant_surface_vec(np.array([theta]), bg, alpha_ff=alpha_ff, n_b=n_b,
                                               beta_e_ref=beta_e_ref, tau_T=tau_T, A_p=A_p)
    if not val_a[0]:
        return np.nan
    ys = float(ys_a[0])

    s_all = np.linspace(-1.0, 1.0, N + 2)
    y_all = ys + L * np.sinh(stretch * s_all) / np.sinh(stretch)
    y = y_all[1:-1]
    hp, hm = y_all[2:] - y_all[1:-1], y_all[1:-1] - y_all[:-2]
    hc = 0.5 * (hp + hm)
    D2 = (np.diag(-(1.0 / hp + 1.0 / hm) / hc - k**2)
          + np.diag((1.0 / hp[:-1]) / hc[:-1], 1)
          + np.diag((1.0 / hm[1:]) / hc[1:], -1)).astype(np.complex128)
    I_N = np.eye(N, dtype=np.complex128)
    Z_N = np.zeros((N, N), dtype=np.complex128)

    eq = equilibrium_profiles(y, k, theta, bg, alpha_ff=alpha_ff, n_b=n_b, tau_T=tau_T,
                              beta_e_ref=beta_e_ref, delta_T=delta_T, A_p=A_p)
    B_ref = np.sqrt(1.0 + bg**2)
    n_ref = (1.0 - alpha_ff) + n_b if alpha_ff < 0.999 else 1.0
    rho_eff = (eq['n_prof'] / n_ref) if include_drifts else np.ones_like(y)
    rho_s_y = rho_s * np.sqrt(eq['Te_prof']) * (B_ref / eq['Bmag'])
    c_se_y = np.sqrt(0.5 * eq['beta_e0'] * eq['Te_prof'])

    if include_drifts:
        w_sne = k * c_se_y * rho_s_y * eq['dn_n']
        w_sTe = k * c_se_y * rho_s_y * eq['dTe_Te']
        w_si = -tau_T * w_sne
    else:
        w_sne = w_sTe = w_si = np.zeros_like(y)

    D_y = (1.0 / S_a) * (((1.0 + delta_T) / eq['Te_prof']) ** 1.5 if spitzer_D else np.ones_like(y))
    M_psi = I_N - (d_e**2) * D2
    F_d = np.diag(eq['F'])
    L_parJ = np.diag(eq['F'] / rho_eff) @ D2 - np.diag(eq['Fpp'] / rho_eff)
    rhos2_d = np.diag(rho_s_y**2)

    if not four_field:
        B_mat = np.block([[D2, Z_N, Z_N], [Z_N, I_N, Z_N], [Z_N, Z_N, M_psi]])
        A_mat = np.block([
            [np.diag(w_si) @ D2, Z_N, L_parJ],
            [np.diag(w_sne),     Z_N, rhos2_d @ L_parJ],
            [F_d,               -F_d, np.diag(w_sne) @ M_psi + 1j * (np.diag(D_y) @ D2)],
        ])
    else:
        a1 = 1.0 + alpha_T
        w_se_eff = w_sne + a1 * w_sTe
        B_mat = np.block([
            [D2, Z_N, Z_N, Z_N],
            [Z_N, I_N, Z_N, Z_N],
            [Z_N, Z_N, I_N, Z_N],
            [Z_N, Z_N, Z_N, M_psi],
        ])
        A_mat = np.block([
            [np.diag(w_si) @ D2, Z_N, Z_N, L_parJ],
            [np.diag(w_sne),     Z_N, Z_N, rhos2_d @ L_parJ],
            [np.diag(w_sTe),     Z_N,
             np.diag(-1j * c_chi * rho_s_y**2 * eq['F']**2 / (D_y * rho_eff)),
             np.diag(+1j * c_chi * rho_s_y**2 * eq['F'] * w_sTe / (D_y * rho_eff)) + (2.0 / 3.0) * a1 * (rhos2_d @ L_parJ)],
            [F_d, -F_d, -a1 * F_d, np.diag(w_se_eff) @ M_psi + 1j * (np.diag(D_y) @ D2)],
        ])

    evals = eig(A_mat, B_mat, left=False, right=False)
    evals = evals[np.isfinite(evals)]
    return complex(evals[np.argmax(evals.imag)])


# ==============================================================================
# PART III: 3D DYNAMICAL THINNING, PERIODIC-BOX, AND DIRECT TD-PDE ENGINES
# ==============================================================================
def thinning_thickness(t, a0, tau_t, mode='exp', a_inf=0.0, n_alg=2.0):
    if mode == 'exp':
        return a0 * np.exp(-t / tau_t)
    elif mode == 'sp_exp':
        return np.sqrt(max(a_inf**2 + (a0**2 - a_inf**2) * np.exp(-2.0 * t / tau_t), 1e-30))
    elif mode == 'alg':
        return a0 * (1.0 + t / (n_alg * tau_t)) ** (-n_alg)
    raise ValueError(mode)


def run_3d_dynamical_onset(
    S_L, rho_s_L=0.0, d_e_L=0.0, bg=1.0, a0=1.0 / np.pi, tau_t=np.log(2.0),
    thinning_mode='sp_exp', vx_prime=1.0, Lz_L=2.0, eps_noise=1e-7,
    alpha_ff=0.0, n_b=0.3, tau_T=1.0, beta_e_ref=None, delta_T=0.0, A_p=0.0,
    include_drifts=True, uniform_profiles=False, dp_table=None,
    t_max=9.5, dt=0.04, n_kx=50, n_kz=15, kz_symmetric=None, kx_min=np.pi,
    stop_at_disruption=True, n_alg=2.0,
):
    """3D Lagrangian characteristic-tracking dynamical thinning onset solver."""
    if dp_table is None:
        dp_table = DeltaPrimeTable(bg=bg, alpha_ff=alpha_ff, n_b=n_b,
                                   beta_e_ref=beta_e_ref, tau_T=tau_T, A_p=A_p)
    if kz_symmetric is None:
        kz_symmetric = (A_p == 0.0)

    a_inf = S_L ** (-0.5) if thinning_mode == 'sp_exp' else 0.0
    a_min_est = max(thinning_thickness(t_max, a0, tau_t, mode=thinning_mode, a_inf=a_inf, n_alg=n_alg), 1e-4)
    kx_hi = min(max(3.0 / a_min_est, 200.0) * np.exp(min(vx_prime * t_max, 10.0)), 1e7)
    kx0_grid = np.geomspace(kx_min, kx_hi, n_kx)

    th_lim = max(abs(dp_table.th_max), abs(dp_table.th_min))
    k_ref_hi = min(1.0 / max(a_min_est, 1e-3), 0.8 * S_L**0.4)
    kz_max = max(2.0 * np.pi / Lz_L, 0.9 * np.tan(th_lim) * k_ref_hi)
    if n_kz == 1:
        kz_grid = np.array([0.0])
    elif kz_symmetric:
        kz_min_p = max(min(2.0 * np.pi / Lz_L, 0.02 * np.tan(th_lim) * kx_min), 1e-3)
        kz_grid = np.concatenate([[0.0], np.geomspace(kz_min_p, kz_max, n_kz - 1)])
    else:
        n_half = (n_kz - 1) // 2
        kz_min_p = max(min(2.0 * np.pi / Lz_L, 0.02 * np.tan(th_lim) * kx_min), 1e-3)
        kz_pos = np.geomspace(kz_min_p, kz_max, n_half)
        kz_grid = np.concatenate([-kz_pos[::-1], [0.0], kz_pos])

    KX0, KZ = np.meshgrid(kx0_grid, kz_grid, indexing='ij')
    log_f = np.full_like(KX0, np.log(eps_noise))

    n_steps_t = int(np.ceil(t_max / dt))
    times = np.linspace(0.0, n_steps_t * dt, n_steps_t + 1)
    onsets = {'D1_layer': None, 'D1_ion': None, 'D2_chirikov': None, 'D3_outflow': None}
    max_C_seen = 0.0

    def eval_slice(t_val, w_guess):
        a_val = thinning_thickness(t_val, a0, tau_t, mode=thinning_mode, a_inf=a_inf, n_alg=n_alg)
        KX = KX0 * np.exp(-vx_prime * t_val)
        K = np.sqrt(KX**2 + KZ**2)
        TH = np.arctan2(KZ, KX)
        KA = K * a_val
        in_band = (KX >= kx_min) & (KA < 2.2)
        DP_a = np.where(in_band, dp_table(KA, TH), -1.0)
        lp = local_resonant_params_vec(KA, TH, bg, rho_s_L / a_val, alpha_ff=alpha_ff, n_b=n_b,
                                       tau_T=tau_T, beta_e_ref=beta_e_ref, delta_T=delta_T, A_p=A_p)
        active = in_band & lp['valid'] & (DP_a > 1e-6) & (lp['Fp'] > 1e-10)
        w_c = np.zeros_like(KX, dtype=np.complex128)
        if np.any(active):
            cnt = int(np.sum(active))
            wse_a = lp['w_sne'][active] if include_drifts else np.zeros(cnt)
            wsi_a = lp['w_si'][active] if include_drifts else np.zeros(cnt)
            wsTe_a = lp['w_sTe'][active] if include_drifts else np.zeros(cnt)
            rs_a = np.full(cnt, rho_s_L / a_val) if uniform_profiles else lp['rho_s_loc'][active]
            wAp_a = lp['Fp'][active] if uniform_profiles else lp['omega_Ap'][active]
            wi_a = None if w_guess is None else (w_guess[active] * a_val)
            w_loc = solve_master_layer_vec(DP_a[active], wAp_a, 1.0 / (S_L * a_val), rs_a, d_e_L / a_val,
                                           wse_a, wsi_a, w_sTe=wsTe_a, tau_T=tau_T, w_init=wi_a, n_steps=38, max_iter=12)
            w_c[active] = w_loc / a_val
        return a_val, KX, K, TH, lp, w_c

    a_val, KX, K, TH, lp, w_cur = eval_slice(0.0, None)
    g_prev = np.maximum(w_cur.imag, 0.0)
    w_prev = w_cur
    dlogk = np.log(kx0_grid[1] / kx0_grid[0]) if n_kx > 1 else 1.0
    m_win = max(1, int(round(np.log(1.5) / dlogk)))

    for it, t_val in enumerate(times):
        if it > 0:
            a_val, KX, K, TH, lp, w_cur = eval_slice(t_val, w_prev)
            g_cur = np.maximum(w_cur.imag, 0.0)
            log_f = log_f + 0.5 * (g_prev + g_cur) * dt - 0.5 * vx_prime * dt
            g_prev, w_prev = g_cur, w_cur
        else:
            g_cur = g_prev

        in_box = (KX >= kx_min) & lp['valid']
        if not np.any(in_box):
            continue

        wAp_loc = lp['Fp'] if uniform_profiles else lp['omega_Ap']
        wse_loc = (lp['w_sne'] + lp['w_sTe']) if include_drifts else 0.0
        Deff_abs = np.abs(1.0 / (S_L * a_val) - 1j * (w_cur * a_val - wse_loc) * (d_e_L / a_val) ** 2)
        d_mhd_a = (np.maximum(np.abs(w_cur * a_val), 1e-15) * Deff_abs / np.maximum(wAp_loc**2, 1e-30)) ** 0.25
        delta_BL_L = np.maximum(d_mhd_a, d_e_L / a_val) * a_val

        f_amp = np.where(in_box, np.exp(np.clip(log_f, -200.0, 50.0)), 0.0)
        f2_dk = (f_amp**2) * KX * dlogk
        B_tilde = np.zeros_like(f_amp)
        idx_hi = np.minimum(np.arange(n_kx) + m_win + 1, n_kx)
        idx_lo = np.maximum(np.arange(n_kx) - m_win, 0)
        for j in range(len(kz_grid)):
            cs = np.concatenate([[0.0], np.cumsum(f2_dk[:, j])])
            B_tilde[:, j] = np.sqrt(np.maximum(cs[idx_hi] - cs[idx_lo], 0.0) / np.pi)

        Fp_L = np.maximum(lp['Fp'], 1e-12) / (a_val**2)
        w_isl = np.where(in_box, 2.0 * np.sqrt(B_tilde / Fp_L), 0.0)

        net_grow = in_box & (g_cur > max(0.5 * vx_prime, 1e-6))
        if np.any(net_grow):
            dom_flat = int(np.argmax(np.where(net_grow, B_tilde, -1.0)))
        else:
            dom_flat = int(np.argmax(B_tilde))
        ix, iz = np.unravel_index(dom_flat, B_tilde.shape)

        kx_d, th_d, g_d = float(KX[ix, iz]), float(TH[ix, iz]), float(g_cur[ix, iz])
        w_d, del_d = float(w_isl[ix, iz]), float(delta_BL_L[ix, iz])
        can_dis = (it > 0) and (g_d > max(0.5 * vx_prime, 1e-6)) and (del_d > 1e-12)
        R_D1 = float(w_d / del_d) if can_dis else 0.0
        R_ion = float(w_d / max(del_d, rho_s_L)) if can_dis else 0.0
        Vx_VA = float(abs(w_cur[ix, iz]) * (w_d**2) / max(4.0 * kx_d * (del_d**2), 1e-20)) if can_dis else 0.0

        C_chir = 0.0
        if can_dis and n_kz > 1:
            mu_g = np.clip(np.abs(lp['mu']), 0.0, 0.99)
            dkz_d = 2.0 * np.pi / Lz_L
            dy_adj = a_val * (bg / np.maximum(1.0 - mu_g**2, 1e-4)) * (dkz_d / np.maximum(KX, 1e-12))
            nl_mask = in_box & (g_cur > max(0.5 * vx_prime, 1e-6)) & (w_isl >= delta_BL_L)
            C_grid = np.where(nl_mask & (np.abs(KZ) >= 0.5 * dkz_d), 2.0 * w_isl / np.maximum(dy_adj, 1e-12), 0.0)
            C_chir = float(np.max(C_grid))
            j_par = int(np.argmin(np.abs(kz_grid)))
            pos_kz = np.where(kz_grid >= 0.8 * dkz_d)[0]
            if len(pos_kz) > 0:
                j_obl = int(pos_kz[0])
                sep = abs(lp['ys'][ix, j_obl] - lp['ys'][ix, j_par]) * a_val
                if np.isfinite(sep) and sep > 1e-12 and nl_mask[ix, j_par] and nl_mask[ix, j_obl]:
                    C_chir = max(C_chir, float((w_isl[ix, j_par] + w_isl[ix, j_obl]) / max(sep * (dkz_d / kz_grid[j_obl]), 1e-12)))
        max_C_seen = max(max_C_seen, C_chir)

        snap = {
            't': t_val, 'a': a_val, 'kx': kx_d, 'theta_deg': float(np.rad2deg(th_d)),
            'ys_over_a': float(lp['ys'][ix, iz]), 'gamma': g_d, 'omega_r': float(w_cur[ix, iz].real),
            'w': w_d, 'delta_BL': del_d, 'Vx_VA': Vx_VA, 'C_chirikov': C_chir,
        }
        if onsets['D1_layer'] is None and R_D1 >= 1.0:
            onsets['D1_layer'] = snap
        if onsets['D1_ion'] is None and R_ion >= 1.0:
            onsets['D1_ion'] = snap
        if onsets['D2_chirikov'] is None and C_chir >= 1.0:
            onsets['D2_chirikov'] = snap
        if onsets['D3_outflow'] is None and Vx_VA >= 0.01:
            onsets['D3_outflow'] = snap

        if stop_at_disruption and onsets['D1_layer'] is not None:
            if (onsets['D3_outflow'] is not None and (n_kz == 1 or onsets['D2_chirikov'] is not None)) \
               or (t_val > onsets['D1_layer']['t'] + 0.6 * tau_t):
                break

    return {'onsets': onsets, 'max_C': max_C_seen}


def run_periodic_box_onset(
    Lx, Lz, a0, tau_t, D_phys, VA_phys, bg,
    rho_s_phys=0.0, d_e_phys=0.0, alpha_ff=1.0, n_b=0.3, tau_T=1.0, beta_e_ref=0.08,
    delta_T=0.0, include_drifts=False, include_thermal_crit=False,
    Vy_seed=43.0, m_max=10, n_max=4, t_max=3600.0, dt=15.0, dp_table=None,
):
    """Discrete periodic-box (m, n) mode-competition solver (Leake et al. 2024 geometry)."""
    if dp_table is None:
        dp_table = DeltaPrimeTable(bg=bg, alpha_ff=alpha_ff, n_b=n_b, beta_e_ref=beta_e_ref, tau_T=tau_T)
    ms = np.arange(1, m_max + 1)
    ns = np.arange(0, n_max + 1)
    MM, NN = np.meshgrid(ms, ns, indexing='ij')
    KX = 2.0 * np.pi * MM / Lx
    KZ = 2.0 * np.pi * NN / Lz
    K = np.sqrt(KX**2 + KZ**2)
    TH = np.arctan2(KZ, KX)
    vy_mode_0 = Vy_seed / np.sqrt(125.0)

    n_steps = int(np.ceil(t_max / dt))
    times = np.linspace(0.0, n_steps * dt, n_steps + 1)
    log_amp = np.zeros_like(KX, dtype=float)
    g_prev = np.zeros_like(KX, dtype=float)
    w_prev_dim = None
    markers = {'t_cross': None, 't_50': None, 'D1_layer': None, 'D2_chirikov': None, 'D3_outflow': None, 'D3_sheet': None}
    max_C1011 = 0.0

    for it, t in enumerate(times):
        a = a0 * np.exp(-t / tau_t)
        KA = K * a
        in_band = KA < 2.2
        DP_a = np.where(in_band, dp_table(KA, TH), -1.0)
        Sa = a * VA_phys / D_phys
        rs_a_ref = rho_s_phys / a
        de_a = d_e_phys / a
        lp = local_resonant_params_vec(KA, TH, bg, rs_a_ref, alpha_ff=alpha_ff, n_b=n_b,
                                       tau_T=tau_T, beta_e_ref=beta_e_ref, delta_T=delta_T)
        active = in_band & lp['valid'] & (DP_a > 1e-6) & (lp['Fp'] > 1e-10)
        w_dim = np.zeros_like(KX, dtype=np.complex128)
        if np.any(active):
            cnt = int(np.sum(active))
            wse_a = lp['w_sne'][active] if include_drifts else np.zeros(cnt)
            wsi_a = lp['w_si'][active] if include_drifts else np.zeros(cnt)
            wsTe_a = lp['w_sTe'][active] if include_drifts else np.zeros(cnt)
            hbT_a = lp['hat_beta_T'][active] if include_drifts else np.zeros(cnt)
            rs_a = lp['rho_s_loc'][active] if include_drifts else np.full(cnt, rs_a_ref)
            wAp_a = lp['omega_Ap'][active] if include_drifts else lp['Fp'][active]
            wi_a = None if w_prev_dim is None else (w_prev_dim[active] * (a / VA_phys))
            w_loc = solve_master_layer_vec(
                DP_a[active], wAp_a, 1.0 / Sa, rs_a, de_a, wse_a, wsi_a,
                w_sTe=wsTe_a, hat_beta_T=hbT_a, tau_T=tau_T,
                include_thermal_crit=include_thermal_crit, w_init=wi_a, n_steps=38, max_iter=12
            )
            w_dim[active] = w_loc * (VA_phys / a)

        g_cur = np.maximum(w_dim.imag, 0.0)
        if it > 0:
            log_amp += 0.5 * (g_prev + g_cur) * dt
        g_prev, w_prev_dim = g_cur, w_dim

        idx_fast = np.unravel_index(int(np.argmax(g_cur)), g_cur.shape)
        g_fast = float(g_cur[idx_fast])
        tau_g_min = (1.0 / g_fast) if g_fast > 1e-12 else 1e12

        wAp_l = lp['omega_Ap'] if include_drifts else lp['Fp']
        wse_l = (lp['w_sne'] + lp['w_sTe']) if include_drifts else 0.0
        Deff_abs = np.abs(1.0 / Sa - 1j * (w_dim * (a / VA_phys) - wse_l) * (de_a**2))
        d_mhd_a = (np.maximum(np.abs(w_dim * (a / VA_phys)), 1e-15) * Deff_abs / np.maximum(wAp_l**2, 1e-30)) ** 0.25
        delta_eff = np.maximum(d_mhd_a, de_a) * a
        Vx_mn = np.where(active, (vy_mode_0 / np.maximum(KX * a, 0.1)) * np.exp(np.clip(log_amp, 0, 40)), 0.0)
        w_mn = np.where(active & (np.abs(w_dim) > 1e-12),
                        2.0 * delta_eff * np.sqrt(KX * Vx_mn / np.maximum(np.abs(w_dim), 1e-12)), 0.0)

        idx_dom = np.unravel_index(int(np.argmax(Vx_mn)), Vx_mn.shape)
        Vx_VA = float(Vx_mn[idx_dom] / VA_phys)
        can_trig = (it > 0) and (tau_g_min < tau_t)
        R_D1 = float(np.max(np.where(active & (g_cur > 1.0 / tau_t), w_mn / np.maximum(delta_eff, 1e-12), 0.0))) if can_trig else 0.0

        ys_dim = lp['ys'] * a
        C_10_11 = 0.0
        C_10_11_raw = 0.0
        C_max = 0.0
        w11_w10 = 0.0
        if n_max >= 1 and active[0, 0] and active[0, 1] and (g_cur[0, 1] > 1e-12):
            sep = abs(ys_dim[0, 1] - ys_dim[0, 0])
            if sep > 1e-12:
                C_10_11_raw = float((w_mn[0, 0] + w_mn[0, 1]) / sep)
                # True 3D Chirikov overlap requires BOTH interacting modes to be nonlinear (w >= delta_eff)!
                if (w_mn[0, 0] >= delta_eff[0, 0]) and (w_mn[0, 1] >= delta_eff[0, 1]):
                    C_10_11 = C_10_11_raw
            w11_w10 = float(w_mn[0, 1] / max(w_mn[0, 0], 1e-30))
        for im in range(len(ms)):
            for in1 in range(len(ns) - 1):
                if (active[im, in1] and active[im, in1 + 1]
                        and (g_cur[im, in1] > 1e-12) and (g_cur[im, in1 + 1] > 1e-12)
                        and (w_mn[im, in1] >= delta_eff[im, in1]) and (w_mn[im, in1 + 1] >= delta_eff[im, in1 + 1])):
                    sep = abs(ys_dim[im, in1 + 1] - ys_dim[im, in1])
                    if sep > 1e-12:
                        C_max = max(C_max, float((w_mn[im, in1] + w_mn[im, in1 + 1]) / sep))
        C_max = max(C_max, C_10_11) if can_trig else 0.0
        max_C1011 = max(max_C1011, C_10_11 if can_trig else 0.0)

        snap = {
            't': t, 'a': a, 'm_fast': int(MM[idx_fast]), 'n_fast': int(NN[idx_fast]),
            'm_dom': int(MM[idx_dom]), 'n_dom': int(NN[idx_dom]),
            'C_10_11': C_10_11, 'C_10_11_raw': C_10_11_raw, 'w11_over_w10': w11_w10, 'Vx_VA': Vx_VA,
        }
        if markers['t_cross'] is None and tau_g_min <= tau_t:
            markers['t_cross'] = snap
        if markers['t_50'] is None and tau_g_min <= tau_t / 50.0:
            markers['t_50'] = snap
        if markers['D1_layer'] is None and R_D1 >= 1.0:
            markers['D1_layer'] = snap
        if markers['D2_chirikov'] is None and markers['D3_sheet'] is None and C_max >= 1.0:
            markers['D2_chirikov'] = snap
        if markers['D3_outflow'] is None and can_trig and Vx_VA >= 0.01:
            markers['D3_outflow'] = snap
        if markers['D3_sheet'] is None and can_trig and (float(np.max(w_mn)) >= a):
            markers['D3_sheet'] = snap
            if markers['D2_chirikov'] is None and C_max >= 1.0:
                markers['D2_chirikov'] = snap

        if markers['D3_sheet'] is not None and markers['t_50'] is not None and t > markers['D3_sheet']['t'] + 100.0:
            break

    return {'markers': markers, 'max_C1011': max_C1011}


def run_direct_td_pde_characteristic(
    kx0, kz, S_L, rho_s_L, d_e_L, bg, a0, tau_t, vx_prime=0.0,
    alpha_ff=0.0, n_b=0.3, tau_T=1.0, A_p=0.0, include_drifts=True,
    t_end=10.0, n_steps_t=150, N_y=120, L_eta=12.0, stretch=3.2
):
    """Direct conservative Crank-Nicolson time integration of the 3-field thinning PDE in eta = y/a(t)."""
    th_mid = np.arctan2(kz, kx0 * np.exp(-0.5 * vx_prime * t_end))
    ys_a, _, val_a = find_resonant_surface_vec(np.array([th_mid]), bg, alpha_ff=alpha_ff, n_b=n_b, tau_T=tau_T, A_p=A_p)
    ys_c = float(ys_a[0]) if val_a[0] else 0.0
    s_all = np.linspace(-1.0, 1.0, N_y + 2)
    eta_all = ys_c + L_eta * np.sinh(stretch * s_all) / np.sinh(stretch)
    eta = eta_all[1:-1]
    hp, hm = eta_all[2:] - eta_all[1:-1], eta_all[1:-1] - eta_all[:-2]
    hc = 0.5 * (hp + hm)
    D2_eta = sp.diags([(1.0 / hm[1:]) / hc[1:], -(1.0 / hp + 1.0 / hm) / hc, (1.0 / hp[:-1]) / hc[:-1]],
                      [-1, 0, 1], format='csc', dtype=np.complex128)
    I_N = sp.eye(N_y, dtype=np.complex128, format='csc')
    Z_N = sp.csc_matrix((N_y, N_y), dtype=np.complex128)
    D_glob = 1.0 / S_L
    B_ref = np.sqrt(1.0 + bg**2)
    n_ref = (1.0 - alpha_ff) + n_b if alpha_ff < 0.999 else 1.0

    def build_AB(t_val):
        a_val = a0 * np.exp(-t_val / tau_t)
        kx = kx0 * np.exp(-vx_prime * t_val)
        k = np.sqrt(kx**2 + kz**2)
        th = np.arctan2(kz, kx)
        D2 = D2_eta / (a_val**2) - (k**2) * I_N
        eq = equilibrium_profiles(eta, k, th, bg, alpha_ff=alpha_ff, n_b=n_b, tau_T=tau_T, A_p=A_p)
        rho_eff = (eq['n_prof'] / n_ref) if include_drifts else np.ones_like(eta)
        rho_s_y = rho_s_L * (B_ref / eq['Bmag'])
        c_se_y = np.sqrt(0.5 * eq['beta_e0'])
        w_sne = (k * c_se_y * rho_s_y * (eq['dn_n'] / a_val)) if include_drifts else np.zeros_like(eta)
        w_si = -tau_T * w_sne
        F_phys, Fpp_phys = eq['F'], eq['Fpp'] / (a_val**2)
        M_psi = I_N - (d_e_L**2) * D2
        F_d = sp.diags(F_phys, 0, format='csc')
        L_parJ = sp.diags(F_phys / rho_eff, 0, format='csc') @ D2 - sp.diags(Fpp_phys / rho_eff, 0, format='csc')
        rhos2_d = sp.diags(rho_s_y**2, 0, format='csc')
        B_mat = sp.bmat([[D2, Z_N, Z_N], [Z_N, I_N, Z_N], [Z_N, Z_N, M_psi]], format='csc')
        A_mat = sp.bmat([
            [sp.diags(w_si, 0, format='csc') @ D2, Z_N, L_parJ],
            [sp.diags(w_sne, 0, format='csc'),     Z_N, rhos2_d @ L_parJ],
            [F_d,                                 -F_d, sp.diags(w_sne, 0, format='csc') @ M_psi + 1j * D_glob * D2],
        ], format='csc')
        return A_mat, B_mat, a_val, kx, k, th

    A_cur, B_cur, a_val0, kx_0, _, _ = build_AB(0.0)
    ev, evec = eig(A_cur.toarray(), B_cur.toarray())
    m = np.isfinite(ev)
    ev, evec = ev[m], evec[:, m]
    idx0 = int(np.argmax(ev.imag))
    X = evec[:, idx0].copy()
    X /= float(np.max(np.abs(X[2 * N_y:])))

    dt = t_end / n_steps_t
    dp_tbl = DeltaPrimeTable(bg=bg, alpha_ff=alpha_ff, n_b=n_b, tau_T=tau_T, A_p=A_p)
    w_prev_loc = ev[idx0] * a_val0
    g_prev = float(ev[idx0].imag)
    log_wkb = 0.0
    a_end = a_val0
    psi_peak = 1.0

    for step in range(n_steps_t):
        t_n = (step + 1) * dt
        A_n, B_n, a_n, kx_n, k_n, th_n = build_AB(t_n)
        X = spla.spsolve(B_n + 0.5j * dt * A_n, (B_cur - 0.5j * dt * A_cur) @ X)
        A_cur, B_cur, a_end = A_n, B_n, a_n
        psi_peak = float(np.max(np.abs(X[2 * N_y:])))

        ka_n = k_n * a_n
        dp_n = float(dp_tbl(ka_n, th_n))
        lp_n = local_resonant_params_vec(ka_n, th_n, bg, rho_s_L / a_n, alpha_ff=alpha_ff, n_b=n_b, tau_T=tau_T, A_p=A_p)
        if lp_n['valid'] and dp_n > 1e-6:
            wse_n = float(lp_n['w_sne']) if include_drifts else 0.0
            wsi_n = float(lp_n['w_si']) if include_drifts else 0.0
            rs_n = float(lp_n['rho_s_loc']) if include_drifts else (rho_s_L / a_n)
            wAp_n = float(lp_n['omega_Ap']) if include_drifts else float(lp_n['Fp'])
            w_loc_n = solve_master_layer_vec(dp_n, wAp_n, 1.0 / (S_L * a_n), rs_n, d_e_L / a_n, wse_n, wsi_n, w_init=w_prev_loc)
            g_n = max(w_loc_n.imag / a_n, 0.0)
            w_prev_loc = w_loc_n
        else:
            g_n = 0.0
        log_wkb += 0.5 * (g_prev + g_n) * dt
        g_prev = g_n

    # Track reconnected magnetic field amplitude |B_y| = k_x |psi| (removing k_x(t) flux-vs-field rescaling)
    ln_By_td = float(np.log(max(psi_peak, 1e-30))) - vx_prime * t_end
    return {'a_end': a_end, 'log_By_td': ln_By_td, 'log_wkb': log_wkb}


def fit_pl(x, y):
    s, c = np.polyfit(np.log(np.asarray(x, dtype=float)), np.log(np.asarray(y, dtype=float)), 1)
    return float(s), float(np.exp(c))


# ==============================================================================
# PART IV: COMPLETE 8-BLOCK VERIFICATION SUITE
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 80)
    print("PC-3169 VERIFICATION SUITE — 3D Dynamically Thinning Reconnection Onset")
    print("=" * 80)

    # ------------------------------------------------------------------
    # BLOCK 1: Exact Shear Invariance & Outer Ideal-MHD Delta'(ka, theta)
    # ------------------------------------------------------------------
    print("\n[BLOCK 1] Exact Magnetic-Shear Invariance & Numerical Outer Delta'(ka, theta)")
    max_shear_err = 0.0
    for bg in [0.6, 1.0, 2.5]:
        for th in [-0.4, 0.15, 0.35]:
            mu = bg * np.tan(th)
            if abs(mu) >= 0.95:
                continue
            target_Fp = 0.5 * np.cos(th) * (1.0 - mu**2)
            for aff in [0.0, 0.5, 1.0]:
                lp = local_resonant_params_vec(0.5, th, bg, 0.0, alpha_ff=aff)
                max_shear_err = max(max_shear_err, abs(float(lp['Fp']) - target_Fp))
    print(f"  Exact shear invariance max |F'_alpha(ys) - kx*(1-mu^2)| = {max_shear_err:.2e}")
    assert max_shear_err < 1e-13

    # Exact outer Delta' vs Baalrud Harris approximation 2*((1+mu^2)/ka - ka)
    bg_t = 1.0
    for ka, mu_t in [(0.3, 0.0), (0.8, 0.6), (1.2, 0.6)]:
        th = np.arctan(mu_t / bg_t)
        dp_h = compute_delta_prime_exact(ka, th, bg_t, alpha_ff=0.0)
        dp_ff = compute_delta_prime_exact(ka, th, bg_t, alpha_ff=1.0)
        dp_baal = 2.0 * ((1.0 + mu_t**2) / ka - ka)
        print(f"  ka={ka:.1f}, mu={mu_t:.1f}: Delta'_exact(Harris)={dp_h:+.4f}, Delta'_exact(FF)={dp_ff:+.4f}, Baalrud_approx={dp_baal:+.4f}")
    assert compute_delta_prime_exact(1.2, np.arctan(0.6), 1.0, alpha_ff=0.0) > 0.0  # Sign reversal vs Baalrud (-0.1333)!

    # DeltaPrimeTable accuracy vs DOP853
    for name, kw in [("Harris", dict(bg=2.0, alpha_ff=0.0, A_p=0.0)),
                     ("Force-Free", dict(bg=2.0, alpha_ff=1.0, A_p=0.0)),
                     ("Asymmetric(Ap=0.4)", dict(bg=2.0, alpha_ff=0.0, A_p=0.4))]:
        tbl = DeltaPrimeTable(**kw)
        errs = []
        for kv in [0.05, 0.3, 0.8]:
            for thv in [-0.25, 0.0, 0.25]:
                v_ex = compute_delta_prime_exact(kv, thv, **kw)
                errs.append(abs(v_ex - float(tbl(kv, thv))) / max(abs(v_ex), 1.0))
        print(f"  DeltaPrimeTable {name:20s}: max rel err vs DOP853 = {max(errs):.2e}")
        assert max(errs) < 1.2e-2

    # ------------------------------------------------------------------
    # BLOCK 2: Master Layer Asymptotic Limits & Global 1D 3f/4f PDE Cross-Check
    # ------------------------------------------------------------------
    print("\n[BLOCK 2] Master Layer ODE Limits & Global 1D 3-Field / 4-Field Braginskii PDE")
    # Check 6 analytical asymptotic limits directly!
    w_fkr = solve_master_layer_vec(0.2, 1.0, 1e-8, 0.0, 0.0, 0.0, 0.0).imag
    g_fkr_th = C_FKR * (1e-8 ** 0.6) * (0.2 ** 0.8)
    w_cop = solve_master_layer_vec(1e5, 1.0, 1e-8, 0.0, 0.0, 0.0, 0.0).imag
    g_cop_th = 1e-8 ** (1.0 / 3.0)
    w_scs = solve_master_layer_vec(0.5, 1.0, 1e-10, 0.05, 0.0, 0.0, 0.0, n_steps=80).imag
    g_scs_th = ((0.05 * 0.5 / np.pi) ** 2 * 1e-10) ** (1.0 / 3.0)
    w_scl = solve_master_layer_vec(1e6, 1.0, 1e-13, 0.05, 0.0, 0.0, 0.0, n_steps=80).imag
    g_scl_th = ((2.0 / np.pi) ** 2 * (0.05**4) * 1e-13) ** (1.0 / 7.0)
    w_cls = solve_master_layer_vec(0.5, 1.0, 1e-14, 0.05, 0.005, 0.0, 0.0, n_steps=80).imag
    g_cls_th = 0.05 * 0.005 * 0.5 / np.pi
    w_cll = solve_master_layer_vec(1e6, 1.0, 1e-16, 0.05, 5e-6, 0.0, 0.0, n_steps=100).imag
    g_cll_th = ((2.0 / np.pi) ** (1.0 / 3.0)) * (0.05 ** (2.0 / 3.0)) * (5e-6 ** (1.0 / 3.0))
    for lbl, num, ana in [
        ("FKR small-Delta' MHD", w_fkr, g_fkr_th),
        ("Coppi large-Delta' MHD", w_cop, g_cop_th),
        ("Drake-Lee small-Delta' SC", w_scs, g_scs_th),
        ("Bhat-Loureiro large-Delta' SC", w_scl, g_scl_th),
        ("Porcelli small-Delta' CLS", w_cls, g_cls_th),
        ("Porcelli large-Delta' CLS", w_cll, g_cll_th),
    ]:
        rel = abs(num - ana) / ana
        print(f"  {lbl:30s}: Master={num:.5e}, Analytic={ana:.5e} (rel diff={rel:.2%})")
        assert rel < 0.03

    # Exact Porcelli (1991) collisionless small-Delta' drift cutoff omega_*e = 2 * gamma_CLS0!
    g_cl0 = g_cls_th
    w_cut_lo = solve_master_layer_vec(0.5, 1.0, 1e-14, 0.05, 0.005, 1.5 * g_cl0, 0.0)
    w_cut_hi = solve_master_layer_vec(0.5, 1.0, 1e-14, 0.05, 0.005, 2.2 * g_cl0, 0.0)
    print(f"  Porcelli CLS drift cutoff (2*g_CL0): at 1.5*g0 -> g/g0={w_cut_lo.imag/g_cl0:.3f} (exact sqrt(1-(1.5/2)^2)=0.661); at 2.2*g0 -> g/g0={w_cut_hi.imag/g_cl0:.4f}")
    assert abs(w_cut_lo.imag / g_cl0 - np.sqrt(1.0 - 0.75**2)) < 0.05
    assert w_cut_hi.imag / g_cl0 < 0.03

    # Cross-check Master Layer vs Global 1D 3-field PDE across regimes
    pde_tests = [
        ("MHD parallel",    0.1,  0.00, 1e4, 0.00, 0.00, 10.0, 0.0, False),
        ("Trans rho=.02",   0.2,  0.00, 1e5, 0.02, 0.00, 10.0, 0.0, False),
        ("SC rho=.05",      0.2,  0.00, 1e5, 0.05, 0.00, 10.0, 0.0, False),
        ("CLS de=.03",      0.2,  0.00, 1e5, 0.10, 0.03, 10.0, 0.0, False),
        ("Harris drift .2", 0.3,  0.20, 1e5, 0.05, 0.00,  2.0, 0.0, True),
        ("Asym th=-0.10",   0.3, -0.10, 1e5, 0.05, 0.00,  2.0, 0.6, True),
        ("Asym th=+0.10",   0.3, +0.10, 1e5, 0.05, 0.00,  2.0, 0.6, True),
    ]
    for name, k, th, Sa, rs, de, bg, ap, dr in pde_tests:
        dp = compute_delta_prime_exact(k, th, bg, alpha_ff=0.0, A_p=ap)
        lp = local_resonant_params_vec(k, th, bg, rs, alpha_ff=0.0, A_p=ap)
        wse = float(lp['w_sne']) if dr else 0.0
        wsi = float(lp['w_si']) if dr else 0.0
        rs_l = float(lp['rho_s_loc']) if dr else rs
        wAp = float(lp['omega_Ap']) if dr else float(lp['Fp'])
        wm = solve_master_layer_vec(dp, wAp, 1.0 / Sa, rs_l, de, wse, wsi)
        wg = solve_global_pde(k, th, Sa, rs, de, bg, alpha_ff=0.0, A_p=ap, include_drifts=dr, N=150)
        print(f"  Global 3f-PDE {name:16s}: Master=({wm.real:+.5f},{wm.imag:.5f}) | PDE=({wg.real:+.5f},{wg.imag:.5f})")
        assert abs(wm.imag - wg.imag) / max(wg.imag, 1e-4) < 0.35

    # Cold-ion Connor-Hastie-Zocco thermal-force real frequency check in 4-field PDE!
    # At strong nabla(T_e) in cold-ion limit (tau_T -> 0): omega_r / omega_*Te -> 1.71 / (1 + sqrt(2.13)) = 0.69528!
    lp_chz = local_resonant_params_vec(0.4, 0.25, 1.0, 0.05, alpha_ff=1.0, beta_e_ref=1.0, delta_T=2.0, tau_T=1e-4)
    w_chz = solve_global_pde(0.4, 0.25, 5e3, 0.05, 0.0, 1.0, alpha_ff=1.0, beta_e_ref=1.0, delta_T=2.0,
                             tau_T=1e-4, include_drifts=True, four_field=True, N=150)
    chz_ratio = w_chz.real / float(lp_chz['w_sTe'])
    chz_exact = 1.71 / (1.0 + np.sqrt(2.13))
    print(f"  4f-PDE Connor-Hastie-Zocco cold-ion freq: omega_r/omega_*Te = {chz_ratio:.4f} (analytic {chz_exact:.4f})")
    assert abs(chz_ratio - chz_exact) < 0.03

    # ------------------------------------------------------------------
    # BLOCK 3: Benchmark & Two-Fluid/Drift Extension of Leake et al. (2024)
    # ------------------------------------------------------------------
    print("\n[BLOCK 3] Benchmark & Two-Fluid/Drift Extension of Leake et al. (2024, arXiv:2406.04486)")
    dp_hs_ff = DeltaPrimeTable(bg=10.06 / 7.0, alpha_ff=1.0, beta_e_ref=0.08)
    dp_hs_h = DeltaPrimeTable(bg=10.06 / 7.0, alpha_ff=0.0, n_b=0.3, beta_e_ref=0.5)
    for name, Lx, Lz, a0, tau_t, Dp, VA, mm, nm, tmax, dt in [
        ("Sim_LS (HS)",   100e6, 50e6, 10e6, 1000.0, 1e8, 2.3e6, 10, 4, 3600.0, 15.0),
        ("Sim_SS (HS)",    20e6, 50e6, 10e6, 1000.0, 1e8, 2.3e6,  6, 4, 3600.0, 15.0),
        ("Nanoflare",     0.1e6, 0.1e6, 10e3, 1000.0, 1.0, 1.6e6, 8, 2, 3400.0, 30.0),
        ("EruptiveFlare", 10e6,  10e6, 50e3,  100.0, 1.0, 1.6e6, 80, 1, 700.0,  8.0),
    ]:
        res = run_periodic_box_onset(Lx, Lz, a0, tau_t, Dp, VA, 10.06 / 7.0, m_max=mm, n_max=nm,
                                     t_max=tmax, dt=dt, dp_table=dp_hs_ff)
        mk = res['markers']
        tc, t50, d1, d3 = mk['t_cross'], mk['t_50'], mk['D1_layer'], mk['D3_outflow']
        print(f"  {name:14s}: t_cross={tc['t']:.0f}s({tc['m_fast']},{tc['n_fast']}) | t_50={t50['t']:.0f}s({t50['m_fast']},{t50['n_fast']}) | D1={d1['t']:.0f}s | D3={d3['t']:.0f}s")
        if name == "Sim_LS (HS)":
            assert 850 <= tc['t'] <= 1100 and tc['m_fast'] == 1
        if name == "Sim_SS (HS)":
            assert 1350 <= tc['t'] <= 1600 and tc['m_fast'] == 1

    # Short-sheet (Sim_SS) two-fluid + diamagnetic shift (showing C_{10,11} quenching & CLS acceleration!)
    print("  [Sim_SS (Lx=20Mm, Lz=50Mm, HS) Two-Fluid & Diamagnetic Shifts]")
    ss_res = {}
    for cname, rs_r, de_r, aff, dT, dr, tc_f, tbl in [
        ("RMHD (Leake24)",     0.0,  0.0,   1.0, 0.0, False, False, dp_hs_ff),
        ("SC no-drift",        0.02, 0.0,   1.0, 0.0, False, False, dp_hs_ff),
        ("SC+FF+Joule(dT=2)",  0.02, 0.0,   1.0, 2.0, True,  True,  dp_hs_ff),
        ("SC+Harris(dn)",      0.02, 0.0,   0.0, 0.0, True,  False, dp_hs_h),
        ("CLS+Harris(dn)",     0.02, 0.030, 0.0, 0.0, True,  False, dp_hs_h),
    ]:
        res = run_periodic_box_onset(20e6, 50e6, 10e6, 1000.0, 1e8, 2.3e6, 10.06 / 7.0,
                                     rho_s_phys=rs_r * 10e6, d_e_phys=de_r * 10e6,
                                     alpha_ff=aff, beta_e_ref=(0.5 if aff == 0 else 0.08),
                                     delta_T=dT, include_drifts=dr, include_thermal_crit=tc_f,
                                     m_max=3, n_max=2, t_max=3600.0, dt=15.0, dp_table=tbl)
        mk = res['markers']
        d1, d2, d3, ds = mk['D1_layer'], mk['D2_chirikov'], mk['D3_outflow'], mk['D3_sheet']
        w_rat = ds['w11_over_w10'] if ds else 0.0
        ss_res[cname] = (d1['t'], d1['a'], d2 is not None, w_rat)
        s2 = f"t={d2['t']:.0f}s,a={d2['a']/1e6:.2f}Mm,C1011={d2['C_10_11']:.2f}" if d2 else f"QUENCHED(w11/w10@sat={w_rat:.4f})"
        print(f"    {cname:18s}: D1(t={d1['t']:.0f}s,a={d1['a']/1e6:.2f}Mm) | D3(t={d3['t']:.0f}s) | D2=[{s2}]")
    assert ss_res["RMHD (Leake24)"][2] and ss_res["SC no-drift"][2]
    assert (not ss_res["SC+Harris(dn)"][2]) and (not ss_res["SC+FF+Joule(dT=2)"][2])
    assert ss_res["SC+Harris(dn)"][3] < 0.02 and ss_res["SC+FF+Joule(dT=2)"][3] < 0.02
    assert ss_res["CLS+Harris(dn)"][1] > 1.8 * ss_res["RMHD (Leake24)"][1]  # >1.8x thicker disruption in CLS!

    # Short-sheet Parker-angle shift vs rho_s/a0
    geom_parker = np.rad2deg(2.0 * np.arctan(20.0 / 50.0))
    print(f"  [Short-Sheet Shear Switch-On ('Parker Angle'); geometric bound 2*atan(Lx/Lz) = {geom_parker:.2f} deg]")
    dp_parker_cache = {}
    for rs_r in [0.0, 0.003, 0.006, 0.020]:
        crit = None
        w70 = 0.0
        aff_p = 1.0 if rs_r == 0 else 0.0
        for th_sh in [46, 50, 55, 60, 70, 80, 90]:
            bg_v = 1.0 / np.tan(np.deg2rad(0.5 * th_sh))
            VA_v = 2.3e6 * (np.sin(np.deg2rad(0.5 * th_sh)) / np.sin(np.deg2rad(35.0)))
            ckey = (aff_p, th_sh)
            if ckey not in dp_parker_cache:
                dp_parker_cache[ckey] = DeltaPrimeTable(bg=bg_v, alpha_ff=aff_p, n_b=0.3, beta_e_ref=0.5, tau_T=1.0, n_k=16, n_th=13)
            res = run_periodic_box_onset(20e6, 50e6, 10e6, 1000.0, 1e8, VA_v, bg_v,
                                         rho_s_phys=rs_r * 10e6, alpha_ff=aff_p,
                                         beta_e_ref=0.5, include_drifts=(rs_r > 0),
                                         m_max=2, n_max=1, t_max=3400.0, dt=35.0,
                                         dp_table=dp_parker_cache[ckey])
            ds = res['markers']['D3_sheet']
            c_v = ds['C_10_11'] if ds else 0.0
            wr_v = ds['w11_over_w10'] if ds else 0.0
            if th_sh == 70:
                w70 = wr_v
            if crit is None and c_v >= 1.0 and wr_v >= 0.15:
                crit = th_sh
        print(f"    rho_s/a0={rs_r:.3f}: theta_sh_crit = {str(crit)+' deg' if crit else '>90 deg':>8s}, w11/w10(70 deg) = {w70:.2f}")
        if rs_r == 0.0:
            assert crit == 50 and w70 > 1.0
        if rs_r >= 0.006:
            assert crit is None and w70 < 0.08

    # ------------------------------------------------------------------
    # BLOCK 4: Benchmark & 3D Extension of Huang et al. (2017/2019) + S_c
    # ------------------------------------------------------------------
    print("\n[BLOCK 4] Benchmark & 3D Two-Fluid/Drift Extension of Huang et al. (2017/2019)")
    dp_h1 = DeltaPrimeTable(bg=1.0, alpha_ff=0.0, n_b=0.3, tau_T=1.0)
    h17_res = {}
    for cname, rs, de, nkz, dr, unif in [
        ("2D MHD (Huang17)", 0.0,  0.0,   1,  False, True),
        ("3D SC +drift",     3e-3, 0.0,  11,  True,  False),
        ("3D CLS +drift",    3e-3, 6e-4, 11,  True,  False),
    ]:
        print(f"  [{cname}]")
        rows = {}
        for S_L in [3e4, 1e5, 1e6, 1e7, 1e8, 1e9]:
            res = run_3d_dynamical_onset(
                S_L=S_L, rho_s_L=rs, d_e_L=de, bg=1.0, a0=1.0 / np.pi, tau_t=np.log(2.0),
                thinning_mode='sp_exp', vx_prime=1.0, Lz_L=2.0, eps_noise=1e-7,
                include_drifts=dr, uniform_profiles=unif, dp_table=dp_h1,
                t_max=9.0, dt=0.05, n_kx=42, n_kz=nkz, stop_at_disruption=True
            )
            d1, d3, d2 = res['onsets']['D1_layer'], res['onsets']['D3_outflow'], res['onsets']['D2_chirikov']
            rows[S_L] = d1
            s2 = f"{d2['t']:.2f}" if d2 else "None"
            print(f"    S_L={S_L:7.1e}: t_d={d1['t']:5.2f}, a_d={d1['a']:.5f} ({d1['a']*np.sqrt(S_L):5.2f} a_SP), kx={d1['kx']:5.1f}, th={d1['theta_deg']:4.1f}d, t_out={d3['t']:5.2f}, t_C={s2}")
        h17_res[cname] = rows

    # Assert key Huang17 + SC + CLS trends
    assert h17_res["2D MHD (Huang17)"][1e9]['a'] * np.sqrt(1e9) > 3.0  # Disrupts well before SP at high S_L
    assert h17_res["3D SC +drift"][1e9]['a'] > 6.0 * h17_res["2D MHD (Huang17)"][1e9]['a']  # >6x thicker
    assert abs(h17_res["3D CLS +drift"][1e9]['a'] - h17_res["3D CLS +drift"][1e7]['a']) / h17_res["3D CLS +drift"][1e9]['a'] < 0.02  # S_L-invariant CLS!
    assert h17_res["3D SC +drift"][1e9]['theta_deg'] < 2.0  # No stray oblique root!

    # Critical Lundquist threshold S_c reduction
    print("  [Critical Lundquist Threshold S_c(rho_s/L, eps=1e-7) Reduction]")
    sc_bounds = {}
    for lbl, rs in [("2D MHD", 0.0), ("2D SC (rho=3e-3)", 3e-3), ("2D SC (rho=1e-2)", 1e-2)]:
        status = []
        first_yes = None
        for S_L in [2e3, 4e3, 7e3, 1e4, 1.5e4, 3e4]:
            r = run_3d_dynamical_onset(S_L=S_L, rho_s_L=rs, bg=1.0, a0=1.0 / np.pi, tau_t=np.log(2.0),
                                       thinning_mode='sp_exp', vx_prime=1.0, eps_noise=1e-7,
                                       include_drifts=False, uniform_profiles=(rs == 0), dp_table=dp_h1,
                                       t_max=9.5, dt=0.05, n_kx=45, n_kz=1, stop_at_disruption=True)
            ok = r['onsets']['D1_layer'] is not None
            if ok and first_yes is None:
                first_yes = S_L
            status.append(f"{S_L:.1e}:{'YES' if ok else 'NO'}")
        sc_bounds[lbl] = first_yes
        print(f"    {lbl:18s}: {', '.join(status)}")
    assert sc_bounds["2D SC (rho=1e-2)"] < sc_bounds["2D SC (rho=3e-3)"] < sc_bounds["2D MHD"]

    # ------------------------------------------------------------------
    # BLOCK 5: Benchmark vs Stanier et al. (2019, arXiv:1906.04867)
    # ------------------------------------------------------------------
    print("\n[BLOCK 5] Stanier et al. (2019) t*Omega_ci=70: Global 4-Field Braginskii PDE with Spitzer D(y)")
    g0_sp = None
    g35_ratio = None
    g0_eff_oci = None
    for th_d in [0.0, 20.0, 35.0, 50.0]:
        th = np.deg2rad(th_d)
        dp_ex = compute_delta_prime_exact(0.674, th, 0.6, alpha_ff=1.0, beta_e_ref=0.08, tau_T=0.67)
        lp = local_resonant_params_vec(0.674, th, 0.6, 0.214, alpha_ff=1.0, beta_e_ref=0.08, delta_T=2.3, tau_T=0.67)
        w_nd = solve_master_layer_vec(dp_ex, float(lp['omega_Ap']), 1.0 / 240.0, float(lp['rho_s_loc']), 0.197, 0.0, 0.0)
        d_T = np.sqrt(max(abs(float(lp['w_sTe'])), 1e-6) / (240.0 * max(float(lp['omega_Ap']) ** 2 * float(lp['rho_s_loc']) ** 2, 1e-12)))
        dp_c = float(connor_hastie_zocco_delta_crit_vec(float(lp['hat_beta_T']), float(lp['rho_s_loc']), d_T, tau_T=0.67))
        w_4f = solve_global_pde(0.674, th, 240.0, 0.214, 0.197, 0.6, alpha_ff=1.0, beta_e_ref=0.08,
                                delta_T=2.3, tau_T=0.67, include_drifts=True, four_field=True, spitzer_D=True, N=130)
        if g0_sp is None:
            g0_sp = w_4f.imag
            g0_eff_oci = w_4f.imag / 0.802 - 0.006
        if abs(th_d - 35.0) < 0.1:
            g35_ratio = w_4f.imag / g0_sp
        dp_rat = dp_ex / dp_c if dp_c > 1e-9 else np.inf
        print(f"  th={th_d:4.1f}d: DP/DPc={dp_rat:6.1f} | g_BL(noDr)={w_nd.imag:.5f} | g_4f_Spitz={w_4f.imag:.5f} ({w_4f.imag/g0_sp:.3f}x), g_eff/Oci={w_4f.imag/0.802 - 0.006:.4f}, w_r/Oci={w_4f.real/0.802:+.4f}")
    assert 0.045 <= g0_eff_oci <= 0.060  # Matches Stanier 2019 PIC g_eff/Oci ~ 0.05!
    assert g35_ratio < 0.52  # >2x suppression at 35 deg (vs 0.83x in asymptotic BL theory)!

    # ------------------------------------------------------------------
    # BLOCK 6: 5-Decade Asymptotic Dynamic-Thinning Scaling Laws
    # ------------------------------------------------------------------
    print("\n[BLOCK 6] Asymptotic Dynamic-Thinning Scaling Laws (SC & CLS, eps=1e-12, vx'=0)")
    # 6A: SC vs S_L
    S_sc = [1e6, 1e7, 1e8, 1e9, 1e10]
    a_sc, k_sc, lam_sc, rat_sc = [], [], [], []
    for S_L in S_sc:
        r = run_3d_dynamical_onset(S_L=S_L, rho_s_L=1e-2, d_e_L=0.0, bg=1.0, a0=0.3, tau_t=1.0,
                                   thinning_mode='exp', vx_prime=0.0, eps_noise=1e-12,
                                   include_drifts=False, uniform_profiles=True, dp_table=dp_h1,
                                   t_max=9.0, dt=0.03, n_kx=60, n_kz=1, stop_at_disruption=True)
        d1 = r['onsets']['D1_layer']
        B0_e = 1e-12 * np.sqrt(2.0 * np.log(1.5) * d1['kx'] / np.pi)
        Lam_f = 2.0 * np.log(d1['w'] / (2.0 * np.sqrt(B0_e * d1['a'] / d1['kx'])))
        a_th = (2.0 / np.pi) ** (1.0 / 3.0) * (1.0 / (2.0 * Lam_f)) ** 0.5 * (1e-2 ** (1.0 / 3.0)) * (S_L ** (-1.0 / 6.0))
        a_sc.append(d1['a']); k_sc.append(d1['kx']); lam_sc.append(Lam_f); rat_sc.append(d1['a'] / a_th)
    p_aS, _ = fit_pl(S_sc, np.array(a_sc) * np.sqrt(lam_sc))
    p_kS, _ = fit_pl(S_sc, k_sc)
    print(f"  SC vs S_L (1e6..1e10): a_d*sqrt(Lam) ~ S_L^({p_aS:+.4f}) [-0.1667], k_d ~ S_L^({p_kS:+.4f}) [0.0000], a_d/a_th(1e10)={rat_sc[-1]:.3f}")
    assert abs(p_aS + 1.0 / 6.0) < 0.02 and abs(p_kS) < 0.08 and abs(rat_sc[-1] - 1.0) < 0.05

    # 6B: SC vs rho_s
    rs_l = [1e-3, 3e-3, 1e-2, 3e-2]
    a_rs, k_rs, lam_rs = [], [], []
    for rs in rs_l:
        r = run_3d_dynamical_onset(S_L=1e9, rho_s_L=rs, d_e_L=0.0, bg=1.0, a0=0.3, tau_t=1.0,
                                   thinning_mode='exp', vx_prime=0.0, eps_noise=1e-12,
                                   include_drifts=False, uniform_profiles=True, dp_table=dp_h1,
                                   t_max=9.0, dt=0.03, n_kx=60, n_kz=1, stop_at_disruption=True)
        d1 = r['onsets']['D1_layer']
        B0_e = 1e-12 * np.sqrt(2.0 * np.log(1.5) * d1['kx'] / np.pi)
        Lam_f = 2.0 * np.log(d1['w'] / (2.0 * np.sqrt(B0_e * d1['a'] / d1['kx'])))
        a_rs.append(d1['a']); k_rs.append(d1['kx']); lam_rs.append(Lam_f)
    p_ars, _ = fit_pl(rs_l, np.array(a_rs) * np.sqrt(lam_rs))
    p_krs, _ = fit_pl(rs_l, k_rs)
    print(f"  SC vs rho_s (1e-3..3e-2): a_d*sqrt(Lam) ~ rho_s^({p_ars:+.4f}) [+0.3333], k_d ~ rho_s^({p_krs:+.4f}) [-0.3333]")
    assert abs(p_ars - 1.0 / 3.0) < 0.02 and abs(p_krs + 1.0 / 3.0) < 0.04

    # 6C: SC vs tau_t
    tt_l = [0.25, 0.5, 1.0, 2.0, 4.0]
    a_tt, k_tt, lam_tt = [], [], []
    for tt in tt_l:
        r = run_3d_dynamical_onset(S_L=1e9, rho_s_L=1e-2, d_e_L=0.0, bg=1.0, a0=0.3, tau_t=tt,
                                   thinning_mode='exp', vx_prime=0.0, eps_noise=1e-12,
                                   include_drifts=False, uniform_profiles=True, dp_table=dp_h1,
                                   t_max=9.0 * tt, dt=0.03 * tt, n_kx=60, n_kz=1, stop_at_disruption=True)
        d1 = r['onsets']['D1_layer']
        B0_e = 1e-12 * np.sqrt(2.0 * np.log(1.5) * d1['kx'] / np.pi)
        Lam_f = 2.0 * np.log(d1['w'] / (2.0 * np.sqrt(B0_e * d1['a'] / d1['kx'])))
        a_tt.append(d1['a']); k_tt.append(d1['kx']); lam_tt.append(Lam_f)
    p_att, _ = fit_pl(tt_l, np.array(a_tt) * np.sqrt(lam_tt))
    p_ktt, _ = fit_pl(tt_l, k_tt)
    print(f"  SC vs tau_t (0.25..4.0): a_d*sqrt(Lam) ~ tau_t^({p_att:+.4f}) [+0.5000], k_d ~ tau_t^({p_ktt:+.4f}) [-0.6667]")
    assert abs(p_att - 0.5) < 0.02

    # 6D: CLS vs d_e
    de_l = [1e-4, 3e-4, 1e-3, 3e-3]
    a_de, k_de, lam_de, rat_de = [], [], [], []
    for de in de_l:
        r = run_3d_dynamical_onset(S_L=1e12, rho_s_L=1e-2, d_e_L=de, bg=1.0, a0=0.3, tau_t=1.0,
                                   thinning_mode='exp', vx_prime=0.0, eps_noise=1e-12,
                                   include_drifts=False, uniform_profiles=True, dp_table=dp_h1,
                                   t_max=9.0, dt=0.03, n_kx=60, n_kz=1, stop_at_disruption=True)
        d1 = r['onsets']['D1_layer']
        B0_e = 1e-12 * np.sqrt(2.0 * np.log(1.5) * d1['kx'] / np.pi)
        Lam_f = 2.0 * np.log(d1['w'] / (2.0 * np.sqrt(B0_e * d1['a'] / d1['kx'])))
        a_th = (2.0 / np.pi) ** (1.0 / 3.0) * (1.0 / (3.0 * Lam_f)) ** (1.0 / 3.0) * (1e-2 * de) ** (1.0 / 3.0)
        a_de.append(d1['a']); k_de.append(d1['kx']); lam_de.append(Lam_f); rat_de.append(d1['a'] / a_th)
    p_ade, _ = fit_pl(de_l, np.array(a_de) * (np.array(lam_de) ** (1.0 / 3.0)))
    print(f"  CLS vs d_e (1e-4..3e-3): a_d*Lam^(1/3) ~ d_e^({p_ade:+.4f}) [+0.3333], a_d/a_th(1e-4)={rat_de[0]:.3f}")
    assert 0.25 <= p_ade <= 0.36 and 0.85 <= rat_de[0] <= 1.05

    # 6E: Literature Reduction (LB17 / MSC17 / BL18), Amplification-Factor & Prefactor Isolation, and Algebraic Thinning
    print("  [6E: Literature Reduction (LB17/MSC17/BL18), Seed-Noise Lambda_f & Prefactor Isolation, Algebraic Thinning]")
    # Algebraic check of base-scaling reduction and exact (2/pi), S_L, d_e cancellations in k_roll(a_d)
    S_t, rs_t, de_t, tt_t, Lam_t = 3.7e9, 4.3e-3, 1.9e-4, 1.7, 16.4
    # CLS: Loureiro & Boldyrev (2017, arXiv:1707.05899) Eqs. (7)-(8), (14) with constant tau = tau_t
    a_lb17 = (tt_t * rs_t * de_t) ** (1.0 / 3.0)
    k_lb17 = (de_t ** (2.0 / 3.0)) * (rs_t ** (1.0 / 3.0)) / (a_lb17 ** 2)
    a_cls_full = (2.0 / np.pi) ** (1.0 / 3.0) * (tt_t / (3.0 * Lam_t)) ** (1.0 / 3.0) * (rs_t * de_t) ** (1.0 / 3.0)
    k_cls_roll = (2.0 / np.pi) ** (2.0 / 3.0) * (de_t ** (2.0 / 3.0)) * (rs_t ** (1.0 / 3.0)) / (a_cls_full ** 2)
    assert abs(k_lb17 - (tt_t ** (-2.0 / 3.0)) * (rs_t ** (-1.0 / 3.0))) / k_lb17 < 1e-14
    assert abs((a_cls_full / a_lb17) - (2.0 / np.pi) ** (1.0 / 3.0) * (3.0 * Lam_t) ** (-1.0 / 3.0)) < 1e-14
    assert abs((k_cls_roll / k_lb17) - (3.0 * Lam_t) ** (2.0 / 3.0)) / ((3.0 * Lam_t) ** (2.0 / 3.0)) < 1e-14
    # SC: Mallet et al. (2017, arXiv:1707.05907) App. A Eqs. (A3)-(A8) & Bhat & Loureiro (2018) Sec. 6 Eq. (6.1)
    a_msc17 = (tt_t ** 0.5) * (S_t ** (-1.0 / 6.0)) * (rs_t ** (1.0 / 3.0))
    k_msc17 = (S_t ** (-2.0 / 9.0)) * (rs_t ** (1.0 / 9.0)) * (a_msc17 ** (-4.0 / 3.0))
    a_sc_full = (2.0 / np.pi) ** (1.0 / 3.0) * (tt_t / (2.0 * Lam_t)) ** 0.5 * (S_t ** (-1.0 / 6.0)) * (rs_t ** (1.0 / 3.0))
    k_sc_roll = (2.0 / np.pi) ** (4.0 / 9.0) * (S_t ** (-2.0 / 9.0)) * (rs_t ** (1.0 / 9.0)) * (a_sc_full ** (-4.0 / 3.0))
    assert abs(k_msc17 - (tt_t ** (-2.0 / 3.0)) * (rs_t ** (-1.0 / 3.0))) / k_msc17 < 1e-14
    assert abs((a_sc_full / a_msc17) - (2.0 / np.pi) ** (1.0 / 3.0) * (2.0 * Lam_t) ** (-0.5)) < 1e-14
    assert abs((k_sc_roll / k_msc17) - (2.0 * Lam_t) ** (2.0 / 3.0)) / ((2.0 * Lam_t) ** (2.0 / 3.0)) < 1e-14
    print("    Algebraic reduction check (LB17 Eqs. 7-8,14 & MSC17 App. A; exact (2/pi), S_L, d_e cancellations): PASSED (<1e-14)")

    # Seed-noise Lambda_f & prefactor isolation across 9 decades of eps in SC & CLS
    eps_scan = [1e-9, 1e-12, 1e-15, 1e-18]
    lams_sc, ads_sc, rats_sc_th, rats_sc_msc = [], [], [], []
    a_msc_ref = (1e10 ** (-1.0 / 6.0)) * (1e-2 ** (1.0 / 3.0))
    for ep in eps_scan:
        r = run_3d_dynamical_onset(S_L=1e10, rho_s_L=1e-2, d_e_L=0.0, bg=1.0, a0=0.3, tau_t=1.0,
                                   thinning_mode='exp', vx_prime=0.0, eps_noise=ep,
                                   include_drifts=False, uniform_profiles=True, dp_table=dp_h1,
                                   t_max=9.0, dt=0.025, n_kx=60, n_kz=1, stop_at_disruption=True)
        d1 = r['onsets']['D1_layer']
        B0_e = ep * np.sqrt(2.0 * np.log(1.5) * d1['kx'] / np.pi)
        Lam = 2.0 * np.log(d1['w'] / (2.0 * np.sqrt(B0_e * d1['a'] / d1['kx'])))
        a_th = (2.0 / np.pi) ** (1.0 / 3.0) * (1.0 / (2.0 * Lam)) ** 0.5 * a_msc_ref
        lams_sc.append(Lam); ads_sc.append(d1['a'])
        rats_sc_th.append(d1['a'] / a_th); rats_sc_msc.append(d1['a'] / a_msc_ref)
    p_lam_sc, _ = fit_pl(lams_sc, ads_sc)
    print(f"    SC  eps=1e-9..1e-18 (Lam={lams_sc[0]:.2f}..{lams_sc[-1]:.2f}): a_d ~ Lam^({p_lam_sc:+.4f}) [-0.5000], a_d/a_th={rats_sc_th[0]:.3f}..{rats_sc_th[-1]:.3f}, a_d/a_MSC17={rats_sc_msc[0]:.3f}..{rats_sc_msc[-1]:.3f}")
    assert abs(p_lam_sc + 0.5) < 0.03 and all(abs(x - 1.0) < 0.04 for x in rats_sc_th)

    lams_cl, ads_cl, rats_cl_th, rats_cl_lb = [], [], [], []
    a_lb_ref = (1e-2 * 1e-4) ** (1.0 / 3.0)
    for ep in eps_scan:
        r = run_3d_dynamical_onset(S_L=1e12, rho_s_L=1e-2, d_e_L=1e-4, bg=1.0, a0=0.3, tau_t=1.0,
                                   thinning_mode='exp', vx_prime=0.0, eps_noise=ep,
                                   include_drifts=False, uniform_profiles=True, dp_table=dp_h1,
                                   t_max=9.0, dt=0.025, n_kx=60, n_kz=1, stop_at_disruption=True)
        d1 = r['onsets']['D1_layer']
        B0_e = ep * np.sqrt(2.0 * np.log(1.5) * d1['kx'] / np.pi)
        Lam = 2.0 * np.log(d1['w'] / (2.0 * np.sqrt(B0_e * d1['a'] / d1['kx'])))
        a_th = (2.0 / np.pi) ** (1.0 / 3.0) * (1.0 / (3.0 * Lam)) ** (1.0 / 3.0) * a_lb_ref
        lams_cl.append(Lam); ads_cl.append(d1['a'])
        rats_cl_th.append(d1['a'] / a_th); rats_cl_lb.append(d1['a'] / a_lb_ref)
    p_lam_cl, _ = fit_pl(lams_cl, ads_cl)
    print(f"    CLS eps=1e-9..1e-18 (Lam={lams_cl[0]:.2f}..{lams_cl[-1]:.2f}): a_d ~ Lam^({p_lam_cl:+.4f}) [-0.3333], a_d/a_th={rats_cl_th[0]:.3f}..{rats_cl_th[-1]:.3f}, a_d/a_LB17={rats_cl_lb[0]:.3f}..{rats_cl_lb[-1]:.3f}")
    assert abs(p_lam_cl + 1.0 / 3.0) < 0.05 and all(0.88 <= x <= 1.02 for x in rats_cl_th)

    # Algebraic thinning a(t) = a0*(1 + t/(n*tau_t))^(-n), n = 2, in SC and CLS
    S_alg = [1e7, 1e8, 1e9, 1e10]
    a_asc, l_asc, r_asc = [], [], []
    for S_L in S_alg:
        r = run_3d_dynamical_onset(S_L=S_L, rho_s_L=1e-2, d_e_L=0.0, bg=1.0, a0=0.3, tau_t=1.0,
                                   thinning_mode='alg', n_alg=2.0, vx_prime=0.0, eps_noise=1e-12,
                                   include_drifts=False, uniform_profiles=True, dp_table=dp_h1,
                                   t_max=45.0, dt=0.10, n_kx=60, n_kz=1, stop_at_disruption=True)
        d1 = r['onsets']['D1_layer']
        B0_e = 1e-12 * np.sqrt(2.0 * np.log(1.5) * d1['kx'] / np.pi)
        Lam = 2.0 * np.log(d1['w'] / (2.0 * np.sqrt(B0_e * d1['a'] / d1['kx'])))
        a_th = ((2.0 / np.pi) ** (2.0 / 3.0) * (2.0 / (5.0 * Lam)) * (0.3 ** 0.5) * (S_L ** (-1.0 / 3.0)) * (1e-2 ** (2.0 / 3.0))) ** 0.4
        a_asc.append(d1['a']); l_asc.append(Lam); r_asc.append(d1['a'] / a_th)
    p_alg_sc, _ = fit_pl(S_alg, np.array(a_asc) * (np.array(l_asc) ** 0.4))
    print(f"    SC  alg(n=2, S_L=1e7..1e10): a_d*Lam^(2/5) ~ S_L^({p_alg_sc:+.4f}) [-0.1333], a_d/a_alg_th={r_asc[0]:.3f}..{r_asc[-1]:.3f}")
    assert abs(p_alg_sc + 2.0 / 15.0) < 0.015 and abs(r_asc[-1] - 1.0) < 0.03

    de_alg = [3e-5, 1e-4, 3e-4, 1e-3]
    a_acl, l_acl, r_acl = [], [], []
    for de in de_alg:
        r = run_3d_dynamical_onset(S_L=1e12, rho_s_L=1e-2, d_e_L=de, bg=1.0, a0=0.3, tau_t=1.0,
                                   thinning_mode='alg', n_alg=2.0, vx_prime=0.0, eps_noise=1e-12,
                                   include_drifts=False, uniform_profiles=True, dp_table=dp_h1,
                                   t_max=45.0, dt=0.10, n_kx=60, n_kz=1, stop_at_disruption=True)
        d1 = r['onsets']['D1_layer']
        B0_e = 1e-12 * np.sqrt(2.0 * np.log(1.5) * d1['kx'] / np.pi)
        Lam = 2.0 * np.log(d1['w'] / (2.0 * np.sqrt(B0_e * d1['a'] / d1['kx'])))
        a_th = ((2.0 / np.pi) * (2.0 / (7.0 * Lam)) * (0.3 ** 0.5) * 1e-2 * de) ** (2.0 / 7.0)
        a_acl.append(d1['a']); l_acl.append(Lam); r_acl.append(d1['a'] / a_th)
    p_alg_cl, _ = fit_pl(de_alg, np.array(a_acl) * (np.array(l_acl) ** (2.0 / 7.0)))
    print(f"    CLS alg(n=2, d_e=3e-5..1e-3): a_d*Lam^(2/7) ~ d_e^({p_alg_cl:+.4f}) [+0.2857], a_d/a_alg_th={r_acl[0]:.3f}..{r_acl[-1]:.3f}")
    assert abs(p_alg_cl - 2.0 / 7.0) < 0.03 and 0.90 <= r_acl[0] <= 1.03

    # Compact-Lz Chirikov delay from outflow rotation + drift
    tC_vals = {}
    for vx in [0.0, 1.0]:
        for dr in [False, True]:
            r = run_3d_dynamical_onset(S_L=1e7, rho_s_L=5e-3, bg=1.0, a0=0.25, tau_t=1.0,
                                       thinning_mode='exp', vx_prime=vx, Lz_L=0.25, eps_noise=1e-7,
                                       include_drifts=dr, dp_table=dp_h1, t_max=6.5, dt=0.04,
                                       n_kx=40, n_kz=13, stop_at_disruption=True)
            tC_vals[(vx, dr)] = r['onsets']['D2_chirikov']['t']
            print(f"  Compact-Lz(0.25) vx'={vx:.0f}, drift={str(dr):5s}: t_D1={r['onsets']['D1_layer']['t']:.2f}, t_Chirikov={r['onsets']['D2_chirikov']['t']:.2f}")
    assert tC_vals[(0.0, False)] < tC_vals[(0.0, True)] < tC_vals[(1.0, True)]
    assert tC_vals[(0.0, False)] < tC_vals[(1.0, False)] < tC_vals[(1.0, True)]

    # ------------------------------------------------------------------
    # BLOCK 7: Chiral Oblique Mode Selection & Diamagnetic Handedness Reversal
    # ------------------------------------------------------------------
    print("\n[BLOCK 7] Chiral Oblique Mode Selection & Diamagnetic Handedness Reversal (A_p != 0)")
    # 7A: Low-beta mixed asymmetric sheet (alpha_ff=0.5, beta_e0=0.08): pure diamagnetic chirality flip!
    chiral_flip = {}
    for A_p in [0.0, 0.3, 0.6]:
        u0 = 0.5 * A_p
        Bz0 = np.sqrt(1.0 + 0.5 * (1.0 - u0**2) - (0.5 * 0.08 * 2.0) * A_p * u0)
        th0_deg = float(np.rad2deg(np.arctan(-u0 / Bz0)))
        dp_m = DeltaPrimeTable(bg=1.0, alpha_ff=0.5, n_b=0.5, beta_e_ref=0.08, tau_T=1.0, A_p=A_p)
        for dr in [False, True]:
            r = run_3d_dynamical_onset(
                S_L=1e7, rho_s_L=8e-3, bg=1.0, a0=0.25, tau_t=1.0, thinning_mode='exp', vx_prime=0.0,
                Lz_L=2.0, eps_noise=1e-7, alpha_ff=0.5, n_b=0.5, beta_e_ref=0.08, tau_T=1.0, A_p=A_p,
                include_drifts=dr, dp_table=dp_m, t_max=6.5, dt=0.05, n_kx=40, n_kz=23,
                kz_symmetric=False, stop_at_disruption=True
            )
            d1 = r['onsets']['D1_layer']
            chiral_flip[(A_p, dr)] = d1['theta_deg']
            print(f"  Mixed(aff=0.5) A_p={A_p:.1f} (th0={th0_deg:+6.2f}d), drift={str(dr):5s}: t_d={d1['t']:.2f}, a_d={d1['a']:.5f}, th_d={d1['theta_deg']:+6.2f}d, w_r/g={d1['omega_r']/max(d1['gamma'],1e-12):+.2f}")
    assert chiral_flip[(0.6, False)] > +8.0 and chiral_flip[(0.6, True)] < -8.0  # >20 deg chiral reversal!

    # 7B: High-beta Harris+ramp with and without outflow rotation (A_p=0.5, 0.7)
    for A_p in [0.5, 0.7]:
        u0 = 0.5 * 0.5 * A_p
        Bz0 = np.sqrt(1.0 - (0.5 * 0.5 * 2.0) * A_p * u0)
        th0_deg = float(np.rad2deg(np.arctan(-u0 / Bz0)))
        dp_a = DeltaPrimeTable(bg=1.0, alpha_ff=0.0, n_b=0.5, tau_T=1.0, A_p=A_p)
        for vx in [0.0, 1.0]:
            r = run_3d_dynamical_onset(
                S_L=1e7, rho_s_L=5e-3, bg=1.0, a0=0.25, tau_t=1.0, thinning_mode='exp', vx_prime=vx,
                Lz_L=2.0, eps_noise=1e-7, alpha_ff=0.0, n_b=0.5, tau_T=1.0, A_p=A_p,
                include_drifts=True, dp_table=dp_a, t_max=6.5, dt=0.05, n_kx=40, n_kz=21,
                kz_symmetric=False, stop_at_disruption=True
            )
            d1 = r['onsets']['D1_layer']
            print(f"  Harris+ramp A_p={A_p:.1f} (th0={th0_deg:+6.2f}d), vx'={vx:.0f}: t_d={d1['t']:.2f}, a_d={d1['a']:.5f}, th_d={d1['theta_deg']:+6.2f}d, w_r/g={d1['omega_r']/max(d1['gamma'],1e-12):+.2f}")
            assert d1['theta_deg'] < -6.0

    # ------------------------------------------------------------------
    # BLOCK 8: Direct Time-Dependent 3-Field Thinning PDE (Zero WKB!)
    # ------------------------------------------------------------------
    print("\n[BLOCK 8] Direct Time-Dependent 3-Field Thinning PDE vs WKB Characteristic Integral")
    td_cases = [
        ("1. Parallel MHD collapse",        dict(kx0=4.0, kz=0.0,  S_L=1e5, rho_s_L=0.0,  d_e_L=0.0, bg=2.0, a0=0.10, tau_t=6.0, vx_prime=0.0, t_end=10.0, include_drifts=False, A_p=0.0)),
        ("2. Oblique SC+drift (vx'=0)",     dict(kx0=4.0, kz=0.6,  S_L=1e5, rho_s_L=8e-3, d_e_L=0.0, bg=2.0, a0=0.10, tau_t=6.0, vx_prime=0.0, t_end=10.0, include_drifts=True,  A_p=0.0)),
        ("3. Oblique SC+drift + ROTATION",  dict(kx0=6.5, kz=0.6,  S_L=1e5, rho_s_L=8e-3, d_e_L=0.0, bg=2.0, a0=0.10, tau_t=6.0, vx_prime=0.1, t_end=8.0,  include_drifts=True,  A_p=0.0)),
        ("4. Asymmetric chiral drift-null", dict(kx0=4.0, kz=-0.5, S_L=1e5, rho_s_L=8e-3, d_e_L=0.0, bg=2.0, a0=0.10, tau_t=6.0, vx_prime=0.0, t_end=10.0, include_drifts=True,  A_p=0.5, n_b=0.5)),
    ]
    for label, kw in td_cases:
        res = run_direct_td_pde_characteristic(N_y=120, n_steps_t=150, **kw)
        rel = abs(res['log_By_td'] - res['log_wkb']) / max(abs(res['log_wkb']), 1e-9)
        print(f"  {label:33s}: a({kw['a0']:.2f}->{res['a_end']:.4f}) | TD-PDE ln|By/By0|={res['log_By_td']:.3f} vs WKB={res['log_wkb']:.3f} (rel={rel:.1%})")
        assert rel < 0.15

    elapsed = time.time() - t0
    print("\n" + "=" * 80)
    print(f"ALL 8 VERIFICATION BLOCKS PASSED! Total runtime: {elapsed:.2f} s")
    print("=" * 80)


if __name__ == '__main__':
    main()
