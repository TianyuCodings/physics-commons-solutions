#!/usr/bin/env python3
"""
Standalone verification script for PC-000160 (Gallium Anomaly):
Model-Independent Quantum-Mechanical No-Go Bounds on Lepton-Nuclear
Non-Factorization, (p,n) Self-Consistency, and Universal Dirac Energy Scaling
in 71Ga(nu_e, e-)71Ge.

Dependencies: Python 3 standard library, numpy, scipy (no network or disk I/O).
"""

import time
import numpy as np
from scipy.integrate import cumulative_trapezoid, solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.special import gamma, spherical_jn

T_START = time.time()

# ---------------------------------------------------------------------------
# Fundamental constants and experimental inputs (PDG 2024; arXiv:2507.13103;
# arXiv:2303.13623; arXiv:2501.03528; arXiv:2610.22219)
# ---------------------------------------------------------------------------
ALPHA = 1.0 / 137.035999084
HBARC = 197.3269804            # MeV fm
ME = 0.51099895000             # MeV
LAM_C = HBARC / ME             # fm (reduced electron Compton wavelength)
A0_FM = LAM_C / ALPHA          # fm (Bohr radius)
GF = 1.1663788e-11             # MeV^-2
VUD = 0.9743                   # CKM element (2507.13103, 2512.20560)
GA = 1.2764                    # PERKEO III axial coupling (2512.20560)
HBAR_S = 6.582119569e-22       # MeV s
DAY_S = 86400.0
MEV2_TO_1E45CM2 = (HBARC**2) * 1e-26 / 1e-45

Z_GE = 32
N_GA = 40
Z_GA = 31
C_2PF = 4.559                  # fm (2507.13103 Table I; R_ch = 4.032 fm)
A_2PF = 2.3 / (4.0 * np.log(3.0))

# 71Ge EC inputs (2507.13103 Sec. II; 2303.13623 Sec. II)
T12_EXP = 11.465               # d (world avg: Hampel85, Collar23, Norman24, Derbin25)
Q_EC_2507 = 0.23247            # MeV (2507.13103)
Q_EC_HR = 0.232443             # MeV (2303.13623, 2501.03528, 2610.22219)
Q_EC_EFF = Q_EC_HR + 0.00009   # MeV (including -90 eV atomic rearrangement)
E_NU_1S = 0.222103             # MeV (Q_EC - B_K = 232.47 - 10.367 keV)
PL_PK = 0.1174
PM_PK = 0.0188
EPS_O_1S = -0.013
EPS_Q_EC = 4.9e-4

# 51Cr and 37Ar neutrino lines (Table I of 2303.13623)
CR51_LINES = [
    # (E_nu [MeV], BR, E_e [MeV], 1+eps_q, rad_ratio)
    (0.7524, 0.0140, 1.031, 1.0034, 0.995),
    (0.7518, 0.0842, 1.030, 1.0034, 0.995),
    (0.7465, 0.8025, 1.025, 1.0034, 0.995),
    (0.4323, 0.0015, 0.711, 1.0017, 0.997),
    (0.4317, 0.0092, 0.710, 1.0017, 0.997),
    (0.4264, 0.0886, 0.705, 1.0017, 0.997),
]
AR37_LINES = [
    (0.8138, 0.0111, 1.092, 1.0037, 0.995),
    (0.8135, 0.0866, 1.092, 1.0037, 0.995),
    (0.8107, 0.9023, 1.089, 1.0037, 0.995),
]

CONFIG_GE = [
    (1, -1, 2, '1s1/2'), (2, -1, 2, '2s1/2'), (2,  1, 2, '2p1/2'),
    (2, -2, 4, '2p3/2'), (3, -1, 2, '3s1/2'), (3,  1, 2, '3p1/2'),
    (3, -2, 4, '3p3/2'), (3,  2, 4, '3d3/2'), (3, -3, 6, '3d5/2'),
    (4, -1, 2, '4s1/2'), (4,  1, 2, '4p1/2'),
]


# ===========================================================================
# 1. Self-consistent Dirac-Hartree-Fock-Slater (DHFS) Atomic Solver for 71Ge
# ===========================================================================
def make_nuclear_potential(r_arr, c=C_2PF, a=A_2PF, Z=Z_GE):
    x = np.clip((r_arr - c) / a, -500.0, 500.0)
    rho = 1.0 / (1.0 + np.exp(x))
    norm = np.trapezoid(4.0 * np.pi * r_arr**2 * rho, r_arr)
    rho *= Z / norm
    R_ch = np.sqrt(np.trapezoid(4.0 * np.pi * r_arr**4 * rho, r_arr) / Z)
    q_enc = np.concatenate([[0.0], cumulative_trapezoid(4.0 * np.pi * r_arr**2 * rho, r_arr)])
    integrand_out = 4.0 * np.pi * r_arr * rho
    i_out = -np.concatenate([[0.0], cumulative_trapezoid(integrand_out[::-1], r_arr[::-1])])[::-1]
    V_nuc = -ALPHA * HBARC * (q_enc / r_arr + i_out)
    return rho, R_ch, V_nuc


def rk4_dirac_segment(P0, Q0, kappa, ra1, ra2, i_start, i_end, du):
    step = 1 if i_end >= i_start else -1
    h = du * step
    n = abs(i_end - i_start) + 1
    P = np.empty(n)
    Q = np.empty(n)
    p0, q0 = P0, Q0
    P[0], Q[0] = p0, q0
    h2, h6, k = 0.5 * h, h / 6.0, kappa
    for j in range(n - 1):
        i = i_start + j * step
        inext = i + step
        c10, c20 = ra1[i], ra2[i]
        c11, c21 = ra1[inext], ra2[inext]
        c1m, c2m = 0.5 * (c10 + c11), 0.5 * (c20 + c21)
        k1p = -k * p0 + c10 * q0
        k1q =  k * q0 - c20 * p0
        pm, qm = p0 + h2 * k1p, q0 + h2 * k1q
        k2p = -k * pm + c1m * qm
        k2q =  k * qm - c2m * pm
        pm, qm = p0 + h2 * k2p, q0 + h2 * k2q
        k3p = -k * pm + c1m * qm
        k3q =  k * qm - c2m * pm
        p1, q1 = p0 + h * k3p, q0 + h * k3q
        k4p = -k * p1 + c11 * q1
        k4q =  k * q1 - c21 * p1
        p0 += h6 * (k1p + 2.0 * (k2p + k3p) + k4p)
        q0 += h6 * (k1q + 2.0 * (k2q + k3q) + k4q)
        P[j + 1], Q[j + 1] = p0, q0
    return P, Q


def solve_bound_orbital(n, kappa, V_MeV, r, u, du, E_guess=None):
    N_u = len(r)
    l = -kappa - 1 if kappa < 0 else kappa
    n_nodes_target = n - l - 1
    m = ME / HBARC
    v = V_MeV / HBARC

    def eval_E(E_bind):
        eps = (ME - E_bind) / HBARC
        a1 = eps - v + m
        a2 = eps - v - m
        idx_tp = np.where((r > 20.0) & (a2 < 0))[0]
        im = max(80, min(int(idx_tp[0]) if len(idx_tp) > 0 else N_u // 2, N_u - 80))
        ra1, ra2 = r * a1, r * a2
        r0 = r[0]
        if kappa < 0:
            p0 = r0**(-kappa)
            q0 = -a2[0] / (-2 * kappa + 1) * r0 * p0
        else:
            q0 = r0**kappa
            p0 = a1[0] / (2 * kappa + 1) * r0 * q0
        Pout, Qout = rk4_dirac_segment(p0, q0, kappa, ra1, ra2, 0, im, du)
        nodes = int(np.sum(Pout[:-1] * Pout[1:] < 0))
        lam = np.sqrt(max(1e-30, m**2 - eps**2))
        i_end = max(im + 40, min(int(np.searchsorted(r, min(r[-1], 36.0 / lam))), N_u - 1))
        Pin_rev, Qin_rev = rk4_dirac_segment(
            1e-20, -np.sqrt((m - eps) / (m + eps)) * 1e-20, kappa, ra1, ra2, i_end, im, du
        )
        Pin, Qin = Pin_rev[::-1], Qin_rev[::-1]
        P = np.zeros(N_u)
        Q = np.zeros(N_u)
        P[:im + 1], Q[:im + 1] = Pout, Qout
        scale = Pout[-1] / Pin[0]
        P[im:i_end + 1], Q[im:i_end + 1] = Pin * scale, Qin * scale
        norm = np.trapezoid((P**2 + Q**2) * r, u)
        dE_MeV = HBARC * Pout[-1] * (Qout[-1] - Qin[0] * scale) / norm
        return nodes, dE_MeV, P / np.sqrt(norm), Q / np.sqrt(norm)

    E_lo, E_hi = 1e-7, 0.020
    if E_guess is not None:
        E_cur = E_guess
        for _ in range(15):
            nodes, dE, P, Q = eval_E(E_cur)
            if nodes != n_nodes_target:
                break
            if abs(dE) < 1e-10 * max(E_cur, 1e-6):
                return E_cur, P, Q
            E_next = E_cur - 0.85 * dE
            if E_next <= E_lo or E_next >= E_hi:
                break
            E_cur = E_next

    for _ in range(35):
        E_mid = 0.5 * (E_lo + E_hi)
        nodes, dE, P, Q = eval_E(E_mid)
        if nodes > n_nodes_target:
            E_lo = E_mid
        elif nodes < n_nodes_target:
            E_hi = E_mid
        else:
            E_cur = E_mid
            for _ in range(20):
                nodes2, dE2, P, Q = eval_E(E_cur)
                if nodes2 != n_nodes_target:
                    if nodes2 > n_nodes_target:
                        E_lo = E_cur
                    else:
                        E_hi = E_cur
                    break
                if abs(dE2) < 1e-10 * max(E_cur, 1e-6):
                    return E_cur, P, Q
                if dE2 > 0:
                    E_hi = min(E_hi, E_cur)
                else:
                    E_lo = max(E_lo, E_cur)
                E_next = E_cur - 0.85 * dE2
                if E_next <= E_lo or E_next >= E_hi:
                    E_next = 0.5 * (E_lo + E_hi)
                E_cur = E_next
            else:
                return E_cur, P, Q
    _, _, P, Q = eval_E(0.5 * (E_lo + E_hi))
    return 0.5 * (E_lo + E_hi), P, Q


def run_dhfs(C_ex=1.25, N_u=700, n_iter=40, mix=0.4):
    u = np.linspace(np.log(1e-4), np.log(1.2e6), N_u)
    du = u[1] - u[0]
    r = np.exp(u)
    rho_ch, R_ch, V_nuc = make_nuclear_potential(r)
    b_tf = 0.88534 * A0_FM / (Z_GE**(1.0 / 3.0))
    V_el = ALPHA * HBARC * (Z_GE - 1) * (1.0 - np.exp(-r / b_tf)) / r
    V_raw0 = V_nuc + V_el
    # Latter tail applies strictly in the outer atomic region (r > 100 fm), never inside nucleus
    V_tot = np.where(r > 100.0, np.minimum(V_raw0, -ALPHA * HBARC / r), V_raw0)
    energies = {name: None for (_, _, _, name) in CONFIG_GE}
    states = {}
    diff = 1.0
    for it in range(n_iter):
        rho_e_rad = np.zeros_like(r)
        for (n, kappa, occ, name) in CONFIG_GE:
            Eb, P, Q = solve_bound_orbital(n, kappa, V_tot, r, u, du, E_guess=energies[name])
            energies[name] = Eb
            states[name] = (P, Q)
            rho_e_rad += occ * (P**2 + Q**2)
        q_e = np.concatenate([[0.0], cumulative_trapezoid(rho_e_rad * r, u)])
        i_e = -np.concatenate([[0.0], cumulative_trapezoid(rho_e_rad[::-1], u[::-1])])[::-1]
        V_el_new = ALPHA * HBARC * (q_e / r + i_e)
        rho_3d = np.maximum(rho_e_rad / (4.0 * np.pi * r**2), 0.0)
        V_ex_new = -C_ex * ALPHA * HBARC * (3.0 / np.pi)**(1.0 / 3.0) * (rho_3d**(1.0 / 3.0))
        V_raw = V_nuc + V_el_new + V_ex_new
        V_new = np.where(r > 100.0, np.minimum(V_raw, -ALPHA * HBARC / r), V_raw)
        diff = float(np.max(np.abs(V_new - V_tot) * r / (ALPHA * HBARC)))
        V_tot = (1.0 - mix) * V_tot + mix * V_new
        if diff < 1e-6:
            break
    return r, u, V_tot, rho_ch, R_ch, energies, states, it + 1, diff


def solve_continuum(E_MeV, kappa, r_eval, r_grid, V_spline, V0_MeV):
    p = np.sqrt(E_MeV**2 - ME**2) / HBARC
    eps = E_MeV / HBARC
    m = ME / HBARC
    r0 = 1e-4
    v0 = V0_MeV / HBARC
    a1_0 = eps - v0 + m
    a2_0 = eps - v0 - m
    if kappa < 0:
        P0 = r0**(-kappa)
        Q0 = -a2_0 / (-2 * kappa + 1) * r0 * P0
    else:
        Q0 = r0**kappa
        P0 = a1_0 / (2 * kappa + 1) * r0 * Q0

    def rhs_u(u_val, y):
        rv = np.exp(u_val)
        vv = float(V_spline(u_val)) / HBARC
        return [-kappa * y[0] + rv * (eps - vv + m) * y[1],
                 kappa * y[1] - rv * (eps - vv - m) * y[0]]

    r_split = 50.0
    sol1 = solve_ivp(rhs_u, (np.log(r0), np.log(r_split)), [P0, Q0],
                     method='DOP853', t_eval=np.log(r_eval), rtol=1e-10, atol=1e-14)
    y_split = solve_ivp(rhs_u, (np.log(r0), np.log(r_split)), [P0, Q0],
                        method='DOP853', rtol=1e-10, atol=1e-14).y[:, -1]

    lam_w = 2.0 * np.pi / p
    r_match = max(2.0e5, min(3.0e5, 30.0 * lam_w))
    r_samp = np.linspace(r_match, r_match + 2.0 * lam_w, 100)
    r_max_g = r_grid[-1]

    def rhs_r(rv, y):
        vv = float(V_spline(np.log(rv))) / HBARC if rv < r_max_g else -ALPHA / rv
        return [-kappa / rv * y[0] + (eps - vv + m) * y[1],
                 kappa / rv * y[1] - (eps - vv - m) * y[0]]

    sol2 = solve_ivp(rhs_r, (r_split, r_samp[-1]), y_split,
                     method='DOP853', t_eval=r_samp, rtol=1e-9, atol=1e-13)
    Ps, Qs = sol2.y[0], sol2.y[1]
    vv_s = np.where(r_samp < r_max_g, V_spline(np.log(np.minimum(r_samp, r_max_g))) / HBARC, -ALPHA / r_samp)
    ks = np.sqrt((eps - vv_s)**2 - m**2)
    inv_s = (eps / p) * ((ks / (eps - vv_s + m)) * Ps**2 + ((eps - vv_s + m) / ks) * Qs**2)
    norm_fac = 1.0 / np.sqrt(np.mean(inv_s))
    s = np.sqrt(2.0) * p  # unit-Fermi normalization: g_{-1}^2 + f_1^2 = F(E_e, Z, r)
    return (sol1.y[0] / r_eval) * norm_fac / s, (sol1.y[1] / r_eval) * norm_fac / s


def make_2pf_rad(r_arr, N_part, R_rms, a=A_2PF):
    def f_rms(c):
        x = np.clip((r_arr - c) / a, -500.0, 500.0)
        rho = 1.0 / (1.0 + np.exp(x))
        return np.sqrt(np.trapezoid(r_arr**4 * rho, r_arr) / np.trapezoid(r_arr**2 * rho, r_arr)) - R_rms
    c_opt = brentq(f_rms, 1.0, 10.0)
    x = np.clip((r_arr - c_opt) / a, -500.0, 500.0)
    rho = 1.0 / (1.0 + np.exp(x))
    rad = 4.0 * np.pi * r_arr**2 * rho
    return rad * (N_part / np.trapezoid(rad, r_arr))


def main():
    print("=" * 78)
    print("PC-000160 VERIFICATION: MODEL-INDEPENDENT BOUNDS ON NON-FACTORIZATION IN 71Ga")
    print("=" * 78)

    # -----------------------------------------------------------------------
    # SECTION 1: Exact Wigner-Eckart Spectral Norm Verification
    # -----------------------------------------------------------------------
    print("\n[1] WIGNER-ECKART SPECTRAL NORM & SHARPNESS PROOF")
    sigma = {
        +1: -np.sqrt(2.0) * np.array([[0, 1], [0, 0]], dtype=complex),
         0:  np.array([[1, 0], [0, -1]], dtype=complex),
        -1:  np.sqrt(2.0) * np.array([[0, 0], [1, 0]], dtype=complex),
    }
    # Free neutron (1/2 -> 1/2)
    CG_half = {(1, 0, 1): -np.sqrt(1/3), (-1, 1, 1): np.sqrt(2/3),
               (1, -1, -1): -np.sqrt(2/3), (-1, 0, -1): np.sqrt(1/3)}
    W_half = np.zeros((4, 4), dtype=complex)
    for imf, mf in enumerate([1, -1]):
        for imi, mi in enumerate([1, -1]):
            for mu in [-1, 0, 1]:
                c = CG_half.get((mi, mu, mf), 0.0)
                if c != 0.0:
                    for sp in range(2):
                        for sn in range(2):
                            W_half[2*imf + sp, 2*imi + sn] += (c / np.sqrt(2.0)) * sigma[mu][sp, sn]
    c_half = np.linalg.svd(W_half, compute_uv=False)[0] * np.sqrt(2.0 * 2.0)
    assert abs(c_half - np.sqrt(6.0)) < 1e-12

    # 71Ga(3/2-) -> 71Ge(1/2-)
    CG_ga = {(3, -1, 1): np.sqrt(1/2), (1, 0, 1): -np.sqrt(1/3), (-1, 1, 1): np.sqrt(1/6),
             (1, -1, -1): np.sqrt(1/6), (-1, 0, -1): -np.sqrt(1/3), (-3, 1, -1): np.sqrt(1/2)}
    W_ga = np.zeros((4, 8), dtype=complex)
    for imf, mf in enumerate([1, -1]):
        for imi, mi in enumerate([3, 1, -1, -3]):
            for mu in [-1, 0, 1]:
                c = CG_ga.get((mi, mu, mf), 0.0)
                if c != 0.0:
                    for sp in range(2):
                        for sn in range(2):
                            W_ga[2*imf + sp, 2*imi + sn] += (c / np.sqrt(2.0)) * sigma[mu][sp, sn]
    s_ga = np.linalg.svd(W_ga, compute_uv=False)
    c_ga = s_ga[0] * np.sqrt(2.0 * 4.0)
    assert abs(s_ga[0] - np.sqrt(2.0 / 3.0)) < 1e-12
    assert abs(c_ga - 4.0 / np.sqrt(3.0)) < 1e-12
    print(f"  Free neutron (1/2->1/2): ||W||_op*sqrt(4) = {c_half:.10f} == sqrt(6) = {np.sqrt(6.0):.10f}")
    print(f"  71Ga->71Ge   (3/2->1/2): ||W||_op = {s_ga[0]:.10f} (sqrt(2/3)), "
          f"||W||_op*sqrt(8) = {c_ga:.10f} == 4/sqrt(3) = {4.0/np.sqrt(3.0):.10f}")
    print(f"  Sharpness: single-particle |<p1/2 || sigma || p3/2>| = 4/sqrt(3) = {4.0/np.sqrt(3.0):.10f} (EXACT)")

    # -----------------------------------------------------------------------
    # SECTION 2: Self-Consistent DHFS Solver & Benchmark vs 2507.13103 / 2512.20560 / 2608.00120
    # -----------------------------------------------------------------------
    print("\n[2] SELF-CONSISTENT DHFS SOLVER (71Ge, C_ex=1.25) & BENCHMARKS")
    r_grid, u_grid, V_dhfs, rho_ch_g, R_ch, energies, states, n_it, diff = run_dhfs(C_ex=1.25, N_u=700)
    V_spline = CubicSpline(u_grid, V_dhfs)
    P1s, Q1s = states['1s1/2']
    d1s_nat = ((P1s / r_grid)**2 + (Q1s / r_grid)**2) * LAM_C**3
    d1s_0 = float(d1s_nat[0])
    d1s_520 = float(np.interp(5.20, r_grid, d1s_nat))
    d1s_avg = float(np.trapezoid(4.0 * np.pi * r_grid**2 * rho_ch_g * d1s_nat * r_grid, u_grid) / Z_GE)
    assert abs(R_ch - 4.032) < 0.002
    assert abs(d1s_0 - 0.0692) < 0.0003
    assert abs(d1s_520 - 0.0674) < 0.0003
    assert abs(d1s_avg - 0.0681) < 0.0002
    print(f"  DHFS converged in {n_it} iters (diff={diff:.2e}), R_ch={R_ch:.4f} fm, V_DHFS(0)={V_dhfs[0]:.4f} MeV")
    print(f"  1s density 4pi|psi_1s|^2 [(m_e c/hbar)^3]: r=0: {d1s_0:.4f} (ref 0.0692), "
          f"r=5.20 fm: {d1s_520:.4f} (ref 0.0674), avg: {d1s_avg:.4f} (ref 0.0681)")

    r_ev = np.concatenate([[1e-4], np.linspace(0.01, 40.0, 4000)])
    def get_bound(orb):
        P, Q = states[orb]
        g = np.interp(r_ev, r_grid, P / r_grid) * (HBARC**1.5) / np.sqrt(4.0 * np.pi)
        f = np.interp(r_ev, r_grid, Q / r_grid) * (HBARC**1.5) / np.sqrt(4.0 * np.pi)
        return g, f

    g1s_MeV, f1s_MeV = get_bound('1s1/2')
    q_ec = E_NU_1S / HBARC
    K_ec = g1s_MeV * spherical_jn(0, q_ec * r_ev) + (1.0 / 3.0) * f1s_MeV * spherical_jn(1, q_ec * r_ev)
    K_ec_tilde = K_ec / K_ec[0]

    lam_exp = np.log(2.0) * HBAR_S / (T12_EXP * DAY_S)
    pref_ec = ((GF**2 * VUD**2 * GA**2) / (np.pi * 2.0)) * (E_NU_1S**2) * (1.0 + EPS_O_1S) * (1.0 + PL_PK + PM_PK) * (1.0 + EPS_Q_EC)
    H_ec_exp = np.sqrt(lam_exp / pref_ec)
    H0_exp = H_ec_exp / K_ec[0]

    pref_ibd = ((GF**2 * VUD**2 * GA**2) / (np.pi * 4.0)) * MEV2_TO_1E45CM2
    def build_source_kernels(lines):
        out = []
        for (Enu, br, Ee, w_wm, w_rad) in lines:
            p_e = np.sqrt(Ee**2 - ME**2)
            q = Enu / HBARC
            gm1, fm1 = solve_continuum(Ee, -1, r_ev, r_grid, V_spline, V_dhfs[0])
            gp1, fp1 = solve_continuum(Ee, +1, r_ev, r_grid, V_spline, V_dhfs[0])
            j0, j1 = spherical_jn(0, q * r_ev), spherical_jn(1, q * r_ev)
            K1 = gm1 * j0 + (1.0 / 3.0) * fm1 * j1
            K2 = fp1 * j0 - (1.0 / 3.0) * gp1 * j1
            out.append((pref_ibd * p_e * Ee * br * w_wm * w_rad, K1, K2, gm1, fp1, Enu, Ee))
        return out

    cr_kerns = build_source_kernels(CR51_LINES)
    ar_kerns = build_source_kernels(AR37_LINES)

    # Check Fermi function and kernel difference on main 51Cr line (746.5 keV, E_e = 1.025 MeV)
    _, K1_cr0, K2_cr0, gm1_cr0, fp1_cr0, _, _ = cr_kerns[2]
    F0_cr = float(gm1_cr0[0]**2 + fp1_cr0[0]**2)
    F52_cr = float(np.interp(5.205, r_ev, gm1_cr0**2 + fp1_cr0**2))
    dK1_52 = float(np.interp(5.205, r_ev, K1_cr0 / K1_cr0[0] - K_ec_tilde))
    dK2_52 = float(np.interp(5.205, r_ev, K2_cr0 / K2_cr0[0] - K_ec_tilde))
    Kec_52 = float(np.interp(5.205, r_ev, K_ec_tilde))
    cancel_frac = 1.0 - abs(dK1_52) / (1.0 - Kec_52)
    assert abs(F0_cr - 2.786) < 0.01
    assert abs(dK1_52 - (-1.713e-3)) < 2e-5
    print(f"  51Cr (746.5 keV): F(0)={F0_cr:.4f} (ref 2.786), F(5.205 fm)={F52_cr:.4f}")
    print(f"  Dirac cancellation at R_box=5.205 fm: 1-K_ec~={1.0-Kec_52:.6f}, "
          f"dK1={dK1_52:+.6e}, dK2={dK2_52:+.6e} ({cancel_frac*100:.1f}% cancellation!)")

    # 2512.20560 transition densities
    C_2pf_raw = make_2pf_rad(r_ev, 1.0, 4.032, a=0.52)
    C_2pf = C_2pf_raw * (H_ec_exp / np.trapezoid(C_2pf_raw * K_ec, r_ev))
    models = {
        "2pF": C_2pf,
        "SG":  4.0 * np.pi * r_ev**2 * (0.00094 * np.exp(-(r_ev + 0.005)**2 / (2.0 * 3.42**2))),
        "DG":  4.0 * np.pi * r_ev**2 * (-0.0231 * np.exp(-(r_ev - 2.16)**2 / (2.0 * 3.5119**2))
                                        + 0.0802 * np.exp(-(r_ev - 2.16)**2 / (2.0 * 1.855**2))),
        "mDG": 4.0 * np.pi * r_ev**2 * (-0.1498 * r_ev * np.exp(-(r_ev - 2.6192)**2 / (2.0 * 1.192**2))
                                        + 0.3462 * r_ev**2 * np.exp(-(r_ev - 0.466405)**2 / (2.0 * 1.3793**2))),
        "mTG": 4.0 * np.pi * r_ev**2 * (3.514009 * r_ev * np.exp(-(r_ev - 0.0029)**2 / (2.0 * 1.9457**2))
                                        + 4.53567 * r_ev**2 * np.exp(-(r_ev - 0.8595)**2 / (2.0 * 1.3809**2))
                                        - 1.5007 * r_ev**3 * np.exp(-(r_ev - 1.513)**2 / (2.0 * 1.14085**2))),
    }

    def eval_sig(C, kerns):
        return sum(c * (np.trapezoid(C * K1, r_ev)**2 + np.trapezoid(C * K2, r_ev)**2) for (c, K1, K2, *_) in kerns)

    def eval_t12(C):
        H = np.trapezoid(C * K_ec, r_ev)
        return (np.log(2.0) * HBAR_S / (pref_ec * H**2)) / DAY_S

    sig_cr_ref = eval_sig(C_2pf, cr_kerns)
    sig_ar_ref = eval_sig(C_2pf, ar_kerns)
    assert abs(sig_cr_ref - 5.28) < 0.02
    assert abs(sig_ar_ref - 6.32) < 0.02
    print(f"  2pF reference (exact t1/2=11.465 d): sigma_Cr={sig_cr_ref:.4f} (ref 5.28), sigma_Ar={sig_ar_ref:.4f} (ref 6.32)")
    print("  Reproduction of 2512.20560 Table I & 2611.09788 Table I:")
    for name in ["SG", "DG", "mDG", "mTG"]:
        C = models[name]
        s_cr = eval_sig(C, cr_kerns)
        s_ar = eval_sig(C, ar_kerns)
        t12 = eval_t12(C)
        M_gt = np.trapezoid(C, r_ev)
        B_bare = 0.25 * M_gt**2
        L1 = np.trapezoid(np.abs(C), r_ev)
        print(f"    {name:3s}: Cr={s_cr:5.2f}, Ar={s_ar:5.2f}, t1/2={t12:6.3f} d | "
              f"M_GT={M_gt:+.4f}, B_GT^bare={B_bare:.4f}, int|C|={L1:8.3f}")

    # -----------------------------------------------------------------------
    # SECTION 3: Direct Pointwise Quantum-Mechanical Bound Violation
    # -----------------------------------------------------------------------
    print("\n[3] POINTWISE QUANTUM-MECHANICAL BOUND VIOLATION (|C(r)| <= B_QM(r))")
    rho_p_ge = make_2pf_rad(r_ev, float(Z_GE), 3.957)
    rho_p_ga = make_2pf_rad(r_ev, float(Z_GA), 3.940)
    rho_n_ga = make_2pf_rad(r_ev, float(N_GA), 4.157)
    B_QM = (4.0 / np.sqrt(3.0)) * np.sqrt(rho_p_ge * rho_n_ga)
    L1_B = float(np.trapezoid(B_QM, r_ev))
    m6 = (r_ev >= 0.2) & (r_ev <= 6.0)
    m10 = (r_ev >= 0.2) & (r_ev <= 10.0)
    for name in ["2pF", "SG", "DG", "mDG", "mTG"]:
        C = models[name]
        r6 = np.abs(C[m6]) / B_QM[m6]
        r10 = np.abs(C[m10]) / B_QM[m10]
        i6, i10 = int(np.argmax(r6)), int(np.argmax(r10))
        L1 = float(np.trapezoid(np.abs(C), r_ev))
        exc = float(np.trapezoid(np.maximum(0.0, np.abs(C) - B_QM), r_ev))
        print(f"  {name:3s}: int|C|={L1:8.3f} (B_QM={L1_B:.2f}, excess={exc:8.3f}) | "
              f"max_(r<=6)|C|/B_QM={r6[i6]:6.3f} (r={r_ev[m6][i6]:.2f} fm) | "
              f"max_(r<=10)|C|/B_QM={r10[i10]:7.2f} (r={r_ev[m10][i10]:.2f} fm)")
    assert np.max(np.abs(models['mDG'][m6]) / B_QM[m6]) > 2.7
    assert np.max(np.abs(models['mTG'][m6]) / B_QM[m6]) > 44.0
    assert np.max(np.abs(models['DG'][m10]) / B_QM[m10]) > 300.0

    # -----------------------------------------------------------------------
    # SECTION 4: Certified Global Lower Bounds (All Tiers) + Primal-Dual Proof
    # -----------------------------------------------------------------------
    print("\n[4] CERTIFIED NONLINEAR MULTI-LINE GLOBAL LOWER BOUNDS (AT t1/2=11.465 d)")
    K_u_cr = sum(c * ((np.trapezoid(C_2pf * K1, r_ev) / np.sqrt(sig_cr_ref)) * K1
                      + (np.trapezoid(C_2pf * K2, r_ev) / np.sqrt(sig_cr_ref)) * K2)
                 for (c, K1, K2, *_) in cr_kerns)
    K_u_ar = sum(c * ((np.trapezoid(C_2pf * K1, r_ev) / np.sqrt(sig_ar_ref)) * K1
                      + (np.trapezoid(C_2pf * K2, r_ev) / np.sqrt(sig_ar_ref)) * K2)
                 for (c, K1, K2, *_) in ar_kerns)
    # Verify exact Cauchy-Schwarz normalization of K_u
    norm_u_cr = sum(c * ((np.trapezoid(C_2pf * K1, r_ev) / np.sqrt(sig_cr_ref))**2
                         + (np.trapezoid(C_2pf * K2, r_ev) / np.sqrt(sig_cr_ref))**2)
                    for (c, K1, K2, *_) in cr_kerns)
    assert abs(norm_u_cr - 1.0) < 1e-12

    def dual_lb_box(K_u, sref, B_r, M_max=None):
        mu0 = np.sqrt(sref) / H_ec_exp
        if M_max is None:
            res = minimize_scalar(
                lambda mu: -(mu * H_ec_exp - np.trapezoid(np.abs(K_u - mu * K_ec) * B_r, r_ev)),
                bounds=(0.5 * mu0, 1.5 * mu0), method='bounded'
            )
            return (-res.fun)**2, res.x, 0.0
        best_v, best_p = 0.0, (mu0, 0.0)
        for nu0 in [-0.2, -0.05, 0.0, 0.05, 0.2]:
            res = minimize(
                lambda p: -(p[0] * H_ec_exp - abs(p[1]) * M_max - np.trapezoid(np.abs(K_u - p[0] * K_ec - p[1]) * B_r, r_ev)),
                [mu0, nu0], method='Nelder-Mead', options={'xatol': 1e-10, 'fatol': 1e-12, 'maxiter': 5000}
            )
            if -res.fun > best_v:
                best_v, best_p = -res.fun, res.x
        return max(0.0, best_v)**2, best_p[0], best_p[1]

    def dual_lb_l2(K_u, sref, rho_w, prefac, M_max=None):
        mu0 = np.sqrt(sref) / H_ec_exp
        if M_max is None:
            res = minimize_scalar(
                lambda mu: -(mu * H_ec_exp - np.sqrt(prefac * max(0.0, float(np.trapezoid((K_u - mu * K_ec)**2 * rho_w, r_ev))))),
                bounds=(0.5 * mu0, 1.5 * mu0), method='bounded'
            )
            return (-res.fun)**2
        best_v = 0.0
        for nu0 in [-0.2, -0.05, 0.0, 0.05, 0.2]:
            res = minimize(
                lambda p: -(p[0] * H_ec_exp - abs(p[1]) * M_max
                            - np.sqrt(prefac * max(0.0, float(np.trapezoid((K_u - p[0] * K_ec - p[1])**2 * rho_w, r_ev))))),
                [mu0, nu0], method='Nelder-Mead', options={'xatol': 1e-10, 'fatol': 1e-12, 'maxiter': 5000}
            )
            if -res.fun > best_v:
                best_v = -res.fun
        return max(0.0, best_v)**2

    # Compute all tiers
    lb_1a_cr = dual_lb_l2(K_u_cr, sig_cr_ref, rho_p_ge, (16.0 / 3.0) * float(N_GA))
    lb_1a_ar = dual_lb_l2(K_u_ar, sig_ar_ref, rho_p_ge, (16.0 / 3.0) * float(N_GA))

    lb_1b_cr, mu_1b, _ = dual_lb_box(K_u_cr, sig_cr_ref, B_QM)
    lb_1b_ar, _, _ = dual_lb_box(K_u_ar, sig_ar_ref, B_QM)

    B_skin05 = (4.0 / np.sqrt(3.0)) * np.sqrt(make_2pf_rad(r_ev, 32.0, 4.032) * make_2pf_rad(r_ev, 40.0, 4.532))
    lb_1b50_cr, _, _ = dual_lb_box(K_u_cr, sig_cr_ref, B_skin05)
    lb_1b50_ar, _, _ = dual_lb_box(K_u_ar, sig_ar_ref, B_skin05)

    lb_2a_cr = dual_lb_l2(K_u_cr, sig_cr_ref, rho_n_ga, 12.0)
    lb_2a_ar = dual_lb_l2(K_u_ar, sig_ar_ref, rho_n_ga, 12.0)

    lb_2b_cr = dual_lb_l2(K_u_cr, sig_cr_ref, rho_n_ga - rho_p_ga, 12.0)
    lb_2b_ar = dual_lb_l2(K_u_ar, sig_ar_ref, rho_n_ga - rho_p_ga, 12.0)

    B_val = (4.0 / np.sqrt(3.0)) * np.sqrt((4.0 / 32.0) * rho_p_ge * (12.0 / 40.0) * rho_n_ga)
    lb_3_cr, _, _ = dual_lb_box(K_u_cr, sig_cr_ref, B_val)
    lb_3_ar, _, _ = dual_lb_box(K_u_ar, sig_ar_ref, B_val)

    lb_4_1s_cr, _, _ = dual_lb_box(K_u_cr, sig_cr_ref, B_QM, M_max=0.62)
    lb_4_1s_ar, _, _ = dual_lb_box(K_u_ar, sig_ar_ref, B_QM, M_max=0.62)
    lb_4_2s_cr, _, _ = dual_lb_box(K_u_cr, sig_cr_ref, B_QM, M_max=0.66)
    lb_4_2s_ar, _, _ = dual_lb_box(K_u_ar, sig_ar_ref, B_QM, M_max=0.66)
    lb_4_nf_cr = dual_lb_l2(K_u_cr, sig_cr_ref, rho_p_ge, (16.0 / 3.0) * float(N_GA), M_max=0.66)
    lb_4_nf_ar = dual_lb_l2(K_u_ar, sig_ar_ref, rho_p_ge, (16.0 / 3.0) * float(N_GA), M_max=0.66)

    tiers = [
        ("Tier 1a: All-nucleon, neutron-dist-FREE",            lb_1a_cr,   lb_1a_ar),
        ("Tier 1b: All-nucleon (Rp=3.957, Rn=4.157)",         lb_1b_cr,   lb_1b_ar),
        ("Tier 1b': All-nucleon extreme skin (0.50 fm)",      lb_1b50_cr, lb_1b50_ar),
        ("Tier 2a: Weighted Ikeda (any Slater det / MF)",     lb_2a_cr,   lb_2a_ar),
        ("Tier 2b: Pauli-blocked Ikeda (S^+=0)",              lb_2b_cr,   lb_2b_ar),
        ("Tier 3:  Active fpg valence (Zv=4, Nv=12)",         lb_3_cr,    lb_3_ar),
        ("Tier 4a: All-nucleon + (p,n) 1sig (|M|<=0.62)",     lb_4_1s_cr, lb_4_1s_ar),
        ("Tier 4b: All-nucleon + (p,n) 2sig (|M|<=0.66)",     lb_4_2s_cr, lb_4_2s_ar),
        ("Tier 4c: Neutron-FREE + (p,n) 2sig (|M|<=0.66)",    lb_4_nf_cr, lb_4_nf_ar),
    ]
    for lbl, s_cr, s_ar in tiers:
        print(f"  {lbl:48s} | Cr>={s_cr:.4f} (drop<={(1-s_cr/sig_cr_ref)*100:5.2f}%) "
              f"| Ar>={s_ar:.4f} (drop<={(1-s_ar/sig_ar_ref)*100:5.2f}%)")

    # Strong duality check: explicit bang-bang primal extremizer for Tier 1b
    r_sw = brentq(lambda rsw: np.trapezoid(K_ec * B_QM * np.where(r_ev < rsw, -1.0, 1.0), r_ev) - H_ec_exp, 1.0, 8.0)
    C_bang = B_QM * np.where(r_ev < r_sw, -1.0, 1.0)
    idx_sw = int(np.searchsorted(r_ev, r_sw))
    rem = H_ec_exp - np.trapezoid(K_ec * C_bang, r_ev)
    C_bang[idx_sw] += rem / (K_ec[idx_sw] * 0.5 * (r_ev[idx_sw + 1] - r_ev[idx_sw - 1]))
    primal_1b = eval_sig(C_bang, cr_kerns)
    gap_1b = (primal_1b - lb_1b_cr) / lb_1b_cr
    assert 0.0 <= gap_1b < 2e-4
    print(f"  Strong duality (Tier 1b): r_sw={r_sw:.4f} fm, dual={lb_1b_cr:.6f}, primal={primal_1b:.6f}, "
          f"gap={gap_1b:.2e}, B_GT^bare(bang)={0.25*np.trapezoid(C_bang, r_ev)**2:.4f}")

    # EC nuisance sensitivity (+-0.86% on EC rate)
    H_m = H_ec_exp * np.sqrt(1.0 - 0.0086)
    H_p = H_ec_exp * np.sqrt(1.0 + 0.0086)
    mu0 = np.sqrt(sig_cr_ref) / H_ec_exp
    lb_m = (-minimize_scalar(lambda mu: -(mu * H_m - np.trapezoid(np.abs(K_u_cr - mu * K_ec) * B_QM, r_ev)),
                             bounds=(0.5 * mu0, 1.5 * mu0), method='bounded').fun)**2
    lb_p = (-minimize_scalar(lambda mu: -(mu * H_p - np.trapezoid(np.abs(K_u_cr - mu * K_ec) * B_QM, r_ev)),
                             bounds=(0.5 * mu0, 1.5 * mu0), method='bounded').fun)**2
    print(f"  EC nuisance (+-0.86%) on Tier 1b: Cr >= [{lb_m:.4f}, {lb_p:.4f}] (max drop <= {(1-lb_m/sig_cr_ref)*100:.2f}%)")

    # -----------------------------------------------------------------------
    # SECTION 5: Universal L1 Support-Radius Lower Bound (including 2BC)
    # -----------------------------------------------------------------------
    print("\n[5] UNIVERSAL L1 SUPPORT-RADIUS LOWER BOUND (ARBITRARY 1BC + 2BC CURRENTS)")
    # Dual of min { int_0^R |C| dr : <K_ec, C> = H_ec_exp, <K_u_cr, C> <= sqrt(sig_target) }
    # = max_{u>=0, v} (v * H_ec_exp - u * sqrt(sig_target)) s.t. |v*K_ec(r) - u*K_u_cr(r)| <= 1 on [0, R]
    sig_cent = 4.44
    sig_1s = 4.44 + 0.33
    ts = np.linspace(0.85 * mu0, 1.15 * mu0, 4001)
    for R_cut in [5.2, 6.0, 7.0, 8.0, 10.0, 12.0, 15.0, 20.0]:
        mask = r_ev <= R_cut
        ke_m, ku_m = K_ec[mask], K_u_cr[mask]
        # Set v = t * u (u > 0): max_t (t * H_ec_exp - sqrt(sig_tgt)) / max_{r<=R} |t*K_ec - K_u|
        denoms = np.max(np.abs(ts[:, None] * ke_m[None, :] - ku_m[None, :]), axis=1)
        L1_c = float(np.max((ts * H_ec_exp - np.sqrt(sig_cent)) / denoms))
        L1_1 = float(np.max((ts * H_ec_exp - np.sqrt(sig_1s)) / denoms))
        print(f"  R_cut={R_cut:4.1f} fm: min int|C|dr >= {L1_c:6.2f} ({L1_c/H0_exp:5.1f}x H0, central 4.44), "
              f">= {L1_1:6.2f} (1sig 4.77)")
    assert L1_c > 7.5  # at R_cut=20 fm

    # -----------------------------------------------------------------------
    # SECTION 6: (p,n) Self-Consistency (PWIA + DWIA) & EC L/K, M/K Ratios
    # -----------------------------------------------------------------------
    print("\n[6] (p,n) NORMALIZATION SELF-CONSISTENCY (PWIA & DWIA) + EC CAPTURE RATIOS")
    rho_A = make_2pf_rad(r_ev, 71.0, 4.07) / (4.0 * np.pi * r_ev**2)
    rho_A_norm = rho_A / rho_A[0]
    for albl, alpha_abs in [("PWIA (0% atten)", 0.0), ("Mild DWIA (10%)", 0.105),
                            ("Moderate DWIA (30%)", 0.357), ("Realistic DWIA (70%)", 1.204)]:
        w_raw = np.exp(-alpha_abs * rho_A_norm)
        w_ias = np.trapezoid(w_raw * (rho_n_ga - rho_p_ga), r_ev) / np.trapezoid(rho_n_ga - rho_p_ga, r_ev)
        w_eff = w_raw / w_ias
        vals = {nm: 0.25 * (np.trapezoid(w_eff * C, r_ev)**2) for nm, C in models.items()}
        print(f"  {albl:22s}: 2pF={vals['2pF']:.4f}, SG={vals['SG']:.4f}, "
              f"DG={vals['DG']:7.3f}, mDG={vals['mDG']:7.3f}, mTG={vals['mTG']:9.2f}")

    # EC L/K and M/K ratios (reproducing 2608.00120 Table III and extending to mTG)
    shells = {
        'K':  ('1s1/2', -1, 0.222103, 0.9901 * 1.0013),
        'L1': ('2s1/2', -1, 0.231171, 1.0813 * 1.0067),
        'L2': ('2p1/2', +1, 0.231327, 0.9806 * 1.0055),
        'M1': ('3s1/2', -1, 0.232310, 1.217  * 1.0157),
        'M2': ('3p1/2', +1, 0.232366, 1.103  * 1.0156),
    }
    ec_k = {}
    for sn, (orb, kap, enu, bs) in shells.items():
        g, f = get_bound(orb)
        q = enu / HBARC
        j0, j1 = spherical_jn(0, q * r_ev), spherical_jn(1, q * r_ev)
        K = g * j0 + (1.0 / 3.0) * f * j1 if kap == -1 else -f * j0 + (1.0 / 3.0) * g * j1
        ec_k[sn] = (enu, bs, K)
    print("  EC capture ratios (2608.00120 Table III + new mTG):")
    for nm in ["2pF", "DG", "mDG", "mTG"]:
        C = models[nm]
        rt = {sn: (enu**2) * (np.trapezoid(C * K, r_ev)**2) * bs for sn, (enu, bs, K) in ec_k.items()}
        LK = (rt['L1'] + rt['L2']) / rt['K']
        MK = (rt['M1'] + rt['M2']) / rt['K']
        print(f"    {nm:3s}: L1/K={rt['L1']/rt['K']:.5f}, L2/K={rt['L2']/rt['K']:.6f}, L/K={LK:.5f}, M/K={MK:.5f}")

    # -----------------------------------------------------------------------
    # SECTION 7: Universal Dirac Energy-Scaling Law, Solar Neutrinos & BEST-2
    # -----------------------------------------------------------------------
    print("\n[7] UNIVERSAL DIRAC ENERGY-SCALING LAW, SOLAR NEUTRINOS (2610.22219) & BEST-2")
    E_nodes = np.array([0.234, 0.240, 0.255, 0.280, 0.310, 0.350, 0.3855, 0.4234,
                        0.500, 0.633, 0.7465, 0.8107, 0.8631, 1.050, 1.200, 1.447, 1.497, 1.740])
    H_ec_m = {nm: np.trapezoid(C * K_ec, r_ev) for nm, C in models.items()}
    R_nodes = {nm: [] for nm in models}
    F_2pf_nodes = []
    for Enu in E_nodes:
        Ee = Enu - Q_EC_EFF + ME
        q = Enu / HBARC
        gm1, fm1 = solve_continuum(Ee, -1, r_ev, r_grid, V_spline, V_dhfs[0])
        gp1, fp1 = solve_continuum(Ee, +1, r_ev, r_grid, V_spline, V_dhfs[0])
        j0, j1 = spherical_jn(0, q * r_ev), spherical_jn(1, q * r_ev)
        K1 = gm1 * j0 + (1.0 / 3.0) * fm1 * j1
        K2 = fp1 * j0 - (1.0 / 3.0) * gp1 * j1
        H2_ref = (np.trapezoid(C_2pf * K1, r_ev)**2 + np.trapezoid(C_2pf * K2, r_ev)**2) / (H_ec_m['2pF']**2)
        F_2pf_nodes.append(H2_ref * (H_ec_m['2pF']**2) / (np.trapezoid(C_2pf, r_ev)**2))
        for nm, C in models.items():
            H2 = (np.trapezoid(C * K1, r_ev)**2 + np.trapezoid(C * K2, r_ev)**2) / (H_ec_m[nm]**2)
            R_nodes[nm].append(H2 / H2_ref)
    R_spl = {nm: CubicSpline(E_nodes, R_nodes[nm]) for nm in models}
    F_spl = CubicSpline(E_nodes, F_2pf_nodes)

    E_1s = ME - energies['1s1/2']
    V_eff = float(V_spline(np.log(3.0)))
    def Phi(Enu):
        Ee = Enu - Q_EC_EFF + ME
        return (Ee - E_1s) * (Ee + E_1s - 2.0 * V_eff) + (Enu**2 - E_NU_1S**2)

    Phi_Cr = Phi(0.7465)
    d_mDG = 1.0 - np.sqrt(float(R_spl['mDG'](0.7465)))
    d_DG = 1.0 - np.sqrt(float(R_spl['DG'](0.7465)))
    d_mTG = 1.0 - np.sqrt(float(R_spl['mTG'](0.7465)))
    max_err_low = 0.0
    print(f"  Universal law Phi(E_nu) with V_eff=V_DHFS(3 fm)={V_eff:.3f} MeV, E_1s={E_1s:.5f} MeV:")
    for Enu in [0.255, 0.350, 0.3855, 0.7465, 0.8107, 0.8631, 1.447, 1.497, 1.740]:
        fac = Phi(Enu) / Phi_Cr
        rm_ex, rm_law = float(R_spl['mDG'](Enu)), (1.0 - d_mDG * fac)**2
        rd_ex, rt_ex = float(R_spl['DG'](Enu)), float(R_spl['mTG'](Enu))
        if Enu <= 0.8631:
            max_err_low = max(max_err_low, abs(rm_ex - rm_law))
        print(f"    E_nu={Enu:6.4f} MeV: mDG={rm_ex:.4f} (law {rm_law:.4f}, err {rm_ex-rm_law:+.4f}) | "
              f"DG={rd_ex:.4f} | mTG={rt_ex:.4f}")
    assert max_err_low < 0.001

    # Solar neutrino spectrum integration
    def F0_bp(Z_d, E_pos):
        p_pos = np.sqrt(np.maximum(E_pos**2 - ME**2, 1e-18))
        gam = np.sqrt(1.0 - (ALPHA * Z_d)**2)
        y = -ALPHA * Z_d * E_pos / p_pos
        pR = (p_pos / HBARC) * 2.0
        return (2.0 * pR)**(2.0 * (gam - 1.0)) * np.exp(np.pi * y) * np.abs(gamma(gam + 1j * y))**2

    def beta_avg(W0_th, Z_d, R_fn):
        E_arr = np.linspace(Q_EC_EFF + 1e-5, W0_th - ME - 1e-6, 1000)
        E_pos = W0_th - E_arr
        p_pos = np.sqrt(np.maximum(E_pos**2 - ME**2, 0.0))
        P_sp = p_pos * E_pos * (E_arr**2) * F0_bp(Z_d, E_pos)
        E_e = E_arr - Q_EC_EFF + ME
        p_e = np.sqrt(np.maximum(E_e**2 - ME**2, 0.0))
        w = P_sp * p_e * E_e * F_spl(E_arr)
        den = np.trapezoid(w, E_arr)
        return float(np.trapezoid(w * R_fn(E_arr), E_arr) / den), float(np.trapezoid(w * E_arr, E_arr) / den)

    scale_HR = 5.39 / sig_cr_ref
    M_2pf = float(np.trapezoid(C_2pf, r_ev))
    def sig_gs_hr(Enu):
        Ee = Enu - Q_EC_EFF + ME
        pe = np.sqrt(Ee**2 - ME**2)
        return pref_ibd * pe * Ee * float(F_spl(Enu)) * (M_2pf**2) * scale_HR

    s385, s863, spep, sco = sig_gs_hr(0.3855), sig_gs_hr(0.8631), sig_gs_hr(1.447), sig_gs_hr(1.497)
    den_7be = 0.1044 * s385 * 0.575 + (7.05 - 0.1044 * s385) * 0.555
    f_7be_385 = (0.1044 * s385 * 0.575) / den_7be
    f_7be_863 = (0.8956 * s863 * 0.555) / den_7be
    f_7be_exc = 1.0 - f_7be_385 - f_7be_863
    f_pep_gs = spep / 20.4
    # CNO gs fractions (13N, 15O)
    def gs_beta_cs(W0_th, Z_d):
        Ea = np.linspace(0.001, W0_th - ME - 1e-5, 2000)
        Ep = W0_th - Ea
        pp = np.sqrt(np.maximum(Ep**2 - ME**2, 0.0))
        Psp = pp * Ep * (Ea**2) * F0_bp(Z_d, Ep)
        norm = np.trapezoid(Psp, Ea)
        m = Ea > Q_EC_EFF + 1e-4
        Ee = Ea[m] - Q_EC_EFF + ME
        pe = np.sqrt(Ee**2 - ME**2)
        sig = pref_ibd * pe * Ee * F_spl(Ea[m]) * (M_2pf**2) * scale_HR
        return float(np.trapezoid(Psp[m] * sig, Ea[m]) / norm)

    f_13N_gs = gs_beta_cs(1.1982 + ME, 6) / 6.04
    f_15O_gs = gs_beta_cs(1.7317 + ME, 7) / 11.40
    w_13N = (3.102 * 6.04 * 0.55) / (3.102 * 6.04 * 0.55 + 2.351 * 11.40 * 0.535)
    w_15O = 1.0 - w_13N

    print("  Solar Ga rates [SNU] vs SAGE+GALLEX/GNO (66.1 +- 3.1 SNU; ER26 baseline 67.47+1.42/-1.11):")
    for nm in ["2pF", "SG", "DG", "mDG", "mTG"]:
        Rfn = R_spl[nm]
        r_pp, E_pp = beta_avg(0.42341 + ME, 1, Rfn)
        r_13N, _ = beta_avg(1.1982 + ME, 6, Rfn)
        r_15O, _ = beta_avg(1.7317 + ME, 7, Rfn)
        snu_pp = 40.00 * r_pp
        snu_7be = 18.75 * (f_7be_385 * float(Rfn(0.3855)) + f_7be_863 * float(Rfn(0.8631)) + f_7be_exc)
        snu_pep = 1.55 * (f_pep_gs * float(Rfn(1.447)) + (1.0 - f_pep_gs))
        snu_cno = 3.00 * (w_13N * (f_13N_gs * r_13N + (1.0 - f_13N_gs))
                          + w_15O * (f_15O_gs * r_15O + (1.0 - f_15O_gs)))
        tot_c1 = snu_pp + snu_7be + snu_pep + snu_cno + 4.17
        sig_c = np.sqrt(3.1**2 + (1.42 if 66.1 > tot_c1 else 1.11)**2)
        z_c1 = (66.1 - tot_c1) / sig_c
        # Case 2: (p,n) rescaled to B_GT^bare(gs)
        sc_pn = (np.trapezoid(models[nm], r_ev)**2) / (M_2pf**2)
        tot_c2 = (snu_pp
                  + 18.75 * (f_7be_385 * float(Rfn(0.3855)) + f_7be_863 * float(Rfn(0.8631)) + f_7be_exc * sc_pn)
                  + 1.55 * (f_pep_gs * float(Rfn(1.447)) + (1.0 - f_pep_gs) * sc_pn)
                  + 3.00 * (w_13N * (f_13N_gs * r_13N + (1.0 - f_13N_gs) * sc_pn)
                            + w_15O * (f_15O_gs * r_15O + (1.0 - f_15O_gs) * sc_pn))
                  + 4.17 * sc_pn)
        sig_cr_tot_c2 = eval_sig(models[nm], cr_kerns) + 0.29 * sc_pn
        print(f"    {nm:3s}: Case1(IAS-pn)={tot_c1:5.2f} SNU (r_pp={r_pp:.4f}, {z_c1:+.2f}sig) | "
              f"Case2(gs-pn, {sc_pn:.2f}x): Solar={tot_c2:5.2f} SNU, 51Cr_tot={sig_cr_tot_c2:.2f}")
    z_flat = (66.1 - 0.817 * 67.47) / np.sqrt(3.1**2 + 1.42**2)
    print(f"    Flat-18.3%: {0.817*67.47:5.2f} SNU ({z_flat:+.2f}sig) [vs +1.23 to +1.43sig for exact non-fact!]")

    print(f"  BEST-2 (58Co 1497 keV, 98.8%): R_gs = {float(R_spl['DG'](1.497)):.4f} (DG), "
          f"{float(R_spl['mDG'](1.497)):.4f} (mDG), {float(R_spl['mTG'](1.497)):.4f} (mTG)")

    # -----------------------------------------------------------------------
    # SECTION 8: Residual Global Gallium Anomaly Significance (2507.13103 Table IV)
    # -----------------------------------------------------------------------
    print("\n[8] RESIDUAL GLOBAL GALLIUM ANOMALY SIGNIFICANCE (2507.13103 COVARIANCE)")
    R_gs = np.array([1.049, 0.894, 1.045, 0.875, 0.870, 0.843])
    u_gs = np.array([0.121, 0.121, 0.132, 0.105, 0.032, 0.031])
    c_gs = np.array([0.0, 0.0, 0.0, 0.0, 0.023, 0.027])
    R_pn = np.array([0.994, 0.847, 0.991, 0.824, 0.825, 0.799])
    u_pn = np.array([0.115, 0.115, 0.125, 0.099, 0.031, 0.029])
    c_pn = np.array([0.0, 0.0, 0.0, 0.0, 0.022, 0.025])
    R_ht = np.array([0.966, 0.823, 0.963, 0.798, 0.802, 0.777])
    u_ht = np.array([0.112, 0.112, 0.122, 0.096, 0.030, 0.029])
    c_ht = np.array([0.0, 0.0, 0.0, 0.0, 0.021, 0.025])

    def ga_sig(Rv, uv, cv, dp, dm, sc_cr=1.0, sc_ar=1.0):
        sc = np.array([sc_cr, sc_cr, sc_cr, sc_ar, sc_cr, sc_cr])
        R, u, c = Rv / sc, uv / sc, cv / sc
        Vinv = np.linalg.inv(np.diag(u**2) + np.outer(c, c))
        def c2(Rb):
            return minimize_scalar(
                lambda eta: float((R - eta * Rb) @ Vinv @ (R - eta * Rb))
                            + ((1.0 - eta) / (dp if eta > 1.0 else dm))**2,
                bounds=(0.5, 1.5), method='bounded'
            ).fun
        rm = minimize_scalar(c2, bounds=(0.5, 1.5), method='bounded')
        return rm.x, np.sqrt(max(0.0, c2(1.0) - rm.fun))

    for lbl, r_cr, r_ar in [
        ("Baseline DB (2507.13103)", 1.0, 1.0),
        ("Tier 4b: All-nucleon + (p,n) 2sig", lb_4_2s_cr / sig_cr_ref, lb_4_2s_ar / sig_ar_ref),
        ("Tier 2a: Any Slater det / MF",      lb_2a_cr / sig_cr_ref,   lb_2a_ar / sig_ar_ref),
        ("Tier 3:  Active fpg valence",       lb_3_cr / sig_cr_ref,    lb_3_ar / sig_ar_ref),
        ("Tier 1b: All-nucleon NO (p,n)",     lb_1b_cr / sig_cr_ref,   lb_1b_ar / sig_ar_ref),
    ]:
        Rb_g, ns_g = ga_sig(R_gs, u_gs, c_gs, 0.0114, 0.0114, r_cr, r_ar)
        Rb_p, ns_p = ga_sig(R_pn, u_pn, c_pn, 0.050, 0.013, (1 - 0.0521)*r_cr + 0.0521, (1 - 0.0581)*r_ar + 0.0581)
        Rb_h, ns_h = ga_sig(R_ht, u_ht, c_ht, 0.031, 0.031, (1 - 0.0785)*r_cr + 0.0785, (1 - 0.0880)*r_ar + 0.0880)
        print(f"  {lbl:34s}: GS={Rb_g:.3f} ({ns_g:.2f}sig) | (p,n)={Rb_p:.3f} ({ns_p:.2f}sig) | (3He,t)={Rb_h:.3f} ({ns_h:.2f}sig)")

    # -----------------------------------------------------------------------
    # SECTION 9: Robustness Check (C_ex = 1.0 vs 1.5, Grid Convergence)
    # -----------------------------------------------------------------------
    print("\n[9] ROBUSTNESS CHECKS (C_ex IN [1.0, 1.5] & GRID CONVERGENCE)")
    for cex in [1.0, 1.5]:
        rg, ug, Vt, _, _, _, stc, _, _ = run_dhfs(C_ex=cex, N_u=700)
        Vsp = CubicSpline(ug, Vt)
        P1, Q1 = stc['1s1/2']
        g1 = np.interp(r_ev, rg, P1 / rg) * (HBARC**1.5) / np.sqrt(4.0 * np.pi)
        f1 = np.interp(r_ev, rg, Q1 / rg) * (HBARC**1.5) / np.sqrt(4.0 * np.pi)
        Kec_c = g1 * spherical_jn(0, q_ec * r_ev) + (1.0 / 3.0) * f1 * spherical_jn(1, q_ec * r_ev)
        gm1, fm1 = solve_continuum(1.025, -1, r_ev, rg, Vsp, Vt[0])
        j0, j1 = spherical_jn(0, (0.7465 / HBARC) * r_ev), spherical_jn(1, (0.7465 / HBARC) * r_ev)
        K1 = gm1 * j0 + (1.0 / 3.0) * fm1 * j1
        dk = float(np.interp(5.205, r_ev, K1 / K1[0] - Kec_c / Kec_c[0]))
        rel_diff = abs(dk - dK1_52) / abs(dK1_52)
        assert rel_diff < 3e-4
        print(f"  C_ex={cex:.2f} (N_u=700): dK1(5.205 fm) = {dk:+.6e} (rel diff vs C_ex=1.25: {rel_diff:.2e})")

    # Grid refinement convergence check (N_u=1000 vs N_u=700 at C_ex=1.25)
    rg10, ug10, Vt10, _, _, _, stc10, _, _ = run_dhfs(C_ex=1.25, N_u=1000)
    Vsp10 = CubicSpline(ug10, Vt10)
    P1_10, Q1_10 = stc10['1s1/2']
    g1_10 = np.interp(r_ev, rg10, P1_10 / rg10) * (HBARC**1.5) / np.sqrt(4.0 * np.pi)
    f1_10 = np.interp(r_ev, rg10, Q1_10 / rg10) * (HBARC**1.5) / np.sqrt(4.0 * np.pi)
    Kec_10 = g1_10 * spherical_jn(0, q_ec * r_ev) + (1.0 / 3.0) * f1_10 * spherical_jn(1, q_ec * r_ev)
    gm1_10, fm1_10 = solve_continuum(1.025, -1, r_ev, rg10, Vsp10, Vt10[0])
    j0_10, j1_10 = spherical_jn(0, (0.7465 / HBARC) * r_ev), spherical_jn(1, (0.7465 / HBARC) * r_ev)
    K1_10 = gm1_10 * j0_10 + (1.0 / 3.0) * fm1_10 * j1_10
    dk_10 = float(np.interp(5.205, r_ev, K1_10 / K1_10[0] - Kec_10 / Kec_10[0]))
    rel_grid = abs(dk_10 - dK1_52) / abs(dK1_52)
    assert rel_grid < 3e-3
    print(f"  Grid refinement (N_u=1000 vs 700): dK1(5.205 fm) = {dk_10:+.6e} (rel diff: {rel_grid:.2e})")

    # Check also exact BEST-2 total ratio (f_gs = 0.77 and 0.68) for reproducibility
    r_co_dg, r_co_mdg, r_co_mtg = float(R_spl['DG'](1.497)), float(R_spl['mDG'](1.497)), float(R_spl['mTG'](1.497))
    print(f"  BEST-2 total ratios (f_gs=0.77): DG={0.77*r_co_dg+0.23:.4f}, "
          f"mDG={0.77*r_co_mdg+0.23:.4f}, mTG={0.77*r_co_mtg+0.23:.4f}")

    elapsed = time.time() - T_START
    print(f"\nALL ASSERTIONS PASSED in {elapsed:.2f}s.")


if __name__ == "__main__":
    main()
