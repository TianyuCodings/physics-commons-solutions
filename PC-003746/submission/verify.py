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


def solve_tov_batch(eos, pcs, compute_tidal=True, n_steps=160, p_surf_ratio=1e-11):
    pcs = np.asarray(pcs, dtype=float)
    if not eos.transitions:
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


def solve_mr_sequence(eos, pc_min=8.0, pc_max=2200.0, n_pts=40, compute_tidal=True, n_steps=160, refine_peak=True):
    pc_max = min(pc_max, float(eos.p[-1]) * 0.95)
    if pc_max <= pc_min * 1.1:
        return None
    pcs = np.geomspace(pc_min, pc_max, n_pts)
    b = solve_tov_batch(eos, pcs, compute_tidal=compute_tidal, n_steps=n_steps)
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
            br = solve_tov_batch(eos, pc_ref, compute_tidal=compute_tidal, n_steps=n_steps)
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


def eval_eos_record(eos, family, label=None):
    if eos is None:
        return None
    seq = solve_mr_sequence(eos, pc_min=8.0, pc_max=2200.0, n_pts=48, compute_tidal=True, n_steps=180)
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
    return {
        "name": label or eos.name, "family": family, "M_TOV": seq["M_TOV"], "R_TOV": seq["R_TOV"],
        "R_14": s14["R"], "R_21": s21["R"] if s21 else None,
        "dR": (s14["R"] - s21["R"]) if s21 else None, "Lam_14": s14["Lambda"],
        "cs2_21": raw_cs2_21 if raw_cs2_21 is not None else (s21["cs2_max"] if s21 else None),
        "lls": lls, "meta": getattr(eos, "meta", {}),
    }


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

        # Section 5 Bayesian EOS ensemble run inside the same pool
        bayes_tasks = [("PP", 500000 + i) for i in range(20000)] + [("CS", 600000 + i) for i in range(20000)]
        bayes_samples = [r for r in ex.map(_bayes_eos_worker, bayes_tasks, chunksize=80) if r is not None]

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

    # Published QHC21, QHC21T, Togashi, ChEFTex (2111.11919 Table 1, 2407.09446 Table 1 & Fig 1)
    qhc_pub = [
        ("QHC21-A_chi", "QHC (ChEFT)",     2.19, 12.40, 12.00, 11.70, 455.0, None),
        ("QHC21-B_chi", "QHC (ChEFT)",     2.25, 12.40, 12.20, 11.50, 455.0, None),
        ("QHC21-C_chi", "QHC (ChEFT)",     2.31, 12.40, 12.40, 11.40, 450.0, None),
        ("QHC21-D_chi", "QHC (ChEFT)",     2.37, 12.30, 12.50, 11.20, 445.0, None),
        ("QHC21T-A_T",  "QHC (Togashi)",   2.13, 11.80, 11.50, 10.90, 365.0, None),
        ("QHC21T-B_T",  "QHC (Togashi)",   2.20, 11.90, 11.80, 11.10, 365.0, None),
        ("QHC21T-C_T",  "QHC (Togashi)",   2.26, 11.70, 11.90, 11.10, 350.0, None),
        ("QHC21T-D_T",  "QHC (Togashi)",   2.32, 11.80, 12.00, 11.30, 350.0, None),
        ("Togashi",     "Nucleonic 2N+3N", 2.23, 11.58, 10.95, 10.15, 298.0, 1.05),
        ("ChEFTex(H24)","Nucleonic 3B-ext",2.19, 12.17, 11.25, 10.45, 396.0, 0.95),
    ]
    for name, fam, mtov, r14, r208, rtov, lam14, cs21 in qhc_pub:
        r194 = r14 + (r208 - r14) * ((1.937 - 1.4) / (2.08 - 1.4))
        r21 = r208 + (rtov - r208) * ((2.10 - 2.08) / max(mtov - 2.08, 0.02))
        M_grid = np.linspace(1.0, mtov, 85)
        R_grid = np.interp(M_grid, [1.0, 1.4, 1.937, 2.08, mtov], [r14, r14, r194, r208, rtov])
        records.append({
            "name": name, "family": fam, "M_TOV": mtov, "R_TOV": rtov, "R_14": r14, "R_21": r21,
            "dR": r14 - r21, "Lam_14": lam14, "cs2_21": cs21, "lls": score_eos_multi(M_grid, R_grid, lam14),
        })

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
        for p1 in np.linspace(1.6, 2.8, 7):
            for p15 in np.linspace(4.5, 11.5, 15):
                eos = build_nucleonic_3body_eos(float(p1), float(p15), mode=mode, causal_cap=True)
                rec = eval_eos_record(eos, fam_lbl)
                if rec is not None and rec["M_TOV"] >= 2.1:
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
