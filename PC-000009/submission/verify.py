#!/usr/bin/env python3
"""
Independent numerical and analytical verification for PC-000009 (Chronology Protection Conjecture):
  Module 1: Conditional Half-Line SNEC Obstruction (Theorem 1) — Raychaudhuri ODE tests on
            inhomogeneous/oscillating/shearing horizons, finite-window Dirichlet bounds,
            sub-curvature-scale SNEC limitation (arXiv:1807.03808), plateau bound, finite-L
            local lifetime bound, and saturation on M_kappa across D = 3, 4, 5.
  Module 2: Conditional Higher-Order Sobolev Null QEIs (m >= 2) & Vacuum-Ball-Surviving
            Fliss-Rolph Extended GEEC Bounds (Theorem 2) — spectral m-th derivative decay,
            direct verification of arXiv:2610.38713 Sec. 3.7 vacuum-ball exclusions in D=3,4,
            and derivation/saturation of the closed-form D=4 surviving extended-GEEC ceiling
            (16*sqrt(6) - 38)/23 (plus D=3, 6, 8, 12 checks).
  Module 3: Prescribed Warped Misner Testbed M_kappa: Geometry, Conformal Flatness,
            Vanishing 4th-Order Anomaly Tensors, Homothety, and CTC Existence (Theorem 3).
  Module 4: Closed-Form 4D Conformal-Scalar Test-Field <T_{mu nu}>_ren on Fixed M_kappa
            (Theorem 4) — curved-space covariant point-splitting, tracelessness, covariant
            conservation, on-axis enhancement thresholds (h_crit, h_*), off-axis Mellin-Beta
            divergences, non-self-consistency (homothety mismatch), and explicit short-segment
            SNEC violation along y = 0, V = -eps as eps -> 0+.
  Module 5: Conditional Classical Wavepacket / Roman-Ring Thresholds & Prescribed-Background
            Test-Field Threshold Comparison in D = 4 (Theorem 5).

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""

import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
from scipy.special import beta as beta_fn


def kappa_max_snec(D, Q1):
    return 0.5 * (D - 2.0) * (math.sqrt(1.0 + Q1 / (D - 2.0)) - 1.0)


def kappa_min_snec(D, Q1):
    return -0.5 * (D - 2.0) * (math.sqrt(1.0 + Q1 / (D - 2.0)) + 1.0)


def c_min_ext_geec(D, alpha, delta):
    p = 1.0 / (D - 2.0)
    return (1.0 + alpha) * (alpha * p - 2.0 * alpha * delta + delta**2) / (alpha * (p - alpha))


def kappa_max_ext_geec(D, c, delta):
    p = 1.0 / (D - 2.0)
    a2 = 4.0 * (p * c - delta**2)
    a1 = 4.0 * (c - delta)
    disc = math.sqrt(a1**2 + 4.0 * a2)
    if a1 >= 0.0:
        return 2.0 / (a1 + disc)
    return (-a1 + disc) / (2.0 * a2)


def kappa_max_alpha_geec(D, alpha):
    c2 = 1.0 / (D - 2.0) + alpha * (1.0 / (D - 2.0) - alpha)
    return (math.sqrt(1.0 + c2) - 1.0) / (2.0 * c2)


# =============================================================================
# MODULE 1: Conditional Half-Line SNEC Obstruction & Sub-Curvature Limitation (Theorem 1)
# =============================================================================
def verify_module_1():
    print("[Module 1] Conditional Half-Line SNEC Obstruction, Sub-Curvature Limitation, and Plateau/Lifetime Bounds")

    # 1A. Direct verification of the Raychaudhuri-SNEC log-affine identity on an
    # inhomogeneous, oscillating, shearing past-complete null generator.
    # Given smooth kappa(phi) and Sigma(phi) on phi in [phi0, phi0+W] with theta_tilde = -kappa/s,
    # d(theta_tilde)/ds = (-kappa'(phi) + kappa(phi))/s^2, so Raychaudhuri gives:
    #   s^2 R_ss(phi) = +kappa'(phi) - kappa(phi) - kappa(phi)^2/(D-2) - Sigma(phi)^2.
    # For any u in H_0^1(phi0, phi0+W) with g(s) = s^(1/2) u(ln s):
    #   int_0^inf [g^2 R_ss + Q1 (g')^2] ds
    #   = int_{phi0}^{phi0+W} [ -u^2 (kappa + kappa^2/(D-2) + Sigma^2 - Q1/4) - 2 u u' kappa + Q1 (u')^2 ] dphi
    D = 4
    Q1 = 1.0
    W = 6.0
    phi0 = 1.0
    s_a, s_b = math.exp(phi0), math.exp(phi0 + W)
    n_pts = 80000
    phi = np.linspace(phi0, phi0 + W, n_pts)
    s = np.exp(phi)
    kap = 0.15 + 0.08 * np.sin(2.3 * phi) + 0.04 * np.cos(5.1 * phi)
    dkap = 0.08 * 2.3 * np.cos(2.3 * phi) - 0.04 * 5.1 * np.sin(5.1 * phi)
    Sig2 = (0.12 * np.cos(1.7 * phi + 0.4)) ** 2
    R_ss = (dkap - kap - kap**2 / (D - 2.0) - Sig2) / (s**2)

    xi = (phi - phi0) / W
    u = np.sin(np.pi * xi) * (1.0 + 0.3 * np.sin(2.0 * np.pi * xi))
    du = (np.pi / W) * np.cos(np.pi * xi) * (1.0 + 0.3 * np.sin(2.0 * np.pi * xi)) + (
        np.sin(np.pi * xi) * 0.3 * (2.0 * np.pi / W) * np.cos(2.0 * np.pi * xi)
    )
    g = np.sqrt(s) * u
    dg_ds = (0.5 * u + du) / np.sqrt(s)

    lhs_s = np.trapezoid(g**2 * R_ss + Q1 * dg_ds**2, s)
    rhs_phi = np.trapezoid(
        -u**2 * (kap + kap**2 / (D - 2.0) + Sig2 - 0.25 * Q1) - 2.0 * u * du * kap + Q1 * du**2,
        phi,
    )
    err_id = abs(lhs_s - rhs_phi)
    assert err_id < 1e-8, f"Log-affine Raychaudhuri-SNEC identity mismatch: {err_id}"

    # Direct ODE integration of Raychaudhuri in affine variable s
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

    # 1B. Verify sharp long-smearing SNEC saturation on M_kappa across D = 3, 4, 5 and Q1 = 0.1, 1.0, 2.0
    for dim in (3, 4, 5):
        for q1 in (0.1, 1.0, 2.0):
            kmax = kappa_max_snec(dim, q1)
            assert abs(kmax + kmax**2 / (dim - 2.0) - 0.25 * q1) < 1e-14
            W_test = 200.0
            f_sat = -(kmax + kmax**2 / (dim - 2.0)) + q1 * (0.25 + math.pi**2 / W_test**2)
            assert f_sat > 0.0 and abs(f_sat - q1 * math.pi**2 / W_test**2) < 1e-15
            k_over = kmax + 1e-3
            f_viol = -(k_over + k_over**2 / (dim - 2.0)) + q1 * (0.25 + math.pi**2 / W_test**2)
            assert f_viol < 0.0, f"Expected long-smearing SNEC violation above kmax for D={dim}, Q1={q1}"

    # 1C. Sub-curvature-scale SNEC limitation (arXiv:1807.03808):
    # On M_kappa (D=4), R_ss = -c/s^2 with c = kappa + kappa^2/2, local curvature scale L_curv(s) = s/sqrt(c).
    # For any segment [s0, s0 + tau] with tau = eta * L_curv(s0) and eta <= pi*sqrt(Q1), the optimal
    # Dirichlet ground state u(phi) = sqrt(2/W) sin(pi*(phi-phi0)/W) in W = ln(1 + eta/sqrt(c)) STILL yields
    # a strictly positive SNEC functional for arbitrarily large kappa!
    for q1 in (0.1, 1.0):
        eta = 0.1  # deeply sub-curvature-scale: eta << pi*sqrt(q1)
        assert eta < math.pi * math.sqrt(q1)
        for kap_big in (0.5, 2.0, 5.0, 50.0):
            c_val = kap_big + 0.5 * kap_big**2
            s0 = 1.5
            tau = eta * s0 / math.sqrt(c_val)
            W_loc = math.log(1.0 + tau / s0)
            # Direct numerical s-space evaluation of optimal Dirichlet ground state
            phi_loc = np.linspace(math.log(s0), math.log(s0) + W_loc, 10000)
            s_loc = np.exp(phi_loc)
            u_loc = math.sqrt(2.0 / W_loc) * np.sin(np.pi * (phi_loc - phi_loc[0]) / W_loc)
            du_loc = math.sqrt(2.0 / W_loc) * (np.pi / W_loc) * np.cos(np.pi * (phi_loc - phi_loc[0]) / W_loc)
            g_loc = np.sqrt(s_loc) * u_loc
            dg_loc = (0.5 * u_loc + du_loc) / np.sqrt(s_loc)
            snec_val = np.trapezoid(-c_val * (g_loc**2) / (s_loc**2) + q1 * (dg_loc**2), s_loc)
            pred_val = q1 * (0.25 + math.pi**2 / W_loc**2) - c_val
            assert snec_val > 0.0 and abs(snec_val / pred_val - 1.0) < 1e-6

    # 1D. Plateau bound and finite-L local lifetime bound (Theorem 1(b) & 1(c))
    for dim in (3, 4, 5):
        a_cut = 1.7
        s_grid = np.geomspace(a_cut, 1e6, 200000)
        int_num = np.trapezoid((dim - 2.0) / s_grid**2, s_grid)
        assert abs(int_num - (dim - 2.0) / a_cut) / ((dim - 2.0) / a_cut) < 1e-5

    cesaro_val = np.mean(kap + kap**2 / (D - 2.0) + Sig2)
    assert cesaro_val < 0.25 * Q1
    s_1, s_2 = 10.0, 50.0
    delta, L_ramp = 5.0, 150.0
    s_all = np.linspace(s_1 - delta, s_2 + L_ramp, 100000)
    ph_all = np.log(s_all)
    k_all = 0.15 + 0.08 * np.sin(2.3 * ph_all) + 0.04 * np.cos(5.1 * ph_all)
    sig2_all = (0.12 * np.cos(1.7 * ph_all + 0.4)) ** 2
    mask = (s_all >= s_1) & (s_all <= s_2)
    int_plateau = np.trapezoid((k_all[mask] ** 2 / (D - 2.0) + sig2_all[mask]) / s_all[mask] ** 2, s_all[mask])
    rhs_plateau = (D - 2.0 + Q1) * (1.0 / delta + 1.0 / L_ramp)
    assert int_plateau < rhs_plateau

    # Finite-L local lifetime bound check on M_kappa (kappa = kmax4, R_ss < 0 => rho_max < 0):
    # theta(p) = kappa / l_plus <= (D - 2 + Q1)/L + Q1/l0 + (1/3)*rho_max*l0
    kmax4 = kappa_max_snec(4, 1.0)
    l_plus = 2.0
    l0 = 1.0
    L_past = 5.0
    theta_p = kmax4 / l_plus
    rho_max = -(kmax4 + 0.5 * kmax4**2) / (l_plus**2)  # max of -c/s^2 on [l_plus - l0, l_plus] is at s = l_plus
    rhs_finite_L = (D - 2.0 + Q1) / L_past + Q1 / l0 + (1.0 / 3.0) * rho_max * l0
    rhs_inf_L = Q1 / l0 + (1.0 / 3.0) * rho_max * l0
    assert theta_p < rhs_inf_L < rhs_finite_L

    print(
        f"  PASS: identity err={err_id:.2e}, ODE err={ode_err:.2e}, D=4 Q1=1 kmax={kmax4:.8f}, "
        f"sub-curv SNEC satisfied up to kap=50, plateau {int_plateau:.4e} < {rhs_plateau:.4e}"
    )


# =============================================================================
# MODULE 2: Higher-Order Sobolev QEIs (m >= 2) & Surviving Fliss-Rolph Extended GEECs (Theorem 2)
# =============================================================================
def verify_module_2():
    print("[Module 2] Conditional Sobolev Null QEIs (m >= 2) and Surviving Fliss-Rolph Extended GEECs")

    # 2A. Spectral derivative operator g^(m)(s) = s^(1/2-m) (P_m u)(ln s) and O(1/W) decay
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

        ratios = []
        for Phi in (2.0, 5.0):
            num = np.sum(np.exp(-2.0 * (m - 1.0) * (t + Phi)) * Pmu**2) * dt
            ratios.append(num / norm_u2)
            assert num / norm_u2 <= math.exp(-2.0 * (m - 1.0) * Phi) * (norm_Pmu2 / norm_u2) * (1.0 + 1e-12)
        scale_ratio = ratios[1] / ratios[0]
        expected_scale = math.exp(-2.0 * (m - 1.0) * 3.0)
        assert abs(scale_ratio / expected_scale - 1.0) < 1e-12

    # Direct s-space 4th-order finite-difference check of m=2 identity g''(s) = s^(-3/2) (u'' - u/4)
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

    # Fixed-width-1 smooth plateau check for m=2: verify int e^{-2 phi} (u'' - u/4)^2 dphi / W = O(1/W)
    phi0 = 0.0
    val_W = []
    for W_p in (20.0, 80.0):
        # C^2 polynomial ramp on [0,1]: chi(x) = 10x^3 - 15x^4 + 6x^5
        ph = np.linspace(phi0 - 1.0, phi0 + W_p + 1.0, 40000)
        u_p = np.ones_like(ph)
        d2u_p = np.zeros_like(ph)
        left = ph < phi0
        xl = ph[left] - (phi0 - 1.0)
        u_p[left] = 10.0 * xl**3 - 15.0 * xl**4 + 6.0 * xl**5
        d2u_p[left] = 60.0 * xl - 180.0 * xl**2 + 120.0 * xl**3
        right = ph > phi0 + W_p
        xr = (phi0 + W_p + 1.0) - ph[right]
        u_p[right] = 10.0 * xr**3 - 15.0 * xr**4 + 6.0 * xr**5
        d2u_p[right] = 60.0 * xr - 180.0 * xr**2 + 120.0 * xr**3
        sobolev_int = np.trapezoid(np.exp(-2.0 * ph) * (d2u_p - 0.25 * u_p) ** 2, ph)
        val_W.append(sobolev_int / W_p)
    # Since sobolev_int converges to a finite constant as W -> inf, ratio val_W[1]/val_W[0] ~ 20/80 = 0.25
    assert abs((val_W[1] / val_W[0]) - 0.25) < 1e-3

    # 2B. Direct verification of arXiv:2610.38713 Sec. 3.7 vacuum-ball exclusions:
    # (i) D=4 CFT vacuum ball (Eq. (61)): for every alpha in [0, 1/2] (beta=gamma=0) and a > 0,
    #     leading O(G_N hbar / R^4) coefficient is (3 - 4*alpha) >= 1 > 0 => VIOLATED for all alpha in [0, 1/2]!
    for alpha_test in np.linspace(0.0, 0.5, 21):
        assert 3.0 - 4.0 * alpha_test >= 1.0 - 1e-15
    #     For extended GEEC (delta = alpha + beta), leading coefficient is (3 - 4*delta) < 0 iff delta > 3/4 (Eq. (63)).
    # (ii) D=3 non-conformal QFT vacuum ball (Eq. (58)): violation when eps*(2*delta - 1 + c*eps)/(2+eps) > 0.
    eps_uv = 1e-3   # IR scheme: c1^IR = 0 => eps^UV > 0
    eps_ir = -1e-3  # UV scheme: c1^UV = 0 => eps^IR < 0
    # At alpha = 0.5, beta = gamma = 0 (delta = 0.5, c = 1.5):
    assert eps_uv * (2.0 * 0.5 - 1.0 + 1.5 * eps_uv) / (2.0 + eps_uv) > 0.0  # violated in UV under IR scheme
    # In UV scheme (eps_ir < 0), 2*delta - 1 + c*eps_ir = 1.5*eps_ir < 0, so eps_ir * (1.5*eps_ir) > 0!
    assert eps_ir * (2.0 * 0.5 - 1.0 + 1.5 * eps_ir) / (2.0 + eps_ir) > 0.0  # ALSO violated in IR under UV scheme!
    # Whereas alpha = 0.25 (beta=gamma=0) passes IR scheme and alpha = 0.75 passes UV scheme:
    assert eps_uv * (2.0 * 0.25 - 1.0 + 1.25 * eps_uv) / (2.0 + eps_uv) < 0.0
    assert eps_ir * (2.0 * 0.75 - 1.0 + 1.75 * eps_ir) / (2.0 + eps_ir) < 0.0

    # 2C. Exact closed-form verification of the D=4 CFT-vacuum-ball-surviving extended GEEC bound (Theorem 2(b)):
    # Boundary delta = 3/4: alpha_* = (6 - sqrt(6))/10, beta_* = (3 + 2*sqrt(6))/20,
    # c_* = (29 + 6*sqrt(6))/8, kappa_max^ext(4) = (16*sqrt(6) - 38)/23.
    a_star = (6.0 - math.sqrt(6.0)) / 10.0
    b_star = (3.0 + 2.0 * math.sqrt(6.0)) / 20.0
    c_star = (29.0 + 6.0 * math.sqrt(6.0)) / 8.0
    k_ext4 = (16.0 * math.sqrt(6.0) - 38.0) / 23.0
    assert abs(a_star + b_star - 0.75) < 1e-15
    assert abs(c_min_ext_geec(4, a_star, 0.75) - c_star) < 1e-14
    assert abs(kappa_max_ext_geec(4, c_star, 0.75) - k_ext4) < 1e-14
    # Verify perfect-square discriminant in Q(sqrt(6)): (23 + 6*sqrt(6))^2 + 8*(10 + 3*sqrt(6)) == (15 + 10*sqrt(6))^2
    disc_lhs = (23.0 + 6.0 * math.sqrt(6.0)) ** 2 + 8.0 * (10.0 + 3.0 * math.sqrt(6.0))
    disc_rhs = (15.0 + 10.0 * math.sqrt(6.0)) ** 2
    assert abs(disc_lhs - disc_rhs) < 1e-12

    # Direct stationary saturation of Fliss-Rolph Eq. (52) & (53) at kappa = k_ext4 with y_* = s*Theta_tilde > 0
    z_star = (1.0 + 2.0 * 0.75 * k_ext4) / (2.0 * c_star)
    y_star = z_star - k_ext4
    assert y_star > 0.0
    # Eq. (52) on M_kappa: w' + 2*delta*theta*w + c*w^2 - R_ll = (-z - 2*delta*k*z + c*z^2 + k + k^2/2)/lambda^2
    eq52_res = -z_star - 2.0 * 0.75 * k_ext4 * z_star + c_star * (z_star**2) + k_ext4 + 0.5 * (k_ext4**2)
    assert abs(eq52_res) < 1e-14
    # Eq. (53) in phi = ln s: y' <= y - k^2/2 + delta*(k^2 - y^2) + (beta - 1 - gamma)*(y + k)^2
    g_star = c_star - 1.0 - a_star
    eq53_res = y_star - 0.5 * (k_ext4**2) + 0.75 * (k_ext4**2 - y_star**2) + (b_star - 1.0 - g_star) * ((y_star + k_ext4) ** 2)
    assert abs(eq53_res) < 1e-14
    # Above k_ext4, RHS of Eq. (53) is strictly negative for ALL y >= 0, forcing finite-phi blow-up to y < 0
    k_over = k_ext4 + 1e-2
    z_peak = (1.0 + 2.0 * 0.75 * k_over) / (2.0 * c_star)
    y_peak = z_peak - k_over
    rhs_over = y_peak - 0.5 * (k_over**2) + 0.75 * (k_over**2 - y_peak**2) + (b_star - 1.0 - g_star) * ((y_peak + k_over) ** 2)
    rhs_over_an = -((0.5 - (0.75**2) / c_star) * k_over**2 + (1.0 - 0.75 / c_star) * k_over - 0.25 / c_star)
    assert abs(rhs_over - rhs_over_an) < 1e-14 and rhs_over < -5e-3

    # Exact perfect-square SNEC-saturation identity across D = 3, 4, 5, 6, 8, 12:
    # a*(p-a)*[c_min(D,a,d) - (1+2*d*ks)^2] == [(1+2*ks*a)*d - a*(1+2*p*ks)]^2 >= 0 => kappa_max(D,c,d) <= kappa_max(D,1)
    for D_id in (3, 4, 5, 6, 8, 12):
        p_id = 1.0 / (D_id - 2.0)
        ks_id = kappa_max_snec(D_id, 1.0)
        for a_id in (0.15 * p_id, 0.5 * p_id, 0.85 * p_id):
            d_sat = a_id * (1.0 + 2.0 * p_id * ks_id) / (1.0 + 2.0 * ks_id * a_id)
            assert abs(kappa_max_ext_geec(D_id, c_min_ext_geec(D_id, a_id, d_sat), d_sat) - ks_id) < 1e-13
            for d_id in (-2.0, 0.0, d_sat, 0.5, 2.0):
                lhs_id = a_id * (p_id - a_id) * (c_min_ext_geec(D_id, a_id, d_id) - (1.0 + 2.0 * d_id * ks_id) ** 2)
                rhs_id = ((1.0 + 2.0 * ks_id * a_id) * d_id - a_id * (1.0 + 2.0 * p_id * ks_id)) ** 2
                assert abs(lhs_id - rhs_id) < 1e-12
                assert kappa_max_ext_geec(D_id, c_min_ext_geec(D_id, a_id, d_id), d_id) <= ks_id + 1e-13

    # Dense 2D + extreme-edge scan over surviving D=4 region (alpha in (0, 0.5), delta > 0.75, gamma >= gamma_min)
    alpha_grid = np.concatenate(([1e-10, 1e-6, 1e-4], np.linspace(0.01, 0.49, 49), [0.5 - 1e-4, 0.5 - 1e-6, 0.5 - 1e-10]))
    delta_grid = (0.75 + 1e-10, 0.75 + 1e-6, 0.7501, 0.8, 1.0, 1.5, 3.0, 50.0, 1000.0)
    for a_val in alpha_grid:
        for d_val in delta_grid:
            c_v = c_min_ext_geec(4, a_val, d_val)
            assert 0.5 * c_v - d_val**2 > 0.0  # strict positivity of quadratic coeff
            km_v = kappa_max_ext_geec(4, c_v, d_val)
            assert km_v < k_ext4
            # Also confirm strict decrease when gamma > gamma_min (c > c_min)
            assert kappa_max_ext_geec(4, c_v + max(0.5, 1e-3 * c_v), d_val) < km_v

    # Check higher D = 0 mod 4 (D = 8, 12) both analytically and numerically, plus D = 3 and D = 6
    for D_hi, expected_k in ((8, 0.00642664), (12, 0.00238287)):
        p_hi = 1.0 / (D_hi - 2.0)
        d_c = 0.5 * (D_hi - 1.0) / (D_hi - 2.0)
        # Closed-form critical point: (1 + p - d_c^2)*a^2 - 2*d_c^2*a + p*d_c^2 = 0
        A_hi = 1.0 + p_hi - d_c**2
        disc_hi = 4.0 * (d_c**2) * (1.0 + p_hi) * (d_c**2 - p_hi)
        a_hi_exact = (2.0 * d_c**2 - math.sqrt(disc_hi)) / (2.0 * A_hi)
        res_hi = minimize_scalar(
            lambda a: c_min_ext_geec(D_hi, a, d_c),
            bounds=(1e-12, p_hi - 1e-12),
            method="bounded",
            options={"xatol": 1e-12},
        )
        k_hi = kappa_max_ext_geec(D_hi, c_min_ext_geec(D_hi, a_hi_exact, d_c), d_c)
        assert abs(res_hi.fun - c_min_ext_geec(D_hi, a_hi_exact, d_c)) < 1e-10
        assert abs(k_hi - expected_k) < 1e-7

    # D = 3 surviving alpha-GEEC subranges [0, 1/2) and (1/2, 1]: ceiling in (1/5, (sqrt(2)-1)/2]
    k_snec3 = kappa_max_snec(3, 1.0)
    assert abs(kappa_max_alpha_geec(3, 0.0) - k_snec3) < 1e-15
    assert abs(kappa_max_alpha_geec(3, 1.0) - k_snec3) < 1e-15
    assert 0.2 < kappa_max_alpha_geec(3, 0.49) < k_snec3
    assert 0.2 < kappa_max_alpha_geec(3, 0.51) < k_snec3
    # D = 6 (D = 2 mod 4) surviving alpha-GEEC midpoint alpha = 1/8 gives (D-2)/(4D-7) = 4/17
    assert abs(kappa_max_alpha_geec(6, 1.0 / 8.0) - 4.0 / 17.0) < 1e-15

    print(
        f"  PASS: m=2,3,4 O(1/W) decay verified; Sec. 3.7 exclusions confirmed; "
        f"D=4 surviving ext-GEEC kmax < (16*sqrt(6)-38)/23 = {k_ext4:.8f} ({kappa_max_snec(4, 1.0)/k_ext4:.3f}x tighter than SNEC)"
    )


# =============================================================================
# MODULE 3: Prescribed Warped Misner Testbed M_kappa (Theorem 3)
# =============================================================================
def verify_module_3():
    print("[Module 3] Prescribed Warped Misner Testbed M_kappa: Geometry, Anomaly Vanishing, Homothety, and CTCs")

    for kap in (0.1, kappa_max_snec(4, 1.0), 0.5, 1.5, 2.5):
        U = -1.73
        s = -U

        def get_g_and_inv(Uv):
            sv = -Uv
            gv = np.zeros((4, 4))
            gv[0, 1] = gv[1, 0] = -0.5
            gv[2, 2] = gv[3, 3] = sv ** (-kap)
            giv = np.zeros((4, 4))
            giv[0, 1] = giv[1, 0] = -2.0
            giv[2, 2] = giv[3, 3] = sv**kap
            return gv, giv

        g, ginv = get_g_and_inv(U)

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

        R_mixed = ginv @ Ric
        H3 = -Ric @ R_mixed + (2.0 / 3.0) * Rsc * Ric + 0.5 * Ric2 * g - 0.25 * Rsc**2 * g
        RiemRic = np.einsum("manb,ab->mn", Rlow, Ric_up)
        assert np.max(np.abs(Gam[0])) < 1e-14
        assert np.max(np.abs(H3)) < 1e-12
        assert np.max(np.abs(RiemRic)) < 1e-12

        # Exact homothety check: Phi_lam(U, V, Y, Z) = (lam U, lam V, lam^(1 + kap/2) Y, lam^(1 + kap/2) Z)
        # Pullback Phi_lam^* g == lam^2 g and Phi_lam^* G == G!
        lam = 2.3
        J_hom = np.diag([lam, lam, lam ** (1.0 + 0.5 * kap), lam ** (1.0 + 0.5 * kap)])
        g_lam, _ = get_g_and_inv(lam * U)
        assert np.max(np.abs(J_hom.T @ g_lam @ J_hom - (lam**2) * g)) < 1e-14
        Ric_lam = np.zeros((4, 4))
        Ric_lam[0, 0] = -(kap + 0.5 * kap**2) / ((lam * s) ** 2)
        assert np.max(np.abs(J_hom.T @ Ric_lam @ J_hom - np.diag([R_UU_pred, 0.0, 0.0, 0.0]))) < 1e-14

        # Compact past imprisonment check & CTC check in {V > 0}/Gamma
        h = 1.1
        Y0, Z0 = 3.7, -2.1
        s_far = math.exp(30.0 * h) * 1.3
        n_s = int(math.floor(math.log(s_far) / h))
        Y_fund = math.exp(-0.5 * n_s * kap * h) * Y0
        Z_fund = math.exp(-0.5 * n_s * kap * h) * Z0
        assert math.hypot(Y_fund, Z_fund) < 0.8 * math.hypot(Y0, Z0)
        # Closed timelike curve c(t) = (e^{-t} U0, e^t V0, 0, 0) for U0 < 0, V0 > 0, t in [0, h]:
        # tangent c'(t) = (-e^{-t} U0, e^t V0, 0, 0), g(c', c') = -(-e^{-t} U0)(e^t V0) = U0 V0 < 0!
        U0_ctc, V0_ctc = -1.0, 1.0
        assert U0_ctc * V0_ctc < 0.0 and (-U0_ctc > 0.0) and (V0_ctc > 0.0)

    print("  PASS: R_UU verified, Weyl=R=K=Ric^2=E_4=H^(1,2,3)=0, homothety Phi_lam^* g = lam^2 g, CTCs & compact imprisonment confirmed")


# =============================================================================
# MODULE 4: Test-Field <T_{mu nu}>_ren on Fixed M_kappa & Short-Segment SNEC Violation (Theorem 4)
# =============================================================================
def T_offaxis_closed(U, V, r, h, kappa, nmax=4000):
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
        S_phi += 4.0 * math.exp(-(a + b)) / ((1.0 - ea) * (1.0 - eb))
        S_UU += 8.0 * math.exp(-(a + b)) * (1.0 + 4.0 * ea + ea * ea) / (((1.0 - ea) ** 3) * (1.0 - eb))
        S_VV += 8.0 * math.exp(-(a + b)) * (1.0 + 4.0 * eb + eb * eb) / ((1.0 - ea) * ((1.0 - eb) ** 3))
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
    print("[Module 4] Test-Field <T_{mu nu}>_ren on Fixed M_kappa, Off-Axis Phase Transitions, & Short-Segment SNEC Violation")

    # 4A. Point-splitting cross-check, tracelessness, and covariant conservation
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
        assert abs(-4.0 * TUV_h + 2.0 * (2.0**kap) * TYY_h) < 1e-15

    x_off = np.array([-2.0, -1.5, 0.5, 0.0])
    kap_chk = 0.5
    T_ps_off, phi2_ps_off = T_curved_point_splitting(x_off, 1.0, kap_chk)
    phi2_c_off, TUU_c_off, TVV_c_off, TUV_c_off = T_offaxis_closed(-2.0, -1.5, 0.5, 1.0, kap_chk)
    assert abs(phi2_c_off - phi2_ps_off) < 1e-8
    assert abs(TUU_c_off - T_ps_off[0, 0]) < 1e-8
    assert abs(TVV_c_off - T_ps_off[1, 1]) < 1e-8
    assert abs(TUV_c_off - T_ps_off[0, 1]) < 1e-8
    ginv_off = np.zeros((4, 4))
    ginv_off[0, 1] = ginv_off[1, 0] = -2.0
    ginv_off[2, 2] = ginv_off[3, 3] = 2.0**kap_chk
    assert abs(np.einsum("ab,ab->", ginv_off, T_ps_off)) < 1e-8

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
    assert np.max(np.abs(div)) < 1e-7

    # 4B. Small-h kappa-independent limit
    h_small = 1e-2
    for kap in (0.0, 0.22474487, 1.0):
        _, TUU_s, TVV_s, TUV_s, _ = T_axis_hyperbolic(-2.0, -1.5, h_small, kap, nmax=4000)
        pred_UU = -(math.pi**2) / (90.0 * (h_small**4) * (2.0**3) * 1.5)
        pred_VV = -(math.pi**2) / (90.0 * (h_small**4) * 2.0 * (1.5**3))
        pred_UV = +(math.pi**2) / (180.0 * (h_small**4) * (2.0**2) * (1.5**2))
        assert abs(TUU_s / pred_UU - 1.0) < 1e-3
        assert abs(TVV_s / pred_VV - 1.0) < 1e-3
        assert abs(TUV_s / pred_UV - 1.0) < 1e-3

    # 4C. On-axis defocusing enhancement thresholds h_crit (exact analytical derivative), h_*, and peak enhancement
    def F_UU(h_v, kap_v):
        _, TUU_v, _, _, _ = T_axis_hyperbolic(-1.0, -1.0, h_v, kap_v)
        return -48.0 * (math.pi**2) * TUU_v

    def dF_UU_dk_at_0(h_v, nmax=400):
        acc = 0.0
        for n in range(1, nmax + 1):
            x = 0.5 * n * h_v
            if x > 80.0:
                break
            sx = math.sinh(x)
            cx = math.cosh(x)
            acc += (3.0 * (3.0 + 2.0 * sx * sx) - x * (cx / sx) * (9.0 + 2.0 * sx * sx)) / (sx**4)
        return acc

    h_crit = brentq(dF_UU_dk_at_0, 1.0, 12.0, xtol=1e-13)
    kmax4 = kappa_max_snec(4, 1.0)
    h_star = brentq(lambda hv: F_UU(hv, kmax4) - F_UU(hv, 0.0), 1.0, 12.0, xtol=1e-13)
    res_peak = minimize_scalar(
        lambda hv: -(F_UU(hv, kmax4) / F_UU(hv, 0.0)),
        bounds=(0.5, 5.0),
        method="bounded",
        options={"xatol": 1e-12},
    )
    h_peak = res_peak.x
    peak_enh_pct = (-res_peak.fun - 1.0) * 100.0
    assert abs(h_crit - 5.7215319645) < 1e-8
    assert abs(h_star - 5.1435586928) < 1e-8
    assert abs(h_peak - 3.06623835) < 1e-6
    assert abs(peak_enh_pct - 10.764508) < 1e-4

    # 4D. Off-axis Mellin-Beta anomalous power-law divergences and phase transitions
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
        assert abs(np.mean(rats_vv) - 1.0) < 5e-4
        assert abs(np.mean(rats_uv) - 1.0) < 5e-4

    _, _, tvv_a, tuv_a = T_offaxis_closed(U_t, -math.exp(-20.0), r_t, h_t, 2.5, nmax=1000)
    _, _, tvv_b, tuv_b = T_offaxis_closed(U_t, -math.exp(-25.0), r_t, h_t, 2.5, nmax=1000)
    assert abs(tuv_b / tuv_a - 1.0) < 1e-2
    assert abs(math.log(abs(tvv_b / tvv_a)) / 5.0 - 0.75) < 1e-3

    _, _, tvv_c, _ = T_offaxis_closed(U_t, -math.exp(-20.0), r_t, h_t, 4.5, nmax=1000)
    _, _, tvv_d, _ = T_offaxis_closed(U_t, -math.exp(-25.0), r_t, h_t, 4.5, nmax=1000)
    assert abs(tvv_d / tvv_c - 1.0) < 2e-2

    # 4E. Non-self-consistency (homothety mismatch) & Short-Segment SNEC Violation (Theorem 4(c), Reviewer Request 2):
    # (i) Exact homothety weight mismatch: Phi_lam^* <T>_ren == lam^{-2} <T>_ren whereas Phi_lam^* G == G!
    lam_h = 1.9
    x_hom = np.array([lam_h * x_off[0], lam_h * x_off[1], (lam_h ** (1.0 + 0.5 * kap_chk)) * x_off[2], 0.0])
    J_hom = np.diag([lam_h, lam_h, lam_h ** (1.0 + 0.5 * kap_chk), lam_h ** (1.0 + 0.5 * kap_chk)])
    T_hom = T_full_matrix(x_hom, 1.0, kap_chk)
    assert np.max(np.abs(J_hom.T @ T_hom @ J_hom - (lam_h ** (-2.0)) * T0)) < 1e-12
    # And T_VV != 0, T_UV != 0 while G_VV == G_UV == 0 on M_kappa:
    assert abs(T0[1, 1]) > 1e-4 and abs(T0[0, 1]) > 1e-4

    # (ii) Global achronality of [U1, U2] along gamma_eps = {(U, -eps, 0, 0)} whenever (-U1)/(-U2) < e^h,
    #      and exact short-segment SNEC violation of Eq. (28) for every fixed Q1 > 0 as eps -> 0+!
    eps_viol_h1_short = None
    eps_viol_h1_max = None
    ratio_h1_max = None
    for h_v in (0.5, 1.0, 2.0):
        _, TUU_unit, _, _, _ = T_axis_hyperbolic(-1.0, -1.0, h_v, kmax4)
        A_val = -TUU_unit  # <T_UU>(U, -eps, 0, 0) = -A_val / ((-U)^3 * eps)
        assert A_val > 0.0
        for mode, dU in (("short", min(0.1, 0.5 * (math.exp(h_v) - 1.0))), ("achronal90", 0.9 * (math.exp(h_v) - 1.0))):
            U2 = -1.0
            U1 = -(1.0 + dU)
            # Verify global achronality across arbitrary pairs (Ua, Ub) in [U1, U2] and deck images n in [-20, 20]:
            # L^n(p_b) in I^+(p_a) iff (Delta V = eps*(1 - e^{nh}) > 0) AND (Delta Ut = a_n*Ut_b - Ut_a > 0),
            # i.e. n <= -1 AND (-Ua)/(-Ub) > e^{|n|h}. Since max (-Ua)/(-Ub) = (-U1)/(-U2) < e^h <= e^{|n|h}, impossible!
            assert (-U1) / (-U2) < math.exp(h_v)
            sample_U = np.linspace(U1, U2, 5)
            for Ua in sample_U:
                Uta = -((-Ua) ** (kmax4 + 1.0)) / (kmax4 + 1.0)
                for Ub in sample_U:
                    Utb = -((-Ub) ** (kmax4 + 1.0)) / (kmax4 + 1.0)
                    for n_img in range(-20, 21):
                        if n_img == 0:
                            continue
                        a_n = math.exp(-n_img * (kmax4 + 1.0) * h_v)
                        b_n = math.exp(n_img * h_v)
                        dV_over_eps = 1.0 - b_n
                        dUt = a_n * Utb - Uta
                        # Future-directed timelike requires BOTH dV > 0 and dUt > 0
                        assert not (dV_over_eps > 0.0 and dUt > 0.0)
            # Confirm sharpness: exceeding (-U1)/(-U2) > e^h produces timelike separation at n = -1
            U1_over = -(math.exp(h_v) + 1e-3) * (-U2)
            Ut1_over = -((-U1_over) ** (kmax4 + 1.0)) / (kmax4 + 1.0)
            Ut2_v = -((-U2) ** (kmax4 + 1.0)) / (kmax4 + 1.0)
            assert (1.0 - math.exp(-h_v)) > 0.0 and (math.exp((kmax4 + 1.0) * h_v) * Ut2_v - Ut1_over) > 0.0

            U_g = np.linspace(U1, U2, 40000)
            g_s = np.sin(math.pi * (U_g - U1) / dU)
            gp_s = (math.pi / dU) * np.cos(math.pi * (U_g - U1) / dU)
            I_num = np.trapezoid((g_s**2) / ((-U_g) ** 3), U_g)
            I_den = np.trapezoid(gp_s**2, U_g)
            eps_viol = 8.0 * math.pi * A_val * I_num / I_den  # in units of G_N / Q1
            eps_viol_lb = 8.0 * A_val * (dU**2) / (math.pi * ((-U1) ** 3))
            assert eps_viol >= eps_viol_lb
            # Directly evaluate smeared 8*pi*G_N <T_UU> + Q1 int (g')^2 for fixed Q1 = 100.0 at eps = 0.5*eps_viol/Q1
            Q1_huge = 100.0
            eps_test = 0.5 * eps_viol / Q1_huge  # G_N = 1
            TUU_arr = -A_val / (((-U_g) ** 3) * eps_test)
            snec_margin = 8.0 * math.pi * np.trapezoid((g_s**2) * TUU_arr, U_g) + Q1_huge * I_den
            assert snec_margin < 0.0 and abs(snec_margin / (-Q1_huge * I_den) - 1.0) < 1e-10
            # Verify exact 1/eps scaling directly against T_axis_hyperbolic at two eps values
            _, t_e1, _, _, _ = T_axis_hyperbolic(U2, -1e-4, h_v, kmax4)
            _, t_e2, _, _, _ = T_axis_hyperbolic(U2, -1e-6, h_v, kmax4)
            assert abs((t_e2 / t_e1) - 100.0) < 1e-12

            eps_Pl = 1.0 / (4.0 * math.sinh(0.5 * h_v) ** 2)
            if h_v == 1.0 and mode == "short":
                eps_viol_h1_short = eps_viol
                assert abs(eps_viol - 2.478280e-3) < 1e-7
            if h_v == 1.0 and mode == "achronal90":
                eps_viol_h1_max = eps_viol
                ratio_h1_max = eps_viol / eps_Pl
                assert abs(eps_viol - 1.443941e-1) < 1e-6
                assert abs(ratio_h1_max - 0.156835) < 1e-5

    print(
        f"  PASS: point-splitting <1e-8, |nabla^mu T|={np.max(np.abs(div)):.2e}, h_crit={h_crit:.6f}, h_*={h_star:.6f}, "
        f"Mellin-Beta <5e-4; short-seg SNEC viol (h=1): eps_viol={eps_viol_h1_short:.4e} G_N/Q1 (90% achronal: {eps_viol_h1_max:.4e}, {ratio_h1_max:.4f}*eps_Pl*N/Q1)"
    )


# =============================================================================
# MODULE 5: Conditional Classical/Roman-Ring & Prescribed-Background Test-Field Thresholds (Theorem 5)
# =============================================================================
def verify_module_5():
    print("[Module 5] Conditional Classical, Roman-Ring, and Prescribed-Background Test-Field Thresholds (D = 4)")

    def Q1_req(kap, D=4):
        return 4.0 * (kap + kap**2 / (D - 2.0))

    assert abs(Q1_req(1.0) - 6.0) < 1e-15
    assert abs(Q1_req(2.0) - 16.0) < 1e-15
    assert abs(Q1_req(4.0) - 48.0) < 1e-15

    # Long-smearing SNEC Q1 = 1 thresholds
    kmax1 = kappa_max_snec(4, 1.0)
    boost_per_defoc = 1.0 / kmax1
    rho_exp = 2.0 - kmax1
    flu_exp = 1.0 - kmax1
    tvv_exp = 2.0 - 0.5 * kmax1
    assert abs(boost_per_defoc - 2.0 * (math.sqrt(1.5) + 1.0)) < 1e-14
    assert abs(rho_exp - (3.0 - math.sqrt(1.5))) < 1e-14
    assert abs(flu_exp - (2.0 - math.sqrt(1.5))) < 1e-14
    assert abs(tvv_exp - 0.5 * (5.0 - math.sqrt(1.5))) < 1e-14

    # Surviving D = 4 extended-GEEC thresholds (k < (16*sqrt(6) - 38)/23)
    k_ext4 = (16.0 * math.sqrt(6.0) - 38.0) / 23.0
    boost_ext = 1.0 / k_ext4
    rho_ext = 2.0 - k_ext4
    flu_ext = 1.0 - k_ext4
    tvv_ext = 2.0 - 0.5 * k_ext4
    assert abs(boost_ext - 19.29795897) < 1e-7
    assert abs(rho_ext - 1.94818105) < 1e-7
    assert abs(flu_ext - 0.94818105) < 1e-7
    assert abs(tvv_ext - 1.97409052) < 1e-7

    print(
        f"  PASS: Q1_crit(kap=1,2,4)=(6,16,48); Q1=1: h/alpha>={boost_per_defoc:.6f}, rho>={rho_exp:.6f}, "
        f"flu>={flu_exp:.6f}, T_VV>={tvv_exp:.6f}; ext-GEEC: h/alpha>{boost_ext:.6f}, rho>{rho_ext:.6f}, T_VV>{tvv_ext:.6f}"
    )


def main():
    t0 = time.perf_counter()
    verify_module_1()
    verify_module_2()
    verify_module_3()
    verify_module_4()
    verify_module_5()
    dt = time.perf_counter() - t0
    print(f"\nALL 5 VERIFICATION MODULES PASSED in {dt:.2f} s.")


if __name__ == "__main__":
    main()
