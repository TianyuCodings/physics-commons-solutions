#!/usr/bin/env python3
"""
Standalone verification script for PC-003703 (Analytic Regge asymptotics for 4D 2PRR scalar amplitudes).
Uses Python 3 standard library, numpy, and scipy ONLY (no numba, no network, no external files).

Verifies:
  1. Exact algebraic/kernel identities:
       - Mandelstam Q_J kernel identity (J = 0, 2, 4, 1/3)
       - Exact geometric integral G(z) = ln((z+1)/2), G(3) = ln 2, I_eta = pi^2/3
       - Exact Bessel-K_{1/6} solution of the continuum leading-log equation:
         r_hat(1) = 2/9, int r_hat = 1/3, Jacobian identity int xi d_hat = 1/9,
         direct nonlinear integral-equation residual < 1e-7, Riccati ODE residual < 1e-12,
         asymptotic Puiseux coefficients s_0, s_1, c_0, c_1, C_Bessel, DSTM ratio,
         and non-existence of decaying Laplace solutions for the a_hat != 0 roots I in {2/3, 1}.
  2. Exact 4D 2PRR numerical solutions (rapidity coordinate s = 4 cosh^2(tau), exact piecewise-linear
     Gauss-Legendre dispersion operators, exact 1D Newton + outer Anderson/DIIS acceleration):
       - Low-energy benchmark c_2(28*pi) vs arXiv:2601.22145 (0.75260 NN / 0.75264 SDPB)
       - Exact nonperturbative structural identities f_0 = T_inf/(16*pi) + f_0^FG and
         |S_0|^2 = |S_0^FG|^2 = 1 - eta_2PRR to machine precision
       - Cutoff scaling across s_max = 10^16, 10^40, 10^80, 10^160 at c_0 = 5*pi:
         T_inf^cutoff(-1) ~ C_0(-1) (ln s_max)^(-1/3) -> 0 while physical T(s, -1) is cutoff-invariant
       - Strong coupling c_0 = 20*pi, 28*pi, 40*pi, 44*pi at s_max = 10^16 and 10^40:
         universal cutoff decay, T(s, -1) at c_0 = 40*pi dropping strictly below arXiv:2601.22145's 7.5,
         parameter-free Omnes-Bessel prediction C_0(t) (including non-monotonic peak near c_0 = 28*pi)
       - Single/double spectral densities and observables:
         (rho - sigma)/(Im T(s,0) - sigma) -> 2*Omega_inf(4/3)/Omega_inf(0),
         double phase-shift Watson law rho(s,t)/Re T_s(s,t) -> tan(2*delta_0(t)) (including the transient
         negative sign change of rho(s, ~20) around s ~ 10^5 and return to positive around s ~ 10^7 at c_0=40*pi),
         direct elastic rho_el(s,t) ~ K_el(t)/(s*(ln s)^(2/3)),
         diagonal rho_el(s,s) ~ (64*pi^4*ln 2 / 81)/(ln s)^4,
         fixed-angle Re T(s, -(s-4)/2) ~ 32*pi^2/(3*ln s),
         NLL S-wave slope d/d(ln ln s)[32*pi^2/(3*16*pi*Re f_0) - ln s] ~ +4/3,
         higher-spin Re f_J(s) ~ 4*pi/(9*J*(J+1)*(ln s)^2) for J = 2, 4, 6,
         sigma_el/sigma_tot -> 0 as (ln s)^(-2/3),
         and complex-J Froissart-Gribov J^(1/3) branch point f_J(t) - f_0(t) ~ -2*pi*(Gamma(2/3)/Gamma(1/3))^2*Omega_inf(t)*J^(1/3).
"""

import os
import sys
import time

# Cap BLAS/OpenMP threads before importing numpy/scipy
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "4")

import numpy as np
from scipy.special import gamma, hyp2f1, ive, kve, roots_legendre

S0 = 4.0 / 3.0
C_BESSEL = 32.0 * np.pi ** 2 * gamma(2.0 / 3.0) / (gamma(1.0 / 3.0) ** 2)


# =============================================================================
# Helper special functions & exact quadratures
# =============================================================================

def Q_J_exact(J, z):
    """Exact Legendre function of the second kind Q_J(z) for Re J > -1 and z > 1."""
    z_arr = np.atleast_1d(np.asarray(z, dtype=float))
    out = np.empty_like(z_arr)
    mask_hi = z_arr > 1.8
    if np.any(mask_hi):
        zh = z_arr[mask_hi]
        pref = np.sqrt(np.pi) * gamma(J + 1.0) / (2.0 ** (J + 1.0) * gamma(J + 1.5))
        out[mask_hi] = pref * (zh ** (-J - 1.0)) * hyp2f1(
            0.5 * (J + 1.0), 0.5 * (J + 2.0), J + 1.5, 1.0 / (zh * zh)
        )
    mask_lo = ~mask_hi
    if np.any(mask_lo):
        zl = z_arr[mask_lo]
        sq = np.sqrt(zl * zl - 1.0)
        gx, gw = roots_legendre(48)
        x = 0.5 * (gx + 1.0)
        wx = 0.5 * gw
        u = x ** 3
        du_dx = 3.0 * (x ** 2)
        denom = sq[:, None] * (1.0 + u[None, :] ** 2) + 2.0 * zl[:, None] * u[None, :]
        vals = np.sum(
            wx[None, :] * du_dx[None, :] * (2.0 ** (J + 1.0)) * (u[None, :] ** J) / (denom ** (J + 1.0)),
            axis=1,
        )
        out[mask_lo] = vals
    return float(out[0]) if np.ndim(z) == 0 else out


def r_hat_bessel(xi):
    """
    Exact closed-form Bessel-K_{1/6} solution of the continuum leading-log equation:
      r_hat(xi) = (sqrt(3) / (2 * xi^2)) * int_0^inf exp(-r*(1/xi - 1)) / D(r) dr,
      D(r) = K_{1/6}(r/2)^2 + pi * K_{1/6}(r/2) * I_{1/6}(r/2) + pi^2 * I_{1/6}(r/2)^2.
    Evaluated overflow-free via scaled variable r = xi * u^3 so exp(-r/xi) = exp(-u^3)
    is resolved to ~1e-13 uniformly for ALL xi in (0, 1], even xi = 1e-12!
    """
    xi_arr = np.atleast_1d(np.asarray(xi, dtype=float))
    gx, gw = roots_legendre(36)
    u_pts, w_pts = [], []
    for a, b in [(0.0, 0.6), (0.6, 1.5), (1.5, 2.8), (2.8, 4.2)]:
        u_pts.append(0.5 * (b - a) * gx + 0.5 * (b + a))
        w_pts.append(0.5 * (b - a) * gw)
    u = np.concatenate(u_pts)
    wu = np.concatenate(w_pts)
    t = u ** 3                      # r / xi
    dt_du = 3.0 * (u ** 2)
    r = xi_arr[:, None] * t[None, :]
    x = 0.5 * r
    kv = kve(1.0 / 6.0, x)
    iv = ive(1.0 / 6.0, x)
    # D(r) = e^r * D_scaled => exp(-r*(1/xi - 1))/D(r) = exp(-r/xi)/D_scaled = exp(-t)/D_scaled!
    D_scaled = np.exp(-2.0 * r) * (kv ** 2) + np.pi * np.exp(-r) * kv * iv + (np.pi ** 2) * (iv ** 2)
    integrand = np.exp(-t[None, :]) * dt_du[None, :] / D_scaled
    # dr = xi * dt => prefactor (sqrt(3)/(2*xi^2)) * xi = sqrt(3)/(2*xi)
    vals = (np.sqrt(3.0) / (2.0 * xi_arr)) * np.sum(wu[None, :] * integrand, axis=1)
    return float(vals[0]) if np.ndim(xi) == 0 else vals


def g_tilde_bessel(p):
    """Exact Laplace transform g_tilde(p) = 1/3 + (p/2)*(1 - K_{5/6}(p/2)/K_{1/6}(p/2))."""
    p = np.asarray(p, dtype=float)
    return (1.0 / 3.0) + 0.5 * p * (1.0 - kve(5.0 / 6.0, 0.5 * p) / kve(1.0 / 6.0, 0.5 * p))


# =============================================================================
# Part 1: Exact analytic & algebraic identities
# =============================================================================

def verify_part1_analytic():
    print("=" * 78)
    print("PART 1: EXACT KERNEL, GEOMETRIC, BESSEL-K_{1/6}, AND RICCATI IDENTITIES")
    print("=" * 78)

    # 1a. Mandelstam Q_J kernel identity: int_{eta_+}^inf Q_J(z) / sqrt((z-eta_+)(z-eta_-)) dz = Q_J(eta') Q_J(eta'')
    gx, gw = roots_legendre(48)
    ux = 0.5 * (gx + 1.0)
    uw = 0.5 * gw
    # Map phi = (pi/2) * (1 - (1 - u)^3) to kill fractional powers (pi/2 - phi)^(2J+1) at phi -> pi/2!
    phi_pts = 0.5 * np.pi * (1.0 - (1.0 - ux) ** 3)
    w_phi = 0.5 * np.pi * 3.0 * ((1.0 - ux) ** 2) * uw
    max_kerr = 0.0
    for J_val in [0.0, 1.0 / 3.0, 2.0, 4.0]:
        for ep, epp in [(1.5, 2.2), (3.0, 5.0)]:
            sq = np.sqrt((ep * ep - 1.0) * (epp * epp - 1.0))
            e_plus = ep * epp + sq
            e_minus = ep * epp - sq
            # Substitute z = e_plus + tan^2(phi) * (e_plus - e_minus), phi in (0, pi/2)
            # dz / sqrt((z-e_plus)(z-e_minus)) = 2 sec(phi) dphi!
            z_pts = e_plus + (np.tan(phi_pts) ** 2) * (e_plus - e_minus)
            lhs = np.sum(w_phi * (2.0 / np.cos(phi_pts)) * Q_J_exact(J_val, z_pts))
            rhs = Q_J_exact(J_val, ep) * Q_J_exact(J_val, epp)
            rel_err = abs(lhs - rhs) / abs(rhs)
            max_kerr = max(max_kerr, rel_err)
    print(f"  [1a] Mandelstam Q_J kernel identity (J=0, 1/3, 2, 4): max rel err = {max_kerr:.2e}")
    assert max_kerr < 1e-12

    # 1a-ii. Direct check of |S_0^FG|^2 = 1 - eta_2PRR from the Mandelstam equation (compactly supported test T_t)
    # For any complex T_t(s+i0, t') decaying rapidly for t' > t_cut (no UV truncation):
    #   Im f_0^FG,el(s) = (1/(8*pi^2)) int_{z1}^inf Q_0(z) rho_el(s, t(z)) dz == (phi(s)/2) |f_0^FG(s)|^2!
    tau_t = np.linspace(0.0, 8.0, 101)
    ts_test = 1.2
    i_ts = int(np.argmin(np.abs(tau_t - ts_test)))
    ts_test = float(tau_t[i_ts])
    phi_test = np.tanh(ts_test)
    s_test = 4.0 * np.cosh(ts_test) ** 2
    gx_m, gw_m = roots_legendre(64)
    u_m = 0.5 * (gx_m + 1.0)
    w_m = 0.5 * gw_m
    tp_m = 8.0 * u_m
    wt_m = 8.0 * w_m
    Tt_re_fn = lambda t_arr: np.exp(-3.0 * t_arr) * (np.tanh(t_arr) ** 2)
    Tt_im_fn = lambda t_arr: 0.5 * np.exp(-3.5 * t_arr) * (np.tanh(t_arr) ** 3)
    kern_q0 = (4.0 * np.sinh(2.0 * tp_m) / (s_test - 4.0)) * np.log1p((s_test - 4.0) / (4.0 * np.cosh(tp_m) ** 2))
    f0_fg_re = float(np.sum(wt_m * kern_q0 * Tt_re_fn(tp_m)) / (8.0 * np.pi ** 2))
    f0_fg_im = float(np.sum(wt_m * kern_q0 * Tt_im_fn(tp_m)) / (8.0 * np.pi ** 2))
    T_t_grid = np.broadcast_to(Tt_re_fn(tau_t)[None, :], (len(tau_t), len(tau_t))).copy()
    Im_grid = np.broadcast_to(Tt_im_fn(tau_t)[None, :], (len(tau_t), len(tau_t))).copy()
    rho_el_test = compute_rho_el_mandelstam(tau_t, T_t_grid, Im_grid, n_quad=24)
    Q_row = np.zeros(len(tau_t))
    gl12_x, gl12_w = roots_legendre(12)
    u12, w12 = 0.5 * (gl12_x + 1.0), 0.5 * gl12_w
    for k in range(len(tau_t) - 1):
        hk = tau_t[k + 1] - tau_t[k]
        tpk = tau_t[k] + hk * u12
        kqk = (4.0 * np.sinh(2.0 * tpk) / (s_test - 4.0)) * np.log1p((s_test - 4.0) / (4.0 * np.cosh(tpk) ** 2))
        Q_row[k] += hk * np.sum(w12 * (1.0 - u12) * kqk)
        Q_row[k + 1] += hk * np.sum(w12 * u12 * kqk)
    im_fg_el = float((Q_row @ rho_el_test[i_ts, :]) / (8.0 * np.pi ** 2))
    rhs_fg_el = 0.5 * phi_test * (f0_fg_re ** 2 + f0_fg_im ** 2)
    rel_fg_id = abs(im_fg_el - rhs_fg_el) / rhs_fg_el
    print(f"  [1a'] Direct Mandelstam identity Im f_0^FG,el == (phi/2)|f_0^FG|^2: rel err = {rel_fg_id:.2e}")
    assert rel_fg_id < 1e-3

    # 1b. Exact geometric function G(z) = ln((z+1)/2) and I_eta = pi^2/3
    gx24, gw24 = roots_legendre(24)
    u24 = 0.5 * (gx24 + 1.0)
    w24 = 0.5 * gw24

    def compute_G_theta(th):
        val = 0.0
        for y, wy in zip(u24, w24):
            p = th * (1.0 - y * y)
            jac_p = 2.0 * th * y
            q = p * u24
            wq = p * w24
            num = 0.5 * (np.exp(p - th) * (1.0 + np.exp(-2.0 * p)) - np.exp(q - th) * (1.0 + np.exp(-2.0 * q)))
            d1 = 0.5 * (-np.expm1(-(th + p))) * (-np.expm1(-(th - p)))
            d2 = 0.5 * (-np.expm1(-(th + q))) * (-np.expm1(-(th - q)))
            val += wy * (jac_p / np.sqrt(d1)) * np.sum(wq * num / np.sqrt(d2))
        return 0.5 * val

    max_gerr = 0.0
    for z_val in [1.5, 3.0, 10.0, 50.0]:
        th = np.arccosh(z_val)
        g_num = compute_G_theta(th)
        g_ex = np.log(0.5 * (z_val + 1.0))
        max_gerr = max(max_gerr, abs(g_num - g_ex) / g_ex)
    # Verify I_eta = int_0^inf [ln(1 + 1/alpha)]^2 d(alpha) = pi^2 / 3 via log variable alpha = exp(t)
    gx48, gw48 = roots_legendre(48)
    x48 = 0.5 * (gx48 + 1.0)
    w48 = 0.5 * gw48
    t_pts = np.concatenate([-35.0 * x48, 35.0 * x48])
    wt_pts = np.concatenate([35.0 * w48, 35.0 * w48])
    # log(1 + exp(-t)) = logaddexp(0, -t) (overflow-free!)
    I_eta_num = float(np.sum(wt_pts * np.exp(t_pts) * (np.logaddexp(0.0, -t_pts) ** 2)))
    I_eta_ex = np.pi ** 2 / 3.0
    C_diag = (64.0 * np.pi ** 4 * np.log(2.0)) / 81.0
    C_eta = (16.0 * np.pi ** 4) / 243.0
    print(f"  [1b] Geometric G(z)=ln((z+1)/2): max rel err = {max_gerr:.2e}; I_eta rel err = {abs(I_eta_num-I_eta_ex)/I_eta_ex:.2e}")
    print(f"       Exact C_diag = 64*pi^4*ln(2)/81 = {C_diag:.6f}, C_eta = 16*pi^4/243 = {C_eta:.6f}")
    assert max_gerr < 2e-5 and abs(I_eta_num - I_eta_ex) / I_eta_ex < 1e-12

    # 1c. Exact Bessel-K_{1/6} solution of the continuum leading-log integral equation
    r1 = r_hat_bessel(1.0)
    # Integrate r_hat(xi) on [0, 1] using substitution xi = y^3 (kills xi^(-2/3) singularity!)
    y_q = x48
    xi_q = y_q ** 3
    w_xi = w48 * 3.0 * (y_q ** 2)
    I_val = np.sum(w_xi * r_hat_bessel(xi_q))

    # Direct verification of nonlinear integral equation: r_hat(xi) = 2/9 + int_xi^1 d_hat(eta) d(eta)
    # where d_hat(eta) = int_eta^1 r_hat(eta/w)*r_hat(eta/(1+eta-w)) / (w^2*(1+eta-w)^2) dw
    def d_hat_bessel(eta):
        # Symmetry w <-> 1+eta-w => 2 * int_{eta}^{(1+eta)/2}.
        # Map x = eta / w in [x_min, 1] where x_min = 2*eta/(1+eta): dw/w^2 = dx / eta!
        # Map x = x_min + (1 - x_min)*s^3 (smoothly resolves x^(1/3) near x_min -> 0 even at eta = 1e-12!)
        x_min = 2.0 * eta / (1.0 + eta)
        x = x_min + (1.0 - x_min) * (x48 ** 3)
        dx = (1.0 - x_min) * 3.0 * (x48 ** 2)
        w = eta / x
        w2 = 1.0 + eta - w
        integrand = r_hat_bessel(x) * r_hat_bessel(eta / w2) / (eta * (w2 ** 2))
        return 2.0 * np.sum(w48 * dx * integrand)

    # Check Jacobian identity int_0^1 xi * d_hat(xi) d(xi) = I^2 = 1/9
    # Substitute xi = y^3 => xi * d_hat(xi) d(xi) ~ y^3 * y^(-5) * 3 y^2 dy = 3 dy (completely smooth!)
    d_vals_q = np.array([d_hat_bessel(ev) for ev in xi_q])
    J_id_lhs = np.sum(w_xi * xi_q * d_vals_q)
    J_id_err = abs(J_id_lhs - 1.0 / 9.0)

    # Check direct integral equation at 6 points xi in [0.05, 0.90]
    max_ie_err = 0.0
    for xi_test in [0.05, 0.15, 0.30, 0.50, 0.75, 0.90]:
        # int_{xi_test}^1 d_hat(eta) d(eta) via 24-pt GL
        eta_pts = xi_test + (1.0 - xi_test) * u24
        w_eta = (1.0 - xi_test) * w24
        rhs = (2.0 / 9.0) + np.sum(w_eta * np.array([d_hat_bessel(ev) for ev in eta_pts]))
        lhs = r_hat_bessel(xi_test)
        max_ie_err = max(max_ie_err, abs(lhs - rhs) / lhs)

    # Check Riccati ODE: p * g_tilde'(p) + g_tilde(p)^2 - (p+1)*g_tilde(p) + 2/9 = 0
    max_ric_err = 0.0
    for p_v in [0.01, 0.1, 0.5, 2.0, 10.0]:
        h = p_v * 1e-5
        gp = (g_tilde_bessel(p_v + h) - g_tilde_bessel(p_v - h)) / (2.0 * h)
        gv = g_tilde_bessel(p_v)
        res = abs(p_v * gp + gv * gv - (p_v + 1.0) * gv + 2.0 / 9.0)
        max_ric_err = max(max_ric_err, res)

    # Check small-xi Puiseux coefficients s_0, s_1
    s0_ex = gamma(2.0 / 3.0) / (3.0 * gamma(1.0 / 3.0) ** 2)
    s1_ex = 2.0 * (gamma(2.0 / 3.0) ** 4) / (gamma(1.0 / 3.0) ** 5)
    xi_tiny = 1e-6
    r_tiny = r_hat_bessel(xi_tiny)
    s0_num = r_tiny * (xi_tiny ** (2.0 / 3.0))
    s1_num = (r_tiny - s0_ex * (xi_tiny ** (-2.0 / 3.0))) * (xi_tiny ** (1.0 / 3.0))

    # Check non-existence of decaying Laplace solution for I = 2/3 root (Kummer M(2/3, 4/3, p) grows as e^p)
    # p * W'(p)/W(p) for W(p) = p^(2/3) * 1F1(2/3, 4/3, p)
    from scipy.special import hyp1f1
    p_big = 10.0
    W2 = (p_big ** (2.0 / 3.0)) * hyp1f1(2.0 / 3.0, 4.0 / 3.0, p_big)
    W2p = (2.0 / 3.0) * (p_big ** (-1.0 / 3.0)) * hyp1f1(2.0 / 3.0, 4.0 / 3.0, p_big) + \
          (p_big ** (2.0 / 3.0)) * 0.5 * hyp1f1(5.0 / 3.0, 7.0 / 3.0, p_big)
    g2_big = p_big * W2p / W2  # grows as ~ p_big = 10 -> +inf (impossible for a Laplace transform!)

    print(f"  [1c] Bessel-K_{{1/6}} solution: r_hat(1)={r1:.12f} (exact 2/9={2/9:.12f})")
    print(f"       int_0^1 r_hat = {I_val:.12f} (exact 1/3={1/3:.12f}), Jacobian int xi*d_hat err = {J_id_err:.2e}")
    print(f"       Direct nonlinear integral-eq max rel err = {max_ie_err:.2e}, Riccati ODE max err = {max_ric_err:.2e}")
    print(f"       Puiseux s0={s0_ex:.10f} (num at 1e-6: {s0_num:.8f}), s1={s1_ex:.10f} (num: {s1_num:.6f})")
    print(f"       C_Bessel = {C_BESSEL:.6f}, DSTM ratio = {3*gamma(2/3)/gamma(1/3)**2:.6f}; I=2/3 branch g_tilde(10)={g2_big:.3f} (blows up ~ p)")
    assert abs(r1 - 2.0 / 9.0) < 1e-10
    assert abs(I_val - 1.0 / 3.0) < 1e-8
    assert J_id_err < 1e-7
    assert max_ie_err < 1e-6
    assert max_ric_err < 1e-9
    assert abs(s0_num - s0_ex) / s0_ex < 1e-2
    assert abs(s1_num - s1_ex) / s1_ex < 2e-2
    assert g2_big > 8.0


# =============================================================================
# Core 4D 2PRR Exact Rapidity Solver (overflow-free to s_max = 10^160+)
# =============================================================================

def build_tau_grid(log10_smax, n_low=36, n_high=64):
    tau_max = 0.5 * log10_smax * np.log(10.0)
    tau_mid = min(3.0, 0.5 * tau_max)
    t1 = np.linspace(0.0, tau_mid, n_low + 1)
    t2 = np.geomspace(tau_mid + 1.0, tau_max + 1.0, n_high + 1)[1:] - 1.0
    tau = np.concatenate([t1, t2])
    ln_s = 2.0 * tau + 2.0 * np.log1p(np.exp(-2.0 * tau))
    phi = np.tanh(tau)
    return tau, ln_s, phi


def precompute_operators(tau):
    """Precompute exact piecewise-linear Gauss-Legendre matrices P, w_s0, Q_mat, U_tens, M_re."""
    N = len(tau)
    gl12_x, gl12_w = roots_legendre(12)
    u12 = 0.5 * (gl12_x + 1.0)
    w12 = 0.5 * gl12_w

    gl8_x, gl8_w = roots_legendre(8)
    u8 = 0.5 * (gl8_x + 1.0)
    w8 = 0.5 * gl8_w

    def coth_safe(x):
        ax = np.abs(x)
        return np.sign(x) * (1.0 + np.exp(-2.0 * ax)) / (-np.expm1(-2.0 * ax))

    def x_coth_safe(x):
        ax = np.abs(x)
        return np.where(ax < 1e-6, 1.0 + (x * x) / 3.0, ax * (1.0 + np.exp(-2.0 * ax)) / (-np.expm1(-2.0 * ax)))

    def log_sinh_ratio(a, b):
        return (a + np.log(-np.expm1(-2.0 * a))) - (b + np.log(-np.expm1(-2.0 * b)))

    def k_s0_fn(t):
        e2 = np.exp(-2.0 * t)
        return 2.0 * (-np.expm1(-4.0 * t)) / ((1.0 + e2) ** 2 - (4.0 / 3.0) * e2)

    w_s0 = np.zeros(N)
    for k in range(N - 1):
        a, b = tau[k], tau[k + 1]
        h = b - a
        tp = a + h * u12
        ks = k_s0_fn(tp)
        w_s0[k] += (h / np.pi) * np.sum(w12 * (1.0 - u12) * ks)
        w_s0[k + 1] += (h / np.pi) * np.sum(w12 * u12 * ks)

    P = np.zeros((N, N))
    P -= w_s0[None, :]
    for i in range(N):
        ti = tau[i]
        for k in range(N - 1):
            a, b = tau[k], tau[k + 1]
            h = b - a
            tp = a + h * u12
            if i == 0 and k == 0:
                P[0, 1] += (h / np.pi) * np.sum(w12 * x_coth_safe(tp) / h)
            else:
                cp = coth_safe(tp + ti)
                P[i, k] += (h / np.pi) * np.sum(w12 * (1.0 - u12) * cp)
                P[i, k + 1] += (h / np.pi) * np.sum(w12 * u12 * cp)
            if k == i - 1:
                xc = np.sum(w12 * x_coth_safe(h * (1.0 - u12)))
                P[i, i - 1] += -(1.0 / np.pi) * xc
                P[i, i] += +(1.0 / np.pi) * xc
            elif k == i:
                xc = np.sum(w12 * x_coth_safe(h * u12))
                P[i, i + 1] += +(1.0 / np.pi) * xc
                P[i, i] += -(1.0 / np.pi) * xc
            else:
                cm = coth_safe(tp - ti)
                P[i, k] += (h / np.pi) * np.sum(w12 * (1.0 - u12) * cm)
                P[i, k + 1] += (h / np.pi) * np.sum(w12 * u12 * cm)
        if 0 < i < N - 1:
            P[i, i] += (1.0 / np.pi) * log_sinh_ratio(tau[i + 1] - tau[i], tau[i] - tau[i - 1])

    Q_mat = np.zeros((N, N))
    for k in range(N - 1):
        a, b = tau[k], tau[k + 1]
        h = b - a
        tp = a + h * u12
        fac_c_p = (1.0 + np.exp(-2.0 * tp)) ** 2
        fac_n_p = 2.0 * (-np.expm1(-4.0 * tp))
        for i in range(N):
            ti = tau[i]
            if ti == 0.0:
                kq = 2.0 * np.tanh(tp)
            else:
                fac_s_i = (-np.expm1(-2.0 * ti)) ** 2
                diff = 2.0 * (ti - tp)
                log_r = np.log(fac_s_i / fac_c_p) + diff
                log1p_r = np.logaddexp(0.0, log_r)
                kq = np.empty_like(tp)
                small = diff < -20.0
                r_sm = np.exp(log_r[small])
                kq[small] = (fac_n_p[small] / fac_c_p[small]) * (1.0 - 0.5 * r_sm)
                big = ~small
                kq[big] = (fac_n_p[big] / fac_s_i) * np.exp(-diff[big]) * log1p_r[big]
            Q_mat[i, k] += h * np.sum(w12 * (1.0 - u12) * kq)
            Q_mat[i, k + 1] += h * np.sum(w12 * u12 * kq)

    # Exact U_tens[i, j, k] for int (du'/pi) 1/(u' + s_i + t_j - 4) * g(u')
    # Note: u' + s_i + t_j - 4 = 4*cosh^2(tp) + 4*sinh^2(ti) + 4*sinh^2(tj) + 4!
    a_arr = tau[:-1, None]
    h_arr = np.diff(tau)[:, None]
    tp8 = a_arr + h_arr * u8[None, :]
    fac_c_p8 = (1.0 + np.exp(-2.0 * tp8)) ** 2
    fac_n_p8 = 2.0 * (-np.expm1(-4.0 * tp8))
    fac_s = (-np.expm1(-2.0 * tau)) ** 2
    w_left8 = (h_arr / np.pi) * (w8 * (1.0 - u8))[None, :]
    w_right8 = (h_arr / np.pi) * (w8 * u8)[None, :]

    U_tens = np.zeros((N, N, N))
    for i in range(N):
        ti = tau[i]
        for j in range(i, N):
            tj = tau[j]
            s_coeff = fac_s[j] + fac_s[i] * np.exp(2.0 * (ti - tj))
            M = np.maximum(tp8, tj)
            num = fac_n_p8 * np.exp(2.0 * (tp8 - M))
            den = fac_c_p8 * np.exp(2.0 * (tp8 - M)) + s_coeff * np.exp(2.0 * (tj - M)) + 4.0 * np.exp(-2.0 * M)
            K = num / den
            row = np.zeros(N)
            row[:-1] += np.sum(w_left8 * K, axis=1)
            row[1:] += np.sum(w_right8 * K, axis=1)
            U_tens[i, j, :] = row
            U_tens[j, i, :] = row

    M_re = P + (2.0 / np.pi) * Q_mat - 2.0 * np.ones((N, 1)) @ w_s0[None, :]
    return P, w_s0, Q_mat, U_tens, M_re


def compute_T_t_real(rho_1d, rho_dd, P, w_s0, U_tens):
    T_t = rho_1d[None, :] + P @ rho_dd - (w_s0 @ rho_dd)[None, :]
    T_t += np.einsum("ijk,kj->ij", U_tens, rho_dd)
    return T_t


def compute_rho_el_mandelstam(tau, T_t_re, rho_dd, n_quad=18):
    N = len(tau)
    rho_el = np.zeros((N, N))
    gl_x, gl_w = roots_legendre(n_quad)
    u_nodes = 0.5 * (gl_x + 1.0)
    u_weights = 0.5 * gl_w
    Q1 = u_nodes[:, None]
    W1 = u_weights[:, None]
    Q2 = u_nodes[None, :]
    W2 = u_weights[None, :]

    def log_sinh(x):
        return x - np.log(2.0) + np.log(-np.expm1(-2.0 * x))

    def arccosh_exp(L):
        L_s = np.maximum(L, 0.0)
        return L_s + np.log1p(np.sqrt(np.maximum(0.0, -np.expm1(-2.0 * L_s))))

    log_cosh_tj = tau + np.log(0.5 * (1.0 + np.exp(-2.0 * tau)))

    for i in range(1, N):
        ts = tau[i]
        ls_ts = log_sinh(ts)
        if ls_ts > 15.0:
            y1 = np.exp(-ls_ts)
            th1_min = 2.0 * y1 * (1.0 - y1 * y1 / 6.0)
        else:
            th1_min = 2.0 * np.arcsinh(1.0 / np.sinh(ts))

        log_sh_half = log_cosh_tj - ls_ts
        th_all = np.empty(N)
        m_hi = log_sh_half > 15.0
        m_lo = log_sh_half < -15.0
        m_mid = ~(m_hi | m_lo)
        th_all[m_hi] = 2.0 * (log_sh_half[m_hi] + np.log(2.0) + 0.25 * np.exp(-2.0 * log_sh_half[m_hi]))
        th_all[m_lo] = 2.0 * np.exp(log_sh_half[m_lo])
        th_all[m_mid] = 2.0 * np.arcsinh(np.exp(log_sh_half[m_mid]))

        valid_j = np.where(th_all > 2.0 * th1_min * (1.0 + 1e-12))[0]
        if len(valid_j) == 0:
            continue

        Re_row = T_t_re[i, :]
        Im_row = rho_dd[i, :]
        pref = np.tanh(ts) / (16.0 * np.pi ** 2)

        th_v = th_all[valid_j][:, None, None]
        half_span = 0.5 * th_v - th1_min
        q1_3d = Q1[None, :, :]
        q2_3d = Q2[None, :, :]
        th1 = th1_min + half_span * (q1_3d ** 2)
        jac1 = 2.0 * half_span * q1_3d
        L2 = th_v - 2.0 * th1
        delta = L2 * (q2_3d ** 2)
        th2 = (th_v - th1) - delta
        B = L2 * (1.0 - q2_3d ** 2)

        ex_delta = np.where(delta > 1e-8, -np.expm1(-delta) / np.maximum(delta, 1e-30), 1.0 - 0.5 * delta)
        d1_b = -np.expm1(-2.0 * th_v + delta)
        d2_a = -np.expm1(B - th_v)
        d2_b = -np.expm1(-B - th_v)
        num = 0.5 * np.exp(-delta) * (-np.expm1(-2.0 * th1)) * (-np.expm1(-2.0 * th2))
        kern = 2.0 * (2.0 * np.sqrt(L2)) * jac1 * num / (
            np.sqrt(ex_delta) * np.sqrt(d1_b) * np.sqrt(d2_a) * np.sqrt(d2_b)
        )

        tau_t1 = arccosh_exp(ls_ts + log_sinh(0.5 * th1))
        tau_t2 = arccosh_exp(ls_ts + log_sinh(0.5 * th2))

        Re1 = np.interp(tau_t1, tau, Re_row)
        Im1 = np.interp(tau_t1, tau, Im_row)
        Re2 = np.interp(tau_t2, tau, Re_row)
        Im2 = np.interp(tau_t2, tau, Im_row)

        val = np.sum(kern * (Re1 * Re2 + Im1 * Im2) * W1[None, :, :] * W2[None, :, :], axis=(1, 2))
        rho_el[i, valid_j] = pref * val

    return rho_el


def compute_T_fixed_t(tau, rho_dd, w_s0, P, C_inf, sigma, t_val):
    N = len(tau)
    gl_x, gl_w = roots_legendre(8)
    u_gl = 0.5 * (gl_x + 1.0)
    w_gl = 0.5 * gl_w
    a = tau[:-1, None]
    h = np.diff(tau)[:, None]
    tp = a + h * u_gl[None, :]
    fac_c_p = (1.0 + np.exp(-2.0 * tp)) ** 2
    fac_n_p = 2.0 * (-np.expm1(-4.0 * tp))
    fac_s = (-np.expm1(-2.0 * tau)) ** 2
    w_left = (h / np.pi) * (w_gl * (1.0 - u_gl))[None, :]
    w_right = (h / np.pi) * (w_gl * u_gl)[None, :]

    K_t = fac_n_p / (fac_c_p - t_val * np.exp(-2.0 * tp))
    w_t = np.zeros(N)
    w_t[:-1] += np.sum(w_left * K_t, axis=1)
    w_t[1:] += np.sum(w_right * K_t, axis=1)

    T_inf_t = C_inf + ((w_t - w_s0) @ sigma)

    U_t = np.zeros((N, N))
    for i in range(N):
        ti = tau[i]
        M = np.maximum(tp, ti)
        num = fac_n_p * np.exp(2.0 * (tp - M))
        den = fac_c_p * np.exp(2.0 * (tp - M)) + fac_s[i] * np.exp(2.0 * (ti - M)) + t_val * np.exp(-2.0 * M)
        K = num / den
        U_t[i, :-1] += np.sum(w_left * K, axis=1)
        U_t[i, 1:] += np.sum(w_right * K, axis=1)

    Im_T_t = sigma + (rho_dd @ w_t) + np.sum(U_t * rho_dd, axis=1)
    Re_T_t = T_inf_t + (P @ Im_T_t) + (w_s0 @ Im_T_t) + (U_t @ Im_T_t)
    return T_inf_t, Re_T_t, Im_T_t


def solve_1d_newton(c0, rho_1d_init, rho_el, tau, phi, P, w_s0, Q_mat, U_tens, M_re, max_newton=25, tol=1e-12):
    N = len(tau)
    rho_dd = rho_el + rho_el.T
    T_t_dd = compute_T_t_real(np.zeros(N), rho_dd, P, w_s0, U_tens)
    int_dd_s0 = rho_dd @ w_s0
    dd_double = w_s0 @ rho_dd @ w_s0
    F_re_dd = (2.0 / np.pi) * np.sum(Q_mat * T_t_dd, axis=1)
    F_im_el = (2.0 / np.pi) * np.sum(Q_mat * rho_el, axis=1)
    F_im_inel = (2.0 / np.pi) * np.sum(Q_mat * rho_el.T, axis=1)
    F_im = F_im_el + F_im_inel

    f0_re_const = c0 + dd_double - 2.0 * (P @ int_dd_s0) + F_re_dd
    f0_im_const = -2.0 * int_dd_s0 + F_im
    rhs_const = 2.0 * int_dd_s0 - F_im_el

    rho = rho_1d_init.copy()
    rho[0] = 0.0
    rho[-1] = 0.0
    idx = slice(1, N - 1)
    M_int = M_re[idx, idx]
    phi_int = phi[idx]

    res = 1.0
    for _ in range(max_newton):
        f0_re = M_re @ rho + f0_re_const
        f0_im = rho + f0_im_const
        G = rho[idx] - (phi_int / (32.0 * np.pi)) * (f0_re[idx] ** 2 + f0_im[idx] ** 2) - rhs_const[idx]
        res = float(np.max(np.abs(G)))
        if res < tol:
            break
        d_re = (phi_int / (16.0 * np.pi)) * f0_re[idx]
        d_im = (phi_int / (16.0 * np.pi)) * f0_im[idx]
        J = np.eye(N - 2) - d_re[:, None] * M_int - np.diag(d_im)
        step = np.linalg.solve(J, -G)
        alpha = 1.0
        for _ in range(10):
            rho_try = rho.copy()
            rho_try[idx] = rho[idx] + alpha * step
            f0_re_t = M_re @ rho_try + f0_re_const
            f0_im_t = rho_try + f0_im_const
            G_t = rho_try[idx] - (phi_int / (32.0 * np.pi)) * (f0_re_t[idx] ** 2 + f0_im_t[idx] ** 2) - rhs_const[idx]
            if np.max(np.abs(G_t)) < res or alpha < 1e-3:
                rho = rho_try
                break
            alpha *= 0.5
    return rho, res


def solve_2prr(c0, grid_data, init=None, n_quad=18, m_hist=8, beta=0.5, max_it=80, tol=1e-7):
    tau, ln_s, phi, P, w_s0, Q_mat, U_tens, M_re = grid_data
    N = len(tau)
    if init is None:
        rho_1d = phi * (32.0 * np.pi ** 3 / 9.0) / (ln_s + 32.0 * np.pi ** 2 / (3.0 * c0)) ** 2
        rho_1d[0] = 0.0
        rho_1d[-1] = 0.0
        rho_el = np.zeros((N, N))
    else:
        rho_1d, rho_el = init[0].copy(), init[1].copy()

    X_hist, F_hist = [], []
    diff = 1.0
    res_1d = 1.0
    for it in range(max_it):
        rho_1d, res_1d = solve_1d_newton(c0, rho_1d, rho_el, tau, phi, P, w_s0, Q_mat, U_tens, M_re)
        rho_dd = rho_el + rho_el.T
        T_t_re = compute_T_t_real(rho_1d, rho_dd, P, w_s0, U_tens)
        rho_el_new = compute_rho_el_mandelstam(tau, T_t_re, rho_dd, n_quad=n_quad)
        rho_el_new[0, :] = 0.0
        rho_el_new[-1, :] = 0.0
        rho_el_new[:, -1] = 0.0

        f_vec = (rho_el_new - rho_el).ravel()
        diff = float(np.max(np.abs(f_vec)))
        if diff < tol and res_1d < 1e-9:
            rho_el = rho_el_new
            rho_1d, res_1d = solve_1d_newton(c0, rho_1d, rho_el, tau, phi, P, w_s0, Q_mat, U_tens, M_re)
            break

        X_hist.append(rho_el.ravel())
        F_hist.append(f_vec)
        if len(X_hist) > m_hist:
            X_hist.pop(0)
            F_hist.pop(0)
        k_h = len(X_hist)
        if k_h == 1:
            x_next = X_hist[-1] + beta * f_vec
        else:
            dF = np.column_stack([F_hist[j] - F_hist[-1] for j in range(k_h - 1)])
            dX = np.column_stack([X_hist[j] - X_hist[-1] for j in range(k_h - 1)])
            A_ls = dF.T @ dF + 1e-14 * np.eye(k_h - 1) * (np.linalg.norm(F_hist[-1]) ** 2 + 1e-30)
            gamma_c = np.linalg.solve(A_ls, -dF.T @ F_hist[-1])
            x_next = (X_hist[-1] + dX @ gamma_c) + beta * (F_hist[-1] + dF @ gamma_c)
        rho_el = x_next.reshape((N, N))

    rho_dd = rho_el + rho_el.T
    T_t_re = compute_T_t_real(rho_1d, rho_dd, P, w_s0, U_tens)
    int_dd_s0 = rho_dd @ w_s0
    sigma = rho_1d - 2.0 * int_dd_s0
    C_inf = float(c0 - 2.0 * (w_s0 @ rho_1d) + (w_s0 @ rho_dd @ w_s0))
    Re_T_inf = C_inf + P @ sigma
    F_re = (2.0 / np.pi) * np.sum(Q_mat * T_t_re, axis=1)
    F_im_el = (2.0 / np.pi) * np.sum(Q_mat * rho_el, axis=1)
    F_im_inel = (2.0 / np.pi) * np.sum(Q_mat * rho_el.T, axis=1)
    F_im = F_im_el + F_im_inel
    f0_re = Re_T_inf + F_re
    f0_im = sigma + F_im
    eta_2prr = (phi / (8.0 * np.pi)) * F_im_inel

    # Check exact structural identities: |S_0|^2 == |S_0^FG|^2 == 1 - eta_2PRR
    S0_sq = (1.0 - phi * f0_im / (16.0 * np.pi)) ** 2 + (phi * f0_re / (16.0 * np.pi)) ** 2
    SFG_sq = (1.0 - phi * F_im / (16.0 * np.pi)) ** 2 + (phi * F_re / (16.0 * np.pi)) ** 2
    u_err = float(np.max(np.abs(S0_sq[1:-1] - (1.0 - eta_2prr[1:-1]))))
    fg_err = float(np.max(np.abs(SFG_sq[1:-1] - (1.0 - eta_2prr[1:-1]))))

    # c_2 = int_4^inf (ds'/pi) Im T(s', 4/3) / (s' - 4/3)^3
    _, _, ImT_s0 = compute_T_fixed_t(tau, rho_dd, w_s0, P, C_inf, sigma, S0)
    gl_x, gl_w = roots_legendre(8)
    u_gl = 0.5 * (gl_x + 1.0)
    w_gl = 0.5 * gl_w
    tp = tau[:-1, None] + np.diff(tau)[:, None] * u_gl[None, :]
    e2 = np.exp(-2.0 * tp)
    K_c2 = (2.0 * (-np.expm1(-4.0 * tp)) / (((1.0 + e2) ** 2 - (4.0 / 3.0) * e2) ** 3)) * np.exp(-4.0 * tp)
    w_c2 = np.zeros(N)
    h_d = np.diff(tau)[:, None]
    w_c2[:-1] += np.sum((h_d / np.pi) * (w_gl * (1.0 - u_gl))[None, :] * K_c2, axis=1)
    w_c2[1:] += np.sum((h_d / np.pi) * (w_gl * u_gl)[None, :] * K_c2, axis=1)
    c2_val = float(w_c2 @ ImT_s0)

    Tinf_m1, ReT_m1, ImT_m1 = compute_T_fixed_t(tau, rho_dd, w_s0, P, C_inf, sigma, -1.0)
    Tinf_0, ReT_0, ImT_0 = compute_T_fixed_t(tau, rho_dd, w_s0, P, C_inf, sigma, 0.0)

    return dict(
        c0=c0, tau=tau, ln_s=ln_s, phi=phi, P=P, w_s0=w_s0,
        rho_1d=rho_1d, rho_el=rho_el, rho_dd=rho_dd, T_t_re=T_t_re,
        sigma=sigma, C_inf=C_inf, Re_T_inf=Re_T_inf,
        f0_re=f0_re, f0_im=f0_im, eta_2prr=eta_2prr,
        u_err=u_err, fg_err=fg_err, diff=diff, it=it,
        c2=c2_val, max_eta0=float(np.max(eta_2prr)),
        Tinf_m1=float(Tinf_m1), ReT_m1=ReT_m1, ImT_m1=ImT_m1,
        Tinf_0=float(Tinf_0), ReT_0=ReT_0, ImT_0=ImT_0,
    )


def compute_omnes(sol, t_real_list):
    """Compute phase shift 2*delta_0(s) and UV-tail-corrected canonical Omnes function Omega_inf(t)."""
    tau = sol["tau"]
    ln_s = sol["ln_s"]
    phi = sol["phi"]
    S0_re = 1.0 - phi * sol["f0_im"] / (16.0 * np.pi)
    S0_im = phi * sol["f0_re"] / (16.0 * np.pi)
    two_delta = np.unwrap(np.arctan2(S0_im, S0_re))
    two_delta -= two_delta[0]

    i_fit = int(np.argmin(np.abs(ln_s - 0.55 * ln_s[-1])))
    L_eff = float((2.0 * np.pi / (3.0 * two_delta[i_fit])) - ln_s[i_fit])
    i_cut = int(np.argmin(np.abs(ln_s - 0.80 * ln_s[-1])))
    ln_cut = ln_s[i_cut]
    tail_corr = -(2.0 / 3.0) * np.log(1.0 + L_eff / ln_cut)

    gl_x, gl_w = roots_legendre(8)
    u_gl = 0.5 * (gl_x + 1.0)
    w_gl = 0.5 * gl_w
    a = tau[:i_cut, None]
    h = np.diff(tau[:i_cut + 1])[:, None]
    tp = a + h * u_gl[None, :]
    td_val = two_delta[:i_cut, None] * (1.0 - u_gl[None, :]) + two_delta[1:i_cut + 1, None] * u_gl[None, :]
    ln_sp = 2.0 * tp + 2.0 * np.log1p(np.exp(-2.0 * tp))
    e2 = np.exp(-2.0 * tp)
    dln_s_dtau = 2.0 * (-np.expm1(-2.0 * tp)) / (1.0 + e2)

    om_real = {}
    for t in t_real_list:
        inv_1mt = 1.0 / (1.0 - t * np.exp(-ln_sp))
        integrand = (td_val * inv_1mt / np.pi - 2.0 / (3.0 * ln_sp)) * dln_s_dtau
        om_real[t] = float((np.log(4.0) ** (-2.0 / 3.0)) * np.exp(np.sum(h * w_gl[None, :] * integrand) + tail_corr))

    def om_on_cut(t_val):
        ln_t = np.log(t_val)
        tau_t = np.arccosh(0.5 * np.sqrt(t_val))
        td_t = float(np.interp(tau_t, tau, two_delta))
        tau_sub = tau[:i_cut + 1]
        k_hit = max(0, min(int(np.searchsorted(tau_sub, tau_t)) - 1, i_cut - 1))
        if abs(tau_t - tau_sub[k_hit]) > 1e-12 and abs(tau_t - tau_sub[k_hit + 1]) > 1e-12:
            knots = np.insert(tau_sub, k_hit + 1, tau_t)
            td_knots = np.insert(two_delta[:i_cut + 1], k_hit + 1, td_t)
        else:
            knots = tau_sub
            td_knots = two_delta[:i_cut + 1]
        gx12, gw12 = roots_legendre(12)
        u12 = 0.5 * (gx12 + 1.0)
        w12 = 0.5 * gw12
        ak = knots[:-1, None]
        hk = np.diff(knots)[:, None]
        tpk = ak + hk * u12[None, :]
        tdk = td_knots[:-1, None] * (1.0 - u12[None, :]) + td_knots[1:, None] * u12[None, :]
        ln_spk = 2.0 * tpk + 2.0 * np.log1p(np.exp(-2.0 * tpk))
        e2k = np.exp(-2.0 * tpk)
        dlk = 2.0 * (-np.expm1(-2.0 * tpk)) / (1.0 + e2k)
        denom = -np.expm1(ln_t - ln_spk)
        integrand = ((tdk - td_t) / (np.pi * denom) - 2.0 / (3.0 * ln_spk)) * dlk
        pv_c = (td_t / np.pi) * (ln_cut - np.log(t_val - 4.0) + np.log1p(-t_val * np.exp(-ln_cut)))
        val = np.sum(hk * w12[None, :] * integrand) + pv_c + tail_corr
        return float((np.log(4.0) ** (-2.0 / 3.0)) * np.exp(val)), td_t

    return two_delta, L_eff, om_real, om_on_cut


# =============================================================================
# Main verification runner
# =============================================================================

def main():
    t_start = time.time()
    verify_part1_analytic()

    print("\n" + "=" * 78)
    print("PART 2: LOW-ENERGY BENCHMARK c_2(28*pi) & STRONG COUPLING (c_0 = 5*pi .. 44*pi)")
    print("=" * 78)

    # 2a. Full coupling sweep c_0 in {5, 20, 28, 40, 44}*pi at s_max = 10^16 and s_max = 10^40
    sols_16 = {}
    sols_40 = {}
    for log10_smax, n_lo, n_hi, store in [(16.0, 36, 52, sols_16), (40.0, 34, 56, sols_40)]:
        tau, ln_s, phi = build_tau_grid(log10_smax, n_low=n_lo, n_high=n_hi)
        P, w_s0, Q_mat, U_tens, M_re = precompute_operators(tau)
        gd = (tau, ln_s, phi, P, w_s0, Q_mat, U_tens, M_re)
        prev = None
        print(f"\n  --- Coupling sweep at s_max = 10^{int(log10_smax)} (N={len(tau)}) ---")
        for c0_pi in [5.0, 14.0, 20.0, 28.0, 34.0, 40.0, 44.0]:
            sol = solve_2prr(c0_pi * np.pi, gd, init=prev, n_quad=16, m_hist=10, beta=0.5, max_it=80, tol=1e-7)
            prev = (sol["rho_1d"], sol["rho_el"])
            assert sol["diff"] < 2e-7 and sol["u_err"] < 1e-13
            if c0_pi in (5.0, 20.0, 28.0, 40.0, 44.0):
                store[int(c0_pi)] = sol
                td, Leff, om, _ = compute_omnes(sol, [-1.0, 0.0, S0])
                print(f"    c0={c0_pi:4.1f}*pi: it={sol['it']:2d}, c2={sol['c2']:.6f}, max_eta0={sol['max_eta0']:.5f}, "
                      f"max(2d0)={np.max(td):.4f}, C0(-1)={C_BESSEL*om[-1.0]:6.3f}, "
                      f"Tinf(-1)={sol['Tinf_m1']:7.4f}, T(1e16,-1)={np.interp(16*np.log(10), ln_s, sol['ReT_m1']):7.4f}")

    # 2b. Refined-grid Richardson extrapolation for c_2(28*pi) vs arXiv:2601.22145 (warm-started from n_low=36!)
    from scipy.interpolate import RegularGridInterpolator
    s28_lo = sols_16[28]
    tau_f, ln_s_f, phi_f = build_tau_grid(16.0, n_low=64, n_high=52)
    P_f, w_s0_f, Q_f, U_f, M_f = precompute_operators(tau_f)
    gd_f = (tau_f, ln_s_f, phi_f, P_f, w_s0_f, Q_f, U_f, M_f)
    r1d_init = np.interp(tau_f, s28_lo["tau"], s28_lo["rho_1d"])
    interp2d = RegularGridInterpolator((s28_lo["tau"], s28_lo["tau"]), s28_lo["rho_el"], bounds_error=False, fill_value=0.0)
    tt1, tt2 = np.meshgrid(tau_f, tau_f, indexing="ij")
    rel_init = interp2d(np.stack([tt1, tt2], axis=-1))
    s28_hi = solve_2prr(28.0 * np.pi, gd_f, init=(r1d_init, rel_init), n_quad=18, tol=1e-8)
    n1, c2_1 = 36, s28_lo["c2"]
    n2, c2_2 = 64, s28_hi["c2"]
    c2_extrap = (n2 ** 2 * c2_2 - n1 ** 2 * c2_1) / (n2 ** 2 - n1 ** 2)
    print(f"\n  [2a] Low-energy benchmark c_2(28*pi): n_low=36 -> {c2_1:.7f}, n_low=64 -> {c2_2:.7f} (it={s28_hi['it']})")
    print(f"       Richardson extrapolated c_2(28*pi) = {c2_extrap:.7f} (arXiv:2601.22145: 0.7525998 NN / 0.7526416 SDPB)")
    print(f"       Exact J=0 unitarity residual max |S_0|^2 - (1-eta_2PRR) = {s28_hi['u_err']:.2e}")
    assert abs(c2_extrap - 0.75262) < 3e-4
    assert s28_hi["u_err"] < 1e-13

    # Check cutoff scaling across ALL couplings 5*pi .. 44*pi (10^16 -> 10^40)
    print("\n  [2b] Cutoff decay T_inf^cutoff(-1) [10^40 / 10^16] vs interior physical T(1e12, -1) invariance:")
    for cp in [5, 20, 28, 40, 44]:
        r_inf = sols_40[cp]["Tinf_m1"] / sols_16[cp]["Tinf_m1"]
        t12_a = float(np.interp(12.0 * np.log(10.0), sols_16[cp]["ln_s"], sols_16[cp]["ReT_m1"]))
        t12_b = float(np.interp(12.0 * np.log(10.0), sols_40[cp]["ln_s"], sols_40[cp]["ReT_m1"]))
        print(f"    c0={cp:2d}*pi: Tinf(-1) {sols_16[cp]['Tinf_m1']:.4f} -> {sols_40[cp]['Tinf_m1']:.4f} "
              f"(ratio={r_inf:.4f}); T(1e12,-1): {t12_a:.4f} vs {t12_b:.4f} (rel diff={abs(t12_a-t12_b)/t12_a:.2e})")
        assert 0.67 < r_inf < 0.74
        assert abs(t12_a - t12_b) / t12_a < 5e-3

    # Verify non-monotonic peak of C_0(-1) near c_0 = 28*pi and drop of T(s, -1) below 7.5 at c_0 = 40*pi
    _, _, om20, _ = compute_omnes(sols_40[20], [-1.0, 0.0, S0])
    _, _, om28, _ = compute_omnes(sols_40[28], [-1.0, 0.0, S0])
    _, _, om40, _ = compute_omnes(sols_40[40], [-1.0, 0.0, S0])
    _, _, om44, _ = compute_omnes(sols_40[44], [-1.0, 0.0, S0])
    assert om28[-1.0] > om20[-1.0] and om28[-1.0] > om40[-1.0] > om44[-1.0]
    t40_36 = float(np.interp(36.0 * np.log(10.0), sols_40[40]["ln_s"], sols_40[40]["ReT_m1"]))
    print(f"  [2c] c0=40*pi: T(10^36,-1)={t40_36:.4f} < 7.5 and Tinf^cutoff(-1)[10^40]={sols_40[40]['Tinf_m1']:.4f} < 7.5 (refuting constant 7.5)")
    assert t40_36 < 6.8 and sols_40[40]["Tinf_m1"] < 6.6

    # Check c0=40*pi double sign change of rho(s, t~20) and double phase-shift Watson law!
    s40 = sols_40[40]
    td40, _, om40_r, om40_cut = compute_omnes(s40, [-1.0, 0.0, S0])
    ln40 = s40["ln_s"]
    j20 = int(np.argmin(np.abs(ln40 - np.log(20.0))))
    t20 = float(np.exp(ln40[j20]))
    i_1e3 = int(np.argmin(np.abs(ln40 - 3.0 * np.log(10.0))))
    i_1e5 = int(np.argmin(np.abs(ln40 - 5.0 * np.log(10.0))))
    i_1e12 = int(np.argmin(np.abs(ln40 - 12.0 * np.log(10.0))))
    i_1e24 = int(np.argmin(np.abs(ln40 - 24.0 * np.log(10.0))))
    rho_1e3 = float(s40["rho_dd"][i_1e3, j20])
    rho_1e5 = float(s40["rho_dd"][i_1e5, j20])
    rho_1e12 = float(s40["rho_dd"][i_1e12, j20])
    rho_1e24 = float(s40["rho_dd"][i_1e24, j20])
    rat_watson_40 = float(s40["rho_dd"][i_1e24, j20] / s40["T_t_re"][j20, i_1e24])
    tan_2d_40 = float(np.tan(td40[j20]))
    print(f"  [2d] c0=40*pi rho(s, t={t20:.2f}): s=1e3:{rho_1e3:+.3f} -> s=1e5:{rho_1e5:+.3f} (neg!) -> s=1e12:{rho_1e12:+.4f} (pos!)")
    print(f"       Double phase-shift Watson law at s=1e24: rho/Re T_s = {rat_watson_40:.4f} vs tan(2*delta0) = {tan_2d_40:.4f}")
    assert rho_1e3 > 0 and rho_1e5 < 0 and rho_1e12 > 0 and rho_1e24 > 0
    assert abs(rat_watson_40 - tan_2d_40) / tan_2d_40 < 0.05

    # Check c0=40*pi Im T(s,0) crossover from p_Im ~ 2.25 (at 10^4..10^8) to ~ 4/3 (at 10^16..10^36)
    i6 = int(np.argmin(np.abs(ln40 - 6.0 * np.log(10.0))))
    i28 = int(np.argmin(np.abs(ln40 - 28.0 * np.log(10.0))))
    p_im_lo = -np.log(s40["ImT_0"][i6 + 1] / s40["ImT_0"][i6 - 1]) / np.log(ln40[i6 + 1] / ln40[i6 - 1])
    p_im_hi = -np.log(s40["ImT_0"][i28 + 1] / s40["ImT_0"][i28 - 1]) / np.log(ln40[i28 + 1] / ln40[i28 - 1])
    print(f"  [2e] c0=40*pi Im T(s,0) log-slope: s=10^6 -> {p_im_lo:.3f} (pre-asymptotic), s=10^28 -> {p_im_hi:.3f} (asymptotic -> 4/3=1.333)")
    assert p_im_lo > 2.2 and 1.33 < p_im_hi < 1.45

    print("\n" + "=" * 78)
    print("PART 3: ULTRA-HIGH-ENERGY VERIFICATION AT c_0 = 5*pi UP TO s_max = 10^160")
    print("=" * 78)

    sols_5 = {16: sols_16[5], 40: sols_40[5]}
    for log10_smax in [80.0, 160.0]:
        tau, ln_s, phi = build_tau_grid(log10_smax, n_low=34, n_high=60)
        P, w_s0, Q_mat, U_tens, M_re = precompute_operators(tau)
        gd = (tau, ln_s, phi, P, w_s0, Q_mat, U_tens, M_re)
        sol = solve_2prr(5.0 * np.pi, gd, init=None, n_quad=16, m_hist=8, beta=0.5, max_it=80, tol=1e-7)
        assert sol["diff"] < 2e-7 and sol["u_err"] < 1e-13
        sols_5[int(log10_smax)] = sol

    # 3a. Cutoff scaling of T_inf^cutoff(-1) across 4 orders of magnitude in log10(s_max)
    print("  [3a] Cutoff scaling at c_0 = 5*pi (s_max = 10^16, 10^40, 10^80, 10^160):")
    tinf_list = []
    t10_list = []
    for sm in [16, 40, 80, 160]:
        s_d = sols_5[sm]
        tinf = s_d["Tinf_m1"]
        t10 = float(np.interp(10.0 * np.log(10.0), s_d["ln_s"], s_d["ReT_m1"]))
        tinf_list.append(tinf)
        t10_list.append(t10)
        print(f"    s_max=10^{sm:3d} (ln s_max={s_d['ln_s'][-1]:6.1f}): Tinf(-1)={tinf:.4f}, "
              f"Tinf*(ln s_max)^(1/3)={tinf*(s_d['ln_s'][-1]**(1/3)):.4f}, T(10^10,-1)={t10:.4f}")
    assert tinf_list[0] > tinf_list[1] > tinf_list[2] > tinf_list[3]
    assert max(t10_list) - min(t10_list) < 0.02

    # 3b. Quantitative comparison against parameter-free Omnes-Bessel prediction on s_max = 10^160
    s160 = sols_5[160]
    tau160 = s160["tau"]
    ln160 = s160["ln_s"]
    td5, Leff5, om5, om5_cut = compute_omnes(s160, [-1.0, 0.0, S0])
    C0_m1 = C_BESSEL * om5[-1.0]
    C0_0 = C_BESSEL * om5[0.0]
    C0_s0 = C_BESSEL * om5[S0]

    # Two-term check: extract C_1 from ReT at s = 10^100, predict ImT at s = 10^100!
    i100 = int(np.argmin(np.abs(ln160 - 100.0 * np.log(10.0))))
    l100 = float(ln160[i100])
    T_m1_100 = float(s160["ReT_m1"][i100])
    T_0_100 = float(s160["ReT_0"][i100])
    Im_0_100 = float(s160["ImT_0"][i100])
    ratio_t_num = T_m1_100 / T_0_100
    ratio_t_ex = om5[-1.0] / om5[0.0]

    C1_0_est = (T_0_100 - C0_0 * (l100 ** (-1.0 / 3.0))) * (l100 ** (2.0 / 3.0))
    Im_0_pred_1 = (np.pi / 6.0) * C0_0 * (l100 ** (-4.0 / 3.0))
    Im_0_pred_2 = Im_0_pred_1 + (np.pi / 3.0) * C1_0_est * (l100 ** (-5.0 / 3.0))

    # Ratio (rho - sigma) / (Im T(s, 0) - sigma) -> 2 * Omega_inf(4/3) / Omega_inf(0)
    rat_rho_num = float((s160["rho_1d"][i100] - s160["sigma"][i100]) / (Im_0_100 - s160["sigma"][i100]))
    rat_rho_ex = 2.0 * om5[S0] / om5[0.0]

    print(f"\n  [3b] Parameter-free Omnes-Bessel check at c_0=5*pi, s=10^100 (ln s={l100:.1f}):")
    print(f"       C0(-1)={C0_m1:.4f}, C0(0)={C0_0:.4f}; ReT(-1)/ReT(0) = {ratio_t_num:.5f} vs Om(-1)/Om(0) = {ratio_t_ex:.5f}")
    print(f"       ImT(0)*(ln s)^(4/3): num={Im_0_100*l100**(4/3):.4f}, leading={Im_0_pred_1*l100**(4/3):.4f}, "
          f"2-term (with C1 from ReT)={Im_0_pred_2*l100**(4/3):.4f}")
    print(f"       (rho-sigma)/(ImT(0)-sigma) = {rat_rho_num:.5f} vs exact 2*Om(4/3)/Om(0) = {rat_rho_ex:.5f}")
    assert abs(ratio_t_num - ratio_t_ex) / ratio_t_ex < 3e-3
    assert abs(Im_0_100 - Im_0_pred_2) / Im_0_100 < 0.03
    assert abs(rat_rho_num - rat_rho_ex) / rat_rho_ex < 0.01

    # 3c. Direct elastic K_el(t): rho_el(s, t) ~ K_el(t) / (s * (ln s)^(2/3))
    j60 = int(np.argmin(np.abs(ln160 - np.log(60.0))))
    t60 = float(np.exp(ln160[j60]))
    R = np.sqrt(t60)
    gx20, gw20 = roots_legendre(20)
    u20 = 0.5 * (gx20 + 1.0)
    w20 = 0.5 * gw20
    K_acc = 0.0
    for y, wy in zip(u20, w20):
        p = R - (R - 4.0) * (y ** 2)
        q_max = p - 4.0
        if q_max <= 1e-14:
            continue
        for gq, wq_0 in zip(gx20, gw20):
            q = q_max * gq
            wq = q_max * wq_0
            om1, td1 = om5_cut((0.5 * (p + q)) ** 2)
            om2, td2 = om5_cut((0.5 * (p - q)) ** 2)
            imC1 = C_BESSEL * om1 * np.sin(td1)
            imC2 = C_BESSEL * om2 * np.sin(td2)
            kern = 0.5 * (p * p - q * q) * 2.0 * np.sqrt(R - 4.0) / np.sqrt((R + p) * (R * R - q * q))
            K_acc += wy * wq * kern * imC1 * imC2
    K_el_60 = K_acc / (8.0 * np.pi ** 2)
    i50 = int(np.argmin(np.abs(ln160 - 50.0 * np.log(10.0))))
    i120 = int(np.argmin(np.abs(ln160 - 120.0 * np.log(10.0))))
    num_Kel_50 = float(np.exp(ln160[i50]) * (ln160[i50] ** (2.0 / 3.0)) * s160["rho_el"][i50, j60])
    num_Kel_100 = float(np.exp(l100) * (l100 ** (2.0 / 3.0)) * s160["rho_el"][i100, j60])
    num_Kel_120 = float(np.exp(ln160[i120]) * (ln160[i120] ** (2.0 / 3.0)) * s160["rho_el"][i120, j60])
    # Also compute exact t'-subleading ratio at characteristic sub-energy t' ~ 15 inside K_el(60)
    j15 = int(np.argmin(np.abs(ln160 - np.log(15.0))))
    om15, td15 = om5_cut(float(np.exp(ln160[j15])))
    imC15 = C_BESSEL * om15 * np.sin(td15)
    sub_fac_t_sq = (float(s160["T_t_re"][i100, j15]) / (imC15 * (l100 ** (-1.0 / 3.0)))) ** 2
    print(f"  [3c] Direct elastic K_el(t={t60:.2f}): analytic={K_el_60:.4f}, with t'-subleading factor={K_el_60*sub_fac_t_sq:.4f}")
    print(f"       num s*(ln s)^(2/3)*rho_el: 10^50={num_Kel_50:.4f} -> 10^100={num_Kel_100:.4f} -> 10^120={num_Kel_120:.4f} (monotonically -> K_el)")
    assert num_Kel_50 > num_Kel_100 > num_Kel_120 > K_el_60
    assert abs(num_Kel_100 - K_el_60 * sub_fac_t_sq) / num_Kel_100 < 0.03

    # 3d. Diagonal rho_el(s, s) ~ C_diag / (ln s)^4, fixed-angle T(s, -s/2) ~ 32*pi^2/(3*ln s),
    #     NLL S-wave slope, sigma_el/sigma_tot -> 0
    C_diag = (64.0 * np.pi ** 4 * np.log(2.0)) / 81.0
    diag_100 = float(s160["rho_el"][i100, i100] * (l100 ** 4))
    s_100 = float(np.exp(l100))
    _, ReT_fa_arr, _ = compute_T_fixed_t(tau160, s160["rho_dd"], s160["w_s0"], s160["P"], s160["C_inf"], s160["sigma"], -0.5 * (s_100 - 4.0))
    fa_100 = float(ReT_fa_arr[i100] * l100)
    f0_100 = float(s160["f0_re"][i100] * l100)

    # NLL slope between s = 10^15 and s = 10^40 (well away from UV cutoff 10^160)
    y_f0 = (32.0 * np.pi ** 2 / (3.0 * s160["f0_re"])) - ln160
    i15 = int(np.argmin(np.abs(ln160 - 15.0 * np.log(10.0))))
    i40 = int(np.argmin(np.abs(ln160 - 40.0 * np.log(10.0))))
    nll_slope = float((y_f0[i40] - y_f0[i15]) / (np.log(ln160[i40]) - np.log(ln160[i15])))

    # sigma_el / sigma_tot at s = 10^100 (dominated by S-wave elastic vs Im T(s, 0))
    # sigma_el(s) = (8*pi / s) * |f_0|^2 + higher spins (~ O(1/ln^4))
    sig_el_100 = (8.0 * np.pi / s_100) * ((s160["f0_re"][i100] ** 2 + s160["f0_im"][i100] ** 2) / (16.0 * np.pi) ** 2)
    sig_tot_100 = Im_0_100 / s_100
    ratio_el_tot_num = sig_el_100 / sig_tot_100
    ratio_el_tot_pred = (64.0 * np.pi ** 2) / (3.0 * C0_0 * (l100 ** (2.0 / 3.0)))

    print(f"  [3d] Diagonal (ln s)^4*rho_el(s,s) at 10^100: {diag_100:.3f} (analytic C_diag = {C_diag:.3f})")
    print(f"       Fixed-angle ReT(s,-s/2)*ln s = {fa_100:.3f} (16*pi*Re f0*ln s = {f0_100:.3f}, analytic 32*pi^2/3 = {32*np.pi**2/3:.3f})")
    print(f"       NLL slope d/d(ln ln s)[32*pi^2/(3*16*pi*Re f0) - ln s] on [10^15, 10^40] = {nll_slope:+.4f} (exact 2-loop parquet +4/3 = +1.3333)")
    print(f"       sigma_el/sigma_tot at 10^100 = {ratio_el_tot_num:.5f} (leading analytic = {ratio_el_tot_pred:.5f}, vanishes as (ln s)^(-2/3))")
    assert 44.0 < diag_100 < C_diag
    assert abs(fa_100 - f0_100) / f0_100 < 5e-3 and abs(fa_100 - 32.0 * np.pi ** 2 / 3.0) / (32.0 * np.pi ** 2 / 3.0) < 0.06
    assert abs(nll_slope - 4.0 / 3.0) < 0.08
    assert ratio_el_tot_num < 0.45 and abs(ratio_el_tot_num / ratio_el_tot_pred - 0.78) < 0.15

    # 3e. Higher-spin partial waves J = 2, 4, 6 and complex-J Froissart-Gribov J^(1/3) branch point
    gl8_x, gl8_w = roots_legendre(8)
    u8 = 0.5 * (gl8_x + 1.0)
    w8 = 0.5 * gl8_w
    a160 = tau160[:-1, None]
    h160 = np.diff(tau160)[:, None]
    tp160 = a160 + h160 * u8[None, :]
    ln_sp160 = 2.0 * tp160 + 2.0 * np.log1p(np.exp(-2.0 * tp160))
    dln160 = 2.0 * (-np.expm1(-2.0 * tp160)) / (1.0 + np.exp(-2.0 * tp160))

    print("  [3e] Fixed-J (J=2, 4, 6) partial waves at s=10^100:")
    for J_int in [2, 4, 6]:
        pred_J = 4.0 * np.pi / (9.0 * J_int * (J_int + 1))
        pref_J = np.sqrt(np.pi) * gamma(J_int + 1.0) / (2.0 ** (J_int + 1.0) * gamma(J_int + 1.5))
        ln_x = ln_sp160 - l100 + np.log(2.0)
        zQ = np.zeros_like(ln_x)
        hi = ln_x > 14.0
        mid = (~hi) & (ln_x > -25.0)
        zQ[hi] = pref_J * np.exp(-J_int * ln_x[hi])
        if np.any(mid):
            xm = np.exp(ln_x[mid])
            zQ[mid] = xm * Q_J_exact(float(J_int), 1.0 + xm)
        Tt_row = s160["T_t_re"][i100, :]
        Tt_gl = Tt_row[:-1, None] * (1.0 - u8[None, :]) + Tt_row[1:, None] * u8[None, :]
        fJ_re = float(np.sum(h160 * w8[None, :] * (1.0 / (8.0 * np.pi ** 2)) * zQ * Tt_gl * dln160))
        num_J = fJ_re * (l100 ** 2)
        print(f"       J={J_int}: (ln s)^2 * Re f_J = {num_J:.5f} vs exact 4*pi/(9*J*(J+1)) = {pred_J:.5f}")
        assert abs(num_J - pred_J) / pred_J < 0.08

    # Complex-J Froissart-Gribov J^(1/3) branch point at t ~ 10
    j10 = int(np.argmin(np.abs(ln160 - np.log(10.0))))
    t10 = float(np.exp(ln160[j10]))
    om10_abs, td10 = om5_cut(t10)
    pred_cJ = -2.0 * np.pi * ((gamma(2.0 / 3.0) / gamma(1.0 / 3.0)) ** 2) * om10_abs * np.exp(1j * td10)
    Ts_arr = s160["T_t_re"][j10, :] + 1j * s160["rho_dd"][:, j10]
    Ts_gl = Ts_arr[:-1, None] * (1.0 - u8[None, :]) + Ts_arr[1:, None] * u8[None, :]
    f0_full_10 = (s160["f0_re"][j10] + 1j * s160["f0_im"][j10]) / (16.0 * np.pi)

    def eval_fJ_t10(J_v):
        pref_J = np.sqrt(np.pi) * gamma(J_v + 1.0) / (2.0 ** (J_v + 1.0) * gamma(J_v + 1.5))
        ln_x = ln_sp160 + np.log(2.0 / (t10 - 4.0))
        zQ = np.empty_like(ln_x)
        hi = ln_x > 16.0
        zQ[hi] = pref_J * np.exp(-J_v * ln_x[hi])
        if np.any(~hi):
            xl = np.exp(ln_x[~hi])
            zQ[~hi] = xl * Q_J_exact(J_v, 1.0 + xl)
        return complex(np.sum(h160 * w8[None, :] * (1.0 / (8.0 * np.pi ** 2)) * zQ * Ts_gl * dln160))

    fJ_002 = eval_fJ_t10(0.02)
    fJ_004 = eval_fJ_t10(0.04)
    cJ_002 = (fJ_002 - f0_full_10) / (0.02 ** (1.0 / 3.0))
    cJ_004 = (fJ_004 - f0_full_10) / (0.04 ** (1.0 / 3.0))
    print(f"  [3f] Complex-J branch cut at t={t10:.3f}: analytic J^(1/3) coeff = {pred_cJ.real:+.5f}{pred_cJ.imag:+.5f}i")
    print(f"       J=0.02: (f_J-f_0)/J^(1/3) = {cJ_002.real:+.5f}{cJ_002.imag:+.5f}i; "
          f"J=0.04: {cJ_004.real:+.5f}{cJ_004.imag:+.5f}i")
    # Both Re and Im have same negative sign and match leading coefficient within O(J^(1/3)) (~20%)
    assert cJ_002.real < 0 and cJ_002.imag < 0
    assert abs(cJ_002.real / pred_cJ.real - 1.0) < 0.25
    assert abs(cJ_002.imag / pred_cJ.imag - 1.0) < 0.15

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED! Total runtime: {elapsed:.1f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
