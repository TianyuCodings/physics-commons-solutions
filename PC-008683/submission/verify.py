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
from scipy import linalg

T_START = time.time()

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
                     waning_post2014=0.0, return_states=False, nt_stop=None):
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
    u_hist = build_unforced_shape(t_cut, waning_post2014=waning_post2014)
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
    if return_states:
        return T_out, Td_out, Tp_out, N_out, P_tot, alpha_f, int_N_acc
    return T_out, N_out, P_tot, alpha_f


def importance_weights(T, N, dT_obs=1.03, sig_T=0.10, N_obs=0.79, sig_N=0.16):
    dTm = T[:, I2012].mean(axis=1) - T[:, I1870].mean(axis=1)
    Nm = N[:, I2012].mean(axis=1)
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


def split_half_se(vals, w, fn):
    """Exact split-half Monte Carlo standard error estimate."""
    n2 = len(vals) // 2
    w1 = w[:n2] / w[:n2].sum()
    w2 = w[n2:] / w[n2:].sum()
    return 0.5 * abs(fn(vals[:n2], w1) - fn(vals[n2:], w2))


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
print(f"  Rejection-sampled S22 ensemble: {np.sum(m_s22)}/{N_S22} ({100*np.mean(m_s22):.2f}%) accepted")
print(f"  S22 ocean posterior medians: gamma = {np.median(g_s22[m_s22]):.3f} W m^-2 K^-1 "
      f"[17-83%: {np.percentile(g_s22[m_s22],17):.2f}-{np.percentile(g_s22[m_s22],83):.2f}], "
      f"c_u = {np.median(Cs_s22[m_s22]):.2f}, c_l = {np.median(Co_s22[m_s22]):.1f} W yr m^-2 K^-1")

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
        N_s22 = (Cs_s22[m_s22, None] * np.gradient(Tsc / 1.11, 1.0, axis=1)
                 + Co_s22[m_s22, None] * np.gradient(Toc, 1.0, axis=1))
        N_s22_0618 = N_s22[:, I2012].mean(axis=1)
        dN_s22 = N_s22_0618 - N_s22[:, I1870].mean(axis=1)
        print(f"  S22 EEI overshoot diagnostic (2006-2018): N = {np.median(N_s22_0618):.3f} W m^-2 "
              f"[17-83%: {np.percentile(N_s22_0618,17):.2f}-{np.percentile(N_s22_0618,83):.2f}] "
              f"(dN = {np.median(dN_s22):.3f} vs AR6 0.79 [0.52-1.06] W m^-2)")
        print(f"  S22 preindustrial volcanic baseline T(1861-1880) = {np.median(t1870):+.3f} K (rel 1850)")
        assert 1.05 < np.median(N_s22_0618) < 1.30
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

# 2A. Exact algebraic isomorphism: (eps*gamma, eps*Cd) with eps=1 == Geoffroy efficacy model
print("\n[2A] Exact Isomorphism, Stability & 10-yr Step-Response Over-Damping:")
lam_t, g_t, Cu_t, Cd_t, eps_t = 1.20, 0.67, 8.2, 110.0, 2.12
A_eff = np.array([[-(lam_t + eps_t * g_t) / Cu_t, (eps_t * g_t) / Cu_t],
                  [g_t / Cd_t, -g_t / Cd_t]])
A_s22 = np.array([[-(lam_t + (eps_t * g_t)) / Cu_t, (eps_t * g_t) / Cu_t],
                  [(eps_t * g_t) / (eps_t * Cd_t), -(eps_t * g_t) / (eps_t * Cd_t)]])
b_vec = np.array([1.0 / Cu_t, 0.0])
t_grid = np.linspace(0.0, 100.0, 201)
T_eff_step = np.array([(linalg.solve(A_eff, linalg.expm(A_eff * t) - np.eye(2)) @ b_vec)[0] for t in t_grid])
T_s22_step = np.array([(linalg.solve(A_s22, linalg.expm(A_s22 * t) - np.eye(2)) @ b_vec)[0] for t in t_grid])
max_iso_err = float(np.max(np.abs(T_eff_step - T_s22_step)))
print(f"  Algebraic isomorphism max |T_eff(t) - T_S22(t)| over 0-100 yr = {max_iso_err:.2e} K")
assert max_iso_err < 1e-12

# Compare 10-yr unit step response: physical ocean (gamma=0.67) vs Sherwood inflated (gamma=1.45, Cd=164)
A_phys = np.array([[-(lam_t + 0.67) / Cu_t, 0.67 / Cu_t], [0.67 / 110.0, -0.67 / 110.0]])
A_inf = np.array([[-(lam_t + 1.45) / Cu_t, 1.45 / Cu_t], [1.45 / 164.0, -1.45 / 164.0]])
r10_phys = float((linalg.solve(A_phys, linalg.expm(A_phys * 10.0) - np.eye(2)) @ b_vec)[0])
r10_inf = float((linalg.solve(A_inf, linalg.expm(A_inf * 10.0) - np.eye(2)) @ b_vec)[0])
print(f"  10-yr unit-step response: physical ocean (g=0.67) = {r10_phys:.3f} vs S22 proxy (g=1.45) = {r10_inf:.3f} K/(W m^-2) "
      f"({100*(r10_inf - r10_phys)/r10_phys:+.1f}% over-damping)")

# Positive-real impedance stability check across parameter grid
max_re_pole = -1e9
for af_test in [0.0, 0.5, 1.5, 4.0]:
    for tf_test in [10.0, 60.0, 200.0]:
        A3 = np.array([
            [-(lam_t + g_t + af_test) / Cu_t, g_t / Cu_t, af_test / Cu_t],
            [g_t / Cd_t, -g_t / Cd_t, 0.0],
            [1.0 / tf_test, 0.0, -1.0 / tf_test],
        ])
        max_re_pole = max(max_re_pole, float(np.max(np.real(np.linalg.eigvals(A3)))))
print(f"  3-state EBM positive-real stability: max Re(pole) across alpha_f in [0,4] = {max_re_pole:.4e} yr^-1 (< 0)")
assert max_re_pole < -1e-4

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
assert rel_cons_err < 1e-12 and step_diff_peak < 2e-3 and P_cal_err < 5e-3

# 2C. Analytical Sign-Flip Crossover Boundary phi_crit
print("\n[2C] Analytical Sign-Flip Crossover Theory (phi_rel(t'_*) vs phi_crit):")


def stylized_post_cutoff(lam_v, gam_v, cu_v, cd_v, af_v, tf_v, F0, T0, Td0, Tp0,
                         dF_step, F_ch4, tau_ch4, F_co2, tau_co2, Pu0, tau_u, t_max=80.0, dt=0.1):
    n = int(t_max / dt) + 1
    t = np.linspace(0.0, t_max, n)
    T, Td, Tp = T0, Td0, Tp0
    Ts = np.zeros(n)
    Ts[0] = T
    for k in range(n - 1):
        tk = t[k]
        tm = tk + 0.5 * dt
        Fk = F0 + dF_step - F_ch4 * (1 - np.exp(-tk / tau_ch4)) - F_co2 * (1 - np.exp(-tk / tau_co2)) + Pu0 * np.exp(-tk / tau_u)
        Fm = F0 + dF_step - F_ch4 * (1 - np.exp(-tm / tau_ch4)) - F_co2 * (1 - np.exp(-tm / tau_co2)) + Pu0 * np.exp(-tm / tau_u)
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
    im = int(np.argmax(Ts))
    return float(Ts[im]), float(t[im]), float(Ts[-1])


T0_an, N0_an = 1.16, 0.80
Td0_an = T0_an - (N0_an - 0.15) / 0.67
P_an = -0.45
for cname, lam0_a, lamP_a, Fa0_a in [
    ("Process+Paleo anchored (S: 2.95->3.31 K)", F2X / 2.95, F2X / 3.31, -1.05 * 1.086),
    ("Historical-Only unanchored (S: 3.37->4.46 K)", F2X / 3.37, F2X / 4.46, -1.15 * 1.086),
]:
    Tp0_a, tpk0_a, T80_0_a = stylized_post_cutoff(
        lam0_a, 0.67, 8.2, 110.0, 0.0, 60.0, 3.506 + Fa0_a, T0_an, Td0_an, T0_an,
        -Fa0_a - 0.458, 0.537, 11.0, 0.72, 35.0, 0.0, 15.0
    )
    FaP_a = Fa0_a - P_an - (lam0_a - lamP_a) * T0_an
    phi_crit = 1.0 - (lam0_a - lamP_a) * T0_an / abs(P_an)
    print(f"  {cname}: phi_crit = {phi_crit:.2f} (baseline T_peak={Tp0_a:.3f} K at t'={tpk0_a:.1f} yr)")
    shifts_u = []
    for tu_a in (3.0, 5.0, 8.0, 12.0, 20.0, 40.0):
        TpP_a, tpkP_a, T80P_a = stylized_post_cutoff(
            lamP_a, 0.67, 8.2, 110.0, 0.0, 60.0, 3.506 + FaP_a, T0_an, Td0_an, T0_an,
            -FaP_a - 0.458, 0.537, 11.0, 0.72, 35.0, P_an, tu_a
        )
        shifts_u.append((tu_a, TpP_a - Tp0_a))
        print(f"    Unforced tau_u={tu_a:4.1f} yr: dT_peak = {TpP_a - Tp0_a:+.3f} K (t'_pk={tpkP_a:4.1f} yr), dT(80yr) = {T80P_a - T80_0_a:+.3f} K")
    for tf_a in (30.0, 60.0, 150.0):
        dTp0 = T0_an * tf_a / (tf_a + 35.0)
        af_a = abs(P_an) / dTp0
        TpP_a, tpkP_a, T80P_a = stylized_post_cutoff(
            lamP_a, 0.67, 8.2, 110.0, af_a, tf_a, 3.506 + FaP_a, T0_an, Td0_an, T0_an - dTp0,
            -FaP_a - 0.458, 0.537, 11.0, 0.72, 35.0, 0.0, 15.0
        )
        print(f"    Forced F1 tau_f={tf_a:5.1f} yr: dT_peak = {TpP_a - Tp0_a:+.3f} K (t'_pk={tpkP_a:4.1f} yr), dT(80yr) = {T80P_a - T80_0_a:+.3f} K")
    if "anchored" in cname and "unanchored" not in cname:
        assert shifts_u[0][1] > 0.0 and shifts_u[-1][1] < 0.0  # Sign flip proven!

# ==============================================================================
# SECTION 3: MAIN BAYESIAN INFERENCE (MODEL 0 vs MODEL P) & APPLES-TO-APPLES OU
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 3: JOINT BAYESIAN INFERENCE AT COM20 (M=30,000, PHYSICAL CMIP5/6 OCEAN)")
print("=" * 88)

rng = np.random.default_rng(202601)
M_MAIN = 30000
lam_lt = np.clip(rng.normal(1.20, 0.35, M_MAIN), 0.45, 3.0)  # AR6/S20 process+paleo
S_vec = F2X / lam_lt
F_aerh = np.clip(rng.normal(-1.05, 0.40, M_MAIN), -2.5, 0.2)  # Bellouin/AR6 aerosol ERF
Cu = np.clip(rng.normal(8.2, 1.4, M_MAIN), 3.0, 15.0)         # Geoffroy 2013a / Dvorak 2022
Cd = np.clip(rng.normal(110.0, 45.0, M_MAIN), 25.0, 260.0)    # Geoffroy 2013a
gamma = np.clip(rng.normal(0.67, 0.18, M_MAIN), 0.20, 1.40)   # Geoffroy 2013a / Dvorak 2022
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
I2020 = int(np.where(YR == 2020)[0][0])


def report_bayesian(label, T, N, P, print_full=False):
    w, ess, dTm, Nm = importance_weights(T, N)
    tm = T.max(axis=1)
    t1870 = T[:, I1870].mean(axis=1)
    tm_1870 = tm - t1870
    dt_add = tm - T[:, I2020]
    t2100 = T[:, -1]
    ypk = YR[T.argmax(axis=1)].astype(float)
    Pm = P[:, I2012].mean(axis=1) - P[:, I1870].mean(axis=1)
    p15 = 100.0 * float(np.sum(w * (tm > 1.5)))
    p20 = 100.0 * float(np.sum(w * (tm > 2.0)))
    p15_1870 = 100.0 * float(np.sum(w * (tm_1870 > 1.5)))
    p20_1870 = 100.0 * float(np.sum(w * (tm_1870 > 2.0)))
    se_tm = split_half_se(tm, w, lambda x, ww: wq(x, ww, 0.5))
    se_p15 = split_half_se((tm > 1.5).astype(float), w, lambda x, ww: 100.0 * wmean(x, ww))
    se_p20 = split_half_se((tm > 2.0).astype(float), w, lambda x, ww: 100.0 * wmean(x, ww))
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


T0_m, N0_m, P0_m, _ = run_explicit_ebm(
    Fn20, Fa20, lam_lt, gamma, Cu, Cd, np.zeros(M_MAIN), np.zeros(M_MAIN), np.zeros(M_MAIN),
    tu_main, tf_main, tfa_main, t_cut=2020, substeps=2
)
res_m0 = report_bayesian("Model 0 (det, P=0)", T0_m, N0_m, P0_m, print_full=True)

TP_m, NP_m, PP_m, _ = run_explicit_ebm(
    Fn20, Fa20, lam_lt, gamma, Cu, Cd, Pref_s20, ff_main, fa_main,
    tu_main, tf_main, tfa_main, t_cut=2020, substeps=2
)
res_mP = report_bayesian("Model P (det, full prior)", TP_m, NP_m, PP_m, print_full=True)

# Apples-to-apples stochastic OU comparison (same future noise amplitude in Model 0 + OU vs Model P + OU)
print("\n[3B] Apples-to-Apples Stochastic OU Decomposition (Jensen uplift vs historical pattern shift):")
ou_results = {}
for sig_ou in (0.20, 0.30):
    T0_ou, N0_ou, P0_ou, _ = run_explicit_ebm(
        Fn20, Fa20, lam_lt, gamma, Cu, Cd, np.zeros(M_MAIN), np.zeros(M_MAIN), np.zeros(M_MAIN),
        tu_main, tf_main, tfa_main, t_cut=2020, substeps=2,
        stochastic_ou=True, sigma_ou=sig_ou, rng=np.random.default_rng(700 + int(100 * sig_ou))
    )
    ou_results[("M0", sig_ou)] = report_bayesian(f"Model 0 + OU (sig={sig_ou:.2f})", T0_ou, N0_ou, P0_ou)
    TP_ou, NP_ou, PP_ou, _ = run_explicit_ebm(
        Fn20, Fa20, lam_lt, gamma, Cu, Cd, Pref_s20, ff_main, fa_main,
        tu_main, tf_main, tfa_main, t_cut=2020, substeps=2,
        stochastic_ou=True, sigma_ou=sig_ou, rng=np.random.default_rng(700 + int(100 * sig_ou))
    )
    ou_results[("MP", sig_ou)] = report_bayesian(f"Model P + OU (sig={sig_ou:.2f})", TP_ou, NP_ou, PP_ou)
    TPu_ou, NPu_ou, PPu_ou, _ = run_explicit_ebm(
        Fn20, Fa20, lam_lt, gamma, Cu, Cd, Pref_s20, np.zeros(M_MAIN), np.zeros(M_MAIN),
        tu_main, tf_main, tfa_main, t_cut=2020, substeps=2,
        stochastic_ou=True, sigma_ou=sig_ou, rng=np.random.default_rng(700 + int(100 * sig_ou))
    )
    ou_results[("MPu", sig_ou)] = report_bayesian(f"Model P unf + OU (sig={sig_ou:.2f})", TPu_ou, NPu_ou, PPu_ou)

assert res_m0["ess"] > 5500 and res_mP["ess"] > 5500
assert res_mP["med"] < res_m0["med"]  # Mean-reverting shift is negative under Process+Paleo prior
assert ou_results[("MPu", 0.30)]["p20"] > ou_results[("M0", 0.30)]["p20"]  # 2.0C tail rises even apples-to-apples!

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
for rname, ffv, fav, tuv, tfv, tfav, stoch in regimes:
    Tr, Nr, Pr, _ = run_explicit_ebm(
        Fn20[sl], Fa20[sl], lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
        Pref_s20[sl], ffv, fav, tuv, tfv, tfav, t_cut=2020, substeps=2,
        stochastic_ou=stoch, sigma_ou=0.30, rng=np.random.default_rng(4242)
    )
    wr, _, _, _ = importance_weights(Tr, Nr)
    tmr = Tr.max(axis=1)
    dar = tmr - Tr[:, I2020]
    t21 = Tr[:, -1]
    med_r = wq(tmr, wr, 0.5)
    p15_r = 100.0 * wmean((tmr > 1.5).astype(float), wr)
    p20_r = 100.0 * wmean((tmr > 2.0).astype(float), wr)
    t21_r = wq(t21, wr, 0.5)
    regime_meds[rname] = med_r
    print(f"  {rname:33s} | Tmax={med_r:.3f} ({med_r-m0_med:+.3f}) | dTadd={wq(dar,wr,0.5):.3f} "
          f"| P>1.5={p15_r:5.1f}% ({p15_r-m0_p15:+5.1f}pp) | P>2.0={p20_r:5.2f}% ({p20_r-m0_p20:+5.2f}pp) "
          f"| T2100={t21_r:.3f} ({t21_r-m0_2100:+.3f})")

# Verify monotonicity with tau_u and ordering F1(slow) < full < F2/fast-U < U+OU
assert regime_meds["Pure unforced (tau_u=5 yr)"] > regime_meds["Pure unforced (tau_u=10 yr)"] > regime_meds["Pure unforced (tau_u=20 yr)"] > regime_meds["Pure unforced (tau_u=40 yr)"]
assert regime_meds["Pure forced F1 GHG (tau_f=150y)"] < regime_meds["Full prior mixture (mean-rev)"] < regime_meds["Pure unforced (tau_u=10 yr)"]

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
T_h0, N_h0, _, _ = run_explicit_ebm(
    Fn20[sl], Fa20[sl], lam_flat, gamma[sl], Cu[sl], Cd[sl],
    np.zeros(M_SW), np.zeros(M_SW), np.zeros(M_SW), tu_main[sl], tf_main[sl], tfa_main[sl], t_cut=2020, substeps=2
)
T_hP, N_hP, _, _ = run_explicit_ebm(
    Fn20[sl], Fa20[sl], lam_flat, gamma[sl], Cu[sl], Cd[sl],
    Pref_s20[sl], ff_main[sl], fa_main[sl], tu_main[sl], tf_main[sl], tfa_main[sl], t_cut=2020, substeps=2
)
for lbl, Ta, Na in [("COM20 Hist-Only Model 0 (P=0)", T_h0, N_h0), ("COM20 Hist-Only Model P (full)", T_hP, N_hP)]:
    wh, _, _, _ = importance_weights(Ta, Na)
    tmh = Ta.max(axis=1)
    print(f"  {lbl:34s} | S={wq(S_flat,wh,0.5):.2f} [17-83%: {wq(S_flat,wh,0.17):.2f}-{wq(S_flat,wh,0.83):.2f}] "
          f"| Faer={wq(F_aerh[sl],wh,0.5):+.2f} | Tmax={wq(tmh,wh,0.5):.3f} "
          f"| P>1.5={100*wmean((tmh>1.5).astype(float),wh):5.1f}% | P>2.0={100*wmean((tmh>2.0).astype(float),wh):5.2f}% | T2100={wq(Ta[:,-1],wh,0.5):.3f}")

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
teq_vals = {}
for lbl, Ta, Na in [("Const-Forcing Hist-Only (P=0)", T_cf0, N_cf0), ("Const-Forcing Hist-Only (P!=0)", T_cfP, N_cfP)]:
    wh, _, _, _ = importance_weights(Ta, Na)
    Teq = (Fn_cf[:, I2020] + Fa_cf[:, I2020]) / lam_flat
    teq_vals[lbl] = wq(Teq, wh, 0.5)
    print(f"  {lbl:34s} | S={wq(S_flat,wh,0.5):.2f} | T_eq={wq(Teq,wh,0.5):.2f} K "
          f"[5-95%: {wq(Teq,wh,0.05):.2f}-{wq(Teq,wh,0.95):.2f}] | T_2100={wq(Ta[:,-1],wh,0.5):.3f} K")
assert teq_vals["Const-Forcing Hist-Only (P!=0)"] - teq_vals["Const-Forcing Hist-Only (P=0)"] > 0.70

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


def run_P_S20(t_cut, P_sol, ffv, fav, tuv, tfv, tfav, stoch=False, sig_ou=0.30):
    Fn4, Raer = build_scenario_forcing(t_cut)
    Fn = Fn4[cp_ps]
    Fa = (Faer_ps / DAER_UNIT_0618)[:, None] * Raer[None, :]
    T2, N2, P2, _ = run_explicit_ebm(
        Fn, Fa, lam_ps, gam_ps, Cu_ps, Cd_ps, P_sol, ffv, fav, tuv, tfv, tfav,
        t_cut=t_cut, substeps=2, stochastic_ou=stoch, sigma_ou=sig_ou, rng=np.random.default_rng(7700 + t_cut)
    )
    return T2, N2, P2


P_sol_full = calibrate_P_for_S20(ff_ps, fa_ps, tu_ps, tf_ps, tfa_ps)
P_sol_unf = calibrate_P_for_S20(np.zeros(M_PS), np.zeros(M_PS), tu_ps, tf_ps, tfa_ps)
P_sol_f1 = calibrate_P_for_S20(np.ones(M_PS), np.zeros(M_PS), tu_ps, np.full(M_PS, 60.0), tfa_ps)
P_sol_f2 = calibrate_P_for_S20(np.ones(M_PS), np.ones(M_PS), tu_ps, tf_ps, np.full(M_PS, 10.0))

print("\n[6A] P-S20 Regime Diagnostics at COM20 (preserving exact S20 marginal P(S, F_aerh)):")
for pname, Psv, ffv, fav, tuv, tfv, tfav, st in [
    ("P-S20 Full prior (mean-rev)",    P_sol_full, ff_ps, fa_ps, tu_ps, tf_ps, tfa_ps, False),
    ("P-S20 Pure unforced (tau=10y)",  P_sol_unf,  np.zeros(M_PS), np.zeros(M_PS), np.full(M_PS, 10.0), tf_ps, tfa_ps, False),
    ("P-S20 Pure unforced + OU (15y)", P_sol_unf,  np.zeros(M_PS), np.zeros(M_PS), np.full(M_PS, 15.0), tf_ps, tfa_ps, True),
    ("P-S20 Pure forced F1 (tau=60y)", P_sol_f1,   np.ones(M_PS),  np.zeros(M_PS), tu_ps, np.full(M_PS, 60.0), tfa_ps, False),
    ("P-S20 Pure forced F2 aer (10y)", P_sol_f2,   np.ones(M_PS),  np.ones(M_PS),  tu_ps, tf_ps, np.full(M_PS, 10.0), False),
]:
    T2, N2, P2 = run_P_S20(2020, Psv, ffv, fav, tuv, tfv, tfav, stoch=st)
    Nm = N2[:, I2012].mean(axis=1)
    Pm = P2[:, I2012].mean(axis=1) - P2[:, I1870].mean(axis=1)
    tm = T2.max(axis=1)
    tm_1870 = tm - T2[:, I1870].mean(axis=1)
    da = tm - T2[:, I2020]
    print(f"  {pname:32s} | N={np.median(Nm):.3f} | Pref={np.median(Pm):+.3f} "
          f"| Tmax(1850)={np.median(tm):.3f} | Tmax(1870)={np.median(tm_1870):.3f} | dTadd={np.median(da):.3f} "
          f"| P>1.5={100*np.mean(tm>1.5):5.1f}% | P>2.0={100*np.mean(tm>2.0):5.2f}% | T2100={np.median(T2[:,-1]):.3f}")
    if "Full prior" in pname:
        # Must automatically recover IPCC AR6 EEI (~0.75-0.80) AND higher dT_add than S22!
        assert 0.68 < np.median(Nm) < 0.85
        assert np.median(da) > np.median(s22_cache[2020][2]) + 0.02

print("\n[6B] Multi-Cutoff Comparison (2020, 2026, 2030, 2040):")
for tc in (2020, 2026, 2030, 2040):
    ic_t = int(np.where(YR == tc)[0][0])
    Fn4c, Raerc = build_scenario_forcing(tc)
    Fnc = Fn4c[c_idx[sl]]
    Fac = (F_aerh[sl] / DAER_UNIT_0618)[:, None] * Raerc[None, :]
    T0c, N0c, _, _ = run_explicit_ebm(Fnc, Fac, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
                                      np.zeros(M_SW), np.zeros(M_SW), np.zeros(M_SW), tu_main[sl], tf_main[sl], tfa_main[sl], t_cut=tc, substeps=2)
    TPc, NPc, _, _ = run_explicit_ebm(Fnc, Fac, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
                                      Pref_s20[sl], ff_main[sl], fa_main[sl], tu_main[sl], tf_main[sl], tfa_main[sl], t_cut=tc, substeps=2)
    TPouc, NPouc, _, _ = run_explicit_ebm(Fnc, Fac, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
                                          Pref_s20[sl], ff_main[sl], fa_main[sl], tu_main[sl], tf_main[sl], tfa_main[sl], t_cut=tc, substeps=2,
                                          stochastic_ou=True, sigma_ou=0.30, rng=np.random.default_rng(730))
    TPuc, NPuc, _, _ = run_explicit_ebm(Fnc, Fac, lam_lt[sl], gamma[sl], Cu[sl], Cd[sl],
                                        Pref_s20[sl], np.zeros(M_SW), np.zeros(M_SW), tu_main[sl], tf_main[sl], tfa_main[sl], t_cut=tc, substeps=2,
                                        stochastic_ou=True, sigma_ou=0.30, rng=np.random.default_rng(730))
    Tps_c, _, _ = run_P_S20(tc, P_sol_full, ff_ps, fa_ps, tu_ps, tf_ps, tfa_ps, stoch=False)
    Tpsu_c, _, _ = run_P_S20(tc, P_sol_unf, np.zeros(M_PS), np.zeros(M_PS), tu_ps, tf_ps, tfa_ps, stoch=True)

    tm_s, tm1870_s, da_s, t21_s, _, _ = s22_cache[tc]
    print(f"\n  --- Cutoff Year {tc} ---")
    print(f"    {'S22 (inflated g,c_l)':24s} | Tmax(1850)={np.median(tm_s):.3f} | Tmax(1870)={np.median(tm1870_s):.3f} "
          f"| dTadd={np.median(da_s):.3f} | P>1.5={100*np.mean(tm_s>1.5):5.1f}% | P>2.0={100*np.mean(tm_s>2.0):5.2f}% | T2100={np.median(t21_s):.3f}")
    for nm_ps, Tmat in [("P-S20 (full mean-rev)", Tps_c), ("P-S20 (unforced+OU)", Tpsu_c)]:
        tm = Tmat.max(axis=1)
        tm1870 = tm - Tmat[:, I1870].mean(axis=1)
        da = tm - Tmat[:, ic_t]
        print(f"    {nm_ps:24s} | Tmax(1850)={np.median(tm):.3f} | Tmax(1870)={np.median(tm1870):.3f} "
              f"| dTadd={np.median(da):.3f} | P>1.5={100*np.mean(tm>1.5):5.1f}% | P>2.0={100*np.mean(tm>2.0):5.2f}% | T2100={np.median(Tmat[:,-1]):.3f}")
    for nm_b, Tmat, Nmat in [("Model 0 (P=0)", T0c, N0c), ("Model P (full mean-rev)", TPc, NPc),
                             ("Model P (full+OU 0.30)", TPouc, NPouc), ("Model P (unforced+OU)", TPuc, NPuc)]:
        wb, _, _, _ = importance_weights(Tmat, Nmat)
        tm = Tmat.max(axis=1)
        tm1870 = tm - Tmat[:, I1870].mean(axis=1)
        da = tm - Tmat[:, ic_t]
        print(f"    {nm_b:24s} | Tmax(1850)={wq(tm,wb,0.5):.3f} | Tmax(1870)={wq(tm1870,wb,0.5):.3f} "
              f"| dTadd={wq(da,wb,0.5):.3f} | P>1.5={100*wmean((tm>1.5).astype(float),wb):5.1f}% "
              f"| P>2.0={100*wmean((tm>2.0).astype(float),wb):5.2f}% | T2100={wq(Tmat[:,-1],wb,0.5):.3f}")

# ==============================================================================
# SECTION 7: GLOBAL SENSITIVITY & VARIANCE DECOMPOSITION (MODEL P, M=30,000)
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 7: VARIANCE DECOMPOSITION OF PEAK WARMING IN MODEL P (COM20, M=30,000)")
print("=" * 88)


def sobol_first_order(x, y, w, nbins=25):
    idx = np.argsort(x)
    ys, ws = y[idx], w[idx]
    cw = np.cumsum(ws)
    y_bar = np.sum(ws * ys)
    y_var = np.sum(ws * (ys - y_bar) ** 2)
    edges = np.linspace(0.0, 1.0, nbins + 1)
    var_cond = 0.0
    for b in range(nbins):
        mask = (cw >= edges[b]) & (cw <= edges[b + 1])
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
print(f"  Stochastic OU variance inflation on Var(T_peak): "
      f"sig=0.20 -> +{100*(var_ou20-var_tm)/var_tm:.1f}% (SD {np.sqrt(var_tm):.3f}->{np.sqrt(var_ou20):.3f} K); "
      f"sig=0.30 -> +{100*(var_ou30-var_tm)/var_tm:.1f}% (SD {np.sqrt(var_tm):.3f}->{np.sqrt(var_ou30):.3f} K)")

elapsed = time.time() - T_START
print("\n" + "=" * 88)
print(f"ALL VERIFICATION ASSERTIONS PASSED IN {elapsed:.1f} s (exit 0).")
print("=" * 88)
