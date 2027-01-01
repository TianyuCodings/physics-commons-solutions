#!/usr/bin/env python3
"""
Verification script for PC-007243 (Revised):
Critical point of quantum fluid hydrogen and its sensitivity to training-cell size.

Uses Python standard library, numpy, and scipy ONLY (no network, no external files).
Reproduces every theorem check, regression, Gauss-Markov bound, covariance-aware
error propagation, classical-vs-quantum split audit, Clausius-Clapeyron check,
thermodynamic identity, 3D periodic-box aliasing geometry calculation, and
idealized reference-model physical tail / shared QMC FSC calculation reported in
SOLUTION.md.
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy import stats

# Physical constants (CODATA 2018)
A0_ANG = 0.529177210903       # Bohr radius [Angstrom]
HA_EV = 27.211386245988       # Hartree [eV]
EV_A3_TO_GPA = 160.2176634    # 1 eV / Angstrom^3 in GPa
KB_EV_K = 8.617333262e-5      # Boltzmann constant [eV / K]


def wls_line(x, y, s):
    """Exact weighted least-squares linear fit y = a + b*x with Gaussian errors s."""
    w = 1.0 / (s ** 2)
    W = np.sum(w)
    Wx = np.sum(w * x)
    Wy = np.sum(w * y)
    Wxx = np.sum(w * x * x)
    Wxy = np.sum(w * x * y)
    det = W * Wxx - Wx * Wx
    c_a = w * (Wxx - Wx * x) / det  # exact linear weights: a = sum c_a[i] * y[i]
    c_b = w * (W * x - Wx) / det    # exact linear weights: b = sum c_b[i] * y[i]
    a = float(np.dot(c_a, y))
    b = float(np.dot(c_b, y))
    cov_aa = Wxx / det
    cov_bb = W / det
    cov_ab = -Wx / det
    res = y - (a + b * x)
    chi2 = float(np.sum((res / s) ** 2))
    dof = len(x) - 2
    se_a_unscaled = float(np.sqrt(cov_aa))
    se_b_unscaled = float(np.sqrt(cov_bb))
    scale = float(np.sqrt(chi2 / dof)) if dof > 0 else np.nan
    se_a_scaled = float(se_a_unscaled * scale) if dof > 0 else np.nan
    se_b_scaled = float(se_b_unscaled * scale) if dof > 0 else np.nan
    pval = float(1.0 - stats.chi2.cdf(chi2, dof)) if dof > 0 else np.nan
    return {
        "a": a,
        "b": b,
        "c_a": c_a,
        "c_b": c_b,
        "se_a": se_a_unscaled,
        "se_a_scaled": se_a_scaled,
        "se_b": se_b_unscaled,
        "se_b_scaled": se_b_scaled,
        "cov_ab": float(cov_ab),
        "chi2": chi2,
        "dof": dof,
        "scale": scale,
        "pval": pval,
        "res": res,
    }


def dersimonian_laird_2(y1, s1, y2, s2):
    """Exact DerSimonian-Laird random-effects combination for k=2 independent models."""
    w1, w2 = 1.0 / s1**2, 1.0 / s2**2
    W = w1 + w2
    mu_fe = (w1 * y1 + w2 * y2) / W
    Q = w1 * (y1 - mu_fe)**2 + w2 * (y2 - mu_fe)**2
    C = W - (w1**2 + w2**2) / W
    tau2 = max(0.0, (Q - 1.0) / C)
    w1r, w2r = 1.0 / (s1**2 + tau2), 1.0 / (s2**2 + tau2)
    mu_re = (w1r * y1 + w2r * y2) / (w1r + w2r)
    se_re = 1.0 / np.sqrt(w1r + w2r)
    sd_pred = np.sqrt(se_re**2 + tau2)
    midpoint = 0.5 * (y1 + y2)
    half_spread = 0.5 * abs(y2 - y1)
    return {
        "Q": float(Q),
        "tau": float(np.sqrt(tau2)),
        "mu_re": float(mu_re),
        "se_re": float(se_re),
        "sd_pred": float(sd_pred),
        "midpoint": float(midpoint),
        "half_spread": float(half_spread),
        "env_lo": float(min(y1 - s1, y2 - s2)),
        "env_hi": float(max(y1 + s1, y2 + s2)),
    }


def module_1_fss_audit():
    print("=" * 76)
    print("MODULE 1: VECTOR-DECODED FSS AUDIT, QUANTUM SPLIT AUDIT & POOLING")
    print("=" * 76)

    # Exact vector PDF coordinates verified against raw PDF streams of
    # arXiv:2611.25178 critical_point.pdf
    # Panel (b) M29 axis ticks (PDF points):
    #   x: 0.000 -> 73.324620, 0.005 -> 151.795787
    #   y: 1800 K -> 92.244749, 1900 K -> 125.905228, 2000 K -> 159.565707
    x0_b, x5_b = 73.324620, 151.795787
    y1800_b, y1900_b = 92.244749, 125.905228
    px2x_b = lambda px: (px - x0_b) / (x5_b - x0_b) * 0.005
    py2T_b = lambda py: 1800.0 + (py - y1800_b) / (y1900_b - y1800_b) * 100.0

    # Panel (c) D2508 axis ticks (PDF points):
    #   x: 0.000 -> 281.764620, 0.005 -> 360.235787
    #   y: 2350 K -> 85.566482, 2400 K -> 125.966500, 2450 K -> 166.366518
    x0_c, x5_c = 281.764620, 360.235787
    y2350_c, y2400_c = 85.566482, 125.966500
    px2x_c = lambda px: (px - x0_c) / (x5_c - x0_c) * 0.005
    py2T_c = lambda py: 2350.0 + (py - y2350_c) / (y2400_c - y2350_c) * 50.0

    # Raw plotted error-bar intervals (N, px, y_lo, y_hi) in PDF points
    m29_cl_pdf = [
        (360, 202.005934, 83.390392, 92.562244),
        (576, 161.010786, 104.005107, 115.834339),
        (1200, 121.495968, 148.217066, 150.587569),
        (2592, 99.018972, 170.642331, 174.798140),
    ]
    m29_q_pdf = [
        (360, 202.005934, 62.831874, 67.698854),
        (576, 161.010786, 91.381226, 105.920821),
    ]
    d2508_cl_pdf = [
        (360, 410.445934, 68.886781, 82.781542),
        (576, 369.450786, 97.478306, 109.592330),
        (1200, 329.935968, 142.144536, 154.200802),
    ]
    d2508_q_pdf = [
        (360, 410.445934, 62.831874, 76.604536),
    ]

    # Published fitted line endpoints and plotted intercept error bars (PDF points)
    m29_cl_line_y0, m29_cl_line_y360 = 191.617841, 81.832100
    m29_cl_err_lo, m29_cl_err_hi = 188.377034, 194.858647
    m29_q_line_y0, m29_q_line_y360 = 170.060950, 65.265364
    m29_q_err_lo, m29_q_err_hi = 163.476302, 176.645598
    d2508_cl_line_y0, d2508_cl_line_y360 = 189.018662, 72.086798
    d2508_cl_err_lo, d2508_cl_err_hi = 183.178677, 194.858647

    p_paper = (0.54 + 1.0) / 0.629  # 2.4483306836

    # Decode to physical values and verify x == (N^(1/3))^(-p_paper)
    Ns_m = np.array([r[0] for r in m29_cl_pdf], float)
    xm = np.array([px2x_b(r[1]) for r in m29_cl_pdf])
    ym = np.array([py2T_b(0.5 * (r[2] + r[3])) for r in m29_cl_pdf])
    sm = np.array([0.5 * (py2T_b(r[3]) - py2T_b(r[2])) for r in m29_cl_pdf])
    assert np.allclose(xm, (Ns_m**(1/3))**(-p_paper), rtol=1e-4)
    # Cross-check against Fig. 5(a) legend printed rounded T_c(N): 1787, 1853, 1970, 2039 K
    assert np.allclose(np.round(ym), [1787, 1853, 1970, 2039])

    Ns_mq = np.array([r[0] for r in m29_q_pdf], float)
    xmq = np.array([px2x_b(r[1]) for r in m29_q_pdf])
    ymq = np.array([py2T_b(0.5 * (r[2] + r[3])) for r in m29_q_pdf])
    smq = np.array([0.5 * (py2T_b(r[3]) - py2T_b(r[2])) for r in m29_q_pdf])

    Ns_d = np.array([r[0] for r in d2508_cl_pdf], float)
    xd = np.array([px2x_c(r[1]) for r in d2508_cl_pdf])
    yd = np.array([py2T_c(0.5 * (r[2] + r[3])) for r in d2508_cl_pdf])
    sd = np.array([0.5 * (py2T_c(r[3]) - py2T_c(r[2])) for r in d2508_cl_pdf])
    assert np.allclose(xd, (Ns_d**(1/3))**(-p_paper), rtol=1e-4)

    xdq = np.array([px2x_c(r[1]) for r in d2508_q_pdf])
    ydq = np.array([py2T_c(0.5 * (r[2] + r[3])) for r in d2508_q_pdf])
    sdq = np.array([0.5 * (py2T_c(r[3]) - py2T_c(r[2])) for r in d2508_q_pdf])

    # 1a. Verify exact WLS reproduction of published lines & Gauss-Markov bounds
    fit_m29_cl = wls_line(xm, ym, sm)
    fit_d2508_cl = wls_line(xd, yd, sd)
    fit_m29_q = wls_line(xmq, ymq, smq)

    pub_m29_cl_T0 = py2T_b(m29_cl_line_y0)
    pub_m29_cl_T360 = py2T_b(m29_cl_line_y360)
    pub_m29_cl_err = 0.5 * (py2T_b(m29_cl_err_hi) - py2T_b(m29_cl_err_lo))

    pub_d2508_cl_T0 = py2T_c(d2508_cl_line_y0)
    pub_d2508_cl_T360 = py2T_c(d2508_cl_line_y360)
    pub_d2508_cl_err = 0.5 * (py2T_c(d2508_cl_err_hi) - py2T_c(d2508_cl_err_lo))

    pub_m29_q_T0 = py2T_b(m29_q_line_y0)
    pub_m29_q_err = 0.5 * (py2T_b(m29_q_err_hi) - py2T_b(m29_q_err_lo))

    assert abs(fit_m29_cl["a"] - pub_m29_cl_T0) < 0.02
    assert abs((fit_m29_cl["a"] + fit_m29_cl["b"] * xm[0]) - pub_m29_cl_T360) < 0.02
    assert abs(fit_d2508_cl["a"] - pub_d2508_cl_T0) < 0.02
    assert abs((fit_d2508_cl["a"] + fit_d2508_cl["b"] * xd[0]) - pub_d2508_cl_T360) < 0.02
    assert abs(fit_m29_q["a"] - pub_m29_q_T0) < 0.02

    print("1a. Exact WLS reproduction of Fig. 5 published regression lines:")
    print(f"  M29 Classical   (4 pts): T_c = {fit_m29_cl['a']:.2f} K (Fig5: {pub_m29_cl_T0:.2f} K), "
          f"slope = {fit_m29_cl['b']:.1f} +/- {fit_m29_cl['se_b']:.1f} K (unsc) / +/- {fit_m29_cl['se_b_scaled']:.1f} K (chi2-sc)")
    print(f"    SE(unscaled) = {fit_m29_cl['se_a']:.2f} K, SE(chi2-scaled) = {fit_m29_cl['se_a_scaled']:.2f} K "
          f"(Fig5 plotted: {pub_m29_cl_err:.2f} K, Tab3: 9 K)")
    print(f"    chi2/dof = {fit_m29_cl['chi2']:.2f}/{fit_m29_cl['dof']} (p = {fit_m29_cl['pval']:.4f}), "
          f"residuals = {np.round(fit_m29_cl['res'], 2)} K")

    print(f"  D2508 Classical (3 pts): T_c = {fit_d2508_cl['a']:.2f} K (Fig5: {pub_d2508_cl_T0:.2f} K), "
          f"slope = {fit_d2508_cl['b']:.1f} +/- {fit_d2508_cl['se_b']:.1f} K (unsc) / +/- {fit_d2508_cl['se_b_scaled']:.1f} K (chi2-sc)")
    print(f"    Gauss-Markov min SE = {fit_d2508_cl['se_a']:.2f} K, SE(chi2-scaled) = {fit_d2508_cl['se_a_scaled']:.2f} K "
          f"(Fig5 plotted: {pub_d2508_cl_err:.2f} K, Tab3: 7 K -> {fit_d2508_cl['se_a']/pub_d2508_cl_err:.2f}x below GM bound)")
    print(f"    chi2/dof = {fit_d2508_cl['chi2']:.2f}/{fit_d2508_cl['dof']} (p = {fit_d2508_cl['pval']:.4f}), "
          f"residuals = {np.round(fit_d2508_cl['res'], 2)} K")
    assert pub_d2508_cl_err < fit_d2508_cl["se_a"] / 1.75

    slope_ratio = fit_m29_cl["b"] / fit_d2508_cl["b"]
    print(f"  Empirical classical FSS slope ratio M29/D2508 = {slope_ratio:.3f} "
          f"(M29 shift at N=360: {-fit_m29_cl['b']*xm[0]:.1f} K vs D2508: {-fit_d2508_cl['b']*xd[0]:.1f} K)")

    # 1b. Quantum extrapolations & EXACT covariance-aware error propagation
    print("\n1b. Quantum extrapolations (2-pt M29, 1-pt D2508 with exact covariance):")
    print(f"  M29 Quantum (2 pts: N=360, 576; 0 dof): T_c = {fit_m29_q['a']:.2f} +/- {fit_m29_q['se_a']:.2f} K "
          f"(Fig5: {pub_m29_q_T0:.2f} +/- {pub_m29_q_err:.2f} K -> {fit_m29_q['se_a']/pub_m29_q_err:.2f}x larger true SE)")
    assert abs(fit_m29_q["se_a"] / pub_m29_q_err - 3.555) < 0.02

    # M29 quantum with constrained classical slope (both unscaled and chi2-scaled classical slope SE)
    b_m29_cl = fit_m29_cl["b"]
    wq1, wq2 = 1.0 / smq[0]**2, 1.0 / smq[1]**2
    Tm29_q_fix = (wq1 * (ymq[0] - b_m29_cl * xmq[0]) + wq2 * (ymq[1] - b_m29_cl * xmq[1])) / (wq1 + wq2)
    xbar_q = (wq1 * xmq[0] + wq2 * xmq[1]) / (wq1 + wq2)
    se_m29_q_fix_unsc = float(np.sqrt(1.0 / (wq1 + wq2) + (fit_m29_cl["se_b"] * xbar_q)**2))
    se_m29_q_fix_sc = float(np.sqrt(1.0 / (wq1 + wq2) + (fit_m29_cl["se_b_scaled"] * xbar_q)**2))
    print(f"  M29 Quantum (fixed classical slope):    T_c = {Tm29_q_fix:.2f} +/- {se_m29_q_fix_unsc:.2f} K (unsc) / "
          f"+/- {se_m29_q_fix_sc:.2f} K (chi2-sc)")

    # D2508 quantum 1-point rigid shift: T_rigid = a_hat(yd) - yd[0] + ydq[0]
    # Exact linear weights on yd are c_mod = c_a - e_0; because c_a[0] < 0,
    # Cov(a_hat, -yd[0]) = -c_a[0] * sd[0]^2 > 0!
    dT_d2508_360 = float(ydq[0] - yd[0])
    sdT_d2508_360 = float(np.hypot(sdq[0], sd[0]))
    Td2508_q_rigid = fit_d2508_cl["a"] + dT_d2508_360
    c_mod_d = fit_d2508_cl["c_a"].copy()
    c_mod_d[0] -= 1.0
    var_d_cl_unsc = float(np.sum((c_mod_d * sd)**2))
    var_d_cl_sc = var_d_cl_unsc * (fit_d2508_cl["chi2"] / fit_d2508_cl["dof"])
    se_d2508_q_rigid_unsc = float(np.sqrt(var_d_cl_unsc + sdq[0]**2))
    se_d2508_q_rigid_sc = float(np.sqrt(var_d_cl_sc + sdq[0]**2))
    # Verify exact covariance identity against naive (independent) sum
    naive_var_unsc = fit_d2508_cl["se_a"]**2 + sd[0]**2 + sdq[0]**2
    cov_term_d = -2.0 * fit_d2508_cl["c_a"][0] * (sd[0]**2)
    assert abs(se_d2508_q_rigid_unsc**2 - (naive_var_unsc + cov_term_d)) < 1e-10

    Td2508_q_clslope = float(ydq[0] - fit_d2508_cl["b"] * xdq[0])
    se_d2508_q_clslope_unsc = float(np.hypot(sdq[0], fit_d2508_cl["se_b"] * xdq[0]))
    se_d2508_q_clslope_sc = float(np.hypot(sdq[0], fit_d2508_cl["se_b_scaled"] * xdq[0]))
    assert abs((Td2508_q_clslope - Td2508_q_rigid) - fit_d2508_cl["res"][0]) < 1e-10
    assert abs(Td2508_q_rigid - 2470.47) < 0.02

    print(f"  D2508 Quantum (1 pt: N=360 ONLY): T_Q(360) = {ydq[0]:.2f} +/- {sdq[0]:.2f} K, "
          f"dT_Q(360) = {dT_d2508_360:+.2f} +/- {sdT_d2508_360:.2f} K")
    print(f"    Rigid shift T_cl(inf)+dT(360) = {Td2508_q_rigid:.2f} K [Tab3: 2470 +/- 9 K]")
    print(f"    Exact cov-aware SE (c0={fit_d2508_cl['c_a'][0]:.4f}, Cov={-fit_d2508_cl['c_a'][0]*sd[0]**2:+.2f} K^2): "
          f"+/- {se_d2508_q_rigid_unsc:.2f} K (unsc) / +/- {se_d2508_q_rigid_sc:.2f} K (chi2-sc)")
    print(f"    Classical-slope from N=360    = {Td2508_q_clslope:.2f} +/- {se_d2508_q_clslope_unsc:.2f} K (unsc) / "
          f"+/- {se_d2508_q_clslope_sc:.2f} K (chi2-sc) [diff = +res_360 = {fit_d2508_cl['res'][0]:+.2f} K]")

    # 1c. Exact Classical-vs-Quantum Split Audit (Addressing Reviewer Request #1)
    print("\n1c. Classical-vs-Quantum Split Audit (N=360 vs N->infinity protocols):")
    dT_m29_360 = float(ymq[0] - ym[0])
    sdT_m29_360 = float(np.hypot(smq[0], sm[0]))
    dT_m29_576 = float(ymq[1] - ym[1])
    sdT_m29_576 = float(np.hypot(smq[1], sm[1]))
    split_cl_360 = float(yd[0] - ym[0])
    s_split_cl_360 = float(np.hypot(sd[0], sm[0]))
    split_q_360 = float(ydq[0] - ymq[0])
    s_split_q_360 = float(np.hypot(sdq[0], smq[0]))
    widen_360 = split_q_360 - split_cl_360
    s_widen_360 = float(np.hypot(s_split_q_360, s_split_cl_360))
    z_widen_360 = widen_360 / s_widen_360

    # Symmetric 1-pt rigid shift applied to BOTH models
    Tm29_q_rigid = fit_m29_cl["a"] + dT_m29_360
    c_mod_m = fit_m29_cl["c_a"].copy()
    c_mod_m[0] -= 1.0
    se_m29_q_rigid_unsc = float(np.sqrt(np.sum((c_mod_m * sm)**2) + smq[0]**2))
    se_m29_q_rigid_sc = float(np.sqrt(np.sum((c_mod_m * sm)**2) * (fit_m29_cl["chi2"] / fit_m29_cl["dof"]) + smq[0]**2))
    split_cl_inf = fit_d2508_cl["a"] - fit_m29_cl["a"]
    split_q_pub = Td2508_q_rigid - fit_m29_q["a"]
    split_q_sym_rigid = Td2508_q_rigid - Tm29_q_rigid
    split_q_sym_clsl = Td2508_q_clslope - Tm29_q_fix
    Tm29_q_clsl_360 = float(ymq[0] - fit_m29_cl["b"] * xmq[0])
    split_q_sym_clsl360 = Td2508_q_clslope - Tm29_q_clsl_360

    widen_pub = split_q_pub - split_cl_inf
    # Exact algebraic cancellation in published widening:
    # widen_pub = [a_D_cl + dT_D(360) - a_M_q2pt] - [a_D_cl - a_M_cl] = dT_D(360) - (a_M_q2pt - a_M_cl)
    assert abs(widen_pub - (dT_d2508_360 - (fit_m29_q["a"] - fit_m29_cl["a"]))) < 1e-10
    se_widen_pub_unsc = float(np.sqrt(sdT_d2508_360**2 + fit_m29_q["se_a"]**2 + fit_m29_cl["se_a"]**2))
    se_widen_pub_sc = float(np.sqrt(sdT_d2508_360**2 + fit_m29_q["se_a"]**2 + fit_m29_cl["se_a_scaled"]**2))
    widen_sym_rigid = split_q_sym_rigid - split_cl_inf
    widen_sym_clsl = split_q_sym_clsl - split_cl_inf
    widen_sym_clsl360 = split_q_sym_clsl360 - split_cl_inf
    assert abs(widen_sym_rigid - widen_360) < 1e-10

    print(f"  Direct N=360 shifts (zero extrapolation):")
    print(f"    M29   dT_Q(360) = {dT_m29_360:+.2f} +/- {sdT_m29_360:.2f} K ({dT_m29_360/sdT_m29_360:+.2f} sig); "
          f"dT_Q(576) = {dT_m29_576:+.2f} +/- {sdT_m29_576:.2f} K (diff = {dT_m29_576-dT_m29_360:+.2f} +/- {np.hypot(sdT_m29_576, sdT_m29_360):.2f} K)")
    print(f"    D2508 dT_Q(360) = {dT_d2508_360:+.2f} +/- {sdT_d2508_360:.2f} K ({dT_d2508_360/sdT_d2508_360:+.2f} sig)")
    print(f"    D2508 - M29 at N=360: Classical = {split_cl_360:.2f} +/- {s_split_cl_360:.2f} K | "
          f"Quantum = {split_q_360:.2f} +/- {s_split_q_360:.2f} K")
    print(f"    Quantum widening ALREADY at N=360: {widen_360:+.2f} +/- {s_widen_360:.2f} K ({z_widen_360:+.2f} sigma)")
    print(f"  N -> infinity splits (D2508 - M29) across extrapolation protocols:")
    print(f"    Classical WLS (4-pt M29, 3-pt D2508):          {split_cl_inf:.2f} K")
    print(f"    Published (2-pt M29, 1-pt rigid D2508):        {split_q_pub:.2f} K (widening = {widen_pub:+.2f} +/- {se_widen_pub_sc:.2f} K; unmeasured D2508 Q slope)")
    # Print exact statistical SEs and with-theta SEs for all N->inf protocols
    p_lo_c, p_hi_c = 1.49 / 0.629, 1.59 / 0.629
    th_m_tmp = 0.5 * abs(wls_line((Ns_m**(1/3))**(-p_lo_c), ym, sm)["a"] - wls_line((Ns_m**(1/3))**(-p_hi_c), ym, sm)["a"])
    th_d_tmp = 0.5 * abs(wls_line((Ns_d**(1/3))**(-p_lo_c), yd, sd)["a"] - wls_line((Ns_d**(1/3))**(-p_hi_c), yd, sd)["a"])
    se_m29_q_rigid_tot = float(np.hypot(se_m29_q_rigid_sc, th_m_tmp))
    se_d2508_q_rigid_tot = float(np.hypot(se_d2508_q_rigid_sc, th_d_tmp))
    se_m29_q_fix_tot_1c = float(np.hypot(se_m29_q_fix_sc, th_m_tmp))
    se_d2508_q_clslope_tot = float(np.hypot(se_d2508_q_clslope_sc, th_d_tmp))
    print(f"    Symmetric 1-pt rigid shift (BOTH at N=360):    {split_q_sym_rigid:.2f} K (widening = {widen_sym_rigid:+.2f} K; M29 Q = {Tm29_q_rigid:.2f} +/- {se_m29_q_rigid_unsc:.2f}/{se_m29_q_rigid_sc:.2f} K [+{th_m_tmp:.2f} th -> {se_m29_q_rigid_tot:.1f} K], D2508 Q = {Td2508_q_rigid:.2f} +/- {se_d2508_q_rigid_tot:.1f} K)")
    print(f"    Symmetric fixed classical slope (all Q pts):   {split_q_sym_clsl:.2f} K (widening = {widen_sym_clsl:+.2f} K; M29 Q = {Tm29_q_fix:.2f} +/- {se_m29_q_fix_tot_1c:.1f} K, D2508 Q = {Td2508_q_clslope:.2f} +/- {se_d2508_q_clslope_tot:.1f} K)")
    print(f"    Symmetric fixed classical slope (N=360 only):  {split_q_sym_clsl360:.2f} K (widening = {widen_sym_clsl360:+.2f} K)")
    assert abs(split_cl_360 - 550.64) < 0.05
    assert abs(split_q_360 - 610.54) < 0.05
    assert abs(widen_360 - 59.90) < 0.05

    # 1d. Pre-asymptotic N=360 break & exponent sensitivity
    print("\n1d. Pre-asymptotic N=360 break and exponent sensitivity:")
    fit_m29_no360 = wls_line(xm[1:], ym[1:], sm[1:])
    fit_d2508_no360 = wls_line(xd[1:], yd[1:], sd[1:])
    sl_m_360_576 = (ym[1] - ym[0]) / (xm[1] - xm[0])
    sl_m_576_1200 = (ym[2] - ym[1]) / (xm[2] - xm[1])
    sl_m_1200_2592 = (ym[3] - ym[2]) / (xm[3] - xm[2])
    sl_d_360_576 = (yd[1] - yd[0]) / (xd[1] - xd[0])
    sl_d_576_1200 = (yd[2] - yd[1]) / (xd[2] - xd[1])
    print(f"  M29 local slopes (K):   [360->576] {sl_m_360_576:.0f} | [576->1200] {sl_m_576_1200:.0f} | [1200->2592] {sl_m_1200_2592:.0f}")
    print(f"  D2508 local slopes (K): [360->576] {sl_d_360_576:.0f} | [576->1200] {sl_d_576_1200:.0f}")
    print(f"  M29 drop N=360 (576,1200,2592): T_c = {fit_m29_no360['a']:.2f} +/- {fit_m29_no360['se_a']:.2f} K, "
          f"chi2/dof = {fit_m29_no360['chi2']:.3f}/{fit_m29_no360['dof']} (p = {fit_m29_no360['pval']:.3f}), shift = {fit_m29_no360['a']-fit_m29_cl['a']:+.2f} K")
    print(f"  D2508 drop N=360 (576,1200):    T_c = {fit_d2508_no360['a']:.2f} +/- {fit_d2508_no360['se_a']:.2f} K, "
          f"shift = {fit_d2508_no360['a']-fit_d2508_cl['a']:+.2f} K")
    assert fit_m29_no360["chi2"] < 0.05

    p_lo, p_hi = 1.49 / 0.629, 1.59 / 0.629
    p_cb = (1.0 + 0.52266) / 0.629971  # conformal bootstrap 3D Ising: 2.41703
    p_invnu = 1.0 / 0.629971           # 1.58737
    th_err_m = 0.5 * abs(wls_line((Ns_m**(1/3))**(-p_lo), ym, sm)["a"] - wls_line((Ns_m**(1/3))**(-p_hi), ym, sm)["a"])
    th_err_d = 0.5 * abs(wls_line((Ns_d**(1/3))**(-p_lo), yd, sd)["a"] - wls_line((Ns_d**(1/3))**(-p_hi), yd, sd)["a"])
    th_err_mq = 0.5 * abs(wls_line((Ns_mq**(1/3))**(-p_lo), ymq, smq)["a"] - wls_line((Ns_mq**(1/3))**(-p_hi), ymq, smq)["a"])
    fit_m_cb = wls_line((Ns_m**(1/3))**(-p_cb), ym, sm)
    fit_d_cb = wls_line((Ns_d**(1/3))**(-p_cb), yd, sd)
    fit_m_invnu = wls_line((Ns_m**(1/3))**(-p_invnu), ym, sm)
    fit_d_invnu = wls_line((Ns_d**(1/3))**(-p_invnu), yd, sd)

    rho_m_L = 0.5271 - 0.000108 * (ym - 1800.0)
    rho_d_L = 0.5075 - 0.000112 * (yd - 2100.0)
    fit_m_phys = wls_line(((Ns_m / rho_m_L)**(1/3))**(-p_paper), ym, sm)
    fit_d_phys = wls_line(((Ns_d / rho_d_L)**(1/3))**(-p_paper), yd, sd)

    print(f"  theta = 0.54 +/- 0.05 shift:    M29 Cl +/-{th_err_m:.2f} K, D2508 Cl +/-{th_err_d:.2f} K, M29 Q +/-{th_err_mq:.2f} K")
    print(f"  Conformal bootstrap (p=2.417):  M29 {fit_m_cb['a']:.2f} K (chi2={fit_m_cb['chi2']:.2f}), "
          f"D2508 {fit_d_cb['a']:.2f} K (chi2={fit_d_cb['chi2']:.2f})")
    print(f"  Physical L=(N/rho)^(1/3):       M29 {fit_m_phys['a']:.2f} K, D2508 {fit_d_phys['a']:.2f} K")
    print(f"  p = 1/nu = 1.587 (min chi2):    M29 {fit_m_invnu['a']:.2f} K (chi2={fit_m_invnu['chi2']:.2f}), "
          f"D2508 {fit_d_invnu['a']:.2f} K (chi2={fit_d_invnu['chi2']:.2f}), split = {fit_d_invnu['a']-fit_m_invnu['a']:.1f} K")

    # Empirical correction-to-scaling length L_eff = rho^(-1/3) * (|b|/a)^(1/p)
    rho_ref = 0.50
    Leff_m29 = (rho_ref**(-1.0 / 3.0)) * (abs(fit_m29_cl["b"]) / fit_m29_cl["a"])**(1.0 / p_paper)
    Leff_m29_asy = (rho_ref**(-1.0 / 3.0)) * (abs(fit_m29_no360["b"]) / fit_m29_no360["a"])**(1.0 / p_paper)
    Leff_d2508 = (rho_ref**(-1.0 / 3.0)) * (abs(fit_d2508_cl["b"]) / fit_d2508_cl["a"])**(1.0 / p_paper)
    print(f"  Empirical correction-to-scaling length L_eff (rho=0.50): M29 = {Leff_m29:.2f} A (N>=576: {Leff_m29_asy:.2f} A), "
          f"D2508 = {Leff_d2508:.2f} A (ratio = {Leff_m29/Leff_d2508:.2f})")

    # 1e. P_c error propagation from Table 2 slopes & Potential-Inclusive Pooling
    print("\n1e. Corrected intra-model & potential-inclusive (T_c, P_c) estimates (conditional on N=96 QMC):")
    tab2_PT = {
        "M29_Cl": np.array([[1700, 193.5], [1800, 184.3], [2000, 168.4], [2100, 161.1]]),
        "M29_H": np.array([[1600, 174.5], [1700, 167.9], [1800, 161.1], [2000, 149.1]]),
        "D2508_Cl": np.array([[1800, 194.1], [2100, 169.1], [2400, 148.1]]),
        "D2508_H": np.array([[1800, 170.1], [2100, 149.5], [2400, 132.9]]),
    }
    p_fits_1e = {k: np.poly1d(np.polyfit(v[:, 0], v[:, 1], 2)) for k, v in tab2_PT.items()}
    dpdt = {
        k: abs(float(p_fits_1e[k].deriv()(Tc)))
        for k, Tc in [
            ("M29_Cl", fit_m29_cl["a"]),
            ("M29_H", fit_m29_q["a"]),
            ("D2508_Cl", fit_d2508_cl["a"]),
            ("D2508_H", Td2508_q_rigid),
        ]
    }
    Pc_m29_q_fix = 145.0 + float(p_fits_1e["M29_H"](Tm29_q_fix) - p_fits_1e["M29_H"](fit_m29_q["a"]))
    print(f"  Table 2 |dP_t/dT(T_c)| [GPa/K]: M29 Cl={dpdt['M29_Cl']:.4f}, D2508 Cl={dpdt['D2508_Cl']:.4f}, "
          f"M29 Q={dpdt['M29_H']:.4f}, D2508 Q={dpdt['D2508_H']:.4f}")
    assert abs(dpdt["M29_H"] * 20.0 - 1.2) < 0.1
    assert abs(dpdt["D2508_H"] * 9.0 - 0.5) < 0.1
    assert abs(dpdt["D2508_Cl"] * 7.0 - 0.5) < 0.1

    # Total intra-model uncertainties (chi2-scaled cov-aware WLS + theta=0.54+/-0.05 in quadrature)
    s_m29_cl_tot = float(np.hypot(fit_m29_cl["se_a_scaled"], th_err_m))
    s_d2508_cl_tot = float(np.hypot(fit_d2508_cl["se_a_scaled"], th_err_d))
    s_m29_q_tot = float(np.hypot(fit_m29_q["se_a"], th_err_mq))
    s_m29_q_fix_tot = float(np.hypot(se_m29_q_fix_sc, th_err_m))
    s_m29_q_fix_unsc_tot = float(np.hypot(se_m29_q_fix_unsc, th_err_m))
    s_d2508_q_tot = float(np.hypot(se_d2508_q_rigid_sc, th_err_d))

    sP_m29_cl = dpdt["M29_Cl"] * s_m29_cl_tot
    sP_d2508_cl = dpdt["D2508_Cl"] * s_d2508_cl_tot
    sP_m29_q = dpdt["M29_H"] * s_m29_q_tot
    sP_m29_q_fix = dpdt["M29_H"] * s_m29_q_fix_tot
    sP_d2508_q = dpdt["D2508_H"] * s_d2508_q_tot

    print(f"  Corrected M29 Classical:   T_c = {fit_m29_cl['a']:.1f} +/- {s_m29_cl_tot:.1f} K, P_c = 160.0 +/- {sP_m29_cl:.1f} GPa")
    print(f"  Corrected D2508 Classical: T_c = {fit_d2508_cl['a']:.1f} +/- {s_d2508_cl_tot:.1f} K, P_c = 143.0 +/- {sP_d2508_cl:.1f} GPa")
    print(f"  Corrected M29 Quantum:     T_c = {fit_m29_q['a']:.1f} +/- {s_m29_q_tot:.1f} K (2-pt, 0 dof), P_c = 145.0 +/- {sP_m29_q:.1f} GPa")
    print(f"    (M29 Q fixed cl. slope): T_c = {Tm29_q_fix:.1f} +/- {s_m29_q_fix_tot:.1f} K (chi2-sc; +/-{s_m29_q_fix_unsc_tot:.1f} K unsc), "
          f"P_c = {Pc_m29_q_fix:.1f} +/- {sP_m29_q_fix:.1f} GPa")
    print(f"  Corrected D2508 Quantum:   T_c = {Td2508_q_rigid:.1f} +/- {s_d2508_q_tot:.1f} K (1-pt cov-aware; unmeasured Q slope), "
          f"P_c = 127.0 +/- {sP_d2508_q:.1f} GPa")

    dl_Tc_cl = dersimonian_laird_2(fit_m29_cl["a"], s_m29_cl_tot, fit_d2508_cl["a"], s_d2508_cl_tot)
    dl_Pc_cl = dersimonian_laird_2(160.0, sP_m29_cl, 143.0, sP_d2508_cl)
    dl_Tc_q = dersimonian_laird_2(fit_m29_q["a"], s_m29_q_tot, Td2508_q_rigid, s_d2508_q_tot)
    dl_Pc_q = dersimonian_laird_2(145.0, sP_m29_q, 127.0, sP_d2508_q)
    dl_Tc_q_fix = dersimonian_laird_2(Tm29_q_fix, s_m29_q_fix_tot, Td2508_q_rigid, s_d2508_q_tot)
    dl_Pc_q_fix = dersimonian_laird_2(Pc_m29_q_fix, sP_m29_q_fix, 127.0, sP_d2508_q)

    for lbl, r in [
        ("Potential-inclusive Classical T_c (K)      ", dl_Tc_cl),
        ("Potential-inclusive Classical P_c (GPa)    ", dl_Pc_cl),
        ("Potential-inclusive Quantum   T_c (K)      ", dl_Tc_q),
        ("Potential-inclusive Quantum   P_c (GPa)    ", dl_Pc_q),
        ("  [Sensitivity: M29 Q fix-slope] T_c (K)   ", dl_Tc_q_fix),
        ("  [Sensitivity: M29 Q fix-slope] P_c (GPa) ", dl_Pc_q_fix),
    ]:
        print(f"  {lbl}: DL = {r['mu_re']:.1f} +/- {r['se_re']:.1f} (tau={r['tau']:.1f}, pred_SD={r['sd_pred']:.1f}), "
              f"mid+/-half = {r['midpoint']:.1f} +/- {r['half_spread']:.1f}, 1sig-env = [{r['env_lo']:.1f}, {r['env_hi']:.1f}]")


def module_2_thermodynamic_decomposition():
    print("\n" + "=" * 76)
    print("MODULE 2: THERMODYNAMIC COEXISTENCE, CLAUSIUS-CLAPEYRON & AMPLITUDES")
    print("=" * 76)

    # Published Table 2 of arXiv:2611.25178: (T [K], P_t [GPa], rho_t [A^-3], D [A^-3])
    tab2 = {
        "M29_Cl": np.array([
            [1700, 193.5, 0.5391, 0.0232],
            [1800, 184.3, 0.5271, 0.0210],
            [2000, 168.4, 0.5053, 0.0208],
            [2100, 161.1, 0.4947, 0.0183],
        ]),
        "M29_H": np.array([
            [1600, 174.5, 0.5168, 0.0237],
            [1700, 167.9, 0.5080, 0.0242],
            [1800, 161.1, 0.4973, 0.0228],
            [2000, 149.1, 0.4798, 0.0238],
        ]),
        "D2508_Cl": np.array([
            [1800, 194.1, 0.5420, 0.0259],
            [2100, 169.1, 0.5075, 0.0248],
            [2400, 148.1, 0.4749, 0.0183],
        ]),
        "D2508_H": np.array([
            [1800, 170.1, 0.5115, 0.0199],
            [2100, 149.5, 0.4807, 0.0244],
            [2400, 132.9, 0.4537, 0.0210],
        ]),
    }

    p_fits = {k: np.poly1d(np.polyfit(v[:, 0], v[:, 1], 2)) for k, v in tab2.items()}

    # 2a. Transverse coexistence-line shift and Gibbs bulk chemical-potential bias
    print("2a. Transverse shift dP_t(T) = P_t(D2508) - P_t(M29) and bulk bias d(mu_a - mu_m):")
    def get_row_or_interp(arr, T, pfit):
        m = arr[:, 0] == T
        if np.any(m):
            r = arr[m][0]
            return float(r[1]), float(r[2]), float(r[3]), "Table2"
        P_val = float(pfit(T))
        rho_val = float(np.interp(T, arr[:, 0], arr[:, 2]))
        D_val = float(np.interp(T, arr[:, 0], arr[:, 3]))
        return P_val, rho_val, D_val, "interp"

    for label, k1, k2, Ts in [
        ("Classical", "M29_Cl", "D2508_Cl", [1800, 2100]),
        ("Quantum H", "M29_H", "D2508_H", [1800, 2000]),
    ]:
        for T in Ts:
            P1, rho1, D1, s1 = get_row_or_interp(tab2[k1], T, p_fits[k1])
            P2, rho2, D2, s2 = get_row_or_interp(tab2[k2], T, p_fits[k2])
            dPt = P2 - P1
            dv1 = D1 / (rho1**2 - 0.25 * D1**2)
            dv2 = D2 / (rho2**2 - 0.25 * D2**2)
            dv = 0.5 * (dv1 + dv2)
            dmu_meV = (dPt / EV_A3_TO_GPA) * dv * 1000.0
            tag = "direct" if (s1 == "Table2" and s2 == "Table2") else "quad-interp"
            print(f"  {label:9s} T={T} K ({tag:11s}): dP_t = {dPt:+5.2f} GPa, dv = {dv:.4f} A^3/atom => d(mu_a - mu_m) = {dmu_meV:+5.2f} meV/atom")

    # 2b. Clausius-Clapeyron consistency check against SI Table 6 (M29 classical latent heat Q)
    print("\n2b. Clausius-Clapeyron check against SI Table 6 (M29 Classical latent heat Q):")
    si_tab6 = [
        (1700, 0.531, 0.550, 71.0, 48.0),
        (1800, 0.518, 0.538, 80.0, 48.0),
        (2000, 0.497, 0.511, 67.0, 38.0),
        (2100, 0.491, 0.500, 40.0, 23.0),
    ]
    for T, rm, ra, Q_si, TdS2 in si_tab6:
        dpdt_T = float(p_fits["M29_Cl"].deriv()(T))
        dv_si = 1.0 / ra - 1.0 / rm
        Q_cc_si = T * dpdt_T * dv_si / EV_A3_TO_GPA * 1000.0
        r2 = tab2["M29_Cl"][tab2["M29_Cl"][:, 0] == T][0]
        dv_t2 = -r2[3] / (r2[2]**2 - 0.25 * r2[3]**2)
        Q_cc_t2 = T * dpdt_T * dv_t2 / EV_A3_TO_GPA * 1000.0
        print(f"  T={T} K: dP_t/dT = {dpdt_T:.4f} GPa/K | SI Q = {Q_si:4.1f} meV | CC(SI rho_m,a) = {Q_cc_si:4.1f} meV | CC(Tab2 D) = {Q_cc_t2:4.1f} meV")
        assert abs(Q_cc_si - Q_si) / Q_si < 0.25

    # 2c. Exact orthogonal decomposition of Delta P_c into transverse + longitudinal slide
    print("\n2c. Orthogonal decomposition of critical-pressure split Delta P_c:")
    for label, k1, k2, Tc1, Tc2, Pc1, Pc2 in [
        ("Classical", "M29_Cl", "D2508_Cl", 2095.2, 2478.0, 160.0, 143.0),
        ("Quantum H", "M29_H", "D2508_H", 2031.2, 2470.5, 145.0, 127.0),
    ]:
        dP_trans = float(p_fits[k2](Tc1) - p_fits[k1](Tc1))
        dP_long = float(p_fits[k2](Tc2) - p_fits[k2](Tc1))
        dP_sum = dP_trans + dP_long
        dP_tab3 = Pc2 - Pc1
        avg_slope = dP_long / (Tc2 - Tc1)
        print(f"  {label:9s}: dP_trans(at Tc_M29) = {dP_trans:+6.2f} GPa, "
              f"dP_long(along D2508) = {dP_long:+6.2f} GPa (avg dP/dT = {avg_slope:.4f} GPa/K)")
        print(f"             sum = {dP_sum:+6.2f} GPa vs Table 3 Delta P_c = {dP_tab3:+6.2f} GPa")
        assert abs(dP_sum - dP_tab3) < 1.5

    # 2d. Nuclear quantum coexistence free-energy shift Delta F_Q across ALL shared Table 2 temperatures
    # NOTE: Delta F_Q along the coexistence line fixes Delta P_Q(T) (1st derivative), NOT Delta T_c^Q (2nd derivative)!
    print("\n2d. Nuclear quantum coexistence shift Delta F_Q = -Delta P_Q * Delta v (all shared Table 2 T):")
    dfq_1800 = {}
    for model, k_cl, k_q in [("M29", "M29_Cl", "M29_H"), ("D2508", "D2508_Cl", "D2508_H")]:
        acl, aq = tab2[k_cl], tab2[k_q]
        for T in sorted(set(acl[:, 0]).intersection(set(aq[:, 0]))):
            r_cl = acl[acl[:, 0] == T][0]
            r_q = aq[aq[:, 0] == T][0]
            dv_cl = -r_cl[3] / (r_cl[2]**2 - 0.25 * r_cl[3]**2)
            dv_q = -r_q[3] / (r_q[2]**2 - 0.25 * r_q[3]**2)
            dv_avg = 0.5 * (dv_cl + dv_q)
            dP_Q = r_q[1] - r_cl[1]
            dF_Q_meV = -(dP_Q / EV_A3_TO_GPA) * dv_avg * 1000.0
            if T == 1800:
                dfq_1800[model] = dF_Q_meV
            print(f"  {model:5s} T={int(T)} K: dP_Q = {dP_Q:+5.1f} GPa, dv_avg = {dv_avg:+.4f} A^3 => Delta F_Q = {dF_Q_meV:+6.2f} meV/atom")
    rel_diff_dfq = abs(dfq_1800["M29"] - dfq_1800["D2508"]) / abs(dfq_1800["M29"])
    print(f"  Relative difference at 1800 K: {100*rel_diff_dfq:.2f}% (governs coexistence P_t shift, NOT Delta T_c^Q)")
    assert rel_diff_dfq < 0.02

    # 2e. Shared critical amplitudes B = D / (1 - T/T_c)^beta and kappa_t(N) scaling (Fig. 4b & Fig. S8)
    beta_ising = 0.326419
    B_m29_1700 = 0.0232 / (1.0 - 1700.0 / 2095.2)**beta_ising
    B_m29_1800 = 0.0210 / (1.0 - 1800.0 / 2095.2)**beta_ising
    B_d2508_1800 = 0.0259 / (1.0 - 1800.0 / 2478.0)**beta_ising
    B_m29q_1600 = 0.0237 / (1.0 - 1600.0 / 2031.2)**beta_ising

    # Fig. 4(b) verified decoded values from slope_finite_size_scaling_reweighting_DeepMD.pdf
    Ns_k_m = np.array([360, 576, 1200, 2592], float)
    yk_m = np.array([0.058009, 0.051701, 0.046981, 0.043180])
    Ns_k_d = np.array([360, 576, 1200], float)
    yk_d = np.array([0.058355, 0.052682, 0.046847])
    Bm, Am = np.polyfit(Ns_k_m**(-2.0 / 3.0), yk_m, 1)
    Bd, Ad = np.polyfit(Ns_k_d**(-2.0 / 3.0), yk_d, 1)

    # Fig. S8 verified decoded M0(L) values from width_scaling.pdf
    L_w = Ns_k_m**(1.0 / 3.0)
    M0_w = np.array([0.017962, 0.016425, 0.014167, 0.012326])
    sl_M0, _ = np.polyfit(np.log(L_w), np.log(M0_w), 1)
    sl_M0_last2 = np.log(M0_w[3] / M0_w[2]) / np.log(L_w[3] / L_w[2])

    print("\n2e. Shared critical amplitudes (identical EOS shape up to T_c & P_t shifts):")
    print(f"  Coexistence amplitude B = D/(1-T/T_c)^beta: M29 Cl(1700/1800) = {B_m29_1700:.4f}/{B_m29_1800:.4f}, "
          f"D2508 Cl(1800) = {B_d2508_1800:.4f}, M29 Q(1600) = {B_m29q_1600:.4f} A^-3")
    print(f"  Fig. 4(b) kappa_t/kappa_b = A*N^(2/3) + C:")
    print(f"    M29 (2100 K):   A = {Am:.5f}, C = {Bm:.4f}")
    print(f"    D2508 (2500 K): A = {Ad:.5f}, C = {Bd:.4f} (amplitude agreement: {100*abs(Am-Ad)/Am:.2f}%)")
    print(f"  Fig. S8 M_0(L) power law (all 4): slope = {sl_M0:.4f} (N=1200->2592 local: {sl_M0_last2:.4f} vs 3D Ising -0.518)")
    assert abs(Am - Ad) / Am < 0.015


def module_3_dissociation_criticality():
    print("\n" + "=" * 76)
    print("MODULE 3: EXACT 2:1 DISSOCIATION (H2 <-> 2H) CRITICALITY SENSITIVITY SCALE")
    print("=" * 76)

    # Ideal mixing free energy per proton for atomic fraction alpha in (0, 1):
    #   g_id(alpha) / (k_B T) = alpha * ln(2*alpha/(1+alpha)) + ((1-alpha)/2) * ln((1-alpha)/(1+alpha))
    # Exact first derivative:  g_id'(alpha)  / (k_B T) = 0.5 * ln(4*alpha^2 / (1 - alpha^2))
    # Exact second derivative: g_id''(alpha) / (k_B T) = 1 / [alpha * (1 - alpha^2)]
    g_id = lambda a: a * np.log(2.0 * a / (1.0 + a)) + 0.5 * (1.0 - a) * np.log((1.0 - a) / (1.0 + a))
    gp_exact = lambda a: 0.5 * np.log(4.0 * a**2 / (1.0 - a**2))
    h1, h2 = 1e-6, 1e-4
    for a in [0.15, 0.35, 1.0 / np.sqrt(3.0), 0.75, 0.90]:
        d1_num = (g_id(a + h1) - g_id(a - h1)) / (2.0 * h1)
        assert abs(d1_num - gp_exact(a)) < 1e-8
        d2_from_gp = (gp_exact(a + h1) - gp_exact(a - h1)) / (2.0 * h1)
        d2_4th = (-g_id(a + 2*h2) + 16*g_id(a + h2) - 30*g_id(a) + 16*g_id(a - h2) - g_id(a - 2*h2)) / (12.0 * h2**2)
        d2_exact = 1.0 / (a * (1.0 - a**2))
        assert abs(d2_from_gp - d2_exact) < 1e-7
        assert abs(d2_4th - d2_exact) < 1e-6

    ac = 1.0 / np.sqrt(3.0)
    kBTc_over_w = 4.0 / (3.0 * np.sqrt(3.0))    # 0.76980036
    Emix_over_kBTc = (3.0 - np.sqrt(3.0)) / 4.0  # 0.31698730
    assert abs(ac * (1.0 - ac) / kBTc_over_w - Emix_over_kBTc) < 1e-12

    fluct_fac = 0.78  # 3D Ising T_c / T_c^MF (0.752 sc .. 0.816 fcc)
    print(f"Exact identity verified: g_id''(alpha)/(k_B T) = 1 / [alpha*(1 - alpha^2)]")
    print(f"  Critical atomic fraction: alpha_c = 1/sqrt(3) = {ac:.5f} (mole fraction x_H = {2*ac/(1+ac):.5f})")
    print(f"  k_B T_c^MF / w = 4/(3*sqrt(3)) = {kBTc_over_w:.5f};  E_mix(alpha_c) / (k_B T_c^MF) = (3-sqrt(3))/4 = {Emix_over_kBTc:.5f}")
    for lbl, dT in [
        ("Classical split (382.8 K)", 382.81),
        ("Quantum split   (439.3 K)", 439.28),
        ("M29 Q window Tc-Ttp (353.2 K)", 2031.18 - 1678.0),
    ]:
        kBdT = KB_EV_K * dT * 1000.0
        dw_21_mf = kBdT / kBTc_over_w
        dEmix_21_mf = Emix_over_kBTc * kBdT
        dEmix_21_is = dEmix_21_mf / fluct_fac
        dEmix_11_mf = 0.5 * kBdT
        dEmix_11_is = dEmix_11_mf / fluct_fac
        print(f"  {lbl}: k_B dT = {kBdT:.2f} meV")
        print(f"    2:1 dissociation: dw_MF = {dw_21_mf:.2f}, dE_mix(a_c) = {dEmix_21_mf:.2f} (MF) / {dEmix_21_is:.2f} (3D Ising) meV/atom")
        print(f"    1:1 symmetric:    dw_MF = {2*kBdT:.2f}, dE_mix(1/2) = {dEmix_11_mf:.2f} (MF) / {dEmix_11_is:.2f} (3D Ising) meV/atom")
    print("  NOTE: Schematic thermodynamic sensitivity scale only; does NOT attribute the split to r > L_96/2 vs r <= L_96/2.")


def module_4_aliasing_geometry():
    print("\n" + "=" * 76)
    print("MODULE 4: EXACT 3D 1-HOP PERIODIC-BOX ALIASING & 2-HOP SELF-LOOP GEOMETRY")
    print("=" * 76)

    def v_alias_exact(rc, L):
        if rc <= 0.5 * L:
            return 0.0
        assert rc <= np.sqrt(2.0) * 0.5 * L
        h = rc - 0.5 * L
        return 2.0 * np.pi * (h**2) * (2.0 * rc + 0.5 * L)

    def v_alias_grid(rc, L, n=96):
        u = (np.arange(n) + 0.5) / n - 0.5
        X, Y, Z = np.meshgrid(u * L, u * L, u * L, indexing="ij")
        cnt = np.zeros_like(X, dtype=np.int32)
        for ix in (-1, 0, 1):
            for iy in (-1, 0, 1):
                for iz in (-1, 0, 1):
                    cnt += ((X + ix * L)**2 + (Y + iy * L)**2 + (Z + iz * L)**2) <= rc**2
        dV = (L**3) / (n**3)
        return float(np.sum(cnt >= 2) * dV), float(np.sum(np.maximum(cnt - 1, 0)) * dV)

    for rho, tag in [
        (0.4537, "D2508 Q 2400K"),
        (0.4800, "M29 Q T_c    "),
        (0.5053, "M29 Cl 2000K "),
        (0.5420, "D2508 Cl 1800"),
        (0.6000, "SI upper rho "),
    ]:
        L96 = (96.0 / rho)**(1.0 / 3.0)
        Vbox = L96**3
        print(f"  rho = {rho:.4f} A^-3 ({tag}): L_96 = {L96:.3f} A, L_96/2 = {0.5*L96:.3f} A")
        for rc, mname in [(3.5, "M29 (3.5A)"), (3.0, "D2508(3.0A)")]:
            Va_ex = v_alias_exact(rc, L96)
            Va_rel, Va_dup = v_alias_grid(rc, L96, n=96)
            Vsph = (4.0 / 3.0) * np.pi * rc**3
            if Va_ex > 0.5:
                assert abs(Va_ex - Va_dup) / Va_ex < 0.01
                assert abs(Va_rel - Va_dup) / Va_ex < 1e-9  # max multiplicity = 2 => 1-hop dup == 2-hop relay
            print(f"    {mname}: V_alias = {Va_ex:5.2f} A^3 (grid={Va_dup:5.2f}), "
                  f"N_alias = {rho*Va_ex:5.2f} atoms ({100*Va_ex/Vbox:4.1f}% of box, {100*Va_ex/Vsph:5.2f}% of sphere)")

    # 1-hop radial envelope weights (assuming default MACE p=5 and proportional DPA3 r_cs/r_c = 5.3/6.0)
    L96_050 = (96.0 / 0.50)**(1.0 / 3.0)
    r_half = 0.5 * L96_050
    r_m = np.linspace(1e-4, 3.5, 20000)
    x_m = r_m / 3.5
    p_env = 5
    w_mace = 1.0 - 0.5 * (p_env + 1) * (p_env + 2) * x_m**p_env + p_env * (p_env + 2) * x_m**(p_env + 1) - 0.5 * p_env * (p_env + 1) * x_m**(p_env + 2)
    frac_mace = np.trapezoid(r_m[r_m > r_half]**2 * w_mace[r_m > r_half], r_m[r_m > r_half]) / np.trapezoid(r_m**2 * w_mace, r_m)

    r_d = np.linspace(1e-4, 3.0, 20000)
    rcs_d = 3.0 * (5.3 / 6.0)
    w_dpa = np.exp(-np.exp(np.clip(20.0 * (r_d - rcs_d) / rcs_d, -500, 500)))
    frac_dpa = np.trapezoid(r_d[r_d > r_half]**2 * w_dpa[r_d > r_half], r_d[r_d > r_half]) / np.trapezoid(r_d**2 * w_dpa, r_d)
    print(f"  1-hop radial weight in r > L_96/2 (rho=0.50; default/proportional switches): "
          f"MACE(p=5, rc=3.5) = {100*frac_mace:.2f}%, DPA3(rc=3.0, rcs=2.65) = {100*frac_dpa:.4f}%")

    N_min_050 = 0.50 * (7.0**3)
    N_min_054 = 0.542 * (7.0**3)
    N_min_060 = 0.60 * (7.0**3)
    print(f"  Minimum N_train for zero 1-hop aliasing (L > 2*rc = 7.0 A): "
          f"{N_min_050:.1f} (rho=0.50), {N_min_054:.1f} (rho=0.542), {N_min_060:.1f} (rho=0.60)")
    print("  NOTE: Multi-layer DPA3 and MACE BOTH wrap around L_96 in multi-hop message passing;")
    print("        neither potential was evaluated, so aliasing's effect on Delta T_c is an UNTESTED hypothesis.")


def module_5_reference_scales_and_shared_fsc():
    print("\n" + "=" * 76)
    print("MODULE 5: IDEALIZED REFERENCE r > L_96/2 SCALES & SHARED QMC FSC BUDGET")
    print("  (Background physical scales & shared dataset bias — NOT M29-D2508 differences!)")
    print("=" * 76)

    rho_p_A3 = 0.50
    rho_p_au = rho_p_A3 * (A0_ANG**3)
    rho_mol_au = 0.5 * rho_p_au
    L96_A = (96.0 / rho_p_A3)**(1.0 / 3.0)
    L96_au = L96_A / A0_ANG
    rs = (3.0 / (4.0 * np.pi * rho_p_au))**(1.0 / 3.0)
    kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs
    kTF = np.sqrt(4.0 * kF / np.pi)

    # 5a. Idealized molecular H2-H2 London dispersion (Silvera-Goldman parameters from arXiv:2203.03236)
    C6, C8, C9, C10 = 12.14, 215.2, 143.1, 4813.9
    rm_au = 3.44 / A0_ANG
    rc_sg_au = 1.28 * rm_au
    f_sg = lambda r: 1.0 if r >= rc_sg_au else np.exp(-((rc_sg_au / r) - 1.0)**2)

    def v_sg_att(r):
        return -f_sg(r) * (C6 / r**6 + C8 / r**8 + C10 / r**10 - C9 / r**9)

    def dv_sg_att_dr(r):
        poly = C6 / r**6 + C8 / r**8 + C10 / r**10 - C9 / r**9
        dpoly = -(6*C6 / r**7 + 8*C8 / r**9 + 10*C10 / r**11 - 9*C9 / r**10)
        if r >= rc_sg_au:
            return -dpoly
        f = f_sg(r)
        df = f * 2.0 * ((rc_sg_au / r) - 1.0) * (rc_sg_au / r**2)
        return -(df * poly + f * dpoly)

    print(f"5a. Idealized H2-H2 dispersion tail scales at rho = {rho_p_A3} A^-3 (L_96/2 = {0.5*L96_A:.4f} A):")
    u_c6_map, u_sg_map = {}, {}
    for R_A, lbl in [(0.5 * L96_A, "L_96/2"), (3.0, "3.0 A"), (3.5, "3.5 A"), (4.0, "4.0 A")]:
        R_au = R_A / A0_ANG
        u_c6 = -np.pi * rho_mol_au * (C6 / (3.0 * R_au**3)) * HA_EV * 1000.0
        val_sg, _ = quad(lambda r: r**2 * v_sg_att(r), R_au, 200.0, limit=200)
        u_sg = np.pi * rho_mol_au * val_sg * HA_EV * 1000.0
        P_c6_vir = 2.0 * rho_p_A3 * (u_c6 / 1000.0) * EV_A3_TO_GPA
        vir_sg, _ = quad(lambda r: r**3 * dv_sg_att_dr(r), R_au, 200.0, limit=200)
        P_sg_vir = -(2.0 * np.pi / 3.0) * (rho_mol_au**2) * vir_sg * (HA_EV / A0_ANG**3) * EV_A3_TO_GPA
        u_c6_map[lbl] = u_c6
        u_sg_map[lbl] = u_sg
        print(f"  R = {R_A:6.4f} A ({lbl:6s}): u_C6 = {u_c6:6.1f} meV/atom (P_vir={P_c6_vir:6.2f} GPa) "
              f"| u_SG = {u_sg:6.1f} meV/atom (P_vir={P_sg_vir:6.2f} GPa)")
    print(f"  Shell 3.0 -> 3.5 A (total pair-model tail, NOT E_M29 - E_D2508): "
          f"Delta u_C6 = {u_c6_map['3.0 A'] - u_c6_map['3.5 A']:.1f} meV/atom | "
          f"Delta u_SG = {u_sg_map['3.0 A'] - u_sg_map['3.5 A']:.1f} meV/atom")

    # Epstein-zeta lattice sums Z_3(6), Z_3(8) using spherical cutoff R=10.5 (no cube-corner double count)
    rng = np.arange(-11, 12)
    nx, ny, nz = np.meshgrid(rng, rng, rng, indexing="ij")
    r2 = (nx**2 + ny**2 + nz**2).ravel()
    r2 = r2[(r2 > 0) & (r2 <= 10.5**2)]
    Z3_6 = float(np.sum(r2.astype(float)**(-3.0)) + 4.0 * np.pi / (3.0 * 10.5**3))
    Z3_8 = float(np.sum(r2.astype(float)**(-4.0)) + 4.0 * np.pi / (5.0 * 10.5**5))
    assert abs(Z3_6 - 8.401924) < 1e-4 and abs(Z3_8 - 6.945808) < 1e-5
    u_self_disp = -0.25 * (C6 * Z3_6 / L96_au**6 + C8 * Z3_8 / L96_au**8) * HA_EV * 1000.0
    print(f"  N=96 periodic self-image C6+C8 residual (Z3(6)={Z3_6:.4f}, Z3(8)={Z3_8:.4f}): {u_self_disp:.3f} meV/atom")

    # 5b. Idealized metallic atomic H Lindhard/RPA screened Coulomb & Friedel tail
    def F_L(x):
        if abs(x - 1.0) < 1e-12:
            return 0.5
        if x < 1e-6:
            return 1.0 - x**2 / 3.0 - x**4 / 15.0
        return 0.5 + ((1.0 - x**2) / (4.0 * x)) * np.log(abs((1.0 + x) / (1.0 - x)))

    def u_rpa_tail(R_A):
        R = R_A / A0_ANG
        I_Y_tail = (4.0 * np.pi / kTF**2) * (1.0 + kTF * R) * np.exp(-kTF * R)
        def f(q):
            ve = 4.0 * np.pi / (q**2 + kTF**2 * F_L(q / (2.0 * kF)))
            vy = 4.0 * np.pi / (q**2 + kTF**2)
            return (2.0 / np.pi) * (ve - vy) * (np.sin(q * R) / q - R * np.cos(q * R))
        i1, _ = quad(f, 1e-6, 2.0 * kF, limit=200, epsabs=1e-9)
        i2, _ = quad(f, 2.0 * kF, 8.0 * kF, limit=300, epsabs=1e-9)
        i3, _ = quad(f, 8.0 * kF, 30.0 * kF, limit=300, epsabs=1e-9)
        return 0.5 * rho_p_au * (I_Y_tail - (i1 + i2 + i3)) * HA_EV * 1000.0

    def phi_rpa(r_au):
        def f(q):
            ve = 4.0 * np.pi / (q**2 + kTF**2 * F_L(q / (2.0 * kF)))
            vy = 4.0 * np.pi / (q**2 + kTF**2)
            return q * (ve - vy) * np.sin(q * r_au) / (2.0 * np.pi**2 * r_au)
        i1, _ = quad(f, 0.0, 2.0 * kF, limit=200, epsabs=1e-10)
        i2, _ = quad(f, 2.0 * kF, 15.0 * kF, limit=300, epsabs=1e-10)
        i3, _ = quad(f, 15.0 * kF, 60.0 * kF, limit=200, epsabs=1e-10)
        return np.exp(-kTF * r_au) / r_au + i1 + i2 + i3

    T_au = 2000.0 * KB_EV_K / HA_EV
    l_T_A = (kF / (2.0 * np.pi * T_au)) * A0_ANG
    damp_35 = (3.5 / l_T_A) / np.sinh(3.5 / l_T_A)

    print(f"\n5b. Idealized metallic Lindhard/RPA screened Coulomb tail (r_s = {rs:.4f}, k_F = {kF/A0_ANG:.3f} A^-1):")
    print(f"  r_TF = {A0_ANG/kTF:.3f} A, Friedel wavelength pi/k_F = {np.pi*A0_ANG/kF:.3f} A, "
          f"l_T(2000 K) = {l_T_A:.2f} A (thermal damping at 3.5 A = {100*(1-damp_35):.2f}%)")
    u_rpa_map = {}
    for R_A in [0.5 * L96_A, 3.0, 3.5, 4.0, 5.0]:
        val = u_rpa_tail(R_A)
        u_rpa_map[R_A] = val
        print(f"  R = {R_A:6.4f} A: u_RPA(r > R) = {val:+7.2f} meV/atom")
    print(f"  RPA Friedel swing 3.0 -> 3.5 A (total pair-model tail, NOT E_M29 - E_D2508): "
          f"{u_rpa_map[3.5] - u_rpa_map[3.0]:+.2f} meV/atom")

    shells = {}
    for nx in range(-4, 5):
        for ny in range(-4, 5):
            for nz in range(-4, 5):
                n2 = nx*nx + ny*ny + nz*nz
                if 0 < n2 <= 12:
                    shells[n2] = shells.get(n2, 0) + 1
    u_self_rpa = sum(0.5 * mult * phi_rpa(np.sqrt(n2) * L96_au) * HA_EV * 1000.0 for n2, mult in shells.items())
    print(f"  N=96 periodic self-image RPA sum (|n|^2 <= 12): {u_self_rpa:+.3f} meV/atom")

    # 5c. Shared QMC electronic FSC budget at N = 96
    # Source: Holzmann et al. (2016, arXiv:1603.03957) Table IV (T=1200 K liquid H, Slater-Jastrow-backflow, N=54 vs 54-128)
    # and Chiesa et al. (2006, cond-mat/0605004) leading plasmon formulas.
    # NOTE: Shared property of the 96-proton training data used by BOTH potentials (not a direct M29-D2508 difference).
    scale_96 = 54.0 / 96.0
    fsc_atom_96 = 5.270 * scale_96 * HA_EV
    fsc_mol_96 = 4.410 * scale_96 * HA_EV
    res_atom_96 = (5.80 - 5.270) * scale_96 * HA_EV
    res_mol_96 = (5.60 - 4.410) * scale_96 * HA_EV
    res_diff_96 = res_mol_96 - res_atom_96
    res_diff_err = np.hypot(0.10, 0.20) * scale_96 * HA_EV

    dV_chiesa_meV = (np.sqrt(3.0) / (4.0 * 96.0 * rs**1.5)) * HA_EV * 1000.0
    dE_chiesa_meV = 2.0 * dV_chiesa_meV
    dP_chiesa_V = 0.5 * rho_p_A3 * (dV_chiesa_meV / 1000.0) * EV_A3_TO_GPA
    dP_chiesa_E = 0.5 * rho_p_A3 * (dE_chiesa_meV / 1000.0) * EV_A3_TO_GPA

    print("\n5c. SHARED QMC electronic FSC budget at N = 96 (Holzmann 2016 Table IV scaled 54/96 & Chiesa 2006):")
    print(f"  Holzmann Table IV (T=1200 K, SJB) scaled 54/96:")
    print(f"    atomic (rs=1.34): FSC = {fsc_atom_96:.1f} meV/atom, residual = {res_atom_96:.1f} +/- {0.1*scale_96*HA_EV:.1f} meV/atom")
    print(f"    molec. (rs=1.44): FSC = {fsc_mol_96:.1f} meV/atom, residual = {res_mol_96:.1f} +/- {0.2*scale_96*HA_EV:.1f} meV/atom")
    print(f"    Shared differential (mol - atom) QMC FSC residual at N=96: {res_diff_96:+.1f} +/- {res_diff_err:.1f} meV/atom")
    print(f"  Chiesa plasmon FSC at N=96, rs={rs:.3f}: dV_LO = {dV_chiesa_meV:.2f} meV/atom (P_FSC = +{dP_chiesa_V:.2f} GPa), "
          f"dE_LO = {dE_chiesa_meV:.2f} meV/atom (P_FSC = +{dP_chiesa_E:.2f} GPa)")
    print("  NOTE: Shared training-set property (shifts common QMC target, not directly M29 vs D2508);")
    print("        any differential coupling via omitted force FSC and lambda=140 vs 20 is an UNTESTED hypothesis.")
    assert abs(res_diff_96 - 10.1) < 0.2


def main():
    t0 = time.time()
    module_1_fss_audit()
    module_2_thermodynamic_decomposition()
    module_3_dissociation_criticality()
    module_4_aliasing_geometry()
    module_5_reference_scales_and_shared_fsc()
    dt = time.time() - t0
    print("\n" + "=" * 76)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {dt:.2f} s.")
    print("=" * 76)


if __name__ == "__main__":
    main()
