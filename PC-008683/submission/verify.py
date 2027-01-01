#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-008683:
"Effect of the temporary historical sea-surface warming pattern on peak warming
after all emissions cease."

Dependencies: Python stdlib + numpy + scipy only. Zero network calls, zero external files.
Embedded data provenance:
  Annual forcing series (1850-2100) for COM20, COM30, COM40 (CO2 for 4 ZECMIP-spanning
  carbon parameterizations, CH4, N2O, Halogens, O3, Volcanic, Solar, unit-scaled Aerosol,
  plus COM30 CH4/N2O concentrations for constructing COM26) and the 40x16 Sherwood et al.
  (2020) bivariate posterior table P_S20(S, F_aerh) are extracted verbatim from the public
  Sherwood, Sen Gupta & Schwartz (2022, ERL 17, 064022, DOI: 10.1088/1748-9326/ac6ff6)
  repository: https://github.com/alexsengupta/carbonator_commitment_scenarios
"""

import base64
import io
import os
import time
import zlib

os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import numpy as np
from scipy import linalg, optimize, stats

T_START = time.time()
TRAPEZOID = getattr(np, "trapezoid", None) or getattr(np, "trapz")

# ------------------------------------------------------------------------------
# EMBEDDED SHERWOOD ET AL. (2022) FORCING & S20 JOINT PDF PAYLOAD (zlib+base64 npz)
# ------------------------------------------------------------------------------
PAYLOAD_B64 = """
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
"""


def load_embedded_data():
    raw = zlib.decompress(base64.b64decode("".join(PAYLOAD_B64.split())))
    z = np.load(io.BytesIO(raw))
    return {k: z[k].astype(np.float64) if k != "yr" else z[k].astype(int) for k in z.files}


DATA = load_embedded_data()
YR = DATA["yr"]  # 1850..2100 (251)
I1870 = (YR >= 1861) & (YR <= 1880)
I2012 = (YR >= 2006) & (YR <= 2018)
I2020 = int(np.where(YR == 2020)[0][0])
F2X = 5.35 * np.log(2.0)  # 3.708337 W m^-2 (Sherwood 2022 Eq. A.13)
DAER_UNIT_0618 = float(DATA["R_AER_unit"][0, I2012].mean() - DATA["R_AER_unit"][0, I1870].mean())


def build_scenario_forcing(t_cut):
    """Return (F_nonaer[4, 251], R_aer_unit[251]) for cutoff year t_cut in {2020, 2026, 2030, 2040}."""
    if t_cut in (2020, 2030, 2040):
        idx = {2020: 0, 2030: 1, 2040: 2}[t_cut]
        Fn = (DATA["R_CO2"][:, idx, :] + DATA["R_CH4"][idx] + DATA["R_N2O"][idx]
              + DATA["R_Halo"][idx] + DATA["R_O3"][idx] + DATA["R_Volc"][idx] + DATA["R_Sol"][idx])
        return Fn.copy(), DATA["R_AER_unit"][idx].copy()
    elif t_cut == 2026:
        # Constant 2020 emissions through 2025 (matching COM30), abrupt zeroing at 2026
        ic = int(np.where(YR == 2026)[0][0])
        R_co2_26 = DATA["R_CO2"][:, 1, :].copy()
        dCO2_20 = DATA["R_CO2"][:, 0, 170:] - DATA["R_CO2"][:, 0, 170:171]
        dCO2_30 = DATA["R_CO2"][:, 1, 180:] - DATA["R_CO2"][:, 1, 180:181]
        n_post = len(YR) - ic
        d20 = dCO2_20[:, :n_post]
        d30_ext = np.hstack([dCO2_30, dCO2_30[:, -1:] + (dCO2_20[:, 71:n_post] - dCO2_20[:, 70:71]) * 1.15])
        R_co2_26[:, ic:] = R_co2_26[:, ic:ic + 1] + 0.4 * d20 + 0.6 * d30_ext
        # Exact Sherwood 2022 Eqs. (A.11)-(A.12), (A.14) nonlinear CH4 decay
        C_ch4_pi = 791.0
        C_ch4_26 = DATA["C_CH4_30"].copy()
        c = C_ch4_26[ic]
        dt = 1.0 / 12.0
        for k in range(ic, len(YR) - 1):
            for _ in range(12):
                tau_c = 7.8865 * (C_ch4_pi / (c + C_ch4_pi)) ** (-0.1538)
                c = c - dt * c / tau_c
            C_ch4_26[k + 1] = c
        R_ch4_26 = 0.0316 * (np.sqrt(C_ch4_pi + C_ch4_26) - np.sqrt(C_ch4_pi))
        # Exact Sherwood 2022 Eq. (A.16) N2O decay (tau = 109 yr)
        C_n2o_pi = 275.4251
        C_n2o_26 = DATA["C_N2O_30"].copy()
        C_n2o_26[ic:] = C_n2o_26[ic] * np.exp(-(YR[ic:] - 2026.0) / 109.0)
        R_n2o_26 = 0.12 * (np.sqrt(C_n2o_pi + C_n2o_26) - np.sqrt(C_n2o_pi))
        R_o3_26 = DATA["R_O3"][1].copy()
        R_o3_26[ic:] = 0.0
        R_aer_26 = DATA["R_AER_unit"][1].copy()
        R_aer_26[ic:] = 0.0
        Fn = (R_co2_26 + R_ch4_26 + R_n2o_26 + DATA["R_Halo"][1]
              + R_o3_26 + DATA["R_Volc"][1] + DATA["R_Sol"][1])
        return Fn, R_aer_26
    raise ValueError(f"Unsupported cutoff year: {t_cut}")


def run_s22_cn(F_ann, L, g, Cs, Co, t_cut=None, substeps=6):
    """
    Unconditionally A-stable Crank-Nicolson integrator for Sherwood et al. (2022) Eqs. (A.1)-(A.2):
      Cs * dTu/dt = F - L*Tu - g*(Tu - To),  Co * dTo/dt = g*(Tu - To),  Ts = 1.11 * Tu.
    Eliminates explicit-Euler instability at small Cs (down to 0.2 W yr m^-2 K^-1).
    """
    N, nt = F_ann.shape
    h = 1.0 / substeps
    a = (L + g) / Cs
    b = g / Cs
    c = g / Co
    m11 = 1.0 + 0.5 * h * a
    m12 = -0.5 * h * b
    m21 = -0.5 * h * c
    m22 = 1.0 + 0.5 * h * c
    det = m11 * m22 - m12 * m21
    inv11 = m22 / det
    inv12 = -m12 / det
    inv21 = -m21 / det
    inv22 = m11 / det
    r11 = 1.0 - 0.5 * h * a
    r12 = 0.5 * h * b
    r21 = 0.5 * h * c
    r22 = 1.0 - 0.5 * h * c
    hc = h / Cs
    Tu = np.zeros(N)
    To = np.zeros(N)
    Ts = np.zeros((N, nt))
    To_out = np.zeros((N, nt))
    for k in range(nt - 1):
        F0 = F_ann[:, k]
        F1 = F_ann[:, k + 1]
        is_step = (t_cut is not None) and (YR[k] == t_cut - 1)
        for s in range(substeps):
            Fmid = F0 if is_step else F0 + ((s + 0.5) / substeps) * (F1 - F0)
            y1 = r11 * Tu + r12 * To + hc * Fmid
            y2 = r21 * Tu + r22 * To
            Tu = inv11 * y1 + inv12 * y2
            To = inv21 * y1 + inv22 * y2
        Ts[:, k + 1] = 1.11 * Tu
        To_out[:, k + 1] = To
    return Ts, To_out


def build_unforced_shape(t_cut, onset_start=1980, onset_end=2006, waning_post2014=0.0):
    """Smooth ramp emerging post-1980 (Andrews et al. 2022 Sec. 3.2), optionally waning post-2014."""
    u = np.zeros(len(YR), dtype=float)
    mr = (YR > onset_start) & (YR < onset_end)
    u[mr] = 0.5 * (1.0 - np.cos(np.pi * (YR[mr] - onset_start) / (onset_end - onset_start)))
    u[YR >= onset_end] = 1.0
    if waning_post2014 > 0.0:
        mw = (YR > 2014) & (YR <= t_cut)
        u[mw] = 1.0 - waning_post2014 * np.minimum(1.0, (YR[mw] - 2014.0) / 6.0)
        u[YR > t_cut] = u[YR == t_cut][0]
    return u


def run_explicit_ebm(F_nonaer, F_aer, lam_lt, gamma, Cu, Cd,
                     P_ref_target, f_forced, f_aer_pat, tau_u, tau_f, tau_fa,
                     t_cut=2020, substeps=4, stochastic_ou=False, sigma_ou=0.30, rng=None,
                     waning_post2014=0.0, onset_start=1980, onset_end=2006,
                     return_states=False, return_post_init=False, nt_stop=None):
    """
    3-state explicit pattern-effect energy balance model in GMST units:
      Cu * dT/dt  = F(t) - lam_lt * T - gamma * (T - Td) + P_u(t) + P_f1(t) + P_f2(t)
      Cd * dTd/dt = gamma * (T - Td)
      tau_f * dTp/dt = T - Tp,   P_f1(t) = -alpha_f * (T - Tp)
      tau_fa * dP_f2/dt = beta_a * F_aer(t) - P_f2(t)
    Exact energy conservation: N(t) = Cu*dT/dt + Cd*dTd/dt = F(t) - lam_lt*T + P(t).
    """
    N, nt_full = F_nonaer.shape
    nt = nt_full if nt_stop is None else nt_stop
    dt = 1.0 / substeps
    ic = int(np.where(YR == t_cut)[0][0])

    # 1. Unforced component P_u(t)
    u_hist = build_unforced_shape(t_cut, onset_start=onset_start, onset_end=onset_end, waning_post2014=waning_post2014)
    u_ref_diff = float(u_hist[I2012].mean() - u_hist[I1870].mean())
    P_u_target = (1.0 - f_forced) * P_ref_target
    P_u = np.zeros((N, nt))
    n_pre = min(ic + 1, nt)
    P_u[:, :n_pre] = (P_u_target / u_ref_diff)[:, None] * u_hist[None, :n_pre]
    if nt > ic + 1:
        t_post = YR[ic:nt] - t_cut
        if not stochastic_ou:
            P_u[:, ic:nt] = P_u[:, ic:ic + 1] * np.exp(-t_post[None, :] / tau_u[:, None])
        else:
            phi = np.exp(-1.0 / tau_u)
            sig_step = sigma_ou * np.sqrt(1.0 - phi ** 2)
            for k in range(ic, nt - 1):
                P_u[:, k + 1] = phi * P_u[:, k] + sig_step * rng.standard_normal(N)

    # 2. Aerosol-forced component P_f2(t)
    P_f2_target = f_forced * f_aer_pat * P_ref_target
    P_f2 = np.zeros((N, nt))
    if np.any(np.abs(P_f2_target) > 1e-12):
        dFaer = F_aer[:, I2012].mean(axis=1) - F_aer[:, I1870].mean(axis=1)
        safe_dFaer = np.where(np.abs(dFaer) > 1e-4, dFaer, -1.0)
        u_aer = F_aer[:, :nt] / safe_dFaer[:, None]
        p2_unit = np.zeros((N, nt))
        p2_cur = np.zeros(N)
        for k in range(nt - 1):
            a0 = u_aer[:, k]
            a1 = u_aer[:, k + 1]
            is_step = (YR[k] == t_cut - 1)
            for s in range(substeps):
                a_now = a0 if is_step else a0 + ((s + 0.5) / substeps) * (a1 - a0)
                p2_cur = p2_cur + dt * (a_now - p2_cur) / tau_fa
            p2_unit[:, k + 1] = p2_cur
        p2_ref = p2_unit[:, I2012[:nt]].mean(axis=1) - p2_unit[:, I1870[:nt]].mean(axis=1)
        P_f2 = (P_f2_target / np.maximum(p2_ref, 1e-6))[:, None] * p2_unit

    # 3. GHG thermal-disequilibrium forced component P_f1(t) = -alpha_f * (T - Tp)
    P_f1_target = f_forced * (1.0 - f_aer_pat) * P_ref_target
    F_eff = F_nonaer[:, :nt] + F_aer[:, :nt] + P_u + P_f2
    alpha_f = np.zeros(N)
    has_f1 = np.abs(P_f1_target) > 1e-12
    if np.any(has_f1):
        alpha_f[has_f1] = np.clip(
            -P_f1_target[has_f1] / np.maximum(1.03 * tau_f[has_f1] / (tau_f[has_f1] + 35.0), 0.1),
            -0.8, 4.0,
        )

    def integrate_3state(alpha_vec, nt_run, sub_idx=None):
        if sub_idx is None:
            Fe, l_v, g_v, cu_v, cd_v, tf_v, av = F_eff, lam_lt, gamma, Cu, Cd, tau_f, alpha_vec
            n_loc = N
        else:
            Fe = F_eff[sub_idx]
            l_v, g_v, cu_v, cd_v, tf_v, av = (
                lam_lt[sub_idx], gamma[sub_idx], Cu[sub_idx], Cd[sub_idx], tau_f[sub_idx], alpha_vec[sub_idx]
            )
            n_loc = len(sub_idx)
        T = np.zeros(n_loc)
        Td = np.zeros(n_loc)
        Tp = np.zeros(n_loc)
        T_out = np.zeros((n_loc, nt_run))
        Td_out = np.zeros((n_loc, nt_run))
        Tp_out = np.zeros((n_loc, nt_run))
        N_out = np.zeros((n_loc, nt_run))
        int_N_acc = np.zeros(n_loc)
        inv_Cu = 1.0 / cu_v
        inv_Cd = 1.0 / cd_v
        inv_tf = 1.0 / tf_v
        half_dt = 0.5 * dt
        for k in range(nt_run - 1):
            F0 = Fe[:, k]
            F1 = Fe[:, k + 1]
            dF = F1 - F0
            is_step = (YR[k] == t_cut - 1)
            for s in range(substeps):
                F_now = F0 if is_step else F0 + (s / substeps) * dF
                F_mid = F0 if is_step else F0 + ((s + 0.5) / substeps) * dF
                dT1 = (F_now - l_v * T - g_v * (T - Td) - av * (T - Tp)) * inv_Cu
                dTd1 = g_v * (T - Td) * inv_Cd
                dTp1 = (T - Tp) * inv_tf
                Tm = T + half_dt * dT1
                Tdm = Td + half_dt * dTd1
                Tpm = Tp + half_dt * dTp1
                N_mid = F_mid - l_v * Tm - av * (Tm - Tpm)
                dT2 = (N_mid - g_v * (Tm - Tdm)) * inv_Cu
                dTd2 = g_v * (Tm - Tdm) * inv_Cd
                dTp2 = (Tm - Tpm) * inv_tf
                T = T + dt * dT2
                Td = Td + dt * dTd2
                Tp = Tp + dt * dTp2
                int_N_acc = int_N_acc + dt * N_mid
            T_out[:, k + 1] = T
            Td_out[:, k + 1] = Td
            Tp_out[:, k + 1] = Tp
            N_out[:, k + 1] = Fe[:, k + 1] - l_v * T - av * (T - Tp)
        return T_out, Td_out, Tp_out, N_out, int_N_acc

    # Calibrate alpha_f over 1850-2019 (2 fixed-point iterations on active subset only)
    if np.any(has_f1):
        nt_hist = int(np.where(YR == 2019)[0][0]) + 1
        idx_f1 = np.where(has_f1)[0]
        for _ in range(2):
            Th, _, Tph, _, _ = integrate_3state(alpha_f, nt_hist, sub_idx=idx_f1)
            dT_diff = ((Th[:, I2012[:nt_hist]] - Tph[:, I2012[:nt_hist]]).mean(axis=1)
                       - (Th[:, I1870[:nt_hist]] - Tph[:, I1870[:nt_hist]]).mean(axis=1))
            alpha_f[idx_f1] = np.clip(
                np.where(dT_diff > 0.05, -P_f1_target[idx_f1] / np.maximum(dT_diff, 0.05), 0.0),
                -1.0, 5.0,
            )

    T_out, Td_out, Tp_out, N_out, int_N_acc = integrate_3state(alpha_f, nt)
    P_tot = P_u + P_f2 - alpha_f[:, None] * (T_out - Tp_out)
    if return_post_init:
        if nt < nt_full:
            assert not np.any(np.abs(P_f2_target) > 1e-12)
        post_init = dict(
            F_det_post=F_nonaer[:, ic:] + F_aer[:, ic:] + (P_f2[:, ic:] if nt == nt_full else 0.0),
            T_pre_max=T_out[:, :ic + 1].max(axis=1),
            T_tc=T_out[:, ic],
            Td_tc=Td_out[:, ic],
            Tp_tc=Tp_out[:, ic],
            T_1870=T_out[:, I1870[:nt]].mean(axis=1),
            P_u_tc=P_u[:, ic],
            alpha_f=alpha_f,
        )
        return T_out, N_out, P_tot, alpha_f, post_init
    if return_states:
        return T_out, Td_out, Tp_out, N_out, P_tot, alpha_f, int_N_acc
    return T_out, N_out, P_tot, alpha_f


def run_ou_post_cutoff(F_det_post, T_pre_max, T_tc, Td_tc, Tp_tc, P_u_tc,
                       lam_v, gam_v, cu_v, cd_v, tf_v, alpha_f, tau_u,
                       sigma_ou, rng, substeps=2):
    """Matched post-cutoff 3-state RK2 midpoint OU integrator reproducing full 251-yr run_explicit_ebm."""
    N, n_post = F_det_post.shape
    phi = np.exp(-1.0 / tau_u)
    sig_step = sigma_ou * np.sqrt(1.0 - phi ** 2)
    T = T_tc.copy()
    Td = Td_tc.copy()
    Tp = Tp_tc.copy()
    Pu = P_u_tc.copy()
    Tmax = T_pre_max.copy()
    dt = 1.0 / substeps
    half_dt = 0.5 * dt
    inv_Cu = 1.0 / cu_v
    inv_Cd = 1.0 / cd_v
    has_af = bool(np.any(np.abs(alpha_f) > 1e-15))
    inv_tf = 1.0 / tf_v if has_af else None
    for kp in range(n_post - 1):
        Pu_next = phi * Pu + sig_step * rng.standard_normal(N)
        F0 = F_det_post[:, kp] + Pu
        dF = (F_det_post[:, kp + 1] + Pu_next) - F0
        if has_af:
            for s in range(substeps):
                F_now = F0 + (s / substeps) * dF
                F_mid = F0 + ((s + 0.5) / substeps) * dF
                dT1 = (F_now - lam_v * T - gam_v * (T - Td) - alpha_f * (T - Tp)) * inv_Cu
                dTd1 = gam_v * (T - Td) * inv_Cd
                dTp1 = (T - Tp) * inv_tf
                Tm = T + half_dt * dT1
                Tdm = Td + half_dt * dTd1
                Tpm = Tp + half_dt * dTp1
                N_mid = F_mid - lam_v * Tm - alpha_f * (Tm - Tpm)
                T = T + dt * (N_mid - gam_v * (Tm - Tdm)) * inv_Cu
                Td = Td + dt * gam_v * (Tm - Tdm) * inv_Cd
                Tp = Tp + dt * (Tm - Tpm) * inv_tf
        else:
            for s in range(substeps):
                F_now = F0 + (s / substeps) * dF
                F_mid = F0 + ((s + 0.5) / substeps) * dF
                dT1 = (F_now - lam_v * T - gam_v * (T - Td)) * inv_Cu
                dTd1 = gam_v * (T - Td) * inv_Cd
                Tm = T + half_dt * dT1
                Tdm = Td + half_dt * dTd1
                N_mid = F_mid - lam_v * Tm
                T = T + dt * (N_mid - gam_v * (Tm - Tdm)) * inv_Cu
                Td = Td + dt * gam_v * (Tm - Tdm) * inv_Cd
        Pu = Pu_next
        Tmax = np.maximum(Tmax, T)
    return Tmax, T


def run_ou_ensemble(post_init, lam_v, gam_v, cu_v, cd_v, tf_v, tau_u,
                    sigma_ou, base_seed, K=8, substeps=2):
    """Run K independent post-cutoff OU realizations per parameter draw using seeds base_seed..base_seed+K-1."""
    N = len(lam_v)
    tms = np.empty((K, N))
    t21s = np.empty((K, N))
    for r in range(K):
        tms[r], t21s[r] = run_ou_post_cutoff(
            post_init["F_det_post"], post_init["T_pre_max"], post_init["T_tc"],
            post_init["Td_tc"], post_init["Tp_tc"], post_init["P_u_tc"],
            lam_v, gam_v, cu_v, cd_v, tf_v, post_init["alpha_f"], tau_u,
            sigma_ou, np.random.default_rng(base_seed + r), substeps=substeps
        )
    return tms, t21s


def run_unforced_post_cutoff(F_base_post, P_u_tc, T_pre_max, T_tc, Td_tc,
                             lam_v, gam_v, cu_v, cd_v, tau_u_scalar, t_cut=2020, substeps=2):
    """Matched post-cutoff 2-state midpoint integrator for pure-unforced (f_forced=0) decay."""
    ic = int(np.where(YR == t_cut)[0][0])
    t_post = YR[ic:] - t_cut
    N, n_post = F_base_post.shape
    dt = 1.0 / substeps
    h2 = 0.5 * dt
    inv_Cu = 1.0 / cu_v
    inv_Cd = 1.0 / cd_v
    # Exact algebraic composition of `substeps` RK2 midpoint substeps into a 1-year linear map
    a = (lam_v + gam_v) * inv_Cu
    b = gam_v * inv_Cu
    c = gam_v * inv_Cd
    s11 = 1.0 - dt * a + (dt * h2) * (a * a + b * c)
    s12 = dt * b - (dt * h2) * b * (a + c)
    s21 = dt * c - (dt * h2) * c * (a + c)
    s22 = 1.0 - dt * c + (dt * h2) * c * (b + c)
    bn1 = -(dt * h2) * a * inv_Cu
    bm1 = dt * inv_Cu
    bn2 = (dt * h2) * c * inv_Cu
    M11 = np.ones(N)
    M12 = np.zeros(N)
    M21 = np.zeros(N)
    M22 = np.ones(N)
    B10 = np.zeros(N)
    B11 = np.zeros(N)
    B20 = np.zeros(N)
    B21 = np.zeros(N)
    for s in range(substeps):
        w_now1 = s / substeps
        w_now0 = 1.0 - w_now1
        w_mid1 = (s + 0.5) / substeps
        w_mid0 = 1.0 - w_mid1
        c10 = bn1 * w_now0 + bm1 * w_mid0
        c11 = bn1 * w_now1 + bm1 * w_mid1
        c20 = bn2 * w_now0
        c21 = bn2 * w_now1
        nM11 = s11 * M11 + s12 * M21
        nM12 = s11 * M12 + s12 * M22
        nM21 = s21 * M11 + s22 * M21
        nM22 = s21 * M12 + s22 * M22
        nB10 = s11 * B10 + s12 * B20 + c10
        nB11 = s11 * B11 + s12 * B21 + c11
        nB20 = s21 * B10 + s22 * B20 + c20
        nB21 = s21 * B11 + s22 * B21 + c21
        M11, M12, M21, M22 = nM11, nM12, nM21, nM22
        B10, B11, B20, B21 = nB10, nB11, nB20, nB21
    exp_t = np.exp(-t_post / tau_u_scalar)
    T = T_tc.copy()
    Td = Td_tc.copy()
    Tmax = T_pre_max.copy()
    F0 = F_base_post[:, 0] + P_u_tc * exp_t[0]
    for k in range(n_post - 1):
        F1 = F_base_post[:, k + 1] + P_u_tc * exp_t[k + 1]
        Tn = M11 * T + M12 * Td + B10 * F0 + B11 * F1
        Tdn = M21 * T + M22 * Td + B20 * F0 + B21 * F1
        T, Td, F0 = Tn, Tdn, F1
        Tmax = np.maximum(Tmax, T)
    return Tmax, T


def audit_3state_poles(label, lam_v, gam_v, cu_v, cd_v, tf_v, af_v, require_all_pr=False):
    """Verify exact 3x3 state-matrix eigenvalues and Routh-Hurwitz margins across ensemble members."""
    neg = af_v < 0.0
    n_neg = int(np.sum(neg))
    frac_neg = 100.0 * float(np.mean(neg))
    lam_plus_af = lam_v + af_v
    frac_pr_all = 100.0 * float(np.mean(lam_plus_af > 0.0))
    frac_pr_neg = 100.0 * float(np.mean(lam_plus_af[neg] > 0.0)) if n_neg > 0 else 100.0
    n_viol = int(np.sum(lam_plus_af <= 0.0))
    min_sum = float(np.min(lam_plus_af))
    # Exact Routh-Hurwitz criterion for monic cubic det(sI - A_3) = s^3 + c2*s^2 + c1*s + c0
    a_v = gam_v / cd_v
    b_v = 1.0 / tf_v
    c2_v = a_v + b_v + (lam_v + gam_v + af_v) / cu_v
    c1_v = a_v * b_v + (lam_v * (a_v + b_v) + gam_v * b_v + af_v * a_v) / cu_v
    c0_v = (lam_v * a_v * b_v) / cu_v
    rh_v = c2_v * c1_v - c0_v
    min_c2 = float(np.min(c2_v))
    min_rh = float(np.min(rh_v))
    if n_neg > 0:
        A = np.zeros((n_neg, 3, 3))
        A[:, 0, 0] = -(lam_v[neg] + gam_v[neg] + af_v[neg]) / cu_v[neg]
        A[:, 0, 1] = gam_v[neg] / cu_v[neg]
        A[:, 0, 2] = af_v[neg] / cu_v[neg]
        A[:, 1, 0] = gam_v[neg] / cd_v[neg]
        A[:, 1, 1] = -gam_v[neg] / cd_v[neg]
        A[:, 2, 0] = 1.0 / tf_v[neg]
        A[:, 2, 2] = -1.0 / tf_v[neg]
        eigs = np.linalg.eigvals(A)
        max_re = float(np.max(np.real(eigs)))
        n_unst = int(np.sum(np.max(np.real(eigs), axis=1) >= 0.0))
    else:
        max_re, n_unst = -np.inf, 0
    print(f"  Pole audit [{label:24s}]: neg alpha_f={n_neg}/{len(af_v)} ({frac_neg:.2f}%), "
          f"lam_lt+alpha_f>0: {frac_pr_all:.2f}% all / {frac_pr_neg:.2f}% neg (viol={n_viol}, min={min_sum:+.4f}), "
          f"min(c2*c1-c0)={min_rh:.2e}, max Re(pole)={max_re:.4e} yr^-1, unstable={n_unst}")
    assert n_unst == 0 and max_re < -1e-4 and min_c2 > 0.0 and min_rh > 0.0
    if require_all_pr:
        assert n_viol == 0
    return n_neg, frac_neg, max_re, min_rh


def importance_weights(T, N, dT_obs=1.03, sig_T=0.10, N_obs=0.79, sig_N=0.16):
    nt_loc = T.shape[1]
    dTm = T[:, I2012[:nt_loc]].mean(axis=1) - T[:, I1870[:nt_loc]].mean(axis=1)
    Nm = N[:, I2012[:nt_loc]].mean(axis=1)
    lw = -0.5 * ((dTm - dT_obs) / sig_T) ** 2 - 0.5 * ((Nm - N_obs) / sig_N) ** 2
    lw -= lw.max()
    w = np.exp(lw)
    w /= w.sum()
    ess = 1.0 / np.sum(w ** 2)
    return w, ess, dTm, Nm


def wq(x, w, q):
    idx = np.argsort(x)
    return float(np.interp(q, np.cumsum(w[idx]), x[idx]))


def wmean(x, w):
    return float(np.sum(w * x))


def wsd(x, w):
    mu = np.sum(w * x)
    return float(np.sqrt(np.sum(w * (x - mu) ** 2)))


def wcorr(x, y, w):
    mx, my = np.sum(w * x), np.sum(w * y)
    cov = np.sum(w * (x - mx) * (y - my))
    return float(cov / np.sqrt(np.sum(w * (x - mx) ** 2) * np.sum(w * (y - my) ** 2)))


def is_prob_se(ind_per_draw, w):
    """Asymptotic importance-sampling probability (%) and SE (%): sqrt(sum w_i^2 (I_i - p)^2)."""
    p = float(np.sum(w * ind_per_draw))
    se = float(np.sqrt(np.sum((w ** 2) * (ind_per_draw - p) ** 2)))
    return 100.0 * p, 100.0 * se


def block_median_se(x, w, n_blocks=10):
    """B-block stratified SE for weighted medians (supports 1D (N,) or 2D (K, N) OU arrays)."""
    is_2d = (x.ndim == 2)
    N = x.shape[1] if is_2d else len(x)
    K = x.shape[0] if is_2d else 1
    bs = N // n_blocks
    meds = np.empty(n_blocks)
    for b in range(n_blocks):
        s, e = b * bs, (b + 1) * bs
        wb = w[s:e] / w[s:e].sum()
        if is_2d:
            meds[b] = wq(x[:, s:e].ravel(), np.tile(wb, K) / K, 0.5)
        else:
            meds[b] = wq(x[s:e], wb, 0.5)
    return float(np.std(meds, ddof=1) / np.sqrt(n_blocks))


def summarize_ou_ensemble(tms, t21s, post_init, w, compute_se=False, n_blocks=10):
    """Summarize K-realization pooled OU distribution with asymptotic IS probability SE and block median SE."""
    K = tms.shape[0]
    w_pool = np.tile(w, K) / K
    t1870 = post_init["T_1870"]
    t_tc = post_init["T_tc"]
    med = wq(tms.ravel(), w_pool, 0.5)
    med_1870 = wq((tms - t1870[None, :]).ravel(), w_pool, 0.5)
    med_da = wq((tms - t_tc[None, :]).ravel(), w_pool, 0.5)
    med_2100 = wq(t21s.ravel(), w_pool, 0.5)
    sd_pool = wsd(tms.ravel(), w_pool)
    i15 = np.mean(tms > 1.5, axis=0)
    i20 = np.mean(tms > 2.0, axis=0)
    p15, se_p15 = is_prob_se(i15, w)
    p20, se_p20 = is_prob_se(i20, w)
    p20_seeds = np.array([100.0 * float(np.sum(w * (tms[r] > 2.0))) for r in range(K)])
    se_med = block_median_se(tms, w, n_blocks=n_blocks) if compute_se else 0.0
    return dict(
        med=med, med_1870=med_1870, dt_add=med_da, p15=p15, p20=p20,
        t2100=med_2100, sd=sd_pool, se_med=se_med, se_p15=se_p15, se_p20=se_p20,
        p20_seeds=p20_seeds, i15=i15, i20=i20,
    )


# ==============================================================================
# SECTION 1: CALIBRATION CROSS-CHECKS (ZHOU 2021 & SHERWOOD 2022 FROM SCRATCH)
# ==============================================================================
print("=" * 88)
print("SECTION 1: PUBLISHED BASELINE CALIBRATION CROSS-CHECKS")
print("=" * 88)

# 1A. Zhou et al. (2021) Eqs. (8)-(13)
F_ref_z, dF_1020_z, N_ref_z, dT_ref_z, F_LLCF_z = 2.16, 0.30, 0.71, 0.77, 3.00
print("\n[1A] Zhou et al. (2021) Nat. Clim. Change 11, 132-136 Eqs. (8)-(13):")
z_results = {}
for lbl, Pz in [("P=0 (no pattern effect)", 0.0), ("HadISST (P=-0.33)", -0.33), ("AMIP-piForcing (P=-0.63)", -0.63)]:
    lam_z = (F_ref_z - N_ref_z + Pz) / dT_ref_z
    dTa_z = dT_ref_z + (N_ref_z + dF_1020_z - Pz) / lam_z
    dTc_z = F_LLCF_z / lam_z
    z_results[Pz] = (lam_z, dTa_z, dTc_z)
    print(f"  {lbl:28s}: lam_lt = {lam_z:.2f} W m^-2 K^-1 | dT_a = {dTa_z:.2f} K | dT_c = {dTc_z:.2f} K")
lam0_z, dTa0_z, _ = z_results[0.0]
lam1_z, dTa1_z, _ = z_results[-0.63]
dTa_ind_z = dT_ref_z + (N_ref_z + dF_1020_z) / lam1_z
print(f"  Direct/indirect split (P=-0.63): {dTa0_z:.2f} + {dTa_ind_z - dTa0_z:.2f} (indirect) "
      f"+ {dTa1_z - dTa_ind_z:.2f} (direct) = {dTa1_z:.2f} K (Zhou21: 1.31 + 0.41 + 0.59 = 2.31 K)")
assert abs(dTa0_z - 1.31) < 0.01 and abs(dTa1_z - 2.31) < 0.01
assert abs(z_results[-0.33][1] - 1.69) < 0.01 and abs(z_results[-0.63][2] - 2.82) < 0.02

# 1B. Sherwood et al. (2022) From-Scratch Reproduction (Model S22)
print("\n[1B] Sherwood et al. (2022) ERL 17, 064022 From-Scratch Reproduction (Model S22):")
rng_s22 = np.random.default_rng(2022)
N_S22 = 25000
P_s20_norm = DATA["P_s20"] / DATA["P_s20"].sum()
flat_s22 = rng_s22.choice(P_s20_norm.size, size=N_S22, p=P_s20_norm.ravel())
i_e22, i_a22 = np.unravel_index(flat_s22, P_s20_norm.shape)
S_s22 = np.clip(DATA["ecs_grid"][i_e22] + rng_s22.uniform(-0.1, 0.1, N_S22), 1.3, 8.0)
Faer_s22 = DATA["arf_grid"][i_a22] + rng_s22.uniform(-0.1, 0.1, N_S22)
L_s22 = 1.11 * F2X / S_s22
cp_s22 = rng_s22.integers(0, 4, N_S22)

Fn20_4, Raer20 = build_scenario_forcing(2020)
nt_hist = int(np.where(YR == 2019)[0][0]) + 1
F_hist_s22 = Fn20_4[cp_s22, :nt_hist] + (Faer_s22 / DAER_UNIT_0618)[:, None] * Raer20[None, :nt_hist]

g_s22 = np.zeros(N_S22)
Cs_s22 = np.zeros(N_S22)
Co_s22 = np.zeros(N_S22)
done_s22 = np.zeros(N_S22, dtype=bool)
for _ in range(60):
    rem = np.where(~done_s22)[0]
    if len(rem) == 0:
        break
    gt = rng_s22.uniform(0.02, 2.32, len(rem))
    Cst = rng_s22.uniform(0.2, 17.0, len(rem))
    Cot = rng_s22.uniform(26.0, 290.0, len(rem))
    Tsh, _ = run_s22_cn(F_hist_s22[rem], L_s22[rem], gt, Cst, Cot, substeps=4)
    dTh = Tsh[:, I2012[:nt_hist]].mean(axis=1) - Tsh[:, I1870[:nt_hist]].mean(axis=1)
    ok = (dTh >= 0.89) & (dTh <= 1.17)
    idx_ok = rem[ok]
    g_s22[idx_ok] = gt[ok]
    Cs_s22[idx_ok] = Cst[ok]
    Co_s22[idx_ok] = Cot[ok]
    done_s22[idx_ok] = True

m_s22 = done_s22
tau_f_s22 = Co_s22[m_s22] / g_s22[m_s22]
print(f"  Rejection-sampled S22 ensemble: {np.sum(m_s22)}/{N_S22} ({100*np.mean(m_s22):.2f}%) accepted")
print(f"  S22 ocean posterior medians: gamma = {np.median(g_s22[m_s22]):.3f} W m^-2 K^-1 "
      f"[17-83%: {np.percentile(g_s22[m_s22],17):.2f}-{np.percentile(g_s22[m_s22],83):.2f}], "
      f"c_u = {np.median(Cs_s22[m_s22]):.2f}, c_l = {np.median(Co_s22[m_s22]):.1f} W yr m^-2 K^-1 "
      f"(median c_l/gamma = {np.median(tau_f_s22):.1f} yr; ratio of medians = {np.median(Co_s22[m_s22])/np.median(g_s22[m_s22]):.1f} yr)")

s22_cache = {}
for tc in (2020, 2026, 2030, 2040):
    Fnc, Raerc = build_scenario_forcing(tc)
    F_tot_c = Fnc[cp_s22[m_s22]] + (Faer_s22[m_s22] / DAER_UNIT_0618)[:, None] * Raerc[None, :]
    Tsc, Toc = run_s22_cn(F_tot_c, L_s22[m_s22], g_s22[m_s22], Cs_s22[m_s22], Co_s22[m_s22], t_cut=tc, substeps=4)
    tm = Tsc.max(axis=1)
    t1870 = Tsc[:, I1870].mean(axis=1)
    tm_1870 = tm - t1870
    dt_add = tm - Tsc[:, YR == tc].ravel()
    t2100 = Tsc[:, -1]
    ypk = YR[Tsc.argmax(axis=1)]
    s22_cache[tc] = (tm, tm_1870, dt_add, t2100, ypk, t1870)
    if tc == 2020:
        E_s22 = (Cs_s22[m_s22, None] * np.gradient(Tsc / 1.11, 1.0, axis=1)
                 + Co_s22[m_s22, None] * np.gradient(Toc, 1.0, axis=1))
        E_s22_0618 = E_s22[:, I2012].mean(axis=1)
        dE_s22 = E_s22_0618 - E_s22[:, I1870].mean(axis=1)
        print(f"  S22 combined energy sink E_S22 = c_u*dTu/dt + c_l*dTl/dt (2006-2018): E_S22 = {np.median(E_s22_0618):.3f} W m^-2 "
              f"[17-83%: {np.percentile(E_s22_0618,17):.2f}-{np.percentile(E_s22_0618,83):.2f}] "
              f"(dE = {np.median(dE_s22):.3f}; represents N_phys + TOA pattern loss -P_eff per Sherwood 2022 Sec. 2)")
        print(f"  S22 preindustrial volcanic baseline T(1861-1880) = {np.median(t1870):+.3f} K (rel 1850)")
        assert 1.05 < np.median(E_s22_0618) < 1.30
        # Physical anatomy of Model S22's deterministic T_peak > 2.0 C tail at COM20
        gm_s22, fm_s22, sm_s22 = g_s22[m_s22], Faer_s22[m_s22], S_s22[m_s22]
        hi_aer_s22 = fm_s22 < -1.1
        tail_s22 = tm > 2.0
        frac_low_all = float(np.mean(gm_s22 < 0.67))
        frac_low_hi = float(np.mean(gm_s22[hi_aer_s22] < 0.67))
        frac_low_tail = float(np.mean(gm_s22[tail_s22] < 0.67))
        med_g_tail = float(np.median(gm_s22[tail_s22]))
        print(f"  S22 2.0 C tail anatomy (COM20):")
        print(f"    Overall S22 (n={len(gm_s22)}): med gamma={np.median(gm_s22):.3f} W m^-2 K^-1, frac(gamma<0.67)={100*frac_low_all:.1f}%")
        print(f"    Strong-aerosol S22 (Faer<-1.1, n={int(np.sum(hi_aer_s22))}): med gamma={np.median(gm_s22[hi_aer_s22]):.3f}, frac(gamma<0.67)={100*frac_low_hi:.1f}%")
        print(f"    S22 T_peak>2.0 C tail (n={int(np.sum(tail_s22))}, {100*np.mean(tail_s22):.2f}%): med gamma={med_g_tail:.3f} W m^-2 K^-1 "
              f"(eff eps=gamma/0.67={med_g_tail/0.67:.2f}), frac(gamma<0.67)={100*frac_low_tail:.1f}%, "
              f"med Faer={np.median(fm_s22[tail_s22]):+.3f} W m^-2, med S={np.median(sm_s22[tail_s22]):.2f} K")
        assert frac_low_tail > 0.80 and med_g_tail < 0.35
    if tc in (2020, 2030, 2040):
        print(f"  S22 COM{tc%100:02d}: T_peak(1850)={np.median(tm):.3f} K [5-95%: {np.percentile(tm,5):.3f}-{np.percentile(tm,95):.3f}], "
              f"dT_add={np.median(dt_add):.3f} K, P(>1.50)={100*np.mean(tm>1.5):.2f}% "
              f"(P>1.525={100*np.mean(tm>1.525):.2f}%), P(>2.00)={100*np.mean(tm>2.0):.2f}%")

# Assert published Sherwood et al. (2022) probabilities (15%/1.5%, 55%/6%, 90%/17%)
assert 13.0 < 100 * np.mean(s22_cache[2020][0] > 1.5) < 18.0
assert 1.0 < 100 * np.mean(s22_cache[2020][0] > 2.0) < 2.2
assert 52.0 < 100 * np.mean(s22_cache[2030][0] > 1.5) < 63.0
assert 87.0 < 100 * np.mean(s22_cache[2040][0] > 1.5) < 94.0

# ==============================================================================
# SECTION 2: ANALYTICAL THEORY, STABILITY, CONSERVATION & CONVERGENCE CHECKS
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 2: EXACT ANALYTICAL THEORY & NUMERICAL INTEGRITY CHECKS")
print("=" * 88)

# 2A. Exact algebraic isomorphism: setting (eps*gamma_0, eps*c_{l,0}) in Eq. (1) without an explicit efficacy factor == Geoffroy efficacy model
print("\n[2A] Exact Isomorphism, Combined Energy Sink Identity (Eq. 3), Stability & 10-yr Step-Response Damping:")
lam_t, g_t, Cu_t, Cd_t, eps_t = 1.20, 0.67, 8.2, 110.0, 2.12
A_eff = np.array([[-(lam_t + eps_t * g_t) / Cu_t, (eps_t * g_t) / Cu_t],
                  [g_t / Cd_t, -g_t / Cd_t]])
A_s22 = np.array([[-(lam_t + (eps_t * g_t)) / Cu_t, (eps_t * g_t) / Cu_t],
                  [(eps_t * g_t) / (eps_t * Cd_t), -(eps_t * g_t) / (eps_t * Cd_t)]])
b_vec = np.array([1.0 / Cu_t, 0.0])
t_grid = np.linspace(0.0, 100.0, 201)
X_eff_step = np.array([linalg.solve(A_eff, linalg.expm(A_eff * t) - np.eye(2)) @ b_vec for t in t_grid])
X_s22_step = np.array([linalg.solve(A_s22, linalg.expm(A_s22 * t) - np.eye(2)) @ b_vec for t in t_grid])
max_iso_err = float(np.max(np.abs(X_eff_step - X_s22_step)))
# Verify Proposition 1 Eq. (3): E_S22 = c_u*dTu/dt + (eps*c_l0)*dTl/dt == N_phys + (eps-1)*gamma_0*(Tu - Tl)
dX_s22 = (X_s22_step @ A_s22.T) + b_vec[None, :]
E_s22_step = Cu_t * dX_s22[:, 0] + (eps_t * Cd_t) * dX_s22[:, 1]
N_phys_step = Cu_t * dX_s22[:, 0] + Cd_t * dX_s22[:, 1]
P_eff_step = -(eps_t - 1.0) * g_t * (X_s22_step[:, 0] - X_s22_step[:, 1])
max_sink_err = float(np.max(np.abs(E_s22_step - (N_phys_step - P_eff_step))))
print(f"  Algebraic isomorphism max |X_eff(t) - X_S22(t)| over 0-100 yr = {max_iso_err:.2e} K")
print(f"  Combined energy sink Eq. (3) max |E_S22 - (N_phys - P_eff)| = {max_sink_err:.2e} W m^-2")
assert max_iso_err < 1e-12 and max_sink_err < 1e-12

# Compare 10-yr unit step response: physical ocean (gamma=0.67) vs Sherwood inflated (gamma=1.45, Cd=164)
A_phys = np.array([[-(lam_t + 0.67) / Cu_t, 0.67 / Cu_t], [0.67 / 110.0, -0.67 / 110.0]])
A_inf = np.array([[-(lam_t + 1.45) / Cu_t, 1.45 / Cu_t], [1.45 / 164.0, -1.45 / 164.0]])
r10_phys = float((linalg.solve(A_phys, linalg.expm(A_phys * 10.0) - np.eye(2)) @ b_vec)[0])
r10_inf = float((linalg.solve(A_inf, linalg.expm(A_inf * 10.0) - np.eye(2)) @ b_vec)[0])
print(f"  10-yr unit-step response: physical ocean (g=0.67) = {r10_phys:.3f} vs S22 proxy (g=1.45) = {r10_inf:.3f} K/(W m^-2) "
      f"({100*(r10_inf - r10_phys)/r10_phys:+.1f}% damping relative to physical ocean)")

# Positive-real impedance stability check across parameter grid including negative alpha_f > -lam_lt
max_re_pole = -1e9
min_re_Z_margin = 1e9
sig_grid = np.array([0.0, 0.01, 0.1, 1.0])
omg_grid = np.array([0.0, 0.01, 0.1, 1.0, 10.0])
S_rhp = sig_grid[:, None] + 1j * omg_grid[None, :]
for af_test in [-1.1, -0.5, 0.0, 0.5, 1.5, 4.0]:
    for tf_test in [10.0, 60.0, 200.0]:
        A3 = np.array([
            [-(lam_t + g_t + af_test) / Cu_t, g_t / Cu_t, af_test / Cu_t],
            [g_t / Cd_t, -g_t / Cd_t, 0.0],
            [1.0 / tf_test, 0.0, -1.0 / tf_test],
        ])
        max_re_pole = max(max_re_pole, float(np.max(np.real(np.linalg.eigvals(A3)))))
        Z_rhp = Cu_t * S_rhp + lam_t + (g_t * Cd_t * S_rhp) / (Cd_t * S_rhp + g_t) + (af_test * tf_test * S_rhp) / (tf_test * S_rhp + 1.0)
        lb = lam_t + min(0.0, af_test)
        min_re_Z_margin = min(min_re_Z_margin, float(np.min(np.real(Z_rhp) - lb)))
print(f"  3-state EBM positive-real stability: max Re(pole) across alpha_f in [-1.1, 4.0] (> -lam_lt) = {max_re_pole:.4e} yr^-1 (< 0); "
      f"min [Re Z(s) - (lam_lt + min(0, alpha_f))] = {min_re_Z_margin:.2e}")
assert max_re_pole < -1e-4 and min_re_Z_margin >= -1e-12

# 2B. Exact energy conservation, alpha_f calibration accuracy & timestep convergence
print("\n[2B] Energy Conservation, Pattern Calibration & Timestep Convergence:")
F_chk_n = Fn20_4[0:1]
F_chk_a = (-0.85 / DAER_UNIT_0618) * Raer20[None, :]
T2c, _, _, _, P2c, _, _ = run_explicit_ebm(
    F_chk_n, F_chk_a, np.array([1.15]), np.array([0.67]), np.array([8.2]), np.array([110.0]),
    np.array([-0.52]), np.array([0.5]), np.array([0.25]), np.array([15.0]), np.array([60.0]), np.array([10.0]),
    t_cut=2020, substeps=2, return_states=True
)
T16, Td16, _, N16, P16, _, intN16 = run_explicit_ebm(
    F_chk_n, F_chk_a, np.array([1.15]), np.array([0.67]), np.array([8.2]), np.array([110.0]),
    np.array([-0.52]), np.array([0.5]), np.array([0.25]), np.array([15.0]), np.array([60.0]), np.array([10.0]),
    t_cut=2020, substeps=16, return_states=True
)
dH_ocean = 8.2 * (T16[0, -1] - T16[0, 0]) + 110.0 * (Td16[0, -1] - Td16[0, 0])
int_N = float(intN16[0])
rel_cons_err = abs(dH_ocean - int_N) / abs(dH_ocean)
step_diff_peak = float(abs(T2c[0].max() - T16[0].max()))
P_cal_err = float(abs((P2c[0, I2012].mean() - P2c[0, I1870].mean()) - (-0.52)))
print(f"  Heat conservation (1850-2100): dH={dH_ocean:.6f} vs int(N dt)={int_N:.6f} W yr m^-2 (rel err={rel_cons_err:.2e})")
print(f"  Timestep convergence (substeps=2 vs 16): |dT_peak| = {step_diff_peak:.5f} K")
print(f"  Historical P_ref calibration error (mixed 50/50 F1+F2+U): |P_sim - P_target| = {P_cal_err:.5f} W m^-2")
# COM26 CO2 drawdown interpolation spread over 0-20 yr post-cutoff
ic26_chk = int(np.where(YR == 2026)[0][0])
dCO2_20_chk = DATA["R_CO2"][:, 0, 170:] - DATA["R_CO2"][:, 0, 170:171]
dCO2_30_chk = DATA["R_CO2"][:, 1, 180:] - DATA["R_CO2"][:, 1, 180:181]
n_post26 = len(YR) - ic26_chk
d20_chk = dCO2_20_chk[:, :n_post26]
d30_ext_chk = np.hstack([dCO2_30_chk, dCO2_30_chk[:, -1:] + (dCO2_20_chk[:, 71:n_post26] - dCO2_20_chk[:, 70:71]) * 1.15])
max_co2_26_spread = float(np.max(np.abs(d30_ext_chk[:, :21] - d20_chk[:, :21])))
print(f"  COM26 CO2 drawdown interpolation spread (0-20 yr post-cutoff): "
      f"max |d30_ext - d20| = {max_co2_26_spread:.4f} W m^-2 (0.4/0.6 blend unc <= {0.6*max_co2_26_spread:.4f} W m^-2)")
assert rel_cons_err < 1e-12 and step_diff_peak < 2e-3 and P_cal_err < 5e-3 and max_co2_26_spread < 0.03

# 2C. Exact Green's-Function Perturbation Identity & Quasi-Steady Heuristic Error Decomposition
print("\n[2C] Exact Green's-Function Crossover Criterion & Quasi-Steady Heuristic Error Decomposition:")


def stylized_post_cutoff(lam_v, gam_v, cu_v, cd_v, af_v, tf_v, F0, T0, Td0, Tp0,
                         dF_step, F_ch4, tau_ch4, F_co2, tau_co2, Pu0, tau_u,
                         t_max=80.0, dt=0.05, return_tp=False, phi_fn=None):
    n = int(round(t_max / dt)) + 1
    t = np.linspace(0.0, t_max, n)
    T, Td, Tp = T0, Td0, Tp0
    Ts = np.zeros(n)
    Tps = np.zeros(n) if return_tp else None
    Ts[0] = T
    if return_tp:
        Tps[0] = Tp
    for k in range(n - 1):
        tk = t[k]
        tm = tk + 0.5 * dt
        pk = Pu0 * (1.0 - phi_fn(tk)) if phi_fn is not None else Pu0 * np.exp(-tk / tau_u)
        pm = Pu0 * (1.0 - phi_fn(tm)) if phi_fn is not None else Pu0 * np.exp(-tm / tau_u)
        Fk = F0 + dF_step - F_ch4 * (1 - np.exp(-tk / tau_ch4)) - F_co2 * (1 - np.exp(-tk / tau_co2)) + pk
        Fm = F0 + dF_step - F_ch4 * (1 - np.exp(-tm / tau_ch4)) - F_co2 * (1 - np.exp(-tm / tau_co2)) + pm
        dT1 = (Fk - lam_v * T - gam_v * (T - Td) - af_v * (T - Tp)) / cu_v
        dTd1 = gam_v * (T - Td) / cd_v
        dTp1 = (T - Tp) / tf_v
        Tm, Tdm, Tpm = T + 0.5 * dt * dT1, Td + 0.5 * dt * dTd1, Tp + 0.5 * dt * dTp1
        dT2 = (Fm - lam_v * Tm - gam_v * (Tm - Tdm) - af_v * (Tm - Tpm)) / cu_v
        dTd2 = gam_v * (Tm - Tdm) / cd_v
        dTp2 = (Tm - Tpm) / tf_v
        T += dt * dT2
        Td += dt * dTd2
        Tp += dt * dTp2
        Ts[k + 1] = T
        if return_tp:
            Tps[k + 1] = Tp
    im = int(np.argmax(Ts))
    if return_tp:
        return float(Ts[im]), float(t[im]), float(Ts[-1]), t, Ts, Tps
    return float(Ts[im]), float(t[im]), float(Ts[-1]), t, Ts


def greens_2layer_params(lam_P, gam_v, cu_v, cd_v):
    """Spectral representation G_P(u) = w[0]*exp(ev[0]*u) + w[1]*exp(ev[1]*u) with eigenvalue interlacing check."""
    A = np.array([[-(lam_P + gam_v) / cu_v, gam_v / cu_v],
                  [gam_v / cd_v, -gam_v / cd_v]])
    evals, evecs = np.linalg.eig(A)
    r = np.sort(-np.real(evals))  # 0 < r2 < gam/cd < r1
    assert 0.0 < r[0] < (gam_v / cd_v) < r[1]
    coeffs = np.linalg.solve(evecs, np.array([1.0 / cu_v, 0.0]))
    w_g = np.real(evecs[0, :] * coeffs)
    ev_g = np.real(evals)
    assert np.all(w_g > 0.0)
    return ev_g, w_g


def greens_2layer(u, lam_P, gam_v, cu_v, cd_v):
    """Exact strictly positive surface impulse response G_P(u) = e1^T exp(A_P u) (1/C_u, 0)^T."""
    ev_g, w_g = greens_2layer_params(lam_P, gam_v, cu_v, cd_v)
    G = w_g[0] * np.exp(ev_g[0] * u) + w_g[1] * np.exp(ev_g[1] * u)
    assert np.all(G > 0.0)
    return G


def conv_trapz_1exp(f, dt, rate):
    """Exact O(n) composite-trapezoid convolution I_k = trapz_{u=0}^{t_k} exp(rate*(t_k - u)) f(u) du."""
    n = len(f)
    e = np.exp(rate * dt)
    out = np.zeros(n)
    h = 0.5 * dt
    for k in range(1, n):
        out[k] = e * out[k - 1] + h * (e * f[k - 1] + f[k])
    return out


def conv_trapz_2exp(f, dt, ev_g, w_g):
    """Exact O(n) composite-trapezoid convolution I_k = trapz_{u=0}^{t_k} G_P(t_k - u) f(u) du."""
    return w_g[0] * conv_trapz_1exp(f, dt, ev_g[0]) + w_g[1] * conv_trapz_1exp(f, dt, ev_g[1])


T0_an, N0_an = 1.16, 0.80
Td0_an = T0_an - (N0_an - 0.15) / 0.67
P_an = -0.45
gam_an, cu_an, cd_an = 0.67, 8.2, 110.0

for cname, lam0_a, lamP_a, Fa0_a in [
    ("Process+Paleo anchored (S: 2.95->3.31 K)", F2X / 2.95, F2X / 3.31, -1.05 * 1.086),
    ("Historical-Only unanchored (S: 3.37->4.46 K)", F2X / 3.37, F2X / 4.46, -1.15 * 1.086),
]:
    Tp0_a, tpk0_a, T80_0_a, t_an, T0_traj = stylized_post_cutoff(
        lam0_a, gam_an, cu_an, cd_an, 0.0, 60.0, 3.506 + Fa0_a, T0_an, Td0_an, T0_an,
        -Fa0_a - 0.458, 0.537, 11.0, 0.72, 35.0, 0.0, 15.0
    )
    i0_an = int(np.argmax(T0_traj))
    dt_an = float(t_an[1] - t_an[0])
    dlam_a = lam0_a - lamP_a
    FaP_a = Fa0_a - P_an - dlam_a * T0_an
    phi_crit0 = 1.0 - dlam_a * T0_an / abs(P_an)
    # Completely a priori threshold curve phi_crit^peak(t') over t' in (0, T_max] (depends solely on T0 and G_P)
    ev_g, w_g = greens_2layer_params(lamP_a, gam_an, cu_an, cd_an)
    R_curve = conv_trapz_2exp(np.ones_like(t_an), dt_an, ev_g, w_g)[1:]
    T0bar_curve = conv_trapz_2exp(T0_traj, dt_an, ev_g, w_g)[1:] / R_curve
    phi_crit_curve = 1.0 - dlam_a * T0bar_curve / abs(P_an) + (Tp0_a - T0_traj[1:]) / (abs(P_an) * R_curve)
    imin_crit = int(np.argmin(phi_crit_curve))
    min_phi_crit = float(phi_crit_curve[imin_crit])
    t_min_crit = float(t_an[1 + imin_crit])
    assert 0.0 < min_phi_crit < 1.0  # Uniqueness Corollary hypothesis

    # Exact sufficient threshold at baseline peak time t'_0
    u0_an = t_an[:i0_an + 1]
    G0_an = greens_2layer(tpk0_a - u0_an, lamP_a, gam_an, cu_an, cd_an)
    R0_an = float(TRAPEZOID(G0_an, u0_an))
    T0bar_t0 = float(TRAPEZOID(G0_an * T0_traj[:i0_an + 1], u0_an)) / R0_an
    phi_crit_t0 = 1.0 - dlam_a * T0bar_t0 / abs(P_an)
    assert abs(R_curve[i0_an - 1] - R0_an) < 1e-13 and abs(T0bar_curve[i0_an - 1] - T0bar_t0) < 1e-13

    # Exact crossover timescale tau_u* where Delta T_peak = 0 (both ODE and completely a priori curve)
    def peak_shift_fn(tu_val):
        tp_v, _, _, _, _ = stylized_post_cutoff(
            lamP_a, gam_an, cu_an, cd_an, 0.0, 60.0, 3.506 + FaP_a, T0_an, Td0_an, T0_an,
            -FaP_a - 0.458, 0.537, 11.0, 0.72, 35.0, P_an, tu_val
        )
        return tp_v - Tp0_a

    def apriori_margin_fn(tu_val):
        pb = conv_trapz_2exp(1.0 - np.exp(-t_an / tu_val), dt_an, ev_g, w_g)[1:] / R_curve
        return float(np.max(pb - phi_crit_curve))

    tau_star = float(optimize.brentq(peak_shift_fn, 1.0, 200.0))
    tau_star_apriori = float(optimize.brentq(apriori_margin_fn, 1.0, 200.0))
    assert abs(tau_star - tau_star_apriori) < 5e-3
    print(f"  {cname}:")
    print(f"    Baseline T0_peak={Tp0_a:.4f} K at t'_0={tpk0_a:.2f} yr | quasi-steady phi_crit^(0)={phi_crit0:.3f} "
          f"| exact suff phi_crit(t'_0)={phi_crit_t0:.3f} | a priori min phi_crit^peak={min_phi_crit:.4f} at t'={t_min_crit:.2f} yr "
          f"| exact crossover tau_u*={tau_star:.2f} yr (a priori {tau_star_apriori:.2f} yr)")

    shifts_u = {}
    n_apriori_match = 0
    for tu_a in (3.0, 5.0, 8.0, 12.0, 20.0, 40.0, 80.0):
        TpP_a, tpkP_a, T80P_a, _, TP_traj = stylized_post_cutoff(
            lamP_a, gam_an, cu_an, cd_an, 0.0, 60.0, 3.506 + FaP_a, T0_an, Td0_an, T0_an,
            -FaP_a - 0.458, 0.537, 11.0, 0.72, 35.0, P_an, tu_a
        )
        iP_an = int(np.argmax(TP_traj))
        dT_pk = TpP_a - Tp0_a
        dT_at_t0 = float(TP_traj[i0_an] - T0_traj[i0_an])
        dT_at_tP = float(TP_traj[iP_an] - T0_traj[iP_an])
        # Completely a priori condition across all t' in (0, T_max]
        phi_bar_curve = conv_trapz_2exp(1.0 - np.exp(-t_an / tu_a), dt_an, ev_g, w_g)[1:] / R_curve
        apriori_pos = bool(np.any(phi_bar_curve > phi_crit_curve))
        # Exact Green's-function evaluation at t'_P
        uP_an = t_an[:iP_an + 1]
        GP_an = greens_2layer(tpkP_a - uP_an, lamP_a, gam_an, cu_an, cd_an)
        RP_an = float(TRAPEZOID(GP_an, uP_an))
        T0bar_tP = float(TRAPEZOID(GP_an * T0_traj[:iP_an + 1], uP_an)) / RP_an
        phi_u = 1.0 - np.exp(-uP_an / tu_a)
        phi_bar_tP = float(TRAPEZOID(GP_an * phi_u, uP_an)) / RP_an
        phi_bar_t0 = float(TRAPEZOID(G0_an * (1.0 - np.exp(-u0_an / tu_a)), u0_an)) / R0_an
        dT_green_tP = RP_an * (dlam_a * T0bar_tP - abs(P_an) * (1.0 - phi_bar_tP))
        dT_pk_green = dT_green_tP - (Tp0_a - float(T0_traj[iP_an]))
        phi_crit_pk = 1.0 - dlam_a * T0bar_tP / abs(P_an) + (Tp0_a - float(T0_traj[iP_an])) / (abs(P_an) * RP_an)
        # Exact 3-term decomposition of heuristic error
        phi_inst = float(1.0 - np.exp(-tpkP_a / tu_a))
        heur_diff = phi_inst - phi_crit0
        err_warm = dlam_a * (T0bar_tP - T0_an) / abs(P_an)
        err_lag = -(phi_inst - phi_bar_tP)
        err_shift = -(Tp0_a - float(T0_traj[iP_an])) / (abs(P_an) * RP_an)
        exact_diff = phi_bar_tP - phi_crit_pk

        # Programmatic assertions: exact Green's identity, sandwich, a priori iff, t'_P iff, sufficient condition, 3-term sum
        assert abs(dT_pk - dT_pk_green) < 5e-5
        assert dT_at_t0 - 1e-12 <= dT_pk <= dT_at_tP + 1e-12
        assert apriori_pos == (dT_pk > 0.0)
        assert (dT_pk > 0.0) == (phi_bar_tP > phi_crit_pk)
        assert (dT_pk > 0.0) == (tu_a < tau_star)
        if phi_bar_t0 > phi_crit_t0:
            assert dT_pk > 0.0
        assert abs((heur_diff + err_warm + err_lag + err_shift) - exact_diff) < 1e-12
        n_apriori_match += int(apriori_pos == (dT_pk > 0.0))

        shifts_u[tu_a] = (dT_pk, phi_inst, phi_bar_tP, phi_crit_pk, heur_diff, err_warm, err_lag, err_shift)
        print(f"    Unforced tau_u={tu_a:4.1f} yr: dT_pk={dT_pk:+.4f} K (t'_P={tpkP_a:5.2f}, G-err={abs(dT_pk-dT_pk_green):.1e}) | "
              f"exact phi_bar={phi_bar_tP:.3f} vs c_pk={phi_crit_pk:.3f} | "
              f"heur phi={phi_inst:.3f} vs c0={phi_crit0:.3f} [err: warm={err_warm:+.3f}, lag={err_lag:+.3f}, shift={err_shift:+.3f}] | dT80={T80P_a-T80_0_a:+.3f}")

    print(f"    A priori exact criterion np.any(phi_bar > phi_crit^peak) == (dT_pk > 0): {n_apriori_match}/7 (100.0%), |tau_u*_apriori - tau_u*_ODE|={abs(tau_star_apriori - tau_star):.2e} yr")
    # Comparative-statics (Danskin envelope theorem) derivative d(tau_u*)/d(dT_b) (0 extra ODEs)
    def tau_star_of_dTb(dTb_val):
        shift_c = (dlam_a / abs(P_an)) * dTb_val
        return float(optimize.brentq(lambda tu: apriori_margin_fn(tu) + shift_c, 0.5, 500.0, xtol=1e-13, rtol=1e-13))

    pb_star = conv_trapz_2exp(1.0 - np.exp(-t_an / tau_star_apriori), dt_an, ev_g, w_g)[1:] / R_curve
    m_star = pb_star - phi_crit_curve
    i_tang = int(np.argmax(m_star))
    t_tang = float(t_an[1 + i_tang])
    m_sort = np.sort(m_star)
    assert m_sort[-1] - m_sort[-2] > 1e-8  # unique tangency
    denom_env = float(conv_trapz_2exp(t_an * np.exp(-t_an / tau_star_apriori), dt_an, ev_g, w_g)[1 + i_tang])
    dtau_dTb_env = (dlam_a * (tau_star_apriori ** 2) * float(R_curve[i_tang])) / (abs(P_an) * denom_env)
    eps_tb = 1e-4
    dtau_dTb_fd = (tau_star_of_dTb(+eps_tb) - tau_star_of_dTb(-eps_tb)) / (2.0 * eps_tb)
    rel_env_err = abs(dtau_dTb_env - dtau_dTb_fd) / abs(dtau_dTb_env)
    assert dtau_dTb_env > 0.0 and rel_env_err < 1e-6
    print(f"    Envelope comparative statics: tangency t'_*={t_tang:.2f} yr, "
          f"d(tau_u*)/d(dTb)={dtau_dTb_env:.4f} yr K^-1 (FD eps=1e-4: {dtau_dTb_fd:.4f}, rel err={rel_env_err:.2e} < 1e-6)")
    if "unanchored" not in cname:
        dTb_steps = (0.0, 0.161, 0.258, 0.473)
        tau_steps = [tau_star_of_dTb(d) for d in dTb_steps]
        assert tau_steps[0] < tau_steps[1] < tau_steps[2] < tau_steps[3]
        print(f"    Stylized tau_u*(dTb) across 2020-2040 baseline warming (+0.000, +0.161, +0.258, +0.473 K): "
              f"{tau_steps[0]:.2f} -> {tau_steps[1]:.2f} -> {tau_steps[2]:.2f} -> {tau_steps[3]:.2f} yr "
              f"(tracks full Bayesian 7.11 -> 8.15 -> 8.77 -> 11.42 yr)")
    for tf_a in (30.0, 60.0, 150.0):
        dTp0 = T0_an * tf_a / (tf_a + 35.0)
        af_a = abs(P_an) / dTp0
        TpP_a, tpkP_a, T80P_a, _, _ = stylized_post_cutoff(
            lamP_a, gam_an, cu_an, cd_an, af_a, tf_a, 3.506 + FaP_a, T0_an, Td0_an, T0_an - dTp0,
            -FaP_a - 0.458, 0.537, 11.0, 0.72, 35.0, 0.0, 15.0
        )
        print(f"    Forced F1 tau_f={tf_a:5.1f} yr: dT_pk={TpP_a - Tp0_a:+.4f} K (t'_P={tpkP_a:5.2f} yr), dT(80yr)={T80P_a - T80_0_a:+.3f} K")

    if "unanchored" not in cname:
        # Sign flip across tau_u* = 6.56 yr, a priori min 0.5720 at 7.70 yr, and heuristic false positive at tau_u = 8 yr
        assert abs(min_phi_crit - 0.5720) < 5e-4 and abs(t_min_crit - 7.70) < 0.06
        assert shifts_u[3.0][0] > 0.0 and shifts_u[5.0][0] > 0.0 and shifts_u[8.0][0] < 0.0 and shifts_u[40.0][0] < 0.0
        assert shifts_u[8.0][4] > 0.0 and shifts_u[8.0][0] < 0.0  # naive heuristic false positive at tau_u = 8 yr
        pp_nonexp_ctx = (lamP_a, FaP_a, Tp0_a, t_an, dt_an, T0_traj, T80_0_a, ev_g, w_g, R_curve, phi_crit_curve)
    else:
        # Sign flip across tau_u* = 56.66 yr, a priori min 0.1037 at 9.35 yr, and heuristic false negative at tau_u = 40 yr
        assert abs(min_phi_crit - 0.1037) < 5e-4 and abs(t_min_crit - 9.35) < 0.06
        assert shifts_u[40.0][0] > 0.0 and shifts_u[80.0][0] < 0.0
        assert shifts_u[40.0][4] < 0.0 and shifts_u[40.0][0] > 0.0  # naive heuristic false negative at tau_u = 40 yr

# Non-exponential delayed-flip & negative-to-positive IPO overshoot verification of Proposition 3 Eq. (17)
lamP_ne, FaP_ne, Tp0_ne, t_ne, dt_ne, T0_ne, T80_0_ne, ev_ne, w_ne, R_ne, phi_crit_ne = pp_nonexp_ctx
print("  Non-exponential schedules under Process+Paleo anchored baseline (Proposition 3 Eq. 17, arbitrary continuous phi_rel):")
nonexp_schedules = [
    ("Delayed sigmoid flip t_f=4yr (to 0)",              lambda u: 0.5 * (1.0 + np.tanh((u - 4.0) / 1.5)) - 0.5 * (1.0 + np.tanh(-4.0 / 1.5))),
    ("Delayed sigmoid flip t_f=8yr (to 0)",              lambda u: 0.5 * (1.0 + np.tanh((u - 8.0) / 1.5)) - 0.5 * (1.0 + np.tanh(-8.0 / 1.5))),
    ("Delayed IPO overshoot t_f=8yr (to +0.30 W m^-2)",  lambda u: (1.0 + 0.30 / 0.45) * (0.5 * (1.0 + np.tanh((u - 8.0) / 2.0)) - 0.5 * (1.0 + np.tanh(-8.0 / 2.0)))),
    ("Delayed IPO overshoot t_f=15yr (to +0.30 W m^-2)", lambda u: (1.0 + 0.30 / 0.45) * (0.5 * (1.0 + np.tanh((u - 15.0) / 2.0)) - 0.5 * (1.0 + np.tanh(-15.0 / 2.0)))),
]
n_ne_match = 0
max_ne_gerr = 0.0
ne_results = {}
for ne_lbl, ne_fn in nonexp_schedules:
    assert abs(float(ne_fn(0.0))) < 1e-15
    TpP_ne, tpkP_ne, T80P_ne, _, TP_ne = stylized_post_cutoff(
        lamP_ne, gam_an, cu_an, cd_an, 0.0, 60.0, 3.506 + FaP_ne, T0_an, Td0_an, T0_an,
        -FaP_ne - 0.458, 0.537, 11.0, 0.72, 35.0, P_an, 15.0, phi_fn=ne_fn
    )
    iP_ne = int(np.argmax(TP_ne))
    dT_pk_ne = TpP_ne - Tp0_ne
    phi_bar_ne = conv_trapz_2exp(ne_fn(t_ne), dt_ne, ev_ne, w_ne)[1:] / R_ne
    apriori_ne = bool(np.any(phi_bar_ne > phi_crit_ne))
    pb_tP_ne = float(phi_bar_ne[iP_ne - 1])
    pc_tP_ne = float(phi_crit_ne[iP_ne - 1])
    dT_pk_green_ne = float(R_ne[iP_ne - 1] * abs(P_an) * (pb_tP_ne - pc_tP_ne))
    gerr_ne = abs(dT_pk_ne - dT_pk_green_ne)
    max_ne_gerr = max(max_ne_gerr, gerr_ne)
    assert gerr_ne < 5e-5
    assert apriori_ne == (dT_pk_ne > 0.0)
    assert (pb_tP_ne > pc_tP_ne) == (dT_pk_ne > 0.0)
    n_ne_match += int(apriori_ne == (dT_pk_ne > 0.0))
    ne_results[ne_lbl] = (dT_pk_ne, tpkP_ne, apriori_ne, pb_tP_ne, pc_tP_ne)
    print(f"    {ne_lbl:48s}: dT_pk={dT_pk_ne:+.4f} K (t'_P={tpkP_ne:5.2f} yr, G-err={gerr_ne:.1e}) | "
          f"exact phi_bar={pb_tP_ne:.3f} vs c_pk={pc_tP_ne:.3f} | a priori={str(apriori_ne):5s} | dT80={T80P_ne - T80_0_ne:+.3f}")
assert n_ne_match == 4
assert ne_results["Delayed sigmoid flip t_f=4yr (to 0)"][0] > 0.0
assert ne_results["Delayed sigmoid flip t_f=8yr (to 0)"][0] < 0.0
assert ne_results["Delayed IPO overshoot t_f=8yr (to +0.30 W m^-2)"][0] > 0.0
assert ne_results["Delayed IPO overshoot t_f=15yr (to +0.30 W m^-2)"][0] > 0.0
print(f"    Non-exponential Proposition 3 Eq. (17) summary: a priori sign match = {n_ne_match}/4 (100.0%), "
      f"max |dT_pk - dT_pk_green| = {max_ne_gerr:.2e} K (< 5e-5 K)")

# Real non-exponential Sherwood et al. (2022) COM20 forcing (all 4 ZECMIP carbon trajectories, Proposition 3 Eq. 17)
print("  Real non-exponential Sherwood et al. (2022) COM20 forcing (all 4 ZECMIP carbon trajectories, Process+Paleo):")
lam0_sh, lamP_sh = F2X / 2.95, F2X / 3.31
dlam_sh = lam0_sh - lamP_sh
T_c_sh, Td_c_sh = 1.16, 0.30
sub_sh = 8
dt_sh = 1.0 / sub_sh
ev_sh, w_sh = greens_2layer_params(lamP_sh, gam_an, cu_an, cd_an)


def integrate_sherwood_post(F_ann_post, lam_v, P0_val, tau_u_val):
    n_yr = len(F_ann_post) - 1
    n_pts = n_yr * sub_sh + 1
    t = np.linspace(0.0, float(n_yr), n_pts)
    t_yr = np.arange(n_yr + 1, dtype=float)
    F_pts = np.interp(t, t_yr, F_ann_post) + (P0_val * np.exp(-t / tau_u_val) if P0_val != 0.0 else 0.0)
    T, Td = T_c_sh, Td_c_sh
    Ts = np.empty(n_pts)
    Ts[0] = T
    for k in range(n_pts - 1):
        Fk = F_pts[k]
        Fm = 0.5 * (F_pts[k] + F_pts[k + 1])
        dT1 = (Fk - lam_v * T - gam_an * (T - Td)) / cu_an
        dTd1 = gam_an * (T - Td) / cd_an
        Tm, Tdm = T + 0.5 * dt_sh * dT1, Td + 0.5 * dt_sh * dTd1
        dT2 = (Fm - lam_v * Tm - gam_an * (Tm - Tdm)) / cu_an
        dTd2 = gam_an * (Tm - Tdm) / cd_an
        T += dt_sh * dT2
        Td += dt_sh * dTd2
        Ts[k + 1] = T
    return t, Ts


n_sh_total = 0
max_sh_gerr = 0.0
sh_taus = []
for cc in range(4):
    F_post_cc = Fn20_4[cc, I2020:]
    t_sh, T0_sh = integrate_sherwood_post(F_post_cc, lam0_sh, 0.0, 10.0)
    Tp0_sh = float(np.max(T0_sh))
    t0_sh = float(t_sh[int(np.argmax(T0_sh))])
    R_sh = conv_trapz_2exp(np.ones_like(t_sh), dt_sh, ev_sh, w_sh)[1:]
    T0bar_sh = conv_trapz_2exp(T0_sh, dt_sh, ev_sh, w_sh)[1:] / R_sh
    phi_crit_sh = 1.0 - dlam_sh * T0bar_sh / abs(P_an) + (Tp0_sh - T0_sh[1:]) / (abs(P_an) * R_sh)
    imin_sh = int(np.argmin(phi_crit_sh))
    min_pc_sh = float(phi_crit_sh[imin_sh])
    t_min_sh = float(t_sh[1 + imin_sh])
    assert 0.0 < min_pc_sh < 1.0

    def _sh_pk_shift(tu_v, _Fp=F_post_cc, _Tp0=Tp0_sh):
        _, TP_v = integrate_sherwood_post(_Fp, lamP_sh, P_an, tu_v)
        return float(np.max(TP_v)) - _Tp0

    def _sh_ap_margin(tu_v, _t=t_sh, _R=R_sh, _pc=phi_crit_sh):
        pb = conv_trapz_2exp(1.0 - np.exp(-_t / tu_v), dt_sh, ev_sh, w_sh)[1:] / _R
        return float(np.max(pb - _pc))

    tau_sh_ode = float(optimize.brentq(_sh_pk_shift, 1.0, 100.0))
    tau_sh_ap = float(optimize.brentq(_sh_ap_margin, 1.0, 100.0))
    assert abs(tau_sh_ode - tau_sh_ap) < 5e-3
    sh_taus.append(tau_sh_ode)

    n_cc_match = 0
    max_cc_gerr = 0.0
    for tu_v in (3.0, 5.0, 8.0, 12.0, 20.0, 40.0, 80.0):
        _, TP_sh = integrate_sherwood_post(F_post_cc, lamP_sh, P_an, tu_v)
        iP_sh = int(np.argmax(TP_sh))
        dT_pk_sh = float(TP_sh[iP_sh]) - Tp0_sh
        pb_sh = conv_trapz_2exp(1.0 - np.exp(-t_sh / tu_v), dt_sh, ev_sh, w_sh)[1:] / R_sh
        ap_sh = bool(np.any(pb_sh > phi_crit_sh))
        pb_tP_sh = float(pb_sh[iP_sh - 1])
        pc_tP_sh = float(phi_crit_sh[iP_sh - 1])
        dT_pk_g_sh = float(R_sh[iP_sh - 1] * abs(P_an) * (pb_tP_sh - pc_tP_sh))
        gerr_sh = abs(dT_pk_sh - dT_pk_g_sh)
        max_cc_gerr = max(max_cc_gerr, gerr_sh)
        assert gerr_sh < 5e-5
        assert ap_sh == (dT_pk_sh > 0.0)
        assert (pb_tP_sh > pc_tP_sh) == (dT_pk_sh > 0.0)
        assert (dT_pk_sh > 0.0) == (tu_v < tau_sh_ode)
        n_cc_match += int(ap_sh == (dT_pk_sh > 0.0))
    assert n_cc_match == 7
    n_sh_total += n_cc_match
    max_sh_gerr = max(max_sh_gerr, max_cc_gerr)
    print(f"    Carbon {cc}: T0_pk={Tp0_sh:.4f} K (t'_0={t0_sh:.2f} yr) | min phi_crit={min_pc_sh:.4f} (t'={t_min_sh:.2f} yr) "
          f"| tau_u*={tau_sh_ode:.2f} yr (a priori {tau_sh_ap:.2f} yr) | sign match={n_cc_match}/7 | max G-err={max_cc_gerr:.2e} K")
assert n_sh_total == 28 and max_sh_gerr < 5e-5
print(f"    Real Sherwood COM20 Proposition 3 Eq. (17) summary: a priori sign match = {n_sh_total}/28 (100.0%), "
      f"tau_u* = ({', '.join(f'{x:.2f}' for x in sh_taus)}) yr, max |dT_pk - dT_pk_green| = {max_sh_gerr:.2e} K (< 5e-5 K)")

# 2D. Proposition 4: Exact Forced-vs.-Exogenous Dominance & Tail-Sign-Reversal Theorem (Eqs. 19-20)
print("\n[2D] Proposition 4 — Exact Forced-vs.-Exogenous Dominance & Tail-Sign-Reversal Theorem (Eqs. 19-20):")
p4_max_err_P = 0.0
p4_max_err_G_f1 = 0.0
p4_max_err_G_u = 0.0
for p4_lbl, P0_d, S_d, Faer_d, taus_d in [
    ("Bulk cooling (P0=-0.45, S=3.31 K, Faer=-0.85)",    -0.45, 3.31, -0.85, (30.0, 60.0, 113.0)),
    ("Strong-aer tail (P0=+0.25, S=4.50 K, Faer=-1.60)", +0.25, 4.50, -1.60, (60.0, 113.0)),
]:
    lamP_d = F2X / S_d
    ev_g_d, w_g_d = greens_2layer_params(lamP_d, gam_an, cu_an, cd_an)
    print(f"  {p4_lbl}:")
    for tau_d in taus_d:
        dTp0_d = T0_an * tau_d / (tau_d + 35.0)
        af_d = -P0_d / dTp0_d  # exact match: -alpha_f*(T_c - T_{p,c}) = P0, sgn(alpha_f) = -sgn(P0)
        assert abs((-af_d * dTp0_d) - P0_d) < 1e-14 and (af_d * P0_d < 0.0)
        Tp_f1, t_f1, _, t_d, T_f1, Tp_traj = stylized_post_cutoff(
            lamP_d, gam_an, cu_an, cd_an, af_d, tau_d, 3.506 + Faer_d, T0_an, Td0_an, T0_an - dTp0_d,
            -Faer_d - 0.458, 0.537, 11.0, 0.72, 35.0, 0.0, tau_d, return_tp=True
        )
        Tp_u, t_u, _, _, T_u = stylized_post_cutoff(
            lamP_d, gam_an, cu_an, cd_an, 0.0, tau_d, 3.506 + Faer_d, T0_an, Td0_an, T0_an - dTp0_d,
            -Faer_d - 0.458, 0.537, 11.0, 0.72, 35.0, P0_d, tau_d
        )
        dt_d = float(t_d[1] - t_d[0])
        i_f1 = int(np.argmax(T_f1))
        i_u = int(np.argmax(T_u))
        # Verify Eq. (19): P_{f,1}(t') = P0*exp(-t'/tau) - alpha_f * h_{F1}(t')
        P_f1 = -af_d * (T_f1 - Tp_traj)
        h_f1 = (T_f1 - T0_an) - (1.0 / tau_d) * conv_trapz_1exp(T_f1 - T0_an, dt_d, -1.0 / tau_d)
        P_f1_id = P0_d * np.exp(-t_d / tau_d) - af_d * h_f1
        err_P = float(np.max(np.abs(P_f1 - P_f1_id)))
        # Verify Eq. (20): T_{F1}(t') - T_U(t') = -alpha_f * int_0^{t'} G_P(t' - u) h_{F1}(u) du
        I_Gh = conv_trapz_2exp(h_f1, dt_d, ev_g_d, w_g_d)
        dT_green = -af_d * I_Gh
        dT_ode = T_f1 - T_u
        err_f1 = float(abs(dT_ode[i_f1] - dT_green[i_f1]))
        err_u = float(abs(dT_ode[i_u] - dT_green[i_u]))
        dPk = Tp_f1 - Tp_u
        p4_max_err_P = max(p4_max_err_P, err_P)
        p4_max_err_G_f1 = max(p4_max_err_G_f1, err_f1)
        p4_max_err_G_u = max(p4_max_err_G_u, err_u)

        assert err_P < 1e-5 and err_f1 < 1e-5 and err_u < 1e-5
        if P0_d < 0.0:
            # Bulk cooling (alpha_f > 0): T_{F1} non-decreasing on [0, t'_{F1}] => T_{F1}^peak < T_U(t'_{F1}) <= T_U^peak
            assert np.all(np.diff(T_f1[:i_f1 + 1]) >= -1e-12) and Tp_f1 > T0_an and I_Gh[i_f1] > 0.0
            assert dPk < 0.0 and Tp_f1 < float(T_u[i_f1]) <= Tp_u + 1e-12
        else:
            # Strong-aerosol tail (alpha_f < 0): T_{F1} non-decreasing on [0, t'_U] => T_{F1}^peak >= T_{F1}(t'_U) > T_U^peak
            assert np.all(np.diff(T_f1[:i_u + 1]) >= -1e-12) and float(T_f1[i_u]) > T0_an and I_Gh[i_u] > 0.0
            assert dPk > 0.0 and Tp_f1 + 1e-12 >= float(T_f1[i_u]) > Tp_u and Tp_u < 2.0 < Tp_f1
        print(f"    tau={tau_d:5.1f} yr (af={af_d:+.4f}): T_U^pk={Tp_u:.4f} K (t'_U={t_u:5.2f}) -> "
              f"T_F1^pk={Tp_f1:.4f} K (t'_F1={t_f1:5.2f}), dPk={dPk:+.4f} K | "
              f"Eq19 err={err_P:.2e} W m^-2, Eq20 err(t'_F1,t'_U)=({err_f1:.2e}, {err_u:.2e}) K")
print(f"  Proposition 4 summary across all 5 cases: max Eq19 err={p4_max_err_P:.2e} W m^-2 (<1e-5), "
      f"max Eq20 err(t'_F1, t'_U)=({p4_max_err_G_f1:.2e}, {p4_max_err_G_u:.2e}) K (<1e-5); opposite-sign peak dominance verified 5/5.")

# ==============================================================================
# SECTION 3: MAIN BAYESIAN INFERENCE (MODEL 0 vs MODEL P) & APPLES-TO-APPLES OU
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 3: JOINT BAYESIAN INFERENCE AT COM20 (M=30,000, PHYSICAL CMIP5/6 OCEAN)")
print("=" * 88)

rng = np.random.default_rng(202601)
M_MAIN = 30000
lam_lt_raw = rng.normal(1.20, 0.35, M_MAIN)                   # AR6/S20 process+paleo (pre-clip stored for CRN Sec. 5C.7)
lam_lt = np.clip(lam_lt_raw, 0.45, 3.0)                       # AR6/S20 process+paleo
S_vec = F2X / lam_lt
F_aerh = np.clip(rng.normal(-1.05, 0.40, M_MAIN), -2.5, 0.2)  # IPCC AR6 / S20 aerosol ERF
Cu = np.clip(rng.normal(8.2, 1.4, M_MAIN), 3.0, 15.0)         # CMIP5/6 two-layer ocean, Dvorak 2022 Methods
Cd = np.clip(rng.normal(110.0, 45.0, M_MAIN), 25.0, 260.0)    # CMIP5/6 two-layer ocean, Dvorak 2022 Methods
gamma = np.clip(rng.normal(0.67, 0.18, M_MAIN), 0.20, 1.40)   # CMIP5/6 two-layer ocean, Dvorak 2022 Methods
c_idx = rng.integers(0, 4, M_MAIN)
dlam_s20 = rng.normal(0.50, 0.30, M_MAIN)                     # S20 / IPCC AR6 Ch. 7 (0.5 +- 0.5 5-95%)
Pref_s20 = -dlam_s20 * 1.03
ff_main = rng.uniform(0.0, 1.0, M_MAIN)
fa_main = rng.uniform(0.0, 0.5, M_MAIN)
tu_main = np.exp(rng.uniform(np.log(5.0), np.log(40.0), M_MAIN))
tf_main = np.exp(rng.uniform(np.log(25.0), np.log(200.0), M_MAIN))
tfa_main = np.exp(rng.uniform(np.log(5.0), np.log(25.0), M_MAIN))

Fn20 = Fn20_4[c_idx]
Fa20 = (F_aerh / DAER_UNIT_0618)[:, None] * Raer20[None, :]


def report_bayesian(label, T, N, P, print_full=False):
    w, ess, dTm, Nm = importance_weights(T, N)
    tm = T.max(axis=1)
    t1870 = T[:, I1870].mean(axis=1)
    tm_1870 = tm - t1870
    dt_add = tm - T[:, I2020]
    t2100 = T[:, -1]
    ypk = YR[T.argmax(axis=1)].astype(float)
    Pm = P[:, I2012].mean(axis=1) - P[:, I1870].mean(axis=1)
    p15, se_p15 = is_prob_se((tm > 1.5).astype(float), w)
    p20, se_p20 = is_prob_se((tm > 2.0).astype(float), w)
    p15_1870 = 100.0 * float(np.sum(w * (tm_1870 > 1.5)))
    p20_1870 = 100.0 * float(np.sum(w * (tm_1870 > 2.0)))
    se_tm = block_median_se(tm, w, n_blocks=10)
    print(f"  {label:30s} | ESS={ess:6.0f} | Tmax(1850)={wq(tm,w,0.5):.3f} (+-{se_tm:.3f}) "
          f"| Tmax(1870)={wq(tm_1870,w,0.5):.3f} | dTadd={wq(dt_add,w,0.5):.3f} "
          f"| P>1.5={p15:5.1f}% (+-{se_p15:.1f}) | P>2.0={p20:5.2f}% (+-{se_p20:.2f}) | T2100={wq(t2100,w,0.5):.3f}")
    if print_full:
        print(f"    Posterior: S={wq(S_vec,w,0.5):.2f} [17-83%: {wq(S_vec,w,0.17):.2f}-{wq(S_vec,w,0.83):.2f}, 5-95%: {wq(S_vec,w,0.05):.2f}-{wq(S_vec,w,0.95):.2f}] K, "
              f"F_aerh={wq(F_aerh,w,0.5):+.2f} [17-83%: {wq(F_aerh,w,0.17):+.2f} to {wq(F_aerh,w,0.83):+.2f}] W m^-2")
        print(f"    Energy budget: dT_0618={wq(dTm,w,0.5):.3f} K, N_0618={wq(Nm,w,0.5):.3f} W m^-2, "
              f"P_ref={wq(Pm,w,0.5):+.3f} [17-83%: {wq(Pm,w,0.17):+.2f} to {wq(Pm,w,0.83):+.2f}] W m^-2, "
              f"T(1861-80)={wq(t1870,w,0.5):+.3f} K")
        print(f"    Peak/2100: T_peak(1850) 5-95%=[{wq(tm,w,0.05):.3f}, {wq(tm,w,0.95):.3f}], SD={wsd(tm,w):.3f} K, "
              f"y_peak med={wq(ypk,w,0.5):.1f}; P_1870(>1.5)={p15_1870:.1f}%, P_1870(>2.0)={p20_1870:.2f}%")
        if np.std(Pm) > 1e-6:
            print(f"    Trade-off correlations: corr(P_ref, F_aerh)={wcorr(Pm, F_aerh, w):+.3f}, "
                  f"corr(S, F_aerh)={wcorr(S_vec, F_aerh, w):+.3f}, corr(P_ref, S)={wcorr(Pm, S_vec, w):+.3f}")
        else:
            print(f"    Trade-off correlations: corr(S, F_aerh)={wcorr(S_vec, F_aerh, w):+.3f}")
    return dict(w=w, ess=ess, tm=tm, tm_1870=tm_1870, dt_add=dt_add, t2100=t2100, Pm=Pm,
                p15=p15, p20=p20, med=wq(tm, w, 0.5), sd=wsd(tm, w))


T0_m, N0_m, P0_m, _, post_m0 = run_explicit_ebm(
    Fn20, Fa20, lam_lt, gamma, Cu, Cd, np.zeros(M_MAIN), np.zeros(M_MAIN), np.zeros(M_MAIN),
    tu_main, tf_main, tfa_main, t_cut=2020, substeps=2, return_post_init=True
)
res_m0 = report_bayesian("Model 0 (det, P=0)", T0_m, N0_m, P0_m, print_full=True)

TP_m, NP_m, PP_m, afP_m, post_mP = run_explicit_ebm(
    Fn20, Fa20, lam_lt, gamma, Cu, Cd, Pref_s20, ff_main, fa_main,
    tu_main, tf_main, tfa_main, t_cut=2020, substeps=2, return_post_init=True
)
res_mP = report_bayesian("Model P (det, full prior)", TP_m, NP_m, PP_m, print_full=True)
cal_err_mP = np.abs(res_mP["Pm"] - Pref_s20)
wmed_cal_mP = wq(cal_err_mP, res_mP["w"], 0.5)
umed_cal_mP = float(np.median(cal_err_mP))
wp99_cal_mP = wq(cal_err_mP, res_mP["w"], 0.99)
up95_cal_mP = float(np.percentile(cal_err_mP, 95))
max_cal_mP = float(np.max(cal_err_mP))
print(f"  Calibration audit [Model P (full, M=30k)   ]: wmed|P_sim-P_targ|={wmed_cal_mP:.2e} W m^-2 "
      f"(unw med={umed_cal_mP:.2e}), wp99={wp99_cal_mP:.2e} (unw p95={up95_cal_mP:.2e}, max={max_cal_mP:.2e})")
assert wmed_cal_mP < 1e-4 and wp99_cal_mP < 1e-2
audit_3state_poles("Model P (full, M=30k)", lam_lt, gamma, Cu, Cd, tf_main, afP_m, require_all_pr=True)

# Pre-cutoff state & weights for pure unforced Model P at COM20 (shared across all K=8 OU realizations)
TPu_pre, NPu_pre, _, _, post_mPu = run_explicit_ebm(
    Fn20, Fa20, lam_lt, gamma, Cu, Cd, Pref_s20, np.zeros(M_MAIN), np.zeros(M_MAIN),
    tu_main, tf_main, tfa_main, t_cut=2020, substeps=2, return_post_init=True, nt_stop=I2020 + 1
)
w_mPu, ess_mPu, _, _ = importance_weights(TPu_pre, NPu_pre)

# Exact equivalence check: run_ou_post_cutoff vs full 251-yr run_explicit_ebm(..., stochastic_ou=True)
K_OU = 8
print(f"\n[3B] Apples-to-Apples Multi-Realization Stochastic OU Decomposition (K={K_OU}, {K_OU*M_MAIN:,} trajectories/row, CRN):")
s_chk = slice(0, 500)
T_chk_full, _, _, _ = run_explicit_ebm(
    Fn20[s_chk], Fa20[s_chk], lam_lt[s_chk], gamma[s_chk], Cu[s_chk], Cd[s_chk],
    Pref_s20[s_chk], ff_main[s_chk], fa_main[s_chk], tu_main[s_chk], tf_main[s_chk], tfa_main[s_chk],
    t_cut=2020, substeps=2, stochastic_ou=True, sigma_ou=0.30, rng=np.random.default_rng(730)
)
tm_chk_ou, t21_chk_ou = run_ou_post_cutoff(
    post_mP["F_det_post"][s_chk], post_mP["T_pre_max"][s_chk], post_mP["T_tc"][s_chk],
    post_mP["Td_tc"][s_chk], post_mP["Tp_tc"][s_chk], post_mP["P_u_tc"][s_chk],
    lam_lt[s_chk], gamma[s_chk], Cu[s_chk], Cd[s_chk], tf_main[s_chk], post_mP["alpha_f"][s_chk],
    tu_main[s_chk], 0.30, np.random.default_rng(730), substeps=2
)
ou_eq_tm_err = float(np.max(np.abs(tm_chk_ou - T_chk_full.max(axis=1))))
ou_eq_21_err = float(np.max(np.abs(t21_chk_ou - T_chk_full[:, -1])))
print(f"  Post-cutoff OU exactness check (M=500 full Model P + OU, seed=730): "
      f"max|dT_peak|={ou_eq_tm_err:.2e} K, max|dT_2100|={ou_eq_21_err:.2e} K")
assert ou_eq_tm_err < 1e-13 and ou_eq_21_err < 1e-13

ou_results = {}
for sig_ou in (0.20, 0.30):
    base_seed = 700 + int(100 * sig_ou)
    for key, lbl, pinit, ww, ess_v in [
        ("M0",  f"Model 0 + OU (sig={sig_ou:.2f})",     post_m0,  res_m0["w"], res_m0["ess"]),
        ("MP",  f"Model P + OU (sig={sig_ou:.2f})",     post_mP,  res_mP["w"], res_mP["ess"]),
        ("MPu", f"Model P unf + OU (sig={sig_ou:.2f})", post_mPu, w_mPu,       ess_mPu),
    ]:
        tms_k, t21s_k = run_ou_ensemble(
            pinit, lam_lt, gamma, Cu, Cd, tf_main, tu_main, sig_ou, base_seed, K=K_OU, substeps=2
        )
        st = summarize_ou_ensemble(tms_k, t21s_k, pinit, ww, compute_se=True, n_blocks=10)
        st["ess"] = ess_v
        ou_results[(key, sig_ou)] = st
        print(f"  {lbl:30s} | ESS={ess_v:6.0f} | Tmax(1850)={st['med']:.3f} (+-{st['se_med']:.3f}) "
              f"| Tmax(1870)={st['med_1870']:.3f} | dTadd={st['dt_add']:.3f} "
              f"| P>1.5={st['p15']:5.1f}% (+-{st['se_p15']:.1f}) | P>2.0={st['p20']:5.2f}% (+-{st['se_p20']:.2f}) "
              f"| T2100={st['t2100']:.3f}")
    d_mp = ou_results[("MP", sig_ou)]["p20_seeds"] - ou_results[("M0", sig_ou)]["p20_seeds"]
    d_mpu = ou_results[("MPu", sig_ou)]["p20_seeds"] - ou_results[("M0", sig_ou)]["p20_seeds"]
    se_dmp = float(np.std(d_mp, ddof=1) / np.sqrt(K_OU))
    se_dmpu = float(np.std(d_mpu, ddof=1) / np.sqrt(K_OU))
    i20_0 = ou_results[("M0", sig_ou)]["i20"]
    i20_p = ou_results[("MP", sig_ou)]["i20"]
    i20_u = ou_results[("MPu", sig_ou)]["i20"]
    p0_f = ou_results[("M0", sig_ou)]["p20"] / 100.0
    pP_f = ou_results[("MP", sig_ou)]["p20"] / 100.0
    pU_f = ou_results[("MPu", sig_ou)]["p20"] / 100.0
    se_is_dmp = 100.0 * float(np.sqrt(np.sum((res_mP["w"] * (i20_p - pP_f) - res_m0["w"] * (i20_0 - p0_f)) ** 2)))
    se_is_dmpu = 100.0 * float(np.sqrt(np.sum((w_mPu * (i20_u - pU_f) - res_m0["w"] * (i20_0 - p0_f)) ** 2)))
    rat_u = ou_results[("MPu", sig_ou)]["p20"] / ou_results[("M0", sig_ou)]["p20"]
    print(f"    Paired CRN shift P(>2.0) [sig={sig_ou:.2f}, K={K_OU}]: "
          f"MP - M0 = {d_mp.mean():+.2f} +- {se_is_dmp:.2f} pp (paired IS SE; cross-seed SE {se_dmp:.2f} pp); "
          f"MP unf - M0 = {d_mpu.mean():+.2f} +- {se_is_dmpu:.2f} pp (cross-seed SE {se_dmpu:.2f} pp; {rat_u:.2f}x M0+OU)")
    ou_results[("diff", sig_ou)] = (float(d_mp.mean()), se_is_dmp, float(d_mpu.mean()), se_is_dmpu, rat_u)

assert res_m0["ess"] > 5500 and res_mP["ess"] > 5500
assert res_mP["med"] < res_m0["med"]  # Mean-reverting shift is negative under Process+Paleo prior
assert abs(ou_results[("diff", 0.30)][0]) < 2.0 * ou_results[("diff", 0.30)][1]  # Near-cancellation (< 2 sigma) on P(>2.0) for full-prior Model P + OU (0.30)
assert ou_results[("diff", 0.30)][2] > 1.8 and ou_results[("diff", 0.30)][4] > 1.60  # Pure unforced + OU strongly amplifies 2.0 C tail
assert ou_results[("diff", 0.20)][2] > 1.2 and ou_results[("diff", 0.20)][4] > 1.55

# ==============================================================================
# SECTION 4: MECHANISTIC REGIME SWEEP OVER (f_forced, F1 vs F2, tau_u, tau_f, OU)
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 4: CONDITIONAL MECHANISTIC REGIME SWEEP AT COM20 (vs MODEL 0 BASELINE)")
print("=" * 88)
M_SW = M_MAIN
sl = slice(0, M_SW)
# Model 0 on exact same 30,000 ensemble for zero-MC-jitter consistency across Sections 3-7
w0_sw = res_m0["w"]
tm0_sw = res_m0["tm"]
da0_sw = res_m0["dt_add"]
t2100_0_sw = res_m0["t2100"]
m0_med = wq(tm0_sw, w0_sw, 0.5)
m0_da = wq(da0_sw, w0_sw, 0.5)
m0_p15 = 100.0 * wmean((tm0_sw > 1.5).astype(float), w0_sw)
m0_p20 = 100.0 * wmean((tm0_sw > 2.0).astype(float), w0_sw)
m0_2100 = wq(t2100_0_sw, w0_sw, 0.5)
print(f"  Baseline Model 0 (M=30k): Tmax={m0_med:.3f} K, dTadd={m0_da:.3f} K, P>1.5={m0_p15:.1f}%, P>2.0={m0_p20:.2f}%, T2100={m0_2100:.3f} K")

regimes = [
    ("Pure unforced (tau_u=5 yr)",       np.zeros(M_SW), np.zeros(M_SW), np.full(M_SW, 5.0),  tf_main[sl], tfa_main[sl], False),
    ("Pure unforced (tau_u=10 yr)",      np.zeros(M_SW), np.zeros(M_SW), np.full(M_SW, 10.0), tf_main[sl], tfa_main[sl], False),
    ("Pure unforced (tau_u=20 yr)",      np.zeros(M_SW), np.zeros(M_SW), np.full(M_SW, 20.0), tf_main[sl], tfa_main[sl], False),
    ("Pure unforced (tau_u=40 yr)",      np.zeros(M_SW), np.zeros(M_SW), np.full(M_SW, 40.0), tf_main[sl], tfa_main[sl], False),
    ("Pure unforced + OU (15y, 0.30)",   np.zeros(M_SW), np.zeros(M_SW), np.full(M_SW, 15.0), tf_main[sl], tfa_main[sl], True),
    ("50/50 split (15y U / 60y F1)",     np.full(M_SW, 0.5), np.zeros(M_SW), np.full(M_SW, 15.0), np.full(M_SW, 60.0), tfa_main[sl], False),
    ("Pure forced F1 GHG (tau_f=30y)",   np.ones(M_SW),  np.zeros(M_SW), tu_main[sl], np.full(M_SW, 30.0),  tfa_main[sl], False),
    ("Pure forced F1 GHG (tau_f=60y)",   np.ones(M_SW),  np.zeros(M_SW), tu_main[sl], np.full(M_SW, 60.0),  tfa_main[sl], False),
    ("Pure forced F1 GHG (tau_f=150y)",  np.ones(M_SW),  np.zeros(M_SW), tu_main[sl], np.full(M_SW, 150.0), tfa_main[sl], False),
    ("Pure forced F2 aer (tau_fa=10y)",  np.ones(M_SW),  np.ones(M_SW),  tu_main[sl], tf_main[sl], np.full(M_SW, 10.0), False),
    ("Full prior mixture (mean-rev)",    ff_main[sl],    fa_main[sl],    tu_main[sl], tf_main[sl], tfa_main[sl], False),
]
regime_meds = {}
unf_cache = None
for rname, ffv, fav, tuv, tfv, tfav, stoch in regimes:
    if stoch:
        tms_r, t21s_r = run_ou_ensemble(
            post_mPu, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl], tfv, tuv, 0.30, 4242, K=K_OU, substeps=2
        )
        st_r = summarize_ou_ensemble(tms_r, t21s_r, post_mPu, w_mPu, compute_se=False)
        med_r, da_r, p15_r, p20_r, t21_r = st_r["med"], st_r["dt_add"], st_r["p15"], st_r["p20"], st_r["t2100"]
    else:
        if rname == "Pure unforced (tau_u=10 yr)":
            Tr, Tdr, _, Nr, Pr, _, _ = run_explicit_ebm(
                Fn20[sl], Fa20[sl], lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
                Pref_s20[sl], ffv, fav, tuv, tfv, tfav, t_cut=2020, substeps=2, return_states=True
            )
            wr, _, _, _ = importance_weights(Tr, Nr)
            unf_cache = (Tr, Tdr, Pr, wr)
        else:
            Tr, Nr, Pr, _ = run_explicit_ebm(
                Fn20[sl], Fa20[sl], lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
                Pref_s20[sl], ffv, fav, tuv, tfv, tfav, t_cut=2020, substeps=2
            )
            wr, _, _, _ = importance_weights(Tr, Nr)
        tmr = Tr.max(axis=1)
        dar = tmr - Tr[:, I2020]
        t21 = Tr[:, -1]
        med_r = wq(tmr, wr, 0.5)
        da_r = wq(dar, wr, 0.5)
        p15_r = 100.0 * wmean((tmr > 1.5).astype(float), wr)
        p20_r = 100.0 * wmean((tmr > 2.0).astype(float), wr)
        t21_r = wq(t21, wr, 0.5)
    regime_meds[rname] = med_r
    print(f"  {rname:33s} | Tmax={med_r:.3f} ({med_r-m0_med:+.3f}) | dTadd={da_r:.3f} "
          f"| P>1.5={p15_r:5.1f}% ({p15_r-m0_p15:+5.1f}pp) | P>2.0={p20_r:5.2f}% ({p20_r-m0_p20:+5.2f}pp) "
          f"| T2100={t21_r:.3f} ({t21_r-m0_2100:+.3f})")

# Full Bayesian COM20 pure-unforced crossover timescales (pre-cutoff states & weights independent of tau_u)
Tr_u10, Tdr_u10, Pr_u10, wr_u10 = unf_cache
F_base_post = Fn20[sl, I2020:] + Fa20[sl, I2020:]
Pu_tc_pp = Pr_u10[:, I2020]
Tpre_max_pp = Tr_u10[:, :I2020 + 1].max(axis=1)
T_tc_pp = Tr_u10[:, I2020]
Td_tc_pp = Tdr_u10[:, I2020]
tm_chk_pp, t21_chk_pp = run_unforced_post_cutoff(
    F_base_post, Pu_tc_pp, Tpre_max_pp, T_tc_pp, Td_tc_pp, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl], 10.0
)
assert float(np.max(np.abs(tm_chk_pp - Tr_u10.max(axis=1)))) < 1e-13
assert float(np.max(np.abs(t21_chk_pp - Tr_u10[:, -1]))) < 1e-13

tau_u_bayes_med = float(optimize.brentq(
    lambda tu: wq(run_unforced_post_cutoff(
        F_base_post, Pu_tc_pp, Tpre_max_pp, T_tc_pp, Td_tc_pp, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl], tu
    )[0], wr_u10, 0.5) - m0_med,
    5.0, 10.0, xtol=1e-5
))
tau_u_bayes_p15 = float(optimize.brentq(
    lambda tu: 100.0 * wmean((run_unforced_post_cutoff(
        F_base_post, Pu_tc_pp, Tpre_max_pp, T_tc_pp, Td_tc_pp, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl], tu
    )[0] > 1.5).astype(float), wr_u10) - m0_p15,
    5.0, 15.0, xtol=1e-5
))
print(f"  Full Bayesian COM20 pure-unforced crossovers (Process+Paleo): "
      f"median T_peak tau_u* = {tau_u_bayes_med:.2f} yr, P(>1.5 C) tau_u* = {tau_u_bayes_p15:.2f} yr")

# Verify monotonicity with tau_u, full Bayesian crossovers, and ordering F1(slow) < full < F2/fast-U < U+OU
assert regime_meds["Pure unforced (tau_u=5 yr)"] > regime_meds["Pure unforced (tau_u=10 yr)"] > regime_meds["Pure unforced (tau_u=20 yr)"] > regime_meds["Pure unforced (tau_u=40 yr)"]
assert regime_meds["Pure forced F1 GHG (tau_f=150y)"] < regime_meds["Full prior mixture (mean-rev)"] < regime_meds["Pure unforced (tau_u=10 yr)"]
assert 5.5 < tau_u_bayes_med < 9.5 and 7.0 < tau_u_bayes_p15 < 11.5 and tau_u_bayes_p15 > tau_u_bayes_med

# ==============================================================================
# SECTION 5: DATASET, LAND-USE ALBEDO, HISTORICAL-ONLY PRIOR & ZHOU (2021) BRIDGE
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 5: DATASET SENSITIVITIES, AR6 LAND-USE ALBEDO & HISTORICAL-ONLY / ZHOU BRIDGE")
print("=" * 88)

print("\n[5A] Pattern-Effect Datasets, Post-2014 Waning & AR6 Land-Use Albedo (-0.18 W m^-2):")
rng_s5 = np.random.default_rng(5050)
datasets = [
    ("Zhou21 HadISST (-0.33+-0.15)",        rng_s5.normal(-0.33, 0.15, M_SW), 0.0, 0.0),
    ("S20/AR6 baseline (dlam=0.50+-0.30)",  Pref_s20[sl],                     0.0, 0.0),
    ("Zhou21 AMIP-piF (-0.63+-0.27)",       rng_s5.normal(-0.63, 0.27, M_SW), 0.0, 0.0),
    ("Andrews22 AMIP-II (dlam=0.70+-0.29)", -rng_s5.normal(0.70, 0.29, M_SW) * 1.03, 0.0, 0.0),
    ("S20/AR6 + 25% post-2014 waning",      Pref_s20[sl],                     0.25, 0.0),
    ("AR6+LU Albedo (-0.18): Model 0",      np.zeros(M_SW),                   0.0, -0.18),
    ("AR6+LU Albedo (-0.18): Model P",      Pref_s20[sl],                     0.0, -0.18),
]
lu_ramp = np.clip((YR - 1850.0) / (2012.0 - 1850.0), 0.0, 1.0)
ds_meds = {}
for dname, Pr_d, wan_d, lu_d in datasets:
    Fn_d = Fn20[sl] + (lu_d * lu_ramp)[None, :]
    ff_d = np.zeros(M_SW) if "Model 0" in dname else ff_main[sl]
    fa_d = np.zeros(M_SW) if "Model 0" in dname else fa_main[sl]
    Td, Nd, Pd, _ = run_explicit_ebm(
        Fn_d, Fa20[sl], lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
        Pr_d, ff_d, fa_d, tu_main[sl], tf_main[sl], tfa_main[sl],
        t_cut=2020, substeps=2, waning_post2014=wan_d
    )
    wd, _, _, _ = importance_weights(Td, Nd)
    tmd = Td.max(axis=1)
    dad = tmd - Td[:, I2020]
    Pmd = Pd[:, I2012].mean(axis=1) - Pd[:, I1870].mean(axis=1)
    ds_meds[dname] = wq(tmd, wd, 0.5)
    print(f"  {dname:36s} | S={wq(S_vec[sl],wd,0.5):.2f} | Faer={wq(F_aerh[sl],wd,0.5):+.2f} "
          f"| Pref={wq(Pmd,wd,0.5):+.2f} | Tmax={wq(tmd,wd,0.5):.3f} | dTadd={wq(dad,wd,0.5):.3f} "
          f"| P>1.5={100*wmean((tmd>1.5).astype(float),wd):5.1f}% | P>2.0={100*wmean((tmd>2.0).astype(float),wd):5.2f}% "
          f"| T2100={wq(Td[:,-1],wd,0.5):.3f}")

# Monotonicity across datasets (stronger pattern effect -> lower deterministic T_peak)
assert ds_meds["Zhou21 HadISST (-0.33+-0.15)"] > ds_meds["S20/AR6 baseline (dlam=0.50+-0.30)"] > ds_meds["Zhou21 AMIP-piF (-0.63+-0.27)"] > ds_meds["Andrews22 AMIP-II (dlam=0.70+-0.29)"]
assert ds_meds["AR6+LU Albedo (-0.18): Model P"] < ds_meds["AR6+LU Albedo (-0.18): Model 0"]

# 5B. Historical-Only Prior (Flat ECS 1-7 K) + Zhou et al. (2021) Constant-Forcing Dynamical Bridge
print("\n[5B] Historical-Only Prior (Uniform ECS 1-7 K) & Constant-Forcing Bridge to Zhou (2021):")
S_flat = rng_s5.uniform(1.0, 7.0, M_SW)
lam_flat = F2X / S_flat
T_h0, N_h0, P_h0, _ = run_explicit_ebm(
    Fn20[sl], Fa20[sl], lam_flat, gamma[sl], Cu[sl], Cd[sl],
    np.zeros(M_SW), np.zeros(M_SW), np.zeros(M_SW), tu_main[sl], tf_main[sl], tfa_main[sl], t_cut=2020, substeps=2
)
T_hP, N_hP, P_hP, _ = run_explicit_ebm(
    Fn20[sl], Fa20[sl], lam_flat, gamma[sl], Cu[sl], Cd[sl],
    Pref_s20[sl], ff_main[sl], fa_main[sl], tu_main[sl], tf_main[sl], tfa_main[sl], t_cut=2020, substeps=2
)
ho_base = {}
for lbl, Ta, Na, Pa in [
    ("COM20 Hist-Only Model 0 (P=0)", T_h0, N_h0, P_h0),
    ("COM20 Hist-Only Model P (full)", T_hP, N_hP, P_hP),
]:
    wh, _, _, _ = importance_weights(Ta, Na)
    tmh = Ta.max(axis=1)
    dah = tmh - Ta[:, I2020]
    Pmh = Pa[:, I2012].mean(axis=1) - Pa[:, I1870].mean(axis=1)
    med_h = wq(tmh, wh, 0.5)
    p15_h = 100.0 * wmean((tmh > 1.5).astype(float), wh)
    p20_h = 100.0 * wmean((tmh > 2.0).astype(float), wh)
    t21_h = wq(Ta[:, -1], wh, 0.5)
    ho_base[lbl] = (med_h, p15_h, p20_h, t21_h)
    print(f"  {lbl:34s} | S={wq(S_flat,wh,0.5):.2f} [17-83%: {wq(S_flat,wh,0.17):.2f}-{wq(S_flat,wh,0.83):.2f}] "
          f"| Faer={wq(F_aerh[sl],wh,0.5):+.2f} | Pref={wq(Pmh,wh,0.5):+.2f} | Tmax={med_h:.3f} | dTadd={wq(dah,wh,0.5):.3f} "
          f"| P>1.5={p15_h:5.1f}% | P>2.0={p20_h:5.2f}% | T2100={t21_h:.3f}")

# Full Bayesian Historical-Only pure-unforced sweep & full Bayesian crossover timescales
Thu_pre, Tdhu_pre, _, Nhu_pre, Phu_pre, _, _ = run_explicit_ebm(
    Fn20[sl], Fa20[sl], lam_flat, gamma[sl], Cu[sl], Cd[sl],
    Pref_s20[sl], np.zeros(M_SW), np.zeros(M_SW), np.full(M_SW, 10.0), tf_main[sl], tfa_main[sl],
    t_cut=2020, substeps=2, return_states=True
)
whu, _, _, _ = importance_weights(Thu_pre, Nhu_pre)
Pm_hu = Phu_pre[:, I2012].mean(axis=1) - Phu_pre[:, I1870].mean(axis=1)
Phu_tc = Phu_pre[:, I2020]
Thu_pre_max = Thu_pre[:, :I2020 + 1].max(axis=1)
Thu_tc = Thu_pre[:, I2020]
Tdhu_tc = Tdhu_pre[:, I2020]
tm_chk_ho, t21_chk_ho = run_unforced_post_cutoff(
    F_base_post, Phu_tc, Thu_pre_max, Thu_tc, Tdhu_tc, lam_flat, gamma[sl], Cu[sl], Cd[sl], 10.0
)
assert float(np.max(np.abs(tm_chk_ho - Thu_pre.max(axis=1)))) < 1e-13
assert float(np.max(np.abs(t21_chk_ho - Thu_pre[:, -1]))) < 1e-13

h0_med, h0_p15, h0_p20, h0_2100 = ho_base["COM20 Hist-Only Model 0 (P=0)"]
print(f"  Historical-Only pure-unforced posterior: S={wq(S_flat,whu,0.5):.2f} K, Faer={wq(F_aerh[sl],whu,0.5):+.2f}, Pref={wq(Pm_hu,whu,0.5):+.3f} W m^-2")
ho_unf_meds = {}
for tu_v in (5.0, 10.0, 20.0, 40.0, 80.0):
    tm_v, t21_v = run_unforced_post_cutoff(
        F_base_post, Phu_tc, Thu_pre_max, Thu_tc, Tdhu_tc, lam_flat, gamma[sl], Cu[sl], Cd[sl], tu_v
    )
    da_v = tm_v - Thu_tc
    med_v = wq(tm_v, whu, 0.5)
    p15_v = 100.0 * wmean((tm_v > 1.5).astype(float), whu)
    p20_v = 100.0 * wmean((tm_v > 2.0).astype(float), whu)
    t21m = wq(t21_v, whu, 0.5)
    ho_unf_meds[tu_v] = med_v
    print(f"    Hist-Only Unforced (tau_u={tu_v:4.1f} yr) | Tmax={med_v:.3f} ({med_v-h0_med:+.3f}) | dTadd={wq(da_v,whu,0.5):.3f} "
          f"| P>1.5={p15_v:5.1f}% ({p15_v-h0_p15:+5.1f}pp) | P>2.0={p20_v:5.2f}% ({p20_v-h0_p20:+5.2f}pp) "
          f"| T2100={t21m:.3f} ({t21m-h0_2100:+.3f})")

tau_u_ho_med = float(optimize.brentq(
    lambda tu: wq(run_unforced_post_cutoff(
        F_base_post, Phu_tc, Thu_pre_max, Thu_tc, Tdhu_tc, lam_flat, gamma[sl], Cu[sl], Cd[sl], tu
    )[0], whu, 0.5) - h0_med,
    10.0, 40.0, xtol=1e-5
))
tau_u_ho_p15 = float(optimize.brentq(
    lambda tu: 100.0 * wmean((run_unforced_post_cutoff(
        F_base_post, Phu_tc, Thu_pre_max, Thu_tc, Tdhu_tc, lam_flat, gamma[sl], Cu[sl], Cd[sl], tu
    )[0] > 1.5).astype(float), whu) - h0_p15,
    10.0, 40.0, xtol=1e-5
))
print(f"  Full Bayesian COM20 pure-unforced crossovers (Historical-Only): "
      f"median T_peak tau_u* = {tau_u_ho_med:.2f} yr, P(>1.5 C) tau_u* = {tau_u_ho_p15:.2f} yr")
assert ho_unf_meds[5.0] > ho_unf_meds[10.0] > ho_unf_meds[20.0] > h0_med > ho_unf_meds[40.0] > ho_unf_meds[80.0]
assert 18.0 < tau_u_ho_med < 30.0 and 22.0 < tau_u_ho_p15 < 34.0 and tau_u_ho_p15 > tau_u_ho_med > tau_u_bayes_med

# Constant-forcing bridge (hold 2019 forcing fixed 2020..2100)
Fn_cf = Fn20[sl].copy()
Fn_cf[:, I2020:] = Fn20[sl, I2020 - 1:I2020]
Fa_cf = Fa20[sl].copy()
Fa_cf[:, I2020:] = Fa20[sl, I2020 - 1:I2020]
T_cf0, N_cf0, _, _ = run_explicit_ebm(
    Fn_cf, Fa_cf, lam_flat, gamma[sl], Cu[sl], Cd[sl],
    np.zeros(M_SW), np.zeros(M_SW), np.zeros(M_SW), tu_main[sl], tf_main[sl], tfa_main[sl], t_cut=2020, substeps=2
)
T_cfP, N_cfP, _, _ = run_explicit_ebm(
    Fn_cf, Fa_cf, lam_flat, gamma[sl], Cu[sl], Cd[sl],
    Pref_s20[sl], ff_main[sl], fa_main[sl], tu_main[sl], tf_main[sl], tfa_main[sl], t_cut=2020, substeps=2
)
# Compute exact asymptotic P_f2(inf) under constant 2019 aerosol forcing (Eq. 7 fixed point)
u_aer_cf = Raer20.copy()
u_aer_cf[I2020:] = Raer20[I2020 - 1]
u_aer_cf /= DAER_UNIT_0618
p2_cf_u = np.zeros((M_SW, len(YR)))
p2_cf_c = np.zeros(M_SW)
for k_cf in range(len(YR) - 1):
    a0_c, a1_c = u_aer_cf[k_cf], u_aer_cf[k_cf + 1]
    is_st_c = (YR[k_cf] == 2019)
    for s_c in range(2):
        a_nc = a0_c if is_st_c else a0_c + ((s_c + 0.5) / 2.0) * (a1_c - a0_c)
        p2_cf_c = p2_cf_c + 0.5 * (a_nc - p2_cf_c) / tfa_main[sl]
    p2_cf_u[:, k_cf + 1] = p2_cf_c
p2_cf_ref = p2_cf_u[:, I2012].mean(axis=1) - p2_cf_u[:, I1870].mean(axis=1)
P_f2_inf_cf = (ff_main[sl] * fa_main[sl] * Pref_s20[sl] / np.maximum(p2_cf_ref, 1e-6)) * u_aer_cf[I2020 - 1]

teq_vals = {}
for lbl, Ta, Na in [("Const-Forcing Hist-Only (P=0)", T_cf0, N_cf0), ("Const-Forcing Hist-Only (P!=0)", T_cfP, N_cfP)]:
    wh, _, _, _ = importance_weights(Ta, Na)
    Teq = (Fn_cf[:, I2020] + Fa_cf[:, I2020]) / lam_flat
    teq_vals[lbl] = wq(Teq, wh, 0.5)
    extra_fp = ""
    if "P!=0" in lbl:
        Teq_fp = (Fn_cf[:, I2020] + Fa_cf[:, I2020] + P_f2_inf_cf) / lam_flat
        extra_fp = f" (ODE fixed pt w/ const-aer P_f2: {wq(Teq_fp, wh, 0.5):.2f} K [5-95%: {wq(Teq_fp, wh, 0.05):.2f}-{wq(Teq_fp, wh, 0.95):.2f}])"
    print(f"  {lbl:34s} | S={wq(S_flat,wh,0.5):.2f} | T_eq(P_inf=0)={wq(Teq,wh,0.5):.2f} K "
          f"[5-95%: {wq(Teq,wh,0.05):.2f}-{wq(Teq,wh,0.95):.2f}]{extra_fp} | T_2100={wq(Ta[:,-1],wh,0.5):.3f} K")
assert teq_vals["Const-Forcing Hist-Only (P!=0)"] - teq_vals["Const-Forcing Hist-Only (P=0)"] > 0.70

# 5C. Structural Robustness Audits (Onset Timing, Prior corr(gamma, dlam), Sub-Annual OU, ZECMIP Carbon Cycle, Likelihoods, Pattern Priors, Prior corr(lam_lt, dlam))
print("\n[5C] Structural Robustness Audits (Onset Timing, Prior corr(gamma, dlam), Sub-Annual OU, ZECMIP Carbon Cycle, Likelihoods, Pattern Priors, Prior corr(lam_lt, dlam)):")

# 5C.1 Unforced historical onset-ramp timing (Model P COM20)
print("  (i) Unforced historical onset-ramp timing (Model P COM20):")
onset_meds, onset_p15s = [], []
for on_lbl, on_s, on_e in [
    ("1980-2006 (baseline)", 1980, 2006),
    ("1960-2006 (earlier)",  1960, 2006),
    ("1990-2010 (later)",    1990, 2010),
    ("1850-2012 (secular)",  1850, 2012),
]:
    if (on_s, on_e) == (1980, 2006):
        w_on, ess_on = res_mP["w"], res_mP["ess"]
        tm_on, da_on, t21_on = res_mP["tm"], res_mP["dt_add"], res_mP["t2100"]
    else:
        T_on, N_on, _, _ = run_explicit_ebm(
            Fn20[sl], Fa20[sl], lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
            Pref_s20[sl], ff_main[sl], fa_main[sl], tu_main[sl], tf_main[sl], tfa_main[sl],
            t_cut=2020, substeps=2, onset_start=on_s, onset_end=on_e
        )
        w_on, ess_on, _, _ = importance_weights(T_on, N_on)
        tm_on = T_on.max(axis=1)
        da_on = tm_on - T_on[:, I2020]
        t21_on = T_on[:, -1]
    med_on = wq(tm_on, w_on, 0.5)
    p15_on = 100.0 * wmean((tm_on > 1.5).astype(float), w_on)
    p20_on = 100.0 * wmean((tm_on > 2.0).astype(float), w_on)
    onset_meds.append(med_on)
    onset_p15s.append(p15_on)
    print(f"    {on_lbl:22s} | ESS={ess_on:6.0f} | Tmax={med_on:.3f} | dTadd={wq(da_on,w_on,0.5):.3f} "
          f"| P>1.5={p15_on:5.1f}% | P>2.0={p20_on:5.2f}% | T2100={wq(t21_on,w_on,0.5):.3f}")
onset_med_spread = max(onset_meds) - min(onset_meds)
onset_p15_spread = max(onset_p15s) - min(onset_p15s)
print(f"    Onset-ramp spread: max dT_peak={onset_med_spread:.4f} K (<= 0.01 K), max dP(>1.5)={onset_p15_spread:.2f} pp (<= 2.0 pp)")
assert onset_med_spread <= 0.01 and onset_p15_spread <= 2.0

# 5C.2 Ocean-mixing vs pattern-effect prior co-variation corr(gamma, dlam) in {-0.5, 0.0, +0.5}
print("  (ii) Ocean-mixing vs pattern-effect prior co-variation corr(gamma, dlam) (Model P COM20):")
z_g_5c = (gamma[sl] - 0.67) / 0.18
z_d_5c = (dlam_s20[sl] - 0.50) / 0.30
corr_meds = {}
for rho_gd in (-0.5, 0.0, +0.5):
    dlam_r = 0.50 + 0.30 * (rho_gd * z_g_5c + np.sqrt(1.0 - rho_gd ** 2) * z_d_5c)
    Pref_r = -dlam_r * 1.03
    if rho_gd == 0.0:
        assert np.allclose(Pref_r, Pref_s20[sl], atol=1e-13)
        w_r, ess_r = res_mP["w"], res_mP["ess"]
        tm_r, da_r, Pm_r = res_mP["tm"], res_mP["dt_add"], res_mP["Pm"]
    else:
        T_r, N_r, P_r, _ = run_explicit_ebm(
            Fn20[sl], Fa20[sl], lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
            Pref_r, ff_main[sl], fa_main[sl], tu_main[sl], tf_main[sl], tfa_main[sl],
            t_cut=2020, substeps=2
        )
        w_r, ess_r, _, _ = importance_weights(T_r, N_r)
        tm_r = T_r.max(axis=1)
        da_r = tm_r - T_r[:, I2020]
        Pm_r = P_r[:, I2012].mean(axis=1) - P_r[:, I1870].mean(axis=1)
    med_r = wq(tm_r, w_r, 0.5)
    p15_r = 100.0 * wmean((tm_r > 1.5).astype(float), w_r)
    p20_r = 100.0 * wmean((tm_r > 2.0).astype(float), w_r)
    emp_r = float(np.corrcoef(gamma[sl], dlam_r)[0, 1])
    corr_meds[rho_gd] = (med_r, p15_r)
    print(f"    corr(gamma, dlam)={rho_gd:+.1f} (emp={emp_r:+.3f}) | ESS={ess_r:6.0f} | gam={wq(gamma[sl],w_r,0.5):.3f} "
          f"| Pref={wq(Pm_r,w_r,0.5):+.3f} | Tmax={med_r:.3f} ({med_r-m0_med:+.3f} vs M0) "
          f"| dTadd={wq(da_r,w_r,0.5):.3f} | P>1.5={p15_r:5.1f}% | P>2.0={p20_r:5.2f}%")
assert corr_meds[-0.5][0] < corr_meds[0.0][0] < corr_meds[+0.5][0] < m0_med - 0.04
assert all(corr_meds[r][1] < m0_p15 - 5.0 for r in (-0.5, 0.0, +0.5))

# 5C.3 Sub-annual (dt=0.25 yr) vs annual (dt=1 yr, substeps=4) OU discretization on M=5,000 pure unforced + OU (0.30)
print("  (iii) Sub-annual (dt=0.25 yr) vs annual (dt=1 yr, substeps=4) OU discretization (M=5,000 pure unforced, sig=0.30, K=8 coupled):")
M_Q = 5000
sq = slice(0, M_Q)
Tu_q_pre, Tdu_q_pre, _, Nu_q_pre, Pu_q_pre, _, _ = run_explicit_ebm(
    Fn20[sq], Fa20[sq], lam_lt[sq], gamma[sq], Cu[sq], Cd[sq],
    Pref_s20[sq], np.zeros(M_Q), np.zeros(M_Q), tu_main[sq], tf_main[sq], tfa_main[sq],
    t_cut=2020, substeps=4, return_states=True, nt_stop=I2020 + 1
)
wu_q, _, _, _ = importance_weights(Tu_q_pre, Nu_q_pre)
F_det_q = Fn20[sq, I2020:] + Fa20[sq, I2020:]
T_pre_max_q = Tu_q_pre[:, :I2020 + 1].max(axis=1)
T_tc_q = Tu_q_pre[:, I2020]
Td_tc_q = Tdu_q_pre[:, I2020]
Pu_tc_q = Pu_q_pre[:, I2020]
n_post_q = F_det_q.shape[1]
dt_q = 0.25
half_dt_q = 0.5 * dt_q
inv_Cu_q = 1.0 / Cu[sq]
inv_Cd_q = 1.0 / Cd[sq]
lam_q, gam_q, tu_q = lam_lt[sq], gamma[sq], tu_main[sq]
phi_q = np.exp(-dt_q / tu_q)
sig_q = 0.30 * np.sqrt(1.0 - phi_q ** 2)
phi_a = np.exp(-1.0 / tu_q)

tm_ann_q = np.empty((K_OU, M_Q))
tm_qann_q = np.empty((K_OU, M_Q))
tm_qall_q = np.empty((K_OU, M_Q))
max_pu_coup_err = 0.0
for r in range(K_OU):
    rng_q = np.random.default_rng(9100 + r)
    Ta, Tda, Pua, Tma = T_tc_q.copy(), Td_tc_q.copy(), Pu_tc_q.copy(), T_pre_max_q.copy()
    Tq, Tdq, Puq, Tmq_ann, Tmq_all = T_tc_q.copy(), Td_tc_q.copy(), Pu_tc_q.copy(), T_pre_max_q.copy(), T_pre_max_q.copy()
    for kp in range(n_post_q - 1):
        F0 = F_det_q[:, kp]
        dF = F_det_q[:, kp + 1] - F0
        z0 = rng_q.standard_normal(M_Q)
        z1 = rng_q.standard_normal(M_Q)
        z2 = rng_q.standard_normal(M_Q)
        z3 = rng_q.standard_normal(M_Q)
        # Exact Brownian coupling: annual OU endpoint equals 4-quarter OU endpoint to machine precision
        Pua_next = phi_a * Pua + sig_q * (phi_q ** 3 * z0 + phi_q ** 2 * z1 + phi_q * z2 + z3)
        dPua = Pua_next - Pua
        for s_i, zs in enumerate((z0, z1, z2, z3)):
            F_now_a = (F0 + (s_i / 4.0) * dF) + (Pua + (s_i / 4.0) * dPua)
            F_mid_a = (F0 + ((s_i + 0.5) / 4.0) * dF) + (Pua + ((s_i + 0.5) / 4.0) * dPua)
            Tm = Ta + half_dt_q * (F_now_a - lam_q * Ta - gam_q * (Ta - Tda)) * inv_Cu_q
            Tdm = Tda + half_dt_q * gam_q * (Ta - Tda) * inv_Cd_q
            Ta = Ta + dt_q * (F_mid_a - lam_q * Tm - gam_q * (Tm - Tdm)) * inv_Cu_q
            Tda = Tda + dt_q * gam_q * (Tm - Tdm) * inv_Cd_q

            Puq_next = phi_q * Puq + sig_q * zs
            F_now_q = (F0 + (s_i / 4.0) * dF) + Puq
            F_mid_q = (F0 + ((s_i + 0.5) / 4.0) * dF) + 0.5 * (Puq + Puq_next)
            Tm = Tq + half_dt_q * (F_now_q - lam_q * Tq - gam_q * (Tq - Tdq)) * inv_Cu_q
            Tdm = Tdq + half_dt_q * gam_q * (Tq - Tdq) * inv_Cd_q
            Tq = Tq + dt_q * (F_mid_q - lam_q * Tm - gam_q * (Tm - Tdm)) * inv_Cu_q
            Tdq = Tdq + dt_q * gam_q * (Tm - Tdm) * inv_Cd_q
            Puq = Puq_next
            Tmq_all = np.maximum(Tmq_all, Tq)
        max_pu_coup_err = max(max_pu_coup_err, float(np.max(np.abs(Pua_next - Puq))))
        Pua = Pua_next
        Tma = np.maximum(Tma, Ta)
        Tmq_ann = np.maximum(Tmq_ann, Tq)
    tm_ann_q[r] = Tma
    tm_qann_q[r] = Tmq_ann
    tm_qall_q[r] = Tmq_all

w_pq = np.tile(wu_q, K_OU) / K_OU
q_stats = {}
for qlbl, qarr in [
    ("Annual OU (dt=1, substeps=4)",    tm_ann_q),
    ("Quarterly OU (dt=0.25, ann max)", tm_qann_q),
    ("Quarterly OU (dt=0.25, qtr max)", tm_qall_q),
]:
    qmed = wq(qarr.ravel(), w_pq, 0.5)
    qp15 = 100.0 * float(np.sum(wu_q * np.mean(qarr > 1.5, axis=0)))
    qp20 = 100.0 * float(np.sum(wu_q * np.mean(qarr > 2.0, axis=0)))
    q_stats[qlbl] = (qmed, qp15, qp20)
    print(f"    {qlbl:32s} | Tmax={qmed:.4f} K | P>1.5={qp15:5.2f}% | P>2.0={qp20:5.2f}%")
print(f"    Coupled annual/quarterly OU endpoint identity max|Pu_ann - Pu_qtr|={max_pu_coup_err:.2e} W m^-2")
qa_m, qa_15, qa_20 = q_stats["Annual OU (dt=1, substeps=4)"]
for qlbl in ("Quarterly OU (dt=0.25, ann max)", "Quarterly OU (dt=0.25, qtr max)"):
    qm, q15, q20 = q_stats[qlbl]
    assert abs(qm - qa_m) < 0.01 and abs(q15 - qa_15) < 1.0 and abs(q20 - qa_20) < 0.5
assert max_pu_coup_err < 1e-12

# 5C.4 ZECMIP carbon-cycle stratification (Model 0 vs Model P across all 4 Sherwood 2022 trajectories; 0 extra ODEs)
print("  (iv) ZECMIP carbon-cycle stratification (Model 0 vs Model P, COM20; zero extra ODEs):")
I2070 = int(np.where(YR == 2070)[0][0])
tm0_all, t21_0_all, w0_all = T0_m.max(axis=1), T0_m[:, -1], res_m0["w"]
tmP_all, t21_P_all, wP_all = TP_m.max(axis=1), TP_m[:, -1], res_mP["w"]
c_pk_shifts = []
c_p15_shifts = []
c_t21_shifts = []
for cc in range(4):
    mc = (c_idx == cc)
    w0c = w0_all[mc] / w0_all[mc].sum()
    wPc = wP_all[mc] / wP_all[mc].sum()
    df_50 = float(Fn20_4[cc, I2070] - Fn20_4[cc, I2020])
    dco2_50 = float(DATA["R_CO2"][cc, 0, I2070] - DATA["R_CO2"][cc, 0, I2020])
    m0_c = wq(tm0_all[mc], w0c, 0.5)
    mP_c = wq(tmP_all[mc], wPc, 0.5)
    p15_0_c = 100.0 * wmean((tm0_all[mc] > 1.5).astype(float), w0c)
    p15_P_c = 100.0 * wmean((tmP_all[mc] > 1.5).astype(float), wPc)
    t21_0_c = wq(t21_0_all[mc], w0c, 0.5)
    t21_P_c = wq(t21_P_all[mc], wPc, 0.5)
    d_pk = mP_c - m0_c
    d_p15 = p15_P_c - p15_0_c
    d_t21 = t21_P_c - t21_0_c
    c_pk_shifts.append(d_pk)
    c_p15_shifts.append(d_p15)
    c_t21_shifts.append(d_t21)
    print(f"    Carbon {cc} (dF_50yr={df_50:+.2f}, dCO2_50yr={dco2_50:+.2f} W m^-2, n={int(np.sum(mc))}): "
          f"M0={m0_c:.3f} -> MP={mP_c:.3f} K (shift={d_pk:+.3f} K, dP>1.5={d_p15:+.1f} pp) | "
          f"T2100: {t21_0_c:.3f} -> {t21_P_c:.3f} K ({d_t21:+.3f} K)")
    assert -0.085 < d_pk < -0.050 and d_p15 < -7.0
    assert 0.030 < d_t21 < 0.085
c_pk_spread = max(c_pk_shifts) - min(c_pk_shifts)
print(f"    ZECMIP cross-carbon-model peak-shift spread: {c_pk_spread:.4f} K (<= 0.025 K); "
      f"all 4 trajectories negative on T_peak ({min(c_pk_shifts):+.3f} to {max(c_pk_shifts):+.3f} K) "
      f"and positive on T_2100 ({min(c_t21_shifts):+.3f} to {max(c_t21_shifts):+.3f} K)")
assert c_pk_spread <= 0.025

# 5C.5 Observational-constraint & likelihood robustness audit (Model 0 vs Model P, COM20; 0 extra ODEs)
print("  (v) Observational-constraint & likelihood robustness audit (Model 0 vs Model P, COM20; zero extra ODEs):")
dT0_obs = T0_m[:, I2012].mean(axis=1) - T0_m[:, I1870].mean(axis=1)
N0_obs = N0_m[:, I2012].mean(axis=1)
dTP_obs = TP_m[:, I2012].mean(axis=1) - TP_m[:, I1870].mean(axis=1)
NP_obs = NP_m[:, I2012].mean(axis=1)


def _lik_weights(dTm_v, Nm_v, mode):
    if mode == "gauss_tn":
        lw = -0.5 * ((dTm_v - 1.03) / 0.10) ** 2 - 0.5 * ((Nm_v - 0.79) / 0.16) ** 2
        w_v = np.exp(lw - lw.max())
    elif mode == "gauss_t":
        lw = -0.5 * ((dTm_v - 1.03) / 0.10) ** 2
        w_v = np.exp(lw - lw.max())
    elif mode == "tophat_t":
        w_v = ((dTm_v >= 0.89) & (dTm_v <= 1.17)).astype(float)
    elif mode == "tophat_t_gauss_n":
        m_th = (dTm_v >= 0.89) & (dTm_v <= 1.17)
        lw = -0.5 * ((Nm_v - 0.79) / 0.16) ** 2
        w_v = np.where(m_th, np.exp(lw - lw[m_th].max()), 0.0)
    elif mode == "broad_gauss":
        lw = -0.5 * ((dTm_v - 1.03) / 0.15) ** 2 - 0.5 * ((Nm_v - 0.79) / 0.25) ** 2
        w_v = np.exp(lw - lw.max())
    else:
        raise ValueError(mode)
    w_v /= w_v.sum()
    return w_v, 1.0 / float(np.sum(w_v ** 2))


lik_specs = [
    ("Baseline Gaussian (T:0.10, N:0.16)", "gauss_tn"),
    ("Warming-only Gaussian (no EEI)",     "gauss_t"),
    ("Sherwood top-hat T[0.89,1.17]",      "tophat_t"),
    ("Top-hat T + AR6 Gaussian EEI",       "tophat_t_gauss_n"),
    ("Broadened Gaussian (T:0.15, N:0.25)","broad_gauss"),
]
lik_pk_shifts, lik_p15_shifts, lik_t21_shifts = [], [], []
for llbl, lmode in lik_specs:
    w0_l, ess0_l = _lik_weights(dT0_obs, N0_obs, lmode)
    wP_l, essP_l = _lik_weights(dTP_obs, NP_obs, lmode)
    if lmode == "gauss_tn":
        assert np.allclose(w0_l, w0_all, atol=1e-15) and np.allclose(wP_l, wP_all, atol=1e-15)
    m0_l = wq(tm0_all, w0_l, 0.5)
    mP_l = wq(tmP_all, wP_l, 0.5)
    p15_0_l = 100.0 * wmean((tm0_all > 1.5).astype(float), w0_l)
    p15_P_l = 100.0 * wmean((tmP_all > 1.5).astype(float), wP_l)
    p20_0_l = 100.0 * wmean((tm0_all > 2.0).astype(float), w0_l)
    p20_P_l = 100.0 * wmean((tmP_all > 2.0).astype(float), wP_l)
    t21_0_l = wq(t21_0_all, w0_l, 0.5)
    t21_P_l = wq(t21_P_all, wP_l, 0.5)
    sh_pk = mP_l - m0_l
    sh_p15 = p15_P_l - p15_0_l
    sh_t21 = t21_P_l - t21_0_l
    lik_pk_shifts.append(sh_pk)
    lik_p15_shifts.append(sh_p15)
    lik_t21_shifts.append(sh_t21)
    print(f"    {llbl:36s} | ESS=({ess0_l:5.0f},{essP_l:5.0f}) | M0={m0_l:.3f} -> MP={mP_l:.3f} K "
          f"({sh_pk:+.3f} K, dP>1.5={sh_p15:+.1f} pp, P>2.0:{p20_0_l:.2f}->{p20_P_l:.2f}%) | dT2100={sh_t21:+.3f} K")
    assert -0.095 < sh_pk < -0.060 and sh_p15 < -9.0
    assert 0.030 < sh_t21 < 0.070
print(f"    Likelihood robustness summary: all 5 specs negative on T_peak ({min(lik_pk_shifts):+.3f} to {max(lik_pk_shifts):+.3f} K; "
      f"dP>1.5: {min(lik_p15_shifts):+.1f} to {max(lik_p15_shifts):+.1f} pp) and positive on T_2100 ({min(lik_t21_shifts):+.3f} to {max(lik_t21_shifts):+.3f} K)")

# 5C.6 Non-Gaussian / skewed / strictly-cooling Delta_lambda prior robustness (Sherwood 2020 Secs. 7.3 & 7.5; Direct CRN MC for heavy-tailed priors)
print("  (vi) Non-Gaussian / skewed / strictly-cooling pattern-effect prior robustness (Model P COM20; Direct CRN MC for Lognormal & Student-t5):")
sig_ln = float(np.sqrt(np.log(1.0 + (0.30 / 0.50) ** 2)))
mu_ln = float(np.log(0.50) - 0.5 * sig_ln ** 2)
u_dl_5c6 = np.clip(stats.norm.cdf((dlam_s20 - 0.50) / 0.30), 1e-12, 1.0 - 1e-12)
dlam_ln_dir = stats.lognorm.ppf(u_dl_5c6, s=sig_ln, scale=np.exp(mu_ln))
dlam_t5_dir = stats.t.ppf(u_dl_5c6, df=5, loc=0.50, scale=0.30)
prior_specs = [
    ("Baseline Gaussian N(0.50, 0.30^2)",      "base",   dlam_s20),
    ("Truncated Gaussian (dlam >= 0)",         "trunc",  dlam_s20),
    ("Right-skewed Lognormal (0.50, 0.30)",    "direct", dlam_ln_dir),
    ("Sherwood20 Student-t5 (0.50, s=0.30)",   "direct", dlam_t5_dir),
]
pr_pk_shifts, pr_p15_shifts, pr_t21_shifts = [], [], []
for plbl, pmode, dl_arr in prior_specs:
    if pmode == "base":
        w_pr, tm_pr, t21_pr = wP_all, tmP_all, t21_P_all
        p_mu, p_sd = float(np.mean(dl_arr)), float(np.std(dl_arr))
    elif pmode == "trunc":
        m_pos_dl = dl_arr >= 0.0
        w_pr = np.where(m_pos_dl, wP_all, 0.0)
        w_pr /= w_pr.sum()
        tm_pr, t21_pr = tmP_all, t21_P_all
        p_mu, p_sd = float(np.mean(dl_arr[m_pos_dl])), float(np.std(dl_arr[m_pos_dl]))
    else:
        T_pr, N_pr, _, _ = run_explicit_ebm(
            Fn20[sl], Fa20[sl], lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
            -dl_arr * 1.03, ff_main[sl], fa_main[sl], tu_main[sl], tf_main[sl], tfa_main[sl],
            t_cut=2020, substeps=2
        )
        w_pr, _, _, _ = importance_weights(T_pr, N_pr)
        tm_pr, t21_pr = T_pr.max(axis=1), T_pr[:, -1]
        p_mu, p_sd = float(np.mean(dl_arr)), float(np.std(dl_arr))
    ess_pr = 1.0 / float(np.sum(w_pr ** 2))
    wmax_pr = float(np.max(w_pr))
    med_pr = wq(tm_pr, w_pr, 0.5)
    sh_pr = med_pr - m0_med
    p15_pr = 100.0 * wmean((tm_pr > 1.5).astype(float), w_pr)
    dp15_pr = p15_pr - m0_p15
    p20_pr = 100.0 * wmean((tm_pr > 2.0).astype(float), w_pr)
    t21_pr_m = wq(t21_pr, w_pr, 0.5)
    dt21_pr = t21_pr_m - m0_2100
    pr_pk_shifts.append(sh_pr)
    pr_p15_shifts.append(dp15_pr)
    pr_t21_shifts.append(dt21_pr)
    print(f"    {plbl:38s} | prior={p_mu:.3f}+-{p_sd:.3f} | ESS={ess_pr:5.0f} | max_w={wmax_pr:.4f} | MP={med_pr:.3f} K "
          f"(shift={sh_pr:+.3f} K, dP>1.5={dp15_pr:+.1f} pp, P>2.0={p20_pr:.2f}%) | dT2100={dt21_pr:+.3f} K")
    assert ess_pr > 6000.0 and wmax_pr < 0.002
    assert -0.085 < sh_pr < -0.055 and dp15_pr < -9.5 and 0.040 < dt21_pr < 0.065
print(f"    Pattern-prior shape summary: all 4 shapes negative on T_peak ({min(pr_pk_shifts):+.3f} to {max(pr_pk_shifts):+.3f} K; "
      f"dP>1.5: {min(pr_p15_shifts):+.1f} to {max(pr_p15_shifts):+.1f} pp) and positive on T_2100 ({min(pr_t21_shifts):+.3f} to {max(pr_t21_shifts):+.3f} K)")

# 5C.7 Long-term feedback vs pattern-effect prior co-variation corr(lam_lt, dlam) (Armour 2024 / Sherwood 2020 Sec. 6.3; Direct CRN MC)
print("  (vii) Long-term feedback vs pattern-effect prior co-variation corr(lam_lt, dlam) (Armour 2024 / Sherwood 2020 Sec. 6.3; Direct CRN MC):")
z1_ld_raw = (lam_lt_raw - 1.20) / 0.35
z2_ld_dl = (dlam_s20 - 0.50) / 0.30
p20_m0_ou = ou_results[("M0", 0.30)]["p20"]
hi_ecs_m = S_vec > 5.7

ld_res = {}
for r_ld in (-0.7, -0.5, 0.0, +0.5):
    if r_ld == 0.0:
        dlam_r = dlam_s20
        w_ld, w_ld_u = wP_all, w_mPu
        tm_ld, t21_ld, pm_ld = tmP_all, t21_P_all, res_mP["Pm"]
        p20_ou_full = ou_results[("MP", 0.30)]["p20"]
        p20_ou_unf = ou_results[("MPu", 0.30)]["p20"]
        pinit_u_r = post_mPu
    else:
        dlam_r = 0.50 + 0.30 * (r_ld * z1_ld_raw + np.sqrt(1.0 - r_ld ** 2) * z2_ld_dl)
        Pref_r = -dlam_r * 1.03
        T_r, N_r, P_r, _, pinit_r = run_explicit_ebm(
            Fn20[sl], Fa20[sl], lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
            Pref_r, ff_main[sl], fa_main[sl], tu_main[sl], tf_main[sl], tfa_main[sl],
            t_cut=2020, substeps=2, return_post_init=True
        )
        w_ld, _, _, _ = importance_weights(T_r, N_r)
        tm_ld, t21_ld = T_r.max(axis=1), T_r[:, -1]
        pm_ld = P_r[:, I2012].mean(axis=1) - P_r[:, I1870].mean(axis=1)
        Tu_pre_r, Nu_pre_r, _, _, pinit_u_r = run_explicit_ebm(
            Fn20[sl], Fa20[sl], lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
            Pref_r, np.zeros(M_MAIN), np.zeros(M_MAIN), tu_main[sl], tf_main[sl], tfa_main[sl],
            t_cut=2020, substeps=2, return_post_init=True, nt_stop=I2020 + 1
        )
        w_ld_u, _, _, _ = importance_weights(Tu_pre_r, Nu_pre_r)
        tms_r, t21s_r = run_ou_ensemble(pinit_r, lam_lt, gamma, Cu, Cd, tf_main, tu_main, 0.30, 730, K=K_OU, substeps=2)
        p20_ou_full = summarize_ou_ensemble(tms_r, t21s_r, pinit_r, w_ld, compute_se=False)["p20"]
        tms_ur, t21s_ur = run_ou_ensemble(pinit_u_r, lam_lt, gamma, Cu, Cd, tf_main, tu_main, 0.30, 730, K=K_OU, substeps=2)
        p20_ou_unf = summarize_ou_ensemble(tms_ur, t21s_ur, pinit_u_r, w_ld_u, compute_se=False)["p20"]

    _unf_r_cache = {}

    def _eval_unf_r(tu_val, _pinit=pinit_u_r, _cache=_unf_r_cache):
        if tu_val not in _cache:
            _cache[tu_val] = run_unforced_post_cutoff(
                _pinit["F_det_post"], _pinit["P_u_tc"], _pinit["T_pre_max"],
                _pinit["T_tc"], _pinit["Td_tc"], lam_lt, gamma, Cu, Cd,
                tu_val, t_cut=2020, substeps=2
            )[0]
        return _cache[tu_val]

    tau_m_ld = float(optimize.brentq(lambda tu: wq(_eval_unf_r(tu), w_ld_u, 0.5) - m0_med, 1.5, 35.0, xtol=1e-5))
    tau_15_ld = float(optimize.brentq(lambda tu: 100.0 * wmean((_eval_unf_r(tu) > 1.5).astype(float), w_ld_u) - m0_p15, 1.5, 35.0, xtol=1e-5))
    ess_ld = 1.0 / float(np.sum(w_ld ** 2))
    wmax_ld = float(np.max(w_ld))
    ess_ld_u = 1.0 / float(np.sum(w_ld_u ** 2))
    w_hi_ld = w_ld[hi_ecs_m] / w_ld[hi_ecs_m].sum()
    ess_hi_ld = 1.0 / float(np.sum(w_hi_ld ** 2))
    lam_mu_ld = wmean(lam_lt, w_ld)
    lam_sd_ld = wsd(lam_lt, w_ld)
    s_med_ld = wq(S_vec, w_ld, 0.5)
    s_p95_ld = wq(S_vec, w_ld, 0.95)
    s_rat_ld = s_p95_ld / s_med_ld
    faer_ld = wq(F_aerh, w_ld, 0.5)
    pref_ld = wq(pm_ld, w_ld, 0.5)
    tpk_ld = wq(tm_ld, w_ld, 0.5)
    sh_ld = tpk_ld - m0_med
    p15_ld = 100.0 * wmean((tm_ld > 1.5).astype(float), w_ld)
    dp15_ld = p15_ld - m0_p15
    p20_ld = 100.0 * wmean((tm_ld > 2.0).astype(float), w_ld)
    dt21_ld = wq(t21_ld, w_ld, 0.5) - m0_2100
    emp_r_ld = float(np.corrcoef(lam_lt_raw, dlam_r)[0, 1])
    ld_res[r_ld] = dict(
        ess=ess_ld, ess_u=ess_ld_u, ess_hi=ess_hi_ld, wmax=wmax_ld,
        lam_mu=lam_mu_ld, lam_sd=lam_sd_ld, s_med=s_med_ld, s_p95=s_p95_ld, s_rat=s_rat_ld,
        faer=faer_ld, pref=pref_ld, tpk=tpk_ld, sh=sh_ld, p15=p15_ld, dp15=dp15_ld,
        p20=p20_ld, dt21=dt21_ld, p20_ou_full=p20_ou_full, p20_ou_unf=p20_ou_unf,
        tau_med=tau_m_ld, tau_15=tau_15_ld, emp_r=emp_r_ld,
    )
    print(f"    r(lam_lt, dlam)={r_ld:+.1f} (emp={emp_r_ld:+.3f}) | ESS={ess_ld:5.0f} (hi={ess_hi_ld:5.1f}) "
          f"| lam={lam_mu_ld:.3f}+-{lam_sd_ld:.3f}, S={s_med_ld:.2f} (p95={s_p95_ld:.2f}, p95/med={s_rat_ld:.2f}), Faer={faer_ld:+.2f}, Pref={pref_ld:+.3f} "
          f"| Tmax={tpk_ld:.3f} ({sh_ld:+.3f} K), P>1.5={p15_ld:4.1f}% ({dp15_ld:+5.1f} pp), P>2.0={p20_ld:.2f}%, dT2100={dt21_ld:+.3f} K "
          f"| OU(0.30) P>2.0: full={p20_ou_full:.2f}%, unf={p20_ou_unf:.2f}% | tau_u*(med,P>1.5)=({tau_m_ld:.2f},{tau_15_ld:.2f}) yr")
    assert ess_ld > 6000.0 and ess_ld_u > 6000.0 and ess_hi_ld > 250.0 and wmax_ld < 0.002
    assert sh_ld < -0.045 and dp15_ld < -5.0 and dt21_ld > 0.0
    assert p20_ou_unf > 1.30 * p20_m0_ou

# Strict monotonic posterior SD(lam_lt) widening, S_95/S_med relative spread widening, & prior reversion of mean(lam_lt) / S_med
assert ld_res[-0.7]["lam_sd"] > ld_res[-0.5]["lam_sd"] > ld_res[0.0]["lam_sd"] > ld_res[+0.5]["lam_sd"]
assert ld_res[-0.5]["s_rat"] > ld_res[0.0]["s_rat"] > ld_res[+0.5]["s_rat"] and ld_res[-0.7]["s_rat"] > ld_res[0.0]["s_rat"]
assert ld_res[-0.7]["lam_mu"] > ld_res[-0.5]["lam_mu"] > ld_res[0.0]["lam_mu"] > ld_res[+0.5]["lam_mu"]
assert ld_res[-0.7]["s_med"] < ld_res[-0.5]["s_med"] < ld_res[0.0]["s_med"] < ld_res[+0.5]["s_med"]
assert ld_res[-0.7]["s_p95"] > ld_res[+0.5]["s_p95"] and ld_res[-0.5]["s_p95"] > ld_res[+0.5]["s_p95"]
# Strict monotonic Armour (2024) emissions-commitment paradox across all 4 r
assert ld_res[-0.7]["faer"] > ld_res[-0.5]["faer"] > ld_res[0.0]["faer"] > ld_res[+0.5]["faer"]
assert ld_res[-0.7]["tpk"] < ld_res[-0.5]["tpk"] < ld_res[0.0]["tpk"] < ld_res[+0.5]["tpk"]
assert ld_res[-0.7]["p15"] < ld_res[-0.5]["p15"] < ld_res[0.0]["p15"] < ld_res[+0.5]["p15"]
assert ld_res[-0.7]["p20"] < ld_res[-0.5]["p20"] < ld_res[0.0]["p20"] < ld_res[+0.5]["p20"]
assert ld_res[-0.7]["dt21"] < ld_res[-0.5]["dt21"] < ld_res[0.0]["dt21"] < ld_res[+0.5]["dt21"]
assert ld_res[-0.7]["p20_ou_full"] < ld_res[-0.5]["p20_ou_full"] < p20_m0_ou
assert ld_res[-0.5]["p20_ou_full"] < ld_res[0.0]["p20_ou_full"] < ld_res[+0.5]["p20_ou_full"]
assert ld_res[-0.7]["tau_med"] < ld_res[-0.5]["tau_med"] < ld_res[0.0]["tau_med"] < ld_res[+0.5]["tau_med"]
assert ld_res[-0.7]["tau_15"] < ld_res[-0.5]["tau_15"] < ld_res[0.0]["tau_15"] < ld_res[+0.5]["tau_15"]
assert abs(ld_res[0.0]["tau_med"] - tau_u_bayes_med) < 1e-4
assert abs(ld_res[0.0]["tau_15"] - tau_u_bayes_p15) < 1e-4
print(f"    ECS-pattern co-variation summary (M0+OU P>2.0={p20_m0_ou:.2f}%): across r in [-0.7, +0.5], "
      f"all 4 negative on T_peak ({min(d['sh'] for d in ld_res.values()):+.3f} to {max(d['sh'] for d in ld_res.values()):+.3f} K) "
      f"and positive on T_2100 ({min(d['dt21'] for d in ld_res.values()):+.3f} to {max(d['dt21'] for d in ld_res.values()):+.3f} K); "
      f"Armour24 r<0 monotonically widens SD(lam_lt) & S_95/S_med while deepening peak drop & cutting full+OU P>2.0 below M0+OU; unf+OU stays "
      f"{min(d['p20_ou_unf'] for d in ld_res.values())/p20_m0_ou:.2f}-{max(d['p20_ou_unf'] for d in ld_res.values())/p20_m0_ou:.2f}x M0+OU")

# ==============================================================================
# SECTION 6: SURGICAL REPLACEMENT OF S22 (MODEL P-S20) & MULTI-CUTOFF TABLE
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 6: SURGICAL REPLACEMENT OF SHERWOOD 2022 (P-S20) & CUTOFF YEARS 2020-2040")
print("=" * 88)

rng_ps = np.random.default_rng(6060)
M_PS = 25000
flat_ps = rng_ps.choice(P_s20_norm.size, size=M_PS, p=P_s20_norm.ravel())
ie_ps, ia_ps = np.unravel_index(flat_ps, P_s20_norm.shape)
S_ps = np.clip(DATA["ecs_grid"][ie_ps] + rng_ps.uniform(-0.1, 0.1, M_PS), 1.3, 8.0)
Faer_ps = DATA["arf_grid"][ia_ps] + rng_ps.uniform(-0.1, 0.1, M_PS)
lam_ps = F2X / S_ps
Cu_ps = np.clip(rng_ps.normal(8.2, 1.4, M_PS), 3.0, 15.0)
Cd_ps = np.clip(rng_ps.normal(110.0, 45.0, M_PS), 25.0, 260.0)
gam_ps = np.clip(rng_ps.normal(0.67, 0.18, M_PS), 0.20, 1.40)
cp_ps = rng_ps.integers(0, 4, M_PS)
dT_targ_ps = np.clip(rng_ps.normal(1.03, 0.085, M_PS), 0.89, 1.17)
ff_ps = rng_ps.uniform(0.0, 1.0, M_PS)
fa_ps = rng_ps.uniform(0.0, 0.5, M_PS)
tu_ps = np.exp(rng_ps.uniform(np.log(5.0), np.log(40.0), M_PS))
tf_ps = np.exp(rng_ps.uniform(np.log(25.0), np.log(200.0), M_PS))
tfa_ps = np.exp(rng_ps.uniform(np.log(5.0), np.log(25.0), M_PS))


def calibrate_P_for_S20(ffv, fav, tuv, tfv, tfav):
    """Solve P_ref per S20 draw over 1850-2019 (shared across all cutoff years >= 2020!)."""
    Fn = Fn20_4[cp_ps]
    Fa = (Faer_ps / DAER_UNIT_0618)[:, None] * Raer20[None, :]
    T0, _, _, _ = run_explicit_ebm(Fn, Fa, lam_ps, gam_ps, Cu_ps, Cd_ps, np.zeros(M_PS), ffv, fav, tuv, tfv, tfav, t_cut=2020, substeps=2, nt_stop=nt_hist)
    dT0 = T0[:, I2012[:nt_hist]].mean(axis=1) - T0[:, I1870[:nt_hist]].mean(axis=1)
    T1, _, _, _ = run_explicit_ebm(Fn, Fa, lam_ps, gam_ps, Cu_ps, Cd_ps, np.full(M_PS, -0.5), ffv, fav, tuv, tfv, tfav, t_cut=2020, substeps=2, nt_stop=nt_hist)
    dT1 = T1[:, I2012[:nt_hist]].mean(axis=1) - T1[:, I1870[:nt_hist]].mean(axis=1)
    slope = (dT1 - dT0) / (-0.5)
    P_sol = np.clip((dT_targ_ps - dT0) / np.maximum(slope, 0.1), -1.8, 0.8)
    # 1 polish step on historical window if nonlinear (when ff > 0)
    if np.any(ffv > 0.0):
        T2h, _, _, _ = run_explicit_ebm(Fn, Fa, lam_ps, gam_ps, Cu_ps, Cd_ps, P_sol, ffv, fav, tuv, tfv, tfav, t_cut=2020, substeps=2, nt_stop=nt_hist)
        dT2 = T2h[:, I2012[:nt_hist]].mean(axis=1) - T2h[:, I1870[:nt_hist]].mean(axis=1)
        P_sol = np.clip(P_sol + (dT_targ_ps - dT2) / np.maximum(slope, 0.1), -1.8, 0.8)
    return P_sol


def run_P_S20(t_cut, P_sol, ffv, fav, tuv, tfv, tfav, stoch=False, sig_ou=0.30, return_post_init=False, nt_stop=None):
    Fn4, Raer = build_scenario_forcing(t_cut)
    Fn = Fn4[cp_ps]
    Fa = (Faer_ps / DAER_UNIT_0618)[:, None] * Raer[None, :]
    return run_explicit_ebm(
        Fn, Fa, lam_ps, gam_ps, Cu_ps, Cd_ps, P_sol, ffv, fav, tuv, tfv, tfav,
        t_cut=t_cut, substeps=2, stochastic_ou=stoch, sigma_ou=sig_ou, rng=np.random.default_rng(7700 + t_cut),
        return_post_init=return_post_init, nt_stop=nt_stop
    )


P_sol_full = calibrate_P_for_S20(ff_ps, fa_ps, tu_ps, tf_ps, tfa_ps)
P_sol_unf = calibrate_P_for_S20(np.zeros(M_PS), np.zeros(M_PS), tu_ps, tf_ps, tfa_ps)
P_sol_f1 = calibrate_P_for_S20(np.ones(M_PS), np.zeros(M_PS), tu_ps, np.full(M_PS, 60.0), tfa_ps)
P_sol_f1_113 = calibrate_P_for_S20(np.ones(M_PS), np.zeros(M_PS), tu_ps, np.full(M_PS, 113.0), tfa_ps)
P_sol_f2 = calibrate_P_for_S20(np.ones(M_PS), np.ones(M_PS), tu_ps, tf_ps, np.full(M_PS, 10.0))

w_ps_eq = np.full(M_PS, 1.0 / M_PS)
hi_aer_ps = Faer_ps < -1.1
print(f"\n[6A] P-S20 Regime Diagnostics at COM20 (preserving unreweighted S20 marginal P(S, F_aerh); OU rows K={K_OU}):")
print(f"  Tail-trimming diagnostic (P-S20 full): all draws frac(P_ref>0)={100*np.mean(P_sol_full>0):.1f}% (med {np.median(P_sol_full):+.3f} W m^-2); "
      f"strong-aerosol (Faer<-1.1, n={int(np.sum(hi_aer_ps))}) frac(P_ref>0)={100*np.mean(P_sol_full[hi_aer_ps]>0):.1f}% (med {np.median(P_sol_full[hi_aer_ps]):+.3f} W m^-2)")
ps20_com20 = {}
ps20_audit = {}
ps20_post_cache = {}
for pname, Psv, ffv, fav, tuv, tfv, tfav, st in [
    ("P-S20 Full prior (mean-rev)",    P_sol_full,   ff_ps, fa_ps, tu_ps, tf_ps, tfa_ps, False),
    ("P-S20 Full prior + OU (0.30)",   P_sol_full,   ff_ps, fa_ps, tu_ps, tf_ps, tfa_ps, True),
    ("P-S20 Pure unforced (tau=10y)",  P_sol_unf,    np.zeros(M_PS), np.zeros(M_PS), np.full(M_PS, 10.0), tf_ps, tfa_ps, False),
    ("P-S20 Pure unforced + OU (15y)", P_sol_unf,    np.zeros(M_PS), np.zeros(M_PS), np.full(M_PS, 15.0), tf_ps, tfa_ps, True),
    ("P-S20 Pure forced F1 (tau=60y)", P_sol_f1,     np.ones(M_PS),  np.zeros(M_PS), tu_ps, np.full(M_PS, 60.0), tfa_ps, False),
    ("P-S20 Pure forced F1 (tau=113y)", P_sol_f1_113, np.ones(M_PS), np.zeros(M_PS), tu_ps, np.full(M_PS, 113.0), tfa_ps, False),
    ("P-S20 Pure forced F2 aer (10y)", P_sol_f2,     np.ones(M_PS),  np.ones(M_PS),  tu_ps, tf_ps, np.full(M_PS, 10.0), False),
]:
    if not st:
        T2, N2, P2, af2, pinit_ps = run_P_S20(2020, Psv, ffv, fav, tuv, tfv, tfav, stoch=False, return_post_init=True)
        Nm = N2[:, I2012].mean(axis=1)
        Pm = P2[:, I2012].mean(axis=1) - P2[:, I1870].mean(axis=1)
        tm = T2.max(axis=1)
        tm_1870 = tm - T2[:, I1870].mean(axis=1)
        da = tm - T2[:, I2020]
        p15_ps = 100.0 * float(np.mean(tm > 1.5))
        p20_ps = 100.0 * float(np.mean(tm > 2.0))
        med_N, med_P = float(np.median(Nm)), float(np.median(Pm))
        med_tm, med_1870, med_da, med_21 = float(np.median(tm)), float(np.median(tm_1870)), float(np.median(da)), float(np.median(T2[:, -1]))
        if pname in ("P-S20 Full prior (mean-rev)", "P-S20 Pure unforced (tau=10y)"):
            ps20_post_cache[pname] = (pinit_ps, med_N, med_P)
        if pname == "P-S20 Pure forced F1 (tau=60y)":
            p4_f1_cache = (pinit_ps, P2[:, I2020].copy(), af2.copy(), tm.copy())
        if pname in ("P-S20 Full prior (mean-rev)", "P-S20 Pure unforced (tau=10y)", "P-S20 Pure forced F1 (tau=60y)", "P-S20 Pure forced F1 (tau=113y)"):
            dT_sim = T2[:, I2012].mean(axis=1) - T2[:, I1870].mean(axis=1)
            cal_err = np.abs(dT_sim - dT_targ_ps)
            clip_frac = float(np.mean((Psv <= -1.8 + 1e-12) | (Psv >= 0.8 - 1e-12)))
            ps20_audit[pname] = (cal_err, clip_frac, tfv, af2)
    else:
        src_key = "P-S20 Full prior (mean-rev)" if "Full" in pname else "P-S20 Pure unforced (tau=10y)"
        pinit_ps, med_N, med_P = ps20_post_cache[src_key]
        tms_ps, t21s_ps = run_ou_ensemble(
            pinit_ps, lam_ps, gam_ps, Cu_ps, Cd_ps, tfv, tuv, 0.30, 7700 + 2020, K=K_OU, substeps=2
        )
        st_ps = summarize_ou_ensemble(tms_ps, t21s_ps, pinit_ps, w_ps_eq, compute_se=False)
        med_tm, med_1870, med_da, med_21 = st_ps["med"], st_ps["med_1870"], st_ps["dt_add"], st_ps["t2100"]
        p15_ps, p20_ps = st_ps["p15"], st_ps["p20"]
    ps20_com20[pname] = dict(N=med_N, P=med_P, tm=med_tm, tm_1870=med_1870, da=med_da, p15=p15_ps, p20=p20_ps, t2100=med_21)
    print(f"  {pname:32s} | N={med_N:.3f} | Pref={med_P:+.3f} "
          f"| Tmax(1850)={med_tm:.3f} | Tmax(1870)={med_1870:.3f} | dTadd={med_da:.3f} "
          f"| P>1.5={p15_ps:5.1f}% | P>2.0={p20_ps:5.2f}% | T2100={med_21:.3f}")

# Secant-calibration residual audit & negative-alpha_f 3x3 pole audit for P-S20 (M=25,000)
for audit_lbl, key_nm, do_poles in [
    ("P-S20 full (M=25k)",     "P-S20 Full prior (mean-rev)",     True),
    ("P-S20 unforced (M=25k)", "P-S20 Pure unforced (tau=10y)",   False),
    ("P-S20 F1 60y (M=25k)",   "P-S20 Pure forced F1 (tau=60y)",  True),
    ("P-S20 F1 113y (M=25k)",  "P-S20 Pure forced F1 (tau=113y)", True),
]:
    cal_err, clip_frac, tfv_a, af_a = ps20_audit[key_nm]
    med_err = float(np.median(cal_err))
    p95_err = float(np.percentile(cal_err, 95))
    print(f"  Calibration audit [{audit_lbl:22s}]: med|dT_sim-dT_targ|={med_err:.2e} K, "
          f"p95={p95_err:.2e} K, clipped={100*clip_frac:.3f}%")
    assert med_err < 1e-4 and p95_err < 1e-3 and clip_frac < 0.01
    if do_poles:
        audit_3state_poles(audit_lbl, lam_ps, gam_ps, Cu_ps, Cd_ps, tfv_a, af_a)

# Proposition 4 draw-by-draw verification across all 25,000 real Sherwood P-S20 trajectories at matched tau=60 yr (0 extra historical ODEs)
pinit_f1, P_f1_tc, af_f1, tm_f1 = p4_f1_cache
P0_f1_tc = -af_f1 * (pinit_f1["T_tc"] - pinit_f1["Tp_tc"])
max_p0_id_err = float(np.max(np.abs(P0_f1_tc - P_f1_tc)))
assert max_p0_id_err < 1e-14
tm_u60, _ = run_unforced_post_cutoff(
    pinit_f1["F_det_post"], P0_f1_tc, pinit_f1["T_pre_max"], pinit_f1["T_tc"], pinit_f1["Td_tc"],
    lam_ps, gam_ps, Cu_ps, Cd_ps, 60.0, t_cut=2020, substeps=2
)
cool_m = P0_f1_tc < 0.0
warm_m = P0_f1_tc > 0.0
n_cool = int(np.sum(cool_m))
n_warm = int(np.sum(warm_m))
assert n_cool + n_warm == M_PS
assert np.all(af_f1[cool_m] > 0.0) and np.all(af_f1[warm_m] < 0.0)

cool_le = int(np.sum(tm_f1[cool_m] <= tm_u60[cool_m] + 1e-12))
warm_ge = int(np.sum(tm_f1[warm_m] >= tm_u60[warm_m] - 1e-12))
cool_ov = cool_m & (tm_f1 > pinit_f1["T_pre_max"] + 1e-12)
warm_ov = warm_m & (tm_u60 > pinit_f1["T_pre_max"] + 1e-12)
n_cool_ov = int(np.sum(cool_ov))
n_warm_ov = int(np.sum(warm_ov))
cool_strict = int(np.sum(tm_f1[cool_ov] < tm_u60[cool_ov]))
warm_strict = int(np.sum(tm_f1[warm_ov] > tm_u60[warm_ov]))
med_d_cool_all = float(np.median(tm_f1[cool_m] - tm_u60[cool_m]))
med_d_warm_all = float(np.median(tm_f1[warm_m] - tm_u60[warm_m]))
med_d_cool_ov = float(np.median(tm_f1[cool_ov] - tm_u60[cool_ov]))
med_d_warm_ov = float(np.median(tm_f1[warm_ov] - tm_u60[warm_ov]))

med_f1_60, med_u_60 = float(np.median(tm_f1)), float(np.median(tm_u60))
p15_f1_60, p15_u_60 = 100.0 * float(np.mean(tm_f1 > 1.5)), 100.0 * float(np.mean(tm_u60 > 1.5))
p20_f1_60, p20_u_60 = 100.0 * float(np.mean(tm_f1 > 2.0)), 100.0 * float(np.mean(tm_u60 > 2.0))
rat_p20_60 = p20_f1_60 / p20_u_60

print(f"  Proposition 4 draw-by-draw audit across all M={M_PS:,} real Sherwood P-S20 trajectories (matched tau=60 yr; max|P0_id|={max_p0_id_err:.2e} W m^-2):")
print(f"    Cooling (P0<0, af>0): {cool_le}/{n_cool} ({100*cool_le/n_cool:.2f}%) obey T_F1^pk<=T_U^pk (all med {med_d_cool_all:+.4f} K); "
      f"overshoot (n={n_cool_ov}): {cool_strict}/{n_cool_ov} ({100*cool_strict/n_cool_ov:.2f}%) strict < (med {med_d_cool_ov:+.4f} K)")
print(f"    Warming (P0>0, af<0): {warm_ge}/{n_warm} ({100*warm_ge/n_warm:.2f}%) obey T_F1^pk>=T_U^pk (all med {med_d_warm_all:+.4f} K); "
      f"overshoot (n={n_warm_ov}): {warm_strict}/{n_warm_ov} ({100*warm_strict/n_warm_ov:.2f}%) strict > (med {med_d_warm_ov:+.4f} K)")
print(f"    Matched tau=60 yr ensemble reversal (U -> F1): T_peak {med_u_60:.3f}->{med_f1_60:.3f} K, "
      f"P(>1.5) {p15_u_60:.1f}%->{p15_f1_60:.1f}%, P(>2.0) {p20_u_60:.2f}%->{p20_f1_60:.2f}% ({rat_p20_60:.2f}x)")
assert cool_le == n_cool and cool_strict == n_cool_ov
assert warm_ge == n_warm and warm_strict == n_warm_ov
cool_strict_all = int(np.sum(tm_f1[cool_m] < tm_u60[cool_m] - 1e-12))
cool_eq_all = int(np.sum(np.abs(tm_f1[cool_m] - tm_u60[cool_m]) <= 1e-12))
warm_eq_all = int(np.sum(np.abs(tm_f1[warm_m] - tm_u60[warm_m]) <= 1e-12))
assert cool_strict_all + cool_eq_all == n_cool and cool_strict_all > n_cool_ov and warm_strict + warm_eq_all == n_warm
assert med_f1_60 < med_u_60 and p15_f1_60 < p15_u_60 and p20_f1_60 > 1.65 * p20_u_60

# Verify physical EEI recovery and regime-dependent ordering vs S22 at COM20
s22_20_tm, _, s22_20_da, _, _, _ = s22_cache[2020]
assert 0.68 < ps20_com20["P-S20 Full prior (mean-rev)"]["N"] < 0.85
assert ps20_com20["P-S20 Full prior (mean-rev)"]["da"] > np.median(s22_20_da) + 0.02
assert ps20_com20["P-S20 Full prior (mean-rev)"]["p20"] < 100.0 * np.mean(s22_20_tm > 2.0)  # lower P(>2.0) at 2020!
assert ps20_com20["P-S20 Pure forced F1 (tau=60y)"]["da"] < np.median(s22_20_da)  # F1 slightly lower than S22!
assert ps20_com20["P-S20 Pure forced F1 (tau=60y)"]["p15"] < 100.0 * np.mean(s22_20_tm > 1.5)

print(f"\n[6B] Multi-Cutoff Comparison (2020, 2026, 2030, 2040; all OU rows K={K_OU} CRN):")
cutoff_crossovers = {}
frontier_diag = {}
ou_mc_shifts = {}
m_cool_s22 = gm_s22 >= 0.67
m_cool_ps = P_sol_full <= 0.0
m_cool_f1 = P_sol_f1 <= 0.0
cool_cond = {}
for tc in (2020, 2026, 2030, 2040):
    ic_t = int(np.where(YR == tc)[0][0])
    Fn4c, Raerc = build_scenario_forcing(tc)
    Fnc = Fn4c[c_idx[sl]]
    Fac = (F_aerh[sl] / DAER_UNIT_0618)[:, None] * Raerc[None, :]
    T0c, N0c, _, _, pinit_0c = run_explicit_ebm(Fnc, Fac, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
                                                np.zeros(M_SW), np.zeros(M_SW), np.zeros(M_SW), tu_main[sl], tf_main[sl], tfa_main[sl],
                                                t_cut=tc, substeps=2, return_post_init=True)
    TPc, NPc, _, _, pinit_Pc = run_explicit_ebm(Fnc, Fac, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
                                                Pref_s20[sl], ff_main[sl], fa_main[sl], tu_main[sl], tf_main[sl], tfa_main[sl],
                                                t_cut=tc, substeps=2, return_post_init=True)
    TPu_pre_c, NPu_pre_c, _, _, pinit_Puc = run_explicit_ebm(Fnc, Fac, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
                                                             Pref_s20[sl], np.zeros(M_SW), np.zeros(M_SW), tu_main[sl], tf_main[sl], tfa_main[sl],
                                                             t_cut=tc, substeps=2, return_post_init=True, nt_stop=ic_t + 1)
    w0_c, _, _, _ = importance_weights(T0c, N0c)
    w_Pc, _, _, _ = importance_weights(TPc, NPc)
    w_Puc, _, _, _ = importance_weights(TPu_pre_c, NPu_pre_c)
    tms_0ouc, t21_0ouc = run_ou_ensemble(pinit_0c, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl], tf_main[sl], tu_main[sl], 0.30, 730, K=K_OU, substeps=2)
    st_0ouc = summarize_ou_ensemble(tms_0ouc, t21_0ouc, pinit_0c, w0_c, compute_se=False)
    tms_Pouc, t21_Pouc = run_ou_ensemble(pinit_Pc, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl], tf_main[sl], tu_main[sl], 0.30, 730, K=K_OU, substeps=2)
    st_Pouc = summarize_ou_ensemble(tms_Pouc, t21_Pouc, pinit_Pc, w_Pc, compute_se=False)
    tms_Puc, t21_Puc = run_ou_ensemble(pinit_Puc, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl], tf_main[sl], tu_main[sl], 0.30, 730, K=K_OU, substeps=2)
    st_Puc = summarize_ou_ensemble(tms_Puc, t21_Puc, pinit_Puc, w_Puc, compute_se=False)

    # Paired CRN SNIS delta-method SEs for apples-to-apples Model P + OU vs Model 0 + OU shifts
    p0_15, pP_15, pU_15 = st_0ouc["p15"] / 100.0, st_Pouc["p15"] / 100.0, st_Puc["p15"] / 100.0
    p0_20, pP_20, pU_20 = st_0ouc["p20"] / 100.0, st_Pouc["p20"] / 100.0, st_Puc["p20"] / 100.0
    se_p15_P = 100.0 * float(np.sqrt(np.sum((w_Pc * (st_Pouc["i15"] - pP_15) - w0_c * (st_0ouc["i15"] - p0_15)) ** 2)))
    se_p15_U = 100.0 * float(np.sqrt(np.sum((w_Puc * (st_Puc["i15"] - pU_15) - w0_c * (st_0ouc["i15"] - p0_15)) ** 2)))
    se_p20_P = 100.0 * float(np.sqrt(np.sum((w_Pc * (st_Pouc["i20"] - pP_20) - w0_c * (st_0ouc["i20"] - p0_20)) ** 2)))
    se_p20_U = 100.0 * float(np.sqrt(np.sum((w_Puc * (st_Puc["i20"] - pU_20) - w0_c * (st_0ouc["i20"] - p0_20)) ** 2)))
    ou_mc_shifts[tc] = dict(
        m0_med=st_0ouc["med"], m0_p15=st_0ouc["p15"], m0_p20=st_0ouc["p20"],
        dmed_P=st_Pouc["med"] - st_0ouc["med"], dp15_P=st_Pouc["p15"] - st_0ouc["p15"], se_p15_P=se_p15_P,
        dp20_P=st_Pouc["p20"] - st_0ouc["p20"], se_p20_P=se_p20_P,
        dmed_U=st_Puc["med"] - st_0ouc["med"], dp15_U=st_Puc["p15"] - st_0ouc["p15"], se_p15_U=se_p15_U,
        dp20_U=st_Puc["p20"] - st_0ouc["p20"], se_p20_U=se_p20_U,
        rat_U=st_Puc["p20"] / st_0ouc["p20"],
    )

    # Full Bayesian pure-unforced crossover timescales tau_u*(t_c) for median T_peak, P(>1.5 C), and P(>2.0 C)
    tm0_c = T0c.max(axis=1)
    m0_med_c = wq(tm0_c, w0_c, 0.5)
    m0_p15_c = 100.0 * wmean((tm0_c > 1.5).astype(float), w0_c)
    m0_p20_c = 100.0 * wmean((tm0_c > 2.0).astype(float), w0_c)
    assert st_0ouc["med"] > m0_med_c and st_0ouc["p20"] > m0_p20_c
    if tc == 2040:
        s_cx = slice(0, 200)
        T_cx_full, _, _, _ = run_explicit_ebm(
            Fnc[s_cx], Fac[s_cx], lam_lt[s_cx], gamma[s_cx], Cu[s_cx], Cd[s_cx],
            Pref_s20[s_cx], np.zeros(200), np.zeros(200), np.full(200, 10.0), tf_main[s_cx], tfa_main[s_cx],
            t_cut=tc, substeps=2
        )
        tm_cx_fast, _ = run_unforced_post_cutoff(
            pinit_Puc["F_det_post"][s_cx], pinit_Puc["P_u_tc"][s_cx], pinit_Puc["T_pre_max"][s_cx],
            pinit_Puc["T_tc"][s_cx], pinit_Puc["Td_tc"][s_cx], lam_lt[s_cx], gamma[s_cx], Cu[s_cx], Cd[s_cx],
            10.0, t_cut=tc, substeps=2
        )
        assert float(np.max(np.abs(tm_cx_fast - T_cx_full.max(axis=1)))) < 1e-13

    def _eval_unf_c(tu_val, _pinit=pinit_Puc, _tc=tc):
        return run_unforced_post_cutoff(
            _pinit["F_det_post"], _pinit["P_u_tc"], _pinit["T_pre_max"],
            _pinit["T_tc"], _pinit["Td_tc"], lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
            tu_val, t_cut=_tc, substeps=2
        )[0]

    tu_med_c = float(optimize.brentq(lambda tu: wq(_eval_unf_c(tu), w_Puc, 0.5) - m0_med_c, 3.0, 25.0, xtol=1e-5))
    tu_p15_c = float(optimize.brentq(lambda tu: 100.0 * wmean((_eval_unf_c(tu) > 1.5).astype(float), w_Puc) - m0_p15_c, 2.0, 20.0, xtol=1e-5))
    tu_p20_c = float(optimize.brentq(lambda tu: 100.0 * wmean((_eval_unf_c(tu) > 2.0).astype(float), w_Puc) - m0_p20_c, 8.0, 40.0, xtol=1e-5))
    cutoff_crossovers[tc] = (tu_med_c, tu_p15_c, tu_p20_c, m0_med_c, m0_p15_c, m0_p20_c)
    # Model 0 crossing-frontier median ECS & E[F_aerh] around theta in {1.5, 2.0} C (0 extra ODEs)
    fr_c = {}
    for th_fr in (1.5, 2.0):
        m_fr = np.abs(tm0_c - th_fr) <= 0.05
        w_fr = w0_c[m_fr] / w0_c[m_fr].sum()
        fr_c[th_fr] = (wq(S_vec[sl][m_fr], w_fr, 0.5), wmean(F_aerh[sl][m_fr], w_fr), int(np.sum(m_fr)))
    frontier_diag[tc] = fr_c

    Tps_c, _, _, _, pinit_psc = run_P_S20(tc, P_sol_full, ff_ps, fa_ps, tu_ps, tf_ps, tfa_ps, stoch=False, return_post_init=True)
    _, _, _, _, pinit_psuc = run_P_S20(tc, P_sol_unf, np.zeros(M_PS), np.zeros(M_PS), tu_ps, tf_ps, tfa_ps, stoch=False, return_post_init=True, nt_stop=ic_t + 1)
    Tpsf1_c, _, _, _ = run_P_S20(tc, P_sol_f1, np.ones(M_PS), np.zeros(M_PS), tu_ps, np.full(M_PS, 60.0), tfa_ps, stoch=False)
    tms_psou, t21_psou = run_ou_ensemble(pinit_psc, lam_ps, gam_ps, Cu_ps, Cd_ps, tf_ps, tu_ps, 0.30, 7700 + tc, K=K_OU, substeps=2)
    st_psou = summarize_ou_ensemble(tms_psou, t21_psou, pinit_psc, w_ps_eq, compute_se=False)
    tms_psu, t21_psu = run_ou_ensemble(pinit_psuc, lam_ps, gam_ps, Cu_ps, Cd_ps, tf_ps, tu_ps, 0.30, 7700 + tc, K=K_OU, substeps=2)
    st_psu = summarize_ou_ensemble(tms_psu, t21_psu, pinit_psuc, w_ps_eq, compute_se=False)

    tm_s, tm1870_s, da_s, t21_s, _, _ = s22_cache[tc]
    p15_s, p20_s = 100.0 * float(np.mean(tm_s > 1.5)), 100.0 * float(np.mean(tm_s > 2.0))
    print(f"\n  --- Cutoff Year {tc} ---")
    print(f"    {'S22 (inflated g,c_l)':24s} | Tmax(1850)={np.median(tm_s):.3f} | Tmax(1870)={np.median(tm1870_s):.3f} "
          f"| dTadd={np.median(da_s):.3f} | P>1.5={p15_s:5.1f}% | P>2.0={p20_s:5.2f}% | T2100={np.median(t21_s):.3f}")
    ps_stats = {}
    for nm_ps, Tmat in [
        ("P-S20 (forced F1, 60y)", Tpsf1_c),
        ("P-S20 (full mean-rev)",  Tps_c),
    ]:
        tm = Tmat.max(axis=1)
        tm1870 = tm - Tmat[:, I1870].mean(axis=1)
        da = tm - Tmat[:, ic_t]
        p15_v, p20_v = 100.0 * float(np.mean(tm > 1.5)), 100.0 * float(np.mean(tm > 2.0))
        ps_stats[nm_ps] = (float(np.median(tm)), float(np.median(da)), p15_v, p20_v)
        print(f"    {nm_ps:24s} | Tmax(1850)={np.median(tm):.3f} | Tmax(1870)={np.median(tm1870):.3f} "
              f"| dTadd={np.median(da):.3f} | P>1.5={p15_v:5.1f}% | P>2.0={p20_v:5.2f}% | T2100={np.median(Tmat[:,-1]):.3f}")
    for nm_ps, st_obj in [
        ("P-S20 (full+OU 0.30)", st_psou),
        ("P-S20 (unforced+OU)",  st_psu),
    ]:
        ps_stats[nm_ps] = (st_obj["med"], st_obj["dt_add"], st_obj["p15"], st_obj["p20"])
        print(f"    {nm_ps:24s} | Tmax(1850)={st_obj['med']:.3f} | Tmax(1870)={st_obj['med_1870']:.3f} "
              f"| dTadd={st_obj['dt_add']:.3f} | P>1.5={st_obj['p15']:5.1f}% | P>2.0={st_obj['p20']:5.2f}% | T2100={st_obj['t2100']:.3f}")
    # Strictly-cooling historical-pattern sub-ensembles (0 extra ODEs)
    tm_ps_c = Tps_c.max(axis=1)
    da_ps_c = tm_ps_c - Tps_c[:, ic_t]
    tm_f1_c = Tpsf1_c.max(axis=1)
    da_f1_c = tm_f1_c - Tpsf1_c[:, ic_t]
    cool_cond[tc] = {
        "s22_all_p20": p20_s,
        "s22": (float(np.median(tm_s[m_cool_s22])), float(np.median(da_s[m_cool_s22])),
                100.0 * float(np.mean(tm_s[m_cool_s22] > 1.5)), 100.0 * float(np.mean(tm_s[m_cool_s22] > 2.0))),
        "ps":  (float(np.median(tm_ps_c[m_cool_ps])), float(np.median(da_ps_c[m_cool_ps])),
                100.0 * float(np.mean(tm_ps_c[m_cool_ps] > 1.5)), 100.0 * float(np.mean(tm_ps_c[m_cool_ps] > 2.0))),
        "f1":  (float(np.median(tm_f1_c[m_cool_f1])), float(np.median(da_f1_c[m_cool_f1])),
                100.0 * float(np.mean(tm_f1_c[m_cool_f1] > 1.5)), 100.0 * float(np.mean(tm_f1_c[m_cool_f1] > 2.0))),
    }
    # Assert regime- and metric-specific ordering vs S22 at each cutoff
    assert ps_stats["P-S20 (full mean-rev)"][0] > float(np.median(tm_s))
    assert ps_stats["P-S20 (full mean-rev)"][1] > float(np.median(da_s))
    assert ps_stats["P-S20 (full mean-rev)"][2] > p15_s
    if tc in (2020, 2026, 2030):
        assert ps_stats["P-S20 (full mean-rev)"][3] < p20_s
    else:
        assert ps_stats["P-S20 (full mean-rev)"][3] > p20_s
    assert ps_stats["P-S20 (forced F1, 60y)"][1] < float(np.median(da_s))
    assert ps_stats["P-S20 (forced F1, 60y)"][2] < p15_s
    assert ps_stats["P-S20 (unforced+OU)"][0] > float(np.median(tm_s))
    assert ps_stats["P-S20 (unforced+OU)"][1] > float(np.median(da_s))
    assert ps_stats["P-S20 (unforced+OU)"][2] > p15_s and ps_stats["P-S20 (unforced+OU)"][3] > p20_s

    tm = T0c.max(axis=1)
    tm1870 = tm - T0c[:, I1870].mean(axis=1)
    da = tm - T0c[:, ic_t]
    print(f"    {'Model 0 (P=0)':24s} | Tmax(1850)={wq(tm,w0_c,0.5):.3f} | Tmax(1870)={wq(tm1870,w0_c,0.5):.3f} "
          f"| dTadd={wq(da,w0_c,0.5):.3f} | P>1.5={100*wmean((tm>1.5).astype(float),w0_c):5.1f}% "
          f"| P>2.0={100*wmean((tm>2.0).astype(float),w0_c):5.2f}% | T2100={wq(T0c[:,-1],w0_c,0.5):.3f}")
    print(f"    {'Model 0 + OU (0.30)':24s} | Tmax(1850)={st_0ouc['med']:.3f} | Tmax(1870)={st_0ouc['med_1870']:.3f} "
          f"| dTadd={st_0ouc['dt_add']:.3f} | P>1.5={st_0ouc['p15']:5.1f}% | P>2.0={st_0ouc['p20']:5.2f}% | T2100={st_0ouc['t2100']:.3f}")
    tm = TPc.max(axis=1)
    tm1870 = tm - TPc[:, I1870].mean(axis=1)
    da = tm - TPc[:, ic_t]
    print(f"    {'Model P (full mean-rev)':24s} | Tmax(1850)={wq(tm,w_Pc,0.5):.3f} | Tmax(1870)={wq(tm1870,w_Pc,0.5):.3f} "
          f"| dTadd={wq(da,w_Pc,0.5):.3f} | P>1.5={100*wmean((tm>1.5).astype(float),w_Pc):5.1f}% "
          f"| P>2.0={100*wmean((tm>2.0).astype(float),w_Pc):5.2f}% | T2100={wq(TPc[:,-1],w_Pc,0.5):.3f}")
    for nm_b, st_obj in [("Model P (full+OU 0.30)", st_Pouc), ("Model P (unforced+OU)", st_Puc)]:
        print(f"    {nm_b:24s} | Tmax(1850)={st_obj['med']:.3f} | Tmax(1870)={st_obj['med_1870']:.3f} "
              f"| dTadd={st_obj['dt_add']:.3f} | P>1.5={st_obj['p15']:5.1f}% | P>2.0={st_obj['p20']:5.2f}% | T2100={st_obj['t2100']:.3f}")

    # Assert bit-identical COM20 consistency between Table 1 (Sec. 3B), Sec. 6A, and Table 3 (Sec. 6B)
    if tc == 2020:
        for k_m in ("med", "med_1870", "dt_add", "p15", "p20", "t2100"):
            assert abs(st_0ouc[k_m] - ou_results[("M0", 0.30)][k_m]) < 1e-12
            assert abs(st_Pouc[k_m] - ou_results[("MP", 0.30)][k_m]) < 1e-12
            assert abs(st_Puc[k_m] - ou_results[("MPu", 0.30)][k_m]) < 1e-12
        assert abs(st_psou["med"] - ps20_com20["P-S20 Full prior + OU (0.30)"]["tm"]) < 1e-12
        assert abs(st_psou["p20"] - ps20_com20["P-S20 Full prior + OU (0.30)"]["p20"]) < 1e-12

print("\n  Full Bayesian pure-unforced crossover timescales tau_u*(t_c) across cutoffs 2020-2040 (Model P vs Model 0):")
for tc in (2020, 2026, 2030, 2040):
    tu_m, tu_15, tu_20, m0m, m015, m020 = cutoff_crossovers[tc]
    rel_15 = ">" if tu_15 > tu_m else "<"
    print(f"    Cutoff {tc} (M0 med={m0m:.3f} K, P>1.5={m015:5.1f}%, P>2.0={m020:5.2f}%): "
          f"tau_u*(med)={tu_m:5.2f} yr, tau_u*(P>1.5)={tu_15:5.2f} yr ({rel_15} med), tau_u*(P>2.0)={tu_20:5.2f} yr")
assert cutoff_crossovers[2020][0] < cutoff_crossovers[2026][0] < cutoff_crossovers[2030][0] < cutoff_crossovers[2040][0]
assert cutoff_crossovers[2020][2] > cutoff_crossovers[2026][2] > cutoff_crossovers[2030][2] and cutoff_crossovers[2020][2] > cutoff_crossovers[2040][2]
assert cutoff_crossovers[2020][1] > cutoff_crossovers[2020][0]
assert all(cutoff_crossovers[tc][1] < cutoff_crossovers[tc][0] for tc in (2026, 2030, 2040))
assert abs(cutoff_crossovers[2020][0] - tau_u_bayes_med) < 1e-4
assert abs(cutoff_crossovers[2020][1] - tau_u_bayes_p15) < 1e-4

med_S_m0 = wq(S_vec, res_m0["w"], 0.5)
print(f"\n  Model 0 crossing-frontier ECS & aerosol diagnostic (|T_peak - theta| <= 0.05 K; ensemble med S={med_S_m0:.2f} K; zero extra ODEs):")
for tc in (2020, 2026, 2030, 2040):
    s15, f15, n15 = frontier_diag[tc][1.5]
    s20, f20, n20 = frontier_diag[tc][2.0]
    rel_s15 = ">" if s15 > med_S_m0 else "<"
    print(f"    Cutoff {tc}: theta=1.5 C (n={n15:4d}): med S={s15:.2f} K ({rel_s15} {med_S_m0:.2f}), E[Faer]={f15:+.2f} W m^-2 | "
          f"theta=2.0 C (n={n20:4d}): med S={s20:.2f} K, E[Faer]={f20:+.2f} W m^-2")
assert frontier_diag[2020][1.5][0] > frontier_diag[2026][1.5][0] > frontier_diag[2030][1.5][0] > frontier_diag[2040][1.5][0]
assert frontier_diag[2020][2.0][0] > frontier_diag[2026][2.0][0] > frontier_diag[2030][2.0][0] > frontier_diag[2040][2.0][0]
assert frontier_diag[2020][1.5][0] > med_S_m0
assert all(frontier_diag[tc][1.5][0] < med_S_m0 for tc in (2026, 2030, 2040))

print("\n  Strictly-cooling historical-pattern conditioning across 2020-2040 (zero extra ODEs):")
print(f"    Sub-ensemble fractions: S22 (gamma>=0.67 <=> eps_eff=gamma/0.67>=1 <=> P_eff<=0 rel. CMIP5/6 mean gamma_0=0.67) = {100*np.mean(m_cool_s22):.1f}%, "
      f"P-S20 full (P_ref<=0) = {100*np.mean(m_cool_ps):.1f}%, P-S20 F1 60y (P_ref<=0) = {100*np.mean(m_cool_f1):.1f}%")
for tc in (2020, 2026, 2030, 2040):
    s22_c = cool_cond[tc]["s22"]
    ps_c = cool_cond[tc]["ps"]
    f1_c = cool_cond[tc]["f1"]
    print(f"    Cutoff {tc}: S22(g>=0.67) Tmax={s22_c[0]:.3f} dTadd={s22_c[1]:.3f} P>1.5={s22_c[2]:5.1f}% P>2.0={s22_c[3]:5.2f}% | "
          f"P-S20 full(P<=0) Tmax={ps_c[0]:.3f} dTadd={ps_c[1]:.3f} P>1.5={ps_c[2]:5.1f}% P>2.0={ps_c[3]:5.2f}% | "
          f"P-S20 F1(P<=0) Tmax={f1_c[0]:.3f} dTadd={f1_c[1]:.3f} P>1.5={f1_c[2]:5.1f}% P>2.0={f1_c[3]:5.2f}%")
assert cool_cond[2020]["s22_all_p20"] / cool_cond[2020]["s22"][3] > 5.0 and cool_cond[2020]["s22"][3] < 0.30
for tc in (2026, 2030, 2040):
    assert cool_cond[tc]["ps"][3] > cool_cond[tc]["s22"][3]
for tc in (2020, 2026, 2030, 2040):
    assert cool_cond[tc]["f1"][3] < cool_cond[tc]["ps"][3]

print("\n  Apples-to-apples multi-cutoff stochastic OU shifts (Model P + OU vs Model 0 + OU, sig=0.30, K=8 CRN):")
for tc in (2020, 2026, 2030, 2040):
    d = ou_mc_shifts[tc]
    print(f"    Cutoff {tc} (M0+OU: {d['m0_med']:.3f} K, {d['m0_p15']:4.1f}%, {d['m0_p20']:5.2f}%): "
          f"MP+OU-M0+OU dTmax={d['dmed_P']:+.3f} K, dP>1.5={d['dp15_P']:+5.1f}+-{d['se_p15_P']:.1f} pp, "
          f"dP>2.0={d['dp20_P']:+5.2f}+-{d['se_p20_P']:.2f} pp | "
          f"MP unf+OU-M0+OU dTmax={d['dmed_U']:+.3f} K, dP>1.5={d['dp15_U']:+4.1f}+-{d['se_p15_U']:.1f} pp, "
          f"dP>2.0={d['dp20_U']:+5.2f}+-{d['se_p20_U']:.2f} pp ({d['rat_U']:.2f}x)")
d_mp_3b, se_mp_3b, d_mpu_3b, se_mpu_3b, rat_u_3b = ou_results[("diff", 0.30)]
assert abs(ou_mc_shifts[2020]["dp20_P"] - d_mp_3b) < 1e-12
assert abs(ou_mc_shifts[2020]["se_p20_P"] - se_mp_3b) < 1e-12
assert abs(ou_mc_shifts[2020]["dp20_U"] - d_mpu_3b) < 1e-12
assert abs(ou_mc_shifts[2020]["se_p20_U"] - se_mpu_3b) < 1e-12
assert abs(ou_mc_shifts[2020]["rat_U"] - rat_u_3b) < 1e-12
assert all(ou_mc_shifts[tc]["dmed_P"] < 0.0 and ou_mc_shifts[tc]["dp15_P"] < 0.0 for tc in (2020, 2026, 2030, 2040))
assert ou_mc_shifts[2020]["dp20_P"] > ou_mc_shifts[2026]["dp20_P"] > ou_mc_shifts[2030]["dp20_P"] > ou_mc_shifts[2040]["dp20_P"]
assert abs(ou_mc_shifts[2020]["dp20_P"]) < 2.0 * ou_mc_shifts[2020]["se_p20_P"]
assert ou_mc_shifts[2026]["dp20_P"] < 0.0 and all(ou_mc_shifts[tc]["dp20_P"] < -2.5 * ou_mc_shifts[tc]["se_p20_P"] for tc in (2030, 2040))
assert ou_mc_shifts[2020]["dmed_U"] < ou_mc_shifts[2026]["dmed_U"] < ou_mc_shifts[2030]["dmed_U"] < ou_mc_shifts[2040]["dmed_U"] and ou_mc_shifts[2020]["dmed_U"] < 0.0 < ou_mc_shifts[2040]["dmed_U"]
assert ou_mc_shifts[2020]["dp15_U"] > ou_mc_shifts[2026]["dp15_U"] and ou_mc_shifts[2026]["dp15_U"] < -1.0 and ou_mc_shifts[2030]["dp15_U"] < -1.0
assert all(ou_mc_shifts[tc]["dp20_U"] > 2.0 and ou_mc_shifts[tc]["dp20_U"] > 5.0 * ou_mc_shifts[tc]["se_p20_U"] for tc in (2020, 2026, 2030, 2040))
assert ou_mc_shifts[2020]["rat_U"] > ou_mc_shifts[2026]["rat_U"] > ou_mc_shifts[2030]["rat_U"] > ou_mc_shifts[2040]["rat_U"] > 1.05

# ==============================================================================
# SECTION 7: GLOBAL SENSITIVITY & VARIANCE DECOMPOSITION (MODEL P, M=30,000)
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 7: VARIANCE DECOMPOSITION OF PEAK WARMING IN MODEL P (COM20, M=30,000)")
print("=" * 88)


def sobol_first_order(x, y, w, nbins=25):
    """Binned correlation ratio eta^2 = Var(E[Y|X])/Var(Y) (on correlated draws; 25-bin finite-sample floor (nbins-1)/ESS ~ 0.33%)."""
    idx = np.argsort(x)
    ys, ws = y[idx], w[idx]
    cw = np.cumsum(ws)
    y_bar = np.sum(ws * ys)
    y_var = np.sum(ws * (ys - y_bar) ** 2)
    edges = np.linspace(0.0, 1.0, nbins + 1)
    var_cond = 0.0
    for b in range(nbins):
        mask = (cw >= edges[b]) & (cw <= edges[b + 1]) if b == 0 else (cw > edges[b]) & (cw <= edges[b + 1])
        wb = ws[mask].sum()
        if wb > 0:
            yb = np.sum(ws[mask] * ys[mask]) / wb
            var_cond += wb * (yb - y_bar) ** 2
    return float(var_cond / y_var)


wP = res_mP["w"]
tmP = res_mP["tm"]
dtP = res_mP["dt_add"]
PmP = res_mP["Pm"]
var_tm = wsd(tmP, wP) ** 2
var_dt = wsd(dtP, wP) ** 2
print(f"  Deterministic Model P: Var(T_peak) = {var_tm:.5f} K^2 (SD = {np.sqrt(var_tm):.4f} K), "
      f"Var(dT_add) = {var_dt:.5f} K^2 (SD = {np.sqrt(var_dt):.4f} K)")

vars_list = [
    ("Climate sensitivity S",         S_vec),
    ("Aerosol forcing F_aerh",        F_aerh),
    ("Ocean mixing gamma",            gamma),
    ("Pattern strength P_ref",        PmP),
    ("Forced fraction f_forced",      ff_main),
    ("Upper heat capacity C_u",       Cu),
    ("Aerosol-forced share f_aer",    fa_main),
    ("Unforced timescale log(tau_u)", np.log(tu_main)),
    ("Deep heat capacity C_d",        Cd),
    ("Forced timescale log(tau_f)",   np.log(tf_main)),
]
for vname, x in vars_list:
    print(f"    {vname:30s}: eta^2(T_peak) = {100*sobol_first_order(x, tmP, wP):5.1f}%, "
          f"eta^2(dT_add) = {100*sobol_first_order(x, dtP, wP):5.1f}%")

W_s = np.sqrt(wP)
X_all = np.column_stack([
    np.ones(M_MAIN), F_aerh, PmP, S_vec, ff_main, fa_main, np.log(tu_main), np.log(tf_main),
    gamma, Cu, Cd, PmP * ff_main, PmP * np.log(tu_main), PmP * fa_main, F_aerh * S_vec
])
X_nop = np.column_stack([np.ones(M_MAIN), F_aerh, PmP, S_vec, gamma, Cu, Cd, F_aerh * S_vec])
for ylbl, yvec, yvar in [("T_peak", tmP, var_tm), ("dT_add", dtP, var_dt)]:
    b_all = np.linalg.lstsq(X_all * W_s[:, None], yvec * W_s, rcond=None)[0]
    b_nop = np.linalg.lstsq(X_nop * W_s[:, None], yvec * W_s, rcond=None)[0]
    r2_all = 1.0 - float(np.sum(wP * (yvec - X_all @ b_all) ** 2)) / yvar
    r2_nop = 1.0 - float(np.sum(wP * (yvec - X_nop @ b_nop) ** 2)) / yvar
    print(f"  Polynomial R^2({ylbl}): full = {100*r2_all:.1f}%, without pattern-evolution = {100*r2_nop:.1f}% "
          f"-> incremental pattern-evolution dR^2 = {100*(r2_all - r2_nop):.1f}%")

var_ou30 = ou_results[("MP", 0.30)]["sd"] ** 2
var_ou20 = ou_results[("MP", 0.20)]["sd"] ** 2
print(f"  Stochastic OU variance inflation on Var(T_peak) (K={K_OU} pooled, {K_OU*M_MAIN:,} trajectories): "
      f"sig=0.20 -> +{100*(var_ou20-var_tm)/var_tm:.1f}% (SD {np.sqrt(var_tm):.3f}->{np.sqrt(var_ou20):.3f} K); "
      f"sig=0.30 -> +{100*(var_ou30-var_tm)/var_tm:.1f}% (SD {np.sqrt(var_tm):.3f}->{np.sqrt(var_ou30):.3f} K)")

elapsed = time.time() - T_START
print("\n" + "=" * 88)
print(f"ALL VERIFICATION ASSERTIONS PASSED IN {elapsed:.1f} s (exit 0).")
print("=" * 88)
