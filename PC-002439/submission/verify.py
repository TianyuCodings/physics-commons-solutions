#!/usr/bin/env python3
"""
Independent self-contained verification script for Physics Commons PC-2439:
  "Photon-suppressed atomic or molecular transitions for observable
   astrophysical graviton emission"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network,
no external data files). Runs in < 5 seconds.

Modules verified:
  1. Universal electronic quadrupole ceiling A_g / A_E2 = 4 G m_e^2 / (alpha hbar c),
     exact N_e-electron center-of-mass recoil identities for Q^(m) and Q^(e),
     and NIST-calibrated atomic/ionic benchmarks (H, He+, Fe25+, Ca II, [O II], Ps).
  2. Exact angular-momentum selection rules, Wigner-3j quadrupole angular factors,
     rotational completeness sum rule sum_{J_f} S(J->J_f) = 2/3, and exact
     Born-Oppenheimer homonuclear mass-quadrupole identity
     Q^(m)_BO(R) = mu_atom R^2 - (m_e/e) Theta(R).
  3. 1D radial Morse Schrodinger solver for 14N2 and 1H2 cross-checked against
     ExoMol TRINITY (14N2) and Raj et al. (2018) / ExoMol RACPPK (1H2),
     including exact vibrational-averaging refinement of Issue #11937 (H2 0-0 S(0)),
     Herman-Wallis interference, and complete competing decay budgets:
     E2, scalar & tensor 2E1, E4, and nuclear-spin-gradient ortho-para leakage
     (with exact matrix diagonalization of spin-tensor traces for s=1/2 and s=1).
  4. Vibrational collisional quenching cross-checks (Torres et al. 2025 DMS fits
     vs Millikan-White for N2-N2; Jozwiak et al. 2024 for H2) and Orion-Bar-inspired
     warm molecular cloud / shock / Milky Way statistical equilibrium, optical depths,
     line & band graviton luminosities, and indirect photon shot-noise deficits.
  5. Direct GW strain (h_rms, h_c), graviton fluxes, Dyson Earth-mass counting rates,
     and comparison against solar thermal GW emission (Garcia-Cely & Ringwald 2024),
     Milky Way stellar background, cosmic recombination He+ (Hu & Yu 2021), and IAXO.
  6. Hypothetical E2-cancelled (A_E2 -> 0) irreducible 2E1 floor, CMB rotational
     frequency crossover I_CMB, and ISM/IGM collisional/chemical ceiling.
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.linalg import eigh_tridiagonal

# =============================================================================
# 0. Physical constants (CODATA 2018/2022 SI)
# =============================================================================
C = 2.99792458e8                # m s^-1 (exact)
HBAR = 1.054571817e-34          # J s
H_PLANCK = 2.0 * math.pi * HBAR # J s
G_NEWTON = 6.67430e-11          # m^3 kg^-1 s^-2
ALPHA = 7.2973525693e-3         # fine-structure constant
M_E = 9.1093837015e-31          # kg
M_U = 1.66053906660e-27         # kg (unified atomic mass unit)
K_B = 1.380649e-23              # J K^-1 (exact)
E_CHARGE = 1.602176634e-19      # C (exact SI 2019)
EPS_0 = E_CHARGE**2 / (2.0 * ALPHA * H_PLANCK * C)  # consistent with CODATA alpha
MU_0 = 1.0 / (EPS_0 * C**2)     # N A^-2
MU_N = 5.0507837461e-27         # J T^-1 (nuclear magneton)

A_0 = HBAR / (M_E * C * ALPHA)  # Bohr radius (m)
E_H = ALPHA**2 * M_E * C**2     # Hartree energy (J)
L_PL = math.sqrt(HBAR * G_NEWTON / C**3)  # Planck length (m)

CM1_TO_J = H_PLANCK * C * 100.0
CM1_TO_EH = CM1_TO_J / E_H
EH_TO_CM1 = 1.0 / CM1_TO_EH
CM1_TO_K = CM1_TO_J / K_B
CM1_TO_RADS = 2.0 * math.pi * C * 100.0

M_SUN = 1.98847e30              # kg
M_EARTH = 5.9722e24             # kg
PC_M = 3.085677581491367e16     # m
AU_M = 1.495978707e11           # m
YR_S = 365.25 * 86400.0         # Julian year (s)

# Nuclear and atomic masses (AME2020 / CODATA)
M_P = 1.007276466621 * M_U
M_1H_ATOM = M_P + M_E
M_14N_ATOM = 14.00307400443 * M_U
M_14N_NUC = M_14N_ATOM - 7.0 * M_E

# Nuclear g-factors: mu_vec = g_N * mu_N * s_vec  (with |mu| = g_N * s * mu_N)
G_PROTON = 5.5856946893         # s = 1/2, mu_p = 2.7928473446 mu_N
G_14N = 0.40376100              # s = 1,   mu_14N = 0.40376100 mu_N


def banner(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# MODULE 1: Exact N_e-electron CM Recoil Identities & Electronic Ceiling
# =============================================================================
def module1_electronic_ceiling():
    banner("MODULE 1: Universal Electronic Quadrupole Ceiling & Atomic Benchmarks")

    # 1a. Numerical verification of exact N_e-electron CM recoil identities
    rng = np.random.default_rng(2439)
    for Z, N_e, M_ratio in [(1, 1, 1836.152673), (2, 1, 7294.299541),
                            (6, 6, 21868.66), (26, 24, 102000.0), (1, 1, 1.0)]:
        M_nuc = M_ratio * M_E
        M_tot = M_nuc + N_e * M_E
        # Electronic coordinates relative to nucleus: r_a (shape N_e x 3)
        r_rel = rng.normal(size=(N_e, 3)) * A_0
        R_sum = np.sum(r_rel, axis=0)
        # CM coordinates: R_N = -(m_e / M_tot) sum_a r_a; x_a = R_N + r_a
        R_N = -(M_E / M_tot) * R_sum
        x_e = r_rel + R_N[None, :]
        # Check CM condition
        cm_vec = M_nuc * R_N + M_E * np.sum(x_e, axis=0)
        assert np.linalg.norm(cm_vec) < 1e-14 * M_tot * A_0

        # Direct particle sums in CM frame
        def traceless_outer(v):
            return np.outer(v, v) - (np.dot(v, v) / 3.0) * np.eye(3)

        Qm_direct = M_nuc * traceless_outer(R_N) + sum(M_E * traceless_outer(x) for x in x_e)
        Qe_direct = (Z * E_CHARGE) * traceless_outer(R_N) + sum((-E_CHARGE) * traceless_outer(x) for x in x_e)

        # Analytic identities in relative coordinates r_a
        sum_rr = sum(traceless_outer(r) for r in r_rel)
        sum_R_sum_R = traceless_outer(R_sum)
        Qm_id = M_E * sum_rr - (M_E**2 / M_tot) * sum_R_sum_R
        recoil_coeff = (2.0 * M_E / M_tot) + (Z - N_e) * (M_E**2 / M_tot**2)
        Qe_id = -E_CHARGE * sum_rr + E_CHARGE * recoil_coeff * sum_R_sum_R

        err_m = np.linalg.norm(Qm_direct - Qm_id) / max(np.linalg.norm(Qm_direct), 1e-100)
        err_e = np.linalg.norm(Qe_direct - Qe_id) / max(np.linalg.norm(Qe_direct), E_CHARGE * A_0**2)
        assert err_m < 1e-14, f"Qm CM identity failed: {err_m}"
        assert err_e < 1e-14, f"Qe CM identity failed: {err_e}"

        # Special check: Positronium (Z=1, N_e=1, M_nuc=m_e) has Qe === 0 identically!
        if Z == 1 and N_e == 1 and M_ratio == 1.0:
            assert np.linalg.norm(Qe_direct) < 1e-15 * E_CHARGE * A_0**2
            print("  Positronium (m1 = m2 = m_e): |Q^(e)_CM| / (e a0^2) = "
                  f"{np.linalg.norm(Qe_direct)/(E_CHARGE*A_0**2):.2e} (identically 0)")

    print("  Exact N_e-electron CM recoil identities for Q^(m) and Q^(e): VERIFIED (< 1e-14)")

    # 1b. Universal fixed-nucleus ratio R_e = A_g / A_E2
    # A_g  = (2 G omega^5 / (5 hbar c^5)) * sum_{jk} |Q^(m)_{jk}|^2
    # A_E2 = (omega^5 / (10 * 4*pi*eps0 * hbar c^5)) * sum_{jk} |Q^(e)_{jk}|^2
    # With Q^(m) = -(m_e / e) Q^(e) and e^2/(4*pi*eps0) = alpha hbar c:
    R_e = 4.0 * G_NEWTON * M_E**2 / (ALPHA * HBAR * C)
    R_e_si = 4.0 * G_NEWTON * (4.0 * math.pi * EPS_0) * M_E**2 / E_CHARGE**2
    assert abs(R_e / R_e_si - 1.0) < 1e-12
    print(f"  Universal electronic ratio R_e = 4 G m_e^2 / (alpha hbar c) = {R_e:.6e}")

    # 1c. Hydrogen 3d -> 1s exact verification (fixed-nucleus & finite-mass CM)
    def R10(r):
        return 2.0 * math.exp(-r)

    def R32(r):
        return (4.0 / (81.0 * math.sqrt(30.0))) * (r**2) * math.exp(-r / 3.0)

    rad_num, _ = quad(lambda r: R10(r) * R32(r) * (r**4), 0.0, np.inf)
    rad_exact = (3**4) * math.sqrt(30.0) / (2**8)
    assert abs(rad_num / rad_exact - 1.0) < 1e-12

    S_2to0 = 2.0 / 15.0  # sum_{jk} |<Y00 | n_j n_k - delta_jk/3 | Y2m>|^2 for any m
    omega_H_inf = (8.0 / 9.0) * 0.5 * E_H / HBAR

    Ag_H_inf = (2.0 * G_NEWTON * omega_H_inf**5 / (5.0 * HBAR * C**5)) * (M_E * A_0**2)**2 * S_2to0 * rad_exact**2
    Ag_H_BR = (ALPHA**6 * G_NEWTON * M_E**3 * C) / (360.0 * HBAR**2)
    assert abs(Ag_H_inf / Ag_H_BR - 1.0) < 1e-12

    AE2_H_inf = (ALPHA * omega_H_inf**5 / (10.0 * C**4)) * (A_0**4) * S_2to0 * rad_exact**2
    assert abs((Ag_H_inf / AE2_H_inf) / R_e - 1.0) < 1e-12

    # Finite-mass hydrogen (reduced mass mu_H)
    mu_H = M_E * M_P / (M_E + M_P)
    Ag_H_fin = Ag_H_inf * (mu_H / M_E)**3
    AE2_H_red = AE2_H_inf * (mu_H / M_E)  # NIST fixed-nucleus operator w/ reduced-mass wf/energy
    AE2_H_CM = AE2_H_inf * (mu_H / M_E) * ((M_P - M_E) / (M_P + M_E))**2
    R_H_CM = 4.0 * G_NEWTON * (M_E**2 * M_P**2) / (ALPHA * HBAR * C * (M_P - M_E)**2)
    assert abs((Ag_H_fin / AE2_H_CM) / R_H_CM - 1.0) < 1e-12
    assert abs(AE2_H_red - 593.76) < 0.05  # NIST ASD: 593.7 (3d3/2) - 593.8 (3d5/2) s^-1

    AE1_H_3d2p = 6.4651e7  # NIST ASD H I 3d -> 2p
    print(f"  H 3d->1s (fixed nuc): A_g = {Ag_H_inf:.5e} s^-1, A_E2 = {AE2_H_inf:.2f} s^-1, "
          f"tau_g = {1.0/(Ag_H_inf*YR_S):.3e} yr")
    print(f"  H 3d->1s (finite CM): A_g = {Ag_H_fin:.5e} s^-1, A_E2(red/NIST) = {AE2_H_red:.2f} s^-1, "
          f"A_E2(CM) = {AE2_H_CM:.2f} s^-1, B_g = {Ag_H_fin/AE1_H_3d2p:.3e}")

    # 1d. Atomic/ionic benchmark table (NIST ASD calibrated)
    # Hydrogenic scaling: A_g(Z) ~ Z^6 A_g(H), A_E1(Z) ~ Z^4 A_E1(H)
    Ag_HeII = Ag_H_inf * (2**6)
    AE1_HeII = AE1_H_3d2p * (2**4)
    Ag_Fe25 = Ag_H_inf * (26**6)
    AE1_Fe25 = AE1_H_3d2p * (26**4)
    Ag_Ps = Ag_H_inf * (0.5**3)
    AE1_Ps = AE1_H_3d2p * 0.5  # reduced mass m_e/2 -> E1 scales as mu/m_e = 1/2

    # Ca II 3d 2D_5/2 -> 4s 2S_1/2 (729.147 nm, pure E2, NIST ASD A_E2 = 1.3 s^-1)
    AE2_CaII = 1.3
    Ag_CaII = R_e * AE2_CaII

    # [O II] 2p^3 2D^o_5/2 -> 4S^o_3/2 (372.8815 nm, NIST ASD: A_E2 = 2.86e-5, A_M1 = 1.98e-6 s^-1)
    AE2_OII = 2.86e-5
    AM1_OII = 1.98e-6
    Ag_OII = R_e * AE2_OII
    Bg_OII = Ag_OII / (AE2_OII + AM1_OII)

    print("\n  NIST-calibrated atomic/ionic benchmarks:")
    rows = [
        ("H I 3d->1s (finite CM)", Ag_H_fin, AE1_H_3d2p, Ag_H_fin / AE1_H_3d2p),
        ("He II 3d->1s (Z=2)", Ag_HeII, AE1_HeII, Ag_HeII / AE1_HeII),
        ("Fe XXVI 3d->1s (Z=26, NR)", Ag_Fe25, AE1_Fe25, Ag_Fe25 / AE1_Fe25),
        ("Ps 3D->1S (E2=0, E1 casc)", Ag_Ps, AE1_Ps, Ag_Ps / AE1_Ps),
        ("Ca II 729.15 nm (pure E2)", Ag_CaII, AE2_CaII, Ag_CaII / AE2_CaII),
        ("[O II] 372.88 nm (E2+M1)", Ag_OII, AE2_OII + AM1_OII, Bg_OII),
    ]
    for name, ag, atot, bg in rows:
        print(f"    {name:27s}: A_g = {ag:.3e} s^-1, A_rad = {atot:.3e} s^-1, B_g = {bg:.3e}")
        if "Ps" not in name:
            assert bg <= R_e * 1.002, f"Electronic ceiling violated by {name}!"

    return {"R_e": R_e, "Ag_H_fin": Ag_H_fin, "Ag_H_inf": Ag_H_inf}


# =============================================================================
# MODULE 2: Wigner 3j Quadrupole Angular Factors, Sum Rule, BO Identity
# =============================================================================
def wigner3j_m0(j1: int, j2: int, j3: int) -> float:
    """Exact Wigner 3j symbol (j1 j2 j3; 0 0 0) for integers."""
    J = j1 + j2 + j3
    if J % 2 != 0:
        return 0.0
    if abs(j1 - j2) > j3 or j3 > j1 + j2:
        return 0.0
    g = J // 2
    pref = (-1)**g * math.sqrt(
        math.factorial(J - 2 * j1) * math.factorial(J - 2 * j2) * math.factorial(J - 2 * j3)
        / math.factorial(J + 1)
    )
    return pref * math.factorial(g) / (
        math.factorial(g - j1) * math.factorial(g - j2) * math.factorial(g - j3)
    )


def S_quad_angular(Ji: int, Jf: int) -> float:
    """
    Exact angular factor S(J_i -> J_f) = sum_{M_f, j, k} |<J_f M_f | n_j n_k - delta_{jk}/3 | J_i M_i>|^2
    independent of M_i. Since the spherical rank-2 tensor C^(2)_q satisfies
    sum_{j,k} (n_j n_k - delta_{jk}/3)^2 = (2/3) sum_q |C^(2)_q|^2 = 2/3,
    the Wigner-Eckart theorem gives S(J_i -> J_f) = (2/3) (2 J_f + 1) (J_f 2 J_i; 0 0 0)^2.
    """
    return (2.0 / 3.0) * (2 * Jf + 1) * (wigner3j_m0(Jf, 2, Ji)**2)


def module2_angular_and_BO():
    banner("MODULE 2: Quadrupole Angular Factors, Rotational Sum Rule, BO Identity")

    # Verify analytic closed forms & completeness sum rule sum_{J_f} S(J -> J_f) = 2/3
    for J in range(0, 11):
        s_minus = S_quad_angular(J, J - 2) if J >= 2 else 0.0
        s_zero = S_quad_angular(J, J)
        s_plus = S_quad_angular(J, J + 2)
        total = s_minus + s_zero + s_plus
        assert abs(total - 2.0 / 3.0) < 1e-14, f"Sum rule failed at J={J}: {total}"

        # Compare against closed-form formulas
        c_minus = (J * (J - 1)) / ((2 * J - 1) * (2 * J + 1)) if J >= 2 else 0.0
        c_zero = (2 * J * (J + 1)) / (3 * (2 * J - 1) * (2 * J + 3)) if J >= 1 else 0.0
        c_plus = ((J + 1) * (J + 2)) / ((2 * J + 1) * (2 * J + 3))
        assert abs(s_minus - c_minus) < 1e-14
        assert abs(s_zero - c_zero) < 1e-14
        assert abs(s_plus - c_plus) < 1e-14

    assert abs(S_quad_angular(2, 0) - 2.0 / 15.0) < 1e-15
    assert abs(S_quad_angular(0, 2) - 2.0 / 3.0) < 1e-15
    assert abs(S_quad_angular(0, 0) - 0.0) < 1e-15
    assert abs(S_quad_angular(1, 0) - 0.0) < 1e-15
    print("  Wigner-3j closed forms & exact sum rule sum_{J_f} S(J->J_f) = 2/3 "
          "(J = 0..10): VERIFIED (< 1e-14)")
    print(f"  S(0 -> 2) [O(2)] = {S_quad_angular(0, 2):.6f} (2/3); "
          f"S(2 -> 0) [S(0)] = {S_quad_angular(2, 0):.6f} (2/15)")

    # Verify exact Born-Oppenheimer homonuclear mass-quadrupole identity:
    # Two nuclei of charge +Z e, mass M_nuc at +/- (R/2) n_hat; 2Z electrons of mass m_e, charge -e.
    # Direct check on random axial-symmetric 2Z-electron clouds!
    rng = np.random.default_rng(1414)
    for Z, M_nuc in [(1, M_P), (7, M_14N_NUC)]:
        R = 2.0 * A_0
        M_atom = M_nuc + Z * M_E
        mu_nuc = 0.5 * M_nuc
        mu_atom = 0.5 * M_atom
        # Sample 2Z electrons in pairs at (rho, phi, z) and (-rho, phi, -z) (inversion symmetric)
        # and average over azimuth phi so electronic cloud is axially symmetric about z-axis
        zs = rng.normal(scale=A_0, size=2 * Z)
        rhos = np.abs(rng.normal(scale=A_0, size=2 * Z))
        # Electronic axial quadrupole moment <sum (-e)(z^2 - r^2/3)> = <sum (-e)(2 z^2 - rho^2)/3>
        # Since (n_z^2 - 1/3) = 2/3, the scalar Theta_zz = (3/2) Q^(e)_zz = Z e R^2 / 2 - (e/2) sum (2 z^2 - rho^2)
        Theta_nuc = 0.5 * Z * E_CHARGE * R**2
        Theta_elec = -0.5 * E_CHARGE * np.sum(2.0 * zs**2 - rhos**2)
        Theta_tot = Theta_nuc + Theta_elec

        # Direct zz component of total mass quadrupole Q^(m)_zz:
        Qm_nuc_zz = 2.0 * M_nuc * ((R / 2.0)**2 - (1.0 / 3.0) * (R / 2.0)**2)  # = (2/3) mu_nuc R^2
        Qm_elec_zz = M_E * np.sum(zs**2 - (1.0 / 3.0) * (zs**2 + rhos**2))
        Qm_tot_zz = Qm_nuc_zz + Qm_elec_zz

        # Analytic BO identity: Q^(m)_BO,zz = (2/3) [mu_atom R^2 - (m_e / e) Theta_tot]
        Qm_BO_zz = (2.0 / 3.0) * (mu_atom * R**2 - (M_E / E_CHARGE) * Theta_tot)
        err = abs(Qm_tot_zz - Qm_BO_zz) / abs(Qm_tot_zz)
        assert err < 1e-15, f"BO identity failed for Z={Z}: {err}"
    print("  Exact BO mass-quadrupole identity Q^(m)_BO = [mu_atom R^2 - (m_e/e) Theta] S_ij: "
          "VERIFIED (< 1e-15)")


# =============================================================================
# MODULE 3: 1D Morse Solver & Complete Radiative Decay Budgets (14N2 & 1H2)
# =============================================================================
def solve_morse_diatomic(mu_kg: float, we_cm1: float, wexe_cm1: float, re_angstrom: float,
                         r_min: float, r_max: float, N_grid: int = 4000, Js=(0, 1, 2)):
    """Solve 1D radial Morse Schrodinger equation for vibrational states v=0,1 at given J."""
    re_au = (re_angstrom * 1e-10) / A_0
    we_au = we_cm1 * CM1_TO_EH
    wexe_au = wexe_cm1 * CM1_TO_EH
    De_au = we_au**2 / (4.0 * wexe_au)
    mu_au = mu_kg / M_E
    a_m = math.sqrt(2.0 * mu_au * wexe_au)

    r = np.linspace(r_min, r_max, N_grid)
    dr = r[1] - r[0]
    V_morse = De_au * (1.0 - np.exp(-a_m * (r - re_au)))**2

    idx_re = int(np.argmin(np.abs(r - re_au)))
    idx_right = int(np.argmin(np.abs(r - (re_au + 0.15))))

    results = {}
    for J in Js:
        V = V_morse + J * (J + 1) / (2.0 * mu_au * r**2)
        diag = 1.0 / (mu_au * dr**2) + V
        off = (-0.5 / (mu_au * dr**2)) * np.ones(N_grid - 1)
        E_au, psi = eigh_tridiagonal(diag, off, select="i", select_range=(0, 2))
        for v in range(3):
            norm = math.sqrt(float(np.trapezoid(psi[:, v]**2, r)))
            psi[:, v] /= norm
        # Consistent phase convention: v=0 positive at r_e, v=1 positive for r > r_e
        if psi[idx_re, 0] < 0.0:
            psi[:, 0] *= -1.0
        if psi[idx_right, 1] < 0.0:
            psi[:, 1] *= -1.0
        results[J] = (E_au * EH_TO_CM1, psi)
    return r, re_au, results


def compute_spin_traces(s: float):
    """Exact diagonalization of I_tot^2 and trace T_spin(I_i->I_f) of S_- = s_1 - s_2."""
    d = int(round(2 * s + 1))
    ms = np.linspace(s, -s, d)
    Sz = np.diag(ms).astype(complex)
    Sp = np.zeros((d, d), dtype=complex)
    for i in range(d - 1):
        m = ms[i + 1]
        Sp[i, i + 1] = math.sqrt(s * (s + 1) - m * (m + 1))
    Sm = Sp.conj().T
    Sx = 0.5 * (Sp + Sm)
    Sy = -0.5j * (Sp - Sm)
    eye = np.eye(d, dtype=complex)
    S1 = [np.kron(Sx, eye), np.kron(Sy, eye), np.kron(Sz, eye)]
    S2 = [np.kron(eye, Sx), np.kron(eye, Sy), np.kron(eye, Sz)]
    Itot2 = sum((S1[a] + S2[a]) @ (S1[a] + S2[a]) for a in range(3))
    Sdiff = [S1[a] - S2[a] for a in range(3)]

    vals, vecs = np.linalg.eigh(Itot2)
    I_vals = np.round(0.5 * (-1.0 + np.sqrt(1.0 + 4.0 * np.maximum(vals, 0.0)))).astype(int)
    groups = {}
    for idx, Iv in enumerate(I_vals):
        groups.setdefault(int(Iv), []).append(vecs[:, idx])

    traces = {}
    for Ii, cols_i in groups.items():
        Vi = np.column_stack(cols_i)
        for If, cols_f in groups.items():
            Vf = np.column_stack(cols_f)
            val = sum(float(np.sum(np.abs(Vf.conj().T @ Sdiff[a] @ Vi)**2)) for a in range(3))
            val /= (2 * Ii + 1)
            if val > 1e-12:
                traces[(Ii, If)] = val
    return traces


def module3_molecular_rates(mod1):
    banner("MODULE 3: Molecular Rovibrational Solver & Complete Decay Budgets")

    # 3a. Exact spin-tensor traces for s=1/2 (1H2) and s=1 (14N2)
    T_half = compute_spin_traces(0.5)
    T_one = compute_spin_traces(1.0)
    assert abs(T_half[(0, 1)] - 3.0) < 1e-12
    assert abs(T_one[(0, 1)] - 8.0) < 1e-12
    assert abs(T_one[(2, 1)] - 2.0) < 1e-12
    T_one_ortho_avg = (1.0 * T_one[(0, 1)] + 5.0 * T_one[(2, 1)]) / 6.0
    assert abs(T_one_ortho_avg - 3.0) < 1e-12
    print(f"  Exact nuclear spin-tensor traces: s=1/2 T(0->1)={T_half[(0,1)]:.1f}; "
          f"s=1 T(0->1)={T_one[(0,1)]:.1f}, T(2->1)={T_one[(2,1)]:.1f}, ortho avg={T_one_ortho_avg:.1f}")

    # 3b. 14N2 Morse solver (NIST WebBook Huber-Herzberg constants)
    mu_N2_nuc = 0.5 * M_14N_NUC
    mu_N2_atom = 0.5 * M_14N_ATOM
    r_N2, re_N2_au, res_N2 = solve_morse_diatomic(
        mu_N2_nuc, we_cm1=2358.57, wexe_cm1=14.324, re_angstrom=1.097685,
        r_min=1.0, r_max=4.5, N_grid=4000, Js=(0, 1, 2)
    )
    E0_N2, p0_N2 = res_N2[0]
    E1_N2, p1_N2 = res_N2[1]
    E2_N2, p2_N2 = res_N2[2]

    # ExoMol TRINITY exact spectroscopic benchmarks (Clark-Brown, Yurchenko & Tennyson 2026)
    nu_N2_S0_tri = 11.937345      # cm^-1: (0,2)->(0,0)
    nu_N2_10_00_tri = 2329.911569 # cm^-1: (1,0)->(0,0)
    nu_N2_O2_tri = 2317.974224    # cm^-1: (1,0)->(0,2)
    nu_N2_10_01_tri = 2329.911569 - 3.979161  # cm^-1: (1,0)->(0,1)
    nu_N2_10_S0_tri = 2341.744682 # cm^-1: (1,2)->(0,0)
    AE2_N2_S0_tri = 6.8122e-18    # s^-1
    AE2_N2_O2_tri = 2.5223e-8     # s^-1
    AE2_N2_10_S0_tri = 5.4303e-9  # s^-1

    dE_N2_S0_morse = E2_N2[0] - E0_N2[0]
    dE_N2_O2_morse = E0_N2[1] - E2_N2[0]
    err_N2_S0 = abs(dE_N2_S0_morse / nu_N2_S0_tri - 1.0)
    err_N2_O2 = abs(dE_N2_O2_morse / nu_N2_O2_tri - 1.0)
    assert err_N2_S0 < 5e-4, f"14N2 S(0) Morse error too large: {err_N2_S0}"
    assert err_N2_O2 < 2e-4, f"14N2 O(2) Morse error too large: {err_N2_O2}"

    # 14N2 radial matrix elements
    u00, u10 = p0_N2[:, 0], p0_N2[:, 1]
    u01 = p1_N2[:, 0]
    u02 = p2_N2[:, 0]
    R2_N2_02_00 = float(np.trapezoid(u02 * u00 * r_N2**2, r_N2))
    R2_N2_10_02 = float(np.trapezoid(u10 * u02 * r_N2**2, r_N2))
    R2_N2_10_00 = float(np.trapezoid(u10 * u00 * r_N2**2, r_N2))
    ov_N2_10_02 = float(np.trapezoid(u10 * u02, r_N2))
    dr_N2_10_00 = float(np.trapezoid(u10 * u00 * (r_N2 - re_N2_au), r_N2))
    dr_N2_10_02 = float(np.trapezoid(u10 * u02 * (r_N2 - re_N2_au), r_N2))
    R_N2_10_01 = float(np.trapezoid(u10 * u01 * r_N2, r_N2))

    # Extract |Theta| directly from ExoMol TRINITY A_E2 and cross-check Herman-Wallis O(2)/S(0) ratio!
    def theta_from_AE2(AE2, nu_cm1, S_ang):
        w = nu_cm1 * CM1_TO_RADS
        return math.sqrt(AE2 / ((ALPHA * w**5 / (10.0 * C**4)) * S_ang * (A_0**4)))

    Theta_N2_00 = theta_from_AE2(AE2_N2_S0_tri, nu_N2_S0_tri, S_quad_angular(2, 0))
    Theta_N2_10_02 = theta_from_AE2(AE2_N2_O2_tri, nu_N2_O2_tri, S_quad_angular(0, 2))
    Theta_N2_12_00 = theta_from_AE2(AE2_N2_10_S0_tri, nu_N2_10_S0_tri, S_quad_angular(2, 0))
    ratio_HW_tri = Theta_N2_10_02 / Theta_N2_12_00
    # Predict Herman-Wallis splitting from Morse overlap using Theta_e = -Theta_N2_00, Theta'_e from mean
    Theta_p_est = 0.5 * (Theta_N2_10_02 + Theta_N2_12_00) / dr_N2_10_02
    ratio_HW_morse = (
        (-Theta_N2_00 * ov_N2_10_02 + Theta_p_est * dr_N2_10_02)
        / (+Theta_N2_00 * ov_N2_10_02 + Theta_p_est * dr_N2_10_02)
    )
    assert abs(ratio_HW_morse / ratio_HW_tri - 1.0) < 5e-4
    print(f"  14N2 Morse vs TRINITY: E(1-0 O(2)) = {dE_N2_O2_morse:.4f} vs {nu_N2_O2_tri:.4f} cm^-1 "
          f"({100*err_N2_O2:.4f}%)")
    print(f"  14N2 Herman-Wallis O(2)/S(0) amplitude ratio: Morse = {ratio_HW_morse:.5f} vs "
          f"TRINITY = {ratio_HW_tri:.5f} ({100*abs(ratio_HW_morse/ratio_HW_tri-1):.3f}%)")

    # 3c. 1H2 Morse solver cross-checked against embedded exact ab initio Raj et al. (2018) integrals
    mu_H2_nuc = 0.5 * M_P
    mu_H2_atom = 0.5 * M_1H_ATOM
    r_H2, re_H2_au, res_H2 = solve_morse_diatomic(
        mu_H2_nuc, we_cm1=4401.21, wexe_cm1=121.33, re_angstrom=0.74144,
        r_min=0.3, r_max=5.5, N_grid=4000, Js=(0, 1, 2)
    )
    E0_H2, p0_H2 = res_H2[0]
    E1_H2, p1_H2 = res_H2[1]
    E2_H2, p2_H2 = res_H2[2]
    R2_H2_02_00_morse = float(np.trapezoid(p2_H2[:, 0] * p0_H2[:, 0] * r_H2**2, r_H2))
    R2_H2_10_02_morse = float(np.trapezoid(p0_H2[:, 1] * p2_H2[:, 0] * r_H2**2, r_H2))
    R_H2_10_01_morse = float(np.trapezoid(p0_H2[:, 1] * p1_H2[:, 0] * r_H2, r_H2))
    R_H2_02_01_morse = float(np.trapezoid(p2_H2[:, 0] * p1_H2[:, 0] * r_H2, r_H2))

    # Exact ab initio H2 matrix elements from Raj, Hamaguchi & Witek (2018) wavefunctions & polarizability
    R2_H2_02_00_ab = 2.13612260   # a0^2
    R2_H2_10_02_ab = 0.53758483   # a0^2 (magnitude; positive lobe convention)
    a_iso_H2_10_00 = 0.73943965   # a0^3
    a_ani_H2_10_02 = 0.65604713   # a0^3
    a_ani_H2_02_00 = 2.04255882   # a0^3

    err_H2_R2_S0 = abs(R2_H2_02_00_morse / R2_H2_02_00_ab - 1.0)
    err_H2_R2_O2 = abs(R2_H2_10_02_morse / R2_H2_10_02_ab - 1.0)
    assert err_H2_R2_S0 < 0.010, f"H2 S(0) Morse vs ab initio mismatch: {err_H2_R2_S0}"
    assert err_H2_R2_O2 < 0.020, f"H2 O(2) Morse vs ab initio mismatch: {err_H2_R2_O2}"
    print(f"  1H2 Morse vs Raj et al. (2018) ab initio: "
          f"<0,2|R^2|0,0> = {R2_H2_02_00_morse:.4f} vs {R2_H2_02_00_ab:.4f} a0^2 ({100*err_H2_R2_S0:.2f}%); "
          f"<1,0|R^2|0,2> = {R2_H2_10_02_morse:.4f} vs {R2_H2_10_02_ab:.4f} a0^2 ({100*err_H2_R2_O2:.2f}%)")

    # ExoMol RACPPK / Roueff et al. (2019) H2 constants
    nu_H2_S0 = 354.373104
    nu_H2_10_00 = 4161.166096
    nu_H2_O2 = 3806.792992
    nu_H2_02_01 = 354.373104 - 118.486787
    nu_H2_10_01 = 4161.166096 - 118.486787
    AE2_H2_S0 = 2.943e-11
    AE2_H2_O2 = 8.532e-7
    Theta_H2_S0 = theta_from_AE2(AE2_H2_S0, nu_H2_S0, S_quad_angular(2, 0))
    Theta_H2_O2 = theta_from_AE2(AE2_H2_O2, nu_H2_O2, S_quad_angular(0, 2))

    # 3d. Compute A_g (nuclear-only & exact BO), A_E2, B_g, A_2E1, A_E4, A_grad for all 4 transitions
    def Ag_calc(nu_cm1, S_ang, mu_nuc, mu_atom, R2_au, Theta_signed_au):
        w = nu_cm1 * CM1_TO_RADS
        pref = (2.0 * G_NEWTON * w**5) / (5.0 * HBAR * C**5) * S_ang * (A_0**4)
        Ag_nuc = pref * (mu_nuc * R2_au)**2
        Ag_BO = pref * (mu_atom * R2_au - M_E * Theta_signed_au)**2
        return Ag_nuc, Ag_BO

    # Harmonic reference for 1-0 O(2): A_g^harm = 8 G I_e w^5 / (15 c^5 w_e)
    Ie_N2 = mu_N2_nuc * (re_N2_au * A_0)**2
    Ag_N2_O2_harm = (8.0 * G_NEWTON * Ie_N2 * (nu_N2_O2_tri * CM1_TO_RADS)**5) / (
        15.0 * C**5 * (2358.57 * CM1_TO_RADS)
    )
    Ie_H2 = mu_H2_nuc * (re_H2_au * A_0)**2
    Ag_H2_O2_harm = (8.0 * G_NEWTON * Ie_H2 * (nu_H2_O2 * CM1_TO_RADS)**5) / (
        15.0 * C**5 * (4401.21 * CM1_TO_RADS)
    )
    # Rigid-rotor reference for H2 0-0 S(0) (Issue #11937): A_g^RR = 12 G hbar w^3 / (25 c^5)
    Ag_H2_S0_11937 = (12.0 * G_NEWTON * HBAR * (nu_H2_S0 * CM1_TO_RADS)**3) / (25.0 * C**5)

    # Exact nuclear + BO graviton rates
    Ag_N2_O2_nuc, Ag_N2_O2 = Ag_calc(nu_N2_O2_tri, 2.0/3.0,  mu_N2_nuc, mu_N2_atom, R2_N2_10_02, +Theta_N2_10_02)
    Ag_N2_S0_nuc, Ag_N2_S0 = Ag_calc(nu_N2_S0_tri, 2.0/15.0, mu_N2_nuc, mu_N2_atom, R2_N2_02_00, -Theta_N2_00)
    Ag_H2_O2_nuc, Ag_H2_O2 = Ag_calc(nu_H2_O2,     2.0/3.0,  mu_H2_nuc, mu_H2_atom, R2_H2_10_02_ab, +Theta_H2_O2)
    Ag_H2_S0_nuc, Ag_H2_S0 = Ag_calc(nu_H2_S0,     2.0/15.0, mu_H2_nuc, mu_H2_atom, R2_H2_02_00_ab, +Theta_H2_S0)

    # Two-photon (2E1) rates:
    #   A_2E1^iso   = [1 / (105 pi c^6)] * (a_iso * a0^3)^2 * w^7        (0+ -> 0+)
    #   A_2E1^aniso = [S(Ji->Jf) / (315 pi c^6)] * (a_ani * a0^3)^2 * w^7
    # 14N2 polarizability derivatives from Goger et al. (2026) Table 4:
    #   d_R alpha_iso = 5.652 a0^2, d_R Delta_alpha = 6.738 a0^2
    # 14N2 static anisotropy from van Gisbergen et al. (1996) Table VI: Delta_alpha_e = 4.45 a0^3
    a_iso_N2_10_00 = 5.652 * dr_N2_10_00
    a_ani_N2_10_02 = 6.738 * dr_N2_10_02 + 4.45 * ov_N2_10_02
    A2E1_N2_iso = (1.0 / (105.0 * math.pi * C**6)) * (a_iso_N2_10_00 * A_0**3)**2 * (nu_N2_10_00_tri * CM1_TO_RADS)**7
    A2E1_N2_ani = (2.0 / (945.0 * math.pi * C**6)) * (a_ani_N2_10_02 * A_0**3)**2 * (nu_N2_O2_tri * CM1_TO_RADS)**7
    A2E1_N2_O2_tot = A2E1_N2_iso + A2E1_N2_ani
    A2E1_N2_S0 = (2.0 / (4725.0 * math.pi * C**6)) * (4.45 * A_0**3)**2 * (nu_N2_S0_tri * CM1_TO_RADS)**7

    A2E1_H2_iso = (1.0 / (105.0 * math.pi * C**6)) * (a_iso_H2_10_00 * A_0**3)**2 * (nu_H2_10_00 * CM1_TO_RADS)**7
    A2E1_H2_ani = (2.0 / (945.0 * math.pi * C**6)) * (a_ani_H2_10_02 * A_0**3)**2 * (nu_H2_O2 * CM1_TO_RADS)**7
    A2E1_H2_O2_tot = A2E1_H2_iso + A2E1_H2_ani
    A2E1_H2_S0 = (2.0 / (4725.0 * math.pi * C**6)) * (a_ani_H2_02_00 * A_0**3)**2 * (nu_H2_S0 * CM1_TO_RADS)**7

    # E4 hexadecapole order-of-magnitude check for 14N2 (1,0) -> (0,4):
    # General 2^l-pole electric spontaneous emission rate (in terms of C^(l)_m = sqrt(4pi/(2l+1)) Y_lm):
    #   A_El = [2 (l+1) (2l+1) / (l * ((2l+1)!!)^2)] * (alpha w^(2l+1) / c^(2l)) * sum_{Mf,m} |<f|Q^(C)_{lm}|i>|^2
    def mult_prefactor(ell: int) -> float:
        dfact = 1
        for k in range(1, 2 * ell + 2, 2):
            dfact *= k
        return (2.0 * (ell + 1) * (2 * ell + 1)) / (ell * (dfact**2))

    # Verify general multipole prefactor at l=1 (E1: 4/3) and l=2 (E2: 1/15, giving (1/15)*(3/2) = 1/10 with S_quad)
    assert abs(mult_prefactor(1) - 4.0 / 3.0) < 1e-15
    assert abs(mult_prefactor(2) * 1.5 - 1.0 / 10.0) < 1e-15
    # For l=4 (0 -> 4), sum_m |<4m|C^(4)_m|00>|^2 = 1; taking representative Phi'_e ~ 10 e a0^3 => Phi_01 ~ 0.61 e a0^4:
    nu_N2_10_04 = 2329.911569 - 39.789541  # cm^-1 (TRINITY E(0,4) = 39.789541 cm^-1)
    w_N2_E4 = nu_N2_10_04 * CM1_TO_RADS
    Phi_01_au = 10.0 * dr_N2_10_00  # e a0^4 (representative scale)
    AE4_N2 = mult_prefactor(4) * (ALPHA * w_N2_E4**9 / C**8) * (Phi_01_au * A_0**4)**2

    # Nuclear-spin-gradient ortho<->para decay:
    # A_grad = [mu0 / (4 pi hbar c^5)] * (1/9) * w^5 * (g_N mu_N)^2 * L(Ji->Jf) * |<vf Jf|R|vi Ji>|^2 * T_spin
    def A_grad(nu_cm1, g_N, L_rot, R_au, T_spin):
        w = nu_cm1 * CM1_TO_RADS
        return (MU_0 / (4.0 * math.pi * HBAR * C**5)) * (1.0 / 9.0) * (w**5) * (
            (g_N * MU_N)**2
        ) * L_rot * ((R_au * A_0)**2) * T_spin

    Agrad_N2_I0 = A_grad(nu_N2_10_01_tri, G_14N, 1.0, R_N2_10_01, T_one[(0, 1)])
    Agrad_N2_I2 = A_grad(nu_N2_10_01_tri, G_14N, 1.0, R_N2_10_01, T_one[(2, 1)])
    Agrad_N2_avg = (Agrad_N2_I0 + 5.0 * Agrad_N2_I2) / 6.0
    R_N2_02_01 = float(np.trapezoid(u02 * u01 * r_N2, r_N2))
    nu_N2_02_01_tri = 11.937345 - 3.979161
    Agrad_N2_S0_avg = A_grad(nu_N2_02_01_tri, G_14N, 2.0/5.0, R_N2_02_01, T_one_ortho_avg)
    Agrad_H2_10_01 = A_grad(nu_H2_10_01, G_PROTON, 1.0, R_H2_10_01_morse, T_half[(0, 1)])
    Agrad_H2_02_01_morse = A_grad(nu_H2_02_01, G_PROTON, 2.0/5.0, R_H2_02_01_morse, T_half[(0, 1)])
    # Cross-check #11937 rigid-rotor R_eff = sqrt(3 hbar / (mu w))
    R_eff_11937_au = math.sqrt(3.0 * HBAR / (mu_H2_nuc * nu_H2_S0 * CM1_TO_RADS)) / A_0
    Agrad_H2_02_01_11937 = A_grad(nu_H2_02_01, G_PROTON, 2.0/5.0, R_eff_11937_au, T_half[(0, 1)])
    assert abs(Agrad_H2_02_01_11937 / 4.11e-20 - 1.0) < 0.015

    # Summary print & assertions
    print("\n  Complete spontaneous decay table (BO = nuclear + exact electronic mass quadrupole):")
    summary = [
        ("14N2 1-0 O(2) [PRIMARY]", nu_N2_O2_tri, Ag_N2_O2, Ag_N2_O2_nuc, AE2_N2_O2_tri, A2E1_N2_O2_tot, Agrad_N2_avg),
        ("1H2  1-0 O(2) [LUM PEAK]", nu_H2_O2,    Ag_H2_O2, Ag_H2_O2_nuc, AE2_H2_O2,     A2E1_H2_O2_tot, Agrad_H2_10_01),
        ("14N2 0-0 S(0) [ROT N2]",  nu_N2_S0_tri, Ag_N2_S0, Ag_N2_S0_nuc, AE2_N2_S0_tri, A2E1_N2_S0,     Agrad_N2_S0_avg),
        ("1H2  0-0 S(0) [#11937+]", nu_H2_S0,     Ag_H2_S0, Ag_H2_S0_nuc, AE2_H2_S0,     A2E1_H2_S0,     Agrad_H2_02_01_morse),
    ]
    for name, nu, ag, agn, ae2, a2e1, agrad in summary:
        bg = ag / ae2
        print(f"    {name:24s} ({nu:9.3f} cm^-1): A_g(BO)={ag:.4e} (nuc={agn:.4e}), "
              f"A_E2={ae2:.4e}, B_g={bg:.4e}, A_2E1={a2e1:.3e}, A_grad={agrad:.3e}")

    # Key comparative improvement ratios
    gain_Ag_vs_11937 = Ag_N2_O2 / Ag_H2_S0_11937
    gain_Bg_vs_11937 = (Ag_N2_O2 / AE2_N2_O2_tri) / (Ag_H2_S0_11937 / AE2_H2_S0)
    gain_Bg_vs_elec = (Ag_N2_O2 / AE2_N2_O2_tri) / mod1["R_e"]
    vib_corr_11937_pct = 100.0 * (Ag_H2_S0 / Ag_H2_S0_11937 - 1.0)
    anharm_N2_pct = 100.0 * (Ag_N2_O2_nuc / Ag_N2_O2_harm - 1.0)
    anharm_H2_pct = 100.0 * (Ag_H2_O2_nuc / Ag_H2_O2_harm - 1.0)

    print(f"\n  Key physical milestones:")
    print(f"    14N2 1-0 O(2) A_g gain vs #11937 (4.149e-46) : {gain_Ag_vs_11937:.3e}x")
    print(f"    14N2 1-0 O(2) B_g gain vs #11937 (1.410e-35) : {gain_Bg_vs_11937:.2f}x")
    print(f"    14N2 1-0 O(2) B_g gain vs electronic ceiling : {gain_Bg_vs_elec:.3e}x")
    print(f"    14N2 1-0 O(2) tau_g                          : {1.0/(Ag_N2_O2*YR_S):.3e} yr")
    print(f"    14N2 1-0 O(2) A_2E1 breakdown                : iso={A2E1_N2_iso:.4e}, aniso={A2E1_N2_ani:.4e}, tot={A2E1_N2_O2_tot:.4e} s^-1")
    print(f"    14N2 1-0 O(2) A_g / A_2E1 (E2->0 floor)      : {Ag_N2_O2/A2E1_N2_O2_tot:.3e}")
    print(f"    14N2 1-0 O(2) A_E4 (Phi'_e~10 a.u.)          : {AE4_N2:.2e} s^-1")
    print(f"    14N2 1-0->0,1 A_grad (I=0, I=2, ortho avg)   : {Agrad_N2_I0:.3e}, {Agrad_N2_I2:.3e}, {Agrad_N2_avg:.3e} s^-1")
    print(f"    1H2  1-0 O(2) A_g gain vs #11937             : {Ag_H2_O2/Ag_H2_S0_11937:.1f}x")
    print(f"    1H2  1-0 O(2) A_2E1 breakdown                : iso={A2E1_H2_iso:.4e}, aniso={A2E1_H2_ani:.4e}, tot={A2E1_H2_O2_tot:.4e} s^-1")
    print(f"    1H2  0-0 S(0) vib+BO refinement of #11937    : +{vib_corr_11937_pct:.2f}% ({Ag_H2_S0:.4e} vs {Ag_H2_S0_11937:.4e} s^-1)")
    print(f"    Anharmonic+HW enhancements over harmonic     : 14N2 +{anharm_N2_pct:.2f}%, 1H2 +{anharm_H2_pct:.2f}%")

    assert gain_Ag_vs_11937 > 1.8e5
    assert gain_Bg_vs_11937 > 210.0
    assert gain_Bg_vs_elec > 3.1e9
    assert 11.0 < vib_corr_11937_pct < 12.0

    return {
        "N2_O2": dict(nu=nu_N2_O2_tri, E_u=nu_N2_10_00_tri, Ag=Ag_N2_O2, AE2=AE2_N2_O2_tri,
                      A2E1=A2E1_N2_O2_tot, A2E1_iso=A2E1_N2_iso, A2E1_ani=A2E1_N2_ani,
                      Agrad=Agrad_N2_avg, AE4=AE4_N2),
        "N2_S0": dict(nu=nu_N2_S0_tri, E_u=nu_N2_S0_tri, Ag=Ag_N2_S0, AE2=AE2_N2_S0_tri, A2E1=A2E1_N2_S0),
        "H2_O2": dict(nu=nu_H2_O2, E_u=nu_H2_10_00, Ag=Ag_H2_O2, AE2=AE2_H2_O2,
                      A2E1=A2E1_H2_O2_tot, A2E1_iso=A2E1_H2_iso, A2E1_ani=A2E1_H2_ani, Agrad=Agrad_H2_10_01),
        "H2_S0": dict(nu=nu_H2_S0, E_u=nu_H2_S0, Ag=Ag_H2_S0, Ag_11937=Ag_H2_S0_11937,
                      AE2=AE2_H2_S0, A2E1=A2E1_H2_S0, Agrad=Agrad_H2_02_01_morse),
    }


# =============================================================================
# MODULE 4: Collisional Quenching, Astrophysical Equilibrium & Indirect Bounds
# =============================================================================
def k10_millikan_white(T: float, mu_red_amu: float, theta_v: float) -> float:
    """
    Millikan & White (1963) empirical V-T relaxation rate k_10(T) in cm^3 s^-1.
    p*tau_v [atm s] = exp[ A * (T^(-1/3) - 0.015 mu^(1/4)) - 18.42 ],
    with A = 1.16e-3 * mu^(1/2) * theta_v^(4/3),
    and k_10 = k_B T / (p*tau_v [Pa s] * (1 - exp(-theta_v/T))).
    """
    A_mw = 1.16e-3 * math.sqrt(mu_red_amu) * (theta_v ** (4.0 / 3.0))
    ptau_atm_s = math.exp(A_mw * (T ** (-1.0 / 3.0) - 0.015 * (mu_red_amu ** 0.25)) - 18.42)
    ptau_Pa_s = ptau_atm_s * 101325.0
    k10_m3_s = (K_B * T) / (ptau_Pa_s * (1.0 - math.exp(-theta_v / T)))
    return k10_m3_s * 1e6  # cm^3 s^-1


def k10_torres2025_N2N2(T: float, theta_v: float = 3352.2) -> float:
    """
    Torres et al. (2025), arXiv:2506.20521, Eq. (eq:two_slope_fit_again) & Table 4:
    DMS ab initio Landau-Teller fit for N2-N2:
      m_low = 221.0, n_low = -24.83, m_high = 33.30, n_high = -17.31.
    """
    ptau_atm_s = math.exp(221.0 * T ** (-1.0 / 3.0) - 24.83) + math.exp(33.30 * T ** (-1.0 / 3.0) - 17.31)
    ptau_Pa_s = ptau_atm_s * 101325.0
    k10_m3_s = (K_B * T) / (ptau_Pa_s * (1.0 - math.exp(-theta_v / T)))
    return k10_m3_s * 1e6  # cm^3 s^-1


def rotational_partition_fraction(T: float, B_cm1: float, g_even: float, g_odd: float, J_max: int = 120):
    """Exact rigid-rotor nuclear-spin-weighted rotational partition function and f(J=0|v)."""
    Z = 0.0
    for J in range(J_max + 1):
        g_ns = g_even if (J % 2 == 0) else g_odd
        Z += g_ns * (2 * J + 1) * math.exp(-B_cm1 * J * (J + 1) * CM1_TO_K / T)
    return g_even / Z, Z


def module4_astrophysics(rates):
    banner("MODULE 4: Collisional Quenching, Astrophysical Equilibrium & Indirect Audit")

    # 4a. Cross-check Millikan-White vs Torres et al. (2025) DMS fit for N2-N2
    theta_v_N2 = rates["N2_O2"]["E_u"] * CM1_TO_K  # 3352.2 K
    m_N2_amu = 28.006148
    m_H2_amu = 2.015650
    mu_N2N2 = 0.5 * m_N2_amu  # 14.003074 amu (reduced mass of N2 + N2 pair)
    mu_N2H2 = (m_N2_amu * m_H2_amu) / (m_N2_amu + m_H2_amu)  # 1.8803 amu
    print("  N2-N2 vibrational relaxation cross-check (Millikan-White vs Torres et al. 2025 DMS):")
    for T in [1000.0, 2000.0, 3000.0]:
        k_mw = k10_millikan_white(T, mu_N2N2, theta_v_N2)
        k_dms = k10_torres2025_N2N2(T, theta_v_N2)
        k_n2h2 = k10_millikan_white(T, mu_N2H2, theta_v_N2)
        ratio = k_dms / k_mw
        print(f"    T = {T:5.0f} K: N2-N2 MW={k_mw:.3e}, DMS={k_dms:.3e} cm^3/s (DMS/MW={ratio:.2f}); "
              f"N2-H2 MW={k_n2h2:.3e} cm^3/s")
        assert 0.5 < ratio < 2.0

    # 4b. Orion-Bar-inspired warm PDR / shocked molecular cloud benchmark
    # Anchored to Van De Putte et al. (2024, PDRs4All VIII, Table 2: d = 414 pc, n ~ 10^4-10^6 cm^-3)
    # and Le Gal et al. (2014, Table 2: gas-phase N/H = 6.4e-5 => max N2/H2 = 6.4e-5).
    M_cloud_H2 = 100.0 * M_SUN
    N_H2_cloud = M_cloud_H2 / (2.0 * M_1H_ATOM)
    x_N2 = 6.4e-5
    N_N2_cloud = x_N2 * N_H2_cloud
    d_orion = 414.0 * PC_M
    dv_kms = 3.0e3  # m s^-1 FWHM line width
    R_chem = 1.0e-13  # s^-1 representative chemical/photodissociation turnover
    T_CMB = 2.725     # K
    A_tel = 10.0      # m^2 optimistic collecting area
    t_int = YR_S      # 1 yr integration

    # Exact rotational J=0 fractions in thermal equilibrium at T=1000 K and 2000 K
    # 14N2: B_1 = 1.981 cm^-1, nuclear spin weights even J: 6 (ortho), odd J: 3 (para)
    # 1H2:  B_1 = 59.32 cm^-1, nuclear spin weights even J: 1 (para), odd J: 3 (ortho)
    fJ0_N2_1000, Z_N2_1000 = rotational_partition_fraction(1000.0, 1.981, 6.0, 3.0)
    fJ0_H2_1000, Z_H2_1000 = rotational_partition_fraction(1000.0, 59.32, 1.0, 3.0)
    fJ0_H2_2000, Z_H2_2000 = rotational_partition_fraction(2000.0, 59.32, 1.0, 3.0)
    print(f"\n  Exact rotational ground fractions f(J=0|v=1):")
    print(f"    14N2 (1000 K): f(J=0) = {fJ0_N2_1000:.5f} (Z_rot = {Z_N2_1000:.2f})")
    print(f"    1H2  (1000 K): f(J=0) = {fJ0_H2_1000:.5f} (Z_rot = {Z_H2_1000:.2f})")
    print(f"    1H2  (2000 K): f(J=0) = {fJ0_H2_2000:.5f} (Z_rot = {Z_H2_2000:.2f})")

    # CMB photon occupation n_gamma(nu, T_CMB)
    def n_cmb(nu_cm1):
        x = nu_cm1 * CM1_TO_K / T_CMB
        return 0.0 if x > 700.0 else 1.0 / math.expm1(x)

    # Helper to compute full cloud statistical equilibrium, optical depth, L_g, photon flux, shot noise
    def eval_cloud(label, N_mol, n_H2_cm3, T, nu_cm1, E_u_cm1, E_02_cm1, AE2, Ag, k10, f_J0, d_m):
        theta_v = E_u_cm1 * CM1_TO_K
        C_down = n_H2_cm3 * k10
        C_up = C_down * math.exp(-theta_v / T)
        n_bg = n_cmb(nu_cm1)
        # Vibrational v=1 population fraction (all J in v=1 share nearly the same total v=1->0 E2 rate
        # by the exact rotational sum rule sum_Jf S(J->Jf) = 2/3!)
        denom_with_g = C_down + AE2 * (1.0 + n_bg) + Ag + R_chem
        f_v1 = (C_up + AE2 * n_bg) / (denom_with_g + C_up + AE2 * n_bg)
        f_10 = f_v1 * f_J0  # population in specific (v=1, J=0) level

        # Fractional photon-line deficit delta_spec = (L_E2(no g) - L_E2(with g)) / L_E2(no g)
        delta_spec = (1.0 - f_v1) * Ag / denom_with_g

        # Single-line (1,0)->(0,2) and sum-rule v=1->0 band luminosities
        E_line = nu_cm1 * CM1_TO_J
        L_g_line = N_mol * f_10 * Ag * E_line
        L_g_band = N_mol * f_v1 * Ag * E_line
        L_E2_line = N_mol * f_10 * AE2 * E_line
        Ndot_E2_line = N_mol * f_10 * AE2

        # Optical depth of uniform sphere of mass M_cloud_H2 at density n_H2_cm3
        V_m3 = N_H2_cloud / (n_H2_cm3 * 1e6)
        R_cloud = (3.0 * V_m3 / (4.0 * math.pi)) ** (1.0 / 3.0)
        N_col_mol = N_mol / (math.pi * R_cloud**2)  # mean column density (m^-2)
        lam = 1.0 / (nu_cm1 * 100.0)
        # Exact thermal lower-level (0,2) fraction: f(0,2) = (1 - f_v1) * 5 * f_J0 * exp(-E_02 / (k_B T))
        # (since (0,2) and (0,0) share the same nuclear spin symmetry g_even, and g_rot = 2J+1 = 5)
        f_02 = (1.0 - f_v1) * 5.0 * f_J0 * math.exp(-E_02_cm1 * CM1_TO_K / T)
        tau_line = (AE2 * lam**3 / (8.0 * math.pi * dv_kms)) * N_col_mol * ((1.0 / 5.0) * f_02 - f_10)

        # Detected E2 photons at distance d_m in A_tel over t_int
        N_det = (Ndot_E2_line / (4.0 * math.pi * d_m**2)) * A_tel * t_int
        shot_noise = 1.0 / math.sqrt(N_det) if N_det > 0 else float("inf")
        N_phot_req = 1.0 / (delta_spec**2)
        gap_orders = math.log10(shot_noise / delta_spec)

        return dict(
            label=label, n=n_H2_cm3, T=T, C_down=C_down, f_v1=f_v1, f_10=f_10,
            tau=tau_line, L_g_line=L_g_line, L_g_band=L_g_band, L_E2_line=L_E2_line,
            N_det=N_det, shot_noise=shot_noise, delta_spec=delta_spec,
            N_phot_req=N_phot_req, gap_orders=gap_orders, R_cloud_pc=R_cloud / PC_M,
        )

    # Collisional rate coefficients at 1000 K and 2000 K:
    # 14N2 + H2 (Millikan-White): k10(1000 K) ~ 4.18e-15 cm^3/s
    k10_N2_1000 = k10_millikan_white(1000.0, mu_N2H2, theta_v_N2)
    # 1H2(v=1,j=0) from Jozwiak et al. (2024, arXiv:2311.09890, Fig. 6):
    #   at 1000 K: k10(p-H2) ~ 7e-16 cm^3/s, k10(H) ~ 1e-11 cm^3/s -> for 5% atomic H in PDR, k_eff ~ 5e-13 cm^3/s
    #   at 2000 K (shock): k10(H2) ~ 3e-14 cm^3/s, k10(H) ~ 5e-11 cm^3/s -> for 5% H, k_eff ~ 2.5e-12 cm^3/s
    k10_H2_PDR_1000 = 5.0e-13
    k10_H2_shock_2000 = 2.5e-12

    print("\n  Orion-Bar-inspired 100 M_sun cloud (d = 414 pc, dv = 3 km/s, A_tel = 10 m^2, t = 1 yr):")
    cloud_res = {}
    for n_dens in [1e2, 1e4, 1e6]:
        r_n2 = eval_cloud(f"14N2 1-0 O(2) n=1e{int(math.log10(n_dens))}", N_N2_cloud, n_dens, 1000.0,
                          rates["N2_O2"]["nu"], rates["N2_O2"]["E_u"], rates["N2_S0"]["nu"],
                          rates["N2_O2"]["AE2"], rates["N2_O2"]["Ag"],
                          k10_N2_1000, fJ0_N2_1000, d_orion)
        cloud_res[f"N2_n{int(math.log10(n_dens))}"] = r_n2
        assert r_n2["tau"] < 1e-5, f"N2 not optically thin: tau={r_n2['tau']}"
        print(f"    {r_n2['label']:22s}: f_v1={r_n2['f_v1']:.3e}, tau={r_n2['tau']:.2e}, "
              f"L_g(line)={r_n2['L_g_line']:.3e} W, L_g(band)={r_n2['L_g_band']:.3e} W, "
              f"delta={r_n2['delta_spec']:.2e}, shot={r_n2['shot_noise']:.2e} (gap {r_n2['gap_orders']:.1f} dex)")

    r_h2_pdr = eval_cloud("1H2 1-0 O(2) PDR 1000K", N_H2_cloud, 1e4, 1000.0,
                          rates["H2_O2"]["nu"], rates["H2_O2"]["E_u"], rates["H2_S0"]["nu"],
                          rates["H2_O2"]["AE2"], rates["H2_O2"]["Ag"],
                          k10_H2_PDR_1000, fJ0_H2_1000, d_orion)
    r_h2_shock = eval_cloud("1H2 1-0 O(2) Shk 2000K", N_H2_cloud, 1e6, 2000.0,
                            rates["H2_O2"]["nu"], rates["H2_O2"]["E_u"], rates["H2_S0"]["nu"],
                            rates["H2_O2"]["AE2"], rates["H2_O2"]["Ag"],
                            k10_H2_shock_2000, fJ0_H2_2000, d_orion)
    cloud_res["H2_PDR"] = r_h2_pdr
    cloud_res["H2_shock"] = r_h2_shock
    assert r_h2_pdr["tau"] < 1e-2
    assert r_h2_shock["tau"] < 1.0  # optically thin even at 10^6 cm^-3 shock!
    for r in [r_h2_pdr, r_h2_shock]:
        print(f"    {r['label']:22s}: f_v1={r['f_v1']:.3e}, tau={r['tau']:.2e}, "
              f"L_g(line)={r['L_g_line']:.3e} W, L_g(band)={r['L_g_band']:.3e} W, "
              f"delta={r['delta_spec']:.2e}, shot={r['shot_noise']:.2e} (gap {r['gap_orders']:.1f} dex)")

    # Galactic warm H2 envelope benchmark: 10^7 M_sun warm H2 at 1000 K (LTE upper bound), d = 8 kpc
    N_H2_MW = (1e7 * M_SUN) / (2.0 * M_1H_ATOM)
    f_v1_H2_LTE_1000 = 1.0 / (math.exp(rates["H2_O2"]["E_u"] * CM1_TO_K / 1000.0) + 1.0)
    L_g_MW_band = N_H2_MW * f_v1_H2_LTE_1000 * rates["H2_O2"]["Ag"] * (rates["H2_O2"]["nu"] * CM1_TO_J)
    cloud_res["MW_warm_H2"] = dict(L_g_band=L_g_MW_band, d_m=8000.0 * PC_M, nu_cm1=rates["H2_O2"]["nu"])
    print(f"    Milky Way warm H2 (10^7 M_sun, 1000 K LTE, 8 kpc): L_g(band) = {L_g_MW_band:.3e} W")

    # Compare against #11937's 1 M_sun cloud (4.00e-11 W)
    print(f"  Band luminosity gain (100 M_sun 2000K H2 shock vs #11937 4.00e-11 W): "
          f"{r_h2_shock['L_g_band']/4.00e-11:.3e}x")
    assert r_n2["delta_spec"] < 3.1e-33
    assert r_h2_shock["L_g_band"] > 8e7 * 4.00e-11

    return cloud_res


# =============================================================================
# MODULE 5: Direct GW Strain, Graviton Counting & Astrophysical Backgrounds
# =============================================================================
def module5_direct_observability(rates, cloud_res):
    banner("MODULE 5: Direct GW Strain, Dyson Counting & Astrophysical Backgrounds")

    # Relation between GW energy flux F_g = L_g / (4 pi d^2), rms strain h_rms,
    # and characteristic strain h_c for a narrow line of Doppler width df / f = dv / c:
    #   F_g = (c^3 / (16 pi G)) * <hdot_+^2 + hdot_x^2> = (pi c^3 / (4 G)) * f^2 * h_rms^2
    #   => h_rms = sqrt(4 G F_g / (pi c^3 f^2))
    #   For a line spanning fractional bandwidth df/f, power spectral density S_h ~ h_rms^2 / df,
    #   and characteristic strain h_c = sqrt(f S_h) = h_rms * sqrt(f / df) = h_rms * sqrt(c / dv).
    #   (Equivalently, h_c^2 = (4 G / (pi c^3 f^2)) * F_g * (f / df).)
    dv_kms = 3.0e3  # 3 km/s -> f/df = c/dv = 1e5
    sigma_dyson = 4.0 * math.pi**2 * L_PL**2  # Dyson (2012/2013) logarithmic sum rule = 1.03e-68 m^2
    # Dyson's sum rule applies per bound s-state electron; Earth has Z/A ~ 0.5 => N_e ~ M_Earth / (2 m_p)
    N_elec_Earth = M_EARTH / (2.0 * M_P)

    def direct_metrics(name, L_g_W, d_m, nu_cm1, f_over_df):
        f_Hz = nu_cm1 * 100.0 * C
        E_g = H_PLANCK * f_Hz
        F_g_W = L_g_W / (4.0 * math.pi * d_m**2)
        Phi_g = F_g_W / E_g  # gravitons m^-2 s^-1
        h_rms = math.sqrt(4.0 * G_NEWTON * F_g_W / (math.pi * C**3 * f_Hz**2))
        h_c = h_rms * math.sqrt(f_over_df)
        # Upper-bound counting rate in an Earth-mass detector using Dyson's cross section per electron
        rate_earth_yr = Phi_g * N_elec_Earth * sigma_dyson * YR_S
        print(f"    {name:28s}: f={f_Hz:.2e} Hz, L_g={L_g_W:.2e} W, F_g={F_g_W:.2e} W/m^2, "
              f"h_rms={h_rms:.2e}, h_c={h_c:.2e}, N_Earth={rate_earth_yr:.2e}/yr")
        return dict(f_Hz=f_Hz, F_g_W=F_g_W, Phi_g=Phi_g, h_rms=h_rms, h_c=h_c, rate_earth_yr=rate_earth_yr)

    m_n2_line = direct_metrics("14N2 1-0 O(2) (100Msun,line)", cloud_res["N2_n4"]["L_g_line"],
                               414.0 * PC_M, rates["N2_O2"]["nu"], C / dv_kms)
    m_n2_band = direct_metrics("14N2 v=1->0   (100Msun,band)", cloud_res["N2_n4"]["L_g_band"],
                               414.0 * PC_M, rates["N2_O2"]["nu"], C / dv_kms)
    m_h2_pdr = direct_metrics("1H2  v=1->0   (100Msun,PDR)", cloud_res["H2_PDR"]["L_g_band"],
                              414.0 * PC_M, rates["H2_O2"]["nu"], C / dv_kms)
    m_h2_shk = direct_metrics("1H2  v=1->0   (100Msun,2000K)", cloud_res["H2_shock"]["L_g_band"],
                              414.0 * PC_M, rates["H2_O2"]["nu"], C / dv_kms)
    m_mw_h2 = direct_metrics("Milky Way warm H2 (10^7Msun)", cloud_res["MW_warm_H2"]["L_g_band"],
                             8000.0 * PC_M, rates["H2_O2"]["nu"], C / 200e3)  # ~200 km/s Galactic Doppler

    # Benchmark: Sun thermal graviton emission (Garcia-Cely & Ringwald 2024, arXiv:2407.18297):
    # L_{g,Sun} = 1.3e8 W, broadband peak near solar core k_B T ~ 1.3 keV (~3.1e17 Hz, f/df ~ 1) at 1 AU
    m_sun = direct_metrics("Sun thermal (2407.18297)", 1.3e8, AU_M, 1.05e7, 1.0)
    # Cross-check Dyson's classic ~4 gravitons / 5 Gyr in Earth mass from Sun (79 MW -> ~4; 130 MW -> ~6.5)
    N_5Gyr_sun = m_sun["rate_earth_yr"] * 5e9
    print(f"\n  Cross-check Dyson (2012) solar Earth-mass rate (5 Gyr): {N_5Gyr_sun:.1f} gravitons "
          f"(scales to {N_5Gyr_sun*79.0/130.0:.1f} for Weinberg/Dyson 79 MW; Dyson quotes ~4)")
    assert 2.0 < N_5Gyr_sun < 12.0

    # Compare against IAXO projected helioscope strain sensitivity (h_c ~ 1e-29 at 10^18 Hz, 2407.18297)
    h_c_IAXO = 1e-29
    gap_IAXO_shock = math.log10(h_c_IAXO / m_h2_shk["h_c"])
    gap_IAXO_MW = math.log10(h_c_IAXO / m_mw_h2["h_c"])
    gap_Sun_lum = math.log10(1.3e8 / cloud_res["MW_warm_H2"]["L_g_band"])
    print(f"  Gap vs IAXO sensitivity (h_c ~ 1e-29): shock = {gap_IAXO_shock:.1f} dex, MW warm H2 = {gap_IAXO_MW:.1f} dex")
    print(f"  Luminosity deficit of entire Milky Way warm H2 vs the single Sun: {gap_Sun_lum:.1f} dex")
    assert gap_IAXO_shock > 20.0
    assert gap_Sun_lum > 6.0


# =============================================================================
# MODULE 6: Hypothetical E2-Cancelled Ceiling (A_E2 -> 0) & CMB / Collisional Wall
# =============================================================================
def module6_E2_cancelled_obstruction(rates):
    banner("MODULE 6: Hypothetical E2-Cancelled (A_E2 -> 0) Irreducible 2E1 & CMB Wall")

    # 6a. Exact E2-cancelled branching ratios A_g / A_2E1 for our calibrated molecular transitions
    ratio_N2_O2 = rates["N2_O2"]["Ag"] / rates["N2_O2"]["A2E1"]
    ratio_H2_O2 = rates["H2_O2"]["Ag"] / rates["H2_O2"]["A2E1"]
    ratio_N2_S0 = rates["N2_S0"]["Ag"] / rates["N2_S0"]["A2E1"]
    ratio_H2_S0 = rates["H2_S0"]["Ag"] / rates["H2_S0"]["A2E1"]
    print(f"  Irreducible 2E1 floor A_g / A_2E1 (if E2 vanished identically):")
    print(f"    14N2 1-0 O(2) : A_g / A_2E1 = {ratio_N2_O2:.3e}  (min 2E1 photons ~ {1/ratio_N2_O2**2:.2e})")
    print(f"    1H2  1-0 O(2) : A_g / A_2E1 = {ratio_H2_O2:.3e}  (min 2E1 photons ~ {1/ratio_H2_O2**2:.2e})")
    print(f"    14N2 0-0 S(0) : A_g / A_2E1 = {ratio_N2_S0:.3e}  (min 2E1 photons ~ {1/ratio_N2_S0**2:.2e})")
    print(f"    1H2  0-0 S(0) : A_g / A_2E1 = {ratio_H2_S0:.3e}  (min 2E1 photons ~ {1/ratio_H2_S0**2:.2e})")

    # 6b. Rotational E2-cancelled scaling with moment of inertia I:
    # For pure-rotational J=2->0 (omega = 3 hbar / I):
    #   A_g   = (12 G hbar omega^3) / (25 c^5) = (324 G hbar^4) / (25 c^5 I^3)
    #   A_2E1 = [2 / (4725 pi c^6)] * (Delta_alpha * a0^3)^2 * omega^7
    #   => A_g / A_2E1 = [1134 pi G c hbar] / [(Delta_alpha a0^3)^2 omega^4]
    #                  = [14 pi G c / hbar^3] * [I^4 / (Delta_alpha a0^3)^2]
    # Check exact identity on 14N2 0-0 S(0) (with rigid-rotor I = 3 hbar / omega):
    w_N2_S0 = rates["N2_S0"]["nu"] * CM1_TO_RADS
    I_N2 = 3.0 * HBAR / w_N2_S0
    Ag_N2_RR = (12.0 * G_NEWTON * HBAR * w_N2_S0**3) / (25.0 * C**5)
    ratio_analytic = (14.0 * math.pi * G_NEWTON * C / (HBAR**3)) * (I_N2**4 / (4.45 * A_0**3)**2)
    assert abs(ratio_analytic / (Ag_N2_RR / rates["N2_S0"]["A2E1"]) - 1.0) < 1e-12

    # CMB crossover: hbar * omega = 3 hbar^2 / I = k_B T_CMB (T_CMB = 2.725 K)
    T_CMB = 2.725
    I_CMB = 3.0 * HBAR**2 / (K_B * T_CMB)
    I_CMB_amu_a02 = I_CMB / (M_U * A_0**2)
    w_CMB = K_B * T_CMB / HBAR
    Ag_at_CMB = (12.0 * G_NEWTON * HBAR * w_CMB**3) / (25.0 * C**5)
    # Representative polarizability anisotropy for heavy rotor at I = I_CMB (Delta_alpha >= 10 a0^3)
    A2E1_at_CMB = (2.0 / (4725.0 * math.pi * C**6)) * (10.0 * A_0**3)**2 * w_CMB**7
    # Compare with ultra-dilute cosmic/ISM collisional + chemical floor R_env >= 1e-17 s^-1
    # (even in n = 10^-4 cm^-3 IGM with k ~ 10^-11 cm^3/s, C ~ 10^-15 s^-1; Hubble rate H_0 ~ 2.2e-18 s^-1!)
    H_0 = 2.2e-18  # s^-1 (cosmological lifetime floor)
    R_env_min = 1.0e-17  # s^-1 (ultra-dilute ISM/IGM environmental turnover)
    delta_max_at_CMB = Ag_at_CMB / R_env_min
    delta_hubble_at_CMB = Ag_at_CMB / H_0

    print(f"\n  Rotational E2-cancelled CMB & environmental wall (T_CMB = {T_CMB} K):")
    print(f"    CMB crossover I_CMB = 3 hbar^2 / (k_B T_CMB) = {I_CMB_amu_a02:.1f} m_u a0^2 "
          f"(cf. 14N2: {I_N2/(M_U*A_0**2):.2f} m_u a0^2)")
    print(f"    At omega = k_B T_CMB / hbar (nu = {w_CMB/CM1_TO_RADS:.3f} cm^-1): "
          f"A_g = {Ag_at_CMB:.3e} s^-1, A_2E1(Delta_alpha=10) = {A2E1_at_CMB:.3e} s^-1")
    print(f"    Even if A_E2 = 0 and A_2E1 -> 0, Hubble rate H_0 = {H_0:.1e} s^-1 caps "
          f"A_g / H_0 = {delta_hubble_at_CMB:.2e}")
    print(f"    Realistic dilute ISM/IGM floor (R_env = 1e-17 s^-1) caps "
          f"delta_spec <= {delta_max_at_CMB:.2e}")
    assert 180.0 < I_CMB_amu_a02 < 200.0
    assert delta_hubble_at_CMB < 1e-34


def main():
    t0 = time.perf_counter()
    print("PC-2439 Independent Verification Suite")
    print(f"CODATA constants: G={G_NEWTON}, hbar={HBAR}, c={C}, alpha={ALPHA}, a0={A_0:.6e} m, l_Pl={L_PL:.6e} m")

    mod1 = module1_electronic_ceiling()
    module2_angular_and_BO()
    rates = module3_molecular_rates(mod1)
    cloud_res = module4_astrophysics(rates)
    module5_direct_observability(rates, cloud_res)
    module6_E2_cancelled_obstruction(rates)

    dt = time.perf_counter() - t0
    banner(f"ALL CHECKS AND ASSERTIONS PASSED (runtime: {dt:.2f} s)")


if __name__ == "__main__":
    main()
