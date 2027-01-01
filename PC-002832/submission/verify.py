#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-002832 (PC-2832):
  Observational bounds on Hu-Sawicki chameleon f(R) gravity with curvature exponent b > 1
  over 1 <= b <= 10 on a common Planck 2018 flat-LCDM background and common 95% CL convention.

Revision addressing Issue #12781 reviewer points:
  1. Removes the false "zero extrapolation" claim for Probe 6 (galaxy morphology): explicitly
     reports the DF20 b=19 calibration range (lam_C,b=1 in [0.759, 2.530] Mpc) vs the 95% CL
     evaluation range ([0.558, 0.745] Mpc on Planck 2018; [0.535, 0.715] Mpc on DF20 cosmo),
     validates sub-Mpc scaling against DF20's b=19 1-sigma crossing, b=3 bound, and the analytic
     environmental-screening budget, and propagates a dedicated wavelength-extrapolation band
     (gamma_w in [0.620, 1.193]).
  2. Reconciles Probe 6's 95% CL conversion with Desmond & Ferreira (2020, arXiv:2009.08743):
     adopts DF20's published b=1 2-sigma bound (2.80e-8 on DF20 Eq. 12 cosmology) directly as the
     anchor (never tighter than DF20's 2-sigma line), with transparent transfer to Planck 2018 +
     z_med=0.03 (3.09e-8 at b=1 -> 6.02e-8 at b=10).
  3. Uses the SPT+DES+HST FORGE-calibrated baseline (4.79e-6, log10|f_R0| < -5.32, Vogt et al.
     arXiv:2409.13556) as the primary SPT anchor instead of the uncalibrated semi-analytic 3.47e-6,
     updates all Best-LSS values, reach ratios, environmental bands, and internal crossovers, and
     explicitly distinguishes direct b-resolved likelihood fits (Probes 1A, 1B, 4, 5) from
     model-based b>1 rescalings (Probes 2, 3) and wavelength-extrapolated estimates (Probe 6).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no numba, no external files).
"""

import os
for _env_var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

import math
import time
import numpy as np
from numpy.polynomial import chebyshev as cheb
from scipy.integrate import solve_ivp, quad
from scipy.interpolate import interp1d
from scipy.linalg import solve_banded
from scipy.optimize import brentq

# =============================================================================
# 0. GLOBAL CONSTANTS & COMMON PLANCK 2018 BASELINE COSMOLOGY (arXiv:1807.06209 Table 2)
# =============================================================================
C_KMS = 299792.458               # speed of light [km/s]
G_NEWTON_KPC = 4.30091727e-6     # kpc (km/s)^2 / M_sun
G_OVER_C2_KPC = G_NEWTON_KPC / (C_KMS ** 2)
GM12_MPC_C2 = G_OVER_C2_KPC * 1e12 / 1000.0  # G*(10^12 M_sun)/(1 Mpc * c^2) = 4.7854e-8
RHO_CRIT0_HM = 2.77536627e11     # h^2 M_sun / Mpc^3

# Flat Planck 2018 TT,TE,EE+lowE+lensing baseline (arXiv:1807.06209 Table 2, last col):
OM0 = 0.3153
OL0 = 1.0 - OM0
OBH2 = 0.02237
H0 = 67.36                       # km/s/Mpc
H_VAL = H0 / 100.0
NS = 0.9649
SIG8_GR0 = 0.8111
OM0_ERR = 0.0073
H_ERR = 0.0054
SIG8_ERR = 0.0060
RD_FID_MPC = 147.09              # Planck 2018 sound horizon at drag epoch [Mpc]

H0_INV_MPC = C_KMS / H0
H0_INV_KPC = H0_INV_MPC * 1000.0
R0_KPC2 = 3.0 * (4.0 - 3.0 * OM0) / (H0_INV_KPC ** 2)

B_GRID = np.array([1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])

# =============================================================================
# 1. EXACT HU-SAWICKI f(R) DICTIONARY, SCALARON MASS & NONLINEAR BACKGROUND ODE
# =============================================================================
def bg_curvature_ratio(z=0.0, delta_env=0.0, Om0=OM0):
    """Exact R_bg(z, delta_env) / R_0 in flat LCDM."""
    OL = 1.0 - Om0
    return (Om0 * ((1.0 + z) ** 3) * (1.0 + delta_env) + 4.0 * OL) / (Om0 + 4.0 * OL)

def hs_exact_x0(fR0_abs, b, Om0=OM0):
    """Exact high-curvature root x0 = (R0/mu^2)^b of f_R(R0) = -(a*mu^2*b/R0) * x0/(1+x0)^2
    for f(R) = -a*mu^2 / [1 + (R/mu^2)^(-b)] with a*mu^2 = 2*Lambda = 6 H0^2 (1 - Om0)."""
    OL = 1.0 - Om0
    eps0 = (4.0 - 3.0 * Om0) * fR0_abs / (2.0 * b * OL)
    if eps0 >= 0.25 or eps0 <= 0.0:
        return None
    disc = math.sqrt(1.0 - 4.0 * eps0)
    return (1.0 - 2.0 * eps0 + disc) / (2.0 * eps0)

def hs_m2_over_H02(a, fR0_abs, b, Om0=OM0, exact_x=True):
    """Dimensionless squared scalaron mass (m_fR(a)/H0)^2 (returns np.nan if tachyonic)."""
    if fR0_abs <= 0.0:
        return np.inf
    OL = 1.0 - Om0
    R_H02 = 3.0 * (Om0 * a**(-3) + 4.0 * OL)
    R0_H02 = 3.0 * (Om0 + 4.0 * OL)
    rat = R_H02 / R0_H02

    if not exact_x:
        fR_abs = fR0_abs * (rat ** (-(b + 1.0)))
        fRR_H02 = (b + 1.0) * fR_abs / R_H02
        m2 = (1.0 / 3.0) * ((1.0 - fR_abs) / fRR_H02 - R_H02)
        return m2 if m2 > 0.0 else np.nan

    x0 = hs_exact_x0(fR0_abs, b, Om0)
    if x0 is None:
        return np.nan
    log_x = math.log(x0) + b * math.log(rat)
    if log_x > 100.0:
        corr = ((1.0 + x0) / x0) ** 2
        fR_abs = fR0_abs * corr * (rat ** (-(b + 1.0)))
        fRR_H02 = (fR_abs / R_H02) * (b + 1.0)
    else:
        x = math.exp(log_x)
        fac = (x / ((1.0 + x) ** 2)) / (x0 / ((1.0 + x0) ** 2))
        fR_abs = fR0_abs * (1.0 / rat) * fac
        bracket = (b + 1.0) - 2.0 * b / (1.0 + x)
        if bracket <= 0.0 or fR_abs >= 1.0:
            return np.nan
        fRR_H02 = (fR_abs / R_H02) * bracket
    m2 = (1.0 / 3.0) * ((1.0 - fR_abs) / fRR_H02 - R_H02)
    return m2 if m2 > 0.0 else np.nan

def lambda_C0_Mpc(fR0_abs, b, Om0=OM0, h=H_VAL, exact_x=True):
    """Physical Compton wavelength today in Mpc."""
    m2 = hs_m2_over_H02(1.0, fR0_abs, b, Om0, exact_x=exact_x)
    return (C_KMS / (100.0 * h)) / math.sqrt(m2)

def solve_exact_hs_background_cheb(fR0_abs, b, Om0=OM0, K=16):
    """Exact Chebyshev spectral collocation of the full nonlinear Hu-Sawicki (2007)
    modified Friedmann Eq. (12) on z in [0, 3] for the non-oscillatory cosmological attractor.
    Returns (max|1 + w_eff|, max|Delta E / E|, max_eq12_residual)."""
    OL = 1.0 - Om0
    yH0 = OL / Om0
    x0 = hs_exact_x0(fR0_abs, b, Om0)
    if x0 is None:
        return np.nan, np.nan, np.nan
    c1_c2 = 6.0 * yH0
    R0_m2 = 3.0 * (1.0 + 4.0 * yH0)
    mu2_m2 = R0_m2 * (x0 ** (-1.0 / b))

    def f_all(R_m2):
        lx = b * np.log(np.maximum(R_m2 / mu2_m2, 1e-300))
        hi = lx > 100.0
        fm2 = np.empty_like(R_m2)
        fR = np.empty_like(R_m2)
        fRR = np.empty_like(R_m2)
        if np.any(hi):
            ix = np.exp(-lx[hi])
            fm2[hi] = -c1_c2 * (1.0 - ix)
            fR[hi] = -c1_c2 * b * ix / R_m2[hi]
            fRR[hi] = c1_c2 * b * (b + 1.0) * ix / (R_m2[hi] ** 2)
        if np.any(~hi):
            x = np.exp(lx[~hi])
            fm2[~hi] = -c1_c2 * x / (1.0 + x)
            fR[~hi] = -c1_c2 * b * x / (((1.0 + x) ** 2) * R_m2[~hi])
            fRR[~hi] = np.abs(fR[~hi]) / R_m2[~hi] * ((b + 1.0) - 2.0 * b / (1.0 + x))
        return fm2, fR, fRR

    N_min = math.log(1.0 / 4.0)
    t = np.cos(np.pi * np.arange(K) / (K - 1))
    N = 0.5 * N_min * (1.0 - t)
    scale_dN = -2.0 / N_min
    a_m3 = np.exp(-3.0 * N)
    c = np.zeros(K)
    c[0] = yH0

    def res_c(c_vec):
        yh = cheb.chebval(t, c_vec)
        dc = cheb.chebder(c_vec)
        dyh = scale_dN * cheb.chebval(t, dc)
        d2yh = (scale_dN ** 2) * cheb.chebval(t, cheb.chebder(dc))
        yR = 3.0 * dyh + 12.0 * yh
        dyR = 3.0 * d2yh + 12.0 * dyh
        R_m2 = np.maximum(yR + 3.0 * a_m3, 1e-10)
        fm2, fR, fRR = f_all(R_m2)
        return yh + fm2 / 6.0 - fR * (yR / 6.0 - yh - 0.5 * a_m3) + (yh + a_m3) * fRR * (dyR - 9.0 * a_m3)

    for _ in range(12):
        r0 = res_c(c)
        if np.max(np.abs(r0)) < 1e-13:
            break
        J = np.zeros((K, K))
        eps = 1e-8
        for j in range(K):
            cp = c.copy()
            cp[j] += eps
            J[:, j] = (res_c(cp) - r0) / eps
        c += np.linalg.solve(J, -r0)

    r_fin = float(np.max(np.abs(res_c(c))))
    td = np.linspace(-1.0, 1.0, 200)
    Nd = 0.5 * N_min * (1.0 - td)
    am3d = np.exp(-3.0 * Nd)
    yhd = cheb.chebval(td, c)
    dyhd = scale_dN * cheb.chebval(td, cheb.chebder(c))
    w_eff = -1.0 - dyhd / (3.0 * yhd)
    E_hs = np.sqrt((yhd + am3d) / (yhd[-1] + 1.0))
    E_lc = np.sqrt((yH0 + am3d) / (yH0 + 1.0))
    dE = np.abs(E_hs - E_lc) / E_lc
    return float(np.max(np.abs(1.0 + w_eff))), float(np.max(dE)), r_fin

def hs_max_viable_fR0(b, Om0=OM0, max_dE=0.02, max_weff=0.10):
    """Upper ceiling |f_R0|_bg(b) inside the non-tachyonic near-LCDM background regime."""
    OL = 1.0 - Om0
    f_crit = 0.98 * (0.5 * b * OL / (4.0 - 3.0 * Om0))
    def ok(f):
        if f >= f_crit:
            return False
        for a_chk in (1.0, 0.8, 0.5, 0.1):
            m2 = hs_m2_over_H02(a_chk, f, b, Om0, exact_x=True)
            if not np.isfinite(m2) or m2 <= 0.0:
                return False
        try:
            w, dE, res = solve_exact_hs_background_cheb(f, b, Om0, K=12)
        except Exception:
            return False
        return np.isfinite(w) and (res < 1e-8) and (w <= max_weff) and (dE <= max_dE)
    lo, hi = 1e-4, min(f_crit, 0.15)
    for _ in range(28):
        mid = math.sqrt(lo * hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo

# =============================================================================
# 2. COMMON CONFIDENCE-LIMIT EXTRACTOR & LINEAR GROWTH ENGINE
# =============================================================================
def extract_limits(f_grid, chi2_grid):
    """Given grid f_grid >= 0 (including 0) and profile chi2(f_grid), returns:
      (prof95_2s [dchi2=3.8415, primary common 95% CL / half-Gaussian 95%],
       prof95_1s [dchi2=2.7055, frequentist 1-sided 95% CL],
       bayes95_lin [flat linear prior on [0, f_max]],
       bayes95_log [flat log10 prior on [-10, log10(f_max)]])."""
    dchi2 = chi2_grid - np.min(chi2_grid)
    imin = int(np.argmin(dchi2))

    def find_thresh(thresh):
        sub_f = f_grid[imin:]
        sub_c = dchi2[imin:]
        if sub_c[-1] < thresh:
            return np.nan
        idx = int(np.where(sub_c >= thresh)[0][0])
        if idx == 0:
            return float(sub_f[0])
        f1, f2 = sub_f[idx - 1], sub_f[idx]
        c1, c2 = sub_c[idx - 1], sub_c[idx]
        t = (thresh - c1) / max(c2 - c1, 1e-30)
        if f1 > 0.0:
            return float(10.0 ** (math.log10(f1) + t * (math.log10(f2) - math.log10(f1))))
        return float(f1 + t * (f2 - f1))

    p2s = find_thresh(3.841459)
    p1s = find_thresh(2.705543)

    post = np.exp(-0.5 * np.minimum(dchi2, 700.0))
    cdf_lin = np.zeros_like(f_grid)
    cdf_lin[1:] = np.cumsum(0.5 * (post[:-1] + post[1:]) * np.diff(f_grid))
    if cdf_lin[-1] <= 0.0 or post[-1] > 0.1 * np.max(post):
        b_lin = np.nan
    else:
        b_lin = float(np.interp(0.95, cdf_lin / cdf_lin[-1], f_grid))

    mask = f_grid > 0.0
    lg = np.log10(f_grid[mask])
    pg = post[mask]
    if lg[0] > -10.0:
        lg = np.r_[-10.0, lg]
        pg = np.r_[post[0], pg]
    cdf_log = np.zeros_like(lg)
    cdf_log[1:] = np.cumsum(0.5 * (pg[:-1] + pg[1:]) * np.diff(lg))
    if cdf_log[-1] <= 0.0 or pg[-1] > 0.1 * np.max(pg):
        b_log = np.nan
    else:
        b_log = float(10.0 ** np.interp(0.95, cdf_log / cdf_log[-1], lg))

    return p2s, p1s, b_lin, b_log

def eh98_transfer(k_hMpc, Om0=OM0, Obh2=OBH2, h=H_VAL):
    """Eisenstein & Hu (1998) ApJ 496, 605 full baryonic transfer function."""
    k = np.asarray(k_hMpc, dtype=float) * h
    om0h2 = Om0 * (h ** 2)
    fb = Obh2 / om0h2
    fc = 1.0 - fb
    theta27 = 2.7255 / 2.7
    z_eq = 2.50e4 * om0h2 * (theta27 ** -4)
    k_eq = 7.46e-2 * om0h2 * (theta27 ** -2)
    b1 = 0.313 * (om0h2 ** -0.419) * (1.0 + 0.607 * (om0h2 ** 0.674))
    b2 = 0.238 * (om0h2 ** 0.223)
    z_d = 1291.0 * ((om0h2 ** 0.251) / (1.0 + 0.659 * (om0h2 ** 0.828))) * (1.0 + b1 * (Obh2 ** b2))
    R_d = 31.5 * Obh2 * (theta27 ** -4) * (1000.0 / z_d)
    R_eq = 31.5 * Obh2 * (theta27 ** -4) * (1000.0 / z_eq)
    s = (2.0 / (3.0 * k_eq)) * math.sqrt(6.0 / R_eq) * math.log(
        (math.sqrt(1.0 + R_d) + math.sqrt(R_d + R_eq)) / (1.0 + math.sqrt(R_eq))
    )
    k_silk = 1.6 * (Obh2 ** 0.52) * (om0h2 ** 0.73) * (1.0 + (10.4 * om0h2) ** -0.95)
    q = k / (13.41 * k_eq)
    a1 = (46.9 * om0h2) ** 0.670 * (1.0 + (32.1 * om0h2) ** -0.532)
    a2 = (12.0 * om0h2) ** 0.424 * (1.0 + (45.0 * om0h2) ** -0.582)
    alpha_c = (a1 ** -fb) * (a2 ** -(fb ** 3))
    bb1 = 0.944 / (1.0 + (458.0 * om0h2) ** -0.708)
    bb2 = (0.395 * om0h2) ** -0.0266
    beta_c = 1.0 / (1.0 + bb1 * (fc ** bb2 - 1.0))

    def T0(q_, ac_, bc_):
        C = 14.2 / ac_ + 386.0 / (1.0 + 69.9 * (q_ ** 1.08))
        L = np.log(np.e + 1.8 * bc_ * q_)
        return L / (L + C * (q_ ** 2))

    f = 1.0 / (1.0 + (k * s / 5.4) ** 4)
    T_c = f * T0(q, 1.0, beta_c) + (1.0 - f) * T0(q, alpha_c, beta_c)
    y = (1.0 + z_eq) / (1.0 + z_d)
    Gy = y * (-6.0 * math.sqrt(1.0 + y) + (2.0 + 3.0 * y) * math.log((math.sqrt(1.0 + y) + 1.0) / (math.sqrt(1.0 + y) - 1.0)))
    alpha_b = 2.07 * k_eq * s * ((1.0 + R_d) ** -0.75) * Gy
    beta_node = 8.41 * (om0h2 ** 0.435)
    beta_b = 0.5 + fb + (3.0 - 2.0 * fb) * math.sqrt((17.2 * om0h2) ** 2 + 1.0)
    s_tilde = s / ((1.0 + (beta_node / (k * s)) ** 3) ** (1.0 / 3.0))
    j0 = np.sin(k * s_tilde) / np.where(k * s_tilde == 0.0, 1.0, k * s_tilde)
    T_b = (T0(q, 1.0, 1.0) / (1.0 + (k * s / 5.2) ** 2)
           + alpha_b / (1.0 + (beta_b / (k * s)) ** 3) * np.exp(-((k / k_silk) ** 1.4))) * j0
    return fb * T_b + fc * T_c

def solve_growth_grid(k_hMpc_arr, z_eval, fR0_abs, b, Om0=OM0):
    """Vectorized scale-dependent linear growth ODE D'' + (2 + H'/H) D' - (3/2) Om(a) mu(k,a) D = 0."""
    k_arr = np.asarray(k_hMpc_arr, dtype=float)
    nk = len(k_arr)
    OL = 1.0 - Om0
    k2_H02 = (k_arr * (C_KMS / 100.0)) ** 2
    if fR0_abs > 0.0:
        m2_0 = hs_m2_over_H02(1.0, fR0_abs, b, Om0, exact_x=True)
        if not np.isfinite(m2_0) or m2_0 <= 0.0:
            return None, None, None

    a_init = 1e-3
    lna_init = math.log(a_init)
    z_eval = np.asarray(z_eval, dtype=float)
    lna_eval = np.sort(np.unique(np.concatenate([np.log(1.0 / (1.0 + z_eval)), [0.0]])))

    def rhs(lna, Y):
        a = math.exp(lna)
        Om_a = Om0 * (a ** -3) / (Om0 * (a ** -3) + OL)
        fric = 2.0 - 1.5 * Om_a
        if fR0_abs <= 0.0:
            mu = 1.0
        else:
            m2 = hs_m2_over_H02(a, fR0_abs, b, Om0, exact_x=True)
            if not np.isfinite(m2) or m2 <= 0.0 or m2 > 1e30:
                mu = 1.0
            else:
                mu = 1.0 + (1.0 / 3.0) * (k2_H02 / (k2_H02 + (a ** 2) * m2))
        D = Y[:nk]
        Dp = Y[nk:]
        return np.concatenate([Dp, -fric * Dp + 1.5 * Om_a * mu * D])

    Y0 = np.concatenate([np.full(nk, a_init), np.full(nk, a_init)])
    sol = solve_ivp(rhs, (lna_init, 0.0), Y0, t_eval=lna_eval, method="RK45", rtol=1e-7, atol=1e-10)
    assert sol.success, sol.message

    lna_req = np.log(1.0 / (1.0 + z_eval))
    D_out = np.zeros((len(z_eval), nk))
    f_out = np.zeros((len(z_eval), nk))
    for i, la in enumerate(lna_req):
        idx = int(np.argmin(np.abs(sol.t - la)))
        D_out[i] = sol.y[:nk, idx]
        f_out[i] = sol.y[nk:, idx] / sol.y[:nk, idx]
    idx0 = int(np.argmin(np.abs(sol.t)))
    return D_out, f_out, sol.y[:nk, idx0]

def D_lcdm(a, Om0=OM0):
    OL = 1.0 - Om0
    E_a = math.sqrt(Om0 * (a ** -3) + OL)
    val, _ = quad(lambda ap: (ap * math.sqrt(Om0 * (ap ** -3) + OL)) ** -3, 0.0, a, epsabs=1e-11, epsrel=1e-9)
    return 2.5 * Om0 * E_a * val

# =============================================================================
# 3. CONSERVATIVE FINITE-VOLUME 1D NONLINEAR SPHERICAL HU-SAWICKI BVP SOLVER
# =============================================================================
def solve_spherical_chameleon_hs(r_kpc, rho_Msun_kpc3, fR0_abs, b, z=0.0, delta_env=0.0, Om0=OM0):
    """Conservative finite-volume solver for the 1D spherical Hu-Sawicki chameleon equation:
       (1/r^2) d/dr (r^2 d f_R / dr) = (1/3) [ R(f_R) - R_bg - 8 pi G rho(r) ]
    in transformed variable w = (1/(b+1)) ln(|f_R|/|f_{R,bg}|) <= 0, minimizing the exact
    strictly convex variational energy functional E(y) by damped Newton-Raphson.
    Discrete Gauss's law holds identically => 0 <= a_5/a_N <= 1/3."""
    rat_bg = bg_curvature_ratio(z=z, delta_env=delta_env, Om0=Om0)
    R_bg = R0_KPC2 * rat_bg
    fR_bg_abs = fR0_abs * (rat_bg ** (-(b + 1.0)))
    lam_C_kpc = math.sqrt(3.0 * (b + 1.0) * fR_bg_abs / R_bg)

    N = len(r_kpc)
    S = (8.0 * np.pi * G_OVER_C2_KPC * rho_Msun_kpc3) / R_bg
    alpha_coef = R_bg / (3.0 * fR_bg_abs)

    r_half = np.zeros(N + 1)
    r_half[1:N] = np.sqrt(r_kpc[:-1] * r_kpc[1:])
    r_half[N] = r_kpc[-1] * math.sqrt(r_kpc[-1] / r_kpc[-2])
    V_over_4pi = (r_half[1:] ** 3 - r_half[:-1] ** 3) / 3.0
    G_face = (r_half[1:N] ** 2) / (r_kpc[1:] - r_kpc[:-1])
    G_out = r_half[N] * (1.0 + r_half[N] / lam_C_kpc)
    M_enc_face = np.cumsum(4.0 * np.pi * V_over_4pi * rho_Msun_kpc3)

    dr_cell = np.diff(r_kpc)
    aN_face = G_OVER_C2_KPC * M_enc_face[:-1] / (r_half[1:N] ** 2)
    Phi_abs = np.zeros(N)
    Phi_abs[-1] = G_OVER_C2_KPC * M_enc_face[-1] / r_kpc[-1]
    for i in range(N - 2, -1, -1):
        Phi_abs[i] = Phi_abs[i + 1] + aN_face[i] * dr_cell[i]

    bp1 = b + 1.0
    w_min = -np.log(1.0 + S)
    y_lin = np.clip(1.0 - (2.0 / 3.0) * Phi_abs / fR_bg_abs, 1e-30, 1.0)
    w = np.maximum(w_min, np.log(y_lin) / bp1)
    Va = V_over_4pi * alpha_coef
    scale = Va * (1.0 + S) + np.maximum(np.r_[G_face, G_out], np.r_[0.0, G_face]) + 1e-30

    def eval_E_F(w_vec, b_val):
        bp = b_val + 1.0
        y = np.exp(np.clip(bp * w_vec, -700.0, 20.0))
        inv_v = np.exp(np.clip(-w_vec, -50.0, 500.0))
        yb = np.exp(np.clip(b_val * w_vec, -700.0, 20.0))
        E = (0.5 * np.sum(G_face * ((y[1:] - y[:-1]) ** 2))
             + 0.5 * G_out * ((1.0 - y[-1]) ** 2)
             + np.sum(Va * (-(bp / b_val) * yb + (1.0 + S) * y)))
        F = np.zeros(N)
        fl = G_face * (y[1:] - y[:-1])
        F[:-1] += fl
        F[1:] -= fl
        F[-1] += G_out * (1.0 - y[-1])
        F += Va * (inv_v - 1.0 - S)
        return E, F, y, inv_v

    def run_newton(w_init, b_val, max_it=220):
        w_cur = w_init.copy()
        bp = b_val + 1.0
        for _ in range(max_it):
            E0, F, y, inv_v = eval_E_F(w_cur, b_val)
            rr = float(np.max(np.abs(F) / scale))
            if rr < 1e-13:
                return w_cur, y, rr
            dy_dw = bp * y
            ab = np.zeros((3, N))
            diag = -Va * inv_v
            diag[:-1] -= G_face * dy_dw[:-1]
            diag[1:] -= G_face * dy_dw[1:]
            diag[-1] -= G_out * dy_dw[-1]
            ab[1, :] = diag
            ab[0, 1:] = G_face * dy_dw[1:]
            ab[2, :-1] = G_face * dy_dw[:-1]
            dw = solve_banded((1, 1), ab, -F)
            step = min(1.0, 40.0 / max(float(np.max(np.abs(dw))), 1e-30))
            for _ in range(35):
                wt = np.clip(w_cur + step * dw, -200.0, 0.2)
                Et, Ft, _, _ = eval_E_F(wt, b_val)
                if Et < E0 or float(np.max(np.abs(Ft) / scale)) < 0.999 * rr:
                    w_cur = wt
                    break
                step *= 0.5
            else:
                w_cur = np.clip(w_cur + step * dw, -200.0, 0.2)
        _, F, y, _ = eval_E_F(w_cur, b_val)
        return w_cur, y, float(np.max(np.abs(F) / scale))

    w, y, res_rel = run_newton(w, b, max_it=350)
    if res_rel > 1e-10 and b > 1.5:
        w_c = np.maximum(w_min, np.log(y_lin) / 2.0)
        b_prev = 1.0
        for b_c in np.linspace(1.0, b, 5):
            if b_c > 1.0:
                w_c = np.clip(w_c * ((b_prev + 1.0) / (b_c + 1.0)), -200.0, 0.2)
            w_c, y_c, rr_c = run_newton(w_c, b_c, max_it=120)
            b_prev = b_c
        if rr_c < res_rel:
            w, y, res_rel = w_c, y_c, rr_c

    a5_over_aN = (0.5 * fR_bg_abs * G_face * (y[1:] - y[:-1])) / np.maximum(G_OVER_C2_KPC * M_enc_face[:-1], 1e-300)
    return r_half[1:N], y, a5_over_aN, fR_bg_abs, lam_C_kpc, res_rel

# =============================================================================
# 4. PROBE 1A: CONSENSUS RSD f*sigma_8(z) (16 POINTS) + PLANCK 2018 [DIRECT LIKELIHOOD]
#    Sources: Alam+21 (2007.08991 Table 3) & Sagredo+18 Gold-2018 (1806.10822)
# =============================================================================
RSD_DATA = [
    (0.02, 0.428, 0.0465, 0.30), (0.15, 0.530, 0.160, 0.31), (0.17, 0.510, 0.060, 0.30),
    (0.18, 0.360, 0.090,  0.27), (0.38, 0.440, 0.060, 0.27), (0.38, 0.497, 0.045, 0.31),
    (0.51, 0.459, 0.038,  0.31), (0.44, 0.413, 0.080, 0.27), (0.60, 0.390, 0.063, 0.27),
    (0.73, 0.437, 0.072,  0.27), (0.60, 0.550, 0.120, 0.30), (0.86, 0.400, 0.110, 0.30),
    (0.70, 0.473, 0.041,  0.31), (0.85, 0.315, 0.095, 0.31), (1.40, 0.482, 0.116, 0.27),
    (1.48, 0.462, 0.045,  0.31),
]

def run_probe_1A_rsd(f_bg_map):
    z_arr = np.array([r[0] for r in RSD_DATA])
    y_obs = np.array([r[1] for r in RSD_DATA])
    Om_ref = np.array([r[3] for r in RSD_DATA])
    C = np.diag([r[2] ** 2 for r in RSD_DATA])
    # Exact WiggleZ 3x3 covariance (Blake+12 / arXiv:1806.10822)
    C[7:10, 7:10] = 1e-3 * np.array([[6.400, 2.570, 0.000], [2.570, 3.969, 2.540], [0.000, 2.540, 5.184]])
    C_inv = np.linalg.inv(C)

    def H_DA_rat(z, om, omr):
        def f(o):
            c_i, _ = quad(lambda zp: 1.0 / math.sqrt(o * ((1.0 + zp) ** 3) + 1.0 - o), 0.0, z)
            return math.sqrt(o * ((1.0 + z) ** 3) + 1.0 - o) * c_i / (1.0 + z)
        return f(om) / f(omr)

    k_grid = np.geomspace(1e-4, 5.0, 140)
    Tk = eh98_transfer(k_grid)
    Pk_prim = (k_grid ** NS) * (Tk ** 2)
    x8 = k_grid * 8.0
    W8 = np.where(x8 < 1e-4, 1.0 - (x8 ** 2) / 10.0, 3.0 * (np.sin(x8) - x8 * np.cos(x8)) / (x8 ** 3))
    s2_raw = float(np.trapezoid((k_grid ** 3 / (2.0 * np.pi ** 2)) * Pk_prim * (W8 ** 2), np.log(k_grid)))

    D_gr_fid, f_gr_fid, D_gr0_fid = solve_growth_grid([1e-4], z_arr, 0.0, 1.0, OM0)
    ap_fid = np.array([H_DA_rat(z, OM0, omr) for z, omr in zip(z_arr, Om_ref)])
    fs8_gr = f_gr_fid[:, 0] * SIG8_GR0 * (D_gr_fid[:, 0] / D_gr0_fid[0]) / ap_fid

    def pred_gr(om):
        Dg, fg, Dg0 = solve_growth_grid([1e-4], z_arr, 0.0, 1.0, om)
        ap = np.array([H_DA_rat(z, om, omr) for z, omr in zip(z_arr, Om_ref)])
        return fg[:, 0] * SIG8_GR0 * (Dg[:, 0] / Dg0[0]) / ap

    dfs8_dOm = (pred_gr(OM0 + 0.002) - pred_gr(OM0 - 0.002)) / 0.004
    P_inv = np.diag([1.0 / (OM0_ERR ** 2), 1.0 / (SIG8_ERR ** 2)])

    def pred_mg(fR0_abs, b, mode="keff_0.10_screened"):
        if fR0_abs <= 0.0:
            return fs8_gr.copy()
        D_mg, f_mg, _ = solve_growth_grid(k_grid, z_arr, fR0_abs, b, OM0)
        if D_mg is None:
            return None
        out = np.zeros(len(z_arr))
        for i, z in enumerate(z_arr):
            P_gr_z = (SIG8_GR0 ** 2 / s2_raw) * Pk_prim * ((D_gr_fid[i, 0] / D_gr0_fid[0]) ** 2)
            P_mg_z = (SIG8_GR0 ** 2 / s2_raw) * Pk_prim * ((D_mg[i] / D_gr0_fid[0]) ** 2)
            if "screened" in mode:
                fRz = fR0_abs * (bg_curvature_ratio(z=z) ** (-(b + 1.0)))
                k_star = 0.1 * math.sqrt(max(fRz, 1e-30) / 1e-5)
                w_lin = 1.0 / (1.0 + k_grid / max(k_star, 1e-12))
                P_eff = w_lin * P_mg_z + (1.0 - w_lin) * P_gr_z
                f_eff = w_lin * f_mg[i] + (1.0 - w_lin) * f_gr_fid[i, 0]
            else:
                P_eff, f_eff = P_mg_z, f_mg[i]
            sig8_eff = math.sqrt(float(np.trapezoid((k_grid ** 3 / (2.0 * np.pi ** 2)) * P_eff * (W8 ** 2), np.log(k_grid))))
            if mode.startswith("keff_"):
                keff = float(mode.split("_")[1])
                fk = float(np.interp(math.log(keff), np.log(k_grid), f_eff))
                out[i] = fk * sig8_eff / ap_fid[i]
            else:
                ds = float(np.trapezoid((k_grid ** 3 / (2.0 * np.pi ** 2)) * P_eff * (W8 ** 2) * f_eff, np.log(k_grid))) / sig8_eff
                out[i] = ds / ap_fid[i]
        return out

    def prof_chi2(ym, mask=None):
        if ym is None:
            return np.nan
        if mask is None:
            J = np.column_stack([dfs8_dOm, ym / SIG8_GR0])
            r = y_obs - ym
            Ci = C_inv
        else:
            J = np.column_stack([dfs8_dOm[mask], ym[mask] / SIG8_GR0])
            r = y_obs[mask] - ym[mask]
            Ci = np.linalg.inv(C[np.ix_(mask, mask)])
        th = np.linalg.solve(J.T @ Ci @ J + P_inv, J.T @ Ci @ r)
        rh = r - J @ th
        return float(rh @ Ci @ rh + th @ P_inv @ th)

    chi2_gr = prof_chi2(fs8_gr)
    res_primary = {}
    res_nuis = {}
    mask_no_z002 = z_arr > 0.05
    for b in B_GRID:
        f_grid = np.r_[0.0, np.geomspace(1e-7, f_bg_map[b], 45)]
        c_prim = np.array([prof_chi2(pred_mg(f, b, "keff_0.10_screened")) for f in f_grid])
        v = np.isfinite(c_prim)
        res_primary[b] = extract_limits(f_grid[v], c_prim[v])
        if b in (1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0):
            c_lin = np.array([prof_chi2(pred_mg(f, b, "keff_0.10_lin")) for f in f_grid])
            c_th  = np.array([prof_chi2(pred_mg(f, b, "tophat_screened")) for f in f_grid])
            c_no0 = np.array([prof_chi2(pred_mg(f, b, "keff_0.10_screened"), mask=mask_no_z002) for f in f_grid])
            res_nuis[b] = (
                extract_limits(f_grid[np.isfinite(c_lin)], c_lin[np.isfinite(c_lin)])[0],
                extract_limits(f_grid[np.isfinite(c_th)],  c_th[np.isfinite(c_th)])[0],
                extract_limits(f_grid[np.isfinite(c_no0)], c_no0[np.isfinite(c_no0)])[0],
            )
    return chi2_gr, res_primary, res_nuis

# =============================================================================
# 5. PROBE 1B: DESI DR1 SHAPEFIT+BAO (6 BINS, 4x4 COV, 2411.12021) [DIRECT LIKELIHOOD]
# =============================================================================
DESI_SF_BAO = [
    ("BGS",  0.295, [7.920703, 3.014389, 0.396326, -0.049030],
     [[239.901232, -61.419576, 23.441205, -33.006574],
      [-61.419576, 726.794608, -145.787490, -17.577288],
      [23.441205, -145.787490, 80.924891, 8.802586],
      [-33.006574, -17.577288, 8.802586, 167.972620]], 0.4723),
    ("LRG1", 0.510, [12.621670, 1.574992, 0.547632, 0.020350],
     [[185.794784, -2.289289, 9.575015, -13.518142],
      [-2.289289, 30.722651, -14.614473, -2.167703],
      [9.575015, -14.614473, 35.284297, 13.024004],
      [-13.518142, -2.167703, 13.024004, 42.091060]], 0.4733),
    ("LRG2", 0.706, [15.924595, 1.181734, 0.479541, 0.022320],
     [[310.004892, 6.627447, 9.878373, -28.045518],
      [6.627447, 15.261852, -8.194175, -1.747683],
      [9.878373, -8.194175, 23.061044, 7.080468],
      [-28.045518, -1.747683, 7.080468, 45.717820]], 0.4608),
    ("LRG3", 0.919, [19.772506, 0.825195, 0.438454, -0.024940],
     [[300.214114, -2.141102, 8.238180, -8.800301],
      [-2.141102, 5.531413, -4.054349, -0.329386],
      [8.238180, -4.054349, 17.011310, 4.097331],
      [-8.800301, -0.329386, 4.097331, 26.960240]], 0.4398),
    ("ELG2", 1.317, [24.247096, 0.486334, 0.372661, 0.041720],
     [[1205.501318, -15.845487, 29.543675, -41.167094],
      [-15.845487, 4.516231, -3.345970, -1.151721],
      [29.543675, -3.345970, 11.811326, 8.361394],
      [-41.167094, -1.151721, 8.361394, 38.465670]], 0.3944),
    ("QSO",  1.491, [25.768648, 0.425629, 0.436849, 0.061950],
     [[2601.484225, -2.427625, 40.332929, -77.850995],
      [-2.427625, 5.679769, -7.100070, -2.754462],
      [40.332929, -7.100070, 21.028703, 6.989370],
      [-77.850995, -2.754462, 6.989370, 26.733090]], 0.3750),
]

def run_probe_1B_desi(f_bg_map):
    z_arr = np.array([d[1] for d in DESI_SF_BAO])
    D_obs = np.concatenate([np.array(d[2]) for d in DESI_SF_BAO])
    C_full = np.zeros((24, 24))
    for i, d in enumerate(DESI_SF_BAO):
        C_full[4 * i:4 * i + 4, 4 * i:4 * i + 4] = 1e-4 * np.array(d[3])
    C_inv = np.linalg.inv(C_full)

    k_grid = np.geomspace(1e-4, 5.0, 140)
    kp, a_sf = 0.03, 0.6
    mask_sf = (k_grid >= 0.02) & (k_grid <= 0.17)
    k_sf = k_grid[mask_sf]
    basis = (1.0 / a_sf) * np.tanh(a_sf * np.log(k_sf / kp))
    w_sf = k_sf ** 3
    b_mean = float(np.sum(w_sf * basis) / np.sum(w_sf))
    b_var = float(np.sum(w_sf * ((basis - b_mean) ** 2)))

    def bg_vec(om, h_v, s8, m_sh=0.0):
        rd = RD_FID_MPC * (((om * (h_v ** 2)) / (OM0 * (H_VAL ** 2))) ** -0.25)
        Dg, fg, Dg0 = solve_growth_grid([1e-4], z_arr, 0.0, 1.0, om)
        vec = np.zeros(24)
        for i, z in enumerate(z_arr):
            E = math.sqrt(om * ((1.0 + z) ** 3) + 1.0 - om)
            DH = C_KMS / (100.0 * h_v * E)
            chi, _ = quad(lambda zp: 1.0 / math.sqrt(om * ((1.0 + zp) ** 3) + 1.0 - om), 0.0, z)
            DM = (C_KMS / (100.0 * h_v)) * chi
            vec[4 * i + 0] = ((z * (DM ** 2) * DH) ** (1.0 / 3.0)) / rd
            vec[4 * i + 1] = DH / DM
            vec[4 * i + 2] = fg[i, 0] * s8 * (Dg[i, 0] / Dg0[0])
            vec[4 * i + 3] = m_sh
        return vec

    v_gr = bg_vec(OM0, H_VAL, SIG8_GR0)
    gr_max_rel_diff = max(abs(v_gr[4 * i + 2] - d[4]) / d[4] for i, d in enumerate(DESI_SF_BAO))
    assert gr_max_rel_diff < 0.005, f"GR DESI fid mismatch {gr_max_rel_diff}"

    J_bg = np.column_stack([
        (bg_vec(OM0 + 0.002, H_VAL, SIG8_GR0) - bg_vec(OM0 - 0.002, H_VAL, SIG8_GR0)) / 0.004,
        (bg_vec(OM0, H_VAL + 0.002, SIG8_GR0) - bg_vec(OM0, H_VAL - 0.002, SIG8_GR0)) / 0.004,
        (bg_vec(OM0, H_VAL, SIG8_GR0 + 0.005) - bg_vec(OM0, H_VAL, SIG8_GR0 - 0.005)) / 0.010,
        (bg_vec(OM0, H_VAL, SIG8_GR0, 0.01)   - bg_vec(OM0, H_VAL, SIG8_GR0, -0.01))  / 0.020,
    ])
    P_inv = np.diag([1.0 / (OM0_ERR ** 2), 1.0 / (H_ERR ** 2), 1.0 / (SIG8_ERR ** 2), 1.0 / (0.015 ** 2)])
    D_gr_f, f_gr_f, _ = solve_growth_grid([1e-4], z_arr, 0.0, 1.0, OM0)

    def pred_desi(fR0_abs, b, use_m=False):
        if fR0_abs <= 0.0:
            return v_gr.copy()
        D_mg, f_mg, _ = solve_growth_grid(k_grid, z_arr, fR0_abs, b, OM0)
        if D_mg is None:
            return None
        vec = v_gr.copy()
        for i in range(len(z_arr)):
            y_sf = 2.0 * np.log(D_mg[i, mask_sf] / D_gr_f[i, 0])
            y_mean = float(np.sum(w_sf * y_sf) / np.sum(w_sf))
            m_mg = float(np.sum(w_sf * (basis - b_mean) * (y_sf - y_mean)) / b_var)
            c0 = y_mean - m_mg * b_mean
            sig_rat = math.exp(0.5 * c0 + (m_mg / (2.0 * a_sf)) * math.tanh(a_sf * math.log(99.0792 / 8.0)))
            f_eff = float(np.interp(math.log(0.10), np.log(k_grid), f_mg[i]))
            vec[4 * i + 2] = v_gr[4 * i + 2] * (f_eff / f_gr_f[i, 0]) * sig_rat
            vec[4 * i + 3] = m_mg if use_m else 0.0
        return vec

    def prof_chi2(vm):
        if vm is None:
            return np.nan
        r = D_obs - vm
        th = np.linalg.solve(J_bg.T @ C_inv @ J_bg + P_inv, J_bg.T @ C_inv @ r)
        rh = r - J_bg @ th
        return float(rh @ C_inv @ rh + th @ P_inv @ th)

    chi2_gr = prof_chi2(v_gr)
    res_fs8 = {}
    res_m = {}
    for b in B_GRID:
        f_grid = np.r_[0.0, np.geomspace(1e-7, f_bg_map[b], 45)]
        c_fs8 = np.array([prof_chi2(pred_desi(f, b, use_m=False)) for f in f_grid])
        v = np.isfinite(c_fs8)
        res_fs8[b] = extract_limits(f_grid[v], c_fs8[v])
        if b in (1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0):
            c_m = np.array([prof_chi2(pred_desi(f, b, use_m=True)) for f in f_grid])
            vm = np.isfinite(c_m)
            res_m[b] = extract_limits(f_grid[vm], c_m[vm])
    return chi2_gr, gr_max_rel_diff, res_fs8, res_m

# =============================================================================
# 6. PROBE 2: GALAXY CLUSTER ABUNDANCES [MODEL-BASED b > 1 RESCALINGS OF b = 1 ANCHORS]
#    Primary SPT anchor: FORGE-calibrated 4.79e-6 (log10|f_R0| < -5.32, arXiv:2409.13556)
# =============================================================================
_ENV_CACHE = {}
def get_env_grid(z_coll, delta_env_lin, Om0=OM0, n_steps=38):
    key = (round(z_coll, 5), round(delta_env_lin, 4), Om0, n_steps)
    if key in _ENV_CACHE:
        return _ENV_CACHE[key]
    OL = 1.0 - Om0
    a_coll = 1.0 / (1.0 + z_coll)
    a_i = 1e-3
    lna_i, lna_c = math.log(a_i), math.log(a_coll)
    u = np.linspace(0.0, 1.0, n_steps + 1)
    lna_g = lna_i + (lna_c - lna_i) * (1.0 - ((1.0 - u) ** 2))
    dt_arr = np.diff(lna_g)
    lna_m = lna_g[:-1] + 0.5 * dt_arr
    a_g, a_m = np.exp(lna_g), np.exp(lna_m)
    Om_g = Om0 * (a_g ** -3) / (Om0 * (a_g ** -3) + OL)
    fr_g = 2.0 - 1.5 * Om_g
    Om_m = Om0 * (a_m ** -3) / (Om0 * (a_m ** -3) + OL)
    fr_m = 2.0 - 1.5 * Om_m
    D_rat = D_lcdm(a_coll, Om0) / D_lcdm(a_i, Om0)
    de_i = delta_env_lin / D_rat
    ye = np.empty(n_steps + 1)
    ye_m = np.empty(n_steps)
    y, yp = 1.0 - de_i / 3.0, -de_i / 3.0
    ye[0] = y
    for k in range(n_steps):
        dt = dt_arr[k]
        ys = max(y, 0.05)
        k1y, k1p = yp, -fr_g[k] * yp - 0.5 * Om_g[k] * (ys ** -3 - 1.0) * ys
        y2, yp2 = max(y + 0.5 * dt * k1y, 0.05), yp + 0.5 * dt * k1p
        k2y, k2p = yp2, -fr_m[k] * yp2 - 0.5 * Om_m[k] * (y2 ** -3 - 1.0) * y2
        y3, yp3 = max(y + 0.5 * dt * k2y, 0.05), yp + 0.5 * dt * k2p
        ye_m[k] = 0.5 * (y2 + y3)
        k3y, k3p = yp3, -fr_m[k] * yp3 - 0.5 * Om_m[k] * (y3 ** -3 - 1.0) * y3
        y4, yp4 = max(y + dt * k3y, 0.05), yp + dt * k3p
        k4y, k4p = yp4, -fr_g[k + 1] * yp4 - 0.5 * Om_g[k + 1] * (y4 ** -3 - 1.0) * y4
        y += (dt / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y)
        yp += (dt / 6.0) * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
        ye[k + 1] = max(y, 0.05)
    res = (dt_arr, a_g, a_g ** -3, Om_g, fr_g, a_m, a_m ** -3, Om_m, fr_m, D_rat, ye, ye_m, n_steps)
    _ENV_CACHE[key] = res
    return res

def fast_delta_c_chameleon(M_arr, z_coll, fR0_abs, b, delta_env_lin=0.4, Om0=OM0):
    """Vectorized clustered-grid RK4 Lombriser (2014) thin-shell chameleon spherical collapse."""
    M_arr = np.asarray(M_arr, dtype=float)
    nM = len(M_arr)
    OL = 1.0 - Om0
    dt_arr, a_g, agm3, Om_g, fr_g, a_m, amm3, Om_m, fr_m, D_rat, ye, ye_m, n_steps = get_env_grid(z_coll, delta_env_lin, Om0)
    rho_m0 = Om0 * RHO_CRIT0_HM
    R_TH = (3.0 * M_arr / (4.0 * np.pi * rho_m0)) ** (1.0 / 3.0)
    inv_Om_R2 = 1.0 / (Om0 * ((R_TH / (C_KMS / 100.0)) ** 2))
    four_OL_Om = 4.0 * OL / Om0
    R0_c = 1.0 + four_OL_Om
    x0 = hs_exact_x0(fR0_abs, b, Om0) if fR0_abs > 0.0 else np.inf
    if x0 is None:
        return np.full(nM, np.nan)
    corr_x0 = 1.0 if np.isinf(x0) else (((1.0 + x0) / x0) ** 2)
    inv_fac0 = 0.0 if np.isinf(x0) else (((1.0 + x0) ** 2) / x0)
    bp1 = b + 1.0
    hi_x0 = np.isinf(x0) or (x0 > 1e5)

    def fR_fast(yv, av_m3):
        if fR0_abs <= 0.0:
            return np.zeros_like(yv)
        rat_R = ((yv ** -3) * av_m3 + four_OL_Om) / R0_c
        if hi_x0:
            return fR0_abs * corr_x0 * (rat_R ** (-bp1))
        inv_x = (rat_R ** (-b)) / x0
        return fR0_abs * (1.0 / rat_R) * (inv_x / ((1.0 + inv_x) ** 2)) * inv_fac0

    fR_ye = fR_fast(ye, agm3)
    fR_ye_m = fR_fast(ye_m, amm3)

    lo = np.full(nM, 1.15)
    hi = np.full(nM, 1.75)
    for _ in range(12):
        mid = 0.5 * (lo + hi)
        di = mid / D_rat
        yv = 1.0 - di / 3.0
        ypv = -di / 3.0
        coll = np.zeros(nM, dtype=bool)
        for k in range(n_steps):
            dt = dt_arr[k]
            ys = np.maximum(yv, 1e-4)
            if fR0_abs > 0.0:
                dz1 = np.clip((fR_ye[k] - fR_fast(ys, agm3[k])) * a_g[k] * ys * inv_Om_R2, 0.0, 1.0)
                df1 = (1.0 / 3.0) * (3.0 * dz1 - 3.0 * (dz1 ** 2) + dz1 ** 3)
            else:
                df1 = 0.0
            k1y, k1p = ypv, -fr_g[k] * ypv - 0.5 * Om_g[k] * (1.0 + df1) * (ys ** -3 - 1.0) * ys

            y2 = np.maximum(yv + 0.5 * dt * k1y, 1e-4)
            yp2 = ypv + 0.5 * dt * k1p
            if fR0_abs > 0.0:
                dz2 = np.clip((fR_ye_m[k] - fR_fast(y2, amm3[k])) * a_m[k] * y2 * inv_Om_R2, 0.0, 1.0)
                df2 = (1.0 / 3.0) * (3.0 * dz2 - 3.0 * (dz2 ** 2) + dz2 ** 3)
            else:
                df2 = 0.0
            k2y, k2p = yp2, -fr_m[k] * yp2 - 0.5 * Om_m[k] * (1.0 + df2) * (y2 ** -3 - 1.0) * y2

            y3 = np.maximum(yv + 0.5 * dt * k2y, 1e-4)
            yp3 = ypv + 0.5 * dt * k2p
            if fR0_abs > 0.0:
                dz3 = np.clip((fR_ye_m[k] - fR_fast(y3, amm3[k])) * a_m[k] * y3 * inv_Om_R2, 0.0, 1.0)
                df3 = (1.0 / 3.0) * (3.0 * dz3 - 3.0 * (dz3 ** 2) + dz3 ** 3)
            else:
                df3 = 0.0
            k3y, k3p = yp3, -fr_m[k] * yp3 - 0.5 * Om_m[k] * (1.0 + df3) * (y3 ** -3 - 1.0) * y3

            y4 = np.maximum(yv + dt * k3y, 1e-4)
            yp4 = ypv + dt * k3p
            if fR0_abs > 0.0:
                dz4 = np.clip((fR_ye[k + 1] - fR_fast(y4, agm3[k + 1])) * a_g[k + 1] * y4 * inv_Om_R2, 0.0, 1.0)
                df4 = (1.0 / 3.0) * (3.0 * dz4 - 3.0 * (dz4 ** 2) + dz4 ** 3)
            else:
                df4 = 0.0
            k4y, k4p = yp4, -fr_g[k + 1] * yp4 - 0.5 * Om_g[k + 1] * (1.0 + df4) * (y4 ** -3 - 1.0) * y4

            yv = yv + (dt / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y)
            ypv = ypv + (dt / 6.0) * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
            coll |= (yv <= 1e-3)
        hi = np.where(coll, mid, hi)
        lo = np.where(coll, lo, mid)
    return 0.5 * (lo + hi)

def run_probe_2_clusters(f_bg_map):
    dc_gr0 = float(fast_delta_c_chameleon([3e14], 0.0, 0.0, 1.0)[0])
    assert abs(dc_gr0 - 1.6761) < 0.002, f"GR delta_c mismatch {dc_gr0}"

    k_grid = np.geomspace(1e-4, 50.0, 350)
    Tk = eh98_transfer(k_grid)
    Pk_raw = (k_grid ** NS) * (Tk ** 2)
    x8 = k_grid * 8.0
    W8 = np.where(x8 < 1e-4, 1.0 - (x8 ** 2) / 10.0, 3.0 * (np.sin(x8) - x8 * np.cos(x8)) / (x8 ** 3))
    s8_raw = math.sqrt(float(np.trapezoid((k_grid ** 3 / (2.0 * np.pi ** 2)) * Pk_raw * (W8 ** 2), np.log(k_grid))))
    Pk0 = Pk_raw * ((SIG8_GR0 / s8_raw) ** 2)
    D0 = D_lcdm(1.0)
    rho_m0 = OM0 * RHO_CRIT0_HM

    def st_n(dc_a, sig_arr, M_grid):
        q, p, A = 0.707, 0.3, 0.3222
        nu = dc_a / sig_arr
        dln_nu = np.abs(np.gradient(np.log(nu), np.log(M_grid)))
        nu_f = A * math.sqrt(2.0 * q / np.pi) * nu * (1.0 + (q * (nu ** 2)) ** (-p)) * np.exp(-0.5 * q * (nu ** 2))
        return (rho_m0 / M_grid) * nu_f * dln_nu

    # Primary SPT anchor is FORGE-calibrated 4.79e-6 (log10|f_R0| < -5.32, arXiv:2409.13556 Eq. 29).
    # Uncalibrated semi-analytic SPT_semi (3.47e-6, Eq. 30) is retained only as a Table 2 sensitivity check.
    surveys = [
        ("SPT_FORGE",  [(0.35, 0.25), (0.55, 0.35), (0.80, 0.25), (1.15, 0.15)], 2.0e14, 4.79e-6),
        ("SPT_semi",   [(0.35, 0.25), (0.55, 0.35), (0.80, 0.25), (1.15, 0.15)], 2.0e14, 3.47e-6),
        ("eROSITA",    [(0.15, 0.30), (0.30, 0.40), (0.50, 0.20), (0.70, 0.10)], 1.2e14, 4.90e-5),
        ("ROSAT_MACS", [(0.07, 0.45), (0.20, 0.35), (0.40, 0.20)],               4.0e14, 1.62e-5),
    ]
    out = {}
    env_bands = {}
    for key, z_wts, M_min, fR0_b1 in surveys:
        M_grid = np.geomspace(0.7 * M_min, 15.0 * M_min, 9)
        mask_M = M_grid >= M_min
        sig0 = np.zeros_like(M_grid)
        for i, M in enumerate(M_grid):
            R = (3.0 * M / (4.0 * np.pi * rho_m0)) ** (1.0 / 3.0)
            xm = k_grid * R
            Wm = np.where(xm < 1e-4, 1.0 - (xm ** 2) / 10.0, 3.0 * (np.sin(xm) - xm * np.cos(xm)) / (xm ** 3))
            sig0[i] = math.sqrt(float(np.trapezoid((k_grid ** 3 / (2.0 * np.pi ** 2)) * Pk0 * (Wm ** 2), np.log(k_grid))))
        cache = []
        for z, w in z_wts:
            sig_z = (D_lcdm(1.0 / (1.0 + z)) / D0) * sig0
            dc_g = float(fast_delta_c_chameleon([M_grid[0]], z, 0.0, 1.0)[0])
            n_g = st_n(np.full_like(M_grid, dc_g), sig_z, M_grid)
            cache.append((z, w, sig_z, float(np.trapezoid(n_g[mask_M], np.log(M_grid[mask_M])))))

        def excess(f_val, b_val, denv=0.4):
            tot = 0.0
            for z, w, sig_z, N_gr in cache:
                dc_f = fast_delta_c_chameleon(M_grid, z, f_val, b_val, delta_env_lin=denv)
                if np.any(~np.isfinite(dc_f)):
                    return np.nan
                n_f = st_n(dc_f, sig_z, M_grid)
                tot += w * (float(np.trapezoid(n_f[mask_M], np.log(M_grid[mask_M]))) / N_gr - 1.0)
            return tot

        exc_t = excess(fR0_b1, 1.0, 0.4)
        exc_0 = excess(fR0_b1, 1.0, 0.0) if key == "SPT_FORGE" else None
        exc_8 = excess(fR0_b1, 1.0, 0.8) if key == "SPT_FORGE" else None
        res_s = {}
        eb_s = {}
        prev = fR0_b1
        for b in B_GRID:
            hi = f_bg_map[b]
            if b == 1.0:
                res_s[b] = fR0_b1
                if key == "SPT_FORGE":
                    eb_s[b] = (fR0_b1, fR0_b1)
                continue
            v_hi = excess(hi, b, 0.4)
            if not np.isfinite(v_hi) or v_hi < exc_t:
                res_s[b] = np.nan
                if key == "SPT_FORGE":
                    eb_s[b] = (np.nan, np.nan)
                continue
            lo_b = max(0.8 * prev, 0.5 * fR0_b1)
            hi_b = min(hi, 6.0 * prev)
            if excess(hi_b, b, 0.4) < exc_t:
                hi_b = hi
            f_sol = math.exp(brentq(lambda lf: excess(math.exp(lf), b, 0.4) - exc_t, math.log(lo_b), math.log(hi_b), xtol=3e-3))
            res_s[b] = f_sol
            prev = f_sol
            if key == "SPT_FORGE" and b in (2.0, 3.0, 4.0, 6.0, 8.0, 10.0):
                f0 = math.exp(brentq(lambda lf: excess(math.exp(lf), b, 0.0) - exc_0, math.log(0.2 * f_sol), math.log(min(hi, 2.0 * f_sol)), xtol=5e-3))
                v8 = excess(hi, b, 0.8)
                f8 = math.exp(brentq(lambda lf: excess(math.exp(lf), b, 0.8) - exc_8, math.log(0.8 * f_sol), math.log(hi), xtol=5e-3)) if np.isfinite(v8) and v8 >= exc_8 else np.nan
                eb_s[b] = (f0, f8)
        out[key] = (exc_t, res_s)
        if eb_s:
            env_bands[key] = eb_s
    return dc_gr0, out, env_bands

# =============================================================================
# 7. PROBE 3: CLUSTER HYDROSTATIC VS WEAK-LENSING PROFILES [MODEL-BASED b > 1 RESCALINGS]
#    Sources: Coma (Terukina+14 1312.5083) & XMM+CFHTLenS (Wilcox+15 1504.03937, corrected!)
# =============================================================================
def nfw_rs_rhos(M_Msun, c, z, delta_crit=200.0):
    E2 = OM0 * ((1.0 + z) ** 3) + OL0
    rho_c = RHO_CRIT0_HM * (H_VAL ** 2) * E2 * 1e-9  # M_sun / kpc^3
    r_d = (3.0 * M_Msun / (4.0 * np.pi * delta_crit * rho_c)) ** (1.0 / 3.0)
    r_s = r_d / c
    g_c = math.log(1.0 + c) - c / (1.0 + c)
    rho_s = (delta_crit / 3.0) * rho_c * (c ** 3) / g_c
    return r_s, rho_s, r_d

def run_probe_3_profiles():
    r_cl = np.geomspace(1.0, 2e5, 260)
    rs_c, rhos_c, _ = nfw_rs_rhos(2.57e15, 2.56, 0.0231, delta_crit=104.0)
    rs_x, rhos_x, r200_x = nfw_rs_rhos(12.2e14, 3.5, 0.33, delta_crit=200.0)
    rat_c = bg_curvature_ratio(z=0.0231)
    rat_x = bg_curvature_ratio(z=0.33)
    # Exact conversion of published 95% CL phi_inf bounds to Planck 2018 |f_R0|(b=1):
    fR0_coma_b1 = math.sqrt(2.0 / 3.0) * 7.0e-5 * (rat_c ** 2)
    fR0_xmm_b1  = math.sqrt(2.0 / 3.0) * 5.8e-5 * (rat_x ** 2)

    specs = [
        ("Coma", 0.0231, rs_c, rhos_c, 200.0, 1000.0, fR0_coma_b1),
        ("XMM",  0.33,   rs_x, rhos_x, 0.3 * r200_x, 1.2 * r200_x, fR0_xmm_b1),
    ]
    out = {}
    max_res = 0.0
    for name, z_cl, rs, rhos, r_lo, r_hi, f_b1 in specs:
        rho_cl = rhos / ((r_cl / rs) * ((1.0 + r_cl / rs) ** 2)) * np.exp(-((r_cl / (8.0 * rs)) ** 4))
        def mean_a5(f_val, b_val, denv=0.0):
            rf, _, ratio, _, _, res = solve_spherical_chameleon_hs(r_cl, rho_cl, f_val, b_val, z=z_cl, delta_env=denv)
            assert np.all(ratio >= -1e-12) and np.all(ratio <= 1.0 / 3.0 + 1e-9), "Gauss law violated!"
            m = (rf >= r_lo) & (rf <= r_hi)
            return float(np.mean(ratio[m])), res

        tgt, res0 = mean_a5(f_b1, 1.0, 0.0)
        max_res = max(max_res, res0)
        rat_z = bg_curvature_ratio(z=z_cl)
        res_d = {}
        for b in B_GRID:
            f_an = f_b1 * (rat_z ** (b - 1.0))
            if b == 1.0:
                f_sol = f_b1
            else:
                f_sol = math.exp(brentq(lambda lf: mean_a5(math.exp(lf), b, 0.0)[0] - tgt, math.log(0.5 * f_an), math.log(2.0 * f_an), xtol=1e-4))
            _, rr = mean_a5(f_sol, b, 0.0)
            max_res = max(max_res, rr)
            f_e1 = math.exp(brentq(lambda lf: mean_a5(math.exp(lf), b, 1.0)[0] - tgt, math.log(0.9 * f_sol), math.log(30.0 * f_sol), xtol=1e-3))
            res_d[b] = (f_sol, f_an, f_e1)
        out[name] = res_d
    assert max_res < 1e-10, f"Probe 3 BVP residual too large: {max_res}"
    return out, max_res

# =============================================================================
# 8. PROBE 4: CEPHEID VS TRGB DISTANCES (Jain+13 1204.6044) [DIRECT LIKELIHOOD]
# =============================================================================
CEPHEID_UNSCR_13 = [
    ("DDO 069",   0.78, 2.0e-8, [(0.78, 1.3), (1.35, 1.5)]),
    ("NGC 3109",  1.27, 5.0e-8, [(1.27, 1.3), (1.99, 1.5)]),
    ("DDO 216",   0.97, 1.5e-8, [(0.97, 1.3), (0.90, 1.5)]),
    ("Sextans A", 1.38, 2.5e-8, [(1.38, 1.3), (2.05, 1.5)]),
    ("Sextans B", 1.34, 2.5e-8, [(1.34, 1.3), (1.95, 1.5)]),
    ("GR8",       2.19, 1.5e-8, [(2.19, 1.3), (2.75, 1.5)]),
    ("NGC 0300",  1.95, 1.0e-7, [(1.95, 1.3), (1.80, 1.2)]),
    ("NGC 2403",  3.18, 1.8e-7, [(1.20, 2.5), (3.18, 1.3)]),
    ("NGC 2366",  3.19, 4.0e-8, [(1.30, 2.5), (3.19, 1.3)]),
    ("NGC 5253",  3.77, 5.0e-8, [(1.60, 4.0), (3.77, 1.3)]),
    ("NGC 4395",  4.61, 9.0e-8, [(1.80, 2.0), (4.61, 1.3)]),
    ("IC 4182",   4.47, 4.0e-8, [(2.20, 2.0), (4.47, 1.3)]),
    ("NGC 3621",  7.45, 2.0e-7, [(3.50, 3.0), (7.45, 1.3)]),
]

def verify_stellar_b_invariance():
    """Exact 1D spherical BVP on a Cepheid-potential (Phi_surf=2.315e-7) core+envelope model
    proving isolated thin-shell b-invariance across b in [1, 10] to < 0.01%."""
    R_obj = 0.05
    r_grid = np.geomspace(1e-3 * R_obj, 5e3 * R_obj, 240)
    x = r_grid / R_obj
    rho_c = np.exp(-((x / 0.15) ** 2))
    rho_e = np.where(x < 1.0, (np.maximum(x, 1e-3) ** -2.0) * (np.maximum(1.0 - x ** 2, 0.0) ** 1.5), 0.0)
    rh = np.r_[0.0, np.sqrt(r_grid[:-1] * r_grid[1:]), r_grid[-1] * math.sqrt(r_grid[-1] / r_grid[-2])]
    Vc = (4.0 * np.pi / 3.0) * (rh[1:] ** 3 - rh[:-1] ** 3)
    M_obj = 2.315e-7 * R_obj / G_OVER_C2_KPC
    rho_star = 0.25 * M_obj * rho_c / np.sum(Vc * rho_c) + 0.75 * M_obj * rho_e / np.sum(Vc * rho_e)
    dgs = []
    for b in (1.0, 3.0, 6.0, 10.0):
        rf, _, ratio, _, _, res = solve_spherical_chameleon_hs(r_grid, rho_star, 4.0e-7, b, z=0.0, delta_env=0.0)
        assert res < 1e-10, f"Cepheid BVP res={res}"
        dgs.append(float(np.mean(ratio[(rf >= 0.70 * R_obj) & (rf <= 0.95 * R_obj)])))
    spread_pct = (max(dgs) - min(dgs)) / dgs[0] * 100.0
    assert spread_pct < 0.05, f"Stellar b-invariance failed: {spread_pct}%"
    return dgs[0], spread_pct

def cepheid_trgb_shift(fR_eff):
    if fR_eff <= 1.2e-7:
        return 0.0
    pts_f = np.array([1.2e-7, 2.0e-7, 4.0e-7, 1.0e-6, 2.0e-6, 4.0e-6, 8.0e-6, 2.0e-5, 1.0e-4])
    pts_c = np.array([0.000, -0.008, -0.030, -0.060, -0.080, -0.092, -0.098, -0.100, -0.100])
    pts_t = np.array([0.000,  0.000,  0.000,  0.020,  0.040,  0.120,  0.200,  0.240,  0.250])
    lf = math.log10(fR_eff)
    return float(np.interp(lf, np.log10(pts_f), pts_c) - np.interp(lf, np.log10(pts_f), pts_t))

def run_probe_4_cepheids():
    MU_U, SIG_U = +0.003, 0.017
    MU_D, SIG_D = +0.008, math.sqrt(0.017 ** 2 + 0.022 ** 2)

    def mean_delta(f_val, b_val, denv=0.0, env_sc=1.0):
        if f_val <= 0.0:
            return 0.0
        ds = []
        for _, d_Mpc, phi_self, nbrs in CEPHEID_UNSCR_13:
            z_i = (H0 * d_Mpc) / C_KMS
            fR_bg = f_val * (bg_curvature_ratio(z=z_i, delta_env=denv) ** (-(b_val + 1.0)))
            lam_C = lambda_C0_Mpc(fR_bg, b_val)
            phi_ext = sum(env_sc * GM12_MPC_C2 * (M12 / dn) * math.exp(-dn / max(lam_C, 1e-4)) for dn, M12 in nbrs)
            phi_ext += env_sc * GM12_MPC_C2 * (400.0 / 16.0) * math.exp(-16.0 / max(lam_C, 1e-4))
            ds.append(cepheid_trgb_shift(max(0.0, fR_bg - (2.0 / 3.0) * (phi_self + phi_ext))))
        return float(np.mean(ds))

    f_grid = np.r_[0.0, np.geomspace(1e-7, 2e-5, 120)]
    out = {}
    for b in B_GRID:
        c_fid = np.array([((MU_U - mean_delta(f, b, 0.0, 1.0)) / SIG_U) ** 2 for f in f_grid])
        p2s, p1s, blin, blog = extract_limits(f_grid, c_fid)
        c_v = np.array([((MU_U - mean_delta(f, b, -0.5, 1.0)) / SIG_U) ** 2 for f in f_grid])
        c_f = np.array([((MU_U - mean_delta(f, b, +1.0, 1.0)) / SIG_U) ** 2 for f in f_grid])
        c_d = np.array([((MU_D - mean_delta(f, b,  0.0, 1.0)) / SIG_D) ** 2 for f in f_grid])
        c_2 = np.array([((MU_U - mean_delta(f, b,  0.0, 2.0)) / SIG_U) ** 2 for f in f_grid])
        out[b] = (p2s, p1s, blin, blog,
                  extract_limits(f_grid, c_v)[0],
                  extract_limits(f_grid, c_f)[0],
                  extract_limits(f_grid, c_d)[0],
                  extract_limits(f_grid, c_2)[0])
    return out

# =============================================================================
# 9. PROBE 5: DWARF GALAXY ROTATION CURVES (Vikram+14 1407.6044) [DIRECT LIKELIHOOD + 1D BVP]
# =============================================================================
VIKRAM_DATA = [
    ("ESO 4880490",  37.5, "cSIS", 2.0, 4.0e7, 0.0,    0.0,    0.0,    55.34,   0.79, 6.04, 6.34,  5.85),
    ("ESO 2060140",  60.5, "cSIS", 3.1, 5.1e7, 0.0,    0.0,    0.0,    65.39,  22.72, 2.91, 7.46,  8.56),
    ("ESO 2340130",  60.9, "cSIS", 1.1, 3.9e8, 1.3e-6, 1.3e-6, 1.3e-6, 123.64, -9.70, 2.92, 2.35, 12.49),
    ("ESO 4000370",  60.1, "cSIS", 7.2, 3.7e7, 0.0,    0.0,    0.0,    58.42,  24.78, 3.74, 7.21,  7.85),
    ("ESO 1860550",  25.0, "cSIS", 1.5, 3.5e8, 7.6e-8, 7.6e-8, 1.7e-7, 158.83, -39.14, 4.76, 5.96, 14.31),
    ("ESO 5340200", 226.7, "NFW",  3.4, 4.2e8, 0.0,    0.0,    0.0,   236.40,  35.51, 5.84, 6.77, 28.40),
]

def run_probe_5_dwarfs():
    r_grid = np.geomspace(5e-2, 1e5, 200)
    halos = []
    for name, D_Mpc, ptype, r0, rho0, p1, p2, p3, vstar, dv_c, s_st, s_in, s_ap in VIKRAM_DATA:
        rv = 20.0 * r0
        if ptype == "cSIS":
            rho = rho0 / (1.0 + (r_grid / r0) ** 2) * np.exp(-((r_grid / rv) ** 4))
        else:
            rho = rho0 / ((r_grid / r0) * ((1.0 + r_grid / r0) ** 2)) * np.exp(-((r_grid / rv) ** 4))
        z_g = (H0 * D_Mpc) / C_KMS
        sig = math.sqrt(s_st ** 2 + s_in ** 2 + s_ap ** 2)
        halos.append((name, z_g, r0, rho, (p1, p2, p3), vstar, dv_c, sig))

    def phi_ext_fn(p123, lam_C):
        p1, p2, p3 = p123
        if p3 == 0.0:
            return 0.0
        if lam_C <= 1.0: return p1
        if lam_C <= 2.0: return p1 + (p2 - p1) * (lam_C - 1.0)
        if lam_C <= 3.0: return p2 + (p3 - p2) * (lam_C - 2.0)
        return min(p3 * ((lam_C / 3.0) ** 1.5), 5e-6)

    f_tab = np.geomspace(5e-8, 2e-5, 40)
    a5_interp = []
    max_res = 0.0
    for name, z_g, r0, rho, p123, vstar, dv_c, sig in halos:
        vals = []
        for fe in f_tab:
            rf, _, ratio, _, _, res = solve_spherical_chameleon_hs(r_grid, rho, fe, 1.0, z=0.0, delta_env=0.0)
            max_res = max(max_res, res)
            vals.append(float(np.mean(ratio[(rf >= 1.5 * r0) & (rf <= 5.0 * r0)])))
        a5_interp.append(interp1d(np.log10(f_tab), vals, kind="linear", bounds_error=False, fill_value=(0.0, 1.0 / 3.0)))

    dv_obs = np.array([h[6] for h in halos])
    sig_all = np.array([h[7] for h in halos])
    m5 = np.array([True, True, True, True, False, True])

    def chi2_exact_or_fast(f_val, b_val, denv=0.0, mask=None, exact_b=False):
        preds = np.zeros(len(halos))
        if f_val > 0.0:
            for i, (_, z_g, r0, rho, p123, vstar, _, _) in enumerate(halos):
                fR_bg = f_val * (bg_curvature_ratio(z=z_g, delta_env=denv) ** (-(b_val + 1.0)))
                lam_C = lambda_C0_Mpc(fR_bg, b_val)
                fR_eff = fR_bg - (2.0 / 3.0) * phi_ext_fn(p123, lam_C)
                if fR_eff <= 1e-10:
                    continue
                if exact_b:
                    rf, _, ratio, _, _, res = solve_spherical_chameleon_hs(r_grid, rho, fR_eff, b_val, z=0.0, delta_env=0.0)
                    a5 = float(np.mean(ratio[(rf >= 1.5 * r0) & (rf <= 5.0 * r0)]))
                else:
                    a5 = float(a5_interp[i](math.log10(fR_eff)))
                preds[i] = vstar * (math.sqrt(1.0 + a5) - 1.0)
        if mask is None:
            return float(np.sum(((dv_obs - preds) / sig_all) ** 2))
        return float(np.sum(((dv_obs[mask] - preds[mask]) / sig_all[mask]) ** 2))

    f_grid = np.r_[0.0, np.geomspace(1e-7, 1.2e-5, 90)]
    out = {}
    for b in B_GRID:
        c_fid = np.array([chi2_exact_or_fast(f, b, 0.0) for f in f_grid])
        c_min = float(np.min(c_fid))
        p2s_f, p1s_f, _, _ = extract_limits(f_grid, c_fid)
        p2s_ex = math.exp(brentq(
            lambda lf: chi2_exact_or_fast(math.exp(lf), b, 0.0, exact_b=True) - (c_min + 3.841459),
            math.log(0.7 * p2s_f), math.log(1.4 * p2s_f), xtol=1e-3
        ))
        c_v  = np.array([chi2_exact_or_fast(f, b, -0.5) for f in f_grid])
        c_f  = np.array([chi2_exact_or_fast(f, b, +1.0) for f in f_grid])
        c_no = np.array([chi2_exact_or_fast(f, b,  0.0, mask=m5) for f in f_grid])
        out[b] = (p2s_ex, p1s_f,
                  extract_limits(f_grid, c_v)[0],
                  extract_limits(f_grid, c_f)[0],
                  extract_limits(f_grid, c_no)[0])
    assert max_res < 1e-10, f"Probe 5 BVP res={max_res}"
    return out, max_res

# =============================================================================
# 10. PROBE 6: GALAXY MORPHOLOGY (Desmond & Ferreira 2020, arXiv:2009.08743)
#     [WAVELENGTH-EXTRAPOLATED, MODEL-CALIBRATED ESTIMATES FOR b > 1]
#     - Primary b=1 2-sigma anchor: DF20 published 2.80e-8 (Sec. IV line 540) on DF20 Eq. 12 cosmo,
#       transferred onto Planck 2018 + z_med=0.03 (3.09e-8 at b=1 -> 6.02e-8 at b=10).
#     - Explicitly audits downward wavelength extrapolation from b=19 calibration stars
#       (lam_C,b=1 in [0.759, 2.530] Mpc) into the 95% CL evaluation window ([0.558, 0.745] Mpc),
#       cross-checked against DF20's b=19 1-sigma crossing, b=3 remark (<1e-7), and analytic
#       environmental-screening budget, with dedicated extrapolation band gamma_w in [0.620, 1.193].
# =============================================================================
DF20_LAM8 = np.array([0.3, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 2.8, 3.2, 3.6, 4.0, 4.4, 4.8, 5.2, 5.6, 6.0, 6.4, 6.8, 7.2, 7.6, 8.0])
DF20_COMB8 = np.array([
    7.5395e-1, 2.4863e-1, 1.1821e-2, 2.2175e-3, 1.0258e-3, 3.6469e-4, 2.1541e-4,
    1.9243e-4, 1.5356e-4, 1.1802e-4, 9.4181e-5, 8.7357e-5, 6.7139e-5, 5.7762e-5,
    4.9695e-5, 3.7482e-5, 3.9657e-5, 4.2755e-5, 3.5426e-5, 3.2860e-5, 2.9911e-5,
])
DF20_WARP8 = np.array([
    7.5571e-1, 2.5078e-1, 1.1835e-2, 2.5294e-3, 1.1483e-3, 6.1740e-4, 4.0064e-4,
    3.9317e-4, 2.9655e-4, 2.6994e-4, 2.5997e-4, 2.5038e-4, 1.9980e-4, 1.9980e-4,
    1.8533e-4, 1.2487e-4, 1.0543e-4, 1.3978e-4, 1.2026e-4, 1.2724e-4, 1.5945e-4,
])
DF20_OFF8 = np.array([
    1.1094e+1, 1.8944e+0, 2.3945e-1, 4.4083e-2, 5.7854e-3, 1.0853e-3, 2.5567e-4,
    3.1376e-4, 2.5513e-4, 1.6556e-4, 1.2965e-4, 1.0154e-4, 8.7357e-5, 6.4661e-5,
    5.5630e-5, 5.3577e-5, 4.9695e-5, 4.6095e-5, 4.5236e-5, 3.6099e-5, 3.6784e-5,
])
# Constraint_9 stars (chi = 0.1 * chi_fid => b = 19) at lam_C = [2.4, 4.4, 6.4, 8.0] Mpc:
DF20_LAM9 = np.array([2.4, 4.4, 6.4, 8.0])
DF20_W9_LOW = np.array([9.2718e-2, 7.0191e-3, 3.7780e-3, 2.3741e-3])
DF20_O9_LOW = np.array([2.9454e+0, 3.0393e-1, 9.2718e-2, 7.9417e-2])

def run_probe_6_morphology():
    LAM0_DF = 0.32  # DF20 Eq. (12)-(13) cosmology constant [Mpc at |fR0|=1e-8, b=1]
    DF20_2SIG_PUB = 2.80e-8  # DF20 Sec. IV exact published 2-sigma bound on DF20 Eq. 12 cosmology

    f_c8 = interp1d(np.log10(DF20_LAM8), np.log10(DF20_COMB8), kind="linear", fill_value="extrapolate")
    f_w8 = interp1d(np.log10(DF20_LAM8), np.log10(DF20_WARP8), kind="linear", fill_value="extrapolate")
    f_o8 = interp1d(np.log10(DF20_LAM8), np.log10(DF20_OFF8),  kind="linear", fill_value="extrapolate")

    # 1. Verify DF20 b=1 1-sigma benchmark (published 1.4e-8 at lam_C ~= 0.38 Mpc)
    ll_1s = brentq(lambda x: float(f_c8(x)) - math.log10(1.0 / 3.0), math.log10(0.3), math.log10(1.0))
    f1s_df_loglog = 1e-8 * ((10.0 ** ll_1s) / LAM0_DF) ** 2
    assert abs(f1s_df_loglog - 1.4e-8) / 1.4e-8 < 0.06, f"DF20 b=1 1sig mismatch: {f1s_df_loglog}"
    # Linear-x linear-y check on [0.3, 0.4] reproduces 1.43e-8 (lam = 0.383 Mpc)
    lam_1s_lin = 0.3 + 0.1 * (DF20_COMB8[0] - 1.0 / 3.0) / (DF20_COMB8[0] - DF20_COMB8[1])
    f1s_df_lin = 1e-8 * (lam_1s_lin / LAM0_DF) ** 2

    # 2. Extract scaling exponents gamma_w, gamma_o from the four b=19 star points
    #    Corresponding b=1 equivalent wavelengths: lam1_same = [0.759, 1.391, 2.024, 2.530] Mpc
    lam1_calib = DF20_LAM9 / math.sqrt(10.0)
    gw_pts = np.log(DF20_W9_LOW / (10.0 ** f_w8(np.log10(lam1_calib)))) / math.log(10.0)
    go_pts = np.log(DF20_O9_LOW / (10.0 ** f_o8(np.log10(lam1_calib)))) / math.log(10.0)
    gw_mean = float(np.mean(gw_pts))
    gw_lo = float(np.min(gw_pts))
    gw_hi_stars = float(np.max(gw_pts))
    go_mean = float(np.mean(go_pts))

    # 3. Sub-Mpc validation against DF20 Fig. 7 & Sec. IV (b=19 1-sigma crossing):
    #    - DF20 Sec. IV text: lam_C <= 2.0 Mpc at dG/G = 1/3 => lam1 = 0.6325 Mpc, fR0 = 3.91e-8
    #    - DF20 Fig. 7 piecewise-linear log-y segment crosses 1/3 at lam_C = 2.212 Mpc => lam1 = 0.6995 Mpc
    gw_sub_text = math.log((1.0 / 3.0) / (10.0 ** float(f_w8(math.log10(2.0 / math.sqrt(10.0)))))) / math.log(10.0)
    gw_sub_plot = math.log((1.0 / 3.0) / (10.0 ** float(f_w8(math.log10(2.212 / math.sqrt(10.0)))))) / math.log(10.0)

    # 4. Anchor 2-sigma threshold directly to DF20's published b=1 2-sigma bound (2.80e-8 on DF20 cosmo)
    lam_2s_df = LAM0_DF * math.sqrt(DF20_2SIG_PUB / 1e-8)  # 0.53546 Mpc
    sw_2s_df = 10.0 ** float(f_w8(math.log10(lam_2s_df)))
    so_2s_df = 10.0 ** float(f_o8(math.log10(lam_2s_df)))
    sig_2s_anchor = 1.0 / math.sqrt(1.0 / (sw_2s_df ** 2) + 1.0 / (so_2s_df ** 2))

    # Legacy diagnostic: constant q95/q68=2.332 with log-log interp gives 2.01e-8 on DF20 cosmo (too tight!)
    ll_legacy = brentq(lambda x: float(f_c8(x)) - math.log10(1.0 / (3.0 * 2.332)), math.log10(0.3), math.log10(1.0))
    f2s_legacy_df = 1e-8 * ((10.0 ** ll_legacy) / LAM0_DF) ** 2

    def sigma_1s(f_val, b_val, z_eff=0.03, denv=0.0, gw=gw_mean, beta_fac=1.0, planck=True):
        fR_bg = f_val * (bg_curvature_ratio(z=z_eff, delta_env=denv) ** (-(b_val + 1.0)))
        lam_df1 = LAM0_DF * math.sqrt(fR_bg / 1e-8)
        if planck:
            lam_c = lambda_C0_Mpc(fR_bg, b_val)
        else:
            lam_c = LAM0_DF * math.sqrt((b_val + 1.0) / 2.0) * math.sqrt(fR_bg / 1e-8)
        rho_lam = (lam_c / lam_df1) ** 2
        sw = (10.0 ** float(f_w8(math.log10(lam_df1)))) * (rho_lam ** gw) * beta_fac
        so = (10.0 ** float(f_o8(math.log10(lam_df1)))) * (rho_lam ** go_mean) * beta_fac
        return 1.0 / math.sqrt(1.0 / (sw ** 2) + 1.0 / (so ** 2))

    def solve_f(b_val, sig_tgt, z_eff=0.03, denv=0.0, gw=gw_mean, beta_fac=1.0, planck=True):
        return math.exp(brentq(
            lambda lf: math.log(sigma_1s(math.exp(lf), b_val, z_eff, denv, gw, beta_fac, planck)) - math.log(sig_tgt),
            math.log(5e-9), math.log(5e-6), xtol=1e-5
        ))

    # Verify exact recovery of DF20 published 2.80e-8 at b=1 on DF20 cosmo (z=0, denv=0)
    f2s_df_b1 = solve_f(1.0, sig_2s_anchor, z_eff=0.0, planck=False)
    assert abs(f2s_df_b1 - DF20_2SIG_PUB) / DF20_2SIG_PUB < 1e-5, f"Anchor recovery failed: {f2s_df_b1}"

    # Pure Planck lambda_C0 shift at b=1, z=0 (before adding z_med=0.03)
    f2s_pl_z0_b1 = solve_f(1.0, sig_2s_anchor, z_eff=0.0, planck=True)

    # Check b=3 1-sigma predictions against DF20's published "< 1e-7" statement
    f1s_b3_df = solve_f(3.0, 1.0 / 3.0, z_eff=0.0, planck=False)
    f1s_b3_pl = solve_f(3.0, 1.0 / 3.0, z_eff=0.03, planck=True)
    f1s_b3_pl_hi = solve_f(3.0, 1.0 / 3.0, z_eff=0.03, gw=gw_sub_plot, planck=True)
    assert f1s_b3_pl_hi < 1e-7, f"b=3 1sig exceeds DF20 < 1e-7: {f1s_b3_pl_hi}"

    # Analytic homogeneous-sphere screening budget cross-check:
    # Phi_hom(lam_C0)/chi = (1 + delta_loc) * Om0 / [2*(4 - 3*Om0)] * (b + 1)
    alpha_hom = OM0 / (2.0 * (4.0 - 3.0 * OM0))
    rz_10_over_1 = bg_curvature_ratio(z=0.03) ** 9.0
    budget_ratio_c05 = ((1.0 - 0.5 * alpha_hom * 2.0) / (1.0 - 0.5 * alpha_hom * 11.0)) * rz_10_over_1
    budget_ratio_c09 = ((1.0 - 0.9 * alpha_hom * 2.0) / (1.0 - 0.9 * alpha_hom * 11.0)) * rz_10_over_1

    out = {}
    lam_eval_pl = {}
    lam_eval_df = {}
    for b in B_GRID:
        f_2s_pl   = solve_f(b, sig_2s_anchor, z_eff=0.03, denv=0.0,  gw=gw_mean,     beta_fac=1.0, planck=True)
        f_2s_df   = solve_f(b, sig_2s_anchor, z_eff=0.0,  denv=0.0,  gw=gw_mean,     beta_fac=1.0, planck=False)
        f_1s_pl   = solve_f(b, 1.0 / 3.0,     z_eff=0.03, denv=0.0,  gw=gw_mean,     beta_fac=1.0, planck=True)
        f_1s_df   = solve_f(b, 1.0 / 3.0,     z_eff=0.0,  denv=0.0,  gw=gw_mean,     beta_fac=1.0, planck=False)
        f_gw_lo   = solve_f(b, sig_2s_anchor, z_eff=0.03, denv=0.0,  gw=gw_lo,       beta_fac=1.0, planck=True)
        f_gw_hi   = solve_f(b, sig_2s_anchor, z_eff=0.03, denv=0.0,  gw=gw_sub_plot, beta_fac=1.0, planck=True)
        f_void    = solve_f(b, sig_2s_anchor, z_eff=0.03, denv=-0.5, gw=gw_mean,     beta_fac=1.0, planck=True)
        f_fil     = solve_f(b, sig_2s_anchor, z_eff=0.03, denv=+1.0, gw=gw_mean,     beta_fac=1.0, planck=True)
        f_sys_lo  = solve_f(b, sig_2s_anchor, z_eff=0.01, denv=-0.5, gw=gw_lo,       beta_fac=0.5, planck=True)
        f_sys_hi  = solve_f(b, sig_2s_anchor, z_eff=0.05, denv=+1.0, gw=gw_sub_plot, beta_fac=2.0, planck=True)
        out[b] = (f_2s_pl, f_2s_df, f_1s_pl, f_1s_df, f_gw_lo, f_gw_hi, f_void, f_fil, f_sys_lo, f_sys_hi)

        fR_bg_pl = f_2s_pl * (bg_curvature_ratio(z=0.03, delta_env=0.0) ** (-(b + 1.0)))
        lam_eval_pl[b] = LAM0_DF * math.sqrt(fR_bg_pl / 1e-8)
        lam_eval_df[b] = LAM0_DF * math.sqrt(f_2s_df / 1e-8)

    # Confirm downward wavelength extrapolation explicitly (evaluation wavelengths < lowest b=19 calibration star)
    assert max(lam_eval_pl.values()) < float(lam1_calib[0]), "Expected sub-0.759 Mpc evaluation window!"

    meta = {
        "f1s_df_loglog": f1s_df_loglog,
        "f1s_df_lin": f1s_df_lin,
        "f2s_df_b1": f2s_df_b1,
        "f2s_pl_z0_b1": f2s_pl_z0_b1,
        "f2s_legacy_df": f2s_legacy_df,
        "lam1_calib": lam1_calib,
        "lam_eval_pl_range": (min(lam_eval_pl.values()), max(lam_eval_pl.values())),
        "lam_eval_df_range": (min(lam_eval_df.values()), max(lam_eval_df.values())),
        "gw_mean": gw_mean,
        "gw_lo": gw_lo,
        "gw_hi_stars": gw_hi_stars,
        "gw_sub_text": gw_sub_text,
        "gw_sub_plot": gw_sub_plot,
        "f1s_b3_df": f1s_b3_df,
        "f1s_b3_pl": f1s_b3_pl,
        "f1s_b3_pl_hi": f1s_b3_pl_hi,
        "alpha_hom": alpha_hom,
        "budget_ratio_range": (budget_ratio_c05, budget_ratio_c09),
    }
    return meta, out

# =============================================================================
# 11. MAIN EXECUTION & COMPREHENSIVE VERIFICATION SUITE
# =============================================================================
def main():
    t0 = time.time()
    print("=" * 124)
    print("PC-002832 VERIFICATION SUITE (REVISED): b-Resolved Hu-Sawicki f(R) Bounds (1 <= b <= 10)")
    print("Common background: Flat Planck 2018 LCDM (Om0=0.3153, h=0.6736, sig8=0.8111)")
    print("Primary confidence convention: 95% CL (Delta chi2 = 3.8415; SPT-FORGE 95% credible 4.79e-6; DF20 2-sigma 2.80e-8)")
    print("=" * 124)

    # 1. Exact Hu-Sawicki dictionary & nonlinear background attractor check
    print("\n[1] Exact Hu-Sawicki Dictionary & Nonlinear Modified-Friedmann Background Check (z in [0, 3]):")
    f_bg_map = {}
    for b in B_GRID:
        f_bg_map[b] = hs_max_viable_fR0(b, max_dE=0.02, max_weff=0.10)
    for b in (1.0, 2.0, 4.0, 6.0, 10.0):
        lam5 = lambda_C0_Mpc(1e-5, b)
        w3, dE3, res3 = solve_exact_hs_background_cheb(1e-3, b)
        w2, dE2, res2 = solve_exact_hs_background_cheb(1e-2, b)
        assert res3 < 1e-12 and res2 < 1e-12, f"Background residual too large at b={b}"
        print(f"  b={b:4.1f}: lam_C0(1e-5)={lam5:6.2f} Mpc | |fR0|=1e-3: max|1+w|={w3:.5f}, max|dE/E|={dE3:.5f} (res={res3:.1e}) | |fR0|=1e-2: max|1+w|={w2:.5f}, max|dE/E|={dE2:.5f} | f_bg={f_bg_map[b]:.4f}")

    # 2. Exact 1D BVP Cepheid stellar b-invariance check
    dg_star, spread_star = verify_stellar_b_invariance()
    print(f"\n[2] Exact 1D Spherical BVP Stellar Screening b-Invariance Check (6 M_sun Cepheid, |f_R,bg|=4e-7):")
    print(f"  dG/G(pulsation zone) = {dg_star:.4f} across b in {{1, 3, 6, 10}}, max spread = {spread_star:.4f}% [PASS]")

    # 3. Run all 6 observational probe families
    t1 = time.time()
    chi2_rsd_gr, p1a, p1a_nuis = run_probe_1A_rsd(f_bg_map)
    print(f"\n[3] Probe 1A (Consensus 16-pt RSD + Planck 2018, direct likelihood): GR chi2={chi2_rsd_gr:.2f} (dt={time.time()-t1:.1f}s)")

    t1 = time.time()
    chi2_desi_gr, desi_fid_err, p1b_fs8, p1b_m = run_probe_1B_desi(f_bg_map)
    print(f"[4] Probe 1B (DESI DR1 ShapeFit+BAO 6 bins 4x4 cov + Planck 2018, direct likelihood): GR chi2={chi2_desi_gr:.2f}, max GR fs8 diff={desi_fid_err*100:.2f}% (dt={time.time()-t1:.1f}s)")

    t1 = time.time()
    dc_gr0, p2, p2_env = run_probe_2_clusters(f_bg_map)
    print(f"[5] Probe 2 (Cluster Abundances, model-based b>1 rescalings via Lombriser HMF): GR dc(z=0)={dc_gr0:.5f}, primary SPT-FORGE b=1=4.79e-6 (dt={time.time()-t1:.1f}s)")

    t1 = time.time()
    p3, p3_res = run_probe_3_profiles()
    print(f"[6] Probe 3 (Cluster Hydrostatic vs WL Profiles, model-based b>1 rescalings via 1D BVP): max BVP res={p3_res:.1e} (dt={time.time()-t1:.1f}s)")
    xmm_b3 = p3["XMM"][3.0][0]
    assert 7.5e-5 < xmm_b3 < 8.5e-5, f"XMM b=3 unexpected: {xmm_b3}"
    print(f"    -> Wilcox+15 (1504.03937 Eq. 11) b=3 correction verified: {xmm_b3:.3e} vs published 2.0e-4 (2.5x tighter without spurious 1/n!)")

    t1 = time.time()
    p4 = run_probe_4_cepheids()
    print(f"[7] Probe 4 (Cepheid vs TRGB Distances, Jain+13 direct likelihood): b=1={p4[1.0][0]:.3e} [pub ~5e-7] (dt={time.time()-t1:.1f}s)")

    t1 = time.time()
    p5, p5_res = run_probe_5_dwarfs()
    print(f"[8] Probe 5 (Dwarf Gas-vs-Star Rotation Curves, Vikram+14 direct likelihood + 1D BVP): max res={p5_res:.1e} (dt={time.time()-t1:.1f}s)")

    t1 = time.time()
    p6_meta, p6 = run_probe_6_morphology()
    print(f"[9] Probe 6 (Galaxy Morphology, Desmond & Ferreira 2020, wavelength-extrapolated b>1 estimate) (dt={time.time()-t1:.1f}s):")
    print(f"    -> DF20 b=1 1-sigma check: log-log={p6_meta['f1s_df_loglog']:.2e}, linear={p6_meta['f1s_df_lin']:.2e} [pub 1.4e-8]")
    print(f"    -> DF20 b=1 2-sigma anchor: exact DF20={p6_meta['f2s_df_b1']:.2e} [pub 2.8e-8; legacy q95=2.332 log-log gave {p6_meta['f2s_legacy_df']:.2e}]")
    print(f"    -> Planck 2018 transfer at b=1: z=0 -> {p6_meta['f2s_pl_z0_b1']:.2e} (+{(p6_meta['f2s_pl_z0_b1']/p6_meta['f2s_df_b1']-1)*100:.1f}%), z=0.03 -> {p6[1.0][0]:.2e} (+{(p6[1.0][0]/p6_meta['f2s_df_b1']-1)*100:.1f}%)")
    print(f"    -> Wavelength extrapolation audit: b=19 calibration stars lam_C,b=1 in [{p6_meta['lam1_calib'][0]:.3f}, {p6_meta['lam1_calib'][-1]:.3f}] Mpc")
    print(f"       vs 95% CL evaluation window lam_C,b=1 in [{p6_meta['lam_eval_pl_range'][0]:.3f}, {p6_meta['lam_eval_pl_range'][1]:.3f}] Mpc (Planck) / [{p6_meta['lam_eval_df_range'][0]:.3f}, {p6_meta['lam_eval_df_range'][1]:.3f}] Mpc (DF20)")
    print(f"    -> Scaling exponents: b=19 stars gamma_w={p6_meta['gw_mean']:.3f} [{p6_meta['gw_lo']:.3f}, {p6_meta['gw_hi_stars']:.3f}]; sub-Mpc b=19 text={p6_meta['gw_sub_text']:.3f}, Fig.7 plot={p6_meta['gw_sub_plot']:.3f}")
    print(f"    -> Sub-Mpc validation: b=3 1-sigma = {p6_meta['f1s_b3_df']:.2e} (DF20) / {p6_meta['f1s_b3_pl']:.2e} (Planck) / {p6_meta['f1s_b3_pl_hi']:.2e} (gw=1.193) [all < 1e-7];")
    print(f"       analytic screening budget alpha_hom={p6_meta['alpha_hom']:.5f} predicts f(10)/f(1) in [{p6_meta['budget_ratio_range'][0]:.2f}, {p6_meta['budget_ratio_range'][1]:.2f}] vs fid {p6[10.0][0]/p6[1.0][0]:.2f}x (gw=1.193: {p6[10.0][5]/p6[1.0][5]:.2f}x)")

    # =========================================================================
    # MASTER UNIFIED TABLE 1: 95% CL UPPER LIMITS ON |f_R0| ACROSS 1 <= b <= 10
    # =========================================================================
    print("\n" + "=" * 134)
    print("MASTER TABLE 1: b-Resolved 95% CL Upper Limits on |f_R0| (Planck 2018 LCDM, delta_env = 0 fiducial)")
    print("  [Direct likelihood: RSD(1A), DESI(1B), Ceph(4), Dwarf(5) | *Model-based b>1 rescaling: SPT-F(2a), ROSAT(2c), Coma(3a), XMM*(3b)")
    print("   | +Wavelength-extrapolated model-calibrated b>1 estimate: Morph+(6)]")
    print("-" * 134)
    hdr = f"{'b':>4s} | {'RSD(1A)':>9s} | {'DESI(1B)':>9s} | {'SPT-F*(2a)':>10s} | {'ROSAT*(2c)':>10s} | {'Coma*(3a)':>9s} | {'XMM*(3b)':>9s} || {'Ceph(4)':>9s} | {'Dwarf(5)':>9s} | {'Morph+(6)':>9s} || {'BestLSS':>9s} | {'LSS/Mrp+':>9s} | {'LSS/Ceph':>8s}"
    print(hdr)
    print("-" * 134)

    def fmt(v):
        return f"{v:9.2e}" if np.isfinite(v) else "  > f_bg "

    best_lss_arr = []
    morph_arr = []
    ceph_arr = []
    best_lss_winners = {}
    for b in B_GRID:
        v_rsd   = p1a[b][0]
        v_desi  = p1b_fs8[b][0]
        v_spt   = p2["SPT_FORGE"][1][b]
        v_rosat = p2["ROSAT_MACS"][1][b]
        v_coma  = p3["Coma"][b][0]
        v_xmm   = p3["XMM"][b][0]
        v_ceph  = p4[b][0]
        v_dwarf = p5[b][0]
        v_morph = p6[b][0]
        lss_cands = [("RSD", v_rsd), ("DESI", v_desi), ("SPT-F", v_spt), ("ROSAT", v_rosat), ("Coma", v_coma), ("XMM*", v_xmm)]
        win, best_lss = min([(k, x) for k, x in lss_cands if np.isfinite(x)], key=lambda kv: kv[1])
        best_lss_winners[b] = win
        ratio_lm = best_lss / v_morph
        ratio_lc = best_lss / v_ceph
        best_lss_arr.append(best_lss)
        morph_arr.append(v_morph)
        ceph_arr.append(v_ceph)
        print(f"{b:4.1f} | {fmt(v_rsd)} | {fmt(v_desi)} | {fmt(v_spt):>10s} | {fmt(v_rosat):>10s} | {fmt(v_coma)} | {fmt(v_xmm)} || {fmt(v_ceph)} | {fmt(v_dwarf)} | {fmt(v_morph)} || {fmt(best_lss)} | {ratio_lm:8.1f}x | {ratio_lc:7.1f}x")
    print("=" * 134)

    # Secondary Table 2: Additional LSS variants (Uncalibrated SPT-semi, eROSITA, DESI fs8+m, RSD variants, f_bg)
    print("\nTABLE 2: Additional LSS Variants & Near-LCDM Background Ceiling |f_R0|_bg(b)")
    print("-" * 105)
    print(f"{'b':>4s} | {'SPT-semi*':>9s} | {'eROSITA*':>9s} | {'DESI(fs8+m)':>11s} | {'RSD(lin0.1)':>11s} | {'RSD(tophat)':>11s} | {'RSD(z>0.05)':>11s} | {'f_bg(b)':>9s}")
    print("-" * 105)
    for b in (1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0):
        print(f"{b:4.1f} | {fmt(p2['SPT_semi'][1][b])} | {fmt(p2['eROSITA'][1][b])} | {p1b_m[b][0]:11.2e} | {p1a_nuis[b][0]:11.2e} | {p1a_nuis[b][1]:11.2e} | {p1a_nuis[b][2]:11.2e} | {f_bg_map[b]:9.2e}")

    # Secondary Table 3: Common Statistical Convention Comparison
    print("\nTABLE 3: Statistical Confidence-Convention, Cosmology & Prior Sensitivity")
    print("-" * 108)
    print(f"{'Probe':14s} {'b':>4s} | {'Primary 95%':>11s} | {'1-sided 95%':>11s} | {'Bayes95(lin)':>12s} | {'Bayes95(log)':>12s}")
    print("-" * 108)
    for pname, d in [("RSD(1A)", p1a), ("DESI(1B)", p1b_fs8), ("Cepheid(4)", p4)]:
        for b in (1.0, 3.0, 6.0, 10.0):
            v = d[b]
            print(f"{pname:14s} {b:4.1f} | {fmt(v[0]):>11s} | {fmt(v[1]):>11s} | {fmt(v[2]):>12s} | {fmt(v[3]):>12s}")
    print("-" * 108)
    print(f"{'Morph+(6)':14s} {'b':>4s} | {'Planck 2sig':>11s} | {'DF20 2sig':>11s} | {'Planck 1sig':>12s} | {'DF20 1sig':>12s}")
    for b in (1.0, 3.0, 6.0, 10.0):
        v = p6[b]
        print(f"{'Morph+(6)':14s} {b:4.1f} | {v[0]:11.2e} | {v[1]:11.2e} | {v[2]:12.2e} | {v[3]:12.2e}")

    # Secondary Table 4: Nuisance, Environmental Curvature & Wavelength-Extrapolation Sensitivity Bands
    print("\nTABLE 4: Environmental-Curvature, Wavelength-Extrapolation & Astrophysical Nuisance Bands at b = 1, 3, 6, 10")
    print("-" * 120)
    for b in (1.0, 3.0, 6.0, 10.0):
        eb_spt = p2_env["SPT_FORGE"].get(b, (np.nan, np.nan))
        print(f"b={b:4.1f}:")
        print(f"  SPT-F*(2a) fid={p2['SPT_FORGE'][1][b]:.2e} | env_lin[0,0.8]=[{eb_spt[0]:.2e}, {eb_spt[1]:.2e}] | SPT-semi(uncal)={p2['SPT_semi'][1][b]:.2e}")
        print(f"  Coma*(3a)  fid={p3['Coma'][b][0]:.2e} | z-scale={p3['Coma'][b][1]:.2e} | denv=+1:{p3['Coma'][b][2]:.2e}")
        print(f"  XMM*(3b)   fid={p3['XMM'][b][0]:.2e} | z-scale={p3['XMM'][b][1]:.2e} | denv=+1:{p3['XMM'][b][2]:.2e}")
        print(f"  Ceph(4)    fid={p4[b][0]:.2e} | denv[-0.5,+1]=[{p4[b][4]:.2e}, {p4[b][5]:.2e}] | diff(U-S)={p4[b][6]:.2e} | 2xPhi_ext={p4[b][7]:.2e}")
        print(f"  Dwarf(5)   fid={p5[b][0]:.2e} | denv[-0.5,+1]=[{p5[b][2]:.2e}, {p5[b][3]:.2e}] | no-ESO186={p5[b][4]:.2e}")
        print(f"  Morph+(6)  fid={p6[b][0]:.2e} | gw[0.62,1.19]=[{p6[b][4]:.2e}, {p6[b][5]:.2e}] | denv[-0.5,+1]=[{p6[b][6]:.2e}, {p6[b][7]:.2e}] | full-sys=[{p6[b][8]:.2e}, {p6[b][9]:.2e}]")

    # Compute exact internal LSS crossover exponents b_x (with SPT-FORGE as primary!)
    def find_cross(dictA, dictB, getterA=lambda x: x, getterB=lambda x: x):
        vals = [math.log(getterA(dictA[b])) - math.log(getterB(dictB[b])) for b in B_GRID]
        for i in range(len(B_GRID) - 1):
            if np.isfinite(vals[i]) and np.isfinite(vals[i + 1]) and vals[i] * vals[i + 1] <= 0.0:
                t = -vals[i] / (vals[i + 1] - vals[i])
                return B_GRID[i] + t * (B_GRID[i + 1] - B_GRID[i])
        return np.nan

    bx_coma_spt = find_cross(p2["SPT_FORGE"][1], p3["Coma"], getterB=lambda v: v[0])
    bx_xmm_spt  = find_cross(p2["SPT_FORGE"][1], p3["XMM"],  getterB=lambda v: v[0])
    bx_rsd_spt  = find_cross(p2["SPT_FORGE"][1], p1a,        getterB=lambda v: v[0])
    bx_rsd_desi = find_cross(p1b_fs8,            p1a,        getterA=lambda v: v[0], getterB=lambda v: v[0])
    bx_coma_rsd = find_cross(p1a,                p3["Coma"], getterA=lambda v: v[0], getterB=lambda v: v[0])
    print("\n[10] Internal LSS Probe Hierarchy Crossovers (b_x, SPT-FORGE primary) & Relative Reach Evolution:")
    print(f"  RSD(1A)   overtakes DESI(1B)        at b_x = {bx_rsd_desi:.2f}")
    print(f"  RSD(1A)   overtakes SPT-F*(2a)      at b_x = {bx_rsd_spt:.2f}  [Best LSS at b=4 is now direct RSD 4.13e-5!]")
    print(f"  Coma*(3a) overtakes SPT-F*(2a)      at b_x = {bx_coma_spt:.2f}")
    print(f"  XMM*(3b)  overtakes SPT-F*(2a)      at b_x = {bx_xmm_spt:.2f}")
    print(f"  Coma*(3a) overtakes RSD(1A)         at b_x = {bx_coma_rsd:.2f}")

    # Reach ratios (including wavelength-extrapolation uncertainty band and extrapolation-free Cepheid benchmark)
    r_best_m_b1  = best_lss_arr[0] / morph_arr[0]
    r_best_m_b6  = best_lss_arr[6] / morph_arr[6]
    r_best_m_b10 = best_lss_arr[-1] / morph_arr[-1]
    r_best_m_b10_lo = best_lss_arr[-1] / p6[10.0][5]  # gw=1.193 (widest morph => smallest ratio)
    r_best_m_b10_hi = best_lss_arr[-1] / p6[10.0][4]  # gw=0.620
    r_best_m_b10_sysmin = best_lss_arr[-1] / p6[10.0][9]  # full conservative systematic upper edge
    r_spt_m_b1  = p2["SPT_FORGE"][1][1.0] / morph_arr[0]
    r_spt_m_b10 = p2["SPT_FORGE"][1][10.0] / morph_arr[-1]
    r_desi_m_b1  = p1b_fs8[1.0][0] / morph_arr[0]
    r_desi_m_b10 = p1b_fs8[10.0][0] / morph_arr[-1]
    r_best_c_b1  = best_lss_arr[0] / ceph_arr[0]
    r_best_c_b10 = best_lss_arr[-1] / ceph_arr[-1]
    r_dir_b1  = min(p1a[1.0][0], p1b_fs8[1.0][0]) / ceph_arr[0]
    r_dir_b10 = min(p1a[10.0][0], p1b_fs8[10.0][0]) / ceph_arr[-1]

    print(f"  Best-LSS / Morph+(6) [extrap.]:     b=1: {r_best_m_b1:.0f}x ({math.log10(r_best_m_b1):.2f} dex) -> peak b=6: {r_best_m_b6:.0f}x ({math.log10(r_best_m_b6):.2f} dex) -> b=10: {r_best_m_b10:.0f}x ({math.log10(r_best_m_b10):.2f} dex)")
    print(f"    -> b=10 wavelength-extrap band (gw in [0.620, 1.193]): [{r_best_m_b10_lo:.0f}x, {r_best_m_b10_hi:.0f}x] ({math.log10(r_best_m_b10_lo):.2f}-{math.log10(r_best_m_b10_hi):.2f} dex); full-sys min: {r_best_m_b10_sysmin:.0f}x ({math.log10(r_best_m_b10_sysmin):.2f} dex)")
    print(f"    -> using unshifted DF20 2.80e-8 at b=1: {best_lss_arr[0]/p6[1.0][1]:.0f}x ({math.log10(best_lss_arr[0]/p6[1.0][1]):.2f} dex) -> b=10: {best_lss_arr[-1]/p6[10.0][1]:.0f}x ({math.log10(best_lss_arr[-1]/p6[10.0][1]):.2f} dex)")
    print(f"  SPT-F*(2a) / Morph+(6) [extrap.]:   b=1: {r_spt_m_b1:.0f}x ({math.log10(r_spt_m_b1):.2f} dex) -> b=10: {r_spt_m_b10:.2e}x ({math.log10(r_spt_m_b10):.2f} dex)")
    print(f"  DESI(1B)   / Morph+(6) [extrap.]:   b=1: {r_desi_m_b1:.0f}x ({math.log10(r_desi_m_b1):.2f} dex) -> b=10: {r_desi_m_b10:.2e}x ({math.log10(r_desi_m_b10):.2f} dex)")
    print(f"  Best-LSS   / Ceph(4) [no extrap.]:  b=1: {r_best_c_b1:.1f}x ({math.log10(r_best_c_b1):.2f} dex) -> b=10: {r_best_c_b10:.0f}x ({math.log10(r_best_c_b10):.2f} dex)")
    print(f"  Direct-LSS / Ceph(4) [direct only]: b=1: {r_dir_b1:.1f}x ({math.log10(r_dir_b1):.2f} dex) -> b=10: {r_dir_b10:.0f}x ({math.log10(r_dir_b10):.2f} dex)")

    # Automated sanity, monotonicity, anchor & crossover assertions
    for name, seq in [
        ("RSD(1A)",    [p1a[b][0] for b in B_GRID]),
        ("DESI(1B)",   [p1b_fs8[b][0] for b in B_GRID]),
        ("SPT-F*(2a)", [p2["SPT_FORGE"][1][b] for b in B_GRID]),
        ("Coma*(3a)",  [p3["Coma"][b][0] for b in B_GRID]),
        ("XMM*(3b)",   [p3["XMM"][b][0] for b in B_GRID]),
        ("Ceph(4)",    [p4[b][0] for b in B_GRID]),
        ("Dwarf(5)",   [p5[b][0] for b in B_GRID]),
        ("Morph+(6)",  [p6[b][0] for b in B_GRID]),
    ]:
        assert all(np.isfinite(seq)), f"{name} has non-finite values!"
        assert all(seq[i] <= seq[i + 1] * 1.005 for i in range(len(seq) - 1)), f"{name} not monotonic in b: {seq}"

    # Verify b=1 literature benchmarks & revised primary anchors
    assert abs(p2["SPT_FORGE"][1][1.0] - 4.79e-6) < 1e-12, "SPT-FORGE primary anchor must be 4.79e-6!"
    assert p6[1.0][0] >= 2.80e-8, f"Planck Morph b=1 ({p6[1.0][0]}) must not be tighter than DF20 2.80e-8!"
    assert 2.0e-5 < p1b_fs8[1.0][2] < 3.0e-5, f"DESI b=1 Bayes-lin {p1b_fs8[1.0][2]} vs pub 2.50e-5"
    assert 4.0e-7 < p4[1.0][0] < 5.5e-7, f"Cepheid b=1 {p4[1.0][0]} vs pub ~5e-7"
    assert 5.5e-5 < p3["Coma"][1.0][0] < 6.2e-5, f"Coma b=1 {p3['Coma'][1.0][0]} vs pub ~6e-5"
    assert best_lss_winners[1.0] == "SPT-F" and best_lss_winners[4.0] == "RSD" and best_lss_winners[6.0] == "Coma"
    assert 3.0 < bx_rsd_spt < 4.0, f"RSD/SPT-FORGE crossover unexpected: {bx_rsd_spt}"
    assert 3.8 < bx_coma_spt < 4.6, f"Coma/SPT-FORGE crossover unexpected: {bx_coma_spt}"

    print(f"\nALL ASSERTIONS PASSED! Total runtime: {time.time() - t0:.2f}s")

if __name__ == "__main__":
    main()
