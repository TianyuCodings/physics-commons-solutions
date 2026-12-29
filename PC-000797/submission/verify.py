#!/usr/bin/env python3
"""Self-contained deterministic verification suite for PC-000797 (Revision 1):
Microscopic Origin of Slow Stress Relaxation in Living Cells.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no numba).
Reproduces every theorem, numerical constant, sensitivity sweep, model fit,
and diagnostic table in SOLUTION.md and CHANGES.md.
"""
from pathlib import Path
import csv
import time
import numpy as np
from scipy import integrate, interpolate, optimize, special

DATA_DIR = Path(__file__).resolve().parent / "data"


# ==============================================================================
# Core Exact Quadrature Primitives
# ==============================================================================
def g_inv_general_exact(x, alpha_mob=2.0):
    """High-precision rescaled adaptive quadrature for the transient-limit truncation
    Eq. (e21) of arXiv:2104.11868 generalized to M_qq ~ q^(alpha_mob):
        [g_a(x)]^-1 = int_0^inf q^(2+a) / ((q^2 + x)*(q^(4+a) + x*q^(2+a) - i)) dq
    """
    a = float(alpha_mob)
    s1 = -np.log(max(x, 1e-12)) / (2.0 + a)
    s2 = 0.5 * np.log(max(x, 1e-12))
    smin = min(s1, s2) - 18.0
    smax = max(s1, s2) + 18.0
    pts = sorted([s1 - 2.0, s1, s1 + 2.0, s2 - 2.0, s2, s2 + 2.0])
    scale_re = x**1.5 if x > 1.0 else 1.0
    scale_im = x**(2.0 + 1.0 / (2.0 + a)) if x > 1.0 else 1.0

    def re_l(s):
        q = np.exp(s)
        r = (q**(2.0 + a)) * (q * q + x)
        return scale_re * (q**(3.0 + a)) * r / ((q * q + x) * (r * r + 1.0))

    def im_l(s):
        q = np.exp(s)
        r = (q**(2.0 + a)) * (q * q + x)
        return scale_im * (q**(3.0 + a)) / ((q * q + x) * (r * r + 1.0))

    re_v = integrate.quad(re_l, smin, smax, points=pts, limit=400, epsabs=0.0, epsrel=1e-12)[0] / scale_re
    im_v = integrate.quad(im_l, smin, smax, points=pts, limit=400, epsabs=0.0, epsrel=1e-12)[0] / scale_im
    return re_v + 1j * im_v


def build_ginv_table():
    """Precompute C^2 cubic-spline lookup table for alpha_mob=2 on log(x) in [-14, 14]."""
    lx = np.linspace(-14.0, 14.0, 281)
    vals = np.array([g_inv_general_exact(np.exp(v), 2.0) for v in lx])
    cs_re = interpolate.CubicSpline(lx, np.log(vals.real))
    cs_im = interpolate.CubicSpline(lx, np.log(vals.imag))
    return lx, vals, cs_re, cs_im


def g_inv_fast(x, gtable):
    _, _, cs_re, cs_im = gtable
    is_scal = np.isscalar(x)
    x_arr = np.atleast_1d(np.asarray(x, dtype=float))
    lx = np.log(np.maximum(x_arr, 1e-30))
    re = np.empty_like(lx)
    im = np.empty_like(lx)
    mid = (lx >= -14.0) & (lx <= 14.0)
    if np.any(mid):
        re[mid] = np.exp(cs_re(lx[mid]))
        im[mid] = np.exp(cs_im(lx[mid]))
    big = lx > 14.0
    if np.any(big):
        xb = x_arr[big]
        re[big] = (np.pi / 4.0) * (xb**-1.5) * (1.0 - np.sqrt(2.0) * np.cos(np.pi / 8.0) * (xb**-0.75))
        im[big] = (np.pi / 4.0) * (xb**-1.5) * (np.sqrt(2.0) * np.sin(np.pi / 8.0) * (xb**-0.75))
    small = lx < -14.0
    if np.any(small):
        c0 = np.pi / (6.0 * np.sqrt(2.0))
        re[small] = c0
        im[small] = c0
    res = re + 1j * im
    return complex(res[0]) if is_scal else res


# Full-q dimensionless Chen et al. (2021) Eqs. (e36)-(e37) susceptibility
def _chi_p_dimless(X_bar):
    a = 1.63 * np.maximum(np.asarray(X_bar, dtype=float), 0.0)
    out = np.empty_like(a)
    small = a < 1e-8
    out[small] = 2.09 * (1.0 / 3.0 - 0.4 * a[small])
    ab = a[~small]
    sa = np.sqrt(ab)
    out[~small] = 2.09 * 0.5 / ab * ((0.5 * np.pi - np.arctan(1.0 / sa)) / sa - 1.0 / (1.0 + ab))
    return float(out) if np.isscalar(X_bar) else out


def _make_r_quad(n1=60, n2=32):
    u, wu = np.polynomial.legendre.leggauss(n1)
    u = 0.5 * (np.log(0.5) + 15.0) * u + 0.5 * (np.log(0.5) - 15.0)
    wu = 0.5 * (np.log(0.5) + 15.0) * wu
    r1 = np.exp(u)
    w1 = wu * r1
    v, wv = np.polynomial.legendre.leggauss(n2)
    v = 0.5 * (np.log(0.5) + 11.0) * v + 0.5 * (np.log(0.5) - 11.0)
    wv = 0.5 * (np.log(0.5) + 11.0) * wv
    r2 = 1.0 - np.exp(v)
    w2 = wv * np.exp(v)
    r = np.concatenate([r1, r2])
    wr = np.concatenate([w1, w2])
    return r, wr, (r**4) / ((1.0 - r**3) ** 2)


_R_NODES, _R_WTS, _F_NODES = _make_r_quad()


def chi_dimless_direct(W_bar, X_bar):
    """Direct quadrature for dimensionless full-q susceptibility gamma2 * tau_off^(-1/2) * chi(w, sigma)
    from arXiv:2104.11868 Eqs. (e36)-(e37) in the physical tau_per << tau_off limit.
    """
    Wb = np.asarray(W_bar, dtype=float)[..., None]
    Xb = np.asarray(X_bar, dtype=float)[..., None]
    a = 0.23 * (_R_NODES**2) + 0.38 * Xb
    fa = _F_NODES * a
    denom = fa * fa + Wb * Wb
    pref = 0.11 * _R_WTS * (_F_NODES / a)
    re_t = np.sum(pref * fa / denom, axis=-1)
    im_t = np.sum(pref * Wb / denom, axis=-1)
    re_p = _chi_p_dimless(X_bar)
    return (re_t + re_p) + 1j * im_t


def build_chi2d_spline():
    """Build C^2 bicubic spline of log(Re chi) and log(Im chi) over log(W_bar) x log(X_bar)
    and cross-check against direct quadrature to < 1e-4 relative error.
    """
    lw = np.linspace(-20.0, 8.0, 95)
    lx = np.linspace(-24.0, 8.0, 105)
    W_g = np.exp(lw)[:, None]
    X_g = np.exp(lx)[None, :]
    Z = chi_dimless_direct(W_g, X_g)
    sp_re = interpolate.RectBivariateSpline(lw, lx, np.log(Z.real), kx=3, ky=3)
    sp_im = interpolate.RectBivariateSpline(lw, lx, np.log(Z.imag), kx=3, ky=3)
    for wt, xt in [(1e-4, 1e-2), (1e-2, 0.5), (0.1, 2.0), (1.0, 5.0), (1e-6, 1e-4)]:
        z_dir = chi_dimless_direct(wt, xt)
        z_sp = np.exp(sp_re(np.log(wt), np.log(xt), grid=False)) + 1j * np.exp(sp_im(np.log(wt), np.log(xt), grid=False))
        rel = abs(z_sp - z_dir) / abs(z_dir)
        assert rel < 1e-4, f"2D spline rel err too large at ({wt},{xt}): {rel}"
    return sp_re, sp_im


_CHI2D_SPLINE = build_chi2d_spline()


def chi_dimless_vec(W_bar, X_bar):
    """Fast verified evaluation of chi_dimless using C^2 bicubic spline in log-log space,
    falling back to direct quadrature outside spline domain or at X_bar = 0.
    """
    Wb, Xb = np.broadcast_arrays(np.asarray(W_bar, dtype=float), np.asarray(X_bar, dtype=float))
    if np.any(Xb <= np.exp(-23.5)) or np.any(Xb >= np.exp(7.5)) or np.any(Wb <= np.exp(-19.5)) or np.any(Wb >= np.exp(7.5)):
        return chi_dimless_direct(W_bar, X_bar)
    lw = np.log(Wb)
    lx = np.log(Xb)
    sp_re, sp_im = _CHI2D_SPLINE
    re = np.exp(sp_re(lw, lx, grid=False))
    im = np.exp(sp_im(lw, lx, grid=False))
    out = re + 1j * im
    return complex(out) if np.isscalar(W_bar) and np.isscalar(X_bar) else out


def rmsle_pair(kp_p, kpp_p, kp, kpp):
    e1 = float(np.sqrt(np.mean((np.log(kp_p) - np.log(kp)) ** 2)))
    e2 = float(np.sqrt(np.mean((np.log(kpp_p) - np.log(kpp)) ** 2)))
    return e1, e2, float(np.sqrt(0.5 * (e1 * e1 + e2 * e2)))


# ==============================================================================
# Verification Sections
# ==============================================================================
def verify_theorem1(gtable):
    print("=" * 78)
    print("SECTION 1: THEOREM 1 — TRANSIENT-LIMIT TRUNCATION (M_qq = a2 q^2) FLOOR")
    print("           & EXPLICIT FULL-MODEL Eq. (e37) BEHAVIOR BELOW 1/4")
    print("=" * 78)

    # 1a. Exact high-x asymptotics for transient-limit truncation alpha_mob = 2
    x_test = 1.0e4
    g_num = 1.0 / g_inv_general_exact(x_test, 2.0)
    g_asym = (4.0 / np.pi) * (x_test**1.5) * (1.0 + np.sqrt(2.0) * np.exp(-1j * np.pi / 8.0) * (x_test**-0.75))
    err_re = abs(g_num.real - g_asym.real) / g_num.real
    err_im = abs(g_num.imag - g_asym.imag) / abs(g_num.imag)
    print(f"High-x asymptotics (M_qq = a2 q^2) at x=1e4: rel_err(Re g)={err_re:.2e}, rel_err(Im g)={err_im:.2e}")
    assert err_re < 5e-6 and err_im < 5e-3

    # 1b. Exact g_inv(0) = pi/(6*sqrt(2))*(1 + i)
    g0_num = g_inv_general_exact(0.0, 2.0)
    g0_ex = (np.pi / (6.0 * np.sqrt(2.0))) * (1.0 + 1j)
    assert abs(g0_num - g0_ex) / abs(g0_ex) < 1e-10
    print(f"Zero-stress g_inv(0) = {g0_num.real:.8f} + {g0_num.imag:.8f}i (exact pi/(6*sqrt(2))*(1+i), err={abs(g0_num-g0_ex):.2e})")

    # 1c. Strict monotonicity of beta' and beta'' > 1/4 across 10 decades x in [1e-4, 1e6]
    xs = np.geomspace(1e-4, 1e6, 41)
    dx = 1e-4
    bp_arr, bpp_arr, kk_arr = [], [], []
    for x in xs:
        gm = 1.0 / g_inv_general_exact(x * np.exp(-dx), 2.0)
        g0 = 1.0 / g_inv_general_exact(x, 2.0)
        gp = 1.0 / g_inv_general_exact(x * np.exp(+dx), 2.0)
        nup = np.log(gp.real / gm.real) / (2.0 * dx)
        nupp = np.log((-gp.imag) / (-gm.imag)) / (2.0 * dx)
        bp = 0.5 - nup / 3.0
        bpp = 0.5 - nupp / 3.0
        bp_arr.append(bp)
        bpp_arr.append(bpp)
        kk_arr.append(((-g0.imag) / g0.real) / np.tan(0.5 * np.pi * bp))
    bp_arr, bpp_arr, kk_arr = np.array(bp_arr), np.array(bpp_arr), np.array(kk_arr)

    kk_lim = 8.0 * (np.sqrt(2.0) - 1.0) / np.pi
    sub_coeff_exact = 0.5 * np.sqrt(2.0) * np.cos(np.pi / 8.0)
    sub_coeff_num = (bpp_arr[-1] - 0.25) * (xs[-1] ** 0.75)
    print(f"Transient truncation x in [1e-4, 1e6]: monotone beta'={bool(np.all(np.diff(bp_arr)<0))}, "
          f"monotone beta''={bool(np.all(np.diff(bpp_arr)<0))}, min(beta'')={bpp_arr.min():.6f} > 0.25")
    print(f"Subleading coeff (beta''-1/4)*x^(3/4): num={sub_coeff_num:.6f} vs exact sqrt(2)/2*cos(pi/8)={sub_coeff_exact:.6f}")
    print(f"KK mimicry tan(d)/tan(pi*b'/2): range=[{kk_arr.min():.5f}, {kk_arr.max():.5f}], "
          f"x=1e6={kk_arr[-1]:.6f} vs exact 8(sqrt(2)-1)/pi={kk_lim:.6f}")
    assert np.all(np.diff(bp_arr) < 0) and np.all(np.diff(bpp_arr) < 0)
    assert bpp_arr.min() > 0.25
    assert abs(sub_coeff_num - sub_coeff_exact) / sub_coeff_exact < 1e-3
    assert abs(kk_arr[-1] - kk_lim) / kk_lim < 1e-4
    assert 1.0 <= kk_arr.min() and kk_arr.max() < 1.122

    # 1d. Generalized single-power-law mobility M_qq ~ q^(alpha_mob) theorem at x=1e6
    print("\nGeneralized algebraic mobility M_qq ~ q^(alpha_mob) (transient truncation) at x=1e6:")
    for am in [0.0, 1.0, 2.0, 4.0]:
        b0 = 3.0 / (4.0 + am)
        bmin = 1.0 / (2.0 + am)
        kk_ex = (2.0 * (2.0 + am) / np.pi) * np.tan(0.5 * np.pi / (2.0 + am))
        x1 = 1e6
        gm = 1.0 / g_inv_general_exact(x1 * np.exp(-dx), am)
        g0 = 1.0 / g_inv_general_exact(x1, am)
        gp = 1.0 / g_inv_general_exact(x1 * np.exp(+dx), am)
        gw = 2.0 / (4.0 + am)
        bp = b0 - gw * np.log(gp.real / gm.real) / (2.0 * dx)
        bpp = b0 - gw * np.log((-gp.imag) / (-gm.imag)) / (2.0 * dx)
        kk_n = ((-g0.imag) / g0.real) / np.tan(0.5 * np.pi * bp)
        print(f"  alpha_mob={am:.0f}: beta0={b0:.4f}, beta_loss_min={bmin:.6f} (num={bpp:.6f}), "
              f"KK_mimic={kk_ex:.6f} (num={kk_n:.6f})")
        assert abs(bpp - bmin) < 2e-4
        assert abs(kk_n - kk_ex) / kk_ex < 2e-4

    # 1e. Voigt/Affine average of the transient-limit truncation (M_qq = a2 q^2) stays > 1/4
    u_g, wu_g = np.polynomial.legendre.leggauss(70)
    u_g = 0.5 * (4.5 + 16.0) * u_g + 0.5 * (4.5 - 16.0)
    wu_g = 0.5 * (4.5 + 16.0) * wu_g
    s_g = np.exp(u_g)
    wt_exp = wu_g * np.exp(u_g - s_g)
    wt_exp /= np.sum(wt_exp)
    for xb in [1.0, 10.0, 100.0, 1000.0]:
        gm = (1.0 / g_inv_fast(xb * np.exp(-dx) * s_g, gtable)) @ wt_exp
        gp = (1.0 / g_inv_fast(xb * np.exp(+dx) * s_g, gtable)) @ wt_exp
        bpp_v = 0.5 - (1.0 / 3.0) * np.log((-gp.imag) / (-gm.imag)) / (2.0 * dx)
        assert bpp_v > 0.25, f"Voigt transient truncation violated floor: {bpp_v}"
    print("Voigt/Affine exponential average of transient truncation (M_qq = a2 q^2) verified > 0.25 up to x_bar=1000.")

    # 1f. CRITICAL SCOPE BOUNDARY (Reviewer Point 1): Chen et al.'s FULL model Eq. (e37)
    #     at their published parameters (g1=1.71, g2=35.9, tau_off=0.0085 s) DOES drop below 0.25
    #     inside [0.015, 10] Hz because of the finite-tau_off crossover to the permanent regime!
    print("\nScope boundary — Chen et al. FULL model Eq. (e37) at published params (g1=1.71, g2=35.9, tau=0.0085 s):")
    g1_pub, g2_pub, tau_pub = 1.71, 35.9, 0.0085
    eps = 1e-4

    def bpp_e37(w, sigma, g1=g1_pub, g2=g2_pub, tau=tau_pub):
        def K37(ww):
            return g2 * (tau**-0.5) / chi_dimless_direct(ww * tau, sigma * (tau ** (1.0 / 3.0)) / g1)
        km, kp = K37(w * np.exp(-eps)), K37(w * np.exp(+eps))
        bp = np.log(kp.real / km.real) / (2.0 * eps)
        bpp = np.log((-kp.imag) / (-km.imag)) / (2.0 * eps)
        return bp, bpp

    bpp_at_2 = None
    bpp_at_10 = None
    print("  Local exponents at sigma = 7.2 Pa (Eq. e37 full vs Eq. e20 transient truncation):")
    for w in [0.015, 0.1, 1.0, 2.0, 5.0, 10.0, 57.45]:
        bp37, bpp37 = bpp_e37(w, 7.2)
        xm = 7.2 / (g1_pub * ((w * np.exp(-eps)) ** (1.0 / 3.0)))
        xp = 7.2 / (g1_pub * ((w * np.exp(+eps)) ** (1.0 / 3.0)))
        k20m = g2_pub * np.sqrt(w * np.exp(-eps)) / g_inv_general_exact(xm, 2.0)
        k20p = g2_pub * np.sqrt(w * np.exp(+eps)) / g_inv_general_exact(xp, 2.0)
        bpp20 = np.log((-k20p.imag) / (-k20m.imag)) / (2.0 * eps)
        print(f"    w={w:6.3f} Hz (W_bar={w*tau_pub:.4f}): full Eq.(e37) b'={bp37:+.4f}, b''={bpp37:+.4f} | trunc Eq.(e20) b''={bpp20:+.4f}")
        if abs(w - 2.0) < 1e-9:
            bpp_at_2 = bpp37
        if abs(w - 10.0) < 1e-9:
            bpp_at_10 = bpp37

    w_cross_72 = optimize.brentq(lambda w: bpp_e37(w, 7.2)[1] - 0.25, 0.01, 20.0)
    w_peak_72 = optimize.brentq(lambda w: bpp_e37(w, 7.2)[1], 1.0, 200.0)
    print(f"  At sigma=7.2 Pa: Eq.(e37) crosses beta''=0.25 at w={w_cross_72:.3f} Hz (inside [0.015, 10] Hz), "
          f"giving beta''(2 Hz)={bpp_at_2:.4f} and beta''(10 Hz)={bpp_at_10:.4f}; peaks (beta''=0) at w={w_peak_72:.2f} Hz.")
    assert 0.240 < bpp_at_2 < 0.250 and 0.150 < bpp_at_10 < 0.165
    assert 1.5 < w_cross_72 < 2.0

    print("  Crossing frequency where Eq.(e37) published drops below beta''=0.25 across all 8 prestresses:")
    for sig in [0.2, 1.2, 2.2, 3.2, 4.2, 5.2, 6.2, 7.2]:
        wc = optimize.brentq(lambda w: bpp_e37(w, sig)[1] - 0.25, 0.01, 50.0)
        wp = optimize.brentq(lambda w: bpp_e37(w, sig)[1], 1.0, 200.0)
        print(f"    sigma={sig:3.1f} Pa: beta''=0.25 at w={wc:5.3f} Hz, peak(beta''=0) at w={wp:5.2f} Hz")


def verify_theorem2(gtable):
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 2 — CATCH/SLIP PRESTRESS-EXPONENT CONSERVATION LAW")
    print("           (TRANSIENT-LIMIT TRUNCATION M_qq = a2(sigma) q^2)")
    print("=" * 78)
    u_g, wu_g = np.polynomial.legendre.leggauss(60)
    u_g = 0.5 * (4.5 + 16.0) * u_g + 0.5 * (4.5 - 16.0)
    wu_g = 0.5 * (4.5 + 16.0) * wu_g
    s_g = np.exp(u_g)
    wt_exp = wu_g * np.exp(u_g - s_g)
    wt_exp /= np.sum(wt_exp)

    def K_model(kind, w, s, lam):
        wt = w * (s ** (-lam))
        xb = s / (wt ** (1.0 / 3.0))
        pref = np.sqrt(wt)
        if kind == "Homogeneous":
            g = 1.0 / g_inv_fast(xb, gtable)
        elif kind == "Reuss-Exp":
            g = 1.0 / (g_inv_fast(xb * s_g, gtable) @ wt_exp)
        else:  # Bruggeman EMT D_eff = 1.3
            gm = 1.0 / g_inv_fast(xb * s_g, gtable)
            ge = 1.0 / ((1.0 / gm) @ wt_exp)
            c = 0.3
            for _ in range(30):
                den = gm + c * ge
                F = ((gm - ge) / den) @ wt_exp
                dF = (-1.3 * gm / (den * den)) @ wt_exp
                ge -= F / dF
            g = ge
        K = pref * g
        return K.real, -K.imag

    max_err = 0.0
    eps = 1e-4
    w0, s0 = 0.5, 3.0
    for kind in ["Homogeneous", "Reuss-Exp", "Bruggeman-EMT"]:
        for lam in [-1.5, -0.5, 0.0, 0.5, 1.5]:
            kp_wm, kpp_wm = K_model(kind, w0 * np.exp(-eps), s0, lam)
            kp_wp, kpp_wp = K_model(kind, w0 * np.exp(+eps), s0, lam)
            kp_sm, kpp_sm = K_model(kind, w0, s0 * np.exp(-eps), lam)
            kp_sp, kpp_sp = K_model(kind, w0, s0 * np.exp(+eps), lam)
            bp = np.log(kp_wp / kp_wm) / (2 * eps)
            bpp = np.log(kpp_wp / kpp_wm) / (2 * eps)
            nup = np.log(kp_sp / kp_sm) / (2 * eps)
            nupp = np.log(kpp_sp / kpp_sm) / (2 * eps)
            e1 = abs(nup - (1.5 - (3.0 + lam) * bp))
            e2 = abs(nupp - (1.5 - (3.0 + lam) * bpp))
            max_err = max(max_err, e1, e2)
    print(f"Verified nu = 3/2 - (3+lambda)*beta across Homogeneous, Reuss-Exp, Bruggeman-EMT "
          f"for lambda in [-1.5, +1.5]: max abs err = {max_err:.2e}")
    assert max_err < 1e-6


def verify_theorem3(gtable):
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREM 3 — RETARDATION SPECTRUM L(tau;F) & NON-AFFINE PHASE DIAGRAM")
    print("           (TRANSIENT-LIMIT TRUNCATION M_qq = a2 q^2)")
    print("=" * 78)

    # 3a. Exact single-filament retardation spectrum L(tau; x) Stieltjes check
    def check_L(x):
        def q_of_tau(tau):
            rhs = 1.0 / tau
            u = rhs ** (1.0 / 3.0) if x == 0 else min(rhs ** (1.0 / 3.0), np.sqrt(rhs / x))
            for _ in range(30):
                f = u**3 + x * u**2 - rhs
                df = 3.0 * u**2 + 2.0 * x * u
                step = f / df
                u -= step
                if abs(step) < 1e-14 * u:
                    break
            return np.sqrt(u)

        def L_tau(tau):
            q = q_of_tau(tau)
            return q / ((q * q + x) * (6.0 * q * q + 4.0 * x))

        lt_peak = -3.0 * np.log(max(x, 1e-2))
        pts_lt = sorted([lt_peak, 0.0])
        re_v = integrate.quad(lambda lt: L_tau(np.exp(lt)) / (1.0 + np.exp(2.0 * lt)),
                              min(-45.0, lt_peak - 20.0), 45.0, points=pts_lt, limit=400, epsabs=0, epsrel=1e-11)[0]
        im_v = integrate.quad(lambda lt: L_tau(np.exp(lt)) * np.exp(lt) / (1.0 + np.exp(2.0 * lt)),
                              min(-45.0, lt_peak - 20.0), 45.0, points=pts_lt, limit=400, epsabs=0, epsrel=1e-11)[0]
        ref = g_inv_general_exact(x, 2.0)
        rel_err = abs((re_v + 1j * im_v) - ref) / abs(ref)
        asym_ratio = L_tau(1e9) / ((1.0 / (4.0 * x**2.25)) * (1e9**-0.25))
        return rel_err, asym_ratio

    for xt in [0.1, 1.0, 10.0, 100.0]:
        re_e, ar = check_L(xt)
        print(f"  L(tau; x={xt:5.1f}): Stieltjes rel_err={re_e:.2e}, long-time tau^(-1/4) ratio={ar:.6f}")
        assert re_e < 1e-6 and abs(ar - 1.0) < 5e-3

    # 3b. Exact closed-form Gamma integral I(alpha) (Regime I) & analytic continuation J(alpha) (Regimes I & II)
    def I_exact(alpha):
        z = (1.0 - 2.0 * alpha) / 6.0
        mag = special.gamma(1.0 + alpha) * special.gamma(z) * special.gamma((5.0 - 4.0 * alpha) / 6.0) / (5.0 + 2.0 * alpha)
        return mag * np.exp(1j * 0.5 * np.pi * z)

    def J_exact(alpha):
        z = (1.0 - 2.0 * alpha) / 6.0
        gs = 0.5 * np.pi if abs(z) < 1e-10 else special.gamma(z) * np.sin(0.5 * np.pi * z)
        return special.gamma(1.0 + alpha) * special.gamma((5.0 - 4.0 * alpha) / 6.0) * gs / (5.0 + 2.0 * alpha)

    print("\nClosed-form Mellin-Gamma theorem I(alpha) (Regime I) and J(alpha) (Regimes I & II):")
    for alpha in [-0.5, -0.25, 0.0, 0.25]:
        ex = I_exact(alpha)
        f_re = lambda lu: np.exp(lu * (alpha + 1.0)) * g_inv_fast(np.exp(lu), gtable).real
        f_im = lambda lu: np.exp(lu * (alpha + 1.0)) * g_inv_fast(np.exp(lu), gtable).imag
        num = (integrate.quad(f_re, -28, 65, points=[-14.0, 0.0, 14.0], limit=300, epsabs=0, epsrel=1e-10)[0]
               + 1j * integrate.quad(f_im, -28, 65, points=[-14.0, 0.0, 14.0], limit=300, epsabs=0, epsrel=1e-10)[0])
        rel = abs(ex - num) / abs(ex)
        beta = (1.0 - 2.0 * alpha) / 6.0
        print(f"  Regime I  alpha={alpha:+5.2f} (beta={beta:.4f}, nu={1+alpha:.2f}): "
              f"I_ex={ex.real:.5f}+{ex.imag:.5f}i, phase={np.angle(num):.6f} vs pi*beta/2={0.5*np.pi*beta:.6f}, rel_err={rel:.2e}")
        assert rel < 1e-3

    I0_check = (2.0 * np.pi / 5.0) * np.exp(1j * np.pi / 12.0)
    assert abs(I_exact(0.0) - I0_check) < 1e-14
    assert abs(np.tan(np.pi / 12.0) - (2.0 - np.sqrt(3.0))) < 1e-15

    for alpha in [0.5, 0.655, 0.85, 1.05]:
        ex = J_exact(alpha)
        f_im = lambda lu: np.exp(lu * (alpha + 1.0)) * g_inv_fast(np.exp(lu), gtable).imag
        num = integrate.quad(f_im, -28, 65, points=[-14.0, 0.0, 14.0], limit=300, epsabs=0, epsrel=1e-10)[0]
        rel = abs(ex - num) / ex
        bpp_inf = (2.0 * alpha - 1.0) / 6.0
        print(f"  Regime II alpha={alpha:+5.3f} (beta''_inf={bpp_inf:.4f}, nu''={2-alpha:.3f}): "
              f"J_ex={ex:.5f} vs J_num={num:.5f}, rel_err={rel:.2e}")
        assert rel < 5e-3
    assert abs(J_exact(0.5) - np.pi**2 / 24.0) < 1e-14
    print(f"  Critical boundary alpha=1/2: J(1/2) = pi^2/24 = {J_exact(0.5):.10f} (exact!)")

    # 3c. Bruggeman EMT two-phase isostatic criticality: 1 - p0 = 1/D_eff
    D_eff = 2.0
    c = D_eff - 1.0
    g0 = 1.0 / g_inv_general_exact(0.0, 2.0)
    gt = 1.0 / g_inv_general_exact(1e4, 2.0)
    ge_exact = ((c - 1.0) * g0 + np.sqrt(((c - 1.0) * g0) ** 2 + 4.0 * c * gt * g0)) / (2.0 * c)
    ge_asym = np.sqrt(gt * g0 / c)
    res_brug = (1.0 / D_eff) * (gt - ge_exact) / (gt + c * ge_exact) + (1.0 - 1.0 / D_eff) * (g0 - ge_exact) / (g0 + c * ge_exact)
    print(f"  Bruggeman criticality (D_eff=2, p0=0.5): residual={abs(res_brug):.2e}, "
          f"phase(ge_exact)={np.angle(ge_exact.real - 1j*ge_exact.imag):.6f} vs pi/8={np.pi/8:.6f}, "
          f"|ge_exact/ge_asym|={abs(ge_exact/ge_asym):.6f}")
    assert abs(res_brug) < 1e-14 and abs(abs(ge_exact / ge_asym) - 1.0) < 1e-3


def verify_mulla_empirical(gtable):
    print("\n" + "=" * 78)
    print("SECTION 4: EMPIRICAL CONFRONTATION ON MULLA ET AL. (2019) (arXiv:2104.11868 FIG. 3)")
    print("=" * 78)

    rows = []
    with open(DATA_DIR / "mulla2019_fig3.csv", newline="") as f:
        for r in csv.DictReader(f):
            rows.append((float(r["sigma_Pa"]), float(r["freq_Hz"]),
                         float(r["K_prime_Pa"]), float(r["K_double_prime_Pa"])))
    assert len(rows) == 168

    # 4a. Test of Chen et al.'s PUBLISHED transition mobility form Eq. (e34) (Eq. e20 vs Eq. e37)
    #     plus dominant wavenumber r = q/q_c distribution in Im(chi_t)
    print("Published transition-mobility form Eq.(e34) effect at sigma=7.2 Pa (Eq. e20 vs Eq. e37):")
    print("  (Note: tests ONLY the published cusp form Eq.(e34), not arbitrary transition mobilities.)")
    g1_pub, g2_pub, tau_pub = 1.71, 35.9, 0.0085
    Xbar_72 = 7.2 * (tau_pub ** (1.0 / 3.0)) / g1_pub
    r_grid = np.geomspace(1e-4, 0.9999, 5000)
    F_grid = (r_grid**4) / ((1.0 - r_grid**3) ** 2)
    a_grid = 0.23 * (r_grid**2) + 0.38 * Xbar_72
    fa_grid = F_grid * a_grid
    for w in [0.015, 0.1, 1.0, 2.0, 10.0]:
        x = 7.2 / (g1_pub * (w ** (1.0 / 3.0)))
        K20 = g2_pub * np.sqrt(w) / g_inv_general_exact(x, 2.0)
        K37 = g2_pub * (tau_pub ** -0.5) / chi_dimless_direct(w * tau_pub, Xbar_72)
        dpp = ((-K37.imag) - (-K20.imag)) / (-K20.imag)
        Wb = w * tau_pub
        dens = r_grid * 0.11 * (F_grid / a_grid) * Wb / (fa_grid**2 + Wb**2)
        cdf = np.cumsum(0.5 * (dens[:-1] + dens[1:]) * np.diff(np.log(r_grid)))
        cdf /= cdf[-1]
        r50 = r_grid[1 + np.searchsorted(cdf, 0.50)]
        r90 = r_grid[1 + np.searchsorted(cdf, 0.90)]
        frac_gt_05 = 1.0 - cdf[np.searchsorted(r_grid[1:], 0.5)]
        print(f"  w={w:6.3f} Hz: K''(e20)={-K20.imag:6.2f}, K''(e37)={-K37.imag:6.2f}, diff={100*dpp:+6.2f}% | "
              f"Im(chi_t) r50={r50:.3f}, r90={r90:.3f}, frac(r>0.5)={100*frac_gt_05:5.2f}%")
        if w == 0.015:
            assert abs(dpp) < 0.02 and frac_gt_05 < 0.01

    # 4b. Experimental vs Chen published Eq.(e37) band-averaged slopes on [0.015, 1.0 Hz]
    D_trans = [r for r in rows if 0.014 <= r[1] <= 1.05]
    D_full = [r for r in rows if r[1] >= 0.014]
    D_raw = rows
    sigmas = sorted(list(set(r[0] for r in rows)))

    print("\nBand-averaged log-log slopes on [0.015, 1.0 Hz] (Mulla exp vs Chen published Eq. e37):")
    print(f"  {'sigma':>5s} | {'b\'_exp':>6s} {'b\'_Ch':>6s} | {'b\"_exp':>6s} {'b\"_Ch':>6s} | {'Db_exp':>7s} {'Db_Ch':>7s} | {'K\"/K\"_Ch(0.09Hz)':>16s} | {'K\"/K\"_Ch(0.023Hz)':>17s}")
    exp_bp_list, ch_bp_list, lnKp01_exp, lnKp01_ch = [], [], [], []
    for s in sigmas:
        pts = sorted([r for r in D_trans if r[0] == s], key=lambda t: t[1])
        ws = np.array([p[1] for p in pts])
        kps = np.array([p[2] for p in pts])
        kpps = np.array([p[3] for p in pts])
        Kch = g2_pub * (tau_pub ** -0.5) / chi_dimless_vec(ws * tau_pub, s * (tau_pub ** (1.0 / 3.0)) / g1_pub)
        lw = np.log(ws)
        ebp = np.polyfit(lw, np.log(kps), 1)[0]
        ebpp = np.polyfit(lw, np.log(kpps), 1)[0]
        tbp = np.polyfit(lw, np.log(Kch.real), 1)[0]
        tbpp = np.polyfit(lw, np.log(-Kch.imag), 1)[0]
        j01 = np.argmin(np.abs(ws - 0.1))
        j002 = np.argmin(np.abs(ws - 0.02))
        ratio01 = kpps[j01] / (-Kch[j01].imag)
        ratio002 = kpps[j002] / (-Kch[j002].imag)
        exp_bp_list.append(ebp)
        ch_bp_list.append(tbp)
        lnKp01_exp.append(np.log(kps[j01]))
        lnKp01_ch.append(np.log(Kch[j01].real))
        print(f"  {s:5.1f} | {ebp:6.3f} {tbp:6.3f} | {ebpp:6.3f} {tbpp:6.3f} | {ebpp-ebp:+7.3f} {tbpp-tbp:+7.3f} | {ratio01:16.3f} | {ratio002:17.3f}")
        if s >= 3.2:
            assert ebpp < 0.25, f"Expected experimental beta'' < 0.25 at sigma={s}"
            assert tbpp > 0.28, f"Expected Chen published [0.015, 1 Hz] band slope > 0.28 at sigma={s}"
        if s == 7.2:
            print(f"  At sigma=7.2 Pa: freq(j01)={ws[j01]:.4f} Hz, freq(j002)={ws[j002]:.4f} Hz, Db_Ch/Db_exp={(tbpp-tbp)/(ebpp-ebp):.2f}x")

    # 4c. Global multi-model fits on ALL 3 windows (Full 3-dec N=160, Transient N=104, Raw N=168)
    U_G, WU_G = np.polynomial.legendre.leggauss(56)
    U_G = 0.5 * (4.5 + 16.0) * U_G + 0.5 * (4.5 - 16.0)
    WU_G = 0.5 * (4.5 + 16.0) * WU_G
    S_G = np.exp(U_G)

    # Exact 3D isotropic orientation elliptic PDF quadrature
    t3, wt3 = np.polynomial.legendre.leggauss(56)
    lu3 = 0.5 * (np.log(0.5 - 1e-12) + 14.0) * t3 + 0.5 * (np.log(0.5 - 1e-12) - 14.0)
    wlu3 = 0.5 * (np.log(0.5 - 1e-12) + 14.0) * wt3
    u3 = np.exp(lu3)
    m3 = (1.0 - 2.0 * u3) / (1.0 + 2.0 * u3)
    w3_raw = wlu3 * u3 * (4.0 / np.pi) * special.ellipk(m3) / np.sqrt(1.0 + 2.0 * u3)
    w3_raw /= np.sum(w3_raw)
    U3D = u3 / np.sum(w3_raw * u3)
    W3D_u2 = w3_raw * (U3D**2); W3D_u2 /= np.sum(W3D_u2)
    W3D_p05 = w3_raw * np.sqrt(U3D); W3D_p05 /= np.sum(W3D_p05)
    U3D_p05 = U3D / np.sum(W3D_p05 * U3D)

    # Box U[0,2] and Half-Gaussian (both alpha=0, zero shape params)
    ub, wub = np.polynomial.legendre.leggauss(56)
    U_BOX, W_BOX = ub + 1.0, 0.5 * wub
    ug, wug = np.polynomial.legendre.leggauss(56)
    ug = 0.5 * (3.0 + 14.0) * ug + 0.5 * (3.0 - 14.0)
    wug = 0.5 * (3.0 + 14.0) * wug
    shg = np.exp(ug)
    W_HG = wug * shg * np.exp(-0.5 * shg**2); W_HG /= np.sum(W_HG)
    U_HG = shg / np.sum(W_HG * shg)

    def m_hom(W, S, g1, g2, tau):
        K = g2 * (tau**-0.5) / chi_dimless_vec(W * tau, S * (tau ** (1.0 / 3.0)) / g1)
        return K.real, -K.imag

    def m_reuss_dist(W, S, g1, g2, tau, un, wn):
        Wb = (W * tau)[:, None]
        Xb = (S * (tau ** (1.0 / 3.0)) / g1)[:, None] * un[None, :]
        K = g2 * (tau**-0.5) / (chi_dimless_vec(Wb, Xb) @ wn)
        return K.real, -K.imag

    def m_reuss_gamma(W, S, g1, g2, tau, alpha):
        wt = WU_G * np.exp((alpha + 1.0) * U_G - S_G - special.gammaln(alpha + 1.0))
        wt /= np.sum(wt)
        return m_reuss_dist(W, S, g1, g2, tau, S_G / (alpha + 1.0), wt)

    def m_voigt_3d(W, S, g1, g2, tau, with_buckled=False):
        Wb = (W * tau)[:, None]
        Xb = (S * (tau ** (1.0 / 3.0)) / g1)[:, None] * U3D[None, :]
        Kt = (g2 * (tau**-0.5) / chi_dimless_vec(Wb, Xb)) @ W3D_u2
        if with_buckled:
            K0 = g2 * (tau**-0.5) / chi_dimless_vec(W * tau, np.zeros_like(S))
            Kt = 0.5 * Kt + 0.5 * K0
        return Kt.real, -Kt.imag

    def m_voigt_gamma(W, S, g1, g2, tau, alpha):
        wt = WU_G * np.exp((alpha + 1.0) * U_G - S_G - special.gammaln(alpha + 1.0))
        wt /= np.sum(wt)
        Wb = (W * tau)[:, None]
        Xb = (S * (tau ** (1.0 / 3.0)) / g1)[:, None] * (S_G[None, :] / (alpha + 1.0))
        K = (g2 * (tau**-0.5) / chi_dimless_vec(Wb, Xb)) @ wt
        return K.real, -K.imag

    def fit_model(fn, p0, bounds=None):
        res = optimize.minimize(fn, p0, method="L-BFGS-B", bounds=bounds, options={"ftol": 1e-10, "maxiter": 200})
        return res.x

    p_hom_full = None
    p_rg_full = None
    for label, D in [("Full 3-dec [0.015-10 Hz] (N=160 pairs, 320 pts)", D_full),
                     ("Transient  [0.015-1.0 Hz] (N=104 pairs, 208 pts)", D_trans),
                     ("All Raw    [0.01-10 Hz]   (N=168 pairs, 336 pts)", D_raw)]:
        S = np.array([r[0] for r in D])
        W = np.array([r[1] for r in D])
        KP = np.array([r[2] for r in D])
        KPP = np.array([r[3] for r in D])
        N_meas = 2 * len(D)
        print(f"\n--- {label} ---")

        e_pub = rmsle_pair(*m_hom(W, S, 1.71, 35.9, 0.0085), KP, KPP)
        print(f"  Chen 2021 published Eq.(e37) (3p fixed):         K'={e_pub[0]:.4f}, K''={e_pub[1]:.4f}, tot={e_pub[2]:.4f}")

        p_h = fit_model(lambda p: rmsle_pair(*m_hom(W, S, np.exp(p[0]), np.exp(p[1]), np.exp(p[2])), KP, KPP)[2],
                        [np.log(2.4), np.log(55.0), np.log(0.04)],
                        bounds=[(-4, 4), (0, 6), (-12, 0)])
        e_h = rmsle_pair(*m_hom(W, S, *np.exp(p_h)), KP, KPP)
        print(f"  Chen 2021 Homog. joint refit Eq.(e37) (3p):      K'={e_h[0]:.4f}, K''={e_h[1]:.4f}, tot={e_h[2]:.4f} "
              f"[g1={np.exp(p_h[0]):.3f}, g2={np.exp(p_h[1]):.2f}, tau={np.exp(p_h[2]):.5f}]")

        if "Full" in label:
            p_hom_full = np.exp(p_h)
            p_v3 = fit_model(lambda p: rmsle_pair(*m_voigt_3d(W, S, np.exp(p[0]), np.exp(p[1]), np.exp(p[2]), False), KP, KPP)[2],
                             [np.log(4.0), np.log(55.0), np.log(0.05)], bounds=[(-4, 4), (0, 6), (-12, 0)])
            e_v3 = rmsle_pair(*m_voigt_3d(W, S, *np.exp(p_v3), False), KP, KPP)
            db_v3 = N_meas * np.log((e_v3[2] ** 2) / (e_h[2] ** 2))
            print(f"  3D Affine Voigt Eq.(e37) (tensed only, 3p):      K'={e_v3[0]:.4f}, K''={e_v3[1]:.4f}, tot={e_v3[2]:.4f} (dBIC vs Ch-refit={db_v3:+.1f})")
            assert db_v3 > 0.0

            p_v3b = fit_model(lambda p: rmsle_pair(*m_voigt_3d(W, S, np.exp(p[0]), np.exp(p[1]), np.exp(p[2]), True), KP, KPP)[2],
                              [np.log(3.0), np.log(65.0), np.log(0.07)], bounds=[(-4, 4), (0, 6), (-12, 0)])
            e_v3b = rmsle_pair(*m_voigt_3d(W, S, *np.exp(p_v3b), True), KP, KPP)
            db_v3b = N_meas * np.log((e_v3b[2] ** 2) / (e_h[2] ** 2))
            print(f"  3D Affine Voigt Eq.(e37) (50/50 buckled, 3p):    K'={e_v3b[0]:.4f}, K''={e_v3b[1]:.4f}, tot={e_v3b[2]:.4f} (dBIC vs Ch-refit={db_v3b:+.1f})")
            assert db_v3b > 0.0

            p_vg = fit_model(lambda p: rmsle_pair(*m_voigt_gamma(W, S, np.exp(p[0]), np.exp(p[1]), np.exp(p[2]), p[3]), KP, KPP)[2],
                             [np.log(2.5), np.log(55.0), np.log(0.05), 2.0], bounds=[(-4, 4), (0, 6), (-12, 0), (-0.5, 8.0)])
            e_vg = rmsle_pair(*m_voigt_gamma(W, S, np.exp(p_vg[0]), np.exp(p_vg[1]), np.exp(p_vg[2]), p_vg[3]), KP, KPP)
            db_vg = N_meas * np.log((e_vg[2] ** 2) / (e_h[2] ** 2)) + 1.0 * np.log(N_meas)
            print(f"  Affine Voigt-Gamma Eq.(e37) (4p, a={p_vg[3]:.2f}):        K'={e_vg[0]:.4f}, K''={e_vg[1]:.4f}, tot={e_vg[2]:.4f} (dBIC vs Ch-refit={db_vg:+.1f})")
            assert db_vg > 0.0

            for nm, un, wn in [("Non-Affine Reuss Box U[0,2] (a=0, 3p)", U_BOX, W_BOX),
                               ("Non-Affine Reuss Half-Gauss (a=0, 3p)", U_HG, W_HG),
                               ("Non-Affine Reuss 3D-Iso p=0.5 ansatz (3p)", U3D_p05, W3D_p05)]:
                pr = fit_model(lambda p: rmsle_pair(*m_reuss_dist(W, S, np.exp(p[0]), np.exp(p[1]), np.exp(p[2]), un, wn), KP, KPP)[2],
                               [np.log(0.8), np.log(33.0), np.log(0.04)], bounds=[(-4, 4), (0, 6), (-12, 0)])
                er = rmsle_pair(*m_reuss_dist(W, S, *np.exp(pr), un, wn), KP, KPP)
                dbic = N_meas * np.log((er[2] ** 2) / (e_h[2] ** 2))
                print(f"  {nm:48s} K'={er[0]:.4f}, K''={er[1]:.4f}, tot={er[2]:.4f} (dBIC vs Ch-refit={dbic:+.1f})")
                if "3D-Iso" in nm:
                    assert er[2] < 0.140 and dbic < -300.0

        # Reuss Exponential (alpha=0, 3p)
        p_r0 = fit_model(lambda p: rmsle_pair(*m_reuss_gamma(W, S, np.exp(p[0]), np.exp(p[1]), np.exp(p[2]), 0.0), KP, KPP)[2],
                         [np.log(0.35), np.log(25.0), np.log(0.04)], bounds=[(-4, 4), (0, 6), (-12, 0)])
        e_r0 = rmsle_pair(*m_reuss_gamma(W, S, *np.exp(p_r0), 0.0), KP, KPP)
        db_r0 = N_meas * np.log((e_r0[2] ** 2) / (e_h[2] ** 2))
        print(f"  Non-Affine Reuss Exp (a=0, 3p):                  K'={e_r0[0]:.4f}, K''={e_r0[1]:.4f}, tot={e_r0[2]:.4f} "
              f"[g1={np.exp(p_r0[0]):.3f}, g2={np.exp(p_r0[1]):.2f}, tau={np.exp(p_r0[2]):.5f}] (dBIC vs Ch-refit={db_r0:+.1f})")

        # Reuss Gamma (4p)
        p_rg = fit_model(lambda p: rmsle_pair(*m_reuss_gamma(W, S, np.exp(p[0]), np.exp(p[1]), np.exp(p[2]), p[3]), KP, KPP)[2],
                         [np.log(0.75), np.log(33.0), np.log(0.035), 0.65], bounds=[(-4, 4), (0, 6), (-12, 0), (-0.8, 5.0)])
        e_rg = rmsle_pair(*m_reuss_gamma(W, S, np.exp(p_rg[0]), np.exp(p_rg[1]), np.exp(p_rg[2]), p_rg[3]), KP, KPP)
        if "Full" in label:
            p_rg_full = (np.exp(p_rg[0]), np.exp(p_rg[1]), np.exp(p_rg[2]), p_rg[3])
        mse_ratio_pub = (e_pub[2] ** 2) / (e_rg[2] ** 2)
        mse_ratio_ref = (e_h[2] ** 2) / (e_rg[2] ** 2)
        dbic_pub = N_meas * np.log((e_rg[2] ** 2) / (e_pub[2] ** 2)) + 1.0 * np.log(N_meas)
        dbic_ref = N_meas * np.log((e_rg[2] ** 2) / (e_h[2] ** 2)) + 1.0 * np.log(N_meas)
        print(f"  Non-Affine Reuss Gamma (4p):                     K'={e_rg[0]:.4f}, K''={e_rg[1]:.4f}, tot={e_rg[2]:.4f} "
              f"[g1={np.exp(p_rg[0]):.3f}, g2={np.exp(p_rg[1]):.2f}, tau={np.exp(p_rg[2]):.5f}, a={p_rg[3]:.3f}]")
        print(f"    -> MSE reduction: {mse_ratio_pub:.2f}x vs Chen-pub (dBIC={dbic_pub:+.1f}), "
              f"{mse_ratio_ref:.2f}x vs Chen-refit (dBIC={dbic_ref:+.1f})")
        assert e_rg[2] < e_h[2] * 0.75 and e_rg[1] < e_h[1] * 0.80

    # Local beta'' of Chen JOINT REFIT at sigma=7.2 Pa (illustrating Reviewer Point 1 mechanism)
    g1_ref, g2_ref, tau_ref = p_hom_full
    eps = 1e-4
    print(f"\nChen joint refit Eq.(e37) local slopes at sigma=7.2 Pa (g1={g1_ref:.3f}, g2={g2_ref:.2f}, tau={tau_ref:.5f}):")
    for w in [0.015, 0.1, 0.5, 1.0, 2.0, 10.0]:
        km = g2_ref * (tau_ref**-0.5) / chi_dimless_direct(w * np.exp(-eps) * tau_ref, 7.2 * (tau_ref**(1.0/3.0)) / g1_ref)
        kp = g2_ref * (tau_ref**-0.5) / chi_dimless_direct(w * np.exp(+eps) * tau_ref, 7.2 * (tau_ref**(1.0/3.0)) / g1_ref)
        bp = np.log(kp.real / km.real) / (2.0 * eps)
        bpp = np.log((-kp.imag) / (-km.imag)) / (2.0 * eps)
        print(f"  w={w:6.3f} Hz: b'={bp:+.4f}, b''={bpp:+.4f}")

    # 4d. Bruggeman EMT (Exponential alpha=0, 3p) on Transient window [0.015-1.0 Hz]
    S_t = np.array([r[0] for r in D_trans])
    W_t = np.array([r[1] for r in D_trans])
    KP_t = np.array([r[2] for r in D_trans])
    KPP_t = np.array([r[3] for r in D_trans])
    wt_exp = WU_G * np.exp(U_G - S_G); wt_exp /= np.sum(wt_exp)

    def m_brug_exp(g1, g2, D_eff):
        xmat = (S_t / (g1 * (W_t ** (1.0 / 3.0))))[:, None] * S_G[None, :]
        gmat = 1.0 / g_inv_fast(xmat, gtable)
        ge = 1.0 / ((1.0 / gmat) @ wt_exp)
        c = D_eff - 1.0
        for _ in range(25):
            den = gmat + c * ge[:, None]
            F = ((gmat - ge[:, None]) / den) @ wt_exp
            dF = (-D_eff * gmat / (den * den)) @ wt_exp
            step = F / dF
            ge -= step
            if np.max(np.abs(step / ge)) < 1e-10:
                break
        K = g2 * np.sqrt(W_t) * ge
        return K.real, -K.imag

    p_b = fit_model(lambda p: rmsle_pair(*m_brug_exp(np.exp(p[0]), np.exp(p[1]), 1.0 + np.exp(p[2])), KP_t, KPP_t)[2],
                    [np.log(0.32), np.log(20.0), np.log(0.06)], bounds=[(-4, 4), (0, 6), (-8, 2)])
    g1b, g2b, Db = np.exp(p_b[0]), np.exp(p_b[1]), 1.0 + np.exp(p_b[2])
    e_b = rmsle_pair(*m_brug_exp(g1b, g2b, Db), KP_t, KPP_t)
    print(f"\n  Bruggeman EMT Exponential (Transient 3p): g1={g1b:.3f}, g2={g2b:.2f}, D_eff={Db:.4f} -> "
          f"K'={e_b[0]:.4f}, K''={e_b[1]:.4f}, tot={e_b[2]:.4f}")
    assert Db < 1.15 and e_b[2] < 0.125

    # 4e. STIFFNESS-EXPONENT HINGE SLOPE (Reviewer Point 2):
    #     (i) Data-pinned comparison on Mulla et al. (2019) reconstituted ACTN4-actin (zero hand-chosen x),
    #     (ii) Full sensitivity sweep over x = sigma/sigma_c in [1, 200] & matched beta' showing why
    #          living-cell hinge match is REMOVED (slope varies ~0.11 to ~0.01 across x in [1, 200]).
    tau0_KF = 5.5e-13
    hinge_KF = 1.0 / np.log(1.0 / tau0_KF)
    rg_bp_list, lnKp01_rg = [], []
    g1_rg, g2_rg, tau_rg, a_rg = p_rg_full
    for s in sigmas:
        pts = sorted([r for r in D_trans if r[0] == s], key=lambda t: t[1])
        ws = np.array([p[1] for p in pts])
        j01 = np.argmin(np.abs(ws - 0.1))
        kp_r, _ = m_reuss_gamma(ws, np.full_like(ws, s), g1_rg, g2_rg, tau_rg, a_rg)
        rg_bp_list.append(np.polyfit(np.log(ws), np.log(kp_r), 1)[0])
        lnKp01_rg.append(np.log(kp_r[j01]))

    hinge_mulla = -np.polyfit(lnKp01_exp, exp_bp_list, 1)[0]
    hinge_ch_mulla = -np.polyfit(lnKp01_ch, ch_bp_list, 1)[0]
    hinge_rg_mulla = -np.polyfit(lnKp01_rg, rg_bp_list, 1)[0]

    print("\nStiffness-exponent hinge slope -d(beta')/d(ln K') (Reviewer Point 2 — NO hand-chosen living-cell x):")
    print(f"  [Reference only] Kollmannsberger-Fabry living-cell hinge (tau_0=5.5e-13 s): {hinge_KF:.5f}")
    print(f"  [Data-pinned] Mulla (2019) ACTN4-actin [0.015,1 Hz] beta' vs ln K'(0.089 Hz):")
    print(f"    Experiment:                         {hinge_mulla:.5f}")
    print(f"    Chen published Eq.(e37):            {hinge_ch_mulla:.5f}")
    print(f"    Reuss-Gamma global fit (a={a_rg:.3f}):  {hinge_rg_mulla:.5f}")

    def local_hinge(alpha, x_ref):
        dx = 0.01
        xs_loc = x_ref * np.exp(np.array([-2 * dx, -dx, 0.0, dx, 2 * dx]))
        if alpha is None:
            gps = np.array([(1.0 / g_inv_general_exact(xv, 2.0)).real for xv in xs_loc])
        else:
            wt = WU_G * np.exp((alpha + 1.0) * U_G - S_G - special.gammaln(alpha + 1.0))
            wt /= np.sum(wt)
            gps = np.array([(1.0 / (g_inv_fast(xv * S_G / (alpha + 1.0), gtable) @ wt)).real for xv in xs_loc])
        lg = np.log(gps)
        nu_m, nu_0, nu_p = (lg[2] - lg[0]) / (2 * dx), (lg[3] - lg[1]) / (2 * dx), (lg[4] - lg[2]) / (2 * dx)
        bp_m, bp_0, bp_p = 0.5 - nu_m / 3.0, 0.5 - nu_0 / 3.0, 0.5 - nu_p / 3.0
        sl = -((bp_p - bp_m) / (2 * dx)) / nu_0
        return bp_0, nu_0, sl

    print("\n  Sensitivity sweep of -d(beta')/d(ln K') over x = sigma/sigma_c in [1, 200] (transient truncation):")
    xs_sweep = [1.0, 2.0, 5.0, 10.0, 15.0, 23.4, 50.0, 100.0, 200.0]
    print(f"    {'x':>6s} | {'Homog (b\' / slope)':>20s} | {'a=0.65 (b\' / slope)':>20s} | {'a=0.25 (b\' / slope)':>20s} | {'a=0.00 (b\' / slope)':>20s}")
    slopes_a0, slopes_a025 = [], []
    for xv in xs_sweep:
        bh, _, sh = local_hinge(None, xv)
        b65, _, s65 = local_hinge(0.65, xv)
        b25, _, s25 = local_hinge(0.25, xv)
        b00, _, s00 = local_hinge(0.0, xv)
        slopes_a0.append(s00)
        slopes_a025.append(s25)
        print(f"    {xv:6.1f} | {bh:.3f} / {sh:.5f}      | {b65:.3f} / {s65:.5f}      | {b25:.3f} / {s25:.5f}      | {b00:.3f} / {s00:.5f}")
    # Assert wide ~10x sensitivity confirming x cannot predict the living-cell hinge without independent fixing
    assert slopes_a0[0] > 0.105 and slopes_a0[-1] < 0.012
    assert slopes_a025[0] > 0.110 and slopes_a025[-1] < 0.015

    print("\n  Local -d(beta')/d(ln K') at matched beta' (showing strong dependence on both beta' and alpha):")
    for bt in [0.15, 0.20, 0.25]:
        row_s = []
        for alpha, nm in [(None, "Homog"), (0.65, "a=0.65"), (0.25, "a=0.25"), (0.0, "a=0.00")]:
            b_inf = 0.0 if alpha is None else max(0.0, (1.0 - 2.0 * alpha) / 6.0)
            if bt <= b_inf + 1e-4:
                row_s.append(f"{nm}: unreachable")
            else:
                lx_s = optimize.brentq(lambda lx: local_hinge(alpha, np.exp(lx))[0] - bt, -5.0, 10.0)
                _, _, sl_s = local_hinge(alpha, np.exp(lx_s))
                row_s.append(f"{nm}: {sl_s:.5f} (x={np.exp(lx_s):.2f})")
        print(f"    beta'={bt:.2f} -> " + " | ".join(row_s))


def verify_multi_mechanism_and_cells(gtable):
    print("\n" + "=" * 78)
    print("SECTION 5: MULTI-MECHANISM DIAGNOSTICS, PEAK-VS-TROUGH (PMC11739877),")
    print("           AND RIGATO ET AL. (2017) DOUBLE-POWER-LAW TERM SPLIT & DEGENERACY")
    print("=" * 78)

    # 5a. SGR (Sollich 1998) exact check at x=1.20
    def sgr_G(w, x=1.20):
        s0 = max(0.0, -np.log(max(w, 1e-30)))
        smax = s0 + 40.0 / (x - 1.0)
        pts = [s0] if s0 > 0 else None
        Gp = integrate.quad(lambda s: (x - 1) * ((w * np.exp(s)) ** 2 / (1 + (w * np.exp(s)) ** 2)) * np.exp(-(x - 1) * s),
                            0, smax, points=pts, limit=250, epsrel=1e-11)[0]
        Gpp = integrate.quad(lambda s: (x - 1) * ((w * np.exp(s)) / (1 + (w * np.exp(s)) ** 2)) * np.exp(-(x - 1) * s),
                             0, smax, points=pts, limit=250, epsrel=1e-11)[0]
        return Gp, Gpp

    gp_lo, gpp_lo = sgr_G(1e-4, 1.20)
    gp_lo2, gpp_lo2 = sgr_G(2e-4, 1.20)
    bp_sgr = np.log(gp_lo2 / gp_lo) / np.log(2.0)
    bpp_sgr = np.log(gpp_lo2 / gpp_lo) / np.log(2.0)
    gp_hi, gpp_hi = sgr_G(1e2, 1.20)
    gp_hi2, gpp_hi2 = sgr_G(2e2, 1.20)
    bpp_sgr_hi = np.log(gpp_hi2 / gpp_hi) / np.log(2.0)
    print(f"SGR (x=1.20): low-w b'={bp_sgr:.4f}, b''={bpp_sgr:.4f} (Db={bpp_sgr-bp_sgr:+.4f}), "
          f"high-w b''={bpp_sgr_hi:+.4f} (unphysical w^-1 decay)")
    assert abs(bp_sgr - 0.20) < 1e-3 and abs(bpp_sgr - 0.20) < 1e-3 and bpp_sgr_hi < -0.99

    # 5b. Active SGR (Mendozza-Muller-Sollich 2026, arXiv:2609.23168) fluidization crossover
    x_asgr, v0 = 1.20, 1e-2
    tau_ad = np.sqrt((x_asgr / v0**2) * np.log(2.0 * x_asgr / v0**2))
    print(f"Active SGR (x=1.20, v0/Gamma0=1e-2): adiabatic fluidization tau*={tau_ad:.2f}, w*/Gamma0={2*np.pi/tau_ad:.4e}")

    # 5c. GWLC (Kroy & Glaser 2007, arXiv:0705.0490) slip prestress test
    def gwlc_long(w, E_s, f_r, fT=0.1, sgn=-1.0, l=100, N=3000):
        n = np.arange(1, N + 1, dtype=float)
        r = n / float(l)
        r2 = r * r
        tau_n = 1.0 / (r2 * r2 + r2 * f_r)
        Ee = max(E_s + sgn * f_r / fT, 0.0)
        log_wt = np.log(0.5 * w * tau_n) + np.where(n < l, Ee * (l / n - 1.0), 0.0)
        inv_r2f = 1.0 / ((r2 + f_r) ** 2)
        c_re = np.where(log_wt > 300.0, 0.0, 1.0 / (1.0 + np.exp(2.0 * np.minimum(log_wt, 300.0))))
        c_im = np.where(np.abs(log_wt) > 300.0, 0.0, 0.5 / np.cosh(np.clip(log_wt, -300.0, 300.0)))
        chi_re = np.sum(inv_r2f * c_re) / float(l)
        chi_im = np.sum(inv_r2f * c_im) / float(l)
        n2 = chi_re * chi_re + chi_im * chi_im
        return chi_re / n2, chi_im / n2

    w_g = 1e-3
    gp_g0, _ = gwlc_long(w_g, 25.0, 0.0, 0.1, -1.0)
    gp_g22, _ = gwlc_long(w_g, 25.0, 2.2, 0.1, -1.0)
    gp_g26, _ = gwlc_long(w_g, 25.0, 2.6, 0.1, -1.0)
    _, gpp0_a = gwlc_long(w_g / 1.05, 25.0, 0.0, 0.1, -1.0)
    _, gpp0_b = gwlc_long(w_g * 1.05, 25.0, 0.0, 0.1, -1.0)
    _, gpp26_a = gwlc_long(w_g / 1.05, 25.0, 2.6, 0.1, -1.0)
    _, gpp26_b = gwlc_long(w_g * 1.05, 25.0, 2.6, 0.1, -1.0)
    bpp_g0 = np.log(gpp0_b / gpp0_a) / (2 * np.log(1.05))
    bpp_g26 = np.log(gpp26_b / gpp26_a) / (2 * np.log(1.05))
    print(f"GWLC slip (E=25, fT=0.1fL): G'(f=0)={gp_g0:.3f} -> peak G'(2.2)={gp_g22:.3f} -> softens G'(2.6)={gp_g26:.3f}; "
          f"beta'' jumps {bpp_g0:.4f} -> {bpp_g26:.4f}")
    assert gp_g22 > gp_g26 and bpp_g26 > 0.45

    # 5d. Converged Peak-vs-Trough Threshold Pi_c(alpha, X_bar) = (eta_cyto * omega_pk / G_p)_c
    #     using exact permanent plateau G_p(X_bar) = 1/chi_p(X_bar) and ngrid=2000
    print("\nPeak-vs-Trough Critical Viscous-Dissociation Number Pi_c = (eta_cyto * omega_pk / G_p)_c (ngrid=2000, exact G_p):")
    W_sc = np.geomspace(1e-3, 1e3, 2000)
    U_G, WU_G = np.polynomial.legendre.leggauss(56)
    U_G = 0.5 * (4.5 + 16.0) * U_G + 0.5 * (4.5 - 16.0)
    WU_G = 0.5 * (4.5 + 16.0) * WU_G
    S_G = np.exp(U_G)

    pi_hom = {}
    for Xb in [0.0, 0.5, 1.0, 2.0, 5.0]:
        Kh = 1.0 / chi_dimless_direct(W_sc, np.full_like(W_sc, Xb))
        Kpph = -Kh.imag
        Gph = 1.0 / _chi_p_dimless(Xb)
        wpk = W_sc[np.argmax(Kpph)]
        Dc = float(np.max(-np.gradient(Kpph, W_sc)))
        Pic = Dc * wpk / Gph
        pi_hom[Xb] = (wpk, Pic)
        print(f"  Homogeneous X_bar={Xb:3.1f}: w_pk*tau={wpk:.4f}, Gp_hat={Gph:6.2f}, D_c={Dc:.5f}, Pi_c={Pic:.5f}")
    assert pi_hom[0.5][0] < pi_hom[0.0][0] and pi_hom[5.0][0] > pi_hom[0.5][0]
    assert pi_hom[0.0][1] / pi_hom[5.0][1] > 4.0
    print(f"  Homogeneous Pi_c reduction (X_bar=0 -> 5): {pi_hom[0.0][1] / pi_hom[5.0][1]:.2f}x")

    for alpha_v in [0.0, 0.65]:
        wt = WU_G * np.exp((alpha_v + 1.0) * U_G - S_G - special.gammaln(alpha_v + 1.0))
        wt /= np.sum(wt)
        pi_r = {}
        for Xb in [0.0, 5.0]:
            Wb = W_sc[:, None]
            Xvec = Xb * S_G / (alpha_v + 1.0)
            Xmat = Xvec[None, :] * np.ones((len(W_sc), 1))
            Kh = 1.0 / (chi_dimless_vec(Wb, Xmat) @ wt)
            Kpph = -Kh.imag
            Gph = 1.0 / float(_chi_p_dimless(Xvec) @ wt)
            wpk = W_sc[np.argmax(Kpph)]
            Dc = float(np.max(-np.gradient(Kpph, W_sc)))
            Pic = Dc * wpk / Gph
            pi_r[Xb] = Pic
            print(f"  Reuss-Gamma a={alpha_v:4.2f}, X_bar={Xb:3.1f}: w_pk*tau={wpk:.4f}, Gp_hat={Gph:6.2f}, D_c={Dc:.5f}, Pi_c={Pic:.5f}")
        print(f"  Reuss-Gamma a={alpha_v:4.2f} Pi_c reduction (X_bar=0 -> 5): {pi_r[0.0] / pi_r[5.0]:.2f}x")

    # 5e. Rigato et al. (2017) Table 1 — Phenomenological Two-Term Split of Fitted Double Power Law
    #     G*(f) = A(i*f/f0)^alpha + B(i*f/f0)^beta (f0 = 1 kHz) — NOT resolved microscopic mechanisms!
    print("\nRigato et al. (2017, PMC5540170 Table 1) Phenomenological Double-Power-Law Two-Term Split (f0 = 1 kHz):")
    print("  (Quantifies low-f term A(if/f0)^alpha vs high-f term B(if/f0)^beta ONLY — does NOT separate SGR vs crosslinked bending.)")
    print(f"  {'Condition':17s} | {'ft_calc':>7s} {'ft_pub':>6s} | {'f_cross':>8s} | {'x_SGR':>5s} {'a_tens':>6s} | "
          f"{'Low-f term share of |G*| @ 1/100/1k/10k/100kHz':>48s} | {'Low-f G\" share @ 1/1k/100kHz':>28s}")
    with open(DATA_DIR / "rigato2017_table1.csv", newline="") as f:
        rig_rows = list(csv.DictReader(f))
    assert len(rig_rows) == 7
    f0 = 1000.0
    for r in rig_rows:
        nm = r["cell_condition"]
        A, a = float(r["A_kPa"]), float(r["alpha"])
        B, b = float(r["B_kPa"]), float(r["beta"])
        ft_pub = float(r["ft_pub_kHz"])
        ft_calc = (A / B) ** (1.0 / (b - a))
        if ft_pub >= 1.0:
            assert abs(ft_calc - ft_pub) / ft_pub < 0.03, f"ft mismatch for {nm}: {ft_calc} vs {ft_pub}"
        else:
            assert abs(np.log10(ft_calc) - np.log10(ft_pub)) < 0.1

        def gpp_minus_gp(lf):
            G = A * (1j * (10.0**lf) / f0) ** a + B * (1j * (10.0**lf) / f0) ** b
            return G.imag - G.real

        fc_str = "none"
        if gpp_minus_gp(-1.0) < 0.0 and gpp_minus_gp(5.5) > 0.0:
            fc_str = f"{10.0**optimize.brentq(gpp_minus_gp, -1.0, 5.5) / 1e3:6.2f}k"

        x_sgr_eq = 1.0 + a
        a_tens_eq = 0.5 * (1.0 - 6.0 * a)
        assert -1.0 < a_tens_eq < 0.5

        m_fracs, d_fracs = [], []
        for freq in [1.0, 100.0, 1e3, 1e4, 1e5]:
            G_lo = A * (1j * freq / f0) ** a
            G_hi = B * (1j * freq / f0) ** b
            m_fracs.append(f"{100.0 * abs(G_lo) / (abs(G_lo) + abs(G_hi)):5.1f}%")
            if freq in (1.0, 1e3, 1e5):
                d_fracs.append(f"{100.0 * G_lo.imag / (G_lo.imag + G_hi.imag):5.1f}%")
        print(f"  {nm:17s} | {ft_calc:7.3f} {ft_pub:6.3f} | {fc_str:>8s} | {x_sgr_eq:5.2f} {a_tens_eq:+6.2f} | "
              f"{' / '.join(m_fracs):>48s} | {' / '.join(d_fracs):>28s}")

    # 5e-ii. Explicit Degeneracy Demonstration (Reviewer Point 3):
    #        Both passive SGR and Regime-I Non-Affine Transient Network match Rigato's 3T3 low-f term
    #        A*(i*f/f0)^0.21 over [1 Hz, 1 kHz] to < 0.15% complex relative error!
    freqs_deg = np.geomspace(1.0, 1000.0, 13)
    G_low_3T3 = 3.48 * (1j * freqs_deg / 1000.0) ** 0.21
    G_sgr_raw = np.array([complex(*sgr_G(f / 1e8, 1.21)) for f in freqs_deg])
    G_sgr_sc = (abs(G_low_3T3[6]) / abs(G_sgr_raw[6])) * G_sgr_raw
    err_sgr_deg = float(np.max(np.abs(G_sgr_sc - G_low_3T3) / np.abs(G_low_3T3)))

    a_t = 0.5 * (1.0 - 6.0 * 0.21)  # -0.13
    a1 = a_t + 1.0
    G_na_raw = []
    for f in freqs_deg:
        xb = 1e5 * (f / 1000.0) ** (-1.0 / 3.0)
        sc = xb / a1
        lumax = np.log(sc * 40.0)
        re_v = integrate.quad(
            lambda lu: 0.0 if np.exp(lu) / sc > 700 else np.exp(lu) * ((np.exp(lu) / sc) ** a_t) * np.exp(-np.exp(lu) / sc - special.gammaln(a1)) / sc * g_inv_fast(np.exp(lu), gtable).real,
            -20.0, lumax, points=[0.0, np.log(sc)], limit=300, epsrel=1e-10
        )[0]
        im_v = integrate.quad(
            lambda lu: 0.0 if np.exp(lu) / sc > 700 else np.exp(lu) * ((np.exp(lu) / sc) ** a_t) * np.exp(-np.exp(lu) / sc - special.gammaln(a1)) / sc * g_inv_fast(np.exp(lu), gtable).imag,
            -20.0, lumax, points=[0.0, np.log(sc)], limit=300, epsrel=1e-10
        )[0]
        K = np.sqrt(f) / (re_v + 1j * im_v)
        G_na_raw.append(K.real - 1j * K.imag)
    G_na_raw = np.array(G_na_raw)
    G_na_sc = (abs(G_low_3T3[6]) / abs(G_na_raw[6])) * G_na_raw
    err_na_deg = float(np.max(np.abs(G_na_sc - G_low_3T3) / np.abs(G_low_3T3)))
    print("\nLinear-rheology degeneracy proof on Rigato 3T3 low-f term A*(i*f/f0)^0.21 over [1 Hz, 1 kHz]:")
    print(f"  Passive SGR (x=1.21, Gamma0=1e8 Hz):                       max complex rel err = {100*err_sgr_deg:.4f}%")
    print(f"  Regime-I Non-Affine Reuss-Gamma (a_tens=-0.13, x_1k=1e5):  max complex rel err = {100*err_na_deg:.4f}%")
    assert err_sgr_deg < 1e-3 and err_na_deg < 2e-3

    # 5f. Moeendarbary et al. (2013, PMC3925878) Poroelastic Timescales
    print("\nMoeendarbary et al. (2013, PMC3925878) Poroelastic Timescale & Frequency Bounds:")
    for lbl, R, d, Dp in [("HeLa AFM (R=2.5um, d=1um, Dp=41)", 2.5, 1.0, 41.0),
                          ("MDCK AFM (R=2.5um, d=1um, Dp=61)", 2.5, 1.0, 61.0),
                          ("Rigato HS-AFM (R=0.5um, d=0.3um, Dp=41)", 0.5, 0.3, 41.0),
                          ("Whole-cell thickness (h=5um, Dp=41)", 5.0, 5.0, 41.0)]:
        tp = (R * d) / Dp
        fp = 1.0 / (2.0 * np.pi * tp)
        print(f"  {lbl:42s}: tau_p={tp:.4f} s, f_p={fp:6.2f} Hz")


def main():
    t0 = time.perf_counter()
    gtable = build_ginv_table()
    verify_theorem1(gtable)
    verify_theorem2(gtable)
    verify_theorem3(gtable)
    verify_mulla_empirical(gtable)
    verify_multi_mechanism_and_cells(gtable)
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS AND ASSERTIONS PASSED IN {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
