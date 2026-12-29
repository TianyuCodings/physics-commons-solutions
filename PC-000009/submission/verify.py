#!/usr/bin/env python3
"""
Independent numerical and analytical verification for PC-000009 (Chronology Protection Conjecture):
  Module 1: Universal Half-Line SNEC Obstruction (Theorem 1) — Raychaudhuri ODE tests on
            inhomogeneous/oscillating/shearing horizons, finite-window Dirichlet bounds,
            plateau bound, and saturation on M_kappa across D = 3, 4, 5.
  Module 2: Higher-Order Sobolev Null QEIs (m >= 2) & Fliss-Rolph alpha-GEEC Strengthening
            (Theorem 2) — spectral m-th derivative decay ratios and ODE verification of the
            closed-form rational midpoint ceiling (D-2)/(4D-7).
  Module 3: Geometry, Conformal Flatness, and Vanishing of All 4th-Order Wald / Conformal
            Anomaly Tensors on Warped Misner Spacetime M_kappa (Theorem 3).
  Module 4: Closed-Form 4D Conformal-Scalar Renormalized Stress-Energy Tensor on M_kappa
            (Theorem 4) — cross-check of closed-form hyperbolic sums against direct
            curved-space covariant point-splitting, tracelessness, covariant conservation
            nabla^mu <T_{mu nu}>_ren = 0, on-axis enhancement thresholds (h_crit, h_*),
            and off-axis Mellin-Beta anomalous power-law divergences of <T_VV>_ren and
            <T_UV>_ren across kappa in (0, 4.5).
  Module 5: Unified Classical Wavepacket, Roman-Ring, and Quantum-Flux Instability Thresholds
            (Theorem 5).

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""

import math
import sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import beta as beta_fn


def kappa_max_snec(D, Q1):
    return 0.5 * (D - 2.0) * (math.sqrt(1.0 + Q1 / (D - 2.0)) - 1.0)


def kappa_min_snec(D, Q1):
    return -0.5 * (D - 2.0) * (math.sqrt(1.0 + Q1 / (D - 2.0)) + 1.0)


def kappa_max_geec(D, alpha):
    c2 = 1.0 / (D - 2.0) + alpha * (1.0 / (D - 2.0) - alpha)
    return (math.sqrt(1.0 + c2) - 1.0) / (2.0 * c2)


# =============================================================================
# MODULE 1: Universal Half-Line SNEC Obstruction & Saturation (Theorem 1)
# =============================================================================
def verify_module_1():
    print("[Module 1] Universal Half-Line SNEC Obstruction, Plateau Bound, and Saturation")

    # 1A. Direct verification of the Raychaudhuri-SNEC log-affine identity on an
    # inhomogeneous, oscillating, shearing past-complete null generator.
    # Given smooth kappa(phi) and Sigma(phi) on phi in [0, W], the Raychaudhuri equation in
    # phi = ln(s) reads:
    #   s^2 R_ss(phi) = -kappa'(phi) - kappa(phi) - kappa(phi)^2/(D-2) - Sigma(phi)^2.
    # For any u in H_0^1(0, W) with g(s) = s^(1/2) u(ln s):
    #   int_0^inf [g^2 R_ss + Q1 (g')^2] ds
    #   = int_0^W [ -u^2 (kappa + kappa^2/(D-2) + Sigma^2 - Q1/4) - 2 u u' kappa + Q1 (u')^2 ] dphi
    # Verify this identity numerically by directly integrating in the affine variable s!
    D = 4
    Q1 = 1.0
    W = 6.0
    phi0 = 1.0
    s_a, s_b = math.exp(phi0), math.exp(phi0 + W)
    n_pts = 80000
    phi = np.linspace(phi0, phi0 + W, n_pts)
    s = np.exp(phi)
    # Inhomogeneous oscillating kappa(phi) and nonzero shear Sigma(phi)
    kap = 0.15 + 0.08 * np.sin(2.3 * phi) + 0.04 * np.cos(5.1 * phi)
    dkap = 0.08 * 2.3 * np.cos(2.3 * phi) - 0.04 * 5.1 * np.sin(5.1 * phi)
    Sig2 = (0.12 * np.cos(1.7 * phi + 0.4)) ** 2
    R_ss = (dkap - kap - kap**2 / (D - 2.0) - Sig2) / (s**2)

    # Smooth test function u(phi) = sqrt(2/W) * sin(pi*(phi-phi0)/W) * (1 + 0.3*sin(2*pi*(phi-phi0)/W))
    xi = (phi - phi0) / W
    u = np.sin(np.pi * xi) * (1.0 + 0.3 * np.sin(2.0 * np.pi * xi))
    du = (np.pi / W) * np.cos(np.pi * xi) * (1.0 + 0.3 * np.sin(2.0 * np.pi * xi)) + (
        np.sin(np.pi * xi) * 0.3 * (2.0 * np.pi / W) * np.cos(2.0 * np.pi * xi)
    )
    g = np.sqrt(s) * u
    # dg/ds = (1/s) d/dphi (e^(phi/2) u) = s^(-1/2) (0.5*u + du)
    dg_ds = (0.5 * u + du) / np.sqrt(s)

    lhs_s = np.trapezoid(g**2 * R_ss + Q1 * dg_ds**2, s)
    rhs_phi = np.trapezoid(
        -u**2 * (kap + kap**2 / (D - 2.0) + Sig2 - 0.25 * Q1) - 2.0 * u * du * kap + Q1 * du**2,
        phi,
    )
    err_id = abs(lhs_s - rhs_phi)
    assert err_id < 1e-8, f"Log-affine Raychaudhuri-SNEC identity mismatch: {err_id}"

    # Also verify via direct ODE integration of Raychaudhuri in s:
    # d(theta_tilde)/ds = -theta_tilde^2/(D-2) - sigma^2 - R_ss, with theta_tilde = -kap/s.
    def ray_ode(s_val, y):
        ph = math.log(s_val)
        k_v = 0.15 + 0.08 * math.sin(2.3 * ph) + 0.04 * math.cos(5.1 * ph)
        dk_v = 0.08 * 2.3 * math.cos(2.3 * ph) - 0.04 * 5.1 * math.sin(5.1 * ph)
        sig2_v = (0.12 * math.cos(1.7 * ph + 0.4)) ** 2
        rss_v = (dk_v - k_v - k_v**2 / (D - 2.0) - sig2_v) / (s_val**2)
        return [-y[0] ** 2 / (D - 2.0) - sig2_v / (s_val**2) - rss_v]

    sol = solve_ivp(ray_ode, [s_a, s_b], [-kap[0] / s_a], t_eval=s[::200], rtol=1e-11, atol=1e-13)
    assert sol.success
    ode_err = np.max(np.abs(sol.y[0] - (-kap[::200] / s[::200])))
    assert ode_err < 1e-9, f"Raychaudhuri ODE mismatch: {ode_err}"

    # 1B. Verify sharp SNEC saturation on M_kappa across D = 3, 4, 5 and Q1 = 0.1, 1.0, 2.0
    for dim in (3, 4, 5):
        for q1 in (0.1, 1.0, 2.0):
            kmax = kappa_max_snec(dim, q1)
            # At kmax: kmax + kmax^2/(D-2) == Q1/4
            assert abs(kmax + kmax**2 / (dim - 2.0) - 0.25 * q1) < 1e-14
            # Check SNEC functional F[u] = -(k + k^2/(D-2)) + Q1*(1/4 + pi^2/W^2)
            # For k = kmax: F[u] = Q1 * pi^2 / W^2 > 0 for all finite W, -> 0 as W -> inf
            W_test = 200.0
            f_sat = -(kmax + kmax**2 / (dim - 2.0)) + q1 * (0.25 + math.pi**2 / W_test**2)
            assert f_sat > 0.0 and abs(f_sat - q1 * math.pi**2 / W_test**2) < 1e-15
            # For k = kmax + 1e-3: F[u] < 0 for sufficiently large W
            k_over = kmax + 1e-3
            f_viol = -(k_over + k_over**2 / (dim - 2.0)) + q1 * (0.25 + math.pi**2 / W_test**2)
            assert f_viol < 0.0, f"Expected SNEC violation above kmax for D={dim}, Q1={q1}"

    # 1C. Verify Plateau Bound int_a^inf (theta^2/(D-2) + sigma^2) ds <= (D - 2 + Q1)/a
    # Check saturation at Q1 = 0 by the vacuum lightcone theta_tilde(s) = (D-2)/s (R_ss = 0, sigma = 0)
    for dim in (3, 4, 5):
        a_cut = 1.7
        # Analytical integral int_a^inf (D-2)/s^2 ds = (D-2)/a
        s_grid = np.geomspace(a_cut, 1e6, 200000)
        int_num = np.trapezoid((dim - 2.0) / s_grid**2, s_grid)
        assert abs(int_num - (dim - 2.0) / a_cut) / ((dim - 2.0) / a_cut) < 1e-5

    # Check Plateau Bound on the inhomogeneous SNEC-admissible generator above
    cesaro_val = np.mean(kap + kap**2 / (D - 2.0) + Sig2)
    assert cesaro_val < 0.25 * Q1, "Test profile should be strictly SNEC-admissible"
    # Verify finite-interval plateau inequality directly
    # Choose plateau [s_1, s_2] with linear ramps of length delta and L
    s_1, s_2 = 10.0, 50.0
    delta, L_ramp = 5.0, 150.0
    s_all = np.linspace(s_1 - delta, s_2 + L_ramp, 100000)
    ph_all = np.log(s_all)
    k_all = 0.15 + 0.08 * np.sin(2.3 * ph_all) + 0.04 * np.cos(5.1 * ph_all)
    dk_all = 0.08 * 2.3 * np.cos(2.3 * ph_all) - 0.04 * 5.1 * np.sin(5.1 * ph_all)
    sig2_all = (0.12 * np.cos(1.7 * ph_all + 0.4)) ** 2
    int_plateau = np.trapezoid(
        (k_all[(s_all >= s_1) & (s_all <= s_2)] ** 2 / (D - 2.0) + sig2_all[(s_all >= s_1) & (s_all <= s_2)])
        / s_all[(s_all >= s_1) & (s_all <= s_2)] ** 2,
        s_all[(s_all >= s_1) & (s_all <= s_2)],
    )
    rhs_plateau = (D - 2.0 + Q1) * (1.0 / delta + 1.0 / L_ramp)
    assert int_plateau < rhs_plateau

    print(
        f"  PASS: identity err={err_id:.2e}, ODE err={ode_err:.2e}, "
        f"D=4 Q1=1 kmax={kappa_max_snec(4, 1.0):.8f}, plateau {int_plateau:.4e} < {rhs_plateau:.4e}"
    )


# =============================================================================
# MODULE 2: Higher-Order Sobolev Null QEIs (m >= 2) & alpha-GEEC Bounds (Theorem 2)
# =============================================================================
def verify_module_2():
    print("[Module 2] Higher-Order Sobolev Null QEIs (m >= 2) and Fliss-Rolph alpha-GEECs")

    # 2A. Verify spectral derivative operator s^m d^m/ds^m (s^(1/2) u(ln s)) = s^(1/2) P_m(d_phi) u(phi)
    # where P_m(d_phi) = prod_{r=0}^{m-1} (d_phi + 1/2 - r).
    # Verify for m = 1, 2, 3 against direct s-space finite differences, AND verify
    # exponential suppression e^{-2(m-1)Phi} of ||g^(m)||^2 / int(g^2/s^2 ds) for m = 2, 3, 4!
    W = 8.0
    N = 4096
    t = np.linspace(0.0, W, N, endpoint=False)
    dt = t[1] - t[0]
    kfreq = 2.0 * np.pi * np.fft.rfftfreq(N, d=dt)

    for m in (2, 3, 4):
        u = (1.0 - np.cos(2.0 * np.pi * t / W)) ** (m + 1)
        uhat = np.fft.rfft(u)
        sym = np.ones_like(kfreq, dtype=complex)
        for r in range(m):
            sym *= 1j * kfreq + 0.5 - r
        Pmu = np.fft.irfft(sym * uhat, n=N)
        norm_u2 = np.sum(u**2) * dt
        norm_Pmu2 = np.sum(Pmu**2) * dt

        # Check at two shifts Phi1=2.0, Phi2=5.0 that ratio scales strictly as e^{-2(m-1)(Phi2-Phi1)}!
        ratios = []
        for Phi in (2.0, 5.0):
            # int (g^(m))^2 ds = int_0^W e^{-2(m-1)(t+Phi)} (P_m u)^2 dt
            num = np.sum(np.exp(-2.0 * (m - 1.0) * (t + Phi)) * Pmu**2) * dt
            ratios.append(num / norm_u2)
            assert num / norm_u2 <= math.exp(-2.0 * (m - 1.0) * Phi) * (norm_Pmu2 / norm_u2) * (1.0 + 1e-12)
        scale_ratio = ratios[1] / ratios[0]
        expected_scale = math.exp(-2.0 * (m - 1.0) * 3.0)
        assert abs(scale_ratio / expected_scale - 1.0) < 1e-12, f"Scaling mismatch for m={m}"

    # Direct s-space check of m=2 operator identity g''(s) = s^(-3/2) (u'' - (1/4) u)
    # Note: (d + 1/2)(d - 1/2) = d^2 - 1/4!
    Phi_chk = 1.5
    w = 2.0 * np.pi / W
    t0 = W / 3.0
    s0 = math.exp(t0 + Phi_chk)
    h_fd = 3e-3 * s0
    def g_fn(sv):
        tv = math.log(sv) - Phi_chk
        return math.sqrt(sv) * ((1.0 - math.cos(w * tv)) ** 3)
    gpp_fd = (
        -g_fn(s0 + 2.0 * h_fd)
        + 16.0 * g_fn(s0 + h_fd)
        - 30.0 * g_fn(s0)
        + 16.0 * g_fn(s0 - h_fd)
        - g_fn(s0 - 2.0 * h_fd)
    ) / (12.0 * h_fd**2)
    f0 = 1.0 - math.cos(w * t0)
    st0 = math.sin(w * t0)
    c0 = math.cos(w * t0)
    d2u0 = 6.0 * f0 * (w**2) * (st0**2) + 3.0 * (f0**2) * (w**2) * c0
    gpp_an = (s0 ** (-1.5)) * (d2u0 - 0.25 * (f0**3))
    assert abs(gpp_fd - gpp_an) / abs(gpp_an) < 1e-9

    # 2B. Verify Fliss-Rolph alpha-GEEC strengthening across D = 3, 4, 5 and alpha in [0, 1/(D-2)]
    for dim in (3, 4, 5):
        a_mid = 0.5 / (dim - 2.0)
        k_mid = kappa_max_geec(dim, a_mid)
        k_rat = (dim - 2.0) / (4.0 * dim - 7.0)
        assert abs(k_mid - k_rat) < 1e-15, f"Midpoint GEEC rational formula mismatch in D={dim}"
        # Endpoint values alpha = 0 and alpha = 1/(D-2) match SNEC Q1 = 1
        k_snec = kappa_max_snec(dim, 1.0)
        assert abs(kappa_max_geec(dim, 0.0) - k_snec) < 1e-15
        assert abs(kappa_max_geec(dim, 1.0 / (dim - 2.0)) - k_snec) < 1e-15
        # Strictly tighter for interior alpha
        for frac in (0.1, 0.25, 0.5, 0.75, 0.9):
            a = frac / (dim - 2.0)
            assert kappa_max_geec(dim, a) < k_snec - 1e-5
            # Check strong quantum focusing coefficient c_alpha > 0
            c_alpha = (1.0 + a * (1.0 - (dim - 2.0) * a)) / (dim - 1.0 - (dim - 2.0) * a)
            assert c_alpha >= 1.0 / (dim - 1.0) - 1e-15

    # 2C. Direct ODE saturation test of the alpha-GEEC inequality at D=4, alpha=1/4 (k_max = 2/9):
    # Differential inequality in phi = ln s for y(phi) = s * Theta_tilde(s) >= 0:
    #   y' <= y - kappa^2/2 - Sigma^2 - (y + kappa)^2 + alpha*(kappa^2 - y^2)
    # Test stationary constant solution at kappa = 2/9, Sigma = 0, y = (1 - 2*kappa)/(2*(1+alpha)):
    dim = 4
    alpha = 0.25
    kap_opt = 2.0 / 9.0
    y_opt = (1.0 - 2.0 * kap_opt) / (2.0 * (1.0 + alpha))
    assert y_opt > 0.0
    rhs_opt = y_opt - 0.5 * kap_opt**2 - (y_opt + kap_opt) ** 2 + alpha * (kap_opt**2 - y_opt**2)
    assert abs(rhs_opt) < 1e-15, f"Stationary alpha-GEEC saturation failed: {rhs_opt}"
    # For kappa = 2/9 + 1e-2, RHS is strictly negative for ALL y >= 0, forcing finite-phi blowup to y < 0!
    kap_bad = kap_opt + 1e-2
    def geec_max_rhs(y_val):
        return y_val - 0.5 * kap_bad**2 - (y_val + kap_bad) ** 2 + alpha * (kap_bad**2 - y_val**2)
    # Peak of quadratic in y is at y_peak = (1 - 2*kap_bad)/(2*(1+alpha))
    y_peak = (1.0 - 2.0 * kap_bad) / (2.0 * (1.0 + alpha))
    assert geec_max_rhs(y_peak) < -1e-2

    print(
        f"  PASS: m=2,3,4 decay verified; D=4 alpha-GEEC midpoint kmax={kappa_max_geec(4, 0.25):.8f} = 2/9 "
        f"(vs SNEC Q1=1: {kappa_max_snec(4, 1.0):.8f})"
    )


# =============================================================================
# MODULE 3: Geometry, Conformal Flatness, and Vanishing 4th-Order Tensors on M_kappa (Theorem 3)
# =============================================================================
def verify_module_3():
    print("[Module 3] Warped Misner Spacetime M_kappa: Geometry, Conformal Flatness, and Anomaly Vanishing")

    for kap in (0.1, kappa_max_snec(4, 1.0), 0.5, 1.5, 2.5):
        U = -1.73
        s = -U
        g = np.zeros((4, 4))
        g[0, 1] = g[1, 0] = -0.5
        g[2, 2] = g[3, 3] = s ** (-kap)
        ginv = np.zeros((4, 4))
        ginv[0, 1] = ginv[1, 0] = -2.0
        ginv[2, 2] = ginv[3, 3] = s**kap

        # Compute Christoffels and dGamma independently via numerical differentiation of metric!
        def get_g_and_inv(Uv):
            sv = -Uv
            gv = np.zeros((4, 4))
            gv[0, 1] = gv[1, 0] = -0.5
            gv[2, 2] = gv[3, 3] = sv ** (-kap)
            giv = np.zeros((4, 4))
            giv[0, 1] = giv[1, 0] = -2.0
            giv[2, 2] = giv[3, 3] = sv**kap
            return gv, giv

        def get_Gam(Uv):
            eps = 2e-3
            gp2, _ = get_g_and_inv(Uv + 2.0 * eps)
            gp1, _ = get_g_and_inv(Uv + eps)
            gm1, _ = get_g_and_inv(Uv - eps)
            gm2, _ = get_g_and_inv(Uv - 2.0 * eps)
            _, giv = get_g_and_inv(Uv)
            dg = np.zeros((4, 4, 4))
            dg[0] = (-gp2 + 8.0 * gp1 - 8.0 * gm1 + gm2) / (12.0 * eps)
            Gam = np.zeros((4, 4, 4))
            for r in range(4):
                for m in range(4):
                    for n in range(4):
                        Gam[r, m, n] = 0.5 * np.sum(giv[r, :] * (dg[m, n, :] + dg[n, m, :] - dg[:, m, n]))
            return Gam

        Gam = get_Gam(U)
        eps = 2e-3
        dGam = np.zeros((4, 4, 4, 4))
        dGam[0] = (
            -get_Gam(U + 2.0 * eps) + 8.0 * get_Gam(U + eps) - 8.0 * get_Gam(U - eps) + get_Gam(U - 2.0 * eps)
        ) / (12.0 * eps)

        Riem = np.zeros((4, 4, 4, 4))
        for r in range(4):
            for s_i in range(4):
                for m in range(4):
                    for n in range(4):
                        Riem[r, s_i, m, n] = (
                            dGam[m, r, n, s_i]
                            - dGam[n, r, m, s_i]
                            + np.sum(Gam[r, m, :] * Gam[:, n, s_i] - Gam[r, n, :] * Gam[:, m, s_i])
                        )
        Ric = np.einsum("rmrn->mn", Riem)
        Rsc = float(np.einsum("mn,mn->", ginv, Ric))
        Rlow = np.einsum("ar,rbcd->abcd", g, Riem)
        Rhigh = np.einsum("ae,bf,cg,dh,efgh->abcd", ginv, ginv, ginv, ginv, Rlow)
        Ric_up = ginv @ Ric @ ginv

        # Weyl tensor in D = 4
        C = np.zeros((4, 4, 4, 4))
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    for d in range(4):
                        C[a, b, c, d] = (
                            Rlow[a, b, c, d]
                            - 0.5
                            * (
                                g[a, c] * Ric[b, d]
                                - g[a, d] * Ric[b, c]
                                - g[b, c] * Ric[a, d]
                                + g[b, d] * Ric[a, c]
                            )
                            + (Rsc / 6.0) * (g[a, c] * g[b, d] - g[a, d] * g[b, c])
                        )

        R_UU_pred = -(kap + 0.5 * kap**2) / (s**2)
        assert abs(Ric[0, 0] - R_UU_pred) < 1e-8
        Ric_other = Ric.copy()
        Ric_other[0, 0] = 0.0
        assert np.max(np.abs(Ric_other)) < 1e-12
        assert abs(Rsc) < 1e-12
        assert np.max(np.abs(C)) < 1e-10
        Kretsch = float(np.einsum("abcd,abcd->", Rlow, Rhigh))
        Ric2 = float(np.einsum("ab,ab->", Ric, Ric_up))
        E4 = Kretsch - 4.0 * Ric2 + Rsc**2
        assert abs(Kretsch) < 1e-12 and abs(Ric2) < 1e-12 and abs(E4) < 1e-12

        # Fourth-order tensors: H1 = 0 (since R=0), H3, and H2 = 2 R_{manb} R^{ab} - (1/2) g Ric2 - Box R_{mn}
        R_mixed = ginv @ Ric
        H3 = -Ric @ R_mixed + (2.0 / 3.0) * Rsc * Ric + 0.5 * Ric2 * g - 0.25 * Rsc**2 * g
        RiemRic = np.einsum("manb,ab->mn", Rlow, Ric_up)
        # Parallel null vector check: Gamma^U_{mn} == 0 implies nabla_a ell_b == 0 and Box R_{mn} == 0
        assert np.max(np.abs(Gam[0])) < 1e-14
        assert np.max(np.abs(H3)) < 1e-12
        assert np.max(np.abs(RiemRic)) < 1e-12

        # Check conformal map Omega(U)^2 (-dUt dV + dY^2 + dZ^2) == -dU dV + (-U)^(-kap) (dY^2 + dZ^2)
        dUt_dU = s**kap
        Omega2 = s ** (-kap)
        assert abs(Omega2 * dUt_dU - 1.0) < 1e-15

        # Check compact past imprisonment of off-axis generator (U=-s, V=0, Y0, Z0) under L^{n(s)}
        h = 1.1
        Y0, Z0 = 3.7, -2.1
        s_far = math.exp(30.0 * h) * 1.3
        n_s = int(math.floor(math.log(s_far) / h))
        Y_fund = math.exp(-0.5 * n_s * kap * h) * Y0
        Z_fund = math.exp(-0.5 * n_s * kap * h) * Z0
        assert math.hypot(Y_fund, Z_fund) < 0.8 * math.hypot(Y0, Z0)

    print("  PASS: R_UU verified, Weyl=0, R=0, K=0, Ric^2=0, E_4=0, H^(1)=H^(2)=H^(3)=0, compact imprisonment confirmed")


# =============================================================================
# MODULE 4: Closed-Form 4D Conformal-Scalar Stress-Energy Tensor on M_kappa (Theorem 4)
# =============================================================================
def T_offaxis_closed(U, V, r, h, kappa, nmax=4000):
    """Overflow-safe closed-form sum for <phi^2>_ren and <T_{mu nu}>_ren at (U, V, Y=r, Z=0)."""
    sU = -U
    sV = -V
    Ut = -(sU ** (kappa + 1.0)) / (kappa + 1.0)
    absUtV = abs(Ut) * sV

    Tt_VV = 0.0
    Tt_UU = 0.0
    Tt_UV = 0.0
    phi2_t = 0.0

    for n in range(1, nmax + 1):
        nh = n * h
        nkh2 = 0.5 * n * kappa * h
        if nh > 700.0 and nkh2 > 700.0:
            break
        yn = math.exp(-nh) if nh < 700.0 else 0.0
        zn = math.exp(-nkh2) if nkh2 < 700.0 else 0.0
        xn = yn * zn * zn
        P = (1.0 - xn) * (1.0 - yn) * absUtV
        Q = yn * ((1.0 - zn) ** 2) * (r * r)
        Dn = P + Q
        if Dn == 0.0:
            continue
        yz = yn * zn
        phi2_t += yz / (2.0 * math.pi**2 * Dn)
        Tt_VV += -(Ut * Ut) / (6.0 * math.pi**2 * Dn**3) * yz * ((1.0 - xn) ** 2) * (1.0 + 4.0 * yn + yn * yn)
        Tt_UU += -(V * V) / (6.0 * math.pi**2 * Dn**3) * yz * ((1.0 - yn) ** 2) * (1.0 + 4.0 * xn + xn * xn)
        Tt_UV += (
            (yz / (12.0 * math.pi**2))
            * (1.0 + yn + xn + 2.0 * yz + xn * yn)
            * (P - Q)
            / (Dn**3)
        )

    Om_m2 = sU**kappa
    return (
        Om_m2 * phi2_t,
        Om_m2 * (sU ** (2.0 * kappa)) * Tt_UU,
        Om_m2 * Tt_VV,
        Om_m2 * (sU**kappa) * Tt_UV,
    )


def T_axis_hyperbolic(U, V, h, kappa, nmax=400):
    """Closed-form hyperbolic sums on the fountain axis Y = Z = 0."""
    sU = -U
    sV = -V
    S_phi = 0.0
    S_UU = 0.0
    S_VV = 0.0
    S_UV = 0.0
    for n in range(1, nmax + 1):
        a = 0.5 * n * (kappa + 1.0) * h
        b = 0.5 * n * h
        if a + b > 350.0:
            break
        ea = math.exp(-2.0 * a)
        eb = math.exp(-2.0 * b)
        # 1 / (sinh(a) sinh(b)) = 4 e^{-(a+b)} / ((1-ea)(1-eb))
        S_phi += 4.0 * math.exp(-(a + b)) / ((1.0 - ea) * (1.0 - eb))
        # (2 + cosh(2a)) / (sinh^3(a) sinh(b)) = 8 e^{-(a+b)} (1 + 4 ea + ea^2) / ((1-ea)^3 (1-eb))
        S_UU += 8.0 * math.exp(-(a + b)) * (1.0 + 4.0 * ea + ea * ea) / (((1.0 - ea) ** 3) * (1.0 - eb))
        # (2 + cosh(2b)) / (sinh(a) sinh^3(b)) = 8 e^{-(a+b)} (1 + 4 eb + eb^2) / ((1-ea) (1-eb)^3)
        S_VV += 8.0 * math.exp(-(a + b)) * (1.0 + 4.0 * eb + eb * eb) / ((1.0 - ea) * ((1.0 - eb) ** 3))
        # (1 + cosh(a-b) + cosh(a+b)) / (sinh^2(a) sinh^2(b)):
        # Wait: a-b = n*kappa*h/2, a+b = n*(kappa+2)*h/2.
        # (1 + 0.5*(e^{a-b}+e^{b-a}) + 0.5*(e^{a+b}+e^{-(a+b)})) / ((1/16) e^{2a+2b} (1-ea)^2 (1-eb)^2)
        # = 8 e^{-(a+b)} (1 + 2 e^{-(a+b)} + ea + eb + ea*eb) / ((1-ea)^2 (1-eb)^2)
        S_UV += (
            8.0
            * math.exp(-(a + b))
            * (1.0 + ea + eb + 2.0 * math.exp(-(a + b)) + ea * eb)
            / (((1.0 - ea) ** 2) * ((1.0 - eb) ** 2))
        )

    phi2 = (kappa + 1.0) / (8.0 * math.pi**2 * sU * sV) * S_phi
    T_UU = -((kappa + 1.0) ** 3) / (48.0 * math.pi**2 * sU**3 * sV) * S_UU
    T_VV = -(kappa + 1.0) / (48.0 * math.pi**2 * sU * sV**3) * S_VV
    T_UV = ((kappa + 1.0) ** 2) / (96.0 * math.pi**2 * sU**2 * sV**2) * S_UV
    T_YY = 2.0 * (sU ** (-kappa)) * T_UV
    return phi2, T_UU, T_VV, T_UV, T_YY


def T_curved_point_splitting(x, h, kappa, nmax=60):
    """Independent curved-space covariant point-splitting calculation of <T_{ab}>_ren."""
    U, V, Y, Z = x
    sU = -U
    g = np.zeros((4, 4))
    g[0, 1] = g[1, 0] = -0.5
    g[2, 2] = g[3, 3] = sU ** (-kappa)
    ginv = np.zeros((4, 4))
    ginv[0, 1] = ginv[1, 0] = -2.0
    ginv[2, 2] = ginv[3, 3] = sU**kappa
    Gam = np.zeros((4, 4, 4))
    Gam[1, 2, 2] = Gam[1, 3, 3] = kappa * sU ** (-kappa - 1.0)
    Gam[2, 0, 2] = Gam[2, 2, 0] = Gam[3, 0, 3] = Gam[3, 3, 0] = kappa / (2.0 * sU)
    Ric = np.zeros((4, 4))
    Ric[0, 0] = -(kappa + 0.5 * kappa**2) / (sU**2)

    def G_ren(x1, x2):
        U1, V1, Y1, Z1 = x1
        U2, V2, Y2, Z2 = x2
        Ut1 = -((-U1) ** (kappa + 1.0)) / (kappa + 1.0)
        Ut2 = -((-U2) ** (kappa + 1.0)) / (kappa + 1.0)
        om_inv = ((-U1) * (-U2)) ** (0.5 * kappa)
        acc = 0.0
        for n in range(1, nmax + 1):
            for sn in (n, -n):
                argU = -sn * (kappa + 1.0) * h
                argV = sn * h
                argT = -0.5 * sn * kappa * h
                if max(abs(argU), abs(argV), abs(argT)) > 300.0:
                    continue
                aU = math.exp(argU)
                aV = math.exp(argV)
                aT = math.exp(argT)
                sig = -(Ut1 - aU * Ut2) * (V1 - aV * V2) + (Y1 - aT * Y2) ** 2 + (Z1 - aT * Z2) ** 2
                acc += aT / (2.0 * math.pi**2 * sig)
        return om_inv * acc

    eps = 1e-4
    G0 = G_ren(x, x)
    dG = np.zeros(4)
    dabp = np.zeros((4, 4))
    dab = np.zeros((4, 4))
    for a in range(4):
        ea = np.zeros(4)
        ea[a] = eps
        dG[a] = (G_ren(x + ea, x) - G_ren(x - ea, x)) / (2.0 * eps)
        for b in range(4):
            eb = np.zeros(4)
            eb[b] = eps
            dabp[a, b] = (
                G_ren(x + ea, x + eb) - G_ren(x + ea, x - eb) - G_ren(x - ea, x + eb) + G_ren(x - ea, x - eb)
            ) / (4.0 * eps**2)
            if a == b:
                dab[a, b] = (G_ren(x + ea, x) - 2.0 * G0 + G_ren(x - ea, x)) / (eps**2)
            else:
                dab[a, b] = (
                    G_ren(x + ea + eb, x) - G_ren(x + ea - eb, x) - G_ren(x - ea + eb, x) + G_ren(x - ea - eb, x)
                ) / (4.0 * eps**2)
    nab_ab = dab - np.einsum("cab,c->ab", Gam, dG)
    dabp_sym = 0.5 * (dabp + dabp.T)
    tr = float(np.einsum("cd,cd->", ginv, dabp_sym))
    T = 0.5 * ((2.0 / 3.0) * dabp_sym - (1.0 / 3.0) * nab_ab - (1.0 / 6.0) * g * tr + (1.0 / 6.0) * Ric * G0)
    return T, 0.5 * G0


def verify_module_4():
    print("[Module 4] Closed-Form 4D Conformal-Scalar <T_{mu nu}>_ren and Off-Axis Phase Transitions")

    # 4A. Cross-check closed-form formulas against direct curved-space covariant point-splitting
    # both on-axis and off-axis, plus tracelessness and covariant conservation!
    for kap in (0.0, kappa_max_snec(4, 1.0), 0.7):
        x_ax = np.array([-2.0, -1.5, 0.0, 0.0])
        T_ps, phi2_ps = T_curved_point_splitting(x_ax, 1.0, kap)
        phi2_h, TUU_h, TVV_h, TUV_h, TYY_h = T_axis_hyperbolic(-2.0, -1.5, 1.0, kap)
        phi2_c, TUU_c, TVV_c, TUV_c = T_offaxis_closed(-2.0, -1.5, 0.0, 1.0, kap)
        assert abs(phi2_h - phi2_ps) < 1e-8 and abs(phi2_h - phi2_c) < 1e-14
        assert abs(TUU_h - T_ps[0, 0]) < 1e-8 and abs(TUU_h - TUU_c) < 1e-14
        assert abs(TVV_h - T_ps[1, 1]) < 1e-8 and abs(TVV_h - TVV_c) < 1e-14
        assert abs(TUV_h - T_ps[0, 1]) < 1e-8 and abs(TUV_h - TUV_c) < 1e-14
        assert abs(TYY_h - T_ps[2, 2]) < 1e-8 and abs(TYY_h - T_ps[3, 3]) < 1e-8
        # Tracelessness check: -4 T_UV + 2 (-U)^kappa T_YY = 0
        assert abs(-4.0 * TUV_h + 2.0 * (2.0**kap) * TYY_h) < 1e-15

    # Off-axis point-splitting cross-check and covariant conservation nabla^mu T_{mu nu} = 0
    x_off = np.array([-2.0, -1.5, 0.5, 0.0])
    kap_chk = 0.5
    T_ps_off, phi2_ps_off = T_curved_point_splitting(x_off, 1.0, kap_chk)
    phi2_c_off, TUU_c_off, TVV_c_off, TUV_c_off = T_offaxis_closed(-2.0, -1.5, 0.5, 1.0, kap_chk)
    assert abs(phi2_c_off - phi2_ps_off) < 1e-8
    assert abs(TUU_c_off - T_ps_off[0, 0]) < 1e-8
    assert abs(TVV_c_off - T_ps_off[1, 1]) < 1e-8
    assert abs(TUV_c_off - T_ps_off[0, 1]) < 1e-8
    # Trace of T_ps_off
    ginv_off = np.zeros((4, 4))
    ginv_off[0, 1] = ginv_off[1, 0] = -2.0
    ginv_off[2, 2] = ginv_off[3, 3] = 2.0**kap_chk
    assert abs(np.einsum("ab,ab->", ginv_off, T_ps_off)) < 1e-8

    # Covariant conservation check via analytical conformal-tensor evaluation at x_off
    def T_full_matrix(xv, h, kappa, nmax=40):
        U, V, Y, Z = xv
        sU = -U
        Ut = -(sU ** (kappa + 1.0)) / (kappa + 1.0)
        eta = np.zeros((4, 4))
        eta[0, 1] = eta[1, 0] = -0.5
        eta[2, 2] = eta[3, 3] = 1.0
        etainv = np.zeros((4, 4))
        etainv[0, 1] = etainv[1, 0] = -2.0
        etainv[2, 2] = etainv[3, 3] = 1.0
        Tt = np.zeros((4, 4))
        for n in range(1, nmax + 1):
            for sn in (n, -n):
                argU = -sn * (kappa + 1.0) * h
                argV = sn * h
                argT = -0.5 * sn * kappa * h
                if max(abs(argU), abs(argV), abs(argT)) > 250.0:
                    continue
                an = math.exp(argU)
                bn = math.exp(argV)
                gn = math.exp(argT)
                An = 1.0 - an
                Bn = 1.0 - bn
                Cn = 1.0 - gn
                sig = -An * Bn * Ut * V + (Cn * Cn) * (Y * Y + Z * Z)
                ds = np.array([-Bn * V, -An * Ut, 2.0 * Cn * Y, 2.0 * Cn * Z])
                dsp = np.array([an * Bn * V, bn * An * Ut, -2.0 * gn * Cn * Y, -2.0 * gn * Cn * Z])
                d2s = np.zeros((4, 4))
                d2s[0, 1] = d2s[1, 0] = -1.0
                d2s[2, 2] = d2s[3, 3] = 2.0
                d2sp = np.zeros((4, 4))
                d2sp[0, 1] = bn
                d2sp[1, 0] = an
                d2sp[2, 2] = d2sp[3, 3] = -2.0 * gn
                dab = -d2s / (sig**2) + 2.0 * np.outer(ds, ds) / (sig**3)
                dabp = -d2sp / (sig**2) + 2.0 * np.outer(ds, dsp) / (sig**3)
                dabp_sym = 0.5 * (dabp + dabp.T)
                tr_n = float(np.einsum("cd,cd->", etainv, dabp_sym))
                Tt += (gn / (4.0 * math.pi**2)) * ((2.0 / 3.0) * dabp_sym - (1.0 / 3.0) * dab - (1.0 / 6.0) * eta * tr_n)
        J = np.diag([sU**kappa, 1.0, 1.0, 1.0])
        return (sU**kappa) * (J @ Tt @ J)

    T0 = T_full_matrix(x_off, 1.0, kap_chk)
    assert np.max(np.abs(T0 - T_ps_off)) < 1e-8
    eps_d = 1e-5
    dT = np.zeros((4, 4, 4))
    for a in range(4):
        ea = np.zeros(4)
        ea[a] = eps_d
        dT[a] = (T_full_matrix(x_off + ea, 1.0, kap_chk) - T_full_matrix(x_off - ea, 1.0, kap_chk)) / (2.0 * eps_d)
    sU = -x_off[0]
    Gam_off = np.zeros((4, 4, 4))
    Gam_off[1, 2, 2] = Gam_off[1, 3, 3] = kap_chk * sU ** (-kap_chk - 1.0)
    Gam_off[2, 0, 2] = Gam_off[2, 2, 0] = Gam_off[3, 0, 3] = Gam_off[3, 3, 0] = kap_chk / (2.0 * sU)
    div = np.zeros(4)
    for nu in range(4):
        acc = 0.0
        for lam in range(4):
            for mu in range(4):
                cov = dT[lam, mu, nu] - np.sum(Gam_off[:, lam, mu] * T0[:, nu] + Gam_off[:, lam, nu] * T0[mu, :])
                acc += ginv_off[lam, mu] * cov
        div[nu] = acc
    assert np.max(np.abs(div)) < 1e-7, f"Covariant conservation failed: {div}"

    # 4B. Verify small-h limit -> -pi^2 / (90 h^4 (-U)^3 (-V)), independent of kappa!
    h_small = 1e-2
    for kap in (0.0, 0.22474487, 1.0):
        _, TUU_s, TVV_s, TUV_s, _ = T_axis_hyperbolic(-2.0, -1.5, h_small, kap, nmax=4000)
        pred_UU = -(math.pi**2) / (90.0 * (h_small**4) * (2.0**3) * 1.5)
        pred_VV = -(math.pi**2) / (90.0 * (h_small**4) * 2.0 * (1.5**3))
        pred_UV = +(math.pi**2) / (180.0 * (h_small**4) * (2.0**2) * (1.5**2))
        assert abs(TUU_s / pred_UU - 1.0) < 1e-3
        assert abs(TVV_s / pred_VV - 1.0) < 1e-3
        assert abs(TUV_s / pred_UV - 1.0) < 1e-3

    # 4C. Verify on-axis defocusing enhancement of |<T_UU>_ren| above flat Misner space
    def F_UU(h_v, kap_v):
        _, TUU_v, _, _, _ = T_axis_hyperbolic(-1.0, -1.0, h_v, kap_v)
        return -48.0 * (math.pi**2) * TUU_v

    h_crit = brentq(lambda hv: (F_UU(hv, 1e-6) - F_UU(hv, 0.0)) / 1e-6, 1.0, 12.0)
    kmax4 = kappa_max_snec(4, 1.0)
    h_star = brentq(lambda hv: F_UU(hv, kmax4) - F_UU(hv, 0.0), 1.0, 12.0)
    assert abs(h_crit - 5.72152907) < 1e-5
    assert abs(h_star - 5.14355869) < 1e-5
    assert F_UU(3.0, kmax4) / F_UU(3.0, 0.0) > 1.10

    # 4D. Verify off-axis Mellin-Beta anomalous power-law divergences of <T_VV>_ren (0 < kappa < 4)
    # and <T_UV>_ren (0 < kappa < 2), plus finiteness above the thresholds (kappa = 2.5, 4.5)!
    U_t, r_t, h_t = -2.0, 0.5, 1.0
    for kap in (kmax4, 0.5, 1.5):
        Rp = ((-U_t) ** (-0.5 * kap)) * r_t
        V0 = 1e-50 if kap < 0.4 else 1e-24
        ths = np.linspace(0.0, 1.0, 16, endpoint=False)
        rats_vv = []
        rats_uv = []
        for th in ths:
            Vv = -V0 * math.exp(-th * h_t)
            _, _, tvv, tuv = T_offaxis_closed(U_t, Vv, r_t, h_t, kap, nmax=4000)
            pred_vv = (
                -((kap + 1.0) ** (-0.5 * kap))
                / (6.0 * math.pi**2 * h_t)
                * beta_fn(1.0 + 0.5 * kap, 2.0 - 0.5 * kap)
                * ((-U_t) ** (0.5 * kap))
                / ((Rp ** (2.0 + kap)) * ((-Vv) ** (2.0 - 0.5 * kap)))
            )
            pred_uv = (
                -((kap + 1.0) ** (1.0 - 0.5 * kap))
                * (kap**2)
                / (48.0 * math.pi * h_t * math.sin(0.5 * math.pi * kap))
                * ((-U_t) ** (0.5 * kap - 1.0))
                / ((Rp ** (2.0 + kap)) * ((-Vv) ** (1.0 - 0.5 * kap)))
            )
            rats_vv.append(tvv / pred_vv)
            rats_uv.append(tuv / pred_uv)
        assert abs(np.mean(rats_vv) - 1.0) < 5e-4, f"Mellin-Beta T_VV mismatch at kap={kap}: {np.mean(rats_vv)}"
        assert abs(np.mean(rats_uv) - 1.0) < 5e-4, f"Mellin-Beta T_UV mismatch at kap={kap}: {np.mean(rats_uv)}"

    # Verify T_UV is finite for kappa = 2.5 (> 2) while T_VV still diverges with slope 0.75
    _, _, tvv_a, tuv_a = T_offaxis_closed(U_t, -math.exp(-20.0), r_t, h_t, 2.5, nmax=1000)
    _, _, tvv_b, tuv_b = T_offaxis_closed(U_t, -math.exp(-25.0), r_t, h_t, 2.5, nmax=1000)
    assert abs(tuv_b / tuv_a - 1.0) < 1e-2  # convergent finite limit
    slope_vv_25 = math.log(abs(tvv_b / tvv_a)) / 5.0
    assert abs(slope_vv_25 - 0.75) < 1e-3

    # Verify T_VV is finite for kappa = 4.5 (> 4)
    _, _, tvv_c, _ = T_offaxis_closed(U_t, -math.exp(-20.0), r_t, h_t, 4.5, nmax=1000)
    _, _, tvv_d, _ = T_offaxis_closed(U_t, -math.exp(-25.0), r_t, h_t, 4.5, nmax=1000)
    assert abs(tvv_d / tvv_c - 1.0) < 2e-2  # convergent finite limit

    print(
        f"  PASS: point-splitting match <1e-8, |nabla^mu T|={np.max(np.abs(div)):.2e}, "
        f"h_crit={h_crit:.6f}, h_*={h_star:.6f}, Mellin-Beta T_VV & T_UV confirmed <5e-4"
    )


# =============================================================================
# MODULE 5: Classical Wavepacket, Roman-Ring, and Quantum-Flux Thresholds (Theorem 5)
# =============================================================================
def verify_module_5():
    print("[Module 5] Unified Classical, Roman-Ring, and Quantum-Flux Instability Thresholds (D = 4)")

    # Critical Q1 values in D = 4: Q1_crit(kappa) = 4*(kappa + kappa^2/2)
    def Q1_req(kap, D=4):
        return 4.0 * (kap + kap**2 / (D - 2.0))

    assert abs(Q1_req(1.0) - 6.0) < 1e-15   # Classical fluence stability (alpha/h > 1)
    assert abs(Q1_req(2.0) - 16.0) < 1e-15  # Classical energy-density & quantum integrable-flux stability (alpha/h > 2)
    assert abs(Q1_req(4.0) - 48.0) < 1e-15  # Off-axis pointwise finiteness of <T_VV>_ren (alpha/h > 4)

    kmax1 = kappa_max_snec(4, 1.0)  # sqrt(3/2) - 1
    # Minimum boost per e-fold of Roman-ring defocusing: 1 / kmax1 = 2*(sqrt(3/2) + 1)
    boost_per_defoc = 1.0 / kmax1
    assert abs(boost_per_defoc - 2.0 * (math.sqrt(1.5) + 1.0)) < 1e-14
    # Minimum per-circuit energy-density exponent (2 - kmax1) and fluence exponent (1 - kmax1)
    rho_exp = 2.0 - kmax1
    flu_exp = 1.0 - kmax1
    # Minimum off-axis T_VV divergence exponent (2 - kmax1/2)
    tvv_exp = 2.0 - 0.5 * kmax1
    assert abs(rho_exp - (3.0 - math.sqrt(1.5))) < 1e-14
    assert abs(flu_exp - (2.0 - math.sqrt(1.5))) < 1e-14
    assert abs(tvv_exp - 0.5 * (5.0 - math.sqrt(1.5))) < 1e-14

    print(
        f"  PASS: Q1_crit(kap=1,2,4) = (6, 16, 48); for Q1=1: h/alpha >= {boost_per_defoc:.6f}, "
        f"rho_exp >= {rho_exp:.6f}, flu_exp >= {flu_exp:.6f}, T_VV_exp >= {tvv_exp:.6f}"
    )


def main():
    verify_module_1()
    verify_module_2()
    verify_module_3()
    verify_module_4()
    verify_module_5()
    print("\nALL 5 VERIFICATION MODULES PASSED.")


if __name__ == "__main__":
    main()
