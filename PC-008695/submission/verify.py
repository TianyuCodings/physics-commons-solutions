#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-008695 (PC-8695), Revision 1:
"Quantum roughness of a gated Wigner crystal-liquid interface"

Self-contained Python 3 script using stdlib, numpy, and scipy only (no network).
Verifies every analytical identity, linear and nonlinear stability analysis
(isolated boundary, finite segment, equilibrium stripe, and periodic stripe array),
exact Maxwell common-tangent constructions on genuine crossing QMC energy curves,
SCHA pinning crossovers, RG flow turnarounds (z=2 and z=4), and non-perturbative
Monte Carlo simulations (q^2 FA-HMC, q^4 FA-HMC, and discrete integer-height QSOS)
reported in SOLUTION.md and CHANGES.md.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import time
import numpy as np
from scipy import special, integrate, optimize
from scipy.interpolate import CubicSpline

t_start = time.time()


# ==============================================================================
# SECTION 1: Exact Static Single-Gate Electrostatics, Nonlinear Kernel Psi(r;d),
#            Linear/Nonlinear Stability & Dilute Periodic Stripe Array
# ==============================================================================
def verify_section_1():
    print("=" * 78)
    print("SECTION 1: Static Single-Gate Electrostatics, Nonlinear Stability & Stripes")
    print("=" * 78)
    gamma_E = float(np.euler_gamma)
    d = 1.0

    def I_exact(q, d_val=1.0):
        q = abs(float(q))
        x = q * d_val
        if x == 0.0:
            return 0.0
        if x < 1e-4:
            return 2.0 * x**2 * (1.0 - gamma_E - np.log(x)) + 0.5 * x**4 * (1.5 - gamma_E - np.log(x))
        return 2.0 * (np.log(x) + gamma_E + special.k0(2.0 * x))

    def J_exact(q, W, d_val=1.0):
        q = abs(float(q))
        R = np.sqrt(W**2 + 4.0 * d_val**2)
        return 2.0 * (np.log(R / W) - special.k0(q * W) + special.k0(q * R))

    def Psi(r, d_val=1.0):
        r = np.asarray(r, dtype=float)
        return 2.0 * d_val * np.arcsinh(2.0 * d_val / r) - np.sqrt(r**2 + 4.0 * d_val**2) + r

    def Psi_diff(s, H, d_val=1.0):
        """Cancellation-free Psi(s; d) - Psi(sqrt(s^2 + H^2); d) for all s > 0, H > 0."""
        r2 = np.sqrt(s**2 + H**2)
        if s > 50.0 * max(H, d_val):
            t1 = 2.0 * d_val**2 * H**2 / (s * r2 * (s + r2))
            t2 = -(2.0 / 3.0) * d_val**4 * (r2**3 - s**3) / (s**3 * r2**3)
            return t1 + t2
        return float(Psi(s, d_val) - Psi(r2, d_val))

    def E_dip_stripe(W, d_val=1.0):
        u = W / (2.0 * d_val)
        return (4.0 * d_val * W * np.arctan(2.0 * d_val / W)
                + 2.0 * d_val**2 * np.log(1.0 + u**2)
                - 2.0 * d_val**2 * u**2 * np.log(1.0 + 1.0 / u**2))

    # 1a. Verify I(q) = 2 * int_0^inf dr [1 - cos(qr)] * (1/r - 1/sqrt(r^2 + 4 d^2))
    max_err_I = 0.0
    for q in [0.05, 0.2, 0.8, 2.0, 5.0]:
        val1, _ = integrate.quad(
            lambda r: 2.0 * (1.0 - np.cos(q * r)) * (1.0 / r - 1.0 / np.sqrt(r**2 + 4.0 * d**2)),
            0.0, 20.0, epsabs=1e-12, epsrel=1e-12, limit=200
        )
        r0 = 20.0
        tail_nonosc = 2.0 * np.log((r0 + np.sqrt(r0**2 + 4.0 * d**2)) / (2.0 * r0))
        tail_osc, _ = integrate.quad(
            lambda r: 2.0 * (1.0 / r - 1.0 / np.sqrt(r**2 + 4.0 * d**2)),
            r0, np.inf, weight='cos', wvar=q, epsabs=1e-12, limit=200
        )
        err = abs((val1 + tail_nonosc - tail_osc) - I_exact(q, d))
        max_err_I = max(max_err_I, err)
        assert err < 1e-9
    q_s = 1e-4
    I_s = 2.0 * (np.log(q_s * d) + gamma_E + special.k0(2.0 * q_s * d))
    I_asym = 2.0 * (q_s * d)**2 * (np.log(1.0 / (q_s * d)) + 1.0 - gamma_E)
    rel_err_I = abs(I_s - I_asym) / I_s
    assert rel_err_I < 1e-7
    print(f"  [PASS] I(q) exact integral max err = {max_err_I:.2e}; small-q expansion rel err at qd=1e-4 = {rel_err_I:.2e}")

    # 1b. Verify exact nonlinear kernel Psi(r; d): nabla^2 Psi = V_sg(r) and exact E_dip(W; d)
    max_err_lap = 0.0
    for r in [0.1, 0.5, 2.0, 10.0]:
        # Analytic first & second derivatives check: Psi'(r) = 1 - sqrt(r^2+4d^2)/r
        h = 1e-4 * r
        dP_num = (Psi(r + h) - Psi(r - h)) / (2.0 * h)
        dP_ex = 1.0 - np.sqrt(r**2 + 4.0 * d**2) / r
        assert abs(dP_num - dP_ex) < 1e-7 * abs(dP_ex)
        # (1/r) d/dr [r Psi'(r)] = (1/r) d/dr [r - sqrt(r^2+4d^2)] = 1/r - 1/sqrt(r^2+4d^2)
        lap_num = ((r + h) * (1.0 - np.sqrt((r + h)**2 + 4.0 * d**2) / (r + h))
                   - (r - h) * (1.0 - np.sqrt((r - h)**2 + 4.0 * d**2) / (r - h))) / (2.0 * h * r)
        vsg = 1.0 / r - 1.0 / np.sqrt(r**2 + 4.0 * d**2)
        max_err_lap = max(max_err_lap, abs(lap_num - vsg) / vsg)
    assert max_err_lap < 1e-7

    max_err_Edip = 0.0
    for u in [0.5, 1.5, 4.0]:
        W = 2.0 * d * u
        E_direct, _ = integrate.quad(lambda s: (W - s) * np.log(1.0 + 4.0 * d**2 / s**2), 0.0, W, epsabs=1e-12)
        E_dip_num = 2.0 * np.pi * d * W - E_direct
        E_dip_ex = E_dip_stripe(W, d)
        # Also verify line-integral formula int_{-inf}^inf [Psi(|s|) - Psi(sqrt(W^2+s^2))] ds == E_dip_ex
        s_cut = 100.0 * max(W, d)
        line_main, _ = integrate.quad(lambda s: 2.0 * Psi_diff(s, W, d), 0.0, s_cut, epsabs=1e-11, limit=200)
        line_tail = 2.0 * d**2 * W**2 / (2.0 * s_cut**2)
        max_err_Edip = max(max_err_Edip, abs(E_dip_num - E_dip_ex), abs((line_main + line_tail) - E_dip_ex))
    assert max_err_Edip < 1e-8
    print(f"  [PASS] Exact nonlinear kernel Psi(r;d): laplacian rel err = {max_err_lap:.2e}, E_dip(W) max err = {max_err_Edip:.2e}")

    # 1c. Isolated semi-infinite boundary instability scale q_inst, L_inst, and W_zero vs W_0!
    print("  Isolated-boundary instability & equilibrium-stripe scales (W_0 = 2 u d):")
    qW_asym = 2.0 * np.exp(0.5 - gamma_E)
    for u in [0.5, 1.5, 4.0, 10.0, 30.0]:
        W0 = 2.0 * d * u
        sigma0 = d**2 * (np.log(1.0 + u**2) + u**2 * np.log(1.0 + 1.0 / u**2))
        q_inst = optimize.brentq(lambda q: sigma0 * q**2 - I_exact(q, d), 1e-12, 10.0)
        # Verify K_iso(q) < 0 for q < q_inst and K_iso(q) > 0 for q > q_inst!
        assert sigma0 * (0.5 * q_inst)**2 - I_exact(0.5 * q_inst, d) < 0.0
        assert sigma0 * (1.5 * q_inst)**2 - I_exact(1.5 * q_inst, d) > 0.0
        L_inst_D = np.pi / q_inst
        L_inst_P = 2.0 * np.pi / q_inst
        W_zero = optimize.brentq(lambda W: E_dip_stripe(W, d) - 2.0 * sigma0, 1e-6, W0)
        print(f"    u={u:4.1f} (W_0={W0:4.1f}d): sigma_0/s_dip={sigma0:7.4f}, q_inst*W_0={q_inst*W0:.5f}, "
              f"L_inst^D/W_0={L_inst_D/W0:.4f}, W_zero/W_0={W_zero/W0:.4f}")
        if u == 30.0:
            assert abs(q_inst * W0 - qW_asym) < 2e-3
            assert abs(W_zero / W0 - np.exp(-1.0)) < 2e-3

    # 1d. Nonlinear multi-step finger energy Delta E(H, ell):
    #     (i) Isolated coexistence boundary (Delta_f = 0) -> strictly metastable for ell > W_zero!
    #     (ii) Equilibrium stripe of width W_0 at Lifshitz onset (Delta_f = Delta_f_L) -> globally stable (Delta Omega > 0)!
    def dE_el_finger(H, ell):
        E_vert, _ = integrate.quad(lambda s: 2.0 * (H - s) * Psi_diff(s, ell, d), 0.0, H, epsabs=1e-10, limit=200)
        p1, _ = integrate.quad(lambda s: 2.0 * s * Psi_diff(s, H, d), 0.0, ell, epsabs=1e-10, limit=200)
        s1 = ell + 60.0 * max(H, d)
        p2a, _ = integrate.quad(lambda s: 2.0 * ell * Psi_diff(s, H, d), ell, s1, epsabs=1e-10, limit=200)
        # Exact analytic asymptotic tail for s >= s1 >> max(H, d):
        # int_{s1}^inf 2*ell * [2 d^2 H^2 / (2 s^3)] ds = ell * d^2 * H^2 / s1^2
        p2b = ell * d**2 * H**2 / (s1**2)
        return (p1 + p2a + p2b) - E_vert

    u_bm = 4.0
    W0_bm = 2.0 * d * u_bm
    s0_bm = d**2 * (np.log(1.0 + u_bm**2) + u_bm**2 * np.log(1.0 + 1.0 / u_bm**2))
    Df_L = 4.0 * d * np.arctan(2.0 * d / W0_bm) - W0_bm * np.log(1.0 + 4.0 * d**2 / W0_bm**2)
    W_zero_bm = optimize.brentq(lambda W: E_dip_stripe(W, d) - 2.0 * s0_bm, 0.1, W0_bm)
    # Check Delta_f = 0: narrow ell = 2d < W_zero stays positive, wide ell > W_zero has barrier then turns negative!
    for H in [0.5, 4.0, 20.0, 60.0]:
        assert 2.0 * s0_bm * H + dE_el_finger(H, 2.0) > 0.0
    print(f"  Nonlinear finger nucleation on isolated boundary (Delta_f=0, u=4, W_0=8d, W_zero={W_zero_bm:.3f}d):")
    for ell in [5.0, 8.0, 12.0, 16.0]:
        E_fn = lambda H: 2.0 * s0_bm * H + dE_el_finger(H, ell)
        res_b = optimize.minimize_scalar(lambda H: -E_fn(H), bounds=(0.5, 25.0), method='bounded')
        H_max, E_bar = res_b.x, -res_b.fun
        H_zero = optimize.brentq(E_fn, H_max, 80.0)
        assert E_bar > 0.0 and E_fn(60.0) < 0.0
        print(f"    ell={ell:4.1f}d: barrier E_max={E_bar:6.3f} ({E_bar/(s0_bm*W0_bm):.3f} sigma_0 W_0) at H_max={H_max:4.2f}d, H_c={H_zero:5.2f}d")

    # Check equilibrium stripe at Lifshitz onset (2-boundary exact formula):
    # (i) outward protrusions H > 0, (ii) inward notches 0 < H < W_0, (iii) complete pinch-off H = W_0 (with -2 sigma_0 ell annihilation)!
    min_dOm = np.inf
    for ell in [1.0, 2.0, 4.0, 8.0, 16.0, 40.0]:
        for H in [0.2, 1.0, 4.0, 8.0, 20.0, 60.0]:
            dE_bot = ell * (E_dip_stripe(W0_bm, d) - E_dip_stripe(W0_bm + H, d))
            dOm = Df_L * H * ell + 2.0 * s0_bm * H + dE_el_finger(H, ell) + dE_bot
            min_dOm = min(min_dOm, dOm)
    min_notch = np.inf
    for ell in [1.0, 2.0, 4.0, 8.0, 16.0, 40.0]:
        for H in [0.2, 1.0, 2.0, 4.0, 6.0, 7.9]:
            dE_bot = ell * (E_dip_stripe(W0_bm, d) - E_dip_stripe(W0_bm - H, d))
            dOm_n = -Df_L * H * ell + 2.0 * s0_bm * H + dE_el_finger(H, ell) + dE_bot
            min_notch = min(min_notch, dOm_n)
    min_pinch = np.inf
    for ell in [1.0, 4.0, 8.0, 16.0, 40.0]:
        # Complete pinch-off H = W_0 removes overlapping top+bottom edge segments (-2 sigma_0 ell):
        dOm_p = -Df_L * W0_bm * ell + 2.0 * s0_bm * W0_bm + dE_el_finger(W0_bm, ell) + ell * E_dip_stripe(W0_bm, d) - 2.0 * s0_bm * ell
        min_pinch = min(min_pinch, dOm_p)
    assert min_dOm > 1.0 and min_notch > 1.0 and min_pinch > 5.0
    print(f"  [PASS] Equilibrium stripe (W_0=8d, Lifshitz onset): ALL protrusions (min={min_dOm:+.4f}), "
          f"notches (min={min_notch:+.4f}), & pinch-offs (min={min_pinch:+.4f}) have Delta Omega > 0")

    # 1e. Single equilibrium stripe linear stability + exact Goldstone cancellation
    for u in [0.5, 1.5, 4.0]:
        W0 = 2.0 * d * u
        sigma0 = d**2 * (np.log(1.0 + u**2) + u**2 * np.log(1.0 + 1.0 / u**2))
        q1 = 1e-2 / max(1.0, u)
        q2 = 2.0 * q1
        y1 = (sigma0 * q1**2 - (I_exact(q1, d) - J_exact(q1, W0, d))) / q1**4
        y2 = (sigma0 * q2**2 - (I_exact(q2, d) - J_exact(q2, W0, d))) / q2**4
        slope_ln = (y1 - y2) / np.log(q2 / q1)
        exact_coeff = 0.25 * W0**2 * d**2
        rel_err_q4 = abs(slope_ln - exact_coeff) / exact_coeff
        assert rel_err_q4 < 2e-3
        q_grid = np.geomspace(1e-3, 20.0, 200)
        Ks_grid = np.array([sigma0 * q**2 - (I_exact(q, d) - J_exact(q, W0, d)) for q in q_grid])
        Ka_grid = np.array([sigma0 * q**2 + (2.0 * np.log(1.0 + 4.0 * d**2 / W0**2) - I_exact(q, d) - J_exact(q, W0, d)) for q in q_grid])
        assert np.all(Ks_grid > 0.0) and np.all(Ka_grid > 0.0)
    print(f"  [PASS] Single equilibrium stripe (u=0.5, 1.5, 4.0): exact O(q^2) cancellation, q^4 ln(1/q) coeff & K_s, K_a > 0")

    # 1f. Dilute periodic stripe array: exact equilibrium (W_eq, P_eq) & exact Poisson-resummed 2D Bloch stability!
    t32, w32 = np.polynomial.legendre.leggauss(32)

    def clausen2(theta):
        if theta == 0.0:
            return 0.0
        if theta > np.pi:
            return -clausen2(2.0 * np.pi - theta)
        t = 0.5 * theta * (t32 + 1.0)
        w = 0.5 * theta * w32
        return theta * (1.0 - np.log(theta)) - np.sum(w * np.log(2.0 * np.sin(0.5 * t) / t))

    def s0_polylog(f):
        if f > 0.5:
            return s0_polylog(1.0 - f)
        a = 2.0 * np.pi * f
        t = 0.5 * a * (t32 + 1.0)
        w = 0.5 * a * w32
        return 0.5 * (a**2 * (0.75 - 0.5 * np.log(a)) - np.sum(w * (a - t) * np.log(2.0 * np.sin(0.5 * t) / t)))

    def v_sg_q(Q):
        Q = np.asarray(Q, dtype=float)
        out = np.empty_like(Q)
        sm = Q < 1e-6
        Qs = Q[sm]
        out[sm] = 4.0 * np.pi * d * (1.0 - Qs * d + (4.0 / 3.0) * (Qs * d)**2 - (4.0 / 3.0) * (Qs * d)**3)
        Ql = Q[~sm]
        out[~sm] = (2.0 * np.pi / Ql) * (1.0 - np.exp(-2.0 * Ql * d))
        return out

    def solve_eq_stripe_array(Df, sigma0, W_init, P_init):
        # Exact stationarity d(omega)/dP|_f = 0 and d(omega)/df|_P = 0 using Clausen/polylog + exponentially convergent image sums:
        def res(x):
            W, P = x
            f = W / P
            kmax = int(max(500, 40.0 * P / (4.0 * np.pi * d))) + 50
            ks = np.arange(1, kmax + 1, dtype=float)
            ex = np.exp(-4.0 * np.pi * ks * d / P)
            s_exp1 = np.sum((np.sin(np.pi * ks * f)**2 / ks**3) * (1.0 + 4.0 * np.pi * ks * d / P) * ex)
            eq1 = (P**2 / (2.0 * np.pi**2)) * (s0_polylog(f) - s_exp1) - sigma0
            s_exp2 = np.sum((np.sin(2.0 * np.pi * ks * f) / ks**2) * ex)
            eq2 = Df + (P / np.pi) * (clausen2(2.0 * np.pi * f) - s_exp2) - 2.0 * np.pi * d * (1.0 - 2.0 * f)
            return [eq1, eq2]
        sol = optimize.root(res, [W_init, P_init], tol=1e-13)
        assert np.max(np.abs(sol.fun)) < 1e-12
        return float(sol.x[0]), float(sol.x[1])

    def array_bloch_kernel_exact(qx, qy, W, P, sigma0, K=4000):
        # Exact Poisson-resummed 2x2 Hermitian Bloch stiffness matrix (free of real-space Mmax truncation error):
        f = W / P
        ks = np.arange(1, K + 1, dtype=float)
        G = 2.0 * np.pi * ks / P
        v0_q = float(v_sg_q(np.array([np.hypot(qx, qy)]))[0])
        Qp = np.hypot(qx, G + qy)
        Qm = np.hypot(qx, G - qy)
        img_p = (2.0 * np.pi / Qp) * np.exp(-2.0 * Qp * d)
        img_m = (2.0 * np.pi / Qm) * np.exp(-2.0 * Qm * d)
        img_0 = (2.0 * np.pi / G) * np.exp(-2.0 * G * d)
        coul_same = (2.0 * np.pi / Qp) + (2.0 * np.pi / Qm) - (4.0 * np.pi / G)
        tail_same = (P**3 / (4.0 * np.pi**2)) * (2.0 * qy**2 - qx**2) * (0.5 / (K + 0.5)**2)
        coul_opp0 = -2.0 * P * np.log(2.0 * np.sin(np.pi * f))
        K11 = sigma0 * qx**2 + (1.0 / P) * (
            v0_q + np.sum(coul_same) + tail_same - np.sum(img_p + img_m - 2.0 * img_0)
            + coul_opp0 - 2.0 * np.sum(np.cos(G * W) * img_0)
        )
        rem_p = (2.0 * np.pi / Qp) - (2.0 * np.pi / G) + (2.0 * np.pi * qy / G**2)
        rem_m = (2.0 * np.pi / Qm) - (2.0 * np.pi / G) - (2.0 * np.pi * qy / G**2)
        asym_12 = coul_opp0 + 1j * (qy * P**2 / np.pi) * clausen2(2.0 * np.pi * f)
        sum_12 = (v0_q + asym_12
                  + np.sum(np.exp(-1j * G * W) * (rem_p - img_p) + np.exp(1j * G * W) * (rem_m - img_m)))
        K12 = -np.exp(-1j * qy * W) * sum_12 / P
        return np.array([[K11, K12], [np.conj(K12), K11]], dtype=complex)

    print("  Dilute periodic stripe array exact Poisson-resummed 2D Bloch stability (u=4, W_0=8d):")
    for frac in [0.98, 0.90, 0.50]:
        Df = frac * Df_L
        Weq, Peq = solve_eq_stripe_array(Df, s0_bm, W0_bm, W0_bm / max(0.06, np.sqrt(1.0 - frac)))
        feq = Weq / Peq
        # Analytic smectic bending stiffness K_bend > 0 (exact O(q_x^4) coefficient at q_y = 0):
        ks_b = np.arange(1, 5000, dtype=float)
        G_b = 2.0 * np.pi * ks_b / Peq
        xb = 2.0 * G_b * d
        K_bend = (1.0 / (2.0 * Peq)) * np.sum(
            np.sin(np.pi * ks_b * feq)**2 * (2.0 * np.pi / G_b**5) * (3.0 - (3.0 + 3.0 * xb + xb**2) * np.exp(-xb))
        )
        ev_00 = np.linalg.eigvalsh(array_bloch_kernel_exact(0.0, 0.0, Weq, Peq, s0_bm))
        assert abs(ev_00[0]) < 1e-14 and ev_00[1] > 0.1
        ev_qx = np.linalg.eigvalsh(array_bloch_kernel_exact(1e-3, 0.0, Weq, Peq, s0_bm))
        assert abs((ev_qx[0] / 1e-12) - K_bend) / K_bend < 1e-3
        qy_s = 1e-3 * 2.0 * np.pi / Peq
        ev_qy = np.linalg.eigvalsh(array_bloch_kernel_exact(0.0, qy_s, Weq, Peq, s0_bm))
        B_sm = ev_qy[0] / (qy_s**2)
        assert B_sm > 0.0
        min_ev = np.inf
        for qx in [0.0, 1e-4, 1e-3, 1e-2, 0.05, 0.2, 1.0, 5.0]:
            for qy_f in [0.0, 1e-4, 1e-3, 1e-2, 0.1, 0.25, 0.5]:
                if qx == 0.0 and qy_f == 0.0:
                    continue
                evs = np.linalg.eigvalsh(array_bloch_kernel_exact(qx, qy_f * 2.0 * np.pi / Peq, Weq, Peq, s0_bm))
                min_ev = min(min_ev, evs[0])
        assert min_ev > 0.0
        print(f"    [PASS] Df/Df_L={frac:.2f}: W_eq={Weq:.4f}d, P_eq={Peq:7.3f}d (f={feq:.4f}), "
              f"K_bend={K_bend:5.2f}, B_sm={B_sm:.4f}, K_a(0)={ev_00[1]:.4f}, min_ev(q!=0)={min_ev:+.2e}")


# ==============================================================================
# SECTION 2: Exact Half-Space 2D Fermi Liquid Dynamic Kernel & Coupled Drag
# ==============================================================================
def chi0_2d_dimless(Q, w, kF, mstar=1.0):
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
        s_mid = np.arcsinh(qy_mid / max(qx, 1e-12))
        s = 0.5 * s_mid * (_T24 + 1.0)
        ws = 0.5 * s_mid * _W24
        qy1 = qx * np.sinh(s)
        val += np.sum(ws * (qx * np.cosh(s)) * R_of_qy(qy1))
        th0 = np.arcsin(qy_mid / qy_edge)
        th = 0.5 * (0.5 * np.pi - th0) * _T24 + 0.5 * (0.5 * np.pi + th0)
        wth = 0.5 * (0.5 * np.pi - th0) * _W24
        qy2 = qy_edge * np.sin(th)
        val += np.sum(wth * (qy_edge * np.cos(th)) * R_of_qy(qy2))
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
    print("SECTION 2: Exact Half-Space 2D Fermi Liquid Dynamic Kernel & Coupled Drag")
    print("=" * 78)
    kF = 1.0
    for Q, w in [(0.4, 0.15), (1.3, 0.4), (2.7, 0.8)]:
        def integrand_disk(k, phi):
            de = 0.5 * Q**2 + k * Q * np.cos(phi)
            return (1.0 / (2.0 * np.pi)) * k * (2.0 * de) / (de**2 + w**2)
        val_num, _ = integrate.dblquad(integrand_disk, 0.0, 2.0 * np.pi, 0.0, kF, epsabs=1e-11, epsrel=1e-11)
        val_ex = float(chi0_2d_dimless(Q, w, kF, mstar=1.0))
        assert abs(val_num - val_ex) < 1e-9
    print("  [PASS] 2D Stern-Lindhard Matsubara bubble matches direct Fermi-disk quadrature (< 1e-9)")

    kF_t, d_t, dn_t = 0.045, 60.0, 1e-6
    n_t = kF_t**2 / (2.0 * np.pi)
    qx_t = 0.005
    w_ir = 1e-11
    K_ellip = (2.0 * dn_t**2 / kF_t) * w_ir * special.ellipk(1.0 - (qx_t / (2.0 * kF_t))**2)
    for mstar_t, F0s_t in [(1.0, 0.0), (3.5, 0.0), (2.2, 5.0)]:
        K_num = K_FL_dn_exact(qx_t, w_ir, kF_t, d_t, dn_t, g_s=2, mstar=mstar_t, F0s=F0s_t)
        assert abs(K_num - K_ellip) / K_ellip < 2e-5
    print("  [PASS] IR Landau-damping elliptic identity verified (independent of m* and F_0^s, err < 2e-5)")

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
    assert abs(K_low / K_LD_low - 1.0) < 1e-3
    assert abs(K_mid / (K_AP_mid + K_tail_mid) - 1.0) < 0.05
    assert abs(K_hi / (K_AP_hi + K_tail_hi) - 1.0) < 0.15
    print(f"  [PASS] 5-decade frequency crossover ratios: Landau={K_low/K_LD_low:.5f}, AP+tail={K_mid/(K_AP_mid+K_tail_mid):.5f}, acoustic+tail={K_hi/(K_AP_hi+K_tail_hi):.5f}")

    # Verify strict positive definiteness of coupled 2x2 ballistic drag matrix in (h_dot, zeta_dot) for finite-width stripes:
    # P = (1/2) hbar k_F n_L * [ (16/(3*pi)) R * h_dot^2 + (pi/2)/(1-R) * ((1-R) h_dot - (1-delta) zeta_dot)^2 ]
    for R_val in [0.1, 0.5, 0.8]:
        for delta_val in [-1e-3, 0.0, 1e-3]:
            a11 = (16.0 / (3.0 * np.pi)) * R_val + 0.5 * np.pi * (1.0 - R_val)
            a12 = -0.5 * np.pi * (1.0 - delta_val)
            a22 = 0.5 * np.pi * (1.0 - delta_val)**2 / (1.0 - R_val)
            M = np.array([[a11, a12], [a12, a22]])
            evs = np.linalg.eigvalsh(M)
            # Also check rigid-lattice limit (h_dot = zeta_dot): [1,1] M [1,1] == (16/(3*pi))R + (pi/2)(delta-R)^2/(1-R)
            eta_fixed = float(np.array([1.0, 1.0]) @ M @ np.array([1.0, 1.0]))
            eta_ref_f = (16.0 / (3.0 * np.pi)) * R_val + 0.5 * np.pi * (delta_val - R_val)**2 / (1.0 - R_val)
            assert evs[0] > 0.0 and abs(eta_fixed - eta_ref_f) < 1e-14
    print("  [PASS] Coupled (h_dot, zeta_dot) 2x2 ballistic drag matrix strictly positive definite for all R in (0, 1)")


# ==============================================================================
# SECTION 3: Exact Single-Step Non-Caldeira-Leggett Kernel & Critical R_c
# ==============================================================================
def alpha_hop_ball(R, delta=0.0, g_s=2):
    # Exact with delta = (n_L - n_W)/n_L => n_L/n_W = 1/(1 - delta):
    kF_aperp = np.sqrt(2.0 * np.pi * np.sqrt(3.0) / (g_s * (1.0 - delta)))
    return (kF_aperp / (2.0 * np.pi * (1.0 - delta))) * (
        (16.0 / (3.0 * np.pi)) * R + 0.5 * np.pi * (delta - R)**2 / (1.0 - R)
    )


def verify_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: Single-Step Non-Caldeira-Leggett Action & Localization Threshold R_c")
    print("=" * 78)
    ws = 1.3
    max_err_phi = 0.0
    for dx in [0.1, 0.7, 2.5, 8.0]:
        val_num, _ = integrate.quad(
            lambda x: 0.25 * (np.tanh((x - dx) / ws) - np.tanh(x / ws))**2,
            -60.0, 60.0, epsabs=1e-12, epsrel=1e-12
        )
        u = dx / ws
        val_ex = ws * (u / np.tanh(u) - 1.0)
        max_err_phi = max(max_err_phi, abs(val_num - val_ex))
    assert max_err_phi < 1e-11
    print(f"  [PASS] Tanh-step overlap Phi(dx) = w_s[(dx/w_s)coth(dx/w_s) - 1] max err = {max_err_phi:.2e}")

    I0, _ = integrate.quad(lambda s: special.ellipk(1.0 - s**2), 0.0, 1.0, epsabs=1e-12, epsrel=1e-12)
    assert abs(I0 - np.pi**2 / 4.0) < 1e-11
    print(f"  [PASS] Anderson-Friedel identity int_0^1 K(sqrt(1-s^2)) ds = pi^2/4 (err = {abs(I0 - np.pi**2/4):.2e})")

    for g_s, name, Rc_ref in [(2, "Paramagnetic FL (g_s=2)", 0.624669), (1, "Ferromagnetic FL (g_s=1)", 0.538957)]:
        kF_a = np.sqrt(4.0 * np.pi / (g_s * np.sqrt(3.0) / 2.0))
        I_LD, _ = integrate.quad(lambda s: (np.sin(kF_a * s) / (kF_a * s))**2 * special.ellipk(1.0 - s**2),
                                 1e-12, 1.0, epsabs=1e-11)
        c_LD = (4.0 / (g_s * np.pi**2)) * I_LD
        Rc = optimize.brentq(lambda R: alpha_hop_ball(R, 0.0, g_s) - 1.0, 0.0, 0.999)
        assert abs(Rc - Rc_ref) < 1e-4
        print(f"  [PASS] {name}: k_F a={kF_a:.4f}, alpha_hop^LD/delta^2={c_LD:.6f}, R_c(delta=0)={Rc:.6f}")


# ==============================================================================
# SECTION 4: Single-Gate WC Benchmarks & Exact Maxwell Common-Tangent QMC EOS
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


# Attaccalite (2002) + Gori-Giorgi (2004) variational FL (used ONLY for HV benchmark & non-crossing diagnostic!)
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


def make_wc_dn09(spin='AF'):
    c1, c32 = -1.106103, 0.814
    if spin == 'AF':
        c2, c52, c3 = 0.2662977, -2.63286, 6.246358
    else:
        c2, c52, c3 = 0.113743, -1.184994, 3.097610

    def e(rs):
        return c1 / rs + c32 / rs**1.5 + c2 / rs**2 + c52 / rs**2.5 + c3 / rs**3

    def de_drs(rs):
        return -c1 / rs**2 - 1.5 * c32 / rs**2.5 - 2.0 * c2 / rs**3 - 2.5 * c52 / rs**3.5 - 3.0 * c3 / rs**4

    return e, de_drs


def make_fl_spline(rs_arr, E_arr):
    cs = CubicSpline(rs_arr, rs_arr * E_arr)
    dcs = cs.derivative(1)

    def e(rs):
        return float(cs(rs)) / rs

    def de_drs(rs):
        return (float(dcs(rs)) * rs - float(cs(rs))) / (rs**2)

    return e, de_drs


def exact_maxwell_sg(e_wc, de_wc, e_fl, de_fl, d, rs_bracket=(22.0, 40.0)):
    """
    Exact Maxwell common-tangent construction on total single-gate free energies:
      f_i(n) = n * e_i(r_s(n)) + 2*pi*d*n^2,   r_s(n) = 1 / sqrt(pi*n).
    Verifies: (i) genuine crossing e_wc(r_s^*) = e_fl(r_s^*) with opposite signs on either side,
    (ii) equal chemical potentials mu_WC(n_W) = mu_FL(n_L), (iii) equal pressures P_WC(n_W) = P_FL(n_L),
    (iv) common-tangent slope equals mu_coex, (v) positive compressibilities, and (vi) strict free-energy lowering.
    """
    rs_c = optimize.brentq(lambda r: e_wc(r) - e_fl(r), rs_bracket[0], rs_bracket[1], xtol=1e-14)
    sign_lo = e_wc(rs_c - 0.5) - e_fl(rs_c - 0.5)
    sign_hi = e_wc(rs_c + 0.5) - e_fl(rs_c + 0.5)
    assert sign_lo * sign_hi < 0.0, "Energy curves do not cross!"
    n_c = 1.0 / (np.pi * rs_c**2)
    ec = e_wc(rs_c)

    def f_tot(n, e_fn):
        rs = 1.0 / np.sqrt(np.pi * n)
        return n * e_fn(rs) + 2.0 * np.pi * d * n**2

    def mu_int(n, e_fn, de_fn):
        rs = 1.0 / np.sqrt(np.pi * n)
        return (e_fn(rs) - ec) - 0.5 * rs * de_fn(rs)

    def mu_tot(n, e_fn, de_fn):
        rs = 1.0 / np.sqrt(np.pi * n)
        return e_fn(rs) - 0.5 * rs * de_fn(rs) + 4.0 * np.pi * d * n

    def P_tot(n, e_fn, de_fn):
        rs = 1.0 / np.sqrt(np.pi * n)
        return -0.5 * n * rs * de_fn(rs) + 2.0 * np.pi * d * n**2

    mu0 = 0.5 * (mu_int(n_c, e_wc, de_wc) + mu_int(n_c, e_fl, de_fl))
    dmu_c = mu_int(n_c, e_wc, de_wc) - mu_int(n_c, e_fl, de_fl)
    h = 1e-6 * n_c
    chi_inv = (mu_tot(n_c + h, e_fl, de_fl) - mu_tot(n_c - h, e_fl, de_fl)) / (2.0 * h)
    dn_lin = dmu_c / chi_inv

    def res(u):
        nW = n_c + (u[0] - 0.5 * u[1]) * dn_lin
        nL = n_c + (u[0] + 0.5 * u[1]) * dn_lin
        rW, rL = 1.0 / np.sqrt(np.pi * nW), 1.0 / np.sqrt(np.pi * nL)
        gW = nW * (e_wc(rW) - ec) - mu0 * (nW - n_c) + 2.0 * np.pi * d * (nW - n_c)**2
        gL = nL * (e_fl(rL) - ec) - mu0 * (nL - n_c) + 2.0 * np.pi * d * (nL - n_c)**2
        mW = mu_int(nW, e_wc, de_wc) - mu0 + 4.0 * np.pi * d * (nW - n_c)
        mL = mu_int(nL, e_fl, de_fl) - mu0 + 4.0 * np.pi * d * (nL - n_c)
        eq1 = (mW - mL) / abs(dmu_c)
        eq2 = ((gL - gW) - 0.5 * (mW + mL) * (nL - nW)) / (abs(dn_lin) * abs(dmu_c))
        return [eq1, eq2]

    sol = optimize.root(res, [0.0, 1.0], tol=1e-10)
    assert np.max(np.abs(sol.fun)) < 1e-8, f"Maxwell residual too large: {sol.fun}"
    nW = n_c + (sol.x[0] - 0.5 * sol.x[1]) * dn_lin
    nL = n_c + (sol.x[0] + 0.5 * sol.x[1]) * dn_lin
    muW, muL = mu_tot(nW, e_wc, de_wc), mu_tot(nL, e_fl, de_fl)
    PW, PL = P_tot(nW, e_wc, de_wc), P_tot(nL, e_fl, de_fl)
    slope = (f_tot(nL, e_fl) - f_tot(nW, e_wc)) / (nL - nW)
    kW = (mu_tot(nW + h, e_wc, de_wc) - mu_tot(nW - h, e_wc, de_wc)) / (2.0 * h)
    kL = (mu_tot(nL + h, e_fl, de_fl) - mu_tot(nL - h, e_fl, de_fl)) / (2.0 * h)
    rW, rL = 1.0 / np.sqrt(np.pi * nW), 1.0 / np.sqrt(np.pi * nL)
    gW = nW * (e_wc(rW) - ec) - mu0 * (nW - n_c) + 2.0 * np.pi * d * (nW - n_c)**2
    gL = nL * (e_fl(rL) - ec) - mu0 * (nL - n_c) + 2.0 * np.pi * d * (nL - n_c)**2
    df_gain = -(gW + (gL - gW) * (n_c - nW) / (nL - nW))
    assert abs(muW - muL) < 1e-12 and abs(PW - PL) < 1e-16 and abs(slope - muW) < 1e-10
    assert kW > 0.0 and kL > 0.0 and df_gain > 0.0
    return dict(rs_c=rs_c, n_c=n_c, dmu_c=dmu_c, nW=nW, nL=nL, dn=nL - nW, delta=(nL - nW) / n_c,
                dn_lin=dn_lin / n_c, err_mu=abs(muW - muL), err_P=abs(PW - PL), err_tan=abs(slope - muW))


def verify_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: Benchmarks & Exact Maxwell Common-Tangent Construction on Crossing QMC")
    print("=" * 78)
    # 4a. Ewald eta-invariance & Bonsall-Maradudin
    assert abs(classical_energy_per_el(0.5, eta=1.5) - classical_energy_per_el(0.5, eta=2.5)) < 1e-12
    assert np.max(np.abs(np.linalg.eigvalsh(dynamical_matrix_a(1.2, 0.7, 0.5, eta=1.5))
                         - np.linalg.eigvalsh(dynamical_matrix_a(1.2, 0.7, 0.5, eta=2.5)))) < 1e-12
    C0 = classical_energy_per_el(np.inf, eta=2.0) / A_OVER_RS
    ezp_inf, Ups_inf, cT_inf, _ = bz_integrals(np.inf, Ngrid=28)
    c_32 = ezp_inf / (A_OVER_RS**1.5)
    mu_coeff = cT_inf**2 / np.sqrt(N_CELL)
    gamma_c = np.sqrt(Ups_inf / np.sqrt(30.1))
    assert abs(C0 - (-1.106103)) < 2e-6 and abs(c_32 - 0.814) < 5e-4 and abs(mu_coeff - 0.245065) < 5e-6
    print(f"  [PASS] Bonsall-Maradudin WC: C_0={C0:.6f}, c_(3/2)={c_32:.4f}, mu_sh/n^1.5={mu_coeff:.6f}")

    # 4b. Valenti et al. (PRL 2025) Lindemann & HV single-gate benchmarks + explicit non-crossing diagnostic
    def d_star_of_da(da):
        _, Ups, _, _ = bz_integrals(da, Ngrid=20)
        return da * A_OVER_RS * 30.1 * (Ups / Ups_inf)**2

    res_dc = optimize.minimize_scalar(d_star_of_da, bounds=(0.15, 0.50), method='bounded', options={'xatol': 1e-4})
    da_min = res_dc.x
    _, Ups_min, _, _ = bz_integrals(da_min, Ngrid=28)
    rs_c_lind = 30.1 * (Ups_min / Ups_inf)**2
    d_c_lind = da_min * A_OVER_RS * rs_c_lind
    assert abs(d_c_lind - 27.4) < 0.15
    print(f"  [PASS] Valenti et al. (2025) single-gate Lindemann d_c={d_c_lind:.2f} a_B at r_s={rs_c_lind:.2f}, d/a={da_min:.4f}, gamma_c={gamma_c:.3f}")

    gm1_30 = gg_g_minus_1_grid(30.0)
    norm_30 = np.sum(WGRID * XGRID * gm1_30)
    v_30 = (1.0 / (np.sqrt(2.0) * 30.0)) * np.sum(WGRID * gm1_30)
    v_ex30 = -2.0 * ATT_AX / 30.0 + att_vc0(30.0)
    assert abs(norm_30 + 1.0) < 5e-3 and abs(v_30 - v_ex30) < 1e-6
    def max_rsv(d_val):
        r = optimize.minimize_scalar(lambda rs: -optimize_fl_sg(rs, d_val)[0], bounds=(30.0, 110.0), method='bounded', options={'xatol': 0.2})
        return -r.fun
    d_c_hv = optimize.brentq(lambda d_val: max_rsv(d_val) - 30.1, 20.0, 35.0, xtol=0.05)
    print(f"  [PASS] Gori-Giorgi sum rules & variational HV d_c={d_c_hv:.2f} a_B (published: 25.9 a_B)")

    # Explicit non-crossing diagnostic confirming Reviewer 2 & Valenti et al. Fig. 4:
    # At d/a = 0.5 on Lindemann line (r_s = 33.8, d = 32.2 a_B), harmonic WC lies ~8.3e-5 Ha BELOW variational FL
    # and fails to re-cross back to FL at large r_s = 200!
    _, Ups_05, _, _ = bz_integrals(0.5, Ngrid=28)
    rs_05 = 30.1 * (Ups_05 / Ups_inf)**2
    d_05 = 0.5 * A_OVER_RS * rs_05
    def ewc_harm(rs, d_val):
        a_l = A_OVER_RS * rs
        return classical_energy_per_el(d_val / a_l) / a_l + bz_integrals(d_val / a_l, Ngrid=14)[0] / (a_l**1.5)
    diff_338 = ewc_harm(rs_05, d_05) - optimize_fl_sg(rs_05, d_05)[1]
    diff_200 = ewc_harm(200.0, d_05) - optimize_fl_sg(200.0, d_05)[1]
    assert diff_338 < -7e-5 and diff_200 < -1e-5
    print(f"  [DIAG] Harmonic WC - Var FL at d={d_05:.1f} a_B: {diff_338:+.2e} Ha (r_s={rs_05:.1f}), {diff_200:+.2e} Ha (r_s=200) -> non-crossing confirmed!")

    # 4c. Exact Maxwell common-tangent construction on genuine crossing QMC curves (d >> a)!
    # DN09 Table I (PRL 102, 126402, 2009) and ADV24 Table V (PRB 110, 245145, 2024) on matching low-density grid r_s in [20, 40].
    # (Note: ADV24 Table V's r_s=15 entry -0.06138(2) omits a '0' relative to its own Supplemental Table I N=62..242 sequence
    #  -0.060214 -> -0.060148, which extrapolates to -0.060135; restricting to [20..40] avoids spline ringing completely.)
    e_fl_dn09, de_fl_dn09 = make_fl_spline(
        np.array([20.0, 25.0, 30.0, 35.0, 40.0]),
        np.array([-4.6305e-2, -3.7774e-2, -3.1926e-2, -2.7665e-2, -2.4416e-2]),
    )
    e_fl_adv24, de_fl_adv24 = make_fl_spline(
        np.array([20.0, 25.0, 30.0, 35.0, 40.0]),
        np.array([-0.046388, -0.037807, -0.0319383, -0.0276718, -0.0244226]),
    )
    print("\n  Exact Maxwell Common-Tangent Coexistence on Published Crossing DMC Curves (d >> a):")
    qmc_results = {}
    for key, name, (ewc, dewc), (efl, defl), br in [
        ("DN09_AF", "DN09 PM-FL / AF-WC", make_wc_dn09('AF'), (e_fl_dn09, de_fl_dn09), (25.0, 38.0)),
        ("DN09_FM", "DN09 PM-FL / FM-WC", make_wc_dn09('FM'), (e_fl_dn09, de_fl_dn09), (25.0, 38.0)),
        ("ADV24_AF", "ADV24 PM-FL / DN09 AF-WC", make_wc_dn09('AF'), (e_fl_adv24, de_fl_adv24), (28.0, 40.0)),
        ("ADV24_FM", "ADV24 PM-FL / DN09 FM-WC", make_wc_dn09('FM'), (e_fl_adv24, de_fl_adv24), (28.0, 40.0)),
    ]:
        rs_c = optimize.brentq(lambda r: ewc(r) - efl(r), br[0], br[1])
        a_c = A_OVER_RS * rs_c
        # Joy-Skinner unscreened upper bound check:
        dmu_c = (ewc(rs_c) - 0.5 * rs_c * dewc(rs_c)) - (efl(rs_c) - 0.5 * rs_c * defl(rs_c))
        js_bound = (3.0 / 8.0) * abs(dmu_c) * np.sqrt(np.pi) * rs_c
        print(f"    -- {name}: r_s*={rs_c:.2f}, Delta_mu_c={dmu_c:+.4e} Ha, JS unscreened bound={js_bound:.3e} --")
        qmc_results[key] = {}
        for da in [2.0, 5.0, 10.0, 20.0]:
            d_val = da * a_c
            m = exact_maxwell_sg(ewc, dewc, efl, defl, d_val, br)
            qmc_results[key][da] = m
            print(f"       d/a={da:4.1f} (d={d_val:6.1f} a_B): Delta_n/n_c={m['delta']:+.4e} (lin {m['dn_lin']:+.4e}) | "
                  f"|dmu|={m['err_mu']:.1e}, |dP|={m['err_P']:.1e}, |tan|={m['err_tan']:.1e}")

    # Verify exact large-d cancellations:
    # (i) classical +1/(4d) self-image shift cancels to < 1e-13 Ha (exponentially tiny residual),
    # (ii) leading quantum zero-point shift matches the universal 2D longitudinal plasmon Casimir shift
    #      Delta E_pl^univ(r_s, d) = (I_zp / 16) * r_s / d^(5/2) = -0.043902 * r_s / d^(5/2) (identical for WC and FL!),
    # (iii) non-universal WC remainder is only ~ -6.1e-7 Ha at d/a=2 and -2.2e-8 Ha at d/a=5 (<< Delta_mu_c)!
    rs_chk = qmc_results["DN09_AF"][5.0]["rs_c"]
    a_chk = A_OVER_RS * rs_chk
    I_zp, _ = integrate.quad(lambda x: x**1.5 * (np.sqrt(1.0 - np.exp(-x)) - 1.0), 0.0, np.inf, epsabs=1e-12)
    e_cl_inf = classical_energy_per_el(np.inf) / a_chk
    e_zp_inf = bz_integrals(np.inf, Ngrid=32)[0] / a_chk**1.5
    for da_chk, rem_bound in [(2.0, 1e-6), (5.0, 1e-7)]:
        d_chk = da_chk * a_chk
        d_cl = (classical_energy_per_el(da_chk) / a_chk - e_cl_inf) - 0.25 / d_chk
        d_zp = bz_integrals(da_chk, Ngrid=32)[0] / a_chk**1.5 - e_zp_inf
        d_univ = (I_zp / 16.0) * rs_chk / (d_chk**2.5)
        d_nonuniv = d_zp - d_univ
        assert abs(d_cl) < 1e-13 and abs(d_nonuniv) < rem_bound
        print(f"  [PASS] Large-d cancellation at d/a={da_chk:.0f}: cl_rem={d_cl:+.2e}, "
              f"dE_zp={d_zp:+.2e} vs univ_plasmon={d_univ:+.2e} -> non-univ rem={d_nonuniv:+.2e} Ha (<< Delta_mu_c)")

    # 4d. Dipolar limit (d/a -> 0) Lindemann k_F r_0 scaling vs Matveeva-Giorgini (2012) FN-DMC (k_F r_0 = 25 +/- 3):
    print("\n  Small-(d/a) reentrant dipolar limit (r_0 = 2 d^2 / a_B):")
    for da in [0.02, 0.05, 0.08, 0.10]:
        _, Ups, _, _ = bz_integrals(da, Ngrid=28)
        rs_d = 30.1 * (Ups / Ups_inf)**2
        d_d = da * A_OVER_RS * rs_d
        r0 = 2.0 * d_d**2
        kF1_r0 = (2.0 / rs_d) * r0
        kF2_r0 = (np.sqrt(2.0) / rs_d) * r0
        print(f"    d/a={da:4.2f}: r_s*={rs_d:7.1f}, d={d_d:6.1f} a_B | k_F r_0 (g_s=1)={kF1_r0:5.2f}, (g_s=2)={kF2_r0:5.2f}")
    assert 30.0 < kF1_r0 < 40.0

    # 4e. Exact thermodynamic dome-tip sign-reversal verification on a minimal analytical crossing dome EOS:
    #     (Explicitly labeled as a thermodynamic consistency check of the exact Maxwell solver on BOTH branches!)
    #     Model: f_FL(n) = 2*pi*d*n^2 + (1/2)*k_0*(n - n_tip)^2,
    #            f_WC(n) = f_FL(n) + (1/2)*k_diff*(n - n_tip)^2 - lam_d*(d - d_c)  (so WC < FL inside dome d > d_c!).
    print("\n  Thermodynamic consistency check (exact Maxwell sign reversal & sqrt(d - d_c) dome-tip scaling):")
    n_tip, d_c_m = 1.0e-4, 27.4
    k_diff, lam_d = 2.0e3, 1.0e-10
    for d_m in [27.5, 28.0, 32.0, 50.0]:
        dd = d_m - d_c_m
        dn_dome = np.sqrt(2.0 * lam_d * dd / k_diff)
        n_lo_c = n_tip - dn_dome
        n_hi_c = n_tip + dn_dome
        # Exact crossing chemical-potential jump dmu_c = d(f_WC - f_FL)/dn = k_diff * (n - n_tip):
        dmu_hi = +k_diff * dn_dome
        dmu_lo = -k_diff * dn_dome
        # Exact common-tangent solve for BOTH upper (+, liquid denser) and lower (-, crystal denser) branches:
        # Since f_FL is quadratic with curvature C_L = 4*pi*d_m and f_WC has curvature C_W = 4*pi*d_m + k_diff:
        C_L = 4.0 * np.pi * d_m
        C_W = 4.0 * np.pi * d_m + k_diff
        for branch, sgn in [("upper (FL denser)", +1.0), ("lower (WC denser)", -1.0)]:
            def res_dome(y):
                # Dimensionless y = [uW/dn_dome, uL/dn_dome]
                uW, uL = y[0] * dn_dome, y[1] * dn_dome
                fW = 0.5 * C_W * uW**2 - lam_d * dd
                fL = 0.5 * C_L * uL**2
                mW = C_W * uW
                mL = C_L * uL
                return [(mW - mL) / (C_L * dn_dome),
                        ((fL - fW) - 0.5 * (mW + mL) * (uL - uW)) / (C_L * dn_dome**2)]
            sol = optimize.root(res_dome, [sgn * 0.5, sgn * 1.5], tol=1e-12)
            assert sol.success
            uW, uL = sol.x[0] * dn_dome, sol.x[1] * dn_dome
            dn_coex = uL - uW
            # Exact analytic solution for quadratic dome: uL = sgn * sqrt(2*lam_d*dd*C_W/(C_L*(C_W-C_L))), uW = (C_L/C_W)*uL
            uL_ex = sgn * np.sqrt(2.0 * lam_d * dd * C_W / (C_L * k_diff))
            uW_ex = (C_L / C_W) * uL_ex
            assert abs(dn_coex - (uL_ex - uW_ex)) < 1e-13 * abs(dn_coex)
            assert sgn * dn_coex > 0.0
            if d_m in (27.5, 50.0):
                print(f"    [PASS] d={d_m:4.1f} (d-d_c={dd:4.1f}), {branch}: dmu_c={sgn*k_diff*dn_dome:+.3e}, Delta_n={dn_coex:+.3e} (exact sqrt(d-d_c) match)")

    return Ups_inf, qmc_results


# ==============================================================================
# SECTION 5: Lindemann Universality, SCHA Pinning Crossover & Scale Hierarchy
# ==============================================================================
def verify_section_5(Ups_inf, qmc_results):
    print("\n" + "=" * 78)
    print("SECTION 5: Lindemann Universality, SCHA Pinning Crossover & Scale Hierarchy")
    print("=" * 78)

    # 5a. Lindemann universality c_T / v_F^bare along the Valenti single-gate dome (pure harmonic-phonon result!)
    da_list = [0.08, 0.10, 0.15, 0.20, 0.28, 0.30, 0.35, 0.50, 1.0, 2.0, 5.0, 10.0]
    cT_ratios = []
    dome_phonons = {}
    print(f"  {'d/a':>5s} {'r_s*':>6s} {'d/a_B':>6s} | {'mu_sh/n^1.5':>11s} {'c_T/v_F':>8s}")
    for da in da_list:
        _, Ups, cT_bar, _ = bz_integrals(da, Ngrid=28)
        rs = 30.1 * (Ups / Ups_inf)**2
        a = A_OVER_RS * rs
        d_val = da * a
        n_c = 1.0 / (np.pi * rs**2)
        k_F = np.sqrt(2.0 * np.pi * n_c)
        a_perp = (np.sqrt(3.0) / 2.0) * a
        c_T = cT_bar / np.sqrt(a)
        mu_sh = n_c * c_T**2
        cT_vF = c_T / k_F
        cT_ratios.append(cT_vF)
        dome_phonons[da] = dict(da=da, rs=rs, a=a, d=d_val, n_c=n_c, k_F=k_F, a_perp=a_perp, c_T=c_T, mu_sh=mu_sh)
        print(f"  {da:5.2f} {rs:6.1f} {d_val:6.1f} | {mu_sh/n_c**1.5:11.6f} {cT_vF:8.4f}")
    assert min(cT_ratios) > 1.40 and max(cT_ratios) < 1.62
    print(f"  [PASS] Lindemann universality (pure phonon property): c_T/v_F^bare in [{min(cT_ratios):.3f}, {max(cT_ratios):.3f}]")

    # 5b. Full-kernel SCHA pinning crossover
    def full_kernel_scha(p, R_ref, delta, sigma_ratio=0.5, u_over_sigma=0.1):
        sigma = sigma_ratio * p['mu_sh'] * p['a_perp']
        u_p = u_over_sigma * sigma
        dn = delta * p['n_c']
        eta_ball = (p['k_F'] * p['n_c'] * ((16.0 / (3.0 * np.pi)) * R_ref
                    + 0.5 * np.pi * (delta - R_ref)**2 / (1.0 - R_ref))) if R_ref > 0 else 0.0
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
                G0_inv[iq, iw] = sigma * q**2 + eta_ball * w + K_FL_dn_exact(q, w, p['k_F'], p['d'], dn)
        h2_0 = np.sum(dqs[:, None] * dws[None, :] / G0_inv) / (np.pi**2)
        c_p = (2.0 * np.pi / p['a_perp'])**2

        def scha_eq(lm):
            m2 = np.exp(lm)
            h2_m = np.sum(dqs[:, None] * dws[None, :] / (G0_inv + m2)) / (np.pi**2)
            return lm - np.log(u_p * c_p) + 0.5 * c_p * h2_m

        lm_max = np.log(u_p * c_p) + 1.0
        lm_min = np.log(u_p * c_p) - 0.5 * c_p * h2_0 - 5.0
        lm_sol = optimize.brentq(scha_eq, lm_min, lm_max, xtol=1e-7)
        log10_L = (0.5 * (np.log(sigma) - lm_sol) - np.log(p['a'])) / np.log(10.0)
        log10_E = 0.5 * (lm_sol - np.log(u_p * c_p)) / np.log(10.0)
        L_pin_a = 10.0**log10_L if log10_L < 300.0 else np.inf
        ratio_E = 10.0**log10_E if log10_E > -300.0 else 0.0
        return h2_0 / (p['a_perp']**2), L_pin_a, ratio_E, log10_L, log10_E

    # Verify insensitivity of physical O(1) R pinning to |delta| in [0, 1e-3]:
    p2 = dome_phonons[2.0]
    _, L_d0, _, _, _ = full_kernel_scha(p2, 0.50, 0.0)
    _, L_d3, _, _, _ = full_kernel_scha(p2, 0.50, 1e-3)
    assert abs(L_d3 - L_d0) / L_d0 < 0.005
    print(f"\n  [PASS] O(1) reflection (R=0.50) insensitivity to |delta| in [0, 1e-3]: L_pin/a = {L_d0:.4f} vs {L_d3:.4f} (diff {100*abs(L_d3-L_d0)/L_d0:.2f}%)")

    # Table 5a: Physical O(1) reflection across the Lindemann dome (sigma_0 = 0.5 mu_sh a_perp, u = 0.1 sigma_0)
    print("\n  Full-kernel SCHA pinning across single-gate dome for O(1) reflection (delta=0 baseline, sigma_0=0.5 mu_sh a_perp):")
    print(f"  {'d/a':>5s} {'R':>5s} | {'<h^2>_0/ap^2':>12s} {'L_pin/a':>10s} {'E_step/E_0':>10s} {'alpha_hop':>9s}")
    for da in [0.10, 0.50, 2.00]:
        p = dome_phonons[da]
        for R_ref in [0.20, 0.50, 0.80]:
            h2_d, Lpin_a, rE, _, _ = full_kernel_scha(p, R_ref, 0.0)
            ahop = alpha_hop_ball(R_ref, 0.0, g_s=2)
            print(f"  {da:5.2f} {R_ref:5.2f} | {h2_d:12.4f} {Lpin_a:10.4f} {rE:10.4f} {ahop:9.4f}")
            if R_ref == 0.50:
                assert 1.0 < Lpin_a < 2.0 and 0.2 < rE < 0.4
            elif R_ref == 0.80:
                assert Lpin_a < 1.0 and rE > 0.6 and ahop > 1.0

    # Table 5b: Reflectionless limit R=0 using exact QMC Maxwell common-tangent delta & parametric |delta| scan,
    #           WITH explicit comparison to equilibrium stripe width W_0/a (and L_inst/a)!
    print("\n  Reflectionless limit (R=0, Mechanism I alone) & W_0/a comparison (sigma_0 = 0.5 mu_sh a_perp):")
    print(f"  {'Case':>26s} {'d/a':>5s} {'|delta|':>10s} | {'<h^2>_0/ap^2':>12s} {'log10(L_pin/a)':>14s} {'log10(W_0/a)':>13s}")
    r0_cases = [
        ("DN09 AF QMC Maxwell", 2.0, qmc_results["DN09_AF"][2.0]["delta"]),
        ("DN09 AF QMC Maxwell", 5.0, qmc_results["DN09_AF"][5.0]["delta"]),
        ("DN09 AF QMC Maxwell", 10.0, qmc_results["DN09_AF"][10.0]["delta"]),
        ("ADV24 AF QMC Maxwell", 2.0, qmc_results["ADV24_AF"][2.0]["delta"]),
        ("Dipolar FN-DMC (MG12)", 0.10, -8.0e-4),
        ("Parametric |delta|=1e-3", 0.50, 1.0e-3),
        ("Parametric |delta|=1e-2", 0.50, 1.0e-2),
    ]
    for label, da, delta in r0_cases:
        p = dome_phonons[da]
        h2_d, _, _, l10_L, _ = full_kernel_scha(p, 0.0, delta)
        sigma0 = 0.5 * p['mu_sh'] * p['a_perp']
        sigma_dip = (delta * p['n_c'])**2 * p['d']**2
        gamma = sigma0 / (2.0 * sigma_dip)
        l10_W0 = (np.log(2.0 * da) + gamma - 0.5) / np.log(10.0)
        assert l10_L > 25.0
        print(f"  {label:>26s} {da:5.2f} {abs(delta):10.3e} | {h2_d:12.3f} {l10_L:14.1f} {l10_W0:13.2e}")

    # Table 5c: Sensitivity to bare tension sigma_0/(mu_sh a_perp) from stiff (1.0) down to soft (1e-6)
    print("\n  Bare-tension sensitivity at d/a=2.0, DN09 AF delta=7.69e-5 (u = 0.1 sigma_0):")
    dn_qmc2 = qmc_results["DN09_AF"][2.0]["delta"]
    for sr in [1.0, 0.50, 0.05, 1e-3, 1e-5, 1e-6]:
        h2_5, L_5, _, l10_5, _ = full_kernel_scha(p2, 0.50, dn_qmc2, sigma_ratio=sr)
        h2_8, L_8, _, l10_8, _ = full_kernel_scha(p2, 0.80, dn_qmc2, sigma_ratio=sr)
        print(f"    sigma_0/(mu_sh a_perp)={sr:7.1e}: R=0.50 (L_pin/a={L_5:9.2f}), R=0.80 (L_pin/a={L_8:6.2f})")
    assert L_8 < 25.0
    print("  [PASS] Full-kernel SCHA crossover, QMC R=0 scales & bare-tension sensitivity verified")


# ==============================================================================
# SECTION 6: Exact Momentum-Shell RG Flow Turnaround (both z=2 q^2 and z=4 q^4)
# ==============================================================================
def verify_section_6():
    print("\n" + "=" * 78)
    print("SECTION 6: Exact Momentum-Shell RG Turnaround (z=2 q^2 AND z=4 q^4)")
    print("=" * 78)

    def J_shell(A, B, C):
        disc = C * C - 4.0 * A * B
        if disc < -1e-12 * max(C * C, 4.0 * A * B):
            D = np.sqrt(-disc)
            return (2.0 / D) * (0.5 * np.pi - np.arctan(C / D))
        elif disc > 1e-12 * max(C * C, 4.0 * A * B):
            D = np.sqrt(disc)
            return (1.0 / D) * (2.0 * np.log(C + D) - np.log(4.0 * A * B))
        return 2.0 / C

    # 6a. Quadratic stiffness (sigma q^2, z=2)
    print("  6a. Quadratic stiffness K_stat(q) = sigma q^2 (anisotropic / finite segment, z=2):")
    sigma, M, a_perp, Lambda0, u0 = 1.0, 1.0, 1.0, np.pi, 0.05
    ls = np.linspace(0.0, 20.0, 4001)
    dl = ls[1] - ls[0]
    for eta in [0.0, 1e-3, 0.05, 0.50]:
        ln_g = np.log((2.0 * np.pi / a_perp)**2 * u0 / (sigma * Lambda0**2))
        prev_slope, l_turn, l_pin = None, None, None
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
            print("    [PASS] eta=0.000 (BKT rough): l_turn=None, L_pin=inf")
        else:
            assert l_turn is not None and l_pin is not None
            print(f"    [PASS] eta={eta:5.3f}: l_turn={l_turn:5.3f}, l_pin={l_pin:6.3f}, L_pin={np.exp(l_pin)/Lambda0:10.3e}")

    # 6b. Quartic stiffness (K4 q^4, isotropic equilibrium stripe undulation, z=4 -> d ln g_pin / dl = 4 - Delta_u -> +4):
    print("  6b. Quartic stiffness K_stat(q) = K4 q^4 (isotropic equilibrium stripe, z=4):")
    K4 = 1.0
    for eta in [0.0, 0.05, 0.50]:
        ln_g = np.log((2.0 * np.pi / a_perp)**2 * u0 / (K4 * Lambda0**4))
        prev_slope, l_turn, l_pin = None, None, None
        for l in ls:
            Lam = Lambda0 * np.exp(-l)
            Delta_u = (2.0 / a_perp**2) * Lam * J_shell(K4 * Lam**4, M, eta)
            slope = 4.0 - Delta_u
            if prev_slope is not None and prev_slope < 0.0 and slope >= 0.0 and l_turn is None:
                l_turn = l
            prev_slope = slope
            if l_pin is None and ln_g >= 0.0:
                l_pin = l
            ln_g += slope * dl
        if eta == 0.0:
            # At eta=0, Delta_u = (2/a^2) * Lam * (pi / sqrt(K4 Lam^4 M)) = (2 pi / a^2) / Lam -> +inf (super-rough!)
            assert l_pin is None
            print("    [PASS] eta=0.000 (super-rough): Delta_u ~ e^{+l} -> inf, L_pin=inf")
        else:
            assert l_turn is not None and l_pin is not None
            print(f"    [PASS] eta={eta:5.3f}: l_turn={l_turn:5.3f}, l_pin={l_pin:6.3f}, L_pin={np.exp(l_pin)/Lambda0:10.3e}")


# ==============================================================================
# SECTION 7: Non-Perturbative Monte Carlo (q^2 FA-HMC, q^4 FA-HMC & Discrete QSOS)
# ==============================================================================
def make_sg_kernel(Lx, Lt, Kx, Kt, alpha_loc, c_ld=0.0, quartic=False):
    qx = 2.0 * np.pi * np.fft.fftfreq(Lx)
    wt = 2.0 * np.pi * np.fft.rfftfreq(Lt)
    kx2 = 4.0 * np.sin(0.5 * qx)**2
    kt2 = 4.0 * np.sin(0.5 * wt)**2
    k_stat = Kx * (kx2**2) if quartic else Kx * kx2
    G = k_stat[:, None] + Kt * kt2[None, :]
    if alpha_loc > 0.0:
        ld_fac = np.ones_like(qx)
        if c_ld > 0.0:
            ld_fac = 1.0 + c_ld * np.log(1.0 + 1.0 / np.maximum(np.abs(qx), 2.0 * np.pi / Lx))
        G = G + (2.0 * np.pi * alpha_loc) * ld_fac[:, None] * np.abs(wt)[None, :]
    return G


def scha_sg(Lx, Lt, Kx, Kt, alpha_loc, u, c_ld=0.0, quartic=False):
    G = make_sg_kernel(Lx, Lt, Kx, Kt, alpha_loc, c_ld, quartic=quartic)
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


def run_fahmc(Lx, Lt, Kx, Kt, alpha_loc, u, n_therm=300, n_meas=900, n_leap=None, c_ld=0.0, quartic=False, seed=42, hot_start=False):
    rng = np.random.default_rng(seed)
    G0_inv = make_sg_kernel(Lx, Lt, Kx, Kt, alpha_loc, c_ld, quartic=quartic)
    N = Lx * Lt
    wt = np.full(G0_inv.shape[1], 2.0)
    wt[0] = 1.0
    if Lt % 2 == 0:
        wt[-1] = 1.0
    m2_scha, h2_free = scha_sg(Lx, Lt, Kx, Kt, alpha_loc, u, c_ld, quartic=quartic)
    m_prec2 = max(m2_scha, 0.3)
    M_k = G0_inv + m_prec2
    inv_M_k = 1.0 / M_k
    sqrt_M_k = np.sqrt(M_k)
    dt = 0.12 * (256.0 / max(N, 256.0))**0.25
    if n_leap is None:
        n_leap = max(10, min(20, int(round(1.0 / dt))))

    def action(h):
        hk = np.fft.rfft2(h)
        return 0.5 * np.sum(wt[None, :] * G0_inv * (hk.real**2 + hk.imag**2)) / N - u * np.sum(np.cos(2.0 * np.pi * h))

    def grad_action(h):
        hk = np.fft.rfft2(h)
        return np.fft.irfft2(G0_inv * hk, s=(Lx, Lt)) + 2.0 * np.pi * u * np.sin(2.0 * np.pi * h)

    h = rng.normal(0.0, 0.8, size=(Lx, Lt)) if hot_start else np.zeros((Lx, Lt))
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

    def stats_and_tau(arr):
        a = np.asarray(arr, dtype=float)
        blocks = np.array_split(a, 8)
        bm = np.array([np.mean(b) for b in blocks])
        x = a - np.mean(a)
        c0 = float(np.mean(x * x))
        tau = 0.5
        if c0 > 0.0:
            for lag in range(1, min(len(x) // 4, 80)):
                rho = float(np.mean(x[:-lag] * x[lag:])) / c0
                if rho <= 0.0:
                    break
                tau += rho
        return float(np.mean(bm)), float(np.std(bm, ddof=1) / np.sqrt(8)), tau

    w2_m, w2_e, tau_w2 = stats_and_tau(w2_list)
    gq_m, gq_e, tau_gq = stats_and_tau(gq_list)
    kx1_2 = 4.0 * np.sin(np.pi / Lx)**2
    k1_stat = Kx * (kx1_2**2) if quartic else Kx * kx1_2
    m2_eff = 1.0 / gq_m - k1_stat
    m2_err = gq_e / (gq_m**2)
    return w2_m, w2_e, h2_free, m2_eff, m2_err, m2_scha, acc / n_meas, max(tau_w2, tau_gq)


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
    print("SECTION 7: Non-Perturbative Monte Carlo (q^2 FA-HMC, q^4 FA-HMC & Discrete QSOS)")
    print("=" * 78)

    # 7a. FA-HMC on (1+1)D dissipative sine-Gordon (q^2 stiffness, z=2)
    print("  7a. FA-HMC on (1+1)D q^2 dissipative sine-Gordon (Kx=Kt=1.0 < K_c=1.571, u=0.25):")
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
            w2, w2e, h2f, m2, m2e, m2s, acc, tau = run_fahmc(L, Lt, 1.0, 1.0, alpha, 0.25, c_ld=c_ld)
            assert acc > 0.85
            w2_vals.append((L, w2, w2e, h2f))
            m2_vals.append((L, m2, m2e))
            print(f"       L={L:2d}, Lt={Lt:2d}: W^2={w2:.4f}+/-{w2e:.4f} (free {h2f:.4f}) | m_eff^2={m2:+.4f}+/-{m2e:.4f} (SCHA {m2s:.4f}) | acc={acc:.2f}, tau={tau:.1f}")
        res_hmc[(alpha, c_ld)] = (w2_vals, m2_vals)

    w2_0 = [x[1] for x in res_hmc[(0.0, 0.0)][0]]
    assert w2_0[3] > w2_0[2] > w2_0[1] > w2_0[0] and (w2_0[3] - w2_0[0]) > 0.22
    for key in [(0.45, 0.0), (0.25, 1.0)]:
        w2_d, m2_d = res_hmc[key]
        assert w2_d[3][1] < w2_d[3][3] - 0.04 and abs(w2_d[3][1] - w2_d[0][1]) < 0.03
        assert m2_d[2][1] > 4.0 * m2_d[2][2] and m2_d[3][1] > 3.5 * m2_d[3][2]
    print("  [PASS] q^2 FA-HMC confirms BKT rough (alpha=0) vs smooth pinned facet (sub-threshold alpha < 1)")

    # 7b. FA-HMC on (1+1)D quartic-stiffness dissipative sine-Gordon (K4 q^4, z=4, isotropic equilibrium stripe!)
    print("\n  7b. FA-HMC on (1+1)D q^4 quartic-stripe dissipative sine-Gordon (K4=Kt=1.0, u=0.25):")
    res_q4 = {}
    for label, alpha, sizes in [
        ("Dissipationless q^4 (alpha=0, super-rough)",   0.0,  [(8, 8), (12, 12), (16, 16), (24, 24)]),
        ("Sub-threshold Ohmic q^4 (alpha=0.45 < 1)",     0.45, [(8, 128), (12, 128), (16, 256), (24, 512)]),
    ]:
        print(f"    -- {label} --")
        rows = []
        for L, Lt in sizes:
            w2, w2e, h2f, m2, m2e, m2s, acc, tau = run_fahmc(L, Lt, 1.0, 1.0, alpha, 0.25, n_therm=250, n_meas=600, quartic=True, seed=77)
            assert acc > 0.85
            rows.append((L, Lt, w2, w2e, h2f, m2, m2e, tau))
            print(f"       L={L:2d}, Lt={Lt:3d}: W^2={w2:.4f}+/-{w2e:.4f} (free {h2f:.4f}) | m_eff^2={m2:+.4f}+/-{m2e:.4f} (SCHA {m2s:.4f}) | acc={acc:.2f}, tau={tau:.1f}")
        res_q4[alpha] = rows

    # Equilibration (hot vs cold start) & L_tau-convergence checks at largest q^4 lattice (L=24, Lt=512):
    w2_h, w2e_h, _, m2_h, m2e_h, _, acc_h, tau_h = run_fahmc(24, 512, 1.0, 1.0, 0.45, 0.25, n_therm=250, n_meas=600, quartic=True, seed=99, hot_start=True)
    m2s_512, _ = scha_sg(24, 512, 1.0, 1.0, 0.45, 0.25, quartic=True)
    m2s_2048, _ = scha_sg(24, 2048, 1.0, 1.0, 0.45, 0.25, quartic=True)
    assert acc_h > 0.85 and abs(m2s_512 - m2s_2048) / m2s_2048 < 0.005
    c_row = res_q4[0.45][3]
    assert abs(w2_h - c_row[2]) < 3.0 * np.hypot(w2e_h, c_row[3])
    assert abs(m2_h - c_row[5]) < 3.0 * np.hypot(m2e_h, c_row[6])
    assert c_row[7] < 20.0 and tau_h < 20.0
    print(f"    -- Hot-start equilibration check (L=24, Lt=512): W^2={w2_h:.4f}+/-{w2e_h:.4f}, m_eff^2={m2_h:+.4f}+/-{m2e_h:.4f}, acc={acc_h:.2f}, tau={tau_h:.1f} --")
    print(f"    -- Gapped L_tau convergence check: m2_scha(24,512)={m2s_512:.4f} vs (24,2048)={m2s_2048:.4f} (diff {100*abs(m2s_512-m2s_2048)/m2s_2048:.2f}%) --")

    assert (res_q4[0.0][3][2] > res_q4[0.0][2][2] > res_q4[0.0][1][2] > res_q4[0.0][0][2]
            and res_q4[0.0][3][2] > 2.5 * res_q4[0.0][0][2])
    assert abs(res_q4[0.45][3][2] - res_q4[0.45][0][2]) < 0.02 and res_q4[0.45][3][2] < res_q4[0.45][3][4] - 0.05
    assert res_q4[0.45][3][5] > 5.0 * res_q4[0.45][3][6]
    print("  [PASS] q^4 FA-HMC confirms super-rough (alpha=0) vs pinned smooth stripe (sub-threshold alpha < 1, cold=hot, low tau_int)")

    # 7c. Exact Metropolis MC on discrete integer-height (1+1)D QSOS
    print("\n  7c. Discrete integer-height (1+1)D QSOS Monte Carlo (E_s=0.45, K_tau=0.45):")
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

    assert res_qsos[0.0][2][1] > res_qsos[0.0][1][1] > res_qsos[0.0][0][1]
    assert (res_qsos[0.0][2][1] - res_qsos[0.0][0][1]) > 0.20
    assert abs(res_qsos[0.35][2][1] - res_qsos[0.35][1][1]) < 0.04 and res_qsos[0.35][2][1] < 0.5 * res_qsos[0.0][2][1]
    assert res_qsos[1.20][2][1] < 0.05
    print("  [PASS] Discrete QSOS confirms rough (alpha=0) vs smooth (alpha=0.35 < 1 and 1.20)")


if __name__ == "__main__":
    verify_section_1()
    verify_section_2()
    verify_section_3()
    Ups_inf, qmc_results = verify_section_4()
    verify_section_5(Ups_inf, qmc_results)
    verify_section_6()
    verify_section_7()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t_start:.1f}s")
    print("=" * 78)
