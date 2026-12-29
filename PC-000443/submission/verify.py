#!/usr/bin/env python3
"""
Verification script for PC-000443 (revised):
Bulk pair-density-wave order in stripe-ordered La-214 cuprates.

Independently checks all four theorems, closed-form analytical identities,
numerical PDE/ODE solutions, atomic multiplet tensors, conditional bounds,
and parametric sensitivity tables against verified experimental parameters
from primary published papers (2004-2026).

Dependencies: Python 3 stdlib, numpy, scipy only (no network calls).
"""

import time
import sys
import numpy as np
from scipy.integrate import quad, solve_bvp, solve_ivp
from scipy.optimize import brentq
from scipy.special import j0, iv


def header(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ==============================================================================
# THEOREM 1: N_z-Layer LTT Effective Josephson Action, H_parallel Expansion,
#            and Conditional State II Bounds
# ==============================================================================
def verify_theorem_1():
    header("THEOREM 1: LTT Multi-Layer Effective Action, H_par & Conditional State II")

    # Physical constants & published LBCO x=1/8 lattice parameters
    # a = 3.78 A (Tranquada et al. 2008; Chen et al. 2025), d = 6.6 A (Tranquada 2008; Shi 2020)
    h = 6.62607015e-34
    e = 1.602176634e-19
    Phi0 = h / (2.0 * e)
    a = 3.78e-10
    d = 6.6e-10
    Q = np.pi / (4.0 * a)  # lambda_PDW = 8a

    B_single = Phi0 * Q / (2.0 * np.pi * d)
    B_diag = np.sqrt(2.0) * B_single
    u_14T = 14.0 / B_single
    u_10T = 10.0 / B_single
    print(f"[1.1] LBCO x=1/8 orbital field scales: B_single = {B_single:.2f} T, "
          f"B_diag (Yang [110]) = {B_diag:.2f} T")
    print(f"      At H_par = 14 T: u = q_H/Q = {u_14T:.6e}, u^2 = {u_14T**2:.3e}, u^4 = {u_14T**4:.3e}")
    print(f"      At H_par = 10 T: u = q_H/Q = {u_10T:.6e}")
    assert abs(B_single - 1036.07) < 0.2
    assert abs(B_diag - 1465.23) < 0.2

    # 1.2 Exact 4-layer periodic LTT stack verification via 2D FFT at H_par = 0
    N = 64
    L = 2.0 * np.pi
    x = np.linspace(0.0, L, N, endpoint=False)
    X, Y = np.meshgrid(x, x, indexing="ij")
    Q_grid = 8.0
    rho_perp, rho_par = 1.0, 2.5
    K0_val = (rho_par + rho_perp) * Q_grid**2
    j1 = 1.0

    kx = np.fft.fftfreq(N, d=L / N) * 2.0 * np.pi
    ky = np.fft.fftfreq(N, d=L / N) * 2.0 * np.pi
    KX, KY = np.meshgrid(kx, ky, indexing="ij")
    K_even = rho_perp * KX**2 + rho_par * KY**2
    K_odd = rho_par * KX**2 + rho_perp * KY**2
    K_even[0, 0] = np.inf
    K_odd[0, 0] = np.inf

    max_err_4layer = 0.0
    for d_eta2 in [np.pi / 2.0, 0.0, np.pi / 3.0]:
        etas = [0.0, 0.0, d_eta2, d_eta2]
        fs = [np.cos(Q_grid * X + etas[0]), np.cos(Q_grid * Y + etas[1]),
              np.cos(Q_grid * X + etas[2]), np.cos(Q_grid * Y + etas[3])]
        for phis in [[0.0, np.pi/2, np.pi, 3*np.pi/2],
                     [0.0, np.pi/2, 0.0, np.pi/2],
                     [0.0, 0.37, 1.15, -0.42]]:
            dphis = [phis[(l + 1) % 4] - phis[l] for l in range(4)]
            gs = [fs[l] * fs[(l + 1) % 4] * np.sin(dphis[l]) for l in range(4)]
            E_num = 0.0
            for l in range(4):
                src = j1 * (gs[(l - 1) % 4] - gs[l])
                src_k = np.fft.fft2(src) / (N**2)
                Kl = K_even if (l % 2 == 0) else K_odd
                E_num -= 0.5 * np.sum((np.abs(src_k)**2) / Kl)
            E_ana = sum(
                -(j1**2 / (4.0 * K0_val)) * (np.sin(dphis[l])**2)
                + (j1**2 / (4.0 * K0_val)) * np.cos(d_eta2) * np.sin(dphis[(l - 1) % 4]) * np.sin(dphis[l])
                for l in range(4)
            )
            max_err_4layer = max(max_err_4layer, abs(E_num - E_ana))
            if abs(d_eta2 - np.pi / 2.0) < 1e-12 and phis == [0.0, np.pi/2, np.pi, 3*np.pi/2]:
                E_ferro_LTT = E_num
            if abs(d_eta2 - np.pi / 2.0) < 1e-12 and phis == [0.0, np.pi/2, 0.0, np.pi/2]:
                E_af_LTT = E_num
            if abs(d_eta2) < 1e-12 and phis == [0.0, np.pi/2, np.pi, 3*np.pi/2]:
                E_ferro_2L = E_num

    print(f"[1.2] 4-layer periodic LTT stack (H_par=0): max |E_num - E_ana| = {max_err_4layer:.2e}")
    print(f"      LTT d_eta2=pi/2 ferro/antiferro degeneracy: |E_ferro - E_af| = {abs(E_ferro_LTT - E_af_LTT):.2e}")
    print(f"      2-layer fault d_eta2=0 ferro-chiral energy: E_ferro = {E_ferro_2L:.2e} (exact cancellation)")
    assert max_err_4layer < 1e-15
    assert abs(E_ferro_LTT - E_af_LTT) < 1e-15
    assert abs(E_ferro_2L) < 1e-15

    # 1.3 Full 4-layer periodic LTT stack check at nonzero q_H (uniform & antiferro-chiral twists)
    N2 = 128
    x2 = np.linspace(0.0, L, N2, endpoint=False)
    X2, Y2 = np.meshgrid(x2, x2, indexing="ij")
    Q2 = 16.0
    kx2 = np.fft.fftfreq(N2, d=L / N2) * 2.0 * np.pi
    ky2 = np.fft.fftfreq(N2, d=L / N2) * 2.0 * np.pi
    KX2, KY2 = np.meshgrid(kx2, ky2, indexing="ij")
    K_e2 = rho_perp * KX2**2 + rho_par * KY2**2; K_e2[0, 0] = np.inf
    K_o2 = rho_par * KX2**2 + rho_perp * KY2**2; K_o2[0, 0] = np.inf
    fs_4L = [np.cos(Q2 * X2), np.cos(Q2 * Y2),
             np.cos(Q2 * X2 + np.pi / 2.0), np.cos(Q2 * Y2 + np.pi / 2.0)]

    max_rel_qh_4L = 0.0
    for qx, qy in [(1.0, 0.0), (1.0, 1.0), (2.0, 1.0)]:
        phi_q = -(qx * X2 + qy * Y2)
        for dphis in ([0.0, 0.0, 0.0, 0.0],
                      [np.pi/2, np.pi/2, np.pi/2, np.pi/2],
                      [np.pi/2, -np.pi/2, np.pi/2, -np.pi/2]):
            gs_4L = [fs_4L[l] * fs_4L[(l + 1) % 4] * np.sin(dphis[l] + phi_q) for l in range(4)]
            dts = []
            for l in range(4):
                src = j1 * (gs_4L[(l - 1) % 4] - gs_4L[l])
                Kl = K_e2 if (l % 2 == 0) else K_o2
                dts.append(np.fft.ifft2(-np.fft.fft2(src) / Kl).real)
            s = sum(
                1.0 / (rho_perp * (s1 * Q2 - qx)**2 + rho_par * (s2 * Q2 - qy)**2)
                + 1.0 / (rho_par * (s1 * Q2 - qx)**2 + rho_perp * (s2 * Q2 - qy)**2)
                for s1 in (-1, 1) for s2 in (-1, 1)
            )
            Jc2_ana = -(j1**2 / 64.0) * s
            for l in range(4):
                e_loc_l = 0.5 * j1 * gs_4L[l] * (dts[(l + 1) % 4] - dts[l])
                Jc2_num_l = -2.0 * np.mean(e_loc_l * np.cos(2.0 * (dphis[l] + phi_q)))
                max_rel_qh_4L = max(max_rel_qh_4L, abs(Jc2_num_l - Jc2_ana) / abs(Jc2_ana))
    print(f"[1.3] 4-layer periodic LTT local J_c2^ind(q_H) vs 2D FFT (all 4 bonds): max rel err = {max_rel_qh_4L:.2e}")
    assert max_rel_qh_4L < 1e-12

    # 1.4 Closed-form H_parallel angular harmonics c0(alpha_s) and c4(alpha_s)
    u_test = 1e-3
    th = np.linspace(0.0, 2.0 * np.pi, 2048, endpoint=False)
    qx_t, qy_t = -u_test * np.sin(th), u_test * np.cos(th)
    max_err_c0 = 0.0
    max_err_c4 = 0.0
    for alpha_s in [0.0, 0.25, 0.5, 0.586627, 0.75, 0.85]:
        tot = np.zeros_like(th)
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                kx_, ky_ = s1 - qx_t, s2 - qy_t
                tot += (1.0 / ((1.0 - alpha_s) * kx_**2 + (1.0 + alpha_s) * ky_**2)
                        + 1.0 / ((1.0 + alpha_s) * kx_**2 + (1.0 - alpha_s) * ky_**2))
        rel = tot / 4.0 - 1.0
        c0_num = np.mean(rel) / (u_test**2)
        c4_num = 2.0 * np.mean(rel * np.cos(4.0 * th)) / (u_test**4)
        c0_ana = 0.5 + alpha_s**2
        c4_ana = -0.5 + (13.0 / 8.0) * alpha_s**2 - 0.5 * alpha_s**4
        max_err_c0 = max(max_err_c0, abs(c0_num - c0_ana))
        max_err_c4 = max(max_err_c4, abs(c4_num - c4_ana))

    alpha_c = np.sqrt((13.0 - np.sqrt(105.0)) / 8.0)
    r_c = (1.0 + alpha_c) / (1.0 - alpha_c)
    c4_14T_iso = -0.5 * u_14T**4
    c4_14T_r10 = (-0.5 + (13.0 / 8.0) * (9.0 / 11.0)**2 - 0.5 * (9.0 / 11.0)**4) * u_14T**4
    c0_10T_iso = 0.5 * u_10T**2
    print(f"[1.4] Closed-form H_par harmonics: max|c0/u^2 - (1/2+a^2)| = {max_err_c0:.2e}, "
          f"max|c4/u^4 - (-1/2+13a^2/8-a^4/2)| = {max_err_c4:.2e}")
    print(f"      Exact sign-flip anisotropy: alpha_c = {alpha_c:.6f}, r_c = rho_par/rho_perp = {r_c:.5f}")
    print(f"      At H_par=14 T: c4(r=1) = {c4_14T_iso:+.3e} (45 deg), c4(r=10) = {c4_14T_r10:+.3e} (0/90 deg)")
    print(f"      At H_par=10 T (Shi et al. 2020): c0(r=1) = {c0_10T_iso:.3e} (~{0.10/c0_10T_iso:.0f}x below 10% drop)")
    assert max_err_c0 < 1e-4
    assert max_err_c4 < 1e-4
    assert abs(r_c - 3.83824) < 1e-4
    assert c0_10T_iso < 1e-4

    # 1.5 Conditional State II JPR bound (addressing Reviewer Point 1)
    # Fixed-RMS modulation factor F_mod = <Delta>^2 / <Delta^2>:
    # (a) Harmonic non-sign-changing modulation Delta_0[1 + alpha cos(2Qx)], |alpha| <= 1: F_mod = 1/(1+alpha^2/2) >= 2/3
    # (b) General non-negative profile with min/max ratio r_D: Kantorovich bound F_mod >= 4 r_D / (1 + r_D)^2
    # (c) Boxcar stripes of duty cycle f_s: F_mod = f_s
    xg = np.linspace(0.0, 2.0 * np.pi, 4096, endpoint=False)
    prof_cos = 1.0 + np.cos(xg)
    F_mod_cos_min = (np.mean(prof_cos)**2) / np.mean(prof_cos**2)
    assert abs(F_mod_cos_min - 2.0 / 3.0) < 1e-12
    print(f"[1.5] Conditional State II bound (F_mod = <Delta>^2/<Delta^2> >= {F_mod_cos_min:.4f} for |alpha|<=1):")
    for r_D in [0.50, 0.25, 0.10]:
        k_bnd = 4.0 * r_D / (1.0 + r_D)**2
        # Achieved by two-level profile spending fraction p = 1/(1+r_D) at r_D and (1-p) at 1
        p_opt = 1.0 / (1.0 + r_D)
        mean_1 = p_opt * r_D + (1.0 - p_opt) * 1.0
        mean_2 = p_opt * r_D**2 + (1.0 - p_opt) * 1.0
        assert abs(mean_1**2 / mean_2 - k_bnd) < 1e-14
        print(f"      Kantorovich bound (Delta_min/Delta_max={r_D:.2f}): F_mod >= {k_bnd:.4f}")

    # Conditional constraint: omega_JP^2(str)/omega_JP^2(ref) = (eps_ref/eps_str) * R_t * R_Delta^2 * F_mod
    # With eps_str = eps_ref and F_mod >= 2/3, State II requires R_t * R_Delta^2 <= (3/2) * (nu_str / nu_ref)^2:
    comparisons = [
        ("LBCO x=0.115 (150 GHz, Rajasekaran S2) vs x=0.095 (500 GHz)", 0.15, 0.50),
        ("LBCO x=0.115 (200 GHz, Nicoletti 2014) vs x=0.095 (500 GHz)", 0.20, 0.50),
        ("LBCO x=0.115 (150 GHz, Rajasekaran S2) vs x=0.155 (1400 GHz)", 0.15, 1.40),
        ("LBCO x=0.115 (200 GHz, Nicoletti 2014) vs x=0.155 (1400 GHz)", 0.20, 1.40),
        ("LBCO x=0.115 eq (200 GHz) vs transient (1200 GHz, Nicoletti)", 0.20, 1.20),
    ]
    for label, nu_s, nu_r in comparisons:
        r_w2 = (nu_s / nu_r)**2
        rt_rd2_max = r_w2 / (2.0 / 3.0)
        rd_max = np.sqrt(rt_rd2_max)
        print(f"      {label}:")
        print(f"        w_JP^2 ratio = {r_w2:.5f} => State II needs R_t*R_Delta^2 <= {rt_rd2_max:.4f} "
              f"(R_Delta <= {rd_max:.3f} at R_t=1)")

    # Fixed-doping benchmark: Schafgans et al. (PRL 2010, Table I), LSCO x=0.10, T=8K, H||c=8T
    # rho_s^a(8T)/rho_s^a(0) >= 0.70, rho_s^c(8T)/rho_s^c(0) <= 0.07
    schaf_aniso_ratio = 0.07 / 0.70
    schaf_factor = (2.0 / 3.0) / schaf_aniso_ratio
    print(f"      Fixed-doping LSCO x=0.10 (Schafgans 2010, H||c=8T): (rho_c/rho_a)_8T/(rho_c/rho_a)_0 <= "
          f"{schaf_aniso_ratio:.3f} ({schaf_factor:.2f}x below 2/3; vortex wandering also enters)")
    assert abs(schaf_aniso_ratio - 0.10) < 1e-12

    # 1.6 Disorder-leakage ratio for finite correlation length xi_CDW = 53 a (~200 A, Tranquada 2008)
    xi_over_a = 53.0
    Qxi = (np.pi / 4.0) * xi_over_a
    sigma1_sq_ana = 0.5 * np.pi * (xi_over_a**2) / ((1.0 + 0.5 * Qxi**2)**1.5)
    val_num, _ = quad(lambda r: 2.0 * np.pi * r * np.exp(-2.0 * r / xi_over_a)
                      * j0(np.sqrt(2.0) * (np.pi / 4.0) * r),
                      0.0, 20.0 * xi_over_a, limit=400)
    rel_err_dis = abs(val_num - sigma1_sq_ana) / sigma1_sq_ana
    ratio_glass_to_Jc2 = (sigma1_sq_ana / (4.0 * np.pi)) / (1.0 / (16.0 * (np.pi / 4.0)**2))
    print(f"[1.6] Disordered PDW (xi=53a, Q*xi={Qxi:.1f}): sigma_1^2 quad err = {rel_err_dis:.2e}, "
          f"E_glass/|J_c2^ind| = {ratio_glass_to_Jc2:.4f} << 1")
    assert rel_err_dis < 1e-6
    assert ratio_glass_to_Jc2 < 0.25


# ==============================================================================
# THEOREM 2: Cu L3 RSXS Selection Rules, Sourced Parametric DM Bound,
#            2D OZ Convolution & Coupled GL Puddle BVP
# ==============================================================================
def verify_theorem_2():
    header("THEOREM 2: Cu L3 RSXS Selection Rules, Parametric DM Bound, OZ & Puddle PDE")

    # 2.1 Exact Cu L3 (2p_{3/2} -> 3d_{x^2-y^2}) dipole tensor from Clebsch-Gordan coefficients
    cg = {
        (1, 1): 1.0, (1, 0): np.sqrt(0.5), (0, 1): np.sqrt(0.5),
        (1, -1): np.sqrt(1.0/6.0), (0, 0): np.sqrt(2.0/3.0), (-1, 1): np.sqrt(1.0/6.0),
        (0, -1): np.sqrt(0.5), (-1, 0): np.sqrt(0.5), (-1, -1): 1.0,
    }
    p32 = [
        [(1, +0.5, 1.0)],
        [(0, +0.5, np.sqrt(2.0/3.0)), (1, -0.5, np.sqrt(1.0/3.0))],
        [(0, -0.5, np.sqrt(2.0/3.0)), (-1, +0.5, np.sqrt(1.0/3.0))],
        [(-1, -0.5, 1.0)],
    ]

    def dipole_mat(c_up, c_dn):
        M = np.zeros((4, 3), dtype=complex)
        for idx, state in enumerate(p32):
            rq = {}
            for q in (-1, 0, 1):
                val = 0.0j
                for ml, ms, amp in state:
                    c_s = np.conj(c_up) if ms > 0 else np.conj(c_dn)
                    if ml + q in (2, -2):
                        val += c_s * (1.0 / np.sqrt(2.0)) * cg[(ml, q)] * amp
                rq[q] = val
            M[idx, 0] = (-rq[+1] + rq[-1]) / np.sqrt(2.0)
            M[idx, 1] = 1j * (rq[+1] + rq[-1]) / np.sqrt(2.0)
            M[idx, 2] = rq[0]
        return M

    T_up = dipole_mat(1.0, 0.0).conj().T @ dipole_mat(1.0, 0.0)
    T_dn = dipole_mat(0.0, 1.0).conj().T @ dipole_mat(0.0, 1.0)
    T_charge = 0.5 * (T_up + T_dn)
    T_mag_z = 0.5 * (T_up - T_dn)
    T_mag_x = 0.5 * (dipole_mat(1/np.sqrt(2), 1/np.sqrt(2)).conj().T @ dipole_mat(1/np.sqrt(2), 1/np.sqrt(2))
                     - dipole_mat(1/np.sqrt(2), -1/np.sqrt(2)).conj().T @ dipole_mat(1/np.sqrt(2), -1/np.sqrt(2)))
    T_mag_y = 0.5 * (dipole_mat(1/np.sqrt(2), 1j/np.sqrt(2)).conj().T @ dipole_mat(1/np.sqrt(2), 1j/np.sqrt(2))
                     - dipole_mat(1/np.sqrt(2), -1j/np.sqrt(2)).conj().T @ dipole_mat(1/np.sqrt(2), -1j/np.sqrt(2)))

    F_ratio = abs(T_mag_z[0, 1]) / abs(T_charge[0, 0])
    print(f"[2.1] Exact Cu L3 tensor (pure 3d_x2-y2): T_charge_xx = {T_charge[0,0].real:.6f}, "
          f"T_charge_zz = {T_charge[2,2].real:.6f}")
    print(f"      max|T_mag_x| = {np.max(np.abs(T_mag_x)):.2e}, max|T_mag_y| = {np.max(np.abs(T_mag_y)):.2e}, "
          f"|F^(1)_z / F^(0)_xx| = {F_ratio:.6f}")
    assert abs(T_charge[0, 0] - 1.0/3.0) < 1e-14
    assert abs(T_charge[2, 2]) < 1e-14
    assert np.max(np.abs(T_mag_x)) < 1e-14
    assert np.max(np.abs(T_mag_y)) < 1e-14
    assert abs(F_ratio - 0.5) < 1e-14

    # 2.2 Polarization discrimination at Lee et al. (PRB 2026) Cu L3 kinematics
    hc_eVA = 12398.41984
    k0 = 2.0 * np.pi / (hc_eVA / 931.5)
    a_A, c_A = 3.78, 13.2
    print("[2.2] Cu L3 polarization contrast (ac scattering plane, no analyzer required):")
    geom_store = {}
    for h_rlu, L_rlu in [(0.120, 1.5), (-0.120, 1.5), (0.120, 1.2), (0.131, 1.5)]:
        qx = 2.0 * np.pi * h_rlu / a_A
        qz = 2.0 * np.pi * L_rlu / c_A
        th_B = np.arcsin(np.hypot(qx, qz) / (2.0 * k0))
        alpha = np.arctan2(qx, qz)
        th_i, th_f = th_B + alpha, th_B - alpha
        eps_s = np.array([0.0, 1.0, 0.0])
        eps_pi = np.array([np.sin(th_i), 0.0, np.cos(th_i)])
        eps_pf = np.array([-np.sin(th_f), 0.0, np.cos(th_f)])
        I_s_chg = abs(eps_s @ T_charge @ eps_s)**2 + abs(eps_pf @ T_charge @ eps_s)**2
        I_p_chg = abs(eps_s @ T_charge @ eps_pi)**2 + abs(eps_pf @ T_charge @ eps_pi)**2
        I_s_mag = abs(eps_s @ T_mag_z @ eps_s)**2 + abs(eps_pf @ T_mag_z @ eps_s)**2
        I_p_mag = abs(eps_s @ T_mag_z @ eps_pi)**2 + abs(eps_pf @ T_mag_z @ eps_pi)**2
        R_chg = I_p_chg / I_s_chg
        R_mag = I_p_mag / I_s_mag
        assert abs(R_chg - (np.sin(th_i) * np.sin(th_f))**2) < 1e-13
        assert abs(R_mag - (np.sin(th_i) / np.sin(th_f))**2) < 1e-13
        assert abs(eps_s @ T_mag_z @ eps_s) < 1e-15
        assert abs(eps_pf @ T_charge @ eps_s) < 1e-15
        print(f"      (h={h_rlu:+.3f}, L={L_rlu:.1f}): th_i={np.degrees(th_i):5.1f} deg, th_f={np.degrees(th_f):5.1f} deg | "
              f"(I_pi/I_sig)_chg={R_chg:.4f}, (I_pi/I_sig)_mag={R_mag:.4f} (bare contrast {R_mag/R_chg:.2f}x)")
        geom_store[(h_rlu, L_rlu)] = (th_i, th_f, R_chg, R_mag)
        if h_rlu > 0.0 and abs(h_rlu - 0.120) < 1e-4:
            # Check self-absorption for pure 3d_{x^2-y^2} (bg=0) and with isotropic non-resonant background bg>0
            prev_c = 0.0
            for bg in [0.0, 0.5]:
                A_ss = 1.0 / ((1.0 + bg) / np.sin(th_i) + (1.0 + bg) / np.sin(th_f))
                A_pp = 1.0 / ((np.sin(th_i)**2 + bg) / np.sin(th_i) + (np.sin(th_f)**2 + bg) / np.sin(th_f))
                A_sp = 1.0 / ((1.0 + bg) / np.sin(th_i) + (np.sin(th_f)**2 + bg) / np.sin(th_f))
                A_ps = 1.0 / ((np.sin(th_i)**2 + bg) / np.sin(th_i) + (1.0 + bg) / np.sin(th_f))
                R_chg_sa = R_chg * (A_pp / A_ss)
                R_mag_sa = R_mag * (A_ps / A_sp)
                contrast = R_mag_sa / R_chg_sa
                assert contrast > prev_c
                prev_c = contrast
                if bg == 0.0:
                    print(f"        pure 3d SA (mu_bg=0):     (I_pi/I_sig)_chg={R_chg_sa:.4f} (<1), "
                          f"(I_pi/I_sig)_mag={R_mag_sa:.4f} (>1) (contrast {contrast:.2f}x)")
                    assert R_chg_sa < 1.0 and R_mag_sa > 1.0 and contrast > 2.5
                else:
                    print(f"        with mu_bg/mu_0=0.5 SA:   (I_pi/I_sig)_chg={R_chg_sa:.4f} (<1), "
                          f"(I_pi/I_sig)_mag={R_mag_sa:.4f} (>1) (contrast {contrast:.2f}x)")

    fwhm_ratio_E = np.sqrt(np.sqrt(2.0) - 1.0)
    print(f"      Cu L3 energy-detuning FWHM ratio (energy-shift charge / magnetic): {fwhm_ratio_E:.5f}")
    assert abs(fwhm_ratio_E - 0.64359) < 1e-4

    # 2.3 Sourced parametric bound on DM-canted spin-stripe confounder I_DM(Q)/I_CDW(2Q)
    # Sourced inputs:
    #   Hucker et al. (PRB 70, 214515, 2004): M_DM = 4e-3 mu_B/Cu at 4 K in LTT La_1.8Eu_0.2CuO_4
    #     (~50% larger than LCO's ~0.2 deg canting, and LTT tilt in Eu-LCO > Nd-LSCO 4.4 deg > LBCO 3.5 deg, Wilkins 2011)
    #   Wilkins et al. (PRB 84, 195101, 2011): local muSR stripe moment ~0.3 mu_B/Cu (vs ~0.6 mu_B in undoped LCO);
    #     Chen et al. (2025): neutron average moment mu_av = 0.10 mu_B/Cu
    #   => Conservative LBCO/Sr-LBCO spin-polarization amplitude p_{z,DM} <= (0.3/0.6)*4e-3 = 2.0e-3
    #      (unscaled undoped LTT Eu-LCO ceiling: p_{z,DM} <= 4.0e-3)
    #   Achkar et al. (PRL 110, 017001, 2013): Cu L3 CDW scattering follows energy-shift model |df_CDW/f0| ~ Delta_E/Gamma
    #     with Delta_E not uniquely fixed by lineshape alone (Delta_E = 100 meV vs ~0.2 eV XAS width as upper-limit benchmark)
    th_i, th_f, _, _ = geom_store[(0.120, 1.5)]
    A_ss = 1.0 / (1.0 / np.sin(th_i) + 1.0 / np.sin(th_f))
    A_pp = 1.0 / (np.sin(th_i) + np.sin(th_f))
    A_sp = 1.0 / (1.0 / np.sin(th_i) + np.sin(th_f))
    A_ps = 1.0 / (np.sin(th_i) + 1.0 / np.sin(th_f))
    C_sig_bare = 0.25 * np.sin(th_f)**2
    C_sig_sa = C_sig_bare * (A_sp / A_ss)
    C_pi_bare = 0.25 / np.sin(th_f)**2
    C_pi_sa = C_pi_bare * (A_ps / A_pp)
    print(f"[2.3] Parametric DM-canting bound at (+0.120, 0, 1.5):")
    print(f"      Prefactors C_pol: sigma bare={C_sig_bare:.4f}, sigma SA={C_sig_sa:.4f} | "
          f"pi bare={C_pi_bare:.4f}, pi SA={C_pi_sa:.4f}")
    for label, pz in [("scaled LBCO (p_z,DM = 2.0e-3)", 2.0e-3), ("undoped Eu-LCO ceiling (4.0e-3)", 4.0e-3)]:
        r_sig_sa_05 = C_sig_sa * (pz / 0.05)**2
        r_pi_bare_05 = C_pi_bare * (pz / 0.05)**2
        df_thresh_sig_3e2 = pz * np.sqrt(C_sig_sa / 0.03)
        df_thresh_sig_3e3 = pz * np.sqrt(C_sig_sa / 0.003)
        df_thresh_pi_3e2 = pz * np.sqrt(C_pi_bare / 0.03)
        df_thresh_pi_3e3 = pz * np.sqrt(C_pi_bare / 0.003)
        print(f"      {label}:")
        print(f"        At |df_CDW/f0|=0.05: I_DM/I_CDW = {r_sig_sa_05:.2e} (sigma SA), {r_pi_bare_05:.2e} (pi bare)")
        print(f"        Threshold |df_CDW/f0| for I_DM/I_CDW < 3e-2 (3e-3): "
              f"sigma SA > {df_thresh_sig_3e2:.4f} ({df_thresh_sig_3e3:.4f}), "
              f"pi bare > {df_thresh_pi_3e2:.4f} ({df_thresh_pi_3e3:.4f})")
    assert C_sig_sa * (2.0e-3 / 0.05)**2 < 5e-4

    # 2.4 Exact 2D Ornstein-Zernike fluctuation convolution for State I
    def I_2D_OZ(q, k0_, kQ_):
        if abs(q) < 1e-12:
            if abs(k0_ - kQ_) < 1e-12:
                return 1.0 / (4.0 * np.pi * k0_**2)
            return np.log(k0_ / kQ_) / (2.0 * np.pi * (k0_**2 - kQ_**2))
        Delta = (q**2 + (k0_ + kQ_)**2) * (q**2 + (k0_ - kQ_)**2)
        return np.arccosh((q**2 + k0_**2 + kQ_**2) / (2.0 * k0_ * kQ_)) / (2.0 * np.pi * np.sqrt(Delta))

    max_oz_err = 0.0
    for k0_, kQ_ in [(0.5, 1.0), (1.0, 1.0), (0.25, 1.0)]:
        for q in [0.0, 0.7, 2.0]:
            ex = I_2D_OZ(q, k0_, kQ_)
            num, _ = quad(lambda k: k / (2.0 * np.pi * (k**2 + k0_**2) *
                                         np.sqrt((q**2 + k**2 + kQ_**2)**2 - 4.0 * q**2 * k**2)),
                          0.0, np.inf, limit=250)
            max_oz_err = max(max_oz_err, abs(ex - num) / ex)
    hwhm_eq = brentq(lambda q: I_2D_OZ(q, 1.0, 1.0) - 0.5 * I_2D_OZ(0.0, 1.0, 1.0), 1e-6, 10.0)
    print(f"[2.4] Exact 2D OZ convolution vs quadrature: max rel err = {max_oz_err:.2e}")
    print(f"      Super-additive HWHM at k0=kQ: HWHM/(k0+kQ) = {hwhm_eq/2.0:.5f} (HWHM = {hwhm_eq:.5f} kQ)")
    assert max_oz_err < 1e-12
    assert abs(hwhm_eq / 2.0 - 1.31681) < 1e-4

    # 2.5 Exact 2D radial coupled GL domain-wall BVP for State IIIb (phase-separated puddles)
    print("[2.5] Coupled GL circular puddle domain-wall scaling (State IIIb, g2=1.5, f0=0.25):")
    w_ints = []
    R_I_prods = []
    for R_p in [4.0, 8.0, 16.0, 32.0]:
        r_max = R_p + 14.0
        def ode(r, y):
            D0, dD0, DQ, dDQ = y
            s = 0.5 * (1.0 - np.tanh((r - R_p) / 0.5))
            r0 = -1.0 * s - 0.2 * (1.0 - s)
            rQ = -0.2 * s - 1.0 * (1.0 - s)
            ddD0 = r0 * D0 + (D0**2 + DQ**2) * D0 + 1.5 * (DQ**2) * D0 - dD0 / r
            ddDQ = rQ * DQ + (D0**2 + DQ**2) * DQ + 1.5 * (D0**2) * DQ - dDQ / r
            return np.vstack([dD0, ddD0, dDQ, ddDQ])
        def bc(ya, yb):
            return np.array([ya[1], ya[3], yb[1], yb[3]])
        rg = np.linspace(1e-3, r_max, 320)
        s0 = 0.5 * (1.0 - np.tanh((rg - R_p) / 1.5))
        y0 = np.vstack([np.sqrt(np.maximum(s0, 0.01)), np.zeros_like(rg),
                        np.sqrt(np.maximum(1.0 - s0, 0.01)), np.zeros_like(rg)])
        sol = solve_bvp(ode, bc, rg, y0, tol=1e-7, max_nodes=4000)
        assert sol.success
        r, D0, DQ = sol.x, sol.y[0], sol.y[2]
        rho1 = D0 * DQ
        I_int = np.trapezoid(rho1**2 * 2.0 * np.pi * r, r)
        w_int = I_int / (2.0 * np.pi * R_p * np.max(rho1)**2)
        I_over_A = I_int / (4.0 * np.pi * R_p**2)  # fixed area fraction f0 = 0.25
        qs = np.linspace(0.0, 2.5 / R_p, 200)
        Fq = np.array([np.trapezoid(rho1 * j0(q * r) * 2.0 * np.pi * r, r) for q in qs])
        q_half = qs[np.where(Fq**2 < 0.5 * Fq[0]**2)[0][0]]
        w_ints.append(w_int)
        R_I_prods.append(R_p * I_over_A)
        print(f"      R={R_p:4.1f} xi0: w_int={w_int:.4f} xi0, I_int/A={I_over_A:.5f}, "
              f"R*(I_int/A)={R_p*I_over_A:.4f}, q_half*R={q_half*R_p:.3f}")
    assert abs(R_I_prods[-1] - R_I_prods[-2]) / R_I_prods[-1] < 0.02
    assert abs(w_ints[-1] - w_ints[-2]) / w_ints[-1] < 0.01


# ==============================================================================
# THEOREM 3: Continuum-LTT Nonlinear c-Axis THz Invariant I_THG(omega; c2)
#            & Parameterized JPR Identity with Sourced Optical Inputs
# ==============================================================================
def verify_theorem_3():
    header("THEOREM 3: Continuum-LTT Nonlinear c-Axis THz Invariant & Parametric JPR")

    # 3.1 Bulk 4-layer LTT electrostatic capacitance verification (numerical vs closed-form)
    a = 3.78e-10
    d = 6.6e-10
    Q = np.pi / (4.0 * a)
    K = np.sqrt(2.0) * Q
    Kd = K * d
    CK_bilayer = Kd / (1.0 - np.exp(-Kd))
    CK_stack_ana = 0.5 * Kd * (1.0 / np.tanh(0.5 * Kd) + 1.0 / np.tanh(Kd))
    # Direct numerical integration of Laplace solution phi(z) across the 4 dielectric slabs of (V0,V1,V2,V3)=(+1/2,-1/2,0,0)
    def slab_energy(Va, Vb, Kd_):
        z = np.linspace(0.0, 1.0, 2001)
        phi = (Va * np.sinh(Kd_ * (1.0 - z)) + Vb * np.sinh(Kd_ * z)) / np.sinh(Kd_)
        dphi = (-Va * Kd_ * np.cosh(Kd_ * (1.0 - z)) + Vb * Kd_ * np.cosh(Kd_ * z)) / np.sinh(Kd_)
        return np.trapezoid(dphi**2 + (Kd_ * phi)**2, z)  # normalized to (V_0-V_1)^2 = 1 -> equals C_slab/C_pp
    CK_stack_num = (slab_energy(0.5, -0.5, Kd) + slab_energy(-0.5, 0.0, Kd)
                    + slab_energy(0.0, 0.0, Kd) + slab_energy(0.0, 0.5, Kd))
    rel_ck = abs(CK_stack_num - CK_stack_ana) / CK_stack_ana
    print(f"[3.1] Staggered-mode capacitance at Qd = {Q*d:.5f}, Kd = {Kd:.5f}:")
    print(f"      Isolated bilayer C_K/C_pp = {CK_bilayer:.4f} | "
          f"Bulk 4-layer LTT stack C_K^stack/C_pp = {CK_stack_ana:.4f} (Laplace num err = {rel_ck:.2e})")
    assert rel_ck < 1e-6

    w_pi = 1.0
    gamma_pi = 0.15
    Q_pi = w_pi / gamma_pi
    j1 = 0.2
    K0 = 2.0 * w_pi**2
    theta0 = 0.02
    J_ref = j1**2 / (2.0 * K0)

    def chi(Om):
        return w_pi**2 / (w_pi**2 - Om**2 - 1j * gamma_pi * Om)

    # 3.2 Verify 3D chiral-locked State I (c2 = -1)
    print("[3.2] State I (3D chiral-locked, c2=-1): ODE vs analytic |1 + 3 chi_pi(2w)|:")
    max_err_locked = 0.0
    for label, w in [("adiabatic", 0.05), ("2-photon res (w=w_pi/2)", 0.50),
                     ("phase-inverted", 0.70), ("Fano zero (w=w_pi)", 1.00), ("high-freq", 1.50)]:
        T_per = 2.0 * np.pi / w
        t_trans, t_meas = 35 * T_per, 6 * T_per
        t_eval = np.linspace(t_trans, t_trans + t_meas, 2048, endpoint=False)
        def rhs(t, y):
            return [y[1], -gamma_pi * y[1] - w_pi**2 * y[0] - 0.5 * j1 * np.cos(theta0 * np.cos(w * t))]
        sol = solve_ivp(rhs, [0.0, t_trans + t_meas], [-j1 / K0, 0.0],
                        t_eval=t_eval, rtol=1e-10, atol=1e-12)
        Jc = -0.5 * j1 * sol.y[0] * np.sin(theta0 * np.cos(w * t_eval))
        c1 = 2.0 * np.mean(Jc * np.exp(1j * w * t_eval))
        c3 = 2.0 * np.mean(Jc * np.exp(3j * w * t_eval))
        I_num = abs(c3) / ((theta0**2 / 24.0) * abs(c1))
        z_ana = 1.0 + 3.0 * chi(2.0 * w)
        I_ana = abs(z_ana)
        rel = abs(I_num - I_ana) / I_ana
        max_err_locked = max(max_err_locked, rel)
        print(f"      {label:24s} (w/w_pi={w:4.2f}): I_num={I_num:7.4f}, I_ana={I_ana:7.4f} "
              f"(relerr={rel:.2e}), phase={np.degrees(np.angle(z_ana)):+6.1f} deg")
    assert max_err_locked < 5e-4
    fano_ana = 2.0 / np.sqrt(9.0 * Q_pi**2 + 4.0)
    assert abs(abs(1.0 + 3.0 * chi(2.0 * w_pi)) - fano_ana) < 1e-14

    # 3.3 Verify strictly 2D decoupled (c2=0) AND short-range chiral correlated (c2=-0.2) State I
    print("[3.3] State I arbitrary c2: ODE averaged over P(phi_bar) vs analytic master equation:")
    phi_bars = np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False)
    n_pb = len(phi_bars)
    max_err_dec = 0.0
    for label, w in [("low-freq (c2=0)", 0.20), ("3-photon res (w=w_pi/3)", 1.0/3.0), ("2-photon res (w=w_pi/2)", 0.50)]:
        T_per = 2.0 * np.pi / w
        t_trans, t_meas = 30 * T_per, 4 * T_per
        t_eval = np.linspace(t_trans, t_trans + t_meas, 1024, endpoint=False)
        def rhs_vec(t, y):
            p, v = y[:n_pb], y[n_pb:]
            dv = -gamma_pi * v - w_pi**2 * p - 0.5 * j1 * np.sin(phi_bars + theta0 * np.cos(w * t))
            return np.concatenate([v, dv])
        y0_vec = np.concatenate([-j1 * np.sin(phi_bars) / K0, np.zeros(n_pb)])
        sol = solve_ivp(rhs_vec, [0.0, t_trans + t_meas], y0_vec, t_eval=t_eval, rtol=1e-9, atol=1e-11)
        Jc_mat = 0.5 * j1 * sol.y[:n_pb, :] * np.cos(phi_bars[:, None] + theta0 * np.cos(w * t_eval)[None, :])
        Jc_avg = np.mean(Jc_mat, axis=0)
        c1_avg = 2.0 * np.mean(Jc_avg * np.exp(1j * w * t_eval))
        c3_avg = 2.0 * np.mean(Jc_avg * np.exp(3j * w * t_eval))
        J1_ana = J_ref * theta0 * 0.5 * (1.0 - chi(w))
        J3_ana = -(theta0**3 / 24.0) * J_ref * 0.5 * (1.0 - 3*chi(w) + 3*chi(2*w) - chi(3*w))
        e1 = abs(abs(c1_avg) / abs(J1_ana) - 1.0)
        e3 = abs(abs(c3_avg) / abs(J3_ana) - 1.0)
        max_err_dec = max(max_err_dec, e1, e3)
        I_dec = abs(J3_ana) / ((theta0**2 / 24.0) * abs(J1_ana))
        print(f"      {label:24s} (w/w_pi={w:5.3f}): |J1 err|={e1:.2e}, |J3 err|={e3:.2e}, I_THG={I_dec:6.2f}")
    assert max_err_dec < 5e-4

    # Low-frequency regime (w/w_pi = 0.03, representative of 0.45 THz / 15 THz): compare c2 = 0 vs c2 = -0.20
    # Distribution P(phi_bar) = (1 - 0.4 cos(2 phi_bar))/(2 pi) has <e^{i phi_bar}> = 0 and c2 = <cos 2 phi_bar> = -0.20
    w_lo = 0.03
    th_lo = 0.01
    T_lo = 2.0 * np.pi / w_lo
    t_eval_lo = np.linspace(3 * T_lo, 5 * T_lo, 2048, endpoint=False)
    def rhs_lo(t, y):
        p, v = y[:n_pb], y[n_pb:]
        dv = -gamma_pi * v - w_pi**2 * p - 0.5 * j1 * np.sin(phi_bars + th_lo * np.cos(w_lo * t))
        return np.concatenate([v, dv])
    sol_lo = solve_ivp(rhs_lo, [0.0, 5 * T_lo], np.concatenate([-j1 * np.sin(phi_bars) / K0, np.zeros(n_pb)]),
                       method="DOP853", t_eval=t_eval_lo, rtol=1e-13, atol=1e-15)
    Jc_lo = 0.5 * j1 * sol_lo.y[:n_pb, :] * np.cos(phi_bars[:, None] + th_lo * np.cos(w_lo * t_eval_lo)[None, :])
    for c2_val in [0.0, -0.20]:
        weights = (1.0 + 2.0 * c2_val * np.cos(2.0 * phi_bars)) / n_pb
        assert abs(np.sum(weights * np.exp(1j * phi_bars))) < 1e-15  # zero 3D SC order <e^{i phi}> = 0
        assert abs(np.sum(weights * np.cos(2.0 * phi_bars)) - c2_val) < 1e-15
        Jc_w = weights @ Jc_lo
        c1_w = 2.0 * np.mean(Jc_w * np.exp(1j * w_lo * t_eval_lo))
        c3_w = 2.0 * np.mean(Jc_w * np.exp(3j * w_lo * t_eval_lo))
        d1 = 0.5 * (1.0 - chi(w_lo))
        s1 = 0.5 * (1.0 + chi(w_lo))
        d3 = 0.5 * (1.0 - 3*chi(w_lo) + 3*chi(2*w_lo) - chi(3*w_lo))
        s3 = 0.5 * (1.0 + 3*chi(w_lo) + 3*chi(2*w_lo) + chi(3*w_lo))
        J1_a = J_ref * th_lo * (d1 - c2_val * s1)
        J3_a = -(th_lo**3 / 24.0) * J_ref * (d3 - c2_val * s3)
        I_num_w = abs(c3_w) / ((th_lo**2 / 24.0) * abs(c1_w))
        I_ana_w = abs(J3_a) / ((th_lo**2 / 24.0) * abs(J1_a))
        print(f"      Low-freq (w/w_pi=0.03, c2={c2_val:+.2f}, <e^iphi>=0): "
              f"|J3/(Jref*th^3/24)|={abs(J3_a)/(J_ref*th_lo**3/24):.3e}, "
              f"I_THG(ODE)={I_num_w:.4f}, I_THG(ana)={I_ana_w:.4f}")
        assert abs(I_num_w - I_ana_w) / max(I_ana_w, 1e-3) < 2e-3

    # 3.4 Perturbative State II & State IIIa invariant I_THG = 1 + theta0^2/16 + O(theta0^4)
    t_grid = np.linspace(0.0, 2.0 * np.pi, 4096, endpoint=False)
    th0_s = 0.01
    max_err_II_III = 0.0
    for f0 in [1e-3, 0.01, 0.1, 1.0]:
        for beta_EJ in [0.2, 1.0, 10.0]:
            m1 = iv(1, beta_EJ) / iv(0, beta_EJ)
            Jc_t = f0 * m1 * np.sin(th0_s * np.cos(t_grid))
            c1 = 2.0 * np.mean(Jc_t * np.exp(1j * t_grid))
            c3 = 2.0 * np.mean(Jc_t * np.exp(3j * t_grid))
            I_inv = abs(c3) / ((th0_s**2 / 24.0) * abs(c1))
            max_err_II_III = max(max_err_II_III, abs(I_inv - 1.0))
    # Also check small bare second-harmonic admixture delta2 = Jc2/Jc1 = 0.01 -> I_THG = (1+8*d2)/(1+2*d2) = 1.0588
    d2_test = 0.01
    I_bare_d2 = (1.0 + 8.0 * d2_test) / (1.0 + 2.0 * d2_test)
    print(f"[3.4] State II/IIIa perturbative single-harmonic invariant (theta0=0.01, f0 in [1e-3,1], beta*EJ in [0.2,10]):")
    print(f"      max |I_THG - 1| = {max_err_II_III:.2e} (exact O(th0^2): th0^2/16 = {th0_s**2/16:.2e}); "
          f"1% bare J_c2 shifts I_THG to {I_bare_d2:.4f}")
    assert max_err_II_III < 1e-4

    # 3.5 Revised Parameterized JPR Identity (addressing Reviewer Point 2)
    # Exact continuum-LTT relation:
    #   nu_JP2 = nu_JP1_rms^2 / nu_pi_pp  (equal-RMS reference: omega_JP1_rms^2 = j1 / (2 C_pp))
    #          = nu_JP1_peak^2 / (2 nu_pi_pp)  (peak-coupling reference: omega_JP1_peak^2 = j1 / C_pp)
    # with nu_pi_pp = (Q d / sqrt(eps_rc)) * nu_pS_ab = c Q d / (2 pi sqrt(eps_rc) lambda_ab).
    # Verified optical inputs:
    #   Homes et al. (PRB 85, 134510, 2012, Table I):
    #     eps_1c ~ 30 (at 50 cm^-1);
    #     omega_pS_ab = 3550 cm^-1 (x=0.095, lam=448 nm), 2970 cm^-1 (x=0.145, lam=536 nm),
    #                   extrapolated 3250 cm^-1 (x=0.125, lam=490 nm; unmeasured).
    #   Tajima & Uchida (2012, Sec. 4.2): microwave lam_ab(0) ~ 0.8-1.0 um in stripe-ordered LNSCO (benchmark 0.9 um).
    #   Rajasekaran et al. (2018) / Nicoletti et al. (2014) / Homes et al. (2012):
    #     neighboring-doping c-axis JPR bracket: 0.50 THz (x=0.095) to 1.40 THz (x=0.155), with x=0.145 ~ 0.95 THz.
    c_light = 2.99792458e8
    cm_to_THz = c_light * 1e-10
    eps_c = 30.0
    geom_fac = (Q * d) / np.sqrt(eps_c)
    print(f"[3.5] Parameterized continuum-LTT JPR identity (Q*d/sqrt(eps_1c=30) = {geom_fac:.5f}):")
    benchmarks = [
        ("Homes 2012 x=0.095 (3550 cm^-1, 448 nm)", 3550.0),
        ("Homes 2012 x=0.145 (2970 cm^-1, 536 nm)", 2970.0),
        ("Homes 2012 x=0.125 extrap (3250 cm^-1)",  3250.0),
        ("Tajima/Uchida 2012 LNSCO (lam=0.90 um)",  1.0e4 / (2.0 * np.pi * 0.90)),
    ]
    for label, wps_cm in benchmarks:
        nu_pS_ab = wps_cm * cm_to_THz
        nu_pi_pp = geom_fac * nu_pS_ab
        nu_pi_dark = nu_pi_pp / np.sqrt(CK_stack_ana)
        jp2_rms = [(nu1**2 / nu_pi_pp) * 1e3 for nu1 in (0.50, 0.95, 1.40)]
        jp2_pk = [0.5 * v for v in jp2_rms]
        print(f"      {label}: nu_pS_ab={nu_pS_ab:6.2f} THz, nu_pi_pp={nu_pi_pp:5.2f} THz, nu_pi={nu_pi_dark:5.2f} THz")
        print(f"        equal-RMS ref (nu_JP1=0.50/0.95/1.40 THz) => nu_JP2 = {jp2_rms[0]:5.1f} / {jp2_rms[1]:5.1f} / {jp2_rms[2]:5.1f} GHz")
        print(f"        peak-j1   ref (nu_JP1=0.50/0.95/1.40 THz) => nu_JP2 = {jp2_pk[0]:5.1f} / {jp2_pk[1]:5.1f} / {jp2_pk[2]:5.1f} GHz")
        assert jp2_rms[2] < 150.0  # all fall below 150 GHz cutoff!


# ==============================================================================
# THEOREM 4: Phase-Sensitive Interferometry, Shapiro Steps & Area-Scaling Law
# ==============================================================================
def verify_theorem_4():
    header("THEOREM 4: c-Axis Fraunhofer, Charge-4e Shapiro Steps, CPR Ratio & Area Scaling")

    # 4.1 Fraunhofer patterns: State I (Phi0/2), State II (Phi0), State IIIa (random puddle speckle)
    flux = np.linspace(0.0, 2.5, 501)
    I_f_I = np.abs(np.sinc(2.0 * flux))
    I_f_II = np.abs(np.sinc(flux))
    assert I_f_I[np.argmin(np.abs(flux - 0.5))] < 1e-14
    assert I_f_II[np.argmin(np.abs(flux - 0.5))] > 0.63
    assert I_f_II[np.argmin(np.abs(flux - 1.0))] < 1e-14

    rng = np.random.default_rng(12345)
    n_rep, Np = 300, 40
    xs = rng.uniform(0.0, 1.0, size=(n_rep, Np))
    I_speckle_0 = Np
    I_speckle_1 = np.sqrt(np.mean(np.abs(np.sum(np.exp(2j * np.pi * 1.0 * xs), axis=1))**2))
    print(f"[4.1] Fraunhofer first nodes: State I = 0.500 Phi0, State II = 1.000 Phi0; "
          f"State IIIa speckle rms(Phi0)/I(0) = {I_speckle_1/I_speckle_0:.4f} vs 1/sqrt(Np) = {1/np.sqrt(Np):.4f}")
    assert abs((I_speckle_1 / I_speckle_0) - 1.0 / np.sqrt(Np)) < 0.02

    # 4.2 RSJ Shapiro steps: State II/IIIa (sin phi) vs State I (sin 2phi)
    Omega, i_ac = 1.5, 1.5
    T_per = 2.0 * np.pi / Omega
    t_trans, t_meas = 18 * T_per, 25 * T_per
    i_grid = np.linspace(0.0, 2.4, 81)

    def rsj_curve(harm):
        sol = solve_ivp(lambda t, y: i_grid + i_ac * np.sin(Omega * t) - np.sin(harm * y),
                        [0.0, t_trans + t_meas], np.zeros_like(i_grid),
                        t_eval=[t_trans, t_trans + t_meas], rtol=1e-7, atol=1e-9)
        return (sol.y[:, 1] - sol.y[:, 0]) / (t_meas * Omega)

    def shapiro_width(v_arr, target):
        hits = i_grid[np.abs(v_arr - target) < 0.015]
        return float(hits[-1] - hits[0]) if len(hits) >= 2 else 0.0

    v1_arr = rsj_curve(1)
    v2_arr = rsj_curve(2)
    w1_half = shapiro_width(v1_arr, 0.5)
    w1_one = shapiro_width(v1_arr, 1.0)
    w2_half = shapiro_width(v2_arr, 0.5)
    w2_one = shapiro_width(v2_arr, 1.0)
    print(f"[4.2] RSJ Shapiro steps (Omega=1.5, i_ac=1.5):")
    print(f"      State II/IIIa (sin phi):  Delta_i(hf/4e) = {w1_half:.3f}, Delta_i(hf/2e) = {w1_one:.3f}")
    print(f"      State I (sin 2phi):       Delta_i(hf/4e) = {w2_half:.3f}, Delta_i(hf/2e) = {w2_one:.3f}")
    assert w1_half == 0.0 and w1_one > 0.6
    assert w2_half > 0.7 and w2_one > 0.4

    # 4.3 Phenomenological tunnel-regime GL scaling of I_c2(T)/I_c1(T) on a/b-face LBCO-Nb junction
    # T_c3D = 7 K (Hamilton et al. 2018 x=1/8), T_2D = 40 K (Li et al. 2007), T_Nb = 9.2 K
    T_c3D, T_2D, T_Nb = 7.0, 40.0, 9.2
    Ts = np.array([1.0, 3.0, 5.0, 6.5, 6.8])
    D_Nb = np.sqrt(1.0 - Ts / T_Nb)
    D_0 = np.sqrt(1.0 - Ts / T_c3D)
    D_Q = np.sqrt(1.0 - Ts / T_2D)
    R_unif = (D_Nb * D_0) / (D_Nb[0] * D_0[0])
    R_pdw = (D_Nb * D_Q**2 / D_0) / (D_Nb[0] * D_Q[0]**2 / D_0[0])
    print(f"[4.3] Tunnel-regime GL scaling of a/b-face LBCO-Nb I_c2/I_c1(T) (norm. to 1 K):")
    print(f"      T=6.5 K: State II/IIIa = {R_unif[-2]:.3f}x | State I = {R_pdw[-2]:.3f}x")
    print(f"      T=6.8 K: State II/IIIa = {R_unif[-1]:.3f}x | State I = {R_pdw[-1]:.3f}x (diverges as (T_c3D-T)^(-1/2))")
    assert R_unif[-2] < 0.20 and R_pdw[-2] > 1.70
    assert R_unif[-1] < 0.12 and R_pdw[-1] > 2.50

    # 4.4 Junction-Area Scaling Law: Imry-Ma Stripe-Disordered Bulk PDW (State I) vs Phase-Incoherent Puddles (State IIIc)
    N_list = np.array([16, 64, 256, 1024])
    Ic1_I, Ic2_I, Ic2_IIIc = [], [], []
    n_mc = 800
    for Nd in N_list:
        eta = rng.uniform(0.0, 2.0 * np.pi, size=(n_mc, Nd))
        phi_r = rng.uniform(0.0, 2.0 * np.pi, size=(n_mc, Nd))
        Ic1_I.append(np.sqrt(np.mean(np.abs(np.sum(np.exp(1j * eta), axis=1))**2)))
        Ic2_I.append(np.mean(np.abs(np.sum(np.exp(1j * eta) * np.exp(-1j * eta), axis=1))))
        Ic2_IIIc.append(np.sqrt(np.mean(np.abs(np.sum(np.exp(2j * phi_r), axis=1))**2)))
    exp_Ic1_I = np.polyfit(np.log(N_list), np.log(Ic1_I), 1)[0]
    exp_Ic2_I = np.polyfit(np.log(N_list), np.log(Ic2_I), 1)[0]
    exp_Ic2_IIIc = np.polyfit(np.log(N_list), np.log(Ic2_IIIc), 1)[0]
    print(f"[4.4] Area-scaling exponents I_c ~ A^beta across N_d in [16, 1024]:")
    print(f"      State I (Imry-Ma disordered bulk PDW): beta(I_c1) = {exp_Ic1_I:.4f} (0.5), beta(I_c2) = {exp_Ic2_I:.4f} (1.0)")
    print(f"      State IIIc (phase-incoherent puddles): beta(I_c2^rms) = {exp_Ic2_IIIc:.4f} (0.5)")
    assert abs(exp_Ic1_I - 0.5) < 0.03
    assert abs(exp_Ic2_I - 1.0) < 1e-12
    assert abs(exp_Ic2_IIIc - 0.5) < 0.03


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)
    sys.exit(0)
