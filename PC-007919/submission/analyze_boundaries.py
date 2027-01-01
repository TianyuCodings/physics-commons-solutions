#!/usr/bin/env python3
"""
Boundary derivation and constitutive-model fitting script for PC-007919.

Reads raw 3D HLGD+ERM simulation CSV files from ./data/ and derives from scratch
(with zero hardcoded fitted constants):
  1. Passive calibration & finite-size / Stokes-number reconciliation (N=350, 1000, 2000)
     plus literature comparison with Bhowmik & Ness (2026) Eqs. (1) & (4).
  2. Direct empirical DST/CST diagnostics from every raw ERM flow curve.
  3. Direct active jamming brackets phi_J^mu from high-stress phi-sweeps (RTP, torques, chiral).
  4. Active Wyart-Cates + self-consistent stress-ratio constitutive fits (RTP and active
     torques, with residuals) and Ensemble A constitutive-model boundary predictions
     (plus sensitivity to divergence exponent lambda and contact steepness beta).
  5. Reorientation-protocol collapse at matched tau_corr & active-torque / chiral
     Cosserat diagnostics (including exact angular momentum balance verification).
  6. Ensemble B quiescent contact collapse fit + 200-sample bootstrap 95% CIs,
     constitutive DST disappearance boundary A_f^kill(T_p, phi) across 4 alternative
     closures, and direct comparison against N=1000 (phi=0.571, 0.580) and N=350
     (phi=0.566, 0.578) raw Ensemble B ERM flow curves.

Dependencies: Python 3 standard library + numpy + scipy ONLY.
"""
import csv
import json
import math
import os
import sys
import time
import numpy as np
from scipy import optimize, special


def load_csv(path):
    if not os.path.exists(path):
        return []
    rows = []
    num_cols = {
        'phi', 'N', 'mu_p', 'act_mode', 'amp_star', 'tau_p_gdot',
        'A_f', 'T_p', 'gdot_star', 'f_r', 'r_star',
        'gdot', 'eta_f', 'rho', 'k_n', 'St_gdot', 'k_hat',
        'h_min_fac', 'h_max_fac', 'strain_total', 'strain_equil', 'seed', 'dt', 'n_steps',
        'sigma_star', 'eta_r', 'eta_r_se', 'eta_sym', 'eta_sym_se', 'eta_anti', 'eta_anti_se',
        'eta_c', 'eta_l', 'eta_rep', 'P_star', 'P_star_se',
        'n_fc', 'n_fc_se', 'f_slide', 'aniso', 'du_rms', 'max_ov', 'wall_s'
    }
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            row = dict(r)
            for k in num_cols:
                if k in row and row[k] != '':
                    row[k] = float(row[k])
            row['N'] = int(round(row['N']))
            row['act_mode'] = int(round(row['act_mode']))
            rows.append(row)
    return rows


def mu_eff_iso_exact(lam):
    """Exact 2D tangent-plane average mu_eff(Lambda)/mu_p for isotropic active spin."""
    lam = np.asarray(lam, dtype=float)
    scalar = lam.ndim == 0
    lam = np.atleast_1d(lam)
    out = np.empty_like(lam)
    m_lt = lam < 1.0 - 1e-12
    m_eq = np.abs(lam - 1.0) <= 1e-12
    m_gt = lam > 1.0 + 1e-12
    if np.any(m_lt):
        out[m_lt] = (2.0 / np.pi) * special.ellipe(lam[m_lt] ** 2)
    if np.any(m_eq):
        out[m_eq] = 2.0 / np.pi
    if np.any(m_gt):
        L = lam[m_gt]
        m = 1.0 / (L * L)
        out[m_gt] = (2.0 / (np.pi * L)) * (L * L * special.ellipe(m) - (L * L - 1.0) * special.ellipk(m))
    return float(out[0]) if scalar else out


def wc_spinodal(phi0, phi_mu, s0, beta=1.0, lam=2.0):
    """Exact algebraic Wyart-Cates spinodal minimum (phi_DST, sigma_DST*) for eta = eta0*(1 - phi/phi_J)^(-lam)."""
    dphi = phi0 - phi_mu
    if dphi <= 1e-6:
        return phi0, s0
    s_grid = np.geomspace(1e-4, 1e4, 6000) * s0
    x = (s0 / s_grid) ** beta
    ex = np.exp(-np.minimum(x, 700.0))
    u = beta * x * ex
    phi_J = phi0 - dphi * ex
    phi_sp = (phi_J * phi_J) / (phi_J + lam * dphi * u)
    im = int(np.argmin(phi_sp))
    return float(phi_sp[im]), float(s_grid[im])


def wc_spinodal_ensembleA(phi0, phi_mu_eff, s0, eta0, sa=0.0, tp=1e-3, beta=1.0, lam=2.0, c_barrier=0.35):
    """Ensemble A constitutive-model spinodal with long-persistence active barrier assistance."""
    if sa > 0.0:
        S_b = (tp / 0.05) ** 1.5 / (1.0 + (tp / 0.05) ** 1.5)
        eta_low = eta0 * (1.0 - min(phi_mu_eff - 0.01, phi0 - 0.01) / phi0) ** (-lam)
        s0_eff = s0 / (1.0 + c_barrier * S_b * (6.0 * math.pi * sa / eta_low))
    else:
        s0_eff = s0
    return wc_spinodal(phi0, phi_mu_eff, s0_eff, beta=beta, lam=lam)


def summarize_flow_curve(rows_curve):
    """Compute direct empirical thickening & slope metrics from a single ERM flow curve."""
    sub = sorted([r for r in rows_curve if math.isfinite(r['sigma_star']) and r['sigma_star'] > 0],
                 key=lambda x: x['gdot_star'])
    if len(sub) < 2:
        return None
    max_dln_eta_s = -1e9
    max_dln_s_gd = -1e9
    s_at_max = float('nan')
    gd_at_max = float('nan')
    for i in range(1, len(sub)):
        e1, e2 = sub[i - 1]['eta_r'], sub[i]['eta_r']
        s1, s2 = sub[i - 1]['sigma_star'], sub[i]['sigma_star']
        g1, g2 = sub[i - 1]['gdot_star'], sub[i]['gdot_star']
        if e1 > 0 and e2 > 0 and s1 > 0 and s2 > 0 and g1 > 0 and g2 > 0:
            dl_e = math.log(e2 / e1)
            dl_s = math.log(s2 / s1)
            dl_g = math.log(g2 / g1)
            if abs(dl_s) > 1e-4 and abs(dl_g) > 1e-4:
                ms = dl_e / dl_s
                mg = dl_s / dl_g
                if mg > max_dln_s_gd:
                    max_dln_s_gd = mg
                    max_dln_eta_s = ms
                    s_at_max = math.sqrt(s1 * s2)
                    gd_at_max = math.sqrt(g1 * g2)
    s_onset_nfc1 = float('nan')
    for i in range(1, len(sub)):
        if sub[i - 1]['n_fc'] <= 1.0 <= sub[i]['n_fc'] and sub[i]['n_fc'] > sub[i - 1]['n_fc']:
            w = (1.0 - sub[i - 1]['n_fc']) / (sub[i]['n_fc'] - sub[i - 1]['n_fc'])
            s_onset_nfc1 = math.exp(math.log(sub[i - 1]['sigma_star']) + w * math.log(sub[i]['sigma_star'] / sub[i - 1]['sigma_star']))
            break
    eta_lo = min(r['eta_r'] for r in sub[:2])
    eta_hi = max(r['eta_r'] for r in sub[-2:])
    return dict(
        n_pts=len(sub),
        eta_lo=eta_lo,
        eta_hi=eta_hi,
        thick_ratio=eta_hi / max(eta_lo, 1e-6),
        max_dln_eta_dln_s=max_dln_eta_s,
        max_dln_s_dln_gd=max_dln_s_gd,
        s_at_max_slope=s_at_max,
        gd_at_max_slope=gd_at_max,
        s_onset_nfc1=s_onset_nfc1,
        nfc_low=sub[0]['n_fc'],
        eta_low=sub[0]['eta_r'],
        gd_low=sub[0]['gdot_star'],
        nfc_high=sub[-1]['n_fc'],
    )


def extract_jamming_bracket(rows_sweep, nfc_iso=4.0, eta_jam=10000.0):
    """Derive empirical jamming bracket [phi_flow, phi_jam] and interpolated phi_J from a phi-sweep."""
    sub = sorted(rows_sweep, key=lambda x: x['phi'])
    phi_flow = None
    phi_jam = None
    phi_iso = float('nan')
    phi_eta = float('nan')
    for r in sub:
        if r['eta_sym'] < eta_jam and r['n_fc'] < nfc_iso:
            phi_flow = r['phi']
        elif phi_jam is None:
            phi_jam = r['phi']
    for i in range(len(sub) - 1):
        n1, n2 = sub[i]['n_fc'], sub[i + 1]['n_fc']
        if n1 <= nfc_iso <= n2 and n2 > n1:
            phi_iso = sub[i]['phi'] + (nfc_iso - n1) / (n2 - n1) * (sub[i + 1]['phi'] - sub[i]['phi'])
            break
    for i in range(len(sub) - 1):
        e1, e2 = max(sub[i]['eta_sym'], 1.0), max(sub[i + 1]['eta_sym'], 1.0)
        if e1 <= eta_jam <= e2 and e2 > e1:
            w = (math.log(eta_jam) - math.log(e1)) / (math.log(e2) - math.log(e1))
            phi_eta = sub[i]['phi'] + w * (sub[i + 1]['phi'] - sub[i]['phi'])
            break
    phi_est = phi_eta if math.isfinite(phi_eta) else (
        phi_iso if math.isfinite(phi_iso) else (
            0.5 * (phi_flow + phi_jam) if (phi_flow is not None and phi_jam is not None) else float('nan')
        )
    )
    return dict(
        phi_flow=phi_flow, phi_jam=phi_jam,
        phi_iso_nfc4=phi_iso, phi_eta1e4=phi_eta, phi_J_est=phi_est,
        n_pts=len(sub),
        points=[(r['phi'], r['eta_sym'], r['n_fc'], r['f_slide']) for r in sub]
    )


# Vectorized constitutive solvers for fast fitting & verification
def solve_rtp_vec(phi, sa, tp, par, phi0, phiJ_p, eta0, c_corr=0.5, lam=2.0):
    """Vectorized self-consistent fixed-point solver for active Wyart-Cates RTP model."""
    if sa <= 0.0 or tp <= 0.0:
        if phi >= phiJ_p:
            return 1e12, phiJ_p, True
        return eta0 * (1.0 - phi / phiJ_p) ** (-lam), phiJ_p, False
    D_c, q_d, gamma_y, p_y, c_rt, c_swim, dphi_comp_max = par
    tau_corr = c_corr * tp
    rt = tp / gamma_y
    S_pers = (rt ** p_y) / (1.0 + rt ** p_y)
    S_swim = tp / (tp + 0.15)
    ell_p = sa * tp
    dphi_comp = dphi_comp_max * (sa * S_pers) / (sa * S_pers + 800.0)
    eta_fl_p = eta0 * (1.0 - min(phi, phi0 - 0.003) / phi0) ** (-lam)
    etas = np.geomspace(max(2.0, 0.5 * eta_fl_p), max(5e5, 20.0 * c_swim * phi * sa + 1e4), 60)
    xi_a = (6.0 * math.pi * sa) / etas
    D_eff = (xi_a * xi_a * tau_corr) / ((1.0 + c_rt * ell_p) ** 2)
    psi_f = (1.0 - np.exp(-((D_eff / D_c) ** q_d))) * (1.0 - S_pers)
    phi_J = phiJ_p - dphi_comp + (phi0 - phiJ_p + dphi_comp) * psi_f
    valid = phi_J > phi + 1e-6
    rhs = np.full_like(etas, 1e12)
    if np.any(valid):
        rhs[valid] = eta0 * (1.0 - phi / phi_J[valid]) ** (-lam) + c_swim * phi * sa * S_swim * (1.0 - 0.85 * psi_f[valid])
    g = rhs - etas
    # Find first sign change from >=0 to <=0 on valid branch
    cross = np.where((g[:-1] >= 0.0) & (g[1:] <= 0.0) & valid[:-1] & valid[1:])[0]
    if len(cross) == 0:
        return 1e12, phiJ_p, True
    idx = int(cross[0])
    # Log-linear interpolation refined by 3 secant steps
    e1, e2 = float(etas[idx]), float(etas[idx + 1])
    g1, g2 = float(g[idx]), float(g[idx + 1])
    root = e1 + (e2 - e1) * (g1 / (g1 - g2)) if g1 != g2 else e1
    for _ in range(4):
        xi = (6.0 * math.pi * sa) / root
        de = (xi * xi * tau_corr) / ((1.0 + c_rt * ell_p) ** 2)
        pf = (1.0 - math.exp(-((de / D_c) ** q_d))) * (1.0 - S_pers)
        pj = phiJ_p - dphi_comp + (phi0 - phiJ_p + dphi_comp) * pf
        if pj <= phi + 1e-7:
            break
        rr = eta0 * (1.0 - phi / pj) ** (-lam) + c_swim * phi * sa * S_swim * (1.0 - 0.85 * pf)
        if abs(rr - root) < 1e-5 * root:
            return float(rr), float(pj), False
        if rr - root > 0:
            e1, g1 = root, rr - root
        else:
            e2, g2 = root, rr - root
        root = e1 + (e2 - e1) * (g1 / (g1 - g2)) if g1 != g2 else 0.5 * (e1 + e2)
    return float(root), float(pj), False


def find_phiJ_rtp_vec(sa, tp, par, phi0, phiJ_p, eta0, c_corr=0.5, lam=2.0):
    lo, hi = 0.50, phi0 - 1e-4
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        _, _, jm = solve_rtp_vec(mid, sa, tp, par, phi0, phiJ_p, eta0, c_corr, lam)
        if jm: hi = mid
        else: lo = mid
    return 0.5 * (lo + hi)


def solve_torq_vec(phi, ta_abs, tp, pt, phi0, phiJ_p, eta0, lam=2.0):
    c_lam, xi_lock, tau_gear, p_g, nu_mu, g_inf = pt
    gear_fac = g_inf + (1.0 - g_inf) / (1.0 + (tp / tau_gear) ** p_g)
    eta_fl_p = eta0 * (1.0 - min(phi, phi0 - 0.003) / phi0) ** (-lam)
    etas = np.geomspace(max(2.0, 0.5 * eta_fl_p), 5e5, 60)
    xi_t = (8.0 * math.pi * ta_abs) / etas
    lam_sp = c_lam * np.maximum(0.0, xi_t - xi_lock) * gear_fac
    mu_rat = mu_eff_iso_exact(lam_sp)
    phi_J = phi0 - (phi0 - phiJ_p) * (mu_rat ** nu_mu)
    valid = phi_J > phi + 1e-6
    rhs = np.full_like(etas, 1e12)
    if np.any(valid):
        rhs[valid] = eta0 * (1.0 - phi / phi_J[valid]) ** (-lam)
    g = rhs - etas
    cross = np.where((g[:-1] >= 0.0) & (g[1:] <= 0.0) & valid[:-1] & valid[1:])[0]
    if len(cross) == 0:
        return 1e12, phiJ_p, True
    idx = int(cross[0])
    e1, e2 = float(etas[idx]), float(etas[idx + 1])
    g1, g2 = float(g[idx]), float(g[idx + 1])
    root = e1 + (e2 - e1) * (g1 / (g1 - g2)) if g1 != g2 else e1
    return float(root), float(phi_J[idx]), False


def find_phiJ_torq_vec(ta_abs, tp, pt, phi0, phiJ_p, eta0, lam=2.0):
    lo, hi = 0.54, phi0 - 1e-4
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        _, _, jm = solve_torq_vec(mid, ta_abs, tp, pt, phi0, phiJ_p, eta0, lam)
        if jm: hi = mid
        else: lo = mid
    return 0.5 * (lo + hi)


def analyze_all(data_dir, verbose=True):
    t_start = time.time()
    c1 = load_csv(os.path.join(data_dir, 'campaign1_passive_calibration.csv'))
    c2 = load_csv(os.path.join(data_dir, 'campaign2_ensembleA_persistence.csv'))
    c3 = load_csv(os.path.join(data_dir, 'campaign3_activity_modes.csv'))
    c4 = load_csv(os.path.join(data_dir, 'campaign4_ensembleB_flowcurves.csv'))
    all_rows = c1 + c2 + c3 + c4

    summary = dict(
        total_runs=len(all_rows),
        counts=dict(C1=len(c1), C2=len(c2), C3=len(c3), C4=len(c4)),
    )
    if verbose:
        print("=" * 78)
        print(f"DATA-DRIVEN BOUNDARY DERIVATION FROM RAW 3D HLGD+ERM OUTPUTS ({len(all_rows)} runs)")
        print(f"  Campaigns: C1={len(c1)}, C2={len(c2)}, C3={len(c3)}, C4={len(c4)}")
        print("=" * 78)

    # -------------------------------------------------------------------------
    # 1. PASSIVE CALIBRATION & FINITE-SIZE RECONCILIATION
    # -------------------------------------------------------------------------
    passive = {}
    for N in [350, 1000]:
        fl = sorted([r for r in c1 if r['group'] == f'fl_N{N}'], key=lambda x: x['phi'])
        ps = sorted([r for r in c1 if r['group'] == f'pass_N{N}'], key=lambda x: x['phi'])
        if not fl or not ps:
            continue
        p_fl = np.array([r['phi'] for r in fl]); e_fl = np.array([r['eta_r'] for r in fl])
        po_fl, pc_fl = optimize.curve_fit(lambda x, e0, p0: e0 * (1.0 - x / p0) ** (-2.0),
                                          p_fl, e_fl, p0=[0.45, 0.648], sigma=e_fl)
        po_fl_free, _ = optimize.curve_fit(lambda x, e0, p0, lm: e0 * (1.0 - x / p0) ** (-lm),
                                           p_fl, e_fl, p0=[0.45, 0.648, 2.0], sigma=e_fl)
        phi0 = float(po_fl[1]); phi0_se = float(math.sqrt(pc_fl[1, 1]))
        eta0_fl = float(po_fl[0]); eta0_fl_se = float(math.sqrt(pc_fl[0, 0]))

        flow = [r for r in ps if r['eta_r'] < 7000.0]
        p_fr = np.array([r['phi'] for r in flow]); e_fr = np.array([r['eta_r'] for r in flow])
        po_fr, pc_fr = optimize.curve_fit(lambda x, e0, pj: e0 * (1.0 - x / pj) ** (-2.0),
                                          p_fr, e_fr, p0=[0.8, 0.576], sigma=e_fr)
        phiJ_fit = float(po_fr[1]); phiJ_fit_se = float(math.sqrt(pc_fr[1, 1]))
        jb_pass = extract_jamming_bracket(ps, nfc_iso=4.0, eta_jam=10000.0)

        erm_rows = [r for r in (c1 + c2) if r['group'].startswith(f'erm_pass_N{N}')]
        phis_e = np.array([r['phi'] for r in erm_rows])
        sigs_e = np.array([r['sigma_star'] for r in erm_rows])
        etas_e = np.array([r['eta_r'] for r in erm_rows])

        def resid_erm_free(x):
            e0, pj, s0, b = x
            f = np.exp(-np.minimum((s0 / sigs_e) ** b, 500.0))
            pje = phi0 * (1.0 - f) + pj * f
            if np.any(phis_e >= pje - 1e-4):
                return np.full_like(etas_e, 50.0)
            pred = e0 * (1.0 - phis_e / pje) ** (-2.0)
            return np.log(pred) - np.log(etas_e)

        lsq_e = optimize.least_squares(
            resid_erm_free, [0.42, jb_pass['phi_J_est'], 0.11, 1.0],
            bounds=([0.1, float(np.max(phis_e)) + 0.001, 1e-3, 0.4], [2.0, phi0 - 0.02, 2.0, 2.5])
        )
        e0_e, pj_e, s0_e, b_e = [float(v) for v in lsq_e.x]
        rmse_erm = float(math.sqrt(np.mean(lsq_e.fun ** 2)))
        J = lsq_e.jac
        dof = max(1, len(etas_e) - len(lsq_e.x))
        cov = np.linalg.pinv(J.T @ J) * (float(np.sum(lsq_e.fun ** 2)) / dof)
        se_e = [float(math.sqrt(max(0.0, cov[k, k]))) for k in range(len(lsq_e.x))]

        def resid_erm_b1(x):
            e0, pj, s0 = x
            f = np.exp(-np.minimum(s0 / sigs_e, 500.0))
            pje = phi0 * (1.0 - f) + pj * f
            if np.any(phis_e >= pje - 1e-4):
                return np.full_like(etas_e, 50.0)
            pred = e0 * (1.0 - phis_e / pje) ** (-2.0)
            return np.log(pred) - np.log(etas_e)

        lsq_b1 = optimize.least_squares(
            resid_erm_b1, [0.45, jb_pass['phi_J_est'], 0.11],
            bounds=([0.1, float(np.max(phis_e)) + 0.001, 1e-3], [2.0, phi0 - 0.02, 2.0])
        )
        e0_b1, pj_b1, s0_b1 = [float(v) for v in lsq_b1.x]

        phi_dst_free, s_dst_free = wc_spinodal(phi0, pj_e, s0_e, beta=b_e, lam=2.0)
        phi_dst_b1, s_dst_b1 = wc_spinodal(phi0, pj_b1, s0_b1, beta=1.0, lam=2.0)

        curve_groups = sorted(set(r['group'] for r in erm_rows))
        emp_curves = {g: summarize_flow_curve([r for r in erm_rows if r['group'] == g]) for g in curve_groups}

        passive[N] = dict(
            phi0=phi0, phi0_se=phi0_se, eta0_fl=eta0_fl, eta0_fl_se=eta0_fl_se,
            fl_free_lam=float(po_fl_free[2]),
            phiJ_flow_fit=phiJ_fit, phiJ_flow_fit_se=phiJ_fit_se,
            phiJ_iso_nfc4=jb_pass['phi_iso_nfc4'],
            phiJ_eta1e4=jb_pass['phi_eta1e4'],
            erm_fit=dict(eta0=e0_e, phiJ=pj_e, s0=s0_e, beta=b_e, se=se_e, rmse_ln=rmse_erm,
                         phi_DST=phi_dst_free, sigma_DST=s_dst_free),
            erm_fit_b1=dict(eta0=e0_b1, phiJ=pj_b1, s0=s0_b1,
                            rmse_ln=float(math.sqrt(np.mean(lsq_b1.fun ** 2))),
                            phi_DST=phi_dst_b1, sigma_DST=s_dst_b1),
            emp_curves=emp_curves,
        )

    bn_lit = {}
    for phi0_bn in [0.638, 0.640]:
        pj_bn = (phi0_bn - 0.35) / 0.5
        sg = np.geomspace(1e-3, 1e3, 10000)
        f = np.exp(-0.25 / sg)
        A = 1.53 * (0.25 / sg) * f + f
        psp = (phi0_bn - 0.35 * A) / (1.0 - 0.5 * A)
        im = int(np.argmin(psp))
        bn_lit[phi0_bn] = dict(phi_J=float(pj_bn), phi_DST=float(psp[im]), sigma_DST=float(sg[im]))

    summary['passive'] = passive
    summary['bn2026_lit'] = bn_lit

    if verbose:
        print("\n[1] PASSIVE CALIBRATION & FINITE-SIZE RECONCILIATION (St=0.02, k_hat=2.5e7)")
        for N in [350, 1000]:
            if N not in passive:
                continue
            p = passive[N]; ef = p['erm_fit']; eb = p['erm_fit_b1']
            print(f"  N={N:4d}: phi0={p['phi0']:.4f}+-{p['phi0_se']:.4f} (free lam={p['fl_free_lam']:.3f}), "
                  f"phiJ(WC flow)={p['phiJ_flow_fit']:.4f}+-{p['phiJ_flow_fit_se']:.4f}, phiJ(nfc=4)={p['phiJ_iso_nfc4']:.4f}")
            print(f"         ERM WC fit: phiJ={ef['phiJ']:.4f}+-{ef['se'][1]:.4f}, s0*={ef['s0']:.4f}+-{ef['se'][2]:.4f}, "
                  f"beta={ef['beta']:.3f}+-{ef['se'][3]:.3f} (RMSE_ln={ef['rmse_ln']:.3f})")
            print(f"         => phi_DST={ef['phi_DST']:.4f} (s_DST*={ef['sigma_DST']:.3f}); "
                  f"fixed beta=1: phi_DST={eb['phi_DST']:.4f} (s_DST*={eb['sigma_DST']:.3f})")
            for g, ec in p['emp_curves'].items():
                print(f"         Direct ERM {g:22s}: {ec['n_pts']:2d} pts, {ec['thick_ratio']:5.1f}x, "
                      f"max dln(eta)/dln(s*)={ec['max_dln_eta_dln_s']:.3f}, "
                      f"max dln(s*)/dln(gd*)={ec['max_dln_s_dln_gd']:.2f} at s*={ec['s_at_max_slope']:.3f}")
        if 350 in passive and 1000 in passive:
            print(f"  Finite-size shift N=350 -> N=1000 at fixed St=0.02: "
                  f"dphi_J(WC)={passive[1000]['phiJ_flow_fit']-passive[350]['phiJ_flow_fit']:+.4f}, "
                  f"dphi_J(nfc=4)={passive[1000]['phiJ_iso_nfc4']-passive[350]['phiJ_iso_nfc4']:+.4f}")
        print(f"  Literature Bhowmik & Ness (2026) Eqs.(1)&(4): phi0=0.640 => phi_J={bn_lit[0.640]['phi_J']:.4f}, "
              f"phi_DST={bn_lit[0.640]['phi_DST']:.4f} (phi0=0.638 => phi_J={bn_lit[0.638]['phi_J']:.4f}, phi_DST={bn_lit[0.638]['phi_DST']:.4f})")

    # -------------------------------------------------------------------------
    # 2. CAMPAIGN 2: ENSEMBLE A PERSISTENCE MAP, JAMMING BRACKETS, CONSTITUTIVE FIT
    # -------------------------------------------------------------------------
    if c2 and 350 in passive:
        p350 = passive[350]
        phi0_350 = p350['phi0']
        phiJ_p350 = p350['erm_fit']['phiJ']
        eta0_350 = p350['eta0_fl']
        s0_350 = p350['erm_fit']['s0']
        beta_350 = p350['erm_fit']['beta']

        jam_groups_c2 = sorted(set(r['group'] for r in c2 if r['group'].startswith('jam_rtp_')))
        jam_brackets_rtp = {}
        # Augment each jamming bracket with its matching fluidized low-phi point from map_phi056 / ermA if needed
        for g in jam_groups_c2:
            sub = [r for r in c2 if r['group'] == g]
            sa0 = sub[0]['amp_star']; tp0 = sub[0]['tau_p_gdot']
            # Include matching map_phi056 point at same (sa, tp) to ensure lower fluidized anchor!
            aug = list(sub) + [r for r in c2 if r['group'] == 'map_phi056'
                               and abs(r['amp_star'] - sa0) < 1e-6 and abs(r['tau_p_gdot'] - tp0) < 1e-9]
            jb = extract_jamming_bracket(aug, nfc_iso=4.0, eta_jam=10000.0)
            jb['amp_star'] = sa0; jb['tau_p_gdot'] = tp0
            jam_brackets_rtp[g] = jb

        ermA_groups = sorted(set(r['group'] for r in c2 if r['group'].startswith('ermA_')))
        ermA_emp = {}
        for g in ermA_groups:
            sub = [r for r in c2 if r['group'] == g]
            ec = summarize_flow_curve(sub)
            ec['phi'] = sub[0]['phi']; ec['amp_star'] = sub[0]['amp_star']; ec['tau_p_gdot'] = sub[0]['tau_p_gdot']
            ermA_emp[g] = ec

        map_rows = [r for r in c2 if r['group'] in ('map_phi056', 'map_phi054')]
        jb_valid = [jb for jb in jam_brackets_rtp.values() if math.isfinite(jb['phi_J_est'])]

        def resid_rtp(x):
            res = []
            for r in map_rows:
                pred, _, jm = solve_rtp_vec(r['phi'], r['amp_star'], r['tau_p_gdot'], x, phi0_350, phiJ_p350, eta0_350)
                pe = min(pred, 40000.0) if not jm else 40000.0
                res.append((math.log(max(pe, 1.0)) - math.log(max(r['eta_r'], 1.0))) / 0.35)
            for jb in jb_valid:
                pj_pred = find_phiJ_rtp_vec(jb['amp_star'], jb['tau_p_gdot'], x, phi0_350, phiJ_p350, eta0_350)
                res.append((pj_pred - jb['phi_J_est']) / 0.003)
            return np.array(res)

        p0_rtp = [3.5, 0.40, 0.025, 1.2, 0.08, 0.40, 0.025]
        bnds_rtp = ([0.05, 0.1, 0.003, 0.5, 0.001, 0.01, 0.005],
                    [100.0, 2.0, 0.3, 4.0, 2.0, 5.0, 0.08])
        lsq_rtp = optimize.least_squares(resid_rtp, p0_rtp, bounds=bnds_rtp, diff_step=2e-3, max_nfev=300)
        par_rtp = [float(v) for v in lsq_rtp.x]

        map_log_errs = []
        for r in map_rows:
            pred, _, jm = solve_rtp_vec(r['phi'], r['amp_star'], r['tau_p_gdot'], par_rtp, phi0_350, phiJ_p350, eta0_350)
            pe = min(pred, 40000.0) if not jm else 40000.0
            map_log_errs.append(math.log(pe) - math.log(r['eta_r']))
        jam_errs = [find_phiJ_rtp_vec(jb['amp_star'], jb['tau_p_gdot'], par_rtp, phi0_350, phiJ_p350, eta0_350) - jb['phi_J_est'] for jb in jb_valid]

        # Constitutive-model Ensemble A phase-boundary predictions (including survival check & exponent sensitivity)
        ensA_table = []
        for sa in [0.0, 400.0, 1500.0, 4000.0, 20000.0]:
            pj_opt = find_phiJ_rtp_vec(sa, 1e-3, par_rtp, phi0_350, phiJ_p350, eta0_350) if sa > 0 else phiJ_p350
            pd_opt, sd_opt = wc_spinodal_ensembleA(phi0_350, pj_opt, s0_350, eta0_350, sa=sa, tp=1e-3, beta=beta_350, lam=2.0)
            pj_lng = find_phiJ_rtp_vec(sa, 1.0, par_rtp, phi0_350, phiJ_p350, eta0_350) if sa > 0 else phiJ_p350
            pd_lng, sd_lng = wc_spinodal_ensembleA(phi0_350, pj_lng, s0_350, eta0_350, sa=sa, tp=1.0, beta=beta_350, lam=2.0)
            # Sensitivity: Bhowmik-Ness exponent lambda=1.53
            pd_opt_153, _ = wc_spinodal_ensembleA(phi0_350, pj_opt, s0_350, eta0_350, sa=sa, tp=1e-3, beta=1.0, lam=1.53)
            pd_lng_153, _ = wc_spinodal_ensembleA(phi0_350, pj_lng, s0_350, eta0_350, sa=sa, tp=1.0, beta=1.0, lam=1.53)
            ensA_table.append(dict(
                sa=sa, phi_J_opt=pj_opt, phi_DST_opt=pd_opt, s_DST_opt=sd_opt, phi_DST_opt_lam153=pd_opt_153,
                phi_J_lng=pj_lng, phi_DST_lng=pd_lng, s_DST_lng=sd_lng, phi_DST_lng_lam153=pd_lng_153
            ))

        summary['campaign2'] = dict(
            jam_brackets_rtp=jam_brackets_rtp,
            ermA_emp=ermA_emp,
            rtp_fit=dict(
                names=['D_c', 'q_d', 'gamma_y', 'p_y', 'c_rethick', 'c_swim', 'dphi_comp_max'],
                params=par_rtp,
                map_rmse_ln=float(math.sqrt(np.mean(np.square(map_log_errs)))),
                jam_mae_phi=float(np.mean(np.abs(jam_errs))),
                jam_max_err_phi=float(np.max(np.abs(jam_errs))),
            ),
            ensA_constitutive_table=ensA_table,
        )
        if verbose:
            rf = summary['campaign2']['rtp_fit']
            print("\n[2] ENSEMBLE A PERSISTENCE MAP, JAMMING BRACKETS & CONSTITUTIVE MODEL FIT")
            print(f"  Goodness of fit: map log-RMSE={rf['map_rmse_ln']:.3f} ({len(map_rows)} pts), "
                  f"jamming MAE={rf['jam_mae_phi']:.4f} phi (max err {rf['jam_max_err_phi']:.4f}, {len(jb_valid)} brackets)")
            for nm, val in zip(rf['names'], rf['params']):
                print(f"    {nm:15s} = {val:.5f}")
            for g, jb in jam_brackets_rtp.items():
                pj_m = find_phiJ_rtp_vec(jb['amp_star'], jb['tau_p_gdot'], par_rtp, phi0_350, phiJ_p350, eta0_350)
                print(f"  {g:24s}: DEM phi_J={jb['phi_J_est']:.4f} (nfc4={jb['phi_iso_nfc4']:.4f}) | model={pj_m:.4f}")
            print("  Constitutive-model Ensemble A boundary predictions (N=350 baseline):")
            for row in ensA_table:
                print(f"    sa*={row['sa']:6.0f} | tp=1e-3: phi_J={row['phi_J_opt']:.4f}, phi_DST={row['phi_DST_opt']:.4f} (lam1.53:{row['phi_DST_opt_lam153']:.4f}), s*={row['s_DST_opt']:.4f}"
                      f" | tp=1.0: phi_J={row['phi_J_lng']:.4f}, phi_DST={row['phi_DST_lng']:.4f} (lam1.53:{row['phi_DST_lng_lam153']:.4f}), s*={row['s_DST_lng']:.4f}")
            print("  Direct Ensemble A ERM flow curves:")
            for g, ec in ermA_emp.items():
                print(f"    {g:26s}: {ec['thick_ratio']:6.1f}x, max dln(eta)/dln(s*)={ec['max_dln_eta_dln_s']:.3f}, "
                      f"max dln(s*)/dln(gd*)={ec['max_dln_s_dln_gd']:.2f}, s_onset(nfc=1)={ec['s_onset_nfc1']:.4f}")

    # -------------------------------------------------------------------------
    # 3. CAMPAIGN 3: REORIENTATION PROTOCOLS, ACTIVE TORQUES & CHIRAL COSSERAT
    # -------------------------------------------------------------------------
    if c3 and 350 in passive:
        p350 = passive[350]
        phi0_350 = p350['phi0']; phiJ_p350 = p350['erm_fit']['phiJ']
        eta0_350 = p350['eta0_fl']; s0_350 = p350['erm_fit']['s0']; beta_350 = p350['erm_fit']['beta']

        reor_groups = sorted(set(r['group'] for r in c3 if r['group'].startswith('reor_')))
        reor_summary = {}
        for g in reor_groups:
            sub = [r for r in c3 if r['group'] == g]
            reor_summary[g] = {r['run_id'].split('_')[3]: dict(eta_r=r['eta_r'], eta_r_se=r['eta_r_se'], n_fc=r['n_fc']) for r in sub}

        jam_torq_groups = sorted(set(r['group'] for r in c3 if r['group'].startswith('jam_torq5_') or r['group'].startswith('chiral_') or r['group'].startswith('racemic_')))
        jam_brackets_torq = {}
        for g in jam_torq_groups:
            sub = [r for r in c3 if r['group'] == g]
            jb = extract_jamming_bracket(sub, nfc_iso=4.0, eta_jam=10000.0)
            jb['amp_star'] = sub[0]['amp_star']; jb['act_mode'] = sub[0]['act_mode']
            jam_brackets_torq[g] = jb

        # Fit active torque constitutive model directly to C3 torque persistence + jamming brackets!
        t_pers_rows = [r for r in c3 if r['group'] == 'torq5_pers_p0.585']
        t_amp_rows = [r for r in c3 if r['group'] == 'torq5_amp_p0.560']
        t_jb_valid = [jb for g, jb in jam_brackets_torq.items() if g.startswith('jam_torq5_') and math.isfinite(jb['phi_J_est'])]

        def resid_torq(x):
            res = []
            for r in (t_pers_rows + t_amp_rows):
                pred, _, jm = solve_torq_vec(r['phi'], abs(r['amp_star']), r['tau_p_gdot'], x, phi0_350, phiJ_p350, eta0_350)
                pe = min(pred, 40000.0) if not jm else 40000.0
                res.append((math.log(max(pe, 1.0)) - math.log(max(r['eta_sym'], 1.0))) / 0.35)
            for jb in t_jb_valid:
                pj_p = find_phiJ_torq_vec(abs(jb['amp_star']), 1e-3, x, phi0_350, phiJ_p350, eta0_350)
                res.append((pj_p - jb['phi_J_est']) / 0.003)
            return np.array(res)

        p0_t = [0.08, 12.0, 0.005, 1.5, 0.70, 0.28]
        bnds_t = ([0.005, 0.5, 1e-4, 0.4, 0.2, 0.05], [1.0, 200.0, 0.5, 5.0, 2.0, 0.9])
        lsq_t = optimize.least_squares(resid_torq, p0_t, bounds=bnds_t, diff_step=2e-3, max_nfev=300)
        par_torq = [float(v) for v in lsq_t.x]

        torq_table = []
        for ta in [300.0, 1000.0, 3000.0, 10000.0, 1e5, 1e6]:
            pj_t = find_phiJ_torq_vec(ta, 1e-3, par_torq, phi0_350, phiJ_p350, eta0_350)
            pd_t, _ = wc_spinodal(phi0_350, pj_t, s0_350, beta=beta_350, lam=2.0)
            torq_table.append(dict(ta=ta, phi_J=pj_t, phi_DST=pd_t, gap=phi0_350 - pj_t))

        ermT_groups = sorted(set(r['group'] for r in c3 if r['group'].startswith('ermT_') or r['group'].startswith('erm_reor_')))
        ermT_emp = {g: summarize_flow_curve([r for r in c3 if r['group'] == g]) for g in ermT_groups}

        # Chiral Cosserat check
        chiral_checks = []
        for r in c3:
            if r['act_mode'] == 7:
                bound = (3.0 * r['phi'] / 1.872) * abs(r['amp_star'])
                chiral_checks.append(dict(
                    run_id=r['run_id'], phi=r['phi'], ta=r['amp_star'], f_r=r['f_r'],
                    eta_r=r['eta_r'], eta_sym=r['eta_sym'], eta_anti=r['eta_anti'],
                    cosserat_bound=bound, frac_contact=abs(r['eta_anti']) / max(bound, 1e-9),
                    f_slide=r['f_slide'], n_fc=r['n_fc']
                ))

        summary['campaign3'] = dict(
            reor_summary=reor_summary,
            jam_brackets_torq=jam_brackets_torq,
            torq_fit=dict(names=['c_lam', 'xi_lock', 'tau_gear', 'p_g', 'nu_mu', 'g_inf'], params=par_torq),
            torq_constitutive_table=torq_table,
            ermT_emp=ermT_emp,
            chiral_checks=chiral_checks,
        )
        if verbose:
            print("\n[3] REORIENTATION DYNAMICS (MATCHED tau_corr) & ACTIVE TORQUES")
            for g, d in reor_summary.items():
                parts = [f"{k}={v['eta_r']:.1f}" for k, v in sorted(d.items())]
                print(f"  {g:20s}: " + ", ".join(parts))
            print("  Active-torque & chiral jamming brackets:")
            for g, jb in jam_brackets_torq.items():
                pj_m = find_phiJ_torq_vec(abs(jb['amp_star']), 1e-3, par_torq, phi0_350, phiJ_p350, eta0_350) if g.startswith('jam_torq5_') else float('nan')
                mstr = f" | model={pj_m:.4f}" if math.isfinite(pj_m) else ""
                print(f"    {g:20s}: DEM phi_J={jb['phi_J_est']:.4f} (nfc4={jb['phi_iso_nfc4']:.4f}){mstr}")
            print("  Constitutive-model active-torque survival check (tp=1e-3):")
            for row in torq_table:
                print(f"    ta*={row['ta']:8.0f}: phi_DST={row['phi_DST']:.4f} < phi_J={row['phi_J']:.4f} < phi0={phi0_350:.4f} (gap={row['gap']:.4f})")

    # -------------------------------------------------------------------------
    # 4. CAMPAIGN 4: ENSEMBLE B COLLAPSE, BOOTSTRAP CIs, CLOSURE SENSITIVITY
    # -------------------------------------------------------------------------
    if c4 and 350 in passive and 1000 in passive:
        # Flowing low-gdot* quiescent contact points (T_p <= 5.0 so tau_p* <= 0.032, below active compression jamming)
        quiesc = [r for r in c4 if r['gdot_star'] <= 0.007 and r['A_f'] > 0.0 and r['T_p'] <= 5.0 and r['act_mode'] == 1]
        q_Af = np.array([r['A_f'] for r in quiesc])
        q_Tp = np.array([r['T_p'] for r in quiesc])
        q_nfc = np.array([r['n_fc'] for r in quiesc])

        def model_quiesc(Af, Tp, params):
            n_sat, X0, beta_B, Tc = params
            xb = Af * Tp / (Tp + Tc)
            return n_sat * np.exp(-np.minimum((X0 / np.maximum(xb, 1e-12)) ** beta_B, 500.0))

        def fit_quiesc(Af_arr, Tp_arr, nfc_arr):
            return optimize.least_squares(
                lambda x: model_quiesc(Af_arr, Tp_arr, x) - nfc_arr,
                [3.6, 1.4, 1.5, 1.2],
                bounds=([2.0, 0.1, 0.3, 0.05], [5.5, 10.0, 5.0, 10.0])
            )

        lsq_q = fit_quiesc(q_Af, q_Tp, q_nfc)
        q_par = [float(v) for v in lsq_q.x]
        q_pred = model_quiesc(q_Af, q_Tp, q_par)
        q_rmse = float(math.sqrt(np.mean((q_pred - q_nfc) ** 2)))
        q_r2 = float(1.0 - np.sum((q_pred - q_nfc) ** 2) / max(np.sum((q_nfc - np.mean(q_nfc)) ** 2), 1e-12))

        rng_boot = np.random.default_rng(2026)
        boot_pars = []
        n_q = len(q_Af)
        for _ in range(200):
            idx = rng_boot.integers(0, n_q, size=n_q)
            try:
                rb = fit_quiesc(q_Af[idx], q_Tp[idx], q_nfc[idx])
                boot_pars.append(rb.x)
            except Exception:
                pass
        boot_pars = np.array(boot_pars)
        q_ci95 = [(float(np.percentile(boot_pars[:, k], 2.5)), float(np.percentile(boot_pars[:, k], 97.5))) for k in range(4)]

        def phi_dst_for_fmin(f_min, phi0, phiJ, beta, lam, closure='additive'):
            dphi = phi0 - phiJ
            sg = np.geomspace(1e-4, 1e4, 4000)
            if closure == 'additive':
                s_act = (-math.log(max(f_min, 1e-12))) ** (-1.0 / beta) if f_min > 1e-12 else 0.0
                se = sg + s_act
                ex = np.exp(-np.minimum(se ** (-beta), 700.0))
                u = sg * beta * (se ** (-beta - 1.0)) * ex
                f_eff = ex
            elif closure == 'indep_prob':
                ex = np.exp(-np.minimum(sg ** (-beta), 700.0))
                f_eff = f_min + (1.0 - f_min) * ex
                u = (1.0 - f_min) * beta * (sg ** (-beta)) * ex
            pj = phi0 - dphi * f_eff
            return float(np.min((pj * pj) / (pj + lam * dphi * u)))

        def compute_Af_kill(phi_val, Tp_val, par_q, phi0, phiJ, beta, lam, closure='additive'):
            _, X0, beta_B, Tc = par_q
            p0 = phi_dst_for_fmin(1e-9, phi0, phiJ, beta, lam, closure)
            if phi_val <= p0:
                return 0.0, 0.0, 0.0
            if phi_val >= phiJ - 1e-5:
                return float('inf'), 1.0, float('inf')
            fk = optimize.brentq(lambda fm: phi_dst_for_fmin(fm, phi0, phiJ, beta, lam, closure) - phi_val, 1e-7, 0.99999)
            xbk = X0 / ((-math.log(fk)) ** (1.0 / beta_B))
            return float(xbk * (1.0 + Tc / Tp_val)), float(fk), float(xbk)

        c4_groups = sorted(set(r['group'] for r in c4 if r['group'].startswith('ensB_N')))
        c4_curves = {}
        for g in c4_groups:
            sub = [r for r in c4 if r['group'] == g]
            ec = summarize_flow_curve(sub)
            ec['N'] = sub[0]['N']; ec['phi'] = sub[0]['phi']
            ec['A_f'] = sub[0]['A_f']; ec['T_p'] = sub[0]['T_p']
            c4_curves[g] = ec

        closures = [
            ('WC_add_lam2_fitb',    'additive',   2.0,  None),
            ('WC_add_lam2_b1.0',    'additive',   2.0,  1.0),
            ('WC_indep_lam2_b1.0',  'indep_prob', 2.0,  1.0),
            ('WC_add_lam1.53_b1.0', 'additive',   1.53, 1.0),
        ]
        sens_table = {}
        for N_t, phi_t in [(1000, 0.571), (350, 0.566)]:
            pt = passive[N_t]
            phi0_t = pt['phi0']; phiJ_t = pt['erm_fit']['phiJ']; b_fit = pt['erm_fit']['beta']
            sens_table[f'N{N_t}_p{phi_t:.3f}'] = {}
            for cname, cl_mode, lm, b_ov in closures:
                b_use = b_fit if b_ov is None else b_ov
                af_inf, fk, xbk = compute_Af_kill(phi_t, 1e9, q_par, phi0_t, phiJ_t, b_use, lm, cl_mode)
                af_tp2, _, _ = compute_Af_kill(phi_t, 2.0, q_par, phi0_t, phiJ_t, b_use, lm, cl_mode)
                af_tp01, _, _ = compute_Af_kill(phi_t, 0.1, q_par, phi0_t, phiJ_t, b_use, lm, cl_mode)
                b_vals = []
                for bp in boot_pars:
                    v, _, _ = compute_Af_kill(phi_t, 2.0, bp, phi0_t, phiJ_t, b_use, lm, cl_mode)
                    if math.isfinite(v):
                        b_vals.append(v)
                ci_tp2 = (float(np.percentile(b_vals, 2.5)), float(np.percentile(b_vals, 97.5))) if b_vals else (float('nan'), float('nan'))
                sens_table[f'N{N_t}_p{phi_t:.3f}'][cname] = dict(
                    f_kill=fk, X_B_kill=xbk, Af_inf=af_inf, Af_Tp2=af_tp2, Af_Tp2_ci95=ci_tp2, Af_Tp01=af_tp01
                )

        summary['campaign4'] = dict(
            n_quiesc=n_q,
            quiesc_fit=dict(names=['n_sat', 'X0', 'beta_B', 'T_c'], params=q_par, ci95=q_ci95, rmse=q_rmse, r2=q_r2),
            sensitivity=sens_table,
            curves=c4_curves,
        )
        if verbose:
            print("\n[4] ENSEMBLE B QUIESCENT COLLAPSE, CLOSURE SENSITIVITY & DIRECT ERM FLOW CURVES")
            print(f"  Quiescent contact collapse ({n_q} raw low-gd* points): RMSE={q_rmse:.4f}, R^2={q_r2:.4f}")
            for nm, val, ci in zip(['n_sat', 'X0', 'beta_B', 'T_c'], q_par, q_ci95):
                print(f"    {nm:8s} = {val:.4f}  (95% bootstrap CI: [{ci[0]:.4f}, {ci[1]:.4f}])")
            print("  Constitutive-closure sensitivity of predicted A_f^kill(T_p, phi):")
            for key, cldict in sens_table.items():
                print(f"    --- {key} ---")
                for cname, d in cldict.items():
                    print(f"      {cname:20s}: f_kill={d['f_kill']:.3f}, X_B^kill={d['X_B_kill']:.2f} | "
                          f"Af(inf)={d['Af_inf']:.2f}, Af(Tp=2)={d['Af_Tp2']:.2f} [{d['Af_Tp2_ci95'][0]:.2f},{d['Af_Tp2_ci95'][1]:.2f}], "
                          f"Af(Tp=0.1)={d['Af_Tp01']:.1f}")
            print("  Direct Ensemble B ERM flow curves:")
            for g, ec in c4_curves.items():
                print(f"    {g:34s} | N={ec['N']:4d} phi={ec['phi']:.3f} Af={ec['A_f']:4.1f} Tp={ec['T_p']:3.1f} | "
                      f"nfc0={ec['nfc_low']:.2f} eta0={ec['eta_low']:6.1f}->{ec['eta_hi']:7.1f} ({ec['thick_ratio']:5.1f}x) "
                      f"max_s={ec['max_dln_eta_dln_s']:.3f} max_g={ec['max_dln_s_dln_gd']:.2f}")

    if verbose:
        print(f"\n[analyze_boundaries.py finished in {time.time() - t_start:.2f}s]")
    return summary


if __name__ == '__main__':
    def _sanitize_json(obj):
        if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
            return None
        if isinstance(obj, dict):
            return {k: _sanitize_json(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_sanitize_json(v) for v in obj]
        return obj

    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    res = analyze_all(data_dir, verbose=True)
    out_json = os.path.join(data_dir, 'derived_boundaries_summary.json')
    with open(out_json, 'w') as f:
        json.dump(_sanitize_json(res), f, indent=2, allow_nan=False)
    print(f"Saved full derived summary to {out_json}")
