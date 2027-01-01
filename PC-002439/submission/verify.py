#!/usr/bin/env python3
"""
Independent self-contained verification script for Physics Commons PC-2439:
  "Photon-suppressed atomic or molecular transitions for observable
   astrophysical graviton emission"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network,
no external data files). Runs in < 5 seconds.

Modules verified:
  1. Known electronic quadrupole graviton-to-photon ratio A_g / A_E2 = 4 G m_e^2 / (alpha hbar c),
     exact reconciliation of the factor of 2 relative to Halpern & Laurent (1964)
     as reported in Fontana (arXiv:cond-mat/0208276 Sec. 2; arXiv:physics/0110042 Eq. 11)
     via Gauss-Legendre polarization/angular quadrature on S^2, exact N_e-electron
     center-of-mass recoil identities for Q^(m) and Q^(e), and NIST-calibrated
     atomic/ionic benchmarks (H, He+, Fe25+, Ca II, [O II], Ps).
  2. Exact angular-momentum selection rules, Wigner-3j quadrupole angular factors,
     rotational completeness sum rule sum_{J_f} S(J->J_f) = 2/3, and exact
     Born-Oppenheimer homonuclear mass-quadrupole identity
     Q^(m)_BO(R) = mu_atom R^2 - (m_e/e) Theta(R).
  3. 1D radial Morse Schrodinger solver for 14N2 and 1H2 cross-checked against
     ExoMol TRINITY (14N2) and Raj et al. (2018) / ExoMol RACPPK (1H2),
     independent check of accepted revised Issue #11937 (H2 0-0 S(0)),
     Herman-Wallis interference, and complete competing decay budgets:
     E2, scalar & tensor 2E1, E4, and nuclear-spin-gradient ortho-para leakage
     (with exact matrix diagonalization of spin-tensor traces for s=1/2 and s=1).
  4. Vibrational collisional quenching cross-checks (Torres et al. 2025 DMS fits
     vs Millikan-White for N2-N2; Jozwiak et al. 2024 for H2) and Orion-Bar-inspired
     warm molecular cloud / shock / Milky Way statistical equilibrium, optical depths,
     line & band graviton luminosities, and indirect photon shot-noise deficits.
  5. Strictly in-band direct GW strain (h_rms, 1-sided h_c, 2-sided sqrt(S_h)),
     in-band solar thermal & Milky Way main-sequence stellar GW backgrounds and BBN bound
     at the exact line frequencies f = 6.95e13 Hz and 1.14e14 Hz (Garcia-Cely & Ringwald
     2024/2025, arXiv:2407.18297 Figs. 1-2), in-band inverse-Gertsenshtein single-photon
     sensitivities (LF IAXO-SPD, Aggarwal et al. 2025, arXiv:2501.11723 Sec. 4.3.1) &
     zero-background conversion rates, and in-band resonant molecular absorption in an
     Earth-mass gas detector (exact detailed balance).
  6. Exact CM-frame N-particle mass-quadrupole energy-weighted sum rule
     sum_n (E_n - E_0) sum_{jk} |<n|Q^(m)_jk|0>|^2 = (10/3) hbar^2 <0|I_tr|0>,
     assumption-explicit direct-emission upper bounds for compact molecules,
     and hypothetical E2-cancelled (A_E2 -> 0) irreducible 2E1 & CMB rotational wall.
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
# MODULE 1: Known Electronic Ratio, Halpern-Laurent Factor of 2 & CM Recoil
# =============================================================================
def module1_electronic_benchmarks():
    banner("MODULE 1: Known Electronic Ratio, Halpern-Laurent Factor of 2 & Benchmarks")

    # 1a. Halpern & Laurent (1964) coupling ratio R_HL = chi^2 (m c)^2 / e_HL^2 = 2 G m^2 / (alpha hbar c)
    # as reported in Fontana (cond-mat/0208276 Sec. 2: 4.8e-43 for e, 1.6e-36 for p;
    # and physics/0110042 Eq. 11: R = chi^2 (mc)^2 / e^2).
    R_HL_e = 2.0 * G_NEWTON * M_E**2 / (ALPHA * HBAR * C)
    R_HL_p = 2.0 * G_NEWTON * M_P**2 / (ALPHA * HBAR * C)
    assert abs(R_HL_e / 4.8e-43 - 1.0) < 0.005
    assert abs(R_HL_p / 1.6e-36 - 1.0) < 0.015
    print(f"  Halpern-Laurent coupling ratio R_HL = 2 G m^2 / (alpha hbar c):")
    print(f"    electron: {R_HL_e:.6e} (cond-mat/0208276 Sec. 2 quotes 4.8e-43)")
    print(f"    proton  : {R_HL_p:.6e} (cond-mat/0208276 Sec. 2 quotes 1.6e-36)")

    # 1b. Exact origin of the factor of 2 in A_g / A_E2 = 2 * R_HL = 4 G m_e^2 / (alpha hbar c):
    # Verify exact solid-angle averages over S^2 via Gauss-Legendre quadrature in cos(theta) and uniform phi:
    #   Spin-1 E2 photon:   < sum_{lam=1,2} |k_hat_j eps^(lam)_k Q_{jk}|^2 >_Omega = (1/5) sum_{jk} |Q_{jk}|^2
    #   Spin-2 G2 graviton: < sum_{lam=+,x} |eps^(lam)_{jk} Q_{jk}|^2 >_Omega      = (2/5) sum_{jk} |Q_{jk}|^2
    rng = np.random.default_rng(2439)
    A_rand = rng.normal(size=(3, 3))
    Q_test = 0.5 * (A_rand + A_rand.T)
    Q_test -= (np.trace(Q_test) / 3.0) * np.eye(3)
    Q2_norm = float(np.sum(Q_test * Q_test))

    mu_nodes, mu_weights = np.polynomial.legendre.leggauss(16)  # exact up to degree 31!
    n_phi = 32
    phis = np.linspace(0.0, 2.0 * math.pi, n_phi, endpoint=False)
    avg_E2 = 0.0
    avg_G2 = 0.0
    for mu, w_mu in zip(mu_nodes, mu_weights):
        st = math.sqrt(max(0.0, 1.0 - mu * mu))
        for phi in phis:
            cp, sp = math.cos(phi), math.sin(phi)
            k = np.array([st * cp, st * sp, mu])
            e1 = np.array([mu * cp, mu * sp, -st])
            e2 = np.array([-sp, cp, 0.0])
            ep = (np.outer(e1, e1) - np.outer(e2, e2)) / math.sqrt(2.0)
            ex = (np.outer(e1, e2) + np.outer(e2, e1)) / math.sqrt(2.0)
            wt = (w_mu / 2.0) / n_phi  # normalized dOmega / (4 pi)
            avg_E2 += wt * ((k @ Q_test @ e1)**2 + (k @ Q_test @ e2)**2)
            avg_G2 += wt * (np.sum(ep * Q_test)**2 + np.sum(ex * Q_test)**2)

    assert abs(avg_E2 / Q2_norm - 1.0 / 5.0) < 1e-14
    assert abs(avg_G2 / Q2_norm - 2.0 / 5.0) < 1e-14
    pol_ratio = avg_G2 / avg_E2
    assert abs(pol_ratio - 2.0) < 1e-14
    print(f"  Exact S^2 polarization-sum averages (Gauss-Legendre, err < 1e-14):")
    print(f"    E2 (spin-1): {avg_E2/Q2_norm:.15f} (1/5);  G2 (spin-2): {avg_G2/Q2_norm:.15f} (2/5);  ratio = {pol_ratio:.15f}")

    R_e = pol_ratio * R_HL_e
    R_e_si = 4.0 * G_NEWTON * (4.0 * math.pi * EPS_0) * M_E**2 / E_CHARGE**2
    assert abs(R_e / R_e_si - 1.0) < 1e-12
    print(f"  Exact fixed-nucleus electronic quadrupole ratio A_g / A_E2 = 2 R_HL = 4 G m_e^2 / (alpha hbar c) = {R_e:.6e}")

    # 1c. Numerical verification of exact N_e-electron CM recoil identities
    for Z, N_e, M_ratio in [(1, 1, 1836.152673), (2, 1, 7294.299541),
                            (6, 6, 21868.66), (26, 24, 102000.0), (1, 1, 1.0)]:
        M_nuc = M_ratio * M_E
        M_tot = M_nuc + N_e * M_E
        r_rel = rng.normal(size=(N_e, 3)) * A_0
        R_sum = np.sum(r_rel, axis=0)
        R_N = -(M_E / M_tot) * R_sum
        x_e = r_rel + R_N[None, :]
        cm_vec = M_nuc * R_N + M_E * np.sum(x_e, axis=0)
        assert np.linalg.norm(cm_vec) < 1e-14 * M_tot * A_0

        def traceless_outer(v):
            return np.outer(v, v) - (np.dot(v, v) / 3.0) * np.eye(3)

        Qm_direct = M_nuc * traceless_outer(R_N) + sum(M_E * traceless_outer(x) for x in x_e)
        Qe_direct = (Z * E_CHARGE) * traceless_outer(R_N) + sum((-E_CHARGE) * traceless_outer(x) for x in x_e)

        sum_rr = sum(traceless_outer(r) for r in r_rel)
        sum_R_sum_R = traceless_outer(R_sum)
        Qm_id = M_E * sum_rr - (M_E**2 / M_tot) * sum_R_sum_R
        recoil_coeff = (2.0 * M_E / M_tot) + (Z - N_e) * (M_E**2 / M_tot**2)
        Qe_id = -E_CHARGE * sum_rr + E_CHARGE * recoil_coeff * sum_R_sum_R

        err_m = np.linalg.norm(Qm_direct - Qm_id) / max(np.linalg.norm(Qm_direct), 1e-100)
        err_e = np.linalg.norm(Qe_direct - Qe_id) / max(np.linalg.norm(Qe_direct), E_CHARGE * A_0**2)
        assert err_m < 1e-14, f"Qm CM identity failed: {err_m}"
        assert err_e < 1e-14, f"Qe CM identity failed: {err_e}"

        if Z == 1 and N_e == 1 and M_ratio == 1.0:
            assert np.linalg.norm(Qe_direct) < 1e-15 * E_CHARGE * A_0**2
            print("  Positronium (m1 = m2 = m_e): |Q^(e)_CM| / (e a0^2) = "
                  f"{np.linalg.norm(Qe_direct)/(E_CHARGE*A_0**2):.2e} (identically 0)")

    print("  Exact N_e-electron CM recoil identities for Q^(m) and Q^(e): VERIFIED (< 1e-14)")

    # 1d. Hydrogen 3d -> 1s exact verification (fixed-nucleus & finite-mass CM)
    def R10(r):
        return 2.0 * math.exp(-r)

    def R32(r):
        return (4.0 / (81.0 * math.sqrt(30.0))) * (r**2) * math.exp(-r / 3.0)

    rad_num, _ = quad(lambda r: R10(r) * R32(r) * (r**4), 0.0, np.inf)
    rad_exact = (3**4) * math.sqrt(30.0) / (2**8)
    assert abs(rad_num / rad_exact - 1.0) < 1e-12

    S_2to0 = 2.0 / 15.0
    omega_H_inf = (8.0 / 9.0) * 0.5 * E_H / HBAR

    Ag_H_inf = (2.0 * G_NEWTON * omega_H_inf**5 / (5.0 * HBAR * C**5)) * (M_E * A_0**2)**2 * S_2to0 * rad_exact**2
    Ag_H_BR = (ALPHA**6 * G_NEWTON * M_E**3 * C) / (360.0 * HBAR**2)
    assert abs(Ag_H_inf / Ag_H_BR - 1.0) < 1e-12

    AE2_H_inf = (ALPHA * omega_H_inf**5 / (10.0 * C**4)) * (A_0**4) * S_2to0 * rad_exact**2
    assert abs((Ag_H_inf / AE2_H_inf) / R_e - 1.0) < 1e-12

    mu_H = M_E * M_P / (M_E + M_P)
    Ag_H_fin = Ag_H_inf * (mu_H / M_E)**3
    AE2_H_red = AE2_H_inf * (mu_H / M_E)
    AE2_H_CM = AE2_H_inf * (mu_H / M_E) * ((M_P - M_E) / (M_P + M_E))**2
    R_H_CM = 4.0 * G_NEWTON * (M_E**2 * M_P**2) / (ALPHA * HBAR * C * (M_P - M_E)**2)
    assert abs((Ag_H_fin / AE2_H_CM) / R_H_CM - 1.0) < 1e-12
    assert abs(AE2_H_red - 593.76) < 0.05

    AE1_H_3d2p = 6.4651e7
    print(f"  H 3d->1s (fixed nuc): A_g = {Ag_H_inf:.5e} s^-1, A_E2 = {AE2_H_inf:.2f} s^-1, "
          f"tau_g = {1.0/(Ag_H_inf*YR_S):.3e} yr")
    print(f"  H 3d->1s (finite CM): A_g = {Ag_H_fin:.5e} s^-1, A_E2(red/NIST) = {AE2_H_red:.2f} s^-1, "
          f"A_E2(CM) = {AE2_H_CM:.2f} s^-1, B_g = {Ag_H_fin/AE1_H_3d2p:.3e}")

    # 1e. Atomic/ionic benchmark table (NIST ASD calibrated)
    Ag_HeII = Ag_H_inf * (2**6)
    AE1_HeII = AE1_H_3d2p * (2**4)
    Ag_Fe25 = Ag_H_inf * (26**6)
    AE1_Fe25 = AE1_H_3d2p * (26**4)
    Ag_Ps = Ag_H_inf * (0.5**3)
    AE1_Ps = AE1_H_3d2p * 0.5

    AE2_CaII = 1.3
    Ag_CaII = R_e * AE2_CaII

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
            assert bg <= R_e * 1.002

    return {"R_e": R_e, "R_HL_e": R_HL_e, "R_HL_p": R_HL_p, "Ag_H_fin": Ag_H_fin, "Ag_H_inf": Ag_H_inf, "omega_H_inf": omega_H_inf}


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
    """Exact angular factor S(J_i -> J_f) = (2/3) (2 J_f + 1) (J_f 2 J_i; 0 0 0)^2."""
    return (2.0 / 3.0) * (2 * Jf + 1) * (wigner3j_m0(Jf, 2, Ji)**2)


def module2_angular_and_BO():
    banner("MODULE 2: Quadrupole Angular Factors, Rotational Sum Rule, BO Identity")

    for J in range(0, 11):
        s_minus = S_quad_angular(J, J - 2) if J >= 2 else 0.0
        s_zero = S_quad_angular(J, J)
        s_plus = S_quad_angular(J, J + 2)
        total = s_minus + s_zero + s_plus
        assert abs(total - 2.0 / 3.0) < 1e-14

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

    rng = np.random.default_rng(1414)
    for Z, M_nuc in [(1, M_P), (7, M_14N_NUC)]:
        R = 2.0 * A_0
        M_atom = M_nuc + Z * M_E
        mu_nuc = 0.5 * M_nuc
        mu_atom = 0.5 * M_atom
        zs = rng.normal(scale=A_0, size=2 * Z)
        rhos = np.abs(rng.normal(scale=A_0, size=2 * Z))
        Theta_nuc = 0.5 * Z * E_CHARGE * R**2
        Theta_elec = -0.5 * E_CHARGE * np.sum(2.0 * zs**2 - rhos**2)
        Theta_tot = Theta_nuc + Theta_elec

        Qm_nuc_zz = 2.0 * M_nuc * ((R / 2.0)**2 - (1.0 / 3.0) * (R / 2.0)**2)
        Qm_elec_zz = M_E * np.sum(zs**2 - (1.0 / 3.0) * (zs**2 + rhos**2))
        Qm_tot_zz = Qm_nuc_zz + Qm_elec_zz
        Qm_BO_zz = (2.0 / 3.0) * (mu_atom * R**2 - (M_E / E_CHARGE) * Theta_tot)
        err = abs(Qm_tot_zz - Qm_BO_zz) / abs(Qm_tot_zz)
        assert err < 1e-15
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
    nu_N2_10_01_tri = 2329.911569 - 3.979161
    nu_N2_10_S0_tri = 2341.744682 # cm^-1: (1,2)->(0,0)
    AE2_N2_S0_tri = 6.8122e-18    # s^-1
    AE2_N2_O2_tri = 2.5223e-8     # s^-1
    AE2_N2_10_S0_tri = 5.4303e-9  # s^-1

    dE_N2_S0_morse = E2_N2[0] - E0_N2[0]
    dE_N2_O2_morse = E0_N2[1] - E2_N2[0]
    err_N2_S0 = abs(dE_N2_S0_morse / nu_N2_S0_tri - 1.0)
    err_N2_O2 = abs(dE_N2_O2_morse / nu_N2_O2_tri - 1.0)
    assert err_N2_S0 < 5e-4
    assert err_N2_O2 < 2e-4

    u00, u10 = p0_N2[:, 0], p0_N2[:, 1]
    u01 = p1_N2[:, 0]
    u02, u12 = p2_N2[:, 0], p2_N2[:, 1]
    R2_N2_02_00 = float(np.trapezoid(u02 * u00 * r_N2**2, r_N2))
    R2_N2_10_02 = float(np.trapezoid(u10 * u02 * r_N2**2, r_N2))
    R2_N2_12_00 = float(np.trapezoid(u12 * u00 * r_N2**2, r_N2))
    R2_N2_00_00 = float(np.trapezoid(u00 * u00 * r_N2**2, r_N2))
    R2_N2_02_02 = float(np.trapezoid(u02 * u02 * r_N2**2, r_N2))
    R4_N2_02_02 = float(np.trapezoid(u02 * u02 * r_N2**4, r_N2))
    ov_N2_10_02 = float(np.trapezoid(u10 * u02, r_N2))
    dr_N2_10_00 = float(np.trapezoid(u10 * u00 * (r_N2 - re_N2_au), r_N2))
    dr_N2_10_02 = float(np.trapezoid(u10 * u02 * (r_N2 - re_N2_au), r_N2))
    R_N2_10_01 = float(np.trapezoid(u10 * u01 * r_N2, r_N2))

    def theta_from_AE2(AE2, nu_cm1, S_ang):
        w = nu_cm1 * CM1_TO_RADS
        return math.sqrt(AE2 / ((ALPHA * w**5 / (10.0 * C**4)) * S_ang * (A_0**4)))

    Theta_N2_00 = theta_from_AE2(AE2_N2_S0_tri, nu_N2_S0_tri, S_quad_angular(2, 0))
    Theta_N2_10_02 = theta_from_AE2(AE2_N2_O2_tri, nu_N2_O2_tri, S_quad_angular(0, 2))
    Theta_N2_12_00 = theta_from_AE2(AE2_N2_10_S0_tri, nu_N2_10_S0_tri, S_quad_angular(2, 0))
    ratio_HW_tri = Theta_N2_10_02 / Theta_N2_12_00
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

    # 3c. 1H2 Morse solver cross-checked against ab initio Raj et al. (2018) integrals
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

    # Ab initio H2 matrix elements from Raj, Hamaguchi & Witek (2018)
    R2_H2_02_00_ab = 2.13612260   # a0^2
    R2_H2_10_02_ab = 0.53758483   # a0^2
    a_iso_H2_10_00 = 0.73943965   # a0^3
    a_ani_H2_10_02 = 0.65604713   # a0^3
    a_ani_H2_02_00 = 2.04255882   # a0^3

    err_H2_R2_S0 = abs(R2_H2_02_00_morse / R2_H2_02_00_ab - 1.0)
    err_H2_R2_O2 = abs(R2_H2_10_02_morse / R2_H2_10_02_ab - 1.0)
    assert err_H2_R2_S0 < 0.010
    assert err_H2_R2_O2 < 0.020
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

    # 3d. Compute A_g (nuclear-only & exact BO), A_E2, B_g, A_2E1, A_E4, A_grad
    def Ag_calc(nu_cm1, S_ang, mu_nuc, mu_atom, R2_au, Theta_signed_au):
        w = nu_cm1 * CM1_TO_RADS
        pref = (2.0 * G_NEWTON * w**5) / (5.0 * HBAR * C**5) * S_ang * (A_0**4)
        Ag_nuc = pref * (mu_nuc * R2_au)**2
        Ag_BO = pref * (mu_atom * R2_au - M_E * Theta_signed_au)**2
        return Ag_nuc, Ag_BO

    Ie_N2 = mu_N2_nuc * (re_N2_au * A_0)**2
    Ag_N2_O2_harm = (8.0 * G_NEWTON * Ie_N2 * (nu_N2_O2_tri * CM1_TO_RADS)**5) / (
        15.0 * C**5 * (2358.57 * CM1_TO_RADS)
    )
    Ie_H2 = mu_H2_nuc * (re_H2_au * A_0)**2
    Ag_H2_O2_harm = (8.0 * G_NEWTON * Ie_H2 * (nu_H2_O2 * CM1_TO_RADS)**5) / (
        15.0 * C**5 * (4401.21 * CM1_TO_RADS)
    )
    # Rigid-rotor baseline & accepted revised Issue #11937 (Qian 2026) benchmark
    Ag_H2_S0_RR = (12.0 * G_NEWTON * HBAR * (nu_H2_S0 * CM1_TO_RADS)**3) / (25.0 * C**5)
    Ag_11937_acc = 4.617527670854176e-46  # accepted Issue #11937 checks.md
    Bg_11937_acc = 1.5705876431476788e-35 # accepted Issue #11937 checks.md (using A_E2 = 2.94e-11)

    Ag_N2_O2_nuc, Ag_N2_O2 = Ag_calc(nu_N2_O2_tri, 2.0/3.0,  mu_N2_nuc, mu_N2_atom, R2_N2_10_02, +Theta_N2_10_02)
    Ag_N2_10S0_nuc, Ag_N2_10S0 = Ag_calc(nu_N2_10_S0_tri, 2.0/15.0, mu_N2_nuc, mu_N2_atom, R2_N2_12_00, +Theta_N2_12_00)
    Ag_N2_S0_nuc, Ag_N2_S0 = Ag_calc(nu_N2_S0_tri, 2.0/15.0, mu_N2_nuc, mu_N2_atom, R2_N2_02_00, -Theta_N2_00)
    Ag_H2_O2_nuc, Ag_H2_O2 = Ag_calc(nu_H2_O2,     2.0/3.0,  mu_H2_nuc, mu_H2_atom, R2_H2_10_02_ab, +Theta_H2_O2)
    Ag_H2_S0_nuc, Ag_H2_S0 = Ag_calc(nu_H2_S0,     2.0/15.0, mu_H2_nuc, mu_H2_atom, R2_H2_02_00_ab, +Theta_H2_S0)

    # Two-photon (2E1) rates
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

    # E4 hexadecapole check
    def mult_prefactor(ell: int) -> float:
        dfact = 1
        for k in range(1, 2 * ell + 2, 2):
            dfact *= k
        return (2.0 * (ell + 1) * (2 * ell + 1)) / (ell * (dfact**2))

    assert abs(mult_prefactor(1) - 4.0 / 3.0) < 1e-15
    assert abs(mult_prefactor(2) * 1.5 - 1.0 / 10.0) < 1e-15
    nu_N2_10_04 = 2329.911569 - 39.789541
    w_N2_E4 = nu_N2_10_04 * CM1_TO_RADS
    Phi_01_au = 10.0 * dr_N2_10_00
    AE4_N2 = mult_prefactor(4) * (ALPHA * w_N2_E4**9 / C**8) * (Phi_01_au * A_0**4)**2

    # Nuclear-spin-gradient ortho<->para decay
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
    R_eff_RR_au = math.sqrt(3.0 * HBAR / (mu_H2_nuc * nu_H2_S0 * CM1_TO_RADS)) / A_0
    Agrad_H2_02_01_RR = A_grad(nu_H2_02_01, G_PROTON, 2.0/5.0, R_eff_RR_au, T_half[(0, 1)])
    assert abs(Agrad_H2_02_01_RR / 4.11e-20 - 1.0) < 0.015

    print("\n  Complete spontaneous decay table (BO = nuclear + exact electronic mass quadrupole):")
    summary = [
        ("14N2 1-0 O(2) [PRIMARY]", nu_N2_O2_tri, Ag_N2_O2, Ag_N2_O2_nuc, AE2_N2_O2_tri, A2E1_N2_O2_tot, Agrad_N2_avg),
        ("1H2  1-0 O(2) [LUM PEAK]", nu_H2_O2,    Ag_H2_O2, Ag_H2_O2_nuc, AE2_H2_O2,     A2E1_H2_O2_tot, Agrad_H2_10_01),
        ("14N2 0-0 S(0) [ROT N2]",  nu_N2_S0_tri, Ag_N2_S0, Ag_N2_S0_nuc, AE2_N2_S0_tri, A2E1_N2_S0,     Agrad_N2_S0_avg),
        ("1H2  0-0 S(0) [#11937]",  nu_H2_S0,     Ag_H2_S0, Ag_H2_S0_nuc, AE2_H2_S0,     A2E1_H2_S0,     Agrad_H2_02_01_morse),
    ]
    for name, nu, ag, agn, ae2, a2e1, agrad in summary:
        bg = ag / ae2
        print(f"    {name:24s} ({nu:9.3f} cm^-1): A_g(BO)={ag:.4e} (nuc={agn:.4e}), "
              f"A_E2={ae2:.4e}, B_g={bg:.4e}, A_2E1={a2e1:.3e}, A_grad={agrad:.3e}")

    gain_Ag_vs_11937_acc = Ag_N2_O2 / Ag_11937_acc
    gain_Bg_vs_11937_acc = (Ag_N2_O2 / AE2_N2_O2_tri) / Bg_11937_acc
    gain_H2O2_vs_11937_acc = Ag_H2_O2 / Ag_11937_acc
    gain_Bg_vs_elec = (Ag_N2_O2 / AE2_N2_O2_tri) / mod1["R_e"]
    diff_11937_pct = 100.0 * (Ag_H2_S0 / Ag_11937_acc - 1.0)
    vib_corr_RR_pct = 100.0 * (Ag_H2_S0 / Ag_H2_S0_RR - 1.0)
    anharm_N2_pct = 100.0 * (Ag_N2_O2_nuc / Ag_N2_O2_harm - 1.0)
    anharm_H2_pct = 100.0 * (Ag_H2_O2_nuc / Ag_H2_O2_harm - 1.0)

    print(f"\n  Key comparative milestones (vs accepted revised Issue #11937: A_g=4.618e-46, B_g=1.571e-35):")
    print(f"    14N2 1-0 O(2) A_g gain vs #11937 (accepted)  : {gain_Ag_vs_11937_acc:.3e}x")
    print(f"    14N2 1-0 O(2) B_g gain vs #11937 (accepted)  : {gain_Bg_vs_11937_acc:.2f}x")
    print(f"    14N2 1-0 O(2) B_g gain vs electronic ratio   : {gain_Bg_vs_elec:.3e}x")
    print(f"    14N2 1-0 O(2) tau_g                          : {1.0/(Ag_N2_O2*YR_S):.3e} yr")
    print(f"    14N2 1-0 O(2) A_2E1 breakdown                : iso={A2E1_N2_iso:.4e}, aniso={A2E1_N2_ani:.4e}, tot={A2E1_N2_O2_tot:.4e} s^-1")
    print(f"    14N2 1-0 O(2) A_g / A_2E1 (E2->0 floor)      : {Ag_N2_O2/A2E1_N2_O2_tot:.3e}")
    print(f"    14N2 1-0 O(2) A_E4 (Phi'_e~10 a.u.)          : {AE4_N2:.2e} s^-1")
    print(f"    14N2 1-0->0,1 A_grad (I=0, I=2, ortho avg)   : {Agrad_N2_I0:.3e}, {Agrad_N2_I2:.3e}, {Agrad_N2_avg:.3e} s^-1")
    print(f"    1H2  1-0 O(2) A_g gain vs #11937 (accepted)  : {gain_H2O2_vs_11937_acc:.3e}x")
    print(f"    1H2  1-0 O(2) A_2E1 breakdown                : iso={A2E1_H2_iso:.4e}, aniso={A2E1_H2_ani:.4e}, tot={A2E1_H2_O2_tot:.4e} s^-1")
    print(f"    1H2  0-0 S(0) independent check of #11937    : {Ag_H2_S0:.4e} vs {Ag_11937_acc:.4e} s^-1 ({diff_11937_pct:+.2f}%; +{vib_corr_RR_pct:.2f}% over RR)")
    print(f"    Anharmonic+HW enhancements over harmonic     : 14N2 +{anharm_N2_pct:.2f}%, 1H2 +{anharm_H2_pct:.2f}%")

    assert gain_Ag_vs_11937_acc > 1.6e5
    assert gain_Bg_vs_11937_acc > 190.0
    assert gain_Bg_vs_elec > 3.1e9
    assert abs(diff_11937_pct) < 0.25

    return {
        "N2_O2": dict(nu=nu_N2_O2_tri, E_u=nu_N2_10_00_tri, Ag=Ag_N2_O2, AE2=AE2_N2_O2_tri,
                      A2E1=A2E1_N2_O2_tot, A2E1_iso=A2E1_N2_iso, A2E1_ani=A2E1_N2_ani,
                      Agrad=Agrad_N2_avg, AE4=AE4_N2, Ag_10S0=Ag_N2_10S0, nu_10S0=nu_N2_10_S0_tri,
                      I_tr_N2=mu_N2_atom * R2_N2_00_00 * A_0**2,
                      I_tr_N2_02=mu_N2_atom * R2_N2_02_02 * A_0**2,
                      I_tr2_N2_02=(mu_N2_atom**2) * R4_N2_02_02 * (A_0**4)),
        "N2_S0": dict(nu=nu_N2_S0_tri, E_u=nu_N2_S0_tri, Ag=Ag_N2_S0, AE2=AE2_N2_S0_tri, A2E1=A2E1_N2_S0),
        "H2_O2": dict(nu=nu_H2_O2, E_u=nu_H2_10_00, Ag=Ag_H2_O2, AE2=AE2_H2_O2,
                      A2E1=A2E1_H2_O2_tot, A2E1_iso=A2E1_H2_iso, A2E1_ani=A2E1_H2_ani, Agrad=Agrad_H2_10_01),
        "H2_S0": dict(nu=nu_H2_S0, E_u=nu_H2_S0, Ag=Ag_H2_S0, Ag_RR=Ag_H2_S0_RR, Ag_11937_acc=Ag_11937_acc,
                      AE2=AE2_H2_S0, A2E1=A2E1_H2_S0, Agrad=Agrad_H2_02_01_morse),
    }


# =============================================================================
# MODULE 4: Collisional Quenching, Astrophysical Equilibrium & Indirect Bounds
# =============================================================================
def k10_millikan_white(T: float, mu_red_amu: float, theta_v: float) -> float:
    """Millikan & White (1963) empirical V-T relaxation rate k_10(T) in cm^3 s^-1."""
    A_mw = 1.16e-3 * math.sqrt(mu_red_amu) * (theta_v ** (4.0 / 3.0))
    ptau_atm_s = math.exp(A_mw * (T ** (-1.0 / 3.0) - 0.015 * (mu_red_amu ** 0.25)) - 18.42)
    ptau_Pa_s = ptau_atm_s * 101325.0
    k10_m3_s = (K_B * T) / (ptau_Pa_s * (1.0 - math.exp(-theta_v / T)))
    return k10_m3_s * 1e6


def k10_torres2025_N2N2(T: float, theta_v: float = 3352.2) -> float:
    """Torres et al. (2025, arXiv:2506.20521, Table 4) DMS Landau-Teller fit for N2-N2."""
    ptau_atm_s = math.exp(221.0 * T ** (-1.0 / 3.0) - 24.83) + math.exp(33.30 * T ** (-1.0 / 3.0) - 17.31)
    ptau_Pa_s = ptau_atm_s * 101325.0
    k10_m3_s = (K_B * T) / (ptau_Pa_s * (1.0 - math.exp(-theta_v / T)))
    return k10_m3_s * 1e6


def rotational_partition_fraction(T: float, B_cm1: float, g_even: float, g_odd: float, J_max: int = 120):
    """Exact rigid-rotor nuclear-spin-weighted rotational partition function and f(J=0|v)."""
    Z = 0.0
    for J in range(J_max + 1):
        g_ns = g_even if (J % 2 == 0) else g_odd
        Z += g_ns * (2 * J + 1) * math.exp(-B_cm1 * J * (J + 1) * CM1_TO_K / T)
    return g_even / Z, Z


def module4_astrophysics(rates):
    banner("MODULE 4: Collisional Quenching, Astrophysical Equilibrium & Indirect Audit")

    theta_v_N2 = rates["N2_O2"]["E_u"] * CM1_TO_K
    m_N2_amu = 28.006148
    m_H2_amu = 2.015650
    mu_N2N2 = 0.5 * m_N2_amu
    mu_N2H2 = (m_N2_amu * m_H2_amu) / (m_N2_amu + m_H2_amu)
    print("  N2-N2 vibrational relaxation cross-check (Millikan-White vs Torres et al. 2025 DMS):")
    for T in [1000.0, 2000.0, 3000.0]:
        k_mw = k10_millikan_white(T, mu_N2N2, theta_v_N2)
        k_dms = k10_torres2025_N2N2(T, theta_v_N2)
        k_n2h2 = k10_millikan_white(T, mu_N2H2, theta_v_N2)
        ratio = k_dms / k_mw
        print(f"    T = {T:5.0f} K: N2-N2 MW={k_mw:.3e}, DMS={k_dms:.3e} cm^3/s (DMS/MW={ratio:.2f}); "
              f"N2-H2 MW={k_n2h2:.3e} cm^3/s")
        assert 0.5 < ratio < 2.0

    # Orion-Bar-inspired warm PDR / shocked molecular cloud benchmark
    M_cloud_H2 = 100.0 * M_SUN
    N_H2_cloud = M_cloud_H2 / (2.0 * M_1H_ATOM)
    x_N2 = 6.4e-5
    N_N2_cloud = x_N2 * N_H2_cloud
    d_orion = 414.0 * PC_M
    dv_kms = 3.0e3
    R_chem = 1.0e-13
    T_CMB = 2.725
    A_tel = 10.0
    t_int = YR_S

    fJ0_N2_1000, Z_N2_1000 = rotational_partition_fraction(1000.0, 1.981, 6.0, 3.0)
    fJ0_H2_1000, Z_H2_1000 = rotational_partition_fraction(1000.0, 59.32, 1.0, 3.0)
    fJ0_H2_2000, Z_H2_2000 = rotational_partition_fraction(2000.0, 59.32, 1.0, 3.0)
    print(f"\n  Exact rotational ground fractions f(J=0|v=1):")
    print(f"    14N2 (1000 K): f(J=0) = {fJ0_N2_1000:.5f} (Z_rot = {Z_N2_1000:.2f})")
    print(f"    1H2  (1000 K): f(J=0) = {fJ0_H2_1000:.5f} (Z_rot = {Z_H2_1000:.2f})")
    print(f"    1H2  (2000 K): f(J=0) = {fJ0_H2_2000:.5f} (Z_rot = {Z_H2_2000:.2f})")

    def n_cmb(nu_cm1):
        x = nu_cm1 * CM1_TO_K / T_CMB
        return 0.0 if x > 700.0 else 1.0 / math.expm1(x)

    def eval_cloud(label, N_mol, n_H2_cm3, T, nu_cm1, E_u_cm1, E_02_cm1, AE2, Ag, k10, f_J0, d_m):
        theta_v = E_u_cm1 * CM1_TO_K
        C_down = n_H2_cm3 * k10
        C_up = C_down * math.exp(-theta_v / T)
        n_bg = n_cmb(nu_cm1)
        denom_with_g = C_down + AE2 * (1.0 + n_bg) + Ag + R_chem
        f_v1 = (C_up + AE2 * n_bg) / (denom_with_g + C_up + AE2 * n_bg)
        f_10 = f_v1 * f_J0

        delta_spec = (1.0 - f_v1) * Ag / denom_with_g

        E_line = nu_cm1 * CM1_TO_J
        L_g_line = N_mol * f_10 * Ag * E_line
        L_g_band = N_mol * f_v1 * Ag * E_line
        L_E2_line = N_mol * f_10 * AE2 * E_line
        Ndot_E2_line = N_mol * f_10 * AE2

        V_m3 = N_H2_cloud / (n_H2_cm3 * 1e6)
        R_cloud = (3.0 * V_m3 / (4.0 * math.pi)) ** (1.0 / 3.0)
        N_col_mol = N_mol / (math.pi * R_cloud**2)
        lam = 1.0 / (nu_cm1 * 100.0)
        f_02 = (1.0 - f_v1) * 5.0 * f_J0 * math.exp(-E_02_cm1 * CM1_TO_K / T)
        tau_line = (AE2 * lam**3 / (8.0 * math.pi * dv_kms)) * N_col_mol * ((1.0 / 5.0) * f_02 - f_10)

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

    # 14N2 + H2 (Millikan-White): k10(1000 K) = 1.961e-14 cm^3 s^-1
    k10_N2_1000 = k10_millikan_white(1000.0, mu_N2H2, theta_v_N2)
    # 1H2(v=1,j=0) from Jozwiak et al. (2024, arXiv:2311.09890, Fig. 6): 5% atomic H in PDR/shock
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
        assert r_n2["tau"] < 1e-5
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
    assert r_h2_shock["tau"] < 1.0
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

    L_11937_acc = 4.45323324750102e-11  # accepted Issue #11937 checks.md (1 M_sun cloud)
    print(f"  Band luminosity gain (100 M_sun 2000K H2 shock vs accepted #11937 4.453e-11 W): "
          f"{r_h2_shock['L_g_band']/L_11937_acc:.3e}x")
    assert r_n2["delta_spec"] < 3.1e-33
    assert r_h2_shock["L_g_band"] > 7.5e7 * L_11937_acc

    return cloud_res


# =============================================================================
# MODULE 5: Strictly In-Band Direct GW Strain, Backgrounds & Detector Limits
# =============================================================================
def module5_inband_direct_observability(mod1, rates, cloud_res):
    banner("MODULE 5: Strictly In-Band Direct GW Strain, Backgrounds & Sensitivities")

    # Strain conventions (explicitly reconciled between arXiv:2407.18297 and arXiv:2501.11723):
    #   Flux F_g = L_g / (4 pi d^2), Doppler bandwidth df = f * (dv / c).
    #   1-sided PSD convention (Garcia-Cely & Ringwald, arXiv:2407.18297):
    #     h_c^(1) = sqrt(f * S_h^(1)) = sqrt(4 G / (pi c^3 f^2) * f * F_g / df) = h_rms * sqrt(f / df)
    #             = (2 / d) * sqrt(G * (w dP/dw) / (c^3 w^2))   [exact match to 2407.18297 main text!]
    #   2-sided PSD convention (Aggarwal et al., arXiv:2501.11723 Sec. 2):
    #     S_h^(2) = (1/2) S_h^(1),  h_c^(2) = sqrt(f * S_h^(2)) = h_c^(1) / sqrt(2).

    f_N2 = rates["N2_O2"]["nu"] * 100.0 * C   # 6.94911e13 Hz
    f_H2 = rates["H2_O2"]["nu"] * 100.0 * C   # 1.14125e14 Hz

    # 5a. Exact in-band astrophysical backgrounds extracted from arXiv:2407.18297 Figs. 1 & 2
    # Cross-check Fig. 1 (w dP_Sun/dw) against Fig. 2 (h_c_Sun) via exact formula:
    bg_2407 = {
        "N2": dict(f=f_N2, wdPdw_Sun=1.209e3, hc_Sun_fig2=1.677e-42, hc_stars=1.586e-46, hc_BBN=1.358e-35),
        "H2": dict(f=f_H2, wdPdw_Sun=4.853e3, hc_Sun_fig2=2.050e-42, hc_stars=1.938e-46, hc_BBN=8.268e-36),
    }
    print("  In-band solar & stellar backgrounds from arXiv:2407.18297 Figs. 1-2 (1-sided h_c):")
    for tag, d in bg_2407.items():
        w = 2.0 * math.pi * d["f"]
        hc_from_fig1 = (2.0 / AU_M) * math.sqrt(G_NEWTON * d["wdPdw_Sun"] / (C**3 * w**2))
        rel_diff = abs(hc_from_fig1 / d["hc_Sun_fig2"] - 1.0)
        assert rel_diff < 0.005, f"Fig1/Fig2 mismatch for {tag}: {rel_diff}"
        print(f"    {tag} (f={d['f']:.3e} Hz): w dP_Sun/dw={d['wdPdw_Sun']:.3e} W -> "
              f"h_c,Sun={hc_from_fig1:.3e} (Fig2: {d['hc_Sun_fig2']:.3e}, diff {100*rel_diff:.2f}%), "
              f"h_c,stars={d['hc_stars']:.3e}, h_c,BBN={d['hc_BBN']:.3e}")

    # 5b. Inverse-Gertsenshtein conversion probability & LF IAXO-SPD in-band sensitivity
    # From Aggarwal et al. (2025, arXiv:2501.11723 App. B & Sec. 4.3.1 single-photon PSD):
    #   P_{g->gamma} = (4 pi G / (mu_0 c^4)) * B^2 * L^2
    #   S_h^(2,noise)(f) = (Gamma_D / df) * mu_0 * c * hbar / (4 pi eps A B^2 L^2 f)
    #   [Note: exact SI flux matching with P_{g->gamma} as in Ejlli et al. (2019) has pi in place
    #    of 4 pi, giving a 2x higher sqrt(S_h^(2,noise)) (0.3 dex weaker sensitivity); we adopt
    #    Aggarwal et al.'s more conservative 4 pi denominator matching Plot_Sh_photon_regeneration.pdf.]
    # Cross-check against Ejlli et al. (2019, arXiv:1908.00232 Sec. 3) prefactor 1.6e-16:
    ejlli_pref = math.sqrt(MU_0 * C * H_PLANCK / (math.pi**2))
    assert abs(ejlli_pref / 1.6e-16 - 1.0) < 0.01

    def P_g2g(B, L):
        return (4.0 * math.pi * G_NEWTON / (MU_0 * C**4)) * (B**2) * (L**2)

    # IAXO magnet adapted to IR single-photon readout (LF IAXO-SPD, arXiv:2501.11723 Sec. 4.3.1):
    B_IAXO, L_IAXO, A_IAXO, GD_IAXO, eps_IAXO = 2.5, 20.0, 3.08, 1e-4, 1.0
    f_cut_IAXO = C * L_IAXO / (4.0 * math.pi * A_IAXO)
    assert f_N2 > 1e5 * f_cut_IAXO  # deeply in geometric-optics vacuum regime
    P_IAXO = P_g2g(B_IAXO, L_IAXO)
    # JURA-scale optical/IR magnet (arXiv:2501.11723 Table & Ejlli et al. 2019):
    B_JURA, L_JURA, A_JURA, F_JURA = 13.0, 960.0, 8e-3, 1e5
    P_JURA = P_g2g(B_JURA, L_JURA)

    def lf_iaxo_spd(f_Hz):
        df = f_Hz  # broadband df ~ f (as plotted in arXiv:2501.11723 Plot_Sh_photon_regeneration.pdf)
        Sh2 = (GD_IAXO / df) * MU_0 * C * HBAR / (
            4.0 * math.pi * eps_IAXO * A_IAXO * B_IAXO**2 * L_IAXO**2 * f_Hz
        )
        return math.sqrt(Sh2), math.sqrt(2.0 * f_Hz * Sh2), math.sqrt(f_Hz * Sh2)

    print(f"\n  In-band inverse-Gertsenshtein detector benchmarks (f_cut = {f_cut_IAXO:.2e} Hz << f_line):")
    print(f"    Ejlli et al. (2019) prefactor check: {ejlli_pref:.4e} (quotes 1.6e-16)")
    print(f"    IAXO magnet (2.5T, 20m, 3.08 m^2)  : P_g->gamma = {P_IAXO:.3e}, A*P = {A_IAXO*P_IAXO:.3e} m^2")
    print(f"    JURA magnet (13T, 960m, 8e-3 m^2)  : P_g->gamma = {P_JURA:.3e}, A*P*F(1e5) = {A_JURA*P_JURA*F_JURA:.3e} m^2")
    det_sens = {}
    for tag, f_Hz in [("N2", f_N2), ("H2", f_H2)]:
        sqrtSh2, hc1, hc2 = lf_iaxo_spd(f_Hz)
        det_sens[tag] = dict(sqrtSh2=sqrtSh2, hc1=hc1, hc2=hc2)
        print(f"    LF IAXO-SPD at f_{tag} ({f_Hz:.2e} Hz): sqrt(S_h^(2)) = {sqrtSh2:.2e} Hz^-1/2, "
              f"h_c^(1) = {hc1:.2e} (h_c^(2) = {hc2:.2e})")

    # 5c. In-band resonant molecular absorption cross section (detailed balance; replaces out-of-band Dyson ionization!)
    # Detailed balance: int sigma_abs(w) dw = (pi^2 c^2 / w^2) * (g_u / g_l) * A_g
    # => S_a = int sigma_abs(w) dw/w = (pi^2 c^2 / w^3) * (g_u / g_l) * A_g
    # Cross-check on H 1s -> 3d (single magnetic substate m -> g_u/g_l = 1): Boughn & Rothman quote 0.31 l_Pl^2!
    Sa_H_sub = (math.pi**2 * C**2 / mod1["omega_H_inf"]**3) * 1.0 * mod1["Ag_H_inf"]
    assert abs(Sa_H_sub / (L_PL**2) - 0.3128) < 0.005
    Sa_N2_O2 = (math.pi**2 * C**2 / (2.0 * math.pi * f_N2)**3) * (1.0 / 5.0) * rates["N2_O2"]["Ag"]
    Sa_H2_O2 = (math.pi**2 * C**2 / (2.0 * math.pi * f_H2)**3) * (1.0 / 5.0) * rates["H2_O2"]["Ag"]
    print(f"\n  Exact detailed-balance logarithmic absorption cross sections S_a = int sigma(w) dw/w:")
    print(f"    H 1s->3d (single m) : {Sa_H_sub/(L_PL**2):.4f} l_Pl^2 (Boughn & Rothman 2006: 0.31 l_Pl^2)")
    print(f"    14N2 1-0 O(2) (J2->0): {Sa_N2_O2:.3e} m^2 = {Sa_N2_O2/(L_PL**2):.1f} l_Pl^2")
    print(f"    1H2  1-0 O(2) (J2->0): {Sa_H2_O2:.3e} m^2 = {Sa_H2_O2/(L_PL**2):.1f} l_Pl^2")

    # 5d. Full in-band source comparison table
    print("\n  Molecular source direct GW metrics vs strictly in-band backgrounds & detectors:")
    dv_cloud = 3.0e3
    sources = [
        ("14N2 1-0 O(2) (100Ms,line)", "N2", cloud_res["N2_n4"]["L_g_line"],  414.0 * PC_M, f_N2, C / dv_cloud, Sa_N2_O2, 2.0 * M_14N_ATOM),
        ("14N2 v=1->0   (100Ms,band)", "N2", cloud_res["N2_n4"]["L_g_band"],  414.0 * PC_M, f_N2, C / dv_cloud, Sa_N2_O2, 2.0 * M_14N_ATOM),
        ("1H2  v=1->0   (100Ms,PDR) ", "H2", cloud_res["H2_PDR"]["L_g_band"], 414.0 * PC_M, f_H2, C / dv_cloud, Sa_H2_O2, 2.0 * M_1H_ATOM),
        ("1H2  v=1->0   (100Ms,2000K)", "H2", cloud_res["H2_shock"]["L_g_band"], 414.0 * PC_M, f_H2, C / dv_cloud, Sa_H2_O2, 2.0 * M_1H_ATOM),
        ("MW warm H2    (10^7Ms,8kpc)", "H2", cloud_res["MW_warm_H2"]["L_g_band"], 8000.0 * PC_M, f_H2, C / 200e3, Sa_H2_O2, 2.0 * M_1H_ATOM),
    ]
    res_dir = {}
    for name, tag, L_g, d_m, f_Hz, f_over_df, Sa_mol, M_mol in sources:
        F_g = L_g / (4.0 * math.pi * d_m**2)
        Phi_g = F_g / (H_PLANCK * f_Hz)
        h_rms = math.sqrt(4.0 * G_NEWTON * F_g / (math.pi * C**3 * f_Hz**2))
        h_c1 = h_rms * math.sqrt(f_over_df)
        h_c2 = h_c1 / math.sqrt(2.0)
        sqrtSh2 = h_c2 / math.sqrt(f_Hz)

        bg = bg_2407[tag]
        det = det_sens[tag]
        gap_Sun_dex = math.log10(bg["hc_Sun_fig2"] / h_c1)
        gap_stars_dex = math.log10(bg["hc_stars"] / h_c1)
        gap_LFIAXO_dex = math.log10(det["sqrtSh2"] / sqrtSh2)

        # Zero-background single-photon conversion rates in IAXO & resonant JURA magnets:
        R_IAXO_yr = Phi_g * A_IAXO * P_IAXO * YR_S
        R_JURA_yr = Phi_g * A_JURA * P_JURA * F_JURA * YR_S
        # Resonant Earth-mass molecular gas detector (optimistic 100% lower-state population, width matched to df):
        sigma_peak = Sa_mol * f_over_df
        N_mol_Earth = M_EARTH / M_mol
        R_Earth_res_yr = Phi_g * N_mol_Earth * sigma_peak * YR_S

        res_dir[name] = dict(f=f_Hz, F_g=F_g, Phi_g=Phi_g, h_rms=h_rms, h_c1=h_c1, sqrtSh2=sqrtSh2,
                             gap_Sun=gap_Sun_dex, gap_stars=gap_stars_dex, gap_LFIAXO=gap_LFIAXO_dex,
                             R_IAXO_yr=R_IAXO_yr, R_JURA_yr=R_JURA_yr, R_Earth_res_yr=R_Earth_res_yr)
        print(f"    {name:27s}: h_c^(1)={h_c1:.2e}, sqrt(Sh2)={sqrtSh2:.2e} Hz^-1/2 | "
              f"below Sun {gap_Sun_dex:.1f} dex, stars {gap_stars_dex:.1f} dex, LF-IAXO {gap_LFIAXO_dex:.1f} dex")
        print(f"      zero-bg counts: IAXO-IR={R_IAXO_yr:.2e}/yr, JURA-res={R_JURA_yr:.2e}/yr, Earth-res={R_Earth_res_yr:.2e}/yr")
        assert gap_Sun_dex > 8.0
        assert gap_stars_dex > 4.0
        assert gap_LFIAXO_dex > 23.0

    return bg_2407, det_sens, res_dir


# =============================================================================
# MODULE 6: Exact Quadrupole Sum-Rule Upper Bound & E2-Cancelled Wall
# =============================================================================
def module6_general_sumrule_and_E2_wall(mod1, rates):
    banner("MODULE 6: Exact Quadrupole Sum-Rule Upper Bound & E2-Cancelled Obstruction")

    # 6a. Numerically verify exact CM-frame N-particle double commutator identity:
    #     sum_{j,k} [Q^(m)_jk, [H_int, Q^(m)_jk]] = (20/3) hbar^2 I_tr
    #   where I_tr = sum_a m_a |x_a - X_CM|^2, exact for ANY N >= 2 and ANY masses m_a!
    rng = np.random.default_rng(2026)
    for N in [2, 3, 5, 10]:
        m = rng.uniform(0.5, 5.0, size=N)
        M_tot = np.sum(m)
        x = rng.normal(size=(N, 3))
        X_cm = np.sum(m[:, None] * x, axis=0) / M_tot
        xi = x - X_cm[None, :]
        I_tr = float(np.sum(m * np.sum(xi**2, axis=1)))

        # Analytic CM-frame derivative: dQ^(m)_{jk}/dx_{a,l} = m_a (delta_{jl} xi_{a,k} + xi_{a,j} delta_{kl} - (2/3) xi_{a,l} delta_{jk})
        # (CM shift term vanishes identically because sum_b m_b xi_b = 0!)
        # Verify by finite difference of full translation-invariant Q(x):
        def Q_cm(pos):
            Xc = np.sum(m[:, None] * pos, axis=0) / M_tot
            d = pos - Xc[None, :]
            Q = np.zeros((3, 3))
            for a in range(N):
                Q += m[a] * (np.outer(d[a], d[a]) - (np.dot(d[a], d[a]) / 3.0) * np.eye(3))
            return Q

        eps = 1e-6
        tot = 0.0
        for a in range(N):
            for l in range(3):
                xp = x.copy(); xp[a, l] += eps
                xm = x.copy(); xm[a, l] -= eps
                dQ = (Q_cm(xp) - Q_cm(xm)) / (2.0 * eps)
                tot += (1.0 / m[a]) * float(np.sum(dQ**2))
        assert abs(tot / I_tr - 20.0 / 3.0) < 1e-9, f"Sum rule commutator failed for N={N}: {tot/I_tr}"
    print("  Exact CM-frame N-particle double commutator sum_{jk}[Q^(m)_jk,[H_int,Q^(m)_jk]] = (20/3) hbar^2 I_tr: "
          "VERIFIED (N=2,3,5,10; err < 1e-9)")

    # 6b. Verify exact sum-rule bound A_g(i->0) <= (4 G w^4 / (3 c^5)) * (g_0 / g_i) * <0|I_tr|0>
    # on H 3d->1s and 14N2 1-0 S(0) [(1,2)->(0,0)], and low-lying final-state generalization on 14N2 1-0 O(2):
    I_tr_H = M_E * 3.0 * A_0**2  # exact <1s|r^2|1s> = 3 a_0^2
    bound_H = (4.0 * G_NEWTON * mod1["omega_H_inf"]**4 / (3.0 * C**5)) * (1.0 / 5.0) * I_tr_H
    assert mod1["Ag_H_inf"] <= bound_H

    w_N2_10S0 = rates["N2_O2"]["nu_10S0"] * CM1_TO_RADS
    I_tr_N2 = rates["N2_O2"]["I_tr_N2"]
    bound_N2_10S0 = (4.0 * G_NEWTON * w_N2_10S0**4 / (3.0 * C**5)) * (1.0 / 5.0) * I_tr_N2
    assert rates["N2_O2"]["Ag_10S0"] <= bound_N2_10S0

    # For 14N2 1-0 O(2) [(1,0)->(0,2)], final state (0,2) lies E_f - E_0 = 6 B = 3 hbar^2 / I_tr above ground:
    #   (E_i - E_f) sum_{M_f, jk} |<f|Q|i>|^2 <= (g_f / g_i) * [(10/3) hbar^2 I_tr + (2/3) (E_f - E_0) I_tr^2]
    #   With E_f - E_0 = 3 hbar^2 / I_tr, bracket = (16/3) hbar^2 I_tr -> prefactor (32/15) G w^4 / c^5 * (g_f/g_i) I_tr.
    w_N2_O2 = rates["N2_O2"]["nu"] * CM1_TO_RADS
    E02_J = rates["N2_S0"]["nu"] * CM1_TO_J
    I_tr_N2_02 = rates["N2_O2"]["I_tr_N2_02"]
    I_tr2_N2_02 = rates["N2_O2"]["I_tr2_N2_02"]
    rhs_O2 = (10.0 / 3.0) * HBAR**2 * I_tr_N2_02 + (2.0 / 3.0) * E02_J * I_tr2_N2_02
    bound_N2_O2 = (2.0 * G_NEWTON * w_N2_O2**5 / (5.0 * HBAR * C**5)) * 5.0 * (rhs_O2 / (HBAR * w_N2_O2))
    assert rates["N2_O2"]["Ag"] <= bound_N2_O2
    print(f"  Sum-rule bound checks:")
    print(f"    H 3d->1s      : exact A_g = {mod1['Ag_H_inf']:.3e} <= bound {bound_H:.3e} s^-1 (ratio {bound_H/mod1['Ag_H_inf']:.2f}x)")
    print(f"    14N2 1-0 S(0) : exact A_g = {rates['N2_O2']['Ag_10S0']:.3e} <= bound {bound_N2_10S0:.3e} s^-1 (ratio {bound_N2_10S0/rates['N2_O2']['Ag_10S0']:.2f}x)")
    print(f"    14N2 1-0 O(2) : exact A_g = {rates['N2_O2']['Ag']:.3e} <= excited-final bound {bound_N2_O2:.3e} s^-1 (ratio {bound_N2_O2/rates['N2_O2']['Ag']:.2f}x)")

    # 6c. Species-independent direct-emission upper bound per unit cloud mass for compact molecules:
    #   L_g(i->0) <= (4 G hbar w^5 / (3 c^5)) * (g_0 / g_i * f_i) * M_cloud * R_gyr^2
    #   Note: molecular mass M_mol cancels identically!
    # Compare strictly in-band at hw = 0.5 eV (f = 1.209e14 Hz), where arXiv:2407.18297 Fig. 2 gives:
    #   h_c,Sun(1.209e14 Hz) = 2.093e-42, h_c,stars(1.209e14 Hz) = 1.978e-46
    hc_Sun_05eV = 2.093e-42
    hc_stars_05eV = 1.978e-46
    w_05 = 0.5 * E_CHARGE / HBAR
    f_05 = w_05 / (2.0 * math.pi)
    print(f"\n  Assumption-explicit general sum-rule direct-emission bounds at hw = 0.5 eV (f = {f_05:.3e} Hz):")
    for label, R_A, M_msun, d_pc, dv_kms, f_eff in [
        ("Compact diatomic (R=1.5A, 100Ms, 414pc, f=1)", 1.5, 100.0, 414.0, 3.0, 1.0),
        ("PAH/C60 ceiling  (R=10A,  100Ms, 414pc, f=1)", 10.0, 100.0, 414.0, 3.0, 1.0),
        ("Galactic warm ISM(R=10A, 10^7Ms,  8kpc, f=1)", 10.0, 1e7, 8000.0, 200.0, 1.0),
        ("Entire MW mol ISM(R=10A, 10^9Ms,  8kpc, f=1)", 10.0, 1e9, 8000.0, 200.0, 1.0),
    ]:
        R_m = R_A * 1e-10
        L_max = (4.0 * G_NEWTON * HBAR * w_05**5 / (3.0 * C**5)) * f_eff * (M_msun * M_SUN) * (R_m**2)
        F_max = L_max / (4.0 * math.pi * (d_pc * PC_M)**2)
        h_rms = math.sqrt(4.0 * G_NEWTON * F_max / (math.pi * C**3 * f_05**2))
        h_c1 = h_rms * math.sqrt(C / (dv_kms * 1e3))
        gap_sun = math.log10(hc_Sun_05eV / h_c1)
        gap_stars = math.log10(hc_stars_05eV / h_c1)
        print(f"    {label:46s}: L_max={L_max:.2e} W, h_c^(1)<={h_c1:.2e} (below Sun {gap_sun:.1f} dex, stars {gap_stars:.1f} dex)")
        assert h_c1 < hc_stars_05eV

    # 6d. Hypothetical E2-cancelled (A_E2 -> 0) irreducible 2E1 floor & rotational CMB wall
    ratio_N2_O2 = rates["N2_O2"]["Ag"] / rates["N2_O2"]["A2E1"]
    ratio_H2_O2 = rates["H2_O2"]["Ag"] / rates["H2_O2"]["A2E1"]
    ratio_N2_S0 = rates["N2_S0"]["Ag"] / rates["N2_S0"]["A2E1"]
    ratio_H2_S0 = rates["H2_S0"]["Ag"] / rates["H2_S0"]["A2E1"]
    print(f"\n  Irreducible 2E1 floor A_g / A_2E1 (if E2 vanished identically):")
    print(f"    14N2 1-0 O(2) : A_g / A_2E1 = {ratio_N2_O2:.3e}  (min 2E1 photons ~ {1/ratio_N2_O2**2:.2e})")
    print(f"    1H2  1-0 O(2) : A_g / A_2E1 = {ratio_H2_O2:.3e}  (min 2E1 photons ~ {1/ratio_H2_O2**2:.2e})")
    print(f"    14N2 0-0 S(0) : A_g / A_2E1 = {ratio_N2_S0:.3e}  (min 2E1 photons ~ {1/ratio_N2_S0**2:.2e})")
    print(f"    1H2  0-0 S(0) : A_g / A_2E1 = {ratio_H2_S0:.3e}  (min 2E1 photons ~ {1/ratio_H2_S0**2:.2e})")

    w_N2_S0 = rates["N2_S0"]["nu"] * CM1_TO_RADS
    I_N2 = 3.0 * HBAR / w_N2_S0
    Ag_N2_RR = (12.0 * G_NEWTON * HBAR * w_N2_S0**3) / (25.0 * C**5)
    ratio_analytic = (14.0 * math.pi * G_NEWTON * C / (HBAR**3)) * (I_N2**4 / (4.45 * A_0**3)**2)
    assert abs(ratio_analytic / (Ag_N2_RR / rates["N2_S0"]["A2E1"]) - 1.0) < 1e-12

    T_CMB = 2.725
    I_CMB = 3.0 * HBAR**2 / (K_B * T_CMB)
    I_CMB_amu_a02 = I_CMB / (M_U * A_0**2)
    w_CMB = K_B * T_CMB / HBAR
    Ag_at_CMB = (12.0 * G_NEWTON * HBAR * w_CMB**3) / (25.0 * C**5)
    A2E1_at_CMB = (2.0 / (4725.0 * math.pi * C**6)) * (10.0 * A_0**3)**2 * w_CMB**7
    H_0 = 2.2e-18
    R_env_min = 1.0e-17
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

    mod1 = module1_electronic_benchmarks()
    module2_angular_and_BO()
    rates = module3_molecular_rates(mod1)
    cloud_res = module4_astrophysics(rates)
    module5_inband_direct_observability(mod1, rates, cloud_res)
    module6_general_sumrule_and_E2_wall(mod1, rates)

    dt = time.perf_counter() - t0
    banner(f"ALL CHECKS AND ASSERTIONS PASSED (runtime: {dt:.2f} s)")


if __name__ == "__main__":
    main()
