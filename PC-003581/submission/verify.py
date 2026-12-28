#!/usr/bin/env python3
"""
Independent verification script for PC-003581 (PC-3581):
Bulk X-ray scattering detection of the subharmonic 1P charge-density-wave
signature across superconducting cuprates (La-214, Bi-2212, YBa2Cu3O6+x).

Standard library + numpy + scipy only; no network access.
Run with: python3 -W error verify.py
"""

import time
import numpy as np
from scipy.integrate import solve_bvp, quad
from scipy.special import j0, j1, jnp_zeros

# =============================================================================
# Fundamental constants & published crystal / experimental parameters
# =============================================================================
PHI0_T_NM2 = 2067.8338484619295  # Magnetic flux quantum h/(2e) in T * nm^2
HC_EV_A = 12398.419843320026     # h*c in eV * Angstrom

# YBCO_6.67 unstrained crystal parameters (Vinograd et al. 2024, SOM Table III)
YBCO_A = 3.8182   # Angstrom
YBCO_B = 3.8764   # Angstrom
YBCO_C = 11.6706  # Angstrom
Z_BA   = 0.18701
Z_CU2  = 0.35615
Z_O2   = 0.37893  # planar Ox at (0.5, 0, z)
Z_O3   = 0.37807  # planar Oy at (0, 0.5, z)
Z_O4   = 0.15773  # apical O at (0, 0, z)
YBCO_D_OVER_C = 1.0 - 2.0 * Z_CU2  # 0.28770 intrabilayer Cu(2)-Cu(2) spacing / c

# Bi-2212 pseudotetragonal crystal parameters (Edkins 2019; da Silva Neto 2014)
BI_A = 3.83       # Angstrom
BI_C = 30.89      # Angstrom
BI_D = 3.35       # Angstrom (intrabilayer Cu-Cu spacing)
BI_D_OVER_C = BI_D / BI_C

# La-214 (Sr-LBCO / Fe-LSCO) crystal parameters (Lee 2026; Hucker 2011; Wilkins 2011)
LA_A = 3.78       # Angstrom
LA_C = 13.28      # Angstrom


# =============================================================================
# BLOCK 1: Intrabilayer pi/2-Quadrature & Inter-Bilayer Transfer-Matrix Rules
# =============================================================================
def verify_block1():
    print("=" * 78)
    print("BLOCK 1: Intrabilayer pi/2-Quadrature & c-Axis Transfer-Matrix Rules")
    print("=" * 78)

    # 1A. Bilayer structure factors:
    #     Antiphase 2P: rho_+ = -rho_-  => |F_bi^2P(L)|^2 = 4 sin^2(pi L d/c)
    #     Quadrature 1P: rho_+ = i s rho_- (s = +/-1)
    #                    => |F_bi^1P,(s)(L)|^2 = 2 [1 - s sin(2 pi L d/c)]
    def F2P_sq(L, dc):
        return 4.0 * np.sin(np.pi * L * dc) ** 2

    def F1P_sq(L, dc, s):
        return 2.0 * (1.0 - s * np.sin(2.0 * np.pi * L * dc))

    # Direct complex verification of algebraic identity
    for dc in (YBCO_D_OVER_C, BI_D_OVER_C):
        for L in (0.0, 0.5, 1.0, -1.0, 2.3, 4.5):
            z_p, z_m = 0.5 + 0.5 * dc, 0.5 - 0.5 * dc
            f2_dir = abs(np.exp(2j * np.pi * L * z_p) - np.exp(2j * np.pi * L * z_m)) ** 2
            assert abs(f2_dir - F2P_sq(L, dc)) < 1e-13
            for s in (+1, -1):
                f1_dir = abs(1j * s * np.exp(2j * np.pi * L * z_p) + np.exp(2j * np.pi * L * z_m)) ** 2
                assert abs(f1_dir - F1P_sq(L, dc, s)) < 1e-13
            # Equal-chirality domain average is identically 2 for all L
            avg_1p = 0.5 * (F1P_sq(L, dc, +1) + F1P_sq(L, dc, -1))
            assert abs(avg_1p - 2.0) < 1e-13

    # Exact 50/50 B1 (Mz-odd) + B3 (Mz-even) decomposition of quadrature 1P
    for s in (+1, -1):
        rho_p, rho_m = 1j * s, 1.0
        rho_e = (rho_p + rho_m) / np.sqrt(2.0)  # B3 (Mz-even)
        rho_o = (rho_p - rho_m) / np.sqrt(2.0)  # B1 (Mz-odd)
        assert abs(abs(rho_e) ** 2 - 1.0) < 1e-14
        assert abs(abs(rho_o) ** 2 - 1.0) < 1e-14
        assert abs(abs(rho_e) ** 2 + abs(rho_o) ** 2 - (abs(rho_p) ** 2 + abs(rho_m) ** 2)) < 1e-14
        # Compare antiphase 2P: 100% Mz-odd (|rho_o|^2 = 2, |rho_e|^2 = 0)
        assert abs(abs(rho_o) ** 2 / 2.0 - 0.5) < 1e-14

    ybco_f2_0 = F2P_sq(0.0, YBCO_D_OVER_C)
    ybco_f2_1 = F2P_sq(1.0, YBCO_D_OVER_C)
    ybco_f2_05 = F2P_sq(0.5, YBCO_D_OVER_C)
    ybco_f1_p1 = F1P_sq(1.0, YBCO_D_OVER_C, +1)
    ybco_f1_m1 = F1P_sq(1.0, YBCO_D_OVER_C, -1)
    assert ybco_f2_0 == 0.0

    print(f"YBCO d/c = {YBCO_D_OVER_C:.5f} (d = {YBCO_D_OVER_C*YBCO_C:.3f} A):")
    print(f"  |F_bi^2P(L=0)|^2 = {ybco_f2_0:.6f} (strictly forbidden); |F_bi^1P(L=0)|^2 = {F1P_sq(0.0, YBCO_D_OVER_C, +1):.6f} (allowed)")
    print(f"  |F_bi^2P(L=1)|^2 = {ybco_f2_1:.4f}; |F_bi^2P(L=0.5)|^2 = {ybco_f2_05:.4f}")
    print(f"  |F_bi^1P(L=1, s=+1)|^2 = {ybco_f1_p1:.4f} ({ybco_f2_1/ybco_f1_p1:.1f}x below 2P), (s=-1) = {ybco_f1_m1:.4f}")
    print(f"  Chiral Friedel ratio |F(L=+1)/F(L=-1)|^2 (s=+1) = {ybco_f1_p1/ybco_f1_m1:.4f}; domain avg = 2.0000")
    print(f"  Domain-avg ratio F_1P/F_2P: at L=1 -> {2.0/ybco_f2_1:.4f}; at L=0.5 -> {2.0/ybco_f2_05:.4f}")

    bi_node_L = 1.0 / (2.0 * BI_D_OVER_C)
    bi_quad_max_L = 1.0 / (4.0 * BI_D_OVER_C)
    bi_inphase_45 = 4.0 * np.cos(np.pi * 4.5 * BI_D_OVER_C) ** 2
    print(f"Bi-2212 d/c = {BI_D_OVER_C:.5f} (d = {BI_D:.2f} A, c = {BI_C:.2f} A):")
    print(f"  In-phase 1P node L_node = 1/(2 d/c) = {bi_node_L:.2f} (at L=4.5: 4 cos^2 = {bi_inphase_45:.4f})")
    print(f"  Quadrature 1P chiral max L_max = 1/(4 d/c) = {bi_quad_max_L:.2f}; |F_bi^2P(L=2.0)|^2 = {F2P_sq(2.0, BI_D_OVER_C):.4f}")

    # 1B. Inter-bilayer Markov transfer matrix:
    #     lambda_2P = 2 p0 - 1, lambda_1P = p0 * eta0 + i * (1 - p0) * chi
    def S_c(L, lam):
        return (1.0 - abs(lam) ** 2) / (1.0 + abs(lam) ** 2 - 2.0 * np.real(lam * np.exp(2j * np.pi * L)))

    # Verify Parseval normalization int_0^1 S_c(L) dL = 1 across parameter grid
    for p0, eta0, chi in [(0.0, 0.0, 0.0), (0.0, 0.0, 0.7), (0.95, 0.0, 0.0), (0.95, -0.7, 0.0), (0.90, 0.5, 0.3)]:
        lam2 = 2.0 * p0 - 1.0
        lam1 = p0 * eta0 + 1j * (1.0 - p0) * chi
        if abs(lam2) < 1.0:
            i2, _ = quad(lambda L: S_c(L, lam2), 0.0, 1.0, epsabs=1e-12, epsrel=1e-12)
            assert abs(i2 - 1.0) < 1e-11
        i1, _ = quad(lambda L: S_c(L, lam1), 0.0, 1.0, epsabs=1e-12, epsrel=1e-12)
        assert abs(i1 - 1.0) < 1e-11

    # Verify exact flat rod for antiphase 2P (p0=0) with unbroken chirality (chi=0)
    assert all(abs(S_c(L, 0.0) - 1.0) < 1e-14 for L in np.linspace(0, 1, 21))
    # Verify quarter-integer peak for chiral antiphase (p0=0, chi=0.7) -> peak at L=3/4 (or L=1/4 for chi=-0.7)
    L_fine = np.linspace(0, 1, 4001)
    assert abs(L_fine[np.argmax(S_c(L_fine, 0.7j))] - 0.75) < 1e-3
    assert abs(L_fine[np.argmax(S_c(L_fine, -0.7j))] - 0.25) < 1e-3
    # Verify half-integer L=0.5 shift for 3D 2P (p0=1) with antiferromagnetic 1P bias (eta0=-0.7)
    S1_L1_shift = S_c(1.0, -0.7)
    S1_L05_shift = S_c(0.5, -0.7)
    assert abs(S1_L1_shift - (1.0 - 0.7) / (1.0 + 0.7)) < 1e-14
    assert abs(S1_L05_shift - (1.0 + 0.7) / (1.0 - 0.7)) < 1e-14

    # Exact 3D-Gaussian-to-flat-2D-rod L-dilution factors: R_L = sqrt(2 pi) * xi_L / c
    # (Vinograd 2024 and Chang 2016 define xi_i = 1 / sigma_i)
    R_L_vino_655 = np.sqrt(2.0 * np.pi) * 84.0 / YBCO_C
    R_L_vino_667 = np.sqrt(2.0 * np.pi) * 88.0 / YBCO_C
    R_L_blkb_667 = np.sqrt(2.0 * np.pi) * 47.0 / YBCO_C
    R_L_2D_ybco  = np.sqrt(2.0 * np.pi) * 8.0  / YBCO_C

    # Cross-check Vinograd Table II 3D-vs-2D peak/total intensity scaling
    vol_ratio_655 = (275.0 * 274.0 * 84.0) / (40.0 * 75.0 * 8.0)
    obs_ratio_655 = (10000.0 / 116.0) / (1.1 / 3.1)
    assert abs(vol_ratio_655 / obs_ratio_655 - 1.0) < 0.09

    print("Exact 3D-peak to flat-2D-L-rod dilution R_L = sqrt(2 pi) * xi_L / c:")
    print(f"  Vinograd YBCO_6.55 (xi_L=84 A): R_L = {R_L_vino_655:.3f}x  [L=1/2 shift eta0=-0.7 at L=-1: {R_L_vino_655/S1_L1_shift:.2f}x]")
    print(f"  Vinograd YBCO_6.67 (xi_L=88 A): R_L = {R_L_vino_667:.3f}x")
    print(f"  Blackburn/Chang YBCO_6.67 (xi_L=47 A): R_L = {R_L_blkb_667:.3f}x")
    print(f"  YBCO 2D CDW (xi_L=8 A): R_L = {R_L_2D_ybco:.3f}x")
    print(f"  Vinograd Table II 3D/2D volume check (YBCO_6.55): vol_ratio={vol_ratio_655:.1f} vs (Imax/Itot)={obs_ratio_655:.1f} (agree within 8.5%)")
    return {
        "R_L_vino_655": R_L_vino_655,
        "R_L_blkb_667": R_L_blkb_667,
        "R_L_2D_ybco": R_L_2D_ybco,
        "S1_L1_shift": S1_L1_shift,
    }


# =============================================================================
# BLOCK 2: Vortex-Halo O(3) Meron ODE, Dipolar Hankel Transform & Field Dome
# =============================================================================
def verify_block2():
    print("\n" + "=" * 78)
    print("BLOCK 2: Vortex-Halo O(3) Meron ODE, Dipolar J1 Node & Field Dome")
    print("=" * 78)

    # 2A. Exact isolated Wang et al. (2018) Eq. 16 O(3) meron ODE:
    #     alpha''(t) = 0.5 * (1 - exp(2t)) * sin(2 alpha), t = ln(r / xi_v)
    def ode(t, y):
        return np.vstack([y[1], 0.5 * (1.0 - np.exp(2.0 * t)) * np.sin(2.0 * y[0])])

    def bc_inf(ya, yb):
        return np.array([ya[1] - ya[0], yb[0] - np.pi / 2.0])

    t_grid = np.linspace(-8.0, 2.5, 1000)
    a_init = (np.pi / 2.0) * np.tanh(np.exp(t_grid))
    da_init = (np.pi / 2.0) * np.exp(t_grid) / np.cosh(np.exp(t_grid)) ** 2
    sol_inf = solve_bvp(ode, bc_inf, t_grid, np.vstack([a_init, da_init]), tol=1e-10, max_nodes=20000)
    assert sol_inf.success, sol_inf.message

    t_f = np.linspace(-8.0, 2.5, 3000)
    r_f = np.exp(t_f)
    alpha_f = sol_inf.sol(t_f)[0]
    dalpha_f = sol_inf.sol(t_f)[1]
    res_max = np.max(np.abs(np.gradient(dalpha_f, t_f)[5:-5] - 0.5 * (1.0 - np.exp(2.0 * t_f[5:-5])) * np.sin(2.0 * alpha_f[5:-5])))
    assert res_max < 1e-5
    c0_slope = alpha_f[0] / r_f[0]
    print(f"Isolated meron ODE solved: max interior residual = {res_max:.2e}, initial slope c0 = {c0_slope:.6f}")

    # Evaluate Hankel transforms for Wang meron & Dai et al. (2018) profiles
    F1P_meron = 0.5 * np.sin(2.0 * alpha_f)
    F2P_meron = np.cos(alpha_f) ** 2

    q_arr = np.linspace(0.0, 6.0, 601)
    def hankel_analysis(F1P, F2P, name):
        G2P = np.array([2.0 * np.pi * np.trapezoid(F2P * j0(q * r_f) * r_f ** 2, t_f) for q in q_arr])
        G1P_s = np.array([2.0 * np.pi * np.trapezoid(F1P * j0(q * r_f) * r_f ** 2, t_f) for q in q_arr])
        G1P_d = np.array([2.0 * np.pi * np.trapezoid(F1P * j1(q * r_f) * r_f ** 2, t_f) for q in q_arr])

        # Exact dipolar extinction at q=0
        assert abs(G1P_d[0]) < 1e-15

        # Parseval's theorem checks (real-space vs 2D k-space integrals)
        ir_2p = 2.0 * np.pi * np.trapezoid(F2P ** 2 * r_f ** 2, t_f)
        iq_2p = np.trapezoid(G2P ** 2 * q_arr, q_arr) / (2.0 * np.pi)
        ir_1s = 2.0 * np.pi * np.trapezoid(F1P ** 2 * r_f ** 2, t_f)
        iq_1s = np.trapezoid(G1P_s ** 2 * q_arr, q_arr) / (2.0 * np.pi)
        ir_1d = np.pi * np.trapezoid(F1P ** 2 * r_f ** 2, t_f)
        iq_1d = np.trapezoid(0.5 * G1P_d ** 2 * q_arr, q_arr) / (2.0 * np.pi)
        assert abs(iq_2p / ir_2p - 1.0) < 5e-3
        assert abs(iq_1s / ir_1s - 1.0) < 5e-3
        assert abs(iq_1d / ir_1d - 1.0) < 5e-3

        # Fine interpolation for HWHM and peak q*
        def find_hwhm(arr):
            half = 0.5 * arr[0]
            idx = np.where(arr <= half)[0][0]
            x0, x1 = q_arr[idx - 1], q_arr[idx]
            y0, y1 = arr[idx - 1], arr[idx]
            return x0 + (half - y0) * (x1 - x0) / (y1 - y0)

        hwhm_amp_1 = find_hwhm(np.abs(G1P_s))
        hwhm_amp_2 = find_hwhm(np.abs(G2P))
        hwhm_int_1 = find_hwhm(G1P_s ** 2)
        hwhm_int_2 = find_hwhm(G2P ** 2)
        q_star = q_arr[np.argmax(G1P_d ** 2)]
        sup_locked = np.max(G1P_d ** 2) / (G1P_s[0] ** 2)
        sup_rand = 0.5 * sup_locked
        bare_int_dip_to_2p = ir_1d / ir_2p
        bare_peak_dip_to_2p = 0.5 * np.max(G1P_d ** 2) / (G2P[0] ** 2)
        bare_peak_s_to_2p = (G1P_s[0] ** 2) / (G2P[0] ** 2)
        print(f"  [{name}]")
        print(f"    Amp HWHM: 1P_s={hwhm_amp_1:.3f}/xi, 2P={hwhm_amp_2:.3f}/xi -> ratio 2P/1P = {hwhm_amp_2/hwhm_amp_1:.3f}")
        print(f"    Int HWHM: 1P_s={hwhm_int_1:.3f}/xi, 2P={hwhm_int_2:.3f}/xi -> ratio 2P/1P = {hwhm_int_2/hwhm_int_1:.3f}")
        print(f"    Dipolar ring q* = {q_star:.3f}/xi; suppression vs s-wave(0): locked={1/sup_locked:.2f}x, rand={1/sup_rand:.2f}x")
        print(f"    Bare 2D-int (dip/2P)={bare_int_dip_to_2p:.4f}; bare peak (dip_rand/2P)={bare_peak_dip_to_2p:.4f}, (s/2P)={bare_peak_s_to_2p:.3f}")
        return {
            "hwhm_amp_1": hwhm_amp_1, "hwhm_amp_2": hwhm_amp_2,
            "q_star": q_star, "sup_locked": sup_locked, "sup_rand": sup_rand,
            "G1P_d": G1P_d, "bare_peak_dip_to_2p": bare_peak_dip_to_2p,
        }

    m_meron = hankel_analysis(F1P_meron, F2P_meron, "Wang et al. (2018) Exact O(3) Meron")
    dp = np.exp(1.0 - np.sqrt(r_f ** 2 + 1.0))
    m_dai05 = hankel_analysis(np.tanh(r_f / 0.5) * dp, dp ** 2, "Dai et al. (2018) Profile xi_0/xi_P=0.5")
    m_dai03 = hankel_analysis(np.tanh(r_f / 0.3) * dp, dp ** 2, "Dai et al. (2018) Profile xi_0/xi_P=0.3")

    # Extract xi_v for Bi-2212 from Edkins et al. (2019) Fig. 5: sigma_amp,1P = 0.020 r.l.u.
    sigma_amp_1P_rlu = 0.020
    hwhm_amp_edkins_invA = np.sqrt(2.0 * np.log(2.0)) * sigma_amp_1P_rlu * (2.0 * np.pi / BI_A)
    xi_v_bi_A = m_meron["hwhm_amp_1"] / hwhm_amp_edkins_invA     # Angstrom
    xi_P_dai_A = m_dai05["hwhm_amp_1"] / hwhm_amp_edkins_invA    # Angstrom
    q_star_bi_rlu = (m_meron["q_star"] / xi_v_bi_A) * (BI_A / (2.0 * np.pi))

    # 2B. Exact analytical Wigner-Seitz critical field B_max^meron:
    #     Linearized ODE at alpha -> 0 is Bessel J_1(r/xi_v); Neumann BC alpha'(R_c)=0 => R_c/xi_v = j'_{1,1}
    j1p_1 = float(jnp_zeros(1, 1)[0])
    assert abs(j1p_1 - 1.8411837813406593) < 1e-12
    B_max_bi_T = PHI0_T_NM2 / (np.pi * (j1p_1 * (xi_v_bi_A / 10.0)) ** 2)
    b_edkins = 8.25 / B_max_bi_T

    # Vortex lattice spacing & first reciprocal vector G_v = 4 pi / (sqrt(3) a_v)
    def vortex_lattice_Gv(B_T, lat_A):
        a_v_nm = np.sqrt(2.0 * PHI0_T_NM2 / (np.sqrt(3.0) * B_T))
        G_v_invA = 4.0 * np.pi / (np.sqrt(3.0) * a_v_nm * 10.0)
        return a_v_nm, G_v_invA * lat_A / (2.0 * np.pi)

    av_bi_825, Gv_bi_825 = vortex_lattice_Gv(8.25, BI_A)
    av_yb_16, Gv_yb_16 = vortex_lattice_Gv(16.0, YBCO_B)

    print(f"\nBi-2212 STM calibration (Edkins 2019: sigma_amp,1P = 0.020 r.l.u., B = 8.25 T):")
    print(f"  Extracted xi_v (meron) = {xi_v_bi_A:.2f} A; xi_P (Dai 0.5) = {xi_P_dai_A:.2f} A")
    print(f"  Dipolar ring radius q* = {q_star_bi_rlu:.4f} r.l.u. (cf. Abrikosov G_v(8.25 T) = {Gv_bi_825:.4f} r.l.u., a_v = {av_bi_825:.2f} nm)")
    print(f"  Exact Wigner-Seitz critical field: j'_{{1,1}} = {j1p_1:.6f}, pi*(j'_{{1,1}})^2 = {np.pi*j1p_1**2:.4f}")
    print(f"  Predicted B_max^meron (Bi-2212, zero free params) = {B_max_bi_T:.2f} T (b_Edkins = 8.25/B_max = {b_edkins:.3f})")
    print(f"  YBCO at B = 16 T: a_v = {av_yb_16:.2f} nm, Abrikosov satellite shift G_v = {Gv_yb_16:.4f} r.l.u. ({Gv_yb_16/0.0020:.1f}x 3D sigma_b)")

    # 2C. Full finite-field Wigner-Seitz meron BVP sweep over b = B / B_max^meron
    b_25T = 25.0 / B_max_bi_T
    b_grid = np.array([0.05, 0.10, b_edkins, 0.25, 0.35, b_25T, 0.55, 0.60, 0.65, 0.68, 0.70, 0.71, 0.72, 0.73, 0.75, 0.77, 0.79, 0.80, 0.82, 0.85, 0.90, 0.95])
    prev = None
    ws_data = []
    q_ws = np.linspace(0.0, 4.0, 201)
    for b in b_grid:
        R_ws = j1p_1 / np.sqrt(b)
        t_g = np.linspace(-7.0, np.log(R_ws), 300)
        def bc_ws(ya, yb):
            return np.array([ya[1] - ya[0], yb[1]])
        if prev is None:
            y0 = np.vstack([(np.pi / 2.0) * np.tanh(np.exp(t_g)),
                            (np.pi / 2.0) * np.exp(t_g) / np.cosh(np.exp(t_g)) ** 2])
        else:
            y0 = prev.sol(np.minimum(t_g, prev.x[-1]))
        sol = solve_bvp(ode, bc_ws, t_g, y0, tol=1e-9, max_nodes=8000)
        assert sol.success
        prev = sol
        t_eval = np.linspace(-7.0, np.log(R_ws), 1500)
        r_eval = np.exp(t_eval)
        a_eval = sol.sol(t_eval)[0]
        f1 = 0.5 * np.sin(2.0 * a_eval)
        f2 = np.cos(a_eval) ** 2
        area = np.pi * R_ws ** 2
        avg_1d = (np.pi * np.trapezoid(f1 ** 2 * r_eval ** 2, t_eval)) / area
        avg_2p = (2.0 * np.pi * np.trapezoid(f2 ** 2 * r_eval ** 2, t_eval)) / area
        G1d = np.array([2.0 * np.pi * np.trapezoid(f1 * j1(q * r_eval) * r_eval ** 2, t_eval) for q in q_ws])
        G1s0 = 2.0 * np.pi * np.trapezoid(f1 * r_eval ** 2, t_eval)
        G2p0 = 2.0 * np.pi * np.trapezoid(f2 * r_eval ** 2, t_eval)
        a_v_dimless = np.sqrt(2.0 * area / np.sqrt(3.0))
        G_v_dimless = 4.0 * np.pi / (np.sqrt(3.0) * a_v_dimless)
        G1d_Gv = 2.0 * np.pi * np.trapezoid(f1 * j1(G_v_dimless * r_eval) * r_eval ** 2, t_eval)
        I1d_inc = 0.5 * np.max(G1d ** 2) / area
        I1s_inc = (G1s0 ** 2) / area
        I2p_inc = (G2p0 ** 2) / area
        I1_coh_Gv = 0.5 * (G1d_Gv / area) ** 2
        I2_coh_0 = (G2p0 / area) ** 2
        ws_data.append((b, R_ws, a_eval[-1] / (np.pi / 2.0), avg_1d, avg_2p, I1d_inc, I1s_inc, I2p_inc, I1_coh_Gv, I2_coh_0, q_ws[np.argmax(G1d ** 2)]))

    ws = np.array(ws_data)
    idx_edk = 2
    idx_25T = 5
    idx_b60 = 7
    idx_pk_inc = int(np.argmax(ws[:, 5]))
    idx_pk_int = int(np.argmax(ws[:, 3]))
    idx_pk_coh = int(np.argmax(ws[:, 8]))
    boost_inc_opt = ws[idx_pk_inc, 5] / ws[idx_edk, 5]
    boost_inc_25T = ws[idx_25T, 5] / ws[idx_edk, 5]
    boost_coh_opt = ws[idx_pk_coh, 8] / ws[idx_edk, 8]

    # Calibrate microscopic coupling ratio C_gamma = |2 gamma_1 / gamma_2|^2 from Edkins Fig. 5
    # Four cuts in Edkins Fig. 5A-D: A_1P/A_2P = (250/350, 395/370, 245/350, 400/380)
    edkins_amp_ratios = np.array([250.0 / 350.0, 395.0 / 370.0, 245.0 / 350.0, 400.0 / 380.0])
    edkins_amp_mean = float(np.mean(edkins_amp_ratios))
    edkins_pwr_mean = float(np.mean(edkins_amp_ratios ** 2))
    # Width ratio from Edkins main text: delta(2Q_P)/delta(Q_P) = 1.8 +/- 0.2
    edkins_int2d_ratio = edkins_pwr_mean / (1.8 ** 2)
    bare_int_ratio_edk_dip = ws[idx_edk, 3] / ws[idx_edk, 4]
    bare_int_ratio_edk_s = 2.0 * bare_int_ratio_edk_dip
    C_gamma_dip = edkins_int2d_ratio / bare_int_ratio_edk_dip
    C_gamma_s = edkins_int2d_ratio / bare_int_ratio_edk_s

    # Predicted bulk halo peak ratios at Edkins b_edkins, 25 T, b=0.60, and b_opt
    r_halo_dip_825 = C_gamma_dip * (ws[idx_edk, 5] / ws[idx_edk, 7])
    r_halo_s_825 = C_gamma_s * (ws[idx_edk, 6] / ws[idx_edk, 7])
    r_halo_dip_25T = C_gamma_dip * (ws[idx_25T, 5] / ws[idx_25T, 7])
    r_halo_dip_b60 = C_gamma_dip * (ws[idx_b60, 5] / ws[idx_b60, 7])
    r_halo_dip_opt = C_gamma_dip * (ws[idx_pk_inc, 5] / ws[idx_pk_inc, 7])

    print(f"\nWigner-Seitz Meron Field Dome (exact nonlinear BVP):")
    print(f"  Peak incoherent 1P intensity at b_opt = {ws[idx_pk_inc,0]:.2f} (B_opt = {ws[idx_pk_inc,0]*B_max_bi_T:.1f} T in Bi-2212; {boost_inc_opt:.2f}x over 8.25 T)")
    print(f"  Peak 2D-integrated <1P^2> at b = {ws[idx_pk_int,0]:.2f} (B = {ws[idx_pk_int,0]*B_max_bi_T:.1f} T)")
    print(f"  Peak coherent Abrikosov Bragg satellite I_1P(P+Gv) at b = {ws[idx_pk_coh,0]:.2f} ({boost_coh_opt:.2f}x over 8.25 T; bare ratio to I2P_coh(0) = {ws[idx_pk_coh,8]/ws[idx_pk_coh,9]:.4f})")
    print(f"  Edkins Fig. 5 calibration: mean |A1P/A2P| = {edkins_amp_mean:.3f}, mean power = {edkins_pwr_mean:.3f}, 2D-int ratio = {edkins_int2d_ratio:.4f}")
    print(f"  Implied C_gamma = |2 gamma_1/gamma_2|^2: {C_gamma_dip:.3f} (dipolar), {C_gamma_s:.3f} (non-dipolar s-wave)")
    print(f"  Calibrated halo peak ratio I_1P^halo/I_2P^halo:")
    print(f"    b={b_edkins:.3f} (8.25 T Bi-2212): dipolar rand={r_halo_dip_825:.3f} (locked={2*r_halo_dip_825:.3f}), s-wave={r_halo_s_825:.3f}")
    print(f"    b={b_25T:.3f} (25.0 T Bi-2212): dipolar rand={r_halo_dip_25T:.3f}; abs I_1P boost = {boost_inc_25T:.2f}x")
    print(f"    b=0.600 (~16 T YBCO):     dipolar rand={r_halo_dip_b60:.3f}")
    print(f"    b={ws[idx_pk_inc,0]:.3f} ({ws[idx_pk_inc,0]*B_max_bi_T:.1f} T Bi-2212): dipolar rand={r_halo_dip_opt:.3f}; abs I_1P boost = {boost_inc_opt:.2f}x")
    # Bulk Bi-2212 RSXS ratio including B=0 2P background via field-induced fraction eta_2P(B)
    print(f"  Predicted Bi-2212 bulk RSXS I_1P^max/I_2P^tot (at R_bi=1, R_FF=1):")
    for lbl_b, r_d, eta_lo, eta_hi in [
        ("8.25 T (eta_2P=0.15-0.40)", r_halo_dip_825, 0.15, 0.40),
        ("25.0 T (eta_2P=0.45-0.75)", r_halo_dip_25T, 0.45, 0.75),
        ("38.1 T (eta_2P=0.65-0.90)", r_halo_dip_opt, 0.65, 0.90),
    ]:
        print(f"    {lbl_b}: dipolar rand = {r_d*eta_lo:.3f}-{r_d*eta_hi:.3f} (locked = {2*r_d*eta_lo:.3f}-{2*r_d*eta_hi:.3f})")

    # 2D. Exact least-squares bias of Blackburn's single-Gaussian fit centered at q_1P
    W = 0.055  # Blackburn Fig. 4 scan window: +/- 0.055 r.l.u. around 1.8425
    dq_rlu = np.linspace(-W, W, 111)
    dq_invA = dq_rlu * (2.0 * np.pi / YBCO_B)
    print(f"\nSingle-Gaussian Fit Bias on Dipolar Vortex-Halo Ring (Blackburn +/-0.055 r.l.u. window, true ring max = +1.000):")
    for xi_v_A in (19.16, 25.0, 30.0):
        G1 = np.array([2.0 * np.pi * np.trapezoid(F1P_meron * j1(abs(q) * xi_v_A * r_f) * r_f ** 2, t_f) for q in dq_invA])
        I_ring = G1 ** 2 / np.max(G1 ** 2)
        q_pk = abs(dq_rlu[np.argmax(I_ring)])
        res_fits = []
        for lbl, sig in (("3D(0.0024)", 0.0024), ("2D(0.012)", 0.012)):
            X = np.column_stack([np.ones_like(dq_rlu), dq_rlu, np.exp(-0.5 * (dq_rlu / sig) ** 2)])
            beta, *_ = np.linalg.lstsq(X, I_ring, rcond=None)
            res_fits.append(f"{lbl}: A_fit={beta[2]:+.3f} (c0={beta[0]:+.3f})")
            if sig == 0.0024:
                assert beta[2] < -0.5  # Strictly negative false dip!
        print(f"  xi_v={xi_v_A:5.2f} A (q*={q_pk:.4f} r.l.u.): " + " | ".join(res_fits))

    return {
        "xi_v_bi_A": xi_v_bi_A,
        "B_max_bi_T": B_max_bi_T,
        "sup_rand_meron": m_meron["sup_rand"],
        "r_halo_dip_b60": r_halo_dip_b60,
        "r_halo_dip_825": r_halo_dip_825,
        "edkins_int2d_ratio": edkins_int2d_ratio,
        "edkins_pwr_mean": edkins_pwr_mean,
    }


# =============================================================================
# BLOCK 3: Correlation-Length Inversion & Bi-2212 vs La-214 Reconciliation
# =============================================================================
def verify_block3(b2):
    print("\n" + "=" * 78)
    print("BLOCK 3: Correlation-Length Inversion (Bi-2212 STM vs La-214 RSXS)")
    print("=" * 78)

    # Lee et al. (2026) PRB 114, 074514 (arXiv:2310.19907) Sr-LBCO Figs. 2 & 3
    # Lorentzian convention: xi = 2 / FWHM_invA = a / (pi * FWHM_rlu)
    fwhm_2p_sr = 0.022  # r.l.u. (Fig. 2b/d)
    fwhm_1p_sr = 0.055  # r.l.u. (Fig. 2d; Fig. 3c ~0.060)
    xi_2p_sr = LA_A / (np.pi * fwhm_2p_sr)
    xi_1p_sr = LA_A / (np.pi * fwhm_1p_sr)
    w_ratio_sr = fwhm_1p_sr / fwhm_2p_sr

    # Fe-LSCO Fig. 4b
    fwhm_1p_fe = 0.055
    xi_1p_fe = LA_A / (np.pi * fwhm_1p_fe)

    # Extract relative-SC / half-vortex correlation length xi_rel_hw:
    # xi_1P^{-1} = xi_rel_hw^{-1} + alpha_phi * xi_2P^{-1}, alpha_phi in [1/4, 1]
    xi_rel_min = 1.0 / (1.0 / xi_1p_sr - 0.25 / xi_2p_sr)  # Gaussian phase (alpha=1/4)
    xi_rel_max = 1.0 / (1.0 / xi_1p_sr - 1.00 / xi_2p_sr)  # Amplitude-limited (alpha=1)
    assert xi_rel_min < xi_rel_max

    # Peak ratios & SBR from Lee et al. Figs. 2(b,d) and 3(a,c)
    r_peak_fig2d = 38.0 / 1100.0        # 12.8 K - 60 K at -h
    r_peak_fig3c = 32.0 / 650.0         # 17 K - 110 K at +h
    sbr_fig2b = 38e-6 / 15.6e-3         # 0.24%
    sbr_fig3a = 32e-6 / 4.2e-3          # 0.76%

    # 1D and 2D integrated weight ratios in Sr-LBCO
    r_int1d_fig2d = r_peak_fig2d * w_ratio_sr
    r_int2d_fig2d = r_peak_fig2d * (w_ratio_sr ** 2)
    r_int2d_fig3c = r_peak_fig3c * ((0.060 / 0.025) ** 2)

    # Exact peak-height inversion identity reconciling Bi-2212 STM & Sr-LBCO RSXS
    xi_ratio_bi = 1.80                  # xi_1P / xi_2P in Bi-2212 vortex halos
    xi_ratio_la = xi_1p_sr / xi_2p_sr   # 0.40 in layer-decoupled Sr-LBCO
    geom_inversion_factor = (xi_ratio_bi / xi_ratio_la) ** 2
    obs_peak_ratio_contrast = b2["edkins_pwr_mean"] / (0.5 * (r_peak_fig2d + r_peak_fig3c))

    # Intrinsic RMS electronic charge ratio sqrt(<|rho_1P|^2>/<|rho_2P|^2>)
    rms_bi = np.sqrt(b2["edkins_int2d_ratio"])
    rms_la_low = np.sqrt(r_int2d_fig2d)
    rms_la_hi = np.sqrt(r_int2d_fig3c)

    print(f"Sr-LBCO (Lee et al. 2026): FWHM_2P={fwhm_2p_sr:.3f} (xi_2P={xi_2p_sr:.1f} A), FWHM_1P={fwhm_1p_sr:.3f} (xi_1P={xi_1p_sr:.1f} A)")
    print(f"  Width ratio FWHM_1P/FWHM_2P = {w_ratio_sr:.2f} (INVERTED vs Bi-2212 1/1.8 = {1/1.8:.2f})")
    print(f"  Fe-LSCO: FWHM_1P ~ {fwhm_1p_fe:.3f} r.l.u. -> xi_1P ~ {xi_1p_fe:.1f} A")
    print(f"  Extracted xi_rel/hw (13-17 K, alpha_phi in [0.25, 1]): {xi_rel_min:.1f} - {xi_rel_max:.1f} A ({xi_rel_min/LA_A:.1f} - {xi_rel_max/LA_A:.1f} a_0)")
    print(f"  Peak ratios: Fig. 2d = {r_peak_fig2d:.4f} (SBR={sbr_fig2b*100:.2f}%), Fig. 3c = {r_peak_fig3c:.4f} (SBR={sbr_fig3a*100:.2f}%)")
    print(f"  Sr-LBCO integrated ratios: 1D-int = {r_int1d_fig2d:.3f}; 2D-int = {r_int2d_fig2d:.3f} (Fig. 2d) to {r_int2d_fig3c:.3f} (Fig. 3c)")
    print(f"  Bi-2212 STM 2D-int ratio = {b2['edkins_int2d_ratio']:.3f}")
    print(f"  Peak-height inversion check: (xi_ratio_Bi / xi_ratio_La)^2 = {geom_inversion_factor:.2f}x vs observed peak contrast = {obs_peak_ratio_contrast:.2f}x")
    print(f"  Unified intrinsic RMS charge ratio |rho_1P|/|rho_2P|: Bi-2212 = {rms_bi:.3f}, Sr-LBCO = {rms_la_low:.3f}-{rms_la_hi:.3f}")
    assert 0.40 <= rms_bi <= 0.60 and 0.40 <= rms_la_low <= 0.60


# =============================================================================
# BLOCK 4: Forgan (2015) Structure Factors, Le Tacon (2014) Phonons & Bounds
# =============================================================================
def verify_block4(b1, b2):
    print("\n" + "=" * 78)
    print("BLOCK 4: Forgan Structure Factors, Le Tacon Phonons & YBCO Bound Inversion")
    print("=" * 78)

    # International Tables Vol. C Table 6.1.1.4 Cromer-Mann atomic form factors
    CM_NEUTRAL = {
        'Y':  ([17.7760, 10.2946, 5.72629, 3.26588], [1.40290, 12.8006, 0.125599, 104.354], 1.91213),
        'Ba': ([20.3361, 19.2970, 10.8880, 2.69590], [3.21600, 0.275600, 20.2073, 167.202], 2.77310),
        'Cu': ([13.3380, 7.16760, 5.61580, 1.67350], [3.58280, 0.247000, 11.3966, 64.8126], 1.19100),
        'O':  ([3.04850, 2.28680, 1.54630, 0.86700], [13.2771, 5.70110, 0.323900, 32.9089], 0.25080),
    }
    CM_IONIC = {
        'Y':  ([17.9268, 9.15310, 1.76795, 5.33170], [1.53340, 11.1197, 0.220217, 25.0005], 1.81950),
        'Ba': ([20.1807, 19.1136, 10.9054, 0.77634], [3.21367, 0.283310, 20.0558, 51.7460], 3.02902),
        'Cu': ([11.8168, 7.11181, 5.78135, 1.14523], [3.37484, 0.244078, 7.98760, 19.8970], 1.14431),
        'O':  ([4.75800, 3.63700, 0.00000, 0.00000], [7.83100, 30.0500, 0.000000, 0.00000], 1.59400),
    }

    def f_at(tbl, el, Q):
        s = Q / (4.0 * np.pi)
        ai, bi, c0 = tbl[el]
        return c0 + sum(ak * np.exp(-bk * s ** 2) for ak, bk in zip(ai, bi))

    # Forgan et al. (2015) Table 1 displacements (units 1e-3 A)
    def F_forgan(H, K, L, mode="B1", is_3d=False, tbl=CM_NEUTRAL):
        Qx = 2.0 * np.pi * H / YBCO_A
        Qy = 2.0 * np.pi * K / YBCO_B
        Qz = 2.0 * np.pi * L / YBCO_C
        Q = np.sqrt(Qx ** 2 + Qy ** 2 + Qz ** 2)
        if mode == "B1":
            dw = np.exp(-4.8e-3 * (Qx ** 2 + Qy ** 2) - 3.2e-3 * Qz ** 2)
            atoms = [
                ('Y',  0.5, 0.5, 0.5,       1.50,  0.00, 1.0),
                ('Ba', 0.5, 0.5, Z_BA,      0.83,  0.65, 1.0),
                ('Ba', 0.5, 0.5, 1 - Z_BA,  0.83, -0.65, 1.0),
                ('Cu', 0.0, 0.0, Z_CU2,     1.48,  0.18, 1.0),
                ('Cu', 0.0, 0.0, 1 - Z_CU2, 1.48, -0.18, 1.0),
                ('O',  0.5, 0.0, Z_O2,     -1.66,  0.00, 1.0),
                ('O',  0.5, 0.0, 1 - Z_O2, -1.66,  0.00, 1.0),
                ('O',  0.0, 0.5, Z_O3,      2.64,  1.38, 1.0),
                ('O',  0.0, 0.5, 1 - Z_O3,  2.64, -1.38, 1.0),
                ('O',  0.0, 0.0, Z_O4,      0.00,  1.44, 1.0),
                ('O',  0.0, 0.0, 1 - Z_O4,  0.00, -1.44, 1.0),
            ]
            if not is_3d:
                atoms += [('Cu', 0.0, 0.0, 0.0, 0.0, 0.58, 1.0),
                          ('O',  0.0, 0.5, 0.0, 0.0, 0.58, 0.67)]
            Fc = sum(f_at(tbl, el, Q) * occ * (Qz * uc * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z))
                     for el, x, y, z, uc, ub, occ in atoms)
            Fp = sum(f_at(tbl, el, Q) * occ * (1j * Qy * ub * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z))
                     for el, x, y, z, uc, ub, occ in atoms)
        elif mode == "A1":
            dw = np.exp(-6.2e-3 * (Qx ** 2 + Qy ** 2) - 4.8e-3 * Qz ** 2)
            atoms = [
                ('Y',  0.5, 0.5, 0.5,       0.94,  0.00, 1.0),
                ('Ba', 0.5, 0.5, Z_BA,     -0.20,  1.30, 1.0),
                ('Ba', 0.5, 0.5, 1 - Z_BA, -0.20, -1.30, 1.0),
                ('Cu', 0.0, 0.0, Z_CU2,     1.06,  0.42, 1.0),
                ('Cu', 0.0, 0.0, 1 - Z_CU2, 1.06, -0.42, 1.0),
                ('O',  0.5, 0.0, Z_O2,      3.83,  2.30, 1.0),
                ('O',  0.5, 0.0, 1 - Z_O2,  3.83, -2.30, 1.0),
                ('O',  0.0, 0.5, Z_O3,     -0.94,  0.67, 1.0),
                ('O',  0.0, 0.5, 1 - Z_O3, -0.94, -0.67, 1.0),
                ('O',  0.0, 0.0, Z_O4,      0.00,  0.00, 1.0),
                ('O',  0.0, 0.0, 1 - Z_O4,  0.00,  0.00, 1.0),
            ]
            if not is_3d:
                atoms += [('Cu', 0.0, 0.0, 0.0, 0.0, 0.71, 1.0),
                          ('O',  0.0, 0.5, 0.0, 0.0, 0.71, 0.67)]
            Fc = sum(f_at(tbl, el, Q) * occ * (Qz * uc * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z))
                     for el, x, y, z, uc, ua, occ in atoms)
            Fp = sum(f_at(tbl, el, Q) * occ * (1j * Qx * ua * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z))
                     for el, x, y, z, uc, ua, occ in atoms)
        elif mode == "B3_L0":
            dw = np.exp(-4.8e-3 * (Qx ** 2 + Qy ** 2) - 3.2e-3 * Qz ** 2)
            # Mz-even benchmark: same |u_b| as B1, even across z=0.5
            atoms = [
                ('Ba', 0.5, 0.5, Z_BA,     0.65, 1.0), ('Ba', 0.5, 0.5, 1 - Z_BA,  0.65, 1.0),
                ('Cu', 0.0, 0.0, Z_CU2,    0.18, 1.0), ('Cu', 0.0, 0.0, 1 - Z_CU2, 0.18, 1.0),
                ('O',  0.0, 0.5, Z_O3,     1.38, 1.0), ('O',  0.0, 0.5, 1 - Z_O3,  1.38, 1.0),
                ('O',  0.0, 0.0, Z_O4,     1.44, 1.0), ('O',  0.0, 0.0, 1 - Z_O4,  1.44, 1.0),
            ]
            Fc = 0.0j
            Fp = sum(f_at(tbl, el, Q) * occ * (1j * Qy * ub * 1e-3) * np.exp(2j * np.pi * (H * x + K * y + L * z))
                     for el, x, y, z, ub, occ in atoms)
        else:
            raise ValueError(mode)
        return dw * (Fc + Fp), dw * Fc, dw * Fp

    # Verify exact L=0 extinction for 3D B1 and A1
    assert abs(F_forgan(0, 4.327, 0.0, "B1", True)[0]) < 1e-15
    assert abs(F_forgan(0, 1.685, 0.0, "B1", True)[0]) < 1e-15
    assert abs(F_forgan(1.685, 0, 0.0, "A1", True)[0]) < 1e-15

    # Compute structure factors at Vinograd, Blackburn, and optimal high-L / L=0 zones
    Fv2, Fv2c, Fv2p = F_forgan(0, 4.3270, -1.0, "B1", True)
    Fv1, Fv1c, Fv1p = F_forgan(0, 4.1635, -1.0, "B1", True)
    Fv2_i, _, _ = F_forgan(0, 4.3270, -1.0, "B1", True, CM_IONIC)
    Fv1_i, _, _ = F_forgan(0, 4.1635, -1.0, "B1", True, CM_IONIC)
    rat_vino = abs(Fv1) ** 2 / abs(Fv2) ** 2
    rat_vino_i = abs(Fv1_i) ** 2 / abs(Fv2_i) ** 2
    assert abs(rat_vino / rat_vino_i - 1.0) < 0.01  # <1% neutral vs ionic

    Fb2_3d, Fb2c, Fb2p = F_forgan(0, 1.6850, 1.0, "B1", True)
    Fb1_3d, _, _ = F_forgan(0, 1.8425, 1.0, "B1", True)
    rat_blkb_3d = abs(Fb1_3d) ** 2 / abs(Fb2_3d) ** 2

    Fa2_2d, Fa2c, Fa2p = F_forgan(1.6850, 0.0, 0.5, "A1", False)
    Fa1_2d, _, _ = F_forgan(1.8425, 0.0, 0.5, "A1", False)
    rat_blkb_2da = abs(Fa1_2d) ** 2 / abs(Fa2_2d) ** 2

    Fhi_65, Fhi_65c, Fhi_65p = F_forgan(0, 0.1575, 6.5, "B1", False)
    Fhi_70, Fhi_70c, Fhi_70p = F_forgan(0, 0.1575, 7.0, "B1", True)
    FB3_0, _, _ = F_forgan(0, 4.1635, 0.0, "B3_L0", True)

    print(f"Structure factor ratios (neutral vs ionic agree within {abs(rat_vino/rat_vino_i-1)*100:.2f}%):")
    print(f"  Vinograd (0,4.1635,-1)/(0,4.327,-1): |F1/F2|^2 = {rat_vino:.4f}, |Fb/Fc| = {abs(Fv2p)/abs(Fv2c):.2f} (99.7% basal u_b)")
    print(f"  Blackburn 3D (0,1.8425,1)/(0,1.685,1): |F1/F2|^2 = {rat_blkb_3d:.4f}, |Fb/Fc| = {abs(Fb2p)/abs(Fb2c):.2f}")
    print(f"  Blackburn 2D A1 (1.8425,0,0.5)/(1.685,0,0.5): |F1/F2|^2 = {rat_blkb_2da:.4f}, |Fa/Fc| = {abs(Fa2p)/abs(Fa2c):.2f}")
    print(f"  High-L optimal zones vs Vinograd (0,4.1635,-1):")
    print(f"    (0, 0.1575, 6.5): |F|^2 = {abs(Fhi_65)**2:.4f} ({abs(Fhi_65)**2/abs(Fv1)**2:.2f}x stronger, {abs(Fhi_65c)**2/(abs(Fhi_65c)**2+abs(Fhi_65p)**2)*100:.2f}% c-axis u_c)")
    print(f"    (0, 0.1575, 7.0): |F|^2 = {abs(Fhi_70)**2:.4f} ({abs(Fhi_70)**2/abs(Fv1)**2:.2f}x stronger, {abs(Fhi_70c)**2/(abs(Fhi_70c)**2+abs(Fhi_70p)**2)*100:.2f}% c-axis u_c)")
    print(f"  L=0 background-free B3 benchmark (0,4.1635,0): |F_B3|^2 = {abs(FB3_0)**2:.5f} ({abs(FB3_0)**2/abs(Fv1)**2:.2f}x Vinograd B1, while F_B1(L=0) = 0)")

    # Le Tacon et al. (2014) Fig. 4A phonon parameters (YBCO_6.6 at (0, K, 6.5))
    w_TA_0_2P, w_TA_ren_2P, w_TA_0_1P = 9.0, 7.3, 6.2
    w_op_0_2P, w_op_ren_2P, w_op_0_1P = 16.0, 11.4, 11.7
    lam_TA_2P = 1.0 - (w_TA_ren_2P / w_TA_0_2P) ** 2
    lam_op_2P = 1.0 - (w_op_ren_2P / w_op_0_2P) ** 2
    g_grad_31 = np.sin(np.pi * 0.155) ** 2 / np.sin(np.pi * 0.310) ** 2
    g_grad_327 = np.sin(np.pi * 0.1635) ** 2 / np.sin(np.pi * 0.327) ** 2
    R_eph_disp_opt = g_grad_31 * (w_op_0_2P / w_op_0_1P) ** 4
    R_eph_disp_TA = g_grad_31 * (w_TA_0_2P / w_TA_0_1P) ** 4
    R_eph_flat_opt = g_grad_327
    R_eph_kohn = 0.20  # lambda(q_1P)/lambda(q_2P) <= 0.10 times w_0^2(2P)/w_0^2(1P) ~ 2.0

    print(f"\nLe Tacon (2014) phonon softening & e-ph contrast R_eph = |u1/rho1|^2 / |u2/rho2|^2:")
    print(f"  lambda_TA(q_2P=0.31) = {lam_TA_2P:.3f}, lambda_opt(q_2P=0.31) = {lam_op_2P:.3f}")
    print(f"  Longitudinal gradient sin^2(pi q_1P)/sin^2(pi q_2P) = {g_grad_31:.4f} (q=0.31) / {g_grad_327:.4f} (q=0.327)")
    print(f"  Three R_eph regimes: dispersive B1 opt = {R_eph_disp_opt:.3f} (TA={R_eph_disp_TA:.3f}), flat optical = {R_eph_flat_opt:.3f}, Kohn-selective = {R_eph_kohn:.3f}")

    # Quantitative bound inversions (Vinograd 2024 & Blackburn 2023)
    R_geom_vino = 0.5 * rat_vino        # 0.5 from exact quadrature B1 projection
    R_geom_blkb_3d = 0.5 * rat_blkb_3d
    R_geom_blkb_2da = 0.5 * rat_blkb_2da
    reph_regimes = [("disp_opt", R_eph_disp_opt), ("flat_opt", R_eph_flat_opt), ("Kohn_sel", R_eph_kohn)]

    print(f"\nVINOGRAD (2024) Fig. 5b Bound Inversion (I_1P,max / I_2P,max^3D < 0.02 at (0, 4.1635, -1)):")
    vino_scenarios = [
        ("A: 3D in-phase (275,274,84 A)",             1.0),
        ("B: Z2 c-decohered (275,274 A, flat L-rod)", b1["R_L_vino_655"]),
        ("B': L=1/2 shifted (eta0=-0.7, at L=-1)",    b1["R_L_vino_655"] / b1["S1_L1_shift"]),
        ("C1: 2D-CDW widths (40,75,8 A)",             (275.0 * 274.0 * 84.0) / (40.0 * 75.0 * 8.0)),
        ("C2: 2D-CDW in-plane (40,75 A) + flat L",    (275.0 * 274.0) / (40.0 * 75.0) * b1["R_L_vino_655"]),
        ("C3: La-214-like (22,22 A) + flat L",        (275.0 * 274.0) / (22.0 * 22.0) * b1["R_L_vino_655"]),
    ]
    for name, dil in vino_scenarios:
        cols = []
        for rl, reph in reph_regimes:
            ub_3d = np.sqrt(0.02 * dil / (R_geom_vino * reph))
            ub_2d = ub_3d * np.sqrt(1.1 / 3.1)  # Vinograd Table II I_tot^3D/I_tot^2D = 1.1/3.1
            cols.append(f"{rl}:<{ub_3d:.2f}(2D:<{ub_2d:.2f})")
        print(f"  {name:44s} [dil={dil:7.1f}x]: " + " | ".join(cols))

    print(f"\nBLACKBURN (2023) 16 T 3D Bound Inversion (I_1P,max / I_2P,max^3D < 0.045 at (0, 1.8425, 1)):")
    blkb_scenarios = [
        ("A: 3D in-phase (310,143,47 A)",              1.0),
        ("B: Z2 c-decohered (310,143 A, flat L-rod)",  b1["R_L_blkb_667"]),
        ("C: 2D-like (70,70 A, flat L-rod)",           (310.0 * 143.0) / (70.0 * 70.0) * b1["R_L_blkb_667"]),
        ("D: Dipolar halo ring (45 A, flat L, 11.5x)", (310.0 * 143.0) / (45.0 * 45.0) * b1["R_L_blkb_667"] / b2["sup_rand_meron"]),
    ]
    for name, dil in blkb_scenarios:
        cols = [f"{rl}:<{np.sqrt(0.045 * dil / (R_geom_blkb_3d * reph)):.2f}" for rl, reph in reph_regimes]
        print(f"  {name:46s} [dil={dil:7.1f}x]: " + " | ".join(cols))

    # Blackburn 2D a-axis channel at (1.8425, 0, 0.5): I_1P,max / I_2P,max^{2D,a} <= 0.07
    # Field-induced halo fraction eta_2P(16 T) ~ 0.65 (Chang 2012; Blackburn Fig. 4: 3.5 -> 10 cts/s)
    eta_2p_16T = 0.65
    print(f"\nBLACKBURN (2023) 16 T 2D a-Axis Channel Check (I_1P,max / I_2P,max^2D,a <= 0.07 at (1.8425, 0, 0.5)):")
    for label, r_halo in [("Dipolar meron halo (b=0.60, rand)", b2["r_halo_dip_b60"]),
                          ("Dipolar meron halo (b=0.16, rand)", b2["r_halo_dip_825"]),
                          ("Non-dipolar s-wave halo (Edkins)",  b2["edkins_pwr_mean"])]:
        preds = [f"{rl}:{eta_2p_16T * r_halo * (R_geom_blkb_2da / b1['R_L_2D_ybco']) * reph:.4f}" for rl, reph in reph_regimes]
        print(f"  {label:36s}: predicted I_1P/I_2P^2D,a = " + " | ".join(preds))


# =============================================================================
# BLOCK 5: Soft-X-Ray Kinematic Accessibility (Cu L3 & O K Edges)
# =============================================================================
def verify_block5():
    print("\n" + "=" * 78)
    print("BLOCK 5: Soft-X-Ray (Cu-L3 931.5 eV & O-K 529.3 eV) Kinematic Windows")
    print("=" * 78)

    for edge, E_eV in [("Cu-L3", 931.5), ("O-K", 529.3)]:
        lam = HC_EV_A / E_eV
        Qmax = 4.0 * np.pi / lam
        print(f"  {edge} ({E_eV:.1f} eV, lambda = {lam:.3f} A, Q_max = {Qmax:.4f} A^-1):")
        for mat, lat_a, lat_c, q1_rlu, q2_rlu in [
            ("La-214 ", LA_A,   LA_C,   0.120,  0.235),
            ("YBCO   ", YBCO_B, YBCO_C, 0.1575, 0.315),
            ("Bi-2212", BI_A,   BI_C,   0.120,  0.240),
        ]:
            q1 = q1_rlu * 2.0 * np.pi / lat_a
            q2 = q2_rlu * 2.0 * np.pi / lat_a
            Lmax_1 = (lat_c / (2.0 * np.pi)) * np.sqrt(max(0.0, Qmax ** 2 - q1 ** 2))
            Lmax_2 = (lat_c / (2.0 * np.pi)) * np.sqrt(max(0.0, Qmax ** 2 - q2 ** 2))
            print(f"    {mat}: q_1P={q1:.3f} A^-1 -> L_max(1P)={Lmax_1:.2f} r.l.u. | q_2P={q2:.3f} A^-1 -> L_max(2P)={Lmax_2:.2f} r.l.u.")


if __name__ == "__main__":
    t0 = time.perf_counter()
    b1 = verify_block1()
    b2 = verify_block2()
    verify_block3(b2)
    verify_block4(b1, b2)
    verify_block5()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED WITH ZERO WARNINGS in {dt:.2f} s.")
    print("=" * 78)
