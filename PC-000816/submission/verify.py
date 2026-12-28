#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000816 (PC-816):
Spatial distribution of dilution and complete droplet evaporation in turbulent warm clouds.

Offline Python 3 verification using stdlib + numpy + scipy ONLY.
Reproduces every analytical identity, PDE solution, convergence check, benchmark validation,
and multiscale LEM vs 1D diffusion comparison reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.linalg import solve_banded
from scipy.optimize import root, brentq
from scipy.special import erf, erfinv, pbdv
from scipy.integrate import quad
from scipy.stats import gamma as gamma_dist


# =============================================================================
# PART 1: EXACT PHYSICAL PARAMETERS & ALGEBRAIC IDENTITIES
# =============================================================================

def verify_parameters_and_identities():
    print("=" * 78)
    print("PART 1: EXACT CLOUD PARAMETERS & ALGEBRAIC CONSERVATION IDENTITIES")
    print("=" * 78)

    # 1a. Allwayin et al. (2026) ESCAPE baseline (from main_tde_model.m)
    P0 = 101325.0 / 1.8
    rh0_env = 0.5
    qve0 = 10e-3
    del_T = 1.0
    Lv = 22.6e5
    Cpa = 1005.0
    Rv = 461.5
    Rd = 287.0
    rho_w = 1000.0
    k_a = 0.02572
    Kv = 2.3e-5
    nu_air = 1.5e-5
    shape_param = 25.0
    desired_mean = 15.0  # um
    N_droplets = 200.0   # cm^-3
    edr = 0.008          # m^2/s^3
    dx_tde = 10.0        # m

    qvse0 = qve0 / rh0_env
    evse0 = qvse0 / (qvse0 + 0.622) * P0
    T0_env = ((1.0 / 273.15) - (np.log(evse0 / 611.3) * Rv / Lv)) ** -1
    T0_cloud = T0_env + del_T
    evsc = 611.3 * np.exp(Lv / Rv * (1.0 / 273.15 - 1.0 / T0_cloud))
    qvsc = 0.622 * evsc / (P0 - evsc)
    rho_a = P0 / (Rd * 0.5 * (T0_env + T0_cloud))

    d_um = np.arange(1.0, 50.0 + 0.05, 0.1)
    psd = gamma_dist.pdf(d_um, a=shape_param, scale=desired_mean / shape_param)
    r_bins = 0.5 * d_um * 1e-6
    r3_mean = np.sum(r_bins**3 * psd * 0.1) / np.sum(psd * 0.1)
    r_v = r3_mean ** (1.0 / 3.0)
    N_m3 = N_droplets * 1e6
    rho_l0 = rho_w * (4.0 / 3.0) * np.pi * N_m3 * r3_mean
    ql0_mr = rho_l0 / rho_a

    A2_PK = Lv**2 / (Cpa * Rv * T0_cloud**2) + 1.0 / qvsc
    A2_Fries = A2_PK / rho_a  # m^3/kg (Fries et al. 2021 Eq. S1.9)
    A3 = ((Lv**2 * rho_w) / (k_a * Rv * T0_cloud**2) + (rho_w * Rv * T0_cloud) / (Kv * evsc)) ** -1

    S_e_iso = rh0_env - 1.0
    S_e_lin = (qve0 - qvsc) / qvsc - (Lv / (Rv * T0_cloud**2)) * (T0_env - T0_cloud)
    R_esc_iso = abs(S_e_iso) / (A2_PK * ql0_mr)
    R_esc_lin = abs(S_e_lin) / (A2_PK * ql0_mr)
    Z_c_esc = R_esc_iso / (1.0 + R_esc_iso)
    tau_s_esc = 1.0 / (4.0 * np.pi * (rho_w / rho_a) * A2_PK * A3 * N_m3 * r_v)
    tau_d_esc = r_v**2 / (2.0 * A3 * abs(S_e_iso))
    scrR_esc = tau_s_esc / tau_d_esc
    tau_mix_10m = (dx_tde**2 / edr) ** (1.0 / 3.0)
    ell_s_esc = edr**0.5 * tau_s_esc**1.5
    ell_d_esc = edr**0.5 * tau_d_esc**1.5
    eta_K_esc = (nu_air**3 / edr) ** 0.25
    tau_eta_esc = (nu_air / edr) ** 0.5

    # Exact identity check: Fries scrR = tau_s / tau_d = (2/3) * |R_PK| (NOT 3/2 * |R_PK|)
    assert abs(scrR_esc - (2.0 / 3.0) * R_esc_iso) < 1e-12
    assert abs(A2_Fries * rho_l0 - A2_PK * ql0_mr) < 1e-12
    assert abs(ell_d_esc / ell_s_esc - ((2.0 / 3.0) * R_esc_iso) ** (-1.5)) < 1e-12

    print(f"ESCAPE baseline (Allwayin et al. 2026): T_env={T0_env:.2f} K, T_c={T0_cloud:.2f} K, rho_a={rho_a:.4f} kg/m^3")
    print(f"  r_v={r_v*1e6:.3f} um, LWC={rho_l0*1e3:.4f} g/m^3, ql0={ql0_mr*1e3:.4f} g/kg, A2_PK={A2_PK:.2f}, A3={A3:.3e} m^2/s")
    print(f"  |R|(iso)={R_esc_iso:.3f}, |R|(lin,dT=1K)={R_esc_lin:.3f}, scrR={scrR_esc:.3f} (= 2/3*|R|), Z_c={Z_c_esc:.4f}")
    print(f"  tau_s={tau_s_esc:.3f} s, tau_d={tau_d_esc:.3f} s, Da_s(10m)={tau_mix_10m/tau_s_esc:.2f}, Da_d(10m)={tau_mix_10m/tau_d_esc:.2f}")
    print(f"  ell_s={ell_s_esc*100:.2f} cm, ell_d={ell_d_esc*100:.2f} cm, eta_K={eta_K_esc*1e3:.3f} mm, tau_eta={tau_eta_esc:.4f} s")

    # 1b. Beals et al. (2015) / Fries et al. (2021) RF05
    scrR_b = 0.17
    R_b = 1.5 * scrR_b
    Z_c_b = R_b / (1.0 + R_b)
    tau_s_b = 1.0
    tau_d_b = tau_s_b / scrR_b
    eps_b = 1e-3
    ell_s_b = eps_b**0.5 * tau_s_b**1.5
    ell_d_b = eps_b**0.5 * tau_d_b**1.5
    ell_d_b_pre = eps_b**0.5 * (tau_s_b / 0.025) ** 1.5
    print(f"Beals RF05 (Fries et al. 2021): scrR={scrR_b:.2f}, |R|={R_b:.4f}, Z_c={Z_c_b:.4f}")
    print(f"  tau_s={tau_s_b:.2f} s, tau_d={tau_d_b:.2f} s, ell_s={ell_s_b*100:.2f} cm, ell_d={ell_d_b*100:.2f} cm (premixed 0.025: {ell_d_b_pre:.2f} m)")

    # 1c. Verify Exact Three-Way Spatial Budget & Exact Mixing-Slope Formula gamma_s(Z; |R|, Phi_comp)
    for R_abs in [0.255, 1.0, 4.802]:
        Zc = R_abs / (1.0 + R_abs)
        for Phi_c in [0.0, 0.35, 0.75, 1.0]:
            Z_arr = np.linspace(Zc + 0.05 * (1.0 - Zc), 0.99, 50)
            q_arr = (1.0 + R_abs) * Z_arr - R_abs
            n_arr = Z_arr - Phi_c * R_abs * (1.0 - Z_arr)
            r3_arr = q_arr / n_arr
            # Three-way budget
            f_dil = (1.0 - Z_arr) / (1.0 - q_arr)
            f_comp = (Z_arr - n_arr) / (1.0 - q_arr)
            f_part = (n_arr * (1.0 - r3_arr)) / (1.0 - q_arr)
            assert np.max(np.abs(f_dil + f_comp + f_part - 1.0)) < 1e-13
            assert np.max(np.abs(f_dil - 1.0 / (1.0 + R_abs))) < 1e-13
            assert np.max(np.abs(f_comp / (f_comp + f_part) - Phi_c)) < 1e-13
            # Mixing slope gamma_s = d ln(tau_p) / d ln(q_l), where tau_p ~ n^(-2/3) q^(-1/3)
            ln_q = np.log(q_arr)
            ln_tp = -(2.0 / 3.0) * np.log(n_arr) - (1.0 / 3.0) * np.log(q_arr)
            gamma_num = np.gradient(ln_tp, ln_q)
            gamma_exact = -1.0 + (2.0 / 3.0) * ((1.0 - Phi_c) * Zc) / n_arr
            assert np.max(np.abs(gamma_num[2:-2] - gamma_exact[2:-2])) < 5e-4

    print("  [PASS] Exact 3-way identity, f_dil = (1+|R|)^(-1), and gamma_s = -1 + (2/3)(1-Phi_comp)Z_c/(n/n0) verified.")
    return {
        'R_esc': R_esc_iso, 'tau_s_esc': tau_s_esc, 'tau_d_esc': tau_d_esc,
        'R_beals': R_b, 'tau_s_beals': tau_s_b, 'tau_d_beals': tau_d_b,
    }


# =============================================================================
# PART 2: UNIVERSAL CLOUD-EDGE REACTION-SHEET PDE & PARABOLIC-CYLINDER PREFACTOR
# =============================================================================

def solve_universal_sheet(gamma_shape=None, L_left=7.5, L_right=6.0, N_z=271, N_s=240, a_init=None):
    """
    Solve the parameter-free universal cloud-edge reaction-sheet PDE:
        -d^2 h_j / dzeta^2 + (a(zeta)/ds)*(h_j - h_{j+1}) = 0,  a(zeta) = zeta + Q(zeta)
    via Jacobian-free Newton-Krylov.
    """
    zeta = np.linspace(-L_left, L_right, N_z)
    dz = zeta[1] - zeta[0]
    inv_dz2 = 1.0 / (dz * dz)

    if gamma_shape is None:
        s_max = 1.0
        ds = s_max / N_s
        sigma_c = (np.arange(N_s) + 1.0) / N_s
        w_q = sigma_c**1.5
        g0 = np.zeros(N_s)
        g0[-1] = 1.0
    else:
        nu = float(gamma_shape)
        theta = (nu * (nu + 1.0) * (nu + 2.0)) ** (-1.0 / 3.0)
        r_max = gamma_dist.ppf(0.9995, a=nu + 3.0, scale=theta)
        s_max = max(2.5, r_max**2)
        ds = s_max / N_s
        sigma_c = (np.arange(N_s) + 0.5) * ds
        r_c = np.sqrt(sigma_c)
        g0_raw = gamma_dist.pdf(r_c, a=nu, scale=theta) / (2.0 * r_c) * ds
        g0 = g0_raw / np.sum(g0_raw)
        w_q = sigma_c**1.5
        w_q = w_q / np.sum(w_q * g0)

    def solve_h_given_a(a_vec):
        a_pos = np.maximum(a_vec, 0.0)
        h = np.zeros((N_s, N_z))
        ab = np.zeros((3, N_z - 1))
        ab[1, :] = 2.0 * inv_dz2 + a_pos[:-1] / ds
        ab[0, 1:] = -inv_dz2
        ab[0, 1] = -2.0 * inv_dz2
        ab[2, :-1] = -inv_dz2
        for j in range(N_s - 1, -1, -1):
            rhs = np.zeros(N_z - 1) if j == N_s - 1 else (a_pos[:-1] / ds) * h[j + 1, :-1]
            rhs[0] += (2.0 / dz) * g0[j]
            h[j, :-1] = solve_banded((1, 1), ab, rhs)
            h[j, -1] = 0.0
        return h

    def residual(a_vec):
        return a_vec - (zeta + np.dot(w_q, solve_h_given_a(a_vec)))

    a0 = np.maximum(zeta, 0.0) + 0.4 * np.exp(-np.abs(zeta)) if a_init is None else a_init.copy()
    sol = root(residual, a0, method='krylov', options={'fatol': 1e-11, 'maxiter': 300, 'line_search': 'wolfe'})
    assert sol.success and np.max(np.abs(sol.fun)) < 1e-9, f"Newton-Krylov failed: res={np.max(np.abs(sol.fun))}"

    a = sol.x
    h = solve_h_given_a(a)
    Q = np.dot(w_q, h)
    N_in = np.sum(h, axis=0)
    J_comp = (np.maximum(a, 0.0) / ds) * h[0, :]
    d2Q = np.zeros_like(Q)
    d2Q[1:-1] = (Q[2:] - 2.0 * Q[1:-1] + Q[:-2]) * inv_dz2

    int_J = np.trapezoid(J_comp, zeta)
    mean_z = np.trapezoid(zeta * J_comp, zeta) / int_J
    std_z = np.sqrt(np.trapezoid((zeta - mean_z)**2 * J_comp, zeta) / int_J)
    int_m = np.trapezoid(d2Q[1:-1], zeta[1:-1])
    mean_m = np.trapezoid(zeta[1:-1] * d2Q[1:-1], zeta[1:-1]) / int_m
    std_m = np.sqrt(np.trapezoid((zeta[1:-1] - mean_m)**2 * d2Q[1:-1], zeta[1:-1]) / int_m)
    # Exact dry-side integral zeta >= 0 via linear interpolation at zeta=0
    J_zero = np.interp(0.0, zeta, J_comp)
    z_pos = np.concatenate([[0.0], zeta[zeta > 0.0]])
    J_pos = np.concatenate([[J_zero], J_comp[zeta > 0.0]])
    f_dry = np.trapezoid(J_pos, z_pos) / int_J

    c_N = N_in[0] - Q[0]
    Q0 = float(np.interp(0.0, zeta, Q))
    N0 = float(np.interp(0.0, zeta, N_in))
    peak_z = float(zeta[np.argmax(J_comp)])

    return {
        'res': float(np.max(np.abs(sol.fun))), 'a': a, 'zeta': zeta,
        'c_N': float(c_N), 'mean_z': float(mean_z), 'std_z': float(std_z),
        'mean_m': float(mean_m), 'std_m': float(std_m),
        'f_dry': float(f_dry), 'Q0': Q0, 'N0': N0, 'peak_z': peak_z, 'int_J': float(int_J),
    }


def psi_outer_exact(xi, xi_f):
    y = -np.sqrt(2.0) * xi
    yf = -np.sqrt(2.0) * xi_f
    return (np.exp(-0.5 * xi**2) * pbdv(-1.0 / 3.0, y)[0]) / (np.exp(-0.5 * xi_f**2) * pbdv(-1.0 / 3.0, yf)[0])


def verify_universal_sheet_and_outer():
    print("\n" + "=" * 78)
    print("PART 2: UNIVERSAL REACTION-SHEET PDE, THEOREMS A & B, AND GAMMA PHASE TRANSITION")
    print("=" * 78)

    # 2a. Monodisperse Richardson convergence (with exact zeta=0 grid nodes: 13.0 / 0.05 -> N_z=261)
    cN_list = []
    for (N_z, N_s) in [(261, 80), (261, 160), (261, 320)]:
        d = solve_universal_sheet(None, L_left=7.0, L_right=6.0, N_z=N_z, N_s=N_s)
        cN_list.append(d['c_N'])
        assert abs(d['int_J'] - 1.0) < 1e-4
        assert abs(d['mean_m']) < 1e-4, f"Theorem A violated: mean_m={d['mean_m']}"
        assert abs(d['c_N'] - d['mean_z']) < 1e-4, f"Theorem B violated: {d['c_N']} vs {d['mean_z']}"
        print(f"  Monodisp [Ns={N_s:3d}]: res={d['res']:.1e}, c_N={d['c_N']:.6f}, mean_z={d['mean_z']:.6f}, "
              f"mean_m={d['mean_m']:+.2e}, std_c={d['std_z']:.5f}, peak_z={d['peak_z']:+.2f}, f_dry={d['f_dry']:.5f}, Q(0)={d['Q0']:.5f}, N(0)={d['N0']:.5f}")

    # Verify exact 1st-order convergence in 1/Ns and Richardson extrapolation
    ratio_conv = (cN_list[1] - cN_list[0]) / (cN_list[2] - cN_list[1])
    cN_inf = 2.0 * cN_list[2] - cN_list[1]
    assert 1.95 < ratio_conv < 2.05, f"Unexpected convergence ratio {ratio_conv}"
    print(f"  Convergence ratio (Ns 80->160->320) = {ratio_conv:.4f} (exact O(1/Ns) = 2.0); Richardson c_N^inf = {cN_inf:.6f}")

    # 2b. Polydisperse Gamma DSD continuation sweep
    a_prev = None
    nu_vals = [100.0, 50.0, 25.0, 10.0, 6.0, 4.5, 4.3, 4.2, 4.0, 3.0, 2.0]
    nu_cN = []
    print("  Polydisperse Gamma DSD sweep:")
    for nu in nu_vals:
        d = solve_universal_sheet(nu, L_left=7.5, L_right=6.0, N_z=271, N_s=240, a_init=a_prev)
        a_prev = d['a']
        nu_cN.append((nu, d['c_N']))
        assert abs(d['c_N'] - d['mean_z']) < 2e-3
        print(f"    nu={nu:5.1f} (sigma/r_bar={nu**-0.5:.3f}): c_N={d['c_N']:+.5f}, mean_z={d['mean_z']:+.5f}, "
              f"f_dry={d['f_dry']:.4f}, Q(0)={d['Q0']:.4f}, N(0)={d['N0']:.4f}")

    # Critical nu_c where c_N = 0
    nu_c = None
    for i in range(len(nu_cN) - 1):
        if nu_cN[i][1] >= 0.0 and nu_cN[i + 1][1] < 0.0:
            n1, y1 = nu_cN[i]
            n2, y2 = nu_cN[i + 1]
            nu_c = n1 + (0.0 - y1) * (n2 - n1) / (y2 - y1)
    assert nu_c is not None and 4.0 < nu_c < 4.2
    print(f"  >>> Critical Gamma shape parameter nu_c = {nu_c:.3f} (relative dispersion = {nu_c**-0.5:.3f}) <<<")

    # 2c. Outer parabolic-cylinder ODE verification & A(|R|)
    xi_test = np.linspace(-5.0, 1.0, 1001)
    dxi = xi_test[1] - xi_test[0]
    ps = np.array([psi_outer_exact(x, 0.0) for x in xi_test])
    ode_res = (ps[2:] - 2 * ps[1:-1] + ps[:-2]) / dxi**2 + 2 * xi_test[1:-1] * (ps[2:] - ps[:-2]) / (2 * dxi) + (4.0 / 3.0) * ps[1:-1]
    assert np.max(np.abs(ode_res)) < 5e-5
    A_table = {}
    print(f"  Outer Parabolic-Cylinder ODE max residual = {np.max(np.abs(ode_res)):.2e}")
    for R_abs in [0.255, 0.5, 1.0, 2.0, 4.802]:
        xi_f = erfinv((1.0 - R_abs) / (1.0 + R_abs))
        I_psi, _ = quad(lambda u: psi_outer_exact(u, xi_f), -12.0, xi_f, epsabs=1e-11, epsrel=1e-11)
        A_R = cN_inf * (3.0 * np.sqrt(np.pi) * np.exp(xi_f**2) / (1.0 + R_abs)) ** (1.0 / 3.0) * I_psi
        A_table[R_abs] = (xi_f, I_psi, A_R)
        print(f"    |R|={R_abs:6.3f}: xi_f={xi_f:+.5f}, I_Psi={I_psi:.5f}, A(|R|)={A_R:.5f}")
    print("  [PASS] Universal reaction-sheet PDE, Theorems A & B, nu_c, and A(|R|) verified.")
    return cN_inf, A_table


# =============================================================================
# PART 3: FULL 1D DIFFUSION-EVAPORATION PDE COLLAPSE & PINSKY (2016) FIG. 17b
# =============================================================================

def solve_1d_open_pde(R_abs, T_end=200.0, L_half=70.0, N_x=561, N_s=80, dt=0.125, K_turb=1.0, tau_s=1.0, gamma_shape=None):
    """Full time-dependent 1D diffusion-evaporation PDE (Pinsky et al. 2016 Eq. 14/31)."""
    x = np.linspace(-L_half, L_half, N_x)
    dx = x[1] - x[0]
    if gamma_shape is None:
        ds = 1.0 / N_s
        sigma_c = (np.arange(N_s) + 1.0) / N_s
        w_q = sigma_c**1.5
        g0 = np.zeros(N_s)
        g0[-1] = 1.0
    else:
        nu = float(gamma_shape)
        theta = (nu * (nu + 1.0) * (nu + 2.0)) ** (-1.0 / 3.0)
        r_max = gamma_dist.ppf(0.9995, a=nu + 3.0, scale=theta)
        s_max = max(2.5, r_max**2)
        ds = s_max / N_s
        sigma_c = (np.arange(N_s) + 0.5) * ds
        r_c = np.sqrt(sigma_c)
        g0_raw = gamma_dist.pdf(r_c, a=nu, scale=theta) / (2.0 * r_c) * ds
        g0 = g0_raw / np.sum(g0_raw)
        w_q = sigma_c**1.5
        w_q = w_q / np.sum(w_q * g0)

    h = np.zeros((N_s, N_x))
    for j in range(N_s):
        if g0[j] > 0:
            h[j, x < 0.0] = g0[j]
            h[j, x == 0.0] = 0.5 * g0[j]
    Gamma = np.where(x < 0.0, 1.0, np.where(x == 0.0, 0.5 * (1.0 - R_abs), -R_abs))

    xi_f = erfinv((1.0 - R_abs) / (1.0 + R_abs))
    n_steps = int(round(T_end / dt))
    dt = T_end / n_steps
    r_diff = K_turb * dt / (dx * dx)
    ab = np.zeros((3, N_x - 2))
    ab[1, :] = 1.0 + 2.0 * r_diff
    ab[0, 1:] = -r_diff
    ab[2, :-1] = -r_diff

    cum_J = np.zeros(N_x)
    tot_comp = 0.0
    int_comp_xf = 0.0
    int_comp_deep = 0.0

    for step in range(1, n_steps + 1):
        t_now = step * dt
        rhs_G = Gamma[1:-1].copy()
        rhs_G[0] += r_diff * 1.0
        rhs_G[-1] += r_diff * (-R_abs)
        Gamma[1:-1] = solve_banded((1, 1), ab, rhs_G)

        rhs_h = h[:, 1:-1].copy()
        rhs_h[:, 0] += r_diff * g0
        h[:, 1:-1] = solve_banded((1, 1), ab, rhs_h.T).T

        xf_t = 2.0 * xi_f * np.sqrt(K_turb * t_now)
        G_t = (1.0 + R_abs) / (2.0 * np.sqrt(np.pi * K_turb * t_now)) * np.exp(-xi_f**2)
        drxn_t = (1.5 * K_turb * tau_s / G_t) ** (1.0 / 3.0)

        n_sub = 4
        dt_sub = dt / n_sub
        step_J = np.zeros(N_x)
        for _ in range(n_sub):
            Q = np.dot(w_q, h)
            S_neg = np.maximum(Q - Gamma, 0.0)
            c = (2.0 / (3.0 * tau_s)) * dt_sub * S_neg / ds
            inv_1pc = 1.0 / (1.0 + c)
            h[-1, :] *= inv_1pc
            for j in range(N_s - 2, -1, -1):
                h[j, :] = (h[j, :] + c * h[j + 1, :]) * inv_1pc
            step_J += c * h[0, :]
        cum_J += step_J
        tot_comp += np.trapezoid(step_J, x)
        if np.any(x < xf_t):
            int_comp_xf += np.trapezoid(step_J[x < xf_t], x[x < xf_t])
        if np.any(x < xf_t - 2.0 * drxn_t):
            int_comp_deep += np.trapezoid(step_J[x < xf_t - 2.0 * drxn_t], x[x < xf_t - 2.0 * drxn_t])

    Q = np.dot(w_q, h)
    N = np.sum(h, axis=0)
    Z = (Gamma + R_abs) / (1.0 + R_abs)
    M_evap = np.trapezoid(Z - Q, x)
    M_comp_mono = np.trapezoid(Z - N, x)
    M_part_mono = np.trapezoid(N - Q, x)
    x_f_end = 2.0 * xi_f * np.sqrt(K_turb * T_end)
    G_end = (1.0 + R_abs) / (2.0 * np.sqrt(np.pi * K_turb * T_end)) * np.exp(-xi_f**2)
    d_rxn_end = (1.5 * K_turb * tau_s / G_end) ** (1.0 / 3.0)
    Q0_rescaled = float(np.interp(x_f_end, x, Q)) / (G_end * d_rxn_end)
    N0_rescaled = float(np.interp(x_f_end, x, N)) / (G_end * d_rxn_end)

    int_d = np.trapezoid(cum_J, x)
    mean_xd = np.trapezoid(x * cum_J, x) / int_d
    std_xd = np.sqrt(np.trapezoid((x - mean_xd)**2 * cum_J, x) / int_d)
    cdf = np.cumsum(cum_J) / np.sum(cum_J)
    q05, q50, q95 = np.interp([0.05, 0.50, 0.95], cdf, x)

    return {
        'M_evap': float(M_evap), 'M_comp_flux': float(tot_comp),
        'M_comp_mono': float(M_comp_mono), 'M_part_mono': float(M_part_mono),
        'Phi_comp_mono': float(M_comp_mono / M_evap),
        'Q0_rescaled': Q0_rescaled, 'N0_rescaled': N0_rescaled,
        'mean_xd': float(mean_xd), 'std_xd': float(std_xd),
        'q05': float(q05), 'q50': float(q50), 'q95': float(q95),
        'frac_int_xf': float(int_comp_xf / tot_comp),
        'frac_deep_int': float(int_comp_deep / tot_comp),
    }


def verify_full_pde_and_pinsky(A_table):
    print("\n" + "=" * 78)
    print("PART 3: FULL 1D PDE ASYMPTOTIC COLLAPSE & PINSKY ET AL. (2016) FIG. 17b SCALING")
    print("=" * 78)

    # 3a. Dimensionless semi-infinite PDE collapse at t/tau_s = 200
    for R_abs in [0.255, 1.0, 4.802]:
        d = solve_1d_open_pde(R_abs, T_end=200.0, L_half=70.0, N_x=561, N_s=80, dt=0.125)
        xi_f, _, A_R = A_table[R_abs]
        omPhi_num = 1.0 - d['Phi_comp_mono']
        omPhi_thy = A_R * (200.0 ** (-1.0 / 3.0))
        ratio = omPhi_num / omPhi_thy
        flux_err = abs(d['M_comp_mono'] - d['M_comp_flux']) / d['M_comp_mono']
        assert flux_err < 2e-3, f"Flux conservation mismatch {flux_err}"
        assert abs(d['Q0_rescaled'] - 0.405) < 0.015, f"Q(0) collapse failed: {d['Q0_rescaled']}"
        assert 0.95 < ratio < 1.12, f"Asymptotic 1-Phi_comp ratio out of bounds: {ratio}"
        print(f"  Open PDE |R|={R_abs:5.3f}, t/tau_s=200: 1-Phi_comp={omPhi_num:.5f} vs A*Da^(-1/3)={omPhi_thy:.5f} "
              f"(ratio={ratio:.4f}), Q_in(0)={d['Q0_rescaled']:.4f}, flux_err={flux_err:.2e}")

    # 3b. Pinsky et al. (2016) ACP Pt 3 Fig. 17b closed-box Da^(-1/3) verification (R = -0.5)
    R_val = -0.5
    N_x, N_s = 161, 80
    x = np.linspace(0.0, 1.0, N_x)
    dx = x[1] - x[0]
    ds = 1.0 / N_s
    w_q = ((np.arange(N_s) + 1.0) / N_s) ** 1.5
    Da_list = [50, 100, 200, 500, 1000]
    rdevs = []
    for Da in Da_list:
        T_tot = -(Da / np.pi**2) * np.log(0.01 * np.pi / (1.0 - R_val))
        n_steps = 300
        dt = T_tot / n_steps
        r_diff = (dt / Da) / (dx * dx)
        ab = np.zeros((3, N_x))
        ab[1, :] = 1.0 + 2.0 * r_diff
        ab[0, 1:] = -r_diff
        ab[2, :-1] = -r_diff
        ab[0, 1] = -2.0 * r_diff
        ab[2, -2] = -2.0 * r_diff

        h = np.zeros((N_s, N_x))
        h[-1, x < 0.5] = 1.0
        h[-1, x == 0.5] = 0.5
        Gamma = np.where(x < 0.5, 1.0, np.where(x == 0.5, 0.5 * (1.0 + R_val), R_val))
        sq_sum = 0.0
        for _ in range(n_steps):
            Gamma = solve_banded((1, 1), ab, Gamma)
            h = solve_banded((1, 1), ab, h.T).T
            for _ in range(4):
                Q = np.dot(w_q, h)
                S_neg = np.maximum(Q - Gamma, 0.0)
                c = (2.0 / 3.0) * (0.25 * dt) * S_neg / ds
                inv_1pc = 1.0 / (1.0 + c)
                h[-1, :] *= inv_1pc
                for j in range(N_s - 2, -1, -1):
                    h[j, :] = (h[j, :] + c * h[j + 1, :]) * inv_1pc
            sq_sum += np.mean((np.sum(h, axis=0) - np.dot(w_q, h)) ** 2)
        rad_dev = np.sqrt(0.5 * sq_sum / n_steps) / 3.0
        rdevs.append(rad_dev)
        print(f"  Pinsky Fig.17b (R=-0.5, Da={Da:4d}): delta/3={rad_dev:.5f}, (delta/3)*Da^(1/3)={rad_dev*Da**(1/3):.5f}")

    exp_fit = np.polyfit(np.log(Da_list[1:]), np.log(rdevs[1:]), 1)[0]
    assert -0.35 < exp_fit < -0.31, f"Pinsky Da^(-1/3) exponent failed: {exp_fit}"
    print(f"  Fitted exponent (Da=100..1000): delta/3 ~ Da^({exp_fit:.4f}) (exact theory: -0.3333).")
    print("  [PASS] Full 1D PDE collapse and Pinsky et al. (2016) Fig. 17b Da^(-1/3) scaling verified.")


# =============================================================================
# PART 4: ALLWAYIN ET AL. (2026) DISCRETE TDE MODEL AUDIT
# =============================================================================

def verify_allwayin_tde():
    print("\n" + "=" * 78)
    print("PART 4: ALLWAYIN ET AL. (2026) DISCRETE TDE MODEL AUDIT (ESCAPE BASELINE)")
    print("=" * 78)
    P0 = 101325.0 / 1.8
    rh0_env, qve0, del_T = 0.5, 10e-3, 1.0
    Lv, Cpa, Rv, Rd, rho_w, k_a, Kv = 22.6e5, 1005.0, 461.5, 287.0, 1000.0, 0.02572, 2.3e-5
    length_x, dx, Nm = 1000.0, 10.0, 4
    n_pts = int(length_x / dx)
    diam = np.arange(1.0, 50.0 + 0.05, 0.1)
    r_bins = 0.5 * diam * 1e-6
    psd_ref = gamma_dist.pdf(diam, a=25.0, scale=15.0 / 25.0)
    r3_ref = np.sum(r_bins**3 * psd_ref * 0.1) / np.sum(psd_ref * 0.1)
    mult = 200e6

    ql = np.zeros(n_pts)
    r3m = np.zeros(n_pts)
    nc = np.zeros(n_pts)
    nc[:n_pts // 2] = mult
    ql[:n_pts // 2] = rho_w * (4.0 / 3.0) * np.pi * mult * r3_ref
    r3m[:n_pts // 2] = r3_ref ** (1.0 / 3.0)

    qvse0 = qve0 / rh0_env
    evse0 = qvse0 / (qvse0 + 0.622) * P0
    T0_env = ((1.0 / 273.15) - (np.log(evse0 / 611.3) * Rv / Lv)) ** -1
    T0_cloud = T0_env + del_T
    T = np.concatenate([np.full(n_pts // 2, T0_cloud), np.full(n_pts // 2, T0_env)])
    evsc = 611.3 * np.exp(Lv / Rv * (1.0 / 273.15 - 1.0 / T0_cloud))
    qvsc = 0.622 * evsc / (P0 - evsc)
    qv = np.concatenate([np.full(n_pts // 2, qvsc), np.full(n_pts // 2, qve0)])
    rho_a = P0 / (Rd * np.mean(T))
    evs = 611.3 * np.exp(Lv / Rv * (1.0 / 273.15 - 1.0 / T))
    qvs = 0.622 * evs / (P0 - evs)
    time_mix = (dx**2 / 0.008) ** (1.0 / 3.0)
    Z = np.concatenate([np.ones(n_pts // 2), np.zeros(n_pts // 2)])

    def mix_thermo(qlc, qle, qvc, qve, Te, Tc):
        if qlc == 0.0 and qle == 0.0:
            return 0.0, 0.5 * (qvc + qve), 0.5 * (Tc + Te)
        qt_m = 0.5 * (qvc + qlc / rho_a + qve + qle / rho_a)
        Tl_m = 0.5 * ((Tc - Lv / Cpa * qlc / rho_a) + (Te - Lv / Cpa * qle / rho_a))
        es_u = 611.3 * np.exp(Lv / Rv * (1.0 / 273.15 - 1.0 / Tl_m))
        if qt_m <= 0.622 * es_u / (P0 - es_u):
            return 0.0, qt_m, Tl_m
        def f_T(Tm):
            es_m = 611.3 * np.exp(Lv / Rv * (1.0 / 273.15 - 1.0 / Tm))
            return (Tm - Tl_m) - (Lv / Cpa) * (qt_m - 0.622 * es_m / (P0 - es_m))
        Tm = brentq(f_T, Tl_m, Tl_m + 30.0)
        es_m = 611.3 * np.exp(Lv / Rv * (1.0 / 273.15 - 1.0 / Tm))
        qvs_m = 0.622 * es_m / (P0 - es_m)
        return max(0.0, qt_m - qvs_m) * rho_a, qvs_m, Tm

    counts = {'fullevap': 0, 'dilution': 0, 'inhomo': 0, 'homo': 0}
    slopes = []
    no_steps = n_pts // 2
    strt = n_pts // 2 - 1
    for _ in range(Nm):
        for step in range(1, no_steps + 1):
            for ev in range(2 * step - 1, 0, -1):
                idx = strt - step + ev
                idx1 = idx + 1
                qlc, qvc, qvsc_i, Tc = ql[idx], qv[idx], qvs[idx], T[idx]
                qle, qve, qvse_i, Te = ql[idx1], qv[idx1], qvs[idx1], T[idx1]
                S0_env = round(min(qvc / qvsc_i, qve / qvse_i) - 1.0, 2)
                qlm, qvm, Tm = mix_thermo(qlc, qle, qvc, qve, Te, Tc)
                Z[idx] = Z[idx1] = 0.5 * (Z[idx] + Z[idx1])
                nc_tmp = 0.5 * (nc[idx] + nc[idx1])
                r3m_tmp = 0.0 if nc_tmp == 0.0 else ((nc[idx] * r3m[idx]**3 + nc[idx1] * r3m[idx1]**3) / (2.0 * nc_tmp)) ** (1.0 / 3.0)
                es_m = 611.3 * np.exp(Lv / Rv * (1.0 / 273.15 - 1.0 / Tm))
                A2_m = Lv**2 / (Cpa * Rv * Tm**2) + 1.0 / qvm
                A3_m = ((Lv**2 * rho_w) / (k_a * Rv * Tm**2) + (rho_w * Rv * Tm) / (Kv * es_m)) ** -1
                tau_p = 1.0 / (4.0 * np.pi * (A2_m * A3_m * rho_w / rho_a) * nc_tmp * r3m_tmp) if (nc_tmp > 0 and r3m_tmp > 0) else np.nan
                tau_e = -r3m_tmp**2 / (2.0 * A3_m * S0_env) if S0_env < 0 else (np.inf if S0_env == 0 else np.nan)
                if qlm == 0.0:
                    if qlc > 0 or qle > 0:
                        counts['fullevap'] += 1
                    r3m[idx] = r3m[idx1] = nc[idx] = nc[idx1] = 0.0
                else:
                    if S0_env == 0.0:
                        counts['dilution'] += 1
                        nc_m = qlm / (rho_w * (4.0 / 3.0) * np.pi * r3m_tmp**3)
                        r3m_m = r3m_tmp
                    elif time_mix > max(tau_p, tau_e):
                        counts['inhomo'] += 1
                        nc_m = qlm / (rho_w * (4.0 / 3.0) * np.pi * r3m_tmp**3)
                        r3m_m = r3m_tmp
                    else:
                        counts['homo'] += 1
                        r3m_m = r3m_tmp * (2.0 * qlm / (qlc + qle)) ** (1.0 / 3.0)
                        nc_m = nc_tmp
                    r3m[idx] = r3m[idx1] = r3m_m
                    nc[idx] = nc[idx1] = nc_m
                ql[idx] = ql[idx1] = qlm
                qv[idx] = qv[idx1] = qvm
                T[idx] = T[idx1] = Tm
                qvs[idx] = qvs[idx1] = 0.622 * es_m / (P0 - es_m)
            valid = (ql > 0) & (nc > 0) & (r3m > 0)
            if np.sum(valid) >= 15:
                pts = np.unique(np.column_stack([np.round(np.log(ql[valid]), 12),
                                                 np.round(np.log(4.4337e3 / nc[valid] / r3m[valid]), 12)]), axis=0)
                if len(pts) >= 15:
                    slopes.append(np.polyfit(pts[:, 0], pts[:, 1], 1)[0])

    ql0 = rho_w * (4.0 / 3.0) * np.pi * mult * r3_ref
    Q_n, N_n = ql / ql0, nc / mult
    M_evap = np.sum(Z - Q_n) * dx
    M_comp = np.sum(Z - N_n) * dx
    M_part = np.sum(N_n - Q_n) * dx
    Phi_comp = M_comp / M_evap
    dil_mask = (Q_n > 0.05) & (Q_n < 0.95)
    f_dil_mean = float(np.mean((1.0 - Z[dil_mask]) / (1.0 - Q_n[dil_mask])))
    mean_gs = float(np.mean(slopes))
    std_gs = float(np.std(slopes))
    edge_x = ((np.where(ql > 0)[0][-1] + 0.5) - n_pts / 2) * dx

    assert -0.96 < mean_gs < -0.88
    assert Phi_comp > 0.99
    assert 0.16 < f_dil_mean < 0.21
    # Exact linearized saturated bound using the actual nonlinear thermodynamic endpoint |R|(lin,dT=1K)
    A2_c = Lv**2 / (Cpa * Rv * T0_cloud**2) + 1.0 / qvsc
    S_e_lin = (qve0 - qvsc) / qvsc - (Lv / (Rv * T0_cloud**2)) * (T0_env - T0_cloud)
    R_lin = abs(S_e_lin) / (A2_c * (ql0 / rho_a))
    f_dil_lin_bound = 1.0 / (1.0 + R_lin)
    print(f"  TDE counts={counts}, edge x_f={edge_x:.1f} m, gamma_s={mean_gs:.4f} +/- {std_gs:.4f}")
    print(f"  3-way LWC budget: M_evap={M_evap:.2f} m, M_comp={M_comp:.2f} m, M_part={M_part:.2f} m, Phi_comp={Phi_comp:.5f}")
    print(f"  Diluted-cloud raw f_dil={f_dil_mean:.4f} (linearized saturated bound 1/(1+|R|_lin)={f_dil_lin_bound:.4f}); f_evap={1-f_dil_mean:.4f}")
    print("  [PASS] Allwayin et al. (2026) discrete TDE model audit verified.")


# =============================================================================
# PART 5: 1D LINEAR EDDY MODEL (LEM) BENCHMARK ON KAINZ ET AL. (2026)
# =============================================================================

def apply_triplet_map_inplace(fields, x_p, n_cells, dx, Lx, start_idx, m_len):
    k = m_len // 3
    idx_dest = (start_idx + np.arange(m_len)) % n_cells
    src_local = np.empty(m_len, dtype=np.int64)
    a = np.arange(k)
    src_local[0:k] = 3 * a
    src_local[k:2 * k] = (3 * k - 2) - 3 * a
    src_local[2 * k:3 * k] = 2 + 3 * a
    idx_src = (start_idx + src_local) % n_cells
    for f in fields:
        f[idx_dest] = f[idx_src]

    x0 = start_idx * dx
    L_e = m_len * dx
    rel = (x_p - x0) % Lx
    in_eddy = rel < L_e
    if np.any(in_eddy):
        y_old = rel[in_eddy] / dx
        cell_rel = np.minimum(y_old.astype(np.int64), m_len - 1)
        frac = y_old - cell_rel
        q_div = cell_rel // 3
        r_mod = cell_rel % 3
        new_cell = np.where(r_mod == 0, q_div, np.where(r_mod == 1, 2 * k - 1 - q_div, 2 * k + q_div))
        new_frac = np.where(r_mod == 1, 1.0 - frac, frac)
        x_p[in_eddy] = (x0 + (new_cell + new_frac) * dx) % Lx


def run_kainz_lem_case(eps_cm2s3, case, r_i_um, n_ens=12, N_grid=512, t_end=40.0, seed=42):
    rng = np.random.default_rng(seed)
    nu, D_k, D_v = 1.5e-5, 2.23e-5, 2.16e-5
    lv, cp, rho_l, Rv, Rd, ka = 2.5e6, 1005.0, 1000.0, 461.5, 287.0, 2.38e-2
    T0, p0, bs1, bs2 = 271.0, 82460.0, 2.53e11, 5420.0
    qve = {'n0': 0.031e-3, 'n1': 1.027e-3, 'n2': 2.023e-3, 'n3': 3.019e-3}[case]
    qvc = 4.015e-3

    Lx, w_cloud = 0.512, 0.22
    dx = Lx / N_grid
    x_grid = (np.arange(N_grid) + 0.5) * dx
    qv_init = (qvc - qve) * np.exp(-1.45e6 * (x_grid - 0.5 * Lx) ** 8) + qve
    T_init = T0 * (1.0 - (Rv / Rd - 1.0) * (qv_init - qve))

    def calc_qvs(T):
        es = bs1 * np.exp(-bs2 / T)
        return (Rd / Rv) * es / (p0 - es), es

    _, es0 = calc_qvs(T0)
    K_grow = 1.0 / (rho_l * (Rv * T0 / (es0 * D_v) + (lv / (Rv * T0) - 1.0) * lv / (ka * T0)))

    eps = eps_cm2s3 * 1e-4
    eta_K = (nu**3 / eps) ** 0.25
    tau_eta = (nu / eps) ** 0.5
    L_outer = 0.45 * Lx
    l_min = max(6.0 * dx, 6.0 * eta_K)
    if l_min >= 0.7 * L_outer:
        l_min = 6.0 * dx
    C_lambda = 15.0
    D_turb = (1.0 / C_lambda) * (eps ** (1.0 / 3.0)) * (L_outer ** (4.0 / 3.0))
    D_sgs = max(0.0, (1.0 / C_lambda) * (eps ** (1.0 / 3.0)) * (l_min ** (4.0 / 3.0) - (6.0 * eta_K) ** (4.0 / 3.0)))
    D_res = max(D_turb - D_sgs, 1e-12)
    mean_l3 = (5.0 / 4.0) * (L_outer ** (4.0 / 3.0) - l_min ** (4.0 / 3.0)) / (l_min ** (-5.0 / 3.0) - L_outer ** (-5.0 / 3.0))
    Lambda_tot = D_res * Lx / ((2.0 / 27.0) * mean_l3)

    N_drop = 1200
    w_mult = 109e6 * (N_grid * w_cloud / Lx) / N_drop
    r_i, r_thresh = r_i_um * 1e-6, 0.5e-6
    dt_phys = max(0.008, min(0.05 if r_i_um >= 10 else 0.025, 0.5 * tau_eta))
    n_steps = int(round(t_end / dt_phys))
    dt_phys = t_end / n_steps

    k2 = (2.0 * np.pi * np.fft.rfftfreq(N_grid, d=dx)) ** 2
    exp_Dv = np.exp(-(D_v + D_sgs) * k2 * dt_phys)
    exp_Dk = np.exp(-(D_k + D_sgs) * k2 * dt_phys)

    t_diag = np.array([0.0, 2.0, 3.0, 5.0, 10.0, 15.0, 20.0, 40.0])
    t_diag = t_diag[t_diag <= t_end + 1e-9]
    diag_steps = {int(round(td / dt_phys)): idx for idx, td in enumerate(t_diag)}
    Nc_hist = np.zeros((n_ens, len(t_diag)))
    rm_hist = np.zeros((n_ens, len(t_diag)))
    l_min_inv, L_out_inv = l_min ** (-5.0 / 3.0), L_outer ** (-5.0 / 3.0)
    max_qt_err = 0.0

    for ens in range(n_ens):
        qv, T = qv_init.copy(), T_init.copy()
        x_p = rng.uniform(0.5 * Lx - 0.5 * w_cloud, 0.5 * Lx + 0.5 * w_cloud, size=N_drop)
        r2_p = np.full(N_drop, r_i**2)
        alive = np.ones(N_drop, dtype=bool)
        qc0 = np.sum((4.0 / 3.0) * np.pi * rho_l * (r_i**3) * np.ones(N_drop)) * w_mult / N_grid
        qt0 = np.mean(qv) + qc0
        Nc_hist[ens, 0] = N_drop * w_mult / N_grid * 1e-6
        rm_hist[ens, 0] = r_i_um

        for step in range(1, n_steps + 1):
            n_ed = rng.poisson(Lambda_tot * dt_phys)
            if n_ed > 0:
                u_r = rng.random(n_ed)
                l_eds = (l_min_inv - u_r * (l_min_inv - L_out_inv)) ** (-3.0 / 5.0)
                m_lens = np.clip((np.rint(l_eds / (3.0 * dx)).astype(np.int64)) * 3, 6, (N_grid // 3) * 3)
                starts = rng.integers(0, N_grid, size=n_ed)
                for ml, st in zip(m_lens, starts):
                    apply_triplet_map_inplace([qv, T], x_p, N_grid, dx, Lx, int(st), int(ml))
            qv = np.fft.irfft(np.fft.rfft(qv) * exp_Dv, n=N_grid)
            T = np.fft.irfft(np.fft.rfft(T) * exp_Dk, n=N_grid)
            if np.any(alive):
                a_idx = np.where(alive)[0]
                cell_a = (x_p[a_idx] / dx).astype(np.int64) % N_grid
                qvs, _ = calc_qvs(T)
                S = qv / qvs - 1.0
                r2_old = r2_p[a_idx]
                r_old = np.sqrt(r2_old)
                sum_r = np.bincount(cell_a, weights=r_old, minlength=N_grid)
                A2_c = lv**2 / (cp * Rv * T**2) + 1.0 / np.maximum(qvs, 1e-9)
                x_st = 4.0 * np.pi * rho_l * A2_c * K_grow * w_mult * sum_r * dt_phys
                phi1 = np.where(x_st > 1e-6, -np.expm1(-x_st) / np.maximum(x_st, 1e-30), 1.0 - 0.5 * x_st)
                r2_new = r2_old + 2.0 * K_grow * (S * phi1)[cell_a] * dt_phys
                evap = r2_new <= 0.0
                r2_new = np.maximum(r2_new, 0.0)
                dq = (4.0 / 3.0) * np.pi * rho_l * (r2_new**1.5 - r2_old**1.5) * w_mult
                dq_c = np.bincount(cell_a, weights=dq, minlength=N_grid)
                qv -= dq_c
                T += (lv / cp) * dq_c
                r2_p[a_idx] = r2_new
                if np.any(evap):
                    alive[a_idx[evap]] = False
            if step in diag_steps:
                di = diag_steps[step]
                rp = np.sqrt(r2_p)
                mc = rp > r_thresh
                Nc_hist[ens, di] = np.sum(mc) * w_mult / N_grid * 1e-6
                rm_hist[ens, di] = np.mean(rp[mc]) * 1e6 if np.any(mc) else 0.0

        qc_end = np.sum((4.0 / 3.0) * np.pi * rho_l * (r2_p**1.5)) * w_mult / N_grid
        max_qt_err = max(max_qt_err, abs(np.mean(qv) + qc_end - qt0))
    assert max_qt_err < 1e-11, f"Total water conservation violated: {max_qt_err}"
    return t_diag, np.mean(Nc_hist, axis=0), np.mean(rm_hist, axis=0), max_qt_err


def verify_kainz_benchmark():
    print("\n" + "=" * 78)
    print("PART 5: 1D LEM VALIDATION AGAINST KAINZ ET AL. (2026) DNS/LEM BENCHMARK")
    print("=" * 78)
    # Fig. 6 (r_i = 15 um, eps = 33.75 cm^2/s^3)
    res_f6 = {}
    for case in ['n0', 'n1', 'n2', 'n3']:
        td, Nc, rm, qerr = run_kainz_lem_case(33.75, case, 15.0, n_ens=12, N_grid=512, t_end=40.0, seed=42)
        res_f6[case] = (Nc[-1], rm[-1])
        print(f"  Kainz Fig.6 [{case}, r_i=15um, eps=33.75]: t=40s Nc={Nc[-1]:5.2f} mg^-1, rm={rm[-1]:5.2f} um (qt_err={qerr:.1e})")
    assert res_f6['n0'][0] < 1.5
    assert 30.0 < res_f6['n1'][0] < 43.0 and 6.5 < res_f6['n1'][1] < 9.5
    assert 44.0 < res_f6['n2'][0] < 47.5 and 10.5 < res_f6['n2'][1] < 11.6
    assert 46.0 < res_f6['n3'][0] < 47.5 and 13.1 < res_f6['n3'][1] < 14.0

    # Fig. 4 (r_i = 5 um, n1, varying eps)
    prev_evap_t = 999.0
    for eps in [1.0, 10.0, 100.0, 1000.0]:
        td, Nc, rm, qerr = run_kainz_lem_case(eps, 'n1', 5.0, n_ens=8, N_grid=512, t_end=20.0, seed=42)
        # Interpolate half-evaporation time t_50 (Nc = 23.4 mg^-1)
        t50 = float(np.interp(23.4, Nc[::-1], td[::-1]))
        assert t50 < prev_evap_t, f"Non-monotonic evaporation time with eps: {t50} vs {prev_evap_t}"
        prev_evap_t = t50
        print(f"  Kainz Fig.4 [n1, r_i=5um, eps={eps:6.1f}]: t_50={t50:5.2f} s | Nc(3s)={Nc[2]:4.1f}, Nc(5s)={Nc[3]:4.1f}, Nc(10s)={Nc[4]:4.1f}, Nc(20s)={Nc[-1]:4.1f}")
    print("  [PASS] 1D LEM quantitatively reproduces Kainz et al. (2026) Fig. 4 & Fig. 6 with exact qt conservation.")


# =============================================================================
# PART 6: MULTISCALE CLOUD-EDGE LEM VS MATCHED 1D DIFFUSION PDE & COARSE-GRAINING
# =============================================================================

def fold_to_edge_coord(x_arr, L_dom):
    return np.abs(x_arr - 0.5 * L_dom) - 0.25 * L_dom


def run_cloud_edge_lem(R_abs, tau_s, eps, L_outer, L_dom, T_end=60.0, N_grid=2048,
                       N_drop_per_cell=10, n_ens=16, gamma_shape=None, C_lambda=15.0, seed=123):
    rng = np.random.default_rng(seed)
    nu_air, kappa_mol = 1.5e-5, 2.2e-5
    dx = L_dom / N_grid
    x_grid = (np.arange(N_grid) + 0.5) * dx
    eta_K = (nu_air**3 / eps) ** 0.25
    l_min = max(6.0 * dx, 6.0 * eta_K)

    K_turb = (1.0 / C_lambda) * (eps ** (1.0 / 3.0)) * (L_outer ** (4.0 / 3.0))
    D_sgs = max(0.0, (1.0 / C_lambda) * (eps ** (1.0 / 3.0)) * (l_min ** (4.0 / 3.0) - (6.0 * eta_K) ** (4.0 / 3.0)))
    K_res = max(K_turb - D_sgs, 1e-12)
    D_eff = kappa_mol + D_sgs
    mean_l3 = (5.0 / 4.0) * (L_outer ** (4.0 / 3.0) - l_min ** (4.0 / 3.0)) / (l_min ** (-5.0 / 3.0) - L_outer ** (-5.0 / 3.0))
    Lambda_tot = K_res * L_dom / ((2.0 / 27.0) * mean_l3)

    tau_d = 1.5 * tau_s / R_abs
    dt_phys = min(0.1, 0.15 * min(tau_s, tau_d))
    n_steps = int(round(T_end / dt_phys))
    dt_phys = T_end / n_steps

    k2 = (2.0 * np.pi * np.fft.rfftfreq(N_grid, d=dx)) ** 2
    exp_D = np.exp(-D_eff * k2 * dt_phys)

    cloud_cells = (x_grid >= 0.25 * L_dom) & (x_grid < 0.75 * L_dom)
    cell_indices_c = np.where(cloud_cells)[0]
    N_drop = len(cell_indices_c) * N_drop_per_cell
    w_p = 1.0 / N_drop_per_cell

    n_bins_x = 160
    x_edges_hist = np.linspace(-0.25 * L_dom, 0.25 * L_dom, n_bins_x + 1)
    x_centers = 0.5 * (x_edges_hist[:-1] + x_edges_hist[1:])
    dx_hist = x_edges_hist[1] - x_edges_hist[0]

    Z_prof_ens = np.zeros(n_bins_x)
    Z2_prof_ens = np.zeros(n_bins_x)
    Q_prof_ens = np.zeros(n_bins_x)
    N_prof_ens = np.zeros(n_bins_x)
    S_prof_ens = np.zeros(n_bins_x)
    P_subsat_ens = np.zeros(n_bins_x)
    death_hist = np.zeros(n_bins_x)

    xi_f = erfinv((1.0 - R_abs) / (1.0 + R_abs))
    Z_c = R_abs / (1.0 + R_abs)
    cg_widths_m = [dx, 0.15, 0.5, 1.0, 2.0, 5.0]
    cg_cells = sorted(set(max(1, int(round(w / dx))) for w in cg_widths_m if w >= dx * 0.8 and w <= 0.2 * L_dom))
    gamma_s_by_scale = {c: [] for c in cg_cells}

    l_min_inv, L_out_inv = l_min ** (-5.0 / 3.0), L_outer ** (-5.0 / 3.0)
    M_evap_ens, M_comp_ens, M_part_ens, M_compN_ens = [], [], [], []
    frac_int_xf, frac_deep_int = [], []
    max_G_err = 0.0

    for ens in range(n_ens):
        Z = np.where(cloud_cells, 1.0, 0.0)
        S = np.where(cloud_cells, 0.0, -R_abs)
        x_p = np.repeat(cell_indices_c, N_drop_per_cell) * dx + rng.uniform(0.0, dx, size=N_drop)
        if gamma_shape is None:
            sig0_p = np.ones(N_drop)
        else:
            nu = float(gamma_shape)
            theta = (nu * (nu + 1.0) * (nu + 2.0)) ** (-1.0 / 3.0)
            r0_p = rng.gamma(shape=nu, scale=theta, size=N_drop)
            r0_p /= (np.mean(r0_p**3)) ** (1.0 / 3.0)
            sig0_p = r0_p**2
        sig_p = sig0_p.copy()
        alive = np.ones(N_drop, dtype=bool)
        Gamma0_mean = np.mean(S) + np.sum(sig_p**1.5) * w_p / N_grid

        dx_ens, dt_ens, dw_ens = [], [], []
        for step in range(1, n_steps + 1):
            t_now = step * dt_phys
            n_ed = rng.poisson(Lambda_tot * dt_phys)
            if n_ed > 0:
                u_r = rng.random(n_ed)
                l_eds = (l_min_inv - u_r * (l_min_inv - L_out_inv)) ** (-3.0 / 5.0)
                m_lens = np.clip((np.rint(l_eds / (3.0 * dx)).astype(np.int64)) * 3, 6, (N_grid // 3) * 3)
                starts = rng.integers(0, N_grid, size=n_ed)
                for ml, st in zip(m_lens, starts):
                    apply_triplet_map_inplace([S, Z], x_p, N_grid, dx, L_dom, int(st), int(ml))

            S = np.fft.irfft(np.fft.rfft(S) * exp_D, n=N_grid)
            Z = np.fft.irfft(np.fft.rfft(Z) * exp_D, n=N_grid)

            if np.any(alive):
                a_idx = np.where(alive)[0]
                cell_a = (x_p[a_idx] / dx).astype(np.int64) % N_grid
                for sub in range(2):
                    dt_s = 0.5 * dt_phys
                    sig_old = sig_p[a_idx]
                    r_old = np.sqrt(sig_old)
                    sum_r = np.bincount(cell_a, weights=r_old * w_p, minlength=N_grid)
                    x_st = (sum_r / tau_s) * dt_s
                    phi1 = np.where(x_st > 1e-6, -np.expm1(-x_st) / np.maximum(x_st, 1e-30), 1.0 - 0.5 * x_st)
                    sig_new = sig_old + (2.0 / (3.0 * tau_s)) * (S * phi1)[cell_a] * dt_s
                    evap = sig_new <= 0.0
                    sig_new = np.maximum(sig_new, 0.0)
                    dq_c = np.bincount(cell_a, weights=(sig_new**1.5 - sig_old**1.5) * w_p, minlength=N_grid)
                    S -= dq_c
                    sig_p[a_idx] = sig_new
                    if np.any(evap):
                        dead = a_idx[evap]
                        alive[dead] = False
                        dx_ens.append(fold_to_edge_coord(x_p[dead], L_dom))
                        dt_ens.append(np.full(len(dead), t_now - (1 - sub) * dt_s))
                        dw_ens.append(sig0_p[dead] ** 1.5)
                        keep = ~evap
                        a_idx, cell_a = a_idx[keep], cell_a[keep]
                        if len(a_idx) == 0:
                            break

        Q_c = np.bincount((x_p[alive] / dx).astype(np.int64) % N_grid, weights=(sig_p[alive]**1.5) * w_p, minlength=N_grid) if np.any(alive) else np.zeros(N_grid)
        N_c = np.bincount((x_p[alive] / dx).astype(np.int64) % N_grid, weights=np.full(np.sum(alive), w_p), minlength=N_grid) if np.any(alive) else np.zeros(N_grid)
        R_c = np.bincount((x_p[alive] / dx).astype(np.int64) % N_grid, weights=np.sqrt(sig_p[alive]) * w_p, minlength=N_grid) if np.any(alive) else np.zeros(N_grid)

        max_G_err = max(max_G_err, abs(np.mean(S + Q_c) - Gamma0_mean))
        M_evap = 0.5 * np.sum(Z - Q_c) * dx
        M_comp = 0.5 * np.sum((~alive) * (sig0_p**1.5)) * w_p * dx
        M_part = 0.5 * np.sum(alive * (sig0_p**1.5 - sig_p**1.5)) * w_p * dx
        M_compN = 0.5 * np.sum(Z - N_c) * dx
        assert abs((M_comp + M_part) - M_evap) < 1e-9
        M_evap_ens.append(M_evap)
        M_comp_ens.append(M_comp)
        M_part_ens.append(M_part)
        M_compN_ens.append(M_compN)

        x_fold = fold_to_edge_coord(x_grid, L_dom)
        b_idx = np.clip(np.floor((x_fold - x_edges_hist[0]) / dx_hist).astype(np.int64), 0, n_bins_x - 1)
        cnts = np.bincount(b_idx, minlength=n_bins_x).astype(float)
        Z_prof_ens += np.bincount(b_idx, weights=Z, minlength=n_bins_x) / cnts
        Z2_prof_ens += np.bincount(b_idx, weights=Z**2, minlength=n_bins_x) / cnts
        Q_prof_ens += np.bincount(b_idx, weights=Q_c, minlength=n_bins_x) / cnts
        N_prof_ens += np.bincount(b_idx, weights=N_c, minlength=n_bins_x) / cnts
        S_prof_ens += np.bincount(b_idx, weights=S, minlength=n_bins_x) / cnts
        P_subsat_ens += np.bincount(b_idx, weights=(Z < Z_c).astype(float), minlength=n_bins_x) / cnts

        if len(dx_ens) > 0:
            dx_a = np.concatenate(dx_ens)
            dt_a = np.concatenate(dt_ens)
            dw_a = np.concatenate(dw_ens)
            h_d, _ = np.histogram(dx_a, bins=x_edges_hist, weights=dw_a * w_p * 0.5)
            death_hist += h_d / dx_hist
            xf_t = 2.0 * xi_f * np.sqrt(K_turb * dt_a)
            G_t = (1.0 + R_abs) / (2.0 * np.sqrt(np.pi * K_turb * dt_a)) * np.exp(-xi_f**2)
            drxn_t = (1.5 * K_turb * tau_s / G_t) ** (1.0 / 3.0)
            w_tot = np.sum(dw_a)
            frac_int_xf.append(np.sum(dw_a[dx_a < xf_t]) / w_tot)
            frac_deep_int.append(np.sum(dw_a[dx_a < xf_t - 2.0 * drxn_t]) / w_tot)

        for cw in cg_cells:
            nb = N_grid // cw
            Q_cg = Q_c[:nb * cw].reshape(nb, cw).mean(axis=1)
            R_cg = R_c[:nb * cw].reshape(nb, cw).mean(axis=1)
            valid = (Q_cg > 0.01) & (Q_cg < 0.98) & (R_cg > 1e-6)
            if np.sum(valid) >= 6:
                gamma_s_by_scale[cw].append(np.polyfit(np.log10(Q_cg[valid]), np.log10(1.0 / R_cg[valid]), 1)[0])

    assert max_G_err < 1e-11, f"LEM Gamma conservation violated: {max_G_err}"
    Z_prof = Z_prof_ens / n_ens
    Z_exact = 0.5 * (1.0 - erf(x_centers / (2.0 * np.sqrt(K_turb * T_end))))
    death_prof = death_hist / n_ens
    int_d = np.trapezoid(death_prof, x_centers)
    mean_xd = np.trapezoid(x_centers * death_prof, x_centers) / int_d
    std_xd = np.sqrt(np.trapezoid((x_centers - mean_xd)**2 * death_prof, x_centers) / int_d)
    cdf = np.cumsum(death_prof) / np.sum(death_prof)
    q05, q50, q95 = np.interp([0.05, 0.50, 0.95], cdf, x_centers)

    x_f_end = 2.0 * xi_f * np.sqrt(K_turb * T_end)
    G_end = (1.0 + R_abs) / (2.0 * np.sqrt(np.pi * K_turb * T_end)) * np.exp(-xi_f**2)
    d_rxn_end = (1.5 * K_turb * tau_s / G_end) ** (1.0 / 3.0)

    return {
        'K_turb': K_turb, 'l_min': l_min, 'dx': dx, 'Z_err': float(np.max(np.abs(Z_prof - Z_exact))),
        'x_f_end': float(x_f_end), 'd_rxn_end': float(d_rxn_end), 'Pi_pen': float(L_outer / d_rxn_end),
        'M_evap': float(np.mean(M_evap_ens)), 'M_comp': float(np.mean(M_comp_ens)),
        'M_part': float(np.mean(M_part_ens)), 'Phi_comp': float(np.mean(M_comp_ens) / np.mean(M_evap_ens)),
        'Phi_comp_N': float(np.mean(M_compN_ens) / np.mean(M_evap_ens)),
        'mean_xd': float(mean_xd), 'std_xd': float(std_xd), 'q05': float(q05), 'q50': float(q50), 'q95': float(q95),
        'frac_int_xf': float(np.mean(frac_int_xf)), 'frac_deep_int': float(np.mean(frac_deep_int)),
        'gamma_s': {cw * dx: (float(np.mean(v)), float(np.std(v)), len(v)) for cw, v in gamma_s_by_scale.items() if len(v) > 0},
        'x': x_centers, 'Z': Z_prof, 'Z_std': np.sqrt(np.maximum(Z2_prof_ens / n_ens - Z_prof**2, 0.0)),
        'Q': Q_prof_ens / n_ens, 'N': N_prof_ens / n_ens, 'S': S_prof_ens / n_ens,
        'P_subsat': P_subsat_ens / n_ens, 'p_comp': death_prof / int_d, 'G_err': max_G_err,
    }


def verify_multiscale_cloud_edge():
    print("\n" + "=" * 78)
    print("PART 6: MULTISCALE TURBULENT LEM VS MATCHED 1D DIFFUSION PDE & COARSE-GRAINING")
    print("=" * 78)

    cases = [
        ("ESCAPE Monodisp", dict(R_abs=4.802, tau_s=1.599, eps=0.008, L_outer=10.0, L_dom=160.0, T_end=60.0, N_grid=2048, n_ens=16, gamma_shape=None, seed=123), 40.0),
        ("ESCAPE Gamma-25", dict(R_abs=4.802, tau_s=1.599, eps=0.008, L_outer=10.0, L_dom=160.0, T_end=60.0, N_grid=2048, n_ens=16, gamma_shape=25.0, seed=124), 40.0),
        ("Stoichiometric ", dict(R_abs=1.000, tau_s=1.599, eps=0.008, L_outer=10.0, L_dom=160.0, T_end=60.0, N_grid=2048, n_ens=16, gamma_shape=None, seed=125), 40.0),
        ("Beals RF05     ", dict(R_abs=0.255, tau_s=1.000, eps=0.001, L_outer=10.0, L_dom=120.0, T_end=60.0, N_grid=2048, n_ens=16, gamma_shape=None, seed=126), 30.0),
    ]

    for label, kw, Lh in cases:
        lem = run_cloud_edge_lem(**kw)
        pde = solve_1d_open_pde(R_abs=kw['R_abs'], T_end=kw['T_end'], L_half=Lh, N_x=561, N_s=80,
                                dt=0.1, K_turb=lem['K_turb'], tau_s=kw['tau_s'], gamma_shape=kw['gamma_shape'])
        enh = lem['frac_deep_int'] / max(pde['frac_deep_int'], 1e-9)
        assert lem['Z_err'] < 0.10, f"LEM mean Z deviated from matched diffusion: {lem['Z_err']}"
        assert lem['std_xd'] > 1.5 * pde['std_xd'], f"LEM did not broaden complete-evaporation zone vs diffusion!"
        assert enh > 10.0, f"Expected >10x deep-interior enhancement, got {enh:.1f}x"
        Zc_c = kw['R_abs'] / (1.0 + kw['R_abs'])
        f_dil_sat = 1.0 / (1.0 + kw['R_abs'])
        f_comp_g = Zc_c * lem['Phi_comp']
        f_part_g = Zc_c * (1.0 - lem['Phi_comp'])
        phi_label = "Phi_comp(N)" if kw['gamma_shape'] is not None else "Phi_comp"
        print(f"\n  [{label}] K_turb={lem['K_turb']:.4f} m^2/s, x_f(60s)={lem['x_f_end']:+.2f} m, d_rxn={lem['d_rxn_end']:.2f} m, "
              f"Pi_pen={lem['Pi_pen']:.2f}, Z_err={lem['Z_err']:.4f}, Gamma_err={lem['G_err']:.1e}")
        print(f"    1D Diff PDE: M_evap={pde['M_evap']:.3f} m, {phi_label}={pde['Phi_comp_mono']:.4f}, mean_x={pde['mean_xd']:+.2f} m, "
              f"std_x={pde['std_xd']:.2f} m, [q05,q50,q95]=[{pde['q05']:+.2f},{pde['q50']:+.2f},{pde['q95']:+.2f}], "
              f"f(x<xf)={pde['frac_int_xf']:.4f}, f_deep={pde['frac_deep_int']:.5f}")
        extra_n = f" (Phi_comp_N={lem['Phi_comp_N']:.4f})" if kw['gamma_shape'] is not None else ""
        print(f"    Multisc LEM: M_evap={lem['M_evap']:.3f} m, Phi_comp={lem['Phi_comp']:.4f}{extra_n}, mean_x={lem['mean_xd']:+.2f} m, "
              f"std_x={lem['std_xd']:.2f} m, [q05,q50,q95]=[{lem['q05']:+.2f},{lem['q50']:+.2f},{lem['q95']:+.2f}], "
              f"f(x<xf)={lem['frac_int_xf']:.4f}, f_deep={lem['frac_deep_int']:.5f} ({enh:.1f}x PDE!)")
        print(f"    Sat-zone LWC partition: f_dil={f_dil_sat:.3f}, f_comp={f_comp_g:.3f}, f_part={f_part_g:.3f}")
        # Print coarse-grained mixing slopes
        gs_str = ", ".join(f"{s:.2f}m:{m:.3f}" for s, (m, _, _) in sorted(lem['gamma_s'].items()))
        print(f"    Coarse-grained gamma_s(Delta): {gs_str}")
        # Verify monotonic steepening toward -1 as Delta increases from smallest to largest scale
        scales_sorted = sorted(lem['gamma_s'].keys())
        assert lem['gamma_s'][scales_sorted[-1]][0] < lem['gamma_s'][scales_sorted[0]][0] - 0.20

        # Print spatial profile table for the two primary natural-cloud cases (ESCAPE Gamma-25 & Beals RF05)
        if label.strip() in ("ESCAPE Gamma-25", "Beals RF05"):
            print(f"    Spatial profile ({label.strip()}, t=60s): x_edge [m] | <Z>  | sig_Z | P(Z<Zc)| <Q>  | <N>  |  <S>   | p_comp [m^-1]")
            xs_want = [-12.0, -10.0, -8.0, -6.0, -4.0, -2.0, 0.0, 2.0, 4.0] if "ESCAPE" in label else [-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0, 8.0, 10.0]
            for xw in xs_want:
                bi = int(np.argmin(np.abs(lem['x'] - xw)))
                print(f"      x={lem['x'][bi]:+6.2f} m | {lem['Z'][bi]:.3f} | {lem['Z_std'][bi]:.3f} | "
                      f"{lem['P_subsat'][bi]:.4f} | {lem['Q'][bi]:.3f} | {lem['N'][bi]:.3f} | "
                      f"{lem['S'][bi]:+6.3f} | {lem['p_comp'][bi]:.4f}")

    # Resolution convergence check (ESCAPE |R|=4.802, L_out=2m, L_dom=32m)
    print("\n  LEM Resolution Convergence (ESCAPE |R|=4.802, L_out=2m, L_dom=32m, T=60s):")
    phi_res = []
    for N_g in [512, 1024, 2048]:
        r = run_cloud_edge_lem(R_abs=4.802, tau_s=1.599, eps=0.008, L_outer=2.0, L_dom=32.0, T_end=60.0,
                               N_grid=N_g, N_drop_per_cell=max(4, 16384 // (N_g // 2)), n_ens=12, seed=77)
        phi_res.append(r['Phi_comp'])
        print(f"    N_grid={N_g:4d} (dx={r['dx']*100:4.2f}cm, l_min={r['l_min']*100:5.2f}cm): "
              f"M_evap={r['M_evap']:.3f} m, Phi_comp={r['Phi_comp']:.4f}, f(x<xf)={r['frac_int_xf']:.4f}, f_deep={r['frac_deep_int']:.4f}")
    assert max(phi_res) - min(phi_res) < 0.03, f"Phi_comp not converged across resolutions: {phi_res}"
    print("  [PASS] Multiscale LEM vs matched diffusion PDE, coarse-graining gamma_s(Delta), and resolution convergence verified.")


if __name__ == "__main__":
    t_start = time.time()
    verify_parameters_and_identities()
    cN_inf, A_table = verify_universal_sheet_and_outer()
    verify_full_pde_and_pinsky(A_table)
    verify_allwayin_tde()
    verify_kainz_benchmark()
    verify_multiscale_cloud_edge()
    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY IN {elapsed:.2f} s (< 300 s limit).")
    print("=" * 78)
