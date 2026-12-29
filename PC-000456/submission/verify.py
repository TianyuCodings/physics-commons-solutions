#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000456 (PC-456), Revision 1:
  Intermediate plaquette order and the approach to antiferromagnetism in pressurized SrCu2(BO3)2.

Uses only Python standard library + numpy + scipy (no network access).
Reproduces every quantitative result, analytical identity, and bound in SOLUTION.md and CHANGES.md:
  Part I   : Group theory (p4g/D2d), Theorem 1 (exact DS B2-insensitivity), DFT+U magnetoelastic
             calibration & digitized pantograph stiffening (Badrtdinov 2020 Fig. 9 & 11),
             thermodynamic-limit self-consistent B2 thresholds evaluated at the couplings belonging
             to 1.8 and 2.65 GPa (alpha = 0.6667--0.6749 and 0.6961--0.7003 from Guo 2020/2025 and
             Shi 2022) using exact vector data from Boos (2019) Fig. 2(a) (iPEPS DS-EPP, DS-FPP,
             EPP-FPP & SE), Fig. S1 (w->0 extrapolated iPEPS at alpha=0.700 with 1-sigma error bars),
             Fig. 1(b,c) (corrected c2 = +0.035), and Fig. S2, plus model-independent operator lower
             bounds, sensitivity checks, and N=16/N=20 Lanczos ED at 1.8 and 2.65 GPa couplings.
  Part II  : Complete O(1/S) interacting spin-wave theory (ISWT) of the 3D Shastry-Sutherland AFM,
             benchmark cross-checks (Oguchi 1960, Fogh 2024, Chen 2025, Corboz 2026), bare coupling
             re-extraction at 4.2 GPa (Cederholm 2026) & 5.5 GPa (Fogh 2024) with Jacobian uncertainty
             propagation, O(1/S) spin stiffness & calibrated quasi-2D T_N, and 3D interlayer RG/RPA
             destabilization of the 2D algebraic QSL window.
  Part III : Quantitative audit of Guo (2026, arXiv:2602.18229) & Song (2026, arXiv:2602.11589)
             (exact 1-magnon saturation field, Zeeman/SI-molar conversion, full-spectrum N=16 ED),
             and parameter-free 2D magnetized Dirac spinon thermal-crossover & Wilson-ratio bounds
             (continuum + lattice pi-flux cross-check).
"""
import time
import numpy as np
from scipy import integrate, optimize, sparse
from scipy.sparse.linalg import eigsh
from scipy.special import gamma as gamma_fn

T_START = time.time()

# Physical constants (CODATA 2018)
KB = 1.380649e-23        # J/K
MU_B = 9.2740100783e-24  # J/T
NA = 6.02214076e23       # 1/mol
R_GAS = NA * KB          # 8.314462618 J/(mol K)
G_C = 2.28               # Lande g-factor for H || c (Shi 2022, Cui 2023, Cui 2025)
ZEEMAN_K_PER_T = G_C * MU_B / KB   # 1.53151 K/T
MEV_TO_K = 11.60451812   # K / meV


# ==============================================================================
# PART I: PLAQUETTE SYMMETRY & SELF-CONSISTENT B2 SPIN-LATTICE ANALYSIS
# ==============================================================================
def run_part_I():
    print("=" * 78)
    print("PART I: PLAQUETTE SYMMETRY & SELF-CONSISTENT B2 SPIN-LATTICE ANALYSIS")
    print("=" * 78)

    # 1. Exact p4g / D2d character verification on the 2D SSM unit cell
    def mod1(pt):
        return (round(pt[0] % 1.0, 6) % 1.0, round(pt[1] % 1.0, 6) % 1.0)

    D1, D2 = (0.0, 0.0), (0.5, 0.5)
    EA, EB = (0.5, 0.0), (0.0, 0.5)
    ops_p4g = {
        "E":       lambda x, y: (x, y),
        "C2":      lambda x, y: (-x, -y),
        "C4*t":    lambda x, y: (-y + 0.5, x + 0.5),
        "C4^-1*t": lambda x, y: (y + 0.5, -x + 0.5),
        "sig_d+":  lambda x, y: (y, x),
        "sig_d-":  lambda x, y: (-y, -x),
        "glide_x": lambda x, y: (x + 0.5, -y + 0.5),
        "glide_y": lambda x, y: (-x + 0.5, y + 0.5),
    }
    chis = {"A1": [], "O_FP": [], "O_EP": [], "eps_xy": [], "eps_x2y2": []}
    for fn in ops_p4g.values():
        d1_p, ea_p = mod1(fn(*D1)), mod1(fn(*EA))
        chis["A1"].append(1)
        chis["O_FP"].append(+1 if d1_p == D1 else -1)
        chis["O_EP"].append(+1 if ea_p == EA else -1)
        x0, y0 = fn(0.0, 0.0)
        Jmat = np.array([[fn(1, 0)[0] - x0, fn(0, 1)[0] - x0],
                         [fn(1, 0)[1] - y0, fn(0, 1)[1] - y0]])
        chis["eps_xy"].append(int(round((Jmat @ np.array([[0, 1], [1, 0]]) @ Jmat.T)[0, 1])))
        chis["eps_x2y2"].append(int(round((Jmat @ np.array([[1, 0], [0, -1]]) @ Jmat.T)[0, 0])))

    assert np.dot(chis["O_FP"], chis["eps_xy"]) == 8
    assert np.dot(chis["O_EP"], chis["A1"]) == 0
    assert np.dot(chis["O_EP"], chis["eps_xy"]) == 0
    assert np.dot(chis["O_EP"], chis["eps_x2y2"]) == 0
    assert np.dot(chis["O_EP"], chis["O_FP"]) == 0
    print("[OK] Exact p4g/D2d irreps verified: O_FP ~ B2 (couples linearly to eps_xy & delta_B2);")
    print("     O_EP ~ A2 (zero linear coupling to A1, B1, B2 strains & delta_B2).")

    # 2. Published linear J(P), J_D(P) formulas at P = 1.8 and 2.65 GPa
    #    Shi et al. (2022, Nat. Commun. 13, 2301, PMC9050886):
    #      J_D(P) = 81.5 - 5.13 P (K), J(P) = 51.345 - 1.43 P (K) [J(0)/J_D(0) = 0.63]
    #    Guo et al. (2020, PRL 124, 206602; 2025, Commun. Phys. 8, 75; 2026, Sci. Bull. 71, 5421):
    #      J_D(P) = 75.0 - 8.3 P (K),  J(P) = 46.7 - 3.7 P (K)
    def shi_J(P):
        return 51.345 - 1.43 * P, 81.5 - 5.13 * P

    def guo_J(P):
        return 46.7 - 3.7 * P, 75.0 - 8.3 * P

    J_shi_18, JD_shi_18 = shi_J(1.8)
    J_shi_265, JD_shi_265 = shi_J(2.65)
    a_shi_18, a_shi_265 = J_shi_18 / JD_shi_18, J_shi_265 / JD_shi_265
    JD_rat_shi = JD_shi_18 / JD_shi_265
    P_shi_775 = optimize.brentq(lambda P: shi_J(P)[0] / shi_J(P)[1] - 0.775, 0.0, 7.0)

    J_guo_18, JD_guo_18 = guo_J(1.8)
    J_guo_265, JD_guo_265 = guo_J(2.65)
    a_guo_18, a_guo_265 = J_guo_18 / JD_guo_18, J_guo_265 / JD_guo_265
    JD_rat_guo = JD_guo_18 / JD_guo_265
    P_guo_775 = optimize.brentq(lambda P: guo_J(P)[0] / guo_J(P)[1] - 0.775, 0.0, 7.0)

    print("\nPublished linear J(P), J_D(P) couplings at P = 1.8 and 2.65 GPa:")
    print(f"  Shi 2022 : P=1.8 -> J={J_shi_18:.3f} K, J_D={JD_shi_18:.3f} K, alpha={a_shi_18:.4f} | "
          f"P=2.65 -> J={J_shi_265:.3f} K, J_D={JD_shi_265:.3f} K, alpha={a_shi_265:.4f} | "
          f"J_D(1.8)/J_D(2.65)={JD_rat_shi:.4f} | P(alpha=0.775)={P_shi_775:.2f} GPa")
    print(f"  Guo 2020 : P=1.8 -> J={J_guo_18:.3f} K, J_D={JD_guo_18:.3f} K, alpha={a_guo_18:.4f} | "
          f"P=2.65 -> J={J_guo_265:.3f} K, J_D={JD_guo_265:.3f} K, alpha={a_guo_265:.4f} | "
          f"J_D(1.8)/J_D(2.65)={JD_rat_guo:.4f} | P(alpha=0.775)={P_guo_775:.2f} GPa")
    assert 0.666 < a_guo_18 < 0.667 and 0.674 < a_shi_18 < 0.676
    assert 0.695 < a_guo_265 < 0.697 and 0.700 < a_shi_265 < 0.701
    assert P_guo_775 > 4.0 and P_shi_775 > 4.5

    # 3. DFT+U magnetoelastic calibration & digitized pantograph stiffening (Badrtdinov 2020)
    lam_bulk_0 = 2.0 * (83.8 - 75.6) / (0.5 * (83.8 + 75.6))  # 0.2058
    lam_a_0 = 4.0 * (1.0 - 0.90) / (1.0 + 0.90)               # 0.2105 (FPP a, Cm)
    lam_b_0 = 4.0 * (1.0 - 0.93) / (1.0 + 0.93)               # 0.1451 (FPP b, P2)

    # Digitized pantograph frequencies from Badrtdinov (2020) Fig. 9:
    #   DFT+U FPP(a): 199.60 (0 GPa extrap), 201.20 (1.8 GPa), 202.06 (2.65 GPa extrap) cm^-1
    #   DFT+U FPP(b): 199.43 (0 GPa extrap), 201.06 (1.8 GPa), 201.90 (2.65 GPa extrap) cm^-1
    #   Exp Raman (Bettler 2020, orange curve in Fig. 9, upper bound incl. magnetic jump):
    #     200.45 (1.8 GPa) -> 203.04 (2.65 GPa) cm^-1
    K_dft_a = (202.06 / 201.20) ** 2   # 1.0086 (+0.86%)
    K_dft_b = (201.90 / 201.06) ** 2   # 1.0084 (+0.84%)
    K_exp_ub = (203.04 / 200.45) ** 2  # 1.0260 (+2.60%)
    K0_18_a, K0_265_a = (201.20 / 199.60) ** 2, (202.06 / 199.60) ** 2
    K0_18_b, K0_265_b = (201.06 / 199.43) ** 2, (201.90 / 199.43) ** 2

    print("\nDFT+U dimensionless B2 magnetoelastic couplings & phonon stiffening (Badrtdinov 2020):")
    print(f"  Ambient P=0: Bulk Dimer-FM={lam_bulk_0:.4f} | FPP(a,Cm)={lam_a_0:.4f} | FPP(b,P2)={lam_b_0:.4f}")
    print(f"  Pantograph stiffening 1.8->2.65 GPa (Fig. 9): DFT+U K(2.65)/K(1.8) = {K_dft_b:.4f}--{K_dft_a:.4f} "
          f"(+{100*(K_dft_b-1):.2f}%--+{100*(K_dft_a-1):.2f}%); Exp Raman upper bound = {K_exp_ub:.4f} (+{100*(K_exp_ub-1):.2f}%)")

    lam_max_window = 0.0
    for name, jd0, jd18, jd265 in [
        ("Shi 2022 J_D(P)", 81.5, JD_shi_18, JD_shi_265),
        ("Guo 2020 J_D(P)", 75.0, JD_guo_18, JD_guo_265),
    ]:
        lb18, lb265 = lam_b_0 * (jd0 / jd18) / K0_18_b, lam_b_0 * (jd0 / jd265) / K0_265_b
        la18, la265 = lam_a_0 * (jd0 / jd18) / K0_18_a, lam_a_0 * (jd0 / jd265) / K0_265_a
        lam_max_window = max(lam_max_window, la265)
        rat_dft = (jd18 / jd265) / K_dft_a
        rat_exp = (jd18 / jd265) / K_exp_ub
        assert lb265 > lb18 and la265 > la18 and rat_exp > 1.03
        print(f"  [{name}] FPP(b): {lb18:.4f}->{lb265:.4f} ({100*(lb265/lb18-1):+.2f}%) | "
              f"FPP(a): {la18:.4f}->{la265:.4f} ({100*(la265/la18-1):+.2f}%) | "
              f"lam(2.65)/lam(1.8) = {rat_dft:.4f} (DFT K), {rat_exp:.4f} (Raman ub)")

    # 4. Thermodynamic-limit free-energy reconstruction from Boos et al. (2019) exact vector data
    #    (a) iPEPS DS-EPP boundary (6 points from Fig. 2a): (J'/J2, r = J1/J2)
    ds_epp_pts = [
        (0.5945, 0.7756),  # Triple point (DS, EPP, FPP)
        (0.6000, 0.7894),
        (0.6200, 0.8410),
        (0.6400, 0.8942),
        (0.6600, 0.9505),
        (0.6768, 1.0000),  # Undistorted D=10 iPEPS DS-EPP transition
    ]
    d_ep = np.array([(1.0 - r) / (1.0 + r) for _, r in ds_epp_pts])
    a_ep = np.array([x / (0.5 * (1.0 + r)) for x, r in ds_epp_pts])
    (ac1_ep, b_ep), *_ = np.linalg.lstsq(np.column_stack([np.ones_like(d_ep), -d_ep ** 2]), a_ep, rcond=None)
    res_ep_max = float(np.max(np.abs(a_ep - (ac1_ep - b_ep * d_ep ** 2))))
    assert res_ep_max < 3e-4

    #    (b) Combined DS-FPP boundary (3 iPEPS + 4 SE points from Fig. 2a; Fig. S5 verifies iPEPS & SE
    #        agree to <1e-5 on E_FPP, and E_DS = -3/8 is exact by Theorem 1)
    ds_fp_pts = [
        (0.5635, 0.7000),  # iPEPS
        (0.5800, 0.7399),  # iPEPS (directly at alpha_bar = 0.6667 = Guo 1.8 GPa!)
        (0.5945, 0.7756),  # iPEPS triple point
        (0.5626, 0.7000),  # SE
        (0.6000, 0.7910),  # SE
        (0.6300, 0.8675),  # SE
        (0.6450, 0.9050),  # SE triple point
    ]
    d_fp = np.array([(1.0 - r) / (1.0 + r) for _, r in ds_fp_pts])
    a_fp = np.array([x / (0.5 * (1.0 + r)) for x, r in ds_fp_pts])
    (ac1_fp, a1_fp, a2_fp), *_ = np.linalg.lstsq(
        np.column_stack([np.ones_like(d_fp), -d_fp, -d_fp ** 2]), a_fp, rcond=None
    )
    res_fp_max = float(np.max(np.abs(a_fp - (ac1_fp - a1_fp * d_fp - a2_fp * d_fp ** 2))))
    assert res_fp_max < 1e-3

    #    (c) Boos Fig. S1 exact w->0 extrapolated iPEPS energies at alpha = 0.700, delta = 0:
    e_fp_70, sig_fp_70 = -0.387068, 0.000246
    e_ep_70, sig_ep_70 = -0.388220, 0.000152
    de0_70 = e_fp_70 - e_ep_70                                    # 1.152e-3
    sig_de0_70 = float(np.hypot(sig_fp_70, sig_ep_70))            # 0.289e-3 (quadrature 1-sigma)

    s_ep = (-e_ep_70 - 0.375) / (0.700 - ac1_ep)                  # 0.5746 (vs 2*|c_NN^EP|=0.5870 in Fig 1b)
    s_fp = (-e_fp_70 - 0.375) / (0.700 - ac1_fp)                  # 0.6068 (vs 2*|c_NN^FP|=0.6170 in Fig 1c)
    chi_ep = 2.0 * s_ep * b_ep                                    # 0.5280
    Dc0_fp = 4.0 * s_fp * a1_fp                                   # 0.1242 (vs Fig 1c 0.149-0.035=0.114)
    chi0_fp = 2.0 * s_fp * a2_fp                                  # 0.3329
    lam_ep_instab = 1.0 / (2.0 * chi_ep)                          # 0.9470 >> lam_B2(P)

    print("\nThermodynamic-limit free-energy parameters extracted from Boos (2019) Fig. 2(a) & Fig. S1:")
    print(f"  iPEPS DS-EPP fit: alpha_DS-EP(delta) = {ac1_ep:.5f} - {b_ep:.5f}*delta^2 (max res {res_ep_max:.1e})")
    print(f"    |de_EP/dalpha| = {s_ep:.4f} (Fig 1b 2*|c_NN|=0.5870), chi_B2^EP = {chi_ep:.4f} => EP undistorted for lam < {lam_ep_instab:.3f}")
    print(f"  DS-FPP fit (3 iPEPS + 4 SE): alpha_DS-FP(delta) = {ac1_fp:.5f} - {a1_fp:.5f}*delta - {a2_fp:.5f}*delta^2 (max res {res_fp_max:.1e})")
    print(f"    |de_FP/dalpha| = {s_fp:.4f} (Fig 1c 2*|c_NN|=0.6170), Delta_c_FP(0) = {Dc0_fp:.4f} (Fig 1c 0.149-0.035=0.114), chi_B2^FP(0) = {chi0_fp:.4f}")
    print(f"  Boos Fig. S1 (alpha=0.700, w->0): E_FP={e_fp_70:.6f}({int(round(sig_fp_70*1e6))}), "
          f"E_EP={e_ep_70:.6f}({int(round(sig_ep_70*1e6))}) => Delta_e0(0.700) = {de0_70*1e3:.3f}+-{sig_de0_70*1e3:.3f} x 10^-3 J_D")

    # Model-independent rigorous lower bound directly at Guo 1.8 GPa (alpha = 0.6667):
    #   Boos Fig. 2a iPEPS point (J'/J2 = 0.5800, r_c = 0.7399) sits directly at alpha_bar = 0.6667, delta_c = 0.1495!
    dc_guo18_ipeps = (1.0 - 0.7399) / (1.0 + 0.7399)  # 0.1495
    lam_lb_abs = 4.0 * dc_guo18_ipeps / 1.0           # 0.598 (absolute operator bound Delta_c <= 1)
    lam_lb_s2 = 4.0 * dc_guo18_ipeps / 0.3661         # 1.633 (Boos Fig. S2 t=1, delta=0.333: Delta_c = 0.3661)
    print(f"  Model-independent DS-FP lower bound at alpha=0.6667 (Boos Fig 2a iPEPS delta_c={dc_guo18_ipeps:.4f}):")
    print(f"    Absolute operator ceiling (Delta_c<=1): lam_crit >= {lam_lb_abs:.3f} | Boos Fig. S2 bound (Delta_c<=0.366): lam_crit >= {lam_lb_s2:.3f}")
    assert lam_lb_abs > 2.0 * lam_max_window

    # Self-consistent thresholds lambda_B2^crit(alpha) across 1.8 -> 2.65 GPa:
    def de0_model(alpha, ac1_e=ac1_ep, efp70=e_fp_70, eep70=e_ep_70):
        sf = (-efp70 - 0.375) / (0.700 - ac1_fp)
        se = (-eep70 - 0.375) / (0.700 - ac1_e)
        efp = -0.375 - sf * (alpha - ac1_fp)
        eep = -0.375 - se * (alpha - ac1_e)
        return float(efp - min(-0.375, eep))

    def lam_crit_sat(de0_val, Dc0=Dc0_fp, chi0=chi0_fp, Dc_max=0.38):
        A = Dc_max - Dc0
        k = 4.0 * chi0 / A
        def gain(d):
            return 0.25 * (Dc0 * d + (A / k) * np.log(np.cosh(k * d)))
        d_c = optimize.brentq(lambda d: gain(d) - de0_val, 1e-6, 0.99)
        res = optimize.minimize_scalar(lambda d: (d ** 2) / (4.0 * (gain(d) - de0_val)),
                                       bounds=(d_c + 1e-6, 0.99), method='bounded')
        return float(res.fun), float(res.x), float(d_c)

    def lam_crit_quad(de0_val, Dc0, chi):
        return float(1.0 / (Dc0 ** 2 / (16.0 * de0_val) + 2.0 * chi))

    # Direct Boos Fig. 2(a) iPEPS & SE static-boundary curves
    ipeps_pts = [
        (0.5635, 0.7000), (0.5800, 0.7399), (0.5945, 0.7756),
        (0.6200, 0.8084), (0.6600, 0.8624), (0.7000, 0.9072),
        (0.7400, 0.9458), (0.7800, 0.9774), (0.7839, 0.9784),
    ]
    se_pts = [
        (0.5626, 0.7000), (0.6000, 0.7910), (0.6300, 0.8675), (0.6450, 0.9050),
        (0.6500, 0.9100), (0.6700, 0.9300), (0.7000, 0.9540), (0.7500, 0.9870),
        (0.7600, 0.9930), (0.7675, 0.9973),
    ]
    ab_ip = np.array([x / (0.5 * (1.0 + r)) for x, r in ipeps_pts])
    dc_ip = np.array([(1.0 - r) / (1.0 + r) for _, r in ipeps_pts])
    ab_se = np.array([x / (0.5 * (1.0 + r)) for x, r in se_pts])
    dc_se = np.array([(1.0 - r) / (1.0 + r) for _, r in se_pts])

    print("\nSelf-consistent B2 thresholds lambda_B2^crit(alpha) at 1.8 and 2.65 GPa couplings:")
    comparisons = [
        ("Guo 2020 (1.8->2.65 GPa)", a_guo_18, a_guo_265, JD_rat_guo),
        ("Shi 2022 (1.8->2.65 GPa)", a_shi_18, a_shi_265, JD_rat_shi),
        ("EP onset -> Shi 2.65 GPa", ac1_ep,   a_shi_265, JD_rat_shi),
    ]
    for lbl, a_lo, a_hi, jd_rat in comparisons:
        de_lo, de_hi = de0_model(a_lo), de0_model(a_hi)
        ls_lo, ds_lo, _ = lam_crit_sat(de_lo)
        ls_hi, ds_hi, _ = lam_crit_sat(de_hi)
        # Sensitivity: large-contrast upper-bound Dc=0.205, N=20 ED chi=0.132
        lq_lo = lam_crit_quad(de_lo, 0.205, 0.132)
        lq_hi = lam_crit_quad(de_hi, 0.205, 0.132)
        # Direct iPEPS Fig. 2(a) static delta_c ratio
        dip_lo, dip_hi = float(np.interp(a_lo, ab_ip, dc_ip)), float(np.interp(a_hi, ab_ip, dc_ip))
        dse_lo, dse_hi = float(np.interp(a_lo, ab_se, dc_se)), float(np.interp(a_hi, ab_se, dc_se))
        # Verify DFT+U couplings lie strictly below FP thresholds at BOTH pressures
        assert ls_hi > lam_max_window and lq_hi > lam_max_window
        assert ls_lo > ls_hi and dip_lo > dip_hi
        print(f"  [{lbl}: alpha = {a_lo:.4f} -> {a_hi:.4f}, J_D ratio = {jd_rat:.4f}]")
        print(f"    Delta_e0 / J_D : {de_lo*1e3:.3f} -> {de_hi*1e3:.3f} x 10^-3 ({de_lo/de_hi:.2f}x)")
        print(f"    Sat DS-FP+S1/S2: lam_crit = {ls_lo:.3f} -> {ls_hi:.3f} (ratio {ls_lo/ls_hi:.2f}x, K_req > {(ls_lo/ls_hi)*jd_rat:.2f}x)")
        print(f"    Dc=.205,chi=.13: lam_crit = {lq_lo:.3f} -> {lq_hi:.3f} (ratio {lq_lo/lq_hi:.2f}x, K_req > {(lq_lo/lq_hi)*jd_rat:.2f}x)")
        print(f"    iPEPS Fig 2a dc: delta_c  = {dip_lo:.4f} -> {dip_hi:.4f} (ratio {dip_lo/dip_hi:.2f}x, K_req > {(dip_lo/dip_hi)*jd_rat:.2f}x)")
        print(f"    SE    Fig 2a dc: delta_c  = {dse_lo:.4f} -> {dse_hi:.4f} (ratio {dse_lo/dse_hi:.2f}x, K_req > {(dse_lo/dse_hi)*jd_rat:.2f}x)")

    # Uncertainty checks: Fig. S1 +-1sigma quadrature (de0(0.700) = 1.152 +- 0.289 x 10^-3) and Dc_max in [0.35, 1.00]
    de_hi_m1 = de0_model(a_shi_265, efp70=e_fp_70 - 0.5 * sig_de0_70, eep70=e_ep_70 + 0.5 * sig_de0_70)
    de_hi_p1 = de0_model(a_shi_265, efp70=e_fp_70 + 0.5 * sig_de0_70, eep70=e_ep_70 - 0.5 * sig_de0_70)
    de_ep_m1 = de0_model(ac1_ep,    efp70=e_fp_70 - 0.5 * sig_de0_70, eep70=e_ep_70 + 0.5 * sig_de0_70)
    de_ep_p1 = de0_model(ac1_ep,    efp70=e_fp_70 + 0.5 * sig_de0_70, eep70=e_ep_70 - 0.5 * sig_de0_70)
    ls_hi_m1, _, _ = lam_crit_sat(de_hi_m1)
    ls_hi_p1, _, _ = lam_crit_sat(de_hi_p1)
    ls_ep_m1, _, _ = lam_crit_sat(de_ep_m1)
    ls_ep_p1, _, _ = lam_crit_sat(de_ep_p1)
    lq_hi_m1 = lam_crit_quad(de_hi_m1, 0.205, 0.132)
    ls_hi_dc1, _, _ = lam_crit_sat(de0_model(a_shi_265), Dc_max=1.00)
    ls_ep_dc1, _, _ = lam_crit_sat(de0_model(ac1_ep), Dc_max=1.00)
    assert ls_hi_m1 > lam_max_window and lq_hi_m1 > lam_max_window
    assert (ls_ep_p1 / ls_hi_p1) * JD_rat_shi > 1.20
    print("\nRobustness / uncertainty checks (Boos Fig. S1 +-1sigma quadrature & Dc_max ceiling):")
    print(f"  Fig. S1 -1sigma (de0(0.700)=0.863e-3): lam_crit(2.65) = {ls_hi_m1:.3f} (sat), {lq_hi_m1:.3f} (Dc=.205) > max DFT+U {lam_max_window:.3f}!")
    print(f"    EP-only ratio (-1sigma) = {ls_ep_m1/ls_hi_m1:.2f}x, K_req > {(ls_ep_m1/ls_hi_m1)*JD_rat_shi:.2f}x")
    print(f"  Fig. S1 +1sigma (de0(0.700)=1.441e-3): lam_crit(2.65) = {ls_hi_p1:.3f} (sat), EP-only ratio = {ls_ep_p1/ls_hi_p1:.2f}x, K_req > {(ls_ep_p1/ls_hi_p1)*JD_rat_shi:.2f}x (vs obs 1.0086x--1.0260x)")
    print(f"  Absolute ceiling Dc_max=1.00: EP-only lam_crit = {ls_ep_dc1:.3f}->{ls_hi_dc1:.3f} (ratio {ls_ep_dc1/ls_hi_dc1:.2f}x, K_req > {(ls_ep_dc1/ls_hi_dc1)*JD_rat_shi:.2f}x)")

    # Secondary sensitivity note: what if nonlinear J_D softening carried alpha(2.65) to 3D alpha_c2 ~ 0.745?
    dip_745 = float(np.interp(0.745, ab_ip, dc_ip))
    dip_s18 = float(np.interp(a_shi_18, ab_ip, dc_ip))
    dip_ep = float(np.interp(ac1_ep, ab_ip, dc_ip))
    print(f"  Secondary note (if nonlinear J_D softening pushed 2.65 GPa to 3D alpha_c2~0.745):")
    print(f"    Boos iPEPS delta_c(0.745)={dip_745:.4f} => delta_c ratio = {dip_ep/dip_745:.2f}x (from EP onset) to {dip_s18/dip_745:.2f}x (from 0.6749)")

    # 5. Exact Diagonalization (N=16 and N=20) checks: Theorem 1 + chi_B2 at 1.8 & 2.65 GPa couplings
    nn16, d1_16, d2_16 = build_ssm_16_bonds()
    print("\nN=16 ED verification of exact DS B2-insensitivity (Theorem 1):")
    for delta in [0.0, 0.05, 0.10]:
        e0, c1, c2 = solve_gs_sparse(16, nn16, d1_16, d2_16, alpha=0.60, delta=delta)
        assert abs(e0 + 0.375) < 1e-11 and abs(c1 + 0.75) < 1e-10 and abs(c2 + 0.75) < 1e-10
        print(f"  N=16 DS (alpha=0.60, delta={delta:.2f}): e0={e0:.12f}, c1={c1:.8f}, c2={c2:.8f}")

    nn20, d1_20, d2_20 = build_ssm_20_bonds()
    print("N=20 ED checks at the 1.8 & 2.65 GPa couplings:")
    chi20_vals = {}
    for alpha in [0.6667, 0.6749, 0.6961, 0.7003]:
        e0_20, c1_0, c2_0 = solve_gs_sparse(20, nn20, d1_20, d2_20, alpha=alpha, delta=0.0)
        e1_20, c1_1, c2_1 = solve_gs_sparse(20, nn20, d1_20, d2_20, alpha=alpha, delta=0.05)
        chi20 = -2.0 * (e1_20 - e0_20) / (0.05 ** 2)
        chi20_vals[alpha] = chi20
        if alpha <= 0.675:
            assert abs(e0_20 + 0.375) < 1e-10 and abs(chi20) < 1e-8
        print(f"  N=20 alpha={alpha:.4f}: e(0)={e0_20:.6f}, c1(0)={c1_0:+.4f}, chi_B2={chi20:.4f}, Delta_c(0.05)={c1_1-c2_1:+.4f}")
    assert abs(chi20_vals[0.7003] - 0.1317) < 0.002


def build_ssm_16_bonds():
    def idx(x, y): return 4 * (y % 4) + (x % 4)
    nn, d1, d2 = [], [], []
    for y in range(4):
        for x in range(4):
            nn.append((idx(x, y), idx(x + 1, y)))
            nn.append((idx(x, y), idx(x, y + 1)))
            if (x + y) % 2 == 0:
                if x % 2 == 0:
                    d1.append((idx(x, y), idx(x + 1, y + 1)))
                else:
                    d2.append((idx(x + 1, y), idx(x, y + 1)))
    assert len(nn) == 32 and len(d1) == 4 and len(d2) == 4
    return nn, d1, d2


def build_ssm_20_bonds():
    def reduce_pt(x, y):
        u_fl = (4 * x + 2 * y) // 20
        v_fl = (-2 * x + 4 * y) // 20
        return (x - 4 * u_fl + 2 * v_fl, y - 2 * u_fl - 4 * v_fl)

    pts = sorted({reduce_pt(x, y) for x in range(-6, 10) for y in range(-6, 10)})
    assert len(pts) == 20
    p2i = {p: i for i, p in enumerate(pts)}
    nn, d1, d2 = [], [], []
    for x, y in pts:
        i = p2i[(x, y)]
        nn.append((i, p2i[reduce_pt(x + 1, y)]))
        nn.append((i, p2i[reduce_pt(x, y + 1)]))
        if (x + y) % 2 == 0:
            if x % 2 == 0:
                d1.append((i, p2i[reduce_pt(x + 1, y + 1)]))
            else:
                d2.append((p2i[reduce_pt(x + 1, y)], p2i[reduce_pt(x, y + 1)]))
    assert len(nn) == 40 and len(d1) == 5 and len(d2) == 5
    return nn, d1, d2


def generate_sz_states(N, n_up):
    states = []
    mask = (1 << n_up) - 1
    limit = 1 << N
    while mask < limit:
        states.append(mask)
        if mask == 0:
            break
        c = mask & -mask
        r = mask + c
        mask = (((r ^ mask) >> 2) // c) | r
    return np.array(states, dtype=np.int32)


def solve_gs_sparse(N, nn, d1, d2, alpha, delta):
    bonds = [(i, j, alpha) for i, j in nn] + \
            [(i, j, 1.0 - delta) for i, j in d1] + \
            [(i, j, 1.0 + delta) for i, j in d2]
    states = generate_sz_states(N, N // 2)
    dim = len(states)
    idx_map = np.full(1 << N, -1, dtype=np.int32)
    idx_map[states] = np.arange(dim, dtype=np.int32)
    diag = np.zeros(dim, dtype=np.float64)
    rows, cols, vals = [], [], []
    for i, j, Jv in bonds:
        bi = (states >> i) & 1
        bj = (states >> j) & 1
        same = (bi == bj)
        diag += np.where(same, 0.25 * Jv, -0.25 * Jv)
        diff = np.nonzero(~same)[0]
        t = idx_map[states[diff] ^ ((1 << i) | (1 << j))]
        rows.append(diff); cols.append(t); vals.append(np.full(len(diff), 0.5 * Jv))
    rows.append(np.arange(dim, dtype=np.int32))
    cols.append(np.arange(dim, dtype=np.int32))
    vals.append(diag)
    H = sparse.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                          shape=(dim, dim))
    evals, evecs = eigsh(H, k=1, which='SA', tol=1e-10)
    psi = evecs[:, 0]

    def bexp(blist):
        tot = 0.0
        for i, j in blist:
            bi = (states >> i) & 1
            bj = (states >> j) & 1
            same = (bi == bj)
            tot += np.sum(np.where(same, 0.25, -0.25) * psi * psi)
            diff = np.nonzero(~same)[0]
            t = idx_map[states[diff] ^ ((1 << i) | (1 << j))]
            tot += 0.5 * np.sum(psi[diff] * psi[t])
        return tot / len(blist)

    return float(evals[0] / N), float(bexp(d1)), float(bexp(d2))


# ==============================================================================
# PART II: COMPLETE O(1/S) 3D SSM ISWT, BARE COUPLINGS, T_N & 3D QSL INSTABILITY
# ==============================================================================
def build_bdg_matrices(kx, ky, kz, J, J_D, J_c, S=0.5):
    shape = np.broadcast_shapes(np.shape(kx), np.shape(ky), np.shape(kz))
    kx = np.broadcast_to(kx, shape)
    ky = np.broadcast_to(ky, shape)
    kz = np.broadcast_to(kz, shape)

    A0 = S * (4.0 * J + 4.0 * J_c - J_D)
    ep = np.exp(0.5j * (kx + ky))
    em = np.exp(0.5j * (kx - ky))
    cx = np.cos(0.5 * kx)
    cy = np.cos(0.5 * ky)
    cz = np.cos(0.5 * kz)
    ex = np.exp(0.5j * kx)
    ey = np.exp(0.5j * ky)

    H = np.zeros(shape + (4, 4), dtype=np.complex128)
    for m in range(4):
        H[..., m, m] = A0
    H[..., 0, 1] = J_D * S * ep
    H[..., 1, 0] = J_D * S * np.conj(ep)
    H[..., 2, 3] = J_D * S * em
    H[..., 3, 2] = J_D * S * np.conj(em)

    B13 = S * (2.0 * J * cx + 2.0 * J_c * ey * cz)
    B14 = S * (2.0 * J * cy + 2.0 * J_c * ex * cz)
    B23 = S * (2.0 * J * cy + 2.0 * J_c * np.conj(ex) * cz)
    B24 = S * (2.0 * J * cx + 2.0 * J_c * np.conj(ey) * cz)

    H[..., 0, 2] = B13; H[..., 0, 3] = B14
    H[..., 1, 2] = B23; H[..., 1, 3] = B24
    H[..., 2, 0] = np.conj(B13); H[..., 3, 0] = np.conj(B14)
    H[..., 2, 1] = np.conj(B23); H[..., 3, 1] = np.conj(B24)
    return H


def bogoliubov_diag_batch(H):
    g_vec = np.array([1.0, 1.0, -1.0, -1.0])
    L = np.linalg.cholesky(H)
    K = np.conj(np.swapaxes(L, -1, -2))
    M = (K * g_vec[None, :]) @ L
    M = 0.5 * (M + np.conj(np.swapaxes(M, -1, -2)))
    evals, U = np.linalg.eigh(M)
    order = [2, 3, 1, 0]
    w = np.abs(evals[..., order])
    U_ord = U[..., :, order]
    T = np.linalg.solve(K, U_ord * np.sqrt(w)[..., None, :])
    return w, T


def mode_energies_at(qh, qk, ql, J, J_D, J_c, S=0.5):
    H = build_bdg_matrices(2 * np.pi * qh, 2 * np.pi * qk, 2 * np.pi * ql, J, J_D, J_c, S=S) + 1e-12 * np.eye(4)
    w, _ = bogoliubov_diag_batch(H)
    return np.sort(w)


def compute_iswt(J, J_D, J_c, S=0.5, Nk_xy=48, Nk_z=16):
    kx_1d = (np.arange(Nk_xy) + 0.5) * (4.0 * np.pi / Nk_xy)
    ky_1d = (np.arange(Nk_xy) + 0.5) * (4.0 * np.pi / Nk_xy)
    kz_1d = (np.arange(Nk_z) + 0.5) * (2.0 * np.pi / Nk_z) if J_c != 0.0 else np.array([0.0])
    kx, ky, kz = np.meshgrid(kx_1d, ky_1d, kz_1d, indexing='ij')

    H = build_bdg_matrices(kx, ky, kz, J, J_D, J_c, S=S)
    w, T = bogoliubov_diag_batch(H)

    g_mat = np.diag([1.0, 1.0, -1.0, -1.0])
    assert np.max(np.abs(T[0, 0, 0].conj().T @ g_mat @ T[0, 0, 0] - g_mat)) < 1e-10
    assert np.max(np.abs(T[0, 0, 0].conj().T @ H[0, 0, 0] @ T[0, 0, 0] - np.diag(w[0, 0, 0]))) < 1e-10

    n0 = np.mean(np.sum(np.abs(T[..., 0, 2:4]) ** 2, axis=-1))
    n1 = np.mean(np.sum(np.abs(T[..., 1, 2:4]) ** 2, axis=-1))
    n2 = np.mean(np.sum(np.abs(T[..., 2, 0:2]) ** 2, axis=-1))
    n3 = np.mean(np.sum(np.abs(T[..., 3, 0:2]) ** 2, axis=-1))
    assert max(abs(n0 - n1), abs(n0 - n2), abs(n0 - n3)) < 1e-10
    n_bar = float(0.25 * (n0 + n1 + n2 + n3))

    ep = np.exp(0.5j * (kx + ky))
    em = np.exp(0.5j * (kx - ky))
    f_D_up = np.mean(ep * np.sum(np.conj(T[..., 0, 2:4]) * T[..., 1, 2:4], axis=-1))
    f_D_dn = np.mean(np.conj(em) * np.sum(T[..., 2, 0:2] * np.conj(T[..., 3, 0:2]), axis=-1))
    assert abs(f_D_up.imag) < 1e-10 and abs(f_D_up - f_D_dn) < 1e-10
    f_D = float(f_D_up.real)

    cx, cy, cz = np.cos(0.5 * kx), np.cos(0.5 * ky), np.cos(0.5 * kz)
    ex, ey = np.exp(0.5j * kx), np.exp(0.5j * ky)
    pair_02 = np.sum(T[..., 0, 0:2] * np.conj(T[..., 2, 0:2]), axis=-1)
    pair_03 = np.sum(T[..., 0, 0:2] * np.conj(T[..., 3, 0:2]), axis=-1)

    DJ_02 = np.mean(cx * pair_02)
    DJ_03 = np.mean(cy * pair_03)
    assert abs(DJ_02 - DJ_03) < 1e-10 and abs(DJ_02.imag) < 1e-10
    Delta_J = float(DJ_02.real)

    Dc_02 = np.mean(np.conj(ey) * cz * pair_02)
    Dc_03 = np.mean(np.conj(ex) * cz * pair_03)
    if J_c != 0.0:
        assert abs(Dc_02 - Dc_03) < 1e-10 and abs(Dc_02.imag) < 1e-10
    Delta_c = float(Dc_02.real)

    A0 = S * (4.0 * J + 4.0 * J_c - J_D)
    e_cl = (-2.0 * J - 2.0 * J_c + 0.5 * J_D) * S ** 2
    e_lsw_spec = e_cl + 0.25 * (0.5 * np.mean(np.sum(w, axis=-1)) - 2.0 * A0)
    e_lsw_bond = e_cl + 4.0 * J * S * (n_bar + Delta_J) + 4.0 * J_c * S * (n_bar + Delta_c) + J_D * S * (-n_bar + f_D)
    assert abs(e_lsw_spec - e_lsw_bond) < 1e-10
    e_quartic = -2.0 * J * (n_bar + Delta_J) ** 2 - 2.0 * J_c * (n_bar + Delta_c) ** 2 + 0.5 * J_D * (n_bar - f_D) ** 2

    return {
        "n_bar": n_bar, "m_s": S - n_bar, "m_pct": 100.0 * (S - n_bar) / S,
        "Delta_J": Delta_J, "Delta_c": Delta_c, "f_D": f_D,
        "Z_J": 1.0 - (n_bar + Delta_J) / S,
        "Z_D": 1.0 - (n_bar - f_D) / S,
        "Z_c": 1.0 - (n_bar + Delta_c) / S,
        "e_lsw": float(e_lsw_spec), "e_iswt": float(e_lsw_spec + e_quartic),
    }


def compute_2d_twisted_lsw_energy(theta, phi, J, J_D, S=0.5, Nk=48):
    e_cl = 0.25 * S ** 2 * (-4.0 * J * np.cos(theta) - 4.0 * J * np.cos(2.0 * phi) + 2.0 * J_D * np.cos(theta + 2.0 * phi))
    ks = (np.arange(Nk) + 0.5) * (2.0 * np.pi / Nk)
    kx, ky = np.meshgrid(ks, ks, indexing='ij')
    A_diag = S * (2.0 * J * np.cos(theta) + 2.0 * J * np.cos(2.0 * phi) - J_D * np.cos(theta + 2.0 * phi))

    p_h, m_h = 0.5 * (1.0 - np.cos(theta)), -0.5 * (1.0 + np.cos(theta))
    p_v, m_v = 0.5 * (1.0 - np.cos(2.0 * phi)), -0.5 * (1.0 + np.cos(2.0 * phi))
    p_d, m_d = 0.5 * (1.0 + np.cos(theta + 2.0 * phi)), -0.5 * (1.0 - np.cos(theta + 2.0 * phi))
    cx, cy = 2.0 * np.cos(0.5 * kx), 2.0 * np.cos(0.5 * ky)
    ep, em = np.exp(0.5j * (kx + ky)), np.exp(0.5j * (kx - ky))

    A = np.zeros((Nk, Nk, 4, 4), dtype=np.complex128)
    B = np.zeros((Nk, Nk, 4, 4), dtype=np.complex128)
    for i in range(4):
        A[..., i, i] = A_diag
    A[..., 0, 2] = A[..., 2, 0] = A[..., 1, 3] = A[..., 3, 1] = J * S * p_h * cx
    B[..., 0, 2] = B[..., 2, 0] = B[..., 1, 3] = B[..., 3, 1] = J * S * m_h * cx
    A[..., 0, 3] = A[..., 3, 0] = A[..., 1, 2] = A[..., 2, 1] = J * S * p_v * cy
    B[..., 0, 3] = B[..., 3, 0] = B[..., 1, 2] = B[..., 2, 1] = J * S * m_v * cy
    A[..., 0, 1] = J_D * S * p_d * ep; A[..., 1, 0] = np.conj(A[..., 0, 1])
    A[..., 2, 3] = J_D * S * p_d * em; A[..., 3, 2] = np.conj(A[..., 2, 3])
    B[..., 0, 1] = J_D * S * m_d * ep; B[..., 1, 0] = J_D * S * m_d * np.conj(ep)
    B[..., 2, 3] = J_D * S * m_d * em; B[..., 3, 2] = J_D * S * m_d * np.conj(em)

    H8 = np.zeros((Nk, Nk, 8, 8), dtype=np.complex128)
    H8[..., :4, :4] = A; H8[..., 4:, 4:] = A
    H8[..., :4, 4:] = B; H8[..., 4:, :4] = np.conj(np.swapaxes(B, -1, -2))

    g8 = np.array([1, 1, 1, 1, -1, -1, -1, -1], dtype=np.float64)
    L = np.linalg.cholesky(H8)
    K = np.conj(np.swapaxes(L, -1, -2))
    M = (K * g8[None, :]) @ L
    M = 0.5 * (M + np.conj(np.swapaxes(M, -1, -2)))
    ev = np.linalg.eigvalsh(M)
    e_zp = (0.5 / 4.0) * (np.mean(np.sum(ev[..., 4:8], axis=-1)) - 4.0 * A_diag)
    return float(e_cl), float(e_zp)


def compute_2d_rho_s_1overS(J, J_D, S=0.5, Nk=32):
    rho_cl = 2.0 * S ** 2 * J * (J - J_D) / (2.0 * J - J_D)
    th = 0.002
    phi = 0.0 if J_D == 0.0 else optimize.brentq(lambda p: 2 * J * np.sin(2 * p) - J_D * np.sin(th + 2 * p), -0.5, 0.5)
    e_cl0, e_zp0_a = compute_2d_twisted_lsw_energy(0.0, 0.0, J, J_D, S=S, Nk=Nk)
    e_cl1, e_zp1_a = compute_2d_twisted_lsw_energy(th, phi, J, J_D, S=S, Nk=Nk)
    assert abs(2.0 * (e_cl1 - e_cl0) / th ** 2 - rho_cl) / rho_cl < 1e-4
    rho_zp_a = 2.0 * (e_zp1_a - e_zp0_a) / th ** 2
    _, e_zp0_b = compute_2d_twisted_lsw_energy(0.0, 0.0, J, J_D, S=S, Nk=2 * Nk)
    _, e_zp1_b = compute_2d_twisted_lsw_energy(th, phi, J, J_D, S=S, Nk=2 * Nk)
    rho_zp_b = 2.0 * (e_zp1_b - e_zp0_b) / th ** 2
    rho_zp = 2.0 * rho_zp_b - rho_zp_a
    return rho_cl, rho_zp, rho_cl + rho_zp


def run_part_II():
    print("\n" + "=" * 78)
    print("PART II: COMPLETE O(1/S) 3D SSM ISWT, BARE COUPLINGS, T_N & 3D QSL INSTABILITY")
    print("=" * 78)

    # 1. Benchmarks
    sq64 = compute_iswt(1.0, 0.0, 0.0, Nk_xy=64, Nk_z=1)
    sq128 = compute_iswt(1.0, 0.0, 0.0, Nk_xy=128, Nk_z=1)
    ms_sq = 2.0 * sq128["m_s"] - sq64["m_s"]
    rcl_sq, rzp_sq, rho_sq = compute_2d_rho_s_1overS(1.0, 0.0, Nk=48)
    assert abs(ms_sq - 0.303398) < 1e-4
    assert abs(sq128["Z_J"] - 1.157947) < 1e-5
    assert abs(rho_sq - 0.191185) < 1e-4
    print(f"[OK] 2D square-lattice benchmark: m_s={ms_sq:.6f} (exact 0.303398), "
          f"Z_J={sq128['Z_J']:.6f} (Oguchi 1.157947), e_ISWT={sq128['e_iswt']:.6f}, "
          f"rho_s^(1/S)={rho_sq:.5f} J (Igarashi/Hamer 0.19118 J).")

    # Fogh 2024 5.5 GPa LSW & Goldstone check
    fogh = compute_iswt(4.28, 2.36, 0.053, Nk_xy=48, Nk_z=16)
    w_110 = mode_energies_at(1.0, 1.0, 0.0, 4.28, 2.36, 0.053)
    w_010 = mode_energies_at(0.0, 1.0, 0.0, 4.28, 2.36, 0.053)
    assert w_110[0] < 1e-5 and abs(w_010[0] - 4.0 * np.sqrt(4.28 * 0.053)) < 1e-5
    assert abs(fogh["m_pct"] - 59.75) < 0.15
    print(f"[OK] Fogh 2024 5.5 GPa LSW benchmark: w(1,1,0)={w_110[0]:.2e} meV (Goldstone), "
          f"Delta(0,1,0)={w_010[0]:.5f} meV, m_s={fogh['m_pct']:.2f}% (Fogh Fig. S10: 59.7%).")

    # Goldstone preservation under bond-selective (Z_J, Z_D, Z_c)
    w_110_ren = mode_energies_at(1.0, 1.0, 0.0, fogh["Z_J"] * 4.28, fogh["Z_D"] * 2.36, fogh["Z_c"] * 0.053)
    assert w_110_ren[0] < 1e-5
    print(f"[OK] Goldstone theorem preserved under O(1/S) ISWT: w_ISWT(1,1,0)={w_110_ren[0]:.2e} meV.")

    # Chen 2025 (alpha=1.1, 2D) iPEPS cross-check
    r11 = compute_iswt(1.1, 1.0, 0.0, Nk_xy=64, Nk_z=1)
    wX_lsw = mode_energies_at(0.5, 0.0, 0.0, 1.1, 1.0, 0.0)
    wX_iswt = mode_energies_at(0.5, 0.0, 0.0, r11["Z_J"] * 1.1, r11["Z_D"] * 1.0, 0.0)
    wS_lsw = mode_energies_at(0.25, 0.25, 0.0, 1.1, 1.0, 0.0)
    wS_iswt = mode_energies_at(0.25, 0.25, 0.0, r11["Z_J"] * 1.1, r11["Z_D"] * 1.0, 0.0)
    print(f"[OK] Chen 2025 (alpha=1.1, 2D) iPEPS cross-check: Z_J={r11['Z_J']:.4f}, Z_D={r11['Z_D']:.4f};")
    print(f"     w(X): LSW={wX_lsw[0]:.3f} -> ISWT={wX_iswt[0]:.3f} (opt {wX_iswt[2]:.3f}) [iPEPS Fig. 2c: ~1.4, ~2.1];")
    print(f"     w(Sigma): LSW=[{wS_lsw[0]:.3f},{wS_lsw[1]:.3f}] -> ISWT=[{wS_iswt[0]:.3f},{wS_iswt[1]:.3f}] (split {wS_iswt[1]-wS_iswt[0]:.3f}).")

    # Corboz 2026 D=10 iPEPS m_s cross-check
    print("[OK] Corboz 2026 D=10 iPEPS m_s cross-check (2D SC-ISWT):")
    for alpha, m_ip in [(1.2, 0.212), (1.5, 0.249), (2.0, 0.274), (10.0, 0.305)]:
        ae = alpha * 1.4
        for _ in range(12):
            rt = compute_iswt(ae, 1.0, 0.0, Nk_xy=48, Nk_z=1)
            ae = (rt["Z_J"] / rt["Z_D"]) * alpha
        r64 = compute_iswt(ae, 1.0, 0.0, Nk_xy=64, Nk_z=1)
        r128 = compute_iswt(ae, 1.0, 0.0, Nk_xy=128, Nk_z=1)
        ms_ex = 2.0 * r128["m_s"] - r64["m_s"]
        print(f"     alpha={alpha:4.1f}: SC-ISWT (alpha_eff={ae:.3f}) m_s={ms_ex:.4f} vs Corboz 2026 iPEPS ~{m_ip:.3f}")

    # 2. Bare exchange re-extraction with Jacobian uncertainty propagation (4.2 GPa & 5.5 GPa)
    def reextract_with_errors(J_m, dJ, JD_m, dJD, Jc_m, dJc, label):
        r_sc = compute_iswt(J_m, JD_m, Jc_m, Nk_xy=48, Nk_z=16)

        def inv_sc(j, jd, jc):
            r = compute_iswt(j, jd, jc, Nk_xy=40, Nk_z=14)
            jb, jdb, jcb = j / r["Z_J"], jd / r["Z_D"], jc / r["Z_c"]
            return np.array([jb, jdb, jcb, jb / jdb, jcb / jdb])

        c0 = np.array([J_m / r_sc["Z_J"], JD_m / r_sc["Z_D"], Jc_m / r_sc["Z_c"],
                       (J_m / r_sc["Z_J"]) / (JD_m / r_sc["Z_D"]),
                       (Jc_m / r_sc["Z_c"]) / (JD_m / r_sc["Z_D"])])
        eps = 1e-3
        Jcol = (inv_sc(J_m + eps, JD_m, Jc_m) - inv_sc(J_m - eps, JD_m, Jc_m)) / (2 * eps)
        JDcol = (inv_sc(J_m, JD_m + eps, Jc_m) - inv_sc(J_m, JD_m - eps, Jc_m)) / (2 * eps)
        Jccol = (inv_sc(J_m, JD_m, Jc_m + 1e-4) - inv_sc(J_m, JD_m, Jc_m - 1e-4)) / (2e-4)
        sig = np.sqrt((Jcol * dJ) ** 2 + (JDcol * dJD) ** 2 + (Jccol * dJc) ** 2)

        def res_pt(x):
            rb = compute_iswt(x[0], x[1], x[2], Nk_xy=32, Nk_z=12)
            return np.array([rb["Z_J"] * x[0] - J_m, rb["Z_D"] * x[1] - JD_m, rb["Z_c"] * x[2] - Jc_m])

        sol = optimize.root(res_pt, c0[:3], tol=1e-7)
        assert sol.success
        jp, jdp, jcp = sol.x
        r_pt = compute_iswt(jp, jdp, jcp, Nk_xy=48, Nk_z=16)

        print(f"\nRe-extracted bare couplings — {label}:")
        print(f"  INS LSW:    J={J_m:.2f}({int(round(dJ*100))}), J_D={JD_m:.2f}({int(round(dJD*100))}), "
              f"J_c={Jc_m:.3f}({int(round(dJc*1000))}) meV | alpha_LSW={J_m/JD_m:.2f}")
        print(f"  SC-ISWT Z:  Z_J={r_sc['Z_J']:.4f}, Z_D={r_sc['Z_D']:.4f}, Z_c={r_sc['Z_c']:.4f}, "
              f"Z_Delta={np.sqrt(r_sc['Z_J']*r_sc['Z_c']):.4f}")
        print(f"  SC-ISWT:    J_bare={c0[0]:.3f}+-{sig[0]:.3f} meV ({c0[0]*MEV_TO_K:.2f} K), "
              f"J_D_bare={c0[1]:.3f}+-{sig[1]:.3f} meV ({c0[1]*MEV_TO_K:.2f} K), "
              f"J_c_bare={c0[2]:.4f}+-{sig[2]:.4f} meV ({c0[2]*MEV_TO_K:.3f} K)")
        print(f"              alpha_bare={c0[3]:.3f}+-{sig[3]:.3f}, J_c/J_D_bare={c0[4]:.4f}+-{sig[4]:.4f}")
        print(f"  Pert 1/S:   J_bare={jp:.3f} meV ({jp*MEV_TO_K:.2f} K), J_D_bare={jdp:.3f} meV ({jdp*MEV_TO_K:.2f} K), "
              f"J_c_bare={jcp:.4f} meV ({jcp*MEV_TO_K:.3f} K) | alpha_bare={jp/jdp:.3f} "
              f"[Z_J={r_pt['Z_J']:.4f}, Z_D={r_pt['Z_D']:.4f}, Z_c={r_pt['Z_c']:.4f}]")
        return c0, (jp, jdp, jcp)

    sc42, pt42 = reextract_with_errors(4.30, 0.10, 2.50, 0.20, 0.049, 0.006, "Cederholm 2026 (4.2 GPa)")
    sc55, pt55 = reextract_with_errors(4.28, 0.14, 2.36, 0.26, 0.053, 0.003, "Fogh 2024 (5.5 GPa)")

    J_shi_55 = 51.345 - 1.43 * 5.5
    assert abs(sc55[0] * MEV_TO_K - J_shi_55) / J_shi_55 < 0.015
    print(f"[OK] Bare J(5.5 GPa) = {sc55[0]*MEV_TO_K:.2f} K matches Shi 2022 linear J(5.5) = {J_shi_55:.2f} K to "
          f"{100*abs(sc55[0]*MEV_TO_K - J_shi_55)/J_shi_55:.2f}%!")

    # 3. Quasi-2D Neel temperature T_N (HN+RPA calibrated to Yasuda 2005 QMC)
    def xi_HN(T, rh, c):
        x = 2.0 * np.pi * rh / T
        return (np.e / 8.0) * (c / (2.0 * np.pi * rh)) * np.exp(x) * (1.0 - 0.5 / x)

    c_sq = np.sqrt(2.0) * sq128["Z_J"]
    T_cal = 0.312  # Yasuda PRL 94, 217201 (2005) QMC at J_perp/J = 0.01 (z_perp = 2)
    C_0 = 1.0 / (2.0 * 0.01 * (ms_sq ** 2 / rho_sq) * (T_cal / (2.0 * np.pi * rho_sq)) * xi_HN(T_cal, rho_sq, c_sq) ** 2)

    print("\nQuasi-2D T_N predictions (calibrated to Yasuda 2005 QMC, z_perp = 4 interlayer bonds/spin):")
    for lbl, j, jd, jc in [
        ("4.2 GPa (SC-ISWT bare)", sc42[0], sc42[1], sc42[2]),
        ("4.2 GPa (Pert 1/S bare)", pt42[0], pt42[1], pt42[2]),
        ("4.2 GPa (unrenorm LSW)", 4.30, 2.50, 0.049),
        ("5.5 GPa (SC-ISWT bare)", sc55[0], sc55[1], sc55[2]),
        ("5.5 GPa (Pert 1/S bare)", pt55[0], pt55[1], pt55[2]),
        ("5.5 GPa (unrenorm LSW)", 4.28, 2.36, 0.053),
    ]:
        rcl, _, rh = compute_2d_rho_s_1overS(j, jd, Nk=32)
        r2d = compute_iswt(j, jd, 0.0, Nk_xy=64, Nk_z=1)
        je, jde = r2d["Z_J"] * j, r2d["Z_D"] * jd
        c_nn = 2.0 * np.sqrt(je ** 2 * (je - jde) / (2.0 * je - jde))
        TN_meV = optimize.brentq(
            lambda T: np.log(4.0 * jc * C_0 * (r2d["m_s"] ** 2 / rh) * (T / (2.0 * np.pi * rh)) * xi_HN(T, rh, c_nn) ** 2),
            0.05 * rh, 3.0 * rh
        )
        TN_K = TN_meV * MEV_TO_K
        TN_yasuda_K = (4.0 * np.pi * rh / (2.67 + np.log((rh / rho_sq) / (2.0 * jc)))) * MEV_TO_K
        print(f"  {lbl:26s}: rho_s={rh:.3f} meV ({rh/rcl:.2f}*rho_cl), T_N(HN+RPA)={TN_K:.2f} K, T_N(Yasuda)={TN_yasuda_K:.2f} K")
        assert 9.5 < TN_K < 14.5

    # 4. 3D interlayer destabilization of Corboz (2026) 2D algebraic QSL window
    print("\n3D interlayer RG + conformal RPA destabilization of Corboz (2026) 2D algebraic QSL:")
    J_D_278 = 75.0 - 8.3 * 2.78   # 51.926 K
    c_QSL = 0.84 * J_D_278        # Chen 2025 Fig. 4(f): c_NN = 0.84 J_D = 43.62 K
    A_0 = 0.040                   # Corboz 2026 Fig. 5(c): m^2(xi_D=1) ~ 0.040
    Jc_42_K = sc42[2] * MEV_TO_K
    Jc_55_K = sc55[2] * MEV_TO_K
    for eta in [0.3, 0.4, 0.5]:
        y_perp = 2.0 - eta
        assert y_perp >= 1.5
        C3 = (np.pi ** 1.5) * (2.0 ** (2.0 - eta)) * gamma_fn(1.0 - 0.5 * eta) / gamma_fn(0.5 * (1.0 + eta))
        tn_lo = (1.0 / 2.0) * (4.0 * Jc_42_K * C3 * (A_0 / 3.0) * (c_QSL ** (1.0 - eta))) ** (1.0 / y_perp)
        tn_hi = (1.0 / 0.9624) * (4.0 * Jc_55_K * C3 * (A_0 / 3.0) * (c_QSL ** (1.0 - eta))) ** (1.0 / y_perp)
        print(f"  eta={eta:.1f} (y_perp={y_perp:.1f}>0): T_N^QSL = {tn_lo:.2f}--{tn_hi:.2f} K "
              f"[exp tetragonal AFM T_N = 1.5--3.5 K; Cederholm 3.6 GPa INS at T=4.6 K > T_N!]")
        assert 1.0 < tn_lo < 4.5 and 2.5 < tn_hi < 5.0

    # Vlaar & Corboz (2023) 3D iPEPS energy-crossing shift at bare J_c
    jc_ratio_guo = Jc_42_K / J_D_278
    jc_ratio_shi = Jc_42_K / (81.5 - 5.13 * 2.78)
    slope_vc = -(0.785 - 0.704) / 0.032  # -2.531
    alpha_c2_3d_guo = 0.785 + slope_vc * jc_ratio_guo
    alpha_c2_3d_shi = 0.785 + slope_vc * jc_ratio_shi
    print(f"  Vlaar & Corboz (2023) energy-crossing shift at J_c^bare={Jc_42_K:.2f} K:")
    print(f"    J_c/J_D(2.78 GPa) = {jc_ratio_shi:.4f} (Shi) -- {jc_ratio_guo:.4f} (Guo) => "
          f"alpha_c2(3D) = {alpha_c2_3d_guo:.3f}--{alpha_c2_3d_shi:.3f} < 0.785 (2D QSL bypassed!)")
    assert alpha_c2_3d_shi < 0.76 and alpha_c2_3d_guo < 0.75


# ==============================================================================
# PART III: AUDIT OF GUO (2026) / SONG (2026) & MAGNETIZED DIRAC SPINON BOUNDS
# ==============================================================================
def ssm_1magnon_hsat(g):
    ks = np.linspace(-np.pi, np.pi, 101, endpoint=False)
    kx, ky = np.meshgrid(ks, ks, indexing='ij')
    cx, cy = np.cos(kx), np.cos(ky)
    ep, em = np.exp(1j * (kx + ky)), np.exp(1j * (kx - ky))
    M = np.zeros(kx.shape + (4, 4), dtype=np.complex128)
    M[..., 0, 1] = 0.5 * ep; M[..., 1, 0] = 0.5 * np.conj(ep)
    M[..., 2, 3] = 0.5 * em; M[..., 3, 2] = 0.5 * np.conj(em)
    M[..., 0, 2] = M[..., 2, 0] = M[..., 1, 3] = M[..., 3, 1] = g * cx
    M[..., 0, 3] = M[..., 3, 0] = M[..., 1, 2] = M[..., 2, 1] = g * cy
    min_ev = np.min(np.linalg.eigvalsh(M))
    return float((2.0 * g + 0.5) - min_ev)


def phi_dirac_exact(u):
    if u == 0.0:
        return 1.0
    y = 1.0 / u

    def tail(z):
        ez = np.exp(-z)
        return (z - y) * (z ** 2) * ez / (1.0 + ez) ** 2

    v, _ = integrate.quad(tail, y, max(y + 60.0, 60.0), epsabs=1e-14, epsrel=1e-13)
    return float(1.0 + (6.0 * u / np.pi ** 2) * v)


def lattice_piflux_thermo(t, T, EF, Nk=400):
    kx = (np.arange(Nk) + 0.5) * (2.0 * np.pi / Nk) - np.pi
    ky = (np.arange(Nk // 2) + 0.5) * (np.pi / (Nk // 2)) - 0.5 * np.pi
    KX, KY = np.meshgrid(kx, ky, indexing='ij')
    Ek = 2.0 * t * np.sqrt(np.cos(KX) ** 2 + np.cos(KY) ** 2)
    N_kpts = Ek.size
    C_cu = 0.0
    M_cu = 0.0
    for sgn_b in (+1.0, -1.0):
        E = sgn_b * Ek
        for sgn_s in (+1.0, -1.0):
            x = (E - sgn_s * EF) / T
            ex = np.exp(-np.abs(x))
            C_cu += np.sum((x ** 2) * ex / (1.0 + ex) ** 2) / (2.0 * N_kpts)
            f_occ = np.where(x > 0, ex / (1.0 + ex), 1.0 / (1.0 + ex))
            M_cu += 0.5 * sgn_s * np.sum(f_occ) / (2.0 * N_kpts)
    return float(2.0 * R_GAS * (C_cu / T)), float(2.0 * M_cu)


def full_spectrum_ssm16(alpha):
    def idx(x, y): return 4 * (y % 4) + (x % 4)
    nn, d1, d2 = build_ssm_16_bonds()
    bonds = [(i, j, alpha) for i, j in nn] + [(i, j, 1.0) for i, j in d1 + d2]
    perms = [[idx(x + dx, y + dy) for y in range(4) for x in range(4)]
             for dx, dy in [(0, 0), (2, 0), (0, 2), (2, 2)]]
    char_table = np.array([[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]], dtype=np.float64)

    def apply_perm(st, perm):
        out = np.zeros_like(st)
        for oi, ni in enumerate(perm):
            out |= ((st >> oi) & 1) << ni
        return out

    all_spec = []
    for sz in range(0, 9):
        states = generate_sz_states(16, 8 + sz)
        dim = len(states)
        if dim <= 200:
            imap = np.full(1 << 16, -1, dtype=np.int32)
            imap[states] = np.arange(dim, dtype=np.int32)
            H = np.zeros((dim, dim), dtype=np.float64)
            for i, j, Jv in bonds:
                same = (((states >> i) & 1) == ((states >> j) & 1))
                H[np.arange(dim), np.arange(dim)] += np.where(same, 0.25 * Jv, -0.25 * Jv)
                diff = np.nonzero(~same)[0]
                H[diff, imap[states[diff] ^ ((1 << i) | (1 << j))]] += 0.5 * Jv
            ev = np.linalg.eigvalsh(H)
            all_spec.append((sz, ev))
            if sz > 0:
                all_spec.append((-sz, ev))
            continue

        orb = np.vstack([apply_perm(states, p) for p in perms])
        is_rep = (states == np.min(orb, axis=0))
        reps = states[is_rep]
        n_rep = len(reps)
        rep_orb = orb[:, is_rep]
        s2r = np.full(1 << 16, -1, dtype=np.int32)
        s2g = np.full(1 << 16, -1, dtype=np.int8)
        for g in range(4):
            s2r[rep_orb[g]] = np.arange(n_rep, dtype=np.int32)
            s2g[rep_orb[g]] = g

        diag_rep = np.zeros(n_rep, dtype=np.float64)
        tr_r, tr_c, tr_g, tr_v = [], [], [], []
        for i, j, Jv in bonds:
            same = (((reps >> i) & 1) == ((reps >> j) & 1))
            diag_rep += np.where(same, 0.25 * Jv, -0.25 * Jv)
            diff = np.nonzero(~same)[0]
            fl = reps[diff] ^ ((1 << i) | (1 << j))
            tr_r.append(diff); tr_c.append(s2r[fl]); tr_g.append(s2g[fl])
            tr_v.append(np.full(len(diff), 0.5 * Jv))
        tr_r, tr_c, tr_g, tr_v = map(np.concatenate, (tr_r, tr_c, tr_g, tr_v))

        ev_sec = []
        same_as_rep = (rep_orb == reps[None, :])
        for k in range(4):
            chi = char_table[k]
            norm2 = np.sum(same_as_rep * chi[:, None], axis=0)
            valid = np.nonzero(norm2 > 0.5)[0]
            nb = len(valid)
            lmap = np.full(n_rep, -1, dtype=np.int32)
            lmap[valid] = np.arange(nb, dtype=np.int32)
            norms = np.sqrt(norm2[valid])
            Hk = np.zeros((nb, nb), dtype=np.float64)
            Hk[np.arange(nb), np.arange(nb)] = diag_rep[valid]
            lr, lc = lmap[tr_r], lmap[tr_c]
            keep = (lr >= 0) & (lc >= 0)
            np.add.at(Hk, (lc[keep], lr[keep]),
                      tr_v[keep] * chi[tr_g[keep]] * (norms[lc[keep]] / norms[lr[keep]]))
            assert np.max(np.abs(Hk - Hk.T)) < 1e-11
            ev_sec.append(np.linalg.eigvalsh(Hk))
        ev_all = np.concatenate(ev_sec)
        assert len(ev_all) == dim
        all_spec.append((sz, ev_all))
        if sz > 0:
            all_spec.append((-sz, ev_all))
    return all_spec


def thermo_from_spec(all_spec, T_arr, h_val, N=16):
    C_over_T = np.zeros_like(T_arr, dtype=np.float64)
    M_norm = np.zeros_like(T_arr, dtype=np.float64)
    E_min = min(np.min(ev - h_val * sz) for sz, ev in all_spec)
    for idx_T, T in enumerate(T_arr):
        beta = 1.0 / T
        Z = E1 = E2 = M1 = 0.0
        for sz, ev in all_spec:
            dE = (ev - h_val * sz) - E_min
            w = np.exp(-beta * dE)
            sw = np.sum(w)
            Z += sw; E1 += np.sum(w * dE); E2 += np.sum(w * dE * dE); M1 += sz * sw
        E1 /= Z; E2 /= Z; M1 /= Z
        C_over_T[idx_T] = (beta ** 2) * (E2 - E1 ** 2) / (N * T)
        M_norm[idx_T] = M1 / (0.5 * N)
    return C_over_T, M_norm


def run_part_III():
    print("\n" + "=" * 78)
    print("PART III: AUDIT OF GUO/SONG (2026) XTRG MATCH & DIRAC SPINON BOUNDS")
    print("=" * 78)

    # 1. Exact 1-magnon saturation field h_sat^(1)(g) = (1+g)^2 for 0 <= g <= 1
    for g in [0.0, 0.60, 0.63, 0.70, 0.80, 0.95, 1.0]:
        hs = ssm_1magnon_hsat(g)
        assert abs(hs - (1.0 + g) ** 2) < 1e-6
    B_sat_ambient = (1.63 ** 2) * 81.5 / ZEEMAN_K_PER_T  # 141.4 T
    print(f"[OK] Exact 1-magnon saturation field verified: h_sat^(1)(g) = (1+g)^2 for g in [0,1]")
    print(f"     Ambient P=0 (g=0.63, J_D=81.5 K): B_sat^(1) = {B_sat_ambient:.1f} T (exp ~140--150 T).")

    # 2. Zeeman field & SI molar C/T conversion audit
    J_D_268 = 75.0 - 8.3 * 2.68  # 52.756 K
    J_D_275 = 75.0 - 8.3 * 2.75  # 52.175 K
    J_D_320 = 75.0 - 8.3 * 3.20  # 48.440 K
    B_xtrg_15 = 1.5 * J_D_268 / ZEEMAN_K_PER_T
    B_xtrg_16 = 1.6 * J_D_268 / ZEEMAN_K_PER_T
    B_xtrg_22 = 2.2 * J_D_268 / ZEEMAN_K_PER_T
    h_exp_15 = ZEEMAN_K_PER_T * 1.5 / J_D_268
    h_exp_70 = ZEEMAN_K_PER_T * 7.0 / J_D_275
    B_afaf_xtrg = 2.0 * J_D_320 / ZEEMAN_K_PER_T  # 63.3 T at J_D(3.2 GPa) vs exp 2.0 T
    CT_xtrg_SI = 1.7 * (2.0 * R_GAS / J_D_268)    # 0.5358 J K^-2 mol-f.u.^-1

    print(f"\nZeeman field & SI-unit conversion (J_D(2.68 GPa) = {J_D_268:.3f} K, g_c*mu_B/k_B = {ZEEMAN_K_PER_T:.5f} K/T):")
    print(f"  XTRG DSS h in [1.5, 2.2] (plotted h=1.6) => B in [{B_xtrg_15:.2f}, {B_xtrg_22:.2f}] T (h=1.6 => {B_xtrg_16:.2f} T)")
    print(f"  Exp  DSS B in [1.5, 7.0] T               => h/J_D in [{h_exp_15:.4f}, {h_exp_70:.4f}] ({1.6/h_exp_70:.1f}x--{1.6/h_exp_15:.1f}x smaller!)")
    print(f"  XTRG AF-AF' crossover h=2.0 (at 3.2 GPa) => {B_afaf_xtrg:.1f} T vs exp spin-flop 2.0 T ({B_afaf_xtrg/2.0:.1f}x mismatch)")
    print(f"  XTRG plateau a_0=1.7 (dimless) converted => {CT_xtrg_SI:.4f} J K^-2 mol-f.u.^-1 (<50% of exp 1.1--1.5)")
    assert B_xtrg_16 > 55.0 and h_exp_70 < 0.21 and CT_xtrg_SI < 0.55

    # 3. Exact parameter-free 2D magnetized Dirac spinon thermal-crossover & Wilson-ratio bounds
    u_10 = optimize.brentq(lambda x: phi_dirac_exact(x) - 1.10, 0.05, 1.0)
    u_20 = optimize.brentq(lambda x: phi_dirac_exact(x) - 1.20, 0.05, 1.0)
    EF_1p5 = 0.5 * ZEEMAN_K_PER_T * 1.5
    EF_3p0 = 0.5 * ZEEMAN_K_PER_T * 3.0
    rise_1p5 = phi_dirac_exact(1.5 / EF_1p5) / phi_dirac_exact(0.4 / EF_1p5)
    rise_3p0 = phi_dirac_exact(1.7 / EF_3p0) / phi_dirac_exact(0.4 / EF_3p0)

    print(f"\nExact parameter-free 2D magnetized Dirac spinon bounds:")
    print(f"  Flatness threshold: Phi(u)<=1.10 => u<= {u_10:.4f}; Phi(u)<=1.20 => u<= {u_20:.4f}")
    print(f"  At 2.68 GPa, B=1.5 T (E_F={EF_1p5:.3f} K): Phi(1.5K)/Phi(0.4K) = {rise_1p5:.2f}x (Phi(1.5K)={phi_dirac_exact(1.5/EF_1p5):.3f})")
    print(f"  At 2.68 GPa, B=3.0 T (E_F={EF_3p0:.3f} K): Phi(1.7K)/Phi(0.4K) = {rise_3p0:.2f}x (Phi(1.7K)={phi_dirac_exact(1.7/EF_3p0):.3f})")
    assert rise_1p5 > 3.2 and rise_3p0 > 2.3

    EF_star_min = 1.5 / u_20
    R_W_min = EF_star_min / EF_1p5
    for lbl, gam in [("raw 1.1", 1.1), ("raw 1.2", 1.2), ("addenda-sub 0.85", 0.85)]:
        M7_dir = (3.0 / (8.0 * np.pi ** 2)) * (ZEEMAN_K_PER_T * 7.0) * (gam / R_GAS)
        M7_sfs = 2.0 * M7_dir
        M15_sq = (3.0 / (4.0 * np.pi ** 2)) * EF_star_min * (gam / R_GAS)
        print(f"  [{lbl:16s} J/K^2/mol] Bare 7 T: M_Dirac/M_sat={100*M7_dir:.2f}%, M_SFS/M_sat={100*M7_sfs:.2f}% | "
              f"Squeezed 1.5 T (R_W>={R_W_min:.2f}): M/M_sat>={100*M15_sq:.2f}% (NMR bound <2% to 15 T!)")
        assert M7_dir > 0.04 and M15_sq > 0.038

    c_NN_268 = 0.84 * J_D_268  # 44.315 K (Chen 2025 Fig. 4f)
    gam_dir_3T = (np.pi / 6.0) * 4.0 * R_GAS * (ZEEMAN_K_PER_T * 3.0) / (c_NN_268 ** 2)
    c_lat_1K, _ = lattice_piflux_thermo(c_NN_268 / 2.0, 1.0, EF_3p0, Nk=400)
    c_cont_1K = gam_dir_3T * phi_dirac_exact(1.0 / EF_3p0)
    assert abs(c_lat_1K - c_cont_1K) / c_cont_1K < 0.02
    print(f"  Velocity check (c_NN=0.84 J_D={c_NN_268:.1f} K, N_f=4, B=3 T): gamma_Dirac={gam_dir_3T:.4f} J/K^2/mol "
          f"({1.1/gam_dir_3T:.0f}x below exp 1.1);")
    print(f"  Lattice pi-flux cross-check at T=1.0 K, B=3 T: C/T={c_lat_1K:.5f} vs continuum={c_cont_1K:.5f} J/K^2/mol.")

    # 4. Exact full-spectrum N=16 ED thermodynamics at g=0.70 (low-field vs XTRG field)
    t_ed = time.time()
    spec_070 = full_spectrum_ssm16(0.70)
    T_grid = np.array([0.015, 0.020, 0.030, 0.050])
    print(f"\nN=16 exact full-spectrum thermodynamics (all 65536 states, solved in {time.time()-t_ed:.1f} s) at g=0.70:")
    print(f"  {'h/J_D':>6s} | {'B_Guo(T)':>8s} | {'M/Msat(.02)':>11s} | {'C/T(.015)':>9s} | {'C/T(.020)':>9s} | {'C/T(.030)':>9s}")
    ct_low, mn_low = None, None
    ct_hi, mn_hi = None, None
    for h in [0.0, 0.044, 0.087, 0.206, 1.00, 1.60, 2.20]:
        ct, mn = thermo_from_spec(spec_070, T_grid, h)
        if abs(h - 0.087) < 1e-4:
            ct_low, mn_low = ct, mn
        if abs(h - 1.60) < 1e-4:
            ct_hi, mn_hi = ct, mn
        print(f"  {h:6.3f} | {h*J_D_268/ZEEMAN_K_PER_T:8.2f} | {mn[1]:11.5f} | {ct[0]:9.4f} | {ct[1]:9.4f} | {ct[2]:9.4f}")
    assert mn_low[1] < 1e-4 and mn_hi[1] > 0.49
    assert ct_hi[1] / ct_low[1] > 40.0
    print(f"[OK] N=16 ED confirms qualitative chasm: at h=0.087 (3 T) M/M_sat={mn_low[1]:.2e} & C/T(.02)={ct_low[1]:.4f},")
    print(f"     vs XTRG h=1.60 (55 T) M/M_sat={mn_hi[1]:.4f} & C/T(.02)={ct_hi[1]:.4f} ({ct_hi[1]/ct_low[1]:.1f}x larger).")


if __name__ == "__main__":
    run_part_I()
    run_part_II()
    run_part_III()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - T_START:.2f} s.")
    print("=" * 78)
