#!/usr/bin/env python3
"""
Verification suite for PC-002828 (Revised):
Predictive radiation-era evolution for canonical runaway chameleons
V(phi) = M^4 exp[(M/phi)^n], phi > 0, n > 0, with matter metric exp(2*beta*phi/M_p) g_{mu nu}.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Exits 0 if all physical and mathematical checks pass with zero warnings.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import multiprocessing as mp
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import interp1d
from scipy.optimize import brentq
from scipy.special import gammaln

# Physical constants (natural units, GeV)
M_PL = 2.435323e18  # Reduced Planck mass (8*pi*G)^(-1/2) in GeV
M_FID = 1.0e-12     # Fiducial dark-energy scale M = 10^-3 eV in GeV
T_QCD = 0.170       # QCD transition temperature (GeV), Erickcek et al. (1310.5149) App. A
T_NU_DEC = 1.0e-3   # Neutrino decoupling temperature (GeV)

# Standard Model massive species (Table I of Erickcek et al., arXiv:1310.5149)
MASSIVE_PRE_QCD = [
    ("top",    12, 172.0,  True),
    ("Higgs",   1, 125.0,  False),
    ("Z",       3,  91.0,  False),
    ("W",       6,  80.0,  False),
    ("bottom", 12,   4.2,  True),
    ("tau",     4,   1.8,  True),
    ("charm",  12,   1.3,  True),
]
MASSIVE_POST_QCD = [
    ("pi0",      1, 0.140,   False),
    ("pi_pm",    2, 0.135,   False),
    ("mu",       4, 0.106,   True),
    ("e",        4, 5.11e-4, True),
]
G_REL_PRE_QCD = 61.75


# =============================================================================
# MODULE 1: Exact Standard Model Thermodynamics & Pre-Bounce Background Solver
# =============================================================================
def build_sm_model(add_qcd_bump=False, add_trace_anom=False):
    """Build exact Fermi-Dirac / Bose-Einstein SM tables for g_*, g_{*S}, Sigma(T_J)."""
    def _integ(z, is_f):
        if z <= 0.0:
            f = 0.875 if is_f else 1.0
            return f, f, 0.0
        if z > 90.0:
            return 0.0, 0.0, 0.0
        sgn = 1.0 if is_f else -1.0
        tmax = np.sqrt(max(90.0, 650.0 - z))
        c_rho = 15.0 / (np.pi**4)
        c_s = 45.0 / (4.0 * np.pi**4)
        Ir, _ = quad(lambda t: 2.0 * t * t * np.sqrt(t * t + 2.0 * z) * (z + t * t)**2 / (np.exp(z + t * t) + sgn),
                     0.0, tmax, epsabs=0.0, epsrel=1e-10, limit=150)
        Ip, _ = quad(lambda t: (2.0 / 3.0) * (t**4) * (t * t + 2.0 * z)**1.5 / (np.exp(z + t * t) + sgn),
                     0.0, tmax, epsabs=0.0, epsrel=1e-10, limit=150)
        Itr, _ = quad(lambda t: 2.0 * z * z * t * t * np.sqrt(t * t + 2.0 * z) / (np.exp(z + t * t) + sgn),
                      0.0, tmax, epsabs=0.0, epsrel=1e-10, limit=150)
        return c_rho * Ir, c_s * (Ir + Ip), c_rho * Itr

    zg = np.concatenate([[0.0], np.geomspace(1e-4, 80.0, 320)])
    fr, fs, ft = np.zeros_like(zg), np.zeros_like(zg), np.zeros_like(zg)
    br, bs, bt = np.zeros_like(zg), np.zeros_like(zg), np.zeros_like(zg)
    for i, z in enumerate(zg):
        fr[i], fs[i], ft[i] = _integ(z, True)
        br[i], bs[i], bt[i] = _integ(z, False)

    ifr = interp1d(zg, fr, kind="cubic", bounds_error=False, fill_value=(0.875, 0.0))
    ifs = interp1d(zg, fs, kind="cubic", bounds_error=False, fill_value=(0.875, 0.0))
    ift = interp1d(zg, ft, kind="cubic", bounds_error=False, fill_value=(0.0, 0.0))
    ibr = interp1d(zg, br, kind="cubic", bounds_error=False, fill_value=(1.0, 0.0))
    ibs = interp1d(zg, bs, kind="cubic", bounds_error=False, fill_value=(1.0, 0.0))
    ibt = interp1d(zg, bt, kind="cubic", bounds_error=False, fill_value=(0.0, 0.0))

    def sm_thermo(T):
        T = np.atleast_1d(np.asarray(T, dtype=float))
        gs = np.zeros_like(T)
        gS = np.zeros_like(T)
        tr = np.zeros_like(T)
        pre = T > T_QCD
        post = ~pre
        if np.any(pre):
            Tp = T[pre]
            a = np.full_like(Tp, G_REL_PRE_QCD)
            b = np.full_like(Tp, G_REL_PRE_QCD)
            c = np.zeros_like(Tp)
            for _, g, m, is_f in MASSIVE_PRE_QCD:
                z = m / Tp
                if is_f:
                    a += g * ifr(z); b += g * ifs(z); c += g * ift(z)
                else:
                    a += g * ibr(z); b += g * ibs(z); c += g * ibt(z)
            gs[pre], gS[pre], tr[pre] = a, b, c
        if np.any(post):
            Tq = T[post]
            ae = np.full_like(Tq, 2.0)
            be = np.full_like(Tq, 2.0)
            c = np.zeros_like(Tq)
            for _, g, m, is_f in MASSIVE_POST_QCD:
                z = m / Tq
                if is_f:
                    ae += g * ifr(z); be += g * ifs(z); c += g * ift(z)
                else:
                    ae += g * ibr(z); be += g * ibs(z); c += g * ibt(z)
            r_nu = np.ones_like(Tq)
            dec = Tq < T_NU_DEC
            if np.any(dec):
                r_nu[dec] = (be[dec] / 5.5)**(1.0 / 3.0)
            gs[post] = ae + 5.25 * (r_nu**4)
            gS[post] = be + 5.25 * (r_nu**3)
            tr[post] = c
        Sig = tr / gs
        if add_qcd_bump:
            Sig = Sig + 0.25 * np.exp(-((np.log(T / 0.200)) / 0.35)**2)
        if add_trace_anom:
            Sig = Sig + 1e-3 / (1.0 + (100.0 / T)**2)
        return gs, gS, Sig

    T_ab = np.geomspace(T_QCD * (1.0 + 1e-8), 1e4, 3000)
    T_be = np.geomspace(1e-7, T_QCD * (1.0 - 1e-8), 3000)
    gs_ab, gS_ab, S_ab = sm_thermo(T_ab)
    gs_be, gS_be, S_be = sm_thermo(T_be)
    f_ab = T_ab * (gS_ab**(1.0 / 3.0))
    f_be = T_be * (gS_be**(1.0 / 3.0))
    f_mix = np.geomspace(f_be[-1] * (1.0 + 1e-7), f_ab[0] * (1.0 - 1e-7), 150)
    T_mix = np.full_like(f_mix, T_QCD)
    gS_mix = (f_mix / T_QCD)**3
    frac = np.clip((gS_mix - gS_be[-1]) / (gS_ab[0] - gS_be[-1]), 0.0, 1.0)
    gs_mix = frac * gs_ab[0] + (1.0 - frac) * gs_be[-1]
    S_mix = (frac * gs_ab[0] * S_ab[0] + (1.0 - frac) * gs_be[-1] * S_be[-1]) / gs_mix

    lnf = np.log(np.concatenate([f_be, f_mix, f_ab]))
    T_all = np.concatenate([T_be, T_mix, T_ab])
    gs_all = np.concatenate([gs_be, gs_mix, gs_ab])
    gS_all = np.concatenate([gS_be, gS_mix, gS_ab])
    S_all = np.concatenate([S_be, S_mix, S_ab])
    rat_all = (gS_all**(4.0 / 3.0)) / gs_all
    return {"lnf": lnf, "T": T_all, "gs": gs_all, "gS": gS_all, "Sig": S_all, "rat": rat_all, "fn": sm_thermo}


def lnf_of_T(model, T):
    return float(np.log(T * (float(model["fn"](T)[1][0])**(1.0 / 3.0))))


def evolve_pre_bounce(model, beta, varphi_i, exact_eom=True, stop_at_zero=True, T_init=2000.0, T_end=1e-5):
    lnf_i = lnf_of_T(model, T_init)
    lnf_e = lnf_of_T(model, T_end)
    lnf_1 = lnf_of_T(model, 1e-3)
    LNF, SIG = model["lnf"], model["Sig"]

    def rhs(p, y):
        vp, vpp = y[0], y[1]
        Sig = float(np.interp(lnf_i + beta * (varphi_i - vp) - p, LNF, SIG))
        fac = max(1.0 - vpp * vpp / 6.0, 1e-12)
        if exact_eom:
            return [vpp, -((1.0 + 0.5 * Sig) * vpp + 3.0 * beta * Sig) * fac]
        return [vpp, -(vpp + 3.0 * beta * Sig) * fac]

    def ev_wall(p, y):
        return y[0]
    ev_wall.terminal = stop_at_zero
    ev_wall.direction = -1

    def ev_end(p, y):
        return (lnf_i + beta * (varphi_i - y[0]) - p) - lnf_e
    ev_end.terminal = True
    ev_end.direction = -1

    p_max = 60.0 + beta * max(varphi_i, 0.0) + 25.0
    sol = solve_ivp(rhs, [0.0, p_max], [varphi_i, 0.0],
                    events=[ev_wall, ev_end], rtol=1e-8, atol=1e-11, max_step=0.05)

    lnf_traj = lnf_i + beta * (varphi_i - sol.y[0]) - sol.t
    vp_1MeV = 0.0
    if lnf_traj[-1] <= lnf_1:
        idx = int(np.where(lnf_traj <= lnf_1)[0][0])
        vp_1MeV = float(sol.y[0, idx])

    if stop_at_zero and len(sol.t_events[0]) > 0:
        p1 = float(sol.t_events[0][0])
        vpp1 = float(sol.y_events[0][0][1])
        lnf1 = lnf_i + beta * varphi_i - p1
        T1 = float(np.interp(lnf1, LNF, model["T"]))
        gs1 = float(np.interp(lnf1, LNF, model["gs"]))
        rho1 = (np.pi**2 / 30.0) * gs1 * (T1**4)
        phidot1 = vpp1 * np.sqrt(rho1 / (3.0 - 0.5 * vpp1**2))
        return {"hit": True, "T1": T1, "vpp1": vpp1, "phidot1": phidot1, "vp_1MeV": vp_1MeV}
    return {"hit": False, "T1": 0.0, "vpp1": float(sol.y[1, -1]), "phidot1": 0.0,
            "dphi": float(sol.y[0, -1] - varphi_i), "vp_1MeV": vp_1MeV}


# =============================================================================
# MODULE 2: Exact All-Order Derivatives, Bernstein Theorems & Cutoff Hierarchy
# =============================================================================
def compute_log_Br(u, n, r_max=120):
    """Exact positive-term Leibniz recursion for B_r(u) = |V^(r)| phi^r / (r! V)."""
    m_arr = np.arange(r_max)
    log_c = gammaln(n + m_arr + 1.0) - gammaln(n) - gammaln(m_arr + 1.0)
    log_B = np.zeros(r_max + 1)
    log_u = np.log(u)
    for r in range(1, r_max + 1):
        terms = log_c[:r] + log_B[r - 1::-1]
        tmax = np.max(terms)
        log_B[r] = log_u - np.log(r) + tmax + np.log(np.sum(np.exp(terms - tmax)))
    return log_B


def log_Vr_over_V(x, n, M=M_FID, r_max=80):
    u = x**(-n)
    log_B = compute_log_Br(u, n, r_max)
    r = np.arange(r_max + 1)
    return -r * np.log(x * M) + gammaln(r + 1.0) + log_B


def log_Vr_abs(x, n, M=M_FID, r_max=80):
    u = x**(-n)
    return 4.0 * np.log(M) + u + log_Vr_over_V(x, n, M=M, r_max=r_max)


def compute_unitarity_cutoffs(x, n, M=M_FID, r_max=120):
    lV = log_Vr_abs(x, n, M=M, r_max=r_max)
    log_m_phi = 0.5 * lV[2]
    log_E_min, r_unit_min = np.inf, -1
    for r in range(5, r_max + 1):
        n1 = r // 2
        n2 = r - n1
        log_fac = 0.5 * (gammaln(n1 + 1) + gammaln(n1) + gammaln(n1 - 1)
                         + gammaln(n2 + 1) + gammaln(n2) + gammaln(n2 - 1))
        log_Er = (np.log(4.0) + (r - 3) * np.log(4.0 * np.pi) + log_fac - lV[r]) / (r - 4)
        if log_Er < log_E_min:
            log_E_min, r_unit_min = log_Er, r
    return log_m_phi, lV[4], log_E_min, r_unit_min


def k_peak_analytic(phidot_M, n=2.0, M=M_FID):
    """Fixed-mu renormalized analytic k_peak with kappa_ren = ln(k_pk/M)/(16*pi^2)."""
    pd = abs(phidot_M)
    if pd <= 2.0 * M**2:
        return 0.0

    def lV2_lV3(x):
        u = min(x**(-n), 600.0)
        phi = x * M
        A1 = n * u
        A2 = n * u * (A1 + n + 1.0)
        A3 = n * u * (A2 + 2.0 * (n + 1.0) * A1 + (n + 1.0) * (n + 2.0))
        lV = 4.0 * np.log(M) + u
        return lV - 2.0 * np.log(phi) + np.log(A2), lV - 3.0 * np.log(phi) + np.log(A3)

    k_est = pd / M * 100.0
    for _ in range(8):
        kappa = max(np.log(max(k_est / M, 10.0)) / (16.0 * np.pi**2), 0.02)
        target = np.log(0.5 * pd**2) - np.log(0.5 * kappa)
        x_ta = brentq(lambda x: 2.0 * lV2_lV3(x)[0] - target, 1e-4, 5.0)
        _, lV3 = lV2_lV3(x_ta)
        k_est = 0.5 * np.sqrt(0.5 * kappa) * np.exp(lV3)
    return k_est


# =============================================================================
# MODULE 3: Coupled Bloch-Bogoliubov Backreaction Solver (EBBH & Fixed-mu Renorm)
# =============================================================================
def V_derivs_safe(phi, n, M):
    """Safe V, V1, V2, V3, V4 (overflow-guarded) for ODE integration."""
    x = phi / M
    u = min(x**(-n), 500.0)
    A1 = n * u
    A2 = n * u * (A1 + n + 1.0)
    A3 = n * u * (A2 + 2.0 * (n + 1.0) * A1 + (n + 1.0) * (n + 2.0))
    A4 = n * u * (A3 + 3.0 * (n + 1.0) * A2 + 3.0 * (n + 1.0) * (n + 2.0) * A1
                  + (n + 1.0) * (n + 2.0) * (n + 3.0))
    lV = 4.0 * np.log(M) + u
    lphi = np.log(phi)
    V  = np.exp(min(lV, 680.0))
    V1 = -np.exp(min(lV - lphi + np.log(A1), 680.0))
    V2 =  np.exp(min(lV - 2.0 * lphi + np.log(A2), 680.0))
    V3 = -np.exp(min(lV - 3.0 * lphi + np.log(A3), 680.0))
    V4 =  np.exp(min(lV - 4.0 * lphi + np.log(A4), 680.0))
    return V, V1, V2, V3, V4


def safe_Vcw(V2, mu_ren):
    """Overflow-safe Coleman-Weinberg potential V_CW = (m^4 / 64pi^2) [ln(m^2/mu^2) - 3/2]."""
    log_m2 = np.log(max(V2, 1e-300))
    log_mu2 = 2.0 * np.log(mu_ren)
    pref = np.exp(min(2.0 * log_m2 - np.log(64.0 * np.pi**2), 680.0))
    return pref * (log_m2 - log_mu2 - 1.5)


def solve_bounce_bb(phidot_M, n=2.0, M=M_FID, mode="renorm", k_IR=None, k_IR_factor=0.01,
                    k_max=None, k_max_fac=30.0, ms_fac=0.5, rtol=1e-7, atol=1e-9,
                    mu_ren=M_FID, N_k=140, stop_x_min=None):
    """Solve O(1)-rescaled exact Bloch-Bogoliubov coupled background + mode system.
    Returns both combined and separate CW vs dynamical backreaction diagnostics.
    """
    pd = abs(phidot_M)
    if mode == "ebbh":
        def f_ta(x):
            _, _, V2, _, _ = V_derivs_safe(x * M, n, M)
            return np.log(0.015) + 2.0 * np.log(max(V2, 1e-300)) - np.log(0.5 * pd**2)
        x_ta_est = brentq(f_ta, 1e-4, 5.0)
        _, _, V2_e, V3_e, _ = V_derivs_safe(x_ta_est * M, n, M)
        k_est = 0.5 * np.sqrt(0.015) * abs(V3_e)
    else:
        def f_ta(x):
            V, _, V2, _, _ = V_derivs_safe(x * M, n, M)
            Vcw = safe_Vcw(V2, mu_ren)
            return (V - M**4 + max(2.0 * Vcw, 0.0)) - 0.5 * pd**2
        try:
            x_ta_est = brentq(f_ta, 1e-4, 100.0)
        except ValueError:
            x_ta_est = brentq(lambda x: (V_derivs_safe(x * M, n, M)[0] - M**4) - 0.5 * pd**2, 1e-4, 100.0)
        _, _, V2_e, V3_e, _ = V_derivs_safe(x_ta_est * M, n, M)
        k_est = max(0.5 * np.sqrt(0.2) * abs(V3_e), np.sqrt(V2_e))
    m_ta_est = np.sqrt(V2_e)

    if k_IR is None:
        k_IR = 0.02 * k_est if mode == "ebbh" else min(k_IR_factor * m_ta_est, 1e-4 * k_est)
    if k_max is None:
        k_max = k_max_fac * k_est

    ln_k = np.linspace(np.log(k_IR), np.log(k_max), N_k)
    dlnk = ln_k[1] - ln_k[0]
    k_arr = np.exp(ln_k)
    w_lnk = np.full(N_k, dlnk)
    w_lnk[0] *= 0.5
    w_lnk[-1] *= 0.5

    k_scale = k_est
    q_arr = k_arr / k_scale
    q3_w = (q_arr**3) * w_lnk / (2.0 * np.pi**2)
    S_u = pd / (np.sqrt(2.0) * (k_scale**2))

    x_start = x_ta_est * 1.4
    while True:
        Vs, _, V2s, _, _ = V_derivs_safe(x_start * M, n, M)
        Vtot_s = (Vs - M**4) + abs(safe_Vcw(V2s, mu_ren))
        s_in_try = k_scale * (x_start - x_ta_est) * M / pd
        if Vtot_s < 1e-5 * (0.5 * pd**2) or s_in_try > 40.0:
            break
        x_start *= 1.25
        if x_start > 500.0:
            break
    dx_wall = abs(V2_e / max(abs(V3_e), 1e-300)) / M
    x_start = max(x_start, x_ta_est + 9.0 * dx_wall)

    s_in = k_scale * (x_start - x_ta_est) * M / pd
    s_max = 3.5 * s_in

    y0 = np.zeros(2 + 3 * N_k)
    y0[0] = x_start
    y0[1] = -pd / (M * k_scale)

    V_i, _, V2_i, _, _ = V_derivs_safe(x_start * M, n, M)
    V_cw_i = safe_Vcw(V2_i, mu_ren) if mode == "renorm" else 0.0
    E0 = 0.5 * pd**2 + (V_i - M**4) + V_cw_i

    def rhs(s, y):
        x, vx = y[0], y[1]
        nt = y[2:2 + N_k]
        ut = y[2 + N_k:2 + 2 * N_k]
        vt = y[2 + 2 * N_k:2 + 3 * N_k]
        phi = max(x * M, 1e-6 * M)
        _, V1, V2, V3, _ = V_derivs_safe(phi, n, M)
        Om2 = q_arr**2 + V2 / (k_scale**2)
        Om = np.sqrt(Om2)
        dphi2_dyn = (k_scale**2) * S_u * np.dot(q3_w, (S_u * nt + ut) / Om)
        dphi2_cw = ((V2 / (16.0 * np.pi**2)) * (np.log(max(V2, 1e-300) / (mu_ren**2)) - 1.0)) if mode == "renorm" else 0.0
        F_tot = V1 + 0.5 * V3 * (dphi2_cw + dphi2_dyn)
        dvx = -F_tot / (M * (k_scale**2))
        dOm_scaled = (V3 * M * vx) / (2.0 * (k_scale**2) * S_u * Om2)
        out = np.empty_like(y)
        out[0] = vx
        out[1] = dvx
        out[2:2 + N_k] = dOm_scaled * ut
        out[2 + N_k:2 + 2 * N_k] = 0.5 * dOm_scaled * (1.0 + 2.0 * (S_u**2) * nt) + 2.0 * Om * vt
        out[2 + 2 * N_k:2 + 3 * N_k] = -2.0 * Om * ut
        return out

    def ev_exit(s, y):
        return y[0] - x_start if y[1] > 0 else -1.0
    ev_exit.terminal = True
    ev_exit.direction = 1

    def ev_ta(s, y):
        return y[1]
    ev_ta.terminal = False
    ev_ta.direction = 1

    events = [ev_exit, ev_ta]
    if stop_x_min is not None:
        def ev_collapse(s, y):
            return y[0] - stop_x_min
        ev_collapse.terminal = True
        ev_collapse.direction = -1
        events.append(ev_collapse)

    sol = solve_ivp(rhs, [0.0, s_max], y0, method="RK45",
                    events=events, rtol=rtol, atol=atol,
                    max_step=ms_fac / (2.0 * q_arr[-1]))

    if stop_x_min is not None and len(sol.t_events[2]) > 0 and len(sol.t_events[1]) == 0:
        return {"collapsed": True, "mu_ren": mu_ren}

    y_ta = sol.y_events[1][0] if len(sol.t_events[1]) > 0 else sol.y[:, np.argmin(sol.y[0])]
    x_ta = float(y_ta[0])
    _, V1_ta, V2_ta, V3_ta, V4_ta = V_derivs_safe(x_ta * M, n, M)
    Om_ta = np.sqrt(q_arr**2 + V2_ta / (k_scale**2))
    dphi2_dyn_ta = (k_scale**2) * S_u * np.dot(q3_w, (S_u * y_ta[2:2 + N_k] + y_ta[2 + N_k:2 + 2 * N_k]) / Om_ta)
    dphi2_cw_ta = ((V2_ta / (16.0 * np.pi**2)) * (np.log(max(V2_ta, 1e-300) / (mu_ren**2)) - 1.0)) if mode == "renorm" else 0.0
    dphi2_tot_ta = dphi2_dyn_ta + dphi2_cw_ta

    y_f = sol.y[:, -1]
    phidot_f = float(y_f[1] * M * k_scale)
    V_f, _, V2_f, _, _ = V_derivs_safe(float(y_f[0]) * M, n, M)
    Om_f = np.sqrt(q_arr**2 + V2_f / (k_scale**2))
    n_f = (S_u**2) * y_f[2:2 + N_k]
    rho_prod_f = float((k_scale**4) * np.dot(q3_w, Om_f * n_f))
    rho_k_f = (k_scale**4) * (q_arr**3 / (2.0 * np.pi**2)) * Om_f * n_f
    V_cw_f = safe_Vcw(V2_f, mu_ren) if mode == "renorm" else 0.0
    E_f = 0.5 * phidot_f**2 + (V_f - M**4) + V_cw_f + rho_prod_f

    lm, _, lEu, _ = compute_unitarity_cutoffs(x_ta, n, M=M, r_max=100)
    return {
        "collapsed": False,
        "mu_ren": mu_ren,
        "x_ta": x_ta, "m_ta": float(np.sqrt(V2_ta)), "k_pk": float(k_arr[np.argmax(rho_k_f)]),
        "kappa": float((pd**2) / (V2_ta**2)),
        "f_end": rho_prod_f / E0, "R": phidot_f / pd,
        "dE_rel": abs(E_f - E0) / E0,
        "eps_BR": float(0.5 * abs(V3_ta * dphi2_tot_ta / V1_ta)),
        "eps_H": float(0.5 * abs(V4_ta * dphi2_tot_ta / V2_ta)),
        "eps_H_cw": float(0.5 * V4_ta * dphi2_cw_ta / V2_ta),
        "eps_H_dyn": float(0.5 * V4_ta * dphi2_dyn_ta / V2_ta),
        "lam4_16pi2": float(V4_ta / (16.0 * np.pi**2)),
        "Lam_u_over_m": float(np.exp(lEu - lm)),
    }


def _worker_check5_pt(task):
    """Top-level spawn worker for a single (n, mu, pd_r) point in CHECK 5."""
    n, mu_label, mu_mode, mu_fac, pd_r = task
    kw = dict(mode="renorm", k_IR_factor=1e-2, k_max_fac=12.0, ms_fac=1.2, rtol=1e-6, atol=1e-8, N_k=72)
    if mu_mode == "fixed":
        stop_x = 0.9 if mu_fac > 2.0 else None
        r = solve_bounce_bb(-pd_r * (M_FID**2), n=n, M=M_FID, mu_ren=mu_fac * M_FID, stop_x_min=stop_x, **kw)
    elif mu_mode == "m_ta":
        x_cl = brentq(lambda x: (V_derivs_safe(x * M_FID, n, M_FID)[0] - M_FID**4) - 0.5 * (pd_r * M_FID**2)**2, 1e-3, 100.0)
        mu_cur = np.sqrt(V_derivs_safe(x_cl * M_FID, n, M_FID)[2])
        stop_x = 0.85 if n == 1.0 else 0.95
        for _ in range(2):
            r = solve_bounce_bb(-pd_r * (M_FID**2), n=n, M=M_FID, mu_ren=mu_cur, stop_x_min=stop_x, **kw)
            if r["collapsed"]:
                break
            mu_cur = r["m_ta"]
    elif mu_mode == "lam_u":
        x_cl = brentq(lambda x: (V_derivs_safe(x * M_FID, n, M_FID)[0] - M_FID**4) - 0.5 * (pd_r * M_FID**2)**2, 1e-3, 100.0)
        _, _, lEu, _ = compute_unitarity_cutoffs(x_cl, n, M=M_FID, r_max=100)
        r = solve_bounce_bb(-pd_r * (M_FID**2), n=n, M=M_FID, mu_ren=np.exp(lEu), stop_x_min=0.95, **kw)
    return n, mu_label, pd_r, r


def _worker_check5a(mu_fac):
    return mu_fac, solve_bounce_bb(-1.2 * (M_FID**2), n=2.0, M=M_FID, mode="renorm",
                                   k_IR_factor=1e-2, k_max_fac=20.0, ms_fac=1.0, mu_ren=mu_fac * M_FID, N_k=100)


# =============================================================================
# MODULE 4: Multi-Bounce Post-Impact Cosmological Evolution (Adaptive & Fixed-Step RK4)
# =============================================================================
def evolve_multibounce(model, beta, varphi_i, R_mode=0.0, seed=0, T_init=2000.0, T_end=1e-6,
                       rtol=1e-9, atol=1e-12, max_bounces=25000):
    """Exact adaptive solve_ivp multi-bounce cosmological solver (no fast-hop approximation).
    Tracks temperature-resolved BBN excursions across onset (1 MeV), core D/He (70-100 keV,
    50-500 keV, 50 keV-1 MeV), end of BBN (10 keV), and asymptotic post-bounce drift (1 keV).
    """
    rng = np.random.default_rng(seed)
    LNF, T_TAB, GS_TAB, G_S_TAB, SIG_TAB, RAT_TAB = (
        model["lnf"], model["T"], model["gs"], model["gS"], model["Sig"], model["rat"]
    )
    lnf_i = lnf_of_T(model, T_init)
    lnf_end = lnf_of_T(model, T_end)

    p_cur, vp_cur, vpp_cur, C_delta = 0.0, float(varphi_i), 0.0, 0.0
    bounces = []
    segs_T, segs_vp, segs_vpp = [], [], []

    def get_R():
        if isinstance(R_mode, (int, float)):
            return float(R_mode)
        if R_mode == "random":
            return float(rng.uniform(0.0, 1.0))
        return float(rng.uniform(0.8, 1.0))

    for b_idx in range(max_bounces):
        lnf_cur = lnf_i + beta * (varphi_i - vp_cur) - p_cur
        if lnf_cur <= lnf_end:
            break
        if vp_cur <= 1e-13 and vpp_cur <= 1e-13 and b_idx > 0:
            break
        if vp_cur == 0.0 and vpp_cur > 0.0:
            Sig0 = float(np.interp(lnf_cur, LNF, SIG_TAB))
            rat0 = float(np.interp(lnf_cur, LNF, RAT_TAB))
            Sig_e0 = Sig0 / (1.0 + C_delta * rat0)
            acc0 = -((1.0 + 0.5 * Sig_e0) * vpp_cur + 3.0 * beta * Sig_e0) * max(1.0 - vpp_cur**2 / 6.0, 1e-12)
            dp_a = vpp_cur / max(abs(acc0), 1e-12)
            if dp_a < 1e-11:
                break
            dp0 = min(1e-7, 1e-3 * dp_a)
            vp_cur = vpp_cur * dp0 + 0.5 * acc0 * dp0 * dp0
            vpp_cur += acc0 * dp0
            p_cur += dp0
            if vp_cur <= 0.0:
                break

        def rhs(p, y):
            vp, vpp = y[0], y[1]
            lnf = lnf_i + beta * (varphi_i - vp) - p
            Sig = float(np.interp(lnf, LNF, SIG_TAB))
            rat = float(np.interp(lnf, LNF, RAT_TAB))
            Sig_e = Sig / (1.0 + C_delta * rat)
            fac = max(1.0 - vpp * vpp / 6.0, 1e-12)
            return [vpp, -((1.0 + 0.5 * Sig_e) * vpp + 3.0 * beta * Sig_e) * fac]

        def ev_w(p, y):
            return y[0]
        ev_w.terminal = True
        ev_w.direction = -1

        def ev_e(p, y):
            return (lnf_i + beta * (varphi_i - y[0]) - p) - lnf_end
        ev_e.terminal = True
        ev_e.direction = -1

        Sig0 = float(np.interp(lnf_cur, LNF, SIG_TAB))
        max_dt = 0.03 if b_idx == 0 else min(0.03, max(1e-5, 0.25 * max(abs(vpp_cur), 1e-5) / max(3.0 * beta * Sig0, 1e-3)))
        sol = solve_ivp(rhs, [p_cur, p_cur + 50.0 + beta * max(vp_cur, 0.0) + 30.0], [vp_cur, vpp_cur],
                        events=[ev_w, ev_e], rtol=rtol, atol=atol, max_step=max_dt)
        if b_idx > 0:
            lnf_seg = lnf_i + beta * (varphi_i - sol.y[0]) - sol.t
            T_seg = np.interp(lnf_seg, LNF, T_TAB)
            if T_seg[-1] < 2.0e-2:
                segs_T.append(T_seg); segs_vp.append(sol.y[0]); segs_vpp.append(sol.y[1])
        if len(sol.t_events[0]) > 0:
            p_hit = float(sol.t_events[0][0])
            vpp_hit = float(sol.y_events[0][0][1])
            lnf_h = lnf_i + beta * varphi_i - p_hit
            T_h = float(np.interp(lnf_h, LNF, T_TAB))
            Sig_h = float(np.interp(lnf_h, LNF, SIG_TAB))
            rat_h = float(np.interp(lnf_h, LNF, RAT_TAB))
            R_cur = get_R()
            dr_d = (1.0 - R_cur * R_cur) * (vpp_hit**2 / 6.0) / max(1.0 - vpp_hit**2 / 6.0, 1e-12) * (1.0 + C_delta * rat_h)
            C_delta += dr_d / rat_h
            bounces.append((p_hit, T_h, vpp_hit, Sig_h))
            p_cur, vp_cur, vpp_cur = p_hit, 0.0, R_cur * abs(vpp_hit)
            if vpp_cur < 1e-9 or R_cur == 0.0:
                break
        else:
            p_cur, vp_cur, vpp_cur = float(sol.t[-1]), float(sol.y[0, -1]), float(sol.y[1, -1])
            break

    gs_e = float(np.interp(lnf_end, LNF, GS_TAB))
    rat_e = float(np.interp(lnf_end, LNF, RAT_TAB))
    dNeff = (gs_e / (1.75 * (4.0 / 11.0)**(4.0 / 3.0))) * (C_delta * rat_e)

    if len(segs_T) > 0:
        tT = np.concatenate(segs_T); tvp = np.concatenate(segs_vp); tvpp = np.concatenate(segs_vpp)
    else:
        tT = np.array([T_end]); tvp = np.array([0.0]); tvpp = np.array([0.0])

    def max_in(tlo, thi):
        m = (tT >= tlo) & (tT <= thi)
        return float(np.max(beta * tvp[m])) if np.any(m) else 0.0

    def max_vpp_in(tlo, thi):
        m = (tT >= tlo) & (tT <= thi)
        return float(np.max(np.abs(tvpp[m]))) if np.any(m) else 0.0

    def at_T(Tt):
        idx = int(np.argmin(np.abs(tT - Tt)))
        return float(beta * tvp[idx])

    I_epm_ratio = 0.0
    C_epm_val = 0.0
    if bounces:
        p1, T1, v1, Sig1 = bounces[0]
        I1 = abs(v1) / ((max(Sig1, 1e-30)**(1.0 / 3.0)) * np.exp(-p1 / 3.0))
        post_gap = [
            abs(vb) / ((max(Sb, 1e-30)**(1.0 / 3.0)) * np.exp(-pb / 3.0))
            for pb, Tb, vb, Sb in bounces if 5e-5 < Tb < 5e-4
        ]
        if post_gap:
            I_epm_max = max(post_gap)
            I_epm_ratio = I_epm_max / I1
            C_epm_val = I_epm_max * np.exp(-p1 / 3.0)  # v0(p) / (Sig(p)^(1/3) e^{-(p-p1)/3})
    else:
        T1, v1 = 0.0, 0.0

    return {
        "beta": beta, "phi_i": varphi_i, "R_mode": R_mode,
        "N_b": len(bounces), "T1": T1, "vpp1": v1,
        "T_last_keV": bounces[-1][1] * 1e6 if bounces else 0.0,
        "A_gap": I_epm_ratio,
        "C_epm": C_epm_val,
        "at_1MeV": at_T(1e-3),
        "max_70_100": max_in(7e-5, 1e-4),
        "max_50_500": max_in(5e-5, 5e-4),
        "max_50_1000": max_in(5e-5, 1e-3),
        "at_10keV": at_T(1e-5),
        "at_1keV": at_T(1e-6),
        "b_vp_end": beta * vp_cur if (not bounces or bounces[-1][1] > T_end) else 0.0,
        "max_vpp_bbn": max_vpp_in(1e-5, 1e-3),
        "dNeff": dNeff,
    }


def evolve_multibounce_rk4(model, beta, varphi_i, R=1.0, T_init=2000.0, T_end=1e-6, dp_base=2e-4):
    """Independent fixed-step RK4 integrator with cubic-Hermite wall-crossing root finding."""
    LNF, T_TAB, SIG_TAB, RAT_TAB = model["lnf"], model["T"], model["Sig"], model["rat"]
    lnf_i = lnf_of_T(model, T_init)
    lnf_end = lnf_of_T(model, T_end)
    p, vp, vpp, C_delta = 0.0, float(varphi_i), 0.0, 0.0
    bounces = []
    tT, tvp = [], []

    def accel(p_l, vp_l, vpp_l):
        lnf = lnf_i + beta * (varphi_i - vp_l) - p_l
        Sig = float(np.interp(lnf, LNF, SIG_TAB))
        rat = float(np.interp(lnf, LNF, RAT_TAB))
        Sig_e = Sig / (1.0 + C_delta * rat)
        fac = max(1.0 - vpp_l * vpp_l / 6.0, 1e-12)
        return -((1.0 + 0.5 * Sig_e) * vpp_l + 3.0 * beta * Sig_e) * fac

    while True:
        lnf = lnf_i + beta * (varphi_i - vp) - p
        if lnf <= lnf_end:
            break
        T_cur = float(np.interp(lnf, LNF, T_TAB))
        if bounces and T_cur < 2e-3:
            tT.append(T_cur); tvp.append(vp)

        h = dp_base
        if bounces:
            Sig0 = float(np.interp(lnf, LNF, SIG_TAB))
            g0 = 3.0 * beta * Sig0
            if g0 > 0.0 and abs(vpp) > 0.0:
                dp_hop = 2.0 * abs(vpp) / g0
                if dp_hop < 50.0 * h:
                    h = max(dp_hop / 60.0, 1e-8)

        k1x = vpp; k1v = accel(p, vp, vpp)
        k2x = vpp + 0.5 * h * k1v; k2v = accel(p + 0.5 * h, vp + 0.5 * h * k1x, k2x)
        k3x = vpp + 0.5 * h * k2v; k3v = accel(p + 0.5 * h, vp + 0.5 * h * k2x, k3x)
        k4x = vpp + h * k3v; k4v = accel(p + h, vp + h * k3x, k4x)
        vp_n = vp + (h / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x)
        vpp_n = vpp + (h / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        p_n = p + h

        if vp_n <= 0.0 and vpp_n < 0.0:
            def herm_x(s):
                return ((2.0 * s**3 - 3.0 * s**2 + 1.0) * vp + (s**3 - 2.0 * s**2 + s) * (h * vpp)
                        + (-2.0 * s**3 + 3.0 * s**2) * vp_n + (s**3 - s**2) * (h * vpp_n))
            s_hit = brentq(herm_x, 0.0, 1.0, xtol=1e-13)
            hh = s_hit * h
            k1x = vpp; k1v = accel(p, vp, vpp)
            k2x = vpp + 0.5 * hh * k1v; k2v = accel(p + 0.5 * hh, vp + 0.5 * hh * k1x, k2x)
            k3x = vpp + 0.5 * hh * k2v; k3v = accel(p + 0.5 * hh, vp + 0.5 * hh * k2x, k3x)
            k4x = vpp + hh * k3v; k4v = accel(p + hh, vp + hh * k3x, k4x)
            p_hit = p + hh
            vpp_hit = vpp + (hh / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
            lnf_h = lnf_i + beta * varphi_i - p_hit
            T_h = float(np.interp(lnf_h, LNF, T_TAB))
            rat_h = float(np.interp(lnf_h, LNF, RAT_TAB))
            dr_d = (1.0 - R * R) * (vpp_hit**2 / 6.0) / max(1.0 - vpp_hit**2 / 6.0, 1e-12) * (1.0 + C_delta * rat_h)
            C_delta += dr_d / rat_h
            bounces.append((p_hit, T_h, vpp_hit))
            p, vp, vpp = p_hit, 0.0, R * abs(vpp_hit)
            if vpp < 1e-9 or R == 0.0:
                break
        else:
            p, vp, vpp = p_n, vp_n, vpp_n

    tT = np.array(tT); tvp = np.array(tvp)
    m50 = (tT >= 5e-5) & (tT <= 1e-3)
    m70 = (tT >= 7e-5) & (tT <= 1e-4)
    return {
        "N_b": len(bounces),
        "T_last_keV": bounces[-1][1] * 1e6,
        "max_50_1000": float(np.max(beta * tvp[m50])) if np.any(m50) else 0.0,
        "max_70_100": float(np.max(beta * tvp[m70])) if np.any(m70) else 0.0,
        "at_10keV": float(beta * tvp[np.argmin(np.abs(tT - 1e-5))]),
        "at_1keV": float(beta * tvp[np.argmin(np.abs(tT - 1e-6))]),
    }


def analytic_drift_bound(model, beta, T1, C_epm, T_eval):
    """Exact temperature-dependent post-bounce drift bound:
      beta * phi_drift^max(T) = max_{T_last > T} [ beta v0(T_last) (1 - e^{-(p-p_last)})
                                                   - 3 beta^2 int_T^{T_last} (1 - e^{-(p-p')}) Sig(T') dp' ]
    plus bounce-apex bound beta*phi_apex(T) = v0(T)^2 / (6*Sig(T)) at T_eval.
    Here C_epm = A_gap * |v1| / Sig(T1)^(1/3).
    """
    _, gS1_a, _ = model["fn"](T1)
    gS1 = float(gS1_a[0])

    T_min = max(T_eval, 1e-7)
    T_grid = np.geomspace(T_min, 2.0e-4, 2000)
    _, gS_g, Sig_g = model["fn"](T_grid)
    ep_ratio = (T_grid / T1) * ((gS_g / gS1)**(1.0 / 3.0))
    v0_g = C_epm * (np.maximum(Sig_g, 1e-300)**(1.0 / 3.0)) * (ep_ratio**(1.0 / 3.0))

    lnf_g = np.log(T_grid * (gS_g**(1.0 / 3.0)))
    factor = 1.0 - np.exp(lnf_g[0] - lnf_g)
    integrand = factor * Sig_g
    dlnf = np.diff(lnf_g)
    cum_int = np.concatenate([[0.0], np.cumsum(0.5 * (integrand[:-1] + integrand[1:]) * dlnf)])

    Phi = beta * v0_g * factor - 3.0 * (beta**2) * cum_int
    idx_max = int(np.argmax(Phi))
    T_star = float(T_grid[idx_max])
    i0 = max(1, min(idx_max, len(T_grid) - 2))
    alpha_star = (np.log(max(Sig_g[i0 + 1], 1e-300)) - np.log(max(Sig_g[i0 - 1], 1e-300))) / (np.log(T_grid[i0 + 1]) - np.log(T_grid[i0 - 1]))
    b_apex = float((v0_g[0]**2) / (6.0 * max(Sig_g[0], 1e-300))) if Sig_g[0] > 0.0 else np.inf
    return {
        "drift_max": float(max(Phi[idx_max], 0.0)),
        "T_star_keV": T_star * 1e6,
        "alpha_star": float(alpha_star),
        "b_v0_star": float(beta * v0_g[idx_max]),
        "b_apex": b_apex,
    }


_WORKER_SM = None


def _init_sm_worker():
    global _WORKER_SM
    _WORKER_SM = build_sm_model(False, False)


def _worker_check7_adapt(args):
    beta, phi_i, R_mode, seed, T_end = args
    return evolve_multibounce(_WORKER_SM, beta, phi_i, R_mode=R_mode, seed=seed, T_end=T_end)


def _worker_check7_rk4(args):
    beta, phi_i, R = args
    return phi_i, evolve_multibounce_rk4(_WORKER_SM, beta, phi_i, R=R, T_end=1e-6, dp_base=2e-4)


# =============================================================================
# MODULE 5: Positive-Definite Multi-Mode IR-Identical UV Wall Counterexample
# =============================================================================
def run_posdef_uv_wall(g_uv, v0=10.0, N_uv=8):
    """Strictly non-negative 2-sector UV wall indistinguishable from canonical V at phi = 4 M."""
    eps_uv = 0.35

    def Vw(phi):
        r2 = phi * phi + eps_uv * eps_uv
        return np.exp(1.0 / r2) - 1.0

    def dVw(phi):
        r2 = phi * phi + eps_uv * eps_uv
        return np.exp(1.0 / r2) * (-2.0 * phi / (r2 * r2))

    def S_uv(phi):
        return np.exp(-(phi / 0.9)**6) * np.sqrt(Vw(phi) + 1e-12)

    def dS_uv(phi):
        g = np.exp(-(phi / 0.9)**6)
        sV = np.sqrt(Vw(phi) + 1e-12)
        return g * (-6.0 * (phi**5) / (0.9**6)) * sV + g * (0.5 * dVw(phi) / sV)

    phi_ta0 = brentq(lambda p: Vw(p) - 0.5 * v0**2, 1e-4, 5.0)
    w_wall = abs(dVw(phi_ta0)) / v0
    m_arr = w_wall * np.linspace(0.25, 1.8, N_uv)
    phi_start = 4.0
    E0 = 0.5 * v0**2 + Vw(phi_start)
    y0 = np.zeros(2 + 2 * N_uv)
    y0[0], y0[1] = phi_start, -v0

    def rhs(t, y):
        phi, vp = y[0], y[1]
        chi, vc = y[2:2 + N_uv], y[2 + N_uv:]
        S, dS = S_uv(phi), dS_uv(phi)
        shift = m_arr * chi + g_uv * S
        out = np.empty_like(y)
        out[0] = vp
        out[1] = -(dVw(phi) + g_uv * dS * np.sum(shift))
        out[2:2 + N_uv] = vc
        out[2 + N_uv:] = -(m_arr * shift)
        return out

    def ev_exit(t, y):
        return y[0] - phi_start if y[1] > 0 else -1.0
    ev_exit.terminal = True
    ev_exit.direction = 1

    sol = solve_ivp(rhs, [0.0, 40.0], y0, events=[ev_exit], rtol=1e-9, atol=1e-11)
    phi_f, vp_f = float(sol.y[0, -1]), float(sol.y[1, -1])
    chi_f, vc_f = sol.y[2:2 + N_uv, -1], sol.y[2 + N_uv:, -1]
    shift_f = m_arr * chi_f + g_uv * S_uv(phi_f)
    E_uv_f = float(0.5 * np.sum(vc_f**2 + shift_f**2))
    E_f = 0.5 * vp_f**2 + Vw(phi_f) + E_uv_f
    R = vp_f / v0 if phi_f >= phi_start - 1e-2 else 0.0
    return R, E_uv_f / E0, abs(E_f - E0) / E0


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t_start = time.time()
    n_workers = min(24, max(1, os.cpu_count() or 1))
    ctx = mp.get_context("spawn")

    print("=" * 84)
    print("PC-002828 VERIFICATION SUITE (REVISED): CANONICAL RUNAWAY CHAMELEON IN RADIATION ERA")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # CHECK 1: Standard Model Kicks, Surfing Thresholds & Thermalization State
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Standard Model Kick Function, Surfing Thresholds & Initial State")
    sm_std = build_sm_model(False, False)
    sm_qcd = build_sm_model(True, False)
    T_scan = np.geomspace(1e-5, 2000.0, 15000)
    _, _, Sig_s = sm_std["fn"](T_scan)
    assert abs(sm_std["fn"](1e-6)[0][0] - 3.36264) < 1e-4

    kicks = [
        ("Kick 1 (t,H,Z,W)", 10.0, 500.0, 3.05, 3.08),
        ("Kick 2 (b,tau,c)", 0.1701, 10.0, 2.74, 2.78),
        ("Kick 3 (pi,mu)",   0.007, 0.1699, 1.99, 2.03),
        ("Kick 4 (e+-)",     1e-5, 0.007, 1.82, 1.86),
    ]
    for name, tlo, thi, b_eb_ref, b_ex_ref in kicks:
        m = (T_scan >= tlo) & (T_scan <= thi)
        i = int(np.argmax(Sig_s[m]))
        Tm, Sm = float(T_scan[m][i]), float(Sig_s[m][i])
        b_eb = np.sqrt(1.0 / (3.0 * Sm))
        b_ex = np.sqrt((2.0 / Sm + 1.0) / 6.0)
        print(f"  {name:17s}: T_pk={Tm:8.5f} GeV, Sigma_max={Sm:.5f}, "
              f"beta_surf(EBBH)={b_eb:.3f}, beta_surf(exact)={b_ex:.3f}")
        assert abs(b_eb - b_eb_ref) < 0.01 and abs(b_ex - b_ex_ref) < 0.01

    mg = (T_scan >= 1e-3) & (T_scan <= 0.05)
    ig = int(np.argmin(Sig_s[mg]))
    T_gap, S_gap = float(T_scan[mg][ig]), float(Sig_s[mg][ig])
    print(f"  Gap minimum      : T={T_gap*1e3:.2f} MeV, Sigma_min={S_gap:.6f} [EBBH ref: 7.4 MeV, 0.00026]")
    assert abs(T_gap * 1e3 - 7.43) < 0.1 and abs(S_gap - 0.00026) < 1e-5

    r_307 = evolve_pre_bounce(sm_std, 3.07, 30.0, exact_eom=False)
    print(f"  EBBH EW surfer (beta=3.07): T_s = {r_307['T1']:.2f} GeV [EBBH ref: 61 GeV]")
    assert r_307["hit"] and abs(r_307["T1"] - 61.05) < 0.5

    H_172 = np.sqrt(np.pi**2 * 101.0 / 90.0) * (172.0**2) / M_PL
    al_s = 0.108
    coeff_172 = (al_s / (4.0 * np.pi)) * (172.0**2 / M_PL**2) * 172.0 + (al_s**3 / (16.0 * np.pi**2)) * (172.0**3 / M_PL**2)
    beta_th_min = np.sqrt(H_172 / coeff_172)
    print(f"  SM thermalization bound (T=172 GeV): Gamma_th/H < 1 for beta < {beta_th_min:.2e} "
          f"(at beta=10: {(10.0/beta_th_min)**2:.2e})")
    assert beta_th_min > 1e9

    S_qcd_pk = float(np.max(sm_qcd["Sig"][(sm_qcd["T"] > 0.08) & (sm_qcd["T"] < 0.5)]))
    b_qcd_surf = np.sqrt((2.0 / S_qcd_pk + 1.0) / 6.0)
    print(f"  Lattice-QCD crossover (+0.25 at 200 MeV): beta_surf(QCD) drops to {b_qcd_surf:.2f}")
    assert b_qcd_surf < 1.3

    # -------------------------------------------------------------------------
    # CHECK 2: Bernstein Complete-Monotonicity Theorems & Exact Gap to 16 pi^2
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Exact Bernstein Complete-Monotonicity Theorems & (kappa/2)(V'')^2 = V Analysis")
    for n in [0.5, 1.0, 2.0, 4.0, 10.0]:
        min_i1, min_i2, min_i3 = np.inf, np.inf, np.inf
        for x in np.geomspace(0.05, 1e3, 45):
            lR = log_Vr_over_V(x, n, M=1.0, r_max=21)
            r31 = lR[3] - lR[1]
            for k in range(2, 10):
                min_i1 = min(min_i1, (lR[2 * k + 1] - lR[1]) - k * r31)
            min_i2 = min(min_i2, (lR[4] - lR[2]) - r31)
            min_i3 = min(min_i3, lR[4] - 2.0 * lR[2])
        print(f"  n={n:4.1f}: min log[(V^(2k+1)/V')/(V'''/V')^k]={min_i1:+.2e}, "
              f"min log[(V4/V2)/(V3/V1)]={min_i2:+.2e}, min log[V4*V/V2^2]={min_i3:+.2e}")
        assert min_i1 > 0.0 and min_i2 > 0.0 and min_i3 > 0.0

    # Explicit algebraic check of (kappa/2)(V'')^2 = V (Reviewer Request 1)
    print("  -- Exact equality (kappa/2)(V'')^2 = V vs 2/kappa and 16*pi^2 = 157.91 --")
    for kappa in [0.41, 0.45, 0.10, 0.03]:
        parts = []
        for n in [1.0, 2.0, 4.0, 10.0]:
            x_eq = brentq(lambda x: np.log(0.5 * kappa) + 2.0 * log_Vr_abs(x, n, M=1.0, r_max=4)[2]
                          - log_Vr_abs(x, n, M=1.0, r_max=4)[0], 0.05, 50.0)
            lV = log_Vr_abs(x_eq, n, M=1.0, r_max=4)
            lam4 = float(np.exp(lV[4]))
            lm, _, lEu, _ = compute_unitarity_cutoffs(x_eq, n, M=1.0, r_max=100)
            parts.append(f"n={n:g}: lam4={lam4:5.1f} (LamU/m={np.exp(lEu-lm):.2f})")
            if kappa == 0.41 and n in [1.0, 2.0, 4.0]:
                assert 45.0 < lam4 < 73.0 and lam4 < 16.0 * np.pi**2 and np.exp(lEu - lm) > 2.5
            if kappa == 0.45 and n in [1.0, 2.0, 4.0]:
                assert 42.0 < lam4 < 68.0
        print(f"  kappa={kappa:4.2f} (2/k={2.0/kappa:5.2f}): " + " | ".join(parts))

    # -------------------------------------------------------------------------
    # CHECK 3: Field-Dependent EFT Cutoffs & Analytical Two-Sided mu Corridor
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Field-Dependent EFT Cutoffs Lambda_V(phi), M_p/beta, M_p & Analytical mu_crit(n)")
    for n in [1.0, 2.0, 4.0, 10.0]:
        x_8pi = brentq(lambda x: log_Vr_abs(x, n, M=1.0, r_max=4)[4] - np.log(8.0 * np.pi), 1e-2, 100.0)
        x_16pi2 = brentq(lambda x: log_Vr_abs(x, n, M=1.0, r_max=4)[4] - np.log(16.0 * np.pi**2), 1e-2, 100.0)
        pd_crit = np.sqrt(2.0 * (np.exp(x_16pi2**(-n)) - 1.0))
        lV_sc = log_Vr_abs(x_16pi2, n, M=1.0, r_max=4)
        m_sc = np.exp(0.5 * lV_sc[2])
        mu_minus = m_sc * np.exp(-1.5)
        mu_plus = m_sc * np.exp(0.5)
        rat_br_h = np.exp((lV_sc[3] - lV_sc[1]) - (lV_sc[4] - lV_sc[2]))
        mu_br = m_sc * np.exp(-0.5 - 1.0 / rat_br_h)
        m_8pi = np.exp(0.5 * log_Vr_abs(x_8pi, n, M=1.0, r_max=4)[2])
        mu_8pi = m_8pi * np.exp(-0.5 * (4.0 * np.pi + 1.0))
        lm_sc, _, lEu_sc, _ = compute_unitarity_cutoffs(x_16pi2, n, M=M_FID, r_max=100)
        lm_hi, _, lEu_hi, _ = compute_unitarity_cutoffs(10.0, n, M=M_FID, r_max=100)
        lm_lo, _, lEu_lo, _ = compute_unitarity_cutoffs(0.5, n, M=M_FID, r_max=100)
        log10_hi = (lEu_hi - lm_hi) / np.log(10.0)
        log10_lo = (lEu_lo - lm_lo) / np.log(10.0)
        b_mat = brentq(lambda b: np.log(max(k_peak_analytic(evolve_pre_bounce(sm_std, b, 1.0)["phidot1"], n, M_FID), 1e-30) / (M_PL / b)),
                       2.5, 5.0, xtol=2e-3)
        b_pl = brentq(lambda b: np.log(max(k_peak_analytic(evolve_pre_bounce(sm_std, b, 1.0)["phidot1"], n, M_FID), 1e-30) / M_PL),
                      2.5, 6.0, xtol=2e-3)
        print(f"  n={n:4.1f}: x_sc(8pi)={x_8pi:.4f}, x_sc(16pi^2)={x_16pi2:.4f}, c_sc={pd_crit:.4f}, "
              f"LamU/m@x_sc={np.exp(lEu_sc-lm_sc):.3f}, log10(LamU/m)@10M={log10_hi:+4.1f}/@0.5M={log10_lo:+6.1f}")
        print(f"         mu_crit-/M={mu_minus:.4f}, mu_crit+/M={mu_plus:.4f}, mu_BR/M={mu_br:.4f}, "
              f"mu_8pi/M={mu_8pi:.2e} | beta(k=Mp/b)={b_mat:.3f}, beta(k=Mp)={b_pl:.3f}")
        assert log10_hi > 3.0 and log10_lo < -2.0 and np.exp(lEu_sc - lm_sc) > 1.1 and b_mat < b_pl
        assert mu_minus < 1.0 < mu_plus  # mu = M lies strictly inside the closed corridor!

    # -------------------------------------------------------------------------
    # CHECK 4: Coupled Bloch-Bogoliubov Backreaction (EBBH vs Fixed-mu Renorm)
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Coupled Bloch-Bogoliubov Solver: EBBH Benchmarks vs Fixed-mu (mu=M) Renormalization")
    r_eb1 = solve_bounce_bb(-100.0, n=2.0, M=M_FID, mode="ebbh", k_IR=1e15, k_max=1e18, N_k=120)
    r_eb2 = solve_bounce_bb(-100.0, n=2.0, M=M_FID, mode="ebbh", k_IR=1e14, k_max=1e18, N_k=120)
    r_eb3 = solve_bounce_bb(-2e4,   n=2.0, M=M_FID, mode="ebbh", k_IR=1e17, k_max=1e20, N_k=120)
    print(f"  EBBH (-100, kIR=1e15) : x_ta={r_eb1['x_ta']:.5f}, k_pk={r_eb1['k_pk']:.3e}, "
          f"kappa={r_eb1['kappa']:.4f}, f_end={r_eb1['f_end']:.3f}, R={r_eb1['R']:.3f}, dE/E={r_eb1['dE_rel']:.1e}")
    print(f"  EBBH (-100, kIR=1e14) : x_ta={r_eb2['x_ta']:.5f}, k_pk={r_eb2['k_pk']:.3e}, "
          f"kappa={r_eb2['kappa']:.4f}, f_end={r_eb2['f_end']:.3f}, R={r_eb2['R']:.3f}, dE/E={r_eb2['dE_rel']:.1e}")
    print(f"  EBBH (-2e4, kIR=1e17) : x_ta={r_eb3['x_ta']:.5f}, k_pk={r_eb3['k_pk']:.3e}, "
          f"kappa={r_eb3['kappa']:.4f}, f_end={r_eb3['f_end']:.3f}, R={r_eb3['R']:.3f}, dE/E={r_eb3['dE_rel']:.1e}")
    assert 2.0e16 < r_eb1["k_pk"] < 3.0e16 and 5.0e18 < r_eb3["k_pk"] < 6.2e18
    assert r_eb1["f_end"] > r_eb2["f_end"] + 0.2
    assert r_eb1["dE_rel"] < 1e-9 and r_eb3["dE_rel"] < 1e-8

    ren_fends = []
    for fac in [1e-1, 1e-2, 1e-3]:
        rr = solve_bounce_bb(-100.0, n=2.0, M=M_FID, mode="renorm", k_IR_factor=fac, mu_ren=M_FID, N_k=140)
        ren_fends.append(rr["f_end"])
        k_pred = np.log(rr["k_pk"] / M_FID) / (16.0 * np.pi**2)
        print(f"  Renorm (-100, mu=M, kIR/m={fac:.0e}): x_ta={rr['x_ta']:.6f}, k_pk={rr['k_pk']:.3e}, "
              f"kappa={rr['kappa']:.4f} (pred {k_pred:.4f}), f_end={rr['f_end']:.5f}, R={rr['R']:.5f}, "
              f"dE/E={rr['dE_rel']:.1e}, eps_BR={rr['eps_BR']:.2e}, eps_H={rr['eps_H']:.2e}")
        assert abs(rr["kappa"] - k_pred) / k_pred < 0.02 and rr["eps_H"] > rr["eps_BR"] > 1e30 and rr["dE_rel"] < 1e-9
    assert max(ren_fends) - min(ren_fends) < 1e-4

    for n_chk in [1.0, 4.0]:
        rr = solve_bounce_bb(-100.0, n=n_chk, M=M_FID, mode="renorm", k_IR_factor=1e-2, mu_ren=M_FID, N_k=140)
        k_pred = np.log(rr["k_pk"] / M_FID) / (16.0 * np.pi**2)
        print(f"  Renorm (n={n_chk:.0f}, -100, mu=M)    : x_ta={rr['x_ta']:.5f}, k_pk={rr['k_pk']:.3e}, "
              f"kappa={rr['kappa']:.4f} (pred {k_pred:.4f}), f_end={rr['f_end']:.5f}, R={rr['R']:.5f}, eps_H={rr['eps_H']:.2e}")
        assert abs(rr["kappa"] - k_pred) / k_pred < 0.02 and rr["eps_H"] > rr["eps_BR"] > 1e30

    # -------------------------------------------------------------------------
    # CHECK 5: Sub-Cutoff Strong-Backreaction Window (Regime II) vs (n, mu/M)
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Sub-Cutoff Strong-Backreaction Window (Regime II) Across (n, mu/M, |phidot|/M^2)")
    # 5a. Explicit reproduction of Reviewer Point: n=2, |phidot|/M^2 = 1.2
    print("  -- 5a. Explicit Reviewer Benchmark: n=2, |phidot_M|/M^2 = 1.2 (< c_sc=1.3059) --")
    with ctx.Pool(processes=3) as pool:
        c5a_out = dict(pool.map(_worker_check5a, [0.01, 0.1, 1.0]))
    r_12_001, r_12_01, r_12_1 = c5a_out[0.01], c5a_out[0.1], c5a_out[1.0]
    for lbl, rr in [("mu=0.01 M", r_12_001), ("mu=0.10 M", r_12_01), ("mu=1.00 M", r_12_1)]:
        print(f"    {lbl}: x_ta={rr['x_ta']:.4f}, lam4/16pi2={rr['lam4_16pi2']:.4f}, LamU/m={rr['Lam_u_over_m']:.3f}, "
              f"epsH_cw={rr['eps_H_cw']:+.4f}, epsH_dyn={rr['eps_H_dyn']:+.4f}, epsH={rr['eps_H']:.4f}, "
              f"epsBR={rr['eps_BR']:.4f}, f_end={rr['f_end']:.4e}")
    assert abs(r_12_001["eps_H"] - 1.4066) < 0.02 and abs(r_12_001["lam4_16pi2"] - 0.3185) < 0.01
    assert abs(r_12_001["Lam_u_over_m"] - 4.14) < 0.1 and abs(r_12_1["eps_H"] - 0.0159) < 0.002

    # 5b. Dense parallel scan over (n, mu) mapping exact Regime II open/closed windows
    print("  -- 5b. Full (n, mu) Regime II Window Map (eps_H >= 1 while lam4 < 16pi^2 & m_phi < Lam_unit) --")
    pd_grids = {
        (1.0, "1e-13 M (H_BBN)"): [1.2, 1.32, 1.40, 1.48, 2.5, 3.50, 3.70],
        (1.0, "4e-3 M (H_EW)"):   [1.48, 1.60, 1.70, 1.78, 2.20, 2.32],
        (1.0, "0.01 M"):          [1.52, 1.62, 1.72, 1.80, 2.15, 2.25],
        (1.0, "0.1 M"):           [1.65, 1.75, 1.85, 1.92, 1.98, 2.05],
        (1.0, "1.0 M"):           [1.72, 1.84, 1.98, 2.08, 2.20, 2.28],
        (1.0, "m_phi(x_ta) (RG)"):[1.65, 1.70, 1.73, 1.76],
        (2.0, "1e-13 M (H_BBN)"): [0.78, 0.88, 0.92, 0.98, 2.0, 2.90, 3.02],
        (2.0, "4e-3 M (H_EW)"):   [1.04, 1.12, 1.20, 1.26, 1.70, 1.80],
        (2.0, "0.01 M"):          [0.5, 0.8, 1.0, 1.1, 1.2, 1.25, 1.3, 1.5, 1.65, 1.7, 2.0, 2.5],
        (2.0, "0.1 M"):           [1.18, 1.28, 1.35, 1.42, 1.48, 1.55],
        (2.0, "1.0 M"):           [0.5, 0.8, 1.0, 1.1, 1.2, 1.3, 1.35, 1.5, 1.6, 1.7, 1.8, 2.0, 2.5],
        (2.0, "m_phi(x_ta) (RG)"):[1.20, 1.24, 1.28, 1.32],
        (4.0, "1e-13 M (H_BBN)"): [0.38, 0.45, 0.50, 1.2, 1.95, 2.08],
        (4.0, "4e-3 M (H_EW)"):   [0.58, 0.64, 0.68, 0.72, 1.08, 1.16],
        (4.0, "0.01 M"):          [0.60, 0.66, 0.70, 0.75, 1.04, 1.10],
        (4.0, "0.1 M"):           [0.70, 0.76, 0.81, 0.86, 0.91, 0.96],
        (4.0, "1.0 M"):           [0.74, 0.80, 1.02, 1.08, 1.15, 1.21],
        (4.0, "m_phi(x_ta) (RG)"):[0.68, 0.72, 0.76, 0.80],
        (2.0, "10 M (UV)"):       [1.00, 1.05, 1.10, 1.15],
        (2.0, "Lam_unit (UV)"):   [1.05, 1.10, 1.15, 1.20],
    }
    mu_meta = {
        "1e-13 M (H_BBN)":  ("fixed", 1e-13),
        "4e-3 M (H_EW)":    ("fixed", 4e-3),
        "0.01 M":           ("fixed", 0.01),
        "0.1 M":            ("fixed", 0.1),
        "1.0 M":            ("fixed", 1.0),
        "m_phi(x_ta) (RG)": ("m_ta",  1.0),
        "10 M (UV)":        ("fixed", 10.0),
        "Lam_unit (UV)":    ("lam_u", 1.0),
    }
    order_c5 = list(pd_grids.keys())
    flat_tasks = [
        (n, mu_lbl, mu_meta[mu_lbl][0], mu_meta[mu_lbl][1], pd_r)
        for (n, mu_lbl) in order_c5 for pd_r in pd_grids[(n, mu_lbl)]
    ]

    with ctx.Pool(processes=n_workers) as pool:
        flat_res = pool.map(_worker_check5_pt, flat_tasks)

    grouped = {k: [] for k in order_c5}
    for n, mu_lbl, pd_r, r in flat_res:
        grouped[(n, mu_lbl)].append((pd_r, r))
    c5_results = [(n, mu_lbl, sorted(grouped[(n, mu_lbl)], key=lambda x: x[0])) for (n, mu_lbl) in order_c5]

    def _find_cross(rows, key, thresh, above=True):
        prev_p, prev_v = None, None
        for p, r in rows:
            if r["collapsed"]:
                return None
            v = r[key]
            if (v >= thresh) if above else (v <= thresh):
                if prev_p is None:
                    return p
                t = (thresh - prev_v) / (v - prev_v) if abs(v - prev_v) > 1e-15 else 0.0
                return prev_p + t * (p - prev_p)
            prev_p, prev_v = p, v
        return None

    print(f"  {'n':>2s} | {'mu scale':<17s} | {'c(epsH=1)':>9s} | {'c(epsBR=1)':>10s} | {'c(lam4=16p2)':>12s} | "
          f"{'Regime II Window':<23s} | {'max f_end':>9s} | {'max|eH_dyn|':>11s}")
    for n, mu_lbl, rows in c5_results:
        p_eH = _find_cross(rows, "eps_H", 1.0, True)
        p_eB = _find_cross(rows, "eps_BR", 1.0, True)
        p_l4 = _find_cross(rows, "lam4_16pi2", 1.0, True)
        p_Lu = _find_cross(rows, "Lam_u_over_m", 1.0, False)
        p_cut = min([x for x in [p_l4, p_Lu] if x is not None], default=None)
        sub_cut = [r for _, r in rows if (not r["collapsed"]) and r["lam4_16pi2"] < 1.0 and r["Lam_u_over_m"] > 1.0]
        max_f = max((r["f_end"] for r in sub_cut), default=0.0)
        max_dyn = max((abs(r["eps_H_dyn"]) for r in sub_cut), default=0.0)

        is_uv = ("UV" in mu_lbl)
        if is_uv:
            p_col = next((p for p, r in rows if r["collapsed"]), None)
            win_s = f"[{p_eH:.3f}, {p_col:.2f}*] (neg-CW)" if (p_eH and p_col) else "neg-CW"
        elif p_eH is not None and p_cut is not None and p_eH < p_cut:
            win_s = f"[{p_eH:.3f}, {p_cut:.3f}]"
        else:
            win_s = "CLOSED"
        f9 = lambda v: f"{v:9.3f}" if v is not None else f"{'--':>9s}"
        f10 = lambda v: f"{v:10.3f}" if v is not None else f"{'--':>10s}"
        f12 = lambda v: f"{v:12.3f}" if v is not None else f"{'--':>12s}"
        print(f"  {n:2.0f} | {mu_lbl:<17s} | {f9(p_eH)} | {f10(p_eB)} | {f12(p_l4)} | {win_s:<23s} | {max_f:9.3e} | {max_dyn:11.4f}")

        assert max_dyn < 0.40 and max_f < 0.08
        if mu_lbl in ("1e-13 M (H_BBN)", "4e-3 M (H_EW)", "0.01 M", "0.1 M"):
            assert p_eH is not None and p_cut is not None and p_eH < p_cut
        if mu_lbl in ("1.0 M", "m_phi(x_ta) (RG)"):
            assert (p_eH is None) or (p_cut is not None and p_eH > p_cut)

    # 5c. Print dense [0.5, 2.5] profile for n=2 at mu=0.01 M vs mu=1.0 M
    print("  -- 5c. Dense |phidot_M|/M^2 Profile for n=2 (mu = 0.01 M vs mu = 1.0 M) --")
    d001 = dict(grouped[(2.0, "0.01 M")])
    d100 = dict(grouped[(2.0, "1.0 M")])
    for pd_r in [0.5, 0.8, 1.0, 1.1, 1.2, 1.3, 1.5, 1.7, 2.0, 2.5]:
        a, b_r = d001[pd_r], d100[pd_r]
        print(f"    pd/M^2={pd_r:4.2f} | mu=0.01M: lam4/16p2={a['lam4_16pi2']:.3f}, LamU/m={a['Lam_u_over_m']:6.2f}, "
              f"epsH={a['eps_H']:6.3f}, f={a['f_end']:.2e} | mu=M: lam4/16p2={b_r['lam4_16pi2']:.3f}, "
              f"LamU/m={b_r['Lam_u_over_m']:6.2f}, epsH={b_r['eps_H']:6.3f}, f={b_r['f_end']:.2e}")

    # -------------------------------------------------------------------------
    # CHECK 6: Positive-Definite IR-Identical UV Wall Counterexample
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Positive-Definite IR-Identical Multi-Mode UV Completion (O(1) R Spread)")
    R_uv_list = []
    for g_uv in [0.0, 0.3, 0.6, 1.0]:
        R_uv, f_uv, dE_uv = run_posdef_uv_wall(g_uv)
        R_uv_list.append(R_uv)
        print(f"  g_UV={g_uv:3.1f}: R={R_uv:.4f}, f_UV={f_uv:.4f}, R^2+f_UV={R_uv**2+f_uv:.5f}, dE/E={dE_uv:.1e}")
        assert dE_uv < 1e-6 and 0.995 < R_uv**2 + f_uv < 1.001
    assert max(R_uv_list) > 0.999 and min(R_uv_list) < 0.35

    # -------------------------------------------------------------------------
    # CHECK 7: Multi-Bounce Post-Impact Cosmology & Drift-Corrected Regime III-A Bounds
    # -------------------------------------------------------------------------
    print("\n[CHECK 7] Post-Bounce Cosmological Evolution to BBN (Regime III-A Drift-Corrected vs III-B)")

    # 7a. Explicit Reviewer Reproduction & Adaptive vs Fixed-Step RK4 Cross-Check
    print("  -- 7a. Reviewer Cases & Adaptive vs Fixed-Step RK4 Cross-Check (beta=3.5, R=1.0) --")
    rk4_phis = [2.52, 5.0, 10.0, 20.0]
    with ctx.Pool(processes=4, initializer=_init_sm_worker) as pool:
        rk4_out = pool.map(_worker_check7_rk4, [(3.5, p, 1.0) for p in rk4_phis])
        adp_out = pool.map(_worker_check7_adapt, [(3.5, p, 1.0, 0, 1e-6) for p in rk4_phis])
    for (phi_i, rr), ra in zip(rk4_out, adp_out):
        print(f"    phi_i={phi_i:5.2f} M_p | Adapt: N_b={ra['N_b']:3d}, [70-100k]={ra['max_70_100']:.6f}, "
              f"[50k-1M]={ra['max_50_1000']:.5f}, @10keV={ra['at_10keV']:.5f}, @1keV={ra['at_1keV']:.5f}")
        print(f"                  | RK4  : N_b={rr['N_b']:3d}, [70-100k]={rr['max_70_100']:.6f}, "
              f"[50k-1M]={rr['max_50_1000']:.5f}, @10keV={rr['at_10keV']:.5f}, @1keV={rr['at_1keV']:.5f}")
        assert ra["N_b"] == rr["N_b"]
        assert abs(ra["max_50_1000"] - rr["max_50_1000"]) < 1e-5
        assert abs(ra["at_10keV"] - rr["at_10keV"]) < 1e-5
        assert abs(ra["at_1keV"] - rr["at_1keV"]) < 1e-5
        if phi_i in (10.0, 20.0):
            assert abs(ra["max_50_1000"] - 4.83e-4) < 1e-5
            assert abs(ra["at_10keV"] - 7.50e-4) < 1e-5

    # 7b. Wide Regime III-A Sweep over phi_i in [0.05, 50] M_p, beta in {3.15, 3.5, 5.0, 10.0}, R in [0, 1]
    print("  -- 7b. Wide Regime III-A Sweep (phi_i in [0.05, 50] M_p, R in [0, 1]) & Analytical Drift Bounds --")
    phi_sweep = [0.05, 0.1, 0.2, 0.5, 0.72, 0.96, 1.0, 1.44, 2.04, 2.52, 3.24, 5.0, 10.0, 20.0, 50.0]
    betas_A = [3.15, 3.5, 5.0, 10.0]
    jobs_7b = [(b, p, 1.0, 0, 1e-6) for b in betas_A for p in phi_sweep]
    for b in betas_A:
        for p in [0.5, 0.8, 1.0, 2.52, 5.0, 10.0, 20.0]:
            jobs_7b.append((b, p, 0.0, 0, 1e-5))
        for R_m in [0.4, 0.8, 0.95, "random", "high_random"]:
            jobs_7b.append((b, 5.0, R_m, 7, 1e-6))
            jobs_7b.append((b, 10.0, R_m, 11, 1e-6))
    for p in [2.52, 10.0]:
        for R_m in [0.99, 0.995, 0.999]:
            jobs_7b.append((3.5, p, R_m, 7, 1e-6))

    with ctx.Pool(processes=n_workers, initializer=_init_sm_worker) as pool:
        res_7b = pool.map(_worker_check7_adapt, jobs_7b)

    for b in betas_A:
        sub_R1 = [r for r in res_7b if r["beta"] == b and r["R_mode"] == 1.0]
        sub_all = [r for r in res_7b if r["beta"] == b]
        surf = [r for r in sub_R1 if r["phi_i"] == 20.0][0]
        w_C = max(sub_R1, key=lambda x: x["C_epm"])
        max_1M = max(r["at_1MeV"] for r in sub_all)
        max_70_100 = max(r["max_70_100"] for r in sub_all)
        max_50_500 = max(r["max_50_500"] for r in sub_all)
        max_50_1000 = max(r["max_50_1000"] for r in sub_all)
        max_10k = max(r["at_10keV"] for r in sub_all)
        max_1k = max(r["at_1keV"] for r in sub_all)
        max_vpp = max(r["max_vpp_bbn"] for r in sub_all)
        max_dn = max(r["dNeff"] for r in sub_all)
        max_dn_surf = max(r["dNeff"] for r in sub_all if r["phi_i"] >= 5.0)

        # Analytical drift & bounce-apex bounds using worst C_epm (and adiabatic A_gap=1 for beta=10)
        C_bound = max(w_C["C_epm"], abs(surf["vpp1"]) / (float(sm_std["fn"](surf["T1"])[2][0])**(1.0 / 3.0)))
        T1_ref = w_C["T1"] if w_C["C_epm"] >= C_bound - 1e-12 else surf["T1"]
        b_10k = analytic_drift_bound(sm_std, b, T1_ref, C_bound, 1e-5)
        b_0k  = analytic_drift_bound(sm_std, b, T1_ref, C_bound, 1e-7)
        b_70k = analytic_drift_bound(sm_std, b, T1_ref, C_bound, 7e-5)
        # Surfer plateau (phi_i >= 10, R=1) drift bound
        s_10k = analytic_drift_bound(sm_std, b, surf["T1"], surf["C_epm"], 1e-5)
        s_0k  = analytic_drift_bound(sm_std, b, surf["T1"], surf["C_epm"], 1e-7)

        # Heavy relic bound at T = 0.1 MeV (using surfer impact energy)
        T1s = surf["T1"]
        gs1, gS1, _ = sm_std["fn"](T1s)
        gs01, gS01, _ = sm_std["fn"](1e-4)
        e1_frac = (surf["vpp1"]**2 / 6.0) / (1.0 - surf["vpp1"]**2 / 6.0)
        f_heavy_max = 0.05 / (e1_frac * (T1s / 1e-4) * (float(gs1[0]) / float(gs01[0])) * (float(gS01[0]) / float(gS1[0])))

        print(f"    beta={b:5.2f} (T_surf={T1s:6.2f} GeV, A_gap: surf={surf['A_gap']:.3f}, max={w_C['A_gap']:.3f}@phi_i={w_C['phi_i']}):")
        print(f"      Surfer (phi>=10,R=1): [70-100k]={surf['max_70_100']:.6f}, [50k-1M]={surf['max_50_1000']:.5f}, "
              f"@10keV={surf['at_10keV']:.5f} (env {s_10k['drift_max']:.5f}), @1keV={surf['at_1keV']:.5f} (T->0 env {s_0k['drift_max']:.5f})")
        print(f"      ALL phi_i & ALL R   : @1MeV<={max_1M:.5f}, [70-100k]<={max_70_100:.6f} (apex {b_70k['b_apex']:.6f}), "
              f"[50-500k]<={max_50_500:.5f}, [50k-1M]<={max_50_1000:.5f}")
        print(f"                            @10keV<={max_10k:.5f} (drift env {b_10k['drift_max']:.5f}, T*={b_10k['T_star_keV']:.1f}keV), "
              f"@1keV<={max_1k:.5f} (T->0 env {b_0k['drift_max']:.5f})")
        print(f"                            max|vp'|={max_vpp:.5f}, max dNeff={max_dn:.5f} (surfer {max_dn_surf:.5f}), f_heavy_max={f_heavy_max:.2e}")
        # Strict bound assertions (allowing tiny ~2-4% last-hop non-adiabatic tick-up on surfer bound)
        assert max_70_100 <= 1.05 * b_70k["b_apex"]
        assert max_10k <= 1.05 * b_10k["drift_max"]
        assert max_1k <= 1.05 * b_0k["drift_max"]
        assert max(max_50_1000, max_1k) < 5e-3  # << 0.1 BBN limit!

    # 7c. Regime III-B: Late-Impact / BBN-Exposed (first impact during e+- kick)
    print("  -- 7c. Regime III-B (Late-Impact / BBN-Exposed, first impact during e+- kick) --")
    R_test_B = [0.0, 0.3, 0.6, 0.8, 0.9, 1.0]
    for beta, phi_i in [(1.0, 1.45), (1.5, 2.80), (1.88, 10.0)]:
        bvps, dns = [], []
        T1_val = 0.0
        for R in R_test_B:
            res = evolve_multibounce(sm_std, beta, phi_i, R_mode=R, T_end=1e-5)
            if R == 0.0:
                T1_val = res["T1"]
            bvps.append(res["b_vp_end"])
            dns.append(res["dNeff"])
        print(f"    beta={beta:4.2f}, phi_i={phi_i:5.2f}: T1={T1_val*1e3:.3f} MeV | "
              f"b*vp(10keV) in [{min(bvps):.4f}, {max(bvps):.4f}] | dNeff in [{min(dns):.4f}, {max(dns):.4f}]")
        assert min(bvps) < 1e-4 and max(bvps) > 0.15
        assert min(dns) < 1e-6 and max(dns) > 0.05

    elapsed = time.time() - t_start
    print("\n" + "=" * 84)
    print(f"ALL 7 VERIFICATION CHECKS PASSED! Total runtime: {elapsed:.2f}s")
    print("=" * 84)


if __name__ == "__main__":
    main()
