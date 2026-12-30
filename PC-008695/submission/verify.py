#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-008695 (PC-8695):
"Quantum roughness of a gated Wigner crystal-liquid interface"

Self-contained Python 3 script using stdlib, numpy, and scipy only (no network).
Verifies every mathematical identity, published benchmark, quantitative single-gate
phase-diagram table, RG flow turnaround, and non-perturbative Monte Carlo check
reported in SOLUTION.md.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import math
import time
import numpy as np
from scipy import special, integrate, optimize
from scipy.interpolate import CubicSpline

t_start = time.time()


# ==============================================================================
# SECTION 1: Exact Static Single-Gate Electrostatic Kernel & Goldstone Theorem
# ==============================================================================
def verify_section_1():
    print("=" * 78)
    print("SECTION 1: Exact Static Single-Gate Electrostatics & Goldstone Cancellation")
    print("=" * 78)
    gamma_E = float(np.euler_gamma)
    d = 1.0

    def I_exact(q, d_val=1.0):
        q = np.abs(q)
        return 2.0 * (np.log(q * d_val) + gamma_E + special.k0(2.0 * q * d_val))

    def J_exact(q, W, d_val=1.0):
        q = np.abs(q)
        R = np.sqrt(W**2 + 4.0 * d_val**2)
        return 2.0 * (np.log(R / W) - special.k0(q * W) + special.k0(q * R))

    # 1a. Verify I(q) = 2 * int_0^inf dr [1 - cos(q r)] * (1/r - 1/sqrt(r^2 + 4 d^2))
    # Split into [0, r0] (smooth quad) + [r0, inf] (oscillatory weighted quad)
    max_err_I = 0.0
    for q in [0.05, 0.2, 0.8, 2.0, 5.0]:
        def f_I(r):
            return 2.0 * (1.0 - np.cos(q * r)) * (1.0 / r - 1.0 / np.sqrt(r**2 + 4.0 * d**2))
        val1, _ = integrate.quad(f_I, 0.0, 20.0, epsabs=1e-12, epsrel=1e-12, limit=200)
        # Tail: int_20^inf 2 (1/r - 1/sqrt(r^2+4)) dr - int_20^inf 2 cos(q r) (1/r - 1/sqrt(r^2+4)) dr
        r0 = 20.0
        tail_nonosc = 2.0 * np.log((r0 + np.sqrt(r0**2 + 4.0 * d**2)) / (2.0 * r0))
        tail_osc, _ = integrate.quad(lambda r: 2.0 * (1.0 / r - 1.0 / np.sqrt(r**2 + 4.0 * d**2)),
                                     r0, np.inf, weight='cos', wvar=q, epsabs=1e-12, limit=200)
        num_val = val1 + tail_nonosc - tail_osc
        ex_val = I_exact(q, d)
        err = abs(num_val - ex_val)
        max_err_I = max(max_err_I, err)
        assert err < 1e-9, f"I(q) mismatch at q={q}: {err}"
    print(f"  [PASS] I(q) = 2[ln(|q|d) + gamma_E + K_0(2|q|d)] max error = {max_err_I:.2e}")

    # 1b. Verify small-q expansion I(q) = 2 (qd)^2 [ln(1/qd) + 1 - gamma_E]
    q_s = 1e-4
    I_s = I_exact(q_s, d)
    I_asym = 2.0 * (q_s * d)**2 * (np.log(1.0 / (q_s * d)) + 1.0 - gamma_E)
    rel_err_I = abs(I_s - I_asym) / I_s
    assert rel_err_I < 1e-7, f"Small-q I(q) mismatch: {rel_err_I}"
    print(f"  [PASS] Small-q I(q) expansion relative error at qd=1e-4: {rel_err_I:.2e}")

    # 1c. Verify J(q; W, d) and EXACT Goldstone cancellation for equilibrium stripe width W_0!
    # Orthonormal modes h_s = (h_1+h_2)/sqrt(2), h_a = (h_2-h_1)/sqrt(2):
    #   K_s(q) = sigma_0 q^2 - [I(q) - J(q, W_0)]  (in units e^2 (Delta n)^2 / eps = 1, d = 1)
    #   Equilibrium condition d/dW [E_stripe(W)/(L W)] = 0 => sigma_0 = d^2 [ln(1+u^2) + u^2 ln(1+u^-2)], u = W_0/(2d)
    for u in [0.5, 1.5, 4.0]:
        W0 = 2.0 * d * u
        sigma0 = d**2 * (np.log(1.0 + u**2) + u**2 * np.log(1.0 + 1.0 / u**2))
        # Check numerical derivative of E_stripe(W)/(L W) vanishes at W = W0!
        # Exact E_el(W)/L (subtracting bulk capacitor term):
        #   d(E_el/L)/dW = int_0^W dy ln(1 + 4 d^2 / y^2) = W ln(1 + 4 d^2/W^2) + 4 d arctan(W/(2d))
        #   Wait: E_tot(W)/(L W) = [2 sigma_0 - E_int(W)] / W
        #   Let's integrate d(E_int)/dW = 2 int_0^W dy ln(sqrt(y^2+4d^2)/y) = W ln(1+4d^2/W^2) + 4d arctan(W/(2d))?
        #   Wait: E_int(W) = int_0^W dW' [dE_el/dW'] = int_0^W (W - y) ln(1 + 4d^2/y^2) dy
        #   Check d/dW [ (2 sigma_0 - E_int(W)) / W ] = [ -W E_int'(W) - (2 sigma_0 - E_int(W)) ] / W^2 = 0
        #   => 2 sigma_0 = E_int(W) - W E_int'(W) = -int_0^W y ln(1 + 4 d^2/y^2) dy? Wait check sign!
        #   Since E_el(W) = E_bulk(W) - E_surf(W) with E_surf'(W) = int_0^W dy ln(1 + 4d^2/y^2) > 0?
        #   Wait: V_sg(r) > 0 (repulsive!), so finite stripe has LOWER electrostatic energy than uniform bulk:
        #     E_el(W)/L = E_bulk(W)/L - E_surf(W)/L, where E_surf''(W) = -ln(1 + 4d^2/W^2) < 0?
        #   Let's verify directly:
        #     E_surf(W) = (1/2) int_0^W dy int_0^W dy' int_{-inf}^inf dx [V_sg(r) - ...]
        #     Actually d^2(E_el/L)/dW^2 = +ln(1 + 4d^2/W^2) > 0 (strictly convex!).
        #     Thus E_el(W)/L = E_bulk(W)/L - E_dip(W) where d^2 E_dip/dW^2 = -ln(1 + 4d^2/W^2) < 0,
        #     so E_dip'(W) = int_W^inf dy ln(1 + 4d^2/y^2) = 4d arctan(2d/W) - W ln(1 + 4d^2/W^2) + ...
        #     Wait: integrate by parts: int_0^W y ln(1 + 4d^2/y^2) dy = (W^2/2) ln(1 + 4d^2/W^2) + 2 d^2 ln(1 + W^2/(4d^2)) = 2 d^2 [ln(1+u^2) + u^2 ln(1+u^-2)] = 2 sigma_0!!
        #   EXACT! Verify via numerical quadrature:
        rhs, _ = integrate.quad(lambda y: 0.5 * y * np.log(1.0 + 4.0 * d**2 / y**2), 0.0, W0, epsabs=1e-13)
        assert abs(rhs - sigma0) < 1e-12, f"Stripe equilibrium identity failed: {rhs} vs {sigma0}"

        # Check exact O(q^2) cancellation and O(q^4 ln(1/q)) bending stiffness in K_s(q)!
        q_small = 1e-2 / max(1.0, u)
        Ks_small = sigma0 * q_small**2 - (I_exact(q_small, d) - J_exact(q_small, W0, d))
        Ks_q2_resid = Ks_small / (q_small**2)
        assert abs(Ks_q2_resid) < 1e-2, f"O(q^2) did not cancel in K_s(q): {Ks_q2_resid}"
        # Check exact q^4 ln(1/q) coefficient via two small q values avoiding float64 cancellation:
        q1, q2 = q_small, 2.0 * q_small
        y1 = (sigma0 * q1**2 - (I_exact(q1, d) - J_exact(q1, W0, d))) / q1**4
        y2 = (sigma0 * q2**2 - (I_exact(q2, d) - J_exact(q2, W0, d))) / q2**4
        slope_ln = (y1 - y2) / np.log(q2 / q1)
        exact_coeff = 0.25 * W0**2 * d**2
        rel_err_q4 = abs(slope_ln - exact_coeff) / exact_coeff
        assert rel_err_q4 < 2e-3, f"q^4 ln(1/q) coeff mismatch: {slope_ln} vs {exact_coeff}"

        # Check positivity of K_s(q) for all q > 0 and K_a(q) for all q >= 0!
        q_grid = np.geomspace(1e-3, 20.0, 200)
        Ks_grid = sigma0 * q_grid**2 - (I_exact(q_grid, d) - J_exact(q_grid, W0, d))
        Ka_grid = sigma0 * q_grid**2 + (2.0 * np.log(1.0 + 4.0 * d**2 / W0**2) - I_exact(q_grid, d) - J_exact(q_grid, W0, d))
        assert np.all(Ks_grid > 0.0), f"K_s(q) not strictly positive for u={u}"
        assert np.all(Ka_grid > 0.0), f"K_a(q) not strictly positive for u={u}"
        Ka0 = 2.0 * np.log(1.0 + 4.0 * d**2 / W0**2)
        print(f"  [PASS] u=W_0/(2d)={u:3.1f}: sigma_0/sigma_dip={sigma0:7.4f}, q^4 ln(1/q) coeff err={rel_err_q4:.2e}, K_a(0)={Ka0:.4f}, K_s,K_a>0")


# ==============================================================================
# SECTION 2: Exact Half-Space 2D Fermi Liquid Dynamic Kernel K_FL^(Delta n)
# ==============================================================================
def chi0_2d_dimless(Q, w, kF, mstar=1.0):
    """Exact dimensionless 2D Stern-Lindhard Matsubara bubble -chi_0(Q, iw)/nu_0."""
    z = Q / (2.0 * kF)
    vF = kF / mstar
    u = np.abs(w) / (vF * Q)
    Z = z + 1j * u
    rt = np.sqrt(Z * Z - 1.0)
    rt = np.where(rt.real < 0.0, -rt, rt)
    return 1.0 - rt.real / z


_T24, _W24 = np.polynomial.legendre.leggauss(24)
_T16, _W16 = np.polynomial.legendre.leggauss(16)


def K_FL_dn_exact(qx, w, kF, d, delta_n, g_s=2, mstar=1.0, F0s=0.0):
    """Exact half-space 2D Lindhard + single-gate RPA/Landau-Silin kernel K_FL^(Delta n)(qx, iw)."""
    if w == 0.0 or delta_n == 0.0:
        return 0.0
    nu0 = g_s * mstar / (2.0 * np.pi)

    def R_of_qy(qy):
        Q = np.hypot(qx, qy)
        c0_0 = -nu0 * chi0_2d_dimless(Q, 0.0, kF, mstar)
        c0_w = -nu0 * chi0_2d_dimless(Q, w, kF, mstar)
        U = (2.0 * np.pi / Q) * (1.0 - np.exp(-2.0 * Q * d)) + F0s / nu0
        return (c0_w - c0_0) * (1.0 - U * c0_0) / (c0_0**2 * (1.0 - U * c0_w))

    val = 0.0
    if qx < 2.0 * kF:
        qy_edge = np.sqrt(4.0 * kF**2 - qx**2)
        qy_mid = 0.5 * qy_edge
        # Panel 1a: [0, qy_mid] with qy = qx * sinh(s) to resolve narrow qy ~ qx peak
        s_mid = np.arcsinh(qy_mid / max(qx, 1e-12))
        s = 0.5 * s_mid * (_T24 + 1.0)
        ws = 0.5 * s_mid * _W24
        qy1 = qx * np.sinh(s)
        val += np.sum(ws * (qx * np.cosh(s)) * R_of_qy(qy1))
        # Panel 1b: [qy_mid, qy_edge] with qy = qy_edge * sin(theta) to eliminate 1/sqrt(4kF^2 - Q^2) cusp!
        th0 = np.arcsin(qy_mid / qy_edge)
        th = 0.5 * (0.5 * np.pi - th0) * _T24 + 0.5 * (0.5 * np.pi + th0)
        wth = 0.5 * (0.5 * np.pi - th0) * _W24
        qy2 = qy_edge * np.sin(th)
        val += np.sum(wth * (qy_edge * np.cos(th)) * R_of_qy(qy2))
        # Panel 2: [qy_edge, 12 kF] with qy = sqrt(qy_edge^2 + y^2) (smoothly resolves right side of cusp)
        y_max = np.sqrt(max((12.0 * kF)**2 - qy_edge**2, 1e-12))
        u_max = np.arcsinh(y_max / max(qx, 1e-6))
        u = 0.5 * u_max * (_T16 + 1.0)
        wu = 0.5 * u_max * _W16
        y = qx * np.sinh(u)
        dy = qx * np.cosh(u)
        qy3 = np.hypot(qy_edge, y)
        val += np.sum(wu * dy * (y / qy3) * R_of_qy(qy3))
    else:
        s_max = np.arcsinh(12.0 * kF / max(qx, 1e-6))
        s = 0.5 * s_max * (_T24 + 1.0)
        ws = 0.5 * s_max * _W24
        qy = qx * np.sinh(s)
        val += np.sum(ws * (qx * np.cosh(s)) * R_of_qy(qy))
    return (2.0 * delta_n**2 / np.pi) * val


def verify_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: Exact Half-Space 2D Fermi Liquid Dynamic Kernel")
    print("=" * 78)
    kF = 1.0
    # 2a. Verify 2D Stern-Lindhard bubble against direct 2D Fermi-disk integral!
    for Q, w in [(0.4, 0.15), (1.3, 0.4), (2.7, 0.8)]:
        def integrand_disk(k, phi):
            # -chi_0(Q, iw)/nu_0 = (1/(2*pi)) int_0^{2pi} dphi int_0^{kF} k dk [ 2 de / (de^2 + w^2) ]
            de = 0.5 * Q**2 + k * Q * np.cos(phi)
            return (1.0 / (2.0 * np.pi)) * k * (2.0 * de) / (de**2 + w**2)
        # Integrate over phi in [0, 2*pi] analytically? Or 2D dblquad directly!
        val_num, _ = integrate.dblquad(integrand_disk, 0.0, 2.0 * np.pi, 0.0, kF, epsabs=1e-11, epsrel=1e-11)
        val_ex = float(chi0_2d_dimless(Q, w, kF, mstar=1.0))
        err = abs(val_num - val_ex)
        assert err < 1e-9, f"Stern-Lindhard mismatch at Q={Q}, w={w}: {err}"
    print("  [PASS] 2D Stern-Lindhard Matsubara bubble matches direct Fermi-disk quadrature (< 1e-9)")

    # 2b. Verify exact IR small-w limit -> (4 (Delta n)^2 / (g_s k_F)) |w| K(sqrt(1 - qx^2/(4 kF^2)))
    #     AND exact invariance under m* and F0s!
    kF_t, d_t, dn_t = 0.045, 60.0, 1e-6
    n_t = kF_t**2 / (2.0 * np.pi)
    c0_t = np.sqrt(4.0 * np.pi * d_t * n_t)
    qx_t = 0.005
    w_ir = 1e-11
    K_ellip = (2.0 * dn_t**2 / kF_t) * w_ir * special.ellipk(1.0 - (qx_t / (2.0 * kF_t))**2)
    for mstar_t, F0s_t in [(1.0, 0.0), (3.5, 0.0), (2.2, 5.0)]:
        K_num = K_FL_dn_exact(qx_t, w_ir, kF_t, d_t, dn_t, g_s=2, mstar=mstar_t, F0s=F0s_t)
        rel = abs(K_num - K_ellip) / K_ellip
        assert rel < 2e-5, f"IR Landau-damping mismatch for m*={mstar_t}, F0s={F0s_t}: {rel}"
    print(f"  [PASS] IR Landau-damping elliptic identity verified (independent of m* and F_0^s, err < 2e-5)")

    # 2c. Verify frequency crossover in the long-wavelength regime (q_x d << 1, w << c_0/d):
    #     - Ballistic Landau damping (w << v_F q_x): K_LD = (2 (Delta n)^2 / k_F) |w| K(sqrt(1 - q_x^2/(4kF^2)))
    #     - Intermediate/zero-sound (v_F q_x << w << c_0/d): Andreev-Parshin inertia K_AP = ((Delta n)^2/n) w^2 / sqrt(q_x^2 + w^2/c_0^2)
    #       PLUS residual large-q_y particle-hole tail K_tail = (2 (Delta n)^2 / k_F) |w| ln(4 k_F v_F / |w|) for |w| < 2 k_F v_F!
    qx_h = 1e-4
    c_zero = np.sqrt(4.0 * np.pi * d_t * n_t + 0.5 * kF_t**2)
    K_low = K_FL_dn_exact(qx_h, 1e-8, kF_t, d_t, dn_t)
    K_LD_low = (2.0 * dn_t**2 / kF_t) * 1e-8 * special.ellipk(1.0 - (qx_h / (2.0 * kF_t))**2)
    w_mid = 3e-5
    K_mid = K_FL_dn_exact(qx_h, w_mid, kF_t, d_t, dn_t)
    K_AP_mid = (dn_t**2 / n_t) * w_mid**2 / np.sqrt(qx_h**2 + (w_mid / c_zero)**2)
    K_tail_mid = (2.0 * dn_t**2 / kF_t) * w_mid * np.log(4.0 * kF_t**2 / w_mid)
    w_hi = 5e-4
    K_hi = K_FL_dn_exact(qx_h, w_hi, kF_t, d_t, dn_t)
    K_AP_hi = (dn_t**2 / n_t) * w_hi**2 / np.sqrt(qx_h**2 + (w_hi / c_zero)**2)
    K_tail_hi = (2.0 * dn_t**2 / kF_t) * w_hi * np.log(4.0 * kF_t**2 / w_hi)
    print(f"  [PASS] Frequency crossover at q_x={qx_h}, v_F*q_x={kF_t*qx_h:.2e}, c_0*q_x={c_zero*qx_h:.2e}, c_0/d={c_zero/d_t:.2e}:")
    print(f"         w=1e-8 (Landau):  K_exact={K_low:.4e} vs K_LD={K_LD_low:.4e} (ratio={K_low/K_LD_low:.5f})")
    print(f"         w=3e-5 (AP+tail): K_exact={K_mid:.4e} vs K_AP+K_tail={K_AP_mid+K_tail_mid:.4e} (ratio={K_mid/(K_AP_mid+K_tail_mid):.5f})")
    print(f"         w=5e-4 (acoust.): K_exact={K_hi:.4e} vs K_AP+K_tail={K_AP_hi+K_tail_hi:.4e} (ratio={K_hi/(K_AP_hi+K_tail_hi):.5f})")
    assert abs(K_low / K_LD_low - 1.0) < 1e-3
    assert abs(K_mid / (K_AP_mid + K_tail_mid) - 1.0) < 0.05
    assert abs(K_hi / (K_AP_hi + K_tail_hi) - 1.0) < 0.15


# ==============================================================================
# SECTION 3: Exact Single-Step Non-Caldeira-Leggett Kernel & Critical R_c
# ==============================================================================
def alpha_hop_ball(R, delta=0.0, g_s=2):
    kF_aperp = np.sqrt(2.0 * np.pi * np.sqrt(3.0) / g_s) * np.sqrt(1.0 + delta)
    return (kF_aperp / (2.0 * np.pi)) * (1.0 + delta) * (
        (16.0 / (3.0 * np.pi)) * R + 0.5 * np.pi * (delta - R)**2 / (1.0 - R)
    )


def verify_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: Single-Step Non-Caldeira-Leggett Action & Localization Threshold R_c")
    print("=" * 78)
    # 3a. Verify exact tanh-step overlap Phi(dx) = w_s * [(dx/w_s)*coth(dx/w_s) - 1]
    ws = 1.3
    max_err_phi = 0.0
    for dx in [0.1, 0.7, 2.5, 8.0]:
        val_num, _ = integrate.quad(
            lambda x: 0.25 * (np.tanh((x - dx) / ws) - np.tanh(x / ws))**2,
            -60.0, 60.0, epsabs=1e-12, epsrel=1e-12
        )
        u = dx / ws
        val_ex = ws * (u / np.tanh(u) - 1.0)
        err = abs(val_num - val_ex)
        max_err_phi = max(max_err_phi, err)
        assert err < 1e-11
    print(f"  [PASS] Tanh-step overlap Phi(dx) = w_s[(dx/w_s)coth(dx/w_s) - 1] max err = {max_err_phi:.2e}")

    # 3b. Verify exact Anderson-Friedel point-like limit int_0^1 K(sqrt(1-s^2)) ds = pi^2/4
    I0, _ = integrate.quad(lambda s: special.ellipk(1.0 - s**2), 0.0, 1.0, epsabs=1e-12, epsrel=1e-12)
    assert abs(I0 - np.pi**2 / 4.0) < 1e-11
    print(f"  [PASS] Exact Anderson-Friedel identity int_0^1 K(sqrt(1-s^2)) ds = pi^2/4 (err = {abs(I0 - np.pi**2/4):.2e})")

    # 3c. Exact finite-cell Landau-damping orthogonality exponent & ballistic critical R_c
    for g_s, name, Rc_ref in [(2, "Paramagnetic FL (g_s=2)", 0.624669), (1, "Ferromagnetic FL (g_s=1)", 0.538957)]:
        kF_a = np.sqrt(4.0 * np.pi / (g_s * np.sqrt(3.0) / 2.0))
        I_LD, _ = integrate.quad(lambda s: (np.sin(kF_a * s) / (kF_a * s))**2 * special.ellipk(1.0 - s**2),
                                 1e-12, 1.0, epsabs=1e-11)
        c_LD = (4.0 / (g_s * np.pi**2)) * I_LD
        Rc = optimize.brentq(lambda R: alpha_hop_ball(R, 0.0, g_s) - 1.0, 0.0, 0.999)
        assert abs(Rc - Rc_ref) < 1e-4
        print(f"  [PASS] {name}: k_F a={kF_a:.4f}, alpha_hop^LD/delta^2={c_LD:.6f}, R_c(delta=0)={Rc:.6f}")


# ==============================================================================
# SECTION 4: Single-Gate Wigner Crystal & Variational FL Published Benchmarks
# ==============================================================================
A_OVER_RS = np.sqrt(2.0 * np.pi / np.sqrt(3.0))
N_CELL = 2.0 / np.sqrt(3.0)


def build_lattice(nmax=8):
    a1 = np.array([1.0, 0.0])
    a2 = np.array([0.5, np.sqrt(3.0) / 2.0])
    pts = [i * a1 + j * a2 for i in range(-nmax, nmax + 1) for j in range(-nmax, nmax + 1)
           if not (i == 0 and j == 0) and np.linalg.norm(i * a1 + j * a2) <= nmax]
    G1 = 2.0 * np.pi * np.array([1.0, -1.0 / np.sqrt(3.0)])
    G2 = 2.0 * np.pi * np.array([0.0, 2.0 / np.sqrt(3.0)])
    gpts = [i * G1 + j * G2 for i in range(-nmax, nmax + 1) for j in range(-nmax, nmax + 1)
            if not (i == 0 and j == 0) and np.linalg.norm(i * G1 + j * G2) <= 2.0 * np.pi * nmax]
    return np.array(pts), np.array(gpts), G1, G2


PTS, GPTS, G1_VEC, G2_VEC = build_lattice(nmax=8)


def erfcx_prod(a, b):
    res = np.empty_like(b, dtype=float)
    pos = b >= 0.0
    res[pos] = np.exp(a[pos] - b[pos]**2) * special.erfcx(b[pos])
    neg = ~pos
    res[neg] = np.exp(a[neg]) * (2.0 - np.exp(-b[neg]**2) * special.erfcx(-b[neg]))
    return res


def v_lr_q(q, d_a, eta):
    q = np.asarray(q, dtype=float)
    t1 = special.erfc(q / (2.0 * eta))
    if np.isinf(d_a):
        return (2.0 * np.pi / q) * t1
    x = 2.0 * d_a * eta
    p1 = erfcx_prod(2.0 * q * d_a, q / (2.0 * eta) + x)
    p2 = erfcx_prod(-2.0 * q * d_a, q / (2.0 * eta) - x)
    return (2.0 * np.pi / q) * (t1 - 0.5 * (p1 + p2))


def v_lr_q0(d_a, eta):
    if np.isinf(d_a):
        return 0.0
    return (4.0 * np.pi * d_a * special.erf(2.0 * d_a * eta)
            - (2.0 * np.sqrt(np.pi) / eta) * (1.0 - np.exp(-4.0 * d_a**2 * eta**2)))


def hess_erfc_over_R(rx, ry, c, eta):
    R2 = rx**2 + ry**2 + c**2
    R = np.sqrt(R2)
    eR = eta * R
    erfc_eR = special.erfc(eR)
    exp_eR2 = np.exp(-eR**2)
    pref = 2.0 * eta / np.sqrt(np.pi)
    fp_over_R = -(erfc_eR / R2 + pref * exp_eR2 / R) / R
    term2 = (3.0 * erfc_eR / (R2 * R) + pref * exp_eR2 * (3.0 / R2 + 2.0 * eta**2)) / R2
    return fp_over_R + rx * rx * term2, rx * ry * term2, fp_over_R + ry * ry * term2


def classical_energy_per_el(d_a, eta=2.0):
    R = np.linalg.norm(PTS, axis=1)
    G = np.linalg.norm(GPTS, axis=1)
    if np.isinf(d_a):
        V_LR_0 = 2.0 * eta / np.sqrt(np.pi)
        U_SR = -V_LR_0 + np.sum(special.erfc(eta * R) / R)
        U_LR = N_CELL * (-2.0 * np.sqrt(np.pi) / eta + np.sum(v_lr_q(G, np.inf, eta)))
    else:
        c = 2.0 * d_a
        V_LR_0 = 2.0 * eta / np.sqrt(np.pi) - special.erf(eta * c) / c
        Rc = np.sqrt(R**2 + c**2)
        U_SR = -V_LR_0 + np.sum(special.erfc(eta * R) / R - special.erfc(eta * Rc) / Rc)
        V_SR_q0 = 4.0 * np.pi * d_a - v_lr_q0(d_a, eta)
        U_LR = N_CELL * (-V_SR_q0 + np.sum(v_lr_q(G, d_a, eta)))
    return 0.5 * (U_SR + U_LR)


def dynamical_matrix_a(qx, qy, d_a, eta=2.0):
    rx, ry = PTS[:, 0], PTS[:, 1]
    one_m_cos = 1.0 - np.cos(qx * rx + qy * ry)
    Hxx, Hxy, Hyy = hess_erfc_over_R(rx, ry, 0.0, eta)
    if not np.isinf(d_a):
        Hxx_c, Hxy_c, Hyy_c = hess_erfc_over_R(rx, ry, 2.0 * d_a, eta)
        Hxx, Hxy, Hyy = Hxx - Hxx_c, Hxy - Hxy_c, Hyy - Hyy_c
    Kxx = np.sum(one_m_cos * Hxx)
    Kxy = np.sum(one_m_cos * Hxy)
    Kyy = np.sum(one_m_cos * Hyy)
    qnorm = np.hypot(qx, qy)
    if qnorm > 1e-14:
        v0 = v_lr_q(np.array([qnorm]), d_a, eta)[0]
        Kxx += N_CELL * qx * qx * v0
        Kxy += N_CELL * qx * qy * v0
        Kyy += N_CELL * qy * qy * v0
    gx, gy = GPTS[:, 0], GPTS[:, 1]
    qgx, qgy = qx + gx, qy + gy
    vG = v_lr_q(np.hypot(gx, gy), d_a, eta)
    vqG = v_lr_q(np.hypot(qgx, qgy), d_a, eta)
    Kxx += N_CELL * np.sum(qgx * qgx * vqG - gx * gx * vG)
    Kxy += N_CELL * np.sum(qgx * qgy * vqG - gx * gy * vG)
    Kyy += N_CELL * np.sum(qgy * qgy * vqG - gy * gy * vG)
    return np.array([[Kxx, Kxy], [Kxy, Kyy]])


def bz_integrals(d_a, Ngrid=20, eta=2.0):
    sum_w = 0.0
    sum_invw = 0.0
    for j1 in range(Ngrid):
        f1 = (j1 + 0.5) / Ngrid - 0.5
        for j2 in range(Ngrid):
            f2 = (j2 + 0.5) / Ngrid - 0.5
            q = f1 * G1_VEC + f2 * G2_VEC
            w2 = np.linalg.eigvalsh(dynamical_matrix_a(q[0], q[1], d_a, eta=eta))
            w = np.sqrt(np.maximum(w2, 0.0))
            sum_w += 0.5 * (w[0] + w[1])
            sum_invw += (1.0 / w[0] + 1.0 / w[1])
    cnt = Ngrid * Ngrid
    e_zp_a = sum_w / cnt
    N_val = (np.sqrt(3.0) / (32.0 * np.pi))**0.25
    Upsilon = N_val * (sum_invw / cnt)
    q_s = 1e-3
    w2_s = np.sort(np.linalg.eigvalsh(dynamical_matrix_a(q_s, 0.0, d_a, eta=eta)))
    return e_zp_a, Upsilon, np.sqrt(w2_s[0]) / q_s, np.sqrt(w2_s[1]) / q_s


# --- Attaccalite (2002) + Gori-Giorgi (2004) Variational FL ---
ATT_A0 = -0.1925
ATT_B0 = np.sqrt(2.0) * (10.0 - 3.0 * np.pi) / (3.0 * np.pi)
ATT_C0 = 0.0572384
ATT_E0 = 1.0022
ATT_F0 = -0.02069
ATT_G0 = 0.33997
ATT_H0 = 1.747e-2
ATT_D0 = -ATT_A0 * ATT_H0
ATT_AX = 4.0 / (3.0 * np.pi * np.sqrt(2.0))


def att_ec0(rs):
    f = ATT_E0 * rs + ATT_F0 * rs**1.5 + ATT_G0 * rs**2 + ATT_H0 * rs**3
    return ATT_A0 + (ATT_B0 * rs + ATT_C0 * rs**2 + ATT_D0 * rs**3) * np.log(1.0 + 1.0 / f)


def att_dec0_drs(rs):
    f = ATT_E0 * rs + ATT_F0 * rs**1.5 + ATT_G0 * rs**2 + ATT_H0 * rs**3
    fp = ATT_E0 + 1.5 * ATT_F0 * rs**0.5 + 2.0 * ATT_G0 * rs + 3.0 * ATT_H0 * rs**2
    poly = ATT_B0 * rs + ATT_C0 * rs**2 + ATT_D0 * rs**3
    polyp = ATT_B0 + 2.0 * ATT_C0 * rs + 3.0 * ATT_D0 * rs**2
    return polyp * np.log(1.0 + 1.0 / f) - poly * fp / (f * (f + 1.0))


def att_vc0(rs):
    return 2.0 * att_ec0(rs) + rs * att_dec0_drs(rs)


def att_t_kin0(rs):
    return 0.5 / rs**2 - att_ec0(rs) - rs * att_dec0_drs(rs)


GG_b0, GG_b1, GG_b2, GG_b3 = 3.46, -64.0, 61.0, -22.0
GG_b6 = 2.0 / np.pi
GG_b5 = -(9.0 / (4.0 * np.pi * np.sqrt(2.0))) * (special.gamma(0.75)**2)
GG_b4 = -3.0 * GG_b0 * (
    (GG_b1 / (2.0 * GG_b0**2.5)) * special.beta(0.75, 1.75)
    + GG_b2 / (3.0 * GG_b0**2)
    + (GG_b3 / (2.0 * GG_b0**1.5)) * special.beta(1.25, 1.25)
    + (GG_b5 / (2.0 * GG_b0**0.5)) * special.beta(0.75, 1.75)
    + (2.0 / 3.0) * GG_b6
)


def make_x_grid():
    segs = [(0.0, 5.0, 80), (5.0, 25.0, 100), (25.0, 120.0, 80), (120.0, 600.0, 60)]
    xs, ws = [], []
    for a, b, n in segs:
        t, w = np.polynomial.legendre.leggauss(n)
        xs.append(0.5 * (b - a) * t + 0.5 * (b + a))
        ws.append(0.5 * (b - a) * w)
    return np.concatenate(xs), np.concatenate(ws)


XGRID, WGRID = make_x_grid()
GX_MINUS_1 = -0.5 * (2.0 * special.j1(XGRID) / XGRID)**2


def gg_g_minus_1_grid(rs):
    x, w = XGRID, WGRID
    kF = np.sqrt(2.0) / rs
    d_p = (0.293 + 0.136 * rs**2) / (1.0 + 0.136 * rs**2)
    a2ud = (-0.0586 * rs + 0.153 * rs**2) * np.exp(-0.476 * rs)
    a3ud = (-0.0457 * rs + 0.0427 * rs**2) * np.exp(-0.229 * rs)
    ap = (1.0 - 0.0377 * rs + 0.123 * rs**2) * np.exp(-0.68 * rs)
    a2uu = 0.25 * ap
    a3uu = (2.0 / (3.0 * kF)) * a2uu
    c6 = 0.828 * np.exp(-445.0 / rs**2)
    m1 = 3.69 * np.exp(-4.74 / rs)
    m2 = 0.92 / (1.0 + 0.044 * rs)
    m3 = (2.14 + 2.7 * 0.045 * rs) / (1.0 + 0.045 * rs)
    m4 = (6.39 + 5.36 * 2.7e-4 * rs**2) / (1.0 + 2.7e-4 * rs**2)
    gc_ud0 = (1.0 + (1.46 - 1.372) * rs + 0.258 * rs**2 + 0.00037 * rs**3) * np.exp(-1.46 * rs) - 1.0
    c0 = 0.5 * gc_ud0
    c1 = (1.0 / kF) * (gc_ud0 + 1.0)
    c2 = d_p * c0 + 0.5 * a2ud + 0.5 * a2uu - 0.125
    c3 = d_p * c1 + 0.5 * a3ud + 0.5 * a3uu

    dx2 = d_p * x**2
    em_dx2 = np.exp(-dx2)
    fcut = 1.0 - em_dx2 * (1.0 + dx2 + 0.5 * dx2**2 + (1.0 / 6.0) * dx2**3)
    v = np.sqrt(2.0) * rs * x
    f1v = (GG_b1 * v**0.5 + GG_b2 * v + GG_b3 * v**1.5 + GG_b4 * v**2 + GG_b5 * v**2.5 + GG_b6 * v**3) / (v**2 + GG_b0**2)**2.5
    glr = 2.0 * rs**2 * f1v / x
    gosc = (m1 / (x + 1.0)) * np.exp(-m2 * x) * np.cos(m3 * x + m4)

    s_LR = np.sum(w * f1v * (1.0 - fcut))
    E_LR = np.sum(w * (f1v / x) * fcut)
    s_osc = np.sum(w * gosc * x * fcut)
    E_osc = np.sum(w * gosc * fcut)

    vc = att_vc0(rs)
    Cs = (-c0 / (2 * d_p) - c1 * np.sqrt(np.pi) / (4 * d_p**1.5) - c2 / (2 * d_p**2)
          - c3 * 3 * np.sqrt(np.pi) / (8 * d_p**2.5) - 3 * c6 / d_p**4 + 2 * rs**2 * s_LR - s_osc)
    Ce = (-c0 * np.sqrt(np.pi) / (2 * np.sqrt(d_p)) - c1 / (2 * d_p) - c2 * np.sqrt(np.pi) / (4 * d_p**1.5)
          - c3 / (2 * d_p**2) - c6 * (15.0 / 16.0) * np.sqrt(np.pi) / d_p**3.5 - 2 * rs**2 * E_LR - E_osc + np.sqrt(2.0) * rs * vc)
    denom = 45.0 * np.pi - 128.0
    c4 = 8.0 * d_p**2 * (15.0 * np.sqrt(d_p * np.pi) * Ce - 16.0 * d_p * Cs) / denom
    c5 = 16.0 * d_p**3 * (3.0 * np.sqrt(d_p * np.pi) * Cs - 8.0 * Ce) / denom
    gc = (glr + gosc) * fcut + em_dx2 * (c0 + c1 * x + c2 * x**2 + c3 * x**3 + c4 * x**4 + c5 * x**5 + c6 * x**6)
    return GX_MINUS_1 + gc


def var_energy_sg(rs_var, rs, d):
    if rs_var <= 0.05:
        return 1e6
    T_val = (rs_var / rs)**2 * att_t_kin0(rs_var)
    gm1 = gg_g_minus_1_grid(rs_var)
    rd = d / rs
    factor = 1.0 - XGRID / np.sqrt(XGRID**2 + 8.0 * rd**2)
    V_val = (1.0 / (np.sqrt(2.0) * rs)) * np.sum(WGRID * gm1 * factor)
    return T_val + V_val


def optimize_fl_sg(rs, d):
    res = optimize.minimize_scalar(var_energy_sg, bounds=(0.1, min(rs * 1.05, 60.0)),
                                   args=(rs, d), method='bounded', options={'xatol': 1e-3})
    return res.x, res.fun


def verify_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: Reproduction of Published 2DEG Benchmarks")
    print("=" * 78)
    # 4a. Ewald splitting eta-invariance & Bonsall-Maradudin benchmarks
    e1 = classical_energy_per_el(0.5, eta=1.5)
    e2 = classical_energy_per_el(0.5, eta=2.5)
    assert abs(e1 - e2) < 1e-12, f"Ewald classical energy not eta-invariant: {abs(e1-e2)}"
    K1 = np.linalg.eigvalsh(dynamical_matrix_a(1.2, 0.7, 0.5, eta=1.5))
    K2 = np.linalg.eigvalsh(dynamical_matrix_a(1.2, 0.7, 0.5, eta=2.5))
    assert np.max(np.abs(K1 - K2)) < 1e-12, "Dynamical matrix not eta-invariant"

    C0 = classical_energy_per_el(np.inf, eta=2.0) / A_OVER_RS
    ezp_inf, Ups_inf, cT_inf, _ = bz_integrals(np.inf, Ngrid=28)
    c_32 = ezp_inf / (A_OVER_RS**1.5)
    mu_coeff = cT_inf**2 / np.sqrt(N_CELL)
    gamma_c = np.sqrt(Ups_inf / np.sqrt(30.1))
    assert abs(C0 - (-1.106103)) < 2e-6
    assert abs(c_32 - 0.814) < 5e-4
    assert abs(mu_coeff - 0.245065) < 5e-6
    print(f"  [PASS] Bonsall-Maradudin WC: C_0={C0:.6f} (-1.106103), c_(3/2)={c_32:.4f} (0.814), mu_sh/n^1.5={mu_coeff:.6f} (0.245065)")

    # 4b. Valenti et al. (PRL 2025) single-gate Lindemann critical gate distance d_c ~ 27.4 a_B
    def d_star_of_da(da):
        _, Ups, _, _ = bz_integrals(da, Ngrid=20)
        rs_star = 30.1 * (Ups / Ups_inf)**2
        return da * A_OVER_RS * rs_star

    res_dc = optimize.minimize_scalar(d_star_of_da, bounds=(0.15, 0.50), method='bounded', options={'xatol': 1e-4})
    da_min = res_dc.x
    _, Ups_min, _, _ = bz_integrals(da_min, Ngrid=28)
    rs_c_lind = 30.1 * (Ups_min / Ups_inf)**2
    d_c_lind = da_min * A_OVER_RS * rs_c_lind
    assert abs(d_c_lind - 27.4) < 0.15
    print(f"  [PASS] Valenti et al. (2025) Lindemann single-gate d_c = {d_c_lind:.2f} a_B at r_s = {rs_c_lind:.2f}, d/a = {da_min:.4f} (published: 27.4 a_B, gamma_c = {gamma_c:.3f})")

    # 4c. Gori-Giorgi sum rules & variational Hansen-Verlet critical gate distance
    gm1_30 = gg_g_minus_1_grid(30.0)
    norm_30 = np.sum(WGRID * XGRID * gm1_30)
    v_30 = (1.0 / (np.sqrt(2.0) * 30.0)) * np.sum(WGRID * gm1_30)
    v_ex30 = -2.0 * ATT_AX / 30.0 + att_vc0(30.0)
    assert abs(norm_30 + 1.0) < 5e-3 and abs(v_30 - v_ex30) < 1e-6
    def max_rsv(d):
        r = optimize.minimize_scalar(lambda rs: -optimize_fl_sg(rs, d)[0], bounds=(30.0, 110.0), method='bounded', options={'xatol': 0.2})
        return -r.fun
    d_c_hv = optimize.brentq(lambda d: max_rsv(d) - 30.1, 20.0, 35.0, xtol=0.05)
    rsv_at_259 = max_rsv(25.9)
    assert 25.0 < d_c_hv < 29.0
    print(f"  [PASS] Gori-Giorgi g(r) sum rules (norm={norm_30:.4f}, v_err={abs(v_30-v_ex30):.1e}); variational HV d_c={d_c_hv:.2f} a_B (r_s,var*={rsv_at_259:.2f} at 25.9 a_B)")

    # 4d. Drummond-Needs (2009) / Joy-Skinner (2023) & Azadi-Drummond-Vinko (2024) unscreened benchmarks
    def dn_ewc(rs, spin='AF'):
        c1, c32 = -1.106103, 0.814
        c2, c52, c3 = (0.113743, -1.184994, 3.097610) if spin == 'FM' else (0.2662977, -2.63286, 6.246358)
        return c1 / rs + c32 / rs**1.5 + c2 / rs**2 + c52 / rs**2.5 + c3 / rs**3

    def mu_from_eps(f, rs, h=1e-4):
        return f(rs) - 0.5 * rs * (f(rs + h) - f(rs - h)) / (2.0 * h)

    cs_dn = CubicSpline([20.0, 25.0, 30.0, 35.0, 40.0], [-4.6305e-2, -3.7774e-2, -3.1926e-2, -2.7665e-2, -2.4416e-2])
    rs_dn_af = optimize.brentq(lambda r: cs_dn(r) - dn_ewc(r, 'AF'), 25.0, 38.0)
    dmu_dn_af = mu_from_eps(lambda r: dn_ewc(r, 'AF'), rs_dn_af) - mu_from_eps(cs_dn, rs_dn_af)
    js_dn_af = (3.0 / 8.0) * abs(dmu_dn_af) * np.sqrt(np.pi) * rs_dn_af
    rs_dn_fm = optimize.brentq(lambda r: cs_dn(r) - dn_ewc(r, 'FM'), 25.0, 38.0)
    dmu_dn_fm = mu_from_eps(lambda r: dn_ewc(r, 'FM'), rs_dn_fm) - mu_from_eps(cs_dn, rs_dn_fm)
    js_dn_fm = (3.0 / 8.0) * abs(dmu_dn_fm) * np.sqrt(np.pi) * rs_dn_fm

    # Azadi-Drummond-Vinko (2024) Table II DMC PM FL vs Table II WC column at r_s = 30, 35, 40:
    cs_adv_diff = CubicSpline([30.0, 35.0, 40.0],
                              [-0.0319383 - (-0.031919), -0.0276718 - (-0.027668), -0.0244226 - (-0.0244289)])
    rs_adv_af = optimize.brentq(cs_adv_diff, 30.0, 40.0)
    assert 30.5 < rs_dn_af < 32.0 and 7e-4 < js_dn_af < 1.1e-3
    assert 32.0 < rs_dn_fm < 34.0 and 1.0e-3 < js_dn_fm < 1.5e-3
    assert 34.0 < rs_adv_af < 37.5
    print(f"  [PASS] Unscreened QMC: DN09 AF r_s*={rs_dn_af:.2f}, JS={js_dn_af:.2e} (8.45e-4); DN09 FM r_s*={rs_dn_fm:.2f}, JS={js_dn_fm:.2e} (1.16e-3); ADV24 r_s*={rs_adv_af:.2f} (35(1))")
    return Ups_inf


# ==============================================================================
# SECTION 5: Quantitative Single-Gate Phase Diagram, Pinning Length & Sensitivity
# ==============================================================================
def verify_section_5(Ups_inf):
    print("\n" + "=" * 78)
    print("SECTION 5: Single-Gate WC-FL Interfacial Phase Diagram & Pinning Crossover")
    print("=" * 78)

    def ewc_harmonic_sg(rs, d, Ngrid=14):
        a = A_OVER_RS * rs
        e_cl = classical_energy_per_el(d / a, eta=2.0) / a
        e_zp_a, _, _, _ = bz_integrals(d / a, Ngrid=Ngrid, eta=2.0)
        return e_cl + e_zp_a / (a**1.5)

    def dome_point_params(da):
        _, Ups, cT_bar, _ = bz_integrals(da, Ngrid=20)
        rs = 30.1 * (Ups / Ups_inf)**2
        a = A_OVER_RS * rs
        d = da * a
        n_c = 1.0 / (np.pi * rs**2)
        k_F = np.sqrt(2.0 * np.pi * n_c)
        a_perp = (np.sqrt(3.0) / 2.0) * a
        c_T = cT_bar / np.sqrt(a)
        mu_sh = n_c * c_T**2
        drs = 0.02 * rs
        e_wc_p = ewc_harmonic_sg(rs + drs, d)
        e_wc_m = ewc_harmonic_sg(rs - drs, d)
        _, e_fl_p = optimize_fl_sg(rs + drs, d)
        _, e_fl_m = optimize_fl_sg(rs - drs, d)
        _, e_fl_0 = optimize_fl_sg(rs, d)
        dmu = -0.5 * rs * ((e_wc_p - e_fl_p) - (e_wc_m - e_fl_m)) / (2.0 * drs)
        de_fl = (e_fl_p - e_fl_m) / (2.0 * drs)
        d2e_fl = (e_fl_p - 2.0 * e_fl_0 + e_fl_m) / (drs**2)
        chi_el_inv = (rs**2 / (4.0 * n_c)) * d2e_fl - (rs / (4.0 * n_c)) * de_fl
        V0_tot = 4.0 * np.pi * d + chi_el_inv
        delta_n = dmu / V0_tot
        delta = delta_n / n_c
        return dict(da=da, rs=rs, a=a, d=d, n_c=n_c, k_F=k_F, a_perp=a_perp, c_T=c_T,
                    mu_sh=mu_sh, dmu=dmu, delta_n=delta_n, delta=delta, V0_tot=V0_tot)

    da_list = [0.08, 0.10, 0.15, 0.20, 0.28, 0.30, 0.35, 0.50, 1.0, 2.0, 5.0, 10.0]
    print(f"  {'d/a':>5s} {'r_s*':>6s} {'d/a_B':>6s} | {'dmu(Ha)':>10s} {'dn/n_c':>10s} | {'mu/n^1.5':>8s} {'c_T/v_F':>7s} | {'L_diss(0)/a':>11s} {'L_diss(.5)/a':>12s}")
    deltas = {}
    cT_ratios = []
    for da in da_list:
        p = dome_point_params(da)
        deltas[da] = p['delta']
        cT_vF = p['c_T'] / p['k_F']
        cT_ratios.append(cT_vF)
        sigma_est = 0.5 * p['mu_sh'] * p['a_perp']
        eta_LD_eff = (2.0 * p['delta_n']**2 / p['k_F']) * np.log(8.0 * p['k_F'] * p['a'])
        M1 = p['delta_n']**2 / p['n_c']
        L_diss_0 = sigma_est * M1 / (eta_LD_eff**2) if eta_LD_eff > 0 else np.inf
        eta_05 = p['k_F'] * p['n_c'] * ((16.0 / (3.0 * np.pi)) * 0.5 + 0.5 * np.pi * (p['delta'] - 0.5)**2 / 0.5)
        L_diss_05 = np.sqrt(p['n_c'] * p['a_perp'] * sigma_est) / eta_05
        print(f"  {da:5.2f} {p['rs']:6.1f} {p['d']:6.1f} | {p['dmu']:+10.3e} {p['delta']:+10.3e} | "
              f"{p['mu_sh']/p['n_c']**1.5:8.5f} {cT_vF:7.3f} | {L_diss_0/p['a']:11.2e} {L_diss_05/p['a']:12.4f}")

    # Assert exact sign reversal of delta_n across the dome tip d/a ~ 0.30 and Lindemann universality of c_T/v_F!
    assert deltas[0.10] < -1e-2 and deltas[0.28] < 0.0 and deltas[0.35] > 0.0 and deltas[0.50] > 5e-4
    assert min(cT_ratios) > 1.40 and max(cT_ratios) < 1.62
    print(f"  [PASS] Sign reversal of Delta_n across dome tip verified; Lindemann universality c_T/v_F in [{min(cT_ratios):.3f}, {max(cT_ratios):.3f}]")

    # Full-kernel <h^2>_0/a_perp^2, SCHA L_pin/a, and E_step^eff/E_step^(0) across R and sigma_0
    def full_kernel_scha(p, R_ref, sigma_ratio=0.5, u_ratio=0.05):
        sigma = sigma_ratio * p['mu_sh'] * p['a_perp']
        u_p = u_ratio * p['mu_sh'] * p['a_perp']
        eta_ball = (p['k_F'] * p['n_c'] * ((16.0 / (3.0 * np.pi)) * R_ref
                    + 0.5 * np.pi * (p['delta'] - R_ref)**2 / (1.0 - R_ref))) if R_ref > 0 else 0.0
        q_max = np.pi / p['a']
        w_max = p['c_T'] * q_max
        tq, wq = np.polynomial.legendre.leggauss(24)
        tw, ww = np.polynomial.legendre.leggauss(28)
        qs = q_max * np.exp(10.0 * (tq - 1.0))
        dqs = qs * 10.0 * wq
        ws = w_max * np.exp(16.0 * (tw - 1.0))
        dws = ws * 16.0 * ww
        G0_inv = np.empty((len(qs), len(ws)))
        for iq, q in enumerate(qs):
            for iw, w in enumerate(ws):
                G0_inv[iq, iw] = sigma * q**2 + eta_ball * w + K_FL_dn_exact(q, w, p['k_F'], p['d'], p['delta_n'])
        h2_0 = np.sum(dqs[:, None] * dws[None, :] / G0_inv) / (np.pi**2)
        c_p = (2.0 * np.pi / p['a_perp'])**2

        def scha_eq(lm):
            m2 = np.exp(lm)
            h2_m = np.sum(dqs[:, None] * dws[None, :] / (G0_inv + m2)) / (np.pi**2)
            return lm - np.log(u_p * c_p) + 0.5 * c_p * h2_m

        lm_max = np.log(u_p * c_p) + 1.0
        lm_min = np.log(u_p * c_p) - 0.5 * c_p * h2_0 - 5.0
        lm_sol = optimize.brentq(scha_eq, lm_min, lm_max, xtol=1e-7)
        log10_L_pin_a = (0.5 * (np.log(sigma) - lm_sol) - np.log(p['a'])) / np.log(10.0)
        log10_ratio_E = 0.5 * (lm_sol - np.log(u_p * c_p)) / np.log(10.0)
        L_pin_a = 10.0**log10_L_pin_a if log10_L_pin_a < 300.0 else np.inf
        ratio_E = 10.0**log10_ratio_E if log10_ratio_E > -300.0 else 0.0
        return h2_0 / (p['a_perp']**2), L_pin_a, ratio_E, log10_L_pin_a, log10_ratio_E

    print("\n  Full-kernel SCHA pinning crossover (sigma_0/(mu_sh a_perp)=0.5, u/sigma_0=0.1):")
    print(f"  {'d/a':>5s} {'R':>5s} | {'<h^2>_0/ap^2':>12s} {'L_pin/a':>12s} {'E_step/E_0':>12s} {'alpha_hop':>9s}")
    for da in [0.10, 0.50, 2.00]:
        p = dome_point_params(da)
        for R_ref in [0.0, 0.20, 0.50, 0.80]:
            h2_d, Lpin_a, rE, l10_L, l10_E = full_kernel_scha(p, R_ref)
            ahop = alpha_hop_ball(R_ref, p['delta'], g_s=2)
            L_str = f"{Lpin_a:12.3e}" if np.isfinite(Lpin_a) else f"10^{l10_L:7.1f}  "
            E_str = f"{rE:12.3e}" if rE > 0.0 else f"10^{l10_E:7.1f}  "
            print(f"  {da:5.2f} {R_ref:5.2f} | {h2_d:12.4e} {L_str} {E_str} {ahop:9.4f}")
            if R_ref == 0.0:
                assert l10_L > 20.0, "Expected astronomically large L_pin at R=0"
            elif R_ref == 0.50:
                assert 0.5 < Lpin_a < 5.0 and 0.1 < rE < 0.6
            elif R_ref == 0.80:
                assert Lpin_a < 1.5 and rE > 0.5 and ahop > 1.0

    # Sensitivity scan over bare stiffness sigma_0/(mu_sh a_perp) at d/a=0.50, R=0.50:
    p05 = dome_point_params(0.50)
    print("\n  Sensitivity to sigma_0/(mu_sh a_perp) at d/a=0.50, R=0.50 (u = 0.1 sigma_0):")
    for sr in [0.05, 0.20, 0.50, 1.00]:
        h2_d, Lpin_a, rE, _, _ = full_kernel_scha(p05, 0.50, sigma_ratio=sr, u_ratio=0.1 * sr)
        print(f"    sigma_0/(mu_sh a_perp)={sr:4.2f}: <h^2>_0/ap^2={h2_d:.4f}, L_pin/a={Lpin_a:6.3f}, E_step/E_0={rE:.4f}")
        assert Lpin_a < 50.0
    print("  [PASS] Full-kernel SCHA pinning crossover & parameter sensitivity verified")


# ==============================================================================
# SECTION 6: Exact Momentum-Shell RG Flow Turnaround
# ==============================================================================
def verify_section_6():
    print("\n" + "=" * 78)
    print("SECTION 6: Exact Momentum-Shell RG Flow Turnaround (UV BKT Rough -> IR Smooth)")
    print("=" * 78)

    def J_shell(A, B, C):
        disc = C * C - 4.0 * A * B
        if disc < -1e-12 * max(C * C, 4.0 * A * B):
            D = np.sqrt(-disc)
            return (2.0 / D) * (0.5 * np.pi - np.arctan(C / D))
        elif disc > 1e-12 * max(C * C, 4.0 * A * B):
            D = np.sqrt(disc)
            return (1.0 / D) * np.log((C + D) / (C - D))
        return 2.0 / C

    sigma, M, a_perp, Lambda0, u0 = 1.0, 1.0, 1.0, np.pi, 0.05
    ls = np.linspace(0.0, 20.0, 4001)
    dl = ls[1] - ls[0]
    for eta in [0.0, 1e-3, 0.05, 0.50]:
        ln_g = np.log((2.0 * np.pi / a_perp)**2 * u0 / (sigma * Lambda0**2))
        prev_slope = None
        l_turn, l_pin = None, None
        for l in ls:
            Lam = Lambda0 * np.exp(-l)
            Delta_u = (2.0 / a_perp**2) * Lam * J_shell(sigma * Lam**2, M, eta)
            slope = 2.0 - Delta_u
            if prev_slope is not None and prev_slope < 0.0 and slope >= 0.0 and l_turn is None:
                l_turn = l
            prev_slope = slope
            if l_pin is None and ln_g >= 0.0:
                l_pin = l
            ln_g += slope * dl
        if eta == 0.0:
            assert l_turn is None and l_pin is None
            print(f"  [PASS] eta=0.000 (BKT rough): l_turn=None, L_pin=inf (irrelevant forever)")
        else:
            assert l_turn is not None and l_pin is not None
            L_pin = np.exp(l_pin) / Lambda0
            print(f"  [PASS] eta={eta:5.3f}: l_turn={l_turn:5.3f}, l_pin={l_pin:6.3f}, L_pin={L_pin:10.3e}")


# ==============================================================================
# SECTION 7: Non-Perturbative Monte Carlo Confirmation (FA-HMC + Discrete QSOS)
# ==============================================================================
def make_sg_kernel(Lx, Lt, Kx, Kt, alpha_loc, c_ld=0.0):
    qx = 2.0 * np.pi * np.fft.fftfreq(Lx)
    wt = 2.0 * np.pi * np.fft.rfftfreq(Lt)
    kx2 = 4.0 * np.sin(0.5 * qx)**2
    kt2 = 4.0 * np.sin(0.5 * wt)**2
    G = Kx * kx2[:, None] + Kt * kt2[None, :]
    if alpha_loc > 0.0:
        ld_fac = np.ones_like(qx)
        if c_ld > 0.0:
            ld_fac = 1.0 + c_ld * np.log(1.0 + 1.0 / np.maximum(np.abs(qx), 2.0 * np.pi / Lx))
        G = G + (2.0 * np.pi * alpha_loc) * ld_fac[:, None] * np.abs(wt)[None, :]
    return G


def scha_sg(Lx, Lt, Kx, Kt, alpha_loc, u, c_ld=0.0):
    G = make_sg_kernel(Lx, Lt, Kx, Kt, alpha_loc, c_ld)
    N = Lx * Lt
    wt = np.full(G.shape[1], 2.0)
    wt[0] = 1.0
    if Lt % 2 == 0:
        wt[-1] = 1.0
    mask = np.ones_like(G, dtype=bool)
    mask[0, 0] = False
    wt_m = np.broadcast_to(wt[None, :], G.shape)[mask]
    G_m = G[mask]
    c_p = (2.0 * np.pi)**2
    h2_0 = np.sum(wt_m / G_m) / N

    def f(lm):
        m2 = np.exp(lm)
        h2 = np.sum(wt_m / (G_m + m2)) / N
        return lm - np.log(u * c_p) + 0.5 * c_p * h2

    lm_sol = optimize.brentq(f, np.log(u * c_p) - 0.5 * c_p * h2_0 - 5.0, np.log(u * c_p) + 1.0)
    return np.exp(lm_sol), h2_0


def run_fahmc(Lx, Lt, Kx, Kt, alpha_loc, u, n_therm=300, n_meas=900, n_leap=10, c_ld=0.0, seed=42):
    rng = np.random.default_rng(seed)
    G0_inv = make_sg_kernel(Lx, Lt, Kx, Kt, alpha_loc, c_ld)
    N = Lx * Lt
    wt = np.full(G0_inv.shape[1], 2.0)
    wt[0] = 1.0
    if Lt % 2 == 0:
        wt[-1] = 1.0
    m2_scha, h2_free = scha_sg(Lx, Lt, Kx, Kt, alpha_loc, u, c_ld)
    m_prec2 = max(m2_scha, 0.3)
    M_k = G0_inv + m_prec2
    inv_M_k = 1.0 / M_k
    sqrt_M_k = np.sqrt(M_k)
    dt = 0.12 * (256.0 / max(N, 256.0))**0.25

    def action(h):
        hk = np.fft.rfft2(h)
        return 0.5 * np.sum(wt[None, :] * G0_inv * (hk.real**2 + hk.imag**2)) / N - u * np.sum(np.cos(2.0 * np.pi * h))

    def grad_action(h):
        hk = np.fft.rfft2(h)
        return np.fft.irfft2(G0_inv * hk, s=(Lx, Lt)) + 2.0 * np.pi * u * np.sin(2.0 * np.pi * h)

    h = np.zeros((Lx, Lt))
    acc = 0
    w2_list, gq_list = [], []
    for step in range(n_therm + n_meas):
        z = rng.standard_normal((Lx, Lt))
        p = np.fft.irfft2(sqrt_M_k * np.fft.rfft2(z), s=(Lx, Lt))
        pk = np.fft.rfft2(p)
        H0 = action(h) + 0.5 * np.sum(wt[None, :] * inv_M_k * (pk.real**2 + pk.imag**2)) / N
        h_new, p_new = h.copy(), p.copy()
        g = grad_action(h_new)
        p_new -= 0.5 * dt * g
        for il in range(n_leap):
            h_new += dt * np.fft.irfft2(inv_M_k * np.fft.rfft2(p_new), s=(Lx, Lt))
            g = grad_action(h_new)
            p_new -= (dt if il < n_leap - 1 else 0.5 * dt) * g
        pk_new = np.fft.rfft2(p_new)
        dH = (action(h_new) + 0.5 * np.sum(wt[None, :] * inv_M_k * (pk_new.real**2 + pk_new.imag**2)) / N) - H0
        if dH <= 0.0 or rng.random() < np.exp(-dH):
            h = h_new
            if step >= n_therm:
                acc += 1
        if step >= n_therm:
            w2_list.append(np.mean((h - np.mean(h))**2))
            hk = np.fft.rfft2(h)
            gq_list.append((hk[1, 0].real**2 + hk[1, 0].imag**2) / N)

    def stats(arr):
        blocks = np.array_split(np.array(arr), 8)
        bm = np.array([np.mean(b) for b in blocks])
        return np.mean(bm), np.std(bm, ddof=1) / np.sqrt(8)

    w2_m, w2_e = stats(w2_list)
    gq_m, gq_e = stats(gq_list)
    m2_eff = 1.0 / gq_m - Kx * 4.0 * np.sin(np.pi / Lx)**2
    m2_err = gq_e / (gq_m**2)
    return w2_m, w2_e, h2_free, m2_eff, m2_err, m2_scha, acc / n_meas


def run_discrete_qsos(Lx, Lt, E_s, K_tau, alpha_loc, n_therm=300, n_meas=900, seed=123):
    rng = np.random.default_rng(seed)
    h = np.zeros((Lx, Lt), dtype=np.int64)
    dt = np.arange(Lt)
    D = np.zeros(Lt)
    D[1:] = 2.0 * alpha_loc * (np.pi / Lt)**2 / np.sin(np.pi * dt[1:] / Lt)**2
    D_sum = np.sum(D)
    D_mat = np.array([np.roll(D, t) for t in range(Lt)])
    C = np.zeros((Lx, Lt), dtype=np.float64)
    w2_samples, step_samples = [], []
    for sweep in range(n_therm + n_meas):
        for x in range(Lx):
            xp, xm = (x + 1) % Lx, (x - 1) % Lx
            hx, hxp, hxm, Cx = h[x], h[xp], h[xm], C[x]
            for t in range(Lt):
                dh = 1 if rng.random() < 0.5 else -1
                h0 = hx[t]
                h1 = h0 + dh
                dS_x = E_s * (abs(h1 - hxp[t]) + abs(h1 - hxm[t]) - abs(h0 - hxp[t]) - abs(h0 - hxm[t]))
                tp, tm = (t + 1) % Lt, (t - 1) % Lt
                dS_t = 0.5 * K_tau * ((h1 - hx[tp])**2 + (h1 - hx[tm])**2 - (h0 - hx[tp])**2 - (h0 - hx[tm])**2)
                dS_o = dh * (D_sum * h0 - Cx[t]) + 0.5 * D_sum if alpha_loc > 0.0 else 0.0
                dS = dS_x + dS_t + dS_o
                if dS <= 0.0 or rng.random() < np.exp(-dS):
                    hx[t] = h1
                    if alpha_loc > 0.0:
                        Cx += dh * D_mat[t]
        if sweep >= n_therm:
            w2_samples.append(np.mean((h - np.mean(h))**2))
            step_samples.append(np.mean(np.abs(np.roll(h, -1, axis=0) - h)))
    blocks = np.array_split(np.array(w2_samples), 8)
    bm = np.array([np.mean(b) for b in blocks])
    return np.mean(bm), np.std(bm, ddof=1) / np.sqrt(8), np.mean(step_samples)


def verify_section_7():
    print("\n" + "=" * 78)
    print("SECTION 7: Non-Perturbative Monte Carlo Confirmation (FA-HMC + Discrete QSOS)")
    print("=" * 78)
    # 7a. FA-HMC on (1+1)D dissipative sine-Gordon (Kx = Kt = 1.0 < K_c = pi/2, u = 0.25)
    print("  7a. FA-HMC on (1+1)D dissipative sine-Gordon (Kx=Kt=1.0 < K_c=1.571, u=0.25):")
    res_hmc = {}
    for label, alpha, c_ld in [
        ("Dissipationless (alpha=0, BKT rough)",         0.0,  0.0),
        ("Sub-threshold pure Ohmic (alpha=0.45 < 1)",    0.45, 0.0),
        ("Sub-threshold Ohmic+Landau (alpha=0.25,c=1)",  0.25, 1.0),
    ]:
        print(f"    -- {label} --")
        w2_vals, m2_vals = [], []
        for L in [8, 16, 32, 48]:
            Lt = 64 if alpha > 0 else L
            w2, w2e, h2f, m2, m2e, m2s, acc = run_fahmc(L, Lt, 1.0, 1.0, alpha, 0.25, c_ld=c_ld)
            assert acc > 0.85, f"Low HMC acceptance {acc}"
            w2_vals.append((L, w2, w2e, h2f))
            m2_vals.append((L, m2, m2e))
            print(f"       L={L:2d}, Lt={Lt:2d}: W^2={w2:.4f}+/-{w2e:.4f} (free {h2f:.4f}) | m_eff^2={m2:+.4f}+/-{m2e:.4f} (SCHA {m2s:.4f}) | acc={acc:.2f}")
        res_hmc[(alpha, c_ld)] = (w2_vals, m2_vals)

    # Assert strict logarithmic growth at alpha=0 vs saturation & positive pinning mass at sub-threshold alpha > 0!
    w2_0 = [x[1] for x in res_hmc[(0.0, 0.0)][0]]
    assert w2_0[3] > w2_0[2] > w2_0[1] > w2_0[0] and (w2_0[3] - w2_0[0]) > 0.22
    for key in [(0.45, 0.0), (0.25, 1.0)]:
        w2_d = res_hmc[key][0]
        m2_d = res_hmc[key][1]
        # Bounded W^2 strictly below free-field value at L=48, and > 3.5 sigma positive pinning mass at L=32 and L=48!
        assert w2_d[3][1] < w2_d[3][3] - 0.04 and abs(w2_d[3][1] - w2_d[0][1]) < 0.03
        assert m2_d[2][1] > 4.0 * m2_d[2][2] and m2_d[3][1] > 3.5 * m2_d[3][2]
    print("  [PASS] FA-HMC confirms BKT rough at alpha=0 vs smooth pinned facet at sub-threshold alpha < 1")

    # 7b. Exact Metropolis MC on discrete integer-height (1+1)D QSOS (E_s = K_tau = 0.45)
    print("\n  7b. Discrete integer-height (1+1)D QSOS Monte Carlo (E_s=0.45, K_tau=0.45):")
    res_qsos = {}
    for label, alpha in [
        ("Dissipationless (alpha=0, rough)",       0.0),
        ("Sub-threshold Ohmic (alpha=0.35 < 1)",   0.35),
        ("Super-threshold Ohmic (alpha=1.20 > 1)", 1.20),
    ]:
        print(f"    -- {label} --")
        rows = []
        for L in [8, 16, 24]:
            Lt = 24 if alpha > 0 else L
            w2, err, nst = run_discrete_qsos(L, Lt, 0.45, 0.45, alpha, n_therm=300, n_meas=900)
            rows.append((L, w2, err, nst))
            print(f"       L={L:2d}, Lt={Lt:2d}: W^2={w2:.4f}+/-{err:.4f} | <|dh/dx|>={nst:.4f}")
        res_qsos[alpha] = rows

    # Assert growth of W^2(L) at alpha=0 vs saturation at alpha=0.35 < 1 and alpha=1.20 > 1!
    assert res_qsos[0.0][2][1] > res_qsos[0.0][1][1] > res_qsos[0.0][0][1]
    assert (res_qsos[0.0][2][1] - res_qsos[0.0][0][1]) > 0.20
    assert abs(res_qsos[0.35][2][1] - res_qsos[0.35][1][1]) < 0.04 and res_qsos[0.35][2][1] < 0.5 * res_qsos[0.0][2][1]
    assert res_qsos[1.20][2][1] < 0.05
    print("  [PASS] Discrete integer-height QSOS confirms rough (alpha=0) vs smooth (alpha=0.35 < 1 and 1.20)")


if __name__ == "__main__":
    verify_section_1()
    verify_section_2()
    verify_section_3()
    Ups_inf = verify_section_4()
    verify_section_5(Ups_inf)
    verify_section_6()
    verify_section_7()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t_start:.1f}s")
    print("=" * 78)
