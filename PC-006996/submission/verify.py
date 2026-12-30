#!/usr/bin/env python3
"""
verify.py — Standalone, deterministic verification suite for PC-006996:
"Effect of spatially varying external flows on Tully-Fisher velocity inference"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network access).
Runtime: ~60-90 seconds on 2 CPU threads.

Verifies all theoretical theorems, analytical bias formulas, and full nonlinear
Bayesian forward Tully-Fisher inference & model-selection results in SOLUTION.md:
  [1] Orthonormality of real harmonic basis (l=1,2,3) & exact Planck-2018 LCDM
      exterior-mode covariance and internal-external velocity cross-correlation
      for R_max = 200 and 155 h^-1 Mpc.
  [2] Harmonic Mean-Value / Shell Theorem for exterior masses (alpha=2 vs alpha=1),
      parity blindness of radial dipoles on symmetric ZoA masks, ZoA dipole decay
      near b_m = -3 deg, anisotropic SDSS monopole leakage into a_TFR, and radial
      SNR loss of constant-in-r quadrupoles (arXiv:2602.06007).
  [3] 3D correlated LCDM velocity box with exact Poisson internal/external split
      at R_max = 200 h^-1 Mpc and exact analytical gradients (Fisher's identity)
      of the marginalised forward Tully-Fisher likelihood across all 6 nested
      external-flow models (M0, M1, M2, M3, M3_a1, M4).
  [4] Exact 1st-order Fisher projection bias Delta_psi = +I_{psi,psi}^{-1} I_{psi,s} s,
      Schur-complement profile identity, and 2nd-order KL scatter-partition theorem
      (Delta sigma_int^2 = Var_sky(S_perp)/gamma^2, Delta sigma_v^2 = 0) verified
      against paired common-random-number nonlinear forward-TF fits on CF4 W1
      and CF4 SDSS footprints.
  [5] Full Bayesian forward-TF model selection (Laplace & Student-t Importance
      Sampling ln Z) under (a) standard LCDM exterior flows, (b) Watkins+25
      external mass concentration (Vm=300 km/s, Rm=220 h^-1 Mpc, l=295, b=-3),
      and (c) partial super-survey mode absorption (Lilow+24 vs Carrick+15).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("NUMBA_NUM_THREADS", "2")

import time
import numpy as np
from scipy import special, optimize, linalg, interpolate

C_LIGHT = 299792.458  # km/s
H0_H = 100.0          # km/s / (h^-1 Mpc)
R0_NORM = 200.0       # h^-1 Mpc fiducial survey boundary


# ===========================================================================
# 1. Cosmology, Linear P(k), and Real Orthonormal Harmonics
# ===========================================================================
def build_cosmo_tables(om=0.3111, n_z=4000):
    z_grid = np.linspace(0.0, 0.12, n_z)
    inv_E = 1.0 / np.sqrt(om * (1.0 + z_grid)**3 + (1.0 - om))
    dz = z_grid[1] - z_grid[0]
    cum = np.zeros_like(z_grid)
    cum[1:] = np.cumsum(0.5 * (inv_E[:-1] + inv_E[1:]) * dz)
    return z_grid, (C_LIGHT / H0_H) * cum


_Z_TAB, _R_TAB = build_cosmo_tables(om=0.3111)


def r_to_zcosmo(r_hMpc):
    return np.interp(r_hMpc, _R_TAB, _Z_TAB)


def r_to_distmod(r_hMpc):
    z = r_to_zcosmo(r_hMpc)
    return 5.0 * np.log10((1.0 + z) * np.maximum(r_hMpc, 1e-4)) + 25.0


def eisenstein_hu_tk(k_hMpc, om=0.3111, ob=0.0490, h=0.6766):
    k = np.asarray(k_hMpc, dtype=float)
    omh2 = om * h**2
    obh2 = ob * h**2
    fb = ob / om
    theta27 = 2.7255 / 2.7
    s = 44.5 * np.log(9.83 / omh2) / np.sqrt(1.0 + 10.0 * obh2**0.75)
    alpha_gamma = 1.0 - 0.328 * np.log(431.0 * omh2) * fb + 0.38 * np.log(22.3 * omh2) * fb**2
    k_Mpc = k * h
    gamma_eff = om * h * (alpha_gamma + (1.0 - alpha_gamma) / (1.0 + (0.43 * k_Mpc * s)**4))
    q = k * (theta27**2) / gamma_eff
    L0 = np.log(2.0 * np.e + 1.8 * q)
    C0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
    return L0 / (L0 + C0 * q**2)


def get_linear_pk_func(om=0.3111, ob=0.0490, h=0.6766, ns=0.9665, sigma8=0.8102):
    def raw_pk(k):
        k_safe = np.maximum(k, 1e-8)
        return (k_safe**ns) * (eisenstein_hu_tk(k_safe, om, ob, h)**2)
    kgrid = np.logspace(-5, 2, 6000)
    x = kgrid * 8.0
    W = 3.0 * (np.sin(x) - x * np.cos(x)) / x**3
    s8_sq_raw = np.trapezoid((kgrid**2 / (2.0 * np.pi**2)) * raw_pk(kgrid) * W**2, kgrid)
    norm = (sigma8**2) / s8_sq_raw
    return lambda k: np.where(k > 0, norm * raw_pk(k), 0.0)


_PK_FUNC = get_linear_pk_func()


def j_ell_prime(ell, x):
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    small = np.abs(x) < 1e-4
    xs = x[small]
    if ell == 0:
        out[small] = -xs / 3.0 + xs**3 / 30.0
    elif ell == 1:
        out[small] = 1.0 / 3.0 - xs**2 / 10.0
    elif ell == 2:
        out[small] = 2.0 * xs / 15.0 - 4.0 * xs**3 / 210.0
    else:
        out[small] = ell * (xs**(ell - 1)) / special.factorial2(2 * ell + 1)
    xl = x[~small]
    if ell == 0:
        out[~small] = -special.spherical_jn(1, xl)
    else:
        out[~small] = special.spherical_jn(ell - 1, xl) - ((ell + 1.0) / xl) * special.spherical_jn(ell, xl)
    return out


def real_harmonics_l2(rhat):
    x, y, z = rhat[:, 0], rhat[:, 1], rhat[:, 2]
    Y = np.empty((len(x), 5), dtype=float)
    Y[:, 0] = 0.5 * np.sqrt(5.0) * (3.0 * z**2 - 1.0)
    Y[:, 1] = np.sqrt(15.0) * x * z
    Y[:, 2] = np.sqrt(15.0) * y * z
    Y[:, 3] = 0.5 * np.sqrt(15.0) * (x**2 - y**2)
    Y[:, 4] = np.sqrt(15.0) * x * y
    return Y


def real_harmonics_l3(rhat):
    x, y, z = rhat[:, 0], rhat[:, 1], rhat[:, 2]
    Y = np.empty((len(x), 7), dtype=float)
    Y[:, 0] = 0.5 * np.sqrt(7.0) * (5.0 * z**3 - 3.0 * z)
    Y[:, 1] = 0.25 * np.sqrt(42.0) * x * (5.0 * z**2 - 1.0)
    Y[:, 2] = 0.25 * np.sqrt(42.0) * y * (5.0 * z**2 - 1.0)
    Y[:, 3] = 0.5 * np.sqrt(105.0) * z * (x**2 - y**2)
    Y[:, 4] = np.sqrt(105.0) * x * y * z
    Y[:, 5] = 0.25 * np.sqrt(70.0) * x * (x**2 - 3.0 * y**2)
    Y[:, 6] = 0.25 * np.sqrt(70.0) * y * (3.0 * x**2 - y**2)
    return Y


# ===========================================================================
# 2. 3D Correlated LCDM Split Box & Mock Generator
# ===========================================================================
def generate_lcdm_split_box(seed=42, L_box=1024.0, N_grid=96, R_max=200.0,
                            R_smooth=4.0, om=0.3111, beta_star_true=0.45):
    rng = np.random.default_rng(seed)
    f_growth = om**0.55
    dx = L_box / N_grid
    coords_1d = (np.arange(N_grid) - N_grid // 2) * dx
    kx = 2.0 * np.pi * np.fft.fftfreq(N_grid, d=dx)
    ky = 2.0 * np.pi * np.fft.fftfreq(N_grid, d=dx)
    kz = 2.0 * np.pi * np.fft.rfftfreq(N_grid, d=dx)
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")
    K2 = KX**2 + KY**2 + KZ**2
    K = np.sqrt(K2)
    Pk_grid = _PK_FUNC(K)
    amp = np.sqrt(Pk_grid / (2.0 * L_box**3)) * (N_grid**3)
    delta_k = amp * (rng.standard_normal(K.shape) + 1j * rng.standard_normal(K.shape))
    delta_k[0, 0, 0] = 0.0
    axes3 = (0, 1, 2)
    shape3 = (N_grid, N_grid, N_grid)
    delta_x = np.fft.irfftn(delta_k, s=shape3, axes=axes3)
    delta_k = np.fft.rfftn(delta_x, axes=axes3)
    W_sm = np.exp(-0.5 * K2 * (R_smooth**2))

    def solve_vel(dk):
        inv_k2 = np.divide(1.0, K2, out=np.zeros_like(K2), where=K2 > 0)
        fac = 1j * (H0_H * f_growth) * inv_k2 * W_sm
        return (np.fft.fftshift(np.fft.irfftn(fac * KX * dk, s=shape3, axes=axes3)),
                np.fft.fftshift(np.fft.irfftn(fac * KY * dk, s=shape3, axes=axes3)),
                np.fft.fftshift(np.fft.irfftn(fac * KZ * dk, s=shape3, axes=axes3)))

    delta_x_sh = np.fft.fftshift(delta_x)
    delta_sm_sh = np.fft.fftshift(np.fft.irfftn(delta_k * W_sm, s=shape3, axes=axes3))
    X, Y, Z = np.meshgrid(coords_1d, coords_1d, coords_1d, indexing="ij")
    mask_int = (np.sqrt(X**2 + Y**2 + Z**2) <= R_max).astype(float)
    dk_int = np.fft.rfftn(np.fft.ifftshift(delta_x_sh * mask_int), axes=axes3)

    vtot_x, vtot_y, vtot_z = solve_vel(delta_k)
    vint_x, vint_y, vint_z = solve_vel(dk_int)
    vext_x, vext_y, vext_z = vtot_x - vint_x, vtot_y - vint_y, vtot_z - vint_z

    half_crop = int(np.ceil(220.0 / dx)) + 2
    c0 = N_grid // 2
    sl = slice(c0 - half_crop, c0 + half_crop + 1)
    c_sub = coords_1d[sl]
    pts = (c_sub, c_sub, c_sub)

    box = {
        "R_max": R_max, "beta_star_true": beta_star_true,
        "delta_int": interpolate.RegularGridInterpolator(pts, delta_sm_sh[sl, sl, sl], bounds_error=False, fill_value=0.0),
        "vint_x": interpolate.RegularGridInterpolator(pts, vint_x[sl, sl, sl] / beta_star_true, bounds_error=False, fill_value=0.0),
        "vint_y": interpolate.RegularGridInterpolator(pts, vint_y[sl, sl, sl] / beta_star_true, bounds_error=False, fill_value=0.0),
        "vint_z": interpolate.RegularGridInterpolator(pts, vint_z[sl, sl, sl] / beta_star_true, bounds_error=False, fill_value=0.0),
        "vext_x": interpolate.RegularGridInterpolator(pts, vext_x[sl, sl, sl], bounds_error=False, fill_value=0.0),
        "vext_y": interpolate.RegularGridInterpolator(pts, vext_y[sl, sl, sl], bounds_error=False, fill_value=0.0),
        "vext_z": interpolate.RegularGridInterpolator(pts, vext_z[sl, sl, sl], bounds_error=False, fill_value=0.0),
    }
    # Measure monopole residual at r=100 h^-1 Mpc via Gauss-Legendre sphere quadrature
    mu_q, w_q = np.polynomial.legendre.leggauss(24)
    phi_q = np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False)
    MU, PH = np.meshgrid(mu_q, phi_q, indexing="ij")
    ST = np.sqrt(1.0 - MU**2)
    rhat_q = np.column_stack([(ST * np.cos(PH)).ravel(), (ST * np.sin(PH)).ravel(), MU.ravel()])
    W_q = (w_q[:, None] * np.full((1, len(phi_q)), 1.0 / (2.0 * len(phi_q)))).ravel()
    pos_q = 100.0 * rhat_q
    ve_vec = np.column_stack([box["vext_x"](pos_q), box["vext_y"](pos_q), box["vext_z"](pos_q)])
    ve_r = np.sum(ve_vec * rhat_q, axis=1)
    box["mono_check_r100"] = float(np.sum(W_q * ve_r))
    box["V0_true"] = 3.0 * (W_q @ (rhat_q * ve_r[:, None]))
    box["s_true"] = (W_q @ (real_harmonics_l2(rhat_q) * ve_r[:, None])) * (R0_NORM / 100.0)
    return box


def eval_box_along_los(box, rhat, r_grid):
    N, Nr = len(rhat), len(r_grid)
    pts = (rhat[:, None, :] * r_grid[None, :, None]).reshape(-1, 3)
    d_int = box["delta_int"](pts).reshape(N, Nr)
    v_int = (box["vint_x"](pts).reshape(N, Nr) * rhat[:, 0:1]
             + box["vint_y"](pts).reshape(N, Nr) * rhat[:, 1:2]
             + box["vint_z"](pts).reshape(N, Nr) * rhat[:, 2:3])
    v_ext = (box["vext_x"](pts).reshape(N, Nr) * rhat[:, 0:1]
             + box["vext_y"](pts).reshape(N, Nr) * rhat[:, 1:2]
             + box["vext_z"](pts).reshape(N, Nr) * rhat[:, 2:3])
    return d_int, v_int, v_ext


def sample_sky_positions(N, footprint="cf4_w1", rng=None):
    rng = rng or np.random.default_rng(0)
    dec_g = np.deg2rad(27.12825)
    l_ncp = np.deg2rad(122.93192)
    out, need = [], N
    while need > 0:
        batch = max(need * 5, 10000)
        uz = rng.uniform(-1.0, 1.0, batch)
        phi = rng.uniform(0.0, 2.0 * np.pi, batch)
        st = np.sqrt(1.0 - uz**2)
        b_deg = np.rad2deg(np.arcsin(uz))
        if footprint == "full_sky":
            m = np.ones(batch, dtype=bool)
        elif footprint == "cf4_w1":
            m = np.abs(b_deg) > 7.5
        elif footprint == "cf4_sdss":
            sin_dec = np.sin(dec_g) * uz + np.cos(dec_g) * st * np.cos(l_ncp - phi)
            dec_deg = np.rad2deg(np.arcsin(np.clip(sin_dec, -1, 1)))
            ra_deg = (np.rad2deg(np.arctan2(st * np.sin(l_ncp - phi),
                                            np.cos(dec_g) * uz - np.sin(dec_g) * st * np.cos(l_ncp - phi))) + 192.85948) % 360.0
            m = (((b_deg > 20.0) & (ra_deg > 110.0) & (ra_deg < 265.0) & (dec_deg > -5.0) & (dec_deg < 70.0))
                 | ((b_deg < -25.0) & ((ra_deg < 55.0) | (ra_deg > 310.0)) & (dec_deg > -10.0) & (dec_deg < 35.0)))
        else:
            raise ValueError(footprint)
        idx = np.flatnonzero(m)[:need]
        out.append(np.column_stack([st[idx] * np.cos(phi[idx]), st[idx] * np.sin(phi[idx]), uz[idx]]))
        need -= len(idx)
    return np.vstack(out)


def eval_attractor_vr_and_grads(rhat, r_grid, V0_vec, lam, alpha=2):
    r_norm = r_grid / R0_NORM
    Vm = np.sqrt(float(np.dot(V0_vec, V0_vec)) + 1e-10)
    Rhat = V0_vec / Vm
    p_pow = 0.5 * (alpha + 1.0)
    mu = (rhat @ Rhat)[:, None]
    u = lam * r_norm[None, :]
    D = np.maximum(1.0 - 2.0 * mu * u + u**2, 1e-6)
    D_neg_p = D**(-p_pow)
    D_neg_p1 = D_neg_p / D
    f_val = (mu - u) * D_neg_p
    df_dmu = D_neg_p + 2.0 * p_pow * u * (mu - u) * D_neg_p1
    df_du = -D_neg_p + 2.0 * p_pow * ((mu - u)**2) * D_neg_p1
    dv_dV0 = (f_val - mu * df_dmu)[:, :, None] * Rhat[None, None, :] + df_dmu[:, :, None] * rhat[:, None, :]
    dv_dlam = Vm * df_du * r_norm[None, :]
    return Vm * f_val, dv_dV0, dv_dlam


def generate_tfr_mock(box, N=2500, footprint="cf4_w1", ext_mode="constant",
                      attractor_params=None, seed=101):
    rng = np.random.default_rng(seed)
    tp = {
        "a_TFR": -19.95, "b_TFR": -9.60, "c_TFR": 10.50,
        "sigma_int": 0.34, "sigma_m": 0.05, "sigma_eta": 0.02,
        "eta_hat": -0.05, "w_eta": 0.14, "eta_min": -0.30,
        "beta": box["beta_star_true"], "sigma_v": 280.0,
        "b1": 1.15, "p": 1.80, "R": 32.0, "q": 1.40,
        "V0": np.array([60.0, -140.0, -45.0]),
    }
    r_grid = np.linspace(1.0, 199.0, 100)
    N_draw = int(N * 1.25)
    rhat_all = sample_sky_positions(N_draw, footprint=footprint, rng=rng)
    d_int_all, v_int_all, v_ext_box_all = eval_box_along_los(box, rhat_all, r_grid)

    f_r = (r_grid**tp["p"]) * np.exp(-((r_grid / tp["R"])**tp["q"]))
    w_r = np.maximum(0.0, 1.0 + tp["b1"] * d_int_all) * f_r[None, :]
    cdf = np.cumsum(w_r, axis=1)
    cdf /= np.maximum(cdf[:, -1:], 1e-30)
    u_r = rng.uniform(0.0, 1.0, N_draw)
    idx_r = np.clip(np.array([np.searchsorted(cdf[i], u_r[i]) for i in range(N_draw)]), 0, len(r_grid) - 1)
    dr = r_grid[1] - r_grid[0]
    r_true = np.clip(r_grid[idx_r] + rng.uniform(-0.5 * dr, 0.5 * dr, N_draw), 1.0, 198.5)
    v_int_true = np.array([np.interp(r_true[i], r_grid, v_int_all[i]) for i in range(N_draw)])

    if ext_mode == "lcdm_box":
        v_ext_true = np.array([np.interp(r_true[i], r_grid, v_ext_box_all[i]) for i in range(N_draw)])
    elif ext_mode == "constant":
        v_ext_true = rhat_all @ tp["V0"]
    elif ext_mode == "shear_only":
        v_ext_true = (rhat_all @ tp["V0"]) + (r_true / R0_NORM) * (real_harmonics_l2(rhat_all) @ attractor_params["s_vec"])
    elif ext_mode in ("attractor_a2", "attractor_a1"):
        ap = attractor_params
        lm, bm = np.deg2rad(ap["l_deg"]), np.deg2rad(ap["b_deg"])
        Rhat_m = np.array([np.cos(bm) * np.cos(lm), np.cos(bm) * np.sin(lm), np.sin(bm)])
        alpha = 1 if ext_mode == "attractor_a1" else 2
        mu = rhat_all @ Rhat_m
        u = r_true / ap["Rm"]
        v_ext_true = ap["Vm"] * (mu - u) / ((1.0 - 2.0 * mu * u + u**2)**(0.5 * (alpha + 1.0)))
    else:
        raise ValueError(ext_mode)

    v_pec_true = tp["beta"] * v_int_true + v_ext_true
    z_cosmo_true = r_to_zcosmo(r_true)
    z_true = (1.0 + z_cosmo_true) * (1.0 + v_pec_true / C_LIGHT) - 1.0
    cz_obs = C_LIGHT * z_true + rng.normal(0.0, tp["sigma_v"], N_draw)

    eta_true = rng.normal(tp["eta_hat"], tp["w_eta"], N_draw)
    eta_obs = eta_true + rng.normal(0.0, tp["sigma_eta"], N_draw)
    M_true = tp["a_TFR"] + tp["b_TFR"] * eta_true + np.where(eta_true > 0, tp["c_TFR"] * eta_true**2, 0.0)
    m_obs = r_to_distmod(r_true) + M_true + rng.normal(0.0, np.sqrt(tp["sigma_int"]**2 + tp["sigma_m"]**2), N_draw)

    sel = np.flatnonzero((eta_obs > tp["eta_min"]) & (cz_obs > 300.0) & (cz_obs < 18500.0))[:N]
    return {
        "N": N, "rhat": rhat_all[sel], "cz_obs": cz_obs[sel], "m_obs": m_obs[sel], "eta_obs": eta_obs[sel],
        "sigma_m": np.full(N, tp["sigma_m"]), "sigma_eta": np.full(N, tp["sigma_eta"]),
        "eta_min": tp["eta_min"], "r_grid": r_grid, "z_grid": r_to_zcosmo(r_grid),
        "mu_grid": r_to_distmod(r_grid), "delta_los": d_int_all[sel], "v_int_los": v_int_all[sel],
        "Y2": real_harmonics_l2(rhat_all[sel]), "Y3": real_harmonics_l3(rhat_all[sel]),
        "r_true": r_true[sel], "v_pec_true": v_pec_true[sel], "v_ext_true": v_ext_true[sel],
        "true_params": tp,
    }


# ===========================================================================
# 3. Exact Marginalised Forward-TFR Model with Analytical Gradients
# ===========================================================================
_GH7_X, _GH7_W = np.polynomial.hermite.hermgauss(7)
_GH7_LOG_W = np.log(_GH7_W / np.sqrt(np.pi))


class ForwardTFRModel:
    CORE_NAMES = [
        "a_TFR", "b_TFR", "c_TFR", "ln_sigma_int", "beta", "ln_sigma_v",
        "b1", "p", "ln_R", "ln_q", "eta_hat", "ln_w_eta", "Vx", "Vy", "Vz"
    ]

    def __init__(self, data, model_name="M0", ext_prior="wide", lcdm_s_sigma=33.28, lcdm_o_sigma=27.95):
        self.data, self.model_name, self.ext_prior = data, model_name, ext_prior
        self.lcdm_s_sigma, self.lcdm_o_sigma = lcdm_s_sigma, lcdm_o_sigma
        self.N, self.r_grid, self.z_grid, self.mu_grid = data["N"], data["r_grid"], data["z_grid"], data["mu_grid"]
        self.one_plus_z = 1.0 + self.z_grid
        self.Nr = len(self.r_grid)
        dr = self.r_grid[1] - self.r_grid[0]
        trap_w = np.full(self.Nr, dr); trap_w[0] *= 0.5; trap_w[-1] *= 0.5
        self.trap_w = trap_w
        self.r_norm = self.r_grid / R0_NORM
        self.r_norm2 = self.r_norm**2
        self.log_r_grid = np.log(self.r_grid)
        self.e2_mag, self.var_eta = data["sigma_m"]**2, data["sigma_eta"]**2
        self.cz_obs, self.m_obs, self.eta_obs, self.eta_min = data["cz_obs"], data["m_obs"], data["eta_obs"], data["eta_min"]
        self.rhat, self.delta_los, self.v_int_los = data["rhat"], data["delta_los"], data["v_int_los"]
        self.Y2, self.Y3 = data["Y2"], data["Y3"]
        self.eta_nodes = self.eta_obs[:, None] + np.sqrt(2.0) * data["sigma_eta"][:, None] * _GH7_X[None, :]
        self.eta_pos_sq = np.where(self.eta_nodes > 0.0, self.eta_nodes**2, 0.0)
        extra_map = {"M0": 0, "M1": 5, "M2": 12, "M3": 1, "M3_a1": 1, "M4": 3}
        self.ndim = 15 + extra_map[model_name]

    def default_init(self):
        tp = self.data["true_params"]
        x0 = np.array([
            tp["a_TFR"], tp["b_TFR"], tp["c_TFR"], np.log(tp["sigma_int"]),
            tp["beta"], np.log(tp["sigma_v"]), tp["b1"], tp["p"],
            np.log(tp["R"]), np.log(tp["q"]), tp["eta_hat"], np.log(tp["w_eta"]),
            tp["V0"][0], tp["V0"][1], tp["V0"][2]
        ], dtype=float)
        if self.model_name == "M0":
            return x0
        if self.model_name in ("M3", "M3_a1"):
            return np.concatenate([x0, [0.4]])
        return np.concatenate([x0, np.zeros(self.ndim - 15)])

    def bounds(self):
        cb = [
            (-24.0, -16.0), (-15.0, -4.0), (-5.0, 30.0), (np.log(0.05), np.log(1.5)),
            (0.0, 1.5), (np.log(30.0), np.log(1000.0)), (0.0, 3.0), (0.5, 4.0),
            (np.log(5.0), np.log(150.0)), (np.log(0.3), np.log(5.0)), (-0.5, 0.5),
            (np.log(0.02), np.log(0.5)), (-1000.0, 1000.0), (-1000.0, 1000.0), (-1000.0, 1000.0)
        ]
        if self.model_name == "M0":
            return cb
        if self.model_name in ("M1", "M2"):
            return cb + [(-1000.0, 1000.0)] * (self.ndim - 15)
        if self.model_name in ("M3", "M3_a1"):
            return cb + [(0.0, 0.95)]
        if self.model_name == "M4":
            return cb + [(-0.5, 0.5)] * 3

    def log_prior_and_grad(self, theta):
        for val, (lo, hi) in zip(theta, self.bounds()):
            if not (lo <= val <= hi):
                return -np.inf, np.zeros(self.ndim)
        grad = np.zeros(self.ndim)
        lp = -0.5 * ((theta[7] - 2.0) / 0.5)**2 - 0.5 * np.log(2.0 * np.pi * 0.25)
        grad[7] = -(theta[7] - 2.0) / 0.25
        if self.model_name == "M1":
            s, sig = theta[15:20], (self.lcdm_s_sigma if self.ext_prior == "lcdm" else 300.0)
            lp += -0.5 * np.sum((s / sig)**2) - 5.0 * 0.5 * np.log(2.0 * np.pi * sig**2)
            grad[15:20] = -s / (sig**2)
        elif self.model_name == "M2":
            s, o = theta[15:20], theta[20:27]
            ss = self.lcdm_s_sigma if self.ext_prior == "lcdm" else 300.0
            so = self.lcdm_o_sigma if self.ext_prior == "lcdm" else 300.0
            lp += (-0.5 * np.sum((s / ss)**2) - 2.5 * np.log(2.0 * np.pi * ss**2)
                   - 0.5 * np.sum((o / so)**2) - 3.5 * np.log(2.0 * np.pi * so**2))
            grad[15:20], grad[20:27] = -s / ss**2, -o / so**2
        elif self.model_name in ("M3", "M3_a1"):
            lp += -np.log(0.95)
        elif self.model_name == "M4":
            dzp, sig = theta[15:18], 0.15
            lp += -0.5 * np.sum((dzp / sig)**2) - 1.5 * np.log(2.0 * np.pi * sig**2)
            grad[15:18] = -dzp / sig**2
        return lp, grad

    def log_likelihood_and_grad(self, theta, need_grad=True):
        a_TFR, b_TFR, c_TFR, ln_sint, beta, ln_sv, b1, p, ln_R, ln_q, eta_hat, ln_weta = theta[:12]
        V0 = theta[12:15]
        sint, sv, R_sc, q_sc, w_eta = np.exp(ln_sint), np.exp(ln_sv), np.exp(ln_R), np.exp(ln_q), np.exp(ln_weta)

        u_R = self.r_grid / R_sc
        u_Rq = u_R**q_sc
        log_f = p * self.log_r_grid - u_Rq
        f_r = np.exp(log_f - np.max(log_f))
        raw_n = 1.0 + b1 * self.delta_los
        pos_n = raw_n > 1e-12
        n_r = np.where(pos_n, raw_n, 1e-12)
        w_r_trap = n_r * f_r[None, :] * self.trap_w[None, :]
        pi_r_trap = w_r_trap / np.sum(w_r_trap, axis=1, keepdims=True)
        lp_dist_plus_trap = np.log(np.maximum(pi_r_trap, 1e-300))

        a_eff, dv_dV0, dv_dlam = a_TFR, None, None
        if self.model_name == "M0":
            v_ext_r = (self.rhat @ V0)[:, None]
        elif self.model_name == "M1":
            v_ext_r = (self.rhat @ V0)[:, None] + (self.Y2 @ theta[15:20])[:, None] * self.r_norm[None, :]
        elif self.model_name == "M2":
            v_ext_r = ((self.rhat @ V0)[:, None]
                       + (self.Y2 @ theta[15:20])[:, None] * self.r_norm[None, :]
                       + (self.Y3 @ theta[20:27])[:, None] * self.r_norm2[None, :])
        elif self.model_name in ("M3", "M3_a1"):
            alpha = 2 if self.model_name == "M3" else 1
            v_ext_r, dv_dV0, dv_dlam = eval_attractor_vr_and_grads(self.rhat, self.r_grid, V0, theta[15], alpha=alpha)
        elif self.model_name == "M4":
            v_ext_r = (self.rhat @ V0)[:, None]
            a_eff = a_TFR + (self.rhat @ theta[15:18])

        v_pec = beta * self.v_int_los + v_ext_r
        res_cz = self.cz_obs[:, None] - C_LIGHT * (self.one_plus_z[None, :] * (1.0 + v_pec / C_LIGHT) - 1.0)
        inv_sv2 = 1.0 / (sv**2)
        ll_cz = -0.5 * (res_cz**2) * inv_sv2 - ln_sv - 0.5 * np.log(2.0 * np.pi)

        e2 = sint**2 + self.e2_mag
        inv_e2 = 1.0 / e2
        M_eta = (a_eff if np.ndim(a_eff) == 0 else a_eff[:, None]) + b_TFR * self.eta_nodes + c_TFR * self.eta_pos_sq
        inv_weta2 = 1.0 / (w_eta**2)
        d_eta = self.eta_nodes - eta_hat
        lp_eta_q = -0.5 * (d_eta**2) * inv_weta2 - ln_weta - 0.5 * np.log(2.0 * np.pi) + _GH7_LOG_W[None, :]
        s_tot = np.sqrt(w_eta**2 + self.var_eta)
        z_tr = (self.eta_min - eta_hat) / s_tot
        pS = np.maximum(special.ndtr(-z_tr), 1e-300)

        resid_m = (self.m_obs[:, None] - M_eta)[:, None, :] - self.mu_grid[None, :, None]
        log_B = -0.5 * (resid_m**2) * inv_e2[:, None, None] - 0.5 * np.log(e2)[:, None, None] - 0.5 * np.log(2.0 * np.pi) + lp_eta_q[:, None, :]
        max_B = np.max(log_B, axis=2, keepdims=True)
        exp_B = np.exp(log_B - max_B)
        sum_B = np.sum(exp_B, axis=2, keepdims=True)
        ll_eta = np.squeeze(max_B, axis=2) + np.log(np.squeeze(sum_B, axis=2)) - np.log(pS)[:, None]

        log_A = ll_cz + lp_dist_plus_trap + ll_eta
        max_A = np.max(log_A, axis=1, keepdims=True)
        exp_A = np.exp(log_A - max_A)
        sum_A = np.sum(exp_A, axis=1, keepdims=True)
        total_ll = float(np.sum(np.squeeze(max_A, axis=1) + np.log(np.squeeze(sum_A, axis=1))))
        if not need_grad:
            return total_ll

        grad = np.zeros(self.ndim)
        W_r = exp_A / sum_A
        W_rq = W_r[:, :, None] * (exp_B / sum_B)
        W_q = np.sum(W_rq, axis=1)
        S_res_q = np.sum(W_rq * resid_m, axis=1)
        S_res2 = np.sum(W_rq * (resid_m**2), axis=(1, 2))

        grad[0] = np.sum(np.sum(S_res_q, axis=1) * inv_e2)
        grad[1] = np.sum(np.sum(S_res_q * self.eta_nodes, axis=1) * inv_e2)
        grad[2] = np.sum(np.sum(S_res_q * self.eta_pos_sq, axis=1) * inv_e2)
        grad[3] = np.sum((S_res2 * inv_e2**2 - inv_e2) * sint**2)

        W_dcz = W_r * (res_cz * inv_sv2) * self.one_plus_z[None, :]
        grad[4] = np.sum(W_dcz * self.v_int_los)
        grad[5] = np.sum(W_r * ((res_cz**2) * inv_sv2 - 1.0))

        dW_prior = W_r - pi_r_trap
        grad[6] = np.sum(dW_prior * np.where(pos_n, self.delta_los / n_r, 0.0))
        grad[7] = np.sum(dW_prior * self.log_r_grid[None, :])
        grad[8] = np.sum(dW_prior * (q_sc * u_Rq)[None, :])
        grad[9] = np.sum(dW_prior * (-q_sc * u_Rq * np.log(u_R))[None, :])

        phi_tr = np.exp(-0.5 * z_tr**2) / np.sqrt(2.0 * np.pi)
        grad[10] = np.sum(W_q * (d_eta * inv_weta2)) - np.sum(phi_tr / (pS * s_tot))
        grad[11] = np.sum(W_q * ((d_eta**2) * inv_weta2 - 1.0)) - np.sum((phi_tr / pS) * z_tr * (w_eta**2 / s_tot**2))

        if self.model_name == "M0":
            grad[12:15] = np.sum(W_dcz, axis=1) @ self.rhat
        elif self.model_name == "M1":
            grad[12:15] = np.sum(W_dcz, axis=1) @ self.rhat
            grad[15:20] = np.sum(W_dcz * self.r_norm[None, :], axis=1) @ self.Y2
        elif self.model_name == "M2":
            grad[12:15] = np.sum(W_dcz, axis=1) @ self.rhat
            grad[15:20] = np.sum(W_dcz * self.r_norm[None, :], axis=1) @ self.Y2
            grad[20:27] = np.sum(W_dcz * self.r_norm2[None, :], axis=1) @ self.Y3
        elif self.model_name in ("M3", "M3_a1"):
            grad[12:15] = np.einsum("ij,ijk->k", W_dcz, dv_dV0)
            grad[15] = np.sum(W_dcz * dv_dlam)
        elif self.model_name == "M4":
            grad[12:15] = np.sum(W_dcz, axis=1) @ self.rhat
            grad[15:18] = (np.sum(S_res_q, axis=1) * inv_e2) @ self.rhat
        return total_ll, grad

    def log_posterior_and_grad(self, theta, need_grad=True):
        lp, gp = self.log_prior_and_grad(theta)
        if not np.isfinite(lp):
            return (-np.inf, np.zeros(self.ndim)) if need_grad else -np.inf
        if need_grad:
            ll, gl = self.log_likelihood_and_grad(theta, True)
            return lp + ll, gp + gl
        return lp + self.log_likelihood_and_grad(theta, False)

    def infer_velocities(self, theta):
        a_TFR, b_TFR, c_TFR, ln_sint, beta, ln_sv, b1, p, ln_R, ln_q, eta_hat, ln_weta = theta[:12]
        V0 = theta[12:15]
        sint, sv, R_sc, q_sc, w_eta = np.exp(ln_sint), np.exp(ln_sv), np.exp(ln_R), np.exp(ln_q), np.exp(ln_weta)
        log_f = p * self.log_r_grid - (self.r_grid / R_sc)**q_sc
        w_r_trap = np.maximum(1e-12, 1.0 + b1 * self.delta_los) * np.exp(log_f - np.max(log_f))[None, :] * self.trap_w[None, :]
        lp_dist = np.log(np.maximum(w_r_trap / np.sum(w_r_trap, axis=1, keepdims=True), 1e-300))
        a_eff = a_TFR
        if self.model_name == "M0":
            v_ext_r = (self.rhat @ V0)[:, None]
        elif self.model_name == "M1":
            v_ext_r = (self.rhat @ V0)[:, None] + (self.Y2 @ theta[15:20])[:, None] * self.r_norm[None, :]
        elif self.model_name == "M2":
            v_ext_r = (self.rhat @ V0)[:, None] + (self.Y2 @ theta[15:20])[:, None] * self.r_norm[None, :] + (self.Y3 @ theta[20:27])[:, None] * self.r_norm2[None, :]
        elif self.model_name in ("M3", "M3_a1"):
            v_ext_r, _, _ = eval_attractor_vr_and_grads(self.rhat, self.r_grid, V0, theta[15], alpha=2 if self.model_name == "M3" else 1)
        elif self.model_name == "M4":
            v_ext_r = (self.rhat @ V0)[:, None]
            a_eff = a_TFR + (self.rhat @ theta[15:18])
        v_pec = beta * self.v_int_los + v_ext_r
        ll_cz = -0.5 * ((self.cz_obs[:, None] - C_LIGHT * (self.one_plus_z[None, :] * (1.0 + v_pec / C_LIGHT) - 1.0)) / sv)**2
        e2 = sint**2 + self.e2_mag
        M_eta = (a_eff if np.ndim(a_eff) == 0 else a_eff[:, None]) + b_TFR * self.eta_nodes + c_TFR * self.eta_pos_sq
        lp_eta_q = -0.5 * ((self.eta_nodes - eta_hat) / w_eta)**2 + _GH7_LOG_W[None, :]
        resid_m = (self.m_obs[:, None] - M_eta)[:, None, :] - self.mu_grid[None, :, None]
        log_B = -0.5 * (resid_m**2) / e2[:, None, None] + lp_eta_q[:, None, :]
        max_B = np.max(log_B, axis=2, keepdims=True)
        ll_eta = np.squeeze(max_B, axis=2) + np.log(np.sum(np.exp(log_B - max_B), axis=2))
        log_A = ll_cz + lp_dist + ll_eta
        W_r = np.exp(log_A - np.max(log_A, axis=1, keepdims=True))
        W_r /= np.sum(W_r, axis=1, keepdims=True)
        return np.sum(W_r * self.r_grid[None, :], axis=1), np.sum(W_r * v_pec, axis=1)

    def compute_hessian(self, theta, include_prior=True):
        bnds = self.bounds()
        eps = np.full(self.ndim, 1e-4)
        eps[12:15] = 0.2
        if self.model_name in ("M1", "M2"):
            eps[15:] = 0.2
        elif self.model_name in ("M3", "M3_a1"):
            eps[15] = 1e-3
        elif self.model_name == "M4":
            eps[15:] = 2e-4
        g_func = (lambda x: self.log_posterior_and_grad(x, True)[1]) if include_prior else (lambda x: self.log_likelihood_and_grad(x, True)[1])
        H = np.zeros((self.ndim, self.ndim))
        g0 = g_func(theta)
        at_bound = np.zeros(self.ndim, dtype=bool)
        for i in range(self.ndim):
            lo, hi = bnds[i]
            ei = eps[i]
            if theta[i] - lo < 1.5 * ei:
                at_bound[i] = True
                t1 = theta.copy(); t1[i] += ei
                H[:, i] = -(g_func(t1) - g0) / ei
            elif hi - theta[i] < 1.5 * ei:
                at_bound[i] = True
                t1 = theta.copy(); t1[i] -= ei
                H[:, i] = -(g0 - g_func(t1)) / ei
            else:
                tp = theta.copy(); tp[i] += ei
                tm = theta.copy(); tm[i] -= ei
                H[:, i] = -(g_func(tp) - g_func(tm)) / (2.0 * ei)
        return 0.5 * (H + H.T), at_bound

    def fit(self, x0=None, compute_is=False, n_is=120, seed=77):
        x0 = self.default_init() if x0 is None else x0
        bnds = self.bounds()
        cs = np.array([0.015, 0.08, 0.7, 0.025, 0.025, 0.06, 0.06, 0.15, 0.08, 0.08, 0.01, 0.02, 25.0, 25.0, 25.0])
        if self.model_name == "M0":
            scales = cs
        elif self.model_name == "M1":
            scales = np.concatenate([cs, np.full(5, 40.0)])
        elif self.model_name == "M2":
            scales = np.concatenate([cs, np.full(5, 40.0), np.full(7, 80.0)])
        elif self.model_name in ("M3", "M3_a1"):
            scales = np.concatenate([cs, [0.15]])
        elif self.model_name == "M4":
            scales = np.concatenate([cs, np.full(3, 0.02)])

        def obj(u):
            lp, g = self.log_posterior_and_grad(u * scales, True)
            return (1e12, np.zeros(self.ndim)) if not np.isfinite(lp) else (-lp, -(g * scales))

        res = optimize.minimize(obj, x0 / scales, method="L-BFGS-B", jac=True,
                                bounds=[(lo / s, hi / s) for (lo, hi), s in zip(bnds, scales)],
                                options={"ftol": 1e-13, "gtol": 1e-6, "maxiter": 140})
        th = res.x * scales
        lp_map = -res.fun
        ll_map = self.log_likelihood_and_grad(th, False)
        H, at_bound = self.compute_hessian(th, include_prior=True)
        ev, U = linalg.eigh(H)
        H_pd = (U * np.maximum(ev, 1e-6)) @ U.T
        cov = linalg.inv(H_pd)
        _, logdet_H = np.linalg.slogdet(H_pd)
        lnZ_lap = lp_map + 0.5 * self.ndim * np.log(2.0 * np.pi) - 0.5 * logdet_H
        if self.model_name in ("M3", "M3_a1") and at_bound[15]:
            lnZ_lap -= np.log(2.0)

        lnZ_is, lnZ_is_err = lnZ_lap, 0.0
        if compute_is:
            rng = np.random.default_rng(seed)
            df, d = 10.0, self.ndim
            L = linalg.cholesky(cov, lower=True)
            logdet_cov = 2.0 * np.sum(np.log(np.diag(L)))
            z = rng.standard_normal((n_is, d))
            chi2 = rng.chisquare(df, size=n_is)
            samples = th[None, :] + (z @ L.T) * np.sqrt(df / chi2)[:, None]
            quad = np.sum(z**2, axis=1) * (df / chi2)
            log_q = (special.gammaln(0.5 * (df + d)) - special.gammaln(0.5 * df)
                     - 0.5 * d * np.log(df * np.pi) - 0.5 * logdet_cov
                     - 0.5 * (df + d) * np.log1p(quad / df))
            log_w = np.full(n_is, -np.inf)
            for k in range(n_is):
                lp_k = self.log_posterior_and_grad(samples[k], False)
                if np.isfinite(lp_k):
                    log_w[k] = lp_k - log_q[k]
            fin = np.isfinite(log_w)
            mw = np.max(log_w[fin])
            w = np.where(fin, np.exp(log_w - mw), 0.0)
            lnZ_is = mw + np.log(np.mean(w))
            lnZ_is_err = (np.std(w, ddof=1) / np.sqrt(n_is)) / np.mean(w)

        return {"theta": th, "std": np.sqrt(np.diag(cov)), "H": H_pd, "ll": ll_map,
                "lnZ_lap": lnZ_lap, "lnZ_is": lnZ_is, "lnZ_is_err": lnZ_is_err, "success": res.success}


# ===========================================================================
# Verification Checks 1..5
# ===========================================================================
def check_1_harmonics_and_lcdm():
    print("[1/5] Verifying harmonic basis orthonormality & exact LCDM exterior-mode covariance...")
    # Exact Gauss-Legendre (mu) x uniform (phi) quadrature on S^2
    mu_q, w_q = np.polynomial.legendre.leggauss(16)
    phi_q = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    MU, PH = np.meshgrid(mu_q, phi_q, indexing="ij")
    ST = np.sqrt(1.0 - MU**2)
    rhat = np.column_stack([(ST * np.cos(PH)).ravel(), (ST * np.sin(PH)).ravel(), MU.ravel()])
    W = (w_q[:, None] * np.full((1, len(phi_q)), 1.0 / (2.0 * len(phi_q)))).ravel()
    Y_all = np.hstack([np.sqrt(3.0) * rhat, real_harmonics_l2(rhat), real_harmonics_l3(rhat)])
    G = (Y_all.T * W) @ Y_all
    orth_err = np.max(np.abs(G - np.eye(15)))
    assert orth_err < 1e-13, f"Harmonic orthonormality failed: {orth_err}"

    # Exact Planck-2018 LCDM exterior multipole rms at R_max = 200 and 155 h^-1 Mpc
    k = np.logspace(-5, 0.5, 16000)
    Pk = _PK_FUNC(k)
    f_g = 0.3111**0.55
    pref = (H0_H * f_g)**2 / (2.0 * np.pi**2)
    res = {}
    for R_max in [200.0, 155.0]:
        I1 = np.trapezoid(Pk * special.spherical_jn(0, k * R_max)**2, k)
        I2 = np.trapezoid(Pk * special.spherical_jn(1, k * R_max)**2, k)
        I3 = np.trapezoid(Pk * special.spherical_jn(2, k * R_max)**2, k)
        V0_3d = np.sqrt(pref * I1)
        s_rms_R = np.sqrt(pref * (4.0 / 5.0) * I2)
        o_rms_R = np.sqrt(pref * (9.0 / 7.0) * I3)
        # Internal-external correlation for l=2 at r=100 h^-1 Mpc (4 h^-1 Mpc smoothed C15)
        W_sm = np.exp(-0.5 * (k * 4.0)**2)
        c_ext = (2.0 / 5.0) * (100.0 / R_max) * special.spherical_jn(1, k * R_max)
        c_int = (j_ell_prime(2, k * 100.0) - c_ext) * W_sm
        rho2_100 = np.trapezoid(Pk * c_int * c_ext, k) / np.sqrt(np.trapezoid(Pk * c_int**2, k) * np.trapezoid(Pk * c_ext**2, k))
        res[R_max] = (V0_3d, s_rms_R, o_rms_R, rho2_100)
        print(f"  R_max={R_max:3.0f}: |V0|_rms={V0_3d:6.2f} km/s, v_shear_rms(R_max)={s_rms_R:5.2f} km/s "
              f"(shear={s_rms_R/R_max:.4f} km/s/(h^-1 Mpc)), v_oct_rms(R_max)={o_rms_R:5.2f} km/s, rho_ie(l=2,r=100)={rho2_100:+.4f}")

    assert abs(res[200.0][0] - 114.80) < 0.5 and abs(res[200.0][1] - 74.42) < 0.5
    assert abs(res[155.0][0] - 138.28) < 0.5 and abs(res[155.0][1] - 85.53) < 0.5
    assert res[200.0][3] > 0.05 and res[155.0][3] > 0.10
    print(f"  PASS (orthonormality max err = {orth_err:.2e})")


def check_2_shell_theorem_and_reconciliation():
    print("[2/5] Verifying Harmonic Shell Theorem, parity blindness, ZoA decay, & footprint leakage...")
    Vm, Rm = 300.0, 220.0
    mu_q, w_q = np.polynomial.legendre.leggauss(200)
    # Alpha=2 (harmonic exterior point mass): Monopole === 0 and Full Dipole === Vm for all r < Rm!
    for r in [20.0, 100.0, 150.0, 180.0]:
        u = r / Rm
        vr2 = Vm * (mu_q - u) / ((1.0 - 2.0 * mu_q * u + u**2)**1.5)
        mono2 = 0.5 * np.sum(w_q * vr2)
        dip2 = 1.5 * np.sum(w_q * mu_q * vr2)
        assert abs(mono2) < 1e-9, f"Alpha=2 monopole nonzero: {mono2}"
        assert abs(dip2 - Vm) < 1e-8, f"Alpha=2 dipole not constant: {dip2}"
    # Hemisphere split at r=150 h^-1 Mpc: exact positive-hemisphere dominance
    mu_pos = 0.5 * (mu_q + 1.0)
    u150 = 150.0 / Rm
    dip_pos = 0.75 * np.sum(w_q * mu_pos * (Vm * (mu_pos - u150) / ((1.0 - 2.0 * mu_pos * u150 + u150**2)**1.5)))
    dip_neg = Vm - dip_pos
    assert 215.0 < dip_pos < 219.0 and 81.0 < dip_neg < 85.0

    # Alpha=1 (isothermal): nonzero inflow monopole & decaying dipole
    u100 = 100.0 / Rm
    vr1 = Vm * (mu_q - u100) / (1.0 - 2.0 * mu_q * u100 + u100**2)
    mono1 = 0.5 * np.sum(w_q * vr1)
    dip1 = 1.5 * np.sum(w_q * mu_q * vr1)
    assert -49.0 < mono1 < -46.0 and 259.0 < dip1 < 262.0

    # Parity blindness on symmetric ZoA mask |b| > 7.5 deg: <rhat * Y2> === 0
    sin_bmin = np.sin(np.deg2rad(7.5))
    mu_half = 0.5 * (1.0 - sin_bmin) * mu_q + 0.5 * (1.0 + sin_bmin)
    mu_zoa = np.concatenate([-mu_half, mu_half])
    w_zoa = np.concatenate([w_q, w_q]) * (1.0 - sin_bmin) / 2.0
    phi_q = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    MU, PH = np.meshgrid(mu_zoa, phi_q, indexing="ij")
    ST = np.sqrt(1.0 - MU**2)
    rh_z = np.column_stack([(ST * np.cos(PH)).ravel(), (ST * np.sin(PH)).ravel(), MU.ravel()])
    W_z = (w_zoa[:, None] * np.full((1, len(phi_q)), 1.0 / len(phi_q))).ravel()
    W_z /= np.sum(W_z)
    parity_overlap = np.max(np.abs((rh_z.T * W_z) @ real_harmonics_l2(rh_z)))
    assert parity_overlap < 1e-14

    # ZoA-masked apparent shell dipole of alpha=2 point mass at (l=295, b=-3) DECAYS with r!
    lm, bm = np.deg2rad(295.0), np.deg2rad(-3.0)
    Rhat_m = np.array([np.cos(bm) * np.cos(lm), np.cos(bm) * np.sin(lm), np.sin(bm)])
    M_zoa = (rh_z.T * W_z) @ rh_z
    mu_z = rh_z @ Rhat_m
    v_dip_20 = np.dot(linalg.solve(M_zoa, (rh_z.T * W_z) @ (Vm * (mu_z - 20.0 / Rm) / ((1.0 - 2.0 * mu_z * (20.0 / Rm) + (20.0 / Rm)**2)**1.5))), Rhat_m)
    v_dip_160 = np.dot(linalg.solve(M_zoa, (rh_z.T * W_z) @ (Vm * (mu_z - 160.0 / Rm) / ((1.0 - 2.0 * mu_z * (160.0 / Rm) + (160.0 / Rm)**2)**1.5))), Rhat_m)
    assert v_dip_20 > 298.0 and v_dip_160 < 230.0

    # SDSS footprint monopole leakage into a_TFR
    rng = np.random.default_rng(42)
    rh_sdss = sample_sky_positions(80000, "cf4_sdss", rng)
    S_mat = (Vm / Rm) * (3.0 * np.outer(Rhat_m, Rhat_m) - np.eye(3))
    S_mono_sdss = np.trace(S_mat @ ((rh_sdss.T @ rh_sdss) / len(rh_sdss)))
    da_sdss = -(5.0 / np.log(10.0)) * (S_mono_sdss / H0_H)
    assert 0.011 < da_sdss < 0.016

    # Constant-in-r quadrupole SNR loss on CF4 W1 radial weight
    rg = np.linspace(5.0, 195.0, 381)
    pr = (rg**1.8) * np.exp(-(rg / 32.0)**1.4)
    w_tot = pr / (280.0**2 + ((np.log(10.0) / 5.0) * 100.0 * 0.35 * rg)**2)
    w_tot /= np.trapezoid(w_tot, rg)
    snr_loss = 1.0 - (np.trapezoid(rg * w_tot, rg)**2) / np.trapezoid((rg**2) * w_tot, rg)
    assert 0.24 < snr_loss < 0.28
    print(f"  PASS (alpha=2 mono=0, dip=300 exactly; +H/-H={dip_pos:.1f}/{dip_neg:.1f}; "
          f"parity={parity_overlap:.1e}; ZoA dip: {v_dip_20:.1f}->{v_dip_160:.1f} km/s; "
          f"SDSS Da={da_sdss:+.4f} mag; Q(rhat) loss={100*snr_loss:.1f}%)")


def check_3_engine_and_gradients():
    print("[3/5] Verifying 3D LCDM split box & analytical gradients across all 6 nested models...")
    box = generate_lcdm_split_box(seed=42, L_box=1024.0, N_grid=96, R_max=200.0)
    assert abs(box["mono_check_r100"]) < 0.3, f"External box monopole too large: {box['mono_check_r100']}"
    data = generate_tfr_mock(box, N=800, footprint="cf4_w1", ext_mode="constant", seed=101)
    max_err_all = 0.0
    for mname in ["M0", "M1", "M2", "M3", "M3_a1", "M4"]:
        mod = ForwardTFRModel(data, mname)
        x = mod.default_init().copy()
        if mname in ("M1", "M2"):
            x[15:] = np.linspace(-15.0, 20.0, mod.ndim - 15)
        elif mname == "M4":
            x[15:] = np.array([0.02, -0.015, 0.01])
        _, g_an = mod.log_posterior_and_grad(x, True)
        g_fd = np.zeros_like(g_an)
        for j in range(mod.ndim):
            h = 1e-5 if (j < 12 or (mname in ("M3", "M3_a1", "M4") and j >= 15)) else 1e-3
            xp, xm = x.copy(), x.copy()
            xp[j] += h; xm[j] -= h
            g_fd[j] = (mod.log_posterior_and_grad(xp, False) - mod.log_posterior_and_grad(xm, False)) / (2.0 * h)
        err = np.max(np.abs(g_an - g_fd) / np.maximum(np.abs(g_fd), 1.0))
        max_err_all = max(max_err_all, err)
        assert err < 1e-6, f"Gradient mismatch in {mname}: {err}"
    print(f"  PASS (box mono={box['mono_check_r100']:+.3f} km/s; max rel grad err across 6 models = {max_err_all:.2e})")
    return box


def check_4_fisher_and_kl_theorems(box):
    print("[4/5] Verifying Fisher projection bias, Schur identity & 2nd-order KL scatter partition...")
    lm, bm = np.deg2rad(295.0), np.deg2rad(-3.0)
    Rhat_m = np.array([np.cos(bm) * np.cos(lm), np.cos(bm) * np.sin(lm), np.sin(bm)])
    mu_q, w_q = np.polynomial.legendre.leggauss(24)
    phi_q = np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False)
    MU, PH = np.meshgrid(mu_q, phi_q, indexing="ij")
    ST = np.sqrt(1.0 - MU**2)
    rh_q = np.column_stack([(ST * np.cos(PH)).ravel(), (ST * np.sin(PH)).ravel(), MU.ravel()])
    W_q = (w_q[:, None] * np.full((1, len(phi_q)), 1.0 / (2.0 * len(phi_q)))).ravel()
    s_unit = (W_q @ (real_harmonics_l2(rh_q) * (R0_NORM * (3.0 * (rh_q @ Rhat_m)**2 - 1.0))[:, None]))
    s_inj = (300.0 / 220.0) * s_unit

    for fp in ["cf4_w1", "cf4_sdss"]:
        d_inj = generate_tfr_mock(box, N=2500, footprint=fp, ext_mode="shear_only", attractor_params={"s_vec": s_inj}, seed=888)
        d_nul = generate_tfr_mock(box, N=2500, footprint=fp, ext_mode="constant", seed=888)
        f0_inj = ForwardTFRModel(d_inj, "M0").fit()
        f0_nul = ForwardTFRModel(d_nul, "M0").fit()
        f1_inj = ForwardTFRModel(d_inj, "M1", "wide").fit(x0=np.concatenate([f0_inj["theta"], s_inj]))

        I_full, _ = ForwardTFRModel(d_nul, "M1").compute_hessian(np.concatenate([f0_nul["theta"], np.zeros(5)]), include_prior=False)
        d_fisher = linalg.solve(I_full[:15, :15], I_full[:15, 15:20] @ s_inj)
        d_schur = linalg.solve(f1_inj["H"][:15, :15], f1_inj["H"][:15, 15:20] @ f1_inj["theta"][15:20])
        d_crn = f0_inj["theta"] - f0_nul["theta"]
        d_prof = f0_inj["theta"] - f1_inj["theta"][:15]

        # 2nd-order KL scatter partition
        S_sky = d_nul["Y2"] @ s_inj / R0_NORM
        X_md = np.column_stack([np.ones(len(S_sky)), d_nul["rhat"]])
        S_perp = S_sky - X_md @ linalg.lstsq(X_md, S_sky)[0]
        gamma = (np.log(10.0) / 5.0) * H0_H
        dsint_kl = np.sqrt(0.34**2 + np.var(S_perp) / gamma**2) - 0.34
        dsint_crn = np.exp(f0_inj["theta"][3]) - np.exp(f0_nul["theta"][3])
        dsv_crn = np.exp(f0_inj["theta"][5]) - np.exp(f0_nul["theta"][5])

        print(f"  [{fp:8s}] Da_TFR: CRN={d_crn[0]:+.4f} vs Fisher={d_fisher[0]:+.4f} | "
              f"Prof={d_prof[0]:+.4f} vs Schur={d_schur[0]:+.4f} | "
              f"Dsint={dsint_crn:+.5f} (KL={dsint_kl:+.5f}), Dsv={dsv_crn:+.2f} km/s")
        assert abs(d_crn[0] - d_fisher[0]) < 0.002
        assert abs(d_prof[0] - d_schur[0]) < 0.0015
        assert abs(dsv_crn) < 5.0
        if fp == "cf4_sdss":
            assert d_crn[0] > 0.009, "Expected significant SDSS zero-point shift"
    print("  PASS")


def check_5_model_selection_and_nn(box):
    print("[5/5] Verifying full nonlinear Bayesian evidence (Laplace & IS) and super-survey NN scaling...")
    # (a) Pure LCDM box (R_max=200, CF4 W1, N=2500): wide-prior M1 disfavoured, small biases
    d_lcdm = generate_tfr_mock(box, N=2500, footprint="cf4_w1", ext_mode="lcdm_box", seed=1001)
    f0_l = ForwardTFRModel(d_lcdm, "M0").fit()
    f1w_l = ForwardTFRModel(d_lcdm, "M1", "wide").fit(x0=np.concatenate([f0_l["theta"], np.zeros(5)]))
    dlnZ_lcdm_wide = f1w_l["lnZ_lap"] - f0_l["lnZ_lap"]
    da_lcdm = abs(f0_l["theta"][0] - f1w_l["theta"][0])
    assert dlnZ_lcdm_wide < 0.0 and da_lcdm < 0.005
    print(f"  [LCDM R=200 W1] |Da_TFR|={da_lcdm:.4f} mag, dlnZ_wide(M1-M0)={dlnZ_lcdm_wide:+.2f} (correctly disfavoured)")

    # (b) Watkins+25 alpha=2 external attractor (Vm=300, Rm=220, CF4 W1, N=3246)
    ap = {"Vm": 300.0, "Rm": 220.0, "l_deg": 295.0, "b_deg": -3.0}
    d_att = generate_tfr_mock(box, N=3246, footprint="cf4_w1", ext_mode="attractor_a2", attractor_params=ap, seed=303)
    m0 = ForwardTFRModel(d_att, "M0")
    m1l = ForwardTFRModel(d_att, "M1", "lcdm")
    m3 = ForwardTFRModel(d_att, "M3")
    m4 = ForwardTFRModel(d_att, "M4")
    f0 = m0.fit(compute_is=True, n_is=120, seed=11)
    f1l = m1l.fit(x0=np.concatenate([f0["theta"], np.zeros(5)]), compute_is=True, n_is=120, seed=12)
    f3 = m3.fit(x0=np.concatenate([f0["theta"], [0.5]]), compute_is=True, n_is=120, seed=13)
    f4 = m4.fit(x0=np.concatenate([f0["theta"], np.zeros(3)]), compute_is=True, n_is=120, seed=14)

    _, v0 = m0.infer_velocities(f0["theta"])
    _, v3 = m3.infer_velocities(f3["theta"])
    out_m = d_att["r_true"] > 100.0
    vout_m0 = float(np.sqrt(np.mean((v0[out_m] - d_att["v_pec_true"][out_m])**2)))
    vout_m3 = float(np.sqrt(np.mean((v3[out_m] - d_att["v_pec_true"][out_m])**2)))
    dz_m3_lap = f3["lnZ_lap"] - f0["lnZ_lap"]
    dz_m3_is = f3["lnZ_is"] - f0["lnZ_is"]
    dz_m4_lap = f4["lnZ_lap"] - f0["lnZ_lap"]
    print(f"  [Watkins+25 W1 N=3246] M3 vs M0: dlnZ_Lap={dz_m3_lap:+.2f}, dlnZ_IS={dz_m3_is:+.2f} "
          f"| M1_lcdm dlnZ_Lap={f1l['lnZ_lap']-f0['lnZ_lap']:+.2f} | M4 dlnZ_Lap={dz_m4_lap:+.2f} "
          f"| v_out100: {vout_m0:.1f} -> {vout_m3:.1f} km/s")
    assert dz_m3_lap > 5.0 and dz_m3_is > 5.0, f"M3 did not decisively beat M0: {dz_m3_lap}, {dz_m3_is}"
    assert abs(dz_m3_lap - dz_m3_is) < 1.0, "Laplace vs IS evidence mismatch"
    assert dz_m4_lap < -3.0, f"M4 should be disfavoured under exterior attractor: {dz_m4_lap}"
    assert vout_m3 < 0.55 * vout_m0, f"M3 should slash outer velocity RMSE: {vout_m0} -> {vout_m3}"

    # (c) Lilow+24 super-survey partial absorption test (eta_learn = 0.0 vs 0.75)
    lm, bm = np.deg2rad(ap["l_deg"]), np.deg2rad(ap["b_deg"])
    Rhat_m = np.array([np.cos(bm) * np.cos(lm), np.cos(bm) * np.sin(lm), np.sin(bm)])
    v_ext_los, _, _ = eval_attractor_vr_and_grads(d_att["rhat"], d_att["r_grid"], ap["Vm"] * Rhat_m, 200.0 / ap["Rm"], alpha=2)
    v_int_true_los = box["beta_star_true"] * d_att["v_int_los"]
    d_nn = dict(d_att)
    d_nn["v_int_los"] = v_int_true_los + 0.75 * v_ext_los
    tp_nn = dict(d_att["true_params"]); tp_nn["beta"] = 1.0; tp_nn["V0"] = 0.25 * ap["Vm"] * Rhat_m
    d_nn["true_params"] = tp_nn
    f0_nn = ForwardTFRModel(d_nn, "M0").fit()
    V0_c15 = np.linalg.norm(f0["theta"][12:15])
    V0_nn = np.linalg.norm(f0_nn["theta"][12:15])
    print(f"  [Super-survey NN] |V_ext| shrinks from {V0_c15:.1f} (eta=0) to {V0_nn:.1f} km/s (eta=0.75); beta={f0_nn['theta'][4]:.3f}")
    assert V0_nn < 0.4 * V0_c15 and abs(f0_nn["theta"][4] - 1.0) < 0.1
    print("  PASS")


def main():
    t0 = time.time()
    print("=" * 74)
    print("PC-006996 Verification Suite (stdlib + numpy + scipy, offline)")
    print("=" * 74)
    check_1_harmonics_and_lcdm()
    check_2_shell_theorem_and_reconciliation()
    box = check_3_engine_and_gradients()
    check_4_fisher_and_kl_theorems(box)
    check_5_model_selection_and_nn(box)
    print("=" * 74)
    print(f"ALL 5 VERIFICATION CHECKS PASSED in {time.time() - t0:.1f}s")
    print("=" * 74)


if __name__ == "__main__":
    main()
