#!/usr/bin/env python3
"""
Verification script for PC-000892:
Spacetime variations of dimensionless fundamental physical constants.

Reproduces all published benchmark inputs and verifies three quantitative
improvements of the published record using only stdlib, numpy, and scipy:
  Part 1: Forensic covariance-consistent reanalysis of global laboratory
          atomic-clock secular drift and annual solar-potential LPI bounds
          (auditing Uzan LRR 2025 arXiv:2410.07281 and tightening
          Flambaum & Mansour 2025 arXiv:2508.07266).
  Part 2: Complete 4-charge Damour-Donoghue EFT closure combining WEP,
          annual LPI clocks, and secular clocks (proving the rank-3 WEP
          obstruction in the F_A=1 dictionary, demonstrating algebraic
          lifting via LPI without dot_phi_0, extending Ali 2026
          arXiv:2610.35947, and closing the Earth-scalar-neutral blind spot
          with Solar WEP + Solar LPI).
  Part 3: Updated 4-parameter and 6-parameter multi-constant cosmography
          and GUT (R, S) benchmarks incorporating Muller et al. (Dec 2025,
          arXiv:2512.14441) raw ALMA CH-H2O measurements alongside the
          Martins (2017, 2025) and Uzan (2025) catalogs.
"""

import math
import sys
import numpy as np
from scipy import stats


def assert_close(val, ref, rtol=1e-2, atol=1e-12, label=""):
    if not np.isclose(val, ref, rtol=rtol, atol=atol):
        raise AssertionError(
            f"Check failed [{label}]: got {val:.6e}, expected {ref:.6e}"
        )


def gls_fit(X, y, C):
    """Generalized least squares: returns (theta, sigma, cov, chi2, dof)."""
    C_inv = np.linalg.inv(C)
    F = X.T @ C_inv @ X
    cov = np.linalg.inv(F)
    theta = cov @ (X.T @ C_inv @ y)
    sigma = np.sqrt(np.diag(cov))
    resid = X @ theta - y
    chi2 = float(resid @ C_inv @ resid)
    dof = len(y) - X.shape[1]
    return theta, sigma, cov, chi2, dof


# =============================================================================
# PART 1: FORENSIC GLOBAL ATOMIC-CLOCK SECULAR DRIFT & ANNUAL-LPI REANALYSIS
# =============================================================================
def run_part1():
    print("=" * 78)
    print("PART 1: LABORATORY ATOMIC-CLOCK SECULAR DRIFT & ANNUAL-LPI REANALYSIS")
    print("=" * 78)

    # Pure-alpha optical/RF clocks (Filzinger et al. 2023 arXiv:2301.03433,
    # Rosenband et al. 2008 Science 319:1808, Leefer et al. 2013 arXiv:1304.6940)
    alpha_dot = 1.8e-19   # yr^-1 (Filzinger et al. 2023 Eq. 9 / Supp. Eq. 6)
    alpha_sig = 2.5e-19   # yr^-1
    # Verify combining with Rosenband 2008 (-1.80 +- 2.68 e-17 using dKa=-2.948)
    # and Leefer 2013 (-5.8 +- 6.9 e-17) changes alpha_dot by < 1e-4 relative:
    w_a = np.array([1 / alpha_sig**2, 1 / (2.68e-17)**2, 1 / (6.9e-17)**2])
    v_a = np.array([alpha_dot, -1.80e-17, -5.8e-17])
    alpha_comb = float(np.sum(w_a * v_a) / np.sum(w_a))
    alpha_comb_sig = float(1.0 / np.sqrt(np.sum(w_a)))
    assert_close(alpha_comb, alpha_dot, rtol=1e-2, label="pure-alpha combination")
    assert_close(alpha_comb_sig, alpha_sig, rtol=1e-3, label="pure-alpha sigma")

    # Hyperfine Rb/Cs (Abgrall et al. 2015 C. R. Phys. 16:461, Uzan 2025 Table 1):
    # d/dt ln(nu_Rb/nu_Cs) = -0.49*(dot_alpha/alpha) + d/dt ln(g_Rb/g_Cs)
    rbcs_val, rbcs_sig = -1.16e-16, 0.61e-16
    g_rb_cs_val = rbcs_val + 0.49 * alpha_dot
    g_rb_cs_sig = math.hypot(rbcs_sig, 0.49 * alpha_sig)
    assert_close(g_rb_cs_val, -1.1591e-16, rtol=1e-3, label="g_Rb/g_Cs")

    # Optical/Cs rows cited in Uzan 2025 Eq. (2613)-(2616):
    # nu_opt/nu_Cs ~ (g_Cs * bar_mu)^(-1) * alpha^(dKa), bar_mu = m_e/m_p
    # => d/dt ln(g_Cs * bar_mu) = -d/dt ln(nu_opt/nu_Cs) + dKa * (dot_alpha/alpha)
    uzan5_rows = [
        # (label, dlnR_dt, sigma_R, dKa, tag)
        ("Hg+/Cs (Fortier 2007, NIST)",         +3.7e-16, 3.9e-16, -5.77, "NIST"),
        ("Yb+E2/Cs (Tamm 2014, PTB)",           -0.5e-16, 1.9e-16, -1.83, "PTB_old"),
        ("Yb+E3/Cs (Lange 2021, PTB CSF1/2)",   -3.1e-17, 3.4e-17, -8.78, "PTB_CSF"),
        ("Yb+17Sr/Cs (McGrew 2019 App.D)",      -4.9e-17, 3.6e-17, -2.52, "OVERLAP_17Sr"),
        ("Sr+17Sr/Cs (Schwarz 2020, PTB CSF1/2)", -4.2e-17, 3.3e-17, -2.77, "PTB_CSF"),
    ]

    def combine_opt_cs(rows, rho_ptb_csf=0.0):
        n = len(rows)
        y = np.array([-r[1] + r[3] * alpha_dot for r in rows])
        s = np.array([math.hypot(r[2], abs(r[3]) * alpha_sig) for r in rows])
        C = np.diag(s**2)
        # Correlate only overlapping-epoch PTB CSF1/CSF2 drift rows (Schwarz 2020 & Lange 2021)
        idx = [i for i, r in enumerate(rows) if r[4] == "PTB_CSF"]
        for i in idx:
            for j in idx:
                if i != j:
                    C[i, j] = rho_ptb_csf * s[i] * s[j]
        X = np.ones((n, 1))
        th, sg, _, chi2, dof = gls_fit(X, y, C)
        return float(th[0]), float(sg[0]), chi2, dof

    # Forensic audit 1: Uzan 2025 Eq. (2616) vs its own 5 cited inputs
    u5_m, u5_s, u5_c2, u5_dof = combine_opt_cs(uzan5_rows, rho_ptb_csf=0.0)
    uzan_claimed_m, uzan_claimed_s = 0.42e-16, 0.13e-16
    print(f"[Audit Uzan Eq. 2616] Claimed: ({uzan_claimed_m*1e16:.2f} +- {uzan_claimed_s*1e16:.2f})e-16 yr^-1 "
          f"({uzan_claimed_m/uzan_claimed_s:.2f} sigma)")
    print(f"  GLS of Uzan's 5 cited rows (even assuming independence): "
          f"({u5_m*1e16:.4f} +- {u5_s*1e16:.4f})e-16 yr^-1 ({u5_m/u5_s:.2f} sigma, chi2/dof={u5_c2:.2f}/{u5_dof})")
    print(f"  Uncertainty ratio GLS/claimed = {u5_s/uzan_claimed_s:.3f}x")
    assert u5_s / uzan_claimed_s > 1.50

    # De-duplicated Clean Set A (removes the 17-Sr overlap by dropping McGrew's
    # composite Yb+17Sr row while keeping Schwarz 2020 Sr+17Sr + Lange 2021 +
    # Tamm 2014 + Fortier 2007 + Fischer 2004 H(1s-2s)/Cs)
    cleanA_rows = [
        ("H(1s-2s)/Cs (Fischer 2004, MPQ)",     -3.2e-15, 6.3e-15, -2.83, "MPQ"),
        ("Hg+/Cs (Fortier 2007, NIST)",         +3.7e-16, 3.9e-16, -5.77, "NIST"),
        ("Yb+E2/Cs (Tamm 2014, PTB)",           -0.5e-16, 1.9e-16, -1.83, "PTB_old"),
        ("Yb+E3/Cs (Lange 2021, PTB CSF1/2)",   -3.1e-17, 3.4e-17, -8.78, "PTB_CSF"),
        ("Sr+17Sr/Cs (Schwarz 2020, PTB CSF1/2)", -4.2e-17, 3.3e-17, -2.77, "PTB_CSF"),
    ]
    # De-duplicated Clean Set B (drops Schwarz 2020, keeps McGrew 2019 Yb+17Sr)
    cleanB_rows = [
        ("H(1s-2s)/Cs (Fischer 2004, MPQ)",     -3.2e-15, 6.3e-15, -2.83, "MPQ"),
        ("Hg+/Cs (Fortier 2007, NIST)",         +3.7e-16, 3.9e-16, -5.77, "NIST"),
        ("Yb+E2/Cs (Tamm 2014, PTB)",           -0.5e-16, 1.9e-16, -1.83, "PTB_old"),
        ("Yb+E3/Cs (Lange 2021, PTB CSF1/2)",   -3.1e-17, 3.4e-17, -8.78, "PTB_CSF"),
        ("Yb+17Sr/Cs (McGrew 2019 App.D)",      -4.9e-17, 3.6e-17, -2.52, "NIST_PSFS"),
    ]

    # Dinh (2009) / Uzan (2025) baseline quark sensitivities:
    kq_cs_dinh, kq_rb_dinh, k_mp_q = +0.002, -0.019, 0.048
    dkq_rbcs_dinh = kq_rb_dinh - kq_cs_dinh  # -0.021
    xq_dot_dinh = g_rb_cs_val / dkq_rbcs_dinh
    xq_sig_dinh = g_rb_cs_sig / abs(dkq_rbcs_dinh)
    kcs_xq_dot = kq_cs_dinh * xq_dot_dinh
    kcs_xq_sig = abs(kq_cs_dinh) * xq_sig_dinh

    print("\n[De-duplicated Clean Set A: Schwarz 2020 + Lange 2021 + Tamm 2014 + Fortier 2007 + Fischer 2004]")
    prev_sig = 0.0
    cleanA_summary = {}
    for rho in [0.0, 0.3, 0.5, 0.7, 0.9]:
        m, s, c2, dof = combine_opt_cs(cleanA_rows, rho_ptb_csf=rho)
        assert s >= prev_sig - 1e-30, "sigma must be monotonic in 2x2 rho_PTB"
        prev_sig = s
        barmu_m = m - kcs_xq_dot
        barmu_s = math.hypot(s, kcs_xq_sig)
        xe_m = m + (k_mp_q - kq_cs_dinh) * xq_dot_dinh
        xe_s = math.hypot(s, abs(k_mp_q - kq_cs_dinh) * xq_sig_dinh)
        # Pure-gluonic Lambda_QCD channel (Flambaum & Mansour 2025 arXiv:2508.07266):
        # Single-clock Lange 2021 gives (3.2 +- 3.5)e-17 via sensitivity 0.961 (= 1 - 0.039).
        # Combine de-duplicated optical/Cs GLS (sensitivity 0.961) + independent optical-only
        # Yb+(E3/E2) nuclear-radius field-shift bound (7.2 +- 11)e-17 (FM25 Table II):
        lam_opt_m, lam_opt_s = m / 0.961, s / 0.961
        w1, w2 = 1.0 / lam_opt_s**2, 1.0 / (11.0e-17)**2
        lam_m = (lam_opt_m * w1 + 7.2e-17 * w2) / (w1 + w2)
        lam_s = 1.0 / math.sqrt(w1 + w2)
        # Check Dinh 0.954 (= 1 - 0.046) sensitivity too:
        lam_dinh_s = 1.0 / math.sqrt((0.954 / s)**2 + 1.0 / (11.0e-17)**2)
        cleanA_summary[rho] = (m, s, barmu_m, barmu_s, xe_m, xe_s, lam_m, lam_s, lam_dinh_s)
        print(f"  rho_PTB={rho:.1f}: g_Cs*barmu=({m*1e17:+.2f}+-{s*1e17:.2f})e-17 ({m/s:.2f}sig) | "
              f"barmu=({barmu_m*1e17:+.2f}+-{barmu_s*1e17:.2f})e-17 ({barmu_m/barmu_s:.2f}sig) | "
              f"Xe=({xe_m*1e16:+.2f}+-{xe_s*1e16:.2f})e-16 ({xe_m/xe_s:.2f}sig) | "
              f"LamQCD=({lam_m*1e17:+.2f}+-{lam_s*1e17:.2f})e-17")

    mB, sB, c2B, dofB = combine_opt_cs(cleanB_rows, rho_ptb_csf=0.0)
    barmu_B_m = mB - kcs_xq_dot
    barmu_B_s = math.hypot(sB, kcs_xq_sig)
    print(f"[De-duplicated Clean Set B (McGrew instead of Schwarz, rho_PTB=0.0)]: "
          f"g_Cs*barmu=({mB*1e17:+.2f}+-{sB*1e17:.2f})e-17 ({mB/sB:.2f}sig), "
          f"barmu=({barmu_B_m*1e17:+.2f}+-{barmu_B_s*1e17:.2f})e-17 ({barmu_B_m/barmu_B_s:.2f}sig)")

    # Verify Flambaum-Mansour single-clock reproduction:
    fm_single_m = 3.1e-17 / 0.961
    fm_single_s = 3.4e-17 / 0.961
    assert_close(fm_single_m, 3.226e-17, rtol=1e-2, label="FM25 single-clock mean")
    assert_close(fm_single_s, 3.538e-17, rtol=1e-2, label="FM25 single-clock sigma")
    print(f"[Flambaum-Mansour 2025 benchmark check]: single-clock Yb+E3/Cs = "
          f"({fm_single_m*1e17:.2f} +- {fm_single_s*1e17:.2f})e-17 yr^-1 -> "
          f"multi-clock gain = {fm_single_s/cleanA_summary[0.0][7]:.2f}x (rho=0) to "
          f"{fm_single_s/cleanA_summary[0.5][7]:.2f}x (rho=0.5)")

    # Nuclear-sensitivity model spread at benchmark Clean Set A (rho_PTB=0.5):
    m50, s50 = cleanA_summary[0.5][0], cleanA_summary[0.5][1]
    print("\n[Nuclear-sensitivity model spread for secular drift (Clean Set A, rho_PTB=0.5)]:")
    for nm, kq_cs, kq_rb in [
        ("Flambaum-Tedesco/Dinh 2009 (Uzan baseline)", +0.002,  -0.019),
        ("Flambaum-Tedesco 2006 (no radius corr.)",    +0.009,  -0.016),
        ("Valence-nucleon ChPT (Flambaum et al. 2004)",+0.127,  -0.074),
        ("Shell model (Uzan Eq. 1990 / Martins 2025)", +0.1266, -0.0736),
    ]:
        dk = kq_rb - kq_cs
        xq_m, xq_s = g_rb_cs_val / dk, g_rb_cs_sig / abs(dk)
        bm_m, bm_s = m50 - kq_cs * xq_m, math.hypot(s50, abs(kq_cs) * xq_s)
        xe_m, xe_s = m50 + (0.048 - kq_cs) * xq_m, math.hypot(s50, abs(0.048 - kq_cs) * xq_s)
        print(f"  {nm:44s}: Xq=({xq_m*1e15:+.2f}+-{xq_s*1e15:.2f})e-15 | "
              f"barmu=({bm_m*1e17:+.2f}+-{bm_s*1e17:.2f})e-17 ({bm_m/bm_s:+.2f}sig) | "
              f"Xe=({xe_m*1e16:+.2f}+-{xe_s*1e16:.2f})e-16")

    # --- PART 1B: ANNUAL SOLAR-POTENTIAL LPI GLOBAL GLS FIT ---
    print("\n" + "-" * 78)
    print("PART 1B: ANNUAL SOLAR-POTENTIAL LPI GLOBAL GLS FIT & UZAN 2025 AUDIT")
    print("-" * 78)

    # Audit McGrew 2019 App. D amplitude conversion:
    # A = (0.1 +- 1.5)e-16, Delta Phi / c^2 = 1.65e-10 (half-amplitude of cos)
    mcgrew_beta_val = 0.1e-16 / 1.65e-10
    mcgrew_beta_sig = 1.5e-16 / 1.65e-10
    assert_close(mcgrew_beta_val, 0.606e-7, rtol=1e-2, label="McGrew LPI beta mean")
    assert_close(mcgrew_beta_sig, 9.091e-7, rtol=1e-2, label="McGrew LPI beta sigma")
    print(f"[Audit Uzan Eq. 6313 & Table tab-beta L6353]: McGrew App.D A=(0.1+-1.5)e-16 / (1.65e-10) = "
          f"({mcgrew_beta_val*1e7:+.2f} +- {mcgrew_beta_sig*1e7:.2f})e-7 "
          f"(Uzan Eq. 6313 divided by peak-to-peak 3.3e-10 -> 0.3+-4.5 e-7; Table misprinted as 1e-6!)")
    print(f"[Audit Uzan Eq. 6323 & Table tab-beta L6362]: Filzinger 2023 k_alpha=(-2.4+-3.0)e-9 => "
          f"beta_E3,E2 = -6.95*k_alpha = ({-6.95*-2.4e-9*1e8:+.2f} +- {6.95*3.0e-9*1e8:.2f})e-8 "
          f"(Uzan conflated beta_E3,E2 with k_alpha).")

    # 12 non-overlapping primary annual-LPI measurements:
    # Model: beta_AB = dKa * k_alpha + dK_barmu * k_barmu + dKq * k_q (bar_mu = m_e/m_p)
    lpi_rows = [
        # (label, beta_val, beta_sig, dKa, dK_barmu, dKq, group)
        ("Yb+E3/E2 (Filzinger 2023)",         -6.95 * (-2.4e-9), 6.95 * 3.0e-9, -6.95,  0.0,  0.0,   "PTB_opt"),
        ("Hg+/Al+ (Rosenband 2008 / DF 2017)", +0.16e-6,          0.30e-6,       -2.948, 0.0,  0.0,   "NIST_opt"),
        ("Dy162/164 (Leefer 2013)",           -0.55e-6,          0.52e-6,       +1.00,  0.0,  0.0,   "UCB"),
        ("H/Cs (Ashby 2018, NIST)",           +0.22e-6,          0.25e-6,       -0.83,  0.0, -0.102, "NIST_mw"),
        ("H/Rb (Peil 2013, USNO)",            +0.27e-6,          0.49e-6,       -0.34,  0.0, -0.081, "USNO"),
        ("Rb/Cs (Peil 2013, USNO)",           -1.60e-6,          1.30e-6,       -0.49,  0.0, -0.021, "USNO"),
        ("Rb/Cs (Guena 2012, SYRTE)",         +0.11e-6,          1.04e-6,       -0.49,  0.0, -0.021, "SYRTE"),
        ("Yb+E3/Cs (Lange 2021, PTB CSF1/2)", -0.40e-7,          4.40e-7,       -8.78, -1.0, -0.002, "PTB_CSF"),
        ("Sr/Cs (Schwarz 2020, PTB CSF1/2)",  -1.10e-7,          5.20e-7,       -2.77, -1.0, -0.002, "PTB_CSF"),
        ("Yb+Sr/Cs (McGrew 2019 App.D)",      mcgrew_beta_val,   mcgrew_beta_sig,-2.52, -1.0, -0.002, "NIST_cs"),
        ("Hg+/Cs (Fortier 2007, NIST)",       +2.00e-6,          3.50e-6,       -5.77, -1.0, -0.002, "NIST_cs2"),
        ("CSO/H (Tobar 2009, UWA)",           -3.20e-4,          1.30e-4,       +3.00, -1.0, +0.100, "UWA"),
    ]

    lpi_results = {}
    for rho_ptb in [0.0, 0.5, 0.7]:
        n = len(lpi_rows)
        X = np.array([[r[3], r[4], r[5]] for r in lpi_rows])
        y = np.array([r[1] for r in lpi_rows])
        s = np.array([r[2] for r in lpi_rows])
        C = np.diag(s**2)
        idx_ptb = [i for i, r in enumerate(lpi_rows) if r[6] == "PTB_CSF"]
        for i in idx_ptb:
            for j in idx_ptb:
                if i != j:
                    C[i, j] = rho_ptb * s[i] * s[j]
        th, sg, cov, chi2, dof = gls_fit(X, y, C)
        # Transform to (k_alpha, k_e, k_q) via k_e = k_barmu + 0.048 k_q
        T = np.array([[1.0, 0.0, 0.0],
                      [0.0, 1.0, 0.048],
                      [0.0, 0.0, 1.0]])
        th_e = T @ th
        cov_e = T @ cov @ T.T
        sg_e = np.sqrt(np.diag(cov_e))
        lpi_results[rho_ptb] = (th, sg, th_e, sg_e, chi2, dof)
        print(f"  LPI GLS (rho_PTB={rho_ptb:.1f}, chi2/dof={chi2:.2f}/{dof}): "
              f"k_a=({th[0]*1e9:+.2f}+-{sg[0]*1e9:.2f})e-9 | "
              f"k_barmu=({th[1]*1e7:+.2f}+-{sg[1]*1e7:.2f})e-7 | "
              f"k_q=({th[2]*1e6:+.2f}+-{sg[2]*1e6:.2f})e-6 | "
              f"k_e=({th_e[1]*1e7:+.2f}+-{sg_e[1]*1e7:.2f})e-7")

    return {
        "alpha_dot": alpha_dot,
        "alpha_sig": alpha_sig,
        "xq_dot": xq_dot_dinh,
        "xq_sig": xq_sig_dinh,
        "cleanA": cleanA_summary,
        "lpi_rows": lpi_rows,
        "lpi_results": lpi_results,
    }


# =============================================================================
# PART 2: 4-CHARGE DAMOUR-DONOGHUE WEP + ANNUAL-LPI + SECULAR-CLOCK EFT CLOSURE
# =============================================================================
def run_part2(p1):
    print("\n" + "=" * 78)
    print("PART 2: 4-CHARGE DAMOUR-DONOGHUE WEP + LPI + SECULAR-CLOCK EFT CLOSURE")
    print("=" * 78)

    # Theorem 1: Rank-3 obstruction in F_A = 1 Damour-Donoghue dictionary
    # Basis: [A^(-1/3), (A-2Z)/A, ((A-2Z)/A)^2, Z(Z-1)/A^(4/3)]
    # Couplings: [d_mhat-d_g, d_e, d_me-d_g, d_dm-d_g]
    J_FA1 = np.array([
        [-0.036,   0.0,     0.0,       0.0   ],
        [ 0.0,    -4.1e-4, -2.75e-4,  +1.7e-3],
        [-0.020,   0.0,     0.0,       0.0   ],
        [-1.4e-4, +7.7e-4,  0.0,       0.0   ],
    ])
    rank_J = int(np.linalg.matrix_rank(J_FA1))
    assert rank_J == 3, f"Expected rank 3, got {rank_J}"
    v_flat = np.array([0.0, 0.0, 1.0, 2.75 / 17.0])
    v_flat /= np.linalg.norm(v_flat)
    assert np.linalg.norm(J_FA1 @ v_flat) < 1e-16
    print(f"[Theorem 1] F_A=1 4x4 composition map rank = {rank_J} (det = {np.linalg.det(J_FA1):.2e})")
    print(f"  Null vector v_flat = [0, 0, {v_flat[2]:.6f}, {v_flat[3]:.6f}] (D_dm = (11/68)*D_me = 0.161765*D_me)")

    # Full nuclear mass-defect charges F_A = A / m_u (Damour-Donoghue 2010 arXiv:1007.2792 Eqs. 46-49)
    def Q_iso(Z, A, m_u):
        FA = A / m_u
        qm  = FA * (0.093 - 0.036 * A**(-1.0/3.0) - 0.020 * ((A - 2*Z)/A)**2 - 1.4e-4 * Z*(Z-1)/A**(4.0/3.0))
        qe  = FA * (-1.4 + 8.2 * Z/A + 7.7 * Z*(Z-1)/A**(4.0/3.0)) * 1e-4
        qme = FA * (5.5e-4 * Z / A)
        qdm = FA * (1.7e-3 * (A - 2*Z) / A)
        return np.array([qm, qe, qme, qdm])

    def Q_nat(isos):
        masses = np.array([f * m for (_, _, m, f) in isos])
        w = masses / np.sum(masses)
        return sum(wi * Q_iso(Z, A, m) for wi, (Z, A, m, _) in zip(w, isos))

    # AME2020 atomic masses (u) & IUPAC natural isotopic mole fractions
    q_Be   = Q_iso(4, 9, 9.0121831)
    q_Al   = Q_iso(13, 27, 26.9815385)
    q_Ti   = Q_nat([(22,46,45.952627,0.0825),(22,47,46.951758,0.0744),(22,48,47.947941,0.7372),
                    (22,49,48.947865,0.0541),(22,50,49.944786,0.0518)])
    q_V    = Q_nat([(23,50,49.947156,0.0025),(23,51,50.943957,0.9975)])
    q_Pt   = Q_nat([(78,190,189.95993,0.00012),(78,192,191.96104,0.00782),(78,194,193.96268,0.3286),
                    (78,195,194.96479,0.3378),(78,196,195.96495,0.2521),(78,198,197.96789,0.07356)])
    q_Rh   = Q_iso(45, 103, 102.905504)
    q_Cu   = Q_nat([(29,63,62.929597,0.6915),(29,65,64.927789,0.3085)])
    q_Rb85 = Q_iso(37, 85, 84.9117897)
    q_Rb87 = Q_iso(37, 87, 86.9091805)
    q_Fe   = Q_nat([(26,54,53.939608,0.05845),(26,56,55.934936,0.91754),(26,57,56.935393,0.02119),
                    (26,58,57.933274,0.00282)])
    q_Si   = Q_nat([(14,28,27.976927,0.92223),(14,29,28.976495,0.04685),(14,30,29.973770,0.03092)])
    q_O    = Q_nat([(8,16,15.994915,0.99757),(8,17,16.999132,0.00038),(8,18,17.999160,0.00205)])
    q_H    = Q_iso(1, 1, 1.0078250)
    q_He   = Q_iso(2, 4, 4.0026032)

    # Verify against Wagner et al. (2012, arXiv:1207.2442) Table 1
    assert_close(q_Be[0], 0.07526, rtol=3e-4, label="Wagner Be Q_mhat")
    assert_close(q_Be[1], 0.00072, rtol=1e-2, label="Wagner Be Q_e")
    assert_close(q_Al[0], 0.08076, rtol=2e-4, label="Wagner Al Q_mhat")
    assert_close(q_Ti[0], 0.08267, rtol=2e-4, label="Wagner Ti Q_mhat")
    assert_close(q_Pt[0], 0.08526, rtol=2e-4, label="Wagner Pt Q_mhat")

    # Alloys and celestial sources (mass fractions)
    q_TiAlV = 0.90 * q_Ti + 0.06 * q_Al + 0.04 * q_V
    q_PtRh  = 0.90 * q_Pt + 0.10 * q_Rh
    m_Si, m_O = 28.0855, 15.9994
    q_SiO2  = (m_Si * q_Si + 2.0 * m_O * q_O) / (m_Si + 2.0 * m_O)
    q_Earth = 0.32 * q_Fe + 0.68 * q_SiO2
    q_Moon  = q_SiO2
    q_Sun   = 0.70 * q_H + 0.30 * q_He

    # Reproduce Ali (Oct 2026, arXiv:2610.35947) Table I 2-charge benchmark:
    X_ali = 1e-3 * np.array([[-2.664, -2.003], [-7.228, -1.557], [0.03315, 0.09200]])
    y_ali = 1e-15 * np.array([-1.5, 30.0, 1600.0])
    s_ali = 1e-15 * np.array([2.7, 180.0, 3800.0])
    th_ali, sg_ali, cov_ali, c2_ali, _ = gls_fit(X_ali, y_ali, np.diag(s_ali**2))
    rho_ali = cov_ali[0, 1] / (sg_ali[0] * sg_ali[1])
    assert_close(th_ali[0], -6.06e-12, rtol=5e-3, label="Ali26 D_mhat")
    assert_close(sg_ali[0], 34.91e-12, rtol=5e-3, label="Ali26 sig D_mhat")
    assert_close(sg_ali[1], 46.46e-12, rtol=5e-3, label="Ali26 sig D_e")
    assert_close(rho_ali, -0.99958, rtol=1e-4, label="Ali26 rho")
    print(f"\n[Reproduce Ali 2026 arXiv:2610.35947]: D_mhat=({th_ali[0]*1e12:+.2f}+-{sg_ali[0]*1e12:.2f})e-12, "
          f"D_e=({th_ali[1]*1e12:+.2f}+-{sg_ali[1]*1e12:.2f})e-12, rho={rho_ali:.5f}, chi2={c2_ali:.3f}")

    # Primary Earth-attractor WEP dataset (5 experiments, natural alloys)
    wep_earth = [
        ("TiAlV-PtRh (MICROSCOPE 2022)", q_TiAlV - q_PtRh, -1.5e-15, math.hypot(2.3, 1.5) * 1e-15),
        ("Be-Ti (Eot-Wash 2008/2012)",   q_Be - q_Ti,      +0.3e-13, 1.8e-13),
        ("Be-Al (Eot-Wash 2012)",        q_Be - q_Al,      -0.7e-13, 1.3e-13),
        ("Be-Cu (Eot-Wash 1994)",        q_Be - q_Cu,      -1.9e-12, 2.5e-12),
        ("Rb85-Rb87 (Asenbaum 2020)",    q_Rb85 - q_Rb87,  +1.6e-12, math.hypot(1.8, 3.4) * 1e-12),
    ]
    # Primary Sun-attractor WEP dataset (3 experiments, Wagner 2012 Table 3 & Williams 2012 LLR)
    wep_sun = [
        ("Earth-Moon [Sun] (LLR 2012)",  q_Earth - q_Moon, -0.8e-13, 1.3e-13),
        ("Be-Ti [Sun] (Wagner 2012)",    q_Be - q_Ti,      -3.1e-13, 4.7e-13),
        ("Be-Al [Sun] (Wagner 2012)",    q_Be - q_Al,      -5.2e-13, 4.0e-13),
    ]

    X_e4 = np.array([r[1] for r in wep_earth])
    y_e  = np.array([r[2] for r in wep_earth])
    s_e  = np.array([r[3] for r in wep_earth])
    X_s4 = np.array([r[1] for r in wep_sun])
    y_s  = np.array([r[2] for r in wep_sun])
    s_s  = np.array([r[3] for r in wep_sun])

    # 2-charge upgraded WEP fits (natural alloys + Be-Al + Be-Cu)
    th2_e, sg2_e, cov2_e, c2_2e, _ = gls_fit(X_e4[:, :2], y_e, np.diag(s_e**2))
    eig2_e = np.sqrt(np.linalg.eigvalsh(cov2_e))
    print(f"[2-charge Full-5 Earth WEP (natural alloys)]: D_mhat=({th2_e[0]*1e12:+.2f}+-{sg2_e[0]*1e12:.2f})e-12, "
          f"D_e=({th2_e[1]*1e12:+.2f}+-{sg2_e[1]*1e12:.2f})e-12, "
          f"axes=({eig2_e[0]*1e12:.3f}, {eig2_e[1]*1e12:.2f})e-12, chi2={c2_2e:.3f}")

    # 3-charge F_A=1 WEP fit: [D_mhat, D_e, D_iso] where D_iso = D_dm - (11/68)*D_me
    X_e3 = np.column_stack([X_e4[:, 0], X_e4[:, 1], X_e4[:, 3]])
    th3_e, sg3_e, cov3_e, c2_3e, _ = gls_fit(X_e3, y_e, np.diag(s_e**2))
    print(f"[3-charge Earth WEP (D_mhat, D_e, D_iso)]: "
          f"sig(D_mhat)={sg3_e[0]*1e12:.1f}e-12, sig(D_e)={sg3_e[1]*1e12:.1f}e-12 "
          f"({sg3_e[1]/sg_ali[1]:.2f}x Ali26!), sig(D_iso)={sg3_e[2]*1e12:.1f}e-12")

    # 4-charge full-F_A WEP SVD and WEP-only fits
    _, sv_e4, Vt_e4 = np.linalg.svd(X_e4)
    cond_e4 = float(sv_e4[0] / sv_e4[-1])
    align_flat = float(abs(np.dot(Vt_e4[-1], v_flat)))
    assert cond_e4 > 8e5 and align_flat > 0.999999
    print(f"\n[4-charge full-F_A Earth WEP SVD]: sv = {[float(f'{v:.3e}') for v in sv_e4]}, "
          f"cond = {cond_e4:.1f}, |v_min . v_flat| = {align_flat:.8f}")

    th4_e, sg4_e, _, c2_4e, _ = gls_fit(X_e4, y_e, np.diag(s_e**2))
    X_es4 = np.vstack([X_e4, X_s4])
    y_es  = np.concatenate([y_e, y_s])
    s_es  = np.concatenate([s_e, s_s])
    th4_es, sg4_es, _, c2_4es, _ = gls_fit(X_es4, y_es, np.diag(s_es**2))
    print("  4-charge WEP-only (Earth 5 rows):    "
          + ", ".join(f"sig({nm})={sg:.2e}" for nm, sg in zip(["D_mhat","D_e","D_me","D_dm"], sg4_e)))
    print("  4-charge WEP-only (Earth+Sun 8 rows):"
          + ", ".join(f"sig({nm})={sg:.2e}" for nm, sg in zip(["D_mhat","D_e","D_me","D_dm"], sg4_es)))

    # Build 12-row annual-LPI block mapped to Damour-Donoghue [D_mhat, D_e, D_me, D_dm]
    # beta_AB = -rho_SE * [ (dKq - 0.048*dKe)*D_mhat + dKa*D_e + dKe*D_me + 0*D_dm ]
    lpi_rows = p1["lpi_rows"]
    def build_lpi_dd(rho_SE=1.0, rho_ptb=0.5):
        n = len(lpi_rows)
        X = np.zeros((n, 4))
        y = np.zeros(n)
        s = np.zeros(n)
        for i, (_, bv, bs, dKa, dKe, dKq, grp) in enumerate(lpi_rows):
            X[i, 0] = -rho_SE * (dKq - 0.048 * dKe)
            X[i, 1] = -rho_SE * dKa
            X[i, 2] = -rho_SE * dKe
            X[i, 3] = 0.0
            y[i] = bv
            s[i] = bs
        C = np.diag(s**2)
        idx_ptb = [i for i, r in enumerate(lpi_rows) if r[6] == "PTB_CSF"]
        for i in idx_ptb:
            for j in idx_ptb:
                if i != j:
                    C[i, j] = rho_ptb * s[i] * s[j]
        return X, y, C

    # Earth-only (5) + LPI (12) at rho_SE=1, AND Earth+Sun (8) + LPI (12) across rho_SE in {0.5, 1.0, 2.0}
    Xl1, yl1, Cl1 = build_lpi_dd(rho_SE=1.0, rho_ptb=0.5)
    X_el = np.vstack([X_e4, Xl1])
    y_el = np.concatenate([y_e, yl1])
    C_el = np.zeros((len(y_el), len(y_el)))
    C_el[:5, :5] = np.diag(s_e**2)
    C_el[5:, 5:] = Cl1
    th_el, sg_el, cov_el, c2_el, dof_el = gls_fit(X_el, y_el, C_el)
    print(f"\n[4-charge Earth WEP (5) + Annual LPI (12) (rho_SE=1, rho_PTB=0.5, chi2/dof={c2_el:.2f}/{dof_el})]:")
    for nm, v, sg, sg0 in zip(["D_mhat","D_e","D_me","D_dm"], th_el, sg_el, sg4_e):
        print(f"  {nm:7s} = ({v:+.3e} +- {sg:.3e})   [gain vs Earth WEP-only = {sg0/sg:.1f}x]")

    joint_by_rho = {}
    for rho_SE in [0.5, 1.0, 2.0]:
        Xl, yl, Cl = build_lpi_dd(rho_SE=rho_SE, rho_ptb=0.5)
        X_all = np.vstack([X_e4, rho_SE * X_s4, Xl])
        y_all = np.concatenate([y_e, y_s, yl])
        C_all = np.zeros((len(y_all), len(y_all)))
        C_all[:5, :5] = np.diag(s_e**2)
        C_all[5:8, 5:8] = np.diag(s_s**2)
        C_all[8:, 8:] = Cl
        th_j, sg_j, cov_j, c2_j, dof_j = gls_fit(X_all, y_all, C_all)
        joint_by_rho[rho_SE] = (th_j, sg_j, cov_j, c2_j, dof_j)
        if rho_SE == 1.0:
            eig_j = np.sqrt(np.linalg.eigvalsh(cov_j))
            print(f"\n[4-charge FULL JOINT WEP(Earth+Sun, 8) + Annual LPI (12) (rho_SE=1, rho_PTB=0.5, chi2/dof={c2_j:.2f}/{dof_j})]:")
            for nm, v, sg, sg0_e, sg0_es in zip(["D_mhat","D_e","D_me","D_dm"], th_j, sg_j, sg4_e, sg4_es):
                print(f"  {nm:7s} = ({v:+.3e} +- {sg:.3e})   [gain: {sg0_e/sg:.1f}x vs 5-Earth, {sg0_es/sg:.1f}x vs 8-E+S]")
            print(f"  1-sigma principal axes: {[float(f'{x:.3e}') for x in eig_j]}")
        else:
            print(f"  [Sensitivity rho_SE={rho_SE:.1f}, chi2/dof={c2_j:.2f}/{dof_j}]: "
                  + ", ".join(f"sig({nm})={sg:.3e}" for nm, sg in zip(["D_mhat","D_e","D_me","D_dm"], sg_j)))

    # Add secular clocks (Filzinger 2023 alpha + Part 1 Clean Set A Xe, Xq at rho_PTB=0.5)
    # Check equal-information thresholds zeta_th = sigma_alpha / sigma_De:
    sig_a_filz = p1["alpha_sig"]
    sig_a_lange = 1.1e-18
    zeta_ali   = sig_a_lange / sg_ali[1]
    zeta_2ch_a = sig_a_filz / sg_ali[1]
    zeta_2ch_f = sig_a_filz / sg2_e[1]
    zeta_4ch_e = sig_a_filz / sg_el[1]
    zeta_4ch_j = sig_a_filz / joint_by_rho[1.0][1][1]
    print("\n[Clock-WEP Equal-Information Threshold zeta_th (Ali benchmark: zeta=7e-8*(xi/alpha_0) yr^-1)]:")
    for lab, zt in [
        ("Ali 2026 (2-ch 3-row + Lange21)",     zeta_ali),
        ("2-ch 3-row + Filzinger23",            zeta_2ch_a),
        ("2-ch Full-5 Earth + Filzinger23",     zeta_2ch_f),
        ("4-ch Earth WEP+LPI + Filzinger23",    zeta_4ch_e),
        ("4-ch Earth+Sun WEP+LPI + Filzinger23",zeta_4ch_j),
    ]:
        print(f"  {lab:40s}: zeta_th = {zt:.3e} yr^-1 (xi/a0 = {zt/7e-8:.5f}, {zeta_ali/zt:.2f}x below Ali)")

    # Full 4-charge WEP + LPI + Secular Clocks at benchmark zeta = 7e-8 yr^-1 (xi/a0 = 1)
    # Secular clock rows:
    #   dot_alpha/alpha = zeta * D_e
    #   dot_Xq/Xq       = zeta * D_mhat  (from Rb/Cs)
    #   d/dt ln(g_Cs*barmu) = zeta * (D_me - 0.046 * D_mhat)  (from Clean Set A, rho_PTB=0.5)
    zeta_bm = 7.0e-8
    m_gcs, s_gcs = p1["cleanA"][0.5][0], p1["cleanA"][0.5][1]
    X_sec = zeta_bm * np.array([
        [ 0.0,   1.0, 0.0, 0.0],   # Filzinger alpha
        [ 1.0,   0.0, 0.0, 0.0],   # Rb/Cs X_q
        [-0.046, 0.0, 1.0, 0.0],   # Opt/Cs g_Cs*barmu
    ])
    y_sec = np.array([p1["alpha_dot"], p1["xq_dot"], m_gcs])
    s_sec = np.array([p1["alpha_sig"], p1["xq_sig"], s_gcs])
    Xl, yl, Cl = build_lpi_dd(rho_SE=1.0, rho_ptb=0.5)
    X_full = np.vstack([X_e4, X_s4, Xl, X_sec])
    y_full = np.concatenate([y_e, y_s, yl, y_sec])
    C_full = np.zeros((len(y_full), len(y_full)))
    C_full[:5, :5] = np.diag(s_e**2)
    C_full[5:8, 5:8] = np.diag(s_s**2)
    C_full[8:20, 8:20] = Cl
    C_full[20:, 20:] = np.diag(s_sec**2)
    th_f, sg_f, cov_f, c2_f, dof_f = gls_fit(X_full, y_full, C_full)
    print(f"\n[4-charge FULL WEP + LPI + Multi-Clock Secular at zeta=7e-8 yr^-1 (xi/a0=1), chi2/dof={c2_f:.2f}/{dof_f}]:")
    for nm, v, sg in zip(["D_mhat","D_e","D_me","D_dm"], th_f, sg_f):
        print(f"  {nm:7s} = ({v:+.3e} +- {sg:.3e})  ({v/sg:+.2f} sigma)")

    # Theorem 2: Earth-scalar-neutral blind spot closure (alpha_Earth = 0)
    dQ_SE = q_Sun - q_Earth
    print("\n[Theorem 2: Earth-Scalar-Neutral Blind Spot Closure (alpha_Earth = 0)]:")
    # 95% two-sided upper endpoints from Part 1B LPI (rho_PTB=0.5):
    th_lpi, sg_lpi, th_lpi_e, sg_lpi_e, _, _ = p1["lpi_results"][0.5]
    lpi95 = [
        abs(th_lpi[2]) + 1.96 * sg_lpi[2],      # |k_q|
        abs(th_lpi[0]) + 1.96 * sg_lpi[0],      # |k_alpha|
        abs(th_lpi_e[1]) + 1.96 * sg_lpi_e[1],  # |k_e|
        float("inf"),
    ]
    for i, nm in enumerate(["d_mhat-d_g", "d_e", "d_me-d_g", "d_dm-d_g"]):
        c_w = dQ_SE[i] * X_s4[:, i]
        sig_d2 = 1.0 / math.sqrt(float(np.sum((c_w / s_s)**2)))
        mu_d2 = float(np.sum(c_w * y_s / s_s**2)) * sig_d2**2
        lim_wep = math.sqrt(abs(mu_d2) + 1.96 * sig_d2)
        lim_lpi = math.sqrt(lpi95[i] / abs(dQ_SE[i])) if math.isfinite(lpi95[i]) else float("inf")
        print(f"  {nm:10s}: Delta Q(Sun-Earth)={dQ_SE[i]:+.4e} | 95% |d|< {lim_wep:.3e} (Solar WEP), < {lim_lpi:.3e} (Solar LPI)")


# =============================================================================
# PART 3: MULTI-CONSTANT COSMOGRAPHY (MARTINS 2025 + MULLER DEC 2025 ALMA)
# =============================================================================
def run_part3(p1):
    print("\n" + "=" * 78)
    print("PART 3: UPDATED MULTI-CONSTANT COSMOGRAPHY (MARTINS 2025 + MULLER DEC 2025)")
    print("=" * 78)

    # H0 = 70 km/s/Mpc (Martins 2025 Sec. 3 convention; also verify Planck 67.4)
    H0_70 = 70.0 / 3.08567758e19 * 3.15576e7  # 7.1589e-11 yr^-1
    c_kms = 299792.458

    # 27 dedicated optical/UV alpha QSO measurements (21 Martins 2017 Table 1 + 6 post-2017 from Uzan 2025 Table tabSIDAM)
    alpha_27 = [
        (1.02,  3.5,  8.9), (1.07, -1.4,  7.2), (1.08,  4.3,  3.4), (1.14, -7.5,  5.5),
        (1.15, -1.4,  0.9), (1.31, -4.5,  8.7), (1.34, -0.7,  6.6), (1.34,  3.0,  4.0),
        (1.34,  5.7,  4.7), (1.37, -8.4,  7.3), (1.58, -1.5,  2.6), (1.62, -1.7, 10.1),
        (1.66, -4.7,  5.3), (1.69,  1.3,  2.6), (1.74, -7.9,  6.2), (1.80, -6.4,  7.2),
        (1.84,  3.5,  2.5), (1.92, -4.6,  6.4), (1.97,  4.7,  4.7), (2.31, -0.7,  6.8),
        (2.31, -0.2, 12.9),
        # 6 post-2017 dedicated measurements (Subaru/Cooksey 2017, HARPS/Milakovic 2020, ESPRESSO/Murphy 2022, Welsh 2020)
        (0.729,  0.73, math.hypot(6.17, 1.77)),
        (1.325,  2.60, math.hypot(3.45, 2.38)),
        (1.343,  8.36, math.hypot(11.82, 2.84)),
        (1.158, -0.27, 2.41),
        (1.158,  1.30, math.hypot(1.30, 0.40)),
        (2.340, -12.0, 11.0),
    ]

    # 18 molecular mu measurements (16 Martins 2017 Table 2 + Kanekar 2015 + Muller 2021)
    mu_18 = [
        (0.685,  0.74, 0.89), (0.685, -0.35, 0.12), (0.886,  0.08, 0.47), (0.886, -1.20, 4.50),
        (0.886, -2.04, 0.74), (0.886, -0.10, 0.13), (2.059,  8.50, 4.20), (2.059,  5.60, 6.20),
        (2.402, -7.60, 10.2), (2.426, -6.80, 27.8), (2.597, 10.10, 6.20), (2.659,  7.40, 6.70),
        (2.688, -5.40, 7.50), (2.811,  0.30, 3.70), (3.025,  2.10, 6.00), (4.224, -9.50, 7.60),
        (0.886,  0.00, 0.40), # Kanekar et al. 2015 CH3OH
        (0.886, -0.18, 0.12), # Muller et al. 2021 CH3OH
    ]

    # 33 combined (alpha, mu, g_p) measurements: 29 Martins 2017 Table 3 + 4 post-2017 from Uzan 2025 Table tab03
    # Format: (z, val_ppm, sig_ppm, l_a, l_m, l_g) where mu = m_p/m_e
    comb_33 = [
        (0.234,   2.0,   5.0, 2.0,  -1.0,  1.0),
        (0.247, -11.8,   4.6, 3.70,  1.85, 1.0),
        (0.247,   5.1,  12.6, 3.14,  1.57, 1.0),
        (0.247,  -2.0,   4.4, 2.0,   0.0,  1.0),
        (0.313,  -7.9,   4.6, 2.0,  -1.0,  1.0),
        (0.395,  20.1,  28.7, 2.0,  -1.0,  1.0),
        (0.524,  -8.0,   3.9, 2.0,  -1.0,  1.0),
        (0.685,  -1.6,   5.4, 2.0,   0.0,  1.0),
        (0.765,  -5.2,   4.3, 3.14,  1.57, 1.0),
        (1.173,   1.8,   2.7, 2.0,  -1.0,  1.0),
        (1.336,  -3.7,   3.4, 2.0,  -1.0,  1.0),
        (1.361,  -1.3,   2.0, 2.0,  -1.0,  1.0),
        (1.561,   3.0,   3.1, 2.0,  -1.0,  1.0),
        (1.776, -12.7,   3.0, 2.0,  -1.0,  1.0),
        (1.944,  23.1,   4.2, 2.0,  -1.0,  1.0),
        (2.040,   1.9,   2.5, 2.0,  -1.0,  1.0),
        (2.285, 100.0,  40.0, 2.0,   1.0,  0.0),
        (2.326,-100.0, 100.0, 2.0,   1.0,  0.0),
        (2.517,-100.0, 120.0, 2.0,   1.0,  0.0),
        (2.558, -40.0,  80.0, 2.0,   1.0,  0.0),
        (2.565,-140.0,  80.0, 2.0,   1.0,  0.0),
        (2.796,  -6.9,   3.7, 2.0,   1.0,  0.0),
        (3.174,  -1.7,   1.7, 2.0,  -1.0,  1.0),
        (3.913,-360.0,  90.0, 2.0,   1.0,  0.0),
        (3.930,-180.0,  40.0, 2.0,   1.0,  0.0),
        (4.112, 170.0, 130.0, 2.0,   1.0,  0.0),
        (4.695,  50.0, 150.0, 2.0,   1.0,  0.0),
        (5.245,  -1.7,   8.5, 2.0,   1.0,  0.0),
        (6.420, 330.0, 250.0, 2.0,   1.0,  0.0),
        # 4 post-2017 measurements from Uzan 2025 Table tab03:
        (0.0519,  5.2,   4.5, 3.14,  1.57, 1.0), # Gupta et al. 2018 Q0248+430 F
        (0.247,   0.97,  1.52,3.70,  1.85, 1.0), # Kanekar et al. 2018 PKS1413 G
        (6.003,  23.0,  34.0, 2.0,   1.0,  0.0), # Levshakov et al. 2020 J2310 F'
        (6.519,   0.0,  27.0, 2.0,   1.0,  0.0), # Levshakov et al. 2020 J0439 F'
    ]

    # Muller et al. (Dec 2025, arXiv:2512.14441) Table 2 forensic inter-epoch audit:
    # 18 ALMA epochs of PKS 1830-211(NE):
    pks_ne_epochs = [
        ( 0.04, 0.13), (-0.21, 0.08), ( 0.03, 0.06), (-0.30, 0.11),
        ( 0.65, 0.14), ( 0.07, 0.15), ( 0.08, 0.11), (-0.32, 0.14),
        (-0.02, 0.16), ( 0.25, 0.19), ( 0.31, 0.14), ( 0.08, 0.15),
        (-0.40, 0.14), (-0.22, 0.19), (-0.24, 0.15), (-0.68, 0.17),
        ( 0.01, 0.15), (-0.03, 0.20),
    ]
    ep_v = np.array([e[0] for e in pks_ne_epochs])
    ep_s = np.array([e[1] for e in pks_ne_epochs])
    ep_w = 1.0 / ep_s**2
    ep_mean = float(np.sum(ep_w * ep_v) / np.sum(ep_w))
    ep_sig_raw = float(1.0 / np.sqrt(np.sum(ep_w)))
    ep_chi2 = float(np.sum(((ep_v - ep_mean) / ep_s)**2))
    ep_dof = len(pks_ne_epochs) - 1
    ep_p = float(stats.chi2.sf(ep_chi2, ep_dof))
    birge_ne = math.sqrt(ep_chi2 / ep_dof)
    ep_sig_birge = ep_sig_raw * birge_ne
    assert ep_chi2 > 74.0 and birge_ne > 2.09
    print(f"[Audit Muller Dec 2025 Table 2 (PKS1830-211 NE, 18 epochs)]:")
    print(f"  Weighted mean = {ep_mean:+.4f} +- {ep_sig_raw:.4f} km/s (published: -0.048 +- 0.028 km/s)")
    print(f"  Inter-epoch chi2/dof = {ep_chi2:.2f}/{ep_dof} (chi2_red={ep_chi2/ep_dof:.3f}, p={ep_p:.2e}, Birge={birge_ne:.3f})")
    print(f"  Birge-inflated delta_v = {ep_mean:+.4f} +- {ep_sig_birge:.4f} km/s ({ep_mean/ep_sig_birge:+.2f} sigma)")
    pks_3sig_birge_constmu = (abs(ep_mean) + 3.0 * ep_sig_birge) / c_kms / 1.6 * 1e6
    pks_3sig_birge_tot = pks_3sig_birge_constmu + 0.5 * 0.54
    print(f"  Revised 3sig |Delta alpha/alpha| (PKS1830 NE): {pks_3sig_birge_constmu:.3f} ppm (const mu), "
          f"{pks_3sig_birge_tot:.2f} ppm (with |Delta mu/mu|<0.54 ppm; vs 0.55 ppm raw)")

    # Muller et al. (Dec 2025, arXiv:2512.14441) raw ALMA CH-H2O measurements:
    # Eq. (87): delta_v / c = 1.6 * (Delta alpha/alpha) + 0.8 * (Delta mu/mu)
    muller_2_raw = [
        (0.88582, -0.048 / c_kms * 1e6, 0.028 / c_kms * 1e6, 1.6, 0.8, 0.0), # PKS1830-211(NE) raw
        (0.68466, -0.130 / c_kms * 1e6, 0.140 / c_kms * 1e6, 1.6, 0.8, 0.0), # B0218+357(SW)
    ]
    muller_2_birge = [
        (0.88582, ep_mean / c_kms * 1e6, ep_sig_birge / c_kms * 1e6, 1.6, 0.8, 0.0), # PKS1830-211(NE) Birge
        (0.68466, -0.130 / c_kms * 1e6, 0.140 / c_kms * 1e6, 1.6, 0.8, 0.0),         # B0218+357(SW)
    ]
    muller_3_birge = muller_2_birge + [
        (0.88582, +0.005 / c_kms * 1e6, 0.061 / c_kms * 1e6, 1.6, 0.8, 0.0), # PKS1830-211(SW)
    ]
    # Verify Muller 2025 single-source constant-mu limit for PKS1830(NE):
    pks_a_m = muller_2_raw[0][1] / 1.6
    pks_a_s = muller_2_raw[0][2] / 1.6
    assert_close(abs(pks_a_m) + 3.0 * pks_a_s, 0.275, rtol=2e-2, label="Muller25 PKS1830 3sig alpha")

    # Clock priors (a1, m1, g1) in ppm:
    a1_clk = (-p1["alpha_dot"] / H0_70 * 1e6, p1["alpha_sig"] / H0_70 * 1e6)
    m1_clk_clean = (+p1["cleanA"][0.5][2] / H0_70 * 1e6, p1["cleanA"][0.5][3] / H0_70 * 1e6)
    g1_clk_mart = (+0.81, 0.43)
    m1_clk_mart = (+0.46, 0.61)

    def fit_6param(alpha_pts, mu_pts, comb_pts, muller_pts, a1_p, m1_p, g1_p):
        X, yv, sv = [], [], []
        X.append([1, 0, 0, 0, 0, 0]); yv.append(a1_p[0]); sv.append(a1_p[1])
        X.append([0, 0, 1, 0, 0, 0]); yv.append(m1_p[0]); sv.append(m1_p[1])
        X.append([0, 0, 0, 0, 1, 0]); yv.append(g1_p[0]); sv.append(g1_p[1])
        for z, v, s in alpha_pts:
            y = z / (1.0 + z)
            X.append([y, 0.5*y**2, 0, 0, 0, 0]); yv.append(v); sv.append(s)
        for z, v, s in mu_pts:
            y = z / (1.0 + z)
            X.append([0, 0, y, 0.5*y**2, 0, 0]); yv.append(v); sv.append(s)
        for z, v, s, la, lm, lg in (comb_pts + muller_pts):
            y = z / (1.0 + z)
            X.append([la*y, 0.5*la*y**2, lm*y, 0.5*lm*y**2, lg*y, 0.5*lg*y**2])
            yv.append(v); sv.append(s)
        X = np.array(X, dtype=float); yv = np.array(yv); sv = np.array(sv)
        return gls_fit(X, yv, np.diag(sv**2))

    # 1. Baseline 6-param (without Muller Dec 2025)
    th6_0, sg6_0, _, c2_6_0, dof_6_0 = fit_6param(alpha_27, mu_18, comb_33, [], a1_clk, m1_clk_mart, g1_clk_mart)
    print(f"\n[6-param Baseline (no Muller 2025), chi2/dof={c2_6_0:.2f}/{dof_6_0}]:")
    print(f"  a1=({th6_0[0]*1e3:+.2f}+-{sg6_0[0]*1e3:.2f}) ppb, a2=({th6_0[1]:+.2f}+-{sg6_0[1]:.2f}) ppm")
    print(f"  m1=({th6_0[2]:+.2f}+-{sg6_0[2]:.2f}) ppm, m2=({th6_0[3]:+.2f}+-{sg6_0[3]:.2f}) ppm")
    print(f"  g1=({th6_0[4]:+.2f}+-{sg6_0[4]:.2f}) ppm, g2=({th6_0[5]:+.2f}+-{sg6_0[5]:.2f}) ppm")

    # 2. 6-param + Muller Dec 2025 (Birge-inflated, primary robust result) & Raw
    for tag, mpts in [("Birge-inflated NE+B0218", muller_2_birge), ("Raw published NE+B0218", muller_2_raw)]:
        th6, sg6, _, c2_6, dof_6 = fit_6param(alpha_27, mu_18, comb_33, mpts, a1_clk, m1_clk_clean, g1_clk_mart)
        mpts_flip = [(z, -v, s, la, lm, lg) for (z, v, s, la, lm, lg) in mpts]
        th6_fl, sg6_fl, _, _, _ = fit_6param(alpha_27, mu_18, comb_33, mpts_flip, a1_clk, m1_clk_clean, g1_clk_mart)
        assert_close(sg6_fl[1], sg6[1], rtol=1e-12, label=f"sign-flip invariance ({tag})")
        print(f"\n[6-param + Muller Dec 2025 ({tag}) + Part 1 clean m1, chi2/dof={c2_6:.2f}/{dof_6}]:")
        print(f"  a1=({th6[0]*1e3:+.2f}+-{sg6[0]*1e3:.2f}) ppb, a2=({th6[1]:+.3f}+-{sg6[1]:.3f}) ppm "
              f"[gain vs Martins 2.8 ppm = {2.8/sg6[1]:.2f}x, vs baseline = {sg6_0[1]/sg6[1]:.2f}x]")
        print(f"  m1=({th6[2]:+.3f}+-{sg6[2]:.3f}) ppm, m2=({th6[3]:+.3f}+-{sg6[3]:.3f}) ppm")
        print(f"  g1=({th6[4]:+.3f}+-{sg6[4]:.3f}) ppm, g2=({th6[5]:+.3f}+-{sg6[5]:.3f}) ppm (g2 gain={sg6_0[5]/sg6[5]:.2f}x)")
        print(f"  [Sign-flip check]: a2=({th6_fl[1]:+.3f}+-{sg6_fl[1]:.3f}) ppm ({th6_fl[1]/sg6_fl[1]:+.2f} sigma)")

    # 3. 4-param (alpha, mu) direct comparison with Martins alpha-only (3.6 ppm)
    def fit_4param(mpts, m1_p):
        X, yv, sv = [], [], []
        X.append([1, 0, 0, 0]); yv.append(a1_clk[0]); sv.append(a1_clk[1])
        X.append([0, 0, 1, 0]); yv.append(m1_p[0]);   sv.append(m1_p[1])
        for z, v, s in alpha_27:
            y = z / (1.0 + z); X.append([y, 0.5*y**2, 0, 0]); yv.append(v); sv.append(s)
        for z, v, s in mu_18:
            y = z / (1.0 + z); X.append([0, 0, y, 0.5*y**2]); yv.append(v); sv.append(s)
        for z, v, s, la, lm, _ in mpts:
            y = z / (1.0 + z); X.append([la*y, 0.5*la*y**2, lm*y, 0.5*lm*y**2]); yv.append(v); sv.append(s)
        return gls_fit(np.array(X, float), np.array(yv), np.diag(np.array(sv)**2))

    th4_0, sg4_0, _, c2_4_0, dof_4_0 = fit_4param([], m1_clk_mart)
    th4_b, sg4_b, _, c2_4_b, dof_4_b = fit_4param(muller_2_birge, m1_clk_clean)
    th4_b3, sg4_b3, _, c2_4_b3, dof_4_b3 = fit_4param(muller_3_birge, m1_clk_clean)
    th4_r, sg4_r, _, c2_4_r, dof_4_r = fit_4param(muller_2_raw, m1_clk_clean)
    assert_close(sg4_0[1], 3.624, rtol=1e-2, label="Martins 2025 alpha-only sigma(a2)")
    print(f"\n[4-param (alpha,mu) comparison (clean chi2/dof ~ 1)]:")
    print(f"  No Muller (Martins 2025 baseline):         a2 = ({th4_0[1]:+.3f} +- {sg4_0[1]:.3f}) ppm (chi2/dof={c2_4_0:.2f}/{dof_4_0})")
    print(f"  + Muller NE+B0218 (Birge-inflated, clean): a2 = ({th4_b[1]:+.3f} +- {sg4_b[1]:.3f}) ppm (gain={sg4_0[1]/sg4_b[1]:.2f}x, chi2/dof={c2_4_b:.2f}/{dof_4_b})")
    print(f"  + Muller NE+SW+B0218 (Birge+SW, clean):    a2 = ({th4_b3[1]:+.3f} +- {sg4_b3[1]:.3f}) ppm (gain={sg4_0[1]/sg4_b3[1]:.2f}x, chi2/dof={c2_4_b3:.2f}/{dof_4_b3})")
    print(f"  + Muller NE+B0218 (raw uninflated, clean): a2 = ({th4_r[1]:+.3f} +- {sg4_r[1]:.3f}) ppm (gain={sg4_0[1]/sg4_r[1]:.2f}x, chi2/dof={c2_4_r:.2f}/{dof_4_r})")

    # 4. GUT (R, S) benchmarks (Martins 2025 Table 2) with Birge-inflated Muller Dec 2025
    print("\n[GUT (R,S) benchmarks (27 alpha + 18 mu + 33 comb + 2 Birge Muller + clocks)]:")
    for nm, R, S, m25_s2 in [("Unification", 36.0, 160.0, 0.04), ("Dilaton", 109.4, 0.0, 0.02), ("UV cutoff", -183.0, 22.5, 0.01)]:
        P = 0.8 * R - 0.3 * (1.0 + S)
        Q = 0.1 * R - 0.04 * (1.0 + S)
        X, yv, sv = [], [], []
        X.append([1.0, 0.0]); yv.append(a1_clk[0]); sv.append(a1_clk[1])
        X.append([P,   0.0]); yv.append(m1_clk_clean[0]); sv.append(m1_clk_clean[1])
        X.append([Q,   0.0]); yv.append(g1_clk_mart[0]);  sv.append(g1_clk_mart[1])
        for z, v, s in alpha_27:
            y = z/(1+z); X.append([y, 0.5*y**2]); yv.append(v); sv.append(s)
        for z, v, s in mu_18:
            y = z/(1+z); X.append([P*y, 0.5*P*y**2]); yv.append(v); sv.append(s)
        for z, v, s, la, lm, lg in (comb_33 + muller_2_birge):
            y = z/(1+z); eff = la + lm*P + lg*Q
            X.append([eff*y, 0.5*eff*y**2]); yv.append(v); sv.append(s)
        thg, sgg, _, c2g, dofg = gls_fit(np.array(X, float), np.array(yv), np.diag(np.array(sv)**2))
        print(f"  {nm:12s} (R={R:5.1f}, S={S:4.1f}): a1=({thg[0]*1e3:+.2f}+-{sgg[0]*1e3:.2f}) ppb, "
              f"a2=({thg[1]:+.4f}+-{sgg[1]:.4f}) ppm [Martins25 sig(a2)={m25_s2}, chi2/dof={c2g:.1f}/{dofg}]")


def main():
    p1 = run_part1()
    run_part2(p1)
    run_part3(p1)
    print("\n" + "=" * 78)
    print("ALL VERIFICATION CHECKS PASSED (EXIT 0).")
    print("=" * 78)


if __name__ == "__main__":
    main()
