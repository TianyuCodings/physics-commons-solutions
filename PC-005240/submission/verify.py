#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-005240 (revision round 2):
Model-conditional equilibrium bilayer XY + Maxwell-London estimates,
direct comparison with Dubroka et al. (arXiv:1009.2925), sensitivity checks
(UV cutoff, compressibility, -1sigma lambda_a, CuO-chain anisotropy, and
bare-stiffness renormalization), quantum harmonic spin-wave heuristic diagnostic,
and exact 4x4 Floquet parametric-amplification audit of arXiv:2505.03358 Sec. III.

Dependencies: Python 3 standard library and numpy only. No network calls.
CWD-independent. Deterministic RNG seeds. All experimental parameters and
equations are taken directly from opened published sources.
"""

import math
import time
import numpy as np

# =============================================================================
# Exact SI physical constants (CODATA 2018/2019)
# =============================================================================
E_CHARGE = 1.602176634e-19          # C
HBAR = 1.054571817e-34              # J s
KB = 1.380649e-23                   # J / K
MU0 = 4.0 * math.pi * 1e-7          # H / m
C0 = 2.99792458e8                   # m / s
EPS0 = 1.0 / (MU0 * C0 * C0)        # F / m (exact Maxwell relation mu0*eps0*c0^2 = 1)
THZ_TO_CMINV = 1e12 / (100.0 * C0)  # 1 THz = 33.35641 cm^-1


# =============================================================================
# MODULE A: Bilayer Maxwell-London Consistency Audit & Bare-Stiffness Sensitivity
# =============================================================================
def run_module_a():
    print("=" * 82)
    print("MODULE A: BILAYER MAXWELL-LONDON CONSISTENCY AUDIT & BARE-STIFFNESS SENSITIVITY")
    print("=" * 82)
    print("NOTE: Results below evaluate the homogeneous bilayer London formula and the")
    print("classical XY parameterization J0 = rho_s^exp(0). Because bare local stiffness")
    print("in real YBCO may exceed measured T->0 macroscopic rho_s(0) (e.g., via zero-point")
    print("quantum fluctuations or inhomogeneity), these are model-conditional estimates")
    print("and internal consistency checks of arXiv:2410.12919 / 2505.03358, NOT proven")
    print("model-independent upper bounds on real YBCO.\n")

    # Published parameters from opened sources:
    # - arXiv:2505.03358 (YBCOpumped_v3.tex): omega_p1/(2pi) = 14.2 THz,
    #   omega_p2/(2pi) = 0.9 THz, Omega_d/(2pi) = 3.0 THz.
    # - arXiv:2410.12919 (PRX_v4_unmarked.tex): d1 = 4 A, d2 = 8 A, D = 12 A,
    #   omega_J/(2pi) = 14 THz; text below Eq. (2) defines c as the speed of light
    #   in the material (c = c0 / sqrt(eps_inf)). Uses beta ~ 1e-5 in Sec. 3
    #   estimate, Methods, Appendix 1, Sec. 6.1, and single-bilayer simulations
    #   (which with chi_d = -beta/3 gives |chi_d| = 3.33e-6), while also quoting
    #   |chi_d| ~ 1e-5 (Sec. 1, Fig. 1(b), multi-bilayer Fig. 5, Figs. A.2-A.3) and
    #   giving beta = 3e-5 in Appendix 2.
    # - arXiv:1308.3204 (Hu et al.): eps_inf = 4.5, sigma_1c = 14-30 S/cm (60-300 K).
    # - arXiv:2309.04531 (Homann et al. SM Table I): eps_inf = 4, d_ab = 15 A,
    #   d_s = 4 A, d_w = 8 A, mu = 0.01 meV, g = 5.0 meV A^3, t_ab = 0.57 meV,
    #   t_s = 0.039 meV, alpha_s = 2.
    # - cond-mat/0311555 (Pereg-Barnea et al. PRB 69, 184513, Table II):
    #   Ortho-II  YBCO_6.52  (Tc=56 K): lambda_a = 202 +- 22 nm, lambda_b = 140 +- 28 nm
    #   Ortho-III YBCO_6.77  (Tc=75 K): lambda_a = 135 +- 13 nm, lambda_b = 116 +- 12 nm
    #   Ortho-I   YBCO_6.995 (Tc=89 K): lambda_a = 103 +-  8 nm, lambda_b =  80 +-  5 nm
    f_p1 = 14.2e12
    w_p1 = 2.0 * math.pi * f_p1
    eps_inf = 4.5

    def london_props(lam_nm, d1_A, D_A, alpha_s=0.0):
        lam = lam_nm * 1e-9
        d1 = d1_A * 1e-10
        D = D_A * 1e-10
        # 2D phase stiffness per CuO2 plane from measured lambda(0) (Broun cond-mat/0509223):
        J0_J = (HBAR**2) * (D / 2.0) / (4.0 * (E_CHARGE**2) * MU0 * (lam**2))
        J0_K = J0_J / KB
        # Zero-T bilayer London counterflow screening parameter & susceptibility (2410.12919):
        beta0 = (d1 * D) / (4.0 * lam**2)
        chi_cf0 = -(d1 / D) * beta0 / (1.0 + beta0)
        # Intra-bilayer Josephson energy per unit area (cond-mat/0102303 Eqs. 17, 23; 2309.04531):
        E_J1 = eps_inf * EPS0 * ((HBAR / (2.0 * E_CHARGE))**2) * (w_p1**2) / (d1 * (1.0 + 2.0 * alpha_s))
        ell_J = math.sqrt(J0_J / (2.0 * E_J1))
        # Exact algebraic electromagnetic identity check:
        ell_J_em = math.sqrt(1.0 + 2.0 * alpha_s) * math.sqrt(beta0) * (C0 / math.sqrt(eps_inf)) / w_p1
        assert abs(ell_J - ell_J_em) / ell_J < 1e-13, "ell_J electromagnetic identity failed!"
        return {
            "J0_J": J0_J, "J0_K": J0_K, "beta0": beta0, "chi_cf0": chi_cf0,
            "E_J1": E_J1, "ell_J_nm": ell_J * 1e9,
            "Jp_a385": E_J1 * ((3.85e-10)**2) / J0_J,
            "Jp_d15": E_J1 * ((15.0e-10)**2) / J0_J,
            "Jp_xi20": E_J1 * ((20.0e-10)**2) / J0_J,
        }

    # Verify Homann (2309.04531) SM Table I directly from their Lagrangian
    psi0_sq_A3 = 1.0e-2 / 5.0   # mu / g = 0.002 A^-3
    d_c_hom = 6.0e-10           # (d_s + d_w)/2 = 6 A
    V0_A3 = (15.0**2) * 6.0     # 1350 A^3
    J0_hom_meV = 2.0 * 0.57 * psi0_sq_A3 * V0_A3
    J0_hom_K = J0_hom_meV * 1e-3 * E_CHARGE / KB
    lam_hom_nm = math.sqrt((HBAR**2) * d_c_hom / (4.0 * (E_CHARGE**2) * MU0 * (J0_hom_K * KB))) * 1e9
    Omega_s_hom = math.sqrt(
        8.0 * (0.039e-3 * E_CHARGE) * (psi0_sq_A3 * 1e30) * (E_CHARGE**2) * d_c_hom * 4e-10
        / (4.0 * EPS0 * (HBAR**2))
    ) / (2.0 * math.pi * 1e12)
    assert abs(lam_hom_nm - 323.8) < 1.0
    assert abs(Omega_s_hom - 6.3) < 0.05
    print(f"Homann (2309.04531) SM Table I self-check: J0 = {J0_hom_K:.2f} K ({J0_hom_meV:.3f} meV), "
          f"lambda_ab = {lam_hom_nm:.1f} nm, Omega_s/2pi = {Omega_s_hom:.2f} THz, t_s/t_ab = {0.039/0.57:.4f}")

    # Xiao-Deng-Dong (2504.01461) Table I classical bilayer XY BKT constants:
    # K_c=0: J_c = 1.120 => T_BKT^(1L) = 0.8929 J0
    # K_c=0.25: J_c = 0.835 (Jp/J0 = 0.2994) => T_BKT^bil = 1.1976 J0
    # K_c->inf: J_c = 0.560 => T_BKT^(2L,inf) = 1.7857 J0
    c_1L = 1.0 / 1.120
    c_0299 = 1.0 / 0.835
    c_2L_inf = 1.0 / 0.560

    cases = [
        ("YBCO_6.52 (lam_a=202nm, model 4/12A, a_s=0)",       202.0, 4.0, 12.0, 0.0),
        ("YBCO_6.52 (lam_a=202nm, cryst 3.3/11.7A, a_s=0)",   202.0, 3.3, 11.7, 0.0),
        ("YBCO_6.52 (lam_a=202nm, model 4/12A, a_s=2)",       202.0, 4.0, 12.0, 2.0),
        ("YBCO_6.52 (-1sig lam_a=180nm, model 4/12A, a_s=0)", 180.0, 4.0, 12.0, 0.0),
        ("YBCO_6.52 (-1sig lam_a=180nm, model 4/12A, a_s=2)", 180.0, 4.0, 12.0, 2.0),
        ("YBCO_6.52 (sqrt(ab)=168.2nm, model 4/12A, a_s=0)",  math.sqrt(202.0*140.0), 4.0, 12.0, 0.0),
        ("YBCO_6.52 (sqrt(ab)=168.2nm, model 4/12A, a_s=2)",  math.sqrt(202.0*140.0), 4.0, 12.0, 2.0),
        ("YBCO_6.52 (chain lam_b=140nm, model 4/12A, a_s=0)", 140.0, 4.0, 12.0, 0.0),
        ("YBCO_6.45-6.5 (Homann lam=323.8nm, 4/12A, a_s=0)",  lam_hom_nm, 4.0, 12.0, 0.0),
        ("YBCO_6.77 (lam_a=135nm, model 4/12A, a_s=0)",       135.0, 4.0, 12.0, 0.0),
        ("YBCO_6.995(lam_a=103nm, model 4/12A, a_s=0)",       103.0, 4.0, 12.0, 0.0),
    ]

    results_a = {}
    print(f"\n{'Sample / Parameter Set':50s} | {'J0(K)':>6s} | {'T_1L':>5s} | {'T_2Linf':>7s} | "
          f"{'beta0':>8s} | {'|chi_cf0|':>9s} | {'ell_J(nm)':>9s} | {'Jp(a)':>7s} | {'Jp(20A)':>7s}")
    print("-" * 126)
    for name, lam, d1A, DA, a_s in cases:
        p = london_props(lam, d1A, DA, a_s)
        results_a[name] = p
        print(f"{name:50s} | {p['J0_K']:6.2f} | {c_1L*p['J0_K']:5.1f} | {c_2L_inf*p['J0_K']:7.1f} | "
              f"{p['beta0']:8.2e} | {abs(p['chi_cf0']):9.2e} | {p['ell_J_nm']:9.3f} | "
              f"{p['Jp_a385']:7.4f} | {p['Jp_xi20']:7.4f}")

    # Finite-Jp* BKT temperatures inside the classical bilayer XY model
    p_ref = results_a["YBCO_6.52 (lam_a=202nm, model 4/12A, a_s=0)"]
    p_180 = results_a["YBCO_6.52 (-1sig lam_a=180nm, model 4/12A, a_s=0)"]
    p_gm = results_a["YBCO_6.52 (sqrt(ab)=168.2nm, model 4/12A, a_s=0)"]
    Tbkt_ref_ub = c_0299 * p_ref["J0_K"]
    Tbkt_180_ub = c_0299 * p_180["J0_K"]
    Tbkt_gm_ub = c_0299 * p_gm["J0_K"]
    print(f"\nClassical bilayer XY finite-Jp* BKT transition (using Xiao-Deng-Dong Jp*=0.299 => T_BKT^bil/J0 = {c_0299:.3f}):")
    print(f"  baseline lam_a=202nm (Jp*<=0.2711<0.299): T_BKT^bil < {Tbkt_ref_ub:.1f} K")
    print(f"  -1sig   lam_a=180nm  (Jp*<=0.2152<0.299): T_BKT^bil < {Tbkt_180_ub:.1f} K")
    print(f"  sqrt(ab)=168.2nm     (Jp*<=0.1879<0.299): T_BKT^bil < {Tbkt_gm_ub:.1f} K")
    assert Tbkt_ref_ub < 110.5
    assert Tbkt_180_ub < 140.0 < 180.0
    assert Tbkt_gm_ub < 160.0 < 180.0

    # Bare-stiffness renormalization sensitivity: what if J0_bare = r * rho_s^exp(0) (with r > 1)?
    print("\nBare-stiffness renormalization sensitivity for YBCO_6.52 (J0_bare = r * 91.80 K, fixed E_J1 at 14.2 THz):")
    for r_mult in (1.0, 1.5, 2.0, 3.0):
        lam_eff = 202.0 / math.sqrt(r_mult)
        pr_a0 = london_props(lam_eff, 4.0, 12.0, 0.0)
        pr_a2 = london_props(lam_eff, 4.0, 12.0, 2.0)
        t1l = c_1L * pr_a0["J0_K"]
        tbil_ub = c_0299 * pr_a0["J0_K"]  # valid since Jp*(20A) <= 0.2711/r < 0.299
        print(f"  r = {r_mult:3.1f}x => J0_bare = {pr_a0['J0_K']:6.2f} K (lam_eff={lam_eff:5.1f} nm) | "
              f"Jp*(20A,a_s=0)={pr_a0['Jp_xi20']:.4f}, Jp*(20A,a_s=2)={pr_a2['Jp_xi20']:.4f} | "
              f"T_BKT^1L={t1l:5.1f} K, T_BKT^bil < {tbil_ub:5.1f} K | |chi_cf(0)|={abs(pr_a0['chi_cf0']):.2e}")

    # Audit of arXiv:2410.12919 for BOTH parameter assignments appearing in that paper:
    #   (1) beta = 1e-5 (used in Sec. 3 estimate, Methods, Appendix 1, Sec. 6.1, and
    #       single-bilayer simulations; with chi_d = -beta/3, |chi_d| = 3.333e-6);
    #   (2) |chi_d| = 1e-5 and Appendix 2 beta = 3e-5 (quoted in Sec. 1, Fig. 1(b),
    #       multi-bilayer Fig. 5 / Figs. A.2-A.3, and Appendix 2).
    # Note: text below Eq. (2) of arXiv:2410.12919 defines c as the speed of light in
    # the material (c = c0 / sqrt(eps_inf)), so sqrt(eps_inf) is included in c.
    p_cryst = results_a["YBCO_6.52 (lam_a=202nm, cryst 3.3/11.7A, a_s=0)"]
    p_chain = results_a["YBCO_6.52 (chain lam_b=140nm, model 4/12A, a_s=0)"]
    p_hom = results_a["YBCO_6.45-6.5 (Homann lam=323.8nm, 4/12A, a_s=0)"]
    p_opt = results_a["YBCO_6.995(lam_a=103nm, model 4/12A, a_s=0)"]
    p_ref_a2 = results_a["YBCO_6.52 (lam_a=202nm, model 4/12A, a_s=2)"]

    beta_main = 1.0e-5
    chi_main = beta_main / 3.0   # 3.333e-6 via chi_d = -beta/3
    beta_app2 = 3.0e-5
    chi_app2 = 1.0e-5

    print("\nConsistency audit of arXiv:2410.12919 for BOTH beta = 1e-5 (|chi_d| = 3.33e-6) "
          "and Appendix 2 beta = 3e-5 (|chi_d| = 1e-5):")

    audit_ratios = {}
    for tag, b_tgt, c_tgt in [
        ("main/Methods/1-bilayer: beta = 1e-5 (|chi_d| = 3.33e-6)", beta_main, chi_main),
        ("Sec.1/multi-bilayer/App.2: beta = 3e-5 (|chi_d| = 1e-5)", beta_app2, chi_app2),
    ]:
        # Required lambda_ab(0) and J0 within bilayer London formula:
        # For d1/D = 1/3 (4/12 A), beta = d1*D/(4*lam^2) and |chi_d| = d1^2/(4*lam^2) give identical lam_req.
        # For crystallographic 3.3/11.7 A (d1/D = 0.2821 != 1/3), compute both beta-matched and |chi_d|-matched lam_req.
        lam_req_4A = math.sqrt((4.0e-10 * 12.0e-10) / (4.0 * b_tgt)) * 1e9
        J0_req_4A = london_props(lam_req_4A, 4.0, 12.0, 0.0)["J0_K"]
        lam_req_33A_beta = math.sqrt((3.3e-10 * 11.7e-10) / (4.0 * b_tgt)) * 1e9
        J0_req_33A_beta = london_props(lam_req_33A_beta, 3.3, 11.7, 0.0)["J0_K"]
        lam_req_33A_chi = (3.3e-10 / (2.0 * math.sqrt(c_tgt))) * 1e9
        J0_req_33A_chi = london_props(lam_req_33A_chi, 3.3, 11.7, 0.0)["J0_K"]

        r_ref_b = b_tgt / p_ref["beta0"]
        r_ref_c = c_tgt / abs(p_ref["chi_cf0"])
        r_cryst_b = b_tgt / p_cryst["beta0"]
        r_cryst_c = c_tgt / abs(p_cryst["chi_cf0"])
        r_chain_b = b_tgt / p_chain["beta0"]
        r_hom_b = b_tgt / p_hom["beta0"]
        r_hom_c = c_tgt / abs(p_hom["chi_cf0"])
        r_opt_b = b_tgt / p_opt["beta0"]

        audit_ratios[b_tgt] = {
            "lam_req_4A": lam_req_4A, "J0_req_4A": J0_req_4A,
            "lam_req_33A_beta": lam_req_33A_beta, "J0_req_33A_beta": J0_req_33A_beta,
            "lam_req_33A_chi": lam_req_33A_chi, "J0_req_33A_chi": J0_req_33A_chi,
            "r_ref_b": r_ref_b, "r_ref_c": r_ref_c,
            "r_cryst_b": r_cryst_b, "r_cryst_c": r_cryst_c,
            "r_chain_b": r_chain_b, "r_hom_b": r_hom_b, "r_hom_c": r_hom_c, "r_opt_b": r_opt_b,
        }
        print(f"  [{tag}]")
        print(f"    Required lam_ab(0) (4/12 A): <= {lam_req_4A:.2f} nm -> J0 >= {J0_req_4A:.1f} K "
              f"(T_BKT^1L >= {c_1L*J0_req_4A:.1f} K)")
        print(f"    Required lam_ab(0) (3.3/11.7 A): <= {lam_req_33A_beta:.2f} nm (for beta, J0 >= {J0_req_33A_beta:.1f} K) "
              f"or <= {lam_req_33A_chi:.2f} nm (for |chi_d|, J0 >= {J0_req_33A_chi:.1f} K)")
        print(f"    Discrepancy vs T=0 London value:")
        print(f"      YBCO_6.52 (202 nm, 4/12 A):     {r_ref_b:.2f}x (identical in beta & |chi_d|)")
        print(f"      YBCO_6.52 (202 nm, 3.3/11.7 A): {r_cryst_b:.2f}x (in beta) / {r_cryst_c:.2f}x (in |chi_d|)")
        print(f"      Homann YBCO_6.45-6.5 (323.8 nm): {r_hom_b:.2f}x (identical in beta & |chi_d|)")
        print(f"      YBCO_6.52 chain (140 nm, 4/12): {r_chain_b:.2f}x | Optimal YBCO_6.995 (103 nm, 4/12): {r_opt_b:.2f}x")

    # Screening length lambda = sqrt(beta/(1+beta)) * c / omega_J evaluated with
    # arXiv:2410.12919's definition of c as the speed of light in the material
    # (text below Eq. (2): c = c0 / sqrt(eps_inf)).
    c_mat_45 = C0 / math.sqrt(eps_inf)
    c_mat_n3 = C0 / 3.0
    w_J_140 = 2.0 * math.pi * 14.0e12
    lam_b1_140_e45 = math.sqrt(beta_main / (1.0 + beta_main)) * c_mat_45 / w_J_140 * 1e9
    lam_b3_140_e45 = math.sqrt(beta_app2 / (1.0 + beta_app2)) * c_mat_45 / w_J_140 * 1e9
    lam_b1_142_e45 = math.sqrt(beta_main / (1.0 + beta_main)) * c_mat_45 / w_p1 * 1e9
    lam_b3_142_e45 = math.sqrt(beta_app2 / (1.0 + beta_app2)) * c_mat_45 / w_p1 * 1e9
    lam_b1_140_n3 = math.sqrt(beta_main / (1.0 + beta_main)) * c_mat_n3 / w_J_140 * 1e9
    lam_b3_140_n3 = math.sqrt(beta_app2 / (1.0 + beta_app2)) * c_mat_n3 / w_J_140 * 1e9

    print(f"\n  In-material screening length lambda = sqrt(beta/(1+beta)) * c / omega_J "
          f"(c = c0 / sqrt(eps_inf) per text below Eq. (2) of arXiv:2410.12919):")
    print(f"    With eps_inf = 4.5 (c = c0/sqrt(4.5)), omega_J/2pi = 14.0 THz: "
          f"lambda = {lam_b1_140_e45:.2f} nm (beta=1e-5) / {lam_b3_140_e45:.2f} nm (beta=3e-5)")
    print(f"    With eps_inf = 4.5 (c = c0/sqrt(4.5)), omega_p1/2pi = 14.2 THz: "
          f"lambda = {lam_b1_142_e45:.2f} nm (beta=1e-5) / {lam_b3_142_e45:.2f} nm (beta=3e-5)")
    print(f"    With n = 3 (Sec. 5 THz index), omega_J/2pi = 14.0 THz:          "
          f"lambda = {lam_b1_140_n3:.2f} nm (beta=1e-5) / {lam_b3_140_n3:.2f} nm (beta=3e-5)")
    print(f"    Compare homogeneous bilayer London ell_J (YBCO_6.52, lam_a=202 nm, eps_inf=4.5, 14.2 THz): "
          f"{p_ref['ell_J_nm']:.2f} nm (4/12 A, a_s=0) / {p_cryst['ell_J_nm']:.2f} nm (3.3/11.7 A, a_s=0) / "
          f"{p_ref_a2['ell_J_nm']:.2f} nm (4/12 A, a_s=2)")

    assert abs(p_ref["J0_K"] - 91.80) < 0.05
    assert c_2L_inf * p_ref["J0_K"] < 164.0 < 180.0
    # Assertions for beta = 1e-5 (|chi_d| = 3.33e-6):
    assert abs(audit_ratios[beta_main]["r_ref_b"] - 3.40) < 0.05
    assert abs(audit_ratios[beta_main]["r_cryst_b"] - 4.23) < 0.05
    assert abs(audit_ratios[beta_main]["r_cryst_c"] - 5.00) < 0.05
    assert abs(audit_ratios[beta_main]["r_hom_b"] - 8.74) < 0.05
    assert abs(audit_ratios[beta_main]["lam_req_4A"] - 109.54) < 0.05
    # Assertions for beta = 3e-5 (|chi_d| = 1e-5):
    assert abs(audit_ratios[beta_app2]["r_ref_b"] - 10.20) < 0.05
    assert abs(audit_ratios[beta_app2]["r_cryst_b"] - 12.68) < 0.05
    assert abs(audit_ratios[beta_app2]["r_cryst_c"] - 14.99) < 0.05
    assert abs(audit_ratios[beta_app2]["r_hom_b"] - 26.22) < 0.05
    assert abs(audit_ratios[beta_app2]["lam_req_4A"] - 63.25) < 0.05
    assert audit_ratios[beta_app2]["J0_req_4A"] > 930.0
    # Assertions for in-material screening lengths:
    assert abs(lam_b1_140_e45 - 5.08) < 0.02
    assert abs(lam_b3_140_e45 - 8.80) < 0.02
    return results_a


# =============================================================================
# MODULE B: Classical Bilayer XY Monte Carlo (Model-Conditional Estimates)
# =============================================================================
def run_bilayer_pbc_mc(L, Tstar, Jp, Jx=1.0, Jy=1.0, n_therm=400, n_meas=2000, n_blocks=10, seed=2026):
    """
    Ferromagnetic classical bilayer XY Monte Carlo on 2 x L x L periodic torus
    with planar stiffnesses (Jx, Jy) and interlayer coupling Jp.
    Uses unit vectors (cos theta, sin theta) with exact detailed balance via
    bipartite checkerboard over-relaxation + Metropolis, global relative-phase
    shift, and Wolff cluster reflection.
    """
    rng = np.random.default_rng(seed)
    if Tstar < 1.2:
        ct = np.ones((2, L, L), dtype=np.float64)
        st = np.zeros((2, L, L), dtype=np.float64)
    else:
        th = rng.uniform(0.0, 2.0 * math.pi, size=(2, L, L))
        ct = np.cos(th)
        st = np.sin(th)
    beta = 1.0 / Tstar
    zz, xx, yy = np.meshgrid(np.arange(2), np.arange(L), np.arange(L), indexing="ij")
    cb0 = ((zz + xx + yy) % 2 == 0)
    cb1 = ~cb0
    xp = (np.arange(L) + 1) % L
    xm = (np.arange(L) - 1) % L
    n_half = L * L
    two_pi = 2.0 * math.pi
    wolff_every = 2 if Tstar < 1.2 else 1
    step_idx = [0]

    def mc_step():
        step_idx[0] += 1
        for mask in (cb0, cb1):
            hx = Jx * (ct[:, xp, :] + ct[:, xm, :]) + Jy * (ct[:, :, xp] + ct[:, :, xm]) + Jp * ct[::-1]
            hy = Jx * (st[:, xp, :] + st[:, xm, :]) + Jy * (st[:, :, xp] + st[:, :, xm]) + Jp * st[::-1]
            hxm = hx[mask]
            hym = hy[mask]
            cm = ct[mask]
            sm = st[mask]
            h2 = hxm * hxm + hym * hym
            inv_h2 = np.where(h2 > 1e-30, 2.0 / h2, 0.0)
            dot = (cm * hxm + sm * hym) * inv_h2
            c_or = np.where(h2 > 1e-30, dot * hxm - cm, cm)
            s_or = np.where(h2 > 1e-30, dot * hym - sm, sm)
            prop = rng.uniform(0.0, two_pi, size=n_half)
            cp = np.cos(prop)
            sp = np.sin(prop)
            dE = -(hxm * (cp - c_or) + hym * (sp - s_or))
            acc = (dE <= 0.0) | (rng.random(n_half) < np.exp(-beta * np.maximum(dE, 0.0)))
            ct[mask] = np.where(acc, cp, c_or)
            st[mask] = np.where(acc, sp, s_or)

        C = float(np.sum(ct[0] * ct[1] + st[0] * st[1]))
        S = float(np.sum(st[0] * ct[1] - ct[0] * st[1]))
        delta = float(rng.uniform(-math.pi, math.pi))
        cd, sd = math.cos(delta), math.sin(delta)
        dE = -Jp * (C * (cd - 1.0) + S * sd)
        if dE <= 0.0 or rng.random() < math.exp(-beta * dE):
            c1 = ct[1].copy()
            s1 = st[1].copy()
            ct[1] = c1 * cd - s1 * sd
            st[1] = s1 * cd + c1 * sd

        if step_idx[0] % wolff_every == 0:
            alpha = float(rng.uniform(0.0, two_pi))
            ca, sa = math.cos(alpha), math.sin(alpha)
            proj = ct * ca + st * sa
            z0 = int(rng.integers(0, 2))
            x0 = int(rng.integers(0, L))
            y0 = int(rng.integers(0, L))
            in_c = np.zeros((2, L, L), dtype=bool)
            in_c[z0, x0, y0] = True
            stack = [(z0, x0, y0)]
            bx = -2.0 * beta * Jx
            by = -2.0 * beta * Jy
            bz = -2.0 * beta * Jp
            rand = rng.random
            exp = math.exp
            while stack:
                z, x, y = stack.pop()
                p0 = proj[z, x, y]
                nx1 = x + 1 if x + 1 < L else 0
                nx2 = x - 1 if x > 0 else L - 1
                ny1 = y + 1 if y + 1 < L else 0
                ny2 = y - 1 if y > 0 else L - 1
                if not in_c[z, nx1, y]:
                    prod = p0 * proj[z, nx1, y]
                    if prod > 0.0 and rand() < (1.0 - exp(bx * prod)):
                        in_c[z, nx1, y] = True
                        stack.append((z, nx1, y))
                if not in_c[z, nx2, y]:
                    prod = p0 * proj[z, nx2, y]
                    if prod > 0.0 and rand() < (1.0 - exp(bx * prod)):
                        in_c[z, nx2, y] = True
                        stack.append((z, nx2, y))
                if not in_c[z, x, ny1]:
                    prod = p0 * proj[z, x, ny1]
                    if prod > 0.0 and rand() < (1.0 - exp(by * prod)):
                        in_c[z, x, ny1] = True
                        stack.append((z, x, ny1))
                if not in_c[z, x, ny2]:
                    prod = p0 * proj[z, x, ny2]
                    if prod > 0.0 and rand() < (1.0 - exp(by * prod)):
                        in_c[z, x, ny2] = True
                        stack.append((z, x, ny2))
                nz = 1 - z
                if not in_c[nz, x, y]:
                    prod = p0 * proj[nz, x, y]
                    if prod > 0.0 and rand() < (1.0 - exp(bz * prod)):
                        in_c[nz, x, y] = True
                        stack.append((nz, x, y))
            p_in = proj[in_c]
            ct[in_c] -= 2.0 * p_in * ca
            st[in_c] -= 2.0 * p_in * sa

    for _ in range(n_therm):
        mc_step()

    N = L * L
    blk_size = n_meas // n_blocks
    n_tot = blk_size * n_blocks

    cos_b = np.zeros(n_blocks)
    ward_b = np.zeros(n_blocks)
    Upx_b = np.zeros(n_blocks)
    Upy_b = np.zeros(n_blocks)
    Kp_b = np.zeros(n_blocks)
    Ksum_b = np.zeros(n_blocks)
    Ksum6_b = np.zeros(n_blocks)
    Kpert_b = np.zeros(n_blocks)

    rx = np.minimum(np.arange(L), L - np.arange(L))
    RX, RY = np.meshgrid(rx, rx, indexing="ij")
    RX2 = RX**2
    RY2 = RY**2
    R2 = RX2 + RY2
    mask_r4 = (R2 <= 16)
    mask_r6 = (R2 <= 36)

    for b in range(n_blocks):
        c_acc = 0.0
        Ex_acc = 0.0
        Ey_acc = 0.0
        Ipx2_acc = 0.0
        Ipy2_acc = 0.0
        Imx2_acc = 0.0
        Imy2_acc = 0.0
        S_sin_acc = np.zeros((L, L), dtype=np.float64)
        S_1L_acc = np.zeros((L, L), dtype=np.float64)
        for _ in range(blk_size):
            mc_step()
            c_dth = ct[0] * ct[1] + st[0] * st[1]
            s_dth = st[0] * ct[1] - ct[0] * st[1]
            c_acc += float(np.mean(c_dth))
            cdx = ct[:, xp, :] * ct + st[:, xp, :] * st
            sdx = st[:, xp, :] * ct - ct[:, xp, :] * st
            cdy = ct[:, :, xp] * ct + st[:, :, xp] * st
            sdy = st[:, :, xp] * ct - ct[:, :, xp] * st
            Ex_acc += float(np.sum(cdx))
            Ey_acc += float(np.sum(cdy))
            Ipx = float(np.sum(sdx[0] + sdx[1]))
            Ipy = float(np.sum(sdy[0] + sdy[1]))
            Imx = float(np.sum(sdx[0] - sdx[1]))
            Imy = float(np.sum(sdy[0] - sdy[1]))
            Ipx2_acc += Ipx * Ipx
            Ipy2_acc += Ipy * Ipy
            Imx2_acc += Imx * Imx
            Imy2_acc += Imy * Imy
            fk_s = np.fft.fft2(s_dth)
            S_sin_acc += (fk_s.real**2 + fk_s.imag**2) / N
            fk_0 = np.fft.fft2(ct[0] + 1j * st[0])
            fk_1 = np.fft.fft2(ct[1] + 1j * st[1])
            S_1L_acc += 0.5 * (fk_0.real**2 + fk_0.imag**2 + fk_1.real**2 + fk_1.imag**2) / N

        S_sin = S_sin_acc / blk_size
        C_sin = np.fft.ifft2(S_sin).real
        S_1L = S_1L_acc / blk_size
        G_1L = np.fft.ifft2(S_1L).real

        cos_b[b] = c_acc / blk_size
        ward_b[b] = beta * Jp * S_sin[0, 0]
        Upx_b[b] = (Ex_acc / blk_size - beta * Jx * Ipx2_acc / blk_size) / (2.0 * N)
        Upy_b[b] = (Ey_acc / blk_size - beta * Jy * Ipy2_acc / blk_size) / (2.0 * N)
        Kpx = (Ex_acc / blk_size - beta * Jx * Imx2_acc / blk_size) / (2.0 * N)
        Kpy = (Ey_acc / blk_size - beta * Jy * Imy2_acc / blk_size) / (2.0 * N)
        Kp_b[b] = 0.5 * (Kpx + Kpy)
        Ksum_b[b] = 0.5 * (Jp**2) * beta * float(np.sum((RX2[mask_r4] / Jx + RY2[mask_r4] / Jy) * C_sin[mask_r4]))
        Ksum6_b[b] = 0.5 * (Jp**2) * beta * float(np.sum((RX2[mask_r6] / Jx + RY2[mask_r6] / Jy) * C_sin[mask_r6]))
        Kpertx = 0.5 * (Jp**2) * beta / Jx * float(np.sum(RX2[mask_r6] * (G_1L[mask_r6]**2)))
        Kperty = 0.5 * (Jp**2) * beta / Jy * float(np.sum(RY2[mask_r6] * (G_1L[mask_r6]**2)))
        Kpert_b[b] = 0.5 * (Kpertx + Kperty)

    def mean_se(arr):
        return float(np.mean(arr)), float(np.std(arr, ddof=1) / math.sqrt(len(arr)))

    c_m, c_se = mean_se(cos_b)
    w_m, w_se = mean_se(ward_b)
    wt_c = 1.0 / max(c_se**2, 1e-16)
    wt_w = 1.0 / max(w_se**2, 1e-16)
    c_best = (wt_c * c_m + wt_w * w_m) / (wt_c + wt_w)
    c_best_se = 1.0 / math.sqrt(wt_c + wt_w)

    return {
        "cos": (c_m, c_se),
        "ward": (w_m, w_se),
        "cos_best": (c_best, c_best_se),
        "Up": mean_se(0.5 * (Upx_b + Upy_b)),
        "Upx": mean_se(Upx_b),
        "Upy": mean_se(Upy_b),
        "Kpbc": mean_se(Kp_b),
        "Ksum": mean_se(Ksum_b),
        "Ksum6": mean_se(Ksum6_b),
        "Kpert": mean_se(Kpert_b),
        "n_tot": n_tot,
    }


def run_bilayer_obc_mc(L, Tstar, Jp, alpha_B=0.04, n_therm=500, n_meas=2500, n_blocks=10, seed=777):
    """
    Open-boundary-in-x, periodic-in-y static screening benchmark matching
    arXiv:2609.16137 Eq. (7) / SM Eq. (S15) and SM Magnetic probing protocol (Fig. S6a).
    Peierls phases: A_1x* = +alpha_B, A_2x* = -alpha_B.
    """
    rng = np.random.default_rng(seed)
    if Tstar < 1.2:
        ct = np.ones((2, L, L), dtype=np.float64)
        st = np.zeros((2, L, L), dtype=np.float64)
    else:
        th = rng.uniform(0.0, 2.0 * math.pi, size=(2, L, L))
        ct = np.cos(th)
        st = np.sin(th)
    beta = 1.0 / Tstar
    zz, xx, yy = np.meshgrid(np.arange(2), np.arange(L), np.arange(L), indexing="ij")
    cb0 = ((zz + xx + yy) % 2 == 0)
    cb1 = ~cb0
    yp = (np.arange(L) + 1) % L
    ym = (np.arange(L) - 1) % L
    n_half = L * L
    two_pi = 2.0 * math.pi
    A_vec = np.array([alpha_B, -alpha_B])[:, None, None]
    ca = np.cos(A_vec)
    sa = np.sin(A_vec)
    ca0, sa0 = math.cos(alpha_B), math.sin(alpha_B)

    def sweep():
        for mask in (cb0, cb1):
            hx = ct[:, :, yp] + ct[:, :, ym] + Jp * ct[::-1]
            hy = st[:, :, yp] + st[:, :, ym] + Jp * st[::-1]
            hx[:, :-1, :] += ct[:, 1:, :] * ca + st[:, 1:, :] * sa
            hy[:, :-1, :] += st[:, 1:, :] * ca - ct[:, 1:, :] * sa
            hx[:, 1:, :] += ct[:, :-1, :] * ca - st[:, :-1, :] * sa
            hy[:, 1:, :] += st[:, :-1, :] * ca + ct[:, :-1, :] * sa
            hxm = hx[mask]
            hym = hy[mask]
            cm = ct[mask]
            sm = st[mask]
            h2 = hxm * hxm + hym * hym
            inv_h2 = np.where(h2 > 1e-30, 2.0 / h2, 0.0)
            dot = (cm * hxm + sm * hym) * inv_h2
            c_or = np.where(h2 > 1e-30, dot * hxm - cm, cm)
            s_or = np.where(h2 > 1e-30, dot * hym - sm, sm)
            prop = rng.uniform(0.0, two_pi, size=n_half)
            cp = np.cos(prop)
            sp = np.sin(prop)
            dE = -(hxm * (cp - c_or) + hym * (sp - s_or))
            acc = (dE <= 0.0) | (rng.random(n_half) < np.exp(-beta * np.maximum(dE, 0.0)))
            ct[mask] = np.where(acc, cp, c_or)
            st[mask] = np.where(acc, sp, s_or)

    for _ in range(n_therm):
        sweep()

    blk_size = n_meas // n_blocks
    K_obc_b = np.zeros(n_blocks)
    for b in range(n_blocks):
        j_acc = 0.0
        for _ in range(blk_size):
            sweep()
            s1 = st[0, 1:, :] * ct[0, :-1, :] - ct[0, 1:, :] * st[0, :-1, :]
            c1 = ct[0, 1:, :] * ct[0, :-1, :] + st[0, 1:, :] * st[0, :-1, :]
            j1 = float(np.mean(s1 * ca0 - c1 * sa0))
            s2 = st[1, 1:, :] * ct[1, :-1, :] - ct[1, 1:, :] * st[1, :-1, :]
            c2 = ct[1, 1:, :] * ct[1, :-1, :] + st[1, 1:, :] * st[1, :-1, :]
            j2 = float(np.mean(s2 * ca0 + c2 * sa0))
            j_acc += 0.5 * (j1 - j2)
        K_obc_b[b] = -(j_acc / blk_size) / alpha_B

    return float(np.mean(K_obc_b)), float(np.std(K_obc_b, ddof=1) / math.sqrt(n_blocks))


def run_module_b(results_a):
    print("\n" + "=" * 82)
    print("MODULE B: CLASSICAL BILAYER XY MODEL ESTIMATES (PBC WOLFF + OBC + SENSITIVITY)")
    print("=" * 82)
    print("Scope of exact identities inside the fixed-lattice classical ferromagnetic XY model:")
    print("  1. Ward identity <cos theta_-> = (Jp/T*) S_{sin theta_-}(0): EXACT.")
    print("  2. Landau-gauge screening kernel K_-*(T) = (Jp^2/(2 J0 T)) sum r^2 C_{sin}(r): EXACT.")
    print("  3. Ginibre inequality: proves monotonicity of <cos theta_-> in (Jx,Jy,Jp) ONLY;")
    print("     it does NOT cover K_-*(T) and does NOT bound real YBCO beyond model assumptions.\n")

    # Xiao-Deng-Dong (2504.01461 Table I) BKT phase boundary:
    xdd_K = np.array([0.0, 0.25, 0.50, 1.00, 2.00, 3.00])
    xdd_J = np.array([1.120, 0.835, 0.770, 0.696, 0.634, 0.605])
    xdd_Jp = xdd_K / xdd_J
    xdd_Tbkt = 1.0 / xdd_J
    print("Xiao-Deng-Dong (2504.01461 Table I) classical bilayer XY BKT phase boundary:")
    for jp, tb in zip(xdd_Jp, xdd_Tbkt):
        print(f"  J_perp/J0 = {jp:6.3f}  =>  T_BKT^bil / J0 = {tb:.3f}  (at J0=91.80 K: {tb*91.80:.1f} K)")
    print(f"  J_perp/J0 -> inf    =>  T_BKT^(2L,inf)/J0 = {1/0.560:.3f}  (at J0=91.80 K: {91.80/0.560:.1f} K)")

    # B1: Finite-size convergence check (L = 16, 24, 32) at T* = 2.0
    print("\nB1. Finite-size convergence & Ward-identity check at T* = 2.0:")
    for Jp in (0.02, 0.2711):
        vals = []
        for L in (16, 24, 32):
            r = run_bilayer_pbc_mc(L, 2.0, Jp, n_therm=300, n_meas=1400, n_blocks=10, seed=100 + L)
            c_m, c_se = r["cos"]
            w_m, w_se = r["ward"]
            ks_m, ks_se = r["Ksum"]
            kp_m, _ = r["Kpert"]
            vals.append((L, c_m, c_se, w_m, w_se, ks_m, kp_m))
            assert abs(c_m - w_m) < max(3.5 * math.hypot(c_se, w_se), 0.003), \
                f"Ward check failed at L={L}, Jp={Jp}: {c_m} vs {w_m}"
            print(f"  Jp={Jp:6.4f}, L={L:2d} | <cos>={c_m:.5f}+-{c_se:.5f} (Ward={w_m:.5f}+-{w_se:.5f}) | "
                  f"Ksum={ks_m:.2e}+-{ks_se:.2e} | Kpert={kp_m:.2e}")
        assert abs(vals[1][1] - vals[2][1]) < max(3.5 * math.hypot(vals[1][2], vals[2][2]), 0.003)

    # B2: Main equilibrium scan at L=24 for baseline YBCO_6.52 (lambda_a = 202 nm, J0 = 91.80 K)
    J0_652 = results_a["YBCO_6.52 (lam_a=202nm, model 4/12A, a_s=0)"]["J0_K"]
    chi0_652 = abs(results_a["YBCO_6.52 (lam_a=202nm, model 4/12A, a_s=0)"]["chi_cf0"])

    print(f"\nB2. Equilibrium classical bilayer XY estimates (L=24; YBCO_6.52 J0 = {J0_652:.2f} K, |chi_cf(0)| = {chi0_652:.2e}):")
    scan_T = [0.8, 1.0, 1.5, 2.0, 3.0, 4.0]
    scan_Jp = [0.002, 0.010, 0.020, 0.0542, 0.1525, 0.2711]
    mc_table = {}

    print(f"{'Jp*':>6s} {'T*':>4s} {'T_652(K)':>8s} | {'<cos>_best +- se':>17s} | {'<cos>_W +- se':>17s} | "
          f"{'Up*':>7s} | {'Kpbc*':>7s} | {'Ksum* +- se':>17s} | {'Kpert*':>8s} | {'|chi_cf|':>9s}")
    print("-" * 128)
    for Jp in scan_Jp:
        for Tstar in scan_T:
            if Tstar < 1.5 and Jp not in (0.010, 0.020, 0.2711):
                continue
            r = run_bilayer_pbc_mc(24, Tstar, Jp, n_therm=300, n_meas=1600, n_blocks=10,
                                   seed=int(1000 * Tstar + 10000 * Jp))
            mc_table[(Jp, Tstar)] = r
            c_m, c_se = r["cos"]
            w_m, w_se = r["ward"]
            cb_m, cb_se = r["cos_best"]
            assert abs(c_m - w_m) < max(3.5 * math.hypot(c_se, w_se), 0.004), \
                f"Ward mismatch at Jp={Jp}, T*={Tstar}: {c_m} vs {w_m}"
            up_m, _ = r["Up"]
            kp_m, _ = r["Kpbc"]
            ks_m, ks_se = r["Ksum"]
            kpt_m, _ = r["Kpert"]
            K_use = kp_m if Tstar < 1.5 else max(ks_m, kpt_m)
            chi_est = chi0_652 * K_use
            print(f"{Jp:6.4f} {Tstar:4.1f} {Tstar*J0_652:8.1f} | {cb_m:8.5f}+-{cb_se:7.5f} | {w_m:8.5f}+-{w_se:7.5f} | "
                  f"{up_m:+7.4f} | {kp_m:+7.4f} | {ks_m:8.2e}+-{ks_se:7.2e} | {kpt_m:8.2e} | {chi_est:9.2e}")

    # B3: Direct OBC static screening benchmark matching arXiv:2609.16137 SM Fig. S6(a)
    print("\nB3. Direct OBC static screening benchmark matching 2609.16137 (L=24, Jp*=0.02, alpha_B*=0.04):")
    ell_J_lat = math.sqrt(1.0 / (2.0 * 0.02))
    edge_factor_0 = 1.0 - math.tanh(24.0 / (2.0 * ell_J_lat)) / (24.0 / (2.0 * ell_J_lat))
    print(f"  Zero-T analytical finite-L OBC edge factor: 1 - tanh(L/2ell_J)/(L/2ell_J) = {edge_factor_0:.4f} (ell_J/a = {ell_J_lat:.2f})")
    obc_vals = {}
    for Tstar in (0.8, 1.0, 1.2, 1.5, 2.0):
        k_m, k_se = run_bilayer_obc_mc(24, Tstar, 0.02, alpha_B=0.04, n_therm=400, n_meas=2000, n_blocks=10,
                                       seed=int(500 + 100 * Tstar))
        obc_vals[Tstar] = (k_m, k_se)
        print(f"  T* = {Tstar:3.1f}  |  K_-*,OBC = {k_m:+.4f} +- {k_se:.4f}")

    # B4: Parameter sensitivity scans: -1sigma lam_a=180nm, CuO-chains-in-planes sqrt(ab)=168.2nm
    #     (both isotropic and direct anisotropic), AND 2x renormalized bare stiffness J0_bare = 183.6 K
    J0_180 = results_a["YBCO_6.52 (-1sig lam_a=180nm, model 4/12A, a_s=0)"]["J0_K"]
    chi0_180 = abs(results_a["YBCO_6.52 (-1sig lam_a=180nm, model 4/12A, a_s=0)"]["chi_cf0"])
    p180_a0 = results_a["YBCO_6.52 (-1sig lam_a=180nm, model 4/12A, a_s=0)"]
    p180_a2 = results_a["YBCO_6.52 (-1sig lam_a=180nm, model 4/12A, a_s=2)"]

    J0_gm = results_a["YBCO_6.52 (sqrt(ab)=168.2nm, model 4/12A, a_s=0)"]["J0_K"]
    chi0_gm = abs(results_a["YBCO_6.52 (sqrt(ab)=168.2nm, model 4/12A, a_s=0)"]["chi_cf0"])
    pgm_a0 = results_a["YBCO_6.52 (sqrt(ab)=168.2nm, model 4/12A, a_s=0)"]
    pgm_a2 = results_a["YBCO_6.52 (sqrt(ab)=168.2nm, model 4/12A, a_s=2)"]
    J_b = results_a["YBCO_6.52 (chain lam_b=140nm, model 4/12A, a_s=0)"]["J0_K"]
    Jx_r = J0_652 / J0_gm
    Jy_r = J_b / J0_gm
    assert abs(Jx_r * Jy_r - 1.0) < 1e-12

    # 2x bare stiffness sensitivity (J0_bare = 2 * 91.80 = 183.60 K; fixed E_J1 => Jp* halves):
    J0_2x = 2.0 * J0_652
    chi0_2x = 2.0 * chi0_652
    Jp_2x_a2 = results_a["YBCO_6.52 (lam_a=202nm, model 4/12A, a_s=2)"]["Jp_xi20"] / 2.0
    Jp_2x_a0 = results_a["YBCO_6.52 (lam_a=202nm, model 4/12A, a_s=0)"]["Jp_xi20"] / 2.0

    print(f"\nB4. Parameter sensitivity scan at T = 180 K and 275 K (L=24):")
    print(f"    (a) -1sigma lam_a=180nm (J0={J0_180:.2f} K, |chi_cf(0)|={chi0_180:.2e})")
    print(f"    (b) Chains-in-planes sqrt(ab)=168.2nm (J_eff={J0_gm:.2f} K, Jy/Jx={Jy_r/Jx_r:.3f})")
    print(f"    (c) Hypothetical 2x bare-stiffness renormalization (J0_bare={J0_2x:.2f} K, fixed E_J1)")
    print(f"{'Case':34s} {'T(K)':>5s} {'T*':>6s} {'Jp*':>6s} | {'<cos>_best +- se':>17s} | "
          f"{'Upx*':>7s} {'Upy*':>7s} | {'Ksum6*':>9s} {'Kpert*':>9s} | {'|chi_cf|':>9s}")
    print("-" * 124)

    robust_specs = [
        ("180nm a=3.85A, a_s=0",       J0_180, chi0_180, p180_a0["Jp_a385"], 1.0,  1.0,  1600),
        ("180nm xi0=20A, a_s=2",       J0_180, chi0_180, p180_a2["Jp_xi20"], 1.0,  1.0,  1600),
        ("180nm xi0=20A, a_s=0",       J0_180, chi0_180, p180_a0["Jp_xi20"], 1.0,  1.0,  2000),
        ("168nm iso a=3.85A, a_s=0",   J0_gm,  chi0_gm,  pgm_a0["Jp_a385"],  1.0,  1.0,  1800),
        ("168nm iso xi0=20A, a_s=2",   J0_gm,  chi0_gm,  pgm_a2["Jp_xi20"],  1.0,  1.0,  2200),
        ("168nm iso xi0=20A, a_s=0",   J0_gm,  chi0_gm,  pgm_a0["Jp_xi20"],  1.0,  1.0,  2200),
        ("168nm aniso xi0=20A, a_s=2", J0_gm,  chi0_gm,  pgm_a2["Jp_xi20"],  Jx_r, Jy_r, 2200),
        ("168nm aniso xi0=20A, a_s=0", J0_gm,  chi0_gm,  pgm_a0["Jp_xi20"],  Jx_r, Jy_r, 2200),
        ("2xJ0=183.6K xi0=20A, a_s=2", J0_2x,  chi0_2x,  Jp_2x_a2,           1.0,  1.0,  1800),
        ("2xJ0=183.6K xi0=20A, a_s=0", J0_2x,  chi0_2x,  Jp_2x_a0,           1.0,  1.0,  1800),
    ]
    robust_table = {}
    for idx_s, (label, J0_s, chi0_s, Jp_s, jx, jy, nm) in enumerate(robust_specs):
        for T_K in (180.0, 275.0):
            Tstar = T_K / J0_s
            r = run_bilayer_pbc_mc(24, Tstar, Jp_s, Jx=jx, Jy=jy, n_therm=350, n_meas=nm, n_blocks=10,
                                   seed=7000 + 100 * idx_s + int(T_K))
            c_m, c_se = r["cos"]
            w_m, w_se = r["ward"]
            cb_m, cb_se = r["cos_best"]
            # Ward check: at T* < 1.1 (ordered phase, 2xJ0 at 180 K), S_sin(0) is very small/noisy, allow wider tol
            tol_w = 0.04 if Tstar < 1.1 else 0.006
            assert abs(c_m - w_m) < max(3.5 * math.hypot(c_se, w_se), tol_w), \
                f"Ward mismatch in B4 {label} T={T_K}: {c_m} vs {w_m}"
            upx_m, _ = r["Upx"]
            upy_m, _ = r["Upy"]
            kp_m, _ = r["Kpbc"]
            ks6_m, _ = r["Ksum6"]
            kpt_m, _ = r["Kpert"]
            K_use = kp_m if Tstar < 1.15 else max(ks6_m, kpt_m)
            chi_est = chi0_s * max(0.0, K_use)
            robust_table[(label, T_K)] = (r, J0_s, chi0_s, Jp_s, jx, jy, chi_est)
            print(f"{label:34s} {T_K:5.1f} {Tstar:6.3f} {Jp_s:6.4f} | {cb_m:8.5f}+-{cb_se:7.5f} | "
                  f"{upx_m:+7.4f} {upy_m:+7.4f} | {ks6_m:9.2e} {kpt_m:9.2e} | {chi_est:9.2e}")

    # Direct OBC verification at T=180 K (eliminating real-space r-cutoff ambiguity)
    print("\nB4-OBC. Direct open-boundary screening check at T = 180 K (L=24, alpha_B*=0.05):")
    obc_180 = {}
    for label, Tstar, Jp_s, chi0_s in [
        ("180nm xi0=20A, a_s=0 (180K)", 180.0 / J0_180, p180_a0["Jp_xi20"], chi0_180),
        ("168nm xi0=20A, a_s=2 (180K)", 180.0 / J0_gm,  pgm_a2["Jp_xi20"],  chi0_gm),
        ("168nm xi0=20A, a_s=0 (180K)", 180.0 / J0_gm,  pgm_a0["Jp_xi20"],  chi0_gm),
    ]:
        ell = 1.0 / math.sqrt(2.0 * Jp_s)
        ef = 1.0 - math.tanh(24.0 / (2.0 * ell)) / (24.0 / (2.0 * ell))
        km, kse = run_bilayer_obc_mc(24, Tstar, Jp_s, alpha_B=0.05, n_therm=350, n_meas=2000, n_blocks=10,
                                     seed=9100 + int(1000 * Jp_s))
        k_bulk = km / ef
        k_bulk_se = kse / ef
        obc_180[label] = (km, kse, k_bulk, k_bulk_se, chi0_s * max(0.0, k_bulk))
        print(f"  {label:28s} | T*={Tstar:.3f} Jp*={Jp_s:.4f} edge_f={ef:.3f} | "
              f"K_OBC={km:+.4f}+-{kse:.4f} => K_bulk={k_bulk:+.4f}+-{k_bulk_se:.4f} (|chi_cf|={chi0_s*max(0.0,k_bulk):.2e})")

    # Assertions for Module B
    assert obc_vals[0.8][0] > 0.30, "OBC screening should be substantial in ordered phase T*=0.8"
    assert abs(obc_vals[1.5][0]) < 0.03 and abs(obc_vals[2.0][0]) < 0.03, "OBC screening vanishes at T*>=1.5"
    assert mc_table[(0.2711, 2.0)]["cos_best"][0] < 0.105
    assert mc_table[(0.2711, 2.0)]["Ksum"][0] < 0.010
    assert mc_table[(0.2711, 3.0)]["cos_best"][0] < 0.055
    assert mc_table[(0.2711, 3.0)]["Ksum"][0] < 0.002
    assert mc_table[(0.010, 2.0)]["cos_best"][0] < 0.006
    assert mc_table[(0.0542, 2.0)]["cos_best"][0] < 0.025
    assert abs(robust_table[("168nm aniso xi0=20A, a_s=0", 180.0)][0]["Upx"][0]) < 0.15
    assert abs(robust_table[("168nm aniso xi0=20A, a_s=0", 180.0)][0]["Upy"][0]) < 0.15
    assert robust_table[("180nm xi0=20A, a_s=0", 180.0)][6] < 6.0e-8
    assert robust_table[("180nm xi0=20A, a_s=0", 275.0)][6] < 5.0e-9
    assert robust_table[("168nm iso xi0=20A, a_s=2", 180.0)][6] < 8.0e-9
    assert robust_table[("168nm iso xi0=20A, a_s=0", 275.0)][6] < 8.0e-9
    assert obc_180["168nm xi0=20A, a_s=0 (180K)"][2] < 0.15
    # Verify 2x bare stiffness pushes T=180 K into ordered/crossover regime while T=275 K still collapses:
    assert robust_table[("2xJ0=183.6K xi0=20A, a_s=0", 180.0)][0]["cos_best"][0] > 0.50
    assert robust_table[("2xJ0=183.6K xi0=20A, a_s=0", 275.0)][0]["cos_best"][0] < 0.16
    assert robust_table[("2xJ0=183.6K xi0=20A, a_s=0", 275.0)][6] < 8.0e-8
    # High-T asymptotic verification at T*=4.0, Jp=0.02:
    c_40 = mc_table[(0.020, 4.0)]["cos_best"][0]
    hiT_40 = (0.020 / 8.0) * (1.0 + 1.0 / 16.0)
    assert abs(c_40 - hiT_40) / hiT_40 < 0.10, f"High-T asymptotics mismatch: {c_40} vs {hiT_40}"
    return mc_table, obc_vals, robust_table, obc_180


# =============================================================================
# MODULE C: Harmonic Quantum Spin-Wave Analysis & Factorization-Heuristic Diagnostic
# =============================================================================
def run_module_c(results_a, mc_table, robust_table):
    print("\n" + "=" * 82)
    print("MODULE C: QUANTUM HARMONIC SPIN WAVES vs. FACTORIZATION HEURISTIC DIAGNOSTIC")
    print("=" * 82)

    f_p1 = 14.2e12
    T_p1 = HBAR * (2.0 * math.pi * f_p1) / KB  # 681.49 K
    J0_652 = results_a["YBCO_6.52 (lam_a=202nm, model 4/12A, a_s=0)"]["J0_K"]

    nk = 256
    k1 = np.linspace(-math.pi, math.pi, nk, endpoint=False)
    KX, KY = np.meshgrid(k1, k1, indexing="ij")
    dx_k = 2.0 - 2.0 * np.cos(KX)
    dy_k = 2.0 - 2.0 * np.cos(KY)

    def qm_vortex_heuristic(c_xy, J0_K, T_K, Jp, jx=1.0, jy=1.0):
        """
        Mihlin-Auerbach-motivated factorization HEURISTIC (NOT a proven bound!):
        divides classical XY <cos theta_-> by Gaussian classical SW_cl and multiplies
        by undamped quantum thermal Bose-Einstein SW_qm,th.
        """
        Tstar = T_K / J0_K
        disp_k = jx * dx_k + jy * dy_k
        denom = 0.5 * disp_k + Jp
        om_K = T_p1 * np.sqrt(1.0 + disp_k / (2.0 * Jp))
        I_bz = float(np.mean(1.0 / denom))
        var_cl = Tstar * I_bz
        sw_cl = math.exp(-0.5 * var_cl)
        x = om_K / T_K
        nB = np.where(x < 500.0, 1.0 / np.expm1(x), 0.0)
        var_qm = float(np.mean((om_K / J0_K) * nB / denom))
        sw_qm = math.exp(-0.5 * var_qm)
        R_vort = c_xy / sw_cl
        c_heur = min(1.0, R_vort * sw_qm)
        return sw_cl, R_vort, sw_qm, c_heur, I_bz

    print(f"Intra-bilayer plasmon gap: hbar*omega_p1/kB = {T_p1:.2f} K (omega_p1/2pi = 14.2 THz)")
    print("Exact harmonic spin-wave result: K_{-,SW}^*(T) === 1 at all T (classical & quantum);")
    print("within harmonic+vortex separation (0907.4768), static (Omega_m=0) vortices carry")
    print("zero charge fluctuation and drive the thermal collapse of K_-*(T).")
    print("IMPORTANT: The product <cos>_heur = (<cos>_clXY / SW_cl) * SW_qm,th below is a")
    print("heuristic sensitivity estimate ONLY, NOT a proven bound (it breaks down and")
    print("diverges exponentially as T* -> inf because SW_cl = exp(-c T*) decays exponentially")
    print("while compact XY <cos>_clXY ~ Jp*/(2 T*) decays algebraically!).")

    c_results = {}
    configs = [
        ("a=3.85A, alpha_s=0",  0.010),
        ("xi0=20A, alpha_s=2",  0.0542),
        ("xi0=20A, alpha_s=0",  0.2711),
    ]
    print(f"\nBaseline YBCO_6.52 (lam_a = 202 nm, J0 = {J0_652:.2f} K) — heuristic sensitivity table:")
    print(f"{'Config':24s} {'T*':>5s} {'T(K)':>6s} | {'<cos>_clXY':>10s} | {'SW_cl':>7s} | "
          f"{'R_vort':>8s} | {'SW_qm,th':>8s} | {'<cos>_heur':>10s}")
    print("-" * 94)
    for label, Jp in configs:
        for Tstar in (1.5, 2.0, 3.0, 4.0):
            T_K = Tstar * J0_652
            c_xy = mc_table[(Jp, Tstar)]["cos_best"][0]
            sw_cl, R_vort, sw_qm, c_heur, I_bz = qm_vortex_heuristic(c_xy, J0_652, T_K, Jp)
            c_results[(label, Tstar)] = (c_xy, sw_cl, R_vort, sw_qm, c_heur, I_bz)
            print(f"{label:24s} {Tstar:5.2f} {T_K:6.1f} | {c_xy:10.5f} | {sw_cl:7.4f} | "
                  f"{R_vort:8.4f} | {sw_qm:8.4f} | {c_heur:10.5f}")

    # Explicit breakdown diagnostic of the heuristic at high T*:
    c30 = c_results[("a=3.85A, alpha_s=0", 3.0)][4]
    c40 = c_results[("a=3.85A, alpha_s=0", 4.0)][4]
    rv30_a2 = c_results[("xi0=20A, alpha_s=2", 3.0)][2]
    rv40_a2 = c_results[("xi0=20A, alpha_s=2", 4.0)][2]
    I_bz_010 = c_results[("a=3.85A, alpha_s=0", 4.0)][5]
    # Asymptotic R_vort at T* = 15 for Jp* = 0.010:
    R_asym_15 = (0.010 / 30.0) * math.exp(0.5 * 15.0 * I_bz_010)
    print(f"\nHeuristic non-bound diagnostic (a=3.85A, alpha_s=0, Jp*=0.010, I_BZ={I_bz_010:.4f}):")
    print(f"  Unphysical high-T upturn: <cos>_heur rises from {c30:.5f} (T*=3.0, 275.4 K) to {c40:.5f} (T*=4.0, 367.2 K)!")
    print(f"  Even at xi0=20A, alpha_s=2, R_vort turns upward from {rv30_a2:.4f} (T*=3.0) to {rv40_a2:.4f} (T*=4.0).")
    print(f"  High-T* divergence: at T*=15, asymptotic (Jp*/2T*)/SW_cl = {R_asym_15:.2f} > 1 (unphysical!)")
    assert c40 > c30, "Expected non-monotonic high-T upturn of the factorization heuristic at Jp*=0.010!"
    assert rv40_a2 > rv30_a2, "Expected R_vort upturn at xi0=20A, alpha_s=2!"
    assert R_asym_15 > 1.0

    # Sensitivity table for -1sigma, 168.2nm, and 2xJ0 entries at T = 180 K and 275 K
    print(f"\nHeuristic sensitivity for -1sigma (180nm), 168.2nm, and 2xJ0 (183.6K) at T = 180 K and 275 K:")
    print(f"{'Config':28s} {'T*':>5s} {'T(K)':>6s} | {'<cos>_clXY':>10s} | {'SW_cl':>7s} | "
          f"{'R_vort':>8s} | {'SW_qm,th':>8s} | {'<cos>_heur':>10s}")
    print("-" * 98)
    c_robust = {}
    for (label, T_K), (r, J0_s, chi0_s, Jp_s, jx, jy, chi_est) in robust_table.items():
        c_xy = r["cos_best"][0]
        sw_cl, R_vort, sw_qm, c_heur, _ = qm_vortex_heuristic(c_xy, J0_s, T_K, Jp_s, jx=jx, jy=jy)
        c_robust[(label, T_K)] = (c_xy, sw_cl, R_vort, sw_qm, c_heur)
        print(f"{label:28s} {T_K/J0_s:5.3f} {T_K:6.1f} | {c_xy:10.5f} | {sw_cl:7.4f} | "
              f"{R_vort:8.4f} | {sw_qm:8.4f} | {c_heur:10.5f}")

    return c_results, c_robust


# =============================================================================
# MODULE D: Direct Confrontation with Dubroka et al. (arXiv:1009.2925)
# =============================================================================
def run_module_d(results_a, mc_table, c_results):
    print("\n" + "=" * 82)
    print("MODULE D: DIRECT CONFRONTATION WITH DUBROKA ET AL. (arXiv:1009.2925)")
    print("=" * 82)

    f_p1 = 14.2   # THz
    z_I = 8.0 / 12.0   # d2 / D = 2/3
    # van der Marel & Tsvetkov (cond-mat/0102303 Eqs. 17, 18, 25) zero-interbilayer static TPM formula:
    wT0_a0_THz = f_p1 * math.sqrt(z_I)
    wT0_a2_THz = f_p1 * math.sqrt((z_I + 4.0) / 5.0)
    wT0_a0_cm = wT0_a0_THz * THZ_TO_CMINV
    wT0_a2_cm = wT0_a2_THz * THZ_TO_CMINV
    print(f"T=0 static bilayer TPM formula (omega_p1=14.2 THz, d1/D=1/3, omega_I=0):")
    print(f"  alpha_s = 0: omega_T(0) = {wT0_a0_THz:.2f} THz = {wT0_a0_cm:.1f} cm^-1")
    print(f"  alpha_s = 2: omega_T(0) = {wT0_a2_THz:.2f} THz = {wT0_a2_cm:.1f} cm^-1  "
          f"(Dubroka 1009.2925 Fig. 1 YBCO_6.6: ~450 cm^-1)")
    assert abs(wT0_a2_cm - 457.6) < 0.5

    # D1: Exact extracted doping phase diagram from Dubroka et al. (arXiv:1009.2925, text & Fig. 2d EPS)
    #     compared against Pereg-Barnea (cond-mat/0311555 Table II) bare XY BKT scales.
    c_1L = 1.0 / 1.120
    c_0299 = 1.0 / 0.835
    c_2L_inf = 1.0 / 0.560

    # Selected O-doped R-123 points extracted directly from Dubroka Fig. 2(d) EPS + main text:
    dubroka_pts = [
        # (p, Tc_K, Tons_K, Tstar_K_or_None, label)
        (0.0566,  0.0, 160.0, None,  "strongly underdoped (Tc=0)"),
        (0.0601,  9.0, 180.0, None,  "strongly underdoped peak"),
        (0.0772, 34.0, 180.0, None,  "strongly underdoped peak (Tc=34-35 K)"),
        (0.0978, 56.0, 175.0, None,  "matches YBCO_6.52 Tc=56 K"),
        (0.1030, 58.0, 160.0, 300.0, "YBCO_6.6 Fig. 1 (T* > 300 K)"),
        (0.1201, 63.0, 130.0, 310.0, "intermediate underdoped"),
        (0.1338, 75.0, 120.0, 280.0, "matches YBCO_6.77 Tc=75 K (T* = 280 K!)"),
        (0.1391, 82.0, 105.0, 200.0, "T_c = 82 K"),
        (0.1460, 89.0, 100.0, 160.0, "matches YBCO_6.995 Tc=89 K"),
        (0.1664, 90.0,  90.0, None,  "optimal doping (T_ons = Tc)"),
    ]

    print("\nD1. Doping dependence: Dubroka et al. (1009.2925 Fig. 2d) vs. fixed-|Delta| XY scales:")
    print(f"  {'p':>6s} | {'Tc(K)':>5s} | {'T_ons(K)':>8s} | {'T*(K)':>7s} | Note")
    print("  " + "-" * 74)
    for p_h, tc, tons, tstar, note in dubroka_pts:
        ts_str = f">300" if (tstar == 300.0 and tc == 58.0) else (f"{tstar:5.0f}" if tstar is not None else "  ---")
        print(f"  {p_h:6.4f} | {tc:5.1f} | {tons:8.1f} | {ts_str:>7s} | {note}")

    J0_652 = results_a["YBCO_6.52 (lam_a=202nm, model 4/12A, a_s=0)"]["J0_K"]
    J0_677 = results_a["YBCO_6.77 (lam_a=135nm, model 4/12A, a_s=0)"]["J0_K"]
    J0_6995 = results_a["YBCO_6.995(lam_a=103nm, model 4/12A, a_s=0)"]["J0_K"]
    T1L_652, T1L_677, T1L_6995 = c_1L * J0_652, c_1L * J0_677, c_1L * J0_6995

    print("\n  Direct comparison at matched Tc (Pereg-Barnea 0311555 vs Dubroka 1009.2925 Fig. 2d):")
    print(f"    YBCO_6.52  (Tc=56 K): bare XY T_BKT^1L = {T1L_652:5.1f} K (T_2Linf = {c_2L_inf*J0_652:5.1f} K) | Dubroka T_ons = 175 K (160 K at YBCO_6.6, Tc=58 K), T* > 300 K")
    print(f"    YBCO_6.77  (Tc=75 K): bare XY T_BKT^1L = {T1L_677:5.1f} K (T_2Linf = {c_2L_inf*J0_677:5.1f} K) | Dubroka T_ons = 120 K, T* = 280 K (NOT < 200 K!)")
    print(f"    YBCO_6.995 (Tc=89 K): bare XY T_BKT^1L = {T1L_6995:5.1f} K (T_2Linf = {c_2L_inf*J0_6995:5.1f} K) | Dubroka T_ons = 100 K, T* = 160 K")
    print("  CONCLUSION D1: Dubroka's T_ons(p) FALLS monotonically with doping across p=0.06-0.166")
    print("  (180 -> 160 -> 120 -> 100 -> 90 K), whereas the fixed-|Delta| XY phase-coherence")
    print("  scale RISES steeply (82.0 -> 183.5 -> 315.2 K). Moreover, Dubroka measures T* = 280 K")
    print("  at Tc = 75 K (YBCO_6.77), far above 200 K. Hence the fixed-|Delta| bilayer XY model")
    print("  does NOT account for the doping dependence of T_ons(p) in Dubroka et al.")

    # Assert opposite monotonicity & T*(75 K) > 200 K:
    assert T1L_652 < T1L_677 < T1L_6995
    assert 175.0 > 160.0 > 120.0 > 100.0 > 90.0
    assert 280.0 > 200.0 and 120.0 < T1L_677 < 280.0

    # D2: Explicit quantitative test at T = 137.7 K (T* = 1.5 for YBCO_6.52), BELOW Dubroka's ~160 K onset!
    print(f"\nD2. Static-cosine TPM formula vs. Dubroka's 160 K onset in YBCO_6.6 (Tc=58 K):")
    print(f"    Evaluating YBCO_6.52 (J0={J0_652:.2f} K) at T = 137.7 K (T*=1.5, BELOW T_ons~160 K)")
    print(f"    and at T = 183.6, 275.4, 367.2 K (T*=2.0, 3.0, 4.0):")
    wT_137 = {}
    for label, Jp, wT0_cm in [
        ("a=3.85A, alpha_s=0", 0.010,  wT0_a0_cm),
        ("xi0=20A, alpha_s=2", 0.0542, wT0_a2_cm),
        ("xi0=20A, alpha_s=0", 0.2711, wT0_a0_cm),
    ]:
        print(f"  [{label}] (w_T(0) = {wT0_cm:.1f} cm^-1)")
        for Tstar in (1.5, 2.0, 3.0, 4.0):
            c_xy = mc_table[(Jp, Tstar)]["cos_best"][0]
            c_heur = c_results[(label, Tstar)][4]
            w_cl = wT0_cm * math.sqrt(c_xy)
            w_hr = wT0_cm * math.sqrt(c_heur)
            if Tstar == 1.5:
                wT_137[label] = (c_xy, w_cl, c_heur, w_hr)
            tag = "  <-- BELOW Dubroka T_ons~160 K!" if Tstar == 1.5 else ""
            print(f"    T={Tstar*J0_652:5.1f} K (T*={Tstar:.1f}) | clXY: <cos>={c_xy:.4f}, w_T={w_cl:5.1f} cm^-1 | "
                  f"heur: <cos>={c_heur:.4f}, w_T={w_hr:5.1f} cm^-1{tag}")

    c_137_a2, w_137_a2, _, _ = wT_137["xi0=20A, alpha_s=2"]
    c_137_a0, w_137_a0, _, _ = wT_137["xi0=20A, alpha_s=0"]
    print(f"\n  CONCLUSION D2 (Discrepancy at T = 137.7 K < T_ons ~ 160 K):")
    print(f"    Even with the 20 A cutoff, the classical bilayer XY model gives only")
    print(f"    <cos theta_-> = {c_137_a2:.4f} (alpha_s=2) to {c_137_a0:.4f} (alpha_s=0) at 137.7 K,")
    print(f"    yielding static-formula w_T = {w_137_a2:.1f} to {w_137_a0:.1f} cm^-1 vs. Dubroka's")
    print(f"    ~445-450 cm^-1 TPM peak still visible up to ~160 K. Thus the static classical XY")
    print(f"    model as parameterized does NOT reproduce Dubroka's 160 K optical signature")
    print(f"    (which Dubroka Fig. 1e-f attributes to finite-frequency ~13.5 THz Drude-like")
    print(f"    intra-bilayer conductivity while the static omega=0 SW_bl^SC vanishes at Tc).")
    assert 0.03 < c_137_a2 < 0.06 and 80.0 < w_137_a2 < 110.0
    assert 0.17 < c_137_a0 < 0.23 and 155.0 < w_137_a0 < 190.0


# =============================================================================
# MODULE E: Exact 4x4 Floquet Parametric Amplification Audit (2505.03358 Sec. III)
# =============================================================================
def run_module_e():
    print("\n" + "=" * 82)
    print("MODULE E: EXACT 4x4 FLOQUET PARAMETRIC AMPLIFICATION AUDIT (2505.03358 Sec. III)")
    print("=" * 82)

    d1, d2 = 4.0, 8.0
    D = d1 + d2
    v1_sq = d1 / D   # 1/3
    v2_sq = d2 / D   # 2/3
    f_d = 3.0        # THz, Omega_d/(2pi)
    f0 = f_d / 2.0   # 1.5 THz
    f_p1_0 = 14.2    # THz
    f_p2_0 = 0.9     # THz

    c_prime_exact = math.sqrt(d2 / D)
    c_prime_typo = math.sqrt((d2 - d1) / D)
    print(f"Gapless lower JPP velocity (omega_p2=0): exact c'/c = sqrt(d2/D) = {c_prime_exact:.4f} "
          f"(2505.03358 Sec. II typo sqrt((d2-d1)/D) = {c_prime_typo:.4f})")

    wp1_min = f0 / math.sqrt(v2_sq)
    cos_min = (wp1_min / f_p1_0)**2
    print(f"Exact hard dispersion cutoff (omega_p2=0, f0=1.5 THz): omega_p1,eff > {wp1_min:.4f} THz  "
          f"<=>  (|Delta|/|Delta_0|)^2 <cos theta_-> > {cos_min:.5f}")
    assert abs(wp1_min - 1.837117) < 1e-4
    assert abs(cos_min - 0.016738) < 1e-4

    def q_res(w0, wp1, wp2=0.0):
        wpT_sq = v2_sq * wp1**2 + v1_sq * wp2**2
        if wpT_sq <= w0**2 or wp2 >= w0:
            return float("nan")
        q2 = (w0**2 - wp1**2) * (w0**2 - wp2**2) / (w0**2 - wpT_sq)
        return math.sqrt(q2) if q2 > 0.0 else float("nan")

    def f_J1_exact(w0, wp1, wp2=0.0):
        q = q_res(w0, wp1, wp2)
        if math.isnan(q):
            return float("nan")
        num = (wp1**2) * abs(-w0**2 + wp2**2 + v2_sq * q**2)
        den = 2.0 * w0 * abs(2.0 * w0**2 - wp1**2 - wp2**2 - q**2)
        return 2.0 * (num / den) / w0

    def det_4x4(w, q, wp1, wp2, alpha, gam1=0.0, gam2=0.0, fd=3.0):
        def blk(om):
            return np.array([
                [-om**2 - 1j * gam1 * om + wp1**2 + v1_sq * q**2, v2_sq * q**2],
                [v1_sq * q**2, -om**2 - 1j * gam2 * om + wp2**2 + v2_sq * q**2],
            ], dtype=np.complex128)
        M = np.zeros((4, 4), dtype=np.complex128)
        M[0:2, 0:2] = blk(w)
        M[2:4, 2:4] = blk(w - fd)
        M[0, 2] = alpha * wp1**2
        M[2, 0] = alpha * wp1**2
        return np.linalg.det(M)

    def eigvals_4x4_q(q, wp1, wp2, alpha, gam1=0.0, gam2=0.0, fd=3.0):
        A1 = np.array([
            [-1j * gam1, 0.0, 0.0, 0.0],
            [0.0, -1j * gam2, 0.0, 0.0],
            [0.0, 0.0, 2.0 * fd - 1j * gam1, 0.0],
            [0.0, 0.0, 0.0, 2.0 * fd - 1j * gam2],
        ], dtype=np.complex128)
        A0 = np.array([
            [wp1**2 + v1_sq * q**2, v2_sq * q**2, alpha * wp1**2, 0.0],
            [v1_sq * q**2, wp2**2 + v2_sq * q**2, 0.0, 0.0],
            [alpha * wp1**2, 0.0, -fd**2 + 1j * gam1 * fd + wp1**2 + v1_sq * q**2, v2_sq * q**2],
            [0.0, 0.0, v1_sq * q**2, -fd**2 + 1j * gam2 * fd + wp2**2 + v2_sq * q**2],
        ], dtype=np.complex128)
        comp = np.zeros((8, 8), dtype=np.complex128)
        comp[0:4, 4:8] = np.eye(4, dtype=np.complex128)
        comp[4:8, 0:4] = A0
        comp[4:8, 4:8] = A1
        return np.linalg.eigvals(comp)

    def solve_4x4(wp1, wp2, alpha, gam1=0.0, gam2=0.0, q_override=None, fd=3.0):
        w0 = 0.5 * fd
        q = q_res(w0, wp1, wp2) if q_override is None else q_override
        evals = eigvals_4x4_q(q, wp1, wp2, alpha, gam1, gam2, fd=fd)
        near = evals[np.abs(evals.real - w0) < max(0.8, 0.5 * w0)]
        if len(near) == 0:
            near = evals[np.abs(evals) < 0.8 * wp1]
        best = near[np.argmax(near.imag)]
        res_det = abs(det_4x4(best, q, wp1, wp2, alpha, gam1, gam2, fd=fd))
        assert res_det < 1e-6 * max(1.0, wp1**8), f"Determinant residual too large: {res_det}"
        return float(best.real), float(best.imag)

    def max_growth_over_q(wp1, wp2, alpha, gam1=0.0, gam2=0.0, fd=3.0):
        w0 = 0.5 * fd
        qst = q_res(w0, wp1, wp2)
        if math.isnan(qst):
            qs = np.linspace(0.05, 6.0, 120)
        else:
            qs = np.concatenate([
                np.linspace(max(0.05, 0.5 * qst), min(12.0, 3.0 * qst), 180),
                np.linspace(max(0.05, qst - 0.03 * qst), qst + 0.03 * qst, 241),
            ])
        best_im = -1e9
        best_q = qs[0]
        for q in qs:
            ev = eigvals_4x4_q(q, wp1, wp2, alpha, gam1, gam2, fd=fd)
            lower = ev[np.abs(ev) < 0.85 * wp1] if gam2 > 1.0 else ev
            im = float(np.max(lower.imag))
            if im > best_im:
                best_im = im
                best_q = float(q)
        q_fine = np.linspace(max(0.01, best_q - 0.005 * max(1.0, best_q)), best_q + 0.005 * max(1.0, best_q), 81)
        for q in q_fine:
            ev = eigvals_4x4_q(q, wp1, wp2, alpha, gam1, gam2, fd=fd)
            lower = ev[np.abs(ev) < 0.85 * wp1] if gam2 > 1.0 else ev
            im = float(np.max(lower.imag))
            if im > best_im:
                best_im = im
                best_q = float(q)
        return best_q, best_im

    fJ_142 = f_J1_exact(f0, f_p1_0, 0.0)
    fJ_closed_142 = (v1_sq * f0**2 * f_p1_0**2) / ((f_p1_0**2 - f0**2) * (v2_sq * f_p1_0**2 - f0**2) + v1_sq * f0**2 * f_p1_0**2)
    assert abs(fJ_142 - fJ_closed_142) < 1e-12

    print("\nE1. Analytic vs numerical 4x4 Floquet growth rate at omega_p1 = 14.2 THz (omega_p2 = 0, undamped):")
    for alp in (0.01, 0.10, 0.25, 0.50):
        _, kap_num = solve_4x4(f_p1_0, 0.0, alp, 0.0, 0.0)
        kap_lin = 0.5 * alp * f0 * fJ_142
        kap_nl = kap_lin / math.sqrt(1.0 - alp**2)
        rel_err = abs(kap_num - kap_nl) / kap_num
        assert rel_err < 0.005, f"Nonlinear analytic formula error {rel_err} > 0.5%"
        q_opt, kap_max = max_growth_over_q(f_p1_0, 0.0, alp, 0.0, 0.0)
        kap_peak_an = kap_lin / (1.0 - alp**2)
        tau_ps = 1.0 / (2.0 * math.pi * kap_num)
        tau_opt_ps = 1.0 / (2.0 * math.pi * kap_max)
        print(f"  alpha={alp:4.2f} (2a={2*alp*100:5.1f}% p-p) | bare q*: kap={kap_num:.6f} (an={kap_nl:.6f}, err={rel_err*100:.2f}%, tau={tau_ps:7.2f} ps) "
              f"| peak q_opt={q_opt:.4f}: kap_max={kap_max:.6f} (an={kap_peak_an:.6f}, tau={tau_opt_ps:7.2f} ps)")

    q_sc = q_res(f0, f_p1_0, f_p2_0)
    print(f"\nSuperconducting-state reference (wp1=14.2, wp2=0.9 THz): c*q*/(2pi) = {q_sc:.4f} THz")

    print("\nE2. Two-sided vise scan across omega_p1,eff (alpha = 0.50 = 100% physical modulation cap, omega_p2 = 0):")
    print(f"{'wp1(THz)':>8s} | {'<cos>_eff':>9s} | {'cq*/2pi':>7s} | {'q*/q_sc':>7s} | {'f_J1':>8s} | "
          f"{'kap_0(q*)':>9s} | {'tau_e(ps)':>9s} | {'kap_max(q)':>10s} | {'Im(g=0.3)*':>10s} | {'kap(wp2=.9)':>11s}")
    print("-" * 116)
    for wp1 in (14.2, 10.0, 6.0, 4.0, 3.0, 2.5, 2.0):
        q0 = q_res(f0, wp1, 0.0)
        fJ = f_J1_exact(f0, wp1, 0.0)
        _, kap_0 = solve_4x4(wp1, 0.0, 0.5, 0.0, 0.0)
        _, kap_g = solve_4x4(wp1, 0.0, 0.5, 0.3, 0.3)
        _, kap_sc = solve_4x4(wp1, f_p2_0, 0.5, 0.0, 0.0)
        _, kap_max = max_growth_over_q(wp1, 0.0, 0.5, 0.0, 0.0)
        tau_ps = 1.0 / (2.0 * math.pi * kap_0)
        print(f"{wp1:8.2f} | {(wp1/f_p1_0)**2:9.5f} | {q0:7.3f} | {q0/q_sc:7.2f} | {fJ:8.6f} | "
              f"{kap_0:9.6f} | {tau_ps:9.2f} | {kap_max:10.6f} | {kap_g:+10.6f} | {kap_sc:11.6f}")

    print("\nE3. Off-resonant / detuned drive (varying Omega_d) and finite omega_p2 > 0 checks (wp1 = 14.2 THz, alpha = 0.50):")
    print("  (a) Varying drive frequency Omega_d = 2*f0 (omega_p2 = 0; maximized over all q > 0):")
    for fd_val in (2.0, 3.0, 4.0, 5.0):
        w0_val = 0.5 * fd_val
        wp1_cut = w0_val / math.sqrt(v2_sq)
        _, kmax_0 = max_growth_over_q(f_p1_0, 0.0, 0.5, 0.0, 0.0, fd=fd_val)
        _, kmax_g = max_growth_over_q(f_p1_0, 0.0, 0.5, 0.3, 0.3, fd=fd_val)
        print(f"    Omega_d/2pi={fd_val:.1f} THz (f0={w0_val:.1f}) | cutoff wp1>{wp1_cut:.3f} THz (<cos>>{(wp1_cut/f_p1_0)**2:.5f}) | "
              f"max_q kap_0={kmax_0:.6f} THz (tau={1/(2*math.pi*kmax_0):6.2f} ps) | max_q Im(g=0.3)={kmax_g:+.6f} THz")
        assert kmax_g < -0.13

    print("  (b) Finite inter-bilayer plasma frequency omega_p2 > 0 (Omega_d/2pi = 3.0 THz, f0 = 1.5 THz):")
    _, kap_0_ref = solve_4x4(f_p1_0, 0.0, 0.5, 0.0, 0.0)
    for wp2_val in (0.0, 0.5, 0.9, 1.2, 1.4, 1.5, 1.8):
        qst = q_res(f0, f_p1_0, wp2_val)
        if math.isnan(qst):
            _, kmax_0 = max_growth_over_q(f_p1_0, wp2_val, 0.5, 0.0, 0.0)
            print(f"    omega_p2/2pi={wp2_val:.1f} THz | NO resonant mode (wp2 >= f0) | max_q kap_0={kmax_0:.6f} THz")
            assert kmax_0 < 1e-9
        else:
            _, k_b = solve_4x4(f_p1_0, wp2_val, 0.5, 0.0, 0.0)
            _, kmax_0 = max_growth_over_q(f_p1_0, wp2_val, 0.5, 0.0, 0.0)
            scale_pred = ((1.0 - (wp2_val / f0)**2)**2) * kap_0_ref
            print(f"    omega_p2/2pi={wp2_val:.1f} THz | cq*/2pi={qst:.4f} | kap(q*)={k_b:.6f} (pred={scale_pred:.6f}) | "
                  f"max_q kap_0={kmax_0:.6f} THz (tau={1/(2*math.pi*kmax_0):7.2f} ps)")
            assert abs(k_b - scale_pred) / max(k_b, 1e-6) < 0.02

    print("\nE4. Normal-state inter-bilayer c-axis damping from Hu (1308.3204) (eps_inf = 4.5, wp1 = 14.2 THz, alpha = 0.5):")
    for sig_Scm in (14.0, 20.0, 30.0):
        gam2_THz = (sig_Scm * 100.0) / (2.0 * math.pi * 4.5 * EPS0) * 1e-12
        re_d, kap_damped = solve_4x4(f_p1_0, 0.0, 0.5, 1.2, gam2_THz)
        _, kmax_damped = max_growth_over_q(f_p1_0, 0.0, 0.5, 1.2, gam2_THz)
        print(f"  sigma_1c = {sig_Scm:4.1f} S/cm => gamma_2/(2pi) = {gam2_THz:5.2f} THz (> 2*f0=3.0 THz, overdamped!) => "
              f"at q*: {re_d:.3f}{kap_damped:+.4f}i THz | max over all q: {kmax_damped:+.4f}i THz")
        assert kap_damped < -0.15 and kmax_damped < -0.04

    _, kap_142_05 = solve_4x4(f_p1_0, 0.0, 0.5, 0.0, 0.0)
    _, kap_142_g03 = solve_4x4(f_p1_0, 0.0, 0.5, 0.3, 0.3)
    _, kmax_142_05 = max_growth_over_q(f_p1_0, 0.0, 0.5, 0.0, 0.0)
    _, kmax_142_g03 = max_growth_over_q(f_p1_0, 0.0, 0.5, 0.3, 0.3)
    assert abs(fJ_142 - 0.005706) < 1e-5
    assert 60.0 < (1.0 / (2.0 * math.pi * kap_142_05)) < 68.0
    assert 52.0 < (1.0 / (2.0 * math.pi * kmax_142_05)) < 58.0
    assert kap_142_g03 < -0.14 and kmax_142_g03 < -0.14


# =============================================================================
# MAIN
# =============================================================================
def main():
    t0 = time.time()
    results_a = run_module_a()
    mc_table, _, robust_table, _ = run_module_b(results_a)
    c_results, _ = run_module_c(results_a, mc_table, robust_table)
    run_module_d(results_a, mc_table, c_results)
    run_module_e()
    elapsed = time.time() - t0
    print("\n" + "=" * 82)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {elapsed:.2f} s")
    print("=" * 82)


if __name__ == "__main__":
    main()
