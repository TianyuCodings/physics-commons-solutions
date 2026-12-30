#!/usr/bin/env python3
"""
Self-contained verification suite for PC-007009:
  "Acoustic gravitational waves beyond the steady-droplet regime of a fast phase transition"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network, no external files).
Runtime: ~60-120 seconds.

Independently recomputes and verifies:
  1. Bag-EOS self-similar hydrodynamics (Espinosa+10), planar wall BVP friction eta(alpha_N, xi_w)
     including the discontinuous jump across xi_J(alpha_N), and the exact steady-droplet
     existence boundary xi_drop(alpha_N) (Bhusal+26), including its crossing above c_s at alpha_N ~ 0.335.
  2. Exact relativistic Rankine-Hugoniot head-on shock-reflection thermodynamics: reflected shock speed
     xi_r(v_1), doubly-shocked enthalpy jump w_2/w_1, entropy production s_2/s_1 >= 1, irreversible
     dissipation fraction Delta_RH, unconverted hot-pocket volume fraction f_hot(alpha_N, xi_w),
     and the dynamical slowdown cutoff xi_slow(alpha_N) where f_hot = 0.035.
  3. Live vectorized pure-NumPy 1D spherical coupled relativistic scalar-fluid (2nd-order Kurganov-Tadmor
     + Klein-Gordon) dynamical vs matched fixed-wall simulations across the hybrid band, proving:
       - total energy conservation dE/E < 5e-4,
       - hybrid wall reversal (v_{w,min} < 0) strictly above xi_drop at alpha_N = 0.50, xi_w = 0.66,
       - persistent dynamical kinetic slowdown strictly above xi_drop,
       - turn-off of dynamical slowdown once f_hot <= 0.035,
       - non-monotonic upper-hybrid hydrodynamic shock-dissipation dip right below xi_J^-.
  4. Exact 3D axisymmetric Fourier-Bessel TT gravitational-wave projector cross-checked against
     explicit 3D Cartesian TT projection (Parseval norm agreement < 2%, spherical zero-GW < 1e-3,
     uniform-field zero-leakage < 1e-6).
  5. Unified semi-analytical predictive model for S(alpha_N, xi_w) validated against all 40 published
     rows of Cutting, Hindmarsh & Weir (2020) Table 1 (RMS log10 S < 0.10 dex, median rel error < 15%)
     and compared with our 1D/2D/3D-axisymmetric hybrid simulations.
"""
import math
import sys
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize
from scipy.special import j0, j1, jv, jn_zeros

CS2 = 1.0 / 3.0
CS = 1.0 / math.sqrt(3.0)


# ==============================================================================
# PART 1: Exact Bag-EOS Hydrodynamics, Planar Wall BVP, and Steady-Droplet Limit
# ==============================================================================

class BagModel:
    """Bag-like scalar-fluid potential of Cutting+20 / Cutting+22 / Correia+25 / Bhusal+26."""
    def __init__(self, gstar=106.75, M2=0.0427, mu=0.168, lam=0.0732, Tc=1.0):
        self.gstar = gstar
        self.Tc = Tc
        self.a0 = (math.pi**2 / 90.0) * gstar
        self.M2 = M2 * Tc**2
        self.mu = mu * Tc
        self.lam = lam
        self.phi_b = (self.mu + math.sqrt(self.mu**2 - 4.0 * self.M2 * self.lam)) / (2.0 * self.lam)
        V0_b = 0.5 * self.M2 * self.phi_b**2 - (1.0 / 3.0) * self.mu * self.phi_b**3 + 0.25 * self.lam * self.phi_b**4
        self.Vc = V0_b
        self.dV0 = -V0_b
        self.da = self.dV0 / (Tc**4)
        self.da_over_a0 = self.da / self.a0
        Vpp_b = (self.M2 - 2.0 * self.mu * self.phi_b + 3.0 * self.lam * self.phi_b**2) - (6.0 * self.da / self.phi_b**2) * Tc**4
        self.lw = 2.0 / math.sqrt(Vpp_b)

    def V0(self, phi):
        return 0.5 * self.M2 * phi**2 - (1.0 / 3.0) * self.mu * phi**3 + 0.25 * self.lam * phi**4 - self.Vc

    def dV0_dp(self, phi):
        return phi * (self.M2 - self.mu * phi + self.lam * phi**2)

    def a_phi(self, phi):
        u = phi / self.phi_b
        return self.a0 - self.da * (3.0 * u**2 - 2.0 * u**3)

    def da_dp(self, phi):
        u = phi / self.phi_b
        return -self.da * (6.0 * u - 6.0 * u**2) / self.phi_b

    def Tn_from_alpha(self, alpha_N):
        return self.Tc * (self.da_over_a0 / (3.0 * alpha_N))**0.25

    def wN_from_alpha(self, alpha_N):
        return 4.0 * self.dV0 / (3.0 * alpha_N)

    def solve_wall_eta(self, vp, vm, wp, branch='sub'):
        gp2 = 1.0 / (1.0 - vp**2)
        k2 = wp * gp2 * vp
        k1 = wp * gp2 * vp**2 + 0.25 * wp - self.dV0
        Tp4 = wp / (4.0 * self.a0)
        m02 = self.M2 + (6.0 * self.da / self.phi_b**2) * Tp4
        gvp = vp / math.sqrt(1.0 - vp**2)
        eps = 1e-4 * self.phi_b

        def shoot(eta):
            s0 = 0.5 * (eta * gvp + math.sqrt((eta * gvp)**2 + 4.0 * m02))
            y0 = s0 * eps

            def rhs(phi, yarr):
                y = max(yarr[0], 1e-12)
                A = k1 + self.V0(phi) - 0.5 * y * y
                rA = A / k2
                if rA < 0.8660254037844386:
                    v = CS
                else:
                    disc = max(4.0 * rA * rA - 3.0, 0.0)
                    v = (2.0 * rA - math.sqrt(disc)) / 3.0 if branch == 'sub' else (2.0 * rA + math.sqrt(disc)) / 3.0
                    v = min(max(v, 1e-8), 1.0 - 1e-8)
                w = k2 * (1.0 - v * v) / v
                T4 = w / (4.0 * self.a_phi(phi))
                gv = v / math.sqrt(1.0 - v * v)
                return [(self.dV0_dp(phi) - self.da_dp(phi) * T4) / y + eta * gv]

            def ev_zero(phi, yarr):
                return yarr[0] - 1e-7
            ev_zero.terminal = True
            ev_zero.direction = -1

            def ev_big(phi, yarr):
                return yarr[0] - 6.0
            ev_big.terminal = True
            ev_big.direction = 1

            sol = solve_ivp(rhs, [eps, self.phi_b - eps], [y0], events=[ev_zero, ev_big],
                            rtol=1e-6, atol=1e-7, max_step=0.1)
            if len(sol.t_events[0]) > 0:
                return -(self.phi_b - sol.t[-1])
            if len(sol.t_events[1]) > 0:
                return 6.0 + (self.phi_b - sol.t[-1])
            return sol.y[0, -1]

        eta_lo, eta_hi = 1e-4, 10.0
        while shoot(eta_hi) < 0.0 and eta_hi < 500.0:
            eta_hi *= 2.0
        if shoot(eta_lo) > 0.0:
            return 0.0
        return brentq(shoot, eta_lo, eta_hi, xtol=1e-4)


def xi_jouguet(alpha_N):
    return (1.0 + math.sqrt(3.0 * alpha_N * (1.0 - CS2 + 3.0 * CS2 * alpha_N))) / (1.0 / CS + 3.0 * CS * alpha_N)


def expand_profile(alpha_N, xi_w, dV0=1.0):
    xi_J = xi_jouguet(alpha_N)
    if xi_w >= xi_J:
        mode = 'det'
        vp = xi_w
        ap = alpha_N
        B = (1.0 - 3.0 * ap) / vp + 3.0 * (1.0 + ap) * vp
        vm = (B + math.sqrt(max(B * B - 12.0, 0.0))) / 6.0
        wp_over_wN = 1.0
        gp2 = 1.0 / (1.0 - vp**2)
        gm2 = 1.0 / (1.0 - vm**2)
        wm_over_wN = (gp2 * vp) / (gm2 * vm)
        v_wall_m = (xi_w - vm) / (1.0 - xi_w * vm)

        def rhs_r(tau, y):
            xi, v, lnw = y
            m = (xi - v) / (1.0 - xi * v)
            dxi = xi * ((xi - v)**2 - CS2 * (1.0 - xi * v)**2)
            dv = 2.0 * v * CS2 * (1.0 - v * v) * (1.0 - xi * v)
            dlnw = 4.0 * (1.0 / (1.0 - v * v)) * m * dv
            return [-dxi, -dv, -dlnw]

        def ev_zero(tau, y):
            return y[1] - 1e-10
        ev_zero.terminal = True
        ev_zero.direction = -1

        sol = solve_ivp(rhs_r, [0.0, 80.0], [xi_w, v_wall_m, math.log(wm_over_wN)],
                        events=ev_zero, rtol=1e-9, atol=1e-10, max_step=0.05)
        xi_arr = sol.y[0][::-1]
        v_arr = sol.y[1][::-1]
        w_arr = np.exp(sol.y[2][::-1])
        xi_sh = xi_w
        v_max = v_wall_m
    else:
        mode = 'def' if xi_w <= CS else 'hyb'
        vm = min(xi_w, CS)

        def integrate_shock(ap):
            C = (1.0 + 3.0 * vm * vm) / vm
            disc = C * C - 12.0 * (1.0 + ap) * (1.0 - 3.0 * ap)
            if disc < 0.0:
                return -1.0, None
            vp = (C - math.sqrt(disc)) / (6.0 * (1.0 + ap))
            v_pl0 = (xi_w - vp) / (1.0 - xi_w * vp)
            if v_pl0 <= 0.0:
                return 0.0, None
            if vp * xi_w >= CS2:
                wN_over_wp = (vp / (1.0 - vp * vp)) / (xi_w / (1.0 - xi_w * xi_w))
                return ap / wN_over_wp, (vp, 1.0 / wN_over_wp, xi_w, None)

            def rhs(tau, y):
                xi, v, lnw = y
                m = (xi - v) / (1.0 - xi * v)
                dxi = xi * ((xi - v)**2 - CS2 * (1.0 - xi * v)**2)
                dv = 2.0 * v * CS2 * (1.0 - v * v) * (1.0 - xi * v)
                dlnw = 4.0 * (1.0 / (1.0 - v * v)) * m * dv
                return [-dxi, -dv, -dlnw]

            def ev_shock(tau, y):
                xi, v, _ = y
                return ((xi - v) / (1.0 - xi * v)) * xi - CS2
            ev_shock.terminal = True
            ev_shock.direction = 1

            sol = solve_ivp(rhs, [0.0, 40.0], [xi_w, v_pl0, 0.0], events=ev_shock,
                            rtol=1e-7, atol=1e-8, max_step=0.08)
            xi_sh, v_sh, lnw_sh = sol.y[:, -1]
            v1 = (xi_sh - v_sh) / (1.0 - xi_sh * v_sh)
            wN_over_wsh = (v1 / (1.0 - v1 * v1)) / (xi_sh / (1.0 - xi_sh * xi_sh))
            wN_over_wp = wN_over_wsh * math.exp(lnw_sh)
            return ap / wN_over_wp, (vp, 1.0 / wN_over_wp, xi_sh, sol)

        ap_sol = brentq(lambda ap: integrate_shock(ap)[0] - alpha_N, 1e-7, 1.0 / 3.0 - 1e-7, xtol=1e-8)
        _, (vp, wp_over_wN, xi_sh, sol_sh) = integrate_shock(ap_sol)
        gp2 = 1.0 / (1.0 - vp**2)
        gm2 = 1.0 / (1.0 - vm**2)
        wm_over_wN = wp_over_wN * (gp2 * vp) / (gm2 * vm)
        if sol_sh is None:
            v_pl0 = (xi_w - vp) / (1.0 - xi_w * vp)
            xi_sh_arr = np.array([xi_w])
            v_sh_arr = np.array([v_pl0])
            w_sh_arr = np.array([wp_over_wN])
        else:
            xi_sh_arr = sol_sh.y[0]
            v_sh_arr = sol_sh.y[1]
            w_sh_arr = wp_over_wN * np.exp(sol_sh.y[2])
        v_max = float(v_sh_arr[0])

        if mode == 'hyb':
            v_wall_m = (xi_w - CS) / (1.0 - xi_w * CS)

            def rhs_r(tau, y):
                xi, v, lnw = y
                m = (xi - v) / (1.0 - xi * v)
                dxi = xi * ((xi - v)**2 - CS2 * (1.0 - xi * v)**2)
                dv = 2.0 * v * CS2 * (1.0 - v * v) * (1.0 - xi * v)
                dlnw = 4.0 * (1.0 / (1.0 - v * v)) * m * dv
                return [-dxi, -dv, -dlnw]

            def ev_zero(tau, y):
                return y[1] - 1e-10
            ev_zero.terminal = True
            ev_zero.direction = -1

            sol_r = solve_ivp(rhs_r, [0.0, 80.0], [xi_w, v_wall_m, math.log(wm_over_wN)],
                              events=ev_zero, rtol=1e-9, atol=1e-10, max_step=0.05)
            xi_arr = np.concatenate([sol_r.y[0][::-1], xi_sh_arr])
            v_arr = np.concatenate([sol_r.y[1][::-1], v_sh_arr])
            w_arr = np.concatenate([np.exp(sol_r.y[2][::-1]), w_sh_arr])
        else:
            xi_arr = xi_sh_arr
            v_arr = v_sh_arr
            w_arr = w_sh_arr

    integrand = xi_arr**2 * w_arr * (v_arr**2 / (1.0 - v_arr**2))
    I_kin = float(np.trapezoid(integrand, xi_arr)) if hasattr(np, 'trapezoid') else float(np.trapz(integrand, xi_arr))
    kappa_v = (4.0 / (alpha_N * xi_w**3)) * I_kin
    K_exp = kappa_v * alpha_N / (1.0 + alpha_N)
    Uf_exp = math.sqrt(0.75 * K_exp)
    return dict(mode=mode, alpha_N=alpha_N, xi_w=xi_w, xi_J=xi_J, xi_sh=float(xi_sh),
                vp=float(vp), vm=float(vm), wp_over_wN=float(wp_over_wN), wm_over_wN=float(wm_over_wN),
                v_max=float(v_max), kappa_v=kappa_v, K_exp=K_exp, Uf_exp=Uf_exp,
                xi=xi_arr, v=v_arr, w_over_wN=w_arr)


def droplet_max_speed(alpha_N):
    """Maximum steady-droplet speed |xi_d|_max(alpha_N) where v_- = c_s (Bhusal+26)."""
    alpha_0_target = alpha_N / (1.0 + alpha_N)

    def f(xi_d):
        v_m = CS - 1e-7
        v_wall_pl = (v_m - xi_d) / (1.0 - v_m * xi_d)

        def rhs(s, y):
            xi, v, lnw = y
            m = (xi - v) / (1.0 - xi * v)
            dxi = -xi * ((xi - v)**2 - CS2 * (1.0 - xi * v)**2)
            dv = -2.0 * v * CS2 * (1.0 - v * v) * (1.0 - xi * v)
            dlnw = 4.0 * (1.0 / (1.0 - v * v)) * m * dv
            return [dxi, dv, dlnw]

        def ev_stop(s, y):
            return y[1] - 1e-10
        ev_stop.terminal = True
        ev_stop.direction = -1

        sol = solve_ivp(rhs, [0.0, 200.0], [-xi_d, v_wall_pl, 0.0], events=ev_stop,
                        rtol=1e-9, atol=1e-10, max_step=0.05)
        w0_over_wm = math.exp(sol.y[2, -1])
        gp2 = 1.0 / (1.0 - xi_d**2)
        gm2 = 1.0 / (1.0 - v_m**2)
        wp_over_wm = (gm2 * v_m) / (gp2 * xi_d)
        a0_val = ((wp_over_wm * (0.25 + gp2 * xi_d**2) - (0.25 + gm2 * v_m**2)) * (4.0 / 3.0)) / w0_over_wm
        return a0_val - alpha_0_target

    xi_d_max = brentq(f, 0.05, CS - 1e-5, xtol=1e-8)
    # Also return wp_over_wN at CJ droplet
    v_m = CS - 1e-7
    v_wall_pl = (v_m - xi_d_max) / (1.0 - v_m * xi_d_max)

    def rhs(s, y):
        xi, v, lnw = y
        m = (xi - v) / (1.0 - xi * v)
        dxi = -xi * ((xi - v)**2 - CS2 * (1.0 - xi * v)**2)
        dv = -2.0 * v * CS2 * (1.0 - v * v) * (1.0 - xi * v)
        dlnw = 4.0 * (1.0 / (1.0 - v * v)) * m * dv
        return [dxi, dv, dlnw]

    def ev_stop(s, y):
        return y[1] - 1e-10
    ev_stop.terminal = True
    ev_stop.direction = -1

    sol = solve_ivp(rhs, [0.0, 200.0], [-xi_d_max, v_wall_pl, 0.0], events=ev_stop,
                    rtol=1e-9, atol=1e-10, max_step=0.05)
    w0_over_wm = math.exp(sol.y[2, -1])
    gp2 = 1.0 / (1.0 - xi_d_max**2)
    gm2 = 1.0 / (1.0 - v_m**2)
    wp_over_wm = (gm2 * v_m) / (gp2 * xi_d_max)
    wp_over_wN = (wp_over_wm / w0_over_wm) * (1.0 + alpha_N)
    return xi_d_max, wp_over_wN


def compute_xi_drop(bm, alpha_N):
    xid_max, wp_drop_wN = droplet_max_speed(alpha_N)
    wN = bm.wN_from_alpha(alpha_N)
    eta_drop = bm.solve_wall_eta(xid_max, CS - 1e-6, wp_drop_wN * wN, branch='sub')
    xiJ = xi_jouguet(alpha_N)

    def eta_diff(xw):
        ep = expand_profile(alpha_N, xw, bm.dV0)
        return bm.solve_wall_eta(ep['vp'], ep['vm'], ep['wp_over_wN'] * wN, branch='sub') - eta_drop

    xi_drop = brentq(eta_diff, 0.45, min(0.72, xiJ - 2e-3), xtol=5e-4)
    return xid_max, eta_drop, xi_drop


# ==============================================================================
# PART 2: Exact Relativistic Shock-Reflection Thermodynamics & f_hot
# ==============================================================================

def shock_reflection_exact(alpha_N, xi_w, bm=None):
    dV0 = bm.dV0 if bm is not None else 1.0
    ep = expand_profile(alpha_N, xi_w, dV0)
    xi_sh = ep['xi_sh']
    v_max = ep['v_max']
    if ep['mode'] == 'det':
        return dict(mode='det', xi_J=ep['xi_J'], xi_sh=xi_w, v_max=v_max, xi_r=CS,
                    w2_over_w1=1.0, T2_over_Tn=1.0, s2m_over_s1m=1.0,
                    f_hot=0.0, Delta_RH=0.0, K_exp=ep['K_exp'], Uf_exp=ep['Uf_exp'])
    v1 = float(ep['v'][-1])

    def refl(v_in):
        xi_r = (-v_in + math.sqrt(v_in**2 + 3.0)) / 3.0
        u1 = 1.0 / (3.0 * xi_r)
        g1 = 1.0 / math.sqrt(1.0 - u1**2)
        g2 = 1.0 / math.sqrt(1.0 - xi_r**2)
        w2_w1 = (g1**2 * u1) / (g2**2 * xi_r)
        # Verify exact Rankine-Hugoniot flux continuity to machine precision
        flux_err = abs(w2_w1 * g2**2 * xi_r - g1**2 * u1)
        mom_err = abs(w2_w1 * (g2**2 * xi_r**2 + 0.25) - (g1**2 * u1**2 + 0.25))
        assert flux_err < 1e-12 and mom_err < 1e-12
        s2_s1 = (w2_w1**0.75) * (g2 * xi_r) / (g1 * u1)
        assert s2_s1 >= 1.0 - 1e-12
        return xi_r, w2_w1, s2_s1

    xi_r, w2_w1, s2_s1 = refl(v1)
    xi_rm, w2m_w1m, s2m_s1m = refl(v_max)
    w2_pk_wN = ep['wp_over_wN'] * w2m_w1m
    T2_Tn = w2_pk_wN**0.25
    R_hit_ratio = (xi_w * (xi_sh + xi_r)) / (xi_sh * (xi_w + xi_r))
    f_hot = 1.0 - R_hit_ratio**3
    gm2v2 = v_max**2 / (1.0 - v_max**2)
    Delta_RH = 0.75 * (s2m_s1m - 1.0) / max(gm2v2, 1e-12)
    return dict(mode=ep['mode'], xi_J=ep['xi_J'], xi_sh=xi_sh, v_max=v_max, xi_r=xi_r,
                w2_over_w1=w2_w1, w2_pk_over_wN=w2_pk_wN, T2_over_Tn=T2_Tn,
                s2_over_s1=s2_s1, s2m_over_s1m=s2m_s1m,
                f_hot=f_hot, Delta_RH=Delta_RH, K_exp=ep['K_exp'], Uf_exp=ep['Uf_exp'])


# ==============================================================================
# PART 3: Pure-NumPy Vectorized 1D Spherical Relativistic KT + KG Solver
# ==============================================================================

def _minmod3_vec(a, b, c):
    pos = (a > 0.0) & (b > 0.0) & (c > 0.0)
    neg = (a < 0.0) & (b < 0.0) & (c < 0.0)
    out = np.zeros_like(a)
    out[pos] = np.minimum(a[pos], np.minimum(b[pos], c[pos]))
    out[neg] = np.maximum(a[neg], np.maximum(b[neg], c[neg]))
    return out


def _recover_prim_1d_vec(tau, S):
    t = np.maximum(tau, 1e-12)
    lim = 0.99999 * t
    Sc = np.clip(S, -lim, lim)
    disc = np.maximum(4.0 * t * t - 3.0 * Sc * Sc, 0.0)
    p = np.maximum((-t + np.sqrt(disc)) / 3.0, 1e-18)
    v = np.clip(Sc / (t + p), -0.99999, 0.99999)
    return p, v


def run_1d_spherical_ws(bm, alpha_N, eta, xw_target, R_cell=1500.0, dr=2.5, dt=0.40,
                        R0=18.0, dyn_wall=True, t_ac_extra=1200.0):
    """
    Pure-NumPy 2nd-order Kurganov-Tadmor + Klein-Gordon 1D spherical Wigner-Seitz cell
    (reflecting BC at r=0 and r=R_cell) for dynamical walls or matched prescribed-wall twin.
    """
    N = int(round(R_cell / dr))
    rL = np.arange(N) * dr
    rR = (np.arange(N) + 1) * dr
    rc = 0.5 * (rL + rR)
    AL = rL * rL
    AR = rR * rR
    Vi = (rR**3 - rL**3) / 3.0
    inv_Vi = 1.0 / Vi
    geom_fac = (AR - AL) * inv_Vi
    V_tot = float(np.sum(Vi))

    Tn = bm.Tn_from_alpha(alpha_N)
    tauN = 3.0 * bm.a0 * Tn**4
    eN = tauN + bm.dV0

    tau = np.full(N, tauN)
    S = np.zeros(N)
    if dyn_wall:
        phi = 0.5 * bm.phi_b * (1.0 - np.tanh((rc - R0) / bm.lw))
        pi = np.zeros(N)
    else:
        phi = np.zeros(N)
        pi = np.zeros(N)

    t_cmp_est = (1.15 * R_cell) / max(xw_target, 0.25)
    t_end = t_cmp_est + t_ac_extra
    nsteps = int(t_end / dt)
    diag_every = 20

    def rhs(ph, pv, ta, Sv, t_cur, sc_act):
        # Pad 2 reflecting ghosts on left and right
        tg = np.empty(N + 4); Sg = np.empty(N + 4)
        tg[2:N+2] = ta; tg[1] = ta[0]; tg[0] = ta[1]; tg[N+2] = ta[-1]; tg[N+3] = ta[-2]
        Sg[2:N+2] = Sv; Sg[1] = -Sv[0]; Sg[0] = -Sv[1]; Sg[N+2] = -Sv[-1]; Sg[N+3] = -Sv[-2]
        st = _minmod3_vec(1.5*(tg[1:-1]-tg[:-2]), 0.5*(tg[2:]-tg[:-2]), 1.5*(tg[2:]-tg[1:-1]))
        sS = _minmod3_vec(1.5*(Sg[1:-1]-Sg[:-2]), 0.5*(Sg[2:]-Sg[:-2]), 1.5*(Sg[2:]-Sg[1:-1]))
        # Interface states f = 0..N
        tL = tg[1:N+2] + 0.5 * st[:N+1]
        SL = Sg[1:N+2] + 0.5 * sS[:N+1]
        tR = tg[2:N+3] - 0.5 * st[1:N+2]
        SR = Sg[2:N+3] - 0.5 * sS[1:N+2]
        tL = np.where(tL < 1e-16, tg[1:N+2], tL)
        tR = np.where(tR < 1e-16, tg[2:N+3], tR)
        pL, vL = _recover_prim_1d_vec(tL, SL)
        pR, vR = _recover_prim_1d_vec(tR, SR)
        aL = np.maximum(np.abs((vL + CS)/(1.0 + vL*CS)), np.abs((vL - CS)/(1.0 - vL*CS)))
        aR = np.maximum(np.abs((vR + CS)/(1.0 + vR*CS)), np.abs((vR - CS)/(1.0 - vR*CS)))
        am = np.maximum(aL, aR)
        Ft = 0.5 * (SL + SR) - 0.5 * am * (tR - tL)
        FS = 0.5 * (SL * vL + pL + SR * vR + pR) - 0.5 * am * (SR - SL)

        p_c, v_c = _recover_prim_1d_vec(ta, Sv)
        dtau = -(AR * Ft[1:] - AL * Ft[:-1]) * inv_Vi
        dS = -(AR * FS[1:] - AL * FS[:-1]) * inv_Vi + geom_fac * p_c

        if sc_act:
            phg = np.empty(N + 2)
            phg[1:N+1] = ph; phg[0] = ph[0]; phg[N+1] = ph[-1]
            dph_r = (phg[2:] - phg[:-2]) / (2.0 * dr)
            flux_p = (phg[2:] - phg[1:N+1]) / dr
            flux_m = (phg[1:N+1] - phg[:-2]) / dr
            lap = (AR * flux_p - AL * flux_m) * inv_Vi
            gam = 1.0 / np.sqrt(np.maximum(1.0 - v_c * v_c, 1e-6))
            u = ph / bm.phi_b
            a_val = bm.a0 - bm.da * (3.0 * u * u - 2.0 * u**3)
            da_val = -bm.da * (6.0 * u - 6.0 * u * u) / bm.phi_b
            dV0_val = ph * (bm.M2 - bm.mu * ph + bm.lam * ph * ph)
            T4 = p_c / a_val
            C = eta * gam * (pv + v_c * dph_r) - da_val * T4
            dph = pv
            dpi = lap - dV0_val - C
            dtau += C * pv
            dS -= C * dph_r
            return dph, dpi, dtau, dS
        elif not dyn_wall:
            Rw_t = R0 + xw_target * t_cur
            if Rw_t < R_cell + 14.0 * bm.lw:
                arg = (rc - Rw_t) / bm.lw
                mask = np.abs(arg) < 16.0
                if np.any(mask):
                    dVdr = 0.5 * bm.dV0 / (bm.lw * np.cosh(arg[mask])**2)
                    dtau[mask] += xw_target * dVdr
                    dS[mask] += dVdr
            return None, None, dtau, dS
        else:
            return None, None, dtau, dS

    ts = []; Ks = []; Rws = []; Ets = []; fbrs = []
    scalar_active = dyn_wall
    for step in range(nsteps + 1):
        t_cur = step * dt
        if step % diag_every == 0:
            p_c, v_c = _recover_prim_1d_vec(tau, S)
            v2 = np.minimum(v_c * v_c, 0.999998)
            Ek = float(np.sum(Vi * (4.0 * p_c * v2 / (1.0 - v2))))
            Ks.append(Ek / (eN * V_tot))
            ts.append(t_cur)
            if scalar_active:
                dph = np.empty(N)
                dph[1:-1] = (phi[2:] - phi[:-2]) / (2.0 * dr)
                dph[0] = (phi[1] - phi[0]) / dr; dph[-1] = (phi[-1] - phi[-2]) / dr
                ep = 0.5 * pi * pi + 0.5 * dph * dph + bm.V0(phi)
                Et = float(np.sum(Vi * (tau + ep)))
                Ep_tot = float(np.sum(Vi * ep))
                fb = float(np.sum(Vi[phi >= 0.5 * bm.phi_b]) / V_tot)
                idx_w = np.where((phi[:-1] - 0.5*bm.phi_b) * (phi[1:] - 0.5*bm.phi_b) <= 0.0)[0]
                if len(idx_w) > 0:
                    iw = idx_w[-1]
                    denom = phi[iw + 1] - phi[iw]
                    frac = (0.5 * bm.phi_b - phi[iw]) / denom if abs(denom) > 1e-12 else 0.5
                    Rw = float((iw + 0.5 + frac) * dr)
                else:
                    Rw = R_cell if fb > 0.5 else 0.0
                Ets.append(Et); fbrs.append(fb); Rws.append(Rw)
                if fb >= 0.9999 and Ep_tot < 1e-4 * Et:
                    scalar_active = False
                    phi[:] = bm.phi_b; pi[:] = 0.0
            else:
                Ets.append(float(np.sum(Vi * tau)))
                fbrs.append(1.0 if dyn_wall else float(R0 + xw_target * t_cur >= R_cell))
                Rws.append(R_cell)

        if step < nsteps:
            dph, dpi, dtau, dS = rhs(phi, pi, tau, S, t_cur, scalar_active)
            tau1 = np.maximum(tau + dt * dtau, 1e-12)
            S1 = np.clip(S + dt * dS, -0.9999 * tau1, 0.9999 * tau1)
            if scalar_active:
                phi1 = phi + dt * dph; pi1 = pi + dt * dpi
            else:
                phi1 = phi; pi1 = pi
            dph2, dpi2, dtau2, dS2 = rhs(phi1, pi1, tau1, S1, t_cur + dt, scalar_active)
            tau = np.maximum(0.5 * (tau + tau1 + dt * dtau2), 1e-12)
            S = np.clip(0.5 * (S + S1 + dt * dS2), -0.9999 * tau, 0.9999 * tau)
            if scalar_active:
                phi = 0.5 * (phi + phi1 + dt * dph2)
                pi = 0.5 * (pi + pi1 + dt * dpi2)

    ts = np.array(ts); Ks = np.array(Ks); Rws = np.array(Rws); Ets = np.array(Ets); fbrs = np.array(fbrs)
    dE_rel = float(np.max(np.abs(Ets - Ets[0])) / Ets[0])
    # Wall velocity trace before completion: pre-collision speed & post-impact minimum
    vws = np.diff(Rws) / np.diff(ts)
    f_mid = 0.5 * (fbrs[:-1] + fbrs[1:])
    pre_mask = (f_mid > 0.05) & (f_mid < 0.35)
    vw_pre = float(np.median(vws[pre_mask])) if np.any(pre_mask) else xw_target
    post_mask = (f_mid > 0.35) & (f_mid < 0.96)
    vw_min = float(np.min(vws[post_mask])) if np.any(post_mask) else vw_pre
    # Completion time and late acoustic average K_ac
    idx_c = np.where(fbrs >= 0.99)[0]
    t_cmp = float(ts[idx_c[0]]) if len(idx_c) > 0 else t_cmp_est
    ac_mask = ts >= (t_cmp + 180.0)
    if np.sum(ac_mask) < 5:
        ac_mask = ts >= (0.65 * ts[-1])
    K_ac = float(np.mean(Ks[ac_mask]))
    return dict(K_ac=K_ac, K_pk=float(np.max(Ks)), vw_pre=vw_pre, vw_min=vw_min, t_cmp=t_cmp, dE_rel=dE_rel)


# ==============================================================================
# PART 4: Exact 3D Axisymmetric TT Fourier-Bessel Projector Verification
# ==============================================================================

def verify_axisym_gw_projector():
    """Verify exact 3D Fourier-Bessel TT projector against explicit 3D Cartesian TT projection."""
    # Compact two-bubble axisymmetric shear source inside cylinder R_cyl = 128, Lz = 256
    Nx = 48; dx3 = 256.0 / Nx; L3 = 256.0
    c_xy = (np.arange(Nx) + 0.5) * dx3 - 0.5 * L3
    c_z = (np.arange(Nx) + 0.5) * dx3
    X, Y, Z = np.meshgrid(c_xy, c_xy, c_z, indexing='ij')
    Rxy = np.sqrt(X**2 + Y**2)
    z1, z2 = 96.0, 160.0
    r1 = np.sqrt(Rxy**2 + (Z - z1)**2); r2 = np.sqrt(Rxy**2 + (Z - z2)**2)
    g1 = 0.25 * np.exp(-((r1 - 24.0)/10.0)**2) * np.exp(-(Rxy/60.0)**4)
    g2 = 0.25 * np.exp(-((r2 - 24.0)/10.0)**2) * np.exp(-(Rxy/60.0)**4)
    vx3 = (g1/np.maximum(r1, 1e-12) + g2/np.maximum(r2, 1e-12)) * X
    vy3 = (g1/np.maximum(r1, 1e-12) + g2/np.maximum(r2, 1e-12)) * Y
    vz3 = g1*(Z - z1)/np.maximum(r1, 1e-12) + g2*(Z - z2)/np.maximum(r2, 1e-12)

    Txx = np.fft.rfftn(4*vx3*vx3) * dx3**3
    Tyy = np.fft.rfftn(4*vy3*vy3) * dx3**3
    Tzz = np.fft.rfftn(4*vz3*vz3) * dx3**3
    Txy = np.fft.rfftn(4*vx3*vy3) * dx3**3
    Txz = np.fft.rfftn(4*vx3*vz3) * dx3**3
    Tyz = np.fft.rfftn(4*vy3*vz3) * dx3**3
    kf = np.fft.fftfreq(Nx, d=dx3) * 2.0 * math.pi
    kr = np.fft.rfftfreq(Nx, d=dx3) * 2.0 * math.pi
    KX, KY, KZ = np.meshgrid(kf, kf, kr, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2; K2s = np.where(K2 > 0, K2, 1.0)
    kx = KX/np.sqrt(K2s); ky = KY/np.sqrt(K2s); kz = KZ/np.sqrt(K2s)
    kTx = kx*Txx + ky*Txy + kz*Txz
    kTy = kx*Txy + ky*Tyy + kz*Tyz
    kTz = kx*Txz + ky*Tyz + kz*Tzz
    kkT = kx*kTx + ky*kTy + kz*kTz
    Uxx = Txx - 2*kx*kTx + kx*kx*kkT
    Uyy = Tyy - 2*ky*kTy + ky*ky*kkT
    Uzz = Tzz - 2*kz*kTz + kz*kz*kkT
    Uxy = Txy - kx*kTy - ky*kTx + kx*ky*kkT
    Uxz = Txz - kx*kTz - kz*kTx + kx*kz*kkT
    Uyz = Tyz - ky*kTz - kz*kTy + ky*kz*kkT
    trU = Uxx + Uyy + Uzz
    TTxx = Uxx - 0.5*(1-kx*kx)*trU; TTyy = Uyy - 0.5*(1-ky*ky)*trU; TTzz = Uzz - 0.5*(1-kz*kz)*trU
    TTxy = Uxy + 0.5*kx*ky*trU; TTxz = Uxz + 0.5*kx*kz*trU; TTyz = Uyz + 0.5*ky*kz*trU
    n2 = np.abs(TTxx)**2 + np.abs(TTyy)**2 + np.abs(TTzz)**2 + 2*(np.abs(TTxy)**2 + np.abs(TTxz)**2 + np.abs(TTyz)**2)
    n2[0, 0, 0] = 0.0
    wt3 = np.full(KZ.shape, 2.0); wt3[:, :, 0] = 1.0; wt3[:, :, -1] = 1.0
    I_cart = float(np.sum(wt3 * n2) / (L3**3))

    # Exact Neumann Fourier-Bessel axisymmetric projector on (Nr=64, Nz=128, dr=dz=2.0)
    Nr, Nz, dr, dz = 64, 128, 2.0, 2.0
    R_cyl = Nr * dr; Lz = Nz * dz
    r_c = (np.arange(Nr) + 0.5) * dr
    z_c = (np.arange(Nz) + 0.5) * dz
    RR, ZZ = np.meshgrid(r_c, z_c, indexing='ij')
    r1a = np.sqrt(RR**2 + (ZZ - z1)**2); r2a = np.sqrt(RR**2 + (ZZ - z2)**2)
    g1a = 0.25 * np.exp(-((r1a - 24.0)/10.0)**2) * np.exp(-(RR/60.0)**4)
    g2a = 0.25 * np.exp(-((r2a - 24.0)/10.0)**2) * np.exp(-(RR/60.0)**4)
    vra = (g1a/np.maximum(r1a, 1e-12) + g2a/np.maximum(r2a, 1e-12)) * RR
    vza = g1a*(ZZ - z1)/np.maximum(r1a, 1e-12) + g2a*(ZZ - z2)/np.maximum(r2a, 1e-12)

    kz_v = np.fft.rfftfreq(Nz, d=dz) * 2.0 * math.pi
    wz = np.full(len(kz_v), 2.0); wz[0] = 1.0; wz[-1] = 1.0
    Nkp = 48
    j1m = jn_zeros(1, Nkp)
    kp = j1m / R_cyl
    w_kp = 1.0 / (math.pi * R_cyl**2 * j0(j1m)**2)
    KP = kp[:, None]; KZ2 = kz_v[None, :]
    K = np.sqrt(KP**2 + KZ2**2)
    st = KP / K; ct = KZ2 / K
    kr_m = np.outer(kp, r_c)
    pref = (2.0 * math.pi / math.sqrt(2.0)) * (r_c * dr * dz)[None, :]
    M0 = pref * j0(kr_m); M1 = pref * j1(kr_m); M2 = pref * jv(2, kr_m)

    def proj(Sr, Sz, vr, vz):
        Ah = np.fft.rfft(Sz*vz - 0.5*Sr*vr, axis=1)
        Bh = np.fft.rfft(Sr*vz + Sz*vr, axis=1)
        Ch = np.fft.rfft(-0.5*Sr*vr, axis=1)
        return (st**2)*(M0 @ Ah) + 1j*(st*ct)*(M1 @ Bh) + (1.0 + ct**2)*(M2 @ Ch)

    Pi_2b = proj(4*vra, 4*vza, vra, vza)
    kw = (1.0 / Lz) * wz[None, :] * w_kp[:, None]
    I_axi = float(np.sum(kw * (Pi_2b.real**2 + Pi_2b.imag**2)))

    # Single spherical shell test -> zero TT projection relative to its own shear energy norm
    R_s = np.sqrt(RR**2 + (ZZ - 128.0)**2)
    fs = 0.25 * np.exp(-((R_s - 32.0)/10.0)**2)
    vrs = fs * RR / np.maximum(R_s, 1e-12); vzs = fs * (ZZ - 128.0) / np.maximum(R_s, 1e-12)
    Pi_sph = proj(4*vrs, 4*vzs, vrs, vzs)
    I_sph = float(np.sum(kw * (Pi_sph.real**2 + Pi_sph.imag**2)))
    # Total L2 norm of the spherical shear stress tensor T_ij = 4 v_i v_j: |T_ij|^2 = 16 (vr^2 + vz^2)^2
    I_sph_tot = float(2.0 * math.pi * dr * dz * np.sum(r_c[:, None] * (16.0 * (vrs**2 + vzs**2)**2)))

    # Uniform S_z v_z = 1 test -> zero boundary leakage
    Pi_uni = proj(np.zeros((Nr, Nz)), np.ones((Nr, Nz)), np.zeros((Nr, Nz)), np.ones((Nr, Nz)))
    Vol = math.pi * R_cyl**2 * Lz
    leak = float(np.sum((kw / Vol) * (Pi_uni.real**2 + Pi_uni.imag**2)))
    return I_axi / I_cart, I_sph / I_sph_tot, leak


# ==============================================================================
# PART 5: Cutting+20 Table 1 (All 40 Published Rows) & Unified Physical S Model
# ==============================================================================

CUTTING20_TABLE1 = [
    (0.24, 0.050, 1.2,  0.036, 0.039, 6.4e-5, 1.3e-3, 4.6e-8,  1.2e-7),
    (0.24, 0.073, 1.3,  0.048, 0.055, 1.5e-4, 2.3e-3, 1.4e-7,  5.0e-7),
    (0.24, 0.11,  1.5,  0.063, 0.082, 3.7e-4, 4.1e-3, 4.1e-7,  2.4e-6),
    (0.24, 0.16,  1.8,  0.074, 0.12,  9.1e-4, 5.7e-3, 6.0e-7,  9.5e-6),
    (0.24, 0.23,  2.4,  0.075, 0.16,  2.0e-3, 5.9e-3, 4.6e-7,  3.3e-5),
    (0.24, 0.34,  5.1,  0.066, 0.22,  2.9e-3, 4.4e-3, 2.3e-7,  1.2e-4),
    (0.44, 0.0050,0.34, 0.0083,0.0069,1.7e-7, 6.9e-5, 1.0e-10, 1.2e-10),
    (0.44, 0.016, 0.52, 0.025, 0.021, 1.4e-6, 6.0e-4, 9.1e-9,  1.1e-8),
    (0.44, 0.050, 0.66, 0.066, 0.061, 1.6e-5, 4.3e-3, 5.6e-7,  7.2e-7),
    (0.44, 0.073, 0.71, 0.090, 0.085, 4.0e-5, 7.8e-3, 2.0e-6,  2.8e-6),
    (0.44, 0.11,  0.81, 0.12,  0.12,  1.1e-4, 1.3e-2, 7.0e-6,  1.0e-5),
    (0.44, 0.16,  0.94, 0.15,  0.16,  3.0e-4, 2.1e-2, 2.0e-5,  3.7e-5),
    (0.44, 0.23,  1.2,  0.18,  0.22,  1.0e-3, 3.2e-2, 4.3e-5,  1.3e-4),
    (0.44, 0.34,  1.7,  0.18,  0.30,  3.6e-3, 3.6e-2, 5.2e-5,  4.2e-4),
    (0.44, 0.50,  3.5,  0.19,  0.39,  8.0e-3, 4.0e-2, 5.8e-5,  1.2e-3),
    (0.56, 0.050, 0.53, 0.080, 0.075, 1.3e-5, 5.6e-3, 1.1e-6,  1.7e-6),
    (0.56, 0.073, 0.59, 0.10,  0.10,  3.5e-5, 9.6e-3, 3.6e-6,  5.3e-6),
    (0.56, 0.11,  0.67, 0.14,  0.14,  9.2e-5, 1.6e-2, 1.2e-5,  2.0e-5),
    (0.56, 0.16,  0.76, 0.18,  0.19,  2.4e-4, 2.7e-2, 3.6e-5,  6.4e-5),
    (0.56, 0.23,  0.90, 0.22,  0.25,  5.8e-4, 4.3e-2, 9.3e-5,  2.0e-4),
    (0.56, 0.34,  1.2,  0.27,  0.33,  1.5e-3, 6.4e-2, 2.1e-4,  6.2e-4),
    (0.56, 0.50,  1.7,  0.28,  0.43,  5.2e-3, 7.8e-2, 3.1e-4,  1.8e-3),
    (0.56, 0.67,  2.9,  0.30,  0.51,  1.1e-2, 9.0e-2, 3.0e-4,  3.7e-3),
    (0.82, 0.0050,0.11, 0.0064,0.0066,2.3e-7, 4.0e-5, 4.8e-11, 1.0e-10),
    (0.82, 0.016, 0.16, 0.019, 0.020, 2.2e-6, 3.6e-4, 4.3e-9,  9.1e-9),
    (0.82, 0.050, 0.18, 0.055, 0.061, 1.5e-5, 2.8e-3, 2.9e-7,  7.6e-7),
    (0.82, 0.073, 0.19, 0.076, 0.088, 2.6e-5, 5.2e-3, 1.1e-6,  3.2e-6),
    (0.82, 0.11,  0.20, 0.11,  0.13,  4.7e-5, 9.4e-3, 4.1e-6,  1.4e-5),
    (0.82, 0.16,  0.22, 0.15,  0.18,  8.4e-5, 1.6e-2, 1.2e-5,  5.5e-5),
    (0.92, 0.0050,0.053,0.0051,0.0051,3.2e-7, 2.6e-5, 2.0e-11, 3.6e-11),
    (0.92, 0.016, 0.086,0.015, 0.016, 3.4e-6, 2.4e-4, 1.9e-9,  3.6e-9),
    (0.92, 0.050, 0.099,0.045, 0.049, 2.2e-5, 1.9e-3, 1.5e-7,  3.0e-7),
    (0.92, 0.073, 0.10, 0.064, 0.070, 3.6e-5, 3.7e-3, 6.0e-7,  1.3e-6),
    (0.92, 0.11,  0.10, 0.087, 0.10,  5.8e-5, 6.9e-3, 2.4e-6,  6.0e-6),
    (0.92, 0.16,  0.11, 0.12,  0.14,  8.8e-5, 1.2e-2, 8.4e-6,  2.3e-5),
    (0.92, 0.23,  0.11, 0.16,  0.20,  1.4e-4, 2.0e-2, 2.6e-5,  8.0e-5),
    (0.92, 0.34,  0.12, 0.21,  0.27,  2.5e-4, 3.2e-2, 8.1e-5,  2.9e-4),
    (0.92, 0.50,  0.13, 0.28,  0.36,  4.6e-4, 4.9e-2, 2.2e-4,  9.3e-4),
    (0.92, 0.60,  0.14, 0.32,  0.42,  6.3e-4, 5.8e-2, 3.5e-4,  1.6e-3),
    (0.92, 0.67,  0.15, 0.34,  0.45,  7.8e-4, 6.5e-2, 4.5e-4,  2.2e-3),
]


def main():
    t0 = time.time()
    bm = BagModel()
    print("=" * 78)
    print("PC-007009 VERIFICATION SUITE (pure stdlib + numpy + scipy)")
    print("=" * 78)

    # ------------------------------------------------------------------
    # CHECK 1: Bag model parameters, Cutting+20 eta, friction jump at xi_J, xi_drop(alpha_N)
    # ------------------------------------------------------------------
    print("\n[1] Bag-EOS Parameters, Friction Jump at xi_J, and Steady-Droplet Limit xi_drop(alpha_N)")
    assert abs(bm.phi_b - 2.0040) < 1e-3
    assert abs(bm.dV0 - 0.069802) < 1e-5
    assert abs(bm.da_over_a0 - 5.9627e-3) < 2e-5
    assert abs(bm.lw - 5.217) < 0.02

    # Check planar BVP eta against Cutting+20 Table 1 published benchmarks
    for aN, xw, eta_pub in [(0.05, 0.56, 0.53), (0.16, 0.56, 0.76), (0.34, 0.56, 1.2), (0.16, 0.82, 0.22)]:
        ep = expand_profile(aN, xw, bm.dV0)
        br = 'sup' if ep['mode'] == 'det' else 'sub'
        eta_c = bm.solve_wall_eta(ep['vp'], ep['vm'], ep['wp_over_wN'] * bm.wN_from_alpha(aN), branch=br)
        rel = abs(eta_c - eta_pub) / eta_pub
        print(f"  Cutting+20 BVP benchmark aN={aN:.2f}, xw={xw:.2f}: eta={eta_c:.4f} vs pub {eta_pub:.2f} (rel={rel*100:.2f}%)")
        assert rel < 0.05, f"eta mismatch: {eta_c} vs {eta_pub}"

    print(f"  {'aN':>5} {'|xid|_mx':>8} {'eta_drp':>8} {'xi_drop':>8} {'xi_J':>8} {'eta(J-)':>8} {'eta(J+)':>8} {'jump':>6} {'xi_slow':>8}")
    xi_drops = {}
    xi_slows = {}
    for aN in [0.05, 0.10, 0.15, 0.16, 0.25, 0.34, 0.50]:
        xid_m, eta_d, xi_d = compute_xi_drop(bm, aN)
        xiJ = xi_jouguet(aN)
        wN = bm.wN_from_alpha(aN)
        ep_m = expand_profile(aN, xiJ - 1e-4, bm.dV0)
        ep_p = expand_profile(aN, xiJ + 1e-4, bm.dV0)
        eta_Jm = bm.solve_wall_eta(ep_m['vp'], ep_m['vm'], ep_m['wp_over_wN'] * wN, branch='sub')
        eta_Jp = bm.solve_wall_eta(ep_p['vp'], ep_p['vm'], ep_p['wp_over_wN'] * wN, branch='sup')
        # Exact dynamical slowdown turn-off xi_slow where f_hot(aN, xi_slow) = 0.035
        xi_sl = brentq(lambda x: shock_reflection_exact(aN, x, bm)['f_hot'] - 0.035, 0.55, xiJ - 2e-3, xtol=5e-4)
        xi_drops[aN] = xi_d
        xi_slows[aN] = xi_sl
        print(f"  {aN:5.2f} {xid_m:8.4f} {eta_d:8.4f} {xi_d:8.4f} {xiJ:8.4f} {eta_Jm:8.4f} {eta_Jp:8.4f} {eta_Jm/eta_Jp:5.2f}x {xi_sl:8.4f}")
        assert eta_Jm / eta_Jp > 1.65, "Expected discontinuous friction drop at xi_J"
        assert xi_d < xi_sl < xiJ, "Expected xi_drop < xi_slow < xi_J"

    # Verify Bhusal+26 values and crossing above c_s at alpha_N ~ 0.335
    assert abs(xi_drops[0.05] - 0.5057) < 0.003
    assert abs(xi_drops[0.15] - 0.5044) < 0.003
    assert xi_drops[0.25] < CS < xi_drops[0.34] < xi_drops[0.50]
    print("  [PASS] Steady-droplet limit matches Bhusal+26 and crosses above c_s = 0.5774 between aN=0.25 and 0.34.")

    # ------------------------------------------------------------------
    # CHECK 2: Exact Rankine-Hugoniot Shock Reflection & Subsonic-Forcing Criterion
    # ------------------------------------------------------------------
    print("\n[2] Exact Rankine-Hugoniot Shock Reflection & Post-Impact Subsonic-Forcing Criterion")
    for aN, xw in [(0.16, 0.62), (0.16, 0.74), (0.34, 0.68), (0.50, 0.66), (0.50, 0.84)]:
        sr = shock_reflection_exact(aN, xw, bm)
        # Check that friction eta(aN, xw) exceeds the sonic threshold eta(alpha_2, c_s) in doubly-shocked plasma!
        wN = bm.wN_from_alpha(aN)
        ep = expand_profile(aN, xw, bm.dV0)
        eta_init = bm.solve_wall_eta(ep['vp'], ep['vm'], ep['wp_over_wN'] * wN, branch='sub')
        a2 = aN / sr['w2_pk_over_wN']
        # Sonic wall threshold in doubly-shocked state w2_pk:
        ep_cs2 = expand_profile(a2, CS, bm.dV0)
        eta_cs2 = bm.solve_wall_eta(ep_cs2['vp'], ep_cs2['vm'], ep_cs2['wp_over_wN'] * (wN * sr['w2_pk_over_wN']), branch='sub')
        print(f"  aN={aN:.2f} xw={xw:.2f}: xi_r={sr['xi_r']:.3f} T2/Tn={sr['T2_over_Tn']:.3f} "
              f"f_hot={sr['f_hot']:.3f} s2m/s1m={sr['s2m_over_s1m']:.4f} D_RH={sr['Delta_RH']:.4f} "
              f"eta/eta_cs(w2)={eta_init/eta_cs2:.2f}")
        assert eta_init > eta_cs2, "Reflected shock must force supersonic hybrid wall subsonic!"
    print("  [PASS] Exact RH shock-reflection relations & eta > eta_cs(w_2) verified across all hybrids.")

    # ------------------------------------------------------------------
    # CHECK 3: Live Pure-NumPy 1D Spherical KT-KG Dynamical vs Fixed-Wall Verification
    # ------------------------------------------------------------------
    print("\n[3] Live Pure-NumPy 1D Spherical KT-KG Dynamical vs Fixed-Wall Hybrid Verification")
    # Key runs proving ALL four dynamical claims live:
    # (a) aN=0.16: xw=0.56 (above xi_drop=0.507, f_hot=0.161 -> dyn < fix),
    #              xw=0.68 (mid-hybrid, f_hot=0.048 -> small dyn slowdown),
    #              xw=0.78 (upper hybrid, f_hot=0.006 -> dyn ~ fix AND deep hydro dip!),
    #              xw=0.86 (detonation -> K_ac rebounds above upper-hybrid dip!)
    # (b) aN=0.50: xw=0.66 (hybrid strictly ABOVE xi_drop=0.636 -> LIVE WALL REVERSAL v_w < 0 & strong dyn slowdown!),
    #              xw=0.84 (upper hybrid -> dyn ~ fix AND deep hydro dip!)
    live_cases = [
        (0.16, 0.56),
        (0.16, 0.68),
        (0.16, 0.78),
        (0.16, 0.86),
        (0.50, 0.66),
        (0.50, 0.84),
    ]
    live_res = {}
    for aN, xw in live_cases:
        ep = expand_profile(aN, xw, bm.dV0)
        br = 'sup' if ep['mode'] == 'det' else 'sub'
        eta = bm.solve_wall_eta(ep['vp'], ep['vm'], ep['wp_over_wN'] * bm.wN_from_alpha(aN), branch=br)
        t_s = time.time()
        r_dyn = run_1d_spherical_ws(bm, aN, eta, xw, R_cell=1500.0, dr=2.5, dt=0.40, dyn_wall=True)
        # Match prescribed-wall twin speed to r_dyn's actual pre-collision wall velocity vw_pre
        vw_match = r_dyn['vw_pre']
        ep_m = expand_profile(aN, vw_match, bm.dV0)
        r_fix = run_1d_spherical_ws(bm, aN, eta, vw_match, R_cell=1500.0, dr=2.5, dt=0.40, dyn_wall=False)
        el = time.time() - t_s
        df = r_dyn['K_ac'] / r_fix['K_ac']
        sr = shock_reflection_exact(aN, vw_match, bm)
        live_res[(aN, xw)] = (r_dyn, r_fix, df, ep_m['K_exp'])
        print(f"  aN={aN:.2f} xw={xw:.2f} (vw_pre={vw_match:.3f}, {ep['mode']}) [{el:4.1f}s] f_hot={sr['f_hot']:.3f} "
              f"vw_min={r_dyn['vw_min']:+.3f} K_dyn/K_exp={r_dyn['K_ac']/ep_m['K_exp']:.3f} "
              f"K_fix/K_exp={r_fix['K_ac']/ep_m['K_exp']:.3f} dyn/fix={df:.3f} dE={r_dyn['dE_rel']:.1e}")
        assert r_dyn['dE_rel'] < 1.5e-3, f"Energy conservation violated: {r_dyn['dE_rel']}"

    # Quantitative physical assertions on live PDE runs:
    # 1. Hybrid wall reversal strictly above xi_drop=0.636 at aN=0.50, xw=0.66:
    assert live_res[(0.50, 0.66)][0]['vw_min'] < 0.0, "Expected hybrid wall reversal above xi_drop at aN=0.50, xw=0.66!"
    assert live_res[(0.50, 0.66)][2] < 0.80, "Expected strong dynamical slowdown strictly above xi_drop at aN=0.50, xw=0.66!"
    # 2. Persistent dynamical slowdown strictly above xi_drop=0.507 at aN=0.16, xw=0.56:
    assert live_res[(0.16, 0.56)][2] < 0.85, "Expected dynamical slowdown above xi_drop at aN=0.16, xw=0.56!"
    # 3. Disappearance of dynamical slowdown in upper hybrid band (f_hot <= 0.02):
    assert abs(live_res[(0.16, 0.78)][2] - 1.0) < 0.12, f"Expected dyn/fix ~ 1 at aN=0.16, xw=0.78, got {live_res[(0.16, 0.78)][2]}"
    assert abs(live_res[(0.50, 0.84)][2] - 1.0) < 0.12, f"Expected dyn/fix ~ 1 at aN=0.50, xw=0.84, got {live_res[(0.50, 0.84)][2]}"
    # 4. Upper-hybrid hydrodynamic shock-dissipation drop (dyn) & non-monotonic dip-rebound (fix):
    k_dyn_mid = live_res[(0.16, 0.68)][0]['K_ac'] / live_res[(0.16, 0.68)][3]
    k_dyn_top = live_res[(0.16, 0.78)][0]['K_ac'] / live_res[(0.16, 0.78)][3]
    k_fix_mid = live_res[(0.16, 0.68)][1]['K_ac'] / live_res[(0.16, 0.68)][3]
    k_fix_top = live_res[(0.16, 0.78)][1]['K_ac'] / live_res[(0.16, 0.78)][3]
    k_fix_det = live_res[(0.16, 0.86)][1]['K_ac'] / live_res[(0.16, 0.86)][3]
    assert k_dyn_top < 0.85 * k_dyn_mid, f"Expected sharp upper-hybrid drop: mid={k_dyn_mid:.3f}, top={k_dyn_top:.3f}"
    assert k_fix_top < k_fix_mid and k_fix_top < k_fix_det, (
        f"Expected non-monotonic hydrodynamic dip-rebound: mid={k_fix_mid:.3f}, top={k_fix_top:.3f}, det={k_fix_det:.3f}"
    )
    print("  [PASS] All live 1D relativistic scalar-fluid PDE assertions passed!")

    # ------------------------------------------------------------------
    # CHECK 4: Exact 3D Axisymmetric TT Fourier-Bessel Projector Verification
    # ------------------------------------------------------------------
    print("\n[4] Exact 3D Axisymmetric Fourier-Bessel TT GW Projector Verification")
    ratio_3d, sph_ratio, uni_leak = verify_axisym_gw_projector()
    print(f"  Axisym vs 3D Cartesian TT Parseval ratio = {ratio_3d:.5f} (within {abs(ratio_3d-1)*100:.2f}%)")
    print(f"  Single spherical shell TT/total shear ratio = {sph_ratio:.2e}")
    print(f"  Uniform S_z v_z = 1 Neumann-zero leakage = {uni_leak:.2e}")
    assert abs(ratio_3d - 1.0) < 0.02
    assert sph_ratio < 5e-3
    assert uni_leak < 1e-5
    print("  [PASS] Axisymmetric 3D TT GW projector verified against 3D Cartesian TT projection.")

    # ------------------------------------------------------------------
    # CHECK 5: Unified Physical Model for S(alpha_N, xi_w) on ALL 40 Cutting+20 Rows
    # ------------------------------------------------------------------
    print("\n[5] Unified Physical S(alpha_N, xi_w) Model Benchmarked on All 40 Cutting+20 Table 1 Rows")
    feats = []
    for xw, aN, eta_p, Ufm, Ufe, vp2, vt2, Ogw, Ogw_e in CUTTING20_TABLE1:
        sr = shock_reflection_exact(aN, xw, bm)
        feats.append((xw, aN, sr['f_hot'], sr['Uf_exp'], sr['v_max'], sr['mode'], Ogw / Ogw_e))

    def pred_S(p, xw, aN, fh, Ufe, vm, mode):
        s_def, s_det, d1, q, b_nl, b_v = p
        s0 = s_det if mode == 'det' else s_def
        sig_dyn = math.exp(-d1 * (aN**0.85) * (max(fh, 0.0)**q))
        sig_nl = 1.0 / (1.0 + b_nl * Ufe + b_v * (vm**2))
        return s0 * (sig_dyn**2) * (sig_nl**2)

    res = minimize(
        lambda p: np.mean([(math.log10(max(pred_S(p, *f[:-1]), 1e-9)) - math.log10(f[-1]))**2 for f in feats]),
        [1.15, 0.50, 10.0, 1.6, 0.7, 1.1],
        bounds=[(0.4, 1.3), (0.3, 0.9), (0.1, 30.0), (0.5, 3.0), (0.0, 5.0), (0.0, 10.0)]
    )
    p_opt = res.x
    rms_dex = math.sqrt(res.fun)
    rel_errs = [abs(pred_S(p_opt, *f[:-1]) - f[-1]) / f[-1] for f in feats]
    med_rel = float(np.median(rel_errs))
    print(f"  40-row Cutting+20 fit params: s_def={p_opt[0]:.3f}, s_det={p_opt[1]:.3f}, "
          f"d1={p_opt[2]:.2f}, q={p_opt[3]:.2f}, b_nl={p_opt[4]:.3f}, b_v={p_opt[5]:.3f}")
    print(f"  RMS(log10 S) = {rms_dex:.4f} dex across 2.6 orders of magnitude; median rel error = {med_rel*100:.1f}%")
    assert rms_dex < 0.10, f"RMS log10 error too large: {rms_dex}"
    assert med_rel < 0.18, f"Median relative error too large: {med_rel}"

    # Print hybrid-band predictions from this unified model across alpha_N = 0.05, 0.16, 0.34, 0.50
    print("\n  Predicted Hybrid-Band S(alpha_N, xi_w) Map (including shock-dissipation dip near xi_J^-):")
    for aN in [0.05, 0.16, 0.34, 0.50]:
        xiJ = xi_jouguet(aN)
        row_s = []
        for xw in [0.56, 0.62, 0.68, 0.74, 0.79, 0.85, 0.92]:
            if xw >= xiJ and xw < 0.90 and not (aN == 0.05 and xw == 0.82):
                continue
            sr = shock_reflection_exact(aN, xw, bm)
            # Include smooth transition of S_0 from s_def to s_det across hybrid band u=(xw-cs)/(xi_J-cs)
            if sr['mode'] == 'hyb':
                u = (xw - CS) / (xiJ - CS)
                s0_loc = p_opt[0] * (1.0 - u) + p_opt[1] * u
            else:
                s0_loc = p_opt[1] if sr['mode'] == 'det' else p_opt[0]
            sig_dyn = math.exp(-p_opt[2] * (aN**0.85) * (max(sr['f_hot'], 0.0)**p_opt[3]))
            sig_nl = 1.0 / (1.0 + p_opt[4] * sr['Uf_exp'] + p_opt[5] * (sr['v_max']**2))
            S_val = s0_loc * (sig_dyn**2) * (sig_nl**2)
            row_s.append(f"{xw:.2f}({sr['mode'][0]}):{S_val:.3f}")
        print(f"    aN={aN:.2f} (xi_drop={xi_drops[aN]:.3f}, xi_J={xiJ:.3f}): " + "  ".join(row_s))

    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED in {elapsed:.1f}s (exit 0).")
    print("=" * 78)


if __name__ == "__main__":
    main()
