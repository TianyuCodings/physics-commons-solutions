#!/usr/bin/env python3
"""
verify.py — Self-contained, deterministic offline verification of all analytical
theorems, empirical analyses, multi-model fixed-background/counterfactual
decompositions, maternal-input length-dependence sensitivity sweeps,
order-dependent and symmetric (Shapley + interaction) attributions,
embryo-clustered pair-rule inference, complete 7-mutant Lyapunov audits,
and #9890 forensic audits for Physics Commons problem PC-001156
(Mechanism of precise gap-gene scaling in early Drosophila embryos).

Dependencies: Python 3 standard library + numpy + scipy ONLY (no C compiler, no network).
Runtime: ~2.5-3 minutes on a single CPU core.
"""
from itertools import permutations
import json
import os
from pathlib import Path
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import fsolve
from scipy.spatial import cKDTree
from scipy.special import digamma
from scipy.stats import kendalltau, levene, linregress, norm, rankdata, spearmanr

t_start = time.time()
HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"


# =============================================================================
# SHARED INFORMATION-THEORETIC ESTIMATORS
# =============================================================================
def adaptive_bins(L, nL):
    s = np.sort(L)
    cuts = s[np.ceil(np.arange(1, nL + 1) * len(L) / nL).astype(int) - 1]
    qL = np.zeros(len(L), dtype=int)
    for b in range(1, nL):
        qL[(L > cuts[b - 1]) & (L <= cuts[b])] = b
    return qL


def wishart_bias(n, d):
    if n <= d:
        return np.nan
    return (0.5 / np.log(2.0)) * (
        np.sum(digamma(0.5 * (n - np.arange(1, d + 1)))) - d * np.log(0.5 * n)
    )


def normal_scores(X):
    N, Nx, d = X.shape
    Z = np.full_like(X, np.nan, dtype=np.float64)
    for j in range(Nx):
        for g in range(d):
            v = X[:, j, g]
            if np.all(np.isfinite(v)):
                Z[:, j, g] = norm.ppf(rankdata(v, method="average") / (N + 1.0))
    return Z


def wbc_decomp(X, L, nL=5, copula=False):
    Xf_in = normal_scores(X) if copula else X.astype(np.float64)
    N, _, d = Xf_in.shape
    cols = np.all(np.isfinite(Xf_in), axis=(0, 2))
    Xf = Xf_in[:, cols, :]
    M = Xf.shape[1]
    qL = adaptive_bins(L, nL)
    mu = Xf.mean(0)
    Xc = Xf - mu[None, :, :]
    Ca = np.einsum("nmi,nmj->mij", Xc, Xc) / N
    Cw = np.zeros((M, d, d))
    Cm = np.zeros((M, d, d))
    ldq = np.zeros(M)
    nq, pq = [], []
    for q in range(nL):
        mq = qL == q
        nqi = int(mq.sum())
        pqi = nqi / N
        nq.append(nqi)
        pq.append(pqi)
        Xq = Xf[mq]
        muq = Xq.mean(0)
        Xqc = Xq - muq[None, :, :]
        Cq = np.einsum("nmi,nmj->mij", Xqc, Xqc) / nqi
        Cw += pqi * Cq
        dm_q = muq - mu
        Cm += pqi * np.einsum("mi,mj->mij", dm_q, dm_q)
        _, ld = np.linalg.slogdet(Cq + 1e-15 * np.eye(d)[None, :, :])
        ldq += pqi * 0.5 * ld / np.log(2.0)
    assert np.allclose(Ca, Cw + Cm, atol=1e-10), "Law of total covariance failed"
    _, la = np.linalg.slogdet(Ca + 1e-15 * np.eye(d)[None, :, :])
    _, lw = np.linalg.slogdet(Cw + 1e-15 * np.eye(d)[None, :, :])
    ba = wishart_bias(N, d)
    bq = np.array([wishart_bias(n, d) for n in nq])
    pqa = np.array(pq)
    bw = (0.5 / np.log(2.0)) * (
        np.sum(digamma(0.5 * (N - nL + 1 - np.arange(1, d + 1)))) - d * np.log(0.5 * N)
    )
    dm = float(np.mean(0.5 * (la - lw) / np.log(2.0) - (ba - bw)))
    dv = float(np.mean(0.5 * lw / np.log(2.0) - ldq - (bw - np.sum(pqa * bq))))
    return dict(tot=dm + dv, mean=dm, var=dv)


def slepian_bangs_empirical(X, L):
    cols = np.all(np.isfinite(X), axis=(0, 2))
    Xf = X[:, cols, :].astype(np.float64)
    N, M, d = Xf.shape
    dlnL = np.log(L) - np.mean(np.log(L))
    var_lnL = float(np.mean(dlnL**2))
    Xc = Xf - Xf.mean(0)[None, :, :]
    s = np.einsum("n,nmd->md", dlnL, Xc) / (N * var_lnL)
    R = Xc - np.einsum("n,md->nmd", dlnL, s)
    Sig0 = np.einsum("nmi,nmj->mij", R, R) / (N - 2)
    Q = np.einsum("n,nmi,nmj->mij", dlnL, R, R) / (N * var_lnL)
    Fm, Fv = np.zeros(M), np.zeros(M)
    for m in range(M):
        Si_inv = np.linalg.inv(Sig0[m] + 1e-12 * np.eye(d))
        Fm[m] = float(s[m] @ Si_inv @ s[m])
        A = Si_inv @ Q[m]
        Fv[m] = 0.5 * float(np.trace(A @ A))
    pref = var_lnL / (2.0 * np.log(2.0))
    bias_m = (d / N) / (2.0 * np.log(2.0))
    bias_v = (0.5 * d * (d + 1) / N) / (2.0 * np.log(2.0))
    return dict(
        mean_bc=float(pref * np.mean(Fm) - bias_m),
        var_bc=float(pref * np.mean(Fv) - bias_v),
        tot_bc=float(pref * np.mean(Fm + Fv) - bias_m - bias_v),
    )


def ksg_profile(X, L, k=10):
    cols = np.all(np.isfinite(X), axis=(0, 2))
    Xf = X[:, cols, :].astype(np.float64)
    N = len(L)
    rng = np.random.default_rng(0)
    ys = ((L - L.mean()) / L.std())[:, None] + 1e-10 * rng.standard_normal((N, 1))
    y1 = ys[:, 0]
    y_s = np.sort(y1)
    vals = []
    for i in range(Xf.shape[1]):
        Xi = Xf[:, i, :]
        Xs = (Xi - Xi.mean(0)) / (Xi.std(0) + 1e-12) + 1e-10 * rng.standard_normal(Xi.shape)
        Z = np.hstack([Xs, ys])
        eps = cKDTree(Z).query(Z, k=k + 1, p=np.inf)[0][:, -1] - 1e-15
        ny = (
            np.searchsorted(y_s, y1 + eps, side="right")
            - np.searchsorted(y_s, y1 - eps, side="left")
            - 1
        )
        if Xs.shape[1] == 1:
            x1 = Xs[:, 0]
            x_s = np.sort(x1)
            nx = (
                np.searchsorted(x_s, x1 + eps, side="right")
                - np.searchsorted(x_s, x1 - eps, side="left")
                - 1
            )
        else:
            diff = np.abs(Xs[:, None, :] - Xs[None, :, :]).max(axis=2)
            nx = (diff <= eps[:, None]).sum(axis=1) - 1
        vals.append((digamma(k) + digamma(N) - np.mean(digamma(nx + 1) + digamma(ny + 1))) / np.log(2.0))
    return float(np.mean(vals))


def factorial_2x2(v00, v10, v01, v11):
    """Exact 2x2 order-dependent, baseline-factorial+interaction, and Shapley log-attribution."""
    fA_0 = v10 / v00          # factor A with B=0
    fA_1 = v11 / v01          # factor A with B=1
    fB_0 = v01 / v00          # factor B with A=0
    fB_1 = v11 / v10          # factor B with A=1
    tot = v11 / v00
    inter = (v11 * v00) / (v10 * v01)
    phi_A = 0.5 * (np.log(fA_0) + np.log(fA_1))
    phi_B = 0.5 * (np.log(fB_0) + np.log(fB_1))
    dln_tot = np.log(tot)
    assert abs((phi_A + phi_B) - dln_tot) < 1e-13
    assert abs((fA_0 * fB_0 * inter) - tot) < 1e-13
    return dict(
        tot=tot, fA_0=fA_0, fA_1=fA_1, fB_0=fB_0, fB_1=fB_1,
        inter=inter, shap_A=float(np.exp(phi_A)), shap_B=float(np.exp(phi_B)),
        share_A=float(100.0 * phi_A / dln_tot), share_B=float(100.0 * phi_B / dln_tot),
        share_int=float(100.0 * np.log(inter) / dln_tot),
    )


# =============================================================================
# SECTION 1: EXACT THEOREMS 1, COROLLARY 1B, AND THEOREM 4 (VAKULENKO KINKS)
# =============================================================================
print("=" * 76)
print("SECTION 1: EXACT ANALYTICAL THEOREMS (THEOREM 1, COR 1B, THEOREM 4)")
print("=" * 76)

rng_th = np.random.default_rng(2026)
d = 4
A_th = rng_th.standard_normal((d, d))
Sig0_th = A_th @ A_th.T + 2.0 * np.eye(d)
s_th = np.array([0.8, -0.5, 1.1, -0.4])
B_th = rng_th.standard_normal((d, d))
Q_th = 0.4 * (B_th + B_th.T)
C_th = rng_th.standard_normal((d, d))
R_th = 1.5 * (C_th @ C_th.T)
Sig0_inv = np.linalg.inv(Sig0_th)
C_m_sb = float(s_th @ Sig0_inv @ s_th) / (2.0 * np.log(2.0))
C_v_sb = float(np.trace((Sig0_inv @ Q_th) @ (Sig0_inv @ Q_th))) / (4.0 * np.log(2.0))

gh_x, gh_w = np.polynomial.hermite.hermgauss(41)
z_pts = np.sqrt(2.0) * gh_x
w_pts = gh_w / np.sqrt(np.pi)
errs_m4, errs_v4 = [], []
for sig in [0.10, 0.05, 0.025, 0.0125]:
    Sig_bar = np.zeros((d, d))
    mu_bar = np.zeros(d)
    mus = []
    E_ld = 0.0
    for z, w in zip(z_pts, w_pts):
        dl = sig * z
        mu_l = s_th * dl + 0.3 * np.array([0.2, -0.1, 0.3, 0.1]) * dl**2
        Sig_l = Sig0_th + Q_th * dl + 0.5 * R_th * dl**2
        Sig_bar += w * Sig_l
        mu_bar += w * mu_l
        mus.append((w, mu_l))
        E_ld += w * np.linalg.slogdet(Sig_l)[1]
    Sig_mean = sum(w * np.outer(m - mu_bar, m - mu_bar) for w, m in mus)
    dI_m_ex = 0.5 * (np.linalg.slogdet(Sig_bar + Sig_mean)[1] - np.linalg.slogdet(Sig_bar)[1]) / np.log(2.0)
    dI_v_ex = 0.5 * (np.linalg.slogdet(Sig_bar)[1] - E_ld) / np.log(2.0)
    em4 = abs(dI_m_ex - C_m_sb * sig**2) / sig**4
    ev4 = abs(dI_v_ex - C_v_sb * sig**2) / sig**4
    errs_m4.append(em4)
    errs_v4.append(ev4)
    print(f"  Thm 1 (sig={sig:.4f}): dI_m={dI_m_ex:.8f} (SB={C_m_sb*sig**2:.8f}, err/sig^4={em4:.4f}) | "
          f"dI_v={dI_v_ex:.8f} (SB={C_v_sb*sig**2:.8f}, err/sig^4={ev4:.4f})")
assert abs(errs_m4[-1] - errs_m4[-2]) / errs_m4[-1] < 0.01, "Thm 1 mean O(sig^4) scaling failed"
assert abs(errs_v4[-1] - errs_v4[-2]) / errs_v4[-1] < 0.01, "Thm 1 var O(sig^4) scaling failed"

# Corollary 1B: Exact Log-Normal Redistribution Identity Delta I_var^raw / Delta I_mean^raw = 2 CV^2
sig_lnL_ref = 0.0374
for cv, r_val in [(0.27, 2.5), (0.35, 3.0), (0.40, 3.2)]:
    s0sq = np.log(1.0 + cv**2)
    dI_m_raw = (sig_lnL_ref**2 / (2.0 * np.log(2.0))) * (r_val**2 / (np.exp(s0sq) - 1.0))
    dI_v_raw = (sig_lnL_ref**2 / (4.0 * np.log(2.0))) * (2.0 * r_val) ** 2
    assert abs(dI_v_raw / dI_m_raw - 2.0 * cv**2) < 1e-14
print("  Cor 1B verified to <1e-14: dI_var^raw / dI_mean^raw == 2*CV^2 (exact)")

# Theorem 4: Closed-Form Stochastic Vakulenko Alternating-Cushions Law
print("  Thm 4 (Stochastic Vakulenko Alternating Cushions at S_rho=0):")
vak_checks = [(0.15, 6.0), (0.30, 4.5), (0.30, 6.0)]
for rho_a, L_t in vak_checks:
    rho_s = float(fsolve(lambda r: (1 - r) * rho_a * np.exp(-L_t * (1 - r)) - r * np.exp(-L_t * r), 0.7)[0])
    h_t = float(np.exp(-L_t * rho_s) - rho_a * np.exp(-L_t * (1 - rho_s)))
    eps = 1e-6

    def solve_rv(Lt_v):
        r = float(fsolve(lambda rr: rho_a * np.exp(-Lt_v * (1 - rr)) + h_t - np.exp(-Lt_v * rr), rho_s, xtol=1e-13)[0])
        kw = rho_a * np.exp(-Lt_v * (1 - r)) + np.exp(-Lt_v * r)
        return r, 1.0 / (Lt_v**2 * kw)

    rp, vp = solve_rv(L_t * np.exp(eps))
    rm, vm = solve_rv(L_t * np.exp(-eps))
    S_fd = (rp - rm) / (2 * eps)
    q_fd = (np.log(vp) - np.log(vm)) / (2 * eps)
    q_ex = 2.0 * (L_t * rho_s * (1.0 - rho_s) - 1.0)
    dI_v_vak = (0.038**2 / (4.0 * np.log(2.0))) * q_ex**2
    assert abs(S_fd) < 1e-8 and abs(q_ex - q_fd) < 1e-9
    print(f"    rho_a={rho_a:.2f}, L_tilde={L_t:.1f}, rho*={rho_s:.4f}: S_fd={S_fd:+.2e}, "
          f"q_exact={q_ex:+.6f}, err={abs(q_ex-q_fd):.2e}, dI_var={dI_v_vak:.6f} bits")
L_crit = float(fsolve(lambda Lt: 2.0 * (Lt * float(fsolve(lambda r: (1-r)*0.30*np.exp(-Lt*(1-r)) - r*np.exp(-Lt*r), 0.7)[0])
                                        * (1.0 - float(fsolve(lambda r: (1-r)*0.30*np.exp(-Lt*(1-r)) - r*np.exp(-Lt*r), 0.7)[0])) - 1.0), 5.1)[0])
rho_crit = float(fsolve(lambda r: (1-r)*0.30*np.exp(-L_crit*(1-r)) - r*np.exp(-L_crit*r), 0.7)[0])
print(f"    Exact variance-invariant critical point (rho_a=0.30): L_tilde*={L_crit:.4f}, rho*={rho_crit:.4f}, L_t*rho*(1-rho)={L_crit*rho_crit*(1-rho_crit):.6f}")
assert abs(L_crit * rho_crit * (1 - rho_crit) - 1.0) < 1e-8


# =============================================================================
# SECTION 2: FOUR EMPIRICAL ANALYSES (NIKOLIC 2024 + PETKOVA 2019)
# =============================================================================
print("\n" + "=" * 76)
print("SECTION 2: EMPIRICAL ANALYSES ON PRIMARY DROSOPHILA DATASETS")
print("=" * 76)

nik = np.load(os.path.join(DATA_DIR, "nikolic_2024_empirical.npz"))
pet = np.load(os.path.join(DATA_DIR, "petkova_2019_cube.npz"))

# --- 2A. Live Bicoid (N=582): amplitude scaling, zero crossing, variance scaling & Cor 1B ---
L_b = nik["L_bcd"].astype(np.float64)
P_b = nik["P_bcd"].astype(np.float64)
xs_b = nik["xs_bcd"].astype(np.float64)
mb = P_b.mean(0)
P_bn = (P_b - mb.min()) / (mb.max() - mb.min())
dlnL_b = np.log(L_b) - np.mean(np.log(L_b))
sig_lnL_b = float(np.std(dlnL_b, ddof=1))

mf_b = (xs_b >= 0.15) & (xs_b <= 0.55)
A_emp, lam_emp = [], []
for e in range(len(L_b)):
    y = P_bn[e, mf_b]
    ok = y > 0.02
    p = np.polyfit(xs_b[mf_b][ok] * L_b[e], np.log(y[ok]), 1)
    lam_emp.append(-1.0 / p[0])
    A_emp.append(np.exp(p[1]))
A_emp, lam_emp = np.array(A_emp), np.array(lam_emp)
lr_lam = linregress(np.log(L_b), np.log(lam_emp))
lr_A = linregress(np.log(L_b), np.log(A_emp))

mu_b = P_bn.mean(0)
s_b = (dlnL_b @ (P_bn - mu_b[None, :])) / (dlnL_b @ dlnL_b)
res_b = P_bn - mu_b[None, :] - np.outer(dlnL_b, s_b)
var0_b = np.mean(res_b**2, axis=0)
q_b = (dlnL_b @ (res_b**2 - var0_b[None, :])) / (dlnL_b @ dlnL_b)
m_q = (xs_b >= 0.15) & (xs_b <= 0.65)
r_qb = float(np.corrcoef(q_b[m_q], (xs_b * np.gradient(var0_b, xs_b))[m_q])[0, 1])
x_star = np.nan
for k in range(len(xs_b) - 1):
    if xs_b[k] <= 0.40 and s_b[k] * s_b[k + 1] <= 0:
        x_star = float(xs_b[k] - s_b[k] / (s_b[k + 1] - s_b[k]) * (xs_b[k + 1] - xs_b[k]))
        break

print(f"\n[2A] Live Bcd (N={len(L_b)}, L={L_b.mean():.2f} um, SD(lnL)={sig_lnL_b:.4f}):")
print(f"  dln(lam)/dlnL = {lr_lam.slope:+.3f}±{lr_lam.stderr:.3f} (p={lr_lam.pvalue:.2e}) | "
      f"dln(A)/dlnL = {lr_A.slope:+.3f}±{lr_A.stderr:.3f} (p={lr_A.pvalue:.2e})")
print(f"  Zero-crossing s_Bcd(x_s*)=0 at x_s*={x_star:.4f} EL | r(Q_bcd, xs*dvar/dxs)={r_qb:.3f}")
assert lr_A.pvalue < 0.01 and r_qb > 0.94

P_core = np.maximum(P_bn[:, m_q], 1e-4)
for lbl, arr_c in [
    ("Raw Bcd [0.15,0.65]", P_core[:, :, None]),
    ("Log Bcd [0.15,0.65]", np.log(P_core)[:, :, None]),
    ("Cop Bcd [0.15,0.65]", normal_scores(P_core[:, :, None])),
]:
    w = wbc_decomp(arr_c, L_b, nL=5, copula=False)
    sb = slepian_bangs_empirical(arr_c, L_b)
    ks = ksg_profile(arr_c, L_b, k=10)
    print(f"  {lbl:20s}: WBC(tot={w['tot']:+.4f}, M={w['mean']:+.4f}, V={w['var']:+.4f}) | "
          f"SB_bc(M={sb['mean_bc']:+.4f}, V={sb['var_bc']:+.4f}) | KSG10={ks:+.4f}")

# --- 2B. Dynamic nc14 Zero-Mode Emergence (Nikolic N=609 FWL + Petkova wt_time_series N=292) ---
print("\n[2B] Dynamic nc14 Emergence of Cross-Regulatory Zero Mode (2 Independent Datasets):")
L6 = nik["L_gap609"].astype(np.float64)
age6 = nik["age_gap609"].astype(np.float64)
sess6 = nik["sess_gap609"].astype(int)
G6 = nik["G609"].astype(np.float64)
xs90 = nik["xs_gap"].astype(np.float64)
L301 = nik["L_gap301"].astype(np.float64)
a301 = nik["age_gap301"].astype(np.float64)
kept_sess = sorted(set(int(sess6[np.argmin(np.abs(L6 - l0) + np.abs(age6 - a0))]) for l0, a0 in zip(L301, a301)))
m_clean = np.isin(sess6, kept_sess)
Gc = G6[m_clean].copy()
Lc, ac, sc = L6[m_clean], age6[m_clean], sess6[m_clean]
m_kni_bad = (xs90 >= 0.155) & (xs90 <= 0.445)
Gc[:, m_kni_bad, 2] = np.nan
for g in range(4):
    vc = np.any(np.isfinite(Gc[:, :, g]), axis=0)
    mg = np.nanmean(Gc[:, vc, g], axis=0)
    Gc[:, vc, g] = (Gc[:, vc, g] - np.nanmin(mg)) / (np.nanmax(mg) - np.nanmin(mg))


def fwl_resid(Y, ag, ss):
    u_s = np.unique(ss)
    cols = [np.ones(len(ag)), ag - ag.mean(), (ag - ag.mean()) ** 2]
    for s in u_s[1:]:
        cols.append((ss == s).astype(float))
    X = np.column_stack(cols)
    return Y - X @ np.linalg.lstsq(X, Y, rcond=None)[0]


def find_b(p, xs, x0, x1, direc):
    m = (xs >= x0) & (xs <= x1)
    pp, xx = p[m], xs[m]
    if pp.max() - pp.min() < 0.15:
        return np.nan
    pn = (pp - pp.min()) / (pp.max() - pp.min())
    for k in range(len(pn) - 1):
        if direc == "down" and pn[k] >= 0.5 and pn[k + 1] < 0.5:
            return float(xx[k] + (0.5 - pn[k]) / (pn[k + 1] - pn[k]) * (xx[k + 1] - xx[k]))
        if direc == "up" and pn[k] <= 0.5 and pn[k + 1] > 0.5:
            return float(xx[k] + (0.5 - pn[k]) / (pn[k + 1] - pn[k]) * (xx[k + 1] - xx[k]))
    return np.nan


emp_b_specs = [
    ("Hb_ap", 0, 0.35, 0.58, "down"), ("Kr_a", 3, 0.35, 0.52, "up"),
    ("Kr_p", 3, 0.48, 0.68, "down"), ("Kni_a", 2, 0.50, 0.65, "up"),
    ("Kni_p", 2, 0.60, 0.78, "down"), ("Gt_pa", 1, 0.58, 0.76, "up"),
    ("Gt_pp", 1, 0.72, 0.88, "down"), ("Hb_pa", 0, 0.72, 0.88, "up"),
]
mp4 = (xs90 >= 0.455) & (xs90 <= 0.945)
xsp = xs90[mp4]
rng_boot = np.random.default_rng(2026)
win_boots = {}
for wname, lo, hi in [("Early [25,36)", 25, 36), ("Mid   [36,42)", 36, 42), ("Late  [42,56)", 42, 56)]:
    mw = (ac >= lo) & (ac < hi)
    Gw, Lw, aw, sw = Gc[mw], Lc[mw], ac[mw], sc[mw]
    Lw_r = fwl_resid(Lw[:, None], aw, sw)[:, 0] + Lw.mean()
    Gw_r = Gw.copy()
    for g in range(4):
        vc = np.all(np.isfinite(Gw[:, :, g]), axis=0)
        Gw_r[:, vc, g] = fwl_resid(Gw[:, vc, g], aw, sw) + Gw[:, vc, g].mean(0)[None, :]
    S_l = []
    for _, gi, x0, x1, dr in emp_b_specs:
        xb = np.array([find_b(Gw[e, :, gi], xs90, x0, x1, dr) for e in range(len(Lw))])
        ok = np.isfinite(xb)
        xb_r = fwl_resid(xb[ok, None], aw[ok], sw[ok])[:, 0]
        dl_r = fwl_resid(np.log(Lw[ok])[:, None], aw[ok], sw[ok])[:, 0]
        S_l.append(float(np.dot(dl_r, xb_r) / np.dot(dl_r, dl_r)))
    rms_S = float(np.sqrt(np.mean(np.array(S_l) ** 2)))

    def zm_calc(Xp):
        mu = Xp.mean(0)
        dmu = np.gradient(mu, xsp, axis=0)
        Xf = (Xp - mu[None, :, :]).reshape(len(Xp), -1)
        Cf = (Xf.T @ Xf) / len(Xp)
        u_sc_raw = (xsp[:, None] * dmu).ravel()
        n_sc = np.linalg.norm(u_sc_raw)
        u_sc = u_sc_raw / n_sc
        ev = np.linalg.eigvalsh(Cf)[::-1]
        return float(100.0 * (u_sc @ Cf @ u_sc) / ev.sum()), float(100.0 * np.sqrt(u_sc @ Cf @ u_sc) / n_sc)

    Xp = Gw_r[:, mp4, :]
    vsc, sd_sc = zm_calc(Xp)
    bv = [zm_calc(Xp[rng_boot.integers(0, len(Xp), len(Xp))])[0] for _ in range(500)]
    win_boots[wname] = np.array(bv)
    ci_l, ci_h = np.percentile(bv, [2.5, 97.5])
    r4c = wbc_decomp(Gw_r, Lw_r, nL=4, copula=True)
    print(f"  Nikolic FWL {wname} (N={mw.sum():3d}, med={np.median(aw):4.1f}m): rms|S|={rms_S:.4f} | "
          f"CopWBC={r4c['tot']:+.4f} (M={r4c['mean']:+.4f},V={r4c['var']:+.4f}) | "
          f"xs*g' var%={vsc:.1f}% [{ci_l:.1f},{ci_h:.1f}] | SD_sc={sd_sc:.2f}%EL")

p_zm = float(np.mean(win_boots["Late  [42,56)"] <= win_boots["Early [25,36)"]))
print(f"  Bootstrap one-sided p (Late > Early xs*g' var%) = {p_zm:.4f}")
assert p_zm < 0.01

# Independent Petkova wt_time_series (N=292, 3-59 min)
xs100 = pet["xs100"].astype(np.float64)
Gts = pet["wt_ts_G"].astype(np.float64)
ats = pet["wt_ts_age"].astype(np.float64)
m10 = (xs100 >= 0.10) & (xs100 <= 0.90)
m45 = (xs100 >= 0.45) & (xs100 <= 0.95)
xsp100 = xs100[m45]
mlate = (ats >= 40) & (ats <= 50)
gmin_ts = np.array([Gts[mlate][:, m10, g].mean(0).min() for g in range(4)])
grng_ts = np.array([Gts[mlate][:, m10, g].mean(0).max() - gmin_ts[g] for g in range(4)])
Gts_n = (Gts - gmin_ts[None, None, :]) / grng_ts[None, None, :]
ts_var_pcts = []
for lo, hi in [(5, 20), (20, 32), (32, 42), (42, 58)]:
    m = (ats >= lo) & (ats < hi)
    Xp = Gts_n[m][:, m45, :]
    aw = ats[m]
    mu = Xp.mean(0)
    dmu = np.gradient(mu, xsp100, axis=0)
    Xa = np.column_stack([np.ones(m.sum()), aw - aw.mean()])
    Xf = (Xp - mu[None, :, :]).reshape(m.sum(), -1)
    Xf = Xf - Xa @ np.linalg.lstsq(Xa, Xf, rcond=None)[0]
    Cf = (Xf.T @ Xf) / (m.sum() - 2)
    u_sc = (xsp100[:, None] * dmu).ravel()
    u_sc /= np.linalg.norm(u_sc)
    ev, evec = np.linalg.eigh(Cf)
    o = np.argsort(ev)[::-1]
    ev, evec = ev[o], evec[:, o]
    vp = float(100.0 * (u_sc @ Cf @ u_sc) / ev.sum())
    ts_var_pcts.append(vp)
    print(f"  Petkova TS [{lo:2d},{hi:2d})m (N={m.sum():2d}): |g'|={np.linalg.norm(dmu):5.1f} | "
          f"xs*g' var%={vp:5.1f}% | |cos(PC1,2)|=({abs(u_sc@evec[:,0]):.2f},{abs(u_sc@evec[:,1]):.2f})")
assert ts_var_pcts[2] > 3.0 * ts_var_pcts[0], "Zero-mode jump across nc14 failed"

# --- 2C. Downstream Cascade: Live Cephalic Furrow (N=262) & 21 Pair-Rule Stripes ---
print("\n[2C] Downstream Cascade: Live Cephalic Furrow & 21 Pair-Rule Stripes (Eve, Prd, Run):")
CF, L_CF = nik["CF"].astype(np.float64), nik["L_CF"].astype(np.float64)
ok_cf = np.isfinite(CF) & np.isfinite(L_CF)
lr_cf = linregress(np.log(L_CF[ok_cf]) - np.mean(np.log(L_CF[ok_cf])), CF[ok_cf])
print(f"  Live CF (N={ok_cf.sum()}): xi={CF[ok_cf].mean():.4f}±{CF[ok_cf].std():.4f} | "
      f"S_CF={lr_cf.slope:+.4f}±{lr_cf.stderr:.4f} (t={lr_cf.slope/lr_cf.stderr:+.2f}, p={lr_cf.pvalue:.2e})")
assert lr_cf.slope < -0.05 and lr_cf.pvalue < 1e-3

xs1000 = np.linspace(0.0005, 0.9995, 1000)
pool_23 = []
gene_23 = {}
gene_keys = {}
for gname in ["Eve", "Prd", "Run"]:
    P1000 = nik[f"{gname}_P"].astype(np.float64)
    am = nik[f"{gname}_age"].astype(np.float64)
    Lm = nik[f"{gname}_L"].astype(np.float64)
    gene_keys[gname] = [(float(l), float(a)) for l, a in zip(Lm, am)]
    dlnL = np.log(Lm) - np.mean(np.log(Lm))
    sm = np.convolve(P1000.mean(0), np.ones(15) / 15.0, mode="same")
    cands = [i for i in range(250, 880) if sm[i] > sm[i - 1] and sm[i] >= sm[i + 1] and sm[i] > 0.25 * sm[250:880].max()]
    peaks = []
    for c in sorted(cands, key=lambda idx: -sm[idx]):
        if all(abs(c - p) >= 45 for p in peaks):
            peaks.append(c)
    peaks = sorted(peaks[:7])
    X = np.column_stack([np.ones(len(am)), am - 45.0, dlnL])
    XtX_inv = np.linalg.inv(X.T @ X)
    S_vec, SE_vec, mean_p, v_str = [], [], [], []
    y23_list, res23_list = [], []
    for si, pk in enumerate(peaks):
        pos = []
        for e in range(len(am)):
            s_e = np.convolve(P1000[e], np.ones(11) / 11.0, mode="same")
            im = max(0, pk - 30) + int(np.argmax(s_e[max(0, pk - 30) : min(1000, pk + 30)]))
            y0, y1, y2 = s_e[im - 1], s_e[im], s_e[im + 1]
            den = y0 - 2 * y1 + y2
            pos.append(xs1000[im] + np.clip(0.5 * (y0 - y2) / den if abs(den) > 1e-12 else 0.0, -0.5, 0.5) * 0.001)
        y = np.array(pos)
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        res = y - X @ beta
        se = np.sqrt(np.diag((np.sum(res**2) / (len(y) - 3)) * XtX_inv))
        mean_p.append(float(beta[0]))
        v_str.append(float(beta[1]))
        S_vec.append(float(beta[2]))
        SE_vec.append(float(se[2]))
        if si in (1, 2):
            pool_23.append((float(beta[2]), float(se[2])))
            y23_list.append(y)
            res23_list.append(res)
    Y23 = np.column_stack(y23_list)
    E23 = np.column_stack(res23_list)
    r23 = float(np.corrcoef(E23[:, 0], E23[:, 1])[0, 1])
    Sig_e23 = (E23.T @ E23) / (len(am) - 3)
    Cov_ols23 = Sig_e23 * XtX_inv[2, 2]
    h_slope = XtX_inv[2, :] @ X.T
    dof_hc1 = len(am) / (len(am) - 3)
    Cov_hc123 = dof_hc1 * (E23 * h_slope[:, None]).T @ (E23 * h_slope[:, None])
    ybar23 = 0.5 * (Y23[:, 0] + Y23[:, 1])
    bbar23 = np.linalg.lstsq(X, ybar23, rcond=None)[0]
    rbar23 = ybar23 - X @ bbar23
    sebar23_ols = float(np.sqrt((np.sum(rbar23**2) / (len(am) - 3)) * XtX_inv[2, 2]))
    sebar23_hc1 = float(np.sqrt(dof_hc1 * np.sum((rbar23 * h_slope) ** 2)))
    gene_23[gname] = dict(
        N=len(am), am=am, Lm=Lm, Y23=Y23, E23=E23, h_slope=h_slope, r23=r23,
        Cov_ols=Cov_ols23, Cov_hc1=Cov_hc123,
        Sbar=float(bbar23[2]), SEbar_ols=sebar23_ols, SEbar_hc1=sebar23_hc1, rbar=rbar23,
    )
    v_grid = np.interp(xs1000, mean_p, v_str)
    P_warp = np.zeros((len(am), 60, 1))
    for e in range(len(am)):
        xq = np.clip(xs1000 + v_grid * (am[e] - 45.0), xs1000[0], xs1000[-1])
        P_warp[e, :, 0] = np.interp(xq, xs1000, P1000[e])[250:850].reshape(60, 10).mean(axis=1)
    mpw = P_warp.mean(0)
    P_warp = (P_warp - mpw.min()) / (mpw.max() - mpw.min())
    wc = wbc_decomp(P_warp, Lm, nL=4, copula=True)
    print(f"  {gname:3s} (N={len(am):3d}): s2={S_vec[1]:+.4f}±{SE_vec[1]:.4f}, s3={S_vec[2]:+.4f}±{SE_vec[2]:.4f} "
          f"(within-embryo r={r23:+.3f}), s6={S_vec[5]:+.4f}, s7={S_vec[6]:+.4f} | "
          f"Age-warped CopWBC={wc['tot']:+.4f} (M={wc['mean']:+.4f},V={wc['var']:+.4f})")

# Embryo-clustered covariance & whole-embryo block bootstrap for pooled stripes 2-3 (Rev 2 Request 2 + Rev 3 co-staining audit)
S6_23 = np.array([s for s, _ in pool_23])
SE6_23 = np.array([se for _, se in pool_23])
w23_ivw = (1.0 / SE6_23**2)
w23_ivw /= w23_ivw.sum()
S23_pool = float(w23_ivw @ S6_23)
SE23_naive = float(np.sqrt(1.0 / np.sum(1.0 / SE6_23**2)))  # anti-conservative independent-stripe SE

# Step A (intermediate audit): within-gene-only embryo-clustered covariance (treats Eve/Prd/Run as 3 separate cohorts)
V23_wg_ols = np.zeros((6, 6))
V23_wg_hc1 = np.zeros((6, 6))
for gi_c, gname in enumerate(["Eve", "Prd", "Run"]):
    V23_wg_ols[2 * gi_c : 2 * gi_c + 2, 2 * gi_c : 2 * gi_c + 2] = gene_23[gname]["Cov_ols"]
    V23_wg_hc1[2 * gi_c : 2 * gi_c + 2, 2 * gi_c : 2 * gi_c + 2] = gene_23[gname]["Cov_hc1"]
SE23_wg_ols = float(np.sqrt(w23_ivw @ V23_wg_ols @ w23_ivw))
SE23_wg_hc1 = float(np.sqrt(w23_ivw @ V23_wg_hc1 @ w23_ivw))
z23_wg_hc1 = S23_pool / SE23_wg_hc1
p23_wg_hc1 = float(2.0 * norm.cdf(z23_wg_hc1))

# Step B (PRIMARY): full joint 108-unique-embryo clustered covariance (accounts for cross-gene co-staining of Eve/Prd/Run!)
sE, sP, sR = set(gene_keys["Eve"]), set(gene_keys["Prd"]), set(gene_keys["Run"])
all_u23 = sorted(sE | sP | sR)
N_u23 = len(all_u23)
assert N_u23 == 108 and len(sE & sP) == 64 and len(sE & sR) == 68 and len(sE & sP & sR) == 52
u_idx23 = {k: i for i, k in enumerate(all_u23)}
L_u23 = np.array([k[0] for k in all_u23])
A_u23 = np.array([k[1] for k in all_u23])

Y23_full = np.full((N_u23, 6), np.nan)
E23_full = np.full((N_u23, 6), np.nan)
H23_full = np.zeros((N_u23, 6))
Psi_hc1 = np.zeros((N_u23, 6))
Psi3_hc1 = np.zeros((N_u23, 3))
for gi_c, gname in enumerate(["Eve", "Prd", "Run"]):
    gd = gene_23[gname]
    Ng = gd["N"]
    eids = np.array([u_idx23[k] for k in gene_keys[gname]])
    sc_hc1 = np.sqrt(Ng / (Ng - 3.0))
    for sj in range(2):
        col = 2 * gi_c + sj
        Y23_full[eids, col] = gd["Y23"][:, sj]
        E23_full[eids, col] = gd["E23"][:, sj]
        H23_full[eids, col] = gd["h_slope"]
        Psi_hc1[eids, col] = sc_hc1 * gd["E23"][:, sj] * gd["h_slope"]
    Psi3_hc1[eids, gi_c] = sc_hc1 * gd["rbar"] * gd["h_slope"]

# Full 6x6 within-embryo residual correlation matrix across all co-stained (gene, stripe) series
C23_res = np.zeros((6, 6))
V23_joint_ols = np.zeros((6, 6))
for i in range(6):
    for j in range(6):
        ok = np.isfinite(E23_full[:, i]) & np.isfinite(E23_full[:, j])
        C23_res[i, j] = float(np.corrcoef(E23_full[ok, i], E23_full[ok, j])[0, 1])
        sig_ij = float(np.sum(E23_full[ok, i] * E23_full[ok, j]) / (int(ok.sum()) - 3))
        V23_joint_ols[i, j] = sig_ij * float(np.sum(H23_full[ok, i] * H23_full[ok, j]))
V23_joint_hc1 = Psi_hc1.T @ Psi_hc1
SE23_ols = float(np.sqrt(w23_ivw @ V23_joint_ols @ w23_ivw))
SE23_hc1 = float(np.sqrt(w23_ivw @ V23_joint_hc1 @ w23_ivw))
z23_ols, z23_hc1 = S23_pool / SE23_ols, S23_pool / SE23_hc1
p23_ols, p23_hc1 = float(2.0 * norm.cdf(z23_ols)), float(2.0 * norm.cdf(z23_hc1))

# Cross-check 1: Stacked common-S regression (480 obs in 108 unique embryos, stripe-specific intercept & age, CR1 clustered)
rows_y, rows_X, rows_cl = [], [], []
dlnL_u23 = np.log(L_u23) - np.mean(np.log(L_u23))
for col in range(6):
    for u in np.where(np.isfinite(Y23_full[:, col]))[0]:
        row = np.zeros(13)
        row[col] = 1.0
        row[6 + col] = A_u23[u] - 45.0
        row[12] = dlnL_u23[u]
        rows_y.append(Y23_full[u, col])
        rows_X.append(row)
        rows_cl.append(u)
y_st, X_st, cl_st = np.array(rows_y), np.array(rows_X), np.array(rows_cl)
XtXi_st = np.linalg.inv(X_st.T @ X_st)
b_st = XtXi_st @ (X_st.T @ y_st)
e_st = y_st - X_st @ b_st
S_cl_st = np.zeros((13, 13))
for u in range(N_u23):
    mu = cl_st == u
    sc = X_st[mu].T @ e_st[mu]
    S_cl_st += np.outer(sc, sc)
dof_cr1_st = (N_u23 / (N_u23 - 1.0)) * ((len(y_st) - 1.0) / (len(y_st) - 13.0))
V_cr1_st = dof_cr1_st * XtXi_st @ S_cl_st @ XtXi_st
S23_stack = float(b_st[12])
SE23_stack_cr1 = float(np.sqrt(V_cr1_st[12, 12]))
z23_stack = S23_stack / SE23_stack_cr1
p23_stack = float(2.0 * norm.cdf(z23_stack))

# Cross-check 2: Per-gene embryo-average (s2+s3)/2 with full 108-embryo cross-gene HC1 covariance
Sbar3 = np.array([gene_23[g]["Sbar"] for g in ["Eve", "Prd", "Run"]])
SEbar3_ols = np.array([gene_23[g]["SEbar_ols"] for g in ["Eve", "Prd", "Run"]])
w3_bar = (1.0 / SEbar3_ols**2)
w3_bar /= w3_bar.sum()
S23_avg = float(w3_bar @ Sbar3)
V3_joint_hc1 = Psi3_hc1.T @ Psi3_hc1
SE23_avg_hc1 = float(np.sqrt(w3_bar @ V3_joint_hc1 @ w3_bar))
z23_avg_hc1 = S23_avg / SE23_avg_hc1
p23_avg_hc1 = float(2.0 * norm.cdf(z23_avg_hc1))

# Joint 108-unique-embryo block bootstrap (B=10000, keeping all co-stained Eve/Prd/Run stripes intact per embryo)
rng_s23 = np.random.default_rng(2026)
B_s23 = 10000
boot_ivw = np.empty(B_s23)
boot_fix = np.empty(B_s23)
boot_avg = np.empty(B_s23)
boot_stack = np.empty(B_s23)
for b in range(B_s23):
    idx_u = rng_s23.integers(0, N_u23, N_u23)
    Lb, Ab, Yb = L_u23[idx_u], A_u23[idx_u], Y23_full[idx_u]
    Sb, SEb, Sb3, SEb3 = [], [], [], []
    num_st, den_st = 0.0, 0.0
    for gi_c in range(3):
        ok = np.isfinite(Yb[:, 2 * gi_c])
        Ng = int(ok.sum())
        ag_b = Ab[ok] - 45.0
        dl_b = np.log(Lb[ok]) - np.mean(np.log(Lb[ok]))
        Xb = np.column_stack([np.ones(Ng), ag_b, dl_b])
        XtXi = np.linalg.inv(Xb.T @ Xb)
        Bhat = XtXi @ (Xb.T @ Yb[ok, 2 * gi_c : 2 * gi_c + 2])
        Eb = Yb[ok, 2 * gi_c : 2 * gi_c + 2] - Xb @ Bhat
        Covb = ((Eb.T @ Eb) / (Ng - 3)) * XtXi[2, 2]
        Sb.extend([Bhat[2, 0], Bhat[2, 1]])
        SEb.extend([np.sqrt(Covb[0, 0]), np.sqrt(Covb[1, 1])])
        yb_avg = 0.5 * (Yb[ok, 2 * gi_c] + Yb[ok, 2 * gi_c + 1])
        bb_avg = XtXi @ (Xb.T @ yb_avg)
        rb_avg = yb_avg - Xb @ bb_avg
        Sb3.append(bb_avg[2])
        SEb3.append(np.sqrt((np.sum(rb_avg**2) / (Ng - 3)) * XtXi[2, 2]))
        ac_b = ag_b - ag_b.mean()
        ac_ss = float(ac_b @ ac_b)
        dl_r = dl_b - (float(dl_b @ ac_b) / ac_ss) * ac_b
        den_g = float(dl_r @ dl_r)
        for sj in range(2):
            ys = Yb[ok, 2 * gi_c + sj]
            yc = ys - ys.mean()
            y_r = yc - (float(yc @ ac_b) / ac_ss) * ac_b
            num_st += float(dl_r @ y_r)
            den_st += den_g
    Sb_a, SEb_a = np.array(Sb), np.array(SEb)
    wb = 1.0 / SEb_a**2
    wb /= wb.sum()
    boot_ivw[b] = wb @ Sb_a
    boot_fix[b] = w23_ivw @ Sb_a
    Sb3_a, SEb3_a = np.array(Sb3), np.array(SEb3)
    w3b = 1.0 / SEb3_a**2
    w3b /= w3b.sum()
    boot_avg[b] = w3b @ Sb3_a
    boot_stack[b] = num_st / den_st

SE23_boot = float(np.std(boot_ivw, ddof=1))
ci23_boot = np.percentile(boot_ivw, [2.5, 97.5])
z23_boot = S23_pool / SE23_boot
p23_boot_norm = float(2.0 * norm.cdf(z23_boot))
n23_ge0 = int(np.sum(boot_ivw >= 0.0))
p23_boot_emp = float(2.0 * n23_ge0 / B_s23)
SE23_fix_boot = float(np.std(boot_fix, ddof=1))
ci23_fix = np.percentile(boot_fix, [2.5, 97.5])
SE23_avg_boot = float(np.std(boot_avg, ddof=1))
ci23_avg = np.percentile(boot_avg, [2.5, 97.5])
SE23_stack_boot = float(np.std(boot_stack, ddof=1))
ci23_stack = np.percentile(boot_stack, [2.5, 97.5])
print(f"  Co-staining structure: {N_u23} unique fixed embryos (all 64 Prd & 68 Run are co-stained subsets of 108 Eve; 52 triple-stained)")
print(f"  Within-embryo residual correlations: within-gene (Eve/Prd/Run)={gene_23['Eve']['r23']:+.3f}/{gene_23['Prd']['r23']:+.3f}/{gene_23['Run']['r23']:+.3f} | "
      f"cross-gene (Eve3-Prd3={C23_res[1,3]:+.3f}, Prd3-Run2={C23_res[3,4]:+.3f}, Eve3-Run2={C23_res[1,4]:+.3f}, Eve2-Prd2={C23_res[0,2]:+.3f}, Eve2-Run2={C23_res[0,4]:+.3f})")
print(f"  Pooled stripes 2-3 (PRIMARY full joint 108-embryo clustered inference):")
print(f"    IVW (primary): S={S23_pool:+.4f} ± {SE23_hc1:.4f} (Joint HC1, z={z23_hc1:+.2f}, p={p23_hc1:.2e}) | "
      f"Joint OLS SE={SE23_ols:.4f} (z={z23_ols:+.2f}, p={p23_ols:.2e})")
print(f"    Joint 108-embryo block bootstrap (B={B_s23}): reweighted SE={SE23_boot:.4f} (z={z23_boot:+.2f}, p_norm={p23_boot_norm:.2e}, p_emp={p23_boot_emp:.4f} [{n23_ge0}/{B_s23} >=0], 95%CI=[{ci23_boot[0]:+.4f},{ci23_boot[1]:+.4f}]) | "
      f"fixed-w SE={SE23_fix_boot:.4f} (95%CI=[{ci23_fix[0]:+.4f},{ci23_fix[1]:+.4f}])")
print(f"    Cross-check Stacked common-S (480 obs, 108 clusters): S={S23_stack:+.4f} ± {SE23_stack_cr1:.4f} (CR1, z={z23_stack:+.2f}, p={p23_stack:.2e}) / {SE23_stack_boot:.4f} (boot, 95%CI=[{ci23_stack[0]:+.4f},{ci23_stack[1]:+.4f}])")
print(f"    Cross-check 3-gene Embryo-avg (s2+s3)/2 (joint 108-embryo): S={S23_avg:+.4f} ± {SE23_avg_hc1:.4f} (HC1, z={z23_avg_hc1:+.2f}, p={p23_avg_hc1:.2e}) / {SE23_avg_boot:.4f} (boot, 95%CI=[{ci23_avg[0]:+.4f},{ci23_avg[1]:+.4f}])")
print(f"    [Audit ladder: naive indep-stripe SE={SE23_naive:.4f} (z={S23_pool/SE23_naive:+.2f}) -> within-gene-only clustered SE={SE23_wg_hc1:.4f} (OLS {SE23_wg_ols:.4f}, z={z23_wg_hc1:+.2f}, p={p23_wg_hc1:.2e}) -> full joint 108-embryo SE={SE23_hc1:.4f}/{SE23_boot:.4f} (z={z23_hc1:+.2f}/{z23_boot:+.2f})]")
assert abs(gene_23["Eve"]["r23"] - 0.848) < 0.005 and abs(gene_23["Prd"]["r23"] - 0.645) < 0.005 and C23_res[1, 3] > 0.85
assert SE23_naive < SE23_wg_hc1 < SE23_hc1 and SE23_wg_hc1 < SE23_boot
assert abs(SE23_wg_hc1 - 0.0141) < 0.0003 and abs(SE23_hc1 - 0.0189) < 0.0003 and abs(SE23_boot - 0.0193) < 0.0005
assert z23_hc1 < -3.0 and z23_boot < -3.0 and ci23_boot[1] < 0.0, "Stripes 2-3 joint 108-embryo under-scaling assertion failed"

# --- 2D. Complete 2^3 Petkova Maternal-Knockout Cube (Pure gt==2 vs Same-Slide WT gt==1) ---
print("\n[2D] Complete 2^3 Pure Maternal-Knockout Cube (Petkova 2019, gt==2 vs Same-Slide gt==1):")
m_tr = (xs100 >= 0.25) & (xs100 <= 0.85)
xstr = xs100[m_tr]
mut_keys = [
    ("etsl", "B+N+T-"), ("osk", "B+N-T+"), ("bcd_only", "B+N-T-"),
    ("bcdE1", "B-N+T+"), ("bcd_tsl", "B-N+T-"), ("bcd_osk", "B-N-T+"), ("bcd_nos_tsl", "B-N-T-"),
]
emp_cube_ratios = {"wt": 1.00}
emp_cube_gnorms = {"wt": 1.00}
emp_cube_nums = {"wt": 1.00}
wt_sd_list = []


def shift_sd_gain_clean(Gn, ag):
    Xp = Gn[:, m_tr, :]
    Ng = len(ag)
    mu = Xp.mean(0)
    dmu = np.gradient(mu, xstr, axis=0)
    gnorm = float(np.linalg.norm(dmu))
    Xa = np.column_stack([np.ones(Ng), ag - ag.mean()])
    Xf = (Xp - mu[None, :, :]).reshape(Ng, -1)
    Xf = Xf - Xa @ np.linalg.lstsq(Xa, Xf, rcond=None)[0]
    Xf3 = Xf.reshape(Ng, len(xstr), 4)
    for g in range(4):
        ug = mu[:, g]
        n2 = float(ug @ ug)
        if n2 > 1e-8:
            Xf3[:, :, g] -= np.outer(Xf3[:, :, g] @ ug / n2, ug)
    Xf_c = Xf3.reshape(Ng, -1)
    Cf = (Xf_c.T @ Xf_c) / max(Ng - 2, 1)
    u_sh = dmu.ravel() / (gnorm + 1e-12)
    dx_e = (Xf_c @ dmu.ravel()) / (gnorm**2 + 1e-12)
    ev = np.linalg.eigvalsh(Cf)[::-1]
    proj_sd = float(np.sqrt(max(u_sh @ Cf @ u_sh, 0.0)))
    return float(np.std(dx_e, ddof=2)), dx_e, float(100.0 * (u_sh @ Cf @ u_sh) / ev.sum()), gnorm, proj_sd


for mk, code in mut_keys:
    G_all = pet[f"{mk}_G"].astype(np.float64)
    ag_all = pet[f"{mk}_age"].astype(np.float64)
    gt_all = pet[f"{mk}_gt"]
    G1, a1 = G_all[gt_all == 1], ag_all[gt_all == 1]
    G2, a2 = G_all[gt_all == 2], ag_all[gt_all == 2]
    wmin = np.array([G1[:, m10, g].mean(0).min() for g in range(4)])
    wrng = np.array([G1[:, m10, g].mean(0).max() - wmin[g] for g in range(4)])
    G1n = (G1 - wmin[None, None, :]) / wrng[None, None, :]
    G2n = (G2 - wmin[None, None, :]) / wrng[None, None, :]
    sd1, dx1, v1, gn1, num1 = shift_sd_gain_clean(G1n, a1)
    sd2, dx2, v2, gn2, num2 = shift_sd_gain_clean(G2n, a2)
    _, p_lev = levene(dx1, dx2)
    wt_sd_list.append(sd1)
    emp_cube_ratios[mk] = sd2 / sd1
    emp_cube_gnorms[mk] = gn2 / gn1
    emp_cube_nums[mk] = num2 / num1
    print(f"  {mk:12s} ({code}) WT(n={len(a1):2d})={100*sd1:.2f}%EL vs MUT(n={len(a2):2d})={100*sd2:.2f}%EL "
          f"| ratio={sd2/sd1:.2f}x (p={p_lev:.2e}) | var(g')={v2:4.1f}% | |g'|/WT={gn2/gn1:.2f}x | num/WT={num2/num1:.2f}x")
    if mk == "bcd_osk":
        mu2 = G2n.mean(0)
        sym_vals = [float(np.corrcoef(mu2[m10, gi], mu2[m10, gi][::-1])[0, 1]) for gi in range(4)]
        rms_sd_ratio = float(np.sqrt(np.mean(G2n[:, m_tr, :].var(0))) / np.sqrt(np.mean(G1n[:, m_tr, :].var(0))))
        print(f"    bcd_osk bilateral symmetry r(x,1-x) on [0.10,0.90]: Hb={sym_vals[0]:+.3f}, Gt={sym_vals[1]:+.3f}, "
              f"Kni={sym_vals[2]:+.3f} (max={mu2[m10,2].max():.3f}), Kr={sym_vals[3]:+.3f} (peak={xs100[m10][np.argmax(mu2[m10,3])]:.3f}) | trunk rms_SD/WT={rms_sd_ratio:.3f}")
        assert sym_vals[0] > 0.99 and sym_vals[1] > 0.98 and sym_vals[3] > 0.99
assert emp_cube_ratios["bcd_tsl"] > 3.0 and emp_cube_gnorms["bcd_nos_tsl"] < 0.08


def bdry_sd_det(Gn, am, gi, x0, x1, dr):
    vals = np.array([find_b(Gn[i, :, gi], xs100, x0, x1, dr) for i in range(len(am))])
    ok = np.isfinite(vals)
    v, a = vals[ok], am[ok]
    Xa = np.column_stack([np.ones(len(a)), a - a.mean()])
    res = v - Xa @ np.linalg.lstsq(Xa, v, rcond=None)[0]
    return float(v.mean()), float(res.std(ddof=2))


for mk, b_test in [
    ("etsl", [("Hb_ap", 0, 0.35, 0.65, "down"), ("Kni_p", 2, 0.62, 0.92, "down")]),
    ("bcd_only", [("Hb_ap", 0, 0.30, 0.70, "down"), ("Kni_p", 2, 0.65, 0.95, "down")]),
]:
    G_all, ag_all, gt_all = pet[f"{mk}_G"].astype(float), pet[f"{mk}_age"].astype(float), pet[f"{mk}_gt"]
    G1, a1, G2, a2 = G_all[gt_all == 1], ag_all[gt_all == 1], G_all[gt_all == 2], ag_all[gt_all == 2]
    wmin = np.array([G1[:, m10, g].mean(0).min() for g in range(4)])
    wrng = np.array([G1[:, m10, g].mean(0).max() - wmin[g] for g in range(4)])
    G1n, G2n = (G1 - wmin[None, None, :]) / wrng[None, None, :], (G2 - wmin[None, None, :]) / wrng[None, None, :]
    for bn, gi, x0, x1, dr in b_test:
        m1, s1 = bdry_sd_det(G1n, a1, gi, x0, x1, dr)
        m2, s2 = bdry_sd_det(G2n, a2, gi, x0, x1, dr)
        print(f"  Boundary [{mk:8s} {bn:5s}]: WT={m1:.3f} (SD={100*s1:.2f}%) -> MUT={m2:.3f} (SD={100*s2:.2f}%, {s2/s1:.2f}x)")


# =============================================================================
# SECTION 3: FIXED-BACKGROUND DYSON SPLIT, BACKGROUND COUPLING SWEEP (kappa),
#            AND 2^3 ORDER-DEPENDENCE / SYMMETRIC SHAPLEY ATTRIBUTION (THEOREM 2)
# =============================================================================
print("\n" + "=" * 76)
print("SECTION 3: FIXED-BACKGROUND DYSON SPLIT, BACKGROUND kappa SWEEP & 2^3 SHAPLEY")
print("=" * 76)

with open(os.path.join(DATA_DIR, "circuits_and_flyex.json")) as _fh:
    cb = json.load(_fh)
A_fly = np.array(cb["A_fly"], dtype=np.float64)
tt_fly = np.array(cb["tt_fly"], dtype=np.float64)
pol23 = cb["pol23"]
scR1b = cb["scR1b"]
xs_58 = np.linspace(0.35, 0.92, 58)
Nx = 58
Lap = np.zeros((Nx, Nx))
for i in range(Nx):
    if i > 0:
        Lap[i, i - 1] = 1.0
        Lap[i, i] -= 1.0
    if i < Nx - 1:
        Lap[i, i + 1] = 1.0
        Lap[i, i] -= 1.0

bcd_on58 = np.array([np.interp(xs_58, xs_b, P_b[e]) for e in range(len(L_b))])
mb_m = xs_58 <= 0.85
coef_b = np.linalg.lstsq(np.vstack([bcd_on58.mean(0)[mb_m], np.ones(mb_m.sum())]).T, A_fly[4, 0, mb_m], rcond=None)[0]
bcd_emp_fly = np.maximum(0.0, coef_b[0] * bcd_on58 + coef_b[1])
mu_bcd_emp = bcd_emp_fly.mean(0)
dbcd_emp = (dlnL_b @ (bcd_emp_fly - mu_bcd_emp[None, :])) / (dlnL_b @ dlnL_b)
res_bcd_fly = bcd_emp_fly - mu_bcd_emp[None, :] - np.outer(dlnL_b, dbcd_emp)
Sigma_bcd0 = (res_bcd_fly.T @ res_bcd_fly) / len(L_b)
Q_bcd = ((res_bcd_fly * dlnL_b[:, None]).T @ res_bcd_fly) / (dlnL_b @ dlnL_b)


def gp(c):
    return (
        np.array(c["R"], float), np.array(c["T"], float), np.array(c["m_bcd"], float),
        np.array(c["E_cad"], float), np.array(c["E_tll"], float), np.array(c["h"], float),
        np.array(c["D"], float), np.log(2.0) / np.array(c["t_half"], float),
    )


def d_warp(prof, xs, mode="scaled"):
    """Length-derivative dP/d(ln L) at L=L0 on fractional grid xs = x/L.
    - 'ant'   : P(xs;L) = P0(xs * L/L0)              -> +xs * dP0/dxs (anterior absolute-distance anchor)
    - 'post'  : P(xs;L) = P0(1 - (1-xs) * L/L0)      -> -(1-xs) * dP0/dxs (posterior absolute-distance anchor)
    - 'scaled': P(xs;L) = P0(xs)                     -> 0 (pure x/L scale invariance)
    - ('shift', S): P(xs;L) = P0(xs - S * dlnL)      -> -S * dP0/dxs (constant boundary-shift scaling slope S)
    """
    dp = np.gradient(prof, xs, axis=-1)
    if mode == "ant":
        return xs * dp
    if mode == "post":
        return -(1.0 - xs) * dp
    if mode == "scaled":
        return np.zeros_like(prof)
    if isinstance(mode, tuple) and mode[0] == "shift":
        return -mode[1] * dp
    raise ValueError(f"Unknown d_warp mode: {mode}")


def interp_mat(arr, t):
    if t <= 0:
        return arr[0]
    if t >= tt_fly[-1]:
        return arr[-1]
    k = np.searchsorted(tt_fly, t) - 1
    w = (t - tt_fly[k]) / (tt_fly[k + 1] - tt_fly[k])
    return (1.0 - w) * arr[k] + w * arr[k + 1]


dt_rk = 0.125
nsteps_rk = int(round(46.875 / dt_rk))
t_grid = np.linspace(0, 46.875, nsteps_rk + 1)
t_mid = t_grid[:-1] + 0.5 * dt_rk
cad_g = np.array([interp_mat(A_fly[5], t) for t in t_grid])
cad_m = np.array([interp_mat(A_fly[5], t) for t in t_mid])
tll_g = np.array([interp_mat(A_fly[6], t) for t in t_grid])
tll_m = np.array([interp_mat(A_fly[6], t) for t in t_mid])
# Baseline unmeasured pole-anchoring convention (Cad: anterior, Tll & mHb: posterior)
dcad_a = np.array([d_warp(A_fly[5, ti], xs_58, "ant") for ti in range(9)])
dtll_p = np.array([d_warp(A_fly[6, ti], xs_58, "post") for ti in range(9)])
dtll_wu = np.array([d_warp(A_fly[6, ti], xs_58, ("shift", -0.27)) for ti in range(9)])
dcad_g = np.array([interp_mat(dcad_a, t) for t in t_grid])
dcad_m = np.array([interp_mat(dcad_a, t) for t in t_mid])
dtll_g = np.array([interp_mat(dtll_p, t) for t in t_grid])
dtll_m = np.array([interp_mat(dtll_p, t) for t in t_mid])
dtll_wu_g = np.array([interp_mat(dtll_wu, t) for t in t_grid])
dtll_wu_m = np.array([interp_mat(dtll_wu, t) for t in t_mid])
S0_mhb = np.vstack([d_warp(A_fly[0, 0], xs_58, "post"), np.zeros((3, Nx))])
S0_mhb_ant = np.vstack([d_warp(A_fly[0, 0], xs_58, "ant"), np.zeros((3, Nx))])
Z0 = np.zeros((4, Nx))
M_full = np.ones((4, 4))
M_diag = np.eye(4)


def solve_nl_rk4(c, V0=None, bcd=None, cad9=None, tll9=None, diff_scale=1.0, off_scale=1.0):
    R, T, mb, Ec, Et, h, D, lam = gp(c)
    T_bg = np.diag(np.diag(T)) + off_scale * (T - np.diag(np.diag(T)))
    V = (A_fly[:4, 0] if V0 is None else V0).copy()
    bv = A_fly[4, 0] if bcd is None else bcd
    cg = cad_g if cad9 is None else np.array([interp_mat(cad9, t) for t in t_grid])
    cm = cad_m if cad9 is None else np.array([interp_mat(cad9, t) for t in t_mid])
    tg = tll_g if tll9 is None else np.array([interp_mat(tll9, t) for t in t_grid])
    tm = tll_m if tll9 is None else np.array([interp_mat(tll9, t) for t in t_mid])
    Vg = np.empty((nsteps_rk + 1, 4, Nx))
    Vm = np.empty((nsteps_rk, 4, Nx))
    Vg[0] = V
    mb_b = np.outer(mb, bv)
    Ds = D * diff_scale

    def rhs(Y, cv, tv):
        u = T_bg @ Y + mb_b + np.outer(Ec, cv) + np.outer(Et, tv) + h[:, None]
        return R[:, None] * (0.5 * (u / np.sqrt(u * u + 1.0) + 1.0)) + Ds[:, None] * (Y @ Lap.T) - lam[:, None] * Y

    for k in range(nsteps_rk):
        k1 = rhs(V, cg[k], tg[k])
        k2 = rhs(V + 0.5 * dt_rk * k1, cm[k], tm[k])
        Vm[k] = V + 0.5 * dt_rk * k2
        k3 = rhs(Vm[k], cm[k], tm[k])
        k4 = rhs(V + dt_rk * k3, cg[k + 1], tg[k + 1])
        V = V + (dt_rk / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        Vg[k + 1] = V
    return Vg, Vm


def solve_tan_rk4(c, Vg, Vm, M_mask, S0, dbcd=None, dcg=None, dcm=None, dtg=None, dtm=None, d_diff=0.0, bg_off_scale=1.0):
    R, T, mb, Ec, Et, h, D, lam = gp(c)
    T_bg = np.diag(np.diag(T)) + bg_off_scale * (T - np.diag(np.diag(T)))
    TM = T * M_mask
    S = S0.copy()
    mb_b = np.outer(mb, A_fly[4, 0])
    f_b = np.outer(mb, dbcd) if dbcd is not None else np.zeros((4, Nx))

    def rhs(Yb, Sc, cv, tv, dcv, dtv):
        u = T_bg @ Yb + mb_b + np.outer(Ec, cv) + np.outer(Et, tv) + h[:, None]
        gp1 = 0.5 / (u * u + 1.0) ** 1.5
        du = TM @ Sc + f_b
        if dcv is not None:
            du = du + np.outer(Ec, dcv)
        if dtv is not None:
            du = du + np.outer(Et, dtv)
        out = R[:, None] * gp1 * du + D[:, None] * (Sc @ Lap.T) - lam[:, None] * Sc
        if d_diff != 0.0:
            out = out + (d_diff * D)[:, None] * (Yb @ Lap.T)
        return out

    for k in range(nsteps_rk):
        dc0 = dcg[k] if dcg is not None else None
        dcmk = dcm[k] if dcm is not None else None
        dc1 = dcg[k + 1] if dcg is not None else None
        dt0 = dtg[k] if dtg is not None else None
        dtmk = dtm[k] if dtm is not None else None
        dt1 = dtg[k + 1] if dtg is not None else None
        k1 = rhs(Vg[k], S, cad_g[k], tll_g[k], dc0, dt0)
        k2 = rhs(Vm[k], S + 0.5 * dt_rk * k1, cad_m[k], tll_m[k], dcmk, dtmk)
        k3 = rhs(Vm[k], S + 0.5 * dt_rk * k2, cad_m[k], tll_m[k], dcmk, dtmk)
        k4 = rhs(Vg[k + 1], S + dt_rk * k3, cad_g[k + 1], tll_g[k + 1], dc1, dt1)
        S = S + (dt_rk / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
    return S


def rms(x):
    return float(np.sqrt(np.mean(x**2)))


names3 = ["Mat", "Diff", "Cross"]
mat_regimes = [
    ("Baseline (Cad:ant, Tll:post, mHb:post)",   ("ant", "post", "post", 1.0)),
    ("All x/L-scaled (Cad:sc, Tll:sc, mHb:sc)",  ("sc",  "sc",   "sc",   1.0)),
    ("Half-pole (gamma=0.5 of baseline)",        ("ant", "post", "post", 0.5)),
    ("Cad-only (Cad:ant, Tll:sc, mHb:sc)",       ("ant", "sc",   "sc",   1.0)),
    ("Post-only (Cad:sc, Tll:post, mHb:post)",   ("sc",  "post", "post", 1.0)),
    ("mHb-ant (Cad:ant, Tll:post, mHb:ant)",     ("ant", "post", "ant",  1.0)),
    ("Tll-Wu (Cad:ant, Tll:S=-0.27, mHb:post)",  ("ant", "wu",   "post", 1.0)),
]
for flbl, fam in [("POL23 (23 WT-only Manu)", pol23), ("Scaled_R1b (5 #9890)", scR1b)]:
    stats = []
    raw_mc_list = []
    corners_all = []
    elem_all = []
    for cid, c in sorted(fam.items()):
        Vg, Vm = solve_nl_rk4(c, off_scale=1.0)
        R_c, T_c, mb_c, Ec_c, Et_c, h_c, _, _ = gp(c)
        # Strictly T-independent unweighted input forcing du_mat(B+C+T)
        ufb2 = ufc2 = uft2 = ufs2 = 0.0
        for kk in range(nsteps_rk + 1):
            fb = np.outer(mb_c, dbcd_emp)
            fc = np.outer(Ec_c, dcad_g[kk])
            ft = np.outer(Et_c, dtll_g[kk])
            ufb2 += float(np.sum(fb**2))
            ufc2 += float(np.sum(fc**2))
            uft2 += float(np.sum(ft**2))
            ufs2 += float(np.sum((fb + fc + ft) ** 2))
        raw_mc_list.append(100.0 * (1.0 - np.sqrt(ufs2) / (np.sqrt(ufb2) + np.sqrt(ufc2) + np.sqrt(uft2))))

        # Gain-weighted pre-network instantaneous (Bcd, Cad, Tll) forcing along fitted WT trajectory (kappa=1)
        fb2 = fc2 = ft2 = fsum2 = 0.0
        for kk in range(0, nsteps_rk + 1, 5):
            u_k = T_c @ Vg[kk] + np.outer(mb_c, A_fly[4, 0]) + np.outer(Ec_c, cad_g[kk]) + np.outer(Et_c, tll_g[kk]) + h_c[:, None]
            w_k = R_c[:, None] * (0.5 / (u_k * u_k + 1.0) ** 1.5)
            fb_k = w_k * np.outer(mb_c, dbcd_emp)
            fc_k = w_k * np.outer(Ec_c, dcad_g[kk])
            ft_k = w_k * np.outer(Et_c, dtll_g[kk])
            fb2 += float(np.sum(fb_k**2))
            fc2 += float(np.sum(fc_k**2))
            ft2 += float(np.sum(ft_k**2))
            fsum2 += float(np.sum((fb_k + fc_k + ft_k) ** 2))
        mc_prenet = 100.0 * (1.0 - np.sqrt(fsum2) / (np.sqrt(fb2) + np.sqrt(fc2) + np.sqrt(ft2)))

        s0_b = solve_tan_rk4(c, Vg, Vm, M_diag, Z0, dbcd=dbcd_emp)
        s0_c = solve_tan_rk4(c, Vg, Vm, M_diag, Z0, dcg=dcad_g, dcm=dcad_m)
        s0_t = solve_tan_rk4(c, Vg, Vm, M_diag, Z0, dtg=dtll_g, dtm=dtll_m)
        s0_twu = solve_tan_rk4(c, Vg, Vm, M_diag, Z0, dtg=dtll_wu_g, dtm=dtll_wu_m)
        s0_m = solve_tan_rk4(c, Vg, Vm, M_diag, S0_mhb)
        s0_mant = solve_tan_rk4(c, Vg, Vm, M_diag, S0_mhb_ant)
        s0_mat = s0_b + s0_c + s0_t + s0_m
        s0_dif = solve_tan_rk4(c, Vg, Vm, M_diag, Z0, d_diff=-2.0)
        s0_tot = s0_mat + s0_dif
        sf_b = solve_tan_rk4(c, Vg, Vm, M_full, Z0, dbcd=dbcd_emp)
        sf_c = solve_tan_rk4(c, Vg, Vm, M_full, Z0, dcg=dcad_g, dcm=dcad_m)
        sf_t = solve_tan_rk4(c, Vg, Vm, M_full, Z0, dtg=dtll_g, dtm=dtll_m)
        sf_twu = solve_tan_rk4(c, Vg, Vm, M_full, Z0, dtg=dtll_wu_g, dtm=dtll_wu_m)
        sf_m = solve_tan_rk4(c, Vg, Vm, M_full, S0_mhb)
        sf_mant = solve_tan_rk4(c, Vg, Vm, M_full, S0_mhb_ant)
        sf_mat = sf_b + sf_c + sf_t + sf_m
        sf_dif = solve_tan_rk4(c, Vg, Vm, M_full, Z0, d_diff=-2.0)
        sf_tot = solve_tan_rk4(c, Vg, Vm, M_full, S0_mhb, dbcd=dbcd_emp, dcg=dcad_g, dcm=dcad_m, dtg=dtll_g, dtm=dtll_m, d_diff=-2.0)
        ds_mat = sf_mat - s0_mat
        ds_dif = sf_dif - s0_dif
        err_cl = float(np.max(np.abs(sf_tot - (s0_mat + s0_dif + ds_mat + ds_dif))))
        assert err_cl < 1e-10
        mc_phi0 = 100.0 * (1.0 - rms(s0_mat) / (rms(s0_b) + rms(s0_c) + rms(s0_t) + rms(s0_m)))
        mc_full = 100.0 * (1.0 - rms(sf_mat) / (rms(sf_b) + rms(sf_c) + rms(sf_t) + rms(sf_m)))
        cos_md = float(np.sum(sf_mat * sf_dif) / (np.linalg.norm(sf_mat) * np.linalg.norm(sf_dif)))
        cos_mc = float(np.sum(s0_mat * ds_mat) / (np.linalg.norm(s0_mat) * np.linalg.norm(ds_mat)))
        stats.append((err_cl, mc_phi0, mc_full, rms(s0_b), rms(s0_mat), rms(s0_dif), rms(s0_tot),
                      rms(sf_mat), rms(sf_dif), rms(sf_tot), cos_md, cos_mc, mc_prenet))
        corners_all.append({
            (0, 0, 0): rms(s0_b), (1, 0, 0): rms(s0_mat),
            (0, 1, 0): rms(s0_b + s0_dif), (1, 1, 0): rms(s0_tot),
            (0, 0, 1): rms(sf_b), (1, 0, 1): rms(sf_mat),
            (0, 1, 1): rms(sf_b + sf_dif), (1, 1, 1): rms(sf_tot),
        })
        elem_all.append(dict(
            s0_b=s0_b, s0_c_ant=s0_c, s0_t_post=s0_t, s0_t_wu=s0_twu, s0_m_post=s0_m, s0_m_ant=s0_mant, s0_dif=s0_dif,
            sf_b=sf_b, sf_c_ant=sf_c, sf_t_post=sf_t, sf_t_wu=sf_twu, sf_m_post=sf_m, sf_m_ant=sf_mant, sf_dif=sf_dif,
        ))
    arr_s = np.array(stats)
    med = np.median(arr_s, axis=0)
    med_D = np.median([c["D"] for c in fam.values()], axis=0)
    print(f"\n  [{flbl}] Fixed fitted-WT background (kappa=1.0), max_closure={arr_s[:,0].max():.2e}")
    print(f"    Strictly T-independent unweighted du_mat(B+C+T) cancel = {np.median(raw_mc_list):.1f}% (range {np.min(raw_mc_list):.1f}%..{np.max(raw_mc_list):.1f}%)")
    print(f"    WT-bg Gain-weighted PreNet(B+C+T)={med[12]:.1f}% | Phi0_MatCancel(kappa=1)={med[1]:.1f}% (vs Phi_full={med[2]:.1f}%)")
    print(f"    median D [Hb,Kr,Gt,Kni]={np.round(med_D, 4).tolist()}")
    print(f"    s0_bcd={med[3]:.2f}, s0_mat={med[4]:.2f}, s0_diff={med[5]:.2f}, s0_tot={med[6]:.2f} | "
          f"sf_mat={med[7]:.2f}, sf_diff={med[8]:.2f} (cos={med[10]:+.3f}), sf_tot={med[9]:.2f}")

    # Background off-diagonal coupling sweep kappa in {1.0, 0.5, 0.0} (Point 1 audit)
    kappa_meds = {}
    for kappa in [1.0, 0.5, 0.0]:
        mcs_k, wtrms_k, s0m_k, s0b_k, s0t_k = [], [], [], [], []
        for cid, c in sorted(fam.items()):
            Vgk, Vmk = solve_nl_rk4(c, off_scale=kappa)
            wtrms_k.append(rms(Vgk[-1] - A_fly[:4, -1]))
            sb_k = solve_tan_rk4(c, Vgk, Vmk, M_diag, Z0, dbcd=dbcd_emp, bg_off_scale=kappa)
            sc_k = solve_tan_rk4(c, Vgk, Vmk, M_diag, Z0, dcg=dcad_g, dcm=dcad_m, bg_off_scale=kappa)
            st_k = solve_tan_rk4(c, Vgk, Vmk, M_diag, Z0, dtg=dtll_g, dtm=dtll_m, bg_off_scale=kappa)
            sm_k = solve_tan_rk4(c, Vgk, Vmk, M_diag, S0_mhb, bg_off_scale=kappa)
            smat_k = sb_k + sc_k + st_k + sm_k
            sdif_k = solve_tan_rk4(c, Vgk, Vmk, M_diag, Z0, d_diff=-2.0, bg_off_scale=kappa)
            mcs_k.append(100.0 * (1.0 - rms(smat_k) / (rms(sb_k) + rms(sc_k) + rms(st_k) + rms(sm_k))))
            s0b_k.append(rms(sb_k))
            s0m_k.append(rms(smat_k))
            s0t_k.append(rms(smat_k + sdif_k))
        kappa_meds[kappa] = float(np.median(mcs_k))
        print(f"    Background sweep kappa={kappa:.1f} (WT_T8_RMS={np.median(wtrms_k):5.1f}): "
              f"Phi0_MatCancel={kappa_meds[kappa]:.1f}% (range {np.min(mcs_k):.1f}%..{np.max(mcs_k):.1f}%) | "
              f"s0_b={np.median(s0b_k):.2f}, s0_mat={np.median(s0m_k):.2f}, s0_tot={np.median(s0t_k):.2f}")
    if flbl.startswith("Scaled"):
        assert abs(kappa_meds[1.0] - 57.7) < 0.2 and abs(kappa_meds[0.5] - 69.2) < 0.2 and abs(kappa_meds[0.0] - 54.5) < 0.2

    # 2^3 Order-dependence & Symmetric Shapley + Interaction attribution (Point 3)
    order_factors = {perm: [] for perm in permutations(range(3))}
    shap_logs, shap_shares, anova3, tot_ratios = [], [], [], []
    d1_mat_nc, d1_mat_fc, d1_cr_b, d1_cr_m, d1_int = [], [], [], [], []
    for v in corners_all:
        lv = {k: np.log(val) for k, val in v.items()}
        dln_tot = lv[(1, 1, 1)] - lv[(0, 0, 0)]
        tot_ratios.append(v[(1, 1, 1)] / v[(0, 0, 0)])
        for perm in permutations(range(3)):
            st = [0, 0, 0]
            facs = []
            for idx in perm:
                prev = tuple(st)
                st[idx] = 1
                facs.append(v[tuple(st)] / v[prev])
            assert abs(np.prod(facs) - v[(1, 1, 1)] / v[(0, 0, 0)]) < 1e-12
            order_factors[perm].append(facs)
        phi = np.zeros(3)
        for perm in permutations(range(3)):
            st = [0, 0, 0]
            for idx in perm:
                prev = tuple(st)
                st[idx] = 1
                phi[idx] += (lv[tuple(st)] - lv[prev]) / 6.0
        assert abs(phi.sum() - dln_tot) < 1e-12
        shap_logs.append(phi)
        shap_shares.append(100.0 * phi / dln_tot)
        dM = lv[(1, 0, 0)] - lv[(0, 0, 0)]
        dD = lv[(0, 1, 0)] - lv[(0, 0, 0)]
        dC = lv[(0, 0, 1)] - lv[(0, 0, 0)]
        iMD = lv[(1, 1, 0)] - lv[(1, 0, 0)] - lv[(0, 1, 0)] + lv[(0, 0, 0)]
        iMC = lv[(1, 0, 1)] - lv[(1, 0, 0)] - lv[(0, 0, 1)] + lv[(0, 0, 0)]
        iDC = lv[(0, 1, 1)] - lv[(0, 1, 0)] - lv[(0, 0, 1)] + lv[(0, 0, 0)]
        iMDC = lv[(1, 1, 1)] - lv[(1, 1, 0)] - lv[(1, 0, 1)] - lv[(0, 1, 1)] + lv[(1, 0, 0)] + lv[(0, 1, 0)] + lv[(0, 0, 1)] - lv[(0, 0, 0)]
        assert abs((dM + dD + dC + iMD + iMC + iDC + iMDC) - dln_tot) < 1e-12
        anova3.append((dM, dD, dC, iMD, iMC, iDC, iMDC, iMD + iMC + iDC + iMDC))
        d1_mat_nc.append(v[(1, 1, 0)] / v[(0, 1, 0)])
        d1_mat_fc.append(v[(1, 1, 1)] / v[(0, 1, 1)])
        d1_cr_b.append(v[(0, 1, 1)] / v[(0, 1, 0)])
        d1_cr_m.append(v[(1, 1, 1)] / v[(1, 1, 0)])
        d1_int.append((v[(1, 1, 1)] * v[(0, 1, 0)]) / (v[(1, 1, 0)] * v[(0, 1, 1)]))
    print(f"    2^3 Switching Orderings (median per-step factors; median exact total = x{np.median(tot_ratios):.3f}):")
    for perm, lst in order_factors.items():
        mf = np.median(lst, axis=0)
        lbl = " -> ".join(names3[i] for i in perm)
        print(f"      {lbl:22s}: x{mf[0]:.3f} * x{mf[1]:.3f} * x{mf[2]:.3f}")
    msh = np.median(shap_logs, axis=0)
    msh_pct = np.median(shap_shares, axis=0)
    man = np.median(anova3, axis=0)
    int_share_med = float(np.median([100.0 * r[7] / (r[0] + r[1] + r[2] + r[7]) for r in anova3]))
    print(f"    Symmetric 3-factor Shapley (median): Mat=x{np.exp(msh[0]):.3f} ({msh_pct[0]:.1f}%), "
          f"Diff=x{np.exp(msh[1]):.3f} ({msh_pct[1]:.1f}%), Cross=x{np.exp(msh[2]):.3f} ({msh_pct[2]:.1f}%)")
    print(f"    Baseline-referenced factorial: Main(Mat=x{np.exp(man[0]):.3f}, Diff=x{np.exp(man[1]):.3f}, Cross=x{np.exp(man[2]):.3f}) | "
          f"Int(MD=x{np.exp(man[3]):.3f}, MC=x{np.exp(man[4]):.3f}, DC=x{np.exp(man[5]):.3f}, MDC=x{np.exp(man[6]):.3f}, total_int=x{np.exp(man[7]):.3f}, {int_share_med:.1f}% of log change)")
    print(f"    Fixed Diff=ON 2x2 (Mat x Cross): Mat|NC=x{np.median(d1_mat_nc):.3f} vs Mat|FC=x{np.median(d1_mat_fc):.3f} | "
          f"Cross|Bcd=x{np.median(d1_cr_b):.3f} vs Cross|Mat=x{np.median(d1_cr_m):.3f} | Int=x{np.median(d1_int):.3f}")

    # Maternal-input length-dependence sensitivity sweep (Rev 2 Request 1)
    print(f"    Maternal-input length-dependence sensitivity (fixed WT background kappa=1.0):")
    reg_summary = {}
    for rname, (cm, tm, mm, gam) in mat_regimes:
        r_rows = []
        for ed in elem_all:
            s0b = ed["s0_b"]; sfb = ed["sf_b"]
            s0c = gam * ed[f"s0_c_{cm}"] if cm != "sc" else Z0
            sfc = gam * ed[f"sf_c_{cm}"] if cm != "sc" else Z0
            s0t = gam * ed[f"s0_t_{tm}"] if tm != "sc" else Z0
            sft = gam * ed[f"sf_t_{tm}"] if tm != "sc" else Z0
            s0m = gam * ed[f"s0_m_{mm}"] if mm != "sc" else Z0
            sfm = gam * ed[f"sf_m_{mm}"] if mm != "sc" else Z0
            s0d = ed["s0_dif"]; sfd = ed["sf_dif"]
            s0_mat_r = s0b + s0c + s0t + s0m
            s0_tot_r = s0_mat_r + s0d
            sf_mat_r = sfb + sfc + sft + sfm
            sf_tot_r = sf_mat_r + sfd
            mc0_r = 100.0 * (1.0 - rms(s0_mat_r) / (rms(s0b) + rms(s0c) + rms(s0t) + rms(s0m)))
            mcf_r = 100.0 * (1.0 - rms(sf_mat_r) / (rms(sfb) + rms(sfc) + rms(sft) + rms(sfm)))
            vr = {
                (0, 0, 0): rms(s0b), (1, 0, 0): rms(s0_mat_r),
                (0, 1, 0): rms(s0b + s0d), (1, 1, 0): rms(s0_tot_r),
                (0, 0, 1): rms(sfb), (1, 0, 1): rms(sf_mat_r),
                (0, 1, 1): rms(sfb + sfd), (1, 1, 1): rms(sf_tot_r),
            }
            lvr = {k: np.log(val) for k, val in vr.items()}
            phir = np.zeros(3)
            for perm in permutations(range(3)):
                st_r = [0, 0, 0]
                for idx in perm:
                    prev = tuple(st_r)
                    st_r[idx] = 1
                    phir[idx] += (lvr[tuple(st_r)] - lvr[prev]) / 6.0
            assert abs(phir.sum() - (lvr[(1, 1, 1)] - lvr[(0, 0, 0)])) < 1e-12
            cos_r = float(np.sum(sf_mat_r * sfd) / (np.linalg.norm(sf_mat_r) * np.linalg.norm(sfd)))
            r_rows.append((
                mc0_r, mcf_r, rms(s0_tot_r), rms(sf_tot_r), vr[(1, 1, 1)] / vr[(0, 0, 0)],
                np.exp(phir[0]), np.exp(phir[1]), np.exp(phir[2]),
                vr[(1, 1, 0)] / vr[(0, 1, 0)], vr[(1, 1, 1)] / vr[(0, 1, 1)], vr[(1, 1, 1)] / vr[(1, 1, 0)], cos_r,
            ))
        rm = np.median(r_rows, axis=0)
        reg_summary[rname] = rm
        print(f"      {rname:42s}: MC0={rm[0]:4.1f}% (MCf={rm[1]:4.1f}%) | s0_tot={rm[2]:5.1f} -> sf_tot={rm[3]:5.1f} (Tot=x{rm[4]:.3f}, cos_md={rm[11]:+.3f}) | "
              f"Shap(M,D,C)=({rm[5]:.3f},{rm[6]:.3f},{rm[7]:.3f}) | Diff=ON: Mat|NC=x{rm[8]:.3f}, Mat|FC=x{rm[9]:.3f}, Cross|Mat=x{rm[10]:.3f}")
    if flbl.startswith("Scaled"):
        # Component norms & cosines with empirical Bcd explaining why Cad drives Phi0 cancellation while all 3 + Diff co-cancel in Phi_full
        c_norms = {k: float(np.median([rms(ed[k]) for ed in elem_all])) for k in
                   ["s0_b", "s0_c_ant", "s0_t_post", "s0_m_post", "sf_b", "sf_c_ant", "sf_t_post", "sf_m_post", "sf_m_ant", "sf_dif"]}
        c_cos0 = {k: float(np.median([np.sum(ed["s0_b"] * ed[f"s0_{k}"]) / (np.linalg.norm(ed["s0_b"]) * np.linalg.norm(ed[f"s0_{k}"])) for ed in elem_all]))
                  for k in ["c_ant", "t_post", "m_post", "dif"]}
        c_cosf = {k: float(np.median([np.sum(ed["sf_b"] * ed[f"sf_{k}"]) / (np.linalg.norm(ed["sf_b"]) * np.linalg.norm(ed[f"sf_{k}"])) for ed in elem_all]))
                  for k in ["c_ant", "t_post", "m_post", "m_ant", "dif"]}
        print(f"    Scaled_R1b elemental RMS: Phi0(B={c_norms['s0_b']:.1f}, Cad_a={c_norms['s0_c_ant']:.1f} [cos={c_cos0['c_ant']:+.3f}], "
              f"Tll_p={c_norms['s0_t_post']:.1f} [{c_cos0['t_post']:+.3f}], mHb_p={c_norms['s0_m_post']:.1f} [{c_cos0['m_post']:+.3f}]) | "
              f"Phi_full(B={c_norms['sf_b']:.1f}, Cad_a={c_norms['sf_c_ant']:.1f} [{c_cosf['c_ant']:+.3f}], "
              f"Tll_p={c_norms['sf_t_post']:.1f} [{c_cosf['t_post']:+.3f}], mHb_p={c_norms['sf_m_post']:.1f} [{c_cosf['m_post']:+.3f}], "
              f"mHb_a={c_norms['sf_m_ant']:.1f} [{c_cosf['m_ant']:+.3f}], Diff={c_norms['sf_dif']:.1f} [{c_cosf['dif']:+.3f}])")
        r_sc = reg_summary["All x/L-scaled (Cad:sc, Tll:sc, mHb:sc)"]
        r_ca = reg_summary["Cad-only (Cad:ant, Tll:sc, mHb:sc)"]
        r_po = reg_summary["Post-only (Cad:sc, Tll:post, mHb:post)"]
        assert abs(r_sc[0]) < 1e-10 and r_sc[3] > 140.0 and abs(r_sc[10] - 0.655) < 0.01
        assert r_ca[0] > 50.0 and r_po[0] < 15.0 and c_cos0["c_ant"] < -0.95
    else:
        for rkey in ["Baseline (Cad:ant, Tll:post, mHb:post)", "All x/L-scaled (Cad:sc, Tll:sc, mHb:sc)",
                     "Half-pole (gamma=0.5 of baseline)", "Cad-only (Cad:ant, Tll:sc, mHb:sc)",
                     "Post-only (Cad:sc, Tll:post, mHb:post)", "mHb-ant (Cad:ant, Tll:post, mHb:ant)"]:
            assert reg_summary[rkey][10] > 1.0, f"POL23 amplification failed under {rkey}"

# Independent published Verd 2017 (dynamic decaying Bcd, D=0) & Crombach dm_hkgn53_sss (incl. kappa sweep)
dm = cb["dm_hkgn53"]
vd = cb["verd2017"]
t_ext_53 = np.array(dm["t_ext"])
ext_53 = np.array(dm["ext"])
t_fac_53 = np.array(dm["t_fac"])
fac_53 = np.array(dm["fac"])
xs_53 = np.linspace(0.35, 0.87, 53)


def run_53(R_, T_, E_, h_, D_, lam_, ratio=1.0, mode="R1a", M=M_full, Vref=None, d_diff_on=True, off_scale=1.0):
    T_bg = np.diag(np.diag(T_)) + off_scale * (T_ - np.diag(np.diag(T_)))

    def w53(p, m):
        xq = xs_53 * ratio if m == "ant" else (1.0 - (1.0 - xs_53) * ratio if m == "post" else xs_53)
        y = np.interp(xq, xs_53, p)
        l, r = xq < xs_53[0], xq > xs_53[-1]
        if np.any(l):
            y[l] = np.maximum(0.0, p[0] + (p[1] - p[0]) / (xs_53[1] - xs_53[0]) * (xq[l] - xs_53[0]))
        if np.any(r):
            y[r] = np.maximum(0.0, p[-1] + (p[-1] - p[-2]) / (xs_53[-1] - xs_53[-2]) * (xq[r] - xs_53[-1]))
        return y

    def gex(t):
        i = np.clip(np.searchsorted(t_ext_53, t) - 1, 0, len(t_ext_53) - 2)
        w = np.clip((t - t_ext_53[i]) / (t_ext_53[i + 1] - t_ext_53[i]), 0, 1)
        ex = ((1 - w) * ext_53[i] + w * ext_53[i + 1]).copy()
        if ratio != 1.0:
            if mode in ("R1a", "R3a", "BcdOnly"):
                ex[:, 0] = w53(ex[:, 0], "ant")
            if mode in ("R1a", "CadOnly"):
                ex[:, 1] = w53(ex[:, 1], "ant")
            if mode in ("R1a", "TllOnly"):
                ex[:, 2] = w53(ex[:, 2], "post")
            if mode in ("R1a", "HkbOnly"):
                ex[:, 3] = w53(ex[:, 3], "post")
        return ex

    V0d = fac_53[0].T.copy()
    if ratio != 1.0 and mode in ("R1a", "mHbOnly"):
        V0d[0] = w53(V0d[0], "post")
    ds = ratio ** (-2.0) if d_diff_on else 1.0

    def rhs(t, y):
        V = y.reshape(4, 53)
        ex = gex(t)
        if Vref is not None:
            Vr = Vref(t).reshape(4, 53)
            u = (T_bg * M) @ V + (T_bg * (1.0 - M)) @ Vr + E_ @ ex.T + h_[:, None]
        else:
            u = T_bg @ V + E_ @ ex.T + h_[:, None]
        g = 0.5 * (u / np.sqrt(u * u + 1.0) + 1.0)
        lap = np.zeros_like(V)
        if np.any(D_ != 0):
            lap[:, 1:-1] = V[:, :-2] - 2 * V[:, 1:-1] + V[:, 2:]
            lap[:, 0] = V[:, 1] - V[:, 0]
            lap[:, -1] = V[:, -2] - V[:, -1]
        return (R_[:, None] * g + (D_ * ds)[:, None] * lap - lam_[:, None] * V).ravel()

    return solve_ivp(rhs, [t_fac_53[0], t_fac_53[-1]], V0d.ravel(), dense_output=True, rtol=1e-7, atol=1e-9)


print("\n  Independent WT-only published circuits (kappa=1.0, 0.5, 0.0):")
for mname, md in [("Verd 2017 (dynamic Bcd, D=0)", vd), ("Crombach dm_hkgn53_sss (D>0)", dm)]:
    args53 = (np.array(md["R"]), np.array(md["T"]), np.array(md["E"]), np.array(md["h"]),
              np.array(md["D"]), np.log(2.0) / np.array(md["t_half"]))
    mc_k = {}
    for kappa in [1.0, 0.5, 0.0]:
        sol0 = run_53(*args53, ratio=1.0, off_scale=kappa)
        eps = 1e-3

        def fd53(mode, Mm, vr, dd=True):
            return (run_53(*args53, np.exp(eps), mode, Mm, vr, dd, kappa).sol(t_fac_53[-1]) -
                    run_53(*args53, np.exp(-eps), mode, Mm, vr, dd, kappa).sol(t_fac_53[-1])) / (2 * eps)

        s0_b = fd53("BcdOnly", M_diag, sol0.sol, False)
        s0_c = fd53("CadOnly", M_diag, sol0.sol, False)
        s0_t = fd53("TllOnly", M_diag, sol0.sol, False)
        s0_h = fd53("HkbOnly", M_diag, sol0.sol, False)
        s0_m = fd53("mHbOnly", M_diag, sol0.sol, False)
        s0_mat = fd53("R1a", M_diag, sol0.sol, False)
        mc_k[kappa] = 100.0 * (1.0 - rms(s0_mat) / (rms(s0_b) + rms(s0_c) + rms(s0_t) + rms(s0_h) + rms(s0_m)))
        if kappa == 1.0:
            s0_tot = fd53("R1a", M_diag, sol0.sol, True)
            sf_tot = fd53("R1a", M_full, None, True)
            att53 = 100.0 * (1.0 - rms(sf_tot) / rms(s0_tot))
            s0_bcd_sc = fd53("BcdOnly", M_diag, sol0.sol, True)
            sf_bcd_sc = fd53("BcdOnly", M_full, None, True)
            att53_sc = 100.0 * (1.0 - rms(sf_bcd_sc) / rms(s0_bcd_sc))
            assert att53 < 0.0 and att53_sc < 0.0
    print(f"  [{mname}] Phi0_MatCancel(kappa=1.0/0.5/0.0)={mc_k[1.0]:.1f}%/{mc_k[0.5]:.1f}%/{mc_k[0.0]:.1f}% | "
          f"kappa=1 baseline: s0_tot={rms(s0_tot):.2f} -> sf_tot={rms(sf_tot):.2f} (CrossAtten={att53:+.1f}%) | "
          f"all x/L-scaled (Bcd-only): {rms(s0_bcd_sc):.2f} -> {rms(sf_bcd_sc):.2f} (CrossAtten={att53_sc:+.1f}%)")


# =============================================================================
# SECTION 4: DETERMINISTIC LYAPUNOV PDE (THEOREM 3), ORDER/SYMMETRIC 2x2
#            ATTRIBUTION (POINT 3) & FRESH GP-BCD MONTE CARLO (CRITIQUE #2)
# =============================================================================
print("\n" + "=" * 76)
print("SECTION 4: LYAPUNOV PDE (THEOREM 3), SYMMETRIC 2x2 ATTRIBUTION & GP-BCD MC")
print("=" * 76)


def _apply_J(Jloc, D_vec, lam_vec, X):
    """Exact sparse-block application of J @ X for 4-gene 1D reaction-diffusion Jacobian."""
    K = X.shape[1]
    X4 = X.reshape(4, Nx, K)
    out = np.empty_like(X4)
    for a in range(4):
        acc = (Jloc[a, 0] - (lam_vec[a] if a == 0 else 0.0))[:, None] * X4[0]
        for b in range(1, 4):
            w = Jloc[a, b] - (lam_vec[a] if a == b else 0.0)
            acc += w[:, None] * X4[b]
        da = D_vec[a]
        acc[1:-1] += da * (X4[a, :-2] - 2.0 * X4[a, 1:-1] + X4[a, 2:])
        acc[0] += da * (X4[a, 1] - X4[a, 0])
        acc[-1] += da * (X4[a, -2] - X4[a, -1])
        out[a] = acc
    return out.reshape(4 * Nx, K)


def _apply_loc(Jloc, X):
    """Exact pointwise 4x4 block application (no diffusion/decay)."""
    K = X.shape[1]
    X4 = X.reshape(4, Nx, K)
    out = np.empty_like(X4)
    for a in range(4):
        acc = Jloc[a, 0][:, None] * X4[0]
        for b in range(1, 4):
            acc += Jloc[a, b][:, None] * X4[b]
        out[a] = acc
    return out.reshape(4 * Nx, K)


def _apply_lap(D_vec, X):
    """Exact 1D Neumann Laplacian application diag(D_vec kron Lap) @ X."""
    K = X.shape[1]
    X4 = X.reshape(4, Nx, K)
    out = np.empty_like(X4)
    for a in range(4):
        da = D_vec[a]
        out[a, 1:-1] = da * (X4[a, :-2] - 2.0 * X4[a, 1:-1] + X4[a, 2:])
        out[a, 0] = da * (X4[a, 1] - X4[a, 0])
        out[a, -1] = da * (X4[a, -2] - X4[a, -1])
    return out.reshape(4 * Nx, K)


# Verify sparse-block operators match exact dense 232x232 matrix algebra to <1e-13
_rng_sp = np.random.default_rng(2026)
_Jl = _rng_sp.standard_normal((4, 4, Nx))
_Dv = np.array([0.45, 0.44, 0.24, 0.45])
_lv = np.array([0.08, 0.09, 0.11, 0.07])
_Xt = _rng_sp.standard_normal((4 * Nx, 16))
_Jd = np.zeros((4 * Nx, 4 * Nx))
_Jld = np.zeros((4 * Nx, 4 * Nx))
_Ld = np.zeros((4 * Nx, 4 * Nx))
for _a in range(4):
    for _b in range(4):
        for _i in range(Nx):
            _Jld[_a * Nx + _i, _b * Nx + _i] = _Jl[_a, _b, _i]
            _Jd[_a * Nx + _i, _b * Nx + _i] = _Jl[_a, _b, _i] - (_lv[_a] if _a == _b else 0.0)
    _Ld[_a * Nx : (_a + 1) * Nx, _a * Nx : (_a + 1) * Nx] = _Dv[_a] * Lap
    _Jd[_a * Nx : (_a + 1) * Nx, _a * Nx : (_a + 1) * Nx] += _Dv[_a] * Lap
assert np.max(np.abs(_apply_J(_Jl, _Dv, _lv, _Xt) - _Jd @ _Xt)) < 1e-13
assert np.max(np.abs(_apply_loc(_Jl, _Xt) - _Jld @ _Xt)) < 1e-13
assert np.max(np.abs(_apply_lap(_Dv, _Xt) - _Ld @ _Xt)) < 1e-13


def lyapunov_analytic(c, sig_int=2.5, dt=0.5, include_joint_mat=True, M_mask=M_full, compute_Q=True,
                      cad_mode=None, tll_mode=None, mhb_mode=None):
    """Fixed fitted-WT background (kappa=1.0) coupled Lyapunov PDE for S, Sigma, and Q.
    By default include_joint_mat=True uses baseline pole-anchoring (Cad:ant, Tll:post, mHb:post)
    and include_joint_mat=False uses pure x/L-scaling (Cad:scaled, Tll:scaled, mHb:scaled).
    Explicit cad_mode/tll_mode/mhb_mode override this for sensitivity audits."""
    if cad_mode is None:
        cad_mode = "ant" if include_joint_mat else "scaled"
    if tll_mode is None:
        tll_mode = "post" if include_joint_mat else "scaled"
    if mhb_mode is None:
        mhb_mode = "post" if include_joint_mat else "scaled"
    dcad_loc = np.array([d_warp(A_fly[5, ti], xs_58, cad_mode) for ti in range(9)])
    dtll_loc = np.array([d_warp(A_fly[6, ti], xs_58, tll_mode) for ti in range(9)])
    S0_loc = np.vstack([d_warp(A_fly[0, 0], xs_58, mhb_mode), np.zeros((3, Nx))])
    R, T, mb, Ec, Et, h, D, lam = gp(c)
    TM = T * M_mask
    ns = int(round(46.875 / dt))
    V = A_fly[:4, 0].copy()
    traj = np.empty((ns + 1, 4, Nx))
    traj[0] = V
    mb_b = np.outer(mb, A_fly[4, 0])

    def rhs_nl(Y, t):
        cv, tv = interp_mat(A_fly[5], t), interp_mat(A_fly[6], t)
        u = T @ Y + mb_b + np.outer(Ec, cv) + np.outer(Et, tv) + h[:, None]
        return R[:, None] * (0.5 * (u / np.sqrt(u * u + 1.0) + 1.0)) + D[:, None] * (Y @ Lap.T) - lam[:, None] * Y

    for k in range(ns):
        t0_k = k * dt
        k1 = rhs_nl(V, t0_k)
        k2 = rhs_nl(V + 0.5 * dt * k1, t0_k + 0.5 * dt)
        k3 = rhs_nl(V + 0.5 * dt * k2, t0_k + 0.5 * dt)
        k4 = rhs_nl(V + dt * k3, t0_k + dt)
        V = V + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        traj[k + 1] = V

    N = 4 * Nx
    S = S0_loc.copy()
    W = np.zeros((N, Nx))
    Sig_i = np.zeros((N, N))
    I_n = (sig_int**2) * np.eye(N)
    idx = np.arange(Nx)
    m2D = -2.0 * D
    if compute_Q:
        dWV, dWM, dWD = np.zeros((N, Nx)), np.zeros((N, Nx)), np.zeros((N, Nx))
        QiV, QiM, QiD = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))

    def eval_op(Yc, tc, Sc):
        cv, tv = interp_mat(A_fly[5], tc), interp_mat(A_fly[6], tc)
        dcv = interp_mat(dcad_loc, tc)
        dtv = interp_mat(dtll_loc, tc)
        u = T @ Yc + mb_b + np.outer(Ec, cv) + np.outer(Et, tv) + h[:, None]
        s_u = np.sqrt(u * u + 1.0)
        gp1 = 0.5 / s_u**3
        duM = np.outer(mb, dbcd_emp) + np.outer(Ec, dcv) + np.outer(Et, dtv)
        w1 = R[:, None] * gp1
        Jloc = TM[:, :, None] * w1[:, None, :]
        B = np.zeros((N, Nx))
        for a in range(4):
            B[a * Nx + idx, idx] = w1[a] * mb[a]
        fS = (w1 * duM - 2.0 * D[:, None] * (Yc @ Lap.T)).ravel()
        if compute_Q:
            gp2 = -1.5 * u / s_u**5
            duV = TM @ Sc
            w2V = R[:, None] * gp2 * duV
            w2M = R[:, None] * gp2 * duM
            dJVloc = TM[:, :, None] * w2V[:, None, :]
            dJMloc = TM[:, :, None] * w2M[:, None, :]
            dBV = np.zeros((N, Nx))
            dBM = np.zeros((N, Nx))
            for a in range(4):
                dBV[a * Nx + idx, idx] = w2V[a] * mb[a]
                dBM[a * Nx + idx, idx] = w2M[a] * mb[a]
            return Jloc, dJVloc, dJMloc, B, dBV, dBM, fS
        return Jloc, B, fS

    def _sym(A):
        return A + A.T

    for k in range(ns):
        if compute_Q:
            J1, dJV1, dJM1, B1, dBV1, dBM1, fS1 = eval_op(traj[k], k * dt, S)
            k1S = (_apply_J(J1, D, lam, S.ravel()[:, None])[:, 0] + fS1).reshape(4, Nx)
            k1W = _apply_J(J1, D, lam, W) + B1
            k1dWV = _apply_J(J1, D, lam, dWV) + _apply_loc(dJV1, W) + dBV1
            k1dWM = _apply_J(J1, D, lam, dWM) + _apply_loc(dJM1, W) + dBM1
            k1dWD = _apply_J(J1, D, lam, dWD) + _apply_lap(m2D, W)
            k1Si = _sym(_apply_J(J1, D, lam, Sig_i)) + I_n
            k1QV = _sym(_apply_J(J1, D, lam, QiV) + _apply_loc(dJV1, Sig_i))
            k1QM = _sym(_apply_J(J1, D, lam, QiM) + _apply_loc(dJM1, Sig_i))
            k1QD = _sym(_apply_J(J1, D, lam, QiD) + _apply_lap(m2D, Sig_i))

            Sp, Wp, Sip = S + dt * k1S, W + dt * k1W, Sig_i + dt * k1Si
            J2, dJV2, dJM2, B2, dBV2, dBM2, fS2 = eval_op(traj[k + 1], (k + 1) * dt, Sp)
            k2S = (_apply_J(J2, D, lam, Sp.ravel()[:, None])[:, 0] + fS2).reshape(4, Nx)
            k2W = _apply_J(J2, D, lam, Wp) + B2
            k2dWV = _apply_J(J2, D, lam, dWV + dt * k1dWV) + _apply_loc(dJV2, Wp) + dBV2
            k2dWM = _apply_J(J2, D, lam, dWM + dt * k1dWM) + _apply_loc(dJM2, Wp) + dBM2
            k2dWD = _apply_J(J2, D, lam, dWD + dt * k1dWD) + _apply_lap(m2D, Wp)
            k2Si = _sym(_apply_J(J2, D, lam, Sip)) + I_n
            k2QV = _sym(_apply_J(J2, D, lam, QiV + dt * k1QV) + _apply_loc(dJV2, Sip))
            k2QM = _sym(_apply_J(J2, D, lam, QiM + dt * k1QM) + _apply_loc(dJM2, Sip))
            k2QD = _sym(_apply_J(J2, D, lam, QiD + dt * k1QD) + _apply_lap(m2D, Sip))

            S += 0.5 * dt * (k1S + k2S)
            W += 0.5 * dt * (k1W + k2W)
            dWV += 0.5 * dt * (k1dWV + k2dWV)
            dWM += 0.5 * dt * (k1dWM + k2dWM)
            dWD += 0.5 * dt * (k1dWD + k2dWD)
            Sig_i += 0.5 * dt * (k1Si + k2Si)
            QiV += 0.5 * dt * (k1QV + k2QV)
            QiM += 0.5 * dt * (k1QM + k2QM)
            QiD += 0.5 * dt * (k1QD + k2QD)
        else:
            J1, B1, fS1 = eval_op(traj[k], k * dt, S)
            k1S = (_apply_J(J1, D, lam, S.ravel()[:, None])[:, 0] + fS1).reshape(4, Nx)
            k1W = _apply_J(J1, D, lam, W) + B1
            k1Si = _sym(_apply_J(J1, D, lam, Sig_i)) + I_n
            Sp, Wp, Sip = S + dt * k1S, W + dt * k1W, Sig_i + dt * k1Si
            J2, B2, fS2 = eval_op(traj[k + 1], (k + 1) * dt, Sp)
            k2S = (_apply_J(J2, D, lam, Sp.ravel()[:, None])[:, 0] + fS2).reshape(4, Nx)
            k2W = _apply_J(J2, D, lam, Wp) + B2
            k2Si = _sym(_apply_J(J2, D, lam, Sip)) + I_n
            S += 0.5 * dt * (k1S + k2S)
            W += 0.5 * dt * (k1W + k2W)
            Sig_i += 0.5 * dt * (k1Si + k2Si)

    Sig_ext = W @ Sigma_bcd0 @ W.T
    Sig_tot = Sig_ext + Sig_i
    pref = sig_lnL_b**2 / (2.0 * np.log(2.0))
    Fm = np.zeros(Nx)
    for i in range(Nx):
        ii = [a * Nx + i for a in range(4)]
        Sinv = np.linalg.inv(Sig_tot[np.ix_(ii, ii)])
        Fm[i] = float(S[:, i] @ Sinv @ S[:, i])
    out = dict(
        rms_s=rms(S),
        tr_tot=float(np.trace(Sig_tot) / (255.0**2 * Nx)),
        tr_ext=float(np.trace(Sig_ext) / (255.0**2 * Nx)),
        tr_int=float(np.trace(Sig_i) / (255.0**2 * Nx)),
        dI_mean=float(pref * np.mean(Fm)),
        S=S, Sig_tot=Sig_tot,
    )
    if compute_Q:
        sym = lambda A: A + A.T
        QV = sym(dWV @ Sigma_bcd0 @ W.T) + QiV
        QM = sym(dWM @ Sigma_bcd0 @ W.T) + QiM
        QD = sym(dWD @ Sigma_bcd0 @ W.T) + QiD
        QB = W @ Q_bcd @ W.T
        Qt = QV + QM + QD + QB
        Fv = np.zeros(Nx)
        Fch = {k: np.zeros(Nx) for k in ("V", "M", "D", "Bvar")}
        for i in range(Nx):
            ii = [a * Nx + i for a in range(4)]
            Sinv = np.linalg.inv(Sig_tot[np.ix_(ii, ii)])
            At = Sinv @ Qt[np.ix_(ii, ii)]
            Fv[i] = 0.5 * float(np.trace(At @ At))
            for k, Qm in [("V", QV), ("M", QM), ("D", QD), ("Bvar", QB)]:
                Ak = Sinv @ Qm[np.ix_(ii, ii)]
                Fch[k][i] = 0.5 * float(np.trace(Ak @ Ak))
        out["dI_var"] = float(pref * np.mean(Fv))
        out["ch"] = {k: float(pref * np.mean(v)) for k, v in Fch.items()}
    return out


c07 = scR1b["007"]
lyap_res = {}
for jm, jlbl in [(False, "BcdOnly"), (True, "JointMat")]:
    for cr, clbl in [(False, "NoCross"), (True, "FullCross")]:
        r = lyapunov_analytic(c07, sig_int=2.5, dt=0.5, include_joint_mat=jm, M_mask=(M_full if cr else M_diag), compute_Q=True)
        lyap_res[(jlbl, clbl)] = r
        cs = ", ".join(f"{k}={v:.5f}" for k, v in r["ch"].items())
        print(f"  Lyapunov ScR1b_007 {jlbl:8s}+{clbl:9s}: rms|s|={r['rms_s']:6.2f}, tr(C)={r['tr_tot']:.4f} "
              f"(ext={r['tr_ext']:.4f}, int={r['tr_int']:.4f}) | SB M={r['dI_mean']:.5f}, V={r['dI_var']:.5f} | [{cs}]")

# Order-dependent & symmetric Shapley + interaction attribution on ScR1b_007 2x2 table (Diff=ON)
print("\n  ScR1b_007 2x2 Factorial (Mat x Cross, fixed WT background, D/L^2 active):")
for mlbl, key in [("rms|s|", "rms_s"), ("SB dI_mean", "dI_mean"), ("SB dI_var", "dI_var")]:
    f2 = factorial_2x2(
        lyap_res[("BcdOnly", "NoCross")][key],
        lyap_res[("JointMat", "NoCross")][key],
        lyap_res[("BcdOnly", "FullCross")][key],
        lyap_res[("JointMat", "FullCross")][key],
    )
    print(f"    {mlbl:10s}: total=x{f2['tot']:.3f} | Order(Mat->Cross): Mat=x{f2['fA_0']:.3f}, Cross=x{f2['fB_1']:.3f} | "
          f"Order(Cross->Mat): Cross=x{f2['fB_0']:.3f}, Mat=x{f2['fA_1']:.3f}")
    print(f"                Symmetric Shapley: Mat=x{f2['shap_A']:.3f} ({f2['share_A']:.1f}%), Cross=x{f2['shap_B']:.3f} ({f2['share_B']:.1f}%) | "
          f"Interaction I_(Mat x Cross)=x{f2['inter']:.3f} ({1/f2['inter']:.2f}x synergy, {f2['share_int']:.1f}% of log drop)")

# Corollary 1A: Both orderings + Symmetric Shapley + Interaction on ScR1b_007 and all 5 Scaled_R1b circuits
pref_b = sig_lnL_b**2 / (2.0 * np.log(2.0))


def sb_m(Su, Sigu):
    return float(pref_b * np.mean([Su[:, i] @ np.linalg.inv(Sigu[np.ix_([a * Nx + i for a in range(4)], [a * Nx + i for a in range(4)])]) @ Su[:, i] for i in range(Nx)]))


print("\n  Cor 1A Zero-Mode Noise-Masking Attribution (Both Orderings + Symmetric Shapley + Alignment Interaction):")
cor1a_rows = []
mat_im_rows = []
sig_cache_5 = {}
for cid, c in sorted(scR1b.items()):
    if cid == "007":
        r_bn, r_mn = lyap_res[("BcdOnly", "NoCross")], lyap_res[("JointMat", "NoCross")]
        r_bf, r_mf = lyap_res[("BcdOnly", "FullCross")], lyap_res[("JointMat", "FullCross")]
    else:
        r_bn = lyapunov_analytic(c, 2.5, 0.5, False, M_diag, compute_Q=False)
        r_mn = lyapunov_analytic(c, 2.5, 0.5, True, M_diag, compute_Q=False)
        r_bf = lyapunov_analytic(c, 2.5, 0.5, False, M_full, compute_Q=False)
        r_mf = lyapunov_analytic(c, 2.5, 0.5, True, M_full, compute_Q=False)
    sig_cache_5[cid] = (r_mn["Sig_tot"], r_mf["Sig_tot"])
    m00 = sb_m(r_mn["S"], r_mn["Sig_tot"])
    m10 = sb_m(r_mf["S"], r_mn["Sig_tot"])
    m01 = sb_m(r_mn["S"], r_mf["Sig_tot"])
    m11 = sb_m(r_mf["S"], r_mf["Sig_tot"])
    fc1 = factorial_2x2(m00, m10, m01, m11)
    cor1a_rows.append((1.0 / fc1["fA_0"], 1.0 / fc1["fB_1"], 1.0 / fc1["fB_0"], 1.0 / fc1["fA_1"],
                       1.0 / fc1["shap_A"], 1.0 / fc1["shap_B"], 1.0 / fc1["inter"], fc1["share_A"], fc1["share_B"], fc1["share_int"]))
    f_im = factorial_2x2(r_bn["dI_mean"], r_mn["dI_mean"], r_bf["dI_mean"], r_mf["dI_mean"])
    mat_im_rows.append((f_im["fA_0"], f_im["fA_1"], f_im["fB_0"], f_im["fB_1"], f_im["inter"], f_im["shap_A"], f_im["shap_B"]))
    if cid == "007":
        print(f"    ScR1b_007: NC={m00:.5f}, (S_fc,Sig_nc)={m10:.5f}, (S_nc,Sig_fc)={m01:.5f}, FC={m11:.5f} (-{100*(1-m11/m00):.1f}%)")
        print(f"      Order A (s->Sig): s={1/fc1['fA_0']:.2f}x drop (x{fc1['fA_0']:.3f}), Sig={1/fc1['fB_1']:.2f}x drop (x{fc1['fB_1']:.3f})")
        print(f"      Order B (Sig->s): Sig={1/fc1['fB_0']:.2f}x drop (x{fc1['fB_0']:.3f}), s={1/fc1['fA_1']:.2f}x drop (x{fc1['fA_1']:.3f})")
        print(f"      Symmetric Shapley: s={1/fc1['shap_A']:.2f}x (x{fc1['shap_A']:.3f}, {fc1['share_A']:.1f}%), "
              f"Sig={1/fc1['shap_B']:.2f}x (x{fc1['shap_B']:.3f}, {fc1['share_B']:.1f}%) | "
              f"Alignment synergy 1/I_(s x Sig)={1/fc1['inter']:.2f}x (I=x{fc1['inter']:.3f}, {fc1['share_int']:.1f}% of log drop)")
        assert abs(1 / fc1["fB_1"] - 2.58) < 0.02 and abs(1 / fc1["fB_0"] - 1.19) < 0.02
c1_arr = np.array(cor1a_rows)
c1_med = np.median(c1_arr, axis=0)
print(f"    5-circuit Scaled_R1b Cor 1A median: Order A Sig={c1_med[1]:.2f}x (range {c1_arr[:,1].min():.2f}x..{c1_arr[:,1].max():.2f}x), "
      f"Order B Sig={c1_med[2]:.2f}x (range {c1_arr[:,2].min():.2f}x..{c1_arr[:,2].max():.2f}x) | "
      f"Shapley s={c1_med[4]:.2f}x ({c1_med[7]:.1f}%), Sig={c1_med[5]:.2f}x ({c1_med[8]:.1f}%) | "
      f"Synergy={c1_med[6]:.2f}x (range {c1_arr[:,6].min():.2f}x..{c1_arr[:,6].max():.2f}x)")
im_med = np.median(mat_im_rows, axis=0)
print(f"    5-circuit Scaled_R1b dI_mean 2x2 median (Diff ON): Mat|NC=x{im_med[0]:.3f} vs Mat|FC=x{im_med[1]:.3f} | "
      f"Cross|Bcd=x{im_med[2]:.3f} vs Cross|Mat=x{im_med[3]:.3f} | Int=x{im_med[4]:.3f} | Shapley Mat=x{im_med[5]:.3f}, Cross=x{im_med[6]:.3f}")

# Theorem 3 & Corollary 1A sensitivity to maternal-input length-dependence (Rev 2 Request 1)
print("\n  Theorem 3 & Cor 1A Sensitivity to (Cad, Tll, mHb) Length-Dependence (ScR1b_007 full Q + 5-circuit dI_mean):")
lyap_regimes = [
    ("Baseline (ant,post,post)", ("ant", "post", "post")),
    ("All x/L-scaled (sc,sc,sc)", ("scaled", "scaled", "scaled")),
    ("Cad-only (ant,sc,sc)",     ("ant", "scaled", "scaled")),
    ("Post-only (sc,post,post)", ("scaled", "post", "post")),
    ("mHb-ant (ant,post,ant)",   ("ant", "post", "ant")),
]

def solve_S_heun(c, M_mask, cm, tm, mm, dt=0.5):
    R, T, mb, Ec, Et, h, D, lam = gp(c)
    TM = T * M_mask
    ns = int(round(46.875 / dt))
    V = A_fly[:4, 0].copy()
    traj = np.empty((ns + 1, 4, Nx))
    traj[0] = V
    mb_b = np.outer(mb, A_fly[4, 0])
    for k in range(ns):
        t0_k = k * dt
        def _rn(Y, t):
            u = T @ Y + mb_b + np.outer(Ec, interp_mat(A_fly[5], t)) + np.outer(Et, interp_mat(A_fly[6], t)) + h[:, None]
            return R[:, None] * (0.5 * (u / np.sqrt(u * u + 1.0) + 1.0)) + D[:, None] * (Y @ Lap.T) - lam[:, None] * Y
        k1 = _rn(V, t0_k); k2 = _rn(V + 0.5 * dt * k1, t0_k + 0.5 * dt)
        k3 = _rn(V + 0.5 * dt * k2, t0_k + 0.5 * dt); k4 = _rn(V + dt * k3, t0_k + dt)
        V = V + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        traj[k + 1] = V
    dcad_l = np.array([d_warp(A_fly[5, ti], xs_58, cm) for ti in range(9)])
    dtll_l = np.array([d_warp(A_fly[6, ti], xs_58, tm) for ti in range(9)])
    S = np.vstack([d_warp(A_fly[0, 0], xs_58, mm), np.zeros((3, Nx))])
    for k in range(ns):
        def _rs(Yc, tc, Sc):
            u = T @ Yc + mb_b + np.outer(Ec, interp_mat(A_fly[5], tc)) + np.outer(Et, interp_mat(A_fly[6], tc)) + h[:, None]
            gp1 = 0.5 / (u * u + 1.0) ** 1.5
            du = TM @ Sc + np.outer(mb, dbcd_emp) + np.outer(Ec, interp_mat(dcad_l, tc)) + np.outer(Et, interp_mat(dtll_l, tc))
            return R[:, None] * gp1 * du + D[:, None] * (Sc @ Lap.T) - lam[:, None] * Sc - 2.0 * D[:, None] * (Yc @ Lap.T)
        k1 = _rs(traj[k], k * dt, S)
        k2 = _rs(traj[k + 1], (k + 1) * dt, S + dt * k1)
        S = S + 0.5 * dt * (k1 + k2)
    return S

for rname, (cm, tm, mm) in lyap_regimes:
    if rname.startswith("Baseline"):
        rnc7, rfc7 = lyap_res[("JointMat", "NoCross")], lyap_res[("JointMat", "FullCross")]
    elif rname.startswith("All x/L"):
        rnc7, rfc7 = lyap_res[("BcdOnly", "NoCross")], lyap_res[("BcdOnly", "FullCross")]
    else:
        rnc7 = lyapunov_analytic(c07, 2.5, 0.5, True, M_diag, True, cm, tm, mm)
        rfc7 = lyapunov_analytic(c07, 2.5, 0.5, True, M_full, True, cm, tm, mm)
    fc7 = factorial_2x2(sb_m(rnc7["S"], rnc7["Sig_tot"]), sb_m(rfc7["S"], rnc7["Sig_tot"]),
                        sb_m(rnc7["S"], rfc7["Sig_tot"]), sb_m(rfc7["S"], rfc7["Sig_tot"]))
    rows5 = []
    for cid, c in sorted(scR1b.items()):
        Snc = solve_S_heun(c, M_diag, cm, tm, mm)
        Sfc = solve_S_heun(c, M_full, cm, tm, mm)
        Sig_nc, Sig_fc = sig_cache_5[cid]
        fc5 = factorial_2x2(sb_m(Snc, Sig_nc), sb_m(Sfc, Sig_nc), sb_m(Snc, Sig_fc), sb_m(Sfc, Sig_fc))
        rows5.append((sb_m(Snc, Sig_nc), sb_m(Sfc, Sig_fc), fc5["tot"], fc5["fA_0"], fc5["fB_1"], fc5["fB_0"], fc5["fA_1"],
                      fc5["shap_A"], fc5["shap_B"], fc5["share_A"], fc5["share_B"], fc5["inter"]))
    m5 = np.median(rows5, axis=0)
    print(f"    {rname:26s} | ScR1b_007: rms|s| {rnc7['rms_s']:5.1f}->{rfc7['rms_s']:5.1f} (x{rfc7['rms_s']/rnc7['rms_s']:.3f}), "
          f"dIm {rnc7['dI_mean']:.5f}->{rfc7['dI_mean']:.5f} (x{rfc7['dI_mean']/rnc7['dI_mean']:.3f}), "
          f"dIv {rnc7['dI_var']:.5f}->{rfc7['dI_var']:.5f} (x{rfc7['dI_var']/rnc7['dI_var']:.3f})")
    print(f"      Cor1A ScR1b_007: OrdA(s=x{fc7['fA_0']:.3f}, Sig=x{fc7['fB_1']:.3f} [{1/fc7['fB_1']:.2f}x]), "
          f"OrdB(Sig=x{fc7['fB_0']:.3f} [{1/fc7['fB_0']:.2f}x], s=x{fc7['fA_1']:.3f}) | "
          f"Shap(s=x{fc7['shap_A']:.3f} [{fc7['share_A']:.1f}%], Sig=x{fc7['shap_B']:.3f} [{fc7['share_B']:.1f}%]), syn={1/fc7['inter']:.2f}x")
    print(f"      Cor1A 5-circ med: dIm {m5[0]:.5f}->{m5[1]:.5f} (x{m5[2]:.3f}) | OrdA Sig={1/m5[4]:.2f}x, OrdB Sig={1/m5[5]:.2f}x | "
          f"Shap(s=x{m5[7]:.3f} [{m5[9]:.1f}%], Sig=x{m5[8]:.3f} [{m5[10]:.1f}%]), syn={1/m5[11]:.2f}x")
    if rname.startswith("All x/L"):
        assert abs(rfc7["dI_mean"] - 0.08133) < 1e-4 and fc7["share_B"] > 80.0 and m5[10] > 80.0


# Exact central-FD cross-check of analytical Lyapunov PDE (Sigma & Q=dSigma/dlnL) on ScR1b_007
def lyap_fd_check(c, ratio=1.0, M_mask=M_full, dt=0.5):
    R, T, mb, Ec, Et, h, D, lam = gp(c)
    TM = T * M_mask
    ns = int(round(46.875 / dt))
    dln = np.log(ratio)

    def w58(p, md):
        xq = xs_58 * ratio if md == "ant" else 1.0 - (1.0 - xs_58) * ratio
        y = np.interp(xq, xs_58, p)
        l, rr = xq < xs_58[0], xq > xs_58[-1]
        if np.any(l):
            y[l] = np.maximum(0.0, p[0] + (p[1] - p[0]) / (xs_58[1] - xs_58[0]) * (xq[l] - xs_58[0]))
        if np.any(rr):
            y[rr] = np.maximum(0.0, p[-1] + (p[-1] - p[-2]) / (xs_58[-1] - xs_58[-2]) * (xq[rr] - xs_58[-1]))
        return y

    bv = A_fly[4, 0] + dln * dbcd_emp
    V0 = A_fly[:4, 0].copy()
    if ratio != 1.0:
        V0[0] = w58(A_fly[0, 0], "post")
    c9 = np.array([w58(A_fly[5, ti], "ant") for ti in range(9)]) if ratio != 1.0 else A_fly[5]
    t9 = np.array([w58(A_fly[6, ti], "post") for ti in range(9)]) if ratio != 1.0 else A_fly[6]
    Vr = A_fly[:4, 0].copy()
    V = V0.copy()
    N = 4 * Nx
    W = np.zeros((N, Nx))
    Si = np.zeros((N, N))
    I_n = (2.5**2) * np.eye(N)
    ds = ratio ** (-2.0)
    idx = np.arange(Nx)
    D_ds = D * ds

    def rhs(Y, Yref, t, pert):
        if pert:
            cv, tv = interp_mat(c9, t), interp_mat(t9, t)
            u = (T @ Y if np.all(M_mask == 1.0) else TM @ Y + (T - TM) @ Yref) + np.outer(mb, bv) + np.outer(Ec, cv) + np.outer(Et, tv) + h[:, None]
            return R[:, None] * (0.5 * (u / np.sqrt(u * u + 1) + 1)) + D_ds[:, None] * (Y @ Lap.T) - lam[:, None] * Y
        cv, tv = interp_mat(A_fly[5], t), interp_mat(A_fly[6], t)
        u = T @ Y + np.outer(mb, A_fly[4, 0]) + np.outer(Ec, cv) + np.outer(Et, tv) + h[:, None]
        return R[:, None] * (0.5 * (u / np.sqrt(u * u + 1) + 1)) + D[:, None] * (Y @ Lap.T) - lam[:, None] * Y

    def jb(Y, Yref, t):
        cv, tv = interp_mat(c9, t), interp_mat(t9, t)
        u = (T @ Y if np.all(M_mask == 1.0) else TM @ Y + (T - TM) @ Yref) + np.outer(mb, bv) + np.outer(Ec, cv) + np.outer(Et, tv) + h[:, None]
        w1 = R[:, None] * (0.5 / (u * u + 1.0) ** 1.5)
        Jloc = TM[:, :, None] * w1[:, None, :]
        B = np.zeros((N, Nx))
        for a in range(4):
            B[a * Nx + idx, idx] = w1[a] * mb[a]
        return Jloc, B

    for k in range(ns):
        t0k, t1k = k * dt, (k + 1) * dt
        k1r = rhs(Vr, Vr, t0k, False)
        k1v = rhs(V, Vr, t0k, True)
        J1, B1 = jb(V, Vr, t0k)
        k1w = _apply_J(J1, D_ds, lam, W) + B1
        tmp1 = _apply_J(J1, D_ds, lam, Si)
        k1s = tmp1 + tmp1.T + I_n
        Vrp, Vp, Wp, Sp = Vr + dt * k1r, V + dt * k1v, W + dt * k1w, Si + dt * k1s
        k2r = rhs(Vrp, Vrp, t1k, False)
        k2v = rhs(Vp, Vrp, t1k, True)
        J2, B2 = jb(Vp, Vrp, t1k)
        k2w = _apply_J(J2, D_ds, lam, Wp) + B2
        tmp2 = _apply_J(J2, D_ds, lam, Sp)
        k2s = tmp2 + tmp2.T + I_n
        Vr += 0.5 * dt * (k1r + k2r)
        V += 0.5 * dt * (k1v + k2v)
        W += 0.5 * dt * (k1w + k2w)
        Si += 0.5 * dt * (k1s + k2s)
    return V, W @ (Sigma_bcd0 + dln * Q_bcd) @ W.T + Si


r_fc = lyap_res[("JointMat", "FullCross")]
eps_l = 1e-3
V0l, S0l = lyap_fd_check(c07, 1.0, M_full, 0.5)
Vpl, Spl = lyap_fd_check(c07, np.exp(eps_l), M_full, 0.5)
Vml, Sml = lyap_fd_check(c07, np.exp(-eps_l), M_full, 0.5)
s_lfd = (Vpl - Vml) / (2 * eps_l)
Q_lfd = (Spl - Sml) / (2 * eps_l)
dIm_fd = float(pref_b * np.mean([s_lfd[:, i] @ np.linalg.inv(S0l[np.ix_([a * Nx + i for a in range(4)], [a * Nx + i for a in range(4)])]) @ s_lfd[:, i] for i in range(Nx)]))


def _trA2(i):
    ii = [a * Nx + i for a in range(4)]
    A = np.linalg.inv(S0l[np.ix_(ii, ii)]) @ Q_lfd[np.ix_(ii, ii)]
    return 0.5 * float(np.trace(A @ A))


dIv_fd = float(pref_b * np.mean([_trA2(i) for i in range(Nx)]))
rel_m_l = abs(dIm_fd - r_fc["dI_mean"]) / r_fc["dI_mean"]
rel_v_l = abs(dIv_fd - r_fc["dI_var"]) / r_fc["dI_var"]
print(f"\n  Lyapunov Analytic vs Central-FD check (ScR1b_007 FullCross): dI_m={r_fc['dI_mean']:.5f} vs FD={dIm_fd:.5f} (rel={rel_m_l:.2e}) | dI_v={r_fc['dI_var']:.5f} vs FD={dIv_fd:.5f} (rel={rel_v_l:.2e})")
assert rel_m_l < 0.01 and rel_v_l < 0.02

# Fresh non-duplicated GP-Bcd Monte Carlo (N=5000 on ScR1b_007, LogNorm-GP vs Add-GP, plus 5-circuit check at N=3000)
log_bcd_emp = np.log(np.maximum(bcd_emp_fly, 1e-3))
mu_lb = log_bcd_emp.mean(0)
dlb = (dlnL_b @ (log_bcd_emp - mu_lb[None, :])) / (dlnL_b @ dlnL_b)
res_lb = log_bcd_emp - mu_lb[None, :] - np.outer(dlnL_b, dlb)
Sig_lb = (res_lb.T @ res_lb) / len(L_b)

rng_mc = np.random.default_rng(12345)
N_sim = 5000
dlnL_sim = rng_mc.normal(0.0, sig_lnL_b, size=N_sim)
L_sim = np.exp(dlnL_sim)
ev_b, U_b = np.linalg.eigh(Sigma_bcd0)
L_ch0 = U_b @ np.diag(np.sqrt(np.maximum(ev_b, 0.0)))
ev_l, U_l = np.linalg.eigh(Sig_lb)
L_chl = U_l @ np.diag(np.sqrt(np.maximum(ev_l, 0.0)))
Z_gp = rng_mc.standard_normal((N_sim, Nx))
bcd_add = np.maximum(0.0, mu_bcd_emp[None, :] + np.outer(dlnL_sim, dbcd_emp) + Z_gp @ L_ch0.T)
bcd_log = np.exp(mu_lb[None, :] + np.outer(dlnL_sim, dlb) + Z_gp @ L_chl.T)


def warp58_batch(prof, ratios, mode):
    out = np.empty((len(ratios), Nx))
    for e, r in enumerate(ratios):
        xq = xs_58 * r if mode == "ant" else 1.0 - (1.0 - xs_58) * r
        y = np.interp(xq, xs_58, prof)
        l, rr = xq < xs_58[0], xq > xs_58[-1]
        if np.any(l):
            y[l] = np.maximum(0.0, prof[0] + (prof[1] - prof[0]) / (xs_58[1] - xs_58[0]) * (xq[l] - xs_58[0]))
        if np.any(rr):
            y[rr] = np.maximum(0.0, prof[-1] + (prof[-1] - prof[-2]) / (xs_58[-1] - xs_58[-2]) * (xq[rr] - xs_58[-1]))
        out[e] = y
    return out


V0_em = np.repeat(A_fly[:4, 0][None, :, :], N_sim, axis=0)
V0_em[:, 0, :] = warp58_batch(A_fly[0, 0], L_sim, "post")
cad9_em = np.array([warp58_batch(A_fly[5, ti], L_sim, "ant") for ti in range(9)]).transpose(1, 0, 2)
tll9_em = np.array([warp58_batch(A_fly[6, ti], L_sim, "post") for ti in range(9)]).transpose(1, 0, 2)


def sim_sde_batch(c, L_rat, b_em, V0e, c9e, t9e, Mm, Vref_tr=None, sig_int=2.5, dt_u=0.25, clip_z=True, seed=777):
    rng = np.random.default_rng(seed)
    R, T, mb, Ec, Et, h, D, lam = gp(c)
    TM = T * Mm
    Toff = T - TM
    ns = int(round(46.875 / dt_u))
    tg = np.linspace(0, 46.875, ns + 1)
    E = len(L_rat)
    V = np.ascontiguousarray(V0e.transpose(1, 0, 2), dtype=np.float64)
    ds = (D[:, None] * (L_rat ** (-2.0))[None, :])[:, :, None]
    mb_b = mb[:, None, None] * b_em[None, :, :]
    sqdt = sig_int * np.sqrt(dt_u)
    has_off = (Vref_tr is not None) and np.any(Toff != 0.0)
    R3 = R[:, None, None]
    lam3 = lam[:, None, None]
    h3 = h[:, None, None]
    Ec3 = Ec[:, None, None]
    Et3 = Et[:, None, None]
    lap = np.empty_like(V)
    for k in range(ns):
        t = tg[k]
        if t <= 0:
            cv, tv = c9e[:, 0, :], t9e[:, 0, :]
        elif t >= 46.875:
            cv, tv = c9e[:, -1, :], t9e[:, -1, :]
        else:
            ix = np.searchsorted(tt_fly, t) - 1
            w = (t - tt_fly[ix]) / (tt_fly[ix + 1] - tt_fly[ix])
            cv = (1 - w) * c9e[:, ix, :] + w * c9e[:, ix + 1, :]
            tv = (1 - w) * t9e[:, ix, :] + w * t9e[:, ix + 1, :]
        u = (TM @ V.reshape(4, E * Nx)).reshape(4, E, Nx) + mb_b + Ec3 * cv[None, :, :] + Et3 * tv[None, :, :] + h3
        if has_off:
            u += (Toff @ Vref_tr[k])[:, None, :]
        g = 0.5 * (u / np.sqrt(u * u + 1.0) + 1.0)
        lap[:, :, 1:-1] = V[:, :, :-2] - 2.0 * V[:, :, 1:-1] + V[:, :, 2:]
        lap[:, :, 0] = V[:, :, 1] - V[:, :, 0]
        lap[:, :, -1] = V[:, :, -2] - V[:, :, -1]
        V += dt_u * (R3 * g + ds * lap - lam3 * V) + sqdt * rng.standard_normal(V.shape)
        if clip_z:
            np.maximum(V, 0.0, out=V)
    return V.transpose(1, 0, 2)


def wt_traj_dt(c, dt_u=0.25):
    Vg, _ = solve_nl_rk4(c)
    step = int(round(dt_u / dt_rk))
    return Vg[::step]


print("\n  Fresh Non-Duplicated GP-Bcd Monte Carlo on ScR1b_007 (zero bootstrap duplication):")
Vref07 = wt_traj_dt(c07, 0.25)
mc_store = {}
for blbl, barr, clp in [("LogNorm-GP (clip)", bcd_log, True), ("Add-GP (unclip)", bcd_add, False)]:
    for clbl, Mm, vr in [("NoCross", M_diag, Vref07), ("FullCross", M_full, None)]:
        Vout = sim_sde_batch(c07, L_sim, barr, V0_em, cad9_em, tll9_em, Mm, vr, 2.5, 0.25, clp, 777)
        Xs = Vout.transpose(0, 2, 1)
        for nsub in [582, 2000, 5000]:
            rw = wbc_decomp(Xs[:nsub], L_sim[:nsub], nL=5, copula=False)
            cw = wbc_decomp(Xs[:nsub], L_sim[:nsub], nL=5, copula=True)
            mc_store[(blbl, clbl, nsub)] = (rw, cw)
            if nsub in (582, 5000):
                print(f"    {blbl:17s} {clbl:9s} N={nsub:4d}: Raw(M={rw['mean']:.4f},V={rw['var']:.4f}) | Cop(M={cw['mean']:.4f},V={cw['var']:.4f})")

assert mc_store[("Add-GP (unclip)", "FullCross", 582)][1]["var"] < mc_store[("Add-GP (unclip)", "NoCross", 582)][1]["var"]
assert mc_store[("Add-GP (unclip)", "FullCross", 5000)][1]["var"] > mc_store[("Add-GP (unclip)", "NoCross", 5000)][1]["var"]
assert mc_store[("LogNorm-GP (clip)", "FullCross", 5000)][1]["var"] < mc_store[("LogNorm-GP (clip)", "NoCross", 5000)][1]["var"]
assert mc_store[("LogNorm-GP (clip)", "FullCross", 5000)][0]["var"] > mc_store[("LogNorm-GP (clip)", "NoCross", 5000)][0]["var"]

print("  All 5 Scaled_R1b circuits (fresh LogNorm-GP Bcd, N=3000):")
n_5c = 3000
cop_drops, raw_rises, mean_drops = [], [], []
for cid, c in sorted(scR1b.items()):
    vrc = wt_traj_dt(c, 0.25)
    Vnc = sim_sde_batch(c, L_sim[:n_5c], bcd_log[:n_5c], V0_em[:n_5c], cad9_em[:n_5c], tll9_em[:n_5c], M_diag, vrc, 2.5, 0.25, True, 777).transpose(0, 2, 1)
    Vfc = sim_sde_batch(c, L_sim[:n_5c], bcd_log[:n_5c], V0_em[:n_5c], cad9_em[:n_5c], tll9_em[:n_5c], M_full, None, 2.5, 0.25, True, 777).transpose(0, 2, 1)
    r_nc5, c_nc5 = wbc_decomp(Vnc, L_sim[:n_5c], 5, False), wbc_decomp(Vnc, L_sim[:n_5c], 5, True)
    r_fc5, c_fc5 = wbc_decomp(Vfc, L_sim[:n_5c], 5, False), wbc_decomp(Vfc, L_sim[:n_5c], 5, True)
    pct_c = 100.0 * (c_fc5["var"] - c_nc5["var"]) / c_nc5["var"]
    pct_m = 100.0 * (c_fc5["mean"] - c_nc5["mean"]) / c_nc5["mean"]
    cop_drops.append(pct_c)
    raw_rises.append(r_fc5["var"] - r_nc5["var"])
    mean_drops.append(pct_m)
    print(f"    ScR1b_{cid}: Cop M {c_nc5['mean']:.4f}->{c_fc5['mean']:.4f} ({pct_m:+.1f}%), Cop V {c_nc5['var']:.4f}->{c_fc5['var']:.4f} ({pct_c:+.1f}%), Raw V {r_nc5['var']:.4f}->{r_fc5['var']:.4f}")
assert all(m < -35.0 for m in mean_drops) and all(r > 0.0 for r in raw_rises) and np.median(cop_drops) > -20.0
print(f"    5-circuit median: Cop M {np.median(mean_drops):+.1f}% (5/5 drop), Cop V {np.median(cop_drops):+.1f}% (near-neutral; 5/5 rise Raw V)")


# =============================================================================
# SECTION 5: PETKOVA MUTANT AUDIT (#9890 BUG) + COMPLETE 7-MUTANT LYAPUNOV
#            VARIABILITY AUDIT (POINT 2) + NIKOLIC vs WU/XU AFFINE LAW
# =============================================================================
print("\n" + "=" * 76)
print("SECTION 5: PURE PETKOVA AUDIT, ALL-7 MUTANT LYAPUNOV & NIKOLIC vs WU/XU LAW")
print("=" * 76)

cad_u = np.repeat(A_fly[5].max(axis=1, keepdims=True), Nx, axis=1)
mhb_u = np.full(Nx, A_fly[0, 0, 0])
pet_order_manu = [0, 3, 1, 2]  # pet is [Hb, Gt, Kni, Kr] -> Manu is [Hb, Kr, Gt, Kni]

pet_eval_list = ["wt", "etsl", "osk", "bcdE1", "bcd_tsl", "bcd_osk", "bcd_only", "bcd_nos_tsl"]
pet_targets_pure, pet_targets_mix = {}, {}
for mn in pet_eval_list:
    G_all = pet[f"{mn}_G"].astype(np.float64)
    gt_all = pet[f"{mn}_gt"]
    gt_use = 1 if mn == "wt" else 2
    sub_p = G_all[gt_all == gt_use]
    arr_p = np.array([np.interp(xs_58, xs100, sub_p[:, :, gi].mean(0)) for gi in pet_order_manu])
    arr_m = np.array([np.interp(xs_58, xs100, G_all[:, :, gi].mean(0)) for gi in pet_order_manu])
    pet_targets_pure[mn] = (len(sub_p), arr_p)
    pet_targets_mix[mn] = (len(G_all), arr_m)

wt_arr = pet_targets_pure["wt"][1]
r_mix_wt = float(np.mean([np.corrcoef(pet_targets_mix["bcdE1"][1][g], wt_arr[g])[0, 1] for g in range(4)]))
r_mix_mut = float(np.mean([np.corrcoef(pet_targets_mix["bcdE1"][1][g], pet_targets_pure["bcdE1"][1][g])[0, 1] for g in range(4)]))
print(f"  [5A] #9890 Petkova mixing audit (bcdE1): r(mixed, WT)={r_mix_wt:.3f} vs r(mixed, pure gt==2)={r_mix_mut:.3f}")
assert r_mix_wt > 0.90 and r_mix_mut < 0.20

for flbl, fam in [("POL23", pol23), ("Scaled_R1b", scR1b)]:
    r_p7, r_m7 = [], []
    row_str = []
    for mn in pet_eval_list:
        Vs = []
        for cid, c in sorted(fam.items()):
            V0m, bm, cm, tm = A_fly[:4, 0].copy(), A_fly[4, 0].copy(), A_fly[5].copy(), A_fly[6].copy()
            if mn == "etsl":
                tm[:] = 0
            elif mn == "osk":
                V0m[0] = mhb_u
            elif mn == "bcdE1":
                bm[:] = 0; cm[:] = cad_u; V0m[0] *= 0.5
            elif mn == "bcd_tsl":
                bm[:] = 0; cm[:] = cad_u; tm[:] = 0; V0m[0] *= 0.5
            elif mn == "bcd_osk":
                bm[:] = 0; cm[:] = cad_u; V0m[0] = mhb_u * 0.5
            elif mn == "bcd_only":
                tm[:] = 0; V0m[0] = mhb_u
            elif mn == "bcd_nos_tsl":
                bm[:] = 0; cm[:] = cad_u; tm[:] = 0; V0m[0] = mhb_u * 0.5
            Vs.append(solve_nl_rk4(c, V0m, bm, cm, tm)[0][-1])
        Vm = np.median(Vs, axis=0)
        rp = float(np.nanmean([np.corrcoef(pet_targets_pure[mn][1][g], Vm[g])[0, 1] for g in range(4)]))
        rm = float(np.nanmean([np.corrcoef(pet_targets_mix[mn][1][g], Vm[g])[0, 1] for g in range(4)]))
        if mn != "bcd_nos_tsl":
            r_p7.append(rp)
            r_m7.append(rm)
        row_str.append(f"{mn}={rp:+.3f}(mix:{rm:+.3f})")
    print(f"  {flbl:10s} 7-gen mean_r: PURE={np.mean(r_p7):.3f} (vs MIXED={np.mean(r_m7):.3f}) | " + ", ".join(row_str[:4]))
    print("             " + ", ".join(row_str[4:]))


# 5B. Complete ALL-7 Mutant Out-of-Sample Lyapunov Prediction (explicitly including bcd_osk!)
def lyap_mut_sd(c, V0m, bm, cm, tm, use_bcd_n=True, dt=0.5):
    R, T, mb, Ec, Et, h, D, lam = gp(c)
    ns = int(round(46.875 / dt))
    V = V0m.copy()
    N = 4 * Nx
    W = np.zeros((N, Nx))
    Si = np.zeros((N, N))
    I_n = (2.5**2) * np.eye(N)
    idx = np.arange(Nx)
    mb_b = np.outer(mb, bm)

    def rhs(Y, t):
        u = T @ Y + mb_b + np.outer(Ec, interp_mat(cm, t)) + np.outer(Et, interp_mat(tm, t)) + h[:, None]
        return R[:, None] * (0.5 * (u / np.sqrt(u * u + 1) + 1)) + D[:, None] * (Y @ Lap.T) - lam[:, None] * Y

    def jb(Y, t):
        u = T @ Y + mb_b + np.outer(Ec, interp_mat(cm, t)) + np.outer(Et, interp_mat(tm, t)) + h[:, None]
        w1 = R[:, None] * (0.5 / (u * u + 1.0) ** 1.5)
        Jloc = T[:, :, None] * w1[:, None, :]
        B = np.zeros((N, Nx))
        for a in range(4):
            B[a * Nx + idx, idx] = w1[a] * mb[a]
        return Jloc, B

    for k in range(ns):
        t0k, t1k = k * dt, (k + 1) * dt
        k1v = rhs(V, t0k)
        J1, B1 = jb(V, t0k)
        k1w = _apply_J(J1, D, lam, W) + B1
        tmp1 = _apply_J(J1, D, lam, Si)
        k1s = tmp1 + tmp1.T + I_n
        Vp, Wp, Sp = V + dt * k1v, W + dt * k1w, Si + dt * k1s
        k2v = rhs(Vp, t1k)
        J2, B2 = jb(Vp, t1k)
        k2w = _apply_J(J2, D, lam, Wp) + B2
        tmp2 = _apply_J(J2, D, lam, Sp)
        k2s = tmp2 + tmp2.T + I_n
        V += 0.5 * dt * (k1v + k2v)
        W += 0.5 * dt * (k1w + k2w)
        Si += 0.5 * dt * (k1s + k2s)
    Stot = (W @ Sigma_bcd0 @ W.T if use_bcd_n else 0.0) + Si
    gv = np.gradient(V, xs_58, axis=1).ravel()
    gn = float(np.linalg.norm(gv))
    u_sh = gv / (gn + 1e-12)
    proj_sd = float(np.sqrt(max(u_sh @ Stot @ u_sh, 0.0)))
    return proj_sd / (gn + 1e-12), gn, proj_sd


mnames7 = [m for m, _ in mut_keys]
print("\n  [5B] Complete ALL-7 Mutant Out-of-Sample Lyapunov Shift-Mode SD/WT vs Pure Petkova Data:")
for flbl, cids in [("POL23 (matched 5)", [pol23[k] for k in sorted(scR1b.keys())]),
                   ("Scaled_R1b (5)", [scR1b[k] for k in sorted(scR1b.keys())])]:
    out_r = {mn: [] for mn in mnames7}
    out_g = {mn: [] for mn in mnames7}
    out_num = {mn: [] for mn in mnames7}
    wt_s = []
    for c in cids:
        sd0, gn0, num0 = lyap_mut_sd(c, A_fly[:4, 0], A_fly[4, 0], A_fly[5], A_fly[6], True)
        wt_s.append(sd0)
        for mn in mnames7:
            V0m, bm, cm, tm = A_fly[:4, 0].copy(), A_fly[4, 0].copy(), A_fly[5].copy(), A_fly[6].copy()
            no_b = mn in ("bcdE1", "bcd_tsl", "bcd_osk", "bcd_nos_tsl")
            if mn == "etsl":
                tm[:] = 0
            elif mn == "osk":
                V0m[0] = mhb_u
            elif mn == "bcdE1":
                bm[:] = 0; cm[:] = cad_u; V0m[0] *= 0.5
            elif mn == "bcd_tsl":
                bm[:] = 0; cm[:] = cad_u; tm[:] = 0; V0m[0] *= 0.5
            elif mn == "bcd_osk":
                bm[:] = 0; cm[:] = cad_u; V0m[0] = mhb_u * 0.5
            elif mn == "bcd_only":
                tm[:] = 0; V0m[0] = mhb_u
            elif mn == "bcd_nos_tsl":
                bm[:] = 0; cm[:] = cad_u; tm[:] = 0; V0m[0] = mhb_u * 0.5
            sdm, gnm, numm = lyap_mut_sd(c, V0m, bm, cm, tm, not no_b)
            out_r[mn].append(sdm / sd0)
            out_g[mn].append(gnm / gn0)
            out_num[mn].append(numm / num0)
    print(f"    {flbl:18s} (WT SD_sh={100*np.median(wt_s):.2f}%EL):")
    for mn in mnames7:
        print(f"      {mn:12s}: Emp={emp_cube_ratios[mn]:.2f}x (|g'|={emp_cube_gnorms[mn]:.2f}x, num={emp_cube_nums[mn]:.2f}x) | "
              f"Mod={np.median(out_r[mn]):.2f}x (|g'|={np.median(out_g[mn]):.2f}x, num={np.median(out_num[mn]):.2f}x)")
    emp7 = [emp_cube_ratios[m] for m in mnames7]
    mod7 = [float(np.median(out_r[m])) for m in mnames7]
    rho7, p7 = spearmanr(emp7, mod7)
    tau7, _ = kendalltau(emp7, mod7)
    m6p = [m for m in mnames7 if m != "bcd_nos_tsl"]
    rho6p, p6p = spearmanr([emp_cube_ratios[m] for m in m6p], [float(np.median(out_r[m])) for m in m6p])
    m6_no_bo = [m for m in mnames7 if m != "bcd_osk"]
    rho6_nb, p6_nb = spearmanr([emp_cube_ratios[m] for m in m6_no_bo], [float(np.median(out_r[m])) for m in m6_no_bo])
    print(f"      Rank correlation: All 7 Spearman rho={rho7:+.3f} (p={p7:.3f}, tau={tau7:+.3f}) | "
          f"6 patterned (incl bcd_osk) rho={rho6p:+.3f} (p={p6p:.3f}) | 6 excl bcd_osk rho={rho6_nb:+.3f} (p={p6_nb:.3f})")
    if flbl.startswith("Scaled"):
        assert abs(np.median(out_r["bcd_osk"]) - 2.36) < 0.03 and p7 > 0.05
    else:
        assert abs(np.median(out_r["bcd_osk"]) - 3.85) < 0.03 and p7 > 0.05

# 5C. Exact Affine Bcd-Dosage Law & Nikolic vs Wu/Xu P_A / P_lambda Test (+20% L)
B_SPECS = [
    ("Hb_ap", 0, 0.36, 0.58, "down"), ("Kr_a", 1, 0.36, 0.54, "up"),
    ("Kr_p", 1, 0.48, 0.68, "down"), ("Kni_a", 3, 0.50, 0.66, "up"),
    ("Kni_p", 3, 0.58, 0.78, "down"), ("Gt_pa", 2, 0.56, 0.76, "up"),
    ("Gt_pp", 2, 0.70, 0.88, "down"), ("Hb_pa", 0, 0.70, 0.88, "up"),
]


def ext_b(p, xs, x0, x1, dr):
    m = (xs >= x0) & (xs <= x1)
    pp, xx = p[m], xs[m]
    if pp.max() - pp.min() < 15.0:
        return np.nan
    th = 0.5 * (pp.max() + pp.min())
    for k in range(len(pp) - 1):
        if dr == "down" and pp[k] >= th and pp[k + 1] < th:
            return float(xx[k] + (th - pp[k]) / (pp[k + 1] - pp[k]) * (xx[k + 1] - xx[k]))
        if dr == "up" and pp[k] <= th and pp[k + 1] > th:
            return float(xx[k] + (th - pp[k]) / (pp[k + 1] - pp[k]) * (xx[k + 1] - xx[k]))
    return np.nan


def warp_ab(prof, ratio, mode, alpha=0.0, beta_l=0.0):
    xq = xs_58 * (ratio ** (1.0 - beta_l)) if mode == "ant" else (1.0 - (1.0 - xs_58) * (ratio ** (1.0 - beta_l)) if mode == "post" else xs_58)
    y = np.interp(xq, xs_58, prof)
    l, r = xq < xs_58[0], xq > xs_58[-1]
    if np.any(l):
        y[l] = np.maximum(0.0, prof[0] + (prof[1] - prof[0]) / (xs_58[1] - xs_58[0]) * (xq[l] - xs_58[0]))
    if np.any(r):
        y[r] = np.maximum(0.0, prof[-1] + (prof[-1] - prof[-2]) / (xs_58[-1] - xs_58[-2]) * (xq[r] - xs_58[-1]))
    return y * (ratio**alpha) if alpha != 0.0 else y


print("\n  [5C] Nikolic Inbred vs Wu/Xu P_A & P_lambda (+20% L) & Exact Bcd-Dosage Sensitivity:")
for flbl, fam in [("POL23", pol23), ("Scaled_R1b", scR1b)]:
    dxi = {b[0]: [] for b in B_SPECS}
    for cid, c in sorted(fam.items()):
        Vh = solve_nl_rk4(c, bcd=A_fly[4, 0] * np.exp(0.05))[0][-1]
        Vl = solve_nl_rk4(c, bcd=A_fly[4, 0] * np.exp(-0.05))[0][-1]
        for bn, gi, x0, x1, dr in B_SPECS:
            bh, bl = ext_b(Vh[gi], xs_58, x0, x1, dr), ext_b(Vl[gi], xs_58, x0, x1, dr)
            if np.isfinite(bh) and np.isfinite(bl):
                dxi[bn].append((bh - bl) / 0.10)
    print(f"    {flbl:10s} d(xi)/dlnA_Bcd: Hb_ap={np.median(dxi['Hb_ap']):+.3f}, Kr_p={np.median(dxi['Kr_p']):+.3f}, "
          f"Kni_p={np.median(dxi['Kni_p']):+.3f}, Gt_pp={np.median(dxi['Gt_pp']):+.3f}")
    for rlbl, ab, bl in [("Nikolic(a=+0.82,b=0)", 0.82, 0.0), ("Wu_PA(a=+2.50,b=0)", 2.50, 0.0), ("Xu_Plam(a=-0.20,b=1)", -0.20, 1.0)]:
        S_k = {b[0]: [] for b in B_SPECS}
        rmsS = []
        for cid, c in sorted(fam.items()):
            V0 = solve_nl_rk4(c)[0][-1]
            V0w = A_fly[:4, 0].copy()
            V0w[0] = warp_ab(A_fly[0, 0], 1.2, "post")
            bw = warp_ab(A_fly[4, 0], 1.2, "ant", ab, bl)
            cw = np.array([warp_ab(A_fly[5, ti], 1.2, "ant", 0.0, bl) for ti in range(9)])
            tw = np.array([warp_ab(A_fly[6, ti], 1.2, "post") for ti in range(9)])
            V1 = solve_nl_rk4(c, V0w, bw, cw, tw, 1.2 ** (-2.0))[0][-1]
            ss = []
            for bn, gi, x0, x1, dr in B_SPECS:
                b0, b1 = ext_b(V0[gi], xs_58, x0, x1, dr), ext_b(V1[gi], xs_58, x0, x1, dr)
                if np.isfinite(b0) and np.isfinite(b1):
                    sv = (b1 - b0) / np.log(1.2)
                    S_k[bn].append(sv)
                    ss.append(sv)
            rmsS.append(np.sqrt(np.mean(np.array(ss) ** 2)))
        print(f"      {rlbl:22s}: rms|S|={np.median(rmsS):.4f} | Hb_ap={np.median(S_k['Hb_ap']):+.3f}, "
              f"Kr_p={np.median(S_k['Kr_p']):+.3f}, Kni_p={np.median(S_k['Kni_p']):+.3f}")
    if flbl == "Scaled_R1b":
        print("      [Cross-check: Wu 2015 simulation convention (x/L-scaled Cad, Tll, mHb; only Bcd perturbed)]:")
        for rlbl, ab, bl in [("Nikolic(a=+0.82,b=0)", 0.82, 0.0), ("Wu_PA(a=+2.50,b=0)", 2.50, 0.0), ("Xu_Plam(a=-0.20,b=1)", -0.20, 1.0)]:
            S_k_sc = {b[0]: [] for b in B_SPECS}
            rmsS_sc = []
            for cid, c in sorted(fam.items()):
                V0 = solve_nl_rk4(c)[0][-1]
                bw = warp_ab(A_fly[4, 0], 1.2, "ant", ab, bl)
                V1 = solve_nl_rk4(c, A_fly[:4, 0].copy(), bw, A_fly[5], A_fly[6], 1.2 ** (-2.0))[0][-1]
                ss = []
                for bn, gi, x0, x1, dr in B_SPECS:
                    b0, b1 = ext_b(V0[gi], xs_58, x0, x1, dr), ext_b(V1[gi], xs_58, x0, x1, dr)
                    if np.isfinite(b0) and np.isfinite(b1):
                        sv = (b1 - b0) / np.log(1.2)
                        S_k_sc[bn].append(sv)
                        ss.append(sv)
                rmsS_sc.append(np.sqrt(np.mean(np.array(ss) ** 2)))
            print(f"        {rlbl:22s}: rms|S|={np.median(rmsS_sc):.4f} | Hb_ap={np.median(S_k_sc['Hb_ap']):+.3f}, "
                  f"Kr_p={np.median(S_k_sc['Kr_p']):+.3f}, Kni_p={np.median(S_k_sc['Kni_p']):+.3f}")

print(f"\nALL ASSERTIONS PASSED. Total elapsed: {time.time() - t_start:.2f}s")
