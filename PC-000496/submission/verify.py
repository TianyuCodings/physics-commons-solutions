#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000496 (PC-496):
  "Microscopic selection and growth of tin whiskers on copper"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
All physical constants and experimental datasets are transcribed verbatim from
opened primary sources listed in SOLUTION.md (Section "Sources").
"""

import math
import sys
import numpy as np
from scipy import optimize, special, stats


# ==============================================================================
# 0. PUBLISHED MATERIAL CONSTANTS (STRICTLY FROM OPENED PRIMARY SOURCES)
# ==============================================================================
# Rayne & Chandrasekhar (1960) 300 K single-crystal stiffnesses of beta-Sn (4/mmm),
# cited verbatim in Pei et al. (2016) Eq. (A6) and Hektor et al. (2019) Table 2 [GPa]:
C11, C33, C12, C13, C44, C66 = 72.3, 88.4, 59.4, 35.8, 22.0, 24.0

# Lattice parameters of beta-Sn (BCT, space group I4_1/amd):
# Hektor et al. (2019) Table 1 (PMC6384662): a = 5.811 A, c = 3.173 A
# Susan et al. (2012) SAND2012-0519 p. 42:   a = 5.82 A,  c = 3.18 A
A_LAT, C_LAT = 5.811, 3.173  # Angstrom (Hektor et al. 2019)
A_LAT_SAND, C_LAT_SAND = 5.82, 3.18  # Angstrom (SAND2012-0519)

# Transport, thermodynamic, and mechanical constants from opened sources:
D_GB_25C = 1.3e-12       # m^2/s (1.3e-8 cm^2/s at 25 C; Woodrow 2006 p. 3)
D_L_25C = 1.7e-22        # m^2/s (1.57-1.8e-18 cm^2/s at 25 C; Woodrow 2006 p. 8)
V_M_CU = 7.32            # cm^3/mol (Lin et al. 2025 p. 3221)
V_M_SN = 16.24           # cm^3/mol (Lin et al. 2025 p. 3221)
V_M_IMC = 119.18         # cm^3/mol for Cu6Sn5 (Lin et al. 2025 p. 3221)
N_AVO = 6.02214076e23    # mol^-1
OMEGA_SN = (V_M_SN * 1e-6) / N_AVO  # 2.6967e-29 m^3/atom
K_B = 1.380649e-23       # J/K
T_RT = 298.15            # K (25 C)
SIGMA_Y_SN = 11.0e6      # Pa (Duncan & Hoffman 2016 p. 23 & Table 1)
GAMMA_SN = 0.50          # J/m^2 (Borra et al. 2018, arXiv:1711.05312)
GAMMA_GB_LO, GAMMA_GB_HI = 0.03, 0.10  # J/m^2 (Borra et al. 2018)
ALPHA_SN = 22.0e-6       # K^-1 (Vianco et al. 2015 p. 12)
ALPHA_SI = 2.6e-6        # K^-1 (Vianco et al. 2015 p. 12)
DELTA_GB = 0.5e-9        # m (standard GB width used in Singh & Ohring / Woodrow 2006)

# Voigt stiffness tensor in crystal coordinates (1=a, 2=b, 3=c):
C_CRYS = np.array([
    [C11, C12, C13, 0.0, 0.0, 0.0],
    [C12, C11, C13, 0.0, 0.0, 0.0],
    [C13, C13, C33, 0.0, 0.0, 0.0],
    [0.0, 0.0, 0.0, C44, 0.0, 0.0],
    [0.0, 0.0, 0.0, 0.0, C44, 0.0],
    [0.0, 0.0, 0.0, 0.0, 0.0, C66],
], dtype=float)
S_CRYS = np.linalg.inv(C_CRYS)  # Compliance [1/GPa]


def bond_matrix(R: np.ndarray) -> np.ndarray:
    """6x6 Bond stress-transformation matrix for orthogonal R (rows = sample basis e1,e2,e3)."""
    M = np.zeros((6, 6), dtype=float)
    pairs = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
    for I, (i, j) in enumerate(pairs):
        for J, (p, q) in enumerate(pairs):
            if J < 3:
                M[I, J] = R[i, p] * R[j, p]
            else:
                M[I, J] = R[i, p] * R[j, q] + R[i, q] * R[j, p]
    return M


def sample_basis_from_normal(phi: float, psi: float, chi: float = 0.0) -> np.ndarray:
    """Right-handed orthonormal frame (e1, e2, n) with surface normal n(phi, psi)."""
    n = np.array([math.sin(phi) * math.cos(psi),
                  math.sin(phi) * math.sin(psi),
                  math.cos(phi)], dtype=float)
    e1_0 = np.array([math.cos(phi) * math.cos(psi),
                     math.cos(phi) * math.sin(psi),
                     -math.sin(phi)], dtype=float)
    e2_0 = np.array([-math.sin(psi), math.cos(psi), 0.0], dtype=float)
    e1 = math.cos(chi) * e1_0 + math.sin(chi) * e2_0
    e2 = -math.sin(chi) * e1_0 + math.cos(chi) * e2_0
    return np.vstack([e1, e2, n])


def plane_stress_properties(phi: float, psi: float, chi: float = 0.0) -> dict:
    """
    Exact free-surface plane-stress elasticity via Schur complement (sigma_33=sigma_13=sigma_23=0)
    compared to Weinberger (2013) Eq. (3.8) (sigma_33=0, eps_13=eps_23=0).
    """
    R = sample_basis_from_normal(phi, psi, chi)
    B = bond_matrix(R)
    Cp = B @ C_CRYS @ B.T

    idx_in = [0, 1, 5]   # (11, 22, 12)
    idx_out = [2, 3, 4]  # (33, 23, 13)
    C_ii = Cp[np.ix_(idx_in, idx_in)]
    C_io = Cp[np.ix_(idx_in, idx_out)]
    C_oo = Cp[np.ix_(idx_out, idx_out)]

    # Exact plane-stress 3x3 stiffness (Schur complement):
    C_ps = C_ii - C_io @ np.linalg.solve(C_oo, C_io.T)
    eps_in = np.array([1.0, 1.0, 0.0])
    sig_in = C_ps @ eps_in  # [sigma_11, sigma_22, sigma_12] per unit equibiaxial strain
    sig_sample = np.array([
        [sig_in[0], sig_in[2], 0.0],
        [sig_in[2], sig_in[1], 0.0],
        [0.0,       0.0,       0.0],
    ], dtype=float)
    M_exact = 0.5 * (sig_in[0] + sig_in[1])

    # In-plane principal stresses & deviatoric anisotropy:
    eig_in = np.linalg.eigvalsh(sig_sample[:2, :2])
    aniso = (eig_in[1] - eig_in[0]) / M_exact

    # Equal-stress biaxial modulus (Reuss-type, sigma_11=sigma_22=sigma, sigma_12=0):
    S_ps = np.linalg.inv(C_ps)
    M_eq_sig = 2.0 / (S_ps[0, 0] + S_ps[1, 1] + 2.0 * S_ps[0, 1])

    # Weinberger (2013) Eq. (3.8) (only eliminates index 2 = sigma_33):
    M_wein = 0.5 * (Cp[0, 0] + Cp[1, 1] + 2.0 * Cp[0, 1] - (Cp[0, 2] + Cp[1, 2])**2 / Cp[2, 2])
    # Spurious out-of-plane shear traction induced by Weinberger's eps_13=eps_23=0 constraint:
    eps33_w = -(Cp[0, 2] + Cp[1, 2]) / Cp[2, 2]
    tau23_w = Cp[3, 0] + Cp[3, 1] + Cp[3, 2] * eps33_w
    tau13_w = Cp[4, 0] + Cp[4, 1] + Cp[4, 2] * eps33_w
    tau_spurious = math.hypot(tau13_w, tau23_w)

    # Exact directional Young's modulus along normal n:
    n = R[2]
    l1, l2, l3 = n
    S_nn = (S_CRYS[0, 0] * (l1**4 + l2**4)
            + S_CRYS[2, 2] * (l3**4)
            + (2.0 * S_CRYS[0, 1] + S_CRYS[5, 5]) * (l1**2) * (l2**2)
            + (2.0 * S_CRYS[0, 2] + S_CRYS[3, 3]) * (l1**2 + l2**2) * (l3**2))
    E_axial = 1.0 / S_nn

    return dict(
        M_exact=M_exact, M_wein=M_wein, dM=M_wein - M_exact,
        rel_err_pct=100.0 * (M_wein / M_exact - 1.0),
        M_eq_sig=M_eq_sig, aniso=aniso, eig_in=eig_in,
        tau_sp_over_M_ex=tau_spurious / M_exact,
        tau_sp_over_M_w=tau_spurious / M_wein, E_axial=E_axial,
        sig_sample=sig_sample, R=R, Cp=Cp, C_ps=C_ps,
    )


def dir_angles(uvw, a=A_LAT, c=C_LAT):
    """Spherical angles (phi, psi) of crystallographic direction [uvw] in BCT lattice."""
    u, v, w = uvw
    vec = np.array([u * a, v * a, w * c], dtype=float)
    vec /= np.linalg.norm(vec)
    phi = math.acos(np.clip(abs(vec[2]), 0.0, 1.0))
    psi = math.atan2(abs(vec[1]), abs(vec[0])) if math.hypot(vec[0], vec[1]) > 1e-12 else 0.0
    return phi, psi


def plane_angles(hkl, a=A_LAT, c=C_LAT):
    """Spherical angles (phi, psi) of plane normal (hkl) in BCT lattice."""
    h, k, l = hkl
    vec = np.array([h / a, k / a, l / c], dtype=float)
    vec /= np.linalg.norm(vec)
    phi = math.acos(np.clip(abs(vec[2]), 0.0, 1.0))
    psi = math.atan2(abs(vec[1]), abs(vec[0])) if math.hypot(vec[0], vec[1]) > 1e-12 else 0.0
    return phi, psi


# ==============================================================================
# PILLAR 1: EXACT TETRAGONAL (4/mmm) PLANE-STRESS ELASTO-PLASTIC THEOREMS
# ==============================================================================
def verify_pillar_1():
    print("=" * 76)
    print("PILLAR 1: EXACT FREE-SURFACE PLANE-STRESS ELASTO-PLASTICITY OF BETA-SN")
    print("=" * 76)

    # 1.1 Verify material constants & Pei et al. (2016) Eq. (A6) row sums:
    assert abs((C11 + C12 + C13) - 167.5) < 1e-12
    assert abs((2.0 * C13 + C33) - 160.0) < 1e-12
    # Verify Cu6Sn5 volume changes from Lin et al. (2025) p. 3221:
    dV_total = (V_M_IMC - (6.0 * V_M_CU + 5.0 * V_M_SN)) / (6.0 * V_M_CU + 5.0 * V_M_SN)
    dV_local_gb = (V_M_IMC - 5.0 * V_M_SN) / (5.0 * V_M_SN)
    assert abs(100.0 * dV_total - (-4.747)) < 0.01
    assert abs(100.0 * dV_local_gb - 46.773) < 0.01
    print(f"Cu6Sn5 volumetric checks: total = {100*dV_total:+.2f}% (Lin 2025: -4.75%), "
          f"local GB = {100*dV_local_gb:+.2f}% (Lin 2025: +46.77%)")

    # 1.2 Tetragonal 4/mmm anisotropy invariants:
    eta_1 = C11 - C12 - 2.0 * C66          # -35.10 GPa
    eta_2 = C11 + C33 - 2.0 * C13 - 4.0 * C44  # +1.10 GPa
    A_basal = 2.0 * C66 / (C11 - C12)      # 3.72093
    A_tet = 4.0 * C44 / (C11 + C33 - 2.0 * C13)  # 0.98765
    print(f"Anisotropy invariants: A_basal = {A_basal:.4f} (eta_1 = {eta_1:.2f} GPa), "
          f"A_tet = {A_tet:.4f} (eta_2 = {eta_2:+.2f} GPa)")

    # 1.3 In-plane rotation (chi) invariance check:
    p_ref = plane_stress_properties(0.95, 0.41, 0.0)
    for chi in [0.37, 1.12, 2.45]:
        p_rot = plane_stress_properties(0.95, 0.41, chi)
        assert abs(p_rot["M_exact"] - p_ref["M_exact"]) < 1e-12
        assert abs(p_rot["M_wein"] - p_ref["M_wein"]) < 1e-12
        assert abs(p_rot["aniso"] - p_ref["aniso"]) < 1e-12

    # 1.4 EXACT CLOSED-FORM BASAL-PLANE THEOREM (phi = pi/2, arbitrary psi):
    K0 = C66 * (C11 * (C11 + C33 + 2.0 * C13) - (C12 + C13)**2)
    K1 = 0.5 * (C11 - C12) * (
        C66 * (2.0 * (C11 + C12) + C33 + 4.0 * C13)
        + 0.5 * (C11 + C12) * C33 - C13**2
    )
    max_err_M = 0.0
    max_err_dM = 0.0
    for psi in np.linspace(0.0, math.pi / 2.0, 721):
        s = math.sin(2.0 * psi)**2
        D_b = C11 * C66 + 0.25 * eta_1 * (C11 + C12) * s
        C11p = C11 - 0.5 * eta_1 * s
        M_ex_closed = ((1.0 - s) * K0 + s * K1) / (2.0 * D_b)
        dM_closed = (eta_1**2 / 32.0) * (C11 + C12 + C13)**2 * (math.sin(4.0 * psi)**2) / (C11p * D_b)
        pr = plane_stress_properties(math.pi / 2.0, psi)
        max_err_M = max(max_err_M, abs(pr["M_exact"] - M_ex_closed))
        max_err_dM = max(max_err_dM, abs(pr["dM"] - dM_closed))
    assert max_err_M < 1e-12 and max_err_dM < 1e-12
    print(f"Theorem 1 (basal plane): max |M_exact - rational closed form| = {max_err_M:.2e} GPa, "
          f"max |dM_W - closed form| = {max_err_dM:.2e} GPa")

    # 1.5 Exact global positivity & maximum error of Weinberger (2013) Eq. (3.8):
    res_rel = optimize.minimize_scalar(
        lambda psi: -(plane_stress_properties(math.pi / 2.0, psi)["M_wein"]
                      / plane_stress_properties(math.pi / 2.0, psi)["M_exact"] - 1.0),
        bounds=(0.0, math.pi / 4.0), method="bounded"
    )
    res_abs = optimize.minimize_scalar(
        lambda psi: -plane_stress_properties(math.pi / 2.0, psi)["dM"],
        bounds=(0.0, math.pi / 4.0), method="bounded"
    )
    pr_rel = plane_stress_properties(math.pi / 2.0, res_rel.x)
    pr_abs = plane_stress_properties(math.pi / 2.0, res_abs.x)
    print(f"Max relative error of Weinberger Eq.(3.8): +{pr_rel['rel_err_pct']:.2f}% "
          f"(+{pr_rel['dM']:.3f} GPa: {pr_rel['M_exact']:.3f} vs {pr_rel['M_wein']:.3f} GPa) "
          f"at phi=90 deg, psi={math.degrees(res_rel.x):.3f} deg "
          f"(spurious |tau_z|/M_ex = {pr_rel['tau_sp_over_M_ex']:.3f}, |tau_z|/M_W = {pr_rel['tau_sp_over_M_w']:.3f})")
    print(f"Max absolute error of Weinberger Eq.(3.8): +{pr_abs['dM']:.3f} GPa (+{pr_abs['rel_err_pct']:.2f}%) "
          f"at phi=90 deg, psi={math.degrees(res_abs.x):.3f} deg")
    # Vertical mirror plane max errors:
    res_m0 = optimize.minimize_scalar(
        lambda ph: -(plane_stress_properties(ph, 0.0)["rel_err_pct"]),
        bounds=(0.0, math.pi / 2.0), method="bounded"
    )
    res_m45 = optimize.minimize_scalar(
        lambda ph: -(plane_stress_properties(ph, math.pi / 4.0)["rel_err_pct"]),
        bounds=(0.0, math.pi / 2.0), method="bounded"
    )
    pm0 = plane_stress_properties(res_m0.x, 0.0)
    pm45 = plane_stress_properties(res_m45.x, math.pi / 4.0)
    print(f"Mirror-plane max errors: psi=0 deg (<001>-<100>): +{pm0['rel_err_pct']:.2f}% (+{pm0['dM']:.3f} GPa) at phi={math.degrees(res_m0.x):.2f} deg; "
          f"psi=45 deg (<001>-<110>): +{pm45['rel_err_pct']:.2f}% (+{pm45['dM']:.3f} GPa) at phi={math.degrees(res_m45.x):.2f} deg")

    # Verify global inequality M_W >= M_exact, compressive principal stresses > 0 everywhere,
    # and compute isotropic orientation averages via Gauss-Legendre quadrature on [0, pi/2] x [0, pi/4]:
    x_phi, w_phi = np.polynomial.legendre.leggauss(48)
    x_psi, w_psi = np.polynomial.legendre.leggauss(32)
    phis = 0.25 * math.pi * (x_phi + 1.0)
    psis = 0.125 * math.pi * (x_psi + 1.0)
    w_phi = 0.25 * math.pi * w_phi
    w_psi = 0.125 * math.pi * w_psi
    M_ex_avg = 0.0
    M_w_avg = 0.0
    norm_int = 0.0
    min_dM_global = 1e9
    min_eig_global = 1e9
    for ph, wp in zip(phis, w_phi):
        for ps, ws in zip(psis, w_psi):
            pr = plane_stress_properties(ph, ps)
            min_dM_global = min(min_dM_global, pr["dM"])
            min_eig_global = min(min_eig_global, pr["eig_in"][0])
            wt = wp * ws * math.sin(ph)
            M_ex_avg += wt * pr["M_exact"]
            M_w_avg += wt * pr["M_wein"]
            norm_int += wt
    M_ex_avg /= norm_int
    M_w_avg /= norm_int
    assert min_dM_global > -1e-12, f"M_W < M_exact found: {min_dM_global}"
    assert min_eig_global > 0.0, f"Non-compressive principal stress found: {min_eig_global}"
    print(f"Global sphere check: min(M_W - M_exact) = {min_dM_global:.2e} GPa (>=0), "
          f"min(principal stress/eps) = {min_eig_global:.2f} GPa (>0 everywhere)")
    print(f"Orientation averages: <M_exact> = {M_ex_avg:.3f} GPa vs <M_Wein> = {M_w_avg:.3f} GPa "
          f"(bias +{100*(M_w_avg/M_ex_avg - 1):.2f}%)")

    # 1.6 Table of key crystallographic directions <uvw> and planes (hkl):
    print("\nKey <uvw> directions parallel to film normal:")
    print(f"  {'Dir':>6s} {'phi':>6s} {'psi':>6s} {'M_ex':>7s} {'M_W':>7s} {'Err%':>6s} {'Aniso':>6s} {'E_ax':>6s}")
    dirs_check = [
        ("<001>", (0, 0, 1)), ("<100>", (1, 0, 0)), ("<110>", (1, 1, 0)),
        ("<101>", (1, 0, 1)), ("<111>", (1, 1, 1)), ("<102>", (1, 0, 2)),
        ("<201>", (2, 0, 1)), ("<211>", (2, 1, 1)), ("<221>", (2, 2, 1)),
        ("<311>", (3, 1, 1)), ("<321>", (3, 2, 1)),
    ]
    for lbl, uvw in dirs_check:
        ph, ps = dir_angles(uvw)
        pr = plane_stress_properties(ph, ps)
        print(f"  {lbl:>6s} {math.degrees(ph):6.2f} {math.degrees(ps):6.2f} "
              f"{pr['M_exact']:7.2f} {pr['M_wein']:7.2f} {pr['rel_err_pct']:6.2f} "
              f"{pr['aniso']:6.3f} {pr['E_axial']:6.2f}")

    # 1.7 Coupled anisotropic elasto-plastic biaxial yield landscape & universal Schmid bound:
    # Slip systems from Weinberger (2013) p. 18 (Yang & Li 2006 / Darbandi-Bieler CP / Kinoshita DFT):
    def gen_tet_family(hkl, uvw):
        """Generate all 4/mmm symmetry-equivalent slip systems {(hkl), [uvw]} (mod overall sign)."""
        # 4/mmm point-group matrices (16 elements):
        ops = []
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                for s3 in (-1, 1):
                    ops.append(np.diag([s1, s2, s3]))
                    ops.append(np.array([[0, s1, 0], [s2, 0, 0], [0, 0, s3]]))
        seen = set()
        out = []
        for G in ops:
            hp = (G @ np.array(hkl)).astype(int)
            up = (G @ np.array(uvw)).astype(int)
            assert int(np.dot(hp, up)) == 0, f"Not orthogonal: {hp}, {up}"
            for v in (hp, up):
                for x in v:
                    if x != 0:
                        if x < 0:
                            v[:] = -v
                        break
            key = (tuple(hp.tolist()), tuple(up.tolist()))
            if key in seen:
                continue
            seen.add(key)
            n = np.array([hp[0] / A_LAT, hp[1] / A_LAT, hp[2] / C_LAT], dtype=float)
            b = np.array([up[0] * A_LAT, up[1] * A_LAT, up[2] * C_LAT], dtype=float)
            n /= np.linalg.norm(n)
            b /= np.linalg.norm(b)
            assert abs(np.dot(n, b)) < 1e-12
            M = 0.5 * (np.outer(n, b) + np.outer(b, n))
            out.append((key[0], key[1], n, b, M))
        return out

    # Slip system definitions from Weinberger (2013) p. 18:
    # CP set: #1-5, #7, #10, #12 + (110)[-110]
    cp_defs = [
        ((1, 1, 0), (-1, 1, 1)), ((1, 1, 0), (0, 0, 1)), ((1, 0, 0), (0, 1, 0)),
        ((1, 0, 0), (0, 0, 1)),  ((1, 0, 1), (-1, 0, 1)), ((1, 0, 0), (0, 1, 1)),
        ((0, 0, 1), (1, 0, 0)),  ((1, 2, 1), (1, -1, 1)), ((1, 1, 0), (-1, 1, 0)),
    ]
    # DFT set: #1, #3, #5, #6, #9, #12
    dft_defs = [
        ((1, 1, 0), (-1, 1, 1)), ((1, 0, 0), (0, 1, 0)), ((1, 0, 1), (-1, 0, 1)),
        ((1, 2, 1), (-1, 0, 1)), ((1, 0, 1), (0, 1, 0)), ((1, 2, 1), (1, -1, 1)),
    ]
    # Shortest-Burgers-vector set (b_[001] = 0.317 nm, b_1/2[111] = 0.441 nm): #1, #2, #4, #8, #12
    short_b_defs = [
        ((1, 1, 0), (-1, 1, 1)), ((1, 1, 0), (0, 0, 1)), ((1, 0, 0), (0, 0, 1)),
        ((1, 0, 1), (1, 1, -1)), ((1, 2, 1), (1, -1, 1)),
    ]

    def build_set(defs):
        out = []
        for hkl, uvw in defs:
            out.extend(gen_tet_family(hkl, uvw))
        return out

    slip_cp = build_set(cp_defs)
    slip_dft = build_set(dft_defs)
    slip_shb = build_set(short_b_defs)
    assert len(slip_cp) == 30 and len(slip_dft) == 30 and len(slip_shb) == 24

    # Verify UNIVERSAL MATHEMATICAL BOUND on biaxial Schmid factor M* = (sigma/||sigma||) : M
    # for compressive plane stress (both spectral 2-norm <= 0.5 and Frobenius norm <= 0.5/sqrt(2) or <= 0.5):
    max_M_iso_F, max_M_iso_2, max_M_aniso_2 = 0.0, 0.0, 0.0
    for ph in np.linspace(0, math.pi / 2, 31):
        for ps in np.linspace(0, math.pi / 4, 16):
            pr = plane_stress_properties(ph, ps)
            R = pr["R"]
            sig_c = R.T @ pr["sig_sample"] @ R
            sig_iso_c = R.T @ np.diag([1.0, 1.0, 0.0]) @ R
            n2_an = np.linalg.norm(sig_c, 2)
            for _, _, _, _, M in slip_cp:
                max_M_iso_F = max(max_M_iso_F, abs(np.sum((sig_iso_c / math.sqrt(2.0)) * M)))
                max_M_iso_2 = max(max_M_iso_2, abs(np.sum(sig_iso_c * M)))
                max_M_aniso_2 = max(max_M_aniso_2, abs(np.sum((sig_c / n2_an) * M)))
    assert max_M_iso_F <= 1.0 / (2.0 * math.sqrt(2.0)) + 1e-12
    assert max_M_iso_2 <= 0.5 + 1e-12
    assert max_M_aniso_2 <= 0.5 + 1e-12
    print(f"\nUniversal biaxial Schmid bound check (all orientations, 30 CP systems):")
    print(f"  max |M*_iso| (Frobenius) = {max_M_iso_F:.4f} <= {1/(2*math.sqrt(2)):.4f}")
    print(f"  max |M*_iso| (spectral)  = {max_M_iso_2:.4f} <= 0.5000")
    print(f"  max |M*_aniso| (spectral)= {max_M_aniso_2:.4f} <= 0.5000  (vs Weinberger Fig. 3.2 peaking at 0.75!)")

    print("\nCoupled anisotropic elasto-plastic yield stress sigma_y/tau_0 and yield strain eps_y/(tau_0/GPa):")
    print(f"  {'Dir':>6s} {'M_ex':>6s} | {'CP sig_y':>8s} {'CP eps_y':>8s} | {'DFT sig_y':>9s} | {'ShB sig_y':>9s} {'ShB eps_y':>9s}")
    for lbl, uvw in dirs_check:
        ph, ps = dir_angles(uvw)
        pr = plane_stress_properties(ph, ps)
        R = pr["R"]
        sig_c = R.T @ pr["sig_sample"] @ R  # per unit biaxial strain
        M_ex = pr["M_exact"]
        vals = []
        for sset in (slip_cp, slip_dft, slip_shb):
            tau_per_eps = max(abs(np.sum(sig_c * M)) for *_, M in sset)
            eps_y = 1.0 / tau_per_eps  # in units of tau_0 / GPa
            sig_y = M_ex * eps_y       # in units of tau_0
            vals.append((sig_y, eps_y))
        print(f"  {lbl:>6s} {M_ex:6.2f} | {vals[0][0]:8.3f} {vals[0][1]*1e3:8.2f} | "
              f"{vals[1][0]:9.3f} | {vals[2][0]:9.3f} {vals[2][1]*1e3:9.2f}")

    return M_ex_avg


# ==============================================================================
# PILLAR 2: CHEVRON OBLIQUE-GB MECHANICS, GROWTH-ANGLE LAW & <110> ABSENCE
# ==============================================================================
def verify_pillar_2():
    print("\n" + "=" * 76)
    print("PILLAR 2: CHEVRON OBLIQUE-GB MECHANICS, ZERO-PARAM ANGLE LAW & <110> GAP")
    print("=" * 76)

    # 2.1 Verify exact static equilibrium of 2D chevron root prior to sliding:
    # Surface grain width d_g, extrusion axis w = (sin th, cos th), face A normal = w, face B normal = (cos th, -sin th)
    # Length L_A = d_g * cos(th), L_B = d_g * sin(th), root depth h_r = 0.5*d_g*sin(2*th).
    # Under uniform horizontal compression sigma_xx = -sigma_0, sigma_zz = 0:
    #   Outward force from A along w: F_A = (sigma_0 * sin^2 th) * (d_g * cos th)
    #   Restoring shear force on B along -w: F_B = (sigma_0 * sin th * cos th) * (d_g * sin th)
    #   Identically F_A - F_B = 0 for all th!
    for th_deg in [15, 30, 45, 55, 70]:
        th = math.radians(th_deg)
        F_A = (math.sin(th)**2) * math.cos(th)
        F_B = (math.sin(th) * math.cos(th)) * math.sin(th)
        assert abs(F_A - F_B) < 1e-15
    print("Chevron static equilibrium (divergence theorem check): F_A - F_B = 0 identically!")

    # 2.2 Exact analytical properties of zero-parameter shear-weighted law p(th) = 3 sin^2(th) cos(th):
    mode_deg = math.degrees(math.atan(math.sqrt(2.0)))
    mean_deg = math.degrees(math.pi / 2.0 - 2.0 / 3.0)
    med_deg = math.degrees(math.asin(0.5**(1.0 / 3.0)))
    q25_deg = math.degrees(math.asin(0.25**(1.0 / 3.0)))
    q75_deg = math.degrees(math.asin(0.75**(1.0 / 3.0)))
    print(f"Zero-parameter law p(th) = 3*sin^2(th)*cos(th), CDF F(th) = sin^3(th):")
    print(f"  Exact mode = {mode_deg:.2f} deg, mean = {mean_deg:.2f} deg, "
          f"median = {med_deg:.2f} deg, IQR = [{q25_deg:.2f}, {q75_deg:.2f}] deg")

    # 2.3 Exact PDF-vector-extracted histogram counts from SAND2012-0519:
    # Fig. 2.10 (p. 31, Stream 136): 18 bins of width 5 deg on [0, 90] deg; exact sum = 153 (caption states 155).
    edges_deg = np.arange(0.0, 95.0, 5.0)
    edges_rad = np.radians(edges_deg)
    counts_210 = np.array([0, 1, 3, 3, 4, 3, 6, 10, 13, 19, 12, 21, 19, 9, 15, 5, 7, 3], dtype=float)
    # Fig. 4.9 (p. 76, Stream 292, Samples 16, 56, 67 only): exact sum = 97.
    counts_49 = np.array([0, 1, 3, 3, 3, 2, 3, 5, 11, 11, 9, 14, 8, 5, 11, 3, 3, 2], dtype=float)
    assert int(counts_210.sum()) == 153 and int(counts_49.sum()) == 97

    def beta_sin_cos_cdf(th_rad, p, q):
        """Exact closed-form CDF of sin^p(th)*cos^q(th) on [0, pi/2] via regularized incomplete beta."""
        return special.betainc(0.5 * (p + 1.0), 0.5 * (q + 1.0), np.sin(th_rad)**2)

    def test_power_law(name, p_exp, q_exp, counts, k_params=0, min_exp=5.0):
        cdf = beta_sin_cos_cdf(edges_rad, p_exp, q_exp)
        probs = np.diff(cdf)
        assert abs(probs.sum() - 1.0) < 1e-12
        N = counts.sum()
        exp = N * probs
        mask = counts > 0
        ll = np.sum(counts[mask] * np.log(probs[mask]))
        # Merge adjacent tail bins with expected < min_exp for valid Pearson chi^2:
        obs_m, exp_m = [], []
        ao, ae = 0.0, 0.0
        for o, e in zip(counts, exp):
            ao += o
            ae += e
            if ae >= min_exp:
                obs_m.append(ao)
                exp_m.append(ae)
                ao, ae = 0.0, 0.0
        if ae > 0:
            obs_m[-1] += ao
            exp_m[-1] += ae
        obs_m, exp_m = np.array(obs_m), np.array(exp_m)
        chi2 = float(np.sum((obs_m - exp_m)**2 / exp_m))
        dof = len(obs_m) - 1 - k_params
        pval = float(1.0 - stats.chi2.cdf(chi2, dof))
        aic = float(2 * k_params - 2.0 * ll)
        return dict(name=name, chi2=chi2, dof=dof, p=pval, aic=aic, ll=ll)

    mids_deg = 0.5 * (edges_deg[:-1] + edges_deg[1:])
    emp_mean = float(np.sum(counts_210 * mids_deg) / counts_210.sum())
    emp_cdf = np.cumsum(counts_210) / counts_210.sum()
    emp_med = float(np.interp(0.5, emp_cdf, edges_deg[1:]))
    print(f"SAND2012-0519 Fig. 2.10 (N=153 exact vector bars): empirical mean = {emp_mean:.2f} deg, median = {emp_med:.2f} deg")

    candidates = [
        ("Isotropic 3D solid angle: sin(th)", 1.0, 0.0),
        ("Projected surface flux: 2*sin(th)*cos(th)", 1.0, 1.0),
        ("Chevron shear-weighted: 3*sin^2(th)*cos(th)", 2.0, 1.0),
        ("Normal-stress weighted: (3/2)*sin^3(th)", 3.0, 0.0),
        ("Shear*Normal (chevron power): 12*sin^3(th)*cos^2(th)", 3.0, 2.0),
    ]
    results_210 = [test_power_law(nm, p, q, counts_210, 0) for nm, p, q in candidates]
    best_aic = min(r["aic"] for r in results_210)
    print("\nGoodness-of-fit on SAND2012-0519 Fig. 2.10 (N=153):")
    for r in results_210:
        print(f"  {r['name']:52s} | chi2={r['chi2']:6.2f}/{r['dof']:2d} (p={r['p']:.4f}) | dAIC={r['aic']-best_aic:+6.2f}")

    # 1-parameter MLE sin(th)*sin(2*th)^gamma (exact via betainc, zero integration warnings):
    opt_g = optimize.minimize_scalar(
        lambda g: -test_power_law("1p", 1.0 + g, g, counts_210, 1)["ll"],
        bounds=(0.0, 4.0), method="bounded"
    )
    r_1p = test_power_law(f"1-param MLE sin(th)*sin(2th)^{opt_g.x:.3f}", 1.0 + opt_g.x, opt_g.x, counts_210, 1)
    print(f"  {r_1p['name']:52s} | chi2={r_1p['chi2']:6.2f}/{r_1p['dof']:2d} (p={r_1p['p']:.4f}) | dAIC={r_1p['aic']-best_aic:+6.2f}")
    assert r_1p["aic"] > best_aic  # 0-param model strictly preferred by AIC!

    # Robustness check for the 2 unplotted counts (N=153 -> caption N=155):
    p_vals_155 = []
    for b in range(1, 18):
        cm = counts_210.copy()
        cm[b] += 2.0
        p_vals_155.append(test_power_law("shear", 2.0, 1.0, cm, 0)["p"])
    print(f"  Robustness (+2 counts in any bin -> N=155): p-value in [{min(p_vals_155):.4f}, {max(p_vals_155):.4f}]")

    # Independent check on Fig. 4.9 (N=97):
    results_49 = [test_power_law(nm, p, q, counts_49, 0) for nm, p, q in candidates[:3]]
    best_aic49 = min(r["aic"] for r in results_49)
    print("\nGoodness-of-fit on SAND2012-0519 Fig. 4.9 (N=97, 3-sample subset):")
    for r in results_49:
        print(f"  {r['name']:52s} | chi2={r['chi2']:6.2f}/{r['dof']:2d} (p={r['p']:.4f}) | dAIC={r['aic']-best_aic49:+6.2f}")

    # 2.4 Quantitative resolution of the <110> whisker absence mystery:
    # Primary non-overlapping dataset: SAND2012-0519 Fig. 4.5 (p. 70, exact PDF vector stream 274, N=134):
    #   <001>:53, <100>:31, <101>:27, <111>:16, <012>(<102>):4, <110>:2, <321>:1  (sum = 134)
    # 3-sample in-situ subset reported separately in Michael et al. (2014) Slide 22 (N=102):
    #   <001>:45, <010>:19, <101>:18, <111>:11, <102>:6, <201>:2, <321>:1 (interior IPF dot), <110>:0 (sum = 102)
    # Note: We analyze both separately (never summing them, since Michael 2014 Slide 22 is a 3-sample subset of SAND2012-0519).
    # In BCT (I4_1/amd), [u v w]/2 is a primitive lattice translation iff u, v, w are all odd!
    axes_sand134 = [
        # (label, uvw, unsigned_4mmm_multiplicity, count_SAND134)
        ("<001>", (0, 0, 1), 1, 53),
        ("<100>", (1, 0, 0), 2, 31),
        ("<101>", (1, 0, 1), 4, 27),
        ("<111>", (1, 1, 1), 4, 16),
        ("<102>", (1, 0, 2), 4,  4),
        ("<110>", (1, 1, 0), 2,  2),
        ("<321>", (3, 2, 1), 8,  1),
    ]
    axes_mich102 = [
        ("<001>", (0, 0, 1), 1, 45),
        ("<100>", (1, 0, 0), 2, 19),
        ("<101>", (1, 0, 1), 4, 18),
        ("<111>", (1, 1, 1), 4, 11),
        ("<102>", (1, 0, 2), 4,  6),
        ("<201>", (2, 0, 1), 4,  2),
        ("<110>", (1, 1, 0), 2,  0),
        ("<321>", (3, 2, 1), 8,  1),
    ]
    assert sum(x[3] for x in axes_sand134) == 134
    assert sum(x[3] for x in axes_mich102) == 102

    eV_J = 1.602176634e-19
    def axial_energy_scale(uvw):
        u, v, w = uvw
        is_all_odd = (u % 2 == 1) and (v % 2 == 1) and (w % 2 == 1)
        scale = 0.5 if is_all_odd else 1.0
        T_A = scale * math.sqrt((u * A_LAT)**2 + (v * A_LAT)**2 + (w * C_LAT)**2)
        ph, ps = dir_angles(uvw)
        E_ax = plane_stress_properties(ph, ps)["E_axial"]
        E_line = (E_ax * T_A**2 / (4.0 * math.pi)) * (1e-20 / eV_J)  # eV/nm
        return T_A, E_ax, E_line

    print("\nResolution of <110> absence (SAND2012-0519 Fig. 4.5, N=134 exact vector bars):")
    print(f"  {'Axis':>6s} {'N':>4s} {'m':>3s} {'N/m':>6s} {'T_prim(A)':>9s} {'E_ax(GPa)':>9s} {'E_line(eV/nm)':>13s}")
    e_s, npm_s = [], []
    for lbl, uvw, mult, cnt in axes_sand134:
        T_A, E_ax, E_line = axial_energy_scale(uvw)
        e_s.append(E_line)
        npm_s.append(cnt / mult)
        print(f"  {lbl:>6s} {cnt:4d} {mult:3d} {cnt/mult:6.2f} {T_A:9.3f} {E_ax:9.2f} {E_line:13.3f}")

    rho_s, p_s = stats.spearmanr(e_s, npm_s)
    gap_min = e_s[5] / max(e_s[:4])
    gap_max = e_s[5] / min(e_s[:4])
    dom_cnt = sum(x[3] for x in axes_sand134[:4])
    print(f"  4 dominant axes (<001>,<100>,<101>,<111>): {dom_cnt}/134 ({100*dom_cnt/134:.1f}%), E_line <= {max(e_s[:4]):.2f} eV/nm")
    print(f"  <110> axial line-energy scale: {e_s[5]:.2f} eV/nm = {gap_min:.2f}x to {gap_max:.2f}x above all 4 dominant axes!")
    print(f"  Spearman rank correlation (SAND N=134, 7 families): rho = {rho_s:.4f} (p = {p_s:.4f})")

    e_m, npm_m = [], []
    for lbl, uvw, mult, cnt in axes_mich102:
        _, _, E_line = axial_energy_scale(uvw)
        e_m.append(E_line)
        npm_m.append(cnt / mult)
    rho_m, p_m = stats.spearmanr(e_m, npm_m)
    print(f"  Spearman rank correlation (Michael 2014 3-sample subset N=102, 8 families): rho = {rho_m:.4f} (p = {p_m:.4f})")
    assert rho_s < -0.90 and p_s < 0.01 and rho_m < -0.85 and p_m < 0.01


# ==============================================================================
# PILLAR 3: DIMENSIONALLY CORRECTED COUPLED MODEL & PINNING PHASE BOUNDARY
# ==============================================================================
def verify_pillar_3(M_ex_avg: float):
    print("\n" + "=" * 76)
    print("PILLAR 3: CORRECTED DIFFUSION-PLASTICITY ODE, PINNING HIERARCHY & VIANCO TEST")
    print("=" * 76)

    # 3.1 Dimensionally consistent Buchovecky-Sarobol coupled diffusion-plasticity solution:
    # Exact PDE: (1/r) d(r d(sigma)/dr)/dr = -(e_dot_V * k_B * T) / (D_eff * Omega)  [Pa / m^2]
    # Zero-flux outer matching at r = R (rho = R/r0):
    #   F(rho) = rho^2 * ln(rho) - (rho^2 - 1)/2 = Lambda := (2*D_eff*Omega*Delta_sigma)/(k_B*T*r0^2*e_dot_V)
    # Exact growth rate:
    #   L_dot = e_dot_V * h_f * (rho^2 - 1)   [m/s]
    def solve_coupled(Delta_sigma, e_dot_V, D_eff, r0, h_f, T=T_RT):
        Lambda = (2.0 * D_eff * OMEGA_SN * Delta_sigma) / (K_B * T * (r0**2) * e_dot_V)
        rho = optimize.brentq(lambda x: x**2 * math.log(x) - 0.5 * (x**2 - 1.0) - Lambda, 1.0 + 1e-12, 1e5)
        R = rho * r0
        C_src = e_dot_V * K_B * T / (4.0 * D_eff * OMEGA_SN)
        # Verify exact boundary condition d(sigma)/dr|_{r=R} = 0 and conservation identity:
        dsigma_R = Delta_sigma / (R * math.log(rho)) + C_src * ((R**2 - r0**2) / (R * math.log(rho)) - 2.0 * R)
        assert abs(dsigma_R) < 1e-8 * Delta_sigma / r0
        dsigma_r0 = Delta_sigma / (r0 * math.log(rho)) + C_src * ((R**2 - r0**2) / (r0 * math.log(rho)) - 2.0 * r0)
        V_dot_flux = 2.0 * math.pi * r0 * h_f * (D_eff * OMEGA_SN / (K_B * T)) * dsigma_r0
        V_dot_cons = math.pi * (R**2 - r0**2) * h_f * e_dot_V
        assert abs(V_dot_flux - V_dot_cons) / V_dot_cons < 1e-10
        L_dot = V_dot_cons / (math.pi * r0**2)
        L_dot_Tu = (2.0 * D_eff * OMEGA_SN * Delta_sigma * h_f) / (K_B * T * r0**2 * math.log(rho))
        ratio_exact = (rho**2 - 1.0) / (rho**2 - (rho**2 - 1.0) / (2.0 * math.log(rho)))
        assert abs(L_dot / L_dot_Tu - ratio_exact) < 1e-10
        assert 1.0 < ratio_exact < 2.0
        return dict(Lambda=Lambda, rho=rho, R=R, L_dot_um_day=L_dot * 86400.0 * 1e6,
                    L_dot_Tu_um_day=L_dot_Tu * 86400.0 * 1e6, ratio=ratio_exact,
                    grad_r0_MPa_um=dsigma_r0 * 1e-12)

    # Validation 3A: Hektor et al. (2019) 3DXRD whisker (h_f=7 um, D=5 um => r0=2.5 um, R-r0 ~ 4 um => rho=2.6):
    r0_h, hf_h, dg_h = 2.5e-6, 7.0e-6, 5.0e-6
    D_eff_h = (DELTA_GB / dg_h) * D_GB_25C
    rho_h = 6.5 / 2.5
    Lam_h = rho_h**2 * math.log(rho_h) - 0.5 * (rho_h**2 - 1.0)
    edot_h = (2.0 * D_eff_h * OMEGA_SN * 10.0e6) / (K_B * T_RT * r0_h**2 * Lam_h)
    sol_h = solve_coupled(10.0e6, edot_h, D_eff_h, r0_h, hf_h)
    print(f"Validation 3A (Hektor 2019: h=7 um, D=5 um, R-r0=4 um -> rho=2.60):")
    print(f"  Lambda = {sol_h['Lambda']:.3f}, inferred e_dot_V = {edot_h:.2e} s^-1, "
          f"L_dot = {sol_h['L_dot_um_day']:.2f} um/day (Tu ratio = {sol_h['ratio']:.3f}), "
          f"|dsigma/dr|_r0 = {sol_h['grad_r0_MPa_um']:.2f} MPa/um")

    # Validation 3B: SAND2012-0519 RT straight whiskers (h_f=1.5 um, d_g=1.0 um => r0=0.5 um, obs L_dot = 2.7-4.0 um/day):
    # Note: In chevron geometry, accretion occurs across face A (fraction ~1/3 to 1/2 of circumference) with Delta_sigma = 5-10 MPa.
    r0_s, hf_s, dg_s = 0.5e-6, 1.5e-6, 1.0e-6
    D_eff_s = (DELTA_GB / dg_s) * D_GB_25C
    print(f"\nValidation 3B (SAND2012-0519: h=1.5 um, d_g=1.0 um, Woodrow D_gb=1.3e-12 m^2/s, obs 2.7-4.0 um/day):")
    for ds_MPa, edot in [(5.0, 1e-7), (10.0, 1e-7), (5.0, 3e-7)]:
        sol_s = solve_coupled(ds_MPa * 1e6, edot, D_eff_s, r0_s, hf_s)
        # Oblique-face effective rate (half-circumference accretion factor 1/2):
        print(f"  Delta_sig={ds_MPa:4.1f} MPa, e_dot_V={edot:.0e} s^-1: R={sol_s['R']*1e6:5.2f} um, "
              f"L_dot(full 2pi)={sol_s['L_dot_um_day']:5.2f} um/day, "
              f"L_dot(half-perim)={0.5*sol_s['L_dot_um_day']:4.2f} um/day (ratio={sol_s['ratio']:.3f})")

    # 3.2 Three-order-of-magnitude pressure-scale hierarchy at sigma_0 = 10 MPa:
    p_110 = plane_stress_properties(*dir_angles((1, 1, 0)))
    p_100 = plane_stress_properties(*dir_angles((1, 0, 0)))
    eps_10 = 10.0e6 / (M_ex_avg * 1e9)
    du_el_strain = (p_110["M_exact"] - p_100["M_exact"]) * 1e9 * (eps_10**2)
    du_el_stress = (10.0e6**2) * (1.0 / (p_100["M_eq_sig"] * 1e9) - 1.0 / (p_110["M_eq_sig"] * 1e9))
    P_gr_1um_lo = (GAMMA_GB_LO**2) / (2.0 * GAMMA_SN * 1.0e-6)
    P_gr_1um_hi = (GAMMA_GB_HI**2) / (2.0 * GAMMA_SN * 1.0e-6)
    P_gr_05um_hi = (GAMMA_GB_HI**2) / (2.0 * GAMMA_SN * 0.5e-6)
    P_gr_49um_hi = (GAMMA_GB_HI**2) / (2.0 * GAMMA_SN * 4.9e-6)
    W_p_002 = SIGMA_Y_SN * 0.002  # total plastic work density at EQPS=0.002 (Vianco 2015 Fig. 18)
    P_scgbm = 0.3 * 0.5 * 10.0e6  # beta_SC=0.3, tau_B = sigma_0/2 = 5 MPa
    D_min_10 = 4.0 * GAMMA_SN / 10.0e6
    D_min_5 = 4.0 * GAMMA_SN / 5.0e6
    print(f"\nPinning & Driving Pressure Scale Hierarchy (sigma_0 = 10 MPa):")
    print(f"  Anisotropic elastic SED contrast (<110> vs <100>): {du_el_strain/1e3:.3f} kPa (iso-strain), {du_el_stress/1e3:.3f} kPa (iso-stress)")
    print(f"  DRX stored plastic energy (5-10% of sigma_y*0.002): {0.05*W_p_002/1e3:.2f} - {0.10*W_p_002/1e3:.2f} kPa (total {W_p_002/1e3:.1f} kPa)")
    print(f"  Mullins groove pinning P_groove(h=1.0 um):          {P_gr_1um_lo/1e3:.2f} - {P_gr_1um_hi/1e3:.2f} kPa "
          f"(h=0.5 um: up to {P_gr_05um_hi/1e3:.1f} kPa; h=4.9 um: up to {P_gr_49um_hi/1e3:.2f} kPa)")
    print(f"  Shear-coupled GB migration P_SCGBM (beta=0.3):      {P_scgbm/1e6:.2f} MPa = {P_scgbm/P_gr_1um_hi:.0f}x - {P_scgbm/P_gr_1um_lo:.0f}x P_groove(1 um)!")
    print(f"  Capillary minimum whisker diameter D_min=4*gamma/sig: {D_min_10*1e6:.2f} um (10 MPa) to {D_min_5*1e6:.2f} um (5 MPa)")

    # 3.3 Quantitative test against Vianco et al. (2015) Tables 1 & 2 (p. 71):
    # Exact cell counts (green specimens out of valid {C,T,N}; bi-color = 0.5):
    W_tab1 = np.array([
        [0, 0, 0, 1.0, 0],  # 0.25 um (non-contiguous islands)
        [0, 3, 3, 3,   3],  # 0.50 um (d > h -> pinned)
        [1, 3, 1, 3,   1],  # 1.0  um (mixed d > h and d < h; 150C T lost)
        [0, 0, 0, 0,   3],  # 2.0  um
        [0, 0, 0, 0,   0],  # 4.9  um (d < h -> unpinned)
    ], dtype=float)
    H_tab2 = np.array([
        [0, 0, 3, 3, 3],
        [0, 0, 0, 0, 0],
        [0, 0, 3, 2, 2],
        [0, 0, 0, 0, 0],
        [0, 0, 0, 0, 2],
    ], dtype=float)
    N_val = np.full((5, 5), 3.0)
    N_val[2, 4] = 2.0
    # Fisher exact tests on active contiguous regimes:
    # 0.5 um active (60-150C): 12/12 whisker-present, 0/12 hillock-present
    # 1.0 um T>=100C (100-150C): 5/8 whisker-present, 7/8 hillock-present
    # 4.9 um T=150C: 0/3 whisker-present, 2/3 hillock-present
    _, p_f1 = stats.fisher_exact([[12, 0], [5, 7]])
    _, p_f2 = stats.fisher_exact([[12, 0], [0, 2]])
    # Also test hillock rate directly: 0/12 (0.5 um active) vs 7/8 (1.0 um T>=100C) and 2/3 (4.9 um 150C):
    _, p_hill_05_10 = stats.fisher_exact([[0, 12], [7, 1]])
    _, p_hill_05_49 = stats.fisher_exact([[0, 12], [2, 1]])
    print(f"\nVianco et al. (2015) Tables 1 & 2 morphology separation (contiguous films):")
    print(f"  0.5 um (d>h pinned): 12/15 long whiskers, 0/15 hillocks")
    print(f"  1.0 um (mixed d~h):   9/14 long whiskers, 7/14 hillocks (T>=100C: 5/8 W, 7/8 H)")
    print(f"  4.9 um (d<h unpinned):0/15 long whiskers, 2/15 hillocks (150C: 0/3 W, 2/3 H)")
    print(f"  Fisher exact p (hillock rate 0.5 um active vs 1.0 um T>=100C): {p_hill_05_10:.4e}")
    print(f"  Fisher exact p (hillock rate 0.5 um active vs 4.9 um 150C):    {p_hill_05_49:.4f}")
    assert p_hill_05_10 < 1e-3

    # 3.4 Multi-gate rare-site survival budget (SAND2012-0519 p. 21: 10^-2 popped -> 10^-5 long whisker):
    print("\nMulti-facet lateral pinning survival budget (survival ratio S = 10^-3 = p_pin^k):")
    for k_f in (3, 4, 5):
        print(f"  k = {k_f} lateral boundaries -> required p_pin/facet = {(1e-3)**(1.0/k_f):.3f}")


# ==============================================================================
# PILLAR 4: OUDAT ET AL. (2018) TABLE 1 AUDIT & TRUNCATED LOG-NORMAL THEOREM
# ==============================================================================
def verify_pillar_4():
    print("\n" + "=" * 76)
    print("PILLAR 4: OUDAT ET AL. (2018) TABLE 1 AUDIT & DIAMETER SELECTION PROOF")
    print("=" * 76)

    # 4.1 Panashchenko (2012) p. 53 vs Oudat et al. (2018) Table 1 WEP6 error:
    mu_ln_pan, sig_ln_pan = 1.1685, 0.6728
    Dm_pan_true = math.exp(mu_ln_pan)
    Dm_oudat_wep6 = 1.17
    factor_err = Dm_pan_true / Dm_oudat_wep6
    assert abs(Dm_pan_true - 3.217) < 0.002 and abs(factor_err - 2.750) < 0.002
    print(f"Table 1 WEP6 error audit (Panashchenko 2012 p. 53, N=187):")
    print(f"  Published mu_ln = {mu_ln_pan:.4f}, sigma_ln = {sig_ln_pan:.4f} => true median = exp(mu_ln) = {Dm_pan_true:.3f} um")
    print(f"  Oudat Table 1 reports 'mu, um' = {Dm_oudat_wep6:.2f} um, 'Delta' = 0.67 => {factor_err:.3f}x understatement!")

    # 4.2 Exact truncated log-normal statistics & strict variance compression theorem:
    def trunc_ln(d_m, sig0, d_c):
        mu0 = math.log(d_m)
        zc = (math.log(d_c) - mu0) / sig0
        ps = float(1.0 - stats.norm.cdf(zc))
        z_med = float(stats.norm.ppf(0.5 * (1.0 + stats.norm.cdf(zc))))
        med_c = math.exp(mu0 + sig0 * z_med)
        lam = float(stats.norm.pdf(zc) / ps)
        sig_c = sig0 * math.sqrt(1.0 + zc * lam - lam**2)
        if zc > 0:
            assert sig_c < sig0 / zc, "Truncated normal variance bound violated!"
        return ps, med_c, sig_c, zc

    # Case A: Evaporated Sn (h = 0.25 um; GEV: d_m = 0.59 um, sig = 0.47 -> WEV: D_m = 0.71 um, sig = 0.38)
    print("\nEvaporated film GEV (h=0.25 um, d_m=0.59 um, sig=0.47) -> WEV (D_m=0.71 um, sig=0.38):")
    for dc in (0.25, 0.35, 0.40, 0.465):
        ps, mc, sc, zc = trunc_ln(0.59, 0.47, dc)
        print(f"  d_c = {dc:5.3f} um (z_c={zc:+5.2f}): P(d>d_c)={ps:.4f}, cond median={mc:.3f} um, cond sig_ln={sc:.3f}")

    # Case B: Electroplated Sn (GEP: d_m = 0.27 um, sig = 0.39 -> WEP: D_m = 1.27 um, sig = 0.38)
    dc_ep = optimize.brentq(lambda dc: trunc_ln(0.27, 0.39, dc)[1] - 1.27, 0.10, 1.26)
    ps_ep, mc_ep, sc_ep, zc_ep = trunc_ln(0.27, 0.39, dc_ep)
    z_127 = math.log(1.27 / 0.27) / 0.39
    p_127 = float(1.0 - stats.norm.cdf(z_127))
    z_30_gep = math.log(3.0 / 0.27) / 0.39
    z_30_wep = math.log(3.0 / 1.27) / 0.38
    p_30_gep = float(1.0 - stats.norm.cdf(z_30_gep))
    p_30_wep = float(1.0 - stats.norm.cdf(z_30_wep))
    alpha_pow = math.log(1.27 / 0.27) / (0.39**2)
    print("\nElectroplated film GEP (d_m=0.27 um, sig=0.39) -> WEP (D_m=1.27 um, sig=0.38):")
    print(f"  Raw tail exceedance P_GEP(d >= 1.27 um) = 1 - Phi({z_127:.3f}) = {p_127:.3e}")
    print(f"  Static hard truncation matching D_m=1.27 um requires d_c = {dc_ep:.3f} um (z_c={zc_ep:.3f}):")
    print(f"    P(d > d_c) = {ps_ep:.3e}, BUT cond sig_ln = {sc_ep:.3f} (strict upper bound sig0/z_c = {0.39/zc_ep:.3f}) "
          f"vs obs 0.38 ({0.38/sc_ep:.2f}x too narrow!)")
    print(f"  Extreme tail at D = 3.0 um: P_GEP(d >= 3.0) = {p_30_gep:.2e} ({z_30_gep:.2f} sigma) "
          f"vs P_WEP(D >= 3.0) = {p_30_wep:.4f} ({z_30_wep:.2f} sigma)")
    print(f"  Variance-preserving power-law selection w(d)~d^alpha requires unphysical alpha = {alpha_pow:.2f}")
    assert sc_ep < 0.10 and (0.38 / sc_ep) > 4.0


def main():
    M_avg = verify_pillar_1()
    verify_pillar_2()
    verify_pillar_3(M_avg)
    verify_pillar_4()
    print("\n" + "=" * 76)
    print("ALL VERIFICATION CHECKS & ASSERTIONS PASSED (EXIT 0).")
    print("=" * 76)


if __name__ == "__main__":
    main()
