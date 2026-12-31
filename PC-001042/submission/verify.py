#!/usr/bin/env python3
"""
Offline verification suite for Physics Commons problem PC-001042:
"Observational identification of strange quark stars" (Revision addressing issue #12694).

Strictly offline; uses ONLY Python 3 standard library, numpy, and scipy.
Reproduces every numerical bound, benchmark, single-phase and two-phase/soft-layer
self-bound ensemble result, strictly Seidov-stable internal-transition counterexample,
twin-star audit, and observational posterior check reported in
submission/PC-001042/SOLUTION.md and CHANGES.md.
"""
import bisect
import math
import time
from decimal import Decimal, getcontext
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

# =============================================================================
# 1. Physical Constants (CODATA 2018 / IAU) & Published Tables
# =============================================================================
G_SI = 6.67430e-11                # m^3 kg^-1 s^-2
C_SI = 2.99792458e8               # m s^-1
GM_SUN_C2_KM = 1.476625038050125  # km (IAU nominal solar mass parameter / c^2)
MEV_J = 1.602176634e-13           # J / MeV
MEVFM3_TO_JM3 = MEV_J * 1e45
KAPPA = (G_SI / C_SI**4) * MEVFM3_TO_JM3 * 1e6  # km^-2 / (MeV fm^-3)
HBAR_C = 197.3269804              # MeV fm
N0_SAT = 0.16                     # fm^-3
E_FE56 = 930.4                    # MeV (56Fe energy per baryon)

# Komoltsev & Kurkela (2022, Table 1) / Fraga et al. (2014) / Kurkela & Malik (2026)
# pQCD anchor at mu_H = 2.6 GeV (X in [1, 4])
MU_H_PQCD = 2600.0                # MeV
N_H_MIN, N_H_MAX = 6.14, 6.87     # fm^-3
P_H_MIN, P_H_MAX = 2334.0, 4284.0 # MeV fm^-3

# Published BPS + Negele-Vautherin crust table from Hebeler et al. (2013, arXiv:1303.4662, Table 5).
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

# Published Hebeler et al. (2013, Table 5) chiEFT band up to 1.1 n0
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
# 2. GR TOV + Relativistic Tidal Love Number Solver (with Junction Conditions)
# =============================================================================
class BarotropicEOS:
    def __init__(self, p_tab, e_tab, jumps=None, high_segments=None, eps_surface=0.0):
        self.p_tab = [float(x) for x in p_tab] if len(p_tab) > 0 else []
        self.e_tab = [float(x) for x in e_tab] if len(e_tab) > 0 else []
        self.logp_tab = [math.log(x) for x in self.p_tab]
        self.loge_tab = [math.log(x) for x in self.e_tab]
        if len(self.p_tab) > 1:
            self.slopes = [
                (self.loge_tab[i + 1] - self.loge_tab[i]) / (self.logp_tab[i + 1] - self.logp_tab[i])
                for i in range(len(self.p_tab) - 1)
            ]
        else:
            self.slopes = []
        self.jumps = sorted(jumps or [], key=lambda x: x[0])
        self.high_segments = high_segments or []
        self.eps_surface = float(eps_surface)
        self.p_tab_max = self.p_tab[-1] if self.p_tab else -1.0
        self.p_tab_min = self.p_tab[0] if self.p_tab else -1.0

    def eps_and_dedp(self, p, side='auto'):
        if p > self.p_tab_max or (p == self.p_tab_max and side == 'above'):
            for p_lo, p_hi, fe, fdedp in self.high_segments:
                if (p > p_lo or (p == p_lo and side == 'above')) and p <= p_hi:
                    return fe(p), fdedp(p)
        n = len(self.p_tab)
        if n > 1:
            if p <= 0.0:
                return 0.0, 1e12
            if p <= self.p_tab_min:
                s = self.slopes[0]
                e = self.e_tab[0] * (p / self.p_tab[0])**s
                return e, s * e / p
            if p <= self.p_tab_max:
                idx = bisect.bisect_right(self.p_tab, p) - 1
                idx = max(0, min(idx, n - 2))
                s = self.slopes[idx]
                e = self.e_tab[idx] * (p / self.p_tab[idx])**s
                return e, s * e / p
        if self.high_segments:
            _, _, fe, fdedp = self.high_segments[0]
            return fe(max(p, 0.0)), fdedp(max(p, 0.0))
        return self.eps_surface, 0.0


def love_number_k2(C, yR):
    """Hinderer (2008) / Damour & Nagar (2009) k2 with extended-precision low-C branch."""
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


def solve_tov_tidal_ivp(eos, p_c, compute_tidal=True, rtol=1e-9, atol=1e-11):
    """Reference scipy solve_ivp RK45 integrator in u = ln(p) used for cross-validation."""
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
                y_cur -= (4.0 * math.pi * r_cur**3 * (eps_hi - eps_lo) * KAPPA) / (m_cur + 4.0 * math.pi * r_cur**3 * p_j * KAPPA)

    if compute_tidal and len(eos.p_tab) == 0 and eos.eps_surface > 0.0:
        y_cur -= (4.0 * math.pi * r_cur**3 * eos.eps_surface * KAPPA) / m_cur
    C = m_cur / r_cur
    k2 = love_number_k2(C, y_cur) if compute_tidal else float('nan')
    Lam = (2.0 / 3.0) * k2 / (C**5) if compute_tidal else float('nan')
    return {'M': m_cur / GM_SUN_C2_KM, 'R': r_cur, 'C': C, 'k2': k2, 'Lambda': Lam, 'yR': y_cur, 'p_c': p_c, 'eps_c': e_c}


def solve_tov_tidal(eos, p_c, compute_tidal=True, ds_max=0.015):
    """
    Composite 4th-order Runge-Kutta TOV + Hinderer Riccati solver in the regular
    coordinate s = sqrt(ln(p_c / p)), stopping at every crust table knot, segment
    boundary, and FOPT jump (where the relativistic junction condition is applied).
    Cross-checked against solve_ivp(rtol=1e-9) in Suite 1 to < 5e-6 relative error.
    """
    active_jumps = [j for j in eos.jumps if j[0] < p_c]
    active_jumps.sort(key=lambda x: x[0], reverse=True)
    jump_map = {j[0]: (j[1], j[2]) for j in active_jumps}

    u_c = math.log(p_c)
    e_c, dedp_c = eos.eps_and_dedp(p_c, side='above')
    e_c_g, p_c_g = e_c * KAPPA, p_c * KAPPA
    dp_coeff = (2.0 / 3.0) * math.pi * (e_c_g + p_c_g) * (e_c_g + 3.0 * p_c_g)
    r0 = min(1e-3, math.sqrt(1e-8 * p_c_g / max(dp_coeff, 1e-30)))
    m0 = (4.0 / 3.0) * math.pi * e_c_g * r0**3
    p0 = (p_c_g - dp_coeff * r0**2) / KAPPA
    a2 = -(4.0 * math.pi / 7.0) * ((1.0 / 3.0) * e_c_g + 11.0 * p_c_g + (e_c_g + p_c_g) * dedp_c)
    y0 = 2.0 + a2 * r0**2

    p_surf = 1e-12 if len(eos.p_tab) == 0 else max(eos.p_tab[0] * 1.05, 1e-16)
    pts_set = {p_surf}
    s0 = math.sqrt(max(u_c - math.log(p0), 1e-18))
    s_w = s0 * 2.0
    while s_w < 0.1:
        p_w = math.exp(u_c - s_w * s_w)
        if p_surf < p_w < p0:
            pts_set.add(p_w)
        s_w *= 1.8
    for j in active_jumps:
        if p_surf < j[0] < p0:
            pts_set.add(j[0])
    for p_lo, p_hi, _, _ in eos.high_segments:
        if p_surf < p_lo < p0:
            pts_set.add(p_lo)
        if p_surf < p_hi < p0:
            pts_set.add(p_hi)
    for pt in eos.p_tab:
        if p_surf < pt < p0:
            pts_set.add(pt)
    targets = sorted(pts_set, reverse=True)

    r, m, y = r0, m0, y0
    s = s0
    four_pi = 4.0 * math.pi

    for p_t in targets:
        u_t = math.log(p_t)
        s_t = math.sqrt(max(u_c - u_t, 0.0))
        if s_t <= s:
            continue
        s_mid = 0.5 * (s + s_t)
        u_mid = u_c - s_mid * s_mid
        p_mid = math.exp(u_mid)

        seg_fn = None
        if p_mid > eos.p_tab_max:
            for p_lo, p_hi, fe, fdedp in eos.high_segments:
                if p_lo < p_mid <= p_hi:
                    seg_fn = (fe, fdedp)
                    break
        if seg_fn is None and len(eos.p_tab) > 1:
            if p_mid <= eos.p_tab_min:
                idx = 0
            else:
                idx = bisect.bisect_right(eos.p_tab, p_mid) - 1
                if idx < 0:
                    idx = 0
                elif idx >= len(eos.p_tab) - 1:
                    idx = len(eos.p_tab) - 2
            s_tab = eos.slopes[idx]
            u_ref = eos.logp_tab[idx]
            le_ref = eos.loge_tab[idx]
            is_tab = True
        else:
            is_tab = False
            fe, fdedp = seg_fn if seg_fn is not None else (eos.high_segments[0][2], eos.high_segments[0][3])

        span = s_t - s
        h_lim = ds_max if p_mid > 1e-3 else (ds_max * 2.5)
        nsteps = max(2, int(math.ceil(span / h_lim)))
        h = span / nsteps

        if not compute_tidal:
            for _ in range(nsteps):
                s0_ = s; s1_ = s + 0.5 * h; s2_ = s + h
                u0 = u_c - s0_ * s0_; u1 = u_c - s1_ * s1_; u2 = u_c - s2_ * s2_
                p_0 = math.exp(u0); p_1 = math.exp(u1); p_2 = math.exp(u2)
                if is_tab:
                    e0 = math.exp(le_ref + s_tab * (u0 - u_ref))
                    e1 = math.exp(le_ref + s_tab * (u1 - u_ref))
                    e2 = math.exp(le_ref + s_tab * (u2 - u_ref))
                else:
                    e0 = fe(p_0); e1 = fe(p_1); e2 = fe(p_2)

                eg, pg = e0 * KAPPA, p_0 * KAPPA
                fm = 1.0 - 2.0 * m / r
                if fm <= 1e-5:
                    break
                dr1 = 2.0 * s0_ * pg * r * r * fm / ((eg + pg) * (m + four_pi * r * r * r * pg))
                dm1 = four_pi * r * r * eg * dr1

                rk = r + 0.5 * h * dr1; mk = m + 0.5 * h * dm1
                eg, pg = e1 * KAPPA, p_1 * KAPPA
                fm = 1.0 - 2.0 * mk / rk
                if fm <= 1e-5:
                    break
                dr2 = 2.0 * s1_ * pg * rk * rk * fm / ((eg + pg) * (mk + four_pi * rk * rk * rk * pg))
                dm2 = four_pi * rk * rk * eg * dr2

                rk = r + 0.5 * h * dr2; mk = m + 0.5 * h * dm2
                fm = 1.0 - 2.0 * mk / rk
                if fm <= 1e-5:
                    break
                dr3 = 2.0 * s1_ * pg * rk * rk * fm / ((eg + pg) * (mk + four_pi * rk * rk * rk * pg))
                dm3 = four_pi * rk * rk * eg * dr3

                rk = r + h * dr3; mk = m + h * dm3
                eg, pg = e2 * KAPPA, p_2 * KAPPA
                fm = 1.0 - 2.0 * mk / rk
                if fm <= 1e-5:
                    break
                dr4 = 2.0 * s2_ * pg * rk * rk * fm / ((eg + pg) * (mk + four_pi * rk * rk * rk * pg))
                dm4 = four_pi * rk * rk * eg * dr4

                r += (h / 6.0) * (dr1 + 2.0 * dr2 + 2.0 * dr3 + dr4)
                m += (h / 6.0) * (dm1 + 2.0 * dm2 + 2.0 * dm3 + dm4)
                s = s2_
        else:
            for _ in range(nsteps):
                s0_ = s; s1_ = s + 0.5 * h; s2_ = s + h
                u0 = u_c - s0_ * s0_; u1 = u_c - s1_ * s1_; u2 = u_c - s2_ * s2_
                p_0 = math.exp(u0); p_1 = math.exp(u1); p_2 = math.exp(u2)
                if is_tab:
                    e0 = math.exp(le_ref + s_tab * (u0 - u_ref)); de0 = s_tab * e0 / p_0
                    e1 = math.exp(le_ref + s_tab * (u1 - u_ref)); de1 = s_tab * e1 / p_1
                    e2 = math.exp(le_ref + s_tab * (u2 - u_ref)); de2 = s_tab * e2 / p_2
                else:
                    e0 = fe(p_0); de0 = fdedp(p_0)
                    e1 = fe(p_1); de1 = fdedp(p_1)
                    e2 = fe(p_2); de2 = fdedp(p_2)

                eg, pg = e0 * KAPPA, p_0 * KAPPA
                fm = 1.0 - 2.0 * m / r
                if fm <= 1e-5:
                    break
                r2_ = r * r; mp4 = m + four_pi * r2_ * r * pg
                dr1 = 2.0 * s0_ * pg * r2_ * fm / ((eg + pg) * mp4)
                dm1 = four_pi * r2_ * eg * dr1
                elam = 1.0 / fm; nu_p = 2.0 * mp4 / (r2_ * fm)
                F = elam * (1.0 + four_pi * r2_ * (pg - eg))
                Q = elam * (four_pi * (5.0 * eg + 9.0 * pg + (eg + pg) * de0) - 6.0 / r2_) - nu_p * nu_p
                dy1 = -(y * y + y * F + r2_ * Q) / r * dr1

                rk = r + 0.5 * h * dr1; mk = m + 0.5 * h * dm1; yk = y + 0.5 * h * dy1
                eg, pg = e1 * KAPPA, p_1 * KAPPA
                fm = 1.0 - 2.0 * mk / rk
                if fm <= 1e-5:
                    break
                r2_ = rk * rk; mp4 = mk + four_pi * r2_ * rk * pg
                dr2 = 2.0 * s1_ * pg * r2_ * fm / ((eg + pg) * mp4)
                dm2 = four_pi * r2_ * eg * dr2
                elam = 1.0 / fm; nu_p = 2.0 * mp4 / (r2_ * fm)
                F = elam * (1.0 + four_pi * r2_ * (pg - eg))
                Q = elam * (four_pi * (5.0 * eg + 9.0 * pg + (eg + pg) * de1) - 6.0 / r2_) - nu_p * nu_p
                dy2 = -(yk * yk + yk * F + r2_ * Q) / rk * dr2

                rk = r + 0.5 * h * dr2; mk = m + 0.5 * h * dm2; yk = y + 0.5 * h * dy2
                fm = 1.0 - 2.0 * mk / rk
                if fm <= 1e-5:
                    break
                r2_ = rk * rk; mp4 = mk + four_pi * r2_ * rk * pg
                dr3 = 2.0 * s1_ * pg * r2_ * fm / ((eg + pg) * mp4)
                dm3 = four_pi * r2_ * eg * dr3
                elam = 1.0 / fm; nu_p = 2.0 * mp4 / (r2_ * fm)
                F = elam * (1.0 + four_pi * r2_ * (pg - eg))
                Q = elam * (four_pi * (5.0 * eg + 9.0 * pg + (eg + pg) * de1) - 6.0 / r2_) - nu_p * nu_p
                dy3 = -(yk * yk + yk * F + r2_ * Q) / rk * dr3

                rk = r + h * dr3; mk = m + h * dm3; yk = y + h * dy3
                eg, pg = e2 * KAPPA, p_2 * KAPPA
                fm = 1.0 - 2.0 * mk / rk
                if fm <= 1e-5:
                    break
                r2_ = rk * rk; mp4 = mk + four_pi * r2_ * rk * pg
                dr4 = 2.0 * s2_ * pg * r2_ * fm / ((eg + pg) * mp4)
                dm4 = four_pi * r2_ * eg * dr4
                elam = 1.0 / fm; nu_p = 2.0 * mp4 / (r2_ * fm)
                F = elam * (1.0 + four_pi * r2_ * (pg - eg))
                Q = elam * (four_pi * (5.0 * eg + 9.0 * pg + (eg + pg) * de2) - 6.0 / r2_) - nu_p * nu_p
                dy4 = -(yk * yk + yk * F + r2_ * Q) / rk * dr4

                r += (h / 6.0) * (dr1 + 2.0 * dr2 + 2.0 * dr3 + dr4)
                m += (h / 6.0) * (dm1 + 2.0 * dm2 + 2.0 * dm3 + dm4)
                y += (h / 6.0) * (dy1 + 2.0 * dy2 + 2.0 * dy3 + dy4)
                s = s2_

        s = s_t
        if compute_tidal and p_t in jump_map:
            eps_lo, eps_hi = jump_map[p_t]
            delta_e_g = (eps_hi - eps_lo) * KAPPA
            p_j_g = p_t * KAPPA
            y -= (four_pi * r**3 * delta_e_g) / (m + four_pi * r**3 * p_j_g)

    if compute_tidal and len(eos.p_tab) == 0 and eos.eps_surface > 0.0:
        y -= (four_pi * r**3 * eos.eps_surface * KAPPA) / m

    R_km = r
    M_msun = m / GM_SUN_C2_KM
    C = m / R_km
    k2 = love_number_k2(C, y) if compute_tidal else float('nan')
    Lam = (2.0 / 3.0) * k2 / (C**5) if compute_tidal else float('nan')
    return {'M': M_msun, 'R': R_km, 'C': C, 'k2': k2, 'Lambda': Lam, 'yR': y, 'p_c': p_c, 'eps_c': e_c}


def check_strict_single_branch(eos, pt_focus=None, p_lo=0.5, p_hi=3500.0, ds=0.02):
    """
    High-resolution radial stability check verifying dM/dp_c > 0 everywhere up to M_max,
    including an ultra-fine zoom immediately above any transition pressure pt_focus to
    catch narrow Seidov instabilities (dE > 0.5*eps_1 + 1.5*p_t).
    """
    pcs = np.geomspace(p_lo, p_hi, 75)
    if pt_focus is not None and pt_focus > p_lo:
        zoom = np.concatenate([
            pt_focus * np.linspace(0.96, 1.0, 4),
            pt_focus * (1.0 + np.geomspace(1e-5, 0.5, 28)),
        ])
        pcs = np.unique(np.sort(np.concatenate([pcs, zoom])))
    pcs = pcs[(pcs >= p_lo) & (pcs <= p_hi)]
    ms = np.array([solve_tov_tidal(eos, float(pc), False, ds)['M'] for pc in pcs])
    im = int(np.argmax(ms))
    peak = ms[0]
    max_drop = 0.0
    for k in range(1, im + 1):
        if ms[k] > peak:
            peak = ms[k]
        elif peak - ms[k] > max_drop:
            max_drop = float(peak - ms[k])
    return (max_drop <= 1e-6), float(ms[im]), float(pcs[im]), max_drop


def solve_eos_at_masses(eos, M_targets, p_lo=1.5, p_hi=3000.0, n_scan=40, ss_only=False, ds_scan=0.045, ds_tidal=0.015, refine_peak=True):
    """Single-scan multi-mass solver returning (dict_of_branches, M_max, p_c_max, single_branch_flag)."""
    pcs = np.geomspace(p_lo, p_hi, n_scan)
    ms = np.array([solve_tov_tidal(eos, float(pc), False, ds_scan)['M'] for pc in pcs])
    im = int(np.argmax(ms))
    mmax = float(ms[im])
    pc_max = float(pcs[im])
    if refine_peak:
        lo_m = float(pcs[max(0, im - 1)])
        hi_m = float(pcs[min(len(pcs) - 1, im + 1)])
        pcs_pk = np.geomspace(lo_m, hi_m, 8)
        ms_pk = [solve_tov_tidal(eos, float(pc), False, ds_tidal)['M'] for pc in pcs_pk]
        im_pk = int(np.argmax(ms_pk))
        if ms_pk[im_pk] > mmax:
            mmax = float(ms_pk[im_pk])
            pc_max = float(pcs_pk[im_pk])

    start_idx = 0
    if ss_only and len(eos.p_tab) > 0:
        for k in range(len(ms) - 1):
            if ms[k + 1] > ms[k]:
                start_idx = k
                break
    single_branch = bool(np.all(np.diff(ms[start_idx:im + 1]) > -1e-4))

    out = {Mt: [] for Mt in M_targets}
    for Mt in M_targets:
        if mmax < Mt:
            continue
        for i in range(len(pcs) - 1):
            if ms[i] < Mt <= ms[i + 1]:
                try:
                    pc_s = brentq(
                        lambda pc: solve_tov_tidal(eos, float(pc), False, ds_scan)['M'] - Mt,
                        float(pcs[i]), float(pcs[i + 1]), xtol=1e-3, rtol=1e-5
                    )
                    mp = solve_tov_tidal(eos, pc_s * 1.002, False, ds_scan)['M']
                    mm = solve_tov_tidal(eos, pc_s * 0.998, False, ds_scan)['M']
                    if mp > mm:
                        st = solve_tov_tidal(eos, pc_s, True, ds_tidal)
                        if (not ss_only) or (st['R'] < 30.0):
                            out[Mt].append(st)
                except Exception:
                    pass
    return out, mmax, pc_max, single_branch


# =============================================================================
# 3. EOS Constructors (Grav-Bound, Single-Phase SB, Two-Phase & Soft-Layer SB)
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


def make_selfbound_two_phase_eos(eps_s, cs2_1, p_t, delta_eps, cs2_2=1.0, with_crust=False, p_crust_base=P_DRIP):
    """Piecewise two-phase self-bound EOS with internal phase transition at p_t and jump delta_eps."""
    e1_t = eps_s + p_t / cs2_1
    e2_t = e1_t + delta_eps
    if not with_crust:
        jumps = [(p_t, e1_t, e2_t)] if delta_eps > 0.0 else []
        segs = [
            (0.0, p_t, lambda p, es=eps_s, c1=cs2_1: es + p / c1, lambda p, c1=cs2_1: 1.0 / c1),
            (p_t, 1e12, lambda p, pt=p_t, e2=e2_t, c2=cs2_2: e2 + (p - pt) / c2, lambda p, c2=cs2_2: 1.0 / c2),
        ]
        return BarotropicEOS([], [], jumps=jumps, high_segments=segs, eps_surface=eps_s)
    tab = HEBELER_CRUST[HEBELER_CRUST[:, 1] <= p_crust_base + 1e-12]
    p_b, e_b = float(tab[-1, 1]), float(tab[-1, 2])
    jumps = [(p_b, e_b, eps_s + p_b / cs2_1)]
    if delta_eps > 0.0:
        jumps.append((p_t, e1_t, e2_t))
    segs = [
        (p_b, p_t, lambda p, es=eps_s, c1=cs2_1: es + p / c1, lambda p, c1=cs2_1: 1.0 / c1),
        (p_t, 1e12, lambda p, pt=p_t, e2=e2_t, c2=cs2_2: e2 + (p - pt) / c2, lambda p, c2=cs2_2: 1.0 / c2),
    ]
    return BarotropicEOS(tab[:, 1], tab[:, 2], jumps=jumps, high_segments=segs, eps_surface=0.0)


def make_sqm_abpr_eos(a4, a2, B_eff, with_crust=False, p_crust_base=P_DRIP):
    """Alford-Braby-Paris-Reddy (2005) / Zhou+18 / Miao+21 interacting/CFL SQM EOS + Bodmer-Witten check."""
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


def make_abpr_transition_eos(a4, a2, B_eff, p_t, delta_eps=0.0, cs2_hi=1.0, soft_layer=None, with_crust=False, p_crust_base=P_DRIP):
    """Bodmer-Witten ABPR low-pressure phase with either a FOPT (delta_eps) or a continuous soft layer (p1, p2, cs2_mid)."""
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

    eps_s = eps_of_p(0.0)
    E_A_uds = 3.0 * math.sqrt(mu2_of_p(0.0))
    mu_B_ud = (1.0 + 2.0**(4.0 / 3.0))**0.75 * (4.0 * math.pi**2 * B_eff / (c_conv * a4))**0.25
    bw_valid = (E_A_uds <= E_FE56) and (mu_B_ud >= E_FE56)

    p_base = 0.0 if not with_crust else p_crust_base
    jumps = []
    if soft_layer is None:
        e1_t = eps_of_p(p_t)
        e2_t = e1_t + delta_eps
        if delta_eps > 0.0:
            jumps.append((p_t, e1_t, e2_t))
        segs = [
            (p_base, p_t, eps_of_p, dedp_of_p),
            (p_t, 1e12, lambda p, pt=p_t, e2=e2_t, c2=cs2_hi: e2 + (p - pt) / c2, lambda p, c2=cs2_hi: 1.0 / c2),
        ]
        mu_B_t = 3.0 * math.sqrt(mu2_of_p(p_t))
        diag_extra = {'mu_B_t': mu_B_t, 'e1_t': e1_t}
    else:
        p1, p2, cs2_mid = soft_layer
        e1 = eps_of_p(p1)
        e2 = e1 + (p2 - p1) / cs2_mid
        segs = [
            (p_base, p1, eps_of_p, dedp_of_p),
            (p1, p2, lambda p, p1_=p1, e1_=e1, cm=cs2_mid: e1_ + (p - p1_) / cm, lambda p, cm=cs2_mid: 1.0 / cm),
            (p2, 1e12, lambda p, p2_=p2, e2_=e2, ch=cs2_hi: e2_ + (p - p2_) / ch, lambda p, ch=cs2_hi: 1.0 / ch),
        ]
        mu_B_1 = 3.0 * math.sqrt(mu2_of_p(p1))
        rat_mid = (e2 + p2) / (e1 + p1)
        mu_B_2 = mu_B_1 * rat_mid**(cs2_mid / (1.0 + cs2_mid))
        diag_extra = {'mu_B_2': mu_B_2, 'e2': e2, 'p2': p2}

    if not with_crust:
        eos = BarotropicEOS([], [], jumps=jumps, high_segments=segs, eps_surface=eps_s)
    else:
        tab = HEBELER_CRUST[HEBELER_CRUST[:, 1] <= p_crust_base + 1e-12]
        p_b, e_b = float(tab[-1, 1]), float(tab[-1, 2])
        eos = BarotropicEOS(tab[:, 1], tab[:, 2], jumps=[(p_b, e_b, eps_of_p(p_b))] + jumps,
                            high_segments=segs, eps_surface=0.0)
    diag = {'E_A_uds': E_A_uds, 'E_A_ud': mu_B_ud, 'bw_valid': bw_valid, 'eps_s': eps_s}
    diag.update(diag_extra)
    return eos, diag


def pqcd_allowed(mu_1, n_1, p_1):
    """Komoltsev & Kurkela (2022) necessary & sufficient causal pQCD condition at mu_H = 2.6 GeV."""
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


def mit_bag_bw_check(eps_s):
    """Bodmer-Witten check for massless free 3-flavor MIT bag (a4=1, a2=0, B = eps_s/4)."""
    c_conv = 1.0 / (HBAR_C**3)
    B = eps_s / 4.0
    mu_3 = (4.0 * math.pi**2 * B / (3.0 * c_conv))**0.25
    E_A_uds = 3.0 * mu_3
    E_A_ud = (1.0 + 2.0**(4.0 / 3.0))**0.75 * (4.0 * math.pi**2 * B / c_conv)**0.25
    return E_A_uds, E_A_ud, (E_A_uds <= E_FE56 <= E_A_ud)


# =============================================================================
# 4. Complete 7-Suite Verification
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 80)
    print("PC-001042 VERIFICATION SUITE (REVISED: SINGLE-PHASE & INTERNAL-TRANSITION AUDIT)")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # SUITE 1: Precision & Cross-Solver Benchmarks
    # -------------------------------------------------------------------------
    print("\n[SUITE 1] Precision & Cross-Solver Benchmarks")
    # 1a. Cross-validate composite s-coordinate RK4 against scipy solve_ivp(rtol=1e-9)
    xchk_cases = [
        ("Bare MIT bag", make_selfbound_linear_eos(310.0, 1.0 / 3.0, False), 50.0),
        ("Max-crust MIT bag", make_selfbound_linear_eos(310.0, 1.0 / 3.0, True), 50.0),
        ("Two-phase SB (pt=42, dE=195)", make_selfbound_two_phase_eos(310.0, 1.0 / 3.0, 42.0, 195.0, 1.0, True), 165.74),
        ("Grav-bound direct-causal", make_grav_direct_causal_eos('soft', delta_eps=455.95), 50.0),
    ]
    for label, eos_x, pc_x in xchk_cases:
        r_ref = solve_tov_tidal_ivp(eos_x, pc_x, True, rtol=1e-9, atol=1e-11)
        r_rk4 = solve_tov_tidal(eos_x, pc_x, True, ds_max=0.015)
        eM = abs(r_rk4['M'] - r_ref['M']) / r_ref['M']
        eR = abs(r_rk4['R'] - r_ref['R']) / r_ref['R']
        ek = abs(r_rk4['k2'] - r_ref['k2']) / r_ref['k2']
        print(f"  RK4 vs solve_ivp ({label:28s}): dM/M={eM:.2e}, dR/R={eR:.2e}, dk2/k2={ek:.2e}")
        assert eM < 1e-5 and eR < 1e-5 and ek < 1e-5

    # 1b. Independent smooth-ramp limit test of tidal discontinuity junction condition Eq. (1)
    eos_sh = make_selfbound_two_phase_eos(310.0, 1.0 / 3.0, 42.0, 195.0, 1.0, False)
    r_sh = solve_tov_tidal_ivp(eos_sh, 165.74, True, rtol=1e-10, atol=1e-12)
    dp_ramp = 0.01
    p1_r, p2_r = 42.0 - 0.5 * dp_ramp, 42.0 + 0.5 * dp_ramp
    e1_r = 310.0 + 3.0 * p1_r
    e2_r = 310.0 + 3.0 * 42.0 + 195.0 + (p2_r - 42.0)
    cs2_r = (p2_r - p1_r) / (e2_r - e1_r)
    eos_ramp = BarotropicEOS([], [], jumps=[], high_segments=[
        (0.0, p1_r, lambda p: 310.0 + 3.0 * p, lambda p: 3.0),
        (p1_r, p2_r, lambda p, p1_=p1_r, e1_=e1_r, c_=cs2_r: e1_ + (p - p1_) / c_, lambda p, c_=cs2_r: 1.0 / c_),
        (p2_r, 1e12, lambda p, p2_=p2_r, e2_=e2_r: e2_ + (p - p2_), lambda p: 1.0),
    ], eps_surface=310.0)
    r_rmp = solve_tov_tidal(eos_ramp, 165.74, True, ds_max=0.006)
    err_rmp_M = abs(r_rmp['M'] - r_sh['M']) / r_sh['M']
    err_rmp_k2 = abs(r_rmp['k2'] - r_sh['k2']) / r_sh['k2']
    print(f"  Smooth-ramp limit test of Eq. (1) (dp=0.01): dM/M={err_rmp_M:.2e}, dk2/k2={err_rmp_k2:.2e} (k2={r_rmp['k2']:.6f} vs sharp {r_sh['k2']:.6f})")
    assert err_rmp_M < 5e-6 and err_rmp_k2 < 5e-6

    # 1c. Alcock, Farhi, & Olinto (1986): P = (eps - 4B)/3 with B = 57 MeV/fm^3
    eos_afo = make_selfbound_linear_eos(4.0 * 57.0, 1.0 / 3.0, with_crust=False)
    _, mmax_afo, _, _ = solve_eos_at_masses(eos_afo, [1.40], p_lo=5.0, p_hi=1500.0, n_scan=32)
    print(f"  Alcock+86 MIT bag (B=57 MeV/fm^3): M_max = {mmax_afo:.4f} Msun (published: 2.00 Msun)")
    assert abs(mmax_afo - 2.0147) < 0.005

    # 1d. Incompressible star k2 -> 3/4 - (17/4)C via surface y-jump
    eos_inc = BarotropicEOS([], [], jumps=[], high_segments=[(0.0, 1e12, lambda p: 300.0, lambda p: 0.0)], eps_surface=300.0)
    r_inc_lo = solve_tov_tidal(eos_inc, 0.01)
    print(f"  Uniform incompressible (C={r_inc_lo['C']:.6f}): yR={r_inc_lo['yR']:.6f}, k2={r_inc_lo['k2']:.6f} (0.75-4.25C={0.75-4.25*r_inc_lo['C']:.6f})")
    assert abs(r_inc_lo['k2'] - (0.75 - 4.25 * r_inc_lo['C'])) < 1e-4

    # 1e. Crust-invariance of Lambda (bare vs max pre-drip BPS crust)
    eos_afo_c = make_selfbound_linear_eos(4.0 * 57.0, 1.0 / 3.0, with_crust=True)
    sb_14 = solve_eos_at_masses(eos_afo, [0.77, 1.40], p_lo=3.0, p_hi=1500.0, n_scan=36, ss_only=True)[0]
    sc_14 = solve_eos_at_masses(eos_afo_c, [0.77, 1.40], p_lo=3.0, p_hi=1500.0, n_scan=36, ss_only=True)[0]
    for M_chk in [0.77, 1.40]:
        b, c = sb_14[M_chk][0], sc_14[M_chk][0]
        rel_lam = abs(c['Lambda'] - b['Lambda']) / b['Lambda']
        pred_k2_c = b['k2'] * (b['R'] / c['R'])**5
        rel_k2_law = abs(c['k2'] - pred_k2_c) / c['k2']
        print(f"  Crust-invariance at M={M_chk:.2f}: dR={c['R']-b['R']:+.3f} km, |dLam|/Lam={rel_lam:.2e}, k2 scaling err={rel_k2_law:.2e}")
        assert rel_lam < 5e-5 and rel_k2_law < 5e-5

    # -------------------------------------------------------------------------
    # SUITE 2: Direct-Causal Gravitationally-Bound Single-Branch Floors & Sensitivity
    # -------------------------------------------------------------------------
    print("\n[SUITE 2] Direct-Causal Gravitationally-Bound Single-Branch Floors & Sensitivity (n_match, M_req)")
    M_grid = [0.20, 0.30, 0.40, 0.50, 0.60, 0.77, 1.00, 1.21, 1.40, 1.60, 1.80, 2.00]
    floors = {}
    for M_req in [2.01, 2.08, 2.14, 2.24]:
        de_max = brentq(
            lambda de: solve_eos_at_masses(make_grav_direct_causal_eos('soft', delta_eps=de), [], p_lo=20.0, p_hi=3000.0, n_scan=30)[1] - M_req,
            100.0, 600.0, xtol=0.10
        )
        eos_fl = make_grav_direct_causal_eos('soft', delta_eps=de_max)
        res_fl, _mmax_fl, _, _ = solve_eos_at_masses(eos_fl, M_grid, p_lo=0.8, p_hi=3000.0, n_scan=56)
        floors[M_req] = (de_max, {M: res_fl[M][0] for M in M_grid if res_fl[M]})
        s077, s121, s140 = floors[M_req][1][0.77], floors[M_req][1][1.21], floors[M_req][1][1.40]
        print(f"  M_req={M_req:.2f} (dE_max={de_max:6.2f}): R_min(0.77)={s077['R']:.3f} km (Lam={s077['Lambda']:7.1f}), "
              f"R_min(1.21)={s121['R']:.3f} km, R_min(1.40)={s140['R']:.3f} km (Lam={s140['Lambda']:.1f})")
    assert abs(floors[2.01][1][0.77]['R'] - 7.919) < 0.015
    assert abs(floors[2.01][1][1.40]['R'] - 8.720) < 0.015

    print("  Full single-branch M-table for M_req = 2.01 Msun (soft chiEFT 1.1 n0; f_K via Haensel+09 C=1.08 kHz):")
    for M in M_grid:
        s = floors[2.01][1][M]
        fK_g = 1.08 * math.sqrt(M) * (s['R'] / 10.0)**(-1.5) * 1000.0
        cal = "calibrated" if 0.50 <= M <= 1.81 else "extrapolated"
        print(f"    M={M:4.2f}: R_min={s['R']:6.3f} km, Lam_min={s['Lambda']:10.2f}, C={s['C']:.4f}, k2={s['k2']:.5f}, f_K,max={fK_g:5.0f} Hz ({cal})")

    for label, band, nm in [('0.5 n0 crust-only', 'soft', 0.5), ('1.1 n0 stiff', 'stiff', 1.1)]:
        de_m = brentq(
            lambda de: solve_eos_at_masses(make_grav_direct_causal_eos(band, delta_eps=de, n_match=nm), [], p_lo=20.0, p_hi=3000.0, n_scan=28)[1] - 2.01,
            100.0, 650.0, xtol=0.15
        )
        res_s, _, _, _ = solve_eos_at_masses(make_grav_direct_causal_eos(band, delta_eps=de_m, n_match=nm), [0.30, 0.50, 0.77, 1.40], p_lo=0.5, p_hi=3000.0, n_scan=46, ss_only=True)
        r30 = min(res_s[0.30], key=lambda x: x['R'])
        r50 = min(res_s[0.50], key=lambda x: x['R'])
        r77 = min(res_s[0.77], key=lambda x: x['R'])
        r14 = min(res_s[1.40], key=lambda x: x['R'])
        print(f"  Anchor {label:18s} (dE_max={de_m:.1f}): R(0.30)={r30['R']:.3f}, R(0.50)={r50['R']:.3f}, "
              f"R(0.77)={r77['R']:.3f} (Lam={r77['Lambda']:.1f}), R(1.40)={r14['R']:.3f}")
        assert r77['R'] < 10.0 and r50['R'] < 10.0

    # -------------------------------------------------------------------------
    # SUITE 3: Komoltsev-Kurkela pQCD Twin-Star Audit (Hadronic & Strange)
    # -------------------------------------------------------------------------
    print("\n[SUITE 3] Komoltsev-Kurkela pQCD Audit of Delayed-FOPT Twin Stars")
    p_L, e_L, mu_L = 2.163, 167.8, 966.0
    mu_40, n2_3500, _ = mu_n_fopt(40.001, p_L, e_L, mu_L, 40.0, 3500.0, 1.0, 1.0)
    dp_min_3500 = 0.5 * (n2_3500 / mu_40) * (MU_H_PQCD**2 - mu_40**2)
    eos_unphys = make_grav_direct_causal_eos('soft', p_trans=40.0, delta_eps=3500.0, cs2_1=1.0, cs2_2=1.0)
    res_unphys, mmax_unphys, _, _ = solve_eos_at_masses(eos_unphys, [0.77, 1.40], p_lo=2.0, p_hi=3500.0, n_scan=65)
    r077_twin = min(s['R'] for s in res_unphys[0.77])
    lam14_had = max(s['Lambda'] for s in res_unphys[1.40])
    print(f"  [3a] Hadronic causality-only subsolar twin (p_t=40, dE=3500): M_max={mmax_unphys:.2f}, R_twin(0.77)={r077_twin:.3f} km, "
          f"p_t+dp_min={40.0+dp_min_3500:.0f} MeV/fm^3 >> P_H_max={P_H_MAX:.0f} (FORBIDDEN by pQCD), Lam_1.4^had={lam14_had:.0f} >> 580")
    assert not pqcd_allowed(mu_40, n2_3500, 40.0)
    assert r077_twin < 6.0 and lam14_had > 1500.0

    mu_t40, _, e1_40 = mu_n_fopt(40.0, p_L, e_L, mu_L, 40.0, 0.0, 1.0, 1.0)
    n2_cap40 = min(N_H_MAX * mu_t40 / MU_H_PQCD, 2.0 * mu_t40 * (P_H_MAX - 40.0) / (MU_H_PQCD**2 - mu_t40**2))
    de_cap40 = mu_t40 * n2_cap40 - (e1_40 + 40.0)
    print(f"       Komoltsev-Kurkela pQCD cap at p_t=40 MeV/fm^3 (mu_t={mu_t40:.1f} MeV): dE_max^pQCD = {de_cap40:.1f} MeV/fm^3")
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
                pcs = np.geomspace(2.0, 2600.0, 44)
                ms = []
                for pc in pcs:
                    mu_c, n_c, _ = mu_n_fopt(pc, p_L, e_L, mu_L, pt, de, cs2_1, 1.0)
                    ms.append(solve_tov_tidal(eos, float(pc), False, 0.025)['M'] if pqcd_allowed(mu_c, n_c, pc) else -1.0)
                ms = np.array(ms)
                if np.max(ms) < 2.01:
                    continue
                for i in range(len(pcs) - 1):
                    if ms[i] > 0 and ms[i + 1] > 0 and ms[i] < 0.77 <= ms[i + 1]:
                        pc_s = brentq(lambda pc: solve_tov_tidal(eos, float(pc), False, 0.025)['M'] - 0.77, float(pcs[i]), float(pcs[i + 1]), xtol=1e-3)
                        mu_s, n_s, _ = mu_n_fopt(pc_s, p_L, e_L, mu_L, pt, de, cs2_1, 1.0)
                        if pqcd_allowed(mu_s, n_s, pc_s):
                            st = solve_tov_tidal(eos, pc_s, False, 0.015)
                            min_r077_pqcd_twin = min(min_r077_pqcd_twin, st['R'])
    print(f"       Smallest sampled pQCD-valid hadronic delayed-FOPT radius at M=0.77 Msun: R = {min_r077_pqcd_twin:.3f} km (> 7.919 km)")
    assert min_r077_pqcd_twin > 7.919

    # 3b. Massive (M=1.40 Msun) hybrid twin check: without GW170817, pQCD still allows compact M=1.40 hybrid twins (< 8.720 km)
    eos_hyb14 = make_grav_direct_causal_eos('soft', p_trans=46.0, delta_eps=1201.0, cs2_1=0.97, cs2_2=1.0)
    res_hyb14, mmax_hyb14, _, _ = solve_eos_at_masses(eos_hyb14, [1.40], p_lo=2.0, p_hi=3500.0, n_scan=65)
    st_hyb14_tw = min(res_hyb14[1.40], key=lambda x: x['R'])
    st_hyb14_h = max(res_hyb14[1.40], key=lambda x: x['R'])
    mu_h14, n_h14, _ = mu_n_fopt(st_hyb14_tw['p_c'], p_L, e_L, mu_L, 46.0, 1201.0, 0.97, 1.0)
    ok_h14 = pqcd_allowed(mu_h14, n_h14, st_hyb14_tw['p_c'])
    print(f"  [3b] Massive hybrid twin check (p_t=46, dE=1201, cs2_1=0.97, no GW170817): M_max={mmax_hyb14:.2f}, "
          f"R_twin(1.40)={st_hyb14_tw['R']:.3f} km (< single-branch floor 8.720 km; pQCD={ok_h14}, Lam_1.4^had={st_hyb14_h['Lambda']:.0f} >> 580)")
    assert ok_h14 and st_hyb14_tw['R'] < 8.0 and st_hyb14_h['Lambda'] > 1000.0

    # 3c. GW170817-compatible + pQCD-valid disconnected twin strange-star branch matching XTE J1814-338 (< 0.5 sigma!)
    #     Causal linear stiff first branch (eps_s=270, cs2_1=1.0, mu_B(0)=930.0 MeV <= 930.4 MeV) -> FOPT at pt=85.6, dE=1511.3 -> cs2_2=1.0
    es_tw, pt_tw, de_tw, mu0_tw = 270.0, 85.6, 1511.3, 930.0
    e1_tw = es_tw + pt_tw
    mu_tw = mu0_tw * ((e1_tw + pt_tw) / es_tw)**0.5
    n2_cap_tw = min(N_H_MAX * mu_tw / MU_H_PQCD, 2.0 * mu_tw * (P_H_MAX - pt_tw) / (MU_H_PQCD**2 - mu_tw**2))
    de_cap_tw = mu_tw * n2_cap_tw - (e1_tw + pt_tw)
    eos_tw_sb = make_selfbound_two_phase_eos(es_tw, 1.0, pt_tw, de_tw, 1.0, False)
    r_br1_tw, _, _, _ = solve_eos_at_masses(make_selfbound_linear_eos(es_tw, 1.0, False), [1.40], p_lo=1.0, p_hi=pt_tw, n_scan=40, ss_only=True)
    m_br1_tw = solve_tov_tidal(eos_tw_sb, pt_tw * 0.9999, False)['M']
    lam14_br1_tw = r_br1_tw[1.40][0]['Lambda']
    pcs_tw = np.geomspace(pt_tw * 1.02, 6000.0, 80)
    sts_tw = [solve_tov_tidal(eos_tw_sb, float(pc), False, 0.015) for pc in pcs_tw]
    ms_tw = np.array([s['M'] for s in sts_tw])
    rs_tw = np.array([s['R'] for s in sts_tw])
    i_min_tw = int(np.argmin(ms_tw[:55]))
    i_max_tw = i_min_tw + int(np.argmax(ms_tw[i_min_tw:]))
    # Verify pQCD along the entire stable twin branch (i_min_tw+1 .. i_max_tw) & find closest point to XTE J1814-338
    e2_tw = e1_tw + de_tw; n2_tw = (e2_tw + pt_tw) / mu_tw
    all_tw_pqcd = True
    best_xte = (99.0, None)
    for idx in range(i_min_tw + 1, i_max_tw + 1):
        pc_i = float(pcs_tw[idx])
        rat_i = (e2_tw + (pc_i - pt_tw) + pc_i) / (e2_tw + pt_tw)
        if not pqcd_allowed(mu_tw * rat_i**0.5, n2_tw * rat_i**0.5, pc_i):
            all_tw_pqcd = False
        chi_i = math.sqrt(((ms_tw[idx] - 1.21) / 0.05)**2 + ((rs_tw[idx] - 7.0) / 0.4)**2)
        if chi_i < best_xte[0]:
            best_xte = (chi_i, (float(ms_tw[idx]), float(rs_tw[idx]), pc_i))
    # Verify BZM turning-point restoration of stability: dM/dpc > 0 and dR/dpc < 0 across twin branch
    bzm_stable = bool(np.all(np.diff(ms_tw[i_min_tw + 1:i_max_tw + 1]) > 0) and np.all(np.diff(rs_tw[i_min_tw:i_max_tw + 1]) < 0))
    print(f"  [3c] Disconnected twin strange-star branch (eps_s={es_tw:.0f}, cs2_1=1, mu_B0={mu0_tw:.0f}, pt={pt_tw:.1f}, dE={de_tw:.1f} < pQCD cap {de_cap_tw:.1f}):")
    print(f"       Branch 1: M(pt)={m_br1_tw:.3f} Msun, Lam_1.4={lam14_br1_tw:.1f} (<=580, GW170817-valid)")
    print(f"       Twin branch: M in [{ms_tw[i_min_tw]:.3f}, {ms_tw[i_max_tw]:.3f}] Msun, R in [{rs_tw[i_max_tw]:.3f}, {rs_tw[i_min_tw]:.3f}] km, BZM_stable={bzm_stable}, all_pQCD={all_tw_pqcd}")
    print(f"       Closest twin star to XTE J1814-338 (1.21+-0.05, 7.0+-0.4): M={best_xte[1][0]:.3f} Msun, R={best_xte[1][1]:.3f} km ({best_xte[0]:.2f} sigma, <1 sigma!)")
    assert m_br1_tw >= 2.01 and lam14_br1_tw <= 580.0 and bzm_stable and all_tw_pqcd and best_xte[0] < 0.6

    # -------------------------------------------------------------------------
    # SUITE 4: Single-Phase Self-Bound Envelopes (Linear CSS & Continuous-Boundary ABPR)
    # -------------------------------------------------------------------------
    print("\n[SUITE 4] Single-Phase Self-Bound Envelopes (Linear CSS & Bodmer-Witten ABPR without internal transitions)")
    eps_s_max_c1 = brentq(
        lambda es: solve_eos_at_masses(make_selfbound_linear_eos(es, 1.0, False), [], p_lo=50.0, p_hi=5000.0, n_scan=30)[1] - 2.01,
        300.0, 1000.0, xtol=0.2
    )
    res_sb_c1, _, _, _ = solve_eos_at_masses(make_selfbound_linear_eos(eps_s_max_c1, 1.0, False), M_grid, p_lo=0.3, p_hi=4000.0, n_scan=50, ss_only=True)
    print(f"  Linear causal self-bound (cs2=1, M_TOV=2.01): eps_s_max = {eps_s_max_c1:.2f} MeV/fm^3")
    print(f"    R_min^lin(0.50)={res_sb_c1[0.50][0]['R']:.3f} km, R_min^lin(0.77)={res_sb_c1[0.77][0]['R']:.3f} km, "
          f"R_min^lin(1.21)={res_sb_c1[1.21][0]['R']:.3f} km ({(res_sb_c1[1.21][0]['R']-7.0)/0.4:.2f} sigma above XTE J1814-338)")
    assert abs(res_sb_c1[1.21][0]['R'] - 7.792) < 0.015

    # Continuous-boundary ABPR scan: solve exact B_top(a4, a2) where M_TOV = 2.010 Msun
    c_conv = 1.0 / (HBAR_C**3)
    mu_fe = E_FE56 / 3.0
    K_q = c_conv * 3.0 / (4.0 * math.pi**2)
    M_bw = [0.20, 0.30, 0.40, 0.50, 0.77, 1.00, 1.21, 1.40, 2.00]
    bw_bare, bw_crust = [], []
    for a4 in [0.55, 0.565, 0.60, 0.70, 0.85, 1.00]:
        for a2 in [-30000.0, -15000.0, 0.0, 10000.0, 22500.0]:
            B_min = (E_FE56 / (1.0 + 2.0**(4.0 / 3.0))**0.75)**4 * (c_conv * a4 / (4.0 * math.pi**2))
            B_max = K_q * (a4 * mu_fe**4 - a2 * mu_fe**2)
            if B_max <= B_min * 1.001:
                continue
            mm_lo = solve_eos_at_masses(make_sqm_abpr_eos(a4, a2, B_min * 1.0005, False)[0], [], p_lo=20.0, p_hi=3000.0, n_scan=26)[1]
            if mm_lo < 2.01:
                continue
            mm_hi = solve_eos_at_masses(make_sqm_abpr_eos(a4, a2, B_max * 0.9995, False)[0], [], p_lo=20.0, p_hi=3000.0, n_scan=26)[1]
            if mm_hi >= 2.01:
                B_top = B_max * 0.9995
            else:
                B_top = brentq(
                    lambda B: solve_eos_at_masses(make_sqm_abpr_eos(a4, a2, B, False)[0], [], p_lo=20.0, p_hi=3000.0, n_scan=26)[1] - 2.0102,
                    B_min * 1.0005, B_max * 0.9995, xtol=0.05
                )
            for frac in [0.0, 0.5, 1.0]:
                B_eff = B_min * 1.0005 + frac * (B_top - B_min * 1.0005)
                eb, diag = make_sqm_abpr_eos(a4, a2, B_eff, with_crust=False)
                if not diag['bw_valid']:
                    continue
                stb, mmb, _, _ = solve_eos_at_masses(eb, M_bw, p_lo=1.8, p_hi=2800.0, n_scan=40, ss_only=True, ds_scan=0.035, ds_tidal=0.015)
                if mmb < 2.01 or not all(stb[m] for m in M_bw):
                    continue
                ec, _ = make_sqm_abpr_eos(a4, a2, B_eff, with_crust=True)
                stc, _, _, _ = solve_eos_at_masses(ec, M_bw, p_lo=2.5, p_hi=2800.0, n_scan=42, ss_only=True, ds_scan=0.035, ds_tidal=0.015)
                if not all(stc[m] for m in M_bw):
                    continue
                bw_bare.append((diag, mmb, {m: min(stb[m], key=lambda x: x['R']) for m in M_bw}))
                bw_crust.append((diag, mmb, {m: min(stc[m], key=lambda x: x['R']) for m in M_bw}))

    bw_gw_b = [x for x in bw_bare if x[2][1.40]['Lambda'] <= 580.0]
    bw_gw_c = [x for x in bw_crust if x[2][1.40]['Lambda'] <= 580.0]
    min_r121_abpr = min(x[2][1.21]['R'] for x in bw_bare)
    print(f"  Single-phase BW ABPR continuous-boundary grid: {len(bw_bare)} valid (M_TOV>=2.01), {len(bw_gw_b)} GW170817-compatible (Lam_1.4<=580)")
    print(f"    Global 1-phase BW ABPR min R(1.21) = {min_r121_abpr:.3f} km ({(min_r121_abpr-7.0)/0.4:.2f} sigma above XTE J1814-338)")
    for M_chk in [0.20, 0.30, 0.40, 0.50, 0.77, 1.21, 1.40]:
        rb_all = [x[2][M_chk]['R'] for x in bw_bare]
        rb_gw = [x[2][M_chk]['R'] for x in bw_gw_b]
        rc_gw = [x[2][M_chk]['R'] for x in bw_gw_c]
        r_g = floors[2.01][1][M_chk]['R']
        print(f"    M={M_chk:4.2f}: R_min^grav={r_g:6.3f} | 1-phase BW_GW bare=[{min(rb_gw):5.2f},{max(rb_gw):5.2f}], crust=[{min(rc_gw):5.2f},{max(rc_gw):5.2f}] | BW_all bare=[{min(rb_all):5.2f},{max(rb_all):5.2f}]")
    assert max(x[2][0.30]['R'] for x in bw_gw_b) < floors[2.01][1][0.30]['R']
    assert max(x[2][0.20]['R'] for x in bw_gw_c) < floors[2.01][1][0.20]['R']
    assert abs(min_r121_abpr - 10.165) < 0.015

    # -------------------------------------------------------------------------
    # SUITE 5: Grav-Bound vs Single-Phase Self-Bound Diagnostics (R-ratio, k2, Pure-GW Lambda)
    # -------------------------------------------------------------------------
    print("\n[SUITE 5] Grav-Bound Causal Ceilings vs Single-Phase Self-Bound Families (No Internal Transitions)")
    M_pair = [0.50, 0.77, 1.00, 1.40, 2.00]
    dc_curves = {}
    for band in ['soft', 'stiff']:
        de_m = brentq(
            lambda de: solve_eos_at_masses(make_grav_direct_causal_eos(band, delta_eps=de), [], p_lo=20.0, p_hi=3000.0, n_scan=28)[1] - 2.01,
            200.0, 600.0, xtol=0.15
        )
        des = np.linspace(0.0, de_m - 0.1, 36)
        pts = []
        for de in des:
            st, _, _, _ = solve_eos_at_masses(make_grav_direct_causal_eos(band, delta_eps=float(de)), M_pair, p_lo=1.2, p_hi=3000.0, n_scan=44)
            if all(st[m] for m in M_pair):
                pts.append({m: st[m][0] for m in M_pair})
        dc_curves[band] = pts

    # Exact interpolated soft/stiff DC k2 upper envelope k2_max^grav(M, C)
    dc_k2_env = {}
    for m in [0.50, 0.77, 1.00, 1.40]:
        dc_k2_env[m] = {}
        for band in ['soft', 'stiff']:
            pts_m = sorted((p[m]['C'], p[m]['k2']) for p in dc_curves[band])
            dc_k2_env[m][band] = (np.array([q[0] for q in pts_m]), np.array([q[1] for q in pts_m]))

    def exact_grav_k2_at_C(m, C_val):
        vals = []
        for band in ['soft', 'stiff']:
            cs_b, ks_b = dc_k2_env[m][band]
            vals.append(float(np.interp(C_val, cs_b, ks_b)))
        return max(vals)

    for M1, M2 in [(0.77, 1.40), (0.77, 2.00), (0.50, 1.40), (0.50, 2.00), (1.40, 2.00)]:
        x = np.array([p[M1]['R'] for p in dc_curves['soft']])
        y = np.array([p[M2]['R'] for p in dc_curves['soft']])
        a, b = np.polyfit(x, y, 1)
        res_lin = y - (a * x + b)
        rms = float(np.sqrt(np.mean(res_lin**2)))
        max_pos = float(np.max(res_lin))
        print(f"  Soft chiEFT DC fit: R({M2:.2f}) <=~ {a:.4f}*R({M1:.2f}) + ({b:+.4f}) km [rms={rms:.4f}, max_res=+{max_pos:.4f} km, max R2/R1={np.max(y/x):.4f}]")

    # 0.5 n0 crust-only anchor sensitivity check for R-ratios and k2 ceilings
    de_m_05 = brentq(
        lambda de: solve_eos_at_masses(make_grav_direct_causal_eos('soft', delta_eps=de, n_match=0.5), [], p_lo=20.0, p_hi=3000.0, n_scan=28)[1] - 2.01,
        200.0, 650.0, xtol=0.15
    )
    pts_05 = []
    for de in np.linspace(0.0, de_m_05 - 0.5, 24):
        st05, _, _, _ = solve_eos_at_masses(make_grav_direct_causal_eos('soft', delta_eps=float(de), n_match=0.5), M_pair, p_lo=0.6, p_hi=3000.0, n_scan=44)
        if all(st05[m] for m in M_pair):
            pts_05.append({m: st05[m][0] for m in M_pair})
    print(f"  Anchor 0.5 n0 crust-only DC ceilings: R14/R77<={max(p[1.40]['R']/p[0.77]['R'] for p in pts_05):.4f}, "
          f"R14/R50<={max(p[1.40]['R']/p[0.50]['R'] for p in pts_05):.4f}, R20/R50<={max(p[2.00]['R']/p[0.50]['R'] for p in pts_05):.4f} | "
          f"k2(0.5,0.77,1.0)<={max(p[0.50]['k2'] for p in pts_05):.4f}, {max(p[0.77]['k2'] for p in pts_05):.4f}, {max(p[1.00]['k2'] for p in pts_05):.4f}")

    # Agnostic random causal+pQCD single-branch grav-bound ensemble (60 valid models)
    rng = np.random.default_rng(2026)
    grav_ens = list(dc_curves['soft']) + list(dc_curves['stiff'])
    n_rand = 0
    for trial in range(260):
        if n_rand >= 60:
            break
        band = 'soft' if trial % 2 == 0 else 'stiff'
        tab = np.vstack([HEBELER_CRUST, HEBELER_CHIEFT_SOFT if band == 'soft' else HEBELER_CHIEFT_STIFF])
        p_L_b, e_L_b = float(tab[-1, 1]), float(tab[-1, 2])
        mu_cur = 966.0 if band == 'soft' else 978.0
        n_cur = (e_L_b + p_L_b) / mu_cur
        p_knots = sorted([p_L_b] + list(10**rng.uniform(math.log10(p_L_b * 1.25), 2.5, size=3)) + [1e12])
        cs2_vals = rng.uniform(0.10, 1.0, size=4)
        fopt_idx = int(rng.integers(0, 3)) if rng.random() < 0.6 else -1
        fopt_de = float(rng.uniform(10.0, 420.0)) if fopt_idx >= 0 else 0.0
        jumps, segs, thermo = [], [], []
        e_cur = e_L_b
        for i in range(4):
            p0, p1 = p_knots[i], p_knots[i + 1]
            if i == fopt_idx:
                jumps.append((p0, e_cur, e_cur + fopt_de))
                e_cur += fopt_de
                n_cur = (e_cur + p0) / mu_cur
            c2 = float(cs2_vals[i])
            es_i = e_cur
            thermo.append((p0, p1, es_i, mu_cur, n_cur, c2))
            segs.append((p0, p1, lambda p, p0_=p0, es_=es_i, c2_=c2: es_ + (p - p0_) / c2_, lambda p, c2_=c2: 1.0 / c2_))
            if p1 < 1e11:
                e_next = es_i + (p1 - p0) / c2
                rat = (e_next + p1) / (es_i + p0)
                mu_cur = mu_cur * rat**(c2 / (1.0 + c2))
                n_cur = n_cur * rat**(1.0 / (1.0 + c2))
                e_cur = e_next
        eos_r = BarotropicEOS(tab[:, 1], tab[:, 2], jumps=jumps, high_segments=segs, eps_surface=0.0)
        st_r, mm_r, pc_pk_r, single_r = solve_eos_at_masses(eos_r, M_pair, p_lo=1.5, p_hi=2500.0, n_scan=28, ds_scan=0.05, ds_tidal=0.02, refine_peak=False)
        if mm_r < 2.01 or not single_r or not all(st_r[m] for m in M_pair):
            continue
        pq_ok = False
        for p0, p1, es_i, mu0, n0, c2 in thermo:
            if p0 <= pc_pk_r <= p1:
                e_pk = es_i + (pc_pk_r - p0) / c2
                rat = (e_pk + pc_pk_r) / (es_i + p0)
                pq_ok = pqcd_allowed(mu0 * rat**(c2 / (1.0 + c2)), n0 * rat**(1.0 / (1.0 + c2)), pc_pk_r)
                break
        if pq_ok:
            grav_ens.append({m: st_r[m][0] for m in M_pair})
            n_rand += 1

    # Single-phase self-bound ensemble: continuous-boundary ABPR + CSS (cs2 in [0.25, 1.0], up to exact M_TOV=2.01)
    sb1_bare_ens = [x[2] for x in bw_bare]
    sb1_crust_ens = [x[2] for x in bw_crust]
    for cs2 in [0.25, 1.0 / 3.0, 0.5, 0.75, 1.0]:
        es_hi = brentq(
            lambda es: solve_eos_at_masses(make_selfbound_linear_eos(es, cs2, False), [], p_lo=20.0, p_hi=3500.0, n_scan=30)[1] - 2.0102,
            100.0, 1200.0, xtol=0.3
        )
        for mult in [0.60, 0.80, 0.9999]:
            es = es_hi * mult
            stb, _, _, _ = solve_eos_at_masses(make_selfbound_linear_eos(es, cs2, False), M_pair, p_lo=2.0, p_hi=3500.0, n_scan=42, ss_only=True)
            stc, _, _, _ = solve_eos_at_masses(make_selfbound_linear_eos(es, cs2, True), M_pair, p_lo=2.5, p_hi=3500.0, n_scan=42, ss_only=True)
            if all(stb[m] for m in M_pair):
                sb1_bare_ens.append({m: min(stb[m], key=lambda x: x['R']) for m in M_pair})
            if all(stc[m] for m in M_pair):
                sb1_crust_ens.append({m: min(stc[m], key=lambda x: x['R']) for m in M_pair})

    print(f"  Sampled {len(grav_ens)} grav-bound EoSs ({n_rand} random causal+pQCD) vs {len(sb1_bare_ens)} bare & {len(sb1_crust_ens)} max-crust 1-phase SB EoSs:")
    grav_rat_max = {}
    for M1, M2 in [(0.77, 1.40), (0.50, 1.40), (0.50, 2.00)]:
        g_max = max(p[M2]['R'] / p[M1]['R'] for p in grav_ens)
        sc_min = min(p[M2]['R'] / p[M1]['R'] for p in sb1_crust_ens)
        sc_max = max(p[M2]['R'] / p[M1]['R'] for p in sb1_crust_ens)
        sb_min = min(p[M2]['R'] / p[M1]['R'] for p in sb1_bare_ens)
        sb_max = max(p[M2]['R'] / p[M1]['R'] for p in sb1_bare_ens)
        grav_rat_max[(M1, M2)] = g_max
        print(f"    R({M2:.2f})/R({M1:.2f}): Grav_max={g_max:.4f} | 1-phase SB crust=[{sc_min:.4f},{sc_max:.4f}], bare=[{sb_min:.4f},{sb_max:.4f}]")
        assert g_max < sc_min < sb_min

    print("  Single-phase k2 separation (Grav_max vs 1-phase BW_crust_min vs 1-phase BW_bare_min vs 1-phase CSS+ABPR mins):")
    grav_k2_max = {}
    for Mt in [0.50, 0.77, 1.00]:
        gk_max = max(p[Mt]['k2'] for p in grav_ens)
        bc_min = min(x[2][Mt]['k2'] for x in bw_crust)
        bb_min = min(x[2][Mt]['k2'] for x in bw_bare)
        sc_min = min(p[Mt]['k2'] for p in sb1_crust_ens)
        sb_min = min(p[Mt]['k2'] for p in sb1_bare_ens)
        grav_k2_max[Mt] = gk_max
        print(f"    M={Mt:4.2f} Msun: Grav_max={gk_max:.4f} < 1-phase BW_crust_min={bc_min:.4f} (+{(bc_min/gk_max-1)*100:.0f}%), "
              f"BW_bare_min={bb_min:.4f} (+{(bb_min/gk_max-1)*100:.0f}%), CSS+ABPR crust/bare_min={sc_min:.4f}/{sb_min:.4f}")
        assert gk_max < sc_min < sb_min and gk_max < bc_min

    print("  Matched-compactness k2 separation at M = 1.40 Msun (exact DC left-edge ceiling vs 1-phase BW):")
    for c0, c1 in [(0.140, 0.154), (0.154, 0.168), (0.168, 0.182), (0.182, 0.195)]:
        gk_bin = max([exact_grav_k2_at_C(1.40, c0)] + [p[1.40]['k2'] for p in grav_ens if c0 <= p[1.40]['C'] < c1])
        bc = [x[2][1.40]['k2'] for x in bw_crust if c0 <= x[2][1.40]['C'] < c1]
        bb = [x[2][1.40]['k2'] for x in bw_bare if c0 <= x[2][1.40]['C'] < c1]
        if bc and bb:
            print(f"    C in [{c0:.3f},{c1:.3f}]: Grav_max={gk_bin:.4f} < 1-phase BW_crust_min={min(bc):.4f} (+{(min(bc)/gk_bin-1)*100:.0f}%) < BW_bare_min={min(bb):.4f} (+{(min(bb)/gk_bin-1)*100:.0f}%)")
            assert gk_bin < min(bc) < min(bb)

    # Pure-GW two-star tidal overlap check
    g_l05 = [p[0.50]['Lambda'] for p in grav_ens if 250.0 <= p[1.40]['Lambda'] <= 580.0]
    b_l05 = [x[2][0.50]['Lambda'] for x in bw_bare if 250.0 <= x[2][1.40]['Lambda'] <= 580.0]
    g_l077 = [p[0.77]['Lambda'] for p in grav_ens if 250.0 <= p[1.40]['Lambda'] <= 580.0]
    b_l077 = [x[2][0.77]['Lambda'] for x in bw_bare if 250.0 <= x[2][1.40]['Lambda'] <= 580.0]
    print("  Pure-GW two-star tidal overlap for Lam(1.4) in [250, 580]:")
    print(f"    Lam(0.50): Grav=[{min(g_l05):.0f},{max(g_l05):.0f}] contains 1-phase BW=[{min(b_l05):.0f},{max(b_l05):.0f}]")
    print(f"    Lam(0.77): Grav=[{min(g_l077):.0f},{max(g_l077):.0f}] contains 1-phase BW=[{min(b_l077):.0f},{max(b_l077):.0f}]")
    assert min(g_l05) <= min(b_l05) and max(b_l05) <= max(g_l05)
    assert min(g_l077) <= min(b_l077) and max(b_l077) <= max(g_l077)

    # Observational precision thresholds (for single-phase representative strange stars above the grav-bound ceiling)
    print("  Required fractional radius precision for 3-sigma / 5-sigma (single-phase representative models):")
    for lbl, rho_ss, rho_g in [
        ("(0.77,1.40) bare", 1.182, grav_rat_max[(0.77, 1.40)]),
        ("(0.77,1.40) max-crust", 1.145, grav_rat_max[(0.77, 1.40)]),
        ("(0.50,1.40) bare", 1.355, grav_rat_max[(0.50, 1.40)]),
        ("(0.50,1.40) max-crust", 1.268, grav_rat_max[(0.50, 1.40)]),
    ]:
        s3 = (rho_ss - rho_g) / (3.0 * math.sqrt(2.0) * rho_ss) * 100.0
        s5 = (rho_ss - rho_g) / (5.0 * math.sqrt(2.0) * rho_ss) * 100.0
        print(f"    Two-star {lbl:22s}: sigma_R/R <= {s3:.2f}% (3s) / {s5:.2f}% (5s)")
    gk14_175 = exact_grav_k2_at_C(1.40, 0.175)
    print(f"    (Exact grav-bound ceiling at M=1.40, C=0.175: k2_max^grav = {gk14_175:.4f})")
    for lbl, k2_ss, k2_g in [
        ("M=0.50 bare", 0.43, grav_k2_max[0.50]),
        ("M=0.50 max-crust", 0.25, grav_k2_max[0.50]),
        ("M=0.77 bare", 0.34, grav_k2_max[0.77]),
        ("M=0.77 max-crust", 0.235, grav_k2_max[0.77]),
        ("M=1.40 bare (C=0.175)", 0.195, gk14_175),
        ("M=1.40 crust (C=0.175)", 0.154, gk14_175),
    ]:
        lim_k2 = (k2_ss - k2_g) / (3.0 * k2_ss)
        if lim_k2 > 0.10:
            sig_r = math.sqrt(lim_k2**2 - 0.10**2) / 5.0 * 100.0
            print(f"    Single-star k2 {lbl:22s}: lim_k2={lim_k2*100:.2f}%, sigma_R/R <= {sig_r:.2f}% (at 10% Lam err)")
        else:
            print(f"    Single-star k2 {lbl:22s}: lim_k2={lim_k2*100:.2f}% (requires sigma_Lam/Lam < {lim_k2*100:.2f}%)")

    # -------------------------------------------------------------------------
    # SUITE 6: Internal Phase Transitions & Continuous Soft Layers in Self-Bound Strange Stars
    #          (Strict Seidov stability + pQCD + exact matched-C checks)
    # -------------------------------------------------------------------------
    print("\n[SUITE 6] Internal Phase Transitions & Soft Layers in Self-Bound Strange Stars")
    M_s6 = [0.20, 0.30, 0.50, 0.77, 1.00, 1.21, 1.40, 2.00]

    # 6a. Exact reproduction of Reviewer Request #1 counterexample:
    #     eps = 310 + 3p up to p = 42 MeV/fm^3, jump 195 MeV/fm^3, then cs2 = 1
    ea_uds_310, ea_ud_310, bw_310 = mit_bag_bw_check(310.0)
    e1_ce1 = 310.0 + 3.0 * 42.0
    de_seidov_ce1 = 0.5 * e1_ce1 + 1.5 * 42.0
    eos_ce1_b = make_selfbound_two_phase_eos(310.0, 1.0 / 3.0, 42.0, 195.0, 1.0, False)
    eos_ce1_c = make_selfbound_two_phase_eos(310.0, 1.0 / 3.0, 42.0, 195.0, 1.0, True)
    strict_ce1, mm_ce1, pc_pk_ce1, drop_ce1 = check_strict_single_branch(eos_ce1_b, 42.0, p_lo=1.0, p_hi=3000.0, ds=0.015)
    r_ce1_b = solve_eos_at_masses(eos_ce1_b, M_s6, p_lo=1.5, p_hi=3000.0, n_scan=55, ss_only=True, ds_scan=0.025, ds_tidal=0.012)[0]
    r_ce1_c = solve_eos_at_masses(eos_ce1_c, M_s6, p_lo=2.5, p_hi=3000.0, n_scan=55, ss_only=True, ds_scan=0.025, ds_tidal=0.012)[0]
    mu_t_ce1 = ea_uds_310 * ((e1_ce1 + 42.0) / 310.0)**0.25
    e2_ce1 = e1_ce1 + 195.0; n2_ce1 = (e2_ce1 + 42.0) / mu_t_ce1
    rat_ce1 = (e2_ce1 + (pc_pk_ce1 - 42.0) + pc_pk_ce1) / (e2_ce1 + 42.0)
    pq_ce1 = pqcd_allowed(mu_t_ce1 * rat_ce1**0.5, n2_ce1 * rat_ce1**0.5, pc_pk_ce1)
    rat14_77_ce1_b = r_ce1_b[1.40][0]['R'] / r_ce1_b[0.77][0]['R']
    rat14_77_ce1_c = r_ce1_c[1.40][0]['R'] / r_ce1_c[0.77][0]['R']
    print(f"  [6a] Reviewer CE #1 (eps=310+3p, pt=42, dE=195 <= Seidov {de_seidov_ce1:.1f}, cs2=1):")
    print(f"       BW stable: E/A(uds)={ea_uds_310:.2f} <= 930.4 <= E/A(ud)={ea_ud_310:.2f} MeV ({bw_310}); pQCD={pq_ce1}; strict_single={strict_ce1} (drop={drop_ce1:.1e})")
    print(f"       M_max={mm_ce1:.4f} Msun, Lam(1.4)={r_ce1_b[1.40][0]['Lambda']:.2f}")
    print(f"       R(1.40)/R(0.77): bare={rat14_77_ce1_b:.4f}, max-crust={rat14_77_ce1_c:.4f}  [BOTH < grav ceiling {grav_rat_max[(0.77,1.40)]:.4f}!]")
    print(f"       k2(1.00): bare={r_ce1_b[1.00][0]['k2']:.4f}, max-crust={r_ce1_c[1.00][0]['k2']:.4f}; R(1.21) bare={r_ce1_b[1.21][0]['R']:.3f} km ({(r_ce1_b[1.21][0]['R']-7.0)/0.4:.2f} sigma)")
    assert bw_310 and pq_ce1 and strict_ce1 and abs(mm_ce1 - 2.084) < 0.005
    assert abs(rat14_77_ce1_b - 1.091) < 0.002 and abs(rat14_77_ce1_c - 1.058) < 0.002
    assert rat14_77_ce1_c < rat14_77_ce1_b < grav_rat_max[(0.77, 1.40)]

    # 6b. Reviewer Request #2 transition benchmarks (with explicit Seidov & pQCD checks!)
    print("  [6b] Reviewer CE #2 benchmarks (eps=310+3p -> transition -> cs2=1, explicit Seidov & pQCD audit):")
    for lbl, pt_b, de_b, expect_strict in [
        ("Seidov-stable k2(1.0) crust ~ 0.133", 34.0, 215.0, True),
        ("Sharp FOPT R(1.21)=8.46 km [tiny Seidov dip]", 18.0, 235.0, False),
    ]:
        e1_b = 310.0 + 3.0 * pt_b
        de_s_b = 0.5 * e1_b + 1.5 * pt_b
        eb = make_selfbound_two_phase_eos(310.0, 1.0 / 3.0, pt_b, de_b, 1.0, False)
        ec = make_selfbound_two_phase_eos(310.0, 1.0 / 3.0, pt_b, de_b, 1.0, True)
        str_b, mm_b, pc_pk_b, drop_b = check_strict_single_branch(eb, pt_b, p_lo=1.0, p_hi=3000.0, ds=0.015)
        mu_tb = ea_uds_310 * ((e1_b + pt_b) / 310.0)**0.25
        e2_b = e1_b + de_b; n2_b = (e2_b + pt_b) / mu_tb
        rat_b = (e2_b + (pc_pk_b - pt_b) + pc_pk_b) / (e2_b + pt_b)
        pq_b = pqcd_allowed(mu_tb * rat_b**0.5, n2_b * rat_b**0.5, pc_pk_b)
        rb = solve_eos_at_masses(eb, [0.77, 1.00, 1.21, 1.40], p_lo=1.5, p_hi=3000.0, n_scan=50, ss_only=True, ds_scan=0.025, ds_tidal=0.012)[0]
        rc = solve_eos_at_masses(ec, [0.77, 1.00, 1.21, 1.40], p_lo=2.5, p_hi=3000.0, n_scan=50, ss_only=True, ds_scan=0.025, ds_tidal=0.012)[0]
        print(f"       pt={pt_b:4.1f}, dE={de_b:5.1f} (Seidov={de_s_b:5.1f}) [{lbl}]: M_max={mm_b:.4f}, strict={str_b} (drop={drop_b:.5f}), pQCD={pq_b}, Lam14={rb[1.40][0]['Lambda']:.1f}, "
              f"k2(1.0) b={rb[1.00][0]['k2']:.4f} c={rc[1.00][0]['k2']:.4f} (<0.1457), R(1.21) b={rb[1.21][0]['R']:.3f} km ({(rb[1.21][0]['R']-7.0)/0.4:.2f} sigma)")
        assert mm_b >= 2.01 and pq_b and (str_b == expect_strict) and rc[1.00][0]['k2'] < grav_k2_max[1.00]

    # Continuous-crossover strictly single-branch counterpart of (310, 18, 235): p in [14, 22] cs2=0.03 -> cs2=1
    eos_m7_b, d_m7 = make_abpr_transition_eos(1.0, 0.0, 310.0 / 4.0, 0.0, 0.0, 1.0, (14.0, 22.0, 0.03), False)
    eos_m7_c, _ = make_abpr_transition_eos(1.0, 0.0, 310.0 / 4.0, 0.0, 0.0, 1.0, (14.0, 22.0, 0.03), True)
    str_m7, mm_m7, pc_m7, drop_m7 = check_strict_single_branch(eos_m7_b, 14.0, p_lo=0.5, p_hi=3000.0, ds=0.015)
    e_m7_pk = d_m7['e2'] + (pc_m7 - d_m7['p2']); rat_m7 = (e_m7_pk + pc_m7) / (d_m7['e2'] + d_m7['p2'])
    pq_m7 = pqcd_allowed(d_m7['mu_B_2'] * rat_m7**0.5, ((d_m7['e2'] + d_m7['p2']) / d_m7['mu_B_2']) * rat_m7**0.5, pc_m7)
    r_m7_b = solve_eos_at_masses(eos_m7_b, [1.00, 1.21, 1.40], p_lo=1.5, p_hi=3000.0, n_scan=48, ss_only=True, ds_scan=0.025, ds_tidal=0.012)[0]
    r_m7_c = solve_eos_at_masses(eos_m7_c, [1.00, 1.21, 1.40], p_lo=2.5, p_hi=3000.0, n_scan=48, ss_only=True, ds_scan=0.025, ds_tidal=0.012)[0]
    print(f"       Continuous crossover counterpart (310+3p -> p in [14,22] cs2=0.03 -> 1): M_max={mm_m7:.4f}, strict={str_m7} (drop={drop_m7:.1e}), pQCD={pq_m7}, "
          f"Lam14={r_m7_b[1.40][0]['Lambda']:.1f}, k2(1.0) b={r_m7_b[1.00][0]['k2']:.4f} c={r_m7_c[1.00][0]['k2']:.4f} [BOTH < 0.1457], R(1.21) b={r_m7_b[1.21][0]['R']:.3f} km ({(r_m7_b[1.21][0]['R']-7.0)/0.4:.2f} sigma)")
    assert str_m7 and pq_m7 and r_m7_b[1.00][0]['k2'] < grav_k2_max[1.00] and r_m7_b[1.21][0]['R'] < 8.40

    # 6c. Systematic STRICTLY Seidov-stable two-phase BW MIT-bag scan + smooth stiffening control (dE=0)
    M_scan6 = [0.50, 0.77, 1.00, 1.21, 1.40, 2.00]
    tp_strict_all, tp_de0 = [], []
    for eps_s in [230.0, 260.0, 290.0, 310.0, 340.0, 365.0]:
        ea_uds, _, _ = mit_bag_bw_check(eps_s)
        for pt in [8.0, 22.0, 30.0, 42.0, 70.0]:
            e1 = eps_s + 3.0 * pt
            de_seidov = 0.5 * e1 + 1.5 * pt
            for frac_s in [0.0, 0.75, 0.90, 0.95]:
                de = de_seidov * frac_s
                eb = make_selfbound_two_phase_eos(eps_s, 1.0 / 3.0, pt, de, 1.0, False)
                str_ok, mm, pc_pk, _ = check_strict_single_branch(eb, pt, p_lo=0.8, p_hi=3500.0, ds=0.025)
                if mm < 2.01 or not str_ok:
                    continue
                mu_t = ea_uds * ((e1 + pt) / eps_s)**0.25
                e2 = e1 + de; n2 = (e2 + pt) / mu_t
                rat2 = (e2 + (pc_pk - pt) + pc_pk) / (e2 + pt)
                if not pqcd_allowed(mu_t * rat2**0.5, n2 * rat2**0.5, pc_pk):
                    continue
                rb = solve_eos_at_masses(eb, M_scan6, p_lo=1.2, p_hi=3500.0, n_scan=38, ss_only=True, ds_scan=0.04, ds_tidal=0.018, refine_peak=False)[0]
                if not all(rb[m] for m in M_scan6):
                    continue
                ec = make_selfbound_two_phase_eos(eps_s, 1.0 / 3.0, pt, de, 1.0, True)
                rc = solve_eos_at_masses(ec, M_scan6, p_lo=2.2, p_hi=3500.0, n_scan=38, ss_only=True, ds_scan=0.04, ds_tidal=0.018, refine_peak=False)[0]
                if not all(rc[m] for m in M_scan6):
                    continue
                rec = dict(eps_s=eps_s, pt=pt, de=de, de_seidov=de_seidov, mmax=mm,
                           sb={m: rb[m][0] for m in M_scan6}, sc={m: rc[m][0] for m in M_scan6})
                tp_strict_all.append(rec)
                if de == 0.0:
                    tp_de0.append(rec)

    tp_gw = [r for r in tp_strict_all if 70.0 <= r['sb'][1.40]['Lambda'] <= 580.0]
    print(f"  [6c] Sampled {len(tp_strict_all)} STRICTLY Seidov-stable, single-branch, pQCD-valid two-phase BW MIT-bag EoSs ({len(tp_gw)} with 70<=Lam14<=580, {len(tp_de0)} with dE=0):")
    r14_77_de0_b = min(r['sb'][1.40]['R'] / r['sb'][0.77]['R'] for r in tp_de0)
    r14_77_de0_c = min(r['sc'][1.40]['R'] / r['sc'][0.77]['R'] for r in tp_de0)
    k2_10_de0_c = min(r['sc'][1.00]['k2'] for r in tp_de0)
    print(f"       Smooth stiffening only (dE=0): min R14/R77 bare={r14_77_de0_b:.4f}, crust={r14_77_de0_c:.4f} (both > 1.1026); min k2(1.0) crust={k2_10_de0_c:.4f} (> 0.1457)")
    assert r14_77_de0_c > grav_rat_max[(0.77, 1.40)] and k2_10_de0_c > grav_k2_max[1.00]

    min_r14_77 = min(tp_gw, key=lambda r: r['sb'][1.40]['R'] / r['sb'][0.77]['R'])
    min_r14_50 = min(tp_gw, key=lambda r: r['sc'][1.40]['R'] / r['sc'][0.50]['R'])
    min_r20_50 = min(tp_gw, key=lambda r: r['sb'][2.00]['R'] / r['sb'][0.50]['R'])
    min_k2_10 = min(tp_gw, key=lambda r: r['sc'][1.00]['k2'])
    min_r121_gw = min(tp_gw, key=lambda r: r['sb'][1.21]['R'])
    print(f"       With strictly Seidov-stable FOPT (70<=Lam14<=580, strict single-branch, pQCD-valid):")
    print(f"         min R(1.40)/R(0.77): bare={min_r14_77['sb'][1.40]['R']/min_r14_77['sb'][0.77]['R']:.4f}, crust={min_r14_77['sc'][1.40]['R']/min_r14_77['sc'][0.77]['R']:.4f} [BOTH < {grav_rat_max[(0.77,1.40)]:.4f}] (eps_s={min_r14_77['eps_s']:.0f}, pt={min_r14_77['pt']:.0f}, dE={min_r14_77['de']:.1f})")
    print(f"         min R(1.40)/R(0.50): bare={min_r14_50['sb'][1.40]['R']/min_r14_50['sb'][0.50]['R']:.4f}, crust={min_r14_50['sc'][1.40]['R']/min_r14_50['sc'][0.50]['R']:.4f} [crust < {grav_rat_max[(0.50,1.40)]:.4f}] (eps_s={min_r14_50['eps_s']:.0f}, pt={min_r14_50['pt']:.0f}, dE={min_r14_50['de']:.1f})")
    print(f"         min R(2.00)/R(0.50): bare={min_r20_50['sb'][2.00]['R']/min_r20_50['sb'][0.50]['R']:.4f}, crust={min_r20_50['sc'][2.00]['R']/min_r20_50['sc'][0.50]['R']:.4f} [BOTH < {grav_rat_max[(0.50,2.00)]:.4f}] (eps_s={min_r20_50['eps_s']:.0f}, pt={min_r20_50['pt']:.0f}, dE={min_r20_50['de']:.1f})")
    print(f"         min k2(1.00) unmatched: bare={min_k2_10['sb'][1.00]['k2']:.4f}, crust={min_k2_10['sc'][1.00]['k2']:.4f} [crust < {grav_k2_max[1.00]:.4f}] (eps_s={min_k2_10['eps_s']:.0f}, pt={min_k2_10['pt']:.0f}, dE={min_k2_10['de']:.1f})")
    print(f"         min R(1.21) [70<=Lam14<=580]: bare={min_r121_gw['sb'][1.21]['R']:.3f} km ({(min_r121_gw['sb'][1.21]['R']-7.0)/0.4:.2f} sigma), crust={min_r121_gw['sc'][1.21]['R']:.3f} km (eps_s={min_r121_gw['eps_s']:.0f}, pt={min_r121_gw['pt']:.0f}, dE={min_r121_gw['de']:.1f}, Lam14={min_r121_gw['sb'][1.40]['Lambda']:.1f})")
    assert min_r14_77['sb'][1.40]['R'] / min_r14_77['sb'][0.77]['R'] < grav_rat_max[(0.77, 1.40)]
    assert min_r14_50['sc'][1.40]['R'] / min_r14_50['sc'][0.50]['R'] < grav_rat_max[(0.50, 1.40)]
    assert min_r20_50['sb'][2.00]['R'] / min_r20_50['sb'][0.50]['R'] < grav_rat_max[(0.50, 2.00)]
    assert min_k2_10['sc'][1.00]['k2'] < grav_k2_max[1.00]

    # Exact matched-C check on strictly Seidov-stable MIT2 (eps=290, pt=42, dE=257.4 <= Seidov 271.0) at M=1.40 max-crust
    ec_m290 = make_selfbound_two_phase_eos(290.0, 1.0 / 3.0, 42.0, 257.4, 1.0, True)
    eb_m290 = make_selfbound_two_phase_eos(290.0, 1.0 / 3.0, 42.0, 257.4, 1.0, False)
    str_m290, mm_m290, _, _ = check_strict_single_branch(eb_m290, 42.0, p_lo=0.8, p_hi=3500.0, ds=0.015)
    rc_m290 = solve_eos_at_masses(ec_m290, [1.40], p_lo=2.5, p_hi=3000.0, n_scan=46, ss_only=True)[0][1.40][0]
    g14_m290 = exact_grav_k2_at_C(1.40, rc_m290['C'])
    print(f"         Exact matched-C MIT2 (eps=290, pt=42, dE=257.4, strict={str_m290}, M_max={mm_m290:.3f}) M=1.40 crust: k2={rc_m290['k2']:.4f} < exact DC({rc_m290['C']:.4f})={g14_m290:.4f} (OVERLAP!)")
    assert str_m290 and rc_m290['k2'] < g14_m290

    # 6d. Strictly single-branch (dM/dp_c > 0 everywhere!), stricter BW (E/A_ud >= 934 MeV), pQCD-valid continuous soft-layer ABPR audits
    print("  [6d] Strictly single-branch continuous soft-layer ABPR audits (exact matched-C DC interpolation, E/A_ud >= 934 MeV):")
    # (i) ABPR SL-5: breaks R14/R77, R14/R50, R20/R50 (ALL bare & crust!), ultra-low-mass R(0.30) bare & R(0.20) crust, & hits HESS median!
    B_min_85 = (E_FE56 / (1.0 + 2.0**(4.0 / 3.0))**0.75)**4 * (c_conv * 0.85 / (4.0 * math.pi**2))
    eos_ul_b, d_ul = make_abpr_transition_eos(0.85, -30000.0, B_min_85 * 1.02, 0.0, 0.0, 1.0, (10.0, 22.0, 0.04), False)
    eos_ul_c, _ = make_abpr_transition_eos(0.85, -30000.0, B_min_85 * 1.02, 0.0, 0.0, 1.0, (10.0, 22.0, 0.04), True)
    str_ul, mm_ul, pc_ul, drop_ul = check_strict_single_branch(eos_ul_b, 10.0, p_lo=0.4, p_hi=3500.0, ds=0.015)
    e_ul_pk = d_ul['e2'] + (pc_ul - d_ul['p2']); rat_ul = (e_ul_pk + pc_ul) / (d_ul['e2'] + d_ul['p2'])
    pq_ul = pqcd_allowed(d_ul['mu_B_2'] * rat_ul**0.5, ((d_ul['e2'] + d_ul['p2']) / d_ul['mu_B_2']) * rat_ul**0.5, pc_ul)
    r_ul_b = solve_eos_at_masses(eos_ul_b, [0.20, 0.30, 0.50, 0.77, 1.40, 2.00], p_lo=0.5, p_hi=3500.0, n_scan=48, ss_only=True)[0]
    r_ul_c = solve_eos_at_masses(eos_ul_c, [0.20, 0.30, 0.50, 0.77, 1.40, 2.00], p_lo=1.5, p_hi=3500.0, n_scan=48, ss_only=True)[0]
    print(f"       Low-eps_s ABPR soft-layer (a4=0.85, a2=-30000, eps_s={d_ul['eps_s']:.1f}, E/A_ud={d_ul['E_A_ud']:.1f}>=934, p in [10,22] cs2=0.04 -> 1):")
    print(f"         strict={str_ul} (drop={drop_ul:.1e}), pQCD={pq_ul}, M_max={mm_ul:.3f}, Lam14={r_ul_b[1.40][0]['Lambda']:.1f} (<=580)")
    print(f"         R14/R77 b={r_ul_b[1.40][0]['R']/r_ul_b[0.77][0]['R']:.4f} c={r_ul_c[1.40][0]['R']/r_ul_c[0.77][0]['R']:.4f} | "
          f"R14/R50 b={r_ul_b[1.40][0]['R']/r_ul_b[0.50][0]['R']:.4f} c={r_ul_c[1.40][0]['R']/r_ul_c[0.50][0]['R']:.4f} | "
          f"R20/R50 b={r_ul_b[2.00][0]['R']/r_ul_b[0.50][0]['R']:.4f} c={r_ul_c[2.00][0]['R']/r_ul_c[0.50][0]['R']:.4f}")
    print(f"         R(0.30) bare={r_ul_b[0.30][0]['R']:.3f} km (>7.522!), R(0.20) crust={r_ul_c[0.20][0]['R']:.3f} km (>8.148!), R(0.77) bare={r_ul_b[0.77][0]['R']:.3f} km, crust={r_ul_c[0.77][0]['R']:.3f} km")
    assert d_ul['bw_valid'] and d_ul['E_A_ud'] >= 934.0 and str_ul and pq_ul and r_ul_b[1.40][0]['Lambda'] <= 580.0
    assert r_ul_b[1.40][0]['R'] / r_ul_b[0.50][0]['R'] < grav_rat_max[(0.50, 1.40)]
    assert r_ul_b[0.30][0]['R'] > floors[2.01][1][0.30]['R'] and r_ul_c[0.20][0]['R'] > floors[2.01][1][0.20]['R']

    # (ii) High-eps_s CFL ABPR + low-p soft layer approaching R_min^lin(1.21) on a STRICT single branch
    B_max_85_cfl = K_q * (0.85 * mu_fe**4 - (-30000.0) * mu_fe**2)
    eos_xte_b, d_xte = make_abpr_transition_eos(0.85, -30000.0, B_max_85_cfl * 0.995, 0.0, 0.0, 1.0, (1.0, 8.0, 0.03), False)
    eos_xte_c, _ = make_abpr_transition_eos(0.85, -30000.0, B_max_85_cfl * 0.995, 0.0, 0.0, 1.0, (1.0, 8.0, 0.03), True)
    str_xte, mm_xte, pc_xte, drop_xte = check_strict_single_branch(eos_xte_b, 1.0, p_lo=0.4, p_hi=3500.0, ds=0.015)
    e_xte_pk = d_xte['e2'] + (pc_xte - d_xte['p2']); rat_xte = (e_xte_pk + pc_xte) / (d_xte['e2'] + d_xte['p2'])
    pq_xte = pqcd_allowed(d_xte['mu_B_2'] * rat_xte**0.5, ((d_xte['e2'] + d_xte['p2']) / d_xte['mu_B_2']) * rat_xte**0.5, pc_xte)
    r_xte_b = solve_eos_at_masses(eos_xte_b, [1.21, 1.40], p_lo=1.0, p_hi=3500.0, n_scan=46, ss_only=True)[0]
    r_xte_c = solve_eos_at_masses(eos_xte_c, [1.21, 1.40], p_lo=2.0, p_hi=3500.0, n_scan=46, ss_only=True)[0]
    print(f"       High-eps_s CFL ABPR soft-layer (a4=0.85, a2=-30000, eps_s={d_xte['eps_s']:.1f}, p in [1,8] cs2=0.03 -> 1): strict={str_xte} (drop={drop_xte:.1e}), pQCD={pq_xte}, M_max={mm_xte:.3f}")
    print(f"         R(1.21) bare={r_xte_b[1.21][0]['R']:.3f} km ({(r_xte_b[1.21][0]['R']-7.0)/0.4:.2f} sigma), crust={r_xte_c[1.21][0]['R']:.3f} km ({(r_xte_c[1.21][0]['R']-7.0)/0.4:.2f} sigma), Lam14={r_xte_b[1.40][0]['Lambda']:.1f}")
    assert d_xte['bw_valid'] and str_xte and pq_xte and mm_xte >= 2.01 and r_xte_b[1.21][0]['R'] < 8.05

    # (iii) Continuous soft-layer ABPR breaking EXACT matched-C k2(M, C) across M=0.77 (crust), 1.00 & 1.40 (bare & crust)!
    B_min_55 = (E_FE56 / (1.0 + 2.0**(4.0 / 3.0))**0.75)**4 * (c_conv * 0.55 / (4.0 * math.pi**2))
    eos_sl_b, d_sl = make_abpr_transition_eos(0.55, -30000.0, B_min_55 * 1.018, 0.0, 0.0, 1.0, (2.5, 22.0, 0.045), False)
    eos_sl_c, _ = make_abpr_transition_eos(0.55, -30000.0, B_min_55 * 1.018, 0.0, 0.0, 1.0, (2.5, 22.0, 0.045), True)
    str_sl, mm_sl, pc_sl, drop_sl = check_strict_single_branch(eos_sl_b, 2.5, p_lo=0.4, p_hi=3500.0, ds=0.015)
    e_sl_pk = d_sl['e2'] + (pc_sl - d_sl['p2']); rat_sl = (e_sl_pk + pc_sl) / (d_sl['e2'] + d_sl['p2'])
    pq_sl = pqcd_allowed(d_sl['mu_B_2'] * rat_sl**0.5, ((d_sl['e2'] + d_sl['p2']) / d_sl['mu_B_2']) * rat_sl**0.5, pc_sl)
    r_sl_b = solve_eos_at_masses(eos_sl_b, [0.50, 0.77, 1.00, 1.40], p_lo=0.5, p_hi=3500.0, n_scan=52, ss_only=True)[0]
    r_sl_c = solve_eos_at_masses(eos_sl_c, [0.50, 0.77, 1.00, 1.40], p_lo=1.5, p_hi=3500.0, n_scan=52, ss_only=True)[0]
    print(f"       Matched-C soft-layer ABPR (a4=0.55, a2=-30000, eps_s={d_sl['eps_s']:.1f}, E/A_ud={d_sl['E_A_ud']:.1f}>=934, p in [2.5,22] cs2=0.045 -> 1):")
    print(f"         strict={str_sl} (drop={drop_sl:.1e}), pQCD={pq_sl}, M_max={mm_sl:.3f}, Lam14={r_sl_b[1.40][0]['Lambda']:.0f}")
    for m_k in [0.50, 0.77, 1.00, 1.40]:
        sb_m, sc_m = r_sl_b[m_k][0], r_sl_c[m_k][0]
        gb_m, gc_m = exact_grav_k2_at_C(m_k, sb_m['C']), exact_grav_k2_at_C(m_k, sc_m['C'])
        print(f"         M={m_k:.2f}: bare k2={sb_m['k2']:.4f} vs exact_DC(C={sb_m['C']:.4f})={gb_m:.4f} (rat={sb_m['k2']/gb_m:.2f}) | "
              f"crust k2={sc_m['k2']:.4f} vs exact_DC(C={sc_m['C']:.4f})={gc_m:.4f} (rat={sc_m['k2']/gc_m:.2f})")
    assert d_sl['bw_valid'] and d_sl['E_A_ud'] >= 934.0 and str_sl and pq_sl and mm_sl >= 2.01
    assert r_sl_c[0.77][0]['k2'] < exact_grav_k2_at_C(0.77, r_sl_c[0.77][0]['C'])
    assert r_sl_b[1.00][0]['k2'] < exact_grav_k2_at_C(1.00, r_sl_b[1.00][0]['C'])
    assert r_sl_b[1.40][0]['k2'] < exact_grav_k2_at_C(1.40, r_sl_b[1.40][0]['C'])

    # -------------------------------------------------------------------------
    # SUITE 7: Published Observational Posterior Audit (HESS J1731-347 + NICER 2019-2026)
    # -------------------------------------------------------------------------
    print("\n[SUITE 7] EoS-Prior-Independent Posterior Audit: HESS J1731-347 & NICER Pulsars (2019-2026)")
    M_h_grid = [0.45, 0.60, 0.77, 0.95, 1.15]
    M2_obs = [1.42, 1.44, 2.08]
    de_s = np.linspace(0.0, 455.0, 16)
    dc_s7 = []
    for de in de_s:
        st, _, _, _ = solve_eos_at_masses(make_grav_direct_causal_eos('soft', delta_eps=float(de)), M_h_grid + M2_obs, p_lo=1.0, p_hi=3000.0, n_scan=44)
        dc_s7.append({m: st[m][0]['R'] for m in M_h_grid + M2_obs if st[m]})

    def fit_s7(M2):
        aa, bb = [], []
        for M1 in M_h_grid:
            xs = [d[M1] for d in dc_s7 if M1 in d and M2 in d]
            ys = [d[M2] for d in dc_s7 if M1 in d and M2 in d]
            c = np.polyfit(xs, ys, 1)
            aa.append(c[0]); bb.append(c[1])
        return np.array(aa), np.array(bb)

    a142, b142 = fit_s7(1.42)
    a144, b144 = fit_s7(1.44)
    a208, b208 = fit_s7(2.08)
    x_142 = np.array([d[1.42] for d in dc_s7 if 1.42 in d and 2.08 in d])
    y_208 = np.array([d[2.08] for d in dc_s7 if 1.42 in d and 2.08 in d])
    c_208_142 = np.polyfit(x_142, y_208, 1)
    print(f"  Direct-causal ceiling for J0740 vs J0437: R(2.08) <=~ {c_208_142[0]:.4f}*R(1.42) + ({c_208_142[1]:+.4f}) km")

    rng_mc = np.random.default_rng(2026)
    N_mc = 200000

    def split_norm_z(z, med, sp, sm):
        return med + np.where(z >= 0, z * sp, z * sm)

    R_0437 = split_norm_z(rng_mc.standard_normal(N_mc), 11.36, 0.95, 0.63)          # Choudhury et al. (2024), M=1.418
    R_0614_m25 = split_norm_z(rng_mc.standard_normal(N_mc), 10.29, 1.01, 0.86)      # Mauviard et al. (2025), M=1.44
    R_0614_m26 = split_norm_z(rng_mc.standard_normal(N_mc), 11.157, 1.608, 1.274)   # Miller et al. (2026, Table 5), M=1.436
    R_0030 = split_norm_z(rng_mc.standard_normal(N_mc), 13.02, 1.24, 1.06)          # Miller et al. (2019), M=1.44
    R_0740_16 = split_norm_z(rng_mc.standard_normal(N_mc), 12.76, 1.49, 1.02)       # Dittmann et al. (2024, R<16 km), M=2.08
    R_0740_full = split_norm_z(rng_mc.standard_normal(N_mc), 12.92, 2.09, 1.13)     # Dittmann et al. (2024, unrestricted), M=2.08

    M_fl = np.array([0.30, 0.40, 0.50, 0.60, 0.77, 1.00, 1.21, 1.40])
    R_fl_201 = np.array([floors[2.01][1][m]['R'] for m in M_fl])
    R_fl_224 = np.array([floors[2.24][1][m]['R'] for m in M_fl])

    z_m_base = rng_mc.standard_normal(N_mc)
    z_r_ind = rng_mc.standard_normal(N_mc)
    for rho_mr, tag_rho in [(0.0, "uncorrelated rho=0.0"), (0.70, "correlated rho=0.70")]:
        z_r = rho_mr * z_m_base + math.sqrt(1.0 - rho_mr**2) * z_r_ind
        M_h = np.clip(split_norm_z(z_m_base, 0.77, 0.20, 0.17), 0.45, 1.15)
        R_h = split_norm_z(z_r, 10.40, 0.86, 0.78)
        p_below_201 = float(np.mean(R_h < np.interp(M_h, M_fl, R_fl_201)))
        p_below_224 = float(np.mean(R_h < np.interp(M_h, M_fl, R_fl_224)))
        R142_ceil = np.interp(M_h, M_h_grid, a142) * R_h + np.interp(M_h, M_h_grid, b142)
        R144_ceil = np.interp(M_h, M_h_grid, a144) * R_h + np.interp(M_h, M_h_grid, b144)
        R208_ceil = np.interp(M_h, M_h_grid, a208) * R_h + np.interp(M_h, M_h_grid, b208)
        s_0437 = float(np.mean(R_0437 <= R142_ceil))
        s_0614_m25 = float(np.mean(R_0614_m25 <= R144_ceil))
        s_0614_m26 = float(np.mean(R_0614_m26 <= R144_ceil))
        s_0030 = float(np.mean(R_0030 <= R144_ceil))
        s_0740_16 = float(np.mean(R_0740_16 <= R208_ceil))
        s_0740_full = float(np.mean(R_0740_full <= R208_ceil))
        s_triple = float(np.mean((R_0437 <= R142_ceil) & (R_0740_16 <= R208_ceil) & (R_0740_16 <= c_208_142[0] * R_0437 + c_208_142[1])))
        print(f"  HESS J1731-347 ({tag_rho}): P(R < R_min^grav) = {p_below_201*100:.3f}% (M_TOV>=2.01), {p_below_224*100:.3f}% (M_TOV>=2.24)")
        print(f"    HESS + J0437(1.42): {s_0437*100:5.2f}% | + J0614(Mauviard+25): {s_0614_m25*100:5.2f}% | + J0614(Miller+26 T5): {s_0614_m26*100:5.2f}% | + J0030(1.44): {s_0030*100:5.2f}%")
        print(f"    HESS + J0740(R<16): {s_0740_16*100:5.2f}% | + J0740(full): {s_0740_full*100:5.2f}% | Joint triple (exact 2.08/1.42): {s_triple*100:5.2f}%")
        assert p_below_201 < 0.005 and 0.05 < s_triple < 0.15

    elapsed = time.time() - t_start
    print("\n" + "=" * 80)
    print(f"ALL 7 VERIFICATION SUITES PASSED (0 failures) in {elapsed:.1f} s")
    print("=" * 80)


if __name__ == "__main__":
    main()
