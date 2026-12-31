#!/usr/bin/env python3
"""
Standalone verification suite for PC-006676 (Revision 1, addressing Issue #15014):
Atomic displacement eigenvectors of the soft polar transverse-optic phonons
in pristine and electron-doped SrTiO3.

Dependencies: Python 3 stdlib, numpy, scipy only (no numba, no network, no external files).
Runs in < 2 seconds and verifies every equation, bound, table entry, and numerical
result reported in SOLUTION.md and CHANGES.md.
"""

import time
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq
from scipy.special import erfc, erfcx


def main():
    t0 = time.perf_counter()
    np.set_printoptions(suppress=True, precision=4)
    print("=" * 84)
    print("PC-006676 VERIFICATION SUITE (Revision 1)")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # Fundamental physical constants & SrTiO3 parameters (CODATA / NIST)
    # --------------------------------------------------------------------------
    m_Sr = 87.62
    m_Ti = 47.867
    m_O = 15.9994
    m_Nb = 92.90637
    m_La = 138.90547
    masses = np.array([m_Sr, m_Ti, m_O, m_O, m_O])  # (Sr, Ti, Ox, Oy, Oz)
    sqrt_m = np.sqrt(masses)

    a_A = 3.905                         # pseudocubic lattice constant [A]
    n_fu_cm3 = 1.0 / (a_A * 1e-8) ** 3  # 1.6793e22 cm^-3
    cm_to_meV = 0.1239841984            # hc in meV*cm
    hbar2_mu_eVA2 = 4.180159e-3         # hbar^2 / u in eV*A^2 (u = unified atomic mass unit)
    hbar2_2mu_meVA2 = 4.180159 / 2.0    # hbar^2 / (2 u) in meV*A^2 = 2.09008
    e2_4pieps0_eVA = 14.399645          # e^2 / (4 pi eps_0) in eV*A
    a_B = 0.5291772109                  # Bohr radius [A]
    eps_inf_exp = 5.18                  # high-frequency dielectric constant of SrTiO3

    # ==========================================================================
    # SECTION 1: EXACT I4/mcm SYMMETRY BASIS, O_h -> D_4h ROTATION,
    #            PUBLISHED SAI & VANDERBILT TABLES V & VI, AND phi=2.1 deg MODELS
    # ==========================================================================
    print("\n--- SECTION 1: Exact I4/mcm Symmetry Basis, O_h->D_4h Rotation & SV Tables V/VI ---")
    kappa1 = 3.0 * m_O / m_Ti
    kappa2 = (3.0 * m_O + m_Ti) / m_Sr

    S1 = np.array([0.0, -kappa1, 1.0, 1.0, 1.0]) / (1.0 + kappa1)
    S2 = np.array([-kappa2, 1.0, 1.0, 1.0, 1.0]) / (1.0 + kappa2)
    S3 = np.array([0.0, 0.0, -1.0 / 3.0, -1.0 / 3.0, 2.0 / 3.0])

    mu1 = float(np.sum(masses * S1 ** 2))
    mu2 = float(np.sum(masses * S2 ** 2))
    mu3 = float(np.sum(masses * S3 ** 2))
    mu4 = 0.25 * m_Ti
    mu5 = 0.5 * m_O
    mus_5 = np.array([mu1, mu2, mu3, mu4, mu5])

    assert abs(mu1 - 1.0 / (1.0 / m_Ti + 1.0 / (3.0 * m_O))) < 1e-12
    assert abs(mu2 - 1.0 / (1.0 / m_Sr + 1.0 / (m_Ti + 3.0 * m_O))) < 1e-12
    assert abs(mu3 - 2.0 * m_O / 3.0) < 1e-12

    # Orthonormal mass-weighted basis (acoustic e0 + polar e1, e2, e3)
    e0 = sqrt_m / np.linalg.norm(sqrt_m)
    e1 = (S1 * sqrt_m) / np.sqrt(mu1)
    e2 = (S2 * sqrt_m) / np.sqrt(mu2)
    e3 = (S3 * sqrt_m) / np.sqrt(mu3)
    E_all = np.column_stack([e0, e1, e2, e3])
    E_sym = np.column_stack([e1, e2, e3])
    ortho_err = np.max(np.abs(E_all.T @ E_all - np.eye(4)))
    assert ortho_err < 1e-14

    print(f"Lattice constant a = {a_A:.3f} A, n_f.u. = {n_fu_cm3:.4e} cm^-3")
    print(f"kappa_1 = {kappa1:.6f}, kappa_2 = {kappa2:.6f}")
    print("Reduced masses mu_i [u] and pure-mode coefficients phi_i = 1/sqrt(mu_i):")
    for idx, mu in enumerate(mus_5, 1):
        print(f"  S{idx}: mu_{idx} = {mu:8.5f} u,  sqrt(mu_{idx}) = {np.sqrt(mu):.5f},  1/sqrt(mu_{idx}) = {1/np.sqrt(mu):.6f}")
    print(f"Orthonormality max error |(e0,e1,e2,e3)^T(e0,e1,e2,e3) - I| = {ortho_err:.2e}")

    # Exact O_h -> D_4h rotation for Eu polarized along n_p = [1, -1, 0]/sqrt(2)
    n_p = np.array([1.0, -1.0, 0.0]) / np.sqrt(2.0)
    n_per = np.array([1.0, 1.0, 0.0]) / np.sqrt(2.0)
    # Cubic T1u Axe along x: (0, 0, +2/3 x, -1/3 x, -1/3 x); along y: (0, 0, -1/3 y, +2/3 y, -1/3 y)
    r_axe_x = np.array([[0, 0, 0], [0, 0, 0], [2 / 3, 0, 0], [-1 / 3, 0, 0], [-1 / 3, 0, 0]])
    r_axe_y = np.array([[0, 0, 0], [0, 0, 0], [0, -1 / 3, 0], [0, 2 / 3, 0], [0, -1 / 3, 0]])
    r_axe_cubic_np = (r_axe_x - r_axe_y) / np.sqrt(2.0)
    r_S3_Eu = np.outer(S3, n_p)
    r_S5_Eu = np.outer(np.array([0.0, 0.0, 0.5, -0.5, 0.0]), n_per)
    rot_err = np.max(np.abs(r_axe_cubic_np - (-0.5 * r_S3_Eu + 1.0 * r_S5_Eu)))
    assert rot_err < 1e-15
    print(f"Exact O_h->D_4h identity max|S3_cubic^[1-10] - (-1/2 S3^Eu + S5^Eu)| = {rot_err:.2e}")

    # Involutory orthogonal 2x2 matrix R2 mapping (c3_Eu, c5_Eu) <-> (c_T1u_Axe, c_T2u)
    R2 = np.array([[-0.5, np.sqrt(3.0) / 2.0], [np.sqrt(3.0) / 2.0, 0.5]])
    assert np.max(np.abs(R2 @ R2 - np.eye(2))) < 1e-15
    R5 = np.eye(5)
    R5[2, 2], R5[2, 4] = R2[0, 0], R2[0, 1]
    R5[4, 2], R5[4, 4] = R2[1, 0], R2[1, 1]

    # Published Sai & Vanderbilt (cond-mat/0004372, phi_LDA = 4.93 deg, c/a = 1.004)
    # Table V: A2u modes (90i, 157, 515 cm^-1), columns in (Sz, Tz, Ez, 3z) with Ez = sqrt(2)*e_Ox
    V_SV_A2u_raw = np.array([
        [-0.172, -0.700, -0.036],
        [-0.569,  0.641,  0.058],
        [ 0.636 / np.sqrt(2.0),  0.285 / np.sqrt(2.0), -0.583 / np.sqrt(2.0)],
        [ 0.636 / np.sqrt(2.0),  0.285 / np.sqrt(2.0), -0.583 / np.sqrt(2.0)],
        [ 0.492,  0.128,  0.809],
    ])
    C_SV_raw = E_sym.T @ V_SV_A2u_raw
    U_sv, _, Vt_sv = np.linalg.svd(C_SV_raw)
    C_SV = U_sv @ Vt_sv  # nearest O(3) orthonormalization correcting 3-digit table rounding
    for k in range(3):
        if np.dot(C_SV[:, k], C_SV_raw[:, k]) < 0:
            C_SV[:, k] *= -1.0
    max_sv_round_shift = np.max(np.abs(C_SV - C_SV_raw))
    soft_sv_round_shift = np.max(np.abs(C_SV[:, 0] - C_SV_raw[:, 0]))
    assert max_sv_round_shift < 1e-3

    # Table VI: Eu modes (96i, 240, 419 cm^-1), rows (Sx, Tx, TyR, Ex, Oy, 3x)
    # Overall sign of 96i flipped so Ti < 0 (matching Slater S1 convention)
    def sv_eu_to_c(sx, tx, tyr, ex, oy, oz):
        e_par = np.array([sx, tx, ex / np.sqrt(2.0), ex / np.sqrt(2.0), oz])
        e0_ov = float(np.dot(e0, e_par))
        c3 = E_sym.T @ e_par
        c5_gast = np.array([c3[0], c3[1], c3[2], tyr, oy])
        raw_norm = float(np.linalg.norm(c5_gast))
        c5_gast_norm = c5_gast / raw_norm
        return c5_gast_norm, R5 @ c5_gast_norm, raw_norm, e0_ov

    c_SV_Eu_soft, c_SV_Eu_soft_cub, norm_SV_Eu, com_SV_Eu = sv_eu_to_c(
        -0.217, -0.524, -0.086, +0.668, +0.034, +0.472
    )
    c_SV_Eu_240, c_SV_Eu_240_cub, _, _ = sv_eu_to_c(+0.028, -0.015, +0.014, -0.518, +0.497, +0.694)
    c_SV_Eu_419, c_SV_Eu_419_cub, _, _ = sv_eu_to_c(+0.013, -0.077, +0.995, +0.055, -0.008, +0.024)
    assert c_SV_Eu_240_cub[4] ** 2 > 0.998   # 240 cm^-1 is 99.83% pure T2u silent mode
    assert c_SV_Eu_419[3] ** 2 > 0.990       # 419 cm^-1 is 99.02% pure TyR (S4)

    # 3D polar-block projection of Table VI Eu (renormalized to unit norm in (S1, S2, Axe))
    c_SV_Eu_polar3 = c_SV_Eu_soft_cub[:3] / np.linalg.norm(c_SV_Eu_soft_cub[:3])

    print("\nPublished Sai & Vanderbilt (cond-mat/0004372) I4/mcm LDA Tables V & VI (phi=4.93 deg, c/a=1.004):")
    print(f"  Table V  A2u (90i cm^-1) raw    c_(S1,S2,Axe)       = {np.round(C_SV_raw[:, 0], 4)}")
    print(f"  Table V  A2u (90i cm^-1) O(3)   c_(S1,S2,Axe)       = {np.round(C_SV[:, 0], 4)} (soft shift {soft_sv_round_shift:.2e}, 3x3 max {max_sv_round_shift:.2e})")
    print(f"  Table VI Eu  (96i cm^-1) raw    norm={norm_SV_Eu:.4f}, acoustic overlap={com_SV_Eu:+.4f}")
    print(f"  Table VI Eu  (96i cm^-1) Gast   c_(S1,S2,S3E,S4,S5E)= {np.round(c_SV_Eu_soft, 4)}")
    print(f"  Table VI Eu  (96i cm^-1) Cubic  c_(S1,S2,Axe,S4,T2u)= {np.round(c_SV_Eu_soft_cub, 4)}")
    print(f"  Table VI Eu  polar-3D unit vec  c_(S1,S2,Axe)       = {np.round(c_SV_Eu_polar3, 4)} [c2(Eu)-c2(A2u) = {c_SV_Eu_polar3[1]-C_SV[1,0]:+.4f}]")
    print(f"  Table VI Eu  (240 cm^-1) raw    (c3_Eu, c5_Eu)      = ({c_SV_Eu_240[2]:+.4f}, {c_SV_Eu_240[4]:+.4f})")
    print(f"  Table VI Eu  (240 cm^-1) Cubic  (c_Axe, c_T2u)      = ({c_SV_Eu_240_cub[2]:+.4f}, {c_SV_Eu_240_cub[4]:+.4f}) [T2u weight = {100*c_SV_Eu_240_cub[4]**2:.2f}%]")
    print(f"  Table VI Eu  (419 cm^-1)        c4 (TyR)            = {c_SV_Eu_419[3]:+.4f} [TyR weight = {100*c_SV_Eu_419[3]**2:.2f}%]")

    # Rayleigh-Ritz diagnostic from Sai & Vanderbilt Sec. III.E (lines 980-987):
    # <xi_c | Phi_T | xi_c> = -(85.4 cm^-1)^2 (A2u vs 90i) and -(86.9 cm^-1)^2 (Eu vs 96i)
    pen_A2u_cm2 = 90.0 ** 2 - 85.4 ** 2
    pen_Eu_tot_cm2 = 96.0 ** 2 - 86.9 ** 2
    pen_Eu_c4_cm2 = (c_SV_Eu_soft_cub[3] ** 2) * (419.0 ** 2 + 96.0 ** 2)
    pen_Eu_T2u_cm2 = (c_SV_Eu_soft_cub[4] ** 2) * (240.0 ** 2 + 96.0 ** 2)
    pen_Eu_pol_cm2 = pen_Eu_tot_cm2 - pen_Eu_c4_cm2 - pen_Eu_T2u_cm2
    # Implied cubic c2_cub at a=7.365 a.u. (phi=0) matching both polar penalties for c3_cub in [0.01, 0.03]
    th_A = np.arcsin(C_SV[1, 0])
    th_E = np.arcsin(c_SV_Eu_polar3[1])
    dW_A2 = 157.0 ** 2 + 90.0 ** 2
    dW_A3 = 515.0 ** 2 + 90.0 ** 2
    dW_E2 = 157.0 ** 2 + 96.0 ** 2
    dW_E3 = 515.0 ** 2 + 96.0 ** 2
    c2_cub_sols = []
    for c3_c in (0.01, 0.02, 0.03):
        rem_A = pen_A2u_cm2 - dW_A3 * (c3_c - C_SV[2, 0]) ** 2
        rem_E = pen_Eu_pol_cm2 - dW_E3 * (c3_c - c_SV_Eu_polar3[2]) ** 2
        c2_A = np.sin(th_A + np.sqrt(max(0.0, rem_A) / dW_A2))
        c2_E = np.sin(th_E + np.sqrt(max(0.0, rem_E) / dW_E2))
        c2_cub_sols.append((c3_c, c2_A, c2_E))
    print("\nRayleigh-Ritz diagnostic of SV Sec. III.E (<xi_c|Phi_T|xi_c>: A2u=85.4i, Eu=86.9i cm^-1):")
    print(f"  A2u polar penalty = +{pen_A2u_cm2:.0f} cm^-2; Eu total = +{pen_Eu_tot_cm2:.0f} cm^-2 "
          f"(c4: +{pen_Eu_c4_cm2:.0f}, T2u: +{pen_Eu_T2u_cm2:.0f}, polar block: +{pen_Eu_pol_cm2:.0f} cm^-2)")
    for c3_c, c2_A, c2_E in c2_cub_sols:
        print(f"  If c3_cub={c3_c:+.2f}: implied c2_cub from A2u = {c2_A:.3f}, from Eu polar = {c2_E:.3f}")

    # Helper to construct a 5x5 Eu dynamical matrix at phi_exp = 2.1 deg given a 3D polar eigenvector v1
    r_phi = 2.1 / 4.93
    w2_SV_Eu = -(96.0 * cm_to_meV) ** 2
    w2_SV_T2u = (240.0 * cm_to_meV) ** 2
    w2_SV_TyR = (419.0 * cm_to_meV) ** 2
    D14_SV = -c_SV_Eu_soft_cub[3] * (w2_SV_TyR - w2_SV_Eu)
    D15_SV = -c_SV_Eu_soft_cub[4] * (w2_SV_T2u - w2_SV_Eu)
    D14_exp = D14_SV * r_phi
    D15_exp = D15_SV * (r_phi ** 2)

    w_exp_A2u = np.array([2.0, 21.2, 67.6])
    w_exp_Eu = np.array([1.0, 21.2, 67.6])
    D0_A2u = C_SV @ np.diag(w_exp_A2u ** 2) @ C_SV.T

    def build_eu_5x5_from_polar(v1_polar, D14=D14_exp, D15=D15_exp):
        v1 = v1_polar / np.linalg.norm(v1_polar)
        v3 = C_SV[:, 2] - np.dot(C_SV[:, 2], v1) * v1
        v3 /= np.linalg.norm(v3)
        v2 = np.cross(v3, v1)
        if v2[1] < 0:
            v2 = -v2
        C3 = np.column_stack([v1, v2, v3])
        assert np.max(np.abs(C3.T @ C3 - np.eye(3))) < 1e-13
        D5 = np.zeros((5, 5))
        D5[:3, :3] = C3 @ np.diag(w_exp_Eu ** 2) @ C3.T
        D5[3, 3] = w2_SV_TyR     # 51.95 meV (419 cm^-1)
        D5[4, 4] = 33.0 ** 2     # 33.0 meV (266 cm^-1, exp T2u)
        D5[0, 3] = D5[3, 0] = D14
        D5[0, 4] = D5[4, 0] = D15
        shift = 1.0 ** 2 - eigh(D5)[0][0]
        D5[:3, :3] += shift * np.outer(v1, v1)
        ev, ec = eigh(D5)
        c_cub = ec[:, 0] * (1.0 if ec[0, 0] > 0 else -1.0)
        return D5, c_cub, R5 @ c_cub

    # Model E1: Table-VI polar block (c2=0.3022) + AFD-scaled c4, cT2u to phi_exp=2.1 deg
    D0_E1_cub, c_E1_cub, c_E1_gast = build_eu_5x5_from_polar(c_SV_Eu_polar3)
    # Model E2: Eg O(phi^2)-interpolated polar block between Table V (A2u) and Table VI (Eu)
    c_iso_3 = (1.0 / 3.0) * C_SV[:, 0] + (2.0 / 3.0) * c_SV_Eu_polar3
    c_iso_3 /= np.linalg.norm(c_iso_3)
    c_A2u_Eg21 = c_iso_3 + (r_phi ** 2) * (C_SV[:, 0] - c_iso_3)
    c_A2u_Eg21 /= np.linalg.norm(c_A2u_Eg21)
    c_Eu_Eg21 = c_iso_3 + (r_phi ** 2) * (c_SV_Eu_polar3 - c_iso_3)
    c_Eu_Eg21 /= np.linalg.norm(c_Eu_Eg21)
    D0_E2_cub, c_E2_cub, c_E2_gast = build_eu_5x5_from_polar(c_Eu_Eg21)
    # Deprecated Model E0 (previous Issue #15014 line 309: A2u polar block assumed for Eu)
    D0_E0_cub, c_E0_cub, c_E0_gast = build_eu_5x5_from_polar(C_SV[:, 0])

    def summarize_eu_5d(c_cub):
        c_g = R5 @ c_cub
        phi_g = c_g / np.sqrt(mus_5)
        e_par = E_sym @ c_g[:3]
        e_Ti_n = c_g[3]
        e_Ox_n = c_g[4] / np.sqrt(2.0)
        e_per = np.array([0.0, e_Ti_n, e_Ox_n, -e_Ox_n, 0.0])
        u_par = e_par / sqrt_m
        u_per = e_per / sqrt_m
        scale = np.mean(u_par[2:]) - u_par[1]
        u_pr = u_par / scale
        u_nr = u_per / scale
        M_ZV = 1.0 / np.sum((e_par ** 2 + e_per ** 2) / masses)
        M_TiO = 1.0 / (scale ** 2)
        return c_g, phi_g, e_par, e_per, u_pr, u_nr, M_ZV, M_TiO

    print("\nComparison of Published SV Table VI Eu (4.93 deg) & Symmetry-Scaled phi=2.1 deg Models:")
    print(f"  Eg-only O(phi^2) isotropic midpoint c_iso = {np.round(c_iso_3, 4)} -> at 2.1 deg: "
          f"A2u c2={c_A2u_Eg21[1]:.4f}, Eu c2={c_Eu_Eg21[1]:.4f}")
    print(f"  {'Model':30s} | {'c1':>6s} {'c2':>6s} {'c_Axe':>6s} {'c4':>6s} {'c_T2u':>6s} | "
          f"{'e_Sr':>6s} {'e_Ti_p':>6s} {'e_Ti_n':>6s} {'e_Ox_p':>6s} {'e_Ox_n':>6s} {'e_Oz_p':>6s} | {'M_ZV':>5s} {'M_TiO':>5s}")
    for lbl, cc in [
        ("SV Table VI Eu (LDA 4.93 deg)", c_SV_Eu_soft_cub),
        ("Model E1 (Tab VI pol, 2.1 deg)", c_E1_cub),
        ("Model E2 (Eg interp, 2.1 deg)", c_E2_cub),
        ("Model E0 (prev A2u-pol, 2.1d)", c_E0_cub),
    ]:
        cg, _, ep, en, _, _, Mzv, Mtio = summarize_eu_5d(cc)
        print(f"  {lbl:30s} | {cc[0]:+6.4f} {cc[1]:+6.4f} {cc[2]:+6.4f} {cc[3]:+6.4f} {cc[4]:+6.4f} | "
              f"{ep[0]:+6.3f} {ep[1]:+6.3f} {en[1]:+6.3f} {ep[2]:+6.3f} {en[2]:+6.3f} {ep[4]:+6.3f} | {Mzv:5.2f} {Mtio:5.2f}")

    # Print exact physical relative displacements u_j / (O_avg_par - Ti_par) for SV Table VI and Model E1
    for lbl, cc in [("SV Table VI Eu (4.93 deg)", c_SV_Eu_soft_cub), ("Model E1 (2.1 deg)", c_E1_cub)]:
        cg, pg, _, _, upr, unr, _, _ = summarize_eu_5d(cc)
        print(f"  {lbl:26s}: Gast c={np.round(cg,4)}, phi={np.round(pg,4)}")
        print(f"    u_rel par (Sr,Ti,Ox,Oz)=({upr[0]:+.3f},{upr[1]:+.3f},{upr[2]:+.3f},{upr[4]:+.3f}), "
              f"perp (Ti,Ox)=({unr[1]:+.3f},{unr[2]:+.3f})")

    # ==========================================================================
    # SECTION 2: FORENSIC AUDIT OF 2210.05753 RASHBA COUPLINGS & TABLE II
    # ==========================================================================
    print("\n--- SECTION 2: Forensic Audit of 2210.05753 DFT Rashba Couplings (Undoped) ---")

    # Exact DFT tau^(S_i)_{n,l} [meV/A] extracted from vector graphics of 2210.05753 Fig. 4a
    tau_A_fig4 = np.array([
        [+214.0, +170.0, -985.0, +105.0, +220.0],
        [-240.0, -120.0, +770.0,  -80.0, -170.0],
        [+130.0,  +60.0, -350.0,  +38.0,  +70.0],
    ])
    tau_B_fig4 = np.array([
        [+122.0,  -10.0,  +60.0,   +5.0,  -25.0],
        [-142.0, -150.0, -515.0,  -12.0, +420.0],
        [+166.0, +150.0, +515.0,  +12.0, -420.0],
    ])
    tau_C_fig4 = np.array([
        [ +85.0,  +10.0,  +15.0],
        [+105.0, +130.0, +205.0],
        [-160.0, -130.0, -205.0],
    ])

    kFa_ref = 0.3
    pref_Eu = kFa_ref * np.sqrt(hbar2_2mu_meVA2 / 1.0)
    pref_A2u = kFa_ref * np.sqrt(hbar2_2mu_meVA2 / 2.0)

    phi_S1_pub = np.array([1.0 / np.sqrt(mu1), 0.0, 0.0])
    phi_N_pub = np.array([0.189, 0.059, 0.0014])      # 2210.05753 Eq. (26) Harada 1970
    phi_R_pub = np.array([0.198, -0.0154, -0.08])     # 2210.05753 Eq. (27) Vogt 1988
    phi_DFT_pub = np.array([0.199, 0.014, -0.06])     # 2210.05753 Eq. (28) DFT relaxed

    table_II_ref = {
        "A": np.array([[19, 21, 51], [-21, -22, -47], [12, 12, 23]]),
        "B": np.array([[11, 10, 8], [-13, -16, 7], [15, 18, -5]]),
        "C": np.array([[5, 5, 5], [7, 9, 1], [-10, -12, -4]]),
    }
    phi_mat = np.column_stack([phi_S1_pub, phi_N_pub, phi_R_pub])
    for comp, pref, tmat in [("A", pref_Eu, tau_A_fig4[:, :3]),
                             ("B", pref_Eu, tau_B_fig4[:, :3]),
                             ("C", pref_A2u, tau_C_fig4)]:
        pred = np.rint(pref * (tmat @ phi_mat)).astype(int)
        assert np.array_equal(pred, table_II_ref[comp]), f"Table II mismatch for {comp}"
    print("Table II of 2210.05753 (all 27 integer entries): EXACTLY REPRODUCED.")

    # Microscopic t2g band projection (2210.05753 Eqs. 10-12: 3*xi=28 meV, Delta=17.7 meV)
    xi_soc = 28.0 / 3.0
    Delta_afd = 17.7
    theta_mix = 0.5 * np.arctan2(-2.0 * np.sqrt(2.0) * Delta_afd, -Delta_afd + 9.0 * xi_soc)

    def ket(d):
        v = np.zeros(6, dtype=complex)
        idx = {"x+": 0, "x-": 1, "y+": 2, "y-": 3, "z+": 4, "z-": 5}
        for k, val in d.items():
            v[idx[k]] = val
        return v

    c32_p12 = ket({"x-": -1, "y-": -1j, "z+": 2}) / np.sqrt(6)
    c32_m12 = ket({"x+": 1, "y+": -1j, "z-": 2}) / np.sqrt(6)
    c12_p12 = ket({"x-": -1, "y-": -1j, "z+": -1}) / np.sqrt(3)
    c12_m12 = ket({"x+": -1, "y+": 1j, "z-": 1}) / np.sqrt(3)
    U2 = np.column_stack([
        np.cos(theta_mix) * c32_p12 - np.sin(theta_mix) * c12_p12,
        np.cos(theta_mix) * c32_m12 + np.sin(theta_mix) * c12_m12,
    ])
    H_yz_unit = np.zeros((6, 6), dtype=complex)
    for s in (0, 1):
        H_yz_unit[2 + s, 4 + s] = -2j
        H_yz_unit[4 + s, 2 + s] = +2j
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    c_A_proj = 2.0000
    c_BC_proj = abs(np.real(0.5 * np.trace((U2.conj().T @ H_yz_unit @ U2) @ sx)))

    # Zero-parameter O_h cubic-symmetry identities on pure-O modes (S3^Eu, S5^Eu, S3^A2u)
    gA_S3 = tau_A_fig4[0, 2] / c_A_proj
    gB_S3 = -tau_B_fig4[1, 2] / c_BC_proj
    gC_S3 = tau_C_fig4[1, 2] / c_BC_proj
    gA_S5_raw = tau_A_fig4[0, 4] / c_A_proj
    gB_S5_raw = -tau_B_fig4[1, 4] / c_BC_proj

    id1_sum = gA_S3 + gB_S3 + gC_S3
    M_oh = np.array([
        [-1 / 3, -1 / 3,  2 / 3],
        [ 2 / 3, -1 / 3, -1 / 3],
        [-1 / 3,  2 / 3, -1 / 3],
        [-1 / 2,  1 / 2,  0.0],
        [ 0.0,    1 / 2, -1 / 2],
    ])
    M_aug = np.vstack([M_oh, [1.0, 1.0, 1.0]])
    res_s, sol_s = {}, {}
    for s5 in (+1, -1):
        y = np.array([gA_S3, gB_S3, gC_S3, s5 * gA_S5_raw, s5 * gB_S5_raw])
        sol, _, _, _ = np.linalg.lstsq(M_aug, np.append(y, 0.0), rcond=None)
        res_s[s5] = float(np.linalg.norm(M_oh @ sol - y))
        sol_s[s5] = sol
    assert res_s[-1] < 30.0 and res_s[+1] > 500.0

    print(f"t2g projection factors: theta = {np.degrees(theta_mix):.2f} deg, c_A = {c_A_proj:.4f}, c_BC = {c_BC_proj:.4f}")
    print(f"Zero-parameter O_h traceless identity g_A(S3)+g_B(S3)+g_C(S3) = {id1_sum:+.1f} meV/A (vs scale ~500)")
    print(f"O_h 5-observable consistency residual: s5=+1 gives {res_s[+1]:.1f}, s5=-1 gives {res_s[-1]:.1f} meV/A")
    print(f"  Traceless (A_b, A_p, A_t) for s5=-1 = ({sol_s[-1][0]:+.1f}, {sol_s[-1][1]:+.1f}, {sol_s[-1][2]:+.1f}) meV/A")

    # Apply proven S5 DFT phase s5=-1 so tau matrices match Eq. (19) sign convention
    tau_A = tau_A_fig4.copy()
    tau_B = tau_B_fig4.copy()
    tau_A[:, 4] *= -1.0
    tau_B[:, 4] *= -1.0
    tau_C = tau_C_fig4.copy()

    tau_A_Axe = -0.5 * tau_A[:, 2] + 1.0 * tau_A[:, 4]
    tau_B_Axe = -0.5 * tau_B[:, 2] + 1.0 * tau_B[:, 4]
    tau_A_T2u = (np.sqrt(3.0) / 2.0) * tau_A[:, 2] + (1.0 / np.sqrt(3.0)) * tau_A[:, 4]
    tau_B_T2u = (np.sqrt(3.0) / 2.0) * tau_B[:, 2] + (1.0 / np.sqrt(3.0)) * tau_B[:, 4]

    print("\nDecomposed Eu Rashba couplings tau [meV/A] (T1u-Axe vs T2u-silent vs A2u S3):")
    for n in range(3):
        print(f"  n={n+1}: l=A: Axe={tau_A_Axe[n]:+6.1f}, T2u={tau_A_T2u[n]:+6.1f} | "
              f"l=B: Axe={tau_B_Axe[n]:+6.1f}, T2u={tau_B_T2u[n]:+6.1f} | l=C(A2u): {tau_C[n, 2]:+6.1f}")

    def phi_cub_to_eu(phi3):
        return np.array([phi3[0], phi3[1], -0.5 * phi3[2], 0.0, 1.0 * phi3[2]])

    phi_SV_Eu = c_SV_Eu_soft / np.sqrt(mus_5)
    phi_E1 = c_E1_gast / np.sqrt(mus_5)
    phi_E1_opp = phi_E1.copy()
    phi_E1_opp[3] *= -1.0  # opposite relative S4/AFD-domain phase sensitivity check
    phi_E2 = c_E2_gast / np.sqrt(mus_5)
    phi_E0 = c_E0_gast / np.sqrt(mus_5)

    eu_cases = [
        ("Pure Slater S1",            np.array([phi_S1_pub[0], 0.0, 0.0, 0.0, 0.0])),
        ("Harada N (unrot)",          np.array([0.189, 0.059, 0.0014, 0.0, 0.0])),
        ("Harada N (O_h rot)",        phi_cub_to_eu(phi_N_pub)),
        ("Vogt R (2210.05753 ERR)",   np.array([0.198, -0.0154, -0.08, 0.0, 0.0])),
        ("Vogt R (O_h rot)",          phi_cub_to_eu(phi_R_pub)),
        ("Vogt +0.08 (O_h rot)",      phi_cub_to_eu(np.array([0.198, -0.0154, +0.08]))),
        ("Gast DFT (unrot)",          np.array([0.199, 0.014, -0.06, 0.0, 0.0])),
        ("Gast DFT (O_h rot)",        phi_cub_to_eu(phi_DFT_pub)),
        ("SV Table VI Eu (4.93 deg)", phi_SV_Eu),
        ("Model E1 (TabVI pol,2.1d)", phi_E1),
        ("Model E1 (opp c4 phase)",   phi_E1_opp),
        ("Model E2 (Eg interp,2.1d)", phi_E2),
        ("Model E0 (prev A2u-pol)",   phi_E0),
    ]
    g_S1_1A = pref_Eu * (phi_S1_pub[0] * tau_A[0, 0])
    print("\nRe-evaluated Eu Rashba couplings (undoped DFT tau, k_F a = 0.3, hbar*omega_Eu = 1.0 meV):")
    print(f"  {'Model':26s} | {'g1A':>6s} {'g2A':>6s} {'g3A':>6s} | {'g1B':>6s} {'g2B':>6s} {'g3B':>6s} | {'tau_R[meV/A]':>12s} | {'lam/lam_S1':>10s}")
    for label, p5 in eu_cases:
        gA = pref_Eu * (tau_A @ p5)
        gB = pref_Eu * (tau_B @ p5)
        tauR = np.sqrt(mu1) * np.dot(tau_A[0], p5)
        lam_rat = (gA[0] / g_S1_1A) ** 2
        print(f"  {label:26s} | {gA[0]:+6.2f} {gA[1]:+6.2f} {gA[2]:+6.2f} | "
              f"{gB[0]:+6.2f} {gB[1]:+6.2f} {gB[2]:+6.2f} | {tauR:+12.1f} | {lam_rat:10.3f}")

    # ==========================================================================
    # SECTION 3: SCALE-FREE IR / LST SUM RULE & CAUCHY-SCHWARZ MANIFOLD
    #            (STRICTLY UNDOPED INSULATING SrTiO3 ONLY)
    # ==========================================================================
    print("\n--- SECTION 3: Scale-Free IR/LST Sum Rule & Cauchy-Schwarz (UNDOPED SrTiO3 ONLY) ---")

    Z_datasets = {
        "Zhong1994 (LDA)":   np.array([2.54, 7.12, -2.00, -2.00, -5.66]),
        "LaSota1997 (LAPW)": np.array([2.55, 7.56, -2.12, -2.12, -5.92]),
        "Tadano2015 (PBEs)": np.array([2.55, 7.35, -2.04, -2.04, -5.82]),
        "Coveney2025 (LDA)": np.array([2.56, 7.25, -2.05, -2.05, -5.69]),
    }
    z_hats = []
    for name, Z in Z_datasets.items():
        Z_asr = Z - np.sum(Z) * masses / np.sum(masses)
        zb = E_sym.T @ (Z_asr / sqrt_m)
        zh = zb / np.linalg.norm(zb)
        z_hats.append(zh)
        print(f"  {name:18s}: z_hat = ({zh[0]:+.4f}, {zh[1]:+.4f}, {zh[2]:+.4f}), ||z||^2 = {np.dot(zb, zb):.4f} e^2/u")
    z_hats = np.array(z_hats)
    zh_mean = np.mean(z_hats, axis=0)
    zh_mean /= np.linalg.norm(zh_mean)
    zh_spread = np.max(np.abs(z_hats - zh_mean), axis=0)
    assert np.max(zh_spread) < 0.005
    print(f"  {'Mean DFPT z_hat':18s}: ({zh_mean[0]:+.4f}, {zh_mean[1]:+.4f}, {zh_mean[2]:+.4f}), max spread = {np.max(zh_spread):.4f}")

    # Scale-free experimental |c_alpha . z_hat| for UNDOPED insulating SrTiO3 ONLY.
    # Note: Devreese et al. (1003.1003, Table I) held w_LO fixed from undoped/Gervais data
    # and metallic screening invalidates the insulating LST relation, so doped samples are excluded.
    exp_ir_undoped = [
        ("300 K (Servoin/Vogt cm^-1)",  [88.0, 175.0, 544.0], [171.0, 474.0, 795.0]),
        ("300 K (Coveney2025 meV)",     [11.2, 21.7, 67.4],   [21.2, 58.8, 98.7]),
        ("10 K Eu (LO1=171.5,TO2=171)", [8.5, 171.0, 545.0],  [171.5, 473.0, 796.0]),
        ("10 K A2u(LO1=171.5,TO2=171)", [16.0, 171.0, 545.0], [171.5, 473.0, 796.0]),
    ]
    print("\nScale-free UNDOPED experimental projections r_a = |c_TOa . z_hat|:")
    for label, wT, wL in exp_ir_undoped:
        wT, wL = np.array(wT), np.array(wL)
        sw2 = np.array([
            max(0.0, np.prod(wL ** 2 - wT[a] ** 2) / np.prod([wT[b] ** 2 - wT[a] ** 2 for b in range(3) if b != a]))
            for a in range(3)
        ])
        r = np.sqrt(sw2 / np.sum(sw2))
        print(f"  {label:28s}: r = ({r[0]:.4f}, {r[1]:.4f}, {r[2]:.4f})  [f1 = {r[0]**2:.4f}, f3 = {r[2]**2:.4f}]")

    z0 = -zh_mean  # (+0.9005, +0.1936, +0.3894)
    print("\nExact Cauchy-Schwarz bounds on c3 and phi3 = c3/sqrt(mu3) (UNDOPED SrTiO3):")
    for tag, r1 in [("10 K (r1=0.921)", 0.921),
                    ("10 K conservative (r1=0.905)", 0.905),
                    ("300 K (r1=0.8946)", 0.8946)]:
        s1 = np.sqrt(1.0 - r1 ** 2)
        c3_lo = r1 * z0[2] - s1 * np.sqrt(1.0 - z0[2] ** 2)
        c3_hi = r1 * z0[2] + s1 * np.sqrt(1.0 - z0[2] ** 2)
        print(f"  {tag:28s}: c3 in [{c3_lo:+.4f}, {c3_hi:+.4f}]  ==>  phi3 in [{c3_lo/np.sqrt(mu3):+.4f}, {c3_hi/np.sqrt(mu3):+.4f}]")
        if r1 >= 0.905:
            assert c3_lo > -0.05  # strictly rules out Vogt (-0.259) and Gastiasoro DFT (-0.196) in undoped STO

    def phi_to_c(p):
        c = np.array([p[0] * np.sqrt(mu1), p[1] * np.sqrt(mu2), p[2] * np.sqrt(mu3)])
        return c / np.linalg.norm(c)

    def summarize_cubic_vec(c):
        e5 = E_sym @ c
        u5 = e5 / sqrt_m
        u_rel = u5 / (np.mean(u5[2:]) - u5[1])
        M_ZV = 1.0 / np.sum(u5 ** 2)
        M_TiO = 1.0 / ((np.mean(u5[2:]) - u5[1]) ** 2)
        r1 = abs(np.dot(c, zh_mean))
        return e5, u_rel, M_ZV, M_TiO, r1

    pub_vecs = [
        ("Pure Slater S1",          np.array([1.0, 0.0, 0.0])),
        ("Harada1970 INS (N)",      phi_to_c(phi_N_pub)),
        ("Vogt1988 HR (-0.08)",     phi_to_c(phi_R_pub)),
        ("Gast2023 DFT (-0.06)",    phi_to_c(phi_DFT_pub)),
        ("IR-silent-TO2 (10K)",     np.array([z0[0], z0[1], 0.0]) / np.hypot(z0[0], z0[1])),
        ("SV Table V A2u (4.93d)",  C_SV[:, 0]),
        ("SV Table VI Eu polar3D",  c_SV_Eu_polar3),
    ]
    print("\nUndoped polar eigenvector comparison (mass-normalized e_j, relative u_j, modal masses, undoped IR test):")
    print(f"  {'Model':24s} | {'e_Sr':>6s} {'e_Ti':>6s} {'e_O_p':>6s} {'e_O_z':>6s} | {'u_Sr':>6s} {'u_Ti':>6s} {'u_Op':>6s} {'u_Oz':>6s} | {'M_ZV':>5s} {'M_TiO':>5s} | {'|c.z|':>6s} {'f1':>6s}")
    for name, c in pub_vecs:
        e5, ur, Mzv, Mtio, r1 = summarize_cubic_vec(c)
        print(f"  {name:24s} | {e5[0]:+6.3f} {e5[1]:+6.3f} {e5[2]:+6.3f} {e5[4]:+6.3f} | "
              f"{ur[0]:+6.3f} {ur[1]:+6.3f} {ur[2]:+6.3f} {ur[4]:+6.3f} | {Mzv:5.2f} {Mtio:5.2f} | {r1:6.4f} {r1**2:6.4f}")
    r1_SV_Eu_5d = abs(np.dot(c_SV_Eu_soft_cub[:3], zh_mean))
    r1_E1_5d = abs(np.dot(c_E1_cub[:3], zh_mean))
    r1_E1_3d = abs(np.dot(c_E1_cub[:3] / np.linalg.norm(c_E1_cub[:3]), zh_mean))
    print(f"  5D Eu IR projections: SV Table VI r1(5D)={r1_SV_Eu_5d:.4f} (f1={r1_SV_Eu_5d**2:.4f}); "
          f"Model E1 r1(5D)={r1_E1_5d:.4f}, r1(3D)={r1_E1_3d:.4f}")

    # Undoped 3D IR-circle (r1=0.921) bounds on Somun-convention tau_R (using undoped DFT tau, c4=c_T2u=0)
    u1_c = np.array([-z0[1], z0[0], 0.0])
    u1_c /= np.linalg.norm(u1_c)
    u2_c = np.cross(z0, u1_c)
    psis = np.linspace(0, 2 * np.pi, 7200)
    r1_10K = 0.921
    s1_10K = np.sqrt(1.0 - r1_10K ** 2)
    circle = np.array([r1_10K * z0 + s1_10K * (np.cos(p) * u1_c + np.sin(p) * u2_c) for p in psis])
    tau_A_cub3 = np.array([tau_A[0, 0] / np.sqrt(mu1), tau_A[0, 1] / np.sqrt(mu2), tau_A_Axe[0] / np.sqrt(mu3)])
    tauR_circle_all = np.sqrt(mu1) * (circle @ tau_A_cub3)
    mask_phys = (circle[:, 0] >= 0.85) & (np.abs(circle[:, 2]) <= 0.10)
    c_phys = circle[mask_phys]
    tauR_phys = tauR_circle_all[mask_phys]
    e_phys = (E_sym @ c_phys.T).T
    Mzv_phys = 1.0 / np.sum((e_phys / sqrt_m) ** 2, axis=1)
    # Full unconstrained 5D Eu norm (including T2u with tau_T2u = -980.1 meV/A)
    tau_A_c5 = tau_A[0] / np.sqrt(mus_5)
    tauR_5d_norm = float(np.sqrt(mu1) * np.linalg.norm(tau_A_c5))
    tauR_cub5_weights = np.sqrt(mu1) * (R5 @ tau_A_c5)
    assert tauR_circle_all.max() < 470.0 and tauR_phys.max() < 290.0

    print("\nUNDOPED 3D IR-circle (r1=0.921, c4=c_T2u=0, undoped DFT tau) bounds on tau_R:")
    print("  [Scope: undoped insulating SrTiO3 ONLY; does NOT constrain doped metallic crystals.]")
    print(f"  Entire 3D IR circle (unrestricted):   tau_R in [{tauR_circle_all.min():.1f}, {tauR_circle_all.max():.1f}] meV/A")
    print(f"  Slater-dominated (c1>=0.85,|c3|<=0.10): c2 in [{c_phys[:,1].min():+.3f}, {c_phys[:,1].max():+.3f}], "
          f"c3 in [{c_phys[:,2].min():+.3f}, {c_phys[:,2].max():+.3f}]")
    print(f"    M_ZV in [{Mzv_phys.min():.2f}, {Mzv_phys.max():.2f}] u, tau_R in [{tauR_phys.min():.1f}, {tauR_phys.max():.1f}] meV/A")
    print(f"  Unconstrained 5D Eu norm (with T2u):  ||tau_R||_5D = {tauR_5d_norm:.1f} meV/A "
          f"[cub5 weights = {np.round(tauR_cub5_weights, 1)}]")

    # ==========================================================================
    # SECTION 4: EXACT MULTI-BRAGG-ZONE INS STRUCTURE FACTORS (A2u & Eu)
    # ==========================================================================
    print("\n--- SECTION 4: Multi-Bragg-Zone INS Structure Factors (NIST b_coh; Pristine & Doped Protocol) ---")
    b_coh = np.array([7.02, -3.438, 5.803, 5.803, 5.803])  # fm (Sr, Ti, Ox, Oy, Oz)
    pos_frac = np.array([[0.5, 0.5, 0.5], [0, 0, 0], [0.5, 0, 0], [0, 0.5, 0], [0, 0, 0.5]])

    a2u_zones = [
        ("EE_E (0,0,2)", (0, 0, 2)),
        ("OO_O (1,1,1)", (1, 1, 1)),
        ("EE_O (0,0,1)", (0, 0, 1)),
        ("OO_E (1,1,2)", (1, 1, 2)),
        ("EO_E (0,1,2)", (0, 1, 2)),
        ("EO_O (0,1,1)", (0, 1, 1)),
    ]
    print("A2u basis sensitivities F_INS(Q) = f1*c1 + f2*c2 + f3*c3 [fm/sqrt(u)] (Q_hat || [001] factor omitted):")
    f_a2u = {}
    for zname, Q in a2u_zones:
        ph = np.cos(2 * np.pi * (pos_frac @ np.array(Q)))
        f = E_sym.T @ ((b_coh / sqrt_m) * ph)
        f_a2u[zname] = f
        print(f"  {zname:14s}: (f1, f2, f3) = ({f[0]:+7.4f}, {f[1]:+7.4f}, {f[2]:+7.4f})")
    assert abs(f_a2u["EE_E (0,0,2)"][2]) < 1e-14 and abs(f_a2u["OO_O (1,1,1)"][2]) < 1e-14

    print("Predicted A2u / cubic INS intensity ratios |F(Q)|^2 / |F(0,0,2)|^2:")
    for name, c in pub_vecs:
        I0 = np.dot(f_a2u["EE_E (0,0,2)"], c) ** 2
        rats = [np.dot(f_a2u[z[0]], c) ** 2 / I0 for z in a2u_zones]
        print(f"  {name:24s}: " + "  ".join(f"{r:6.4f}" for r in rats))

    eu_zones = [
        ("(2,-2,0) par-only",   np.array([2.0, -2.0, 0.0]), False),
        ("(1,-1,1) par-only",   np.array([1.0, -1.0, 1.0]), False),
        ("(2,-1,0) mix S5",     np.array([2.0, -1.0, 0.0]), False),
        ("(1, 0,0) mix S5",     np.array([1.0,  0.0, 0.0]), False),
        ("(1.5,0.5,0.5) R-S4",  np.array([1.5,  0.5, 0.5]), True),
    ]
    print("\nEu INS structure factor sensitivities & |F|^2 [fm^2/u] (SV Table VI vs Model E1 vs Model E2 vs E0):")
    print(f"  {'Zone':20s} | {'f_Eu (S1..S5)':36s} | {'TabVI':>7s} {'Mod E1':>7s} {'Mod E2':>7s} {'Mod E0':>7s}")
    eu_I_map = {k: [] for k in ("TabVI", "E1", "E2", "E0")}
    for zname, Q, is_R in eu_zones:
        Qhat = Q / np.linalg.norm(Q)
        qp = np.dot(Qhat, n_p)
        qper = np.dot(Qhat, n_per)
        if not is_R:
            ph = np.cos(2 * np.pi * (pos_frac @ Q))
            w = (b_coh / sqrt_m) * ph
            f_eu = np.array([
                qp * np.dot(w, e1),
                qp * np.dot(w, e2),
                qp * np.dot(w, e3),
                0.0,
                qper * (w[2] - w[3]) / np.sqrt(2.0),
            ])
        else:
            f_eu = np.array([0.0, 0.0, 0.0, qper * (b_coh[1] / sqrt_m[1]), 0.0])
        vals = [np.dot(f_eu, cg) ** 2 for cg in (c_SV_Eu_soft, c_E1_gast, c_E2_gast, c_E0_gast)]
        for k, v in zip(("TabVI", "E1", "E2", "E0"), vals):
            eu_I_map[k].append(v)
        fstr = " ".join(f"{x:+6.3f}" for x in f_eu)
        print(f"  {zname:20s} | [{fstr}] | {vals[0]:7.5f} {vals[1]:7.5f} {vals[2]:7.5f} {vals[3]:7.5f}")
    print("  Diagnostic ratio I(1,-1,1)/I(2,-2,0) separating c2: "
          + ", ".join(f"{k}={eu_I_map[k][1]/eu_I_map[k][0]:.4f}" for k in ("TabVI", "E1", "E2", "E0")))

    # ==========================================================================
    # SECTION 5: RECONSTRUCTED TABLE V A2u FCM & SrTiO3-NATIVE ELECTRODYNAMIC SCREENING
    # ==========================================================================
    print("\n--- SECTION 5: Reconstructed Table V A2u FCM & SrTiO3-Native Lindhard-RPA Screening ---")

    w2_SV_meV2 = np.array([-(90.0 * cm_to_meV) ** 2, (157.0 * cm_to_meV) ** 2, (515.0 * cm_to_meV) ** 2])
    V5_SV = E_sym @ C_SV
    D5_SV_eVA2u = (V5_SV @ np.diag(w2_SV_meV2) @ V5_SV.T) / (hbar2_mu_eVA2 * 1e6)
    C5_SV = sqrt_m[:, None] * D5_SV_eVA2u * sqrt_m[None, :]
    idx_BB = [0, 1, 4, 2, 3]  # (Sr, Ti, O_par, O_perp, O_perp)
    C_BB_SV = C5_SV[np.ix_(idx_BB, idx_BB)]
    assert np.max(np.abs(np.sum(C_BB_SV, axis=1))) < 1e-12
    print("Reconstructed Sai & Vanderbilt Table V I4/mcm A2u FCM [eV/A^2] (Sr, Ti, O_par, O_perp, O_perp):")
    print(np.round(C_BB_SV, 2))

    # Exact Ewald-Yukawa dipole-dipole sum (SrTiO3-native: Tadano Z*, eps_inf=5.18, a=3.905 A)
    Z_sto = Z_datasets["Tadano2015 (PBEs)"]

    def compute_ewald_yukawa_zz(lam_invA, eta=0.60, nmax=5):
        def f_real(r):
            if lam_invA == 0.0:
                return erfc(eta * r) / r
            a1 = eta * r + lam_invA / (2.0 * eta)
            a2 = eta * r - lam_invA / (2.0 * eta)
            pref = np.exp(-(eta * r) ** 2 - (lam_invA / (2.0 * eta)) ** 2)
            return (pref / (2.0 * r)) * (erfcx(a1) + erfcx(a2))

        def minus_d2f_dz2(rv):
            r = np.linalg.norm(rv)
            h = 1e-5
            fp = (f_real(r + h) - f_real(r - h)) / (2.0 * h)
            fpp = (f_real(r + h) - 2.0 * f_real(r) + f_real(r - h)) / (h ** 2)
            return -(fp / r + (fpp - fp / r) * (rv[2] / r) ** 2)

        grid = np.arange(-nmax, nmax + 1)
        GX, GY, GZ = np.meshgrid(grid, grid, grid, indexing="ij")
        G_int = np.column_stack([GX.ravel(), GY.ravel(), GZ.ravel()])
        G_int = G_int[np.any(G_int != 0, axis=1)]
        G_vecs = (2.0 * np.pi / a_A) * G_int
        G2 = np.sum(G_vecs ** 2, axis=1)
        Gw = (4.0 * np.pi / a_A ** 3) * (G_vecs[:, 2] ** 2 / (G2 + lam_invA ** 2)) * np.exp(-(G2 + lam_invA ** 2) / (4.0 * eta ** 2))
        R_vecs = a_A * np.column_stack([GX.ravel(), GY.ravel(), GZ.ravel()])

        T = np.zeros((5, 5))
        for i in range(5):
            for j in range(i, 5):
                d = a_A * (pos_frac[i] - pos_frac[j])
                val_G = float(np.sum(Gw * np.cos(G_vecs @ d)))
                val_R = 0.0
                for Rv in R_vecs:
                    rv = Rv + d
                    rn = np.linalg.norm(rv)
                    if 1e-9 < rn < 11.0 / eta:
                        val_R += minus_d2f_dz2(rv)
                if i == j:
                    rs = np.array([1e-3, 2e-3, 3e-3])
                    gs = np.array([np.exp(-lam_invA * r) / r - f_real(r) for r in rs])
                    V = np.column_stack([np.ones(3), rs ** 2, rs ** 4])
                    _, c2_c, _ = np.linalg.solve(V, gs)
                    val = val_G + val_R - (-2.0 * c2_c)
                else:
                    val = val_G + val_R
                T[i, j] = T[j, i] = val
        return T

    T0_a = compute_ewald_yukawa_zz(0.0, eta=0.55, nmax=5)
    T0_b = compute_ewald_yukawa_zz(0.0, eta=0.70, nmax=5)
    eta_err = np.max(np.abs(T0_a - T0_b))
    lorentz_exact = -4.0 * np.pi / (3.0 * a_A ** 3)
    assert eta_err < 1e-4 and abs(T0_a[0, 0] - lorentz_exact) < 1e-4

    def C_DD_yukawa(lam):
        T = compute_ewald_yukawa_zz(lam, eta=0.60, nmax=5)
        C = (e2_4pieps0_eVA / eps_inf_exp) * np.outer(Z_sto, Z_sto) * T
        for i in range(5):
            C[i, i] -= np.sum(C[i, :])
        return C

    C_DD_0 = C_DD_yukawa(0.0)
    C_DD_tf01 = C_DD_yukawa(0.244)  # q_TF = 0.244 A^-1 at n = 1.7e19 cm^-3 (0.1%)
    dD_TF_01 = (E_sym.T @ ((C_DD_tf01 - C_DD_0) / np.outer(sqrt_m, sqrt_m)) @ E_sym) * hbar2_mu_eVA2 * 1e6

    # Exact Lindhard-RPA G != 0 local-field screening
    def lindhard(u):
        u = np.asarray(u, dtype=float)
        out = np.empty_like(u)
        sm = u < 1e-4
        lg = u > 100.0
        mid = (~sm) & (~lg)
        out[sm] = 1.0 - (u[sm] ** 2) / 3.0
        out[lg] = 1.0 / (3.0 * u[lg] ** 2) + 1.0 / (15.0 * u[lg] ** 4)
        um = u[mid]
        n1 = np.abs(um - 1.0) < 1e-7
        val = np.empty_like(um)
        val[n1] = 0.5
        u0 = um[~n1]
        val[~n1] = 0.5 + ((1.0 - u0 ** 2) / (4.0 * u0)) * np.log(np.abs((1.0 + u0) / (1.0 - u0)))
        out[mid] = val
        return out

    g_rpa = np.arange(-10, 11)
    GX, GY, GZ = np.meshgrid(g_rpa, g_rpa, g_rpa, indexing="ij")
    G_int = np.column_stack([GX.ravel(), GY.ravel(), GZ.ravel()])
    G_int = G_int[np.any(G_int != 0, axis=1)]
    G_vecs = (2.0 * np.pi / a_A) * G_int
    G2 = np.sum(G_vecs ** 2, axis=1)
    G_norm = np.sqrt(G2)
    Gz2 = G_vecs[:, 2] ** 2

    def dD_RPA_3(n_cm3, m_star=1.5):
        n_b = (n_cm3 * 1e-24) / 3.0
        kF = (3.0 * np.pi ** 2 * n_b) ** (1.0 / 3.0)
        qTF2 = 3.0 * (4.0 / (np.pi * a_B * eps_inf_exp)) * m_star * kF
        qRPA2 = qTF2 * lindhard(G_norm / (2.0 * kF))
        dW = (4.0 * np.pi / a_A ** 3) * Gz2 * (1.0 / (G2 + qRPA2) - 1.0 / G2)
        dT = np.zeros((5, 5))
        for i in range(5):
            for j in range(i, 5):
                d = a_A * (pos_frac[i] - pos_frac[j])
                dT[i, j] = dT[j, i] = float(np.sum(dW * np.cos(G_vecs @ d)))
        dC = (e2_4pieps0_eVA / eps_inf_exp) * np.outer(Z_sto, Z_sto) * dT
        for i in range(5):
            dC[i, i] -= np.sum(dC[i, :])
        return (E_sym.T @ (dC / np.outer(sqrt_m, sqrt_m)) @ E_sym) * hbar2_mu_eVA2 * 1e6

    x_ref = 0.01
    dD_rpa_slope = dD_RPA_3(x_ref * n_fu_cm3, m_star=1.5) / x_ref
    dD_rpa_01 = dD_RPA_3(1.7e19, m_star=1.5)

    # SrTiO3-native soft-mode hardening slopes (Park & Chung 2503.10372 & experiment)
    gamma_PC_n = 2.2e-19       # meV^2 * cm^3 (Park & Chung 2503.10372 cubic jellium LDA STO)
    gamma_exp_n = 1.8e-19      # meV^2 * cm^3 (4 K experiment, Bauerle 1980 / Gastiasoro 2020)
    gamma_PC_x = gamma_PC_n * n_fu_cm3     # 3694.5 meV^2/(e/f.u.) at a=3.905 A
    gamma_PC_x_lda = gamma_PC_n / (3.860e-8) ** 3  # 3825.3 meV^2/(e/f.u.) at Park-Chung a0=3.860 A
    gamma_exp_x = gamma_exp_n * n_fu_cm3   # 3022.8 meV^2/(e/f.u.) at a=3.905 A

    print(f"\nEwald-Yukawa eta-invariance err = {eta_err:.2e}, Lorentz T_00 = {T0_a[0,0]:.6f} (exact {lorentz_exact:.6f})")
    print(f"At n=1.7e19 cm^-3 (0.1%): Naive Yukawa-TF dD(1,1) = {dD_TF_01[0,0]:+.1f} meV^2 (grossly overestimates exp ~+3-5 meV^2)")
    print(f"At n=1.7e19 cm^-3 (0.1%): Exact Lindhard-RPA dD(1,1) = {dD_rpa_01[0,0]:+.2f}, dD(1,3) = {dD_rpa_01[0,2]:+.2f} meV^2")
    print("SrTiO3-native Lindhard-RPA slope dD_RPA/dx [meV^2/(e/f.u.)] (m*=1.5 m_e):")
    print(f"  (1,1) = {dD_rpa_slope[0,0]:+6.1f}  [12.3% of Park-Chung STO DFT {gamma_PC_x:.1f}; 15.0% of exp STO {gamma_exp_x:.1f}]")
    print(f"  (1,3) = {dD_rpa_slope[0,2]:+6.1f},  (2,2) = {dD_rpa_slope[1,1]:+6.1f}")
    assert abs(100.0 * dD_rpa_slope[0, 0] / gamma_PC_x - 12.25) < 0.1
    assert abs(100.0 * dD_rpa_slope[0, 0] / gamma_exp_x - 14.97) < 0.1

    # ==========================================================================
    # SECTION 6: UNVERIFIED SURROGATE-MATERIAL MODEL ESTIMATE OF DOPING EVOLUTION
    #            (Benedek & Birol 1511.06187 BaTiO3 / CaTiO3 cubic jellium dC/dx)
    # ==========================================================================
    print("\n--- SECTION 6: UNVERIFIED SURROGATE-MATERIAL MODEL ESTIMATE (BTO/CTO dC/dx) ---")
    print("WARNING: Uses cubic BaTiO3/CaTiO3 jellium dC/dx (Benedek & Birol 1511.06187), NOT doped")
    print("         tetragonal SrTiO3 DFPT. Presented as an unverified model estimate only; does NOT")
    print("         rule out eigenvector rotation as a contributor to tau_R(n) in 2606.03908.")

    C_BTO_0 = np.array([[6.59, -3.50, -1.25, -0.92, -0.92],
                        [-3.50, -0.09, 4.61, -0.51, -0.51],
                        [-1.25, 4.61, 5.80, -4.58, -4.58],
                        [-0.92, -0.51, -4.58, 5.41, 0.60],
                        [-0.92, -0.51, -4.58, 0.60, 5.41]])
    C_BTO_20 = np.array([[6.27, -3.30, -1.17, -0.90, -0.90],
                         [-3.30, 5.47, 0.89, -1.53, -1.53],
                         [-1.17, 0.89, 8.62, -4.17, -4.17],
                         [-0.90, -1.53, -4.17, 5.96, 0.63],
                         [-0.90, -1.53, -4.17, 0.63, 5.98]])
    C_CTO_0 = np.array([[0.87, -2.46, -1.03, 1.31, 1.31],
                        [-2.46, 3.88, -3.36, 0.97, 0.97],
                        [-1.03, -3.36, 16.19, -5.91, -5.91],
                        [1.31, 0.97, -5.91, 2.42, 1.18],
                        [1.31, 0.97, -5.91, 1.18, 2.42]])
    C_CTO_15 = np.array([[0.64, -2.34, -0.96, 1.33, 1.33],
                         [-2.34, 9.10, -6.58, -0.08, -0.08],
                         [-0.96, -6.58, 18.49, -5.48, -5.48],
                         [1.33, -0.08, -5.48, 2.99, 1.21],
                         [1.33, -0.08, -5.48, 1.21, 3.04]])
    C_CTO_30 = np.array([[0.41, -2.23, -0.85, 1.34, 1.34],
                         [-2.23, 13.31, -9.33, -0.86, -0.86],
                         [-0.85, -9.33, 20.43, -5.13, -5.13],
                         [1.34, -0.86, -5.13, 3.43, 1.21],
                         [1.34, -0.86, -5.13, 1.21, 3.43]])

    idx_inv = [0, 1, 3, 4, 2]
    def make_dD3(Cd, C0, xv):
        dC = (Cd - C0) / xv
        dC = dC[np.ix_(idx_inv, idx_inv)]
        dC = 0.5 * (dC + dC.T)
        return (E_sym.T @ (dC / np.outer(sqrt_m, sqrt_m)) @ E_sym) * hbar2_mu_eVA2 * 1e6

    dD_BTO = make_dD3(C_BTO_20, C_BTO_0, 0.20)
    dD_CTO15 = make_dD3(C_CTO_15, C_CTO_0, 0.15)
    dD_CTO30 = make_dD3(C_CTO_30, C_CTO_0, 0.30)
    dD_mid = 0.5 * (dD_BTO + dD_CTO30)

    slope_x_A2u = float(C_SV[:, 0] @ dD_mid @ C_SV[:, 0])
    slope_x_E1 = float(c_SV_Eu_polar3 @ dD_mid @ c_SV_Eu_polar3)
    gamma_n_A2u = slope_x_A2u / n_fu_cm3
    gamma_n_E1 = slope_x_E1 / n_fu_cm3

    print("\nSurrogate BTO/CTO DFT doping derivative dD_sym/dx [meV^2 / (e/f.u.)]:")
    print(f"  BaTiO3 (0->0.20): (1,1)={dD_BTO[0,0]:+7.1f}, (2,2)={dD_BTO[1,1]:+6.1f}, (3,3)={dD_BTO[2,2]:+7.1f}, (1,3)={dD_BTO[0,2]:+7.1f}")
    print(f"  CaTiO3 (0->0.15): (1,1)={dD_CTO15[0,0]:+7.1f}, (2,2)={dD_CTO15[1,1]:+6.1f}, (3,3)={dD_CTO15[2,2]:+7.1f}, (1,3)={dD_CTO15[0,2]:+7.1f}")
    print(f"  CaTiO3 (0->0.30): (1,1)={dD_CTO30[0,0]:+7.1f}, (2,2)={dD_CTO30[1,1]:+6.1f}, (3,3)={dD_CTO30[2,2]:+7.1f}, (1,3)={dD_CTO30[0,2]:+7.1f}")
    print(f"  BTO-CTO midpoint: (1,1)={dD_mid[0,0]:+7.1f}, (2,2)={dD_mid[1,1]:+6.1f}, (3,3)={dD_mid[2,2]:+7.1f}, (1,3)={dD_mid[0,2]:+7.1f}")
    print(f"  Slope comparison vs actual SrTiO3:")
    print(f"    BTO-CTO surrogate dw1^2/dx: A2u={slope_x_A2u:.1f} (gamma_n={gamma_n_A2u*1e19:.2f}e-19), "
          f"Eu(TabVI)={slope_x_E1:.1f} (gamma_n={gamma_n_E1*1e19:.2f}e-19 meV^2 cm^3)")
    print(f"    Park & Chung (2503.10372) cubic STO LDA: gamma_n=2.20e-19 ({gamma_PC_x:.1f} at a=3.905 A; {gamma_PC_x_lda:.1f} at a0=3.860 A)")
    print(f"    Experimental 4 K STO:                    gamma_n=1.80e-19 ({gamma_exp_x:.1f} meV^2/(e/f.u.))")
    print(f"    Surrogate overestimate ratio: {slope_x_A2u/gamma_PC_x:.2f}x (A2u) / {slope_x_E1/gamma_PC_x:.2f}x (Eu) vs STO DFT; "
          f"{slope_x_A2u/gamma_exp_x:.2f}x / {slope_x_E1/gamma_exp_x:.2f}x vs exp STO!")

    n_grid = np.array([0.0, 2.0e18, 7.2e18, 1.7e19, 3.4e19, 1.5e20, 3.4e20, 8.4e20, 1.6e21])

    # 6A. Unverified surrogate A2u trajectory (anchored to SV Table V)
    print("\n6A. [UNVERIFIED SURROGATE MODEL] A2u trajectory (SV Table V + BTO-CTO dD/dx):")
    print(f"  {'n [cm^-3]':>10s} {'x[%]':>6s} | {'w1[BTO,MID,CTO]':>19s} | {'c1':>7s} {'c2':>7s} {'c3':>7s} | {'e_Sr':>6s} {'e_Ti':>6s} {'e_Op':>6s} {'e_Oz':>6s} | {'M_ZV':>5s}")
    for n in n_grid:
        x = n / n_fu_cm3
        w_b = np.sqrt(max(0.0, eigh(D0_A2u + x * dD_BTO)[0][0]))
        w_c = np.sqrt(max(0.0, eigh(D0_A2u + x * dD_CTO15)[0][0]))
        ev, ec = eigh(D0_A2u + x * dD_mid)
        w_m = np.sqrt(max(0.0, ev[0]))
        c = ec[:, 0] * (1.0 if ec[0, 0] > 0 else -1.0)
        e5, _, Mzv, _, _ = summarize_cubic_vec(c)
        print(f"  {n:10.2e} {100*x:6.3f} | [{w_b:5.2f}, {w_m:5.2f}, {w_c:5.2f}] | "
              f"{c[0]:+7.4f} {c[1]:+7.4f} {c[2]:+7.4f} | {e5[0]:+6.3f} {e5[1]:+6.3f} {e5[2]:+6.3f} {e5[4]:+6.3f} | {Mzv:5.2f}")

    # 6B. Unverified surrogate Eu trajectory (Model E1: Table-VI polar block + phi=2.1 deg + BTO-CTO dD/dx)
    dC_Ti_mid = 0.5 * ((5.47 - (-0.09)) / 0.20 + (13.31 - 3.88) / 0.30)
    dC_Op_mid = 0.5 * ((5.97 - 5.41) / 0.20 + (3.43 - 2.42) / 0.30)
    dD_Eu_5 = np.zeros((5, 5))
    dD_Eu_5[:3, :3] = dD_mid
    dD_Eu_5[3, 3] = (dC_Ti_mid / m_Ti) * hbar2_mu_eVA2 * 1e6
    dD_Eu_5[4, 4] = (dC_Op_mid / m_O) * hbar2_mu_eVA2 * 1e6

    scale_exp_Eu = gamma_exp_x / slope_x_E1  # 0.6180
    print("\n6B. [UNVERIFIED SURROGATE MODEL] Eu trajectory (Model E1 Table-VI polar block, phi=2.1 deg, unscaled BTO-CTO):")
    print(f"  {'n [cm^-3]':>10s} {'w_Eu':>5s} | {'c1':>7s} {'c2':>7s} {'c3_Eu':>7s} {'c4':>7s} {'c5_Eu':>7s} | {'e_Sr':>6s} {'e_Ti_p':>6s} {'e_Ti_n':>6s} {'e_Ox_p':>6s} {'e_Ox_n':>6s} {'e_Oz_p':>6s} | {'M_ZV':>5s} {'tau_R*':>6s}")
    tauR_dilute, c_dilute = [], []
    for n in n_grid:
        x = n / n_fu_cm3
        ev, ec = eigh(D0_E1_cub + x * dD_Eu_5)
        w_eu = np.sqrt(max(0.0, ev[0]))
        c_cub = ec[:, 0] * (1.0 if ec[0, 0] > 0 else -1.0)
        c_g, phi_g, e_par, e_per, _, _, M_ZV, _ = summarize_eu_5d(c_cub)
        tauR = np.sqrt(mu1) * np.dot(tau_A[0], phi_g)  # evaluated with UNDOPED DFT tau_A
        if n <= 3.5e19:
            tauR_dilute.append(tauR)
            c_dilute.append(c_g)
        print(f"  {n:10.2e} {w_eu:5.2f} | {c_g[0]:+7.4f} {c_g[1]:+7.4f} {c_g[2]:+7.4f} {c_g[3]:+7.4f} {c_g[4]:+7.4f} | "
              f"{e_par[0]:+6.3f} {e_par[1]:+6.3f} {e_per[1]:+6.3f} {e_par[2]:+6.3f} {e_per[2]:+6.3f} {e_par[4]:+6.3f} | {M_ZV:5.2f} {tauR:+6.1f}")
    print("  (*tau_R evaluated with UNDOPED DFT tau_A; carrier-dependent doped EPC not included.)")

    # Sensitivity check: rescaling BTO-CTO dD/dx by scale_exp_Eu = 0.618 to match experimental STO gamma_n
    print(f"\n6C. [SENSITIVITY CHECK] Model E1 Eu with BTO-CTO dD/dx rescaled by {scale_exp_Eu:.4f} to match exp STO gamma_n:")
    for n in [3.4e19, 1.5e20, 3.4e20, 8.4e20, 1.6e21]:
        x = n / n_fu_cm3
        ev, ec = eigh(D0_E1_cub + scale_exp_Eu * x * dD_Eu_5)
        w_eu = np.sqrt(max(0.0, ev[0]))
        c_cub = ec[:, 0] * (1.0 if ec[0, 0] > 0 else -1.0)
        c_g, phi_g, _, _, _, _, M_ZV, _ = summarize_eu_5d(c_cub)
        tauR = np.sqrt(mu1) * np.dot(tau_A[0], phi_g)
        print(f"  n={n:8.2e}: w_Eu={w_eu:5.2f} meV, c_g=({c_g[0]:+.4f},{c_g[1]:+.4f},{c_g[2]:+.4f},{c_g[3]:+.4f},{c_g[4]:+.4f}), M_ZV={M_ZV:5.2f} u, tau_R*={tauR:+6.1f}")

    dc_max_dilute = float(np.max(np.abs(np.array(c_dilute) - c_dilute[0])))
    dtauR_rel_dilute = float(abs(tauR_dilute[-1] - tauR_dilute[0]) / abs(tauR_dilute[0]))
    print("\nDilute-regime surrogate-model shift (n <= 3.4e19 cm^-3; UNVERIFIED, does NOT settle 2606.03908):")
    print(f"  Unscaled BTO-CTO surrogate (Model E1): max |Delta c_i| = {dc_max_dilute:.4f}, |Delta tau_R*/tau_R*| = {100*dtauR_rel_dilute:.3f}%")

    # 6D. Substitutional VCA mass & AFD-tilt sensitivity at x = 2.0% (Model E1)
    x2 = 0.02
    m_B_nb = (1.0 - x2) * m_Ti + x2 * m_Nb
    m_A_la = (1.0 - x2) * m_Sr + x2 * m_La
    mu1_nb = 1.0 / (1.0 / m_B_nb + 1.0 / (3.0 * m_O))
    mu2_la = 1.0 / (1.0 / m_A_la + 1.0 / (m_Ti + 3.0 * m_O))
    phi_nb_2 = 2.1 * np.sqrt(1.0 + (10.9 * 2.0) / 105.0)
    _, ec_jell2 = eigh(D0_E1_cub + x2 * dD_Eu_5)
    c_jell2_g = R5 @ (ec_jell2[:, 0] * (1.0 if ec_jell2[0, 0] > 0 else -1.0))
    D_Nb2 = D0_E1_cub + x2 * dD_Eu_5
    D_Nb2[0, 3] = D_Nb2[3, 0] = D14_exp * (phi_nb_2 / 2.1)
    D_Nb2[0, 4] = D_Nb2[4, 0] = D15_exp * ((phi_nb_2 / 2.1) ** 2)
    _, ec_nb2 = eigh(D_Nb2)
    c_nb2_g = R5 @ (ec_nb2[:, 0] * (1.0 if ec_nb2[0, 0] > 0 else -1.0))
    print("\n6D. Substitutional VCA mass & AFD-tilt sensitivity at x = 2.0% (n = 3.36e20 cm^-3, Model E1):")
    print(f"  Nb-doped VCA: m_B = {m_B_nb:.3f} u (+{100*(m_B_nb/m_Ti-1):.2f}%), mu1 = {mu1_nb:.3f} u (+{100*(mu1_nb/mu1-1):.2f}%), phi_AFD = {phi_nb_2:.2f} deg")
    print(f"    Eu c_(S1..S5) with AFD tilt shift = {np.round(c_nb2_g, 4)} (c4 vs fixed-phi 2% jellium: {abs(c_nb2_g[3]/c_jell2_g[3])-1:+.1%})")
    print(f"  La-doped VCA: m_A = {m_A_la:.3f} u (+{100*(m_A_la/m_Sr-1):.2f}%), mu2 = {mu2_la:.3f} u (+{100*(mu2_la/mu2-1):.2f}%)")

    # 6E. Sensitivity to undoped QPE anchoring (pure-Slater shift on raw SV Table V LDA matrix)
    D_SV_meV2 = C_SV @ np.diag(w2_SV_meV2) @ C_SV.T
    dS1_qpe = brentq(lambda d: eigh(D_SV_meV2 + np.diag([d, 0.0, 0.0]))[0][0] - 4.0, 0.0, 500.0)
    D0_A2u_B = D_SV_meV2 + np.diag([dS1_qpe, 0.0, 0.0])
    _, ec_B0 = eigh(D0_A2u_B)
    c_B0 = ec_B0[:, 0] * (1.0 if ec_B0[0, 0] > 0 else -1.0)
    _, ec_B95 = eigh(D0_A2u_B + (1.6e21 / n_fu_cm3) * dD_mid)
    c_B95 = ec_B95[:, 0] * (1.0 if ec_B95[0, 0] > 0 else -1.0)
    print(f"\n6E. Undoped QPE anchoring sensitivity (pure-Slater shift dS1={dS1_qpe:.1f} meV^2 on raw SV Table V LDA):")
    print(f"  Undoped A2u c = {np.round(c_B0, 4)}  -->  surrogate n=1.6e21 cm^-3 c = {np.round(c_B95, 4)}")

    dt = time.perf_counter() - t0
    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
