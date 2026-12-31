#!/usr/bin/env python3
"""
Verification script for PC-003426 (Revision 1, addressing issue #14929):
Effect of applied mechanical stress on microstructural hydrogen trap binding strength.

Uses only Python stdlib, numpy, and scipy (no network access).
Reproduces every analytical identity and numerical value reported in SOLUTION.md
and CHANGES.md, including:
  - Part 1: Dilute-limit Legendre transform, Cottrell cross-coupling, and 4th-rank
            tensor rotation invariance to machine precision.
  - Part 2: BCC tungsten (W) VASP DFT multi-occupancy traps, sign-reversal proof,
            3-way open-system decomposition, and closed-system detrapping.
  - Part 3: BCC alpha-Fe anisotropic loading paths, Snoek degeneracy lifting,
            pure-shear crossover T_x = 352.33 K, and cubic uniaxial-strain GB ratios.
  - Part 4: BCC alpha-Fe dislocations in the exact <111> dislocation frame (full
            4th-rank rotated C'_{pqrs} and alpha'_{pqrs} tensors, analytical identity
            kappa_<111>, coordinate-invariance check < 1e-14 eV, full cubic-anisotropic
            Stroh fields for [111] screw and 1/2[111](-110) edge dislocations, and
            screw EC <-> HC core transition).
  - Part 5: Parametric sensitivity study in the AISI 4135 steel continuum multi-trap
            HEDE model (open crack-tip sensitivity, consistent Cottrell-dislocation
            closed-system sweep at fixed eta_d = 1.00, and systematic 2D (eta_gb, eta_d)
            closed-system sensitivity grid).
"""

import os

# Cap BLAS/OpenMP threads before importing numpy/scipy
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
import numpy as np
from scipy import integrate, optimize

# =============================================================================
# Physical Constants (CODATA 2018 exact)
# =============================================================================
EV_TO_J = 1.602176634e-19
KB_EV_K = 8.617333262e-5               # eV / K
N_A = 6.02214076e23                    # 1 / mol
R_GAS = 8.314462618                    # J / (mol K)
GPA_TO_EV_A3 = 1e9 * 1e-30 / EV_TO_J   # 0.006241509074460763 eV / A^3
KJMOL_TO_EV = 1000.0 / (N_A * EV_TO_J) # 0.010364269656262174 eV / (kJ/mol)

VOIGT_PAIRS = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]


# =============================================================================
# 4th-Rank Tensor & Voigt Utilities
# =============================================================================
def build_cubic_tensor4(t11, t12, t44):
    """Build full 3x3x3x3 cubic 4th-rank tensor with stiffness/polarizability symmetries."""
    T = np.zeros((3, 3, 3, 3), dtype=float)
    for i in range(3):
        T[i, i, i, i] = t11
        for j in range(3):
            if i != j:
                T[i, i, j, j] = t12
                T[i, j, i, j] = t44
                T[i, j, j, i] = t44
    return T


def rotate_tensor4(T, Q):
    """Rotate 4th-rank tensor: T'_{pqrs} = Q_{pi} Q_{qj} Q_{rk} Q_{sl} T_{ijkl}."""
    return np.einsum("pi,qj,rk,sl,ijkl->pqrs", Q, Q, Q, Q, T)


def tensor4_to_voigt(T):
    """Convert 4th-rank stiffness-type tensor T_{ijkl} to 6x6 Voigt matrix."""
    M = np.zeros((6, 6), dtype=float)
    for I, (i, j) in enumerate(VOIGT_PAIRS):
        for J, (k, l) in enumerate(VOIGT_PAIRS):
            M[I, J] = T[i, j, k, l]
    return M


def voigt_strain_to_mat(ev):
    """Engineering Voigt strain [e11, e22, e33, 2e23, 2e13, 2e12] -> 3x3 symmetric strain."""
    return np.array([
        [ev[0], 0.5 * ev[5], 0.5 * ev[4]],
        [0.5 * ev[5], ev[1], 0.5 * ev[3]],
        [0.5 * ev[4], 0.5 * ev[3], ev[2]],
    ], dtype=float)


def mat_to_voigt_strain(E):
    """3x3 symmetric strain -> engineering Voigt strain."""
    return np.array([E[0, 0], E[1, 1], E[2, 2], 2.0 * E[1, 2], 2.0 * E[0, 2], 2.0 * E[0, 1]], dtype=float)


def voigt_stress_to_mat(sv):
    """Voigt stress [s11, s22, s33, s23, s13, s12] -> 3x3 symmetric stress."""
    return np.array([
        [sv[0], sv[5], sv[4]],
        [sv[5], sv[1], sv[3]],
        [sv[4], sv[3], sv[2]],
    ], dtype=float)


def mat_to_voigt_stress(S):
    """3x3 symmetric stress -> Voigt stress."""
    return np.array([S[0, 0], S[1, 1], S[2, 2], S[1, 2], S[0, 2], S[0, 1]], dtype=float)


def solve_stroh_dislocation(C_p, b_in_frame):
    """
    Exact cubic-anisotropic Stroh sextic formalism for a straight dislocation along e3
    with Burgers vector b_in_frame (expressed in the dislocation frame e1, e2, e3).
    Verifies elastic equilibrium (div sigma = 0), Burgers circuit integral, and zero net force.
    Returns (Cv_p, Sv_p, strain_voigt_fn).
    """
    Cv_p = tensor4_to_voigt(C_p)
    Sv_p = np.linalg.inv(Cv_p)

    Q_m = np.array([[C_p[i, 0, k, 0] for k in range(3)] for i in range(3)], dtype=float)
    R_m = np.array([[C_p[i, 0, k, 1] for k in range(3)] for i in range(3)], dtype=float)
    T_m = np.array([[C_p[i, 1, k, 1] for k in range(3)] for i in range(3)], dtype=float)

    T_inv = np.linalg.inv(T_m)
    N_mat = np.block([
        [-T_inv @ R_m.T, T_inv],
        [R_m @ T_inv @ R_m.T - Q_m, -R_m @ T_inv],
    ])
    evals, evecs = np.linalg.eig(N_mat)

    idx = [i for i in range(6) if evals[i].imag > 0.0]
    assert len(idx) == 3, f"Expected 3 Stroh roots with Im(p)>0, got {len(idx)}"
    p_pos = evals[idx]

    A_mat = np.zeros((3, 3), dtype=complex)
    L_mat = np.zeros((3, 3), dtype=complex)
    for col, i in enumerate(idx):
        a_v = evecs[:3, i]
        l_v = evecs[3:, i]
        norm = np.sqrt(2.0 * np.dot(a_v, l_v))
        A_mat[:, col] = a_v / norm
        L_mat[:, col] = l_v / norm

    # Stroh completeness identities: 2 Re(A L^T) = I, 2 Re(L L^T) = 0
    assert np.allclose(2.0 * np.real(A_mat @ L_mat.T), np.eye(3), atol=1e-12)
    assert np.allclose(2.0 * np.real(L_mat @ L_mat.T), np.zeros((3, 3)), atol=1e-12)

    q_vec = L_mat.T @ np.asarray(b_in_frame, dtype=float)

    def strain_v(x1, x2):
        z = x1 + p_pos * x2
        du1 = (1.0 / math.pi) * np.imag(A_mat @ (q_vec / z))
        du2 = (1.0 / math.pi) * np.imag(A_mat @ (p_pos * q_vec / z))
        return np.array([du1[0], du2[1], 0.0, du2[2], du1[2], du1[1] + du2[0]], dtype=float)

    def stress_v(x1, x2):
        return Cv_p @ strain_v(x1, x2)

    # 1. Verify equilibrium div(sigma) = 0 at generic off-axis point
    h = 1e-6
    x1_t, x2_t = 1.3, 1.7
    ds1 = (stress_v(x1_t + h, x2_t) - stress_v(x1_t - h, x2_t)) / (2.0 * h)
    ds2 = (stress_v(x1_t, x2_t + h) - stress_v(x1_t, x2_t - h)) / (2.0 * h)
    div_sig = np.array([ds1[0] + ds2[5], ds1[5] + ds2[1], ds1[4] + ds2[3]])
    assert np.linalg.norm(div_sig) / GPA_TO_EV_A3 < 1e-7, f"Stroh equilibrium error: {div_sig}"

    # 2. Verify Burgers circuit integral around r = 2.0
    n_pts = 2000
    ths = np.linspace(0.0, 2.0 * math.pi, n_pts, endpoint=False)
    dth = 2.0 * math.pi / n_pts
    du_int = np.zeros(3)
    f_int = np.zeros(3)
    for th in ths:
        x1p, x2p = 2.0 * math.cos(th), 2.0 * math.sin(th)
        z = x1p + p_pos * x2p
        du1 = (1.0 / math.pi) * np.imag(A_mat @ (q_vec / z))
        du2 = (1.0 / math.pi) * np.imag(A_mat @ (p_pos * q_vec / z))
        du_int += (-2.0 * math.sin(th) * du1 + 2.0 * math.cos(th) * du2) * dth
        sv = Cv_p @ np.array([du1[0], du2[1], 0.0, du2[2], du1[2], du1[1] + du2[0]])
        nx, ny = math.cos(th), math.sin(th)
        f_int += np.array([sv[0] * nx + sv[5] * ny, sv[5] * nx + sv[1] * ny, sv[4] * nx + sv[3] * ny]) * (2.0 * dth)
    assert np.allclose(du_int, b_in_frame, atol=1e-10), f"Burgers integral mismatch: {du_int}"
    assert np.linalg.norm(f_int) / GPA_TO_EV_A3 < 1e-10, f"Net force mismatch: {f_int}"

    return Cv_p, Sv_p, strain_v


def main():
    t0 = time.perf_counter()
    print("=" * 88)
    print("PC-003426 VERIFICATION SUITE (REVISION 1)")
    print("=" * 88)

    # =========================================================================
    # PART 1: EXACT THERMODYNAMIC, ELASTIC & ROTATIONAL-INVARIANCE IDENTITIES
    # =========================================================================
    print("\n[PART 1] Verifying Dilute-Limit Legendre Transform & Elastic Identities")
    # Alpha-Fe cubic constants, H dipole & polarizability from Lucas et al. (2026), arXiv:2606.26782
    C11_Fe_GPa, C12_Fe_GPa, C44_Fe_GPa = 296.0, 147.0, 96.0
    C11_Fe, C12_Fe, C44_Fe = np.array([C11_Fe_GPa, C12_Fe_GPa, C44_Fe_GPa]) * GPA_TO_EV_A3
    C_t4 = build_cubic_tensor4(C11_Fe, C12_Fe, C44_Fe)
    C_voigt = tensor4_to_voigt(C_t4)
    S_voigt = np.linalg.inv(C_voigt)

    # Tetragonal H dipole variants (arXiv:2606.26782 Eqs. 10-12) & polarizability (Eq. 6)
    p1, p2 = 5.87, 5.44  # eV
    P_variants = {
        "x": np.array([p2, p1, p1, 0.0, 0.0, 0.0]),
        "y": np.array([p1, p2, p1, 0.0, 0.0, 0.0]),
        "z": np.array([p1, p1, p2, 0.0, 0.0, 0.0]),
    }
    Om_variants = {k: S_voigt @ P for k, P in P_variants.items()}
    a11, a12, a44 = 7.52, 9.55, -9.08  # eV (arXiv:2606.26782 Eq. 6, cube-axis constants)
    alpha_t4 = build_cubic_tensor4(a11, a12, a44)
    alpha_voigt = tensor4_to_voigt(alpha_t4)
    A_voigt = S_voigt @ alpha_voigt @ S_voigt  # Stress-form diaelastic tensor A = S : alpha : S

    # Verify Legendre transform G_def - G_perf = -sig:Om - 0.5*sig:A:sig + O(1/V) + O(1/V^2)
    sig_test = np.array([3.0, -1.0, 0.5, 1.2, -0.7, 0.4]) * GPA_TO_EV_A3
    V_test = 1.0e7  # A^3
    C_eff = C_voigt - alpha_voigt / V_test
    eps_eq = np.linalg.solve(C_eff, sig_test + P_variants["z"] / V_test)
    G_def = 0.5 * V_test * eps_eq @ C_eff @ eps_eq - P_variants["z"] @ eps_eq - V_test * sig_test @ eps_eq
    eps_perf = S_voigt @ sig_test
    G_perf = 0.5 * V_test * eps_perf @ C_voigt @ eps_perf - V_test * sig_test @ eps_perf
    dG_num = G_def - G_perf
    dG_dilute = -sig_test @ Om_variants["z"] - 0.5 * sig_test @ A_voigt @ sig_test
    corr_invV = (
        -0.5 * (P_variants["z"] @ S_voigt @ P_variants["z"])
        - (sig_test @ A_voigt @ P_variants["z"])
        - 0.5 * (sig_test @ (A_voigt @ alpha_voigt @ S_voigt) @ sig_test)
    ) / V_test
    leg_err = abs(dG_num - (dG_dilute + corr_invV))
    print(f"  Legendre transform check (V=1e7 A^3): |num - (dilute + O(1/V))| = {leg_err:.3e} eV")
    assert leg_err < 1e-11, f"Legendre transform mismatch: {leg_err}"

    # Verify Cottrell linear-dipole cancellation + exact bilinear cross-coupling
    eps_d_test = np.array([0.015, 0.015, 0.015, 0.03, -0.02, 0.01])
    eps_ext_test = S_voigt @ sig_test
    eps_tot = eps_d_test + eps_ext_test
    E_trap = -P_variants["z"] @ eps_tot - 0.5 * eps_tot @ alpha_voigt @ eps_tot
    E_bulk = -P_variants["z"] @ eps_ext_test - 0.5 * eps_ext_test @ alpha_voigt @ eps_ext_test
    Eb_full = E_bulk - E_trap
    Eb_zero = P_variants["z"] @ eps_d_test + 0.5 * eps_d_test @ alpha_voigt @ eps_d_test
    Eb_cross_ana = eps_d_test @ alpha_voigt @ S_voigt @ sig_test
    cott_err = abs((Eb_full - Eb_zero) - Eb_cross_ana)
    print(f"  Cottrell cross-coupling identity residual = {cott_err:.3e} eV")
    assert cott_err < 1e-15

    # Verify general 4th-rank tensor frame-rotation invariance to machine precision
    e1_111 = np.array([1.0, -1.0, 0.0]) / math.sqrt(2.0)
    e2_111 = np.array([1.0, 1.0, -2.0]) / math.sqrt(6.0)
    e3_111 = np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0)
    Q_111 = np.vstack([e1_111, e2_111, e3_111])
    assert np.allclose(Q_111 @ Q_111.T, np.eye(3), atol=1e-15)
    assert abs(np.linalg.det(Q_111) - 1.0) < 1e-15

    C_111_t4 = rotate_tensor4(C_t4, Q_111)
    alpha_111_t4 = rotate_tensor4(alpha_t4, Q_111)
    C_111_v = tensor4_to_voigt(C_111_t4)
    alpha_111_v = tensor4_to_voigt(alpha_111_t4)
    S_111_v = np.linalg.inv(C_111_v)

    eps_d_111 = mat_to_voigt_strain(Q_111 @ voigt_strain_to_mat(eps_d_test) @ Q_111.T)
    sig_111 = mat_to_voigt_stress(Q_111 @ voigt_stress_to_mat(sig_test) @ Q_111.T)
    Eb_cross_111 = eps_d_111 @ alpha_111_v @ S_111_v @ sig_111
    rot_err_gen = abs(Eb_cross_ana - Eb_cross_111)
    print(f"  General 4th-rank tensor rotation invariance residual = {rot_err_gen:.3e} eV")
    assert rot_err_gen < 1e-14

    # =========================================================================
    # PART 2: BCC TUNGSTEN (W) — VASP DFT MULTI-OCCUPANCY TRAPS
    # Sources: Mason et al. 2023 (2305.10814 Tabs 1, 4), Mason et al. 2019 (1812.06874),
    #          Tirumala et al. 2025 (2509.22012 Tab 4), Mason et al. 2026 (2607.06122 Sec 2.2)
    # =========================================================================
    print("\n[PART 2] BCC Tungsten (W) VASP DFT Multi-Occupancy Traps")
    a0_W = 3.186  # A (2305.10814 Table 1)
    Omega0_W = a0_W**3 / 2.0  # 16.169916 A^3
    C11_W, C12_W, C44_W = 3.229, 1.224, 0.888  # eV/A^3 (2305.10814 Table 1)
    B_W_eV = (C11_W + 2.0 * C12_W) / 3.0
    B_W_GPa = B_W_eV / GPA_TO_EV_A3
    Omega_L_W = 0.15 * Omega0_W  # 2.425487 A^3 (De Backer 2018 / 2305.10814 Table 4)
    Omega_rel_vHn = np.array([-0.32, -0.24, -0.205, -0.170, -0.131, -0.094, -0.055]) * Omega0_W
    dOm_add_vHn = np.diff(Omega_rel_vHn)
    dOm_b_vHn = dOm_add_vHn - Omega_L_W
    eta_vHn = dOm_add_vHn / Omega_L_W
    slope_vHn_meV = dOm_b_vHn * GPA_TO_EV_A3 * 1000.0
    Eb_W_stat = np.array([1.28, 1.25, 1.11, 1.00, 0.91, 0.32])  # eV (Heinola 2010b / 2305.10814 Tab 4)
    Eb_W_zpe = np.array([1.43, 1.41, 1.22, 1.11, 1.00, 0.47])   # eV (with ZPE, 2305.10814 Tab 4)
    W_deg_mason = np.array([1, 6, 3, 12, 12, 3, 1], dtype=float)  # 2607.06122 Sec 2.2
    W_deg_sym = np.array([1, 6, 3, 12, 12, 6, 1], dtype=float)    # hole-particle symmetry check
    Omega_v_form = Omega0_W + Omega_rel_vHn[0]  # +0.68 Omega0_W

    print(f"  W DFT: Omega0 = {Omega0_W:.4f} A^3, B = {B_W_GPa:.2f} GPa, Omega_L = {Omega_L_W:.4f} A^3 (+{Omega_L_W*GPA_TO_EV_A3*1e3:.3f} meV/GPa)")
    assert abs(Omega0_W - 16.1699) < 1e-3
    assert abs(B_W_GPa - 303.19) < 0.05
    assert np.all(eta_vHn < 1.0) and np.all(slope_vHn_meV < 0.0)

    print("  Monovacancy VH_n (n=1..6) DFT slopes (2305.10814 Tab 4):")
    for i in range(6):
        eb5 = Eb_W_stat[i] + 5.0 * slope_vHn_meV[i] / 1000.0
        eb10 = Eb_W_stat[i] + 10.0 * slope_vHn_meV[i] / 1000.0
        boost5 = math.exp(-5.0 * slope_vHn_meV[i] / (1000.0 * KB_EV_K * 300.0))
        print(f"    n={i+1}: Eb0={Eb_W_stat[i]:.2f}({Eb_W_zpe[i]:.2f} ZPE) eV, dOm_add={dOm_add_vHn[i]/Omega0_W:+.3f}Om0, "
              f"eta={eta_vHn[i]:.3f}, dEb/ds_h={slope_vHn_meV[i]:+.2f} meV/GPa, Eb(5GPa)={eb5:.3f}, Eb(10GPa)={eb10:.3f} eV, xL_crit_boost(300K,5GPa)={boost5:.2f}x")
    cum_slope_W = float(np.sum(slope_vHn_meV))
    print(f"    Cumulative 6H: sum(dOm_add)={np.sum(dOm_add_vHn)/Omega0_W:+.3f}Om0, sum(dOm_b)={np.sum(dOm_b_vHn)/Omega0_W:+.3f}Om0, slope={cum_slope_W:+.2f} meV/GPa")
    assert abs(cum_slope_W - (-64.088)) < 0.02

    # SIA crowdion iH (2305.10814 Tabs 1, 4 & text)
    dOm_add_iH = (1.719 - 1.57) * Omega0_W
    eta_iH = dOm_add_iH / Omega_L_W
    slope_iH_meV = (dOm_add_iH - Omega_L_W) * GPA_TO_EV_A3 * 1000.0
    print(f"  SIA crowdion iH: Eb0=0.33 eV, dOm_add=+0.149 Om0, eta={eta_iH:.3f}, dEb/ds_h={slope_iH_meV:+.3f} meV/GPa")
    assert abs(eta_iH - 0.9933) < 1e-3

    # Sign reversal across W DFT complexes in Tirumala et al. 2025 (2509.22012 Table 4, Omega_L=0.18 Om0)
    Omega_L_W25 = 0.18 * Omega0_W
    Ef_H_25 = 0.93
    complexes_25 = [
        ("V -> VH1",          3.49,  3.21, -0.32, -0.27),
        ("VHe1 -> VHe1H1",    5.09,  5.00, -0.23, -0.11),
        ("VHe1H1 -> VHe1H2",  5.00,  4.99, -0.11,  0.01),
        ("VHe1H2 -> VHe1H3",  4.99,  5.01,  0.01,  0.10),
        ("VHe1H3 -> VHe1H4",  5.01,  5.07,  0.10,  0.30),
        ("VHe2H1 -> VHe2H2",  8.12,  8.13,  0.09,  0.27),
        ("VHe3 -> VHe3H1",   11.22, 11.22,  0.14,  0.37),
        ("He1 -> He1H1",      6.22,  7.00,  0.36,  0.59),
        ("He1H2 -> He1H3",    7.64,  8.35,  0.77,  0.96),
        ("V2He1H1->V2He1H2",  8.17,  7.65, -0.43, -0.37),
    ]
    print("  Sign-reversal proof (2509.22012 Tab 4, Omega_L=0.18 Om0):")
    n_weaken, n_neutral, n_strengthen = 0, 0, 0
    for name, Ep, Ec, Op, Oc in complexes_25:
        eb0 = Ep + Ef_H_25 - Ec
        dO = Oc - Op
        eta = dO / 0.18
        sl = (dO - 0.18) * Omega0_W * GPA_TO_EV_A3 * 1000.0
        if sl < -1e-6:
            n_weaken += 1
            tag = "WEAKEN"
        elif sl > 1e-6:
            n_strengthen += 1
            tag = "STRENGTHEN"
        else:
            n_neutral += 1
            tag = "NEUTRAL"
        print(f"    {name:<18}: Eb0={eb0:.2f} eV, dOm_add={dO:+.2f}Om0, eta={eta:.3f}, slope={sl:+6.2f} meV/GPa [{tag}]")
    assert n_weaken > 0 and n_neutral > 0 and n_strengthen > 0

    # Grand-canonical W monovacancy statistics & exact path-integrated 3-way decomposition
    def w_vac_state(sh_GPa, mu_rel, T, Eb0=Eb_W_stat, W_deg=W_deg_mason, Om_L=Omega_L_W, const_Eb=False):
        beta = 1.0 / (KB_EV_K * T)
        sh = sh_GPa * GPA_TO_EV_A3
        ln_lam = beta * (mu_rel + sh * Om_L)
        if const_Eb:
            Bn = np.concatenate(([0.0], np.cumsum(Eb0)))
            dBn = np.zeros(7)
        else:
            dOb = dOm_add_vHn - Om_L
            Bn = np.concatenate(([0.0], np.cumsum(Eb0 + sh * dOb)))
            dBn = np.concatenate(([0.0], np.cumsum(dOb)))
        n = np.arange(7, dtype=float)
        lw = np.log(W_deg) + n * ln_lam + beta * Bn
        lw -= np.max(lw)
        y = np.exp(lw)
        y /= np.sum(y)
        mn = float(np.sum(n * y))
        vn = float(np.sum((n - mn) ** 2 * y))
        cov_dB = float(np.sum((n - mn) * (dBn - np.sum(dBn * y)) * y))
        lam = math.exp(ln_lam)
        x_L = 6.0 * lam / (1.0 + lam)
        return dict(y=y, mean_n=mn, var_n=vn, cov_dB=cov_dB, x_L=x_L, ln_lam=ln_lam)

    # Verify differential covariance identity vs central finite difference
    T_fd, mu_fd, sh_fd, h_fd = 600.0, -0.807, 2.5, 1e-5
    st_p = w_vac_state(sh_fd + h_fd, mu_fd, T_fd)
    st_m = w_vac_state(sh_fd - h_fd, mu_fd, T_fd)
    st_0 = w_vac_state(sh_fd, mu_fd, T_fd)
    dn_dsh_fd = (st_p["mean_n"] - st_m["mean_n"]) / (2.0 * h_fd)
    beta_fd = 1.0 / (KB_EV_K * T_fd)
    dn_dsh_ana = beta_fd * (st_0["var_n"] * Omega_L_W + st_0["cov_dB"]) * GPA_TO_EV_A3
    fd_err = abs(dn_dsh_fd - dn_dsh_ana)
    print(f"  Differential covariance identity residual = {fd_err:.3e} GPa^-1")
    assert fd_err < 1e-9

    print("  Open-system (fixed mu_H) 3-way path-integrated decomposition (0 -> 5 GPa):")
    for T, xL0, sh_t in [(600.0, 1e-6, 5.0), (1000.0, 1e-5, 5.0)]:
        beta = 1.0 / (KB_EV_K * T)
        lam0 = (xL0 / 6.0) / (1.0 - xL0 / 6.0)
        mu_rel = math.log(lam0) / beta
        s0 = w_vac_state(0.0, mu_rel, T)
        s1 = w_vac_state(sh_t, mu_rel, T)
        s1_c = w_vac_state(sh_t, mu_rel, T, const_Eb=True)
        dI, _ = integrate.quad(lambda u: beta * w_vac_state(u * sh_t, mu_rel, T)["var_n"] * Omega_L_W * (sh_t * GPA_TO_EV_A3), 0, 1, epsabs=1e-13, epsrel=1e-13)
        dII, _ = integrate.quad(lambda u: beta * w_vac_state(u * sh_t, mu_rel, T)["cov_dB"] * (sh_t * GPA_TO_EV_A3), 0, 1, epsabs=1e-13, epsrel=1e-13)
        dn_exact = s1["mean_n"] - s0["mean_n"]
        dn_const = s1_c["mean_n"] - s0["mean_n"]
        resid = abs((dI + dII) - dn_exact)
        assert resid < 1e-13
        I1, _ = integrate.quad(lambda u: (beta * w_vac_state(u * sh_t, mu_rel, T)["var_n"] * Omega_L_W * (sh_t * GPA_TO_EV_A3)) / w_vac_state(u * sh_t, mu_rel, T)["mean_n"], 0, 1, epsabs=1e-13, epsrel=1e-13)
        I2, _ = integrate.quad(lambda u: (beta * w_vac_state(u * sh_t, mu_rel, T)["cov_dB"] * (sh_t * GPA_TO_EV_A3)) / w_vac_state(u * sh_t, mu_rel, T)["mean_n"], 0, 1, epsabs=1e-13, epsrel=1e-13)
        I3 = beta * Omega_v_form * (sh_t * GPA_TO_EV_A3)
        ln_CT_exact = math.log(s1["mean_n"] / s0["mean_n"]) + I3
        assert abs((I1 + I2 + I3) - ln_CT_exact) < 1e-13
        cancel_pct = 100.0 * (-dII) / dI
        overest = dn_const / dn_exact
        chi_sig0 = beta * s0["cov_dB"] * GPA_TO_EV_A3
        print(f"    T={T:.0f}K, xL(0)={xL0:.0e}: <n>: {s0['mean_n']:.4f}->{s1['mean_n']:.4f} (const-Eb: {s1_c['mean_n']:.4f}), "
              f"dn={dn_exact:+.4f} = dI({dI:+.4f}) + dII({dII:+.4f}) [cancel={cancel_pct:.1f}%, const-Eb overest={overest:.2f}x, resid={resid:.1e}]")
        print(f"      Var(n): {s0['var_n']:.4f}->{s1['var_n']:.4f} (const-Eb: {s1_c['var_n']:.4f}); "
              f"ln(CT/CT0)={ln_CT_exact:.3f} = I1({I1:+.4f}) + I2({I2:+.4f}) + I3({I3:+.4f}, rho_v boost={math.exp(I3):.1f}x); chi_sig(0)={chi_sig0:+.4f} GPa^-1")

    # Sensitivity check at T=600 K: W_5=6, ZPE binding energies, Omega_L=0.18 Om0
    beta600 = 1.0 / (KB_EV_K * 600.0)
    mu600 = math.log((1e-6 / 6.0) / (1.0 - 1e-6 / 6.0)) / beta600
    s0_sym, s1_sym = w_vac_state(0.0, mu600, 600.0, W_deg=W_deg_sym), w_vac_state(5.0, mu600, 600.0, W_deg=W_deg_sym)
    s1_sym_c = w_vac_state(5.0, mu600, 600.0, W_deg=W_deg_sym, const_Eb=True)
    s0_zpe, s1_zpe = w_vac_state(0.0, mu600, 600.0, Eb0=Eb_W_zpe), w_vac_state(5.0, mu600, 600.0, Eb0=Eb_W_zpe)
    s1_zpe_c = w_vac_state(5.0, mu600, 600.0, Eb0=Eb_W_zpe, const_Eb=True)
    s0_18, s1_18 = w_vac_state(0.0, mu600, 600.0, Om_L=Omega_L_W25), w_vac_state(5.0, mu600, 600.0, Om_L=Omega_L_W25)
    s1_18_c = w_vac_state(5.0, mu600, 600.0, Om_L=Omega_L_W25, const_Eb=True)
    ov_sym = (s1_sym_c["mean_n"] - s0_sym["mean_n"]) / (s1_sym["mean_n"] - s0_sym["mean_n"])
    ov_zpe = (s1_zpe_c["mean_n"] - s0_zpe["mean_n"]) / (s1_zpe["mean_n"] - s0_zpe["mean_n"])
    ov_18 = (s1_18_c["mean_n"] - s0_18["mean_n"]) / (s1_18["mean_n"] - s0_18["mean_n"])
    print("  Sensitivity at T=600K (0->5 GPa, overestimation factor of const-Eb):")
    print(f"    Base (W5=3, static, 0.15Om0): 3.03x | W5=6: {ov_sym:.2f}x | ZPE: {ov_zpe:.2f}x | Om_L=0.18Om0: {ov_18:.2f}x")

    # Closed-system W monovacancy detrapping & effective diffusivity
    print("  Closed-system (fixed C_tot) W monovacancy detrapping (rho_v=1e-4):")
    rho_v = 1.0e-4
    for T, C_tot in [(300.0, 5.1e-4), (300.0, 5.5e-4), (600.0, 5.5e-4)]:
        def solve_closed(sh, const_Eb=False):
            f = lambda mu: w_vac_state(sh, mu, T, const_Eb=const_Eb)["x_L"] + rho_v * w_vac_state(sh, mu, T, const_Eb=const_Eb)["mean_n"] - C_tot
            mu = optimize.brentq(f, -2.5, 0.5, xtol=1e-14)
            return w_vac_state(sh, mu, T, const_Eb=const_Eb)
        c0 = solve_closed(0.0)
        c5 = solve_closed(5.0)
        c10 = solve_closed(10.0)
        c5_const = solve_closed(5.0, const_Eb=True)
        assert abs(c5_const["x_L"] - c0["x_L"]) < 1e-12
        assert abs(c5_const["mean_n"] - c0["mean_n"]) < 1e-12
        Dtil0 = 1.0 / (1.0 + rho_v * c0["var_n"] / c0["x_L"])
        Dtil5 = 1.0 / (1.0 + rho_v * c5["var_n"] / c5["x_L"])
        Dtil10 = 1.0 / (1.0 + rho_v * c10["var_n"] / c10["x_L"])
        print(f"    T={T:.0f}K, C_tot/rho_v={C_tot/rho_v:.1f}: xL(0)={c0['x_L']:.3e} -> 5GPa:{c5['x_L']:.3e} ({c5['x_L']/c0['x_L']:.2f}x) -> 10GPa:{c10['x_L']:.3e} ({c10['x_L']/c0['x_L']:.2f}x) | "
              f"Dtilde/D0: {Dtil0:.3f} -> {Dtil5:.3f} ({Dtil5/Dtil0:.2f}x) -> {Dtil10:.3f} ({Dtil10/Dtil0:.2f}x)")

    # =========================================================================
    # PART 3: BCC alpha-Fe ANISOTROPIC LOADING PATHS, SNOEK & DIAELASTIC SHIFT
    # Sources: Lucas et al. 2026 (2606.26782), Clouet et al. 2018 (1802.04062)
    # =========================================================================
    print("\n[PART 3] BCC alpha-Fe Anisotropic Loading Paths, Snoek Lifting & Diaelasticity")
    a0_Fe = 2.83  # A (2606.26782 Tab 1)
    Omega0_Fe = a0_Fe**3 / 2.0
    b_Fe = a0_Fe * math.sqrt(3.0) / 2.0
    B_Fe_GPa = (C11_Fe_GPa + 2.0 * C12_Fe_GPa) / 3.0
    B_Fe = B_Fe_GPa * GPA_TO_EV_A3
    Om1, Om2 = Om_variants["z"][0], Om_variants["z"][2]
    Om_iso_Fe = 2.0 * Om1 + Om2
    dOm_tet = Om1 - Om2
    print(f"  Fe (2606.26782): Om1={Om1:.4f}, Om2={Om2:.4f}, Om_iso={Om_iso_Fe:.4f} A^3 ({Om_iso_Fe/Omega0_Fe:.3f} Om0), dOm={dOm_tet:.4f} A^3")

    def loading_stress(path, mag_GPa):
        s = mag_GPa * GPA_TO_EV_A3
        if path == "Hydrostatic":        return np.array([s, s, s, 0, 0, 0])
        if path == "Uniaxial [100]":     return np.array([s, 0, 0, 0, 0, 0])
        if path == "Uniaxial [110]":     return np.array([s / 2, s / 2, 0, 0, 0, s / 2])
        if path == "Uniaxial [111]":     return np.array([s / 3, s / 3, s / 3, s / 3, s / 3, s / 3])
        if path == "Pure shear (110)":   return np.array([s, -s, 0, 0, 0, 0])
        if path == "Pure shear (100)":   return np.array([0, 0, 0, 0, 0, s])
        if path == "Crack-tip [100]":    return np.array([3.0 / 3.25 * s, 4.5 / 3.25 * s, 2.25 / 3.25 * s, 0, 0, 0])
        raise ValueError(path)

    def bulk_H_fe(sig_v, T):
        beta = 1.0 / (KB_EV_K * T)
        sh = np.sum(sig_v[:3]) / 3.0
        dG_iso = -sh * Om_iso_Fe
        dG_dia = -0.5 * sig_v @ A_voigt @ sig_v
        u_dev = np.array([-sig_v @ Om_variants[k] for k in ("x", "y", "z")]) - dG_iso
        u_min = np.min(u_dev)
        dG_snoek = u_min - (1.0 / beta) * math.log(np.mean(np.exp(-beta * (u_dev - u_min))))
        assert dG_snoek <= 1e-15, f"Jensen inequality violated: {dG_snoek}"
        w = np.exp(-beta * (u_dev - u_min))
        p_nu = w / np.sum(w)
        return dict(dG_iso=dG_iso, dG_snoek=dG_snoek, dG_dia=dG_dia, dG_eff=dG_iso + dG_snoek + dG_dia,
                    split=float(np.max(u_dev) - np.min(u_dev)), p_nu=p_nu)

    paths = ["Hydrostatic", "Uniaxial [100]", "Uniaxial [110]", "Uniaxial [111]",
             "Pure shear (110)", "Pure shear (100)", "Crack-tip [100]"]
    print("  7 Loading paths at T=300K, magnitude=5.0 GPa (energies in meV):")
    res_5 = {}
    for p in paths:
        sv = loading_stress(p, 5.0)
        r = bulk_H_fe(sv, 300.0)
        res_5[p] = r
        sh_GPa = (np.sum(sv[:3]) / 3.0) / GPA_TO_EV_A3
        px, py, pz = r["p_nu"]
        print(f"    {p:<18}: s_h={sh_GPa:4.2f} GPa | dG_iso={r['dG_iso']*1e3:+8.3f}, dG_Snoek={r['dG_snoek']*1e3:+7.3f}, "
              f"dG_dia={r['dG_dia']*1e3:+7.3f}, dG_eff={r['dG_eff']*1e3:+8.3f} | split={r['split']*1e3:5.2f} | p=({px:.2f},{py:.2f},{pz:.2f})")

    diff_111_100 = (res_5["Uniaxial [111]"]["dG_eff"] - res_5["Uniaxial [100]"]["dG_eff"]) * 1e3
    print(f"  Anisotropic [111]-[100] shift at equal s_h=1.67 GPa (5 GPa uniaxial): +{diff_111_100:.3f} meV")
    assert abs(diff_111_100 - 4.176) < 0.01

    # Sensitivity check with DFT Fe elastic constants from 2606.26782 Tab 1 (C11=299, C12=153, C44=103 GPa)
    C_dft_t4 = build_cubic_tensor4(*(np.array([299.0, 153.0, 103.0]) * GPA_TO_EV_A3))
    C_dft = tensor4_to_voigt(C_dft_t4)
    S_dft = np.linalg.inv(C_dft)
    A_dft = S_dft @ alpha_voigt @ S_dft
    Om_dft_z = S_dft @ P_variants["z"]
    dG_shear100_dft = -0.5 * loading_stress("Pure shear (100)", 5.0) @ A_dft @ loading_stress("Pure shear (100)", 5.0)
    print(f"  DFT elastic-constant sensitivity (299/153/103 GPa): Om_iso={2*Om_dft_z[0]+Om_dft_z[2]:.4f} A^3, pure-shear(100)@5GPa={dG_shear100_dft*1e3:+.3f} meV")

    # Pure shear (110)[1-10] small-stress temperature crossover T_x = (p1-p2)^2 / [3 kB (a12 - a11)]
    Tx_shear = (p1 - p2) ** 2 / (3.0 * KB_EV_K * (a12 - a11))
    sv_small = loading_stress("Pure shear (110)", 0.1)
    r_below = bulk_H_fe(sv_small, Tx_shear - 5.0)
    r_above = bulk_H_fe(sv_small, Tx_shear + 5.0)
    assert r_below["dG_eff"] < 0.0 and r_above["dG_eff"] > 0.0
    print(f"  Pure-shear (110)[1-10] Snoek/diaelastic crossover T_x = {Tx_shear:.2f} K "
          f"(net@Tx-5K={r_below['dG_eff']*1e6:+.3f} ueV, net@Tx+5K={r_above['dG_eff']*1e6:+.3f} ueV)")
    assert abs(Tx_shear - 352.33) < 0.05

    # Cubic uniaxial-strain hydrostatic-to-normal stress ratio for Sigma5(310) and Sigma3(112) GBs (2403.04741)
    H_aniso = C11_Fe_GPa - C12_Fe_GPa - 2.0 * C44_Fe_GPa  # -43 GPa
    n_s5 = np.array([3.0, 1.0, 0.0]) / math.sqrt(10.0)
    n_s3 = np.array([1.0, 1.0, 2.0]) / math.sqrt(6.0)
    def M_long(n):
        return C11_Fe_GPa - 2.0 * H_aniso * (n[0]**2 * n[1]**2 + n[1]**2 * n[2]**2 + n[2]**2 * n[0]**2)
    ratio_s5 = B_Fe_GPa / M_long(n_s5)
    ratio_s3 = B_Fe_GPa / M_long(n_s3)
    # Cross-check against direct 4th-rank tensor contraction eps = n outer n
    for lbl, nvec, rat in [("Sigma5(310)", n_s5, ratio_s5), ("Sigma3(112)", n_s3, ratio_s3)]:
        eps_u = np.outer(nvec, nvec)
        sig_u = np.einsum("ijkl,kl->ij", C_t4, eps_u)
        sh_u = np.trace(sig_u) / 3.0
        snn_u = float(nvec @ sig_u @ nvec)
        assert abs(sh_u / snn_u - rat) < 1e-14, f"Uniaxial strain ratio mismatch for {lbl}"
    print(f"  Uniaxial-strain s_h/s_nn in cubic Fe: Sigma5(310)={ratio_s5:.4f}, Sigma3(112)={ratio_s3:.4f} (iso nu=0.3: {(1+0.3)/(3*(1-0.3)):.4f})")
    assert abs(ratio_s5 - 0.6475) < 1e-3 and abs(ratio_s3 - 0.6194) < 1e-3

    # =========================================================================
    # PART 4: BCC alpha-Fe DISLOCATION TRAPS IN THE <111> DISLOCATION FRAME
    # Addressing Reviewer Point 1: full 4th-rank rotated C' and alpha' tensors,
    # exact analytical <111> shear coupling kappa_<111>, rotation invariance,
    # and full cubic-anisotropic Stroh validation for [111] screw & edge.
    # Sources: Lucas et al. 2026 (2606.26782 Tabs 1-3), Clouet et al. 2018 (1802.04062)
    # =========================================================================
    print("\n[PART 4] BCC alpha-Fe Dislocations: Rotated <111> Frame, Stroh Anisotropy & EC<->HC")

    # 4A. Rotated <111> screw-dislocation tensors (e1=[1,-1,0]/sqrt2, e2=[1,1,-2]/sqrt6, e3=[1,1,1]/sqrt3)
    C44_p_GPa = C_111_v[3, 3] / GPA_TO_EV_A3
    C14_p_GPa = C_111_v[0, 3] / GPA_TO_EV_A3
    C66_p_GPa = C_111_v[5, 5] / GPA_TO_EV_A3
    a44_p = alpha_111_v[3, 3]
    a14_p = alpha_111_v[0, 3]
    a66_p = alpha_111_v[5, 5]
    S44_p_GPa = S_111_v[3, 3] * GPA_TO_EV_A3
    S14_p_GPa = S_111_v[0, 3] * GPA_TO_EV_A3
    S56_p_GPa = S_111_v[4, 5] * GPA_TO_EV_A3

    # Verify closed-form trigonal projections of cubic tensors in <111> frame
    assert abs(C44_p_GPa - (C11_Fe_GPa - C12_Fe_GPa + C44_Fe_GPa) / 3.0) < 1e-12
    assert abs(C14_p_GPa - math.sqrt(2.0) / 6.0 * (C11_Fe_GPa - C12_Fe_GPa - 2.0 * C44_Fe_GPa)) < 1e-12
    assert abs(a44_p - (a11 - a12 + a44) / 3.0) < 1e-12
    assert abs(a14_p - math.sqrt(2.0) / 6.0 * (a11 - a12 - 2.0 * a44)) < 1e-12

    print("  Rotated <111> frame trigonal tensor components (NNIP C_ij = 296/147/96 GPa):")
    print(f"    C'_44 = C'_55 = {C44_p_GPa:.4f} GPa, C'_14 = -C'_24 = C'_56 = {C14_p_GPa:+.4f} GPa, C'_66 = {C66_p_GPa:.4f} GPa")
    print(f"    a'_44 = a'_55 = {a44_p:+.4f} eV,  a'_14 = -a'_24 = a'_56 = {a14_p:+.4f} eV,  a'_66 = {a66_p:+.4f} eV")
    print(f"    S'_44 = {S44_p_GPa:.6f} GPa^-1, S'_14 = {S14_p_GPa:+.6f} GPa^-1, S'_56 = {S56_p_GPa:+.6f} GPa^-1")

    # Exact <111> screw shear coupling coefficient kappa_<111> (eV/GPa):
    # kappa_<111> = a'_44 S'_44 + 2 a'_14 S'_14 = a'_55 S'_55 + a'_56 S'_65 = (2/3)*(a11-a12)/(C11-C12) + (1/3)*(a44/C44)
    kappa_44_14 = (a44_p * S_111_v[3, 3] + 2.0 * a14_p * S_111_v[0, 3]) * GPA_TO_EV_A3
    kappa_55_56 = (alpha_111_v[4, 4] * S_111_v[4, 4] + alpha_111_v[4, 5] * S_111_v[5, 4]) * GPA_TO_EV_A3
    kappa_closed = (2.0 / 3.0) * (a11 - a12) / (C11_Fe_GPa - C12_Fe_GPa) + (1.0 / 3.0) * (a44 / C44_Fe_GPa)
    kappa_diag_only = a44_p / C44_p_GPa  # incomplete diagonal-only approximation omitting 2*a'_14*S'_14
    kappa_cube_err = a44 / C44_Fe_GPa    # erroneous cube-axis constant from previous submission
    assert abs(kappa_44_14 - kappa_closed) < 1e-14
    assert abs(kappa_55_56 - kappa_closed) < 1e-14
    print(f"  Exact <111> coupling kappa_<111> = {kappa_closed:+.6f} eV/GPa "
          f"(2/3 E_g: {(2/3)*(a11-a12)/(C11_Fe_GPa-C12_Fe_GPa):+.6f} + 1/3 T_2g: {(1/3)*a44/C44_Fe_GPa:+.6f})")
    print(f"    Comparison: incomplete diag-only a'_44/C'_44 = {kappa_diag_only:+.6f} eV/GPa (+{(kappa_diag_only/kappa_closed - 1)*100:.2f}%); "
          f"erroneous cube-axis a_44/C_44 = {kappa_cube_err:+.6f} eV/GPa ({kappa_cube_err/kappa_closed:.2f}x)")

    # Verify coordinate-frame invariance to < 1e-14 eV across <111> frame, crystal frame,
    # arbitrary azimuthal rotation around [111], and reflection e2 -> -e2 (Lucas et al. Sec. II)
    gam_2b = 1.0 / (4.0 * math.pi)
    tau_1 = 1.0 * GPA_TO_EV_A3
    max_rot_diff = 0.0
    for deg_th in [0.0, 23.0, 45.0, 60.0, 90.0, 137.0]:
        for deg_phi in [0.0, 30.0, 90.0]:
            th = math.radians(deg_th)
            phi = math.radians(deg_phi)
            ed_111 = np.array([0.0, 0.0, 0.0, gam_2b * math.cos(th), -gam_2b * math.sin(th), 0.0])
            sg_111 = np.array([0.0, 0.0, 0.0, tau_1 * math.cos(phi), -tau_1 * math.sin(phi), 0.0])
            val_111 = float(ed_111 @ alpha_111_v @ S_111_v @ sg_111)
            val_closed = gam_2b * 1.0 * kappa_closed * math.cos(th - phi)
            # Rotate back to cubic crystal frame and contract with cube-axis tensors
            ed_cryst = mat_to_voigt_strain(Q_111.T @ voigt_strain_to_mat(ed_111) @ Q_111)
            sg_cryst = mat_to_voigt_stress(Q_111.T @ voigt_stress_to_mat(sg_111) @ Q_111)
            val_cryst = float(ed_cryst @ alpha_voigt @ S_voigt @ sg_cryst)
            # Rotate frame by arbitrary angle psi = 37 deg about [111]
            psi = math.radians(37.0)
            Rz = np.array([[math.cos(psi), math.sin(psi), 0.0],
                           [-math.sin(psi), math.cos(psi), 0.0],
                           [0.0, 0.0, 1.0]])
            Q_psi = Rz @ Q_111
            C_psi_v = tensor4_to_voigt(rotate_tensor4(C_t4, Q_psi))
            a_psi_v = tensor4_to_voigt(rotate_tensor4(alpha_t4, Q_psi))
            ed_psi = mat_to_voigt_strain(Q_psi @ voigt_strain_to_mat(ed_cryst) @ Q_psi.T)
            sg_psi = mat_to_voigt_stress(Q_psi @ voigt_stress_to_mat(sg_cryst) @ Q_psi.T)
            val_psi = float(ed_psi @ a_psi_v @ np.linalg.inv(C_psi_v) @ sg_psi)
            # Also check reflection e2 -> -e2 (Lucas et al. Sec. II cell axes x=[1-10], y=[-1-12], z=[111])
            Q_refl = np.diag([1.0, -1.0, 1.0]) @ Q_111
            C_refl_v = tensor4_to_voigt(rotate_tensor4(C_t4, Q_refl))
            a_refl_v = tensor4_to_voigt(rotate_tensor4(alpha_t4, Q_refl))
            ed_refl = mat_to_voigt_strain(Q_refl @ voigt_strain_to_mat(ed_cryst) @ Q_refl.T)
            sg_refl = mat_to_voigt_stress(Q_refl @ voigt_stress_to_mat(sg_cryst) @ Q_refl.T)
            val_refl = float(ed_refl @ a_refl_v @ np.linalg.inv(C_refl_v) @ sg_refl)
            max_rot_diff = max(max_rot_diff, abs(val_111 - val_cryst), abs(val_111 - val_closed),
                               abs(val_111 - val_psi), abs(val_111 - val_refl))
    print(f"  Screw <111> vs crystal vs rotated-basis invariance max residual = {max_rot_diff:.3e} eV")
    assert max_rot_diff < 1e-14

    print("  Screw [111] Volterra shear coupling (full rotated <111> tensors):")
    for r_b in [1.5, 2.0, 3.0]:
        gam = 1.0 / (2.0 * math.pi * r_b)
        amp_05 = abs(gam * 0.5 * kappa_closed) * 1e3
        amp_10 = abs(gam * 1.0 * kappa_closed) * 1e3
        print(f"    r={r_b:.1f}b (gam={gam:.5f}): +/-{amp_05:.3f} meV (@0.5 GPa), +/-{amp_10:.3f} meV (@1.0 GPa)")
    amp_2b_1GPa = abs(gam_2b * 1.0 * kappa_closed) * 1e3
    amp_2b_diag_only = abs(gam_2b * 1.0 * kappa_diag_only) * 1e3
    amp_2b_cube_old = abs(gam_2b * 1.0 * kappa_cube_err) * 1e3
    assert abs(amp_2b_1GPa - 3.2317) < 1e-3
    assert abs(amp_2b_diag_only - 3.6086) < 1e-3
    assert abs(amp_2b_cube_old - 7.5267) < 1e-3

    # DFT elastic-constant sensitivity for <111> screw coupling (299/153/103 GPa)
    kappa_dft = (2.0 / 3.0) * (a11 - a12) / (299.0 - 153.0) + (1.0 / 3.0) * (a44 / 103.0)
    amp_2b_dft = abs(gam_2b * 1.0 * kappa_dft) * 1e3
    print(f"    DFT C_ij (299/153/103 GPa) at r=2b, 1.0 GPa: kappa_<111> = {kappa_dft:+.6f} eV/GPa, amplitude = +/-{amp_2b_dft:.3f} meV")
    assert abs(amp_2b_dft - 3.0760) < 1e-3

    # 4B. Full cubic-anisotropic Stroh solution for [111] screw dislocation
    _, _, strain_screw_stroh = solve_stroh_dislocation(C_111_t4, np.array([0.0, 0.0, 1.0]))
    thetas_sc = np.linspace(0.0, 2.0 * math.pi, 3600, endpoint=False)
    strains_2b = np.array([strain_screw_stroh(2.0 * math.cos(th), 2.0 * math.sin(th)) for th in thetas_sc])
    tr_2b = strains_2b[:, 0] + strains_2b[:, 1] + strains_2b[:, 2]
    max_dil_screw = float(np.max(np.abs(tr_2b)))
    sig_yz_1 = np.array([0.0, 0.0, 0.0, tau_1, 0.0, 0.0])  # resolved shear on (11-2)
    sig_xz_1 = np.array([0.0, 0.0, 0.0, 0.0, tau_1, 0.0])  # resolved shear on (1-10)
    sig_hyd_3 = np.array([3.0 * tau_1, 3.0 * tau_1, 3.0 * tau_1, 0.0, 0.0, 0.0])
    amp_stroh_112 = float(np.max(np.abs(strains_2b @ alpha_111_v @ S_111_v @ sig_yz_1))) * 1e3
    amp_stroh_110 = float(np.max(np.abs(strains_2b @ alpha_111_v @ S_111_v @ sig_xz_1))) * 1e3
    amp_stroh_hyd3 = float(np.max(np.abs(strains_2b @ alpha_111_v @ S_111_v @ sig_hyd_3))) * 1e3
    print("  Stroh cubic-anisotropic [111] screw validation (r=2b; div sig=0, Burgers & force verified):")
    print(f"    3-fold hydrostatic dilatation max |eps_kk| = {max_dil_screw:.5f}")
    print(f"    tau_yz=1 GPa on (11-2): +/-{amp_stroh_112:.3f} meV ({(amp_stroh_112/amp_2b_1GPa - 1)*100:+.1f}% vs Volterra shear)")
    print(f"    tau_xz=1 GPa on (1-10): +/-{amp_stroh_110:.3f} meV ({(amp_stroh_110/amp_2b_1GPa - 1)*100:+.1f}% vs Volterra shear)")
    print(f"    Hydrostatic s_h=3 GPa:  +/-{amp_stroh_hyd3:.3f} meV (nonzero only in anisotropic elasticity)")
    assert abs(amp_stroh_112 - 3.1186) < 1e-3
    assert abs(amp_stroh_110 - 2.9001) < 1e-3
    assert abs(amp_stroh_hyd3 - 0.3421) < 1e-3

    # 4C. Edge dislocation 1/2[111](-110): isotropic Volterra + Stroh cubic-anisotropic check
    nu_Fe = 0.30
    alpha_h = a11 + 2.0 * a12  # +26.62 eV
    p_iso_Fe = (2.0 * p1 + p2) / 3.0
    print("  Edge dislocation Cottrell hydrostatic coupling (s_h = 3.0 GPa, isotropic Volterra nu=0.30):")
    for r_b in [1.5, 2.0, 3.0, 5.0]:
        r = r_b * b_Fe
        eps_kk = b_Fe * (1.0 - 2.0 * nu_Fe) / (2.0 * math.pi * (1.0 - nu_Fe) * r)
        eps_d_v = np.array([eps_kk / 3.0, eps_kk / 3.0, eps_kk / 3.0, 0.0, 0.0, 0.0])
        sig_3 = loading_stress("Hydrostatic", 3.0)
        Eb0 = P_variants["z"] @ eps_d_v + 0.5 * eps_d_v @ alpha_voigt @ eps_d_v
        dEb_cross = eps_d_v @ alpha_voigt @ S_voigt @ sig_3
        dEb_closed = eps_kk * alpha_h * (3.0 * GPA_TO_EV_A3) / (3.0 * B_Fe)
        assert abs(dEb_cross - dEb_closed) < 1e-15
        print(f"    r={r_b:.1f}b (eps_kk={eps_kk:.4f}): Eb_Cott(0)={Eb0*1e3:.2f} meV, cross@3GPa={dEb_cross*1e3:+.3f} meV ({100*dEb_cross/Eb0:+.2f}%)")

    # Full cubic-anisotropic Stroh check for 1/2[111](-110) edge dislocation at r=2b (tensile side theta=-pi/2)
    e1_edge = np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0)
    e2_edge = np.array([-1.0, 1.0, 0.0]) / math.sqrt(2.0)
    e3_edge = np.cross(e1_edge, e2_edge)
    Q_edge = np.vstack([e1_edge, e2_edge, e3_edge])
    assert abs(np.linalg.det(Q_edge) - 1.0) < 1e-15
    C_edge_t4 = rotate_tensor4(C_t4, Q_edge)
    alpha_edge_v = tensor4_to_voigt(rotate_tensor4(alpha_t4, Q_edge))
    _, S_edge_v, strain_edge_stroh = solve_stroh_dislocation(C_edge_t4, np.array([1.0, 0.0, 0.0]))
    ev_edge_2b = strain_edge_stroh(0.0, -2.0)
    eps_kk_edge_stroh = float(ev_edge_2b[0] + ev_edge_2b[1] + ev_edge_2b[2])
    dEb_edge_stroh = float(ev_edge_2b @ alpha_edge_v @ S_edge_v @ sig_hyd_3) * 1e3
    Eb0_edge_stroh = float(p_iso_Fe * eps_kk_edge_stroh + 0.5 * ev_edge_2b @ alpha_edge_v @ ev_edge_2b) * 1e3
    # Effective eta_d of Cottrell edge site at r=2b, 3 GPa (diaelastic shift relative to bulk s_h*Om_L)
    eta_edge_eff = 1.0 + (dEb_edge_stroh * 1e-3) / (3.0 * GPA_TO_EV_A3 * Om_iso_Fe)
    print(f"  Stroh cubic-anisotropic 1/2[111](-110) edge at r=2b (th=-90 deg): eps_kk={eps_kk_edge_stroh:.5f}, "
          f"Eb0={Eb0_edge_stroh:.2f} meV, cross@3GPa={dEb_edge_stroh:+.3f} meV ({100*dEb_edge_stroh/Eb0_edge_stroh:+.2f}%), "
          f"eta_d^eff={eta_edge_eff:.3f} (vs linear Cottrell eta_d=1.000)")
    assert abs(dEb_edge_stroh - 5.984) < 0.01

    # 4D. Screw core steric-excluded (0 or 1 H/b) EC <-> HC transition (2606.26782 Tabs 1-3)
    dE_HC_EC = 0.040  # eV/b (DFT & NNIP, Table 1)
    T_sc = 300.0
    beta_sc = 1.0 / (KB_EV_K * T_sc)
    for label, E_H0, E_E1 in [("Itakura DFT (Tab 2-3)", 0.286, 0.193), ("Zheng/Itakura DFT", 0.300, 0.193)]:
        lam_crit = (1.0 - math.exp(-beta_sc * dE_HC_EC)) / (
            math.exp(beta_sc * (E_H0 - dE_HC_EC)) - 3.0 * math.exp(beta_sc * E_E1)
        )
        x_crit_appm = 6.0 * lam_crit * 1e6
        th_EC_c = (3.0 * lam_crit * math.exp(beta_sc * E_E1)) / (1.0 + 3.0 * lam_crit * math.exp(beta_sc * E_E1))
        th_HC_c = (lam_crit * math.exp(beta_sc * E_H0)) / (1.0 + lam_crit * math.exp(beta_sc * E_H0))
        print(f"  Screw EC<->HC ({label}): x_L^crit(300K) = {x_crit_appm:.1f} appm ({x_crit_appm/55.4:.2f} wt ppm), "
              f"occupancy jump at transition: {th_EC_c:.3f} -> {th_HC_c:.3f} H/b (+{th_HC_c-th_EC_c:.3f} H/b)")
        assert th_HC_c > th_EC_c

    # =========================================================================
    # PART 5: HYPOTHETICAL PARAMETRIC SENSITIVITY IN CONTINUUM HEDE MODEL (AISI 4135 STEEL)
    # Addressing Reviewer Point 2: Direct DFT/experimental eta_gb and eta_d^core are
    # not tabulated for these AISI 4135 traps in arXiv:2108.00856; all eta != 1 cases
    # are therefore explicitly formulated as hypothetical parametric sensitivity sweeps,
    # with consistent treatment of the 35.2 kJ/mol dislocation trap (first held fixed at
    # its Sec. 2 Cottrell baseline eta_d = 1.00, then swept systematically in a 2D grid).
    # Source: Isfandbod & Martinez-Paneda 2021 (arXiv:2108.00856 Table 1, Sec 2.3 & 4)
    # =========================================================================
    print("\n[PART 5] Hypothetical Parametric Sensitivity in Continuum HEDE Model (AISI 4135, 2108.00856)")
    T_hede = 293.0
    RT_J = R_GAS * T_hede
    V_H = 2.0e-6          # m^3/mol (Omega_L = 3.321 A^3/at)
    N_L = 8.46e28         # Fe atoms / m^3
    beta_L = 6.0          # T-sites / Fe atom
    rho_Fe = 7870.0       # kg/m^3
    M_H = 1.008e-3        # kg/mol
    sigma_Y = 1235.0e6    # Pa
    WB_gb = 24700.0       # J/mol (0.2560 eV) — GB trap in 2108.00856 Tab 1
    WB_d = 35200.0        # J/mol (0.3648 eV) — dislocation trap in 2108.00856 Tab 1
    NT_gb = 5.06e25       # sites/m^3
    NT_d = 5.06e25        # sites/m^3
    chi_hede = 0.89       # atomistic HEDE degradation slope (Eq. 29)
    wtppm_to_m3 = 1e-6 * rho_Fe / M_H * N_A

    sigma_H_ct = 4.5e9    # Pa (3.64 * sigma_Y)
    sh_dimless = sigma_H_ct * V_H / RT_J
    C0_ppm = 0.1
    theta_L0 = (C0_ppm * wtppm_to_m3) / (beta_L * N_L)
    print(f"  Crack tip s_H=4.5 GPa ({sigma_H_ct/sigma_Y:.2f} s_Y), T=293K: s_H*V_H/RT = {sh_dimless:.4f} (bulk boost = {math.exp(sh_dimless):.2f}x)")

    # 5A. Open crack-tip hypothetical parametric sensitivity sweep over eta_gb
    print(f"  [5A] Open crack-tip parametric sensitivity (fixed mu_H, C0={C0_ppm} wt ppm; eta_gb=1 is 2108.00856 baseline):")
    hede_open = {}
    for eta in [-0.25, 0.00, 0.25, 0.50, 0.75, 1.00, 1.25]:
        lam_gb_ct = theta_L0 * math.exp((WB_gb + eta * sigma_H_ct * V_H) / RT_J)
        th_ct = lam_gb_ct / (1.0 + lam_gb_ct)
        Gc_rat = 1.0 - chi_hede * th_ct
        KIc_rat = math.sqrt(Gc_rat)
        dEb_meV = (eta - 1.0) * sigma_H_ct * V_H * 1e-3 * KJMOL_TO_EV * 1000.0
        c0_crit_ratio = math.exp((1.0 - eta) * sh_dimless)
        hede_open[eta] = dict(th_ct=th_ct, Gc_rat=Gc_rat, KIc_rat=KIc_rat, dEb_meV=dEb_meV, c0_crit_ratio=c0_crit_ratio)
        print(f"    eta_gb={eta:+5.2f}: dEb={dEb_meV:+7.2f} meV, th_gb={th_ct:.4f}, Gc/Gc0={Gc_rat:.4f} (drop {(1-Gc_rat)*100:5.2f}%), "
              f"KIc/KIc0={KIc_rat:.4f}, C0_crit/C0_crit(1)={c0_crit_ratio:6.2f}x")

    # Verify analytical critical concentration ratio for Gc/Gc0 = 0.50
    th_50 = 0.5 / chi_hede
    C0_crit_1 = (th_50 / (1.0 - th_50)) * math.exp(-(WB_gb + 1.0 * sigma_H_ct * V_H) / RT_J) * (beta_L * N_L / wtppm_to_m3)
    C0_crit_map = {1.00: C0_crit_1}
    for eta_chk in [0.00, 0.25, 0.50, 0.75, 1.25]:
        C0_crit_e = (th_50 / (1.0 - th_50)) * math.exp(-(WB_gb + eta_chk * sigma_H_ct * V_H) / RT_J) * (beta_L * N_L / wtppm_to_m3)
        C0_crit_map[eta_chk] = C0_crit_e
        assert abs(C0_crit_e / C0_crit_1 - hede_open[eta_chk]["c0_crit_ratio"]) < 1e-12
    drop_ratio_050 = (1.0 - hede_open[1.0]["Gc_rat"]) / (1.0 - hede_open[0.50]["Gc_rat"])
    drop_ratio_025 = (1.0 - hede_open[1.0]["Gc_rat"]) / (1.0 - hede_open[0.25]["Gc_rat"])
    print(f"  Sensitivity ratios vs baseline (eta_gb=1, C0_crit={C0_crit_1:.4f} ppm): "
          f"eta_gb=0.50 -> C0_crit={C0_crit_map[0.50]:.3f} ppm ({drop_ratio_050:.2f}x smaller Gc drop); "
          f"eta_gb=0.25 -> C0_crit={C0_crit_map[0.25]:.3f} ppm ({drop_ratio_025:.2f}x smaller Gc drop); "
          f"eta_gb=1.25 -> C0_crit={C0_crit_map[1.25]:.4f} ppm ({(1-hede_open[1.25]['Gc_rat'])/(1-hede_open[1.0]['Gc_rat']):.2f}x larger Gc drop)")
    assert abs(drop_ratio_025 - 8.71) < 0.05

    # 5B & 5C. Closed pre-charged system (fixed C_tot, s_H = 0 -> 4.5 GPa)
    def eq_steel(sh_Pa, u, eta_gb, eta_d):
        lam_L = math.exp(u + sh_Pa * V_H / RT_J)
        lam_gb = math.exp(u + (WB_gb + eta_gb * sh_Pa * V_H) / RT_J)
        lam_d = math.exp(u + (WB_d + eta_d * sh_Pa * V_H) / RT_J)
        return lam_L / (1.0 + lam_L), lam_gb / (1.0 + lam_gb), lam_d / (1.0 + lam_d)

    def solve_closed_steel(C_tot, sh_Pa, eta_gb, eta_d):
        u_sol = optimize.brentq(
            lambda u: beta_L * N_L * eq_steel(sh_Pa, u, eta_gb, eta_d)[0]
                      + NT_gb * eq_steel(sh_Pa, u, eta_gb, eta_d)[1]
                      + NT_d * eq_steel(sh_Pa, u, eta_gb, eta_d)[2] - C_tot,
            -50.0, 20.0, xtol=1e-14
        )
        tl, tgb, td = eq_steel(sh_Pa, u_sol, eta_gb, eta_d)
        Gc = 1.0 - chi_hede * tgb
        CL_ppm = tl * beta_L * N_L / wtppm_to_m3
        return dict(tl=tl, tgb=tgb, td=td, Gc=Gc, CL_ppm=CL_ppm)

    print("  [5B] Closed-system consistent Cottrell-dislocation sweep (eta_d = 1.00 fixed, s_H: 0 -> 4.5 GPa):")
    for C_L0_ppm in [0.1, 0.5]:
        thL0 = (C_L0_ppm * wtppm_to_m3) / (beta_L * N_L)
        u0 = math.log(thL0 / (1.0 - thL0))
        _, thgb0, thd0 = eq_steel(0.0, u0, 1.0, 1.0)
        C_tot = beta_L * N_L * thL0 + NT_gb * thgb0 + NT_d * thd0
        Gc0 = 1.0 - chi_hede * thgb0
        print(f"    Pre-charge C_L(0)={C_L0_ppm} ppm (C_tot={C_tot/wtppm_to_m3:.2f} ppm, th_gb0={thgb0:.4f}, th_d0={thd0:.4f}, Gc/Gc0={Gc0:.4f}):")
        for egb in [0.00, 0.25, 0.50, 0.75, 1.00, 1.25]:
            r = solve_closed_steel(C_tot, sigma_H_ct, egb, 1.00)
            if egb == 1.00:
                assert abs(r["tgb"] - thgb0) < 1e-13 and abs(r["Gc"] - Gc0) < 1e-13
            print(f"      eta_gb={egb:4.2f}, eta_d=1.00: th_gb={r['tgb']:.4f}, th_d={r['td']:.4f}, C_L={r['CL_ppm']:.3f} ppm, "
                  f"Gc/Gc0={r['Gc']:.4f} (d[Gc/Gc0]={r['Gc']-Gc0:+.4f})")

    print("  [5C] Closed-system 2D parametric sensitivity over unmeasured deep-trap/core volume ratio eta_d (C_L(0)=0.5 ppm):")
    thL0_05 = (0.5 * wtppm_to_m3) / (beta_L * N_L)
    u0_05 = math.log(thL0_05 / (1.0 - thL0_05))
    _, thgb0_05, thd0_05 = eq_steel(0.0, u0_05, 1.0, 1.0)
    C_tot_05 = beta_L * N_L * thL0_05 + NT_gb * thgb0_05 + NT_d * thd0_05
    Gc0_05 = 1.0 - chi_hede * thgb0_05
    for ed in [1.00, 0.50, 0.25]:
        print(f"    -- Hypothetical 35.2 kJ/mol trap ratio eta_d = {ed:.2f} --")
        for egb in [0.00, 0.25, 0.50, 1.00, 1.25]:
            r = solve_closed_steel(C_tot_05, sigma_H_ct, egb, ed)
            print(f"      eta_gb={egb:4.2f}: th_gb={r['tgb']:.4f}, th_d={r['td']:.4f}, C_L={r['CL_ppm']:.3f} ppm, "
                  f"Gc/Gc0={r['Gc']:.4f} (d[Gc/Gc0]={r['Gc']-Gc0:+.4f})")

    # Assert key closed-system benchmark numbers at C_L(0) = 0.5 ppm
    r_cott_125 = solve_closed_steel(C_tot_05, sigma_H_ct, 1.25, 1.00)
    r_cott_025 = solve_closed_steel(C_tot_05, sigma_H_ct, 0.25, 1.00)
    r_open_050_125 = solve_closed_steel(C_tot_05, sigma_H_ct, 1.25, 0.50)
    r_open_025_125 = solve_closed_steel(C_tot_05, sigma_H_ct, 1.25, 0.25)
    r_open_025_025 = solve_closed_steel(C_tot_05, sigma_H_ct, 0.25, 0.25)
    assert abs((r_cott_125["Gc"] - Gc0_05) - (-0.0529)) < 1e-3
    assert abs((r_cott_025["Gc"] - Gc0_05) - (+0.0809)) < 1e-3
    assert abs((r_open_050_125["Gc"] - Gc0_05) - (-0.1791)) < 1e-3
    assert abs((r_open_025_125["Gc"] - Gc0_05) - (-0.2595)) < 1e-3
    assert abs(r_open_025_025["CL_ppm"] / 0.5 - 5.544) < 0.01

    # Verify linear-order two-trap crossover stress law sigma_h^* = (W_B1 - W_B2) / [V_H * (eta2 - eta1)]
    print("  Linear-order two-trap crossover stress sigma_h^* for W_B1=35.2 vs W_B2=24.7 kJ/mol:")
    for ed, egb in [(1.00, 1.25), (0.50, 1.25), (0.25, 1.25)]:
        sigma_cross_GPa = (WB_d - WB_gb) / (V_H * (egb - ed)) * 1e-9
        Eb1_x = WB_d + (ed - 1.0) * sigma_cross_GPa * 1e9 * V_H
        Eb2_x = WB_gb + (egb - 1.0) * sigma_cross_GPa * 1e9 * V_H
        assert abs(Eb1_x - Eb2_x) < 1e-10
        print(f"    (eta_d={ed:.2f}, eta_gb={egb:.2f}, d_eta={egb-ed:.2f}): sigma_h^* = {sigma_cross_GPa:5.2f} GPa (Eb1=Eb2={Eb1_x/1e3:.3f} kJ/mol)")

    elapsed = time.perf_counter() - t0
    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.3f} s.")


if __name__ == "__main__":
    main()
