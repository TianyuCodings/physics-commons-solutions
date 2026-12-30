#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000923 (PC-923):
"Identifying gapless ground states in organic quantum spin-liquid candidates"

Reproduces every numerical value and asserts every exact mathematical theorem,
bound, counterexample, cooling-disorder transport model, and experimental audit
in SOLUTION.md, README.md, and CHANGES.md across all four organic QSL candidates:
  1. kappa-(BEDT-TTF)2Cu2(CN)3
  2. kappa-(BEDT-TTF)2Ag2(CN)3
  3. beta'-EtMe3Sb[Pd(dmit)2]2
  4. kappa-H3(Cat-EDT-TTF)2

Dependencies: Python 3 standard library, numpy, scipy only (no network, no external files).
"""

import math
import time
import numpy as np
from scipy import integrate, optimize

# =============================================================================
# Fundamental Physical Constants (CODATA 2018 / SI exact)
# =============================================================================
K_B = 1.380649e-23          # J / K
HBAR = 1.054571817e-34      # J s
H_PLANCK = 2.0 * math.pi * HBAR
N_A = 6.02214076e23         # mol^-1
MU_B = 9.2740100783e-24     # J / T
E_CHARGE = 1.602176634e-19  # C (J / eV)
R_GAS = N_A * K_B           # 8.314462618 J / (mol K)
# Unit conversion: 1 emu/mol = 1 erg/(G^2 mol) = 10 J/(T^2 mol) = 1e4 mJ/(T^2 mol)
EMU_TO_SI = 10.0            # J / (T^2 mol) per (emu / mol)
W_M_TO_MW_CM = 10.0         # 1 W/(K^2 m) = 10 mW/(K^2 cm)


def polylog_neg3(s):
    """Exact evaluation of Li_s(-3) for s > 0 via nonsingular substitution u = t^s:
    Li_s(-3) = -(3 / Gamma(s+1)) * int_0^inf exp(-u^{1/s}) / (1 + 3*exp(-u^{1/s})) du.
    """
    from scipy.special import gamma as gamma_fn
    inv_s = 1.0 / s

    def integrand(u):
        p = u ** inv_s
        if p > 700.0:
            return 0.0
        e = math.exp(-p)
        return e / (1.0 + 3.0 * e)

    val, _ = integrate.quad(integrand, 0.0, np.inf, epsabs=1e-13, epsrel=1e-13, limit=200)
    return -3.0 * val / gamma_fn(s + 1.0)


def exact_fs_geometry(L1_A, L2_A, t1, t2, tp, N=400):
    """Exact half-filled Fermi-surface perimeter L_FS [A^-1], toroidal open-FS
    minimum 2|b_min| [A^-1], circular isoperimetric minimum L_iso [A^-1], and
    directional conductivity weights f_1, f_2 (f_1 + f_2 = 1) on a 2D centered-
    rectangular dimer lattice:
      a1 = (L1/2, L2/2), a2 = (L1/2, -L2/2), a1 - a2 = (0, L2),
      H(k) = -2*t1*cos(k.a1) - 2*t2*cos(k.a2) - 2*tp*cos(k.(a1-a2)).
    """
    Adim = 0.5 * L1_A * L2_A
    a_eff = math.sqrt(2.0 * Adim / math.sqrt(3.0))
    kF_iso = math.sqrt(2.0 * math.pi / Adim)
    L_iso = 2.0 * math.pi * kF_iso

    b1 = np.array([2.0 * np.pi / L1_A, 2.0 * np.pi / L2_A])
    b2 = np.array([2.0 * np.pi / L1_A, -2.0 * np.pi / L2_A])
    bmin = min(
        np.linalg.norm(n1 * b1 + n2 * b2)
        for n1 in range(-2, 3) for n2 in range(-2, 3)
        if not (n1 == 0 and n2 == 0)
    )
    L_torus = 2.0 * bmin

    u = np.linspace(0.0, 1.0, N, endpoint=False)
    v = np.linspace(0.0, 1.0, N, endpoint=False)
    uu, vv = np.meshgrid(u, v, indexing="ij")
    E_cell = (
        -2.0 * t1 * np.cos(2.0 * np.pi * uu)
        - 2.0 * t2 * np.cos(2.0 * np.pi * vv)
        - 2.0 * tp * np.cos(2.0 * np.pi * (uu - vv))
    )
    Ef = float(np.median(E_cell))

    u1 = np.linspace(0.0, 1.0, N + 1)
    v1 = np.linspace(0.0, 1.0, N + 1)
    UU, VV = np.meshgrid(u1, v1, indexing="ij")
    EE = (
        -2.0 * t1 * np.cos(2.0 * np.pi * UU)
        - 2.0 * t2 * np.cos(2.0 * np.pi * VV)
        - 2.0 * tp * np.cos(2.0 * np.pi * (UU - VV))
        - Ef
    )
    KX = UU * b1[0] + VV * b2[0]
    KY = UU * b1[1] + VV * b2[1]

    a1x, a1y = 0.5 * L1_A, 0.5 * L2_A
    a2x, a2y = 0.5 * L1_A, -0.5 * L2_A
    a3x, a3y = 0.0, L2_A

    def process_triangles(e0, e1, e2, x0, x1, x2, y0, y1, y2):
        s0, s1, s2 = (e0 >= 0.0), (e1 >= 0.0), (e2 >= 0.0)
        cross = ~((s0 == s1) & (s1 == s2))
        e0, e1, e2 = e0[cross], e1[cross], e2[cross]
        x0, x1, x2 = x0[cross], x1[cross], x2[cross]
        y0, y1, y2 = y0[cross], y1[cross], y2[cross]
        s0, s1, s2 = s0[cross], s1[cross], s2[cross]

        xa = np.where(s0 != s1, np.where(s0 != s2, x0, x1), x2)
        ya = np.where(s0 != s1, np.where(s0 != s2, y0, y1), y2)
        ea = np.where(s0 != s1, np.where(s0 != s2, e0, e1), e2)
        xb = np.where(s0 != s1, np.where(s0 != s2, x1, x2), x0)
        yb = np.where(s0 != s1, np.where(s0 != s2, y1, y2), y0)
        eb = np.where(s0 != s1, np.where(s0 != s2, e1, e2), e0)
        xc = np.where(s0 != s1, np.where(s0 != s2, x2, x0), x1)
        yc = np.where(s0 != s1, np.where(s0 != s2, y2, y0), y1)
        ec = np.where(s0 != s1, np.where(s0 != s2, e2, e0), e1)

        tb = ea / (ea - eb)
        tc = ea / (ea - ec)
        px1, py1 = xa + tb * (xb - xa), ya + tb * (yb - ya)
        px2, py2 = xa + tc * (xc - xa), ya + tc * (yc - ya)
        dx, dy = px2 - px1, py2 - py1
        dl = np.hypot(dx, dy)
        nz = dl > 1e-15
        dl, dx, dy = dl[nz], dx[nz], dy[nz]
        mx = 0.5 * (px1[nz] + px2[nz])
        my = 0.5 * (py1[nz] + py2[nz])
        p1 = mx * a1x + my * a1y
        p2 = mx * a2x + my * a2y
        p3 = mx * a3x + my * a3y
        gx = 2.0 * t1 * np.sin(p1) * a1x + 2.0 * t2 * np.sin(p2) * a2x + 2.0 * tp * np.sin(p3) * a3x
        gy = 2.0 * t1 * np.sin(p1) * a1y + 2.0 * t2 * np.sin(p2) * a2y + 2.0 * tp * np.sin(p3) * a3y
        gmag = np.hypot(gx, gy)
        return (
            float(np.sum(dl)),
            float(np.sum((dy ** 2) / dl)),
            float(np.sum((dx ** 2) / dl)),
            float(np.sum(dl / gmag)),
        )

    l1, ix1, iy1, d1 = process_triangles(
        EE[:-1, :-1], EE[1:, :-1], EE[1:, 1:],
        KX[:-1, :-1], KX[1:, :-1], KX[1:, 1:],
        KY[:-1, :-1], KY[1:, :-1], KY[1:, 1:],
    )
    l2, ix2, iy2, d2 = process_triangles(
        EE[:-1, :-1], EE[1:, 1:], EE[:-1, 1:],
        KX[:-1, :-1], KX[1:, 1:], KX[:-1, 1:],
        KY[:-1, :-1], KY[1:, 1:], KY[:-1, 1:],
    )
    L_fs = l1 + l2
    f1 = (ix1 + ix2) / L_fs
    f2 = (iy1 + iy2) / L_fs
    assert abs(f1 + f2 - 1.0) < 1e-12

    dos_per_spin_per_meV = (Adim / (4.0 * math.pi ** 2)) * (d1 + d2)
    dos_per_spin_SI = dos_per_spin_per_meV / (1e-3 * E_CHARGE)
    gamma_bare_mJ = (2.0 * math.pi ** 2 / 3.0) * (K_B ** 2) * N_A * dos_per_spin_SI * 1e3
    return {
        "Adim_A2": Adim,
        "a_eff_A": a_eff,
        "kF_iso_invA": kF_iso,
        "L_iso_invA": L_iso,
        "L_torus_invA": L_torus,
        "L_fs_invA": L_fs,
        "L_ratio_iso": L_fs / L_iso,
        "L_torus_ratio": L_torus / L_iso,
        "f1": f1,
        "f2": f2,
        "gamma_bare_mJ": gamma_bare_mJ,
    }


def run_theorem_1():
    print("=" * 78)
    print("THEOREM 1: 2D SPINON-FS LUTTINGER-ISOPERIMETRIC MIR BOUND & COOLING-RATE MODELS")
    print("=" * 78)

    kF_aeff_iso = math.sqrt(4.0 * math.pi / math.sqrt(3.0))
    lit_corr_factor = 1.5 * kF_aeff_iso
    dirac_over_mir = 4.0 / math.pi
    print(f"Exact isotropic 2D triangular half-filled k_F*a_eff = sqrt(4*pi/sqrt(3)) = {kF_aeff_iso:.6f}")
    print(f"Exact literature l_s overestimate factor (3/2)*k_F*a_eff                 = {lit_corr_factor:.6f}")
    print(f"Universal dirty U(1) Dirac (N_f=4) / MIR ratio = 4/pi                    = {dirac_over_mir:.6f}")
    assert abs(kF_aeff_iso - 2.693547374) < 1e-6
    assert abs(lit_corr_factor - 4.040321061) < 1e-6

    # Crystallographic parameters (see SOLUTION.md Sources):
    salts = [
        ("Cu2(CN)3",  16.092 * math.sin(math.radians(113.38)),  13.390, 8.581, 55.0, 55.0, 46.0, 12.0, 250.0),
        ("Ag2(CN)3",  15.055 * math.sin(math.radians(91.307)),  13.412, 8.703, 44.0, 44.0, 42.7, 10.0, 175.0),
        ("dmit(2b)",  0.5 * 37.07 * math.sin(math.radians(97.64)), 14.342, 6.315, 57.0, 40.0, 45.0, 19.9, 235.0),
        ("dmit(8b)",  0.5 * 37.07 * math.sin(math.radians(97.64)), 14.342, 6.315, 31.0, 36.0, 28.0, 19.9, 235.0),
        ("H-Cat",     0.5 * 29.43 * math.sin(math.radians(100.92)), 11.130, 8.360, 26.0, 26.0, 32.5, 58.8,  90.0),
    ]

    results = {}
    print("\nMaterial-by-material exact 2D Spinon-FS conductance thresholds [mW K^-2 cm^-1]:")
    header = f"{'Material':10s} {'d(A)':>6s} {'Adim':>6s} {'aeff':>5s} {'LFS/Liso':>8s} {'Ltor/Liso':>9s} {'MIR':>8s} {'ell=a':>8s} {'Dirac4':>8s} {'g_bare':>6s} {'vF/vJ':>6s}"
    print(header)
    for name, d_A, L1, L2, t1, t2, tp, g_exp, J_K in salts:
        g = exact_fs_geometry(L1, L2, t1, t2, tp, N=400)
        d_m = d_A * 1e-10
        Adim_m2 = g["Adim_A2"] * 1e-20
        aeff_m = g["a_eff_A"] * 1e-10
        k_mir = (math.pi * K_B ** 2 / (6.0 * HBAR * d_m)) * W_M_TO_MW_CM
        k_ell_a = k_mir * kF_aeff_iso
        k_dirac4 = (2.0 * K_B ** 2 / (3.0 * HBAR * d_m)) * W_M_TO_MW_CM
        L_fs_m = g["L_fs_invA"] * 1e10
        vF_gamma = (K_B ** 2 * N_A * Adim_m2 * L_fs_m) / (6.0 * HBAR * (g_exp * 1e-3))
        v_Ja = (K_B * J_K) * aeff_m / HBAR
        results[name] = {
            "d_A": d_A, "k_mir": k_mir, "k_ell_a": k_ell_a, "k_dirac4": k_dirac4,
            "vF_gamma": vF_gamma, "v_Ja": v_Ja, **g,
        }
        assert g["L_ratio_iso"] >= 1.0 - 1e-6, f"Isoperimetric inequality failed for {name}"
        print(f"{name:10s} {d_A:6.2f} {g['Adim_A2']:6.2f} {g['a_eff_A']:5.2f} "
              f"{g['L_ratio_iso']:8.4f} {g['L_torus_ratio']:9.4f} "
              f"{k_mir:8.5f} {k_ell_a:8.5f} {k_dirac4:8.5f} {g['gamma_bare_mJ']:6.2f} {vF_gamma/v_Ja:6.2f}")

    print("\nInferred exact 2D spinon coherence (k_F*l_tr and l_tr) from published kappa_0/T:")
    dmit = results["dmit(2b)"]
    hcat = results["H-Cat"]
    cucn = results["Cu2(CN)3"]
    agcn = results["Ag2(CN)3"]

    datasets = [
        ("dmit Yamashita 2010 Sample A",      dmit, 1.928),
        ("dmit Yamashita 2010 Sample B",      dmit, 1.095),
        ("dmit Yamashita 2020/22 #1 (-0.4)",  dmit, 0.200),
        ("dmit Yamashita 2020/22 #2 (-1.5)",  dmit, 0.140),
        ("dmit Bourgeois-Hope 2019 upper",    dmit, 0.020),
        ("dmit Yamashita 2022 #1 (-150) up",  dmit, 0.010),
        ("dmit Ni 2019 #2 upper (+1 sigma)",  dmit, 0.009),
        ("dmit Ni 2019 #2 central",           dmit, 0.004),
        ("H-Cat Shimozawa 2017 (T-fit)",      hcat, 0.600),
        ("H-Cat Shimozawa 2017 (T^2-fit)",    hcat, 1.100),
        ("Cu2(CN)3 Yamashita 2009 (extrap)",  cucn, 0.000),
    ]
    for label, salt, k0_mWcm in datasets:
        if k0_mWcm == 0.0:
            print(f"  {label:35s}: k0/T= 0.000 mW/K^2cm (activated Delta~0.46 K; excludes MIR >= {salt['k_mir']:.5f})")
            continue
        kFl = k0_mWcm / salt["k_mir"]
        l_tr_iso_A = kFl / salt["kF_iso_invA"]
        l_tr_tb_A = (2.0 * math.pi * kFl) / salt["L_fs_invA"]
        l_over_a = l_tr_iso_A / salt["a_eff_A"]
        print(f"  {label:35s}: k0/T={k0_mWcm:6.3f} mW/K^2cm -> kF*l={kFl:6.2f}, "
              f"l_iso={l_over_a:6.2f} a_eff ({l_tr_iso_A/10.0:6.2f} nm), l_TB={l_tr_tb_A/10.0:6.2f} nm")

    kFl_Ni_upper = 0.009 / dmit["k_mir"]
    l_Ni_upper_a = kFl_Ni_upper / kF_aeff_iso
    kFl_Ni_cent = 0.004 / dmit["k_mir"]
    kFl_BH = 0.020 / dmit["k_mir"]
    l_Y10A_nm = (1.928 / dmit["k_mir"]) / dmit["kF_iso_invA"] / 10.0
    l_Y10A_tb_nm = (2.0 * math.pi * (1.928 / dmit["k_mir"])) / dmit["L_fs_invA"] / 10.0
    l_Y22_1_nm = (0.200 / dmit["k_mir"]) / dmit["kF_iso_invA"] / 10.0
    l_Y22_1_tb_nm = (2.0 * math.pi * (0.200 / dmit["k_mir"])) / dmit["L_fs_invA"] / 10.0
    l_Ni_upper_nm = l_Ni_upper_a * dmit["a_eff_A"] / 10.0
    l_BH_upper_nm = (kFl_BH / dmit["kF_iso_invA"]) / 10.0
    l_Y22_fast_nm = ((0.010 / dmit["k_mir"]) / dmit["kF_iso_invA"]) / 10.0
    a_eff_dmit_nm = dmit["a_eff_A"] / 10.0
    lambda_F_dmit_nm = (2.0 * math.pi / dmit["kF_iso_invA"]) / 10.0

    assert l_Ni_upper_a < 0.66
    assert kFl_Ni_cent < 1.0
    assert kFl_BH < 4.0 and (kFl_BH / kF_aeff_iso) < 1.5
    assert abs(agcn["k_mir"] - 0.00629) < 0.0001
    assert abs(agcn["k_ell_a"] - 0.01694) < 0.0001

    # -------------------------------------------------------------------------
    # Cooling-Rate & Micrometre-Scale Disorder Models (dmit, arXiv:2205.10039)
    # -------------------------------------------------------------------------
    V_m_dmit = N_A * (3328e-30 / 4.0)  # 5.0104e-4 m^3/mol (5 K XRD, Kato 2022)
    beta_v_Y11 = (22.8e-3) / V_m_dmit
    beta_v_N19 = (17.1e-3) / V_m_dmit
    vD_Y11 = (K_B / HBAR) * ((2.0 * math.pi ** 2 / 5.0) * K_B / beta_v_Y11) ** (1.0 / 3.0)
    vD_N19 = (K_B / HBAR) * ((2.0 * math.pi ** 2 / 5.0) * K_B / beta_v_N19) ** (1.0 / 3.0)
    vD_DFT_SL = (3.0 ** (1.0 / 3.0)) * 680.0
    vD_DFT_CO = (3.0 ** (1.0 / 3.0)) * 760.0
    l_ph_A_vD = 3.0 * 5.75 / (beta_v_Y11 * vD_Y11) * 1e6     # um
    l_ph_A_v2100 = 3.0 * 5.75 / (beta_v_Y11 * 2100.0) * 1e6  # um

    # (i) Simple isotropic series-scattering (Matthiessen) picture
    L_ph_Ni_nm = 5880.0
    L_ph_Y22_slow_nm = 39000.0   # Yamashita 2022 (arXiv:2205.10039) Fig. 4, #1 (-0.4 K/h) at ~0.2 K
    L_ph_Y22_fast_nm = 8000.0    # Yamashita 2022 (arXiv:2205.10039) Fig. 4, #1 (-150 K/h) at ~0.2 K
    supp_A_matth = (1.0 - 1.0 / (1.0 + l_Y10A_nm / L_ph_Ni_nm)) * 100.0
    supp_1_matth = (1.0 - 1.0 / (1.0 + l_Y22_1_nm / L_ph_Y22_fast_nm)) * 100.0
    l_scatt_req_nm = 1.0 / (1.0 / l_Ni_upper_nm - 1.0 / l_Y10A_nm)

    print("\nDmit Cooling-Rate Audit — (i) Simple Isotropic Matthiessen Picture (Excluded):")
    print(f"  Molar volume V_m (5K XRD) = {V_m_dmit:.5e} m^3/mol")
    print(f"  Debye v_D (beta_C=22.8) = {vD_Y11:.1f} m/s; (beta_C=17.1 unscaled Ni 2019; 1.36x=23.3) = {vD_N19:.1f} m/s")
    print(f"  Fujiyama 2025 DFT 3^(1/3)*<v>: EtMe3Sb = {vD_DFT_SL:.1f} m/s, Et2Me2Sb = {vD_DFT_CO:.1f} m/s")
    print(f"  Sample A (beta_k=5.75 W/K^4m): l_ph(v_D=1390) = {l_ph_A_vD:.1f} um, l_ph(v=2100) = {l_ph_A_v2100:.1f} um (Casimir 252 um)")
    print(f"  Y10A l_tr = {l_Y10A_nm:.2f} nm (TB: {l_Y10A_tb_nm:.2f} nm) vs Ni l_ph = {L_ph_Ni_nm:.0f} nm ({L_ph_Ni_nm/l_Y10A_nm:.1f}x) -> Matthiessen drop = {supp_A_matth:.2f}%")
    print(f"  Y22 #1 (-0.4 K/h) l_tr = {l_Y22_1_nm:.2f} nm (TB: {l_Y22_1_tb_nm:.2f} nm) vs rapid (-150 K/h) l_ph ~ {L_ph_Y22_fast_nm:.0f} nm ({L_ph_Y22_fast_nm/l_Y22_1_nm:.0f}x) -> Matthiessen drop = {supp_1_matth:.2f}%")
    print(f"  Simple Matthiessen scatterer spacing required to reach Ni (+1sig): L_scatt <= {l_scatt_req_nm:.3f} nm ({l_scatt_req_nm/a_eff_dmit_nm:.2f} a_eff)")
    assert abs(supp_A_matth - 1.68) < 0.02 and supp_1_matth < 0.15 and l_scatt_req_nm < 0.50

    # (ii) Mechanism A: Spinon-selective planar barriers (Landauer / Kapitza thermal resistance)
    # Exact 2D Sharvin conductance G_Sh^sp/(A*T) = kB^2 * kF / (3*hbar*d) vs bulk kappa_bulk/T = (pi*kB^2/(6*hbar*d))*kF*l0
    # => ratio kappa_bulk / (G_Sh/A) = (pi/2) * l0  ==>  1/l_eff^sp = 1/l0 + (pi/(2*L_dom))*(1 - t_s)/t_s
    # Exact 3D Debye Sharvin conductance G_Sh^ph/A = (1/4)*C_ph*v_D vs bulk kappa_bulk^ph = (1/3)*C_ph*v_D*l_ph0
    # => ratio kappa_bulk^ph / (G_Sh^ph/A) = (4/3)*l_ph0  ==>  1/l_eff^ph = 1/l_ph0 + (4/(3*L_dom))*(1 - t_ph)/t_ph
    d_dmit_m = dmit["d_A"] * 1e-10
    kF_dmit_m = dmit["kF_iso_invA"] * 1e10
    G_Sh_sp_per_AT = (K_B ** 2 * kF_dmit_m) / (3.0 * HBAR * d_dmit_m)
    k_bulk_1m = (math.pi * K_B ** 2 / (6.0 * HBAR * d_dmit_m)) * kF_dmit_m * 1.0
    assert abs((k_bulk_1m / G_Sh_sp_per_AT) - 0.5 * math.pi) < 1e-12

    lam_ph_03_vD = H_PLANCK * vD_Y11 / (3.83 * K_B * 0.3) * 1e9  # nm
    lam_ph_02_vD = H_PLANCK * vD_Y11 / (3.83 * K_B * 0.2) * 1e9  # nm
    lam_ph_02_v21 = H_PLANCK * 2100.0 / (3.83 * K_B * 0.2) * 1e9  # nm

    print("\nDmit Cooling-Rate Audit — (ii) Mechanism A: Spinon-Selective Planar Barriers (Landauer-Kapitza):")
    print(f"  Wavelength scale separation: spinon lambda_F = {lambda_F_dmit_nm:.2f} nm vs Debye phonon lambda_ph = {lam_ph_03_vD:.1f} nm (0.3 K) to {lam_ph_02_vD:.1f} nm (0.2 K; {lam_ph_02_v21:.1f} nm at v=2100 m/s)")
    barrier_cases = [
        ("Y10A -> Ni(+1sig), Casimir 150->5.88 um", l_Y10A_nm, l_Ni_upper_nm, 150000.0, L_ph_Ni_nm),
        ("Y10A -> BH(upper), Casimir 120->4.00 um", l_Y10A_nm, l_BH_upper_nm, 120000.0, 4000.0),
        ("Y22 #1 (-0.4 -> -150 K/h), 39->8.0 um",   l_Y22_1_nm, l_Y22_fast_nm, L_ph_Y22_slow_nm, L_ph_Y22_fast_nm),
    ]
    for label, l0_sp, leff_sp, l0_ph, leff_ph in barrier_cases:
        l_bar_sp = 1.0 / (1.0 / leff_sp - 1.0 / l0_sp)
        l_bar_ph = 1.0 / (1.0 / leff_ph - 1.0 / l0_ph)
        sel_ratio = (3.0 * math.pi / 8.0) * (l_bar_sp / l_bar_ph)
        L_dom_dmm = (4.0 / 3.0) * l_bar_ph
        t_s_dmm = sel_ratio / (1.0 + sel_ratio)
        ratio_at_lph = (2.0 * leff_ph / math.pi) / l_bar_sp
        t_s_at_lph = 1.0 / (1.0 + ratio_at_lph)
        dR_geom = (2.0 / math.pi) * (a_eff_dmit_nm / l_bar_sp)
        t_el_coh = math.sqrt(t_s_dmm)
        dR_coh = (a_eff_dmit_nm / L_dom_dmm) * ((1.0 - t_el_coh) / t_el_coh)
        print(f"  {label}:")
        print(f"    l_bar^sp = {l_bar_sp:.3f} nm, l_bar^ph = {l_bar_ph/1e3:.2f} um -> L_dom-independent selectivity <= {sel_ratio:.3e} ({1.0/sel_ratio:.0f}x)")
        print(f"    At t_ph=0.5 (L_dom={L_dom_dmm/1e3:.2f} um): t_s <= {t_s_dmm:.3e} | At L_dom=l_ph ({leff_ph/1e3:.2f} um): t_s <= {t_s_at_lph:.3e}")
        print(f"    High-T rho(T) jump: open crack (t_el=t_s) = +{dR_geom*100:.1f}% (L_dom-indep); coherent slip (t_el=sqrt(t_s)) = +{dR_coh*100:.2f}%")
        assert sel_ratio < 3e-4 and dR_coh < 0.02

    # (iii) Mechanism B: Non-conducting domains (2D & 3D Bruggeman EMT & percolation)
    # Note: Existing inter-laboratory calorimetry (Ni 2019 vs Yamashita 2011) does NOT bound
    # a cooling-induced gapped fraction f_nc: Ni et al. (arXiv:1904.10395) show their entire
    # C/T curve (gamma=14.9, beta=17.1) collapses onto Yamashita 2011 (gamma=19.9, beta=24.1)
    # upon scaling by 1.36x (sample-mass uncertainty on 0.4 +- 0.1 mg) and cooled their
    # transport crystals slowly over 2 days (~-6 K/h).
    print("\nDmit Cooling-Rate Audit — (iii) Mechanism B: Non-Conducting Domains (2D/3D Bruggeman EMT):")
    print("  [Percolation thresholds f_c required to extinguish kappa_0/T -> 0; no current calorimetry bound on cooling-induced f_nc]")
    for eta in [1.0, 2.0, 5.0, 10.0, 50.0, 100.0]:
        M_eta = ((1.0 + eta) ** 2) / (2.0 * eta)
        fc_2d = (4.0 * eta) / (1.0 + 6.0 * eta + eta ** 2)

        def bruggeman_2d_y(f_nc):
            A = f_nc * M_eta / (2.0 * (1.0 - f_nc))
            return max(0.0, (1.0 - A) / (1.0 + A))

        # Verify self-consistency residual (1-f)*2*(1-y)/(1+y) - f*M = 0 below threshold
        f_mid = 0.5 * fc_2d
        y_mid = bruggeman_2d_y(f_mid)
        resid = (1.0 - f_mid) * 2.0 * (1.0 - y_mid) / (1.0 + y_mid) - f_mid * M_eta
        assert abs(resid) < 1e-13
        assert abs(bruggeman_2d_y(fc_2d)) < 1e-14
        print(f"  2D ellipse aspect ratio eta={eta:5.1f}: depolarization M={M_eta:5.2f}, f_c={fc_2d*100:5.2f}%, kappa_eff/kappa_c(f=f_c/2) = {y_mid*100:5.1f}%")

    fc_3d = 2.0 / 3.0
    y_3d_mid = max(0.0, 1.0 - 1.5 * (0.5 * fc_3d))
    assert abs(y_3d_mid - 0.5) < 1e-14
    print(f"  3D isotropic spheres:                       f_c={fc_3d*100:5.2f}%, kappa_eff/kappa_c(f=f_c/2) = {y_3d_mid*100:5.1f}%")
    print(f"  Ni 2019 whole-curve mass scaling check: 1.36 * (gamma=14.9, beta=17.1) = ({1.36*14.9:.2f}, {1.36*17.1:.2f}) vs Y11 (19.9, 24.1)")
    # Verify composite Wilson ratio & high-field C(T,B) drop if f_nc = 50% are equal-gamma RS domains in SFS host (R_W^SFS = 1)
    li2_m3 = polylog_neg3(2.0)
    RW_RS_0 = (8.0 * math.pi ** 2 * math.log(2.0)) / (-9.0 * li2_m3)
    RW_mix_50 = 0.5 * 1.0 + 0.5 * RW_RS_0
    min_C_drop_mix_50 = 0.5 * (1.0 - (math.pi ** 2) / (-6.0 * li2_m3)) * 100.0
    print(f"  50/50 SFS (R_W=1) + gapless RS (R_W>=3.1355, equal gamma): R_W^mix >= {RW_mix_50:.4f}, high-B C drop >= {min_C_drop_mix_50:.2f}%")
    assert abs(RW_mix_50 - 2.0678) < 1e-3 and abs(min_C_drop_mix_50 - 7.59) < 0.05
    return results


def run_theorem_2():
    print("\n" + "=" * 78)
    print("THEOREM 2: RANDOM-SINGLET WILSON-RATIO BOUND, EQUALITY, COUNTEREXAMPLE & B-DROP")
    print("=" * 78)

    def f_ker(x):
        e = math.exp(-x)
        return 2.0 * e / (1.0 + 3.0 * e)

    def g_ker(x):
        e = math.exp(-x)
        return 3.0 * (x ** 2) * e / (1.0 + 3.0 * e) ** 2

    def rw_from_rho(rho_fn, xmax=200.0):
        num, _ = integrate.quad(lambda x: rho_fn(x) * f_ker(x), 0.0, xmax, epsabs=1e-13, epsrel=1e-13, limit=250)
        den, _ = integrate.quad(lambda x: rho_fn(x) * g_ker(x), 0.0, xmax, epsabs=1e-13, epsrel=1e-13, limit=250)
        return (4.0 * math.pi ** 2 / 3.0) * num / den, num, den

    # 1. Exact closed-form integrals & equality for constant rho(J) = const > 0
    RW_num, I_chi_0, I_C_0 = rw_from_rho(lambda x: 1.0, xmax=np.inf)
    li2_m3 = polylog_neg3(2.0)
    I_C_analytic = -2.0 * li2_m3
    I_chi_analytic = (4.0 / 3.0) * math.log(2.0)
    RW_min = (8.0 * math.pi ** 2 * math.log(2.0)) / (-9.0 * li2_m3)

    print(f"I_C(0)      = {I_C_0:.12f}  |  -2*Li_2(-3)           = {I_C_analytic:.12f}")
    print(f"I_chi(0)    = {I_chi_0:.12f}  |  (4/3)*ln(2)           = {I_chi_analytic:.12f}")
    print(f"R_W^RS(0)   = {RW_num:.12f}  |  8*pi^2*ln2/(-9Li2(-3))= {RW_min:.12f}  [EXACT EQUALITY for constant rho(J)]")
    assert abs(I_C_0 - I_C_analytic) < 1e-11
    assert abs(I_chi_0 - I_chi_analytic) < 1e-12
    assert abs(RW_num - RW_min) < 1e-11

    for T_test in [0.1, 1.0, 10.0]:
        rw_c, _, _ = rw_from_rho(lambda x, c=2.7: c, xmax=np.inf)
        assert abs(rw_c - RW_min) < 1e-11

    # 2. Verify strict monotonicity of step function R_W^step(y) > R_W^RS(0) for all finite y > 0
    ys = np.logspace(-4, math.log10(50.0), 400)
    max_diff = -np.inf
    min_R_step = np.inf
    for y in ys:
        Ny, _ = integrate.quad(f_ker, 0.0, y, epsabs=1e-13, epsrel=1e-13)
        Dy, _ = integrate.quad(g_ker, 0.0, y, epsabs=1e-13, epsrel=1e-13)
        Ry = (4.0 * math.pi ** 2 / 3.0) * Ny / Dy
        ry = (8.0 * math.pi ** 2 / 9.0) * (1.0 + 3.0 * math.exp(-y)) / (y ** 2)
        max_diff = max(max_diff, ry - Ry)
        min_R_step = min(min_R_step, Ry)
    print(f"Choquet step check (y in [1e-4, 50]): max[r(y)-R_step(y)] = {max_diff:.6f} < 0, min R_step = {min_R_step:.10f} >= {RW_min:.10f}")
    assert max_diff < -1.0
    assert min_R_step >= RW_min - 1e-10

    rw_exp, _, _ = rw_from_rho(lambda x: math.exp(-0.1 * x), xmax=200.0)
    rw_step10, _, _ = rw_from_rho(lambda x: 1.0 if x <= 10.0 else 0.0, xmax=10.0)
    print(f"Strict inequality examples (non-constant non-increasing): exp(-0.1x) -> {rw_exp:.6f}; step(y=10) -> {rw_step10:.6f} > {RW_min:.6f}")
    assert rw_exp > RW_min + 0.1 and rw_step10 > RW_min + 1e-3

    # 3. Finite-T non-monotone counterexample + universal T -> 0+ limit
    print("\nPart (b) Non-monotone counterexample at finite T > 0 & universal T -> 0+ limit:")
    rw_bump, _, _ = rw_from_rho(
        lambda x: 1.0 + (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * (x - 5.0) ** 2),
        xmax=200.0,
    )
    print(f"  Gaussian bump counterexample rho(x)=1+(1/sqrt(2pi))exp(-(x-5)^2/2): R_W = {rw_bump:.6f} (~2.83 < {RW_min:.4f})")
    assert abs(rw_bump - 2.829682) < 1e-5 and rw_bump < RW_min

    r_vals = {x0: (8.0 * math.pi ** 2 / 9.0) * (1.0 + 3.0 * math.exp(-x0)) / (x0 ** 2) for x0 in [5.0, 10.0, 20.0]}
    print("  Pointwise ratio r(x0) = (8*pi^2/9)*(1+3e^-x0)/x0^2 -> 0: " +
          ", ".join(f"r({x0:.0f})={v:.4f}" for x0, v in r_vals.items()))
    assert r_vals[20.0] < 0.025

    print("  Temperature evolution for fixed rho(J) = 1 + (1/sqrt(2pi))exp(-(J-5 K)^2/(2 K^2)):")
    min_rw_scan = np.inf
    for T in [0.01, 0.05, 0.10, 0.20, 0.50, 1.00, 1.20, 1.50, 2.00, 5.00]:
        rw_T, chi_T, ct_T = rw_from_rho(
            lambda x, T=T: 1.0 + (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * (T * x - 5.0) ** 2),
            xmax=300.0,
        )
        min_rw_scan = min(min_rw_scan, rw_T)
        print(f"    T={T:4.2f} K: R_W(T)={rw_T:.6f}, (C/T)/gamma_0={ct_T/I_C_0:.4f}, chi/chi_0={chi_T/I_chi_0:.4f}")
        if T == 0.01:
            assert abs(rw_T - RW_min) < 1e-6, "Must converge to 3.135529 as T -> 0+"
    assert min_rw_scan < 2.82

    # 4. Exact closed-form polylogarithm formula for R_W^RS(alpha), 0 <= alpha < 1
    print("\nExact power-law R_W^RS(alpha) = [8*pi^2 / (9*(1-a)*(2-a))] * Li_{1-a}(-3)/Li_{2-a}(-3):")
    prev_rw = 0.0
    for alpha in [0.0, 0.1, 0.2, 0.3, 0.5, 0.7]:
        ic_num, _ = integrate.quad(
            lambda x: x ** (-alpha) * 3.0 * x ** 2 * np.exp(-x) / (1.0 + 3.0 * np.exp(-x)) ** 2,
            0.0, np.inf, epsabs=1e-11, epsrel=1e-11,
        )
        ichi_num, _ = integrate.quad(
            lambda x: x ** (-alpha) * 2.0 * np.exp(-x) / (1.0 + 3.0 * np.exp(-x)),
            0.0, np.inf, epsabs=1e-11, epsrel=1e-11,
        )
        rw_num_a = (4.0 * math.pi ** 2 / 3.0) * ichi_num / ic_num
        rw_poly = (8.0 * math.pi ** 2 / (9.0 * (1.0 - alpha) * (2.0 - alpha))) * (
            polylog_neg3(1.0 - alpha) / polylog_neg3(2.0 - alpha)
        )
        err = abs(rw_num_a - rw_poly)
        print(f"  alpha={alpha:.1f}: I_C={ic_num:.6f}, I_chi={ichi_num:.6f}, R_W={rw_poly:.6f} (|err|={err:.2e})")
        assert err < 1e-9
        assert rw_poly > prev_rw
        prev_rw = rw_poly

    # 5. Exact closed-form DM dimer susceptibility verified vs 4x4 matrix diagonalization + R_W strengthening
    sx = 0.5 * np.array([[0, 1], [1, 0]], dtype=complex)
    sy = 0.5 * np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = 0.5 * np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    S1 = [np.kron(s, I2) for s in (sx, sy, sz)]
    S2 = [np.kron(I2, s) for s in (sx, sy, sz)]
    S1dS2 = sum(S1[a] @ S2[a] for a in range(3))
    S1xS2z = S1[0] @ S2[1] - S1[1] @ S2[0]
    Stot = [S1[a] + S2[a] for a in range(3)]

    def chi_dm_analytic(J, D, T=1.0):
        R = math.hypot(J, D)
        epm = 0.5 * (J + R)
        eu = R
        Z = 1.0 + 2.0 * math.exp(-epm / T) + math.exp(-eu / T)
        chi_par = (2.0 * math.exp(-epm / T)) / (T * Z)
        if abs(D) < 1e-12 * J:
            chi_perp = chi_par
        else:
            t1 = ((1.0 - math.exp(-epm / T)) / (0.5 * (R + J))) * ((R - J) / (2.0 * R))
            t2 = ((math.exp(-epm / T) - math.exp(-eu / T)) / (0.5 * (R - J))) * ((R + J) / (2.0 * R))
            chi_perp = (2.0 / Z) * (t1 + t2)
        return chi_par, chi_perp, (chi_par + 2.0 * chi_perp) / 3.0

    max_dm_err = 0.0
    for J_t, D_t in [(2.3, 0.4), (0.7, 0.5), (5.0, 0.075)]:
        cp_a, cx_a, _ = chi_dm_analytic(J_t, D_t, 1.0)
        eps = 1e-6
        for axis, val_a in [(2, cp_a), (0, cx_a)]:
            Ms = []
            for sgn in (+1.0, -1.0):
                H = J_t * S1dS2 + D_t * S1xS2z - (sgn * eps) * Stot[axis]
                ev, vc = np.linalg.eigh(H)
                ev -= ev[0]
                w = np.exp(-ev)
                Ms.append(float(np.real(np.sum(w * np.diag(vc.conj().T @ Stot[axis] @ vc))) / np.sum(w)))
            max_dm_err = max(max_dm_err, abs(val_a - (Ms[0] - Ms[1]) / (2.0 * eps)))
    print(f"\nExact 4x4 DM Van Vleck susceptibility verification: max |err| = {max_dm_err:.2e}")
    assert max_dm_err < 1e-9

    print("DM strengthening of R_W^RS(alpha, delta=|D|/J) [Lambda/T = 200]:")
    u_dm = np.linspace(-16.0, math.log(200.0), 4000)
    x_dm = np.exp(u_dm)
    du_dm = u_dm[1] - u_dm[0]
    for alpha in [0.0, 0.2, 0.5]:
        row = f"  alpha={alpha:.1f}:"
        prev = 0.0
        for delta in [0.0, 0.015, 0.05, 0.15]:
            R_vec = x_dm * math.hypot(1.0, delta)
            epm = 0.5 * (x_dm + R_vec)
            eu = R_vec
            Z = 1.0 + 2.0 * np.exp(-epm) + np.exp(-eu)
            e1 = (2.0 * epm * np.exp(-epm) + eu * np.exp(-eu)) / Z
            e2 = (2.0 * (epm ** 2) * np.exp(-epm) + (eu ** 2) * np.exp(-eu)) / Z
            c_vec = e2 - e1 ** 2
            chi_par = 2.0 * np.exp(-epm) / Z
            if delta == 0.0:
                chi_iso = chi_par
            else:
                t1 = ((1.0 - np.exp(-epm)) / (0.5 * (R_vec + x_dm))) * ((R_vec - x_dm) / (2.0 * R_vec))
                t2 = ((np.exp(-epm) - np.exp(-eu)) / (0.5 * (R_vec - x_dm))) * ((R_vec + x_dm) / (2.0 * R_vec))
                chi_perp = (2.0 / Z) * (t1 + t2)
                chi_iso = (chi_par + 2.0 * chi_perp) / 3.0
            w_int = (x_dm ** (1.0 - alpha)) * du_dm
            rw_val = (4.0 * math.pi ** 2 / 3.0) * float(np.sum(w_int * chi_iso)) / float(np.sum(w_int * c_vec))
            assert rw_val >= prev - 1e-6, "DM must increase R_W"
            assert rw_val >= RW_min - 1e-4
            prev = rw_val
            row += f"  d={delta:.3f}:{rw_val:.4f}"
        print(row)

    # 6. Higher-spin AFM pairs, FM pairs, and 4-spin frustrated clusters
    print("\nCluster generalizations (alpha=0):")
    for S in [0.5, 1.0, 1.5, 2.0]:
        Js = np.arange(0, int(round(2 * S)) + 1, dtype=float)
        Es = 0.5 * (Js * (Js + 1.0) - 2.0 * S * (S + 1.0))
        Es -= np.min(Es)
        mult = 2.0 * Js + 1.0
        mz2 = Js * (Js + 1.0) * (2.0 * Js + 1.0) / 3.0
        ic, _ = integrate.quad(
            lambda x: x ** 2 * (
                np.sum(mult * np.exp(-x * Es) * Es ** 2) / np.sum(mult * np.exp(-x * Es))
                - (np.sum(mult * np.exp(-x * Es) * Es) / np.sum(mult * np.exp(-x * Es))) ** 2
            ),
            0.0, np.inf, epsabs=1e-11, epsrel=1e-11,
        )
        ichi, _ = integrate.quad(
            lambda x: np.sum(mz2 * np.exp(-x * Es)) / np.sum(mult * np.exp(-x * Es)),
            0.0, np.inf, epsabs=1e-11, epsrel=1e-11,
        )
        rw_s = (4.0 * math.pi ** 2 / 3.0) * ichi / ic
        print(f"  AFM pair S={S:.1f}: R_W(0) = {rw_s:.6f}")
        assert rw_s >= RW_min - 1e-6

    xs_fm = np.logspace(-2, 2, 4000)
    r_fm = (8.0 * math.pi ** 2 / 9.0) * (3.0 + np.exp(-xs_fm)) / (xs_fm ** 2 * np.exp(-xs_fm))
    r_fm_min = float(np.min(r_fm))
    print(f"  FM pair S=0.5: pointwise global min r_FM(x) = {r_fm_min:.4f} (>> {RW_min:.4f})")
    assert r_fm_min > 50.0

    for r_diag in [0.0, 0.5, 0.8, 1.0]:
        states = [(0, 0, 0), (1, 0, 1), (0, 1, 1), (1, 1, 0), (1, 1, 1), (1, 1, 2)]
        Es = np.array([
            0.5 * (St * (St + 1) - SA * (SA + 1) - SB * (SB + 1))
            + 0.5 * r_diag * (SA * (SA + 1) + SB * (SB + 1) - 3.0)
            for SA, SB, St in states
        ])
        Es -= np.min(Es)
        mult = np.array([2 * St + 1 for _, _, St in states], dtype=float)
        mz2 = np.array([St * (St + 1) * (2 * St + 1) / 3.0 for _, _, St in states], dtype=float)
        ic, _ = integrate.quad(
            lambda x: x ** 2 * (
                np.sum(mult * np.exp(-x * Es) * Es ** 2) / np.sum(mult * np.exp(-x * Es))
                - (np.sum(mult * np.exp(-x * Es) * Es) / np.sum(mult * np.exp(-x * Es))) ** 2
            ),
            0.0, np.inf, epsabs=1e-11, epsrel=1e-11,
        )
        ichi, _ = integrate.quad(
            lambda x: np.sum(mz2 * np.exp(-x * Es)) / np.sum(mult * np.exp(-x * Es)),
            0.0, np.inf, epsabs=1e-11, epsrel=1e-11,
        )
        rw_4 = (4.0 * math.pi ** 2 / 3.0) * ichi / ic
        print(f"  4-spin AFM square (J2/J1={r_diag:.1f}): E(S=0)={np.sort(Es[mult==1])}, R_W(0)={rw_4:.4f}")

    # 7. Exact high-field suppression C_RS(T, B)/C_RS(T, 0)
    C_hiB_limit = (math.pi ** 2) / (-6.0 * li2_m3)
    M_chord_ratio = 3.0 / (4.0 * math.log(2.0))
    print(f"\nExact high-field limit (alpha=0, D=0): lim_{{B/T->inf}} C(T,B)/C(T,0) = pi^2/(-6*Li_2(-3)) = {C_hiB_limit:.8f} ({(1-C_hiB_limit)*100:.2f}% drop)")
    print(f"Exact high-field chord/zero-field susceptibility ratio (alpha=0): (M/B)/chi(0) = 3/(4*ln2) = {M_chord_ratio:.6f}")
    assert abs(C_hiB_limit - 0.84817722) < 1e-6

    # Clustered z = 6*s^2 Gauss-Legendre quadrature on s in [0, 1] (exploits exact D <-> -D
    # symmetry under spin exchange P_12; resolves narrow avoided-crossing peak at |z| ~ 1/(delta*b)).
    gl_x, gl_w = np.polynomial.legendre.leggauss(48)
    s_nodes = 0.5 * (gl_x + 1.0)
    ds_weights = 0.5 * gl_w
    z_nodes = 6.0 * (s_nodes ** 2)
    z_weights = math.sqrt(2.0 / math.pi) * np.exp(-0.5 * z_nodes ** 2) * (12.0 * s_nodes) * ds_weights

    def C_RS_batched_multi(alpha_list, delta, b, cos_theta=0.0):
        u1 = np.linspace(-13.0, math.log(max(b + 80.0, 100.0)), 450)
        xg = np.exp(u1)
        if b > 2.0:
            xp = np.linspace(max(1e-4, b - 20.0 * (1.0 + delta * b)), b + 20.0 * (1.0 + delta * b), 320)
            xg = np.unique(np.concatenate([xg, xp]))
        if delta == 0.0:
            ev = np.stack([np.zeros_like(xg), xg - b, xg, xg + b], axis=-1)
            ev -= np.min(ev, axis=-1, keepdims=True)
            w = np.exp(-ev)
            Z = np.sum(w, axis=-1)
            e1 = np.sum(ev * w, axis=-1) / Z
            e2 = np.sum((ev ** 2) * w, axis=-1) / Z
            c_vals = e2 - e1 ** 2
        else:
            sin_theta = math.sqrt(max(0.0, 1.0 - cos_theta ** 2))
            B_op = sin_theta * Stot[0] + cos_theta * Stot[2]
            base = xg[:, None, None] * S1dS2[None, :, :] - b * B_op[None, :, :]
            c_vals = np.zeros_like(xg)
            for zn, wn in zip(z_nodes, z_weights):
                H_batch = base + (zn * delta * xg)[:, None, None] * S1xS2z[None, :, :]
                ev = np.linalg.eigvalsh(H_batch)
                ev -= ev[:, :1]
                w = np.exp(-ev)
                Z = np.sum(w, axis=-1)
                e1 = np.sum(ev * w, axis=-1) / Z
                e2 = np.sum((ev ** 2) * w, axis=-1) / Z
                c_vals += wn * (e2 - e1 ** 2)
        return [float(np.trapezoid((xg ** (-a)) * c_vals, xg)) for a in alpha_list]

    alphas_hiB = [0.0, 0.2, 0.5]
    b_list = [10.75, 13.43, 18.81, 37.62]
    print("\nExact finite-field suppression C_RS(T,B)/C_RS(T,0) [B perp D; b = g*muB*B/(kB*T)]:")
    dm_cache = {}
    for delta in [0.0, 0.015, 0.15]:
        c0_vec = C_RS_batched_multi(alphas_hiB, delta, 0.0, cos_theta=0.0)
        cb_map = {b: C_RS_batched_multi(alphas_hiB, delta, b, cos_theta=0.0) for b in b_list}
        dm_cache[delta] = (c0_vec, cb_map)
    for idx, alpha in enumerate(alphas_hiB):
        for delta in [0.0, 0.015, 0.15]:
            c0 = dm_cache[delta][0][idx]
            cb_map = dm_cache[delta][1]
            parts = [f"b={b:5.2f}:{cb_map[b][idx]/c0:.4f}" for b in b_list]
            print(f"  alpha={alpha:.1f}, sigma_D/J={delta:.3f}: " + "  ".join(parts))
            if alpha == 0.0 and delta == 0.0:
                assert abs(cb_map[37.62][idx] / c0 - C_hiB_limit) < 1e-3

    # Field-orientation audit for Gaussian DM (delta=0.15, b=37.62): B perp D vs B || D vs 3D powder average
    c0_dm15 = dm_cache[0.15][0]
    cb_perp_dm15 = dm_cache[0.15][1][37.62]
    cb_par_dm15 = C_RS_batched_multi(alphas_hiB, 0.15, 37.62, cos_theta=1.0)
    mu_x, mu_w = np.polynomial.legendre.leggauss(8)
    cb_pow_dm15 = np.zeros(len(alphas_hiB))
    for mu_val, w_mu in zip(0.5 * (mu_x + 1.0), 0.5 * mu_w):
        cb_pow_dm15 += w_mu * np.array(C_RS_batched_multi(alphas_hiB, 0.15, 37.62, cos_theta=float(mu_val)))
    print("  DM orientation check (sigma_D/J=0.15, b=37.62):")
    for idx, alpha in enumerate(alphas_hiB):
        r_perp = cb_perp_dm15[idx] / c0_dm15[idx]
        r_par = cb_par_dm15[idx] / c0_dm15[idx]
        r_pow = cb_pow_dm15[idx] / c0_dm15[idx]
        print(f"    alpha={alpha:.1f}: B_perp_D={r_perp:.4f}, 3D_powder={r_pow:.4f}, B||D={r_par:.4f}")
        assert r_perp < r_pow < r_par

    # 8. Experimental Wilson ratios & minimum non-RS fractions (valid under Thm 2(a) or Thm 2(b) T->0+ limit)
    print("\nExperimental Wilson ratios R_W^exp and minimum non-RS fraction f_nonRS >= 1 - R_W^exp / 3.135529")
    print("[Valid for non-increasing rho(J) at measurement T, or in the T -> 0+ limit for rho(0+) in (0, inf)]:")
    exp_cases = [
        ("Cu2(CN)3 (gamma=12, chi=2.9e-4)",             12.0, 2.9e-4, 2.006),
        ("Cu2(CN)3 (gamma=15, chi=2.9e-4)",             15.0, 2.9e-4, 2.006),
        ("Ag2(CN)3 (gamma=10, chi=2.0e-4)",             10.0, 2.0e-4, 2.006),
        ("Ag2(CN)3 (gamma=10, chi=2.5e-4)",             10.0, 2.5e-4, 2.006),
        ("Ag2(CN)3 (gamma=10, chi=3.0e-4)",             10.0, 3.0e-4, 2.006),
        ("dmit SQUID (Y11 g=19.9, chi=4.5e-4)",         19.9, 4.5e-4, 2.043),
        ("dmit SQUID (N19 unscaled g=14.9, chi=4.5e-4)",14.9, 4.5e-4, 2.043),
        ("dmit torque (Y11 g=19.9, chi=8.0e-4)",        19.9, 8.0e-4, 2.043),
        ("dmit torque (N19 unscaled g=14.9, chi=8.0e-4)",14.9, 8.0e-4, 2.043),
        ("H-Cat (gamma=58.8, chi=12.0e-4)",             58.8, 12.0e-4, 2.005),
    ]
    for label, gam_mJ, chi_emu, g_val in exp_cases:
        rw_exp = (4.0 * math.pi ** 2 * K_B ** 2 / (3.0 * (g_val * MU_B) ** 2)) * ((EMU_TO_SI * chi_emu) / (gam_mJ * 1e-3))
        f_min = max(0.0, 1.0 - rw_exp / RW_min)
        print(f"  {label:46s} (g={g_val:.3f}): R_W={rw_exp:5.3f} -> f_nonRS >= {f_min*100:5.1f}%")
    return RW_min


def run_theorem_3():
    print("\n" + "=" * 78)
    print("THEOREM 3: ZEEMAN GAP-CLOSING & IMPURITY-ENTROPY AUDIT OF GAPPED VBS / Z2 STATES")
    print("=" * 78)

    g_et = 2.006
    gmuB_kB = g_et * MU_B / K_B  # 1.34746 K/T
    print(f"Using ESR g = {g_et:.3f} (Miksch 2021 / Pal 2025): g*mu_B/k_B = {gmuB_kB:.5f} K/T")

    gap_cases = [
        ("Cu2(CN)3 Miksch 2021 Arrhenius", 7.3,  8.0),
        ("Cu2(CN)3 Miksch 2021 Bulaevskii", 12.1, 8.0),
        ("Ag2(CN)3 Pal 2025 ESR fit",      10.0, 14.0),
    ]
    for label, D_esr, B_max in gap_cases:
        Bc_vbs = D_esr / gmuB_kB
        Bc_z2 = 2.0 * D_esr / gmuB_kB
        DZ_max = gmuB_kB * B_max
        print(f"  {label:32s}: Delta_ESR={D_esr:4.1f} K | B_c^VBS={Bc_vbs:5.2f} T, B_c^Z2={Bc_z2:5.2f} T | B_max={B_max:4.1f} T (g*muB*B_max/kB={DZ_max:5.2f} K)")

    print("\nExact low-field quadratic Maxwell estimate Delta(C/T) = (1/2)*B^2*chi''(T) [mJ/(mol K^2)]:")
    for label, A_emu, Delta, T_list, B_eval in [
        ("Cu2(CN)3 Miksch Arr (A=1.02e-3, D=7.3K)", 1.02e-3, 7.3,  [1.5, 2.0, 3.0], 8.0),
        ("Ag2(CN)3 Pal fit (A=6.8e-4, D=10.0K)",    6.8e-4,  10.0, [1.4, 2.0, 3.0], 6.0),
    ]:
        parts = []
        for T in T_list:
            chi_pp = A_emu * (Delta ** 2 / T ** 4 - 2.0 * Delta / T ** 3) * math.exp(-Delta / T)
            dCT = 0.5 * (B_eval ** 2) * (chi_pp * 1e4)
            parts.append(f"T={T:.1f}K:{dCT:+6.2f}")
        print(f"  {label:40s} at B={B_eval:.0f}T: " + "  ".join(parts))

    def c_1D_triplon(Delta_ST, J_K, T, B):
        v = 0.5 * math.pi * J_K
        h = gmuB_kB * B

        def integrand(k):
            Ek = math.hypot(Delta_ST, v * math.sin(k))
            x0, xm, xp = Ek / T, (Ek - h) / T, (Ek + h) / T
            emin = min(0.0, xm)
            w0 = math.exp(-emin)
            wm = math.exp(-(xm - emin))
            w00 = math.exp(-(x0 - emin))
            wp = math.exp(-(xp - emin))
            Zk = w0 + wm + w00 + wp
            e1 = ((Ek - h) * wm + Ek * w00 + (Ek + h) * wp) / Zk
            e2 = (((Ek - h) ** 2) * wm + (Ek ** 2) * w00 + ((Ek + h) ** 2) * wp) / Zk
            return (e2 - e1 ** 2) / (T ** 2)

        pts = []
        if h > Delta_ST:
            s_star = math.sqrt(h ** 2 - Delta_ST ** 2) / v
            if 0.0 < s_star < 1.0:
                pts.append(math.asin(s_star))
        val, _ = integrate.quad(integrand, 0.0, 0.5 * math.pi, points=pts, epsabs=1e-11, epsrel=1e-11, limit=200)
        return float(0.5 * R_GAS * (val / (0.5 * math.pi)) / T * 1e3)

    def c_2D_Z2_single(Delta_s, gamma_n_mJ, T, B):
        """Exact continuum flat-DOS 2D BCS Z2 spinon C(T,B)/T [mJ/(mol K^2)] calibrated to
        normal-state gamma_n (triangular-lattice DOS even curvature < 0.02% at |eps| ~ 23 K)."""
        hs = 0.5 * gmuB_kB * B

        def fc_scalar(x):
            ax = abs(x)
            if ax > 300.0:
                return 0.0
            c = math.cosh(ax)
            return (x / c) ** 2

        def integrand(eps):
            Ek = math.hypot(eps, Delta_s)
            return fc_scalar((Ek - hs) / (2.0 * T)) + fc_scalar((Ek + hs) / (2.0 * T))

        hi = max(Delta_s + hs, 10.0) + 100.0 * T
        pts = [math.sqrt(hs ** 2 - Delta_s ** 2)] if hs > Delta_s else []
        val, _ = integrate.quad(integrand, 0.0, hi, points=pts, epsabs=1e-11, epsrel=1e-11, limit=200)
        return float((3.0 * gamma_n_mJ / (math.pi ** 2 * T)) * val)

    gamma_n_Cu = 12.0
    gamma_n_Ag = 10.0
    assert abs(c_2D_Z2_single(0.0, gamma_n_Ag, 1.0, 0.0) - gamma_n_Ag) < 1e-10
    assert abs(c_2D_Z2_single(0.0, gamma_n_Cu, 1.0, 0.0) - gamma_n_Cu) < 1e-10

    print("\nNon-perturbative field jump Delta(C/T) = [C(T, B_max) - C(T, 0)] / T [mJ/(mol K^2)]:")
    d_Ag_1D_10 = c_1D_triplon(10.0, 175.0, 1.00, 14.0) - c_1D_triplon(10.0, 175.0, 1.00, 0.0)
    d_Ag_1D_10_05 = c_1D_triplon(10.0, 175.0, 0.50, 14.0) - c_1D_triplon(10.0, 175.0, 0.50, 0.0)
    d_Ag_Z2_Ds5_05 = c_2D_Z2_single(5.0, gamma_n_Ag, 0.50, 14.0) - c_2D_Z2_single(5.0, gamma_n_Ag, 0.50, 0.0)
    d_Ag_Z2_Ds10_05 = c_2D_Z2_single(10.0, gamma_n_Ag, 0.50, 14.0) - c_2D_Z2_single(10.0, gamma_n_Ag, 0.50, 0.0)
    d_Ag_Z2_Ds10_10 = c_2D_Z2_single(10.0, gamma_n_Ag, 1.00, 14.0) - c_2D_Z2_single(10.0, gamma_n_Ag, 1.00, 0.0)
    d_Ag_Z2_Ds10_14 = c_2D_Z2_single(10.0, gamma_n_Ag, 1.41, 14.0) - c_2D_Z2_single(10.0, gamma_n_Ag, 1.41, 0.0)
    print(f"  Ag2(CN)3 (14 T) VBS 1D-triplon (Delta_ST=10 K): T=0.50K: {d_Ag_1D_10_05:+6.2f}, T=1.00K: {d_Ag_1D_10:+6.2f}")
    print(f"  Ag2(CN)3 (14 T) 2D Z2 (Delta_s=5 K, Delta_ST=10 K):  T=0.50K: {d_Ag_Z2_Ds5_05:+6.2f}")
    print(f"  Ag2(CN)3 (14 T) 2D Z2 (Delta_s=10 K, Delta_ST=20 K): T=0.50K: {d_Ag_Z2_Ds10_05:+6.2f}, T=1.00K: {d_Ag_Z2_Ds10_10:+6.2f}, T=1.41K: {d_Ag_Z2_Ds10_14:+6.2f}")
    assert d_Ag_1D_10_05 > 35.0 and d_Ag_Z2_Ds5_05 > 12.0 and d_Ag_Z2_Ds10_05 > 14.0

    d_grid = np.linspace(1.0, 22.0, 43)
    w_gauss = np.exp(-0.5 * ((d_grid - 10.0) / 3.0) ** 2)
    w_gauss /= np.sum(w_gauss)
    d_Ag_inhom_1D = sum(w * (c_1D_triplon(d, 175.0, 1.00, 14.0) - c_1D_triplon(d, 175.0, 1.00, 0.0)) for w, d in zip(w_gauss, d_grid))
    d_Ag_inhom_Z2 = sum(w * (c_2D_Z2_single(d, gamma_n_Ag, 0.50, 14.0) - c_2D_Z2_single(d, gamma_n_Ag, 0.50, 0.0)) for w, d in zip(w_gauss, d_grid))
    print(f"  Ag2(CN)3 (14 T) inhomogeneous Gaussian P(Delta)=N(10 K, 3 K): 1D-tr(1.0K)={d_Ag_inhom_1D:+6.2f}, 2D-Z2(Ds~N(10,3), 0.5K)={d_Ag_inhom_Z2:+6.2f}")
    assert d_Ag_inhom_1D > 35.0 and d_Ag_inhom_Z2 > 9.0

    d_Cu_1D_12 = c_1D_triplon(12.1, 250.0, 1.50, 8.0) - c_1D_triplon(12.1, 250.0, 1.50, 0.0)
    d_Cu_1D_73 = c_1D_triplon(7.3,  250.0, 1.50, 8.0) - c_1D_triplon(7.3,  250.0, 1.50, 0.0)
    d_Cu_Z2_605_05 = c_2D_Z2_single(6.05, gamma_n_Cu, 0.50, 8.0) - c_2D_Z2_single(6.05, gamma_n_Cu, 0.50, 0.0)
    d_Cu_Z2_121_15 = c_2D_Z2_single(12.1, gamma_n_Cu, 1.50, 8.0) - c_2D_Z2_single(12.1, gamma_n_Cu, 1.50, 0.0)
    print(f"  Cu2(CN)3 (8 T)  VBS 1D-triplon (Delta_ST=12.1 K, 1.5K): {d_Cu_1D_12:+6.2f}; (Delta_ST=7.3 K, 1.5K): {d_Cu_1D_73:+6.2f}")
    print(f"  Cu2(CN)3 (8 T)  2D Z2 (Delta_s=6.05 K, 0.5K): {d_Cu_Z2_605_05:+6.2f}; (Delta_s=12.1 K, 1.5K): {d_Cu_Z2_121_15:+6.2f}")
    assert d_Cu_1D_12 > 18.0 and d_Cu_Z2_605_05 > 13.0

    def find_min_gap(model_fn, T_check, B_max, lo=10.0, hi=50.0):
        def f(D):
            return abs(model_fn(D, T_check, B_max) - model_fn(D, T_check, 0.0)) - 2.0
        return float(optimize.brentq(f, lo, hi, xtol=1e-6))

    Dmin_Cu_1D = find_min_gap(lambda D, T, B: c_1D_triplon(D, 250.0, T, B), 1.50, 8.0, lo=15.0, hi=30.0)
    Dmin_Ag_1D = find_min_gap(lambda D, T, B: c_1D_triplon(D, 175.0, T, B), 1.41, 14.0, lo=20.0, hi=40.0)
    Dmin_Ag_Z2_Ds = find_min_gap(lambda Ds, T, B: c_2D_Z2_single(Ds, gamma_n_Ag, T, B), 1.41, 14.0, lo=12.0, hi=25.0)
    print("\nMinimum uniform gap for |Delta(C/T)| <= 2 mJ/(mol K^2):")
    print(f"  Cu2(CN)3 (8 T, 1.5 K):  1D-triplon Delta_ST >= {Dmin_Cu_1D:.1f} K ({Dmin_Cu_1D:.3f} K)")
    print(f"  Ag2(CN)3 (14 T, 1.41 K): 1D-triplon Delta_ST >= {Dmin_Ag_1D:.1f} K ({Dmin_Ag_1D:.3f} K); 2D-Z2 Delta_s >= {Dmin_Ag_Z2_Ds:.1f} K (Delta_ST >= {2*Dmin_Ag_Z2_Ds:.1f} K)")
    assert Dmin_Cu_1D >= 20.5 and Dmin_Ag_1D >= 29.0 and Dmin_Ag_Z2_Ds >= 17.0

    print("\nExact Impurity-Entropy Sum Rule S_imp <= x_imp * R * ln(2) & Schottky Freeze-Out:")
    Rln2_mJ = R_GAS * math.log(2.0) * 1e3
    dS_Cu = 12.0 * (1.5 - 0.1)
    S0_Cu = 12.0 * 1.5
    x_min_Cu = dS_Cu / Rln2_mJ
    Smax_Cu_esr = 0.00135 * Rln2_mJ
    b_Cu_8T = gmuB_kB * 8.0 / 1.5
    c_sch_Cu_8T = 0.00135 * R_GAS * ((0.5 * b_Cu_8T) / math.cosh(0.5 * b_Cu_8T)) ** 2 / 1.5 * 1e3

    dS_Ag = 10.0 * (1.41 - 0.50)
    S0_Ag = 10.0 * 1.41
    x_min_Ag_dS = dS_Ag / Rln2_mJ
    x_min_Ag_S0 = S0_Ag / Rln2_mJ
    Smax_Ag_01 = 0.001 * Rln2_mJ
    Smax_Ag_02 = 0.002 * Rln2_mJ
    b_Ag_14T = gmuB_kB * 14.0 / 1.41
    c_sch_Ag_14T = 0.002 * R_GAS * ((0.5 * b_Ag_14T) / math.cosh(0.5 * b_Ag_14T)) ** 2 / 1.41 * 1e3
    u_pk_C = optimize.brentq(lambda u: u * math.tanh(u) - 1.0, 0.5, 3.0)
    u_pk_CT = optimize.brentq(lambda u: u * math.tanh(u) - 1.5, 0.5, 3.0)
    T_pk_C_2T = gmuB_kB * 2.0 / (2.0 * u_pk_C)
    T_pk_CT_2T = gmuB_kB * 2.0 / (2.0 * u_pk_CT)
    c_sch_Ag_2T_Cpk = x_min_Ag_S0 * R_GAS * ((u_pk_C / math.cosh(u_pk_C)) ** 2) / T_pk_C_2T * 1e3
    c_sch_Ag_2T_CTpk = x_min_Ag_S0 * R_GAS * ((u_pk_CT / math.cosh(u_pk_CT)) ** 2) / T_pk_CT_2T * 1e3

    print(f"  R*ln(2) = {Rln2_mJ:.2f} mJ/(mol K)")
    print(f"  Cu2(CN)3: dS(0.1->1.5K)={dS_Cu:.2f} (0->1.5K:{S0_Cu:.2f}) mJ/(mol K) -> x_min>={x_min_Cu*100:.3f}% vs Cu2+ max 0.135% (S_max={Smax_Cu_esr:.2f}, deficit {dS_Cu/Smax_Cu_esr:.2f}x); 8T Schottky C/T(1.5K)={c_sch_Cu_8T:.4f}")
    print(f"  Ag2(CN)3: dS(0.5->1.41K)={dS_Ag:.2f} (0->1.41K:{S0_Ag:.2f}) mJ/(mol K) -> x_min>={x_min_Ag_dS*100:.3f}% (S0:{x_min_Ag_S0*100:.3f}%) vs x_imp=0.1% (S_max={Smax_Ag_01:.2f}, deficit {S0_Ag/Smax_Ag_01:.2f}x) or 0.2% (S_max={Smax_Ag_02:.2f})")
    print(f"  Ag2(CN)3: at 14T (1.41K) free-spin Schottky C/T={c_sch_Ag_14T:.5f} mJ/(mol K^2); at 2T x_min=0.245% produces C/T peak {c_sch_Ag_2T_CTpk:.2f} mJ/(mol K^2) at T={T_pk_CT_2T:.2f}K ({c_sch_Ag_2T_Cpk:.2f} at C(T) peak T={T_pk_C_2T:.2f}K)")
    assert dS_Cu / Smax_Cu_esr > 2.1 and S0_Ag / Smax_Ag_01 > 2.4 and c_sch_Ag_14T < 0.01 and c_sch_Ag_2T_CTpk > 9.0


def run_theorem_4():
    print("\n" + "=" * 78)
    print("THEOREM 4: QUASI-1D DIMENSIONAL REDUCTION AUDIT (OSHIMA 2024 dmit & H-Cat)")
    print("=" * 78)

    print("Exact 1D S=1/2 Heisenberg chain (Bethe ansatz) vs experiment:")
    for name, J_K, g_val, gam_exp, chi_exp in [
        ("Cu2(CN)3",           250.0, 2.006, 12.0, 2.9e-4),
        ("Ag2(CN)3",           175.0, 2.006, 10.0, 2.5e-4),
        ("dmit (Y11)",         235.0, 2.043, 19.9, 4.5e-4),
        ("dmit (N19 unscaled)",235.0, 2.043, 14.9, 4.5e-4),
        ("H-Cat",               90.0, 2.005, 58.8, 12.0e-4),
    ]:
        gam_1d = (2.0 / 3.0) * R_GAS / J_K * 1e3
        chi_1d_emu = (N_A * (g_val * MU_B) ** 2 / (math.pi ** 2 * K_B * J_K)) / EMU_TO_SI
        rw_1d = (4.0 * math.pi ** 2 * K_B ** 2 / (3.0 * (g_val * MU_B) ** 2)) * ((EMU_TO_SI * chi_1d_emu) / (gam_1d * 1e-3))
        assert abs(rw_1d - 2.0) < 1e-12
        print(f"  {name:19s} (J={J_K:5.1f} K): gamma_1D={gam_1d:5.2f} (exp {gam_exp:4.1f}), chi_1D={chi_1d_emu*1e4:5.2f}e-4 (exp {chi_exp*1e4:4.1f}e-4), R_W^1D={rw_1d:.6f}")

    h_10T = (2.043 * MU_B / K_B) * 10.0
    h_over_J = h_10T / 235.0
    print(f"\ndmit 1D chain field scale at B=10 T: g*muB*B/kB = {h_10T:.2f} K, h/J = {h_over_J:.4f}, (h/J)^2 = {h_over_J**2:.5f} (<0.4% change)")
    assert h_over_J ** 2 < 0.005

    a_dmit, b_dmit = 14.342e-10, 6.315e-10
    d_dmit = 0.5 * 37.07e-10 * math.sin(math.radians(97.64))
    Adim_dmit = 0.5 * a_dmit * b_dmit
    a_r = math.hypot(0.5 * a_dmit, 0.5 * b_dmit)
    theta_cryst = math.degrees(math.atan2(b_dmit, a_dmit))
    A_perp = Adim_dmit * d_dmit / a_r

    cos2_esr = 0.5 * (math.cos(math.radians(149.0)) ** 2 + math.cos(math.radians(34.0)) ** 2)
    sin2_esr = 0.5 * (math.sin(math.radians(149.0)) ** 2 + math.sin(math.radians(34.0)) ** 2)
    aniso_esr = cos2_esr / sin2_esr
    aniso_cryst = (math.cos(math.radians(theta_cryst)) / math.sin(math.radians(theta_cryst))) ** 2

    k_par_1a = (math.pi * K_B ** 2 / (3.0 * HBAR)) * (a_r / A_perp) * W_M_TO_MW_CM
    k_a_esr_1a = k_par_1a * cos2_esr
    k_b_esr_1a = k_par_1a * sin2_esr

    print(f"\ndmit 1D Sologubenko-Ott conductance (a_r={a_r*1e10:.3f} A, A_perp={A_perp*1e20:.2f} A^2):")
    print(f"  Predicted in-plane anisotropy kappa_aa/kappa_bb: ESR axes (149/34 deg) = {aniso_esr:.2f}:1; cryst t_r ({theta_cryst:.2f} deg) = {aniso_cryst:.2f}:1")
    print(f"  At ell_E = a_r: kappa_par/T = {k_par_1a:.5f}, kappa_a(ESR)/T = {k_a_esr_1a:.5f}, kappa_b(ESR)/T = {k_b_esr_1a:.5f} mW/(K^2 cm)")

    for label, k0 in [
        ("Yamashita 2010 Sample A",         1.928),
        ("Yamashita 2020/22 #1 (-0.4 K/h)", 0.200),
        ("Bourgeois-Hope 2019 upper",       0.020),
        ("Ni 2019 #2 upper (+1 sigma)",     0.009),
        ("Ni 2019 #2 central",              0.004),
    ]:
        ell_a_ar = k0 / k_a_esr_1a
        print(f"  {label:32s}: ell_E(along a) = {ell_a_ar:6.2f} a_r ({ell_a_ar*a_r*1e9:6.2f} nm)")

    vs_1D = 0.5 * math.pi * (K_B * 235.0) * a_r / HBAR
    hop_rate = vs_1D / a_r
    l_spin_28mK = 0.95e12 / hop_rate
    l_spin_2K = 3.1e12 / hop_rate
    ell_E_Ni_upper = 0.009 / k_a_esr_1a
    ell_E_BH_upper = 0.020 / k_a_esr_1a
    ell_E_Y10A = 1.928 / k_a_esr_1a
    ratio_Ni_spin = ell_E_Ni_upper / l_spin_28mK
    ratio_BH_spin = ell_E_BH_upper / l_spin_28mK
    ratio_Y10A_spin = ell_E_Y10A / l_spin_28mK
    print(f"  Oshima 2024 LF-muSR spin-diffusion length: v_s={vs_1D:.0f} m/s (v_s/a_r={hop_rate:.3e} s^-1) -> l_spin(28 mK)={l_spin_28mK:.4f} a_r, l_spin(2 K)={l_spin_2K:.4f} a_r")
    print(f"  Upper-bound separation vs l_spin(28 mK): Ni(+1sig) ell_E/l_spin = {ratio_Ni_spin:.1f}x; BH(upper) ell_E/l_spin = {ratio_BH_spin:.1f}x")
    print("  [Non-discriminating audit: ell_E <= 0.91-2.01 a_r are upper bounds 46x-102x larger than l_spin,")
    print("   spin diffusion (l_spin) != energy transport (ell_E), and ell_E <= O(a_r) excludes coherent")
    print("   2D spinon transport too; hence kappa_0/T does NOT favor quasi-1D over other short-ell_E scenarios.]")
    print(f"  Conversely, if Y10A (1.928 mW/K^2cm) is intrinsic 1D transport: ell_E = {ell_E_Y10A:.2f} a_r ({ratio_Y10A_spin:.0f}x above l_spin(28 mK))")
    assert abs(aniso_esr - 2.46) < 0.02
    assert ell_E_Ni_upper < 1.0
    assert 45.0 < ratio_Ni_spin < 48.0
    assert 100.0 < ratio_BH_spin < 105.0
    assert ratio_Y10A_spin > 9000.0

    b_hcat = 8.36e-10
    d_hcat = 0.5 * 29.43e-10 * math.sin(math.radians(100.92))
    Adim_hcat = 0.5 * 11.13e-10 * 8.36e-10
    A_perp_hcat = Adim_hcat * d_hcat / b_hcat
    k_hcat_1D_1a = (math.pi * K_B ** 2 / (3.0 * HBAR)) * (b_hcat / A_perp_hcat) * W_M_TO_MW_CM
    ell_hcat_1D = 0.600 / k_hcat_1D_1a
    print(f"  H-Cat 1D chain along b (8.36 A): k_par(ell_E=b)/T = {k_hcat_1D_1a:.5f} mW/(K^2 cm) -> Sh17 (0.60) gives ell_E = {ell_hcat_1D:.1f} b ({ell_hcat_1D*b_hcat*1e9:.1f} nm)")


def main():
    t0 = time.perf_counter()
    run_theorem_1()
    run_theorem_2()
    run_theorem_3()
    run_theorem_4()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED IN {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
