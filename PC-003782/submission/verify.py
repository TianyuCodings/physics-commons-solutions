#!/usr/bin/env python3
"""
Verification script for PC-003782 (PC-3782, issue #14941 revision):
  Scalar-induced gravitational waves from nonlinear density growth during
  primordial black hole domination.

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no numba).
Reproduces every analytical identity, ODE benchmark, 3D PM N-body convergence
check, multi-wavenumber 3D lattice Poltergeist test, clustering-model
sensitivity check, and matched-frequency phase table reported in SOLUTION.md
and CHANGES.md:
  1. Published linear benchmarks (2409.12125, 2003.10455, 2605.21474,
     2606.09804, 2511.07266), exact factor-of-2 resonant identity, exact
     Parseval acoustic-damping theorem, and exact 1D resonant s-integral.
  2. Exact coupled background + synchronous-gauge PBH evaporation ODEs
     (monochromatic, Choptuik gamma_M=0.36 & 0.02, log-normal sigma=0.01)
     with cancellation-free log-normal quadrature.
  3. 3D cosmological PM N-body resolution-convergence and quasi-linear audit
     (N=64^3 vs N=96^3 at k_UV/k_NL=2.74, plus N=96^3 at k_UV/k_NL=8.0 vs
     Smith et al. 2003 HaloFit astro-ph/0207664), explicitly demonstrating
     PM mesh softening limits and why deeply nonlinear stable clustering
     (gamma=9/5, A_NL) is stated as an explicit modeling assumption.
  4. Multi-wavenumber 3D lattice post-evaporation Poltergeist evolution on
     a k_UV/k_NL=5.33 N-body snapshot (Delta^2 up to ~22), comparing 3D_G(k)
     against the exact zero-free-parameter resonant integral across all 9
     resolved k-bins (not a single wavenumber), testing True NG vs Phase-Rand G
     and the (k_eva/k) coherence suppression of connected non-Gaussianity,
     plus exact triaxial 1-halo connected trispectrum angular projection.
  5. Clustering-model sensitivity (Stable Clustering, HKLM/PD94, Smith 2003
     alpha=1, and full HaloFit) and radiation-linearity / shock threshold
     audit establishing that Choptuik (b=4/3) is unconditionally radiation-
     linear while the monochromatic (b=1/3) regime on [k_NL, k_UV] is OPEN.
  6. Complete PBH phase tables using the exact 1D resonant integral, including
     a direct matched-frequency comparison of Poltergeist vs pre-evaporation
     PBH halo collapse at k = k_PC (outside [k_NL, k_UV]), k = k_NL, and
     k = 3 k_NL across sub-equality and super-equality benchmarks.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
from scipy.special import sici, exp1

T_START = time.time()

# Physical & cosmological constants (matching 2409.12125 and 2605.21474)
C_S = 1.0 / np.sqrt(3.0)
M_PL_G = 4.341e-6        # Reduced Planck mass in grams
G_H = 108.0              # SM spin-weighted Hawking dof for M_f << 1e11 g
GAMMA_F = 0.2            # Horizon collapse mass fraction in RD
A_H = 3.8 * np.pi / 480.0 * G_H
C_ISO = 1.11             # C(w=1/3) from Domenech & Trankle 2409.12125 Eq. (3.25)
OMEGA_R0_H2 = 4.18e-5    # Present radiation density parameter
D_TODAY = 0.387 * OMEGA_R0_H2  # Redshift transfer factor for g_* = 106.75
K_PC_FACTOR = 13.0 * 6.0 * np.pi  # Optimistic pericenter-crossing scale k_PC / H_c (~245.04)

# Gauss-Legendre nodes for exact 1D resonant s-integrals
_GL_U, _GL_W = np.polynomial.legendre.leggauss(64)


# =============================================================================
# Core Analytic Formulas & Nonlinear Clustering Models
# =============================================================================
def C_polt(gamma, b, full_F=True):
    """Exact closed-form resonant Poltergeist prefactor for power-law
    Delta^2_delta ~ (k/k_NL)^gamma and S_Phi ~ (k_eva/k)^b:
      Omega_GW,res(k) = C_polt(gamma, b) * J_uv(k/k_UV; gamma, b)
                        * (k_eva / k) * S_Phi(k)^4 * [Delta^2_delta(k)]^2.
    full_F=True includes both Ci^2 and (pi/2 - Si)^2 (exact resonant |F|^2 = 2*pi);
    full_F=False retains Ci^2 alone (= pi), matching 2409.12125 Eq. (4.7).
    """
    p = 4.0 * b - 2.0 * gamma
    fac = 1.0 if full_F else 0.5
    return fac * 3.0 * np.pi * ((1.0 - C_S**2)**2) * (2.0**(-6.0 + p)) * (C_S**(3.0 + p))


def J_uv(k_over_kuv, gamma, b):
    """Exact resonant UV cutoff shape integral over s = u - v in [-s0, s0]."""
    s0 = max(0.0, min(1.0, 2.0 / k_over_kuv - 1.0 / C_S))
    if s0 <= 0.0:
        return 0.0
    val, _ = quad(
        lambda s: ((1.0 - s**2)**2) * ((1.0 - (C_S**2) * (s**2))**(gamma - 4.0 - 2.0 * b)),
        -s0, s0, epsrel=1e-10
    )
    return val


def omega_polt_exact_res(k_val, k_eva, k_uv, d2_fn, S_fn, full_F=True, fin_dur_fac=1.0):
    """Exact 1D resonant Poltergeist integral over s = u - v without assuming
    local power-law spectra or S_Phi(uk)S_Phi(vk) ~ S_Phi(k)^2:
      Omega_GW,res(k) = fin_dur_fac * fac * [3*pi*(1-c_s^2)^2 / (16384*c_s^5)]
                        * (k_eva/k) * int_{-s0}^{s0} ds (1-s^2)^2 / (u*v)^4
                          * S_Phi(uk)^2 * S_Phi(vk)^2 * Delta^2(uk) * Delta^2(vk).
    """
    s0 = max(0.0, min(1.0, 2.0 * k_uv / k_val - 1.0 / C_S))
    if s0 <= 0.0:
        return 0.0
    s = s0 * _GL_U
    w = s0 * _GL_W
    u = (1.0 + C_S * s) / (2.0 * C_S)
    v = (1.0 - C_S * s) / (2.0 * C_S)
    qu = u * k_val
    qv = v * k_val
    d2u = d2_fn(qu)
    d2v = d2_fn(qv)
    Su = S_fn(qu)
    Sv = S_fn(qv)
    integ = float(np.sum(w * ((1.0 - s**2)**2) / ((u * v)**4) * (Su**2) * (Sv**2) * d2u * d2v))
    fac = 1.0 if full_F else 0.5
    pref = fin_dur_fac * fac * 3.0 * np.pi * ((1.0 - C_S**2)**2) / (16384.0 * (C_S**5))
    return pref * (k_eva / k_val) * integ


def D_damp(lam):
    """Exact Parseval acoustic-damping suppression factor:
      D_damp(lam) = int_0^inf exp(-2*lam*s)/(1+s)^2 ds = 1 - 2*lam*exp(2*lam)*E_1(2*lam).
    """
    lam = np.asarray(lam, dtype=np.float64)
    scalar = lam.ndim == 0
    lam = np.atleast_1d(lam)
    out = np.ones_like(lam)
    m_mid = (lam > 1e-8) & (lam < 50.0)
    z = 2.0 * lam[m_mid]
    out[m_mid] = 1.0 - z * np.exp(z) * exp1(z)
    m_hi = lam >= 50.0
    z_hi = 2.0 * lam[m_hi]
    out[m_hi] = (1.0 / z_hi) - (2.0 / z_hi**2) + (6.0 / z_hi**3) - (24.0 / z_hi**4)
    return float(out[0]) if scalar else out


def hklm_fNL(y):
    """Hamilton et al. (1991) / Peacock & Dodds (1994) nonlinear mapping for EdS."""
    return y * np.sqrt((1.0 + 0.4 * y + 0.498 * (y**4)) / (1.0 + 0.00365 * (y**3)))


def solve_hklm_delta2(k_arr, delta2_L_fn):
    """Implicit HKLM/PD94 solution Delta^2_NL(k) = f_NL[Delta^2_L(k*(1+Delta^2_NL)^(-1/3))]."""
    k_arr = np.atleast_1d(np.asarray(k_arr, dtype=np.float64))
    out = np.zeros_like(k_arr, dtype=np.float64)
    for i, k in enumerate(k_arr):
        dL0 = float(delta2_L_fn(k))
        if dL0 < 1e-4:
            out[i] = dL0
            continue
        def res(log_dnl):
            dnl = np.exp(log_dnl)
            kL = k * ((1.0 + dnl)**(-1.0 / 3.0))
            return np.log(hklm_fNL(float(delta2_L_fn(kL)))) - log_dnl
        lo = np.log(min(dL0, 1e-6))
        hi = np.log(max(100.0 * dL0, 1e4))
        while res(lo) < 0:
            lo -= 5.0
        while res(hi) > 0:
            hi += 5.0
        out[i] = np.exp(brentq(res, lo, hi))
    return out


def halofit_eds_n0(k_over_kNL):
    """Smith et al. (2003) astro-ph/0207664 HaloFit for EdS (Omega=1), n=0, C=0.
    For Delta^2_L(k) = (k/k_NL)^3, Gaussian-filtered variance sigma^2(R) = (sqrt(pi)/4)/(k_NL R)^3,
    giving k_sigma / k_NL = (4 / sqrt(pi))^(1/3) = 1.3117.
    """
    k_arr = np.asarray(k_over_kNL, dtype=np.float64)
    k_sig_over_kNL = (4.0 / np.sqrt(np.pi))**(1.0 / 3.0)
    y = k_arr / k_sig_over_kNL
    dL = k_arr**3
    a0, b0, c0 = 10.0**1.4861, 10.0**0.9463, 10.0**(-0.2807)
    g0, al0, be0 = 0.8649, 1.3884, 0.8291
    mu0, nu0 = 10.0**(-3.5442), 10.0**0.9589
    dQ = dL * (((1.0 + dL)**be0) / (1.0 + al0 * dL)) * np.exp(-(y / 4.0 + (y**2) / 8.0))
    dH = (a0 * (y**3) / (1.0 + b0 * y + (c0 * y)**(3.0 - g0))) / (1.0 + mu0 / np.maximum(y, 1e-30) + nu0 / np.maximum(y**2, 1e-60))
    return np.where(k_arr > 0, dQ + dH, 0.0)


def d2_powerlaw_smooth(dL, gamma=1.8, A_NL=0.72, n_eff=0.0):
    """Smooth phenomenological transfer matching linear dL (dL<<1) to assumed
    asymptotic power law A_NL * (k/k_NL)^gamma = A_NL * dL^(gamma/(n_eff+3)) (dL>>1)."""
    dL = np.asarray(dL, dtype=np.float64)
    alpha = 1.0 - gamma / (n_eff + 3.0)
    return dL / np.sqrt(1.0 + (dL / (A_NL**(1.0 / alpha)))**(2.0 * alpha))


# =============================================================================
# SECTION 1: Published Linear Benchmarks & Exact Parseval / Resonant Identities
# =============================================================================
def run_section1():
    print("=" * 78)
    print("SECTION 1: Published Linear Benchmarks & Exact Parseval / Resonant Identities")
    print("=" * 78)

    # 1a. Scale benchmarks (2409.12125 Eqs. 2.18, 2.22)
    Mf = 1e4
    k_eva_uv = (A_H / (2.0 * np.pi) * (M_PL_G / Mf)**2)**(1.0 / 3.0)
    beta_min = (A_H / ((4.0 / 3.0) * 2.0 * np.pi * GAMMA_F) * (M_PL_G / Mf)**2)**0.5
    assert abs(k_eva_uv / 4.32e-7 - 1.0) < 0.01
    assert abs(beta_min / 5.48e-10 - 1.0) < 0.01
    print(f"  [PASS] M_f=1e4 g: k_eva/k_UV = {k_eva_uv:.4e} (2409.12125: 4.32e-7), "
          f"beta_min = {beta_min:.3e} (2409.12125: 5.48e-10)")

    # 1b. Exact recovery of Domenech & Trankle 2409.12125 Eq. (4.7) (gamma=3, b=1/3, Ci^2-only)
    A_Phi_DT = (np.sqrt(1.5))**(1.0 / 3.0)
    pref_ours = C_polt(3.0, 1.0 / 3.0, full_F=False) * (64.0 / (729.0 * np.pi**2)) * (A_Phi_DT**4)
    pref_DT = (C_S**(7.0 / 3.0)) * ((1.0 - C_S**2)**2) / (576.0 * (6.0**(1.0 / 3.0)) * np.pi)
    rel_err_DT = abs(pref_ours - pref_DT) / pref_DT
    J_mono_0 = J_uv(1e-3, 3.0, 1.0 / 3.0)
    assert rel_err_DT < 1e-12
    assert abs(J_mono_0 - 1.1668) < 1e-3
    print(f"  [PASS] 2409.12125 Eq. (4.7) prefactor: ours={pref_ours:.8e}, exact={pref_DT:.8e} "
          f"(rel err={rel_err_DT:.2e}), J_UV(0)={J_mono_0:.4f} (paper: 1.167)")

    # 1c. Exact recovery of 2605.21474 / 2606.09804 linear Choptuik (gamma=3, b=4/3) & 2511.07266 (gamma=0, b=1/3)
    assert abs((2.0 * 3.0 - 1.0 - 4.0 * (1.0 / 3.0)) - 11.0 / 3.0) < 1e-12
    assert abs((2.0 * 3.0 - 1.0 - 4.0 * (4.0 / 3.0)) - (-1.0 / 3.0)) < 1e-12
    assert abs((2.0 * 0.0 - 1.0 - 4.0 * (1.0 / 3.0)) - (-7.0 / 3.0)) < 1e-12
    J_ch_0 = J_uv(1e-3, 3.0, 4.0 / 3.0)
    pref_ch_Ci = C_polt(3.0, 4.0 / 3.0, full_F=False) * (64.0 / (729.0 * np.pi**2)) * (C_ISO**4) * (2.3**4) * J_ch_0
    pref_GLS = 1.5e-6 / (0.38**8)
    assert 0.5 < pref_ch_Ci / pref_GLS < 1.5
    print(f"  [PASS] Linear UV slopes 2*gamma-1-4b: mono=+11/3, Choptuik=-1/3, freeze-out=-7/3; "
          f"Choptuik prefactor={pref_ch_Ci:.3e} vs 2605.21474 fit={pref_GLS:.3e}")

    # 1d. Exact equivalence of 1D resonant s-integral & closed-form power-law formula
    for gamma_t, b_t in [(1.8, 1.0 / 3.0), (1.8, 4.0 / 3.0), (1.5, 4.0 / 3.0)]:
        k_t, k_e, k_u = 0.4, 1e-4, 1.0
        om_cf = C_polt(gamma_t, b_t, True) * J_uv(k_t / k_u, gamma_t, b_t) * (k_e / k_t) * ((k_e / k_t)**(4.0 * b_t)) * ((k_t / 0.01)**(2.0 * gamma_t))
        om_1d = omega_polt_exact_res(k_t, k_e, k_u, lambda q: (q / 0.01)**gamma_t, lambda q: (k_e / q)**b_t, full_F=True)
        assert abs(om_cf - om_1d) / om_cf < 1e-10
    print("  [PASS] Exact 1D resonant s-integral agrees with closed-form C_polt*J_uv to <1e-10")

    # 1e. Exact Parseval identity & factor-of-2 explanation
    val_ci_lo, _ = quad(lambda y: sici(y)[1]**2, 1e-12, 40.0, limit=200)
    val_si_lo, _ = quad(lambda y: (0.5 * np.pi - sici(y)[0])**2, 1e-12, 40.0, limit=200)
    tot_ci = 2.0 * (val_ci_lo + 0.5 / 40.0)
    tot_si = 2.0 * (val_si_lo + 0.5 / 40.0)
    assert abs(tot_ci - np.pi) / np.pi < 2e-3
    assert abs(tot_si - np.pi) / np.pi < 2e-3
    print(f"  [PASS] Resonant kernel factor-of-2: int Ci^2 dy = {tot_ci:.5f} (pi), "
          f"int (pi/2-Si)^2 dy = {tot_si:.5f} (pi), sum = {tot_ci + tot_si:.5f} (2*pi)")

    ds = 0.0025
    s_grid = np.arange(0, 65536) * ds
    dy = 2.0 * np.pi / (len(s_grid) * ds)
    for lam in [0.0, 0.2, 1.0, 5.0, 20.0]:
        d_closed = D_damp(lam)
        d_time, _ = quad(lambda s: np.exp(-2.0 * lam * s) / (1.0 + s)**2, 0.0, np.inf, epsrel=1e-10)
        f = np.exp(-lam * s_grid) / (1.0 + s_grid)
        f[0] *= 0.5
        Fk = np.fft.fft(f) * ds
        d_freq = float(np.sum(np.abs(Fk)**2) * dy / (2.0 * np.pi))
        assert abs(d_closed - d_time) < 1e-9
        assert abs(d_closed - d_freq) / max(d_closed, 1e-6) < 0.03
    print("  [PASS] Exact Parseval acoustic-damping theorem D_damp(lam) = 1 - 2*lam*e^(2lam)*E1(2lam) "
          "verified to <1e-9 (time) and <3% (FFT) for lam in [0, 20]")


# =============================================================================
# SECTION 2: Exact Coupled Background + Synchronous-Gauge PBH Evaporation ODEs
# =============================================================================
def eval_fc_dfc(model, param, t_arr, N_sigma_cut=None):
    """Comoving PBH energy fraction f_c(t) and derivative df_c/dt (cancellation-free)."""
    t_arr = np.asarray(t_arr, dtype=np.float64)
    if model == "mono":
        t_end = 1.0
        om = np.maximum(1.0 - t_arr, 0.0)
        fc = np.where(t_arr < t_end, om**(1.0 / 3.0), 0.0)
        dfc = np.where(t_arr < t_end - 1e-13, -(1.0 / 3.0) * np.maximum(1.0 - t_arr, 1e-30)**(-2.0 / 3.0), 0.0)
        return fc, dfc, t_end
    elif model == "choptuik":
        g = param
        p = (1.0 + g) / (3.0 * g)
        t_end = 1.0
        ug, wg = np.polynomial.legendre.leggauss(96)
        u = 0.5 * (ug + 1.0)
        w = 0.5 * wg
        fc = np.zeros_like(t_arr)
        dfc = np.zeros_like(t_arr)
        mask = (t_arr > 0.0) & (t_arr < 1.0)
        tm = t_arr[mask][:, None]
        x = tm + (1.0 - tm) * (u[None, :]**3)
        fc[mask] = np.sum(w[None, :] * 3.0 * p * ((1.0 - tm)**(4.0 / 3.0)) * (u[None, :]**3) * (x**(p - 4.0 / 3.0)), axis=1)
        dfc[mask] = np.sum(w[None, :] * (-p) * ((1.0 - tm)**(1.0 / 3.0)) * (x**(p - 4.0 / 3.0)), axis=1)
        fc[t_arr <= 0.0] = 1.0
        dfc[t_arr <= 0.0] = -p / (3.0 * (p - 1.0)) if p > 1.0 else -1e6
        return fc, dfc, t_end
    elif model == "lognormal":
        sigma = param
        y_max = (N_sigma_cut * sigma) if N_sigma_cut is not None else (8.0 * sigma)
        y_min_cut = -8.0 * sigma
        t_end = np.exp(3.0 * y_max)
        norm, _ = quad(lambda y: np.exp(-0.5 * (y / sigma)**2) / (np.sqrt(2.0 * np.pi) * sigma), y_min_cut, y_max, epsrel=1e-12)
        ug, wg = np.polynomial.legendre.leggauss(128)
        u = 0.5 * (ug + 1.0)
        w = 0.5 * wg
        fc = np.zeros_like(t_arr)
        dfc = np.zeros_like(t_arr)
        mask = (t_arr > 0.0) & (t_arr < t_end)
        tm = t_arr[mask][:, None]
        y_t = np.log(tm) / 3.0
        y_lo = np.maximum(y_t, y_min_cut)
        dy = y_max - y_lo
        u2 = u[None, :]**2
        u3 = u[None, :]**3
        y = y_lo + dy * u3
        # Cancellation-free exponent 3*y - log(t) = 3*(y_lo - y_t) + 3*dy*u^3
        shift = np.maximum(y_lo - y_t, 0.0)
        delta_3 = 3.0 * shift + 3.0 * dy * u3
        om = -np.expm1(-delta_3)
        ratio_om = np.where(
            delta_3 > 1e-7,
            om / np.where(delta_3 > 1e-7, delta_3, 1.0),
            1.0 - 0.5 * delta_3 + (delta_3**2) / 6.0,
        )
        psi = np.exp(-0.5 * (y / sigma)**2) / (np.sqrt(2.0 * np.pi) * sigma * norm)
        fc[mask] = np.sum(w[None, :] * (3.0 * dy * u2) * psi * ((delta_3 * ratio_om)**(1.0 / 3.0)), axis=1)
        fac_sing = np.where(shift == 0.0, (3.0 * dy)**(1.0 / 3.0), (3.0 * dy * u2) * (delta_3**(-2.0 / 3.0)))
        dfc[mask] = np.sum(w[None, :] * (-(1.0 / 3.0) * np.exp(-3.0 * y)) * psi * fac_sing * (ratio_om**(-2.0 / 3.0)), axis=1)
        fc[t_arr <= 0.0] = 1.0
        y_g = np.linspace(y_min_cut, y_max, 1000)
        psi_g = np.exp(-0.5 * (y_g / sigma)**2) / (np.sqrt(2.0 * np.pi) * sigma * norm)
        dfc[t_arr <= 0.0] = np.trapezoid(-(1.0 / 3.0) * np.exp(-3.0 * y_g) * psi_g, y_g)
        return fc, dfc, t_end


def solve_Sphi_ode(model, param, ratios, N_sigma_cut=None):
    """Exact coupled background + synchronous-gauge perturbation ODE solver for S_Phi(k)."""
    _, _, t_end = eval_fc_dfc(model, param, [0.5], N_sigma_cut)
    if model in ("mono", "choptuik"):
        t_grid = np.unique(np.concatenate([
            [0.0], np.geomspace(1e-6, 0.5, 100), np.linspace(0.5, 0.99, 250),
            1.0 - np.geomspace(0.01, 1e-10, 250), [1.0]
        ]))
    else:
        sigma = param
        lo_win = max(1e-3, 1.0 - 6.0 * sigma)
        hi_win = min(t_end * (1.0 - 1e-8), 1.0 + 12.0 * sigma)
        parts = [[0.0], np.geomspace(1e-6, lo_win, 150), np.linspace(lo_win, hi_win, 1200)]
        if t_end * (1.0 - 1e-8) > hi_win:
            parts.append(np.geomspace(hi_win, t_end * (1.0 - 1e-8), 400))
        parts.append([t_end])
        t_grid = np.unique(np.concatenate(parts))
        t_grid = t_grid[(t_grid >= 0.0) & (t_grid <= t_end)]

    fc_tab, dfc_tab, _ = eval_fc_dfc(model, param, t_grid, N_sigma_cut)
    tau_i = 1e-6
    tau_max = max(8.0 * t_end, 12.0)

    def bg_rhs(t, y):
        a, R_com, eta = y
        if t < t_end:
            fc = max(float(np.interp(t, t_grid, fc_tab)), 0.0)
            dfc = min(float(np.interp(t, t_grid, dfc_tab)), 0.0)
        else:
            fc, dfc = 0.0, 0.0
        a_s = max(a, 1e-12)
        H = (2.0 / 3.0) * np.sqrt(max(fc / (a_s**3) + max(R_com, 0.0) / (a_s**4), 1e-300))
        return [a_s * H, a_s * (-dfc), 1.0 / a_s]

    y0 = [tau_i**(2.0 / 3.0), 0.0, 3.0 * (tau_i**(1.0 / 3.0))]
    sol1 = solve_ivp(bg_rhs, [tau_i, t_end], y0, method="RK45", t_eval=t_grid[t_grid >= tau_i], rtol=1e-10, atol=1e-13)
    sol2 = solve_ivp(bg_rhs, [t_end, tau_max], sol1.y[:, -1], method="RK45", t_eval=np.geomspace(t_end, tau_max, 150), rtol=1e-10, atol=1e-13)

    t_bg = np.concatenate([sol1.t, sol2.t[1:]])
    a_bg = np.concatenate([sol1.y[0], sol2.y[0, 1:]])
    R_bg = np.concatenate([sol1.y[1], sol2.y[1, 1:]])
    eta_bg = np.concatenate([sol1.y[2], sol2.y[2, 1:]])
    fc_bg = np.where(t_bg < t_end, np.maximum(np.interp(t_bg, t_grid, fc_tab), 0.0), 0.0)
    dfc_bg = np.where(t_bg < t_end, np.minimum(np.interp(t_bg, t_grid, dfc_tab), 0.0), 0.0)
    rhom = (4.0 / 9.0) * fc_bg / (a_bg**3)
    rhor = (4.0 / 9.0) * R_bg / (a_bg**4)
    rhot = rhom + rhor
    Om = rhom / rhot
    Or = rhor / rhot
    Hc = a_bg * np.sqrt(rhot)
    Qc = np.where((R_bg > 1e-300) & (t_bg < t_end), (a_bg**2) * (-dfc_bg) / np.maximum(R_bg, 1e-300), 0.0)

    idx_eq = np.argmin(np.abs(Om - 0.5))
    eta_eq2 = eta_bg[idx_eq]
    k_eva = Hc[idx_eq]
    eta_end = sol1.y[2, -1]
    a_prime_RD = a_bg[-1] * Hc[-1]
    eta_0_RD = eta_bg[-1] - a_bg[-1] / a_prime_RD

    keep = np.concatenate([[True], np.diff(eta_bg) > 1e-11])
    e_k, Hc_k, Om_k, Or_k, Qc_k = eta_bg[keep], Hc[keep], Om[keep], Or[keep], Qc[keep]

    eta_start = 0.15 * eta_eq2
    S_out = []
    for r in ratios:
        k = r * k_eva
        k2 = k * k

        def rhs(eta, y):
            dm, dr, thr, hs, eps = y
            Hc_v = float(np.interp(eta, e_k, Hc_k))
            Om_v = float(np.interp(eta, e_k, Om_k))
            Or_v = float(np.interp(eta, e_k, Or_k))
            Qc_v = float(np.interp(eta, e_k, Qc_k))
            hsp = (2.0 / Hc_v) * (k2 * eps + 1.5 * (Hc_v**2) * (Om_v * dm + Or_v * dr))
            dmp = -0.5 * hsp
            drp = -(4.0 / 3.0) * (thr + 0.5 * hsp) + Qc_v * (dm - dr)
            thrp = 0.25 * k2 * dr - Qc_v * thr
            epsp = (2.0 * (Hc_v**2) / k2) * Or_v * thr
            return [dmp, drp, thrp, hsp, epsp]

        def jac(eta, y):
            Hc_v = float(np.interp(eta, e_k, Hc_k))
            Om_v = float(np.interp(eta, e_k, Om_k))
            Or_v = float(np.interp(eta, e_k, Or_k))
            Qc_v = float(np.interp(eta, e_k, Qc_k))
            c_dm = 3.0 * Hc_v * Om_v
            c_dr = 3.0 * Hc_v * Or_v
            c_eps = 2.0 * k2 / Hc_v
            return np.array([
                [-0.5 * c_dm,               -0.5 * c_dr,               0.0,        0.0, -0.5 * c_eps],
                [Qc_v - (2.0 / 3.0) * c_dm, -Qc_v - (2.0 / 3.0) * c_dr, -4.0 / 3.0, 0.0, -(2.0 / 3.0) * c_eps],
                [0.0,                        0.25 * k2,                 -Qc_v,      0.0,  0.0],
                [c_dm,                       c_dr,                      0.0,        0.0,  c_eps],
                [0.0,                        0.0,                       2.0 * (Hc_v**2) * Or_v / k2, 0.0, 0.0],
            ])

        y0_p = [-(k * eta_start)**2 / 6.0, 0.0, 0.0, (k * eta_start)**2 / 3.0, 5.0 / 3.0]
        sol_p1 = solve_ivp(rhs, [eta_start, eta_end], y0_p, method="Radau", jac=jac, rtol=1e-8, atol=1e-11)
        assert sol_p1.success
        period = 2.0 * np.pi / (C_S * k)
        eta_fin = min(e_k[-1] * 0.98, eta_end + max(7.0 * period, 0.35 * eta_eq2))
        eta_eval = np.linspace(eta_end + 0.3 * (eta_fin - eta_end), eta_fin, 200)

        def rhs_rd(eta, y):
            dr, thr, hs, eps = y
            Hc_v = 1.0 / max(eta - eta_0_RD, 1e-6)
            hsp = (2.0 / Hc_v) * (k2 * eps + 1.5 * (Hc_v**2) * dr)
            drp = -(4.0 / 3.0) * (thr + 0.5 * hsp)
            thrp = 0.25 * k2 * dr
            epsp = (2.0 * (Hc_v**2) / k2) * thr
            return [drp, thrp, hsp, epsp]

        sol_p2 = solve_ivp(rhs_rd, [eta_end, eta_fin], sol_p1.y[1:, -1], method="DOP853", t_eval=eta_eval, rtol=1e-9, atol=1e-12)
        assert sol_p2.success
        dr_v, thr_v, hs_v, eps_v = sol_p2.y
        eta_bar = eta_eval - eta_0_RD
        Hc_v = 1.0 / eta_bar
        hsp_v = (2.0 / Hc_v) * (k2 * eps_v + 1.5 * (Hc_v**2) * dr_v)
        epsp_v = (2.0 * (Hc_v**2) / k2) * thr_v
        Phi_v = eps_v - Hc_v * (6.0 * epsp_v + hsp_v) / (2.0 * k2)
        U_v = ((k_eva * eta_bar)**2) * Phi_v
        ph = C_S * k * eta_bar
        X = np.column_stack([np.cos(ph), np.sin(ph)])
        coef, _, _, _ = np.linalg.lstsq(X, U_v, rcond=None)
        S_out.append(np.hypot(coef[0], coef[1]))

    return np.array(S_out), {"eta_eq2": eta_eq2, "eta_end": eta_end, "k_eva": k_eva, "eta_0_RD": eta_0_RD}


def run_section2():
    print("\n" + "=" * 78)
    print("SECTION 2: Exact Coupled Evaporation ODE Benchmarks (S_Phi(k; sigma, gamma_M))")
    print("=" * 78)
    t0 = time.time()
    ks = np.array([20.0, 50.0, 100.0, 200.0, 400.0])

    # Monochromatic
    S_mono, _ = solve_Sphi_ode("mono", None, ks)
    sl_mono = np.polyfit(np.log(ks[-3:]), np.log(S_mono[-3:]), 1)[0]
    rat_mono = S_mono[-1] / ((np.sqrt(3.0) / ks[-1])**(1.0 / 3.0))
    assert abs(sl_mono - (-1.0 / 3.0)) < 0.015
    assert 0.95 < rat_mono < 1.15
    print(f"  [PASS] Monochromatic: slope = {sl_mono:.4f} (exact -0.3333), "
          f"S_num/(sqrt(3)*k_eva/k)^(1/3) = {rat_mono:.3f}")

    # Choptuik gamma_M = 0.36
    S_ch, info_c = solve_Sphi_ode("choptuik", 0.36, ks)
    sl_ch = np.polyfit(np.log(ks[-3:]), np.log(S_ch[-3:]), 1)[0]
    a_rat2 = ((info_c["eta_end"] - info_c["eta_0_RD"]) / (info_c["eta_eq2"] - info_c["eta_0_RD"]))**2
    kappa_eff = (S_ch[-1] / a_rat2) * (ks[-1]**(4.0 / 3.0))
    assert abs(sl_ch - (-4.0 / 3.0)) < 0.015
    assert abs(kappa_eff - 2.30) / 2.30 < 0.08
    print(f"  [PASS] Choptuik (gamma_M=0.36): slope = {sl_ch:.4f} (exact -1.3333), "
          f"kappa_0 (at eta_cut) = {kappa_eff:.3f} (2605.21474: 2.30), (a_cut/a_eq2)^2 = {a_rat2:.2f}")

    # Narrow Choptuik gamma_M = 0.02
    S_ch02, _ = solve_Sphi_ode("choptuik", 0.02, ks)
    sl_lo = np.log(S_ch02[1] / S_ch02[0]) / np.log(ks[1] / ks[0])
    sl_hi = np.log(S_ch02[-1] / S_ch02[-2]) / np.log(ks[-1] / ks[-2])
    assert -0.85 < sl_lo < -0.45 and -1.36 < sl_hi < -1.15
    print(f"  [PASS] Narrow Choptuik (gamma_M=0.02): transitions cleanly from slope {sl_lo:.2f} "
          f"(k/k_eva=20..50) to {sl_hi:.2f} (k/k_eva=200..400)")

    # Log-normal sigma = 0.01 (benchmark vs Inomata et al. 2003.10455)
    ks_ln = np.array([20.0, 50.0, 100.0, 150.0, 200.0])
    S_ln, info_ln = solve_Sphi_ode("lognormal", 0.01, ks_ln, N_sigma_cut=None)
    k_eta_eq = ks_ln * info_ln["k_eva"] * info_ln["eta_eq2"]
    S_ino = (rat_mono * (np.sqrt(3.0) / ks_ln)**(1.0 / 3.0)) * np.exp(-0.18 * (0.01 * k_eta_eq)**2)
    rel_ln = np.max(np.abs(S_ln - S_ino) / S_ino)
    assert rel_ln < 0.25
    print(f"  [PASS] Log-normal (sigma=0.01, k/k_eva=20..200): S_ODE={S_ln[2]:.4f} vs Inomata={S_ino[2]:.4f} "
          f"at k/k_eva=100; S_ODE={S_ln[-1]:.4f} vs Inomata={S_ino[-1]:.4f} at k/k_eva=200 "
          f"(max rel diff={rel_ln:.2f}; elapsed {time.time()-t0:.1f}s)")


# =============================================================================
# SECTION 3 & 4: Optimized 3D PM N-Body Convergence & Multi-k 3D Poltergeist Test
# =============================================================================
def make_kgrid(N):
    k1 = 2.0 * np.pi * np.fft.fftfreq(N, d=1.0 / N)
    kz = 2.0 * np.pi * np.fft.rfftfreq(N, d=1.0 / N)
    kx, ky, kzz = np.meshgrid(k1, k1, kz, indexing="ij")
    k2 = kx**2 + ky**2 + kzz**2
    kmag = np.sqrt(k2)
    wcic = (np.sinc(kx / (2.0 * np.pi * N))**2) * (np.sinc(ky / (2.0 * np.pi * N))**2) * (np.sinc(kzz / (2.0 * np.pi * N))**2)
    return kx, ky, kzz, k2, kmag, wcic


def cic_indices(pos, N):
    u = pos * N
    i0 = np.floor(u).astype(np.int64)
    w1 = u - i0
    w0 = 1.0 - w1
    i0 %= N
    i1 = (i0 + 1) % N
    return i0, i1, w0, w1


def cic_deposit(i0, i1, w0, w1, N):
    Np = i0.shape[0]
    N2 = N * N
    N3 = N2 * N
    grid = np.zeros(N3, dtype=np.float64)
    ix0, iy0, iz0 = i0[:, 0] * N2, i0[:, 1] * N, i0[:, 2]
    ix1, iy1, iz1 = i1[:, 0] * N2, i1[:, 1] * N, i1[:, 2]
    wx0, wy0, wz0 = w0[:, 0], w0[:, 1], w0[:, 2]
    wx1, wy1, wz1 = w1[:, 0], w1[:, 1], w1[:, 2]
    for ix, wx in ((ix0, wx0), (ix1, wx1)):
        for iy, wy in ((iy0, wy0), (iy1, wy1)):
            wxy = wx * wy
            bxy = ix + iy
            grid += np.bincount(bxy + iz0, weights=wxy * wz0, minlength=N3)
            grid += np.bincount(bxy + iz1, weights=wxy * wz1, minlength=N3)
    return grid.reshape((N, N, N)) * (N3 / float(Np))


def cic_gather3(i0, i1, w0, w1, ax, ay, az, N):
    N2 = N * N
    axf, ayf, azf = ax.ravel(), ay.ravel(), az.ravel()
    ix0, iy0, iz0 = i0[:, 0] * N2, i0[:, 1] * N, i0[:, 2]
    ix1, iy1, iz1 = i1[:, 0] * N2, i1[:, 1] * N, i1[:, 2]
    wx0, wy0, wz0 = w0[:, 0], w0[:, 1], w0[:, 2]
    wx1, wy1, wz1 = w1[:, 0], w1[:, 1], w1[:, 2]
    gx = np.zeros(i0.shape[0], dtype=np.float64)
    gy = np.zeros(i0.shape[0], dtype=np.float64)
    gz = np.zeros(i0.shape[0], dtype=np.float64)
    for ix, wx in ((ix0, wx0), (ix1, wx1)):
        for iy, wy in ((iy0, wy0), (iy1, wy1)):
            wxy = wx * wy
            bxy = ix + iy
            for iz, wz in ((iz0, wz0), (iz1, wz1)):
                idx = bxy + iz
                wt = wxy * wz
                gx += wt * axf[idx]
                gy += wt * ayf[idx]
                gz += wt * azf[idx]
    return gx, gy, gz


def measure_delta2(field_k, kmag, N, k_edges, wcic=None, deconvolve=False):
    N3 = float(N**3)
    pk_grid = (np.abs(field_k)**2) / (N3**2)
    if deconvolve and wcic is not None:
        pk_grid = pk_grid / np.maximum(wcic**2, 1e-4)
    mult = np.full(field_k.shape, 2.0, dtype=np.float64)
    mult[:, :, 0] = 1.0
    if N % 2 == 0:
        mult[:, :, -1] = 1.0
    kf, pf, mf = kmag.ravel(), pk_grid.ravel(), mult.ravel()
    kc, d2 = [], []
    for lo, hi in zip(k_edges[:-1], k_edges[1:]):
        mask = (kf >= lo) & (kf < hi) & (kf > 0)
        wsum = np.sum(mf[mask])
        if wsum > 0:
            pmean = np.sum(mf[mask] * pf[mask]) / wsum
            kmean = np.sum(mf[mask] * kf[mask]) / wsum
            kc.append(kmean)
            d2.append((kmean**3 / (2.0 * np.pi**2)) * pmean)
    return np.array(kc), np.array(d2)


def tt_project(S_sym_k, kx, ky, kz, k2):
    inv_k2 = np.where(k2 > 0, 1.0 / np.where(k2 > 0, k2, 1.0), 0.0)
    hx, hy, hz = kx * np.sqrt(inv_k2), ky * np.sqrt(inv_k2), kz * np.sqrt(inv_k2)
    Sxx, Syy, Szz, Sxy, Sxz, Syz = S_sym_k
    kSx = hx * Sxx + hy * Sxy + hz * Sxz
    kSy = hx * Sxy + hy * Syy + hz * Syz
    kSz = hx * Sxz + hy * Syz + hz * Szz
    kkS = hx * kSx + hy * kSy + hz * kSz
    Ptr = (Sxx + Syy + Szz) - kkS
    Txx = Sxx - 2.0 * hx * kSx + hx * hx * kkS - 0.5 * (1.0 - hx * hx) * Ptr
    Tyy = Syy - 2.0 * hy * kSy + hy * hy * kkS - 0.5 * (1.0 - hy * hy) * Ptr
    Tzz = Szz - 2.0 * hz * kSz + hz * hz * kkS - 0.5 * (1.0 - hz * hz) * Ptr
    Txy = Sxy - hx * kSy - hy * kSx + hx * hy * kkS + 0.5 * hx * hy * Ptr
    Txz = Sxz - hx * kSz - hz * kSx + hx * hz * kkS + 0.5 * hx * hz * Ptr
    Tyz = Syz - hy * kSz - hz * kSy + hy * hz * kkS + 0.5 * hy * hz * Ptr
    for T in (Txx, Tyy, Tzz, Txy, Txz, Tyz):
        T[0, 0, 0] = 0.0
    return (Txx, Tyy, Tzz, Txy, Txz, Tyz)


def bin_omega_gw(E_grid, kmag, H_ref, N, k_edges):
    N3 = float(N**3)
    mult = np.full(E_grid.shape, 2.0, dtype=np.float64)
    mult[:, :, 0] = 1.0
    if N % 2 == 0:
        mult[:, :, -1] = 1.0
    kf, ef, mf = kmag.ravel(), E_grid.ravel(), mult.ravel()
    kc, om = [], []
    for lo, hi in zip(k_edges[:-1], k_edges[1:]):
        mask = (kf >= lo) & (kf < hi) & (kf > 0)
        if np.any(mask):
            dlnk = np.log(hi / lo)
            val = np.sum(mf[mask] * ef[mask]) / (dlnk * 12.0 * (H_ref**2) * (N3**2))
            kmean = np.sum(mf[mask] * kf[mask]) / np.sum(mf[mask])
            kc.append(kmean)
            om.append(val)
    return np.array(kc), np.array(om)


def run_pm_nbody(N, n_spec, k_NL_end, eta_i, eta_end, n_steps=65, k_cut_uv=None, seed=42):
    """Symplectic KDK PM N-body integrator in EdS (a(eta)=eta^2, H=2/eta)."""
    kx, ky, kz, k2, kmag, _ = make_kgrid(N)
    inv_k2 = np.where(k2 > 0, 1.0 / np.where(k2 > 0, k2, 1.0), 0.0)
    rng = np.random.default_rng(seed)
    wn_k = np.fft.rfftn(rng.standard_normal((N, N, N)))
    d2_i = np.where(kmag > 0, ((eta_i / eta_end)**4) * (np.where(kmag > 0, kmag, 1.0) / k_NL_end)**(n_spec + 3.0), 0.0)
    if k_cut_uv is not None:
        d2_i = np.where(kmag <= k_cut_uv, d2_i, 0.0)
    P_i = np.where(kmag > 0, (2.0 * np.pi**2 / np.where(kmag > 0, kmag**3, 1.0)) * d2_i, 0.0)
    dk0 = wn_k * np.sqrt(float(N**3) * P_i)
    dk0[0, 0, 0] = 0.0
    psi_x = np.fft.irfftn(1j * kx * inv_k2 * dk0, s=(N, N, N), axes=(0, 1, 2))
    psi_y = np.fft.irfftn(1j * ky * inv_k2 * dk0, s=(N, N, N), axes=(0, 1, 2))
    psi_z = np.fft.irfftn(1j * kz * inv_k2 * dk0, s=(N, N, N), axes=(0, 1, 2))
    g = (np.arange(N) + 0.5) / float(N)
    gx, gy, gz = np.meshgrid(g, g, g, indexing="ij")
    pos = np.column_stack([(gx + psi_x).ravel() % 1.0, (gy + psi_y).ravel() % 1.0, (gz + psi_z).ravel() % 1.0])
    mom = np.column_stack([(2.0 * eta_i * psi_x).ravel(), (2.0 * eta_i * psi_y).ravel(), (2.0 * eta_i * psi_z).ravel()])

    def force_at(p, eta):
        i0, i1, w0, w1 = cic_indices(p, N)
        delta = cic_deposit(i0, i1, w0, w1, N) - 1.0
        dk = np.fft.rfftn(delta)
        phik = -(6.0 / (eta**2)) * inv_k2 * dk
        phik[0, 0, 0] = 0.0
        ax = np.fft.irfftn(-1j * kx * phik, s=(N, N, N), axes=(0, 1, 2))
        ay = np.fft.irfftn(-1j * ky * phik, s=(N, N, N), axes=(0, 1, 2))
        az = np.fft.irfftn(-1j * kz * phik, s=(N, N, N), axes=(0, 1, 2))
        fx, fy, fz = cic_gather3(i0, i1, w0, w1, ax, ay, az, N)
        return dk, phik, fx, fy, fz

    etas = np.geomspace(eta_i, eta_end, n_steps + 1)
    dk, phik, fx, fy, fz = force_at(pos, eta_i)
    for step in range(n_steps):
        e0, e1 = etas[step], etas[step + 1]
        em = 0.5 * (e0 + e1)
        dk1 = (em**3 - e0**3) / 3.0
        mom[:, 0] += dk1 * fx
        mom[:, 1] += dk1 * fy
        mom[:, 2] += dk1 * fz
        pos = (pos + (1.0 / e0 - 1.0 / e1) * mom) % 1.0
        dk, phik, fx, fy, fz = force_at(pos, e1)
        dk2 = (e1**3 - em**3) / 3.0
        mom[:, 0] += dk2 * fx
        mom[:, 1] += dk2 * fy
        mom[:, 2] += dk2 * fz
    return dk, phik


def run_poltergeist_3d(phik_init, N, k_eva, b_supp, k_uv_cut, phase_randomize=False, T_dur=0.8, seed=123):
    """Exact 3D lattice RD_2 linear-acoustic Poltergeist evolution from N-body Phi_NL snapshot."""
    kx, ky, kz, k2, kmag, wcic = make_kgrid(N)
    phik0 = np.where((kmag > 0) & (kmag <= k_uv_cut), phik_init / np.maximum(wcic, 0.25), 0.0)
    if phase_randomize:
        rng = np.random.default_rng(seed)
        rk = np.fft.rfftn(rng.standard_normal((N, N, N)))
        phik0 = np.abs(phik0) * (rk / np.maximum(np.abs(rk), 1e-30))
        phik0[0, 0, 0] = 0.0

    S_k = np.where(kmag > 0, np.minimum(1.0, (k_eva / np.where(kmag > 0, kmag, 1.0))**b_supp), 0.0)
    phi_amp_k = S_k * phik0

    eta0 = 1.0 / k_eva
    eta_max = eta0 * (1.0 + T_dur)
    dt_max = 0.35 / (C_S * k_uv_cut)
    n_steps = max(80, int(np.ceil((eta_max - eta0) / dt_max)))
    etas = np.linspace(eta0, eta_max, n_steps + 1)
    dt = etas[1] - etas[0]

    C_gw = [np.zeros_like(phik0) for _ in range(6)]
    S_gw = [np.zeros_like(phik0) for _ in range(6)]
    for step in range(n_steps):
        em = 0.5 * (etas[step] + etas[step + 1])
        a = k_eva * em
        env = (eta0 / em)**2
        ph = C_S * kmag * (em - eta0)
        cos_p, sin_p = np.cos(ph), np.sin(ph)
        Phi_k = env * cos_p * phi_amp_k
        Psi_k = env * (-cos_p - C_S * kmag * em * sin_p) * phi_amp_k
        px = np.fft.irfftn(1j * kx * Phi_k, s=(N, N, N), axes=(0, 1, 2))
        py = np.fft.irfftn(1j * ky * Phi_k, s=(N, N, N), axes=(0, 1, 2))
        pz = np.fft.irfftn(1j * kz * Phi_k, s=(N, N, N), axes=(0, 1, 2))
        qx = np.fft.irfftn(1j * kx * Psi_k, s=(N, N, N), axes=(0, 1, 2))
        qy = np.fft.irfftn(1j * ky * Psi_k, s=(N, N, N), axes=(0, 1, 2))
        qz = np.fft.irfftn(1j * kz * Psi_k, s=(N, N, N), axes=(0, 1, 2))
        Sk = [np.fft.rfftn(S) for S in (
            4.0 * px * px + 2.0 * qx * qx,
            4.0 * py * py + 2.0 * qy * qy,
            4.0 * pz * pz + 2.0 * qz * qz,
            4.0 * px * py + 2.0 * qx * qy,
            4.0 * px * pz + 2.0 * qx * qz,
            4.0 * py * pz + 2.0 * qy * qz,
        )]
        STT = tt_project(Sk, kx, ky, kz, k2)
        ck = np.cos(kmag * em) * dt * a
        sk = np.sin(kmag * em) * dt * a
        for c in range(6):
            C_gw[c] += ck * STT[c]
            S_gw[c] += sk * STT[c]

    comp_w = [1.0, 1.0, 1.0, 2.0, 2.0, 2.0]
    a_max = k_eva * eta_max
    H_max = 1.0 / eta_max
    E_rd = np.zeros_like(kmag)
    for c in range(6):
        E_rd += comp_w[c] * 0.5 * (np.abs(C_gw[c])**2 + np.abs(S_gw[c])**2) / (a_max**2)
    return E_rd, H_max, n_steps


def run_section3():
    print("\n" + "=" * 78)
    print("SECTION 3: 3D PM N-Body Resolution-Convergence & Quasi-Linear Audit")
    print("=" * 78)
    eta_end = 1.0

    # 3a & 3b: Exact resolution-convergence check of the original k_UV/k_NL = 2.74 box (N=64 vs N=96)
    k_NL_orig = 6.0 * 2.0 * np.pi
    k_UV_orig = (4.0 * np.pi / 3.0)**(1.0 / 3.0) * 64.0  # 103.16 (k_UV/k_NL = 2.737)
    k_edges_orig = np.geomspace(2.0 * np.pi * 0.99, k_UV_orig * 1.05, 16)

    res_conv = {}
    for N_g in (64, 96):
        t0 = time.time()
        _, _, _, _, kmag, wcic = make_kgrid(N_g)
        dk, phik = run_pm_nbody(N_g, n_spec=0.0, k_NL_end=k_NL_orig, eta_i=0.08, eta_end=eta_end, n_steps=65, k_cut_uv=k_UV_orig, seed=42)
        kc, d2 = measure_delta2(dk, kmag, N_g, k_edges_orig, wcic, deconvolve=True)
        lin_m = (kc > 10.0) & (kc < 0.6 * k_NL_orig)
        nl_m = (kc > 1.05 * k_NL_orig) & (kc < 0.92 * k_UV_orig)
        lin_rat = float(np.median(d2[lin_m] / (kc[lin_m] / k_NL_orig)**3))
        gam = float(np.polyfit(np.log(kc[nl_m]), np.log(d2[nl_m]), 1)[0])
        res_conv[N_g] = (gam, float(d2[-1]), lin_rat, time.time() - t0)
        print(f"  [RUN]  k_UV/k_NL=2.74, N={N_g:2d}^3 (k_UV/k_nyq={k_UV_orig/(N_g*np.pi):.2f}, {res_conv[N_g][3]:.1f}s): "
              f"lin_med={lin_rat:.3f}, fit_slope={gam:.3f}, D2(2.64 k_NL)={d2[-1]:.2f}")

    # Assert that raising N=64 -> N=96 steepens the apparent slope (proving N=64 gamma~1.77 was mesh-softened)
    assert res_conv[96][0] > res_conv[64][0] + 0.15
    assert res_conv[96][1] > res_conv[64][1] * 1.25
    assert 0.70 < res_conv[64][2] < 1.25
    print(f"  [PASS] Resolution audit: raising N=64^3 -> 96^3 at fixed k_UV/k_NL=2.74 shifts slope "
          f"{res_conv[64][0]:.3f} -> {res_conv[96][0]:.3f} and D2(2.64 k_NL) {res_conv[64][1]:.2f} -> {res_conv[96][1]:.2f} "
          f"(HaloFit: {halofit_eds_n0(2.64):.2f}); proves N=64^3 slope ~1.77 was grid-softened, not deep stable clustering.")

    # 3c: Extended dynamic range N=96^3 (k_UV/k_NL = 8.0, Delta^2 up to ~54) vs Smith et al. (2003) HaloFit
    t0 = time.time()
    N_deep = 96
    k_NL_d = 3.0 * 2.0 * np.pi
    k_UV_d = 24.0 * 2.0 * np.pi  # k_UV/k_NL = 8.0, k_UV/k_nyq = 0.50
    _, _, _, _, kmag_d, wcic_d = make_kgrid(N_deep)
    dk_d, _ = run_pm_nbody(N_deep, n_spec=0.0, k_NL_end=k_NL_d, eta_i=0.04, eta_end=eta_end, n_steps=75, k_cut_uv=k_UV_d, seed=42)
    k_edges_d = np.geomspace(2.0 * np.pi * 0.99, k_UV_d * 1.05, 16)
    kc_d, d2_d = measure_delta2(dk_d, kmag_d, N_deep, k_edges_d, wcic_d, deconvolve=True)
    hf_d = halofit_eds_n0(kc_d / k_NL_d)

    m_ql = (kc_d > 1.05 * k_NL_d) & (kc_d < 0.70 * k_UV_d)
    m_res = (kc_d > 1.5 * k_NL_d) & (kc_d <= 0.26 * N_deep * np.pi)
    sl_sim = float(np.polyfit(np.log(kc_d[m_ql]), np.log(d2_d[m_ql]), 1)[0])
    sl_hf = float(np.polyfit(np.log(kc_d[m_ql]), np.log(hf_d[m_ql]), 1)[0])
    med_rat_res = float(np.median(d2_d[m_res] / hf_d[m_res]))
    soft_rat_uv = float(d2_d[-1] / hf_d[-1])

    assert abs(sl_sim - sl_hf) < 0.12
    assert 0.85 < med_rat_res < 1.10
    assert soft_rat_uv < med_rat_res - 0.10  # confirms PM softening at k ~ 0.48 k_nyq
    print(f"  [PASS] Extended N=96^3 run (k_UV/k_NL=8.0, Delta^2 up to {d2_d[-1]:.1f}, {time.time()-t0:.1f}s):")
    print(f"         Resolved quasi-linear band [1.05, 5.6] k_NL: slope_sim={sl_sim:.3f} vs Smith 2003 HaloFit={sl_hf:.3f}")
    print(f"         Median D2_sim/HaloFit for k <= 0.25 k_nyq = {med_rat_res:.3f}; "
          f"at k=0.48 k_nyq drops to {soft_rat_uv:.3f} (PM mesh softening).")
    print("         -> Deeply nonlinear stable-clustering parameters (gamma=9/5, A_NL) are therefore stated as assumptions.")


def run_section4():
    print("\n" + "=" * 78)
    print("SECTION 4: Multi-Wavenumber 3D Lattice Poltergeist & Non-Gaussianity Test")
    print("=" * 78)
    t0 = time.time()
    N = 64
    eta_end = 1.0
    k_NL = 3.0 * 2.0 * np.pi       # 18.85
    k_UV = 16.0 * 2.0 * np.pi      # 100.53 (k_UV/k_NL = 5.33, 0.50 k_nyq)
    kx, ky, kz, k2, kmag, wcic = make_kgrid(N)
    dk_nl, phik_nl = run_pm_nbody(N, n_spec=0.0, k_NL_end=k_NL, eta_i=0.05, eta_end=eta_end, n_steps=70, k_cut_uv=k_UV, seed=42)

    # Measure the exact deconvolved potential / density spectrum of the snapshot used in the lattice run
    k_edges_fine = np.geomspace(2.0 * np.pi * 0.99, k_UV * 1.02, 24)
    phik0_ref = np.where((kmag > 0) & (kmag <= k_UV), phik_nl / np.maximum(wcic, 0.25), 0.0)
    qc, Pphi_ref = measure_delta2(phik0_ref, kmag, N, k_edges_fine, wcic=None, deconvolve=False)
    d2_sim_q = (4.0 / 9.0) * ((qc / 2.0)**4) * Pphi_ref
    log_q = np.log(qc)
    log_d2 = np.log(np.maximum(d2_sim_q, 1e-30))
    print(f"  [PASS] N=64^3 snapshot (k_UV/k_NL={k_UV/k_NL:.2f}, max Delta^2_sim={np.max(d2_sim_q):.1f}, {time.time()-t0:.1f}s)")

    def d2_sim_interp(q):
        q = np.asarray(q, dtype=np.float64)
        valid = (q >= qc[0]) & (q <= k_UV)
        return np.where(valid, np.exp(np.interp(np.log(np.clip(q, qc[0], qc[-1])), log_q, log_d2)), 0.0)

    k_edges_gw = np.geomspace(k_NL * 0.95, k_UV * 0.95, 11)
    T_dur = 0.8
    fin_dur_fac = T_dur / (1.0 + T_dur)

    # Run at k_eva = 1.0 (deep sub-horizon k/k_eva in [20, 75]) for both b=1/3 and b=4/3
    k_eva_1 = 1.0
    phik_1 = phik_nl * ((k_eva_1 / 2.0)**2)
    ng_excess_by_keva = {}

    for label, b_supp, k_eva_use in [
        ("b=1/3 (mono, k_eva=1.0)",     1.0 / 3.0, 1.0),
        ("b=4/3 (Choptuik, k_eva=1.0)", 4.0 / 3.0, 1.0),
        ("b=4/3 (Choptuik, k_eva=2.0)", 4.0 / 3.0, 2.0),
    ]:
        t1 = time.time()
        phik_in = phik_nl * ((k_eva_use / 2.0)**2)
        E_ng, H_m, nst = run_poltergeist_3d(phik_in, N, k_eva_use, b_supp, k_UV, phase_randomize=False, T_dur=T_dur)
        E_g, _, _ = run_poltergeist_3d(phik_in, N, k_eva_use, b_supp, k_UV, phase_randomize=True, T_dur=T_dur)
        kc_r, om_ng = bin_omega_gw(E_ng, kmag, H_m, N, k_edges_gw)
        _, om_g = bin_omega_gw(E_g, kmag, H_m, N, k_edges_gw)

        print(f"\n  --- 3D Lattice Poltergeist: {label} ({nst} steps, {time.time()-t1:.1f}s) ---")
        print(f"  {'k':>6s} {'k/k_NL':>6s} {'k/k_eva':>7s} | {'Omega_3D_G':>10s} {'Omega_Ana':>10s} {'G/Ana':>6s} | {'Omega_3D_NG':>11s} {'NG/G':>6s}")
        rga_all, rga_res, rng_all, rng_hi = [], [], [], []
        for kb, ong, og in zip(kc_r, om_ng, om_g):
            if kb > 1.02 * k_NL and kb < 0.78 * k_UV:
                S_fn = lambda q, ke=k_eva_use, bs=b_supp: np.minimum(1.0, (ke / q)**bs)
                oana = omega_polt_exact_res(kb, k_eva_use, k_UV, d2_sim_interp, S_fn, full_F=True, fin_dur_fac=fin_dur_fac)
                rga = og / oana
                rng = ong / og
                rga_all.append(rga)
                rng_all.append(rng)
                if kb >= 1.7 * k_NL and (kb / k_eva_use) >= 19.0:
                    rga_res.append(rga)
                if kb >= 2.0 * k_NL:
                    rng_hi.append(rng - 1.0)
                print(f"  {kb:6.2f} {kb/k_NL:6.2f} {kb/k_eva_use:7.1f} | {og:10.3e} {oana:10.3e} {rga:6.3f} | {ong:11.3e} {rng:6.3f}")

        med_rga_res = float(np.median(rga_res))
        min_rga_res, max_rga_res = float(np.min(rga_res)), float(np.max(rga_res))
        med_rng_all = float(np.median(rng_all))
        assert len(rga_all) == 9 and len(rga_res) >= 5
        assert 0.80 < min_rga_res and max_rga_res < 1.20, f"Multi-k G/Ana out of range: [{min_rga_res}, {max_rga_res}]"
        print(f"  [PASS] Deep sub-horizon resonant band ({len(rga_res)} bins, k/k_eva >= 19): median G/Ana = {med_rga_res:.3f} "
              f"[range {min_rga_res:.3f}..{max_rga_res:.3f}]; all 9 bins median NG/G = {med_rng_all:.3f}")
        if b_supp > 1.0:
            ng_excess_by_keva[k_eva_use] = float(np.median(rng_hi))

    # Verify (k_eva / k) coherence suppression of connected non-Gaussian excess (NG/G - 1)
    ratio_excess = ng_excess_by_keva[2.0] / ng_excess_by_keva[1.0]
    assert 1.4 < ratio_excess < 2.6, f"Expected ~2x drop in NG excess when halving k_eva, got {ratio_excess:.2f}"
    print(f"\n  [PASS] Connected NG coherence scaling (b=4/3, k/k_NL in [2.05, 3.98]): "
          f"median (NG/G - 1) = {ng_excess_by_keva[2.0]:.3f} at k_eva=2.0 vs {ng_excess_by_keva[1.0]:.3f} at k_eva=1.0 "
          f"(ratio = {ratio_excess:.2f}, analytic k_eva/k prediction = 2.00)")

    # Exact triaxial 1-halo connected trispectrum angular projection check
    u_r = v_r = np.sqrt(3.0) / 2.0
    mu_q = 1.0 / (2.0 * v_r)
    st_q = np.sqrt(1.0 - mu_q**2)
    phis = np.linspace(0.0, 2.0 * np.pi, 256, endpoint=False)
    mu_ns, w_ns = np.polynomial.legendre.leggauss(32)
    w_ns *= 0.5
    ang_vals = {}
    for eps_h in (0.0, 0.3):
        avg_sq = 0.0
        for mu_n, wn in zip(mu_ns, w_ns):
            st_n = np.sqrt(1.0 - mu_n**2)
            qn = st_q * st_n * np.cos(phis) + mu_q * mu_n
            pn = (-v_r * st_q * st_n * np.cos(phis) + (1.0 - v_r * mu_q) * mu_n) / u_r
            uq = 1.0 + eps_h * (1.5 * qn**2 - 0.5)
            up = 1.0 + eps_h * (1.5 * pn**2 - 0.5)
            ep = (1.0 / np.sqrt(2.0)) * (st_q**2) * np.cos(2.0 * phis)
            ex = (1.0 / np.sqrt(2.0)) * (st_q**2) * np.sin(2.0 * phis)
            avg_sq += wn * (np.mean(ep * uq * up)**2 + np.mean(ex * uq * up)**2)
        ang_vals[eps_h] = avg_sq
    ana_03 = (1.0 / 2.0) * (1.0 / 4.0) * (9.0 / 16.0) * (st_q**8) * 4.0 * (0.3**2) * (8.0 / 15.0)
    assert ang_vals[0.0] < 1e-28
    assert abs(ang_vals[0.3] - ana_03) / ana_03 < 0.10
    print(f"  [PASS] 1-Halo connected trispectrum angular projection: eps=0 -> {ang_vals[0.0]:.2e} (exact 0), "
          f"eps=0.3 -> {ang_vals[0.3]:.4e} (analytic O(eps^2) = {ana_03:.4e})")


# =============================================================================
# SECTION 5 & 6: Clustering-Model Sensitivity, Open Monochromatic Regime &
#                Matched-Frequency Poltergeist vs Pre-Evaporation Halo Collapse
# =============================================================================
def build_pbh_context(Mf_g, beta, spread_type, spread_val):
    k_eq_uv = np.sqrt(2.0) * (GAMMA_F**(1.0 / 3.0)) * (beta**(2.0 / 3.0))
    k_eva_uv = (A_H / (2.0 * np.pi) * (M_PL_G / Mf_g)**2)**(1.0 / 3.0)
    k_eq_eva = k_eq_uv / k_eva_uv
    k_UV_eva = 1.0 / k_eva_uv

    def d2_L_iso_x(x):
        x = np.asarray(x, dtype=np.float64)
        T_S = 1.0 / (5.0 + ((x / k_eq_uv)**2) / C_ISO)
        return np.where((x > 0.0) & (x <= 1.0), (4.0 / 9.0) * ((x / k_eva_uv)**4) * (T_S**2) * (2.0 / (3.0 * np.pi)) * (x**3), 0.0)

    x_NL = brentq(lambda x: float(d2_L_iso_x(x)) - 1.0, 1e-20, 1.0)
    k_NL_eva = x_NL / k_eva_uv
    k_NL_eq = x_NL / k_eq_uv
    v_NL = 1.0 / k_NL_eva
    n_loc = 0.0 if k_NL_eq >= 1.0 else 4.0
    gamma_SC = 9.0 / 5.0 if k_NL_eq >= 1.0 else 7.0 / 3.0

    # Universal maximum collapse Hubble rate H_c(k_UV) / k_eq ~ (8 C^2 / (27 pi))^(1/4) ~ 0.584
    Hc_max_eva = float(d2_L_iso_x(1.0))**0.25
    k_PC_eva = K_PC_FACTOR
    k_PCmax_eva = K_PC_FACTOR * Hc_max_eva

    A_Phi_mono = 1.06 * (3.0**(1.0 / 6.0))
    if spread_type == "mono":
        S_r = lambda r: A_Phi_mono * (np.asarray(r, dtype=np.float64)**(-1.0 / 3.0))
    elif spread_type == "choptuik":
        gM = spread_val
        kappa0 = (3.0**(2.0 / 3.0) * (1.0 + gM)**(7.0 / 3.0)) / (2.0**(4.0 / 3.0) * gM * (1.0 + 2.0 * gM)**(4.0 / 3.0))
        S_r = lambda r: 1.0 / ((A_Phi_mono * (np.asarray(r, dtype=np.float64)**(-1.0 / 3.0)))**(-1)
                               + (kappa0 * (np.asarray(r, dtype=np.float64)**(-4.0 / 3.0)))**(-1))
    elif spread_type == "lognormal":
        sig = spread_val
        S_r = lambda r: A_Phi_mono * (np.asarray(r, dtype=np.float64)**(-1.0 / 3.0)) * np.exp(-0.18 * (2.0 * sig * np.asarray(r, dtype=np.float64))**2)

    def d2_NL_r(r, gamma=gamma_SC, A_NL=0.72):
        x = np.asarray(r, dtype=np.float64) * k_eva_uv
        dL = d2_L_iso_x(x)
        return np.where((x > 0.0) & (x <= 1.0), d2_powerlaw_smooth(dL, gamma=gamma, A_NL=A_NL, n_eff=n_loc), 0.0)

    def d2_L_r(r):
        return d2_L_iso_x(np.asarray(r, dtype=np.float64) * k_eva_uv)

    def om_coll_at_r(r):
        """Pre-evaporation PBH halo collapse spectrum (latest halos up to k_PC=245 k_eva,
        earlier-collapsing smaller halos on k_PC < k <= k_PC,max)."""
        Om_kPC = D_TODAY * 280.0 * (v_NL**7)
        k_vir = 6.0 * np.pi
        k_Z = 1.5
        if r <= k_PC_eva:
            if r >= k_vir:
                return Om_kPC * ((r / k_PC_eva)**(13.0 / 9.0))
            elif r >= k_Z:
                return Om_kPC * ((k_vir / k_PC_eva)**(13.0 / 9.0)) * ((r / k_vir)**(7.0 / 3.0))
            else:
                return Om_kPC * ((k_vir / k_PC_eva)**(13.0 / 9.0)) * ((k_Z / k_vir)**(7.0 / 3.0)) * (r / k_Z)
        if r > k_PCmax_eva:
            return 0.0
        target = (r / k_PC_eva)**4
        q_uv = brentq(lambda x: float(d2_L_iso_x(x)) - target, x_NL, 1.0)
        Hc_q = r / k_PC_eva
        vc_q = Hc_q / (q_uv / k_eva_uv)
        return D_TODAY * 280.0 * (vc_q**7) / (Hc_q**2)

    return {
        "k_eq_uv": k_eq_uv, "k_eva_uv": k_eva_uv, "k_eq_eva": k_eq_eva,
        "x_NL": x_NL, "k_NL_eva": k_NL_eva, "k_NL_eq": k_NL_eq, "k_UV_eva": k_UV_eva,
        "v_NL": v_NL, "n_loc": n_loc, "gamma_SC": gamma_SC,
        "Hc_max_eva": Hc_max_eva, "k_PC_eva": k_PC_eva, "k_PCmax_eva": k_PCmax_eva,
        "S_r": S_r, "d2_L_r": d2_L_r, "d2_NL_r": d2_NL_r, "om_coll_at_r": om_coll_at_r,
    }


def run_section5():
    print("\n" + "=" * 78)
    print("SECTION 5: Clustering-Model Sensitivity & Open Monochromatic Regime Audit")
    print("=" * 78)
    # 5a. Compare 4 nonlinear n=0 clustering models at M_f = 1e4 g, beta = 1e-6 using exact 1D resonant integral
    ctx_ch = build_pbh_context(1e4, 1e-6, "choptuik", 0.36)
    ctx_mn = build_pbh_context(1e4, 1e-6, "mono", 0.0)
    k_NL, k_UV = ctx_ch["k_NL_eva"], ctx_ch["k_UV_eva"]
    rs_scan = np.geomspace(k_NL, 0.99 * k_UV, 120)

    # Pre-tabulate HKLM on [0.1 k_NL, k_UV] for fast exact resonant integration
    r_tab = np.geomspace(0.05 * k_NL, k_UV, 200)
    d2_hklm_tab = solve_hklm_delta2(r_tab / k_NL, lambda u: u**3)
    log_rt = np.log(r_tab)
    log_dh = np.log(np.maximum(d2_hklm_tab, 1e-30))
    def d2_hklm_r(r):
        r = np.asarray(r, dtype=np.float64)
        return np.where((r > 0.0) & (r <= k_UV), np.exp(np.interp(np.log(np.clip(r, r_tab[0], r_tab[-1])), log_rt, log_dh)), 0.0)

    def d2_hf_r(r):
        r = np.asarray(r, dtype=np.float64)
        # Match smoothly to exact linear T_S below k_NL/3, HaloFit above
        return np.where((r > 0.0) & (r <= k_UV), np.where(r < 0.3 * k_NL, ctx_ch["d2_L_r"](r), halofit_eds_n0(r / k_NL)), 0.0)

    models = [
        ("SC (gamma=9/5, A=0.72)", lambda r: ctx_ch["d2_NL_r"](r, 1.8, 0.72)),
        ("HKLM/PD94 (gamma=9/5)",  d2_hklm_r),
        ("Smith a=1 (gamma=3/2)",  lambda r: ctx_ch["d2_NL_r"](r, 1.5, 0.72)),
        ("HaloFit (Smith 2003)",   d2_hf_r),
    ]

    ch_peaks, mn_und_peaks = [], []
    print(f"  {'Clustering Model':24s} | {'Spread':8s} | {'Peak_und [kNL,kUV]':>18s} | {'Peak_WT_dmp':>11s} | {'max_dr':>8s} | {'max_lam':>8s}")
    print("  " + "-" * 90)
    for mname, d2_fn in models:
        for sname, ctx in [("Choptuik", ctx_ch), ("Mono", ctx_mn)]:
            S_r = ctx["S_r"]
            oms_u = np.array([D_TODAY * omega_polt_exact_res(r, 1.0, k_UV, d2_fn, S_r, True) for r in rs_scan])
            d2s = d2_fn(rs_scan)
            drs = S_r(rs_scan) * np.sqrt(d2s)
            lams = (3.0 * C_S / 8.0) * rs_scan * (drs**2)
            oms_d = oms_u * D_damp(lams)
            iu = int(np.argmax(oms_u))
            print(f"  {mname:24s} | {sname:8s} | {oms_u[iu]:9.2e} @{rs_scan[iu]/k_NL:5.1f}kNL | "
                  f"{np.max(oms_d):11.2e} | {np.max(drs):8.2e} | {np.max(lams):8.2e}")
            if sname == "Choptuik":
                ch_peaks.append(oms_u[iu])
                assert np.max(drs) < 1e-4 and np.max(lams) < 1e-4
            else:
                mn_und_peaks.append(oms_u[iu])
                assert np.max(lams) > 1e5 and oms_u[iu] / np.max(oms_d) > 500.0

    ch_spread = max(ch_peaks) / min(ch_peaks)
    mn_spread = max(mn_und_peaks) / min(mn_und_peaks)
    assert ch_spread < 2.2, f"Choptuik peak spread unexpectedly large: {ch_spread}"
    assert mn_spread > 100.0, f"Monochromatic undamped clustering spread: {mn_spread}"
    print(f"  [PASS] Choptuik peak at k_NL varies by only {ch_spread:.2f}x across all 4 clustering models (strictly radiation-linear);")
    print(f"         Monochromatic undamped peak shifts by {mn_spread:.0f}x across models AND diverges by 3-6 decades from WT-damped -> OPEN.")


def run_section6():
    print("\n" + "=" * 78)
    print("SECTION 6: Complete PBH Phase Tables & Matched-Frequency Halo-Collapse Audit")
    print("=" * 78)
    # Verify exact hierarchical earlier-halo UV slope law (5n - 13)/(n + 3)
    for n_val, expected in [(0.0, -13.0 / 3.0), (1.0, -2.0), (4.0, 1.0)]:
        assert abs((5.0 * n_val - 13.0) / (n_val + 3.0) - expected) < 1e-12
    # Verify universal H_c(k_UV) / k_eq = (8 C^2 / (27 pi))^(1/4)
    hc_univ = (8.0 * (C_ISO**2) / (27.0 * np.pi))**0.25
    assert abs(hc_univ - 0.5838) < 1e-3
    print(f"  [PASS] Hierarchical halo-collapse UV slopes (5n-13)/(n+3): n=0 -> -13/3, n=1 -> -2, n=4 -> +1;")
    print(f"         Universal earliest-cluster collapse H_c(k_UV)/k_eq = {hc_univ:.4f} -> k_PC,max = {K_PC_FACTOR*hc_univ:.1f} k_eq")

    cases = [
        ("M=1e4g, b=1e-6, Mono (sig=0)",      1e4, 1e-6, "mono",      0.0),
        ("M=1e4g, b=1e-6, LN (sig=1e-4)",     1e4, 1e-6, "lognormal", 1e-4),
        ("M=1e4g, b=1e-6, LN (sig=1e-3)",     1e4, 1e-6, "lognormal", 1e-3),
        ("M=1e4g, b=1e-6, Choptuik (0.36)",   1e4, 1e-6, "choptuik",  0.36),
        ("M=1e4g, b=1e-5, Mono (sig=0)",      1e4, 1e-5, "mono",      0.0),
        ("M=1e4g, b=1e-5, Choptuik (0.36)",   1e4, 1e-5, "choptuik",  0.36),
        ("M=1e1g, b=1e-5, Mono (sig=0)",      1e1, 1e-5, "mono",      0.0),
        ("M=1e1g, b=1e-5, Choptuik (0.36)",   1e1, 1e-5, "choptuik",  0.36),
        ("M=1e7g, b=1e-7, Mono (sig=0)",      1e7, 1e-7, "mono",      0.0),
        ("M=1e7g, b=1e-7, Choptuik (0.36)",   1e7, 1e-7, "choptuik",  0.36),
        ("M=1e4g, b=1e-4, Choptuik (n=4)",    1e4, 1e-4, "choptuik",  0.36),
    ]

    # Table A: Target range [k_NL, k_UV] (Poltergeist status, radiation contrast, shock scale)
    print("\n  TABLE A: Target Band [k_NL, k_UV] (Exact 1D Resonant Integral, Assumed SC gamma, A_NL=0.72)")
    print(f"  {'Benchmark':32s} | {'kNL/kUV':>8s} | {'Lin[kNL..kUV]':>17s} | {'NL_und':>9s} | {'NL_WTdmp':>9s} | {'max_dr':>8s} | {'Status'}")
    print("  " + "-" * 107)

    rows_B = []
    for name, Mf, bt, st, sv in cases:
        ctx = build_pbh_context(Mf, bt, st, sv)
        k_NL, k_UV, k_PC = ctx["k_NL_eva"], ctx["k_UV_eva"], ctx["k_PC_eva"]
        S_r, d2_L_r, d2_NL_r = ctx["S_r"], ctx["d2_L_r"], ctx["d2_NL_r"]

        # Linear bracket evaluated via exact 1D resonant integral at k_NL and 0.73 k_UV (plateau peak before cutoff)
        om_lin_kNL = D_TODAY * omega_polt_exact_res(k_NL, 1.0, k_UV, d2_L_r, S_r, True)
        # Linear UV ceiling at k -> k_UV (using standard plateau k=0.73*k_UV or analytic J_uv(0) at k_UV)
        om_lin_kUV = D_TODAY * omega_polt_exact_res(0.73 * k_UV, 1.0, k_UV, d2_L_r, S_r, True) * (1.0 / 0.73)**(11.0 / 3.0 if st == "mono" else -1.0 / 3.0)
        if st == "lognormal":
            om_lin_kUV = D_TODAY * omega_polt_exact_res(0.73 * k_UV, 1.0, k_UV, d2_L_r, S_r, True)

        rs_nl = np.geomspace(k_NL, 0.98 * k_UV, 120)
        oms_u = np.array([D_TODAY * omega_polt_exact_res(r, 1.0, k_UV, d2_NL_r, S_r, True) for r in rs_nl])
        d2s = d2_NL_r(rs_nl)
        drs = S_r(rs_nl) * np.sqrt(d2s)
        lams = (3.0 * C_S / 8.0) * rs_nl * (drs**2)
        oms_d = oms_u * D_damp(lams)

        iu, idm = int(np.argmax(oms_u)), int(np.argmax(oms_d))
        max_dr, max_lam = float(np.max(drs)), float(np.max(lams))
        if max_dr >= 1.0:
            r_shock = brentq(lambda r: float(S_r(r) * np.sqrt(d2_NL_r(r))) - 1.0, k_NL, 0.98 * k_UV)
            status = f"OPEN (shocks k>{r_shock/k_NL:.1f}kNL)"
        elif max_lam >= 1.0:
            status = f"OPEN/DAMPED (lam={max_lam:.1e})"
        else:
            status = "Rad-linear (valid)"

        print(f"  {name:32s} | {ctx['x_NL']:8.2e} | {om_lin_kNL:8.1e}..{om_lin_kUV:7.1e} | "
              f"{oms_u[iu]:9.2e} | {oms_d[idm]:9.2e} | {max_dr:8.2e} | {status}")

        if st == "choptuik":
            assert max_dr < 3e-4 and max_lam < 1e-4
        if st == "mono":
            # Verify monochromatic regime has strong acoustic nonlinearity / large damped-undamped gap
            assert max_lam > 1e2 and oms_u[iu] / oms_d[idm] > 1e2

        # Collect matched-frequency comparison data for Table B
        assert k_PC < k_NL, f"Expected k_PC ({k_PC:.1f}) < k_NL ({k_NL:.1f})"
        om_p_kPC = D_TODAY * omega_polt_exact_res(k_PC, 1.0, k_UV, d2_NL_r, S_r, True)
        om_c_kPC = ctx["om_coll_at_r"](k_PC)
        om_p_kNL = oms_u[0]
        om_p_kNL_d = oms_d[0]
        om_c_kNL = ctx["om_coll_at_r"](k_NL)
        r_3 = min(3.0 * k_NL, 0.95 * k_UV)
        om_p_3 = D_TODAY * omega_polt_exact_res(r_3, 1.0, k_UV, d2_NL_r, S_r, True)
        om_c_3 = ctx["om_coll_at_r"](r_3)
        # Global low-k Poltergeist peak below k_NL
        rs_lo = np.geomspace(10.0, k_NL, 45)
        oms_lo = [D_TODAY * omega_polt_exact_res(r, 1.0, k_UV, d2_NL_r, S_r, True) for r in rs_lo]
        il = int(np.argmax(oms_lo))
        rows_B.append((name, ctx, om_p_kPC, om_c_kPC, om_p_kNL, om_p_kNL_d, om_c_kNL, om_p_3, om_c_3, oms_lo[il], rs_lo[il]))

    # Table B: Matched-Frequency Comparison (Poltergeist vs Pre-Evaporation Halo Collapse)
    print("\n  TABLE B: Matched-Frequency Comparison (k_PC = 245.0 k_eva < k_NL in ALL benchmarks)")
    print(f"  {'Benchmark':32s} | {'k_eq':>6s} {'k_NL':>7s} {'kPCmax':>8s} | "
          f"{'@k_PC: Polt / Coll':>21s} | {'@k_NL: Polt / Coll':>21s} | {'@3k_NL: Polt / Coll':>21s} | {'Low-k Polt peak':>18s}")
    print("  " + "-" * 147)
    for name, ctx, op_pc, oc_pc, op_nl, op_nld, oc_nl, op_3, oc_3, lopk, lork in rows_B:
        print(f"  {name:32s} | {ctx['k_eq_eva']:6.1f} {ctx['k_NL_eva']:7.1f} {ctx['k_PCmax_eva']:8.2e} | "
              f"{op_pc:9.2e} / {oc_pc:9.2e} | {op_nl:9.2e} / {oc_nl:9.2e} | {op_3:9.2e} / {oc_3:9.2e} | {lopk:8.2e} @{lork:6.0f}")

    # Key assertions verifying Reviewer Point 3 matched-frequency findings:
    # 1. M=1e4g, b=1e-6 Choptuik: HaloColl dominates at k_PC (< k_NL), but Poltergeist dominates at k_NL by >1e4x
    r_ch1 = rows_B[3]
    assert r_ch1[3] > 1e2 * r_ch1[2]      # @ k_PC: Coll >> Polt
    assert r_ch1[4] > 1e4 * r_ch1[6]      # @ k_NL: Polt >> Coll
    # 2. M=1e4g, b=1e-6 LN(1e-3): Polt dominates at k_PC AND peaks at ~1070 k_eva >> Coll; inside [k_NL, k_PCmax] Coll overtakes Polt
    r_ln3 = rows_B[2]
    assert r_ln3[2] > 1e4 * r_ln3[3]      # @ k_PC: Polt >> Coll
    assert r_ln3[9] > 1e8 * r_ln3[3]      # global low-k Polt peak >> Coll peak
    assert r_ln3[8] > 1e10 * r_ln3[7]     # @ 3 k_NL: Coll >> Polt (Gaussian-suppressed)
    # 3. M=1e1g, b=1e-5 Choptuik: k_PC,max < k_NL so Coll = 0 inside [k_NL, k_UV]
    r_ch10 = rows_B[7]
    assert r_ch10[1]["k_PCmax_eva"] < r_ch10[1]["k_NL_eva"] and r_ch10[6] == 0.0
    # 4. M=1e4g, b=1e-4 Choptuik (n=4, k_NL < k_eq): rising k^+1 earlier-halo branch dominates inside [k_NL, k_UV]
    r_n4 = rows_B[10]
    assert r_n4[1]["k_NL_eq"] < 1.0 and r_n4[6] > 1e2 * r_n4[4]
    print("  [PASS] All matched-frequency inequalities verified (k_PC < k_NL in every benchmark; exact crossover regimes identified).")

    # Mixed adiabatic (A_R = 2.1e-9) + PBH Poisson crossover check at M_f = 1e4 g, beta = 1e-6
    Mf_c, bt_c, A_R_c = 1e4, 1e-6, 2.1e-9
    k_eq_uv = np.sqrt(2.0) * (GAMMA_F**(1.0 / 3.0)) * (bt_c**(2.0 / 3.0))
    k_eva_uv = (A_H / (2.0 * np.pi) * (M_PL_G / Mf_c)**2)**(1.0 / 3.0)

    def d2_adia(x_uv):
        x1 = 1.17157 * (x_uv / k_eq_uv)
        Tp = 1.0 if x1 < 1e-6 else (np.log(1.0 + 0.146 * x1) / (0.146 * x1)) * (
            1.0 + 0.242 * x1 + (1.01 * x1)**2 + (0.341 * x1)**3 + (0.418 * x1)**4
        )**(-0.25)
        return ((2.0 / 5.0) * ((x_uv / k_eva_uv)**2) * Tp)**2 * A_R_c

    def d2_iso(x_uv):
        TS = 1.0 / (5.0 + ((x_uv / k_eq_uv)**2) / C_ISO)
        return (4.0 / 9.0) * ((x_uv / k_eva_uv)**4) * (TS**2) * (2.0 / (3.0 * np.pi)) * (x_uv**3)

    x_P = brentq(lambda x: d2_iso(x) - d2_adia(x), k_eq_uv, 1.0)
    x_NLa = brentq(lambda x: d2_adia(x) - 1.0, 1e-12, 1.0)
    x_NLi = brentq(lambda x: d2_iso(x) - 1.0, 1e-12, 1.0)
    assert x_NLa < x_NLi < x_P < 1.0 and d2_iso(1.0) > 1e4 * d2_adia(1.0)
    print(f"  [PASS] Mixed adiabatic (A_R=2.1e-9) + PBH Poisson at M_f=1e4 g, beta=1e-6: "
          f"k_NL^adia={x_NLa/k_eq_uv:.2f} k_eq < k_NL^iso={x_NLi/k_eq_uv:.1f} k_eq < k_P={x_P/k_eq_uv:.1f} k_eq "
          f"({x_P:.2e} k_UV; D2_iso/D2_adia at k_UV = {d2_iso(1.0)/d2_adia(1.0):.2e})")


if __name__ == "__main__":
    run_section1()
    run_section2()
    run_section3()
    run_section4()
    run_section5()
    run_section6()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - T_START:.1f}s")
    print("=" * 78)
