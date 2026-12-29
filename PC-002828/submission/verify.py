#!/usr/bin/env python3
"""
Verification suite for PC-002828:
Predictive radiation-era evolution for canonical runaway chameleons
V(phi) = M^4 exp[(M/phi)^n], phi > 0, n > 0, with matter metric exp(2*beta*phi/M_p) g_{mu nu}.

Dependencies: Python 3 standard library, numpy, scipy only.
Target runtime: < 60 seconds. Exits 0 if all physical and mathematical checks pass.
"""
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import interp1d
from scipy.optimize import brentq
from scipy.special import gammaln

T_START = time.time()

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
    inv_phi = 1.0 / phi
    A0 = 1.0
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


def solve_bounce_bb(phidot_M, n=2.0, M=M_FID, mode="renorm", k_IR=None, k_IR_factor=0.01,
                    k_max=None, mu_ren=M_FID, N_k=140):
    """Solve O(1)-rescaled exact Bloch-Bogoliubov coupled background + mode system."""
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
            log_m = np.log(max(V2, 1e-300))
            log_mu = 2.0 * np.log(mu_ren)
            Vcw = np.exp(min(2.0 * log_m - np.log(64.0 * np.pi**2), 680.0)) * max(log_m - log_mu - 1.5, 0.0)
            return (V - M**4 + 2.0 * Vcw) - 0.5 * pd**2
        x_ta_est = brentq(f_ta, 1e-4, 100.0)
        _, _, V2_e, V3_e, _ = V_derivs_safe(x_ta_est * M, n, M)
        k_est = max(0.5 * np.sqrt(0.2) * abs(V3_e), np.sqrt(V2_e))
    m_ta_est = np.sqrt(V2_e)

    if k_IR is None:
        k_IR = 0.02 * k_est if mode == "ebbh" else min(k_IR_factor * m_ta_est, 1e-4 * k_est)
    if k_max is None:
        k_max = 30.0 * k_est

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

    # Starting point x_start
    x_start = x_ta_est * 1.4
    while True:
        Vs, _, V2s, _, _ = V_derivs_safe(x_start * M, n, M)
        Vtot_s = (Vs - M**4) + (V2s**2 / (64.0 * np.pi**2)) * abs(np.log(max(V2s, 1e-300) / (mu_ren**2)) - 1.5)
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
    V_cw_i = ((V2_i**2 / (64.0 * np.pi**2)) * (np.log(max(V2_i, 1e-300) / (mu_ren**2)) - 1.5)) if mode == "renorm" else 0.0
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

    sol = solve_ivp(rhs, [0.0, s_max], y0, method="RK45",
                    events=[ev_exit, ev_ta], rtol=1e-7, atol=1e-9,
                    max_step=0.5 / (2.0 * q_arr[-1]))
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
    V_cw_f = ((V2_f**2 / (64.0 * np.pi**2)) * (np.log(max(V2_f, 1e-300) / (mu_ren**2)) - 1.5)) if mode == "renorm" else 0.0
    E_f = 0.5 * phidot_f**2 + (V_f - M**4) + V_cw_f + rho_prod_f

    return {
        "x_ta": x_ta, "m_ta": float(np.sqrt(V2_ta)), "k_pk": float(k_arr[np.argmax(rho_k_f)]),
        "kappa": float((pd**2) / (V2_ta**2)),
        "f_end": rho_prod_f / E0, "R": phidot_f / pd,
        "dE_rel": abs(E_f - E0) / E0,
        "eps_BR": float(0.5 * abs(V3_ta * dphi2_tot_ta / V1_ta)),
        "eps_H": float(0.5 * abs(V4_ta * dphi2_tot_ta / V2_ta)),
        "lam4_16pi2": float(V4_ta / (16.0 * np.pi**2)),
    }


# =============================================================================
# MODULE 4: Multi-Bounce Post-Impact Cosmological Evolution through BBN
# =============================================================================
def evolve_multibounce(model, beta, varphi_i, R_mode=0.0, seed=0, T_init=2000.0, T_end=1e-5, max_bounces=15000):
    rng = np.random.default_rng(seed)
    LNF, T_TAB, GS_TAB, SIG_TAB, RAT_TAB = model["lnf"], model["T"], model["gs"], model["Sig"], model["rat"]
    lnf_i = lnf_of_T(model, T_init)
    lnf_end = lnf_of_T(model, T_end)
    lnf_1MeV = lnf_of_T(model, 1e-3)
    lnf_005MeV = lnf_of_T(model, 5e-5)

    p_cur, vp_cur, vpp_cur, C_delta = 0.0, float(varphi_i), 0.0, 0.0
    bounces = []
    stuck = False
    has_bounced = False
    max_post_bvp_bbn = 0.0
    max_post_vpp_bbn = 0.0

    def get_R():
        if isinstance(R_mode, (int, float)):
            return float(R_mode)
        if R_mode == "random":
            return float(rng.uniform(0.0, 1.0))
        return float(rng.uniform(0.8, 1.0))

    def scan_seg(p_arr, vp_arr, vpp_arr):
        nonlocal max_post_bvp_bbn, max_post_vpp_bbn
        if not has_bounced:
            return
        lnf_arr = lnf_i + beta * (varphi_i - vp_arr) - p_arr
        m = (lnf_arr >= lnf_005MeV) & (lnf_arr <= lnf_1MeV)
        if np.any(m):
            max_post_bvp_bbn = max(max_post_bvp_bbn, float(np.max(beta * vp_arr[m])))
            max_post_vpp_bbn = max(max_post_vpp_bbn, float(np.max(np.abs(vpp_arr[m]))))

    for b_idx in range(max_bounces):
        lnf_cur = lnf_i + beta * (varphi_i - vp_cur) - p_cur
        if lnf_cur <= lnf_end:
            break
        if stuck:
            p_cur = lnf_i + beta * varphi_i - lnf_end
            vp_cur, vpp_cur = 0.0, 0.0
            break
        # Fast exact 2nd-order analytic hop map for rapid micro-bounces (dp_hop < 1e-3)
        if vp_cur == 0.0 and vpp_cur > 0.0:
            Sig0 = float(np.interp(lnf_cur, LNF, SIG_TAB))
            rat0 = float(np.interp(lnf_cur, LNF, RAT_TAB))
            Sig_e0 = Sig0 / (1.0 + C_delta * rat0)
            fac0 = max(1.0 - vpp_cur**2 / 6.0, 1e-12)
            g0 = 3.0 * beta * Sig_e0 * fac0
            a0 = (1.0 + 0.5 * Sig_e0) * fac0
            if g0 > 0.0 and (2.0 * vpp_cur / g0) < 1e-3 and beta * (0.5 * vpp_cur**2 / g0) < 1e-4 and vpp_cur < 0.2:
                dp_hop = 2.0 * vpp_cur / g0
                u = 0.5 * a0 * dp_hop
                dp_ex = dp_hop * (1.0 - u / 3.0)
                lnf1 = lnf_cur - dp_ex
                Sig1 = float(np.interp(lnf1, LNF, SIG_TAB))
                rat1 = float(np.interp(lnf1, LNF, RAT_TAB))
                g1 = 3.0 * beta * (Sig1 / (1.0 + C_delta * rat1))
                vpp_hit = -vpp_cur * np.sqrt(max(1.0 - (4.0 / 3.0) * u + (2.0 / 3.0) * ((g1 - g0) / max(g0, 1e-30)), 0.0))
                if lnf_005MeV <= lnf1 <= lnf_1MeV:
                    max_post_bvp_bbn = max(max_post_bvp_bbn, beta * (0.5 * vpp_cur**2 / g0))
                    max_post_vpp_bbn = max(max_post_vpp_bbn, abs(vpp_hit))
                R_cur = get_R()
                dr_d = (1.0 - R_cur * R_cur) * (vpp_hit**2 / 6.0) / max(1.0 - vpp_hit**2 / 6.0, 1e-12) * (1.0 + C_delta * rat1)
                C_delta += dr_d / rat1
                bounces.append((p_cur + dp_ex, float(np.interp(lnf1, LNF, T_TAB)), vpp_hit))
                p_cur += dp_ex
                vp_cur = 0.0
                vpp_cur = R_cur * abs(vpp_hit)
                if vpp_cur < 1e-7 or R_cur == 0.0:
                    stuck = True
                continue
        if vp_cur <= 1e-12 and vpp_cur <= 1e-12:
            stuck = True
            continue
        if vp_cur == 0.0 and vpp_cur > 0.0:
            Sig0 = float(np.interp(lnf_cur, LNF, SIG_TAB))
            rat0 = float(np.interp(lnf_cur, LNF, RAT_TAB))
            Sig_e0 = Sig0 / (1.0 + C_delta * rat0)
            acc0 = -((1.0 + 0.5 * Sig_e0) * vpp_cur + 3.0 * beta * Sig_e0) * max(1.0 - vpp_cur**2 / 6.0, 1e-12)
            dp_a = vpp_cur / max(abs(acc0), 1e-12)
            if dp_a < 1e-10:
                stuck = True
                continue
            dp0 = min(1e-6, 0.01 * dp_a)
            vp_cur = vpp_cur * dp0 + 0.5 * acc0 * dp0 * dp0
            vpp_cur += acc0 * dp0
            p_cur += dp0
            if vp_cur <= 0.0:
                stuck = True
                continue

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
        max_dt = 0.05 if b_idx == 0 else min(0.05, max(1e-5, 0.25 * max(abs(vpp_cur), 1e-4) / max(3.0 * beta * Sig0, 1e-3)))
        sol = solve_ivp(rhs, [p_cur, p_cur + 50.0 + beta * max(vp_cur, 0.0) + 30.0], [vp_cur, vpp_cur],
                        events=[ev_w, ev_e], rtol=1e-8, atol=1e-11, max_step=max_dt)
        scan_seg(sol.t, sol.y[0], sol.y[1])
        if len(sol.t_events[0]) > 0:
            has_bounced = True
            p_hit = float(sol.t_events[0][0])
            vpp_hit = float(sol.y_events[0][0][1])
            lnf_h = lnf_i + beta * varphi_i - p_hit
            rat_h = float(np.interp(lnf_h, LNF, RAT_TAB))
            R_cur = get_R()
            dr_d = (1.0 - R_cur * R_cur) * (vpp_hit**2 / 6.0) / max(1.0 - vpp_hit**2 / 6.0, 1e-12) * (1.0 + C_delta * rat_h)
            C_delta += dr_d / rat_h
            bounces.append((p_hit, float(np.interp(lnf_h, LNF, T_TAB)), vpp_hit))
            p_cur, vp_cur, vpp_cur = p_hit, 0.0, R_cur * abs(vpp_hit)
            if vpp_cur < 1e-7 or R_cur == 0.0:
                stuck = True
        else:
            p_cur, vp_cur, vpp_cur = float(sol.t[-1]), float(sol.y[0, -1]), float(sol.y[1, -1])
            break

    gs_e = float(np.interp(lnf_end, LNF, GS_TAB))
    rat_e = float(np.interp(lnf_end, LNF, RAT_TAB))
    dNeff = (gs_e / (1.75 * (4.0 / 11.0)**(4.0 / 3.0))) * (C_delta * rat_e)
    return {
        "N_b": len(bounces),
        "T1": bounces[0][1] if bounces else 0.0,
        "vpp1": bounces[0][2] if bounces else 0.0,
        "b_vp_end": beta * vp_cur,
        "max_post_bvp_bbn": max(max_post_bvp_bbn, beta * vp_cur),
        "max_post_vpp_bbn": max_post_vpp_bbn,
        "dNeff": dNeff,
    }


# =============================================================================
# MODULE 5: Positive-Definite Multi-Mode IR-Identical UV Wall Counterexample
# =============================================================================
def run_posdef_uv_wall(g_uv, v0=10.0, N_uv=8):
    """
    Strictly non-negative 2-sector UV wall:
      V_UV(phi, chi) = V_w(phi) + (1/2) sum_a (m_a chi_a + g_uv S(phi))^2 >= 0,
    where V_w(phi) = exp(1/(phi^2 + eps^2)) - 1 and S(phi) = exp(-(phi/0.9)^6) sqrt(V_w).
    At phi = 4 M, S(4) = exp(-7680) == 0 (IR indistinguishable from canonical V).
    """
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
    print("=" * 78)
    print("PC-002828 VERIFICATION SUITE: CANONICAL RUNAWAY CHAMELEON IN RADIATION ERA")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # CHECK 1: Standard Model Kicks, Surfing Thresholds & Thermalization State
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Standard Model Kick Function, Surfing Thresholds & Initial State")
    sm_std = build_sm_model(False, False)
    sm_qcd = build_sm_model(True, False)
    T_scan = np.geomspace(1e-5, 2000.0, 15000)
    gs_s, _, Sig_s = sm_std["fn"](T_scan)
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

    # Thermalization rate check at T = 172 GeV (top Yukawa + QCD trace anomaly)
    H_172 = np.sqrt(np.pi**2 * 101.0 / 90.0) * (172.0**2) / M_PL
    al_s = 0.108
    coeff_172 = (al_s / (4.0 * np.pi)) * (172.0**2 / M_PL**2) * 172.0 + (al_s**3 / (16.0 * np.pi**2)) * (172.0**3 / M_PL**2)
    beta_th_min = np.sqrt(H_172 / coeff_172)
    print(f"  SM thermalization bound (T=172 GeV): Gamma_th/H < 1 for beta < {beta_th_min:.2e} "
          f"(at beta=10: {(10.0/beta_th_min)**2:.2e})")
    assert beta_th_min > 1e9

    # Lattice QCD crossover sensitivity
    S_qcd_pk = float(np.max(sm_qcd["Sig"][(sm_qcd["T"] > 0.08) & (sm_qcd["T"] < 0.5)]))
    b_qcd_surf = np.sqrt((2.0 / S_qcd_pk + 1.0) / 6.0)
    print(f"  Lattice-QCD crossover (+0.25 at 200 MeV): beta_surf(QCD) drops to {b_qcd_surf:.2f}")
    assert b_qcd_surf < 1.3

    # -------------------------------------------------------------------------
    # CHECK 2: Bernstein Complete-Monotonicity No-Go Theorems
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Exact Bernstein Complete-Monotonicity Theorems for V = M^4 exp[(M/phi)^n]")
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

    # -------------------------------------------------------------------------
    # CHECK 3: Field-Dependent EFT Cutoff Hierarchy & Cutoff Contours
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Field-Dependent EFT Cutoffs Lambda_V(phi), M_p/beta, M_p")
    for n in [1.0, 2.0, 4.0, 10.0]:
        x_8pi = brentq(lambda x: log_Vr_abs(x, n, M=1.0, r_max=4)[4] - np.log(8.0 * np.pi), 1e-2, 100.0)
        x_16pi2 = brentq(lambda x: log_Vr_abs(x, n, M=1.0, r_max=4)[4] - np.log(16.0 * np.pi**2), 1e-2, 100.0)
        pd_crit = np.sqrt(2.0 * (np.exp(x_16pi2**(-n)) - 1.0))
        lm_hi, _, lEu_hi, _ = compute_unitarity_cutoffs(10.0, n, M=M_FID, r_max=100)
        lm_lo, _, lEu_lo, _ = compute_unitarity_cutoffs(0.5, n, M=M_FID, r_max=100)
        log10_hi = (lEu_hi - lm_hi) / np.log(10.0)
        log10_lo = (lEu_lo - lm_lo) / np.log(10.0)
        # Critical beta for k_peak = M_p/beta and k_peak = M_p at phi_i = 1.0 M_p
        b_mat = brentq(lambda b: np.log(max(k_peak_analytic(evolve_pre_bounce(sm_std, b, 1.0)["phidot1"], n, M_FID), 1e-30) / (M_PL / b)),
                       2.5, 5.0, xtol=2e-3)
        b_pl = brentq(lambda b: np.log(max(k_peak_analytic(evolve_pre_bounce(sm_std, b, 1.0)["phidot1"], n, M_FID), 1e-30) / M_PL),
                      2.5, 6.0, xtol=2e-3)
        print(f"  n={n:4.1f}: x_sc(8pi)={x_8pi:.4f}, x_sc(16pi^2)={x_16pi2:.4f}, |phidot|_crit/M^2={pd_crit:.4f} | "
              f"log10(Lam_u/m)@10M={log10_hi:+5.1f}, @0.5M={log10_lo:+7.1f} | "
              f"beta(k=M_p/b)={b_mat:.3f}, beta(k=M_p)={b_pl:.3f}")
        assert log10_hi > 3.0 and log10_lo < -2.0 and b_mat < b_pl

    # -------------------------------------------------------------------------
    # CHECK 4: Coupled Bloch-Bogoliubov Backreaction (EBBH vs Fixed-mu Renorm)
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Coupled Bloch-Bogoliubov Solver: EBBH Benchmarks vs Fixed-mu Renormalization")
    # 4a. EBBH benchmarks (n=2, M=1e-3 eV)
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
    assert r_eb1["f_end"] > r_eb2["f_end"] + 0.2  # strong k_IR dependence in EBBH
    assert r_eb1["dE_rel"] < 1e-9 and r_eb3["dE_rel"] < 1e-8

    # 4b. Fixed-mu adiabatic renormalization: k_IR independence + kappa_ren = ln(k_pk/mu)/(16*pi^2)
    ren_fends = []
    for fac in [1e-1, 1e-2, 1e-3]:
        rr = solve_bounce_bb(-100.0, n=2.0, M=M_FID, mode="renorm", k_IR_factor=fac, mu_ren=M_FID, N_k=140)
        ren_fends.append(rr["f_end"])
        k_pred = np.log(rr["k_pk"] / M_FID) / (16.0 * np.pi**2)
        print(f"  Renorm (-100, kIR/m={fac:.0e}): x_ta={rr['x_ta']:.6f}, k_pk={rr['k_pk']:.3e}, "
              f"kappa={rr['kappa']:.4f} (pred {k_pred:.4f}), f_end={rr['f_end']:.5f}, R={rr['R']:.5f}, "
              f"dE/E={rr['dE_rel']:.1e}, eps_BR={rr['eps_BR']:.2e}, eps_H={rr['eps_H']:.2e}")
        assert abs(rr["kappa"] - k_pred) / k_pred < 0.02
        assert rr["eps_H"] > rr["eps_BR"] > 1e30
        assert rr["dE_rel"] < 1e-9
    assert max(ren_fends) - min(ren_fends) < 1e-4  # k_IR-independent!

    # Check n=1 and n=4 under fixed-mu renormalization
    for n_chk in [1.0, 4.0]:
        rr = solve_bounce_bb(-100.0, n=n_chk, M=M_FID, mode="renorm", k_IR_factor=1e-2, mu_ren=M_FID, N_k=140)
        k_pred = np.log(rr["k_pk"] / M_FID) / (16.0 * np.pi**2)
        print(f"  Renorm (n={n_chk:.0f}, -100)  : x_ta={rr['x_ta']:.5f}, k_pk={rr['k_pk']:.3e}, "
              f"kappa={rr['kappa']:.4f} (pred {k_pred:.4f}), f_end={rr['f_end']:.5f}, R={rr['R']:.5f}, eps_H={rr['eps_H']:.2e}")
        assert abs(rr["kappa"] - k_pred) / k_pred < 0.02 and rr["eps_H"] > rr["eps_BR"] > 1e30

    # -------------------------------------------------------------------------
    # CHECK 5: Soft-to-Hard Transition (Regime II is Empty)
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Soft-Impact Controlled Regime I -> Hard-Impact Breakdown (n=2, M=10^-3 eV)")
    soft_res = {}
    for ratio in [0.1, 0.5, 1.0, 2.0, 5.0]:
        r = solve_bounce_bb(-ratio * (M_FID**2), n=2.0, M=M_FID, mode="renorm", k_IR_factor=1e-2, mu_ren=1e-14, N_k=100)
        soft_res[ratio] = r
        print(f"  |phidot|/M^2={ratio:4.1f}: x_ta={r['x_ta']:7.4f}, lam4/(16pi^2)={r['lam4_16pi2']:.3e}, "
              f"eps_BR={r['eps_BR']:.3e}, eps_H={r['eps_H']:.3e}, f_end={r['f_end']:.3e}, R={r['R']:.6f}")
    assert soft_res[0.5]["lam4_16pi2"] < 0.01 and soft_res[0.5]["f_end"] < 1e-5
    assert soft_res[1.0]["f_end"] < 0.005 and soft_res[1.0]["eps_H"] < 1.0
    assert soft_res[2.0]["lam4_16pi2"] > 1.0 and soft_res[2.0]["eps_BR"] > 1.0 and soft_res[2.0]["eps_H"] > 1.0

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
    # CHECK 7: Multi-Bounce Post-Impact Cosmological Evolution to BBN
    # -------------------------------------------------------------------------
    print("\n[CHECK 7] Full Post-Bounce Cosmological Evolution to BBN (Regime III-A vs III-B)")
    # 7a. Regime III-A: Early-Impact / Hubble-Pinned (EW surfers beta=3.5, 5.0, 10.0)
    print("  -- Regime III-A (Early-Impact / Hubble-Pinned, phi_i = 5.0 M_p) --")
    R_test_A = [0.0, 0.4, 0.8, 0.95, 1.0, "random", "high_random"]
    for beta in [3.5, 5.0, 10.0]:
        max_bvp, max_vpp, max_dn = 0.0, 0.0, 0.0
        r0 = evolve_multibounce(sm_std, beta, 5.0, R_mode=0.0)
        for idx_r, Rm in enumerate(R_test_A):
            res = evolve_multibounce(sm_std, beta, 5.0, R_mode=Rm, seed=idx_r + 1)
            max_bvp = max(max_bvp, res["max_post_bvp_bbn"])
            max_vpp = max(max_vpp, res["max_post_vpp_bbn"])
            max_dn = max(max_dn, res["dNeff"])
        T1 = r0["T1"]
        gs1, gS1, _ = sm_std["fn"](T1)
        gs01, gS01, _ = sm_std["fn"](1e-4)
        env_bvp = np.sqrt(2.0) * beta * abs(r0["vpp1"]) * np.sqrt(4e-5 / T1) * (3.909 / float(gS1[0]))**(1.0 / 6.0)
        e1_frac = (r0["vpp1"]**2 / 6.0) / (1.0 - r0["vpp1"]**2 / 6.0)
        f_heavy_max = 0.05 / (e1_frac * (T1 / 1e-4) * (float(gs1[0]) / float(gs01[0])) * (float(gS01[0]) / float(gS1[0])))
        print(f"  beta={beta:4.1f}: T1={T1:5.1f} GeV | max_post b*vp(BBN)={max_bvp:.5f} <= env {env_bvp:.5f} (<<0.1) | "
              f"max |vp'|={max_vpp:.5f} | max dNeff={max_dn:.5f} | f_heavy_max={f_heavy_max:.2e}")
        assert max_bvp < 1.2 * env_bvp and max_bvp < 2e-3 and max_dn < 0.05 and f_heavy_max < 1e-5

    # 7b. Regime III-B: Late-Impact / BBN-Exposed (first impact during e+- kick)
    print("  -- Regime III-B (Late-Impact / BBN-Exposed, first impact during e+- kick) --")
    R_test_B = [0.0, 0.3, 0.6, 0.8, 0.9, 1.0]
    for beta, phi_i in [(1.0, 1.45), (1.5, 2.80), (1.88, 10.0)]:
        bvps, dns = [], []
        T1_val = 0.0
        for R in R_test_B:
            res = evolve_multibounce(sm_std, beta, phi_i, R_mode=R)
            if R == 0.0:
                T1_val = res["T1"]
            bvps.append(res["b_vp_end"])
            dns.append(res["dNeff"])
        print(f"  beta={beta:4.2f}, phi_i={phi_i:5.2f}: T1={T1_val*1e3:.3f} MeV | "
              f"b*vp_end in [{min(bvps):.4f}, {max(bvps):.4f}] | dNeff in [{min(dns):.4f}, {max(dns):.4f}]")
        assert min(bvps) < 1e-4 and max(bvps) > 0.15  # crosses BBN bound 0.1!
        assert min(dns) < 1e-6 and max(dns) > 0.05

    elapsed = time.time() - T_START
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION CHECKS PASSED! Total runtime: {elapsed:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
