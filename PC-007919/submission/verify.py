#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-007919 (PC-7919):
  "Onset of discontinuous shear thickening in suspensions of self-propelled particles"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network).
Verifies:
  Part 1: Exact analytical integrals, kinematic & conservation identities
          (dynamic Coulomb friction erasure, 3D chiral Cosserat stress saturation,
          exact tau_corr factor of 2, exact algebraic Wyart-Cates spinodal identity).
  Part 2: Data-driven derivation of EVERY reported parameter, jamming bracket,
          ERM flow-curve metric, constitutive-model prediction, bootstrap 95% CI,
          and multi-closure sensitivity check directly from the 416 archived raw
          3D HLGD+ERM simulation outputs in ./data/ via analyze_boundaries.py.
  Part 3: Live 3D particulate Hybrid Lubrication / Granular Dynamics WITH Screened
          Electrostatic Repulsion (HLGD+ERM) simulations in pure NumPy (N=80),
          directly demonstrating live:
            - a passive ERM shear-thickening / DST flow curve across f^r,
            - Ensemble A optimal-tau_p dethickening, matched-tau_corr ABP vs RTP
              collapse, and long-tau_p barrier-breaking reverse thickening,
            - Ensemble B persistent-activity elimination of the passive ERM jump,
            - active-torque dynamic Coulomb friction erasure, chiral viscosity
              inversion, and rotational-locking jamming with Cosserat balance.
"""
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import integrate, special

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, 'data')
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import analyze_boundaries as ab


# =============================================================================
# PART 1: EXACT ANALYTICAL INTEGRALS & STOCHASTIC/ALGEBRAIC IDENTITIES
# =============================================================================
def chiral_contact_integrals(lam_z, n_quad=96):
    """Exact 3D Gauss-Legendre spherical average of Coulomb tangential stress for uniform chiral spin."""
    mu_g, w_mu = np.polynomial.legendre.leggauss(n_quad)
    phi_g = np.linspace(0.0, 2.0 * np.pi, 2 * n_quad, endpoint=False)
    dphi = 2.0 * np.pi / (2 * n_quad)
    MU, PHI = np.meshgrid(mu_g, phi_g, indexing='ij')
    W = np.outer(w_mu, np.full_like(phi_g, dphi))
    SIN_TH = np.sqrt(np.maximum(0.0, 1.0 - MU * MU))
    NX = SIN_TH * np.cos(PHI)
    NY = SIN_TH * np.sin(PHI)
    NZ = MU

    c_spin = -1.0 + 2.0 * lam_z
    VX = (-2.0 * NY + 2.0 * NX * NX * NY) + c_spin * (-NY)
    VY = (2.0 * NX * NY * NY) + c_spin * NX
    VZ = 2.0 * NX * NY * NZ
    assert np.max(np.abs(VX * NX + VY * NY + VZ * NZ)) < 1e-13

    VN = np.sqrt(VX * VX + VY * VY + VZ * VZ) + 1e-15
    FTX = -VX / VN
    FTY = -VY / VN
    out = {}
    for name, w_fn in [('iso', np.ones_like(NX)), ('comp', np.maximum(0.0, -NX * NY))]:
        WT = W * w_fn
        norm = np.sum(WT)
        s_xy = float(np.sum(WT * FTX * NY) / norm)
        s_yx = float(np.sum(WT * FTY * NX) / norm)
        out[name] = (0.5 * (s_xy + s_yx), 0.5 * (s_xy - s_yx))
    return out


def verify_part1():
    print("=" * 78)
    print("PART 1: EXACT ANALYTICAL INTEGRALS & KINEMATIC/ALGEBRAIC IDENTITIES")
    print("=" * 78)

    # 1a. Dynamic Coulomb friction erasure elliptic integral
    max_err = 0.0
    for lam in [0.0, 0.25, 0.5, 0.9, 1.5, 2.0, 5.0, 10.0, 50.0]:
        num, _ = integrate.quad(
            lambda th: (1.0 + lam * math.cos(th)) / math.sqrt(1.0 + 2.0 * lam * math.cos(th) + lam * lam),
            0.0, 2.0 * math.pi, epsabs=1e-13, epsrel=1e-13
        )
        num /= (2.0 * math.pi)
        ana = ab.mu_eff_iso_exact(lam)
        max_err = max(max_err, abs(num - ana))
    err_asymp10 = abs(ab.mu_eff_iso_exact(10.0) - 0.05) / 0.05
    print(f"[1a] Elliptic integral mu_eff(Lambda)/mu_p vs quadrature: max_err = {max_err:.2e}")
    print(f"     mu_eff(1)/mu_p = {ab.mu_eff_iso_exact(1.0):.6f} (2/pi = {2/math.pi:.6f}); "
          f"mu_eff(10)/mu_p = {ab.mu_eff_iso_exact(10.0):.6f} vs 1/(2*10)=0.05 (rel diff {100*err_asymp10:.3f}%)")
    assert max_err < 1e-12
    assert err_asymp10 < 0.002

    # 1b. Chiral spinner 3D contact stress integrals
    ref0 = chiral_contact_integrals(0.0)
    r_m50 = chiral_contact_integrals(-50.0)
    r_p50 = chiral_contact_integrals(+50.0)
    sym_diff = abs(r_m50['comp'][0] - r_p50['comp'][0])
    anti_iso_err = abs(abs(r_p50['iso'][1]) - math.pi / 8.0)
    anti_comp_err = abs(abs(r_p50['comp'][1]) - 9.0 * math.pi / 64.0)
    print(f"[1b] Chiral 3D contact stress at |lam_z|=50:")
    print(f"     sym(+-50)/sym(0) = {r_p50['comp'][0]/ref0['comp'][0]:.5f} (|sym(-50)-sym(+50)| = {sym_diff:.2e})")
    print(f"     anti_iso = +-{abs(r_p50['iso'][1]):.6f} vs exact pi/8 = {math.pi/8:.6f} (err {anti_iso_err:.2e})")
    print(f"     anti_comp = +-{abs(r_p50['comp'][1]):.6f} vs exact 9*pi/64 = {9*math.pi/64:.6f} (err {anti_comp_err:.2e})")
    assert sym_diff < 1e-12
    assert anti_iso_err < 2e-5
    assert anti_comp_err < 2e-5

    # 1c. Exact correlation-time factor-of-2 check: Fixed-interval RTP vs Poisson RTP / ABP
    rng = np.random.default_rng(12345)
    M = 120000
    tau_p = 1.0
    lags = np.arange(0, 200) * 0.05
    u0 = rng.uniform(0.0, tau_p, size=M)
    c_fixed = np.array([np.mean((u0 + t) < tau_p) for t in lags])
    w0 = rng.exponential(tau_p, size=M)
    c_poiss = np.array([np.mean(w0 > t) for t in lags])
    tau_corr_fixed = float(np.trapezoid(c_fixed, lags))
    tau_corr_poiss = float(np.trapezoid(c_poiss, lags))
    ratio = tau_corr_poiss / tau_corr_fixed
    print(f"[1c] Orientation autocorrelation integral time (tau_p = 1.0):")
    print(f"     Fixed-interval RTP: tau_corr = {tau_corr_fixed:.4f} (exact 0.5000)")
    print(f"     Poisson RTP / ABP:  tau_corr = {tau_corr_poiss:.4f} (exact 1.0000)")
    print(f"     Ratio tau_corr(Poisson/ABP) / tau_corr(Fixed-RTP) = {ratio:.4f} (exact 2.0000)")
    assert abs(tau_corr_fixed - 0.5) < 0.01
    assert abs(tau_corr_poiss - 1.0) < 0.02
    assert abs(ratio - 2.0) < 0.04

    # 1d. Exact algebraic Wyart-Cates spinodal identity check
    phi0, phi_mu, s0, beta, lam = 0.6466, 0.5753, 0.1053, 0.885, 2.0
    dphi = phi0 - phi_mu
    s_test = 0.25
    x = (s0 / s_test) ** beta
    ex = math.exp(-x)
    u = beta * x * ex
    phi_J = phi0 - dphi * ex
    phi_sp = (phi_J * phi_J) / (phi_J + lam * dphi * u)
    eps = 1e-6
    def ln_eta(s):
        fj = phi0 - dphi * math.exp(-((s0 / s) ** beta))
        return math.log((1.0 - phi_sp / fj) ** (-lam))
    slope_num = (ln_eta(s_test * (1.0 + eps)) - ln_eta(s_test * (1.0 - eps))) / math.log((1.0 + eps) / (1.0 - eps))
    print(f"[1d] Exact algebraic Wyart-Cates spinodal identity at s*={s_test}:")
    print(f"     phi_sp = {phi_sp:.6f}, numerical d(ln eta)/d(ln s*) = {slope_num:.10f} (exact 1.0)")
    assert abs(slope_num - 1.0) < 1e-8


# =============================================================================
# PART 2: DATA-DRIVEN BOUNDARY DERIVATION FROM ALL 416 ARCHIVED RAW SIMULATIONS
# =============================================================================
def verify_part2():
    print("\n" + "=" * 78)
    print("PART 2: DATA-DRIVEN BOUNDARY DERIVATION FROM 416 ARCHIVED 3D HLGD+ERM RUNS")
    print("=" * 78)
    summary = ab.analyze_all(DATA_DIR, verbose=True)

    # Assertions verifying complete raw archive & derived scientific claims
    assert summary['total_runs'] == 416, f"Expected 416 raw runs, got {summary['total_runs']}"
    assert summary['counts'] == {'C1': 79, 'C2': 126, 'C3': 99, 'C4': 112}

    # Passive finite-size reconciliation (Request #3)
    p350 = summary['passive'][350]
    p1000 = summary['passive'][1000]
    assert abs(p1000['phiJ_flow_fit'] - p350['phiJ_flow_fit']) < 0.005, "Finite-size shift too large"
    assert p1000['emp_curves']['erm_pass_N1000_p0.571']['max_dln_s_dln_gd'] > 15.0, "N=1000 passive DST jump missing"
    assert p350['emp_curves']['erm_pass_N350_p0.566']['max_dln_s_dln_gd'] > 12.0, "N=350 passive DST jump missing"
    assert p1000['erm_fit']['phi_DST'] < 0.571 < p1000['erm_fit']['phiJ'], "N=1000 test phi=0.571 must lie inside passive DST"
    assert p350['erm_fit']['phi_DST'] < 0.566 < p350['erm_fit']['phiJ'], "N=350 test phi=0.566 must lie inside passive DST"

    # Ensemble A persistence reversal & constitutive-model survival (Requests #1 & #2)
    c2 = summary['campaign2']
    assert c2['rtp_fit']['map_rmse_ln'] < 0.50
    assert c2['rtp_fit']['jam_mae_phi'] < 0.008
    assert c2['jam_brackets_rtp']['jam_rtp_sa1500_tp1e-3']['phi_J_est'] > p350['erm_fit']['phiJ'] + 0.025
    assert c2['jam_brackets_rtp']['jam_rtp_sa400_tp1.0']['phi_J_est'] < p350['erm_fit']['phiJ'] - 0.004
    assert c2['ermA_emp']['ermA_sa400_tp1e-3_p0.566']['thick_ratio'] < 2.5
    assert c2['ermA_emp']['ermA_sa400_tp1e-3_p0.585']['thick_ratio'] > 500.0
    assert c2['ermA_emp']['ermA_sa400_tp1.0_p0.545']['s_onset_nfc1'] < 0.01
    for row in c2['ensA_constitutive_table']:
        assert row['phi_DST_opt'] < row['phi_J_opt'] < p350['phi0']
        assert row['phi_DST_lng'] < row['phi_J_lng'] < p350['phi0']

    # Reorientation collapse, discrete 8-corner artifact, & active torques
    c3 = summary['campaign3']
    r54 = c3['reor_summary']['reor_p0.54_tc0.1']
    mean_cont_54 = np.mean([r54[k]['eta_r'] for k in ('abp', 'aoup', 'poiss', 'rtps2')])
    assert r54['rtp8']['eta_r'] > 1.35 * mean_cont_54, "Discrete 8-corner excess not confirmed"
    assert c3['jam_brackets_torq']['jam_torq5_ta3000']['phi_J_est'] > 0.620
    for row in c3['torq_constitutive_table']:
        assert row['phi_DST'] < row['phi_J'] < p350['phi0']

    # Ensemble B quiescent collapse & direct N=1000 DST elimination (Requests #2 & #3)
    c4 = summary['campaign4']
    assert c4['n_quiesc'] >= 25
    assert c4['quiesc_fit']['r2'] > 0.97
    c_n1000_tp20 = c4['curves']['ensB_N1000_p0.571_Af12_Tp20.0']
    c_n1000_tp01 = c4['curves']['ensB_N1000_p0.571_Af3_Tp0.1']
    c_n1000_sj = c4['curves']['ensB_N1000_p0.580_Af12_Tp1.0']
    c_n350_tp20 = c4['curves']['ensB_N350_p0.566_Af12_Tp20.0']
    assert c_n1000_tp01['thick_ratio'] > 80.0 and c_n1000_tp01['max_dln_s_dln_gd'] > 4.0
    assert c_n1000_tp20['max_dln_eta_dln_s'] < 0.1, "N=1000 Ensemble B DST elimination failed"
    assert c_n350_tp20['max_dln_eta_dln_s'] < 0.6, "N=350 Ensemble B DST elimination failed"
    assert c_n1000_sj['thick_ratio'] > 50.0, "N=1000 SJ survival failed"
    print("\n[Part 2 Checks] ALL 416-run archive, finite-size, constitutive-fit & boundary assertions PASSED.")
    return summary


# =============================================================================
# PART 3: LIVE PURE-NUMPY 3D PARTICULATE HLGD + ERM SIMULATOR (WITH REPULSION!)
# =============================================================================
def init_bidisperse(N, phi, seed=42, a_small=1.0, ratio=1.4):
    rng = np.random.default_rng(seed)
    n1 = N // 2
    rad = np.empty(N, dtype=np.float64)
    rad[:n1] = a_small
    rad[n1:] = a_small * ratio
    ptype = np.zeros(N, dtype=np.int32)
    ptype[n1:] = 1
    perm = rng.permutation(N)
    rad = rad[perm]
    ptype = ptype[perm]
    vol_p = float(np.sum((4.0 / 3.0) * math.pi * rad ** 3))
    L = (vol_p / phi) ** (1.0 / 3.0)

    m = int(math.ceil(N ** (1.0 / 3.0)))
    grid = np.linspace(0.5 * L / m, L * (1.0 - 0.5 / m), m)
    gx, gy, gz = np.meshgrid(grid, grid, grid, indexing='ij')
    pts = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])[:N]
    pos = (pts + rng.uniform(-0.15 * L / m, 0.15 * L / m, size=(N, 3))) % L

    tri_i, tri_j = np.triu_indices(N, k=1)
    asum_p = rad[tri_i] + rad[tri_j]
    for _ in range(450):
        d = pos[tri_j] - pos[tri_i]
        d -= L * np.round(d / L)
        r2 = np.sum(d * d, axis=1)
        mask = r2 < asum_p * asum_p
        if not np.any(mask):
            break
        ii = tri_i[mask]; jj = tri_j[mask]
        dm = d[mask]
        rm = np.sqrt(np.maximum(r2[mask], 1e-18))
        ov = asum_p[mask] - rm
        if float(ov.max()) < 1e-3:
            break
        step = (0.35 * ov / rm)[:, None] * dm
        for c in range(3):
            pos[:, c] += np.bincount(jj, weights=step[:, c], minlength=N) - np.bincount(ii, weights=step[:, c], minlength=N)
        pos %= L
    return pos, rad, ptype, L


def build_lub_lut(a_s, a_l, eta_f):
    rads = (a_s, a_l)
    XA_inv = np.zeros(4); XA_log = np.zeros(4)
    YA_log = np.zeros(4); YB1_log = np.zeros(4); YB2_log = np.zeros(4)
    YC1_log = np.zeros(4); YC12_log = np.zeros(4); YC2_log = np.zeros(4)
    for t1 in range(2):
        for t2 in range(2):
            a1 = rads[t1]; a2 = rads[t2]
            b = a2 / a1; opb = 1.0 + b
            cA = 6.0 * math.pi * eta_f * a1
            cB = 4.0 * math.pi * eta_f * a1 * a1
            cC = 8.0 * math.pi * eta_f * a1 ** 3
            idx = t1 * 2 + t2
            XA_inv[idx] = cA * 2.0 * (b * b) / (opb ** 3)
            XA_log[idx] = cA * (b * (1.0 + 7.0 * b + b * b)) / (5.0 * opb ** 3)
            YA_log[idx] = cA * (4.0 * b * (2.0 + b + 2.0 * b * b)) / (15.0 * opb ** 3)
            YB1_log[idx] = -cB * (b * (4.0 + b)) / (5.0 * opb * opb)
            YB2_log[idx] = -cB * (b * b * (4.0 * b + 1.0)) / (5.0 * opb * opb)
            YC1_log[idx] = cC * (2.0 * b) / (5.0 * opb)
            YC12_log[idx] = cC * (b * b) / (10.0 * opb)
            YC2_log[idx] = cC * (2.0 * b ** 4) / (5.0 * opb)
    return XA_inv, XA_log, YA_log, YB1_log, YB2_log, YC1_log, YC12_log, YC2_log


def run_numpy_dem(args):
    """Pure-NumPy 3D HLGD + Screened Electrostatic Repulsion (ERM) + Cundall-Strack friction."""
    name, kw = args
    t0 = time.time()
    phi = kw.get('phi', 0.54)
    N = kw.get('N', 80)
    mu_p = kw.get('mu_p', 1.0)
    act_mode = kw.get('act_mode', 0)
    amp_star = kw.get('amp_star', 0.0)
    tau_p_gdot = kw.get('tau_p_gdot', 1e-3)
    ensemble = kw.get('ensemble', 'A')
    A_f = kw.get('A_f', 0.0)
    T_p = kw.get('T_p', 0.0)
    gdot_star = kw.get('gdot_star', 0.0)
    f_r = kw.get('f_r', 0.0)
    r_star = kw.get('r_star', 0.02)
    gdot = kw.get('gdot', 0.015)
    eta_f = kw.get('eta_f', 0.18)
    rho = kw.get('rho', 1.0)
    k_n = kw.get('k_n', 3000.0)
    strain_total = kw.get('strain_total', 2.0)
    strain_equil = kw.get('strain_equil', 0.6)
    seed = kw.get('seed', 42)

    c6 = 6.0 * math.pi * eta_f
    if ensemble == 'B':
        f_r = c6 * gdot / gdot_star
        if f_r > 3.0:
            f_r = 3.0
            gdot = gdot_star * f_r / c6
        act_amp = A_f * f_r if act_mode != 0 else 0.0
        tau_p = (T_p * c6 / f_r) if (act_mode != 0 and T_p > 0.0) else 1e9
    else:
        if act_mode in (1, 3):
            act_amp = amp_star * (c6 * gdot)
        elif act_mode in (5, 7):
            act_amp = amp_star * (8.0 * math.pi * eta_f * gdot)
        else:
            act_amp = 0.0
        tau_p = tau_p_gdot / gdot if tau_p_gdot > 0.0 else 1e9
        gdot_star = (c6 * gdot / f_r) if f_r > 0.0 else float('inf')

    pos, rad, ptype, L = init_bidisperse(N, phi, seed=seed)
    V = L ** 3; inv_L = 1.0 / L
    inv_V_etadot = 1.0 / (V * eta_f * gdot)
    eta_einstein = 1.0 + 2.5 * phi

    XA_inv, XA_log, YA_log, YB1_log, YB2_log, YC1_log, YC12_log, YC2_log = build_lub_lut(1.0, 1.4, eta_f)
    k_t = k_n; h_min_fac = 2e-3; h_max_fac = 0.05
    h_rep_cut = 9.5 * r_star if f_r > 0.0 else 0.0
    h_int_max = max(h_max_fac * 1.4, h_rep_cut)
    skin = 0.16; h_skin = h_int_max + skin

    m = (4.0 / 3.0) * math.pi * rho * rad ** 3
    I_mom = 0.4 * m * rad ** 2
    inv_m = 1.0 / m; inv_I = 1.0 / I_mom
    d1 = 6.0 * math.pi * eta_f * rad
    d3 = 8.0 * math.pi * eta_f * rad ** 3
    om_inf_z = -0.5 * gdot

    m_s = (4.0 / 3.0) * math.pi * rho
    dt = min(0.08 * math.sqrt(m_s / k_n), 0.35 * m_s / (c6 * 0.25 / h_min_fac))
    if act_mode in (1, 3, 5) and abs(act_amp) > 0.0:
        dt = min(dt, max(1.2e-3, 0.25 * tau_p))
    if act_mode in (1, 3) and abs(act_amp) > 0.0:
        dt = min(dt, 0.015 / max(abs(act_amp) / c6, 1e-12))
    if f_r > 0.0:
        dt = min(dt, 0.012 / max(f_r / c6, 1e-12))
    half_dt = 0.5 * dt

    n_steps = int(math.ceil((strain_total / gdot) / dt))
    sample_start = int(math.floor((strain_equil / gdot) / dt))
    sample_every = max(1, int(round((0.02 / gdot) / dt)))

    rng = np.random.default_rng(seed + 17)
    vel = np.zeros((N, 3)); omg = np.zeros((N, 3)); omg[:, 2] = om_inf_z
    acc = np.zeros((N, 3)); ang_acc = np.zeros((N, 3))
    F_act = np.zeros((N, 3)); T_act = np.zeros((N, 3))

    inv_s3 = 1.0 / math.sqrt(3.0)
    act_dir = np.zeros((N, 3)); act_timer = np.zeros(N)
    if act_mode in (1, 5) and abs(act_amp) > 0.0:
        act_dir = rng.choice([-inv_s3, inv_s3], size=(N, 3))
        act_timer = rng.uniform(0.0, tau_p, size=N)
    elif act_mode == 3 and abs(act_amp) > 0.0:
        z = rng.uniform(-1.0, 1.0, size=N); ph = rng.uniform(0.0, 2.0 * math.pi, size=N)
        rxy = np.sqrt(np.maximum(0.0, 1.0 - z * z))
        act_dir = np.column_stack([rxy * np.cos(ph), rxy * np.sin(ph), z])
    elif act_mode == 7 and abs(act_amp) > 0.0:
        act_dir[:, 2] = 1.0

    def update_FT():
        if act_mode in (1, 3):
            F_act[:] = act_amp * (act_dir - act_dir.mean(axis=0))
        elif act_mode == 5:
            T_act[:] = act_amp * (act_dir - act_dir.mean(axis=0))
        elif act_mode == 7:
            T_act[:, 2] = act_amp * act_dir[:, 2]
    update_FT()

    tri_i, tri_j = np.triu_indices(N, k=1)
    rc_skin2 = (rad[tri_i] + rad[tri_j] + h_skin) ** 2
    t_hist = np.zeros((N * N, 3), dtype=np.float64)
    c_was_active = np.zeros(N * N, dtype=np.bool_)
    bc = np.bincount

    x_sh = 0.0
    def build_nb(pos_c, xsh_c):
        dy = pos_c[tri_j, 1] - pos_c[tri_i, 1]
        ky = np.floor(dy * inv_L + 0.5); dy -= L * ky
        dx = pos_c[tri_j, 0] - pos_c[tri_i, 0] - ky * xsh_c
        dx -= L * np.floor(dx * inv_L + 0.5)
        dz = pos_c[tri_j, 2] - pos_c[tri_i, 2]
        dz -= L * np.floor(dz * inv_L + 0.5)
        m_nb = (dx * dx + dy * dy + dz * dz) < rc_skin2
        ni = tri_i[m_nb]; nj = tri_j[m_nb]
        return ni, nj, rad[ni], rad[nj], np.minimum(rad[ni], rad[nj]), rad[ni] + rad[nj], ptype[ni] * 2 + ptype[nj], ni * N + nj

    nb_i, nb_j, ai_nb, aj_nb, amin_nb, asum_nb, idx_nb, key_nb = build_nb(pos, x_sh)
    disp_acc = np.zeros((N, 3)); x_sh_build = x_sh
    aff_fac = 2.8 + h_skin; skin_lim = 0.45 * skin
    sqrt_2Dr_dt = math.sqrt(dt / tau_p) if (act_mode == 3 and tau_p > 0.0) else 0.0

    etas = []; etas_sym = []; etas_anti = []; nfcs = []; fsls = []
    max_ov_all = 0.0
    F_tot = np.empty((N, 3)); T_tot = np.empty((N, 3))
    inv_rstar = 1.0 / r_star if r_star > 0.0 else 0.0

    for step in range(n_steps):
        vh = vel + half_dt * acc
        wh = omg + half_dt * ang_acc
        x_sh_new = (x_sh + gdot * L * dt) % L
        pos[:, 0] += (vh[:, 0] + gdot * pos[:, 1]) * dt
        pos[:, 1] += vh[:, 1] * dt
        pos[:, 2] += vh[:, 2] * dt
        ky_p = np.floor(pos[:, 1] * inv_L)
        pos[:, 1] -= ky_p * L
        pos[:, 0] = (pos[:, 0] - ky_p * x_sh_new) % L
        pos[:, 2] %= L
        x_sh = x_sh_new

        disp_acc += vh * dt
        max_d = math.sqrt(float((disp_acc * disp_acc).sum(axis=1).max()))
        dg = abs(x_sh - x_sh_build) * inv_L
        if dg > 0.5:
            dg = 1.0 - dg
        if max_d + dg * aff_fac > skin_lim:
            nb_i, nb_j, ai_nb, aj_nb, amin_nb, asum_nb, idx_nb, key_nb = build_nb(pos, x_sh)
            disp_acc.fill(0.0); x_sh_build = x_sh

        if act_mode in (1, 5) and abs(act_amp) > 0.0:
            act_timer -= dt
            flip = act_timer <= 0.0
            if flip.any():
                act_dir[flip] = rng.choice([-inv_s3, inv_s3], size=(int(flip.sum()), 3))
                act_timer[flip] += tau_p
                update_FT()
        elif act_mode == 3 and abs(act_amp) > 0.0:
            eta_g = rng.normal(0.0, sqrt_2Dr_dt, size=(N, 3))
            act_dir += np.cross(eta_g, act_dir)
            act_dir /= np.sqrt((act_dir * act_dir).sum(axis=1, keepdims=True))
            update_FT()

        dy = pos[nb_j, 1] - pos[nb_i, 1]
        ky = np.floor(dy * inv_L + 0.5); dy -= L * ky
        dx = pos[nb_j, 0] - pos[nb_i, 0] - ky * x_sh
        dx -= L * np.floor(dx * inv_L + 0.5)
        dz = pos[nb_j, 2] - pos[nb_i, 2]
        dz -= L * np.floor(dz * inv_L + 0.5)
        r = np.sqrt(dx * dx + dy * dy + dz * dz)
        h = r - asum_nb

        F_tot.fill(0.0); T_tot.fill(0.0)
        do_samp = (step >= sample_start) and ((step - sample_start) % sample_every == 0)
        s_xy_c = 0.0; s_yx_c = 0.0; s_xy_l = 0.0; s_xy_r = 0.0

        # Pairwise lubrication
        ml = h < h_max_fac * amin_nb
        if ml.any():
            ii = nb_i[ml]; jj = nb_j[ml]; inv_rm = 1.0 / r[ml]
            nx = dx[ml] * inv_rm; ny = dy[ml] * inv_rm; nz = dz[ml] * inv_rm
            heff = np.maximum(h[ml], h_min_fac * amin_nb[ml])
            inv_xi = 0.5 * asum_nb[ml] / heff
            ln_ix = np.maximum(0.0, np.log(inv_xi))
            id_m = idx_nb[ml]
            XA = XA_inv[id_m] * inv_xi + XA_log[id_m] * ln_ix
            YA = YA_log[id_m] * ln_ix
            YB1 = YB1_log[id_m] * ln_ix; YB2 = YB2_log[id_m] * ln_ix
            YC1 = YC1_log[id_m] * ln_ix; YC12 = YC12_log[id_m] * ln_ix; YC2 = YC2_log[id_m] * ln_ix

            dux = (vh[jj, 0] - vh[ii, 0]) + gdot * dy[ml]
            duy = vh[jj, 1] - vh[ii, 1]
            duz = vh[jj, 2] - vh[ii, 2]
            dun = dux * nx + duy * ny + duz * nz
            dutx = dux - dun * nx; duty = duy - dun * ny; dutz = duz - dun * nz

            wix, wiy, wiz = wh[ii, 0], wh[ii, 1], wh[ii, 2]
            wjx, wjy, wjz = wh[jj, 0], wh[jj, 1], wh[jj, 2]
            flx = XA * dun * nx + YA * dutx + YB1 * (wiy * nz - wiz * ny) + YB2 * (wjy * nz - wjz * ny)
            fly = XA * dun * ny + YA * duty + YB1 * (wiz * nx - wix * nz) + YB2 * (wjz * nx - wjx * nz)
            flz = XA * dun * nz + YA * dutz + YB1 * (wix * ny - wiy * nx) + YB2 * (wjx * ny - wjy * nx)

            F_tot[:, 0] += bc(ii, flx, N) - bc(jj, flx, N)
            F_tot[:, 1] += bc(ii, fly, N) - bc(jj, fly, N)
            F_tot[:, 2] += bc(ii, flz, N) - bc(jj, flz, N)

            duxn_x = duy * nz - duz * ny; duxn_y = duz * nx - dux * nz; duxn_z = dux * ny - duy * nx
            s1x = YC1 * wix + YC12 * wjx; s1y = YC1 * wiy + YC12 * wjy; s1z = YC1 * wiz + YC12 * wjz
            s1n = s1x * nx + s1y * ny + s1z * nz
            s2x = YC12 * wix + YC2 * wjx; s2y = YC12 * wiy + YC2 * wjy; s2z = YC12 * wiz + YC2 * wjz
            s2n = s2x * nx + s2y * ny + s2z * nz

            T_tot[:, 0] += bc(ii, YB1 * duxn_x - (s1x - s1n * nx), N) + bc(jj, YB2 * duxn_x - (s2x - s2n * nx), N)
            T_tot[:, 1] += bc(ii, YB1 * duxn_y - (s1y - s1n * ny), N) + bc(jj, YB2 * duxn_y - (s2y - s2n * ny), N)
            T_tot[:, 2] += bc(ii, YB1 * duxn_z - (s1z - s1n * nz), N) + bc(jj, YB2 * duxn_z - (s2z - s2n * nz), N)
            if do_samp:
                s_xy_l = float(0.5 * np.dot(flx, dy[ml]) + 0.5 * np.dot(fly, dx[ml]))

        # Screened Electrostatic Repulsion (ERM) + repulsive virial stress
        if f_r > 0.0:
            mr = h < h_rep_cut
            if mr.any():
                ii = nb_i[mr]; jj = nb_j[mr]; inv_rm = 1.0 / r[mr]
                nx = dx[mr] * inv_rm; ny = dy[mr] * inv_rm; nz = dz[mr] * inv_rm
                frep = f_r * np.exp(-np.maximum(0.0, h[mr]) * inv_rstar)
                frx = -frep * nx; fry = -frep * ny; frz = -frep * nz
                F_tot[:, 0] += bc(ii, frx, N) - bc(jj, frx, N)
                F_tot[:, 1] += bc(ii, fry, N) - bc(jj, fry, N)
                F_tot[:, 2] += bc(ii, frz, N) - bc(jj, frz, N)
                if do_samp:
                    s_xy_r = float(np.dot(frx, dy[mr]))

        # Direct frictional contacts
        mc = h < 0.0
        n_c = int(mc.sum()); n_sl = 0
        if n_c > 0:
            ii = nb_i[mc]; jj = nb_j[mc]; inv_rm = 1.0 / r[mc]; km = key_nb[mc]
            nx = dx[mc] * inv_rm; ny = dy[mc] * inv_rm; nz = dz[mc] * inv_rm
            delta = -h[mc]
            mo = float(delta.max())
            if mo > max_ov_all:
                max_ov_all = mo
            fn = k_n * delta
            fx_c = -fn * nx; fy_c = -fn * ny; fz_c = -fn * nz

            if mu_p > 0.0:
                broken = c_was_active.copy(); broken[km] = False
                if broken.any():
                    t_hist[broken] = 0.0; c_was_active[broken] = False
                c_was_active[km] = True

                tx = t_hist[km, 0]; ty = t_hist[km, 1]; tz = t_hist[km, 2]
                tn = tx * nx + ty * ny + tz * nz
                tx = tx - tn * nx; ty = ty - tn * ny; tz = tz - tn * nz

                dux_c = (vh[ii, 0] - vh[jj, 0]) - gdot * dy[mc]
                duy_c = vh[ii, 1] - vh[jj, 1]
                duz_c = vh[ii, 2] - vh[jj, 2]
                wx = ai_nb[mc] * wh[ii, 0] + aj_nb[mc] * wh[jj, 0]
                wy = ai_nb[mc] * wh[ii, 1] + aj_nb[mc] * wh[jj, 1]
                wz = ai_nb[mc] * wh[ii, 2] + aj_nb[mc] * wh[jj, 2]
                vx = dux_c + (wy * nz - wz * ny)
                vy = duy_c + (wz * nx - wx * nz)
                vz = duz_c + (wx * ny - wy * nx)
                vn = vx * nx + vy * ny + vz * nz
                tx += (vx - vn * nx) * dt
                ty += (vy - vn * ny) * dt
                tz += (vz - vn * nz) * dt

                tnorm = np.sqrt(tx * tx + ty * ty + tz * tz)
                ft_trial = k_t * tnorm; ft_max = mu_p * fn
                sl = (ft_trial > ft_max) & (tnorm > 1e-18)
                n_sl = int(sl.sum())
                if n_sl > 0:
                    sc = ft_max[sl] / ft_trial[sl]
                    tx[sl] *= sc; ty[sl] *= sc; tz[sl] *= sc

                t_hist[km, 0] = tx; t_hist[km, 1] = ty; t_hist[km, 2] = tz
                ftx = -k_t * tx; fty = -k_t * ty; ftz = -k_t * tz
                fx_c += ftx; fy_c += fty; fz_c += ftz

                nxft_x = ny * ftz - nz * fty; nxft_y = nz * ftx - nx * ftz; nxft_z = nx * fty - ny * ftx
                T_tot[:, 0] += bc(ii, ai_nb[mc] * nxft_x, N) + bc(jj, aj_nb[mc] * nxft_x, N)
                T_tot[:, 1] += bc(ii, ai_nb[mc] * nxft_y, N) + bc(jj, aj_nb[mc] * nxft_y, N)
                T_tot[:, 2] += bc(ii, ai_nb[mc] * nxft_z, N) + bc(jj, aj_nb[mc] * nxft_z, N)

            F_tot[:, 0] += bc(ii, fx_c, N) - bc(jj, fx_c, N)
            F_tot[:, 1] += bc(ii, fy_c, N) - bc(jj, fy_c, N)
            F_tot[:, 2] += bc(ii, fz_c, N) - bc(jj, fz_c, N)
            if do_samp:
                s_xy_c = float(np.dot(fx_c, dy[mc]))
                s_yx_c = float(np.dot(fy_c, dx[mc]))
        elif mu_p > 0.0 and c_was_active.any():
            t_hist[c_was_active] = 0.0; c_was_active.fill(False)

        acc = (F_tot + F_act - d1[:, None] * vh) * inv_m[:, None]
        acc[:, 0] -= gdot * vh[:, 1]
        w_rel = wh.copy(); w_rel[:, 2] -= om_inf_z
        ang_acc = (T_tot + T_act - d3[:, None] * w_rel) * inv_I[:, None]
        vel = vh + half_dt * acc
        omg = wh + half_dt * ang_acc

        if do_samp:
            exy = eta_einstein + (s_xy_c + s_xy_l + s_xy_r) * inv_V_etadot
            eyx = eta_einstein + (s_yx_c + s_xy_l + s_xy_r) * inv_V_etadot
            etas.append(exy); etas_sym.append(0.5 * (exy + eyx)); etas_anti.append(0.5 * (exy - eyx))
            nfcs.append(2.0 * n_c / N); fsls.append((n_sl / n_c) if n_c > 0 else 0.0)

    eta_m = float(np.mean(etas))
    sigma_star = (eta_m * eta_f * gdot / f_r) if f_r > 0.0 else float('inf')
    return name, {
        'eta_r': eta_m, 'eta_sym': float(np.mean(etas_sym)),
        'eta_anti': float(np.mean(etas_anti)), 'sigma_star': sigma_star,
        'gdot_star': gdot_star, 'n_fc': float(np.mean(nfcs)),
        'f_slide': float(np.mean(fsls)), 'max_ov': max_ov_all,
        'wall_s': round(time.time() - t0, 1),
    }


def verify_part3():
    print("\n" + "=" * 78)
    print("PART 3: LIVE 3D PARTICULATE HLGD+ERM SIMULATIONS (PURE NUMPY WITH REPULSION)")
    print("=" * 78)
    # At gdot=0.015, eta_f=0.18: 6*pi*eta_f*gdot = 0.05089, eta_f*gdot = 0.0027.
    # For phi=0.562 (N=80), passive f_r in [4.0, 1.5, 0.9, 0.45, 0.08] sweeps sigma* across the ERM DST jump!
    cases = [
        # 3a. Live passive ERM flow curve at phi=0.562 (5 points across low-stress plateau -> DST jump -> high-stress branch)
        ('pass_erm_fr4.0',  dict(phi=0.562, mu_p=1.0, act_mode=0, f_r=4.0,  r_star=0.02)),
        ('pass_erm_fr1.8',  dict(phi=0.562, mu_p=1.0, act_mode=0, f_r=1.8,  r_star=0.02)),
        ('pass_erm_fr1.0',  dict(phi=0.562, mu_p=1.0, act_mode=0, f_r=1.0,  r_star=0.02)),
        ('pass_erm_fr0.45', dict(phi=0.562, mu_p=1.0, act_mode=0, f_r=0.45, r_star=0.02)),
        ('pass_erm_fr0.08', dict(phi=0.562, mu_p=1.0, act_mode=0, f_r=0.08, r_star=0.02)),
        # 3b. Live Ensemble A persistence reversal & matched-tau_corr ABP vs RTP WITH ERM repulsion
        ('ensA_opt_fr0.08', dict(phi=0.562, mu_p=1.0, act_mode=1, amp_star=1000.0, tau_p_gdot=1e-3, f_r=0.08, r_star=0.02)),
        ('ensA_lng_fr4.0',  dict(phi=0.562, mu_p=1.0, act_mode=1, amp_star=400.0,  tau_p_gdot=1.0,  f_r=4.0,  r_star=0.02)),
        ('ensA_rtp_tc1e-2', dict(phi=0.540, mu_p=1.0, act_mode=1, amp_star=400.0,  tau_p_gdot=0.02, f_r=0.05, r_star=0.02, strain_total=2.8)),
        ('ensA_abp_tc1e-2', dict(phi=0.540, mu_p=1.0, act_mode=3, amp_star=400.0,  tau_p_gdot=0.01, f_r=0.05, r_star=0.02, strain_total=2.8)),
        # 3c. Live Ensemble B persistent-activity elimination of the passive ERM DST jump (A_f=12, T_p=20)
        ('ensB_tp20_low',   dict(phi=0.562, mu_p=1.0, act_mode=1, ensemble='B', A_f=12.0, T_p=20.0, gdot_star=0.012, r_star=0.02)),
        ('ensB_tp20_high',  dict(phi=0.562, mu_p=1.0, act_mode=1, ensemble='B', A_f=12.0, T_p=20.0, gdot_star=0.40,  r_star=0.02)),
        # 3d. Live active torques & chiral Cosserat mechanics (friction erasure, viscosity inversion, rotational locking)
        ('passive_mu0_p54', dict(phi=0.540, mu_p=0.0, act_mode=0, f_r=0.0)),
        ('torq_iso_ta1000', dict(phi=0.540, mu_p=1.0, act_mode=5, amp_star=1000.0, tau_p_gdot=1e-3, f_r=0.05, r_star=0.02)),
        ('chiral_co_p54',   dict(phi=0.540, mu_p=1.0, act_mode=7, amp_star=-300.0, tau_p_gdot=1.0,  f_r=0.05, r_star=0.02)),
        ('chiral_co_p605',  dict(phi=0.605, mu_p=1.0, act_mode=7, amp_star=-300.0, tau_p_gdot=1.0,  f_r=0.05, r_star=0.02)),
    ]
    n_workers = min(4, max(1, os.cpu_count() or 1))
    t0 = time.time()
    out = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for name, r in ex.map(run_numpy_dem, cases):
            out[name] = r
            ss = f"{r['sigma_star']:7.3f}" if math.isfinite(r['sigma_star']) else "    inf"
            print(f"  {name:16s} ({r['wall_s']:4.1f}s): eta={r['eta_r']:7.1f} "
                  f"(sym={r['eta_sym']:7.1f}, anti={r['eta_anti']:+6.1f}) "
                  f"s*={ss} nfc={r['n_fc']:.3f} fsl={r['f_slide']:.3f}", flush=True)
    print(f"  Live 3D HLGD+ERM suite ({len(cases)} runs) finished in {time.time()-t0:.1f}s ({n_workers} workers).")

    # Quantitative assertions on live ERM particle physics
    erm_keys = ['pass_erm_fr4.0', 'pass_erm_fr1.8', 'pass_erm_fr1.0', 'pass_erm_fr0.45', 'pass_erm_fr0.08']
    erm_pts = [out[k] for k in erm_keys]
    thick_pass = erm_pts[-1]['eta_r'] / min(erm_pts[0]['eta_r'], erm_pts[1]['eta_r'])
    max_mg = max(
        math.log(erm_pts[i]['sigma_star'] / erm_pts[i - 1]['sigma_star']) /
        math.log(erm_pts[i]['gdot_star'] / erm_pts[i - 1]['gdot_star'])
        for i in range(1, len(erm_pts))
    )
    max_ms = max(
        math.log(erm_pts[i]['eta_r'] / erm_pts[i - 1]['eta_r']) /
        math.log(erm_pts[i]['sigma_star'] / erm_pts[i - 1]['sigma_star'])
        for i in range(1, len(erm_pts))
    )
    rel_abp_rtp = abs(out['ensA_abp_tc1e-2']['eta_r'] - out['ensA_rtp_tc1e-2']['eta_r']) / out['ensA_rtp_tc1e-2']['eta_r']
    rel_abp_nfc = abs(out['ensA_abp_tc1e-2']['n_fc'] - out['ensA_rtp_tc1e-2']['n_fc']) / out['ensA_rtp_tc1e-2']['n_fc']
    ensB_ratio = out['ensB_tp20_high']['eta_r'] / out['ensB_tp20_low']['eta_r']
    cosserat_max = (3.0 * 0.605 / 1.872) * 300.0

    print(f"  [Checks] Live passive ERM flow curve:  thickening={thick_pass:.1f}x, max dln(s*)/dln(gd*)={max_mg:.2f}, max dln(eta)/dln(s*)={max_ms:.3f}")
    print(f"  [Checks] Live Ensemble A optimal-tp:   eta={out['ensA_opt_fr0.08']['eta_r']:.1f} vs passive {out['pass_erm_fr0.08']['eta_r']:.1f} ({out['ensA_opt_fr0.08']['eta_r']/out['pass_erm_fr0.08']['eta_r']:.2f}x)")
    print(f"  [Checks] Live Ensemble A long-tp ERM:  low-s* barrier breaking nfc={out['ensA_lng_fr4.0']['n_fc']:.2f} vs passive {out['pass_erm_fr4.0']['n_fc']:.2f}, eta={out['ensA_lng_fr4.0']['eta_r']:.1f} vs {out['pass_erm_fr4.0']['eta_r']:.1f}")
    print(f"  [Checks] Live matched-tau_corr ERM:    ABP vs RTP eta rel diff = {100*rel_abp_rtp:.1f}%, n_fc rel diff = {100*rel_abp_nfc:.1f}%")
    print(f"  [Checks] Live Ensemble B (Af=12,Tp=20): low-gd* nfc={out['ensB_tp20_low']['n_fc']:.2f}, eta={out['ensB_tp20_low']['eta_r']:.1f}->{out['ensB_tp20_high']['eta_r']:.1f} ({ensB_ratio:.2f}x vs passive {thick_pass:.1f}x)")
    print(f"  [Checks] Live torque friction erasure: eta/eta_fl = {out['torq_iso_ta1000']['eta_r']/out['passive_mu0_p54']['eta_r']:.2f}, f_slide = {out['torq_iso_ta1000']['f_slide']:.3f}")
    print(f"  [Checks] Live chiral Cosserat balance: |eta_anti^c| = {abs(out['chiral_co_p605']['eta_anti']):.1f} vs exact bound {cosserat_max:.1f}")

    assert erm_pts[0]['n_fc'] < 0.15, "Passive ERM low-stress lubricated plateau failed"
    assert thick_pass > 15.0 and max_mg > 2.5, "Live passive ERM strong thickening/DST jump failed"
    assert out['ensA_opt_fr0.08']['eta_r'] < 0.25 * out['pass_erm_fr0.08']['eta_r'], "Live Ensemble A dethickening failed"
    assert out['ensA_lng_fr4.0']['n_fc'] > 2.0 and out['ensA_lng_fr4.0']['eta_r'] > 5.0 * out['pass_erm_fr4.0']['eta_r'], "Live long-tp ERM barrier breaking failed"
    assert rel_abp_nfc < 0.10 and rel_abp_rtp < 0.35, f"Matched tau_corr ABP vs RTP mismatch: eta={rel_abp_rtp:.2%}, nfc={rel_abp_nfc:.2%}"
    assert out['ensB_tp20_low']['n_fc'] > 3.0 and ensB_ratio < 3.0, "Live Ensemble B DST elimination failed"
    assert out['torq_iso_ta1000']['f_slide'] > 0.90 and out['torq_iso_ta1000']['eta_r'] < 1.8 * out['passive_mu0_p54']['eta_r']
    assert out['chiral_co_p54']['eta_r'] < 0.0 and out['chiral_co_p54']['eta_anti'] < -20.0
    assert out['chiral_co_p605']['eta_r'] > 500.0 and out['chiral_co_p605']['f_slide'] < 0.35
    assert abs(out['chiral_co_p605']['eta_anti']) <= cosserat_max * 1.05


if __name__ == '__main__':
    t_start = time.time()
    verify_part1()
    verify_part2()
    verify_part3()
    print("\n" + "=" * 78)
    print(f"ALL PC-007919 VERIFICATION CHECKS PASSED (total wall time: {time.time()-t_start:.1f}s)")
    print("=" * 78)
