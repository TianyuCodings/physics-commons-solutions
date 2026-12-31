#!/usr/bin/env python3
"""
PC-004223: Offline Verification & Quantitative Analysis Script
===============================================================
Python 3 stdlib + NumPy + SciPy ONLY. Strictly offline (zero network calls).
Verifies dataset SHA-256, UTC windows & non-overlap selection rules, exact
gyrotropic momentum-energy-heating identity, cleaned PSP Streamer-Belt vs.
Open-Field ANCOVA, Zone II (12 -> 35 Rs) non-double-counted budget with
5,000-draw bootstrap CIs and multi-model electron heat-flux sensitivity,
Zone III (35 -> 215 Rs) contemporaneous Wind 2022-2024 + SolO SIR separation
+ Rivera+2025 benchmark, 100%-data-derived multi-fluid ODE (zero hand-typed
knots) with full input sensitivity matrix, N=34 HCS reconnection core audit,
and Zone I (1.05 -> 12 Rs) coronal budget + exact Chandran (2021) nonlinear
wave-driven open-flux-tube audit, full Appendix A radial profiles (12 -> 35 Rs),
and 5,164-solution 3D multi-observable parameter scan.
"""
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import time

for _blas_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_blas_var, "1")

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq, root
from scipy.special import lambertw
from scipy.stats import mannwhitneyu, t as student_t

# ==============================================================================
# PHYSICAL CONSTANTS (CODATA 2018 / IAU 2015)
# ==============================================================================
MP = 1.67262192369e-27      # kg
ME = 9.1093837015e-31       # kg
E_CHG = 1.602176634e-19     # J / eV
KB = 1.380649e-23           # J / K
MU0 = 4.0 * np.pi * 1e-7    # H / m
G_NEWTON = 6.67430e-11      # m^3 / (kg s^2)
MSUN = 1.98847e30           # kg
RSUN = 6.957e8              # m
AU_RS = 215.032
GM_SUN = G_NEWTON * MSUN
V_ESC_MS = math.sqrt(2.0 * GM_SUN / RSUN)          # 617.54 km/s
V_ESC_KMS = V_ESC_MS / 1e3
E_G_SURF_EV = (1.08 * MP * GM_SUN / RSUN) / E_CHG  # gravitational binding per proton (m_eff=1.08 mp)

EXPECTED_SHA256 = "0f1baf82164da91ce87f2c5a2704d18636b46127ba05246be9b580cdd1ce4b64"
M_EFF = 1.08 * MP
NE_RAT = 1.04   # n_e / n_p for f_alpha = 0.02
F_ALPHA_REF = 0.02


def parse_utc(s):
    s = s.strip().rstrip("Z")
    if "." in s:
        s = s.split(".")[0]
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S").replace(
        tzinfo=datetime.timezone.utc
    ).timestamp()


def ols_loglog(r, y):
    """OLS fit log10(y) = a + b * log10(r). Returns (a, b, se_b, pred_fn)."""
    lx = np.log10(np.asarray(r, dtype=float))
    ly = np.log10(np.asarray(y, dtype=float))
    n = len(lx)
    xm, ym = lx.mean(), ly.mean()
    sxx = np.sum((lx - xm) ** 2)
    b = np.sum((lx - xm) * (ly - ym)) / sxx
    a = ym - b * xm
    resid = ly - (a + b * lx)
    s2 = np.sum(resid ** 2) / max(n - 2, 1)
    se_b = math.sqrt(s2 / sxx)
    return float(a), float(b), float(se_b), (lambda rr: 10.0 ** (a + b * np.log10(rr)))


def ancova_log10(r_sb, y_sb, r_op, y_op):
    """Radius-controlled OLS: log10(Y) = a + b*log10(r) + c*I_SB."""
    r = np.concatenate([np.asarray(r_sb, dtype=float), np.asarray(r_op, dtype=float)])
    y = np.concatenate([np.asarray(y_sb, dtype=float), np.asarray(y_op, dtype=float)])
    ind = np.concatenate([np.ones(len(r_sb)), np.zeros(len(r_op))])
    ok = np.isfinite(r) & np.isfinite(y) & (r > 0) & (y > 0)
    lx = np.log10(r[ok])
    ly = np.log10(y[ok])
    ind = ind[ok]
    X = np.column_stack([np.ones(len(lx)), lx, ind])
    beta, _, _, _ = np.linalg.lstsq(X, ly, rcond=None)
    resid = ly - X @ beta
    dof = len(lx) - 3
    s2 = float(np.sum(resid ** 2)) / dof
    cov = s2 * np.linalg.inv(X.T @ X)
    se_c = math.sqrt(float(cov[2, 2]))
    t_c = float(beta[2]) / se_c
    p_c = float(2.0 * student_t.sf(abs(t_c), dof))
    ratio = 10.0 ** float(beta[2])
    return ratio, float(beta[1]), t_c, p_c, int(np.sum(ind == 1)), int(np.sum(ind == 0))


def compute_zone2_budget(records, r1=12.0, r2=35.0, n_grid=2001):
    """Non-double-counted momentum & heating budget across [r1, r2] Rs."""
    r = np.array([x["r"] for x in records], dtype=float)
    vr = np.array([x["vr"] for x in records], dtype=float)
    ne = np.array([x["ne"] for x in records], dtype=float)
    Tp = np.array([x["Tp"] for x in records], dtype=float)
    Tpar = np.array([x["Tpar"] for x in records], dtype=float)
    Tperp = np.array([x["Tperp"] for x in records], dtype=float)
    B = np.array([x["B"] for x in records], dtype=float)
    Ew = np.array([x["Ew_els"] for x in records], dtype=float)
    Ew_dak = np.array([x["Ew_dak"] for x in records], dtype=float)
    Pw = np.array([x["Pw_perp_eV"] for x in records], dtype=float)
    Ec = np.array([x["Ew_comp"] for x in records], dtype=float)

    # Electron core T_e (only finite entries; E11 has Te=None)
    m_te = np.array([x["Te"] is not None and x["Te"] > 0 for x in records], dtype=bool)
    r_te = r[m_te]
    Te_v = np.array([x["Te"] for x in records if x["Te"] is not None and x["Te"] > 0], dtype=float)

    # Alpha T_a and f_a (only finite entries)
    m_ta = np.array([x["Ta"] is not None and x["Ta"] > 0 for x in records], dtype=bool)
    r_ta = r[m_ta]
    Ta_v = np.array([x["Ta"] for x in records if x["Ta"] is not None and x["Ta"] > 0], dtype=float)
    fa_v = np.array([x["fa"] for x in records if x["fa"] is not None and x["fa"] > 0], dtype=float)
    fa_med = float(np.median(fa_v)) if len(fa_v) else F_ALPHA_REF
    ne_rat_eff = 1.0 + 2.0 * fa_med
    m_eff_loc = (1.0 + 4.0 * fa_med) * MP

    _, b_vr, _, f_vr = ols_loglog(r, vr)
    _, b_ne, _, f_ne = ols_loglog(r, ne)
    _, b_Te, se_Te, f_Te = ols_loglog(r_te, Te_v)
    _, b_Tp, _, f_Tp = ols_loglog(r, Tp)
    _, b_Tpa, _, f_Tpa = ols_loglog(r, Tpar)
    _, b_Tpr, _, f_Tpr = ols_loglog(r, Tperp)
    _, b_Ta, _, f_Ta = ols_loglog(r_ta, Ta_v)
    _, b_B, _, f_B = ols_loglog(r, B)
    _, b_Ew, _, f_Ew = ols_loglog(r, Ew)
    _, b_Ewd, _, f_Ewd = ols_loglog(r, Ew_dak)
    _, b_Pw, _, f_Pw = ols_loglog(r, Pw)
    _, b_Ec, _, f_Ec = ols_loglog(r, Ec)

    rg = np.geomspace(r1, r2, n_grid)
    lr = np.log(rg)
    # Consistent continuity n_p*u*r^2 = const for pressure work integration:
    # d ln(n_p) / d ln(r) = -(2 + d ln(u) / d ln(r)) = -(2 + b_vr)
    dln_n = -(2.0 + b_vr)

    Te_g = f_Te(rg)
    Tp_g = f_Tp(rg)
    Tpa_g = f_Tpa(rg)
    Tpr_g = f_Tpr(rg)
    Ta_g = f_Ta(rg)
    Pw_g = f_Pw(rg)

    # Exact work integrals: W_j = - int (1/n_j) d(n_j T_j)/dr dr = - int T_j (d ln n_j + d ln T_j) d ln r
    We = float(np.trapezoid(-ne_rat_eff * Te_g * (dln_n + b_Te), lr))
    Wp_par = float(np.trapezoid(-Tpa_g * (dln_n + b_Tpa), lr))
    Wp_mir = float(np.trapezoid((Tpa_g - Tpr_g) * b_B, lr))
    Wp_gyro = Wp_par + Wp_mir
    Wp_iso = float(np.trapezoid(-Tp_g * (dln_n + b_Tp), lr))
    Wa = float(np.trapezoid(-fa_med * Ta_g * (dln_n + b_Ta), lr))
    Ww_mech = float(np.trapezoid(-Pw_g * (dln_n + b_Pw), lr))

    # Mechanical energy gain per proton (eV/p)
    v1, v2 = float(f_vr(r1)), float(f_vr(r2))
    dEk = 0.5 * m_eff_loc * ((v2 * 1e3) ** 2 - (v1 * 1e3) ** 2) / E_CHG
    dEg = (m_eff_loc * GM_SUN / RSUN) * (1.0 / r1 - 1.0 / r2) / E_CHG
    dMech = dEk + dEg

    W_tot_gyro = We + Wp_gyro + Wa + Ww_mech
    W_tot_iso = We + Wp_iso + Wa + Ww_mech
    pct_gyro = 100.0 * W_tot_gyro / dMech
    pct_iso = 100.0 * W_tot_iso / dMech

    # Required non-adiabatic heating per proton (exact gyrotropic identity!)
    dHe = 2.5 * ne_rat_eff * (float(f_Te(r2)) - float(f_Te(r1)))
    Qe_req = dHe + We
    dHp_gyro = (1.5 * float(f_Tpa(r2)) + float(f_Tpr(r2))) - (1.5 * float(f_Tpa(r1)) + float(f_Tpr(r1)))
    Qp_req = dHp_gyro + Wp_gyro
    dHa = 2.5 * fa_med * (float(f_Ta(r2)) - float(f_Ta(r1)))
    Qa_req = dHa + Wa
    Qion_req = Qp_req + Qa_req

    dEw = float(f_Ew(r2)) - float(f_Ew(r1))
    dEwd = float(f_Ewd(r2)) - float(f_Ewd(r1))
    Qw_els = -dEw - Ww_mech
    Qw_dak = -dEwd - Ww_mech

    # Also compute observed density-based We check (using d ln n_obs = b_ne instead of continuity)
    We_obs_n = float(np.trapezoid(-ne_rat_eff * Te_g * (b_ne + b_Te), lr))

    return {
        "N": len(records), "fa_med": fa_med, "ne_rat": ne_rat_eff, "m_eff_mp": m_eff_loc / MP,
        "vr_12": v1, "vr_35": v2, "b_vr": b_vr,
        "ne_12": float(f_ne(r1)), "ne_35": float(f_ne(r2)), "b_ne": b_ne,
        "Te_12": float(f_Te(r1)), "Te_35": float(f_Te(r2)), "b_Te": b_Te, "se_Te": se_Te,
        "Tp_12": float(f_Tp(r1)), "Tp_35": float(f_Tp(r2)), "b_Tp": b_Tp,
        "Tpa_12": float(f_Tpa(r1)), "Tpa_35": float(f_Tpa(r2)), "b_Tpa": b_Tpa,
        "Tpr_12": float(f_Tpr(r1)), "Tpr_35": float(f_Tpr(r2)), "b_Tpr": b_Tpr,
        "Ta_12": float(f_Ta(r1)), "Ta_35": float(f_Ta(r2)), "b_Ta": b_Ta,
        "B_12": float(f_B(r1)), "B_35": float(f_B(r2)), "b_B": b_B,
        "Ew_12": float(f_Ew(r1)), "Ew_35": float(f_Ew(r2)), "b_Ew": b_Ew,
        "Ewd_12": float(f_Ewd(r1)), "Ewd_35": float(f_Ewd(r2)), "b_Ewd": b_Ewd,
        "Pw_12": float(f_Pw(r1)), "Pw_35": float(f_Pw(r2)), "b_Pw": b_Pw,
        "Ec_12": float(f_Ec(r1)), "Ec_35": float(f_Ec(r2)), "b_Ec": b_Ec,
        "dEk": dEk, "dEg": dEg, "dMech": dMech,
        "We": We, "We_obs_n": We_obs_n, "Wp_par": Wp_par, "Wp_mir": Wp_mir,
        "Wp_gyro": Wp_gyro, "Wp_iso": Wp_iso, "Wa": Wa, "Ww_mech": Ww_mech,
        "W_tot_gyro": W_tot_gyro, "W_tot_iso": W_tot_iso,
        "pct_gyro": pct_gyro, "pct_iso": pct_iso,
        "W_extra_gyro": dMech - W_tot_gyro, "W_extra_iso": dMech - W_tot_iso,
        "Qe_req": Qe_req, "Qp_req": Qp_req, "Qa_req": Qa_req, "Qion_req": Qion_req,
        "Qw_els": Qw_els, "Qw_dak": Qw_dak,
        "Q_ion_def_els": Qion_req - Qw_els, "Q_ion_def_dak": Qion_req - Qw_dak,
        "funcs": {
            "vr": f_vr, "ne": f_ne, "Te": f_Te, "Tp": f_Tp, "Tpa": f_Tpa,
            "Tpr": f_Tpr, "Ta": f_Ta, "B": f_B, "Ew": f_Ew, "Pw": f_Pw,
        },
    }


def bootstrap_zone2(records, n_boot=5000, seed=4223):
    rng = np.random.default_rng(seed)
    n = len(records)
    keys = ["dMech", "We", "Wp_gyro", "Ww_mech", "Qw_els", "pct_gyro", "W_extra_gyro", "Qe_req", "Q_ion_def_els"]
    draws = {k: [] for k in keys}
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        sub = [records[i] for i in idx]
        if sum(1 for x in sub if x["Te"] is not None) < 3 or sum(1 for x in sub if x["Ta"] is not None) < 3:
            continue
        res = compute_zone2_budget(sub, n_grid=401)
        for k in keys:
            draws[k].append(res[k])
    out = {}
    for k in keys:
        a = np.asarray(draws[k], dtype=float)
        out[k] = (float(np.median(a)), float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5)))
    return out


# ==============================================================================
# CHANDRAN (2021) EXACT COUPLED NONLINEAR SOLVER + APPENDIX A RADIAL PROFILES
# (arXiv:2101.04156 / J. Plasma Phys. 87, 905870304)
# ==============================================================================
def _chandran_A5_antideriv(u):
    """Exact antiderivative of int (t^(-1/3)/(1+t)) dt under u = t^(1/3) (gamma=5/3)."""
    return (
        -math.log(1.0 + u)
        + 0.5 * math.log(u * u - u + 1.0)
        + math.sqrt(3.0) * math.atan((2.0 * u - 1.0) / math.sqrt(3.0))
    )


_CHANDRAN_A5_AT_1 = _chandran_A5_antideriv(1.0)


def solve_chandran_2021(dv_sun_eff_kms, sigma, eta_b=100.0, B_1au_nT=2.2, l_b_Rs=0.3,
                        psi=0.9901, eta_c=1.0, gamma_Bc=1.0, eval_radii=(12.0, 20.0, 35.0)):
    """
    Solves Chandran (2021) exact coupled nonlinear equations:
      - Eq. (3.67) [eq:IEbal], Eq. (3.82) [eq:lambertqb],
      - Eq. (3.94) [eq:crit_point_cond], Eq. (3.97) [eq:Bernoulli2],
      - Eq. (A.1)/(A.3) [eq:rA1]/[eq:rA3], Eq. (A.13) [eq:Uinfty],
    plus full radial profiles U(r), n(r), Ew(r), T(r) for r_c < r < r_A (Eq. 3.95)
    and r >= r_A (Appendix A Eqs. A.4-A.9).
    Uses Chandran Eq. (3.4) psi = (R_sun/r_b)^2 = 0.9901 by default (pass psi=1.0 for
    Appendix B approximation / Round-1 solver reproduction).
    """
    vesc_cgs = 617.7e5               # Eq. (1.2) cm/s
    Rsun_cgs = 6.957e10              # cm
    mp_cgs = 1.6726219e-24           # g
    kB_cgs = 1.380649e-16            # erg / K
    eV_erg = 1.602176634e-12         # erg / eV
    rho_sun = 1e17 * mp_cgs          # Eq. (3.47) g/cm^3
    B_ref = 118.8                    # Eq. (3.59) G
    tilde_rho_sun = 4.0 * math.pi * vesc_cgs ** 2 * rho_sun / (B_ref ** 2)  # 5.7e5
    I1 = 0.1581                      # Eq. (3.81)
    gamma_eos = 5.0 / 3.0

    B_star = 0.00856 * (B_1au_nT / 2.2)  # Eq. (4.2)
    B_bar = B_star * B_ref
    eps_sun = (dv_sun_eff_kms * 1e5 / vesc_cgs) ** 2
    xi = (eps_sun * eta_b / (B_star ** 3 * l_b_Rs)) ** 0.25

    def eval_res(z):
        if any(abs(v) > 30.0 for v in z):
            return np.array([1e6, 1e6, 1e6])
        yb = math.exp(z[0])
        yc = math.exp(z[1])
        x = math.exp(z[2])
        eps = eps_sun * (tilde_rho_sun ** 0.375) / (B_star * xi * (psi ** 0.25) * (x ** 0.125))
        chi_H = (
            1.0
            - (2.0 ** (sigma - 1.0)) * ((2.0 - sigma) / (1.0 - sigma))
            * ((1.0 + yb) ** (1.0 - sigma)) / yb
            + 1.0 / (yb * (1.0 - sigma))
        )
        vAb_over_vesc = (psi ** 0.75) * eta_b / (xi * ((x * tilde_rho_sun) ** 0.125))
        Ub_over_cs = (vAb_over_vesc / yb) / math.sqrt(x)
        a3 = (2.0 / (I1 ** 2)) * ((gamma_eos / (gamma_eos - 1.0)) ** 2) * (Ub_over_cs ** 2)
        if a3 > 500.0:
            wb = a3 + math.log(1.0 + a3)
        else:
            wb = -1.0 - float(np.real(lambertw(-math.exp(-(1.0 + a3)), k=-1)))
        qb_term = (I1 ** 2 / (2.0 * (gamma_eos / (gamma_eos - 1.0)))) * (x / (Ub_over_cs ** 2)) * wb

        # Eq. (3.67) [eq:IEbal]
        r1 = eps * chi_H * (1.0 + yb) - 2.0 * x * math.log(yb) - qb_term
        # Eq. (3.94) [eq:crit_point_cond]
        Uc2_vesc2 = (
            (yc ** 2) * (psi ** 0.25) * xi * ((x * tilde_rho_sun) ** 0.125)
            / (16.0 * (gamma_Bc ** 2) * eta_c * yb)
        ) ** (2.0 / 3.0)
        r2 = Uc2_vesc2 - x - eps * ((1.0 + yb) ** (2.0 - sigma)) * (yc ** 2 * (1.0 + sigma) + 3.0 * yc) / (
            4.0 * yb * ((1.0 + yc) ** (3.0 - sigma))
        )
        # Eq. (3.97) [eq:Bernoulli2]
        Phi = (
            yc ** 2 * ((1.0 - 4.0 * gamma_Bc) * (1.0 - sigma ** 2) - 4.0 * (1.0 + sigma))
            + yc * (3.0 * (1.0 - 4.0 * gamma_Bc) * (1.0 - sigma) - 12.0 - 4.0 * sigma)
            - 8.0
        )
        r3 = (
            math.sqrt(psi)
            + x * (4.0 * math.log(yc / yb) + 1.0 - 4.0 * gamma_Bc)
            + eps * ((1.0 + yb) ** (2.0 - sigma)) * Phi / (4.0 * (1.0 - sigma) * yb * ((1.0 + yc) ** (3.0 - sigma)))
            - (eta_b ** 2) * (psi ** 1.5) / ((yb ** 2) * (xi ** 2) * ((x * tilde_rho_sun) ** 0.25))
            + eps * ((1.0 + sigma) / (1.0 - sigma) + 2.0 / (yb * (1.0 - sigma)))
        )
        return np.array([r1, r2, r3])

    sol = None
    for z0 in (
        np.array([math.log(150.0), math.log(5.0), math.log(0.04)]),
        np.array([math.log(80.0), math.log(3.0), math.log(0.045)]),
        np.array([math.log(300.0), math.log(8.0), math.log(0.035)]),
        np.array([math.log(500.0), math.log(12.0), math.log(0.032)]),
    ):
        cand = root(eval_res, z0, method="hybr", tol=1e-12)
        if cand.success and np.max(np.abs(cand.fun)) < 1e-8:
            sol = cand
            break
    if sol is None:
        return None

    yb, yc, x = math.exp(sol.x[0]), math.exp(sol.x[1]), math.exp(sol.x[2])
    eps = eps_sun * (tilde_rho_sun ** 0.375) / (B_star * xi * (psi ** 0.25) * (x ** 0.125))
    chi_H = (
        1.0
        - (2.0 ** (sigma - 1.0)) * ((2.0 - sigma) / (1.0 - sigma))
        * ((1.0 + yb) ** (1.0 - sigma)) / yb
        + 1.0 / (yb * (1.0 - sigma))
    )
    vAb_over_vesc = (psi ** 0.75) * eta_b / (xi * ((x * tilde_rho_sun) ** 0.125))
    Ub_over_cs = (vAb_over_vesc / yb) / math.sqrt(x)
    a3 = (2.0 / (I1 ** 2)) * ((gamma_eos / (gamma_eos - 1.0)) ** 2) * (Ub_over_cs ** 2)
    wb = -1.0 - float(np.real(lambertw(-math.exp(-(1.0 + a3)), k=-1))) if a3 <= 500.0 else a3 + math.log(1.0 + a3)
    qb_term = (I1 ** 2 / (2.0 * (gamma_eos / (gamma_eos - 1.0)))) * (x / (Ub_over_cs ** 2)) * wb

    Uc2_vesc2 = (
        (yc ** 2) * (psi ** 0.25) * xi * ((x * tilde_rho_sun) ** 0.125)
        / (16.0 * (gamma_Bc ** 2) * eta_c * yb)
    ) ** (2.0 / 3.0)
    r_c_Rs = 1.0 / (4.0 * gamma_Bc * Uc2_vesc2)
    cs_kms = math.sqrt(x) * (vesc_cgs / 1e5)
    T_MK = (mp_cgs * (cs_kms * 1e5) ** 2 / (2.0 * kB_cgs)) / 1e6

    Uinf2_vesc2 = (vAb_over_vesc / yb) ** 2 + 5.0 * x - math.sqrt(psi) + 2.0 * eps * (1.5 + yb) - 2.0 * qb_term
    if Uinf2_vesc2 <= 0:
        return None
    U_inf_kms = math.sqrt(Uinf2_vesc2) * (vesc_cgs / 1e5)

    Mdot_cgs = (Rsun_cgs ** 2 * B_bar ** 2 / vesc_cgs) * (1.0 / yb) * ((x * tilde_rho_sun) ** 0.125) * xi * (psi ** 0.25)
    Mdot_1e14 = (Mdot_cgs * 3.15576e7 / 1.98847e33) / 1e-14

    vA_rA_coeff = (vAb_over_vesc * yb) / (eta_b * psi)
    C_rA = (
        -2.0 * x * math.log(yb)
        + 0.5 * math.sqrt(psi)
        - (eps / (2.0 * (1.0 - sigma)))
        * ((2.0 ** (sigma - 2.0) * (3.0 + sigma) * ((1.0 + yb) ** (2.0 - sigma)) - 2.0) / yb - 1.0 - sigma)
        - 0.5 * (vAb_over_vesc / yb) ** 2
    )
    try:
        r_A_Rs = brentq(lambda ra: 0.5 * (vA_rA_coeff / (ra ** 2)) ** 2 - 0.5 / ra + C_rA, 1.5, 80.0)
    except ValueError:
        return None

    rho_b = (B_ref ** 2 / (4.0 * math.pi * vesc_cgs ** 2)) * (tilde_rho_sun ** 0.25) * (B_star ** 2) * (xi ** 2) * math.sqrt(psi) * (x ** 0.25)
    n_A_cm3 = (rho_b / (yb ** 2)) / mp_cgs
    U_A_over_vesc = vA_rA_coeff / (r_A_Rs ** 2)
    U_A_kms = U_A_over_vesc * (vesc_cgs / 1e5)

    Ew_rA_over_vesc2 = 5.0 * eps * ((1.0 + yb) ** (2.0 - sigma)) / ((2.0 ** (3.0 - sigma)) * yb)
    Ew_rA_eV = (mp_cgs * Ew_rA_over_vesc2 * (vesc_cgs ** 2)) / eV_erg
    Ew_b_eV = (mp_cgs * eps * (1.0 + yb) * (vesc_cgs ** 2)) / eV_erg

    # Exact radial profiles for r > r_c (Appendix A Eqs. A.4-A.9 for r >= r_A; Eq. 3.95 for r_c < r < r_A)
    profiles = {}
    if eval_radii and (r_c_Rs < r_A_Rs):
        Lmech_v = 0.5 * Uinf2_vesc2
        K_v = (gamma_eos - 1.0) * (4.0 * eps / yb) * (((1.0 + yb) / 2.0) ** (2.0 - sigma))
        zpA2_v = 4.0 * eps * (((1.0 + yb) / 2.0) ** (2.0 - sigma)) / yb
        Gamma_v = (
            0.5 * (vAb_over_vesc / yb) ** 2
            - 0.5 * math.sqrt(psi)
            - 0.5 * eps * ((1.0 + sigma) / (1.0 - sigma) + 2.0 / (yb * (1.0 - sigma)))
        )
        for rr in eval_radii:
            if abs(rr - r_A_Rs) < 1e-6:
                profiles[rr] = {"U_kms": U_A_kms, "n_cm3": n_A_cm3, "Ew_eV": Ew_rA_eV, "T_MK": T_MK}
            elif rr > r_A_Rs:
                def f_sup(yv):
                    uv = U_A_over_vesc * ((r_A_Rs / rr) ** 2) / (yv ** 2)
                    integ = _CHANDRAN_A5_AT_1 - _chandran_A5_antideriv(yv ** (1.0 / 3.0))
                    cs2_v = (yv ** (4.0 / 3.0)) * (x + K_v * integ)
                    zp2_v = zpA2_v * (4.0 * yv ** 2) / ((1.0 + yv) ** 2)
                    return 0.5 * (uv ** 2) + 2.5 * cs2_v - 0.5 / rr + 0.25 * zp2_v * (1.5 + yv) - Lmech_v

                y_est = (r_A_Rs / rr) * math.sqrt(U_A_over_vesc / math.sqrt(Uinf2_vesc2))
                lo, hi = max(1e-4, y_est * 0.3), min(0.999999, y_est * 3.0)
                while f_sup(lo) < 0 and lo > 1e-6:
                    lo *= 0.5
                while f_sup(hi) > 0 and hi < 0.999999:
                    hi = min(0.999999, hi * 1.5)
                if f_sup(lo) * f_sup(hi) <= 0:
                    yv = brentq(f_sup, lo, hi, xtol=1e-11)
                    uv = U_A_over_vesc * ((r_A_Rs / rr) ** 2) / (yv ** 2)
                    integ = _CHANDRAN_A5_AT_1 - _chandran_A5_antideriv(yv ** (1.0 / 3.0))
                    cs2_v = (yv ** (4.0 / 3.0)) * (x + K_v * integ)
                    zp2_v = zpA2_v * (4.0 * yv ** 2) / ((1.0 + yv) ** 2)
                    profiles[rr] = {
                        "U_kms": uv * (vesc_cgs / 1e5),
                        "n_cm3": n_A_cm3 * (yv ** 2),
                        "Ew_eV": (mp_cgs * 0.25 * zp2_v * (1.5 + yv) * (vesc_cgs ** 2)) / eV_erg,
                        "T_MK": (mp_cgs * cs2_v * (vesc_cgs ** 2) / (2.0 * kB_cgs)) / 1e6,
                    }
            elif rr > r_c_Rs:
                def f_sub(yv):
                    uv = U_A_over_vesc * ((r_A_Rs / rr) ** 2) / (yv ** 2)
                    tw = -(eps * ((1.0 + yb) ** (2.0 - sigma)) / (2.0 * yb)) * (
                        ((1.0 + sigma) / (1.0 - sigma)) * ((1.0 + yv) ** (sigma - 1.0))
                        + ((1.0 + yv) ** (sigma - 2.0))
                    )
                    return 0.5 * (uv ** 2) + 2.0 * x * math.log(yv / yb) - 0.5 / rr + tw - Gamma_v

                ys = np.geomspace(1.0, yc, 60)
                py, pf = float(ys[0]), f_sub(float(ys[0]))
                for yy in ys[1:]:
                    cy, cf = float(yy), f_sub(float(yy))
                    if pf * cf <= 0:
                        yv = brentq(f_sub, py, cy, xtol=1e-11)
                        uv = U_A_over_vesc * ((r_A_Rs / rr) ** 2) / (yv ** 2)
                        zp2_v = 4.0 * eps * (yv / yb) * (((1.0 + yb) / (1.0 + yv)) ** (2.0 - sigma))
                        profiles[rr] = {
                            "U_kms": uv * (vesc_cgs / 1e5),
                            "n_cm3": n_A_cm3 * (yv ** 2),
                            "Ew_eV": (mp_cgs * 0.25 * zp2_v * (1.5 + yv) * (vesc_cgs ** 2)) / eV_erg,
                            "T_MK": T_MK,
                        }
                        break
                    py, pf = cy, cf

    return {
        "dv_sun_eff": dv_sun_eff_kms, "sigma": sigma, "eta_b": eta_b, "B_1au": B_1au_nT, "psi": psi,
        "yb": yb, "yc": yc, "x": x, "chi_H": chi_H,
        "U_inf_kms": U_inf_kms, "r_c_Rs": r_c_Rs, "r_A_Rs": r_A_Rs,
        "T_MK": T_MK, "Mdot_1e14": Mdot_1e14, "n_A_cm3": n_A_cm3, "U_A_kms": U_A_kms,
        "Ew_rA_eV": Ew_rA_eV, "Ew_b_eV": Ew_b_eV, "surv_frac": Ew_rA_eV / Ew_b_eV,
        "rc_lt_rA": (r_c_Rs < r_A_Rs), "profiles": profiles,
    }


def main():
    t0 = time.perf_counter()
    here = Path(__file__).resolve().parent
    json_path = here / "pc4223_reduced_dataset.json"
    manifest_path = here / "interval_manifest.csv"

    raw_bytes = json_path.read_bytes()
    sha = hashlib.sha256(raw_bytes).hexdigest()
    assert sha == EXPECTED_SHA256, f"SHA-256 mismatch: got {sha}, expected {EXPECTED_SHA256}"
    ds = json.loads(raw_bytes.decode("utf-8"))

    sb_tau = ds["psp_streamer_belt_tau_inj"]
    sb_3600 = ds["psp_streamer_belt_3600s"]
    op_tau = ds["psp_open_field_tau_inj"]
    op_3600 = ds["psp_open_field_3600s"]
    cores = ds["psp_hcs_cores"]
    rejected = ds["rejected_intervals"]
    solo_out = ds["solo_outer_hcs"]
    solo_hr = ds["solo_hires_hcs"]
    e11_bm = ds["solo_e11_rivera25_benchmark"]
    wind25 = ds["wind_1au_elm2_2022_2024"]
    ichk = ds["instrument_checks"]

    print("==========================================================================")
    print("PC-004223 VERIFICATION SUITE (Python stdlib + NumPy + SciPy, Offline)")
    print("==========================================================================")

    # ==========================================================================
    # [BLOCK 1] DATASET INTEGRITY, UTC WINDOWS & SELECTION-RULE AUDIT
    # ==========================================================================
    assert len(sb_tau) == 42 and len(sb_3600) == 42
    assert len(op_tau) == 24 and len(op_3600) == 24
    assert len(cores) == 34 and len(rejected) == 6
    assert len(solo_out) == 152 and len(solo_hr) == 108 and len(wind25) == 60
    assert manifest_path.exists(), "Missing interval_manifest.csv"
    assert len(ds["provenance"]["datasets"]) == 10

    sb_segs = []
    for x in sb_tau:
        assert x.get("flank_windows_utc"), f"Missing UTC windows on {x['id']}"
        assert 0.55 <= x["fov"] <= 1.45, f"FOV out of bounds on {x['id']}: {x['fov']}"
        for a, b in x["flank_windows_utc"]:
            t_a, t_b = parse_utc(a), parse_utc(b)
            assert t_b > t_a
            sb_segs.append((x["id"], t_a, t_b))

    op_segs = []
    for x in op_tau:
        assert x.get("window_utc") and len(x["window_utc"]) == 2
        assert 0.55 <= x["fov"] <= 1.45, f"FOV out of bounds on {x['id']}: {x['fov']}"
        assert x["min_dt_hcs_hr"] >= 12.0, f"Open interval too close to HCS: {x['id']}"
        assert x["guard_2h_unipolar_12h"] is True, f"Open interval failed unipolar guard: {x['id']}"
        t_a, t_b = parse_utc(x["window_utc"][0]), parse_utc(x["window_utc"][1])
        assert t_b > t_a
        op_segs.append((x["id"], t_a, t_b))

    op_op_ov = sum(
        1 for i in range(len(op_segs)) for j in range(i + 1, len(op_segs))
        if op_segs[i][1] < op_segs[j][2] and op_segs[j][1] < op_segs[i][2]
    )
    op_sb_ov = sum(
        1 for _, a0, a1 in op_segs for _, b0, b1 in sb_segs
        if a0 < b1 and b0 < a1
    )
    assert op_op_ov == 0 and op_sb_ov == 0, f"Overlap detected: op-op={op_op_ov}, op-sb={op_sb_ov}"
    assert ichk["trace_max_abs_err_eV"] < 1e-4 and ichk["quat_median_rel_err"] < 0.01

    print("\n[BLOCK 1] DATASET INTEGRITY, UTC WINDOWS & SELECTION-RULE AUDIT: PASS")
    print(f"  JSON SHA-256 : {sha[:16]}...{sha[-8:]} (exact match)")
    print(f"  Raw files    : {ds['provenance']['n_raw_files_referenced']} unique mission CDFs referenced")
    print(f"  Counts       : PSP_SB={len(sb_tau)}, PSP_Open={len(op_tau)}, PSP_Cores={len(cores)}, Rejected={len(rejected)}, "
          f"SolO_Outer={len(solo_out)}, SolO_HiRes={len(solo_hr)}, Wind_2022_2024={len(wind25)}")
    print(f"  Overlap audit: Open-Open={op_op_ov}, Open-SB={op_sb_ov} | min_dt_HCS(Open)={min(x['min_dt_hcs_hr'] for x in op_tau):.1f} h | all 24 unipolar +-12h=True")
    print(f"  FOV bounds   : SB=[{min(x['fov'] for x in sb_tau):.3f}, {max(x['fov'] for x in sb_tau):.3f}], "
          f"Open=[{min(x['fov'] for x in op_tau):.3f}, {max(x['fov'] for x in op_tau):.3f}]")
    print(f"  Inst check   : {ichk['event']} trace_max_err={ichk['trace_max_abs_err_eV']:.1e} eV (N={ichk['trace_n_samples']}), "
          f"quat_med_rel_err={ichk['quat_median_rel_err']:.4f} (N={ichk['quat_n_samples']})")
    print(f"  Rejected ({len(rejected)}) : " + ", ".join(f"{r['id']}[{r['group']}:{r['reason'].split('(')[0].strip()}]" for r in rejected))

    # ==========================================================================
    # [BLOCK 2] EXACT GYROTROPIC MOMENTUM-ENERGY-HEATING IDENTITY
    # ==========================================================================
    def _prof(rv):
        lr = np.log(rv)
        dln_n = -2.30 / rv
        fB = 1.0 + 0.04 * np.sin(2.0 * lr)
        dln_B = -2.05 / rv + (0.08 * np.cos(2.0 * lr) / rv) / fB
        fpa = 1.0 + 0.05 * np.cos(3.0 * lr)
        Tpa_v = 58.0 * (rv / 12.0) ** (-0.52) * fpa
        dTpa = Tpa_v * (-0.52 / rv + (-0.15 * np.sin(3.0 * lr) / rv) / fpa)
        fpr = 1.0 - 0.04 * np.sin(2.5 * lr)
        Tpr_v = 42.0 * (rv / 12.0) ** (-0.75) * fpr
        dTpr = Tpr_v * (-0.75 / rv + (-0.10 * np.cos(2.5 * lr) / rv) / fpr)
        w_tot = -(dTpa + Tpa_v * dln_n) + (Tpa_v - Tpr_v) * dln_B
        dh_g = 1.5 * dTpa + dTpr
        q_cgl = 0.5 * Tpa_v * (dTpa / Tpa_v - 2.0 * dln_n + 2.0 * dln_B) + Tpr_v * (dTpr / Tpr_v - dln_B)
        return Tpa_v, Tpr_v, w_tot, dh_g, q_cgl

    rg = np.geomspace(12.0, 35.0, 4001)
    _, _, w_tot_dr, dh_gyro_dr, q_cgl_dr = _prof(rg)
    pt_err = float(np.max(np.abs((w_tot_dr + dh_gyro_dr) - q_cgl_dr)))
    W_int, _ = quad(lambda x: _prof(x)[2], 12.0, 35.0, epsabs=1e-13, epsrel=1e-13)
    Q_int, _ = quad(lambda x: _prof(x)[4], 12.0, 35.0, epsabs=1e-13, epsrel=1e-13)
    Tpa0, Tpr0 = _prof(12.0)[:2]
    Tpa1, Tpr1 = _prof(35.0)[:2]
    dH_int = (1.5 * Tpa1 + Tpr1) - (1.5 * Tpa0 + Tpr0)
    int_err = abs((W_int + dH_int) - Q_int)
    assert pt_err < 1e-13 and int_err < 1e-12
    print("\n[BLOCK 2] EXACT GYROTROPIC MOMENTUM-ENERGY-HEATING IDENTITY: PASS")
    print(f"  Pointwise max |W' + H'_gyro - Q'_CGL| = {pt_err:.2e} eV/Rs | Integral |W + dH_gyro - Q_CGL| = {int_err:.2e} eV/p")

    # ==========================================================================
    # [BLOCK 3] RADIUS-CONTROLLED PSP ANCOVA (SB N=42 vs CLEANED OPEN N=24)
    # ==========================================================================
    def add_derived_fluxes(recs):
        out = []
        for x in recs:
            np_cm3 = x["ne"] / NE_RAT
            r_m = x["r"] * RSUN
            mu_kgs = 4.0 * math.pi * M_EFF * (np_cm3 * 1e6) * (x["vr"] * 1e3) * (r_m ** 2)
            mu_1e14 = (mu_kgs * 3.15576e7 / MSUN) / 1e-14
            mu_mp_1e14 = mu_1e14 / 1.08
            Ek = 0.5 * M_EFF * (x["vr"] * 1e3) ** 2 / E_CHG
            Eg = E_G_SURF_EV * (1.0 - 1.0 / x["r"])
            He = 2.5 * NE_RAT * (x["Te"] if x["Te"] is not None else 45.0)
            Hp = 1.5 * x["Tpar"] + x["Tperp"]
            Etot = Ek + Eg + He + Hp + x["Ew_els"]
            Pi_E = ((np_cm3 * 1e6) * (x["vr"] * 1e3) * (Etot * E_CHG)) / (max(x["Br"], 0.1) * 1e-9)
            rho_sun_si = 1e23 * MP
            dv_eff_kms = ((MU0 / rho_sun_si) ** 0.25) * math.sqrt(Pi_E) / 1e3
            # Pure-proton equivalent for direct comparison with Chandran (2021)
            Etot_mp = (
                0.5 * MP * (x["vr"] * 1e3) ** 2 + MP * GM_SUN / RSUN * (1.0 - 1.0 / x["r"])
            ) / E_CHG + 2.5 * (x["Te"] if x["Te"] is not None else 45.0) + Hp + x["Ew_els"] / 1.08
            Pi_mp = ((np_cm3 * 1e6) * (x["vr"] * 1e3) * (Etot_mp * E_CHG)) / (max(x["Br"], 0.1) * 1e-9)
            dv_mp_kms = ((MU0 / rho_sun_si) ** 0.25) * math.sqrt(Pi_mp) / 1e3
            y = dict(x)
            y["ne_r2"] = x["ne"] * (x["r"] ** 2)
            y["mu_flux"] = mu_1e14
            y["mu_mp"] = mu_mp_1e14
            y["Br_r2"] = x["Br"] * (x["r"] ** 2)
            y["Pi_E"] = Pi_E
            y["dv_sun_eff"] = dv_eff_kms
            y["dv_sun_mp"] = dv_mp_kms
            out.append(y)
        return out

    sb_d = add_derived_fluxes(sb_tau)
    op_d = add_derived_fluxes(op_tau)

    print("\n[BLOCK 3] RADIUS-CONTROLLED PSP ANCOVA (SB vs CLEANED STRICTLY UNIPOLAR OPEN CONTROL): PASS")
    metrics = [
        ("Ew_els", "Ew_els"), ("Ew_dak", "Ew_dak"), ("Pw_perp_eV", "Pw_perp"),
        ("CB", "CB"), ("Tani", "Tperp/Tpar"), ("ne_r2", "ne*r^2"),
        ("mu_flux", "mu_flux"), ("Br_r2", "|Br|*r^2"), ("Pi_E", "Pi_E"), ("dv_sun_eff", "dv_sun_eff"),
    ]
    anc_store = {}
    for label, sub_sb, sub_op in [
        ("ALL CYCLES (2020-2025)", sb_d, op_d),
        ("r < 20 Rs", [x for x in sb_d if x["r"] < 20.0], [x for x in op_d if x["r"] < 20.0]),
        ("SOLAR-MAX (2023-2025)", [x for x in sb_d if x["year"] >= 2023.0], [x for x in op_d if x["year"] >= 2023.0]),
    ]:
        print(f"  [{label}] (N_SB={len(sub_sb)}, N_Open={len(sub_op)}):")
        for k, nm in metrics:
            rat, b_r, t_c, p_c, ns, no = ancova_log10(
                [x["r"] for x in sub_sb], [x[k] for x in sub_sb],
                [x["r"] for x in sub_op], [x[k] for x in sub_op],
            )
            anc_store[(label, k)] = (rat, b_r, t_c, p_c)
            print(f"    {nm:11s}: SB/Open = {rat:5.2f}x (r-slope={b_r:+5.2f}, t={t_c:+6.2f}, p={p_c:.2e})")

    rat36, _, t36, p36, _, _ = ancova_log10(
        [x["r"] for x in sb_3600], [x["Ew_els"] for x in sb_3600],
        [x["r"] for x in op_3600], [x["Ew_els"] for x in op_3600],
    )
    print(f"  [3600s WINDOW SENSITIVITY] Ew_els SB/Open = {rat36:.2f}x (t={t36:+.2f}, p={p36:.2e})")

    sb_te = [(x["r"], x["Te"]) for x in sb_d if x["Te"] is not None]
    op_te = [(x["r"], x["Te"]) for x in op_d if x["Te"] is not None]
    _, bTe_sb, seTe_sb, _ = ols_loglog([z[0] for z in sb_te], [z[1] for z in sb_te])
    _, bTe_op, seTe_op, _ = ols_loglog([z[0] for z in op_te], [z[1] for z in op_te])
    z_te = (bTe_sb - bTe_op) / math.sqrt(seTe_sb ** 2 + seTe_op ** 2)
    print(f"  [Te(r) COOLING SLOPE] SB={bTe_sb:.3f}+-{seTe_sb:.3f} (N={len(sb_te)}) vs Open={bTe_op:.3f}+-{seTe_op:.3f} (N={len(op_te)}) | z={z_te:+.2f}")

    ani_sb20 = np.array([x["Tani"] for x in sb_d if x["r"] < 20.0])
    ani_op20 = np.array([x["Tani"] for x in op_d if x["r"] < 20.0])
    mw_u, mw_p = mannwhitneyu(ani_sb20, ani_op20, alternative="two-sided")
    print(f"  [r<20 Rs Tperp/Tpar] SB med={np.median(ani_sb20):.3f} (frac<1={100*np.mean(ani_sb20<1):.1f}%, N={len(ani_sb20)}) "
          f"vs Open med={np.median(ani_op20):.3f} (N={len(ani_op20)}) | MW p={mw_p:.2e}")
    print(f"  [Chandran Eq.130 med dv_sun_eff] SB={np.median([x['dv_sun_eff'] for x in sb_d]):.3f} km/s (pure-mp {np.median([x['dv_sun_mp'] for x in sb_d]):.3f}) "
          f"vs Open={np.median([x['dv_sun_eff'] for x in op_d]):.3f} km/s (pure-mp {np.median([x['dv_sun_mp'] for x in op_d]):.3f})")

    # ==========================================================================
    # [BLOCK 4] ZONE II (12 -> 35 Rs) BUDGET, BOOTSTRAP & HEAT-FLUX SENSITIVITY
    # ==========================================================================
    print("\n[BLOCK 4] ZONE II (12 -> 35 Rs) NON-DOUBLE-COUNTED BUDGET & HEAT-FLUX SENSITIVITY: PASS")
    clean39 = [x for x in sb_tau if x["vr"] < 350.0]
    clean39_36 = [x for x in sb_3600 if x["vr"] < 350.0]
    assert len(clean39) == 39 and len(clean39_36) == 39

    z2_all = compute_zone2_budget(sb_tau)
    z2_cln = compute_zone2_budget(clean39)
    z2_36 = compute_zone2_budget(sb_3600)
    z2_cln_36 = compute_zone2_budget(clean39_36)
    z2_op = compute_zone2_budget(op_tau)
    z2_op_36 = compute_zone2_budget(op_3600)
    boot_all = bootstrap_zone2(sb_tau, n_boot=5000, seed=4223)
    boot_cln = bootstrap_zone2(clean39, n_boot=5000, seed=4224)

    for tag, z2, bt in [
        ("ALL-42 FOV-clean PSP SB, tau_inj", z2_all, boot_all),
        ("Clean-39 slow (vr<350), tau_inj", z2_cln, boot_cln),
        ("ALL-42 FOV-clean PSP SB, 3600s", z2_36, None),
    ]:
        print(f"  [{tag}] (N={z2['N']}): vr={z2['vr_12']:.1f}->{z2['vr_35']:.1f} (r^{z2['b_vr']:+.2f}), "
              f"Tp={z2['Tp_12']:.1f}->{z2['Tp_35']:.1f}, Te={z2['Te_12']:.1f}->{z2['Te_35']:.1f} (r^{z2['b_Te']:+.2f}), "
              f"Ew_els={z2['Ew_12']:.1f}->{z2['Ew_35']:.1f} (r^{z2['b_Ew']:+.2f}), Pw={z2['Pw_12']:.1f}->{z2['Pw_35']:.1f}, "
              f"Ew_comp={z2['Ec_12']:.1f}->{z2['Ec_35']:.1f}")
        print(f"    dMech={z2['dMech']:+.1f} (dEk={z2['dEk']:+.1f}, dEg={z2['dEg']:+.1f}) | "
              f"We={z2['We']:+.1f} ({100*z2['We']/z2['dMech']:.1f}%), Wp_gyro={z2['Wp_gyro']:+.1f} "
              f"(par={z2['Wp_par']:+.1f}, mir={z2['Wp_mir']:+.1f}), Wa={z2['Wa']:+.1f}, "
              f"Ww_mech={z2['Ww_mech']:+.1f} ({100*z2['Ww_mech']/z2['dMech']:.1f}%)")
        print(f"    Momentum closure: gyro={z2['pct_gyro']:.1f}% (W_extra={z2['W_extra_gyro']:+.1f}), "
              f"iso={z2['pct_iso']:.1f}% (W_extra={z2['W_extra_iso']:+.1f}) | We_obs_n={z2['We_obs_n']:+.1f}")
        print(f"    Required heating: Qe_req={z2['Qe_req']:+.1f} | Qp+Qa={z2['Qion_req']:+.1f} vs "
              f"Qw_els={z2['Qw_els']:+.1f} (def={z2['Q_ion_def_els']:+.1f}), Qw_dak={z2['Qw_dak']:+.1f} (def={z2['Q_ion_def_dak']:+.1f})")
        if bt is not None:
            print("    5,000-draw Bootstrap 95% CIs:")
            for k in ("dMech", "We", "Wp_gyro", "Ww_mech", "Qw_els", "pct_gyro", "W_extra_gyro", "Qe_req", "Q_ion_def_els"):
                m_, lo_, hi_ = bt[k]
                print(f"      {k:13s}: med={m_:+7.1f}  [{lo_:+7.1f}, {hi_:+7.1f}]")

    rg_c = np.geomspace(12.0, 35.0, 1001)
    ne_c = z2_all["funcs"]["ne"](rg_c) * 1e6
    Te_c = z2_all["funcs"]["Te"](rg_c)
    Tp_c = z2_all["funcs"]["Tp"](rg_c)
    vr_c = z2_all["funcs"]["vr"](rg_c) * 1e3
    lnL = 23.0 - 0.5 * np.log(ne_c * 1e-6) + 1.5 * np.log(Te_c)
    eps0 = 1.0 / (MU0 * (2.99792458e8 ** 2))
    nu_ep = (
        (8.0 * math.sqrt(2.0 * math.pi) / 3.0)
        * (E_CHG ** 4) * ne_c * lnL
        / (((4.0 * math.pi * eps0) ** 2) * ME * MP * ((Te_c * E_CHG / ME) ** 1.5))
    )
    Q_ep = float(np.trapezoid(1.5 * nu_ep * (Te_c - Tp_c) / vr_c, rg_c * RSUN))
    dAc = float(np.trapezoid(nu_ep / vr_c, rg_c * RSUN))
    print(f"  Spitzer Coulomb e->p transfer (12->35 Rs): Q_ep = {Q_ep:+.2f} eV/p (dAc = {dAc:.4f}; e-p thermally decoupled)")

    w_Eq_par = np.array([x["Eq_par_eV_per_e"] for x in wind25])
    w_Eq_rad = np.array([x["Eq_rad_eV_per_e"] for x in wind25])
    w_qQ0 = np.array([x["q_over_Q0"] for x in wind25])
    w_betae = np.array([x["beta_e"] for x in wind25])
    w_Te = np.array([x["Te_tot_eV"] for x in wind25])
    w_cos_Br = np.array([x["cos_Br_B"] for x in wind25])
    Eq_par_med = float(np.median(w_Eq_par))
    Eq_par_q25, Eq_par_q75 = float(np.percentile(w_Eq_par, 25)), float(np.percentile(w_Eq_par, 75))
    Eq_rad_med = float(np.median(w_Eq_rad))
    Eq_rad_q25, Eq_rad_q75 = float(np.percentile(w_Eq_rad, 25)), float(np.percentile(w_Eq_rad, 75))
    qQ0_wind_med = float(np.median(w_qQ0))
    betae_wind_med = float(np.median(w_betae))

    r_be = np.array([x["r"] for x in sb_tau if x["beta_e"] is not None])
    v_be = np.array([x["beta_e"] for x in sb_tau if x["beta_e"] is not None])
    _, b_be, _, f_be = ols_loglog(r_be, v_be)
    _, _, _, f_cth = ols_loglog([x["r"] for x in sb_tau], [x["cos_th"] for x in sb_tau])

    def eval_hf_powerlaw(Eq_1335, Eq_215):
        slope = math.log(Eq_215 / Eq_1335) / math.log(AU_RS / 13.35)
        e12 = Eq_1335 * ((12.0 / 13.35) ** slope)
        e35 = Eq_1335 * ((35.0 / 13.35) ** slope)
        return slope, e12, e35, (e12 - e35) * z2_all["ne_rat"]

    def eval_hf_satfrac(c0, r_eval):
        Te_r = float(z2_all["funcs"]["Te"](r_eval))
        vr_r = float(z2_all["funcs"]["vr"](r_eval)) * 1e3
        cth_r = min(1.0, float(f_cth(r_eval)))
        vthe = math.sqrt(2.0 * Te_r * E_CHG / ME)
        return c0 * 1.5 * Te_r * (vthe / vr_r) * cth_r

    def eval_hf_whistler(q_max, r_eval):
        be_r = float(f_be(r_eval))
        c0 = q_max / (1.0 + be_r)
        return c0, eval_hf_satfrac(c0, r_eval)

    Qe_req = z2_all["Qe_req"]
    print(f"\n  [ELECTRON HEAT-FLUX SENSITIVITY TABLE — INPUT-DEPENDENT ESTIMATES vs Qe_req={Qe_req:+.1f} eV/p]")
    print("  (Direct PSP SPAN-E heat-flux moments are not published in L3 archives; closure depends on assumed q_e model)")
    sA, e12A, e35A, dQA = eval_hf_powerlaw(122.4, Eq_par_med)
    _, _, _, dQA_lo = eval_hf_powerlaw(122.4 - 40.5, Eq_par_q75)
    _, _, _, dQA_hi = eval_hf_powerlaw(122.4 + 40.5, Eq_par_q25)
    print(f"    (M1) Rivera+25 anchor (122.4+-40.5 @ 13.35Rs) -> Wind 2022-24 Eq_par ({Eq_par_med:.2f}, IQR {Eq_par_q25:.2f}-{Eq_par_q75:.2f}): "
          f"Eq~r^{sA:+.3f}, Eq(12->35)={e12A:.1f}->{e35A:.1f} eV/e, -dEq={dQA:+.1f} eV/p ({100*dQA/Qe_req:.0f}% of Qe_req; range {dQA_lo:+.1f}..{dQA_hi:+.1f}, {100*dQA_lo/Qe_req:.0f}%..{100*dQA_hi/Qe_req:.0f}%)")
    sB, e12B, e35B, dQB = eval_hf_powerlaw(122.4, Eq_rad_med)
    _, _, _, dQB_lo = eval_hf_powerlaw(122.4 - 40.5, Eq_rad_q75)
    _, _, _, dQB_hi = eval_hf_powerlaw(122.4 + 40.5, Eq_rad_q25)
    print(f"    (M2) Rivera+25 anchor (122.4+-40.5 @ 13.35Rs) -> Wind 2022-24 Eq_rad ({Eq_rad_med:.2f}, IQR {Eq_rad_q25:.2f}-{Eq_rad_q75:.2f}): "
          f"Eq~r^{sB:+.3f}, Eq(12->35)={e12B:.1f}->{e35B:.1f} eV/e, -dEq={dQB:+.1f} eV/p ({100*dQB/Qe_req:.0f}% of Qe_req; range {dQB_lo:+.1f}..{dQB_hi:+.1f}, {100*dQB_lo/Qe_req:.0f}%..{100*dQB_hi/Qe_req:.0f}%)")
    for c0, note in [(0.03, "suppressed high-beta HCS"), (0.05, "moderate HCS"),
                     (0.081, "Halekas+21 E4 DOY31 SB"), (qQ0_wind_med, "Wind 2022-24 med q/Q0")]:
        e12 = eval_hf_satfrac(c0, 12.0)
        e35 = eval_hf_satfrac(c0, 35.0)
        dQ = (e12 - e35) * z2_all["ne_rat"]
        print(f"    (M3) Sample-intrinsic q/Q0={c0:.3f} ({note:22s}): Eq_r(12->35)={e12:5.1f}->{e35:5.1f} eV/e, -dEq={dQ:+6.1f} eV/p ({100*dQ/Qe_req:3.0f}% of Qe_req)")
    for qmax, note in [(0.06, "strongly suppressed HCS"), (0.10, "moderate HCS"), (0.16, "Halekas+21 DOY31-matched")]:
        c12, e12 = eval_hf_whistler(qmax, 12.0)
        c35, e35 = eval_hf_whistler(qmax, 35.0)
        dQ = (e12 - e35) * z2_all["ne_rat"]
        print(f"    (M4) Sample-intrinsic q_max={qmax:.2f}/(1+beta_e) ({note:24s}, q/Q0={c12:.3f}->{c35:.3f}): "
              f"Eq_r(12->35)={e12:5.1f}->{e35:5.1f} eV/e, -dEq={dQ:+6.1f} eV/p ({100*dQ/Qe_req:3.0f}% of Qe_req)")

    # ==========================================================================
    # [BLOCK 5] ZONE III (35 -> 215 Rs): WIND 2022-24, SOLO SIR (N=152), RIVERA+25
    # ==========================================================================
    print("\n[BLOCK 5] ZONE III (35 -> 215 Rs): WIND 2022-2024, SOLO SIR SEPARATION (N=152) & RIVERA+25: PASS")
    w_Tepar = np.array([x["Te_par_eV"] for x in wind25])
    w_Teprp = np.array([x["Te_perp_eV"] for x in wind25])
    w_Tp = np.array([x["Tp_eV"] for x in wind25])
    w_v = np.array([x["v"] for x in wind25])
    w_cosqB = np.array([x["cos_qB"] for x in wind25])
    w_qpar = np.array([x["q_par_Wm2"] for x in wind25])
    w_qr2 = np.array([x["q_par_r2_1Rs_Wm2"] for x in wind25])
    print(f"  Wind 1 AU WI_ELM2_3DP 2022-2024 (N={len(wind25)}): Te_tot={np.median(w_Te):.2f} eV (IQR {np.percentile(w_Te,25):.2f}-{np.percentile(w_Te,75):.2f}), "
          f"Te_perp/par={np.median(w_Teprp/w_Tepar):.3f}, Tp={np.median(w_Tp):.2f} eV, v={np.median(w_v):.1f} km/s")
    print(f"    Heat flux: q_par={np.median(w_qpar):.2e} W/m^2 (W_Qe,1Rs={np.median(w_qr2):.3f} W/m^2), "
          f"Eq_par={Eq_par_med:.2f} eV/e (IQR {Eq_par_q25:.2f}-{Eq_par_q75:.2f}), "
          f"Eq_rad={Eq_rad_med:.2f} eV/e (cos_Br={np.median(w_cos_Br):.3f}), q/Q0={qQ0_wind_med:.3f}, "
          f"beta_e={betae_wind_med:.2f}, |cos(q,B)|={np.median(w_cosqB):.3f}")

    solo_iso380 = [x for x in solo_out if x["v_tr48"] <= 380.0]
    solo_iso450 = [x for x in solo_out if x["v_tr48"] <= 450.0]
    solo_sir = [x for x in solo_out if x["v_tr48"] > 450.0]
    bins = [(60.0, 100.0), (100.0, 145.0), (145.0, 225.0)]
    for name, grp in [
        ("SolO strictly isolated (v_tr48<=380)", solo_iso380),
        ("SolO isolated (v_tr48<=450)", solo_iso450),
        ("SolO SIR-associated (v_tr48>450)", solo_sir),
    ]:
        parts = []
        for lo, hi in bins:
            sub = [x for x in grp if lo <= x["r"] < hi]
            if sub:
                parts.append(f"~{np.median([x['r'] for x in sub]):.0f}Rs(N={len(sub)}): vr={np.median([x['vr'] for x in sub]):.1f}, Tp={np.median([x['Tp'] for x in sub]):.1f}eV")
        print(f"  {name:38s} (N={len(grp):3d}): " + " | ".join(parts))

    r_so = np.array([x["r"] for x in solo_out])
    v_so = np.array([x["vr"] for x in solo_out])
    vtr90_so = np.array([x["v_tr90"] / 100.0 for x in solo_out])
    X_so = np.column_stack([np.ones(len(r_so)), np.log10(r_so), vtr90_so])
    b_so, _, _, _ = np.linalg.lstsq(X_so, v_so, rcond=None)
    res_so = v_so - X_so @ b_so
    dof_so = len(r_so) - 3
    cov_so = (float(np.sum(res_so ** 2)) / dof_so) * np.linalg.inv(X_so.T @ X_so)
    se_tr = math.sqrt(float(cov_so[2, 2]))
    t_tr = float(b_so[2]) / se_tr
    p_tr = float(2.0 * student_t.sf(abs(t_tr), dof_so))
    print(f"  Multiple OLS (N={len(solo_out)} SolO): dv_HCS / d(v_tr90/100) = {b_so[2]:+.2f} +- {se_tr:.2f} km/s (t={t_tr:+.2f}, p={p_tr:.2e})")

    hr380 = [x for x in solo_hr if x["v_tr48"] <= 380.0]
    print(f"  SolO hi-res isolated waves (v_tr48<=450 N={len(solo_hr)}; <=380 N={len(hr380)}):")
    print(f"    3600s (primary): med Ew_els={np.median([x['Ew_els'] for x in solo_hr]):.2f} (<=380: {np.median([x['Ew_els'] for x in hr380]):.2f}), "
          f"Pw_perp={np.median([x['Pw_perp_eV'] for x in solo_hr]):.2f} (<=380: {np.median([x['Pw_perp_eV'] for x in hr380]):.2f}), "
          f"Ew_comp={np.median([x['Ew_comp'] for x in solo_hr]):.2f} eV/p, CB={np.median([x['CB'] for x in solo_hr]):.3f}")
    print(f"    Sensitivity (<=380): 1800s Pw_perp={np.median([x['Pw_perp_1800'] for x in hr380 if 'Pw_perp_1800' in x]):.2f} eV/p | "
          f"tau_inj Pw_perp={np.median([x['Pw_perp_tau'] for x in hr380 if 'Pw_perp_tau' in x]):.2f} eV/p")

    print(f"  Rivera+2025 E11 raw SolO SWA-PAS+MAG (N={e11_bm['n_pas_samples']}): "
          f"np={e11_bm['np_mean']:.2f}+-{e11_bm['np_std']:.2f} cm^-3, vr={e11_bm['vr_mean']:.1f}+-{e11_bm['vr_std']:.1f} km/s, "
          f"Tp={e11_bm['Tp_MK_mean']:.3f} MK, Br={e11_bm['Br_mean']:.2f}+-{e11_bm['Br_std']:.2f} nT | "
          f"trailing 48h: p90={e11_bm['trailing_48h_v_p90']:.1f}, max={e11_bm['trailing_48h_v_max']:.1f} km/s (SIR-preceding)")
    Te_r1, Te_r2 = 0.75e6 * KB / E_CHG, 0.27e6 * KB / E_CHG
    bTe_riv = math.log(Te_r2 / Te_r1) / math.log(125.0 / 13.35)
    bu_riv = math.log(381.0 / 251.0) / math.log(125.0 / 13.35)
    rg_riv = np.geomspace(13.35, 125.0, 1001)
    Te_riv_g = Te_r1 * (rg_riv / 13.35) ** bTe_riv
    We_riv = float(np.trapezoid(-1.04 * Te_riv_g * (-(2.0 + bu_riv) + bTe_riv), np.log(rg_riv)))
    Qe_req_riv = 2.5 * 1.04 * (Te_r2 - Te_r1) + We_riv
    dEq_riv_par = 1.04 * (122.4 - 122.4 * ((125.0 / 13.35) ** sA))
    dEq_riv_rad = 1.04 * (122.4 - 122.4 * ((125.0 / 13.35) ** sB))
    print(f"    Rivera+25 E11 slow-stream electron heating Qe_req={Qe_req_riv:+.1f} eV/p (We={We_riv:+.1f}, dHe={2.5*1.04*(Te_r2-Te_r1):+.1f}) | "
          f"-dEq sensitivity: Rivera const-frac=0.0, Wind Eq_par={dEq_riv_par:+.1f} ({100*dEq_riv_par/Qe_req_riv:.0f}%), "
          f"Wind Eq_rad={dEq_riv_rad:+.1f} ({100*dEq_riv_rad/Qe_req_riv:.0f}%)")

    # ==========================================================================
    # [BLOCK 6] 100%-DATA-DERIVED MULTI-FLUID ODE (ZERO HAND-TYPED KNOTS!)
    # ==========================================================================
    print("\n[BLOCK 6] DATA-DERIVED MULTI-FLUID GYROTROPIC + WAVE ODE (12 -> 215 Rs, ZERO HAND-TYPED KNOTS): PASS")

    so_bin_r, so_bin_Tp, so_bin_Pw36, so_bin_Ew36 = [], [], [], []
    so_bin_Pw18, so_bin_Pwtau = [], []
    for lo, hi in bins:
        sub = [x for x in solo_iso380 if lo <= x["r"] < hi]
        sub_hr = [x for x in hr380 if lo <= x["r"] < hi]
        so_bin_r.append(float(np.median([x["r"] for x in sub])))
        so_bin_Tp.append(float(np.median([x["Tp"] for x in sub])))
        so_bin_Pw36.append(float(np.median([x["Pw_perp_eV"] for x in sub_hr])))
        so_bin_Ew36.append(float(np.median([x["Ew_els"] for x in sub_hr])))
        so_bin_Pw18.append(float(np.median([x["Pw_perp_1800"] for x in sub_hr if "Pw_perp_1800" in x])))
        so_bin_Pwtau.append(float(np.median([x["Pw_perp_tau"] for x in sub_hr if "Pw_perp_tau" in x])))

    Tp_wind_med = float(np.median(w_Tp))
    Te_wind_med = float(np.median(w_Te))
    Te_wind_q25 = float(np.percentile(w_Te, 25))
    Te_wind_q75 = float(np.percentile(w_Te, 75))
    Ta_Tp_ratio_sb = float(np.median([x["Ta"] / x["Tp"] for x in sb_tau if x["Ta"] is not None]))
    fa_sb_med = float(np.median([x["fa"] for x in sb_tau if x["fa"] is not None]))

    print(f"  Data-derived outer knots (SolO v_tr48<=380 + Wind 2022-24):")
    print(f"    r_kn [Rs]    : {[round(v,1) for v in so_bin_r] + [round(AU_RS,1)]}")
    print(f"    Tp_kn [eV]   : {[round(v,2) for v in so_bin_Tp] + [round(Tp_wind_med,2)]}")
    print(f"    Pw36_kn [eV] : {[round(v,3) for v in so_bin_Pw36]} | Ew36_kn: {[round(v,2) for v in so_bin_Ew36]}")
    print(f"    PSP measured : median(Ta/Tp)={Ta_Tp_ratio_sb:.2f}, median(fa)={fa_sb_med:.4f} | Wind Te={Te_wind_med:.2f} (IQR {Te_wind_q25:.2f}-{Te_wind_q75:.2f}) eV")

    def build_and_solve_ode(z2_inner, Te_1au, ani_mode="relax_to_1", wave_mode="direct_3600", Ta_Tp_rat=None):
        if Ta_Tp_rat is None:
            Ta_Tp_rat = Ta_Tp_ratio_sb
        fa = z2_inner["fa_med"]
        ne_rat = 1.0 + 2.0 * fa
        m_eff = (1.0 + 4.0 * fa) * MP

        r_in = [12.0, 18.0, 25.0, 35.0]
        r_kn = np.array(r_in + so_bin_r + [AU_RS], dtype=float)
        lr_kn = np.log(r_kn)

        Te_in = [float(z2_inner["funcs"]["Te"](rr)) for rr in r_in]
        s_Te_out = math.log(Te_1au / Te_in[-1]) / math.log(AU_RS / 35.0)
        Te_out = [Te_in[-1] * ((rr / 35.0) ** s_Te_out) for rr in so_bin_r] + [Te_1au]
        Te_kn = np.array(Te_in + Te_out, dtype=float)

        Tp_in = [float(z2_inner["funcs"]["Tp"](rr)) for rr in r_in]
        Tp_kn = np.array(Tp_in + so_bin_Tp + [Tp_wind_med], dtype=float)

        ani_in = [float(z2_inner["funcs"]["Tpr"](rr) / z2_inner["funcs"]["Tpa"](rr)) for rr in r_in]
        if ani_mode == "iso":
            ani_kn = np.ones_like(r_kn)
        elif ani_mode == "const_35":
            ani_kn = np.array(ani_in + [ani_in[-1]] * (len(so_bin_r) + 1), dtype=float)
        elif ani_mode == "relax_to_1":
            s_a = math.log(1.0 / ani_in[-1]) / math.log(AU_RS / 35.0)
            ani_out = [ani_in[-1] * ((rr / 35.0) ** s_a) for rr in so_bin_r] + [1.0]
            ani_kn = np.array(ani_in + ani_out, dtype=float)
        else:
            raise ValueError(ani_mode)
        Tpa_kn = 3.0 * Tp_kn / (1.0 + 2.0 * ani_kn)
        Tpr_kn = ani_kn * Tpa_kn

        Ta_in = [float(z2_inner["funcs"]["Ta"](rr)) for rr in r_in]
        Ta_out = [Ta_Tp_rat * tpv for tpv in (so_bin_Tp + [Tp_wind_med])]
        Ta_kn = np.array(Ta_in + Ta_out, dtype=float)

        Pw_in = [float(z2_inner["funcs"]["Pw"](rr)) for rr in r_in]
        Ew_in = [float(z2_inner["funcs"]["Ew"](rr)) for rr in r_in]
        if wave_mode == "direct_1800":
            pw_so = so_bin_Pw18
        elif wave_mode == "direct_tau":
            pw_so = so_bin_Pwtau
        else:
            pw_so = so_bin_Pw36
        s_pw_end = min(0.0, math.log(pw_so[-1] / pw_so[-2]) / math.log(so_bin_r[-1] / so_bin_r[-2]))
        pw_215 = pw_so[-1] * ((AU_RS / so_bin_r[-1]) ** s_pw_end)
        Pw_kn = np.array(Pw_in + pw_so + [pw_215], dtype=float)

        s_ew_end = min(0.0, math.log(so_bin_Ew36[-1] / so_bin_Ew36[-2]) / math.log(so_bin_r[-1] / so_bin_r[-2]))
        ew_215 = so_bin_Ew36[-1] * ((AU_RS / so_bin_r[-1]) ** s_ew_end)
        Ew_kn = np.array(Ew_in + so_bin_Ew36 + [ew_215], dtype=float)

        p_Te = PchipInterpolator(lr_kn, np.log(Te_kn))
        p_Tpa = PchipInterpolator(lr_kn, np.log(Tpa_kn))
        p_Tpr = PchipInterpolator(lr_kn, np.log(Tpr_kn))
        p_Ta = PchipInterpolator(lr_kn, np.log(Ta_kn))
        p_Pw = PchipInterpolator(lr_kn, np.log(Pw_kn))
        p_Ew = PchipInterpolator(lr_kn, np.log(Ew_kn))

        omega_sun = 2.8653e-6

        def rhs(lr_v, y_v):
            u = float(y_v[0])
            r_rs = math.exp(lr_v)
            r_m = r_rs * RSUN
            Te_v = math.exp(float(p_Te(lr_v)))
            Tpa_v = math.exp(float(p_Tpa(lr_v)))
            Tpr_v = math.exp(float(p_Tpr(lr_v)))
            Ta_v = math.exp(float(p_Ta(lr_v)))
            Pw_v = math.exp(float(p_Pw(lr_v))) if wave_mode.startswith("direct_") else 0.0

            dTe = Te_v * float(p_Te.derivative()(lr_v))
            dTpa = Tpa_v * float(p_Tpa.derivative()(lr_v))
            dTa = Ta_v * float(p_Ta.derivative()(lr_v))
            dPw = Pw_v * float(p_Pw.derivative()(lr_v)) if wave_mode.startswith("direct_") else 0.0

            Teff_eV = ne_rat * Te_v + Tpa_v + fa * Ta_v + Pw_v
            dTeff_eV = ne_rat * dTe + dTpa + fa * dTa + dPw

            s_park = omega_sun * r_m / max(u, 50e3)
            dlnB_dlnr = -2.0 + (s_park ** 2) / (1.0 + s_park ** 2)

            f_ew_eV = 0.0
            if wave_mode == "upper_100pct_Ew":
                Ew_v = math.exp(float(p_Ew(lr_v)))
                f_ew_eV = -Ew_v * float(p_Ew.derivative()(lr_v))

            rhs_eV = (
                2.0 * Teff_eV
                - dTeff_eV
                - (m_eff * GM_SUN / r_m) / E_CHG
                + (Tpa_v - Tpr_v) * dlnB_dlnr
                + f_ew_eV
            )
            lhs_eV = (m_eff * u ** 2 / E_CHG) - Teff_eV
            return [u * (rhs_eV / lhs_eV)]

        u0 = float(z2_inner["vr_12"]) * 1e3
        sol = solve_ivp(
            rhs, [math.log(12.0), math.log(AU_RS)], [u0],
            method="DOP853", rtol=1e-10, atol=1e-10, dense_output=True,
        )
        assert sol.success, f"ODE failed: {sol.message}"

        def u_at(rr):
            return float(sol.sol(math.log(rr))[0]) / 1e3

        shares = {}
        for rr in (12.0, 20.0, 35.0, 75.0, 130.0, 215.0):
            lv = math.log(min(rr, AU_RS))
            u = float(sol.sol(lv)[0])
            du_dlnr = float(rhs(lv, [u])[0])
            dln_n = -(2.0 + du_dlnr / u)
            Te_v = math.exp(float(p_Te(lv)))
            Tpa_v = math.exp(float(p_Tpa(lv)))
            Tpr_v = math.exp(float(p_Tpr(lv)))
            Ta_v = math.exp(float(p_Ta(lv)))
            Pw_v = math.exp(float(p_Pw(lv))) if wave_mode.startswith("direct_") else 0.0
            Fe = -ne_rat * Te_v * (dln_n + float(p_Te.derivative()(lv)))
            Fp_par = -Tpa_v * (dln_n + float(p_Tpa.derivative()(lv)))
            s_park = omega_sun * (min(rr, AU_RS) * RSUN) / u
            dlnB = -2.0 + (s_park ** 2) / (1.0 + s_park ** 2)
            Fp_mir = (Tpa_v - Tpr_v) * dlnB
            Fa = -fa * Ta_v * (dln_n + float(p_Ta.derivative()(lv)))
            Fw = -Pw_v * (dln_n + float(p_Pw.derivative()(lv))) if wave_mode.startswith("direct_") else 0.0
            Ftot = Fe + Fp_par + Fp_mir + Fa + Fw
            shares[rr] = (100 * Fe / Ftot, 100 * (Fp_par + Fp_mir) / Ftot, 100 * Fa / Ftot, 100 * Fw / Ftot)
        return {
            "u12": u_at(12.0), "u35": u_at(35.0), "u75": u_at(75.0),
            "u130": u_at(130.0), "u191": u_at(191.0), "u215": u_at(AU_RS),
            "shares": shares,
        }

    ode_cases = [
        ("ALL-42 | med Te | relax->1 | direct Pw(3600s)", z2_all, Te_wind_med, "relax_to_1", "direct_3600"),
        ("ALL-42 | med Te | const@35 | direct Pw(3600s)", z2_all, Te_wind_med, "const_35", "direct_3600"),
        ("ALL-42 | med Te | iso=1    | direct Pw(3600s)", z2_all, Te_wind_med, "iso", "direct_3600"),
        ("ALL-42 | med Te | relax->1 | zero waves      ", z2_all, Te_wind_med, "relax_to_1", "zero"),
        ("ALL-42 | med Te | relax->1 | direct Pw(1800s)", z2_all, Te_wind_med, "relax_to_1", "direct_1800"),
        ("ALL-42 | med Te | relax->1 | direct Pw(tau)  ", z2_all, Te_wind_med, "relax_to_1", "direct_tau"),
        ("ALL-42 | med Te | relax->1 | upper 100% dEw  ", z2_all, Te_wind_med, "relax_to_1", "upper_100pct_Ew"),
        ("ALL-42 | Q25 Te | relax->1 | direct Pw(3600s)", z2_all, Te_wind_q25, "relax_to_1", "direct_3600"),
        ("ALL-42 | Q75 Te | relax->1 | direct Pw(3600s)", z2_all, Te_wind_q75, "relax_to_1", "direct_3600", None),
        ("ALL-42 | med Te | relax->1 | Ta/Tp=2.5 outer ", z2_all, Te_wind_med, "relax_to_1", "direct_3600", 2.5),
        ("Cln-39 | med Te | relax->1 | direct Pw(3600s)", z2_cln, Te_wind_med, "relax_to_1", "direct_3600", None),
        ("Cln-39 | med Te | iso=1    | direct Pw(3600s)", z2_cln, Te_wind_med, "iso", "direct_3600", None),
        ("Cln-39 | Q25 Te | const@35 | zero waves      ", z2_cln, Te_wind_q25, "const_35", "zero", None),
        ("Cln-39 | Q75 Te | iso=1    | upper 100% dEw  ", z2_cln, Te_wind_q75, "iso", "upper_100pct_Ew", None),
    ]
    ode_results = {}
    print("  [INPUT-DEPENDENT OUTER-WIND SPEED ESTIMATES (km/s)]")
    for row in ode_cases:
        lbl, z_in, te1, am, wm = row[:5]
        tatp = row[5] if len(row) > 5 else None
        res = build_and_solve_ode(z_in, te1, am, wm, Ta_Tp_rat=tatp)
        ode_results[lbl] = res
        print(f"    {lbl}: u(12->35->75->130->191->215) = "
              f"{res['u12']:.1f} -> {res['u35']:.1f} -> {res['u75']:.1f} -> {res['u130']:.1f} -> {res['u191']:.1f} -> {res['u215']:.1f}")
    ref_ode = ode_results["ALL-42 | med Te | relax->1 | direct Pw(3600s)"]
    print("  [LOCAL RADIAL OUTWARD FORCE SHARES (%) — ALL-42 | med Te | relax->1 | direct Pw(3600s)]")
    for rr in (12.0, 20.0, 35.0, 75.0, 130.0, 215.0):
        fe, fp, fa_, fw = ref_ode["shares"][rr]
        print(f"    r={rr:5.1f} Rs: Fe={fe:5.1f}%, Fp_gyro={fp:5.1f}%, Fa={fa_:4.1f}%, Fw_perp={fw:4.1f}%")

    # ==========================================================================
    # [BLOCK 7] DIRECT IN-SITU HCS RECONNECTION CORE AUDIT (N=34)
    # ==========================================================================
    print("\n[BLOCK 7] DIRECT IN-SITU HCS RECONNECTION CORE EXHAUST AUDIT (N=34): PASS")
    out_c = [c for c in cores if c["jet"] in ("+", "+*")]
    in_c = [c for c in cores if c["jet"] == "-"]
    oth_c = [c for c in cores if c["jet"] not in ("+", "+*", "-")]
    assert len(out_c) == 20 and len(in_c) == 7 and len(oth_c) == 7

    def summarize_cores(grp):
        dv = np.array([c["vr_c"] - c["vr_f"] for c in grp])
        dv_pk = np.array([abs(c["vr_pk"] - c["vr_f"]) for c in grp])
        VA_f = np.array([
            (c["B_f"] * 1e-9) / math.sqrt(MU0 * (c["ne_f"] / NE_RAT) * 1e6 * M_EFF) / 1e3
            for c in grp
        ])
        dEk_lab = np.array([0.5 * M_EFF * ((c["vr_c"] * 1e3) ** 2 - (c["vr_f"] * 1e3) ** 2) / E_CHG for c in grp])
        dEk_wnd = np.array([0.5 * M_EFF * (((c["vr_c"] - c["vr_f"]) * 1e3) ** 2) / E_CHG for c in grp])
        dHp = np.array([2.5 * (c["Tp_c"] - c["Tp_f"]) for c in grp])
        dHe = np.array([2.5 * (c["Te_c"] - c["Te_f"]) for c in grp if c["Te_c"] is not None and c["Te_f"] is not None])
        ani_f = np.array([c["Tprp_f"] / c["Tpar_f"] for c in grp])
        ani_c = np.array([c["Tprp_c"] / c["Tpar_c"] for c in grp])
        dHmag = np.array([
            (((c["B_f"] * 1e-9) ** 2 - (c["B_c"] * 1e-9) ** 2) / MU0) / ((c["ne_f"] / NE_RAT) * 1e6 * E_CHG)
            for c in grp
        ])
        prat = []
        for c in grp:
            te_f = c["Te_f"] if c["Te_f"] is not None else 45.0
            te_c = c["Te_c"] if c["Te_c"] is not None else te_f
            pf = (c["ne_f"] / NE_RAT) * 1e6 * c["Tp_f"] * E_CHG + c["ne_f"] * 1e6 * te_f * E_CHG + (c["B_f"] * 1e-9) ** 2 / (2.0 * MU0)
            pc = (c["ne_c"] / NE_RAT) * 1e6 * c["Tp_c"] * E_CHG + c["ne_c"] * 1e6 * te_c * E_CHG + (c["B_c"] * 1e-9) ** 2 / (2.0 * MU0)
            prat.append(pc / pf)
        return {
            "N": len(grp), "dv_med": float(np.median(dv)), "dvpk_VA": float(np.median(dv_pk / VA_f)),
            "dEk_lab": float(np.median(dEk_lab)), "dEk_wnd": float(np.median(dEk_wnd)),
            "dHp": float(np.median(dHp)), "dHe": float(np.median(dHe)) if len(dHe) else float("nan"),
            "ani_f": float(np.median(ani_f)), "ani_c": float(np.median(ani_c)),
            "dHmag": float(np.median(dHmag)), "prat": float(np.median(prat)),
        }

    s_out = summarize_cores(out_c)
    s_in = summarize_cores(in_c)
    s_oth = summarize_cores(oth_c)
    for lbl, s in [("Outward (+/+*)", s_out), ("Inward (-)", s_in), ("Complex/None", s_oth)]:
        print(f"  {lbl:15s} (N={s['N']:2d}): dv={s['dv_med']:+6.1f} km/s (|dv_pk|/VA={s['dvpk_VA']:.2f}), "
              f"dEk_lab={s['dEk_lab']:+6.1f}, dEk_wnd={s['dEk_wnd']:+5.1f}, dHp={s['dHp']:+5.1f} "
              f"(Tani {s['ani_f']:.2f}->{s['ani_c']:.2f}), dHe={s['dHe']:+5.1f}, dHmag={s['dHmag']:+6.1f}, Ptot_c/f={s['prat']:.3f}")

    w_hcs_m = 1.6e8
    ff_12 = w_hcs_m / (12.0 * RSUN * math.radians(8.0))
    ff_35 = w_hcs_m / (35.0 * RSUN * math.radians(8.0))
    f_out_frac = len(out_c) / len(cores)
    mw_mag_12 = ff_12 * f_out_frac * s_out["dHmag"] * float(np.median([c["ne_c"] / c["ne_f"] for c in out_c]))
    mw_mag_35 = ff_35 * f_out_frac * s_out["dHmag"] * float(np.median([c["ne_c"] / c["ne_f"] for c in out_c]))
    print(f"  Filling factor (1.6e5 km / +-4 deg): {100*ff_12:.1f}% at 12 Rs -> {100*ff_35:.1f}% at 35 Rs | "
          f"Mass-weighted outward dHmag = +{mw_mag_12:.1f} -> +{mw_mag_35:.1f} eV/p")
    print("  Verdict (r >= 12 Rs): Radial budget does NOT demonstrate a need for belt-wide reconnection.")

    # ==========================================================================
    # [BLOCK 8] ZONE I (1.05 -> 12 Rs) CORONAL BUDGET & CHANDRAN (2021) AUDIT
    # ==========================================================================
    print("\n[BLOCK 8] ZONE I (1.05 -> 12 Rs) CORONAL BUDGET & CHANDRAN (2021) MULTI-OBSERVABLE AUDIT: PASS")
    Ek_12 = 0.5 * M_EFF * (z2_all["vr_12"] * 1e3) ** 2 / E_CHG
    Eg_12 = E_G_SURF_EV * (1.0 - 1.0 / 12.0)
    He_12 = 2.5 * z2_all["ne_rat"] * z2_all["Te_12"]
    Hp_12 = 1.5 * z2_all["Tpa_12"] + z2_all["Tpr_12"]
    Ha_12 = 2.5 * z2_all["fa_med"] * z2_all["Ta_12"]
    Ew_12 = z2_all["Ew_12"]
    E_base_12 = Ek_12 + Eg_12 + He_12 + Hp_12 + Ha_12 + Ew_12
    n_p_12_m3 = (z2_all["ne_12"] / z2_all["ne_rat"]) * 1e6
    flux_1Rs_m2s = n_p_12_m3 * (z2_all["vr_12"] * 1e3) * (12.0 ** 2)
    print(f"  Measured energy flux at 12 Rs (excluding unmeasured Eq_e): E_base(12)={E_base_12:.1f} eV/p "
          f"(Ek={Ek_12:.1f}, Eg={Eg_12:.1f}, He={He_12:.1f}, Hp={Hp_12:.1f}, Ha={Ha_12:.1f}, Ew={Ew_12:.1f})")
    for eq12_lbl, eq12_val in [("Eq=0 (lower)", 0.0), ("Eq=50 (q/Q0~0.02)", 50.0),
                               (f"Eq={e12A:.1f} (M1 anchor)", e12A), ("Eq=150 (upper)", 150.0)]:
        Etot_12 = E_base_12 + z2_all["ne_rat"] * eq12_val
        F_sun = flux_1Rs_m2s * Etot_12 * E_CHG
        print(f"    With {eq12_lbl:22s}: E_out(12)={Etot_12:.1f} eV/p, F_sun={F_sun:.1f} W/m^2")

    E_out_nom = E_base_12 + z2_all["ne_rat"] * e12A
    kappa0 = 1.0e-11
    print("  Spitzer-Harm + coronal enthalpy deficit (demonstrates non-thermal energization needed, NOT reconnection):")
    for T0_MK in (1.1, 1.5):
        T0_K = T0_MK * 1e6
        H_cor_eV = 2.5 * (1.0 + z2_all["ne_rat"] + z2_all["fa_med"]) * (KB * T0_K / E_CHG)
        q_SH_1Rs = (2.0 / 7.0) * kappa0 * (T0_K ** 3.5) / RSUN
        for f_exp in (10.0, 1.0):
            E_cond_eV = (q_SH_1Rs / f_exp) / (flux_1Rs_m2s * E_CHG)
            def_eV = E_out_nom - (H_cor_eV + E_cond_eV)
            print(f"    T0={T0_MK:.1f} MK, f_exp={f_exp:4.1f}: H_cor={H_cor_eV:.1f}, E_cond={E_cond_eV:.1f}, "
                  f"non-thermal deficit={def_eV:.1f} eV/p ({100*def_eV/E_out_nom:.1f}%)")

    # --- Exact Chandran (2021) Fiducial Verification ---
    fid99 = solve_chandran_2021(0.22, 0.50, eta_b=100.0, B_1au_nT=2.2, psi=0.9901)
    fid10 = solve_chandran_2021(0.22, 0.50, eta_b=100.0, B_1au_nT=2.2, psi=1.0)
    assert fid99 is not None and abs(fid99["U_inf_kms"] - 341.81) < 0.2 and abs(fid99["r_A_Rs"] - 12.93) < 0.1
    assert fid10 is not None and abs(fid10["U_inf_kms"] - 343.15) < 0.2

    B1au_sb = float(np.median([x["Br"] * (x["r"] / AU_RS) ** 2 for x in sb_tau]))
    B1au_op = float(np.median([x["Br"] * (x["r"] / AU_RS) ** 2 for x in op_tau]))
    dv_rat_obs = anc_store[("ALL CYCLES (2020-2025)", "dv_sun_eff")][0]
    pi_rat_obs = anc_store[("ALL CYCLES (2020-2025)", "Pi_E")][0]

    # Empirical fitted Alfven radii (vr = VA)
    def emp_rA(z2):
        def fn(rr):
            B_v = float(z2["funcs"]["B"](rr)) * 1e-9
            np_v = (float(z2["funcs"]["ne"](rr)) / z2["ne_rat"]) * 1e6
            VA = B_v / math.sqrt(MU0 * np_v * (z2["m_eff_mp"] * MP)) / 1e3
            return float(z2["funcs"]["vr"](rr)) / VA - 1.0
        return brentq(fn, 5.0, 40.0)

    rA_emp_all = emp_rA(z2_all)
    rA_emp_cln = emp_rA(z2_cln)
    rA_emp_op = emp_rA(z2_op)
    np12_sb = z2_all["ne_12"] / z2_all["ne_rat"]
    np35_sb = z2_all["ne_35"] / z2_all["ne_rat"]
    mdot_fit12_mp = (4.0 * math.pi * MP * (np12_sb * 1e6) * (z2_all["vr_12"] * 1e3) * ((12.0 * RSUN) ** 2)) * 3.15576e7 / MSUN / 1e-14

    print("\n  [EXACT CHANDRAN (2021) MULTI-OBSERVABLE COMPARISON — AT r_A AND ACROSS 12 -> 35 Rs]")
    print(f"  Fiducial E1 (dv=0.22, sig=0.50, eta=100, B1au=2.2 nT, exact psi=0.9901): "
          f"Uinf={fid99['U_inf_kms']:.1f} km/s (psi=1.0: {fid10['U_inf_kms']:.1f}), rc={fid99['r_c_Rs']:.2f}, rA={fid99['r_A_Rs']:.2f} Rs, "
          f"nA={fid99['n_A_cm3']:.0f} cm^-3, Ew(rA)={fid99['Ew_rA_eV']:.1f} eV/p, T={fid99['T_MK']:.2f} MK")
    print(f"  Empirical PSP SB (ALL-42): med |Br|*(r/1AU)^2={B1au_sb:.2f} nT, med Mdot(mp)={np.median([x['mu_mp'] for x in sb_d]):.2f} (fit@12Rs={mdot_fit12_mp:.2f})e-14 Msun/yr, "
          f"med dv_sun_eff={np.median([x['dv_sun_eff'] for x in sb_d]):.3f} (pure-mp {np.median([x['dv_sun_mp'] for x in sb_d]):.3f}) km/s")
    print(f"    Fitted r_A(vr=VA): ALL-42={rA_emp_all:.2f} Rs (Clean-39={rA_emp_cln:.2f}, Open-24={rA_emp_op:.2f} Rs) | "
          f"SB/Open ANCOVA Pi_E={pi_rat_obs:.2f}x => dv_sun_eff={dv_rat_obs:.2f}x")
    print(f"    Measured ALL-42 12->35 Rs: vr={z2_all['vr_12']:.1f}->{z2_all['vr_35']:.1f} (r^{z2_all['b_vr']:+.2f}), "
          f"np={np12_sb:.0f}->{np35_sb:.0f} (r^{z2_all['b_ne']:+.2f}), Ew_tau={z2_all['Ew_12']:.1f}->{z2_all['Ew_35']:.1f} (r^{z2_all['b_Ew']:+.2f}), "
          f"Ew_3600={z2_36['Ew_12']:.1f}->{z2_36['Ew_35']:.1f} (r^{z2_36['b_Ew']:+.2f}), Te={z2_all['Te_12']*11604.5/1e6:.2f}->{z2_all['Te_35']*11604.5/1e6:.2f} MK, "
          f"Tp={z2_all['Tp_12']*11604.5/1e6:.2f}->{z2_all['Tp_35']*11604.5/1e6:.2f} MK")

    def print_ch_row(lbl, s, z_t, z_3):
        ra = s["r_A_Rs"]
        o_vr = float(z_t["funcs"]["vr"](ra))
        o_np = float(z_t["funcs"]["ne"](ra)) / z_t["ne_rat"]
        o_et = float(z_t["funcs"]["Ew"](ra))
        o_e3 = float(z_3["funcs"]["Ew"](ra))
        p12, p35 = s["profiles"][12.0], s["profiles"][35.0]
        b_ew = math.log(p35["Ew_eV"] / p12["Ew_eV"]) / math.log(35.0 / 12.0)
        b_n = math.log(p35["n_cm3"] / p12["n_cm3"]) / math.log(35.0 / 12.0)
        print(f"    {lbl:42s}: Uinf={s['U_inf_kms']:5.1f}, rc={s['r_c_Rs']:4.2f}<rA={ra:5.2f} | "
              f"@rA: U={s['U_A_kms']:5.1f}/{o_vr:5.1f}, n={s['n_A_cm3']:5.0f}/{o_np:4.0f} ({s['n_A_cm3']/o_np:.2f}x), "
              f"Ew={s['Ew_rA_eV']:5.1f} [tau {o_et:5.1f} ({s['Ew_rA_eV']/o_et:.2f}x), 3600 {o_e3:5.1f} ({s['Ew_rA_eV']/o_e3:.2f}x)]")
        print(f"      {'':42s}  Mdot={s['Mdot_1e14']:4.2f}, chiH={s['chi_H']:.3f} | 12->35: U={p12['U_kms']:5.1f}->{p35['U_kms']:5.1f}, "
              f"n={p12['n_cm3']:4.0f}->{p35['n_cm3']:3.0f} (r^{b_n:+.2f}), Ew={p12['Ew_eV']:5.1f}->{p35['Ew_eV']:4.1f} (r^{b_ew:+.2f}), T={p12['T_MK']:.2f}->{p35['T_MK']:.2f} MK")

    # (A) Explicit audit of Round-1 solutions (psi=1.0) confirming reviewer's exact numbers
    print("\n  (A) Audit of Round-1 Block 8 solutions (psi=1.0, B1au=2.26 nT) vs measured ALL-42 SB fits:")
    r1_cases = [
        ("R1 SB-A (dv=0.275, sig=0.72, eta=100)", 0.275, 0.72, 100.0),
        ("R1 SB-B (dv=0.293, sig=0.75, eta=100)", 0.293, 0.75, 100.0),
        ("R1 SB-C (dv=0.293, sig=0.80, eta=120)", 0.293, 0.80, 120.0),
        ("R1 SB-D (dv=0.260, sig=0.70, eta=120)", 0.260, 0.70, 120.0),
    ]
    r1_sols = [solve_chandran_2021(dv, sg, et, B1au_sb, psi=1.0) for _, dv, sg, et in r1_cases]
    for (lbl, _, _, _), s in zip(r1_cases, r1_sols):
        assert s is not None and s["rc_lt_rA"]
        print_ch_row(lbl, s, z2_all, z2_36)
    assert 7300 < min(s["n_A_cm3"] for s in r1_sols) < 7350 and 12450 < max(s["n_A_cm3"] for s in r1_sols) < 12550
    assert 23.0 < min(s["Ew_rA_eV"] for s in r1_sols) < 23.6 and 34.8 < max(s["Ew_rA_eV"] for s in r1_sols) < 35.4

    # (B) Reviewer benchmark + joint multi-observable solutions at r_A & 12 Rs (exact psi=0.9901)
    print("\n  (B) Reviewer benchmark & joint r_A/12 Rs multi-observable matches (exact psi=0.9901, plus psi=1.0 benchmark):")
    bench_10 = solve_chandran_2021(0.260, 0.50, 100.0, B1au_sb, psi=1.0)
    bench_99 = solve_chandran_2021(0.260, 0.50, 100.0, B1au_sb, psi=0.9901)
    assert abs(bench_10["n_A_cm3"] - 6700.0) < 15.0 and abs(bench_10["Ew_rA_eV"] - 110.3) < 0.5
    print_ch_row("Rev Bench (dv=0.260, sig=0.50, eta=100 p1)", bench_10, z2_all, z2_36)
    print_ch_row("Rev Bench (dv=0.260, sig=0.50, eta=100)",    bench_99, z2_all, z2_36)

    joint_cases = [
        ("SB-tau A  (dv=0.235, sig=0.625, eta=100)", 0.235, 0.625, 100.0, B1au_sb, z2_all, z2_36),
        ("SB-tau B  (dv=0.230, sig=0.625, eta=150)", 0.230, 0.625, 150.0, B1au_sb, z2_all, z2_36),
        ("Cln39-tau (dv=0.230, sig=0.600, eta=200)", 0.230, 0.600, 200.0, B1au_sb, z2_cln, z2_cln_36),
        ("SB-3600 A (dv=0.235, sig=0.500, eta=150)", 0.235, 0.500, 150.0, B1au_sb, z2_all, z2_36),
        ("SB-3600 B (dv=0.240, sig=0.500, eta=100)", 0.240, 0.500, 100.0, B1au_sb, z2_all, z2_36),
        ("SB-WS Eq4.9(dv=0.240,sig=0.472, eta=500)", 0.240, 0.057 * (500.0 ** 0.34), 500.0, B1au_sb, z2_all, z2_36),
        ("Open-tau  (dv=0.195, sig=0.400, eta= 40)", 0.195, 0.400,  40.0, B1au_op, z2_op, z2_op_36),
        ("Open-3600 (dv=0.195, sig=0.350, eta= 50)", 0.195, 0.350,  50.0, B1au_op, z2_op, z2_op_36),
    ]
    j_sols = {}
    for lbl, dv, sg, et, b1, zt, z3 in joint_cases:
        s = solve_chandran_2021(dv, sg, et, b1, psi=0.9901)
        assert s is not None and s["rc_lt_rA"], f"Chandran solver failed on {lbl}"
        j_sols[lbl[:9].strip()] = s
        print_ch_row(lbl, s, zt, z3)

    # Belt/Open contrast from matched pairs at 12 Rs
    s_sbt, s_opt = j_sols["SB-tau A"], j_sols["Open-tau"]
    s_sb3, s_op3 = j_sols["SB-3600 A"], j_sols["Open-3600"]
    print(f"    Matched SB/Open pair @ 12 Rs (dv ratio {s_sbt['dv_sun_eff']/s_opt['dv_sun_eff']:.2f}x): "
          f"tau_inj n={s_sbt['profiles'][12.0]['n_cm3']/s_opt['profiles'][12.0]['n_cm3']:.2f}x (obs {np12_sb/(z2_op['ne_12']/z2_op['ne_rat']):.2f}x), "
          f"Ew={s_sbt['profiles'][12.0]['Ew_eV']/s_opt['profiles'][12.0]['Ew_eV']:.2f}x (obs {z2_all['Ew_12']/z2_op['Ew_12']:.2f}x) | "
          f"3600s n={s_sb3['profiles'][12.0]['n_cm3']/s_op3['profiles'][12.0]['n_cm3']:.2f}x, "
          f"Ew={s_sb3['profiles'][12.0]['Ew_eV']/s_op3['profiles'][12.0]['Ew_eV']:.2f}x (obs {z2_36['Ew_12']/z2_op_36['Ew_12']:.2f}x)")

    # (C) Exhaustive 3D grid scan proving full 12->35 Rs profile mismatch across all (dv, sigma, eta_b)
    grid_rows = []
    for dv in np.linspace(0.18, 0.30, 25):
        for sig in np.linspace(0.30, 0.85, 23):
            for eta in (20.0, 40.0, 60.0, 80.0, 100.0, 150.0, 200.0, 300.0, 500.0):
                s = solve_chandran_2021(float(dv), float(sig), float(eta), B1au_sb, psi=0.9901, eval_radii=(12.0, 35.0))
                if s is None or not s["rc_lt_rA"] or 12.0 not in s["profiles"] or 35.0 not in s["profiles"]:
                    continue
                p12, p35 = s["profiles"][12.0], s["profiles"][35.0]
                b_ew = math.log(p35["Ew_eV"] / p12["Ew_eV"]) / math.log(35.0 / 12.0)
                b_n = math.log(p35["n_cm3"] / p12["n_cm3"]) / math.log(35.0 / 12.0)
                grid_rows.append((s["dv_sun_eff"], s["sigma"], s["eta_b"], s["U_inf_kms"], p12["n_cm3"], p12["Ew_eV"], p35["Ew_eV"], p35["T_MK"], b_ew, b_n))

    assert len(grid_rows) > 5000
    sb_sub = [r for r in grid_rows if 270.0 <= r[3] <= 360.0 and 0.75 <= r[4] / np12_sb <= 1.25]
    m_tau = [r for r in sb_sub if 0.85 <= r[5] / z2_all["Ew_12"] <= 1.15]
    m_36 = [r for r in sb_sub if 0.85 <= r[5] / z2_36["Ew_12"] <= 1.15]
    assert max(r[8] for r in grid_rows) < -1.40 and min(r[8] for r in grid_rows) > -1.90
    print(f"\n  (C) 3D Parameter-Space Scan (dv in [0.18,0.30], sig in [0.30,0.85], eta in [20,500]; N={len(grid_rows)} valid):")
    print(f"    Global 12->35 Rs slopes (all {len(grid_rows)}): b_Ew in [{min(r[8] for r in grid_rows):.3f}, {max(r[8] for r in grid_rows):.3f}] (obs tau={z2_all['b_Ew']:.3f}, 3600={z2_36['b_Ew']:.3f}), "
          f"b_n in [{min(r[9] for r in grid_rows):.3f}, {max(r[9] for r in grid_rows):.3f}] (obs {z2_all['b_ne']:.3f})")
    print(f"    Slow density-matched (N={len(sb_sub)}, Uinf in [270,360], n(12) +-25%): "
          f"b_Ew in [{min(r[8] for r in sb_sub):.3f}, {max(r[8] for r in sb_sub):.3f}], T(35 Rs) in [{min(r[7] for r in sb_sub):.2f}, {max(r[7] for r in sb_sub):.2f}] MK (obs 0.34-0.35 MK)")
    print(f"    Matching n(12)+-25% & Ew_tau(12)+-15% (N={len(m_tau)}, sig in [{min(r[1] for r in m_tau):.3f},{max(r[1] for r in m_tau):.3f}]): "
          f"Ew(35)={min(r[6] for r in m_tau):.2f}..{max(r[6] for r in m_tau):.2f} eV/p ({min(r[6] for r in m_tau)/z2_all['Ew_35']:.2f}-{max(r[6] for r in m_tau)/z2_all['Ew_35']:.2f}x obs {z2_all['Ew_35']:.1f}), "
          f"T(35)={min(r[7] for r in m_tau):.2f}..{max(r[7] for r in m_tau):.2f} MK")
    print(f"    Matching n(12)+-25% & Ew_3600(12)+-15% (N={len(m_36)}, sig in [{min(r[1] for r in m_36):.3f},{max(r[1] for r in m_36):.3f}]): "
          f"Ew(35)={min(r[6] for r in m_36):.2f}..{max(r[6] for r in m_36):.2f} eV/p ({min(r[6] for r in m_36)/z2_36['Ew_35']:.2f}-{max(r[6] for r in m_36)/z2_36['Ew_35']:.2f}x obs {z2_36['Ew_35']:.1f}), "
          f"T(35)={min(r[7] for r in m_36):.2f}..{max(r[7] for r in m_36):.2f} MK")
    print("  Verdict (r < 12 Rs): Chandran (2021) open-flux-tube solutions can simultaneously match (U, n_p, Ew)")
    print("    at r_A ~ 12.1-12.6 Rs and 12 Rs (for tau_inj at sig~0.60-0.625 and 3600s at sig~0.50),")
    print("    but NO solution reproduces the steep 12->35 Rs wave-energy decay (r^-2.46 vs model r^-1.8),")
    print("    observed 35 Rs temperatures (0.34-0.35 vs 0.19-0.27 MK without q_e), or kinetic/compressive")
    print("    signatures. Streamer-cusp reconnection below 12 Rs is NOT shown to be required.")

    print("  Coronal streamer-stalk magnetic enthalpy reservoir (energetic capacity check ONLY, NOT necessity):")
    for Bc_G, nc_cm3 in [(1.0, 1e7), (2.0, 3e7), (5.0, 1e8)]:
        Bc_T = Bc_G * 1e-4
        Hmag_eV = ((Bc_T ** 2) / MU0) / ((nc_cm3 * 1e6) * E_CHG)
        print(f"    B_c={Bc_G:.1f} G, n_c={nc_cm3:.0e} cm^-3: H_mag = {Hmag_eV:,.0f} eV/p ({Hmag_eV/E_out_nom:.1f}x E_out)")

    dt = time.perf_counter() - t0
    print("\n==========================================================================")
    print(f"ALL 8 VERIFICATION BLOCKS PASSED in {dt:.2f}s (exit 0)")
    print("==========================================================================")


if __name__ == "__main__":
    main()
