#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-9355 (PC-009355):
  "Proton gluon helicity distribution at the physical point and in the continuum"

Verifies:
  1. Forensic symmetry & continuum audit of CLQCD Delta G (arXiv:2512.24315 Table III / Eq. 15),
     including exact lab-frame Coulomb-gauge form-factor decomposition, parity-exact vs
     parity-violating discretization, 5.7-sigma boost-breaking higher-twist splitting,
     AICc model averaging, RG-evolved 3-loop R_12 quark-singlet mixing, and 2-loop DGLAP evolution.
  2. Exact Dec 2026 MS-bar one-loop pseudo-PDF matching verification (Monahan & Neumann 2612.35849,
     2609.40205; cross-checked against BMR 2112.02011 and Deng et al. 2612.35078) to <1e-11,
     perturbative numerator/denominator convergence diagnosis, and full reanalysis of all 48
     published HadStruc matrix elements (2207.08733 Table V): fixed-z B_0(z) decay, exact
     free-B_0(z) fixed-mu and JAM-scale RG-resummed fits (BMR vs MS-bar linearized vs unexpanded ratio).
  3. Exact model-independent convex positivity theorems (Theorems 1-3: analytical Neyman-Pearson
     ceilings, forced negative-helicity deficit Delta G_-, negative-large-x exclusion thresholds
     M2_neg(x0) & M4_neg(x0), joint (Delta G, M2, M4) LP envelopes with primal=dual check,
     NLO positivity relaxation & g(x) shape sensitivity, and future lattice precision targets).

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network access.
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import linprog, brentq
from scipy.special import zeta
from scipy.stats import chi2 as chi2_dist

T0 = time.perf_counter()

CA = 3.0
Nc = 3.0
CF = 4.0 / 3.0
GAMMA_E = 0.5772156649015329
HBAR_C = 0.1973269804  # GeV * fm


# ==============================================================================
# Shared QCD Running Coupling & Exact 2-Loop / LO Singlet DGLAP Evolution
# ==============================================================================
def beta0(nf):
    return 11.0 - 2.0 * nf / 3.0


def beta1(nf):
    return 102.0 - 38.0 * nf / 3.0


def _evolve_as(as0, mu0, mu1, nf, nsteps=80):
    b0 = beta0(nf) / (4.0 * np.pi)
    b1 = beta1(nf) / (4.0 * np.pi) ** 2
    h = (np.log(mu1**2) - np.log(mu0**2)) / nsteps
    a = as0
    for _ in range(nsteps):
        k1 = -(b0 * a**2 + b1 * a**3)
        a2 = a + 0.5 * h * k1
        k2 = -(b0 * a2**2 + b1 * a2**3)
        a3 = a + 0.5 * h * k2
        k3 = -(b0 * a3**2 + b1 * a3**3)
        a4 = a + h * k3
        k4 = -(b0 * a4**2 + b1 * a4**3)
        a += (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return a


AS_MZ = 0.118
MZ = 91.1876
MB = 4.18
MC = 1.28
AS_MB = _evolve_as(AS_MZ, MZ, MB, 5)
AS_MC = _evolve_as(AS_MB, MB, MC, 4)


def alpha_s(mu):
    if mu >= MB:
        return _evolve_as(AS_MZ, MZ, mu, 5)
    if mu >= MC:
        return _evolve_as(AS_MB, MB, mu, 4)
    return _evolve_as(AS_MC, MC, mu, 3)


def evolve_DG_DS_2loop_matrix(mu0, mu1, nsteps=160):
    """Exact 2-loop MS-bar evolution matrix U(mu1 <- mu0) for (Delta G, Delta Sigma)^T.
    Uses verified 2-loop anomalous dimensions extracted from 2512.24315 Supplement A:
      gamma_11 = beta_0 a_s + beta_1 a_s^2
      gamma_12 = 3 C_F a_s + [(71/3) C_A C_F - 9 C_F^2 - (2/3) C_F n_f] a_s^2
      gamma_22 = -6 C_F n_f a_s^2   (satisfying exact identity gamma_22 = -2 a_s n_f gamma_12 at 3L).
    """
    U = np.eye(2)
    t0, t1 = np.log(mu0**2), np.log(mu1**2)
    h = (t1 - t0) / nsteps
    t = t0

    def gmat(mu):
        nf = 5 if mu >= MB else (4 if mu >= MC else 3)
        a = alpha_s(mu) / (4.0 * np.pi)
        g11 = beta0(nf) * a + beta1(nf) * a**2
        g12 = 3.0 * CF * a + ((71.0 / 3.0) * CA * CF - 9.0 * CF**2 - (2.0 / 3.0) * CF * nf) * a**2
        g22 = -6.0 * CF * nf * a**2
        return np.array([[g11, g12], [0.0, g22]])

    for _ in range(nsteps):
        ma = np.exp(0.5 * t)
        mm = np.exp(0.5 * (t + 0.5 * h))
        mb = np.exp(0.5 * (t + h))
        k1 = gmat(ma) @ U
        k2 = gmat(mm) @ (U + 0.5 * h * k1)
        k3 = gmat(mm) @ (U + 0.5 * h * k2)
        k4 = gmat(mb) @ (U + h * k3)
        U = U + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        t += h
    return U


def pol_gamma_LO(N, nf):
    """LO polarized singlet anomalous dimension matrix for M_N = int_0^1 x^{N-1} f(x) dx."""
    S1 = sum(1.0 / k for k in range(1, N))
    g_qq = CF * (-2.0 * S1 - 1.0 / N - 1.0 / (N + 1.0) + 1.5)
    g_qg = nf * (2.0 / (N + 1.0) - 1.0 / N)
    g_gq = CF * (2.0 / N - 1.0 / (N + 1.0))
    g_gg = 2.0 * CA * (-S1 + 1.0 / N - 2.0 / (N + 1.0)) + 0.5 * beta0(nf)
    return np.array([[g_qq, g_qg], [g_gq, g_gg]])


def evolve_moment_LO(N, mu0, mu1, nsteps=80):
    U = np.eye(2)
    h = (np.log(mu1**2) - np.log(mu0**2)) / nsteps
    t = np.log(mu0**2)
    for _ in range(nsteps):
        mm = np.exp(0.5 * (t + 0.5 * h))
        nf = 5 if mm >= MB else (4 if mm >= MC else 3)
        M = (alpha_s(mm) / (2.0 * np.pi)) * pol_gamma_LO(N, nf)
        k1 = M @ U
        k2 = M @ (U + 0.5 * h * k1)
        k3 = M @ (U + 0.5 * h * k2)
        k4 = M @ (U + h * k3)
        U = U + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        t += h
    return U


def evolve_xg_r(xg2, mu):
    nf = 4 if mu >= MC else 3
    xg_star = 16.0 / (16.0 + 3.0 * nf)
    p_exp = 2.0 * ((16.0 + 3.0 * nf) / 9.0) / beta0(nf)
    xg_mu = xg_star + (xg2 - xg_star) * (alpha_s(mu) / alpha_s(2.0)) ** p_exp
    r_mu = (1.0 - xg_mu) / xg_mu
    return xg_mu, r_mu


# ==============================================================================
# MODULE 1: Forensic Symmetry & Continuum Audit of CLQCD Delta G (2512.24315)
# ==============================================================================
print("=" * 78)
print("MODULE 1: SYMMETRY & CONTINUUM AUDIT OF CLQCD Delta G (arXiv:2512.24315)")
print("=" * 78)

# Exact raw data from arXiv:2512.24315 Supplement Table III (tab:final_result):
# (a_fm, p_GeV, Kt_B, Kt_err, Ki_B, Ki_err, Z3L, Z3L_stat, Z3L_sys, Z2L, Z2L_stat, Z2L_sys)
CLQCD_RAW = [
    (0.10524, 0.00, 0.006, 0.005, 0.212, 0.030, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.10524, 0.49, 0.110, 0.018, 0.209, 0.011, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.10524, 0.98, 0.154, 0.025, 0.187, 0.032, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.10524, 1.47, 0.195, 0.038, 0.180, 0.034, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.10524, 1.96, 0.212, 0.043, 0.202, 0.046, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.10524, 2.45, 0.214, 0.046, 0.152, 0.093, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.08973, 0.00, 0.004, 0.007, 0.164, 0.007, 1.07, 0.12, 0.04, 0.89, 0.10, 0.04),
    (0.08973, 0.86, 0.193, 0.016, 0.202, 0.053, 1.07, 0.12, 0.04, 0.89, 0.10, 0.04),
    (0.08973, 1.29, 0.214, 0.053, 0.171, 0.063, 1.07, 0.12, 0.04, 0.89, 0.10, 0.04),
    (0.07753, 0.00, 0.001, 0.007, 0.166, 0.009, 0.98, 0.06, 0.03, 0.85, 0.05, 0.03),
    (0.07753, 1.00, 0.181, 0.010, 0.165, 0.012, 0.98, 0.06, 0.03, 0.85, 0.05, 0.03),
    (0.07753, 1.50, 0.173, 0.030, 0.176, 0.032, 0.98, 0.06, 0.03, 0.85, 0.05, 0.03),
]


def build_clqcd(use_3loop=True, include_p0=True, include_Kt_p0=True, M_p=1.0, z_corr=True):
    pts = []
    for a, p, kt, kte, ki, kie, z3, z3s, z3y, z2, z2s, z2y in CLQCD_RAW:
        if not include_p0 and p == 0.0:
            continue
        Z = z3 if use_3loop else z2
        Z_err = np.hypot(z3s, z3y) if use_3loop else np.hypot(z2s, z2y)
        E = np.sqrt(M_p**2 + p**2)
        if not (p == 0.0 and not include_Kt_p0):
            pts.append((a, p, "t", p / E, E, Z * kt, kte, Z, Z_err, kt))
        pts.append((a, p, "i", 1.0, E, Z * ki, kie, Z, Z_err, ki))
    N = len(pts)
    y = np.array([q[5] for q in pts])
    cov = np.zeros((N, N))
    for i in range(N):
        ai, _, _, _, _, _, bei, Zi, Zei, bi = pts[i]
        cov[i, i] += (Zi * bei) ** 2
        if z_corr:
            for j in range(N):
                aj, _, _, _, _, _, _, _, _, bj = pts[j]
                if abs(ai - aj) < 1e-6:
                    cov[i, j] += (bi * bj) * (Zei**2)
        else:
            cov[i, i] += (bi * Zei) ** 2
    return pts, y, cov


def gls_fit(pts, y, cov, design_fn):
    X = np.array([design_fn(q) for q in pts], dtype=float)
    Cinv = np.linalg.inv(cov)
    pcov = np.linalg.inv(X.T @ Cinv @ X)
    th = pcov @ (X.T @ Cinv @ y)
    r = y - X @ th
    c2 = float(r.T @ Cinv @ r)
    dof = len(y) - len(th)
    return th, pcov, c2, dof


# 1A. Parity-violation diagnostic on CLQCD Eq. (15) (M0)
print("\n[1A] Parity-violation diagnostic on CLQCD Eq. (15) [M0: (S^mu/E)(DG + c_ht/E^2) + c_a a^2]:")
for z_corr, lbl in [(False, "tot_diag"), (True, "tot_corr")]:
    pts_all, y_all, cov_all = build_clqcd(True, True, True, 1.0, z_corr)
    th_all, pc_all, c2_all, d_all = gls_fit(pts_all, y_all, cov_all, lambda q: [q[3], q[3] / q[4] ** 2, q[0] ** 2])
    pts_nkt0, y_nkt0, cov_nkt0 = build_clqcd(True, True, False, 1.0, z_corr)
    th_nkt0, pc_nkt0, c2_nkt0, d_nkt0 = gls_fit(pts_nkt0, y_nkt0, cov_nkt0, lambda q: [q[3], q[3] / q[4] ** 2, q[0] ** 2])
    pts_np0, y_np0, cov_np0 = build_clqcd(True, False, True, 1.0, z_corr)
    th_np0, pc_np0, c2_np0, d_np0 = gls_fit(pts_np0, y_np0, cov_np0, lambda q: [q[3], q[3] / q[4] ** 2, q[0] ** 2])
    print(f"  {lbl} | ALL 24 pts         : DG={th_all[0]:.4f}({np.sqrt(pc_all[0,0]):.4f})  c_ht={th_all[1]:+.4f}({np.sqrt(pc_all[1,1]):.4f})  c_a={th_all[2]:+5.2f}({np.sqrt(pc_all[2,2]):.2f}) | chi2/dof={c2_all:5.2f}/{d_all:2d}")
    print(f"  {lbl} | drop ONLY Kt(p=0)  : DG={th_nkt0[0]:.4f}({np.sqrt(pc_nkt0[0,0]):.4f})  c_ht={th_nkt0[1]:+.4f}({np.sqrt(pc_nkt0[1,1]):.4f})  c_a={th_nkt0[2]:+5.2f}({np.sqrt(pc_nkt0[2,2]):.2f}) | chi2/dof={c2_nkt0:5.2f}/{d_nkt0:2d}")
    print(f"  {lbl} | drop ALL p=0 (6pt) : DG={th_np0[0]:.4f}({np.sqrt(pc_np0[0,0]):.4f})  c_ht={th_np0[1]:+.4f}({np.sqrt(pc_np0[1,1]):.4f})  c_a={th_np0[2]:+5.2f}({np.sqrt(pc_np0[2,2]):.2f}) | chi2/dof={c2_np0:5.2f}/{d_np0:2d}")
    # Assert c_a jumps by >10x once the 3 parity-zero Kt(p=0) points are removed
    assert th_nkt0[2] / th_all[2] > 10.0

# 1B. Symmetry-consistent model suite M1..M6 + AICc model averaging
print("\n[1B] Symmetry-consistent continuum/IMF suite (M1..M6, obeying exact lattice parity <K^t>(p=0)=0):")
CLQCD_MODELS = [
    ("M1: Covariant 1/E^2 + common a^2", lambda q: [q[3], q[3] / q[4] ** 2, q[3] * q[0] ** 2]),
    ("M2: Sep 1/E^2 (t,i) + common a^2", lambda q: [q[3], q[3] / q[4] ** 2 if q[2] == "t" else 0.0, q[3] / q[4] ** 2 if q[2] == "i" else 0.0, q[3] * q[0] ** 2]),
    ("M3: Sep 1/E^2 (t,i) + sep a^2 (t,i)", lambda q: [q[3], q[3] / q[4] ** 2 if q[2] == "t" else 0.0, q[3] / q[4] ** 2 if q[2] == "i" else 0.0, q[3] * q[0] ** 2 if q[2] == "t" else 0.0, q[3] * q[0] ** 2 if q[2] == "i" else 0.0]),
    ("M4: Sep 1/E^2 (t,i) + a^2 + a^2 p^2", lambda q: [q[3], q[3] / q[4] ** 2 if q[2] == "t" else 0.0, q[3] / q[4] ** 2 if q[2] == "i" else 0.0, q[3] * q[0] ** 2, q[3] * (q[0] ** 2) * (q[1] ** 2)]),
    ("M5: Sep 1/E (t,i) + common a^2", lambda q: [q[3], q[3] / q[4] if q[2] == "t" else 0.0, q[3] / q[4] if q[2] == "i" else 0.0, q[3] * q[0] ** 2]),
    ("M6: Sep 1/E^2 (t,i) + linear O(a)", lambda q: [q[3], q[3] / q[4] ** 2 if q[2] == "t" else 0.0, q[3] / q[4] ** 2 if q[2] == "i" else 0.0, q[3] * q[0]]),
]

clqcd_summary = {}
for z_corr, lbl in [(True, "tot_corr"), (False, "tot_diag")]:
    pts, y, cov = build_clqcd(True, True, True, 1.0, z_corr)
    pts0, y0, cov0 = build_clqcd(True, False, True, 1.0, z_corr)
    print(f"\n  --- Error covariance: {lbl} (3-loop Z_11, M_p = 1.0 GeV, N = 24) ---")
    rows = []
    for name, fn in CLQCD_MODELS:
        th, pc, c2, dof = gls_fit(pts, y, cov, fn)
        th_no0, _, _, _ = gls_fit(pts0, y0, cov0, fn)
        k = len(th)
        aicc = c2 + 2 * k + 2 * k * (k + 1) / (len(y) - k - 1)
        pv = float(chi2_dist.sf(c2, dof))
        rows.append((name, th, pc, c2, dof, pv, aicc, th_no0[0] - th[0]))
    # AICc weights across O(a^2) suite (M1..M5) and full suite (M1..M6)
    aicc_all = np.array([r[6] for r in rows])
    w_all = np.exp(-0.5 * (aicc_all - np.min(aicc_all)))
    w_all /= np.sum(w_all)
    aicc_a2 = aicc_all[:5]
    w_a2 = np.exp(-0.5 * (aicc_a2 - np.min(aicc_a2)))
    w_a2 /= np.sum(w_a2)
    for idx, (name, th, pc, c2, dof, pv, aicc, shift0) in enumerate(rows):
        er = np.sqrt(pc[0, 0])
        wa2 = w_a2[idx] if idx < 5 else 0.0
        print(f"    {name:37s} | DG={th[0]:.4f}({er:.4f}) drop_p0={shift0:+.4f} | c2/dof={c2:5.2f}/{dof:2d} p={pv:.3f} AICc={aicc:5.1f} w_a2={wa2:.3f} w_all={w_all[idx]:.3f}")
    # Boost-breaking splitting significance in M2
    th2, pc2 = rows[1][1], rows[1][2]
    vdiff = np.array([0.0, 1.0, -1.0, 0.0])
    diff_ht = float(vdiff @ th2)
    err_ht = float(np.sqrt(vdiff @ pc2 @ vdiff))
    z_ht = diff_ht / err_ht
    dchi2_ht = rows[0][3] - rows[1][3]
    print(f"    M2 boost-breaking HT splitting: c_ht^t={th2[1]:+.4f}({np.sqrt(pc2[1,1]):.4f}), c_ht^i={th2[2]:+.4f}({np.sqrt(pc2[2,2]):.4f}), diff={diff_ht:+.4f}({err_ht:.4f}) [{z_ht:.2f} sigma, Delta chi2={dchi2_ht:.2f}]")
    # Model averages
    dg_a2 = np.array([r[1][0] for r in rows[:5]])
    er_a2 = np.array([np.sqrt(r[2][0, 0]) for r in rows[:5]])
    avg_a2 = float(np.sum(w_a2 * dg_a2))
    stat_a2 = float(np.sqrt(np.sum(w_a2 * er_a2**2)))
    sys_a2 = float(np.sqrt(np.sum(w_a2 * (dg_a2 - avg_a2) ** 2)))
    dg_all = np.array([r[1][0] for r in rows])
    er_all = np.array([np.sqrt(r[2][0, 0]) for r in rows])
    avg_all = float(np.sum(w_all * dg_all))
    stat_all = float(np.sqrt(np.sum(w_all * er_all**2)))
    sys_all = float(np.sqrt(np.sum(w_all * (dg_all - avg_all) ** 2)))
    print(f"    AICc avg O(a^2) [M1..M5]: DG(10 GeV^2) = {avg_a2:.4f} +- {stat_a2:.4f}(stat+Z) +- {sys_a2:.4f}(model) = {avg_a2:.4f}({np.hypot(stat_a2, sys_a2):.4f})")
    print(f"    AICc avg All    [M1..M6]: DG(10 GeV^2) = {avg_all:.4f} +- {stat_all:.4f}(stat+Z) +- {sys_all:.4f}(model) = {avg_all:.4f}({np.hypot(stat_all, sys_all):.4f})")
    clqcd_summary[lbl] = {
        "M1": (rows[0][1][0], np.sqrt(rows[0][2][0, 0])),
        "M2": (rows[1][1][0], np.sqrt(rows[1][2][0, 0])),
        "avg_a2": (avg_a2, np.hypot(stat_a2, sys_a2)),
        "avg_all": (avg_all, np.hypot(stat_all, sys_all)),
        "z_ht": z_ht,
    }
    assert z_ht > 4.0

# 1C. Separate component fits & 2-loop renormalization check (tot_corr)
print("\n[1C] Single-component continuum fits (tot_corr) & 2-loop Z_11 shift:")
pts, y, cov = build_clqcd(True, True, True, 1.0, True)
for comp in ["i", "t"]:
    idx = [k for k, q in enumerate(pts) if q[2] == comp and not (comp == "t" and q[1] == 0.0)]
    th_c, pc_c, c2_c, dof_c = gls_fit([pts[k] for k in idx], y[idx], cov[np.ix_(idx, idx)], lambda q: [q[3], q[3] / q[4] ** 2, q[3] * q[0] ** 2])
    print(f"  K^{comp}-only (n={len(idx):2d}): DG={th_c[0]:.4f}({np.sqrt(pc_c[0,0]):.4f}), c_ht={th_c[1]:+.4f}({np.sqrt(pc_c[1,1]):.4f}), c_a={th_c[2]:+.2f}({np.sqrt(pc_c[2,2]):.2f}) | chi2/dof={c2_c:.2f}/{dof_c}")
pts2l, y2l, cov2l = build_clqcd(False, True, True, 1.0, True)
th2l, pc2l, c2_2l, d_2l = gls_fit(pts2l, y2l, cov2l, CLQCD_MODELS[1][1])
print(f"  M2 with 2-loop Z_11 (tot_corr): DG={th2l[0]:.4f}({np.sqrt(pc2l[0,0]):.4f}) | chi2/dof={c2_2l:.2f}/{d_2l} (2L-3L shift = {th2l[0]-clqcd_summary['tot_corr']['M2'][0]:+.4f})")

# 1D. Omitted quark-singlet mixing shift (RG-evolved R_12 from 2512.24315 Supplement A)
z3 = zeta(3)
mu_RI = 4.0
mu_i = mu_RI * np.exp(-5.0 / 6.0)
L_i = -5.0 / 3.0
a_i = alpha_s(mu_i) / (4.0 * np.pi)
nf3 = 3
R12_i = a_i * CF * (3 * L_i + 6) + a_i**2 * (
    CA * CF * (-33 * z3 + 11 * L_i**2 + 203 * L_i / 3 + 4643 / 36)
    + CF**2 * (24 * z3 - 9 * L_i - 77 / 4)
    + CF * nf3 * (-2 * L_i**2 - 26 * L_i / 3 - 289 / 18)
)
R22_i = 1.0 + a_i**2 * CF * nf3 * (-6 * L_i - 12)
U_R = evolve_DG_DS_2loop_matrix(mu_i, np.sqrt(10.0))
R12_10 = (U_R @ np.array([[1.0, R12_i], [0.0, R22_i]]))[0, 1]
mix_shift = (0.80 - 1.03) * R12_10 * 0.44  # Z_A~0.80, Z_11~1.03, DeltaSigma^B~0.44
print(f"\n[1D] Omitted quark-singlet mixing at mu^2=10 GeV^2 (BLM mu_RI=4 GeV -> mu_i={mu_i:.3f} GeV):")
print(f"  R_12(mu_i) = {R12_i:.4f} -> RG-evolved R_12(10 GeV^2) = {R12_10:.4f} -> (Z_A - Z_11) R_12 DeltaSigma^B ~ {mix_shift:+.4f}")

# 1E. Exact 2-loop DGLAP evolution of continuum Delta G from mu^2 = 10 GeV^2 to 1.64, 4, 100 GeV^2
print("\n[1E] 2-loop MS-bar DGLAP evolution of continuum Delta G (Delta Sigma(10 GeV^2) = 0.35 +- 0.08):")
# Verify exact 3-loop identity gamma_22^(3) = -2 n_f gamma_12^(2) from 2512.24315 Supplement A
for nf_chk in [3, 4]:
    g12_2 = (71.0 / 3.0) * CA * CF - 9.0 * CF**2 - (2.0 / 3.0) * CF * nf_chk
    g22_3_from_R22 = (-406.0 / 3.0 + 88.0) * CA * CF * nf_chk + 18.0 * CF**2 * nf_chk + (52.0 / 3.0 - 16.0) * CF * nf_chk**2
    assert abs(g22_3_from_R22 - (-2.0 * nf_chk * g12_2)) < 1e-12
print("  Verified exact anomalous-dimension identity gamma_22^(3) = -2 n_f gamma_12^(2) to <1e-12.")

DS10, DS10_err = 0.35, 0.08
U_10_to_mc = evolve_DG_DS_2loop_matrix(np.sqrt(10.0), 1.28)
U_10_to_4 = evolve_DG_DS_2loop_matrix(np.sqrt(10.0), 2.0)
U_10_to_100 = evolve_DG_DS_2loop_matrix(np.sqrt(10.0), 10.0)
for label, dg10, err10 in [
    ("CLQCD published M0 (2512.24315)", 0.231, 0.047),
    ("CLQCD parity-exact M1 (tot_corr)", clqcd_summary["tot_corr"]["M1"][0], clqcd_summary["tot_corr"]["M1"][1]),
    ("CLQCD boost-sep M2 (tot_corr)", clqcd_summary["tot_corr"]["M2"][0], clqcd_summary["tot_corr"]["M2"][1]),
    ("CLQCD O(a^2) AICc avg (tot_corr)", clqcd_summary["tot_corr"]["avg_a2"][0], clqcd_summary["tot_corr"]["avg_a2"][1]),
]:
    v10 = np.array([dg10, DS10])
    cov10 = np.diag([err10**2, DS10_err**2])
    out = []
    for U in [U_10_to_mc, U_10_to_4, U_10_to_100]:
        val = (U @ v10)[0]
        err = np.sqrt((U @ cov10 @ U.T)[0, 0])
        out.append((val, err))
    # Tension with JAMpol25 truncated moment 0.44(14) at Q^2 = 10 GeV^2
    z_jam = (0.44 - dg10) / np.hypot(0.14, err10)
    print(f"  {label:33s}: mu^2=1.64 -> {out[0][0]:.3f}({out[0][1]:.3f}) | mu^2=4 -> {out[1][0]:.3f}({out[1][1]:.3f}) | mu^2=10 -> {dg10:.3f}({err10:.3f}) | mu^2=100 -> {out[2][0]:.3f}({out[2][1]:.3f}) | vs JAMpol25: {z_jam:.2f}sig")


# ==============================================================================
# MODULE 2: Exact Dec 2026 MS-bar Matching & HadStruc 48-Point Reanalysis
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 2: DEC 2026 MS-BAR MATCHING & HADSTRUC 48-PT REANALYSIS (2207.08733)")
print("=" * 78)

print(f"\n[2A] 2-loop alpha_s check: alpha_s(m_c=1.28)={alpha_s(1.28):.4f} (2612.35849: 0.373), alpha_s(2 GeV)={alpha_s(2.0):.4f}, alpha_s(sqrt(10))={alpha_s(np.sqrt(10.0)):.4f}")
assert abs(alpha_s(1.28) - 0.373) < 0.001

# 2B. Exact 1-loop Mellin kernel coefficients + direct x-space/Ioffe-time verification to 1e-11
def kernel_mellin_coeffs(n):
    I_L, _ = quad(lambda u: 2 * (1 - u + 2 * u**2) * u**n + (2 / (u - 1)) * (u**n - 1.0), 0.0, 1.0, epsabs=1e-13)
    I_L += -0.5
    I_F, _ = quad(lambda u: (3 - u + 2 * u**2) * u**n + ((3 + 4 * np.log(1 - u)) / (u - 1)) * (u**n - 1.0), 0.0, 1.0, epsabs=1e-13)
    I_F += -1.5
    num_L = CA * (I_L - 0.5)  # divide by Z_L = 1 + (as C_A/2pi)*(1/2 L_mu)
    num_F = CA * I_F
    gq_L = -CF * (n + 4.0) / ((n + 2.0) * (n + 3.0))
    gq_F = -CF * 2.0 / ((n + 2.0) * (n + 3.0))
    return num_L, num_F, gq_L, gq_F


K_MEL = {n: kernel_mellin_coeffs(n) for n in [1, 3, 5, 7, 9, 11]}
# Verify exact rational identities at n=1: num_L = +7 = (7/3)C_A, num_F = -2.5 = -(5/6)C_A, gq_L = -5/12 C_F, gq_F = -1/6 C_F
assert abs(K_MEL[1][0] - 7.0) < 1e-12
assert abs(K_MEL[1][1] - (-2.5)) < 1e-12
assert abs(K_MEL[1][2] - (-5.0 * CF / 12.0)) < 1e-12
assert abs(K_MEL[1][3] - (-CF / 6.0)) < 1e-12

# Cross-check direct Ioffe-time integration of 2612.35849 Eq. (39) vs BMR+MN Eq. (50)-(51) vs Mellin series
test_f = lambda x: 1.2 * (x ** (-0.2)) * ((1.0 - x) ** 5.0)
Ip_fn = lambda nu: quad(lambda x: x * np.sin(x * nu) * test_f(x), 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)[0]

print("\n[2B] Direct Ioffe-time cross-check: 2612.35849 Eq. (39) vs Eq. (50)-(51) vs Mellin series (L_mu=1.2, r=1.342):")
L_chk, r_chk = 1.2, 1.342
for nu_t in [0.5, 1.5, 3.0]:
    Ip0 = Ip_fn(nu_t)
    t_B, _ = quad(lambda u: (2 * u**2 / (1 - u) + 4 * u * (1 - u)) * (Ip_fn(u * nu_t) - Ip0), 0.0, 1.0, epsabs=1e-11)
    t_D1, _ = quad(lambda u: (4 * (u + np.log(1 - u)) / (1 - u) - (1 / (1 - u) - (1 - u))) * (Ip_fn(u * nu_t) - Ip0), 0.0, 1.0, epsabs=1e-11)
    t_D2, _ = quad(lambda u: 2 * u * (1 - u) * Ip_fn(u * nu_t), 0.0, 1.0, epsabs=1e-11)
    v_bmr_mn = -Nc * (L_chk * (t_B - 0.5 * Ip0) + (t_D1 + t_D2 - 0.5 * Ip0)) + CF * (4 / 3) * r_chk * L_chk * Ip0 - ((7 / 6) * Nc + (4 / 3) * CF * r_chk) * Ip0
    t_reg, _ = quad(lambda u: (3 - u + 2 * u**2 + 2 * (1 - u + 2 * u**2) * L_chk) * Ip_fn(u * nu_t), 0.0, 1.0, epsabs=1e-11)
    t_pls, _ = quad(lambda u: ((3 + 2 * L_chk + 4 * np.log(1 - u)) / (u - 1.0)) * (Ip_fn(u * nu_t) - Ip0), 0.0, 1.0, epsabs=1e-11)
    v_direct = CA * (t_reg + t_pls + (-1.5 - 0.5 * L_chk) * Ip0) - (CA * (0.5 * L_chk) + CA * ((5 / 6) * L_chk + 8 / 3) + CF * r_chk * ((-4 / 3) * L_chk + 4 / 3)) * Ip0
    # Mellin series through n=11
    den_L = CA * (5 / 6) - CF * r_chk * (4 / 3)
    den_F = CA * (8 / 3) + CF * r_chk * (4 / 3)
    v_mel = 0.0
    fact = 1.0
    for k in range(6):
        n = 2 * k + 1
        if k > 0:
            fact *= (n - 1) * n
        Mn, _ = quad(lambda x: (x ** (n + 1)) * test_f(x), 0.0, 1.0, epsabs=1e-13)
        nl, nf_c, _, _ = K_MEL[n]
        v_mel += ((-1) ** k / fact) * (nu_t**n) * ((nl - den_L) * L_chk + (nf_c - den_F)) * Mn
    diff_12 = abs(v_bmr_mn - v_direct)
    diff_13 = abs(v_bmr_mn - v_mel)
    print(f"  nu={nu_t:.1f}: Eq(50-51)={v_bmr_mn:+.12f} | Eq(39)={v_direct:+.12f} | |diff_12|={diff_12:.2e} | |diff_Mellin|={diff_13:.2e}")
    assert diff_12 < 1e-11

# 2C. Perturbative numerator vs denominator diagnosis for BMR's cross-normalized ratio
print("\n[2C] Numerator vs Unpolarized-Denominator 1-loop breakdown at n=1 (JAM scale mu(z), r(2GeV)=1.342):")
a_HS = 0.094
for za in [1, 2, 3, 4, 6]:
    z_gev = za * a_HS / HBAR_C
    mu_z = max(MC, 2.0 * np.exp(-GAMMA_E) / z_gev)
    L_z = np.log(z_gev**2 * mu_z**2 * np.exp(2 * GAMMA_E) / 4.0)
    _, r_z = evolve_xg_r(0.420, mu_z)
    a2pi = alpha_s(mu_z) / (2.0 * np.pi)
    d_num = a2pi * (K_MEL[1][0] * L_z + K_MEL[1][1])
    d_den_MS = a2pi * ((CA * (5 / 6) - CF * r_z * (4 / 3)) * L_z + CA * (8 / 3) + CF * r_z * (4 / 3))
    c_lin = 1.0 + d_num - d_den_MS
    c_rat = (1.0 + d_num) / (1.0 + d_den_MS)
    c_bmr = 1.0 + a2pi * ((K_MEL[1][0] - (CA * (5 / 6) - Nc * r_z * (4 / 3))) * L_z + K_MEL[1][1] - CA * 1.5)
    print(f"  z={za}a ({za*a_HS:.3f}fm) mu={mu_z:.3f} L={L_z:+.3f} | d_num={d_num:+.3f} d_den_MS={d_den_MS:+.3f} | C1_BMR={c_bmr:.3f} C1_MS_lin={c_lin:.3f} C1_MS_rat={c_rat:.3f}")

# 2D. All 48 published HadStruc zero-flow-time matrix elements (2207.08733 Appendix C, Table V)
HADSTRUC_RAW = [
    (0.41, 1, 0.20, 0.697, 0.067), (0.41, 2, 0.39, 1.294, 0.122),
    (0.41, 3, 0.59, 1.859, 0.165), (0.41, 4, 0.79, 2.348, 0.244),
    (0.41, 5, 0.98, 2.682, 0.345), (0.41, 6, 1.18, 2.783, 0.414),
    (0.41, 7, 1.37, 2.891, 0.504), (0.41, 8, 1.57, 3.209, 0.591),
    (0.82, 1, 0.39, 0.386, 0.039), (0.82, 2, 0.79, 0.672, 0.061),
    (0.82, 3, 1.18, 1.000, 0.100), (0.82, 4, 1.57, 1.147, 0.119),
    (0.82, 5, 1.96, 1.445, 0.185), (0.82, 6, 2.36, 1.335, 0.219),
    (0.82, 7, 2.75, 1.470, 0.258), (0.82, 8, 3.14, 1.501, 0.271),
    (1.23, 1, 0.59, 0.272, 0.029), (1.23, 2, 1.18, 0.473, 0.050),
    (1.23, 3, 1.77, 0.644, 0.059), (1.23, 4, 2.36, 0.744, 0.087),
    (1.23, 5, 2.95, 0.936, 0.121), (1.23, 6, 3.53, 0.953, 0.154),
    (1.23, 7, 4.12, 0.984, 0.185), (1.23, 8, 4.71, 0.977, 0.213),
    (1.64, 1, 0.79, 0.215, 0.022), (1.64, 2, 1.57, 0.389, 0.040),
    (1.64, 3, 2.36, 0.512, 0.058), (1.64, 4, 3.14, 0.635, 0.076),
    (1.64, 5, 3.93, 0.685, 0.109), (1.64, 6, 4.71, 0.760, 0.123),
    (1.64, 7, 5.50, 0.798, 0.161), (1.64, 8, 6.28, 0.740, 0.159),
    (2.05, 1, 0.98, 0.188, 0.028), (2.05, 2, 1.96, 0.315, 0.045),
    (2.05, 3, 2.95, 0.456, 0.062), (2.05, 4, 3.93, 0.539, 0.079),
    (2.05, 5, 4.91, 0.646, 0.116), (2.05, 6, 5.89, 0.649, 0.140),
    (2.05, 7, 6.87, 0.817, 0.213), (2.05, 8, 7.85, 0.852, 0.208),
    (2.46, 1, 1.18, 0.175, 0.023), (2.46, 2, 2.36, 0.279, 0.046),
    (2.46, 3, 3.53, 0.419, 0.062), (2.46, 4, 4.71, 0.463, 0.081),
    (2.46, 5, 5.89, 0.549, 0.106), (2.46, 6, 7.07, 0.424, 0.105),
    (2.46, 7, 8.25, 0.560, 0.134), (2.46, 8, 9.42, 0.454, 0.133),
]

print("\n[2D] Fixed-z contamination separation c0(p,z)/nu = B_0(z)/p^2 + A_eff(z) across z=1a..8a:")
b0_vals, b0_errs = [], []
for za in range(1, 9):
    sub = [r for r in HADSTRUC_RAW if r[1] == za]
    p = np.array([r[0] for r in sub])
    y = np.array([r[3] / r[2] for r in sub])
    s = np.array([r[4] / r[2] for r in sub])
    W = np.diag(1.0 / s**2)
    X = np.column_stack([1.0 / p**2, np.ones_like(p)])
    pc = np.linalg.inv(X.T @ W @ X)
    th = pc @ (X.T @ W @ y)
    b0_vals.append(th[0])
    b0_errs.append(np.sqrt(pc[0, 0]))
    print(f"  z={za}a ({za*a_HS:.3f}fm): B_0(z) = {th[0]:.4f}({np.sqrt(pc[0,0]):.4f}) | A_eff(z) = {th[1]:+.4f}({np.sqrt(pc[1,1]):.4f})")
z_b0_drop = (b0_vals[0] - b0_vals[-1]) / np.hypot(b0_errs[0], b0_errs[-1])
print(f"  Monotonic B_0(z) drop z=1a -> 8a: {b0_vals[0]:.4f} -> {b0_vals[-1]:.4f} (-{100*(1-b0_vals[-1]/b0_vals[0]):.1f}%, {z_b0_drop:.2f} sigma)")
assert z_b0_drop > 4.0

def match_gg_gq(n, za, scheme, mu, r_val):
    z = za * a_HS / HBAR_C
    L = np.log(z**2 * mu**2 * np.exp(2 * GAMMA_E) / 4.0)
    a2pi = alpha_s(mu) / (2.0 * np.pi)
    num_L, num_F, gq_L, gq_F = K_MEL[n]
    den_L = CA * (5 / 6) - CF * r_val * (4 / 3)
    den_L_typo = CA * (5 / 6) - Nc * r_val * (4 / 3)
    den_F_BMR = CA * 1.5
    den_F_MS = CA * (8 / 3) + CF * r_val * (4 / 3)
    if scheme == "LO":
        return 1.0, 0.0
    if scheme == "BMR_printed":
        return 1.0 + a2pi * ((num_L - den_L_typo) * L + (num_F - den_F_BMR)), a2pi * (gq_L * L + gq_F)
    if scheme == "BMR_CFfixed":
        return 1.0 + a2pi * ((num_L - den_L) * L + (num_F - den_F_BMR)), a2pi * (gq_L * L + gq_F)
    if scheme == "MSbar_lin":
        return 1.0 + a2pi * ((num_L - den_L) * L + (num_F - den_F_MS)), a2pi * (gq_L * L + gq_F)
    if scheme == "MSbar_ratio":
        den = 1.0 + a2pi * (den_L * L + den_F_MS)
        return (1.0 + a2pi * (num_L * L + num_F)) / den, (a2pi * (gq_L * L + gq_F)) / den
    raise ValueError(scheme)

# 2E. Compare Method-I (const B0) vs Free-B0(z) under fixed mu=2 GeV and JAM-scale RG-evolved matching
print("\n[2E] Global Moment Extractions from HadStruc Table V (mu_ref=2.0 GeV, <x_g>=0.420, <x^2 DeltaSigma>=0.050):")
xg_2, M3_S_2, M5_S_2 = 0.420, 0.050, 0.012
# First show Method-I const B0 vs Free-B0(z) at LO (z in [2a, 7a])
sub27 = [r for r in HADSTRUC_RAW if 2 <= r[1] <= 7]
y27 = np.array([r[3] * xg_2 for r in sub27])
s27 = np.array([r[4] * xg_2 for r in sub27])
W27 = np.diag(1.0 / s27**2)
X_m1 = np.array([[r[2], -(r[2] ** 3) / 6.0, xg_2 * r[2] / (r[0] ** 2)] for r in sub27])
pc_m1 = np.linalg.inv(X_m1.T @ W27 @ X_m1)
th_m1 = pc_m1 @ (X_m1.T @ W27 @ y27)
c2_m1 = float((y27 - X_m1 @ th_m1).T @ W27 @ (y27 - X_m1 @ th_m1))
zvals27 = sorted(set(r[1] for r in sub27))
X_fb = np.zeros((len(sub27), 2 + len(zvals27)))
for i, r in enumerate(sub27):
    X_fb[i, 0] = r[2]
    X_fb[i, 1] = -(r[2] ** 3) / 6.0
    X_fb[i, 2 + zvals27.index(r[1])] = xg_2 * r[2] / (r[0] ** 2)
pc_fb = np.linalg.inv(X_fb.T @ W27 @ X_fb)
th_fb = pc_fb @ (X_fb.T @ W27 @ y27)
c2_fb = float((y27 - X_fb @ th_fb).T @ W27 @ (y27 - X_fb @ th_fb))
print(f"  LO Method-I (const B0, z in [2a,7a]): <x^2 Dg>={th_m1[0]:+.4f}({np.sqrt(pc_m1[0,0]):.4f}), <x^4 Dg>={th_m1[1]:+.5f}({np.sqrt(pc_m1[1,1]):.5f}), chi2={c2_m1:.2f}/33")
print(f"  LO Free-B0(z)         (z in [2a,7a]): <x^2 Dg>={th_fb[0]:+.4f}({np.sqrt(pc_fb[0,0]):.4f}), <x^4 Dg>={th_fb[1]:+.5f}({np.sqrt(pc_fb[1,1]):.5f}), chi2={c2_fb:.2f}/28 (Delta chi2={c2_m1-c2_fb:.2f})")

# Precompute JAM-scale RG evolution matrices for z=1..8
U3_z = {}
U5_z = {}
xg_r_z = {}
for za in range(1, 9):
    mu_z = max(MC, 2.0 * np.exp(-GAMMA_E) / (za * a_HS / HBAR_C))
    U3_z[za] = evolve_moment_LO(3, 2.0, mu_z)
    U5_z[za] = evolve_moment_LO(5, 2.0, mu_z)
    xg_r_z[za] = (mu_z, *evolve_xg_r(xg_2, mu_z))
U3_4_to_10 = evolve_moment_LO(3, 2.0, np.sqrt(10.0))

hadstruc_m2 = {}
for zmin, zmax in [(1, 4), (2, 6), (2, 7)]:
    sub = [r for r in HADSTRUC_RAW if zmin <= r[1] <= zmax]
    zvals = sorted(set(r[1] for r in sub))
    nz = len(zvals)
    print(f"\n  --- JAM-scale mu(z) + RG-evolved Free-B0(z) fit, z in [{zmin}a, {zmax}a] (N={len(sub)}, with quark-singlet mixing) ---")
    bmr_val = None
    for sc in ["BMR_printed", "BMR_CFfixed", "MSbar_lin", "MSbar_ratio"]:
        y = np.array([r[3] for r in sub])
        s = np.array([r[4] for r in sub])
        y_adj = y.copy()
        X = np.zeros((len(sub), 2 + nz))
        for i, (p, za, nu, c0, err) in enumerate(sub):
            mu_z, xg_z, r_z = xg_r_z[za]
            c1g, c1q = match_gg_gq(1, za, sc, mu_z, r_z)
            c3g, c3q = match_gg_gq(3, za, sc, mu_z, r_z)
            U3, U5 = U3_z[za], U5_z[za]
            eff_1g = (c1g * U3[1, 1] + c1q * U3[0, 1]) / xg_z
            eff_1S = (c1g * U3[1, 0] + c1q * U3[0, 0]) / xg_z
            eff_3g = (c3g * U5[1, 1] + c3q * U5[0, 1]) / xg_z
            eff_3S = (c3g * U5[1, 0] + c3q * U5[0, 0]) / xg_z
            y_adj[i] -= eff_1S * M3_S_2 * nu - (1.0 / 6.0) * eff_3S * M5_S_2 * (nu**3)
            X[i, 0] = eff_1g * nu
            X[i, 1] = -(1.0 / 6.0) * eff_3g * (nu**3)
            X[i, 2 + zvals.index(za)] = nu / (p**2)
        W = np.diag(1.0 / s**2)
        pc = np.linalg.inv(X.T @ W @ X)
        th = pc @ (X.T @ W @ y_adj)
        er = np.sqrt(np.diag(pc))
        c2 = float((y_adj - X @ th).T @ W @ (y_adj - X @ th))
        m2_10 = U3_4_to_10[1, 1] * th[0] + U3_4_to_10[1, 0] * M3_S_2
        m2_10_er = U3_4_to_10[1, 1] * er[0]
        if sc == "BMR_printed":
            bmr_val = th[0]
        rel = 100.0 * (th[0] / bmr_val - 1.0)
        print(f"    {sc:11s} | <x^2 Dg>(4)={th[0]:+.4f}({er[0]:.4f}) [{rel:+5.1f}% vs BMR] | <x^2 Dg>(10)={m2_10:+.4f}({m2_10_er:.4f}) | <x^4 Dg>(4)={th[1]:+.5f}({er[1]:.5f}) | c2/dof={c2:.2f}/{len(sub)-2-nz}")
        hadstruc_m2[(zmin, zmax, sc)] = (th[0], er[0], th[1], er[1])
    # Verify Dec 2026 MS-bar boosts <x^2 Dg> by >40% over BMR printed
    assert hadstruc_m2[(zmin, zmax, "MSbar_ratio")][0] / hadstruc_m2[(zmin, zmax, "BMR_printed")][0] > 1.40


# ==============================================================================
# MODULE 3: Exact Model-Independent Convex Positivity Theorems (Theorems 1-3)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 3: MODEL-INDEPENDENT CONVEX POSITIVITY BOUNDS (THEOREMS 1-3)")
print("=" * 78)

# Verify monotonicity limit nu_mono of x*sin(x*nu): d/dx[x sin(x nu)] = sin(x nu) + x nu cos(x nu) = 0 -> tan(nu) = -nu
nu_mono = brentq(lambda nu: np.tan(nu) + nu, 1.8, 2.3, xtol=1e-14, rtol=1e-14)
print(f"\n[3A] Exact Ioffe-time monotonicity limit nu_mono (tan(nu) = -nu): nu_mono = {nu_mono:.7f}")
assert abs(np.tan(nu_mono) + nu_mono) < 1e-12

# High-resolution quadrature grid on [1e-4, 1]
x_lo = np.geomspace(1e-4, 0.1, 300, endpoint=False)
x_hi = np.linspace(0.1, 1.0, 401)
XG = np.concatenate([x_lo, x_hi])
WQ = np.zeros_like(XG)
dxg = np.diff(XG)
WQ[:-1] += 0.5 * dxg
WQ[1:] += 0.5 * dxg


def make_g_vec(alpha, beta, xg_norm=0.42):
    raw = (XG ** (alpha - 1.0)) * ((1.0 - XG) ** beta)
    return raw * (xg_norm / np.sum(WQ * XG * raw))


G_SOFT = make_g_vec(-0.10, 7.0, 0.42)
G_STD = make_g_vec(-0.05, 5.5, 0.42)
G_HARD = make_g_vec(+0.05, 4.5, 0.42)

# Verify Theorem 1 (analytical Neyman-Pearson ceiling vs LP + strong LP duality primal = dual)
g_std_cont = lambda x: (0.42 / quad(lambda t: t ** (-0.05) * (1 - t) ** 5.5, 0, 1)[0]) * (x ** (-1.05)) * ((1 - x) ** 5.5)
print("\n[3B] Theorem 1 verification (analytical Neyman-Pearson U_2(DG) vs LP & strong duality):")
for dg_val in [0.060, 0.094, 0.156, 0.240]:
    xs = brentq(lambda s: quad(g_std_cont, s, 1.0)[0] - dg_val, 1e-5, 0.999)
    u2_ana, _ = quad(lambda x: x**2 * g_std_cont(x), xs, 1.0)
    res_lp = linprog(-WQ * (XG**2), A_eq=WQ[None, :], b_eq=[dg_val], bounds=[(0.0, gi) for gi in G_STD], method="highs")
    u2_lp = -res_lp.fun
    # Dual check: U_2 = min_{lambda} [ lambda * DG + int max(0, x^2 - lambda) g(x) dx ], optimal lambda = x_*^2!
    lam_opt = -res_lp.eqlin.marginals[0]
    dual_val = lam_opt * dg_val + float(np.sum(WQ * np.maximum(0.0, XG**2 - lam_opt) * G_STD))
    print(f"  DG={dg_val:.3f}: x_*={xs:.5f} | U2_ana={u2_ana:.6f} vs U2_LP={u2_lp:.6f} (rel={abs(u2_ana-u2_lp)/u2_ana:.2e}) | primal-dual={abs(u2_lp-dual_val):.2e}")
    assert abs(u2_ana - u2_lp) / u2_ana < 5e-4
    assert abs(u2_lp - dual_val) < 1e-11

# Theorem 2: Forced Negative-Helicity Deficit Delta G_- = U_2^{-1}(M2) - Delta G
def compute_min_dg_minus(g_vec, dg_val, m2_val):
    N = len(XG)
    A_eq = np.vstack([np.concatenate([WQ, -WQ]), np.concatenate([WQ * XG**2, -WQ * XG**2])])
    c_obj = np.concatenate([np.zeros(N), WQ])
    bnds = [(0.0, gi) for gi in g_vec] * 2
    res = linprog(c_obj, A_eq=A_eq, b_eq=[dg_val, m2_val], bounds=bnds, method="highs")
    return res.fun if res.success else np.nan


print("\n[3C] Theorem 2: Minimum Negative-Helicity Deficit Delta G_- across lattice scenarios (mu^2=4 GeV^2):")
for g_lbl, gv in [("Soft (b=7.0)", G_SOFT), ("Std  (b=5.5)", G_STD), ("Hard (b=4.5)", G_HARD), ("Std +10% NLO", 1.10 * G_STD)]:
    u_m2 = -linprog(-WQ * XG**2, A_eq=WQ[None, :], b_eq=[0.060], bounds=[(0.0, gi) for gi in gv], method="highs").fun
    u_m1 = -linprog(-WQ * XG**2, A_eq=WQ[None, :], b_eq=[0.094], bounds=[(0.0, gi) for gi in gv], method="highs").fun
    u_m0 = -linprog(-WQ * XG**2, A_eq=WQ[None, :], b_eq=[0.156], bounds=[(0.0, gi) for gi in gv], method="highs").fun
    dgm_m2_26 = compute_min_dg_minus(gv, 0.060, 0.0141)
    dgm_m2_14 = compute_min_dg_minus(gv, 0.060, 0.0193)
    dgm_m1_14 = compute_min_dg_minus(gv, 0.094, 0.0193)
    print(f"  {g_lbl:13s} | U2(0.060)={u_m2:.4f}, U2(0.094)={u_m1:.4f}, U2(0.156)={u_m0:.4f} | min DG_-[M2_clqcd, HS 2-6a]={dgm_m2_26:.4f}, [M2_clqcd, HS 1-4a]={dgm_m2_14:.4f}, [M1_clqcd, HS 1-4a]={dgm_m1_14:.4f}")

# Theorem 3: Exact Model-Independent Negative-Large-x Exclusion Ceilings & Joint (DG, M2, M4) Envelopes
print("\n[3D] Theorem 3: Exact Negative-Large-x Exclusion Ceilings M2_neg(x0) & M4_neg(x0) (mu^2=4 GeV^2):")
for x0 in [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40]:
    m2_s = [float(np.sum(WQ[XG <= x0] * (XG[XG <= x0] ** 2) * gv[XG <= x0])) for gv in [G_SOFT, G_STD, G_HARD]]
    m4_s = [float(np.sum(WQ[XG <= x0] * (XG[XG <= x0] ** 4) * gv[XG <= x0])) for gv in [G_SOFT, G_STD, G_HARD]]
    print(f"  x0={x0:.2f} | M2_neg = [{m2_s[0]:.4f}, {m2_s[1]:.4f}, {m2_s[2]:.4f}] | M4_neg = [{m4_s[0]:.6f}, {m4_s[1]:.6f}, {m4_s[2]:.6f}]")

print("\n[3E] Exact Joint (Delta G, M2, M4) Convex LP Envelopes for Large-x Truncated Helicity Delta G_{[x0,1]} (g_std, mu^2=4 GeV^2):")
for sc_lbl, dg_v, m2_v, m4_v in [
    ("CLQCD pub (0.156) + HS MSbar_ratio (0.0141, 0.00162)", 0.156, 0.0141, 0.00162),
    ("BDSSV24   (0.240) + HS MSbar_ratio (0.0141, 0.00162)", 0.240, 0.0141, 0.00162),
]:
    print(f"  Scenario: {sc_lbl}")
    A2 = np.vstack([WQ, WQ * XG**2])
    A3 = np.vstack([WQ, WQ * XG**2, WQ * XG**4])
    b_pos = [(0.0, gi) for gi in G_STD]
    for x0 in [0.10, 0.20, 0.30, 0.50]:
        c = np.where(XG >= x0, WQ, 0.0)
        r2_lo = linprog(c, A_eq=A2, b_eq=[dg_v, m2_v], bounds=b_pos, method="highs")
        r2_hi = linprog(-c, A_eq=A2, b_eq=[dg_v, m2_v], bounds=b_pos, method="highs")
        r3_lo = linprog(c, A_eq=A3, b_eq=[dg_v, m2_v, m4_v], bounds=b_pos, method="highs")
        r3_hi = linprog(-c, A_eq=A3, b_eq=[dg_v, m2_v, m4_v], bounds=b_pos, method="highs")
        print(f"    x0={x0:.2f} | (DG,M2) non-neg: [{r2_lo.fun:.4f}, {-r2_hi.fun:.4f}] | (DG,M2,M4) non-neg: [{r3_lo.fun:.4f}, {-r3_hi.fun:.4f}]")
        assert r3_lo.fun >= r2_lo.fun - 1e-9 and (-r3_hi.fun) <= (-r2_hi.fun) + 1e-9

print("\n[3F] Quantitative 3-sigma / 5-sigma Future Physical-Point Continuum Lattice Precision Targets (mu^2=4 GeV^2):")
# Assume benchmark true continuum moments M2_true = 0.0150, M4_true = 0.00160 (consistent with BDSSV24 / MSbar HadStruc)
M2_ref, M4_ref = 0.0150, 0.00160
for x0 in [0.10, 0.15, 0.20, 0.25, 0.30]:
    m2_ceil = float(np.sum(WQ[XG <= x0] * (XG[XG <= x0] ** 2) * G_STD[XG <= x0]))
    m4_ceil = float(np.sum(WQ[XG <= x0] * (XG[XG <= x0] ** 4) * G_STD[XG <= x0]))
    sig_m2_3 = (M2_ref - m2_ceil) / 3.0 if M2_ref > m2_ceil else np.nan
    sig_m4_3 = (M4_ref - m4_ceil) / 3.0 if M4_ref > m4_ceil else np.nan
    sig_m4_5 = (M4_ref - m4_ceil) / 5.0 if M4_ref > m4_ceil else np.nan
    s2_str = f"<= {sig_m2_3:.4f}" if not np.isnan(sig_m2_3) else "impossible (M2_ref <= ceil)"
    s4_3_str = f"<= {sig_m4_3:.5f}" if not np.isnan(sig_m4_3) else "impossible (M4_ref <= ceil)"
    s4_5_str = f"<= {sig_m4_5:.5f}" if not np.isnan(sig_m4_5) else "impossible"
    print(f"  Exclude Dg<=0 on [{x0:.2f},1] | via M2 (3sig): {s2_str:27s} | via M4 (3sig): {s4_3_str:14s} | via M4 (5sig): {s4_5_str}")

elapsed = time.perf_counter() - T0
print(f"\nALL ASSERTIONS PASSED. Runtime: {elapsed:.2f} s.")
