#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000448 (PC-448):
Origin of spontaneous nematic order in bulk FeSe.

Self-contained (Python 3 stdlib + numpy + scipy only; zero network; zero external files).
Reproduces and asserts every theorem, inequality, and numerical value in SOLUTION.md:
  Module 1: Exact Multi-Probe Landau & Two-Component Concavity/Convexity Theorems
            (auditing Occhialini et al. Nat. Mater. 2023 vs Raman B1g, C66/Y[110],
            elastoresistivity, and Liu et al. Nat. Commun. 2025 strained INS).
  Module 2: Exact SU(3) Variational No-Go, K2-Cancellation Theorem, Classical + LSW ZPE,
            and N=8 & N=12 Quantum Lanczos ED Audit of Liu et al. (Nat. Commun. 2025)'s
            S=1 J1-K-J2 model for FeSe (and Hu et al. PRR 2020 benchmarks).
  Module 3: Microscopic 5-Orbital / 10-Orbital ARPES-Fitted Bulk FeSe Audit
            (Rhodes et al. npj Quantum Mater. 6, 45 (2021) tight-binding + exact
            Kramers-invariant SOC + full-BZ RPA Stoner no-go + 4-channel Aslamazov-Larkin
            kernel + converged Nk=96 3D full-SOC & 100x100 spin-orbital RPA uniform
            magnetic susceptibility anisotropy audit of He et al. PRB 2018 & Li et al. PRX 2020).
"""

import time
import numpy as np
from scipy.optimize import minimize, curve_fit
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh

T_START = time.time()


# =============================================================================
# MODULE 1: EXACT MULTI-PROBE LANDAU & TWO-COMPONENT CONCAVITY/CONVEXITY AUDIT
# =============================================================================
def run_module_1():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 1: MULTI-PROBE LANDAU, PARTIAL-CLAMPING & 2-COMPONENT THEOREMS")
    print("=" * 78)

    # Bartlett et al. PRX 11, 021038 (2021), Appendix 9 bulk FeSe parameters:
    # F(psi, eps) = 0.5*alpha*(T - T0)*psi^2 + 0.25*b*psi^4 + 0.5*c*eps^2 - lam*eps*psi
    c_el = 60.0   # GPa (effective 1-Fe c11 - c12)
    lam = 3.2     # GPa/eV
    Ts = 90.0     # K

    def solve_clamped_1comp(T, eps_B1g, T0, alpha, b):
        roots = np.roots([1.0, 0.0, alpha * (T - T0) / b, -lam * eps_B1g / b])
        real_r = roots[np.abs(roots.imag) < 1e-12].real
        return float(np.max(real_r) if eps_B1g >= 0 else np.min(real_r))

    # 1A. Single-component nonlinear clamped-strain theorem & Occhialini (2023) Fig. S13g / Fig. 4a
    # Published Fig. S13g (Sample 2) linear slopes d(Delta n)/d(eps_xx) [arb. units]:
    chi150, s150 = 2.8, 0.3
    chi90,  s90  = 15.5, 0.6
    chi70,  s70  = 4.2, 0.8
    chi50,  s50  = 0.8, 1.5

    # Exact algebraic inversion of single-component ratios:
    #   r_lin = chi(90)/chi(150) = (150 - T0)/(90 - T0) => T0 = (90*r - 150)/(r - 1)
    #   R_post(T) = chi_post(T)/chi(Ts) = (Ts - T0)/(3*Ts - 2*T - T0)
    r_lin_exp = chi90 / chi150
    sr_lin = r_lin_exp * np.hypot(s90 / chi90, s150 / chi150)
    T0_lin = (90.0 * r_lin_exp - 150.0) / (r_lin_exp - 1.0)
    sT0_lin = abs(60.0 / (r_lin_exp - 1.0) ** 2) * sr_lin

    R70_exp = chi70 / chi90
    sR70 = R70_exp * np.hypot(s70 / chi70, s90 / chi90)
    T0_70 = (90.0 - 130.0 * R70_exp) / (1.0 - R70_exp)
    sT0_70 = abs(-40.0 / (1.0 - R70_exp) ** 2) * sR70

    R50_exp = chi50 / chi90
    sR50 = np.hypot(s50 / chi90, chi50 * s90 / chi90 ** 2)

    print("\n(1A) Single-Component Clamped-Strain Theorem & Occhialini (2023) Consistency:")
    print(f"  Occhialini Fig. S13g chi(90)/chi(150) = {r_lin_exp:.2f} +/- {sr_lin:.2f} "
          f"=> T0_XLD = {T0_lin:.1f} +/- {sT0_lin:.1f} K")
    print(f"  Occhialini Fig. S13g R_post(70 K)     = {R70_exp:.3f} +/- {sR70:.3f} "
          f"=> T0_XLD = {T0_70:.1f} +/- {sT0_70:.1f} K")
    print(f"  Occhialini Fig. S13g R_post(50 K)     = {R50_exp:.3f} +/- {sR50:.3f}")
    assert abs(T0_lin - 76.8) < 0.2 and abs(T0_70 - 75.1) < 0.2

    T_fit = np.linspace(90.0, 120.0, 31)
    print("\n  Single-component predictions (fixed Ts=90 K, psi(81 K)=0.025 eV; eps_B1g=0.132% and 0.20%):")
    sc_results = {}
    for T0 in [20.0, 30.0, 60.0, 75.0, 77.0]:
        alpha = (lam ** 2 / c_el) / (Ts - T0)
        b = alpha * (Ts - 81.0) / (0.025 ** 2)
        r_lin = (150.0 - T0) / (90.0 - T0)
        R70 = (Ts - T0) / (3.0 * Ts - 2.0 * 70.0 - T0)
        R50 = (Ts - T0) / (3.0 * Ts - 2.0 * 50.0 - T0)
        # Verify exact parameter-free R_post against numerical derivative of free-energy minimum!
        psi_s70 = np.sqrt(alpha * (Ts - 70.0) / b)
        eps_s70 = (lam / c_el) * psi_s70
        deps = 1e-8
        slope70_num = (solve_clamped_1comp(70.0, eps_s70 + deps, T0, alpha, b)
                       - solve_clamped_1comp(70.0, eps_s70 - deps, T0, alpha, b)) / (2.0 * deps)
        slope90_lin = lam / (alpha * (Ts - T0))
        assert abs(slope70_num / slope90_lin - R70) < 1e-8

        Tstars = {}
        for eps_val in [0.00132, 0.0020]:
            psi_g = np.array([solve_clamped_1comp(T, eps_val, T0, alpha, b) for T in T_fit])
            popt, _ = curve_fit(lambda T, A, Tst: A / (T - Tst), T_fit, psi_g, p0=[1.0, T0])
            Tstars[eps_val] = float(popt[1])
            # Exact theorem: finite clamped strain strictly lowers apparent CW temperature T*_app < T0!
            assert Tstars[eps_val] < T0 - 0.5
        sc_results[T0] = (r_lin, R70, R50, Tstars[0.00132], Tstars[0.0020])
        print(f"    T0={T0:4.1f} K: chi(90)/chi(150)={r_lin:4.2f}, R70={R70:.3f}, R50={R50:.3f}, "
              f"T*(0.132%)={Tstars[0.00132]:+5.1f} K, T*(0.20%)={Tstars[0.0020]:+5.1f} K")

    # Compute exact statistical tension between Raman B1g (T0=20-30 K) and Occhialini (2023):
    z_lin_30 = (r_lin_exp - sc_results[30.0][0]) / sr_lin
    z_R70_30 = (sc_results[30.0][1] - R70_exp) / sR70
    z_Tst_30 = (62.5 - sc_results[30.0][3]) / 5.0
    print(f"  Exclusion of single-component T0=30 K (upper end of Raman B1g) vs Occhialini (2023):")
    print(f"    chi(90)/chi(150): {z_lin_30:.1f} sigma | R_post(70 K): {z_R70_30:.1f} sigma | "
          f"T*_XLD(0.132%): {z_Tst_30:.1f} sigma")
    assert z_lin_30 > 5.0 and z_R70_30 > 6.0 and z_Tst_30 > 9.0
    # Verify T0=75-77 K reproduces T*_XLD = 62.5 +/- 5.0 K under finite strain eps_B1g = 0.132%-0.20%:
    assert 58.0 < sc_results[75.0][4] < 65.0 and 63.0 < sc_results[75.0][3] < 70.0

    # 1B. Exact Partial-Clamping Exclusion Theorem (against Occhialini 2023 Fig. S14)
    # F = 0.5*C_S^0*eps^2 + 0.5*C_clamp*(eps - eps_plat)^2 - lam*eps*psi + 0.5*alpha*(T-T0)*psi^2
    # => T0_eff = T0 + eta*(Ts - T0), eta = C_S^0/(C_S^0 + C_clamp),
    #    eps(T)/eps_plat = (1 - eta)*(T - T0)/(T - T0_eff).
    print("\n(1B) Exact Partial-Clamping Exclusion Theorem:")
    for T0_true in [20.0, 25.0, 30.0]:
        T0_eff = 75.0
        eta = (T0_eff - T0_true) / (Ts - T0_true)
        C_ratio = (1.0 - eta) / eta
        # Verify by direct 2x2 linear solve against closed form:
        CS0 = 1.0
        Ccl = C_ratio * CS0
        alpha_u = 1.0
        lam_u = np.sqrt(CS0 * alpha_u * (Ts - T0_true))
        def solve_eps(T):
            M = np.array([[CS0 + Ccl, -lam_u], [-lam_u, alpha_u * (T - T0_true)]])
            return np.linalg.solve(M, np.array([Ccl, 0.0]))[0]
        r90_120_num = solve_eps(90.0) / solve_eps(120.0)
        r90_120_ana = ((90.0 - T0_true) / (120.0 - T0_true)) * ((120.0 - T0_eff) / (90.0 - T0_eff))
        r90_150_ana = ((90.0 - T0_true) / (150.0 - T0_true)) * ((150.0 - T0_eff) / (90.0 - T0_eff))
        assert abs(r90_120_num - r90_120_ana) < 1e-12
        print(f"  T0={T0_true:4.1f} K -> T0_eff=75.0 K: eta={eta:.3f} (C_clamp/C_S^0={C_ratio:.3f}), "
              f"eps(90)/eps(120)={r90_120_ana:.3f} (+{(r90_120_ana-1)*100:.1f}%), "
              f"eps(90)/eps(150)={r90_150_ana:.3f} (+{(r90_150_ana-1)*100:.1f}%)")
        assert r90_120_ana >= 2.00  # >= +100% strain surge, directly refuted by XRD +/-0.03% & peak C ~10%

    # 1C. Exact Two-Component Concavity / Convexity Theorem & 5-Probe Reconciliation
    # Verify algebraically & numerically:
    # For any diagonal probe chi_PP(T) = R_+/(T-T_+) + R_-/(T-T_-) with R_+, R_- >= 0:
    #   d^2(chi_PP^-1)/dT^2 = -2 * R_+ * R_- * (T_+ - T_-)^2 / (R_+(T-T_-) + R_-(T-T_+))^3 <= 0 (CONCAVE => T_app <= T_+)
    # For pure off-diagonal cross-response chi_12(T) = g / [(T-T_+)(T-T_-)]:
    #   d^2(chi_12^-1)/dT^2 = +2 / g > 0 (STRICTLY CONVEX => T_app > T_+)
    print("\n(1C) Exact Two-Component Concavity/Convexity Theorem & 5-Probe Reconciliation:")

    def verify_2comp_model(label, T1, T2, g, lam1_frac, b1, b2):
        Tp = 0.5 * (T1 + T2 + np.sqrt((T1 - T2) ** 2 + 4.0 * g ** 2))
        Tm = 0.5 * (T1 + T2 - np.sqrt((T1 - T2) ** 2 + 4.0 * g ** 2))
        u1 = lam1_frac
        u2 = np.sqrt(1.0 - u1 ** 2)
        denom = u1 ** 2 * (Ts - T2) + u2 ** 2 * (Ts - T1) + 2.0 * u1 * u2 * g
        L = np.sqrt((Ts - Tp) * (Ts - Tm) / denom)
        l1, l2 = L * u1, L * u2

        def chi_mat(T):
            return np.linalg.inv(np.array([[T - T1, -g], [-g, T - T2]]))

        # Check exact concavity of diagonal chi_11^-1 & chi_22^-1 and convexity of cross chi_12^-1 at T=120 K:
        dt = 1e-3
        Tchk = 120.0
        d2_inv_c11 = (1.0 / chi_mat(Tchk + dt)[0, 0] - 2.0 / chi_mat(Tchk)[0, 0] + 1.0 / chi_mat(Tchk - dt)[0, 0]) / dt ** 2
        d2_inv_c22 = (1.0 / chi_mat(Tchk + dt)[1, 1] - 2.0 / chi_mat(Tchk)[1, 1] + 1.0 / chi_mat(Tchk - dt)[1, 1]) / dt ** 2
        d2_inv_c12 = (1.0 / chi_mat(Tchk + dt)[0, 1] - 2.0 / chi_mat(Tchk)[0, 1] + 1.0 / chi_mat(Tchk - dt)[0, 1]) / dt ** 2
        assert d2_inv_c11 < 0.0 and d2_inv_c22 < 0.0
        assert abs(d2_inv_c12 - 2.0 / g) < 1e-4

        dPhi = lambda T: (chi_mat(T) @ np.array([l1, l2]))[0]
        chi11 = lambda T: chi_mat(T)[0, 0]
        chi22 = lambda T: chi_mat(T)[1, 1]

        Ts_r = np.linspace(90.0, 250.0, 81)
        T_ram_o = float(curve_fit(lambda t, A, T0: A / (t - T0), Ts_r, [chi11(t) for t in Ts_r], p0=[1.0, Tp])[0][1])
        T_ram_s = float(curve_fit(lambda t, A, T0: A / (t - T0), Ts_r, [chi22(t) for t in Ts_r], p0=[1.0, Tp])[0][1])
        # Diagonal probes strictly satisfy T_app <= T_+!
        assert T_ram_o <= Tp + 1e-6 and T_ram_s <= Tp + 1e-6

        r90_150 = dPhi(90.0) / dPhi(150.0)
        T0_xld_lin = (r90_150 * 90.0 - 150.0) / (r90_150 - 1.0)

        def solve_free(T):
            def fg(x):
                P, p = x
                e = l1 * P + l2 * p
                val = (0.5 * (T - T1) * P ** 2 + 0.5 * (T - T2) * p ** 2 - g * P * p
                       + 0.25 * b1 * P ** 4 + 0.25 * b2 * p ** 4 - 0.5 * e ** 2)
                grad = np.array([(T - T1) * P - g * p + b1 * P ** 3 - l1 * e,
                                 (T - T2) * p - g * P + b2 * p ** 3 - l2 * e])
                return val, grad
            res = minimize(fg, np.array([0.5, 0.5]), jac=True, method="BFGS", options={"gtol": 1e-13})
            P, p = res.x
            return P, p, l1 * P + l2 * p

        def solve_clamp(T, eps):
            def fg(x):
                P, p = x
                val = (0.5 * (T - T1) * P ** 2 + 0.5 * (T - T2) * p ** 2 - g * P * p
                       + 0.25 * b1 * P ** 4 + 0.25 * b2 * p ** 4 - (l1 * P + l2 * p) * eps)
                grad = np.array([(T - T1) * P - g * p + b1 * P ** 3 - l1 * eps,
                                 (T - T2) * p - g * P + b2 * p ** 3 - l2 * eps])
                return val, grad
            res = minimize(fg, np.array([0.1, 0.1]), jac=True, method="BFGS", options={"gtol": 1e-13})
            return res.x

        rpost = {}
        for Tsub in [70.0, 50.0]:
            Ps, ps, _ = solve_free(Tsub)
            H = np.array([[Tsub - T1 + 3.0 * b1 * Ps ** 2, -g],
                          [-g, Tsub - T2 + 3.0 * b2 * ps ** 2]])
            rpost[Tsub] = float((np.linalg.inv(H) @ np.array([l1, l2]))[0] / dPhi(90.0))

        _, _, es0 = solve_free(10.0)
        efix = 0.5 * es0
        Pg = [solve_clamp(t, efix)[0] for t in T_fit]
        Tstar_xld = float(curve_fit(lambda t, A, T0: A / (t - T0), T_fit, Pg, p0=[1.0, Tp])[0][1])
        p90 = solve_clamp(90.0, efix)[1]
        p120 = solve_clamp(120.0, efix)[1]

        print(f"  [{label}]")
        print(f"    Poles: T_+={Tp:.1f} K, T_-={Tm:.1f} K | Raman diag: T_app(oo)={T_ram_o:.1f} K, T_app(ss)={T_ram_s:.1f} K")
        print(f"    XLD lin chi(90)/chi(150)={r90_150:.2f} (T0_eff={T0_xld_lin:.1f} K), finite-eps T*={Tstar_xld:.1f} K")
        print(f"    XLD post-detwin: R(70K)={rpost[70.0]:.3f}, R(50K)={rpost[50.0]:.3f} | INS phi(120)/phi(90)={p120/p90:.2f}")
        return Tp, T_ram_o, T0_xld_lin, Tstar_xld, rpost[70.0], rpost[50.0], p120 / p90

    m_cross = verify_2comp_model("Spin-coupled cross-strain (T1=10, T2=55, g=16, lam1=0, b1=15)", 10.0, 55.0, 16.0, 0.0, 15.0, 1.0)
    m_deg   = verify_2comp_model("Near-degenerate strong-b1 (T1=45, T2=45, g=15, lam1=0, b1=20)", 45.0, 45.0, 15.0, 0.0, 20.0, 1.0)
    m_orb   = verify_2comp_model("Primary-orbital direct-strain (T1=55, T2=10, g=16, lam1=0.95)", 55.0, 10.0, 16.0, 0.95, 1.0, 1.0)

    # Assert exact separation: cross-coupled achieves T0_XLD > T_+ > T_Raman AND T* ~ 60 K, while primary-orbital FAILS!
    assert m_cross[2] > m_cross[0] > m_cross[1]
    assert 15.0 < m_cross[1] < 25.0 and 73.0 < m_cross[2] < 78.0 and 57.5 < m_cross[3] < 65.0
    assert m_cross[4] < 0.36 and m_cross[5] < 0.18 and m_cross[6] > 0.60
    assert m_orb[1] > 55.0 and m_orb[2] < 62.0 and m_orb[3] < 38.0  # fails Raman, linear XLD, and finite-strain XLD
    print(f"  [PASS] Module 1 verified in {time.time()-t0:.2f} s.\n")


# =============================================================================
# MODULE 2: AUDIT OF LIU ET AL. (2025) S=1 J1-K-J2 MODEL (SU(3), LSW, N=8 & N=12 ED)
# =============================================================================
def run_module_2():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 2: S=1 J1-K-J2 AUDIT (SU(3) NO-GO, K2-CANCELLATION, LSW+ZPE, N=8,12 ED)")
    print("=" * 78)

    # 2A. Exact spin-1 3x3 operators and SU(3) site-factorized bond expectations
    Sx = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=float) / np.sqrt(2.0)
    Sy = np.array([[0, -1j, 0], [1j, 0, -1j], [0, 1j, 0]], dtype=complex) / np.sqrt(2.0)
    Sz = np.array([[1, 0, 0], [0, 0, 0], [0, 0, -1]], dtype=float)
    I3 = np.eye(3, dtype=complex)
    SdotS = (np.kron(Sx, Sx) + np.kron(Sy, Sy) + np.kron(Sz, Sz)).real
    SdotS2 = SdotS @ SdotS
    # Exact SU(3) quadrupolar operator Q_i . Q_j = 2*(S_i.S_j)^2 + (S_i.S_j) - (8/3)*I
    # Verify against explicit 5-component traceless symmetric tensor Q^a:
    Q_list = [
        Sz @ Sz - (2.0 / 3.0) * I3,
        (Sx @ Sx - Sy @ Sy) / np.sqrt(3.0),
        (Sx @ Sy + Sy @ Sx) / np.sqrt(3.0),
        (Sy @ Sz + Sz @ Sy) / np.sqrt(3.0),
        (Sz @ Sx + Sx @ Sz) / np.sqrt(3.0),
    ]
    # Standard normalization: sum_a Q_i^a Q_j^a (with Q^0 = (3Sz^2-2)/sqrt(3)) -> 2*(S.S)^2 + S.S - 8/3
    Q_std = [np.sqrt(3.0) * q for q in Q_list]
    QdotQ = sum(np.kron(q, q) for q in Q_std).real
    assert np.max(np.abs(QdotQ - (2.0 * SdotS2 + SdotS - (8.0 / 3.0) * np.eye(9)))) < 1e-12

    # Site-factorized S=1 states: |+1>, |-1> (dipolar), |x>=(|-1>-|+1>)/sqrt(2), |y>=i(|-1>+|+1>)/sqrt(2), |z>=|0> (quadrupolar)
    st_p = np.array([1.0, 0.0, 0.0], dtype=complex)
    st_m = np.array([0.0, 0.0, 1.0], dtype=complex)
    st_z = np.array([0.0, 1.0, 0.0], dtype=complex)
    st_x = (st_m - st_p) / np.sqrt(2.0)
    # Spin-1 eigenstate |S^x = +1> = (1/2, 1/sqrt(2), 1/2)^T for exact (pi/2, pi) AFM* orthogonal bond check
    st_xp = np.array([0.5, 1.0 / np.sqrt(2.0), 0.5], dtype=complex)

    def bond_exp(v1, v2):
        ket = np.kron(v1, v2)
        return float(np.real(ket.conj() @ SdotS @ ket)), float(np.real(ket.conj() @ SdotS2 @ ket))

    e_FM = bond_exp(st_p, st_p)    # (+1, +1)
    e_AF = bond_exp(st_p, st_m)    # (-1, +2)
    e_OR = bond_exp(st_p, st_xp)   # ( 0, +5/4)  orthogonal S=1 dipoles in (pi/2, pi) AFM*
    e_FQ = bond_exp(st_z, st_z)    # ( 0, +2)
    e_AQ = bond_exp(st_x, st_z)    # ( 0, +1)
    assert np.allclose(e_FM, (1.0, 1.0))
    assert np.allclose(e_AF, (-1.0, 2.0))
    assert np.allclose(e_OR, (0.0, 1.25))
    assert np.allclose(e_FQ, (0.0, 2.0))
    assert np.allclose(e_AQ, (0.0, 1.0))

    print("\n(2A) Exact Quantum S=1 SU(3) Site-Factorized Energies & K2-Cancellation Theorem:")
    print(f"  Verified S=1 bond expectations (<S.S>, <(S.S)^2>): FM={e_FM}, AF={e_AF}, Orth={e_OR}, FQ={e_FQ}, AFQ={e_AQ}")

    # Exact energies per site (2 NN, 2 NNN, 2 3rd-NN bonds/site; matches Hu et al. PRR 2020 Eqs. 151-155 + const 2(K1+K2+K3)):
    #   Neel (pi,pi)     : 2*AF(NN) + 2*FM(NNN) + 2*FM(3NN)       = -2J1 + 2J2 + 2J3 + 4K1 + 2K2 + 2K3
    #   CAFM (pi,0)      : (AF+FM)(NN) + 2*AF(NNN) + 2*FM(3NN)    = -2J2 + 2J3 + 3K1 + 4K2 + 2K3
    #   AFM* (pi/2,pi)   : (AF+OR)(NN) + 2*OR(NNN) + (AF+FM)(3NN) = -J1 + (13/4)K1 + (5/2)K2 + 3K3
    #   FQ (0,0)         : 2*FQ(NN) + 2*FQ(NNN) + 2*FQ(3NN)       = 4K1 + 4K2 + 4K3
    #   AFQ (pi,0)       : (FQ+AQ)(NN) + 2*AQ(NNN) + 2*FQ(3NN)    = 3K1 + 2K2 + 4K3
    def su3_energies(J1, J2, J3, K1, K2, K3):
        return {
            "Neel (pi,pi)":   -2*J1 + 2*J2 + 2*J3 + 4.00*K1 + 2.0*K2 + 2.0*K3,
            "CAFM (pi,0)":    -2*J2 + 2*J3        + 3.00*K1 + 4.0*K2 + 2.0*K3,
            "AFM* (pi/2,pi)": -1*J1               + 3.25*K1 + 2.5*K2 + 3.0*K3,
            "FQ (0,0)":                             4.00*K1 + 4.0*K2 + 4.0*K3,
            "AFQ (pi,0)":                           3.00*K1 + 2.0*K2 + 4.0*K3,
        }

    # Liu et al. (2025) Nat. Commun. fitted FeSe parameters:
    J1_f, K_f, J2_f = 29.9, 11.9, 11.0  # meV (K1 = -K_f)
    # Exact K2-cancellation theorem:
    # E_AFQ - E_Neel = (3K1 + 2K2 + 4K3) - (-2J1 + 2J2 + 2J3 + 4K1 + 2K2 + 2K3)
    #                = 2J1 - 2J2 - 2J3 - K1 + 0*K2 + 2K3 !
    K3_crit_neel = -(J1_f - J2_f + 0.5 * K_f)  # -24.85 meV (for J3=0)
    K2_crit_fq = 0.5 * K_f                     # +5.95 meV
    print(f"  Liu (2025) FeSe fit: J1={J1_f}, K={K_f}, J2={J2_f} meV (J2/J1={J2_f/J1_f:.3f}, K/J1={K_f/J1_f:.3f})")
    print(f"  Exact K2-cancellation theorem: dE(AFQ - Neel)/dK2 == 0 identically!")
    print(f"  Exact stabilization bounds for (pi,0) AFQ at Liu (2025) FeSe (J3=0):")
    print(f"    vs Neel : -K3 > J1 - J2 + |K1|/2 = {-K3_crit_neel:.2f} meV ({-K3_crit_neel/K_f:.2f} * |K1|)")
    print(f"    vs FQ   :  K2 > |K1|/2           = {K2_crit_fq:.2f} meV")
    print(f"    vs CAFM :  K2 - K3 > J2          = {J2_f:.1f} meV")
    print(f"    vs AFM* : -K3 + K2/2 > J1 + |K1|/4 = {J1_f + 0.25*K_f:.3f} meV")

    for lbl, K2v, K3v in [("Minimal K2=K3=0", 0.0, 0.0), ("Hu20 -K1=K2=-K3=K", K_f, -K_f),
                          ("Beyond bound K2=11.9, K3=-28", K_f, -28.0)]:
        en = su3_energies(J1_f, J2_f, 0.0, -K_f, K2v, K3v)
        # Check exact K2 cancellation between Neel and AFQ:
        assert abs((en["AFQ (pi,0)"] - en["Neel (pi,pi)"]) - (2*J1_f - 2*J2_f + K_f + 2*K3v)) < 1e-12
        # Check exact agreement with Hu et al. (2020) Eqs. (151)-(155) for -K1=K2=-K3=K:
        if abs(K2v - K_f) < 1e-12 and abs(K3v + K_f) < 1e-12:
            assert abs((en["AFM* (pi/2,pi)"] - en["Neel (pi,pi)"]) - (J1_f - 2*J2_f + 0.25*K_f)) < 1e-12
        win = min(en, key=en.get)
        print(f"  SU(3) [{lbl:28s}]: Neel={en['Neel (pi,pi)']:+6.2f}, CAFM={en['CAFM (pi,0)']:+6.2f}, "
              f"AFM*={en['AFM* (pi/2,pi)']:+6.2f}, FQ={en['FQ (0,0)']:+6.2f}, AFQ={en['AFQ (pi,0)']:+6.2f} => {win}")
    # Assert no-go theorem for minimal J1-K-J2 (K2=K3=0): AFQ loses to FQ by +K and to CAFM by +2*J2!
    en_min = su3_energies(J1_f, J2_f, 0.0, -K_f, 0.0, 0.0)
    assert abs((en_min["AFQ (pi,0)"] - en_min["FQ (0,0)"]) - K_f) < 1e-12
    assert abs((en_min["AFQ (pi,0)"] - en_min["CAFM (pi,0)"]) - 2.0 * J2_f) < 1e-12
    assert en_min["Neel (pi,pi)"] < en_min["CAFM (pi,0)"] - 27.0

    # 2B. Classical + Linear Spin-Wave (LSW) Zero-Point Energy & Dispersion Stability Audit
    print("\n(2B) Classical & LSW Zero-Point Energy Audit at Liu (2025) FeSe:")
    J1a, J1b = J1_f + 2.0 * K_f, J1_f - 2.0 * K_f  # 53.7, 6.1 meV
    Nq = 128
    qs = np.linspace(0.0, 2.0 * np.pi, Nq, endpoint=False)
    QX, QY = np.meshgrid(qs, qs, indexing="ij")
    A_st = 2.0 * (J1a - J1b * (1.0 - np.cos(QY)) + 2.0 * J2_f)
    B_st = 2.0 * (J1a * np.cos(QX) + 2.0 * J2_f * np.cos(QX) * np.cos(QY))
    rad_st = A_st ** 2 - B_st ** 2
    assert rad_st.min() >= -1e-10  # Stripe is LOCALLY metastable (2*J2 - J1b = +15.9 > 0)!
    w_pi_pi2 = float(np.sqrt(max(0.0, (2*(J1a - J1b + 2*J2_f))**2 - (-2*J1a)**2)))
    w_pi_pi  = float(np.sqrt(max(0.0, (2*(J1a - 2*J1b + 2*J2_f))**2 - (-2*J1a + 4*J2_f)**2)))
    E_st_cl = -2.0 * J2_f - 2.0 * K_f
    ZPE_st = float(0.5 * np.mean(np.sqrt(np.maximum(rad_st, 0.0)) - A_st))

    A_ne = 4.0 * J1a - 4.0 * J2_f * (1.0 - np.cos(QX) * np.cos(QY))
    B_ne = 2.0 * J1a * (np.cos(QX) + np.cos(QY))
    rad_ne = A_ne ** 2 - B_ne ** 2
    assert rad_ne.min() >= -1e-10
    E_ne_cl = -2.0 * J1_f + 2.0 * J2_f - 2.0 * K_f
    ZPE_ne = float(0.5 * np.mean(np.sqrt(np.maximum(rad_ne, 0.0)) - A_ne))
    dE_cl = E_st_cl - E_ne_cl
    dE_lsw = (E_st_cl + ZPE_st) - (E_ne_cl + ZPE_ne)
    print(f"  Stripe LSW locally metastable (2*J2 - J1b = {2*J2_f - J1b:+.1f} meV > 0): "
          f"w(pi,pi/2)={w_pi_pi2:.2f} meV, w(pi,pi)={w_pi_pi:.2f} meV")
    print(f"  Classical: E_Neel={E_ne_cl:.2f}, E_Stripe={E_st_cl:.2f} => Neel wins by {dE_cl:+.2f} meV/Fe")
    print(f"  LSW + ZPE: E_Neel={E_ne_cl+ZPE_ne:.2f} (ZPE={ZPE_ne:.2f}), E_Stripe={E_st_cl+ZPE_st:.2f} (ZPE={ZPE_st:.2f}) "
          f"=> Neel advantage WIDENS to {dE_lsw:+.2f} meV/Fe!")
    assert abs(dE_cl - 15.80) < 0.05 and dE_lsw > 21.8

    # 2C. Exact Quantum Lanczos Diagonalization on N=8 (C4 torus) & N=12 Torus
    def build_torus(T1, T2):
        M = np.array([[T1[0], T2[0]], [T1[1], T2[1]]], dtype=float)
        N_s = int(round(abs(np.linalg.det(M))))
        Minv = np.linalg.inv(M)
        sites, idx_map = [], {}
        R = int(max(abs(T1[0]) + abs(T2[0]), abs(T1[1]) + abs(T2[1]))) + 2
        for x in range(-R, R + 1):
            for y in range(-R, R + 1):
                uv = Minv @ np.array([x, y], dtype=float)
                u, v = uv[0] - np.floor(uv[0] + 1e-10), uv[1] - np.floor(uv[1] + 1e-10)
                key = (round(u, 7), round(v, 7))
                if key not in idx_map:
                    idx_map[key] = len(sites)
                    sites.append((x, y))
        assert len(sites) == N_s
        def wrap(x, y):
            uv = Minv @ np.array([x, y], dtype=float)
            u, v = uv[0] - np.floor(uv[0] + 1e-10), uv[1] - np.floor(uv[1] + 1e-10)
            return idx_map[(round(u, 7), round(v, 7))]
        b1, b2, b3 = [], [], []
        for i, (x, y) in enumerate(sites):
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]: b1.append((i, wrap(x + dx, y + dy)))
            for dx, dy in [(1, 1), (1, -1), (-1, 1), (-1, -1)]: b2.append((i, wrap(x + dx, y + dy)))
            for dx, dy in [(2, 0), (-2, 0), (0, 2), (0, -2)]: b3.append((i, wrap(x + dx, y + dy)))
        return sites, b1, b2, b3

    def build_sz0_basis(N_s):
        # Recursive exact generator for sum_i (trit_i - 1) == 0 (much faster than brute 3^N)
        res = []
        pow3 = [3 ** i for i in range(N_s)]
        def rec(pos, s_rem, val):
            left = N_s - pos
            if abs(s_rem) > left:
                return
            if pos == N_s:
                res.append(val)
                return
            p3 = pow3[pos]
            rec(pos + 1, s_rem - 1, val)
            rec(pos + 1, s_rem,     val + p3)
            rec(pos + 1, s_rem + 1, val + 2 * p3)
        rec(0, 0, 0)
        arr = np.array(res, dtype=np.int64)
        arr.sort()
        return arr

    def build_bond_op(N_s, basis, bonds, op2_mat):
        dim = len(basis)
        pow3 = 3 ** np.arange(N_s, dtype=np.int64)
        trits = (basis[:, None] // pow3[None, :]) % 3
        pair_w = {}
        for i, j in bonds:
            if i == j:
                continue
            a, b = (i, j) if i < j else (j, i)
            pair_w[(a, b)] = pair_w.get((a, b), 0.0) + 0.5
        nz = []
        for t1 in range(3):
            for t2 in range(3):
                r = 3 * t1 + t2
                for u1 in range(3):
                    for u2 in range(3):
                        c = 3 * u1 + u2
                        if abs(op2_mat[r, c]) > 1e-12 and (t1 + t2 == u1 + u2):
                            nz.append((t1, t2, u1, u2, op2_mat[r, c]))
        rows_l, cols_l, vals_l = [], [], []
        for (i, j), w in pair_w.items():
            ti, tj = trits[:, i], trits[:, j]
            for t1, t2, u1, u2, mel in nz:
                cols = np.where((ti == u1) & (tj == u2))[0]
                if len(cols) == 0:
                    continue
                new_vals = basis[cols] + (t1 - u1) * pow3[i] + (t2 - u2) * pow3[j]
                rows = np.searchsorted(basis, new_vals)
                rows_l.append(rows)
                cols_l.append(cols)
                vals_l.append(np.full(len(cols), w * mel))
        return csr_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(dim, dim))

    def run_ed_cluster(name, T1, T2, models):
        sites, b1, b2, b3 = build_torus(T1, T2)
        N_s = len(sites)
        basis = build_sz0_basis(N_s)
        H_J1 = build_bond_op(N_s, basis, b1, SdotS)
        H_K1 = build_bond_op(N_s, basis, b1, SdotS2)
        H_J2 = build_bond_op(N_s, basis, b2, SdotS)
        H_K2 = build_bond_op(N_s, basis, b2, SdotS2)
        H_J3 = build_bond_op(N_s, basis, b3, SdotS)
        H_K3 = build_bond_op(N_s, basis, b3, SdotS2)
        S0_ops = [None if j == 0 else build_bond_op(N_s, basis, [(0, j), (j, 0)], SdotS) for j in range(N_s)]
        Q0_ops = [None if j == 0 else build_bond_op(N_s, basis, [(0, j), (j, 0)], QdotQ) for j in range(N_s)]
        r0 = np.array(sites[0])
        print(f"\n(2C) Exact Quantum S=1 Lanczos ED on {name} (N={N_s}, Sz=0 dim={len(basis)}):")
        out = {}
        for tag, J1, J2, J3, K1, K2, K3 in models:
            H = J1 * H_J1 + K1 * H_K1 + J2 * H_J2 + K2 * H_K2 + J3 * H_J3 + K3 * H_K3
            ev, vec = eigsh(H, k=2, which="SA", tol=1e-9)
            idx = np.argsort(ev)
            psi = vec[:, idx[0]]
            cS = np.array([2.0] + [float(psi @ (S0_ops[j] @ psi)) for j in range(1, N_s)])
            cQ = np.array([16.0 / 3.0] + [float(psi @ (Q0_ops[j] @ psi)) for j in range(1, N_s)])
            def sf(corr, q):
                return sum(corr[j] * np.cos(q[0] * (sites[j][0] - r0[0]) + q[1] * (sites[j][1] - r0[1])) for j in range(N_s)) / N_s
            mS_pp = sf(cS, (np.pi, np.pi))
            mS_p0 = 0.5 * (sf(cS, (np.pi, 0.0)) + sf(cS, (0.0, np.pi)))
            mQ_00 = sf(cQ, (0.0, 0.0))
            mQ_p0 = 0.5 * (sf(cQ, (np.pi, 0.0)) + sf(cQ, (0.0, np.pi)))
            out[tag] = (ev[idx[0]] / N_s, mS_pp, mS_p0, mQ_00, mQ_p0)
            print(f"  {tag:36s}: E0/N={ev[idx[0]]/N_s:+7.2f} | "
                  f"mS^2(pi,pi)={mS_pp:.3f}, mS^2(pi,0)={mS_p0:.3f} | "
                  f"mQ^2(0,0)={mQ_00:.3f}, mQ^2(pi,0)={mQ_p0:.3f}")
        return out

    models_N8 = [
        ("FeSe Liu25 minimal (K2=K3=0)",      29.9, 11.0, 0.0, -11.9,  0.0,   0.0),
        ("FeSe Liu25 + Hu20 (-K1=K2=-K3=K)",  29.9, 11.0, 0.0, -11.9, 11.9, -11.9),
        ("FeSe Liu25 + K2=11.9, K3=-28",      29.9, 11.0, 0.0, -11.9, 11.9, -28.0),
        ("NaFeAs Liu25 minimal (K2=K3=0)",    28.8, 13.4, 0.0, -11.2,  0.0,   0.0),
        ("BaFe2As2 Liu25 minimal (K2=K3=0)",  23.5, 15.0, 0.0, -16.1,  0.0,   0.0),
        ("Hu20 CAFM benchmark (J2=1.5,K=0.4)",20.0, 30.0, 0.0,  -8.0,  8.0,  -8.0),
        ("Hu20 AFQ benchmark (J2=1.5,K=0.8)", 20.0, 30.0, 0.0, -16.0, 16.0, -16.0),
    ]
    ed8 = run_ed_cluster("C4-symmetric torus (2,2)x(2,-2)", (2, 2), (2, -2), models_N8)

    models_N12 = [
        ("FeSe Liu25 minimal (K2=K3=0)",      29.9, 11.0, 0.0, -11.9,  0.0,   0.0),
        ("FeSe Liu25 + Hu20 (-K1=K2=-K3=K)",  29.9, 11.0, 0.0, -11.9, 11.9, -11.9),
        ("FeSe Liu25 + K2=11.9, K3=-28",      29.9, 11.0, 0.0, -11.9, 11.9, -28.0),
        ("Hu20 CAFM benchmark (J2=1.5,K=0.4)",20.0, 30.0, 0.0,  -8.0,  8.0,  -8.0),
        ("Hu20 AFQ benchmark (J2=1.5,K=0.8)", 20.0, 30.0, 0.0, -16.0, 16.0, -16.0),
    ]
    ed12 = run_ed_cluster("12-site torus (2,2)x(2,-4)", (2, 2), (2, -4), models_N12)

    # Assert all ED conclusions:
    # 1. Benchmarks cleanly separate CAFM vs (pi,0) AFQ!
    assert ed12["Hu20 CAFM benchmark (J2=1.5,K=0.4)"][2] > 5.0 * ed12["Hu20 CAFM benchmark (J2=1.5,K=0.4)"][1]
    assert ed12["Hu20 AFQ benchmark (J2=1.5,K=0.8)"][4] > 0.85 and ed12["Hu20 AFQ benchmark (J2=1.5,K=0.8)"][1] < 0.12
    # 2. Liu (2025) FeSe minimal AND +Hu20 are BOTH deep in (pi,pi) Neel (>9x over (pi,0) on N=8, >12x on N=12)!
    assert ed8["FeSe Liu25 minimal (K2=K3=0)"][1] > 9.0 * ed8["FeSe Liu25 minimal (K2=K3=0)"][2]
    assert ed12["FeSe Liu25 minimal (K2=K3=0)"][1] > 12.0 * ed12["FeSe Liu25 minimal (K2=K3=0)"][2]
    assert ed12["FeSe Liu25 + Hu20 (-K1=K2=-K3=K)"][1] > 12.0 * ed12["FeSe Liu25 + Hu20 (-K1=K2=-K3=K)"][2]
    # 3. Crossing our exact -K3 > 24.85 meV bound flips FeSe into suppressed-dipole / dominant (pi,0) AFQ!
    assert ed8["FeSe Liu25 + K2=11.9, K3=-28"][4] > 1.0 and ed8["FeSe Liu25 + K2=11.9, K3=-28"][1] < 0.05
    assert ed12["FeSe Liu25 + K2=11.9, K3=-28"][4] > 0.70 and ed12["FeSe Liu25 + K2=11.9, K3=-28"][1] < 0.20
    print(f"  [PASS] Module 2 verified in {time.time()-t0:.2f} s.\n")


# =============================================================================
# MODULE 3: MICROSCOPIC BULK FeSe AUDIT (RHODES 2021 5/10-ORB TB + SOC + RPA/AL)
# =============================================================================
def run_module_3():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 3: MICROSCOPIC BULK FeSe AUDIT (RHODES 2021 TB + SOC + RPA + AL)")
    print("=" * 78)

    # Exact orbital angular momentum matrices in [d_xy, d_x2-y2, d_xz, d_yz, d_z2] basis
    # (Rhodes et al., npj Quantum Mater. 6, 45 (2021), arXiv:2009.00507, SM Note 4)
    lx = np.array([[0, 0, -1j, 0, 0], [0, 0, 0, 1j, 0], [1j, 0, 0, 0, 0],
                   [0, -1j, 0, 0, -np.sqrt(3)*1j], [0, 0, 0, np.sqrt(3)*1j, 0]], dtype=complex)
    ly = np.array([[0, 0, 0, 1j, 0], [0, 0, 1j, 0, 0], [0, -1j, 0, 0, np.sqrt(3)*1j],
                   [-1j, 0, 0, 0, 0], [0, 0, -np.sqrt(3)*1j, 0, 0]], dtype=complex)
    lz = np.array([[0, 2j, 0, 0, 0], [-2j, 0, 0, 0, 0], [0, 0, 0, -1j, 0],
                   [0, 0, 1j, 0, 0], [0, 0, 0, 0, 0]], dtype=complex)
    I2 = np.eye(2, dtype=complex); I5 = np.eye(5, dtype=complex)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    Sx10 = 0.5 * np.kron(sx, I5); Sy10 = 0.5 * np.kron(sy, I5); Sz10 = 0.5 * np.kron(sz, I5)
    Lx10 = np.kron(I2, lx); Ly10 = np.kron(I2, ly); Lz10 = np.kron(I2, lz)

    # Exact SU(2) angular momentum algebra and [J_i, L.S] = 0 checks
    assert np.max(np.abs((lx @ ly - ly @ lx) - 1j * lz)) < 1e-14
    assert np.max(np.abs((ly @ lz - lz @ ly) - 1j * lx)) < 1e-14
    assert np.max(np.abs((lz @ lx - lx @ lz) - 1j * ly)) < 1e-14
    assert np.allclose(np.linalg.eigvalsh(lx @ lx + ly @ ly + lz @ lz), 6.0)
    LdotS = Lx10 @ Sx10 + Ly10 @ Sy10 + Lz10 @ Sz10
    for Li, Si in [(Lx10, Sx10), (Ly10, Sy10), (Lz10, Sz10)]:
        Ji = Li + Si
        assert np.max(np.abs(Ji @ LdotS - LdotS @ Ji)) < 1e-14

    def build_H_blocks(kx, ky, kz=0.0):
        """Eschrig-Koepernik (2009) / Rhodes et al. (2021) ARPES-fitted bulk FeSe hoppings (eV)."""
        k1 = kx + ky; k2 = -kx + ky
        ck1, ck2 = np.cos(k1), np.cos(k2); sk1, sk2 = np.sin(k1), np.sin(k2)
        ckx, cky = np.cos(kx), np.cos(ky); skx, sky = np.sin(kx), np.sin(ky)
        c2kx, c2ky = np.cos(2*kx), np.cos(2*ky); s2kx, s2ky = np.sin(2*kx), np.sin(2*ky)
        ckz, skz = np.cos(kz), np.sin(kz); epkz, emkz = np.exp(1j*kz), np.exp(-1j*kz)
        # 2D parameters (Rhodes 2021 SM Note 4)
        t11_11=0.01818; t10_16=-0.03133; t11_33=0.02433; t20_11=0.00093; t21_16=-0.00231; t20_33=0.00096
        t11_13=-0.01226j; t10_18=0.11516j; t02_33=-0.00717; t11_15=-0.01817; t10_27=-0.04988; t22_33=0.00758
        t11_22=-0.01669; t10_29=-0.09492j; t10_38=0.00868; t11_23=0.01484j; t10_2_10=0.059659; t21_38=-0.00493
        t11_34=0.01650; t11_35=0.00569j; t10_4_10=-0.00902j; t10_49=0.05023; t21_49=-0.00008
        eps1=0.03405; eps2=0.0200; eps3=0.00310; eps4=0.00310; eps5=-0.19398
        # 3D parameters (Rhodes 2021 SM Note 4)
        t101_16=0.00270; t001_11=0.0; t201_14=0.00950j; t121_16=-0.00283; t111_11=0.0; t101_19=0.00333j
        t101_18=0.00150j; t201_11=0.00013; t121_19=0.00517j; t001_33=0.00183; t101_38=0.00300; t121_49=0.00100
        t201_33=-0.00133; t121_38=-0.00050; t101_49=0.00217; t021_33=0.00333; t101_39=0.00250

        shape = kx.shape
        Hpp = np.zeros(shape + (5, 5), dtype=complex)
        Hpm = np.zeros(shape + (5, 5), dtype=complex)
        Hpp[...,0,0] = eps1 + 2*t11_11*(ck1+ck2) + 2*t20_11*(np.cos(2*k1)+np.cos(2*k2)) + (2*t001_11+4*t111_11*(ck1+ck2)+4*t201_11*(c2kx+c2ky))*ckz
        Hpp[...,0,2] = 2j*t11_13*(sk1-sk2) - 4*t201_14*s2ky*skz
        Hpp[...,0,3] = 2j*t11_13*(sk1+sk2) - 4*t201_14*s2kx*skz
        Hpp[...,0,4] = 2*t11_15*(ck1-ck2)
        Hpp[...,1,1] = eps2 + 2*t11_22*(ck1+ck2)
        Hpp[...,1,2] = 2j*t11_23*(sk1+sk2)
        Hpp[...,1,3] = 2j*t11_23*(-sk1+sk2)
        Hpp[...,2,2] = eps3 + 2*t11_33*(ck1+ck2) + 2*t20_33*c2kx + 2*t02_33*c2ky + 4*t22_33*c2kx*c2ky + (2*t001_33+4*t201_33*c2kx+4*t021_33*c2ky)*ckz
        Hpp[...,2,3] = 2*t11_34*(ck1-ck2)
        Hpp[...,2,4] = 2j*t11_35*(sk1+sk2)
        Hpp[...,3,3] = eps4 + 2*t11_33*(ck1+ck2) + 2*t02_33*c2kx + 2*t20_33*c2ky + 4*t22_33*c2kx*c2ky + (2*t001_33+4*t021_33*c2kx+4*t201_33*c2ky)*ckz
        Hpp[...,3,4] = 2j*t11_35*(sk1-sk2)
        Hpp[...,4,4] = eps5

        Hpm[...,0,0] = 2*t10_16*(ckx+cky) + 2*t21_16*((ck1+ck2)*(ckx+cky)-sk1*(skx+sky)+sk2*(skx-sky)) + 4*t101_16*(ckx+cky)*ckz + 2*t121_16*((np.cos(k1+ky)+np.cos(k1+kx))*epkz+(np.cos(k2+ky)+np.cos(k2-kx))*emkz)
        Hpm[...,0,2] = 2j*t10_18*skx - 4*(t101_18*skx+t101_19*sky)*skz + 2j*t121_19*(np.sin(k1+ky)*epkz-np.sin(k2+ky)*emkz)
        Hpm[...,0,3] = 2j*t10_18*sky - 4*(t101_19*skx+t101_18*sky)*skz + 2j*t121_19*(np.sin(k1+kx)*epkz+np.sin(k2-kx)*emkz)
        Hpm[...,1,1] = 2*t10_27*(ckx+cky)
        Hpm[...,1,2] = -2j*t10_29*sky
        Hpm[...,1,3] = 2j*t10_29*skx
        Hpm[...,1,4] = 2*t10_2_10*(ckx-cky)
        Hpm[...,2,2] = 2*t10_38*ckx+2*t10_49*cky + 2*t21_38*((ck1+ck2)*ckx-(sk1-sk2)*skx) + 2*t21_49*((ck1+ck2)*cky-(sk1+sk2)*sky) + 4*(t101_38*ckx+t101_49*cky)*ckz + 2*t121_38*(np.cos(k1+kx)*epkz+np.cos(k2-kx)*emkz) + 2*t121_49*(np.cos(k1+ky)*epkz+np.cos(k2+ky)*emkz)
        Hpm[...,2,3] = 4j*t101_39*(ckx+cky)*skz
        Hpm[...,2,4] = 2j*t10_4_10*sky
        Hpm[...,3,3] = 2*t10_49*ckx+2*t10_38*cky + 2*t21_49*((ck1+ck2)*ckx-(sk1-sk2)*skx) + 2*t21_38*((ck1+ck2)*cky-(sk1+sk2)*sky) + 4*(t101_49*ckx+t101_38*cky)*ckz + 2*t121_49*(np.cos(k1+kx)*epkz+np.cos(k2-kx)*emkz) + 2*t121_38*(np.cos(k1+ky)*epkz+np.cos(k2+ky)*emkz)
        Hpm[...,3,4] = 2j*t10_4_10*skx
        for i in range(5):
            for j in range(i + 1, 5):
                Hpp[..., j, i] = np.conj(Hpp[..., i, j])
                Hpm[..., j, i] = Hpm[..., i, j]  # symmetric per Eschrig-Koepernik Eq. (5)
        return Hpp, Hpm

    def build_H5(kx, ky, kz=0.0):
        Hpp, Hpm = build_H_blocks(kx, ky, kz)
        return Hpp - Hpm

    # Verify exact 10-orbital (2-Fe) vs 5-orbital (1-Fe) folding equivalence at kz=0, pi and Kramers at kz=pi/2!
    kx_t, ky_t = np.array([0.37]), np.array([1.12])
    for kz_t in [0.0, np.pi]:
        Hpp, Hpm = build_H_blocks(kx_t, ky_t, kz_t)
        H10_2fe = np.block([[Hpp[0], Hpm[0]], [Hpm[0].conj(), Hpp[0].conj()]])
        e10 = np.sort(np.linalg.eigvalsh(H10_2fe))
        e5 = np.sort(np.concatenate([np.linalg.eigvalsh(build_H5(kx_t, ky_t, kz_t)[0]),
                                     np.linalg.eigvalsh(build_H5(kx_t + np.pi, ky_t + np.pi, kz_t)[0])]))
        assert np.max(np.abs(e10 - e5)) < 1e-14
    Hpp_h, Hpm_h = build_H_blocks(kx_t, ky_t, 0.5 * np.pi)
    H10_h = np.block([[Hpp_h[0], Hpm_h[0]], [Hpm_h[0].conj(), Hpp_h[0].conj()]])
    Lx2 = np.kron(I2, lx); Ly2 = np.kron(I2, ly); Lz2 = np.kron(I2, lz)
    H20_h = np.block([[H10_h + 0.01*Lz2, 0.01*(Lx2 - 1j*Ly2)],
                      [0.01*(Lx2 + 1j*Ly2), H10_h - 0.01*Lz2]])
    e20_h = np.linalg.eigvalsh(H20_h)
    assert np.max(np.abs(e20_h[0::2] - e20_h[1::2])) < 1e-14
    print("\n(3A) Band Structure & Exact Symmetry Checks:")
    print(f"  SU(2) [l_i,l_j]=i*eps*l_k, [J_i,L.S]=0, 10-orb/5-orb folding & 20x20 Kramers(kz=pi/2): PASS (<1e-14)")

    def fermi(e, T):
        return 1.0 / (np.exp(np.clip(e / T, -200.0, 200.0)) + 1.0)

    def kanamori_matrices(U_hub, J_over_U):
        J = J_over_U * U_hub; Up = U_hub - 2.0 * J; Jp = J
        Gs = np.zeros((25, 25)); Gc = np.zeros((25, 25))
        for l1 in range(5):
            for l2 in range(5):
                r = 5 * l1 + l2
                for l3 in range(5):
                    for l4 in range(5):
                        c = 5 * l3 + l4
                        if l1 == l2 == l3 == l4:
                            Gs[r, c] = U_hub; Gc[r, c] = -U_hub
                        elif l1 == l3 and l2 == l4 and l1 != l2:
                            Gs[r, c] = Up; Gc[r, c] = Up - 2.0 * J
                        elif l1 == l2 and l3 == l4 and l1 != l3:
                            Gs[r, c] = J; Gc[r, c] = -2.0 * Up + J
                        elif l1 == l4 and l2 == l3 and l1 != l2:
                            Gs[r, c] = Jp; Gc[r, c] = -Jp
        return Gs, Gc

    # 3B. Full-BZ Bare RPA Stoner No-Go & 4-Channel Aslamazov-Larkin B1g Kernel
    def compute_chi0_all_q(H5_grid, T=0.008, Z_orb=None):
        Nk = H5_grid.shape[0]
        evals, evecs = np.linalg.eigh(H5_grid)
        fe = np.sort(evals.ravel())
        mu = 0.5 * (fe[int(0.6 * fe.size) - 1] + fe[int(0.6 * fe.size)])
        lo, hi = mu - 0.05, mu + 0.05
        for _ in range(36):
            mid = 0.5 * (lo + hi)
            if np.mean(np.sum(fermi(evals - mid, T), axis=-1)) < 3.0: lo = mid
            else: hi = mid
        mu = 0.5 * (lo + hi)
        ek = evals - mu; fk = fermi(ek, T)
        UZ = evecs * np.sqrt(Z_orb)[None, None, :, None] if Z_orb is not None else evecs
        P = np.einsum("ijam,ijcm->ijmac", UZ, UZ.conj()).reshape(Nk, Nk, 5, 25)
        chi0 = np.zeros((Nk, Nk, 25, 25), dtype=complex)
        for ix in range(Nk):
            ek_q = np.roll(ek, -ix, axis=0); fk_q = np.roll(fk, -ix, axis=0); P_q = np.roll(P, -ix, axis=0)
            for iy in range(Nk):
                ekq = np.roll(ek_q, -iy, axis=1); fkq = np.roll(fk_q, -iy, axis=1); Pq = np.roll(P_q, -iy, axis=1)
                de = ekq[..., :, None] - ek[..., None, :]
                df = fkq[..., :, None] - fk[..., None, :]
                sm = np.abs(de) < 1e-8
                W = np.where(sm, fk[..., None, :] * (1.0 - fk[..., None, :]) / T, -df / np.where(sm, 1.0, de))
                WP = np.einsum("ijmn,ijma->ijna", W, Pq)
                c_ac_bd = np.einsum("ijna,ijnb->ab", WP, P.conj()) / (Nk * Nk)
                chi0[ix, iy] = c_ac_bd.reshape(5, 5, 5, 5).transpose(0, 2, 1, 3).reshape(25, 25)
        return chi0, mu

    NkA = 20
    k1dA = np.linspace(0.0, 2.0 * np.pi, NkA, endpoint=False)
    KXA, KYA = np.meshgrid(k1dA, k1dA, indexing="ij")
    H5A = build_H5(KXA, KYA, 0.0)
    T_AL = 0.008  # 92.8 K (just above Ts = 90 K)
    chi0_q, muA = compute_chi0_all_q(H5A, T=T_AL)
    idx_pi = NkA // 2
    print(f"\n(3B) Full-BZ Bare RPA Stoner No-Go & 4-Channel AL Kernel (Nk={NkA}x{NkA}, T={T_AL*11604.5:.1f} K, mu={muA*1000:+.2f} meV):")
    U_phys = None
    for J_U in [0.0, 0.0945, 1.0 / 6.0, 0.25]:
        Gs1, Gc1 = kanamori_matrices(1.0, J_U)
        aS_all = np.array([[np.max(np.linalg.eigvals(Gs1 @ chi0_q[ix, iy]).real)
                            for iy in range(NkA)] for ix in range(NkA)])
        aS_max = float(np.max(aS_all))
        aS_pi0 = float(aS_all[idx_pi, 0])
        aS_pipi = float(aS_all[idx_pi, idx_pi])
        aC_0 = float(np.max(np.linalg.eigvals(Gc1 @ chi0_q[0, 0]).real))
        ratio = aC_0 / aS_max
        print(f"  J/U={J_U:.4f}: aS_max/U={aS_max:.4f} [(pi,0)={aS_pi0:.4f}, (pi,pi)={aS_pipi:.4f}] | "
              f"aC(0)/U={aC_0:+.4f} | aC/aS={ratio:+.4f}")
        if J_U == 0.0:
            assert abs(ratio - 1.0) < 1e-6
        else:
            assert ratio < 1.0  # Exact bare RPA no-go for repulsive J > 0!
        if abs(J_U - 0.0945) < 1e-6:
            assert abs(ratio - 0.6047) < 0.01
            assert aS_pipi / aS_pi0 > 1.30  # (pi,pi) dominates (pi,0) by +35% at Z=1!
            U_phys = 0.90 / aS_max

    # 4-channel Aslamazov-Larkin B1g kernel comparing coherent Z=1 vs tetragonal OS Z_xy=0.15
    O1A = np.zeros((NkA, NkA, 5, 5), dtype=complex); O1A[..., 2, 2] = 1.0; O1A[..., 3, 3] = -1.0
    O2A = np.zeros((NkA, NkA, 5, 5), dtype=complex)
    O2A[..., 2, 2] = 0.5*(np.cos(KXA)-np.cos(KYA)); O2A[..., 3, 3] = 0.5*(np.cos(KXA)-np.cos(KYA))
    O3A = np.zeros((NkA, NkA, 5, 5), dtype=complex)
    O3A[..., 2, 2] = 0.5*(np.cos(KXA)+np.cos(KYA)); O3A[..., 3, 3] = -0.5*(np.cos(KXA)+np.cos(KYA))
    O4A = np.zeros((NkA, NkA, 5, 5), dtype=complex); O4A[..., 0, 0] = 0.5*(np.cos(KXA)-np.cos(KYA))
    ops_B1g = [O1A, O2A, O3A, O4A]
    dh = 2e-4

    def eval_AL(Z_orb, alpha_S_tgt, label):
        c0_loc, _ = compute_chi0_all_q(H5A, T=T_AL, Z_orb=Z_orb)
        dc0 = np.array([(compute_chi0_all_q(H5A + dh*O, T=T_AL, Z_orb=Z_orb)[0]
                         - compute_chi0_all_q(H5A - dh*O, T=T_AL, Z_orb=Z_orb)[0]) / (2.0 * dh)
                        for O in ops_B1g])
        Gs1, _ = kanamori_matrices(1.0, 0.0945)
        aS_all = np.array([[np.max(np.linalg.eigvals(Gs1 @ c0_loc[ix, iy]).real)
                            for iy in range(NkA)] for ix in range(NkA)])
        U_loc = alpha_S_tgt / float(np.max(aS_all))
        Gs, _ = kanamori_matrices(U_loc, 0.0945)
        I25 = np.eye(25)
        X_AL = np.zeros((4, 4))
        for ix in range(NkA):
            for iy in range(NkA):
                Vs = Gs @ np.linalg.inv(I25 - c0_loc[ix, iy] @ Gs)
                for a in range(4):
                    Af = dc0[a, ix, iy] @ Vs; Ab = dc0[a, ix, iy] @ Gs
                    for b in range(a, 4):
                        Bf = dc0[b, ix, iy] @ Vs; Bb = dc0[b, ix, iy] @ Gs
                        v = (0.75 * T_AL / (NkA * NkA)) * (np.trace(Af @ Bf).real - np.trace(Ab @ Bb).real)
                        X_AL[a, b] += v
                        if b != a: X_AL[b, a] += v
        ev, evec = np.linalg.eigh(X_AL)
        vt = evec[:, np.argmax(ev)]
        if vt[0] + vt[2] < 0: vt = -vt
        phi_G = vt[0] + vt[2]; phi_M = vt[0] + vt[1]; phi_xy = vt[3]
        rat_xy = abs(phi_xy) / (abs(phi_M) + 1e-12)
        print(f"  AL [{label:28s}]: aS(pi,0)/aS(pi,pi)={aS_all[idx_pi,0]/aS_all[idx_pi,idx_pi]:.3f} | "
              f"max_eig={np.max(ev):.2f} | evec={np.round(vt, 3)} | |Phi4/Phi_M|={rat_xy:.3f}")
        return aS_all[idx_pi, 0] / aS_all[idx_pi, idx_pi], rat_xy

    st_z1, rxy_z1 = eval_AL(None, 0.90, "Coherent Z=1 (cRPA)")
    st_os, rxy_os = eval_AL(np.array([0.15, 0.90, 0.50, 0.50, 0.60]), 0.90, "Tetragonal OS Z_xy=0.15")
    # Suppressing Z_xy boosts stripe/Neel ratio (0.739 -> 0.859) while tetragonal (pi,pi) remains leading
    # (explaining strong coexisting Neel weight above Ts in Wang 2016 / Liu 2025) and suppresses d_xy AL weight!
    assert st_z1 < 0.76 and st_z1 + 0.10 < st_os < 1.0
    assert rxy_os < 0.06 and rxy_os < 0.5 * rxy_z1

    # 3C. Converged Nk=96, kz={0,pi} Full-SOC + 100x100 Spin-Orbital RPA Uniform Susceptibility Anisotropy
    print(f"\n(3C) Converged Full-SOC + 100x100 Spin-Orbital RPA Uniform Susceptibility (Nk=96, kz={{0,pi}}, U={U_phys:.4f} eV):")
    MxOp = 0.5 * Lx10 + Sx10
    MyOp = 0.5 * Ly10 + Sy10
    Gs_sig = sum(np.einsum("ab,dc->abcd", s, s) for s in [sx, sy, sz])
    del_del = np.einsum("ab,dc->abcd", I2, I2)

    def eval_soc_rpa(Nk, kz_list, Phi_h, Phi_e, Phi_4=0.0, dExy=0.0, Phi_1=0.0, T_K=20.0,
                     lam_z=0.020, lam_xy=0.020, U_hub=U_phys, J_U=0.0945, Z_orb=None, do_rpa=True):
        T = T_K / 11604.5
        k1d = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
        KX, KY = np.meshgrid(k1d, k1d, indexing="ij")
        sf = 0.5 * (np.cos(KX) + np.cos(KY))
        df = 0.5 * (np.cos(KX) - np.cos(KY))
        # Single-pass diagonalization across kz_list (18,432 10x10 matrices ~29 MB)
        evs_l, Uvs_l = [], []
        for kz in kz_list:
            H5 = build_H5(KX, KY, kz)
            if Phi_1 != 0.0: H5[..., 2, 2] += Phi_1; H5[..., 3, 3] -= Phi_1
            if Phi_h != 0.0: H5[..., 2, 2] += Phi_h * sf; H5[..., 3, 3] -= Phi_h * sf
            if Phi_e != 0.0: H5[..., 2, 2] += Phi_e * df; H5[..., 3, 3] += Phi_e * df
            if Phi_4 != 0.0: H5[..., 0, 0] += Phi_4 * df
            if dExy != 0.0: H5[..., 0, 0] += dExy
            H10 = np.zeros((Nk, Nk, 10, 10), dtype=complex)
            H10[..., :5, :5] = H5 + 0.5*lam_z*lz; H10[..., 5:, 5:] = H5 - 0.5*lam_z*lz
            H10[..., :5, 5:] = 0.5*lam_xy*(lx - 1j*ly); H10[..., 5:, :5] = 0.5*lam_xy*(lx + 1j*ly)
            ev, Uv = np.linalg.eigh(H10)
            evs_l.append(ev.reshape(-1, 10))
            Uvs_l.append(Uv.reshape(-1, 10, 10))
        evals = np.concatenate(evs_l, axis=0)   # (ntot, 10)
        evecs = np.concatenate(Uvs_l, axis=0)   # (ntot, 10, 10)
        ntot = evals.shape[0]
        fe = np.sort(evals.ravel())
        mu = 0.5 * (fe[int(0.6 * fe.size) - 1] + fe[int(0.6 * fe.size)])
        lo, hi = mu - 0.05, mu + 0.05
        for _ in range(36):
            mid = 0.5 * (lo + hi)
            if np.mean(fermi(fe - mid, T)) * 10.0 < 6.0: lo = mid
            else: hi = mid
        mu = 0.5 * (lo + hi)

        sqZ = np.sqrt(np.concatenate([Z_orb, Z_orb])) if Z_orb is not None else np.ones(10)
        SxZ = (sqZ[:, None] * Sx10) * sqZ[None, :]
        SyZ = (sqZ[:, None] * Sy10) * sqZ[None, :]
        cx = cy = mx = my = 0.0
        c_ac_bd = np.zeros((100, 100), dtype=complex)

        # Fast BLAS-matmul chunked evaluation of bare chi_S, chi_M and 100x100 chi0
        for b0 in range(0, ntot, 1024):
            b1 = min(ntot, b0 + 1024)
            ek = evals[b0:b1] - mu
            fk = fermi(ek, T)
            de = ek[:, :, None] - ek[:, None, :]
            df_m = fk[:, :, None] - fk[:, None, :]
            sm = np.abs(de) < 1e-8
            W = np.where(sm, fk[:, :, None] * (1.0 - fk[:, :, None]) / T, -df_m / np.where(sm, 1.0, de))
            Uv = evecs[b0:b1]
            UH = np.swapaxes(Uv.conj(), -1, -2)
            for idx_op, op in [(0, SxZ), (1, SyZ), (2, MxOp), (3, MyOp)]:
                M = np.matmul(np.matmul(UH, op), Uv)
                v = np.sum(W * (M.real**2 + M.imag**2))
                if idx_op == 0: cx += v
                elif idx_op == 1: cy += v
                elif idx_op == 2: mx += v
                else: my += v
            if do_rpa:
                Uc = Uv * sqZ[None, :, None]
                B = b1 - b0
                P = (Uc[:, :, None, :] * Uc[:, None, :, :].conj()).transpose(0, 3, 1, 2).reshape(B, 10, 100)
                Q = np.matmul(W, P).reshape(B * 10, 100)
                P2 = P.reshape(B * 10, 100)
                c_ac_bd += Q.T @ P2.conj()
        cx /= ntot; cy /= ntot; mx /= ntot; my /= ntot
        dS = (cx - cy) / (0.5 * (cx + cy))
        dM = (mx - my) / (0.5 * (mx + my))
        if not do_rpa:
            return dS, dM, None, None
        c_ac_bd /= ntot
        chi0_mat = c_ac_bd.reshape(10, 10, 10, 10).transpose(0, 2, 1, 3).reshape(100, 100)
        Gs, Gc = kanamori_matrices(U_hub, J_U)
        Us = Gs.reshape(5, 5, 5, 5); Uc_m = (-Gc).reshape(5, 5, 5, 5)
        V_mat = (0.5 * np.einsum("abcd,pqrs->apbqcrds", Gs_sig, Us)
                 - 0.5 * np.einsum("abcd,pqrs->apbqcrds", del_del, Uc_m)).reshape(100, 100)
        M_p = V_mat @ chi0_mat
        st0 = float(np.max(np.linalg.eigvals(M_p).real))
        chi_rpa = chi0_mat @ np.linalg.inv(np.eye(100) - M_p)
        vSx, vSy = Sx10.T.ravel(), Sy10.T.ravel()
        cRx = float(np.real(vSx.conj() @ chi_rpa @ vSx))
        cRy = float(np.real(vSy.conj() @ chi_rpa @ vSy))
        return dS, dM, (cRx - cRy) / (0.5 * (cRx + cRy)), st0

    Z_s1 = np.array([0.2715, 0.9717, 0.4048, 0.9236, 0.5916]) ** 2  # Kreisel et al. PRB 2018 Set I
    soc_cases = [
        ("0. Tetragonal (C4 check)",          dict(Phi_h=0.0,   Phi_e=0.0)),
        ("1. Pure ferro-orb +15 meV",         dict(Phi_h=0.0,   Phi_e=0.0,   Phi_1=0.015)),
        ("2. Sign-rev (+15,-26) lam=20",      dict(Phi_h=0.015, Phi_e=-0.026)),
        ("3. Sign-rev Rhodes SOC (19,5)",     dict(Phi_h=0.015, Phi_e=-0.026, lam_z=0.019, lam_xy=0.005)),
        ("4. Sign-rev + Phi4=20 meV",         dict(Phi_h=0.015, Phi_e=-0.026, Phi_4=0.020, dExy=0.020*40/45)),
        ("5. Sign-rev + Phi4=45 meV (Rhodes)",dict(Phi_h=0.015, Phi_e=-0.026, Phi_4=0.045, dExy=0.040)),
        ("6. Sign-rev + OS Z_set1 (U=0.45)",  dict(Phi_h=0.015, Phi_e=-0.026, U_hub=0.45, Z_orb=Z_s1)),
    ]
    soc_out = {}
    for lbl, kw in soc_cases:
        dS, dM, dSr, st0 = eval_soc_rpa(96, [0.0, np.pi], **kw)
        soc_out[lbl] = (dS, dM, dSr, st0)
        m_str = f"{dM*100:+6.2f}%" if kw.get("Z_orb") is None else "   N/A "
        print(f"  {lbl:36s}: bare dS={dS*100:+6.2f}%, bare dM={m_str}, RPA dS={dSr*100:+6.2f}% (st0={st0:.3f})")

    # Assert exact C4 zero, small magnitude (<3% vs +14% exp), negative total dM, and negative Phi4 flip!
    assert abs(soc_out["0. Tetragonal (C4 check)"][0]) < 1e-12
    assert abs(soc_out["0. Tetragonal (C4 check)"][2]) < 1e-12
    assert abs(soc_out["1. Pure ferro-orb +15 meV"][2]) < 0.02
    assert abs(soc_out["2. Sign-rev (+15,-26) lam=20"][2]) < 0.025
    assert soc_out["2. Sign-rev (+15,-26) lam=20"][1] < -0.04  # WRONG SIGN on total chi_M!
    assert abs(soc_out["3. Sign-rev Rhodes SOC (19,5)"][2]) < 0.002
    assert soc_out["4. Sign-rev + Phi4=20 meV"][2] < -0.02     # Already negative at Phi4=20 meV!
    assert soc_out["5. Sign-rev + Phi4=45 meV (Rhodes)"][2] < -0.04
    assert abs(soc_out["6. Sign-rev + OS Z_set1 (U=0.45)"][2]) < 0.005

    print("\n  Temperature dependence of bare dS/S & dM/M (Nk=96, kz={0,pi}, mean-field Phi(T)=Phi0*sqrt(1-T/Ts)):")
    t_vals = {}
    for T_K in [10.0, 20.0, 40.0, 60.0, 80.0, 95.0]:
        fac = np.sqrt(max(0.0, 1.0 - T_K / 90.0))
        dS, dM, _, _ = eval_soc_rpa(96, [0.0, np.pi], 0.015 * fac, -0.026 * fac, T_K=T_K, do_rpa=False)
        t_vals[T_K] = (dS, dM)
        print(f"    T={T_K:4.0f} K (Phi/Phi0={fac:.3f}): bare dS/S={dS*100:+6.2f}%, bare dM/M={dM*100:+6.2f}%")
    # Opposite low-T trend to He 2018 / Li 2020 (+14% at 10 K): dS(10 K) < dS(60 K) and dS(10 K) < 0!
    assert t_vals[10.0][0] < 0.0 < t_vals[60.0][0] and t_vals[10.0][1] < -0.05
    print(f"  [PASS] Module 3 verified in {time.time()-t0:.2f} s.\n")


if __name__ == "__main__":
    run_module_1()
    run_module_2()
    run_module_3()
    print("=" * 78)
    print(f"ALL ASSERTIONS PASSED! Total runtime: {time.time() - T_START:.2f} s")
    print("=" * 78)
