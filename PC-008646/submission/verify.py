#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-008646 (PC-8646):
"Particle versus gravitational-wave emission by much larger local-string loops"

Reproduces every analytic identity, numerical integral, BPS vortex & bound-mode
BVP solution, lattice calibration & finite-volume regression, massive Kalb-Ramond
asymptotic calculation, finite-core form-factor & UV-cutoff sensitivity analysis,
gravitational-wave comparison, and multi-regime model estimate reported in SOLUTION.md.

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external files).
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
import warnings
import numpy as np
from scipy import integrate, linalg, optimize, sparse, special, stats
from scipy.sparse import linalg as spla

# Treat numerical/SciPy warnings as errors during verification
warnings.filterwarnings("error", category=RuntimeWarning)

# =============================================================================
# VERBATIM PUBLISHED LATTICE DATA FROM Baeza-Ballesteros et al. (arXiv:2408.02364v2,
# Phys. Rev. D 112, 043540 (2025), DOI: 10.1103/ym9p-scmw, Appendix A, Tables I-II)
# =============================================================================

# Table I, Type I (14 artificial loops):
# columns: (v1, v2, L_B_tilde, N, dx_tilde, L_av0_tilde, E_av0_tilde, dtau_dec)
TABLE_I_TYPE1 = np.array([
    (0.6, 0.6, 126.0, 672.0, 0.1875, 272.8, 620.4, 1902.4),
    (0.6, 0.6, 147.0, 784.0, 0.1875, 319.9, 723.0, 2594.2),
    (0.6, 0.6, 168.0, 896.0, 0.1875, 361.3, 819.9, 3322.4),
    (0.6, 0.6, 189.0, 1008.0, 0.1875, 405.9, 921.7, 4181.5),
    (0.6, 0.6, 210.0, 1120.0, 0.1875, 451.9, 1029.3, 5180.4),
    (0.6, 0.6, 98.0, 784.0, 0.125, 181.9, 408.4, 794.0),
    (0.6, 0.6, 98.0, 784.0, 0.125, 239.0, 540.6, 1429.9),
    (0.6, 0.6, 98.0, 784.0, 0.125, 296.6, 678.3, 2214.0),
    (0.3, 0.6, 126.0, 672.0, 0.1875, 213.8, 480.7, 1088.4),
    (0.3, 0.6, 147.0, 784.0, 0.1875, 250.9, 562.1, 1603.9),
    (0.3, 0.6, 168.0, 896.0, 0.1875, 286.1, 643.9, 2066.4),
    (0.3, 0.6, 189.0, 1008.0, 0.1875, 322.6, 724.2, 2721.3),
    (0.3, 0.6, 210.0, 1120.0, 0.1875, 354.0, 801.1, 3243.2),
    (0.3, 0.6, 252.0, 1344.0, 0.1875, 408.5, 936.3, 4382.9),
], dtype=float)

# Table I, Type II (6 rows printed in arXiv:2408.02364v2):
# columns: (L_B_tilde, N, dx_tilde, L_av0_tilde, E_av0_tilde, dtau_dec)
TABLE_I_TYPE2 = np.array([
    (126.0, 672.0, 0.1875, 213.8, 480.7, 1088.4),
    (147.0, 784.0, 0.1875, 250.9, 562.1, 1603.9),
    (168.0, 896.0, 0.1875, 286.1, 643.9, 2066.4),
    (189.0, 1008.0, 0.1875, 322.6, 724.2, 2721.3),
    (210.0, 1120.0, 0.1875, 354.0, 801.1, 3243.2),
    (252.0, 1344.0, 0.1875, 408.5, 936.3, 4382.9),
], dtype=float)

# Table II, Network loops (all 69 loops):
# columns: (L_B_tilde, N, dx_tilde, ell_str_tilde, L0_tilde, E_str0_tilde, dtau_dec)
TABLE_II_NETWORK = np.array([
    (560.0, 2240.0, 0.25, 50.0, 4144.3, 7747.7, 874.0),
    (700.0, 2800.0, 0.25, 70.0, 4046.3, 8288.2, 959.0),
    (560.0, 2240.0, 0.25, 50.0, 3692.7, 6928.4, 1004.0),
    (560.0, 2240.0, 0.25, 50.0, 3526.0, 7201.9, 1054.0),
    (560.0, 2240.0, 0.25, 50.0, 3399.7, 6429.5, 759.0),
    (700.0, 2800.0, 0.25, 70.0, 3320.7, 6557.8, 929.0),
    (560.0, 2240.0, 0.25, 50.0, 3320.7, 6343.7, 944.0),
    (560.0, 2240.0, 0.25, 50.0, 3293.3, 6556.6, 1114.0),
    (560.0, 2240.0, 0.25, 50.0, 3284.3, 6322.0, 939.0),
    (560.0, 2240.0, 0.25, 50.0, 3152.0, 6121.0, 769.0),
    (560.0, 2240.0, 0.25, 60.0, 2995.0, 5737.3, 749.0),
    (560.0, 2240.0, 0.25, 40.0, 2929.7, 5605.3, 749.0),
    (560.0, 2240.0, 0.25, 50.0, 2845.7, 5184.0, 619.0),
    (256.0, 1024.0, 0.25, 15.0, 2441.0, 4511.4, 474.0),
    (280.0, 1120.0, 0.25, 20.0, 2429.3, 4302.9, 497.0),
    (240.0, 960.0, 0.25, 15.0, 2306.0, 4482.2, 421.0),
    (288.0, 1152.0, 0.25, 20.0, 2165.0, 3991.9, 454.0),
    (280.0, 1120.0, 0.25, 20.0, 2160.0, 4116.1, 377.0),
    (256.0, 1024.0, 0.25, 15.0, 2140.0, 4238.0, 414.0),
    (280.0, 1120.0, 0.25, 20.0, 2060.0, 3955.6, 393.0),
    (560.0, 2240.0, 0.25, 40.0, 1828.0, 3505.6, 514.0),
    (280.0, 1120.0, 0.25, 20.0, 1821.7, 3457.9, 443.0),
    (256.0, 1024.0, 0.25, 15.0, 1774.0, 3526.3, 311.0),
    (384.0, 1536.0, 0.25, 40.0, 1763.0, 3463.9, 430.0),
    (256.0, 1024.0, 0.25, 10.0, 1741.0, 3335.8, 449.0),
    (240.0, 960.0, 0.25, 20.0, 1738.0, 3476.7, 321.0),
    (240.0, 960.0, 0.25, 20.0, 1727.0, 3289.9, 380.0),
    (384.0, 1536.0, 0.25, 40.0, 1677.7, 3145.2, 373.0),
    (224.0, 896.0, 0.25, 12.0, 1646.0, 3012.6, 352.0),
    (256.0, 1024.0, 0.25, 15.0, 1624.0, 3055.4, 385.0),
    (560.0, 2240.0, 0.25, 50.0, 1593.0, 3242.7, 454.0),
    (280.0, 1120.0, 0.25, 20.0, 1503.0, 2698.9, 397.0),
    (224.0, 896.0, 0.25, 12.0, 1476.0, 2914.1, 332.0),
    (256.0, 1024.0, 0.25, 10.0, 1436.3, 2788.8, 343.0),
    (256.0, 1024.0, 0.25, 15.0, 1346.7, 2588.0, 440.0),
    (256.0, 1024.0, 0.25, 15.0, 1297.3, 2458.9, 252.0),
    (256.0, 1024.0, 0.25, 15.0, 1289.0, 2282.3, 304.0),
    (256.0, 1024.0, 0.25, 15.0, 1224.0, 2299.2, 330.0),
    (256.0, 1024.0, 0.25, 15.0, 1183.0, 2222.1, 337.0),
    (256.0, 1024.0, 0.25, 10.0, 1181.3, 2327.6, 359.0),
    (256.0, 1024.0, 0.25, 10.0, 1181.0, 2289.3, 358.0),
    (256.0, 1024.0, 0.25, 10.0, 1117.7, 2226.1, 362.0),
    (256.0, 1024.0, 0.25, 15.0, 1054.7, 2068.8, 262.0),
    (224.0, 896.0, 0.25, 12.0, 1053.0, 2075.0, 217.0),
    (256.0, 1024.0, 0.25, 15.0, 1020.7, 2027.1, 277.0),
    (128.0, 512.0, 0.25, 8.0, 1019.0, 2032.9, 213.0),
    (256.0, 1024.0, 0.25, 15.0, 1007.0, 1993.2, 369.0),
    (224.0, 896.0, 0.25, 12.0, 992.0, 1929.4, 278.0),
    (256.0, 1024.0, 0.25, 15.0, 979.3, 2130.6, 266.0),
    (256.0, 1024.0, 0.25, 15.0, 922.0, 1779.3, 273.0),
    (224.0, 896.0, 0.25, 12.0, 920.0, 1582.0, 252.0),
    (280.0, 1120.0, 0.25, 20.0, 874.7, 1821.4, 223.0),
    (128.0, 512.0, 0.25, 10.0, 848.3, 1622.7, 209.0),
    (256.0, 1024.0, 0.25, 15.0, 817.3, 1655.0, 217.0),
    (256.0, 1024.0, 0.25, 15.0, 793.0, 1554.3, 273.0),
    (256.0, 1024.0, 0.25, 10.0, 776.0, 1573.9, 205.0),
    (240.0, 960.0, 0.25, 20.0, 759.0, 1748.0, 196.0),
    (128.0, 512.0, 0.25, 12.0, 704.7, 1424.6, 175.0),
    (256.0, 1024.0, 0.25, 15.0, 689.0, 1340.3, 200.0),
    (128.0, 512.0, 0.25, 15.0, 684.7, 1280.5, 164.0),
    (128.0, 512.0, 0.25, 10.0, 633.7, 1305.9, 139.0),
    (128.0, 512.0, 0.25, 15.0, 614.7, 1163.0, 147.0),
    (128.0, 512.0, 0.25, 12.0, 612.0, 1213.8, 146.0),
    (160.0, 1280.0, 0.125, 20.0, 607.8, 1244.7, 181.0),
    (128.0, 512.0, 0.25, 12.0, 551.7, 1118.3, 142.0),
    (384.0, 1536.0, 0.25, 40.0, 455.7, 986.8, 134.0),
    (128.0, 512.0, 0.25, 15.0, 432.3, 843.6, 127.0),
    (128.0, 512.0, 0.25, 8.0, 226.3, 508.7, 60.0),
    (128.0, 512.0, 0.25, 12.0, 201.3, 452.3, 40.0),
], dtype=float)


def ols(X, y):
    """Ordinary least squares returning (beta, se, t_stats, r2)."""
    beta, _, _, _ = linalg.lstsq(X, y)
    resid = y - X @ beta
    n, p = X.shape
    s2 = np.sum(resid**2) / (n - p)
    cov = s2 * linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    tvals = beta / se
    r2 = 1.0 - np.sum(resid**2) / np.sum((y - np.mean(y))**2)
    return beta, se, tvals, r2


# =============================================================================
# SECTION 1: BPS VORTEX BVP, WEIGHT BIAS mu/mu_W, BOOST INVARIANCE & FLUX CORE
# =============================================================================

def run_section_1():
    print("=" * 78)
    print("SECTION 1: BPS VORTEX BVP, WEIGHT BIAS mu/mu_W, BOOST INVARIANCE & FLUX CORE")
    print("=" * 78)
    r_min, r_max = 1e-4, 30.0
    r_init = np.linspace(r_min, r_max, 1200)

    def rhs_bvp(r, y):
        f, a = y
        return np.vstack([f * (1.0 - a) / r, 0.5 * r * (1.0 - f**2)])

    def bc_bvp(ya, yb):
        return np.array([ya[1] - 0.25 * r_min**2, yb[0] - 1.0])

    y_guess = np.vstack([np.tanh(0.85 * r_init), 1.0 - np.exp(-0.3 * r_init**2)])
    sol_bvp = integrate.solve_bvp(rhs_bvp, bc_bvp, r_init, y_guess, tol=1e-12, max_nodes=25000)
    assert sol_bvp.success, f"BPS BVP failed: {sol_bvp.message}"

    r_grid = np.linspace(r_min, r_max, 6000)
    f, a = sol_bvp.sol(r_grid)
    fp = f * (1.0 - a) / r_grid
    ap = 0.5 * r_grid * (1.0 - f**2)

    # Energy density in units where m = 1, v = 1 (tension mu = pi):
    T00_scalar_rad = 0.5 * fp**2
    T00_scalar_az = 0.5 * (f * (1.0 - a) / r_grid) ** 2
    T00_mag = 0.5 * (ap / r_grid) ** 2
    T00_pot = 0.125 * (1.0 - f**2) ** 2
    T00 = T00_scalar_rad + T00_scalar_az + T00_mag + T00_pot

    # Radial and azimuthal transverse stresses in rest frame:
    Trr = T00_scalar_rad - T00_scalar_az + T00_mag - T00_pot
    Tpp = -T00_scalar_rad + T00_scalar_az + T00_mag - T00_pot
    max_stress = max(float(np.max(np.abs(Trr))), float(np.max(np.abs(Tpp))))
    assert max_stress < 1e-14, f"BPS pointwise stress non-zero: {max_stress}"

    W = (1.0 - f**2) ** 2
    mu_num = 2.0 * np.pi * integrate.simpson(r_grid * T00, x=r_grid)
    mu_W_num = 2.0 * np.pi * integrate.simpson(r_grid * W * T00, x=r_grid)
    mu_ratio = mu_num / mu_W_num
    assert abs(mu_num - np.pi) < 1e-7, f"BPS tension mismatch: {mu_num}"
    assert abs(mu_W_num - 1.44255435) < 1e-5
    assert abs(mu_ratio - 2.17779846) < 1e-5

    # Exact BPS magnetic-flux RMS radius identity:
    # d[(1-a)^2]/dr = -r(1-a) + (1/2) r^2 (f^2-1)' => int_0^inf r(1-a) dr = 3
    # => <r^2>_flux = int_0^inf r^2 a'(r) dr = 2 int_0^inf r(1-a) dr = 6 (in r_c^2 units)
    flux_norm = float(integrate.simpson(ap, x=r_grid))
    r2_flux = float(integrate.simpson(r_grid**2 * ap, x=r_grid) / flux_norm)
    assert abs(flux_norm - 1.0) < 1e-7
    assert abs(r2_flux - 6.0) < 1e-6, f"BPS <r^2>_flux != 6: {r2_flux}"

    # Verify small-q slope of BPS magnetic-flux form factor F_BPS(q) = int a'(r) J0(qr) dr
    f_bps_q01 = float(integrate.simpson(ap * special.j0(0.01 * r_grid), x=r_grid) / flux_norm)
    small_q_coeff = (1.0 - f_bps_q01) / (0.01**2)
    assert abs(small_q_coeff - 1.5) < 1e-3, f"Small-q slope != 3/2: {small_q_coeff}"

    # Explicit 2D Lorentz-boost check along x at v in {0.0, 0.5, 0.8, 0.95}:
    boost_errs = []
    for v_boost in (0.0, 0.5, 0.8, 0.95):
        gam = 1.0 / math.sqrt(1.0 - v_boost**2)
        E_unw = 2.0 * np.pi * gam * integrate.simpson(
            r_grid * (T00 + 0.5 * v_boost**2 * (Trr + Tpp)), x=r_grid
        )
        E_w = 2.0 * np.pi * gam * integrate.simpson(
            r_grid * W * (T00 + 0.5 * v_boost**2 * (Trr + Tpp)), x=r_grid
        )
        ratio_v = E_unw / E_w
        err_v = abs(ratio_v - mu_ratio) / mu_ratio
        boost_errs.append((v_boost, gam, ratio_v, err_v))
        assert err_v < 1e-13, f"Boost invariance failed at v={v_boost}: {err_v}"

    print(f"BPS shooting slope c0 = f'(0)   = {f[0]/r_min:.10f}")
    print(f"Unweighted tension mu / v^2     = {mu_num:.10f} (pi = {np.pi:.10f}, |err| = {abs(mu_num-np.pi):.2e})")
    print(f"Weighted tension   mu_W / v^2   = {mu_W_num:.10f} (2410.20996 Ch. 10 lattice: 1.4415)")
    print(f"Ratio mu_W / mu                 = {mu_W_num/mu_num:.10f}")
    print(f"Bias factor mu / mu_W           = {mu_ratio:.10f}")
    print(f"Max pointwise BPS stress |T'ij| = {max_stress:.2e}")
    print(f"Max Lorentz-boost ratio rel err = {max(e[3] for e in boost_errs):.2e} (v in [0, 0.95])")
    print(f"BPS flux <r^2>_flux / r_c^2     = {r2_flux:.10f} (exact = 6, r_rms = sqrt(6) = {math.sqrt(r2_flux):.6f} r_c)")
    print(f"BPS form factor small-q coeff   = {small_q_coeff:.6f} (exact = 3/2)")
    return sol_bvp, mu_num, mu_W_num, mu_ratio


# =============================================================================
# SECTION 2: CALIBRATION, LENGTH-DEFINITION COMPARISON & FINITE-VOLUME AUDIT
# =============================================================================

def run_section_2(mu_W_num, mu_ratio):
    print("\n" + "=" * 78)
    print("SECTION 2: CALIBRATION, LENGTH DEFINITIONS & FINITE-VOLUME AUDIT (2408.02364)")
    print("=" * 78)
    assert len(TABLE_II_NETWORK) == 69
    assert len(TABLE_I_TYPE1) == 14
    assert len(TABLE_I_TYPE2) == 6
    # Verify verbatim Type II duplicate erratum in Table I of arXiv:2408.02364v2
    assert np.array_equal(TABLE_I_TYPE2, TABLE_I_TYPE1[8:, 2:])

    LB, N_arr, dx, lstr, L0, E0, dt = TABLE_II_NETWORK.T
    E_phys = E0 * mu_ratio
    L_inv_prog = E_phys / np.pi  # equivalently E0 / mu_W_num
    assert np.allclose(L_inv_prog, E0 / mu_W_num, rtol=1e-7)
    L0_rc = np.sqrt(2.0) * L0
    L_inv_rc = np.sqrt(2.0) * L_inv_prog
    fold_L = L0 / LB
    fold_inv = L_inv_prog / LB
    dt_over_TNG = 2.0 * dt / L_inv_prog

    # 2a. Reproduce all 4 published Table II fits
    bl_L, sel_L, _, _ = ols(np.column_stack([L0, np.ones(len(dt))]), dt)
    bl_E, sel_E, _, _ = ols(np.column_stack([E0, np.ones(len(dt))]), dt)
    y = np.log(dt)
    lL, lE, lB = np.log(L0), np.log(E0), np.log(LB)
    b0, se0, _, r20 = ols(np.column_stack([np.ones(len(y)), lL]), y)
    b2, se2, _, r22 = ols(np.column_stack([np.ones(len(y)), lE]), y)

    P_part_raw = 1.0 / bl_E[0]
    P_part_raw_se = sel_E[0] / bl_E[0] ** 2
    P_part_phys = P_part_raw * mu_ratio
    P_part_phys_se = P_part_raw_se * mu_ratio
    dLinv_dt = P_part_phys / np.pi
    dLinv_dt_se = P_part_phys_se / np.pi
    tlife_Linv = np.pi / P_part_phys  # equivalently mu_W * d1
    tlife_Linv_se = np.pi * P_part_phys_se / P_part_phys**2

    # Length-definition comparison between 2408.02364 (lab-frame winding L_0 = L_w)
    # and 2103.16248 (rest-frame energy-based ell_L = E/mu = L_inv):
    gamma_eff = L_inv_prog / L0
    gamma_mean = float(np.mean(gamma_eff))
    gamma_sd = float(np.std(gamma_eff, ddof=1))
    gamma_med = float(np.median(gamma_eff))
    v2_implied = 1.0 - 1.0 / gamma_mean**2
    slope_gamma_ratio = bl_L[0] / tlife_Linv

    dt_L0_mean = float(np.mean(dt / L0))
    dt_L0_sd = float(np.std(dt / L0, ddof=1))
    dt_L0_se = dt_L0_sd / math.sqrt(len(dt))
    dt_Linv_mean = float(np.mean(dt / L_inv_prog))
    dt_Linv_sd = float(np.std(dt / L_inv_prog, ddof=1))
    dt_Linv_se = dt_Linv_sd / math.sqrt(len(dt))

    # Compare against Hindmarsh et al. (2103.16248): 0.14 +- 0.04 (1-sigma scatter of 31 loops; SEM ~ 0.0072)
    t_hind, t_hind_sd = 0.14, 0.04
    t_hind_sem = t_hind_sd / math.sqrt(31.0)
    z_c1_vs_hind = abs(bl_L[0] - t_hind) / math.hypot(sel_L[0], t_hind_sd)
    z_meanL0_vs_hind = abs(dt_L0_mean - t_hind) / math.hypot(dt_L0_se, t_hind_sd)
    z_Linv_vs_hind = abs(tlife_Linv - t_hind) / math.hypot(tlife_Linv_se, t_hind_sd)
    z_meanLinv_vs_hind = abs(dt_Linv_mean - t_hind) / math.hypot(dt_Linv_se, t_hind_sd)

    PGW_net, PGW_net_se = 54.0, 16.0
    ratio_raw_vp2 = PGW_net / P_part_raw
    ratio_raw_vp2_se = ratio_raw_vp2 * math.hypot(PGW_net_se / PGW_net, P_part_raw_se / P_part_raw)
    ratio_phys_vp2 = PGW_net / P_part_phys
    ratio_phys_vp2_se = ratio_phys_vp2 * math.hypot(PGW_net_se / PGW_net, P_part_phys_se / P_part_phys)

    assert abs(bl_L[0] - 0.24648) < 1e-4
    assert abs(bl_E[0] - 0.12907) < 1e-4
    assert abs(P_part_raw - 7.7478) < 1e-3
    assert abs(P_part_phys - 16.8732) < 1e-3
    assert abs(z_c1_vs_hind - 2.587) < 0.01
    assert abs(z_Linv_vs_hind - 1.138) < 0.01
    assert abs(8.0 * ratio_phys_vp2 - 25.60) < 0.05

    # 2b. Box-folding controlled regressions & diagnostics
    X_L = np.column_stack([np.ones(len(y)), lL, lL - lB])
    X_E = np.column_stack([np.ones(len(y)), lE, lE - lB])
    b1, se1, t1, r21 = ols(X_L, y)
    b3, se3, t3, r23 = ols(X_E, y)
    p_box_L = float(2.0 * stats.t.sf(abs(t1[2]), len(y) - 3))
    p_box_E = float(2.0 * stats.t.sf(abs(t3[2]), len(y) - 3))

    b4, se4, t4, _ = ols(np.column_stack([np.ones(len(y)), lL - lB]), np.log(L_inv_prog / L0))
    p_gam_box = float(2.0 * stats.t.sf(abs(t4[1]), len(y) - 2))

    assert t1[2] < -4.7 and p_box_L < 2e-5
    assert t3[2] < -3.8 and p_box_E < 5e-4
    assert (1.5 - b3[1]) / se3[1] > 10.0  # rejects single-loop cusp beta=3/2 by >10 sigma
    assert (2.0 - b3[1]) / se3[1] > 23.0  # rejects single-loop kink beta=2 by >23 sigma

    # Bootstrap 95% CIs (deterministic seed)
    rng = np.random.default_rng(42)
    B_boot = 5000
    boots_L = np.empty((B_boot, 3))
    boots_E = np.empty((B_boot, 3))
    for i in range(B_boot):
        idx = rng.integers(0, len(y), len(y))
        boots_L[i] = linalg.lstsq(X_L[idx], y[idx])[0]
        boots_E[i] = linalg.lstsq(X_E[idx], y[idx])[0]

    # Box-size fixed-effects (within-box slope)
    unique_LB = sorted(set(LB))
    dummies = np.column_stack([(LB == lb).astype(float) for lb in unique_LB])
    bfe_L, sefe_L, _, r2fe_L = ols(np.column_stack([dummies, lL]), y)
    bfe_E, sefe_E, _, r2fe_E = ols(np.column_stack([dummies, lE]), y)

    # Leave-one-box-out sensitivity (for boxes with >= 3 loops)
    lobo = []
    for lb in unique_LB:
        m = LB != lb
        n_drop = int(np.sum(~m))
        if n_drop >= 3:
            bl, sel, tl, _ = ols(X_E[m], y[m])
            lobo.append((lb, n_drop, bl[1], sel[1], bl[2], sel[2], tl[2]))
            assert tl[2] < -2.7

    # Stratified mean dt/L0 across folding tertiles
    strata = [
        ("[1.19, 3.50)", (fold_L >= 1.0) & (fold_L < 3.5)),
        ("[3.50, 6.50)", (fold_L >= 3.5) & (fold_L < 6.5)),
        ("[6.50, 9.61]", (fold_L >= 6.5) & (fold_L <= 10.0)),
    ]

    # 2c. Table I Type I artificial loops: nonlinear fits + physical conversion
    v1, v2, LB1, N1, dx1, Lav1, Eav1, dt1 = TABLE_I_TYPE1.T
    E1_phys = Eav1 * mu_ratio
    L1_inv_prog = E1_phys / np.pi
    L1_inv_rc = np.sqrt(2.0) * L1_inv_prog
    L1_av_rc = np.sqrt(2.0) * Lav1
    popt_L1, pcov_L1 = optimize.curve_fit(lambda x, A, a: A * x**a, Lav1, dt1, p0=[0.02, 2.0])
    perr_L1 = np.sqrt(np.diag(pcov_L1))
    popt_E1, pcov_E1 = optimize.curve_fit(lambda x, B, b: B * x**b, Eav1, dt1, p0=[0.005, 2.0])
    perr_E1 = np.sqrt(np.diag(pcov_E1))
    log_alpha = np.log(np.sqrt(2.0) * dt1) - 2.0 * np.log(L1_inv_rc)
    alpha_inv = float(np.exp(np.mean(log_alpha)))
    alpha_inv_se = float(alpha_inv * np.std(log_alpha, ddof=1) / math.sqrt(len(dt1)))
    C_t1_phys_mu = 1.0 / (2.0 * alpha_inv)
    C_t1_phys_v2 = np.pi / (2.0 * alpha_inv)
    PGW_t1, PGW_t1_se = 24.2, 1.4
    Gamma_GW_t1 = (8.0 / np.pi) * PGW_t1
    Gamma_GW_t1_se = (8.0 / np.pi) * PGW_t1_se
    Lcrit_t1_inv_vp2 = C_t1_phys_v2 / PGW_t1
    Lcrit_t1_inv_Gmu = Lcrit_t1_inv_vp2 / 8.0

    # Clopper-Pearson 95% CL upper bound on oscillating fraction f_NG:
    fNG_ub_69 = 1.0 - 0.05 ** (1.0 / 69.0)
    fNG_ub_100 = 1.0 - 0.05 ** (1.0 / 100.0)

    print(f"Table II (N=69 network loops):")
    print(f"  L0 / r_c range        = [{L0_rc.min():.1f}, {L0_rc.max():.1f}] (lab-frame winding length L_w)")
    print(f"  L_inv / r_c range     = [{L_inv_rc.min():.1f}, {L_inv_rc.max():.1f}] (rest-frame energy length E_phys/mu)")
    print(f"  L_inv / L0 ratio      = {gamma_mean:.4f} +- {gamma_sd:.4f} SD (median {gamma_med:.4f}, range [{gamma_eff.min():.4f}, {gamma_eff.max():.4f}], v_eff^2 proxy = {v2_implied:.3f})")
    print(f"  L0 / L_B range        = [{fold_L.min():.2f}, {fold_L.max():.2f}] (median {np.median(fold_L):.2f})")
    print(f"  L_inv / L_B range     = [{fold_inv.min():.2f}, {fold_inv.max():.2f}] (median {np.median(fold_inv):.2f})")
    print(f"  dt / T_NG range       = [{dt_over_TNG.min():.3f}, {dt_over_TNG.max():.3f}] (median {np.median(dt_over_TNG):.3f})")
    print(f"  Linear L0 fit         : c1 = {bl_L[0]:.5f} +- {sel_L[0]:.5f}, c2 = {bl_L[1]:.2f} +- {sel_L[1]:.2f} (sample <dt/L0> = {dt_L0_mean:.4f} +- {dt_L0_sd:.4f} SD, SE {dt_L0_se:.4f})")
    print(f"  Linear E0 fit         : d1 = {bl_E[0]:.5f} +- {sel_E[0]:.5f}, d2 = {bl_E[1]:.2f} +- {sel_E[1]:.2f}")
    print(f"  Raw P_part_tilde      = {P_part_raw:.4f} +- {P_part_raw_se:.4f} (2408.02364: 7.8 +- 0.3)")
    print(f"  Phys P_part_tilde     = {P_part_phys:.4f} +- {P_part_phys_se:.4f} (2.1778x larger via mu/mu_W)")
    print(f"  Phys -dL_inv/dt       = {dLinv_dt:.4f} +- {dLinv_dt_se:.4f}")
    print(f"  Phys t_life/L_inv     = {tlife_Linv:.4f} +- {tlife_Linv_se:.4f} (slope ratio c1/(mu_W*d1) = {slope_gamma_ratio:.4f}; sample <dt/L_inv> = {dt_Linv_mean:.4f} +- {dt_Linv_sd:.4f} SD, SE {dt_Linv_se:.4f})")
    print(f"  Comparison vs 2103.16248 (rest-frame 0.14 +- 0.04 1-sigma scatter, SEM ~ {t_hind_sem:.4f}):")
    print(f"    Lab-frame c1 ({bl_L[0]:.4f}+-{sel_L[0]:.4f}) vs 0.14+-0.04     : {z_c1_vs_hind:.2f} sigma (sample mean: {z_meanL0_vs_hind:.2f} sigma; mixes L_w and L_inv)")
    print(f"    Matched L_inv ({tlife_Linv:.4f}+-{tlife_Linv_se:.4f}) vs 0.14+-0.04 : {z_Linv_vs_hind:.2f} sigma (sample mean: {z_meanLinv_vs_hind:.2f} sigma; residual protocol diff ~ {dt_Linv_mean - t_hind:.3f})")
    print(f"  Raw P_GW/P_part       = ({ratio_raw_vp2:.3f} +- {ratio_raw_vp2_se:.3f}) (v/m_p)^2 = ({8*ratio_raw_vp2:.2f} +- {8*ratio_raw_vp2_se:.2f}) G mu")
    print(f"  Phys P_GW/P_part      = ({ratio_phys_vp2:.3f} +- {ratio_phys_vp2_se:.3f}) (v/m_p)^2 = ({8*ratio_phys_vp2:.2f} +- {8*ratio_phys_vp2_se:.2f}) G mu")
    print(f"  Naive log-log         : alpha = {b0[1]:.4f} +- {se0[1]:.4f} (R2={r20:.4f}), beta = {b2[1]:.4f} +- {se2[1]:.4f} (R2={r22:.4f})")
    print(f"  Controlled L0         : alpha_fixed = {b1[1]:.4f} +- {se1[1]:.4f}, c_box = {b1[2]:.4f} +- {se1[2]:.4f} (t={t1[2]:.2f}, p={p_box_L:.2e}, R2={r21:.4f})")
    print(f"  Controlled E0         : beta_fixed  = {b3[1]:.4f} +- {se3[1]:.4f}, c_box = {b3[2]:.4f} +- {se3[2]:.4f} (t={t3[2]:.2f}, p={p_box_E:.2e}, R2={r23:.4f})")
    print(f"  Bootstrap 95% CI (L0) : alpha_fixed [{np.percentile(boots_L[:,1], 2.5):.4f}, {np.percentile(boots_L[:,1], 97.5):.4f}], c_box [{np.percentile(boots_L[:,2], 2.5):.4f}, {np.percentile(boots_L[:,2], 97.5):.4f}]")
    print(f"  Bootstrap 95% CI (E0) : beta_fixed  [{np.percentile(boots_E[:,1], 2.5):.4f}, {np.percentile(boots_E[:,1], 97.5):.4f}], c_box [{np.percentile(boots_E[:,2], 2.5):.4f}, {np.percentile(boots_E[:,2], 97.5):.4f}]")
    print(f"  Box-FE within-box     : slope(L0) = {bfe_L[-1]:.4f} +- {sefe_L[-1]:.4f} (R2={r2fe_L:.4f}), slope(E0) = {bfe_E[-1]:.4f} +- {sefe_E[-1]:.4f} (R2={r2fe_E:.4f})")
    print(f"  ln(L_inv/L0) vs fold  : slope = {b4[1]:.4f} +- {se4[1]:.4f} (t={t4[1]:.2f}, p={p_gam_box:.2e})")
    print(f"  LOBO beta_fixed range : [{min(x[2] for x in lobo):.4f}, {max(x[2] for x in lobo):.4f}], c_box t-stat range [{min(x[6] for x in lobo):.2f}, {max(x[6] for x in lobo):.2f}]")
    for lbl, mask in strata:
        vals = dt[mask] / L0[mask]
        print(f"  Stratum L0/L_B in {lbl} (n={int(np.sum(mask)):2d}): <dt/L0> = {np.mean(vals):.4f} +- {np.std(vals, ddof=1)/math.sqrt(len(vals)):.4f}")
    print(f"  Oscillating bound 95% : f_NG < {fNG_ub_69:.4f} (0/69), < {fNG_ub_100:.4f} (0/100 combined with 2103.16248)")
    print(f"\nTable I Type I (N=14 artificial loops; Type II verbatim duplicate verified):")
    print(f"  L_av/r_c in [{L1_av_rc.min():.1f}, {L1_av_rc.max():.1f}], L_inv/r_c in [{L1_inv_rc.min():.1f}, {L1_inv_rc.max():.1f}], <L_inv/L_av> = {np.mean(L1_inv_prog/Lav1):.4f}")
    print(f"  Nonlinear fit (Lav)   : A = ({popt_L1[0]*1e3:.2f} +- {perr_L1[0]*1e3:.2f})e-3, alpha = {popt_L1[1]:.4f} +- {perr_L1[1]:.4f}")
    print(f"  Nonlinear fit (Eav)   : B = ({popt_E1[0]*1e3:.2f} +- {perr_E1[0]*1e3:.2f})e-3, beta  = {popt_E1[1]:.4f} +- {perr_E1[1]:.4f}")
    print(f"  Physical quad law     : alpha_inv = {alpha_inv:.6f} +- {alpha_inv_se:.6f}")
    print(f"  Phys P_part (Type I)  = {C_t1_phys_mu:.2f} mu/(L_inv/r_c) = {C_t1_phys_v2:.2f} v^2/(L_inv/r_c)")
    print(f"  Measured Gamma_GW     = {Gamma_GW_t1:.2f} +- {Gamma_GW_t1_se:.2f} (from P_GW_tilde = 24.2 +- 1.4)")
    print(f"  Phys L_inv,crit / r_c = {Lcrit_t1_inv_vp2:.2f} (v/m_p)^(-2) = {Lcrit_t1_inv_Gmu:.4f} / (G mu)")
    return dLinv_dt, 8.0 * ratio_phys_vp2, 8.0 * ratio_phys_vp2_se, C_t1_phys_mu, Lcrit_t1_inv_Gmu


# =============================================================================
# SECTION 3: MASSIVE KALB-RAMOND STRESS TENSOR & AUDIT OF RYBAK (2305.08155v2)
# =============================================================================

def gamma_n_gv(n, n0, alpha=np.pi / 2, Nth=72, Nph=72):
    """Exact mode power Gamma_n for Garfinkle-Vachaspati loop (Rybak Eq. 48)."""
    if n <= n0:
        return 0.0
    R = math.sqrt(1.0 - (n0 / n) ** 2)
    th, wth = np.polynomial.legendre.leggauss(Nth)
    th = 0.25 * np.pi * (th + 1.0)
    wth = 0.25 * np.pi * wth
    ph, wph = np.polynomial.legendre.leggauss(Nph)
    ph = 0.25 * np.pi * (ph + 1.0)
    wph = 0.25 * np.pi * wph
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    W = np.outer(wth, wph)
    cth = np.cos(TH)
    sth = np.sin(TH)
    cp = R * sth * np.cos(PH - 0.5 * alpha)
    cm = R * sth * np.cos(PH + 0.5 * alpha)
    Dp = (1.0 - ((-1) ** n) * np.cos(np.pi * n * cp)) / (n**2 * (1.0 - cp**2) ** 2)
    Dm = (1.0 - ((-1) ** n) * np.cos(np.pi * n * cm)) / (n**2 * (1.0 - cm**2) ** 2)
    ang = cth**2 + (n0 / n) ** 2 * sth**2
    val = 8.0 * np.sum(W * sth * Dp * Dm * ang)
    return float((16.0 / np.pi**2) * n**2 * R * math.sin(alpha) ** 2 * val)


def gamma_n_burden_bessel(n, n0, psi=np.pi / 2, Np=1, Nm=1, Nth=96, Nph=96):
    """Exact Bessel-integral KR mode power Gamma_n for Burden (Np, Nm, psi) loop."""
    if n <= n0 or n % Np != 0 or n % Nm != 0:
        return 0.0, 0.0, 0.0
    mp, mm = n // Np, n // Nm
    R = math.sqrt(1.0 - (n0 / n) ** 2)
    u, wu = np.polynomial.legendre.leggauss(Nth)
    u = 0.5 * (u + 1.0)
    wu = 0.5 * wu
    ph, wph = np.polynomial.legendre.leggauss(Nph)
    ph = np.pi * (ph + 1.0)
    wph = np.pi * wph
    U_g, PH = np.meshgrid(u, ph, indexing="ij")
    W = np.outer(wu, wph)
    sth = np.sqrt(1.0 - U_g**2)
    rx, ry, rz = sth * np.cos(PH), sth * np.sin(PH), U_g
    kp = ry * math.cos(psi) + rz * math.sin(psi)
    km = ry
    Ap = np.sqrt(rx**2 + kp**2)
    Am = np.sqrt(rx**2 + km**2)

    def one_mover(m_ord, rx_a, k_a, A_a, cy, cz):
        z = m_ord * R * A_a
        safe_A = np.where(A_a > 1e-15, A_a, 1.0)
        cphi = np.where(A_a > 1e-15, rx_a / safe_A, 1.0)
        sphi = np.where(A_a > 1e-15, k_a / safe_A, 0.0)
        Jm = special.jv(m_ord, z)
        Jmp = special.jvp(m_ord, z, 1)
        safe_z = np.where(z > 1e-14, z, 1.0)
        Is = np.where(z > 1e-14, -(m_ord / safe_z) * Jm, -0.5 if m_ord == 1 else 0.0)
        Ic = 1j * Jmp
        Ix = 2.0 * np.pi * (-(Is * cphi + Ic * sphi))
        Ipar = 2.0 * np.pi * (Ic * cphi - Is * sphi)
        return np.stack([Ix, Ipar * cy, Ipar * cz], axis=-1)

    Ip = one_mover(mp, rx, kp, Ap, math.cos(psi), math.sin(psi))
    Im = one_mover(mm, rx, km, Am, 1.0, 0.0)
    r_hat = np.stack([rx, ry, rz], axis=-1)
    cr = np.cross(Ip, Im)
    t1 = np.abs(np.sum(r_hat * cr, axis=-1)) ** 2
    t2 = (n0 / n) ** 2 * np.sum(np.abs(np.cross(r_hat, cr)) ** 2, axis=-1)
    pref = 2.0 * (n**2 * R / (4.0 * np.pi**2))
    g1 = float(pref * np.sum(W * t1))
    g2 = float(pref * np.sum(W * t2))
    return g1 + g2, g1, g2


def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: MASSIVE KALB-RAMOND STRESS TENSOR & RYBAK (2305.08155v2) AUDIT")
    print("=" * 78)
    omega, M = 2.5, 1.3
    k = math.sqrt(omega**2 - M**2)
    R = k / omega
    g = np.diag([1.0, -1.0, -1.0, -1.0])
    k_down = np.array([-omega, 0.0, 0.0, k])

    def check_kr_wave(b_up):
        b_down = g @ b_up @ g
        assert np.allclose(np.einsum("m,mn->n", k_down, b_up), 0.0)
        h_down = np.zeros((4, 4, 4), dtype=complex)
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    h_down[a, b, c] = 1j * (
                        k_down[a] * b_down[b, c]
                        + k_down[b] * b_down[c, a]
                        + k_down[c] * b_down[a, b]
                    )
        h_up = np.einsum("ai,bj,ck,ijk->abc", g, g, g, h_down)
        assert np.allclose(1j * np.einsum("a,abc->bc", k_down, h_up) + M**2 * b_up, 0.0)
        phis = np.linspace(0.0, 2.0 * np.pi, 256, endpoint=False)
        T00s, T03s, S3s = [], [], []
        for phi in phis:
            Bu = 2.0 * np.real(b_up * np.exp(1j * phi))
            Bd = g @ Bu @ g
            Hd = 2.0 * np.real(h_down * np.exp(1j * phi))
            Hu = 2.0 * np.real(h_up * np.exp(1j * phi))
            L = (1.0 / 6.0) * np.einsum("abc,abc->", Hd, Hu) - 0.5 * M**2 * np.einsum("ab,ab->", Bd, Bu)
            Hm = np.einsum("ij,kl,njl->nik", g, g, Hd)
            Bm = np.einsum("ij,nj->ni", g, Bd)
            Td = np.einsum("mbc,nbc->mn", Hd, Hm) - 2.0 * M**2 * np.einsum("mb,nb->mn", Bd, Bm) - g * L
            Tu = g @ Td @ g
            T00s.append(Tu[0, 0])
            T03s.append(Tu[0, 3])
            P0, P3 = Hd[1, 2, 3], -Hd[0, 1, 2]
            Ev = np.array([Bu[0, 1], Bu[0, 2], Bu[0, 3]])
            Hv = np.array([Bd[2, 3], Bd[3, 1], Bd[1, 2]])
            S3s.append(2.0 * (P3 * P0 + M**2 * np.cross(Ev, Hv)[2]))
        return float(np.mean(T00s)), float(np.mean(T03s)), float(np.mean(S3s))

    b_tr = np.zeros((4, 4), dtype=complex)
    b_tr[1, 2], b_tr[2, 1] = 1.0, -1.0
    T00_tr, T03_tr, S3_tr = check_kr_wave(b_tr)
    assert abs(T00_tr - 4.0 * omega**2) < 1e-12
    assert abs(T03_tr - 4.0 * omega * k) < 1e-12
    assert abs(S3_tr - T03_tr) < 1e-12

    b_vec = np.zeros((4, 4), dtype=complex)
    b_vec[3, 1], b_vec[1, 3] = 1.0, -1.0
    b_vec[0, 1], b_vec[1, 0] = R, -R
    T00_vec, T03_vec, S3_vec = check_kr_wave(b_vec)
    assert abs(T00_vec - 4.0 * M**2) < 1e-12
    assert abs(T03_vec - 4.0 * M**2 * R) < 1e-12
    assert abs(S3_vec - T03_vec) < 1e-12
    assert abs((T03_vec / T03_tr) - (M / omega) ** 2) < 1e-13

    # Direct 2D (tau, sigma) vs factorized 1D (sigma_+, sigma_-) cross-check on Burden (1,1,pi/2)
    T = 1.0
    w0 = 2.0 * np.pi / T
    r_hat = np.array([0.3, 0.5, math.sqrt(1.0 - 0.09 - 0.25)])
    n_t, n0_t = 5, 2.0
    R_t = math.sqrt(1.0 - (n0_t / n_t) ** 2)
    kn_t = n_t * w0 * R_t
    taus = np.linspace(0.0, T, 64, endpoint=False)
    sigs = np.linspace(0.0, 2.0 * T, 128, endpoint=False)
    TT, SS = np.meshgrid(taus, sigs, indexing="ij")
    up_g = np.pi * (TT + SS) / T
    um_g = np.pi * (TT - SS) / T
    a_g = (T / np.pi) * np.stack([np.cos(up_g), np.zeros_like(up_g), np.sin(up_g)], axis=-1)
    ap_g = np.stack([-np.sin(up_g), np.zeros_like(up_g), np.cos(up_g)], axis=-1)
    b_g = (T / np.pi) * np.stack([np.cos(um_g), np.sin(um_g), np.zeros_like(um_g)], axis=-1)
    bp_g = np.stack([-np.sin(um_g), np.cos(um_g), np.zeros_like(um_g)], axis=-1)
    X_g = 0.5 * (a_g + b_g)
    Xd_g = 0.5 * (ap_g + bp_g)
    Xp_g = 0.5 * (ap_g - bp_g)
    phase = np.exp(1j * (n_t * w0 * TT - kn_t * np.tensordot(X_g, r_hat, axes=([-1], [0]))))
    J_dir = np.zeros((3, 3), dtype=complex)
    for ii in range(3):
        for jj in range(3):
            J_dir[ii, jj] = -(1.0 / (2.0 * T)) * np.sum(
                phase * (Xd_g[:, :, ii] * Xp_g[:, :, jj] - Xp_g[:, :, ii] * Xd_g[:, :, jj])
            ) * (T / 64.0) * (2.0 * T / 128.0)
    us = np.linspace(0.0, 2.0 * np.pi, 256, endpoint=False)
    a_u = np.stack([np.cos(us), np.zeros_like(us), np.sin(us)], axis=-1)
    ap_u = np.stack([-np.sin(us), np.zeros_like(us), np.cos(us)], axis=-1)
    b_u = np.stack([np.cos(us), np.sin(us), np.zeros_like(us)], axis=-1)
    bp_u = np.stack([-np.sin(us), np.cos(us), np.zeros_like(us)], axis=-1)
    Ip = np.sum(ap_u * np.exp(1j * n_t * (us - R_t * (a_u @ r_hat)))[:, None], axis=0) * (2.0 * np.pi / 256.0)
    Im = np.sum(bp_u * np.exp(1j * n_t * (us - R_t * (b_u @ r_hat)))[:, None], axis=0) * (2.0 * np.pi / 256.0)
    J_fac = -(1.0 / (4.0 * np.pi * w0)) * (np.outer(Im, Ip) - np.outer(Ip, Im))
    j_err = float(np.max(np.abs(J_dir - J_fac)))
    assert j_err < 1e-14

    # Massless Burden (1,1,pi/2) check + Rybak Fig 1 & Fig 2 factor audit at n0=4
    g_massless = sum(gamma_n_burden_bessel(n, 0.0, np.pi / 2, 1, 1, Nth=56, Nph=56)[0] for n in range(1, 31))
    g30_m0 = gamma_n_burden_bessel(30, 0.0, np.pi / 2, 1, 1, Nth=56, Nph=56)[0]
    gamma_m0_est = g_massless + 3.0 * 30.0 * g30_m0
    assert 49.0 < gamma_m0_est < 50.5

    gv_n5 = gamma_n_gv(5, 4.0)
    gv_n10 = gamma_n_gv(10, 4.0)
    gv_n20 = gamma_n_gv(20, 4.0)
    b_n5 = gamma_n_burden_bessel(5, 4.0, np.pi / 2, 1, 1, Nth=64, Nph=64)[0]
    b_n10 = gamma_n_burden_bessel(10, 4.0, np.pi / 2, 1, 1, Nth=64, Nph=64)[0]
    b_n100 = gamma_n_burden_bessel(100, 4.0, np.pi / 2, 1, 1, Nth=80, Nph=80)[0]

    print(f"Hilbert T^{{03}} check : trans={T03_tr:.6f} (4wk={4*omega*k:.6f}), vec={T03_vec:.6f} (4M^2 R={4*M**2*R:.6f}), ratio=(M/w)^2={T03_vec/T03_tr:.6f}")
    print(f"2D vs 1D J_n^{{kl}} max diff = {j_err:.2e} (Rybak Eq. 45/48 normalized identically)")
    print(f"Massless n0=0 Burden (1,1,pi/2): Gamma(0) = {gamma_m0_est:.2f} (Vilenkin-Vachaspati benchmark ~50)")
    print(f"Rybak Fig. 1 audit (GV, n0=4):     n=5: {gv_n5:.4f} (x pi/2 = {0.5*np.pi*gv_n5:.4f}); n=10: {gv_n10:.4f} (x pi/2 = {0.5*np.pi*gv_n10:.4f}); n=20: {gv_n20:.4f} (x pi/2 = {0.5*np.pi*gv_n20:.4f})")
    print(f"Rybak Fig. 2 audit (Burden, n0=4): n=5: {b_n5:.5f} (x 2 = {2*b_n5:.5f}); n=10: {b_n10:.4f} (x 2 = {2*b_n10:.4f}); n=100: {b_n100:.5f} (x 2 = {2*b_n100:.5f})")
    print(f"Rybak Eqs. (50),(53) audit:        BPS mu = 2*pi*eta^2 => d(ell)/dtau = -Gamma/(2*pi) (missing 2*pi factor)")


# =============================================================================
# SECTION 4: CLOSED-FORM ASYMPTOTIC POINT-SOURCE GV KINK MODEL ESTIMATES
# =============================================================================

def gamma_gw_gv_closed(alpha):
    """Garfinkle-Vachaspati (1987) closed-form GW power Gamma_GW(alpha)."""
    s2 = math.sin(0.5 * alpha) ** 2
    c2 = math.cos(0.5 * alpha) ** 2
    return (32.0 / s2) * math.log(1.0 / math.cos(0.5 * alpha)) + (32.0 / c2) * math.log(1.0 / math.sin(0.5 * alpha))


def run_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: ASYMPTOTIC POINT-SOURCE GV KINK MODEL ESTIMATES (THIN-STRING KR)")
    print("=" * 78)
    gv_results = []
    for alpha_deg in (15, 30, 45, 60, 75, 90):
        a = math.radians(alpha_deg)
        sa = math.sin(a)
        r_test = 0.7
        s_test = math.sqrt(1.0 - r_test**2)
        A_t = 0.5 * (1.0 + s_test**2)
        q_t = ((1.0 - s_test) / (1.0 + s_test)) ** 2
        z_t = q_t * np.exp(2j * a)
        S0 = np.real((1.0 + z_t) / (1.0 - z_t))
        S1 = np.real(2.0 * z_t / (1.0 - z_t) ** 2)
        S2 = np.real(2.0 * z_t * (1.0 + z_t) / (1.0 - z_t) ** 3)
        K_closed = 2.0 * np.pi * ((A_t**2 / s_test**6) * S0 + (2.0 * A_t / s_test**5) * S1 + (1.0 / s_test**4) * S2)
        K_quad, _ = integrate.quad(
            lambda ph: 1.0 / ((1.0 - r_test**2 * math.cos(ph - 0.5 * a) ** 2) ** 2 * (1.0 - r_test**2 * math.cos(ph + 0.5 * a) ** 2) ** 2),
            0.0,
            2.0 * np.pi,
            epsabs=1e-11,
            epsrel=1e-11,
        )
        assert abs(K_closed - K_quad) / K_quad < 1e-11

        for w_val in (0.2, 0.7, 1.5, 3.0):
            y = w_val / sa
            s = math.sqrt(1.0 + y**2) - y
            A = 0.5 * (1.0 + s**2)
            q = ((1.0 - s) / (1.0 + s)) ** 2
            z = q * np.exp(2j * a)
            S0w = np.real((1.0 + z) / (1.0 - z))
            S1w = np.real(2.0 * z / (1.0 - z) ** 2)
            S2w = np.real(2.0 * z * (1.0 + z) / (1.0 - z) ** 3)
            lhs_w = 32.0 * sa * ((A**2 / s**2) * S0w + (2.0 * A / s) * S1w + S2w) / math.sqrt(1.0 + y**2)
            rhs_w = (16.0 / sa) * (2.0 * sa**2 + (5.0 - 2.0 * sa**2) * w_val**2 + w_val**4) / (1.0 + w_val**2) ** 3
            assert abs(lhs_w - rhs_w) / rhs_w < 1e-12

        kr_exact = 4.0 * np.pi * (2.0 + sa**2) / sa
        kr_num, _ = integrate.quad(
            lambda w: (16.0 / sa) * (2.0 * sa**2 + (5.0 - 2.0 * sa**2) * w**2 + w**4) / (1.0 + w**2) ** 3,
            0.0,
            np.inf,
            epsabs=1e-12,
            epsrel=1e-12,
        )
        assert abs(kr_num - kr_exact) / kr_exact < 1e-12

        th_g, wth_g = np.polynomial.legendre.leggauss(64)
        th_g = 0.25 * np.pi * (th_g + 1.0)
        wth_g = 0.25 * np.pi * wth_g
        ph_g, wph_g = np.polynomial.legendre.leggauss(64)
        ph_g = 0.25 * np.pi * (ph_g + 1.0)
        wph_g = 0.25 * np.pi * wph_g
        TH_g, PH_g = np.meshgrid(th_g, ph_g, indexing="ij")
        W_g = np.outer(wth_g, wph_g)
        sth = np.sin(TH_g)
        e1 = sth * np.cos(PH_g - 0.5 * a)
        e2 = sth * np.cos(PH_g + 0.5 * a)
        gw_num = float(np.sum(W_g * sth * (128.0 / np.pi) / ((1.0 + e1) * (1.0 - e2**2))))
        gw_closed = gamma_gw_gv_closed(a)
        assert abs(gw_num - gw_closed) / gw_closed < 1e-10

        P_kr_mu = 2.0 * kr_exact
        Lcrit_Gmu = P_kr_mu / gw_closed
        gv_results.append((alpha_deg, gw_closed, kr_exact, P_kr_mu, Lcrit_Gmu))

    # Angular minimum of the point-source GV model crossover over alpha in (0, pi)
    opt = optimize.minimize_scalar(
        lambda a: (8.0 * np.pi * (2.0 + math.sin(a) ** 2) / math.sin(a)) / gamma_gw_gv_closed(a),
        bounds=(0.05, 0.5 * np.pi),
        method="bounded",
    )
    alpha_min_deg = math.degrees(opt.x)
    Lcrit_gv_min = float(opt.fun)
    assert 1.65 < Lcrit_gv_min < 1.67

    def gv_mode_osc_avg(n, n0, alpha=0.5 * np.pi):
        R = math.sqrt(1.0 - (n0 / n) ** 2)
        Nq = max(64, min(256, int(2.5 * n)))
        th, wth = np.polynomial.legendre.leggauss(Nq)
        th = 0.25 * np.pi * (th + 1.0)
        wth = 0.25 * np.pi * wth
        ph, wph = np.polynomial.legendre.leggauss(Nq)
        ph = 0.25 * np.pi * (ph + 1.0)
        wph = 0.25 * np.pi * wph
        TH, PH = np.meshgrid(th, ph, indexing="ij")
        W = np.outer(wth, wph)
        cth, sth = np.cos(TH), np.sin(TH)
        cp = R * sth * np.cos(PH - 0.5 * alpha)
        cm = R * sth * np.cos(PH + 0.5 * alpha)
        ang = cth**2 + (n0 / n) ** 2 * sth**2
        denom = n**4 * (1.0 - cp**2) ** 2 * (1.0 - cm**2) ** 2
        num_osc = (1.0 - ((-1) ** n) * np.cos(np.pi * n * cp)) * (1.0 - ((-1) ** n) * np.cos(np.pi * n * cm))
        pref = 8.0 * (16.0 / np.pi**2) * n**2 * R * math.sin(alpha) ** 2
        return float(pref * np.sum(W * sth * ang * num_osc / denom)), float(pref * np.sum(W * sth * ang / denom))

    rl_checks = []
    for n0 in (4, 8, 16):
        n_val = int(1.5 * n0)
        go, ga = gv_mode_osc_avg(n_val, float(n0))
        rl_checks.append((n0, n_val, go, ga, go / ga))
    assert abs(rl_checks[-1][4] - 1.0) < 0.01

    th_d, wth_d = np.polynomial.legendre.leggauss(96)
    th_d = 0.25 * np.pi * (th_d + 1.0)
    wth_d = 0.25 * np.pi * wth_d
    ph_d, wph_d = np.polynomial.legendre.leggauss(96)
    ph_d = 0.25 * np.pi * (ph_d + 1.0)
    wph_d = 0.25 * np.pi * wph_d
    TH_d, PH_d = np.meshgrid(th_d, ph_d, indexing="ij")
    W_d = np.outer(wth_d, wph_d)
    cth_d, sth_d = np.cos(TH_d), np.sin(TH_d)
    cp0_d = sth_d * np.cos(PH_d - 0.25 * np.pi)
    cm0_d = sth_d * np.cos(PH_d + 0.25 * np.pi)
    pref0_d = 8.0 * (16.0 / np.pi**2)

    n0_checks = []
    for n0 in (4, 8, 16, 32):
        nmax = 25 * n0
        s = 0.0
        g_half, g_last = 0.0, 0.0
        for n in range(n0 + 1, nmax):
            invx2 = (n0 / n) ** 2
            R2 = 1.0 - invx2
            val = float(
                pref0_d
                * (math.sqrt(R2) / n**2)
                * np.sum(W_d * sth_d * (cth_d**2 + invx2 * sth_d**2) / ((1.0 - R2 * cp0_d**2) ** 2 * (1.0 - R2 * cm0_d**2) ** 2))
            )
            s += val
            if n == nmax // 2:
                g_half = val
            g_last = val
        x1, x2 = (nmax // 2) / n0, (nmax - 1) / n0
        y1, y2 = (nmax // 2) ** 2 * g_half, (nmax - 1) ** 2 * g_last
        c1 = (y2 - y1) / math.log(x2 / x1)
        c0 = y2 - c1 * math.log(x2)
        xc = (nmax - 0.5) / n0
        tail = (c1 * (math.log(xc) + 1.0) + c0) / (n0 * xc)
        tot = s + tail
        n0_checks.append((n0, tot, n0 * tot))
        assert abs(n0 * tot - 12.0 * np.pi) / (12.0 * np.pi) < 0.025
    assert abs(n0_checks[-1][2] - 12.0 * np.pi) / (12.0 * np.pi) < 0.005

    print("Exact rational identity & Parseval evaluation verified to <1e-12 across all 6 angles!")
    print(f"  {'alpha':>5s} | {'Gamma_GW':>10s} | {'n0*Gamma_KR':>11s} | {'P_KR/(mu/(L/rc))':>16s} | {'L_KR*Gmu/r_c (thin est.)':>24s}")
    for ad, gw, kr, pkr, lc in gv_results:
        print(f"  {ad:4d}d | {gw:10.6f} | {kr:11.6f} | {pkr:16.4f} | {lc:24.6f}")
    print(f"Point-source GV angular min over alpha in (0, pi): alpha_min = {alpha_min_deg:.2f} deg, L_crit^KR*Gmu/r_c = {Lcrit_gv_min:.6f}")
    print(f"Square GV (alpha=90d) closed form (thin-string KR): L_crit^KR*Gmu/r_c = 3*pi/(8*ln 2) = {3*np.pi/(8*math.log(2)):.6f} (= {3*np.pi/math.log(2):.4f} (v/m_p)^(-2))")
    print("Riemann-Lebesgue mode check at x=n/n0=1.5 (alpha=90d):")
    for n0, nv, go, ga, rat in rl_checks:
        print(f"  n0={n0:2d}, n={nv:2d}: Gamma_osc={go:.6f}, Gamma_avg={ga:.6f}, ratio={rat:.4f}")
    print("Discrete sum convergence n0 * sum_{n>n0} bar_Gamma_n(n0; 90d) -> 12*pi = 37.6991:")
    for n0, tot, prod in n0_checks:
        print(f"  n0={n0:2d} (L/r_c={4*np.pi*n0:5.1f}): Gamma = {tot:.5f}, n0*Gamma = {prod:.4f} (rel diff vs 12*pi: {(prod-12*np.pi)/(12*np.pi):+.3%})")
    return gv_results, Lcrit_gv_min


# =============================================================================
# SECTION 5: ASYMPTOTIC POINT-SOURCE MASSIVE CUSP MODEL & BURDEN GW/OBP
# =============================================================================

def cusp_1d_integrals(z):
    """Evaluate the 4 1D Macdonald cusp integrals (I_A0, I_A2, I_B0, I_AB) at argument z."""
    umax = math.sqrt(max((42.0 / z) ** (2.0 / 3.0) - 1.0, 1.0))
    smax = math.asinh(umax)
    xs, ws = np.polynomial.legendre.leggauss(72)
    s = 0.5 * smax * (xs + 1.0)
    w_s = 0.5 * smax * ws
    u = np.sinh(s)
    du = np.cosh(s) * w_s
    w = 1.0 + u**2
    arg = z * w**1.5
    k1 = special.kv(1.0 / 3.0, arg)
    k2 = special.kv(2.0 / 3.0, arg)
    return (
        float(2.0 * np.sum(du * w * k1**2)),
        float(2.0 * np.sum(du * u**2 * w * k1**2)),
        float(2.0 * np.sum(du * w**2 * k2**2)),
        float(2.0 * np.sum(du * w**1.5 * k1 * k2)),
    )


def cusp_asym_mode(n, n0, psi, Np, Nm, mode_mult):
    """Asymptotic point-source massive KR mode power Gamma_n for cusp-bearing loop."""
    M = n0 / n
    zp = n0**3 / (3.0 * n**2 * Np)
    zm = n0**3 / (3.0 * n**2 * Nm)
    A0p, A2p, B0p, ABp = cusp_1d_integrals(zp)
    A0m, A2m, B0m, ABm = cusp_1d_integrals(zm)
    pref = mode_mult * (4.0 / (9.0 * np.pi**2)) * (n**2 * M**10) / (Np**2 * Nm**2 * abs(math.sin(psi)))
    T1 = pref * (math.sin(psi) ** 2 * (A2p * A2m + B0p * B0m) + math.cos(psi) ** 2 * (A2p * B0m + B0p * A2m))
    T2 = pref * (A2p * A0m + A0p * A2m + B0m * A0p + B0p * A0m - 2.0 * math.cos(psi) * ABp * ABm)
    return T1 + T2, T1, T2


def compute_cusp_C(Np, Nm, psi, c_cut=np.inf):
    """
    Asymptotic point-source cusp coefficient C_cusp = lim_{n0->inf} n0^{1/2} Gamma_KR^cusp(n0),
    optionally truncated at harmonic cutoff n <= c_cut * n0^(3/2) (z >= z_cut).
    """
    r = math.sqrt(Nm / Np)
    a_eff = math.sqrt(Np * Nm)
    z_cut = 0.0 if np.isinf(c_cut) else 1.0 / (3.0 * c_cut**2 * a_eff)
    t_min = z_cut ** (1.0 / 6.0)
    t_max = 1.8
    if t_min >= t_max:
        return 0.0, 0.0, 0.0, np.zeros(8)
    edges = sorted(set([t_min, max(t_min, 0.5), t_max]))
    acc = np.zeros(8)
    for a_t, b_t in zip(edges[:-1], edges[1:]):
        if b_t <= a_t:
            continue
        xt, wt = np.polynomial.legendre.leggauss(48)
        ts = 0.5 * (b_t - a_t) * xt + 0.5 * (b_t + a_t)
        ws = 0.5 * (b_t - a_t) * wt
        for t, w_t in zip(ts, ws):
            z = float(t**6)
            jac = float(6.0 * t**20)
            A0p, A2p, B0p, ABp = cusp_1d_integrals(z * r)
            A0m, A2m, B0m, ABm = cusp_1d_integrals(z / r)
            acc += w_t * jac * np.array([
                A2p * A2m, B0p * B0m, A2p * B0m, B0p * A2m,
                A2p * A0m, A0p * A2m, B0m * A0p + B0p * A0m, ABp * ABm,
            ])
    n_cusps = 2 * Np * Nm
    pref = n_cusps * (6.0 * math.sqrt(3.0)) / (np.pi**2 * abs(math.sin(psi)) * math.sqrt(a_eff))
    T1 = float(pref * (math.sin(psi) ** 2 * (acc[0] + acc[1]) + math.cos(psi) ** 2 * (acc[2] + acc[3])))
    T2 = float(pref * (acc[4] + acc[5] + acc[6] - 2.0 * math.cos(psi) * acc[7]))
    return T1 + T2, T1, T2, acc


def burden_gw_mode(n, psi, Np=1, Nm=1, Nth=64, Nph=64):
    """Exact Weinberg GW mode power P_n / (G mu^2) for Burden (Np, Nm, psi) loop."""
    if n % Np != 0 or n % Nm != 0:
        return 0.0
    mp, mm = n // Np, n // Nm
    u, wu = np.polynomial.legendre.leggauss(Nth)
    u = 0.5 * (u + 1.0)
    wu = 0.5 * wu
    ph, wph = np.polynomial.legendre.leggauss(Nph)
    ph = np.pi * (ph + 1.0)
    wph = np.pi * wph
    U_g, PH = np.meshgrid(u, ph, indexing="ij")
    W = np.outer(wu, wph)
    sth = np.sqrt(1.0 - U_g**2)
    rx, ry, rz = sth * np.cos(PH), sth * np.sin(PH), U_g
    kp = ry * math.cos(psi) + rz * math.sin(psi)
    km = ry
    Ap = np.sqrt(rx**2 + kp**2)
    Am = np.sqrt(rx**2 + km**2)

    def four_vec(m_ord, rx_a, k_a, A_a, cy, cz):
        z = m_ord * A_a
        safe_A = np.where(A_a > 1e-15, A_a, 1.0)
        cphi = np.where(A_a > 1e-15, rx_a / safe_A, 1.0)
        sphi = np.where(A_a > 1e-15, k_a / safe_A, 0.0)
        Jm = special.jv(m_ord, z)
        Jmp = special.jvp(m_ord, z, 1)
        safe_z = np.where(z > 1e-14, z, 1.0)
        Is = np.where(z > 1e-14, -(m_ord / safe_z) * Jm, -0.5 if m_ord == 1 else 0.0)
        Ic = 1j * Jmp
        Ix = -(Is * cphi + Ic * sphi)
        Ipar = Ic * cphi - Is * sphi
        return 2.0 * np.pi * np.stack([Jm, Ix, Ipar * cy, Ipar * cz], axis=-1)

    Up = four_vec(mp, rx, kp, Ap, math.cos(psi), math.sin(psi))
    Um = four_vec(mm, rx, km, Am, 1.0, 0.0)

    def mdot(A, B):
        return A[..., 0] * B[..., 0] - A[..., 1] * B[..., 1] - A[..., 2] * B[..., 2] - A[..., 3] * B[..., 3]

    uu = np.real(mdot(np.conj(Up), Up))
    vv = np.real(mdot(np.conj(Um), Um))
    uvs = np.abs(mdot(np.conj(Up), Um)) ** 2
    uv = np.abs(mdot(Up, Um)) ** 2
    return float(2.0 * (n**2 / (2.0 * np.pi**3)) * np.sum(W * (uu * vv + uvs - uv)))


def run_section_5():
    print("\n" + "=" * 78)
    print("SECTION 5: POINT-SOURCE MASSIVE CUSP MODEL, BURDEN GW, & OBP OVERLAP")
    print("=" * 78)
    bessel_checks = [
        ("Burden(1,1,90d)", 1, 1, 0.5 * np.pi, 2, 350),
        ("Burden(1,1,60d)", 1, 1, np.pi / 3.0, 2, 350),
        ("Burden(1,2,90d)", 1, 2, 0.5 * np.pi, 8, 360),
    ]
    print("Direct Bessel vs asymptotic point-source massive Damour-Vilenkin check (n0=30):")
    for label, Np, Nm, psi, mult, n_val in bessel_checks:
        ex, ex1, ex2 = gamma_n_burden_bessel(n_val, 30.0, psi, Np, Nm, Nth=120, Nph=120)
        as_, as1, as2 = cusp_asym_mode(n_val, 30.0, psi, Np, Nm, mult)
        r_tot, r1, r2 = ex / as_, ex1 / as1, ex2 / as2
        assert abs(r_tot - 1.0) < 0.025 and abs(r1 - 1.0) < 0.025 and abs(r2 - 1.0) < 0.025
        print(f"  {label} n={n_val}: exact={ex:.5e}, asym={as_:.5e}, ratio={r_tot:.4f} (T1:{r1:.4f}, T2:{r2:.4f})")

    C11_90, T1_90, T2_90, acc_r1 = compute_cusp_C(1, 1, 0.5 * np.pi)
    J22, JBB, J2B, _, J20, _, JB0_x2, JAB = acc_r1
    JB0 = 0.5 * JB0_x2
    assert abs(J22 / J20 - 4.0) < 1e-6, f"J22/J20 != 4: {J22/J20}"
    pref0 = 6.0 * math.sqrt(3.0) / np.pi**2
    c_T1_sin = pref0 * (J22 + JBB)
    c_T1_cos = pref0 * (2.0 * J2B)
    c_T2_0 = pref0 * (2.0 * J20 + 2.0 * JB0)
    c_T2_cos = pref0 * (-2.0 * JAB)
    print(f"\nUniversal r=1 cusp integrals (J22/J20 = {J22/J20:.8f}):")
    print(f"  J_22={J22:.6f}, J_BB={JBB:.6f}, J_2B={J2B:.6f}, J_20={J20:.6f}, J_B0={JB0:.6f}, J_AB={JAB:.6f}")
    print(f"  Per cusp (r=1): T1 = [{c_T1_sin:.4f} sin^2(psi) + {c_T1_cos:.4f} cos^2(psi)]/|sin psi|")
    print(f"                  T2 = [{c_T2_0:.4f} {c_T2_cos:+.4f} cos(psi)]/|sin psi|")
    print(f"  Burden(1,1,90d) T2/(T1+T2) = {T2_90/C11_90:.4f} (T1={T1_90:.4f}, T2={T2_90:.4f}, total={C11_90:.4f})")

    # Cross-check Weinberg GW formula on Burden(1,1,90d) n=1 against Martin-Scherrer (2612.15885 Eq. 20)
    p1_w = burden_gw_mode(1, 0.5 * np.pi, 1, 1, Nth=72, Nph=72)
    u_g, wu_g = np.polynomial.legendre.leggauss(72)
    u_g = 0.5 * (u_g + 1.0); wu_g = 0.5 * wu_g
    ph_g, wph_g = np.polynomial.legendre.leggauss(72)
    ph_g = np.pi * (ph_g + 1.0); wph_g = np.pi * wph_g
    U_g, PH_g = np.meshgrid(u_g, ph_g, indexing="ij")
    W_g = np.outer(wu_g, wph_g)
    sth = np.sqrt(1.0 - U_g**2)
    rx, ry, rz = sth * np.cos(PH_g), sth * np.sin(PH_g), U_g
    st_m, ct_m = np.sqrt(rx**2 + ry**2), rz
    st_p, ct_p = np.sqrt(rx**2 + rz**2), -ry
    Jm, Jmp = special.jv(1, st_m), special.jvp(1, st_m, 1)
    Jp, Jpp = special.jv(1, st_p), special.jvp(1, st_p, 1)
    cm_cot = ct_m / np.maximum(st_m, 1e-12)
    cp_cot = ct_p / np.maximum(st_p, 1e-12)
    p1_ms = float(2.0 * (8.0 * np.pi) * np.sum(W_g * ((cm_cot * cp_cot * Jm * Jp - Jmp * Jpp) ** 2 + (cm_cot * Jm * Jpp - cp_cot * Jmp * Jp) ** 2)))
    assert abs(p1_w / p1_ms - 1.0) < 1e-5, f"Weinberg vs MS26 mismatch: {p1_w} vs {p1_ms}"

    # OBP (gr-qc/9812040) use L = |D phi|^2 - (1/4)F^2 - (lambda/4)(|phi|^2 - eta^2)^2
    # with eta = e = 1, lambda = 2 => m_s = m_g = sqrt(2), so r_c = m^(-1) = 1/sqrt(2)
    # in OBP units; thus best-fit r_ov = 1.15 eta^(-1) = 1.15*sqrt(2) r_c = 1.6263 r_c.
    r_ov_rc = 1.15 * math.sqrt(2.0)
    cusp_table = []
    print(f"\n  OBP (gr-qc/9812040 Eq. 10) unit conversion: r_ov = 1.15 eta^(-1) = 1.15*sqrt(2) r_c = {r_ov_rc:.4f} r_c")
    print(f"  {'Loop':10s} | {'Gamma_GW':>8s} | {'C_cusp':>7s} | {'P_KR':>7s} | {'P_ov(OBP)':>10s} | {'L_KR*(Gmu)^2 (thin)':>19s} | {'L_ov*(Gmu)^2':>12s}")
    for (Np, Nm, psi_deg) in [(1, 1, 90), (1, 1, 60), (1, 1, 30), (1, 2, 90), (1, 2, 60), (1, 3, 90), (1, 3, 60)]:
        psi = math.radians(psi_deg)
        step = math.lcm(Np, Nm)
        s_gw, p_last = 0.0, 0.0
        for k in range(1, 26):
            pn = burden_gw_mode(k * step, psi, Np, Nm, Nth=56, Nph=56)
            s_gw += pn
            p_last = pn
        Gamma_GW = s_gw + 3.0 * 25.0 * p_last
        C_cusp, _, _, _ = compute_cusp_C(Np, Nm, psi)
        P_KR = C_cusp / math.sqrt(np.pi)
        L_KR = (P_KR / Gamma_GW) ** 2
        if Np != Nm:
            xpp2 = Np**2 + Nm**2 + 2.0 * Np * Nm * math.cos(psi)
            xdp2 = Np**2 + Nm**2 - 2.0 * Np * Nm * math.cos(psi)
            dot2 = (Nm**2 - Np**2) ** 2
            rad = math.sqrt((xpp2 + xdp2) / dot2 - 1.0 / xpp2)
            n_cusps = 2 * Np * Nm
            P_ov_obp = 4.0 * n_cusps * math.sqrt(3.0 * r_ov_rc * rad / np.pi)
            L_ov = (P_ov_obp / Gamma_GW) ** 2
            ov_s, lov_s = f"{P_ov_obp:10.2f}", f"{L_ov:12.4f}"
        else:
            P_ov_obp, L_ov = None, None
            ov_s, lov_s = "  (deg.)  ", "   (deg.)   "
        cusp_table.append((Np, Nm, psi_deg, Gamma_GW, C_cusp, P_KR, P_ov_obp, L_KR, L_ov))
        print(f"  ({Np},{Nm},{psi_deg:2d}d)  | {Gamma_GW:8.2f} | {C_cusp:7.2f} | {P_KR:7.2f} | {ov_s} | {L_KR:19.4f} | {lov_s}")
    return cusp_table


# =============================================================================
# SECTION 6: FINITE-CORE FORM-FACTOR & UV-CUTOFF SENSITIVITY AT CRITICAL COUPLING
# =============================================================================

def run_section_6(sol_bvp, C_t1_phys_mu, cusp_table):
    print("\n" + "=" * 78)
    print("SECTION 6: FINITE-CORE FORM-FACTOR & UV-CUTOFF SENSITIVITY (r_c = m^(-1))")
    print("=" * 78)
    # 6a. Exact BPS magnetic-flux core form factor F_BPS(q r_c) = int_0^inf a'(r) J0(q r) dr
    r_g = np.linspace(1e-4, 30.0, 6000)
    f, _ = sol_bvp.sol(r_g)
    ap = 0.5 * r_g * (1.0 - f**2)
    norm_flux = float(integrate.simpson(ap, x=r_g))
    q_tab = np.linspace(0.0, 30.0, 600)
    F_tab = np.array([float(integrate.simpson(ap * special.j0(q * r_g), x=r_g) / norm_flux) for q in q_tab])

    def F_fast(q):
        return np.interp(q, q_tab, F_tab, left=1.0, right=0.0)

    print("Exact BPS magnetic-flux form factor F_BPS(q r_c) (with exact <r^2>_flux = 6 r_c^2):")
    for qv in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0):
        fv = float(integrate.simpson(ap * special.j0(qv * r_g), x=r_g) / norm_flux)
        print(f"  q*r_c = {qv:3.1f}: F_BPS = {fv:.6f}, |F_BPS|^2 = {fv**2:.6f}")
    assert abs(float(integrate.simpson(ap * special.j0(1.0 * r_g), x=r_g) / norm_flux) - 0.311506) < 1e-5

    # 6b. GV(90d) frequency-spectrum integral using cancellation-free sinh mapping
    def dI_dx_gv90_sinh(x, Na=44, Nb=44):
        invx2 = 1.0 / (x * x)
        b2 = 1.0 - invx2
        beta = math.sqrt(b2)
        tmax = math.asinh(x)
        pmax = math.asinh(x * 0.25 * math.pi)
        tg, wtg = np.polynomial.legendre.leggauss(Na)
        tg = 0.5 * tmax * (tg + 1.0); wtg = 0.5 * tmax * wtg
        pg, wpg = np.polynomial.legendre.leggauss(Nb)
        pg = 0.5 * pmax * (pg + 1.0); wpg = 0.5 * pmax * wpg
        T, P = np.meshgrid(tg, pg, indexing="ij")
        W = np.outer(wtg, wpg)
        u = np.sinh(T) / x
        psi = np.sinh(P) / x
        jac = (np.cosh(T) / x) * (np.cosh(P) / x)
        s2 = np.maximum(1.0 - u**2, 0.0)
        sth = np.sqrt(s2)
        sp, cp_a = np.sin(psi), np.cos(psi)
        om_p = invx2 + b2 * (u**2 + s2 * sp**2)
        om_m = invx2 + b2 * (u**2 + s2 * cp_a**2)
        num = u**2 + invx2 * s2
        base = 16.0 * (16.0 / np.pi**2) * (beta / x**2) * W * jac * num / (om_p**2 * om_m**2)
        cp, cm = sth * cp_a, sth * sp
        f_inv2 = 0.0
        for s1 in (1.0, -1.0):
            one_m_p = om_p / (1.0 + beta * cp) if s1 > 0 else (1.0 + beta * cp)
            for s2_ in (1.0, -1.0):
                one_m_m = om_m / (1.0 + beta * cm) if s2_ > 0 else (1.0 + beta * cm)
                kp2 = np.maximum(2.0 * x**2 * one_m_p * one_m_m - 1.0, 0.0)
                f_inv2 += 0.25 * (F_fast(np.sqrt(kp2)) ** 2)
        return float(np.sum(base)), float(np.sum(base * f_inv2))

    bare, lab_ff, inv_ff, gauss_ff = 0.0, 0.0, 0.0, 0.0
    edges = [0.0, 0.5, 1.5, 3.5, 7.0, 12.0, 20.0]
    for a_s, b_s in zip(edges[:-1], edges[1:]):
        xs, ws = np.polynomial.legendre.leggauss(22)
        sg = 0.5 * (b_s - a_s) * xs + 0.5 * (b_s + a_s)
        wsg = 0.5 * (b_s - a_s) * ws
        for s, w in zip(sg, wsg):
            x = math.cosh(s)
            db, di = dI_dx_gv90_sinh(x)
            sh = math.sinh(s)
            bare += w * db * sh
            inv_ff += w * di * sh
            kr = math.sqrt(x * x - 1.0)
            lab_ff += w * db * sh * (float(F_fast(kr)) ** 2)
            gauss_ff += w * db * sh * math.exp(-0.5 * kr * kr)

    bare_err = abs(bare - 12.0 * np.pi) / (12.0 * np.pi)
    assert bare_err < 1e-6, f"GV(90d) frequency-spectrum integral error too large: {bare_err}"
    assert abs(lab_ff / (12.0 * np.pi) - 0.0363) < 0.001
    assert abs(inv_ff / (12.0 * np.pi) - 0.0746) < 0.001
    assert abs(gauss_ff / (12.0 * np.pi) - 0.1535) < 0.001

    gv_cut_results = []
    for xc in (1.5, 2.0, 3.0, 5.0, 10.0, 20.0):
        s_max = math.acosh(xc)
        se = sorted(set([0.0, min(0.5, s_max), min(1.5, s_max), s_max]))
        Ic = 0.0
        for a_s, b_s in zip(se[:-1], se[1:]):
            if b_s <= a_s:
                continue
            xs, ws = np.polynomial.legendre.leggauss(20)
            sg = 0.5 * (b_s - a_s) * xs + 0.5 * (b_s + a_s)
            wsg = 0.5 * (b_s - a_s) * ws
            for s, w in zip(sg, wsg):
                x = math.cosh(s)
                db, _ = dI_dx_gv90_sinh(x)
                Ic += w * db * math.sinh(s)
        gv_cut_results.append((xc, Ic, Ic / (12.0 * np.pi), 2.0 * Ic))

    print(f"\nGV(90d) point-source vs finite-core form factors (bare = {bare:.8f}, rel err vs 12*pi = {bare_err:.2e}):")
    print(f"  Bare point source (thin string)            : I = {12*np.pi:7.4f} (100.00%), P = {24*np.pi:6.2f} mu/(L/r_c)")
    print(f"  Lab-frame BPS form factor |F_BPS(k r_c)|^2 : I = {lab_ff:7.4f} ({100*lab_ff/(12*np.pi):6.2f}%), P = {2*lab_ff:6.2f} mu/(L/r_c)")
    print(f"  Worldsheet-normal |F_BPS(k_perp r_c)|^2    : I = {inv_ff:7.4f} ({100*inv_ff/(12*np.pi):6.2f}%), P = {2*inv_ff:6.2f} mu/(L/r_c)")
    print(f"  Gaussian exp(-k^2 r_c^2 / 2)               : I = {gauss_ff:7.4f} ({100*gauss_ff/(12*np.pi):6.2f}%), P = {2*gauss_ff:6.2f} mu/(L/r_c)")
    print("  Sharp frequency cutoff x = omega/M <= x_cut (preserves 1/(L/r_c) scaling, lowers prefactor):")
    for xc, Ic, frac, P_c in gv_cut_results:
        print(f"    x_cut = {xc:4.1f} (k_cut r_c = {math.sqrt(xc**2-1):5.2f}): I = {Ic:7.4f} ({100*frac:5.2f}%), P = {P_c:6.2f} mu/(L/r_c)")

    # 6c. Cusp harmonic-cutoff sensitivity n <= c_cut * n0^(3/2)
    # Matching OBP core-overlap scale s_ov = 2*pi*sigma_c/L to stationary-phase width s_n = (3/(n a_eff))^(1/3),
    # with r_ov = 1.15 eta^(-1) = 1.15*sqrt(2) r_c = 1.6263 r_c:
    r_ov_rc = 1.15 * math.sqrt(2.0)
    rad_12 = math.sqrt((5.0 + 5.0) / 9.0 - 1.0 / 5.0)
    s_ov_coeff_12 = math.sqrt(3.0 * r_ov_rc * rad_12)  # s_ov = s_ov_coeff / sqrt(n0)
    c_cut_ov_12 = 3.0 / (math.sqrt(2.0) * s_ov_coeff_12**3)

    print(f"\nCusp harmonic-cutoff sensitivity n <= c_cut * n0^(3/2):")
    print(f"  Burden(1,2,90d) OBP overlap angle s_ov = {s_ov_coeff_12:.3f}/sqrt(n0) meets s_n = (3/(n*sqrt(2)))^(1/3) at c_cut ~ {c_cut_ov_12:.3f}")
    cusp_cut_summary = {}
    for (Np, Nm, lbl) in [(1, 1, "Burden(1,1,90d)"), (1, 2, "Burden(1,2,90d)")]:
        C_full, _, _, _ = compute_cusp_C(Np, Nm, 0.5 * np.pi)
        print(f"  {lbl} (bare C_cusp = {C_full:.4f}, P_KR = {C_full/math.sqrt(np.pi):.2f} mu/sqrt(L/r_c)):")
        rows = []
        for c_cut in (0.5, 1.0, 2.0, 3.0, 5.0, 10.0):
            Cc, _, _, _ = compute_cusp_C(Np, Nm, 0.5 * np.pi, c_cut=c_cut)
            Pc = Cc / math.sqrt(np.pi)
            frac = Cc / C_full
            rows.append((c_cut, Cc, frac, Pc))
            print(f"    c_cut = {c_cut:4.1f}: C = {Cc:7.4f} ({100*frac:5.2f}%), P_KR = {Pc:6.2f} mu/sqrt(L/r_c)")
        cusp_cut_summary[lbl] = rows

    # Fixed lab-frequency cutoff n_cut = c_lab * n0 (omega <= c_lab * M) => exponential suppression at large n0
    c_lab = 5.0
    print(f"\n  Fixed lab-frequency cutoff n <= {c_lab:.0f}*n0 (omega <= {c_lab:.0f} M) on Burden(1,2,90d):")
    prev_val = None
    for n0_val in (25.0, 100.0, 400.0):
        c_eff = c_lab / math.sqrt(n0_val)
        Cc_lab, _, _, _ = compute_cusp_C(1, 2, 0.5 * np.pi, c_cut=c_eff)
        Pc_lab = Cc_lab / math.sqrt(np.pi)
        print(f"    n0 = {n0_val:5.1f} (L/r_c = {4*np.pi*n0_val:6.1f}, c_eff = {c_eff:.3f}): P_KR_cut = {Pc_lab:.3e} mu/sqrt(L/r_c)")
        if prev_val is not None:
            assert Pc_lab < 0.05 * prev_val  # rapid exponential suppression
        prev_val = Pc_lab

    # Empirical check showing P_part >= P_KR^thin does NOT hold in finite-core AH lattice data:
    c12 = [r for r in cusp_table if (r[0], r[1], r[2]) == (1, 2, 90)][0]
    P_kr_gv90 = 24.0 * np.pi
    P_kr_c12, P_ov_c12 = c12[5], c12[6]
    assert C_t1_phys_mu < P_kr_gv90  # 68.83 < 75.40
    assert P_ov_c12 < P_kr_c12       # 19.48 < 38.15
    print(f"\nEmpirical falsification of P_part >= P_KR^thin at beta = 1 (r_c = m^(-1)):")
    print(f"  Kinky Type I lattice (2408.02364, calibrated): {C_t1_phys_mu:.2f} vs point-source GV(90d) {P_kr_gv90:.2f} mu/(L/r_c) (ratio = {C_t1_phys_mu/P_kr_gv90:.3f} < 1)")
    print(f"  Cuspy OBP lattice-calibrated (gr-qc/9812040):  {P_ov_c12:.2f} vs point-source (1,2,90d) {P_kr_c12:.2f} mu/sqrt(L/r_c) (ratio = {P_ov_c12/P_kr_c12:.3f} < 1)")
    return lab_ff, inv_ff, cusp_cut_summary


# =============================================================================
# SECTION 7: DIRECT BPS BOUND-MODE BVP & UNIFORM-SATURATION BREAKDOWN CEILING
# =============================================================================

def solve_bps_modes_sparse(sol_bvp, M, R_box=30.0):
    """Fast O(M) sparse eigenvalue + coupled outgoing-wave BVP solve for BPS shape & vector modes."""
    h = R_box / (M + 1)
    rs = np.arange(1, M + 1) * h
    fg, ag = sol_bvp.sol(rs)
    U = 1.5 * fg**2 - 0.5 + ((1.0 - ag) / rs) ** 2
    V = fg**2 + 1.0 / rs**2
    W = -2.0 * fg * (1.0 - ag) / rs
    dk = 2.0 / h**2 - 1.0 / (4.0 * rs**2)
    ok = (-1.0 / h**2) * np.ones(M - 1)

    H11 = sparse.diags([ok, dk + U, ok], [-1, 0, 1], format="csc")
    H22 = sparse.diags([ok, dk + V, ok], [-1, 0, 1], format="csc")
    H12 = sparse.diags([W], [0], format="csc")
    H_full = sparse.bmat([[H11, H12], [H12, H22]], format="csc")

    ev, vec = spla.eigsh(H_full, k=1, sigma=0.75, which="LM")
    w_s2 = float(ev[0])
    w_s = math.sqrt(w_s2)
    pm = vec[:M, 0] / np.sqrt(rs)
    am = vec[M:, 0] / np.sqrt(rs)
    if pm[5] < 0:
        pm, am = -pm, -am
    nrm = math.sqrt(float(2.0 * np.pi * np.sum((pm**2 + am**2) * rs) * h))
    pm /= nrm
    am /= nrm

    fp_g = fg * (1.0 - ag) / rs
    ap_g = 0.5 * rs * (1.0 - fg**2)
    kappa_pi = float(np.sum(rs**2 * fp_g * pm + rs * ap_g * am) * h)

    gp = float(2.0 * np.pi * np.sum((1.5 * fg * pm**3 + 3.0 * fg * pm * am**2 - 3.0 * pm**2 * am * (1.0 - ag) / rs) * rs) * h)
    Fp = pm * am * (1.0 - ag) / rs - 0.5 * fg * am**2 - 0.75 * fg * pm**2 + 0.5 * gp * pm
    Fa = 0.5 * pm**2 * (1.0 - ag) / rs - fg * pm * am + 0.5 * gp * am
    q = math.sqrt(4.0 * w_s2 - 1.0)

    A_mat = (H_full - 4.0 * w_s2 * sparse.eye(2 * M, format="csc")).astype(complex).tolil()
    for idx in (M - 1, 2 * M - 1):
        A_mat[idx, idx - 1] = -2.0 / h**2
        A_mat[idx, idx] = A_mat[idx, idx] + 2j * q / h
    A_csc = A_mat.tocsc()

    sr = spla.spsolve(A_csc, np.concatenate([np.sqrt(rs) * Fp, np.sqrt(rs) * Fa]))
    tail = max(M // 12, 30)
    Ap = float(np.mean(np.abs(sr[:M][-tail:])))
    Aa = float(np.mean(np.abs(sr[M:][-tail:])))
    assert np.std(np.abs(sr[:M][-tail:])) / Ap < 1e-3
    Gamma_shape = 4.0 * np.pi * q * (Ap**2 + Aa**2) / w_s
    frac_s_shape = Ap**2 / (Ap**2 + Aa**2)

    r_half = (np.arange(M) + 0.5) * h
    f_zh, _ = sol_bvp.sol(r_half)
    r_face = np.arange(M + 1) * h
    diag_z = (r_face[1:] + r_face[:-1]) / (r_half * h**2) + f_zh**2
    off_z = -r_face[1:-1] / (np.sqrt(r_half[:-1] * r_half[1:]) * h**2)
    H_z = sparse.diags([off_z, diag_z, off_z], [-1, 0, 1], format="csc")
    ez, vec_z = spla.eigsh(H_z, k=1, sigma=0.75, which="LM")
    w_z2 = float(ez[0])
    Az_m = vec_z[:, 0] / np.sqrt(r_half)
    Az_m /= math.sqrt(float(2.0 * np.pi * np.sum(Az_m**2 * r_half) * h))
    Az_g = np.interp(rs, r_half, Az_m)
    srz = spla.spsolve(A_csc, np.concatenate([np.sqrt(rs) * (-0.5 * fg * Az_g**2), np.zeros(M)]))
    Az_p = float(np.mean(np.abs(srz[:M][-tail:])))
    Az_a = float(np.mean(np.abs(srz[M:][-tail:])))
    Gamma_vec = 4.0 * np.pi * q * (Az_p**2 + Az_a**2) / math.sqrt(w_z2)
    frac_s_vec = Az_p**2 / (Az_p**2 + Az_a**2)

    return w_s2, w_z2, kappa_pi, Gamma_shape, frac_s_shape, Gamma_vec, frac_s_vec


def run_section_7(sol_bvp, P_phys_net_mu):
    print("\n" + "=" * 78)
    print("SECTION 7: DIRECT BPS BOUND-MODE BVP & UNIFORM SATURATION CEILING")
    print("=" * 78)
    conv = []
    for M in (400, 800, 1200):
        res = solve_bps_modes_sparse(sol_bvp, M, R_box=30.0)
        conv.append((M, *res))
        w_s2, w_z2, kpi, Gs, fs, Gz, fz = res
        ks = 2.0 * np.pi * Gs / w_s2
        kz = 2.0 * np.pi * Gz / w_z2
        print(f"  M={M:4d}: w_s^2={w_s2:.6f}, w_z^2={w_z2:.6f}, Gamma_s={Gs:.6f} (ks={ks:.6f}), Gamma_z={Gz:.6f} (kz={kz:.6f})")

    _, w_s2, w_z2, kpi, Gs, fs, Gz, fz = conv[-1]
    assert abs(w_s2 - 0.7774) < 5e-4
    assert abs(w_z2 - w_s2) < 5e-4
    assert abs(2.0 * kpi - 0.7646) < 2e-3
    assert abs(Gs - 0.00231) < 5e-5
    assert abs(Gz - 0.00119) < 5e-5

    ks = 2.0 * np.pi * Gs / w_s2
    kz = 2.0 * np.pi * Gz / w_z2
    kmin = 1.0 / (1.0 / ks + 1.0 / kz)

    eps_b = 0.25
    tau_s = 1.0 / (ks * eps_b)
    tau_z = 1.0 / (kz * eps_b)
    P_hind_mu = 1.0 / 0.14

    Lsat_s_24 = P_phys_net_mu / (ks * eps_b**2)
    Lsat_z_24 = P_phys_net_mu / (kz * eps_b**2)
    Lsat_m_24 = P_phys_net_mu / (kmin * eps_b**2)
    Lsat_s_21 = P_hind_mu / (ks * eps_b**2)
    Lsat_m_21 = P_hind_mu / (kmin * eps_b**2)

    assert 4000.0 < Lsat_s_24 < 5000.0
    assert 13000.0 < Lsat_m_24 < 14500.0

    # Smooth-curvature pumping estimate at L/r_c = 10^4:
    # Under standard L^2(R^2) normalization (2*pi*int (phi^2 + a^2) r dr = 1),
    # I_kappa = int (r^2 f' phi + r a' a) dr = 0.38231, giving canonical |kappa| = pi*I_kappa = 0.3823*pi;
    # 2603.05243 Eq. (27) prints -0.7646*pi = -2*pi*I_kappa. We report both (both >12 orders below saturation).
    kappa_canon = kpi * np.pi
    kappa_pub = (2.0 * kpi) * np.pi
    R_1e4 = (2.0 * np.pi / 1e4) ** 2
    eps_curv_canon = (kappa_canon**2 * R_1e4**2 / (2.0 * w_s2)) / np.pi
    P_curv_canon = ks * eps_curv_canon**2 * 1e4
    eps_curv_pub = (kappa_pub**2 * R_1e4**2 / (2.0 * w_s2)) / np.pi
    P_curv_pub = ks * eps_curv_pub**2 * 1e4

    print(f"\nConverged M=1200 BPS bound-mode parameters:")
    print(f"  omega_s^2 = {w_s2:.6f} (omega_s = {math.sqrt(w_s2):.6f}), omega_z^2 = {w_z2:.6f}")
    print(f"  Curvature integral I_kappa = {kpi:.6f} (canonical |kappa|/pi = {kpi:.4f}; 2*I_kappa = {2.0*kpi:.4f} matches 2603.05243 Eq. 27 printed 0.7646)")
    print(f"  Shape mode:  Gamma_11 = {Gs:.6f} ({100*fs:.1f}% scalar), kappa_rad^(s) = {ks:.6f}, tau_dep(0.25) = {tau_s:.1f} r_c")
    print(f"  Vector mode: Gamma_z  = {Gz:.6f} ({100*fz:.1f}% scalar), kappa_rad^(z) = {kz:.6f}, tau_dep(0.25) = {tau_z:.1f} r_c")
    print(f"  Cauchy-Schwarz optimal shape+vector mix: kappa_min = {kmin:.6f}")
    print(f"  Uniform saturation ceiling L_sat / r_c at eps_b = 0.25:")
    print(f"    P = {P_phys_net_mu:.2f} mu (2408.02364 corrected): shape = {Lsat_s_24:.0f}, vector = {Lsat_z_24:.0f}, optimal mix = {Lsat_m_24:.0f}")
    print(f"    P = {P_hind_mu:.2f} mu (2103.16248 1/0.14):       shape = {Lsat_s_21:.0f}, optimal mix = {Lsat_m_21:.0f}")
    print(f"  Smooth curvature pumping at L/r_c = 10^4 (scales as (r_c/L)^7):")
    print(f"    Canonical |kappa| = 0.3823*pi: eps_b^curv ~ {eps_curv_canon:.2e}, P_curv/mu ~ {P_curv_canon:.2e}")
    print(f"    2603.05243 Eq. 27 |kappa| = 0.7646*pi: eps_b^curv ~ {eps_curv_pub:.2e}, P_curv/mu ~ {P_curv_pub:.2e}")
    return Lsat_s_24, Lsat_z_24, Lsat_m_24


# =============================================================================
# SECTION 8: MULTI-REGIME MODEL ESTIMATES & TWO-POPULATION CRITERION
# =============================================================================

def run_section_8(net_Gmu_coeff, Lcrit_t1_Gmu, Lcrit_gv_min, cusp_table):
    print("\n" + "=" * 78)
    print("SECTION 8: MULTI-REGIME MODEL ESTIMATES & TWO-POPULATION CRITERION")
    print("=" * 78)
    P_kr_gv90 = 24.0 * np.pi
    L_gv90_c = 3.0 * np.pi / (8.0 * math.log(2.0))
    c11 = [r for r in cusp_table if (r[0], r[1], r[2]) == (1, 1, 90)][0]
    c12 = [r for r in cusp_table if (r[0], r[1], r[2]) == (1, 2, 90)][0]
    P_kr_c11, L_c11_c = c11[5], c11[7]
    P_kr_c12, P_ov_c12, L_c12_c, L_ov12_c = c12[5], c12[6], c12[7], c12[8]

    print(f"Benchmark model estimates across weak gravitational coupling G mu (NOT finite-core lower bounds):")
    print(f"  {'G mu':>7s} | {'Net P_GW/P_part':>15s} | {'Type I lat. L/rc':>16s} | {'Thin KR GV(90d)':>15s} | {'Thin KR GV(min)':>15s} | {'Thin KR (1,1,90d)':>17s} | {'Thin KR (1,2,90d)':>17s} | {'OBP ov (1,2,90d)':>16s}")
    for Gmu in (1e-7, 1e-10, 1e-12, 1e-15):
        r_net = net_Gmu_coeff * Gmu
        print(
            f"  {Gmu:7.0e} | {r_net:15.2e} | {Lcrit_t1_Gmu/Gmu:16.2e} | {L_gv90_c/Gmu:15.2e} | {Lcrit_gv_min/Gmu:15.2e} | "
            f"{L_c11_c/Gmu**2:17.2e} | {L_c12_c/Gmu**2:17.2e} | {L_ov12_c/Gmu**2:16.2e}"
        )

    print(f"\nSensitivity of point-source thin-string KR model estimates to Gamma_GW in [44, 100]:")
    for Ggw in (44.0, 50.0, 75.0, 100.0):
        c_gv = P_kr_gv90 / Ggw
        c_c11 = (P_kr_c11 / Ggw) ** 2
        c_c12 = (P_kr_c12 / Ggw) ** 2
        c_ov12 = (P_ov_c12 / Ggw) ** 2
        print(
            f"  Gamma_GW={Ggw:5.1f}: GV(90d) L_crit^KR*Gmu/rc = {c_gv:.4f} | "
            f"Cusp(1,1,90d) L_crit^KR*(Gmu)^2/rc = {c_c11:.4f} | "
            f"Cusp(1,2,90d) KR = {c_c12:.4f}, OBP = {c_ov12:.4f}"
        )

    for f_ng in (0.03, 0.25, 0.50, 0.75, 1.0):
        F_gw_inf = f_ng * 1.0 + (1.0 - f_ng) * (net_Gmu_coeff * 1e-10)
        assert abs(F_gw_inf - f_ng) < 1e-7
    print("\nTwo-population GW energy-budget criterion (G mu << 1):")
    print("  F_GW(L) = f_NG * F_GW^(NG)(L) + (1 - f_NG) * O(25.6 G mu)")
    print("  Population GW dominance (F_GW > 1/2) requires BOTH L > L_crit^(NG)(G mu) AND f_NG > 1/2,")
    print("  where L_crit^(NG)(G mu) is model-estimated as ~1.1-1.7 r_c/(G mu) for kinky loops")
    print("  and ~(0.042-0.36) r_c/(G mu)^2 for cuspy loops (finite-core OBP overlap to point-source KR).")


def main():
    t0 = time.perf_counter()
    sol_bvp, mu_num, mu_W_num, mu_ratio = run_section_1()
    dLinv_dt, net_Gmu_coeff, net_Gmu_se, C_t1_phys_mu, Lcrit_t1_Gmu = run_section_2(mu_W_num, mu_ratio)
    run_section_3()
    gv_results, Lcrit_gv_min = run_section_4()
    cusp_table = run_section_5()
    run_section_6(sol_bvp, C_t1_phys_mu, cusp_table)
    run_section_7(sol_bvp, dLinv_dt)
    run_section_8(net_Gmu_coeff, Lcrit_t1_Gmu, Lcrit_gv_min, cusp_table)
    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS & ASSERTIONS PASSED IN {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
