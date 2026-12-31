#!/usr/bin/env python3
"""
tfr_core.py — Shared core library for PC-006996:
"Effect of spatially varying external flows on Tully-Fisher velocity inference"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network access).

Provides:
  - Planck-2018 flat-LCDM distance-redshift tables and Eisenstein-Hu linear P(k)
  - Real orthonormal spherical harmonics Y_{l,a}(rhat) for l = 1, 2, 3
  - 3D correlated LCDM velocity-box generator with real-space Poisson split at R_max
  - CF4-calibrated forward Tully-Fisher mock generator (with optional flux limit)
  - Marginalised forward-TFR likelihood & analytical Fisher-identity gradients
    (with exact TFR/distance-prior block caching for fast Hessian & MAP fits)
    across nested external-flow models:
      M0    : constant 3D vector V_0 . rhat                          (15 params)
      M1    : V_0 . rhat + (r/R0) sum_{a=1}^5 s_a Y_{2,a}(rhat)      (20 params)
      M2    : M1 + (r/R0)^2 sum_{b=1}^7 o_b Y_{3,b}(rhat)            (27 params)
      M3    : harmonic alpha=2 external mass concentration (V_0, lam)(16 params)
      M3_a1 : isothermal alpha=1 external halo (V_0, lam)            (16 params)
      M4    : Stiskalek+25 constant V_0 + zero-point dipole Delta_ZP (18 params)
"""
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


def vec_to_lb(v):
    norm = float(np.linalg.norm(v))
    if norm < 1e-12:
        return 0.0, 0.0, 0.0
    b = float(np.rad2deg(np.arcsin(np.clip(v[2] / norm, -1.0, 1.0))))
    l = float(np.rad2deg(np.arctan2(v[1], v[0])) % 360.0)
    return norm, l, b


def lb_to_rhat(l_deg, b_deg):
    lm, bm = np.deg2rad(l_deg), np.deg2rad(b_deg)
    return np.array([np.cos(bm) * np.cos(lm), np.cos(bm) * np.sin(lm), np.sin(bm)], dtype=float)


def s_vec_to_tensor(s_vec, R_norm=R0_NORM):
    """Convert 5 orthonormal real-harmonic shear coefficients s_a [km/s at R_norm]
    into symmetric traceless 3x3 shear matrix S [km/s / (h^-1 Mpc)] such that
    rhat^T S rhat = (1/R_norm) sum_a s_a Y_{2,a}(rhat)."""
    s = np.asarray(s_vec, dtype=float) / R_norm
    c0 = 0.5 * np.sqrt(5.0) * s[0]
    c3 = 0.5 * np.sqrt(15.0) * s[3]
    S = np.array([
        [-c0 + c3,               0.5 * np.sqrt(15.0) * s[4], 0.5 * np.sqrt(15.0) * s[1]],
        [0.5 * np.sqrt(15.0) * s[4], -c0 - c3,               0.5 * np.sqrt(15.0) * s[2]],
        [0.5 * np.sqrt(15.0) * s[1], 0.5 * np.sqrt(15.0) * s[2], 2.0 * c0],
    ], dtype=float)
    return S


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
                      attractor_params=None, seed=101, cz_max=18500.0, m_lim=None):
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
    oversamp = 3.5 if m_lim is not None else 1.35
    N_draw = int(N * oversamp)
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
        Rhat_m = lb_to_rhat(ap["l_deg"], ap["b_deg"])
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

    mask = (eta_obs > tp["eta_min"]) & (cz_obs > 300.0) & (cz_obs < cz_max)
    if m_lim is not None:
        mask &= (m_obs < m_lim)
    sel = np.flatnonzero(mask)[:N]
    if len(sel) < N:
        raise RuntimeError(f"Only drew {len(sel)} < {N} galaxies (try larger oversamp)")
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
# 3. Marginalised Forward-TFR Model with Fast Cached Analytical Gradients
# ===========================================================================
_GH7_X, _GH7_W = np.polynomial.hermite.hermgauss(7)
_GH7_LOG_W = np.log(_GH7_W / np.sqrt(np.pi))
_LOG_2PI = np.log(2.0 * np.pi)


class ForwardTFRModel:
    CORE_NAMES = [
        "a_TFR", "b_TFR", "c_TFR", "ln_sigma_int", "beta", "ln_sigma_v",
        "b1", "p", "ln_R", "ln_q", "eta_hat", "ln_w_eta", "Vx", "Vy", "Vz"
    ]

    def __init__(self, data, model_name="M0", ext_prior="wide", lcdm_s_sigma=33.28,
                 lcdm_o_sigma=27.95, bias_mode="linear"):
        self.data, self.model_name, self.ext_prior = data, model_name, ext_prior
        self.lcdm_s_sigma, self.lcdm_o_sigma = lcdm_s_sigma, lcdm_o_sigma
        self.bias_mode = bias_mode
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
        if bias_mode == "powerlaw":
            self.log_rho_los = np.log(np.maximum(1.0 + self.delta_los, 1e-4))
        extra_map = {"M0": 0, "M1": 5, "M2": 12, "M3": 1, "M3_a1": 1, "M4": 3}
        self.ndim = 15 + extra_map[model_name]
        # Exact block caches (zero numerical approximation)
        self._tfr_cache_key = None
        self._tfr_cache_val = None
        self._dist_cache_key = None
        self._dist_cache_val = None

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

    def _eval_dist_block(self, b1, p, ln_R, ln_q):
        key = (float(b1), float(p), float(ln_R), float(ln_q))
        if self._dist_cache_key == key:
            return self._dist_cache_val
        R_sc, q_sc = np.exp(ln_R), np.exp(ln_q)
        u_R = self.r_grid / R_sc
        u_Rq = u_R**q_sc
        log_f = p * self.log_r_grid - u_Rq
        f_r = np.exp(log_f - np.max(log_f))
        if self.bias_mode == "powerlaw":
            n_r = np.exp(b1 * self.log_rho_los)
            dlogn_db1 = self.log_rho_los
        else:
            raw_n = 1.0 + b1 * self.delta_los
            pos_n = raw_n > 1e-12
            n_r = np.where(pos_n, raw_n, 1e-12)
            dlogn_db1 = np.where(pos_n, self.delta_los / n_r, 0.0)
        w_r_trap = n_r * (f_r * self.trap_w)[None, :]
        pi_r_trap = w_r_trap / np.sum(w_r_trap, axis=1, keepdims=True)
        lp_dist_plus_trap = np.log(np.maximum(pi_r_trap, 1e-300))
        val = (lp_dist_plus_trap, pi_r_trap, dlogn_db1, q_sc * u_Rq, -q_sc * u_Rq * np.log(u_R))
        self._dist_cache_key = key
        self._dist_cache_val = val
        return val

    def _eval_tfr_block(self, a_TFR, b_TFR, c_TFR, ln_sint, eta_hat, ln_weta, dzp_tuple, need_grad):
        key = (float(a_TFR), float(b_TFR), float(c_TFR), float(ln_sint),
               float(eta_hat), float(ln_weta), dzp_tuple, bool(need_grad))
        if self._tfr_cache_key == key:
            return self._tfr_cache_val
        # If cached WITH grad and now need_grad=False, reuse directly!
        if not need_grad and self._tfr_cache_key is not None and self._tfr_cache_key[:7] == key[:7]:
            return self._tfr_cache_val

        sint, w_eta = np.exp(ln_sint), np.exp(ln_weta)
        e2 = sint**2 + self.e2_mag
        inv_e2 = 1.0 / e2
        half_log_2pi_e2 = 0.5 * (np.log(e2) + _LOG_2PI)

        if dzp_tuple is None:
            a_eff = a_TFR
        else:
            a_eff = (a_TFR + (self.rhat @ np.array(dzp_tuple)))[:, None]

        M_eta = a_eff + b_TFR * self.eta_nodes + c_TFR * self.eta_pos_sq
        inv_weta2 = 1.0 / (w_eta**2)
        d_eta = self.eta_nodes - eta_hat
        lp_eta_q = -0.5 * (d_eta**2) * inv_weta2 - ln_weta - 0.5 * _LOG_2PI + _GH7_LOG_W[None, :]
        s_tot = np.sqrt(w_eta**2 + self.var_eta)
        z_tr = (self.eta_min - eta_hat) / s_tot
        pS = np.maximum(special.ndtr(-z_tr), 1e-300)
        log_pS = np.log(pS)

        # Memory-friendly loop over the 7 GH quadrature nodes (avoids large 3D temporaries)
        m_minus_M = self.m_obs[:, None] - M_eta  # (N, 7)
        half_inv_e2 = 0.5 * inv_e2[:, None]
        max_B = np.full((self.N, self.Nr), -np.inf, dtype=float)
        # First pass: compute max_B over q=0..6
        for q in range(7):
            rq = m_minus_M[:, q:q+1] - self.mu_grid[None, :]
            lb = -half_inv_e2 * (rq * rq) + (lp_eta_q[:, q] - half_log_2pi_e2)[:, None]
            np.maximum(max_B, lb, out=max_B)

        sum_B = np.zeros((self.N, self.Nr), dtype=float)
        if not need_grad:
            for q in range(7):
                rq = m_minus_M[:, q:q+1] - self.mu_grid[None, :]
                lb = -half_inv_e2 * (rq * rq) + (lp_eta_q[:, q] - half_log_2pi_e2)[:, None]
                sum_B += np.exp(lb - max_B)
            ll_eta = max_B + np.log(sum_B) - log_pS[:, None]
            val = (ll_eta, None)
        else:
            E_res1 = np.zeros((self.N, self.Nr), dtype=float)
            E_res2 = np.zeros((self.N, self.Nr), dtype=float)
            E_res_eta = np.zeros((self.N, self.Nr), dtype=float)
            E_res_eta2 = np.zeros((self.N, self.Nr), dtype=float)
            E_deta = np.zeros((self.N, self.Nr), dtype=float)
            E_deta2 = np.zeros((self.N, self.Nr), dtype=float)
            for q in range(7):
                rq = m_minus_M[:, q:q+1] - self.mu_grid[None, :]
                rq2 = rq * rq
                lb = -half_inv_e2 * rq2 + (lp_eta_q[:, q] - half_log_2pi_e2)[:, None]
                eb = np.exp(lb - max_B)
                sum_B += eb
                eb_rq = eb * rq
                E_res1 += eb_rq
                E_res2 += eb * rq2
                E_res_eta += eb_rq * self.eta_nodes[:, q:q+1]
                E_res_eta2 += eb_rq * self.eta_pos_sq[:, q:q+1]
                E_deta += eb * d_eta[:, q:q+1]
                E_deta2 += eb * (d_eta[:, q:q+1]**2)
            inv_sum_B = 1.0 / sum_B
            E_res1 *= inv_sum_B
            E_res2 *= inv_sum_B
            E_res_eta *= inv_sum_B
            E_res_eta2 *= inv_sum_B
            E_deta *= inv_sum_B
            E_deta2 *= inv_sum_B
            ll_eta = max_B + np.log(sum_B) - log_pS[:, None]
            phi_tr = np.exp(-0.5 * z_tr**2) / np.sqrt(2.0 * np.pi)
            tr_g10 = float(np.sum(phi_tr / (pS * s_tot)))
            tr_g11 = float(np.sum((phi_tr / pS) * z_tr * (w_eta**2 / s_tot**2)))
            val = (ll_eta, (E_res1, E_res2, E_res_eta, E_res_eta2, E_deta, E_deta2,
                            inv_e2, sint**2, inv_weta2, tr_g10, tr_g11))
        self._tfr_cache_key = key
        self._tfr_cache_val = val
        return val

    def log_likelihood_and_grad(self, theta, need_grad=True):
        a_TFR, b_TFR, c_TFR, ln_sint, beta, ln_sv, b1, p, ln_R, ln_q, eta_hat, ln_weta = theta[:12]
        V0 = theta[12:15]
        sv = np.exp(ln_sv)

        lp_dist_plus_trap, pi_r_trap, dlogn_db1, dlogf_dlnR, dlogf_dlnq = self._eval_dist_block(b1, p, ln_R, ln_q)
        dzp_tuple = tuple(float(x) for x in theta[15:18]) if self.model_name == "M4" else None
        ll_eta, tfr_moments = self._eval_tfr_block(a_TFR, b_TFR, c_TFR, ln_sint, eta_hat, ln_weta, dzp_tuple, need_grad)

        dv_dV0, dv_dlam = None, None
        if self.model_name in ("M0", "M4"):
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

        v_pec = beta * self.v_int_los + v_ext_r
        res_cz = self.cz_obs[:, None] - C_LIGHT * (self.one_plus_z[None, :] * (1.0 + v_pec / C_LIGHT) - 1.0)
        inv_sv2 = 1.0 / (sv**2)
        ll_cz = -0.5 * (res_cz * res_cz) * inv_sv2 - ln_sv - 0.5 * _LOG_2PI

        log_A = ll_cz + lp_dist_plus_trap + ll_eta
        max_A = np.max(log_A, axis=1, keepdims=True)
        exp_A = np.exp(log_A - max_A)
        sum_A = np.sum(exp_A, axis=1, keepdims=True)
        total_ll = float(np.sum(np.squeeze(max_A, axis=1) + np.log(np.squeeze(sum_A, axis=1))))
        if not need_grad:
            return total_ll

        grad = np.zeros(self.ndim)
        W_r = exp_A / sum_A
        (E_res1, E_res2, E_res_eta, E_res_eta2, E_deta, E_deta2,
         inv_e2, sint2, inv_weta2, tr_g10, tr_g11) = tfr_moments

        w_res1_i = np.sum(W_r * E_res1, axis=1)
        grad[0] = float(np.sum(w_res1_i * inv_e2))
        grad[1] = float(np.sum(np.sum(W_r * E_res_eta, axis=1) * inv_e2))
        grad[2] = float(np.sum(np.sum(W_r * E_res_eta2, axis=1) * inv_e2))
        grad[3] = float(np.sum((np.sum(W_r * E_res2, axis=1) * (inv_e2**2) - inv_e2) * sint2))

        W_dcz = W_r * (res_cz * inv_sv2) * self.one_plus_z[None, :]
        grad[4] = float(np.sum(W_dcz * self.v_int_los))
        grad[5] = float(np.sum(W_r * ((res_cz * res_cz) * inv_sv2 - 1.0)))

        dW_prior = W_r - pi_r_trap
        grad[6] = float(np.sum(dW_prior * dlogn_db1))
        dW_sum_i = np.sum(dW_prior, axis=0)
        grad[7] = float(np.dot(dW_sum_i, self.log_r_grid))
        grad[8] = float(np.dot(dW_sum_i, dlogf_dlnR))
        grad[9] = float(np.dot(dW_sum_i, dlogf_dlnq))

        grad[10] = float(np.sum(W_r * E_deta) * inv_weta2) - tr_g10
        grad[11] = float(np.sum(W_r * (E_deta2 * inv_weta2 - 1.0))) - tr_g11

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
            grad[15] = float(np.sum(W_dcz * dv_dlam))
        elif self.model_name == "M4":
            grad[12:15] = np.sum(W_dcz, axis=1) @ self.rhat
            grad[15:18] = (w_res1_i * inv_e2) @ self.rhat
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
        sv = np.exp(ln_sv)
        lp_dist, _, _, _, _ = self._eval_dist_block(b1, p, ln_R, ln_q)
        dzp_tuple = tuple(float(x) for x in theta[15:18]) if self.model_name == "M4" else None
        ll_eta, _ = self._eval_tfr_block(a_TFR, b_TFR, c_TFR, ln_sint, eta_hat, ln_weta, dzp_tuple, False)

        if self.model_name in ("M0", "M4"):
            v_ext_r = (self.rhat @ V0)[:, None]
        elif self.model_name == "M1":
            v_ext_r = (self.rhat @ V0)[:, None] + (self.Y2 @ theta[15:20])[:, None] * self.r_norm[None, :]
        elif self.model_name == "M2":
            v_ext_r = ((self.rhat @ V0)[:, None]
                       + (self.Y2 @ theta[15:20])[:, None] * self.r_norm[None, :]
                       + (self.Y3 @ theta[20:27])[:, None] * self.r_norm2[None, :])
        elif self.model_name in ("M3", "M3_a1"):
            v_ext_r, _, _ = eval_attractor_vr_and_grads(
                self.rhat, self.r_grid, V0, theta[15], alpha=2 if self.model_name == "M3" else 1)

        v_pec = beta * self.v_int_los + v_ext_r
        ll_cz = -0.5 * ((self.cz_obs[:, None] - C_LIGHT * (self.one_plus_z[None, :] * (1.0 + v_pec / C_LIGHT) - 1.0)) / sv)**2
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
        # Order perturbations so all non-TFR indices run consecutively while TFR cache stays hot!
        tfr_idx = [0, 1, 2, 3, 10, 11] + ([15, 16, 17] if self.model_name == "M4" else [])
        other_idx = [i for i in range(self.ndim) if i not in tfr_idx]
        for i in other_idx + tfr_idx:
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

    def fit(self, x0=None, compute_is=False, n_is=120, seed=77, maxiter=140):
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
                                options={"ftol": 1e-13, "gtol": 1e-6, "maxiter": maxiter})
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
            # Regularize proposal covariance by prior widths so flat/boundary axes
            # never explode the Student-t proposal outside parameter bounds.
            widths = np.array([hi - lo for (lo, hi) in bnds], dtype=float)
            H_prop = H_pd + np.diag(1.0 / (0.25 * widths)**2)
            cov_prop = linalg.inv(H_prop)
            std_prop = np.sqrt(np.diag(cov_prop))
            # Nudge proposal center slightly inside any active boundary for high acceptance
            mu_prop = th.copy()
            for j, (lo, hi) in enumerate(bnds):
                if at_bound[j]:
                    margin = min(0.25 * std_prop[j], 0.15 * widths[j])
                    mu_prop[j] = np.clip(mu_prop[j], lo + margin, hi - margin)
            L = linalg.cholesky(cov_prop, lower=True)
            logdet_cov = 2.0 * np.sum(np.log(np.diag(L)))
            z = rng.standard_normal((n_is, d))
            chi2 = rng.chisquare(df, size=n_is)
            samples = mu_prop[None, :] + (z @ L.T) * np.sqrt(df / chi2)[:, None]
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
            if np.any(fin):
                mw = np.max(log_w[fin])
                w = np.where(fin, np.exp(log_w - mw), 0.0)
                mean_w = float(np.mean(w))
                lnZ_is = float(mw + np.log(mean_w))
                lnZ_is_err = float((np.std(w, ddof=1) / np.sqrt(n_is)) / mean_w) if mean_w > 0 else float("nan")
            else:
                lnZ_is = float("nan")
                lnZ_is_err = float("nan")

        return {"theta": th, "std": np.sqrt(np.diag(cov)), "H": H_pd, "ll": ll_map, "lp": lp_map,
                "lnZ_lap": float(lnZ_lap), "lnZ_is": float(lnZ_is), "lnZ_is_err": float(lnZ_is_err),
                "at_bound": at_bound, "success": bool(res.success)}


def m3_profile_quadrature_lnZ(data, f0, model_name="M3", bias_mode="linear", n_lam=11):
    """Exact 1D Laplace-profile quadrature of ln Z for bounded lambda in [0, 0.95]:
    Z_M3 = (1/0.95) * integral_0^{0.95} Z_15(lambda) d(lambda).
    Eliminates boundary-Hessian artifacts when lambda hits 0 or 0.95 or V0 is small."""
    mod = ForwardTFRModel(data, model_name, bias_mode=bias_mode)
    bnds15 = mod.bounds()[:15]
    scales15 = np.array([0.015, 0.08, 0.7, 0.025, 0.025, 0.06, 0.06, 0.15,
                         0.08, 0.08, 0.01, 0.02, 25.0, 25.0, 25.0])
    lam_grid = np.linspace(0.0, 0.95, n_lam)
    lnZ15 = np.zeros(n_lam)
    ll15 = np.zeros(n_lam)
    th_prev = f0["theta"][:15].copy()
    for k, lam in enumerate(lam_grid):
        if k == 0:
            # At lambda = 0, M3/M3_a1 reduces identically to M0!
            lnZ15[0] = f0["lnZ_lap"]
            ll15[0] = f0["ll"]
            continue
        def obj15(u):
            th = np.concatenate([u * scales15, [lam]])
            lp, g = mod.log_posterior_and_grad(th, True)
            if not np.isfinite(lp):
                return 1e12, np.zeros(15)
            # Remove the -log(0.95) prior on lambda so we get Z_15(lam)
            return -(lp + np.log(0.95)), -(g[:15] * scales15)
        res = optimize.minimize(obj15, th_prev / scales15, method="L-BFGS-B", jac=True,
                                bounds=[(lo / s, hi / s) for (lo, hi), s in zip(bnds15, scales15)],
                                options={"ftol": 1e-12, "gtol": 1e-5, "maxiter": 80})
        th15 = res.x * scales15
        th_prev = th15
        th16 = np.concatenate([th15, [lam]])
        lp15 = -res.fun
        ll15[k] = mod.log_likelihood_and_grad(th16, False)
        H16, _ = mod.compute_hessian(th16, include_prior=True)
        H15 = H16[:15, :15]
        ev, U = linalg.eigh(H15)
        H15_pd = (U * np.maximum(ev, 1e-6)) @ U.T
        _, logdet15 = np.linalg.slogdet(H15_pd)
        lnZ15[k] = lp15 + 0.5 * 15 * np.log(2.0 * np.pi) - 0.5 * logdet15
    # Trapezoidal integration in log-space over uniform prior [0, 0.95]
    m_max = float(np.max(lnZ15))
    dl = lam_grid[1] - lam_grid[0]
    w = np.full(n_lam, dl); w[0] *= 0.5; w[-1] *= 0.5
    lnZ_quad = m_max + float(np.log(np.sum(w * np.exp(lnZ15 - m_max)) / 0.95))
    return lnZ_quad, lam_grid.tolist(), lnZ15.tolist(), ll15.tolist()


def fit_best_m3(data, f0, model_name="M3", lam_starts=(0.05, 0.30, 0.60, 0.85),
                compute_is=False, n_is=120, seed=77, bias_mode="linear"):
    """Multi-start MAP fit for M3 / M3_a1 to avoid local optima in lambda."""
    mod = ForwardTFRModel(data, model_name, bias_mode=bias_mode)
    best = None
    for lam0 in lam_starts:
        x0 = np.concatenate([f0["theta"], [lam0]])
        res = mod.fit(x0=x0, compute_is=False)
        if best is None or res["lp"] > best["lp"]:
            best = res
    if compute_is:
        best = mod.fit(x0=best["theta"], compute_is=True, n_is=n_is, seed=seed)
    return best
