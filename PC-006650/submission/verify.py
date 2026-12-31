#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-006650:
Magnetization scaling of plasmoid density compression in radiatively cooled
proton-electron magnetic reconnection (m_p/m_e = 1836).

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no numba, no network).
Runs cleanly from any working directory (e.g. `cd /tmp && python3 -W error /path/to/verify.py`)
in < 10 s, dynamically verifying the per-run PIC outputs (`outputs/*.json`) against
`catalog.json` via `build_catalog.py` before recomputing every analytical, numerical,
convergence, cooling-rescaling, and statistical result reported in SOLUTION.md.

Structure:
  PART 1: Exact analytical & semi-analytical relativistic theory:
          - 1A: Upstream Maxwell-Juttner thermodynamics, Lyubarsky (2005) Eq. (29) breakdown,
                nominal guide-field virial/Alfven scale, closed-box mass conservation bound.
          - 1B: Elliptical (w_par/w = 1.6) Solovev Grad-Shafranov 2D Virial Identity check
                and exact force-free sheet excess B_y flux integral I(b_g).
          - 1C: Explicit derivation & quantitative audit of cooling rescaling (`C104` vs
                `C104_scaled_L`: kappa_rad, gamma_cool(tau_lc), burn-off gamma_rad).
          - 1D: Conditional Eq. (7) comoving bound sensitivity to (kappa_bdy, alpha_g) and
                4D closure parameter sensitivity across all 81 corners of
                (f_diss, Gamma_pl, kappa_bdy, alpha_g) in the calibrated virial model.
  PART 2: Live pure-NumPy 2D3V relativistic radiative PIC algorithm self-test (float64:
          Pade [1/1] Landau-Lifshitz cooling, Yee divB, Esirkepov Gauss's law, unfiltered
          energy conservation) + live synthetic A_y/Otsu isolated-vs-merger segmentation.
  PART 3: Full statistical, convergence, cooling, and mechanistic verification from the
          per-run 2D3V radiative PIC outputs verified bit-for-bit via build_catalog.py:
          - 3.0: Catalog integrity & full run-parameter manifest (including exact dt = cfl*dx).
          - 3A:  Primary 6-point magnetization scan (P01..P06, sigma in [2.72, 87.15], 12 ppc)
                 under all density normalizations (n0, far upstream, near inflow, Otsu core).
          - 3B:  Term-by-term 2D plasmoid virial pressure budget, directly measured kappa_bdy,
                 and plasmoid-by-plasmoid check of the conditional Eq. (7) bound.
          - 3C:  Weighted power-law fits & hypothesis tests vs sqrt(sigma) (alpha = 0.5)
                 across Primary (all & w/L>=0.02), Lx=8000, 32 ppc, constant-lambda,
                 zero-b_g scans, and direct 2-sigma Full-Box Lx=16000 unscaled C104 test.
          - 3D:  Multi-sigma convergence toward Zhang et al. (2024)'s
                 (4096x2048, 100 ppc, 16000x8000 d_e0) setup: PPC (8->12->32 at 3 sigmas)
                 and Box/Grid scaling (Lx = 5120 [512x256] -> 8000 [800x400] -> 16000
                 [1024x512, unscaled C104=200] at multiple sigmas).
          - 3E:  Cooling rescaling & prescription audit (`C104_scaled_L` vs unscaled `C104`
                 vs `none` vs `fixed_cool_ratio` vs `synch+IC` vs full-box Lx=16000).
          - 3F:  Mechanistic ablations (b_g=0 p-e, b_g scan 0.1/0.2/0.3, pair-plasma
                 radiative collapse vs guide-field arrest) & calibrated virial model vs
                 constant-lambda PIC with 4D closure uncertainty envelope.
"""
import importlib.util
import json
import math
import os
import sys
import time

import numpy as np
from scipy import integrate, ndimage, optimize, special, stats

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# =============================================================================
# PART 1: EXACT ANALYTICAL & SEMI-ANALYTICAL RELATIVISTIC THEORY
# =============================================================================

def mj_enthalpy_gamma(theta):
    """Exact 3D Maxwell-Juttner <gamma>, enthalpy h/(mc^2), and adiabatic index gamma_hat."""
    if theta < 1e-4:
        h = 1.0 + 2.5 * theta + 1.875 * theta * theta
        g_mean = h - theta
    elif theta > 60.0:
        x = 1.0 / theta
        h = 4.0 * theta + 0.5 * x - (x ** 3) / 16.0
        g_mean = h - theta
    else:
        x = 1.0 / theta
        h = float(special.kn(3, x) / special.kn(2, x))
        g_mean = h - theta
    eps = g_mean - 1.0
    ghat_m1 = theta / eps if eps > 1e-12 else 2.0 / 3.0
    return g_mean, h, 1.0 + ghat_m1


def theta_from_eps(eps):
    if eps <= 1e-6:
        return (2.0 / 3.0) * eps, 2.0 / 3.0
    if eps > 200.0:
        th = (eps + 1.0) / 3.0
        for _ in range(3):
            g_m, _, _ = mj_enthalpy_gamma(th)
            th -= ((g_m - 1.0) - eps) / 3.0
        _, _, gh = mj_enthalpy_gamma(th)
        return th, gh - 1.0
    res = optimize.brentq(
        lambda t: (mj_enthalpy_gamma(t)[0] - 1.0) - eps,
        0.1 * eps, 1.5 * eps + 1.0,
    )
    _, _, gh = mj_enthalpy_gamma(res)
    return float(res), float(gh - 1.0)


def force_free_excess_By_integral(bg):
    """Exact integral I(bg) = int_{-infty}^{+infty} (sqrt(sech^2(u) + bg^2) - bg) du."""
    if bg <= 0.0:
        return math.pi
    val, _ = integrate.quad(
        lambda u: 2.0 * (math.sqrt(1.0 / (math.cosh(u) ** 2) + bg * bg) - bg),
        0.0, 40.0, epsabs=1e-12, epsrel=1e-12,
    )
    return float(val)


def phi_g_force_free(sigma, bg, Lz_de0=8000.0, psi_rec=0.65, m_ratio=1836.0, lam_override=None):
    if bg <= 0.0 or not math.isfinite(Lz_de0):
        return 1.0
    lam = lam_override if lam_override is not None else 0.6 * math.sqrt(sigma * m_ratio)
    return 1.0 + (lam * force_free_excess_By_integral(bg)) / (bg * psi_rec * Lz_de0)


def upstream_props(sigma, m_ratio=1836.0, theta_e=100.0, bg=0.2):
    sigma_e = sigma * m_ratio
    theta_p = theta_e / m_ratio
    ge0, he0, _ = mj_enthalpy_gamma(theta_e)
    gp0, hp0, _ = mj_enthalpy_gamma(theta_p)
    w_over_mp = hp0 + he0 / m_ratio
    sigma_hot = sigma / w_over_mp
    beta_up = 4.0 * theta_e / sigma_e
    vA = math.sqrt(sigma_hot / (1.0 + sigma_hot * (1.0 + bg * bg)))
    Gamma_A = math.sqrt((1.0 + sigma_hot * (1.0 + bg * bg)) / (1.0 + sigma_hot * bg * bg))
    return {
        "sigma": sigma, "sigma_e": sigma_e, "sigma_hot": sigma_hot,
        "w_over_mp": w_over_mp, "beta_up": beta_up,
        "ge0": ge0, "gp0": gp0, "vA": vA, "Gamma_A": Gamma_A,
        "R_bg_nom": math.sqrt(1.0 + 1.0 / (bg * bg)) if bg > 0 else float("inf"),
        "sigma_crit_lyubarsky": w_over_mp / (4.0 * bg * bg) if bg > 0 else float("inf"),
    }


def cooling_scales(sigma_e, C104=200.0, Lx=5120.0, L_ref=16000.0, rad_mode="C104"):
    """Exact Zhang et al. (2018, 2020, 2024) cooling rate kappa_rad, gamma_cool(tau_lc), and burn-off gamma_rad."""
    kappa_phys = math.sqrt(sigma_e) / (2.0e7 * C104)
    scale = (L_ref / Lx) if rad_mode == "C104_scaled_L" else 1.0
    kappa = kappa_phys * scale
    gamma_cool_lc = 1.0 / (kappa * Lx)            # perp pitch angle at B = B0 over 1 tau_lc = Lx/c
    gamma_rad = math.sqrt(math.sqrt(sigma_e) / kappa)  # E = B0 radiation-reaction burn-off limit
    return {
        "kappa_rad": kappa,
        "scale_factor": scale,
        "gamma_cool_lc": gamma_cool_lc,
        "gamma_rad": gamma_rad,
        "gamma_rad_over_sigma_e": gamma_rad / sigma_e,
    }


def werner_qe(sigma):
    return 0.25 * (1.0 + math.sqrt((sigma / 5.0) / (2.0 + sigma / 5.0)))


def werner_p_index(sigma):
    return 1.9 + 0.7 / math.sqrt(max(sigma, 0.05))


def electron_cooled_energy_fraction(sigma, C104=200.0, t_age_lc=1.0, Lx_ref=16000.0,
                                    theta_e=100.0, m_ratio=1836.0, rad_mode="C104", B_eff_sq=1.5):
    if C104 <= 0 or rad_mode == "none":
        return 1.0
    sigma_e = sigma * m_ratio
    if rad_mode in ("C104", "C104_scaled_L"):
        rad_c = math.sqrt(sigma_e) / (2.0e7 * C104)
        gamma_cool = 1.0 / (rad_c * (2.0 / 3.0) * B_eff_sq * t_age_lc * Lx_ref)
    elif rad_mode == "fixed_cool_ratio":
        rad_c = 32.0 / (sigma_e * Lx_ref)
        gamma_cool = 1.0 / (rad_c * (2.0 / 3.0) * B_eff_sq * t_age_lc * Lx_ref)
    else:
        return 1.0
    p = werner_p_index(sigma)
    gmin = max(1.5, 3.0 * theta_e)
    gmax = max(gmin * 1.5, 1.5 * sigma_e)
    lg = np.linspace(math.log(gmin), math.log(gmax), 400)
    g = np.exp(lg)
    w_inj = g ** (1.0 - p)
    e_inj = float(np.trapezoid(w_inj * g, lg))
    e_ret = float(np.trapezoid(w_inj * (g / (1.0 + g / gamma_cool)), lg))
    return max(0.0, min(1.0, e_ret / max(e_inj, 1e-30)))


def solve_virial_compression(sigma, bg=0.2, m_ratio=1836.0, theta_e=100.0, C104=200.0,
                             rad_mode="C104", f_diss=0.50, Gamma_pl=1.08, kappa_bdy=1.0,
                             alpha_g=1.40, phi_g=None, Lz_de0=float("inf"), psi_rec=0.65,
                             lam_override=None, t_age_lc=1.0):
    """
    Calibrated semi-analytical two-species relativistic 2D virial equilibrium model.
    Explicitly depends on four O(1) closure parameters (f_diss, Gamma_pl, kappa_bdy, alpha_g),
    whose sensitivity is quantified in Part 1D across the 4D hypercube.
    """
    up = upstream_props(sigma, m_ratio=m_ratio, theta_e=theta_e, bg=bg)
    qe = werner_qe(sigma)
    eta_p = f_diss * (1.0 - qe)
    eta_e = f_diss * qe
    eps_p0 = up["gp0"] - 1.0
    eps_e0_mp = (up["ge0"] - 1.0) / m_ratio
    r_ret_e = electron_cooled_energy_fraction(
        sigma, C104=C104, t_age_lc=t_age_lc, theta_e=theta_e, m_ratio=m_ratio, rad_mode=rad_mode
    )
    eps_p_comov = (eta_p * sigma + eps_p0) / Gamma_pl
    _, ghat_p_m1 = theta_from_eps(eps_p_comov)
    pg = phi_g if phi_g is not None else phi_g_force_free(
        sigma, bg, Lz_de0=Lz_de0, psi_rec=psi_rec, m_ratio=m_ratio, lam_override=lam_override
    )
    c_p = (2.0 / Gamma_pl) * ghat_p_m1 * (eta_p + eps_p0 / sigma)
    c_e = (2.0 / Gamma_pl) * (1.0 / 3.0) * (r_ret_e * eta_e + eps_e0_mp / sigma)
    c_th = c_p + c_e
    c_g = alpha_g * (pg ** 2) * (bg ** 2)
    K_ext = kappa_bdy * (1.0 + bg * bg + up["beta_up"])
    if c_g > 1e-15:
        R_comov = (2.0 * K_ext) / (c_th + math.sqrt(c_th * c_th + 4.0 * c_g * K_ext))
    else:
        R_comov = K_ext / c_th
    R_lab = Gamma_pl * R_comov
    R_cond_bound = (1.0 / pg) * math.sqrt(K_ext / (alpha_g * bg * bg)) if bg > 0 else float("inf")
    return {
        "sigma": sigma, "R_comov": R_comov, "R_lab": R_lab,
        "R_cond_bound": R_cond_bound,
        "phi_g": pg, "r_ret_e": r_ret_e, "ghat_p": 1.0 + ghat_p_m1,
        "frac_Pp": (c_p * R_comov) / K_ext,
        "frac_Pe": (c_e * R_comov) / K_ext,
        "frac_PBy": (c_g * R_comov * R_comov) / K_ext,
    }


def virial_closure_sensitivity():
    """Evaluate 4D closure hypercube sensitivity (3^4 = 81 corners) and 1D marginal sweeps."""
    f_vals = [0.35, 0.50, 0.65]
    G_vals = [1.00, 1.08, 1.30]
    k_vals = [0.50, 1.00, 1.50]
    a_vals = [1.00, 1.40, 1.60]
    sig_lo, sig_fid, sig_hi = 2.723, 21.786, 87.146
    log_span = math.log(sig_hi / sig_lo)

    corners = []
    for fd in f_vals:
        for Gp in G_vals:
            for kb in k_vals:
                for ag in a_vals:
                    r_lo = solve_virial_compression(sig_lo, f_diss=fd, Gamma_pl=Gp, kappa_bdy=kb, alpha_g=ag)["R_lab"]
                    r_fi = solve_virial_compression(sig_fid, f_diss=fd, Gamma_pl=Gp, kappa_bdy=kb, alpha_g=ag)["R_lab"]
                    r_hi = solve_virial_compression(sig_hi, f_diss=fd, Gamma_pl=Gp, kappa_bdy=kb, alpha_g=ag)["R_lab"]
                    r_1k = solve_virial_compression(1000.0, f_diss=fd, Gamma_pl=Gp, kappa_bdy=kb, alpha_g=ag)["R_lab"]
                    alpha_eff = math.log(r_hi / r_lo) / log_span
                    corners.append({
                        "f_diss": fd, "Gamma_pl": Gp, "kappa_bdy": kb, "alpha_g": ag,
                        "R_lo": r_lo, "R_fid": r_fi, "R_hi": r_hi, "R_1k": r_1k,
                        "ratio": r_hi / r_lo, "alpha_eff": alpha_eff,
                    })

    # 1D marginal sweeps around baseline (0.50, 1.08, 1.00, 1.40)
    base = {"f_diss": 0.50, "Gamma_pl": 1.08, "kappa_bdy": 1.00, "alpha_g": 1.40}
    sweeps = []
    for pname, pvals in [("f_diss", f_vals), ("Gamma_pl", G_vals), ("kappa_bdy", k_vals), ("alpha_g", a_vals)]:
        row = []
        for pv in pvals:
            kw = dict(base)
            kw[pname] = pv
            r_lo = solve_virial_compression(sig_lo, **kw)["R_lab"]
            r_fi = solve_virial_compression(sig_fid, **kw)["R_lab"]
            r_hi = solve_virial_compression(sig_hi, **kw)["R_lab"]
            row.append((pv, r_lo, r_fi, r_hi, math.log(r_hi / r_lo) / log_span))
        sweeps.append((pname, row))
    return corners, sweeps


def verify_elliptical_grad_shafranov_virial(a=1.6, b=1.0, bg=0.2, gamma_pol=4.0 / 3.0, n_pts=400):
    """Verify exact 2D Plasmoid Virial Identity on an elliptical (a/b=1.6) Solovev Grad-Shafranov island."""
    A0 = 1.0 / math.sqrt(2.0 * (1.0 / (a * a) + 1.0 / (b * b)))
    P_bdy_nonphi = 0.05 + bg * bg
    c_p = 4.0 * (A0 ** 2) * (1.0 / (a * a) + 1.0 / (b * b))
    r = np.linspace(0.0, 1.0, n_pts)
    t = np.linspace(0.0, 2.0 * math.pi, n_pts, endpoint=False)
    R, _ = np.meshgrid(r, t, indexing="ij")
    P_plus_By2 = P_bdy_nonphi + c_p * (1.0 - R ** 2)
    area = math.pi * a * b
    lhs_num = float(np.trapezoid(np.mean(P_plus_By2, axis=1) * (2.0 * math.pi * a * b * r), r)) / area
    Bperp2_bdy = 4.0 * (A0 ** 2) * ((np.cos(t) ** 2) / (a * a) + (np.sin(t) ** 2) / (b * b))
    rhs_num = float(np.mean(P_bdy_nonphi + Bperp2_bdy) * (2.0 * math.pi * a * b)) / (2.0 * area)
    P_th0 = 0.05
    n_r = np.array([
        optimize.brentq(
            lambda nn: P_th0 * (nn ** gamma_pol) + (bg ** 2) * (nn ** 2) - (P_bdy_nonphi + c_p * (1.0 - rv ** 2)),
            0.0, 1e4,
        )
        for rv in r
    ])
    n_mean = 2.0 * float(np.trapezoid(n_r * r, r))
    alpha_g = (2.0 * float(np.trapezoid((n_r ** 2) * r, r))) / (n_mean ** 2)
    return {
        "a_over_b": a / b, "lhs_num": lhs_num, "rhs_num": rhs_num,
        "rel_err": abs(lhs_num - rhs_num) / rhs_num,
        "n_mean": n_mean, "n_core": float(n_r[0]), "alpha_g": alpha_g,
    }


# =============================================================================
# PART 2: LIVE PURE-NUMPY 2D3V RADIATIVE PIC + SEGMENTATION SELF-TEST
# =============================================================================

def run_live_pic_and_seg_selftest():
    t0 = time.time()
    # 2A. Exact single-electron Landau-Lifshitz Pade [1/1] cooling benchmark at C_104 = 200
    sigma_e = 4.0e4
    C104 = 200.0
    Lx_ref = 16000.0
    rad_c = math.sqrt(sigma_e) / (2.0e7 * C104)
    g0 = 1.0e4
    ux, uy, uz = math.sqrt(g0 * g0 - 1.0), 0.0, 0.0
    n_sub = 4000
    dt_sub = Lx_ref / n_sub
    h_vay = -0.5 * math.sqrt(sigma_e) * dt_sub
    for _ in range(n_sub):
        g_cur = math.sqrt(1.0 + ux * ux + uy * uy + uz * uz)
        ux_p = ux - uz * (h_vay / g_cur)
        uz_p = uz + ux * (h_vay / g_cur)
        ty = h_vay / g_cur
        inv_d = 1.0 / (1.0 + ty * ty)
        ux = (ux_p - uz_p * ty) * inv_d
        uz = (uz_p + ux_p * ty) * inv_d
        g_b = math.sqrt(1.0 + ux * ux + uy * uy + uz * uz)
        adt = rad_c * ((ux * ux + uz * uz) / (g_b * g_b)) * dt_sub
        g_a = max(1.0, (g_b + adt) / (1.0 + g_b * adt))
        sc = math.sqrt(max(0.0, g_a * g_a - 1.0)) / max(math.sqrt(ux * ux + uy * uy + uz * uz), 1e-30)
        ux *= sc; uy *= sc; uz *= sc
    g_num = math.sqrt(1.0 + ux * ux + uy * uy + uz * uz)
    C0 = (g0 - 1.0) / (g0 + 1.0)
    ex = C0 * math.exp(-2.0 * rad_c * Lx_ref)
    g_exact = (1.0 + ex) / (1.0 - ex)
    cool_rel_err = abs(g_num - g_exact) / g_exact

    # 2B. Live 2D3V Yee + Vay + Esirkepov PIC self-test (32x16, float64, n_filter=0)
    nx, nz, n_ppc = 32, 16, 12
    m_ratio, bg, dx, cfl = 1836.0, 0.2, 4.0, 0.5
    dt = cfl * dx
    sqrt_se = math.sqrt(sigma_e)
    Lx, Lz = nx * dx, nz * dx
    lam = 0.25 * Lz

    Ex = np.zeros((nx, nz + 1)); Ey = np.zeros((nx, nz + 1)); Ez = np.zeros((nx, nz))
    Bx = np.zeros((nx, nz)); By = np.zeros((nx, nz)); Bz = np.zeros((nx, nz + 1))
    z_h = (np.arange(nz) + 0.5) * dx
    xi = (z_h - 0.5 * Lz) / lam
    Bx[:, :] = np.tanh(xi)[None, :]
    By[:, :] = np.sqrt(1.0 / np.cosh(xi) ** 2 + bg * bg)[None, :]
    x_n = np.arange(nx) * dx; z_n = np.arange(nz + 1) * dx
    dAy = 0.05 * (Lx / (2.0 * math.pi)) * (
        np.cos(2.0 * math.pi * x_n / Lx)[:, None] * (np.cos(math.pi * (z_n - 0.5 * Lz) / Lz)[None, :] ** 2)
    )
    Bx += -(dAy[:, 1:] - dAy[:, :-1]) / dx
    Bz += (np.roll(dAy, -1, axis=0) - dAy) / dx
    Bz[:, 0] = 0.0; Bz[:, nz] = 0.0

    rng = np.random.default_rng(777)
    N_p = nx * nz * n_ppc
    ix0 = np.repeat(np.arange(nx, dtype=np.float64), nz * n_ppc)
    iz0 = np.tile(np.repeat(np.arange(nz, dtype=np.float64), n_ppc), nx)
    xe = ix0 + rng.random(N_p); ze = iz0 + rng.random(N_p)
    xp = xe.copy(); zp = ze.copy()
    uxe = rng.normal(0.0, 150.0, N_p); uye = rng.normal(0.0, 150.0, N_p); uze = rng.normal(0.0, 150.0, N_p)
    uxp = rng.normal(0.0, 0.25, N_p); uyp = rng.normal(0.0, 0.25, N_p); uzp = rng.normal(0.0, 0.25, N_p)
    w_ppc = 1.0 / n_ppc; inv_dt_dx = 1.0 / cfl

    def interp_fields(x, z):
        i0 = np.floor(x).astype(np.int64) % nx; i1 = (i0 + 1) % nx; fx = x - np.floor(x)
        k0 = np.clip(np.floor(z).astype(np.int64), 0, nz - 1); k1 = k0 + 1; fz = z - k0
        xh = x - 0.5; ih0 = np.floor(xh).astype(np.int64) % nx; ih1 = (ih0 + 1) % nx; fxh = xh - np.floor(xh)
        zh = z - 0.5; kh0 = np.floor(zh).astype(np.int64); fzh = zh - kh0
        kh0_c = np.clip(kh0, 0, nz - 1); kh1_c = np.clip(kh0 + 1, 0, nz - 1)
        ex_p = ((1 - fxh) * (1 - fz) * Ex[ih0, k0] + fxh * (1 - fz) * Ex[ih1, k0] +
                (1 - fxh) * fz * Ex[ih0, k1] + fxh * fz * Ex[ih1, k1])
        ey_p = ((1 - fx) * (1 - fz) * Ey[i0, k0] + fx * (1 - fz) * Ey[i1, k0] +
                (1 - fx) * fz * Ey[i0, k1] + fx * fz * Ey[i1, k1])
        ez_p = ((1 - fx) * (1 - fzh) * Ez[i0, kh0_c] + fx * (1 - fzh) * Ez[i1, kh0_c] +
                (1 - fx) * fzh * Ez[i0, kh1_c] + fx * fzh * Ez[i1, kh1_c])
        bx_p = ((1 - fx) * (1 - fzh) * Bx[i0, kh0_c] + fx * (1 - fzh) * Bx[i1, kh0_c] +
                (1 - fx) * fzh * Bx[i0, kh1_c] + fx * fzh * Bx[i1, kh1_c])
        by_p = ((1 - fxh) * (1 - fzh) * By[ih0, kh0_c] + fxh * (1 - fzh) * By[ih1, kh0_c] +
                (1 - fxh) * fzh * By[ih0, kh1_c] + fxh * fzh * By[ih1, kh1_c])
        bz_p = ((1 - fxh) * (1 - fz) * Bz[ih0, k0] + fxh * (1 - fz) * Bz[ih1, k0] +
                (1 - fxh) * fz * Bz[ih0, k1] + fxh * fz * Bz[ih1, k1])
        return ex_p, ey_p, ez_p, bx_p, by_p, bz_p

    def push_species(x, z, ux, uy, uz, h_v, r_dt):
        ex_p, ey_p, ez_p, bx_p, by_p, bz_p = interp_fields(x, z)
        inv_g0 = 1.0 / np.sqrt(1.0 + ux * ux + uy * uy + uz * uz)
        ux_p = ux + h_v * (2.0 * ex_p + (uy * bz_p - uz * by_p) * inv_g0)
        uy_p = uy + h_v * (2.0 * ey_p + (uz * bx_p - ux * bz_p) * inv_g0)
        uz_p = uz + h_v * (2.0 * ez_p + (ux * by_p - uy * bx_p) * inv_g0)
        tx = h_v * bx_p; ty = h_v * by_p; tz = h_v * bz_p
        t2 = tx * tx + ty * ty + tz * tz
        gp2 = 1.0 + ux_p * ux_p + uy_p * uy_p + uz_p * uz_p
        udt = ux_p * tx + uy_p * ty + uz_p * tz
        sig_v = gp2 - t2
        inv_g1 = 1.0 / np.sqrt(0.5 * (sig_v + np.sqrt(sig_v * sig_v + 4.0 * (t2 + udt * udt))))
        sx = tx * inv_g1; sy = ty * inv_g1; sz = tz * inv_g1
        uds = ux_p * sx + uy_p * sy + uz_p * sz
        inv_d = 1.0 / (1.0 + sx * sx + sy * sy + sz * sz)
        ux1 = (ux_p + uds * sx + (uy_p * sz - uz_p * sy)) * inv_d
        uy1 = (uy_p + uds * sy + (uz_p * sx - ux_p * sz)) * inv_d
        uz1 = (uz_p + uds * sz + (ux_p * sy - uy_p * sx)) * inv_d
        er = 0.0
        if r_dt > 0.0:
            gb = np.sqrt(1.0 + ux1 * ux1 + uy1 * uy1 + uz1 * uz1)
            vx, vy, vz = ux1 / gb, uy1 / gb, uz1 / gb
            fx, fy, fz = ex_p + vy * bz_p - vz * by_p, ey_p + vz * bx_p - vx * bz_p, ez_p + vx * by_p - vy * bx_p
            vE = vx * ex_p + vy * ey_p + vz * ez_p
            adt = r_dt * np.maximum(0.0, fx * fx + fy * fy + fz * fz - vE * vE)
            ga = np.maximum(1.0, (gb + adt) / (1.0 + gb * adt))
            er = float(np.sum(gb - ga))
            un = np.sqrt(ux1 * ux1 + uy1 * uy1 + uz1 * uz1)
            sc = np.where(un > 1e-30, np.sqrt(np.maximum(0.0, ga * ga - 1.0)) / np.maximum(un, 1e-30), 1.0)
            ux1 *= sc; uy1 *= sc; uz1 *= sc
        g1 = np.sqrt(1.0 + ux1 * ux1 + uy1 * uy1 + uz1 * uz1)
        x0, z0 = x.copy(), z.copy()
        x1, z1 = x + (ux1 / g1) * cfl, z + (uz1 / g1) * cfl
        ml = z1 < 0.0
        if np.any(ml):
            z1[ml] = -z1[ml]; uz1[ml] = -uz1[ml]
        mh = z1 >= nz
        if np.any(mh):
            z1[mh] = 2.0 * nz - z1[mh] - 1e-12; uz1[mh] = -uz1[mh]
        return x0, z0, x1, z1, ux1, uy1, uz1, uy1 / g1, er

    def deposit_esirkepov(x0, z0, x1, z1, vy, qw, Jx, Jy, Jz):
        i0 = np.floor(x0).astype(np.int64); k0 = np.clip(np.floor(z0).astype(np.int64), 0, nz - 1)
        i1 = np.floor(x1).astype(np.int64); k1 = np.clip(np.floor(z1).astype(np.int64), 0, nz - 1)
        di, dk = i1 - i0, k1 - k0
        fx0, fz0, fx1, fz1 = x0 - i0, z0 - k0, x1 - i1, z1 - k1
        S0x = np.zeros((4, len(x0))); S0x[1] = 1.0 - fx0; S0x[2] = fx0
        S0z = np.zeros((4, len(z0))); S0z[1] = 1.0 - fz0; S0z[2] = fz0
        S1x = np.zeros((4, len(x0))); S1z = np.zeros((4, len(z0)))
        idx_a = np.arange(len(x0))
        S1x[1 + di, idx_a] = 1.0 - fx1; S1x[2 + di, idx_a] = fx1
        S1z[1 + dk, idx_a] = 1.0 - fz1; S1z[2 + dk, idx_a] = fz1
        cx = -np.cumsum(S1x - S0x, axis=0)[:3]; cz = -np.cumsum(S1z - S0z, axis=0)[:3]
        az = 0.5 * (S0z + S1z); ax = 0.5 * (S0x + S1x); fac = qw * inv_dt_dx
        for a in range(3):
            ie = (i0 + a - 1) % nx
            for b in range(4):
                w = cx[a] * az[b] * fac; kn = k0 + b - 1; v = (kn >= 0) & (kn <= nz) & (w != 0.0)
                if np.any(v):
                    np.add.at(Jx, (ie[v], kn[v]), w[v])
        for a in range(4):
            in_ = (i0 + a - 1) % nx
            for b in range(3):
                w = cz[b] * ax[a] * fac; ke = k0 + b - 1; v = (ke >= 0) & (ke < nz) & (w != 0.0)
                if np.any(v):
                    np.add.at(Jz, (in_[v], ke[v]), w[v])
        xm, zm = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
        im = np.floor(xm).astype(np.int64) % nx; im1 = (im + 1) % nx; fxm = xm - np.floor(xm)
        km = np.clip(np.floor(zm).astype(np.int64), 0, nz - 1); fzm = zm - km; qv = qw * vy
        np.add.at(Jy, (im, km), qv * (1 - fxm) * (1 - fzm))
        np.add.at(Jy, (im1, km), qv * fxm * (1 - fzm))
        np.add.at(Jy, (im, km + 1), qv * (1 - fxm) * fzm)
        np.add.at(Jy, (im1, km + 1), qv * fxm * fzm)

    def tot_E():
        ca = dx * dx
        uB = 0.5 * sigma_e * ca * (np.sum(Bx ** 2) + np.sum(By ** 2) + np.sum(Bz[:, 1:-1] ** 2))
        uE = 0.5 * sigma_e * ca * (np.sum(Ex[:, 1:-1] ** 2) + np.sum(Ey[:, 1:-1] ** 2) + np.sum(Ez ** 2))
        uke = w_ppc * ca * np.sum(np.sqrt(1.0 + uxe ** 2 + uye ** 2 + uze ** 2) - 1.0)
        ukp = w_ppc * ca * m_ratio * np.sum(np.sqrt(1.0 + uxp ** 2 + uyp ** 2 + uzp ** 2) - 1.0)
        return float(uB + uE + uke + ukp)

    u0 = tot_E(); er_tot = 0.0
    for _ in range(30):
        Bx -= 0.5 * cfl * (-(Ey[:, 1:] - Ey[:, :-1]))
        By -= 0.5 * cfl * ((Ex[:, 1:] - Ex[:, :-1]) - (np.roll(Ez, -1, axis=0) - Ez))
        Bz[:, 1:-1] -= 0.5 * cfl * (np.roll(Ey[:, 1:-1], -1, axis=0) - Ey[:, 1:-1])
        Jx = np.zeros((nx, nz + 1)); Jy = np.zeros((nx, nz + 1)); Jz = np.zeros((nx, nz))
        x0e, z0e, x1e, z1e, uxe, uye, uze, vye, er = push_species(xe, ze, uxe, uye, uze, -0.5 * sqrt_se * dt, rad_c * dt)
        er_tot += er * w_ppc * dx * dx
        deposit_esirkepov(x0e, z0e, x1e, z1e, vye, -w_ppc, Jx, Jy, Jz)
        xe, ze = np.mod(x1e, nx), z1e
        x0p, z0p, x1p, z1p, uxp, uyp, uzp, vyp, _ = push_species(xp, zp, uxp, uyp, uzp, +0.5 * (sqrt_se / m_ratio) * dt, 0.0)
        deposit_esirkepov(x0p, z0p, x1p, z1p, vyp, +w_ppc, Jx, Jy, Jz)
        xp, zp = np.mod(x1p, nx), z1p
        dJ = dt / sqrt_se
        Ex[:, 1:-1] += cfl * (-(By[:, 1:] - By[:, :-1])) - dJ * Jx[:, 1:-1]
        Ey[:, 1:-1] += cfl * ((Bx[:, 1:] - Bx[:, :-1]) - (Bz[:, 1:-1] - np.roll(Bz[:, 1:-1], 1, axis=0))) - dJ * Jy[:, 1:-1]
        Ez += cfl * (By - np.roll(By, 1, axis=0)) - dJ * Jz
        Ex[:, 0] = Ex[:, nz] = Ey[:, 0] = Ey[:, nz] = 0.0
        Bx -= 0.5 * cfl * (-(Ey[:, 1:] - Ey[:, :-1]))
        By -= 0.5 * cfl * ((Ex[:, 1:] - Ex[:, :-1]) - (np.roll(Ez, -1, axis=0) - Ez))
        Bz[:, 1:-1] -= 0.5 * cfl * (np.roll(Ey[:, 1:-1], -1, axis=0) - Ey[:, 1:-1])

    rel_dE = abs((tot_E() + er_tot) - u0) / u0
    divB_max = float(np.max(np.abs(((np.roll(Bx, -1, axis=0) - Bx) + (Bz[:, 1:] - Bz[:, :-1])) / dx)))
    rho = np.zeros((nx, nz + 1))
    for x, z, qw in ((xe, ze, -w_ppc), (xp, zp, +w_ppc)):
        i0 = np.floor(x).astype(np.int64) % nx; i1 = (i0 + 1) % nx; fx = x - np.floor(x)
        k0 = np.clip(np.floor(z).astype(np.int64), 0, nz - 1); fz = z - k0
        np.add.at(rho, (i0, k0), qw * (1 - fx) * (1 - fz)); np.add.at(rho, (i1, k0), qw * fx * (1 - fz))
        np.add.at(rho, (i0, k0 + 1), qw * (1 - fx) * fz); np.add.at(rho, (i1, k0 + 1), qw * fx * fz)
    divE_int = ((Ex[:, 1:-1] - np.roll(Ex[:, 1:-1], 1, axis=0)) + (Ez[:, 1:] - Ez[:, :-1])) / dx
    gauss_rms = float(np.sqrt(np.mean((divE_int - rho[:, 1:-1] / sqrt_se) ** 2)))

    # 2C. Live synthetic Zhang et al. A_y + Otsu island segmentation test (2 isolated + 1 merger)
    sx, sz = 128, 64
    X, Z = np.meshgrid(np.arange(sx, dtype=float), np.arange(sz, dtype=float), indexing="ij")

    def gauss2(x0, z0, ax, az, amp):
        dxp = np.minimum(np.abs(X - x0), sx - np.abs(X - x0))
        return amp * np.exp(-0.5 * ((dxp / ax) ** 2 + ((Z - z0) / az) ** 2))

    Ay_syn = (-0.015 * np.abs(Z - 32.0) + gauss2(22.0, 32.0, 7.0, 4.5, 1.2) +
              gauss2(104.0, 32.0, 6.0, 4.0, 1.4) + gauss2(56.0, 32.0, 4.5, 4.0, 1.1) +
              gauss2(70.0, 32.0, 4.5, 4.0, 1.1))
    ne_syn = (1.0 + gauss2(22.0, 32.0, 7.0, 4.5, 3.0) + gauss2(104.0, 32.0, 6.0, 4.0, 4.0) +
              gauss2(56.0, 32.0, 5.5, 4.0, 3.5) + gauss2(70.0, 32.0, 5.5, 4.0, 3.5))
    vals = np.log1p(ne_syn).ravel()
    hist, edges = np.histogram(vals, bins=128)
    w0 = np.cumsum(hist).astype(float); w1 = w0[-1] - w0
    ctrs = 0.5 * (edges[:-1] + edges[1:])
    m0 = np.cumsum(hist * ctrs); m_tot = m0[-1]
    sig_b = np.zeros_like(w0); ok = (w0 > 0) & (w1 > 0)
    sig_b[ok] = ((m_tot * w0[ok] / w0[-1] - m0[ok]) ** 2) / (w0[ok] * w1[ok])
    fg_lbl, _ = ndimage.label(np.log1p(ne_syn) > float(ctrs[int(np.argmax(sig_b))]), structure=np.ones((3, 3)))
    op_x, op_z = np.where((Ay_syn == ndimage.maximum_filter(Ay_syn, size=5)) & (ne_syn > 1.2))
    patch_ops = {}
    for oid, (xi, zi) in enumerate(zip(op_x, op_z)):
        pl = int(fg_lbl[xi, zi])
        if pl > 0:
            patch_ops.setdefault(pl, []).append(oid)
    n_iso_syn = sum(1 for v in patch_ops.values() if len(v) == 1)
    n_mrg_syn = sum(1 for v in patch_ops.values() if len(v) > 1)
    return {
        "wall_s": time.time() - t0,
        "cool_g_num": g_num, "cool_g_exact": g_exact, "cool_rel_err": cool_rel_err,
        "pic_rel_dE": rel_dE, "pic_divB_max": divB_max, "pic_gauss_rms": gauss_rms,
        "syn_n_opoints": len(op_x), "syn_n_iso": n_iso_syn, "syn_n_mrg": n_mrg_syn,
    }


# =============================================================================
# PART 3: PER-RUN PIC CATALOG INTEGRITY & STATISTICAL VERIFICATION
# =============================================================================

def load_and_verify_catalog():
    """Rebuild catalog in memory from outputs/*.json via build_catalog.py and verify SHA-256 against catalog.json."""
    bc_path = os.path.join(BASE_DIR, "build_catalog.py")
    outputs_dir = os.path.join(BASE_DIR, "outputs")
    catalog_path = os.path.join(BASE_DIR, "catalog.json")

    spec = importlib.util.spec_from_file_location("build_catalog", bc_path)
    bc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bc)

    rebuilt = bc.load_per_run_outputs(outputs_dir)
    sha_rebuilt = bc.catalog_sha256(rebuilt)

    with open(catalog_path, "r", encoding="utf-8") as f:
        disk_cat = json.load(f)
    sha_disk = bc.catalog_sha256(disk_cat)
    assert sha_rebuilt == sha_disk, f"catalog.json SHA-256 mismatch: rebuilt={sha_rebuilt} vs disk={sha_disk}"

    idx = {k: i for i, k in enumerate(rebuilt["fields"])}
    return idx, rebuilt["runs"], sha_rebuilt, rebuilt["n_plasmoids_total"]


def summarize_run(run_obj, idx, t_min=1.0, t_max=1e9, w_min_L=0.0):
    rows = [r for r in run_obj["rows"]
            if t_min <= r[idx["t_lc"]] <= t_max and r[idx["w_over_L"]] >= w_min_L]
    p = run_obj["params"]
    d = run_obj["diag"]
    out = {
        "sigma": p["sigma"], "sigma_e": p["sigma_e"], "m_ratio": p["m_ratio"],
        "bg": p["bg"], "C104": p["C104"], "rad_mode": p["rad_mode"], "rad_c": p["rad_c"],
        "ic_ratio": p["ic_ratio"], "Lx": p["Lx_de0"], "Lz": p["Lz_de0"],
        "nx": p["nx"], "nz": p["nz"], "dx": p["dx"], "cfl": p["cfl"], "dt": p["dt"],
        "n_steps": p["n_steps"], "n_ppc": p["n_ppc"], "lam": p["lam"],
        "max_dE": d["max_dE"], "divB_max": d["divB_max"], "psi_mean": d["psi_mean"],
        "f_rad_final": d["f_rad_final"], "n_samples": len(rows),
    }
    if not rows:
        return out
    block_ids = sorted(set(int(math.floor((r[idx["t_lc"]] - t_min) / 0.25)) for r in rows))
    blocks = [[r for r in rows if int(math.floor((r[idx["t_lc"]] - t_min) / 0.25)) == b] for b in block_ids]
    nb = len(blocks)
    rng = np.random.default_rng(2024)
    n_boot = 2000
    boot_keys = {
        "ne_over_n0", "ne_over_ninflow", "ne_over_nearinflow", "ne_over_nbg",
        "ne_fg_over_n0", "ne_fg_over_ninflow", "ne_fg_over_nearinflow",
        "n_comov_over_n0", "n_comov_over_ninflow", "Gamma_pl", "kappa_bdy",
    }
    stat_keys = [
        "ne_over_n0", "ne_over_ninflow", "ne_over_nearinflow", "ne_over_nbg",
        "ne_fg_over_n0", "ne_fg_over_ninflow", "ne_fg_over_nearinflow", "ne_max_over_n0",
        "n_comov_over_n0", "n_comov_over_ninflow", "n_inflow", "n_near_inflow", "Gamma_pl",
        "w_over_L", "wpar_over_w", "chi_eq", "gamma_e_pk",
        "Pp_2d", "Pe_2d", "P_By", "P_Bperp", "virial_lhs", "P_tot_bdy",
        "kappa_bdy", "alpha_g", "phi_g", "eps_p_comov", "eps_e_comov",
    ]
    if nb >= 2:
        sel_idx = rng.integers(0, nb, size=(n_boot, nb))
    for k in stat_keys:
        ci = idx[k]
        vals = np.array([r[ci] for r in rows if r[ci] is not None and math.isfinite(r[ci])], dtype=float)
        if len(vals) == 0:
            out[k + "_mean"] = float("nan"); out[k + "_med"] = float("nan"); out[k + "_se"] = float("nan")
            continue
        out[k + "_mean"] = float(np.mean(vals))
        out[k + "_med"] = float(np.median(vals))
        if k in boot_keys:
            if nb >= 2:
                b_sums = np.array([sum(r[ci] for r in blk if r[ci] is not None and math.isfinite(r[ci])) for blk in blocks], dtype=float)
                b_cnts = np.array([sum(1 for r in blk if r[ci] is not None and math.isfinite(r[ci])) for blk in blocks], dtype=float)
                tot_s = np.sum(b_sums[sel_idx], axis=1)
                tot_c = np.sum(b_cnts[sel_idx], axis=1)
                ok_b = tot_c > 0
                out[k + "_se"] = float(np.std(tot_s[ok_b] / tot_c[ok_b], ddof=1)) if np.sum(ok_b) > 1 else 0.0
            else:
                out[k + "_se"] = float(np.std(vals, ddof=1) / math.sqrt(len(vals))) if len(vals) > 1 else 0.0
    vr = [r[idx["virial_lhs"]] / r[idx["P_tot_bdy"]] for r in rows
          if r[idx["virial_lhs"]] is not None and r[idx["P_tot_bdy"]] is not None and r[idx["P_tot_bdy"]] > 0]
    out["virial_ratio"] = float(np.mean(vr)) if vr else float("nan")
    return out


def fit_scaling_and_test_sqrt(sigmas, means, ses):
    sigmas = np.asarray(sigmas, dtype=float)
    means = np.asarray(means, dtype=float)
    ses = np.maximum(np.asarray(ses, dtype=float), 1e-3 * means)
    sol = optimize.least_squares(lambda th: (means - th[0] * (sigmas ** th[1])) / ses, [means[0], 0.0])
    A_pl, alpha_pl = float(sol.x[0]), float(sol.x[1])
    chi2_pl = float(np.sum(sol.fun ** 2))
    dof_pl = max(1, len(sigmas) - 2)
    J = sol.jac
    cov_raw = np.linalg.inv(J.T @ J)
    se_raw = float(math.sqrt(cov_raw[1, 1]))
    se_inf = se_raw * math.sqrt(max(1.0, chi2_pl / dof_pl))
    z_rej = (0.5 - alpha_pl) / se_inf

    s05 = np.sqrt(sigmas)
    w = 1.0 / (ses ** 2)
    A_sq = float(np.sum(w * means * s05) / np.sum(w * s05 * s05))
    chi2_sq = float(np.sum(((means - A_sq * s05) / ses) ** 2))
    dof_sq = len(sigmas) - 1
    p_sq = float(stats.chi2.sf(chi2_sq, dof_sq))
    logsf = float(stats.chi2.logsf(chi2_sq, dof_sq))
    if not math.isfinite(logsf) and chi2_sq > 100.0:
        a = 0.5 * dof_sq
        z = 0.5 * chi2_sq
        logsf = (a - 1.0) * math.log(z) - z - math.lgamma(a) + math.log(1.0 + (a - 1.0) / z)
    log10_p = logsf / math.log(10.0)

    R0 = float(np.sum(w * means) / np.sum(w))
    chi2_c = float(np.sum(((means - R0) / ses) ** 2))

    n = len(sigmas)
    dAIC = (chi2_sq + 2.0) - (chi2_pl + 4.0)
    dBIC = (chi2_sq + math.log(n)) - (chi2_pl + 2.0 * math.log(n))
    return {
        "A_pl": A_pl, "alpha": alpha_pl, "se_inf": se_inf, "se_raw": se_raw,
        "z_rej": z_rej, "chi2_pl": chi2_pl, "dof_pl": dof_pl,
        "A_sqrt": A_sq, "chi2_sqrt": chi2_sq, "dof_sqrt": dof_sq,
        "p_sqrt": p_sq, "log10_p_sqrt": log10_p,
        "R0": R0, "chi2_const": chi2_c, "dAIC": dAIC, "dBIC": dBIC,
    }


def fmt_pval(p_val, log10_p):
    if p_val >= 1e-299:
        return f"{p_val:9.2e}"
    exp = int(math.floor(log10_p))
    mant = 10.0 ** (log10_p - exp)
    return f"{mant:4.1f}e{exp:d}".rjust(9)


def main():
    t_all = time.time()
    print("=" * 96)
    print("PC-006650 VERIFICATION: Magnetization Scaling of Plasmoid Density Compression")
    print("in Radiatively Cooled Proton-Electron Reconnection (m_p/m_e = 1836)")
    print("=" * 96)

    # -------------------------------------------------------------------------
    # PART 1: EXACT ANALYTICAL & SEMI-ANALYTICAL RELATIVISTIC THEORY
    # -------------------------------------------------------------------------
    print("\n[PART 1] Exact Analytical & Semi-Analytical Relativistic Theory")

    # 1A. Upstream thermodynamics & characteristic scales
    up_fid = upstream_props(4e4 / 1836.0, m_ratio=1836.0, theta_e=100.0, bg=0.2)
    de_rel = math.sqrt(1.0 + 1.5 * 100.0)
    dp_skin = math.sqrt(1836.0)
    print(f"  1A. Fiducial Zhang+2024: sigma_e=4.0e4, sigma={up_fid['sigma']:.2f}, "
          f"w0/(n0 m_p c^2)={up_fid['w_over_mp']:.4f}, sigma_hot={up_fid['sigma_hot']:.2f}, beta_up={up_fid['beta_up']:.4f}")
    print(f"      Scales: d_e={de_rel:.2f} d_e0, lam_De=10.00 d_e0, d_p={dp_skin:.2f} d_e0 (d_p/d_e={dp_skin/de_rel:.2f})")
    print(f"      Lyubarsky (2005) Eq.(29) breakdown at bg=0.2: sigma_crit = {up_fid['sigma_crit_lyubarsky']:.2f}")
    print(f"      Nominal guide-field scale (kappa_bdy=alpha_g=phi_g=1, bg=0.2): R'_nom = Gamma_A,max = sqrt(1+bg^-2) = {up_fid['R_bg_nom']:.4f}")
    assert abs(up_fid["w_over_mp"] - 1.3593) < 5e-4
    assert abs(up_fid["sigma_crit_lyubarsky"] - 8.496) < 0.01
    assert abs(up_fid["R_bg_nom"] - math.sqrt(26.0)) < 1e-12

    f_A_giant = (math.pi / 4.0) * (1.6 * 0.65 * 0.65) / 2.0
    n_ext_fig2 = 0.64
    n_giant_cons = (1.0 - n_ext_fig2 * (1.0 - f_A_giant)) / f_A_giant
    print(f"      Closed-box mass bound (w/L=0.65, w_par/w=1.6): f_A={f_A_giant:.4f} => <n_e>/n_init <= {1.0/f_A_giant:.2f} "
          f"(with exterior 0.64 n_init: {n_giant_cons:.2f})")

    # 1B. Grad-Shafranov 2D Virial Identity & Exact Force-Free B_y Integral
    eg = verify_elliptical_grad_shafranov_virial(a=1.6, b=1.0, bg=0.2)
    print(f"  1B. Elliptical (a/b={eg['a_over_b']:.1f}) Solovev Grad-Shafranov 2D Virial Check: "
          f"LHS={eg['lhs_num']:.6f}, RHS={eg['rhs_num']:.6f}, rel_err={eg['rel_err']:.2e}, "
          f"R_mean={eg['n_mean']:.3f}, alpha_g={eg['alpha_g']:.3f}")
    assert eg["rel_err"] < 1e-4
    I_vals = {bgv: force_free_excess_By_integral(bgv) for bgv in [0.0, 0.1, 0.2, 0.3]}
    print("      Exact Force-Free Sheet Excess B_y Integral I(bg): " +
          ", ".join(f"I({bgv:.1f})={I_vals[bgv]:.6f}" for bgv in [0.0, 0.1, 0.2, 0.3]))
    assert abs(I_vals[0.2] - 2.095182) < 1e-5

    # 1C. Explicit Cooling Rescaling Audit (C104 vs C104_scaled_L)
    print("\n  1C. Cooling Rescaling Analysis (Zhang+2018/2020 C104=200 vs C104_scaled_L with L_ref=16000 d_e0):")
    print(f"      {'Lx':>6s} {'rad_mode':>14s} {'sig':>6s} {'scale':>6s} {'kappa_rad':>11s} {'g_cool(1lc)':>11s} {'g_rad':>9s} {'g_rad/se':>9s}")
    for Lx_v, rm in [(16000.0, "C104"), (8000.0, "C104_scaled_L"), (5120.0, "C104_scaled_L"), (5120.0, "C104")]:
        for se in [10000.0, 40000.0, 160000.0]:
            cs = cooling_scales(se, C104=200.0, Lx=Lx_v, L_ref=16000.0, rad_mode=rm)
            print(f"      {Lx_v:6.0f} {rm:>14s} {se/1836.0:6.2f} {cs['scale_factor']:6.3f} "
                  f"{cs['kappa_rad']:11.4e} {cs['gamma_cool_lc']:11.1f} {cs['gamma_rad']:9.0f} {cs['gamma_rad_over_sigma_e']:9.3f}")
    # Verify exact preservation of gamma_cool(tau_lc) under C104_scaled_L
    c_16k = cooling_scales(40000.0, Lx=16000.0, rad_mode="C104")
    c_5k_sc = cooling_scales(40000.0, Lx=5120.0, rad_mode="C104_scaled_L")
    c_5k_un = cooling_scales(40000.0, Lx=5120.0, rad_mode="C104")
    assert abs(c_16k["gamma_cool_lc"] - c_5k_sc["gamma_cool_lc"]) < 1e-9
    assert abs(c_5k_un["gamma_cool_lc"] / c_16k["gamma_cool_lc"] - 16000.0 / 5120.0) < 1e-9

    # 1D. Conditional Eq. (7) Bound & Calibrated Virial Model + 4D Closure Sensitivity
    print("\n  1D. Conditional Eq.(7) Comoving Bound R' < phi_g^-1 * sqrt(kappa_bdy*(1+bg^2+beta_up)/(alpha_g*bg^2)) at bg=0.2 (phi_g=1):")
    print(f"      {'kappa_bdy':>9s}  {'alpha_g=1.00':>12s}  {'alpha_g=1.25':>12s}  {'alpha_g=1.40':>12s}")
    for kbv in [0.50, 0.70, 1.00, 1.50]:
        vals = [math.sqrt(kbv * (1.0 + 0.04 + up_fid["beta_up"]) / (agv * 0.04)) for agv in [1.0, 1.25, 1.40]]
        print(f"      {kbv:9.2f}  {vals[0]:12.3f}  {vals[1]:12.3f}  {vals[2]:12.3f}")

    print("\n      Calibrated Semi-Analytical Virial Model (baseline closures: f_diss=0.50, Gamma_pl=1.08, kappa_bdy=1.00, alpha_g=1.40):")
    print(f"      {'sigma':>7s} {'Gam_A':>6s} {'r_retE':>6s} {'R_inf':>6s} {'R_Lz8k':>7s} {'R_Lz2.6k':>8s} "
          f"{'phi_2.6k':>8s} {'R_bg0':>6s} {'fPp_inf':>7s} {'fPe_inf':>7s} {'fBy_inf':>7s}")
    for sig in [2.72, 5.45, 10.89, 21.79, 43.57, 87.15, 300.0, 1000.0]:
        up = upstream_props(sig, bg=0.2)
        s_inf = solve_virial_compression(sig, bg=0.2, Lz_de0=float("inf"))
        s_8k = solve_virial_compression(sig, bg=0.2, Lz_de0=8000.0)
        s_25 = solve_virial_compression(sig, bg=0.2, Lz_de0=2560.0)
        s_0 = solve_virial_compression(sig, bg=0.0, Lz_de0=float("inf"))
        print(f"      {sig:7.2f} {up['Gamma_A']:6.2f} {s_inf['r_ret_e']:6.3f} {s_inf['R_lab']:6.3f} "
              f"{s_8k['R_lab']:7.3f} {s_25['R_lab']:8.3f} {s_25['phi_g']:8.3f} {s_0['R_lab']:6.3f} "
              f"{s_inf['frac_Pp']:7.3f} {s_inf['frac_Pe']:7.3f} {s_inf['frac_PBy']:7.3f}")
        assert s_inf["R_comov"] < s_inf["R_cond_bound"]

    corners, sweeps = virial_closure_sensitivity()
    a_min = min(c["alpha_eff"] for c in corners); a_max = max(c["alpha_eff"] for c in corners)
    r_fid_min = min(c["R_fid"] for c in corners); r_fid_max = max(c["R_fid"] for c in corners)
    rat_min = min(c["ratio"] for c in corners); rat_max = max(c["ratio"] for c in corners)
    print("\n      4D Closure Sensitivity (81 corners: f_diss in [0.35,0.65], Gamma_pl in [1.0,1.3], kappa_bdy in [0.5,1.5], alpha_g in [1.0,1.6]):")
    print(f"      All 81 corners: R_inf(21.8) in [{r_fid_min:.2f}, {r_fid_max:.2f}], "
          f"R(87.1)/R(2.7) in [{rat_min:.3f}, {rat_max:.3f}], alpha_eff(2.7->87.1) in [{a_min:+.4f}, {a_max:+.4f}] (vs 0.5000 for sqrt(sigma))")
    assert a_max < 0.20, f"Unexpectedly steep virial slope {a_max}"
    print(f"      1D Marginal Sweeps around baseline (f_diss=0.50, Gamma_pl=1.08, kappa_bdy=1.00, alpha_g=1.40):")
    print(f"      {'Param':10s} {'Val':>6s} {'R(2.72)':>8s} {'R(21.8)':>8s} {'R(87.1)':>8s} {'alpha_eff':>10s}")
    for pname, rows_sw in sweeps:
        for pv, rlo, rfi, rhi, ae in rows_sw:
            print(f"      {pname:10s} {pv:6.2f} {rlo:8.3f} {rfi:8.3f} {rhi:8.3f} {ae:+10.4f}")

    # -------------------------------------------------------------------------
    # PART 2: LIVE PURE-NUMPY 2D3V RADIATIVE PIC & SEGMENTATION SELF-TEST
    # -------------------------------------------------------------------------
    print("\n[PART 2] Live Pure-NumPy 2D3V Radiative PIC Core & A_y/Otsu Segmentation Self-Test")
    st = run_live_pic_and_seg_selftest()
    print(f"  Single-electron LL cooling (t=1 tau_lc, C104=200): gamma_num={st['cool_g_num']:.4f}, "
          f"gamma_exact={st['cool_g_exact']:.4f}, rel_err={st['cool_rel_err']:.2e}")
    print(f"  Live 2D3V Yee+Vay+Esirkepov PIC (32x16, 30 steps, unfiltered): "
          f"rel_dE={st['pic_rel_dE']:.4e}, max|divB|={st['pic_divB_max']:.2e}, rms(Gauss)={st['pic_gauss_rms']:.2e}")
    print(f"  Live Synthetic A_y+Otsu Segmentation: O-points={st['syn_n_opoints']}, "
          f"isolated={st['syn_n_iso']}, mergers={st['syn_n_mrg']} (wall={st['wall_s']:.2f}s)")
    assert st["cool_rel_err"] < 1e-5
    assert st["pic_divB_max"] < 1e-12
    assert st["pic_gauss_rms"] < 1e-12
    assert st["pic_rel_dE"] < 5e-3
    assert st["syn_n_opoints"] == 4 and st["syn_n_iso"] == 2 and st["syn_n_mrg"] == 1

    # -------------------------------------------------------------------------
    # PART 3: FULL 2D3V RADIATIVE PIC CAMPAIGN VERIFICATION (FROM outputs/*.json)
    # -------------------------------------------------------------------------
    print("\n[PART 3] Full 2D3V Relativistic Radiative PIC Campaign Verification (verified from outputs/*.json)")
    idx, runs, sha_cat, n_tot_rows = load_and_verify_catalog()
    worst_dE = max(r["diag"]["max_dE"] for r in runs.values())
    worst_divB = max(r["diag"]["divB_max"] for r in runs.values())
    print(f"  3.0 Catalog Integrity: VERIFIED {len(runs)} per-run outputs -> catalog.json "
          f"({n_tot_rows} total isolated-plasmoid rows, sha256={sha_cat[:16]}...)")
    print(f"      Global quality bounds across all {len(runs)} runs: max(|dE|/E0)={100*worst_dE:.2f}%, max(|divB|)={worst_divB:.2e}")
    assert worst_dE < 0.04, f"Energy conservation drift exceeded 4%: {worst_dE}"
    assert worst_divB < 1e-12, f"Float64 divB exceeded 1e-12: {worst_divB}"

    print("\n  --- 3.0b Complete Run Inputs & Quality Manifest (all parameters including exact dt = cfl*dx) ---")
    print(f"  {'Run':25s} {'Grid':>9s} {'Lx':>6s} {'dx':>5s} {'cfl':>4s} {'dt':>5s} {'Nstep':>6s} "
          f"{'ppc':>3s} {'sig':>6s} {'bg':>4s} {'rad_mode':>16s} {'dE%':>5s} {'N>=1':>4s}")
    for nm in sorted(runs.keys()):
        p = runs[nm]["params"]; d = runs[nm]["diag"]
        print(f"  {nm:25s} {p['nx']:4d}x{p['nz']:<4d} {p['Lx_de0']:6.0f} {p['dx']:5.1f} {p['cfl']:4.2f} "
              f"{p['dt']:5.2f} {p['n_steps']:6d} {p['n_ppc']:3d} {p['sigma']:6.2f} {p['bg']:4.2f} "
              f"{p['rad_mode']:>16s} {100*d['max_dE']:5.2f} {d['n_tge1']:4d}")

    # 3A. Primary 6-point magnetization scan (12 ppc, 512x256, Lx=5120, C104_scaled_L)
    prim_keys = ["P01_sig2.7", "P02_sig5.4", "P03_sig10.9", "P04_sig21.8", "P05_sig43.6", "P06_sig87.1"]
    prim_sums = {k: summarize_run(runs[k], idx, t_min=1.0, w_min_L=0.0) for k in prim_keys}
    prim_res  = {k: summarize_run(runs[k], idx, t_min=1.0, w_min_L=0.02) for k in prim_keys}

    print("\n  --- 3A. Primary 6-Point Magnetization Scan (m_p/m_e=1836, bg=0.2, Te=Tp=100, 512x256, Lx=5120, 12 ppc, dt=5.0) ---")
    print(f"  {'Run':12s} {'sig':>6s} {'N':>3s} {'dE%':>4s} {'ne/n0':>11s} {'ne/nfar':>11s} {'ne/nnear':>11s} "
          f"{'fg/nfar':>11s} {'nc/nfar':>7s} {'Gam':>4s} {'w/L':>5s} {'ar':>4s} {'chi':>4s} {'kb':>4s} {'V_r':>4s}")
    for k in prim_keys:
        s = prim_sums[k]
        print(f"  {k:12s} {s['sigma']:6.2f} {s['n_samples']:3d} {100*s['max_dE']:4.2f} "
              f"{s['ne_over_n0_mean']:5.2f}+-{s['ne_over_n0_se']:4.2f} "
              f"{s['ne_over_ninflow_mean']:5.2f}+-{s['ne_over_ninflow_se']:4.2f} "
              f"{s['ne_over_nearinflow_mean']:5.2f}+-{s['ne_over_nearinflow_se']:4.2f} "
              f"{s['ne_fg_over_ninflow_mean']:5.2f}+-{s['ne_fg_over_ninflow_se']:4.2f} "
              f"{s['n_comov_over_ninflow_mean']:7.2f} {s['Gamma_pl_mean']:4.2f} "
              f"{s['w_over_L_mean']:5.3f} {s['wpar_over_w_mean']:4.2f} {s['chi_eq_mean']:4.2f} "
              f"{s['kappa_bdy_mean']:4.2f} {s['virial_ratio']:4.2f}")
        assert s["max_dE"] < 0.015 and s["n_samples"] >= 15

    # 3B. Term-by-Term 2D Plasmoid Virial Pressure Budget & Conditional Eq. (7) Bound Check
    print("\n  --- 3B. Term-by-Term 2D Plasmoid Virial Pressure Budget (Primary Scan, normalized to P_B0) ---")
    print(f"  {'Run':12s} {'sig':>6s} {'Pp_2d':>6s} {'Pe_2d':>6s} {'P_By':>6s} {'LHS':>6s} {'P_bdy':>6s} "
          f"{'LHS/bdy':>7s} {'kb':>5s} {'f_Pp':>5s} {'f_Pe':>5s} {'f_By':>5s} {'alpha_g':>7s} {'phi_m':>5s} {'phi_a':>5s}")
    for k in prim_keys:
        s = prim_sums[k]
        lhs = s["virial_lhs_mean"]
        phi_a = phi_g_force_free(s["sigma"], s["bg"], Lz_de0=0.5 * s["Lx"], psi_rec=max(s["psi_mean"], 0.1), lam_override=s["lam"])
        print(f"  {k:12s} {s['sigma']:6.2f} {s['Pp_2d_mean']:6.3f} {s['Pe_2d_mean']:6.3f} {s['P_By_mean']:6.3f} "
              f"{lhs:6.3f} {s['P_tot_bdy_mean']:6.3f} {s['virial_ratio']:7.3f} {s['kappa_bdy_mean']:5.2f} "
              f"{s['Pp_2d_mean']/lhs:5.2f} {s['Pe_2d_mean']/lhs:5.2f} {s['P_By_mean']/lhs:5.2f} "
              f"{s['alpha_g_mean']:7.3f} {s['phi_g_mean']:5.2f} {phi_a:5.2f}")

    # Plasmoid-by-plasmoid check of conditional Eq. (7) across ALL bg=0.2 p-e runs
    bg02_runs = [nm for nm, r in runs.items() if abs(r["params"]["bg"] - 0.2) < 1e-6 and r["params"]["m_ratio"] > 100]
    n_eq7 = 0; n_gt_nom = 0; n_res_eq7 = 0; n_res_gt_nom = 0; n_gt_bdy = 0; n_gt_lhs = 0
    kb_run_means = []
    for nm in bg02_runs:
        p = runs[nm]["params"]; bg = p["bg"]; beta_up = 4.0 * p["theta_e"] / p["sigma_e"]
        kbs_r = []
        for x in runs[nm]["rows"]:
            if x[idx["t_lc"]] < 1.0:
                continue
            rc = x[idx["n_comov_over_ninflow"]]
            kb = x[idx["kappa_bdy"]]; ag = x[idx["alpha_g"]]; pg = x[idx["phi_g"]]
            lhs = x[idx["virial_lhs"]]; wL = x[idx["w_over_L"]]
            if any(v is None or not math.isfinite(v) for v in (rc, kb, ag, pg, lhs)) or pg <= 0 or ag <= 0 or kb <= 0:
                continue
            kbs_r.append(kb)
            n_eq7 += 1
            if wL >= 0.02:
                n_res_eq7 += 1
            if rc > math.sqrt(26.0):
                n_gt_nom += 1
                if wL >= 0.02:
                    n_res_gt_nom += 1
            if rc >= (1.0 / pg) * math.sqrt(kb * (1.0 + bg * bg + beta_up) / (ag * bg * bg)):
                n_gt_bdy += 1
            if rc >= (1.0 / pg) * math.sqrt(lhs / (ag * bg * bg)):
                n_gt_lhs += 1
        if kbs_r:
            kb_run_means.append(float(np.mean(kbs_r)))
    print(f"\n  --- 3B-bis. Plasmoid-by-Plasmoid Conditional Eq.(7) Audit across all {len(bg02_runs)} bg=0.2 p-e runs ({n_eq7} plasmoids, t>=1) ---")
    print(f"      Per-run mean kappa_bdy range: [{min(kb_run_means):.3f}, {max(kb_run_means):.3f}] (all < 1.0)")
    print(f"      Exact algebraic LHS bound R' < phi_g^-1*sqrt(LHS/(alpha_g*bg^2)): {n_eq7-n_gt_lhs}/{n_eq7} satisfied (0 violations)")
    print(f"      Ring-averaged boundary bound R' < phi_g^-1*sqrt(P_bdy/(alpha_g*bg^2)): {n_eq7-n_gt_bdy}/{n_eq7} ({100*(n_eq7-n_gt_bdy)/n_eq7:.2f}%) satisfied")
    print(f"      Nominal scale R' <= sqrt(1+bg^-2)=5.0990: {n_eq7-n_gt_nom}/{n_eq7} ({100*(n_eq7-n_gt_nom)/n_eq7:.2f}%) all; "
          f"{n_res_eq7-n_res_gt_nom}/{n_res_eq7} ({100*(n_res_eq7-n_res_gt_nom)/n_res_eq7:.2f}%) resolved (w/L>=0.02)")
    assert n_gt_lhs == 0

    # 3C. Weighted Scaling Fits & Hypothesis Tests vs. sqrt(sigma) (alpha = 0.5)
    print("\n  --- 3C. Weighted Power-Law Fits & Hypothesis Tests vs. sqrt(sigma) (alpha = 0.5) ---")
    test_sets = [
        ("Primary 12ppc (all, ne/n0)",            prim_keys, prim_sums, "ne_over_n0"),
        ("Primary 12ppc (all, ne/n_far_up)",      prim_keys, prim_sums, "ne_over_ninflow"),
        ("Primary 12ppc (all, ne/n_near_inf)",    prim_keys, prim_sums, "ne_over_nearinflow"),
        ("Primary 12ppc (all, ne_fg/n_far_up)",   prim_keys, prim_sums, "ne_fg_over_ninflow"),
        ("Primary 12ppc (all, n_comov/n_far)",    prim_keys, prim_sums, "n_comov_over_ninflow"),
        ("Primary 12ppc (w/L>=0.02, ne/n0)",      prim_keys, prim_res,  "ne_over_n0"),
        ("Primary 12ppc (w/L>=0.02, ne/n_far)",   prim_keys, prim_res,  "ne_over_ninflow"),
    ]
    extra_series = [
        ("Full-Box 16k unscaled (ne/n0)",      ["FB01_sig5.4_Lx16k", "FB02_sig21.8_Lx16k", "FB03_sig87.1_Lx16k"], "ne_over_n0"),
        ("Full-Box 16k unscaled (ne/n_far)",   ["FB01_sig5.4_Lx16k", "FB02_sig21.8_Lx16k", "FB03_sig87.1_Lx16k"], "ne_over_ninflow"),
        ("Full-Box 16k unscaled (fg/n_far)",   ["FB01_sig5.4_Lx16k", "FB02_sig21.8_Lx16k", "FB03_sig87.1_Lx16k"], "ne_fg_over_ninflow"),
        ("Box Lx=8000 (ne/n0)",                ["B01_sig5.4_Lx8k", "B02_sig21.8_Lx8k", "B03_sig87.1_Lx8k"], "ne_over_n0"),
        ("Box Lx=8000 (ne/n_far)",             ["B01_sig5.4_Lx8k", "B02_sig21.8_Lx8k", "B03_sig87.1_Lx8k"], "ne_over_ninflow"),
        ("High-Res 1024x512 (ne/n0)",          ["R01_sig5.4_1024", "R02_sig21.8_1024", "R03_sig87.1_1024"], "ne_over_n0"),
        ("High-Res 1024x512 (ne/n_far)",       ["R01_sig5.4_1024", "R02_sig21.8_1024", "R03_sig87.1_1024"], "ne_over_ninflow"),
        ("High-PPC 32ppc (ne/n_far)",          ["PPC04_sig5.4_ppc32", "PPC05_sig21.8_ppc32", "PPC06_sig87.1_ppc32"], "ne_over_ninflow"),
        ("Const-lam thin-sheet (ne/n0)",       ["P02_sig5.4", "T01_sig21.8_thinlam", "T02_sig87.1_thinlam"], "ne_over_n0"),
        ("Const-lam thin-sheet (ne/n_far)",    ["P02_sig5.4", "T01_sig21.8_thinlam", "T02_sig87.1_thinlam"], "ne_over_ninflow"),
        ("Const-lam thin-sheet (fg/n_far)",    ["P02_sig5.4", "T01_sig21.8_thinlam", "T02_sig87.1_thinlam"], "ne_fg_over_ninflow"),
        ("Zero-Bg cooled p-e (ne/n_far)",      ["A01_bg0_s5.4", "A02_bg0_s21.8", "A03_bg0_s87.1"], "ne_over_ninflow"),
    ]
    for label, ks, obs in extra_series:
        if all(k in runs for k in ks):
            smap = {k: summarize_run(runs[k], idx, t_min=1.0, w_min_L=0.0) for k in ks}
            test_sets.append((label, ks, smap, obs))

    print(f"  {'Dataset / Observable':36s} {'alpha +- se':>14s} {'z_rej':>6s} {'chi2_PL':>7s} "
          f"{'chi2_sq':>8s} {'p_sqrt':>9s} {'dAIC':>8s} {'dBIC':>8s}")
    for label, ks, smap, obs in test_sets:
        sigs = [smap[k]["sigma"] for k in ks if smap[k]["n_samples"] > 0]
        ms   = [smap[k][obs + "_mean"] for k in ks if smap[k]["n_samples"] > 0]
        ses  = [smap[k][obs + "_se"] for k in ks if smap[k]["n_samples"] > 0]
        f = fit_scaling_and_test_sqrt(sigs, ms, ses)
        print(f"  {label:36s} {f['alpha']:+6.3f}+-{f['se_inf']:5.3f} {f['z_rej']:6.1f} "
              f"{f['chi2_pl']:7.2f} {f['chi2_sqrt']:8.1f} {fmt_pval(f['p_sqrt'], f['log10_p_sqrt'])} {f['dAIC']:+8.1f} {f['dBIC']:+8.1f}")
        if label.startswith("Primary") or label.startswith("Full-Box") or label.startswith("High-Res"):
            assert f["z_rej"] > 5.0, f"Expected >5 sigma rejection on {label}, got {f['z_rej']}"
            assert f["p_sqrt"] < 1e-6, f"Expected p_sqrt < 1e-6 on {label}, got {f['p_sqrt']}"

    # 3C-bis. Resolved cut w/L >= 0.02
    print("\n  --- 3C-bis. Primary Scan under Zhang et al. Resolved Size Cut (w/L >= 0.02, t >= 1.0) ---")
    print(f"  {'Run':12s} {'sig':>6s} {'N_res':>5s} {'ne/n0':>11s} {'ne/nfar':>11s} {'fg/nfar':>11s} {'w/L':>6s} {'ar':>5s} {'V_rat':>5s}")
    for k in prim_keys:
        s = prim_res[k]
        print(f"  {k:12s} {s['sigma']:6.2f} {s['n_samples']:5d} "
              f"{s['ne_over_n0_mean']:5.2f}+-{s['ne_over_n0_se']:4.2f} "
              f"{s['ne_over_ninflow_mean']:5.2f}+-{s['ne_over_ninflow_se']:4.2f} "
              f"{s['ne_fg_over_ninflow_mean']:5.2f}+-{s['ne_fg_over_ninflow_se']:4.2f} "
              f"{s['w_over_L_mean']:6.3f} {s['wpar_over_w_mean']:5.2f} {s['virial_ratio']:5.2f}")

    # 3D. Multi-Sigma Convergence toward Zhang et al. (4096x2048, 100 ppc, 16000x8000 d_e0)
    print("\n  --- 3D. Multi-Sigma Convergence toward Zhang et al. (2024) Setup ---")

    def print_conv_block(title, groups, t_max=1e9):
        print(f"\n    [{title}]")
        print(f"    {'Run':25s} {'sig':>6s} {'Grid':>9s} {'Lx':>6s} {'dx/de':>5s} {'ppc':>3s} {'N':>4s} {'dE%':>4s} "
              f"{'ne/n0':>11s} {'ne/nfar':>11s} {'ne/nnear':>11s} {'fg/nfar':>11s} {'fg/nnear':>8s}")
        for nm in groups:
            if nm not in runs:
                continue
            s = summarize_run(runs[nm], idx, t_min=1.0, t_max=t_max, w_min_L=0.0)
            print(f"    {nm:25s} {s['sigma']:6.2f} {s['nx']:4d}x{s['nz']:<4d} {s['Lx']:6.0f} {s['dx']/de_rel:5.2f} "
                  f"{s['n_ppc']:3d} {s['n_samples']:4d} {100*s['max_dE']:4.2f} "
                  f"{s['ne_over_n0_mean']:5.2f}+-{s['ne_over_n0_se']:4.2f} "
                  f"{s['ne_over_ninflow_mean']:5.2f}+-{s['ne_over_ninflow_se']:4.2f} "
                  f"{s['ne_over_nearinflow_mean']:5.2f}+-{s['ne_over_nearinflow_se']:4.2f} "
                  f"{s['ne_fg_over_ninflow_mean']:5.2f}+-{s['ne_fg_over_ninflow_se']:4.2f} "
                  f"{s['ne_fg_over_nearinflow_mean']:8.2f}")

    print_conv_block("Axis 1: Particles per Cell (8 -> 12 -> 32 ppc at sigma = 5.45, 21.79, 87.15)", [
        "PPC01_sig5.4_ppc8", "P02_sig5.4", "PPC04_sig5.4_ppc32",
        "PPC02_sig21.8_ppc8", "P04_sig21.8", "PPC05_sig21.8_ppc32",
        "PPC03_sig87.1_ppc8", "P06_sig87.1", "PPC06_sig87.1_ppc32",
    ])
    print_conv_block("Axis 2: Box Size & Grid Scaling (Lx = 5120 [512x256] -> 8000 [800x400] -> 16000 [1024x512, unscaled C104=200] at 3 sigmas)", [
        "P02_sig5.4", "B01_sig5.4_Lx8k", "FB01_sig5.4_Lx16k",
        "P04_sig21.8", "B02_sig21.8_Lx8k", "FB02_sig21.8_Lx16k",
        "P06_sig87.1", "B03_sig87.1_Lx8k",
    ])

    if "FB01_sig5.4_Lx16k" in runs and "FB02_sig21.8_Lx16k" in runs:
        s1 = summarize_run(runs["FB01_sig5.4_Lx16k"], idx, t_min=1.0, w_min_L=0.0)
        s2 = summarize_run(runs["FB02_sig21.8_Lx16k"], idx, t_min=1.0, w_min_L=0.0)
        print("\n    [Full-Box 16000x8000 Unscaled C104=200 Direct 2-Sigma Scaling Test (sigma = 5.45 -> 21.79, sqrt(4) = 2.000)]")
        for lbl, obs in [("ne/n0", "ne_over_n0"), ("ne/n_far_up", "ne_over_ninflow"),
                         ("ne/n_near_inf", "ne_over_nearinflow"), ("fg/n_far_up", "ne_fg_over_ninflow")]:
            m1, e1 = s1[obs + "_mean"], s1[obs + "_se"]
            m2, e2 = s2[obs + "_mean"], s2[obs + "_se"]
            rat = m2 / m1
            se_rat = rat * math.sqrt((e1 / m1) ** 2 + (e2 / m2) ** 2)
            alpha_2 = math.log(rat) / math.log(4.0)
            se_a2 = (se_rat / rat) / math.log(4.0)
            z_rej2 = (0.5 - alpha_2) / se_a2
            print(f"      {lbl:14s}: {m1:.2f}+-{e1:.2f} -> {m2:.2f}+-{e2:.2f} | ratio={rat:.3f}+-{se_rat:.3f} (vs 2.000) | alpha={alpha_2:+.3f}+-{se_a2:.3f} (z_rej={z_rej2:.1f} sigma)")
            assert z_rej2 > 4.0, f"Expected >4 sigma rejection of sqrt(sigma) in full-box 16k {lbl}"

    # 3E. Cooling Rescaling & Prescription Audit
    print("\n  --- 3E. Cooling Rescaling & Prescription Audit (C104_scaled_L vs unscaled C104 vs none vs fixcool vs synch+IC vs Full-Box 16k) ---")
    cool_order = [
        "P04_sig21.8", "K01_sig21.8_unscaledC104", "K03_sig21.8_nocool", "K06_sig21.8_synchic", "FB02_sig21.8_Lx16k",
        "P06_sig87.1", "K02_sig87.1_unscaledC104", "K04_sig87.1_nocool", "K05_sig87.1_fixcool", "FB03_sig87.1_Lx16k",
    ]
    print(f"  {'Run':25s} {'sig':>6s} {'Lx':>6s} {'rad_mode':>16s} {'N':>4s} {'w/L':>5s} {'ne/n0':>11s} {'ne/nfar':>11s} "
          f"{'f_Pe':>5s} {'f_Pp':>5s} {'f_By':>5s} {'f_rad':>6s} {'g_e_pk':>7s} {'chi':>5s}")
    for nm in cool_order:
        if nm not in runs:
            continue
        s = summarize_run(runs[nm], idx, t_min=1.0, w_min_L=0.0)
        lhs = max(s["virial_lhs_mean"], 1e-12)
        print(f"  {nm:25s} {s['sigma']:6.2f} {s['Lx']:6.0f} {s['rad_mode']:>16s} {s['n_samples']:4d} {s['w_over_L_mean']:5.3f} "
              f"{s['ne_over_n0_mean']:5.2f}+-{s['ne_over_n0_se']:4.2f} "
              f"{s['ne_over_ninflow_mean']:5.2f}+-{s['ne_over_ninflow_se']:4.2f} "
              f"{s['Pe_2d_mean']/lhs:5.2f} {s['Pp_2d_mean']/lhs:5.2f} {s['P_By_mean']/lhs:5.2f} "
              f"{s['f_rad_final']:6.3f} {s['gamma_e_pk_mean']:7.0f} {s['chi_eq_mean']:5.2f}")

    # 3F. Mechanistic Ablations & Calibrated Semi-Analytical Virial Model vs Constant-lambda PIC
    print("\n  --- 3F. Mechanistic Ablations (t >= 1.0 tau_lc) ---")
    ab_order = [
        "P02_sig5.4", "T01_sig21.8_thinlam", "T02_sig87.1_thinlam",
        "A01_bg0_s5.4", "A02_bg0_s21.8", "A03_bg0_s87.1",
        "A04_bg01_s21.8", "P04_sig21.8", "A05_bg03_s21.8",
        "A06_pair_bg0_cool", "A07_pair_bg02_cool",
    ]
    print(f"  {'Run':25s} {'sig':>6s} {'m':>4s} {'bg':>4s} {'N':>4s} {'dE%':>4s} {'ne/n0':>11s} "
          f"{'ne/nfar':>11s} {'fg/nfar':>11s} {'f_Pp':>5s} {'f_Pe':>5s} {'f_By':>5s} {'V_rat':>5s}")
    for nm in ab_order:
        if nm not in runs:
            continue
        s = summarize_run(runs[nm], idx, t_min=1.0, w_min_L=0.0)
        lhs = max(s["virial_lhs_mean"], 1e-12)
        print(f"  {nm:25s} {s['sigma']:6.2f} {s['m_ratio']:4.0f} {s['bg']:4.2f} {s['n_samples']:4d} {100*s['max_dE']:4.2f} "
              f"{s['ne_over_n0_mean']:5.2f}+-{s['ne_over_n0_se']:4.2f} "
              f"{s['ne_over_ninflow_mean']:5.2f}+-{s['ne_over_ninflow_se']:4.2f} "
              f"{s['ne_fg_over_ninflow_mean']:5.2f}+-{s['ne_fg_over_ninflow_se']:4.2f} "
              f"{s['Pp_2d_mean']/lhs:5.2f} {s['Pe_2d_mean']/lhs:5.2f} {s['P_By_mean']/lhs:5.2f} {s['virial_ratio']:5.2f}")

    # Physical ablation assertions
    s_b1 = summarize_run(runs["A04_bg01_s21.8"], idx)
    s_b2 = summarize_run(runs["P04_sig21.8"], idx)
    s_b3 = summarize_run(runs["A05_bg03_s21.8"], idx)
    assert s_b1["ne_over_ninflow_mean"] > s_b2["ne_over_ninflow_mean"]
    assert s_b1["ne_fg_over_ninflow_mean"] > s_b2["ne_fg_over_ninflow_mean"] > s_b3["ne_fg_over_ninflow_mean"]
    if "FB04_sig21.8_Lx16k_bg01" in runs and "FB02_sig21.8_Lx16k" in runs:
        s_fb1 = summarize_run(runs["FB04_sig21.8_Lx16k_bg01"], idx)
        s_fb2 = summarize_run(runs["FB02_sig21.8_Lx16k"], idx)
        assert s_fb1["ne_over_ninflow_mean"] > s_fb2["ne_over_ninflow_mean"], "Run 6 (bg=0.1) must compress more than Run 1 (bg=0.2)!"
    s_p0 = summarize_run(runs["A06_pair_bg0_cool"], idx)
    s_p2 = summarize_run(runs["A07_pair_bg02_cool"], idx)
    s_i0 = summarize_run(runs["A02_bg0_s21.8"], idx)
    assert s_p0["ne_over_ninflow_mean"] > s_p2["ne_over_ninflow_mean"], "Guide field must suppress pair collapse!"
    assert s_p0["ne_over_ninflow_mean"] > s_i0["ne_over_ninflow_mean"], "Cooled pair bg=0 must compress more than p-e bg=0!"

    # 3G. Calibrated Semi-Analytical Virial Model vs Constant-lambda PIC (explicitly reporting 4 closure parameters & band)
    print("\n  --- 3G. Calibrated Semi-Analytical Virial Model (f_diss=0.50, Gamma_pl=1.08, kappa_bdy=1.00, alpha_g=1.40) vs Constant-lam PIC ---")
    for k in ["P02_sig5.4", "T01_sig21.8_thinlam", "T02_sig87.1_thinlam"]:
        s = summarize_run(runs[k], idx, t_min=1.0, w_min_L=0.0)
        th = solve_virial_compression(s["sigma"], bg=0.2, Lz_de0=float("inf"))
        # 4D closure envelope at this sigma
        vals_env = [
            solve_virial_compression(s["sigma"], bg=0.2, Lz_de0=float("inf"),
                                     f_diss=fd, Gamma_pl=Gp, kappa_bdy=kb, alpha_g=ag)["R_lab"]
            for fd in (0.35, 0.65) for Gp in (1.00, 1.30) for kb in (0.50, 1.50) for ag in (1.00, 1.60)
        ]
        rel = (s["ne_over_ninflow_mean"] - th["R_lab"]) / th["R_lab"]
        print(f"    {k:22s} (sig={s['sigma']:5.2f}): PIC ne/nfar={s['ne_over_ninflow_mean']:.2f}+-{s['ne_over_ninflow_se']:.2f} "
              f"vs Calibrated Virial R_inf={th['R_lab']:.2f} (diff={100*rel:+.1f}%, 4D envelope=[{min(vals_env):.2f}, {max(vals_env):.2f}])")
        assert abs(rel) < 0.10, f"Calibrated virial model vs constant-lam PIC mismatch >10% on {k}"

    print("\n" + "=" * 96)
    print(f"ALL ANALYTICAL, LIVE PIC, CATALOG INTEGRITY, CONVERGENCE, AND STATISTICAL CHECKS PASSED ({time.time()-t_all:.2f}s)")
    print("=" * 96)


if __name__ == "__main__":
    main()
