#!/usr/bin/env python3
"""
Exact Bag-EOS Thermodynamics, Self-Similar Hydrodynamics (Espinosa+10),
Planar Wall BVP Friction eta(alpha_N, xi_w), Steady-Droplet Limit xi_drop(alpha_N) (Bhusal+26),
Relativistic Head-On Shock-Reflection Thermodynamics, and 1D Spherical Isolated-Bubble /
Wigner-Seitz Coupled Scalar-Fluid Solver.

Dependencies: Python 3 standard library + numpy + scipy ONLY.
"""
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

CS2 = 1.0 / 3.0
CS = 1.0 / math.sqrt(3.0)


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
        V0_b = (0.5 * self.M2 * self.phi_b**2
                - (1.0 / 3.0) * self.mu * self.phi_b**3
                + 0.25 * self.lam * self.phi_b**4)
        self.Vc = V0_b
        self.dV0 = -V0_b
        self.da = self.dV0 / (Tc**4)
        self.da_over_a0 = self.da / self.a0
        Vpp_b = ((self.M2 - 2.0 * self.mu * self.phi_b + 3.0 * self.lam * self.phi_b**2)
                 - (6.0 * self.da / self.phi_b**2) * Tc**4)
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

    def eta_for_point(self, alpha_N, xi_w):
        ep = expand_profile(alpha_N, xi_w, self.dV0)
        br = 'sup' if ep['mode'] == 'det' else 'sub'
        eta = self.solve_wall_eta(ep['vp'], ep['vm'], ep['wp_over_wN'] * self.wN_from_alpha(alpha_N), branch=br)
        return eta, ep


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
    Uf_wN_inf = math.sqrt(0.75 * kappa_v * alpha_N)
    return dict(mode=mode, alpha_N=alpha_N, xi_w=xi_w, xi_J=xi_J, xi_sh=float(xi_sh),
                vp=float(vp), vm=float(vm), wp_over_wN=float(wp_over_wN), wm_over_wN=float(wm_over_wN),
                v_max=float(v_max), kappa_v=kappa_v, K_exp=K_exp, Uf_exp=Uf_exp,
                Uf_wN_inf=Uf_wN_inf, xi=xi_arr, v=v_arr, w_over_wN=w_arr)


def droplet_max_speed(alpha_N):
    """Maximum steady-droplet speed |xi_d|_max(alpha_N) where v_- = c_s (Bhusal+26)."""
    alpha_0_target = alpha_N / (1.0 + alpha_N)

    def _integrate_drop(xi_d):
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
        return a0_val, wp_over_wm, w0_over_wm

    xi_d_max = brentq(lambda x: _integrate_drop(x)[0] - alpha_0_target, 0.05, CS - 1e-5, xtol=1e-8)
    _, wp_over_wm, w0_over_wm = _integrate_drop(xi_d_max)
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
# Pure-NumPy 1D Spherical Coupled Relativistic KT + KG Solver
# ==============================================================================

def _minmod3_1d(a, b, c):
    lo = np.minimum(a, np.minimum(b, c))
    hi = np.maximum(a, np.maximum(b, c))
    return np.maximum(0.0, lo) + np.minimum(0.0, hi)


def _recover_prim_1d(tau, S):
    t = np.maximum(tau, 1e-12)
    lim = 0.99999 * t
    Sc = np.clip(S, -lim, lim)
    disc = np.maximum(4.0 * t * t - 3.0 * Sc * Sc, 0.0)
    p = np.maximum((-t + np.sqrt(disc)) / 3.0, 1e-18)
    v = np.clip(Sc / (t + p), -0.99999, 0.99999)
    return p, v


def run_1d_isolated_bubble(bm, alpha_N, eta, R_targets=(240.0,), R_max=900.0, dr=1.0, dt=0.2, R0=15.0):
    """
    1D spherical isolated expanding bubble (Cutting+20 / Cutting+22 Eq. UbarfbDefn & KbDefn).
    Measures U_{f,exp}(R_*) = sqrt(int r^2 w g^2 v^2 / int_0^{R_*/2} r^2 w_n) and
    K_b(R_*) = int r^2 w g^2 v^2 / int_0^{R_*/2} r^2 e_n when wall reaches each R_w in R_targets.
    """
    R_targets = sorted(R_targets)
    N = int(round(R_max / dr))
    rL = np.arange(N) * dr
    rR = (np.arange(N) + 1) * dr
    rc = 0.5 * (rL + rR)
    AL = rL * rL; AR = rR * rR
    Vi = (rR**3 - rL**3) / 3.0
    inv_Vi = 1.0 / Vi
    geom_fac = (AR - AL) * inv_Vi

    Tn = bm.Tn_from_alpha(alpha_N)
    wN = 4.0 * bm.a0 * Tn**4
    tauN = 3.0 * bm.a0 * Tn**4
    eN = tauN + bm.dV0

    tau = np.full(N, tauN, dtype=np.float64)
    S = np.zeros(N, dtype=np.float64)
    phi = bm.phi_b * np.exp(-0.5 * (rc / R0)**2)
    pi = np.zeros(N, dtype=np.float64)

    def rhs(ph, pv, ta, Sv):
        tg = np.empty(N + 4); Sg = np.empty(N + 4)
        tg[2:N+2] = ta; tg[1] = ta[0]; tg[0] = ta[1]; tg[N+2] = ta[-1]; tg[N+3] = ta[-2]
        Sg[2:N+2] = Sv; Sg[1] = -Sv[0]; Sg[0] = -Sv[1]; Sg[N+2] = Sv[-1]; Sg[N+3] = Sv[-2]
        st = _minmod3_1d(1.5*(tg[1:-1]-tg[:-2]), 0.5*(tg[2:]-tg[:-2]), 1.5*(tg[2:]-tg[1:-1]))
        sS = _minmod3_1d(1.5*(Sg[1:-1]-Sg[:-2]), 0.5*(Sg[2:]-Sg[:-2]), 1.5*(Sg[2:]-Sg[1:-1]))
        tL = tg[1:N+2] + 0.5 * st[:N+1]; SL = Sg[1:N+2] + 0.5 * sS[:N+1]
        tR = tg[2:N+3] - 0.5 * st[1:N+2]; SR = Sg[2:N+3] - 0.5 * sS[1:N+2]
        tL = np.where(tL < 1e-16, tg[1:N+2], tL); tR = np.where(tR < 1e-16, tg[2:N+3], tR)
        pL, vL = _recover_prim_1d(tL, SL); pR, vR = _recover_prim_1d(tR, SR)
        aL = np.maximum(np.abs((vL + CS)/(1.0 + vL*CS)), np.abs((vL - CS)/(1.0 - vL*CS)))
        aR = np.maximum(np.abs((vR + CS)/(1.0 + vR*CS)), np.abs((vR - CS)/(1.0 - vR*CS)))
        am = np.maximum(aL, aR)
        Ft = 0.5 * (SL + SR) - 0.5 * am * (tR - tL)
        FS = 0.5 * (SL * vL + pL + SR * vR + pR) - 0.5 * am * (SR - SL)
        p_c, v_c = _recover_prim_1d(ta, Sv)
        dtau = -(AR * Ft[1:] - AL * Ft[:-1]) * inv_Vi
        dS = -(AR * FS[1:] - AL * FS[:-1]) * inv_Vi + geom_fac * p_c
        phg = np.empty(N + 2); phg[1:N+1] = ph; phg[0] = ph[0]; phg[N+1] = ph[-1]
        dph_r = (phg[2:] - phg[:-2]) / (2.0 * dr)
        lap = (AR * (phg[2:] - phg[1:N+1]) / dr - AL * (phg[1:N+1] - phg[:-2]) / dr) * inv_Vi
        gam = 1.0 / np.sqrt(np.maximum(1.0 - v_c * v_c, 1e-6))
        u = ph / bm.phi_b
        a_val = bm.a0 - bm.da * (3.0 * u * u - 2.0 * u**3)
        da_val = -bm.da * (6.0 * u - 6.0 * u * u) / bm.phi_b
        dV0_val = ph * (bm.M2 - bm.mu * ph + bm.lam * ph * ph)
        T4 = p_c / a_val
        C = eta * gam * (pv + v_c * dph_r) - da_val * T4
        return pv, lap - dV0_val - C, dtau + C * pv, dS - C * dph_r

    results = {}
    ti_idx = 0
    Rw_prev = R0
    t_prev = 0.0
    max_steps = int(round((2.8 * R_targets[-1] + 400.0) / (0.2 * dt)))
    for step in range(max_steps):
        t_cur = step * dt
        if step % 5 == 0:
            idx = np.where((phi[:-1] - 0.5*bm.phi_b) * (phi[1:] - 0.5*bm.phi_b) <= 0.0)[0]
            if len(idx) > 0:
                iw = idx[-1]
                denom = phi[iw + 1] - phi[iw]
                frac = (0.5 * bm.phi_b - phi[iw]) / denom if abs(denom) > 1e-12 else 0.5
                Rw = float((iw + 0.5 + frac) * dr)
            else:
                Rw = Rw_prev
            if Rw >= R_targets[ti_idx]:
                vw_inst = (Rw - Rw_prev) / max(t_cur - t_prev, dt)
                p_c, v_c = _recover_prim_1d(tau, S)
                v2 = np.minimum(v_c * v_c, 0.999998)
                Ek_int = float(np.sum(Vi * (4.0 * p_c * v2 / (1.0 - v2))))
                Vb = Rw**3 / 3.0
                U_wN = math.sqrt(Ek_int / (wN * Vb))
                Kb = Ek_int / (eN * Vb)
                OgwE_chw = 3e-2 * (4.0 / 3.0)**2 * U_wN**4
                OgwE_Kb = 3e-2 * Kb**2
                results[R_targets[ti_idx]] = dict(
                    R_target=R_targets[ti_idx], Rw=Rw, t=t_cur, vw_inst=vw_inst,
                    Uf_wN=U_wN, Kb=Kb, OgwE_chw=OgwE_chw, OgwE_Kb=OgwE_Kb,
                )
                ti_idx += 1
                if ti_idx >= len(R_targets):
                    break
            Rw_prev = Rw; t_prev = t_cur
        d1 = rhs(phi, pi, tau, S)
        p1 = phi + dt*d1[0]; q1 = pi + dt*d1[1]
        t1 = np.maximum(tau + dt*d1[2], 1e-12); s1 = np.clip(S + dt*d1[3], -0.9999*t1, 0.9999*t1)
        d2 = rhs(p1, q1, t1, s1)
        phi = 0.5*(phi + p1 + dt*d2[0]); pi = 0.5*(pi + q1 + dt*d2[1])
        tau = np.maximum(0.5*(tau + t1 + dt*d2[2]), 1e-12)
        S = np.clip(0.5*(S + s1 + dt*d2[3]), -0.9999*tau, 0.9999*tau)
    return results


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
    AL = rL * rL; AR = rR * rR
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
        tg = np.empty(N + 4); Sg = np.empty(N + 4)
        tg[2:N+2] = ta; tg[1] = ta[0]; tg[0] = ta[1]; tg[N+2] = ta[-1]; tg[N+3] = ta[-2]
        Sg[2:N+2] = Sv; Sg[1] = -Sv[0]; Sg[0] = -Sv[1]; Sg[N+2] = -Sv[-1]; Sg[N+3] = -Sv[-2]
        st = _minmod3_1d(1.5*(tg[1:-1]-tg[:-2]), 0.5*(tg[2:]-tg[:-2]), 1.5*(tg[2:]-tg[1:-1]))
        sS = _minmod3_1d(1.5*(Sg[1:-1]-Sg[:-2]), 0.5*(Sg[2:]-Sg[:-2]), 1.5*(Sg[2:]-Sg[1:-1]))
        tL = tg[1:N+2] + 0.5 * st[:N+1]; SL = Sg[1:N+2] + 0.5 * sS[:N+1]
        tR = tg[2:N+3] - 0.5 * st[1:N+2]; SR = Sg[2:N+3] - 0.5 * sS[1:N+2]
        tL = np.where(tL < 1e-16, tg[1:N+2], tL); tR = np.where(tR < 1e-16, tg[2:N+3], tR)
        pL, vL = _recover_prim_1d(tL, SL); pR, vR = _recover_prim_1d(tR, SR)
        aL = np.maximum(np.abs((vL + CS)/(1.0 + vL*CS)), np.abs((vL - CS)/(1.0 - vL*CS)))
        aR = np.maximum(np.abs((vR + CS)/(1.0 + vR*CS)), np.abs((vR - CS)/(1.0 - vR*CS)))
        am = np.maximum(aL, aR)
        Ft = 0.5 * (SL + SR) - 0.5 * am * (tR - tL)
        FS = 0.5 * (SL * vL + pL + SR * vR + pR) - 0.5 * am * (SR - SL)

        p_c, v_c = _recover_prim_1d(ta, Sv)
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
            return pv, lap - dV0_val - C, dtau + C * pv, dS - C * dph_r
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
            p_c, v_c = _recover_prim_1d(tau, S)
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
            phi1 = phi + dt * dph if scalar_active else phi
            pi1 = pi + dt * dpi if scalar_active else pi
            dph2, dpi2, dtau2, dS2 = rhs(phi1, pi1, tau1, S1, t_cur + dt, scalar_active)
            tau = np.maximum(0.5 * (tau + tau1 + dt * dtau2), 1e-12)
            S = np.clip(0.5 * (S + S1 + dt * dS2), -0.9999 * tau, 0.9999 * tau)
            if scalar_active:
                phi = 0.5 * (phi + phi1 + dt * dph2)
                pi = 0.5 * (pi + pi1 + dt * dpi2)

    ts = np.array(ts); Ks = np.array(Ks); Rws = np.array(Rws); Ets = np.array(Ets); fbrs = np.array(fbrs)
    dE_rel = float(np.max(np.abs(Ets - Ets[0])) / Ets[0])
    vws = np.diff(Rws) / np.diff(ts)
    f_mid = 0.5 * (fbrs[:-1] + fbrs[1:])
    pre_mask = (f_mid > 0.05) & (f_mid < 0.35)
    vw_pre = float(np.median(vws[pre_mask])) if np.any(pre_mask) else xw_target
    post_mask = (f_mid > 0.35) & (f_mid < 0.96)
    vw_min = float(np.min(vws[post_mask])) if np.any(post_mask) else vw_pre
    idx_c = np.where(fbrs >= 0.99)[0]
    t_cmp = float(ts[idx_c[0]]) if len(idx_c) > 0 else t_cmp_est
    ac_mask = ts >= (t_cmp + 180.0)
    if np.sum(ac_mask) < 5:
        ac_mask = ts >= (0.65 * ts[-1])
    K_ac = float(np.mean(Ks[ac_mask]))
    return dict(K_ac=K_ac, K_pk=float(np.max(Ks)), vw_pre=vw_pre, vw_min=vw_min, t_cmp=t_cmp, dE_rel=dE_rel)


# All 40 published rows of Cutting, Hindmarsh & Weir (2020) PRL 125, 021302 (arXiv:1906.00480), Table 1:
# (v_w, alpha_N, eta/T_c, U_{f,max}, U_{f,exp}, v_perp^2, v_tot^2, mean(OmGW/(Hn t))/(Hn R_*), OmGW_exp/(Hn t Hn R_*))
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
