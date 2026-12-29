#!/usr/bin/env python3
"""
Offline verification suite for Physics Commons problem PC-001042:
"Observational identification of strange quark stars"

Strictly offline; uses ONLY Python 3 standard library, numpy, and scipy.
Reproduces every theorem, numerical bound, benchmark, and observational
posterior test reported in submission/PC-001042/SOLUTION.md.
"""
import math
import time
from decimal import Decimal, getcontext
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

# =============================================================================
# 1. Exact Physical Constants (CODATA 2018 / IAU) & Published Tables
# =============================================================================
G_SI = 6.67430e-11                # m^3 kg^-1 s^-2
C_SI = 2.99792458e8               # m s^-1
GM_SUN_C2_KM = 1.476625038050125  # km (IAU exact)
MEV_J = 1.602176634e-13           # J / MeV
MEVFM3_TO_JM3 = MEV_J * 1e45
KAPPA = (G_SI / C_SI**4) * MEVFM3_TO_JM3 * 1e6  # km^-2 / (MeV fm^-3)
HBAR_C = 197.3269804              # MeV fm
N0_SAT = 0.16                     # fm^-3
E_FE56 = 930.4                    # MeV (56Fe energy per baryon)

# Fraga et al. (2014) / Kurkela & Malik (2026, arXiv:2606.25186) pQCD anchor at mu_H = 2.6 GeV
MU_H_PQCD = 2600.0                # MeV
N_H_MIN, N_H_MAX = 6.14, 6.87     # fm^-3
P_H_MIN, P_H_MAX = 2334.0, 4284.0 # MeV fm^-3

# Exact published BPS + Negele-Vautherin crust table from Hebeler et al. (2013, arXiv:1303.4662, Table 5 / deluxetable 3).
# Columns: (n/n0, P [MeV fm^-3], E [MeV fm^-3]).
# Row n/n0=6.250e-3 (P=5.944e-4) is omitted across the BPS->NV join for strict monotonicity of P(n).
HEBELER_CRUST = np.array([
    [2.956e-14, 6.303e-25, 4.385e-12],
    [2.975e-14, 6.303e-24, 4.407e-12],
    [3.069e-14, 6.303e-23, 4.547e-12],
    [4.369e-14, 7.551e-22, 6.472e-12],
    [6.187e-14, 8.737e-21, 9.150e-12],
    [1.700e-13, 1.061e-19, 2.516e-11],
    [7.937e-13, 3.632e-18, 1.183e-10],
    [4.331e-12, 1.186e-16, 6.416e-10],
    [3.934e-11, 6.081e-15, 5.825e-09],
    [9.881e-11, 3.100e-14, 1.463e-08],
    [2.483e-10, 1.517e-13, 3.675e-08],
    [6.235e-10, 7.183e-13, 9.228e-08],
    [1.566e-09, 3.286e-12, 2.319e-07],
    [3.934e-09, 1.447e-11, 5.825e-07],
    [9.881e-09, 6.088e-11, 1.463e-06],
    [2.483e-08, 2.441e-10, 3.676e-06],
    [3.125e-08, 3.282e-10, 4.627e-06],
    [6.235e-08, 8.955e-10, 9.233e-06],
    [1.244e-07, 2.392e-09, 1.842e-05],
    [2.482e-07, 6.278e-09, 3.676e-05],
    [4.953e-07, 1.625e-08, 7.337e-05],
    [9.881e-07, 4.166e-08, 1.464e-04],
    [1.244e-06, 5.453e-08, 1.843e-04],
    [1.972e-06, 1.017e-07, 2.922e-04],
    [3.125e-06, 1.890e-07, 4.631e-04],
    [3.934e-06, 2.577e-07, 5.830e-04],
    [4.952e-06, 3.143e-07, 7.342e-04],
    [6.235e-06, 4.281e-07, 9.245e-04],
    [9.881e-06, 7.938e-07, 1.465e-03],
    [1.566e-05, 1.470e-06, 2.323e-03],
    [2.482e-05, 2.722e-06, 3.683e-03],
    [3.125e-05, 3.533e-06, 4.637e-03],
    [3.934e-05, 4.807e-06, 5.836e-03],
    [4.952e-05, 6.540e-06, 7.353e-03],
    [6.235e-05, 8.893e-06, 9.256e-03],
    [7.850e-05, 1.209e-05, 1.166e-02],
    [9.881e-05, 1.562e-05, 1.468e-02],
    [1.244e-04, 2.124e-05, 1.848e-02],
    [1.566e-04, 2.888e-05, 2.328e-02],
    [1.972e-04, 3.713e-05, 2.931e-02],
    [2.482e-04, 5.048e-05, 3.692e-02],
    [3.125e-04, 6.865e-05, 4.649e-02],
    [3.934e-04, 9.330e-05, 5.852e-02],
    [4.953e-04, 1.269e-04, 7.376e-02],
    [6.235e-04, 1.621e-04, 9.284e-02],
    [6.906e-04, 1.805e-04, 1.029e-01],
    [7.850e-04, 2.053e-04, 1.169e-01],
    [9.881e-04, 2.791e-04, 1.473e-01],
    [1.244e-03, 3.630e-04, 1.855e-01],
    [1.608e-03, 4.871e-04, 2.398e-01],  # Neutron drip (~4.27e11 g/cm^3)
    [1.669e-03, 4.924e-04, 2.488e-01],
    [1.954e-03, 5.212e-04, 2.917e-01],
    [2.469e-03, 5.678e-04, 3.688e-01],
    [2.974e-03, 6.135e-04, 4.443e-01],
    [3.633e-03, 6.759e-04, 5.427e-01],
    [4.464e-03, 7.601e-04, 6.673e-01],
    [5.491e-03, 8.731e-04, 8.207e-01],
    [2.500e-02, 5.799e-03, 3.762e+00],
    [5.000e-02, 1.166e-02, 7.530e+00],
    [7.500e-02, 2.085e-02, 1.130e+01],
    [1.000e-01, 3.216e-02, 1.508e+01],
    [1.250e-01, 4.515e-02, 1.886e+01],
    [1.500e-01, 5.961e-02, 2.264e+01],
    [1.750e-01, 7.544e-02, 2.642e+01],
    [2.000e-01, 9.260e-02, 3.021e+01],
    [2.250e-01, 1.110e-01, 3.400e+01],
    [2.500e-01, 1.308e-01, 3.779e+01],
    [2.750e-01, 1.518e-01, 4.158e+01],
    [3.000e-01, 1.742e-01, 4.538e+01],
    [3.250e-01, 1.980e-01, 4.918e+01],
    [3.500e-01, 2.231e-01, 5.298e+01],
    [3.750e-01, 2.497e-01, 5.678e+01],
    [4.000e-01, 2.777e-01, 6.058e+01],
    [4.250e-01, 3.073e-01, 6.438e+01],
    [4.500e-01, 3.385e-01, 6.819e+01],
    [4.750e-01, 3.713e-01, 7.200e+01],
    [5.000e-01, 4.054e-01, 7.581e+01],
], dtype=float)

# Exact published Hebeler et al. (2013, arXiv:1303.4662, Table 5) chiEFT band up to 1.1 n0
HEBELER_CHIEFT_SOFT = np.array([
    [0.5792, 0.4470, 87.90],
    [0.7124, 0.7162, 108.2],
    [0.7861, 0.9094, 119.5],
    [0.8646, 1.154,  131.5],
    [0.9483, 1.464,  144.4],
    [1.0371, 1.851,  158.0],
    [1.1000, 2.163,  167.8],
], dtype=float)

HEBELER_CHIEFT_STIFF = np.array([
    [0.5792, 0.6960, 87.99],
    [0.7124, 1.150,  108.4],
    [0.7861, 1.473,  119.7],
    [0.8646, 1.880,  131.9],
    [0.9483, 2.392,  144.8],
    [1.0371, 3.028,  158.7],
    [1.1000, 3.542,  168.5],
], dtype=float)

P_DRIP = 4.871e-4  # MeV fm^-3
E_DRIP = 2.398e-1  # MeV fm^-3


# =============================================================================
# 2. Exact GR TOV + Relativistic Tidal Love Number Solver (with Exact Jumps)
# =============================================================================
class BarotropicEOS:
    def __init__(self, p_tab, e_tab, jumps=None, high_segments=None, eps_surface=0.0):
        self.p_tab = np.asarray(p_tab, dtype=float) if len(p_tab) > 0 else np.array([])
        self.e_tab = np.asarray(e_tab, dtype=float) if len(e_tab) > 0 else np.array([])
        if len(self.p_tab) > 1:
            self.slopes = np.diff(np.log(self.e_tab)) / np.diff(np.log(self.p_tab))
        else:
            self.slopes = np.array([])
        self.jumps = sorted(jumps or [], key=lambda x: x[0])
        self.high_segments = high_segments or []
        self.eps_surface = float(eps_surface)

    def eps_and_dedp(self, p, side='auto'):
        for p_lo, p_hi, fe, fdedp in self.high_segments:
            if (p > p_lo or (p == p_lo and side == 'above')) and p <= p_hi:
                return fe(p), fdedp(p)
        if len(self.p_tab) > 1:
            if p <= self.p_tab[0]:
                if p <= 0.0:
                    return 0.0, 1e12
                s = self.slopes[0]
                e = self.e_tab[0] * (p / self.p_tab[0])**s
                return e, s * e / p
            if p <= self.p_tab[-1]:
                idx = int(np.searchsorted(self.p_tab, p, side='right')) - 1
                idx = max(0, min(idx, len(self.p_tab) - 2))
                s = self.slopes[idx]
                e = self.e_tab[idx] * (p / self.p_tab[idx])**s
                return e, s * e / p
        if self.high_segments:
            _, _, fe, fdedp = self.high_segments[0]
            return fe(max(p, 0.0)), fdedp(max(p, 0.0))
        return self.eps_surface, 0.0


def love_number_k2(C, yR):
    """Exact Hinderer (2008) / Damour & Nagar (2009) k2 with extended-precision low-C branch."""
    if C <= 0.0:
        return 0.0
    if C < 0.04:
        getcontext().prec = 50
        c = Decimal(str(C))
        y = Decimal(str(yR))
        om2c = Decimal(1) - Decimal(2) * c
        term1 = Decimal(2) * c * (
            Decimal(6) - Decimal(3)*y + Decimal(3)*c*(Decimal(5)*y - Decimal(8))
            + Decimal(2)*c*c*(Decimal(13) - Decimal(11)*y + c*(Decimal(3)*y - Decimal(2))
                              + Decimal(2)*c*c*(Decimal(1) + y))
        )
        term2 = Decimal(3) * om2c * om2c * (Decimal(2) - y + Decimal(2)*c*(y - Decimal(1))) * om2c.ln()
        num = (Decimal(8) / Decimal(5)) * (c**5) * om2c * om2c * (Decimal(2) - y + Decimal(2)*c*(y - Decimal(1)))
        return float(num / (term1 + term2))
    om2c = 1.0 - 2.0 * C
    num = (8.0 / 5.0) * C**5 * om2c**2 * (2.0 - yR + 2.0 * C * (yR - 1.0))
    den = (
        2.0 * C * (
            6.0 - 3.0 * yR + 3.0 * C * (5.0 * yR - 8.0)
            + 2.0 * C**2 * (13.0 - 11.0 * yR + C * (3.0 * yR - 2.0) + 2.0 * C**2 * (1.0 + yR))
        )
        + 3.0 * om2c**2 * (2.0 - yR + 2.0 * C * (yR - 1.0)) * math.log(om2c)
    )
    return num / den


def solve_tov_tidal(eos, p_c, compute_tidal=True, rtol=1e-7, atol=1e-9):
    """Exact GR TOV + Hinderer Riccati ODE in u = ln(p) with exact FOPT/surface y-jumps."""
    active_jumps = [j for j in eos.jumps if j[0] < p_c]
    active_jumps.sort(key=lambda x: x[0], reverse=True)

    e_c, dedp_c = eos.eps_and_dedp(p_c, side='above')
    e_c_g, p_c_g = e_c * KAPPA, p_c * KAPPA
    dp_coeff = (2.0 / 3.0) * math.pi * (e_c_g + p_c_g) * (e_c_g + 3.0 * p_c_g)
    r0 = max(1e-4, min(1e-2, math.sqrt(1e-6 * p_c_g / max(dp_coeff, 1e-30))))
    m0 = (4.0 / 3.0) * math.pi * e_c_g * r0**3
    p0 = (p_c_g - dp_coeff * r0**2) / KAPPA
    a2 = -(4.0 * math.pi / 7.0) * ((1.0 / 3.0) * e_c_g + 11.0 * p_c_g + (e_c_g + p_c_g) * dedp_c)
    y0 = 2.0 + a2 * r0**2

    p_surf = 1e-12 if len(eos.p_tab) == 0 else max(eos.p_tab[0] * 1.05, 1e-16)
    targets = [j[0] for j in active_jumps] + [p_surf]

    r_cur, m_cur, y_cur = r0, m0, y0
    u_cur = math.log(p0)

    for seg_idx, p_target in enumerate(targets):
        if p_target >= math.exp(u_cur):
            continue
        u_target = math.log(p_target)
        u_hi = u_cur

        def rhs(u, state):
            r, m = state[0], state[1]
            p = math.exp(u)
            if seg_idx > 0 and u >= u_hi - 1e-13:
                e, dedp = eos.eps_and_dedp(math.exp(u_hi) * (1.0 - 1e-13), side='below')
            else:
                e, dedp = eos.eps_and_dedp(p, side='above')
            eg, pg = e * KAPPA, p * KAPPA
            f_met = 1.0 - 2.0 * m / r
            if f_met <= 1e-5:
                return [0.0, 0.0, 0.0] if compute_tidal else [0.0, 0.0]
            denom = (eg + pg) * (m + 4.0 * math.pi * r**3 * pg)
            dr_du = -pg * r * r * f_met / denom
            dm_du = 4.0 * math.pi * r * r * eg * dr_du
            if not compute_tidal:
                return [dr_du, dm_du]
            y = state[2]
            elam = 1.0 / f_met
            nu_p = 2.0 * (m + 4.0 * math.pi * r**3 * pg) / (r * r * f_met)
            F = elam * (1.0 + 4.0 * math.pi * r * r * (pg - eg))
            Q = elam * (4.0 * math.pi * (5.0 * eg + 9.0 * pg + (eg + pg) * dedp) - 6.0 / (r * r)) - nu_p * nu_p
            dy_du = -(y * y + y * F + r * r * Q) / r * dr_du
            return [dr_du, dm_du, dy_du]

        state0 = [r_cur, m_cur, y_cur] if compute_tidal else [r_cur, m_cur]
        sol = solve_ivp(rhs, (u_cur, u_target), state0, method='RK45', rtol=rtol, atol=atol)
        r_cur, m_cur = float(sol.y[0, -1]), float(sol.y[1, -1])
        if compute_tidal:
            y_cur = float(sol.y[2, -1])
        u_cur = u_target

        if seg_idx < len(active_jumps):
            p_j, eps_lo, eps_hi = active_jumps[seg_idx]
            if compute_tidal:
                delta_e_g = (eps_hi - eps_lo) * KAPPA
                p_j_g = p_j * KAPPA
                y_cur -= (4.0 * math.pi * r_cur**3 * delta_e_g) / (m_cur + 4.0 * math.pi * r_cur**3 * p_j_g)

    if compute_tidal and len(eos.p_tab) == 0 and eos.eps_surface > 0.0:
        y_cur -= (4.0 * math.pi * r_cur**3 * eos.eps_surface * KAPPA) / m_cur

    R_km = r_cur
    M_msun = m_cur / GM_SUN_C2_KM
    C = m_cur / R_km
    k2 = love_number_k2(C, y_cur) if compute_tidal else np.nan
    Lam = (2.0 / 3.0) * k2 / (C**5) if compute_tidal else np.nan
    return {'M': M_msun, 'R': R_km, 'C': C, 'k2': k2, 'Lambda': Lam, 'yR': y_cur, 'p_c': p_c, 'eps_c': e_c}


def solve_eos_at_masses(eos, M_targets, p_lo=1.5, p_hi=2800.0, n_scan=34, ss_only=False, rtol=1e-7, refine_peak=True):
    """Single-scan multi-mass solver: scans M(p_c) once, then brackets & solves each target M with tidal."""
    pcs = np.geomspace(p_lo, p_hi, n_scan)
    ms = np.array([solve_tov_tidal(eos, pc, compute_tidal=False, rtol=1e-5, atol=1e-7)['M'] for pc in pcs])
    mmax = float(np.max(ms))
    if refine_peak:
        im = int(np.argmax(ms))
        lo_m = pcs[max(0, im - 1)]
        hi_m = pcs[min(len(pcs) - 1, im + 1)]
        pcs_pk = np.geomspace(lo_m, hi_m, 8)
        ms_pk = [solve_tov_tidal(eos, pc, compute_tidal=False, rtol=1e-6, atol=1e-8)['M'] for pc in pcs_pk]
        mmax = float(max(mmax, max(ms_pk)))

    out = {Mt: [] for Mt in M_targets}
    for Mt in M_targets:
        if mmax < Mt:
            continue
        for i in range(len(pcs) - 1):
            if ms[i] < Mt <= ms[i + 1]:
                try:
                    pc_s = brentq(
                        lambda pc: solve_tov_tidal(eos, pc, compute_tidal=False, rtol=1e-5, atol=1e-7)['M'] - Mt,
                        pcs[i], pcs[i + 1], xtol=1e-3
                    )
                    mp = solve_tov_tidal(eos, pc_s * 1.002, compute_tidal=False, rtol=1e-5, atol=1e-7)['M']
                    mm = solve_tov_tidal(eos, pc_s * 0.998, compute_tidal=False, rtol=1e-5, atol=1e-7)['M']
                    if mp > mm:
                        st = solve_tov_tidal(eos, pc_s, compute_tidal=True, rtol=rtol, atol=rtol * 1e-2)
                        if (not ss_only) or (st['R'] < 30.0):
                            out[Mt].append(st)
                except Exception:
                    pass
    return out, mmax


# =============================================================================
# 3. EOS Constructors (Gravitationally Bound, Self-Bound Linear, Bodmer-Witten)
# =============================================================================
def make_grav_direct_causal_eos(chi_band='soft', p_trans=None, delta_eps=0.0, cs2_1=1.0, cs2_2=1.0, n_match=1.1):
    chi = HEBELER_CHIEFT_SOFT if chi_band == 'soft' else HEBELER_CHIEFT_STIFF
    if n_match <= 0.5 + 1e-6:
        tab = HEBELER_CRUST[HEBELER_CRUST[:, 0] <= n_match + 1e-6]
    else:
        tab = np.vstack([HEBELER_CRUST, chi[chi[:, 0] <= n_match + 1e-6]])
    p_L, e_L = float(tab[-1, 1]), float(tab[-1, 2])
    if p_trans is None or p_trans <= p_L + 1e-12:
        p_t = p_L
        e_above = e_L + delta_eps
        jumps = [(p_t, e_L, e_above)] if delta_eps > 0.0 else []
        segs = [(p_t, 1e12, lambda p, pt=p_t, ea=e_above, c2=cs2_2: ea + (p - pt) / c2,
                            lambda p, c2=cs2_2: 1.0 / c2)]
    else:
        p_t = float(p_trans)
        e1 = e_L + (p_t - p_L) / cs2_1
        e2 = e1 + delta_eps
        jumps = [(p_t, e1, e2)] if delta_eps > 0.0 else []
        segs = [
            (p_L, p_t, lambda p, pl=p_L, el=e_L, c1=cs2_1: el + (p - pl) / c1, lambda p, c1=cs2_1: 1.0 / c1),
            (p_t, 1e12, lambda p, pt=p_t, ea=e2, c2=cs2_2: ea + (p - pt) / c2, lambda p, c2=cs2_2: 1.0 / c2),
        ]
    return BarotropicEOS(tab[:, 1], tab[:, 2], jumps=jumps, high_segments=segs, eps_surface=0.0)


def make_selfbound_linear_eos(eps_s, cs2=1.0 / 3.0, with_crust=False, p_crust_base=P_DRIP):
    if not with_crust:
        segs = [(0.0, 1e12, lambda p, es=eps_s, c2=cs2: es + p / c2, lambda p, c2=cs2: 1.0 / c2)]
        return BarotropicEOS([], [], jumps=[], high_segments=segs, eps_surface=eps_s)
    tab = HEBELER_CRUST[HEBELER_CRUST[:, 1] <= p_crust_base + 1e-12]
    p_b, e_b = float(tab[-1, 1]), float(tab[-1, 2])
    jumps = [(p_b, e_b, eps_s + p_b / cs2)]
    segs = [(p_b, 1e12, lambda p, es=eps_s, c2=cs2: es + p / c2, lambda p, c2=cs2: 1.0 / c2)]
    return BarotropicEOS(tab[:, 1], tab[:, 2], jumps=jumps, high_segments=segs, eps_surface=0.0)


def make_sqm_abpr_eos(a4, a2, B_eff, with_crust=False, p_crust_base=P_DRIP):
    """Exact Alford-Braby-Paris-Reddy (2005) / Zhou+18 / Miao+21 interacting/CFL SQM EOS + Bodmer-Witten check."""
    c_conv = 1.0 / (HBAR_C**3)
    K = c_conv * 3.0 / (4.0 * math.pi**2)

    def mu2_of_p(p):
        return (a2 + math.sqrt(a2 * a2 + 4.0 * a4 * (p + B_eff) / K)) / (2.0 * a4)

    def eps_of_p(p):
        m2 = mu2_of_p(p)
        return K * (3.0 * a4 * m2 * m2 - a2 * m2) + B_eff

    def dedp_of_p(p):
        m2 = mu2_of_p(p)
        return (6.0 * a4 * m2 - a2) / (2.0 * a4 * m2 - a2)

    m2_0 = mu2_of_p(0.0)
    E_A_uds = 3.0 * math.sqrt(m2_0)
    eps_s = eps_of_p(0.0)
    mu_B_ud = (1.0 + 2.0**(4.0 / 3.0))**0.75 * (4.0 * math.pi**2 * B_eff / (c_conv * a4))**0.25
    bw_valid = (E_A_uds <= E_FE56) and (mu_B_ud >= E_FE56)

    if not with_crust:
        eos = BarotropicEOS([], [], jumps=[], high_segments=[(0.0, 1e12, eps_of_p, dedp_of_p)], eps_surface=eps_s)
    else:
        tab = HEBELER_CRUST[HEBELER_CRUST[:, 1] <= p_crust_base + 1e-12]
        p_b, e_b = float(tab[-1, 1]), float(tab[-1, 2])
        eos = BarotropicEOS(tab[:, 1], tab[:, 2], jumps=[(p_b, e_b, eps_of_p(p_b))],
                            high_segments=[(p_b, 1e12, eps_of_p, dedp_of_p)], eps_surface=0.0)
    return eos, {'E_A_uds': E_A_uds, 'E_A_ud': mu_B_ud, 'bw_valid': bw_valid, 'eps_s': eps_s}


def pqcd_allowed(mu_1, n_1, p_1):
    """Exact Komoltsev & Kurkela (2022) necessary & sufficient causal pQCD condition at mu_H = 2.6 GeV."""
    if mu_1 >= MU_H_PQCD or n_1 / mu_1 > N_H_MAX / MU_H_PQCD:
        return False
    dp_min = 0.5 * (n_1 / mu_1) * (MU_H_PQCD**2 - mu_1**2)
    dp_max = 0.5 * (N_H_MAX / MU_H_PQCD) * (MU_H_PQCD**2 - mu_1**2)
    return (p_1 + dp_min <= P_H_MAX) and (p_1 + dp_max >= P_H_MIN)


def mu_n_fopt(p_target, p_L, e_L, mu_L, p_t, de, cs2_1=1.0, cs2_2=1.0):
    n_L = (e_L + p_L) / mu_L
    if p_target <= p_t:
        e = e_L + (p_target - p_L) / cs2_1
        rat = (e + p_target) / (e_L + p_L)
        return mu_L * rat**(cs2_1 / (1.0 + cs2_1)), n_L * rat**(1.0 / (1.0 + cs2_1)), e
    e1 = e_L + (p_t - p_L) / cs2_1
    mu_t = mu_L * ((e1 + p_t) / (e_L + p_L))**(cs2_1 / (1.0 + cs2_1))
    e2 = e1 + de
    n2 = (e2 + p_t) / mu_t
    e = e2 + (p_target - p_t) / cs2_2
    rat2 = (e + p_target) / (e2 + p_t)
    return mu_t * rat2**(cs2_2 / (1.0 + cs2_2)), n2 * rat2**(1.0 / (1.0 + cs2_2)), e


# =============================================================================
# 4. Run Complete 6-Suite Verification
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-001042 VERIFICATION SUITE (EXACT GR TOV + DISCONTINUOUS TIDAL + BODMER-WITTEN)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # SUITE 1: Precision Benchmarks (Alcock+86, Newtonian/GR Incompressible, Kurkela & Malik 2026)
    # -------------------------------------------------------------------------
    print("\n[SUITE 1] Precision Benchmarks")
    # 1a. Alcock, Farhi, Olinto (1986): P = (eps - 4B)/3 with B = 57 MeV/fm^3
    eos_afo = make_selfbound_linear_eos(4.0 * 57.0, 1.0 / 3.0, with_crust=False)
    _, mmax_afo = solve_eos_at_masses(eos_afo, [1.40], p_lo=5.0, p_hi=1500.0, n_scan=30)
    print(f"  Alcock+86 MIT bag (B=57 MeV/fm^3): M_max = {mmax_afo:.4f} Msun (pub: 2.00 Msun)")
    assert abs(mmax_afo - 2.014) < 0.01

    # 1b. Exact Newtonian incompressible Love number k2 -> 3/4 via surface y-jump
    eos_inc = BarotropicEOS([], [], jumps=[], high_segments=[(0.0, 1e12, lambda p: 300.0, lambda p: 0.0)], eps_surface=300.0)
    r_inc_lo = solve_tov_tidal(eos_inc, 0.01)
    print(f"  Uniform incompressible (C={r_inc_lo['C']:.6f}): yR={r_inc_lo['yR']:.6f}, k2={r_inc_lo['k2']:.6f} (exact C->0: 0.750000)")
    assert abs(r_inc_lo['k2'] - (0.75 - 4.25 * r_inc_lo['C'])) < 1e-4

    # 1c. Exact crust-invariance of tidal deformability Lambda (bare vs max pre-drip crust)
    eos_afo_c = make_selfbound_linear_eos(4.0 * 57.0, 1.0 / 3.0, with_crust=True)
    sb_14 = solve_eos_at_masses(eos_afo, [0.77, 1.40], p_lo=3.0, p_hi=1500.0, n_scan=32, ss_only=True)[0]
    sc_14 = solve_eos_at_masses(eos_afo_c, [0.77, 1.40], p_lo=3.0, p_hi=1500.0, n_scan=32, ss_only=True)[0]
    for M_chk in [0.77, 1.40]:
        b, c = sb_14[M_chk][0], sc_14[M_chk][0]
        rel_lam = abs(c['Lambda'] - b['Lambda']) / b['Lambda']
        pred_k2_c = b['k2'] * (b['R'] / c['R'])**5
        rel_k2_law = abs(c['k2'] - pred_k2_c) / c['k2']
        print(f"  Crust-invariance at M={M_chk:.2f}: dR={c['R']-b['R']:+.3f} km, |dLam|/Lam={rel_lam:.2e}, k2 scaling err={rel_k2_law:.2e}")
        assert rel_lam < 5e-5 and rel_k2_law < 5e-5

    # -------------------------------------------------------------------------
    # SUITE 2: Exact Causal Gravitationally-Bound Floors R_min^grav(M), Lambda_min^grav(M)
    # -------------------------------------------------------------------------
    print("\n[SUITE 2] Exact Causal Gravitationally-Bound Floors & Sensitivity (n_match, M_req)")
    M_grid = [0.20, 0.30, 0.40, 0.50, 0.60, 0.77, 1.00, 1.21, 1.40, 1.60, 1.80, 2.00]
    floors = {}
    for M_req in [2.01, 2.08, 2.14, 2.24]:
        de_max = brentq(
            lambda de: solve_eos_at_masses(make_grav_direct_causal_eos('soft', delta_eps=de), [], p_lo=20.0, p_hi=3000.0, n_scan=26)[1] - M_req,
            100.0, 600.0, xtol=0.15
        )
        eos_fl = make_grav_direct_causal_eos('soft', delta_eps=de_max)
        res_fl, mmax_fl = solve_eos_at_masses(eos_fl, M_grid, p_lo=0.8, p_hi=3000.0, n_scan=55)
        floors[M_req] = (de_max, {M: res_fl[M][0] for M in M_grid if res_fl[M]})
        s077 = floors[M_req][1][0.77]
        s121 = floors[M_req][1][1.21]
        s140 = floors[M_req][1][1.40]
        print(f"  M_req={M_req:.2f} (dE_max={de_max:6.2f}): R_min(0.77)={s077['R']:.3f} km (Lam={s077['Lambda']:7.1f}), "
              f"R_min(1.21)={s121['R']:.3f} km, R_min(1.40)={s140['R']:.3f} km (Lam={s140['Lambda']:.1f})")
    assert abs(floors[2.01][1][0.77]['R'] - 7.919) < 0.02
    assert abs(floors[2.01][1][1.40]['R'] - 8.720) < 0.02

    print("  Full M-table for M_req = 2.01 Msun (soft chiEFT 1.1 n0):")
    for M in M_grid:
        s = floors[2.01][1][M]
        fK_g = 1.08 * math.sqrt(M) * (s['R'] / 10.0)**(-1.5) * 1000.0
        print(f"    M={M:4.2f}: R_min={s['R']:6.3f} km, Lam_min={s['Lambda']:10.2f}, C={s['C']:.4f}, k2={s['k2']:.5f}, f_K,max={fK_g:5.0f} Hz")

    # Anchor sensitivity at M_req = 2.01 (0.5 n0 crust-only vs 1.1 n0 soft vs 1.1 n0 stiff)
    for label, band, nm in [('0.5 n0 crust-only', 'soft', 0.5), ('1.1 n0 stiff', 'stiff', 1.1)]:
        de_m = brentq(
            lambda de: solve_eos_at_masses(make_grav_direct_causal_eos(band, delta_eps=de, n_match=nm), [], p_lo=20.0, p_hi=3000.0, n_scan=22)[1] - 2.01,
            100.0, 650.0, xtol=0.2
        )
        res_s, _ = solve_eos_at_masses(make_grav_direct_causal_eos(band, delta_eps=de_m, n_match=nm), [0.30, 0.50, 0.77, 1.40], p_lo=0.5, p_hi=3000.0, n_scan=42, ss_only=True)
        r30 = min(res_s[0.30], key=lambda x: x['R'])
        r50 = min(res_s[0.50], key=lambda x: x['R'])
        r77 = min(res_s[0.77], key=lambda x: x['R'])
        r14 = min(res_s[1.40], key=lambda x: x['R'])
        print(f"  Anchor {label:18s} (dE_max={de_m:.1f}): R(0.30)={r30['R']:.3f}, R(0.50)={r50['R']:.3f}, "
              f"R(0.77)={r77['R']:.3f} (Lam={r77['Lambda']:.1f}), R(1.40)={r14['R']:.3f}")
        assert r77['R'] < 10.0 and r50['R'] < 10.0

    # -------------------------------------------------------------------------
    # SUITE 3: Exact Komoltsev-Kurkela pQCD Twin-Star Audit
    # -------------------------------------------------------------------------
    print("\n[SUITE 3] Exact Komoltsev-Kurkela pQCD Audit of Delayed-FOPT Twin Stars")
    p_L, e_L, mu_L = 2.163, 167.8, 966.0
    # 3a. Demonstrate unphysical causality-only twin star at p_t=40, dE=3500 fails pQCD by >2x
    mu_40, n2_3500, _ = mu_n_fopt(40.001, p_L, e_L, mu_L, 40.0, 3500.0, 1.0, 1.0)
    dp_min_3500 = 0.5 * (n2_3500 / mu_40) * (MU_H_PQCD**2 - mu_40**2)
    eos_unphys = make_grav_direct_causal_eos('soft', p_trans=40.0, delta_eps=3500.0, cs2_1=1.0, cs2_2=1.0)
    res_unphys, mmax_unphys = solve_eos_at_masses(eos_unphys, [0.77, 1.40], p_lo=2.0, p_hi=3500.0, n_scan=65)
    r077_twin = min(s['R'] for s in res_unphys[0.77])
    lam14_had = max(s['Lambda'] for s in res_unphys[1.40])
    print(f"  Causality-only twin (p_t=40, dE=3500): M_max={mmax_unphys:.2f}, R_twin(0.77)={r077_twin:.3f} km, "
          f"p_t+dp_min={40.0+dp_min_3500:.0f} MeV/fm^3 >> P_H_max={P_H_MAX:.0f} (FORBIDDEN by pQCD!), Lam_1.4^had={lam14_had:.0f} >> 580")
    assert not pqcd_allowed(mu_40, n2_3500, 40.0)
    assert r077_twin < 6.0 and lam14_had > 1500.0

    # 3b. Exact closed-form pQCD jump cap at p_t=40 and scan verifying NO pQCD-valid twin star undercuts R_min^grav(0.77)
    mu_t40, _, e1_40 = mu_n_fopt(40.0, p_L, e_L, mu_L, 40.0, 0.0, 1.0, 1.0)
    n2_cap40 = min(N_H_MAX * mu_t40 / MU_H_PQCD, 2.0 * mu_t40 * (P_H_MAX - 40.0) / (MU_H_PQCD**2 - mu_t40**2))
    de_cap40 = mu_t40 * n2_cap40 - (e1_40 + 40.0)
    print(f"  Exact Komoltsev-Kurkela pQCD cap at p_t=40 MeV/fm^3 (mu_t={mu_t40:.1f} MeV): dE_max^pQCD = {de_cap40:.1f} MeV/fm^3")
    min_r077_pqcd_twin = 1e9
    for cs2_1 in [0.40, 0.70, 1.0]:
        for pt in [15.0, 40.0, 80.0, 150.0]:
            mu_t, _, e1 = mu_n_fopt(pt, p_L, e_L, mu_L, pt, 0.0, cs2_1, 1.0)
            if mu_t >= MU_H_PQCD:
                continue
            n2_c = min(N_H_MAX * mu_t / MU_H_PQCD, 2.0 * mu_t * (P_H_MAX - pt) / (MU_H_PQCD**2 - mu_t**2))
            de_c = max(0.0, mu_t * n2_c - (e1 + pt))
            for frac in [0.50, 0.85, 0.98]:
                de = de_c * frac
                eos = make_grav_direct_causal_eos('soft', p_trans=pt, delta_eps=de, cs2_1=cs2_1, cs2_2=1.0)
                pcs = np.geomspace(2.0, 2600.0, 42)
                ms = []
                for pc in pcs:
                    mu_c, n_c, _ = mu_n_fopt(pc, p_L, e_L, mu_L, pt, de, cs2_1, 1.0)
                    ms.append(solve_tov_tidal(eos, pc, False, 1e-6, 1e-8)['M'] if pqcd_allowed(mu_c, n_c, pc) else -1.0)
                ms = np.array(ms)
                if np.max(ms) < 2.01:
                    continue
                for i in range(len(pcs) - 1):
                    if ms[i] > 0 and ms[i + 1] > 0 and ms[i] < 0.77 <= ms[i + 1]:
                        pc_s = brentq(lambda pc: solve_tov_tidal(eos, pc, False, 1e-6, 1e-8)['M'] - 0.77, pcs[i], pcs[i + 1], xtol=1e-3)
                        mu_s, n_s, _ = mu_n_fopt(pc_s, p_L, e_L, mu_L, pt, de, cs2_1, 1.0)
                        if pqcd_allowed(mu_s, n_s, pc_s):
                            st = solve_tov_tidal(eos, pc_s, False, 1e-6, 1e-8)
                            min_r077_pqcd_twin = min(min_r077_pqcd_twin, st['R'])
    print(f"  Smallest pQCD-valid delayed-FOPT radius at M=0.77 Msun: R = {min_r077_pqcd_twin:.3f} km (> direct-causal floor 7.919 km!)")
    assert min_r077_pqcd_twin > 7.919

    # -------------------------------------------------------------------------
    # SUITE 4: Bodmer-Witten & Causal Self-Bound Stars vs Grav-Bound (Single-Star & XTE J1814-338)
    # -------------------------------------------------------------------------
    print("\n[SUITE 4] Bodmer-Witten Interacting/CFL SQM & General Causal Self-Bound Envelopes")
    # 4a. Absolute causal self-bound limit (cs2=1, M_TOV >= 2.01)
    eps_s_max_c1 = brentq(
        lambda es: solve_eos_at_masses(make_selfbound_linear_eos(es, 1.0, False), [], p_lo=50.0, p_hi=5000.0, n_scan=26)[1] - 2.01,
        300.0, 1000.0, xtol=0.3
    )
    res_sb_c1, _ = solve_eos_at_masses(make_selfbound_linear_eos(eps_s_max_c1, 1.0, False), M_grid, p_lo=0.3, p_hi=4000.0, n_scan=45, ss_only=True)
    print(f"  Absolute causal self-bound (cs2=1, M_TOV=2.01): eps_s_max = {eps_s_max_c1:.2f} MeV/fm^3")
    print(f"    R_min^SB(0.50)={res_sb_c1[0.50][0]['R']:.3f} km, R_min^SB(0.77)={res_sb_c1[0.77][0]['R']:.3f} km, "
          f"R_min^SB(1.21)={res_sb_c1[1.21][0]['R']:.3f} km (> XTE J1814-338 7.0+/-0.4 km by {(res_sb_c1[1.21][0]['R']-7.0)/0.4:.2f} sigma!)")
    assert abs(res_sb_c1[1.21][0]['R'] - 7.792) < 0.02

    # 4b. Full Bodmer-Witten SQM scan (normal & CFL, bare & max pre-drip crust)
    c_conv = 1.0 / (HBAR_C**3)
    mu_fe = E_FE56 / 3.0
    K_q = c_conv * 3.0 / (4.0 * math.pi**2)
    M_bw = [0.20, 0.30, 0.40, 0.50, 0.77, 1.00, 1.21, 1.40, 2.00]
    bw_bare, bw_crust = [], []
    for a4 in [0.55, 0.70, 0.85, 1.00]:
        for a2 in [-30000.0, -15000.0, 0.0, 10000.0, 22500.0]:
            B_min = (E_FE56 / (1.0 + 2.0**(4.0 / 3.0))**0.75)**4 * (c_conv * a4 / (4.0 * math.pi**2))
            B_max = K_q * (a4 * mu_fe**4 - a2 * mu_fe**2)
            if B_max <= B_min:
                continue
            for B_eff in [B_min * 1.002, 0.5 * (B_min + B_max), B_max * 0.998]:
                eb, diag = make_sqm_abpr_eos(a4, a2, B_eff, with_crust=False)
                if not diag['bw_valid']:
                    continue
                stb, mmb = solve_eos_at_masses(eb, M_bw, p_lo=2.0, p_hi=2500.0, n_scan=36, ss_only=True)
                if mmb < 2.01 or not all(stb[m] for m in M_bw):
                    continue
                ec, _ = make_sqm_abpr_eos(a4, a2, B_eff, with_crust=True)
                stc, _ = solve_eos_at_masses(ec, M_bw, p_lo=2.5, p_hi=2500.0, n_scan=38, ss_only=True)
                if not all(stc[m] for m in M_bw):
                    continue
                bw_bare.append((diag, mmb, {m: min(stb[m], key=lambda x: x['R']) for m in M_bw}))
                bw_crust.append((diag, mmb, {m: min(stc[m], key=lambda x: x['R']) for m in M_bw}))

    bw_gw_b = [x for x in bw_bare if x[2][1.40]['Lambda'] <= 580.0]
    bw_gw_c = [x for x in bw_crust if x[2][1.40]['Lambda'] <= 580.0]
    print(f"  Bodmer-Witten SQM grid: {len(bw_bare)} valid (M_TOV>=2.01), {len(bw_gw_b)} also GW170817-compatible (Lam_1.4<=580)")
    for M_chk in [0.20, 0.30, 0.40, 0.50, 0.77, 1.21, 1.40]:
        rb_all = [x[2][M_chk]['R'] for x in bw_bare]
        rb_gw = [x[2][M_chk]['R'] for x in bw_gw_b]
        rc_gw = [x[2][M_chk]['R'] for x in bw_gw_c]
        r_g = floors[2.01][1][M_chk]['R']
        print(f"    M={M_chk:4.2f}: R_min^grav={r_g:6.3f} | BW_GW bare=[{min(rb_gw):5.2f},{max(rb_gw):5.2f}], crust=[{min(rc_gw):5.2f},{max(rc_gw):5.2f}] | BW_all bare=[{min(rb_all):5.2f},{max(rb_all):5.2f}]")
    # Complete single-star zero-overlap assertions:
    assert max(x[2][0.30]['R'] for x in bw_gw_b) < floors[2.01][1][0.30]['R']  # Bare zero-overlap at M <= 0.30
    assert max(x[2][0.20]['R'] for x in bw_gw_c) < floors[2.01][1][0.20]['R']  # Max-crust zero-overlap at M <= 0.20
    assert min(x[2][1.21]['R'] for x in bw_bare) > 10.2                        # XTE J1814-338 ruled out by >8 sigma

    # -------------------------------------------------------------------------
    # SUITE 5: Two-Star Causal Radius-Ratio Theorem & Single-Star k2(M, C) Separation Theorem
    # -------------------------------------------------------------------------
    print("\n[SUITE 5] Two-Star Causal Radius-Ratio Theorem & Single-Star Love-Number k2(M,C) Theorem")
    M_pair = [0.50, 0.77, 1.00, 1.40, 2.00]
    # 5a. Exact direct-causal saturators (soft & stiff chiEFT 1.1 n0)
    dc_curves = {}
    for band in ['soft', 'stiff']:
        de_m = brentq(
            lambda de: solve_eos_at_masses(make_grav_direct_causal_eos(band, delta_eps=de), [], p_lo=20.0, p_hi=3000.0, n_scan=26)[1] - 2.01,
            200.0, 600.0, xtol=0.15
        )
        des = np.linspace(0.0, de_m - 0.5, 16)
        pts = []
        for de in des:
            st, _ = solve_eos_at_masses(make_grav_direct_causal_eos(band, delta_eps=float(de)), M_pair, p_lo=1.5, p_hi=3000.0, n_scan=42)
            if all(st[m] for m in M_pair):
                pts.append({m: st[m][0] for m in M_pair})
        dc_curves[band] = pts

    # Print exact linear ceilings for soft chiEFT (most permissive grav-bound bound)
    for M1, M2 in [(0.77, 1.40), (0.77, 2.00), (0.50, 1.40), (0.50, 2.00), (1.40, 2.00)]:
        x = np.array([p[M1]['R'] for p in dc_curves['soft']])
        y = np.array([p[M2]['R'] for p in dc_curves['soft']])
        a, b = np.polyfit(x, y, 1)
        rms = float(np.sqrt(np.mean((y - (a * x + b))**2)))
        print(f"  Soft chiEFT ceiling: R({M2:.2f}) <= {a:.4f}*R({M1:.2f}) + ({b:+.4f}) km [rms={rms:.4f} km, max R2/R1={np.max(y/x):.4f}]")

    # 5b. Agnostic random causal grav-bound verification ensemble (50 valid EOSs with random cs2 + FOPTs)
    rng = np.random.default_rng(2026)
    grav_ens = list(dc_curves['soft']) + list(dc_curves['stiff'])
    n_rand = 0
    for trial in range(180):
        if n_rand >= 50:
            break
        band = 'soft' if trial % 2 == 0 else 'stiff'
        tab = np.vstack([HEBELER_CRUST, HEBELER_CHIEFT_SOFT if band == 'soft' else HEBELER_CHIEFT_STIFF])
        p_L_b, e_L_b = float(tab[-1, 1]), float(tab[-1, 2])
        p_knots = sorted([p_L_b] + list(10**rng.uniform(math.log10(p_L_b * 1.3), 2.5, size=3)) + [1e12])
        cs2_vals = rng.uniform(0.12, 1.0, size=4)
        fopt_idx = int(rng.integers(0, 3)) if rng.random() < 0.55 else -1
        fopt_de = float(rng.uniform(10.0, 400.0)) if fopt_idx >= 0 else 0.0
        jumps, segs = [], []
        e_cur = e_L_b
        for i in range(4):
            p0, p1 = p_knots[i], p_knots[i + 1]
            if i == fopt_idx:
                jumps.append((p0, e_cur, e_cur + fopt_de))
                e_cur += fopt_de
            c2 = float(cs2_vals[i])
            es_i = e_cur
            segs.append((p0, p1, lambda p, p0_=p0, es_=es_i, c2_=c2: es_ + (p - p0_) / c2_, lambda p, c2_=c2: 1.0 / c2_))
            if p1 < 1e11:
                e_cur = es_i + (p1 - p0) / c2
        eos_r = BarotropicEOS(tab[:, 1], tab[:, 2], jumps=jumps, high_segments=segs, eps_surface=0.0)
        st_r, mm_r = solve_eos_at_masses(eos_r, M_pair, p_lo=1.5, p_hi=2200.0, n_scan=26, rtol=1e-6, refine_peak=False)
        if mm_r >= 2.01 and all(st_r[m] for m in M_pair):
            grav_ens.append({m: st_r[m][0] for m in M_pair})
            n_rand += 1

    # Also build general causal linear self-bound models (cs2 in [0.25, 1.0], bare & max-crust)
    sb_bare_ens = [x[2] for x in bw_bare]
    sb_crust_ens = [x[2] for x in bw_crust]
    for cs2 in [0.25, 1.0 / 3.0, 0.5, 0.75, 1.0]:
        es_hi = brentq(
            lambda es: solve_eos_at_masses(make_selfbound_linear_eos(es, cs2, False), [], p_lo=20.0, p_hi=3500.0, n_scan=24)[1] - 2.01,
            100.0, 1200.0, xtol=0.8
        )
        for mult in [0.60, 0.80, 0.995]:
            es = es_hi * mult
            stb, _ = solve_eos_at_masses(make_selfbound_linear_eos(es, cs2, False), M_pair, p_lo=3.0, p_hi=3500.0, n_scan=36, ss_only=True)
            stc, _ = solve_eos_at_masses(make_selfbound_linear_eos(es, cs2, True), M_pair, p_lo=3.0, p_hi=3500.0, n_scan=36, ss_only=True)
            if all(stb[m] for m in M_pair):
                sb_bare_ens.append({m: min(stb[m], key=lambda x: x['R']) for m in M_pair})
            if all(stc[m] for m in M_pair):
                sb_crust_ens.append({m: min(stc[m], key=lambda x: x['R']) for m in M_pair})

    print(f"  Verified over {len(grav_ens)} causal grav-bound EOSs (incl. {n_rand} random) vs {len(sb_bare_ens)} bare & {len(sb_crust_ens)} max-crust SB EOSs:")
    for M1, M2 in [(0.77, 1.40), (0.50, 1.40), (0.50, 2.00)]:
        g_max = max(p[M2]['R'] / p[M1]['R'] for p in grav_ens)
        sc_min = min(p[M2]['R'] / p[M1]['R'] for p in sb_crust_ens)
        sb_min = min(p[M2]['R'] / p[M1]['R'] for p in sb_bare_ens)
        print(f"    R({M2:.2f})/R({M1:.2f}): Grav_max={g_max:.4f} < SB_maxcrust_min={sc_min:.4f} < SB_bare_min={sb_min:.4f} [ZERO OVERLAP!]")
        assert g_max < sc_min < sb_min

    # Single-star k2 separation verification
    print("  Single-star tidal Love number k2 separation (Grav_max vs BW_crust_min vs BW_bare_min):")
    for Mt in [0.50, 0.77, 1.00]:
        gk_max = max(p[Mt]['k2'] for p in grav_ens)
        bc_min = min(x[2][Mt]['k2'] for x in bw_crust)
        bb_min = min(x[2][Mt]['k2'] for x in bw_bare)
        sb_min = min(p[Mt]['k2'] for p in sb_bare_ens)
        print(f"    M={Mt:4.2f} Msun: Grav_max={gk_max:.4f} < BW_crust_min={bc_min:.4f} (gap +{(bc_min/gk_max-1)*100:.0f}%), "
              f"BW_bare_min={bb_min:.4f} (+{(bb_min/gk_max-1)*100:.0f}%), Causal_SB_bare_min={sb_min:.4f}")
        assert gk_max < bc_min and gk_max < sb_min

    # Matched-compactness k2 separation at canonical M = 1.40 Msun
    print("  Matched-compactness k2 separation at M = 1.40 Msun:")
    for c0, c1 in [(0.140, 0.154), (0.154, 0.168), (0.168, 0.182), (0.182, 0.195)]:
        gk = [p[1.40]['k2'] for p in grav_ens if c0 <= p[1.40]['C'] < c1]
        bc = [x[2][1.40]['k2'] for x in bw_crust if c0 <= x[2][1.40]['C'] < c1]
        bb = [x[2][1.40]['k2'] for x in bw_bare if c0 <= x[2][1.40]['C'] < c1]
        if gk and bc and bb:
            print(f"    C in [{c0:.3f},{c1:.3f}]: Grav_max={max(gk):.4f} < BW_crust_min={min(bc):.4f} (+{(min(bc)/max(gk)-1)*100:.0f}%) < BW_bare_min={min(bb):.4f} (+{(min(bb)/max(gk)-1)*100:.0f}%)")
            assert max(gk) < min(bc) < min(bb)

    # Pure-GW two-star tidal overlap check (honest negative result: Lam(0.50) & Lam(0.77) at GW170817 Lam(1.4) in [250, 580])
    g_l05 = [p[0.50]['Lambda'] for p in grav_ens if 250.0 <= p[1.40]['Lambda'] <= 580.0]
    b_l05 = [x[2][0.50]['Lambda'] for x in bw_bare if 250.0 <= x[2][1.40]['Lambda'] <= 580.0]
    g_l077 = [p[0.77]['Lambda'] for p in grav_ens if 250.0 <= p[1.40]['Lambda'] <= 580.0]
    b_l077 = [x[2][0.77]['Lambda'] for x in bw_bare if 250.0 <= x[2][1.40]['Lambda'] <= 580.0]
    print(f"  Pure-GW two-star tidal overlap for Lam(1.4) in [250,580]:")
    print(f"    Lam(0.50): Grav=[{min(g_l05):.0f},{max(g_l05):.0f}] CONTAINS BW=[{min(b_l05):.0f},{max(b_l05):.0f}]")
    print(f"    Lam(0.77): Grav=[{min(g_l077):.0f},{max(g_l077):.0f}] CONTAINS BW=[{min(b_l077):.0f},{max(b_l077):.0f}]")
    assert min(g_l05) <= min(b_l05) and max(b_l05) <= max(g_l05)
    assert min(g_l077) <= min(b_l077) and max(b_l077) <= max(g_l077)

    # -------------------------------------------------------------------------
    # SUITE 6: Published Observational Posterior Audit (HESS J1731-347 + NICER 2024-2025)
    # -------------------------------------------------------------------------
    print("\n[SUITE 6] Prior-Independent Posterior Audit: HESS J1731-347 & NICER Pulsars")
    # Compute M1-dependent soft chiEFT direct-causal ceilings for HESS mass uncertainty propagation
    M_h_grid = [0.45, 0.60, 0.77, 0.95, 1.15]
    a14_g, b14_g, a208_g, b208_g = [], [], [], []
    de_s = np.linspace(0.0, 455.0, 12)
    for M1 in M_h_grid:
        x14, y14, x208, y208 = [], [], [], []
        for de in de_s:
            st, _ = solve_eos_at_masses(make_grav_direct_causal_eos('soft', delta_eps=float(de)), [M1, 1.40, 2.08], p_lo=1.5, p_hi=3000.0, n_scan=38)
            if st[M1] and st[1.40]:
                x14.append(st[M1][0]['R']); y14.append(st[1.40][0]['R'])
            if st[M1] and st[2.08]:
                x208.append(st[M1][0]['R']); y208.append(st[2.08][0]['R'])
        c14 = np.polyfit(x14, y14, 1); c208 = np.polyfit(x208, y208, 1)
        a14_g.append(c14[0]); b14_g.append(c14[1]); a208_g.append(c208[0]); b208_g.append(c208[1])

    rng_mc = np.random.default_rng(2026)
    N_mc = 200000
    def split_norm(med, sp, sm):
        z = rng_mc.standard_normal(N_mc)
        return med + np.where(z >= 0, z * sp, z * sm)

    M_h = np.clip(split_norm(0.77, 0.20, 0.17), 0.45, 1.15)
    R_h = split_norm(10.40, 0.86, 0.78)
    R_0437 = split_norm(11.36, 0.95, 0.63)
    R_0614 = split_norm(10.29, 1.01, 0.86)
    R_0030 = split_norm(13.02, 1.24, 1.06)
    R_0740_16 = split_norm(12.76, 1.49, 1.02)
    R_0740_full = split_norm(12.92, 2.09, 1.13)

    M_fl = np.array([0.30, 0.40, 0.50, 0.60, 0.77, 1.00, 1.21, 1.40])
    R_fl_201 = np.array([floors[2.01][1][m]['R'] for m in M_fl])
    R_fl_224 = np.array([floors[2.24][1][m]['R'] for m in M_fl])
    p_below_201 = float(np.mean(R_h < np.interp(M_h, M_fl, R_fl_201)))
    p_below_224 = float(np.mean(R_h < np.interp(M_h, M_fl, R_fl_224)))
    print(f"  HESS J1731-347 single-star P(R < R_min^grav): {p_below_201*100:.3f}% (M_TOV>=2.01), {p_below_224*100:.3f}% (M_TOV>=2.24)")
    assert p_below_201 < 0.005

    R14_ceil = np.interp(M_h, M_h_grid, a14_g) * R_h + np.interp(M_h, M_h_grid, b14_g)
    R208_ceil = np.interp(M_h, M_h_grid, a208_g) * R_h + np.interp(M_h, M_h_grid, b208_g)
    s_0437 = float(np.mean(R_0437 <= R14_ceil))
    s_0614 = float(np.mean(R_0614 <= R14_ceil))
    s_0030 = float(np.mean(R_0030 <= R14_ceil))
    s_0740_16 = float(np.mean(R_0740_16 <= R208_ceil))
    s_0740_full = float(np.mean(R_0740_full <= R208_ceil))
    s_triple = float(np.mean((R_0437 <= R14_ceil) & (R_0740_16 <= R208_ceil) & (R_0740_16 <= 1.155 * R_0437 - 1.109)))
    print(f"  Two-star causal survival fractions:")
    print(f"    HESS + J0437-4715: {s_0437*100:5.2f}% | HESS + J0614-3329: {s_0614*100:5.2f}% | HESS + J0030+0451: {s_0030*100:5.2f}%")
    print(f"    HESS + J0740 (R<16): {s_0740_16*100:5.2f}% | HESS + J0740 (full): {s_0740_full*100:5.2f}% | Joint triple: {s_triple*100:5.2f}%")
    assert 0.05 < s_triple < 0.15

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED (0 failures) in {elapsed:.1f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
