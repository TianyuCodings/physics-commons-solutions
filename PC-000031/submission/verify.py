#!/usr/bin/env python3
"""
Self-contained verification script for PC-000031:
"A codimension-one extremal collapse threshold for charged Vlasov matter"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network access).
Verifies:
  1. Theorem 1 (Linear test-particle dichotomy on fixed RN): Sharp no-bound-orbit
     dichotomy (e*Q >= m*M) across all subextremal and extremal RN exteriors.
  2. Theorem 2 (Linear test-field charged Vlasov on fixed extremal RN):
     (a) Exact Mobius/Liouville Raychaudhuri integral int P(Z) dZ = (e+alpha)^2/4;
     (b) All-order transverse Aretakis blowup (k=0,1,2) at H+ for m=0 and m=0.5;
     (c) Corrected exact fixed-radius (r > M) exterior tails for N^v, T_rr, N^r,
         T^{rr}, S — including the reviewer's benchmark (e=2, m=0, ell=1.5M, r=2M,
         ratios 0.8276 and 1.9197 vs naive boundary-layer extrapolation), massive
         cases, full ell-integrated check, and r -> M^+ overlap matching.
  3. Theorem 3 (Linear test-field charged Vlasov on fixed subextremal RN):
     Near-extremal charged photon sphere, universal lambda_Lyap/kappa -> 1, exact
     travel-time identity, and direct characteristic verification of the closed-form
     transient horizon profiles N^v|_{H+}(v) and T_rr|_{H+}(v).
  4. Theorem 4 (Coupled nonlinear EMV in Kehle-Unger bouncing-beam Banach space):
     Constraint ODEs (2402.10190 Eqs. 3.69-3.70), exact adjoint Frechet derivative,
     and Implicit Function Theorem tangent slope for the local C^infty codimension-1
     threshold submanifold.
  5. Proposition 5 (Corrected formal autonomous self-similar boundary-layer reduction)
     & Numerical nonlinear 1+1D spherically symmetric EMV PDE extension:
     (pre) Verification of corrected transport PDE d_s g + {g, H_ss} = g and exact
           integrating-factor equation d_X(B A_sc) = B[2(X - q)/M^2 - S], plus
           vanishing O(eps) saddle-eigenvalue shift with exact null-horizon BC;
     (a) Exact ADM mass & charge conservation and 2nd-order convergence (m=0, m=0.4);
     (b) Numerical nonlinear horizon hair, Raychaudhuri jump b_{H+} < 1 (2-resolution
         convergence for m=0), and massive exterior dispersion (m=0.5);
     (c) Numerical nonlinear subextremal transient peak scaling max_v T_rr ~ dQ^{-1/2};
     (d) Numerical 100% regular-center multi-parameter extremal BH critical collapse
         (m=0 and m=0.5).
"""
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar, root


# =============================================================================
# 1+1D Spherically Symmetric Einstein-Maxwell-Charged Vlasov PDE Solver
# =============================================================================
class SphericalEMVSolver:
    """
    Spherically symmetric Einstein-Maxwell-charged Vlasov PIC solver in ingoing
    Eddington-Finkelstein coordinates:
        ds^2 = -a b^2 dv^2 + 2 b dv dr + r^2 dOmega^2,   a = 1 - 2 m / r,
    in standard GR units (G = c = 1, G_{mu nu} = 8*pi*(T^{EM}_{mu nu} + T_{mu nu}),
    nabla_nu F^{mu nu} = 4*pi*J^mu), supporting both massless (m = 0, ell > 0)
    and massive (m > 0) charged Vlasov matter.
    """
    def __init__(self, Nr=800, r_scale=2.0, cluster_r=None,
                 cluster_strength=0.0, cluster_width=0.1):
        self.Nr = Nr
        self.r_scale = r_scale
        self.s = np.linspace(0.0, 1.0, Nr + 1)
        self.ds = 1.0 / Nr
        self.cluster_r = cluster_r
        self.cluster_strength = cluster_strength
        self.cluster_width = cluster_width

        if cluster_r is not None and cluster_strength > 0.0:
            self._t0 = 0.5 * (1.0 + np.tanh(-cluster_r / cluster_width))
            def s_of_r(r):
                u1 = r / (r + r_scale)
                u2 = (0.5 * (1.0 + np.tanh((r - cluster_r) / cluster_width)) - self._t0) / (1.0 - self._t0)
                return (1.0 - cluster_strength) * u1 + cluster_strength * u2
            self.s_of_r_vec = s_of_r
            r_grid = np.zeros(Nr + 1)
            r_grid[0] = 0.0
            r_grid[-1] = np.inf
            for i in range(1, Nr):
                si = self.s[i]
                hi = r_scale * si / (1.0 - si) * 5.0 + cluster_r + 10.0 * cluster_width
                while s_of_r(hi) < si:
                    hi *= 2.0
                r_grid[i] = brentq(lambda rr: s_of_r(rr) - si, 0.0, hi, xtol=1e-13, rtol=1e-13)
            self.r = r_grid
        else:
            self.s_of_r_vec = lambda r: r / (r + r_scale)
            self.r = np.empty(Nr + 1)
            self.r[:-1] = r_scale * self.s[:-1] / (1.0 - self.s[:-1])
            self.r[-1] = np.inf

        self.rf = self.r[:-1]
        self.dr = np.diff(self.rf)
        self.inv_r_safe = np.zeros(Nr)
        self.inv_r_safe[1:] = 1.0 / self.rf[1:]
        self.dinv_r = np.zeros(Nr - 1)
        self.dinv_r[1:] = 0.5 * (self.inv_r_safe[1:-1] - self.inv_r_safe[2:])
        if self.cluster_r is not None and self.cluster_strength > 0.0:
            rr = self.rf
            u1_p = self.r_scale / (rr + self.r_scale)**2
            arg = np.clip((rr - self.cluster_r) / self.cluster_width, -300.0, 300.0)
            sech2 = 1.0 / np.cosh(arg)**2
            u2_p = (0.5 * sech2 / self.cluster_width) / (1.0 - self._t0)
            self.ds_dr = (1.0 - self.cluster_strength) * u1_p + self.cluster_strength * u2_p
        else:
            self.ds_dr = self.r_scale / (self.rf + self.r_scale)**2

    def map_r_to_s(self, r_arr):
        return self.s_of_r_vec(r_arr)

    def deposit_and_solve_fields(self, r_p, pr_p, w_p, e_p, m_p, ell_p,
                                 Q_core=0.0, M_core=0.0, r_core=0.0,
                                 integrate_from_inf=False,
                                 Q_tot_fixed=None, M_tot_fixed=None):
        Nr = self.Nr
        ds = self.ds
        s_p = self.map_r_to_s(r_p)
        idx_f = s_p / ds
        i0 = np.clip(np.floor(idx_f).astype(np.int64), 0, Nr - 2)
        frac = np.clip(idx_f - i0, 0.0, 1.0)
        w0 = 1.0 - frac
        w1 = frac

        inv_r_p = 1.0 / r_p
        dq_p = w_p * e_p
        db_p = w_p * pr_p * inv_r_p
        dE_p = 0.5 * w_p * (pr_p + (m_p**2 + (ell_p * inv_r_p)**2) / pr_p)

        i1 = i0 + 1
        Lq = np.bincount(i0, weights=w0 * dq_p, minlength=Nr) + np.bincount(i1, weights=w1 * dq_p, minlength=Nr)
        Lb = np.bincount(i0, weights=w0 * db_p, minlength=Nr) + np.bincount(i1, weights=w1 * db_p, minlength=Nr)
        LE = np.bincount(i0, weights=w0 * dE_p, minlength=Nr) + np.bincount(i1, weights=w1 * dE_p, minlength=Nr)

        q = np.empty(Nr)
        if not integrate_from_inf:
            q[0] = Q_core
            q[1:] = Q_core + np.cumsum(0.5 * (Lq[:-1] + Lq[1:]))
        else:
            q[-1] = Q_tot_fixed
            q[:-1] = Q_tot_fixed - np.cumsum(0.5 * (Lq[1:][::-1] + Lq[:-1][::-1]))[::-1]

        logb = np.empty(Nr)
        logb[-1] = 0.0
        logb[:-1] = -np.cumsum(0.5 * (Lb[1:][::-1] + Lb[:-1][::-1]))[::-1]
        b = np.exp(logb)

        # Exact ADM-preserving variable W = m*b + q^2/(2*r):
        # dW/dr = b*2*pi*r^2*(T_rr + S) + (q/r)*(4*pi*r^2*rho_q) + (b - 1)*q^2/(2*r^2)
        inv_r_safe = self.inv_r_safe
        term1 = 0.5 * (b[:-1] * LE[:-1] + b[1:] * LE[1:])
        term2 = 0.5 * ((q[:-1] * inv_r_safe[:-1]) * Lq[:-1] + (q[1:] * inv_r_safe[1:]) * Lq[1:])
        term3 = self.dinv_r * 0.5 * ((b[:-1] - 1.0) * q[:-1]**2 + (b[1:] - 1.0) * q[1:]**2)
        dW = term1 + term2 + term3

        W = np.empty(Nr)
        if not integrate_from_inf:
            W[0] = M_core
            W[1:] = M_core + np.cumsum(dW)
        else:
            W[-1] = M_tot_fixed
            W[:-1] = M_tot_fixed - np.cumsum(dW[::-1])[::-1]

        m = np.empty(Nr)
        m[0] = 0.0 if r_core == 0.0 else (W[0] - 0.5 * q[0]**2 / max(self.rf[0], 1e-30)) / b[0]
        m[1:] = (W[1:] - 0.5 * q[1:]**2 * inv_r_safe[1:]) / b[1:]

        a = np.ones(Nr)
        a[1:] = 1.0 - 2.0 * m[1:] * inv_r_safe[1:]

        ds_dr = self.ds_dr
        fourpi_r_Trr = (Lb / ds) * ds_dr
        db_dr = b * fourpi_r_Trr
        twopi_r2_TrrS = (LE / ds) * ds_dr
        da_dr = np.zeros(Nr)
        da_dr[1:] = (2.0 * m[1:] * inv_r_safe[1:]**2
                     - 2.0 * inv_r_safe[1:] * (twopi_r2_TrrS[1:]
                                               + 0.5 * q[1:]**2 * inv_r_safe[1:]**2
                                               - m[1:] * fourpi_r_Trr[1:]))

        rho_q = np.zeros(Nr)
        Trr = np.zeros(Nr)
        rho_q[1:] = (Lq[1:] / ds) * ds_dr[1:] / (4.0 * np.pi * self.rf[1:]**2)
        Trr[1:] = fourpi_r_Trr[1:] / (4.0 * np.pi * self.rf[1:])
        return {
            'q': q, 'b': b, 'm': m, 'a': a, 'W': W,
            'db_dr': db_dr, 'da_dr': da_dr, 'rho_q': rho_q, 'Trr': Trr,
            'M_tot': float(W[-1]), 'Q_tot': float(q[-1])
        }

    def interp_fields(self, r_p, fields):
        s_p = self.map_r_to_s(r_p)
        idx_f = s_p / self.ds
        i0 = np.clip(np.floor(idx_f).astype(np.int64), 0, self.Nr - 2)
        f = np.clip(idx_f - i0, 0.0, 1.0)
        omf = 1.0 - f
        return {k: omf * fields[k][i0] + f * fields[k][i0 + 1]
                for k in ('q', 'b', 'a', 'db_dr', 'da_dr')}

    def rhs_particles(self, r_p, pr_p, w_p, e_p, m_p, ell_p, **kwargs):
        fields = self.deposit_and_solve_fields(r_p, pr_p, w_p, e_p, m_p, ell_p, **kwargs)
        fp = self.interp_fields(r_p, fields)
        inv_r = 1.0 / r_p
        inv_r2 = inv_r * inv_r
        mu2 = m_p**2 + (ell_p * inv_r)**2
        dr_dv = 0.5 * fp['a'] * fp['b'] - 0.5 * fp['b'] * mu2 / (pr_p**2)
        dpr_dv = (-0.5 * pr_p * (fp['a'] * fp['db_dr'] + fp['b'] * fp['da_dr'])
                  - 0.5 * fp['db_dr'] * mu2 / pr_p
                  + fp['b'] * (ell_p**2) * inv_r2 * inv_r / pr_p
                  + e_p * fp['b'] * fp['q'] * inv_r2)
        return dr_dv, dpr_dv, fields

    def step_rk4(self, r_p, pr_p, dt, w_p, e_p, m_p, ell_p, **kwargs):
        k1r, k1p, f0 = self.rhs_particles(r_p, pr_p, w_p, e_p, m_p, ell_p, **kwargs)
        k2r, k2p, _ = self.rhs_particles(r_p + 0.5*dt*k1r, pr_p + 0.5*dt*k1p, w_p, e_p, m_p, ell_p, **kwargs)
        k3r, k3p, _ = self.rhs_particles(r_p + 0.5*dt*k2r, pr_p + 0.5*dt*k2p, w_p, e_p, m_p, ell_p, **kwargs)
        k4r, k4p, _ = self.rhs_particles(r_p + dt*k3r, pr_p + dt*k3p, w_p, e_p, m_p, ell_p, **kwargs)
        r_new = r_p + (dt / 6.0) * (k1r + 2.0*k2r + 2.0*k3r + k4r)
        pr_new = pr_p + (dt / 6.0) * (k1p + 2.0*k2p + 2.0*k3p + k4p)
        return r_new, pr_new, f0


# =============================================================================
# CHECK 1: THEOREM 1 (Fixed-RN Test-Particle Sharp No-Bound-Orbit Dichotomy)
# =============================================================================
def check_theorem1():
    print("=" * 78)
    print("CHECK 1: THEOREM 1 — FIXED-RN TEST-PARTICLE NO-BOUND-ORBIT DICHOTOMY")
    print("=" * 78)
    max_id_err = 0.0
    for rho in [0.5, 0.8, 0.95, 0.99, 1.0]:
        u_plus = 1.0 / (1.0 + np.sqrt(1.0 - rho**2))
        u = np.linspace(1e-3, u_plus * 0.999, 4000)
        h = 2e-4
        for ell_t in [0.0, 0.5, 1.0, 2.5, 10.0, 40.0]:
            def g_fn(uu):
                return np.sqrt((1.0 - 2.0*uu + (rho*uu)**2) * (1.0 + (ell_t*uu)**2))
            D = 1.0 - 2.0*u + (rho*u)**2
            L = 1.0 + (ell_t*u)**2
            g = np.sqrt(D * L)
            gpp_exact = g * (-(1.0 - rho**2)/D**2 + ell_t**2/L**2 - 2.0*ell_t**2*u*(1.0 - rho**2*u)/(D*L))
            u_mid = u[200:-400:200]
            gpp_fd = (-g_fn(u_mid + 2*h) + 16.0*g_fn(u_mid + h) - 30.0*g_fn(u_mid) + 16.0*g_fn(u_mid - h) - g_fn(u_mid - 2*h)) / (12.0 * h**2)
            rel_err = np.max(np.abs(gpp_exact[200:-400:200] - gpp_fd) / np.maximum(np.abs(gpp_exact[200:-400:200]), 1.0))
            max_id_err = max(max_id_err, float(rel_err))

            # Verify at most 1 sign change (+ -> -) of g''(u) on (0, u_+)
            sgn = np.sign(gpp_exact)
            flips = np.where((sgn[:-1] * sgn[1:]) < 0)[0]
            assert len(flips) <= 1, f"Multiple sign changes at rho={rho}, ell_t={ell_t}"
            if len(flips) == 1:
                assert gpp_exact[flips[0]] > 0 and gpp_exact[flips[0] + 1] < 0

            # Verify F(u) = D/L - 2u(1 - rho^2 u) < 0 on [1/(2 rho^2), u_+)
            u1 = 1.0 / (2.0 * rho**2)
            if u1 < u_plus:
                m_hi = u >= u1
                F_hi = D[m_hi]/L[m_hi] - 2.0*u[m_hi]*(1.0 - rho**2*u[m_hi])
                assert np.all(F_hi < 0.0)

        # Verify zero local minima for eQ/(mM) >= 1 (except degenerate MP rho=1, eQ=mM, ell=0)
        for q0_rho in [1.0, 1.01, 1.1, 2.0]:
            for ell_t in [0.0, 0.5, 1.0, 2.0, 8.0, 30.0]:
                if rho == 1.0 and q0_rho == 1.0 and ell_t == 0.0:
                    continue
                Vp = q0_rho * u + np.sqrt((1.0 - 2.0*u + (rho*u)**2) * (1.0 + (ell_t*u)**2))
                mins = np.where((Vp[1:-1] < Vp[:-2]) & (Vp[1:-1] < Vp[2:]))[0]
                assert len(mins) == 0, f"Unexpected local minimum at rho={rho}, eQ/(mM)={q0_rho}, ell={ell_t}"

        # Verify bound orbits DO exist for eQ/(mM) = 0.95 < 1
        found_bound = False
        for ell_t in [2.0, 4.0, 8.0, 16.0]:
            Vp = 0.95 * u + np.sqrt((1.0 - 2.0*u + (rho*u)**2) * (1.0 + (ell_t*u)**2))
            mins = np.where((Vp[1:-1] < Vp[:-2]) & (Vp[1:-1] < Vp[2:]))[0]
            if len(mins) > 0:
                found_bound = True
                break
        assert found_bound, f"Expected bound orbit at rho={rho}, eQ/(mM)=0.95"

    print(f"  Exact 3-term convexity identity max rel error vs FD: {max_id_err:.2e} (< 1e-6)")
    assert max_id_err < 1e-6
    print("  Verified F(u) < 0 on [1/(2*rho^2), u_+) and <= 1 sign change (+ -> -) of V_+''(u)")
    print("  Verified ZERO test-particle bound orbits for eQ >= mM and EXISTENCE for eQ/(mM) = 0.95 < 1")
    print("  [PASS] Theorem 1 verified.")


# =============================================================================
# CHECK 2: THEOREM 2 (Linear Test-Field Extremal RN: Layer, Aretakis, Fixed-r Tails)
# =============================================================================
def _v_out_exact_ern(M, e_val, m_val, ell_val, r_eval, delta, r0):
    """Exact advanced time v_out(r_eval; E = e_val - delta, r0) on extremal RN."""
    def g_tp(x):
        r = M + x
        return x * (e_val - np.sqrt(m_val**2 + ell_val**2 / (r * r))) - delta * r
    x_max = min(r0 - M, r_eval - M)
    x_star = brentq(g_tp, 0.0, x_max, xtol=1e-15, rtol=1e-14)

    def integ_in(t):
        x = x_star + t * t
        r = M + x
        A = -delta + e_val * x / r
        mu2 = m_val**2 + ell_val**2 / (r * r)
        s_mu = np.sqrt(mu2)
        f1 = (x * (e_val - s_mu) - delta * r) / r
        f2 = A + (x / r) * s_mu
        pr_abs = np.sqrt(max(f1 * f2, 0.0))
        if pr_abs == 0.0:
            return 0.0
        pv_in = mu2 / (A + pr_abs)
        return 2.0 * t * pv_in / pr_abs

    def integ_out(t):
        x = x_star + t * t
        r = M + x
        A = -delta + e_val * x / r
        mu2 = m_val**2 + ell_val**2 / (r * r)
        s_mu = np.sqrt(mu2)
        f1 = (x * (e_val - s_mu) - delta * r) / r
        f2 = A + (x / r) * s_mu
        pr_abs = np.sqrt(max(f1 * f2, 0.0))
        if pr_abs == 0.0:
            return 0.0
        pv_out = (A + pr_abs) * (r * r) / (x * x)
        return 2.0 * t * pv_out / pr_abs

    def integrate_split(fn, t_end):
        pts = [0.0]
        cur = np.sqrt(x_star)
        while cur < t_end:
            pts.append(cur)
            cur *= 4.0
        pts.append(t_end)
        tot = 0.0
        for a, b in zip(pts[:-1], pts[1:]):
            val, _ = quad(fn, a, b, epsabs=1e-9, epsrel=1e-10, limit=200)
            tot += val
        return tot

    t_in = np.sqrt(r0 - M - x_star)
    t_out = np.sqrt(r_eval - M - x_star)
    return integrate_split(integ_in, t_in) + integrate_split(integ_out, t_out)


def _eval_fixed_r_slice(M, e_val, m_val, ell_val, r_eval, v, r_lo=2.5, r_hi=3.5):
    """Exact phase-space moment evaluation at fixed (v, r_eval, ell_val) via exact characteristics."""
    alpha = np.sqrt(e_val**2 - m_val**2 - (ell_val / M)**2)
    a_r = np.sqrt(e_val**2 - m_val**2 - (ell_val / r_eval)**2)
    E_lo, E_hi = e_val - 0.5, e_val + 0.5

    r0_grid = np.linspace(r_lo, r_hi, 2001)
    D0 = (1.0 - M / r0_grid)**2
    A0 = e_val - e_val * M / r0_grid
    mu0 = m_val**2 + ell_val**2 / r0_grid**2
    sq0 = np.sqrt(A0**2 - D0 * mu0)
    pr0_in = mu0 / (A0 + sq0)
    F0 = float(np.trapezoid((np.sin(np.pi * (r0_grid - r_lo) / (r_hi - r_lo))**4) * (pr0_in / sq0), r0_grid))

    delta_est = 2.0 * M * alpha / v
    def solve_delta(r0):
        d_lo = delta_est * 0.5
        while _v_out_exact_ern(M, e_val, m_val, ell_val, r_eval, d_lo, r0) < v:
            d_lo *= 0.5
        d_hi = delta_est * 1.5
        while _v_out_exact_ern(M, e_val, m_val, ell_val, r_eval, d_hi, r0) > v:
            d_hi *= 1.5
        return brentq(lambda d: _v_out_exact_ern(M, e_val, m_val, ell_val, r_eval, d, r0) - v,
                      d_lo, d_hi, xtol=1e-15, rtol=1e-13)

    d_a = solve_delta(r_lo)
    d_b = solve_delta(r_hi)
    D_ev = (1.0 - M / r_eval)**2
    mu2_ev = m_val**2 + ell_val**2 / r_eval**2

    def pr_of_d(d):
        E = e_val - d
        A = E - e_val * M / r_eval
        return (A + np.sqrt(A * A - D_ev * mu2_ev)) / D_ev

    pr_1, pr_2 = pr_of_d(max(d_a, d_b)), pr_of_d(min(d_a, d_b))
    prs = np.linspace(pr_1, pr_2, 33)
    f_vals = np.zeros_like(prs)
    pr_abs_vals = np.zeros_like(prs)
    for j, pr in enumerate(prs):
        E = 0.5 * D_ev * pr + 0.5 * mu2_ev / pr + e_val * M / r_eval
        A_ev = E - e_val * M / r_eval
        pr_abs_vals[j] = np.sqrt(max(A_ev * A_ev - D_ev * mu2_ev, 0.0))
        if j == 0 or j == len(prs) - 1:
            continue
        d = e_val - E
        v_lo = _v_out_exact_ern(M, e_val, m_val, ell_val, r_eval, d, r_lo)
        v_hi = _v_out_exact_ern(M, e_val, m_val, ell_val, r_eval, d, r_hi)
        if (v_lo - v) * (v_hi - v) <= 0.0:
            r0_j = brentq(lambda rr0: _v_out_exact_ern(M, e_val, m_val, ell_val, r_eval, d, rr0) - v,
                          r_lo, r_hi, xtol=1e-13, rtol=1e-13)
            f_vals[j] = (np.sin(np.pi * (r0_j - r_lo) / (r_hi - r_lo))**4) * (np.sin(np.pi * (E - E_lo) / (E_hi - E_lo))**4)

    # Exact slice values (multiply by 2*pi*ell d(ell) to get full moments)
    I_Nv = float(np.trapezoid(f_vals, prs) / r_eval**2)
    I_Trr = float(np.trapezoid(prs * f_vals, prs) / r_eval**2)
    I_Nr = float(np.trapezoid((pr_abs_vals / prs) * f_vals, prs) / r_eval**2)
    I_Trrup = float(np.trapezoid((pr_abs_vals**2 / prs) * f_vals, prs) / r_eval**2)
    I_S = float(np.trapezoid((mu2_ev / prs) * f_vals, prs) / r_eval**2)

    # Corrected fixed-r asymptotic formulas (divided by 2*pi*ell)
    P_Nv = 2.0 * M / ((r_eval - M)**2 * v**2) * (alpha * (e_val + a_r) / a_r) * F0
    P_Trr = 2.0 * M * r_eval / ((r_eval - M)**3 * v**2) * (alpha * (e_val + a_r)**2 / a_r) * F0
    P_Nr = 2.0 * M / (r_eval**2 * v**2) * alpha * F0
    P_Trrup = 2.0 * M * (r_eval - M) / (r_eval**3 * v**2) * alpha * a_r * F0
    P_S = 2.0 * M / (r_eval * (r_eval - M) * v**2) * (alpha * mu2_ev / a_r) * F0

    # Previous (incorrect boundary-layer extrapolation) formulas
    O_Nv = 2.0 * M / ((r_eval - M)**2 * v**2) * (e_val + alpha) * F0
    O_Trr = 2.0 * M**2 / ((r_eval - M)**3 * v**2) * (e_val + alpha)**2 * F0

    return {
        'alpha': alpha, 'a_r': a_r, 'F0': F0,
        'num': (I_Nv, I_Trr, I_Nr, I_Trrup, I_S),
        'new': (P_Nv, P_Trr, P_Nr, P_Trrup, P_S),
        'old': (O_Nv, O_Trr),
    }


def check_theorem2():
    print("\n" + "=" * 78)
    print("CHECK 2: THEOREM 2 — LINEAR EXTREMAL RN LAYER, ARETAKIS & FIXED-r TAILS")
    print("=" * 78)
    M = 1.0

    # 2a. Exact Mobius/Liouville integral int_{-2M*alpha}^{M(e-alpha)} P(Z) dZ = (e+alpha)^2/4
    print("  [2a] Exact Mobius/Liouville focusing integral:")
    for (e_val, m_val, ell_val) in [(2.0, 0.0, 1.0), (2.0, 0.0, 0.5), (3.0, 0.0, 1.0), (2.0, 0.5, 1.0)]:
        alpha = np.sqrt(e_val**2 - m_val**2 - (ell_val / M)**2)
        mu_eff = np.sqrt(m_val**2 + (ell_val / M)**2)
        Z_turn = -M * (mu_eff + alpha - e_val)

        def F_in(z, x):
            if abs(z) < 1e-10:
                return M * (e_val - alpha) / (alpha * x)
            R = np.sqrt(z**2 + 2*e_val*z*x + alpha**2*x**2)
            return M * ((R - z)/x - alpha) / z

        def F_out(z, x):
            R = np.sqrt(z**2 + 2*e_val*z*x + alpha**2*x**2)
            return M * (R + z + alpha*x) / (-z*x)

        def P_of_Z(z):
            if z > Z_turn:
                xlo = max(1e-12, -z/(e_val - mu_eff) + 1e-12) if z < 0 else 1e-12
                X = brentq(lambda x: F_in(z, x) - 1.0, xlo, 1e6)
                R = np.sqrt(z**2 + 2*e_val*z*X + alpha**2*X**2)
                return mu_eff**2 / (z + e_val*X + R)
            else:
                xlo = -z/(e_val - mu_eff) + 1e-12
                X = brentq(lambda x: F_out(z, x) - 1.0, xlo, 1e8)
                R = np.sqrt(z**2 + 2*e_val*z*X + alpha**2*X**2)
                return (z + e_val*X + R) / X**2

        i_in, _ = quad(P_of_Z, Z_turn, M*(e_val - alpha), limit=200)
        i_out, _ = quad(P_of_Z, -2*M*alpha, Z_turn, limit=200)
        tot = i_in + i_out
        exact = 0.25 * (e_val + alpha)**2
        err = abs(tot - exact) / exact
        print(f"    (e={e_val:.1f}, m={m_val:.1f}, ell={ell_val:.1f}): int P(Z)dZ = {tot:.8f} vs (e+alpha)^2/4 = {exact:.8f} (rel err {err:.2e})")
        assert err < 1e-7

    # 2b. All-order transverse derivatives k=0, 1, 2 at H+ via exact characteristics (m=0 and m=0.5)
    print("  [2b] All-order transverse Aretakis blowup at H+ (v=1200):")
    e_val, ell_val = 2.0, 1.0
    for m_val in [0.0, 0.5]:
        alpha = np.sqrt(e_val**2 - m_val**2 - ell_val**2 / M**2)
        r0_grid = np.linspace(2.0, 3.0, 2001)
        D0 = (1.0 - M / r0_grid)**2
        A0 = e_val - e_val * M / r0_grid
        mu0 = m_val**2 + ell_val**2 / r0_grid**2
        sq0 = np.sqrt(A0**2 - D0 * mu0)
        pr0_in = mu0 / (A0 + sq0)
        F0 = float(np.trapezoid((np.sin(np.pi * (r0_grid - 2.0))**4) * (pr0_in / sq0), r0_grid))
        A0_pred = ((e_val + alpha) / (2.0 * M**3)) * F0
        A1_pred = ((e_val + alpha)**2 / (4.0 * M**4)) * F0

        def shoot_fwd(v, r0, E):
            D_i = (1.0 - M / r0)**2
            A_i = E - e_val * M / r0
            mu_i = m_val**2 + ell_val**2 / r0**2
            pr_i = mu_i / (A_i + np.sqrt(A_i**2 - D_i * mu_i))
            def rhs(t, y):
                r, pr = y
                inv_r = 1.0 / r
                D = (1.0 - M * inv_r)**2
                dD = 2.0 * (1.0 - M * inv_r) * M * inv_r**2
                mu2 = m_val**2 + (ell_val * inv_r)**2
                return [0.5*(D - mu2/(pr**2)), -0.5*pr*dD + (ell_val**2)*inv_r**3/pr + e_val*M*inv_r**2]
            sol = solve_ivp(rhs, [0.0, v], [r0, pr_i], method='DOP853', rtol=1e-12, atol=1e-13)
            return sol.y[0, -1], sol.y[1, -1]

        def eval_exact(v, r_eval):
            X = v * (r_eval - M) / M
            Z_est = M * (2.0*M*(e_val - alpha) - 2.0*alpha*X) / (2.0*M + X)
            prs_b = []
            for r0_b in [2.0, 3.0]:
                E_c = e_val + Z_est / v
                dE = max(1e-3, abs(Z_est) / v) * 0.5
                while shoot_fwd(v, r0_b, E_c - dE)[0] < r_eval:
                    dE *= 2.0
                E_lo = E_c - dE
                dE2 = max(1e-3, abs(Z_est) / v) * 0.5
                while shoot_fwd(v, r0_b, E_c + dE2)[0] > r_eval:
                    dE2 *= 2.0
                E_hi = E_c + dE2
                E_star = brentq(lambda E: shoot_fwd(v, r0_b, E)[0] - r_eval, E_lo, E_hi, xtol=1e-13, rtol=1e-13)
                prs_b.append(shoot_fwd(v, r0_b, E_star)[1])
            prs = np.linspace(min(prs_b), max(prs_b), 121)
            n = len(prs)
            y0 = np.concatenate([np.full(n, r_eval), prs])
            def rhs_b(tau, y):
                r = y[:n]; pr = y[n:]
                inv_r = 1.0 / r
                D = (1.0 - M * inv_r)**2
                dD = 2.0 * (1.0 - M * inv_r) * M * inv_r**2
                mu2 = m_val**2 + (ell_val * inv_r)**2
                return np.concatenate([-0.5*(D - mu2/(pr**2)), -(-0.5*pr*dD + (ell_val**2)*inv_r**3/pr + e_val*M*inv_r**2)])
            sol = solve_ivp(rhs_b, [0.0, v], y0, method='DOP853', rtol=1e-12, atol=1e-13)
            r0 = sol.y[:n, -1]; pr0 = sol.y[n:, -1]
            D0_b = (1.0 - M / r0)**2
            mu0_b = m_val**2 + (ell_val / r0)**2
            E0 = 0.5*D0_b*pr0 + 0.5*mu0_b/pr0 + e_val*M/r0
            mask = (r0 > 2.0) & (r0 < 3.0) & (E0 > 1.5) & (E0 < 2.5)
            fv = np.zeros(n)
            fv[mask] = (np.sin(np.pi * (r0[mask] - 2.0))**4) * (np.sin(np.pi * (E0[mask] - 1.5))**4)
            return float(np.trapezoid(fv, prs) / r_eval**2), float(np.trapezoid(prs * fv, prs) / r_eval**2)

        v = 1200.0
        h = 0.01 * (2.0 * M**2 / v)
        res = [eval_exact(v, M + j * h) for j in range(4)]
        I0s = np.array([z[0] for z in res])
        I1s = np.array([z[1] for z in res])
        d1_I0 = (-11*I0s[0] + 18*I0s[1] - 9*I0s[2] + 2*I0s[3]) / (6.0 * h)
        d2_I0 = (2*I0s[0] - 5*I0s[1] + 4*I0s[2] - I0s[3]) / (h**2)
        d1_I1 = (-11*I1s[0] + 18*I1s[1] - 9*I1s[2] + 2*I1s[3]) / (6.0 * h)
        d2_I1 = (2*I1s[0] - 5*I1s[1] + 4*I1s[2] - I1s[3]) / (h**2)
        s = v / (2.0 * M**2)
        r0_0, r0_1 = I0s[0] / A0_pred, (I1s[0] / v) / A1_pred
        r1_0, r1_1 = d1_I0 / (-2.0 * A0_pred * s), d1_I1 / (-3.0 * A1_pred * v * s)
        r2_0, r2_1 = d2_I0 / (6.0 * A0_pred * s**2), d2_I1 / (12.0 * A1_pred * v * s**2)
        print(f"    m={m_val}: k=0 (N^v={r0_0:.6f}, T_rr/v={r0_1:.6f}), k=1 ({r1_0:.6f}, {r1_1:.6f}), k=2 ({r2_0:.6f}, {r2_1:.6f})")
        for rr in (r0_0, r0_1, r1_0, r1_1, r2_0, r2_1):
            assert abs(rr - 1.0) < 0.005

    # 2c. Exact fixed-radius (r > M) exterior tails (Addresses Reviewer Request 1!)
    print("  [2c] Corrected fixed-radius (r > M) exterior tails (N^v, T_rr, N^r, T^rr, S):")
    # Reviewer benchmark: e=2, m=0, ell=1.5M, r=2M
    bench_cases = [
        (2.0, 0.0, 1.5, 2.0, [1000.0, 10000.0, 100000.0]),
        (2.0, 0.0, 1.0, 2.0, [10000.0, 100000.0]),
        (2.0, 0.5, 1.2, 1.5, [10000.0, 100000.0]),
        (2.0, 0.5, 1.2, 4.0, [10000.0, 100000.0]),
    ]
    for (ev, mv, lv, rv, vs) in bench_cases:
        alpha = np.sqrt(ev**2 - mv**2 - (lv / M)**2)
        a_r = np.sqrt(ev**2 - mv**2 - (lv / rv)**2)
        rN_th = (alpha * (ev + a_r) / a_r) / (ev + alpha)
        rT_th = (rv / M) * (alpha * (ev + a_r)**2 / a_r) / ((ev + alpha)**2)
        print(f"    Case (e={ev}, m={mv}, ell={lv}M, r={rv}M): alpha={alpha:.6f}, a(r)={a_r:.6f}, new/old: N^v={rN_th:.6f}, T_rr={rT_th:.6f}")
        for vv in vs:
            out = _eval_fixed_r_slice(M, ev, mv, lv, rv, vv)
            I_Nv, I_Trr, I_Nr, I_Trrup, I_S = out['num']
            P_Nv, P_Trr, P_Nr, P_Trrup, P_S = out['new']
            O_Nv, O_Trr = out['old']
            print(f"      v={vv:7.0f}: N^v/new={I_Nv/P_Nv:.6f} (vs old={I_Nv/O_Nv:.6f}), "
                  f"T_rr/new={I_Trr/P_Trr:.6f} (vs old={I_Trr/O_Trr:.6f}), "
                  f"N^r/new={I_Nr/P_Nr:.6f}, T^rr/new={I_Trrup/P_Trrup:.6f}, S/new={I_S/P_S:.6f}")
            if vv >= 100000.0:
                for num_v, pred_v in zip(out['num'], out['new']):
                    assert abs(num_v / pred_v - 1.0) < 0.002

    # Full ell-integrated check over ell in [0.2M, 1.8M] at e=2, m=0, r=2M, v=20000
    ells = np.linspace(0.2, 1.8, 13)
    w_ell = np.sin(np.pi * (ells - 0.2) / 1.6)**2
    ev, mv, rv, vv = 2.0, 0.0, 2.0, 20000.0
    num_Nv_arr, new_Nv_arr, old_Nv_arr = [], [], []
    num_T_arr, new_T_arr, old_T_arr = [], [], []
    for lv, wl in zip(ells, w_ell):
        out = _eval_fixed_r_slice(M, ev, mv, lv, rv, vv)
        fac = 2.0 * np.pi * lv * wl
        num_Nv_arr.append(fac * out['num'][0]); new_Nv_arr.append(fac * out['new'][0]); old_Nv_arr.append(fac * out['old'][0])
        num_T_arr.append(fac * out['num'][1]); new_T_arr.append(fac * out['new'][1]); old_T_arr.append(fac * out['old'][1])
    Nv_num = float(np.trapezoid(num_Nv_arr, ells))
    Nv_new = float(np.trapezoid(new_Nv_arr, ells))
    Nv_old = float(np.trapezoid(old_Nv_arr, ells))
    T_num = float(np.trapezoid(num_T_arr, ells))
    T_new = float(np.trapezoid(new_T_arr, ells))
    T_old = float(np.trapezoid(old_T_arr, ells))
    print(f"    Full ell-integral [0.2M,1.8M] (e=2, m=0, r=2M, v=20000): "
          f"N^v/new={Nv_num/Nv_new:.6f} (vs old={Nv_num/Nv_old:.6f}), "
          f"T_rr/new={T_num/T_new:.6f} (vs old={T_num/T_old:.6f})")
    assert abs(Nv_num / Nv_new - 1.0) < 0.005 and abs(T_num / T_new - 1.0) < 0.005

    # Overlap matching as r -> M^+ (1/v << r - M << M)
    ev, mv, lv = 2.0, 0.0, 1.5
    alpha = np.sqrt(ev**2 - mv**2 - (lv / M)**2)
    for dr_ov in [0.01, 0.001]:
        r_ov = M + dr_ov
        a_ov = np.sqrt(ev**2 - mv**2 - (lv / r_ov)**2)
        rat_N = (alpha * (ev + a_ov) / a_ov) / (ev + alpha)
        rat_T = (r_ov / M) * (alpha * (ev + a_ov)**2 / a_ov) / ((ev + alpha)**2)
        print(f"    Overlap matching r-M={dr_ov:.3f}M: fixed-r / boundary-layer -> N^v={rat_N:.6f}, T_rr={rat_T:.6f}")
        if dr_ov == 0.001:
            assert abs(rat_N - 1.0) < 0.002 and abs(rat_T - 1.0) < 0.002
    print("  [PASS] Theorem 2 verified.")


# =============================================================================
# CHECK 3: THEOREM 3 (Fixed Subextremal RN Photon Sphere, Lyap & Transient)
# =============================================================================
def check_theorem3():
    print("\n" + "=" * 78)
    print("CHECK 3: THEOREM 3 — NEAR-EXTREMAL PHOTON SPHERE, LYAPUNOV & TRANSIENT")
    print("=" * 78)
    M, e_val, ell_val = 1.0, 2.0, 1.0
    for m_val in [0.0, 0.5]:
        alpha = np.sqrt(e_val**2 - m_val**2 - (ell_val / M)**2)
        print(f"  m = {m_val}, e = {e_val}, ell = {ell_val}, alpha = {alpha:.6f}:")
        for dQ in [1e-2, 1e-3, 1e-4, 1e-5]:
            Q = M * (1.0 - dQ)
            rp = M + np.sqrt(M**2 - Q**2)
            rm = M - np.sqrt(M**2 - Q**2)
            kappa = (rp - rm) / (2.0 * rp**2)
            def Vp(r):
                D = (r - rp)*(r - rm) / r**2
                return e_val*Q/r + np.sqrt(max(D, 0.0))*np.sqrt(m_val**2 + ell_val**2/r**2)
            opt = minimize_scalar(lambda r: -Vp(r), bounds=(rp + 1e-12, 3.0*M), method='bounded', options={'xatol': 1e-14})
            r_ph, E_ph = opt.x, -opt.fun
            D_ph = (r_ph - rp)*(r_ph - rm) / r_ph**2
            Dp = 2.0*M/r_ph**2 - 2.0*Q**2/r_ph**3
            Dpp = -4.0*M/r_ph**3 + 6.0*Q**2/r_ph**4
            mu2 = m_val**2 + ell_val**2 / r_ph**2
            mu2_p = -2.0*ell_val**2 / r_ph**3
            mu2_pp = 6.0*ell_val**2 / r_ph**4
            pr_ph = np.sqrt(mu2 / D_ph)
            H_rp = 0.5*Dp - 0.5*mu2_p / pr_ph**2
            H_pp = mu2 / pr_ph**3
            H_rr = 0.5*Dpp*pr_ph + 0.5*mu2_pp/pr_ph + 2.0*e_val*Q/r_ph**3
            lam = np.sqrt(H_rp**2 - H_rr * H_pp)
            r_ratio = (r_ph - rp) / (kappa * M**2 * (e_val - alpha) / alpha)
            E_ratio = (E_ph - e_val*Q/rp) / (kappa * M * (e_val - alpha))
            l_ratio = lam / kappa
            if dQ in (1e-3, 1e-5):
                print(f"    dQ={dQ:.0e}: kappa={kappa:.6f}, (r_ph-r_+)/pred={r_ratio:.6f}, (E_ph-eQ/r_+)/pred={E_ratio:.6f}, lam/kappa={l_ratio:.6f}")
        assert abs(r_ratio - 1.0) < 0.01 and abs(E_ratio - 1.0) < 0.01 and abs(l_ratio - 1.0) < 0.01

    # Exact near-horizon travel-time formula kappa*v_hit = ln(s / (s - 1))
    m_val = 0.0
    alpha = np.sqrt(e_val**2 - (ell_val / M)**2)
    mu2 = ell_val**2 / M**2
    max_tt_err = 0.0
    for s_val in [1.2, 2.0, 5.0]:
        def integ(y):
            A = s_val * (e_val - alpha) + e_val * y
            R = np.sqrt(A**2 - mu2 * (2.0*y + y**2))
            return mu2 / ((A + R) * R)
        val, _ = quad(integ, 0.0, np.inf, limit=300)
        exact = np.log(s_val / (s_val - 1.0))
        max_tt_err = max(max_tt_err, abs(val - exact))
    print(f"  Exact near-horizon travel-time identity max error: {max_tt_err:.2e} (< 1e-12)")
    assert max_tt_err < 1e-12

    # Direct exact-characteristic verification of transient horizon profiles at dQ = 1e-5
    dQ = 1e-5
    Q = M * (1.0 - dQ)
    rp = M + np.sqrt(M**2 - Q**2)
    rm = M - np.sqrt(M**2 - Q**2)
    kappa = (rp - rm) / (2.0 * rp**2)
    E_hor = e_val * Q / rp
    r_lo, r_hi = 2.0, 3.0
    E_lo, E_hi = e_val - 0.5, e_val + 0.5
    r0_grid = np.linspace(r_lo, r_hi, 2001)
    D0 = (r0_grid - rp) * (r0_grid - rm) / r0_grid**2
    A0 = E_hor - e_val * Q / r0_grid
    mu0 = ell_val**2 / r0_grid**2
    sq0 = np.sqrt(A0**2 - D0 * mu0)
    pr0_in = mu0 / (A0 + sq0)
    F0 = float(np.trapezoid((np.sin(np.pi * (r0_grid - r_lo))**4) * (pr0_in / sq0), r0_grid))
    I0_inf = ((e_val + alpha) / (2.0 * M**3)) * F0
    I1_c = ((e_val + alpha)**2 / (4.0 * M**4)) * F0

    def v_hit_sub(dE, r0):
        # Exact ingoing travel time from r0 to r_+ with E = E_hor + dE
        E = E_hor + dE
        def integ_x(x):
            r = rp + x
            D = x * (x + rp - rm) / (r * r)
            A = dE + e_val * Q * x / (rp * r)
            mu2_r = ell_val**2 / (r * r)
            rad = np.sqrt(A * A - D * mu2_r)
            return mu2_r / ((A + rad) * rad)
        pts = [0.0]
        cur = kappa * M**2
        while cur < (r0 - rp):
            pts.append(cur)
            cur *= 4.0
        pts.append(r0 - rp)
        tot = 0.0
        for a, b in zip(pts[:-1], pts[1:]):
            val, _ = quad(integ_x, a, b, epsabs=1e-9, epsrel=1e-10, limit=200)
            tot += val
        return tot

    print(f"  Direct exact-characteristic transient profiles at dQ={dQ:.0e} (kappa={kappa:.6f}):")
    for kv_target in [0.4, np.log(2.0), 1.5]:
        v_t = kv_target / kappa
        dE_est = kappa * M * (e_val - alpha) / (1.0 - np.exp(-kv_target))
        dE_min_ph = kappa * M * (e_val - alpha) * 1.0001
        def solve_dE(r0):
            # v_hit decreases with dE
            hi = dE_est * 1.5
            while v_hit_sub(hi, r0) > v_t:
                hi *= 1.5
            lo = max(dE_min_ph, dE_est * 0.6)
            while v_hit_sub(lo, r0) < v_t:
                lo = 0.5 * (lo + dE_min_ph)
            return brentq(lambda dE: v_hit_sub(dE, r0) - v_t, lo, hi, xtol=1e-14, rtol=1e-13)
        dE_a, dE_b = solve_dE(r_lo), solve_dE(r_hi)
        mu2_rp = ell_val**2 / rp**2
        pr_1, pr_2 = mu2_rp / (2.0 * max(dE_a, dE_b)), mu2_rp / (2.0 * min(dE_a, dE_b))
        prs = np.linspace(pr_1, pr_2, 41)
        fv = np.zeros_like(prs)
        for j, pr in enumerate(prs):
            if j == 0 or j == len(prs) - 1:
                continue
            dE = mu2_rp / (2.0 * pr)
            E = E_hor + dE
            v1 = v_hit_sub(dE, r_lo)
            v2 = v_hit_sub(dE, r_hi)
            if (v1 - v_t) * (v2 - v_t) <= 0.0:
                r0_j = brentq(lambda rr0: v_hit_sub(dE, rr0) - v_t, r_lo, r_hi, xtol=1e-13, rtol=1e-13)
                fv[j] = (np.sin(np.pi * (r0_j - r_lo))**4) * (np.sin(np.pi * (E - E_lo))**4)
        I0_num = float(np.trapezoid(fv, prs) / rp**2)
        I1_num = float(np.trapezoid(prs * fv, prs) / rp**2)
        I0_pred = I0_inf * np.exp(-kv_target)
        I1_pred = I1_c * np.exp(-kv_target) * (1.0 - np.exp(-kv_target)) / kappa
        print(f"    kappa*v={kv_target:.4f}: N^v/pred={I0_num/I0_pred:.5f}, T_rr/pred={I1_num/I1_pred:.5f}")
        assert abs(I0_num / I0_pred - 1.0) < 0.05 and abs(I1_num / I1_pred - 1.0) < 0.05

    print("  [PASS] Theorem 3 verified.")


# =============================================================================
# CHECK 4: THEOREM 4 (Kehle-Unger Constraint ODEs, Adjoint Frechet & IFT)
# =============================================================================
def check_theorem4():
    print("\n" + "=" * 78)
    print("CHECK 4: THEOREM 4 — BANACH CODIMENSION-1 THRESHOLD (2402.10190 Eqs. 3.69-3.70)")
    print("=" * 78)
    e_charge, r1, r2, eta, eps = 2.0, 0.35, 0.65, 1e-3, 1e-3

    def bump(x):
        out = np.zeros_like(x, dtype=float)
        mask = np.abs(x) < 1.0
        out[mask] = np.exp(-1.0 / (1.0 - x[mask]**2))
        return out
    bump_norm, _ = quad(lambda t: np.exp(-1.0 / (1.0 - t**2)), -1.0, 1.0)

    def dust_profile(r, Q2, xi_val):
        if r <= r1: return 0.0, 0.0
        if r >= r2: return Q2, 0.0
        x = np.log((r - r1) / (r2 - r))
        dx_dr = 1.0 / (r - r1) + 1.0 / (r2 - r)
        s = x - xi_val
        ex = np.exp(min(s*s, 50.0))
        u = s * ex
        if u > 40.0: return Q2, 0.0
        if u < -40.0: return 0.0, 0.0
        psi = 1.0 / (1.0 + np.exp(-u))
        dpsi_ds = psi * (1.0 - psi) * (1.0 + 2.0*s*s) * ex
        return Q2 * psi, Q2 * dpsi_ds * dx_dr

    def varpi_dust(xi_val, Q2):
        val, _ = quad(lambda rr: dust_profile(rr, Q2, xi_val)[0]**2 / (2.0 * rr**2), r1, r2, limit=200)
        return Q2**2 / (2.0 * r2) + val

    xi_star = brentq(lambda xi: varpi_dust(xi, 1.0) - 1.0, -5.0, 5.0)

    rs_tab = np.linspace(0.0, r2, 3001)
    q_dust = np.array([dust_profile(rr, 1.0, xi_star)[0] for rr in rs_tab])
    qp_dust = np.array([dust_profile(rr, 1.0, xi_star)[1] for rr in rs_tab])
    integrand_D = np.where(rs_tab > r1, q_dust**2 / np.maximum(rs_tab, 1e-12)**2, 0.0)
    cum_D = np.zeros_like(rs_tab)
    cum_D[1:] = np.cumsum(0.5 * (integrand_D[:-1] + integrand_D[1:]) * np.diff(rs_tab))
    check_D = np.where((rs_tab > r1) & (rs_tab < r2), 1.0 - cum_D / np.maximum(rs_tab, 1e-12), 1.0)

    N_main = np.where((rs_tab > r1) & (rs_tab < r2), (2.0 / (e_charge * np.maximum(rs_tab, 1e-12)**2)) * check_D**2 * qp_dust, 0.0)
    T_main = 3.0 * eps * N_main
    u_r = (rs_tab - 0.5*(r1 + r2)) / (0.5*(r2 - r1))
    dN1 = N_main * u_r
    dT1 = 3.0 * eps * dN1
    Lam = 20.0
    m_aux = (rs_tab > r1/3.0) & (rs_tab < 2.0*r1/3.0)
    N_aux = np.zeros_like(rs_tab)
    T_aux = np.zeros_like(rs_tab)
    vb = bump(6.0 * rs_tab[m_aux] / r1 - 3.0) / bump_norm
    N_aux[m_aux] = 2.0 * np.pi * eta * Lam * vb
    T_aux[m_aux] = 4.0 * np.pi * eta * (Lam**2 + 0.1) * vb

    def solve_and_adjoint(c0, c1):
        N_tot = (1.0 + c0) * N_main + c1 * dN1 + N_aux
        T_tot = (1.0 + c0) * T_main + c1 * dT1 + T_aux
        n = len(rs_tab)
        m_arr = np.zeros(n); Q_arr = np.zeros(n)
        def rhs_i(r, m, Q, Nv, Tv):
            if r < 1e-12: return 0.0, 0.0
            f2 = (1.0 - 2.0*m/r)**(-2)
            return 0.25*r**2*f2*Tv + 0.5*Q**2/r**2, 0.5*e_charge*r**2*f2*Nv
        for i in range(n - 1):
            dr = rs_tab[i+1] - rs_tab[i]
            r0, r1_ = rs_tab[i], rs_tab[i+1]; rm = 0.5*(r0 + r1_)
            Nm = 0.5*(N_tot[i] + N_tot[i+1]); Tm = 0.5*(T_tot[i] + T_tot[i+1])
            k1m, k1q = rhs_i(r0, m_arr[i], Q_arr[i], N_tot[i], T_tot[i])
            k2m, k2q = rhs_i(rm, m_arr[i]+0.5*dr*k1m, Q_arr[i]+0.5*dr*k1q, Nm, Tm)
            k3m, k3q = rhs_i(rm, m_arr[i]+0.5*dr*k2m, Q_arr[i]+0.5*dr*k2q, Nm, Tm)
            k4m, k4q = rhs_i(r1_, m_arr[i]+dr*k3m, Q_arr[i]+dr*k3q, N_tot[i+1], T_tot[i+1])
            m_arr[i+1] = m_arr[i] + (dr/6.0)*(k1m + 2*k2m + 2*k3m + k4m)
            Q_arr[i+1] = Q_arr[i] + (dr/6.0)*(k1q + 2*k2q + 2*k3q + k4q)
        m_e, Q_e = m_arr[-1], Q_arr[-1]
        varpi_e = m_e + 0.5 * Q_e**2 / r2
        P_val = Q_e / varpi_e

        lm = np.zeros(n); lq = np.zeros(n)
        lm[-1] = -Q_e / varpi_e**2
        lq[-1] = (varpi_e - Q_e**2 / r2) / varpi_e**2
        def adj_rhs(r, m, Q, Nv, Tv, l_m, l_q):
            if r < 1e-12: return 0.0, 0.0
            f3 = (1.0 - 2.0*m/r)**(-3)
            return -(r*f3*Tv*l_m + 2.0*e_charge*r*f3*Nv*l_q), -((Q/r**2)*l_m)
        for i in range(n - 1, 0, -1):
            dr = rs_tab[i] - rs_tab[i-1]
            r_hi, r_lo = rs_tab[i], rs_tab[i-1]; rm = 0.5*(r_hi + r_lo)
            mm = 0.5*(m_arr[i] + m_arr[i-1]); Qm = 0.5*(Q_arr[i] + Q_arr[i-1])
            Nm = 0.5*(N_tot[i] + N_tot[i-1]); Tm = 0.5*(T_tot[i] + T_tot[i-1])
            k1m, k1q = adj_rhs(r_hi, m_arr[i], Q_arr[i], N_tot[i], T_tot[i], lm[i], lq[i])
            k2m, k2q = adj_rhs(rm, mm, Qm, Nm, Tm, lm[i]-0.5*dr*k1m, lq[i]-0.5*dr*k1q)
            k3m, k3q = adj_rhs(rm, mm, Qm, Nm, Tm, lm[i]-0.5*dr*k2m, lq[i]-0.5*dr*k2q)
            k4m, k4q = adj_rhs(r_lo, m_arr[i-1], Q_arr[i-1], N_tot[i-1], T_tot[i-1], lm[i]-dr*k3m, lq[i]-dr*k3q)
            lm[i-1] = lm[i] - (dr/6.0)*(k1m + 2*k2m + 2*k3m + k4m)
            lq[i-1] = lq[i] - (dr/6.0)*(k1q + 2*k2q + 2*k3q + k4q)

        f2 = (1.0 - 2.0 * np.where(rs_tab > 1e-12, m_arr / np.maximum(rs_tab, 1e-12), 0.0))**(-2)
        wt_T = lm * 0.25 * rs_tab**2 * f2
        wt_N = lq * 0.5 * e_charge * rs_tab**2 * f2
        dP0 = float(np.trapezoid(wt_T * T_main + wt_N * N_main, rs_tab))
        dP1 = float(np.trapezoid(wt_T * dT1 + wt_N * dN1, rs_tab))
        return P_val, varpi_e, Q_e, dP0, dP1, float(np.max(2.0*m_arr[1:]/rs_tab[1:]))

    c0_star = brentq(lambda c0: solve_and_adjoint(c0, 0.0)[0] - 1.0, -0.5, 0.5)
    P0, M0, Q0, dP0, dP1, max_2mr = solve_and_adjoint(c0_star, 0.0)
    h = 1e-6
    fd0 = (solve_and_adjoint(c0_star + h, 0.0)[0] - solve_and_adjoint(c0_star - h, 0.0)[0]) / (2.0*h)
    fd1 = (solve_and_adjoint(c0_star, h)[0] - solve_and_adjoint(c0_star, -h)[0]) / (2.0*h)
    c0_p = brentq(lambda c0: solve_and_adjoint(c0, 1e-4)[0] - 1.0, -0.5, 0.5)
    c0_m = brentq(lambda c0: solve_and_adjoint(c0, -1e-4)[0] - 1.0, -0.5, 0.5)
    slope_act = (c0_p - c0_m) / 2e-4
    slope_ift = -dP1 / dP0
    print(f"  KU dust xi_* = {xi_star:.8f}, critical c0_* = {c0_star:+.8f}, max(2m/r) = {max_2mr:.4f} < 1")
    print(f"  Adjoint dP/dc0 = {dP0:+.8f} vs FD = {fd0:+.8f} (err {abs(dP0-fd0):.2e})")
    print(f"  Adjoint dP/dc1 = {dP1:+.8f} vs FD = {fd1:+.8f} (err {abs(dP1-fd1):.2e})")
    print(f"  IFT tangent slope -dP1/dP0 = {slope_ift:+.8f} vs actual = {slope_act:+.8f} (err {abs(slope_act-slope_ift):.2e})")
    assert max_2mr < 0.9 and abs(dP0 - fd0) < 1e-5 and abs(dP1 - fd1) < 1e-5 and abs(slope_act - slope_ift) < 1e-5
    print("  [PASS] Theorem 4 verified.")


# =============================================================================
# CHECK 5-pre: PROPOSITION 5 (Corrected Formal Self-Similar Reduction)
# =============================================================================
def check_proposition5_formal():
    print("\n" + "=" * 78)
    print("CHECK 5-pre: PROPOSITION 5 — CORRECTED FORMAL SELF-SIMILAR REDUCTION")
    print("=" * 78)
    M = 1.0
    max_lin_res = 0.0
    for (e, m, ell) in [(2.0, 0.0, 1.0), (2.0, 0.0, 1.5), (2.0, 0.5, 1.0)]:
        alpha = np.sqrt(e**2 - m**2 - ell**2 / M**2)
        mu2 = m**2 + ell**2 / M**2
        Xs = np.linspace(0.0, 8.0, 50)
        P0 = M * (e + alpha) / (2*M**2 + Xs)
        P0p = -M * (e + alpha) / (2*M**2 + Xs)**2
        VX = Xs + 0.5 * (Xs**2 / M**2) - 0.5 * mu2 / P0**2
        VP = -P0 - (Xs / M**2) * P0 + e / M
        # Verify invariant manifold P0'(X)*VX = VP
        res_im = np.max(np.abs(P0p * VX - VP))
        # Verify stationary continuity eq d_X(VX * rho0) = rho0 for rho0 = (2 M^2 + X)^(-2)
        rho0 = 1.0 / (2*M**2 + Xs)**2
        # d_X(VX * rho0) = VX'*rho0 + VX*rho0'
        # Exact VX(X) = (2M^2 + X)*(alpha*X - M^2*(e - alpha)) / (M^2*(e + alpha))
        d_VXrho = ((2*M**2 + Xs) * alpha + (alpha*Xs - M**2*(e - alpha)) - 2.0*(alpha*Xs - M**2*(e - alpha))) / (M**2 * (e + alpha) * (2*M**2 + Xs)**2)
        res_ct = np.max(np.abs(d_VXrho - rho0))
        max_lin_res = max(max_lin_res, float(res_im), float(res_ct))

        # Check O(eps) first-order backreaction onto H_ss with exact B*A_sc eq and null-horizon BC:
        eps = 1e-6
        S0 = eps * 4.0 * (e - alpha) / (e + alpha)
        c_r = eps * 2.0 * M**2 * (e - alpha)**2 / (e + alpha)**2
        c_q = eps * 4.0 * M**2 * e * (e - alpha) / (e + alpha)**2
        assert abs((c_q - c_r) - 0.5 * M**2 * S0) < 1e-18

        def T_fn(Y): return eps * 2.0 * (2*M**2)**2 / (2*M**2 + Y)**3
        def Tp_fn(Y): return -3.0 * T_fn(Y) / (2*M**2 + Y)
        def B_fn(Y): return np.exp(-eps * (2*M**2)**2 / (2*M**2 + Y)**2)
        def Bp_fn(Y): return B_fn(Y) * T_fn(Y)
        def Bpp_fn(Y): return B_fn(Y) * (T_fn(Y)**2 + Tp_fn(Y))
        def Q_fn(Y): return eps * 2.0 * (2*M**2)**2 * e / ((e + alpha) * (2*M**2 + Y)**2)
        def q_rel(Y): return eps * (4.0 * M**2 * e / (e + alpha)) * Y / (2*M**2 + Y)
        def S_fn(Y): return eps * 2.0 * (2*M**2)**2 * (e - alpha) / (M**2 * (e + alpha) * (2*M**2 + Y))
        def Sp_fn(Y): return -S_fn(Y) / (2*M**2 + Y)
        def fp(Y): return B_fn(Y) * (2.0*(Y - q_rel(Y))/M**2 + S0 - S_fn(Y))
        def fpp(Y):
            g = 2.0*(Y - q_rel(Y))/M**2 + S0 - S_fn(Y)
            gp = 2.0*(1.0 - Q_fn(Y))/M**2 - Sp_fn(Y)
            return Bp_fn(Y)*g + B_fn(Y)*gp
        def f_fn(Y):
            val, _ = quad(fp, 0.0, Y, epsabs=1e-15, epsrel=1e-13)
            return 2.0 * c_r + val

        # Check exact rational O(eps) formula f(Y) - 2*c_r = (Y^2/M^2)*(1 - 4*eps*M^2/(2*M^2+Y)) + O(eps^2)
        Y_test = 1.3
        f_num = f_fn(Y_test) - 2.0 * c_r
        f_rat = (Y_test**2 / M**2) * (1.0 - 4.0 * eps * M**2 / (2*M**2 + Y_test))
        rat_err = abs(f_num - f_rat) / (eps**2)

        def eqs(z):
            Y, P = z
            return [(Y - c_r) + 0.5*f_fn(Y) - 0.5*B_fn(Y)*mu2 / P**2,
                    -P - 0.5*fp(Y)*P - 0.5*Bp_fn(Y)*mu2 / P + (e/M)*B_fn(Y)]
        sol = root(eqs, [M**2*(e - alpha)/alpha, alpha/M], tol=1e-15)
        Ys, Ps = sol.x
        H_XP = 1.0 + 0.5*fp(Ys) - 0.5*Bp_fn(Ys)*mu2 / Ps**2
        H_PP = B_fn(Ys)*mu2 / Ps**3
        H_XX = 0.5*fpp(Ys)*Ps + 0.5*Bpp_fn(Ys)*mu2 / Ps - (e/M)*Bp_fn(Ys)
        lam = np.sqrt(H_XP**2 - H_XX*H_PP)
        print(f"  (e={e:.1f}, m={m:.1f}, ell={ell:.1f}): c_q-c_r=(M^2/2)S(0) exact, rational O(eps) err/eps^2={rat_err:.3f}, |lam-1|/eps={abs(lam-1)/eps:.2e}")
        assert abs(lam - 1.0) / eps < 1e-4

    print(f"  Linear filament exactness max residual (invariant manifold & continuity): {max_lin_res:.2e}")
    assert max_lin_res < 1e-13
    print("  [PASS] Proposition 5 formal reduction verified.")


# =============================================================================
# CHECK 5a-5d: NUMERICAL NONLINEAR 1+1D SPHERICAL EMV PDE EXTENSION
# =============================================================================
def build_cloud_stretched(Nr_p=35, Np_p=240, r_min=2.0, r_max=3.0,
                          e_val=2.0, m_val=0.0, ell_val=1.0,
                          E_min=1.5, E_max=2.5, N_tot=0.02,
                          M_ref=1.0, Q_ref=1.0, sinh_beta=4.5):
    rs_1d = np.linspace(r_min, r_max, Nr_p, endpoint=False) + 0.5*(r_max - r_min)/Nr_p
    dr0 = (r_max - r_min) / Nr_p
    E_center = 0.5 * (E_min + E_max)
    half_w = 0.5 * (E_max - E_min)
    etas = np.linspace(-1.0, 1.0, Np_p, endpoint=False) + 1.0 / Np_p
    deta = 2.0 / Np_p
    Es_1d = E_center + half_w * np.sinh(sinh_beta * etas) / np.sinh(sinh_beta)
    dE_1d = half_w * sinh_beta * np.cosh(sinh_beta * etas) / np.sinh(sinh_beta) * deta

    RR, EE = np.meshgrid(rs_1d, Es_1d, indexing='ij')
    _, DE = np.meshgrid(np.ones(Nr_p), dE_1d, indexing='ij')
    r_p, E_p, dE_p = RR.ravel(), EE.ravel(), DE.ravel()
    wr = np.sin(np.pi * (r_p - r_min) / (r_max - r_min))**4
    wE = np.sin(np.pi * (E_p - E_min) / (E_max - E_min))**4
    g_E = N_tot * (wr / (0.375*(r_max - r_min))) * (wE / (0.375*(E_max - E_min)))
    w_p = g_E * dr0 * dE_p
    w_p *= (N_tot / np.sum(w_p))

    D0 = 1.0 - 2.0*M_ref/r_p + Q_ref**2 / r_p**2
    A0 = E_p - e_val * Q_ref / r_p
    mu2 = m_val**2 + ell_val**2 / r_p**2
    pr_p = mu2 / (A0 + np.sqrt(A0**2 - D0 * mu2))

    G_crit = N_tot * (np.sin(np.pi*(e_val - E_min)/(E_max - E_min))**4) / (0.375*(E_max - E_min))
    alpha = np.sqrt(e_val**2 - m_val**2 - (ell_val / M_ref)**2)
    c_inf_lin = G_crit * (e_val + alpha)**2 / (4.0 * M_ref)
    return (r_p, pr_p, w_p, np.full_like(r_p, e_val), np.full_like(r_p, m_val),
            np.full_like(r_p, ell_val), {'G_crit': G_crit, 'alpha': alpha, 'c_inf_lin': c_inf_lin})


def check_nonlinear_conservation():
    print("\n" + "=" * 78)
    print("CHECK 5a: NONLINEAR EMV PDE — EXACT ADM CONSERVATION & 2ND-ORDER CONVERGENCE")
    print("=" * 78)
    for label, m_val in [("m=0.0 (massless)", 0.0), ("m=0.4 (massive)", 0.4)]:
        errs = []
        for Nr, Np, dt in [(400, 4000, 0.02), (800, 16000, 0.01)]:
            solver = SphericalEMVSolver(Nr=Nr, r_scale=2.0)
            n_r = int(np.sqrt(Np * 4)); n_p = Np // n_r
            rs = np.linspace(2.0, 4.0, n_r, endpoint=False) + 1.0 / n_r
            ps = np.linspace(0.6, 1.4, n_p, endpoint=False) + 0.4 / n_p
            RR, PP = np.meshgrid(rs, ps, indexing='ij')
            r_p, pr_p = RR.ravel().copy(), PP.ravel().copy()
            w_p = (np.sin(np.pi*(r_p-2.0)/2.0)**2) * (np.sin(np.pi*(pr_p-0.6)/0.8)**2)
            w_p = w_p / np.sum(w_p) * 0.5
            e_p = np.full_like(r_p, 1.8); m_p = np.full_like(r_p, m_val); ell_p = np.full_like(r_p, 1.2)
            f0 = solver.deposit_and_solve_fields(r_p, pr_p, w_p, e_p, m_p, ell_p)
            M0, Q0 = f0['M_tot'], f0['Q_tot']
            max_dM = 0.0
            for _ in range(int(round(2.5 / dt))):
                r_p, pr_p, fc = solver.step_rk4(r_p, pr_p, dt, w_p, e_p, m_p, ell_p)
                max_dM = max(max_dM, abs(fc['M_tot'] - M0) / M0)
            fe = solver.deposit_and_solve_fields(r_p, pr_p, w_p, e_p, m_p, ell_p)
            dQ = abs(fe['Q_tot'] - Q0) / Q0
            errs.append(max_dM)
            print(f"  {label} | Nr={Nr:4d}, Np={len(r_p):5d}, dt={dt:.3f}: max|dM|/M={max_dM:.2e}, |dQ|/Q={dQ:.2e}")
            assert dQ < 1e-13
        conv_ratio = errs[0] / errs[1]
        print(f"  --> 2nd-order convergence ratio (Nr=400 / Nr=800): {conv_ratio:.2f}x (expected ~4.0x)")
        assert conv_ratio > 3.5 and errs[1] < 2e-6
    print("  [PASS] Check 5a verified.")


def check_nonlinear_horizon_hair_and_massive():
    print("\n" + "=" * 78)
    print("CHECK 5b: NUMERICAL NONLINEAR HAIR, RAYCHAUDHURI JUMP & MASSIVE DISPERSION")
    print("=" * 78)

    def run_ext(Q_core, N_tot, m_val=0.0, v_end=60.0, dt=0.05, Nr=600, Nr_p=30, Np_p=200,
                stop_on_trap=False, cluster_r=1.022):
        solver = SphericalEMVSolver(Nr=Nr, r_scale=2.0, cluster_r=cluster_r, cluster_strength=0.65, cluster_width=0.06)
        r_p, pr_p, w_p, e_p, m_p, ell_p, meta = build_cloud_stretched(
            Nr_p=Nr_p, Np_p=Np_p, m_val=m_val, N_tot=N_tot, M_ref=1.0, Q_ref=Q_core
        )
        f_tmp = solver.deposit_and_solve_fields(r_p, pr_p, w_p, e_p, m_p, ell_p, Q_core=Q_core)
        idx_m = np.searchsorted(solver.rf, 1.5)
        r_m, b_m = solver.rf[idx_m], f_tmp['b'][idx_m]
        M_tot = 1.0*b_m + (1.0 - b_m)*(Q_core**2 / (2.0*r_m)) + (f_tmp['W'][-1] - f_tmp['W'][idx_m])
        Q_tot = f_tmp['Q_tot']
        n_steps = int(round(v_end / dt))
        v = 0.0; snaps = []
        for step in range(n_steps + 1):
            alive = (r_p > 0.75) & (r_p < 500.0) & (pr_p > 1e-10)
            if not np.all(alive):
                r_p, pr_p, w_p, e_p, m_p, ell_p = r_p[alive], pr_p[alive], w_p[alive], e_p[alive], m_p[alive], ell_p[alive]
            if len(r_p) == 0: break
            if step == n_steps or (stop_on_trap and step % 20 == 0) or (not stop_on_trap and step % max(1, n_steps // 6) == 0):
                f = solver.deposit_and_solve_fields(r_p, pr_p, w_p, e_p, m_p, ell_p,
                                                    integrate_from_inf=True, Q_tot_fixed=Q_tot, M_tot_fixed=M_tot)
                mask = solver.rf >= 0.80
                a_m = f['a'][mask]
                if float(np.min(a_m)) <= 0.0 and stop_on_trap:
                    return {'trapped': True}
                if not stop_on_trap:
                    rf_m = solver.rf[mask]
                    neg = np.where(a_m <= 0.0)[0]
                    ih = int(neg[-1]) if len(neg) > 0 else int(np.argmin(a_m))
                    r_h = float(rf_m[ih]); b_h = float(f['b'][mask][ih])
                    q_h = float(f['q'][mask][ih]); w_h = float(f['m'][mask][ih] + 0.5*q_h**2/r_h)
                    Trr_h = float(4.0*np.pi*r_h*f['Trr'][mask][ih])
                    rq_h = float(4.0*np.pi*r_h**2*f['rho_q'][mask][ih])
                    n_mid = float(np.sum(w_p[(r_p >= 1.3) & (r_p <= 5.0)]))
                    snaps.append((v, float(np.min(a_m)), r_h, b_h, -np.log(max(b_h, 1e-30)), Trr_h, rq_h, q_h/w_h, n_mid))
            if step == n_steps: break
            r_p, pr_p, _ = solver.step_rk4(r_p, pr_p, dt, w_p, e_p, m_p, ell_p,
                                           integrate_from_inf=True, Q_tot_fixed=Q_tot, M_tot_fixed=M_tot)
            v += dt
        return {'trapped': False, 'snaps': snaps, 'meta': meta, 'M_tot': M_tot, 'Q_tot': Q_tot}

    def bisect_q(N_tot, m_val, Nr, Nr_p, Np_p, dt, v_end=55.0):
        Ql, Qh = 1.0, 1.0 + 0.5*N_tot
        for _ in range(10):
            Qm = 0.5*(Ql + Qh)
            if run_ext(Qm, N_tot, m_val=m_val, v_end=35.0, dt=0.07, Nr=350, Nr_p=20, Np_p=100, stop_on_trap=True)['trapped']:
                Ql = Qm
            else:
                Qh = Qm
        Qc = 0.5*(Ql + Qh); hw = max(Qh - Ql, 1e-4)*2.5
        Ql, Qh = max(1.0, Qc - hw), Qc + hw
        for _ in range(10):
            Qm = 0.5*(Ql + Qh)
            if run_ext(Qm, N_tot, m_val=m_val, v_end=min(v_end, 50.0), dt=dt, Nr=Nr, Nr_p=Nr_p, Np_p=Np_p, stop_on_trap=True)['trapped']:
                Ql = Qm
            else:
                Qh = Qm
        return Ql, Qh

    print("  [1] Nonlinear massless (m=0.0, N=0.02) 2-resolution convergence at v=60:")
    res_list = []
    for (Nr, Nr_p, Np_p, dt) in [(400, 25, 150, 0.08), (800, 35, 250, 0.05)]:
        Ql, Qh = bisect_q(0.02, 0.0, Nr, Nr_p, Np_p, dt, v_end=60.0)
        res = run_ext(Qh, 0.02, m_val=0.0, v_end=60.0, dt=dt, Nr=Nr, Nr_p=Nr_p, Np_p=Np_p)
        vv, am, rh, bh, ir, trr, rq, rat, nmid = res['snaps'][-1]
        res_list.append((0.5*(Ql+Qh), bh, ir, trr/vv, rq))
        print(f"    Nr={Nr:4d}, Np={Nr_p*Np_p:4d}: Q_crit={0.5*(Ql+Qh):.8f}, b_h={bh:.5f}, -ln(b_h)={ir:.5f} (c_lin={res['meta']['c_inf_lin']:.5f}), 4pirTrr/v={trr/vv:.5f}, 4pir2rq={rq:.5f}")
    assert abs(res_list[0][0] - res_list[1][0]) < 2e-4
    assert abs(res_list[0][1] - res_list[1][1]) < 0.015 and res_list[1][1] < 0.85
    assert abs(res_list[0][3] - res_list[1][3]) / res_list[1][3] < 0.05

    print("  [2] Nonlinear massive (m=0.5 < e=2.0, N=0.02) horizon hair & exterior dispersion:")
    Ql_m, Qh_m = bisect_q(0.02, 0.5, 600, 30, 220, 0.06, v_end=60.0)
    res_m = run_ext(Qh_m, 0.02, m_val=0.5, v_end=90.0, dt=0.06, Nr=600, Nr_p=30, Np_p=220)
    for row in res_m['snaps'][2:]:
        vv, am, rh, bh, ir, trr, rq, rat, nmid = row
        print(f"    v={vv:5.1f}: a_min={am:+.2e}, b_h={bh:.5f}, -ln(b_h)={ir:.5f}, 4pirTrr/v={trr/vv:.5f}, 4pir2rq={rq:.5f}, N_mid[1.3,5]={nmid:.3e}")
    s_early, s_late = res_m['snaps'][2], res_m['snaps'][-1]
    assert s_late[3] < 0.87
    assert s_late[5] / s_late[0] > 0.10
    assert s_late[6] > 0.10
    assert s_late[8] < 0.25 * s_early[8]
    print("  [PASS] Check 5b verified.")


def check_nonlinear_transient_scaling():
    print("\n" + "=" * 78)
    print("CHECK 5c: NUMERICAL NONLINEAR SUBEXTREMAL TRANSIENT PEAK SCALING")
    print("=" * 78)
    N_tot, e_val, m_val, ell_val = 0.01, 2.0, 0.0, 1.0
    Nr, Nr_p, Np_p, dt = 800, 35, 260, 0.05
    solver = SphericalEMVSolver(Nr=Nr, r_scale=2.0, cluster_r=1.03, cluster_strength=0.60, cluster_width=0.08)

    def run_sub(Q_core, v_end=120.0, stop_on_trap=False):
        r_p, pr_p, w_p, e_p, m_p, ell_p, meta = build_cloud_stretched(
            Nr_p=Nr_p, Np_p=Np_p, e_val=e_val, m_val=m_val, ell_val=ell_val,
            E_min=1.5, E_max=2.5, N_tot=N_tot, M_ref=1.0, Q_ref=Q_core
        )
        f_tmp = solver.deposit_and_solve_fields(r_p, pr_p, w_p, e_p, m_p, ell_p, Q_core=Q_core)
        idx_m = np.searchsorted(solver.rf, 1.5)
        r_m, b_m = solver.rf[idx_m], f_tmp['b'][idx_m]
        M_tot = 1.0*b_m + (1.0 - b_m)*(Q_core**2 / (2.0*r_m)) + (f_tmp['W'][-1] - f_tmp['W'][idx_m])
        Q_tot = f_tmp['Q_tot']
        n_steps = int(round(v_end / dt))
        v = 0.0; peak_Trr = 0.0; v_peak = 0.0; kappa_f = 0.0
        for step in range(n_steps + 1):
            alive = (r_p > 0.75) & (r_p < 500.0) & (pr_p > 1e-10)
            if not np.all(alive):
                r_p, pr_p, w_p, e_p, m_p, ell_p = r_p[alive], pr_p[alive], w_p[alive], e_p[alive], m_p[alive], ell_p[alive]
            if len(r_p) == 0: break
            if step % (20 if stop_on_trap else 8) == 0 or step == n_steps:
                f = solver.deposit_and_solve_fields(r_p, pr_p, w_p, e_p, m_p, ell_p,
                                                    integrate_from_inf=True, Q_tot_fixed=Q_tot, M_tot_fixed=M_tot)
                mask = solver.rf >= 0.80
                rf_m = solver.rf[mask]; a_m = f['a'][mask]
                neg = np.where(a_m <= 0.0)[0]
                if len(neg) > 0:
                    if stop_on_trap: return {'trapped': True}
                    ih = int(neg[-1])
                    if ih + 1 < len(rf_m) and a_m[ih + 1] > 0.0:
                        t_r = -a_m[ih] / (a_m[ih + 1] - a_m[ih])
                        r_pl = rf_m[ih] + t_r * (rf_m[ih + 1] - rf_m[ih])
                        Trr_a = 4.0 * np.pi * rf_m * f['Trr'][mask]
                        Trr_H = float((1.0 - t_r)*Trr_a[ih] + t_r*Trr_a[ih + 1])
                        q_h = float((1.0 - t_r)*f['q'][mask][ih] + t_r*f['q'][mask][ih + 1])
                        m_h = float((1.0 - t_r)*f['m'][mask][ih] + t_r*f['m'][mask][ih + 1])
                    else:
                        r_pl = float(rf_m[ih])
                        Trr_H = float(4.0*np.pi*r_pl*f['Trr'][mask][ih])
                        q_h = float(f['q'][mask][ih]); m_h = float(f['m'][mask][ih])
                    w_h = m_h + 0.5*q_h**2/r_pl
                    if v >= 10.0 and Trr_H > peak_Trr:
                        peak_Trr = Trr_H; v_peak = v
                    if step == n_steps and w_h > q_h:
                        rp_f = w_h + np.sqrt(w_h**2 - q_h**2)
                        rm_f = w_h - np.sqrt(w_h**2 - q_h**2)
                        kappa_f = (rp_f - rm_f) / (2.0 * rp_f**2)
            if step == n_steps: break
            r_p, pr_p, _ = solver.step_rk4(r_p, pr_p, dt, w_p, e_p, m_p, ell_p,
                                           integrate_from_inf=True, Q_tot_fixed=Q_tot, M_tot_fixed=M_tot)
            v += dt
        return {'trapped': False, 'peak_Trr': peak_Trr, 'v_peak': v_peak, 'kappa_f': kappa_f, 'meta': meta}

    Ql, Qh = 1.0004, 1.0008
    for _ in range(11):
        Qm = 0.5*(Ql + Qh)
        if run_sub(Qm, v_end=45.0, stop_on_trap=True)['trapped']:
            Ql = Qm
        else:
            Qh = Qm
    Q_crit = 0.5*(Ql + Qh)
    print(f"  Bisected Q_crit (N=0.01) = {Q_crit:.8f}")
    dQs = [8e-4, 4e-4, 2e-4, 1e-4, 5e-5]
    kappas, peaks = [], []
    for dQ in dQs:
        v_end = min(220.0, max(100.0, 2.2 / np.sqrt(2.0 * dQ)))
        r = run_sub(Q_crit - dQ, v_end=v_end)
        kf, pk, vp = r['kappa_f'], r['peak_Trr'], r['v_peak']
        c_lin = r['meta']['c_inf_lin']
        kappas.append(kf); peaks.append(pk)
        print(f"    dQ={dQ:.1e}: kappa_f={kf:.5f}, peak_Trr={pk:7.4f} (Thm 3 pred {c_lin/(4*kf):7.4f}, ratio={pk/(c_lin/(4*kf)):.3f}), v_peak={vp:5.1f}")
    sl_k = float(np.polyfit(np.log(dQs), np.log(kappas), 1)[0])
    sl_p = float(np.polyfit(np.log(dQs), np.log(peaks), 1)[0])
    print(f"  Fitted exponents: kappa_f ~ dQ^{sl_k:+.4f} (pred +0.50), peak_Trr ~ dQ^{sl_p:+.4f} (pred -0.50)")
    assert 0.43 < sl_k < 0.54 and -0.56 < sl_p < -0.44
    print("  [PASS] Check 5c verified.")


def check_regular_center_extremal_collapse():
    print("\n" + "=" * 78)
    print("CHECK 5d: NUMERICAL 100% REGULAR-CENTER EXTREMAL BH COLLAPSE (m=0, m=0.5)")
    print("=" * 78)

    def build_rc(p1, N_out=0.0, ell_out=0.9, m_val=0.0, e_val=2.0, ell_in=None,
                 N_in=0.50, Nr_in=24, Np_in=6, Nr_out=20, Np_out=100):
        if ell_in is None:
            ell_in = 0.55 if m_val == 0.0 else 0.40
        r_lo, r_hi = 1.6, 2.0
        r_in_1d = np.linspace(r_lo, r_hi, Nr_in, endpoint=False) + 0.5*(r_hi - r_lo)/Nr_in
        p_lo, p_hi = 0.94 * p1, 1.06 * p1
        p_in_1d = np.linspace(p_lo, p_hi, Np_in, endpoint=False) + 0.5*(p_hi - p_lo)/Np_in
        RR1, PP1 = np.meshgrid(r_in_1d, p_in_1d, indexing='ij')
        r1, pr1 = RR1.ravel(), PP1.ravel()
        w1 = (np.sin(np.pi*(r1 - r_lo)/(r_hi - r_lo))**4) * (np.sin(np.pi*(pr1 - p_lo)/(p_hi - p_lo))**4)
        w1 *= (N_in / np.sum(w1))
        e1 = np.full_like(r1, e_val); m1 = np.full_like(r1, m_val); l1 = np.full_like(r1, ell_in)
        if N_out <= 0.0:
            return r1, pr1, w1, e1, m1, l1

        r_out_1d = np.linspace(3.0, 4.2, Nr_out, endpoint=False) + 0.6 / Nr_out
        dr0 = 1.2 / Nr_out
        E_min, E_max, E_c, hw, beta = 1.55, 2.45, 2.0, 0.45, 3.8
        etas = np.linspace(-1.0, 1.0, Np_out, endpoint=False) + 1.0 / Np_out
        Es_1d = E_c + hw * np.sinh(beta * etas) / np.sinh(beta)
        dE_1d = hw * beta * np.cosh(beta * etas) / np.sinh(beta) * (2.0 / Np_out)
        RR2, EE2 = np.meshgrid(r_out_1d, Es_1d, indexing='ij')
        _, DE2 = np.meshgrid(np.ones(Nr_out), dE_1d, indexing='ij')
        r2, E2, dE2 = RR2.ravel(), EE2.ravel(), DE2.ravel()
        w2 = (np.sin(np.pi*(r2 - 3.0)/1.2)**4) * (np.sin(np.pi*(E2 - E_min)/(E_max - E_min))**4) * dr0 * dE2
        w2 *= (N_out / np.sum(w2))
        D2 = (1.0 - 1.0/r2)**2; A2 = E2 - e_val/r2; mu2 = m_val**2 + ell_out**2/r2**2
        pr2 = mu2 / (A2 + np.sqrt(A2**2 - D2*mu2))
        return (np.concatenate([r1, r2]), np.concatenate([pr1, pr2]),
                np.concatenate([w1, w2]), np.concatenate([e1, np.full_like(r2, e_val)]),
                np.concatenate([m1, np.full_like(r2, m_val)]), np.concatenate([l1, np.full_like(r2, ell_out)]))

    def evolve_rc(p1, N_out=0.0, m_val=0.0, v_end=50.0, Nr=360, stop_early=False):
        solver = SphericalEMVSolver(Nr=Nr, r_scale=2.0, cluster_r=1.0, cluster_strength=0.45, cluster_width=0.12)
        r_p, pr_p, w_p, e_p, m_p, ell_p = build_rc(p1, N_out=N_out, m_val=m_val)
        N_in_cnt = 24 * 6
        f0 = solver.deposit_and_solve_fields(r_p, pr_p, w_p, e_p, m_p, ell_p)
        M_ADM, Q_ADM = f0['M_tot'], f0['Q_tot']
        mask_th = solver.rf >= 0.78
        v = 0.0; trapped = False; dispersed = False; T_disp = np.nan
        min_a_th = 1.0; max_dM = 0.0; snaps = []; next_s = 10.0; steps = 0
        while v < v_end - 1e-12 and steps < 9000:
            dr, dp, f = solver.rhs_particles(r_p, pr_p, w_p, e_p, m_p, ell_p)
            max_dM = max(max_dM, abs(f['M_tot'] - M_ADM) / M_ADM)
            a_th_arr = f['a'][mask_th]
            a_th = float(np.min(a_th_arr))
            min_a_th = min(min_a_th, a_th)
            if a_th <= 0.0:
                trapped = True
                if stop_early:
                    return {'trapped': True, 'dispersed': False, 'T_disp': np.nan, 'min_a_th': min_a_th,
                            'M_ADM': M_ADM, 'Q_ADM': Q_ADM, 'max_dM': max_dM}
            if not trapped and v > 1.5 and float(np.min(r_p[:N_in_cnt])) > 3.5:
                dispersed = True; T_disp = v
                if stop_early:
                    return {'trapped': False, 'dispersed': True, 'T_disp': T_disp, 'min_a_th': min_a_th,
                            'M_ADM': M_ADM, 'Q_ADM': Q_ADM, 'max_dM': max_dM}
            if not stop_early and v >= next_s - 1e-9:
                rf_m = solver.rf[mask_th]
                neg = np.where(a_th_arr <= 0.0)[0]
                ih = int(neg[-1]) if len(neg) > 0 else int(np.argmin(a_th_arr))
                r_h = float(rf_m[ih]); b_h = float(f['b'][mask_th][ih])
                q_h = float(f['q'][mask_th][ih]); w_h = float(f['m'][mask_th][ih] + 0.5*q_h**2/r_h)
                Trr_h = float(4.0*np.pi*r_h*f['Trr'][mask_th][ih])
                rq_h = float(4.0*np.pi*r_h**2*f['rho_q'][mask_th][ih])
                snaps.append((v, a_th, r_h, b_h, Trr_h, rq_h, q_h/w_h))
                next_s += 10.0
            rate = max(float(np.max(np.abs(dr)/np.maximum(r_p, 1e-6))),
                       float(np.max(np.abs(dp)/np.maximum(pr_p, 1e-10))), 1e-12)
            dt = min(0.03, 0.08 / rate, v_end - v)
            r_p, pr_p, _ = solver.step_rk4(r_p, pr_p, dt, w_p, e_p, m_p, ell_p)
            v += dt; steps += 1
        fe = solver.deposit_and_solve_fields(r_p, pr_p, w_p, e_p, m_p, ell_p)
        rf_m = solver.rf[mask_th]; a_th_arr = fe['a'][mask_th]
        neg = np.where(a_th_arr <= 0.0)[0]
        ih = int(neg[-1]) if len(neg) > 0 else int(np.argmin(a_th_arr))
        r_h = float(rf_m[ih]); b_h = float(fe['b'][mask_th][ih])
        q_h = float(fe['q'][mask_th][ih]); w_h = float(fe['m'][mask_th][ih] + 0.5*q_h**2/r_h)
        Trr_h = float(4.0*np.pi*r_h*fe['Trr'][mask_th][ih]); rq_h = float(4.0*np.pi*r_h**2*fe['rho_q'][mask_th][ih])
        return {'trapped': trapped, 'dispersed': dispersed, 'T_disp': T_disp, 'min_a_th': min_a_th,
                'M_ADM': M_ADM, 'Q_ADM': Q_ADM, 'max_dM': max_dM, 'r_h': r_h, 'b_h': b_h,
                'q_h': q_h, 'w_h': w_h, 'Trr_h': Trr_h, 'rq_h': rq_h, 'snaps': snaps}

    for m_val in [0.0, 0.5]:
        print(f"  --- Regular-center threshold sweep: m = {m_val} (e = 2.0, zero excision) ---")
        p_stars = []
        for N_out in [0.0, 0.0075, 0.015]:
            pl, ph = (0.0322, 0.0327) if m_val == 0.0 else (0.1050, 0.1060)
            for _ in range(12):
                pm = 0.5*(pl + ph)
                if evolve_rc(pm, N_out=N_out, m_val=m_val, v_end=10.0, stop_early=True)['trapped']:
                    pl = pm
                else:
                    ph = pm
            pc = 0.5*(pl + ph)
            p_stars.append(pc)
            r0 = evolve_rc(pl, N_out=N_out, m_val=m_val, v_end=5.0, stop_early=False)
            print(f"    N_out={N_out:.4f}: p1_*={pc:.7f}, Q_ADM/M_ADM={r0['Q_ADM']/r0['M_ADM']:.6f}")
            if N_out > 0.0:
                assert r0['Q_ADM'] / r0['M_ADM'] > 1.0002
        dp_1 = p_stars[1] - p_stars[0]
        dp_2 = p_stars[2] - p_stars[1]
        assert dp_1 > 0 and dp_2 > 0 and abs(dp_2 - dp_1) / dp_1 < 0.25

        pc = p_stars[-1]
        if m_val == 0.0:
            res_c = evolve_rc(pc, N_out=0.015, m_val=0.0, v_end=45.0, stop_early=False)
            print("    Dynamically formed extremal horizon hair from r=0 (m=0, N_out=0.015, zero excision):")
            for (vv, ath, rh, bh, trr, rq, rat) in res_c['snaps']:
                print(f"      v={vv:4.1f}: a_th={ath:+.2e}, r_h={rh:.4f}, b_h={bh:.5f}, 4pirTrr={trr:6.3f}, 4pir2rq={rq:.4f}, q/w={rat:.6f}")
            assert res_c['snaps'][-1][3] < 0.86 and res_c['snaps'][-1][4] > 3.0 * res_c['snaps'][0][4]
            assert res_c['snaps'][-1][5] > 0.12

        dps_d = [1.6e-3, 8e-4, 4e-4, 2e-4] if m_val == 0.0 else [4e-3, 2e-3, 1e-3, 5e-4]
        Tds, mas = [], []
        for dp in dps_d:
            rd = evolve_rc(pc + dp, N_out=0.015, m_val=m_val, v_end=150.0, stop_early=True)
            assert rd['dispersed']
            Tds.append(rd['T_disp']); mas.append(rd['min_a_th'])
        sl_a = float(np.polyfit(np.log(dps_d), np.log(mas), 1)[0])
        inv_sq = 1.0 / np.sqrt(dps_d)
        Af, Bf = np.polyfit(inv_sq, Tds, 1)
        errT = float(np.max(np.abs(Tds - (Af*inv_sq + Bf)) / np.array(Tds)))
        print(f"    Dispersive scaling (m={m_val}): min_a ~ dp^{sl_a:+.4f} (+1.00), T_disp = {Af:.3f}/sqrt(dp) + ({Bf:+.2f}) [max err {errT:.2%}]")
        assert 0.90 < sl_a < 1.10 and errT < 0.06

        dps_b = [8e-4, 4e-4, 2e-4] if m_val == 0.0 else [2e-3, 1e-3, 5e-4]
        kfs, dfs, seps = [], [], []
        for dp in dps_b:
            rb = evolve_rc(pc - dp, N_out=0.015, m_val=m_val, v_end=15.0, stop_early=False)
            assert rb['trapped']
            qh, wh = rb['q_h'], rb['w_h']
            rp = wh + np.sqrt(max(wh**2 - qh**2, 0.0)); rm = wh - np.sqrt(max(wh**2 - qh**2, 0.0))
            kfs.append((rp - rm)/(2.0*rp**2)); dfs.append(1.0 - qh/wh); seps.append((rp - rm)/(2.0*wh))
        sl_df = float(np.polyfit(np.log(dps_b), np.log(dfs), 1)[0])
        sl_sep = float(np.polyfit(np.log(dps_b), np.log(seps), 1)[0])
        sl_kf = float(np.polyfit(np.log(dps_b), np.log(kfs), 1)[0])
        print(f"    Subextremal BH scaling (m={m_val}): (1-q/w) ~ dp^{sl_df:+.4f} (+1.00), (r_+-r_-)/(2w) ~ dp^{sl_sep:+.4f} (+0.50), kappa_f ~ dp^{sl_kf:+.4f}")
        assert 0.80 < sl_df < 1.40 and 0.40 < sl_sep < 0.70 and sl_kf > 0.30

    print("  [PASS] Check 5d verified.")


if __name__ == "__main__":
    t0 = time.time()
    check_theorem1()
    check_theorem2()
    check_theorem3()
    check_theorem4()
    check_proposition5_formal()
    check_nonlinear_conservation()
    check_nonlinear_horizon_hair_and_massive()
    check_nonlinear_transient_scaling()
    check_regular_center_extremal_collapse()
    print(f"\nALL CHECKS PASSED in {time.time() - t0:.1f}s")
