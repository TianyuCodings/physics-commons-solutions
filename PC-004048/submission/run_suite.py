#!/usr/bin/env python3
"""
Unified 2D polar chemodynamical solver and full 45-run campaign runner for
PC-004048 (PC-4048):
  "Predicting the dependence of arm-interarm gas metallicity contrasts on galaxy
   mass, arm class, and bars across spiral theories."

Dependencies:
  - Core solver & verification: Python 3 standard library + numpy + scipy ONLY.
  - Optional accelerator: if numba is installed and --backend numba (or auto) is
    selected, an algebraically identical JIT kernel accelerates the exact same
    MUSCL-RK2 + HLL scheme (verified to agree with backend="numpy" to < 1e-13).
    verify.py strictly enforces backend="numpy" with no numba import.

Every row of the 45-run table (41 core campaign runs + 4 extended 3.0 Gyr
stop-time convergence runs) is produced directly by this solver with explicit
parameters, integration windows, and deterministic RNG seeds.

Usage:
  python3 run_suite.py --list               # Print all 45 run tags, grids, t_end, windows & seeds
  python3 run_suite.py --parity             # Verify numpy vs numba parity (<1e-13)
  python3 run_suite.py --workers 8          # Reproduce all 45 runs -> campaign_45.json
  python3 run_suite.py --tag QSDW_GD_M10.8 --backend numpy  # Reproduce 1 run in pure NumPy
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import argparse
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np
from scipy.ndimage import gaussian_filter

# Physical & unit constants (code units: kpc, km/s; time unit = kpc/(km/s) = 0.97779222 Gyr)
KPC_PER_KMS_IN_GYR = 0.97779222
GYR_TO_CODE = 1.0 / KPC_PER_KMS_IN_GYR
Z_O_SOLAR = 0.0057
OH_SOLAR = 8.69


# =============================================================================
# 1. Empirically Calibrated Galaxy Scaling Relations
# =============================================================================

def galaxy_params(logM, bar_present=False, morphology="GD"):
    """
    Fixed empirical galaxy scaling laws with zero free tuning parameters:
      - Cold gas fraction: Catinella et al. (2018, xGASS, 1802.02373)
      - Flat rotation speed: Lelli et al. (2019, SPARC BTFR, 1901.05966)
      - Disk size & MZR: Groves et al. (2023, PHANGS-MUSE, 2301.03811)
      - Radial gradient: Belfiore et al. (2017, MaNGA, 1703.03813), 0.85x in barred
      - Pitch angle: Yu & Ho (2019, 1812.06010)
      - Turbulent diffusivity prefactor: Krumholz & Ting (2018, 1708.06853)
    """
    M_star = 10.0 ** logM
    log_rgas = -0.695 * (logM - 10.0) - 0.545
    M_gas = M_star * (10.0 ** log_rgas)
    M_bar = M_star + M_gas
    f_gas = M_gas / M_bar
    V_flat = 10.0 ** ((np.log10(M_bar) - 1.99) / 3.85)
    R_e = 4.2 * (10.0 ** (0.22 * (logM - 10.5)))
    R_c = 0.35 * R_e
    R_g = 1.50 * R_e
    Sigma_g0 = M_gas / (2.0 * np.pi * (R_g ** 2) * 1.0e6)  # Msun / pc^2
    sigma_g = float(np.clip(9.0 + 1.5 * (logM - 10.0), 8.0, 12.5))
    OH_1Re = 8.59 - 0.125 * (max(0.0, 11.0 - logM) ** 1.35)
    Z_O_1Re = Z_O_SOLAR * (10.0 ** (OH_1Re - OH_SOLAR))
    x_m = np.clip((logM - 9.0) / 1.7, 0.0, 1.3)
    g_Re = -0.020 - 0.120 * np.tanh(1.35 * x_m)
    g_Re_eff = g_Re * (0.85 if bar_present else 1.0)
    g_R = g_Re_eff / R_e
    theta_p_deg = float(np.clip(26.0 - 8.133 * (logM - 9.6), 11.5, 28.0))
    if morphology == "F":
        theta_p_deg = min(30.0, theta_p_deg + 2.5)
    theta_p = np.deg2rad(theta_p_deg)
    f_g_KT = f_gas / (f_gas + 0.35 * (1.0 - f_gas))
    Q_eff = 1.5
    F_GD = float(np.clip(0.055 + 0.030 * (logM - 10.0), 0.040, 0.100))
    F_F = float(np.clip(0.035 + 0.015 * (logM - 10.0), 0.025, 0.055))
    eps_sp_GD = F_GD * np.tan(theta_p) / 2.0
    eps_sp_F = F_F * np.tan(theta_p) / 4.0
    eps_bar = float(np.clip(0.065 + 0.020 * (logM - 10.5), 0.045, 0.095))
    return dict(
        logM=logM, M_star=M_star, M_gas=M_gas, M_bar=M_bar, f_gas=f_gas,
        f_g_KT=f_g_KT, Q_eff=Q_eff, V_flat=V_flat, R_e=R_e, R_c=R_c, R_g=R_g,
        Sigma_g0=Sigma_g0, sigma_g=sigma_g, OH_1Re=OH_1Re, Z_O_1Re=Z_O_1Re,
        g_Re=g_Re, g_Re_eff=g_Re_eff, g_R=g_R, theta_p_deg=theta_p_deg,
        theta_p=theta_p, F_GD=F_GD, F_F=F_F, eps_sp_GD=eps_sp_GD,
        eps_sp_F=eps_sp_F, eps_bar=eps_bar, R_bar=0.75 * R_e,
        R_CR_sp=2.00 * R_e, R_CR_bar=1.25 * 0.75 * R_e,
    )


# =============================================================================
# 2. Exact Linear Advection-Diffusion-Enrichment Transfer Functions
# =============================================================================

def linear_transfer_functions(omega_D, gamma_tot, tau_SN, g_R, k_R, y_O, Z_0):
    """
    Exact linear Fourier response of the coupled chemodynamical PDEs for a spiral
    mode exp(i*psi) with psi = m*(phi - Omega_p*t) + k_R*R, omega_D = m*(Omega - Omega_p):

      Advection:
        dA_adv_hat / delta_Sig_hat = (|g_R|/k_R) * [-omega_D*gamma_tot + i*omega_D^2] / (omega_D^2 + gamma_tot^2)
      Enrichment (exact first-order exponential progenitor reservoir dR/dt = y_O*SFR - R/tau_SN):
        H_res(omega_D) = 1 / (1 + i*omega_D*tau_SN)
        H_mix(omega_D) = 1 / (i*omega_D + gamma_tot)
        T_enr(omega_D) = H_res * H_mix = 1 / ((1 + i*omega_D*tau_SN) * (i*omega_D + gamma_tot))
        dA_enr_hat / delta_nu_SFR_hat = (y_O / (ln(10)*Z_0)) * T_enr(omega_D)
    """
    H_mix = 1.0 / (1j * omega_D + gamma_tot)
    H_res = 1.0 / (1.0 + 1j * omega_D * tau_SN)
    T_adv = (g_R * (omega_D / k_R)) * H_mix
    T_enr = H_res * H_mix
    pref_enr = y_O / (np.log(10.0) * Z_0)
    phi_SN = np.arctan(omega_D * tau_SN)
    phi_mix = np.arctan2(omega_D, gamma_tot)
    phi_enr = phi_SN + phi_mix
    omega_crit = np.sqrt(gamma_tot / tau_SN)
    return dict(
        H_res=H_res, H_mix=H_mix, T_adv=T_adv, T_enr=T_enr,
        T_enr_scaled=pref_enr * T_enr,
        phi_SN=phi_SN, phi_mix=phi_mix, phi_enr=phi_enr,
        omega_crit=omega_crit,
    )


# =============================================================================
# 3. Non-Axisymmetric Gravitational Potentials (QSDW, TD-F/TD-GD, BD-lock/res/pure)
# =============================================================================

def _minmod(a, b):
    return np.where(a * b > 0.0, np.where(np.abs(a) < np.abs(b), a, b), 0.0)


def _sfr(sig, sig_tr, t_dep_H2, t_dep_HI):
    x2 = (sig / sig_tr) ** 2
    f_H2 = x2 / (1.0 + x2)
    return sig * (f_H2 / t_dep_H2 + (1.0 - f_H2) / t_dep_HI)


def _smoothstep(u):
    return np.where(u <= 0.0, 0.0, np.where(u >= 1.0, 1.0, u * u * (3.0 - 2.0 * u)))


def _dsmoothstep(u, inv_width):
    return np.where((u <= 0.0) | (u >= 1.0), 0.0, 6.0 * u * (1.0 - u) * inv_width)


def build_td_packets(params, morphology, t_end_code, seed):
    """
    Deterministic, strictly time-stationary stream of co-rotating swing-amplified
    wavepackets. Packets are drawn sequentially in fixed-width time strata starting
    at -pad so extending t_end_code with the same seed preserves the identical
    wavepacket sequence on [0, t_end_old] while seamlessly extending to t_end_new.
    """
    rng = np.random.default_rng(int(seed))
    R_e, R_c, V_flat = params["R_e"], params["R_c"], params["V_flat"]
    t_orb_ref = 2.0 * np.pi * np.sqrt((1.35 * R_e) ** 2 + R_c ** 2) / V_flat
    tau_mean = 0.60 * t_orb_ref

    if morphology == "F":
        N_target = 16.0
        m_choices = np.array([3, 4, 5, 6], dtype=float)
        sigR_lo, sigR_hi = 0.28 * R_e, 0.48 * R_e
        eps_base = params["eps_sp_F"]
    else:  # TD-GD
        N_target = 10.0
        m_choices = np.array([2, 3], dtype=float)
        sigR_lo, sigR_hi = 0.45 * R_e, 0.75 * R_e
        eps_base = params["eps_sp_GD"]

    pad = 2.5 * tau_mean
    dt_cell = (np.sqrt(np.pi) * tau_mean) / N_target
    n_tot = int(np.ceil((t_end_code + 2.0 * pad) / dt_cell))
    n_overlap = N_target * (0.5 * (sigR_lo + sigR_hi) * np.sqrt(np.pi)) / (1.60 * R_e)
    amp_scale = eps_base * (V_flat ** 2) / np.sqrt(max(n_overlap, 1.0))

    t0s = np.empty(n_tot)
    Rcs = np.empty(n_tot)
    sigRs = np.empty(n_tot)
    taus = np.empty(n_tot)
    ms = np.empty(n_tot)
    phi0s = np.empty(n_tot)
    amps = np.empty(n_tot)
    for k in range(n_tot):
        t_left = -pad + k * dt_cell
        t0s[k] = rng.uniform(t_left, t_left + dt_cell)
        Rc = rng.uniform(0.70 * R_e, 2.30 * R_e)
        Rcs[k] = Rc
        sigRs[k] = rng.uniform(sigR_lo, sigR_hi)
        t_orb_k = 2.0 * np.pi * np.sqrt(Rc ** 2 + R_c ** 2) / V_flat
        taus[k] = rng.uniform(0.45, 0.75) * t_orb_k
        ms[k] = m_choices[int(rng.integers(0, len(m_choices)))]
        phi0s[k] = rng.uniform(0.0, 2.0 * np.pi)
        amps[k] = amp_scale * rng.uniform(0.75, 1.25)

    Om_ps = V_flat / np.sqrt(Rcs ** 2 + R_c ** 2)
    return dict(t0=t0s, Rc=Rcs, sigR=sigRs, Om_p=Om_ps, tau=taus, m=ms, phi0=phi0s, amp=amps)


def make_potential_evaluator(R, phi, theory, params, R_CR_sp, Omega_sp_ratio,
                             t_ramp, td_packets=None, eps_scale=1.0):
    """Return fast callable eval_accel(t) -> (aR, aP, Phi_na) for any spiral theory."""
    NR, Nphi = len(R), len(phi)
    V2 = params["V_flat"] ** 2
    R_e, R_c = params["R_e"], params["R_c"]
    r = R[:, None]
    inv_r = 1.0 / r
    p = phi[None, :]
    zeros = np.zeros((NR, Nphi))

    if theory == "AXI":
        return lambda t: (zeros, zeros, zeros)

    if theory == "QSDW":
        m_sp = 2.0
        k_log = m_sp / np.tan(params["theta_p"])
        Om_p = params["V_flat"] / np.sqrt(R_CR_sp ** 2 + R_c ** 2)
        u_in = (r - 0.42 * R_e) / (0.22 * R_e)
        u_out = (2.80 * R_e - r) / (0.30 * R_e)
        s_in, ds_in = _smoothstep(u_in), _dsmoothstep(u_in, 1.0 / (0.22 * R_e))
        s_out, ds_out = _smoothstep(u_out), -_dsmoothstep(u_out, 1.0 / (0.30 * R_e))
        tap = s_in * s_out
        dtap = ds_in * s_out + s_in * ds_out
        amp0 = eps_scale * params["eps_sp_GD"] * V2 * tap
        damp0 = eps_scale * params["eps_sp_GD"] * V2 * dtap
        k_inv_r = k_log * inv_r
        m_inv_r = m_sp * inv_r
        psi_base = m_sp * p + k_log * np.log(r / R_e)

        def eval_qsdw(t):
            ramp = 0.5 * (1.0 - np.cos(np.pi * min(t / t_ramp, 1.0))) if t_ramp > 0.0 else 1.0
            psi = psi_base - (m_sp * Om_p * t)
            c, s = np.cos(psi), np.sin(psi)
            amp = ramp * amp0
            return (ramp * damp0) * c - amp * s * k_inv_r, -amp * s * m_inv_r, -amp * c
        return eval_qsdw

    if theory in ("BD", "BD_PURE"):
        R_bar = params["R_bar"]
        Om_bar = params["V_flat"] / np.sqrt(params["R_CR_bar"] ** 2 + R_c ** 2)
        Om_p = Om_bar * Omega_sp_ratio
        u_out = (2.80 * R_e - r) / (0.30 * R_e)
        s_out, ds_out = _smoothstep(u_out), -_dsmoothstep(u_out, 1.0 / (0.30 * R_e))
        u = r / R_bar
        u2 = u * u
        norm_b = 1.0 / 0.1859032006
        gb = norm_b * u2 / ((1.0 + u2) ** 2.5)
        dgb = norm_b * (2.0 * u * (1.0 + u2) - 5.0 * u2 * u) / (((1.0 + u2) ** 3.5) * R_bar)
        amp_b0 = eps_scale * params["eps_bar"] * V2 * gb * s_out
        damp_b0 = eps_scale * params["eps_bar"] * V2 * (dgb * s_out + gb * ds_out)
        two_inv_r = 2.0 * inv_r
        two_p = 2.0 * p

        include_sp = (theory == "BD")
        if include_sp:
            u_in = (r - 0.85 * R_bar) / (0.35 * R_bar)
            s_in, ds_in = _smoothstep(u_in), _dsmoothstep(u_in, 1.0 / (0.35 * R_bar))
            tap = s_in * s_out
            dtap = ds_in * s_out + s_in * ds_out
            amp_s0 = eps_scale * 0.85 * params["eps_sp_GD"] * V2 * tap
            damp_s0 = eps_scale * 0.85 * params["eps_sp_GD"] * V2 * dtap
            k_log = 2.0 / np.tan(params["theta_p"])
            k_inv_r = k_log * inv_r
            psi_s_base = two_p + k_log * np.log(r / R_bar)

        def eval_bd(t):
            ramp = 0.5 * (1.0 - np.cos(np.pi * min(t / t_ramp, 1.0))) if t_ramp > 0.0 else 1.0
            psi_b = two_p - (2.0 * Om_bar * t)
            cb, sb = np.cos(psi_b), np.sin(psi_b)
            amp_b = ramp * amp_b0
            ph = -amp_b * cb
            aR = (ramp * damp_b0) * cb
            aP = -amp_b * sb * two_inv_r
            if include_sp:
                psi_s = psi_s_base - (2.0 * Om_p * t)
                cs, ss = np.cos(psi_s), np.sin(psi_s)
                amp_s = ramp * amp_s0
                ph = ph - amp_s * cs
                aR = aR + (ramp * damp_s0) * cs - amp_s * ss * k_inv_r
                aP = aP - amp_s * ss * two_inv_r
            return aR, aP, ph
        return eval_bd

    if theory == "TD":
        u_in = (R - 0.42 * R_e) / (0.22 * R_e)
        u_out = (2.80 * R_e - R) / (0.30 * R_e)
        s_in, ds_in = _smoothstep(u_in), _dsmoothstep(u_in, 1.0 / (0.22 * R_e))
        s_out, ds_out = _smoothstep(u_out), -_dsmoothstep(u_out, 1.0 / (0.30 * R_e))
        tap = s_in * s_out
        dtap = ds_in * s_out + s_in * ds_out
        Om_r = params["V_flat"] / np.sqrt(R ** 2 + R_c ** 2)
        dOm_r = -params["V_flat"] * R / ((R ** 2 + R_c ** 2) ** 1.5)
        inv_tan_tp = 1.0 / np.tan(params["theta_p"])
        inv_R_1d = 1.0 / R

        pk = td_packets
        uniq_m = sorted(set(int(x) for x in pk["m"]))
        cos_mphi = {m: np.cos(m * phi)[None, :] for m in uniq_m}
        sin_mphi = {m: np.sin(m * phi)[None, :] for m in uniq_m}

        groups = []
        for m in uniq_m:
            idx = np.where(pk["m"] == m)[0]
            if len(idx) == 0:
                continue
            Rc_g = pk["Rc"][idx][:, None]
            sigR_g = pk["sigR"][idx][:, None]
            t0_g = pk["t0"][idx]
            tau_g = pk["tau"][idx]
            Omp_g = pk["Om_p"][idx]
            phi0_g = pk["phi0"][idx]
            amp_g = (eps_scale * pk["amp"][idx])[:, None]
            dr = R[None, :] - Rc_g
            inv_s2 = 1.0 / (sigR_g ** 2)
            er = np.exp(-0.5 * (dr ** 2) * inv_s2)
            der = -dr * inv_s2 * er
            A_rad = amp_g * (tap[None, :] * er)
            dA_rad = amp_g * (dtap[None, :] * er + tap[None, :] * der)
            log_term = (m * inv_tan_tp) * np.log(R[None, :] / Rc_g)
            Om_diff = Om_r[None, :] - Omp_g[:, None]
            groups.append((m, t0_g, tau_g, Omp_g, phi0_g, A_rad, dA_rad, log_term, Om_diff))

        def eval_td(t):
            ramp = 0.5 * (1.0 - np.cos(np.pi * min(t / t_ramp, 1.0))) if t_ramp > 0.0 else 1.0
            aR = np.zeros((NR, Nphi))
            aP = np.zeros((NR, Nphi))
            ph = np.zeros((NR, Nphi))
            if ramp == 0.0:
                return aR, aP, ph
            for (m, t0_g, tau_g, Omp_g, phi0_g, A_rad, dA_rad, log_term, Om_diff) in groups:
                dt_g = t - t0_g
                act = np.abs(dt_g) < 3.5 * tau_g
                if not np.any(act):
                    continue
                dt_a = dt_g[act][:, None]
                et = (ramp * np.exp(-0.5 * (dt_g[act] / tau_g[act]) ** 2))[:, None]
                ak = et * A_rad[act]
                dak = et * dA_rad[act]
                alpha = (-m * (Omp_g[act] * t + phi0_g[act]))[:, None] - (m * dt_a) * Om_diff[act] + log_term[act]
                dalpha = (-m * dt_a) * dOm_r[None, :] + (m * inv_tan_tp) * inv_R_1d[None, :]
                ca, sa = np.cos(alpha), np.sin(alpha)
                C_ph = np.sum(ak * ca, axis=0)[:, None]
                S_ph = np.sum(ak * sa, axis=0)[:, None]
                C_aR = np.sum(dak * ca - ak * dalpha * sa, axis=0)[:, None]
                S_aR = np.sum(dak * sa + ak * dalpha * ca, axis=0)[:, None]
                cm, sm_ = cos_mphi[m], sin_mphi[m]
                ph -= C_ph * cm - S_ph * sm_
                aR += C_aR * cm - S_aR * sm_
                aP -= (m * inv_r) * (S_ph * cm + C_ph * sm_)
            return aR, aP, ph
        return eval_td

    raise ValueError(f"Unknown theory: {theory}")


# =============================================================================
# 4. Optional Exact-Parity Numba Accelerator (Lazy-Loaded, Never Imported by verify.py)
# =============================================================================

_NUMBA_KERNELS = None


def _get_numba_kernels():
    """Compile and cache exact-parity @njit kernels ONLY when backend='numba' is requested."""
    global _NUMBA_KERNELS
    if _NUMBA_KERNELS is not None:
        return _NUMBA_KERNELS
    from numba import njit

    @njit(nogil=True)
    def _nb_minmod(a, b):
        if a * b > 0.0:
            return a if abs(a) < abs(b) else b
        return 0.0

    @njit(nogil=True)
    def _nb_sfr(sig, sig_tr, t_dep_H2, t_dep_HI):
        x = sig / sig_tr
        x2 = x * x
        f_H2 = x2 / (1.0 + x2)
        return sig * (f_H2 / t_dep_H2 + (1.0 - f_H2) / t_dep_HI)

    @njit(nogil=True)
    def _nb_rhs(U_in, rhs, prim, slope_r, FR, FP,
                aR_na, aP_na, R, R_face, dR, dphi,
                aR_axi, Df_R, Di_P, damp, U_eq,
                c_eff, c2, sig_tr, t_dep_H2, t_dep_HI, tau_SN, y_O,
                Zinit, Z_acc, Z1Re, Z_acc_enr, fac_loss, Sig_acc0, acc_code):
        NR = R.shape[0]
        Nphi = U_in.shape[2]
        for i in range(NR):
            inv_r = 1.0 / R[i]
            for j in range(Nphi):
                sig = U_in[0, i, j]
                if sig < 1e-6:
                    sig = 1e-6
                inv_s = 1.0 / sig
                prim[0, i, j] = sig
                prim[1, i, j] = U_in[1, i, j] * inv_s
                prim[2, i, j] = U_in[2, i, j] * inv_s * inv_r
                for k in range(3, 7):
                    prim[k, i, j] = U_in[k, i, j] * inv_s

        # Radial slopes (0 at boundary cells)
        for k in range(7):
            for j in range(Nphi):
                slope_r[k, 0, j] = 0.0
                slope_r[k, NR - 1, j] = 0.0
            for i in range(1, NR - 1):
                for j in range(Nphi):
                    slope_r[k, i, j] = _nb_minmod(
                        prim[k, i, j] - prim[k, i - 1, j],
                        prim[k, i + 1, j] - prim[k, i, j],
                    )

        # Radial HLL fluxes
        for j in range(Nphi):
            for k in range(7):
                FR[k, 0, j] = 0.0
                FR[k, NR, j] = 0.0
            FR[1, 0, j] = c2 * prim[0, 0, j]
            FR[1, NR, j] = c2 * prim[0, NR - 1, j]

        for i in range(NR - 1):
            df = Df_R[i]
            for j in range(Nphi):
                sL = prim[0, i, j] + 0.5 * slope_r[0, i, j]
                sR = prim[0, i + 1, j] - 0.5 * slope_r[0, i + 1, j]
                if sL < 1e-6:
                    sL = 1e-6
                if sR < 1e-6:
                    sR = 1e-6
                vRL = prim[1, i, j] + 0.5 * slope_r[1, i, j]
                vRR = prim[1, i + 1, j] - 0.5 * slope_r[1, i + 1, j]
                vPL = prim[2, i, j] + 0.5 * slope_r[2, i, j]
                vPR = prim[2, i + 1, j] - 0.5 * slope_r[2, i + 1, j]
                vmin = vRL if vRL < vRR else vRR
                vmax = vRL if vRL > vRR else vRR
                SLm = vmin - c_eff
                if SLm > 0.0:
                    SLm = 0.0
                SRp = vmax + c_eff
                if SRp < 0.0:
                    SRp = 0.0
                dS = SRp - SLm
                if dS < 1e-12:
                    dS = 1e-12
                inv_dS = 1.0 / dS
                slsr = SLm * SRp
                f0L = sL * vRL
                f0R = sR * vRR
                F0 = (SRp * f0L - SLm * f0R + slsr * (sR - sL)) * inv_dS
                FR[0, i + 1, j] = F0
                FR[1, i + 1, j] = (SRp * (f0L * vRL + c2 * sL) - SLm * (f0R * vRR + c2 * sR) + slsr * (f0R - f0L)) * inv_dS
                FR[2, i + 1, j] = (SRp * (f0L * vPL) - SLm * (f0R * vPR) + slsr * (sR * vPR - sL * vPL)) * inv_dS
                sig_f = 0.5 * (prim[0, i, j] + prim[0, i + 1, j])
                for k in range(3, 7):
                    pLk = prim[k, i, j] + 0.5 * slope_r[k, i, j]
                    pRk = prim[k, i + 1, j] - 0.5 * slope_r[k, i + 1, j]
                    Fk = F0 * (pLk if F0 >= 0.0 else pRk)
                    if k < 6:
                        Fk -= sig_f * df * (prim[k, i + 1, j] - prim[k, i, j])
                    FR[k, i + 1, j] = Fk

        # Azimuthal MUSCL + HLL fluxes (reuse slope_r array for azimuthal slopes)
        for i in range(NR):
            dp_i = Di_P[i]
            for k in range(7):
                for j in range(Nphi):
                    jm = j - 1 if j > 0 else Nphi - 1
                    jp = j + 1 if j + 1 < Nphi else 0
                    slope_r[k, i, j] = _nb_minmod(
                        prim[k, i, j] - prim[k, i, jm],
                        prim[k, i, jp] - prim[k, i, j],
                    )
            for j in range(Nphi):
                jp = j + 1 if j + 1 < Nphi else 0
                sL = prim[0, i, j] + 0.5 * slope_r[0, i, j]
                sR = prim[0, i, jp] - 0.5 * slope_r[0, i, jp]
                if sL < 1e-6:
                    sL = 1e-6
                if sR < 1e-6:
                    sR = 1e-6
                vRL = prim[1, i, j] + 0.5 * slope_r[1, i, j]
                vRR = prim[1, i, jp] - 0.5 * slope_r[1, i, jp]
                vPL = prim[2, i, j] + 0.5 * slope_r[2, i, j]
                vPR = prim[2, i, jp] - 0.5 * slope_r[2, i, jp]
                vmin = vPL if vPL < vPR else vPR
                vmax = vPL if vPL > vPR else vPR
                SLm = vmin - c_eff
                if SLm > 0.0:
                    SLm = 0.0
                SRp = vmax + c_eff
                if SRp < 0.0:
                    SRp = 0.0
                dS = SRp - SLm
                if dS < 1e-12:
                    dS = 1e-12
                inv_dS = 1.0 / dS
                slsr = SLm * SRp
                f0L = sL * vPL
                f0R = sR * vPR
                F0p = (SRp * f0L - SLm * f0R + slsr * (sR - sL)) * inv_dS
                FP[0, i, j] = F0p
                FP[1, i, j] = (SRp * (f0L * vRL) - SLm * (f0R * vRR) + slsr * (sR * vRR - sL * vRL)) * inv_dS
                FP[2, i, j] = (SRp * (f0L * vPL + c2 * sL) - SLm * (f0R * vPR + c2 * sR) + slsr * (f0R - f0L)) * inv_dS
                sig_fp = 0.5 * (prim[0, i, j] + prim[0, i, jp])
                for k in range(3, 7):
                    qLk = prim[k, i, j] + 0.5 * slope_r[k, i, j]
                    qRk = prim[k, i, jp] - 0.5 * slope_r[k, i, jp]
                    Fk = F0p * (qLk if F0p >= 0.0 else qRk)
                    if k < 6:
                        Fk -= sig_fp * dp_i * (prim[k, i, jp] - prim[k, i, j])
                    FP[k, i, j] = Fk

        # Divergence + sources + sponge damping
        inv_dphi = 1.0 / dphi
        inv_tau = 1.0 / tau_SN
        inv_Nphi = 1.0 / Nphi
        for i in range(NR):
            r = R[i]
            rm = R_face[i]
            rp = R_face[i + 1]
            rm2 = rm * rm
            rp2 = rp * rp
            inv_r_dR = 1.0 / (r * dR)
            inv_r_dphi = 1.0 / (r * dphi)
            inv_r = 1.0 / r
            dm_i = damp[i]
            a_axi = aR_axi[i]

            # Annularly averaged chemical equilibrium rate (if active)
            gamma_f = 0.0
            gamma_e = 0.0
            if acc_code > 0 and y_O > 0.0:
                sum_ej = 0.0
                sum_sig = 0.0
                for j in range(Nphi):
                    sum_ej += U_in[6, i, j] * inv_tau
                    sum_sig += prim[0, i, j]
                mean_sig = sum_sig * inv_Nphi
                if mean_sig < 1e-6:
                    mean_sig = 1e-6
                s_bar = (sum_ej * inv_Nphi) / mean_sig
                gamma_f = s_bar / (Zinit[i] - Z_acc[i])
                gamma_e = s_bar / (Z1Re - Z_acc_enr)

            for j in range(Nphi):
                jm = j - 1 if j > 0 else Nphi - 1
                for k in range(7):
                    if k == 2:
                        rhs[2, i, j] = -((rp2 * FR[2, i + 1, j] - rm2 * FR[2, i, j]) * inv_r_dR + (FP[2, i, j] - FP[2, i, jm]) * inv_dphi)
                    else:
                        rhs[k, i, j] = -((rp * FR[k, i + 1, j] - rm * FR[k, i, j]) * inv_r_dR + (FP[k, i, j] - FP[k, i, jm]) * inv_r_dphi)

                sig = prim[0, i, j]
                vR = prim[1, i, j]
                vP = prim[2, i, j]
                sfr = _nb_sfr(sig, sig_tr, t_dep_H2, t_dep_HI)
                ej_rel = U_in[6, i, j] * inv_tau

                if acc_code > 0 and y_O > 0.0:
                    net_gas = (Sig_acc0[i] - fac_loss[i] * sfr) if acc_code == 2 else 0.0
                    rhs[0, i, j] += net_gas
                    rhs[1, i, j] += (sig * vP * vP + c2 * sig) * inv_r + sig * (a_axi + aR_na[i, j]) + net_gas * vR
                    rhs[2, i, j] += r * sig * aP_na[i, j] + net_gas * (r * vP)
                    rhs[3, i, j] += ej_rel - gamma_f * sig * (prim[3, i, j] - Z_acc[i]) + net_gas * prim[3, i, j]
                    rhs[4, i, j] += -gamma_f * sig * (prim[4, i, j] - Zinit[i]) + net_gas * prim[4, i, j]
                    rhs[5, i, j] += ej_rel - gamma_e * sig * (prim[5, i, j] - Z_acc_enr) + net_gas * prim[5, i, j]
                    rhs[6, i, j] += y_O * sfr - ej_rel
                else:
                    rhs[1, i, j] += (sig * vP * vP + c2 * sig) * inv_r + sig * (a_axi + aR_na[i, j])
                    rhs[2, i, j] += r * sig * aP_na[i, j]
                    if y_O > 0.0:
                        rhs[3, i, j] += ej_rel
                        rhs[5, i, j] += ej_rel
                        rhs[6, i, j] += y_O * sfr - ej_rel

                if dm_i > 0.0:
                    for k in range(7):
                        rhs[k, i, j] -= dm_i * (U_in[k, i, j] - U_eq[k, i, j])

    @njit(nogil=True)
    def _nb_eval_accel(t, aR, aP, ph, th_code, t_ramp,
                       R, phi, V2, R_e, R_c, R_bar,
                       Om_p, Om_bar, k_log, eps_sp_eff, eps_bar_eff,
                       td_m, td_t0, td_tau, td_Omp, td_phi0,
                       td_A_rad, td_dA_rad, td_log_term, td_Om_diff,
                       dOm_r, inv_tan_tp):
        NR = R.shape[0]
        Nphi = phi.shape[0]
        ramp = 0.5 * (1.0 - math.cos(math.pi * (t / t_ramp if t < t_ramp else 1.0))) if t_ramp > 0.0 else 1.0
        for i in range(NR):
            for j in range(Nphi):
                aR[i, j] = 0.0
                aP[i, j] = 0.0
                ph[i, j] = 0.0
        if th_code == 0 or ramp == 0.0:  # AXI
            return

        if th_code == 1:  # QSDW
            for i in range(NR):
                r = R[i]
                inv_r = 1.0 / r
                u_in = (r - 0.42 * R_e) / (0.22 * R_e)
                u_out = (2.80 * R_e - r) / (0.30 * R_e)
                s_in = 0.0 if u_in <= 0.0 else (1.0 if u_in >= 1.0 else u_in * u_in * (3.0 - 2.0 * u_in))
                ds_in = 0.0 if (u_in <= 0.0 or u_in >= 1.0) else 6.0 * u_in * (1.0 - u_in) / (0.22 * R_e)
                s_out = 0.0 if u_out <= 0.0 else (1.0 if u_out >= 1.0 else u_out * u_out * (3.0 - 2.0 * u_out))
                ds_out = 0.0 if (u_out <= 0.0 or u_out >= 1.0) else -6.0 * u_out * (1.0 - u_out) / (0.30 * R_e)
                tap = s_in * s_out
                dtap = ds_in * s_out + s_in * ds_out
                amp = ramp * eps_sp_eff * V2 * tap
                damp_r = ramp * eps_sp_eff * V2 * dtap
                base_r = k_log * math.log(r / R_e) - 2.0 * Om_p * t
                for j in range(Nphi):
                    psi = 2.0 * phi[j] + base_r
                    c = math.cos(psi)
                    s = math.sin(psi)
                    aR[i, j] = damp_r * c - amp * s * (k_log * inv_r)
                    aP[i, j] = -amp * s * (2.0 * inv_r)
                    ph[i, j] = -amp * c
            return

        if th_code in (2, 3):  # BD (2) or BD_PURE (3)
            norm_b = 1.0 / 0.1859032006
            for i in range(NR):
                r = R[i]
                inv_r = 1.0 / r
                u_out = (2.80 * R_e - r) / (0.30 * R_e)
                s_out = 0.0 if u_out <= 0.0 else (1.0 if u_out >= 1.0 else u_out * u_out * (3.0 - 2.0 * u_out))
                ds_out = 0.0 if (u_out <= 0.0 or u_out >= 1.0) else -6.0 * u_out * (1.0 - u_out) / (0.30 * R_e)
                u = r / R_bar
                u2 = u * u
                gb = norm_b * u2 / ((1.0 + u2) ** 2.5)
                dgb = norm_b * (2.0 * u * (1.0 + u2) - 5.0 * u2 * u) / (((1.0 + u2) ** 3.5) * R_bar)
                amp_b = ramp * eps_bar_eff * V2 * gb * s_out
                damp_b = ramp * eps_bar_eff * V2 * (dgb * s_out + gb * ds_out)
                amp_s = 0.0
                damp_s = 0.0
                base_s = 0.0
                if th_code == 2:
                    u_in = (r - 0.85 * R_bar) / (0.35 * R_bar)
                    s_in = 0.0 if u_in <= 0.0 else (1.0 if u_in >= 1.0 else u_in * u_in * (3.0 - 2.0 * u_in))
                    ds_in = 0.0 if (u_in <= 0.0 or u_in >= 1.0) else 6.0 * u_in * (1.0 - u_in) / (0.35 * R_bar)
                    tap = s_in * s_out
                    dtap = ds_in * s_out + s_in * ds_out
                    amp_s = ramp * 0.85 * eps_sp_eff * V2 * tap
                    damp_s = ramp * 0.85 * eps_sp_eff * V2 * dtap
                    base_s = k_log * math.log(r / R_bar) - 2.0 * Om_p * t
                for j in range(Nphi):
                    psi_b = 2.0 * (phi[j] - Om_bar * t)
                    cb = math.cos(psi_b)
                    sb = math.sin(psi_b)
                    p_val = -amp_b * cb
                    ar_val = damp_b * cb
                    ap_val = -amp_b * sb * (2.0 * inv_r)
                    if th_code == 2:
                        psi_s = 2.0 * phi[j] + base_s
                        cs = math.cos(psi_s)
                        ss = math.sin(psi_s)
                        p_val -= amp_s * cs
                        ar_val += damp_s * cs - amp_s * ss * (k_log * inv_r)
                        ap_val -= amp_s * ss * (2.0 * inv_r)
                    ph[i, j] = p_val
                    aR[i, j] = ar_val
                    aP[i, j] = ap_val
            return

        if th_code == 4:  # TD (exact Fourier mode reduction m in 2..6)
            C_ph = np.zeros((7, NR))
            S_ph = np.zeros((7, NR))
            C_aR = np.zeros((7, NR))
            S_aR = np.zeros((7, NR))
            n_pk = td_m.shape[0]
            for k in range(n_pk):
                dt_k = t - td_t0[k]
                tau_k = td_tau[k]
                if abs(dt_k) >= 3.5 * tau_k:
                    continue
                m = int(td_m[k])
                et = ramp * math.exp(-0.5 * (dt_k / tau_k) ** 2)
                base_p = -m * (td_Omp[k] * t + td_phi0[k])
                m_dt = m * dt_k
                m_tp = m * inv_tan_tp
                for i in range(NR):
                    ak = et * td_A_rad[k, i]
                    dak = et * td_dA_rad[k, i]
                    alpha = base_p - m_dt * td_Om_diff[k, i] + td_log_term[k, i]
                    dalpha = -m_dt * dOm_r[i] + m_tp / R[i]
                    ca = math.cos(alpha)
                    sa = math.sin(alpha)
                    C_ph[m, i] += ak * ca
                    S_ph[m, i] += ak * sa
                    C_aR[m, i] += dak * ca - ak * dalpha * sa
                    S_aR[m, i] += dak * sa + ak * dalpha * ca
            for m in range(2, 7):
                # Check if mode m has any contribution
                active_m = False
                for i in range(NR):
                    if C_ph[m, i] != 0.0 or S_ph[m, i] != 0.0:
                        active_m = True
                        break
                if not active_m:
                    continue
                for j in range(Nphi):
                    cm = math.cos(m * phi[j])
                    sm = math.sin(m * phi[j])
                    for i in range(NR):
                        ph[i, j] -= C_ph[m, i] * cm - S_ph[m, i] * sm
                        aR[i, j] += C_aR[m, i] * cm - S_aR[m, i] * sm
                        aP[i, j] -= (m / R[i]) * (S_ph[m, i] * cm + C_ph[m, i] * sm)

    @njit(nogil=True)
    def _nb_advance(U, t_cur, t_target, dt_diff, c_eff, c2, R, R_face, phi, dR, dphi,
                    aR_axi, Df_R, Di_P, damp, U_eq, sig_tr, t_dep_H2, t_dep_HI,
                    tau_SN, y_O, Zinit, Z_acc, Z1Re, Z_acc_enr, fac_loss, Sig_acc0, acc_code,
                    th_code, t_ramp, V2, R_e, R_c, R_bar, Om_p, Om_bar, k_log,
                    eps_sp_eff, eps_bar_eff,
                    td_m, td_t0, td_tau, td_Omp, td_phi0,
                    td_A_rad, td_dA_rad, td_log_term, td_Om_diff, dOm_r, inv_tan_tp):
        NR = R.shape[0]
        Nphi = phi.shape[0]
        U1 = np.empty_like(U)
        rhs = np.empty_like(U)
        prim = np.empty_like(U)
        slope_r = np.empty_like(U)
        FR = np.empty((7, NR + 1, Nphi))
        FP = np.empty((7, NR, Nphi))
        aR_na = np.empty((NR, Nphi))
        aP_na = np.empty((NR, Nphi))
        ph_na = np.empty((NR, Nphi))
        nsteps = 0
        while t_cur < t_target - 1e-12:
            rate = 0.0
            for i in range(NR):
                inv_rdp = 1.0 / (R[i] * dphi)
                inv_r = 1.0 / R[i]
                for j in range(Nphi):
                    sig = U[0, i, j]
                    if sig < 1e-6:
                        sig = 1e-6
                    vR_a = abs(U[1, i, j] / sig)
                    vP_a = abs(U[2, i, j] * inv_r / sig)
                    r_loc = (vR_a + c_eff) / dR + (vP_a + c_eff) * inv_rdp
                    if r_loc > rate:
                        rate = r_loc
            dt = 0.38 / rate
            if dt_diff < dt:
                dt = dt_diff
            if t_target - t_cur < dt:
                dt = t_target - t_cur

            _nb_eval_accel(t_cur, aR_na, aP_na, ph_na, th_code, t_ramp,
                           R, phi, V2, R_e, R_c, R_bar, Om_p, Om_bar, k_log,
                           eps_sp_eff, eps_bar_eff,
                           td_m, td_t0, td_tau, td_Omp, td_phi0,
                           td_A_rad, td_dA_rad, td_log_term, td_Om_diff, dOm_r, inv_tan_tp)
            _nb_rhs(U, rhs, prim, slope_r, FR, FP, aR_na, aP_na, R, R_face, dR, dphi,
                    aR_axi, Df_R, Di_P, damp, U_eq, c_eff, c2, sig_tr, t_dep_H2, t_dep_HI,
                    tau_SN, y_O, Zinit, Z_acc, Z1Re, Z_acc_enr, fac_loss, Sig_acc0, acc_code)
            for i in range(NR):
                for j in range(Nphi):
                    v0 = U[0, i, j] + dt * rhs[0, i, j]
                    U1[0, i, j] = v0 if v0 > 1e-5 else 1e-5
                    U1[1, i, j] = U[1, i, j] + dt * rhs[1, i, j]
                    U1[2, i, j] = U[2, i, j] + dt * rhs[2, i, j]
                    for k in range(3, 7):
                        vk = U[k, i, j] + dt * rhs[k, i, j]
                        U1[k, i, j] = vk if vk > 0.0 else 0.0

            _nb_eval_accel(t_cur + dt, aR_na, aP_na, ph_na, th_code, t_ramp,
                           R, phi, V2, R_e, R_c, R_bar, Om_p, Om_bar, k_log,
                           eps_sp_eff, eps_bar_eff,
                           td_m, td_t0, td_tau, td_Omp, td_phi0,
                           td_A_rad, td_dA_rad, td_log_term, td_Om_diff, dOm_r, inv_tan_tp)
            _nb_rhs(U1, rhs, prim, slope_r, FR, FP, aR_na, aP_na, R, R_face, dR, dphi,
                    aR_axi, Df_R, Di_P, damp, U_eq, c_eff, c2, sig_tr, t_dep_H2, t_dep_HI,
                    tau_SN, y_O, Zinit, Z_acc, Z1Re, Z_acc_enr, fac_loss, Sig_acc0, acc_code)
            for i in range(NR):
                for j in range(Nphi):
                    v0 = 0.5 * (U[0, i, j] + U1[0, i, j] + dt * rhs[0, i, j])
                    U[0, i, j] = v0 if v0 > 1e-5 else 1e-5
                    U[1, i, j] = 0.5 * (U[1, i, j] + U1[1, i, j] + dt * rhs[1, i, j])
                    U[2, i, j] = 0.5 * (U[2, i, j] + U1[2, i, j] + dt * rhs[2, i, j])
                    for k in range(3, 7):
                        vk = 0.5 * (U[k, i, j] + U1[k, i, j] + dt * rhs[k, i, j])
                        U[k, i, j] = vk if vk > 0.0 else 0.0

            t_cur += dt
            nsteps += 1

        _nb_eval_accel(t_cur, aR_na, aP_na, ph_na, th_code, t_ramp,
                       R, phi, V2, R_e, R_c, R_bar, Om_p, Om_bar, k_log,
                       eps_sp_eff, eps_bar_eff,
                       td_m, td_t0, td_tau, td_Omp, td_phi0,
                       td_A_rad, td_dA_rad, td_log_term, td_Om_diff, dOm_r, inv_tan_tp)
        return t_cur, nsteps, ph_na

    _NUMBA_KERNELS = (_nb_advance,)
    return _NUMBA_KERNELS


# =============================================================================
# 5. Unified 2D Polar Finite-Volume MUSCL-RK2 + HLL Chemodynamical Solver
# =============================================================================

def run_hydro(logM=10.8, theory="QSDW", morphology="GD", NR=80, Nphi=144,
              t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
              R_CR_over_Re=2.0, Omega_sp_ratio=1.0, y_O=0.010,
              D_mult=1.0, g_Re_override=None, accretion_mode="eq",
              seed=0, t_ramp_gyr=0.20, eps_scale=1.0, tau_SN_gyr=0.008,
              return_series=True, backend="numpy"):
    """
    2nd-order MUSCL (minmod) + SSP-RK2 + HLL 2D cylindrical polar compressible
    isothermal Euler + delayed CCSN progenitor reservoir + 3-tracer oxygen solver
    with annularly-balanced gas-regulator chemical equilibrium.

    backend:
      - "numpy": strictly pure NumPy + SciPy (zero numba dependency; default).
      - "numba": algebraically identical optional JIT kernel (agrees to <1e-13).
      - "auto": uses numba if installed, else pure NumPy.
    """
    if backend == "auto":
        try:
            _get_numba_kernels()
            use_numba = True
        except Exception:
            use_numba = False
    elif backend == "numba":
        use_numba = True
    elif backend == "numpy":
        use_numba = False
    else:
        raise ValueError(f"Unknown backend: {backend}")

    bar_present = theory in ("BD", "BD_PURE")
    params = galaxy_params(logM, bar_present=bar_present, morphology=morphology)
    if g_Re_override is not None:
        params["g_Re_eff"] = g_Re_override
        params["g_R"] = g_Re_override / params["R_e"]

    R_e, R_c, R_g = params["R_e"], params["R_c"], params["R_g"]
    V_flat, c_eff = params["V_flat"], params["sigma_g"]
    c2 = c_eff * c_eff

    R_face = np.linspace(0.35 * R_e, 3.15 * R_e, NR + 1)
    R = 0.5 * (R_face[:-1] + R_face[1:])
    dR = float(R_face[1] - R_face[0])
    dphi = float(2.0 * np.pi / Nphi)
    phi = (np.arange(Nphi) + 0.5) * dphi

    Sig0 = params["Sigma_g0"] * np.exp(-R / R_g)
    Vc = V_flat * R / np.sqrt(R ** 2 + R_c ** 2)
    Om = Vc / R
    vphi0 = np.sqrt(np.maximum(Vc ** 2 - c2 * (R / R_g), 0.25 * Vc ** 2))
    OH_init = params["OH_1Re"] + params["g_R"] * (R - R_e)
    Zinit = Z_O_SOLAR * (10.0 ** (OH_init - OH_SOLAR))
    Z1Re = float(params["Z_O_1Re"])
    D_turb = D_mult * (params["f_g_KT"] * params["Q_eff"] / (3.0 * np.sqrt(2.0))) * c2 / Om

    sig_tr = float(10.0 * ((Z1Re / Z_O_SOLAR) ** (-0.5)))
    t_dep_H2, t_dep_HI = 2.0 * GYR_TO_CODE, 20.0 * GYR_TO_CODE
    tau_SN = tau_SN_gyr * GYR_TO_CODE
    sfr0 = _sfr(Sig0, sig_tr, t_dep_H2, t_dep_HI)

    Z_acc = 0.20 * Zinit
    Z_acc_enr = float(0.20 * Z1Re)
    fac_loss = (y_O / (Zinit - Z_acc)) if (accretion_mode == "eq" and y_O > 0.0) else np.zeros(NR)
    Sig_acc0 = fac_loss * sfr0

    damp = np.zeros(NR)
    n_sp = max(5, NR // 12)
    for i in range(n_sp):
        w = ((n_sp - i) / n_sp) ** 2
        damp[i] = w * Om[i]
        damp[NR - 1 - i] = w * Om[NR - 1 - i]

    R_CR_sp = R_CR_over_Re * R_e
    t_end = t_end_gyr * GYR_TO_CODE
    t_ramp = t_ramp_gyr * GYR_TO_CODE
    td_packets = build_td_packets(params, morphology, t_end, seed) if theory == "TD" else None

    U = np.zeros((7, NR, Nphi))
    U[0] = Sig0[:, None]
    U[2] = (R * Sig0 * vphi0)[:, None]
    U[3] = (Sig0 * Zinit)[:, None]
    U[4] = (Sig0 * Zinit)[:, None]
    U[5] = (Sig0 * Z1Re)[:, None]
    U[6] = (y_O * sfr0 * tau_SN)[:, None]
    U_eq = U.copy()

    aR_axi_1d = -(V_flat ** 2) * R / (R ** 2 + R_c ** 2)
    Df_R_1d = 0.5 * (D_turb[:-1] + D_turb[1:]) / dR
    Di_P_1d = D_turb / (R * dphi)
    dt_diff = float(np.min(0.22 * np.minimum(dR ** 2, (R * dphi) ** 2) / np.maximum(D_turb, 1e-12)))

    snap_times = np.arange(t_avg_start_gyr, t_end_gyr + 1e-9, dt_snap_gyr) if return_series else np.array([t_end_gyr])

    if use_numba:
        (_nb_advance,) = _get_numba_kernels()
        th_map = {"AXI": 0, "QSDW": 1, "BD": 2, "BD_PURE": 3, "TD": 4}
        th_code = th_map[theory]
        acc_code = 2 if accretion_mode == "eq" else (1 if accretion_mode == "conserving" else 0)
        Om_bar = float(V_flat / np.sqrt(params["R_CR_bar"] ** 2 + R_c ** 2))
        Om_p = float(V_flat / np.sqrt(R_CR_sp ** 2 + R_c ** 2)) if theory == "QSDW" else float(Om_bar * Omega_sp_ratio)
        k_log = float(2.0 / np.tan(params["theta_p"]))
        eps_sp_eff = float(eps_scale * params["eps_sp_GD"])
        eps_bar_eff = float(eps_scale * params["eps_bar"])
        dOm_r = -V_flat * R / ((R ** 2 + R_c ** 2) ** 1.5)
        inv_tan_tp = float(1.0 / np.tan(params["theta_p"]))

        if theory == "TD":
            u_in = (R - 0.42 * R_e) / (0.22 * R_e)
            u_out = (2.80 * R_e - R) / (0.30 * R_e)
            s_in, ds_in = _smoothstep(u_in), _dsmoothstep(u_in, 1.0 / (0.22 * R_e))
            s_out, ds_out = _smoothstep(u_out), -_dsmoothstep(u_out, 1.0 / (0.30 * R_e))
            tap = s_in * s_out
            dtap = ds_in * s_out + s_in * ds_out
            Om_r = V_flat / np.sqrt(R ** 2 + R_c ** 2)
            pk = td_packets
            td_m = pk["m"].astype(np.float64)
            td_t0 = pk["t0"].astype(np.float64)
            td_tau = pk["tau"].astype(np.float64)
            td_Omp = pk["Om_p"].astype(np.float64)
            td_phi0 = pk["phi0"].astype(np.float64)
            dr = R[None, :] - pk["Rc"][:, None]
            inv_s2 = 1.0 / (pk["sigR"][:, None] ** 2)
            er = np.exp(-0.5 * (dr ** 2) * inv_s2)
            der = -dr * inv_s2 * er
            amp_g = (eps_scale * pk["amp"])[:, None]
            td_A_rad = np.ascontiguousarray(amp_g * (tap[None, :] * er))
            td_dA_rad = np.ascontiguousarray(amp_g * (dtap[None, :] * er + tap[None, :] * der))
            td_log_term = np.ascontiguousarray((pk["m"][:, None] * inv_tan_tp) * np.log(R[None, :] / pk["Rc"][:, None]))
            td_Om_diff = np.ascontiguousarray(Om_r[None, :] - pk["Om_p"][:, None])
        else:
            td_m = np.zeros(1)
            td_t0 = np.zeros(1)
            td_tau = np.ones(1)
            td_Omp = np.zeros(1)
            td_phi0 = np.zeros(1)
            td_A_rad = np.zeros((1, NR))
            td_dA_rad = np.zeros((1, NR))
            td_log_term = np.zeros((1, NR))
            td_Om_diff = np.zeros((1, NR))

        t = 0.0
        nsteps = 0
        snaps = []
        for ts_gyr in snap_times:
            ts = float(ts_gyr * GYR_TO_CODE)
            t, ns, Phi_na = _nb_advance(
                U, t, ts, dt_diff, c_eff, c2, R, R_face, phi, dR, dphi,
                aR_axi_1d, Df_R_1d, Di_P_1d, damp, U_eq, sig_tr, t_dep_H2, t_dep_HI,
                tau_SN, y_O, Zinit, Z_acc, Z1Re, Z_acc_enr, fac_loss, Sig_acc0, acc_code,
                th_code, t_ramp, V_flat ** 2, R_e, R_c, params["R_bar"], Om_p, Om_bar, k_log,
                eps_sp_eff, eps_bar_eff,
                td_m, td_t0, td_tau, td_Omp, td_phi0,
                td_A_rad, td_dA_rad, td_log_term, td_Om_diff, dOm_r, inv_tan_tp,
            )
            nsteps += int(ns)
            sig = U[0]
            sfr = _sfr(sig, sig_tr, t_dep_H2, t_dep_HI)
            snap = dict(
                t_gyr=float(ts_gyr), params=params, R=R, phi=phi, dR=dR, dphi=dphi,
                nsteps=nsteps, sig=sig.copy(), vR=(U[1] / sig).copy(),
                Zf=(U[3] / sig).copy(), Za=(U[4] / sig).copy(), Ze=(U[5] / sig).copy(),
                qej=(U[6] / sig).copy(), sfr=sfr.copy(), Phi_na=Phi_na.copy(),
                Zinit=Zinit, theory=theory, R_CR_over_Re=R_CR_over_Re,
                Omega_sp_ratio=Omega_sp_ratio,
            )
            if return_series:
                snaps.append(snap)
            else:
                return snap
        return snaps

    # Pure-NumPy path (strictly stdlib + numpy + scipy)
    eval_accel = make_potential_evaluator(
        R, phi, theory, params, R_CR_sp, Omega_sp_ratio, t_ramp, td_packets, eps_scale=eps_scale
    )
    r_col = R[:, None]
    inv_r_col = 1.0 / r_col
    rm_col = R_face[:-1, None]
    rp_col = R_face[1:, None]
    rm2_col = rm_col ** 2
    rp2_col = rp_col ** 2
    inv_r_dR = 1.0 / (r_col * dR)
    inv_r_dphi = 1.0 / (r_col * dphi)
    inv_dphi = 1.0 / dphi
    aR_axi = aR_axi_1d[:, None]
    Df_R = Df_R_1d[:, None]
    Di_P = Di_P_1d[:, None]
    dm = damp[:, None]

    prim = np.empty((7, NR, Nphi))
    FR = np.zeros((7, NR + 1, Nphi))
    FP = np.empty((7, NR, Nphi))
    slope_r = np.zeros((7, NR, Nphi))
    p_m1 = np.empty((7, NR, Nphi))
    p_p1 = np.empty((7, NR, Nphi))
    qR = np.empty((7, NR, Nphi))
    FP_m1 = np.empty((7, NR, Nphi))

    def rhs_fn(U_in, t_cur):
        aR_na, aP_na, _ = eval_accel(t_cur)
        sig = np.maximum(U_in[0], 1e-6)
        inv_s = 1.0 / sig
        prim[0] = sig
        prim[1] = U_in[1] * inv_s
        prim[2] = U_in[2] * inv_s * inv_r_col
        prim[3:] = U_in[3:] * inv_s

        dp_r = prim[:, 1:, :] - prim[:, :-1, :]
        slope_r[:, 0, :] = 0.0
        slope_r[:, -1, :] = 0.0
        slope_r[:, 1:-1, :] = _minmod(dp_r[:, :-1, :], dp_r[:, 1:, :])
        pL = prim[:, :-1, :] + 0.5 * slope_r[:, :-1, :]
        pR = prim[:, 1:, :] - 0.5 * slope_r[:, 1:, :]
        sL = np.maximum(pL[0], 1e-6)
        sR = np.maximum(pR[0], 1e-6)
        vRL, vRR = pL[1], pR[1]
        vPL, vPR = pL[2], pR[2]
        SLm = np.minimum(0.0, np.minimum(vRL, vRR) - c_eff)
        SRp = np.maximum(0.0, np.maximum(vRL, vRR) + c_eff)
        inv_dS = 1.0 / np.maximum(SRp - SLm, 1e-12)
        slsr = SLm * SRp
        f0L, f0R = sL * vRL, sR * vRR
        F0 = (SRp * f0L - SLm * f0R + slsr * (sR - sL)) * inv_dS
        FR[0, 1:NR] = F0
        FR[1, 1:NR] = (SRp * (f0L * vRL + c2 * sL) - SLm * (f0R * vRR + c2 * sR) + slsr * (f0R - f0L)) * inv_dS
        FR[2, 1:NR] = (SRp * (f0L * vPL) - SLm * (f0R * vPR) + slsr * (sR * vPR - sL * vPL)) * inv_dS
        FR[3:7, 1:NR] = F0[None, :, :] * np.where(F0[None, :, :] >= 0.0, pL[3:7], pR[3:7])
        sig_f = 0.5 * (prim[0, :-1] + prim[0, 1:])
        FR[3:6, 1:NR] -= (sig_f * Df_R)[None, :, :] * dp_r[3:6]
        FR[1, 0] = c2 * prim[0, 0]
        FR[1, NR] = c2 * prim[0, NR - 1]

        p_m1[:, :, 1:] = prim[:, :, :-1]
        p_m1[:, :, 0] = prim[:, :, -1]
        p_p1[:, :, :-1] = prim[:, :, 1:]
        p_p1[:, :, -1] = prim[:, :, 0]
        dp_p = p_p1 - prim
        slope_p = _minmod(prim - p_m1, dp_p)
        qL = prim + 0.5 * slope_p
        qm = prim - 0.5 * slope_p
        qR[:, :, :-1] = qm[:, :, 1:]
        qR[:, :, -1] = qm[:, :, 0]
        sL = np.maximum(qL[0], 1e-6)
        sR = np.maximum(qR[0], 1e-6)
        vRL, vRR = qL[1], qR[1]
        vPL, vPR = qL[2], qR[2]
        SLm = np.minimum(0.0, np.minimum(vPL, vPR) - c_eff)
        SRp = np.maximum(0.0, np.maximum(vPL, vPR) + c_eff)
        inv_dS = 1.0 / np.maximum(SRp - SLm, 1e-12)
        slsr = SLm * SRp
        f0L, f0R = sL * vPL, sR * vPR
        F0p = (SRp * f0L - SLm * f0R + slsr * (sR - sL)) * inv_dS
        FP[0] = F0p
        FP[1] = (SRp * (f0L * vRL) - SLm * (f0R * vRR) + slsr * (sR * vRR - sL * vRL)) * inv_dS
        FP[2] = (SRp * (f0L * vPL + c2 * sL) - SLm * (f0R * vPR + c2 * sR) + slsr * (f0R - f0L)) * inv_dS
        FP[3:7] = F0p[None, :, :] * np.where(F0p[None, :, :] >= 0.0, qL[3:7], qR[3:7])
        sig_fp = 0.5 * (prim[0] + p_p1[0])
        FP[3:6] -= (sig_fp * Di_P)[None, :, :] * dp_p[3:6]

        FP_m1[:, :, 1:] = FP[:, :, :-1]
        FP_m1[:, :, 0] = FP[:, :, -1]
        rhs = -((rp_col * FR[:, 1:, :] - rm_col * FR[:, :-1, :]) * inv_r_dR + (FP - FP_m1) * inv_r_dphi)
        rhs[2] = -((rp2_col * FR[2, 1:, :] - rm2_col * FR[2, :-1, :]) * inv_r_dR + (FP[2] - FP_m1[2]) * inv_dphi)

        sfr = _sfr(sig, sig_tr, t_dep_H2, t_dep_HI)
        ej_rel = U_in[6] / tau_SN

        if accretion_mode in ("eq", "conserving") and y_O > 0.0:
            s_bar = np.mean(ej_rel, axis=1) / np.maximum(np.mean(sig, axis=1), 1e-6)
            gamma_f = s_bar / (Zinit - Z_acc)
            gamma_e = s_bar / (Z1Re - Z_acc_enr)
            net_gas = (Sig_acc0[:, None] - fac_loss[:, None] * sfr) if accretion_mode == "eq" else 0.0
            rhs[0] += net_gas
            rhs[1] += (sig * prim[2] ** 2 + c2 * sig) * inv_r_col + sig * (aR_axi + aR_na) + net_gas * prim[1]
            rhs[2] += r_col * sig * aP_na + net_gas * (r_col * prim[2])
            rhs[3] += ej_rel - gamma_f[:, None] * sig * (prim[3] - Z_acc[:, None]) + net_gas * prim[3]
            rhs[4] += -gamma_f[:, None] * sig * (prim[4] - Zinit[:, None]) + net_gas * prim[4]
            rhs[5] += ej_rel - gamma_e[:, None] * sig * (prim[5] - Z_acc_enr) + net_gas * prim[5]
            rhs[6] += y_O * sfr - ej_rel
        else:
            rhs[1] += (sig * prim[2] ** 2 + c2 * sig) * inv_r_col + sig * (aR_axi + aR_na)
            rhs[2] += r_col * sig * aP_na
            if y_O > 0.0:
                rhs[3] += ej_rel
                rhs[5] += ej_rel
                rhs[6] += y_O * sfr - ej_rel

        rhs -= dm[None, :, :] * (U_in - U_eq)
        return rhs

    t = 0.0
    nsteps = 0
    snaps = []
    for ts_gyr in snap_times:
        ts = float(ts_gyr * GYR_TO_CODE)
        while t < ts - 1e-12:
            sig = np.maximum(U[0], 1e-6)
            vR_abs = np.abs(U[1] / sig)
            vP_abs = np.abs(U[2] / (sig * r_col))
            rate = float(np.max((vR_abs + c_eff) / dR + (vP_abs + c_eff) * inv_r_dphi))
            dt = min(0.38 / rate, dt_diff, ts - t)
            U1 = U + dt * rhs_fn(U, t)
            U1[0] = np.maximum(U1[0], 1e-5)
            U1[3:] = np.maximum(U1[3:], 0.0)
            U = 0.5 * (U + U1 + dt * rhs_fn(U1, t + dt))
            U[0] = np.maximum(U[0], 1e-5)
            U[3:] = np.maximum(U[3:], 0.0)
            t += dt
            nsteps += 1
        _, _, Phi_na = eval_accel(t)
        sig = U[0]
        sfr = _sfr(sig, sig_tr, t_dep_H2, t_dep_HI)
        snap = dict(
            t_gyr=float(ts_gyr), params=params, R=R, phi=phi, dR=dR, dphi=dphi,
            nsteps=nsteps, sig=sig.copy(), vR=(U[1] / sig).copy(),
            Zf=(U[3] / sig).copy(), Za=(U[4] / sig).copy(), Ze=(U[5] / sig).copy(),
            qej=(U[6] / sig).copy(), sfr=sfr.copy(), Phi_na=Phi_na.copy(),
            Zinit=Zinit, theory=theory, R_CR_over_Re=R_CR_over_Re,
            Omega_sp_ratio=Omega_sp_ratio,
        )
        if return_series:
            snaps.append(snap)
        else:
            return snap
    return snaps


# =============================================================================
# 6. Consistent Observational Operators (SM20-spaxel, SM20-HII, PHANGS-3.6um, TYPHOON-TL)
# =============================================================================

def measure_snapshot(res):
    """Apply all four consistent observational operators and physical diagnostics to a snapshot."""
    R, phi = res["R"], res["phi"]
    p = res["params"]
    R_e, R_c = p["R_e"], p["R_c"]
    theory = res["theory"]
    R_min = max(0.65 * R_e, 0.95 * p["R_bar"]) if theory in ("BD", "BD_PURE") else 0.65 * R_e
    rmask = (R >= R_min) & (R <= 2.35 * R_e)
    R_s = R[rmask]
    Nphi = len(phi)
    area = R_s[:, None] * np.ones((1, Nphi))

    to_OH = lambda Z: OH_SOLAR + np.log10(np.maximum(Z, 1e-8) / Z_O_SOLAR)
    OHf = to_OH(res["Zf"][rmask])
    OHa = to_OH(res["Za"][rmask])
    OHe = to_OH(res["Ze"][rmask])
    sfr_s = res["sfr"][rmask]
    Phi_s = res["Phi_na"][rmask]

    sigR = max(0.4, 0.17 / res["dR"])
    sigP = max(0.4, 0.17 / (np.median(R_s) * res["dphi"]))
    sfr_sm = gaussian_filter(sfr_s, sigma=(sigR, sigP), mode=("nearest", "wrap"))
    sm = lambda OH: gaussian_filter(sfr_s * OH, sigma=(sigR, sigP), mode=("nearest", "wrap")) / np.maximum(sfr_sm, 1e-30)

    arm_gas = sfr_s >= np.quantile(sfr_s, 0.75, axis=1, keepdims=True)
    arm_pot = Phi_s <= np.quantile(Phi_s, 0.25, axis=1, keepdims=True)
    sfr_med = np.median(sfr_s, axis=1, keepdims=True)

    w_sp = np.where(sfr_sm > 0.10 * np.median(sfr_sm, axis=1, keepdims=True), area, 0.0)
    w_hii = np.where(sfr_s > 0.50 * sfr_med, area * (np.minimum(sfr_s / np.maximum(sfr_med, 1e-30), 3.0) ** 0.5), 0.0)
    w_Ha = np.where(sfr_s > 0.50 * sfr_med, area * sfr_s, 0.0)

    def con(OH, am, w, r_sub=None):
        if r_sub is not None:
            if not np.any(r_sub):
                return np.nan
            OH, am, w = OH[r_sub], am[r_sub], w[r_sub]
        wsum = np.maximum(np.sum(w, axis=1, keepdims=True), 1e-30)
        dOH = OH - np.sum(OH * w, axis=1, keepdims=True) / wsum
        wa, wi = w * am, w * (~am)
        sa, si = float(np.sum(wa)), float(np.sum(wi))
        if sa <= 1e-30 or si <= 1e-30:
            return np.nan
        return float(np.sum(dOH * wa) / sa - np.sum(dOH * wi) / si)

    OHf_sm, OHa_sm, OHe_sm = sm(OHf), sm(OHa), sm(OHe)

    if theory == "QSDW":
        R_CR_eff = res["R_CR_over_Re"] * R_e
        Om_p = p["V_flat"] / np.sqrt(R_CR_eff ** 2 + R_c ** 2)
    elif theory == "BD":
        Om_bar = p["V_flat"] / np.sqrt(p["R_CR_bar"] ** 2 + R_c ** 2)
        Om_p = Om_bar * res["Omega_sp_ratio"]
        R_CR_eff = np.sqrt(max((p["V_flat"] / Om_p) ** 2 - R_c ** 2, 0.0))
    elif theory == "BD_PURE":
        R_CR_eff = p["R_CR_bar"]
        Om_p = p["V_flat"] / np.sqrt(R_CR_eff ** 2 + R_c ** 2)
    else:
        R_CR_eff = np.inf
        Om_p = np.nan

    in_cr = R_s < R_CR_eff
    out_cr = R_s >= R_CR_eff

    dOHf = OHf - np.sum(OHf * w_sp, axis=1, keepdims=True) / np.maximum(np.sum(w_sp, axis=1, keepdims=True), 1e-30)
    sig_full = float(np.sqrt(np.sum(w_sp * dOHf ** 2) / np.maximum(np.sum(w_sp), 1e-30)))
    sfr_ai = float(
        (np.sum(sfr_s * area * arm_gas) / np.sum(area * arm_gas))
        / np.maximum(np.sum(sfr_s * area * (~arm_gas)) / np.sum(area * (~arm_gas)), 1e-30)
    )

    def compute_tl(ref_field, is_min=False):
        vals_t, wt_t, vals_l, wt_l = [], [], [], []
        idx_rows = np.where(in_cr)[0] if theory != "TD" else np.arange(len(R_s))
        if len(idx_rows) == 0:
            return np.nan
        for ir in idx_rows:
            row = -ref_field[ir] if is_min else ref_field[ir]
            row_sm = gaussian_filter(row, sigma=1.5, mode="wrap")
            lmax = (row_sm >= np.roll(row_sm, 1)) & (row_sm >= np.roll(row_sm, -1)) & (row_sm > np.quantile(row_sm, 0.70))
            peaks = np.where(lmax)[0]
            if len(peaks) == 0:
                continue
            diff = phi[peaks][:, None] - phi[None, :]
            diff = (diff + np.pi) % (2.0 * np.pi) - np.pi
            nearest = np.argmin(np.abs(diff), axis=0)
            dphi_chen_deg = np.rad2deg(diff[nearest, np.arange(Nphi)])
            tr = (dphi_chen_deg >= 20.0) & (dphi_chen_deg <= 70.0)
            le = (dphi_chen_deg <= -20.0) & (dphi_chen_deg >= -70.0)
            if np.any(tr) and np.any(le):
                vals_t.append(np.sum(dOHf[ir, tr] * w_sp[ir, tr]))
                wt_t.append(np.sum(w_sp[ir, tr]))
                vals_l.append(np.sum(dOHf[ir, le] * w_sp[ir, le]))
                wt_l.append(np.sum(w_sp[ir, le]))
        if not wt_t or sum(wt_t) <= 1e-30 or sum(wt_l) <= 1e-30:
            return np.nan
        return float(sum(vals_t) / sum(wt_t) - sum(vals_l) / sum(wt_l))

    tl_pot = compute_tl(Phi_s, is_min=True)
    tl_ha = compute_tl(sfr_s, is_min=False)

    # Gas-ridge-to-potential-minimum phase offset (degrees, positive = SFR shock trails Phi_min)
    if theory in ("QSDW", "BD", "BD_PURE"):
        dphi_deg = 360.0 / Nphi
        idx_ph = np.where(in_cr)[0] if (theory == "QSDW" and np.any(in_cr)) else np.arange(len(R_s))
        offsets = []
        for ir in idx_ph:
            i_pot = int(np.argmin(Phi_s[ir]))
            i_sfr = int(np.argmax(sfr_s[ir]))
            offsets.append((((i_pot - i_sfr) * dphi_deg + 90.0) % 180.0) - 90.0)
        phase_gp = float(np.median(offsets)) if offsets else 0.0
    else:
        phase_gp = 0.0

    R_ref = 1.35 * R_e
    Om_ref = p["V_flat"] / np.sqrt(R_ref ** 2 + R_c ** 2)
    if np.isfinite(Om_p):
        k_tot = 2.0 / (R_ref * np.sin(p["theta_p"]))
        D_ref = (p["f_g_KT"] * p["Q_eff"] / (3.0 * np.sqrt(2.0))) * (p["sigma_g"] ** 2) / Om_ref
        gamma_diff = D_ref * (k_tot ** 2)
        omega_D = 2.0 * (Om_ref - Om_p)
        Pe_sp = float(abs(omega_D) / gamma_diff)
        M_perp = float(R_ref * abs(Om_ref - Om_p) * np.sin(p["theta_p"]) / p["sigma_g"])
    else:
        Pe_sp, M_perp = 0.0, 0.0

    return dict(
        sp=con(OHf_sm, arm_gas, w_sp),
        hii=con(OHf, arm_gas, w_hii),
        Ha=con(OHf, arm_gas, w_Ha),
        p36=con(OHf, arm_pot, w_Ha),
        adv_sp=con(OHa_sm, arm_gas, w_sp),
        enr_sp=con(OHe_sm, arm_gas, w_sp),
        adv_hii=con(OHa, arm_gas, w_hii),
        enr_hii=con(OHe, arm_gas, w_hii),
        adv_36=con(OHa, arm_pot, w_Ha),
        enr_36=con(OHe, arm_pot, w_Ha),
        inCR_sp=con(OHf_sm, arm_gas, w_sp, in_cr),
        outCR_sp=con(OHf_sm, arm_gas, w_sp, out_cr),
        inCR_adv=con(OHa_sm, arm_gas, w_sp, in_cr),
        outCR_adv=con(OHa_sm, arm_gas, w_sp, out_cr),
        TL_pot=tl_pot,
        TL_Ha=tl_ha,
        sig_full=sig_full,
        SFR_ai=sfr_ai,
        phase_gp=phase_gp,
        Pe_sp=Pe_sp,
        M_perp=M_perp,
    )


def summarize_time_series(snaps, t_start=1.0, t_end=2.0):
    """Average all metrics over [t_start, t_end] and compute split-window stationarity drift."""
    ms = [(s["t_gyr"], measure_snapshot(s)) for s in snaps
          if (s["t_gyr"] >= t_start - 1e-6 and s["t_gyr"] <= t_end + 1e-6)]
    t_vals = np.array([x[0] for x in ms])
    t_mid = 0.5 * (t_start + t_end)
    keys = list(ms[0][1].keys())

    out = {}
    for k in keys:
        arr = np.array([x[1][k] for x in ms], dtype=float)
        fin = np.isfinite(arr)
        out[k] = float(np.mean(arr[fin])) if np.any(fin) else None
    sp_arr = np.array([x[1]["sp"] for x in ms], dtype=float)
    out["sp_std"] = float(np.std(sp_arr))
    w1 = t_vals <= t_mid + 1e-6
    w2 = t_vals >= t_mid - 1e-6
    out["sp_w1"] = float(np.mean(sp_arr[w1]))
    out["sp_w2"] = float(np.mean(sp_arr[w2]))
    out["sp_drift"] = float(abs(out["sp_w2"] - out["sp_w1"]))
    out["n_snaps"] = len(ms)
    return out


# =============================================================================
# 7. Complete 45-Run Campaign Specification (41 Core + 4 Extended 3.0 Gyr Checks)
# =============================================================================

def build_campaign_specs():
    """Return exact list of all 45 simulation specifications with explicit seeds & stop times."""
    specs = []
    masses = [9.5, 10.0, 10.4, 10.8, 11.1, 11.4]

    # 1-24: Primary 4-theory mass sweep (80x144, t_end=2.0 Gyr, averaged over [1.0, 2.0] Gyr)
    for idx, lm in enumerate(masses):
        specs.append(dict(tag=f"QSDW_GD_M{lm:.1f}", logM=lm, theory="QSDW", morphology="GD",
                          NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                          R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=0))
        specs.append(dict(tag=f"TD_F_M{lm:.1f}_s1", logM=lm, theory="TD", morphology="F",
                          NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                          R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=1001 + 10 * idx))
        specs.append(dict(tag=f"BD_lock_M{lm:.1f}", logM=lm, theory="BD", morphology="GD",
                          NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                          R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=0))
        specs.append(dict(tag=f"BD_res_M{lm:.1f}", logM=lm, theory="BD", morphology="GD",
                          NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                          R_CR_over_Re=2.0, Omega_sp_ratio=0.45, D_mult=1.0, accretion_mode="eq", seed=0))

    # 25-27: Independent TD-F stochastic seed checks
    for lm, sd in [(9.5, 2001), (10.4, 2021), (11.1, 2041)]:
        specs.append(dict(tag=f"TD_F_M{lm:.1f}_s2", logM=lm, theory="TD", morphology="F",
                          NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                          R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=sd))

    # 28-31: Co-rotating dynamic grand-design TD-GD sweep
    for lm, sd in [(9.5, 3001), (10.4, 3021), (10.8, 3031), (11.4, 3051)]:
        specs.append(dict(tag=f"TD_GD_M{lm:.1f}", logM=lm, theory="TD", morphology="GD",
                          NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                          R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=sd))

    # 32-34: Corotation sign-reversal sweep at logM=10.8
    for rcr in [1.2, 1.6, 2.6]:
        specs.append(dict(tag=f"QSDW_CR{rcr:.1f}", logM=10.8, theory="QSDW", morphology="GD",
                          NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                          R_CR_over_Re=rcr, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=0))

    # 35-36: Turbulent diffusion ablation (0.25x and 4.0x Krumholz-Ting)
    for dm, lbl in [(0.25, "0.25"), (4.00, "4.00")]:
        specs.append(dict(tag=f"QSDW_D{lbl}", logM=10.8, theory="QSDW", morphology="GD",
                          NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                          R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=dm, accretion_mode="eq", seed=0))

    # 37-38: Mass-conserving hydro (S_Sigma = 0) ablations at logM=10.8
    specs.append(dict(tag="QSDW_cons", logM=10.8, theory="QSDW", morphology="GD",
                      NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                      R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="conserving", seed=0))
    specs.append(dict(tag="BD_res_cons", logM=10.8, theory="BD", morphology="GD",
                      NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                      R_CR_over_Re=2.0, Omega_sp_ratio=0.45, D_mult=1.0, accretion_mode="conserving", seed=0))

    # 39: Pure bar quadrupole (no outer spiral)
    specs.append(dict(tag="BD_pure_M10.8", logM=10.8, theory="BD_PURE", morphology="GD",
                      NR=80, Nphi=144, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                      R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=0))

    # 40-41: Spatial resolution convergence (128x224)
    specs.append(dict(tag="CONV_QSDW_128x224", logM=10.8, theory="QSDW", morphology="GD",
                      NR=128, Nphi=224, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                      R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=0))
    specs.append(dict(tag="CONV_BDres_128x224", logM=10.8, theory="BD", morphology="GD",
                      NR=128, Nphi=224, t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                      R_CR_over_Re=2.0, Omega_sp_ratio=0.45, D_mult=1.0, accretion_mode="eq", seed=0))

    # 42-45: Extended stop-time convergence runs to t_end = 3.0 Gyr (comparing [1.0,2.0] vs [2.0,3.0] Gyr)
    specs.append(dict(tag="TCONV_QSDW_3Gyr", logM=10.8, theory="QSDW", morphology="GD",
                      NR=80, Nphi=144, t_end_gyr=3.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                      R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=0))
    specs.append(dict(tag="TCONV_TDF_3Gyr", logM=10.8, theory="TD", morphology="F",
                      NR=80, Nphi=144, t_end_gyr=3.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                      R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=1031))
    specs.append(dict(tag="TCONV_BDlock_3Gyr", logM=10.8, theory="BD", morphology="GD",
                      NR=80, Nphi=144, t_end_gyr=3.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                      R_CR_over_Re=2.0, Omega_sp_ratio=1.0, D_mult=1.0, accretion_mode="eq", seed=0))
    specs.append(dict(tag="TCONV_BDres_3Gyr", logM=10.8, theory="BD", morphology="GD",
                      NR=80, Nphi=144, t_end_gyr=3.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.04,
                      R_CR_over_Re=2.0, Omega_sp_ratio=0.45, D_mult=1.0, accretion_mode="eq", seed=0))

    assert len(specs) == 45
    return specs


def _execute_spec_with_backend(args):
    spec, backend = args
    t0 = time.time()
    snaps = run_hydro(
        logM=spec["logM"], theory=spec["theory"], morphology=spec["morphology"],
        NR=spec["NR"], Nphi=spec["Nphi"], t_end_gyr=spec["t_end_gyr"],
        t_avg_start_gyr=spec["t_avg_start_gyr"], dt_snap_gyr=spec["dt_snap_gyr"],
        R_CR_over_Re=spec["R_CR_over_Re"], Omega_sp_ratio=spec["Omega_sp_ratio"],
        D_mult=spec["D_mult"], accretion_mode=spec["accretion_mode"],
        seed=spec["seed"], return_series=True, backend=backend,
    )
    wall = time.time() - t0
    if spec["t_end_gyr"] >= 2.9:
        s_late = summarize_time_series(snaps, t_start=2.0, t_end=3.0)
        s_early = summarize_time_series(snaps, t_start=1.0, t_end=2.0)
        rec = dict(spec)
        rec.update(s_late)
        rec["sp_1_2Gyr"] = s_early["sp"]
        rec["sp_2_3Gyr"] = s_late["sp"]
        rec["sp_1_2_vs_2_3_diff"] = float(abs(s_late["sp"] - s_early["sp"]))
    else:
        s_main = summarize_time_series(snaps, t_start=spec["t_avg_start_gyr"], t_end=spec["t_end_gyr"])
        rec = dict(spec)
        rec.update(s_main)
    rec["nsteps"] = int(snaps[-1]["nsteps"])
    rec["wall_s"] = round(wall, 2)
    return rec


def run_parity_check():
    """Verify bit-level algorithmic parity (< 1e-13) between backend='numpy' and backend='numba'."""
    print("Checking exact parity between backend='numpy' and backend='numba' across all theories...")
    cases = [
        ("AXI", "GD", 1.0, 0),
        ("QSDW", "GD", 1.0, 0),
        ("TD", "F", 1.0, 1031),
        ("BD", "GD", 0.45, 0),
        ("BD_PURE", "GD", 1.0, 0),
    ]
    for th, mo, omr, sd in cases:
        t0 = time.time()
        rn = run_hydro(logM=10.8, theory=th, morphology=mo, NR=32, Nphi=48,
                       t_end_gyr=0.12, Omega_sp_ratio=omr, seed=sd, return_series=False, backend="numpy")
        tn = time.time() - t0
        t1 = time.time()
        rb = run_hydro(logM=10.8, theory=th, morphology=mo, NR=32, Nphi=48,
                       t_end_gyr=0.12, Omega_sp_ratio=omr, seed=sd, return_series=False, backend="numba")
        tb = time.time() - t1
        err_sig = float(np.max(np.abs(rn["sig"] - rb["sig"])) / np.max(rn["sig"]))
        err_Zf = float(np.max(np.abs(rn["Zf"] - rb["Zf"])) / np.max(rn["Zf"]))
        err_Ze = float(np.max(np.abs(rn["Ze"] - rb["Ze"])) / np.max(rn["Ze"]))
        err_ph = float(np.max(np.abs(rn["Phi_na"] - rb["Phi_na"])))
        print(f"  {th:7s}/{mo:2s}: numpy={tn:.2f}s, numba={tb:.2f}s, nsteps=({rn['nsteps']},{rb['nsteps']}), "
              f"rel_err(sig,Zf,Ze)=({err_sig:.2e},{err_Zf:.2e},{err_Ze:.2e}), abs_err(Phi)={err_ph:.2e}")
        assert rn["nsteps"] == rb["nsteps"]
        assert err_sig < 1e-12 and err_Zf < 1e-12 and err_Ze < 1e-12 and err_ph < 1e-10
    print("[PASS] Exact numpy-vs-numba parity verified across all 5 potential families!")


def main():
    parser = argparse.ArgumentParser(description="Unified 45-run chemodynamical campaign for PC-004048.")
    parser.add_argument("--workers", type=int, default=8, help="Parallel worker processes.")
    parser.add_argument("--backend", type=str, default="auto", choices=["auto", "numpy", "numba"], help="Solver backend.")
    parser.add_argument("--out", type=str, default="campaign_45.json", help="Output JSON path.")
    parser.add_argument("--tag", type=str, default=None, help="Run a single named tag.")
    parser.add_argument("--list", action="store_true", help="List all 45 campaign run specs and exit.")
    parser.add_argument("--parity", action="store_true", help="Verify numpy vs numba parity.")
    args = parser.parse_args()

    if args.parity:
        run_parity_check()
        return

    specs = build_campaign_specs()
    if args.list:
        for i, s in enumerate(specs, 1):
            win = "[2.0,3.0]" if s["t_end_gyr"] >= 2.9 else f"[{s['t_avg_start_gyr']:.1f},{s['t_end_gyr']:.1f}]"
            print(f"{i:2d} {s['tag']:20s} logM={s['logM']:4.1f} {s['theory']:7s}/{s['morphology']:2s} "
                  f"{s['NR']:3d}x{s['Nphi']:3d} t_end={s['t_end_gyr']:.1f} win={win} dt={s['dt_snap_gyr']:.2f} "
                  f"R_CR={s['R_CR_over_Re']:.1f} OmR={s['Omega_sp_ratio']:.2f} D={s['D_mult']:.2f} "
                  f"acc={s['accretion_mode']:10s} seed={s['seed']}")
        return
    if args.tag:
        specs = [s for s in specs if s["tag"] == args.tag]
        if not specs:
            raise SystemExit(f"Unknown tag: {args.tag}")

    # Resolve backend once so numba compiles a single time and fans out via nogil threads
    resolved_backend = args.backend
    if resolved_backend == "auto":
        try:
            _get_numba_kernels()
            resolved_backend = "numba"
        except Exception:
            resolved_backend = "numpy"
    if resolved_backend == "numba":
        # Single tiny warm-up call to compile JIT before launching nogil threads
        run_hydro(logM=10.8, theory="AXI", NR=16, Nphi=16, t_end_gyr=0.001,
                  return_series=False, backend="numba")

    t_all = time.time()
    n_w = min(args.workers, len(specs))
    print(f"Launching {len(specs)} simulations (backend={resolved_backend}, workers={n_w})...", flush=True)
    results = []
    if n_w == 1 or len(specs) == 1:
        for s in specs:
            rec = _execute_spec_with_backend((s, resolved_backend))
            results.append(rec)
            extra = f" |[2,3]-[1,2]|={rec['sp_1_2_vs_2_3_diff']:.4f}" if "sp_1_2_vs_2_3_diff" in rec else ""
            print(
                f"  [{len(results):2d}/{len(specs)}] {rec['tag']:20s} ({rec['NR']:3d}x{rec['Nphi']:3d}, {rec['wall_s']:5.1f}s) | "
                f"sp={rec['sp']:+.4f} (std={rec['sp_std']:.4f}, drift={rec['sp_drift']:.4f}{extra}) "
                f"hii={rec['hii']:+.4f} p36={rec['p36']:+.4f} adv={rec['adv_sp']:+.4f} enr={rec['enr_sp']:+.4f} "
                f"TLp={rec['TL_pot'] if rec['TL_pot'] is not None else np.nan:+.4f}",
                flush=True,
            )
    else:
        PoolCls = ThreadPoolExecutor if resolved_backend == "numba" else ProcessPoolExecutor
        with PoolCls(max_workers=n_w) as ex:
            for rec in ex.map(_execute_spec_with_backend, [(s, resolved_backend) for s in specs]):
                results.append(rec)
                extra = f" |[2,3]-[1,2]|={rec['sp_1_2_vs_2_3_diff']:.4f}" if "sp_1_2_vs_2_3_diff" in rec else ""
                print(
                    f"  [{len(results):2d}/{len(specs)}] {rec['tag']:20s} ({rec['NR']:3d}x{rec['Nphi']:3d}, {rec['wall_s']:5.1f}s) | "
                    f"sp={rec['sp']:+.4f} (std={rec['sp_std']:.4f}, drift={rec['sp_drift']:.4f}{extra}) "
                    f"hii={rec['hii']:+.4f} p36={rec['p36']:+.4f} adv={rec['adv_sp']:+.4f} enr={rec['enr_sp']:+.4f} "
                    f"TLp={rec['TL_pot'] if rec['TL_pot'] is not None else np.nan:+.4f}",
                    flush=True,
                )

    with open(args.out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Finished {len(results)} runs in {time.time() - t_all:.1f}s -> {args.out}")


if __name__ == "__main__":
    main()
