#!/usr/bin/env python3
"""
Verification script for PC-006058 (PC-6058):
Analytical sub-results and heuristic hydro-thermodynamic closure model for the
gravitational-wave suppression factor Sigma in strong deflagration phase
transitions, with grid/cell-size-converged 1D spherical Wigner-Seitz PDE tests
and conservative 2D periodic multi-bubble PDE diagnostics.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Runs cleanly under `python3 -W error` in < 5 minutes and exits with code 0.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

CS2 = 1.0 / 3.0
CS = math.sqrt(CS2)


# ==============================================================================
# 1. EQUATION OF STATE, d-DIMENSIONAL BAG HYDRODYNAMICS & WALL/DROPLET ODEs
# ==============================================================================

def make_model(da_mode="cutting"):
    """Bag-model field-fluid parameters:
      - 'cutting': Cutting et al. (2020) / Correia et al. (2025) benchmark
                   (delta_a/a0 = 5.96e-3, l_w(T_c) = 5.217 / T_c).
      - 'sm_fixed_lw': Cutting et al. (2022) Appendix B fixed-(M^2, l_w) scaling
                   (mu -> mu/sqrt(10), lam -> lam/10): exact 10x larger
                   delta_a/a0 = 5.96e-2 with IDENTICAL l_w(T_c) = 5.217 / T_c.
      - 'sm_like': Bhusal et al. (2026) Sec. 3.2 parameters
                   (delta_a/a0 = 6.00e-2, thinner wall l_w(T_c) = 2.873 / T_c).
    """
    g_star = 106.75
    a0 = (math.pi**2 / 90.0) * g_star
    if da_mode == "cutting":
        M2, mu_pot, lam = 0.0427, 0.168, 0.0732
    elif da_mode == "sm_fixed_lw":
        s = math.sqrt(10.0)
        M2, mu_pot, lam = 0.0427, 0.168 / s, 0.0732 / (s * s)
    elif da_mode == "sm_like":
        M2, mu_pot, lam = 0.1662, 0.312, 0.0732
    else:
        raise ValueError(f"Unknown da_mode: {da_mode}")
    phi_b = (mu_pot + math.sqrt(mu_pot**2 - 4.0 * M2 * lam)) / (2.0 * lam)
    DV0 = -(0.5 * M2 * phi_b**2 - (1.0 / 3.0) * mu_pot * phi_b**3 + 0.25 * lam * phi_b**4)
    Vpp_Tc = M2 - 2.0 * mu_pot * phi_b + 3.0 * lam * phi_b**2 - 6.0 * DV0 / (phi_b**2)
    lw_Tc = 2.0 / math.sqrt(Vpp_Tc)
    return {
        "a0": a0, "M2": M2, "mu": mu_pot, "lam": lam,
        "phi_b": phi_b, "DV0": DV0, "da_a0": DV0 / a0, "lw_Tc": lw_Tc,
    }


def mu_boost(xi, v):
    return (xi - v) / (1.0 - xi * v)


def solve_deflag_d(vw, alpha_n, dim=3, model=None):
    """Self-similar bag-model deflagration in d spatial dimensions (d=2, 3)."""
    if model is None:
        model = make_model("cutting")
    a0, DV0 = model["a0"], model["DV0"]

    def integ(v_wall):
        v_minus = vw
        v_plus = (vw - v_wall) / (1.0 - vw * v_wall)
        gp2 = 1.0 / (1.0 - v_plus**2)
        gm2 = 1.0 / (1.0 - v_minus**2)
        r = (gm2 * v_minus) / (gp2 * v_plus)  # w_+ / w_-
        alpha_plus = (4.0 / 3.0) * (gp2 * v_plus**2 + 0.25 - (gm2 * v_minus**2 + 0.25) / r)

        def rhs(s, y):
            xi, v, logw = y
            dxi = -xi * ((xi - v)**2 - CS2 * (1.0 - xi * v)**2)
            dv = -(dim - 1.0) * v * CS2 * (1.0 - v**2) * (1.0 - xi * v)
            mu = (xi - v) / (1.0 - xi * v)
            dlogw = (4.0 / (1.0 - v**2)) * mu * dv
            return [dxi, dv, dlogw]

        def shock_ev(s, y):
            return mu_boost(y[0], y[1]) * y[0] - CS2
        shock_ev.terminal = True
        shock_ev.direction = 1

        sol = solve_ivp(rhs, [0.0, 200.0], [vw, v_wall, 0.0],
                        events=shock_ev, rtol=1e-9, atol=1e-11)
        if len(sol.t_events[0]) > 0:
            xi_sh, v_sh, logw_sh = sol.y_events[0][0]
            vsh_p = xi_sh
            vsh_m = mu_boost(xi_sh, v_sh)
            w_sh_wn = (vsh_p / (1.0 - vsh_p**2)) / (vsh_m / (1.0 - vsh_m**2))
        else:
            xi_sh, v_sh, logw_sh = sol.y[0, -1], sol.y[1, -1], sol.y[2, -1]
            w_sh_wn = 1.0
        w_plus_wn = w_sh_wn * math.exp(-logw_sh)
        w_minus_wn = w_plus_wn / r
        return {
            "v_wall": v_wall, "v_plus": v_plus, "v_minus": v_minus,
            "xi_sh": xi_sh, "v_sh": v_sh, "alpha_plus": alpha_plus,
            "alpha_n": alpha_plus * w_plus_wn, "w_plus_wn": w_plus_wn,
            "w_minus_wn": w_minus_wn, "r": r, "sol": sol,
        }

    v_wall_sol = brentq(lambda x: integ(x)["alpha_n"] - alpha_n, 1e-6, vw - 1e-6, xtol=1e-10)
    res = integ(v_wall_sol)
    Tn = (DV0 / (3.0 * a0 * alpha_n))**0.25
    wn = 4.0 * a0 * Tn**4
    res["Tn"] = Tn
    res["wn"] = wn
    res["w_plus"] = res["w_plus_wn"] * wn
    res["w_minus"] = res["w_minus_wn"] * wn

    sol = res["sol"]
    xi_arr, v_arr = sol.y[0], sol.y[1]
    w_arr = res["w_plus_wn"] * np.exp(sol.y[2])
    I_kin = np.trapezoid(w_arr * v_arr**2 / (1.0 - v_arr**2) * (xi_arr**(dim - 1)), xi_arr)
    res["kappa_v"] = (4.0 * dim / 3.0) * I_kin / (alpha_n * vw**dim)
    res["K_exp"] = res["kappa_v"] * alpha_n / (1.0 + alpha_n)
    return res


def solve_deton_3d(vw, alpha_n):
    """Self-similar 3D bag-model weak detonation."""
    gp2 = 1.0 / (1.0 - vw**2)

    def f_vm(vm):
        gm2 = 1.0 / (1.0 - vm**2)
        r = (gm2 * vm) / (gp2 * vw)
        ap = (4.0 / 3.0) * (gp2 * vw**2 + 0.25 - (gm2 * vm**2 + 0.25) / r)
        return ap - alpha_n

    vm = brentq(f_vm, CS + 1e-9, vw - 1e-9, xtol=1e-11)
    v_wall = (vw - vm) / (1.0 - vw * vm)
    gm2 = 1.0 / (1.0 - vm**2)
    r = (gm2 * vm) / (gp2 * vw)
    w_minus_wn = 1.0 / r

    def rhs(s, y):
        xi, v, logw = y
        dxi = -xi * ((xi - v)**2 - CS2 * (1.0 - xi * v)**2)
        dv = -2.0 * v * CS2 * (1.0 - v**2) * (1.0 - xi * v)
        mu = (xi - v) / (1.0 - xi * v)
        dlogw = (4.0 / (1.0 - v**2)) * mu * dv
        return [dxi, dv, dlogw]

    def ev_cs(s, y):
        return y[0] - CS - 1e-6
    ev_cs.terminal = True
    ev_cs.direction = -1

    sol = solve_ivp(rhs, [0.0, 200.0], [vw, v_wall, 0.0],
                    events=ev_cs, rtol=1e-10, atol=1e-12, max_step=0.02)
    xi = sol.y[0][::-1]
    v = sol.y[1][::-1]
    w = w_minus_wn * np.exp(sol.y[2][::-1])
    I_kin = np.trapezoid(w * v**2 / (1.0 - v**2) * xi**2, xi)
    kappa_v = 4.0 * I_kin / (alpha_n * vw**3)
    K_exp = kappa_v * alpha_n / (1.0 + alpha_n)
    return {"kappa_v": kappa_v, "K_exp": K_exp, "v_wall": v_wall, "v_minus": vm}


def solve_wall_eta_gen(v_plus, v_minus, w_plus, w_minus, model=None, friction_mode="const"):
    """Exact 1st-order autonomous phase-space wall ODE for y(phi) = (1/2)(phi')^2 (Theorem 1)."""
    if model is None:
        model = make_model("cutting")
    a0, M2, mu_pot, lam, phi_b, DV0 = (
        model["a0"], model["M2"], model["mu"], model["lam"], model["phi_b"], model["DV0"]
    )

    def V0(phi):
        return 0.5 * M2 * phi**2 - (1.0 / 3.0) * mu_pot * phi**3 + 0.25 * lam * phi**4 + DV0

    def dV0(phi):
        return M2 * phi - mu_pot * phi**2 + lam * phi**3

    def a_phi(phi):
        x = phi / phi_b
        return a0 - DV0 * (3.0 * x**2 - 2.0 * x**3)

    def da_phi(phi):
        x = phi / phi_b
        return -DV0 * (6.0 * x - 6.0 * x**2) / phi_b

    gp2 = 1.0 / (1.0 - v_plus**2)
    k2 = w_plus * gp2 * v_plus
    k1 = w_plus * gp2 * v_plus**2 + 0.25 * w_plus - DV0

    N = 100
    eps = 1e-4 * phi_b
    h = (phi_b - eps) / N
    phis = eps + h * np.arange(N + 1)
    V0s = V0(phis); dV0s = dV0(phis); as_ = a_phi(phis); das = da_phi(phis)
    phis_m = phis[:-1] + 0.5 * h
    V0m = V0(phis_m); dV0m = dV0(phis_m); am = a_phi(phis_m); dam = da_phi(phis_m)
    T4_p = w_plus / (4.0 * a0)
    m2_p = M2 + 6.0 * DV0 * T4_p / phi_b**2
    gv_p = v_plus / math.sqrt(1.0 - v_plus**2)
    B_min = math.sqrt(3.0) / 2.0 + 1e-7

    def f_step(y, phi_v, V0v, dV0v, av, dav, eta):
        if y < 0.0:
            return None
        B = (k1 + V0v - y) / k2
        if B <= B_min:
            return 1e9
        v = (2.0 * B - math.sqrt(4.0 * B * B - 3.0)) / 3.0
        w = k2 * (1.0 - v * v) / v
        T4 = w / (4.0 * av)
        gv = v / math.sqrt(1.0 - v * v)
        if friction_mode == "const":
            eta_loc = eta
        elif friction_mode == "phi2_T":
            eta_loc = eta * (phi_v * phi_v) / max(T4**0.25, 1e-4)
        else:
            raise ValueError(friction_mode)
        return dV0v - dav * T4 + eta_loc * gv * math.sqrt(2.0 * y)

    def shoot(eta):
        if friction_mode == "const":
            lam_p = 0.5 * (eta * gv_p + math.sqrt((eta * gv_p)**2 + 4.0 * m2_p))
        else:
            lam_p = math.sqrt(m2_p)
        y = 0.5 * (lam_p * eps)**2
        for i in range(N):
            k_1 = f_step(y, phis[i], V0s[i], dV0s[i], as_[i], das[i], eta)
            if k_1 is None: return -(phi_b - phis[i])
            if k_1 > 1e8: return 1.0 + (phi_b - phis[i])
            k_2 = f_step(y + 0.5 * h * k_1, phis_m[i], V0m[i], dV0m[i], am[i], dam[i], eta)
            if k_2 is None: return -(phi_b - phis_m[i])
            if k_2 > 1e8: return 1.0 + (phi_b - phis_m[i])
            k_3 = f_step(y + 0.5 * h * k_2, phis_m[i], V0m[i], dV0m[i], am[i], dam[i], eta)
            if k_3 is None: return -(phi_b - phis_m[i])
            if k_3 > 1e8: return 1.0 + (phi_b - phis_m[i])
            k_4 = f_step(y + h * k_3, phis[i + 1], V0s[i + 1], dV0s[i + 1], as_[i + 1], das[i + 1], eta)
            if k_4 is None: return -(phi_b - phis[i + 1])
            if k_4 > 1e8: return 1.0 + (phi_b - phis[i + 1])
            y = y + (h / 6.0) * (k_1 + 2.0 * k_2 + 2.0 * k_3 + k_4)
            if y < 0.0 and i < N - 1:
                return -(phi_b - phis[i + 1])
        return y

    eta_lo = 1e-4
    eta_hi = 0.2
    while shoot(eta_hi) < 0.0:
        eta_hi *= 1.5
        if eta_hi > 1e4:
            return np.nan
    if shoot(eta_lo) > 0.0:
        return 0.0
    return brentq(shoot, eta_lo, eta_hi, xtol=1e-7)


def solve_droplet_d(alpha_n, eta_target, dim=3, model=None, friction_mode="const"):
    """Self-similar shrinking droplet in d spatial dimensions closed by global reheating
    w_0 = (1 + alpha_n) w_n (Bhusal et al. 2026 Sec. 6.1) and matched to eta_target."""
    if model is None:
        model = make_model("cutting")
    a0, DV0 = model["a0"], model["DV0"]
    Tn = (DV0 / (3.0 * a0 * alpha_n))**0.25
    wn = 4.0 * a0 * Tn**4
    w0 = wn * (1.0 + alpha_n)

    def eval_xid(xi_d):
        def integ(v_out):
            v_plus = xi_d
            v_minus = (xi_d + v_out) / (1.0 + xi_d * v_out)
            if v_minus >= CS:
                return None
            gp2 = 1.0 / (1.0 - v_plus**2)
            gm2 = 1.0 / (1.0 - v_minus**2)
            r = (gm2 * v_minus) / (gp2 * v_plus)
            alpha_plus = (4.0 / 3.0) * (gp2 * v_plus**2 + 0.25 - (gm2 * v_minus**2 + 0.25) / r)

            def rhs(s, y):
                xi, v, logw = y
                dxi = -xi * ((xi - v)**2 - CS2 * (1.0 - xi * v)**2)
                dv = -(dim - 1.0) * v * CS2 * (1.0 - v**2) * (1.0 - xi * v)
                mu = (xi - v) / (1.0 - xi * v)
                dlogw = (4.0 / (1.0 - v**2)) * mu * dv
                return [dxi, dv, dlogw]

            def reach_cs(s, y):
                return y[0] + CS - 1e-6
            reach_cs.terminal = True
            reach_cs.direction = -1

            sol = solve_ivp(rhs, [0.0, 200.0], [-xi_d, v_out, 0.0],
                            events=reach_cs, rtol=1e-7, atol=1e-9)
            w_minus = w0 * math.exp(-sol.y[2, -1])
            w_plus = r * w_minus
            alpha_plus_req = 4.0 * DV0 / (3.0 * w_plus)
            return {
                "v_out": v_out, "v_plus": v_plus, "v_minus": v_minus,
                "w_plus": w_plus, "w_minus": w_minus, "r": r,
                "res": alpha_plus - alpha_plus_req, "sol": sol,
            }

        v_out_max = (CS - xi_d) / (1.0 - CS * xi_d) - 1e-5
        r_lo = integ(1e-6)
        r_hi = integ(v_out_max)
        if r_lo is None or r_hi is None or r_lo["res"] * r_hi["res"] > 0.0:
            return None
        v_out_sol = brentq(lambda x: integ(x)["res"], 1e-6, v_out_max, xtol=1e-8)
        d = integ(v_out_sol)
        d["eta"] = solve_wall_eta_gen(d["v_plus"], d["v_minus"], d["w_plus"], d["w_minus"],
                                      model, friction_mode)
        sol = d["sol"]
        xi_arr = -sol.y[0]
        v_arr = sol.y[1]
        w_arr = d["w_minus"] * np.exp(sol.y[2])
        I_kin_d = np.trapezoid(w_arr * v_arr**2 / (1.0 - v_arr**2) * (xi_arr**(dim - 1)), xi_arr)
        d["kappa_d_inst"] = (4.0 * dim / 3.0) * I_kin_d / (alpha_n * wn * xi_d**dim)
        return d

    lo_ok = 0.002
    hi_bad = CS - 0.002
    if eval_xid(hi_bad) is not None:
        xi_max = hi_bad
    else:
        a, b = lo_ok, hi_bad
        for _ in range(15):
            m = 0.5 * (a + b)
            if eval_xid(m) is not None:
                a = m
            else:
                b = m
        xi_max = a
    d_lo = eval_xid(lo_ok)
    d_hi = eval_xid(xi_max)
    if d_lo is None or d_hi is None:
        return np.nan, None
    if (d_lo["eta"] - eta_target) * (d_hi["eta"] - eta_target) > 0.0:
        return np.nan, None
    xid = brentq(lambda x: eval_xid(x)["eta"] - eta_target, lo_ok, xi_max, xtol=1e-5)
    return xid, eval_xid(xid)


# ==============================================================================
# 2. RELATIVISTIC RANKINE-HUGONIOT SHELL COLLISION & PALM-SLIVNYAK TESTS
# ==============================================================================

def rh_collision_retention(v):
    """Theorem 3: Available acoustic energy retention fraction in a symmetric
    head-on collision of two planar c_s^2 = 1/3 radiation shells of speed v."""
    v_rsh = (math.sqrt(v * v + 3.0) - v) / 3.0
    u2 = v_rsh
    u1 = (v + v_rsh) / (1.0 + v * v_rsh)
    g1_2 = 1.0 / (1.0 - u1 * u1)
    g2_2 = 1.0 / (1.0 - u2 * u2)
    p2_p1 = (g1_2 * u1) / (g2_2 * u2)
    g = 1.0 / math.sqrt(1.0 - v * v)
    p2_p1_lab = ((4.0 * g * g - 1.0) * v_rsh + 4.0 * g * g * v) / (3.0 * v_rsh)
    S_ratio = (p2_p1**0.75) * math.sqrt(g2_2 / g1_2) * (u2 / u1)
    E_av_before = (4.0 * g * g - 1.0) - 3.0 * (g**(4.0 / 3.0))
    E_av_after = (4.0 * g * g - 1.0) - 3.0 * ((g * S_ratio)**(4.0 / 3.0))
    eta_ret = E_av_after / E_av_before if E_av_before > 1e-15 else 1.0
    return eta_ret, p2_p1, p2_p1_lab, S_ratio


def verify_palm_slivnyak_mc(vw=0.24, xi_sh=0.5778, n_samples=100000, seed=12345):
    """Direct Monte Carlo verification of Theorem 2 in 3D for simultaneous and
    exponential nucleation: N_sh ~ Geometric(q_3) with q_3 = (vw/xi_sh)^3."""
    rng = np.random.default_rng(seed)
    q3 = (vw / xi_sh)**3
    V_min = rng.exponential(1.0, size=n_samples)
    N_sim = rng.poisson(V_min * (1.0 / q3 - 1.0))
    I_b_arr = rng.exponential(1.0, size=n_samples)
    N_exp = rng.poisson(I_b_arr * (1.0 / q3 - 1.0))
    return {
        "q3_exact": q3,
        "f_unsh_sim": float(np.mean(N_sim == 0)),
        "f_unsh_exp": float(np.mean(N_exp == 0)),
        "E_Nsh_exact": 1.0 / q3 - 1.0,
        "E_Nsh_sim": float(np.mean(N_sim)),
        "E_Nsh_exp": float(np.mean(N_exp)),
    }


def compute_volterra_constant():
    """Universal dimensionless Volterra constant C_Volterra for mean-field
    thermally suppressed exponential nucleation inside reheated shocks."""
    ds = 0.01
    s = np.arange(-12.0, 8.0, ds)
    J = np.zeros_like(s)
    for i in range(1, len(s)):
        u = s[:i]
        J[i] = np.trapezoid((((s[i] - u)**3) / 6.0) * np.exp(u - J[:i]), u)
    C_volt = float(np.trapezoid(np.exp(s - J), s))
    norm_chk = float(np.trapezoid(np.exp(-J) * np.gradient(J, s), s))
    return C_volt, norm_chk


# ==============================================================================
# 3. BENCHMARK DATASETS (CUTTING 2020 TABLE I, CUTTING 2022 TABLE IV, CORREIA 2025)
# ==============================================================================

# Cutting, Hindmarsh, Weir (2020), Phys. Rev. Lett. 125, 021302 (arXiv:1906.00480), Table I
# Columns: (vw, alpha, tfin_Tc, eta_Tc, Ubf_max, Ubf_exp, vperp2, vtot2, Omgw_rate, Omgw_exp_rate)
CUTTING_2020_DEFLAG = [
    (0.24, 0.050, 4800, 1.2,  0.036,  0.039,  6.4e-5, 1.3e-3, 4.6e-8,  1.2e-7),
    (0.24, 0.073, 4800, 1.3,  0.048,  0.055,  1.5e-4, 2.3e-3, 1.4e-7,  5.0e-7),
    (0.24, 0.11,  4800, 1.5,  0.063,  0.082,  3.7e-4, 4.1e-3, 4.1e-7,  2.4e-6),
    (0.24, 0.16,  4800, 1.8,  0.074,  0.12,   9.1e-4, 5.7e-3, 6.0e-7,  9.5e-6),
    (0.24, 0.23,  4800, 2.4,  0.075,  0.16,   2.0e-3, 5.9e-3, 4.6e-7,  3.3e-5),
    (0.24, 0.34,  4800, 5.1,  0.066,  0.22,   2.9e-3, 4.4e-3, 2.3e-7,  1.2e-4),

    (0.44, 0.0050,2400, 0.34, 0.0083, 0.0069, 1.7e-7, 6.9e-5, 1.0e-10, 1.2e-10),
    (0.44, 0.016, 2400, 0.52, 0.025,  0.021,  1.4e-6, 6.0e-4, 9.1e-9,  1.1e-8),
    (0.44, 0.050, 2400, 0.66, 0.066,  0.061,  1.6e-5, 4.3e-3, 5.6e-7,  7.2e-7),
    (0.44, 0.073, 2400, 0.71, 0.090,  0.085,  4.0e-5, 7.8e-3, 2.0e-6,  2.8e-6),
    (0.44, 0.11,  2400, 0.81, 0.12,   0.12,   1.1e-4, 1.3e-2, 7.0e-6,  1.0e-5),
    (0.44, 0.16,  2400, 0.94, 0.15,   0.16,   3.0e-4, 2.1e-2, 2.0e-5,  3.7e-5),
    (0.44, 0.23,  2400, 1.2,  0.18,   0.22,   1.0e-3, 3.2e-2, 4.3e-5,  1.3e-4),
    (0.44, 0.34,  2400, 1.7,  0.18,   0.30,   3.6e-3, 3.6e-2, 5.2e-5,  4.2e-4),
    (0.44, 0.50,  2400, 3.5,  0.19,   0.39,   8.0e-3, 4.0e-2, 5.8e-5,  1.2e-3),

    (0.56, 0.050, 2800, 0.53, 0.080,  0.075,  1.3e-5, 5.6e-3, 1.1e-6,  1.7e-6),
    (0.56, 0.073, 2800, 0.59, 0.10,   0.10,   3.5e-5, 9.6e-3, 3.6e-6,  5.3e-6),
    (0.56, 0.11,  2800, 0.67, 0.14,   0.14,   9.2e-5, 1.6e-2, 1.2e-5,  2.0e-5),
    (0.56, 0.16,  2800, 0.76, 0.18,   0.19,   2.4e-4, 2.7e-2, 3.6e-5,  6.4e-5),
    (0.56, 0.23,  2800, 0.90, 0.22,   0.25,   5.8e-4, 4.3e-2, 9.3e-5,  2.0e-4),
    (0.56, 0.34,  2800, 1.2,  0.27,   0.33,   1.5e-3, 6.4e-2, 2.1e-4,  6.2e-4),
    (0.56, 0.50,  2800, 1.7,  0.28,   0.43,   5.2e-3, 7.8e-2, 3.1e-4,  1.8e-3),
    (0.56, 0.67,  2800, 2.9,  0.30,   0.51,   1.1e-2, 9.0e-2, 3.0e-4,  3.7e-3),
]

CUTTING_2020_DETON = [
    (0.82, 0.0050, 2800, 0.11,  0.0064, 0.0066, 2.3e-7, 4.0e-5, 4.8e-11, 1.0e-10),
    (0.82, 0.016,  2800, 0.16,  0.019,  0.020,  2.2e-6, 3.6e-4, 4.3e-9,  9.1e-9),
    (0.82, 0.050,  2800, 0.18,  0.055,  0.061,  1.5e-5, 2.8e-3, 2.9e-7,  7.6e-7),
    (0.82, 0.073,  2800, 0.19,  0.076,  0.088,  2.6e-5, 5.2e-3, 1.1e-6,  3.2e-6),
    (0.82, 0.11,   2800, 0.20,  0.11,   0.13,   4.7e-5, 9.4e-3, 4.1e-6,  1.4e-5),
    (0.82, 0.16,   2800, 0.22,  0.15,   0.18,   8.4e-5, 1.6e-2, 1.2e-5,  5.5e-5),
    (0.92, 0.0050, 2400, 0.053, 0.0051, 0.0051, 3.2e-7, 2.6e-5, 2.0e-11, 3.6e-11),
    (0.92, 0.016,  2400, 0.086, 0.015,  0.016,  3.4e-6, 2.4e-4, 1.9e-9,  3.6e-9),
    (0.92, 0.050,  2400, 0.099, 0.045,  0.049,  2.2e-5, 1.9e-3, 1.5e-7,  3.0e-7),
    (0.92, 0.073,  2400, 0.10,  0.064,  0.070,  3.6e-5, 3.7e-3, 6.0e-7,  1.3e-6),
    (0.92, 0.11,   2400, 0.10,  0.087,  0.10,   5.8e-5, 6.9e-3, 2.4e-6,  6.0e-6),
    (0.92, 0.16,   2400, 0.11,  0.12,   0.14,   8.8e-5, 1.2e-2, 8.4e-6,  2.3e-5),
    (0.92, 0.23,   2400, 0.11,  0.16,   0.20,   1.4e-4, 2.0e-2, 2.6e-5,  8.0e-5),
    (0.92, 0.34,   2400, 0.12,  0.21,   0.27,   2.5e-4, 3.2e-2, 8.1e-5,  2.9e-4),
    (0.92, 0.50,   2400, 0.13,  0.28,   0.36,   4.6e-4, 4.9e-2, 2.2e-4,  9.3e-4),
    (0.92, 0.60,   2400, 0.14,  0.32,   0.42,   6.3e-4, 5.8e-2, 3.5e-4,  1.6e-3),
    (0.92, 0.67,   2400, 0.15,  0.34,   0.45,   7.8e-4, 6.5e-2, 4.5e-4,  2.2e-3),
]

# Cutting, Vilhonen, Weir (2022), Phys. Rev. D 106, 103524 (arXiv:2204.03396), Table IV (vw=0.24)
# Columns: (alpha, vw_1D, vw_3D, K_1D_ratio, K_3D_ratio)
CUTTING_2022_TABLE4 = [
    (0.050, 0.20,  0.22,  1.3,  0.91),
    (0.073, 0.19,  0.20,  1.2,  0.81),
    (0.11,  0.16,  0.18,  1.1,  0.63),
    (0.16,  0.14,  0.15,  1.0,  0.46),
    (0.23,  0.099, 0.11,  0.91, 0.26),
    (0.34,  0.045, 0.051, 0.76, 0.11),
]


def evaluate_deflag_point(row):
    """Evaluate 3D self-similar hydrodynamics + wall/droplet ODEs + heuristic closure."""
    vw, al, tfin, etaC, U3D, Uexp, vp2, vt2, Ogw, Ogwe = row
    m = make_model("cutting")
    h = solve_deflag_d(vw, al, dim=3, model=m)
    eta = solve_wall_eta_gen(h["v_plus"], h["v_minus"], h["w_plus"], h["w_minus"], m, "const")
    xid, d = solve_droplet_d(al, eta, dim=3, model=m, friction_mode="const")
    q3 = (vw / h["xi_sh"])**3
    eta_r, _, _, _ = rh_collision_retention(h["v_wall"])
    kd_kv = d["kappa_d_inst"] / h["kappa_v"] if d is not None else 1.0
    SK = (q3 + (1.0 - q3) * kd_kv) * eta_r
    SK_alg = (q3 + (1.0 - q3) * (h["v_plus"] / vw)**2) * eta_r
    A_w = (h["r"] - 1.0) / (h["r"] + 1.0)
    R_perp = (1.0 / 3.0) * (1.0 - q3)**2 * A_w**2 / max(SK, 1e-6)
    S_par = 1.0 / (1.0 + R_perp)
    fp_th = R_perp * S_par
    a_b = m["a0"] - m["DV0"]
    T0_4 = (h["wn"] * (1.0 + al)) / (4.0 * a_b)
    chi_reheat = T0_4
    return {
        "row": row, "h": h, "eta": eta, "xid": xid, "d": d, "q3": q3,
        "eta_r": eta_r, "kd_kv": kd_kv, "SK": SK, "SK_alg": SK_alg,
        "A_w": A_w, "S_par": S_par, "fp_th": fp_th, "T0_4": T0_4, "chi": chi_reheat,
    }


def predict_sigma_finite_time(K_exp, SK, S_par, xi_sh, vw, tfin, R_star=480.0, zeta=10.0 / 7.0, t_on_mode="sh"):
    K_par = K_exp * SK * S_par
    U_par = math.sqrt(0.75 * K_par / max(1.0 - K_par, 0.1))
    R_cell = (3.0 / (4.0 * math.pi))**(1.0 / 3.0) * R_star
    t_on = R_cell / (xi_sh if t_on_mode == "sh" else vw)
    t_sh = R_star / max(U_par, 1e-6)
    t_eval = tfin - R_star
    dt_eff = max(t_eval - t_on, 0.0)
    x = dt_eff / t_sh
    if zeta > 0.0 and x > 1e-6:
        S_dec = (1.0 - (1.0 + x)**(1.0 - 2.0 * zeta)) / ((2.0 * zeta - 1.0) * x)
    else:
        S_dec = 1.0
    return (SK**2) * (S_par**2) * S_dec, S_dec, U_par


# ==============================================================================
# 4. CONSERVATIVE 1D SPHERICAL WIGNER-SEITZ & ISOLATED-BUBBLE PDE SOLVERS
# ==============================================================================

def _prim_1d(E, Z, a_val):
    r = np.clip(Z / np.maximum(E, 1e-30), -0.999999, 0.999999)
    v = 3.0 * r / (2.0 + np.sqrt(4.0 - 3.0 * r * r))
    pr = np.maximum((E - Z * v) * (1.0 / 3.0), 1e-30)
    T4 = pr / a_val
    gamma = 1.0 / np.sqrt(np.maximum(1.0 - v * v, 1e-12))
    return v, pr, T4, gamma


def _run_ws_1d_single(sp):
    """True-1D preallocated in-place conservative Wigner-Seitz PDE stepper (B=1).
    Uses stacked state S=(4,N), unified (3,N+1) face+cell primitive inversion,
    single-diff MinMod/Laplacian, and Python float scalars for minimal overhead."""
    m = make_model(sp["da_mode"])
    a0, M2, mu_pot, lam, phi_b, DV0 = m["a0"], m["M2"], m["mu"], m["lam"], m["phi_b"], m["DV0"]
    inv_phib = 1.0 / phi_b
    neg_DV0 = -DV0
    neg6 = -6.0 * DV0 * inv_phib
    fmode = sp["friction_mode"]
    eta_val = sp["eta_val"]
    damp_sub = sp.get("damp_sub", 1)

    R_cell = (3.0 / (4.0 * math.pi))**(1.0 / 3.0) * sp["R_star"]
    N = int(round(R_cell / sp["dr"]))
    dr = R_cell / N
    dt = sp["dt"]
    n_steps = int(round(sp["t_end"] / dt))
    rec_every = max(25, int(round(sp["record_dt"] / dt)))

    r_faces = np.arange(N + 1) * dr
    r_c = 0.5 * (r_faces[:-1] + r_faces[1:])
    A = r_faces * r_faces
    V = (r_faces[1:]**3 - r_faces[:-1]**3) / 3.0
    V_tot = float(np.sum(V))
    A_hi = A[1:]; A_lo = A[:-1]
    inv_V = 1.0 / V; inv_Vdr = 1.0 / (V * dr); geom_p = (A_hi - A_lo) * inv_V
    inv_2dr = 0.5 / dr

    Tn = (DV0 / (3.0 * a0 * sp["alpha_n"]))**0.25
    S = np.zeros((4, N))
    S[0] = phi_b * np.exp(-0.5 * (r_c / sp.get("R_init", 12.0))**2)
    x0 = S[0] * inv_phib
    S[2] = 3.0 * (a0 - DV0 * x0 * x0 * (3.0 - 2.0 * x0)) * Tn**4

    def calc_Etot(phi_, pi_, E_):
        dphi = np.empty(N)
        dphi[1:-1] = (phi_[2:] - phi_[:-2]) * inv_2dr
        dphi[0] = (phi_[1] - phi_[0]) * inv_2dr
        dphi[-1] = (phi_[-1] - phi_[-2]) * inv_2dr
        V0p = 0.5 * M2 * phi_**2 - (1.0 / 3.0) * mu_pot * phi_**3 + 0.25 * lam * phi_**4 + DV0
        return float(np.sum(V * (E_ + V0p + 0.5 * pi_**2 + 0.5 * dphi**2)))

    Etot0 = calc_Etot(S[0], S[1], S[2])
    S1 = np.empty((4, N)); K = np.empty((4, N))
    U = np.empty((2, N + 4)); dU = np.empty((2, N + 3))
    s = np.empty((2, N + 2)); s2 = np.empty((2, N + 2))
    E3 = np.empty((3, N + 1)); Z3 = np.empty((3, N + 1))
    r3 = np.empty((3, N + 1)); v3 = np.empty((3, N + 1)); pr3 = np.empty((3, N + 1))
    smax = np.empty(N + 1); FE = np.empty(N + 1); FZ = np.empty(N + 1)
    ft1 = np.empty(N + 1); ft2 = np.empty(N + 1)
    phi_g = np.empty(N + 4); dp = np.empty(N + 1)
    t1 = np.empty(N); t3 = np.empty(N); t4 = np.empty(N); t5 = np.empty(N)
    av_buf = np.empty(N) if fmode != "const" else None
    p2_buf = np.empty(N) if fmode != "const" else None

    np_add = np.add; np_sub = np.subtract; np_mul = np.multiply; np_div = np.divide
    np_min = np.minimum; np_max = np.maximum; np_sqrt = np.sqrt; np_abs = np.abs
    np_clip = np.clip; np_neg = np.negative; np_exp = np.exp
    ONE_THIRD = 1.0 / 3.0

    def rhs_into(St, Kt):
        phi_ = St[0]; pi_ = St[1]; E_ = St[2]; Z_ = St[3]
        U[0, 2:-2] = E_; U[1, 2:-2] = Z_
        U[0, 1] = E_[0]; U[0, 0] = E_[1]; U[0, -2] = E_[-1]; U[0, -1] = E_[-2]
        U[1, 1] = -Z_[0]; U[1, 0] = -Z_[1]; U[1, -2] = -Z_[-1]; U[1, -1] = -Z_[-2]

        np_sub(U[:, 1:], U[:, :-1], out=dU)
        d1 = dU[:, :-1]; d2 = dU[:, 1:]
        np_min(d1, d2, out=s); np_max(0.0, s, out=s)
        np_max(d1, d2, out=s2); np_min(0.0, s2, out=s2)
        np_add(s, s2, out=s); np_mul(s, 0.5, out=s)
        np_add(U[0, 1:-2], s[0, :-1], out=E3[0]); np_sub(U[0, 2:-1], s[0, 1:], out=E3[1])
        np_add(U[1, 1:-2], s[1, :-1], out=Z3[0]); np_sub(U[1, 2:-1], s[1, 1:], out=Z3[1])
        E3[2, :-1] = E_; E3[2, -1] = E_[-1]
        Z3[2, :-1] = Z_; Z3[2, -1] = Z_[-1]

        np_max(E3, 1e-30, out=pr3)
        np_div(Z3, pr3, out=r3); np_clip(r3, -0.999999, 0.999999, out=r3)
        np_mul(r3, r3, out=v3); np_mul(v3, -3.0, out=v3); np_add(v3, 4.0, out=v3)
        np_sqrt(v3, out=v3); np_add(v3, 2.0, out=v3)
        np_div(3.0, v3, out=v3); np_mul(v3, r3, out=v3)
        np_mul(Z3, v3, out=pr3); np_sub(E3, pr3, out=pr3)
        np_mul(pr3, ONE_THIRD, out=pr3); np_max(pr3, 1e-30, out=pr3)

        np_abs(v3[0], out=ft1); np_abs(v3[1], out=ft2); np_max(ft1, ft2, out=smax)
        np_mul(smax, CS, out=ft1); np_add(ft1, 1.0, out=ft1)
        np_add(smax, CS, out=smax); np_div(smax, ft1, out=smax)

        np_sub(E3[1], E3[0], out=ft1); np_mul(ft1, smax, out=ft1)
        np_add(Z3[0], Z3[1], out=FE); np_sub(FE, ft1, out=FE); np_mul(FE, 0.5, out=FE)
        FE[0] = 0.0; FE[-1] = 0.0

        np_mul(Z3[0], v3[0], out=FZ); np_add(FZ, pr3[0], out=FZ)
        np_mul(Z3[1], v3[1], out=ft1); np_add(FZ, ft1, out=FZ); np_add(FZ, pr3[1], out=FZ)
        np_sub(Z3[1], Z3[0], out=ft1); np_mul(ft1, smax, out=ft1)
        np_sub(FZ, ft1, out=FZ); np_mul(FZ, 0.5, out=FZ)

        pr_c = pr3[2, :-1]
        o_pi = Kt[1]; o_E = Kt[2]; o_Z = Kt[3]
        np_mul(A_hi, FE[1:], out=o_E); np_mul(A_lo, FE[:-1], out=t3)
        np_sub(o_E, t3, out=o_E); np_mul(o_E, inv_V, out=o_E)
        np_mul(A_hi, FZ[1:], out=o_Z); np_mul(A_lo, FZ[:-1], out=t3)
        np_sub(o_Z, t3, out=o_Z); np_mul(o_Z, inv_V, out=o_Z)
        np_mul(geom_p, pr_c, out=t3); np_sub(o_Z, t3, out=o_Z)

        np_mul(phi_, inv_phib, out=t3)
        np_mul(t3, -2.0, out=t4); np_add(t4, 3.0, out=t4)
        np_mul(t3, t3, out=t5); np_mul(t5, t4, out=t5)
        np_mul(t5, neg_DV0, out=t5); np_add(t5, a0, out=t5)
        np_div(pr_c, t5, out=t1)
        np_sub(1.0, t3, out=t4); np_mul(t4, t3, out=t4)
        np_mul(t4, neg6, out=t4); np_mul(t1, t4, out=t1)

        phi_g[2:-2] = phi_; phi_g[1] = phi_[0]; phi_g[-2] = phi_[-1]
        np_sub(phi_g[2:-1], phi_g[1:-2], out=dp)
        np_mul(A_hi, dp[1:], out=t3); np_mul(A_lo, dp[:-1], out=t4)
        np_sub(t3, t4, out=t3); np_mul(t3, inv_Vdr, out=t3)
        np_add(dp[1:], dp[:-1], out=t4); np_mul(t4, inv_2dr, out=t4)

        Kt[0] = pi_
        np_mul(phi_, lam, out=o_pi); np_sub(o_pi, mu_pot, out=o_pi)
        np_mul(o_pi, phi_, out=o_pi); np_add(o_pi, M2, out=o_pi)
        np_mul(o_pi, phi_, out=o_pi); np_sub(t3, o_pi, out=o_pi); np_add(o_pi, t1, out=o_pi)
        np_mul(pi_, t1, out=t5); np_add(o_E, t5, out=o_E); np_neg(o_E, out=o_E)
        np_mul(t4, t1, out=t5); np_sub(t5, o_Z, out=o_Z)

    def damp_inplace(St, dts):
        phi_ = St[0]; pi_ = St[1]; E_ = St[2]; Z_ = St[3]
        phi_g[2:-2] = phi_; phi_g[1] = phi_[0]; phi_g[-2] = phi_[-1]
        np_sub(phi_g[3:-1], phi_g[1:-3], out=t4); np_mul(t4, inv_2dr, out=t4)
        if fmode == "const":
            neg_eta_dts = -eta_val * dts
            np_max(E_, 1e-30, out=t1)
            np_div(Z_, t1, out=t3); np_clip(t3, -0.999999, 0.999999, out=t3)
            np_mul(t3, t3, out=t1); np_mul(t1, -3.0, out=t1); np_add(t1, 4.0, out=t1)
            np_sqrt(t1, out=t1); np_add(t1, 2.0, out=t1)
            np_div(3.0, t1, out=t1); np_mul(t1, t3, out=t1)
            np_mul(t1, t1, out=t3); np_sub(1.0, t3, out=t3); np_max(t3, 1e-12, out=t3)
            np_sqrt(t3, out=t3); np_div(neg_eta_dts, t3, out=t3); np_exp(t3, out=t3)
            np_mul(t1, t4, out=t5); np_neg(t5, out=t5)
            np_sub(pi_, t5, out=t1); np_mul(t1, t3, out=t1); np_add(t1, t5, out=t1)
            np_mul(pi_, pi_, out=t3); np_mul(t1, t1, out=t5); np_sub(t3, t5, out=t3)
            np_mul(t3, 0.5, out=t3); np_add(E_, t3, out=E_); np_max(E_, 1e-30, out=E_)
            np_sub(t1, pi_, out=t1)
            np_mul(t4, t1, out=t3); np_add(Z_, t3, out=Z_); np_add(pi_, t1, out=pi_)
            return
        np_mul(phi_, inv_phib, out=t3)
        np_mul(t3, -2.0, out=t5); np_add(t5, 3.0, out=t5)
        np_mul(t3, t3, out=av_buf); np_mul(av_buf, t5, out=av_buf)
        np_mul(av_buf, neg_DV0, out=av_buf); np_add(av_buf, a0, out=av_buf)
        np_mul(phi_, phi_, out=p2_buf); np_mul(p2_buf, -eta_val * (dts / damp_sub), out=p2_buf)
        for _ in range(damp_sub):
            np_max(E_, 1e-30, out=t1)
            np_div(Z_, t1, out=t3); np_clip(t3, -0.999999, 0.999999, out=t3)
            np_mul(t3, t3, out=t1); np_mul(t1, -3.0, out=t1); np_add(t1, 4.0, out=t1)
            np_sqrt(t1, out=t1); np_add(t1, 2.0, out=t1)
            np_div(3.0, t1, out=t1); np_mul(t1, t3, out=t1)
            np_mul(Z_, t1, out=t3); np_sub(E_, t3, out=t3); np_mul(t3, ONE_THIRD, out=t3)
            np_max(t3, 1e-30, out=t3); np_div(t3, av_buf, out=t3)
            np_sqrt(t3, out=t3); np_sqrt(t3, out=t3); np_max(t3, 1e-4, out=t3)
            np_mul(t1, t1, out=t5); np_sub(1.0, t5, out=t5); np_max(t5, 1e-12, out=t5)
            np_sqrt(t5, out=t5); np_mul(t3, t5, out=t3)
            np_div(p2_buf, t3, out=t3); np_exp(t3, out=t3)
            np_mul(t1, t4, out=t5); np_neg(t5, out=t5)
            np_sub(pi_, t5, out=t1); np_mul(t1, t3, out=t1); np_add(t1, t5, out=t1)
            np_mul(pi_, pi_, out=t3); np_mul(t1, t1, out=t5); np_sub(t3, t5, out=t3)
            np_mul(t3, 0.5, out=t3); np_add(E_, t3, out=E_); np_max(E_, 1e-30, out=E_)
            np_sub(t1, pi_, out=t1)
            np_mul(t4, t1, out=t3); np_add(Z_, t3, out=Z_); np_add(pi_, t1, out=pi_)

    Umax = 0.0; Kmax_all = 0.0; Kmax_tr = 0.0; dEmax = 0.0
    t_all = 0.0; fb_all = 0.0; t_tr = 0.0; fb_tr = 0.0
    Tmin = 1e9; etamax = 0.0
    t_arr, Rw_arr, fb_arr, K_post = [], [], [], []
    in_half = False
    half_dt = 0.5 * dt
    for step in range(n_steps + 1):
        if step % rec_every == 0 or step == n_steps:
            if in_half:
                damp_inplace(S, half_dt); in_half = False
            phi_r, pi_r, E_r, Z_r = S[0], S[1], S[2], S[3]
            x = phi_r * inv_phib
            a_v = a0 - DV0 * x * x * (3.0 - 2.0 * x)
            v, pr, T4, gamma = _prim_1d(E_r, Z_r, a_v)
            T = np.maximum(T4**0.25, 1e-4)
            tm = float(np.min(T))
            if tm < Tmin: Tmin = tm
            if fmode == "const":
                if eta_val > etamax: etamax = eta_val
            else:
                em = float(np.max(eta_val * phi_r * phi_r / T))
                if em > etamax: etamax = em
            w = 4.0 * pr
            w_bar = float(np.sum(V * w) / V_tot)
            eK = float(np.sum(V * w * gamma * gamma * v * v) / V_tot)
            U_v = math.sqrt(eK / w_bar); K_v = eK / (Etot0 / V_tot)
            fb = float(np.sum(V[phi_r > 0.5 * phi_b]) / V_tot)
            t = step * dt
            if U_v > Umax: Umax = U_v
            if K_v > Kmax_all:
                Kmax_all = K_v; t_all = t; fb_all = fb
            if fb < 0.99 and K_v > Kmax_tr:
                Kmax_tr = K_v; t_tr = t; fb_tr = fb
            if fb > 0.999:
                K_post.append(K_v)
            dE = abs(calc_Etot(phi_r, pi_r, E_r) - Etot0) / Etot0
            if dE > dEmax: dEmax = dE
            idx = np.where((phi_r[:-1] - 0.5 * phi_b) * (phi_r[1:] - 0.5 * phi_b) <= 0.0)[0]
            if len(idx) > 0:
                Rw = r_c[idx[0]] + (0.5 * phi_b - phi_r[idx[0]]) / (phi_r[idx[0] + 1] - phi_r[idx[0]] + 1e-30) * dr
            else:
                Rw = R_cell if phi_r[-1] > 0.5 * phi_b else 0.0
            t_arr.append(t); Rw_arr.append(Rw); fb_arr.append(fb)
        if step == n_steps:
            break
        if not in_half:
            damp_inplace(S, half_dt); in_half = True
        else:
            damp_inplace(S, dt)
        rhs_into(S, K)
        np_mul(K, dt, out=S1); np_add(S1, S, out=S1); np_max(S1[2], 1e-30, out=S1[2])
        rhs_into(S1, K)
        np_mul(K, dt, out=K); np_add(S, S1, out=S); np_add(S, K, out=S); np_mul(S, 0.5, out=S)
        np_max(S[2], 1e-30, out=S[2])

    t_arr = np.array(t_arr); Rw_arr = np.array(Rw_arr); fb_arr = np.array(fb_arr)
    vw_arr = np.gradient(Rw_arr, t_arr)
    m_early = (Rw_arr > 40.0) & (Rw_arr < 0.35 * R_cell)
    vw_early = float(np.max(vw_arr[m_early])) if np.any(m_early) else np.nan
    m_lt = (fb_arr > 0.60) & (fb_arr < 0.92)
    vw_lt = float(np.mean(vw_arr[m_lt])) if np.any(m_lt) else np.nan
    K_post_mean = float(np.mean(K_post)) if K_post else np.nan
    t_post_span = (t_arr[-1] - t_arr[np.argmax(fb_arr > 0.999)]) if np.any(fb_arr > 0.999) else 0.0
    if t_post_span < 2.0 * R_cell / CS:
        K_post_mean = np.nan
    return {
        "Umax": Umax, "Kmax_all": Kmax_all, "t_all": t_all, "fb_all": fb_all,
        "Kmax_tr": Kmax_tr, "t_tr": t_tr, "fb_tr": fb_tr,
        "K_post": K_post_mean, "vw_early": vw_early, "vw_lt": vw_lt,
        "fb_end": float(fb_arr[-1]), "dE": dEmax, "Tmin": Tmin, "etamax": etamax,
    }


def run_ws_1d_pde_batch(specs):
    """Conservative 1D spherical Wigner-Seitz coupled field-fluid PDE solver.
    Uses true-1D fast path for B=1 and exact SIMD-batched (4,B,N) stepper for B>1
    when all runs share identical (N, const friction, dt, n_steps, rec_every)."""
    B = len(specs)
    if B == 1:
        return [_run_ws_1d_single(specs[0])]

    models = [make_model(sp["da_mode"]) for sp in specs]
    assert all(sp["friction_mode"] == "const" for sp in specs)
    Ns = [int(round((3.0 / (4.0 * math.pi))**(1.0 / 3.0) * sp["R_star"] / sp["dr"])) for sp in specs]
    N = Ns[0]
    dt = specs[0]["dt"]
    n_steps = int(round(specs[0]["t_end"] / dt))
    rec_every = max(25, int(round(specs[0]["record_dt"] / dt)))
    assert all(n == N and sp["dt"] == dt and int(round(sp["t_end"] / dt)) == n_steps for n, sp in zip(Ns, specs))

    a0 = np.array([[m["a0"]] for m in models], dtype=np.float64)
    M2 = np.array([[m["M2"]] for m in models], dtype=np.float64)
    mu_pot = np.array([[m["mu"]] for m in models], dtype=np.float64)
    lam = np.array([[m["lam"]] for m in models], dtype=np.float64)
    phi_b = np.array([[m["phi_b"]] for m in models], dtype=np.float64)
    inv_phib = 1.0 / phi_b
    DV0 = np.array([[m["DV0"]] for m in models], dtype=np.float64)
    neg_DV0 = -DV0
    neg6 = -6.0 * DV0 * inv_phib
    eta_val = np.array([[sp["eta_val"]] for sp in specs], dtype=np.float64)
    neg_eta_dt = -eta_val * dt
    neg_eta_hdt = -0.5 * eta_val * dt

    R_cells = np.empty(B); drs = np.empty(B)
    r_c = np.empty((B, N)); A_hi = np.empty((B, N)); A_lo = np.empty((B, N))
    V = np.empty((B, N)); V_tot = np.empty(B)
    inv_V = np.empty((B, N)); inv_Vdr = np.empty((B, N)); geom_p = np.empty((B, N))
    inv_2dr = np.empty((B, 1))
    S = np.zeros((4, B, N))

    for b, sp in enumerate(specs):
        R_cell = (3.0 / (4.0 * math.pi))**(1.0 / 3.0) * sp["R_star"]
        dr = R_cell / N
        R_cells[b] = R_cell; drs[b] = dr; inv_2dr[b, 0] = 0.5 / dr
        r_faces = np.arange(N + 1) * dr
        rc = 0.5 * (r_faces[:-1] + r_faces[1:])
        A = r_faces * r_faces
        Vb = (r_faces[1:]**3 - r_faces[:-1]**3) / 3.0
        r_c[b] = rc; A_hi[b] = A[1:]; A_lo[b] = A[:-1]
        V[b] = Vb; V_tot[b] = float(np.sum(Vb))
        inv_V[b] = 1.0 / Vb; inv_Vdr[b] = 1.0 / (Vb * dr); geom_p[b] = (A[1:] - A[:-1]) / Vb
        Tn = (DV0[b, 0] / (3.0 * a0[b, 0] * sp["alpha_n"]))**0.25
        S[0, b] = phi_b[b, 0] * np.exp(-0.5 * (rc / sp.get("R_init", 12.0))**2)
        x0 = S[0, b] * inv_phib[b, 0]
        S[2, b] = 3.0 * (a0[b, 0] - DV0[b, 0] * x0 * x0 * (3.0 - 2.0 * x0)) * Tn**4

    def calc_Etot_row(b, phi_r, pi_r, E_r):
        dphi_r = np.empty(N)
        i2d = inv_2dr[b, 0]
        dphi_r[1:-1] = (phi_r[2:] - phi_r[:-2]) * i2d
        dphi_r[0] = (phi_r[1] - phi_r[0]) * i2d
        dphi_r[-1] = (phi_r[-1] - phi_r[-2]) * i2d
        V0p = (0.5 * M2[b, 0] * phi_r**2 - (1.0 / 3.0) * mu_pot[b, 0] * phi_r**3
               + 0.25 * lam[b, 0] * phi_r**4 + DV0[b, 0])
        return float(np.sum(V[b] * (E_r + V0p + 0.5 * pi_r**2 + 0.5 * dphi_r**2)))

    Etot0 = np.array([calc_Etot_row(b, S[0, b], S[1, b], S[2, b]) for b in range(B)])
    S1 = np.empty((4, B, N)); K = np.empty((4, B, N))
    U = np.empty((2, B, N + 4)); dU = np.empty((2, B, N + 3))
    s = np.empty((2, B, N + 2)); s2 = np.empty((2, B, N + 2))
    E3 = np.empty((3, B, N + 1)); Z3 = np.empty((3, B, N + 1))
    r3 = np.empty((3, B, N + 1)); v3 = np.empty((3, B, N + 1)); pr3 = np.empty((3, B, N + 1))
    smax = np.empty((B, N + 1)); FE = np.empty((B, N + 1)); FZ = np.empty((B, N + 1))
    ft1 = np.empty((B, N + 1)); ft2 = np.empty((B, N + 1))
    phi_g = np.empty((B, N + 4)); dp = np.empty((B, N + 1))
    t1 = np.empty((B, N)); t3 = np.empty((B, N)); t4 = np.empty((B, N)); t5 = np.empty((B, N))

    np_add = np.add; np_sub = np.subtract; np_mul = np.multiply; np_div = np.divide
    np_min = np.minimum; np_max = np.maximum; np_sqrt = np.sqrt; np_abs = np.abs
    np_clip = np.clip; np_neg = np.negative; np_exp = np.exp
    ONE_THIRD = 1.0 / 3.0

    def rhs_into(St, Kt):
        phi_ = St[0]; pi_ = St[1]; E_ = St[2]; Z_ = St[3]
        U[0, :, 2:-2] = E_; U[1, :, 2:-2] = Z_
        U[0, :, 1] = E_[:, 0]; U[0, :, 0] = E_[:, 1]
        U[0, :, -2] = E_[:, -1]; U[0, :, -1] = E_[:, -2]
        np_neg(Z_[:, 0], out=U[1, :, 1]); np_neg(Z_[:, 1], out=U[1, :, 0])
        np_neg(Z_[:, -1], out=U[1, :, -2]); np_neg(Z_[:, -2], out=U[1, :, -1])

        np_sub(U[:, :, 1:], U[:, :, :-1], out=dU)
        d1 = dU[:, :, :-1]; d2 = dU[:, :, 1:]
        np_min(d1, d2, out=s); np_max(0.0, s, out=s)
        np_max(d1, d2, out=s2); np_min(0.0, s2, out=s2)
        np_add(s, s2, out=s); np_mul(s, 0.5, out=s)
        np_add(U[0, :, 1:-2], s[0, :, :-1], out=E3[0]); np_sub(U[0, :, 2:-1], s[0, :, 1:], out=E3[1])
        np_add(U[1, :, 1:-2], s[1, :, :-1], out=Z3[0]); np_sub(U[1, :, 2:-1], s[1, :, 1:], out=Z3[1])
        E3[2, :, :-1] = E_; E3[2, :, -1] = E_[:, -1]
        Z3[2, :, :-1] = Z_; Z3[2, :, -1] = Z_[:, -1]

        np_max(E3, 1e-30, out=pr3)
        np_div(Z3, pr3, out=r3); np_clip(r3, -0.999999, 0.999999, out=r3)
        np_mul(r3, r3, out=v3); np_mul(v3, -3.0, out=v3); np_add(v3, 4.0, out=v3)
        np_sqrt(v3, out=v3); np_add(v3, 2.0, out=v3)
        np_div(3.0, v3, out=v3); np_mul(v3, r3, out=v3)
        np_mul(Z3, v3, out=pr3); np_sub(E3, pr3, out=pr3)
        np_mul(pr3, ONE_THIRD, out=pr3); np_max(pr3, 1e-30, out=pr3)

        np_abs(v3[0], out=ft1); np_abs(v3[1], out=ft2); np_max(ft1, ft2, out=smax)
        np_mul(smax, CS, out=ft1); np_add(ft1, 1.0, out=ft1)
        np_add(smax, CS, out=smax); np_div(smax, ft1, out=smax)

        np_sub(E3[1], E3[0], out=ft1); np_mul(ft1, smax, out=ft1)
        np_add(Z3[0], Z3[1], out=FE); np_sub(FE, ft1, out=FE); np_mul(FE, 0.5, out=FE)
        FE[:, 0] = 0.0; FE[:, -1] = 0.0

        np_mul(Z3[0], v3[0], out=FZ); np_add(FZ, pr3[0], out=FZ)
        np_mul(Z3[1], v3[1], out=ft1); np_add(FZ, ft1, out=FZ); np_add(FZ, pr3[1], out=FZ)
        np_sub(Z3[1], Z3[0], out=ft1); np_mul(ft1, smax, out=ft1)
        np_sub(FZ, ft1, out=FZ); np_mul(FZ, 0.5, out=FZ)

        pr_c = pr3[2, :, :-1]
        o_pi = Kt[1]; o_E = Kt[2]; o_Z = Kt[3]
        np_mul(A_hi, FE[:, 1:], out=o_E); np_mul(A_lo, FE[:, :-1], out=t3)
        np_sub(o_E, t3, out=o_E); np_mul(o_E, inv_V, out=o_E)
        np_mul(A_hi, FZ[:, 1:], out=o_Z); np_mul(A_lo, FZ[:, :-1], out=t3)
        np_sub(o_Z, t3, out=o_Z); np_mul(o_Z, inv_V, out=o_Z)
        np_mul(geom_p, pr_c, out=t3); np_sub(o_Z, t3, out=o_Z)

        np_mul(phi_, inv_phib, out=t3)
        np_mul(t3, -2.0, out=t4); np_add(t4, 3.0, out=t4)
        np_mul(t3, t3, out=t5); np_mul(t5, t4, out=t5)
        np_mul(t5, neg_DV0, out=t5); np_add(t5, a0, out=t5)
        np_div(pr_c, t5, out=t1)
        np_sub(1.0, t3, out=t4); np_mul(t4, t3, out=t4)
        np_mul(t4, neg6, out=t4); np_mul(t1, t4, out=t1)

        phi_g[:, 2:-2] = phi_; phi_g[:, 1] = phi_[:, 0]; phi_g[:, -2] = phi_[:, -1]
        np_sub(phi_g[:, 2:-1], phi_g[:, 1:-2], out=dp)
        np_mul(A_hi, dp[:, 1:], out=t3); np_mul(A_lo, dp[:, :-1], out=t4)
        np_sub(t3, t4, out=t3); np_mul(t3, inv_Vdr, out=t3)
        np_add(dp[:, 1:], dp[:, :-1], out=t4); np_mul(t4, inv_2dr, out=t4)

        Kt[0] = pi_
        np_mul(phi_, lam, out=o_pi); np_sub(o_pi, mu_pot, out=o_pi)
        np_mul(o_pi, phi_, out=o_pi); np_add(o_pi, M2, out=o_pi)
        np_mul(o_pi, phi_, out=o_pi); np_sub(t3, o_pi, out=o_pi); np_add(o_pi, t1, out=o_pi)
        np_mul(pi_, t1, out=t5); np_add(o_E, t5, out=o_E); np_neg(o_E, out=o_E)
        np_mul(t4, t1, out=t5); np_sub(t5, o_Z, out=o_Z)

    def damp_inplace(St, neg_eta_dts):
        phi_ = St[0]; pi_ = St[1]; E_ = St[2]; Z_ = St[3]
        phi_g[:, 2:-2] = phi_; phi_g[:, 1] = phi_[:, 0]; phi_g[:, -2] = phi_[:, -1]
        np_sub(phi_g[:, 3:-1], phi_g[:, 1:-3], out=t4); np_mul(t4, inv_2dr, out=t4)
        np_max(E_, 1e-30, out=t1)
        np_div(Z_, t1, out=t3); np_clip(t3, -0.999999, 0.999999, out=t3)
        np_mul(t3, t3, out=t1); np_mul(t1, -3.0, out=t1); np_add(t1, 4.0, out=t1)
        np_sqrt(t1, out=t1); np_add(t1, 2.0, out=t1)
        np_div(3.0, t1, out=t1); np_mul(t1, t3, out=t1)
        np_mul(t1, t1, out=t3); np_sub(1.0, t3, out=t3); np_max(t3, 1e-12, out=t3)
        np_sqrt(t3, out=t3); np_div(neg_eta_dts, t3, out=t3); np_exp(t3, out=t3)
        np_mul(t1, t4, out=t5); np_neg(t5, out=t5)
        np_sub(pi_, t5, out=t1); np_mul(t1, t3, out=t1); np_add(t1, t5, out=t1)
        np_mul(pi_, pi_, out=t3); np_mul(t1, t1, out=t5); np_sub(t3, t5, out=t3)
        np_mul(t3, 0.5, out=t3); np_add(E_, t3, out=E_); np_max(E_, 1e-30, out=E_)
        np_sub(t1, pi_, out=t1)
        np_mul(t4, t1, out=t3); np_add(Z_, t3, out=Z_); np_add(pi_, t1, out=pi_)

    Umax = np.zeros(B); Kmax_all = np.zeros(B); Kmax_tr = np.zeros(B); dEmax = np.zeros(B)
    t_all = np.zeros(B); fb_all = np.zeros(B); t_tr = np.zeros(B); fb_tr = np.zeros(B)
    Tmin = np.full(B, 1e9); etamax = eta_val[:, 0].copy()
    t_arrs = [[] for _ in range(B)]; Rw_arrs = [[] for _ in range(B)]
    fb_arrs = [[] for _ in range(B)]; K_posts = [[] for _ in range(B)]

    in_half = False
    for step in range(n_steps + 1):
        if step % rec_every == 0 or step == n_steps:
            if in_half:
                damp_inplace(S, neg_eta_hdt); in_half = False
            t = step * dt
            for b in range(B):
                phi_r, pi_r, E_r, Z_r = S[0, b], S[1, b], S[2, b], S[3, b]
                x = phi_r * inv_phib[b, 0]
                a_v = a0[b, 0] - DV0[b, 0] * x * x * (3.0 - 2.0 * x)
                v, pr, T4, gamma = _prim_1d(E_r, Z_r, a_v)
                T = np.maximum(T4**0.25, 1e-4)
                tm = float(np.min(T))
                if tm < Tmin[b]: Tmin[b] = tm
                w = 4.0 * pr; Vb = V[b]; Vtb = V_tot[b]
                w_bar = float(np.sum(Vb * w) / Vtb)
                eK = float(np.sum(Vb * w * gamma * gamma * v * v) / Vtb)
                U_v = math.sqrt(eK / w_bar); K_v = eK / (Etot0[b] / Vtb)
                phb = phi_b[b, 0]
                fb = float(np.sum(Vb[phi_r > 0.5 * phb]) / Vtb)
                if U_v > Umax[b]: Umax[b] = U_v
                if K_v > Kmax_all[b]:
                    Kmax_all[b] = K_v; t_all[b] = t; fb_all[b] = fb
                if fb < 0.99 and K_v > Kmax_tr[b]:
                    Kmax_tr[b] = K_v; t_tr[b] = t; fb_tr[b] = fb
                if fb > 0.999:
                    K_posts[b].append(K_v)
                dE = abs(calc_Etot_row(b, phi_r, pi_r, E_r) - Etot0[b]) / Etot0[b]
                if dE > dEmax[b]: dEmax[b] = dE
                idx = np.where((phi_r[:-1] - 0.5 * phb) * (phi_r[1:] - 0.5 * phb) <= 0.0)[0]
                if len(idx) > 0:
                    Rw = r_c[b, idx[0]] + (0.5 * phb - phi_r[idx[0]]) / (phi_r[idx[0] + 1] - phi_r[idx[0]] + 1e-30) * drs[b]
                else:
                    Rw = R_cells[b] if phi_r[-1] > 0.5 * phb else 0.0
                t_arrs[b].append(t); Rw_arrs[b].append(Rw); fb_arrs[b].append(fb)
        if step == n_steps:
            break
        if not in_half:
            damp_inplace(S, neg_eta_hdt); in_half = True
        else:
            damp_inplace(S, neg_eta_dt)
        rhs_into(S, K)
        np_mul(K, dt, out=S1); np_add(S1, S, out=S1); np_max(S1[2], 1e-30, out=S1[2])
        rhs_into(S1, K)
        np_mul(K, dt, out=K); np_add(S, S1, out=S); np_add(S, K, out=S); np_mul(S, 0.5, out=S)
        np_max(S[2], 1e-30, out=S[2])

    results = []
    for b in range(B):
        t_arr = np.array(t_arrs[b]); Rw_arr = np.array(Rw_arrs[b]); fb_arr = np.array(fb_arrs[b])
        vw_arr = np.gradient(Rw_arr, t_arr)
        m_early = (Rw_arr > 40.0) & (Rw_arr < 0.35 * R_cells[b])
        vw_early = float(np.max(vw_arr[m_early])) if np.any(m_early) else np.nan
        m_lt = (fb_arr > 0.60) & (fb_arr < 0.92)
        vw_lt = float(np.mean(vw_arr[m_lt])) if np.any(m_lt) else np.nan
        K_post_mean = float(np.mean(K_posts[b])) if K_posts[b] else np.nan
        t_post_span = (t_arr[-1] - t_arr[np.argmax(fb_arr > 0.999)]) if np.any(fb_arr > 0.999) else 0.0
        if t_post_span < 2.0 * R_cells[b] / CS:
            K_post_mean = np.nan
        results.append({
            "Umax": float(Umax[b]), "Kmax_all": float(Kmax_all[b]), "t_all": float(t_all[b]), "fb_all": float(fb_all[b]),
            "Kmax_tr": float(Kmax_tr[b]), "t_tr": float(t_tr[b]), "fb_tr": float(fb_tr[b]),
            "K_post": K_post_mean, "vw_early": vw_early, "vw_lt": vw_lt,
            "fb_end": float(fb_arr[-1]), "dE": float(dEmax[b]), "Tmin": float(Tmin[b]), "etamax": float(etamax[b]),
        })
    return results


def run_ws_1d_pde(alpha_n, eta_val, R_star, da_mode="cutting", friction_mode="const",
                  dr=1.0, dt=0.14, t_end=4800.0, R_init=12.0, damp_sub=1, record_dt=7.0):
    """Single-run wrapper around the conservative batched 1D Wigner-Seitz PDE solver."""
    return run_ws_1d_pde_batch([{
        "alpha_n": alpha_n, "eta_val": eta_val, "R_star": R_star, "da_mode": da_mode,
        "friction_mode": friction_mode, "dr": dr, "dt": dt, "t_end": t_end,
        "R_init": R_init, "damp_sub": damp_sub, "record_dt": record_dt,
    }])[0]


def run_isolated_1d_bubble(job):
    """Measure K_b(R_b)/K_exp(inf) and v_w(R_b) for an isolated expanding 1D spherical bubble."""
    label, vw, al, da_mode, dr, dt, R_max = job
    m = make_model(da_mode)
    h = solve_deflag_d(vw, al, dim=3, model=m)
    eta = solve_wall_eta_gen(h["v_plus"], h["v_minus"], h["w_plus"], h["w_minus"], m, "const")
    a0, M2, mu_pot, lam, phi_b, DV0 = m["a0"], m["M2"], m["mu"], m["lam"], m["phi_b"], m["DV0"]
    inv_phib = 1.0 / phi_b
    neg6_DV0_inv_phib = -6.0 * DV0 * inv_phib
    N = int(round(R_max / dr)); dr = R_max / N
    r_faces = np.arange(N + 1) * dr; r_c = 0.5 * (r_faces[:-1] + r_faces[1:])
    A = r_faces**2; V = (r_faces[1:]**3 - r_faces[:-1]**3) / 3.0
    geom_p = (A[1:] - A[:-1]) / V
    inv_2dr = 0.5 / dr; inv_V = 1.0 / V; inv_Vdr = 1.0 / (V * dr)
    A_hi = A[1:]; A_lo = A[:-1]
    Tn = (DV0 / (3.0 * a0 * al))**0.25
    e_init = 3.0 * a0 * Tn**4 + DV0
    phi = phi_b * np.exp(-0.5 * (r_c / 12.0)**2); pi = np.zeros(N)
    x0 = phi * inv_phib
    E = 3.0 * (a0 - DV0 * x0 * x0 * (3.0 - 2.0 * x0)) * Tn**4; Z = np.zeros(N)

    U = np.empty((2, N + 4)); d1 = np.empty((2, N + 2)); d2 = np.empty((2, N + 2))
    s = np.empty((2, N + 2)); s2 = np.empty((2, N + 2)); ULR = np.empty((2, 2, N + 1))
    rLR = np.empty((2, N + 1)); vLR = np.empty((2, N + 1)); prLR = np.empty((2, N + 1))
    smax = np.empty(N + 1); FE = np.empty(N + 1); FZ = np.empty(N + 1)
    ft1 = np.empty(N + 1); ft2 = np.empty(N + 1); phi_g = np.empty(N + 4)
    t1 = np.empty(N); t3 = np.empty(N); t4 = np.empty(N); t5 = np.empty(N)
    k1_phi = np.empty(N); k1_pi = np.empty(N); k1_E = np.empty(N); k1_Z = np.empty(N)
    phi1 = np.empty(N); pi1 = np.empty(N); E1 = np.empty(N); Z1 = np.empty(N)

    np_add = np.add; np_sub = np.subtract; np_mul = np.multiply; np_div = np.divide
    np_min = np.minimum; np_max = np.maximum; np_sqrt = np.sqrt; np_abs = np.abs
    np_clip = np.clip; np_neg = np.negative; np_exp = np.exp
    ONE_THIRD = 1.0 / 3.0

    def rhs_into(phi_, pi_, E_, Z_, o_phi, o_pi, o_E, o_Z):
        U[0, 2:-2] = E_; U[1, 2:-2] = Z_
        U[0, 1] = E_[0]; U[0, 0] = E_[1]; U[1, 1] = -Z_[0]; U[1, 0] = -Z_[1]
        U[0, -2] = E_[-1]; U[0, -1] = E_[-1]; U[1, -2] = Z_[-1]; U[1, -1] = Z_[-1]
        np_sub(U[:, 1:-1], U[:, :-2], out=d1); np_sub(U[:, 2:], U[:, 1:-1], out=d2)
        np_min(d1, d2, out=s); np_max(0.0, s, out=s)
        np_max(d1, d2, out=s2); np_min(0.0, s2, out=s2)
        np_add(s, s2, out=s); np_mul(s, 0.5, out=s)
        np_add(U[:, 1:-2], s[:, :-1], out=ULR[0]); np_sub(U[:, 2:-1], s[:, 1:], out=ULR[1])

        ELR = ULR[:, 0]; ZLR = ULR[:, 1]
        np_max(ELR, 1e-30, out=prLR)
        np_div(ZLR, prLR, out=rLR); np_clip(rLR, -0.999999, 0.999999, out=rLR)
        np_mul(rLR, rLR, out=vLR); np_mul(vLR, -3.0, out=vLR); np_add(vLR, 4.0, out=vLR)
        np_sqrt(vLR, out=vLR); np_add(vLR, 2.0, out=vLR)
        np_div(3.0, vLR, out=vLR); np_mul(vLR, rLR, out=vLR)
        np_mul(ZLR, vLR, out=prLR); np_sub(ELR, prLR, out=prLR)
        np_mul(prLR, ONE_THIRD, out=prLR); np_max(prLR, 1e-30, out=prLR)

        np_abs(vLR[0], out=ft1); np_abs(vLR[1], out=ft2); np_max(ft1, ft2, out=smax)
        np_mul(smax, CS, out=ft1); np_add(ft1, 1.0, out=ft1)
        np_add(smax, CS, out=smax); np_div(smax, ft1, out=smax)

        np_sub(ELR[1], ELR[0], out=ft1); np_mul(ft1, smax, out=ft1)
        np_add(ZLR[0], ZLR[1], out=FE); np_sub(FE, ft1, out=FE); np_mul(FE, 0.5, out=FE)
        FE[0] = 0.0
        np_mul(ZLR[0], vLR[0], out=FZ); np_add(FZ, prLR[0], out=FZ)
        np_mul(ZLR[1], vLR[1], out=ft1); np_add(FZ, ft1, out=FZ); np_add(FZ, prLR[1], out=FZ)
        np_sub(ZLR[1], ZLR[0], out=ft1); np_mul(ft1, smax, out=ft1)
        np_sub(FZ, ft1, out=FZ); np_mul(FZ, 0.5, out=FZ)

        np_max(E_, 1e-30, out=t1)
        np_div(Z_, t1, out=t3); np_clip(t3, -0.999999, 0.999999, out=t3)
        np_mul(t3, t3, out=t4); np_mul(t4, -3.0, out=t4); np_add(t4, 4.0, out=t4)
        np_sqrt(t4, out=t4); np_add(t4, 2.0, out=t4)
        np_div(3.0, t4, out=t4); np_mul(t4, t3, out=t4)
        np_mul(Z_, t4, out=t1); np_sub(E_, t1, out=t1)
        np_mul(t1, ONE_THIRD, out=t1); np_max(t1, 1e-30, out=t1)

        np_mul(A_hi, FE[1:], out=o_E); np_mul(A_lo, FE[:-1], out=t3)
        np_sub(o_E, t3, out=o_E); np_mul(o_E, inv_V, out=o_E)
        np_mul(A_hi, FZ[1:], out=o_Z); np_mul(A_lo, FZ[:-1], out=t3)
        np_sub(o_Z, t3, out=o_Z); np_mul(o_Z, inv_V, out=o_Z)
        np_mul(geom_p, t1, out=t3); np_sub(o_Z, t3, out=o_Z)

        np_mul(phi_, inv_phib, out=t3)
        np_mul(t3, -2.0, out=t4); np_add(t4, 3.0, out=t4)
        np_mul(t3, t3, out=t5); np_mul(t5, t4, out=t5)
        np_mul(t5, -DV0, out=t5); np_add(t5, a0, out=t5)
        np_div(t1, t5, out=t1)
        np_sub(1.0, t3, out=t4); np_mul(t4, t3, out=t4)
        np_mul(t4, neg6_DV0_inv_phib, out=t4); np_mul(t1, t4, out=t1)

        phi_g[2:-2] = phi_; phi_g[1] = phi_[0]; phi_g[0] = phi_[1]
        phi_g[-2] = phi_[-1]; phi_g[-1] = phi_[-1]
        np_sub(phi_g[3:-1], phi_, out=t3); np_mul(t3, A_hi, out=t3)
        np_sub(phi_, phi_g[1:-3], out=t4); np_mul(t4, A_lo, out=t4)
        np_sub(t3, t4, out=t3); np_mul(t3, inv_Vdr, out=t3)
        np_sub(phi_g[3:-1], phi_g[1:-3], out=t4); np_mul(t4, inv_2dr, out=t4)

        o_phi[:] = pi_
        np_mul(phi_, lam, out=o_pi); np_sub(o_pi, mu_pot, out=o_pi)
        np_mul(o_pi, phi_, out=o_pi); np_add(o_pi, M2, out=o_pi)
        np_mul(o_pi, phi_, out=o_pi); np_sub(t3, o_pi, out=o_pi); np_add(o_pi, t1, out=o_pi)
        np_mul(pi_, t1, out=t5); np_add(o_E, t5, out=o_E); np_neg(o_E, out=o_E)
        np_mul(t4, t1, out=t5); np_sub(t5, o_Z, out=o_Z)

    def damp_inplace(phi_, pi_, E_, Z_, dts):
        phi_g[2:-2] = phi_; phi_g[1] = phi_[0]; phi_g[-2] = phi_[-1]
        np_sub(phi_g[3:-1], phi_g[1:-3], out=t4); np_mul(t4, inv_2dr, out=t4)
        np_max(E_, 1e-30, out=t1)
        np_div(Z_, t1, out=t3); np_clip(t3, -0.999999, 0.999999, out=t3)
        np_mul(t3, t3, out=t1); np_mul(t1, -3.0, out=t1); np_add(t1, 4.0, out=t1)
        np_sqrt(t1, out=t1); np_add(t1, 2.0, out=t1)
        np_div(3.0, t1, out=t1); np_mul(t1, t3, out=t1)
        np_mul(t1, t1, out=t3); np_sub(1.0, t3, out=t3); np_max(t3, 1e-12, out=t3)
        np_sqrt(t3, out=t3); np_div(-eta * dts, t3, out=t3); np_exp(t3, out=t3)
        np_mul(t1, t4, out=t5); np_neg(t5, out=t5)
        np_sub(pi_, t5, out=t1); np_mul(t1, t3, out=t1); np_add(t1, t5, out=t1)
        np_mul(pi_, pi_, out=t3); np_mul(t1, t1, out=t5); np_sub(t3, t5, out=t3)
        np_mul(t3, 0.5, out=t3); np_add(E_, t3, out=E_); np_max(E_, 1e-30, out=E_)
        np_sub(t1, pi_, out=t1)
        np_mul(t4, t1, out=t3); np_add(Z_, t3, out=Z_); np_add(pi_, t1, out=pi_)

    t_max = 0.90 * R_max / h["xi_sh"]
    n_steps = int(round(t_max / dt))
    rec_every = max(50, int(round(20.0 / dt)))
    targets = (105.0, 160.0, 240.0)
    out = {}
    prev_Rw, prev_t = 12.0, 0.0
    in_half = False
    for step in range(n_steps + 1):
        if step % rec_every == 0 or step == n_steps:
            if in_half:
                damp_inplace(phi, pi, E, Z, 0.5 * dt); in_half = False
            idx = np.where((phi[:-1] - 0.5 * phi_b) * (phi[1:] - 0.5 * phi_b) <= 0.0)[0]
            Rw = r_c[idx[0]] + (0.5 * phi_b - phi[idx[0]]) / (phi[idx[0] + 1] - phi[idx[0]] + 1e-30) * dr if len(idx) > 0 else 0.0
            t = step * dt
            vwi = (Rw - prev_Rw) / (t - prev_t) if t > prev_t else 0.0
            x = phi * inv_phib
            v, pr, T4, gamma = _prim_1d(E, Z, a0 - DV0 * x * x * (3.0 - 2.0 * x))
            EK_tot = float(np.sum(V * 4.0 * pr * gamma**2 * v**2))
            Kb = EK_tot / (e_init * (Rw**3 / 3.0)) if Rw > 1.0 else 0.0
            for rt in targets:
                if rt not in out and Rw >= rt:
                    out[rt] = (Rw, vwi, Kb / h["K_exp"])
            prev_Rw, prev_t = Rw, t
            if len(out) == len(targets):
                break
        if step == n_steps:
            break
        if not in_half:
            damp_inplace(phi, pi, E, Z, 0.5 * dt); in_half = True
        else:
            damp_inplace(phi, pi, E, Z, dt)
        rhs_into(phi, pi, E, Z, k1_phi, k1_pi, k1_E, k1_Z)
        np_mul(k1_phi, dt, out=phi1); np_add(phi1, phi, out=phi1)
        np_mul(k1_pi, dt, out=pi1); np_add(pi1, pi, out=pi1)
        np_mul(k1_E, dt, out=E1); np_add(E1, E, out=E1); np_max(E1, 1e-30, out=E1)
        np_mul(k1_Z, dt, out=Z1); np_add(Z1, Z, out=Z1)
        rhs_into(phi1, pi1, E1, Z1, k1_phi, k1_pi, k1_E, k1_Z)
        np_mul(k1_phi, dt, out=t1); np_add(phi, phi1, out=phi); np_add(phi, t1, out=phi); np_mul(phi, 0.5, out=phi)
        np_mul(k1_pi, dt, out=t1); np_add(pi, pi1, out=pi); np_add(pi, t1, out=pi); np_mul(pi, 0.5, out=pi)
        np_mul(k1_E, dt, out=t1); np_add(E, E1, out=E); np_add(E, t1, out=E); np_mul(E, 0.5, out=E); np_max(E, 1e-30, out=E)
        np_mul(k1_Z, dt, out=t1); np_add(Z, Z1, out=Z); np_add(Z, t1, out=Z); np_mul(Z, 0.5, out=Z)
    return {"label": label, "vw": vw, "al": al, "da_mode": da_mode, "lw": m["lw_Tc"], "K_exp": h["K_exp"], "pts": out}


def _run_ws_batch_job(batch):
    """Run a batch of 1D WS jobs sharing identical cell count N and friction mode."""
    meta = []
    specs = []
    for idx, job in batch:
        label, vw, al, R_star, da_mode, fmode, dr, dt, t_end, dsub, U3D_ref = job
        m = make_model(da_mode)
        h = solve_deflag_d(vw, al, dim=3, model=m)
        eta = solve_wall_eta_gen(h["v_plus"], h["v_minus"], h["w_plus"], h["w_minus"], m, fmode)
        xid, d = solve_droplet_d(al, eta, dim=3, model=m, friction_mode=fmode)
        q3 = (vw / h["xi_sh"])**3
        eta_r, _, _, _ = rh_collision_retention(h["v_wall"])
        kd_kv = d["kappa_d_inst"] / h["kappa_v"] if d is not None else 1.0
        SK_an = (q3 + (1.0 - q3) * kd_kv) * eta_r
        rec_dt = max(7.0, t_end / 650.0)
        specs.append({
            "alpha_n": al, "eta_val": eta, "R_star": R_star, "da_mode": da_mode,
            "friction_mode": fmode, "dr": dr, "dt": dt, "t_end": t_end,
            "damp_sub": dsub, "record_dt": rec_dt,
        })
        meta.append((idx, label, vw, al, R_star, da_mode, fmode, dr, dt, m["lw_Tc"], eta, xid, U3D_ref, h["K_exp"], SK_an))
    res_list = run_ws_1d_pde_batch(specs)
    out = []
    for (idx, label, vw, al, R_star, da_mode, fmode, dr, dt, lw, eta, xid, U3D_ref, Ke, SK_an), res in zip(meta, res_list):
        out.append((idx, {
            "label": label, "vw": vw, "al": al, "R_star": R_star, "da_mode": da_mode,
            "fmode": fmode, "dr": dr, "dt": dt, "lw": lw, "eta": eta,
            "xid": xid, "vw_early": res["vw_early"], "vw_lt": res["vw_lt"],
            "Umax": res["Umax"], "U3D": U3D_ref,
            "Kall_Ke": res["Kmax_all"] / Ke, "t_all_R": res["t_all"] / R_star, "fb_all": res["fb_all"],
            "Ktr_Ke": res["Kmax_tr"] / Ke, "t_tr_R": res["t_tr"] / R_star, "fb_tr": res["fb_tr"],
            "Kpost_Ke": res["K_post"] / Ke, "SK_an": SK_an,
            "fb_end": res["fb_end"], "dE": res["dE"], "Tmin": res["Tmin"], "etamax": res["etamax"],
        }))
    return out


# ==============================================================================
# 5. CONSERVATIVE 2D PERIODIC MULTI-BUBBLE RELATIVISTIC PDE SOLVER
# ==============================================================================

def _prim_2d(E, Zx, Zy, a_val):
    Z2 = Zx * Zx + Zy * Zy
    E_c = np.maximum(E, 1e-30)
    r2 = np.minimum(Z2 / (E_c * E_c), 0.999998000001)
    invZ = 3.0 / (E_c * (2.0 + np.sqrt(4.0 - 3.0 * r2)))
    vx = Zx * invZ; vy = Zy * invZ
    pr = np.maximum((E - Z2 * invZ) * (1.0 / 3.0), 1e-30)
    T4 = pr / a_val
    gamma = 1.0 / np.sqrt(np.maximum(1.0 - Z2 * invZ * invZ, 1e-12))
    return vx, vy, pr, T4, gamma


def _helmholtz_2d(vx, vy):
    Nx, Ny = vx.shape
    kx = np.fft.fftfreq(Nx) * 2.0 * math.pi
    ky = np.fft.fftfreq(Ny) * 2.0 * math.pi
    KX, KY = np.meshgrid(kx, ky, indexing="ij")
    K2 = KX * KX + KY * KY
    invK2 = np.where(K2 > 0.0, 1.0 / np.maximum(K2, 1e-30), 0.0)
    vxh = np.fft.fft2(vx); vyh = np.fft.fft2(vy)
    kdotv = KX * vxh + KY * vyh
    vx_p = KX * kdotv * invK2; vy_p = KY * kdotv * invK2
    norm = 1.0 / (Nx * Ny)**2
    v2_par = float(np.sum(np.abs(vx_p)**2 + np.abs(vy_p)**2) * norm)
    v2_perp = float(np.sum(np.abs(vxh - vx_p)**2 + np.abs(vyh - vy_p)**2) * norm)
    return v2_par, v2_perp


def run_2d_multibubble(alpha_n, eta_val, N=96, dx=2.5, dt=0.35, t_end=2000.0,
                       Nb=4, seed=42, nucl_mode="simultaneous", beta_nucl=0.012,
                       R_init=9.5, record_every=30):
    """Conservative 2D periodic multi-bubble relativistic field-fluid PDE solver
    using preallocated in-place buffers and exact Z^2-based primitive inversion."""
    p = make_model("cutting")
    a0, M2, mu_pot, lam, phi_b, DV0 = p["a0"], p["M2"], p["mu"], p["lam"], p["phi_b"], p["DV0"]
    inv_phib = 1.0 / phi_b
    neg6_DV0_inv_phib = -6.0 * DV0 * inv_phib
    inv_dx = 1.0 / dx; inv_dx2 = 1.0 / (dx * dx); inv_2dx = 0.5 / dx
    L = N * dx
    Tn = (DV0 / (3.0 * a0 * alpha_n))**0.25

    def V0(phi): return 0.5 * M2 * phi**2 - (1.0 / 3.0) * mu_pot * phi**3 + 0.25 * lam * phi**4 + DV0
    def a_phi(phi): x = phi * inv_phib; return a0 - DV0 * x * x * (3.0 - 2.0 * x)

    rng = np.random.default_rng(seed)
    X, Y = np.meshgrid(np.arange(N) * dx, np.arange(N) * dx, indexing="ij")
    centers = []
    min_sep = 0.45 * L / math.sqrt(Nb)
    for _ in range(10000):
        if len(centers) >= Nb:
            break
        cx, cy = rng.uniform(0.0, L), rng.uniform(0.0, L)
        if all((min(abs(cx - ox), L - abs(cx - ox))**2 + min(abs(cy - oy), L - abs(cy - oy))**2) >= min_sep**2
               for ox, oy in centers):
            centers.append((cx, cy))

    if nucl_mode == "simultaneous":
        t_nucls = np.zeros(len(centers))
    else:
        u = rng.uniform(0.05, 1.0, size=len(centers))
        t_nucls = np.log(u) / beta_nucl
        t_nucls -= np.min(t_nucls)

    phi = np.zeros((N, N)); pi = np.zeros((N, N))
    E = np.full((N, N), 3.0 * a0 * Tn**4)
    Zx = np.zeros((N, N)); Zy = np.zeros((N, N))
    nucleated = np.zeros(len(centers), dtype=bool)

    pp = np.empty((N + 2, N + 2))

    def local_field_E(ph):
        pp[1:-1, 1:-1] = ph
        pp[0, 1:-1] = ph[-1]; pp[-1, 1:-1] = ph[0]
        pp[1:-1, 0] = ph[:, -1]; pp[1:-1, -1] = ph[:, 0]
        dpx_ = (pp[2:, 1:-1] - pp[:-2, 1:-1]) * inv_2dx
        dpy_ = (pp[1:-1, 2:] - pp[1:-1, :-2]) * inv_2dx
        return V0(ph) + 0.5 * (dpx_ * dpx_ + dpy_ * dpy_)

    def nucleate_at(cx, cy, conserve_E=False):
        nonlocal phi, E
        ddx = np.minimum(np.abs(X - cx), L - np.abs(X - cx))
        ddy = np.minimum(np.abs(Y - cy), L - np.abs(Y - cy))
        ix, iy = int(cx / dx) % N, int(cy / dx) % N
        if phi[ix, iy] < 0.2 * phi_b:
            old_Ef = local_field_E(phi) if conserve_E else None
            phi = np.maximum(phi, phi_b * np.exp(-0.5 * (ddx * ddx + ddy * ddy) / (R_init**2)))
            if conserve_E:
                E = np.maximum(E - (local_field_E(phi) - old_Ef), 1e-30)

    for k, (cx, cy) in enumerate(centers):
        if t_nucls[k] <= 0.0:
            nucleate_at(cx, cy, conserve_E=False)
            nucleated[k] = True
    E = 3.0 * a_phi(phi) * Tn**4
    Etot0 = float(np.mean(E + 0.5 * pi * pi + local_field_E(phi)))

    # Preallocated scratch buffers for zero-allocation stepping
    U = np.empty((3, N + 4, N + 4))
    d1x = np.empty((3, N + 2, N)); d2x = np.empty((3, N + 2, N))
    sx = np.empty((3, N + 2, N)); t2x = np.empty((3, N + 2, N))
    ULRx = np.empty((2, 3, N + 1, N))
    Z2x = np.empty((2, N + 1, N)); E_cx = np.empty((2, N + 1, N))
    iZx = np.empty((2, N + 1, N)); vxLR = np.empty((2, N + 1, N)); prLRx = np.empty((2, N + 1, N))
    smaxx = np.empty((N + 1, N)); FEx = np.empty((N + 1, N)); FZxx = np.empty((N + 1, N)); FZyx = np.empty((N + 1, N))
    tx1 = np.empty((N + 1, N)); tx2 = np.empty((N + 1, N))

    d1y = np.empty((3, N, N + 2)); d2y = np.empty((3, N, N + 2))
    sy = np.empty((3, N, N + 2)); t2y = np.empty((3, N, N + 2))
    ULRy = np.empty((2, 3, N, N + 1))
    Z2y = np.empty((2, N, N + 1)); E_cy = np.empty((2, N, N + 1))
    iZy = np.empty((2, N, N + 1)); vyLR = np.empty((2, N, N + 1)); prLRy = np.empty((2, N, N + 1))
    smaxy = np.empty((N, N + 1)); FEy = np.empty((N, N + 1)); FZyy = np.empty((N, N + 1)); FZxy = np.empty((N, N + 1))
    ty1 = np.empty((N, N + 1)); ty2 = np.empty((N, N + 1))

    tmp1 = np.empty((N, N)); tmp2 = np.empty((N, N)); tmp3 = np.empty((N, N)); tmp4 = np.empty((N, N))
    dpx = np.empty((N, N)); dpy = np.empty((N, N)); lap = np.empty((N, N))
    divE = np.empty((N, N)); divZx = np.empty((N, N)); divZy = np.empty((N, N))
    k1_phi = np.empty((N, N)); k1_pi = np.empty((N, N)); k1_E = np.empty((N, N)); k1_Zx = np.empty((N, N)); k1_Zy = np.empty((N, N))
    phi1 = np.empty((N, N)); pi1 = np.empty((N, N)); E1 = np.empty((N, N)); Zx1 = np.empty((N, N)); Zy1 = np.empty((N, N))

    np_add = np.add; np_sub = np.subtract; np_mul = np.multiply; np_div = np.divide
    np_min = np.minimum; np_max = np.maximum; np_sqrt = np.sqrt; np_abs = np.abs
    np_neg = np.negative; np_exp = np.exp
    ONE_THIRD = 1.0 / 3.0

    def rhs_into(phi_, pi_, E_, Zx_, Zy_, o_phi, o_pi, o_E, o_Zx, o_Zy):
        U[0, 2:-2, 2:-2] = E_; U[1, 2:-2, 2:-2] = Zx_; U[2, 2:-2, 2:-2] = Zy_
        U[:, :2, 2:-2] = U[:, -4:-2, 2:-2]; U[:, -2:, 2:-2] = U[:, 2:4, 2:-2]
        U[:, 2:-2, :2] = U[:, 2:-2, -4:-2]; U[:, 2:-2, -2:] = U[:, 2:-2, 2:4]

        # X-fluxes
        Ux = U[:, :, 2:-2]
        np_sub(Ux[:, 1:-1, :], Ux[:, :-2, :], out=d1x)
        np_sub(Ux[:, 2:, :], Ux[:, 1:-1, :], out=d2x)
        np_min(d1x, d2x, out=sx); np_max(0.0, sx, out=sx)
        np_max(d1x, d2x, out=t2x); np_min(0.0, t2x, out=t2x)
        np_add(sx, t2x, out=sx); np_mul(sx, 0.5, out=sx)
        np_add(Ux[:, 1:-2, :], sx[:, :-1, :], out=ULRx[0])
        np_sub(Ux[:, 2:-1, :], sx[:, 1:, :], out=ULRx[1])

        ELR = ULRx[:, 0]; ZxLR = ULRx[:, 1]; ZyLR = ULRx[:, 2]
        np_mul(ZxLR, ZxLR, out=Z2x); np_mul(ZyLR, ZyLR, out=E_cx); np_add(Z2x, E_cx, out=Z2x)
        np_max(ELR, 1e-30, out=E_cx)
        np_div(Z2x, E_cx, out=iZx); np_div(iZx, E_cx, out=iZx)
        np_min(iZx, 0.999998000001, out=iZx)
        np_mul(iZx, -3.0, out=iZx); np_add(iZx, 4.0, out=iZx)
        np_sqrt(iZx, out=iZx); np_add(iZx, 2.0, out=iZx); np_mul(iZx, E_cx, out=iZx)
        np_div(3.0, iZx, out=iZx)
        np_mul(ZxLR, iZx, out=vxLR)
        np_mul(Z2x, iZx, out=prLRx); np_sub(ELR, prLRx, out=prLRx)
        np_mul(prLRx, ONE_THIRD, out=prLRx); np_max(prLRx, 1e-30, out=prLRx)

        np_abs(vxLR[0], out=tx1); np_abs(vxLR[1], out=tx2); np_max(tx1, tx2, out=smaxx)
        np_mul(smaxx, CS, out=tx1); np_add(tx1, 1.0, out=tx1)
        np_add(smaxx, CS, out=smaxx); np_div(smaxx, tx1, out=smaxx)

        np_sub(ELR[1], ELR[0], out=tx1); np_mul(tx1, smaxx, out=tx1)
        np_add(ZxLR[0], ZxLR[1], out=FEx); np_sub(FEx, tx1, out=FEx); np_mul(FEx, 0.5, out=FEx)

        np_mul(ZxLR[0], vxLR[0], out=FZxx); np_add(FZxx, prLRx[0], out=FZxx)
        np_mul(ZxLR[1], vxLR[1], out=tx1); np_add(FZxx, tx1, out=FZxx); np_add(FZxx, prLRx[1], out=FZxx)
        np_sub(ZxLR[1], ZxLR[0], out=tx1); np_mul(tx1, smaxx, out=tx1)
        np_sub(FZxx, tx1, out=FZxx); np_mul(FZxx, 0.5, out=FZxx)

        np_mul(ZyLR[0], vxLR[0], out=FZyx)
        np_mul(ZyLR[1], vxLR[1], out=tx1); np_add(FZyx, tx1, out=FZyx)
        np_sub(ZyLR[1], ZyLR[0], out=tx1); np_mul(tx1, smaxx, out=tx1)
        np_sub(FZyx, tx1, out=FZyx); np_mul(FZyx, 0.5, out=FZyx)

        np_sub(FEx[1:], FEx[:-1], out=divE); np_mul(divE, inv_dx, out=divE)
        np_sub(FZxx[1:], FZxx[:-1], out=divZx); np_mul(divZx, inv_dx, out=divZx)
        np_sub(FZyx[1:], FZyx[:-1], out=divZy); np_mul(divZy, inv_dx, out=divZy)

        # Y-fluxes
        Uy = U[:, 2:-2, :]
        np_sub(Uy[:, :, 1:-1], Uy[:, :, :-2], out=d1y)
        np_sub(Uy[:, :, 2:], Uy[:, :, 1:-1], out=d2y)
        np_min(d1y, d2y, out=sy); np_max(0.0, sy, out=sy)
        np_max(d1y, d2y, out=t2y); np_min(0.0, t2y, out=t2y)
        np_add(sy, t2y, out=sy); np_mul(sy, 0.5, out=sy)
        np_add(Uy[:, :, 1:-2], sy[:, :, :-1], out=ULRy[0])
        np_sub(Uy[:, :, 2:-1], sy[:, :, 1:], out=ULRy[1])

        ELR = ULRy[:, 0]; ZxLR = ULRy[:, 1]; ZyLR = ULRy[:, 2]
        np_mul(ZxLR, ZxLR, out=Z2y); np_mul(ZyLR, ZyLR, out=E_cy); np_add(Z2y, E_cy, out=Z2y)
        np_max(ELR, 1e-30, out=E_cy)
        np_div(Z2y, E_cy, out=iZy); np_div(iZy, E_cy, out=iZy)
        np_min(iZy, 0.999998000001, out=iZy)
        np_mul(iZy, -3.0, out=iZy); np_add(iZy, 4.0, out=iZy)
        np_sqrt(iZy, out=iZy); np_add(iZy, 2.0, out=iZy); np_mul(iZy, E_cy, out=iZy)
        np_div(3.0, iZy, out=iZy)
        np_mul(ZyLR, iZy, out=vyLR)
        np_mul(Z2y, iZy, out=prLRy); np_sub(ELR, prLRy, out=prLRy)
        np_mul(prLRy, ONE_THIRD, out=prLRy); np_max(prLRy, 1e-30, out=prLRy)

        np_abs(vyLR[0], out=ty1); np_abs(vyLR[1], out=ty2); np_max(ty1, ty2, out=smaxy)
        np_mul(smaxy, CS, out=ty1); np_add(ty1, 1.0, out=ty1)
        np_add(smaxy, CS, out=smaxy); np_div(smaxy, ty1, out=smaxy)

        np_sub(ELR[1], ELR[0], out=ty1); np_mul(ty1, smaxy, out=ty1)
        np_add(ZyLR[0], ZyLR[1], out=FEy); np_sub(FEy, ty1, out=FEy); np_mul(FEy, 0.5, out=FEy)

        np_mul(ZyLR[0], vyLR[0], out=FZyy); np_add(FZyy, prLRy[0], out=FZyy)
        np_mul(ZyLR[1], vyLR[1], out=ty1); np_add(FZyy, ty1, out=FZyy); np_add(FZyy, prLRy[1], out=FZyy)
        np_sub(ZyLR[1], ZyLR[0], out=ty1); np_mul(ty1, smaxy, out=ty1)
        np_sub(FZyy, ty1, out=FZyy); np_mul(FZyy, 0.5, out=FZyy)

        np_mul(ZxLR[0], vyLR[0], out=FZxy)
        np_mul(ZxLR[1], vyLR[1], out=ty1); np_add(FZxy, ty1, out=FZxy)
        np_sub(ZxLR[1], ZxLR[0], out=ty1); np_mul(ty1, smaxy, out=ty1)
        np_sub(FZxy, ty1, out=FZxy); np_mul(FZxy, 0.5, out=FZxy)

        np_sub(FEy[:, 1:], FEy[:, :-1], out=tmp1); np_mul(tmp1, inv_dx, out=tmp1); np_add(divE, tmp1, out=divE)
        np_sub(FZxy[:, 1:], FZxy[:, :-1], out=tmp1); np_mul(tmp1, inv_dx, out=tmp1); np_add(divZx, tmp1, out=divZx)
        np_sub(FZyy[:, 1:], FZyy[:, :-1], out=tmp1); np_mul(tmp1, inv_dx, out=tmp1); np_add(divZy, tmp1, out=divZy)

        # Scalar + coupling
        pp[1:-1, 1:-1] = phi_
        pp[0, 1:-1] = phi_[-1]; pp[-1, 1:-1] = phi_[0]
        pp[1:-1, 0] = phi_[:, -1]; pp[1:-1, -1] = phi_[:, 0]
        np_add(pp[2:, 1:-1], pp[:-2, 1:-1], out=lap)
        np_add(lap, pp[1:-1, 2:], out=lap); np_add(lap, pp[1:-1, :-2], out=lap)
        np_mul(phi_, -4.0, out=tmp1); np_add(lap, tmp1, out=lap); np_mul(lap, inv_dx2, out=lap)
        np_sub(pp[2:, 1:-1], pp[:-2, 1:-1], out=dpx); np_mul(dpx, inv_2dx, out=dpx)
        np_sub(pp[1:-1, 2:], pp[1:-1, :-2], out=dpy); np_mul(dpy, inv_2dx, out=dpy)

        np_mul(Zx_, Zx_, out=tmp1); np_mul(Zy_, Zy_, out=tmp2); np_add(tmp1, tmp2, out=tmp1)
        np_max(E_, 1e-30, out=tmp2)
        np_div(tmp1, tmp2, out=tmp3); np_div(tmp3, tmp2, out=tmp3)
        np_min(tmp3, 0.999998000001, out=tmp3)
        np_mul(tmp3, -3.0, out=tmp3); np_add(tmp3, 4.0, out=tmp3)
        np_sqrt(tmp3, out=tmp3); np_add(tmp3, 2.0, out=tmp3); np_mul(tmp3, tmp2, out=tmp3)
        np_div(3.0, tmp3, out=tmp3)
        np_mul(tmp1, tmp3, out=tmp1)
        np_sub(E_, tmp1, out=tmp1); np_mul(tmp1, ONE_THIRD, out=tmp1); np_max(tmp1, 1e-30, out=tmp1)

        np_mul(phi_, inv_phib, out=tmp2)
        np_mul(tmp2, -2.0, out=tmp4); np_add(tmp4, 3.0, out=tmp4)
        np_mul(tmp2, tmp2, out=tmp3); np_mul(tmp3, tmp4, out=tmp3)
        np_mul(tmp3, -DV0, out=tmp3); np_add(tmp3, a0, out=tmp3)
        np_div(tmp1, tmp3, out=tmp1)
        np_sub(1.0, tmp2, out=tmp4); np_mul(tmp4, tmp2, out=tmp4)
        np_mul(tmp4, neg6_DV0_inv_phib, out=tmp4)
        np_mul(tmp1, tmp4, out=tmp1)  # C

        o_phi[:] = pi_
        np_mul(phi_, lam, out=o_pi); np_sub(o_pi, mu_pot, out=o_pi)
        np_mul(o_pi, phi_, out=o_pi); np_add(o_pi, M2, out=o_pi)
        np_mul(o_pi, phi_, out=o_pi); np_sub(lap, o_pi, out=o_pi); np_add(o_pi, tmp1, out=o_pi)
        np_mul(pi_, tmp1, out=o_E); np_add(o_E, divE, out=o_E); np_neg(o_E, out=o_E)
        np_mul(dpx, tmp1, out=o_Zx); np_sub(o_Zx, divZx, out=o_Zx)
        np_mul(dpy, tmp1, out=o_Zy); np_sub(o_Zy, divZy, out=o_Zy)

    def damp_inplace(phi_, pi_, E_, Zx_, Zy_, dts):
        np_mul(Zx_, Zx_, out=tmp1); np_mul(Zy_, Zy_, out=tmp2); np_add(tmp1, tmp2, out=tmp1)
        np_max(E_, 1e-30, out=tmp2)
        np_div(tmp1, tmp2, out=tmp3); np_div(tmp3, tmp2, out=tmp3)
        np_min(tmp3, 0.999998000001, out=tmp3)
        np_mul(tmp3, -3.0, out=tmp3); np_add(tmp3, 4.0, out=tmp3)
        np_sqrt(tmp3, out=tmp3); np_add(tmp3, 2.0, out=tmp3); np_mul(tmp3, tmp2, out=tmp3)
        np_div(3.0, tmp3, out=tmp3)  # invZ
        np_mul(tmp1, tmp3, out=tmp1); np_mul(tmp1, tmp3, out=tmp1)
        np_sub(1.0, tmp1, out=tmp1); np_max(tmp1, 1e-12, out=tmp1)
        np_sqrt(tmp1, out=tmp1); np_div(-eta_val * dts, tmp1, out=tmp1)
        np_exp(tmp1, out=tmp1)
        pp[1:-1, 1:-1] = phi_
        pp[0, 1:-1] = phi_[-1]; pp[-1, 1:-1] = phi_[0]
        pp[1:-1, 0] = phi_[:, -1]; pp[1:-1, -1] = phi_[:, 0]
        np_sub(pp[2:, 1:-1], pp[:-2, 1:-1], out=dpx); np_mul(dpx, inv_2dx, out=dpx)
        np_sub(pp[1:-1, 2:], pp[1:-1, :-2], out=dpy); np_mul(dpy, inv_2dx, out=dpy)
        np_mul(Zx_, dpx, out=tmp2); np_mul(Zy_, dpy, out=tmp4); np_add(tmp2, tmp4, out=tmp2)
        np_neg(tmp2, out=tmp2); np_mul(tmp2, tmp3, out=tmp2)
        np_sub(pi_, tmp2, out=tmp3); np_mul(tmp3, tmp1, out=tmp3); np_add(tmp3, tmp2, out=tmp3)
        np_mul(pi_, pi_, out=tmp1); np_mul(tmp3, tmp3, out=tmp4)
        np_sub(tmp1, tmp4, out=tmp1); np_mul(tmp1, 0.5, out=tmp1)
        np_add(E_, tmp1, out=E_); np_max(E_, 1e-30, out=E_)
        np_sub(tmp3, pi_, out=tmp3)
        np_mul(dpx, tmp3, out=tmp4); np_add(Zx_, tmp4, out=Zx_)
        np_mul(dpy, tmp3, out=tmp4); np_add(Zy_, tmp4, out=Zy_)
        np_add(pi_, tmp3, out=pi_)

    n_steps = int(round(t_end / dt))
    hist = {k: [] for k in ("t", "fb", "Ubf", "Upar", "Uperp", "v2_par", "v2_perp", "vw_phi", "K", "Etot")}
    in_half = False
    for step in range(n_steps + 1):
        t = step * dt
        if nucl_mode == "exponential":
            for k, (cx, cy) in enumerate(centers):
                if (not nucleated[k]) and t >= t_nucls[k]:
                    if in_half:
                        damp_inplace(phi, pi, E, Zx, Zy, 0.5 * dt)
                        in_half = False
                    nucleate_at(cx, cy, conserve_E=True)
                    nucleated[k] = True
        if step % record_every == 0 or step == n_steps:
            if in_half:
                damp_inplace(phi, pi, E, Zx, Zy, 0.5 * dt)
                in_half = False
            a_val = a_phi(phi)
            vx, vy, pr, T4, gamma = _prim_2d(E, Zx, Zy, a_val)
            w = 4.0 * pr; w_bar = float(np.mean(w))
            eK = float(np.mean(w * gamma * gamma * (vx * vx + vy * vy)))
            Ubf = math.sqrt(eK / w_bar); K = eK / Etot0
            fac = np.sqrt(w / w_bar) * gamma
            U2p, U2r = _helmholtz_2d(fac * vx, fac * vy)
            v2p, v2r = _helmholtz_2d(vx, vy)
            fb = float(np.mean(phi > 0.5 * phi_b))
            pp[1:-1, 1:-1] = phi
            pp[0, 1:-1] = phi[-1]; pp[-1, 1:-1] = phi[0]
            pp[1:-1, 0] = phi[:, -1]; pp[1:-1, -1] = phi[:, 0]
            np_sub(pp[2:, 1:-1], pp[:-2, 1:-1], out=dpx); np_mul(dpx, inv_2dx, out=dpx)
            np_sub(pp[1:-1, 2:], pp[1:-1, :-2], out=dpy); np_mul(dpy, inv_2dx, out=dpy)
            vw_phi = math.sqrt(float(np.mean(pi * pi)) / max(float(np.mean(dpx * dpx + dpy * dpy)), 1e-30))
            hist["t"].append(t); hist["fb"].append(fb); hist["Ubf"].append(Ubf)
            hist["Upar"].append(math.sqrt(U2p)); hist["Uperp"].append(math.sqrt(U2r))
            hist["v2_par"].append(v2p); hist["v2_perp"].append(v2r)
            hist["vw_phi"].append(vw_phi); hist["K"].append(K)
            hist["Etot"].append(float(np.mean(E + 0.5 * pi * pi + local_field_E(phi))))
        if step == n_steps:
            break
        if not in_half:
            damp_inplace(phi, pi, E, Zx, Zy, 0.5 * dt)
            in_half = True
        else:
            damp_inplace(phi, pi, E, Zx, Zy, dt)
        rhs_into(phi, pi, E, Zx, Zy, k1_phi, k1_pi, k1_E, k1_Zx, k1_Zy)
        np_mul(k1_phi, dt, out=phi1); np_add(phi1, phi, out=phi1)
        np_mul(k1_pi, dt, out=pi1); np_add(pi1, pi, out=pi1)
        np_mul(k1_E, dt, out=E1); np_add(E1, E, out=E1); np_max(E1, 1e-30, out=E1)
        np_mul(k1_Zx, dt, out=Zx1); np_add(Zx1, Zx, out=Zx1)
        np_mul(k1_Zy, dt, out=Zy1); np_add(Zy1, Zy, out=Zy1)
        rhs_into(phi1, pi1, E1, Zx1, Zy1, k1_phi, k1_pi, k1_E, k1_Zx, k1_Zy)
        np_mul(k1_phi, dt, out=tmp1); np_add(phi, phi1, out=phi); np_add(phi, tmp1, out=phi); np_mul(phi, 0.5, out=phi)
        np_mul(k1_pi, dt, out=tmp1); np_add(pi, pi1, out=pi); np_add(pi, tmp1, out=pi); np_mul(pi, 0.5, out=pi)
        np_mul(k1_E, dt, out=tmp1); np_add(E, E1, out=E); np_add(E, tmp1, out=E); np_mul(E, 0.5, out=E); np_max(E, 1e-30, out=E)
        np_mul(k1_Zx, dt, out=tmp1); np_add(Zx, Zx1, out=Zx); np_add(Zx, tmp1, out=Zx); np_mul(Zx, 0.5, out=Zx)
        np_mul(k1_Zy, dt, out=tmp1); np_add(Zy, Zy1, out=Zy); np_add(Zy, tmp1, out=Zy); np_mul(Zy, 0.5, out=Zy)

    for k in hist:
        hist[k] = np.array(hist[k])
    hist["dE_rel"] = float(np.max(np.abs(hist["Etot"] - Etot0)) / Etot0)
    return hist


def _find_vw_2d_for_eta(alpha_n, eta_target, vw_guess):
    m = make_model("cutting")

    def f(vw):
        try:
            h = solve_deflag_d(vw, alpha_n, dim=2, model=m)
            return solve_wall_eta_gen(h["v_plus"], h["v_minus"], h["w_plus"], h["w_minus"], m, "const") - eta_target
        except Exception:
            return np.nan

    lo = max(0.10, vw_guess - 0.08)
    hi = min(0.57, vw_guess + 0.08)
    while np.isnan(f(lo)) or f(lo) < 0.0:
        lo += 0.005
    while np.isnan(f(hi)) or f(hi) > 0.0:
        hi -= 0.005
    return brentq(f, lo, hi, xtol=1e-4)


def _run_2d_job(job):
    label, vw_guess, al, eta, N, dx, dt, tend, seed, nmode = job
    h_sim = run_2d_multibubble(al, eta, N=N, dx=dx, dt=dt, t_end=tend, Nb=4, seed=seed, nucl_mode=nmode)
    fp_sim = float(np.max(h_sim["v2_perp"]) / np.max(h_sim["v2_par"] + h_sim["v2_perp"]))
    m_lt = (h_sim["fb"] > 0.70) & (h_sim["fb"] < 0.95)
    vw_lt = float(np.mean(h_sim["vw_phi"][m_lt])) if np.any(m_lt) else np.nan
    K_sim = float(np.max(h_sim["K"]))
    U_sim = float(np.max(h_sim["Ubf"]))
    m = make_model("cutting")
    vw2 = _find_vw_2d_for_eta(al, eta, vw_guess)
    h2 = solve_deflag_d(vw2, al, dim=2, model=m)
    xid2, d2 = solve_droplet_d(al, eta, dim=2, model=m, friction_mode="const")
    q2 = (vw2 / h2["xi_sh"])**2
    kd_kv2 = d2["kappa_d_inst"] / h2["kappa_v"] if d2 is not None else 1.0
    eta_r2, _, _, _ = rh_collision_retention(h2["v_wall"])
    SK2 = (q2 + (1.0 - q2) * kd_kv2) * eta_r2
    A_w2 = (h2["r"] - 1.0) / (h2["r"] + 1.0)
    R_perp2 = 0.25 * (1.0 - q2)**2 * A_w2**2 / max(SK2, 1e-6)
    fp2 = R_perp2 / (1.0 + R_perp2)
    return {
        "label": label, "N": N, "dx": dx, "seed": seed, "vw2": vw2, "xid2": xid2, "vw_lt": vw_lt,
        "K_exp2": h2["K_exp"], "K_sim": K_sim, "K_ratio": K_sim / h2["K_exp"],
        "SK2": SK2, "fp_sim": fp_sim, "fp2": fp2, "U_sim": U_sim,
        "fb_end": float(h_sim["fb"][-1]), "dE": h_sim["dE_rel"],
    }


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================

def _effective_cpus():
    """Return available CPU count, respecting Linux cgroup v2 cpu.max quota when set."""
    n = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().split()
        if len(parts) == 2 and parts[0] != "max":
            quota = max(1, int(round(int(parts[0]) / int(parts[1]))))
            n = min(n, quota)
    except OSError:
        pass
    return n


def main():
    t_start = time.time()
    n_workers = min(_effective_cpus(), 16)
    print(f"PC-006058 Verification Suite (workers={n_workers})")
    print("=" * 102)

    # --------------------------------------------------------------------------
    # PART 1: EXACT ANALYTICAL SUB-RESULTS (THEOREMS 1-3)
    # --------------------------------------------------------------------------
    print("\n[PART 1] PROVED ANALYTICAL SUB-RESULTS (THEOREMS 1-3)")
    print("-" * 102)

    # Theorem 3: Relativistic Rankine-Hugoniot head-on shell collision
    print("Theorem 3 — Relativistic Rankine-Hugoniot head-on radiation-shell collision eta_ret(v):")
    print(f"  {'v':>6} {'p2/p1':>8} {'|p2-p2_lab|':>12} {'S_out/S_in':>11} {'eta_ret':>9}")
    for v in (0.01, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.64):
        er, p2, p2_lab, Sr = rh_collision_retention(v)
        diff = abs(p2 - p2_lab)
        assert diff < 1e-12, f"Lab energy conservation mismatch: {diff}"
        assert Sr >= 1.0, f"Second law violated: S_ratio={Sr}"
        print(f"  {v:6.2f} {p2:8.4f} {diff:12.2e} {Sr:11.6f} {er:9.5f}")
    er_tiny, _, _, _ = rh_collision_retention(1e-4)
    slope_num = (1.0 - er_tiny) / 1e-4
    slope_exact = 2.0 * math.sqrt(3.0) / 9.0
    assert abs(slope_num - slope_exact) < 1e-3
    print(f"  Small-v slope check: (1-eta_ret)/v = {slope_num:.6f} vs exact 2*sqrt(3)/9 = {slope_exact:.6f} [PASS]")

    # Theorem 2: Palm-Slivnyak geometric shock-overlap distribution + Volterra shutoff
    mc = verify_palm_slivnyak_mc(vw=0.24, xi_sh=0.5778, n_samples=100000)
    assert abs(mc["f_unsh_sim"] - mc["q3_exact"]) < 0.005
    assert abs(mc["f_unsh_exp"] - mc["q3_exact"]) < 0.005
    assert abs(mc["E_Nsh_sim"] - mc["E_Nsh_exact"]) / mc["E_Nsh_exact"] < 0.02
    assert abs(mc["E_Nsh_exp"] - mc["E_Nsh_exact"]) / mc["E_Nsh_exact"] < 0.02
    C_volt, volt_norm = compute_volterra_constant()
    assert abs(volt_norm - 1.0) < 1e-3
    print("\nTheorem 2 — Palm-Slivnyak shock-overlap statistics (3D MC, N=100,000, vw=0.24, xi_sh=0.5778):")
    print(f"  Exact q_3 = (vw/xi_sh)^3 = {mc['q3_exact']:.5f} | MC sim = {mc['f_unsh_sim']:.5f} | MC exp = {mc['f_unsh_exp']:.5f} [PASS]")
    print(f"  Exact E[N_sh] = q_3^-1 - 1 = {mc['E_Nsh_exact']:.3f} | MC sim = {mc['E_Nsh_sim']:.3f} | MC exp = {mc['E_Nsh_exp']:.3f} [PASS]")
    print(f"  Thermal nucleation shutoff Volterra constant: C_Volterra = {C_volt:.6f}, "
          f"R*_eff/R*_0 = {C_volt**(-1.0/3.0):.5f} * (xi_sh/xi_w) [PASS]")

    # --------------------------------------------------------------------------
    # PART 2: HEURISTIC CLOSURE MODEL VS PUBLISHED 3D BENCHMARKS
    # --------------------------------------------------------------------------
    print("\n[PART 2] HEURISTIC CLOSURE MODEL BENCHMARKED AGAINST PUBLISHED 3D DATA")
    print("-" * 102)
    ex_pool = ProcessPoolExecutor(max_workers=n_workers)
    deflag_res = list(ex_pool.map(evaluate_deflag_point, CUTTING_2020_DEFLAG))

    eta_rel_errs = [abs(r["eta"] - r["row"][3]) / r["row"][3] for r in deflag_res]
    assert np.median(eta_rel_errs) < 0.015 and max(eta_rel_errs) < 0.15
    print(f"Theorem 1 — Autonomous 1st-order wall ODE vs Cutting (2020) Table I eta/Tc (all 23 runs): "
          f"median rel. diff = {100*np.median(eta_rel_errs):.2f}%, max = {100*max(eta_rel_errs):.2f}% [PASS]")

    chi_cut_34 = deflag_res[5]["chi"]
    Tn_cut_34 = deflag_res[5]["h"]["Tn"]
    T0_cut_34 = deflag_res[5]["T0_4"]**0.25
    assert abs(chi_cut_34 - 7.8803e-3) < 1e-5
    m_cut = make_model("cutting")
    m_smf = make_model("sm_fixed_lw")
    m_sm = make_model("sm_like")
    assert abs(m_smf["lw_Tc"] - m_cut["lw_Tc"]) < 1e-12
    assert abs(m_smf["da_a0"] / m_cut["da_a0"] - 10.0) < 1e-12
    chi_smf_05 = (m_smf["a0"] / (m_smf["a0"] - m_smf["DV0"])) * (1.0 + 0.05) * (m_smf["DV0"] / (3.0 * m_smf["a0"] * 0.05))
    chi_smf_34 = (m_smf["a0"] / (m_smf["a0"] - m_smf["DV0"])) * (1.0 + 0.34) * (m_smf["DV0"] / (3.0 * m_smf["a0"] * 0.34))
    print(f"  Reheating parameter chi = (T_0/T_c)^4: Cut(0.24,0.34) Tn/Tc={Tn_cut_34:.4f}, T0/Tc={T0_cut_34:.4f}, chi={chi_cut_34:.4e}; "
          f"SM-fixed-lw chi(a=0.05)={chi_smf_05:.3f}, chi(a=0.34)={chi_smf_34:.4f}")
    print(f"  Thin-wall thickness l_w(T_c) & da/a0: Cutting ({m_cut['da_a0']:.4e}, l_w={m_cut['lw_Tc']:.3f}), "
          f"SM-fixed-lw ({m_smf['da_a0']:.4e}, l_w={m_smf['lw_Tc']:.3f}), Bhusal SM-like ({m_sm['da_a0']:.4e}, l_w={m_sm['lw_Tc']:.3f}) [PASS]")

    print("\nComparison with Cutting, Vilhonen, Weir (2022) Table IV (vw=0.24, 1D droplets vs 3D multi-bubble):")
    print(f"  {'alpha':>5} | {'|xi_d| ODE':>10} {'1D sim':>7} {'3D sim':>7} | {'SK cl.':>7} {'K_3D/K_ref':>10} {'K_1D/K_ref':>10} | {'v_+/vw':>7} {'|xid|/vw':>8}")
    for i, (al_t4, vw1d, vw3d, k1d, k3d) in enumerate(CUTTING_2022_TABLE4):
        r = deflag_res[i]
        assert abs(r["row"][1] - al_t4) < 1e-6
        assert abs(r["xid"] - vw1d) / vw1d < 0.12
        print(f"  {al_t4:5.3f} | {r['xid']:10.4f} {vw1d:7.3f} {vw3d:7.3f} | {r['SK']:7.3f} {k3d:10.2f} {k1d:10.2f} | "
              f"{r['h']['v_plus']/0.24:7.3f} {r['xid']/0.24:8.3f}")

    print("\nAll 23 Cutting, Hindmarsh, Weir (2020) Table I Deflagrations (heuristic closure, zero fitted params):")
    print(f"  {'vw':>4} {'al':>6} | {'q3':>5} {'eta_r':>5} {'xid':>6} {'SK':>5} {'fp_cl':>5} {'fp_3D':>5} | "
          f"{'Sig3D':>8} {'Sig_z10/7':>9} {'Sig_z.86':>8} {'r(10/7)':>7}")
    errs_base, errs_u4, errs_z107, errs_z086, errs_alg, errs_nodec, errs_z107_tpc = [], [], [], [], [], [], []
    for r in deflag_res:
        vw, al, tfin, etaC, U3D, Uexp, vp2, vt2, Ogw, Ogwe = r["row"]
        Sig3D = Ogw / Ogwe
        U4_3D = (U3D / Uexp)**4
        fp_3D = vp2 / vt2
        Sig_107, _, _ = predict_sigma_finite_time(r["h"]["K_exp"], r["SK"], r["S_par"], r["h"]["xi_sh"], vw, tfin, zeta=10.0 / 7.0, t_on_mode="sh")
        Sig_107_pc, _, _ = predict_sigma_finite_time(r["h"]["K_exp"], r["SK"], r["S_par"], r["h"]["xi_sh"], vw, tfin, zeta=10.0 / 7.0, t_on_mode="vw")
        Sig_086, _, _ = predict_sigma_finite_time(r["h"]["K_exp"], r["SK"], r["S_par"], r["h"]["xi_sh"], vw, tfin, zeta=0.86, t_on_mode="sh")
        Sig_alg, _, _ = predict_sigma_finite_time(r["h"]["K_exp"], r["SK_alg"], r["S_par"], r["h"]["xi_sh"], vw, tfin, zeta=10.0 / 7.0, t_on_mode="sh")
        Sig_nodec = (r["SK"]**2) * (r["S_par"]**2)
        errs_base.append(math.log10(1.0 / Sig3D))
        errs_u4.append(math.log10(U4_3D / Sig3D))
        errs_z107.append(math.log10(Sig_107 / Sig3D))
        errs_z107_tpc.append(math.log10(Sig_107_pc / Sig3D))
        errs_z086.append(math.log10(Sig_086 / Sig3D))
        errs_alg.append(math.log10(Sig_alg / Sig3D))
        errs_nodec.append(math.log10(Sig_nodec / Sig3D))
        print(f"  {vw:4.2f} {al:6.4f} | {r['q3']:5.3f} {r['eta_r']:5.3f} {r['xid']:6.4f} {r['SK']:5.3f} "
              f"{r['fp_th']:5.3f} {fp_3D:5.3f} | {Sig3D:8.5f} {Sig_107:9.5f} {Sig_086:8.5f} {Sig_107/Sig3D:7.2f}")

    def _stats(arr):
        a = np.array(arr)
        rms = float(np.sqrt(np.mean(a**2)))
        return rms, 10.0**rms, float(10.0**np.median(a)), float(10.0**np.max(np.abs(a)))

    print("\nSummary across all 23 Cutting (2020) deflagrations (2.64 decades, 435x dynamic range):")
    for name, arr in [
        ("Isolated-bubble baseline (Sigma=1)", errs_base),
        ("Empirical 3D (U_max/U_exp)^4 [uses 3D input]", errs_u4),
        ("Closure SK^2 * S_par^2 (no decay)", errs_nodec),
        ("Closure full (t_on=R_cell/xi_sh, zeta=10/7)", errs_z107),
        ("Closure full (t_on=R_cell/vw,    zeta=10/7)", errs_z107_tpc),
        ("Closure full (t_on=R_cell/xi_sh, zeta=0.86)", errs_z086),
        ("Algebraic small-chi closure (zeta=10/7)", errs_alg),
    ]:
        rms, fac, med, mx = _stats(arr)
        print(f"  {name:48s}: RMS={rms:.3f} dex (x{fac:.2f}), med={med:.2f}, max=x{mx:.2f}")

    rms_107 = _stats(errs_z107)[0]
    rms_u4 = _stats(errs_u4)[0]
    assert rms_107 < 0.18 and rms_107 < rms_u4

    print("\nSensitivity of 23-run RMS to baroclinic closure factor c_3 (fiducial c_3 = 1/3):")
    for zeta_lbl, zeta_val, rms_cap in [("10/7", 10.0 / 7.0, 0.19), ("0.86", 0.86, 0.16)]:
        for c3_fac, c3_lbl in [(0.0, "0 (no vort)"), (0.5, "1/6 (-50%)"), (1.0, "1/3 (fid)"), (1.5, "1/2 (+50%)")]:
            c3_val = c3_fac / 3.0
            c_errs = []
            fp_ext = 0.0
            for r in deflag_res:
                vw, al, tfin, _, _, _, _, _, Ogw, Ogwe = r["row"]
                Rp = c3_val * (1.0 - r["q3"])**2 * r["A_w"]**2 / max(r["SK"], 1e-6)
                Sp = 1.0 / (1.0 + Rp)
                if abs(vw - 0.24) < 1e-6 and abs(al - 0.34) < 1e-6:
                    fp_ext = Rp * Sp
                Sig_p, _, _ = predict_sigma_finite_time(r["h"]["K_exp"], r["SK"], Sp, r["h"]["xi_sh"], vw, tfin, zeta=zeta_val, t_on_mode="sh")
                c_errs.append(math.log10(Sig_p / (Ogw / Ogwe)))
            rms_c, fac_c, med_c, mx_c = _stats(c_errs)
            if c3_fac in (0.5, 1.0, 1.5):
                assert rms_c < rms_cap
            print(f"  zeta={zeta_lbl:4s}, c_3={c3_lbl:11s}: RMS={rms_c:.3f} dex (x{fac_c:.2f}), med={med_c:.2f}, max=x{mx_c:.2f}, f_perp(0.24,0.34)={fp_ext:.3f}")

    print("\nControl check on all 17 Cutting (2020) detonations (q_3=1, no precursor shock/droplets):")
    det_om_chk, det_ratios = [], []
    for vw, al, tfin, etaC, Um, Ue, vp2, vt2, Og, Oge in CUTTING_2020_DETON:
        det_om_chk.append(Oge / (3.0 * 0.01 * (4.0 / 3.0)**2 * Ue**4))
        hd = solve_deton_3d(vw, al)
        er, _, _, _ = rh_collision_retention(hd["v_wall"])
        Sig_det, _, _ = predict_sigma_finite_time(hd["K_exp"], er, 1.0, vw, vw, tfin, zeta=10.0 / 7.0, t_on_mode="sh")
        det_ratios.append((vw, al, Og / Oge, Sig_det, er, vp2 / vt2))
    assert max(abs(x - 1.0) for x in det_om_chk) < 0.16
    print(f"  Cutting Eq.(12) check Omg_exp / [3*0.01*(4/3)^2*U_exp^4]: range [{min(det_om_chk):.3f}, {max(det_om_chk):.3f}] [PASS]")
    print(f"  vw=0.92 alpha=0.005 -> 0.67: Sig_3D = {det_ratios[6][2]:.3f} -> {det_ratios[-1][2]:.3f} (2.7x drop, max f_perp={max(x[5] for x in det_ratios):.4f}), "
          f"RH+decay Sig_cl = {det_ratios[6][3]:.3f} -> {det_ratios[-1][3]:.3f} (ratio at al=0.67: {det_ratios[-1][3]/det_ratios[-1][2]:.2f})")

    # Correia et al. (2025) 4096^3 benchmark (vw=0.44, alpha=0.50)
    r_cor = deflag_res[14]
    K_exp_c = r_cor["h"]["K_exp"]
    U_exp_c = math.sqrt(0.75 * K_exp_c / (1.0 - K_exp_c))
    K_par_c = K_exp_c * r_cor["SK"] * r_cor["S_par"]
    U_par_c = math.sqrt(0.75 * K_par_c / (1.0 - K_par_c))
    U_perp_c = U_par_c * math.sqrt(r_cor["fp_th"] / r_cor["S_par"])
    tsh_R_c = 1.0 / U_par_c
    Sig_inf_c = (K_par_c**2 / U_par_c) / (K_exp_c**2 / U_exp_c)
    F_gw0 = 3.57e-5 * (100.0 / 106.75)**(1.0 / 3.0)
    Om_tilde_inf = 0.017
    Gamma_init_det = (4.0 / 3.0) / (1.0 + 0.67)
    Gamma_init_def = (4.0 / 3.0) / (1.0 + 0.50)
    Om0_det_chk = F_gw0 * 3.0 * Om_tilde_inf * (Gamma_init_det * 0.35**2)**2 * (2920.0 / 1024.0)
    Om0_def_chk = F_gw0 * 3.0 * Om_tilde_inf * (Gamma_init_def * 0.21**2)**2 * (4958.0 / 1024.0)
    Om0_def_pred = F_gw0 * 3.0 * Om_tilde_inf * (Gamma_init_def * U_par_c**2)**2 * tsh_R_c
    assert abs(U_par_c - 0.21) / 0.21 < 0.08
    assert abs(U_perp_c - 0.09) / 0.09 < 0.12
    assert abs(Om0_def_pred - 1.3e-8) < 0.2e-8
    print("\nCorreia et al. (2025) 4096^3 Strong Deflagration Benchmark (vw=0.44, alpha=0.50, R*=1024):")
    print(f"  Closure U_par = {U_par_c:.4f} (pub: 0.21) | U_perp = {U_perp_c:.4f} (pub: 0.09) | f_perp = {r_cor['fp_th']:.3f} (Correia: 0.155, Cutting: 0.200)")
    print(f"  ODE |xi_d| = {r_cor['xid']:.4f} (pub: 0.068) | t_sh/R* = {tsh_R_c:.2f} (pub: 4958/1024 = 4.84) | SK = {r_cor['SK']:.3f} (Fig.8: ~0.31)")
    print(f"  Asymptotic shock-limited suppression: Sigma_inf = {Sig_inf_c:.4f} [approx (SK*S_par)^(3/2) = {(r_cor['SK']*r_cor['S_par'])**1.5:.4f}]")
    print(f"  Eq.(76) check: Deton={Om0_det_chk:.2e} (pub 4.8e-8), Deflag={Om0_def_chk:.2e} (pub 1.3e-8)")
    print(f"  Closure Omega_gw,0/(H_n R_*)^2 = {Om0_def_pred:.2e} vs pub (1.3 +/- 0.2)e-8 [WITHIN 1 SIGMA - PASS]")

    # --------------------------------------------------------------------------
    # PARTS 3 & 4: LAUNCH ALL 1D WS, 1D ISOLATED, AND 2D PDE JOBS IN ONE POOL
    # --------------------------------------------------------------------------
    # Tuple: (label, vw, al, R_star, da_mode, fmode, dr, dt, t_end, damp_sub, U3D_ref)
    ws_jobs = [
        # 3A: Grid-spacing & time-step convergence at (0.24, 0.34), R*=480 and R*=960
        ("G480 dr=1.00",     0.24, 0.34,  480.0, "cutting",     "const",  1.00, 0.140,  4800.0, 1, 0.066),
        ("G480 dr=0.50",     0.24, 0.34,  480.0, "cutting",     "const",  0.50, 0.070,  4800.0, 1, 0.066),
        ("G480 dr=0.25",     0.24, 0.34,  480.0, "cutting",     "const",  0.25, 0.035,  4800.0, 1, 0.066),
        ("G960 dr=1.50",     0.24, 0.34,  960.0, "cutting",     "const",  1.50, 0.200,  7600.0, 1, 0.066),
        ("G960 dr=1.00",     0.24, 0.34,  960.0, "cutting",     "const",  1.00, 0.140,  7600.0, 1, 0.066),
        ("G960 dr=0.50",     0.24, 0.34,  960.0, "cutting",     "const",  0.50, 0.070,  7600.0, 1, 0.066),
        # 3B: Cell-size (R*) convergence up to R*=1920 and R*=3840
        ("R1920 24/.34 d1",  0.24, 0.34, 1920.0, "cutting",     "const",  1.00, 0.140, 13600.0, 1, 0.066),
        ("R1920 24/.34 d.5", 0.24, 0.34, 1920.0, "cutting",     "const",  0.50, 0.100, 12800.0, 1, 0.066),
        ("R3840 24/.34 d1",  0.24, 0.34, 3840.0, "cutting",     "const",  1.00, 0.200, 23200.0, 1, 0.066),
        ("R480  24/.05 d.5", 0.24, 0.05,  480.0, "cutting",     "const",  0.50, 0.100,  2200.0, 1, 0.036),
        ("R1920 24/.05 d1",  0.24, 0.05, 1920.0, "cutting",     "const",  1.00, 0.200,  7000.0, 1, 0.036),
        ("R480  24/.16 d.5", 0.24, 0.16,  480.0, "cutting",     "const",  0.50, 0.100,  2600.0, 1, 0.074),
        ("R960  24/.16 d.5", 0.24, 0.16,  960.0, "cutting",     "const",  0.50, 0.100,  5000.0, 1, 0.074),
        ("R1920 24/.16 d1",  0.24, 0.16, 1920.0, "cutting",     "const",  1.00, 0.200,  9600.0, 1, 0.074),
        # 3C: Additional matched-R*=480 & R*=960 points at vw=0.44, 0.56 (dr=0.50)
        ("R480  44/.05 d.5", 0.44, 0.05,  480.0, "cutting",     "const",  0.50, 0.100,  1400.0, 1, 0.066),
        ("R480  44/.16 d.5", 0.44, 0.16,  480.0, "cutting",     "const",  0.50, 0.100,  1600.0, 1, 0.150),
        ("R480  44/.34 d.5", 0.44, 0.34,  480.0, "cutting",     "const",  0.50, 0.100,  2200.0, 1, 0.180),
        ("R480  44/.50 d.5", 0.44, 0.50,  480.0, "cutting",     "const",  0.50, 0.100,  2600.0, 1, 0.190),
        ("R960  44/.50 d.5", 0.44, 0.50,  960.0, "cutting",     "const",  0.50, 0.100,  4200.0, 1, 0.210),
        ("R480  56/.67 d.5", 0.56, 0.67,  480.0, "cutting",     "const",  0.50, 0.100,  2000.0, 1, 0.300),
        # 3D: Clean EOS (10x da/a0) at EQUAL R* & EQUAL l_w=5.22 (sm_fixed_lw) + Bhusal sm_like (l_w=2.87)
        ("SMf 480 24/.34",   0.24, 0.34,  480.0, "sm_fixed_lw", "const",  0.50, 0.070,  4800.0, 1, np.nan),
        ("SMf 960 24/.34",   0.24, 0.34,  960.0, "sm_fixed_lw", "const",  0.50, 0.070,  7600.0, 1, np.nan),
        ("SMf 1920 24/.34",  0.24, 0.34, 1920.0, "sm_fixed_lw", "const",  1.00, 0.140, 13600.0, 1, np.nan),
        ("SMf 480 44/.50",   0.44, 0.50,  480.0, "sm_fixed_lw", "const",  0.50, 0.100,  2600.0, 1, np.nan),
        ("SMf 960 44/.50",   0.44, 0.50,  960.0, "sm_fixed_lw", "const",  0.50, 0.100,  4200.0, 1, np.nan),
        ("SMf 480 24/.05",   0.24, 0.05,  480.0, "sm_fixed_lw", "const",  0.50, 0.100,  2200.0, 1, np.nan),
        ("SMf 1920 24/.05",  0.24, 0.05, 1920.0, "sm_fixed_lw", "const",  1.00, 0.200,  7000.0, 1, np.nan),
        ("SMb 480 d1.0",     0.24, 0.34,  480.0, "sm_like",     "const",  1.00, 0.140,  4800.0, 1, np.nan),
        ("SMb 480 d0.50",    0.24, 0.34,  480.0, "sm_like",     "const",  0.50, 0.070,  4800.0, 1, np.nan),
        # 3E: Field-dependent friction eta_loc = tilde_eta * phi^2 / T (grid & dt convergence)
        ("phi2 24/.16 d1",   0.24, 0.16,  480.0, "cutting",     "phi2_T", 1.00, 0.060,  2200.0, 2, np.nan),
        ("phi2 24/.16 d.5",  0.24, 0.16,  480.0, "cutting",     "phi2_T", 0.50, 0.035,  2200.0, 2, np.nan),
        ("phi2 24/.34 d1",   0.24, 0.34,  480.0, "cutting",     "phi2_T", 1.00, 0.120,  4800.0, 1, np.nan),
        ("phi2 24/.34 dt.03",0.24, 0.34,  480.0, "cutting",     "phi2_T", 1.00, 0.030,  4800.0, 1, np.nan),
        ("phi2 44/.50 d1",   0.44, 0.50,  480.0, "cutting",     "phi2_T", 1.00, 0.120,  2200.0, 1, np.nan),
        ("phi2 44/.50 d.5",  0.44, 0.50,  480.0, "cutting",     "phi2_T", 0.50, 0.060,  2200.0, 4, np.nan),
    ]
    iso_jobs = [
        ("Cut 0.24 a=0.05", 0.24, 0.05, "cutting", 0.50, 0.10, 1050.0),
        ("Cut 0.24 a=0.16", 0.24, 0.16, "cutting", 0.50, 0.10, 1050.0),
        ("Cut 0.24 a=0.34", 0.24, 0.34, "cutting", 0.50, 0.10, 1050.0),
        ("SMb 0.24 a=0.34", 0.24, 0.34, "sm_like", 0.50, 0.10, 1050.0),
    ]
    # Tuple: (label, vw_guess, al, eta, N, dx, dt, tend, seed, nucl_mode)
    jobs_2d = [
        ("vw=0.24 a=0.05 sim", 0.24, 0.05, 1.2,  96,  2.5,   0.35,  900.0, 42, "simultaneous"),
        ("vw=0.24 a=0.16 sim", 0.24, 0.16, 1.8,  96,  2.5,   0.35, 1100.0, 42, "simultaneous"),
        ("vw=0.24 a=0.34 sim", 0.24, 0.34, 5.1,  96,  2.5,   0.35, 1350.0, 42, "simultaneous"),
        ("vw=0.44 a=0.23 sim", 0.44, 0.23, 1.2,  96,  2.5,   0.35,  800.0, 42, "simultaneous"),
        ("vw=0.44 a=0.50 sim", 0.44, 0.50, 3.5,  96,  2.5,   0.35, 1050.0, 42, "simultaneous"),
        ("vw=0.24 a=0.34 exp", 0.24, 0.34, 5.1,  96,  2.5,   0.35, 1500.0, 42, "exponential"),
        ("vw=0.44 a=0.50 exp", 0.44, 0.50, 3.5,  96,  2.5,   0.35, 1150.0, 42, "exponential"),
        # Grid refinement checks at 128^2 (same L=240, seed=42)
        ("128 0.24 a=0.16",    0.24, 0.16, 1.8, 128,  1.875, 0.26, 1100.0, 42, "simultaneous"),
        ("128 0.24 a=0.34",    0.24, 0.34, 5.1, 128,  1.875, 0.26, 1350.0, 42, "simultaneous"),
        ("128 0.44 a=0.50",    0.44, 0.50, 3.5, 128,  1.875, 0.26, 1050.0, 42, "simultaneous"),
        # Alternate-seed realization checks (Nb=4, L=240, N=96)
        ("s43 0.24 a=0.34",    0.24, 0.34, 5.1,  96,  2.5,   0.35, 1350.0, 43, "simultaneous"),
        ("s43 0.44 a=0.50",    0.44, 0.50, 3.5,  96,  2.5,   0.35, 1050.0, 43, "simultaneous"),
    ]

    t_pde = time.time()
    # Batch const-friction 1D WS jobs ONLY when (N_cell, dt, t_end) match identically,
    # giving exact bit-for-bit Strang splitting and zero padding waste; keep heavy N>=2000
    # or >120k-step jobs on dedicated workers to minimize critical-path wall time.
    ws_groups = {}
    for idx, j in enumerate(ws_jobs):
        _, _, _, R_star, _, fmode, dr, dt, t_end, dsub, _ = j
        N_cell = int(round((3.0 / (4.0 * math.pi))**(1.0 / 3.0) * R_star / dr))
        n_st = int(round(t_end / dt))
        if fmode != "const" or N_cell >= 2000 or n_st > 120000:
            key = ("single", idx)
        else:
            key = ("batch", N_cell, dt, t_end)
        ws_groups.setdefault(key, []).append((idx, j))

    work_items = []
    for batch in ws_groups.values():
        max_st = max(int(round(j[8] / j[7])) for _, j in batch)
        N_cell = int(round((3.0 / (4.0 * math.pi))**(1.0 / 3.0) * batch[0][1][3] / batch[0][1][6]))
        dsub = batch[0][1][9]
        est = max_st * (500.0 + len(batch) * N_cell) * (1.0 + 0.35 * (dsub - 1))
        work_items.append((est, "ws_batch", 0, batch))
    for idx, j in enumerate(jobs_2d):
        est = 12.0 * (j[7] / j[6]) * (j[4] * j[4])
        work_items.append((est, "2d", idx, j))
    for idx, j in enumerate(iso_jobs):
        est = (j[6] / 0.58 / j[5]) * (500.0 + j[6] / j[4])
        work_items.append((est, "iso", idx, j))
    work_items.sort(key=lambda x: -x[0])

    with ex_pool:
        futs_ws, futs_2d, futs_iso = [], {}, {}
        for _, kind, idx, payload in work_items:
            if kind == "ws_batch":
                futs_ws.append(ex_pool.submit(_run_ws_batch_job, payload))
            elif kind == "2d":
                futs_2d[idx] = ex_pool.submit(_run_2d_job, payload)
            else:
                futs_iso[idx] = ex_pool.submit(run_isolated_1d_bubble, payload)
        ws_res_map = {}
        for fut in futs_ws:
            for idx, r in fut.result():
                ws_res_map[idx] = r
        ws_res = [ws_res_map[i] for i in range(len(ws_jobs))]
        res_2d = [futs_2d[i].result() for i in range(len(jobs_2d))]
        iso_res = [futs_iso[i].result() for i in range(len(iso_jobs))]
    dt_pde = time.time() - t_pde

    ws = {r["label"]: r for r in ws_res}
    iso = {r["label"]: r for r in iso_res}
    for r in ws_res:
        assert r["dE"] < 1e-4, f"1D WS energy conservation failed on {r['label']}: dE={r['dE']}"
        assert r["fb_end"] > 0.99, f"1D WS transition incomplete on {r['label']}: fb={r['fb_end']}"

    # --------------------------------------------------------------------------
    # PRINT PART 3: 1D WIGNER-SEITZ CONVERGENCE, MATCHED-R* & EOS/FRICTION TESTS
    # --------------------------------------------------------------------------
    print("\n[PART 3] CONSERVATIVE 1D SPHERICAL WIGNER-SEITZ PDEs (CONVERGENCE, MATCHED-R*, EOS, FRICTION)")
    print("-" * 102)

    print("3A. Grid-spacing and time-step convergence at (vw=0.24, alpha_N=0.34):")
    print(f"  {'Run':16s} {'R*':>4} {'dr':>4} {'dt':>5} | {'Kall/Ke':>7} {'t/R*':>4} {'fb':>5} | {'Ktr/Ke':>7} {'Kpost/Ke':>8} | {'vw_lt':>6} {'dE/E':>7}")
    for lbl in ("G480 dr=1.00", "G480 dr=0.50", "G480 dr=0.25", "G960 dr=1.50", "G960 dr=1.00", "G960 dr=0.50"):
        r = ws[lbl]
        kps = f"{r['Kpost_Ke']:8.4f}" if not np.isnan(r["Kpost_Ke"]) else "      --"
        print(f"  {lbl:16s} {r['R_star']:4.0f} {r['dr']:4.2f} {r['dt']:5.3f} | {r['Kall_Ke']:7.4f} {r['t_all_R']:4.2f} {r['fb_all']:5.3f} | "
              f"{r['Ktr_Ke']:7.4f} {kps} | {r['vw_lt']:6.4f} {r['dE']:7.1e}")
    # Verify exact reproduction of reviewer's 0.040 -> 0.051 jump and clean convergence dr=0.50 -> dr=0.25
    assert abs(ws["G480 dr=1.00"]["Kall_Ke"] - 0.0403) < 0.001
    assert abs(ws["G480 dr=0.50"]["Kall_Ke"] - 0.0507) < 0.001
    d_kall = abs(ws["G480 dr=0.25"]["Kall_Ke"] - ws["G480 dr=0.50"]["Kall_Ke"]) / ws["G480 dr=0.25"]["Kall_Ke"]
    d_ktr = abs(ws["G480 dr=0.25"]["Ktr_Ke"] - ws["G480 dr=0.50"]["Ktr_Ke"]) / ws["G480 dr=0.25"]["Ktr_Ke"]
    d_kpost = abs(ws["G480 dr=0.25"]["Kpost_Ke"] - ws["G480 dr=0.50"]["Kpost_Ke"]) / ws["G480 dr=0.25"]["Kpost_Ke"]
    d_vw = abs(ws["G480 dr=0.25"]["vw_lt"] - ws["G480 dr=0.50"]["vw_lt"]) / ws["G480 dr=0.25"]["vw_lt"]
    assert d_kall < 0.03 and d_ktr < 0.025 and d_kpost < 0.03 and d_vw < 0.02
    assert ws["G480 dr=1.00"]["dE"] / ws["G480 dr=0.50"]["dE"] > 3.2
    assert ws["G480 dr=0.50"]["dE"] / ws["G480 dr=0.25"]["dE"] > 3.5
    print(f"  Grid convergence at R*=480 (dr=0.50 vs 0.25): Kall {100*d_kall:.1f}%, Ktr {100*d_ktr:.1f}%, "
          f"Kpost {100*d_kpost:.1f}%, vw_lt {100*d_vw:.1f}%, O(dr^2) dE/E [PASS]")

    print("\n3B. Isolated 1D expanding bubble finite-radius diagnostic (dr=0.50, dt=0.10):")
    print(f"  {'Model':16s} {'l_w':>5} | {'Rb=105 vw / Kb/Ke':>19} | {'Rb=160 vw / Kb/Ke':>19} | {'Rb=240 vw / Kb/Ke':>19}")
    for r in iso_res:
        p1, p2, p3 = r["pts"][105.0], r["pts"][160.0], r["pts"][240.0]
        print(f"  {r['label']:16s} {r['lw']:5.2f} | {p1[1]:6.4f} / {p1[2]:6.4f}     | {p2[1]:6.4f} / {p2[2]:6.4f}     | {p3[1]:6.4f} / {p3[2]:6.4f}")

    print("\n3C. Cell-size (R*) convergence & matched-R*=480 comparison vs 3D Cutting et al. (2020/2022):")
    print(f"  {'Run':16s} {'R*':>4} {'R*/lw':>5} {'dr':>4} | {'vw_e':>6} {'vw_lt':>6} | {'Kall/Ke':>7} {'Ktr/Ke':>7} {'Kpost/Ke':>8} | {'U_WS':>6} {'U_3D':>6} {'dE/E':>7}")
    for lbl in (
        "R480  24/.05 d.5", "R1920 24/.05 d1",
        "R480  24/.16 d.5", "R960  24/.16 d.5", "R1920 24/.16 d1",
        "G480 dr=0.25", "G960 dr=0.50", "R1920 24/.34 d1", "R1920 24/.34 d.5", "R3840 24/.34 d1",
        "R480  44/.05 d.5", "R480  44/.16 d.5", "R480  44/.34 d.5",
        "R480  44/.50 d.5", "R960  44/.50 d.5", "R480  56/.67 d.5",
    ):
        r = ws[lbl]
        u3s = f"{r['U3D']:6.3f}" if not np.isnan(r["U3D"]) else "    --"
        kps = f"{r['Kpost_Ke']:8.4f}" if not np.isnan(r["Kpost_Ke"]) else "      --"
        print(f"  {lbl:16s} {r['R_star']:4.0f} {r['R_star']/r['lw']:5.0f} {r['dr']:4.2f} | {r['vw_early']:6.4f} {r['vw_lt']:6.4f} | "
              f"{r['Kall_Ke']:7.4f} {r['Ktr_Ke']:7.4f} {kps} | {r['Umax']:6.4f} {u3s} {r['dE']:7.1e}")

    # Verify matched-R*=480 comparison vs 3D Cutting Table IV (0.91, 0.46, 0.11): 1D WS underpredicts 3D by >1.5x even after Kb(R*/2) norm
    kb240_05 = iso["Cut 0.24 a=0.05"]["pts"][240.0][2]
    kb240_16 = iso["Cut 0.24 a=0.16"]["pts"][240.0][2]
    kb240_34 = iso["Cut 0.24 a=0.34"]["pts"][240.0][2]
    r480_05 = ws["R480  24/.05 d.5"]["Kall_Ke"]
    r480_16 = ws["R480  24/.16 d.5"]["Kall_Ke"]
    r480_34 = ws["G480 dr=0.25"]["Kall_Ke"]
    assert abs(ws["R1920 24/.34 d1"]["Kall_Ke"] - 0.1082) < 0.002  # reproduces reviewer's 0.108
    assert r480_05 / kb240_05 < 0.55 and r480_16 / kb240_16 < 0.25 and r480_34 / kb240_34 < 0.08
    print(f"  Matched-R*=480 (vw=0.24, al=0.05/0.16/0.34): K_WS/K_exp(inf) = {r480_05:.4f}, {r480_16:.4f}, {r480_34:.4f}; "
          f"K_WS/K_b(R*/2) = {r480_05/kb240_05:.3f}, {r480_16/kb240_16:.3f}, {r480_34/kb240_34:.3f} vs 3D 0.91, 0.46, 0.11 [CONFIRMS 1D WS != 3D - PASS]")

    print("\n3D. EOS sensitivity (10x da/a0) at EQUAL R*, EQUAL l_w=5.22 (sm_fixed_lw) vs Bhusal sm_like (l_w=2.87):")
    print(f"  {'Pair':26s} | {'Cut Kall':>8} {'SM Kall':>8} {'shift':>7} | {'Cut Ktr':>7} {'SM Ktr':>7} {'shift':>7} | {'Cut vw':>6} {'SM vw':>6}")
    eos_pairs = [
        ("24/.34 R=480  eq-lw d=.50", "G480 dr=0.50",     "SMf 480 24/.34"),
        ("24/.34 R=960  eq-lw d=.50", "G960 dr=0.50",     "SMf 960 24/.34"),
        ("24/.34 R=1920 eq-lw d=1.0", "R1920 24/.34 d1",  "SMf 1920 24/.34"),
        ("44/.50 R=480  eq-lw d=.50", "R480  44/.50 d.5", "SMf 480 44/.50"),
        ("44/.50 R=960  eq-lw d=.50", "R960  44/.50 d.5", "SMf 960 44/.50"),
        ("24/.05 R=480  eq-lw d=.50", "R480  24/.05 d.5", "SMf 480 24/.05"),
        ("24/.05 R=1920 eq-lw d=1.0", "R1920 24/.05 d1",  "SMf 1920 24/.05"),
        ("24/.34 R=480  Bhusal d=1",  "G480 dr=1.00",     "SMb 480 d1.0"),
        ("24/.34 R=480  Bhusal d.50", "G480 dr=0.50",     "SMb 480 d0.50"),
        ("24/.34 match-R*/lw Bhusal", "G960 dr=0.50",     "SMb 480 d0.50"),
    ]
    for pname, k_cut, k_sm in eos_pairs:
        rc, rs = ws[k_cut], ws[k_sm]
        da_all = 100.0 * (rs["Kall_Ke"] - rc["Kall_Ke"]) / rc["Kall_Ke"]
        da_tr = 100.0 * (rs["Ktr_Ke"] - rc["Ktr_Ke"]) / rc["Ktr_Ke"]
        print(f"  {pname:26s} | {rc['Kall_Ke']:8.4f} {rs['Kall_Ke']:8.4f} {da_all:+6.1f}% | "
              f"{rc['Ktr_Ke']:7.4f} {rs['Ktr_Ke']:7.4f} {da_tr:+6.1f}% | {rc['vw_lt']:6.4f} {rs['vw_lt']:6.4f}")
    # Assert small EOS shift (< 6%) at equal R* & equal l_w for strong supercooling, and large negative shift (< -15%) at alpha=0.05
    strong_shifts = []
    for k_cut, k_sm in [
        ("G480 dr=0.50", "SMf 480 24/.34"),
        ("G960 dr=0.50", "SMf 960 24/.34"),
        ("R1920 24/.34 d1", "SMf 1920 24/.34"),
        ("R480  44/.50 d.5", "SMf 480 44/.50"),
        ("R960  44/.50 d.5", "SMf 960 44/.50"),
    ]:
        s_all = (ws[k_sm]["Kall_Ke"] - ws[k_cut]["Kall_Ke"]) / ws[k_cut]["Kall_Ke"]
        s_tr = (ws[k_sm]["Ktr_Ke"] - ws[k_cut]["Ktr_Ke"]) / ws[k_cut]["Ktr_Ke"]
        assert abs(s_all) < 0.06 and abs(s_tr) < 0.06
        strong_shifts.extend([abs(s_all), abs(s_tr)])
    mod_480 = (ws["SMf 480 24/.05"]["Kall_Ke"] - ws["R480  24/.05 d.5"]["Kall_Ke"]) / ws["R480  24/.05 d.5"]["Kall_Ke"]
    mod_1920 = (ws["SMf 1920 24/.05"]["Kall_Ke"] - ws["R1920 24/.05 d1"]["Kall_Ke"]) / ws["R1920 24/.05 d1"]["Kall_Ke"]
    assert mod_480 < -0.15 and mod_1920 < -0.20
    assert abs(ws["SMb 480 d0.50"]["Ktr_Ke"] - ws["G960 dr=0.50"]["Ktr_Ke"]) / ws["G960 dr=0.50"]["Ktr_Ke"] < 0.06
    print(f"  Clean equal-R*, equal-l_w EOS shift: max |dK/K| = {100*max(strong_shifts):.1f}% at strong alpha (chi<<1); "
          f"{100*mod_480:+.1f}% (R*=480) to {100*mod_1920:+.1f}% (R*=1920) at alpha=0.05 (chi=0.444) [PASS]")

    print("\n3E. Field-dependent friction eta_loc = tilde_eta * phi^2 / T (R*=480, grid/dt convergence & small-T stiffness):")
    print(f"  {'Run':16s} {'dr':>4} {'dt':>5} | {'|xid|_OD':>8} {'vw_lt':>6} | {'Kall/Ke':>7} {'Ktr/Ke':>7} {'Kpost/Ke':>8} | {'T_min':>6} {'eta_max':>7} {'dE/E':>7}")
    for lbl in ("phi2 24/.16 d1", "phi2 24/.16 d.5", "phi2 24/.34 d1", "phi2 24/.34 dt.03", "phi2 44/.50 d1", "phi2 44/.50 d.5"):
        r = ws[lbl]
        kps = f"{r['Kpost_Ke']:8.4f}" if not np.isnan(r["Kpost_Ke"]) else "      --"
        print(f"  {lbl:17s} {r['dr']:4.2f} {r['dt']:5.3f} | {r['xid']:8.4f} {r['vw_lt']:6.4f} | "
              f"{r['Kall_Ke']:7.4f} {r['Ktr_Ke']:7.4f} {kps} | {r['Tmin']:6.4f} {r['etamax']:7.1f} {r['dE']:7.1e}")
    assert abs(ws["phi2 24/.16 d.5"]["Kall_Ke"] - ws["phi2 24/.16 d1"]["Kall_Ke"]) / ws["phi2 24/.16 d.5"]["Kall_Ke"] < 0.025
    assert ws["phi2 24/.34 dt.03"]["Kall_Ke"] < 0.02 and abs(ws["phi2 24/.34 dt.03"]["vw_lt"] - ws["phi2 24/.34 dt.03"]["xid"]) < 0.005
    assert ws["phi2 44/.50 d.5"]["Tmin"] < 0.02 and ws["phi2 44/.50 d.5"]["etamax"] > 1000.0
    print("  phi^2/T friction: converged <2% at a=0.16; severe slowdown persists at a=0.34; T_min->0.015 stiffness confirmed at a=0.50 [PASS]")

    # --------------------------------------------------------------------------
    # PRINT PART 4: 2D MULTI-BUBBLE PDE DIAGNOSTICS (HONEST CLOSURE COMPARISON)
    # --------------------------------------------------------------------------
    print("\n[PART 4] CONSERVATIVE 2D PERIODIC MULTI-BUBBLE PDEs (d=2, Nb=4, L=240) — DIAGNOSTIC COMPARISON")
    print("-" * 102)
    print(f"  {'Run':18s} {'N':>3} {'s':>2} | {'vw2D':>5} {'xid2D':>6} {'vw_lt':>6} | {'K/Kex':>6} {'SK_2D':>6} {'rat':>5} | {'fp_2D':>5} {'fp_cl':>5} {'rat':>5} | {'dE/E':>7}")
    m2d = {}
    for r in res_2d:
        m2d[r["label"]] = r
        assert r["dE"] < 5e-4, f"2D energy conservation failed on {r['label']}: dE={r['dE']}"
        assert r["fb_end"] > 0.99, f"2D transition incomplete on {r['label']}: fb={r['fb_end']}"
        print(f"  {r['label']:18s} {r['N']:3d} {r['seed']:2d} | {r['vw2']:5.3f} {r['xid2']:6.4f} {r['vw_lt']:6.3f} | "
              f"{r['K_ratio']:6.3f} {r['SK2']:6.3f} {r['K_ratio']/r['SK2']:5.2f} | "
              f"{r['fp_sim']:5.3f} {r['fp2']:5.3f} {r['fp_sim']/r['fp2']:5.2f} | {r['dE']:7.1e}")

    # Explicitly assert BOTH qualitative confirmation AND quantitative discrepancies vs d=2 heuristic closure
    assert m2d["vw=0.44 a=0.50 sim"]["K_ratio"] < 0.25 and m2d["128 0.44 a=0.50"]["K_ratio"] < 0.25  # vs SK2 = 0.425 (~2x mismatch)
    assert m2d["vw=0.24 a=0.34 sim"]["fp_sim"] > 0.50 and m2d["128 0.24 a=0.34"]["fp_sim"] > 0.55    # vs fp2 = 0.281 (~2x mismatch)
    assert m2d["vw=0.24 a=0.16 sim"]["fp_sim"] > 0.08 and m2d["128 0.24 a=0.16"]["fp_sim"] > 0.10    # vs fp2 = 0.028 (~3-4x mismatch)
    diff_nuc_1 = abs(m2d["vw=0.24 a=0.34 exp"]["K_sim"] - m2d["vw=0.24 a=0.34 sim"]["K_sim"]) / m2d["vw=0.24 a=0.34 sim"]["K_sim"]
    diff_nuc_2 = abs(m2d["vw=0.44 a=0.50 exp"]["K_sim"] - m2d["vw=0.44 a=0.50 sim"]["K_sim"]) / m2d["vw=0.44 a=0.50 sim"]["K_sim"]
    assert diff_nuc_1 < 0.10 and diff_nuc_2 < 0.10
    print(f"  Qualitative checks: strong suppression & majority-vortical flow at (0.24,0.34); sim vs exp K_max diff = {100*diff_nuc_1:.1f}% / {100*diff_nuc_2:.1f}% [PASS]")
    print("  Quantitative closure discrepancies confirmed at both 96^2 and 128^2 (1.6x-4x in K/K_exp and f_perp; 2D runs do NOT verify d=2 closure) [PASS]")
    print(f"  Combined PDE suite ({len(ws_jobs)} 1D WS + {len(iso_jobs)} 1D iso + {len(jobs_2d)} 2D runs) finished in {dt_pde:.1f}s [PASS]")

    print("\n" + "=" * 102)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t_start:.1f}s.")


if __name__ == "__main__":
    main()
