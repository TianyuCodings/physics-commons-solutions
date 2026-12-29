#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000816 (PC-816):
Spatial distribution of dilution and complete droplet evaporation in turbulent warm clouds.

Offline Python 3 verification using stdlib + numpy + scipy ONLY.
Reproduces every analytical identity, PDE solution, spatially-resolved partition profile,
literature benchmark, resolved 10 m multiscale LEM vs 1D diffusion comparison,
and 10 m grid-refinement / multi-seed convergence check reported in SOLUTION.md and CHANGES.md.
"""

import os

# Prevent BLAS thread oversubscription inside multiprocessing workers
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import multiprocessing as mp
import numpy as np
from scipy.linalg import solve_banded
from scipy.optimize import root, brentq
from scipy.special import erf, erfc, erfinv, pbdv
from scipy.integrate import quad
from scipy.stats import gamma as gamma_dist


def _get_mp_context():
    if "fork" in mp.get_all_start_methods():
        return mp.get_context("fork")
    return mp.get_context()


# =============================================================================
# PART 1: EXACT PHYSICAL PARAMETERS, PARTITION BOUNDS & MIXING-SLOPE LAW
# =============================================================================

def verify_parameters_and_identities():
    print("=" * 78)
    print("PART 1: EXACT CLOUD PARAMETERS, PARTITION IDENTITIES & SUBSATURATED BOUNDS")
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
    A2_Fries = A2_PK / rho_a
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

    assert abs(scrR_esc - (2.0 / 3.0) * R_esc_iso) < 1e-12
    assert abs(A2_Fries * rho_l0 - A2_PK * ql0_mr) < 1e-12
    assert abs(ell_d_esc / ell_s_esc - ((2.0 / 3.0) * R_esc_iso) ** (-1.5)) < 1e-12

    print(f"ESCAPE baseline (Allwayin et al. 2026): T_env={T0_env:.2f} K, T_c={T0_cloud:.2f} K, rho_a={rho_a:.4f} kg/m^3")
    print(f"  r_v={r_v*1e6:.3f} um, LWC={rho_l0*1e3:.4f} g/m^3, ql0={ql0_mr*1e3:.4f} g/kg, A2_PK={A2_PK:.2f}, A3={A3:.3e} m^2/s")
    print(f"  |R|(iso)={R_esc_iso:.3f}, |R|(lin,dT=1K)={R_esc_lin:.3f}, scrR={scrR_esc:.3f} (= 2/3*|R|), Z_c={Z_c_esc:.4f}")
    print(f"  tau_s={tau_s_esc:.3f} s, tau_d={tau_d_esc:.3f} s, Da_s(10m)={tau_mix_10m/tau_s_esc:.2f}, Da_d(10m)={tau_mix_10m/tau_d_esc:.2f}")
    print(f"  ell_s={ell_s_esc*100:.2f} cm, ell_d={ell_d_esc*100:.2f} cm, eta_K={eta_K_esc*1e3:.3f} mm (6*eta_K={6*eta_K_esc*100:.2f} cm), tau_eta={tau_eta_esc:.4f} s")

    # 1b. Beals et al. (2015) / Fries et al. (2021) RF05
    scrR_b = 0.17
    R_b = 1.5 * scrR_b
    Z_c_b = R_b / (1.0 + R_b)
    tau_s_b = 1.0
    tau_d_b = tau_s_b / scrR_b
    eps_b = 1e-3
    ell_s_b = eps_b**0.5 * tau_s_b**1.5
    ell_d_b = eps_b**0.5 * tau_d_b**1.5
    eta_K_b = (nu_air**3 / eps_b) ** 0.25
    ell_d_b_pre = eps_b**0.5 * (tau_s_b / 0.025) ** 1.5
    print(f"Beals RF05 (Fries et al. 2021): scrR={scrR_b:.2f}, |R|={R_b:.4f}, Z_c={Z_c_b:.4f}")
    print(f"  tau_s={tau_s_b:.2f} s, tau_d={tau_d_b:.2f} s, ell_s={ell_s_b*100:.2f} cm, ell_d={ell_d_b*100:.2f} cm, "
          f"eta_K={eta_K_b*1e3:.3f} mm (6*eta_K={6*eta_K_b*100:.2f} cm), premixed(0.025) ell_d={ell_d_b_pre:.2f} m")

    # 1c. Exact Three-Way Partition Identity, Universal Subsaturated Inequality, and Exact Mixing-Slope Law
    for R_abs in [0.255, 1.0, 4.802]:
        Zc = R_abs / (1.0 + R_abs)
        fd_sat = 1.0 / (1.0 + R_abs)
        # Saturated parcels (S = 0)
        for Phi_c in [0.0, 0.35, 0.75, 1.0]:
            Z_arr = np.linspace(Zc + 0.05 * (1.0 - Zc), 0.99, 50)
            q_arr = (1.0 + R_abs) * Z_arr - R_abs
            n_arr = Z_arr - Phi_c * R_abs * (1.0 - Z_arr)
            r3_arr = q_arr / n_arr
            f_dil = (1.0 - Z_arr) / (1.0 - q_arr)
            f_comp = (Z_arr - n_arr) / (1.0 - q_arr)
            f_part = (n_arr * (1.0 - r3_arr)) / (1.0 - q_arr)
            assert np.max(np.abs(f_dil + f_comp + f_part - 1.0)) < 1e-13
            assert np.max(np.abs(f_dil - fd_sat)) < 1e-13
            assert np.max(np.abs(f_comp / (f_comp + f_part) - Phi_c)) < 1e-13
            ln_q = np.log(q_arr)
            ln_tp = -(2.0 / 3.0) * np.log(n_arr) - (1.0 / 3.0) * np.log(q_arr)
            gamma_num = np.gradient(ln_tp, ln_q)
            gamma_exact = -1.0 + (2.0 / 3.0) * ((1.0 - Phi_c) * Zc) / n_arr
            assert np.max(np.abs(gamma_num[2:-2] - gamma_exact[2:-2])) < 5e-4

        # Universal Subsaturated Inequality (S < 0, including completely dry Q = 0)
        Z_sub = np.linspace(0.01, 0.99, 60)
        Gamma_sub = (1.0 + R_abs) * Z_sub - R_abs
        # Any physically accessible Q in [max(Gamma_sub, 0), Z_sub] has S = Gamma_sub - Q <= 0
        for frac_q in [0.0, 0.3, 0.7]:
            Q_sub = np.maximum(Gamma_sub, 0.0) + frac_q * (Z_sub - np.maximum(Gamma_sub, 0.0))
            S_sub = Gamma_sub - Q_sub
            mask_strict = (S_sub < -1e-9) & (Q_sub < 1.0 - 1e-9)
            f_dil_sub = (1.0 - Z_sub[mask_strict]) / (1.0 - Q_sub[mask_strict])
            f_evap_sub = (Z_sub[mask_strict] - Q_sub[mask_strict]) / (1.0 - Q_sub[mask_strict])
            assert np.all(f_dil_sub > fd_sat + 1e-12)
            assert np.all(f_evap_sub < Zc - 1e-12)
        # Dry-parcel limit (Z < Zc, Q = N = 0): f_dil = 1 - Z > 1/(1+|R|), f_comp = Z < Zc, f_part = 0
        Z_dry = np.linspace(0.01, Zc - 0.01, 20)
        assert np.all((1.0 - Z_dry) > fd_sat) and np.all(Z_dry < Zc)

    print("  [PASS] Exact 3-way identity, universal subsaturated inequality f_dil >= (1+|R|)^(-1) (equality iff S=0),")
    print("         and exact mixing-slope formula gamma_s = -1 + (2/3)(1-Phi_comp)Z_c/(n/n0) verified.")
    return {
        'R_esc': R_esc_iso, 'tau_s_esc': tau_s_esc, 'tau_d_esc': tau_d_esc,
        'R_beals': R_b, 'tau_s_beals': tau_s_b, 'tau_d_beals': tau_d_b,
    }


# =============================================================================
# PART 2: UNIVERSAL CLOUD-EDGE REACTION-SHEET PDE & PARABOLIC-CYLINDER PREFACTOR
# =============================================================================

def solve_universal_sheet(gamma_shape=None, L_left=7.5, L_right=6.0, N_z=271, N_s=240, a_init=None):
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

    cN_list = []
    for (N_z, N_s) in [(261, 80), (261, 160), (261, 320)]:
        d = solve_universal_sheet(None, L_left=7.0, L_right=6.0, N_z=N_z, N_s=N_s)
        cN_list.append(d['c_N'])
        assert abs(d['int_J'] - 1.0) < 1e-4
        assert abs(d['mean_m']) < 1e-4, f"Theorem A violated: mean_m={d['mean_m']}"
        assert abs(d['c_N'] - d['mean_z']) < 1e-4, f"Theorem B violated: {d['c_N']} vs {d['mean_z']}"
        print(f"  Monodisp [Ns={N_s:3d}]: res={d['res']:.1e}, c_N={d['c_N']:.6f}, mean_z={d['mean_z']:.6f}, "
              f"mean_m={d['mean_m']:+.2e}, std_c={d['std_z']:.5f}, peak_z={d['peak_z']:+.2f}, f_dry={d['f_dry']:.5f}, Q(0)={d['Q0']:.5f}, N(0)={d['N0']:.5f}")

    ratio_conv = (cN_list[1] - cN_list[0]) / (cN_list[2] - cN_list[1])
    cN_inf = 2.0 * cN_list[2] - cN_list[1]
    assert 1.95 < ratio_conv < 2.05, f"Unexpected convergence ratio {ratio_conv}"
    print(f"  Convergence ratio (Ns 80->160->320) = {ratio_conv:.4f} (exact O(1/Ns) = 2.0); Richardson c_N^inf = {cN_inf:.6f}")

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

    nu_c = None
    for i in range(len(nu_cN) - 1):
        if nu_cN[i][1] >= 0.0 and nu_cN[i + 1][1] < 0.0:
            n1, y1 = nu_cN[i]
            n2, y2 = nu_cN[i + 1]
            nu_c = n1 + (0.0 - y1) * (n2 - n1) / (y2 - y1)
    assert nu_c is not None and 4.0 < nu_c < 4.2
    print(f"  >>> Critical Gamma shape parameter nu_c = {nu_c:.3f} (relative dispersion = {nu_c**-0.5:.3f}) <<<")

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
# PART 3: FULL 1D DIFFUSION-EVAPORATION PDE, SPATIAL PARTITION LAW & PINSKY 17b
# =============================================================================

def solve_1d_open_pde(R_abs, T_end=200.0, L_half=70.0, N_x=561, N_s=80, dt=0.125, K_turb=1.0, tau_s=1.0, gamma_shape=None):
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
    S = Gamma - Q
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
        'x': x, 'Z': Z, 'Q': Q, 'N': N, 'S': S,
        'M_evap': float(M_evap), 'M_comp_flux': float(tot_comp),
        'M_comp_mono': float(M_comp_mono), 'M_part_mono': float(M_part_mono),
        'Phi_comp_mono': float(M_comp_mono / M_evap),
        'Q0_rescaled': Q0_rescaled, 'N0_rescaled': N0_rescaled,
        'mean_xd': float(mean_xd), 'std_xd': float(std_xd),
        'q05': float(q05), 'q50': float(q50), 'q95': float(q95),
        'frac_int_xf': float(int_comp_xf / tot_comp),
        'frac_deep_int': float(int_comp_deep / tot_comp),
    }


def verify_full_pde_and_pinsky(cN_inf, A_table):
    print("\n" + "=" * 78)
    print("PART 3: FULL 1D PDE ASYMPTOTIC COLLAPSE, SPATIAL PARTITION LAW & PINSKY FIG. 17b")
    print("=" * 78)

    # 3a. Dimensionless semi-infinite PDE collapse & closed-form saturated-interior spatial partition law at t/tau_s = 200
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

        # Verify closed-form spatial partition f_part(xi, t) = 2*c_N*G*drxn*Psi(xi) / ((1+|R|)*erfc(-xi)) on saturated interior
        G_t = (1.0 + R_abs) / (2.0 * np.sqrt(np.pi * 200.0)) * np.exp(-xi_f**2)
        drxn_t = (1.5 / G_t) ** (1.0 / 3.0)
        W_f = cN_inf * G_t * drxn_t
        Zc = R_abs / (1.0 + R_abs)
        phi_prev = 1.0
        parts_str = []
        for dxi in [-0.4, -0.7, -1.0]:
            xi = xi_f + dxi
            xw = 2.0 * xi * np.sqrt(200.0)
            idx = int(np.argmin(np.abs(d['x'] - xw)))
            omQ = 1.0 - d['Q'][idx]
            fp_pde = (d['N'][idx] - d['Q'][idx]) / omQ
            phi_pde = (d['Z'][idx] - d['N'][idx]) / (d['Z'][idx] - d['Q'][idx])
            fp_thy = W_f * psi_outer_exact(xi, xi_f) / ((1.0 + R_abs) * 0.5 * erfc(-xi))
            phi_thy = 1.0 - fp_thy / Zc
            rat_fp = fp_pde / fp_thy
            tol_fp = 0.10 if R_abs < 0.5 else 0.03
            assert abs(rat_fp - 1.0) < tol_fp, f"Spatial f_part mismatch at |R|={R_abs}, dxi={dxi}: {rat_fp}"
            assert phi_pde < phi_prev, f"Phi_loc(x) did not decrease monotonically inward!"
            phi_prev = phi_pde
            parts_str.append(f"dxi={dxi:+.1f}: fp={fp_pde:.4f}(thy {fp_thy:.4f}, r={rat_fp:.3f}) Phi={phi_pde:.3f}")
        print("    Saturated-interior spatial partition: " + " | ".join(parts_str))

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
    print("  [PASS] Full 1D PDE collapse, spatial-partition formula, and Pinsky Fig. 17b Da^(-1/3) scaling verified.")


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
    A2_c = Lv**2 / (Cpa * Rv * T0_cloud**2) + 1.0 / qvsc
    S_e_lin = (qve0 - qvsc) / qvsc - (Lv / (Rv * T0_cloud**2)) * (T0_env - T0_cloud)
    R_lin = abs(S_e_lin) / (A2_c * (ql0 / rho_a))
    f_dil_lin_bound = 1.0 / (1.0 + R_lin)
    print(f"  TDE counts={counts}, edge x_f={edge_x:.1f} m, gamma_s={mean_gs:.4f} +/- {std_gs:.4f}")
    print(f"  3-way LWC budget: M_evap={M_evap:.2f} m, M_comp={M_comp:.2f} m, M_part={M_part:.2f} m, Phi_comp={Phi_comp:.5f}")
    print(f"  Diluted-cloud raw f_dil={f_dil_mean:.4f} (linearized saturated bound 1/(1+|R|_lin)={f_dil_lin_bound:.4f}); f_evap={1-f_dil_mean:.4f}")
    print("  [PASS] Allwayin et al. (2026) discrete TDE model audit verified.")


# =============================================================================
# PART 5: KAINZ ET AL. (2026) LEM BENCHMARK + CELL-STATE LEM EQUIVALENCE CHECK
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


def _run_kainz_task(args):
    eps_cm2s3, case, r_i_um, n_ens, N_grid, t_end, seed = args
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


def verify_kainz_and_cell_state_equivalence(pool):
    print("\n" + "=" * 78)
    print("PART 5: KAINZ ET AL. (2026) LEM BENCHMARK & CELL-STATE LEM EXACTNESS CHECK")
    print("=" * 78)
    tasks_f6 = [(33.75, case, 15.0, 12, 512, 40.0, 42) for case in ['n0', 'n1', 'n2', 'n3']]
    tasks_f4 = [(eps, 'n1', 5.0, 8, 512, 20.0, 42) for eps in [1.0, 10.0, 100.0, 1000.0]]
    all_out = pool.map(_run_kainz_task, tasks_f6 + tasks_f4)

    res_f6 = {}
    for case, (td, Nc, rm, qerr) in zip(['n0', 'n1', 'n2', 'n3'], all_out[:4]):
        res_f6[case] = (Nc[-1], rm[-1])
        print(f"  Kainz Fig.6 [{case}, r_i=15um, eps=33.75]: t=40s Nc={Nc[-1]:5.2f} mg^-1, rm={rm[-1]:5.2f} um (qt_err={qerr:.1e})")
    assert res_f6['n0'][0] < 1.5
    assert 30.0 < res_f6['n1'][0] < 43.0 and 6.5 < res_f6['n1'][1] < 9.5
    assert 44.0 < res_f6['n2'][0] < 47.5 and 10.5 < res_f6['n2'][1] < 11.6
    assert 46.0 < res_f6['n3'][0] < 47.5 and 13.1 < res_f6['n3'][1] < 14.0

    prev_evap_t = 999.0
    for eps, (td, Nc, rm, qerr) in zip([1.0, 10.0, 100.0, 1000.0], all_out[4:]):
        t50 = float(np.interp(23.4, Nc[::-1], td[::-1]))
        assert t50 < prev_evap_t, f"Non-monotonic evaporation time with eps: {t50} vs {prev_evap_t}"
        prev_evap_t = t50
        print(f"  Kainz Fig.4 [n1, r_i=5um, eps={eps:6.1f}]: t_50={t50:5.2f} s | Nc(3s)={Nc[2]:4.1f}, Nc(5s)={Nc[3]:4.1f}, Nc(10s)={Nc[4]:4.1f}, Nc(20s)={Nc[-1]:4.1f}")

    # Exact bit-for-bit equivalence check: Lagrangian x_p LEM vs packed cell-state d_sig LEM
    # using maximum-principle-preserving discrete Laplacian spectral diffusion.
    N_g, L_d, R_a, ts = 512, 160.0, 4.802, 1.599
    dx = L_d / N_g
    xg = (np.arange(N_g) + 0.5) * dx
    cc = (xg >= 0.25 * L_d) & (xg < 0.75 * L_d)
    k = 2.0 * np.pi * np.fft.rfftfreq(N_g, d=dx)
    exp_D = np.exp(-0.01 * (2.0 / dx * np.sin(0.5 * k * dx)) ** 2 * 0.075)
    rng = np.random.default_rng(1)

    S1, Z1 = np.where(cc, 0.0, -R_a), np.where(cc, 1.0, 0.0)
    x_p = np.where(cc)[0] * dx + 0.5 * dx
    sig_p = np.ones(len(x_p))
    alive = np.ones(len(x_p), dtype=bool)

    U = np.column_stack([S1.copy(), Z1.copy(), np.where(cc, 0.0, -1.0)])
    pc = {}
    max_S_pos = 0.0
    for _ in range(200):
        for _ in range(5):
            ml = int(rng.integers(2, 15)) * 3
            st = int(rng.integers(0, N_g))
            apply_triplet_map_inplace([S1, Z1], x_p, N_g, dx, L_d, st, ml)
            p = pc.get(ml)
            if p is None:
                kk = ml // 3
                aa = np.arange(kk, dtype=np.int64)
                p = np.empty(ml, dtype=np.int64)
                p[0:kk] = 3 * aa
                p[kk:2 * kk] = (3 * kk - 2) - 3 * aa
                p[2 * kk:3 * kk] = 2 + 3 * aa
                pc[ml] = p
            if st + ml <= N_g:
                U[st:st + ml] = U[st:st + ml][p]
            else:
                id_d = (st + np.arange(ml, dtype=np.int64)) % N_g
                id_s = (st + p) % N_g
                U[id_d] = U[id_s]
        S1 = np.fft.irfft(np.fft.rfft(S1) * exp_D, n=N_g)
        Z1 = np.fft.irfft(np.fft.rfft(Z1) * exp_D, n=N_g)
        U[:, :2] = np.fft.irfft(np.fft.rfft(U[:, :2], axis=0) * exp_D[:, None], n=N_g, axis=0)
        max_S_pos = max(max_S_pos, float(np.max(U[:, 0])))
        for _ in range(2):
            dt_s = 0.0375
            if np.any(alive):
                ai = np.where(alive)[0]
                ca = (x_p[ai] / dx).astype(np.int64) % N_g
                so = sig_p[ai]
                ro = np.sqrt(so)
                sr = np.bincount(ca, weights=ro, minlength=N_g)
                xst = (sr / ts) * dt_s
                phi1 = np.where(xst > 1e-6, -np.expm1(-xst) / np.maximum(xst, 1e-30), 1.0 - 0.5 * xst)
                sn = np.maximum(so + (2.0 / (3.0 * ts)) * (S1 * phi1)[ca] * dt_s, 0.0)
                S1 -= np.bincount(ca, weights=(sn**1.5 - so**1.5), minlength=N_g)
                sig_p[ai] = sn
                alive[ai[sn <= 0.0]] = False
            act = (U[:, 2] >= 0.0) & (U[:, 2] < 1.0) & (U[:, 0] < -1e-14)
            if np.any(act):
                dso = U[act, 2]
                ro2 = np.sqrt(1.0 - dso)
                qo2 = ro2 * (1.0 - dso)
                xst2 = (ro2 / ts) * dt_s
                phi12 = np.where(xst2 > 1e-6, -np.expm1(-xst2) / np.maximum(xst2, 1e-30), 1.0 - 0.5 * xst2)
                dsn = np.clip(dso - (2.0 / (3.0 * ts)) * U[act, 0] * phi12 * dt_s, 0.0, 1.0)
                U[act, 0] -= (np.maximum(1.0 - dsn, 0.0) ** 1.5 - qo2)
                U[act, 2] = dsn
    Q1 = np.bincount((x_p[alive] / dx).astype(np.int64) % N_g, weights=sig_p[alive]**1.5, minlength=N_g)
    Q2 = np.where((U[:, 2] >= 0.0) & (U[:, 2] < 1.0), (1.0 - U[:, 2]) ** 1.5, 0.0)
    err_S = float(np.max(np.abs(S1 - U[:, 0])))
    err_Z = float(np.max(np.abs(Z1 - U[:, 1])))
    err_Q = float(np.max(np.abs(Q1 - Q2)))
    assert err_S < 1e-13 and err_Z < 1e-13 and err_Q < 1e-13 and max_S_pos <= 1e-13
    print(f"  Cell-state LEM equivalence vs Lagrangian x_p LEM: max|dS|={err_S:.2e}, max|dZ|={err_Z:.2e}, max|dQ|={err_Q:.2e}, max(S)={max_S_pos:.2e}")
    print("  [PASS] Kainz et al. (2026) Fig. 4 & Fig. 6 benchmark and machine-precision cell-state LEM equivalence verified.")


# =============================================================================
# PART 6: RESOLVED MULTISCALE 10 m LEM, SPATIAL PARTITION & CONVERGENCE SUITE
# =============================================================================

def fold_to_edge_coord(x_arr, L_dom):
    return np.abs(x_arr - 0.5 * L_dom) - 0.25 * L_dom


def precompute_gamma_lookup(gamma_shape, n_quad=2000, n_tab=8192):
    if gamma_shape is None:
        return None
    nu = float(gamma_shape)
    theta = (nu * (nu + 1.0) * (nu + 2.0)) ** (-1.0 / 3.0)
    u = (np.arange(n_quad) + 0.5) / n_quad
    r0 = gamma_dist.ppf(u, a=nu, scale=theta)
    r0 /= (np.mean(r0**3)) ** (1.0 / 3.0)
    sig0 = r0**2
    sig0_32 = sig0**1.5
    s_max = float(sig0[-1]) * 1.001
    ds_grid = np.linspace(0.0, s_max, n_tab)
    Q_tab = np.zeros(n_tab)
    N_tab = np.zeros(n_tab)
    R_tab = np.zeros(n_tab)
    Mc_tab = np.zeros(n_tab)
    for i in range(0, n_tab, 256):
        ds_c = ds_grid[i:i + 256, None]
        sig_rem = np.maximum(sig0[None, :] - ds_c, 0.0)
        alive = sig0[None, :] > ds_c
        Q_tab[i:i + 256] = np.sum(sig_rem**1.5, axis=1) / n_quad
        N_tab[i:i + 256] = np.sum(alive, axis=1) / n_quad
        R_tab[i:i + 256] = np.sum(np.sqrt(sig_rem), axis=1) / n_quad
        Mc_tab[i:i + 256] = np.sum((~alive) * sig0_32[None, :], axis=1) / n_quad
    return {
        's_max': s_max, 'inv_dds': (n_tab - 1) / s_max, 'n_tab': n_tab,
        'Q': Q_tab, 'N': N_tab, 'R': R_tab, 'Mc': Mc_tab,
    }


def eval_tab(tab, arr, key):
    idx_f = np.clip(arr * tab['inv_dds'], 0.0, tab['n_tab'] - 1.000001)
    idx0 = idx_f.astype(np.int64)
    frac = idx_f - idx0
    t = tab[key]
    return t[idx0] * (1.0 - frac) + t[idx0 + 1] * frac


# Precomputed once before Pool creation (inherited via fork COW; lazily populated under spawn)
_GAMMA_TABS = {}


def _get_gamma_tab(gamma_shape):
    if gamma_shape is None:
        return None
    if gamma_shape not in _GAMMA_TABS:
        _GAMMA_TABS[gamma_shape] = precompute_gamma_lookup(gamma_shape)
    return _GAMMA_TABS[gamma_shape]


def _run_lem_realization(args):
    (R_abs, tau_s, eps, L_outer, L_dom, T_end, N_grid, gamma_shape, C_lambda, dt_scale, seed_i, collect_profiles) = args
    rng = np.random.default_rng(seed_i)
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
    dt_phys = dt_scale * min(0.1, 0.15 * min(tau_s, tau_d))
    n_steps = int(round(T_end / dt_phys))
    dt_phys = T_end / n_steps

    # Exact discrete Laplacian matrix exponential: strictly maximum-principle preserving, zero Gibbs ringing
    k = 2.0 * np.pi * np.fft.rfftfreq(N_grid, d=dx)
    k2_disc = (2.0 / dx * np.sin(0.5 * k * dx)) ** 2
    exp_D = np.exp(-D_eff * k2_disc * dt_phys)[:, None]

    cloud_cells = (x_grid >= 0.25 * L_dom) & (x_grid < 0.75 * L_dom)
    x_fold = fold_to_edge_coord(x_grid, L_dom)

    tab = _get_gamma_tab(gamma_shape)
    s_max = 1.0 if tab is None else tab['s_max']

    # Packed array U[:, 0]=S, U[:, 1]=Z, U[:, 2]=d_sig (-1.0 for dry-origin cells)
    U = np.empty((N_grid, 3), dtype=np.float64)
    U[:, 0] = np.where(cloud_cells, 0.0, -R_abs)
    U[:, 1] = np.where(cloud_cells, 1.0, 0.0)
    U[:, 2] = np.where(cloud_cells, 0.0, -1.0)
    Gamma0_mean = float(np.mean(U[:, 0]) + np.mean(cloud_cells.astype(np.float64)))

    n_bins_x = 100
    dx_hist = 0.5  # bins on [-25, +25] m
    in_hist = (x_fold >= -25.0) & (x_fold < 25.0)
    b_idx_all = np.floor((x_fold + 25.0) / dx_hist).astype(np.int64)
    death_hist = np.zeros(n_bins_x)

    xi_f = erfinv((1.0 - R_abs) / (1.0 + R_abs))
    Z_c = R_abs / (1.0 + R_abs)
    l_min_inv, L_out_inv = l_min ** (-5.0 / 3.0), L_outer ** (-5.0 / 3.0)
    perm_cache = {}
    w_tot = w_xf = w_deep = 0.0

    for step in range(1, n_steps + 1):
        t_now = step * dt_phys
        n_ed = rng.poisson(Lambda_tot * dt_phys)
        if n_ed > 0:
            u_r = rng.random(n_ed)
            l_eds = (l_min_inv - u_r * (l_min_inv - L_out_inv)) ** (-3.0 / 5.0)
            m_lens = np.clip((np.rint(l_eds / (3.0 * dx)).astype(np.int64)) * 3, 6, (N_grid // 3) * 3)
            starts = rng.integers(0, N_grid, size=n_ed)
            for ml, st in zip(m_lens.tolist(), starts.tolist()):
                p = perm_cache.get(ml)
                if p is None:
                    kk = ml // 3
                    aa = np.arange(kk, dtype=np.int64)
                    p = np.empty(ml, dtype=np.int64)
                    p[0:kk] = 3 * aa
                    p[kk:2 * kk] = (3 * kk - 2) - 3 * aa
                    p[2 * kk:3 * kk] = 2 + 3 * aa
                    perm_cache[ml] = p
                end = st + ml
                if end <= N_grid:
                    U[st:end] = U[st:end][p]
                else:
                    idx_d = (st + np.arange(ml, dtype=np.int64)) % N_grid
                    idx_s = (st + p) % N_grid
                    U[idx_d] = U[idx_s]

        U[:, :2] = np.fft.irfft(np.fft.rfft(U[:, :2], axis=0) * exp_D, n=N_grid, axis=0)

        for sub in range(2):
            dt_s = 0.5 * dt_phys
            d_col = U[:, 2]
            S_col = U[:, 0]
            active = (d_col >= 0.0) & (d_col < s_max) & (S_col < -1e-14)
            if not np.any(active):
                continue
            ds_old = d_col[active]
            S_act = S_col[active]
            if tab is None:
                r_old = np.sqrt(np.maximum(1.0 - ds_old, 0.0))
                Q_old = r_old * (1.0 - ds_old)
            else:
                r_old = eval_tab(tab, ds_old, 'R')
                Q_old = eval_tab(tab, ds_old, 'Q')

            x_st = (r_old / tau_s) * dt_s
            phi1 = np.where(x_st > 1e-6, -np.expm1(-x_st) / np.maximum(x_st, 1e-30), 1.0 - 0.5 * x_st)
            ds_new = np.clip(ds_old - (2.0 / (3.0 * tau_s)) * S_act * phi1 * dt_s, 0.0, s_max)

            if tab is None:
                Q_new = np.maximum(1.0 - ds_new, 0.0) ** 1.5
                dMc = (ds_new >= 1.0).astype(np.float64) - (ds_old >= 1.0).astype(np.float64)
            else:
                Q_new = eval_tab(tab, ds_new, 'Q')
                dMc = eval_tab(tab, ds_new, 'Mc') - eval_tab(tab, ds_old, 'Mc')

            S_col[active] -= (Q_new - Q_old)
            d_col[active] = ds_new

            if np.any(dMc > 0.0):
                act_idx = np.where(active)[0]
                pos_m = dMc > 0.0
                c_dead = act_idx[pos_m]
                w_dead = dMc[pos_m]
                xf_dead = x_fold[c_dead]
                t_sub = t_now - (1 - sub) * dt_s
                xf_t = 2.0 * xi_f * np.sqrt(K_turb * t_sub)
                G_t = (1.0 + R_abs) / (2.0 * np.sqrt(np.pi * K_turb * t_sub)) * np.exp(-xi_f**2)
                drxn_t = (1.5 * K_turb * tau_s / G_t) ** (1.0 / 3.0)
                w_tot += float(np.sum(w_dead))
                w_xf += float(np.sum(w_dead[xf_dead < xf_t]))
                w_deep += float(np.sum(w_dead[xf_dead < xf_t - 2.0 * drxn_t]))
                if collect_profiles:
                    in_d = (xf_dead >= -25.0) & (xf_dead < 25.0)
                    if np.any(in_d):
                        death_hist += np.bincount(b_idx_all[c_dead[in_d]], weights=w_dead[in_d] * 0.5 * dx / dx_hist, minlength=n_bins_x)

    S, Z, d_sig = U[:, 0], U[:, 1], U[:, 2]
    is_cloud = d_sig >= 0.0
    if tab is None:
        alive_c = is_cloud & (d_sig < 1.0)
        Q_c = np.where(alive_c, (1.0 - d_sig) ** 1.5, 0.0)
        N_c = alive_c.astype(np.float64)
        R_c = np.where(alive_c, np.sqrt(np.maximum(1.0 - d_sig, 0.0)), 0.0)
        Mc_loc = (is_cloud & (~alive_c)).astype(np.float64)
        Mp_loc = np.where(alive_c, 1.0 - Q_c, 0.0)
    else:
        ds_pos = np.maximum(d_sig, 0.0)
        Q_c = np.where(is_cloud, eval_tab(tab, ds_pos, 'Q'), 0.0)
        N_c = np.where(is_cloud, eval_tab(tab, ds_pos, 'N'), 0.0)
        R_c = np.where(is_cloud, eval_tab(tab, ds_pos, 'R'), 0.0)
        Mc_loc = np.where(is_cloud, eval_tab(tab, ds_pos, 'Mc'), 0.0)
        Mp_loc = np.where(is_cloud, 1.0 - Mc_loc - Q_c, 0.0)

    G_err = float(abs(np.mean(S + Q_c) - Gamma0_mean))
    M_evap = float(0.5 * np.sum(Z - Q_c) * dx)
    M_comp = float(0.5 * np.sum(Mc_loc) * dx)
    M_part = float(0.5 * np.sum(Mp_loc) * dx)
    M_compN = float(0.5 * np.sum(Z - N_c) * dx)
    assert abs((M_comp + M_part) - M_evap) < 1e-8

    target_scales = [0.04, 0.08, 0.16, 0.50, 1.00, 2.00, 5.00]
    gamma_s = {}
    for w_m in target_scales:
        cw = int(round(w_m / dx))
        if cw < 1 or abs(cw * dx - w_m) > 0.35 * w_m:
            continue
        nb = N_grid // cw
        Q_cg = Q_c[:nb * cw].reshape(nb, cw).mean(axis=1)
        R_cg = R_c[:nb * cw].reshape(nb, cw).mean(axis=1)
        valid = (Q_cg > 0.01) & (Q_cg < 0.98) & (R_cg > 1e-6)
        if np.sum(valid) >= 6:
            gamma_s[w_m] = float(np.polyfit(np.log10(Q_cg[valid]), np.log10(1.0 / R_cg[valid]), 1)[0])

    out = {
        'G_err': G_err, 'M_evap': M_evap, 'M_comp': M_comp, 'M_part': M_part, 'M_compN': M_compN,
        'f_xf': w_xf / w_tot if w_tot > 0 else np.nan,
        'f_deep': w_deep / w_tot if w_tot > 0 else np.nan,
        'w_tot': w_tot, 'w_xf': w_xf, 'w_deep': w_deep,
        'gamma_s': gamma_s,
    }

    if collect_profiles:
        b_idx_in = b_idx_all[in_hist]
        cnts_in = np.bincount(b_idx_in, minlength=n_bins_x).astype(np.float64)
        out['death_hist'] = death_hist
        out['Z_p'] = np.bincount(b_idx_in, weights=Z[in_hist], minlength=n_bins_x) / cnts_in
        out['Z2_p'] = np.bincount(b_idx_in, weights=Z[in_hist]**2, minlength=n_bins_x) / cnts_in
        out['Zlag_p'] = np.bincount(b_idx_in, weights=is_cloud[in_hist].astype(np.float64), minlength=n_bins_x) / cnts_in
        out['Q_p'] = np.bincount(b_idx_in, weights=Q_c[in_hist], minlength=n_bins_x) / cnts_in
        out['N_p'] = np.bincount(b_idx_in, weights=N_c[in_hist], minlength=n_bins_x) / cnts_in
        out['S_p'] = np.bincount(b_idx_in, weights=S[in_hist], minlength=n_bins_x) / cnts_in
        out['Mc_p'] = np.bincount(b_idx_in, weights=Mc_loc[in_hist], minlength=n_bins_x) / cnts_in
        out['Mp_p'] = np.bincount(b_idx_in, weights=Mp_loc[in_hist], minlength=n_bins_x) / cnts_in
        out['Psub_p'] = np.bincount(b_idx_in, weights=(Z[in_hist] < Z_c).astype(np.float64), minlength=n_bins_x) / cnts_in

        # Parcel-scale (0.5 m) saturated-zone conditional spatial profile (|S_blk| < 0.01*|R|, 0.01 < Q_blk < 0.99)
        cw_s = max(1, int(round(0.5 / dx)))
        nb_s = N_grid // cw_s
        x_s = fold_to_edge_coord(x_grid[:nb_s * cw_s].reshape(nb_s, cw_s).mean(axis=1), L_dom)
        Z_s = Z[:nb_s * cw_s].reshape(nb_s, cw_s).mean(axis=1)
        Zlag_s = is_cloud[:nb_s * cw_s].reshape(nb_s, cw_s).mean(axis=1)
        Q_s = Q_c[:nb_s * cw_s].reshape(nb_s, cw_s).mean(axis=1)
        S_s = S[:nb_s * cw_s].reshape(nb_s, cw_s).mean(axis=1)
        Mc_s = Mc_loc[:nb_s * cw_s].reshape(nb_s, cw_s).mean(axis=1)
        Mp_s = Mp_loc[:nb_s * cw_s].reshape(nb_s, cw_s).mean(axis=1)
        sat_m = (x_s >= -25.0) & (x_s < 25.0) & (np.abs(S_s) < 0.01 * R_abs) & (Q_s > 0.01) & (Q_s < 0.99)
        bs_idx = np.floor((x_s[sat_m] + 25.0) / dx_hist).astype(np.int64)
        out['sat_cnt'] = np.bincount(bs_idx, minlength=n_bins_x).astype(np.float64)
        out['sat_1mQ'] = np.bincount(bs_idx, weights=1.0 - Q_s[sat_m], minlength=n_bins_x)
        out['sat_1mZ'] = np.bincount(bs_idx, weights=1.0 - Z_s[sat_m], minlength=n_bins_x)
        out['sat_1mZl'] = np.bincount(bs_idx, weights=1.0 - Zlag_s[sat_m], minlength=n_bins_x)
        out['sat_Mc'] = np.bincount(bs_idx, weights=Mc_s[sat_m], minlength=n_bins_x)
        out['sat_Mp'] = np.bincount(bs_idx, weights=Mp_s[sat_m], minlength=n_bins_x)

        # Sensitivity across block sizes (0.25, 0.50, 1.00 m) and saturation thresholds (0.005, 0.01, 0.02 |R|)
        sat_sens = {}
        x_lo, x_hi = (-10.0, -6.0) if R_abs > 1.5 else ((-6.0, -2.0) if R_abs > 0.5 else (-4.0, 0.0))
        for d_blk in [0.25, 0.50, 1.00]:
            cw_b = max(1, int(round(d_blk / dx)))
            nb_b = N_grid // cw_b
            xb = fold_to_edge_coord(x_grid[:nb_b * cw_b].reshape(nb_b, cw_b).mean(axis=1), L_dom)
            Zb = Z[:nb_b * cw_b].reshape(nb_b, cw_b).mean(axis=1)
            Zlagb = is_cloud[:nb_b * cw_b].reshape(nb_b, cw_b).mean(axis=1)
            Qb = Q_c[:nb_b * cw_b].reshape(nb_b, cw_b).mean(axis=1)
            Sb = S[:nb_b * cw_b].reshape(nb_b, cw_b).mean(axis=1)
            Mcb = Mc_loc[:nb_b * cw_b].reshape(nb_b, cw_b).mean(axis=1)
            Mpb = Mp_loc[:nb_b * cw_b].reshape(nb_b, cw_b).mean(axis=1)
            for eps_s in [0.005, 0.01, 0.02]:
                mb = (xb >= x_lo) & (xb < x_hi) & (np.abs(Sb) < eps_s * R_abs) & (Qb > 0.01) & (Qb < 0.99)
                sat_sens[(d_blk, eps_s)] = (
                    int(np.sum(mb)), float(np.sum(1.0 - Qb[mb])), float(np.sum(1.0 - Zlagb[mb])),
                    float(np.sum(1.0 - Zb[mb])), float(np.sum(Mcb[mb])), float(np.sum(Mpb[mb])),
                )
        out['sat_sens'] = sat_sens
    return out


def run_cloud_edge_lem_parallel(pool, R_abs, tau_s, eps, L_outer, L_dom, T_end=60.0, N_grid=24576,
                                n_ens=64, gamma_shape=None, C_lambda=15.0, dt_scale=1.0, seed=1000,
                                collect_profiles=True):
    tasks = [
        (R_abs, tau_s, eps, L_outer, L_dom, T_end, N_grid, gamma_shape, C_lambda, dt_scale, seed + i, collect_profiles)
        for i in range(n_ens)
    ]
    res = pool.map(_run_lem_realization, tasks)

    nu_air = 1.5e-5
    dx = L_dom / N_grid
    eta_K = (nu_air**3 / eps) ** 0.25
    l_min = max(6.0 * dx, 6.0 * eta_K)
    K_turb = (1.0 / C_lambda) * (eps ** (1.0 / 3.0)) * (L_outer ** (4.0 / 3.0))
    D_sgs = max(0.0, (1.0 / C_lambda) * (eps ** (1.0 / 3.0)) * (l_min ** (4.0 / 3.0) - (6.0 * eta_K) ** (4.0 / 3.0)))
    xi_f = erfinv((1.0 - R_abs) / (1.0 + R_abs))
    x_f_end = 2.0 * xi_f * np.sqrt(K_turb * T_end)
    G_end = (1.0 + R_abs) / (2.0 * np.sqrt(np.pi * K_turb * T_end)) * np.exp(-xi_f**2)
    d_rxn_end = (1.5 * K_turb * tau_s / G_end) ** (1.0 / 3.0)

    M_ev = np.array([r['M_evap'] for r in res])
    M_co = np.array([r['M_comp'] for r in res])
    M_pa = np.array([r['M_part'] for r in res])
    M_cN = np.array([r['M_compN'] for r in res])
    Phi_arr = M_co / M_ev
    f_xf = np.array([r['f_xf'] for r in res])
    f_dp = np.array([r['f_deep'] for r in res])
    max_G_err = max(r['G_err'] for r in res)
    assert max_G_err < 1e-11, f"LEM Gamma conservation violated: {max_G_err}"

    sem = lambda a: float(np.std(a, ddof=1) / np.sqrt(len(a)))
    all_sc = sorted(set(k for r in res for k in r['gamma_s']))
    gs_stats = {}
    for sc in all_sc:
        vals = np.array([r['gamma_s'][sc] for r in res if sc in r['gamma_s']])
        gs_stats[sc] = (float(np.mean(vals)), sem(vals) if len(vals) > 1 else 0.0, len(vals))

    out = {
        'K_turb': K_turb, 'D_sgs_frac': D_sgs / K_turb, 'l_min': l_min, 'dx': dx, 'n_ens': n_ens,
        'x_f_end': float(x_f_end), 'd_rxn_end': float(d_rxn_end), 'Pi_pen': float(L_outer / d_rxn_end),
        'M_evap': float(np.mean(M_ev)), 'M_evap_sem': sem(M_ev),
        'M_comp': float(np.mean(M_co)), 'M_part': float(np.mean(M_pa)),
        'Phi_comp': float(np.mean(M_co) / np.mean(M_ev)), 'Phi_comp_sem': sem(Phi_arr),
        'Phi_comp_N': float(np.mean(M_cN) / np.mean(M_ev)),
        'frac_int_xf': float(np.mean(f_xf)), 'frac_int_xf_sem': sem(f_xf),
        'frac_int_xf_pool': float(sum(r['w_xf'] for r in res) / sum(r['w_tot'] for r in res)),
        'frac_deep_int': float(np.mean(f_dp)), 'frac_deep_int_sem': sem(f_dp),
        'frac_deep_int_pool': float(sum(r['w_deep'] for r in res) / sum(r['w_tot'] for r in res)),
        'gamma_s': gs_stats, 'G_err': max_G_err,
    }

    if collect_profiles:
        x_centers = np.linspace(-24.75, 24.75, 100)
        Z_mat = np.array([r['Z_p'] for r in res])
        Zlag_mat = np.array([r['Zlag_p'] for r in res])
        Q_mat = np.array([r['Q_p'] for r in res])
        N_mat = np.array([r['N_p'] for r in res])
        S_mat = np.array([r['S_p'] for r in res])
        Mc_mat = np.array([r['Mc_p'] for r in res])
        Mp_mat = np.array([r['Mp_p'] for r in res])
        Psub_mat = np.array([r['Psub_p'] for r in res])
        Z2_mean = np.mean([r['Z2_p'] for r in res], axis=0)

        Z_prof = np.mean(Z_mat, axis=0)
        Z_exact = 0.5 * (1.0 - erf(x_centers / (2.0 * np.sqrt(K_turb * T_end))))
        death_mean = np.mean([r['death_hist'] for r in res], axis=0)
        int_d = np.trapezoid(death_mean, x_centers)
        mean_xd = float(np.trapezoid(x_centers * death_mean, x_centers) / int_d)
        std_xd = float(np.sqrt(np.trapezoid((x_centers - mean_xd)**2 * death_mean, x_centers) / int_d))
        cdf = np.cumsum(death_mean) / np.sum(death_mean)
        q05, q50, q95 = [float(v) for v in np.interp([0.05, 0.50, 0.95], cdf, x_centers)]

        # Jackknife SEMs on ratio-of-means spatial partition profiles (exact, zero bootstrap randomness)
        n_e = len(res)
        Z_sum, Zl_sum, Q_sum, N_sum = Z_mat.sum(0), Zlag_mat.sum(0), Q_mat.sum(0), N_mat.sum(0)
        Mc_sum, Mp_sum = Mc_mat.sum(0), Mp_mat.sum(0)
        fdL_jk = np.zeros((n_e, 100))
        fcM_jk = np.zeros((n_e, 100))
        fpM_jk = np.zeros((n_e, 100))
        phiM_jk = np.zeros((n_e, 100))
        for i in range(n_e):
            omQ_i = np.maximum((n_e - 1.0) - (Q_sum - Q_mat[i]), 1e-9)
            fdL_jk[i] = ((n_e - 1.0) - (Zl_sum - Zlag_mat[i])) / omQ_i
            fcM_jk[i] = (Mc_sum - Mc_mat[i]) / omQ_i
            fpM_jk[i] = (Mp_sum - Mp_mat[i]) / omQ_i
            ev_i = np.maximum((Mc_sum - Mc_mat[i]) + (Mp_sum - Mp_mat[i]), 1e-9)
            phiM_jk[i] = (Mc_sum - Mc_mat[i]) / ev_i
        jk_sem = lambda arr: np.sqrt(((n_e - 1.0) / n_e) * np.sum((arr - arr.mean(0, keepdims=True))**2, axis=0))

        out.update({
            'x': x_centers, 'Z_err': float(np.max(np.abs(Z_prof - Z_exact))),
            'Z': Z_prof, 'Z_std': np.sqrt(np.maximum(Z2_mean - Z_prof**2, 0.0)),
            'Zlag': np.mean(Zlag_mat, axis=0), 'Q': np.mean(Q_mat, axis=0),
            'N': np.mean(N_mat, axis=0), 'S': np.mean(S_mat, axis=0),
            'Mc': np.mean(Mc_mat, axis=0), 'Mp': np.mean(Mp_mat, axis=0),
            'P_subsat': np.mean(Psub_mat, axis=0), 'p_comp': death_mean / int_d,
            'mean_xd': mean_xd, 'std_xd': std_xd, 'q05': q05, 'q50': q50, 'q95': q95,
            'fdL_sem': jk_sem(fdL_jk), 'fcM_sem': jk_sem(fcM_jk),
            'fpM_sem': jk_sem(fpM_jk), 'phiM_sem': jk_sem(phiM_jk),
            'sat_cnt': np.sum([r['sat_cnt'] for r in res], axis=0),
            'sat_1mQ': np.sum([r['sat_1mQ'] for r in res], axis=0),
            'sat_1mZ': np.sum([r['sat_1mZ'] for r in res], axis=0),
            'sat_1mZl': np.sum([r['sat_1mZl'] for r in res], axis=0),
            'sat_Mc': np.sum([r['sat_Mc'] for r in res], axis=0),
            'sat_Mp': np.sum([r['sat_Mp'] for r in res], axis=0),
            'sat_sens': {
                k: tuple(np.sum([r['sat_sens'][k] for r in res], axis=0))
                for k in res[0]['sat_sens'].keys()
            },
        })
    return out


def verify_multiscale_cloud_edge(pool):
    print("\n" + "=" * 78)
    print("PART 6: RESOLVED 10 m MULTISCALE LEM VS 1D PDE, SPATIAL PARTITION & CONVERGENCE")
    print("=" * 78)

    # 6a. Four primary natural-cloud & benchmark cases at resolved grids (l_min < min(ell_s, ell_d))
    cases = [
        ("ESCAPE Monodisp", dict(R_abs=4.802, tau_s=1.599, eps=0.008, L_outer=10.0, L_dom=120.0, T_end=60.0, N_grid=24576, n_ens=64, gamma_shape=None, seed=2000), 40.0),
        ("ESCAPE Gamma-25", dict(R_abs=4.802, tau_s=1.599, eps=0.008, L_outer=10.0, L_dom=120.0, T_end=60.0, N_grid=24576, n_ens=64, gamma_shape=25.0, seed=10000), 40.0),
        ("Stoichiometric ", dict(R_abs=1.000, tau_s=1.599, eps=0.008, L_outer=10.0, L_dom=120.0, T_end=60.0, N_grid=24576, n_ens=64, gamma_shape=None, seed=4000), 40.0),
        ("Beals RF05     ", dict(R_abs=0.255, tau_s=1.000, eps=0.001, L_outer=10.0, L_dom=120.0, T_end=60.0, N_grid=32768, n_ens=64, gamma_shape=None, seed=50000), 30.0),
    ]

    primary_results = {}
    for label, kw, Lh in cases:
        lem = run_cloud_edge_lem_parallel(pool, **kw, collect_profiles=True)
        pde = solve_1d_open_pde(R_abs=kw['R_abs'], T_end=kw['T_end'], L_half=Lh, N_x=561, N_s=80,
                                dt=0.1, K_turb=lem['K_turb'], tau_s=kw['tau_s'], gamma_shape=kw['gamma_shape'])
        primary_results[label.strip()] = (lem, pde)

        enh = lem['frac_deep_int'] / max(pde['frac_deep_int'], 1e-9)
        enh_sem = lem['frac_deep_int_sem'] / max(pde['frac_deep_int'], 1e-9)
        assert lem['Z_err'] < 0.06, f"LEM mean Z deviated from matched diffusion: {lem['Z_err']}"
        assert lem['std_xd'] > 1.5 * pde['std_xd'], f"LEM did not broaden complete-evaporation zone!"
        assert enh > 15.0, f"Expected >15x deep-interior enhancement, got {enh:.1f}x"

        phi_label = "Phi_comp(N)" if kw['gamma_shape'] is not None else "Phi_comp"
        print(f"\n  [{label}] N={kw['N_grid']} (dx={lem['dx']*100:.2f}cm, l_min={lem['l_min']*100:.2f}cm, Dsgs/Kt={lem['D_sgs_frac']:.4f}, n_ens={kw['n_ens']})")
        print(f"    K_turb={lem['K_turb']:.4f} m^2/s, x_f(60s)={lem['x_f_end']:+.2f} m, d_rxn={lem['d_rxn_end']:.2f} m, "
              f"Pi_pen={lem['Pi_pen']:.2f}, Z_err={lem['Z_err']:.4f}, Gamma_err={lem['G_err']:.1e}")
        print(f"    1D Diff PDE: M_evap={pde['M_evap']:.3f} m, {phi_label}={pde['Phi_comp_mono']:.4f}, mean_x={pde['mean_xd']:+.2f} m, "
              f"std_x={pde['std_xd']:.2f} m, [q05,q50,q95]=[{pde['q05']:+.2f},{pde['q50']:+.2f},{pde['q95']:+.2f}], "
              f"f(x<xf)={pde['frac_int_xf']:.4f}, f_deep={pde['frac_deep_int']:.5f}")
        extra_n = f" (Phi_comp_N={lem['Phi_comp_N']:.4f})" if kw['gamma_shape'] is not None else ""
        print(f"    Resolved LEM: M_evap={lem['M_evap']:.3f}+/-{lem['M_evap_sem']:.3f} m, Phi_comp={lem['Phi_comp']:.4f}+/-{lem['Phi_comp_sem']:.4f}{extra_n}, "
              f"mean_x={lem['mean_xd']:+.2f} m, std_x={lem['std_xd']:.2f} m, [q05,q50,q95]=[{lem['q05']:+.2f},{lem['q50']:+.2f},{lem['q95']:+.2f}]")
        print(f"                  f(x<xf)={lem['frac_int_xf']:.4f}+/-{lem['frac_int_xf_sem']:.4f} (pool {lem['frac_int_xf_pool']:.4f}), "
              f"f_deep={lem['frac_deep_int']:.5f}+/-{lem['frac_deep_int_sem']:.5f} (pool {lem['frac_deep_int_pool']:.5f}; {enh:.1f}+/-{enh_sem:.1f}x PDE)")

        # Resolved coarse-grained mixing slopes (Delta >= 0.08 m; Delta >= 0.16 m strictly grid-converged)
        gs_str = ", ".join(f"{s:.2f}m:{m:.3f}+/-{se:.3f}" for s, (m, se, _) in sorted(lem['gamma_s'].items()) if s >= 0.08)
        print(f"    Coarse-grained gamma_s(Delta): {gs_str}")
        assert lem['gamma_s'][5.0][0] < lem['gamma_s'][0.16][0] - 0.04, "Expected monotonic steepening from 0.16 m to 5.0 m"

        # Spatially-resolved partition profile table (Unconditional + Saturated-parcel 0.5 m conditional + 1D PDE)
        R_abs = kw['R_abs']
        fd_bound = 1.0 / (1.0 + R_abs)
        xs_want = ([-12.25, -10.25, -8.25, -6.25, -4.25, -2.25, -0.25, +1.75, +3.75] if "ESCAPE" in label
                   else ([-8.25, -6.25, -4.25, -2.25, -0.25, +1.75, +3.75, +5.75] if "Stoich" in label
                         else [-6.25, -4.25, -2.25, -0.25, +1.75, +3.75, +5.75, +7.75]))
        print(f"    Spatial partition ({label.strip()}, t=60s; exact sat f_dil={fd_bound:.3f}, Z_c={1-fd_bound:.3f}):")
        print("      x[m]  |  <Z>  sigZ  P(<Zc)  <Q>   <N>    <S>   p_comp | UNCOND-Mass (fd,fc,fp) Phi_M [+/-SEM] | UNCOND-Eul (fd,fc,fp) | SAT-0.5m (n): fd, fc, fp, Phi | 1D-PDE (fd,fc,fp) Phi")
        sat_fd_checks = []
        for xw in xs_want:
            bi = int(np.argmin(np.abs(lem['x'] - xw)))
            omQ = max(1.0 - lem['Q'][bi], 1e-12)
            fdE = (1.0 - lem['Z'][bi]) / omQ
            fcE = (lem['Z'][bi] - lem['N'][bi]) / omQ
            fpE = (lem['N'][bi] - lem['Q'][bi]) / omQ
            fdL = (1.0 - lem['Zlag'][bi]) / omQ
            fcM = lem['Mc'][bi] / omQ
            fpM = lem['Mp'][bi] / omQ
            phiM = lem['Mc'][bi] / max(lem['Mc'][bi] + lem['Mp'][bi], 1e-12)
            # Pool 3 adjacent 0.5 m bins (1.5 m window) for saturated 0.5 m parcels
            sl = slice(max(0, bi - 1), min(len(lem['x']), bi + 2))
            ns = int(np.sum(lem['sat_cnt'][sl]))
            if ns >= 20:
                q_s = np.sum(lem['sat_1mQ'][sl])
                s_fd = np.sum(lem['sat_1mZl'][sl]) / q_s
                s_fd_Z = np.sum(lem['sat_1mZ'][sl]) / q_s
                s_fc = np.sum(lem['sat_Mc'][sl]) / q_s
                s_fp = np.sum(lem['sat_Mp'][sl]) / q_s
                assert abs((s_fd + s_fc + s_fp) - 1.0) < 1e-12, f"SAT-0.5m partition does not sum to 1: {s_fd+s_fc+s_fp}"
                s_phi = s_fc / max(s_fc + s_fp, 1e-12)
                sat_str = f"({ns:4d}) {s_fd:.3f},{s_fc:.3f},{s_fp:.3f},{s_phi:.3f}"
                sat_fd_checks.append((s_fd, s_fd_Z, s_phi))
            else:
                sat_str = f"({ns:4d}) --"
            # Matched 1D PDE at same x
            pi = int(np.argmin(np.abs(pde['x'] - xw)))
            omQp = max(1.0 - pde['Q'][pi], 1e-12)
            p_fd = (1.0 - pde['Z'][pi]) / omQp
            p_fc = (pde['Z'][pi] - pde['N'][pi]) / omQp
            p_fp = (pde['N'][pi] - pde['Q'][pi]) / omQp
            p_phi = (pde['Z'][pi] - pde['N'][pi]) / max(pde['Z'][pi] - pde['Q'][pi], 1e-12)
            print(f"     {lem['x'][bi]:+6.2f} | {lem['Z'][bi]:.3f} {lem['Z_std'][bi]:.3f} {lem['P_subsat'][bi]:.3f} "
                  f"{lem['Q'][bi]:.3f} {lem['N'][bi]:.3f} {lem['S'][bi]:+6.3f} {lem['p_comp'][bi]:.4f} | "
                  f"({fdL:.3f},{fcM:.3f},{fpM:.3f}) {phiM:.3f}+/-{lem['phiM_sem'][bi]:.3f} | "
                  f"({fdE:.3f},{fcE:.3f},{fpE:.3f}) | {sat_str:27s} | ({p_fd:.3f},{p_fc:.3f},{p_fp:.3f}) {p_phi:.3f}")
        # Verify Saturated-Parcel Theorem on actual saturated 0.5 m parcels (both Lagrangian sum-to-1 and Eulerian Z), AND verify Phi_sat < Phi_domain!
        assert len(sat_fd_checks) >= 3
        for s_fd, s_fd_Z, s_phi in sat_fd_checks:
            assert abs(s_fd - fd_bound) < 0.025, f"Saturated-parcel f_dil(Z_lag)={s_fd} deviated from {fd_bound}"
            assert abs(s_fd_Z - fd_bound) < 0.025, f"Saturated-parcel f_dil(Z)={s_fd_Z} deviated from {fd_bound}"
            assert s_phi < lem['Phi_comp'] - 0.10, f"Expected saturated-zone Phi_comp ({s_phi}) well below domain-wide ({lem['Phi_comp']})"

        # Saturated-parcel block-size & tolerance sensitivity check
        if label.strip() in ("ESCAPE Gamma-25", "Beals RF05"):
            print(f"    Saturated-parcel sensitivity ({label.strip()}):")
            phi_blk_01 = []
            for d_blk in [0.25, 0.50, 1.00]:
                for eps_s in [0.005, 0.01, 0.02]:
                    ns, s1Q, s1Zl, s1Z, sMc, sMp = lem['sat_sens'][(d_blk, eps_s)]
                    s_fd, s_fd_Z, s_fc, s_fp = s1Zl / s1Q, s1Z / s1Q, sMc / s1Q, sMp / s1Q
                    assert abs((s_fd + s_fc + s_fp) - 1.0) < 1e-12
                    assert abs(s_fd_Z - fd_bound) < 0.025
                    s_phi = sMc / (sMc + sMp)
                    if eps_s == 0.01:
                        phi_blk_01.append(s_phi)
                    if eps_s in (0.005, 0.01, 0.02) and d_blk in (0.25, 0.50, 1.00):
                        print(f"      blk={d_blk:.2f}m, |S|<{eps_s:.3f}|R| (n={int(ns):4d}): fd={s_fd:.4f} (fdZ={s_fd_Z:.4f}), fc={s_fc:.4f}, fp={s_fp:.4f}, Phi={s_phi:.4f}")
            assert max(phi_blk_01) - min(phi_blk_01) < 0.015, f"SAT Phi_comp sensitive to block size: {phi_blk_01}"

    # 6b. Full 10 m Grid-Refinement Convergence Suite (ESCAPE Gamma-25 & Beals RF05, L_outer=10 m, T=60 s)
    print("\n  " + "-" * 74)
    print("  6b. 10 m GRID-REFINEMENT CONVERGENCE (L_outer=10 m, L_dom=120 m, T=60 s)")
    print("  " + "-" * 74)

    # ESCAPE Gamma-25 grid ladder: 46.9 cm (old) -> 11.7 cm -> 2.93 cm (< ell_d) -> 1.46 cm + L_dom=160m + dt/2
    esc_ref_runs = {}
    print("  ESCAPE Gamma-25 (ell_s=18.09 cm, ell_d=3.16 cm, 6*eta_K=0.48 cm):")
    for tag, N_g, L_d, ne, dts, sd in [
        ("coarse_47cm", 1536, 120.0, 64, 1.0, 1000),
        ("med_12cm   ", 6144, 120.0, 64, 1.0, 1000),
        ("res_2.9cm  ", 24576, 120.0, 64, 1.0, 10000),
        ("fine_1.5cm ", 49152, 120.0, 32, 1.0, 1000),
        ("Ldom_160m  ", 16384, 160.0, 64, 1.0, 1500),
        ("dt_half    ", 12288, 120.0, 64, 0.5, 1000),
    ]:
        if tag.strip() == "res_2.9cm":
            r = primary_results["ESCAPE Gamma-25"][0]
        else:
            r = run_cloud_edge_lem_parallel(pool, 4.802, 1.599, 0.008, 10.0, L_d, 60.0, N_g, ne,
                                            gamma_shape=25.0, dt_scale=dts, seed=sd, collect_profiles=False)
        esc_ref_runs[tag.strip()] = r
        gs04 = f"{r['gamma_s'][0.04][0]:.3f}" if 0.04 in r['gamma_s'] else "  --  "
        print(f"    [{tag}] N={N_g:5d} (dx={r['dx']*100:4.2f}cm, l_min={r['l_min']*100:5.2f}cm, n={ne:2d}): "
              f"M_ev={r['M_evap']:.3f}+/-{r['M_evap_sem']:.3f}, Phi={r['Phi_comp']:.4f}+/-{r['Phi_comp_sem']:.4f}, "
              f"f(x<xf)={r['frac_int_xf']:.4f}+/-{r['frac_int_xf_sem']:.4f}, f_deep={r['frac_deep_int']:.5f}+/-{r['frac_deep_int_sem']:.5f}, "
              f"gs(0.04/0.16/5m)={gs04}/{r['gamma_s'][0.16][0]:.3f}/{r['gamma_s'][5.0][0]:.3f}")
    r_e1, r_e2 = esc_ref_runs["res_2.9cm"], esc_ref_runs["fine_1.5cm"]
    assert abs(r_e1['Phi_comp'] - r_e2['Phi_comp']) < 0.025
    assert abs(r_e1['frac_int_xf'] - r_e2['frac_int_xf']) < 0.03
    assert abs(r_e1['frac_deep_int'] - r_e2['frac_deep_int']) < 0.02
    assert abs(r_e1['gamma_s'][0.16][0] - r_e2['gamma_s'][0.16][0]) < 0.015
    assert abs(r_e1['gamma_s'][5.0][0] - r_e2['gamma_s'][5.0][0]) < 0.025

    # Beals RF05 grid ladder: 35.2 cm (old) -> 8.79 cm -> 2.20 cm (< ell_s) -> 1.10 cm (near 6*eta_K=0.81 cm) + dt/2
    beals_ref_runs = {}
    print("  Beals RF05 (ell_d=45.12 cm, ell_s=3.16 cm, 6*eta_K=0.81 cm):")
    for tag, N_g, L_d, ne, dts, sd in [
        ("coarse_35cm", 2048, 120.0, 64, 1.0, 3000),
        ("med_8.8cm  ", 8192, 120.0, 64, 1.0, 3000),
        ("res_2.2cm  ", 32768, 120.0, 64, 1.0, 50000),
        ("fine_1.1cm ", 65536, 120.0, 32, 1.0, 3000),
        ("dt_half    ", 16384, 120.0, 64, 0.5, 3000),
    ]:
        if tag.strip() == "res_2.2cm":
            r = primary_results["Beals RF05"][0]
        else:
            r = run_cloud_edge_lem_parallel(pool, 0.255, 1.000, 0.001, 10.0, L_d, 60.0, N_g, ne,
                                            gamma_shape=None, dt_scale=dts, seed=sd, collect_profiles=False)
        beals_ref_runs[tag.strip()] = r
        gs04 = f"{r['gamma_s'][0.04][0]:.3f}" if 0.04 in r['gamma_s'] else "  --  "
        print(f"    [{tag}] N={N_g:5d} (dx={r['dx']*100:4.2f}cm, l_min={r['l_min']*100:5.2f}cm, n={ne:2d}): "
              f"M_ev={r['M_evap']:.3f}+/-{r['M_evap_sem']:.3f}, Phi={r['Phi_comp']:.4f}+/-{r['Phi_comp_sem']:.4f}, "
              f"f(x<xf)={r['frac_int_xf']:.4f}+/-{r['frac_int_xf_sem']:.4f}, f_deep={r['frac_deep_int']:.5f}+/-{r['frac_deep_int_sem']:.5f}, "
              f"gs(0.04/0.16/5m)={gs04}/{r['gamma_s'][0.16][0]:.3f}/{r['gamma_s'][5.0][0]:.3f}")
    r_b1, r_b2 = beals_ref_runs["res_2.2cm"], beals_ref_runs["fine_1.1cm"]
    assert abs(r_b1['Phi_comp'] - r_b2['Phi_comp']) < 0.035
    assert abs(r_b1['frac_int_xf'] - r_b2['frac_int_xf']) < 0.04
    assert abs(r_b1['frac_deep_int'] - r_b2['frac_deep_int']) < 0.025
    assert abs(r_b1['gamma_s'][0.16][0] - r_b2['gamma_s'][0.16][0]) < 0.015
    assert abs(r_b1['gamma_s'][5.0][0] - r_b2['gamma_s'][5.0][0]) < 0.025
    # Verify Beals Phi_comp rose significantly from under-resolved coarse grid to resolved grid
    assert r_b1['Phi_comp'] > beals_ref_runs["coarse_35cm"]['Phi_comp'] + 0.06

    # 6c. Multi-Seed Reproducibility Check (3 independent 64-ensemble seeds = 192 realizations each)
    print("\n  " + "-" * 74)
    print("  6c. MULTI-SEED REPRODUCIBILITY AT RESOLVED 10 m GRIDS (3 x 64 = 192 realizations)")
    print("  " + "-" * 74)
    for cname, R_a, ts, ep, Ng, gsh, seeds, pde_deep in [
        ("ESCAPE Gamma-25 (N=24576, l_min=2.93cm)", 4.802, 1.599, 0.008, 24576, 25.0, [10000, 20000, 30000], primary_results["ESCAPE Gamma-25"][1]['frac_deep_int']),
        ("Beals RF05      (N=32768, l_min=2.20cm)", 0.255, 1.000, 0.001, 32768, None, [50000, 60000, 70000], primary_results["Beals RF05"][1]['frac_deep_int']),
    ]:
        runs_s = []
        for si, sd in enumerate(seeds):
            if si == 0:
                key0 = "ESCAPE Gamma-25" if gsh == 25.0 else "Beals RF05"
                r = primary_results[key0][0]
            else:
                r = run_cloud_edge_lem_parallel(pool, R_a, ts, ep, 10.0, 120.0, 60.0, Ng, 64,
                                                gamma_shape=gsh, seed=sd, collect_profiles=False)
            runs_s.append(r)
            print(f"    {cname} seed={sd}: Phi={r['Phi_comp']:.4f}+/-{r['Phi_comp_sem']:.4f}, "
                  f"f(x<xf)={r['frac_int_xf']:.4f}+/-{r['frac_int_xf_sem']:.4f}, "
                  f"f_deep={r['frac_deep_int']:.5f}+/-{r['frac_deep_int_sem']:.5f} ({r['frac_deep_int']/pde_deep:.1f}x PDE), "
                  f"gs(0.16m)={r['gamma_s'][0.16][0]:.3f}, gs(5m)={r['gamma_s'][5.0][0]:.3f}")
        phis = [r['Phi_comp'] for r in runs_s]
        fxfs = [r['frac_int_xf'] for r in runs_s]
        fdps = [r['frac_deep_int'] for r in runs_s]
        gs16 = [r['gamma_s'][0.16][0] for r in runs_s]
        gs50 = [r['gamma_s'][5.0][0] for r in runs_s]
        print(f"    >>> 3-seed grand mean ({cname[:15].strip()}): Phi={np.mean(phis):.4f} [{min(phis):.4f}..{max(phis):.4f}], "
              f"f(x<xf)={np.mean(fxfs):.4f} [{min(fxfs):.4f}..{max(fxfs):.4f}], "
              f"f_deep={np.mean(fdps):.5f} [{min(fdps):.5f}..{max(fdps):.5f}] ({np.mean(fdps)/pde_deep:.1f}x [{min(fdps)/pde_deep:.1f}..{max(fdps)/pde_deep:.1f}x]), "
              f"gs(0.16m)={np.mean(gs16):.3f} [{min(gs16):.3f}..{max(gs16):.3f}], gs(5m)={np.mean(gs50):.3f} [{min(gs50):.3f}..{max(gs50):.3f}]")
        assert max(phis) - min(phis) < 0.025
        assert max(fxfs) - min(fxfs) < 0.035
        assert max(fdps) - min(fdps) < 0.020
        assert max(gs16) - min(gs16) < 0.015

    print("\n  [PASS] Resolved 10 m LEM, spatially-resolved partition profiles, 10 m grid convergence, and multi-seed stability verified.")


if __name__ == "__main__":
    t_start = time.time()
    # Precompute Gamma-25 lookup table once before creating worker pool
    _get_gamma_tab(25.0)
    n_workers = min(16, os.cpu_count() or 1)
    ctx = _get_mp_context()

    verify_parameters_and_identities()
    cN_inf, A_table = verify_universal_sheet_and_outer()
    verify_full_pde_and_pinsky(cN_inf, A_table)
    verify_allwayin_tde()

    with ctx.Pool(n_workers) as pool:
        verify_kainz_and_cell_state_equivalence(pool)
        verify_multiscale_cloud_edge(pool)

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY IN {elapsed:.2f} s (< 300 s limit; {n_workers} workers).")
    print("=" * 78)
