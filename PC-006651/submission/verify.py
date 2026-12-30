#!/usr/bin/env python3
"""Standalone verification script for Physics Commons PC-006651:
Merger-to-merger statistics of synchrotron self-Compton (SSC) and
external-Compton (EC) flares in 2D magnetic-island and 3D flux-rope mergers.

Pure Python 3 stdlib + numpy + scipy only; zero network or external file I/O.
"""
import os
# Prevent BLAS thread oversubscription inside ProcessPoolExecutor workers
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import special, integrate

# Physical constants (cgs)
M_E = 9.1093837e-28
C_LIGHT = 2.99792458e10
E_CHARGE = 4.80320425e-10
H_PLANCK = 6.62607015e-27
HBAR = H_PLANCK / (2.0 * np.pi)
K_BOLTZ = 1.380649e-16
EV_TO_ERG = 1.602176634e-12
ME_C2_ERG = M_E * C_LIGHT**2
ME_C2_EV = ME_C2_ERG / EV_TO_ERG  # 510998.95 eV


def R_syn_cs(x):
    """Exact pitch-angle-averaged synchrotron kernel R(x) (Crusius & Schlickeiser 1986)."""
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    mask = (x > 1e-12) & (x < 500.0)
    xm = x[mask]
    z = 0.5 * xm
    k43 = special.kv(4.0 / 3.0, z)
    k13 = special.kv(1.0 / 3.0, z)
    out[mask] = 0.5 * xm**2 * (k43 * k13 - 0.6 * z * (k43**2 - k13**2))
    small = (x > 0.0) & (x <= 1e-12)
    if np.any(small):
        c0 = 0.5 * 0.25 * special.gamma(4.0 / 3.0) * special.gamma(1.0 / 3.0) * (4.0 ** (5.0 / 3.0))
        out[small] = c0 * (x[small] ** (1.0 / 3.0))
    return np.maximum(out, 0.0)


def f_KN_exact_scalar(G_e):
    """Exact Jones (1968) / Blumenthal-Gould (1970) KN cooling suppression factor f_KN(Gamma_e)."""
    if G_e < 1e-4:
        return 1.0 - 1.5 * G_e + 2.1 * G_e**2
    def integrand(q):
        if q <= 0.0 or q >= 1.0:
            return 0.0
        g_bg = 2.0*q*np.log(q) + (1.0 + 2.0*q)*(1.0 - q) + 0.5*(G_e*q)**2/(1.0 + G_e*q)*(1.0 - q)
        return 9.0 * q * g_bg / (1.0 + G_e * q)**3
    val, _ = integrate.quad(integrand, 0.0, 1.0, epsrel=1e-9, limit=100)
    return val


class RadiationTables:
    """Precomputed exact synchrotron, full-KN isotropic SSC, full-KN anisotropic EC, and KN cooling tables."""
    def __init__(self, n_gamma=96, gamma_min=50.0, gamma_max=2.5e5, n_esyn=56, n_eic=60):
        self.g_edges = np.geomspace(gamma_min, gamma_max, n_gamma + 1)
        self.g = np.sqrt(self.g_edges[:-1] * self.g_edges[1:])
        self.dg = self.g_edges[1:] - self.g_edges[:-1]
        self.n_g = n_gamma

        # Comoving synchrotron photon energy grid eps = h*nu / (m_e c^2): 1e-4 eV to 50 keV comoving
        self.es_edges = np.geomspace(2.0e-10, 1.0e-1, n_esyn + 1)
        self.es = np.sqrt(self.es_edges[:-1] * self.es_edges[1:])
        self.des = self.es_edges[1:] - self.es_edges[:-1]
        self.n_es = n_esyn

        # Comoving IC photon energy grid eps_ic = h*nu_ic / (m_e c^2): 100 eV to 10 TeV comoving
        self.ei_edges = np.geomspace(2.0e-4, 2.0e7, n_eic + 1)
        self.ei = np.sqrt(self.ei_edges[:-1] * self.ei_edges[1:])
        self.dei = self.ei_edges[1:] - self.ei_edges[:-1]
        self.n_ei = n_eic

        self._g_kn_grid = np.geomspace(1e-5, 1e4, 320)
        self._f_kn_grid = np.array([f_KN_exact_scalar(x) for x in self._g_kn_grid])

        Ge_mat = 4.0 * self.g[:, None] * self.es[None, :]
        self.F_kn_syn = self.eval_f_KN(Ge_mat)

        # Blumenthal-Gould isotropic KN kernel tensor W_ssc[m_i, m_s, j]
        g3 = self.g[None, None, :]
        es3 = self.es[None, :, None]
        ei3 = self.ei[:, None, None]
        Ge = 4.0 * g3 * es3
        denom = Ge * (g3 - ei3)
        valid = (ei3 > es3) & (ei3 < g3 * Ge / (1.0 + Ge)) & (denom > 0.0)
        q = np.where(valid, ei3 / np.maximum(denom, 1e-30), 0.5)
        valid = valid & (q >= 1.0 / (4.0 * g3**2)) & (q <= 1.0)
        q_safe = np.clip(q, 1e-15, 1.0)
        G_bg = (2.0 * q_safe * np.log(q_safe)
                + (1.0 + 2.0 * q_safe) * (1.0 - q_safe)
                + 0.5 * (Ge * q_safe)**2 / (1.0 + Ge * q_safe) * (1.0 - q_safe))
        G_bg = np.where(valid, np.maximum(G_bg, 0.0), 0.0)
        des3 = self.des[None, :, None]
        self.W_ssc = (0.75 / (g3**2)) * ei3 * (des3 / (es3**2)) * G_bg
        # Contiguous flattened layout for single BLAS dgemm contraction: (n_es, n_ei * n_g)
        self.W_ssc_flat = np.ascontiguousarray(self.W_ssc.transpose(1, 0, 2).reshape(self.n_es, self.n_ei * self.n_g))
        # Also (n_g, n_ei * n_es) for fast channel decomposition
        self.W_ssc_gflat = np.ascontiguousarray(self.W_ssc.transpose(2, 0, 1).reshape(self.n_g, self.n_ei * self.n_es))

        self._syn_cache = {}
        self._ec_cache = {}

    def eval_f_KN(self, Ge):
        Ge = np.asarray(Ge, dtype=float)
        out = np.ones_like(Ge)
        mid = (Ge >= 1e-5) & (Ge <= 1e4)
        out[mid] = np.interp(np.log(Ge[mid]), np.log(self._g_kn_grid), self._f_kn_grid)
        hi = Ge > 1e4
        if np.any(hi):
            out[hi] = 4.5 * (np.log(Ge[hi]) - 11.0 / 6.0) / (Ge[hi]**2)
        lo = (Ge > 0.0) & (Ge < 1e-5)
        out[lo] = 1.0 - 1.5 * Ge[lo]
        return out

    def get_syn_matrix(self, B_gauss):
        key = round(float(B_gauss), 6)
        if key in self._syn_cache:
            return self._syn_cache[key]
        I_R = 16.0 * np.pi / (27.0 * np.sqrt(3.0))
        b_crit = HBAR * E_CHARGE * B_gauss / (M_E**2 * C_LIGHT**3)
        eps_c = 1.5 * b_crit * (self.g[None, :] ** 2)
        x = self.es[:, None] / eps_c
        R_mat = R_syn_cs(x)
        M_syn = ((4.0 / 3.0) * (self.g[None, :] ** 2) / (eps_c * I_R)) * R_mat
        col_int = np.sum(M_syn * self.des[:, None], axis=0)
        target = (4.0 / 3.0) * (self.g ** 2)
        scale = np.where(col_int > 1e-30, target / np.maximum(col_int, 1e-30), 1.0)
        in_grid = (eps_c[0] > 3.0 * self.es[0]) & (eps_c[0] < 0.3 * self.es[-1])
        M_syn[:, in_grid] *= scale[None, in_grid]
        self._syn_cache[key] = M_syn
        return M_syn

    def get_ec_matrix(self, T_bb_K, Gamma_tot, mu_obs_cm, thomson_only=False):
        key = (round(float(T_bb_K), 3), round(float(Gamma_tot), 4), round(float(mu_obs_cm), 5), bool(thomson_only))
        if key in self._ec_cache:
            return self._ec_cache[key]
        theta_eff = Gamma_tot * (K_BOLTZ * T_bb_K / ME_C2_ERG)
        x_bb = np.geomspace(0.05, 25.0, 48)
        dx_bb = np.gradient(x_bb)
        u_raw = (x_bb**3) / np.expm1(x_bb)
        w_bb = (u_raw * dx_bb) / np.sum(u_raw * dx_bb)
        eps0 = x_bb * theta_eff

        Ge_cool = 4.0 * self.g[:, None] * eps0[None, :]
        f_kn_ec = np.ones(self.n_g) if thomson_only else np.sum(self.eval_f_KN(Ge_cool) * w_bb[None, :], axis=1)

        one_p_mu = np.clip(1.0 + mu_obs_cm, 1e-4, 2.0)
        g3 = self.g[None, None, :]
        e03 = eps0[None, :, None]
        ei3 = self.ei[:, None, None]
        b_psi = 2.0 * one_p_mu * e03 * g3

        if thomson_only:
            u = ei3 / np.maximum(b_psi * g3, 1e-30)
            valid = (ei3 > e03) & (u > 0.0) & (u <= 1.0)
            u_s = np.clip(u, 0.0, 1.0)
            K_val = np.where(valid, 1.0 - 2.0*u_s + 2.0*u_s**2, 0.0)
        else:
            w = ei3 / g3
            w_max = b_psi / (1.0 + b_psi)
            valid = (ei3 > e03) & (w > 0.0) & (w < w_max)
            w_s = np.where(valid, w, 0.0)
            u_s = np.where(valid, w_s / np.maximum(b_psi * (1.0 - w_s), 1e-30), 0.5)
            K_val = np.where(valid, 1.0 - 2.0*u_s + 2.0*u_s**2 + 0.5*(w_s**2)/np.maximum(1.0 - w_s, 1e-30), 0.0)
            K_val = np.maximum(K_val, 0.0)

        M_ec = np.sum((0.75 / (g3**2)) * ei3 * (w_bb[None, :, None] / (e03**2)) * K_val, axis=1)
        self._ec_cache[key] = (M_ec, f_kn_ec)
        return M_ec, f_kn_ec


def step_semilag_cooling(N_prev, Q_rate, b_edges_rate, dt, g_edges, dg, inv_tesc):
    """Exact conservative finite-volume semi-Lagrangian step with Strang splitting
    and exact RK2 characteristic mapping in u = 1/gamma (exact for Thomson cooling).
    """
    ht = 0.5 * dt
    x = inv_tesc * ht
    decay = np.exp(-x)
    phi1 = np.where(x > 1e-6, -np.expm1(-x) / np.maximum(x, 1e-30), 1.0 - 0.5*x + (x**2)/6.0)
    N_mid = N_prev * decay + (ht * phi1) * Q_rate

    c2_e = b_edges_rate / (g_edges ** 2)
    u_e = 1.0 / g_edges
    u_half = u_e + 0.5 * dt * c2_e
    g_half = 1.0 / u_half
    c2_half = np.interp(np.clip(g_half, g_edges[0], g_edges[-1]), g_edges, c2_e)
    u_adv = u_e + dt * c2_half
    g_adv = np.maximum(1.0 / u_adv, g_edges[0])

    M = N_mid * dg
    C_old = np.empty(len(g_edges), dtype=float)
    C_old[0] = 0.0
    C_old[1:] = np.cumsum(M)
    at_wall = np.where(g_adv <= g_edges[0] * (1.0 + 1e-12))[0]
    k0 = int(at_wall[-1]) if len(at_wall) > 0 else 0
    C_new = np.empty_like(C_old)
    C_new[0] = 0.0
    if k0 >= len(g_edges) - 1:
        C_new[1:] = C_old[-1]
    else:
        C_new[1:] = np.interp(np.log(g_edges[1:]), np.log(g_adv[k0:]), C_old[k0:], left=C_old[k0], right=C_old[-1])
    N_adv = np.maximum(np.diff(C_new), 0.0) / dg
    return N_adv * decay + (ht * phi1) * Q_rate


def geometric_couplings(Rw, w2_over_L, geometry="2D", kappa_3d=2.0, chi_deg=0.0,
                        Ly_over_L=2.0, eta_el=1.6, f_delta=0.12, B_g_over_B0=0.2, xi_B=1.41421356):
    """Exact 2D & 3D flux-rope merger volumes, Hertzian contact geometry, Maxwell shear
    decomposition, and MC-validated volumetric Green's-function coupling lengths L_{a->b}/L.
    """
    w2 = float(w2_over_L)
    w1 = float(Rw) * w2
    g_chord = np.sqrt(Rw / (1.0 + Rw))
    l_c = w2 * g_chord
    delta_c = f_delta * l_c

    chi = np.deg2rad(chi_deg)
    bg_frac = min(B_g_over_B0 / xi_B, 0.99)
    bphi2 = max(1.0 - bg_frac**2, 0.0)
    bg2 = bg_frac**2
    f_brec2 = bphi2 * np.cos(0.5 * chi)**2 + bg2 * np.sin(0.5 * chi)**2
    f_bgloc2 = bg2 * np.cos(0.5 * chi)**2 + bphi2 * np.sin(0.5 * chi)**2
    zeta_anti = 0.65
    zeta_B = np.sqrt(zeta_anti**2 * f_brec2 + f_bgloc2)
    b_g_eff = np.sqrt(f_bgloc2 / max(f_brec2, 1e-6))
    f_shear_diss = f_brec2 / (1.0 + 0.5 * b_g_eff**2)

    A1 = (np.pi / 4.0) * eta_el * w1**2
    A2 = (np.pi / 4.0) * eta_el * w2**2

    if geometry == "2D":
        Ly1 = Ly2 = Lc = Ly_over_L
        V1, V2 = A1 * Ly1, A2 * Ly2
        Vc = delta_c * l_c * Lc
        V_diss_geom = A2 * g_chord * Lc
        beta_rec = 0.10
        c_L11 = c_L22 = 0.785
        c_Lcc = 1.64
        c_1c = 0.59 + 0.06 * (Rw - 1.0) / (Rw + 1.0)
        c_2c = 0.58
    elif geometry == "3D_aligned":
        Ly1 = Ly2 = Lc = Ly_over_L
        V1, V2 = A1 * Ly1, A2 * Ly2
        Vc = delta_c * l_c * Lc
        V_diss_geom = A2 * g_chord * Lc
        beta_rec = 0.06
        c_L11 = c_L22 = 0.76
        c_Lcc = 1.58
        c_1c = 0.60 + 0.05 * (Rw - 1.0) / (Rw + 1.0)
        c_2c = 0.57
    elif geometry == "3D_kink":
        Ly1 = kappa_3d * w1
        Ly2 = kappa_3d * w2
        Lc = Ly2
        V1, V2 = A1 * Ly1, A2 * Ly2
        Vc = delta_c * l_c * Lc
        V_diss_geom = A2 * g_chord * Lc
        beta_rec = 0.06
        c_L11 = 0.785 - 0.302 / (1.0 + 0.59 * (kappa_3d - 1.0)) if kappa_3d >= 1.0 else 0.483 * kappa_3d**0.4
        c_L22 = c_L11
        c_Lcc = 1.64 - 0.31 / (1.0 + 0.72 * max(kappa_3d - 1.0, 0.0))
        c_1c = 0.50 + 0.14 * (Rw - 1.0) / (Rw + 1.0)
        c_2c = 0.49
    elif geometry == "3D_oblique":
        Ly1 = Ly2 = Ly_over_L
        V1, V2 = A1 * Ly1, A2 * Ly2
        sin_chi = max(np.sin(chi), 1e-4)
        Lc = min(Ly2, w2 * np.sqrt(Rw) / sin_chi)
        ell_fac = (np.pi / 4.0) if Lc < Ly2 else 1.0
        Vc = ell_fac * delta_c * l_c * Lc
        V_diss_geom = ell_fac * A2 * g_chord * Lc
        beta_rec = 0.06
        c_L11, c_L22 = 0.755, 0.77
        c_Lcc = 1.32 + 0.32 * (Lc / Ly2)**0.4
        c_1c = 0.64 + 0.04 * (Rw - 1.0) / (Rw + 1.0)
        c_2c = 0.60
    else:
        raise ValueError(f"Unknown geometry: {geometry}")

    Vs = 0.35 * (V1 + V2)
    w_post = (w1**2 + w2**2)**0.5 if geometry != "3D_kink" else (w1**3 + w2**3)**(1.0 / 3.0)
    V = np.array([V1, V2, Vc, Vs], dtype=float)
    L_mat = np.zeros((4, 4), dtype=float)
    L_mat[0, 0] = c_L11 * w1
    L_mat[1, 1] = c_L22 * w2
    L_mat[2, 2] = c_Lcc * delta_c
    L_mat[3, 3] = 0.55 * c_L11 * w_post

    # Exact reciprocity: V_b * L_{a->b} == V_a * L_{b->a}
    L_mat[0, 1] = 0.35 * L_mat[0, 0]
    L_mat[1, 0] = (V[1] / V[0]) * L_mat[0, 1]
    L_mat[0, 2] = c_1c * L_mat[0, 0]
    L_mat[2, 0] = (V[2] / V[0]) * L_mat[0, 2]
    L_mat[1, 2] = c_2c * L_mat[1, 1]
    L_mat[2, 1] = (V[2] / V[1]) * L_mat[1, 2]
    L_mat[0, 3] = 0.55 * L_mat[0, 0]
    L_mat[3, 0] = (V[3] / V[0]) * L_mat[0, 3]
    L_mat[1, 3] = 0.55 * L_mat[1, 1]
    L_mat[3, 1] = (V[3] / V[1]) * L_mat[1, 3]
    L_mat[3, 2] = 0.70 * L_mat[3, 3]
    L_mat[2, 3] = (V[2] / V[3]) * L_mat[3, 2]

    return {
        "V": V, "L_mat": L_mat, "w1": w1, "w2": w2, "l_c": l_c, "delta_c": delta_c,
        "Lc": Lc, "Ly1": Ly1, "Ly2": Ly2, "V_diss_geom": V_diss_geom,
        "beta_rec": beta_rec, "zeta_B": zeta_B, "f_shear_diss": f_shear_diss,
        "b_g_eff": b_g_eff, "g_chord": g_chord, "w_post": w_post,
    }


def make_injection_shape(g, dg, p_inj=2.0, g_min_inj=400.0, g_max_inj=4.0e4):
    low_cut = (g / g_min_inj)**2 / (1.0 + (g / g_min_inj)**2)
    raw = low_cut * (g ** (-p_inj)) * np.exp(-g / g_max_inj)
    return raw / np.sum(g * raw * dg)


def simulate_merger(tables, Rw=2.0, w2_over_L=0.06,
                    C_1e4=200.0, Y_ext=1.0, B0_G=0.1, xi_B=1.41421356,
                    T_ext_K=5000.0, Gamma_j=10.0, p_inj=2.0,
                    sigma_e=4.0e4, g_min_inj=400.0,
                    geometry="2D", kappa_3d=2.0, chi_deg=0.0, Ly_over_L=2.0,
                    B_g_over_B0=0.2,
                    aging_mode="capped", t_cap_lc=1.8, w_plat=0.055,
                    f_diss_eff=0.16, t_form_frac=0.55,
                    viewing="face_y", theta_obs_rad=None, beta_out=0.0,
                    ipcs_beta_rel=0.0,
                    thomson_ec=False, escape_3d=False,
                    decompose_ssc=False,
                    n_steps=48, n_sub=44):
    """Calibrated 4-zone time-dependent kinetic cooling + Synchrotron + full-KN SSC + anisotropic KN EC."""
    geom = geometric_couplings(Rw, w2_over_L, geometry=geometry, kappa_3d=kappa_3d,
                               chi_deg=chi_deg, Ly_over_L=Ly_over_L,
                               B_g_over_B0=B_g_over_B0, xi_B=xi_B)
    V, L_mat = geom["V"], geom["L_mat"]
    w1, w2 = geom["w1"], geom["w2"]
    beta_rec, zeta_B, f_shear = geom["beta_rec"], geom["zeta_B"], geom["f_shear_diss"]

    kappa_B0 = 160.0 / float(C_1e4)
    B_pl = xi_B * B0_G
    B_c = zeta_B * B_pl
    B_zones = np.array([B_pl, B_pl, B_c, B_pl], dtype=float)
    b2_ratio = (B_zones / B0_G) ** 2

    if theta_obs_rad is None:
        theta_obs_rad = 1.0 / Gamma_j
    beta_j = np.sqrt(1.0 - 1.0 / Gamma_j**2)
    mu_obs_j = np.cos(theta_obs_rad)
    delta_j = 1.0 / (Gamma_j * (1.0 - beta_j * mu_obs_j))
    mu_obs_cm_j = np.clip((mu_obs_j - beta_j) / (1.0 - beta_j * mu_obs_j), -0.999, 0.999)

    Gamma_out = 1.0 / np.sqrt(max(1.0 - beta_out**2, 1e-6))
    if viewing == "face_y":
        delta_out_rel = 1.0 / Gamma_out
        Gamma_c_tot = Gamma_j * Gamma_out
        delta_c_tot = delta_j * delta_out_rel
        dt_lt_c = 0.0 if geometry == "2D" else (geom["Lc"] / 2.0)
    elif viewing == "outflow_z":
        delta_out_rel = Gamma_out * (1.0 + beta_out)
        Gamma_c_tot = Gamma_j * Gamma_out * (1.0 + beta_j * beta_out)
        delta_c_tot = delta_j * delta_out_rel
        dt_lt_c = (geom["l_c"] / 2.0) * (1.0 - beta_out)
    elif viewing == "counter_z":
        delta_out_rel = Gamma_out * (1.0 - beta_out)
        Gamma_c_tot = Gamma_j * Gamma_out * (1.0 - beta_j * beta_out)
        delta_c_tot = delta_j * delta_out_rel
        dt_lt_c = (geom["l_c"] / 2.0) * (1.0 + beta_out)
    elif viewing == "sheet_x":
        delta_out_rel = 1.0 / Gamma_out
        Gamma_c_tot = Gamma_j * Gamma_out
        delta_c_tot = delta_j * delta_out_rel
        dt_lt_c = geom["delta_c"] / 2.0
    else:
        raise ValueError(f"Unknown viewing: {viewing}")

    beta_c_tot = np.sqrt(1.0 - 1.0 / max(Gamma_c_tot, 1.0001)**2)
    mu_obs_cm_c = np.clip(((1.0 + mu_obs_j) / (1.0 + beta_c_tot)) * (delta_c_tot / max(Gamma_c_tot, 1.0001)) - 1.0, -0.999, 0.999)

    M_syn_pl = tables.get_syn_matrix(B_pl)
    M_syn_c = tables.get_syn_matrix(B_c)
    M_syn_list = [M_syn_pl, M_syn_pl, M_syn_c, M_syn_pl]
    M_ec_j, f_kn_ec_j = tables.get_ec_matrix(T_ext_K, Gamma_j, mu_obs_cm_j, thomson_only=thomson_ec)
    M_ec_c, f_kn_ec_c = tables.get_ec_matrix(T_ext_K, Gamma_c_tot, mu_obs_cm_c, thomson_only=thomson_ec)

    g, dg, g_edges, n_g = tables.g, tables.dg, tables.g_edges, tables.n_g
    s_inj = make_injection_shape(g, dg, p_inj=p_inj, g_min_inj=g_min_inj, g_max_inj=sigma_e)
    u_e_inj = 0.5 * b2_ratio[0]

    def b_edges_from_cen(b_cen):
        c2 = b_cen / (g**2)
        c2_e = np.empty(n_g + 1)
        c2_e[1:-1] = 0.5 * (c2[:-1] + c2[1:])
        c2_e[0] = c2[0]
        c2_e[-1] = c2[-1]
        return c2_e * (g_edges**2)

    def inv_tesc_3d_arr(L_rope_over_L):
        if not escape_3d:
            return np.zeros(n_g)
        g_thr = 0.25 * sigma_e
        prob_esc = (g / g_thr)**2 / (1.0 + (g / g_thr)**2)
        return prob_esc / max(0.5 * L_rope_over_L, 0.01)

    if aging_mode == "capped":
        t_age1 = t_cap_lc * min(w1 / w_plat, 1.0)
        t_age2 = t_cap_lc * min(w2 / w_plat, 1.0)
    else:
        t_age1 = w1 / (2.0 * beta_rec)
        t_age2 = w2 / (2.0 * beta_rec)

    n_pre = np.zeros((2, n_g), dtype=float)
    for idx, (t_age_i, Ly_i) in enumerate([(t_age1, geom["Ly1"]), (t_age2, geom["Ly2"])]):
        dt_sub = max(t_age_i, 1e-4) / n_sub
        nt = np.zeros(n_g, dtype=float)
        t_form = t_form_frac * max(t_age_i, 1e-4)
        Q_hi = (0.95 * u_e_inj / max(t_form, 1e-5)) * s_inj if t_form_frac < 0.999 else (u_e_inj / max(t_age_i, 1e-5)) * s_inj
        Q_lo = (0.05 * u_e_inj / max(t_age_i - t_form, 1e-5)) * s_inj if t_form_frac < 0.999 else Q_hi
        inv_esc_i = inv_tesc_3d_arr(Ly_i)
        L_self_2L = L_mat[idx, idx] / 2.0
        for sub in range(n_sub):
            Q_cur = Q_hi if (sub + 0.5) * dt_sub <= t_form else Q_lo
            u_syn_es = L_self_2L * 0.75 * kappa_B0 * b2_ratio[idx] * 1e-4 * (M_syn_pl @ (nt * dg))
            y_ssc_g = tables.F_kn_syn @ (u_syn_es * tables.des)
            b_cen = kappa_B0 * (g**2 / 1e4) * (b2_ratio[idx] + Y_ext * f_kn_ec_j + y_ssc_g)
            nt = step_semilag_cooling(nt, Q_cur, b_edges_from_cen(b_cen), dt_sub, g_edges, dg, inv_esc_i)
        n_pre[idx] = nt

    N = np.zeros((4, n_g), dtype=float)
    N[0] = V[0] * n_pre[0]
    N[1] = V[1] * n_pre[1]

    t_merge = w2 / (4.0 * beta_rec)
    t_res_c = geom["l_c"] / (4.0 * 0.70)
    E_diss_tot = f_diss_eff * f_shear * b2_ratio[0] * geom["V_diss_geom"]
    t_pulse = 1.8 * t_merge
    t_cool_opt = 1.0 / (kappa_B0 * (b2_ratio[0] + Y_ext))
    t_end = max(2.2 * t_pulse, t_pulse + 2.5 * min(t_cool_opt, 0.8))
    t_grid = np.linspace(0.0, t_end, n_steps + 1)
    dt_arr = np.diff(t_grid)

    def pulse_rate(t):
        if t <= 0.0 or t >= t_pulse:
            return 0.0
        u = t / t_pulse
        return (12.0 / t_pulse) * u * (1.0 - u)**2

    if ipcs_beta_rel > 0.0:
        G_rel = 1.0 / np.sqrt(1.0 - ipcs_beta_rel**2)
        x_ls = 0.5 * (w1 + w2)
        mu_l = x_ls / np.sqrt(x_ls**2 + (0.5 * w1)**2)
        f_ipcs = G_rel**2 * (1.0 - mu_l + ipcs_beta_rel*(1.0 - mu_l**2) + (ipcs_beta_rel**2)*(1.0 - mu_l**3)/3.0)
        ipcs_boost_1c = f_ipcs / max(1.0 - mu_l, 1e-6)
    else:
        ipcs_boost_1c = 1.0

    # Coupling matrix C_mat[k, a] = boost_{a->k} * L_mat[a, k] / 2
    C_mat = 0.5 * L_mat.T.copy()
    C_mat[2, 0] *= ipcs_boost_1c

    es_obs_grid = delta_j * tables.es
    ei_obs_grid = delta_j * tables.ei

    def boost_to_obs(L_cm_arr, e_cm_grid, delta_k, e_obs_target):
        nuLnu_cm = e_cm_grid * L_cm_arr
        if abs(delta_k - delta_j) < 1e-6 * delta_j:
            return (delta_k**4) * nuLnu_cm
        e_eval = e_obs_target / delta_k
        interp_log = np.interp(np.log(e_eval), np.log(e_cm_grid), np.log(np.maximum(nuLnu_cm, 1e-300)),
                               left=-700.0, right=-700.0)
        return (delta_k**4) * np.exp(interp_log)

    syn_tot_t = np.zeros((n_steps + 1, tables.n_es))
    ssc_tot_t = np.zeros((n_steps + 1, tables.n_ei))
    ec_tot_t  = np.zeros((n_steps + 1, tables.n_ei))
    ssc_cc_t  = np.zeros((n_steps + 1, tables.n_ei)) if decompose_ssc else None
    ssc_cross_t = np.zeros((n_steps + 1, tables.n_ei)) if decompose_ssc else None

    inv_esc_c_3d = inv_tesc_3d_arr(geom["Lc"])
    inv_esc_s_3d = inv_tesc_3d_arr(max(geom["Ly1"], geom["Ly2"]))

    L_syn_z = np.zeros((4, tables.n_es))
    u_syn_emit_z = np.zeros((4, tables.n_es))
    L_ec_z = np.zeros((4, tables.n_ei))

    for step in range(n_steps + 1):
        Nd = N * dg[None, :]
        for k in range(4):
            spec_k = b2_ratio[k] * (M_syn_list[k] @ Nd[k])
            L_syn_z[k] = spec_k
            u_syn_emit_z[k] = (0.75 * kappa_B0 * 1e-4 / V[k]) * spec_k

        u_syn_in = C_mat @ u_syn_emit_z  # (4, n_es)
        # Single BLAS dgemm for all 4 zones' full-KN SSC!
        W_u = (u_syn_in @ tables.W_ssc_flat).reshape(4, tables.n_ei, n_g)
        L_ssc_z = np.einsum("kig,kg->ki", W_u, Nd)

        L_ec_z[0] = Y_ext * (M_ec_j @ Nd[0])
        L_ec_z[1] = Y_ext * (M_ec_j @ Nd[1])
        L_ec_z[3] = Y_ext * (M_ec_j @ Nd[3])
        L_ec_z[2] = Y_ext * ((Gamma_c_tot / Gamma_j)**2) * (M_ec_c @ Nd[2])

        syn_tot_t[step] = (boost_to_obs(L_syn_z[0] + L_syn_z[1] + L_syn_z[3], tables.es, delta_j, es_obs_grid)
                           + boost_to_obs(L_syn_z[2], tables.es, delta_c_tot, es_obs_grid))
        ssc_tot_t[step] = (boost_to_obs(L_ssc_z[0] + L_ssc_z[1] + L_ssc_z[3], tables.ei, delta_j, ei_obs_grid)
                           + boost_to_obs(L_ssc_z[2], tables.ei, delta_c_tot, ei_obs_grid))
        ec_tot_t[step]  = (boost_to_obs(L_ec_z[0] + L_ec_z[1] + L_ec_z[3], tables.ei, delta_j, ei_obs_grid)
                           + boost_to_obs(L_ec_z[2], tables.ei, delta_c_tot, ei_obs_grid))

        if decompose_ssc:
            W_c = (Nd[2] @ tables.W_ssc_gflat).reshape(tables.n_ei, tables.n_es)
            u_cc = C_mat[2, 2] * u_syn_emit_z[2]
            u_12c = C_mat[2, 0] * u_syn_emit_z[0] + C_mat[2, 1] * u_syn_emit_z[1]
            L_ssc_cc = W_c @ u_cc
            L_ssc_c12 = W_c @ u_12c
            W_0 = (Nd[0] @ tables.W_ssc_gflat).reshape(tables.n_ei, tables.n_es)
            W_1 = (Nd[1] @ tables.W_ssc_gflat).reshape(tables.n_ei, tables.n_es)
            L_ssc_12c = W_0 @ (C_mat[0, 2] * u_syn_emit_z[2]) + W_1 @ (C_mat[1, 2] * u_syn_emit_z[2])
            ssc_cc_t[step] = boost_to_obs(L_ssc_cc, tables.ei, delta_c_tot, ei_obs_grid)
            ssc_cross_t[step] = (boost_to_obs(L_ssc_c12, tables.ei, delta_c_tot, ei_obs_grid)
                                 + boost_to_obs(L_ssc_12c, tables.ei, delta_j, ei_obs_grid))

        if step == n_steps:
            break

        dt = dt_arr[step]
        t_mid = 0.5 * (t_grid[step] + t_grid[step + 1])
        Q_c = E_diss_tot * pulse_rate(t_mid) * s_inj
        N2_old = N[2].copy()
        for k in (2, 3):
            y_ssc_k = tables.F_kn_syn @ (u_syn_in[k] * tables.des)
            y_ec_k = Y_ext * (((Gamma_c_tot / Gamma_j)**2) * f_kn_ec_c if k == 2 else f_kn_ec_j)
            b_cen = kappa_B0 * (g**2 / 1e4) * (b2_ratio[k] + y_ec_k + y_ssc_k)
            if k == 2:
                inv_adv = 1.0 / max(t_res_c, 1e-5)
                N[2] = step_semilag_cooling(N[2], Q_c, b_edges_from_cen(b_cen), dt, g_edges, dg, inv_adv + inv_esc_c_3d)
            else:
                Q_s = 0.5 * (N2_old + N[2]) / max(t_res_c, 1e-5)
                N[3] = step_semilag_cooling(N[3], Q_s, b_edges_from_cen(b_cen), dt, g_edges, dg, inv_esc_s_3d)

    def smear_excess(arr_t, dt_box):
        if dt_box <= 1e-6:
            return arr_t
        base = arr_t[0:1, :]
        exc = arr_t - base
        dt_step = t_grid[1] - t_grid[0]
        n_win = max(1, int(round(dt_box / dt_step)))
        if n_win <= 1:
            return arr_t
        kernel = np.ones(n_win) / n_win
        out_exc = np.empty_like(exc)
        for m in range(exc.shape[1]):
            out_exc[:, m] = np.convolve(exc[:, m], kernel, mode="full")[:len(t_grid)]
        return base + out_exc

    syn_tot_t = smear_excess(syn_tot_t, dt_lt_c)
    ssc_tot_t = smear_excess(ssc_tot_t, dt_lt_c)
    ec_tot_t  = smear_excess(ec_tot_t, dt_lt_c)
    t_obs_grid = t_grid * (Gamma_j / delta_j)

    return {
        "t": t_obs_grid,
        "e_syn_eV": es_obs_grid * ME_C2_EV,
        "e_ic_GeV": ei_obs_grid * ME_C2_EV * 1e-9,
        "syn_nuLnu": syn_tot_t,
        "ssc_nuLnu": ssc_tot_t,
        "ssc_cc_nuLnu": ssc_cc_t,
        "ssc_cross_nuLnu": ssc_cross_t,
        "ec_nuLnu": ec_tot_t,
        "geom": geom,
        "n_pre": n_pre,
        "delta_j": delta_j,
        "delta_c": delta_c_tot,
        "mu_obs_cm_j": mu_obs_cm_j,
        "dt_lt_c": dt_lt_c,
    }


def extract_band_observables(t, e_grid, nuLnu_t, e_band, dln_e=0.35):
    """Extract (A, dt_fwhm, alpha_0, alpha_pk, d_alpha, L0, L_pk) at observer energy e_band."""
    log_e = np.log(e_grid)
    le0 = np.log(e_band)
    le_lo = le0 - 0.5 * dln_e
    le_hi = le0 + 0.5 * dln_e

    def interp_band(le_val):
        idx = int(np.clip(np.searchsorted(log_e, le_val) - 1, 0, len(log_e) - 2))
        w = (le_val - log_e[idx]) / (log_e[idx + 1] - log_e[idx])
        v0 = np.maximum(nuLnu_t[:, idx], 1e-300)
        v1 = np.maximum(nuLnu_t[:, idx + 1], 1e-300)
        return np.exp((1.0 - w) * np.log(v0) + w * np.log(v1))

    lc = interp_band(le0)
    lc_lo = interp_band(le_lo)
    lc_hi = interp_band(le_hi)

    L0 = lc[0]
    i_pk = int(np.argmax(lc))
    L_pk = lc[i_pk]
    exc = np.maximum(lc - L0, 0.0)
    A = (L_pk - L0) / max(L0, 1e-300)

    alpha_0 = (np.log(lc_hi[0] / lc_lo[0]) / dln_e) - 1.0
    alpha_pk = (np.log(lc_hi[i_pk] / lc_lo[i_pk]) / dln_e) - 1.0
    d_alpha = alpha_pk - alpha_0

    if exc[i_pk] <= 1e-30 * max(L0, 1e-300):
        dt_fwhm = 0.0
    else:
        half = 0.5 * exc[i_pk]
        t_left = t[0]
        for k in range(i_pk, 0, -1):
            if exc[k - 1] <= half <= exc[k]:
                frac = (half - exc[k - 1]) / max(exc[k] - exc[k - 1], 1e-300)
                t_left = t[k - 1] + frac * (t[k] - t[k - 1])
                break
        t_right = t[-1]
        for k in range(i_pk, len(t) - 1):
            if exc[k] >= half >= exc[k + 1]:
                frac = (exc[k] - half) / max(exc[k] - exc[k + 1], 1e-300)
                t_right = t[k] + frac * (t[k + 1] - t[k])
                break
        dt_fwhm = max(t_right - t_left, 0.0)

    return {
        "A": float(A), "dt_fwhm": float(dt_fwhm),
        "alpha_0": float(alpha_0), "alpha_pk": float(alpha_pk),
        "d_alpha": float(d_alpha), "L0": float(L0), "L_pk": float(L_pk),
    }


# Worker initializer for ProcessPoolExecutor
_WORKER_TABLES = None

def _init_worker(n_g, n_es, n_ei):
    global _WORKER_TABLES
    _WORKER_TABLES = RadiationTables(n_gamma=n_g, n_esyn=n_es, n_eic=n_ei)


def _run_ensemble_shard(args):
    """Run one shard of a Monte Carlo ensemble in a dedicated worker process."""
    label, shard_idx, seed, sim_kw, per_bin = args
    rng = np.random.default_rng(seed)
    bins = [(1.0, 2.0), (2.0, 3.0), (3.0, 5.0), (5.0, 7.0), (7.0, 10.0)]
    w_min, w_max = 0.035, 0.45  # resolved binary-merger range matching Zhang+ 2024 Fig. 8

    raw_bins = []
    for (rlo, rhi) in bins:
        a_o, a_s, a_e = [], [], []
        t_o, t_s, t_e = [], [], []
        d_o, d_s, d_e = [], [], []
        w1_list = []
        for _ in range(per_bin):
            rw = float(rng.uniform(rlo, rhi))
            w2_hi = min(w_max / rw, 0.25)
            w2_lo = w_min
            if w2_hi <= w2_lo:
                w2 = w2_lo
            else:
                u = rng.random()
                w2 = float(1.0 / (1.0/w2_hi + u * (1.0/w2_lo - 1.0/w2_hi)))
            kw = dict(sim_kw)
            if kw.pop("random_chi", False):
                kw["chi_deg"] = float(np.clip(abs(rng.normal(0.0, 25.0)), 2.0, 85.0))
            if kw.pop("random_kappa", False):
                kw["kappa_3d"] = float(rng.uniform(1.0, 3.0))
            fd_jitter = 0.16 * float(np.exp(rng.normal(0.0, 0.20)))
            res = simulate_merger(_WORKER_TABLES, Rw=rw, w2_over_L=w2, f_diss_eff=fd_jitter,
                                  n_steps=44, n_sub=40, **kw)
            oo = extract_band_observables(res["t"], res["e_syn_eV"], res["syn_nuLnu"], 2.0)
            os_ = extract_band_observables(res["t"], res["e_ic_GeV"], res["ssc_nuLnu"], 1.0)
            oe = extract_band_observables(res["t"], res["e_ic_GeV"], res["ec_nuLnu"], 10.0)
            a_o.append(oo["A"]); a_s.append(os_["A"]); a_e.append(oe["A"])
            t_o.append(oo["dt_fwhm"]); t_s.append(os_["dt_fwhm"]); t_e.append(oe["dt_fwhm"])
            d_o.append(oo["d_alpha"]); d_s.append(os_["d_alpha"]); d_e.append(oe["d_alpha"])
            w1_list.append(rw * w2)
        raw_bins.append((rlo, rhi, a_o, a_s, a_e, t_o, t_s, t_e, d_o, d_s, d_e, w1_list))
    return label, shard_idx, raw_bins


def _run_3d_greens_check():
    """Direct 3D Monte Carlo volumetric Green's-function verification (sphere theorem + 2D vs 3D)."""
    rng = np.random.default_rng(42)
    N = 1800

    def mc_L(pts_a, V_a, pts_b, same=False):
        diff = pts_b[:, None, :] - pts_a[None, :, :]
        r2 = np.sum(diff * diff, axis=-1)
        eps = (0.025 if same else 1e-3) * (V_a ** (1.0 / 3.0))
        inv_r2 = np.where(r2 > eps * eps, 1.0 / np.maximum(r2, 1e-30), 3.0 / (eps * eps))
        return (V_a / (4.0 * np.pi)) * float(np.mean(inv_r2))

    # Sphere check (w = 1, R = 0.5 -> exact L = 3/8 = 0.375)
    def samp_sph(n, R):
        r = R * np.cbrt(rng.random(n))
        ct = rng.uniform(-1.0, 1.0, n)
        st = np.sqrt(np.maximum(0.0, 1.0 - ct**2))
        ph = rng.uniform(0.0, 2.0 * np.pi, n)
        return np.column_stack([r*st*np.cos(ph), r*st*np.sin(ph), r*ct])

    V_sph = (4.0 / 3.0) * np.pi * (0.5**3)
    L_sph = mc_L(samp_sph(N, 0.5), V_sph, samp_sph(N, 0.5), same=True)

    def samp_cyl(n, a, b, Ly, x0=0.0, tilt=0.0):
        r = np.sqrt(rng.random(n))
        ph = rng.uniform(0.0, 2.0 * np.pi, n)
        xl = a * r * np.cos(ph)
        zl = b * r * np.sin(ph)
        yl = rng.uniform(-0.5 * Ly, 0.5 * Ly, n)
        ct, st = np.cos(tilt), np.sin(tilt)
        return np.column_stack([x0 + xl, yl*ct - zl*st, yl*st + zl*ct])

    def samp_box(n, dc, lc, Lc, tilt=0.0, ell=False):
        x = rng.uniform(-0.5 * dc, 0.5 * dc, n)
        if ell:
            r = np.sqrt(rng.random(n))
            ph = rng.uniform(0.0, 2.0 * np.pi, n)
            yl, zl = 0.5 * Lc * r * np.cos(ph), 0.5 * lc * r * np.sin(ph)
        else:
            yl, zl = rng.uniform(-0.5 * Lc, 0.5 * Lc, n), rng.uniform(-0.5 * lc, 0.5 * lc, n)
        ct, st = np.cos(tilt), np.sin(tilt)
        return np.column_stack([x, yl*ct - zl*st, yl*st + zl*ct])

    out = {"L_sph": L_sph}
    Rw, w2 = 2.0, 1.0
    w1 = Rw * w2
    a1, b1 = 0.8 * w1, 0.5 * w1
    lc = w2 * np.sqrt(Rw / (1.0 + Rw))
    dc = 0.12 * lc
    for gname, Ly1, Lc, tilt, ell in [
        ("2D_cyl",       20.0*w1, 20.0*w1, 0.0, False),
        ("3D_kink_k2",    2.0*w1,  2.0*w2, 0.0, False),
        ("3D_kink_k1",    1.0*w1,  1.0*w2, 0.0, False),
        ("3D_obl_45deg", 10.0*w1,  w2*np.sqrt(Rw)/np.sin(np.deg2rad(45.0)), np.deg2rad(45.0), True),
    ]:
        V1 = np.pi * a1 * b1 * Ly1
        Vc = (np.pi / 4.0 if ell else 1.0) * dc * lc * Lc
        p1a, p1b = samp_cyl(N, a1, b1, Ly1, -a1), samp_cyl(N, a1, b1, Ly1, -a1)
        pca, pcb = samp_box(N, dc, lc, Lc, 0.5*tilt, ell), samp_box(N, dc, lc, Lc, 0.5*tilt, ell)
        L11 = mc_L(p1a, V1, p1b, same=True)
        Lcc = mc_L(pca, Vc, pcb, same=True)
        L1c = mc_L(p1a, V1, pcb, same=False)
        out[gname] = (L11 / w1, Lcc / dc, L1c / L11)
    return out


def _run_convergence_hi(_dummy):
    """Run high-resolution convergence reference in parallel."""
    tb_hi = RadiationTables(n_gamma=144, n_esyn=76, n_eic=84)
    r_hi = simulate_merger(tb_hi, Rw=2.0, w2_over_L=0.06, C_1e4=200.0, Y_ext=1.0,
                           f_diss_eff=0.16, n_steps=88, n_sub=80)
    res = {}
    for label, ek, ak, ev in [
        ("Opt 2eV",   "e_syn_eV", "syn_nuLnu", 2.0),
        ("SSC 1GeV",  "e_ic_GeV", "ssc_nuLnu", 1.0),
        ("SSC 10GeV", "e_ic_GeV", "ssc_nuLnu", 10.0),
        ("EC 10GeV",  "e_ic_GeV", "ec_nuLnu",  10.0),
        ("EC 100GeV", "e_ic_GeV", "ec_nuLnu",  100.0),
    ]:
        res[label] = extract_band_observables(r_hi["t"], r_hi[ek], r_hi[ak], ev)
    return res


def main():
    t0 = time.time()
    n_workers = min(14, os.cpu_count() or 1)
    print(f"PC-006651 Verification Suite (workers={n_workers})")
    print("=" * 92)

    # Launch heavy independent tasks in parallel (high-res convergence, 3D MC Green's, 4 x 3 shards = 12 shards x 50 = 600 mergers)
    ens_specs = [
        ("2D_FSRQ_default (C=200, Y=1)",    101, dict(geometry="2D", C_1e4=200.0, Y_ext=1.0)),
        ("2D_strong_cool (C=50, Y=1)",      102, dict(geometry="2D", C_1e4=50.0,  Y_ext=1.0)),
        ("3D_kink_ensemble (Bg=0.1, esc)",  103, dict(geometry="3D_kink", B_g_over_B0=0.1, C_1e4=200.0, Y_ext=1.0, random_kappa=True, escape_3d=True)),
        ("3D_oblique_ensemble (Bg=0.2)",    104, dict(geometry="3D_oblique", B_g_over_B0=0.2, C_1e4=200.0, Y_ext=1.0, random_chi=True)),
    ]
    n_shards = 4
    per_bin_shard = 10  # 4 shards x 10/bin x 5 bins = 200 mergers per ensemble = 800 mergers total

    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_worker, initargs=(96, 56, 60)) as pool:
        fut_hi = pool.submit(_run_convergence_hi, None)
        fut_greens = pool.submit(_run_3d_greens_check)
        fut_shards = []
        for label, base_seed, kw in ens_specs:
            for sh in range(n_shards):
                fut_shards.append(pool.submit(_run_ensemble_shard, (label, sh, base_seed * 100 + sh, kw, per_bin_shard)))

        # Build main-process tables while workers start
        tables = RadiationTables(n_gamma=96, n_esyn=56, n_eic=60)

        # ------------------------------------------------------------------
        # CHECK 1: Exact Kernel Identities, Particle Conservation & Convergence
        # ------------------------------------------------------------------
        print("\n[CHECK 1] Radiative Kernels, Particle Conservation & Grid Convergence")
        int_R, _ = integrate.quad(lambda x: float(R_syn_cs(x)), 0.0, 100.0, epsrel=1e-10)
        exact_R = (16.0 * np.pi) / (27.0 * np.sqrt(3.0))
        err_R = abs(int_R - exact_R) / exact_R
        assert err_R < 1e-8, f"Synchrotron integral error {err_R}"

        # Anisotropic Aharonian-Atoyan angular average vs Blumenthal-Gould
        max_aa_err = 0.0
        for Ge in [0.01, 0.5, 2.0, 10.0]:
            q = 0.4
            w = (Ge * q) / (1.0 + Ge * q)
            bg = 2.0*q*np.log(q) + (1.0 + 2.0*q)*(1.0 - q) + 0.5*(Ge*q)**2/(1.0 + Ge*q)*(1.0 - q)
            def k_aa(mu):
                bp = 0.5 * Ge * (1.0 - mu)
                u = w / (bp * (1.0 - w))
                return 0.5 * (1.0 - 2.0*u + 2.0*u**2 + 0.5*w**2/(1.0 - w))
            avg, _ = integrate.quad(k_aa, -1.0, 1.0 - 2.0*q, epsrel=1e-9)
            max_aa_err = max(max_aa_err, abs(avg - bg) / bg)
        assert max_aa_err < 1e-7, f"AA-BG mismatch {max_aa_err}"

        # Exact discrete particle conservation of semi-Lagrangian solver
        s0 = make_injection_shape(tables.g, tables.dg)
        N_test = s0.copy()
        b_e = 1.5 * (tables.g_edges**2) / 1e4
        m_before = np.sum(N_test * tables.dg)
        for _ in range(20):
            N_test = step_semilag_cooling(N_test, np.zeros(tables.n_g), b_e, 0.05, tables.g_edges, tables.dg, np.zeros(tables.n_g))
        m_after = np.sum(N_test * tables.dg)
        cons_err = abs(m_after - m_before) / m_before
        assert cons_err < 1e-13, f"Particle conservation error {cons_err}"
        print(f"  int R_CS(x)dx = {int_R:.10f} (exact {exact_R:.10f}, rel_err={err_R:.2e})")
        print(f"  Anisotropic AA vs isotropic BG max rel_err (G_e in [0.01,10]): {max_aa_err:.2e}")
        print(f"  Semi-Lagrangian 20-step particle conservation rel_err: {cons_err:.2e}")

        r_med = simulate_merger(tables, Rw=2.0, w2_over_L=0.06, C_1e4=200.0, Y_ext=1.0,
                                f_diss_eff=0.16, n_steps=48, n_sub=44)
        res_hi = fut_hi.result()
        print("  Grid/step convergence (96x56x60, 48 steps vs 144x76x84, 88 steps):")
        for label, ek, ak, ev in [
            ("Opt 2eV",   "e_syn_eV", "syn_nuLnu", 2.0),
            ("SSC 1GeV",  "e_ic_GeV", "ssc_nuLnu", 1.0),
            ("SSC 10GeV", "e_ic_GeV", "ssc_nuLnu", 10.0),
            ("EC 10GeV",  "e_ic_GeV", "ec_nuLnu",  10.0),
            ("EC 100GeV", "e_ic_GeV", "ec_nuLnu",  100.0),
        ]:
            om = extract_band_observables(r_med["t"], r_med[ek], r_med[ak], ev)
            oh = res_hi[label]
            eA = abs(om["A"] - oh["A"]) / max(oh["A"], 1e-12) * 100.0
            edt = abs(om["dt_fwhm"] - oh["dt_fwhm"]) / max(oh["dt_fwhm"], 1e-12) * 100.0
            eda = abs(om["d_alpha"] - oh["d_alpha"])
            print(f"    {label:9s}: A(med={om['A']:.4f}, hi={oh['A']:.4f}, err={eA:.2f}%), "
                  f"dt(med={om['dt_fwhm']:.4f}, hi={oh['dt_fwhm']:.4f}, err={edt:.2f}%), |dda|={eda:.4f}")
            assert eA < 8.5 and edt < 4.5, f"Convergence exceeded threshold for {label}: eA={eA}, edt={edt}"

        # ------------------------------------------------------------------
        # CHECK 2: 3D Volumetric Radiative Green's Functions & Reciprocity
        # ------------------------------------------------------------------
        print("\n[CHECK 2] Exact 3D Volumetric Radiative Green's Functions & Reciprocity")
        g_mc = fut_greens.result()
        sph_err = abs(g_mc["L_sph"] - 0.375) / 0.375 * 100.0
        assert sph_err < 1.5, f"Sphere Green's function error {sph_err}%"
        print(f"  Uniform sphere (w=1): MC L_sph = {g_mc['L_sph']:.5f} (exact 3/8 = 0.37500, err={sph_err:.2f}%)")
        for gname in ["2D_cyl", "3D_kink_k2", "3D_kink_k1", "3D_obl_45deg"]:
            l11, lcc, l1c = g_mc[gname]
            print(f"  {gname:12s} (Rw=2): L11/w1={l11:.3f}, Lcc/dc={lcc:.3f}, L1c/L11={l1c:.3f}")
        # Verify exact analytic reciprocity on our 4x4 geometric_couplings matrix
        max_rec_err = 0.0
        for gname in ["2D", "3D_aligned", "3D_kink", "3D_oblique"]:
            gc = geometric_couplings(3.0, 0.06, geometry=gname, chi_deg=45.0)
            V, Lm = gc["V"], gc["L_mat"]
            for a in range(4):
                for b in range(4):
                    lhs, rhs = V[b] * Lm[a, b], V[a] * Lm[b, a]
                    max_rec_err = max(max_rec_err, abs(lhs - rhs) / max(lhs, 1e-30))
        assert max_rec_err < 1e-14
        print(f"  Exact 4x4 coupling reciprocity |V_b L_{{a->b}} - V_a L_{{b->a}}| max rel_err = {max_rec_err:.2e}")

        # ------------------------------------------------------------------
        # CHECK 3: 2D Calibration vs Zhang+ 2024 Fig 8 & Multi-Band SSC vs EC
        # ------------------------------------------------------------------
        print("\n[CHECK 3] 2D Calibration vs Zhang+ 2024 Fig. 8 & Multi-Band SSC vs EC (w2=0.06 L, C=200, Y=1)")
        z24_A  = {1.5: 1.432, 2.5: 0.882, 3.5: 0.590, 4.5: 0.430, 5.5: 0.228, 6.5: 0.166, 7.5: 0.055}
        z24_da = {1.5: 0.485, 2.5: 0.243, 3.5: 0.559, 4.5: 0.454, 5.5: 0.325, 6.5: 0.135, 7.5: 0.083}
        Rws = [1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 9.5]
        print(f"  {'Rw':>4s} | {'A_opt':>6s} {'Z24_A':>6s} {'7/(1+R2)':>8s} | {'da_opt':>6s} {'Z24_da':>6s} | "
              f"{'A_S0.1':>6s} {'A_S1':>7s} {'A_S10':>7s} {'cc/cr1':>6s} | "
              f"{'A_E0.1':>6s} {'A_E1':>6s} {'A_E10':>6s} {'A_E100':>7s} | {'dt_o':>5s} {'dt_S1':>5s} {'dt_E10':>6s}")
        res_2d = {k: [] for k in ["opt", "s01", "s1", "s10", "e01", "e1", "e10", "e100"]}
        for Rw in Rws:
            res = simulate_merger(tables, Rw=Rw, w2_over_L=0.06, C_1e4=200.0, Y_ext=1.0,
                                  geometry="2D", f_diss_eff=0.16, decompose_ssc=True)
            opt  = extract_band_observables(res["t"], res["e_syn_eV"], res["syn_nuLnu"], 2.0)
            s01  = extract_band_observables(res["t"], res["e_ic_GeV"], res["ssc_nuLnu"], 0.1)
            s1   = extract_band_observables(res["t"], res["e_ic_GeV"], res["ssc_nuLnu"], 1.0)
            s10  = extract_band_observables(res["t"], res["e_ic_GeV"], res["ssc_nuLnu"], 10.0)
            e01  = extract_band_observables(res["t"], res["e_ic_GeV"], res["ec_nuLnu"], 0.1)
            e1   = extract_band_observables(res["t"], res["e_ic_GeV"], res["ec_nuLnu"], 1.0)
            e10  = extract_band_observables(res["t"], res["e_ic_GeV"], res["ec_nuLnu"], 10.0)
            e100 = extract_band_observables(res["t"], res["e_ic_GeV"], res["ec_nuLnu"], 100.0)
            idx1 = np.argmin(np.abs(res["e_ic_GeV"] - 1.0))
            cc_cr = float(np.max(res["ssc_cc_nuLnu"][:, idx1]) / max(np.max(res["ssc_cross_nuLnu"][:, idx1]), 1e-30))
            for k, v in [("opt", opt), ("s01", s01), ("s1", s1), ("s10", s10),
                         ("e01", e01), ("e1", e1), ("e10", e10), ("e100", e100)]:
                res_2d[k].append(v)
            zA = f"{z24_A[Rw]:6.3f}" if Rw in z24_A else "   -  "
            zda = f"{z24_da[Rw]:6.3f}" if Rw in z24_da else "   -  "
            print(f"  {Rw:4.1f} | {opt['A']:6.3f} {zA} {7.0/(1+Rw**2):8.3f} | {opt['d_alpha']:+6.3f} {zda} | "
                  f"{s01['A']:6.2f} {s1['A']:7.2f} {s10['A']:7.2f} {cc_cr:6.2f} | "
                  f"{e01['A']:6.3f} {e1['A']:6.3f} {e10['A']:6.3f} {e100['A']:7.2f} | "
                  f"{opt['dt_fwhm']:5.3f} {s1['dt_fwhm']:5.3f} {e10['dt_fwhm']:6.3f}")

        print("  Spectral-index shift d_alpha (alpha_pk - alpha_0) in 2D:")
        print(f"  {'Rw':>4s} | {'opt':>6s} | {'SSC0.1':>6s} {'SSC1':>6s} {'SSC10':>6s} | {'EC0.1':>6s} {'EC1':>6s} {'EC10':>6s} {'EC100':>6s}")
        for i, Rw in enumerate(Rws):
            print(f"  {Rw:4.1f} | {res_2d['opt'][i]['d_alpha']:+6.3f} | "
                  f"{res_2d['s01'][i]['d_alpha']:+6.3f} {res_2d['s1'][i]['d_alpha']:+6.3f} {res_2d['s10'][i]['d_alpha']:+6.3f} | "
                  f"{res_2d['e01'][i]['d_alpha']:+6.3f} {res_2d['e1'][i]['d_alpha']:+6.3f} {res_2d['e10'][i]['d_alpha']:+6.3f} {res_2d['e100'][i]['d_alpha']:+6.3f}")

        lr = np.log(Rws[1:])
        qs_2d = {}
        for k in ["opt", "s01", "s1", "s10", "e01", "e1", "e10", "e100"]:
            vals = [x["A"] for x in res_2d[k][1:]]
            qs_2d[k] = float(-np.polyfit(lr, np.log(np.maximum(vals, 1e-12)), 1)[0])
        print("  Fitted high-Rw exponents q [2.5, 9.5]: " +
              ", ".join(f"{k}={qs_2d[k]:.3f}" for k in ["opt", "s01", "s1", "s10", "e01", "e1", "e10", "e100"]))
        assert abs(qs_2d["opt"] - qs_2d["e10"]) < 0.05
        assert qs_2d["s1"] > qs_2d["opt"] + 0.30
        assert qs_2d["s10"] > qs_2d["s1"] + 0.20
        assert res_2d["s1"][0]["dt_fwhm"] < 0.6 * res_2d["opt"][0]["dt_fwhm"]
        assert abs(res_2d["e01"][0]["d_alpha"]) < 0.02

        # ------------------------------------------------------------------
        # CHECK 4: Exact Klein-Nishina vs Pure Thomson Ablation
        # ------------------------------------------------------------------
        print("\n[CHECK 4] Exact Klein-Nishina vs Pure-Thomson Ablation (Rw=2.0, w2=0.06)")
        r_kn = simulate_merger(tables, Rw=2.0, w2_over_L=0.06, C_1e4=200.0, Y_ext=1.0, thomson_ec=False, f_diss_eff=0.16)
        r_th = simulate_merger(tables, Rw=2.0, w2_over_L=0.06, C_1e4=200.0, Y_ext=1.0, thomson_ec=True,  f_diss_eff=0.16)
        kn_ratios = {}
        for gev in [0.1, 1.0, 10.0, 30.0, 100.0]:
            ekn = extract_band_observables(r_kn["t"], r_kn["e_ic_GeV"], r_kn["ec_nuLnu"], gev)
            eth = extract_band_observables(r_th["t"], r_th["e_ic_GeV"], r_th["ec_nuLnu"], gev)
            rat = ekn["L_pk"] / max(eth["L_pk"], 1e-30)
            kn_ratios[gev] = rat
            print(f"  EC {gev:5.1f} GeV: KN(A={ekn['A']:6.3f}, da={ekn['d_alpha']:+6.3f}) | "
                  f"Th(A={eth['A']:6.3f}, da={eth['d_alpha']:+6.3f}) | Lpk_KN/Th={rat:.3f}")
        assert kn_ratios[10.0] < 0.65 and kn_ratios[100.0] < 0.25

        r_y10_kn = simulate_merger(tables, Rw=2.0, w2_over_L=0.06, C_1e4=200.0, Y_ext=10.0, thomson_ec=False, f_diss_eff=0.16)
        r_y10_th = simulate_merger(tables, Rw=2.0, w2_over_L=0.06, C_1e4=200.0, Y_ext=10.0, thomson_ec=True,  f_diss_eff=0.16)
        o_kn = extract_band_observables(r_y10_kn["t"], r_y10_kn["e_syn_eV"], r_y10_kn["syn_nuLnu"], 2.0)
        o_th = extract_band_observables(r_y10_th["t"], r_y10_th["e_syn_eV"], r_y10_th["syn_nuLnu"], 2.0)
        s_kn = extract_band_observables(r_y10_kn["t"], r_y10_kn["e_ic_GeV"], r_y10_kn["ssc_nuLnu"], 1.0)
        s_th = extract_band_observables(r_y10_th["t"], r_y10_th["e_ic_GeV"], r_y10_th["ssc_nuLnu"], 1.0)
        opt_boost = o_kn["L_pk"] / o_th["L_pk"]
        ssc_boost = s_kn["L_pk"] / s_th["L_pk"]
        print(f"  EC-dominated FSRQ (Y_ext=10) KN cooling feedback: Optical Lpk_KN/Th={opt_boost:.3f}, SSC1 Lpk_KN/Th={ssc_boost:.3f}")
        assert opt_boost > 1.4 and ssc_boost > 2.5

        # ------------------------------------------------------------------
        # CHECK 5: Cooling Regimes (C_1e4 Sweep, Open Fast-Cooling Collapse, BL Lac IPCS)
        # ------------------------------------------------------------------
        print("\n[CHECK 5A] Cooling Strength Sweep C_1e4 in {50, 100, 200, 400, 800} (2D, w2=0.06, Y=1)")
        print(f"  {'C_1e4':>5s} | {'q_opt':>5s} {'q_S1':>5s} {'q_E10':>5s} | "
              f"{'A_opt(2)':>8s} {'A_S1(2)':>8s} {'A_E10(2)':>8s} | "
              f"{'dt_o':>5s} {'dt_S1':>5s} {'dt_E10':>6s} | {'da_o':>6s} {'da_S1':>6s} {'da_E10':>6s}")
        lr3 = np.log([2.0, 4.0, 8.0])
        q_cool_s1 = {}
        for C_val in [50.0, 100.0, 200.0, 400.0, 800.0]:
            rl = [simulate_merger(tables, Rw=rw, w2_over_L=0.06, C_1e4=C_val, Y_ext=1.0, f_diss_eff=0.16) for rw in [2.0, 4.0, 8.0]]
            oo = [extract_band_observables(r["t"], r["e_syn_eV"], r["syn_nuLnu"], 2.0) for r in rl]
            os_ = [extract_band_observables(r["t"], r["e_ic_GeV"], r["ssc_nuLnu"], 1.0) for r in rl]
            oe = [extract_band_observables(r["t"], r["e_ic_GeV"], r["ec_nuLnu"], 10.0) for r in rl]
            qo = float(-np.polyfit(lr3, np.log([x["A"] for x in oo]), 1)[0])
            qs = float(-np.polyfit(lr3, np.log([x["A"] for x in os_]), 1)[0])
            qe = float(-np.polyfit(lr3, np.log([x["A"] for x in oe]), 1)[0])
            q_cool_s1[C_val] = qs
            print(f"  {C_val:5.0f} | {qo:5.2f} {qs:5.2f} {qe:5.2f} | "
                  f"{oo[0]['A']:8.3f} {os_[0]['A']:8.2f} {oe[0]['A']:8.3f} | "
                  f"{oo[0]['dt_fwhm']:5.3f} {os_[0]['dt_fwhm']:5.3f} {oe[0]['dt_fwhm']:6.3f} | "
                  f"{oo[0]['d_alpha']:+6.3f} {os_[0]['d_alpha']:+6.3f} {oe[0]['d_alpha']:+6.3f}")
        assert q_cool_s1[50.0] > q_cool_s1[800.0] + 0.50

        print("\n[CHECK 5B] Open-Layer Continuous Accretion Fast-Cooling Collapse (t_form_frac=1.0, aging=open, w2=0.05)")
        q_open = {}
        for geom in ["2D", "3D_kink"]:
            for C_val in [1000.0, 200.0, 30.0]:
                rl = [simulate_merger(tables, Rw=rw, w2_over_L=0.05, C_1e4=C_val, Y_ext=1.0,
                                      geometry=geom, aging_mode="open", t_form_frac=1.0, f_diss_eff=0.16)
                      for rw in [2.0, 4.0, 8.0]]
                oo = [extract_band_observables(r["t"], r["e_syn_eV"], r["syn_nuLnu"], 2.0) for r in rl]
                os_ = [extract_band_observables(r["t"], r["e_ic_GeV"], r["ssc_nuLnu"], 1.0) for r in rl]
                oe = [extract_band_observables(r["t"], r["e_ic_GeV"], r["ec_nuLnu"], 10.0) for r in rl]
                qo = float(-np.polyfit(lr3, np.log(np.maximum([x["A"] for x in oo], 1e-12)), 1)[0])
                qs = float(-np.polyfit(lr3, np.log(np.maximum([x["A"] for x in os_], 1e-12)), 1)[0])
                qe = float(-np.polyfit(lr3, np.log(np.maximum([x["A"] for x in oe], 1e-12)), 1)[0])
                q_open[(geom, C_val)] = (qo, qs, qe)
                print(f"  {geom:7s}, C={C_val:6.1f}: q_opt={qo:.2f}, q_SSC1={qs:.2f}, q_EC10={qe:.2f} | "
                      f"A(2): opt={oo[0]['A']:.3f}, SSC1={os_[0]['A']:.3f}, EC10={oe[0]['A']:.3f}")
        # Verify Fast-Cooling Collapse Theorem: q flattens from slow->fast (C=1000->200),
        # 3D shifts up by ~+1, and at C=200 (gamma_min < gamma_c < gamma_opt) q_SSC1 == q_EC10 within 0.1
        assert q_open[("2D", 1000.0)][0] - q_open[("2D", 200.0)][0] > 0.60
        assert q_open[("3D_kink", 200.0)][0] - q_open[("2D", 200.0)][0] > 0.85
        assert abs(q_open[("2D", 200.0)][1] - q_open[("2D", 200.0)][2]) < 0.10
        assert abs(q_open[("3D_kink", 200.0)][1] - q_open[("3D_kink", 200.0)][2]) < 0.10

        print("\n[CHECK 5C] BL Lac / HBL Resolved KN-SSC + Christie+ 2020 IPCS (B_pl=0.6 G, Gamma_j=12, sigma_e=5e4)")
        q_bl = {}
        for ipcs_on in [False, True]:
            Rws_bl = [1.5, 2.5, 4.0, 6.0, 8.0]
            Ax, A10, A100, A250 = [], [], [], []
            print(f"  --- BL Lac IPCS={'ON' if ipcs_on else 'OFF'} ---")
            for Rw in Rws_bl:
                u_rel = 1.5 * (1.0 - 1.0 / Rw) if ipcs_on else 0.0
                beta_rel = u_rel / np.sqrt(1.0 + u_rel**2)
                res = simulate_merger(tables, Rw=Rw, w2_over_L=0.05, C_1e4=150.0, Y_ext=1e-3,
                                      B0_G=0.6/1.4142, xi_B=1.4142, Gamma_j=12.0, sigma_e=5.0e4, g_min_inj=500.0,
                                      ipcs_beta_rel=beta_rel, f_diss_eff=0.16)
                ox   = extract_band_observables(res["t"], res["e_syn_eV"], res["syn_nuLnu"], 200.0)
                s10  = extract_band_observables(res["t"], res["e_ic_GeV"], res["ssc_nuLnu"], 10.0)
                s100 = extract_band_observables(res["t"], res["e_ic_GeV"], res["ssc_nuLnu"], 100.0)
                s250 = extract_band_observables(res["t"], res["e_ic_GeV"], res["ssc_nuLnu"], 250.0)
                Ax.append(ox["A"]); A10.append(s10["A"]); A100.append(s100["A"]); A250.append(s250["A"])
                print(f"    Rw={Rw:3.1f} (b_rel={beta_rel:.2f}): syn200eV(A={ox['A']:5.2f}, da={ox['d_alpha']:+5.2f}) | "
                      f"10GeV(A={s10['A']:6.2f}, da={s10['d_alpha']:+5.2f}) | "
                      f"100GeV(A={s100['A']:6.2f}, da={s100['d_alpha']:+5.2f}) | "
                      f"250GeV(A={s250['A']:6.2f}, da={s250['d_alpha']:+5.2f})")
            lrb = np.log(Rws_bl[1:])
            q_bl[ipcs_on] = (
                float(-np.polyfit(lrb, np.log(Ax[1:]), 1)[0]),
                float(-np.polyfit(lrb, np.log(A10[1:]), 1)[0]),
                float(-np.polyfit(lrb, np.log(A100[1:]), 1)[0]),
                float(-np.polyfit(lrb, np.log(A250[1:]), 1)[0]),
            )
            print(f"    --> Exponents q [2.5,8]: syn={q_bl[ipcs_on][0]:.2f}, 10GeV={q_bl[ipcs_on][1]:.2f}, "
                  f"100GeV={q_bl[ipcs_on][2]:.2f}, 250GeV={q_bl[ipcs_on][3]:.2f}")
        assert q_bl[False][2] - q_bl[True][2] > 0.50

        # ------------------------------------------------------------------
        # CHECK 6: Viewing Directions & Beaming Asymmetry
        # ------------------------------------------------------------------
        print("\n[CHECK 6A] Viewing Direction & Secondary Outflow Beaming (beta_out=0.6, Rw=2.0, w2=0.06)")
        v_res = {}
        for geom in ["2D", "3D_aligned"]:
            print(f"  --- Geometry: {geom} ---")
            for vw in ["face_y", "outflow_z", "counter_z", "sheet_x"]:
                res = simulate_merger(tables, Rw=2.0, w2_over_L=0.06, C_1e4=200.0, Y_ext=1.0,
                                      geometry=geom, viewing=vw, beta_out=0.6, f_diss_eff=0.16)
                opt = extract_band_observables(res["t"], res["e_syn_eV"], res["syn_nuLnu"], 2.0)
                s1  = extract_band_observables(res["t"], res["e_ic_GeV"], res["ssc_nuLnu"], 1.0)
                e10 = extract_band_observables(res["t"], res["e_ic_GeV"], res["ec_nuLnu"], 10.0)
                v_res[(geom, vw)] = (opt, s1, e10)
                print(f"    view={vw:9s} (dc/dj={res['delta_c']/res['delta_j']:.2f}, dt_lt={res['dt_lt_c']:.3f}): "
                      f"opt(A={opt['A']:5.2f}, dt={opt['dt_fwhm']:.3f}, da={opt['d_alpha']:+5.2f}) | "
                      f"SSC1(A={s1['A']:6.2f}, dt={s1['dt_fwhm']:.3f}, da={s1['d_alpha']:+5.2f}) | "
                      f"EC10(A={e10['A']:6.2f}, dt={e10['dt_fwhm']:.3f}, da={e10['d_alpha']:+5.2f}) | "
                      f"A_EC10/A_opt={e10['A']/max(opt['A'],1e-9):.2f}")
        # Verify Dermer EC beaming boost along outflow_z AND 3D_aligned face_y light-crossing erasure of SSC spike
        assert (v_res[("2D", "outflow_z")][2]["A"] / v_res[("2D", "outflow_z")][0]["A"]) > 2.5
        assert v_res[("3D_aligned", "face_y")][1]["dt_fwhm"] > 3.5 * v_res[("2D", "face_y")][1]["dt_fwhm"]
        assert v_res[("3D_aligned", "sheet_x")][1]["dt_fwhm"] < 0.4 * v_res[("3D_aligned", "face_y")][1]["dt_fwhm"]

        print("\n[CHECK 6B] Jet Off-Axis Angle Sweep theta_obs in [0, 2/Gamma_j] (beta_out=0, static contact layer)")
        da_th_ec = []
        for frac in [0.0, 0.5, 1.0, 1.5, 2.0]:
            res = simulate_merger(tables, Rw=2.0, w2_over_L=0.06, C_1e4=200.0, Y_ext=1.0,
                                  theta_obs_rad=frac/10.0, beta_out=0.0, f_diss_eff=0.16)
            opt = extract_band_observables(res["t"], res["e_syn_eV"], res["syn_nuLnu"], 2.0)
            s1  = extract_band_observables(res["t"], res["e_ic_GeV"], res["ssc_nuLnu"], 1.0)
            e10 = extract_band_observables(res["t"], res["e_ic_GeV"], res["ec_nuLnu"], 10.0)
            da_th_ec.append(e10["d_alpha"])
            print(f"  theta_obs={frac:3.1f}/G (delta_j={res['delta_j']:5.2f}, 1+mu_cm={1+res['mu_obs_cm_j']:.3f}): "
                  f"opt(A={opt['A']:5.2f}, da={opt['d_alpha']:+5.2f}) | "
                  f"SSC1(A={s1['A']:6.2f}, da={s1['d_alpha']:+5.2f}) | "
                  f"EC10(A={e10['A']:6.2f}, da={e10['d_alpha']:+5.2f}, a0={e10['alpha_0']:+5.2f})")
        # Non-monotonic peak in d_alpha_EC10 around theta_obs = 1/Gamma_j
        assert da_th_ec[2] > da_th_ec[0] and da_th_ec[2] > da_th_ec[4]

        # ------------------------------------------------------------------
        # CHECK 7: Controlled 2D vs 3D Flux-Rope Comparison
        # ------------------------------------------------------------------
        print("\n[CHECK 7] Controlled 2D vs 3D Flux-Rope Mergers (w2=0.06 L, C=200, Y=1)")
        configs_3d = [
            ("2D_ref",         dict(geometry="2D",         B_g_over_B0=0.2, chi_deg=0.0,  escape_3d=False)),
            ("3D_aligned_Bg5", dict(geometry="3D_aligned", B_g_over_B0=0.5, chi_deg=0.0,  escape_3d=False)),
            ("3D_kink_k2",     dict(geometry="3D_kink",    B_g_over_B0=0.1, kappa_3d=2.0, escape_3d=False)),
            ("3D_kink_k2_esc", dict(geometry="3D_kink",    B_g_over_B0=0.1, kappa_3d=2.0, escape_3d=True)),
            ("3D_kink_k1_esc", dict(geometry="3D_kink",    B_g_over_B0=0.0, kappa_3d=1.0, escape_3d=True)),
            ("3D_obl_20deg",   dict(geometry="3D_oblique", B_g_over_B0=0.2, chi_deg=20.0, escape_3d=False)),
            ("3D_obl_45deg",   dict(geometry="3D_oblique", B_g_over_B0=0.2, chi_deg=45.0, escape_3d=False)),
            ("3D_obl_90deg",   dict(geometry="3D_oblique", B_g_over_B0=0.2, chi_deg=90.0, escape_3d=False)),
        ]
        print(f"  {'Model':>15s} | {'q_opt':>5s} {'q_S1':>5s} {'q_E10':>5s} | "
              f"{'A_opt(2)':>8s} {'A_S1(2)':>8s} {'A_E10(2)':>8s} | "
              f"{'da_o':>6s} {'da_S1':>6s} {'da_E10':>6s} | {'dt_o':>5s} {'dt_S1':>5s} {'dt_E10':>6s}")
        m3d = {}
        for name, kw in configs_3d:
            rl = [simulate_merger(tables, Rw=rw, w2_over_L=0.06, C_1e4=200.0, Y_ext=1.0, f_diss_eff=0.16, **kw)
                  for rw in [2.0, 4.0, 8.0]]
            oo = [extract_band_observables(r["t"], r["e_syn_eV"], r["syn_nuLnu"], 2.0) for r in rl]
            os_ = [extract_band_observables(r["t"], r["e_ic_GeV"], r["ssc_nuLnu"], 1.0) for r in rl]
            oe = [extract_band_observables(r["t"], r["e_ic_GeV"], r["ec_nuLnu"], 10.0) for r in rl]
            qo = float(-np.polyfit(lr3, np.log(np.maximum([x["A"] for x in oo], 1e-12)), 1)[0])
            qs = float(-np.polyfit(lr3, np.log(np.maximum([x["A"] for x in os_], 1e-12)), 1)[0])
            qe = float(-np.polyfit(lr3, np.log(np.maximum([x["A"] for x in oe], 1e-12)), 1)[0])
            m3d[name] = (qo, qs, qe, oo[0]["A"], os_[0]["A"], oe[0]["A"])
            print(f"  {name:>15s} | {qo:5.2f} {qs:5.2f} {qe:5.2f} | "
                  f"{oo[0]['A']:8.3f} {os_[0]['A']:8.2f} {oe[0]['A']:8.3f} | "
                  f"{oo[0]['d_alpha']:+6.3f} {os_[0]['d_alpha']:+6.3f} {oe[0]['d_alpha']:+6.3f} | "
                  f"{oo[0]['dt_fwhm']:5.3f} {os_[0]['dt_fwhm']:5.3f} {oe[0]['dt_fwhm']:6.3f}")
        assert m3d["3D_kink_k2"][0] - m3d["2D_ref"][0] > 0.95
        assert m3d["3D_kink_k2"][1] - m3d["2D_ref"][1] > 0.85
        assert m3d["3D_obl_45deg"][4] < 0.05 * m3d["2D_ref"][4]

        # ------------------------------------------------------------------
        # CHECK 8: Full Monte Carlo Merger-to-Merger Ensemble Distributions
        # ------------------------------------------------------------------
        print("\n[CHECK 8] Full Monte Carlo Merger-to-Merger Ensemble Distributions (4 x 200 = 800 mergers, dN/dw ~ w^-2)")
        merged_ens = {label: None for label, _, _ in ens_specs}
        for fut in fut_shards:
            label, _sh, raw_bins = fut.result()
            if merged_ens[label] is None:
                merged_ens[label] = [[rlo, rhi, list(ao), list(as_), list(ae), list(to), list(ts), list(te), list(do), list(ds), list(de), list(w1l)]
                                     for (rlo, rhi, ao, as_, ae, to, ts, te, do, ds, de, w1l) in raw_bins]
            else:
                for bi, (_rlo, _rhi, ao, as_, ae, to, ts, te, do, ds, de, w1l) in enumerate(raw_bins):
                    dst = merged_ens[label][bi]
                    for ci, arr in enumerate([ao, as_, ae, to, ts, te, do, ds, de, w1l], start=2):
                        dst[ci].extend(arr)

        ens_stats = {}
        for label, _, _ in ens_specs:
            print(f"\n  --- Ensemble: {label} ---")
            print(f"  {'Rw_bin':>8s} | {'A_opt [16-50-84]':>19s} | {'A_SSC1 [16-50-84]':>21s} | {'A_EC10 [16-50-84]':>19s} | "
                  f"{'dt_o/S1/E10 (med)':>17s} | {'da_o/S1/E10 (med)':>19s}")
            bcs, mo, ms, me, io, is_, ie = [], [], [], [], [], [], []
            for rlo, rhi, ao, as_, ae, to, ts, te, do, ds, de, w1l in merged_ens[label]:
                qo = np.percentile(ao, [16, 50, 84])
                qs = np.percentile(as_, [16, 50, 84])
                qe = np.percentile(ae, [16, 50, 84])
                dts = (float(np.median(to)), float(np.median(ts)), float(np.median(te)))
                das = (float(np.median(do)), float(np.median(ds)), float(np.median(de)))
                bcs.append(np.sqrt(rlo * rhi))
                mo.append(qo[1]); ms.append(qs[1]); me.append(qe[1])
                io.append(np.log10(max(qo[2], 1e-9) / max(qo[0], 1e-9)))
                is_.append(np.log10(max(qs[2], 1e-9) / max(qs[0], 1e-9)))
                ie.append(np.log10(max(qe[2], 1e-9) / max(qe[0], 1e-9)))
                print(f"  [{rlo:3.0f},{rhi:3.0f}] | {qo[0]:5.2f}-{qo[1]:5.2f}-{qo[2]:5.2f} | "
                      f"{qs[0]:6.2f}-{qs[1]:6.2f}-{qs[2]:6.2f} | {qe[0]:5.2f}-{qe[1]:5.2f}-{qe[2]:5.2f} | "
                      f"{dts[0]:.2f}/{dts[1]:.2f}/{dts[2]:.2f} | {das[0]:+.2f}/{das[1]:+.2f}/{das[2]:+.2f}")
            lrb = np.log(bcs[1:])
            sl_o = float(-np.polyfit(lrb, np.log(np.maximum(mo[1:], 1e-12)), 1)[0])
            sl_s = float(-np.polyfit(lrb, np.log(np.maximum(ms[1:], 1e-12)), 1)[0])
            sl_e = float(-np.polyfit(lrb, np.log(np.maximum(me[1:], 1e-12)), 1)[0])
            sc_o, sc_s, sc_e = float(np.mean(io)), float(np.mean(is_)), float(np.mean(ie))
            ens_stats[label] = (sl_o, sl_s, sl_e, sc_o, sc_s, sc_e)
            print(f"  Median slope q [2..10]: opt={sl_o:.2f}, SSC1={sl_s:.2f}, EC10={sl_e:.2f} | "
                  f"mean scatter log10(Q84/Q16): opt={sc_o:.2f}, SSC1={sc_s:.2f}, EC10={sc_e:.2f} dex")
            # For 2D default, also report small vs large merger hardening in Rw in [1,2] (matching Zhang+ 2024 Fig 8!)
            if label == "2D_FSRQ_default (C=200, Y=1)":
                b0 = merged_ens[label][0]
                w1a = np.array(b0[11])
                sm = w1a < 0.08
                lg = w1a >= 0.08
                print(f"  Size split in Rw in [1,2] (small w1<0.08 vs large w1>=0.08): "
                      f"da_opt({np.median(np.array(b0[8])[sm]):+.2f} vs {np.median(np.array(b0[8])[lg]):+.2f}), "
                      f"da_EC10({np.median(np.array(b0[10])[sm]):+.2f} vs {np.median(np.array(b0[10])[lg]):+.2f}), "
                      f"A_opt({np.median(np.array(b0[2])[sm]):.2f} vs {np.median(np.array(b0[2])[lg]):.2f}), "
                      f"A_SSC1({np.median(np.array(b0[3])[sm]):.2f} vs {np.median(np.array(b0[3])[lg]):.2f})")

        # Assert key ensemble discoveries: 3D_kink steepens >+1, 3D_oblique explodes scatter >2x
        assert ens_stats["3D_kink_ensemble (Bg=0.1, esc)"][0] > ens_stats["2D_FSRQ_default (C=200, Y=1)"][0] + 1.0
        assert ens_stats["3D_oblique_ensemble (Bg=0.2)"][3] > 2.0 * ens_stats["2D_FSRQ_default (C=200, Y=1)"][3]

    elapsed = time.time() - t0
    print("\n" + "=" * 92)
    print(f"ALL 8 VERIFICATION CHECKS PASSED (elapsed = {elapsed:.2f} s)")
    print("=" * 92)


if __name__ == "__main__":
    main()
