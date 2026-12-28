#!/usr/bin/env python3
"""
Verification script for PC-005933 (PC-5933):
Dominant particle-injection mechanism into nonthermal power-law spectra in
relativistic collisionless reconnection.

Pure Python 3 + stdlib + numpy + scipy only (no numba, no network).
Deterministic (fixed seeds), target CPU runtime < 60s.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.special import kn
from scipy.optimize import curve_fit


# =============================================================================
# 1. RELATIVISTIC THERMODYNAMICS & RECONNECTION LAYER PARAMETERS
# =============================================================================

def gamma_th_mj(theta):
    """Return (<gamma>, enthalpy_per_rest_mass h/(n m c^2)) for 3D Maxwell-Juttner."""
    if theta < 1e-3:
        return 1.0 + 1.5 * theta, 1.0 + 2.5 * theta
    h_val = float(kn(3, 1.0 / theta) / kn(2, 1.0 / theta))
    return h_val - theta, h_val


def reconnect_params(sigma, bg=0.0, mu=1.0, dim=2, theta_e=0.36, theta_i=None):
    """
    Self-consistent physical parameters of a relativistic collisionless
    reconnection layer in pair (mu=1) or electron-proton (mu>1) plasma.
    Units: c=1, B0=1, e=1, m_e=1, length = d_e = c/omega_pe, time = omega_pe^-1.
      Pair (mu=1): sigma = B0^2 / (4 pi (n_e + n_p) m_e c^2) = sigma_e / 2, wce = sqrt(2 sigma).
      e-p  (mu>1): sigma = sigma_i = B0^2 / (4 pi n_i m_i c^2), sigma_e = mu sigma_i, wce = sqrt(sigma_e).
    """
    if mu == 1.0:
        sigma_i = sigma
        sigma_e = 2.0 * sigma
        Gth_e, h_e = gamma_th_mj(theta_e)
        Gth_i, h_i = Gth_e, h_e
        sigma_h = sigma / h_e
        bAx = np.sqrt(sigma_h / (1.0 + sigma_h * (1.0 + bg**2)))
        eta_2d = (0.10 + 0.045 * (sigma_h / (sigma_h + 25.0))) / np.sqrt(1.0 + 0.65 * bg**2)
        chi_R = 0.68 if dim == 3 else 1.0
        beta_rec = chi_R * eta_2d * bAx
        k_layer = 0.065  # French+2026a (2508.14886) Sec. 2.1: k <= 1/8
        Gamma_e = Gth_e + k_layer * sigma
        Gamma_i = Gamma_e
        mu_eff = 1.0
        chi_delta = 1.48 if dim == 3 else 1.0  # French+2026a: gamma_inj,3D ~ 1.5 gamma_inj,2D
        delta_e = chi_delta * np.sqrt(Gamma_e)
        delta_i = delta_e
        wce = np.sqrt(2.0 * sigma)
        wci = wce
        u_inj_e = 0.5 * delta_e * wce * np.sqrt(1.0 + bg**2)
        g_inj_e = np.sqrt(1.0 + u_inj_e**2)
        g_inj_i = g_inj_e
        q_e = 0.5
        u_Ax = np.sqrt(sigma_h / (1.0 + sigma_h * bg**2))
        u_out = 0.85 * u_Ax / np.sqrt(1.0 + (u_Ax / 3.2)**2)
        v_out = u_out / np.sqrt(1.0 + u_out**2)
        theta_i_out = theta_e
    else:
        sigma_i = sigma
        sigma_e = mu * sigma_i
        if theta_i is None:
            theta_i = theta_e / mu
        Gth_e, h_e = gamma_th_mj(theta_e)
        Gth_i, h_i = gamma_th_mj(theta_i)
        h_tot = h_i + h_e / mu
        sigma_h = sigma_i / h_tot
        bAx = np.sqrt(sigma_h / (1.0 + sigma_h * (1.0 + bg**2)))
        eta_2d = (0.10 + 0.04 * (sigma_h / (sigma_h + 2.0))) / np.sqrt(1.0 + 0.65 * bg**2)
        chi_R = 0.68 if dim == 3 else 1.0
        beta_rec = chi_R * eta_2d * bAx
        # Werner+2018 (1612.04493) Eq. 4 energy partition
        q_e = 0.25 * (1.0 + np.sqrt((sigma_i / 5.0) / (2.0 + sigma_i / 5.0)))
        q_i = 1.0 - q_e
        k_layer = 0.16
        Gamma_e = Gth_e + k_layer * q_e * sigma_e
        Gamma_i = Gth_i + k_layer * q_i * sigma_i
        mu_eff = (Gamma_i * mu) / Gamma_e
        chi_delta = 1.48 if dim == 3 else 1.0
        delta_e = chi_delta * np.sqrt(Gamma_e)
        delta_i = chi_delta * np.sqrt(Gamma_i * mu)
        wce = np.sqrt(sigma_e)
        wci = wce / mu
        u_inj_e = 0.5 * delta_e * wce * np.sqrt(1.0 + bg**2)
        u_inj_i = 0.5 * delta_i * wci * np.sqrt(1.0 + bg**2)
        g_inj_e = np.sqrt(1.0 + u_inj_e**2)
        g_inj_i = np.sqrt(1.0 + u_inj_i**2)
        u_Ax = np.sqrt(sigma_h / (1.0 + sigma_h * bg**2))
        u_out = 0.85 * u_Ax / np.sqrt(1.0 + (u_Ax / 3.2)**2)
        v_out = u_out / np.sqrt(1.0 + u_out**2)
        theta_i_out = theta_i

    By_ex = min(0.28, max(0.09, beta_rec / max(v_out, 0.25)))
    return dict(
        sigma=sigma, sigma_i=sigma_i, sigma_e=sigma_e, sigma_h=sigma_h, bg=bg, mu=mu, dim=dim,
        theta_e=theta_e, theta_i=theta_i_out, Gth_e=Gth_e, Gth_i=Gth_i, h_e=h_e,
        Gamma_e=Gamma_e, Gamma_i=Gamma_i, mu_eff=mu_eff, q_e=q_e,
        bAx=bAx, beta_rec=beta_rec, v_out=v_out, By_ex=By_ex,
        Gamma_out=1.0 / np.sqrt(1.0 - v_out**2),
        delta_e=delta_e, delta_i=delta_i, wce=wce, wci=wci,
        g_inj_e=g_inj_e, g_inj_i=g_inj_i, chi_delta=chi_delta, chi_R=chi_R
    )


# =============================================================================
# 2. SOLENOIDAL (div B = 0) 2D / 3D DYNAMIC RECONNECTION FIELD MODEL
# =============================================================================

class ReconnectionField:
    """
    Analytically solenoidal (div B = 0) 2D and 3D multi-X-point plasmoid-chain
    reconnection fields with helical Faraday-consistent ideal motional fields
    E_ideal = -v_E x B, localized nonideal diffusion-region fields E_ni,
    3D kink corrugation & oblique flux-rope braiding, and two-scale Hall fields.
    """
    def __init__(self, params, Lx, alpha_t=1.0):
        self.p = params
        self.Lx = float(Lx)
        self.dim = params['dim']
        self.bg = params['bg']
        self.delta_i = params['delta_i']
        self.delta_e = params['delta_e']
        self.beta_rec = params['beta_rec']
        self.v_out = params['v_out']
        self.By_ex = params['By_ex']
        self.bAx = params['bAx']
        self.mu_eff = params['mu_eff']

        self.lam_pl = 22.0 * self.delta_i * np.sqrt(1.0 + 1.4 * self.bg**2)
        self.N_pl = max(1, int(round(self.Lx / self.lam_pl)))
        self.lam_eff = self.Lx / self.N_pl
        self.kx = 2.0 * np.pi / self.lam_eff
        self.kx2 = 2.0 * self.kx if self.N_pl >= 2 else 3.0 * self.kx

        # Collisionless tearing timescale scales with hybrid geometric mean sqrt(de*di)
        d_tear = np.sqrt(self.delta_e * self.delta_i)
        self.tau_tear = 2.0 * d_tear / max(self.beta_rec, 0.015) * (1.0 + 1.5 * self.bg**2)
        self.T_run = alpha_t * self.Lx / max(self.bAx, 0.25)

        if self.dim == 3:
            self.kz = 2.0 * np.pi / (10.0 * self.delta_i)
            self.A_kink = 0.72 * self.delta_i / (1.0 + (self.bg / 0.45)**2)
            self.psi_obl = 0.22 * self.delta_i / (1.0 + (self.bg / 0.75)**2)
            self.omega_kink = 0.22 * self.bAx * self.kz
            self.E_turb_amp = 0.14 * self.beta_rec / (1.0 + (self.bg / 0.30)**2)
        else:
            self.kz = 0.0
            self.A_kink = 0.0
            self.psi_obl = 0.0
            self.omega_kink = 0.0
            self.E_turb_amp = 0.0

        self.hall_frac = max(0.0, 1.0 - 1.0 / self.mu_eff)
        self.B_hall_amp = 0.35 * self.hall_frac / np.sqrt(1.0 + self.bg**2)
        self.Phi_hall_amp = (0.06 * self.hall_frac * params['q_e'] * params['sigma_e']
                             / (params['wce'] * np.sqrt(1.0 + self.bg**2))) if params['mu'] > 1.0 else 0.0

    def fields(self, pos, t_arr, b_only=False):
        x = pos[:, 0]
        y = pos[:, 1]
        z = pos[:, 2]
        N = x.shape[0]
        t = np.broadcast_to(np.asarray(t_arr, dtype=float), (N,))

        f_grow = np.tanh(t / self.tau_tear)
        f_comp = f_grow * (1.0 + 0.25 * np.clip(t / max(self.T_run, 1.0), 0.0, 2.0))

        di = self.delta_i
        de = self.delta_e
        kx = self.kx

        if self.dim == 3:
            ph_k = self.kz * z + 0.5 * kx * x - self.omega_kink * t
            xi = f_grow * self.A_kink * np.sin(ph_k)
            dxi_dx = f_grow * self.A_kink * (0.5 * kx) * np.cos(ph_k)
        else:
            xi = 0.0
            dxi_dx = 0.0

        yt = y - xi
        w_pl = di * (1.35 + 1.5 * f_grow)
        psi0 = (0.03 + 1.05 * self.By_ex * f_comp) / kx
        psi2 = 0.22 * psi0 * f_grow
        x2_shift = x - 0.35 * self.v_out * t

        th_y = np.tanh(yt / di)
        sech_w = 1.0 / np.cosh(np.clip(yt / w_pl, -20.0, 20.0))
        th_w = np.tanh(yt / w_pl)
        w2 = 0.65 * w_pl
        sech_w2 = 1.0 / np.cosh(np.clip(yt / w2, -20.0, 20.0))
        th_w2 = np.tanh(yt / w2)

        cos1 = np.cos(kx * x)
        sin1 = np.sin(kx * x)
        cos2 = np.cos(self.kx2 * x2_shift)
        sin2 = np.sin(self.kx2 * x2_shift)

        dAz_dyt = th_y - (psi0 / w_pl) * cos1 * sech_w * th_w - (psi2 / w2) * cos2 * sech_w2 * th_w2
        dAz_dx_exp = -psi0 * kx * sin1 * sech_w - psi2 * self.kx2 * sin2 * sech_w2

        Bx = dAz_dyt
        By = -dAz_dx_exp + dAz_dyt * dxi_dx
        Bz = np.full(N, self.bg)

        if self.dim == 3:
            ph_o = kx * x + self.kz * z - 0.5 * self.omega_kink * t
            sech_o = 1.0 / np.cosh(np.clip(y / w_pl, -20.0, 20.0))
            sech_o2 = sech_o * sech_o
            th_o = np.tanh(y / w_pl)
            A_obl = f_grow * self.psi_obl
            By = By + A_obl * self.kz * np.cos(ph_o) * sech_o2
            Bz = Bz - A_obl * np.sin(ph_o) * (-2.0 / w_pl) * sech_o2 * th_o

        if self.B_hall_amp > 0.0:
            sech_hi = 1.0 / np.cosh(np.clip(yt / (1.4 * di), -20.0, 20.0))
            th_hi = np.tanh(yt / (1.4 * di))
            Bz = Bz + f_grow * self.B_hall_amp * sin1 * th_hi * (sech_hi * sech_hi)

        B = np.stack([Bx, By, Bz], axis=1)
        B2 = Bx * Bx + By * By + Bz * Bz
        B2_safe = np.maximum(B2, 1e-8)

        # Diffusion region envelope W_DR
        E_rec = self.beta_rec
        env_primary = (1.0 - f_grow**2) * (1.0 / np.cosh(np.clip(yt / (1.15 * de), -20.0, 20.0)))**2
        dx_X = 2.0 * np.sin(0.5 * kx * x) / kx
        l_DR = min(0.32 * self.lam_eff, max(1.5 * de, 1.7 * de * np.sqrt(1.0 + 4.5 * self.bg**2)))
        env_X = (f_grow**2) * np.exp(-0.5 * (dx_X / l_DR)**2) * (1.0 / np.cosh(np.clip(yt / (1.1 * de), -20.0, 20.0)))**2
        if self.dim == 3:
            z_mod = 0.45 + 0.55 * np.maximum(0.0, np.cos(self.kz * z + 0.5 * kx * x - self.omega_kink * t))
            env_X = env_X * z_mod
        dx_X2 = 2.0 * np.sin(0.5 * self.kx2 * x2_shift) / self.kx2
        env_X2 = 0.28 * (f_grow**2) * np.exp(-0.5 * (dx_X2 / (0.7 * l_DR))**2) * (1.0 / np.cosh(np.clip(yt / (0.95 * de), -20.0, 20.0)))**2
        W_DR = np.clip(env_primary + env_X + env_X2, 0.0, 1.0)

        # Helical Faraday-consistent ideal bulk drift vE (perp to B, strictly subluminal)
        sech_ex = 1.0 / np.cosh(np.clip(yt / (1.25 * di), -20.0, 20.0))
        ex_prof = np.tanh(2.2 * sin1) / np.tanh(2.2)
        vx = (1.0 - W_DR) * f_grow * self.v_out * (0.85 * ex_prof + 0.15 * sin2) * (sech_ex * sech_ex)
        o_core = 0.5 * (1.0 - cos1) * (sech_w * sech_w) * f_grow
        vy = -(1.0 - W_DR) * self.beta_rec * np.tanh(yt / (0.85 * di)) * np.maximum(0.05, 1.0 - 0.85 * o_core)
        B_reg2 = 0.18**2 + By * By
        vz = vx * (Bx * Bz) / (Bx * Bx + B_reg2)
        vbulk = np.stack([vx, vy, vz], axis=1)
        bdotv = (vx * Bx + vy * By + vz * Bz) / B2_safe
        vE = vbulk - bdotv[:, None] * B
        vE_mag = np.linalg.norm(vE, axis=1, keepdims=True)
        v_cap = min(0.94, max(1.02 * self.v_out, 0.25))
        scale = np.where(vE_mag > v_cap, v_cap / np.maximum(vE_mag, 1e-12), 1.0)
        vE = vE * scale

        if b_only:
            Bmag = np.sqrt(B2)
            return Bmag * np.sqrt(np.clip(1.0 - np.sum(vE * vE, axis=1), 1e-4, 1.0))

        E_ideal = -np.cross(vE, B)

        # Nonideal electric field E_ni (coherent X-line + Hall + 3D kink-turbulent perp)
        Eni_x = np.zeros(N)
        Eni_y = np.zeros(N)
        Eni_z = -E_rec * W_DR

        if self.Phi_hall_amp > 0.0:
            w_H = 1.2 * di
            sech_H = 1.0 / np.cosh(np.clip(yt / w_H, -20.0, 20.0))
            sech_H2 = sech_H * sech_H
            th_H = np.tanh(yt / w_H)
            mod_x = 0.65 + 0.35 * 0.5 * (1.0 - cos1)
            Eni_y = Eni_y - f_grow * (2.0 * self.Phi_hall_amp / w_H) * sech_H2 * th_H * mod_x
            Eni_x = Eni_x + f_grow * self.Phi_hall_amp * sech_H2 * (0.175 * kx * sin1)

        if self.dim == 3 and self.E_turb_amp > 0.0:
            ph_t = 2.0 * self.kz * z - 1.5 * kx * x + 1.2 * self.omega_kink * t
            sech_t = 1.0 / np.cosh(np.clip(yt / (1.6 * di), -20.0, 20.0))
            dE = f_grow * self.E_turb_amp * (sech_t * sech_t)
            etx = dE * 0.5 * np.cos(ph_t)
            ety = dE * np.sin(ph_t)
            edotB = (etx * Bx + ety * By) / B2_safe
            Eni_x = Eni_x + (etx - edotB * Bx)
            Eni_y = Eni_y + (ety - edotB * By)
            Eni_z = Eni_z - edotB * Bz

        E_ni = np.stack([Eni_x, Eni_y, Eni_z], axis=1)
        E = E_ideal + E_ni
        return E, B, vE, E_ni, E_ideal


def check_divB(field, t=50.0, n_pts=250):
    rng = np.random.default_rng(7)
    pos = np.column_stack([
        rng.uniform(0.0, field.Lx, n_pts),
        rng.uniform(-3.0 * field.delta_i, 3.0 * field.delta_i, n_pts),
        rng.uniform(0.0, 20.0 * field.delta_i, n_pts),
    ])
    eps = 1e-4
    divB = np.zeros(n_pts)
    for d in range(3):
        p_p = pos.copy(); p_p[:, d] += eps
        p_m = pos.copy(); p_m[:, d] -= eps
        Bp = field.fields(p_p, t)[1]
        Bm = field.fields(p_m, t)[1]
        divB += (Bp[:, d] - Bm[:, d]) / (2.0 * eps)
    return float(np.max(np.abs(divB)))


# =============================================================================
# 3. CANONICAL ORBIT TESTS OF EXACT 4-WAY COVARIANT WORK IDENTITY
# =============================================================================

def boris_single(x, u, E, B, dt, q=1.0, m=1.0):
    qm = q / m
    um = u + 0.5 * qm * dt * E
    gm = np.sqrt(1.0 + np.dot(um, um))
    tv = 0.5 * qm * dt * B / gm
    sv = 2.0 * tv / (1.0 + np.dot(tv, tv))
    up = um + np.cross(um + np.cross(um, tv), sv)
    un = up + 0.5 * qm * dt * E
    gn = np.sqrt(1.0 + np.dot(un, un))
    return x + (un / gn) * dt, un


def verify_canonical_orbits():
    def run_one(field_fn, x0, u0, dt, nsteps, stop_y=None):
        x = x0.copy(); u = u0.copy()
        W_tot = W_ni = W_f = W_bet = W_gyr = 0.0
        eps_t = 1e-4; eps_x = 1e-4

        def Bp_of(xv, tv):
            _, B_, vb_ = field_fn(xv, tv)
            Bm = np.linalg.norm(B_)
            if Bm < 1e-12:
                return 0.0
            bh = B_ / Bm
            vE = vb_ - np.dot(vb_, bh) * bh
            return Bm * np.sqrt(max(1.0 - np.dot(vE, vE), 1e-9))

        def st(xv, uv, tv):
            E, B, vb = field_fn(xv, tv)
            Bm = np.linalg.norm(B)
            bh = B / Bm if Bm > 1e-12 else np.zeros(3)
            E_id = -np.cross(vb, B); E_ni = E - E_id
            vE = vb - np.dot(vb, bh) * bh if Bm > 1e-12 else np.zeros(3)
            bE2 = min(np.dot(vE, vE), 0.99999)
            GE2 = 1.0 / (1.0 - bE2); GE = np.sqrt(GE2)
            gam = np.sqrt(1.0 + np.dot(uv, uv))
            ppar = np.dot(uv, bh); ppar_v = ppar * bh
            ptilde = (uv - ppar_v) - gam * vE
            gam_p = GE * (gam - np.dot(uv, vE))
            pp2 = max(gam_p**2 - 1.0 - ppar**2, 0.0)
            Bp = Bm / GE
            dBp_dt = (Bp_of(xv, tv + eps_t) - Bp_of(xv, tv - eps_t)) / (2.0 * eps_t)
            vEn = np.linalg.norm(vE)
            if vEn > 1e-10:
                vEh = vE / vEn
                vE_g = vEn * (Bp_of(xv + eps_x * vEh, tv) - Bp_of(xv - eps_x * vEh, tv)) / (2.0 * eps_x)
            else:
                vE_g = 0.0
            return dict(E=E, B=B, vb=vb, E_ni=E_ni, vE=vE, GE2=GE2, GE=GE, gam=gam,
                        ppar_v=ppar_v, ptilde=ptilde, gam_p=gam_p, pp2=pp2, Bp=Bp, DB=dBp_dt + vE_g)

        sp = st(x, u, 0.0)
        gam0 = sp['gam']
        for n in range(nsteps):
            t = n * dt
            E, B, _ = field_fn(x, t)
            xn, un = boris_single(x, u, E, B, dt)
            sn = st(xn, un, t + dt)
            vm = 0.5 * (u / sp['gam'] + un / sn['gam'])
            Em = 0.5 * (sp['E'] + sn['E'])
            vbm = 0.5 * (sp['vb'] + sn['vb'])
            GE2m = 0.5 * (sp['GE2'] + sn['GE2'])
            gamm = 0.5 * (sp['gam'] + sn['gam'])
            W_tot += np.dot(vm, Em) * dt
            W_ni += GE2m * np.dot(vm - vbm, 0.5 * (sp['E_ni'] + sn['E_ni'])) * dt
            W_f += GE2m * (np.dot(vbm, sn['ppar_v'] - sp['ppar_v']) + gamm * np.dot(vbm, sn['vE'] - sp['vE']))
            W_gyr += GE2m * np.dot(vbm, sn['ptilde'] - sp['ptilde'])
            Bpm = 0.5 * (sp['Bp'] + sn['Bp'])
            if Bpm > 1e-6:
                GEm = 0.5 * (sp['GE'] + sn['GE'])
                gpm = 0.5 * (sp['gam_p'] + sn['gam_p'])
                pp2m = 0.5 * (sp['pp2'] + sn['pp2'])
                DBm = 0.5 * (sp['DB'] + sn['DB'])
                W_bet += GEm * (pp2m / (2.0 * gpm * Bpm)) * DBm * dt
            x, u, sp = xn, un, sn
            if stop_y is not None and x[1] < stop_y:
                break
        W_pick = W_gyr - W_bet
        dgam = sp['gam'] - gam0
        rel_err = abs((W_ni + W_f + W_bet + W_pick) - dgam) / max(abs(dgam), 1e-12)
        return dict(dgam=dgam, W_ni=W_ni, W_f=W_f, W_bet=W_bet, W_pick=W_pick, rel_err=rel_err)

    # 1. Pure relativistic pickup (v_out=0.8 -> Gamma=5/3, exact peak = 2*Gamma^2*beta^2 = 32/9 = 3.55556)
    def f_pick(x, t):
        B = np.array([0.0, 1.0, 0.0]); vb = np.array([0.8, 0.0, 0.0])
        return -np.cross(vb, B), B, vb
    T_half = np.pi * (1.0 / np.sqrt(1.0 - 0.64))**3
    r1 = run_one(f_pick, np.zeros(3), np.zeros(3), dt=0.005, nsteps=int(round(T_half / 0.005)))

    # 2. Pure relativistic adiabatic Fermi slingshot
    def f_fermi(x, t):
        B = np.array([np.tanh(x[1] / 40.0), 0.4, 0.5]); vb = np.array([0.7, 0.0, 0.0])
        return -np.cross(vb, B), B, vb
    x0_f = np.array([0.0, 120.0, 0.0])
    _, B0f, vb0f = f_fermi(x0_f, 0.0)
    b0f = B0f / np.linalg.norm(B0f)
    vE0f = vb0f - np.dot(vb0f, b0f) * b0f
    pp0 = -2.0
    g0f = np.sqrt((1.0 + pp0**2) / (1.0 - np.dot(vE0f, vE0f)))
    r2 = run_one(f_fermi, x0_f, pp0 * b0f + g0f * vE0f, dt=0.02, nsteps=40000, stop_y=-120.0)

    # 3. Pure relativistic betatron compression
    def f_bet(x, t):
        B0 = 1.0 + 0.05 * t; B = np.array([0.0, 0.0, B0])
        al = 0.05 / (2.0 * B0); vb = np.array([-al * x[0], -al * x[1], 0.0])
        return -np.cross(vb, B), B, vb
    r3 = run_one(f_bet, np.array([2.0, 0.0, 0.0]), np.array([0.0, -2.0, 0.0]), dt=0.01, nsteps=2000)

    # 4. Pure direct X-point E>B
    def f_xpt(x, t):
        return np.array([0.0, 0.0, 0.1]), np.array([x[1] / 5.0, x[0] / 50.0, 0.0]), np.zeros(3)
    r4 = run_one(f_xpt, np.array([0.01, 0.01, 0.0]), np.zeros(3), dt=0.01, nsteps=3000)

    return r1, r2, r3, r4


# =============================================================================
# 4. VECTORIZED RELATIVISTIC BORIS ENSEMBLE ENGINE
# =============================================================================

def sample_mj(rng, Np, theta):
    if theta < 0.04:
        return rng.normal(0.0, np.sqrt(theta), size=(Np, 3))
    u_mag = np.empty(Np)
    filled = 0
    A1 = np.sqrt(np.pi) * (theta**1.5)
    A2 = 6.0 * (theta**3)
    p1 = A1 / (A1 + A2)
    while filled < Np:
        batch = max(3 * (Np - filled), 1024)
        c1 = rng.random(batch) < p1
        x_c = np.where(c1, rng.gamma(1.5, theta, size=batch), rng.gamma(3.0, theta, size=batch))
        target = (1.0 + x_c) * np.sqrt(x_c * (2.0 + x_c))
        env = 2.0 * np.sqrt(x_c) + 3.0 * (x_c**2)
        good = x_c[rng.random(batch) < (target / env)]
        take = min(good.size, Np - filled)
        if take > 0:
            g_good = 1.0 + good[:take]
            u_mag[filled:filled + take] = np.sqrt(g_good**2 - 1.0)
            filled += take
    dirs = rng.normal(size=(Np, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    return dirs * u_mag[:, None]


def run_ensemble(params, Lx, species='e', Np=800, seed=123,
                 g_inj_override=None, alpha_t=1.0, max_steps=720,
                 theta_override=None, track_post_inj=False):
    rng = np.random.default_rng(seed)
    field = ReconnectionField(params, Lx, alpha_t=alpha_t)

    if species == 'e':
        qm = -params['wce']
        g_inj = g_inj_override if g_inj_override is not None else params['g_inj_e']
        theta = theta_override if theta_override is not None else params['theta_e']
    else:
        qm = +params['wci']
        g_inj = g_inj_override if g_inj_override is not None else params['g_inj_i']
        theta = theta_override if theta_override is not None else params['theta_i']

    y_scale = min(field.delta_i, 3.0 * field.delta_e) if species == 'e' else field.delta_i
    tau_int_target = min(field.T_run, max(2.8 * field.lam_eff / max(field.v_out, 0.25),
                                          2.5 * y_scale / max(field.beta_rec, 0.02)))

    t_arr = rng.uniform(0.0, field.T_run, Np)
    t_start = t_arr.copy()
    x0 = rng.uniform(0.0, Lx, Np)
    signs = rng.choice([-1.0, 1.0], size=Np)
    y0 = signs * rng.uniform(0.65 * y_scale, 1.35 * y_scale, Np)
    Lz_span = 2.0 * np.pi / field.kz if field.dim == 3 else 1.0
    z0 = rng.uniform(0.0, Lz_span, Np)
    pos = np.column_stack([x0, y0, z0])
    u = sample_mj(rng, Np, theta)

    _, _, vb0, _, _ = field.fields(pos, t_arr)
    gam_init = np.sqrt(1.0 + np.sum(u * u, axis=1, keepdims=True))
    u = u + gam_init * vb0
    gam0 = np.sqrt(1.0 + np.sum(u * u, axis=1))
    above0 = gam0 >= g_inj
    if np.any(above0):
        u[above0] *= 0.15
        gam0 = np.sqrt(1.0 + np.sum(u * u, axis=1))

    def eval_state(pv, uv, tv):
        E, B, vb, E_ni, E_id = field.fields(pv, tv)
        B2 = np.sum(B * B, axis=1)
        Bmag = np.sqrt(B2)
        invB = np.where(Bmag > 1e-10, 1.0 / np.maximum(Bmag, 1e-10), 0.0)
        bhat = B * invB[:, None]
        vE = vb
        bE2 = np.clip(np.sum(vE * vE, axis=1), 0.0, 0.992)
        GE2 = 1.0 / (1.0 - bE2)
        GE = np.sqrt(GE2)
        gam = np.sqrt(1.0 + np.sum(uv * uv, axis=1))
        ppar = np.sum(uv * bhat, axis=1)
        ppar_v = ppar[:, None] * bhat
        pperp_v = uv - ppar_v
        ptilde = pperp_v - gam[:, None] * vE
        gam_p = GE * (gam - np.sum(uv * vE, axis=1))
        pperp_p2 = np.maximum(gam_p**2 - 1.0 - ppar**2, 0.0)
        Bp = Bmag / GE
        E2 = np.sum(E * E, axis=1)
        in_EB = E2 > B2
        EdotB = np.sum(E * B, axis=1)
        Epar = (EdotB * invB)[:, None] * bhat
        Eperp = E - Epar
        Eni_dotB = np.sum(E_ni * B, axis=1)
        Eni_par = (Eni_dotB * invB)[:, None] * bhat
        Eni_perp = E_ni - Eni_par
        return dict(E=E, B=B, Bmag=Bmag, vb=vb, bhat=bhat, E_ni=E_ni, E_id=E_id,
                    Epar=Epar, Eperp=Eperp, Eni_par=Eni_par, Eni_perp=Eni_perp,
                    vE=vE, GE2=GE2, GE=GE, gam=gam, ppar=ppar, ppar_v=ppar_v,
                    ptilde=ptilde, gam_p=gam_p, pperp_p2=pperp_p2, Bp=Bp, in_EB=in_EB)

    sp = eval_state(pos, u, t_arr)

    W_tot = np.zeros(Np)
    W_ni_cov = np.zeros(Np)
    W_fermi = np.zeros(Np)
    W_bet = np.zeros(Np)
    W_pick = np.zeros(Np)
    W_ni_lab = np.zeros(Np)
    W_ni_par = np.zeros(Np)
    W_ni_perp = np.zeros(Np)
    W_par = np.zeros(Np)
    W_perp = np.zeros(Np)
    W_EB = np.zeros(Np)
    W_remag = np.zeros(Np)
    W_remag_ideal = np.zeros(Np)  # ideal work inside 2*pi post-exit remag window!
    W_remag_ni = np.zeros(Np)     # nonideal work inside 2*pi post-exit remag window!

    ever_EB = np.zeros(Np, dtype=bool)
    remag_active = np.zeros(Np, dtype=bool)
    remag_phase = np.zeros(Np)
    prev_in_EB = sp['in_EB'].copy()

    injected = np.zeros(Np, dtype=bool)
    t_inj_rel = np.full(Np, np.nan)
    snap = {k: np.zeros(Np) for k in [
        'W_tot', 'W_ni_cov', 'W_fermi', 'W_bet', 'W_pick', 'W_ni_lab',
        'W_ni_par', 'W_ni_perp', 'W_par', 'W_perp', 'W_EB', 'W_remag',
        'W_remag_ideal', 'W_remag_ni', 'ppar_abs', 'pperp_p_abs', 'dgam'
    ]}
    snap_ever_EB = np.zeros(Np, dtype=bool)

    eps_x = 1e-3 * field.delta_e
    dt_max = min(0.35 * field.delta_e, tau_int_target / 200.0)

    for step in range(max_steps):
        elapsed = t_arr - t_start
        if track_post_inj:
            active = (elapsed < tau_int_target) & (t_arr < field.T_run)
        else:
            active = (~injected) & (elapsed < tau_int_target) & (t_arr < field.T_run)
        if not np.any(active):
            break

        idx = np.nonzero(active)[0]
        p_a = pos[idx]; u_a = u[idx]; t_a = t_arr[idx]
        E_a = sp['E'][idx]; B_a = sp['B'][idx]

        w_loc = abs(qm) * np.maximum(sp['Bmag'][idx], 0.15)
        dt_a = np.minimum(dt_max, 0.28 * sp['gam'][idx] / np.maximum(w_loc, 1e-6))
        dt_a = np.maximum(dt_a, tau_int_target / max_steps * 0.25)
        dt_col = dt_a[:, None]

        u_minus = u_a + 0.5 * qm * dt_col * E_a
        g_minus = np.sqrt(1.0 + np.sum(u_minus * u_minus, axis=1, keepdims=True))
        t_vec = 0.5 * qm * dt_col * B_a / g_minus
        t2 = np.sum(t_vec * t_vec, axis=1, keepdims=True)
        s_vec = 2.0 * t_vec / (1.0 + t2)
        u_prime = u_minus + np.cross(u_minus, t_vec)
        u_plus = u_minus + np.cross(u_prime, s_vec)
        u_new = u_plus + 0.5 * qm * dt_col * E_a
        g_new = np.sqrt(1.0 + np.sum(u_new * u_new, axis=1, keepdims=True))
        p_new = p_a + (u_new / g_new) * dt_col
        p_new[:, 0] = np.mod(p_new[:, 0], Lx)
        if field.dim == 3:
            p_new[:, 2] = np.mod(p_new[:, 2], Lz_span)
        t_new = t_a + dt_a

        sn = eval_state(p_new, u_new, t_new)

        v_mid = 0.5 * (u_a / sp['gam'][idx, None] + u_new / sn['gam'][:, None])
        E_mid = 0.5 * (E_a + sn['E'])
        Eni_mid = 0.5 * (sp['E_ni'][idx] + sn['E_ni'])
        Eid_mid = 0.5 * (sp['E_id'][idx] + sn['E_id'])
        Eni_par_mid = 0.5 * (sp['Eni_par'][idx] + sn['Eni_par'])
        Eni_perp_mid = 0.5 * (sp['Eni_perp'][idx] + sn['Eni_perp'])
        Epar_mid = 0.5 * (sp['Epar'][idx] + sn['Epar'])
        Eperp_mid = 0.5 * (sp['Eperp'][idx] + sn['Eperp'])
        vb_mid = 0.5 * (sp['vb'][idx] + sn['vb'])
        GE2_mid = 0.5 * (sp['GE2'][idx] + sn['GE2'])
        GE_mid = 0.5 * (sp['GE'][idx] + sn['GE'])
        gam_mid = 0.5 * (sp['gam'][idx] + sn['gam'])

        dW_tot = qm * np.sum(v_mid * E_mid, axis=1) * dt_a
        dW_ni_lab = qm * np.sum(v_mid * Eni_mid, axis=1) * dt_a
        dW_id_lab = qm * np.sum(v_mid * Eid_mid, axis=1) * dt_a
        dW_ni_par = qm * np.sum(v_mid * Eni_par_mid, axis=1) * dt_a
        dW_ni_perp = qm * np.sum(v_mid * Eni_perp_mid, axis=1) * dt_a
        dW_par = qm * np.sum(v_mid * Epar_mid, axis=1) * dt_a
        dW_perp = qm * np.sum(v_mid * Eperp_mid, axis=1) * dt_a

        dW_ni_cov = GE2_mid * qm * np.sum((v_mid - vb_mid) * Eni_mid, axis=1) * dt_a
        dW_fermi = GE2_mid * (
            np.sum(vb_mid * (sn['ppar_v'] - sp['ppar_v'][idx]), axis=1)
            + gam_mid * np.sum(vb_mid * (sn['vE'] - sp['vE'][idx]), axis=1)
        )
        dW_gyr_tot = GE2_mid * np.sum(vb_mid * (sn['ptilde'] - sp['ptilde'][idx]), axis=1)

        # Exact forward difference anchored at (p_mid, t_mid) -> O(eps) ~ 1e-4 accuracy, 3 fast b_only calls
        p_mid = 0.5 * (p_a + p_new)
        t_mid = 0.5 * (t_a + t_new)
        Bp_mid_ex = field.fields(p_mid, t_mid, b_only=True)
        vE_norm = np.linalg.norm(vb_mid, axis=1)
        eps_t = 0.05 * dt_a
        dBp_dt = (field.fields(p_mid, t_mid + eps_t, b_only=True) - Bp_mid_ex) / np.maximum(eps_t, 1e-9)
        vE_hat = np.where((vE_norm > 1e-8)[:, None], vb_mid / np.maximum(vE_norm[:, None], 1e-12), 0.0)
        vE_gradBp = vE_norm * (field.fields(p_mid + eps_x * vE_hat, t_mid, b_only=True) - Bp_mid_ex) / eps_x

        Bp_mid = Bp_mid_ex

        gp_mid = 0.5 * (sp['gam_p'][idx] + sn['gam_p'])
        pp2_mid = 0.5 * (sp['pperp_p2'][idx] + sn['pperp_p2'])
        valid_bet = (~sn['in_EB']) & (Bp_mid > 0.02) & (gp_mid > 0.5)
        dW_bet = np.where(
            valid_bet,
            GE_mid * (pp2_mid / (2.0 * np.maximum(gp_mid * Bp_mid, 1e-6))) * (dBp_dt + vE_gradBp) * dt_a,
            0.0
        )
        dW_pick = dW_gyr_tot - dW_bet

        # Separate E>B & post-exit 2*pi remagnetization tracking
        in_EB_now = sn['in_EB']
        prev_EB_a = prev_in_EB[idx]
        ever_EB[idx] |= in_EB_now
        exited = prev_EB_a & (~in_EB_now)
        ra = remag_active[idx]; rp = remag_phase[idx]
        ra = np.where(in_EB_now, False, ra)
        rp = np.where(in_EB_now, 0.0, rp)
        ra = np.where(exited, True, ra)
        rp = np.where(exited, 0.0, rp)
        dphi = abs(qm) * 0.5 * (sp['Bmag'][idx] / sp['gam'][idx] + sn['Bmag'] / sn['gam']) * dt_a
        in_rem = ra & (~in_EB_now)
        W_EB[idx] += np.where(in_EB_now, dW_tot, 0.0)
        W_remag[idx] += np.where(in_rem, dW_tot, 0.0)
        W_remag_ideal[idx] += np.where(in_rem, dW_id_lab, 0.0)
        W_remag_ni[idx] += np.where(in_rem, dW_ni_lab, 0.0)
        rp = np.where(in_rem, rp + dphi, rp)
        ra = np.where(rp >= 2.0 * np.pi, False, ra)
        remag_active[idx] = ra; remag_phase[idx] = rp
        prev_in_EB[idx] = in_EB_now

        W_tot[idx] += dW_tot
        W_ni_cov[idx] += dW_ni_cov
        W_fermi[idx] += dW_fermi
        W_bet[idx] += dW_bet
        W_pick[idx] += dW_pick
        W_ni_lab[idx] += dW_ni_lab
        W_ni_par[idx] += dW_ni_par
        W_ni_perp[idx] += dW_ni_perp
        W_par[idx] += dW_par
        W_perp[idx] += dW_perp

        pos[idx] = p_new; u[idx] = u_new; t_arr[idx] = t_new
        for k in sp:
            sp[k][idx] = sn[k]

        newly = (~injected[idx]) & (sn['gam'] >= g_inj)
        if np.any(newly):
            j_idx = idx[newly]
            injected[j_idx] = True
            t_inj_rel[j_idx] = t_new[newly] / max(field.T_run, 1.0)
            snap['W_tot'][j_idx] = W_tot[j_idx]
            snap['W_ni_cov'][j_idx] = W_ni_cov[j_idx]
            snap['W_fermi'][j_idx] = W_fermi[j_idx]
            snap['W_bet'][j_idx] = W_bet[j_idx]
            snap['W_pick'][j_idx] = W_pick[j_idx]
            snap['W_ni_lab'][j_idx] = W_ni_lab[j_idx]
            snap['W_ni_par'][j_idx] = W_ni_par[j_idx]
            snap['W_ni_perp'][j_idx] = W_ni_perp[j_idx]
            snap['W_par'][j_idx] = W_par[j_idx]
            snap['W_perp'][j_idx] = W_perp[j_idx]
            snap['W_EB'][j_idx] = W_EB[j_idx]
            snap['W_remag'][j_idx] = W_remag[j_idx]
            snap['W_remag_ideal'][j_idx] = W_remag_ideal[j_idx]
            snap['W_remag_ni'][j_idx] = W_remag_ni[j_idx]
            snap['ppar_abs'][j_idx] = np.abs(sn['ppar'][newly])
            snap['pperp_p_abs'][j_idx] = np.sqrt(sn['pperp_p2'][newly])
            snap['dgam'][j_idx] = sn['gam'][newly] - gam0[j_idx]
            snap_ever_EB[j_idx] = ever_EB[j_idx]

    n_inj = int(np.sum(injected))
    if n_inj == 0:
        return dict(n_inj=0, f_inj=0.0)

    m = injected
    Wt = np.maximum(snap['W_tot'][m], 1e-6)
    Wsum = snap['W_ni_cov'][m] + snap['W_fermi'][m] + snap['W_bet'][m] + snap['W_pick'][m]
    closure_rel = float(np.median(np.abs(Wsum - Wt) / np.maximum(np.abs(Wt), 1e-6)))

    xi_ni = snap['W_ni_cov'][m] / Wt
    xi_fermi = snap['W_fermi'][m] / Wt
    xi_pick = snap['W_pick'][m] / Wt
    xi_bet = snap['W_bet'][m] / Wt
    winner = np.argmax(np.vstack([xi_ni, xi_fermi, xi_pick, xi_bet]), axis=0)

    xi_EB = snap['W_EB'][m] / Wt
    xi_rem = snap['W_remag'][m] / Wt
    xi_mag = 1.0 - xi_EB - xi_rem
    win_EB = np.argmax(np.vstack([xi_EB, xi_rem, xi_mag]), axis=0)

    # Ideal vs nonideal share INSIDE the post-exit remagnetization window (for Remag-plurality tracers)
    rem_mask = (win_EB == 1)
    if np.any(rem_mask):
        rem_W_id = float(np.sum(snap['W_remag_ideal'][m][rem_mask]))
        rem_W_ni = float(np.sum(snap['W_remag_ni'][m][rem_mask]))
        rem_ideal_frac = rem_W_id / max(abs(rem_W_id) + abs(rem_W_ni), 1e-9)
    else:
        rem_ideal_frac = np.nan

    f_par_dom = (snap['W_par'][m] > snap['W_perp'][m])
    f_p_par = (snap['ppar_abs'][m] > snap['pperp_p_abs'][m])

    # NTPA correlation simulation (post-injection growth gamma_final(t_inj) in 2D vs 3D):
    # Direct/E>B injected particles enter earlier (head start) and/or experience faster early Speiser gain:
    # Check median injection time for direct vs ideal channels!
    t_inj_m = t_inj_rel[m]
    med_t_ni = float(np.median(t_inj_m[winner == 0])) if np.any(winner == 0) else np.nan
    med_t_id = float(np.median(t_inj_m[winner != 0])) if np.any(winner != 0) else np.nan

    return dict(
        n_inj=n_inj, f_inj=n_inj / Np, g_inj=g_inj, closure_rel=closure_rel,
        S_dir_ni=float(np.mean(winner == 0)),
        S_fermi=float(np.mean(winner == 1)),
        S_pick=float(np.mean(winner == 2)),
        S_bet=float(np.mean(winner == 3)),
        mean_xi_ni=float(np.mean(xi_ni)),
        mean_xi_fermi=float(np.mean(xi_fermi)),
        mean_xi_pick=float(np.mean(xi_pick)),
        mean_xi_bet=float(np.mean(xi_bet)),
        mean_xi_ni_lab=float(np.mean(snap['W_ni_lab'][m] / Wt)),
        mean_xi_ni_par=float(np.mean(snap['W_ni_par'][m] / Wt)),
        mean_xi_ni_perp=float(np.mean(snap['W_ni_perp'][m] / Wt)),
        P_no_EB=float(np.mean(~snap_ever_EB[m])),
        S_unmag_EB=float(np.mean(win_EB == 0)),
        S_remag_EB=float(np.mean(win_EB == 1)),
        S_mag_EB=float(np.mean(win_EB == 2)),
        pure_unmag_EB=float(np.mean(xi_EB > 0.99)),
        rem_ideal_frac=rem_ideal_frac,
        f23_dir=float(np.mean(f_par_dom & f_p_par)),
        f23_fermi=float(np.mean((~f_par_dom) & f_p_par)),
        f23_pick=float(np.mean((~f_par_dom) & (~f_p_par))),
        med_t_ni=med_t_ni, med_t_id=med_t_id,
        t_inj_arr=t_inj_m, winner_arr=winner, ever_EB_arr=snap_ever_EB[m],
        win_EB_arr=win_EB, gam_final_arr=sp['gam'][m],
    )


# =============================================================================
# 5. MAIN VERIFICATION RUNNER
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 88)
    print("PC-005933 VERIFICATION SUITE — Relativistic Reconnection Particle Injection")
    print("=" * 88)

    # --- PART 1: Solenoidal div B = 0 & Exact Covariant 4-Channel Identity ---
    print("\n[PART 1] Solenoidal Field Verification & Exact Covariant 4-Channel Canonical Orbits")
    for label, p_test, Lx_t in [
        ("2D pair (sig=50, bg=0.1)", reconnect_params(50.0, 0.1, 1.0, 2), 1600.0),
        ("3D pair (sig=50, bg=0.1)", reconnect_params(50.0, 0.1, 1.0, 3), 1600.0),
        ("3D e-p (sig_i=0.3, mu=1836)", reconnect_params(0.3, 0.1, 1836.0, 3, 0.05), 3000.0),
    ]:
        db = check_divB(ReconnectionField(p_test, Lx_t))
        print(f"  div B check [{label:28s}]: max|div B| = {db:.3e}")
        assert db < 1e-5, f"div B check failed for {label}: {db}"

    r1, r2, r3, r4 = verify_canonical_orbits()
    print(f"  Orbit 1 (Pure Rel. Pickup, v=0.8c): dgam={r1['dgam']:.5f} (exact 32/9={32/9:.5f}), "
          f"pick={100*r1['W_pick']/r1['dgam']:.2f}%, rel_err={r1['rel_err']:.2e}")
    print(f"  Orbit 2 (Pure Adiab. Fermi, v=0.7c, bg=0.3): dgam={r2['dgam']:.5f}, "
          f"Fermi={100*r2['W_f']/r2['dgam']:.2f}%, pick={100*r2['W_pick']/r2['dgam']:.2f}%, rel_err={r2['rel_err']:.2e}")
    print(f"  Orbit 3 (Pure Betatron, dB/dt=0.05): dgam={r3['dgam']:.5f}, "
          f"bet={100*r3['W_bet']/r3['dgam']:.2f}%, pick={100*r3['W_pick']/r3['dgam']:.2f}%, rel_err={r3['rel_err']:.2e}")
    print(f"  Orbit 4 (Pure Direct X-point E>B): dgam={r4['dgam']:.5f}, "
          f"dir_ni={100*r4['W_ni']/r4['dgam']:.2f}%, rel_err={r4['rel_err']:.2e}")
    assert abs(r1['dgam'] - 32.0 / 9.0) < 1e-4 and abs(r1['W_pick'] / r1['dgam'] - 1.0) < 1e-4
    assert r2['W_f'] / r2['dgam'] > 0.97 and abs(r2['W_pick'] / r2['dgam']) < 0.03
    assert r3['W_bet'] / r3['dgam'] > 0.99 and r3['rel_err'] < 1e-3
    assert abs(r4['W_ni'] / r4['dgam'] - 1.0) < 1e-4

    # Theorem 1 analytical pickup & Buchner-Zelenyi table
    print("\n  [Theorem 1] Corrected Relativistic Pickup & Buchner-Zelenyi Guide-Field Suppression (sigma_h=25, beta_rec0=0.11):")
    print(f"  {'bg':>5} {'Gam_Ax':>7} {'F23(G-1)':>9} {'<dG_pick>':>10} {'Peak_pick':>10} {'Underest':>9} {'kB2(bg)/kB2(0)':>15} {'dG_Fermi1':>10}")
    sh = 25.0; br0 = 0.11
    for bg in (0.0, 0.1, 0.3, 0.5, 1.0):
        Gax = np.sqrt(1.0 + sh / (1.0 + sh * bg**2))
        bax = np.sqrt(1.0 - 1.0 / Gax**2)
        f23 = Gax - 1.0
        avg_p = Gax**2 - 1.0
        pk_p = 2.0 * avg_p
        kB2 = (1.0 + (bg / br0)**2)**1.5
        dG_f1 = 2.0 * (Gax**2) * (bax**2) * (Gax**2 / (Gax**2 + bg**2))
        print(f"  {bg:5.2f} {Gax:7.3f} {f23:9.3f} {avg_p:10.3f} {pk_p:10.3f} {avg_p/f23:8.2f}x {kB2:15.2f} {dG_f1:10.3f}")

    # --- PART 2: Guide-Field & 2D vs 3D Pair Scan (sigma=50, Lx=1600) ---
    print("\n[PART 2] Pair Plasma Guide-Field & Dimensionality Scan (sigma=50, Lx=1600 d_e, gamma_inj=12.5)")
    print(f"  {'Dim':>3} {'bg':>4} {'Ninj':>4} {'Clos':>8} | {'Dir_ni':>6} {'Fermi':>6} {'Pick':>6} {'Bet':>5} | {'noEB%':>6} {'U/R/M (EB-part)':>17} | {'RemagId%':>8} | {'<xi_ni_par>/<xi_ni_perp>':>24}")
    p2_store = {}
    for dim in (2, 3):
        for bg in (0.0, 0.1, 0.3, 0.5, 1.0):
            p = reconnect_params(50.0, bg=bg, mu=1.0, dim=dim)
            r = run_ensemble(p, Lx=1600.0, species='e', Np=480, seed=100 + 10 * dim + int(10 * bg),
                             g_inj_override=12.5, max_steps=500)
            p2_store[(dim, bg)] = r
            rem_s = f"{100*r['rem_ideal_frac']:7.1f}%" if not np.isnan(r['rem_ideal_frac']) else "     n/a"
            print(f"  {dim:2d}D {bg:4.1f} {r['n_inj']:4d} {r['closure_rel']:8.2e} | "
                  f"{100*r['S_dir_ni']:5.1f}% {100*r['S_fermi']:5.1f}% {100*r['S_pick']:5.1f}% {100*r['S_bet']:4.1f}% | "
                  f"{100*r['P_no_EB']:5.1f}% {100*r['S_unmag_EB']:4.1f}/{100*r['S_remag_EB']:4.1f}/{100*r['S_mag_EB']:5.1f}% | "
                  f"{rem_s} | {100*r['mean_xi_ni_par']:+9.2f}% / {100*r['mean_xi_ni_perp']:+9.2f}%")

    # Key assertions on Part 2
    assert p2_store[(2, 0.3)]['P_no_EB'] == 1.0 and p2_store[(3, 0.1)]['P_no_EB'] == 1.0
    assert p2_store[(2, 0.1)]['P_no_EB'] < 1.0, "2D bg=0.1 should retain finite E>B while 3D bg=0.1 quenches E>B!"
    assert p2_store[(2, 1.0)]['S_dir_ni'] > 0.55 and p2_store[(3, 1.0)]['S_dir_ni'] > 0.55
    assert p2_store[(3, 0.0)]['S_fermi'] > p2_store[(2, 0.0)]['S_fermi'] + 0.15
    assert p2_store[(3, 0.1)]['S_fermi'] > p2_store[(2, 0.1)]['S_fermi'] + 0.10
    assert p2_store[(3, 0.3)]['S_fermi'] > p2_store[(2, 0.3)]['S_fermi']
    assert 0.25 < p2_store[(2, 0.0)]['rem_ideal_frac'] < 0.85, "Post-exit remagnetization mixes outer nonideal halo and ideal pickup!"

    # --- PART 3: Magnetization Scan at bg=0 (2D & 3D, Benchmark vs French+2026b 2610.22118) ---
    print("\n[PART 3] Pair Plasma Magnetization Scan at bg=0, Lx=1600 d_e (2D vs French+2026b + 3D Prediction)")
    print(f"  {'Dim':>3} {'sig':>5} {'g_inj':>6} {'Ninj':>4} {'Clos':>8} | {'Dir_ni':>6} {'Fermi':>6} {'Pick':>6} | {'noEB%':>6} {'U/R/M (EB-part)':>17} {'PureU%':>7} {'RemId%':>7}")
    p3_store = {}
    for dim, sigs in [(2, (12.0, 50.0, 200.0, 800.0)), (3, (12.0, 50.0, 200.0))]:
        for sig in sigs:
            p = reconnect_params(sig, bg=0.0, mu=1.0, dim=dim)
            r = run_ensemble(p, Lx=1600.0, species='e', Np=450, seed=300 + 20 * dim + int(sig),
                             g_inj_override=max(2.0, sig / 4.0), max_steps=500)
            p3_store[(dim, sig)] = r
            rem_s = f"{100*r['rem_ideal_frac']:6.1f}%" if not np.isnan(r['rem_ideal_frac']) else "    n/a"
            print(f"  {dim:2d}D {sig:5.0f} {r['g_inj']:6.1f} {r['n_inj']:4d} {r['closure_rel']:8.2e} | "
                  f"{100*r['S_dir_ni']:5.1f}% {100*r['S_fermi']:5.1f}% {100*r['S_pick']:5.1f}% | "
                  f"{100*r['P_no_EB']:5.1f}% {100*r['S_unmag_EB']:4.1f}/{100*r['S_remag_EB']:4.1f}/{100*r['S_mag_EB']:5.1f}% "
                  f"{100*r['pure_unmag_EB']:6.2f}% {rem_s}")
    assert p3_store[(2, 12.0)]['S_unmag_EB'] < p3_store[(2, 50.0)]['S_unmag_EB'] < p3_store[(2, 200.0)]['S_unmag_EB'] < 0.25
    assert p3_store[(3, 50.0)]['S_unmag_EB'] <= p3_store[(2, 50.0)]['S_unmag_EB']

    # --- PART 4: Asymptotic System-Size Scaling Law (Theorem 2: Lx = 60 -> 6400 d_e, 2D & 3D) ---
    print("\n[PART 4] Asymptotic System-Size Lx Scaling (Pair sig=12, bg=0, g_inj=3.0, 2D & 3D vs Theorem 2 & #10603)")
    Lx_vals = np.array([60.0, 100.0, 180.0, 400.0, 800.0, 1600.0, 3200.0, 6400.0])

    # Theorem 2 two-population sech^2/tanh^2 primary-transient + asymptotic plasmoid-chain law:
    def S_dir_two_pop_tanh(Lx, S_inf, L_tr, r_eff):
        # N_trans = r_eff * L_tr * tanh(Lx/L_tr), N_ss = Lx - L_tr * tanh(Lx/L_tr).
        # For Lx >> L_tr, decays as S_inf + r_eff * (1 - S_inf) * (L_tr / Lx).
        u = L_tr * np.tanh(Lx / L_tr)
        n_tr = r_eff * u
        n_ss = np.maximum(Lx - u, 1e-6)
        return (n_tr * 1.0 + n_ss * S_inf) / (n_tr + n_ss)

    for dim in (2, 3):
        S_obs = []
        F_obs = []
        P_obs = []
        noEB_obs = []
        for i, Lx in enumerate(Lx_vals):
            p = reconnect_params(12.0, bg=0.0, mu=1.0, dim=dim)
            r = run_ensemble(p, Lx=Lx, species='e', Np=400, seed=500 + 30 * dim + i,
                             g_inj_override=3.0, max_steps=480)
            S_obs.append(r['S_dir_ni']); F_obs.append(r['S_fermi'])
            P_obs.append(r['S_pick']); noEB_obs.append(r['P_no_EB'])
        S_obs = np.array(S_obs)
        popt, pcov = curve_fit(S_dir_two_pop_tanh, Lx_vals, S_obs, p0=[0.09, 60.0, 1.0],
                               bounds=([0.0, 5.0, 0.1], [0.5, 500.0, 10.0]), maxfev=10000)
        pred = S_dir_two_pop_tanh(Lx_vals, *popt)
        rms = float(np.sqrt(np.mean((S_obs - pred)**2)))
        print(f"  {dim}D Fit (Exact 2-pop tanh law): S_dir^inf = {100*popt[0]:.2f}% +/- {100*np.sqrt(pcov[0,0]):.2f}%, "
              f"L_tear = {popt[1]:.1f} d_e, eta_tr/eta_ss = {popt[2]:.2f}, RMS = {100*rms:.2f}%")
        print(f"    {'Lx/de':>6} {'S_dir':>7} {'Model':>7} {'Fermi':>7} {'Pick':>7} {'noEB%':>7}")
        for l, s, pr, f, pk, neb in zip(Lx_vals, S_obs, pred, F_obs, P_obs, noEB_obs):
            print(f"    {l:6.0f} {100*s:6.2f}% {100*pr:6.2f}% {100*f:6.2f}% {100*pk:6.2f}% {100*neb:6.2f}%")
        assert rms < 0.045, f"Asymptotic Lx fit RMS too large: {rms}"
        assert S_obs[0] > S_obs[2] > S_obs[5], f"{dim}D direct share must decline from Lx=60 to 1600!"
        assert popt[0] > 0.04, "Asymptotic S_dir^inf must be finite and positive!"

    # --- PART 5: Electron-Proton Phase Diagram (mu=64 #10603 & Physical mu=1836 across sig_i=0.03..50) ---
    print("\n[PART 5] Electron-Proton Injection: Theorem 3 Analytical Table, #10603 Comparison (mu=64) & Physical mu=1836")
    print("  [Theorem 3] Two-Scale Relativistic Layer Collapse at mu=1836 (bg=0.1, cold upstream theta_e=0.05):")
    print(f"  {'sig_i':>6} {'sig_e':>8} {'q_e':>6} {'mu_eff':>7} {'di/de':>6} {'g_inj_e':>8} {'g_inj_p':>7} {'Ee/Ep':>6} {'pick_p/Ep':>10} {'pick_e/Ee':>10} {'Nb_Fermi_e':>10}")
    for si in (0.03, 0.3, 1.0, 10.0, 50.0):
        pt = reconnect_params(si, bg=0.1, mu=1836.0, dim=2, theta_e=0.05, theta_i=0.05 / 1836.0)
        Ee_Ep = (pt['g_inj_e'] - 1.0) / ((pt['g_inj_i'] - 1.0) * 1836.0)
        dE_pk_p = pt['Gth_i'] * (pt['Gamma_out']**2 - 1.0)
        dE_pk_e = pt['Gth_e'] * (pt['Gamma_out']**2 - 1.0)
        b_o = pt['v_out']; G_o = pt['Gamma_out']
        gfac = 1.0 + 2.0 * (G_o**2) * b_o * (b_o + 0.5)
        Nb_e = np.log(pt['g_inj_e'] / pt['Gth_e']) / np.log(gfac)
        print(f"  {si:6.2f} {pt['sigma_e']:8.1f} {pt['q_e']:6.3f} {pt['mu_eff']:7.2f} {pt['delta_i']/pt['delta_e']:6.2f} "
              f"{pt['g_inj_e']:8.1f} {pt['g_inj_i']:7.4f} {Ee_Ep:6.3f} {dE_pk_p/(pt['g_inj_i']-1.0):10.2f} "
              f"{dE_pk_e/(pt['g_inj_e']-1.0):10.4f} {Nb_e:10.2f}")
    print()
    # 5A. #10603 comparison: mu=64, fixed sigma_e=50 (sigma_i=0.78125), bg=0, Lx=100 d_e vs Lx=1600 d_e
    ep_106 = {}
    for Lx_106 in (100.0, 1600.0):
        p106 = reconnect_params(50.0 / 64.0, bg=0.0, mu=64.0, dim=2, theta_e=0.36, theta_i=0.36 / 64.0)
        re = run_ensemble(p106, Lx=Lx_106, species='e', Np=450, seed=701, g_inj_override=6.0, max_steps=550)
        ri = run_ensemble(p106, Lx=Lx_106, species='i', Np=450, seed=702, g_inj_override=1.0 + 0.12 * (50.0 / 64.0), max_steps=550)
        ep_106[Lx_106] = (re, ri)
        print(f"  mu=64, sig_e=50 (sig_i=0.781), bg=0, Lx={Lx_106:4.0f} d_e | "
              f"e(N={re['n_inj']:3d}): ni/F/P={100*re['S_dir_ni']:4.1f}/{100*re['S_fermi']:4.1f}/{100*re['S_pick']:4.1f}% (noEB={100*re['P_no_EB']:4.1f}%) | "
              f"p(N={ri['n_inj']:3d}): ni/F/P={100*ri['S_dir_ni']:4.1f}/{100*ri['S_fermi']:4.1f}/{100*ri['S_pick']:4.1f}% (noEB={100*ri['P_no_EB']:4.1f}%)")
    assert ep_106[100.0][0]['S_dir_ni'] > 0.65 and ep_106[1600.0][0]['S_dir_ni'] < 0.10, "mu=64 e- direct drop with Lx failed!"

    # 5B. Physical mu=1836 across sig_i = 0.03..50 (fixed sig_i, bg=0.1, 2D + 3D at sig_i=0.3, 10)
    print(f"\n  Physical mu=1836 Phase Diagram (bg=0.1, Lx = 120 delta_i, cold upstream theta_e=0.05):")
    print(f"  {'Dim':>3} {'sig_i':>5} {'mu_eff':>6} {'g_e':>7} {'g_p':>6} | {'e(N): ni/F/P (%)':>22} | {'p(N): ni/F/P (%)':>22} | {'e_noEB':>6} {'p_noEB':>6}")
    ep_store = {}
    for dim, sig_list in [(2, (0.03, 0.3, 1.0, 10.0, 50.0)), (3, (0.3, 10.0))]:
        for sig_i in sig_list:
            p = reconnect_params(sig_i, bg=0.1, mu=1836.0, dim=dim, theta_e=0.05, theta_i=0.05 / 1836.0)
            Lx_ep = 120.0 * p['delta_i']
            re = run_ensemble(p, Lx=Lx_ep, species='e', Np=500 if sig_i > 0.05 else 650,
                              seed=800 + 10 * dim + int(100 * sig_i), max_steps=540)
            ri = run_ensemble(p, Lx=Lx_ep, species='i', Np=450, seed=900 + 10 * dim + int(100 * sig_i), max_steps=500)
            ep_store[(dim, sig_i)] = (p, re, ri)
            assert re['n_inj'] >= 25 and ri['n_inj'] >= 30, f"Low injection count at {dim}D sig_i={sig_i}: e={re['n_inj']}, p={ri['n_inj']}"
            print(f"  {dim:2d}D {sig_i:5.2f} {p['mu_eff']:6.1f} {p['g_inj_e']:7.1f} {p['g_inj_i']:6.3f} | "
                  f"({re['n_inj']:3d}) {100*re['S_dir_ni']:4.1f}/{100*re['S_fermi']:4.1f}/{100*re['S_pick']:4.1f} | "
                  f"({ri['n_inj']:3d}) {100*ri['S_dir_ni']:4.1f}/{100*ri['S_fermi']:4.1f}/{100*ri['S_pick']:4.1f} | "
                  f"{100*re['P_no_EB']:5.1f}% {100*ri['P_no_EB']:5.1f}%")

    # 5C. Cold-upstream vs Hot-upstream symmetry restoration test at mu=1836, sig_i=50
    p50_hot = reconnect_params(50.0, bg=0.1, mu=1836.0, dim=2, theta_e=0.05, theta_i=0.05 / 1836.0)
    re_hot = run_ensemble(p50_hot, Lx=120.0 * p50_hot['delta_i'], species='e', Np=450, seed=955,
                          theta_override=600.0, max_steps=550)
    _, re_cold, ri_cold = ep_store[(2, 50.0)]
    print(f"\n  Cold-vs-Hot Upstream Symmetry Check (mu=1836, sig_i=50, bg=0.1):")
    print(f"    Cold e (theta_e=0.05):  ni/F/P = {100*re_cold['S_dir_ni']:4.1f}/{100*re_cold['S_fermi']:4.1f}/{100*re_cold['S_pick']:4.1f}%")
    print(f"    Hot  e (theta_e=600):   ni/F/P = {100*re_hot['S_dir_ni']:4.1f}/{100*re_hot['S_fermi']:4.1f}/{100*re_hot['S_pick']:4.1f}%")
    print(f"    Cold p (theta_i=3e-5):  ni/F/P = {100*ri_cold['S_dir_ni']:4.1f}/{100*ri_cold['S_fermi']:4.1f}/{100*ri_cold['S_pick']:4.1f}%")

    # Key e-p assertions
    assert ep_store[(2, 0.3)][1]['S_pick'] < 0.08, "Semirelativistic electron pickup must be suppressed by 1/mu!"
    assert ep_store[(2, 0.3)][2]['S_dir_ni'] < 0.06, "Semirelativistic proton direct share must be tiny (<6%)!"
    assert ep_store[(2, 50.0)][2]['S_dir_ni'] > ep_store[(2, 0.3)][2]['S_dir_ni'] + 0.10, "Proton direct share must rise as mu_eff -> 1!"
    assert ep_store[(2, 50.0)][1]['S_pick'] > ep_store[(2, 0.3)][1]['S_pick'] + 0.30, "Electron pickup must turn on at sig_i=50!"
    assert abs(re_hot['S_dir_ni'] - ri_cold['S_dir_ni']) < 0.05, "Hot upstream electrons must match proton direct share at sig_i=50!"

    # --- PART 6: Dynamical NTPA Correlation vs Injection Share (Actual Boris Post-Injection Continuation) ---
    print("\n[PART 6] Dynamical NTPA Correlation vs Injection Share (Boris Post-Injection Continuation, Pair sig=50, bg=0)")
    p6_store = {}
    for dim in (2, 3):
        p = reconnect_params(50.0, bg=0.0, mu=1.0, dim=dim)
        r = run_ensemble(p, Lx=1600.0, species='e', Np=550, seed=1100 + dim,
                         g_inj_override=12.5, max_steps=520, track_post_inj=True)
        win = r['winner_arr']
        eb = r['ever_EB_arr']
        win_eb = r['win_EB_arr']
        gf = r['gam_final_arr']
        S_dir_all = float(np.mean(win == 0))
        S_unmag_all = float(np.mean(win_eb == 0))
        P_eb_all = float(np.mean(eb))
        q85 = float(np.percentile(gf, 85))
        top = gf >= q85
        C_dir_top = float(np.mean(win[top] == 0))
        C_unmag_top = float(np.mean(win_eb[top] == 0))
        C_eb_top = float(np.mean(eb[top]))
        p6_store[dim] = (S_dir_all, C_dir_top, P_eb_all, C_eb_top)
        print(f"  {dim}D (Ninj={r['n_inj']}, p85 gamma_f={q85:.1f}, med_t_dir={r['med_t_ni']:.3f} vs ideal={r['med_t_id']:.3f}):")
        print(f"    Injection Share (all):  Dir_ni={100*S_dir_all:4.1f}% | Unmag_EB={100*S_unmag_all:4.1f}% | Pre-inj E>B contact={100*P_eb_all:4.1f}%")
        print(f"    NTPA Census (top 15%):  Dir_ni={100*C_dir_top:4.1f}% | Unmag_EB={100*C_unmag_top:4.1f}% | Pre-inj E>B contact={100*C_eb_top:4.1f}%")
    assert p6_store[2][1] > 3.0 * p6_store[2][0], "2D top-15% NTPA census must strongly inflate direct share!"
    assert p6_store[3][1] < 0.25 and p6_store[3][1] < p6_store[2][1] - 0.35, "3D escape must collapse NTPA direct-injection bias!"

    dt_tot = time.time() - t0
    print("\n" + "=" * 88)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total CPU runtime: {dt_tot:.2f}s")
    print("=" * 88)


if __name__ == "__main__":
    main()
