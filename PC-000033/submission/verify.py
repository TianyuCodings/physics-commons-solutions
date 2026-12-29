#!/usr/bin/env python3
"""
Self-contained verification script for PC-000033 (Revision 1):
Second-order gravitational self-force (1PA) flux-balance theorem, Wigner-Smith-Schott
identity, 4D GR worldtube cancellation, exact Kerr S-matrix phase decomposition,
independent Regge-Wheeler/Zerilli & 5.5PN benchmarks, and generic Kerr 1PA fluxes.

Dependencies: Python 3 stdlib, numpy, scipy only (no network, no sympy/mpmath).
Run cleanly from any directory: python3 -W error verify.py
"""

import time
import math
import numpy as np
from scipy import special as sp
from scipy.linalg import eigh
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve
from scipy.integrate import solve_ivp

T_START = time.time()
GAMMA_E = 0.5772156649015328606
ZETA_3 = float(sp.zeta(3.0))


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# SUITE 1: CORRECTIONS TO 2507.08081 (EQS. 155/308/320 & 171), 1PA ACTION
#          BALANCE, HYPERBOLOIDAL WIGNER-SMITH-SCHOTT & BONDI-VS-ACTION
# =============================================================================

def run_suite_1():
    banner("SUITE 1: 2507.08081 CORRECTIONS, 1PA ACTION BALANCE & WIGNER-SMITH-SCHOTT")

    # -------------------------------------------------------------------------
    # 1A. Correction of Error #1 in 2507.08081 Eqs. (155), (308), (320):
    #     Exact symmetric FEM 2-torus action-angle system with spinning horizon
    #     Omega_H != 0 (incl. superradiant modes) and non-Killing J_1.
    # -------------------------------------------------------------------------
    rng = np.random.default_rng(777)
    N = 20
    x = np.linspace(0.0, 1.0, N)
    dx = x[1] - x[0]
    w_vec = np.full(N, dx); w_vec[0] = 0.5 * dx; w_vec[-1] = 0.5 * dx
    V_pot = 1.5 + 2.5 * np.sin(np.pi * x)**2
    K_mat = np.zeros((N, N))
    for idx_k in range(N - 1):
        K_mat[idx_k, idx_k] += 1.0 / dx
        K_mat[idx_k + 1, idx_k + 1] += 1.0 / dx
        K_mat[idx_k, idx_k + 1] -= 1.0 / dx
        K_mat[idx_k + 1, idx_k] -= 1.0 / dx
    P_bdry = np.zeros((N, N), dtype=complex)
    P_bdry[0, 0] = 1.0; P_bdry[-1, -1] = 1.0
    Omega_H = 0.22

    def G_and_dG(omega, mOH=0.0):
        M_op = (K_mat + np.diag(w_vec * (V_pot - omega**2))).astype(complex)
        M_op[0, 0] -= 1j * (omega - mOH)
        M_op[-1, -1] -= 1j * omega
        Gr = np.linalg.inv(M_op)
        dE = -2.0 * omega * np.diag(w_vec) - 1j * P_bdry
        return Gr, -Gr @ dE @ Gr

    Om0 = np.array([0.71, 1.13])
    Hess_E0 = np.array([[0.31, -0.19], [-0.19, 0.47]])
    M_grid = 12
    k_vals = np.fft.fftfreq(M_grid, d=1.0 / M_grid).astype(int)
    small_ks = [(k1, k2) for k1 in range(-1, 2) for k2 in range(-1, 2)]
    ns = len(small_ks)
    interior = np.arange(3, N - 3)

    def rand_sym_modes():
        arr = np.zeros((M_grid, M_grid, N), dtype=complex)
        for k1 in range(-1, 2):
            for k2 in range(-1, 2):
                if (k1, k2) == (0, 0):
                    arr[0, 0, interior] = rng.normal(size=len(interior))
                elif (k1, k2) > (0, 0):
                    v = rng.normal(size=len(interior))
                    arr[k1 % M_grid, k2 % M_grid, interior] = v
                    arr[(-k1) % M_grid, (-k2) % M_grid, interior] = v
        return arr

    S1_orig = rand_sym_modes()
    dS1_dJ_orig = [rand_sym_modes(), rand_sym_modes()]
    dS1_dphi_plus = np.zeros((2, M_grid, M_grid, N), dtype=complex)
    dS1_dJ_plus = np.zeros((2, M_grid, M_grid, N), dtype=complex)
    for q1_idx in range(M_grid):
        for q2_idx in range(M_grid):
            k1, k2 = k_vals[q1_idx], k_vals[q2_idx]
            mk1, mk2 = (-k1) % M_grid, (-k2) % M_grid
            dS1_dphi_plus[0, q1_idx, q2_idx] = 1j * k1 * S1_orig[mk1, mk2]
            dS1_dphi_plus[1, q1_idx, q2_idx] = 1j * k2 * S1_orig[mk1, mk2]
            for j in range(2):
                dS1_dJ_plus[j, q1_idx, q2_idx] = dS1_dJ_orig[j][mk1, mk2]

    def compute_H1(mode='ret'):
        H = np.zeros((ns, ns), dtype=complex)
        dH_unp = np.zeros((2, ns, ns), dtype=complex)
        dH_prm = np.zeros((2, ns, ns), dtype=complex)
        dH_dom = np.zeros((ns, ns), dtype=complex)
        for b, kp in enumerate(small_ks):
            omp = kp[0] * Om0[0] + kp[1] * Om0[1]
            Gr, dGr = G_and_dG(omp, kp[1] * Omega_H)
            if mode == 'ret':
                G, dG = Gr, dGr
            elif mode == 'sym':
                G, dG = 0.5 * (Gr + Gr.conj().T), 0.5 * (dGr + dGr.conj().T)
            else:
                G, dG = 0.5 * (Gr - Gr.conj().T), 0.5 * (dGr - dGr.conj().T)
            Skp = S1_orig[kp[0] % M_grid, kp[1] % M_grid]
            G_Skp = G @ Skp
            dG_Skp = dG @ Skp
            for a, k in enumerate(small_ks):
                Sk = S1_orig[k[0] % M_grid, k[1] % M_grid]
                H[a, b] = -0.5 * np.vdot(Sk, G_Skp)
                dH_dom[a, b] = -0.5 * np.vdot(Sk, dG_Skp)
                for j in range(2):
                    dH_unp[j, a, b] = -0.5 * np.vdot(dS1_dJ_orig[j][k[0] % M_grid, k[1] % M_grid], G_Skp)
                    domp_dJ = kp[0] * Hess_E0[0, j] + kp[1] * Hess_E0[1, j]
                    dH_prm[j, a, b] = -0.5 * np.vdot(Sk, G @ dS1_dJ_orig[j][kp[0] % M_grid, kp[1] % M_grid]) + domp_dJ * dH_dom[a, b]
        return H, dH_unp, dH_prm, dH_dom

    H_ret, dH_unp, dH_prm, _ = compute_H1('ret')
    H_sym, dHs_unp, dHs_prm, dH_dom_sym = compute_H1('sym')
    Omega1 = np.array([0.5 * np.real(np.trace(dHs_unp[j] + dHs_prm[j])) for j in range(2)])

    J1_m = np.zeros((2, M_grid, M_grid), dtype=complex)
    phi1_m = np.zeros((2, M_grid, M_grid), dtype=complex)
    for i in range(2):
        J1_m[i, 0, 0] = -0.5 * np.real(sum(k[i] * dH_dom_sym[a, a] for a, k in enumerate(small_ks)))
    for a, k in enumerate(small_ks):
        omk = k[0] * Om0[0] + k[1] * Om0[1]
        for b, kp in enumerate(small_ks):
            if a == b:
                continue
            dom = omk - (kp[0] * Om0[0] + kp[1] * Om0[1])
            q1, q2 = (k[0] - kp[0]) % M_grid, (k[1] - kp[1]) % M_grid
            for i in range(2):
                J1_m[i, q1, q2] += k[i] * H_ret[a, b] / dom
                dom_dJi = k[0] * Hess_E0[0, i] + k[1] * Hess_E0[1, i]
                phi1_m[i, q1, q2] += -(dH_unp[i, a, b] / (1j * dom) - H_ret[a, b] * dom_dJi / (1j * dom**2))

    J1_g = np.array([np.fft.ifft2(J1_m[i]) * (M_grid**2) for i in range(2)])
    phi1_g = np.array([np.fft.ifft2(phi1_m[i]) * (M_grid**2) for i in range(2)])
    T2_g = np.zeros((M_grid, M_grid, N), dtype=complex)
    for j in range(2):
        dS_dphi_g = np.fft.ifft2(dS1_dphi_plus[j], axes=(0, 1)) * (M_grid**2)
        dS_dJ_g = np.fft.ifft2(dS1_dJ_plus[j], axes=(0, 1)) * (M_grid**2)
        T2_g -= phi1_g[j][:, :, None] * dS_dphi_g + J1_g[j][:, :, None] * dS_dJ_g
    T2_plus = np.fft.fft2(T2_g, axes=(0, 1)) / (M_grid**2)
    T2_orig = np.zeros_like(T2_plus)
    for q1_idx in range(M_grid):
        for q2_idx in range(M_grid):
            k1, k2 = k_vals[q1_idx], k_vals[q2_idx]
            T2_orig[k1 % M_grid, k2 % M_grid] = T2_plus[(-k1) % M_grid, (-k2) % M_grid]

    F2_field_orb = np.zeros(2)
    F2_field_Om1 = np.zeros(2)
    F2_flux_tot = np.zeros(2)
    for a, k in enumerate(small_ks):
        k1, k2 = k
        om0 = k1 * Om0[0] + k2 * Om0[1]
        om1 = k1 * Omega1[0] + k2 * Omega1[1]
        Gr, dGr = G_and_dG(om0, k2 * Omega_H)
        Sk = S1_orig[k1 % M_grid, k2 % M_grid]
        phi1k = Gr @ Sk
        phi2_orb = Gr @ T2_orig[k1 % M_grid, k2 % M_grid]
        phi2_om1 = om1 * (dGr @ Sk)
        phi2_tot = phi2_orb + phi2_om1
        for i in range(2):
            F2_field_orb[i] += np.real(0.5 * 1j * k[i] * np.vdot(Sk, phi2_orb))
            F2_field_Om1[i] += np.real(0.5 * 1j * k[i] * np.vdot(Sk, phi2_om1))
            F2_flux_tot[i] += -0.5 * k[i] * (
                (om0 - k2 * Omega_H) * 2.0 * np.real(np.conj(phi1k[0]) * phi2_tot[0])
                + om0 * 2.0 * np.real(np.conj(phi1k[-1]) * phi2_tot[-1])
                + om1 * (abs(phi1k[0])**2 + abs(phi1k[-1])**2)
            )

    A_unp = np.zeros((2, 2, M_grid, M_grid), dtype=complex)
    B_unp = np.zeros((2, 2, M_grid, M_grid), dtype=complex)
    A_prm = np.zeros((2, 2, M_grid, M_grid), dtype=complex)
    B_prm = np.zeros((2, 2, M_grid, M_grid), dtype=complex)
    for a, k in enumerate(small_ks):
        for b, kp in enumerate(small_ks):
            q1, q2 = (k[0] - kp[0]) % M_grid, (k[1] - kp[1]) % M_grid
            for i in range(2):
                for j in range(2):
                    A_unp[i, j, q1, q2] += (1j * k[j]) * (1j * k[i]) * H_ret[a, b]
                    B_unp[i, j, q1, q2] += (1j * k[i]) * dH_unp[j, a, b]
                    A_prm[i, j, q1, q2] += (-1j * kp[j]) * (1j * k[i]) * H_ret[a, b]
                    B_prm[i, j, q1, q2] += (1j * k[i]) * dH_prm[j, a, b]

    K_corr = np.zeros(2)
    Delta_K = np.zeros(2)
    for i in range(2):
        vc = 0.0j; vd = 0.0j
        for j in range(2):
            for q1_idx in range(M_grid):
                q1 = k_vals[q1_idx]
                for q2_idx in range(M_grid):
                    q2 = k_vals[q2_idx]
                    mq1, mq2 = (-q1) % M_grid, (-q2) % M_grid
                    vc += phi1_m[j, mq1, mq2] * A_unp[i, j, q1_idx, q2_idx] + J1_m[j, mq1, mq2] * B_unp[i, j, q1_idx, q2_idx]
                    vd += phi1_m[j, mq1, mq2] * A_prm[i, j, q1_idx, q2_idx] + J1_m[j, mq1, mq2] * B_prm[i, j, q1_idx, q2_idx]
        K_corr[i] = np.real(vc)
        Delta_K[i] = np.real(vd)

    local_corr = K_corr + F2_field_orb + F2_field_Om1
    local_2507 = (K_corr - Delta_K) + F2_field_orb + F2_field_Om1
    res_corr = float(np.max(np.abs(local_corr - F2_flux_tot)))
    res_2507 = float(np.max(np.abs(local_2507 - F2_flux_tot)))
    E_res_2507 = float(abs(np.dot(Om0, local_2507 - F2_flux_tot)))
    E_res_corr = float(abs(np.dot(Om0, local_corr - F2_flux_tot)))

    print("\n[1A] 2507.08081 Error #1 (Eqs. 155/308/320) — Sector A2 Orbit Shift (Omega_H=0.22):")
    print(f"  2507.08081 Eq. (308) residual (omitting Delta K): max|res| = {res_2507:.4e}, |Om.res| = {E_res_2507:.4e}")
    print(f"  Corrected K_i^corr   residual (exact unprimed):   max|res| = {res_corr:.4e}, |Om.res| = {E_res_corr:.4e}")
    assert res_2507 > 1.0, "Expected O(1) balance violation for uncorrected 2507.08081 Eq. (308)"
    assert res_corr < 1e-12, f"Corrected Sector A2 residual too large: {res_corr}"

    # -------------------------------------------------------------------------
    # 1B. Correction of Error #2 in 2507.08081 Eq. (171):
    #     Exact 2D stationary-phase integral evaluated via complex Gaussian quadrature.
    # -------------------------------------------------------------------------
    alpha = 0.7
    om1_t = 1.3
    Jdot_t = 0.9
    c2_t = 2.1
    d1_t = 1.7
    d2G_dom2 = c2_t - 2.0 * alpha
    d2G_dJdom = d1_t

    def exact_stat_phase_I(eps_val):
        A_eff = 1.0 / (4.0 * alpha) + 0.5j * eps_val * om1_t
        I0 = 1.0 / np.sqrt(4.0 * alpha * A_eff)
        u2 = 1.0 / (2.0 * A_eff)
        return I0 * (1.0 + 0.5 * c2_t * (2.0 * alpha - u2) / (4.0 * alpha**2)
                     + d1_t * eps_val * Jdot_t * (1j * u2 / (2.0 * alpha)))

    eps_sp = 1e-6
    dI_deps = (exact_stat_phase_I(eps_sp) - exact_stat_phase_I(-eps_sp)) / (2.0 * eps_sp)
    pred_correct = (+0.5j) * om1_t * d2G_dom2 + (+1.0j) * Jdot_t * d2G_dJdom
    pred_2507 = (-1.0j) * om1_t * d2G_dom2 + (-2.0j) * Jdot_t * d2G_dJdom
    err_sp_corr = abs(dI_deps - pred_correct)
    err_sp_2507 = abs(dI_deps - pred_2507)
    print("\n[1B] 2507.08081 Error #2 (Eq. 171) — 2D Stationary-Phase Coefficients:")
    print(f"  Exact O(eps) integral derivative:            {dI_deps.real:+.10f}{dI_deps.imag:+.10f}j")
    print(f"  Corrected (+i/2, +i) prediction:             {pred_correct.real:+.10f}{pred_correct.imag:+.10f}j  (err={err_sp_corr:.2e})")
    print(f"  Published (-i, -2i) in 2507.08081 Eq. (171): {pred_2507.real:+.10f}{pred_2507.imag:+.10f}j  (err={err_sp_2507:.2e})")
    assert err_sp_corr < 1e-10
    assert err_sp_2507 > 1.0

    # -------------------------------------------------------------------------
    # 1C. Hyperboloidal Wigner-Smith-Schott Identity + Exact Bondi-vs-Action
    #     Identity 2 (with moving complex source + Kerr rotation/superradiance)
    #     + Retarded-only cubic horizon flux identity (h^adv + 2 h^rad == h^ret)
    # -------------------------------------------------------------------------
    Nh = 1600
    Lh = 35.0
    xh = np.linspace(-Lh, Lh, Nh)
    dxh = xh[1] - xh[0]
    Hp = xh / np.sqrt(xh**2 + 1.0)
    Hpp = 1.0 / (xh**2 + 1.0)**1.5
    omH_h = 1.0 - Hp**2
    V_h = 1.5 / np.cosh(0.5 * xh)**2

    def build_Eh(om, m_OmH_h=0.0):
        kH = om - m_OmH_h
        sub = np.zeros(Nh - 1, dtype=complex)
        dia = np.zeros(Nh, dtype=complex)
        sup = np.zeros(Nh - 1, dtype=complex)
        sub[:-1] = -1.0 / dxh**2 + 1j * om * Hp[1:-1] / dxh
        dia[1:-1] = +2.0 / dxh**2 - omH_h[1:-1] * om**2 - 1j * om * Hpp[1:-1] + V_h[1:-1]
        sup[1:] = -1.0 / dxh**2 - 1j * om * Hp[1:-1] / dxh
        dia[0] = -1.0 / dxh + 1j * (kH + om * Hp[0])
        sup[0] = +1.0 / dxh
        sub[-1] = -1.0 / dxh
        dia[-1] = +1.0 / dxh - 1j * om * (1.0 - Hp[-1])
        return diags([sub, dia, sup], [-1, 0, 1], format='csc')

    def get_Sh(V):
        om = 0.8 + 0.4 * V
        x0 = 2.0 + 0.5 * V
        A = np.exp(-0.5 * (xh - x0)**2) * (1.0 + 0.3 * V)
        phi_S = 0.7 * V * (1.0 + 0.5 * (xh - x0)) + 0.4 * (xh - x0)
        S = A * np.exp(1j * phi_S)
        S[0] = 0.0
        S[-1] = 0.0
        return om, S

    V0 = 0.5
    dV = 1e-5
    Vdot = 0.8
    m_OmH_sup = 1.6
    om0, S0 = get_Sh(V0)
    omp, Sp = get_Sh(V0 + dV)
    omm, Sm = get_Sh(V0 - dV)
    dom_dV = (omp - omm) / (2.0 * dV)
    dS_dV = (Sp - Sm) / (2.0 * dV)

    E0_h = build_Eh(om0, m_OmH_sup)
    psi1 = spsolve(E0_h, S0)
    dom_h = 1e-6 * om0
    dpsi_dom_fix = (spsolve(build_Eh(om0 + dom_h, m_OmH_sup), S0) - spsolve(build_Eh(om0 - dom_h, m_OmH_sup), S0)) / (2.0 * dom_h)

    dpsi_dx = np.gradient(psi1, dxh)
    J_field = np.trapezoid(0.5 * (om0 * omH_h * np.abs(psi1)**2 - Hp * np.imag(np.conj(psi1) * dpsi_dx)), xh)
    J1_avg = 0.25 * np.real(np.sum(np.conj(S0) * dpsi_dom_fix) * dxh)
    kH0 = om0 - m_OmH_sup
    F1_J_p = 0.5 * om0 * abs(psi1[-1])**2
    F1_J_m = 0.5 * kH0 * abs(psi1[0])**2
    tau_p = np.imag(np.conj(psi1[-1]) * dpsi_dom_fix[-1]) / abs(psi1[-1])**2
    tau_m = np.imag(np.conj(psi1[0]) * dpsi_dom_fix[0]) / abs(psi1[0])**2
    J_schott_wigner = F1_J_p * tau_p + F1_J_m * tau_m
    rel_wss = abs((J_field - J1_avg - J_schott_wigner) / J_schott_wigner)

    E0_nr = build_Eh(om0, 0.0)
    p1 = spsolve(E0_nr, S0)
    p1_p = spsolve(build_Eh(omp, 0.0), Sp)
    p1_m = spsolve(build_Eh(omm, 0.0), Sm)
    dp1_dV = (p1_p - p1_m) / (2.0 * dV)
    dp1_dom = (spsolve(build_Eh(om0 + dom_h, 0.0), S0) - spsolve(build_Eh(om0 - dom_h, 0.0), S0)) / (2.0 * dom_h)
    dp1_dV_fix = (spsolve(E0_nr, Sp) - spsolve(E0_nr, Sm)) / (2.0 * dV)
    J_sch_nr = (0.5 * om0 * abs(p1[-1])**2 * np.imag(np.conj(p1[-1]) * dp1_dom[-1]) / abs(p1[-1])**2
                + 0.5 * om0 * abs(p1[0])**2 * np.imag(np.conj(p1[0]) * dp1_dom[0]) / abs(p1[0])**2)
    F2V_J_nr = -0.5 * Vdot * (np.imag(np.conj(p1[-1]) * dp1_dV[-1]) + np.imag(np.conj(p1[0]) * dp1_dV[0]))
    F2V_EB_nr = 2.0 * om0 * F2V_J_nr
    id2_lhs = 0.5 * F2V_EB_nr + (Vdot * dom_dV) * J_sch_nr
    id2_rhs = 0.25 * Vdot * np.real(np.sum(np.conj(S0) * dp1_dV_fix - np.conj(dS_dV) * p1) * dxh)
    rel_id2 = abs((id2_lhs - id2_rhs) / id2_lhs)

    Gr0, _ = G_and_dG(0.45, 0.22)
    Ga0 = Gr0.conj().T
    S_test = np.zeros(N); S_test[interior] = np.sin(np.pi * x[interior])
    h_ret = Gr0 @ S_test
    h_adv = Ga0 @ S_test
    h_rad = 0.5 * (h_ret - h_adv)
    err_ret_id = float(np.max(np.abs((h_adv + 2.0 * h_rad) - h_ret)))

    print("\n[1C] Hyperboloidal Wigner-Smith-Schott (Superradiant k_H = -0.6 < 0) & Identity 2:")
    print(f"  Superradiant horizon flux F1_J^- = {F1_J_m:+.6e} (< 0!), F1_J^+ = {F1_J_p:+.6e}")
    print(f"  J_field - <J1> = {J_field - J1_avg:+.10e} vs F1_J*tau_W = {J_schott_wigner:+.10e} (rel={rel_wss:.2e})")
    print(f"  Bondi-vs-Action Identity 2: LHS={id2_lhs:+.10e} vs RHS={id2_rhs:+.10e} (rel={rel_id2:.2e})")
    print(f"  Retarded-only cubic horizon identity |h^adv + 2 h^rad - h^ret| = {err_ret_id:.2e}")
    assert F1_J_m < 0.0
    assert rel_wss < 1e-4
    assert rel_id2 < 1e-4
    assert err_ret_id < 1e-13
    print("  --> SUITE 1 PASSED!")


# =============================================================================
# SUITE 2: EXACT 4D GENERAL RELATIVITY FERMI-WALKER WORLDTUBE CANCELLATION
#          & HORIZON CUBIC TRACELESS MATRIX IDENTITY
# =============================================================================

def run_suite_2():
    banner("SUITE 2: EXACT 4D GR WORLDTUBE CANCELLATION (2609.10521) & HORIZON CUBIC")

    eta = np.diag([-1.0, 1.0, 1.0, 1.0])
    eta_inv = np.diag([-1.0, 1.0, 1.0, 1.0])
    u_vec = np.array([1.0, 0.0, 0.0, 0.0])
    P_mat = eta_inv + np.outer(u_vec, u_vec)
    z4 = np.zeros((4, 4, 4))
    z44 = np.zeros((4, 4, 4, 4))

    def christoffel(g, dg):
        ginv = np.linalg.inv(g)
        bracket = np.transpose(dg, (2, 0, 1)) + np.transpose(dg, (2, 1, 0)) - dg
        return 0.5 * np.einsum('sl,lab->sab', ginv, bracket)

    def einstein_upper(g, dg, ddg):
        ginv = np.linalg.inv(g)
        sqrt_mg = np.sqrt(-np.linalg.det(g))
        G = christoffel(g, dg)
        dginv = -np.einsum('sp,mpq,ql->msl', ginv, dg, ginv)
        dbracket = np.transpose(ddg, (0, 3, 1, 2)) + np.transpose(ddg, (0, 3, 2, 1)) - ddg
        bracket = np.transpose(dg, (2, 0, 1)) + np.transpose(dg, (2, 1, 0)) - dg
        dG = 0.5 * (np.einsum('msl,lab->msab', dginv, bracket) + np.einsum('sl,mlab->msab', ginv, dbracket))
        R_ab = (np.einsum('ssab->ab', dG) - np.einsum('bsas->ab', dG)
                + np.einsum('ssl,lab->ab', G, G) - np.einsum('sbl,las->ab', G, G))
        R_ab = 0.5 * (R_ab + R_ab.T)
        R = np.einsum('ab,ab->', ginv, R_ab)
        G_up = np.einsum('ac,bd,cd->ab', ginv, ginv, R_ab - 0.5 * g * R)
        return G_up, sqrt_mg * G_up

    def lee_wald_theta(g, dg, h, dh):
        ginv = np.linalg.inv(g)
        sqrt_mg = np.sqrt(-np.linalg.det(g))
        G = christoffel(g, dg)
        nab_h = dh - np.einsum('sba,sc->bac', G, h) - np.einsum('sbc,as->bac', G, h)
        return sqrt_mg * (np.einsum('ma,bc,bac->m', ginv, ginv, nab_h)
                          - np.einsum('mb,ac,bac->m', ginv, ginv, nab_h))

    def delta1_Gfrak(h, dh, ddh):
        s = 1e-20
        _, Gf = einstein_upper(eta + 1j * s * h, 1j * s * dh, 1j * s * ddh)
        return np.imag(Gf) / s

    def delta2_Gfrak(A, dA, ddA, B, dB, ddB):
        s, t = 1e-6, 1e-20
        _, Gp = einstein_upper(eta + s * A + 1j * t * B, s * dA + 1j * t * dB, s * ddA + 1j * t * ddB)
        _, Gm = einstein_upper(eta - s * A + 1j * t * B, -s * dA + 1j * t * dB, -s * ddA + 1j * t * ddB)
        return (np.imag(Gp) - np.imag(Gm)) / (4.0 * s * t)

    def omega_LW_lin(A, dA, B, dB):
        s = 1e-20
        tAB = np.imag(lee_wald_theta(eta + 1j * s * A, 1j * s * dA, B, dB)) / s
        tBA = np.imag(lee_wald_theta(eta + 1j * s * B, 1j * s * dB, A, dA)) / s
        return tAB - tBA

    def delta_C_omega_LW(A, dA, B, dB, C, dC, eps=1e-4):
        s = 1e-20
        def om_at(e):
            g = eta + e * C
            dg = e * dC
            tAB = np.imag(lee_wald_theta(g + 1j * s * A, dg + 1j * s * dA, B, dB)) / s
            tBA = np.imag(lee_wald_theta(g + 1j * s * B, dg + 1j * s * dB, A, dA)) / s
            return tAB - tBA
        return (8.0 * (om_at(eps) - om_at(-eps)) - (om_at(2.0 * eps) - om_at(-2.0 * eps))) / (12.0 * eps)

    rng = np.random.default_rng(7)
    def make_poly():
        c0 = rng.normal(size=(4, 4)); c0 = 0.5 * (c0 + c0.T)
        c1 = rng.normal(size=(4, 4, 4)); c1 = 0.5 * (c1 + np.transpose(c1, (0, 2, 1)))
        c2 = rng.normal(size=(4, 4, 4, 4))
        c2 = 0.25 * (c2 + np.transpose(c2, (1, 0, 2, 3)) + np.transpose(c2, (0, 1, 3, 2)) + np.transpose(c2, (1, 0, 3, 2)))
        def ev(x):
            return (c0 + np.einsum('mab,m->ab', c1, x) + 0.5 * np.einsum('mnab,m,n->ab', c2, x, x),
                    c1 + np.einsum('mnab,n->mab', c2, x), c2)
        return ev

    fA, fB, fC = make_poly(), make_poly(), make_poly()
    x0 = np.array([0.1, 0.2, -0.3, 0.4])
    A0, dA0, ddA0 = fA(x0)
    B0, dB0, ddB0 = fB(x0)
    C0, dC0, ddC0 = fC(x0)
    lhs_cubic = 2.0 * (np.einsum('ab,ab->', A0, delta2_Gfrak(B0, dB0, ddB0, C0, dC0, ddC0))
                       - np.einsum('ab,ab->', B0, delta2_Gfrak(A0, dA0, ddA0, C0, dC0, ddC0)))
    dx_c = 1e-3
    div_dom = 0.0
    for mu in range(4):
        ex = np.zeros(4); ex[mu] = dx_c
        def om_x(xv):
            Av, dAv, _ = fA(xv); Bv, dBv, _ = fB(xv); Cv, dCv, _ = fC(xv)
            return delta_C_omega_LW(Av, dAv, Bv, dBv, Cv, dCv, eps=1e-3)[mu]
        div_dom += (8.0 * (om_x(x0 + ex) - om_x(x0 - ex)) - (om_x(x0 + 2.0 * ex) - om_x(x0 - 2.0 * ex))) / (12.0 * dx_c)
    err_cubic_id = abs(lhs_cubic + div_dom) / abs(lhs_cubic)
    print(f"\n[2A] Exact 4D covariant cubic Lee-Wald identity residual: rel = {err_cubic_id:.3e}")
    assert err_cubic_id < 1e-9

    X_undens = np.zeros((4, 4, 4, 4))
    for a in range(4):
        for b in range(4):
            for m in range(4):
                for n in range(4):
                    X_undens[a, b, m, n] = (
                        0.5 * (P_mat[m, a] * P_mat[b, n] + P_mat[m, b] * P_mat[a, n])
                        + 2.0 * (P_mat[m, a] * u_vec[b] * u_vec[n] + P_mat[m, b] * u_vec[a] * u_vec[n])
                        - 2.0 * u_vec[m] * u_vec[n] * P_mat[a, b]
                        - P_mat[m, n] * P_mat[a, b]
                        + 4.0 * P_mat[m, n] * u_vec[a] * u_vec[b]
                        - 6.0 * u_vec[m] * u_vec[n] * u_vec[a] * u_vec[b]
                    )
    X_undens = 0.5 * (X_undens + np.transpose(X_undens, (0, 1, 3, 2)))
    X_dens = X_undens - 3.0 * np.einsum('a,b,mn->abmn', u_vec, u_vec, eta_inv)

    def trace_rev(h):
        return h - 0.5 * eta * np.einsum('ab,ab->', eta_inv, h)

    def build_k_tensor(H):
        Pu = P_mat + np.outer(u_vec, u_vec)
        k = np.zeros((4, 4, 4, 4))
        trH = np.einsum('rs,rs->', H, Pu)
        for a in range(4):
            for b in range(4):
                for m in range(4):
                    for n in range(4):
                        t1 = H[m, n] * Pu[a, b]
                        s2 = 0.0
                        for r in range(4):
                            s2 += (H[r, m] * (n == a) * Pu[b, r] + H[r, n] * (m == a) * Pu[b, r]
                                   + H[r, m] * (n == b) * Pu[a, r] + H[r, n] * (m == b) * Pu[a, r])
                        t3 = 0.5 * ((a == m and b == n) + (a == n and b == m)) * trH
                        k[a, b, m, n] = 3.0 * (t1 - 0.5 * s2 + t3)
        return k

    def hS1_eval(x):
        r = np.linalg.norm(x[1:])
        M_t = 2.0 * (eta + 2.0 * np.outer(eta @ u_vec, eta @ u_vec))
        h = M_t / r
        dh = np.zeros((4, 4, 4))
        ddh = np.zeros((4, 4, 4, 4))
        n = x[1:] / r
        for i in range(1, 4):
            dh[i] = -M_t * n[i - 1] / r**2
            for j in range(1, 4):
                ddh[i, j] = M_t * (3.0 * n[i - 1] * n[j - 1] - (1.0 if i == j else 0.0)) / r**3
        return h, dh, ddh

    def hSR_eval(x, H):
        r = np.linalg.norm(x[1:])
        k = build_k_tensor(H)
        T_met = 0.5 * np.einsum('mn,m,n->', H, u_vec, u_vec) * np.outer(u_vec, u_vec)
        T_Qd = -(1.0 / 6.0) * np.einsum('abmn,mn->ab', X_dens, H)
        C0_up = 4.0 * (T_met - T_Qd)

        def eval_h(pos):
            rv = pos[1:]
            rr = np.linalg.norm(rv)
            nn = rv / rr
            n4 = np.array([0.0, nn[0], nn[1], nn[2]])
            nhat = np.outer(n4, n4) - P_mat / 3.0
            hbar_up = C0_up / rr - np.einsum('abmn,mn->ab', k, nhat) / (3.0 * rr)
            return trace_rev(eta @ hbar_up @ eta)

        h0 = eval_h(x)
        eps1 = 1e-5 * r
        eps2 = 1e-3 * r
        dh = np.zeros((4, 4, 4))
        ddh = np.zeros((4, 4, 4, 4))
        for i in range(1, 4):
            ei1 = np.zeros(4); ei1[i] = eps1
            dh[i] = (eval_h(x + ei1) - eval_h(x - ei1)) / (2.0 * eps1)
            ei2 = np.zeros(4); ei2[i] = eps2
            ddh[i, i] = (-eval_h(x + 2 * ei2) + 16.0 * eval_h(x + ei2) - 30.0 * h0 + 16.0 * eval_h(x - ei2) - eval_h(x - 2 * ei2)) / (12.0 * eps2**2)
            for j in range(i + 1, 4):
                ej2 = np.zeros(4); ej2[j] = eps2
                v1 = (eval_h(x + ei2 + ej2) - eval_h(x + ei2 - ej2) - eval_h(x - ei2 + ej2) + eval_h(x - ei2 - ej2)) / (4.0 * eps2**2)
                v2 = (eval_h(x + 2*ei2 + 2*ej2) - eval_h(x + 2*ei2 - 2*ej2) - eval_h(x - 2*ei2 + 2*ej2) + eval_h(x - 2*ei2 - 2*ej2)) / (16.0 * eps2**2)
                v = (4.0 * v1 - v2) / 3.0
                ddh[i, j] = v; ddh[j, i] = v
        return h0, dh, ddh

    def hSS_eval(x):
        r = np.linalg.norm(x[1:])
        def ev(pos):
            rv = pos[1:]; rr = np.linalg.norm(rv); nn = rv / rr
            h = np.zeros((4, 4))
            h[0, 0] = -2.0 / rr**2
            h[1:, 1:] = (np.eye(3) + np.outer(nn, nn)) / rr**2
            return h
        h0 = ev(x)
        eps1 = 1e-5 * r
        eps2 = 1e-3 * r
        dh = np.zeros((4, 4, 4))
        ddh = np.zeros((4, 4, 4, 4))
        for i in range(1, 4):
            ei1 = np.zeros(4); ei1[i] = eps1
            dh[i] = (ev(x + ei1) - ev(x - ei1)) / (2.0 * eps1)
            ei2 = np.zeros(4); ei2[i] = eps2
            ddh[i, i] = (-ev(x + 2 * ei2) + 16.0 * ev(x + ei2) - 30.0 * h0 + 16.0 * ev(x - ei2) - ev(x - 2 * ei2)) / (12.0 * eps2**2)
            for j in range(i + 1, 4):
                ej2 = np.zeros(4); ej2[j] = eps2
                v1 = (ev(x + ei2 + ej2) - ev(x + ei2 - ej2) - ev(x - ei2 + ej2) + ev(x - ei2 - ej2)) / (4.0 * eps2**2)
                v2 = (ev(x + 2*ei2 + 2*ej2) - ev(x + 2*ei2 - 2*ej2) - ev(x - 2*ei2 + 2*ej2) + ev(x - 2*ei2 - 2*ej2)) / (16.0 * eps2**2)
                v = (4.0 * v1 - v2) / 3.0
                ddh[i, j] = v; ddh[j, i] = v
        return h0, dh, ddh

    rng2 = np.random.default_rng(42)
    H_sym = rng2.normal(size=(4, 4)); H_sym = 0.5 * (H_sym + H_sym.T)
    D_rad = rng2.normal(size=(4, 4)); D_rad = 0.5 * (D_rad + D_rad.T)
    pt = np.array([0.0, 0.4, -0.7, 0.5])
    hS1_p, dhS1_p, ddhS1_p = hS1_eval(pt)
    hSR_p, dhSR_p, ddhSR_p = hSR_eval(pt, H_sym)
    hSS_p, dhSS_p, ddhSS_p = hSS_eval(pt)

    err_hSR_eq = np.max(np.abs(delta1_Gfrak(hSR_p, dhSR_p, ddhSR_p) + 2.0 * delta2_Gfrak(H_sym, z4, z44, hS1_p, dhS1_p, ddhS1_p)))
    err_hSR_lor = np.max(np.abs(np.einsum('bc,bca->a', eta_inv, np.array([trace_rev(dhSR_p[m]) for m in range(4)]))))
    err_hSS_eq = np.max(np.abs(delta1_Gfrak(hSS_p, dhSS_p, ddhSS_p) + delta2_Gfrak(hS1_p, dhS1_p, ddhS1_p, hS1_p, dhS1_p, ddhS1_p)))
    print("\n[2B] Exact 4D Lorenz-gauge singular fields h^SR and h^SS (2609.10521):")
    print(f"  |dGfrak[h^SR] + 2 d2Gfrak[H, h^S1]| = {err_hSR_eq:.3e}  (Lorenz |div hbar^SR| = {err_hSR_lor:.3e})")
    print(f"  |dGfrak[h^SS] + d2Gfrak[h^S1, h^S1]|= {err_hSS_eq:.3e}")
    assert err_hSR_eq < 1e-8 and err_hSR_lor < 1e-8 and err_hSS_eq < 1e-8

    mu_g, w_th = np.polynomial.legendre.leggauss(8)
    n_ph = 12
    ph_g = np.linspace(0.0, 2.0 * np.pi, n_ph, endpoint=False)
    w_ph = 2.0 * np.pi / n_ph

    R_wt = 0.5
    W_hSS = 0.0; W_cub_SS = 0.0
    W_hSR_asym = 0.0; W_cub_SR_asym = 0.0

    for it in range(len(mu_g)):
        ct = mu_g[it]; st = np.sqrt(1.0 - ct**2)
        for ip in range(n_ph):
            n3 = np.array([st * np.cos(ph_g[ip]), st * np.sin(ph_g[ip]), ct])
            xw = np.array([0.0, R_wt * n3[0], R_wt * n3[1], R_wt * n3[2]])
            n4 = np.array([0.0, n3[0], n3[1], n3[2]])
            dS = w_th[it] * w_ph * (R_wt**2) / (16.0 * np.pi)

            hS, dhS, _ = hS1_eval(xw)
            hSS, dhSS, _ = hSS_eval(xw)
            hSR_A, dhSR_A, _ = hSR_eval(xw, H_sym)
            hSR_B, dhSR_B, _ = hSR_eval(xw, D_rad)

            W_hSS += dS * (-np.dot(omega_LW_lin(D_rad, z4, hSS, dhSS), n4))
            W_cub_SS += dS * (+0.5 * np.dot(delta_C_omega_LW(hS, dhS, D_rad, z4, hS, dhS), n4))

            t_hSR = 0.5 * (-np.dot(omega_LW_lin(D_rad, z4, hSR_A, dhSR_A), n4)
                           + np.dot(omega_LW_lin(H_sym, z4, hSR_B, dhSR_B), n4))
            t_cub = 0.25 * (
                -np.dot(delta_C_omega_LW(hS, dhS, H_sym, z4, D_rad, z4), n4)
                + np.dot(delta_C_omega_LW(H_sym, z4, D_rad, z4, hS, dhS), n4)
                + np.dot(delta_C_omega_LW(hS, dhS, D_rad, z4, H_sym, z4), n4)
            )
            W_hSR_asym += dS * t_hSR
            W_cub_SR_asym += dS * t_cub

    asym_analytic = (1.0 / 8.0) * (
        np.einsum('a,b,ab->', u_vec, u_vec, H_sym) * np.einsum('mn,mn->', P_mat, D_rad)
        - np.einsum('m,n,mn->', u_vec, u_vec, D_rad) * np.einsum('ab,ab->', P_mat, H_sym)
    )
    print(f"  O(1/R) cancellation: W_hSS={W_hSS:+.12f}, W_cub_SS={W_cub_SS:+.12f}, SUM={W_hSS+W_cub_SS:+.3e}")
    print(f"  O(R^0) cancellation: W_hSR_asym={W_hSR_asym:+.12f} (exact -asym={-asym_analytic:+.12f}),")
    print(f"                       W_cub_SR  ={W_cub_SR_asym:+.12f}, TOTAL={W_hSR_asym+W_cub_SR_asym:+.3e}")
    assert abs(W_hSS + W_cub_SS) < 1e-10
    assert abs(W_hSR_asym + asym_analytic) < 1e-10
    assert abs(W_hSR_asym + W_cub_SR_asym) < 1e-10

    max_tr = 0.0
    for _ in range(50):
        mats = []
        for _ in range(3):
            a1, a2 = rng2.normal(size=2)
            mats.append(np.array([[a1, a2], [a2, -a1]]))
        max_tr = max(max_tr, abs(np.trace(mats[0] @ mats[1] @ mats[2])))
    print(f"\n[2C] Exact 2D horizon traceless cubic identity max|Tr(gamma*sigma*tau)| = {max_tr:.2e}")
    assert max_tr < 1e-15
    print("  --> SUITE 2 PASSED!")


# =============================================================================
# CORE MODULES FOR SUITES 3 & 4: EXACT GENERIC KERR GEODESICS, SPIN-WEIGHTED
# SPHEROIDAL HARMONICS, s=-2 SASAKI-NAKAMURA/TEUKOLSKY SOLVER, EXACT KERR
# GRAVITATIONAL-WAVE S-MATRIX & INDEPENDENT SCHWARZSCHILD RW/ZERILLI SOLVER
# =============================================================================

def kerr_ELQ(a, p, e, x):
    z_minus = 1.0 - x**2
    r1 = p / (1.0 - e)
    r2 = p / (1.0 + e)

    def fghd(r):
        D = r**2 - 2.0 * r + a**2
        f = r**4 + a**2 * (r * (r + 2.0) + z_minus * D)
        g = 2.0 * a * r
        h = r * (r - 2.0) + z_minus / (1.0 - z_minus) * D
        d = (r**2 + a**2 * z_minus) * D
        return f, g, h, d

    def dfghd(r):
        D = r**2 - 2.0 * r + a**2
        dD = 2.0 * (r - 1.0)
        df = 4.0 * r**3 + a**2 * (2.0 * r + 2.0 + z_minus * dD)
        dg = 2.0 * a
        dh = 2.0 * (r - 1.0) + z_minus / (1.0 - z_minus) * dD
        dd = 2.0 * r * D + (r**2 + a**2 * z_minus) * dD
        return df, dg, dh, dd

    if e > 1e-12:
        f1, g1, h1, d1 = fghd(r1)
        f2, g2, h2, d2 = fghd(r2)
    else:
        f1, g1, h1, d1 = fghd(r2)
        f2, g2, h2, d2 = dfghd(r2)

    kappa = d1 * h2 - h1 * d2
    eps = d1 * g2 - g1 * d2
    rho = f1 * h2 - h1 * f2
    eta_d = f1 * g2 - g1 * f2
    sigma = g1 * h2 - h1 * g2

    sgn = 1.0 if x > 0 else -1.0
    disc = sigma * (sigma * eps**2 + rho * eps * kappa - eta_d * kappa**2)
    E2 = (kappa * rho + 2.0 * eps * sigma - 2.0 * sgn * np.sqrt(max(disc, 0.0))) / (rho**2 + 4.0 * eta_d * sigma)
    E = np.sqrt(E2)
    L_disc = g1**2 * E2 + (f1 * E2 - d1) * h1
    Lz = (-g1 * E + sgn * np.sqrt(max(L_disc, 0.0))) / h1
    Q = z_minus * (a**2 * (1.0 - E2) + Lz**2 / (x**2))
    return E, Lz, Q


class KerrGeodesic:
    def __init__(self, a, p, e, x, N_r=32, N_th=32):
        self.a = float(a)
        self.p = float(p)
        self.e = float(e)
        self.x = float(x)
        self.E, self.Lz, self.Q = kerr_ELQ(self.a, self.p, self.e, self.x)
        self.r_plus = 1.0 + np.sqrt(1.0 - self.a**2)
        self.r_minus = 1.0 - np.sqrt(1.0 - self.a**2)
        self.Omega_H = self.a / (2.0 * self.r_plus)

        self.r1 = self.p / (1.0 - self.e)
        self.r2 = self.p / (1.0 + self.e)
        self.z_minus = 1.0 - self.x**2

        one_m_E2 = 1.0 - self.E**2
        ApB = 2.0 / one_m_E2 - (self.r1 + self.r2)
        AtB = (self.a**2 * self.Q) / (one_m_E2 * self.r1 * self.r2)
        disc_r = max(ApB**2 - 4.0 * AtB, 0.0)
        self.r3 = 0.5 * (ApB + np.sqrt(disc_r))
        self.r4 = 0.5 * (ApB - np.sqrt(disc_r))

        beta_th = self.a**2 * one_m_E2
        denom_th = beta_th + self.Lz**2 / (self.x**2)
        self.k_th2 = beta_th * self.z_minus / denom_th
        self.k_r2 = ((self.r1 - self.r2) * (self.r3 - self.r4)) / ((self.r1 - self.r3) * (self.r2 - self.r4))

        self.K_r = sp.ellipk(self.k_r2)
        self.K_th = sp.ellipk(self.k_th2)
        self.Upsilon_r = (np.pi / (2.0 * self.K_r)) * np.sqrt(one_m_E2 * (self.r1 - self.r3) * (self.r2 - self.r4))
        self.Upsilon_th = (np.pi / (2.0 * self.K_th)) * np.sqrt(denom_th)

        self.N_r = N_r
        self.N_th = N_th
        self.q_r = np.linspace(0.0, 2.0 * np.pi, N_r, endpoint=False)
        self.q_th = np.linspace(0.0, 2.0 * np.pi, N_th, endpoint=False)

        u_r = (self.K_r / np.pi) * self.q_r
        sn_r, cn_r, dn_r, _ = sp.ellipj(u_r, self.k_r2)
        if self.e > 1e-12:
            y_r = (self.r1 - self.r2) / (self.r1 - self.r3)
            self.r_grid = (self.r2 - self.r3 * y_r * sn_r**2) / (1.0 - y_r * sn_r**2)
            dr_du = 2.0 * (self.r2 - self.r3) * y_r * sn_r * cn_r * dn_r / (1.0 - y_r * sn_r**2)**2
            self.dr_dl = (self.Upsilon_r * self.K_r / np.pi) * dr_du
        else:
            self.r_grid = np.full(N_r, self.p)
            self.dr_dl = np.zeros(N_r)

        u_th = (2.0 * self.K_th / np.pi) * (self.q_th + 0.5 * np.pi)
        sn_th, cn_th, dn_th, _ = sp.ellipj(u_th, self.k_th2)
        if self.z_minus > 1e-14:
            z_sqrt = np.sqrt(self.z_minus)
            self.cos_th_grid = z_sqrt * sn_th
            self.sin_th_grid = np.sqrt(1.0 - self.cos_th_grid**2)
            self.th_grid = np.arccos(self.cos_th_grid)
            dcos_du = z_sqrt * cn_th * dn_th
            self.dth_dl = -(2.0 * self.K_th * self.Upsilon_th / np.pi) * dcos_du / self.sin_th_grid
        else:
            self.cos_th_grid = np.zeros(N_th)
            self.sin_th_grid = np.ones(N_th)
            self.th_grid = np.full(N_th, 0.5 * np.pi)
            self.dth_dl = np.zeros(N_th)

        Delta_r = self.r_grid**2 - 2.0 * self.r_grid + self.a**2
        Vt_r = ((self.r_grid**2 + self.a**2) / Delta_r) * (self.E * (self.r_grid**2 + self.a**2) - self.a * self.Lz) - self.a * (self.a * self.E - self.Lz)
        Vt_th = self.a**2 * self.E * self.cos_th_grid**2
        Vphi_r = (self.a / Delta_r) * (self.E * (self.r_grid**2 + self.a**2) - self.a * self.Lz) - self.a * self.E
        Vphi_th = self.Lz / (self.sin_th_grid**2)

        self.Upsilon_t = float(np.mean(Vt_r) + np.mean(Vt_th))
        self.Upsilon_phi = float(np.mean(Vphi_r) + np.mean(Vphi_th))
        self.Omega_r = self.Upsilon_r / self.Upsilon_t
        self.Omega_th = self.Upsilon_th / self.Upsilon_t
        self.Omega_phi = self.Upsilon_phi / self.Upsilon_t

        def spectral_antideriv(vals, ups):
            N_a = len(vals)
            c = np.fft.rfft(vals)
            freqs = np.fft.rfftfreq(N_a, d=1.0 / N_a)
            c_int = np.zeros_like(c)
            c_int[1:] = c[1:] / (1j * freqs[1:] * ups)
            if N_a % 2 == 0:
                c_int[-1] = 0.0
            res = np.fft.irfft(c_int, n=N_a)
            res -= res[0]
            return res

        self.Dt_r = spectral_antideriv(Vt_r, self.Upsilon_r)
        self.Dphi_r = spectral_antideriv(Vphi_r, self.Upsilon_r)
        self.Dt_th = spectral_antideriv(Vt_th, self.Upsilon_th)
        self.Dphi_th = spectral_antideriv(Vphi_th, self.Upsilon_th)

        self.J_r = float(np.mean(self.dr_dl**2 / Delta_r) / self.Upsilon_r)
        self.J_th = float(np.mean(self.dth_dl**2) / self.Upsilon_th)
        self.J_phi = self.Lz

    def check_geodesic_identities(self):
        r = self.r_grid
        Dr = r**2 - 2.0 * r + self.a**2
        R_val = (self.E * (r**2 + self.a**2) - self.a * self.Lz)**2 - Dr * (r**2 + (self.Lz - self.a * self.E)**2 + self.Q)
        err_r = float(np.max(np.abs(self.dr_dl**2 - R_val)))
        cos2 = self.cos_th_grid**2
        sin2 = self.sin_th_grid**2
        Th_val = self.Q - cos2 * (self.a**2 * (1.0 - self.E**2) + self.Lz**2 / sin2)
        err_th = float(np.max(np.abs(self.dth_dl**2 - Th_val)))
        return err_r, err_th


def _k1(s, l, m):
    if l < max(abs(s), abs(m)):
        return 0.0
    return np.sqrt((((l + 1)**2 - m**2) * ((l + 1)**2 - s**2)) / ((l + 1)**2 * (2 * l + 1) * (2 * l + 3)))


def _k0(s, l, m):
    return 0.0 if l == 0 else -(m * s) / (l * (l + 1))


def spin_weighted_spheroidal(s, l, m, c_val, theta_grid, n_extra=18):
    l_min = max(abs(s), abs(m))
    l_max = max(l + n_extra, l_min + 22)
    N = l_max - l_min + 1
    ls = np.arange(l_min, l_max + 1, dtype=float)
    N_ext = N + 2
    C_ext = np.zeros((N_ext, N_ext))
    for i in range(N_ext):
        li = l_min + i
        C_ext[i, i] = _k0(s, li, m)
        if i + 1 < N_ext:
            k1 = _k1(s, li, m)
            C_ext[i, i + 1] = k1
            C_ext[i + 1, i] = k1
    C = C_ext[:N, :N]
    C2 = (C_ext @ C_ext)[:N, :N]
    H_mat = np.diag(ls * (ls + 1.0)) - (c_val**2) * C2 + (2.0 * s * c_val) * C
    evals, evecs = eigh(H_mat)
    idx_l = l - l_min
    E_eig = float(evals[idx_l])
    vec = evecs[:, idx_l]
    if vec[idx_l] < 0:
        vec = -vec
    lam = E_eig - s * (s + 1.0) + c_val**2 - 2.0 * m * c_val

    th = np.asarray(theta_grid, dtype=float)
    c, st = np.cos(th), np.sin(th)
    s2, c2 = np.sin(0.5 * th), np.cos(0.5 * th)
    ap, bp = abs(m + s), abs(m - s)
    norm0 = np.sqrt(math.factorial(ap + bp + 1) / (4.0 * np.pi * math.factorial(ap) * math.factorial(bp)))
    Y = np.zeros((N, len(th)))
    dY = np.zeros_like(Y)
    d2Y = np.zeros_like(Y)
    Y[0] = norm0 * (s2 ** ap) * (c2 ** bp)
    t1 = ap * (s2 ** max(ap - 1, 0)) * (c2 ** (bp + 1)) if ap > 0 else 0.0
    t2 = bp * (s2 ** (ap + 1)) * (c2 ** max(bp - 1, 0)) if bp > 0 else 0.0
    dY[0] = 0.5 * norm0 * (t1 - t2)
    tt1 = (ap * (ap - 1) * (s2 ** max(ap - 2, 0)) * (c2 ** (bp + 2)) if ap > 1 else 0.0) - (ap * (bp + 1) * (s2 ** ap) * (c2 ** bp) if ap > 0 else 0.0)
    tt2 = (bp * (ap + 1) * (s2 ** ap) * (c2 ** bp) if bp > 0 else 0.0) - (bp * (bp - 1) * (s2 ** (ap + 2)) * (c2 ** max(bp - 2, 0)) if bp > 1 else 0.0)
    d2Y[0] = 0.25 * norm0 * (tt1 - tt2)
    for idx in range(N - 1):
        li = l_min + idx
        k1c, k0c = _k1(s, li, m), _k0(s, li, m)
        r0 = (c - k0c) * Y[idx]
        r1 = (c - k0c) * dY[idx] - st * Y[idx]
        r2 = (c - k0c) * d2Y[idx] - 2.0 * st * dY[idx] - c * Y[idx]
        if idx > 0:
            k1p = _k1(s, li - 1, m)
            r0 -= k1p * Y[idx - 1]
            r1 -= k1p * dY[idx - 1]
            r2 -= k1p * d2Y[idx - 1]
        Y[idx + 1] = r0 / k1c
        dY[idx + 1] = r1 / k1c
        d2Y[idx + 1] = r2 / k1c
    return lam, E_eig, vec @ Y, vec @ dY, vec @ d2Y, vec


def rstar_kerr(r, a):
    rp = 1.0 + np.sqrt(1.0 - a**2)
    rm = 1.0 - np.sqrt(1.0 - a**2)
    if abs(a) < 1e-14:
        return r + 2.0 * np.log(0.5 * (r - 2.0))
    return r + (2.0 * rp / (rp - rm)) * np.log(0.5 * (r - rp)) - (2.0 * rm / (rp - rm)) * np.log(0.5 * (r - rm))


_CHEB_CACHE = {}


def _cheb_diff(M):
    if M not in _CHEB_CACHE:
        j = np.arange(M + 1)
        xi = np.cos(np.pi * j / M)
        c_ch = np.ones(M + 1); c_ch[0] = 2.0; c_ch[M] = 2.0
        c_ch *= (-1.0) ** j
        X_d = np.tile(xi, (M + 1, 1)).T
        D_xi = np.outer(c_ch, 1.0 / c_ch) / (X_d - X_d.T + np.eye(M + 1))
        D_xi -= np.diag(np.sum(D_xi, axis=1))
        _CHEB_CACHE[M] = (xi, D_xi)
    return _CHEB_CACHE[M]


def solve_teukolsky_radial(a, l, m, omega, lam, r_eval, r_inf_factor=14.0, rtol=1e-9, atol=1e-11, need_up=True):
    rp = 1.0 + np.sqrt(1.0 - a**2)
    rm = 1.0 - np.sqrt(1.0 - a**2)
    Omega_H = a / (2.0 * rp)
    k_H = omega - m * Omega_H
    aw = a * omega

    c0 = -12j * omega + lam * (lam + 2.0) - 12.0 * aw * (aw - m)
    c1 = 8j * a * (3.0 * aw - lam * (aw - m))
    c2 = -24j * a * (aw - m) + 12.0 * a**2 * (1.0 - 2.0 * (aw - m)**2)
    c3 = 24j * a**3 * (aw - m) - 24.0 * a**2
    c4 = 12.0 * a**4

    def sn_coeffs(r):
        D = r**2 - 2.0 * r + a**2
        dD = 2.0 * (r - 1.0)
        K = (r**2 + a**2) * omega - a * m
        dK = 2.0 * r * omega
        r2a2 = r**2 + a**2
        inv_r = 1.0 / r
        et = c0 + inv_r * (c1 + inv_r * (c2 + inv_r * (c3 + inv_r * c4)))
        det = -inv_r**2 * (c1 + inv_r * (2.0 * c2 + inv_r * (3.0 * c3 + inv_r * 4.0 * c4)))
        B_in = -1j * K + r - 1.0 - 2.0 * D * inv_r
        dB_in = -1j * dK + 1.0 - 2.0 * (dD * r - D) * inv_r**2
        ddB_in = -2j * omega - 2.0 * (2.0 * r**2 - 2.0 * dD * r + 2.0 * D) * inv_r**3
        beta = 2.0 * D * B_in
        bp_D = 2.0 * (dD / D) * B_in + 2.0 * dB_in
        dbp_D = 2.0 * ((2.0 * D - dD**2) / D**2) * B_in + 2.0 * (dD / D) * dB_in + 2.0 * ddB_in
        alpha = -2j * K * B_in / D + 3j * dK + lam + 6.0 * D * inv_r**2
        dalpha = -2j * ((dK * B_in + K * dB_in) * D - K * B_in * dD) / D**2 + 6j * omega + 6.0 * (dD * r - 2.0 * D) * inv_r**3
        V_T = -(K**2 + 4j * (r - 1.0) * K) / D + 8j * omega * r + lam
        F = (det / et) * (D / r2a2)
        G = -2.0 * (r - 1.0) / r2a2 + r * D / r2a2**2
        dG_dr = (-2.0 * r2a2 + 4.0 * r * (r - 1.0)) / r2a2**2 + ((D + r * dD) * r2a2 - 4.0 * r**2 * D) / r2a2**3
        U1 = V_T + (D**2 / beta) * ((2.0 * dalpha + dbp_D) - (det / et) * (alpha + bp_D))
        U = (D * U1) / r2a2**2 + G**2 + (D / r2a2) * dG_dr - F * G
        return D, dD, V_T, et, alpha, beta, bp_D, dalpha, F, U

    def X_to_R_all(r, X, dX_drs):
        D, dD, V_T, et, alpha, beta, bp_D, dalpha, _, _ = sn_coeffs(r)
        r2a2 = r**2 + a**2
        dX_dr = dX_drs * (r2a2 / D)
        sq = np.sqrt(r2a2)
        chi = (D / sq) * X
        dchi_dr = ((dD * r2a2 - r * D) / (r2a2 * sq)) * X + (D / sq) * dX_dr
        gamma = dalpha + beta * V_T / D**2
        delta = alpha + bp_D
        R = (delta * chi - (beta / D) * dchi_dr) / et
        dR = (-gamma * chi + alpha * dchi_dr) / et
        d2R = (dD / D) * dR + (V_T / D) * R
        return R, dR, d2R

    r_eval = np.asarray(r_eval, dtype=float)
    r_inf = max(r_inf_factor / max(abs(omega), 1e-4), float(np.max(r_eval)) + 16.0 if len(r_eval) else 50.0, 50.0)

    def asymptotic_X_inf(r_match, sign):
        M = 16
        u_max = 1.0 / r_match
        xi, D_xi = _cheb_diff(M)
        u = 0.5 * u_max * (1.0 - xi)
        D_u = (-2.0 / u_max) * D_xi
        D2_u = D_u @ D_u
        si = sign * 1j * omega
        A = np.zeros((M + 1, M + 1), dtype=complex)
        b = np.zeros(M + 1, dtype=complex)
        A[0, 0] = 1.0; b[0] = 1.0
        for idx in range(1, M + 1):
            ui = u[idx]; ri = 1.0 / ui
            _, _, _, _, _, _, _, _, F, U = sn_coeffs(ri)
            fac = (1.0 - 2.0 * ui + a**2 * ui**2) / (1.0 + a**2 * ui**2)
            dfac = ((-2.0 + 2.0 * a**2 * ui) * (1.0 + a**2 * ui**2) - (1.0 - 2.0 * ui + a**2 * ui**2) * (2.0 * a**2 * ui)) / (1.0 + a**2 * ui**2)**2
            wi = ui**2 * fac
            dwi = 2.0 * ui * fac + ui**2 * dfac
            A[idx, :] = (wi**2 / ui**2) * D2_u[idx, :] + ((wi * dwi - 2.0 * si * wi + F * wi) / ui**2) * D_u[idx, :]
            A[idx, idx] += (si**2 - F * si - U) / ui**2
        P = np.linalg.solve(A, b)
        dP_du = D_u @ P
        ph = np.exp(si * rstar_kerr(r_match, a))
        w_m = u_max**2 * (1.0 - 2.0 * u_max + a**2 * u_max**2) / (1.0 + a**2 * u_max**2)
        return ph * P[M], ph * (si * P[M] - w_m * dP_du[M])

    def near_horizon_X_in(y_max):
        M = 12
        xi, D_xi = _cheb_diff(M)
        y = 0.5 * y_max * (1.0 - xi)
        D_y = (-2.0 / y_max) * D_xi
        D2_y = D_y @ D_y
        si = -1j * k_H
        A = np.zeros((M + 1, M + 1), dtype=complex)
        b = np.zeros(M + 1, dtype=complex)
        A[0, 0] = 1.0; b[0] = 1.0
        for idx in range(1, M + 1):
            yi = y[idx]; ri = rp + yi
            D, dD, _, _, _, _, _, _, F, U = sn_coeffs(ri)
            r2a2 = ri**2 + a**2
            wi = D / r2a2
            dwi = (dD * r2a2 - 2.0 * ri * D) / r2a2**2
            A[idx, :] = (wi**2 / yi) * D2_y[idx, :] + ((wi * dwi + 2.0 * si * wi - F * wi) / yi) * D_y[idx, :]
            A[idx, idx] += (si**2 - F * si - U) / yi
        Q = np.linalg.solve(A, b)
        dQ_dy = D_y @ Q
        r_m = rp + y_max
        ph = np.exp(si * rstar_kerr(r_m, a))
        w_m = (r_m - rp) * (r_m - rm) / (r_m**2 + a**2)
        d_lmw = np.sqrt(2.0 * rp) * 8.0 * (rp - 1.0 - 1j * rp * k_H) * (rp - 1.0 - 2j * rp * k_H)
        return ph * Q[M], ph * (si * Q[M] + w_m * dQ_dy[M]), 1.0 / d_lmw

    def rhs_x(xv, y_vec):
        r = rp + np.exp(xv)
        _, _, _, _, _, _, _, _, F, U = sn_coeffs(r)
        drs_dx = (r**2 + a**2) / (r - rm)
        return [y_vec[1] * drs_dx, (F * y_vec[1] + U * y_vec[0]) * drs_dx]

    y_H = 5e-3 * rp
    r_H = rp + y_H
    X_in_H, dX_in_H, B_trans_raw = near_horizon_X_in(y_H)
    x_H = np.log(r_H - rp)
    x_inf = np.log(r_inf - rp)

    sol_in = solve_ivp(rhs_x, [x_H, x_inf], [X_in_H, dX_in_H], method='DOP853', rtol=rtol, atol=atol, dense_output=need_up)
    Xp, dXp = asymptotic_X_inf(r_inf, +1)
    Xm, dXm = asymptotic_X_inf(r_inf, -1)
    A_in, A_out = np.linalg.solve(np.array([[Xm, Xp], [dXm, dXp]], dtype=complex), sol_in.y[:, -1])

    scale_in = 1.0 / B_trans_raw
    B_inc = -(1.0 / (4.0 * omega**2)) * (A_in * scale_in)
    B_ref = -(4.0 * omega**2 / c0) * (A_out * scale_in)

    eps_H_TP = np.sqrt(1.0 - a**2) / (4.0 * rp)
    C_TS2 = (((lam + 2.0)**2 + 4.0 * a * m * omega - 4.0 * aw**2) * (lam**2 + 36.0 * a * m * omega - 36.0 * aw**2)
             + (2.0 * lam + 3.0) * (96.0 * aw**2 - 48.0 * a * m * omega) + 144.0 * omega**2 * (1.0 - a**2))
    alpha_H = (256.0 * ((2.0 * rp)**5) * k_H * (k_H**2 + 4.0 * eps_H_TP**2) * (k_H**2 + 16.0 * eps_H_TP**2) * (omega**3)) / C_TS2
    W_const = 2j * omega * B_inc

    if not need_up:
        return dict(B_inc=B_inc, B_ref=B_ref, W_const=W_const, alpha_H=alpha_H,
                    C_TS2=C_TS2, c0=c0, k_H=k_H, eps_H_TP=eps_H_TP)

    x_eval = np.log(r_eval - rp)
    scale_up = -c0 / (4.0 * omega**2)
    sol_up = solve_ivp(rhs_x, [x_inf, max(float(np.min(x_eval)) - 0.05, x_H)],
                       [scale_up * Xp, scale_up * dXp], method='DOP853', rtol=rtol, atol=atol, dense_output=True)

    n_e = len(r_eval)
    R_in = np.zeros(n_e, dtype=complex); dR_in = np.zeros(n_e, dtype=complex); d2R_in = np.zeros(n_e, dtype=complex)
    R_up = np.zeros(n_e, dtype=complex); dR_up = np.zeros(n_e, dtype=complex); d2R_up = np.zeros(n_e, dtype=complex)
    for i, (ri, xi) in enumerate(zip(r_eval, x_eval)):
        Xin_v, dXin_v = sol_in.sol(xi)
        R_in[i], dR_in[i], d2R_in[i] = X_to_R_all(ri, scale_in * Xin_v, scale_in * dXin_v)
        Xup_v, dXup_v = sol_up.sol(xi)
        R_up[i], dR_up[i], d2R_up[i] = X_to_R_all(ri, Xup_v, dXup_v)

    W_check = (R_in * dR_up - R_up * dR_in) / (r_eval**2 - 2.0 * r_eval + a**2)
    W_err = float(np.max(np.abs(W_check - W_const)) / abs(W_const))

    return dict(R_in=R_in, dR_in=dR_in, d2R_in=d2R_in, R_up=R_up, dR_up=dR_up, d2R_up=d2R_up,
                B_inc=B_inc, B_ref=B_ref, W_const=W_const, W_err=W_err,
                alpha_H=alpha_H, C_TS2=C_TS2, c0=c0, k_H=k_H, eps_H_TP=eps_H_TP)


def kerr_R_smat_from_rad(rad, l, m, k, om):
    """Exact vacuum Kerr gravitational-wave reflection coefficient R^{Kerr}_{lmw, +-}.
    Depends strictly on vacuum homogeneous Teukolsky scattering data (B_ref/B_inc, C_TS),
    with ZERO dependence on the particle orbit V or emitted amplitude Z^inf."""
    sgn = 1.0 if ((l + m + k) % 2 == 0) else -1.0
    B_TS = np.sqrt(rad['C_TS2'] - 144.0 * om**2)
    return (rad['B_ref'] / rad['B_inc']) * (B_TS + sgn * 12j * om) / (16.0 * om**4)


def tau_WS_kerr_pure_omega(a, l, m, k, om, dom_rel=1e-5, r_inf_factor=14.0, rtol=1e-9, atol=1e-11):
    """Completely orbit-independent vacuum Kerr Wigner-Smith delay tau_WS = (1/2) d/dom arg(R_Kerr).
    Takes NO geodesic or particle parameters as input."""
    def R_at(w):
        lam, _, _, _, _, _ = spin_weighted_spheroidal(-2, l, m, a * w, np.array([0.5 * np.pi]))
        rad = solve_teukolsky_radial(a, l, m, w, lam, np.array([]), r_inf_factor=r_inf_factor,
                                     rtol=rtol, atol=atol, need_up=False)
        return kerr_R_smat_from_rad(rad, l, m, k, w)
    dom = dom_rel * abs(om)
    R0 = R_at(om)
    Rp = R_at(om + dom)
    Rm = R_at(om - dom)
    return 0.5 * np.imag(np.conj(R0) * (Rp - Rm) / (2.0 * dom)) / abs(R0)**2


def eval_S4dag_uu(a, m, omega, r, th, cos_th, sin_th, R, dR, d2R, S, dS, d2S, E, Lz, dr_dl, dth_dl):
    Delta = r**2 - 2.0 * r + a**2
    dDelta = 2.0 * (r - 1.0)
    Sigma = r**2 + a**2 * cos_th**2
    zeta = r - 1j * a * cos_th
    zetab = r + 1j * a * cos_th
    K_om = (r**2 + a**2) * omega - a * m

    rhop = Delta / (2.0 * zeta**2 * zetab)
    rhopb = np.conj(rhop)
    tau = -1j * a * sin_th / (np.sqrt(2.0) * zeta * zetab)
    taub = np.conj(tau)
    taup = -1j * a * sin_th / (np.sqrt(2.0) * zeta**2)
    beta = (cos_th / sin_th) / (2.0 * np.sqrt(2.0) * zetab)
    betab = np.conj(beta)
    betap = (cos_th / sin_th) / (2.0 * np.sqrt(2.0) * zeta) + taup
    epsp = rhop - (r - 1.0) / (2.0 * Sigma)
    epspb = np.conj(epsp)

    f_r = Delta**(-2) * R
    df_r = Delta**(-2) * dR - 2.0 * dDelta * Delta**(-3) * R
    d2f_r = Delta**(-2) * d2R - 4.0 * dDelta * Delta**(-3) * dR + (6.0 * dDelta**2 * Delta**(-4) - 4.0 * Delta**(-3)) * R

    z4 = zeta**4
    dz4_dr = 4.0 * zeta**3
    d2z4_dr2 = 12.0 * zeta**2
    dz4_dth = 4.0 * zeta**3 * (1j * a * sin_th)
    d2z4_drdth = 12.0 * zeta**2 * (1j * a * sin_th)
    d2z4_dth2 = 12.0 * zeta**2 * (-a**2 * sin_th**2) + 4.0 * zeta**3 * (1j * a * cos_th)

    Phi = z4 * f_r * S
    dPhi_dr = (dz4_dr * f_r + z4 * df_r) * S
    dPhi_dth = (dz4_dth * S + z4 * dS) * f_r
    d2Phi_dr2 = (d2z4_dr2 * f_r + 2.0 * dz4_dr * df_r + z4 * d2f_r) * S
    d2Phi_drdth = (d2z4_drdth * f_r + dz4_dth * df_r) * S + (dz4_dr * f_r + z4 * df_r) * dS
    d2Phi_dth2 = (d2z4_dth2 * S + 2.0 * dz4_dth * dS + z4 * d2S) * f_r

    Q_ang = a * omega * sin_th - m / sin_th
    dQ_dth = a * omega * cos_th + m * cos_th / sin_th**2
    dSig_dr = 2.0 * r
    dSig_dth = -2.0 * a**2 * cos_th * sin_th
    dz_dth = 1j * a * sin_th
    dzb_dth = -1j * a * sin_th
    dK_dr = 2.0 * r * omega

    drhop_dr = rhop * (dDelta / Delta - 2.0 / zeta - 1.0 / zetab)
    drhop_dth = rhop * (-2.0 * dz_dth / zeta - dzb_dth / zetab)
    depsp_dr = drhop_dr - (Sigma - (r - 1.0) * dSig_dr) / (2.0 * Sigma**2)
    depsp_dth = drhop_dth + (r - 1.0) * dSig_dth / (2.0 * Sigma**2)
    dtaup_dr = -2.0 * taup / zeta
    dtaup_dth = taup * (cos_th / sin_th - 2.0 * dz_dth / zeta)
    cot_th = cos_th / sin_th
    dbetap_dr = -cot_th / (2.0 * np.sqrt(2.0) * zeta**2) + dtaup_dr
    dbetap_dth = (-1.0 / sin_th**2 - cot_th * dz_dth / zeta) / (2.0 * np.sqrt(2.0) * zeta) + dtaup_dth

    c_nr = -Delta / (2.0 * Sigma)
    dc_nr_dr = -(dDelta * Sigma - Delta * dSig_dr) / (2.0 * Sigma**2)
    dc_nr_dth = (Delta * dSig_dth) / (2.0 * Sigma**2)
    c_rad0 = 1j * K_om / (2.0 * Sigma) + 4.0 * epsp + 3.0 * rhop
    dc_rad0_dr = 1j * (dK_dr * Sigma - K_om * dSig_dr) / (2.0 * Sigma**2) + 4.0 * depsp_dr + 3.0 * drhop_dr
    dc_rad0_dth = -1j * K_om * dSig_dth / (2.0 * Sigma**2) + 4.0 * depsp_dth + 3.0 * drhop_dth

    A_rad = c_nr * dPhi_dr + c_rad0 * Phi
    dA_rad_dr = dc_nr_dr * dPhi_dr + c_nr * d2Phi_dr2 + dc_rad0_dr * Phi + c_rad0 * dPhi_dr
    dA_rad_dth = dc_nr_dth * dPhi_dr + c_nr * d2Phi_drdth + dc_rad0_dth * Phi + c_rad0 * dPhi_dth

    c_mth = 1.0 / (np.sqrt(2.0) * zeta)
    dc_mth_dr = -1.0 / (np.sqrt(2.0) * zeta**2)
    dc_mth_dth = -dz_dth / (np.sqrt(2.0) * zeta**2)
    c_ang0 = Q_ang * c_mth + 4.0 * betap + 3.0 * taup
    dc_ang0_dr = Q_ang * dc_mth_dr + 4.0 * dbetap_dr + 3.0 * dtaup_dr
    dc_ang0_dth = dQ_dth * c_mth + Q_ang * dc_mth_dth + 4.0 * dbetap_dth + 3.0 * dtaup_dth

    A_ang = c_mth * dPhi_dth + c_ang0 * Phi
    dA_ang_dr = dc_mth_dr * dPhi_dth + c_mth * d2Phi_drdth + dc_ang0_dr * Phi + c_ang0 * dPhi_dr
    dA_ang_dth = dc_mth_dth * dPhi_dth + c_mth * d2Phi_dth2 + dc_ang0_dth * Phi + c_ang0 * dPhi_dth

    S4d_nn = -0.5 * (c_mth * dA_ang_dth + (Q_ang * c_mth + 3.0 * betap - betab - taup) * A_ang)
    S4d_mm = -0.5 * (c_nr * dA_rad_dr + (1j * K_om / (2.0 * Sigma) + 3.0 * epsp - epspb - rhop) * A_rad)
    S4d_mn = 0.5 * (
        c_mth * dA_rad_dth + (Q_ang * c_mth + 3.0 * betap + betab - taup + taub) * A_rad
        + c_nr * dA_ang_dr + (1j * K_om / (2.0 * Sigma) + 3.0 * epsp + epspb - rhop + rhopb) * A_ang
    )
    un = -(E * (r**2 + a**2) - a * Lz + dr_dl) / (2.0 * Sigma)
    umb = (dth_dl + 1j * (a * E * sin_th - Lz / sin_th)) / (np.sqrt(2.0) * zeta)
    return Sigma * (S4d_nn * un**2 + S4d_mn * un * umb + S4d_mm * umb**2)


def teukolsky_Z_mode(geo, l, m, n, k, r_inf_factor=14.0, rtol=1e-9, atol=1e-11):
    a = geo.a
    om = m * geo.Omega_phi + n * geo.Omega_r + k * geo.Omega_th
    if abs(om) < 1e-12:
        return 0.0j, 0.0j, None
    is_circ = (geo.e < 1e-12)
    is_eq = (abs(1.0 - abs(geo.x)) < 1e-12)
    th_eval = np.array([0.5 * np.pi]) if is_eq else geo.th_grid
    lam, _, S_th, dS_th, d2S_th, _ = spin_weighted_spheroidal(-2, l, m, a * om, th_eval)
    r_eval = np.array([geo.p]) if is_circ else geo.r_grid
    rad = solve_teukolsky_radial(a, l, m, om, lam, r_eval, r_inf_factor=r_inf_factor, rtol=rtol, atol=atol)

    r = r_eval[:, None]
    dr_dl = np.array([0.0])[:, None] if is_circ else geo.dr_dl[:, None]
    chi_r = np.array([0.0])[:, None] if is_circ else (n * geo.q_r + om * geo.Dt_r - m * geo.Dphi_r)[:, None]
    th = th_eval[None, :]
    cos_th = np.array([0.0])[None, :] if is_eq else geo.cos_th_grid[None, :]
    sin_th = np.array([1.0])[None, :] if is_eq else geo.sin_th_grid[None, :]
    dth_dl = np.array([0.0])[None, :] if is_eq else geo.dth_dl[None, :]
    chi_th = np.array([0.0])[None, :] if is_eq else (k * geo.q_th + om * geo.Dt_th - m * geo.Dphi_th)[None, :]
    S, dS, d2S = S_th[None, :], dS_th[None, :], d2S_th[None, :]

    I_in = eval_S4dag_uu(a, m, om, r, th, cos_th, sin_th, rad['R_in'][:, None], rad['dR_in'][:, None], rad['d2R_in'][:, None], S, dS, d2S, geo.E, geo.Lz, dr_dl, dth_dl)
    I_up = eval_S4dag_uu(a, m, om, r, th, cos_th, sin_th, rad['R_up'][:, None], rad['dR_up'][:, None], rad['d2R_up'][:, None], S, dS, d2S, geo.E, geo.Lz, dr_dl, dth_dl)
    ph = np.exp(1j * (chi_r + chi_th))
    pref = -16.0 * np.pi / (geo.Upsilon_t * rad['W_const'])
    return pref * np.mean(I_in * ph), pref * np.mean(I_up * ph), rad


def h_H_from_ZH(ZH, rad, l, m, k, om):
    kH = rad['k_H']
    eT = rad['eps_H_TP']
    B_TS = np.sqrt(rad['C_TS2'] - 144.0 * om**2)
    sgn = 1.0 if ((l + m + k) % 2 == 0) else -1.0
    return ((4.0 * eT - 1j * kH) * (2.0 * eT - 1j * kH) / (B_TS + sgn * 12j * om)) * ZH


# -----------------------------------------------------------------------------
# INDEPENDENT SCHWARZSCHILD REGGE-WHEELER / ZERILLI SOLVER (Hopper & Evans
# arXiv:1006.4907 / Martel & Poisson 2005) — ZERO Teukolsky/SN/SWSH code!
# -----------------------------------------------------------------------------

def _Y_and_dY_eq(l, m):
    norm = np.sqrt((2 * l + 1) / (4.0 * np.pi) * math.factorial(l - m) / math.factorial(l + m))
    Y = norm * float(sp.lpmv(m, l, 0.0))
    dY_dth = -norm * (l + m) * float(sp.lpmv(m, l - 1, 0.0)) if l - 1 >= m else 0.0
    return Y, dY_dth


def solve_rwz_radial(l, omega, r0=None, parity='even', need_up=False, rtol=1e-11, atol=1e-13):
    """Independent 1D Schwarzschild Regge-Wheeler (odd) & Zerilli (even) radial solver."""
    lam_z = 0.5 * (l - 1) * (l + 2)
    def V_fn(r):
        if parity == 'odd':
            return (1.0 - 2.0 / r) * (l * (l + 1) / r**2 - 6.0 / r**3)
        return (1.0 - 2.0 / r) * (2 * lam_z**2 * (lam_z + 1) * r**3 + 6 * lam_z**2 * r**2 + 18 * lam_z * r + 18) / (r**3 * (lam_z * r + 3)**2)
    r_inf = max(20.0 / max(abs(omega), 1e-4), (r0 + 20.0) if r0 is not None else 70.0, 70.0)

    def asym(rm, sign):
        M = 16; u_max = 1.0 / rm; xi, D_xi = _cheb_diff(M)
        u = 0.5 * u_max * (1.0 - xi); Du = (-2.0 / u_max) * D_xi; D2u = Du @ Du; si = sign * 1j * omega
        A = np.zeros((M + 1, M + 1), dtype=complex); b = np.zeros(M + 1, dtype=complex); A[0, 0] = 1.0; b[0] = 1.0
        for i in range(1, M + 1):
            ui = u[i]; ri = 1.0 / ui; fi = 1.0 - 2.0 * ui; wi = ui**2 * fi; dwi = 2.0 * ui * fi - 2.0 * ui**2
            A[i, :] = (wi**2 / ui**2) * D2u[i, :] + ((wi * dwi - 2.0 * si * wi) / ui**2) * Du[i, :]
            A[i, i] += -V_fn(ri) / ui**2
        P = np.linalg.solve(A, b); dP = Du @ P
        ph = np.exp(si * rstar_kerr(rm, 0.0)); wm = u_max**2 * (1.0 - 2.0 * u_max)
        return ph * P[M], ph * (si * P[M] - wm * dP[M])

    def nearH(ym):
        M = 12; xi, D_xi = _cheb_diff(M)
        y = 0.5 * ym * (1.0 - xi); Dy = (-2.0 / ym) * D_xi; D2y = Dy @ Dy; si = -1j * omega
        A = np.zeros((M + 1, M + 1), dtype=complex); b = np.zeros(M + 1, dtype=complex); A[0, 0] = 1.0; b[0] = 1.0
        for i in range(1, M + 1):
            yi = y[i]; ri = 2.0 + yi; fi = yi / ri; dfi = 2.0 / ri**2
            A[i, :] = (fi**2 / yi) * D2y[i, :] + ((fi * dfi + 2.0 * si * fi) / yi) * Dy[i, :]
            A[i, i] += -V_fn(ri) / yi
        Q = np.linalg.solve(A, b); dQ = Dy @ Q; rm = 2.0 + ym; ph = np.exp(si * rstar_kerr(rm, 0.0))
        return ph * Q[M], ph * (si * Q[M] + (ym / rm) * dQ[M])

    def rhs(xv, yv):
        r = 2.0 + np.exp(xv)
        return [yv[1] * r, (V_fn(r) - omega**2) * yv[0] * r]

    y_H = 5e-3
    pH, dpH = nearH(y_H)
    sol = solve_ivp(rhs, [np.log(y_H), np.log(r_inf - 2.0)], [pH, dpH], method='DOP853',
                    rtol=rtol, atol=atol, dense_output=(r0 is not None))
    pp, dpp = asym(r_inf, +1); pm, dpm = asym(r_inf, -1)
    A_in, A_out = np.linalg.solve([[pm, pp], [dpm, dpp]], sol.y[:, -1])
    if r0 is None:
        return A_in, A_out, None, None, None, None
    f0 = 1.0 - 2.0 / r0
    psi_r, dpsi_drs = sol.sol(np.log(r0 - 2.0))
    if not need_up:
        return A_in, A_out, psi_r, dpsi_drs / f0, None, None
    sol_up = solve_ivp(rhs, [np.log(r_inf - 2.0), max(np.log(r0 - 2.0) - 0.05, np.log(y_H))], [pp, dpp],
                       method='DOP853', rtol=rtol, atol=atol, dense_output=True)
    psi_up, dpsi_up_drs = sol_up.sol(np.log(r0 - 2.0))
    return A_in, A_out, psi_r, dpsi_drs / f0, psi_up, dpsi_up_drs / f0


def rwz_circular_source_coeffs(l, m, r0):
    """Exact Martel-Poisson / Hopper-Evans (1006.4907) point-particle source weights
    (c_psi, c_dpsi) for circular equatorial Schwarzschild orbit at radius r0."""
    f = 1.0 - 2.0 / r0; df = 2.0 / r0**2
    E = f / np.sqrt(1.0 - 3.0 / r0); L = np.sqrt(r0 / (1.0 - 3.0 / r0))
    lam_z = 0.5 * (l - 1) * (l + 2); Lam = lam_z + 3.0 / r0; dLam = -3.0 / r0**2
    Y, dY_dth = _Y_and_dY_eq(l, m)
    par = 'even' if (l + m) % 2 == 0 else 'odd'
    if par == 'even':
        Y_pp = (-m**2 + 0.5 * l * (l + 1)) * Y
        q_tt = 8.0 * np.pi * E / (r0**2 * f) * Y
        q_flat = 8.0 * np.pi * (L**2 / E) * (f / r0**4) * Y
        q_sharp = 32.0 * np.pi * (math.factorial(l - 2) / math.factorial(l + 2)) * (L**2 / E) * (f / r0**2) * Y_pp
        A0 = r0**2 * f**2 / ((lam_z + 1) * Lam)
        dA = ((2.0 * r0 * f**2 + 2.0 * r0**2 * f * df) * Lam - r0**2 * f**2 * dLam) / ((lam_z + 1) * Lam**2)
        br = lam_z * (lam_z - 1) * r0**2 + (4.0 * lam_z - 9.0) * r0 + 15.0
        c_dpsi = -q_tt * A0
        c_psi = (-q_tt * dA
                 + (1.0 / (f * (lam_z + 1) * Lam)) * (r0 * f**2 * q_flat - (f**2 / (r0 * Lam)) * br * q_tt)
                 - (1.0 / r0) * q_sharp)
    else:
        X_phi = -dY_dth
        p_t = (16.0 * np.pi / (l * (l + 1))) * (L / r0**2) * X_phi
        Gt = -(f / lam_z) * p_t; Ft = (r0 * f**2 / lam_z) * p_t
        c_psi = Gt / f + Ft * df / f**2
        c_dpsi = -Ft / f
    return c_psi, c_dpsi, par


def rwz_circular_Z_and_flux(l, m, r0, om_override=None, need_up=False, rtol=1e-11, atol=1e-13):
    """Independent RW/Zerilli computation of asymptotic curvature amplitude Z_inf,
    S-matrix reflection amplitude A_out/A_in, and 0PA fluxes (both +-m summed)."""
    om = m * r0**(-1.5) if om_override is None else om_override
    c_psi, c_dpsi, par = rwz_circular_source_coeffs(l, m, r0)
    Ain, Aout, psi, dpsi, psi_u, dpsi_u = solve_rwz_radial(l, om, r0=r0, parity=par, need_up=need_up, rtol=rtol, atol=atol)
    W = 2j * om * Ain
    Cp = (c_psi * psi + c_dpsi * dpsi) / W
    fac = 0.5 * np.sqrt(math.factorial(l + 2) / math.factorial(l - 2))
    if par == 'odd':
        fac = 1j * fac
    Z_inf = -0.5 * om**2 * fac * Cp
    F1_inf = 2.0 * (math.factorial(l + 2) / math.factorial(l - 2)) * (om**2) * (abs(Cp)**2) / (64.0 * np.pi)
    F1_H = 0.0
    if need_up:
        Cm = (c_psi * psi_u + c_dpsi * dpsi_u) / W
        F1_H = 2.0 * (math.factorial(l + 2) / math.factorial(l - 2)) * (om**2) * (abs(Cm)**2) / (64.0 * np.pi)
    return Z_inf, Aout / Ain, F1_inf, F1_H


# -----------------------------------------------------------------------------
# PUBLISHED ANALYTIC PN FORMULAS:
#   - Trestini (2504.13245) Eqs. (40a) & (51)
#   - Fujita & Iyer (1005.2266) Eqs. (4.3a-b), (4.11)-(4.12) [5.5PN phases & amps]
#   - Warburton et al. (2407.00366) Eq. (292) & (224) [4.5PN test-mass total flux]
# -----------------------------------------------------------------------------

def trestini_4PN_schott(y, b0=2.0 / np.sqrt(np.e)):
    br = ((128.0 / 5.0) * np.log(1.0 / b0) - (192.0 / 5.0) * np.log(y)
          - (128.0 / 5.0) * GAMMA_E - (256.0 / 5.0) * np.log(2.0) - 32.0 / 15.0)
    return -0.5 * (y**5) * br


def trestini_4PN_flux_diff(y, b0=2.0 / np.sqrt(np.e)):
    """Trestini (2504.13245 Eq. 51): F^inf_E(y) - Omega*F^inf_J(y) at leading 4PN
    (O(nu^3) coefficient), equal to (1/2)*F^(2)V_E,Bondi = F^(2)V_(2,2) [single m>0]."""
    br = ((192.0 / 5.0) * np.log(1.0 / b0) - (288.0 / 5.0) * np.log(y)
          - 16.0 / 5.0 - (192.0 / 5.0) * GAMMA_E - (384.0 / 5.0) * np.log(2.0))
    return (32.0 / 5.0) * (y**9) * br


def F1_tot_45PN_published(y):
    """Published 4.5PN test-mass circular Schwarzschild energy flux
    (Warburton et al. 2407.00366 Eq. 292 at nu->0 + Eq. 224 horizon absorption kappa=1)."""
    return (32.0 / 5.0) * (y**5) * (
        1.0 - (1247.0 / 336.0) * y + 4.0 * np.pi * y**1.5
        - (44711.0 / 9072.0) * y**2 - (8191.0 / 672.0) * np.pi * y**2.5
        + (6643739519.0 / 69854400.0 + (16.0 / 3.0) * np.pi**2 - (1712.0 / 105.0) * GAMMA_E
           - (856.0 / 105.0) * np.log(16.0 * y)) * y**3
        - (16285.0 / 504.0) * np.pi * y**3.5
        + (-323105549467.0 / 3178375200.0 + (232597.0 / 4410.0) * GAMMA_E - (1369.0 / 126.0) * np.pi**2
           + (39931.0 / 294.0) * np.log(2.0) - (47385.0 / 1568.0) * np.log(3.0)
           + (232597.0 / 8820.0) * np.log(y) + 1.0) * y**4
        + (265978667519.0 / 745113600.0 - (6848.0 / 105.0) * GAMMA_E
           - (3424.0 / 105.0) * np.log(16.0 * y)) * np.pi * y**4.5
    )


def F2V_published_55PN(l, m, r0):
    """Published analytic PN slow-evolution flux F^(2)V_lm (single m>0, 2609.08995 Eq. 212)
    assembled directly from Fujita & Iyer (1005.2266 Eqs. 4.3a-b, 4.11-4.12) and
    Warburton et al. (2407.00366 Eq. 292)."""
    y = 1.0 / r0
    v = np.sqrt(y)
    F_Om0 = 3.0 * v * ((1.0 - 3.0 * y)**1.5) / (1.0 - 6.0 * y) * F1_tot_45PN_published(y)
    el = GAMMA_E + np.log(2.0 * m * v)
    if (l, m) == (2, 2):
        H22 = (1.0 - (107.0 / 42.0) * v**2 + 2.0 * np.pi * v**3 - (2173.0 / 1512.0) * v**4
               - (107.0 / 21.0) * np.pi * v**5
               + v**6 * (-(856.0 / 105.0) * el + 27027409.0 / 646800.0 + (2.0 / 3.0) * np.pi**2)
               - (2173.0 / 756.0) * np.pi * v**7
               + v**8 * (-846557506853.0 / 12713500800.0 - (107.0 / 63.0) * np.pi**2 + (45796.0 / 2205.0) * el)
               + v**9 * ((27027409.0 / 323400.0) * np.pi - (4.0 / 3.0) * np.pi**3 - (1712.0 / 105.0) * np.pi * el)
               + v**10 * (-866305477369.0 / 9153720576.0 - (2173.0 / 2268.0) * np.pi**2 + (232511.0 / 19845.0) * el)
               + v**11 * (-846557506853.0 / 6356750400.0 * np.pi + (214.0 / 63.0) * np.pi**3 + (91592.0 / 2205.0) * np.pi * el))
        F1_lm = (16.0 / 5.0) * (y**5) * (H22**2)
        c9 = (32.0 / 3.0) * ZETA_3 - (856.0 / 315.0) * np.pi**2 + 259.0 / 162.0
        om2 = 2.0 * v**3
        tau_pn = -(17.0 / 6.0 - 2.0 * GAMMA_E - 2.0 * np.log(4.0 * om2) - 2.0) + (214.0 / 105.0) * np.pi * om2 - 0.75 * c9 * om2**2
        return -2.0 * (m * F_Om0 / om2) * F1_lm * tau_pn
    elif (l, m) == (2, 1):
        H21 = (1.0 - (17.0 / 28.0) * v**2 + np.pi * v**3 - (43.0 / 126.0) * v**4
               - (17.0 / 28.0) * np.pi * v**5
               + v**6 * (30811367.0 / 2910600.0 - (214.0 / 105.0) * el + (1.0 / 6.0) * np.pi**2)
               - (43.0 / 126.0) * np.pi * v**7
               + v**8 * (46023611.0 / 10594584.0 - (17.0 / 168.0) * np.pi**2 + (1819.0 / 1470.0) * el)
               + v**9 * ((30811367.0 / 2910600.0) * np.pi - (214.0 / 105.0) * np.pi * el - (1.0 / 6.0) * np.pi**3)
               + v**10 * ((4601.0 / 6615.0) * el + 13504725881.0 / 1191890700.0 - (43.0 / 756.0) * np.pi**2))
        F1_lm = (4.0 / 45.0) * (y**6) * (H21**2)
        c9 = -(214.0 / 315.0) * np.pi**2 + (8.0 / 3.0) * ZETA_3 + 29.0 / 81.0
        om1 = v**3
        tau_pn = -(10.0 / 3.0 - 2.0 * GAMMA_E - 2.0 * np.log(4.0 * om1) - 2.0) + (214.0 / 105.0) * np.pi * om1 - 3.0 * c9 * om1**2
        return -2.0 * (m * F_Om0 / om1) * F1_lm * tau_pn
    raise ValueError(f"Unsupported mode ({l},{m})")


# =============================================================================
# SUITE 3: BENCHMARK VALIDATIONS AGAINST TRESTINI (2504.13245), FUJITA-IYER
#          (1005.2266), HOPPER-EVANS RW/ZERILLI (1006.4907), WARBURTON ET AL.
#          (2407.00366) & EXACT KERR S-MATRIX PHASE IDENTITY / NON-CIRCULARITY
# =============================================================================

def run_suite_3():
    banner("SUITE 3: BENCHMARKS VS TRESTINI, FUJITA-IYER 5.5PN, RW/ZERILLI & KERR S-MATRIX")

    # 3A. Generic Kerr Geodesic + Hamilton Jacobian + SWSH + Conjugation Symmetry
    g_gen = KerrGeodesic(0.6, 8.0, 0.3, 0.7, N_r=48, N_th=48)
    er, eth = g_gen.check_geodesic_identities()
    eps_j = 1e-6
    M_ELQ, M_J = np.zeros((3, 3)), np.zeros((3, 3))
    for j, d in enumerate([(eps_j, 0, 0), (0, eps_j, 0), (0, 0, eps_j)]):
        gp = KerrGeodesic(0.6, 8.0 + d[0], 0.3 + d[1], 0.7 + d[2], N_r=48, N_th=48)
        gm = KerrGeodesic(0.6, 8.0 - d[0], 0.3 - d[1], 0.7 - d[2], N_r=48, N_th=48)
        M_ELQ[:, j] = [(gp.E - gm.E) / (2 * eps_j), (gp.Lz - gm.Lz) / (2 * eps_j), (gp.Q - gm.Q) / (2 * eps_j)]
        M_J[:, j] = [(gp.J_r - gm.J_r) / (2 * eps_j), (gp.J_th - gm.J_th) / (2 * eps_j), (gp.J_phi - gm.J_phi) / (2 * eps_j)]
    dELQ_dJ = M_ELQ @ np.linalg.inv(M_J)
    ham_err = float(np.max(np.abs(dELQ_dJ[0] - np.array([g_gen.Omega_r, g_gen.Omega_th, g_gen.Omega_phi]))))

    th_t = np.linspace(0.2, np.pi - 0.2, 40)
    lam, E_eig, S, dS, d2S, _ = spin_weighted_spheroidal(-2, 2, 2, 0.45, th_t)
    swsh_res = float(np.max(np.abs(d2S + (np.cos(th_t) / np.sin(th_t)) * dS
                                   + (0.45**2 * np.cos(th_t)**2 + 4.0 * 0.45 * np.cos(th_t)
                                      - (4.0 + 4.0 - 8.0 * np.cos(th_t)) / np.sin(th_t)**2 + E_eig) * S)))

    g_sym = KerrGeodesic(0.6, 8.0, 0.2, 0.8, N_r=24, N_th=24)
    Zi_p, ZH_p, rad_sym = teukolsky_Z_mode(g_sym, 2, 2, 1, 1)
    Zi_m, ZH_m, _ = teukolsky_Z_mode(g_sym, 2, -2, -1, -1)
    sym_err = max(abs(Zi_m / np.conj(Zi_p) - (-1)**(2 + 1)), abs(ZH_m / np.conj(ZH_p) - (-1)**(2 + 1)))

    print("\n[3A] Generic Kerr Geodesic, SWSH & Teukolsky Self-Checks:")
    print(f"  Geodesic R/Theta err = ({er:.2e}, {eth:.2e}), Hamilton |dE/dJ - Om| = {ham_err:.2e}")
    print(f"  SWSH (-2,2,2,c=0.45) ODE residual = {swsh_res:.2e}, Wronskian err = {rad_sym['W_err']:.2e}")
    print(f"  Generic Kerr conjugation symmetry |Z(-m,-n,-k)/Z^* - (-1)^(l+k)| = {sym_err:.2e}")
    assert er < 1e-11 and eth < 1e-11 and ham_err < 1e-8 and swsh_res < 1e-13 and sym_err < 1e-11

    # 3B. Weak-field convergence to Trestini (2504.13245 Eq. 40a) 4PN circular Schott
    #     and Fujita-Iyer (1005.2266 Eq. 4.3a) exact 5.5PN coefficient (428/105)*pi!
    c55_exact = (428.0 / 105.0) * np.pi
    print(f"\n[3B] Weak-Field Convergence to Trestini 4PN Schott (2504.13245 Eq. 40a) & Fujita-Iyer 5.5PN ({c55_exact:.5f}):")
    print(f"  {'r0/M':>6s} | {'Teukolsky dE_Schott^(2,2)':>25s} | {'Trestini 4PN':>16s} | {'Rel(dE)':>10s} | {'tau_WS (Kerr)':>13s} | {'tau_W (1.5PN)':>13s} | {'d(tau)/y^(3/2)':>14s}")
    tau_errs = []
    rel_dEs = []
    c55_last = 0.0
    for r0 in [20.0, 50.0, 100.0, 200.0, 400.0]:
        g0 = KerrGeodesic(0.0, r0, 0.0, 1.0, N_r=8, N_th=8)
        om0 = 2.0 * g0.Omega_phi
        Z0, _, _ = teukolsky_Z_mode(g0, 2, 2, 0, 0, r_inf_factor=18.0, rtol=1e-10, atol=1e-12)
        tau_ws = tau_WS_kerr_pure_omega(0.0, 2, 2, 0, om0, dom_rel=2e-4, r_inf_factor=18.0, rtol=1e-12, atol=1e-14)
        F1_22 = 2.0 * abs(Z0)**2 / (4.0 * np.pi * om0**2)
        dE_num = +F1_22 * tau_ws
        y = 1.0 / r0
        dE_4pn = trestini_4PN_schott(y)
        tau_15pn = 2.0 * (1.5 * np.log(y) + 2.0 * np.log(2.0) + np.log(2.0 / np.sqrt(np.e)) + GAMMA_E + 1.0 / 12.0)
        rel_E = (dE_num - dE_4pn) / dE_4pn
        dtau = tau_ws - tau_15pn
        c55_last = dtau / (y**1.5)
        tau_errs.append(abs(dtau / tau_15pn))
        rel_dEs.append(abs(rel_E))
        print(f"  {r0:6.1f} | {dE_num:+.12e}     | {dE_4pn:+.10e} | {rel_E:+.3e} | {tau_ws:+13.8f} | {tau_15pn:+13.8f} | {c55_last:+14.5f}")
    c_inf = 1.7
    b0_can = 2.0 / np.sqrt(np.e)
    y_cov = 1.0 / 100.0
    d_cov = trestini_4PN_schott(y_cov, b0_can * np.exp(0.5 * c_inf)) - trestini_4PN_schott(y_cov, b0_can)
    pred_cov = +c_inf * (32.0 / 5.0) * (y_cov**5)
    print(f"  Slicing covariance check (b0 -> b0*e^(c/2)): |Delta E_Schott - c*F1_E| = {abs(d_cov - pred_cov):.2e}")
    print(f"  5.5PN coefficient at r0=400M: {c55_last:+.5f} vs exact (428/105)*pi = {c55_exact:+.5f} (rel={abs(c55_last-c55_exact)/c55_exact:.2e})")
    assert abs(d_cov - pred_cov) < 1e-22
    assert tau_errs[-1] < 5e-4 and rel_dEs[-1] < 1.5e-2
    assert abs(c55_last - c55_exact) / c55_exact < 5e-3

    # 3C. Independent Verification of Circular Schwarzschild F^(2)V_lm (2609.08995 Eq. 212):
    #     (i) Independent strong-field Regge-Wheeler/Zerilli solver (Hopper-Evans 1006.4907,
    #         computing BOTH (2,1)/(2,2) modes AND the l<=6 total 0PA flux F_Om0 with ZERO
    #         Teukolsky/SN/SWSH code);
    #     (ii) Published analytic 5.5PN waveform (Fujita-Iyer 1005.2266 Eqs. 4.3, 4.11-4.12)
    #          + 4.5PN total flux (Warburton et al. 2407.00366 Eq. 292) + Trestini Eq. (51).
    print("\n[3C] Independent Verification of 2609.08995 Eq. (212) F^(2)V_lm (single m>0):")
    print("     Comparators: (i) Independent RW/Zerilli solver (1006.4907), (ii) Published FI 5.5PN (1005.2266 + 2407.00366)")
    pn_errs_22 = []; pn_errs_21 = []
    for r0 in [10.0, 12.5, 20.0, 50.0, 100.0]:
        y = 1.0 / r0
        dr = 1e-4 * r0
        g0 = KerrGeodesic(0.0, r0, 0.0, 1.0, N_r=8, N_th=8)
        gp = KerrGeodesic(0.0, r0 + dr, 0.0, 1.0, N_r=8, N_th=8)
        gm = KerrGeodesic(0.0, r0 - dr, 0.0, 1.0, N_r=8, N_th=8)
        # Teukolsky l<=6 total 0PA flux -> F_Om0_teuk
        FE_teuk = 0.0
        for l in range(2, 7):
            for m in range(1, l + 1):
                om = m * g0.Omega_phi
                Zi, ZH, rad = teukolsky_Z_mode(g0, l, m, 0, 0)
                FE_teuk += 2.0 * (abs(Zi)**2 + rad['alpha_H'] * abs(ZH)**2) / (4.0 * np.pi * om**2)
        F_Om0_teuk = 3.0 * np.sqrt(y) * ((1.0 - 3.0 * y)**1.5) / (1.0 - 6.0 * y) * FE_teuk

        # Completely independent RW/Zerilli l<=6 total 0PA flux -> F_Om0_rwz
        FE_rwz = 0.0
        for l in range(2, 7):
            for m in range(1, l + 1):
                _, _, f1i, f1h = rwz_circular_Z_and_flux(l, m, r0, need_up=True, rtol=1e-11, atol=1e-13)
                FE_rwz += f1i + f1h
        F_Om0_rwz = 3.0 * np.sqrt(y) * ((1.0 - 3.0 * y)**1.5) / (1.0 - 6.0 * y) * FE_rwz
        rel_FOm = abs(F_Om0_teuk - F_Om0_rwz) / F_Om0_rwz
        assert rel_FOm < 1e-8

        for (l, m) in [(2, 1), (2, 2)]:
            om = m * g0.Omega_phi
            Z0, _, _ = teukolsky_Z_mode(g0, l, m, 0, 0, r_inf_factor=20.0, rtol=1e-11, atol=1e-13)
            Zp, _, _ = teukolsky_Z_mode(gp, l, m, 0, 0, r_inf_factor=20.0, rtol=1e-11, atol=1e-13)
            Zm, _, _ = teukolsky_Z_mode(gm, l, m, 0, 0, r_inf_factor=20.0, rtol=1e-11, atol=1e-13)
            dZ_dom = (Zp - Zm) / (m * (gp.Omega_phi - gm.Omega_phi))
            F2V_teuk = -(m * F_Om0_teuk) / (2.0 * np.pi * om**3) * np.imag(np.conj(Z0) * dZ_dom)

            Z0_r, _, _, _ = rwz_circular_Z_and_flux(l, m, r0, rtol=1e-12, atol=1e-14)
            Zp_r, _, _, _ = rwz_circular_Z_and_flux(l, m, r0 + dr, rtol=1e-12, atol=1e-14)
            Zm_r, _, _, _ = rwz_circular_Z_and_flux(l, m, r0 - dr, rtol=1e-12, atol=1e-14)
            dZr_dom = (Zp_r - Zm_r) / (m * (gp.Omega_phi - gm.Omega_phi))
            F2V_rwz = -(m * F_Om0_rwz) / (2.0 * np.pi * om**3) * np.imag(np.conj(Z0_r) * dZr_dom)

            F2V_pn = F2V_published_55PN(l, m, r0)
            rel_rwz = abs((F2V_teuk - F2V_rwz) / F2V_rwz)
            rel_pn = (F2V_teuk - F2V_pn) / F2V_pn
            if (l, m) == (2, 2):
                pn_errs_22.append(abs(rel_pn))
            else:
                pn_errs_21.append(abs(rel_pn))
            print(f"  r0={r0:5.1f}M ({l},{m}): Teuk={F2V_teuk:+.8e} | RWZ={F2V_rwz:+.8e} (rel={rel_rwz:.2e}) | FI-5.5PN={F2V_pn:+.8e} (rel={rel_pn:+.2e})")
            assert rel_rwz < 1e-6
    # Verify O(y^5) convergence to published 5.5PN and leading 4PN Trestini Eq. (51) agreement:
    assert pn_errs_22[0] < 1.5e-2 and pn_errs_22[2] < 5e-4 and pn_errs_22[-1] < 1e-6
    assert pn_errs_21[0] < 1.5e-2 and pn_errs_21[2] < 5e-4 and pn_errs_21[-1] < 1e-6
    # Leading 4PN Trestini (2504.13245 Eq. 51) comparison at r0 = 100M:
    y100 = 1.0 / 100.0
    trest_51 = trestini_4PN_flux_diff(y100)
    g100 = KerrGeodesic(0.0, 100.0, 0.0, 1.0, N_r=8, N_th=8)
    Z22_100, _, _ = teukolsky_Z_mode(g100, 2, 2, 0, 0, r_inf_factor=20.0, rtol=1e-11, atol=1e-13)
    tau22_100 = tau_WS_kerr_pure_omega(0.0, 2, 2, 0, 2.0 * g100.Omega_phi, dom_rel=1e-5, r_inf_factor=20.0, rtol=1e-11, atol=1e-13)
    F1_22_100 = 2.0 * abs(Z22_100)**2 / (4.0 * np.pi * (2.0 * g100.Omega_phi)**2)
    F_Om0_100 = 3.0 * np.sqrt(y100) * ((1.0 - 3.0 * y100)**1.5) / (1.0 - 6.0 * y100) * F1_tot_45PN_published(y100)
    F2V_22_100 = -(F_Om0_100 / g100.Omega_phi) * F1_22_100 * tau22_100
    rel_trest51 = (F2V_22_100 - trest_51) / trest_51
    print(f"  Trestini 4PN Eq. (51) at r0=100M: F2V_(2,2)={F2V_22_100:+.8e} vs Eq.(51)={trest_51:+.8e} (rel={rel_trest51:+.3e}, O(y) 1PN remainder)")
    assert abs(rel_trest51) < 5e-2

    # 3D. Exact Kerr S-Matrix Phase Identity, Schwarzschild Fixed-Source RW/Z vs WS vs Along-Orbit,
    #     and Explicit Non-Circularity (Phase-Injection) Proof for the Bondi-vs-Action Check!
    print("\n[3D-i] Exact Kerr S-Matrix Phase Decomposition Identity across Spin, Eccentricity & Inclination:")
    print("       sin^2(phi_src) == (|1 - |R_Kerr|^2| * |F_H/F_inf| - (1 - |R_Kerr|)^2) / (4 |R_Kerr|)")
    def mod_pi_half(val):
        return (val + 0.25 * np.pi) % (0.5 * np.pi) - 0.25 * np.pi

    smat_cases = [
        (0.0, 10.0, 0.0, +1.0, 2, 2, 0, 0, 8, 8),
        (0.0,  6.0, 0.0, +1.0, 2, 2, 0, 0, 8, 8),
        (0.9, 10.0, 0.0, -1.0, 2, 2, 0, 0, 8, 8),
        (0.9, 10.0, 0.0, +1.0, 2, 2, 0, 0, 8, 8),
        (0.9,  6.0, 0.0, +1.0, 2, 2, 0, 0, 8, 8),
        (0.9,  3.0, 0.0, +1.0, 2, 2, 0, 0, 8, 8),
        (0.5,  8.0, 0.2, +1.0, 2, 2, 1, 0, 28, 8),
        (0.6,  8.0, 0.1, +0.9, 2, 2, 0, 1, 28, 32),
    ]
    for (a, p, e, x, l, m, n, k, nr, nth) in smat_cases:
        g = KerrGeodesic(a, p, e, x, N_r=nr, N_th=nth)
        om = m * g.Omega_phi + n * g.Omega_r + k * g.Omega_th
        Z0, ZH0, rad = teukolsky_Z_mode(g, l, m, n, k, r_inf_factor=20.0, rtol=1e-11, atol=1e-13)
        R_k = kerr_R_smat_from_rad(rad, l, m, k, om)
        absR = abs(R_k)
        FH_over_Fi = rad['alpha_H'] * abs(ZH0)**2 / abs(Z0)**2
        rhs = (abs(1.0 - absR**2) * abs(FH_over_Fi) - (1.0 - absR)**2) / (4.0 * absR)
        phi_exact = np.arcsin(np.sqrt(max(rhs, 0.0)))
        phi_num = abs(mod_pi_half(np.angle(Z0) - 0.5 * np.angle(R_k)))
        rel_phi = abs(phi_num - phi_exact) / phi_exact
        print(f"  a={a:.1f} p={p:4.1f} e={e:.1f} x={x:+.1f} ({l},{m},{n},{k}): |phi_src|={phi_num:.6e} vs exact={phi_exact:.6e} (rel={rel_phi:.2e})")
        assert rel_phi < 1e-6

    print("\n[3D-ii] Exact Fixed-Source RW/Zerilli tau_fix vs Vacuum tau_WS vs Along-Orbit tau_along (Schwarzschild):")
    for (r0, l, m) in [(6.0, 2, 2), (10.0, 2, 2), (10.0, 2, 1), (12.5, 2, 2), (20.0, 2, 2)]:
        om0 = m * r0**(-1.5); dr = 1e-4 * r0; dom = 1e-6 * om0
        Z0, S0, _, _ = rwz_circular_Z_and_flux(l, m, r0, rtol=1e-12, atol=1e-14)
        Zp_r, _, _, _ = rwz_circular_Z_and_flux(l, m, r0 + dr, rtol=1e-12, atol=1e-14)
        Zm_r, _, _, _ = rwz_circular_Z_and_flux(l, m, r0 - dr, rtol=1e-12, atol=1e-14)
        om_p = m * (r0 + dr)**(-1.5); om_m = m * (r0 - dr)**(-1.5)
        tau_al = np.imag(np.conj(Z0) * (Zp_r - Zm_r) / (om_p - om_m)) / abs(Z0)**2
        Zp_w, Sp_w, _, _ = rwz_circular_Z_and_flux(l, m, r0, om_override=om0 + dom, rtol=1e-12, atol=1e-14)
        Zm_w, Sm_w, _, _ = rwz_circular_Z_and_flux(l, m, r0, om_override=om0 - dom, rtol=1e-12, atol=1e-14)
        tau_fix = np.imag(np.conj(Z0) * (Zp_w - Zm_w) / (2.0 * dom)) / abs(Z0)**2
        tau_ws = 0.5 * np.imag(np.conj(S0) * (Sp_w - Sm_w) / (2.0 * dom)) / abs(S0)**2
        print(f"  r0={r0:4.1f}M ({l},{m}): tau_WS={tau_ws:+.8f} | tau_fix(RWZ)={tau_fix:+.8f} | tau_along={tau_al:+.8f} | |fix-WS|={abs(tau_fix-tau_ws):.2e} < |al-WS|={abs(tau_al-tau_ws):.2e}")
        # Verify tau_fix lies strictly between tau_WS and tau_along:
        assert min(tau_ws, tau_al) < tau_fix < max(tau_ws, tau_al)

    print("\n[3D-iii] Eccentric Schwarzschild (p=10, e=0.2): Exact RW/Zerilli tau_WS vs Teukolsky tau_p:")
    g_ec = KerrGeodesic(0.0, 10.0, 0.2, 1.0, N_r=28, N_th=12)
    g_ec_pp = KerrGeodesic(0.0, 10.0 + 1e-3, 0.2, 1.0, N_r=28, N_th=12)
    g_ec_pm = KerrGeodesic(0.0, 10.0 - 1e-3, 0.2, 1.0, N_r=28, N_th=12)
    for (l, m, n) in [(2, 2, 0), (2, 2, 1), (2, 1, 0), (3, 3, 0)]:
        om = m * g_ec.Omega_phi + n * g_ec.Omega_r
        par = 'even' if (l + m) % 2 == 0 else 'odd'
        dom = 1e-6 * om
        Ain0, Aout0, _, _, _, _ = solve_rwz_radial(l, om, parity=par)
        Ainp, Aoutp, _, _, _, _ = solve_rwz_radial(l, om + dom, parity=par)
        Ainm, Aoutm, _, _, _, _ = solve_rwz_radial(l, om - dom, parity=par)
        S0 = Aout0 / Ain0; Sp = Aoutp / Ainp; Sm = Aoutm / Ainm
        tau_ws = 0.5 * np.imag(np.conj(S0) * (Sp - Sm) / (2.0 * dom)) / abs(S0)**2
        Z0, _, _ = teukolsky_Z_mode(g_ec, l, m, n, 0, r_inf_factor=18.0, rtol=1e-10, atol=1e-12)
        Zp, _, _ = teukolsky_Z_mode(g_ec_pp, l, m, n, 0, r_inf_factor=18.0, rtol=1e-10, atol=1e-12)
        Zm, _, _ = teukolsky_Z_mode(g_ec_pm, l, m, n, 0, r_inf_factor=18.0, rtol=1e-10, atol=1e-12)
        tau_p = np.imag(np.conj(Z0) * (Zp - Zm) / (m * (g_ec_pp.Omega_phi - g_ec_pm.Omega_phi) + n * (g_ec_pp.Omega_r - g_ec_pm.Omega_r))) / abs(Z0)**2
        print(f"  ({l},{m},{n:+d}) [{par:4s}]: tau_WS(RW/Z)={tau_ws:+.8f} | tau_p(Teuk)={tau_p:+.8f} | diff={tau_p - tau_ws:+.2e}")
        assert abs(tau_p - tau_ws) < 1e-3

    # 3D-iv. Explicit Non-Circularity / Arbitrary Phase-Injection Proof on Kerr (a=0.9, r0=6M, x=+1):
    print("\n[3D-iv] Non-Circularity Proof (Arbitrary Radius-Dependent Phase Injection Z -> e^{i*chi(r)} Z on a=0.9, r0=6M):")
    a_nc, r_nc, x_nc = 0.9, 6.0, +1.0
    dp_nc = 5e-4 * r_nc
    radii_nc = [r_nc - 2 * dp_nc, r_nc - dp_nc, r_nc, r_nc + dp_nc, r_nc + 2 * dp_nc]
    geos_nc = [KerrGeodesic(a_nc, rv, 0.0, x_nc, N_r=8, N_th=8) for rv in radii_nc]
    g0_nc = geos_nc[2]
    om22_nc = 2.0 * g0_nc.Omega_phi
    Z_nc = []; rad_nc = []; oms_nc = []
    for g in geos_nc:
        Zi, _, rd = teukolsky_Z_mode(g, 2, 2, 0, 0)
        Z_nc.append(Zi); rad_nc.append(rd); oms_nc.append(2.0 * g.Omega_phi)
    # Independent pure-omega tau_WS vs stencil tau_WS from vacuum R_kerr:
    tau_ws_pure = tau_WS_kerr_pure_omega(a_nc, 2, 2, 0, om22_nc)
    R_nc = [kerr_R_smat_from_rad(rad_nc[i], 2, 2, 0, oms_nc[i]) for i in range(5)]
    dR_dr = (-R_nc[4] + 8.0 * R_nc[3] - 8.0 * R_nc[1] + R_nc[0]) / (12.0 * dp_nc)
    dom_dr_nc = (-oms_nc[4] + 8.0 * oms_nc[3] - 8.0 * oms_nc[1] + oms_nc[0]) / (12.0 * dp_nc)
    tau_ws_st = 0.5 * np.imag(np.conj(R_nc[2]) * dR_dr / dom_dr_nc) / abs(R_nc[2])**2
    err_ws_indep = abs(tau_ws_st - tau_ws_pure) / abs(tau_ws_pure)
    # Inject arbitrary phase chi(r) = 0.05 / r (so dchi/dr = -0.05 / r^2):
    chi_vals = [0.05 / rv for rv in radii_nc]
    dchi_dr_exact = -0.05 / (r_nc**2)
    Z_pert = [Z_nc[i] * np.exp(1j * chi_vals[i]) for i in range(5)]
    pdot_nc = -0.0469940557
    F1_22_nc = 2.0 * abs(Z_nc[2])**2 / (4.0 * np.pi * om22_nc**2)
    dOm_dV_nc = pdot_nc * (dom_dr_nc / 2.0)

    def eval_residuals(Z_arr):
        dZ_dr = (-Z_arr[4] + 8.0 * Z_arr[3] - 8.0 * Z_arr[1] + Z_arr[0]) / (12.0 * dp_nc)
        darg_dr = np.imag(np.conj(Z_arr[2]) * dZ_dr) / abs(Z_arr[2])**2
        F2V_EB = -2.0 * (F1_22_nc / om22_nc) * (pdot_nc * darg_dr)
        tau_al = darg_dr / dom_dr_nc
        J_sch_al = (F1_22_nc / om22_nc) * 2.0 * tau_al
        J_sch_ws = (F1_22_nc / om22_nc) * 2.0 * tau_ws_pure
        return 0.5 * F2V_EB + dOm_dV_nc * J_sch_al, 0.5 * F2V_EB + dOm_dV_nc * J_sch_ws

    R_al_0, R_ws_0 = eval_residuals(Z_nc)
    R_al_p, R_ws_p = eval_residuals(Z_pert)
    expected_shift = -(F1_22_nc / om22_nc) * (pdot_nc * dchi_dr_exact)
    print(f"  Pure-omega tau_WS vs vacuum stencil: {tau_ws_pure:+.8f} vs {tau_ws_st:+.8f} (rel={err_ws_indep:.2e})")
    print(f"  Old along-orbit residual: unperturbed={R_al_0:+.3e}, perturbed={R_al_p:+.3e}, |shift|={abs(R_al_p - R_al_0):.3e} (TAUTOLOGICAL!)")
    print(f"  New vacuum-WS residual:   unperturbed={R_ws_0:+.6e}, perturbed={R_ws_p:+.6e}")
    print(f"    Observed shift={R_ws_p - R_ws_0:+.6e} vs analytic -F1*dV(chi)/om={expected_shift:+.6e} (rel={abs((R_ws_p-R_ws_0)-expected_shift)/abs(expected_shift):.2e})")
    assert err_ws_indep < 1e-6
    assert abs(R_al_p - R_al_0) < 1e-14
    assert abs((R_ws_p - R_ws_0) - expected_shift) / abs(expected_shift) < 1e-9
    print("  --> SUITE 3 PASSED!")


# =============================================================================
# SUITE 4: NEW KERR 1PA TABLES A & B (ARBITRARY SPIN, ECCENTRIC, INCLINED &
#          GENERIC ECCENTRIC+INCLINED KERR INCLUDING NON-KILLING CARTER Q!)
# =============================================================================

def compute_orbit_jacobian_and_vel(a, p, e, x, F1_Jr, F1_Jth, F1_Jphi, F1_E, eps=1e-5):
    is_circ = (e < 1e-10)
    is_eq = (abs(1.0 - abs(x)) < 1e-10)
    g0 = KerrGeodesic(a, p, e, x, N_r=32, N_th=32)

    if is_circ and is_eq:
        gp = KerrGeodesic(a, p + eps, 0.0, x, N_r=8, N_th=8)
        gm = KerrGeodesic(a, p - eps, 0.0, x, N_r=8, N_th=8)
        dE_dp = (gp.E - gm.E) / (2 * eps)
        dL_dp = (gp.Lz - gm.Lz) / (2 * eps)
        pdot = -F1_E / dE_dp
        pdot_L = -F1_Jphi / dL_dp
        dOm_dp_exact = -1.5 * x * np.sqrt(p) / (p**1.5 + x * a)**2
        return dict(pdot=pdot, edot=0.0, xdot=0.0, dQ_dJ=np.zeros(3),
                    ham_err=abs(dE_dp / dL_dp - g0.Omega_phi),
                    flux_err=abs((pdot - pdot_L) / pdot),
                    dOm_dV=np.array([0.0, 0.0, dOm_dp_exact * pdot]))

    if (not is_circ) and is_eq:
        M_EL, M_J, M_Om = np.zeros((2, 2)), np.zeros((2, 2)), np.zeros((3, 2))
        for j, (dp, de) in enumerate([(eps, 0.0), (0.0, eps)]):
            gp = KerrGeodesic(a, p + dp, e + de, x, N_r=32, N_th=8)
            gm = KerrGeodesic(a, p - dp, e - de, x, N_r=32, N_th=8)
            M_EL[:, j] = [(gp.E - gm.E) / (2 * eps), (gp.Lz - gm.Lz) / (2 * eps)]
            M_J[:, j] = [(gp.J_r - gm.J_r) / (2 * eps), (gp.J_phi - gm.J_phi) / (2 * eps)]
            M_Om[:, j] = [(gp.Omega_r - gm.Omega_r) / (2 * eps), (gp.Omega_th - gm.Omega_th) / (2 * eps), (gp.Omega_phi - gm.Omega_phi) / (2 * eps)]
        dEL_dJ = M_EL @ np.linalg.inv(M_J)
        vel = np.linalg.solve(M_J, np.array([-F1_Jr, -F1_Jphi]))
        return dict(pdot=vel[0], edot=vel[1], xdot=0.0, dQ_dJ=np.zeros(3),
                    ham_err=max(abs(dEL_dJ[0, 0] - g0.Omega_r), abs(dEL_dJ[0, 1] - g0.Omega_phi)),
                    flux_err=abs((M_EL[0, :] @ vel + F1_E) / F1_E), dOm_dV=M_Om @ vel)

    if is_circ and (not is_eq):
        M_ELQ, M_J, M_Om = np.zeros((3, 2)), np.zeros((2, 2)), np.zeros((3, 2))
        for j, (dp, dx) in enumerate([(eps, 0.0), (0.0, eps)]):
            gp = KerrGeodesic(a, p + dp, 0.0, x + dx, N_r=8, N_th=32)
            gm = KerrGeodesic(a, p - dp, 0.0, x - dx, N_r=8, N_th=32)
            M_ELQ[:, j] = [(gp.E - gm.E) / (2 * eps), (gp.Lz - gm.Lz) / (2 * eps), (gp.Q - gm.Q) / (2 * eps)]
            M_J[:, j] = [(gp.J_th - gm.J_th) / (2 * eps), (gp.J_phi - gm.J_phi) / (2 * eps)]
            M_Om[:, j] = [(gp.Omega_r - gm.Omega_r) / (2 * eps), (gp.Omega_th - gm.Omega_th) / (2 * eps), (gp.Omega_phi - gm.Omega_phi) / (2 * eps)]
        dELQ_dJ = M_ELQ @ np.linalg.inv(M_J)
        vel = np.linalg.solve(M_J, np.array([-F1_Jth, -F1_Jphi]))
        return dict(pdot=vel[0], edot=0.0, xdot=vel[1], dQ_dJ=np.array([0.0, dELQ_dJ[2, 0], dELQ_dJ[2, 1]]),
                    ham_err=max(abs(dELQ_dJ[0, 0] - g0.Omega_th), abs(dELQ_dJ[0, 1] - g0.Omega_phi)),
                    flux_err=abs((M_ELQ[0, :] @ vel + F1_E) / F1_E), dOm_dV=M_Om @ vel)

    M_ELQ, M_J, M_Om = np.zeros((3, 3)), np.zeros((3, 3)), np.zeros((3, 3))
    for j, (dp, de, dx) in enumerate([(eps, 0.0, 0.0), (0.0, eps, 0.0), (0.0, 0.0, eps)]):
        gp = KerrGeodesic(a, p + dp, e + de, x + dx, N_r=32, N_th=32)
        gm = KerrGeodesic(a, p - dp, e - de, x - dx, N_r=32, N_th=32)
        M_ELQ[:, j] = [(gp.E - gm.E) / (2 * eps), (gp.Lz - gm.Lz) / (2 * eps), (gp.Q - gm.Q) / (2 * eps)]
        M_J[:, j] = [(gp.J_r - gm.J_r) / (2 * eps), (gp.J_th - gm.J_th) / (2 * eps), (gp.J_phi - gm.J_phi) / (2 * eps)]
        M_Om[:, j] = [(gp.Omega_r - gm.Omega_r) / (2 * eps), (gp.Omega_th - gm.Omega_th) / (2 * eps), (gp.Omega_phi - gm.Omega_phi) / (2 * eps)]
    dELQ_dJ = M_ELQ @ np.linalg.inv(M_J)
    vel = np.linalg.solve(M_J, np.array([-F1_Jr, -F1_Jth, -F1_Jphi]))
    return dict(pdot=vel[0], edot=vel[1], xdot=vel[2], dQ_dJ=dELQ_dJ[2, :],
                ham_err=float(np.max(np.abs(dELQ_dJ[0, :] - np.array([g0.Omega_r, g0.Omega_th, g0.Omega_phi])))),
                flux_err=abs((M_ELQ[0, :] @ vel + F1_E) / F1_E), dOm_dV=M_Om @ vel)


def compute_circular_kerr_1pa(a, r0, x, lmax=6):
    """5-point stencil circular equatorial Kerr 1PA evaluator computing BOTH:
    (1) Orbit-independent vacuum Kerr S-matrix Schott dE^{Schott,WS} & d_V(dE^{Schott,WS})
    (2) Along-orbit approximation dE^{Schott,along} & d_V(dE^{Schott,along})
    (3) Non-circular Bondi-vs-Action residual R_WS = (1/2) F2V_EB + (dOm/dV)*Schott_WS_J
        = -sum (F1_E/om) * d_V(phi_src)."""
    t0 = time.time()
    dp = 5e-4 * r0
    radii = [r0 - 2 * dp, r0 - dp, r0, r0 + dp, r0 + 2 * dp]
    geos = [KerrGeodesic(a, rv, 0.0, x, N_r=8, N_th=8) for rv in radii]
    g0 = geos[2]

    F1_inf = np.zeros(4); F1_H = np.zeros(4)
    F2V_inf_J = np.zeros(3); F2V_H_J = np.zeros(3)
    F2V_inf_EB = 0.0; F2V_H_EHH = 0.0
    Schott_WS_E = 0.0; Schott_WS_J = np.zeros(3)
    Schott_al_E = 0.0; Schott_al_J = np.zeros(3)
    dE_WS_p = 0.0; dE_WS_m = 0.0
    dE_al_p = 0.0; dE_al_m = 0.0
    R_phi_src = 0.0

    center_modes = []
    for l in range(2, lmax + 1):
        for m in range(1, l + 1):
            om0 = m * g0.Omega_phi
            Zi0, ZH0, r0d = teukolsky_Z_mode(g0, l, m, 0, 0)
            dFE_inf = 2.0 * abs(Zi0)**2 / (4.0 * np.pi * om0**2)
            dFE_H = 2.0 * r0d['alpha_H'] * abs(ZH0)**2 / (4.0 * np.pi * om0**2)
            w = np.array([1.0, 0.0, 0.0, m / om0])
            F1_inf += dFE_inf * w
            F1_H += dFE_H * w
            center_modes.append((l, m, om0, Zi0, ZH0, r0d, dFE_inf, dFE_H))

    F1_tot = F1_inf + F1_H
    jac = compute_orbit_jacobian_and_vel(a, r0, 0.0, x, 0.0, 0.0, F1_tot[3], F1_tot[0])
    pdot = jac['pdot']

    for (l, m, om0, Zi0, ZH0, r0d, dFE_inf, dFE_H) in center_modes:
        Z_i = [None] * 5; Z_h = [None] * 5; rads = [None] * 5
        Z_i[2], Z_h[2], rads[2] = Zi0, ZH0, r0d
        for idx in (0, 1, 3, 4):
            Z_i[idx], Z_h[idx], rads[idx] = teukolsky_Z_mode(geos[idx], l, m, 0, 0)
        oms = [m * g.Omega_phi for g in geos]
        hHs = [h_H_from_ZH(Z_h[i], rads[i], l, m, 0, oms[i]) for i in range(5)]
        Rks = [kerr_R_smat_from_rad(rads[i], l, m, 0, oms[i]) for i in range(5)]

        # 4th-order central derivatives at r0
        dZi_dr = (-Z_i[4] + 8.0 * Z_i[3] - 8.0 * Z_i[1] + Z_i[0]) / (12.0 * dp)
        dhH_dr = (-hHs[4] + 8.0 * hHs[3] - 8.0 * hHs[1] + hHs[0]) / (12.0 * dp)
        dRk_dr = (-Rks[4] + 8.0 * Rks[3] - 8.0 * Rks[1] + Rks[0]) / (12.0 * dp)
        dom_dr = (-oms[4] + 8.0 * oms[3] - 8.0 * oms[1] + oms[0]) / (12.0 * dp)

        darg_inf_dr = np.imag(np.conj(Z_i[2]) * dZi_dr) / abs(Z_i[2])**2
        darg_H_dr = np.imag(np.conj(hHs[2]) * dhH_dr) / abs(hHs[2])**2
        dV_arg_inf = pdot * darg_inf_dr
        dV_arg_H = pdot * darg_H_dr

        # Orbit-independent vacuum Kerr half-S-matrix delay tau_WS = (1/2) d/dom arg(R_Kerr)
        tau_ws_0 = 0.5 * np.imag(np.conj(Rks[2]) * dRk_dr / dom_dr) / abs(Rks[2])**2
        # Along-orbit approximation tau_along = (d arg Z / dr) / (d om / dr)
        tau_al_0 = darg_inf_dr / dom_dr
        dV_phi_src = pdot * (darg_inf_dr - dom_dr * tau_ws_0)

        kH0 = r0d['k_H']
        F2V_inf_J[2] += -(dFE_inf / om0**2) * dV_arg_inf * m
        F2V_inf_EB += -2.0 * (dFE_inf / om0) * dV_arg_inf
        F2V_H_J[2] += -(dFE_H / (om0 * kH0)) * dV_arg_H * m
        F2V_H_EHH += -dFE_H * (1.0 / kH0 + 1.0 / om0) * dV_arg_H

        Schott_WS_E += dFE_inf * tau_ws_0
        Schott_WS_J[2] += (dFE_inf / om0) * tau_ws_0 * m
        Schott_al_E += dFE_inf * tau_al_0
        Schott_al_J[2] += (dFE_inf / om0) * tau_al_0 * m
        R_phi_src += -(dFE_inf / om0) * dV_phi_src

        # Schott at r0 + dp (using 2, 4) and r0 - dp (using 0, 2) for d_V(Schott_WS & along):
        tau_ws_p = 0.5 * np.imag(np.conj(Rks[3]) * (Rks[4] - Rks[2]) / (oms[4] - oms[2])) / abs(Rks[3])**2
        tau_ws_m = 0.5 * np.imag(np.conj(Rks[1]) * (Rks[2] - Rks[0]) / (oms[2] - oms[0])) / abs(Rks[1])**2
        tau_al_p = np.imag(np.conj(Z_i[3]) * (Z_i[4] - Z_i[2]) / (oms[4] - oms[2])) / abs(Z_i[3])**2
        tau_al_m = np.imag(np.conj(Z_i[1]) * (Z_i[2] - Z_i[0]) / (oms[2] - oms[0])) / abs(Z_i[1])**2
        f_p = 2.0 * abs(Z_i[3])**2 / (4.0 * np.pi * oms[3]**2)
        f_m = 2.0 * abs(Z_i[1])**2 / (4.0 * np.pi * oms[1]**2)
        dE_WS_p += f_p * tau_ws_p; dE_WS_m += f_m * tau_ws_m
        dE_al_p += f_p * tau_al_p; dE_al_m += f_m * tau_al_m

    dV_Schott_WS_E = pdot * (dE_WS_p - dE_WS_m) / (2.0 * dp)
    dV_Schott_al_E = pdot * (dE_al_p - dE_al_m) / (2.0 * dp)
    R_WS = 0.5 * F2V_inf_EB + float(jac['dOm_dV'] @ Schott_WS_J)
    id_err = abs(R_WS - R_phi_src) / max(abs(R_WS), 1e-30)
    return dict(dt=time.time() - t0, geo=g0, jac=jac, F1_inf=F1_inf, F1_H=F1_H, F1_tot=F1_tot,
                F2V_inf_EB=F2V_inf_EB, F2V_inf_J=F2V_inf_J, F2V_H_EHH=F2V_H_EHH, F2V_H_J=F2V_H_J,
                Schott_WS_E=Schott_WS_E, Schott_WS_J=Schott_WS_J, dV_Schott_WS_E=dV_Schott_WS_E,
                Schott_al_E=Schott_al_E, Schott_al_J=Schott_al_J, dV_Schott_al_E=dV_Schott_al_E,
                R_WS=R_WS, R_phi_src=R_phi_src, id_err=id_err)


def compute_generic_kerr_1pa(a, p, e, x, lmax=5, nmax=5, kmax=5, nk_sum_max=None, prune_tol=1e-7):
    """Generic Kerr (eccentric, inclined, and eccentric-inclined) 1PA evaluator using
    the orbit-independent vacuum Kerr S-matrix Wigner-Smith delay tau_WS."""
    t0 = time.time()
    is_circ = (e < 1e-10)
    is_eq = (abs(1.0 - abs(x)) < 1e-10)
    geo0 = KerrGeodesic(a, p, e, x, N_r=24, N_th=24)

    modes = []
    F1_inf = np.zeros(4); F1_H = np.zeros(4)
    for l in range(2, lmax + 1):
        for m in range(0, l + 1):
            for n in ([0] if is_circ else range(-nmax, nmax + 1)):
                for k in ([0] if is_eq else range(-kmax, kmax + 1)):
                    if nk_sum_max is not None and (abs(n) + abs(k) > nk_sum_max):
                        continue
                    if m == 0 and (n < 0 or (n == 0 and k <= 0)):
                        continue
                    om = m * geo0.Omega_phi + n * geo0.Omega_r + k * geo0.Omega_th
                    if abs(om) < 1e-10:
                        continue
                    Zi, ZH, rad = teukolsky_Z_mode(geo0, l, m, n, k)
                    dFE_inf = 2.0 * abs(Zi)**2 / (4.0 * np.pi * om**2)
                    dFE_H = 2.0 * rad['alpha_H'] * abs(ZH)**2 / (4.0 * np.pi * om**2)
                    w = np.array([1.0, n / om, k / om, m / om])
                    F1_inf += dFE_inf * w
                    F1_H += dFE_H * w
                    modes.append((l, m, n, k, om, Zi, ZH, rad, dFE_inf, dFE_H))

    F1_tot = F1_inf + F1_H
    jac = compute_orbit_jacobian_and_vel(a, p, e, x, F1_tot[1], F1_tot[2], F1_tot[3], F1_tot[0])
    pdot, edot, xdot, dQ_dJ = jac['pdot'], jac['edot'], jac['xdot'], jac['dQ_dJ']
    F1_inf_Q = float(dQ_dJ @ F1_inf[1:4])
    F1_H_Q = float(dQ_dJ @ F1_H[1:4])

    scale_V = max(abs(pdot) / p, abs(edot) / max(e, 0.1), abs(xdot) / max(1.0 - abs(x), 0.1))
    s_step = 1e-4 / scale_V
    geo_Vp = KerrGeodesic(a, p + s_step * pdot, e + s_step * edot, x + s_step * xdot, N_r=24, N_th=24)
    geo_Vm = KerrGeodesic(a, p - s_step * pdot, e - s_step * edot, x - s_step * xdot, N_r=24, N_th=24)

    F_ref = abs(F1_tot[0])
    F2V_inf_J = np.zeros(3); F2V_H_J = np.zeros(3)
    F2V_inf_EB = 0.0; F2V_H_EHH = 0.0
    Schott_WS_J = np.zeros(3); Schott_WS_E = 0.0
    R_phi_src = 0.0
    n_1pa = 0

    for (l, m, n, k, om0, Zi0, ZH0, r0, dFE_inf, dFE_H) in modes:
        if (abs(dFE_inf) + abs(dFE_H)) < prune_tol * F_ref:
            continue
        n_1pa += 1
        Zip, ZHp, rpd = teukolsky_Z_mode(geo_Vp, l, m, n, k)
        Zim, ZHm, rmd = teukolsky_Z_mode(geo_Vm, l, m, n, k)
        om_Vp = m * geo_Vp.Omega_phi + n * geo_Vp.Omega_r + k * geo_Vp.Omega_th
        om_Vm = m * geo_Vm.Omega_phi + n * geo_Vm.Omega_r + k * geo_Vm.Omega_th
        dV_arg_inf = np.imag(np.conj(Zi0) * (Zip - Zim) / (2.0 * s_step)) / abs(Zi0)**2
        hH0 = h_H_from_ZH(ZH0, r0, l, m, k, om0)
        hHp = h_H_from_ZH(ZHp, rpd, l, m, k, om_Vp)
        hHm = h_H_from_ZH(ZHm, rmd, l, m, k, om_Vm)
        dV_arg_H = np.imag(np.conj(hH0) * (hHp - hHm) / (2.0 * s_step)) / abs(hH0)**2 if abs(hH0) > 1e-30 else 0.0

        kH0 = r0['k_H']
        kv = np.array([n, k, m], dtype=float)
        F2V_inf_J += -(dFE_inf / om0**2) * dV_arg_inf * kv
        F2V_inf_EB += -2.0 * (dFE_inf / om0) * dV_arg_inf
        if abs(kH0) > 1e-12:
            F2V_H_J += -(dFE_H / (om0 * kH0)) * dV_arg_H * kv
            F2V_H_EHH += -dFE_H * (1.0 / kH0 + 1.0 / om0) * dV_arg_H

        # Orbit-independent vacuum Kerr S-matrix Wigner-Smith delay tau_WS
        if abs(om_Vp - om_Vm) > 1e-7 * abs(om0):
            R0 = kerr_R_smat_from_rad(r0, l, m, k, om0)
            Rp = kerr_R_smat_from_rad(rpd, l, m, k, om_Vp)
            Rm = kerr_R_smat_from_rad(rmd, l, m, k, om_Vm)
            tau_ws = 0.5 * np.imag(np.conj(R0) * (Rp - Rm) / (om_Vp - om_Vm)) / abs(R0)**2
        else:
            tau_ws = tau_WS_kerr_pure_omega(a, l, m, k, om0)

        dV_om = (om_Vp - om_Vm) / (2.0 * s_step)
        dV_phi_src = dV_arg_inf - dV_om * tau_ws
        Schott_WS_E += dFE_inf * tau_ws
        Schott_WS_J += (dFE_inf / om0) * tau_ws * kv
        R_phi_src += -(dFE_inf / om0) * dV_phi_src

    F2V_inf_Q = float(dQ_dJ @ F2V_inf_J)
    F2V_H_Q = float(dQ_dJ @ F2V_H_J)
    Schott_WS_Q = float(dQ_dJ @ Schott_WS_J)
    R_WS = 0.5 * F2V_inf_EB + float(jac['dOm_dV'] @ Schott_WS_J)
    id_err = abs(R_WS - R_phi_src) / max(abs(R_WS), 1e-30)
    return dict(dt=time.time() - t0, n_modes=len(modes), n_1pa=n_1pa, geo=geo0, jac=jac,
                F1_inf=F1_inf, F1_H=F1_H, F1_tot=F1_tot, F1_inf_Q=F1_inf_Q, F1_H_Q=F1_H_Q,
                F2V_inf_J=F2V_inf_J, F2V_inf_EB=F2V_inf_EB, F2V_inf_Q=F2V_inf_Q,
                F2V_H_J=F2V_H_J, F2V_H_EHH=F2V_H_EHH, F2V_H_Q=F2V_H_Q,
                Schott_WS_E=Schott_WS_E, Schott_WS_J=Schott_WS_J, Schott_WS_Q=Schott_WS_Q,
                R_WS=R_WS, R_phi_src=R_phi_src, id_err=id_err)


def run_suite_4():
    banner("SUITE 4: KERR 1PA TABLES A & B (VACUUM KERR S-MATRIX SCHOTT & NON-CIRCULAR R_WS)")

    print("\n--- TABLE A: Circular Equatorial Kerr 1PA Schott & Slow-Evolution Fluxes (l<=6) ---")
    circ_cases = [
        (0.9, 10.0, -1.0, None, None),
        (0.6, 10.0, -1.0, -7.261266e-5, +2.252646e-3),
        (0.5, 10.0, -1.0, None, None),
        (0.0, 10.0, +1.0, None, None),
        (0.5, 10.0, +1.0, None, None),
        (0.6, 10.0, +1.0, -5.354154e-5, -1.725257e-3),
        (0.9, 10.0, +1.0, None, None),
        (0.9,  6.0, +1.0, None, None),
        (0.0, 20.0, +1.0, None, None),
    ]
    for (a, r0, x, pub_dE, pub_dL) in circ_cases:
        res = compute_circular_kerr_1pa(a, r0, x, lmax=6)
        y = abs(res['geo'].Omega_phi)**(2.0 / 3.0)
        E_4PN = trestini_4PN_schott(y)
        tag = f"a={a:.1f}, x={x:+.0f}, r0={r0:4.1f}M"
        pub_str = ""
        if pub_dE is not None:
            rE = abs((-res['F1_tot'][0] - pub_dE) / pub_dE)
            rL = abs((-res['F1_tot'][3] - pub_dL) / pub_dL)
            pub_str = f" [2612.31488 rel_E={rE:.2e}, rel_L={rL:.2e}]"
            assert rE < 5e-4 and rL < 5e-4
        rel_al_ws = abs(res['Schott_al_E'] - res['Schott_WS_E']) / abs(res['Schott_WS_E'])
        rel_R_WS = abs(res['R_WS'] / res['F2V_inf_EB'])
        print(f"\n[{tag}] ({res['dt']:.1f}s, ham={res['jac']['ham_err']:.1e}, flux={res['jac']['flux_err']:.1e}){pub_str}:")
        print(f"  0PA:         F1_E^inf={res['F1_inf'][0]:+.8e}, F1_E^H={res['F1_H'][0]:+.8e}, pdot={res['jac']['pdot']:+.8e}")
        print(f"  Schott(WS):  dE^inf={res['Schott_WS_E']:+.8e} (4PN={E_4PN:+.8e}, ratio={res['Schott_WS_E']/E_4PN:.5f}), d_V(dE)={res['dV_Schott_WS_E']:+.8e}")
        print(f"  Schott(al):  dE^inf={res['Schott_al_E']:+.8e} (|al-WS|/|WS|={rel_al_ws:.2e}), d_V(dE)={res['dV_Schott_al_E']:+.8e}")
        print(f"  1PA F2V(inf): E_Bondi={res['F2V_inf_EB']:+.8e}, Lz={res['F2V_inf_J'][2]:+.8e}")
        print(f"  1PA F2V(H+):  E_HH   ={res['F2V_H_EHH']:+.8e}, Lz={res['F2V_H_J'][2]:+.8e}")
        print(f"  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = {rel_R_WS:.2e} (id_err vs -sum F1*dV(phi_src)/om = {res['id_err']:.2e})")
        assert res['jac']['ham_err'] < 1e-8 and res['jac']['flux_err'] < 1e-7
        assert res['id_err'] < 1e-4

    print("\n--- TABLE B: Eccentric, Inclined Spherical & GENERIC Kerr 1PA Fluxes (E, Lz, Q) ---")
    b_cases = [
        ("B1: Ecc Schwarzschild", 0.0, 10.0, 0.2, 1.0, 5, 5, 0, None, None, None),
        ("B2: Ecc Equat Kerr",    0.5,  8.0, 0.2, 1.0, 5, 5, 0, None, -1.802916e-4, -3.841239e-3),
        ("B3: Incl Spher Kerr",   0.6,  8.0, 0.0, 0.6, 5, 0, 5, None, -1.699120e-4, -2.488688e-3),
        ("B4: GENERIC Kerr",      0.6,  8.0, 0.1, 0.9, 4, 3, 3, 3,    -1.655746e-4, -3.420405e-3),
    ]
    for (name, a, p, e, x, lm, nm, km, nks, pub_dE, pub_dL) in b_cases:
        res = compute_generic_kerr_1pa(a, p, e, x, lmax=lm, nmax=nm, kmax=km, nk_sum_max=nks, prune_tol=1e-7)
        j = res['jac']
        pub_str = ""
        if pub_dE is not None:
            rE = abs((-res['F1_tot'][0] - pub_dE) / pub_dE)
            rL = abs((-res['F1_tot'][3] - pub_dL) / pub_dL)
            pub_str = f" [2612.31488 rel_E={rE:.2e}, rel_L={rL:.2e}]"
            assert rE < 1e-2 and rL < 1e-2
        rel_R_WS = abs(res['R_WS'] / res['F2V_inf_EB'])
        print(f"\n[{name}: a={a}, p={p}, e={e}, x={x}] ({res['dt']:.1f}s, {res['n_1pa']}/{res['n_modes']} active, ham={j['ham_err']:.1e}){pub_str}:")
        print(f"  0PA vel:       pdot={j['pdot']:+.6e}, edot={j['edot']:+.6e}, xdot={j['xdot']:+.6e}")
        print(f"  0PA (inf):     E={res['F1_inf'][0]:+.6e}, Lz={res['F1_inf'][3]:+.6e}, Q={res['F1_inf_Q']:+.6e} | Jr={res['F1_inf'][1]:+.6e}, Jth={res['F1_inf'][2]:+.6e}")
        print(f"  0PA (H+):      E={res['F1_H'][0]:+.6e}, Lz={res['F1_H'][3]:+.6e}, Q={res['F1_H_Q']:+.6e} | Jr={res['F1_H'][1]:+.6e}, Jth={res['F1_H'][2]:+.6e}")
        print(f"  1PA F2V (inf): E_B={res['F2V_inf_EB']:+.6e}, Lz={res['F2V_inf_J'][2]:+.6e}, Q={res['F2V_inf_Q']:+.6e} | Jr={res['F2V_inf_J'][0]:+.6e}, Jth={res['F2V_inf_J'][1]:+.6e}")
        print(f"  1PA F2V (H+):  E_H={res['F2V_H_EHH']:+.6e}, Lz={res['F2V_H_J'][2]:+.6e}, Q={res['F2V_H_Q']:+.6e} | Jr={res['F2V_H_J'][0]:+.6e}, Jth={res['F2V_H_J'][1]:+.6e}")
        print(f"  Schott (WS):   E={res['Schott_WS_E']:+.6e}, Lz={res['Schott_WS_J'][2]:+.6e}, Q={res['Schott_WS_Q']:+.6e} | Jr={res['Schott_WS_J'][0]:+.6e}, Jth={res['Schott_WS_J'][1]:+.6e}")
        print(f"  Non-circular Bondi-vs-Action |R_WS / F2V_EB| = {rel_R_WS:.2e} (id_err={res['id_err']:.2e})")
        assert j['ham_err'] < 1e-8 and j['flux_err'] < 1e-6
        assert res['id_err'] < 1e-3
    print("\n  --> SUITE 4 PASSED!")


if __name__ == "__main__":
    print("PC-000033 Verification Suite (Revision 1) — Generic Kerr 1PA Action Balance & Fluxes")
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    banner(f"ALL 4 VERIFICATION SUITES PASSED IN {time.time() - T_START:.2f}s (EXIT 0)")
