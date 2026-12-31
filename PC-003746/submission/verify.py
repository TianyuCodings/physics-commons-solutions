#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-3746 (PC-003746):
"Radius difference between 1.4- and 2.1-solar-mass neutron stars"

Requirements: Python 3 with stdlib, numpy, and scipy only; no network; no external files.
Reproduces every numerical result, benchmark, bound, posterior interval, EOS compatibility
score, and post-merger f_2 forecast reported in SOLUTION.md.
"""
import os

# Prevent BLAS/OpenMP thread oversubscription under ProcessPoolExecutor
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.optimize import brentq, root, least_squares
from scipy.special import erf

# =============================================================================
# 0. Exact Physical Constants (CODATA 2018 / IAU Nominal)
# =============================================================================
G_CGS = 6.67430e-8
C_CGS = 2.99792458e10
GM_SUN_CGS = 1.3271244e26
R_SUN_KM = GM_SUN_CGS / (C_CGS ** 2) / 1.0e5          # 1.47662503805 km
MEV_FM3_TO_DYN_CM2 = 1.602176634e33                   # 1 MeV/fm^3 in dyn/cm^2
MEV_FM3_TO_G_CM3 = MEV_FM3_TO_DYN_CM2 / (C_CGS ** 2)  # 1.7826619216e12 g/cm^3
KAPPA = (G_CGS / (C_CGS ** 4)) * MEV_FM3_TO_DYN_CM2 * 1.0e10  # km^-2 / (MeV fm^-3)
N0_SAT = 0.16                                         # fm^-3
M_N_MEV = 939.56542                                   # MeV
M_P_MEV = 938.27208                                   # MeV
M_E_MEV = 0.51099895                                  # MeV
M_MU_MEV = 105.6583755                                # MeV
M_LAMBDA_MEV = 1115.683                               # MeV (PDG Lambda^0)
HBAR_C = 197.3269804                                  # MeV fm


# =============================================================================
# 1. Fast, Accurate Vectorized TOV + Tidal Love Number (k_2 / Lambda) Solver
# =============================================================================
class TabulatedEOS:
    """
    Monotone EOS P(eps), eps(P), cs2(P) in MeV fm^-3 with explicit handling of
    first-order phase transitions (1PTs) and O(1) log-pressure fast lookup for
    continuous EOSs.
    """
    def __init__(self, eps_arr, p_arr, n_arr=None, transitions=None, name="EOS"):
        self.name = name
        self.eps = np.asarray(eps_arr, dtype=float)
        self.p = np.asarray(p_arr, dtype=float)
        self.n = np.asarray(n_arr, dtype=float) if n_arr is not None else None
        self.transitions = list(transitions) if transitions is not None else []
        self.meta = {}

        if not self.transitions:
            dp = np.diff(self.p)
            jump_idx = np.where(dp <= 0)[0]
            if len(jump_idx) > 0:
                groups = np.split(jump_idx, np.where(np.diff(jump_idx) > 1)[0] + 1)
                for g in groups:
                    i0, i1 = g[0], g[-1] + 1
                    self.transitions.append((0.5 * (self.p[i0] + self.p[i1]), self.eps[i0], self.eps[i1]))

        p_work = self.p.copy()
        for i in range(1, len(p_work)):
            if p_work[i] <= p_work[i - 1]:
                p_work[i] = p_work[i - 1] * (1.0 + 1e-11) + 1e-30
        self._p_work = p_work
        self._log_p = np.log(np.maximum(p_work, 1e-40))
        self._log_e = np.log(np.maximum(self.eps, 1e-40))

        d_lp = np.diff(self._log_p)
        d_le = np.diff(self._log_e)
        self._seg_slope = np.where(d_le > 1e-14, d_lp / np.maximum(d_le, 1e-14), 1e-9)

        de = np.diff(self.eps)
        dp_raw = np.diff(self.p)
        self._cs2_mid = np.where(de > 0, np.maximum(dp_raw, 0.0) / np.maximum(de, 1e-30), 0.0)
        self._p_mid = 0.5 * (self.p[:-1] + self.p[1:])

        # Precompute uniform log-pressure table for smooth (no-1PT) EOS fast path
        if not self.transitions:
            self._lp0 = float(self._log_p[0])
            self._lp1 = float(self._log_p[-1])
            self._ntab = 512
            self._inv_dlp = (self._ntab - 1) / max(self._lp1 - self._lp0, 1e-12)
            lp_tab = np.linspace(self._lp0, self._lp1, self._ntab)
            e_tab, cs2_tab = self.eps_and_cs2_vec(np.exp(lp_tab))
            self._e_tab_g = e_tab * KAPPA
            self._ics2_tab = 1.0 / cs2_tab

    def eps_and_cs2_vec(self, p):
        lp = np.log(np.maximum(p, 1e-40))
        idx = np.clip(np.searchsorted(self._log_p, lp) - 1, 0, len(self._seg_slope) - 1)
        slope = self._seg_slope[idx]
        inv_s = np.where(slope > 1e-6, 1.0 / np.maximum(slope, 1e-6), 0.0)
        le = self._log_e[idx] + (lp - self._log_p[idx]) * inv_s
        e_val = np.exp(le)
        cs2_val = np.clip(slope * p / np.maximum(e_val, 1e-30), 1e-5, 100.0)
        return e_val, cs2_val

    def max_cs2_below_p(self, pc):
        mask = self._p_mid <= pc
        return float(np.max(self._cs2_mid[mask])) if np.any(mask) else 0.0


def _rk4_smooth_fast(eos, pcs, compute_tidal=True, n_steps=110, p_surf_ratio=1e-11):
    """Single-pass O(1)-lookup vectorized RK4 TOV (+ tidal) solver for smooth EOSs."""
    pcs = np.asarray(pcs, dtype=float)
    lp_c = np.log(pcs)
    lp0, inv_dlp, ntab = eos._lp0, eos._inv_dlp, eos._ntab
    e_tab_g, ics2_tab = eos._e_tab_g, eos._ics2_tab

    f0 = (lp_c - lp0) * inv_dlp
    i0 = np.clip(f0.astype(np.intp), 0, ntab - 2)
    t0 = f0 - i0
    ec_g = e_tab_g[i0] + t0 * (e_tab_g[i0 + 1] - e_tab_g[i0])
    ics2_c = ics2_tab[i0] + t0 * (ics2_tab[i0 + 1] - ics2_tab[i0])
    pc_g = pcs * KAPPA

    frac0 = 1.0e-6
    dp0_g = pc_g * frac0
    r = np.sqrt(3.0 * dp0_g / np.maximum(2.0 * np.pi * (ec_g + pc_g) * (ec_g + 3.0 * pc_g), 1e-30))
    m = (4.0 * np.pi / 3.0) * ec_g * (r ** 3)
    y = 2.0 - (4.0 * np.pi / 7.0) * (5.0 * ec_g + 9.0 * pc_g + (ec_g + pc_g) * ics2_c) * (r ** 2)
    s0 = math.sqrt(-math.log(1.0 - frac0))
    p_surf = np.maximum(eos._p_work[0] * 1.05, pcs * p_surf_ratio)
    s1 = np.sqrt(np.maximum(-np.log(p_surf / pcs), 1e-6))
    ds = (s1 - s0) / float(n_steps)
    s = np.full_like(pcs, s0)
    four_pi = 4.0 * np.pi

    def rhs(sv, rv, mv, yv):
        s2 = sv * sv
        lpv = lp_c - s2
        pg = pc_g * np.exp(-s2)
        fv = (lpv - lp0) * inv_dlp
        iv = np.clip(fv.astype(np.intp), 0, ntab - 2)
        tv = fv - iv
        eg = e_tab_g[iv] + tv * (e_tab_g[iv + 1] - e_tab_g[iv])
        rm2m = np.maximum(rv - 2.0 * mv, 1e-12)
        denom = np.maximum(rv * rm2m, 1e-18)
        r2 = rv * rv
        r3 = r2 * rv
        m_eff = mv + four_pi * r3 * pg
        ep = eg + pg
        dp_dr = -ep * m_eff / denom
        dr_ds = (2.0 * sv) * (-pg / np.minimum(dp_dr, -1e-30))
        dm_ds = four_pi * r2 * eg * dr_ds
        if compute_tidal:
            ics2 = ics2_tab[iv] + tv * (ics2_tab[iv + 1] - ics2_tab[iv])
            elam = rv / rm2m
            F = (rv - four_pi * r3 * (eg - pg)) / rm2m
            nu_p = 2.0 * m_eff / denom
            Q = four_pi * elam * (5.0 * eg + 9.0 * pg + ep * ics2) - 6.0 * elam / np.maximum(r2, 1e-18) - nu_p * nu_p
            yc = np.clip(yv, -1e4, 1e4)
            dy_ds = -((yc * yc + yc * F + r2 * Q) / np.maximum(rv, 1e-12)) * dr_ds
            dy_ds = np.where(np.abs(yv) > 1e4, 0.0, dy_ds)
        else:
            dy_ds = 0.0
        return dr_ds, dm_ds, dy_ds

    for _ in range(n_steps):
        k1r, k1m, k1y = rhs(s, r, m, y)
        k2r, k2m, k2y = rhs(s + 0.5 * ds, r + 0.5 * ds * k1r, m + 0.5 * ds * k1m, y + 0.5 * ds * k1y)
        k3r, k3m, k3y = rhs(s + 0.5 * ds, r + 0.5 * ds * k2r, m + 0.5 * ds * k2m, y + 0.5 * ds * k2y)
        k4r, k4m, k4y = rhs(s + ds, r + ds * k3r, m + ds * k3m, y + ds * k3y)
        r = r + (ds / 6.0) * (k1r + 2.0 * k2r + 2.0 * k3r + k4r)
        m = m + (ds / 6.0) * (k1m + 2.0 * k2m + 2.0 * k3m + k4m)
        if compute_tidal:
            y = y + (ds / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y)
        s = s + ds

    return r, m, y, ec_g / KAPPA


def _rk4_general_vec(eos, r, m, y, s0, s1, pc_ref, n_steps, compute_tidal=True):
    """Exact segment-wise RK4 TOV (+ tidal) integrator for EOSs with 1PT discontinuities."""
    ds = (s1 - s0) / float(n_steps)
    s = s0.copy()
    four_pi = 4.0 * np.pi

    def rhs(sv, rv, mv, yv):
        pv = pc_ref * np.exp(-(sv * sv))
        ev, cs2v = eos.eps_and_cs2_vec(pv)
        eg = ev * KAPPA
        pg = pv * KAPPA
        rm2m = np.maximum(rv - 2.0 * mv, 1e-12)
        denom = np.maximum(rv * rm2m, 1e-18)
        m_eff = mv + four_pi * (rv ** 3) * pg
        dp_dr = -(eg + pg) * m_eff / denom
        dr_ds = (2.0 * sv) * (-pg / np.minimum(dp_dr, -1e-30))
        dm_ds = four_pi * (rv ** 2) * eg * dr_ds
        if compute_tidal:
            elam = rv / rm2m
            F = (rv - four_pi * (rv ** 3) * (eg - pg)) / rm2m
            nu_p = 2.0 * m_eff / denom
            Q = (four_pi * elam * (5.0 * eg + 9.0 * pg + (eg + pg) / cs2v)
                 - 6.0 * elam / np.maximum(rv * rv, 1e-18) - nu_p * nu_p)
            yc = np.clip(yv, -1e4, 1e4)
            dy_ds = -((yc * yc + yc * F + (rv * rv) * Q) / np.maximum(rv, 1e-12)) * dr_ds
            dy_ds = np.where(np.abs(yv) > 1e4, 0.0, dy_ds)
        else:
            dy_ds = np.zeros_like(rv)
        return dr_ds, dm_ds, dy_ds

    for _ in range(n_steps):
        k1r, k1m, k1y = rhs(s, r, m, y)
        k2r, k2m, k2y = rhs(s + 0.5 * ds, r + 0.5 * ds * k1r, m + 0.5 * ds * k1m, y + 0.5 * ds * k1y)
        k3r, k3m, k3y = rhs(s + 0.5 * ds, r + 0.5 * ds * k2r, m + 0.5 * ds * k2m, y + 0.5 * ds * k2y)
        k4r, k4m, k4y = rhs(s + ds, r + ds * k3r, m + ds * k3m, y + ds * k3y)
        r = r + (ds / 6.0) * (k1r + 2.0 * k2r + 2.0 * k3r + k4r)
        m = m + (ds / 6.0) * (k1m + 2.0 * k2m + 2.0 * k3m + k4m)
        if compute_tidal:
            y = y + (ds / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y)
        s = s + ds
    return r, m, y


def solve_tov_batch(eos, pcs, compute_tidal=True, n_steps=160, p_surf_ratio=1e-11, exact_lookup=False):
    pcs = np.asarray(pcs, dtype=float)
    if (not eos.transitions) and (not exact_lookup):
        r_f, m_f, y_f, ec = _rk4_smooth_fast(eos, pcs, compute_tidal=compute_tidal,
                                             n_steps=n_steps, p_surf_ratio=p_surf_ratio)
    else:
        ec, cs2_c = eos.eps_and_cs2_vec(pcs)
        ec_g = ec * KAPPA
        pc_g = pcs * KAPPA
        frac0 = 1.0e-6
        dp0 = pcs * frac0
        r_f = np.sqrt(3.0 * dp0 / np.maximum(2.0 * np.pi * (ec + pcs) * (ec_g + 3.0 * pc_g), 1e-30))
        m_f = (4.0 * np.pi / 3.0) * ec_g * (r_f ** 3)
        y_f = 2.0 - (4.0 * np.pi / 7.0) * (5.0 * ec_g + 9.0 * pc_g + (ec_g + pc_g) / cs2_c) * (r_f ** 2)
        p_cur = pcs * (1.0 - frac0)
        p_surf = np.maximum(eos._p_work[0] * 1.05, pcs * p_surf_ratio)
        s_end_all = np.sqrt(np.maximum(-np.log(p_surf / pcs), 1e-6))

        for p_tr, e_out, e_in in sorted(eos.transitions, key=lambda x: x[0], reverse=True):
            active = (p_cur > p_tr * (1.0 + 1e-6)) & (p_tr > p_surf)
            if np.any(active):
                p_hi = p_tr * (1.0 + 1e-6)
                s0_a = np.sqrt(np.maximum(-np.log(p_cur[active] / pcs[active]), 1e-12))
                s1_a = np.sqrt(np.maximum(-np.log(p_hi / pcs[active]), 1e-12))
                frac = float(np.max((s1_a - s0_a) / s_end_all[active]))
                ns = max(20, int(math.ceil(n_steps * frac)))
                ra, ma, ya = _rk4_general_vec(eos, r_f[active], m_f[active], y_f[active],
                                              s0_a, s1_a, pcs[active], ns, compute_tidal=compute_tidal)
                if compute_tidal:
                    # Exact Damour-Nagar / Postnikov density-discontinuity jump in y(r)
                    de_g = (e_in - e_out) * KAPPA
                    pt_g = p_tr * KAPPA
                    ya = ya - 4.0 * np.pi * (ra ** 3) * de_g / np.maximum(ma + 4.0 * np.pi * (ra ** 3) * pt_g, 1e-18)
                r_f[active], m_f[active], y_f[active] = ra, ma, ya
                p_cur[active] = p_tr * (1.0 - 1e-6)

        s0_f = np.sqrt(np.maximum(-np.log(p_cur / pcs), 1e-12))
        frac = float(np.max((s_end_all - s0_f) / s_end_all))
        ns = max(40, int(math.ceil(n_steps * frac)))
        r_f, m_f, y_f = _rk4_general_vec(eos, r_f, m_f, y_f, s0_f, s_end_all, pcs, ns, compute_tidal=compute_tidal)

    M_msun = m_f / R_SUN_KM
    C = m_f / np.maximum(r_f, 1e-12)
    if compute_tidal:
        yR = y_f
        om2c = np.maximum(1.0 - 2.0 * C, 1e-12)
        num = 1.6 * (C ** 5) * (om2c ** 2) * (2.0 + 2.0 * C * (yR - 1.0) - yR)
        den = (2.0 * C * (6.0 - 3.0 * yR + 3.0 * C * (5.0 * yR - 8.0))
               + 4.0 * (C ** 3) * (13.0 - 11.0 * yR + C * (3.0 * yR - 2.0) + 2.0 * (C ** 2) * (1.0 + yR))
               + 3.0 * (om2c ** 2) * (2.0 - yR + 2.0 * C * (yR - 1.0)) * np.log(om2c))
        k2 = np.where(np.abs(den) > 1e-30, num / np.where(np.abs(den) > 1e-30, den, 1.0), np.nan)
        Lam = (2.0 / 3.0) * k2 / np.maximum(C ** 5, 1e-30)
    else:
        Lam = np.full(len(pcs), np.nan)

    cs2_max = np.array([eos.max_cs2_below_p(pc) for pc in pcs])
    return {"M": M_msun, "R": r_f, "Lambda": Lam, "eps_c": ec, "p_c": pcs, "cs2_max": cs2_max}


def solve_mr_sequence(eos, pc_min=8.0, pc_max=2200.0, n_pts=40, compute_tidal=True, n_steps=160,
                      refine_peak=True, p_surf_ratio=1e-11, exact_lookup=False):
    pc_max = min(pc_max, float(eos.p[-1]) * (0.98 if exact_lookup else 0.95))
    if pc_max <= pc_min * 1.1:
        return None
    pcs = np.geomspace(pc_min, pc_max, n_pts)
    b = solve_tov_batch(eos, pcs, compute_tidal=compute_tidal, n_steps=n_steps,
                        p_surf_ratio=p_surf_ratio, exact_lookup=exact_lookup)
    ok = np.isfinite(b["M"]) & np.isfinite(b["R"]) & (b["M"] > 0.05) & (b["R"] > 3.0) & (b["R"] < 30.0)
    if np.sum(ok) < 4:
        return None
    Ms, Rs, Lams, ecs, pcs_v, cs2s = (b["M"][ok], b["R"][ok], b["Lambda"][ok],
                                      b["eps_c"][ok], b["p_c"][ok], b["cs2_max"][ok])
    imax = int(np.argmax(Ms))
    if refine_peak:
        i_lo, i_hi = max(0, imax - 1), min(len(Ms) - 1, imax + 1)
        if i_hi > i_lo:
            pc_ref = np.geomspace(pcs_v[i_lo], pcs_v[i_hi], 10)[1:-1]
            br = solve_tov_batch(eos, pc_ref, compute_tidal=compute_tidal, n_steps=n_steps,
                                 p_surf_ratio=p_surf_ratio, exact_lookup=exact_lookup)
            Ms = np.concatenate([Ms, br["M"]])
            Rs = np.concatenate([Rs, br["R"]])
            Lams = np.concatenate([Lams, br["Lambda"]])
            ecs = np.concatenate([ecs, br["eps_c"]])
            pcs_v = np.concatenate([pcs_v, br["p_c"]])
            cs2s = np.concatenate([cs2s, br["cs2_max"]])
            order = np.argsort(pcs_v)
            Ms, Rs, Lams, ecs, pcs_v, cs2s = Ms[order], Rs[order], Lams[order], ecs[order], pcs_v[order], cs2s[order]
            imax = int(np.argmax(Ms))

    M_st, R_st, Lam_st = Ms[:imax + 1], Rs[:imax + 1], Lams[:imax + 1]
    ec_st, pc_st, cs2_st = ecs[:imax + 1], pcs_v[:imax + 1], cs2s[:imax + 1]
    keep = [0]
    for i in range(1, len(M_st)):
        if M_st[i] > M_st[keep[-1]]:
            keep.append(i)
    keep = np.array(keep)
    return {
        "M": M_st[keep], "R": R_st[keep], "Lambda": Lam_st[keep],
        "eps_c": ec_st[keep], "p_c": pc_st[keep], "cs2_max": cs2_st[keep],
        "M_TOV": float(M_st[imax]), "R_TOV": float(R_st[imax]),
        "eps_c_TOV": float(ec_st[imax]), "cs2_max_TOV": float(cs2_st[imax]),
    }


def eval_at_mass(seq, M_target):
    if seq is None or M_target < seq["M"][0] or M_target > seq["M_TOV"]:
        return None
    R = float(np.interp(M_target, seq["M"], seq["R"]))
    if np.all(np.isfinite(seq["Lambda"])):
        Lam = float(np.exp(np.interp(M_target, seq["M"], np.log(np.maximum(seq["Lambda"], 1e-12)))))
    else:
        Lam = float("nan")
    return {
        "R": R, "Lambda": Lam,
        "eps_c": float(np.interp(M_target, seq["M"], seq["eps_c"])),
        "p_c": float(np.interp(M_target, seq["M"], seq["p_c"])),
        "cs2_max": float(np.interp(M_target, seq["M"], seq["cs2_max"])),
    }


# =============================================================================
# 2. Read et al. (2009, arXiv:0812.2163) SLy Crust & Piecewise-Polytrope EOSs
# =============================================================================
READ09_CRUST = [
    (6.80110e-09, 1.58425, 2.44034e+07),
    (1.06186e-06, 1.28733, 3.78358e+11),
    (5.32697e+01, 0.62223, 2.62780e+12),
    (3.99874e-08, 1.35692, None),
]


def build_read09_eos(log10_p1_cgs, g1, g2, g3, name="Read09"):
    rho1, rho2 = 10.0 ** 14.7, 10.0 ** 15.0
    p1_geom = (10.0 ** log10_p1_cgs) / (C_CGS ** 2)
    K1 = p1_geom / (rho1 ** g1)
    K2 = p1_geom / (rho1 ** g2)
    K3 = (K2 * (rho2 ** g2)) / (rho2 ** g3)
    Kc, gc, _ = READ09_CRUST[3]
    rho0 = (Kc / K1) ** (1.0 / (g1 - gc))
    segs = [
        (1.0e5, READ09_CRUST[0][2], READ09_CRUST[0][0], READ09_CRUST[0][1]),
        (READ09_CRUST[0][2], READ09_CRUST[1][2], READ09_CRUST[1][0], READ09_CRUST[1][1]),
        (READ09_CRUST[1][2], READ09_CRUST[2][2], READ09_CRUST[2][0], READ09_CRUST[2][1]),
        (READ09_CRUST[2][2], rho0, Kc, gc),
        (rho0, rho1, K1, g1),
        (rho1, rho2, K2, g2),
        (rho2, 6.0e15, K3, g3),
    ]
    a_list = [0.0]
    for i in range(1, len(segs)):
        rb = segs[i][0]
        _, _, Kp, gp = segs[i - 1]
        _, _, Kc_, gc_ = segs[i]
        eps_prev = (1.0 + a_list[-1]) * rb + Kp * (rb ** gp) / (gp - 1.0)
        a_list.append(eps_prev / rb - 1.0 - Kc_ * (rb ** (gc_ - 1.0)) / (gc_ - 1.0))
    eps_all, p_all = [], []
    for i, (r0, r1, Ki, gi) in enumerate(segs):
        rg = np.geomspace(r0, r1, 60 if i >= 3 else 25)
        if i > 0:
            rg = rg[1:]
        pg_g = Ki * (rg ** gi)
        eg_g = (1.0 + a_list[i]) * rg + pg_g / (gi - 1.0)
        eps_all.append(eg_g / MEV_FM3_TO_G_CM3)
        p_all.append(pg_g / MEV_FM3_TO_G_CM3)
    return TabulatedEOS(np.concatenate(eps_all), np.concatenate(p_all), name=name)


def build_sly_crust_up_to_n(n_max=0.5 * N0_SAT):
    rho_max = n_max * (M_N_MEV / (C_CGS ** 2)) * 1.602176634e-6 * 1e39
    segs = [
        (1.0e5, READ09_CRUST[0][2], READ09_CRUST[0][0], READ09_CRUST[0][1]),
        (READ09_CRUST[0][2], READ09_CRUST[1][2], READ09_CRUST[1][0], READ09_CRUST[1][1]),
        (READ09_CRUST[1][2], READ09_CRUST[2][2], READ09_CRUST[2][0], READ09_CRUST[2][1]),
        (READ09_CRUST[2][2], rho_max, READ09_CRUST[3][0], READ09_CRUST[3][1]),
    ]
    a_list = [0.0]
    for i in range(1, len(segs)):
        rb = segs[i][0]
        _, _, Kp, gp = segs[i - 1]
        _, _, Kc_, gc_ = segs[i]
        eps_prev = (1.0 + a_list[-1]) * rb + Kp * (rb ** gp) / (gp - 1.0)
        a_list.append(eps_prev / rb - 1.0 - Kc_ * (rb ** (gc_ - 1.0)) / (gc_ - 1.0))
    eps_all, p_all, n_all = [], [], []
    m_b_g = (M_N_MEV * 1.602176634e-6) / (C_CGS ** 2)
    for i, (r0, r1, Ki, gi) in enumerate(segs):
        rg = np.geomspace(r0, r1, 40 if i == 3 else 25)
        if i > 0:
            rg = rg[1:]
        pg_g = Ki * (rg ** gi)
        eg_g = (1.0 + a_list[i]) * rg + pg_g / (gi - 1.0)
        eps_all.append(eg_g / MEV_FM3_TO_G_CM3)
        p_all.append(pg_g / MEV_FM3_TO_G_CM3)
        n_all.append(rg / m_b_g / 1.0e39)
    return np.concatenate(eps_all), np.concatenate(p_all), np.concatenate(n_all)


CRUST_E, CRUST_P, CRUST_N = build_sly_crust_up_to_n(0.5 * N0_SAT)
E_HALF, P_HALF, N_HALF = float(CRUST_E[-1]), float(CRUST_P[-1]), float(CRUST_N[-1])
# Exact chiEFT polytrope exponents matching Hebeler+13 / Kurkela-Malik26 at 1.1 n0: p_L in [2.163, 3.542] MeV/fm^3
G_SOFT = float(np.log(2.163 / P_HALF) / np.log(1.1 / 0.5))
G_STIFF = float(np.log(3.542 / P_HALF) / np.log(1.1 / 0.5))


# =============================================================================
# 3. Konstantinou & Morsink (2022, arXiv:2206.12515) Spin-Oblateness QURs
#    & Published 2024-2026 Observational Likelihoods
# =============================================================================
KM_FWD_OMEGAK = [0.552, 3.304, -35.211, 180.61, -326.48]
KM_FWD_R = [-15.496, 442.60, -4945.62, 23458.06, -40544.25]
KM_FWD_AR, KM_FWD_BR = 0.203, 0.1611
KM_FWD_M = [-0.0160, 3.123, -20.721, 41.202, -6.464]
KM_FWD_AM = 1.127

KM_INV_OMEGAK2 = [0.9933, 0.4183, -2.328, -17.907, 79.377]
KM_INV_R = [-8.8981, 216.845, -2298.43, 10211.98, -16587.60]
KM_INV_A2, KM_INV_B2 = 0.39998, -0.0058314
KM_INV_M_C = [1.765, -10.985, 11.069, 34.996]
KM_INV_M_O = [1.0, -2.924, 15.305, -9.908]


def km22_forward(M_star, R_star, nu_hz):
    C_star = M_star / R_star
    Omega_star = np.sqrt(GM_SUN_CGS * M_star / ((R_star * 1e5) ** 3))
    Omega_K = Omega_star * sum(a * (C_star ** i) for i, a in enumerate(KM_FWD_OMEGAK))
    Omega_n = (2.0 * np.pi * nu_hz) / Omega_K
    poly_r = 1.0 + sum(a * (C_star ** (i + 1)) for i, a in enumerate(KM_FWD_R))
    log_term = np.log(np.maximum(1.0 - (Omega_n / 1.1) ** 4, 1e-12))
    r_ratio = 1.0 + (np.exp(KM_FWD_AR * Omega_n ** 2) - 1.0 + KM_FWD_BR * (log_term ** 2)) * poly_r
    poly_m = sum(a * (C_star ** i) for i, a in enumerate(KM_FWD_M))
    m_ratio = 1.0 + (np.exp(KM_FWD_AM * Omega_n ** 2) - 1.0) * poly_m
    return M_star * m_ratio, R_star * r_ratio, Omega_n, Omega_K / (2.0 * np.pi)


def km22_inverse(M_rot, R_eq, nu_hz):
    C_e = M_rot / R_eq
    Omega_e = np.sqrt(GM_SUN_CGS * M_rot / ((R_eq * 1e5) ** 3))
    Omega_K2 = Omega_e * sum(b * (C_e ** i) for i, b in enumerate(KM_INV_OMEGAK2))
    Omega_n2 = (2.0 * np.pi * nu_hz) / Omega_K2
    poly_r = 1.0 + sum(b * (C_e ** (i + 1)) for i, b in enumerate(KM_INV_R))
    log_term = np.log(np.maximum(1.0 - (Omega_n2 / 1.1) ** 4, 1e-12))
    r_ratio = 1.0 + (np.exp(KM_INV_A2 * Omega_n2 ** 2) - 1.0 + KM_INV_B2 * (log_term ** 2)) * poly_r
    poly_mc = sum(b * (C_e ** (i + 1)) for i, b in enumerate(KM_INV_M_C))
    poly_mo = sum(d * (Omega_n2 ** (i + 1)) for i, d in enumerate(KM_INV_M_O))
    m_ratio = 1.0 + poly_mo * poly_mc
    return M_rot / m_ratio, R_eq / r_ratio, Omega_n2, Omega_K2 / (2.0 * np.pi)


class SplitNormal:
    """Continuous unimodal two-piece Gaussian calibrated to exact published (Q16, Q50, Q84)."""
    def __init__(self, median, sig_lo, sig_hi, lo=None, hi=None):
        self.m, self.s_lo, self.s_hi = float(median), float(sig_lo), float(sig_hi)
        self.lo, self.hi = lo, hi
        self._calibrate()

    def _cdf_raw(self, x, mu, sL, sR):
        wL, wR = sL / (sL + sR), sR / (sL + sR)
        x = np.asarray(x, dtype=float)
        return np.where(x <= mu, wL * (1.0 + erf((x - mu) / (np.sqrt(2.0) * sL))),
                        wL + wR * erf((x - mu) / (np.sqrt(2.0) * sR)))

    def _calibrate(self):
        targets = np.array([self.m - self.s_lo, self.m, self.m + self.s_hi])
        probs = np.array([0.15865525, 0.5, 0.84134475])
        sol = least_squares(lambda p: self._cdf_raw(targets, p[0], np.exp(p[1]), np.exp(p[2])) - probs,
                            [self.m, math.log(self.s_lo), math.log(self.s_hi)],
                            ftol=1e-15, xtol=1e-15, gtol=1e-15)
        self.mu = float(sol.x[0])
        self.sL, self.sR = float(np.exp(sol.x[1])), float(np.exp(sol.x[2]))
        self.norm = math.sqrt(2.0 / math.pi) / (self.sL + self.sR)

    def cdf_raw(self, x):
        return self._cdf_raw(x, self.mu, self.sL, self.sR)

    def logpdf(self, x):
        x = np.asarray(x, dtype=float)
        z = np.where(x <= self.mu, (x - self.mu) / self.sL, (x - self.mu) / self.sR)
        lp = math.log(self.norm) - 0.5 * (z * z)
        if self.lo is not None:
            lp = np.where(x < self.lo, -1e30, lp)
        if self.hi is not None:
            lp = np.where(x > self.hi, -1e30, lp)
        return lp

    def sample(self, n, rng):
        out, need = [], n
        wL = self.sL / (self.sL + self.sR)
        while need > 0:
            m = int(need * 1.3) + 100
            u = rng.random(m)
            h = np.abs(rng.standard_normal(m))
            x = np.where(u < wL, self.mu - self.sL * h, self.mu + self.sR * h)
            if self.lo is not None:
                x = x[x >= self.lo]
            if self.hi is not None:
                x = x[x <= self.hi]
            out.append(x)
            need -= len(x)
        return np.concatenate(out)[:n]


class ShiftedLogNormal:
    """Smooth C^inf unimodal shifted (or reversed shifted) log-normal matching any (Q16, Q50, Q84) exactly."""
    def __init__(self, median, sig_lo, sig_hi, lo=None, hi=None):
        self.m, self.s_lo, self.s_hi = float(median), float(sig_lo), float(sig_hi)
        self.lo, self.hi = lo, hi
        if self.s_hi < self.s_lo:
            self.sign = -1.0  # left-skewed: shift - x ~ LogNormal(alpha, beta)
            self.beta = math.log(self.s_lo / self.s_hi)
            self.scale = self.s_lo / (math.exp(self.beta) - 1.0)
            self.shift = self.m + self.scale
        else:
            self.sign = +1.0  # right-skewed: x - shift ~ LogNormal(alpha, beta)
            self.beta = math.log(self.s_hi / self.s_lo)
            self.scale = self.s_hi / (math.exp(self.beta) - 1.0)
            self.shift = self.m - self.scale
        self.alpha = math.log(self.scale)

    def cdf_raw(self, x):
        x = np.asarray(x, dtype=float)
        y = self.sign * (x - self.shift)
        z = np.where(y > 0.0, (np.log(np.maximum(y, 1e-300)) - self.alpha) / self.beta, -1e9)
        c = 0.5 * (1.0 + erf(z / math.sqrt(2.0)))
        return c if self.sign > 0 else 1.0 - c

    def logpdf(self, x):
        x = np.asarray(x, dtype=float)
        y = self.sign * (x - self.shift)
        valid = y > 1e-12
        yv = np.where(valid, y, 1.0)
        z = (np.log(yv) - self.alpha) / self.beta
        lp = -np.log(yv) - math.log(self.beta * math.sqrt(2.0 * math.pi)) - 0.5 * (z * z)
        lp = np.where(valid, lp, -1e30)
        if self.lo is not None:
            lp = np.where(x < self.lo, -1e30, lp)
        if self.hi is not None:
            lp = np.where(x > self.hi, -1e30, lp)
        return lp

    def sample(self, n, rng):
        out, need = [], n
        while need > 0:
            m = int(need * 1.3) + 100
            y = np.exp(self.alpha + self.beta * rng.standard_normal(m))
            x = self.shift + self.sign * y
            if self.lo is not None:
                x = x[x >= self.lo]
            if self.hi is not None:
                x = x[x <= self.hi]
            out.append(x)
            need -= len(x)
        return np.concatenate(out)[:n]


PULSARS = {
    "J0437_Stammler26": {"nu_hz": 1.0 / 0.00575745, "M": SplitNormal(1.377, 0.034, 0.038, 1.0, 2.5),
                         "R_eq": SplitNormal(11.345, 0.388, 0.399, 4.43, 16.0)},
    "J0437_Choudhury24": {"nu_hz": 1.0 / 0.00575745, "M": SplitNormal(1.418, 0.037, 0.037, 1.0, 2.5),
                          "R_eq": SplitNormal(11.36, 0.63, 0.95, 4.43, 16.0)},
    "J0437_Miller26a": {"nu_hz": 1.0 / 0.00575745, "M": SplitNormal(1.431, 0.043, 0.043, 1.0, 2.5),
                        "R_eq": ShiftedLogNormal(13.892, 2.069, 1.250, 6.0, 17.0)},
    "J0740_Salmi24": {"nu_hz": 1.0 / 0.0028857, "M": SplitNormal(2.073, 0.069, 0.069, 1.5, 2.5),
                      "R_eq": SplitNormal(12.49, 0.88, 1.28, 6.0, 16.0)},
    "J0740_Dittmann24": {"nu_hz": 1.0 / 0.0028857, "M": SplitNormal(2.08, 0.07, 0.07, 1.5, 2.5),
                         "R_eq": SplitNormal(12.76, 1.02, 1.49, 6.0, 16.0)},
    "J1614_Mauviard26": {"nu_hz": 317.38, "M": SplitNormal(1.937, 0.013, 0.012, 1.8, 2.1),
                         "R_eq": SplitNormal(10.06, 0.87, 1.25, 6.0, 16.0)},
    "J0614_Mauviard25": {"nu_hz": 317.60, "M": SplitNormal(1.444, 0.065, 0.063, 1.0, 2.0),
                         "R_eq": SplitNormal(10.29, 0.86, 1.01, 6.0, 16.0)},
    "J0614_Miller26b": {"nu_hz": 317.60, "M": SplitNormal(1.436, 0.070, 0.072, 1.0, 2.0),
                        "R_eq": SplitNormal(11.157, 1.274, 1.608, 6.0, 16.0)},
    "J0030_Kini26": {"nu_hz": 1.0 / 0.00487, "M": SplitNormal(1.43, 0.17, 0.20, 1.0, 2.2),
                     "R_eq": SplitNormal(12.68, 1.04, 1.31, 6.0, 16.0)},
}

# GW170817 Lambda_1.4 = 190^{+390}_{-120} (90% CI -> 1.64485 sigma, Abbott+18 arXiv:1805.11581)
GW170817_LOGLAM14 = SplitNormal(math.log(190.0), (math.log(190.0) - math.log(70.0)) / 1.64485,
                                (math.log(580.0) - math.log(190.0)) / 1.64485)


# =============================================================================
# 4. Causal Envelope & pQCD Utilities (Hebeler+13, Komoltsev-Kurkela22, KM26)
# =============================================================================
def build_chieft_segment(gamma_eff, n_L=1.1 * N0_SAT):
    ng = np.geomspace(N_HALF, n_L, 40)[1:]
    pg = P_HALF * (ng / N_HALF) ** gamma_eff
    c_lin = (E_HALF - P_HALF / (gamma_eff - 1.0)) / N_HALF
    eg = c_lin * ng + pg / (gamma_eff - 1.0)
    mu_L = (eg[-1] + pg[-1]) / ng[-1]
    return eg, pg, ng, float(eg[-1]), float(pg[-1]), float(mu_L)


def check_pqcd_compatible(eps_m, p_m, n_m, mu_m=None):
    """Komoltsev & Kurkela (2022, arXiv:2111.05350) necessary & sufficient pQCD consistency at mu_H=2.6 GeV."""
    mu_H = 2600.0
    if mu_m is None:
        mu_m = (eps_m + p_m) / n_m
    if mu_m >= mu_H:
        return False
    for n_H, p_H in [(6.14, 2334.0), (6.47, 3823.0), (6.87, 4284.0)]:
        if n_m / mu_m > n_H / mu_H:
            continue
        dp_min = 0.5 * (n_m / mu_m) * (mu_H ** 2 - mu_m ** 2)
        dp_max = 0.5 * (n_H / mu_H) * (mu_H ** 2 - mu_m ** 2)
        if dp_min <= (p_H - p_m) <= dp_max:
            return True
    return False


def build_direct_causal_eos(gamma_eff, delta_eps, cs2_hi=1.0, n_L=1.1 * N0_SAT):
    eg_c, pg_c, _, eL, pL, muL = build_chieft_segment(gamma_eff, n_L=n_L)
    e_j = eL + max(delta_eps, 0.0)
    e_hi = np.geomspace(max(e_j, eL + 1e-6), 3500.0, 220)
    p_hi = pL + cs2_hi * (e_hi - e_j)
    if delta_eps > 1e-6:
        eps_all = np.concatenate([CRUST_E, eg_c, e_hi])
        p_all = np.concatenate([CRUST_P, pg_c, p_hi])
        trs = [(pL, eL, e_j)]
    else:
        eps_all = np.concatenate([CRUST_E, eg_c, e_hi[1:]])
        p_all = np.concatenate([CRUST_P, pg_c, p_hi[1:]])
        trs = []
    eos = TabulatedEOS(eps_all, p_all, transitions=trs)
    eos.meta = {"eL": eL, "pL": pL, "muL": muL, "e_j": e_j, "cs2_hi": cs2_hi}
    return eos


def build_floor_saturator_eos(gamma_eff, p_t, delta_eps2, cs2_1=1.0, cs2_2=1.0, delta_eps1=0.0, n_L=1.1 * N0_SAT):
    eg_c, pg_c, _, eL, pL, _ = build_chieft_segment(gamma_eff, n_L=n_L)
    if p_t <= pL * 1.05:
        return None
    trs = []
    e_j1 = eL + max(delta_eps1, 0.0)
    e_t = e_j1 + (p_t - pL) / cs2_1
    e_seg1 = np.geomspace(max(e_j1, eL + 1e-6), e_t, 70)
    p_seg1 = pL + cs2_1 * (e_seg1 - e_j1)
    if delta_eps1 > 1e-6:
        trs.append((pL, eL, e_j1))
    else:
        e_seg1, p_seg1 = e_seg1[1:], p_seg1[1:]
    e_j2 = e_t + max(delta_eps2, 0.0)
    e_seg2 = np.geomspace(max(e_j2, e_t + 1e-6), 4000.0, 180)
    p_seg2 = p_t + cs2_2 * (e_seg2 - e_j2)
    if delta_eps2 > 1e-6:
        trs.append((p_t, e_t, e_j2))
    else:
        e_seg2, p_seg2 = e_seg2[1:], p_seg2[1:]
    return TabulatedEOS(np.concatenate([CRUST_E, eg_c, e_seg1, e_seg2]),
                        np.concatenate([CRUST_P, pg_c, p_seg1, p_seg2]), transitions=trs)


def _solve_dc_worker(args):
    gamma_eff, de, cs2_hi = args
    eos = build_direct_causal_eos(gamma_eff, de, cs2_hi=cs2_hi)
    seq = solve_mr_sequence(eos, pc_min=8.0, pc_max=2200.0, n_pts=50, compute_tidal=True, n_steps=260)
    if seq is None or seq["M_TOV"] < 1.97:
        return None
    out = {"de": de, "M_TOV": seq["M_TOV"], "R_TOV": seq["R_TOV"]}
    for lbl, mt in [("14", 1.4), ("1937", 1.937), ("20", 2.0), ("21", 2.1)]:
        s = eval_at_mass(seq, mt)
        out[f"R_{lbl}"] = s["R"] if s else None
        out[f"Lam_{lbl}"] = s["Lambda"] if s else None
        if lbl == "21" and s:
            m = eos.meta
            ratio = (s["eps_c"] + s["p_c"]) / (m["e_j"] + m["pL"])
            mu_c = m["muL"] * (ratio ** (m["cs2_hi"] / (1.0 + m["cs2_hi"])))
            out["pqcd_21"] = check_pqcd_compatible(s["eps_c"], s["p_c"], (s["eps_c"] + s["p_c"]) / mu_c, mu_c)
    return out


def _effective_cpus():
    n_host = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().strip().split()
            if parts[0] != "max":
                q = max(1, int(float(parts[0]) / float(parts[1])))
                return min(n_host, q)
    except Exception:
        pass
    return min(n_host, 16)


def _solve_floor_worker(args):
    gamma_eff, de1, p_t, cs2_1 = args
    eos0 = build_floor_saturator_eos(gamma_eff, p_t, 0.0, cs2_1=cs2_1, delta_eps1=de1)
    if eos0 is None:
        return None
    seq0 = solve_mr_sequence(eos0, pc_min=8.0, pc_max=2200.0, n_pts=28, compute_tidal=False, n_steps=100, refine_peak=False)
    if seq0 is None or seq0["M_TOV"] < 2.1:
        return None
    lo, hi, best_de2 = 0.0, 700.0, 0.0
    eos_hi = build_floor_saturator_eos(gamma_eff, p_t, hi, cs2_1=cs2_1, delta_eps1=de1)
    seq_hi = solve_mr_sequence(eos_hi, pc_min=8.0, pc_max=2500.0, n_pts=26, compute_tidal=False, n_steps=95, refine_peak=False)
    if seq_hi is not None and seq_hi["M_TOV"] >= 2.1:
        lo, hi, best_de2 = hi, 1400.0, hi
    for _ in range(10):
        mid = 0.5 * (lo + hi)
        eos_m = build_floor_saturator_eos(gamma_eff, p_t, mid, cs2_1=cs2_1, delta_eps1=de1)
        seq_m = solve_mr_sequence(eos_m, pc_min=8.0, pc_max=2500.0, n_pts=26, compute_tidal=False, n_steps=95, refine_peak=False)
        if seq_m is not None and seq_m["M_TOV"] >= 2.1:
            lo, best_de2 = mid, mid
        else:
            hi = mid
    eos_f = build_floor_saturator_eos(gamma_eff, p_t, best_de2, cs2_1=cs2_1, delta_eps1=de1)
    seq_f = solve_mr_sequence(eos_f, pc_min=8.0, pc_max=2500.0, n_pts=40, compute_tidal=True, n_steps=140)
    if seq_f is None or seq_f["M_TOV"] < 2.1:
        return None
    s14, s21 = eval_at_mass(seq_f, 1.4), eval_at_mass(seq_f, 2.1)
    if s14 is None or s21 is None:
        return None
    return {"R_14": s14["R"], "Lam_14": s14["Lambda"], "R_21": s21["R"], "M_TOV": seq_f["M_TOV"]}


def _random_causal_worker(seed):
    rng = np.random.default_rng(seed)
    gamma_eff = rng.uniform(G_SOFT, G_STIFF)
    eg_c, pg_c, _, eL, pL, _ = build_chieft_segment(gamma_eff)
    eps_pts, p_pts, trs = [eL], [pL], []
    cur_e, cur_p = eL, pL
    e_breaks = np.append(np.sort(np.exp(rng.uniform(np.log(eL + 5.0), np.log(2500.0), 5))), 3500.0)
    for idx, eb in enumerate(e_breaks):
        if eb <= cur_e + 1.0:
            continue
        if idx < 3 and rng.random() < 0.30 and (eb - cur_e) > 10.0:
            de_jump = rng.uniform(5.0, min(350.0, eb - cur_e - 2.0))
            if de_jump > 2.0:
                trs.append((cur_p, cur_e, cur_e + de_jump))
                cur_e += de_jump
                eps_pts.append(cur_e)
                p_pts.append(cur_p)
            if cur_e >= eb - 1.0:
                continue
        cs2 = rng.uniform(0.65, 1.0) if (idx >= 3 and rng.random() < 0.45) else rng.uniform(0.05, 1.0)
        e_seg = np.linspace(cur_e, eb, 25)[1:]
        p_seg = cur_p + cs2 * (e_seg - cur_e)
        eps_pts.extend(e_seg.tolist())
        p_pts.extend(p_seg.tolist())
        cur_e, cur_p = float(e_seg[-1]), float(p_seg[-1])
    eos = TabulatedEOS(np.concatenate([CRUST_E, eg_c[:-1], eps_pts]),
                       np.concatenate([CRUST_P, pg_c[:-1], p_pts]), transitions=trs)
    seq = solve_mr_sequence(eos, pc_min=8.0, pc_max=2200.0, n_pts=30, compute_tidal=False, n_steps=105, refine_peak=False)
    if seq is None or seq["M_TOV"] < 2.1:
        return None
    s14, s19, s21 = eval_at_mass(seq, 1.4), eval_at_mass(seq, 1.937), eval_at_mass(seq, 2.1)
    if s14 is None or s21 is None:
        return None
    # 2-point tidal bracket around 1.4 Msun
    i14 = int(np.searchsorted(seq["M"], 1.4))
    pcs14 = seq["p_c"][max(0, i14 - 1):min(len(seq["M"]), i14 + 1)]
    bt = solve_tov_batch(eos, pcs14, compute_tidal=True, n_steps=105)
    if not np.all(np.isfinite(bt["Lambda"])) or np.any(bt["Lambda"] <= 0):
        return None
    lam14 = float(np.exp(np.interp(1.4, bt["M"], np.log(bt["Lambda"]))))
    return {"R_14": s14["R"], "Lam_14": lam14, "R_1937": s19["R"], "R_21": s21["R"], "has_1pt": len(trs) > 0}


# =============================================================================
# 5. Bayesian EOS Prior & Likelihood Evaluation (PP & CS, N3LO chiEFT + pQCD)
# =============================================================================
def _bayes_eos_worker(args):
    model_type, seed = args
    rng = np.random.default_rng(seed)
    # Mendes+26 (arXiv:2609.00173 Fig. 7) GP-N3LO chiEFT prior at 1.5 n0
    log10_p15 = float(np.clip(rng.normal(34.00, 0.13), 33.68, 34.35))
    p_15 = (10.0 ** log10_p15) / MEV_FM3_TO_DYN_CM2
    gamma_eft = math.log(p_15 / P_HALF) / math.log(3.0)
    n_t = 1.5 * N0_SAT
    ng0 = np.geomspace(N_HALF, n_t, 28)[1:]
    pg0 = P_HALF * (ng0 / N_HALF) ** gamma_eft
    c0 = (E_HALF - P_HALF / (gamma_eft - 1.0)) / N_HALF
    eg0 = c0 * ng0 + pg0 / (gamma_eft - 1.0)
    e_t, p_t = float(eg0[-1]), float(pg0[-1])

    if model_type == "PP":
        g1, g2, g3 = rng.uniform(0.5, 6.0), rng.uniform(0.5, 6.0), rng.uniform(0.5, 5.0)
        n1_r = rng.uniform(2.0, 5.5)
        n2_r = rng.uniform(n1_r + 0.5, 8.3)
        e_cur, p_cur, n_cur = e_t, p_t, n_t
        e_segs, p_segs, n_segs = [CRUST_E, eg0], [CRUST_P, pg0], [CRUST_N, ng0]
        for gs, n_end in [(g1, n1_r * N0_SAT), (g2, n2_r * N0_SAT), (g3, 10.0 * N0_SAT)]:
            if abs(gs - 1.0) < 1e-3:
                gs = 1.001
            ng = np.geomspace(n_cur, n_end, 35)[1:]
            pg = p_cur * (ng / n_cur) ** gs
            cl = (e_cur - p_cur / (gs - 1.0)) / n_cur
            eg = cl * ng + pg / (gs - 1.0)
            e_segs.append(eg); p_segs.append(pg); n_segs.append(ng)
            e_cur, p_cur, n_cur = float(eg[-1]), float(pg[-1]), float(ng[-1])
        eos = TabulatedEOS(np.concatenate(e_segs), np.concatenate(p_segs), n_arr=np.concatenate(n_segs))
    else:
        a1, a2 = rng.uniform(0.1, 1.3), rng.uniform(1.6, 10.0)
        a3 = rng.uniform(0.10, 1.5) * a2
        a4, a5 = rng.uniform(1.6, 30.0), rng.uniform(0.1, 1.0)
        cs2_t = gamma_eft * p_t / (e_t + p_t)
        eps0 = M_N_MEV * N0_SAT
        x_t = e_t / eps0
        sig_t = 1.0 / (1.0 + math.exp(-a5 * (x_t - a4)))
        if abs(1.0 - sig_t) < 1e-5:
            return None
        a6 = (cs2_t - a1 * math.exp(-0.5 * ((x_t - a2) / a3) ** 2) - (1.0 / 3.0) * sig_t) / (1.0 - sig_t)
        e_hi = np.geomspace(e_t, 2800.0, 180)
        x_hi = e_hi / eps0
        cs2_hi = a1 * np.exp(-0.5 * ((x_hi - a2) / a3) ** 2) + a6 + ((1.0 / 3.0) - a6) / (1.0 + np.exp(-a5 * (x_hi - a4)))
        if np.any(cs2_hi < 0.0) or np.any(cs2_hi > 1.0):
            return None
        de = np.diff(e_hi)
        p_hi = np.concatenate([[p_t], p_t + np.cumsum(0.5 * (cs2_hi[:-1] + cs2_hi[1:]) * de)])
        inv_ep = 1.0 / (e_hi + p_hi)
        n_hi = n_t * np.exp(np.concatenate([[0.0], np.cumsum(0.5 * (inv_ep[:-1] + inv_ep[1:]) * de)]))
        eos = TabulatedEOS(np.concatenate([CRUST_E, eg0, e_hi[1:]]),
                           np.concatenate([CRUST_P, pg0, p_hi[1:]]),
                           n_arr=np.concatenate([CRUST_N, ng0, n_hi[1:]]))

    seq = solve_mr_sequence(eos, pc_min=8.0, pc_max=2200.0, n_pts=32, compute_tidal=False, n_steps=80, refine_peak=False)
    if seq is None or seq["M_TOV"] < 1.85 or seq["cs2_max_TOV"] > 1.005:
        return None
    ec_tov, pc_tov = seq["eps_c_TOV"], float(seq["p_c"][-1])
    n_tov = float(np.interp(ec_tov, eos.eps, eos.n))
    if not check_pqcd_compatible(ec_tov, pc_tov, n_tov):
        return None
    s14, s18, s20, s21 = eval_at_mass(seq, 1.4), eval_at_mass(seq, 1.8), eval_at_mass(seq, 2.0), eval_at_mass(seq, 2.1)
    if s14 is None:
        return None
    # Fast 2-point tidal bracket around M = 1.4 Msun (only for surviving causal+pQCD EOSs!)
    i14 = int(np.searchsorted(seq["M"], 1.4))
    pcs14 = seq["p_c"][max(0, i14 - 1):min(len(seq["M"]), i14 + 1)]
    bt = solve_tov_batch(eos, pcs14, compute_tidal=True, n_steps=80)
    if not np.all(np.isfinite(bt["Lambda"])) or np.any(bt["Lambda"] <= 0):
        return None
    lam14 = float(np.exp(np.interp(1.4, bt["M"], np.log(bt["Lambda"]))))

    M_grid = np.linspace(max(1.0, float(seq["M"][0])), seq["M_TOV"], 70)
    R_grid = np.interp(M_grid, seq["M"], seq["R"])
    ll_sp, ll_ns = {}, {}
    for pk, pinfo in PULSARS.items():
        if pk == "J0437_Choudhury24":
            continue
        lp_ns = pinfo["M"].logpdf(M_grid) + pinfo["R_eq"].logpdf(R_grid)
        m_ns = float(np.max(lp_ns))
        ll_ns[pk] = float(m_ns + math.log(float(np.trapezoid(np.exp(lp_ns - m_ns), M_grid)) + 1e-300))
        Mr, Re, _, _ = km22_forward(M_grid, R_grid, pinfo["nu_hz"])
        lp_sp = pinfo["M"].logpdf(Mr) + pinfo["R_eq"].logpdf(Re)
        m_sp = float(np.max(lp_sp))
        ll_sp[pk] = float(m_sp + math.log(float(np.trapezoid(np.exp(lp_sp - m_sp), M_grid)) + 1e-300))
    ll_gw = float(GW170817_LOGLAM14.logpdf(math.log(max(lam14, 1.0))))
    return {
        "model": model_type, "M_TOV": seq["M_TOV"], "R_14": s14["R"], "Lam_14": lam14,
        "R_18": s18["R"] if s18 else None, "R_20": s20["R"] if s20 else None,
        "R_21": s21["R"] if s21 else None, "ll_sp": ll_sp, "ll_ns": ll_ns, "ll_gw": ll_gw,
    }


def weighted_quantiles(vals, weights, qs):
    vals, weights = np.asarray(vals, dtype=float), np.asarray(weights, dtype=float)
    idx = np.argsort(vals)
    v, w = vals[idx], weights[idx]
    return np.interp(qs, np.cumsum(w) / np.sum(w), v)


# =============================================================================
# 6. Microphysical EOS Family Builders (IdylliQ, Zhao-Lattimer, Nucleonic 3-Body)
# =============================================================================
def e3_fermi(k, m):
    if k <= 0.0:
        return 0.0
    E = math.sqrt(k * k + m * m)
    if m == 0.0:
        return (k ** 4) / (8.0 * math.pi ** 2)
    return (k * E * (2.0 * k * k + m * m) - (m ** 4) * math.asinh(k / m)) / (16.0 * math.pi ** 2)


def p3_fermi(k, m):
    if k <= 0.0:
        return 0.0
    E = math.sqrt(k * k + m * m)
    return E * (k ** 3) / (6.0 * math.pi ** 2) - e3_fermi(k, m)


def cap_eos_causal(eps_arr, p_arr, cs2_cap=1.0):
    p_new = p_arr.copy()
    for i in range(1, len(eps_arr)):
        de = eps_arr[i] - eps_arr[i - 1]
        p_new[i] = p_new[i - 1] + min(max(p_arr[i] - p_arr[i - 1], 0.0), cs2_cap * max(de, 0.0))
    return p_new


def build_idylliq_eos(Lambda_mev=360.0, include_hyperons=True, add_nuclear_V=False,
                      L_sym=50.0, gamma1=1.5, causal_cap=True, name="IdylliQ"):
    """Exact charge-neutral IdylliQ EOS (2306.04304, 2410.22758, 2606.00943) with optional V_PNM."""
    Nc, g, B_dn, B_dY = 3.0, 2.0, 2.0 / 3.0, 1.0 / 3.0
    C_sat = B_dn * (Nc ** 3)  # 18
    hc3 = HBAR_C ** 3
    x_sat = brentq(lambda x: (1.0 + x) * math.exp(-x) - (1.0 - 1.0 / C_sat), 1e-6, 5.0)
    k_sat = Nc * Lambda_mev * x_sat
    n_sat_q = g * (k_sat ** 3) / (6.0 * math.pi ** 2 * hc3)

    if add_nuclear_V:
        B_sat, J_sat, T0, T0p = 16.0, 32.5, 34.33, 22.41
        b1 = (L_sym / 3.0 + B_sat - J_sat + T0 - T0p) / (gamma1 - 1.0)
        a1 = J_sat - B_sat - T0 - b1
        def eps_V(n): u = n / N0_SAT; return n * (a1 * u + b1 * (u ** gamma1))
    else:
        def eps_V(n): return 0.0

    k_crust = (6.0 * math.pi ** 2 * hc3 * (0.20 * N0_SAT) / g) ** (1.0 / 3.0)
    k_pre = np.linspace(k_crust, max(k_sat, k_crust * 1.05), 80)
    k_post = k_sat + np.geomspace(1e-3, 1800.0, 280)
    n_list, e_list = [], []
    for ksh in k_pre:
        nB = g * (ksh ** 3) / (6.0 * math.pi ** 2 * hc3)
        n_list.append(nB); e_list.append(g * e3_fermi(ksh, M_N_MEV) / hc3 + eps_V(nB))
    fac_dep = 1.0 - 1.0 / C_sat
    for ksh in k_post:
        x_sh = ksh / (Nc * Lambda_mev)
        x_bu = brentq(lambda xb: fac_dep * (1.0 + xb) - (1.0 + x_sh) * math.exp(xb - x_sh), 0.0, x_sh)
        kbu = Nc * Lambda_mev * x_bu
        dkbu = (ksh * (Nc * Lambda_mev + kbu)) / ((Nc * Lambda_mev + ksh) * kbu)
        E_sh, E_bu = math.sqrt(ksh * ksh + M_N_MEV ** 2), math.sqrt(kbu * kbu + M_N_MEV ** 2)
        dn = (g / (2.0 * math.pi ** 2 * hc3)) * (ksh ** 2 - fac_dep * (kbu ** 2) * dkbu)
        de = (g / (2.0 * math.pi ** 2 * hc3)) * (ksh ** 2 * E_sh - fac_dep * (kbu ** 2) * E_bu * dkbu)
        mu_sh = de / dn
        kY = 0.0
        if include_hyperons and mu_sh > 2.0 * M_LAMBDA_MEV - M_N_MEV:
            gY = lambda ky: 2.0 * math.sqrt(ky * ky + M_LAMBDA_MEV ** 2) - math.sqrt(ky * ky + M_N_MEV ** 2) - mu_sh
            kY = brentq(gY, 0.0, kbu) if gY(kbu) >= 0.0 else kbu
        nB = (g / hc3) * ((1.0 / Nc ** 3) * (1.0 / B_dY - 1.0 / B_dn) * (kY ** 3) / (6.0 * math.pi ** 2)
                          - fac_dep * (kbu ** 3) / (6.0 * math.pi ** 2) + (ksh ** 3) / (6.0 * math.pi ** 2))
        ek = (g / hc3) * ((1.0 / (B_dY * Nc ** 3)) * e3_fermi(kY, M_LAMBDA_MEV)
                          - (1.0 / (B_dn * Nc ** 3)) * e3_fermi(kY, M_N_MEV)
                          - fac_dep * e3_fermi(kbu, M_N_MEV) + e3_fermi(ksh, M_N_MEV))
        n_list.append(nB); e_list.append(ek + eps_V(nB))

    n_arr, e_arr = np.array(n_list), np.array(e_list)
    p_arr = np.gradient(e_arr, n_arr) * n_arr - e_arr
    idx_ok = np.where((p_arr > CRUST_P[-1] * 1.02) & (e_arr > CRUST_E[-1] * 1.005))[0]
    if len(idx_ok) < 20:
        return None
    i0 = idx_ok[0]
    ec, pc, nc = e_arr[i0:], p_arr[i0:].copy(), n_arr[i0:]
    for j in range(1, len(pc)):
        if pc[j] <= pc[j - 1]:
            pc[j] = pc[j - 1] * (1.0 + 1e-9)
    if causal_cap:
        pc = cap_eos_causal(ec, pc, 1.0)
    eos = TabulatedEOS(np.concatenate([CRUST_E, ec]), np.concatenate([CRUST_P, pc]),
                       n_arr=np.concatenate([CRUST_N, nc]), name=name)
    eos.meta = {"n_sat_over_n0": float(n_sat_q / N0_SAT)}
    return eos


def build_zhao_lattimer_eos(rho_t=0.30, Lambda_qcd=800.0, L=32.0, gamma1=1.75,
                            J=32.5, K=230.0, BE=16.0, name="ZL_Qyk"):
    """Exact Zhao-Lattimer beta-equilibrated quarkyonic EOS (PRD 102, 023021 [2020]; Kalita+25 arXiv:2510.23405 Eqs. 1-19)."""
    hc, hc3 = HBAR_C, HBAR_C ** 3
    Th, Thp, Thpp, T0, T0p = 21.79, 14.34, -5.030, 34.33, 22.41
    gamma = (K / 9.0 - Thpp) / (Th - Thp + BE)
    if gamma <= 1.05 or abs(gamma1 - 1.0) < 0.05:
        return None
    b0 = (K / 9.0 - Thpp) / (gamma * (gamma - 1.0))
    a0 = -BE - Th - b0
    b1 = (L / 3.0 + BE - J + T0 - T0p) / (gamma1 - 1.0)
    a1 = J - BE - T0 - b1

    def V_and_derivs(rn, rp):
        r = rn + rp
        if r <= 1e-12:
            return 0.0, 0.0, 0.0
        u, x = r / N0_SAT, rp / r
        f0, f1 = 4.0 * x * (1.0 - x), (1.0 - 2.0 * x) ** 2
        g0, g1 = a0 * u + b0 * (u ** gamma), a1 * u + b1 * (u ** gamma1)
        E_pot = r * (f0 * g0 + f1 * g1)
        dE_dr = f0 * (2.0 * a0 * u + (gamma + 1.0) * b0 * (u ** gamma)) + f1 * (2.0 * a1 * u + (gamma1 + 1.0) * b1 * (u ** gamma1))
        dE_dx_r = 4.0 * (1.0 - 2.0 * x) * (g0 - g1)
        return E_pot, dE_dr - x * dE_dx_r, dE_dr + (1.0 - x) * dE_dx_r

    def solve_had(rB):
        def eq_x(x):
            rp, rn = x * rB, (1.0 - x) * rB
            kfn, kfp = hc * (3.0 * math.pi ** 2 * rn) ** (1.0 / 3.0), hc * (3.0 * math.pi ** 2 * rp) ** (1.0 / 3.0)
            _, dEn, dEp = V_and_derivs(rn, rp)
            mue = math.sqrt(M_N_MEV ** 2 + kfn ** 2) + dEn - (math.sqrt(M_P_MEV ** 2 + kfp ** 2) + dEp)
            if mue <= M_E_MEV:
                return rp
            re = (math.sqrt(mue ** 2 - M_E_MEV ** 2) ** 3) / (3.0 * math.pi ** 2 * hc3)
            rmu = (math.sqrt(mue ** 2 - M_MU_MEV ** 2) ** 3) / (3.0 * math.pi ** 2 * hc3) if mue > M_MU_MEV else 0.0
            return rp - (re + rmu)
        try:
            xs = brentq(eq_x, 1e-6, 0.499, xtol=1e-10)
        except Exception:
            return None
        rp, rn = xs * rB, (1.0 - xs) * rB
        kfn, kfp = hc * (3.0 * math.pi ** 2 * rn) ** (1.0 / 3.0), hc * (3.0 * math.pi ** 2 * rp) ** (1.0 / 3.0)
        Ep, dEn, dEp = V_and_derivs(rn, rp)
        mun, mup = math.sqrt(M_N_MEV ** 2 + kfn ** 2) + dEn, math.sqrt(M_P_MEV ** 2 + kfp ** 2) + dEp
        mue = mun - mup
        kfe, kfmu = math.sqrt(max(mue ** 2 - M_E_MEV ** 2, 0.0)), math.sqrt(max(mue ** 2 - M_MU_MEV ** 2, 0.0))
        re, rmu = (kfe ** 3) / (3.0 * math.pi ** 2 * hc3), (kfmu ** 3) / (3.0 * math.pi ** 2 * hc3)
        eps = 2.0 * (e3_fermi(kfn, M_N_MEV) + e3_fermi(kfp, M_P_MEV) + e3_fermi(kfe, M_E_MEV) + e3_fermi(kfmu, M_MU_MEV)) / hc3 + Ep
        P = mun * rn + mup * rp + mue * (re + rmu) - eps
        return {"kfn": kfn, "kfp": kfp, "mun": mun, "mup": mup, "eps": eps, "P": P}

    st = solve_had(rho_t)
    if st is None:
        return None
    ktn, ktp = st["kfn"], st["kfp"]
    m_d, m_u = (2.0 / 3.0) * st["mun"] - (1.0 / 3.0) * st["mup"], (2.0 / 3.0) * st["mup"] - (1.0 / 3.0) * st["mun"]
    if m_d <= 0.0 or m_u <= 0.0:
        return None

    r_list, e_list, p_list = [], [], []
    for rb in np.geomspace(0.5 * N0_SAT, rho_t, 50):
        sh = solve_had(rb)
        if sh is None:
            return None
        r_list.append(rb); e_list.append(sh["eps"]); p_list.append(sh["P"])

    def shell_props(kf, kt, mn):
        if kf <= kt:
            k0, dk0 = 0.0, 0.0
        else:
            k0 = (kf - kt) * (1.0 + (Lambda_qcd ** 2) / (kf * kt))
            dk0 = 1.0 + (Lambda_qcd ** 2) / (kf * kf)
        if k0 >= kf:
            return None
        ri = (kf ** 3 - k0 ** 3) / (3.0 * math.pi ** 2 * hc3)
        dr = (kf ** 2 - k0 ** 2 * dk0) / (math.pi ** 2 * hc3)
        if ri <= 0.0 or dr <= 1e-12:
            return None
        dE = (kf ** 2 * math.sqrt(kf * kf + mn * mn) - k0 ** 2 * math.sqrt(k0 * k0 + mn * mn) * dk0) / (math.pi ** 2 * hc3)
        ek = 2.0 * (e3_fermi(kf, mn) - e3_fermi(k0, mn)) / hc3
        return ri, dE / dr, ek

    guess = np.array([ktn * 1.005, ktp * 1.005])
    for rb in np.geomspace(rho_t * 1.005, 1.6, 110):
        def resid(vk):
            kfn, kfp = vk
            if kfn <= ktn * 0.999 or kfp <= ktp * 0.5:
                return np.array([1e6, 1e6])
            pn, pp = shell_props(kfn, ktn, M_N_MEV), shell_props(kfp, ktp, M_P_MEV)
            if pn is None or pp is None:
                return np.array([1e6, 1e6])
            rn, munk, _ = pn; rp, mupk, _ = pp
            _, dEn, dEp = V_and_derivs(rn, rp)
            mun, mup = munk + dEn, mupk + dEp
            mud, muu, mue = (2.0 / 3.0) * mun - (1.0 / 3.0) * mup, (2.0 / 3.0) * mup - (1.0 / 3.0) * mun, mun - mup
            rd = (math.sqrt(max(mud ** 2 - m_d ** 2, 0.0)) ** 3) / (math.pi ** 2 * hc3)
            ru = (math.sqrt(max(muu ** 2 - m_u ** 2, 0.0)) ** 3) / (math.pi ** 2 * hc3)
            re = (math.sqrt(max(mue ** 2 - M_E_MEV ** 2, 0.0)) ** 3) / (3.0 * math.pi ** 2 * hc3)
            rmu = (math.sqrt(max(mue ** 2 - M_MU_MEV ** 2, 0.0)) ** 3) / (3.0 * math.pi ** 2 * hc3)
            return np.array([rb - (rn + rp + (ru + rd) / 3.0), rp + (2.0 * ru - rd) / 3.0 - (re + rmu)])
        sol = root(resid, guess, method="hybr", tol=1e-10)
        if not sol.success or np.linalg.norm(sol.fun) > 1e-6:
            break
        kfn, kfp = sol.x
        pn, pp = shell_props(kfn, ktn, M_N_MEV), shell_props(kfp, ktp, M_P_MEV)
        if pn is None or pp is None:
            break
        rn, munk, ekn = pn; rp, mupk, ekp = pp
        Ep, dEn, dEp = V_and_derivs(rn, rp)
        mun, mup = munk + dEn, mupk + dEp
        mud, muu, mue = (2.0 / 3.0) * mun - (1.0 / 3.0) * mup, (2.0 / 3.0) * mup - (1.0 / 3.0) * mun, mun - mup
        kfd, kfu = math.sqrt(max(mud ** 2 - m_d ** 2, 0.0)), math.sqrt(max(muu ** 2 - m_u ** 2, 0.0))
        kfe, kfmu = math.sqrt(max(mue ** 2 - M_E_MEV ** 2, 0.0)), math.sqrt(max(mue ** 2 - M_MU_MEV ** 2, 0.0))
        rd, ru = (kfd ** 3) / (math.pi ** 2 * hc3), (kfu ** 3) / (math.pi ** 2 * hc3)
        re, rmu = (kfe ** 3) / (3.0 * math.pi ** 2 * hc3), (kfmu ** 3) / (3.0 * math.pi ** 2 * hc3)
        eps = ekn + ekp + Ep + (2.0 * (e3_fermi(kfe, M_E_MEV) + e3_fermi(kfmu, M_MU_MEV))
                                + 6.0 * (e3_fermi(kfd, m_d) + e3_fermi(kfu, m_u))) / hc3
        P = mun * rn + mup * rp + mue * (re + rmu) + mud * rd + muu * ru - eps
        if P <= p_list[-1]:
            return None
        r_list.append(rb); e_list.append(eps); p_list.append(P)
        guess = sol.x

    if len(r_list) < 65:
        return None
    r_arr, e_arr, p_arr = np.array(r_list), np.array(e_list), np.array(p_list)
    idx_ok = np.where((p_arr > CRUST_P[-1] * 1.02) & (e_arr > CRUST_E[-1] * 1.002))[0]
    if len(idx_ok) < 45:
        return None
    i0 = idx_ok[0]
    return TabulatedEOS(np.concatenate([CRUST_E, e_arr[i0:]]), np.concatenate([CRUST_P, p_arr[i0:]]),
                        n_arr=np.concatenate([CRUST_N, r_arr[i0:]]), name=name)


def build_nucleonic_3body_eos(p_n0, p_15n0, mode="contact", causal_cap=True, name="Nuc3B"):
    """Nucleonic 2-body + repulsive 3-body contact (2606.00943 Sec 2.1) & ChEFTex cubic (2407.09446 App B)."""
    hc, hc3 = HBAR_C, HBAR_C ** 3
    n_grid = np.geomspace(0.5 * N0_SAT, 2.0, 220)
    u_grid = n_grid / N0_SAT
    if mode == "contact":
        def kin_ep(nv):
            kf = hc * (3.0 * math.pi ** 2 * nv) ** (1.0 / 3.0)
            return 2.0 * e3_fermi(kf, M_N_MEV) / hc3, 2.0 * p3_fermi(kf, M_N_MEV) / hc3
        _, pk1 = kin_ep(N0_SAT)
        _, pk15 = kin_ep(1.5 * N0_SAT)
        c2, c3 = np.linalg.solve([[1.0, 2.0], [2.25, 6.75]], [p_n0 - pk1, p_15n0 - pk15])
        if c3 <= 0.0:
            return None
        e_arr = np.empty_like(n_grid)
        p_arr = np.empty_like(n_grid)
        for i, nv in enumerate(n_grid):
            ek, pk = kin_ep(nv)
            u = nv / N0_SAT
            e_arr[i] = ek + c2 * (u ** 2) + c3 * (u ** 3)
            p_arr[i] = pk + c2 * (u ** 2) + 2.0 * c3 * (u ** 3)
    else:
        c0, c1, c2, c3 = np.linalg.solve(
            [[-1.0, 0.0, 0.25, 0.25], [-1.0, 0.0, 1.0, 2.0], [-1.0, 0.0, 2.25, 6.75], [1.0, 0.5, 0.25, 0.125]],
            [P_HALF, p_n0, p_15n0, E_HALF]
        )
        if c3 <= 0.0:
            return None
        e_arr = c0 + c1 * u_grid + c2 * (u_grid ** 2) + c3 * (u_grid ** 3)
        p_arr = -c0 + c2 * (u_grid ** 2) + 2.0 * c3 * (u_grid ** 3)

    idx_ok = np.where((p_arr > P_HALF * 1.02) & (e_arr > E_HALF * 1.002))[0]
    if len(idx_ok) < 25:
        return None
    i0 = idx_ok[0]
    ec, pc, nc = e_arr[i0:], p_arr[i0:], n_grid[i0:]
    if np.any(np.diff(pc) <= 0.0):
        return None
    cs2_raw = np.gradient(pc, ec)
    if causal_cap:
        pc = cap_eos_causal(ec, pc, 1.0)
    eos = TabulatedEOS(np.concatenate([CRUST_E, ec]), np.concatenate([CRUST_P, pc]),
                       n_arr=np.concatenate([CRUST_N, nc]), name=name)
    eos.meta = {"p_n0": p_n0, "p_15n0": p_15n0, "raw_cs2_arr": cs2_raw, "raw_p_arr": p_arr[i0:]}
    return eos


def score_eos_multi(M_grid, R_grid, lam14):
    sc_defs = {
        "S1_XPSI": ["J0437_Stammler26", "J0740_Salmi24", "J1614_Mauviard26", "J0614_Mauviard25", "J0030_Kini26"],
        "S3_noJ1614": ["J0437_Stammler26", "J0740_Salmi24", "J0614_Mauviard25", "J0030_Kini26"],
        "S4a_IM": ["J0437_Miller26a", "J0740_Dittmann24", "J0614_Miller26b", "J0030_Kini26"],
    }
    ll_p = {}
    for pk in set(sum(sc_defs.values(), [])):
        pinfo = PULSARS[pk]
        Mr, Re, _, _ = km22_forward(M_grid, R_grid, pinfo["nu_hz"])
        lp = pinfo["M"].logpdf(Mr) + pinfo["R_eq"].logpdf(Re)
        mx = float(np.max(lp))
        ll_p[pk] = float(mx + math.log(float(np.trapezoid(np.exp(lp - mx), M_grid)) + 1e-300))
    ll_gw = float(GW170817_LOGLAM14.logpdf(math.log(max(lam14, 1.0))))
    return {sc: float(sum(ll_p[p] for p in plist) + ll_gw) for sc, plist in sc_defs.items()}


def eval_eos_record(eos, family, label=None, exact_lookup=False, p_surf_ratio=1e-11,
                    pc_min=8.0, n_pts=48, n_steps=180):
    if eos is None:
        return None
    seq = solve_mr_sequence(eos, pc_min=pc_min, pc_max=2200.0, n_pts=n_pts, compute_tidal=True,
                            n_steps=n_steps, p_surf_ratio=p_surf_ratio, exact_lookup=exact_lookup)
    if seq is None or seq["M_TOV"] < 1.35:
        return None
    s14, s21 = eval_at_mass(seq, 1.4), eval_at_mass(seq, 2.1)
    if s14 is None:
        return None
    M_grid = np.linspace(max(1.0, float(seq["M"][0])), seq["M_TOV"], 85)
    R_grid = np.interp(M_grid, seq["M"], seq["R"])
    lls = score_eos_multi(M_grid, R_grid, s14["Lambda"])
    raw_cs2_21 = None
    if s21 is not None and "raw_cs2_arr" in eos.meta:
        raw_cs2_21 = float(np.interp(s21["p_c"], eos.meta["raw_p_arr"], eos.meta["raw_cs2_arr"]))
    elif s21 is not None and "cs2_grid" in eos.meta:
        cg = eos.meta["cs2_grid"]
        mask = eos.p <= s21["p_c"]
        cs2_at_pc = float(np.interp(s21["p_c"], eos.p, cg))
        raw_cs2_21 = max(float(np.max(cg[mask])) if np.any(mask) else 0.0, cs2_at_pc)
    return {
        "name": label or eos.name, "family": family, "M_TOV": seq["M_TOV"], "R_TOV": seq["R_TOV"],
        "R_14": s14["R"], "R_21": s21["R"] if s21 else None,
        "dR": (s14["R"] - s21["R"]) if s21 else None, "Lam_14": s14["Lambda"],
        "cs2_21": raw_cs2_21 if raw_cs2_21 is not None else (s21["cs2_max"] if s21 else None),
        "lls": lls, "meta": getattr(eos, "meta", {}), "seq": seq,
    }



# =============================================================================
# 6B. Official CompOSE Tabulated EOSs (QHC21, QHC21T, Togashi) & ChEFTex(H24)
# =============================================================================
# Official CompOSE Cold Beta-Equilibrated EOS Tables (n_B [fm^-3], eps [MeV/fm^3], P [MeV/fm^3]):
#   QHC21  A_chi..D_chi : CompOSE IDs 240-243 (https://compose.obspm.fr/eos/240..243; Kojo, Baym & Hatsuda 2022, 2111.11919)
#   QHC21T A_T..D_T     : CompOSE IDs 236-239 (https://compose.obspm.fr/eos/236..239; Kojo, Baym & Hatsuda 2022, 2111.11919)
#   Togashi (TNTYST)    : CompOSE ID 108 (https://compose.obspm.fr/eos/108; Togashi+17, 1702.05324), cold e^-+mu^- beta-eq.
#   ChEFTex(H24)        : Reconstructed dynamically from COMPOSE_QHC21_LOW (n_B <= 1.5 n0) + Hensh+24 (2407.09446 App. B) cubic fit.
COMPOSE_QHC21_LOW = [
    (7.59e-11,7.06234e-08,4.18995e-13), (8.393184e-11,7.8097e-08,4.96204e-13), (9.281376e-11,8.63615e-08,5.87635e-13),
    (1.026357e-10,9.55005e-08,6.95637e-13), (1.134968e-10,1.05607e-07,8.22839e-13), (1.255072e-10,1.16782e-07,9.73256e-13),
    (1.387888e-10,1.29141e-07,1.1503e-12), (1.534757e-10,1.42807e-07,1.35928e-12), (1.697168e-10,1.57919e-07,1.60535e-12),
    (1.876768e-10,1.74631e-07,1.89503e-12), (2.075376e-10,1.93111e-07,2.23644e-12), (2.294992e-10,2.13547e-07,2.63728e-12),
    (2.537856e-10,2.36145e-07,3.10977e-12), (2.806416e-10,2.61135e-07,3.66367e-12), (3.103392e-10,2.88769e-07,4.31567e-12),
    (3.431808e-10,3.19328e-07,5.07996e-12), (3.794976e-10,3.5312e-07,5.97715e-12), (4.19656e-10,3.90489e-07,7.02974e-12),
    (4.640656e-10,4.31812e-07,8.26146e-12), (5.131744e-10,4.77509e-07,9.70746e-12), (5.6748e-10,5.28041e-07,1.13955e-11),
    (6.275312e-10,5.83921e-07,1.33756e-11), (6.939376e-10,6.45714e-07,1.56853e-11), (7.673728e-10,7.14047e-07,1.8388e-11),
    (8.485776e-10,7.89612e-07,2.15424e-11), (9.38376e-10,8.73173e-07,2.52208e-11), (1.037677e-09,9.65577e-07,2.95184e-11),
    (1.147486e-09,1.06776e-06,3.45139e-11), (1.268917e-09,1.18076e-06,4.03506e-11), (1.403197e-09,1.30571e-06,4.71237e-11),
    (1.551686e-09,1.44389e-06,5.50229e-11), (1.715888e-09,1.59669e-06,6.41907e-11), (1.897472e-09,1.76567e-06,7.48464e-11),
    (2.098272e-09,1.95252e-06,8.72297e-11), (2.320304e-09,2.15915e-06,1.01569e-10), (2.56584e-09,2.38765e-06,1.18248e-10),
    (2.837376e-09,2.64033e-06,1.37512e-10), (3.137632e-09,2.91975e-06,1.59902e-10), (3.469664e-09,3.22875e-06,1.85749e-10),
    (3.836832e-09,3.57044e-06,2.15703e-10), (4.242848e-09,3.9483e-06,2.50328e-10), (4.69184e-09,4.36615e-06,2.903e-10),
    (5.188352e-09,4.82822e-06,3.36582e-10), (5.737392e-09,5.33919e-06,3.89838e-10), (6.344528e-09,5.90424e-06,4.51519e-10),
    (7.015936e-09,6.52909e-06,5.2241e-10), (7.758368e-09,7.22008e-06,6.04359e-10), (8.579376e-09,7.98419e-06,6.98633e-10),
    (9.48728e-09,8.82918e-06,8.07229e-10), (1.049123e-08,9.7636e-06,9.32414e-10), (1.160144e-08,1.07969e-05,1.0761e-09),
    (1.282914e-08,1.19396e-05,1.24197e-09), (1.418675e-08,1.32032e-05,1.43198e-09), (1.568803e-08,1.46006e-05,1.65115e-09),
    (1.734816e-08,1.61458e-05,1.9023e-09), (1.9184e-08,1.78546e-05,2.19121e-09), (2.121408e-08,1.97443e-05,2.52294e-09),
    (2.345904e-08,2.1834e-05,2.90317e-09), (2.59416e-08,2.41448e-05,3.34069e-09), (2.868672e-08,2.67003e-05,3.84088e-09),
    (3.17224e-08,2.95262e-05,4.41668e-09), (3.507936e-08,3.26512e-05,5.07466e-09), (3.879152e-08,3.6107e-05,5.83079e-09),
    (4.289664e-08,3.99286e-05,6.69616e-09), (4.7436e-08,4.41547e-05,7.6875e-09), (5.245584e-08,4.88282e-05,8.82475e-09),
    (5.800672e-08,5.39963e-05,1.01237e-08), (6.414512e-08,5.97115e-05,1.1616e-08), (7.093312e-08,6.60316e-05,1.33182e-08),
    (7.843952e-08,7.30207e-05,1.52726e-08), (8.674016e-08,8.07497e-05,1.75037e-08), (9.59192e-08,8.92968e-05,2.00591e-08),
    (1.060696e-07,9.87487e-05,2.29828e-08), (1.172942e-07,0.000109201,2.63212e-08), (1.297066e-07,0.00012076,3.01488e-08),
    (1.434325e-07,0.000133543,3.45105e-08), (1.586109e-07,0.000147678,3.95134e-08), (1.753952e-07,0.00016331,4.52141e-08),
    (1.939568e-07,0.000180597,5.17426e-08), (2.144816e-07,0.000199715,5.91942e-08), (2.371776e-07,0.000220856,6.77042e-08),
    (2.622768e-07,0.000244235,7.744e-08), (2.90032e-07,0.000270089,8.85305e-08), (3.207232e-07,0.000298681,1.01235e-07),
    (3.546624e-07,0.000330299,1.15694e-07), (3.921952e-07,0.000365265,1.32247e-07), (4.336976e-07,0.000403933,1.51103e-07),
    (4.79592e-07,0.000446696,1.72641e-07), (5.30344e-07,0.000493986,1.97229e-07), (5.864656e-07,0.000546283,2.25237e-07),
    (6.48528e-07,0.000604117,2.57271e-07), (7.171568e-07,0.000668075,2.93699e-07), (7.93048e-07,0.000738806,3.35375e-07),
    (8.769696e-07,0.000817026,3.82772e-07), (9.697728e-07,0.000903529,4.3691e-07), (1.072397e-06,0.000999192,4.98582e-07),
    (1.18588e-06,0.00110498,5.68841e-07), (1.311373e-06,0.00122198,6.49045e-07), (1.450146e-06,0.00135137,7.40208e-07),
    (1.6036e-06,0.00149446,8.44383e-07), (1.773296e-06,0.0016527,9.62699e-07), (1.96096e-06,0.0018277,1.0978e-06),
    (2.168464e-06,0.00202124,1.25138e-06), (2.397936e-06,0.00223527,1.42634e-06), (2.651696e-06,0.00247197,1.62563e-06),
    (2.932304e-06,0.00273375,1.85208e-06), (3.242608e-06,0.00302325,2.11041e-06), (3.58576e-06,0.00334341,2.40349e-06),
    (3.9652e-06,0.00369749,2.73784e-06), (4.384816e-06,0.00408908,3.11718e-06), (4.848832e-06,0.00452215,3.5492e-06),
    (5.361936e-06,0.0050011,4.04009e-06), (5.92936e-06,0.00553078,4.59769e-06), (6.556816e-06,0.00611658,5.23239e-06),
    (7.250672e-06,0.00676444,5.95173e-06), (8.017952e-06,0.00748095,6.7711e-06), (8.866432e-06,0.00827336,7.69904e-06),
    (9.804704e-06,0.00914974,8.75487e-06), (1.084226e-05,0.010119,9.95153e-06), (1.198962e-05,0.0111909,1.13099e-05),
    (1.325838e-05,0.0123764,1.28519e-05), (1.466142e-05,0.0136876,1.45978e-05), (1.621296e-05,0.0151377,1.65819e-05),
    (1.792864e-05,0.0167415,1.88247e-05), (1.982592e-05,0.0185152,2.13725e-05), (2.192384e-05,0.0204769,2.42524e-05),
    (2.4244e-05,0.0226466,2.75175e-05), (2.680944e-05,0.0250462,3.12123e-05), (2.964656e-05,0.0277002,3.539e-05),
    (3.278384e-05,0.0306355,4.01233e-05), (3.625312e-05,0.0338819,4.54632e-05), (4.008944e-05,0.0374725,5.15139e-05),
    (4.433184e-05,0.0414437,5.83336e-05), (4.902304e-05,0.045836,6.60494e-05), (5.421088e-05,0.0506938,7.47495e-05),
    (5.994768e-05,0.0560668,8.45674e-05), (6.629136e-05,0.0620095,9.56477e-05), (7.330656e-05,0.0685822,0.000108118),
    (8.1064e-05,0.075852,0.000122197), (8.96424e-05,0.0838924,0.000138015), (9.912848e-05,0.0927857,0.000155854),
    (0.0001096186,0.102622,0.000175885), (0.0001212187,0.113502,0.000198422), (0.0001340464,0.125535,0.00022373),
    (0.0001482315,0.138844,0.000252108), (0.0001639184,0.153566,0.000284046), (0.000181264,0.169848,0.000320006),
    (0.0002004448,0.187858,0.000360528), (0.0002216576,0.207778,0.000404922), (0.0002451136,0.229811,0.00045347),
    (0.0002710528,0.25418,0.000502222), (0.000299736,0.281133,0.000528489), (0.0003314544,0.310941,0.000552644),
    (0.0003665296,0.343905,0.000577731), (0.0004053168,0.38036,0.000604179), (0.000448208,0.420676,0.000633553),
    (0.0004956384,0.465262,0.000665606), (0.000548088,0.514569,0.000701752), (0.000606088,0.569098,0.000742168),
    (0.0006702256,0.629403,0.000787751), (0.000741152,0.696093,0.00083953), (0.0008195824,0.769848,0.000897929),
    (0.000906312,0.851413,0.000964731), (0.001002221,0.941618,0.00104032), (0.001108278,1.04138,0.00112678),
    (0.001225558,1.1517,0.00122502), (0.00135525,1.27371,0.00133722), (0.001498666,1.40865,0.00146522),
    (0.001657264,1.55788,0.00161093), (0.00183264,1.72291,0.00177742), (0.00202656,1.90544,0.00196718),
    (0.002241024,2.10729,0.00218437), (0.002478176,2.33054,0.00243289), (0.002740416,2.57743,0.00271819),
    (0.003030416,2.85049,0.00304799), (0.003351104,3.15247,0.00343099), (0.003705728,3.48646,0.00387996),
    (0.004097872,3.85585,0.00441345), (0.00453152,4.26438,0.00504856), (0.005011056,4.71622,0.00580892),
    (0.005541344,5.21596,0.00672703), (0.006127744,5.7687,0.00782035), (0.006776192,6.38005,0.00912113),
    (0.007493264,7.05624,0.0106559), (0.008286224,7.80417,0.0124426), (0.009163088,8.63144,0.014519),
    (0.01013275,9.54651,0.0169205), (0.01120502,10.5587,0.0196709), (0.01239077,11.6783,0.0228458),
    (0.013702,12.9167,0.0264714), (0.01515197,14.2866,0.0306311), (0.01675536,15.8019,0.0353977),
    (0.01852848,17.4781,0.0408317), (0.02048928,19.3323,0.0470761), (0.02265744,21.3834,0.0541703),
    (0.02505504,23.6525,0.0623207), (0.02770656,26.1625,0.0715829), (0.0336,31.74,0.101832),
    (0.0368,34.7733,0.118894), (0.04,37.8081,0.135202), (0.0432,40.8442,0.151059),
    (0.0464,43.8815,0.166766), (0.0496,46.9198,0.182615), (0.0528,49.9592,0.198894),
    (0.056,52.9996,0.215883), (0.0592,56.0409,0.233857), (0.0624,59.0833,0.253085),
    (0.0656,62.1267,0.273828), (0.0688,65.1712,0.296343), (0.072,68.2168,0.320878),
    (0.0752,71.2635,0.347679), (0.0784,74.3113,0.376982), (0.0816,77.3605,0.409018),
    (0.0848,80.4109,0.444013), (0.088,83.4628,0.482185), (0.0912,86.516,0.523747),
    (0.0944,89.5708,0.568905), (0.0976,92.6272,0.61786), (0.1008,95.6853,0.670805),
    (0.104,98.7451,0.727928), (0.1072,101.807,0.789411), (0.1104,104.87,0.855429),
    (0.1136,107.936,0.926152), (0.1168,111.003,1.00174), (0.12,114.073,1.08236),
    (0.1232,117.145,1.16815), (0.1264,120.219,1.25926), (0.1296,123.296,1.35582),
    (0.1328,126.375,1.45798), (0.136,129.457,1.56585), (0.1392,132.541,1.67956),
    (0.1424,135.628,1.79921), (0.1456,138.717,1.92492), (0.1488,141.81,2.05679),
    (0.152,144.905,2.19491), (0.1552,148.003,2.33937), (0.1584,151.105,2.49025),
    (0.1616,154.209,2.64763), (0.1648,157.317,2.81158), (0.168,160.428,2.98216),
    (0.1712,163.542,3.15943), (0.1744,166.66,3.34345), (0.1776,169.781,3.53425),
    (0.1808,172.905,3.73188), (0.184,176.033,3.93636), (0.1872,179.165,4.14774),
    (0.1904,182.301,4.36601), (0.1936,185.44,4.59121), (0.1968,188.583,4.82334),
    (0.2,191.729,5.0624), (0.2032,194.88,5.30838), (0.2064,198.035,5.56128),
    (0.2096,201.193,5.82108), (0.2128,204.356,6.08775), (0.216,207.522,6.36127),
    (0.2192,210.693,6.64161), (0.2224,213.868,6.92871), (0.2256,217.047,7.22253),
    (0.2288,220.23,7.52302), (0.232,223.417,7.83012), (0.2352,226.609,8.14377),
    (0.2384,229.805,8.46388),
]
COMPOSE_QHC21_HIGH = {
    "A_chi": [
    (0.2471008,238.518,9.37499), (0.2604848,251.985,10.9357), (0.2728432,264.496,12.5755),
    (0.284248,276.113,14.2882), (0.294776,286.901,16.0684), (0.3044976,296.921,17.9107),
    (0.3134784,306.234,19.8105), (0.3217856,314.899,21.7635), (0.3294816,322.975,23.7655),
    (0.3366288,330.518,25.8132), (0.3432832,337.582,27.9032), (0.3495008,344.22,30.0328),
    (0.3553344,350.486,32.1994), (0.3608352,356.427,34.4008), (0.3660528,362.093,36.6352),
    (0.3710288,367.53,38.9008), (0.3758096,372.781,41.1964), (0.3804336,377.889,43.5209),
    (0.3849408,382.895,45.8735), (0.3893648,387.837,48.2535), (0.3937408,392.75,50.6605),
    (0.398096,397.668,53.0943), (0.4024608,402.624,55.5549), (0.4068592,407.646,58.0425),
    (0.4113152,412.76,60.5572), (0.4158496,417.992,63.0996), (0.42048,423.362,65.6701),
    (0.4252208,428.891,68.2695), (0.4300864,434.594,70.8983), (0.4350848,440.485,73.5575),
    (0.4402272,446.575,76.2478), (0.4455152,452.873,78.9702), (0.4509552,459.384,81.7256),
    (0.4565456,466.109,84.5148), (0.4622848,473.049,87.3389), (0.468168,480.198,90.1988),
    (0.4741888,487.552,93.0952), (0.480336,495.098,96.029), (0.4865984,502.824,99.001),
    (0.4929616,510.713,102.012), (0.4994064,518.745,105.062), (0.5059152,526.896,108.152),
    (0.5124656,535.138,111.282), (0.5190336,543.442,114.452), (0.5255888,551.772,117.663),
    (0.5321056,560.091,120.914), (0.5385472,568.356,124.205), (0.5448832,576.523,127.535),
    (0.5510736,584.541,130.904), (0.55708,592.356,134.31), (0.5604752,596.792,136.308),
    (0.5716944,611.536,143.101), (0.5828368,626.31,150.029), (0.5939056,641.121,157.089),
    (0.6049104,655.977,164.282), (0.615856,670.883,171.607), (0.6267456,685.847,179.063),
    (0.6375872,700.872,186.649), (0.6483824,715.964,194.364), (0.659136,731.127,202.21),
    (0.6698528,746.365,210.184), (0.6805328,761.682,218.286), (0.6911824,777.081,226.516),
    (0.7018016,792.564,234.874), (0.7123952,808.136,243.359), (0.7229632,823.797,251.972),
    (0.7335072,839.551,260.71), (0.744032,855.401,269.576), (0.754536,871.346,278.567),
    (0.7650224,887.391,287.684), (0.7754928,903.536,296.928), (0.7859488,919.783,306.296),
    (0.7963888,936.133,315.79), (0.806816,952.588,325.409), (0.817232,969.149,335.154),
    (0.8276368,985.817,345.023), (0.8380304,1002.59,355.017), (0.848416,1019.48,365.136),
    (0.858792,1036.47,375.379), (0.86916,1053.58,385.747), (0.87952,1070.8,396.239),
    (0.8898736,1088.13,406.855), (0.9002208,1105.58,417.596), (0.9105632,1123.14,428.46),
    (0.9208992,1140.81,439.449), (0.9312304,1158.6,450.562), (0.9415568,1176.51,461.799),
    (0.95188,1194.53,473.159), (0.9621984,1212.68,484.644), (0.9725152,1230.93,496.252),
    (0.9828272,1249.31,507.984), (0.9931376,1267.81,519.84), (1.003446,1286.42,531.819),
    (1.01375,1305.16,543.923), (1.024054,1324.02,556.149), (1.034357,1342.99,568.5),
    (1.044658,1362.09,580.974), (1.054958,1381.31,593.572), (1.065256,1400.65,606.293),
    (1.075554,1420.11,619.138), (1.085851,1439.7,632.106), (1.096149,1459.41,645.198),
    (1.106445,1479.24,658.414), (1.116742,1499.19,671.753), (1.127038,1519.27,685.216),
    (1.137336,1539.48,698.802), (1.147634,1559.8,712.512), (1.157931,1580.26,726.345),
    (1.16823,1600.83,740.302), (1.17853,1621.53,754.383), (1.18883,1642.36,768.587),
    (1.199133,1663.31,782.915), (1.209435,1684.39,797.366), (1.219738,1705.6,811.941),
    (1.230043,1726.93,826.64), (1.240349,1748.39,841.462), (1.250658,1769.97,856.408),
    (1.260966,1791.68,871.478), (1.271277,1813.52,886.671), (1.28159,1835.49,901.989),
    (1.291904,1857.58,917.43), (1.302221,1879.8,932.994), (1.312539,1902.15,948.683),
    (1.322859,1924.63,964.495), (1.333181,1947.23,980.431), (1.343504,1969.97,996.492),
    (1.35383,1992.83,1012.68), (1.364158,2015.82,1028.98), (1.37449,2038.94,1045.42),
    (1.384822,2062.19,1061.97), (1.395157,2085.56,1078.65), (1.405494,2109.07,1095.45),
    (1.415834,2132.71,1112.38), (1.426174,2156.47,1129.43), (1.436518,2180.37,1146.61),
    (1.446866,2204.39,1163.91), (1.457214,2228.55,1181.34), (1.467566,2252.83,1198.88),
    (1.47792,2277.24,1216.56), (1.488275,2301.79,1234.35),
    ],
    "B_chi": [
    (0.2477392,239.158,9.44402), (0.2622848,253.803,11.1546), (0.2756608,267.359,12.9588),
    (0.2879488,279.896,14.8489), (0.2992336,291.484,16.818), (0.309592,302.19,18.8597),
    (0.3191008,312.082,20.9679), (0.327832,321.224,23.1372), (0.3358592,329.682,25.3627),
    (0.343248,337.517,27.6398), (0.350064,344.79,29.9645), (0.356368,351.561,32.3331),
    (0.362224,357.888,34.7425), (0.3676848,363.826,37.1898), (0.3728064,369.429,39.6726),
    (0.37764,374.75,42.1887), (0.3822352,379.838,44.7364), (0.3866368,384.741,47.3142),
    (0.390888,389.506,49.921), (0.3950304,394.176,52.5559), (0.3990992,398.793,55.2183),
    (0.4031328,403.394,57.9079), (0.4071616,408.018,60.6245), (0.411216,412.697,63.3682),
    (0.4153216,417.464,66.1392), (0.4195024,422.347,68.938), (0.4237808,427.372,71.7651),
    (0.428176,432.562,74.6213), (0.4327008,437.939,77.5074), (0.4373712,443.518,80.4244),
    (0.4421968,449.315,83.3731), (0.4471856,455.341,86.3548), (0.4523408,461.603,89.3704),
    (0.4576656,468.107,92.4212), (0.46316,474.854,95.5083), (0.4688192,481.843,98.6328),
    (0.4746384,489.068,101.796), (0.480608,496.519,104.998), (0.4867168,504.185,108.241),
    (0.4929504,512.05,111.526), (0.4992912,520.092,114.852), (0.50572,528.29,118.221),
    (0.5122144,536.614,121.634), (0.5187488,545.033,125.091), (0.5252944,553.511,128.591),
    (0.5318224,562.009,132.135), (0.5382976,570.482,135.723), (0.5446848,578.882,139.354),
    (0.5509424,587.156,143.027), (0.557032,595.247,146.742), (0.562288,602.266,150.075),
    (0.5727568,616.338,156.885), (0.5831664,630.452,163.821), (0.5935184,644.614,170.881),
    (0.6038192,658.829,178.065), (0.6140736,673.102,185.372), (0.6242832,687.437,192.802),
    (0.6344544,701.838,200.355), (0.6445872,716.309,208.029), (0.6546864,730.852,215.825),
    (0.6647552,745.472,223.741), (0.6747952,760.17,231.779), (0.684808,774.949,239.936),
    (0.6947968,789.812,248.214), (0.7047616,804.76,256.611), (0.7147072,819.797,265.128),
    (0.724632,834.923,273.764), (0.7345392,850.141,282.519), (0.7444304,865.452,291.393),
    (0.7543056,880.858,300.386), (0.7641664,896.359,309.497), (0.7740144,911.958,318.726),
    (0.7838512,927.656,328.073), (0.7936752,943.453,337.538), (0.803488,959.351,347.121),
    (0.8132912,975.35,356.822), (0.8230864,991.453,366.64), (0.832872,1007.66,376.576),
    (0.8426512,1023.97,386.629), (0.8524224,1040.38,396.799), (0.8621872,1056.91,407.087),
    (0.8719456,1073.53,417.492), (0.8816976,1090.27,428.014), (0.8914448,1107.11,438.652),
    (0.9011872,1124.06,449.408), (0.9109248,1141.13,460.281), (0.9206592,1158.3,471.27),
    (0.9303888,1175.58,482.377), (0.9401152,1192.97,493.6), (0.94984,1210.47,504.94),
    (0.95956,1228.08,516.396), (0.9692784,1245.81,527.969), (0.9789936,1263.65,539.659),
    (0.9887072,1281.6,551.465), (0.9984192,1299.66,563.388), (1.00813,1317.84,575.427),
    (1.017838,1336.13,587.583), (1.027547,1354.54,599.855), (1.037253,1373.06,612.244),
    (1.04696,1391.69,624.749), (1.056666,1410.45,637.371), (1.06637,1429.31,650.109),
    (1.076074,1448.29,662.964), (1.085778,1467.39,675.935), (1.095482,1486.6,689.022),
    (1.105186,1505.94,702.226), (1.114891,1525.38,715.547), (1.124595,1544.95,728.984),
    (1.134301,1564.63,742.537), (1.144005,1584.43,756.207), (1.153712,1604.35,769.993),
    (1.163419,1624.38,783.896), (1.173126,1644.53,797.915), (1.182835,1664.8,812.051),
    (1.192544,1685.19,826.303), (1.202254,1705.7,840.672), (1.211966,1726.33,855.157),
    (1.22168,1747.08,869.759), (1.231394,1767.94,884.478), (1.24111,1788.93,899.313),
    (1.250827,1810.04,914.264), (1.260546,1831.26,929.333), (1.270266,1852.61,944.517),
    (1.279987,1874.07,959.819), (1.28971,1895.66,975.237), (1.299435,1917.36,990.772),
    (1.309162,1939.19,1006.42), (1.31889,1961.14,1022.19), (1.328621,1983.21,1038.08),
    (1.338354,2005.4,1054.08), (1.348086,2027.71,1070.2), (1.357822,2050.14,1086.43),
    (1.36756,2072.69,1102.79), (1.377301,2095.37,1119.25), (1.387043,2118.16,1135.84),
    (1.396787,2141.08,1152.54), (1.406533,2164.12,1169.36), (1.41628,2187.28,1186.3),
    ],
    "C_chi": [
    (0.248376,239.796,9.51307), (0.2640784,255.615,11.3746), (0.2784656,270.212,13.3453),
    (0.2916288,283.663,15.416), (0.3036592,296.044,17.5782), (0.3146448,307.43,19.8238),
    (0.3246704,317.892,22.1457), (0.333816,327.503,24.5371), (0.34216,336.332,26.992),
    (0.3497776,344.449,29.5048), (0.356744,351.921,32.0706), (0.3631248,358.813,34.6847),
    (0.3689904,365.189,37.3433), (0.3744016,371.112,40.0428), (0.3794192,376.64,42.7801),
    (0.3841008,381.833,45.5526), (0.3885024,386.746,48.358), (0.3926752,391.433,51.1946),
    (0.3966656,395.946,54.0607), (0.40052,400.334,56.9553), (0.4042832,404.644,59.8776),
    (0.407992,408.919,62.827), (0.4116848,413.202,65.8032), (0.4153952,417.533,68.8063),
    (0.4191536,421.945,71.8364), (0.4229856,426.475,74.8942), (0.4269184,431.151,77.9801),
    (0.4309728,436.001,81.0949), (0.435168,441.049,84.2398), (0.4395184,446.317,87.4156),
    (0.4440384,451.821,90.6237), (0.448736,457.577,93.8652), (0.4536192,463.596,97.1415),
    (0.4586912,469.884,100.454), (0.463952,476.445,103.804), (0.4694016,483.28,107.193),
    (0.475032,490.384,110.622), (0.4808368,497.749,114.092), (0.4868048,505.364,117.606),
    (0.49292,513.213,121.163), (0.499168,521.277,124.765), (0.5055264,529.529,128.413),
    (0.5119728,537.943,132.108), (0.5184816,546.485,135.849), (0.5250224,555.117,139.638),
    (0.5315648,563.798,143.475), (0.538072,572.48,147.358), (0.5445072,581.112,151.289),
    (0.5508288,589.637,155.266), (0.556992,597.995,159.289), (0.5639184,607.443,163.997),
    (0.5737296,620.924,170.823), (0.5834928,634.456,177.767), (0.5932128,648.044,184.827),
    (0.6028912,661.691,192.004), (0.6125328,675.4,199.296), (0.6221376,689.174,206.704),
    (0.631712,703.018,214.227), (0.6412544,716.932,221.865), (0.6507712,730.921,229.617),
    (0.6602608,744.985,237.484), (0.669728,759.128,245.464), (0.6791728,773.352,253.557),
    (0.6885968,787.657,261.764), (0.6980016,802.047,270.083), (0.7073888,816.522,278.516),
    (0.7167584,831.084,287.06), (0.7261152,845.734,295.718), (0.735456,860.475,304.487),
    (0.744784,875.307,313.369), (0.7540992,890.23,322.362), (0.7634048,905.247,331.467),
    (0.7726976,920.359,340.684), (0.7819808,935.566,350.012), (0.791256,950.869,359.451),
    (0.8005216,966.269,369.002), (0.8097792,981.766,378.664), (0.8190304,997.363,388.436),
    (0.8282736,1013.06,398.32), (0.8375104,1028.85,408.315), (0.8467424,1044.75,418.42),
    (0.855968,1060.75,428.637), (0.8651888,1076.85,438.964), (0.8744032,1093.05,449.401),
    (0.883616,1109.35,459.949), (0.8928224,1125.76,470.608), (0.9020256,1142.27,481.377),
    (0.9112272,1158.89,492.257), (0.920424,1175.61,503.247), (0.9296176,1192.43,514.347),
    (0.9388096,1209.36,525.557), (0.9479984,1226.4,536.878), (0.9571856,1243.54,548.309),
    (0.9663696,1260.79,559.851), (0.9755536,1278.15,571.502), (0.984736,1295.61,583.264),
    (0.9939152,1313.18,595.136), (1.003094,1330.86,607.118), (1.012274,1348.65,619.21),
    (1.02145,1366.54,631.412), (1.030627,1384.55,643.725), (1.039803,1402.66,656.147),
    (1.048979,1420.88,668.68), (1.058154,1439.22,681.323), (1.067328,1457.66,694.076),
    (1.076504,1476.21,706.939), (1.085678,1494.87,719.912), (1.094854,1513.64,732.995),
    (1.104029,1532.53,746.188), (1.113205,1551.52,759.492), (1.122381,1570.63,772.905),
    (1.131558,1589.84,786.429), (1.140736,1609.17,800.063), (1.149914,1628.61,813.807),
    (1.159093,1648.16,827.661), (1.168272,1667.82,841.625), (1.177453,1687.6,855.699),
    (1.186634,1707.49,869.884), (1.195818,1727.49,884.178), (1.205,1747.6,898.583),
    (1.214186,1767.82,913.098), (1.223371,1788.16,927.724), (1.232558,1808.61,942.459),
    (1.241747,1829.18,957.305), (1.250938,1849.85,972.261), (1.26013,1870.65,987.328),
    (1.269322,1891.55,1002.5), (1.278517,1912.57,1017.79), (1.287712,1933.7,1033.19),
    (1.29691,1954.95,1048.7), (1.306109,1976.31,1064.31), (1.31531,1997.78,1080.04),
    (1.324512,2019.37,1095.88), (1.333717,2041.08,1111.83), (1.342923,2062.89,1127.89),
    ],
    "D_chi": [
    (0.2490096,240.434,9.58219), (0.2658688,257.425,11.5957), (0.2812624,273.061,13.7353),
    (0.2952976,287.426,15.9898), (0.308072,300.601,18.3491), (0.3196816,312.664,20.8036),
    (0.3302176,323.696,23.3446), (0.3397728,333.774,25.9641), (0.3484304,342.974,28.6547),
    (0.3562752,351.371,31.4098), (0.3633856,359.038,34.2233), (0.36984,366.048,37.0898),
    (0.3757104,372.47,40.0043), (0.3810672,378.372,42.9628), (0.3859776,383.82,45.9613),
    (0.3905056,388.879,48.9967), (0.3947104,393.61,52.0661), (0.3986496,398.073,55.1674),
    (0.4023776,402.326,58.2986), (0.405944,406.423,61.4583), (0.4093984,410.417,64.6454),
    (0.4127824,414.357,67.8592), (0.4161376,418.291,71.0993), (0.419504,422.262,74.3657),
    (0.4229136,426.311,77.6585), (0.4263968,430.477,80.9782), (0.429984,434.794,84.3256),
    (0.4336992,439.294,87.7015), (0.4375648,444.005,91.107), (0.4415968,448.952,94.5434),
    (0.4458128,454.157,98.012), (0.4502208,459.636,101.514), (0.4548352,465.403,105.052),
    (0.459656,471.469,108.626), (0.464688,477.839,112.239), (0.4699296,484.515,115.892),
    (0.475376,491.495,119.587), (0.4810192,498.773,123.326), (0.4868496,506.336,127.109),
    (0.4928528,514.17,130.938), (0.4990096,522.254,134.815), (0.5053024,530.564,138.741),
    (0.5117056,539.071,142.716), (0.518192,547.74,146.742), (0.5247328,556.531,150.818),
    (0.5312928,565.4,154.946), (0.5378368,574.297,159.125), (0.5443232,583.168,163.355),
    (0.5507104,591.952,167.635), (0.5569504,600.583,171.965), (0.5607632,605.883,174.699),
    (0.5700128,618.813,181.484), (0.5792224,631.8,188.38), (0.5883968,644.845,195.385),
    (0.597536,657.951,202.501), (0.6066448,671.122,209.726), (0.6157248,684.36,217.06),
    (0.624776,697.667,224.503), (0.6338032,711.045,232.055), (0.642808,724.496,239.714),
    (0.6517888,738.023,247.482), (0.6607504,751.626,255.357), (0.6696928,765.308,263.34),
    (0.6786176,779.07,271.43), (0.6875248,792.913,279.627), (0.6964176,806.839,287.93),
    (0.705296,820.849,296.341), (0.7141616,834.944,304.858), (0.7230144,849.126,313.481),
    (0.7318544,863.395,322.21), (0.7406848,877.752,331.045), (0.749504,892.199,339.986),
    (0.7583152,906.736,349.033), (0.7671152,921.363,358.186), (0.7759088,936.083,367.444),
    (0.7846944,950.895,376.808), (0.793472,965.8,386.277), (0.8022432,980.799,395.851),
    (0.811008,995.892,405.53), (0.819768,1011.08,415.315), (0.8285216,1026.36,425.205),
    (0.8372704,1041.74,435.199), (0.8460144,1057.22,445.299), (0.8547536,1072.8,455.504),
    (0.863488,1088.47,465.813), (0.8722208,1104.24,476.228), (0.8809488,1120.1,486.747),
    (0.8896736,1136.07,497.37), (0.8983952,1152.14,508.099), (0.9071152,1168.3,518.932),
    (0.915832,1184.57,529.869), (0.9245456,1200.93,540.912), (0.9332592,1217.4,552.059),
    (0.9419696,1233.97,563.31), (0.9506784,1250.64,574.666), (0.9593856,1267.41,586.126),
    (0.9680912,1284.28,597.691), (0.9767952,1301.25,609.36), (0.9854992,1318.33,621.134),
    (0.9942016,1335.51,633.012), (1.002904,1352.79,644.995), (1.011606,1370.18,657.082),
    (1.020306,1387.66,669.274), (1.029006,1405.26,681.569), (1.037707,1422.95,693.97),
    (1.046406,1440.75,706.474), (1.055106,1458.66,719.083), (1.063806,1476.66,731.797),
    (1.072506,1494.78,744.615), (1.081206,1513,757.537), (1.089907,1531.32,770.564),
    (1.098608,1549.75,783.695), (1.107309,1568.28,796.93), (1.11601,1586.92,810.27),
    (1.124712,1605.66,823.715), (1.133416,1624.52,837.263), (1.14212,1643.47,850.917),
    (1.150824,1662.53,864.674), (1.15953,1681.7,878.536), (1.168235,1700.98,892.503),
    (1.176942,1720.36,906.574), (1.18565,1739.85,920.749), (1.19436,1759.45,935.03),
    (1.20307,1779.15,949.414), (1.211781,1798.96,963.903), (1.220494,1818.88,978.497),
    (1.229208,1838.9,993.195), (1.237923,1859.03,1008), (1.24664,1879.27,1022.91),
    (1.255357,1899.62,1037.92), (1.264077,1920.07,1053.03), (1.272797,1940.64,1068.26),
    (1.281518,1961.31,1083.58),
    ],
}
COMPOSE_QHC21T_LOW = [
    (7.9e-11,7.35079e-08,4.48159e-13), (9.550352e-11,8.88643e-08,6.16523e-13), (1.154549e-10,1.07429e-07,8.46669e-13),
    (1.395741e-10,1.29871e-07,1.16111e-12), (1.687312e-10,1.57003e-07,1.59001e-12), (2.039808e-10,1.89802e-07,2.17384e-12),
    (2.465936e-10,2.29453e-07,2.96691e-12), (2.981088e-10,2.77388e-07,4.04217e-12), (3.603856e-10,3.35337e-07,5.49789e-12),
    (4.35672e-10,4.05392e-07,7.4654e-12), (5.266864e-10,4.90082e-07,1.01187e-11), (6.367136e-10,5.92466e-07,1.36879e-11),
    (7.69728e-10,7.16239e-07,1.84773e-11), (9.30528e-10,8.6587e-07,2.48908e-11), (1.124922e-09,1.04676e-06,3.34652e-11),
    (1.359923e-09,1.26544e-06,4.49047e-11), (1.644016e-09,1.52981e-06,6.01274e-11), (1.987472e-09,1.84942e-06,8.03299e-11),
    (2.402656e-09,2.23579e-06,1.07077e-10), (2.904592e-09,2.70288e-06,1.42426e-10), (3.511376e-09,3.26757e-06,1.89075e-10),
    (4.244928e-09,3.95022e-06,2.50508e-10), (5.131712e-09,4.77551e-06,3.31214e-10), (6.20376e-09,5.77322e-06,4.36992e-10),
    (7.49976e-09,6.97939e-06,5.75385e-10), (9.066496e-09,8.43756e-06,7.56266e-10), (1.096054e-08,1.02004e-05,9.92412e-10),
    (1.325027e-08,1.23316e-05,1.30016e-09), (1.60184e-08,1.4908e-05,1.70046e-09), (1.936464e-08,1.80228e-05,2.22029e-09),
    (2.341008e-08,2.17884e-05,2.8947e-09), (2.830048e-08,2.63408e-05,3.76934e-09), (3.421264e-08,3.18444e-05,4.90267e-09),
    (4.135984e-08,3.84981e-05,6.36917e-09), (5.000032e-08,4.65421e-05,8.26418e-09), (6.04456e-08,5.62669e-05,1.07105e-08),
    (7.307296e-08,6.8024e-05,1.38675e-08), (8.83384e-08,8.22379e-05,1.79414e-08), (1.067928e-07,9.94221e-05,2.31942e-08),
    (1.291024e-07,0.000120197,2.996e-08), (1.560728e-07,0.000145314,3.86656e-08), (1.886768e-07,0.000175681,4.9861e-08),
    (2.280928e-07,0.000212393,6.42591e-08), (2.757424e-07,0.000256779,8.27737e-08), (3.333472e-07,0.000310441,1.06563e-07),
    (4.029856e-07,0.000375319,1.37101e-07), (4.871712e-07,0.000453758,1.76271e-07), (5.88944e-07,0.000548592,2.26497e-07),
    (7.119792e-07,0.00066325,2.9091e-07), (8.607152e-07,0.000801876,3.73487e-07), (1.040523e-06,0.000969481,4.79259e-07),
    (1.257896e-06,0.00117212,6.14613e-07), (1.520677e-06,0.00141713,7.87705e-07), (1.838352e-06,0.00171337,1.00901e-06),
    (2.2224e-06,0.00207154,1.29196e-06), (2.686672e-06,0.0025046,1.65348e-06), (3.247936e-06,0.00302821,2.1149e-06),
    (3.926448e-06,0.00366132,2.70326e-06), (4.746704e-06,0.00442683,3.45294e-06), (5.73832e-06,0.00535244,4.40797e-06),
    (6.937088e-06,0.00647163,5.62411e-06), (8.386288e-06,0.00782492,7.17116e-06), (1.013822e-05,0.00946128,9.13669e-06),
    (1.225616e-05,0.01144,1.1631e-05), (1.481654e-05,0.0138326,1.47939e-05), (1.791184e-05,0.0167257,1.88024e-05),
    (2.165376e-05,0.0202243,2.3878e-05), (2.617728e-05,0.0244549,3.02953e-05), (3.164592e-05,0.0295707,3.8396e-05),
    (3.82568e-05,0.0357572,4.86071e-05), (4.624896e-05,0.0432385,6.14638e-05), (5.591056e-05,0.0522857,7.76343e-05),
    (6.759072e-05,0.0632267,9.79385e-05), (8.171088e-05,0.0764581,0.000123381), (9.878064e-05,0.0924596,0.000155194),
    (0.0001194165,0.111811,0.000194893), (0.0001443634,0.135215,0.000244318), (0.0001745216,0.163519,0.000305923),
    (0.0002109808,0.19775,0.000382678), (0.000255056,0.239151,0.000473381), (0.0003083376,0.289217,0.000535268),
    (0.000372752,0.349752,0.000582025), (0.0004506208,0.422944,0.000635198), (0.0005447584,0.511439,0.000699431),
    (0.0006585616,0.618436,0.000779341), (0.0007961408,0.747803,0.000880267), (0.0009624576,0.90422,0.00100871),
    (0.001163522,1.09334,0.00117274), (0.001406589,1.32201,0.00138258), (0.001700432,1.59851,0.00165142),
    (0.002055664,1.93282,0.00199621), (0.002485104,2.33706,0.00244029), (0.003004256,2.82585,0.00301756),
    (0.003631856,3.41689,0.00378383), (0.004390576,4.13159,0.0048368), (0.005307792,4.99586,0.00631299),
    (0.006416624,6.04104,0.00838753), (0.007757104,7.30507,0.01124), (0.0093776,8.83385,0.0150417),
    (0.01133664,10.6829,0.0200161), (0.01370493,12.9194,0.0264797), (0.016568,15.6248,0.0348346),
    (0.02002912,18.8972,0.0455961), (0.02421328,22.8558,0.0594276), (0.02927168,27.6446,0.0771944),
    (0.03538672,33.438,0.100075), (0.04277904,40.4473,0.129735), (0.051716,48.9278,0.168745),
    (0.06251968,59.1894,0.220728), (0.07558048,71.6073,0.289392), (0.0913696,86.6365,0.397331),
    (0.1104573,104.837,0.605554), (0.1335325,126.902,1.01543), (0.1614288,153.698,1.80663),
    (0.195152,186.319,3.29594), (0.23592,226.186,6.11388),
]
COMPOSE_QHC21T_HIGH = {
    "A_T": [
    (0.2473872,237.532,7.20143), (0.2613376,251.373,8.65398), (0.2742528,264.26,10.1832),
    (0.2862064,276.254,11.7833), (0.2972656,287.415,13.4491), (0.3074992,297.803,15.1756),
    (0.3169744,307.473,16.9584), (0.3257536,316.483,18.7932), (0.3338976,324.888,20.6764),
    (0.341464,332.74,22.6043), (0.3485088,340.092,24.5739), (0.355088,346.995,26.5823),
    (0.3612528,353.497,28.6272), (0.3670512,359.647,30.7061), (0.3725296,365.49,32.8172),
    (0.377736,371.07,34.9588), (0.3827088,376.43,37.1294), (0.3874896,381.61,39.3278),
    (0.3921168,386.65,41.5531), (0.3966256,391.586,43.8044), (0.401048,396.454,46.0812),
    (0.405416,401.285,48.3831), (0.4097568,406.113,50.7099), (0.4140976,410.964,53.0613),
    (0.4184608,415.866,55.4377), (0.4228688,420.844,57.839), (0.4273408,425.919,60.2657),
    (0.4318944,431.111,62.7182), (0.4365424,436.439,65.1969), (0.4412976,441.917,67.7024),
    (0.4461696,447.557,70.2354), (0.4511648,453.37,72.7966), (0.4562912,459.363,75.3867),
    (0.461552,465.542,78.0064), (0.466944,471.908,80.6565), (0.4724688,478.461,83.3377),
    (0.47812,485.197,86.0509), (0.4838928,492.111,88.7967), (0.4897776,499.193,91.5758),
    (0.4957632,506.431,94.3887), (0.5018384,513.81,97.2361), (0.5079856,521.312,100.118),
    (0.5141872,528.916,103.036), (0.5204224,536.598,105.989), (0.5266688,544.329,108.978),
    (0.5329024,552.079,112.002), (0.5390944,559.813,115.062), (0.5452176,567.495,118.157),
    (0.5512368,575.083,121.286), (0.55712,582.532,124.45), (0.5601536,586.386,126.13),
    (0.5720832,601.633,132.923), (0.58392,616.901,139.859), (0.5956704,632.2,146.937),
    (0.607344,647.539,154.155), (0.6189472,662.925,161.513), (0.630488,678.365,169.01),
    (0.6419696,693.867,176.644), (0.6534,709.435,184.417), (0.6647824,725.075,192.326),
    (0.6761232,740.792,200.371), (0.6874224,756.589,208.553), (0.6986864,772.472,216.869),
    (0.7099184,788.442,225.321), (0.72112,804.505,233.907), (0.7322928,820.662,242.628),
    (0.7434416,836.916,251.482), (0.7545664,853.27,260.47), (0.7656704,869.725,269.592),
    (0.7767536,886.285,278.846), (0.7878208,902.951,288.234), (0.7988704,919.724,297.754),
    (0.8099056,936.607,307.407), (0.8209264,953.601,317.192), (0.8319328,970.707,327.109),
    (0.8429296,987.927,337.158), (0.8539152,1005.26,347.339), (0.8648896,1022.71,357.652),
    (0.875856,1040.28,368.096), (0.8868144,1057.97,378.672), (0.8977632,1075.77,389.38),
    (0.9087072,1093.7,400.219), (0.9196432,1111.74,411.189), (0.9305744,1129.91,422.29),
    (0.9415008,1148.2,433.523), (0.9524208,1166.61,444.886), (0.9633376,1185.15,456.381),
    (0.9742496,1203.81,468.006), (0.9851584,1222.59,479.763), (0.9960656,1241.5,491.65),
    (1.006968,1260.54,503.668), (1.017869,1279.7,515.817), (1.028768,1298.99,528.097),
    (1.039664,1318.41,540.508), (1.05056,1337.96,553.049), (1.061454,1357.63,565.721),
    (1.072347,1377.44,578.524), (1.08324,1397.37,591.457), (1.094133,1417.43,604.522),
    (1.105024,1437.63,617.717), (1.115915,1457.95,631.042), (1.126808,1478.41,644.499),
    (1.137699,1498.99,658.086), (1.148592,1519.71,671.803), (1.159486,1540.56,685.652),
    (1.170379,1561.54,699.631), (1.181275,1582.66,713.741), (1.192171,1603.9,727.982),
    (1.203069,1625.28,742.353), (1.213966,1646.8,756.855), (1.224867,1668.45,771.488),
    (1.235768,1690.23,786.252), (1.246672,1712.14,801.147), (1.257578,1734.19,816.172),
    (1.268483,1756.38,831.329), (1.279394,1778.7,846.616), (1.290304,1801.15,862.034),
    (1.301218,1823.74,877.583), (1.312133,1846.47,893.263), (1.32305,1869.33,909.074),
    (1.33397,1892.33,925.016), (1.344893,1915.46,941.09), (1.355818,1938.73,957.294),
    (1.366744,1962.14,973.629), (1.377675,1985.68,990.096), (1.388608,2009.36,1006.69),
    (1.399542,2033.18,1023.42), (1.41048,2057.13,1040.28), (1.421421,2081.22,1057.27),
    (1.432365,2105.45,1074.4), (1.443312,2129.82,1091.65), (1.454261,2154.32,1109.04),
    (1.465213,2178.97,1126.55), (1.476168,2203.75,1144.2), (1.487126,2228.67,1161.98),
    (1.498086,2253.72,1179.89), (1.509051,2278.92,1197.94), (1.520018,2304.25,1216.11),
    (1.530987,2329.72,1234.42), (1.54196,2355.33,1252.85), (1.552936,2381.08,1271.42),
    (1.563915,2406.97,1290.12), (1.574896,2433,1308.96),
    ],
    "B_T": [
    (0.2480992,238.237,7.27054), (0.2633392,253.365,8.87365), (0.2773712,267.382,10.5684),
    (0.29028,280.358,12.3476), (0.3021472,292.36,14.2043), (0.3130496,303.455,16.1323),
    (0.323064,313.709,18.1259), (0.3322624,323.186,20.1796), (0.3407152,331.949,22.2885),
    (0.3484928,340.058,24.4483), (0.3556576,347.575,26.6549), (0.3622736,354.556,28.9046),
    (0.3684,361.06,31.1942), (0.3740944,367.141,33.5208), (0.3794112,372.852,35.8819),
    (0.3844032,378.244,38.2752), (0.3891184,383.368,40.699), (0.3936032,388.271,43.1515),
    (0.397904,392.997,45.6316), (0.4020608,397.592,48.1381), (0.406112,402.096,50.6704),
    (0.4100928,406.548,53.2277), (0.41404,410.984,55.8099), (0.4179808,415.44,58.4168),
    (0.4219456,419.947,61.0485), (0.42596,424.536,63.7051), (0.4300448,429.231,66.3872),
    (0.4342224,434.059,69.095), (0.4385104,439.041,71.8295), (0.4429232,444.195,74.5911),
    (0.447472,449.538,77.3808), (0.452168,455.083,80.1995), (0.4570192,460.84,83.0481),
    (0.4620272,466.817,85.9276), (0.4671952,473.016,88.839), (0.4725232,479.44,91.7833),
    (0.478008,486.087,94.7614), (0.48364,492.95,97.7744), (0.4894144,500.02,100.823),
    (0.4953184,507.286,103.908), (0.501336,514.732,107.031), (0.5074544,522.338,110.192),
    (0.5136512,530.082,113.391), (0.519904,537.936,116.63), (0.526192,545.871,119.907),
    (0.5324832,553.851,123.224), (0.5387504,561.84,126.581), (0.5449616,569.796,129.976),
    (0.55108,577.671,133.41), (0.5570672,585.416,136.883), (0.562096,591.954,139.896),
    (0.5731808,606.453,146.707), (0.5841936,620.989,153.652), (0.5951408,635.57,160.728),
    (0.6060272,650.201,167.935), (0.6168576,664.888,175.272), (0.6276384,679.637,182.739),
    (0.6383744,694.451,190.335), (0.6490672,709.336,198.06), (0.6597216,724.295,205.913),
    (0.6703408,739.332,213.893), (0.680928,754.45,222.001), (0.6914848,769.652,230.235),
    (0.7020144,784.941,238.596), (0.7125184,800.319,247.083), (0.723,815.789,255.697),
    (0.7334592,831.353,264.435), (0.7438992,847.013,273.3), (0.7543216,862.771,282.289),
    (0.7647264,878.628,291.403), (0.7751152,894.586,300.642), (0.7854912,910.647,310.006),
    (0.7958528,926.811,319.494), (0.8062016,943.081,329.106), (0.8165408,959.457,338.843),
    (0.8268688,975.94,348.703), (0.8371872,992.532,358.688), (0.847496,1009.23,368.796),
    (0.8577984,1026.05,379.028), (0.8680912,1042.97,389.383), (0.8783792,1060,399.862),
    (0.8886592,1077.15,410.464), (0.8989344,1094.41,421.19), (0.9092032,1111.79,432.038),
    (0.9194672,1129.28,443.01), (0.929728,1146.89,454.106), (0.939984,1164.61,465.324),
    (0.9502368,1182.45,476.665), (0.9604848,1200.4,488.129), (0.9707312,1218.48,499.717),
    (0.9809744,1236.67,511.427), (0.991216,1254.98,523.26), (1.001454,1273.41,535.216),
    (1.011693,1291.96,547.295), (1.021928,1310.63,559.497), (1.032162,1329.42,571.821),
    (1.042395,1348.33,584.269), (1.052627,1367.36,596.839), (1.062859,1386.52,609.532),
    (1.07309,1405.79,622.347), (1.083322,1425.19,635.286), (1.093552,1444.71,648.347),
    (1.103782,1464.35,661.531), (1.114013,1484.12,674.838), (1.124245,1504.01,688.267),
    (1.134477,1524.02,701.82), (1.144709,1544.16,715.495), (1.154942,1564.42,729.293),
    (1.165176,1584.81,743.214), (1.175411,1605.32,757.257), (1.185646,1625.95,771.423),
    (1.195885,1646.72,785.713), (1.206123,1667.6,800.125), (1.216363,1688.61,814.66),
    (1.226603,1709.75,829.317), (1.236846,1731.02,844.098), (1.247091,1752.41,859.002),
    (1.257338,1773.92,874.028), (1.267586,1795.57,889.178), (1.277835,1817.34,904.45),
    (1.288086,1839.24,919.846), (1.298341,1861.26,935.364), (1.308597,1883.41,951.006),
    (1.318854,1905.69,966.771), (1.329114,1928.1,982.659), (1.339376,1950.64,998.669),
    (1.34964,1973.3,1014.8), (1.359907,1996.09,1031.06), (1.370176,2019.01,1047.44),
    (1.380448,2042.06,1063.95), (1.390722,2065.24,1080.57), (1.400997,2088.54,1097.32),
    (1.411275,2111.98,1114.2), (1.421557,2135.54,1131.19), (1.43184,2159.24,1148.31),
    (1.442125,2183.06,1165.56), (1.452414,2207.01,1182.92), (1.462706,2231.09,1200.42),
    (1.472998,2255.3,1218.03), (1.483294,2279.64,1235.77), (1.493594,2304.11,1253.63),
    ],
    "C_T": [
    (0.2487376,238.868,7.32998), (0.2652896,255.307,9.06413), (0.2806704,270.686,10.9059),
    (0.2949488,285.059,12.8477), (0.3081936,298.48,14.8823), (0.3204672,311.001,17.0029),
    (0.3318352,322.674,19.2031), (0.3423584,333.55,21.4772), (0.352096,343.681,23.8196),
    (0.3611072,353.115,26.2251), (0.3694448,361.903,28.6892), (0.3771664,370.092,31.2073),
    (0.3843232,377.729,33.7756), (0.3909632,384.862,36.3904), (0.3971376,391.535,39.0484),
    (0.4028912,397.793,41.7466), (0.4082704,403.678,44.4823), (0.4133152,409.234,47.2532),
    (0.4180688,414.5,50.057), (0.4225712,419.517,52.8921), (0.426856,424.322,55.7567),
    (0.4309616,428.953,58.6497), (0.43492,433.444,61.5698), (0.4387616,437.831,64.5162),
    (0.44252,442.146,67.4882), (0.4462192,446.419,70.4854), (0.4498864,450.68,73.5074),
    (0.4535456,454.956,76.554), (0.4572208,459.274,79.6254), (0.4609296,463.658,82.7217),
    (0.4646912,468.13,85.8432), (0.4685216,472.71,88.9903), (0.4724384,477.418,92.1635),
    (0.4764512,482.27,95.3634), (0.4805728,487.281,98.5907), (0.4848112,492.462,101.846),
    (0.4891744,497.825,105.131), (0.4936672,503.378,108.445), (0.4982928,509.127,111.79),
    (0.5030544,515.076,115.167), (0.5079504,521.226,118.577), (0.5129776,527.576,122.019),
    (0.5181344,534.124,125.497), (0.5234128,540.862,129.009), (0.5288064,547.783,132.557),
    (0.5343056,554.877,136.142), (0.5398992,562.129,139.765), (0.5455712,569.523,143.425),
    (0.5513088,577.04,147.125), (0.5570944,584.66,150.862), (0.562024,591.184,154.059),
    (0.5723264,604.907,160.865), (0.5825744,618.681,167.794), (0.5927728,632.51,174.846),
    (0.6029248,646.398,182.021), (0.6130336,660.349,189.316), (0.623104,674.367,196.733),
    (0.6331392,688.455,204.271), (0.6431408,702.617,211.929), (0.6531104,716.854,219.706),
    (0.6630528,731.171,227.603), (0.672968,745.569,235.619), (0.6828608,760.051,243.754),
    (0.6927296,774.618,252.008), (0.7025792,789.273,260.38), (0.712408,804.017,268.87),
    (0.7222208,818.853,277.477), (0.732016,833.781,286.203), (0.7417952,848.803,295.046),
    (0.7515616,863.921,304.006), (0.7613152,879.136,313.083), (0.771056,894.448,322.277),
    (0.7807856,909.86,331.588), (0.790504,925.372,341.016), (0.8002144,940.985,350.561),
    (0.8099152,956.7,360.221), (0.8196064,972.518,369.998), (0.8292912,988.439,379.892),
    (0.8389696,1004.47,389.901), (0.84864,1020.6,400.027), (0.8583056,1036.83,410.269),
    (0.8679648,1053.18,420.626), (0.8776192,1069.63,431.1), (0.8872688,1086.19,441.689),
    (0.8969136,1102.85,452.394), (0.9065552,1119.63,463.215), (0.9161936,1136.52,474.152),
    (0.9258272,1153.51,485.204), (0.9354592,1170.62,496.371), (0.945088,1187.83,507.655),
    (0.9547152,1205.16,519.054), (0.9643392,1222.6,530.568), (0.9739616,1240.15,542.198),
    (0.9835824,1257.81,553.943), (0.9932016,1275.59,565.804), (1.002819,1293.48,577.78),
    (1.012437,1311.48,589.871), (1.022053,1329.6,602.078), (1.031667,1347.83,614.401),
    (1.041283,1366.18,626.838), (1.050898,1384.64,639.391), (1.060512,1403.21,652.06),
    (1.070126,1421.9,664.844), (1.079741,1440.71,677.743), (1.089357,1459.63,690.757),
    (1.098971,1478.67,703.887), (1.108587,1497.82,717.133), (1.118203,1517.09,730.494),
    (1.127819,1536.48,743.97), (1.137437,1555.99,757.561), (1.147056,1575.61,771.268),
    (1.156675,1595.35,785.091), (1.166296,1615.2,799.028), (1.175918,1635.18,813.082),
    (1.185541,1655.27,827.25), (1.195165,1675.48,841.535), (1.20479,1695.81,855.934),
    (1.214418,1716.26,870.45), (1.224046,1736.83,885.08), (1.233677,1757.51,899.827),
    (1.243309,1778.32,914.689), (1.252942,1799.24,929.666), (1.262578,1820.29,944.759),
    (1.272214,1841.45,959.968), (1.281853,1862.73,975.292), (1.291494,1884.13,990.733),
    (1.301136,1905.66,1006.29), (1.310781,1927.3,1021.96), (1.320429,1949.06,1037.75),
    (1.330077,1970.94,1053.65), (1.339728,1992.95,1069.67), (1.349381,2015.07,1085.8),
    (1.359035,2037.32,1102.05), (1.368693,2059.68,1118.42), (1.378352,2082.17,1134.9),
    (1.388013,2104.78,1151.5), (1.397677,2127.51,1168.21), (1.407342,2150.36,1185.05),
    (1.417011,2173.33,1201.99),
    ],
    "D_T": [
    (0.2494448,239.568,7.39914), (0.2672656,257.277,9.28598), (0.2837344,273.761,11.2979),
    (0.2989296,289.083,13.4254), (0.3129344,303.305,15.6594), (0.3258224,316.488,17.9915),
    (0.3376704,328.694,20.4139), (0.348552,339.982,22.9191), (0.3585344,350.412,25.5005),
    (0.3676896,360.043,28.1517), (0.3760816,368.933,30.8669), (0.3837728,377.138,33.6407),
    (0.3908272,384.714,36.4684), (0.3973024,391.715,39.3454), (0.4032544,398.195,42.2677),
    (0.4087408,404.207,45.2318), (0.4138112,409.8,48.2343), (0.4185152,415.025,51.2725),
    (0.4229024,419.929,54.3438), (0.4270192,424.559,57.4462), (0.4309056,428.961,60.5777),
    (0.4346048,433.177,63.7369), (0.4381552,437.249,66.9226), (0.4415936,441.217,70.1337),
    (0.444952,445.12,73.3696), (0.4482656,448.992,76.6299), (0.4515616,452.869,79.9142),
    (0.4548688,456.783,83.2227), (0.4582112,460.763,86.5554), (0.4616112,464.838,89.9127),
    (0.4650912,469.033,93.2951), (0.4686688,473.371,96.7032), (0.47236,477.875,100.138),
    (0.4761792,482.561,103.6), (0.480136,487.447,107.09), (0.4842416,492.545,110.61),
    (0.4885008,497.867,114.161), (0.4929216,503.421,117.743), (0.497504,509.213,121.358),
    (0.502248,515.244,125.007), (0.5071536,521.515,128.691), (0.5122144,528.022,132.411),
    (0.5174256,534.759,136.17), (0.522776,541.718,139.966), (0.528256,548.884,143.802),
    (0.5338528,556.243,147.679), (0.5395504,563.776,151.597), (0.5453296,571.459,155.557),
    (0.5511712,579.268,159.559), (0.5570528,587.173,163.604), (0.5637008,596.165,168.214),
    (0.5733616,609.322,175.036), (0.5829792,622.537,181.974), (0.5925584,635.813,189.028),
    (0.6021008,649.153,196.196), (0.6116096,662.561,203.478), (0.6210864,676.037,210.874),
    (0.6305344,689.587,218.384), (0.6399568,703.21,226.007), (0.6493536,716.911,233.743),
    (0.658728,730.69,241.591), (0.66808,744.55,249.552), (0.6774128,758.493,257.625),
    (0.6867264,772.519,265.81), (0.6960224,786.632,274.107), (0.7053024,800.831,282.515),
    (0.714568,815.119,291.034), (0.7238208,829.496,299.664), (0.7330592,843.965,308.405),
    (0.7422864,858.525,317.258), (0.7515024,873.178,326.22), (0.7607088,887.925,335.294),
    (0.769904,902.768,344.477), (0.7790912,917.706,353.771), (0.7882704,932.74,363.175),
    (0.79744,947.872,372.69), (0.8066048,963.102,382.314), (0.8157616,978.431,392.048),
    (0.824912,993.859,401.892), (0.8340576,1009.39,411.846), (0.8431968,1025.02,421.91),
    (0.8523312,1040.75,432.083), (0.8614624,1056.58,442.365), (0.8705888,1072.51,452.758),
    (0.8797104,1088.55,463.26), (0.8888288,1104.69,473.871), (0.897944,1120.93,484.591),
    (0.9070576,1137.28,495.421), (0.9161664,1153.73,506.361), (0.9252736,1170.29,517.409),
    (0.9343792,1186.95,528.567), (0.9434832,1203.72,539.835), (0.952584,1220.6,551.211),
    (0.9616832,1237.58,562.697), (0.9707824,1254.66,574.291), (0.97988,1271.86,585.995),
    (0.988976,1289.16,597.808), (0.998072,1306.57,609.731), (1.007166,1324.08,621.762),
    (1.016261,1341.71,633.903), (1.025355,1359.44,646.152), (1.034448,1377.28,658.511),
    (1.043541,1395.23,670.979), (1.052635,1413.29,683.556), (1.061728,1431.46,696.242),
    (1.070822,1449.74,709.038), (1.079917,1468.13,721.942), (1.089011,1486.63,734.956),
    (1.098106,1505.24,748.078), (1.107202,1523.95,761.31), (1.116299,1542.78,774.651),
    (1.125395,1561.72,788.101), (1.134493,1580.78,801.661), (1.143592,1599.94,815.329),
    (1.152693,1619.21,829.107), (1.161794,1638.6,842.994), (1.170896,1658.09,856.99),
    (1.18,1677.7,871.095), (1.189104,1697.42,885.31), (1.19821,1717.26,899.634),
    (1.207317,1737.2,914.067), (1.216426,1757.26,928.61), (1.225536,1777.43,943.261),
    (1.234648,1797.71,958.022), (1.243762,1818.11,972.893), (1.252877,1838.62,987.873),
    (1.261994,1859.24,1002.96), (1.271112,1879.97,1018.16), (1.280232,1900.82,1033.47),
    (1.289354,1921.78,1048.89), (1.298477,1942.86,1064.41), (1.307602,1964.05,1080.05),
    (1.31673,1985.35,1095.8), (1.325859,2006.77,1111.65), (1.33499,2028.3,1127.62),
    (1.344123,2049.94,1143.69),
    ],
}
COMPOSE_TOGASHI_BETA = [
    (7.581427e-11,7.054364e-08,4.181869e-13), (9.544451e-11,8.880931e-08,6.158626e-13), (1.201575e-10,1.118045e-07,9.050206e-13),
    (1.512693e-10,1.407537e-07,1.326976e-12), (1.904368e-10,1.771989e-07,1.941207e-12), (2.397458e-10,2.230809e-07,2.83304e-12),
    (3.01822e-10,2.80843e-07,4.124427e-12), (3.799714e-10,3.535617e-07,5.989106e-12), (4.783557e-10,4.451097e-07,8.673648e-12),
    (6.022141e-10,5.603626e-07,1.25267e-11), (7.581427e-10,7.054587e-07,1.803933e-11), (9.544451e-10,8.881254e-07,2.590099e-11),
    (1.201575e-09,1.118092e-06,3.707564e-11), (1.512693e-09,1.407605e-06,5.290654e-11), (1.904368e-09,1.772086e-06,7.526106e-11),
    (2.397458e-09,2.230948e-06,1.067241e-10), (3.01822e-09,2.80863e-06,1.508658e-10), (3.799714e-09,3.535902e-06,2.126049e-10),
    (4.783557e-09,4.451502e-06,2.986985e-10), (6.022141e-09,5.6042e-06,4.184261e-10), (7.581427e-09,7.055398e-06,5.844811e-10),
    (9.544451e-09,8.882398e-06,8.142214e-10), (1.201575e-08,1.118252e-05,1.131341e-09), (1.512693e-08,1.40783e-05,1.56815e-09),
    (1.904368e-08,1.772402e-05,2.168652e-09), (2.397458e-08,2.231388e-05,2.992752e-09), (3.01822e-08,2.809241e-05,4.121761e-09),
    (3.799714e-08,3.53675e-05,5.666362e-09), (4.783557e-08,4.452676e-05,7.776603e-09), (6.022141e-08,5.605822e-05,1.065602e-08),
    (7.581427e-08,7.057635e-05,1.458073e-08), (9.544451e-08,8.885476e-05,1.992428e-08), (1.201575e-07,0.0001118675,2.719321e-08),
    (1.512693e-07,0.000140841,3.707168e-08), (1.904368e-07,0.0001773196,5.048555e-08), (2.397458e-07,0.0002232474,6.868609e-08),
    (3.01822e-07,0.0002810724,9.336241e-08), (3.799714e-07,0.0003538774,1.267918e-07), (4.783557e-07,0.0004455434,1.720482e-07),
    (6.022141e-07,0.0005609577,2.332721e-07), (7.581427e-07,0.0007062741,3.160374e-07), (9.544451e-07,0.0008892414,4.278348e-07),
    (1.201575e-06,0.001119617,5.787477e-07), (1.512693e-06,0.001409688,7.822819e-07), (1.904368e-06,0.001774927,1.056593e-06),
    (2.397458e-06,0.002234819,1.425948e-06), (3.01822e-06,0.002813898,1.922879e-06), (3.799714e-06,0.003543064,2.59079e-06),
    (4.783557e-06,0.004461231,3.487594e-06), (6.022141e-06,0.005617401,4.69052e-06), (7.581427e-06,0.007073295,6.302194e-06),
    (9.544451e-06,0.008906637,8.458906e-06), (1.201575e-05,0.01121532,1.13413e-05), (1.512693e-05,0.01412264,1.518788e-05),
    (1.904368e-05,0.0177839,2.031406e-05), (2.397458e-05,0.02239467,2.713385e-05), (3.01822e-05,0.02820131,3.619106e-05),
    (3.799714e-05,0.03551414,4.819694e-05), (4.783557e-05,0.04472402,6.407918e-05), (6.022141e-05,0.05632328,8.504206e-05),
    (7.581427e-05,0.07093211,0.0001126423), (9.544451e-05,0.0893317,0.0001488782), (0.0001201575,0.1125061,0.0001963616),
    (0.0001512693,0.141695,0.0002582494), (0.0001904368,0.1784599,0.0003387685), (0.0002397458,0.224768,0.0004437548),
    (0.000301822,0.2830936,0.0005301852), (0.0003799714,0.356538,0.000586989), (0.0004783557,0.4490148,0.0006539817),
    (0.0006022141,0.5654555,0.0007394996), (0.0007581427,0.7120712,0.0008520668), (0.0009544451,0.8966829,0.001002443),
    (0.001201575,1.12914,0.001204784), (0.001512693,1.421847,0.001477923), (0.001904368,1.790426,0.001846892),
    (0.002397458,2.254551,0.002347335), (0.00301822,2.838999,0.003033708), (0.003799714,3.574987,0.004004374),
    (0.004783557,4.501845,0.005440774), (0.006022141,5.669147,0.007618192), (0.007581427,7.139382,0.01084919),
    (0.009544451,8.991299,0.01545265), (0.01201575,11.32413,0.0218294), (0.01512693,14.26291,0.0305603),
    (0.01904368,17.96525,0.04245615), (0.02397458,22.62982,0.05861354), (0.0301822,28.50701,0.0805215),
    (0.03799714,35.91256,0.1103093), (0.04783557,45.24463,0.1513078), (0.06022141,57.00556,0.209315),
    (0.07581427,71.82982,0.2907996), (0.09544451,90.51922,0.4332077), (0.1201575,114.1031,0.7538934),
    (0.1512693,143.9212,1.469837), (0.1904368,181.7351,3.015666), (0.2397458,229.9396,6.391333),
    (0.301822,291.9339,13.76023), (0.3799714,372.8351,29.83867), (0.4783557,480.8905,64.66773),
    (0.6022141,630.2646,138.9974), (0.7581427,846.4804,294.4539), (0.9544451,1176.854,612.131),
    (1.201575,1710.142,1246.394), (1.512693,2613.522,2491.312), (1.904368,4204.444,4921.525),
    (2.397458,7093.953,9679.966), (3.01822,12472.37,19042.89), (3.799714,22675.89,37535.07),
    (4.783557,42310.5,74150.3), (6.022141,80484.02,146764.9),
]
# Official CompOSE eos.mr TOV benchmarks (M_TOV, R_1.4, R_2.08, R_2.10, R_TOV) extracted directly from CompOSE IDs 236-243:
COMPOSE_MR_BENCH = {
    "QHC21-A_chi": (2.1851, 12.3686, 12.0521, 11.9884, 11.2350),
    "QHC21-B_chi": (2.2487, 12.3679, 12.3007, 12.2675, 11.4153),
    "QHC21-C_chi": (2.3089, 12.3588, 12.4432, 12.4260, 11.5640),
    "QHC21-D_chi": (2.3658, 12.3465, 12.5180, 12.5116, 11.6952),
    "QHC21T-A_T": (2.1345, 11.8423, 11.4606, 11.3579, 10.8727),
    "QHC21T-B_T": (2.2009, 11.8570, 11.8191, 11.7757, 11.0723),
    "QHC21T-C_T": (2.2588, 11.7483, 11.8613, 11.8405, 11.1370),
    "QHC21T-D_T": (2.3175, 11.7559, 11.9865, 11.9784, 11.2858),
}


def build_compose_qhc_eos(variant):
    """Construct official CompOSE QHC21 (IDs 240-243) or QHC21T (IDs 236-239) tabulated EOS."""
    if variant in COMPOSE_QHC21_HIGH:
        rows = COMPOSE_QHC21_LOW + COMPOSE_QHC21_HIGH[variant]
        name = f"QHC21-{variant}"
    elif variant in COMPOSE_QHC21T_HIGH:
        rows = COMPOSE_QHC21T_LOW + COMPOSE_QHC21T_HIGH[variant]
        name = f"QHC21T-{variant}"
    else:
        raise ValueError(f"Unknown QHC21 variant: {variant}")
    arr = np.asarray(rows, dtype=float)
    nb, eps, P = arr[:, 0], arr[:, 1], arr[:, 2]
    eos = TabulatedEOS(eps, P, n_arr=nb, name=name)
    eos.meta = {"cs2_grid": np.gradient(P, eps)}
    return eos


def build_compose_togashi_eos():
    """Construct official CompOSE ID 108 Togashi (TNTYST) EOS in cold e^- + mu^- beta-equilibrium."""
    arr = np.asarray(COMPOSE_TOGASHI_BETA, dtype=float)
    nb, eps, P = arr[:, 0], arr[:, 1], arr[:, 2]
    eos = TabulatedEOS(eps, P, n_arr=nb, name="Togashi")
    cs_ep = CubicSpline(np.log(eps), np.log(P))
    cs2_s = cs_ep.derivative()(np.log(eps)) * (P / eps)
    n_acaus = float(np.interp(1.0, cs2_s[nb > 0.2], nb[nb > 0.2]))
    eos.meta = {"cs2_grid": cs2_s, "n_acaus_fm3": n_acaus}
    return eos


def build_cheftex_h24_eos(fit_mode="ols_eps", name="ChEFTex(H24)"):
    """
    Reconstruct ChEFTex(H24) directly from Hensh et al. (2025, arXiv:2407.09446 App. B):
    Togashi crust (<0.5 n0) + Drischler+21 N3LO ChEFT nuclear liquid ([0.5, 1.5] n0)
    taken from CompOSE ID 240 (COMPOSE_QHC21_LOW), extended above 1.5 n0 by fitting
    eps(u) = sum_{k=0}^3 c_k u^k (u = n_B / n0) to the 50 ChEFT points in [0.5, 1.5] n0.
    """
    arr = np.asarray(COMPOSE_QHC21_LOW, dtype=float)
    nb_lo, eps_lo, p_lo = arr[:, 0], arr[:, 1], arr[:, 2]
    m_fit = (nb_lo >= 0.5 * N0_SAT) & (nb_lo <= 1.5 * N0_SAT)
    u_fit = nb_lo[m_fit] / N0_SAT
    e_fit, p_fit = eps_lo[m_fit], p_lo[m_fit]
    A_e = np.column_stack([np.ones_like(u_fit), u_fit, u_fit ** 2, u_fit ** 3])
    if fit_mode == "ols_eps":
        cc, _, _, _ = np.linalg.lstsq(A_e, e_fit, rcond=None)
    elif fit_mode == "ols_eps_p":
        A_p = np.column_stack([-np.ones_like(u_fit), np.zeros_like(u_fit), u_fit ** 2, 2.0 * (u_fit ** 3)])
        we, wp = 1.0 / np.maximum(e_fit, 1.0), 1.0 / np.maximum(p_fit, 0.1)
        cc, _, _, _ = np.linalg.lstsq(np.vstack([A_e * we[:, None], A_p * wp[:, None]]),
                                      np.concatenate([e_fit * we, p_fit * wp]), rcond=None)
    elif fit_mode == "match_p05_10_15":
        u15 = float(u_fit[-1])
        M_m = np.array([
            [-1.0, 0.0, 0.5 ** 2, 2.0 * (0.5 ** 3)],
            [-1.0, 0.0, 1.0 ** 2, 2.0 * (1.0 ** 3)],
            [-1.0, 0.0, u15 ** 2, 2.0 * (u15 ** 3)],
            [1.0, u15, u15 ** 2, u15 ** 3],
        ])
        cc = np.linalg.solve(M_m, [float(p_fit[0]), float(np.interp(1.0, u_fit, p_fit)),
                                   float(p_fit[-1]), float(e_fit[-1])])
    else:
        raise ValueError(f"Unknown ChEFTex fit_mode: {fit_mode}")

    u_hi = np.geomspace(1.52, 10.0, 280)
    e_hi = cc[0] + cc[1] * u_hi + cc[2] * (u_hi ** 2) + cc[3] * (u_hi ** 3)
    p_hi = -cc[0] + cc[2] * (u_hi ** 2) + 2.0 * cc[3] * (u_hi ** 3)
    cs2_hi = (2.0 * cc[2] * u_hi + 6.0 * cc[3] * (u_hi ** 2)) / (cc[1] + 2.0 * cc[2] * u_hi + 3.0 * cc[3] * (u_hi ** 2))
    cs2_lo = np.gradient(p_lo, eps_lo)
    eos = TabulatedEOS(np.concatenate([eps_lo, e_hi]), np.concatenate([p_lo, p_hi]),
                       n_arr=np.concatenate([nb_lo, u_hi * N0_SAT]), name=name)
    u_acaus = float(u_hi[np.argmax(cs2_hi >= 1.0)]) if np.any(cs2_hi >= 1.0) else float("nan")
    eos.meta = {"coeffs": cc, "u_acaus": u_acaus, "cs2_grid": np.concatenate([cs2_lo, cs2_hi])}
    return eos


def _tabulated_eos_worker(spec):
    kind, arg, nm, fam = spec
    if kind == "qhc":
        eos_obj = build_compose_qhc_eos(arg)
    elif kind == "togashi":
        eos_obj = build_compose_togashi_eos()
    elif kind == "cheftex":
        eos_obj = build_cheftex_h24_eos(arg, nm)
    else:
        raise ValueError(kind)
    rec = eval_eos_record(eos_obj, fam, nm, exact_lookup=True, p_surf_ratio=1e-14,
                          pc_min=4.0, n_pts=120, n_steps=320)
    if kind == "togashi" and rec is not None:
        tog_n_seq = np.interp(rec["seq"]["eps_c"], eos_obj.eps, eos_obj.n)
        rec["meta"]["m_acaus"] = float(np.interp(eos_obj.meta["n_acaus_fm3"], tog_n_seq, rec["seq"]["M"]))
    return rec


def _nuc3b_scan_worker(args):
    mode, fam_lbl, p1, p15 = args
    eos = build_nucleonic_3body_eos(float(p1), float(p15), mode=mode, causal_cap=True)
    return mode, eval_eos_record(eos, fam_lbl)

# =============================================================================
# MAIN VERIFICATION PIPELINE
# =============================================================================
def main():
    t_start = time.time()
    n_workers = _effective_cpus()
    print(f"PC-3746 Verification Suite (workers={n_workers})", flush=True)

    # -------------------------------------------------------------------------
    # SECTION 1: Read+09 TOV + Tidal Benchmark
    # -------------------------------------------------------------------------
    print("\n=== 1. TOV + TIDAL SOLVER BENCHMARK (Read+09 arXiv:0812.2163 Table III) ===")
    # Read+09 Table III (arXiv:0812.2163 lines 1645-1675): (name, lp1, g1, g2, g3, M_PP_ref, R14_PP_ref, family)
    # where M_PP_ref = M_exact*(1 + err_M%/100) and R14_PP_ref = R14_exact*(1 + err_R%/100)
    read09_bench = [
        ("SLy",  34.384, 3.005, 2.988, 2.851, 2.049 * 1.0002, 11.736 * 0.9979, "Nucleonic Skyrme"),
        ("AP4",  34.269, 2.830, 3.445, 3.348, 2.213 * 0.9892, 11.428 * 0.9910, "Nucleonic 2N+3N"),
        ("AP3",  34.392, 3.166, 3.573, 3.281, 2.390 * 0.9900, 12.094 * 0.9904, "Nucleonic 2N+3N"),
        ("WFF1", 34.031, 2.519, 3.791, 3.660, 2.133 * 0.9971, 10.414 * 1.0002, "Nucleonic 2N+3N"),
        ("WFF2", 34.233, 2.888, 3.475, 3.517, 2.198 * 0.9986, 11.159 * 0.9972, "Nucleonic 2N+3N"),
        ("ENG",  34.437, 3.514, 3.130, 3.168, 2.240 * 0.9995, 12.059 * 0.9931, "Nucleonic DBHF"),
        ("MPA1", 34.495, 3.446, 3.572, 2.887, 2.461 * 0.9984, 12.473 * 0.9974, "Nucleonic DBHF"),
        ("H4",   34.669, 2.909, 2.246, 2.144, 2.032 * 0.9915, 13.774 * 1.0134, "Hyperonic RMF"),
        ("MS1b", 34.855, 3.456, 3.011, 1.425, 2.776 * 0.9897, 14.583 * 0.9968, "Nucleonic RMF"),
        ("ALF2", 34.616, 4.070, 2.411, 1.890, 2.086 * 0.9474, 13.188 * 0.9634, "Hybrid 1PT"),
    ]
    read09_records = []
    max_dm, max_dr = 0.0, 0.0
    print(f"{'EOS':6s} | {'M_TOV(PP_ref)':14s} | {'R1.4(PP_ref)':15s} | {'R2.1':5s} | {'dR':6s} | {'Lam14':5s} | {'cs2@2.1':7s}")
    for name, lp1, g1, g2, g3, m_ref, r_ref, fam in read09_bench:
        eos = build_read09_eos(lp1, g1, g2, g3, name=name)
        rec = eval_eos_record(eos, fam, name)
        read09_records.append(rec)
        max_dm = max(max_dm, abs(rec["M_TOV"] - m_ref))
        max_dr = max(max_dr, abs(rec["R_14"] - r_ref))
        r21_s = f"{rec['R_21']:5.2f}" if rec["R_21"] else "  ---"
        dr_s = f"{rec['dR']:+6.2f}" if rec["dR"] is not None else "   ---"
        cs_s = f"{rec['cs2_21']:7.2f}" if rec["cs2_21"] else "    ---"
        print(f"{name:6s} | {rec['M_TOV']:.3f}({m_ref:.3f}) | {rec['R_14']:5.2f}({r_ref:5.2f}) | {r21_s} | {dr_s} | {rec['Lam_14']:5.0f} | {cs_s}")
    print(f"Max Read+09 Table III PP-fit discrepancy: |dM_TOV|={max_dm:.4f} Msun, |dR_1.4|={max_dr:.3f} km")
    assert len(read09_records) == 10, "All 10 Read+09 benchmarks must succeed"
    assert max_dm < 0.005 and max_dr < 0.04, "Read+09 benchmark failed!"
    r09_map = {r["name"]: r for r in read09_records}
    assert r09_map["SLy"]["M_TOV"] < 2.10 and r09_map["ALF2"]["M_TOV"] < 2.10 and r09_map["H4"]["M_TOV"] < 2.10
    assert r09_map["AP4"]["M_TOV"] > 2.15 and r09_map["AP3"]["M_TOV"] > 2.30 and r09_map["MPA1"]["M_TOV"] > 2.40

    # -------------------------------------------------------------------------
    # SECTION 2: Konstantinou & Morsink (2022) Spin-Oblateness Corrections
    # -------------------------------------------------------------------------
    print("\n=== 2. SPIN-OBLATENESS CORRECTIONS (Konstantinou & Morsink 2022, arXiv:2206.12515) ===")
    ms_b, rs_b, _, _ = km22_inverse(1.44, 13.02, 200.0)
    mf_b, rf_b, on_b, _ = km22_forward(1.4, 11.0, 400.0)
    print(f"KM22 inverse benchmark (1.44 Msun, 13.02 km, 200 Hz): M*={ms_b:.3f} (ref 1.43), R*={rs_b:.3f} km (ref 12.94)")
    print(f"KM22 forward benchmark (1.40 Msun, 11.00 km, 400 Hz): On={on_b:.3f} (0.309), dM/M*={(mf_b-1.4)/1.4:.4f} (0.015), dR/R*={(rf_b-11.0)/11.0:.4f} (0.014)")
    assert abs(ms_b - 1.43) < 0.01 and abs(rs_b - 12.94) < 0.01
    assert abs(on_b - 0.309) < 0.002 and abs((mf_b - 1.4) / 1.4 - 0.015) < 0.002 and abs((rf_b - 11.0) / 11.0 - 0.014) < 0.003
    for pk, pinfo in PULSARS.items():
        for dist in (pinfo["M"], pinfo["R_eq"]):
            q_err = np.max(np.abs(dist.cdf_raw(np.array([dist.m - dist.s_lo, dist.m, dist.m + dist.s_hi]))
                                  - np.array([0.15865525, 0.5, 0.84134475])))
            assert q_err < 1e-8, f"Quantile calibration failed for {pk}: err={q_err}"
    q_err_gw = np.max(np.abs(GW170817_LOGLAM14.cdf_raw(np.array([GW170817_LOGLAM14.m - GW170817_LOGLAM14.s_lo,
                                                                 GW170817_LOGLAM14.m,
                                                                 GW170817_LOGLAM14.m + GW170817_LOGLAM14.s_hi]))
                             - np.array([0.15865525, 0.5, 0.84134475])))
    assert q_err_gw < 1e-8, f"GW170817 calibration failed: err={q_err_gw}"
    spin_shifts = {}
    print(f"{'Pulsar/Analysis':18s} | {'nu[Hz]':6s} | {'M_rot':5s} | {'R_eq':6s} | {'dM[Msun]':8s} | {'dR[km]':7s} | {'dR@+1sig':8s}")
    for pk in ["J0437_Stammler26", "J0740_Salmi24", "J0740_Dittmann24", "J1614_Mauviard26", "J0614_Mauviard25", "J0030_Kini26"]:
        p = PULSARS[pk]
        m0, r0 = p["M"].m, p["R_eq"].m
        ms, rs, _, _ = km22_inverse(m0, r0, p["nu_hz"])
        rhi = r0 + p["R_eq"].s_hi
        _, rshi, _, _ = km22_inverse(m0, rhi, p["nu_hz"])
        spin_shifts[pk] = (ms - m0, rs - r0, rshi - rhi)
        assert (ms - m0) < 0.0 and (rs - r0) < 0.0 and (rshi - rhi) < (rs - r0)
        print(f"{pk:18s} | {p['nu_hz']:6.1f} | {m0:5.3f} | {r0:6.3f} | {ms-m0:+8.4f} | {rs-r0:+7.4f} | {rshi-rhi:+8.4f}")
    assert abs(spin_shifts["J0437_Stammler26"][1] - (-0.0342)) < 0.002
    assert abs(spin_shifts["J0740_Salmi24"][1] - (-0.1137)) < 0.003
    assert abs(spin_shifts["J1614_Mauviard26"][1] - (-0.0381)) < 0.002

    # -------------------------------------------------------------------------
    # SECTION 3: Two-Sided Prior-Independent Causal Envelope
    # -------------------------------------------------------------------------
    print("\n=== 3. TWO-SIDED PRIOR-INDEPENDENT CAUSAL ENVELOPE (1.4->2.0, 1.4->2.1, 1.937->2.1) ===", flush=True)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        des = np.concatenate([[0.0], np.geomspace(1.0, 480.0, 120)])
        dc_soft = [r for r in ex.map(_solve_dc_worker, [(G_SOFT, float(d), 1.0) for d in des]) if r is not None]
        dc_stiff = [r for r in ex.map(_solve_dc_worker, [(G_STIFF, float(d), 1.0) for d in des]) if r is not None]
        conf_soft = [r for r in ex.map(_solve_dc_worker, [(G_SOFT, float(d), 1.0 / 3.0) for d in np.linspace(0.0, 120.0, 40)]) if r is not None]

        floor_tasks = [(gv, de1, float(pt), c1)
                       for gv in [G_SOFT, G_STIFF]
                       for de1 in [0.0, 35.0, 85.0, 150.0, 220.0]
                       for c1 in [1.0, 0.7, 0.45]
                       for pt in np.geomspace(15.0, 180.0, 10)]
        floor_res = [r for r in ex.map(_solve_floor_worker, floor_tasks, chunksize=6) if r is not None]
        rand_res = [r for r in ex.map(_random_causal_worker, range(1500), chunksize=25) if r is not None]

        # Section 5 Bayesian EOS ensemble + Section 6 tabulated CompOSE & Nuc3B scans inside the same pool
        bayes_tasks = [("PP", 500000 + i) for i in range(20000)] + [("CS", 600000 + i) for i in range(20000)]
        bayes_samples = [r for r in ex.map(_bayes_eos_worker, bayes_tasks, chunksize=80) if r is not None]

        tab_tasks = [
            ("qhc", "A_chi", "QHC21-A_chi", "QHC (ChEFT)"),
            ("qhc", "B_chi", "QHC21-B_chi", "QHC (ChEFT)"),
            ("qhc", "C_chi", "QHC21-C_chi", "QHC (ChEFT)"),
            ("qhc", "D_chi", "QHC21-D_chi", "QHC (ChEFT)"),
            ("qhc", "A_T",   "QHC21T-A_T",  "QHC (Togashi)"),
            ("qhc", "B_T",   "QHC21T-B_T",  "QHC (Togashi)"),
            ("qhc", "C_T",   "QHC21T-C_T",  "QHC (Togashi)"),
            ("qhc", "D_T",   "QHC21T-D_T",  "QHC (Togashi)"),
            ("togashi", None, "Togashi",    "Nucleonic 2N+3N"),
            ("cheftex", "ols_eps",       "ChEFTex(H24)",          "Nucleonic 3B-ext"),
            ("cheftex", "ols_eps_p",     "ChEFTex_ols_eps_p",     "Nucleonic 3B-ext"),
            ("cheftex", "match_p05_10_15","ChEFTex_match_p05_10_15","Nucleonic 3B-ext"),
        ]
        tab_results = list(ex.map(_tabulated_eos_worker, tab_tasks))

        nuc3b_tasks = [(mode, fam_lbl, float(p1), float(p15))
                       for mode, fam_lbl in [("contact", "Nuc3B-contact"), ("cheftex", "Nuc3B-ChEFTex")]
                       for p1 in np.linspace(1.6, 2.8, 7)
                       for p15 in np.linspace(4.5, 11.5, 15)]
        nuc3b_results = list(ex.map(_nuc3b_scan_worker, nuc3b_tasks, chunksize=5))

    # Kurkela & Malik (2606.25186) (1.4, 2.0) benchmark
    dc20_s = [r for r in dc_soft if r["R_20"] is not None]
    dc20_h = [r for r in dc_stiff if r["R_20"] is not None]
    r14_20s = np.array([r["R_14"] for r in dc20_s]); r20_s_arr = np.array([r["R_20"] for r in dc20_s])
    lam14_20s = np.array([r["Lam_14"] for r in dc20_s])
    r14_20h = np.array([r["R_14"] for r in dc20_h]); r20_h_arr = np.array([r["R_20"] for r in dc20_h])
    i20s, i20h = np.argsort(r14_20s), np.argsort(r14_20h)
    r14_20s, r20_s_arr, lam14_20s = r14_20s[i20s], r20_s_arr[i20s], lam14_20s[i20s]
    r14_20h, r20_h_arr = r14_20h[i20h], r20_h_arr[i20h]
    a20_s, b20_s = np.polyfit(r14_20s, r20_s_arr, 1)
    a20_h, b20_h = np.polyfit(r14_20h, r20_h_arr, 1)
    p20_exp, p20_lnA = np.polyfit(np.log(lam14_20s), np.log(r20_s_arr), 1)
    r20_115_s = float(np.interp(11.5, r14_20s, r20_s_arr))
    r20_115_h = float(np.interp(11.5, r14_20h, r20_h_arr))
    r20_fit_115_s = float(a20_s * 11.5 + b20_s)
    r20_fit_115_h = float(a20_h * 11.5 + b20_h)
    print(f"KM26 (1.4->2.0) benchmark:")
    print(f"  Soft  fit: R20_max = {a20_s:.3f}*R14 {b20_s:+.3f} (KM26: 1.155*R14 - 1.109); fit@11.5={r20_fit_115_s:.3f}, direct@11.5={r20_115_s:.3f} (KM26 fit: 12.174, rms 0.070)")
    print(f"  Stiff fit: R20_max = {a20_h:.3f}*R14 {b20_h:+.3f} (KM26: 1.158*R14 - 1.264); fit@11.5={r20_fit_115_h:.3f}, direct@11.5={r20_115_h:.3f} (KM26 fit: 12.053, rms 0.065)")
    print(f"  Lambda20:  R20_max = {math.exp(p20_lnA):.3f}*Lam14^{p20_exp:.3f} (KM26: 4.474*Lam14^0.171)")
    assert abs(r20_fit_115_s - 12.174) < 0.06 and abs(r20_fit_115_h - 12.053) < 0.06

    # New (1.4, 2.1) & (1.937, 2.1) ceilings
    dc21_s = [r for r in dc_soft if r["R_21"] is not None]
    dc21_h = [r for r in dc_stiff if r["R_21"] is not None]
    idx_s = np.argsort([r["R_14"] for r in dc21_s])
    idx_h = np.argsort([r["R_14"] for r in dc21_h])
    r14_s = np.array([dc21_s[i]["R_14"] for i in idx_s])
    r19_s = np.array([dc21_s[i]["R_1937"] for i in idx_s])
    r21_s = np.array([dc21_s[i]["R_21"] for i in idx_s])
    lam14_s = np.array([dc21_s[i]["Lam_14"] for i in idx_s])
    pqcd_pass = sum(1 for r in dc21_s if r.get("pqcd_21", False))

    r14_h = np.array([dc21_h[i]["R_14"] for i in idx_h])
    r19_h = np.array([dc21_h[i]["R_1937"] for i in idx_h])
    r21_h = np.array([dc21_h[i]["R_21"] for i in idx_h])

    a21_s, b21_s = np.polyfit(r14_s, r21_s, 1)
    rms21_s = float(np.sqrt(np.mean((r21_s - (a21_s * r14_s + b21_s)) ** 2)))
    a21_h, b21_h = np.polyfit(r14_h, r21_h, 1)
    rms21_h = float(np.sqrt(np.mean((r21_h - (a21_h * r14_h + b21_h)) ** 2)))
    p21_exp, p21_lnA = np.polyfit(np.log(lam14_s), np.log(r21_s), 1)
    rms21_lam = float(np.sqrt(np.mean((r21_s - math.exp(p21_lnA) * (lam14_s ** p21_exp)) ** 2)))
    a19_s, b19_s = np.polyfit(r19_s, r21_s, 1)
    rms19_s = float(np.sqrt(np.mean((r21_s - (a19_s * r19_s + b19_s)) ** 2)))
    a19_h, b19_h = np.polyfit(r19_h, r21_h, 1)
    rms19_h = float(np.sqrt(np.mean((r21_h - (a19_h * r19_h + b19_h)) ** 2)))

    # New (1.4, 2.1) causal floor
    fl_r14 = np.array([r["R_14"] for r in floor_res])
    fl_r21 = np.array([r["R_21"] for r in floor_res])
    n1_r14 = np.array([r["R_14"] for r in rand_res if not r["has_1pt"]])
    n1_r21 = np.array([r["R_21"] for r in rand_res if not r["has_1pt"]])
    r14_bins = np.arange(9.5, 14.51, 0.25)
    r14_fl_pts, r21_fl_pts = [], []
    for rb in r14_bins:
        m = (fl_r14 >= rb - 0.15) & (fl_r14 <= rb + 0.15)
        if np.any(m):
            r14_fl_pts.append(float(rb))
            r21_fl_pts.append(float(np.min(fl_r21[m])))
    r14_fl_arr, r21_fl_arr = np.array(r14_fl_pts), np.array(r21_fl_pts)
    mf = (r14_fl_arr >= 9.75) & (r14_fl_arr <= 14.25)
    c_fl = np.polyfit(r14_fl_arr[mf], r21_fl_arr[mf], 2)
    rms_fl = float(np.sqrt(np.mean((r21_fl_arr[mf] - np.polyval(c_fl, r14_fl_arr[mf])) ** 2)))

    # Strict domain-consistent adversarial verification (no endpoint clamping beyond soft DC max!)
    rr14 = np.array([r["R_14"] for r in rand_res])
    rr19 = np.array([r["R_1937"] for r in rand_res])
    rr21 = np.array([r["R_21"] for r in rand_res])
    rlam = np.array([r["Lam_14"] for r in rand_res])
    in_s14 = rr14 <= r14_s[-1]
    in_s19 = rr19 <= r19_s[-1]
    idx19_s = np.argsort(r19_s)
    max_exc_14 = float(np.max(rr21[in_s14] - np.interp(rr14[in_s14], r14_s, r21_s)))
    max_exc_19 = float(np.max(rr21[in_s19] - np.interp(rr19[in_s19], r19_s[idx19_s], r21_s[idx19_s])))

    # Conformal (cs2 = 1/3) existence window
    conf_21 = [r for r in conf_soft if r["R_21"] is not None]
    cr14 = [r["R_14"] for r in conf_21]; cr21 = [r["R_21"] for r in conf_21]

    print(f"NEW (1.4->2.1) Causal Ceiling (soft,  pQCD {pqcd_pass}/{len(dc21_s)}): R21_max = {a21_s:.4f}*R14 {b21_s:+.4f} km (rms={rms21_s:.4f})")
    print(f"NEW (1.4->2.1) Causal Ceiling (stiff):               R21_max = {a21_h:.4f}*R14 {b21_h:+.4f} km (rms={rms21_h:.4f})")
    print(f"NEW (1.4->2.1) Lambda Ceiling (soft):                R21_max = {math.exp(p21_lnA):.4f}*Lam14^{p21_exp:.4f} km (rms={rms21_lam:.4f})")
    print(f"NEW (1.937->2.1) Ceiling (soft / stiff):             {a19_s:.4f}*R1937 {b19_s:+.4f} (rms={rms19_s:.4f}) / {a19_h:.4f}*R1937 {b19_h:+.4f} (rms={rms19_h:.4f})")
    print(f"NEW (1.4->2.1) Causal Floor (1PT+cs2=1):             R21_min = {c_fl[0]:+.4f}*R14^2 {c_fl[1]:+.4f}*R14 {c_fl[2]:+.4f} km (rms={rms_fl:.4f})")
    print(f"Adversarial check (N_valid={len(rand_res)}/1500; N_in_soft={int(np.sum(in_s14))}, R14<={r14_s[-1]:.3f}): max excess (1.4->2.1)={max_exc_14:+.4f} km, (1.937->2.1)={max_exc_19:+.4f} km")
    print(f"Conformal saturator (cs2=1/3, M_TOV>=2.1): exists ONLY for R14 in [{min(cr14):.2f}, {max(cr14):.2f}] km, R21 in [{min(cr21):.2f}, {max(cr21):.2f}] km")
    assert pqcd_pass == len(dc21_s) and len(dc21_s) >= 110, "All direct-causal saturators must be pQCD-compatible"
    assert rms21_s < 0.05 and rms21_h < 0.04 and rms21_lam < 0.04 and rms19_s < 0.03 and rms_fl < 0.04
    assert len(rand_res) >= 1200 and max_exc_14 < 0.04 and max_exc_19 < 0.02
    assert min(cr14) > 12.50 and max(cr14) < 14.10, "Conformal saturator must lie above 12.5 km"
    r21_115_min = float(np.interp(11.5, r14_fl_arr, r21_fl_arr))
    r21_115_max_h = float(np.interp(11.5, r14_h, r21_h))
    r21_115_max_s = float(np.interp(11.5, r14_s, r21_s))
    assert 9.5 < r21_115_min < 10.0 and 12.0 < r21_115_max_h < r21_115_max_s < 12.6

    print("Two-sided causal bounds at reference R_1.4 values:")
    for rv in [11.0, 11.5, 12.0, 12.5]:
        rmax_s = float(np.interp(rv, r14_s, r21_s))
        rmax_h = float(np.interp(rv, r14_h, r21_h))
        rmin = float(np.interp(rv, r14_fl_arr, r21_fl_arr))
        mn1 = (n1_r14 >= rv - 0.25) & (n1_r14 <= rv + 0.25)
        n1_s = f"{float(np.min(n1_r21[mn1])):5.2f}" if np.any(mn1) else "  N/A"
        n1_dr = f"{rv - float(np.min(n1_r21[mn1])):+5.2f}" if np.any(mn1) else "  N/A"
        print(f"  R1.4={rv:4.1f} km: R21 in [{rmin:5.2f}, {rmax_s:5.2f}] (stiff max {rmax_h:5.2f}; no-1PT min {n1_s}) "
              f"-> dR in [{rv-rmax_s:+5.2f}, {rv-rmin:+5.2f}] km (no-1PT max {n1_dr})")

    # Causal R14(Lambda14) two-sided envelope for GW170817 conditioning
    all_r14 = np.concatenate([r14_s, r14_h, fl_r14, rr14])
    all_lam = np.concatenate([lam14_s, [dc21_h[i]["Lam_14"] for i in idx_h], [r["Lam_14"] for r in floor_res], rlam])
    ok_l = np.isfinite(all_lam) & (all_lam > 40.0) & (all_lam < 3000.0)
    all_r14, all_lam = all_r14[ok_l], all_lam[ok_l]
    log_l_bins = np.linspace(math.log(70.0), math.log(1500.0), 18)
    lam_x, r14_lo_l, r14_hi_l = [], [], []
    for j in range(len(log_l_bins) - 1):
        m = (np.log(all_lam) >= log_l_bins[j]) & (np.log(all_lam) < log_l_bins[j + 1])
        if np.sum(m) >= 5:
            lam_x.append(math.exp(0.5 * (log_l_bins[j] + log_l_bins[j + 1])))
            r14_lo_l.append(float(np.min(all_r14[m])))
            r14_hi_l.append(float(np.max(all_r14[m])))
    lam_x, r14_lo_l, r14_hi_l = np.array(lam_x), np.array(r14_lo_l), np.array(r14_hi_l)

    # -------------------------------------------------------------------------
    # SECTION 4: Prior-Independent Causal Conditioning of 2026 Observations
    # -------------------------------------------------------------------------
    print("\n=== 4. PRIOR-INDEPENDENT CAUSAL CONDITIONING (2026 NICER + SPIN + GW170817) ===")
    idxL = np.argsort(lam14_s)
    def R21_max(x): return np.interp(x, r14_s, r21_s, left=0.0, right=20.0)
    def R21_min(x): return np.interp(x, r14_fl_arr, r21_fl_arr, left=8.76, right=r21_fl_arr[-1])
    def R21_max_19(x): return np.interp(x, r19_s[idx19_s], r21_s[idx19_s], left=0.0, right=20.0)
    def R19_max_14(x): return np.interp(x, r14_s, r19_s, left=0.0, right=20.0)
    def R21_max_L(x): return np.interp(x, lam14_s[idxL], r21_s[idxL], left=0.0, right=20.0)
    def R14_lo_L(x): return np.interp(x, lam_x, r14_lo_l, left=8.5, right=r14_lo_l[-1])
    def R14_hi_L(x): return np.interp(x, lam_x, r14_hi_l, left=10.5, right=15.0)

    rng_c = np.random.default_rng(20261229)
    N_mc = 600000
    def draw_sp(pk):
        p = PULSARS[pk]
        mr, re = p["M"].sample(N_mc, rng_c), p["R_eq"].sample(N_mc, rng_c)
        _, rs, _, _ = km22_inverse(mr, re, p["nu_hz"])
        return rs, re

    r0437_s, r0437_raw = draw_sp("J0437_Stammler26")
    _, r0437_c24 = draw_sp("J0437_Choudhury24")
    r0614_s, r0614_raw = draw_sp("J0614_Mauviard25")
    r1614_s, r1614_raw = draw_sp("J1614_Mauviard26")
    r0740_s, r0740_raw = draw_sp("J0740_Salmi24")
    r0437_im, _ = draw_sp("J0437_Miller26a")
    r0614_im, _ = draw_sp("J0614_Miller26b")
    r0740_im, _ = draw_sp("J0740_Dittmann24")
    lam_gw = np.exp(GW170817_LOGLAM14.sample(N_mc, rng_c))

    # KM26 benchmark (C24 J0437 + J0614 + S24 J0740, (1.4->2.0) upper bound only, no spin)
    ok_km = (r0740_raw <= np.interp(r0437_c24, r14_20s, r20_s_arr, left=0.0, right=20.0)) & \
            (r0740_raw <= np.interp(r0614_raw, r14_20s, r20_s_arr, left=0.0, right=20.0))
    print(f"KM26 conditioning benchmark (C24+J0614+S24, no spin): f_pass={100*np.mean(ok_km):.2f}% (KM26: 7.5%), J0740 med={np.median(r0740_raw[ok_km]):.2f} km (KM26: ~11.4)")
    assert 0.07 < float(np.mean(ok_km)) < 0.095 and abs(float(np.median(r0740_raw[ok_km])) - 11.4) < 0.25

    cond_scenarios = [
        ("XPSI26_3psr_nospin", r0437_raw, r0614_raw, r1614_raw, r0740_raw, False, False),
        ("XPSI26_3psr_spin",   r0437_s,   r0614_s,   r1614_s,   r0740_s,   False, False),
        ("XPSI26_4psr_J1614",  r0437_s,   r0614_s,   r1614_s,   r0740_s,   True,  False),
        ("XPSI26_4psr_GW",     r0437_s,   r0614_s,   r1614_s,   r0740_s,   True,  True),
        ("IM26_3psr_GW",       r0437_im,  r0614_im,  r1614_s,   r0740_im,  False, True),
        ("IM26_4psr_J1614_GW", r0437_im,  r0614_im,  r1614_s,   r0740_im,  True,  True),
    ]
    print(f"{'Scenario':19s} | {'f_pass':6s} | {'R14 (68% CI)':17s} | {'R21 (68% CI)':17s} | {'dR (68% CI)':18s} | {'dR (95% CI)':15s}")
    cond_summary = {}
    for name, r4, r6, r16, r7, u16, ugw in cond_scenarios:
        ok = (r7 <= R21_max(r4)) & (r7 >= R21_min(r4)) & (r7 <= R21_max(r6)) & (r7 >= R21_min(r6)) & (r4 >= r14_s[0]) & (r6 >= r14_s[0])
        if u16:
            ok &= (r7 <= R21_max_19(r16)) & (r16 <= R19_max_14(r4))
        if ugw:
            ok &= (r7 <= R21_max_L(lam_gw)) & (r4 >= R14_lo_L(lam_gw)) & (r4 <= R14_hi_L(lam_gw))
        q4 = np.quantile(r4[ok], [0.025, 0.16, 0.50, 0.84, 0.975])
        q7 = np.quantile(r7[ok], [0.025, 0.16, 0.50, 0.84, 0.975])
        qdr = np.quantile(r4[ok] - r7[ok], [0.025, 0.16, 0.50, 0.84, 0.975])
        cond_summary[name] = (float(np.mean(ok)), q4, q7, qdr)
        print(f"{name:19s} | {100*np.mean(ok):5.2f}% | {q4[2]:5.2f} [{q4[1]:5.2f},{q4[3]:5.2f}] | "
              f"{q7[2]:5.2f} [{q7[1]:5.2f},{q7[3]:5.2f}] | {qdr[2]:+5.2f} [{qdr[1]:+5.2f},{qdr[3]:+5.2f}] | [{qdr[0]:+5.2f},{qdr[4]:+5.2f}]")
    assert cond_summary["XPSI26_4psr_GW"][0] < 0.005 and 0.10 < cond_summary["XPSI26_4psr_GW"][3][2] < 0.40
    assert cond_summary["XPSI26_4psr_GW"][3][4] < 1.15
    assert cond_summary["IM26_4psr_J1614_GW"][3][2] > cond_summary["XPSI26_4psr_GW"][3][2]

    # -------------------------------------------------------------------------
    # SECTION 5: High-Statistics Bayesian EOS Inference (PP & CS, 24k + 24k)
    # -------------------------------------------------------------------------
    print("\n=== 5. BAYESIAN EOS INFERENCE (20k PP + 20k CS, N3LO chiEFT + pQCD + KM22 SPIN) ===", flush=True)
    pp_s = [s for s in bayes_samples if s["model"] == "PP"]
    cs_s = [s for s in bayes_samples if s["model"] == "CS"]
    print(f"Valid causal+pQCD+M_TOV>=1.85 prior EOSs: PP={len(pp_s)} (M>=2.1: {sum(x['M_TOV']>=2.1 for x in pp_s)}), "
          f"CS={len(cs_s)} (M>=2.1: {sum(x['M_TOV']>=2.1 for x in cs_s)})")
    assert len(pp_s) >= 900 and len(cs_s) >= 1800
    assert sum(x["M_TOV"] >= 2.1 for x in pp_s) >= 400 and sum(x["M_TOV"] >= 2.1 for x in cs_s) >= 650

    data_scenarios = [
        ("S1_XPSI26_spin",    True,  ["J0437_Stammler26", "J0740_Salmi24", "J1614_Mauviard26", "J0614_Mauviard25", "J0030_Kini26"]),
        ("S2_XPSI26_nospin",  False, ["J0437_Stammler26", "J0740_Salmi24", "J1614_Mauviard26", "J0614_Mauviard25", "J0030_Kini26"]),
        ("S3_XPSI26_noJ1614", True,  ["J0437_Stammler26", "J0740_Salmi24", "J0614_Mauviard25", "J0030_Kini26"]),
        ("S4a_IM26_noJ1614",  True,  ["J0437_Miller26a",  "J0740_Dittmann24", "J0614_Miller26b", "J0030_Kini26"]),
        ("S4b_IM26_wJ1614",   True,  ["J0437_Miller26a",  "J0740_Dittmann24", "J1614_Mauviard26", "J0614_Miller26b", "J0030_Kini26"]),
    ]
    post_covs = {}
    post_regs = {}
    bayes_summary = {}
    for m_name, m_list in [("PP", pp_s), ("CS", cs_s)]:
        print(f"\n--- Model {m_name} ---")
        print(f"{'Scenario':17s} | {'ESS(E21)':9s} | {'P>=2.1':6s} | {'R14(95%)':16s} | {'R20-R14(95%)':16s} | {'R21|2.1(95%)':16s} | {'dR14-21(68%)':17s} | {'dR14-21(95%)':15s} | {'P(|dR|<=.3, >=.5, >=1)'}")
        w_store = {}
        m21 = np.array([x["R_21"] is not None for x in m_list])
        r14_21 = np.array([x["R_14"] for x in m_list if x["R_21"] is not None])
        r18_21 = np.array([x["R_18"] for x in m_list if x["R_21"] is not None])
        r21_21 = np.array([x["R_21"] for x in m_list if x["R_21"] is not None])
        dr_21 = r14_21 - r21_21
        for sc_name, use_spin, plist in data_scenarios:
            lk = "ll_sp" if use_spin else "ll_ns"
            lw = np.array([sum(x[lk][p] for p in plist) + x["ll_gw"] for x in m_list])
            lw -= np.max(lw)
            w = np.exp(lw); w /= np.sum(w)
            w_store[sc_name] = w
            ess = 1.0 / float(np.sum(w * w))
            p21 = float(np.sum(w[m21]))
            q14 = weighted_quantiles([x["R_14"] for x in m_list], w, [0.025, 0.50, 0.975])
            m20 = np.array([x["R_20"] is not None for x in m_list])
            qdr20 = weighted_quantiles([x["R_20"] - x["R_14"] for x in m_list if x["R_20"] is not None], w[m20], [0.025, 0.50, 0.975])
            w21 = w[m21]; w21 /= np.sum(w21)
            ess21 = 1.0 / float(np.sum(w21 * w21))
            q21 = weighted_quantiles(r21_21, w21, [0.025, 0.50, 0.975])
            qdr = weighted_quantiles(dr_21, w21, [0.025, 0.16, 0.50, 0.84, 0.975])
            p03 = float(np.sum(w21[np.abs(dr_21) <= 0.3]))
            p05 = float(np.sum(w21[dr_21 >= 0.5]))
            p10 = float(np.sum(w21[dr_21 >= 1.0]))
            bayes_summary[(m_name, sc_name)] = {"ess21": ess21, "p21": p21, "q14": q14, "q21": q21, "qdr": qdr, "p10": p10}
            print(f"{sc_name:17s} | {ess:4.0f}({ess21:3.0f}) | {100*p21:5.1f}% | {q14[1]:5.2f}[{q14[0]:5.2f},{q14[2]:5.2f}] | "
                  f"{qdr20[1]:+5.2f}[{qdr20[0]:+5.2f},{qdr20[2]:+5.2f}] | {q21[1]:5.2f}[{q21[0]:5.2f},{q21[2]:5.2f}] | "
                  f"{qdr[2]:+5.2f}[{qdr[1]:+5.2f},{qdr[3]:+5.2f}] | [{qdr[0]:+5.2f},{qdr[4]:+5.2f}] | "
                  f"{100*p03:4.1f}%/{100*p05:4.1f}%/{100*p10:3.1f}%")
            if sc_name == "S1_XPSI26_spin":
                X4 = np.vstack([dr_21, r14_21, r18_21, r21_21])
                mu4 = np.sum(X4 * w21[None, :], axis=1)
                Xc = X4 - mu4[:, None]
                post_covs[m_name] = (Xc * w21[None, :]) @ Xc.T
                Xreg = np.column_stack([np.ones_like(r14_21), r14_21, r18_21])
                beta = np.linalg.lstsq(Xreg * np.sqrt(w21)[:, None], r21_21 * np.sqrt(w21), rcond=None)[0]
                sd_res = math.sqrt(float(np.sum(w21 * ((r21_21 - Xreg @ beta) ** 2))))
                post_regs[m_name] = (beta, sd_res)

        # S5: 50/50 Systematic Mixture of S1_XPSI26_spin + S4b_IM26_wJ1614
        w_mix = 0.5 * w_store["S1_XPSI26_spin"] + 0.5 * w_store["S4b_IM26_wJ1614"]
        w21 = w_mix[m21]; w21 /= np.sum(w21)
        q14c = weighted_quantiles(r14_21, w21, [0.025, 0.50, 0.975])
        q21 = weighted_quantiles(r21_21, w21, [0.025, 0.50, 0.975])
        qdr = weighted_quantiles(dr_21, w21, [0.025, 0.16, 0.50, 0.84, 0.975])
        p03, p05, p10 = float(np.sum(w21[np.abs(dr_21) <= 0.3])), float(np.sum(w21[dr_21 >= 0.5])), float(np.sum(w21[dr_21 >= 1.0]))
        bayes_summary[(m_name, "S5_SysMix_50_50")] = {"p21": float(np.sum(w_mix[m21])), "q14": q14c, "q21": q21, "qdr": qdr, "p10": p10}
        print(f"{'S5_SysMix_50_50':17s} | {'---':9s} | {100*np.sum(w_mix[m21]):5.1f}% | {q14c[1]:5.2f}[{q14c[0]:5.2f},{q14c[2]:5.2f}] | "
              f"{'---':16s} | {q21[1]:5.2f}[{q21[0]:5.2f},{q21[2]:5.2f}] | {qdr[2]:+5.2f}[{qdr[1]:+5.2f},{qdr[3]:+5.2f}] | "
              f"[{qdr[0]:+5.2f},{qdr[4]:+5.2f}] | {100*p03:4.1f}%/{100*p05:4.1f}%/{100*p10:3.1f}%")
        s1b, s2b, s5b = bayes_summary[(m_name, "S1_XPSI26_spin")], bayes_summary[(m_name, "S2_XPSI26_nospin")], bayes_summary[(m_name, "S5_SysMix_50_50")]
        assert s1b["ess21"] > 100, f"{m_name} ESS21 too small"
        assert s2b["p21"] > s1b["p21"] + 0.015, "Omitting spin must overstate P(M_TOV >= 2.1)"
        assert s2b["q21"][1] > s1b["q21"][1] + 0.05, "Omitting spin must bias R_2.1 upward"
        assert 0.10 < s1b["qdr"][2] < 0.35 and s1b["p10"] < 0.03
        assert s5b["qdr"][4] >= s1b["qdr"][4] - 0.02 and s5b["p10"] < 0.06

    # -------------------------------------------------------------------------
    # SECTION 6: Unified Compatibility Audit of ALL Specified EOS Families
    # -------------------------------------------------------------------------
    print("\n=== 6. UNIFIED EOS COMPATIBILITY AUDIT (ALL SPECIFIED FAMILIES) ===")
    records = list(read09_records)

    # Full TOV + Tidal solutions of tabulated CompOSE EOSs (QHC21 IDs 240-243, QHC21T IDs 236-239,
    # Togashi ID 108 in cold e^-+mu^- beta-eq) and reconstructed ChEFTex(H24) (CompOSE 240 + 2407.09446 App. B)
    tab_records = {}
    cheftex_variants = {}
    max_dm_comp, max_dr_comp = 0.0, 0.0
    print("Tabulated CompOSE / reconstructed ChEFTex(H24) TOV + Tidal solutions & benchmark check:", flush=True)
    for rec in tab_results:
        assert rec is not None and rec["R_21"] is not None, "Tabulated EOS TOV failed!"
        nm = rec["name"]
        if nm.startswith("ChEFTex_"):
            cheftex_variants[nm] = rec
            continue
        records.append(rec)
        tab_records[nm] = rec
        if nm in COMPOSE_MR_BENCH:
            m_b, r14_b, r208_b, r21_b, rmax_b = COMPOSE_MR_BENCH[nm]
            s208 = eval_at_mass(rec["seq"], 2.08)
            dm_i = abs(rec["M_TOV"] - m_b)
            dr_i = max(abs(rec["R_14"] - r14_b), abs(s208["R"] - r208_b),
                       abs(rec["R_21"] - r21_b), abs(rec["R_TOV"] - rmax_b))
            max_dm_comp, max_dr_comp = max(max_dm_comp, dm_i), max(max_dr_comp, dr_i)
            print(f"  {nm:13s}: Mmax={rec['M_TOV']:.3f}({m_b:.3f}) R1.4={rec['R_14']:.3f}({r14_b:.3f}) "
                  f"R2.1={rec['R_21']:.3f}({r21_b:.3f}) Rmax={rec['R_TOV']:.3f}({rmax_b:.3f}) "
                  f"Lam14={rec['Lam_14']:5.1f} cs2@2.1={rec['cs2_21']:.3f}")
    print(f"Max QHC21/QHC21T discrepancy vs CompOSE eos.mr: |dM_TOV|={max_dm_comp:.4f} Msun, |dR|={max_dr_comp:.4f} km")
    assert max_dm_comp < 0.002 and max_dr_comp < 0.015, "CompOSE eos.mr benchmark failed!"

    tog_r = tab_records["Togashi"]
    tog_nac, tog_mac = tog_r["meta"]["n_acaus_fm3"], tog_r["meta"]["m_acaus"]
    print(f"  {'Togashi':13s}: Mmax={tog_r['M_TOV']:.3f}(2.21) R1.4={tog_r['R_14']:.3f}(11.54) "
          f"R2.1={tog_r['R_21']:.3f} Rmax={tog_r['R_TOV']:.3f}(10.19) Lam14={tog_r['Lam_14']:5.1f} "
          f"cs2@2.1={tog_r['cs2_21']:.3f} n_acaus={tog_nac:.3f} fm^-3 (ref 0.90) M_acaus={tog_mac:.3f} (ref 2.16)")
    assert abs(tog_r["M_TOV"] - 2.21) < 0.01 and abs(tog_r["R_14"] - 11.54) < 0.02
    assert abs(tog_r["R_TOV"] - 10.19) < 0.02 and abs(tog_nac - 0.90) < 0.02 and abs(tog_mac - 2.16) < 0.02
    assert 0.85 < tog_r["cs2_21"] < 0.96, "Togashi must be causal at 2.1 Msun (acausal only above 2.16 Msun)"

    ch_r = tab_records["ChEFTex(H24)"]
    cc_ch = ch_r["meta"]["coeffs"]
    print(f"  {'ChEFTex(H24)':13s}: Mmax={ch_r['M_TOV']:.3f}(2.188) R1.4={ch_r['R_14']:.3f}(12.172) "
          f"R2.1={ch_r['R_21']:.3f}(11.216) Rmax={ch_r['R_TOV']:.3f} Lam14={ch_r['Lam_14']:5.1f} "
          f"cs2@2.1={ch_r['cs2_21']:.3f} u_acaus={ch_r['meta']['u_acaus']:.2f} n0 "
          f"c=[{cc_ch[0]:.4f},{cc_ch[1]:.3f},{cc_ch[2]:.4f},{cc_ch[3]:.4f}]")
    assert abs(ch_r["M_TOV"] - 2.188) < 0.005 and abs(ch_r["R_14"] - 12.172) < 0.01 and abs(ch_r["R_21"] - 11.216) < 0.01

    # Cross-check ALL 15 (R, Lambda) entries in Hensh et al. (2025, arXiv:2407.09446 Table 1)
    hensh24_tab1 = [
        ("QHC21-A_chi",  [(1.25, 12.32, 854), (1.375, 12.36, 502), (1.48, 12.39, 329)]),
        ("QHC21-D_chi",  [(1.25, 12.29, 841), (1.375, 12.33, 495), (1.48, 12.37, 326), (1.55, 12.40, 251)]),
        ("QHC21T-A_T",   [(1.25, 11.77, 693), (1.375, 11.84, 411), (1.43, 11.87, 329)]),
        ("QHC21T-D_T",   [(1.25, 11.68, 657), (1.375, 11.75, 389), (1.43, 11.78, 313)]),
        ("Togashi",      [(1.25, 11.57, 587), (1.375, 11.58, 329)]),
        ("ChEFTex(H24)", [(1.25, 12.21, 784), (1.375, 12.17, 437)]),
    ]
    max_dr_h24_qhc, max_dlam_h24_qhc = 0.0, 0.0
    for nm, pts in hensh24_tab1:
        seq_m = tab_records[nm]["seq"]
        for mh, rh, lh in pts:
            sh = eval_at_mass(seq_m, mh)
            dr_h = abs(sh["R"] - rh)
            dl_rel = abs(sh["Lambda"] - lh) / lh
            if nm == "Togashi":
                assert dr_h < 0.04 and dl_rel < 0.025, f"Hensh+24 Togashi mismatch at M={mh}: R={sh['R']:.3f} vs {rh}, Lam={sh['Lambda']:.1f} vs {lh}"
            else:
                max_dr_h24_qhc = max(max_dr_h24_qhc, dr_h)
                max_dlam_h24_qhc = max(max_dlam_h24_qhc, dl_rel)
                assert dr_h < 0.02 and dl_rel < 0.008, f"Hensh+24 {nm} mismatch at M={mh}: R={sh['R']:.3f} vs {rh}, Lam={sh['Lambda']:.1f} vs {lh}"
    print(f"Hensh+24 (2407.09446 Table 1) tidal+radius check (13 QHC21/QHC21T/ChEFTex entries): "
          f"max|dR|={max_dr_h24_qhc:.4f} km, max|dLam/Lam|={100*max_dlam_h24_qhc:.2f}% (Togashi <=0.033 km, <=1.9%)")

    # Bare IdylliQ sweep (proving exclusion for all Lambda)
    print("Bare IdylliQ (2306.04304 / 2410.22758 / 2606.00943) scan across Lambda:")
    for Lam in [200.0, 215.0, 220.0, 240.0, 360.0, 400.0]:
        eos_b = build_idylliq_eos(Lam, include_hyperons=True, add_nuclear_V=False, causal_cap=True, name=f"IdylliQ_bare_{int(Lam)}")
        rec_b = eval_eos_record(eos_b, "IdylliQ (bare)")
        r21_s = f"{rec_b['R_21']:5.2f}" if rec_b["R_21"] else "  ---"
        print(f"  Lambda={Lam:3.0f} MeV (n_sat={eos_b.meta['n_sat_over_n0']:.2f} n0): M_TOV={rec_b['M_TOV']:.3f} Msun, R1.4={rec_b['R_14']:.2f} km, R2.1={r21_s}, Lam14={rec_b['Lam_14']:.0f}")
        if Lam >= 240.0:
            assert rec_b["M_TOV"] < 2.05, f"Bare IdylliQ at Lambda={Lam} must fail M_TOV>=2.1"
        else:
            assert rec_b["R_14"] > 17.0 and rec_b["Lam_14"] > 3000.0, f"Low-Lambda bare IdylliQ must have R14>17 km"
        if Lam in [215.0, 360.0]:
            records.append(rec_b)

    # Nuclear-potential-augmented IdylliQ (testing both soft g1=1.5 and 3B-like g1=2.0,2.3 + hyperon effect)
    eos_hy = build_idylliq_eos(380.0, include_hyperons=True, add_nuclear_V=True, L_sym=35.0, gamma1=2.3, causal_cap=True, name="IdylliQ+V_g23_L35")
    eos_nh = build_idylliq_eos(380.0, include_hyperons=False, add_nuclear_V=True, L_sym=35.0, gamma1=2.3, causal_cap=True, name="IdylliQ+V_nohyp")
    rec_hy, rec_nh = eval_eos_record(eos_hy, "IdylliQ+V_nuc"), eval_eos_record(eos_nh, "IdylliQ+V_nuc")
    print(f"IdylliQ+V_nuc hyperon check (Lam=380, L=35, g1=2.3): |R2.1(hyp) - R2.1(no-hyp)| = {abs(rec_hy['R_21'] - rec_nh['R_21']):.4f} km")
    assert abs(rec_hy["R_21"] - rec_nh["R_21"]) < 0.01, "IdylliQ hyperon softening suppression failed"
    records.append(rec_hy)
    for Lam, Ls, g1, tag in [(410.0, 40.0, 2.0, "IdylliQ+V_g20_L40"), (380.0, 55.0, 1.5, "IdylliQ+V_g15_L55")]:
        records.append(eval_eos_record(build_idylliq_eos(Lam, True, True, Ls, g1, True, tag), "IdylliQ+V_nuc", tag))

    # Zhao-Lattimer beta-equilibrated quarkyonic (PRD 102, 023021 [2020]; 2510.23405)
    for rt, lq, L, g1, tag in [
        (0.30, 800.0, 32.0, 1.75, "ZL_Qyk_compact"),
        (0.30, 800.0, 40.0, 1.30, "ZL_Qyk_L40"),
        (0.30, 800.0, 52.0, 1.75, "ZL_Qyk_L52"),
        (0.40, 800.0, 52.0, 1.75, "ZL_Had_L52"),
    ]:
        records.append(eval_eos_record(build_zhao_lattimer_eos(rt, lq, L, g1, name=tag), "ZL Quarkyonic", tag))

    # chiEFT-constrained Nucleonic 3-body Contact & ChEFTex scan across full N3LO P(1.5 n0)
    for mode, fam_lbl in [("contact", "Nuc3B-contact"), ("cheftex", "Nuc3B-ChEFTex")]:
        sub_1218, sub_1180 = [], []
        for m_i, rec in nuc3b_results:
            if m_i == mode and rec is not None and rec["M_TOV"] >= 2.1:
                if rec["R_14"] <= 12.18:
                    sub_1218.append(rec)
                if rec["R_14"] <= 11.80:
                    sub_1180.append(rec)
        best = max(sub_1218, key=lambda x: x["lls"]["S1_XPSI"])
        best["name"] = f"{fam_lbl}_best"
        records.append(best)
        drs1, drs2 = [x["dR"] for x in sub_1218], [x["dR"] for x in sub_1180]
        print(f"N3LO {fam_lbl:13s} (M>=2.1): R14<=12.18 (N={len(sub_1218):2d}) -> dR=[{min(drs1):+.2f},{max(drs1):+.2f}] (med {np.median(drs1):+.2f}); "
              f"R14<=11.80 (N={len(sub_1180):2d}) -> dR=[{min(drs2):+.2f},{max(drs2):+.2f}] (med {np.median(drs2):+.2f}); "
              f"best(p1={best['meta']['p_n0']:.2f},p15={best['meta']['p_15n0']:.2f})")

    records = [r for r in records if r is not None]
    best_s1 = max(r["lls"]["S1_XPSI"] for r in records if r["M_TOV"] >= 2.1)
    best_s3 = max(r["lls"]["S3_noJ1614"] for r in records if r["M_TOV"] >= 2.1)
    best_s4 = max(r["lls"]["S4a_IM"] for r in records if r["M_TOV"] >= 2.1)
    print(f"\n{'EOS':17s} | {'Family':15s} | {'M_TOV':5s} | {'R1.4':5s} | {'R2.1':5s} | {'dR':6s} | {'Lam14':5s} | {'dL(S1)':7s} | {'dL(S3)':7s} | {'dL(S4a)':7s} | {'Causal@2.1'}")
    for r in sorted(records, key=lambda x: -x["lls"]["S1_XPSI"]):
        r21_s = f"{r['R_21']:5.2f}" if r["R_21"] is not None else "  ---"
        dr_s = f"{r['dR']:+6.2f}" if r["dR"] is not None else "   ---"
        def fmt_dl(v): return "  <-999" if v < -999.0 else f"{v:+7.2f}"
        d1, d3, d4 = r["lls"]["S1_XPSI"] - best_s1, r["lls"]["S3_noJ1614"] - best_s3, r["lls"]["S4a_IM"] - best_s4
        cs_s = "M<2.1" if r["M_TOV"] < 2.1 else ("Yes" if (r["cs2_21"] is None or r["cs2_21"] <= 1.01) else f"No({r['cs2_21']:.2f})")
        print(f"{r['name']:18s} | {r['family']:15s} | {r['M_TOV']:5.2f} | {r['R_14']:5.2f} | {r21_s} | {dr_s} | {r['Lam_14']:5.0f} | "
              f"{fmt_dl(d1)} | {fmt_dl(d3)} | {fmt_dl(d4)} | {cs_s}")

    rec_map = {r["name"]: r for r in records}
    for nm in ["QHC21T-A_T", "QHC21T-B_T", "QHC21T-C_T", "QHC21T-D_T"]:
        assert rec_map[nm]["lls"]["S1_XPSI"] - best_s1 > -2.0, f"{nm} must be compatible under S1"
    for nm in ["QHC21-A_chi", "QHC21-B_chi", "QHC21-C_chi", "QHC21-D_chi"]:
        assert rec_map[nm]["lls"]["S1_XPSI"] - best_s1 < -4.5, f"{nm} must be disfavored under S1"
    assert rec_map["Nuc3B-contact_best"]["lls"]["S1_XPSI"] - best_s1 > -1.0
    assert rec_map["Nuc3B-ChEFTex_best"]["lls"]["S1_XPSI"] - best_s1 > -1.0
    assert rec_map["Nuc3B-contact_best"]["cs2_21"] <= 1.01 and rec_map["Nuc3B-ChEFTex_best"]["cs2_21"] <= 1.01
    assert rec_map["ZL_Qyk_compact"]["lls"]["S1_XPSI"] - best_s1 > -1.0
    assert rec_map["ZL_Qyk_L52"]["lls"]["S1_XPSI"] - best_s1 < -5.0
    assert rec_map["ZL_Had_L52"]["M_TOV"] < 2.10
    assert rec_map["IdylliQ+V_g20_L40"]["lls"]["S1_XPSI"] - best_s1 > -0.5
    assert rec_map["Togashi"]["lls"]["S1_XPSI"] - best_s1 > -0.6 and rec_map["Togashi"]["cs2_21"] < 1.0
    assert -3.8 < rec_map["ChEFTex(H24)"]["lls"]["S1_XPSI"] - best_s1 < -2.8 and rec_map["ChEFTex(H24)"]["cs2_21"] < 1.0

    # Robustness check: exact TOV+tidal vs prior 3-point linear / PCHIP interpolations & ChEFTex fit variants
    print("\nCompatibility-class stability check (exact TOV+tidal vs linear/PCHIP 3-pt interp & ChEFTex fit variants):")
    pub_anchors = [
        ("QHC21-A_chi",  2.19, 12.40, 12.00, 11.70, 455.0),
        ("QHC21-B_chi",  2.25, 12.40, 12.20, 11.50, 455.0),
        ("QHC21-C_chi",  2.31, 12.40, 12.40, 11.40, 450.0),
        ("QHC21-D_chi",  2.37, 12.30, 12.50, 11.20, 445.0),
        ("QHC21T-A_T",   2.13, 11.80, 11.50, 10.90, 365.0),
        ("QHC21T-B_T",   2.20, 11.90, 11.80, 11.10, 365.0),
        ("QHC21T-C_T",   2.26, 11.70, 11.90, 11.10, 350.0),
        ("QHC21T-D_T",   2.32, 11.80, 12.00, 11.30, 350.0),
        ("Togashi",      2.23, 11.58, 10.95, 10.15, 298.0),
        ("ChEFTex(H24)", 2.19, 12.17, 11.25, 10.45, 396.0),
    ]
    def compat_class(dl_s1):
        if dl_s1 > -2.0: return "Compatible"
        if dl_s1 > -4.0: return "Disfavored"
        return "StronglyDisfavored"
    for nm, mt_a, r14_a, r208_a, rtov_a, lam_a in pub_anchors:
        mg = np.linspace(1.0, mt_a, 85)
        r194_a = r14_a + (r208_a - r14_a) * ((1.937 - 1.4) / (2.08 - 1.4))
        rg_lin = np.interp(mg, [1.0, 1.4, 1.937, 2.08, mt_a], [r14_a, r14_a, r194_a, r208_a, rtov_a])
        rg_pch = PchipInterpolator([1.0, 1.4, 2.08, mt_a], [r14_a, r14_a, r208_a, rtov_a])(mg)
        d_tov = rec_map[nm]["lls"]["S1_XPSI"] - best_s1
        d_lin = score_eos_multi(mg, rg_lin, lam_a)["S1_XPSI"] - best_s1
        d_pch = score_eos_multi(mg, rg_pch, rec_map[nm]["Lam_14"])["S1_XPSI"] - best_s1
        c_tov, c_lin, c_pch = compat_class(d_tov), compat_class(d_lin), compat_class(d_pch)
        assert c_tov == c_lin == c_pch, f"Class mismatch for {nm}: TOV={c_tov}({d_tov:.2f}), lin={c_lin}({d_lin:.2f}), pchip={c_pch}({d_pch:.2f})"
        print(f"  {nm:13s}: dL_S1 TOV={d_tov:+6.2f}, old_lin={d_lin:+6.2f}, pchip={d_pch:+6.2f} -> class={c_tov} (invariant)")
    for fm in ["ols_eps_p", "match_p05_10_15"]:
        rv = cheftex_variants[f"ChEFTex_{fm}"]
        d1_v = rv["lls"]["S1_XPSI"] - best_s1
        d4_v = rv["lls"]["S4a_IM"] - best_s4
        assert compat_class(d1_v) == "Disfavored" and d4_v > -1.0, f"ChEFTex fit variant {fm} shifted class: S1={d1_v:.2f}, S4a={d4_v:.2f}"
        print(f"  ChEFTex variant {fm:15s}: Mmax={rv['M_TOV']:.3f}, R14={rv['R_14']:.3f}, dR={rv['dR']:+.3f}, dL_S1={d1_v:+.2f}, dL_S4a={d4_v:+.2f} -> Disfavored (invariant)")

    # -------------------------------------------------------------------------
    # SECTION 7: Post-Merger f_2 Incorporation & Discrimination Forecast
    # -------------------------------------------------------------------------
    print("\n=== 7. POST-MERGER f_2 FORECAST (ANALYTICAL BAYESIAN SCHUR UPDATE + VRETINARIS+20 + HENSH+24) ===")
    # Vretinaris+20 (1910.10856 Eq. 23 & Table V in App. E) R_1.8^> equal-mass fit (valid for M_chirp > 1.3 Msun)
    # Table V lists mean|r|=0.107 km and SD(|r|)=0.067 km -> true RMS residual = sqrt(0.107^2 + 0.067^2) = 0.126 km
    bv = [33.802, -3.069, -15.522, -1.439, 4.112, 1.605]
    Mc_15 = 1.5 * (2.0 ** (-0.2))  # 1.3058 Msun (> 1.3 Msun validity threshold for R_1.8^>)
    f_ref = 3.30  # kHz (compact 1.5+1.5 Msun remnant, R_1.8 ~ 11.9 km)
    slope = abs(bv[2] / Mc_15 + bv[4] + 2.0 * bv[5] * f_ref / (Mc_15 ** 2))
    sig_ur_mean, sig_ur_sd = 0.107, 0.067
    sig_ur = math.hypot(sig_ur_mean, sig_ur_sd)  # 0.1262 km true RMS scatter (max 0.276 km)
    assert abs(sig_ur - 0.1262458) < 1e-4 and Mc_15 > 1.3
    print(f"Vretinaris+20 R_1.8^> Eq.(23)/Table V (1.5+1.5 Msun, M_c={Mc_15:.3f}>1.3, f={f_ref:.2f} kHz): "
          f"|dR_1.8/df_peak|={slope:.2f} km/kHz, sigma_UR_RMS={sig_ur:.3f} km (mean|r|={sig_ur_mean}, SD(|r|)={sig_ur_sd})")
    print(f"Hensh+24 QHC shift Delta f_2 ~ -200 Hz -> Delta R_1.8_eff ~ +{slope*0.200:.2f} km (reinforces QHC vs hadronic separation)")

    for m_name in ["PP", "CS"]:
        C = post_covs[m_name]
        assert np.all(np.linalg.eigvalsh(C[1:, 1:]) > 0.0) and abs(np.linalg.eigvalsh(C)[0]) < 1e-12, f"{m_name} covariance invalid"
        beta, sd_res = post_regs[m_name]
        sd = np.sqrt(np.diag(C))
        corr = C / np.outer(sd, sd)
        print(f"\nModel {m_name}: 2026 S1 SDs [dR, R14, R18, R21] = [{sd[0]:.3f}, {sd[1]:.3f}, {sd[2]:.3f}, {sd[3]:.3f}] km")
        print(f"  Correlations: rho(dR,R18)={corr[0,2]:+.3f}, rho(R14,R18)={corr[1,2]:+.3f}, rho(dR,R21)={corr[0,3]:+.3f}")
        print(f"  Regression R_2.1 = {beta[0]:+.3f} {beta[1]:+.3f}*R_1.4 {beta[2]:+.3f}*R_1.8 (cond residual sigma={sd_res:.3f} km)")
        assert corr[1, 2] > 0.75 and -0.60 < corr[0, 2] < -0.20 and beta[2] > 1.8
        print(f"  {'sig_f2[Hz]':10s} | {'N_ev':4s} | {'sig(R18_f2)':11s} | {'sig(dR|2026+f2)':15s} | {'+eXTP R14(.15)':15s} | {'ref:+R14(.15)+R21(.25)'}")
        for sf, nev in [(100.0, 1), (50.0, 1), (20.0, 1), (10.0, 4)]:
            sr18 = math.sqrt((slope * (sf / 1000.0) / math.sqrt(nev)) ** 2 + sig_ur ** 2)
            # Closed-form Gaussian Schur-complement update of 2026 posterior with independent R18 measurement
            v_f2 = C[0, 0] - (C[0, 2] ** 2) / (C[2, 2] + sr18 ** 2)
            # Update with BOTH new R14 (0.15 km) AND R18 (sr18)
            S_14_18 = C[1:3, 1:3] + np.diag([0.15 ** 2, sr18 ** 2])
            v_both = C[0, 0] - float(C[0, 1:3] @ np.linalg.solve(S_14_18, C[0, 1:3]))
            # Comparison: direct R14 (0.15 km) + direct R21 (0.25 km)
            S_14_21 = np.array([[C[1, 1] + 0.15 ** 2, C[1, 3]], [C[3, 1], C[3, 3] + 0.25 ** 2]])
            c_14_21 = np.array([C[0, 1], C[0, 3]])
            v_dir21 = C[0, 0] - float(c_14_21 @ np.linalg.solve(S_14_21, c_14_21))
            assert 0.0 < v_dir21 < v_both < v_f2 < C[0, 0]
            s1, s2, s3 = math.sqrt(v_f2), math.sqrt(v_both), math.sqrt(v_dir21)
            print(f"  {sf:10.0f} | {nev:4d} | {sr18:11.3f} | {s1:.3f} ({1/s1:4.2f}s)   | {s2:.3f} ({1/s2:4.2f}s)   | {s3:.3f} ({1/s3:4.2f}s)")
        assert (sd[0] - s1) / sd[0] < 0.10, "f2 alone must reduce sigma(dR) by <10% due to R14-R18 lever-arm dilution"

    print(f"\nALL VERIFICATION CHECKS PASSED in {time.time() - t_start:.1f} s.")


if __name__ == "__main__":
    main()
