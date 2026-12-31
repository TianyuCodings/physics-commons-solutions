#!/usr/bin/env python3
"""
Self-contained offline verification suite for PC-000792 (PC-792):
"Molecular basis of the bacterial cell-size adder"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (deterministic, offline).
Reads compact derived CSV tables from ./data/ extracted from opened primary sources:
  - data/nieto2024_str1_str7.csv     (Nieto et al. 2024, Zenodo 10.5281/zenodo.3951080)
  - data/si2019_causal_lineages.csv  (Si et al. 2019 Data S1, 2019FSGLT.xlsx)
  - data/witz2019_lineages.csv       (Witz et al. 2019 eLife, Fig1_2_3.csv)
  - data/letreut2021_uracil.csv      (Le Treut et al. 2021, 2020GLTFSDL.xlsx)

Reproduces and asserts every analytical theorem, matched-condition numerical
master-equation noise-signature check (including exact LNA zero-crossings and
observable-matched comparisons), filtered AND unfiltered multi-start marginal
MLE/AIC/BIC comparison, gentle-trim sensitivity check, joint conditional MLE
and permutation test (including the exact 9-condition doubling-time span and
Str4 replication-overlap audit), Männik et al. (2024) two-lognormal surrogate
noise-width sweep and Michaelis-Menten no-go bound, and calibrated lineage
counterfactual reported in SOLUTION.md and CHANGES.md.
"""

import csv
import math
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq, minimize
from scipy.special import gammaln
from scipy.stats import binom, chi2, gamma as gamma_dist, norm, pearsonr

DATA_DIR = Path(__file__).resolve().parent / "data"
GL_X, GL_W = leggauss(20)


# =============================================================================
# Core mathematical routines
# =============================================================================
def alpha_deg_exact(rho: float, f: float) -> float:
    """Exact closed-form adder-to-sizer slope alpha(rho, f) (Theorem 1)."""
    u = 2.0 ** (-rho)
    C = rho * u * (1.0 - 2.0 * f) / (1.0 - f * u)
    sd_prime = (u + C) / (1.0 + 0.5 * C)
    return sd_prime - 1.0


def sd_ftsz_det_vec(sb: np.ndarray, rho: float, d0: float, f: float = 0.5) -> np.ndarray:
    """Solve exact deterministic FtsZ turnover map Sd - Sb*(Sb/Sd)^rho = 2*(1+rho)*d0*(1 - f*(Sb/Sd)^rho)."""
    if rho < 1e-7:
        return sb + 2.0 * (1.0 - f) * d0
    C = 2.0 * (1.0 + rho) * d0
    sd = np.maximum(sb + 0.5 * C, C)
    for _ in range(16):
        u = (sb / sd) ** rho
        F = sd - C * (1.0 - f * u) - sb * u
        dF = 1.0 + rho * (sb - f * C) * u / sd
        step = F / dF
        sd = np.maximum(sb * 1.00001, sd - step)
        if np.max(np.abs(step)) < 1e-12:
            break
    return sd


def lna_deg_moments(sb: float, M: float, rho: float, kappa: float, f: float = 0.5, binom_init: bool = False):
    """Exact closed-form Linear-Noise Approximation moments for birth-death FtsZ master equation (Theorem 2)."""
    def g(sd):
        u = (sb / sd) ** rho
        return (kappa / (1.0 + rho)) * sd + (f * M - kappa * sb / (1.0 + rho)) * u - M

    sd = brentq(g, sb * 1.00001, max(50.0, 5.0 * M / kappa + 5.0 * sb))
    A = kappa / (1.0 + rho)
    B = (f * M - A * sb) * (sb ** rho)
    t1 = ((kappa + rho * A) / (2.0 * rho + 1.0)) * (sd ** (2.0 * rho + 1.0) - sb ** (2.0 * rho + 1.0))
    t2 = B * (sd ** rho - sb ** rho)
    sig_b2 = (f * (1.0 - f) * M) if binom_init else 0.0
    var_N = sig_b2 * (sb / sd) ** (2.0 * rho) + (sd ** (-2.0 * rho)) * (t1 + t2)
    dN_ds = kappa - rho * M / sd
    var_sd = var_N / (dN_ds ** 2)
    return sd, var_sd, var_sd / (sd - sb) ** 2


def exact_me_moments(sb: float, M: int, rho: float, kappa: float, f: float = 0.5, binom_init: bool = False):
    """Direct numerical integration (RK4) of the size-transformed birth-death master equation."""
    m_idx = np.arange(M, dtype=float)
    P = binom.pmf(np.arange(M), M, f) if binom_init else np.eye(1, M, int(round(f * M)))[0]
    u_max = 6.0
    max_rate = kappa + rho * M / sb
    n_steps = max(700, int(math.ceil(u_max * max_rate * 2.0)))
    du = u_max / n_steps
    s_grid = sb + np.linspace(0.0, u_max, n_steps + 1)
    pdf = np.empty(n_steps + 1)
    pdf[0] = kappa * P[-1]

    def rhs(u, Y):
        dY = np.empty_like(Y)
        dY[0] = -kappa * Y[0]
        dY[1:] = kappa * (Y[:-1] - Y[1:])
        inv_s = rho / (sb + u)
        dY[:-1] += inv_s * (m_idx[1:] * Y[1:] - m_idx[:-1] * Y[:-1])
        dY[-1] += -inv_s * m_idx[-1] * Y[-1]
        return dY

    for n in range(n_steps):
        u = n * du
        k1 = rhs(u, P)
        k2 = rhs(u + 0.5 * du, P + 0.5 * du * k1)
        k3 = rhs(u + 0.5 * du, P + 0.5 * du * k2)
        k4 = rhs(u + du, P + du * k3)
        P = P + (du / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        pdf[n + 1] = kappa * P[-1]

    pdf = np.maximum(pdf, 0.0)
    pdf /= np.trapezoid(pdf, s_grid)
    mean_sd = float(np.trapezoid(s_grid * pdf, s_grid))
    var_sd = float(np.trapezoid(((s_grid - mean_sd) ** 2) * pdf, s_grid))
    return mean_sd, var_sd, var_sd / (mean_sd - sb) ** 2


def eval_exact_me_fz_FZ(sb_norm: np.ndarray, sd_norm: np.ndarray, M: int, rho: float, kappa: float, f: float = 0.5):
    """Evaluate direct numerical (RK4) master-equation conditional PDF & CDF at observed (sb, sd) pairs."""
    sb_grid = np.linspace(float(sb_norm.min()), float(sb_norm.max()), 60)
    m_idx = np.arange(M, dtype=float)
    P0 = np.zeros(M)
    P0[int(round(f * M))] = 1.0
    u_data = sd_norm - sb_norm
    u_max = float(np.max(u_data)) + 0.05
    max_rate = kappa + rho * M / sb_grid[0]
    n_steps = max(450, int(math.ceil(u_max * max_rate * 2.0)))
    du = u_max / n_steps
    P = np.broadcast_to(P0[:, None], (M, len(sb_grid))).copy()
    step_idx = np.clip((u_data / du).astype(int), 0, n_steps - 1)
    step_frac = (u_data / du) - step_idx
    sb_idx = np.clip(np.searchsorted(sb_grid, sb_norm) - 1, 0, len(sb_grid) - 2)
    sb_frac = (sb_norm - sb_grid[sb_idx]) / (sb_grid[sb_idx + 1] - sb_grid[sb_idx])
    pdfs = np.empty((n_steps + 1, len(sb_grid)))
    cdfs = np.empty((n_steps + 1, len(sb_grid)))
    pdfs[0] = kappa * P[-1]
    cdfs[0] = 0.0

    def rhs(u, Y):
        dY = np.empty_like(Y)
        dY[0] = -kappa * Y[0]
        dY[1:] = kappa * (Y[:-1] - Y[1:])
        inv_s = rho / (sb_grid[None, :] + u)
        dY[:-1] += inv_s * (m_idx[1:, None] * Y[1:] - m_idx[:-1, None] * Y[:-1])
        dY[-1] += -inv_s[0] * m_idx[-1] * Y[-1]
        return dY

    for n in range(n_steps):
        u = n * du
        k1 = rhs(u, P)
        k2 = rhs(u + 0.5 * du, P + 0.5 * du * k1)
        k3 = rhs(u + 0.5 * du, P + 0.5 * du * k2)
        k4 = rhs(u + du, P + du * k3)
        P = P + (du / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        pdfs[n + 1] = kappa * P[-1]
        cdfs[n + 1] = np.clip(1.0 - np.sum(P, axis=0), 0.0, 1.0)

    def interp2(arr):
        p00 = arr[step_idx, sb_idx]
        p01 = arr[step_idx, sb_idx + 1]
        p10 = arr[step_idx + 1, sb_idx]
        p11 = arr[step_idx + 1, sb_idx + 1]
        return (1.0 - step_frac) * ((1.0 - sb_frac) * p00 + sb_frac * p01) + step_frac * (
            (1.0 - sb_frac) * p10 + sb_frac * p11
        )

    return np.maximum(interp2(pdfs), 1e-300), np.clip(interp2(cdfs), 0.0, 1.0)


def lna_gamma_fz_FZ(sbn: np.ndarray, sdn: np.ndarray, M: float, d0: float, rho: float, f: float = 0.5, need_cdf: bool = True):
    """LNA-moment-matched Gamma conditional PDF (& optional CDF) for FtsZ turnover branch."""
    delta = sdn - sbn
    sd_det = sd_ftsz_det_vec(sbn, rho, d0, f=f)
    kap = M / (2.0 * d0)
    A = kap / (1.0 + rho)
    B = (f * M - A * sbn) * (sbn ** rho)
    t1 = ((kap + rho * A) / (2.0 * rho + 1.0)) * (sd_det ** (2.0 * rho + 1.0) - sbn ** (2.0 * rho + 1.0))
    t2 = B * (sd_det ** rho - sbn ** rho)
    var_N = (sd_det ** (-2.0 * rho)) * (t1 + t2)
    dN = kap - rho * M / sd_det
    if np.any(dN <= 1e-9) or np.any(var_N <= 1e-12):
        return None, None
    var_sd = var_N / (dN ** 2)
    mn_d = sd_det - sbn
    if np.any(mn_d <= 1e-6):
        return None, None
    a = (mn_d ** 2) / var_sd
    sc = var_sd / mn_d
    u = delta / sc
    pdf = np.exp((a - 1.0) * np.log(u) - u - gammaln(a)) / sc
    if not need_cdf:
        return pdf, None
    return pdf, gamma_dist.cdf(delta, a=a, scale=sc)


def partial_corr(a: np.ndarray, b: np.ndarray, Z: np.ndarray):
    Z = np.atleast_2d(Z)
    if Z.shape[0] != len(a):
        Z = Z.T
    X = np.column_stack([np.ones(len(a)), Z])
    ra = a - X @ np.linalg.lstsq(X, a, rcond=None)[0]
    rb = b - X @ np.linalg.lstsq(X, b, rcond=None)[0]
    return pearsonr(ra, rb)


def filter_nieto(arr: np.ndarray, bins: int = 11) -> np.ndarray:
    d = arr.copy()
    for _ in range(2):
        l = np.log(d[:, 0])
        d = d[np.abs(l - np.mean(l)) < 2.0 * np.std(l)]
    for _ in range(2):
        l = np.log(d[:, 1])
        d = d[np.abs(l - np.mean(l)) < 2.5 * np.std(l)]
    out = []
    for i in range(bins):
        lo, hi = np.percentile(d[:, 0], i * 100.0 / bins), np.percentile(d[:, 0], (i + 1) * 100.0 / bins)
        q = d[(d[:, 0] >= lo) & (d[:, 0] < hi)]
        la = np.log(q[:, 2])
        q = q[np.abs(la - np.mean(la)) < 3.5 * np.std(la)]
        out.append(q)
    return np.vstack(out)


def filter_joint(sb, sd, si, mu, extra=None):
    mask = (sb > 0) & (sd > sb) & (si > 0) & (mu > 0)
    for a, ks in [(sb, 2.5), (sd, 2.5), (sd - sb, 3.0), (si, 2.5), (mu, 3.0)]:
        l = np.log(a[mask])
        mask &= np.abs(np.log(a) - np.mean(l)) < ks * np.std(l)
    if extra is None:
        return sb[mask], sd[mask], si[mask], mu[mask]
    return sb[mask], sd[mask], si[mask], mu[mask], [e[mask] for e in extra]


# =============================================================================
# BLOCK 1: Theorem 1 & Theorem 2 (Exact FtsZ Turnover Slope & LNA vs Master Eq)
# =============================================================================
def run_block1():
    print("=" * 84)
    print("BLOCK 1: THEOREM 1 (EXACT SLOPE alpha(rho,f)) & THEOREM 2 (LNA vs DIRECT ME)")
    print("=" * 84)
    max_diff = 0.0
    for f in [0.0, 0.25, 0.39, 0.5]:
        for rho in [0.0, 0.12, 0.26, 0.5, 1.0, 2.0]:
            ana = alpha_deg_exact(rho, f)
            if rho == 0.0:
                assert abs(ana) < 1e-15, f"Pulsed zero-effect theorem failed: {ana}"
                continue
            d0 = (2.0 - 2.0 ** (-rho)) / (2.0 * (1.0 + rho) * (1.0 - f * 2.0 ** (-rho)))
            eps = 1e-5
            sdp = float(sd_ftsz_det_vec(np.array([1.0 + eps]), rho, d0, f)[0])
            sdm = float(sd_ftsz_det_vec(np.array([1.0 - eps]), rho, d0, f)[0])
            num = (sdp - sdm) / (2.0 * eps) - 1.0
            diff = abs(num - ana)
            max_diff = max(max_diff, diff)
            assert diff < 1e-8, f"Slope mismatch at f={f}, rho={rho}: {diff}"
            if f == 0.5:
                assert abs(ana - (2.0 ** (-rho) - 1.0)) < 1e-15
            if f == 0.0:
                assert abs(ana - ((1.0 + 0.5 * rho - 2.0 ** rho) / (2.0 ** rho + 0.5 * rho))) < 1e-15

    ratio_small_rho = math.log(2.0) / (math.log(2.0) - 0.5)
    a_half_1 = alpha_deg_exact(1.0, 0.5)
    a_zero_1 = alpha_deg_exact(1.0, 0.0)
    a_m18_lo = alpha_deg_exact(0.12, 0.39)
    a_m18_hi = alpha_deg_exact(0.26, 0.39)
    print(f"Max |alpha_num - alpha_ana| across 20 (rho, f) pairs: {max_diff:.2e}")
    print(f"Small-rho slope suppression ratio (f=1/2 vs f=0):     {ratio_small_rho:.5f}x")
    print(f"At rho=1.0: alpha(1, 0.5) = {a_half_1:+.4f} vs alpha(1, 0.0) = {a_zero_1:+.4f} (2.50x)")
    print(f"Mannik 2018 pulsed-only (rho=0, phi=0.22 => f=0.39):  alpha = {alpha_deg_exact(0.0, 0.39):+.6f}")
    print(f"Mannik 2018 basal ClpXP (rho=0.12..0.26, f=0.39):     alpha = {a_m18_lo:+.4f} .. {a_m18_hi:+.4f}")
    assert abs(ratio_small_rho - 3.58870) < 1e-4
    assert abs(a_half_1 + 0.5) < 1e-15 and abs(a_zero_1 + 0.2) < 1e-15
    assert -0.13 < a_m18_hi < a_m18_lo < -0.05

    print("\nTheorem 2 — Closed-form LNA CV2(Sb) vs Direct Numerical (RK4) Master Equation (Matched Conditions):")
    print("  (In every row, kappa = (1+rho)*M*(1 - f*2^(-rho))/(2 - 2^(-rho)) fixes deterministic S_d*(1) = 2.)")

    def kap_norm(M_val: float, rho_val: float, f_val: float) -> float:
        return (1.0 + rho_val) * M_val * (1.0 - f_val * 2.0 ** (-rho_val)) / (2.0 - 2.0 ** (-rho_val))

    def eval_noise_row(label: str, M_val: int, rho_val: float, f_val: float, bi: bool):
        kap = kap_norm(M_val, rho_val, f_val)
        sbs = [0.7, 1.0, 1.3]
        lna_cv = [lna_deg_moments(sb, M_val, rho_val, kap, f_val, bi)[2] for sb in sbs]
        me_cv = [exact_me_moments(sb, M_val, rho_val, kap, f_val, bi)[2] for sb in sbs]
        max_rel = max(abs(a - b) / b for a, b in zip(lna_cv, me_cv))
        slp_lna = (lna_cv[2] - lna_cv[0]) / 0.6
        slp_me = (me_cv[2] - me_cv[0]) / 0.6
        al = alpha_deg_exact(rho_val, f_val)
        lna_str = "[" + ", ".join(f"{x:.4f}" for x in lna_cv) + "]"
        me_str = "[" + ", ".join(f"{x:.4f}" for x in me_cv) + "]"
        print(
            f"  {label:38s} | kap={kap:6.2f} | a={al:+.3f} "
            f"| LNA={lna_str} (slp={slp_lna:+.4f}) "
            f"| ME={me_str} (slp={slp_me:+.4f}) | maxRelErr={max_rel:.2%}"
        )
        return slp_lna, slp_me, max_rel, lna_cv, me_cv

    # 1. Matched (M=60, rho=2.0): changing ONLY f (and birth-noise law)
    print("\n  [Matched M=60, rho=2.0 — varying ONLY f]")
    _, slp_60_0, err_60_0, _, _ = eval_noise_row("Reset   (M=60,  rho=2.0, f=0,    det)", 60, 2.0, 0.0, False)
    _, slp_60_h, err_60_h, _, _ = eval_noise_row("Half    (M=60,  rho=2.0, f=0.5,  det)", 60, 2.0, 0.5, False)
    _, slp_60_b, err_60_b, _, _ = eval_noise_row("Binom   (M=60,  rho=2.0, f=0.5,  bin)", 60, 2.0, 0.5, True)
    ratio_60_h = slp_60_h / slp_60_0
    ratio_60_b = slp_60_b / slp_60_0
    print(
        f"    Direct ME slopes: reset={slp_60_0:+.6f} (near zero-crossing), "
        f"half_det={slp_60_h:+.6f} ({ratio_60_h:+.1f}x), half_binom={slp_60_b:+.6f} ({ratio_60_b:+.1f}x)"
    )
    assert err_60_0 < 0.07 and err_60_h < 0.07 and err_60_b < 0.05
    assert 0.0 < slp_60_0 < 0.0005 and slp_60_h > 0.04 and slp_60_b > 0.048
    assert abs(ratio_60_h - 143.6) < 1.0 and abs(ratio_60_b - 165.1) < 1.0

    # 2. Matched (M=120, rho=1.0): changing ONLY f (and birth-noise law)
    print("\n  [Matched M=120, rho=1.0 — varying ONLY f]")
    _, slp_120_0, err_120_0, _, _ = eval_noise_row("Reset   (M=120, rho=1.0, f=0,    det)", 120, 1.0, 0.0, False)
    _, slp_120_h, err_120_h, _, _ = eval_noise_row("Half    (M=120, rho=1.0, f=0.5,  det)", 120, 1.0, 0.5, False)
    _, slp_120_b, err_120_b, _, _ = eval_noise_row("Binom   (M=120, rho=1.0, f=0.5,  bin)", 120, 1.0, 0.5, True)
    ratio_120_h = slp_120_h / slp_120_0
    ratio_120_b = slp_120_b / slp_120_0
    print(
        f"    Direct ME slopes: reset={slp_120_0:+.6f} (NEGATIVE), "
        f"half_det={slp_120_h:+.6f} ({ratio_120_h:+.1f}x), half_binom={slp_120_b:+.6f} ({ratio_120_b:+.1f}x)"
    )
    assert err_120_0 < 0.02 and err_120_h < 0.02 and err_120_b < 0.02
    assert slp_120_0 < -0.0005 and slp_120_h > 0.008 and slp_120_b > 0.012
    assert abs(ratio_120_h + 11.3) < 0.3 and abs(ratio_120_b + 16.7) < 0.3

    # Verify exact closed-form rational LNA local derivatives M * d(CV2)/d(sb)|_{sb=1} at rho=1
    eps = 1e-6
    for f_chk, bi_chk, exact_val in [(0.0, False, -72.0 / 625.0), (0.5, False, 1.0), (0.5, True, 1.5)]:
        kap_c = kap_norm(120.0, 1.0, f_chk)
        d1_lna = 120.0 * (
            lna_deg_moments(1.0 + eps, 120.0, 1.0, kap_c, f_chk, bi_chk)[2]
            - lna_deg_moments(1.0 - eps, 120.0, 1.0, kap_c, f_chk, bi_chk)[2]
        ) / (2.0 * eps)
        assert abs(d1_lna - exact_val) < 1e-7, f"Exact rho=1 LNA derivative mismatch: {d1_lna} vs {exact_val}"
    print("    Exact rho=1 LNA local slopes M*d(CV2)/dsb|_1 verified: -72/625 (-0.1152), +1.0000, +3/2 (+1.5000)")

    # 3. Matched (M=120, rho=0.25): reset vs Mannik basal+pulse (f=0.39, binom)
    print("\n  [Matched M=120, rho=0.25 — Mannik 2018 basal+pulse regime]")
    _, slp_m_0, err_m_0, _, _ = eval_noise_row("Reset   (M=120, rho=0.25, f=0,   det)", 120, 0.25, 0.0, False)
    _, slp_m_b, err_m_b, _, _ = eval_noise_row("Mannik  (M=120, rho=0.25, f=0.39,bin)", 120, 0.25, 0.39, True)
    assert err_m_0 < 0.002 and err_m_b < 0.002
    assert slp_m_0 < 0.0 and slp_m_b > 0.0

    # 4. Exact M-independent LNA zero-crossings rho* (explaining sign flip & pole in slope ratio)
    def lna_sec_slope(rho_val: float, f_val: float, bi: bool) -> float:
        kap = kap_norm(100.0, rho_val, f_val)
        return (lna_deg_moments(1.3, 100.0, rho_val, kap, f_val, bi)[2] - lna_deg_moments(0.7, 100.0, rho_val, kap, f_val, bi)[2]) / 0.6

    def lna_loc_slope(rho_val: float, f_val: float, bi: bool) -> float:
        kap = kap_norm(100.0, rho_val, f_val)
        return (lna_deg_moments(1.0 + 1e-5, 100.0, rho_val, kap, f_val, bi)[2] - lna_deg_moments(1.0 - 1e-5, 100.0, rho_val, kap, f_val, bi)[2]) / 2e-5

    rho_z0_sec = brentq(lambda r: lna_sec_slope(r, 0.0, False), 0.1, 4.0)
    rho_z0_loc = brentq(lambda r: lna_loc_slope(r, 0.0, False), 0.1, 4.0)
    rho_zh_sec = brentq(lambda r: lna_sec_slope(r, 0.5, False), 0.05, 2.0)
    rho_zh_loc = brentq(lambda r: lna_loc_slope(r, 0.5, False), 0.05, 2.0)
    for r_test in [1e-3, 0.05, 0.25, 0.5, 1.0, 2.0, 3.0]:
        assert lna_sec_slope(r_test, 0.5, True) > 0.0 and lna_loc_slope(r_test, 0.5, True) > 0.0
    print("\n  [LNA zero-crossings rho* of d(CV2)/d(sb) — M-independent within LNA]")
    print(f"    Reset (f=0, det):       rho*_sec[0.7,1.3] = {rho_z0_sec:.4f} (alpha={alpha_deg_exact(rho_z0_sec,0.0):+.4f}), rho*_loc@1 = {rho_z0_loc:.4f} (alpha={alpha_deg_exact(rho_z0_loc,0.0):+.4f})")
    print(f"    Half  (f=0.5, det):     rho*_sec[0.7,1.3] = {rho_zh_sec:.4f} (alpha={alpha_deg_exact(rho_zh_sec,0.5):+.4f}), rho*_loc@1 = {rho_zh_loc:.4f} (alpha={alpha_deg_exact(rho_zh_loc,0.5):+.4f})")
    print("    Binom (f=0.5, binom):   strictly positive for all rho > 0 (no zero-crossing)")
    assert abs(rho_z0_sec - 1.9843) < 1e-3 and abs(rho_z0_loc - 2.2796) < 1e-3
    assert abs(rho_zh_sec - 0.3978) < 1e-3 and abs(rho_zh_loc - 0.4565) < 1e-3

    # 5. Matched slow-growth observables: S_d*(1)=2, matched alpha in {-0.35, -0.40, -0.50}, matched CV2(1) ~ 0.030
    print("\n  [Observable-matched slow-growth regimes: S_d*(1)=2, matched alpha, CV2_LNA(1) ~ 0.030]")
    for target_alpha, M0, Mh, Mb in [(-0.35, 60, 106, 120), (-0.40, 66, 110, 122), (-0.50, 76, 116, 126)]:
        r0 = brentq(lambda r: alpha_deg_exact(r, 0.0) - target_alpha, 0.05, 8.0)
        rh = brentq(lambda r: alpha_deg_exact(r, 0.5) - target_alpha, 0.05, 8.0)
        print(f"  -- Target alpha = {target_alpha:+.2f} (rho_reset={r0:.3f}, rho_half={rh:.3f}):")
        _, s0_obs, _, _, _ = eval_noise_row(f"Reset (M={M0:3d}, rho={r0:.3f}, f=0,   det)", M0, r0, 0.0, False)
        _, sh_obs, err_h_obs, _, _ = eval_noise_row(f"Half  (M={Mh:3d}, rho={rh:.3f}, f=0.5, det)", Mh, rh, 0.5, False)
        _, sb_obs, err_b_obs, _, _ = eval_noise_row(f"Binom (M={Mb:3d}, rho={rh:.3f}, f=0.5, bin)", Mb, rh, 0.5, True)
        assert err_h_obs < 0.02 and err_b_obs < 0.02
        assert sb_obs > sh_obs > s0_obs
        if target_alpha == -0.35:
            assert s0_obs < 0.0 and sh_obs > 0.002 and sb_obs > 0.006


# =============================================================================
# BLOCK 2: Marginal (Sb, Sd) Benchmark on Nieto et al. (2024) Str1..Str7
#          BOTH Filtered AND Unfiltered (RAW) with Multi-Start Global MLEs
#          + Gentle 3.5-sigma Sensitivity Check
# =============================================================================
def run_block2():
    print("\n" + "=" * 84)
    print("BLOCK 2: MARGINAL (Sb, Sd) MULTI-START MLE/AIC/BIC ON NIETO (2024) Str1..Str7")
    print("=" * 84)
    rows = defaultdict(list)
    with open(DATA_DIR / "nieto2024_str1_str7.csv") as f:
        for r in csv.DictReader(f):
            rows[r["Strain"]].append((float(r["Sb"]), float(r["Sd"]), float(r["Added"])))

    def make_objectives(sb, sd):
        d = sd - sb
        log_sb = np.log(sb)
        log_sd = np.log(sd)
        mid = 0.5 * (sd + sb)[:, None]
        half = 0.5 * d[:, None]
        log_s_quad = np.log(mid + half * GL_X[None, :])
        half0 = half[:, 0]

        n_obs = len(sb)

        def nll_pow_prof(p):
            # Exact profile MLE over kap: kap_hat = N*M / sum(H_unit), 3 free params (M, lam, kap)
            M, lam = math.exp(p[0]), math.exp(p[1])
            if M < 0.5 or M > 1500 or lam < 0.05 or lam > 20:
                return 1e12
            Hu = (np.exp(lam * log_sd) - np.exp(lam * log_sb)) / lam
            hu = np.exp((lam - 1.0) * log_sd)
            if np.any(Hu <= 0) or np.any(hu <= 0):
                return 1e12
            kap = (n_obs * M) / float(np.sum(Hu))
            val = -float(np.sum(np.log(hu) + (M - 1.0) * np.log(Hu)) + n_obs * (M * math.log(kap) - M - gammaln(M)))
            return val if math.isfinite(val) else 1e12

        def nll_comm_prof(p):
            # Exact profile MLE over kap: kap_hat = N*M / sum(H_unit), 4 free params (M, s0, beta, kap)
            M, log_s0, beta = math.exp(p[0]), p[1], math.exp(p[2])
            if M < 0.5 or M > 1500 or log_s0 < math.log(0.05) or log_s0 > math.log(10.0) or beta < 0.01 or beta > 50.0:
                return 1e12
            log_r = beta * (log_s0 - log_s_quad)
            inv_denom = np.where(log_r > 50.0, np.exp(-log_r), 1.0 / (1.0 + np.exp(np.clip(log_r, -50.0, 50.0))))
            Hu = half0 * (inv_denom @ GL_W)
            log_rd = beta * (log_s0 - log_sd)
            hu = np.where(log_rd > 50.0, np.exp(-log_rd), 1.0 / (1.0 + np.exp(np.clip(log_rd, -50.0, 50.0))))
            if np.any(Hu <= 1e-300) or np.any(hu <= 1e-300):
                return 1e12
            kap = (n_obs * M) / float(np.sum(Hu))
            val = -float(np.sum(np.log(hu) + (M - 1.0) * np.log(Hu)) + n_obs * (M * math.log(kap) - M - gammaln(M)))
            return val if math.isfinite(val) else 1e12

        def nll_deg_lna(p, f_val):
            M, d0, rho = math.exp(p[0]), math.exp(p[1]), math.exp(p[2])
            if M < 2 or M > 1500 or rho < 1e-7 or rho > 12:
                return 1e12
            fZ, _ = lna_gamma_fz_FZ(sb, sd, M, d0, rho, f=f_val, need_cdf=False)
            if fZ is None:
                return 1e12
            val = -float(np.sum(np.log(np.maximum(fZ, 1e-300))))
            return val if math.isfinite(val) else 1e12

        def nll_and_gl(p, coupled=False):
            M, dZ, muR, sigR = math.exp(p[0]), math.exp(p[1]), p[2], math.exp(p[3])
            betaR = p[4] if coupled else 0.0
            if M < 0.5 or M > 1500 or sigR < 0.05 or sigR > 1.5 or abs(betaR) > 3.0:
                return 1e12
            fZ = gamma_dist.pdf(d, a=M, scale=dZ / M)
            FZ = gamma_dist.cdf(d, a=M, scale=dZ / M)
            z = (log_sd - (muR + betaR * log_sb)) / sigR
            fR = norm.pdf(z) / (sd * sigR)
            FR = norm.cdf(z)
            val = -float(np.sum(np.log(np.maximum(fZ * FR + FZ * fR, 1e-300))))
            return val if math.isfinite(val) else 1e12

        return nll_pow_prof, nll_comm_prof, nll_deg_lna, nll_and_gl

    def ms_global(fn, inits, bounds):
        """Multi-start L-BFGS-B from diverse starts + Nelder-Mead polish if needed."""
        best = None
        for x0 in inits:
            r = minimize(fn, x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 160, "ftol": 1e-10})
            if best is None or r.fun < best.fun:
                best = r
        best_fun, best_x = best.fun, best.x
        if not best.success:
            rf = minimize(fn, best_x, method="Nelder-Mead", options={"maxiter": 600, "xatol": 1e-5, "fatol": 1e-5})
            if rf.fun < best_fun:
                best_fun, best_x = rf.fun, rf.x
        return -best_fun, best_x

    inits_d0 = [
        [math.log(30), math.log(0.5), math.log(0.5)],
        [math.log(50), math.log(0.45), math.log(1.0)],
        [math.log(60), math.log(0.35), math.log(2.0)],
    ]
    inits_dh = [
        [math.log(40), math.log(0.9), math.log(0.15)],
        [math.log(80), math.log(0.8), math.log(0.35)],
        [math.log(80), math.log(0.6), math.log(0.85)],
    ]
    inits_pw = [
        [math.log(15), math.log(1.1)],
        [math.log(30), math.log(1.5)],
        [math.log(15), math.log(2.0)],
    ]
    inits_cm = [
        [math.log(30), math.log(0.8), math.log(1.0)],
        [math.log(30), math.log(1.1), math.log(2.0)],
        [math.log(20), math.log(1.0), math.log(7.0)],
        [math.log(15), math.log(1.5), math.log(4.0)],
    ]
    inits_an = [
        [math.log(30), math.log(0.92), math.log(1.85), math.log(0.12)],
        [math.log(18), math.log(0.88), math.log(1.90), math.log(0.14)],
        [math.log(45), math.log(0.98), math.log(1.65), math.log(0.08)],
        [math.log(10), math.log(0.80), math.log(2.00), math.log(0.20)],
    ]
    b_deg = [(math.log(2), math.log(1500)), (math.log(0.05), math.log(5.0)), (math.log(1e-6), math.log(12))]
    b_pw = [(math.log(0.5), math.log(1500)), (math.log(0.05), math.log(20))]
    b_cm = [(math.log(0.5), math.log(1500)), (math.log(0.05), math.log(10)), (math.log(0.01), math.log(50))]
    b_an = [(math.log(0.5), math.log(1500)), (math.log(0.1), math.log(5.0)), (math.log(0.5), math.log(5.0)), (math.log(0.05), math.log(1.5))]
    b_ac = b_an + [(-3.0, 3.0)]

    # Print filtering impact summary first
    print("\nNieto et al. (2024) double-2s/2.5s filtering impact on sample size and slope alpha:")
    for s in ["Str1", "Str2", "Str3", "Str4", "Str5", "Str6", "Str7"]:
        raw_arr = np.array(rows[s])
        flt_arr = filter_nieto(raw_arr)
        sbr, sdr = raw_arr[:, 0] / raw_arr[:, 0].mean(), raw_arr[:, 1] / raw_arr[:, 0].mean()
        sbf, sdf = flt_arr[:, 0] / flt_arr[:, 0].mean(), flt_arr[:, 1] / flt_arr[:, 0].mean()
        slp_r = float(np.cov(sbr, sdr - sbr)[0, 1] / np.var(sbr))
        slp_f = float(np.cov(sbf, sdf - sbf)[0, 1] / np.var(sbf))
        rem_pct = 100.0 * (1.0 - len(flt_arr) / len(raw_arr))
        print(f"  {s}: <Sb>_raw={raw_arr[:,0].mean():.3f} | N_raw={len(raw_arr):4d} -> N_filt={len(flt_arr):4d} ({rem_pct:4.1f}% rem) | alpha_raw={slp_r:+.3f} -> alpha_filt={slp_f:+.3f}")

    results_b2 = {}
    for mode in ["FILTERED", "RAW"]:
        print(f"\n--- Marginal (Sb, Sd) Multi-Start MLEs: {mode} ---")
        print(
            f"{'Dataset':10s} | {'N':4s} | {'Deg0(3)':8s} | {'DegH(3)':8s} | {'Pow(3)':8s} | "
            f"{'Com(4)':8s} | {'AND4':8s} | {'ANDc5':8s} | {'dAIC(A4-C)':10s} | {'rho0/rhoH':9s} | {'pH_A4':6s} | {'BestAIC':6s} | {'BestBIC':6s}"
        )
        n_degh_ge = 0
        n_and4_beats_com = 0
        for s in ["Str1", "Str2", "Str3", "Str4", "Str5", "Str6", "Str7"]:
            raw_arr = np.array(rows[s])
            sub = filter_nieto(raw_arr) if mode == "FILTERED" else raw_arr
            sb = sub[:, 0] / np.mean(sub[:, 0])
            sd = sub[:, 1] / np.mean(sub[:, 0])
            nll_pow, nll_comm, nll_deg_lna, nll_and_gl = make_objectives(sb, sd)

            ll_d0, x_d0 = ms_global(lambda p: nll_deg_lna(p, 0.0), inits_d0, b_deg)
            ll_dh, x_dh = ms_global(lambda p: nll_deg_lna(p, 0.5), inits_dh, b_deg)
            ll_pw, _ = ms_global(nll_pow, inits_pw, b_pw)
            ll_cm, _ = ms_global(nll_comm, inits_cm, b_cm)
            ll_an, x_an = ms_global(lambda p: nll_and_gl(p, False), inits_an, b_an)
            inits_ac = [
                list(x_an) + [0.0],
                list(x_an) + [0.3],
                list(x_an) + [-0.2],
                [math.log(25), math.log(0.95), math.log(1.85), math.log(0.12), 0.5],
            ]
            ll_ac, _ = ms_global(lambda p: nll_and_gl(p, True), inits_ac, b_ac)

            M_a, dZ_a, muR_a, sigR_a = math.exp(x_an[0]), math.exp(x_an[1]), x_an[2], math.exp(x_an[3])
            fZ = gamma_dist.pdf(sd - sb, a=M_a, scale=dZ_a / M_a)
            FZ = gamma_dist.cdf(sd - sb, a=M_a, scale=dZ_a / M_a)
            z = (np.log(sd) - muR_a) / sigR_a
            fR = norm.pdf(z) / (sd * sigR_a)
            FR = norm.cdf(z)
            pH_a = float(np.mean((fZ * FR) / np.maximum(fZ * FR + FZ * fR, 1e-300)))

            n = len(sub)
            aics = {"Deg0": 6 - 2 * ll_d0, "DegH": 6 - 2 * ll_dh, "Pow": 6 - 2 * ll_pw, "Com": 8 - 2 * ll_cm, "AND4": 8 - 2 * ll_an, "ANDc5": 10 - 2 * ll_ac}
            bics = {k: v - (6 if k in ("Deg0", "DegH", "Pow") else (8 if k in ("Com", "AND4") else 10)) + (3 if k in ("Deg0", "DegH", "Pow") else (4 if k in ("Com", "AND4") else 5)) * math.log(n) for k, v in aics.items()}
            best_aic = min(aics, key=aics.get)
            best_bic = min(bics, key=bics.get)
            daic = aics["AND4"] - aics["Com"]
            rho0, rhoH = math.exp(x_d0[2]), math.exp(x_dh[2])
            if ll_dh >= ll_d0 - 1e-3:
                n_degh_ge += 1
            if daic < 0.0:
                n_and4_beats_com += 1
            results_b2[(mode, s)] = {"ll_d0": ll_d0, "ll_dh": ll_dh, "ll_cm": ll_cm, "ll_an": ll_an, "daic": daic, "pH": pH_a, "rho0": rho0, "rhoH": rhoH, "best_aic": best_aic, "best_bic": best_bic}
            tag = s + ("_filt" if mode == "FILTERED" else "_RAW")
            print(
                f"{tag:10s} | {n:4d} | {ll_d0:8.2f} | {ll_dh:8.2f} | {ll_pw:8.2f} | "
                f"{ll_cm:8.2f} | {ll_an:8.2f} | {ll_ac:8.2f} | {daic:+10.2f} | {rho0:4.2f}/{rhoH:4.2f} | {pH_a:6.3f} | {best_aic:6s} | {best_bic:6s}"
            )
            if rho0 > 0.1:
                assert rhoH < 0.55 * rho0, f"Expected physical partitioning to reduce rho substantially on {tag}"

        assert n_degh_ge == 7, f"Expected DegH >= Deg0 on all 7 {mode} conditions, got {n_degh_ge}"
        if mode == "FILTERED":
            # Verify filtered smaller-cell Str4..Str7 all have AND4 below Com(4)
            for s in ["Str4", "Str5", "Str6", "Str7"]:
                assert results_b2[("FILTERED", s)]["daic"] > 0.0
            # Verify marginal pH for Str4 and Str5 is no lower than for Str2
            assert results_b2[("FILTERED", "Str4")]["pH"] >= results_b2[("FILTERED", "Str2")]["pH"]
            assert results_b2[("FILTERED", "Str5")]["pH"] >= results_b2[("FILTERED", "Str2")]["pH"]
        else:
            # Verify RAW unfiltered datasets favour AND4 over Com(4) on ALL 7/7 conditions
            assert n_and4_beats_com == 7, f"Expected AND4 to beat Com(4) on 7/7 RAW datasets, got {n_and4_beats_com}"
            for s in ["Str4", "Str5", "Str6", "Str7"]:
                assert results_b2[("RAW", s)]["daic"] < -9.0

    # Gentle single-pass 3.5-sigma sensitivity check on Str4..Str7
    print("\n--- Sensitivity Check: Single-pass 3.5-sigma outlier trim on Str4..Str7 ---")
    for s in ["Str4", "Str5", "Str6", "Str7"]:
        arr = np.array(rows[s])
        m = np.ones(len(arr), dtype=bool)
        for col in [0, 1, 2]:
            l = np.log(arr[:, col])
            m &= np.abs(l - l.mean()) < 3.5 * l.std()
        sub = arr[m]
        sb = sub[:, 0] / np.mean(sub[:, 0])
        sd = sub[:, 1] / np.mean(sub[:, 0])
        _, nll_comm, _, nll_and_gl = make_objectives(sb, sd)
        ll_cm, _ = ms_global(nll_comm, inits_cm, b_cm)
        ll_an, _ = ms_global(lambda p: nll_and_gl(p, False), inits_an, b_an)
        daic_35 = -2.0 * (ll_an - ll_cm)
        print(f"  {s}_3.5s: N={len(sub):4d}/{len(arr):4d} ({100*(1-len(sub)/len(arr)):4.1f}% rem) | Com(4)={ll_cm:8.2f} | AND4={ll_an:8.2f} | dAIC(AND4-Com)={daic_35:+7.2f}")
        if s in ("Str4", "Str5"):
            assert daic_35 > 0.0
        else:
            assert daic_35 < -9.0


# =============================================================================
# BLOCK 3: Joint Conditional Likelihood P(Sd | Sb, si_causal, mu) across
#          12 Independent Datasets (Si 2019 + Witz 2019 + Le Treut 2021)
# =============================================================================
def fit_joint_dataset(sb, sd, si, mu, rng, width=None):
    sbn = sb / np.mean(sb)
    sdn = sd / np.mean(sb)
    sin = si / np.mean(sb)
    delta = sdn - sbn
    slp = float(np.cov(sbn, delta)[0, 1] / np.var(sbn))
    Z_b = np.column_stack([sin, width, mu]) if width is not None else np.column_stack([sin, mu])
    Z_i = np.column_stack([sbn, width, mu]) if width is not None else np.column_stack([sbn, mu])
    r_bd, p_bd = partial_corr(sbn, sdn, Z_b)
    r_id, p_id = partial_corr(sin, sdn, Z_i)

    # M1: Pure FtsZ Adder (2p)
    r1 = minimize(
        lambda p: -float(np.sum(np.log(np.maximum(gamma_dist.pdf(delta, a=math.exp(p[0]), scale=math.exp(p[1]) / math.exp(p[0])), 1e-300)))),
        [math.log(30), math.log(1.0)],
        method="Nelder-Mead",
    )

    # M2: Pure Physical FtsZ Degradation f=0.5 (3p)
    def nll_deg(p):
        M, d0, rho = math.exp(p[0]), math.exp(p[1]), math.exp(p[2])
        if M < 2 or M > 1000 or rho > 8:
            return 1e12
        fZ, _ = lna_gamma_fz_FZ(sbn, sdn, M, d0, rho, f=0.5, need_cdf=False)
        if fZ is None:
            return 1e12
        return -float(np.sum(np.log(np.maximum(fZ, 1e-300))))

    r2 = min(
        (minimize(nll_deg, [math.log(60), math.log(0.8), math.log(r0)], method="Nelder-Mead", options={"maxiter": 2000}) for r0 in [0.08, 0.3, 0.7]),
        key=lambda r: r.fun,
    )

    # M5: Zero-degradation Concurrent-Processes AND-Gate (5p: M, d0, g0, T0, sigR)
    def fit_andg(si_v, mu_v):
        def nll(p):
            M, d0, g0, T0, sigR = math.exp(p[0]), math.exp(p[1]), p[2], p[3], math.exp(p[4])
            if M < 1 or M > 600 or sigR < 0.005 or sigR > 0.6:
                return 1e12
            fZ = gamma_dist.pdf(delta, a=M, scale=d0 / M)
            FZ = gamma_dist.cdf(delta, a=M, scale=d0 / M)
            z = (np.log(sdn) - (np.log(si_v) + g0 + T0 * mu_v)) / sigR
            fR = norm.pdf(z) / (sdn * sigR)
            FR = norm.cdf(z)
            return -float(np.sum(np.log(np.maximum(fZ * FR + FZ * fR, 1e-300))))

        return min(
            (minimize(nll, [math.log(30), math.log(0.9), g0, T0, math.log(0.1)], method="Nelder-Mead", options={"maxiter": 2500}) for g0, T0 in [(0.5, 0.0), (0.0, 60.0)]),
            key=lambda r: r.fun,
        )

    r5 = fit_andg(sin, mu)

    # Within-Sb-quantile-bin conditional permutation control
    n_bins = 20 if len(sbn) >= 1000 else 10
    qs = np.quantile(sbn, np.linspace(0.0, 1.0, n_bins + 1))
    sin_p, mu_p = sin.copy(), mu.copy()
    for b in range(n_bins):
        idx = np.where((sbn >= qs[b]) & (sbn <= qs[b + 1] if b == n_bins - 1 else sbn < qs[b + 1]))[0]
        perm = rng.permutation(len(idx))
        sin_p[idx] = sin[idx[perm]]
        mu_p[idx] = mu[idx[perm]]
    r5p = fit_andg(sin_p, mu_p)

    # M6: Unified Physical FtsZ Degradation (f=0.5) + Replication AND-Gate (6p)
    def nll_uni(p):
        M, d0, rho, g0, T0, sigR = math.exp(p[0]), math.exp(p[1]), math.exp(p[2]), p[3], p[4], math.exp(p[5])
        if M < 2 or M > 1000 or rho > 6 or sigR < 0.005 or sigR > 0.6:
            return 1e12
        fZ, FZ = lna_gamma_fz_FZ(sbn, sdn, M, d0, rho, f=0.5)
        if fZ is None:
            return 1e12
        z = (np.log(sdn) - (np.log(sin) + g0 + T0 * mu)) / sigR
        fR = norm.pdf(z) / (sdn * sigR)
        FR = norm.cdf(z)
        return -float(np.sum(np.log(np.maximum(fZ * FR + FZ * fR, 1e-300))))

    r6 = min(
        (
            minimize(
                nll_uni,
                [math.log(max(2.0 * math.exp(r5.x[0]), 40.0)), math.log(math.exp(r5.x[1]) / (1.0 + r0)), math.log(r0), r5.x[2], r5.x[3], r5.x[4]],
                method="Nelder-Mead",
                options={"maxiter": 3500},
            )
            for r0 in [0.05, 0.25, 0.65]
        ),
        key=lambda r: r.fun,
    )

    M6, d06, rho6, g06, T06, sigR6 = math.exp(r6.x[0]), math.exp(r6.x[1]), math.exp(r6.x[2]), r6.x[3], r6.x[4], math.exp(r6.x[5])
    fZ, FZ = lna_gamma_fz_FZ(sbn, sdn, M6, d06, rho6, f=0.5)
    z = (np.log(sdn) - (np.log(sin) + g06 + T06 * mu)) / sigR6
    fR = norm.pdf(z) / (sdn * sigR6)
    FR = norm.cdf(z)
    pH6 = float(np.mean((fZ * FR) / np.maximum(fZ * FR + FZ * fR, 1e-300)))
    gamma_inferred = rho6 * float(np.mean(mu))
    td_mean = math.log(2.0) / float(np.mean(mu))

    return {
        "N": len(sbn),
        "mean_sb": float(np.mean(sb)),
        "Td": td_mean,
        "slp": slp,
        "r_bd": float(r_bd),
        "p_bd": float(p_bd),
        "r_id": float(r_id),
        "p_id": float(p_id),
        "ll_add": -r1.fun,
        "ll_deg": -r2.fun,
        "ll_and": -r5.fun,
        "ll_and_cperm": -r5p.fun,
        "ll_uni": -r6.fun,
        "dLL_causal": (-r5.fun) - (-r5p.fun),
        "dLL_deg": (-r6.fun) - (-r5.fun),
        "M6": M6,
        "d06": d06,
        "rho6": rho6,
        "gamma6": gamma_inferred,
        "g06": g06,
        "T06": T06,
        "sigR6": sigR6,
        "pH6": pH6,
    }


def run_block3():
    print("\n" + "=" * 84)
    print("BLOCK 3: JOINT CONDITIONAL LIKELIHOOD P(Sd|Sb,si_causal,mu) ACROSS 12 DATASETS")
    print("=" * 84)
    rng = np.random.default_rng(42)

    si_groups = defaultdict(list)
    with open(DATA_DIR / "si2019_causal_lineages.csv") as f:
        for r in csv.DictReader(f):
            si_groups[r["tag"]].append((
                int(r["k_lag"]), float(r["sb"]), float(r["sd"]), float(r["si_causal"]),
                float(r["mu_min"]), float(r["width"]), float(r["r_sep"]),
                float(r["sd_mother"]) if r["sd_mother"] else np.nan
            ))

    witz_groups = defaultdict(list)
    with open(DATA_DIR / "witz2019_lineages.csv") as f:
        for r in csv.DictReader(f):
            witz_groups[r["condition"]].append((float(r["sb"]), float(r["sd"]), float(r["si"]), float(r["mu_min"])))

    lt_groups = defaultdict(list)
    with open(DATA_DIR / "letreut2021_uracil.csv") as f:
        for r in csv.DictReader(f):
            lt_groups[r["condition"]].append((
                int(r["k_lag"]), float(r["sb"]), float(r["sd"]), float(r["si_causal"]),
                float(r["mu_min"]), float(r["width"])
            ))

    print(
        f"{'Condition':24s} | {'k':1s} | {'N':4s} | {'Td':5s} | {'slp':6s} | "
        f"{'r(b,d|i)':8s} | {'r(i,d|b)':8s} | {'Deg3':6s} | {'AND5':6s} | {'Uni6':6s} | "
        f"{'dLL_cau':7s} | {'dLL_deg':7s} | {'rho':4s} | {'gam/m':6s} | {'pH':4s}"
    )

    sig_records = []
    all_records = []
    str4_res = None
    str6_fit = None
    str6_data = None

    for tag in ["Str1", "Str2", "Str3", "Str4", "Str5", "Str6"]:
        A = np.array(si_groups[tag])
        k_lag = int(A[0, 0])
        sb, sd, si, mu, (w, rsep) = filter_joint(A[:, 1], A[:, 2], A[:, 3], A[:, 4], [A[:, 5], A[:, 6]])
        res = fit_joint_dataset(sb, sd, si, mu, rng, width=w)
        name = "Si19_" + tag
        print(
            f"{name:24s} | {k_lag:1d} | {res['N']:4d} | {res['Td']:5.1f} | {res['slp']:+6.3f} | "
            f"{res['r_bd']:+8.3f} | {res['r_id']:+8.3f} | {res['ll_deg']:6.1f} | {res['ll_and']:6.1f} | {res['ll_uni']:6.1f} | "
            f"{res['dLL_causal']:+7.1f} | {res['dLL_deg']:+7.1f} | {res['rho6']:4.2f} | {res['gamma6']:6.4f} | {res['pH6']:4.2f}"
        )
        all_records.append((name, res["Td"], res["gamma6"], res["dLL_deg"]))
        if res["dLL_deg"] > 2.0:
            sig_records.append((name, res["Td"], res["gamma6"], res["dLL_deg"]))
        if tag == "Str4":
            str4_res = (k_lag, res)
        if tag == "Str5":
            assert res["dLL_causal"] > 200.0 and res["dLL_deg"] > 15.0
            assert 0.50 < res["pH6"] < 0.68
        if tag == "Str6":
            assert res["dLL_causal"] > 300.0 and res["dLL_deg"] > 20.0
            assert 0.45 < res["pH6"] < 0.65
            str6_fit = res
            str6_data = (sb, sd, si, mu, rsep)

    for cond in ["glycerol", "glucose", "glucose8a"]:
        A = np.array(witz_groups[cond])
        sb, sd, si, mu = filter_joint(A[:, 0], A[:, 1], A[:, 2], A[:, 3])
        res = fit_joint_dataset(sb, sd, si, mu, rng)
        k_str = "0" if cond == "glycerol" else "1"
        name = "Witz19_" + cond
        print(
            f"{name:24s} | {k_str:1s} | {res['N']:4d} | {res['Td']:5.1f} | {res['slp']:+6.3f} | "
            f"{res['r_bd']:+8.3f} | {res['r_id']:+8.3f} | {res['ll_deg']:6.1f} | {res['ll_and']:6.1f} | {res['ll_uni']:6.1f} | "
            f"{res['dLL_causal']:+7.1f} | {res['dLL_deg']:+7.1f} | {res['rho6']:4.2f} | {res['gamma6']:6.4f} | {res['pH6']:4.2f}"
        )
        all_records.append((name, res["Td"], res["gamma6"], res["dLL_deg"]))
        if res["dLL_deg"] > 2.0:
            sig_records.append((name, res["Td"], res["gamma6"], res["dLL_deg"]))
        if cond == "glycerol":
            assert res["dLL_causal"] > 140.0 and res["dLL_deg"] > 10.0

    for cond in ["MG1655 MOPS glucose uracil", "MG1655 MOPS glycerol 6aa uracil", "MG1655 MOPS acetate uracil"]:
        A = np.array(lt_groups[cond])
        k_lag = int(A[0, 0])
        sb, sd, si, mu, (w,) = filter_joint(A[:, 1], A[:, 2], A[:, 3], A[:, 4], [A[:, 5]])
        res = fit_joint_dataset(sb, sd, si, mu, rng, width=w)
        short = cond.replace("MG1655 MOPS ", "LT21_").replace(" uracil", "+U")
        print(
            f"{short:24s} | {k_lag:1d} | {res['N']:4d} | {res['Td']:5.1f} | {res['slp']:+6.3f} | "
            f"{res['r_bd']:+8.3f} | {res['r_id']:+8.3f} | {res['ll_deg']:6.1f} | {res['ll_and']:6.1f} | {res['ll_uni']:6.1f} | "
            f"{res['dLL_causal']:+7.1f} | {res['dLL_deg']:+7.1f} | {res['rho6']:4.2f} | {res['gamma6']:6.4f} | {res['pH6']:4.2f}"
        )
        all_records.append((short, res["Td"], res["gamma6"], res["dLL_deg"]))
        if res["dLL_deg"] > 2.0:
            sig_records.append((short, res["Td"], res["gamma6"], res["dLL_deg"]))

    # Explicit audit of Nieto Fig. 4d size boundary using Str4 replication data
    k4, r4 = str4_res
    print(
        f"\nAudit of Nieto Fig. 4d (<Sb> < 2.3 um) boundary on Si19_Str4: "
        f"<Sb>={r4['mean_sb']:.3f} um (< 2.3 um), yet k={k4} (overlapping), Td={r4['Td']:.1f} min, "
        f"r(si,Sd|Sb,w,mu)={r4['r_id']:+.3f}, dLL_cau={r4['dLL_causal']:+.1f}, pH={r4['pH6']:.2f}"
    )
    assert r4["mean_sb"] < 2.3 and k4 == 1 and r4["pH6"] > 0.90

    # Exact 9-condition doubling-time span & gamma collapse (Point 3)
    tds_sig = [x[1] for x in sig_records]
    gams_sig = [x[2] for x in sig_records]
    span_sig = max(tds_sig) / min(tds_sig)
    med_g = float(np.median(gams_sig))
    t_half_med = math.log(2.0) / med_g

    tds_all = [x[1] for x in all_records]
    gams_all = [x[2] for x in all_records]
    span_all = max(tds_all) / min(tds_all)
    med_g_all = float(np.median(gams_all))
    t_half_all = math.log(2.0) / med_g_all

    print(f"\n37 C FtsZ turnover collapse across {len(sig_records)} conditions with dLL_deg > 2:")
    print(f"  Doubling-time span (9 sig. conds): {min(tds_sig):.1f}-{max(tds_sig):.1f} min ({span_sig:.2f}-fold; 29.4 min Si19_Str1 excluded, dLL_deg=+0.7)")
    print(f"  gamma = rho*mu range (9 sig.):     [{min(gams_sig):.4f}, {max(gams_sig):.4f}] min^-1 | median = {med_g:.4f} min^-1 (t_1/2 = {t_half_med:.1f} min)")
    print(f"  All 12 conditions sensitivity:     Td = {min(tds_all):.1f}-{max(tds_all):.1f} min ({span_all:.2f}-fold) | gamma = [{min(gams_all):.4f}, {max(gams_all):.4f}], median = {med_g_all:.4f} (t_1/2 = {t_half_all:.1f} min)")
    assert len(sig_records) == 9
    assert 42.0 < min(tds_sig) < 42.3 and 183.5 < max(tds_sig) < 184.5 and 4.30 < span_sig < 4.45
    assert 0.0015 <= min(gams_sig) and max(gams_sig) <= 0.0065

    # Exact Birth-Death Master Equation cross-check on Str6 (zero LNA approximation)
    sb, sd, si, mu, _ = str6_data
    sbn, sdn, sin = sb / np.mean(sb), sd / np.mean(sb), si / np.mean(sb)
    M_int = int(round(str6_fit["M6"]))
    if M_int % 2 == 1:
        M_int += 1
    kap6 = M_int / (2.0 * str6_fit["d06"])
    fZ_me, FZ_me = eval_exact_me_fz_FZ(sbn, sdn, M_int, str6_fit["rho6"], kap6, f=0.5)
    z = (np.log(sdn) - (np.log(sin) + str6_fit["g06"] + str6_fit["T06"] * mu)) / str6_fit["sigR6"]
    fR = norm.pdf(z) / (sdn * str6_fit["sigR6"])
    FR = norm.cdf(z)
    ll_uni_me = float(np.sum(np.log(np.maximum(fZ_me * FR + FZ_me * fR, 1e-300))))
    dLL_me_deg = ll_uni_me - str6_fit["ll_and"]
    p_me_deg = float(chi2.sf(2.0 * dLL_me_deg, df=1))
    print(f"  Direct Master-Equation (RK4) audit on Str6 (M={M_int}): LL_Uni_ME={ll_uni_me:.2f} vs LL_AND5={str6_fit['ll_and']:.2f} => dLL_deg_ME={dLL_me_deg:+.2f} (p={p_me_deg:.2e})")
    assert dLL_me_deg > 18.0 and p_me_deg < 1e-8
    return str6_fit, str6_data


# =============================================================================
# BLOCK 4: Theorem 4 — Two-Lognormal Surrogate Titration, Noise-Width Sweep,
#          Universal Michaelis-Menten (n_H=1) No-Go Bound & Hill Countercheck
# =============================================================================
def run_block4():
    print("\n" + "=" * 84)
    print("BLOCK 4: THEOREM 4 — MANNIK (2024) SURROGATE, NOISE-WIDTH SWEEP & MM NO-GO")
    print("=" * 84)
    # Exact published parameters from Männik et al. (2024) Zenodo 10.5281/zenodo.13987797
    gr1, gr2, mtcd, mtic, bii, Nstar, tau = 0.0087, 0.0126, 18.3, 75.6, 0.6, 286.2069, 72.5
    G_s = math.exp(gr2 * mtcd)
    denom_Z = (1.0 - 0.5 * G_s) / gr1 + 0.5 * (G_s - 1.0) / gr2
    Lc_Z0 = 0.5 * Nstar / denom_Z
    mu_avg = math.log(2.0) / tau
    Lc_R0 = 2.0 * bii * math.exp(mu_avg * mtic)
    sZ0, sR0 = 0.20, 0.16
    sig0 = math.hypot(sZ0, sR0)
    print(f"Deterministic constriction scales: G_s={G_s:.4f}, Lc_Z(1x)={Lc_Z0:.4f} um, Lc_R={Lc_R0:.4f} um")

    def eval_surrogate(c, sZ, sR):
        sig = math.hypot(sZ, sR)
        mZ = Lc_Z0 / c
        muZ = math.log(mZ) - 0.5 * sZ ** 2
        muR = math.log(Lc_R0) - 0.5 * sR ** 2
        d0 = (muZ - muR) / sig
        pH = float(norm.cdf(d0))
        Emax = float(mZ * norm.cdf(d0 + sZ ** 2 / sig) + Lc_R0 * norm.cdf(-d0 + sR ** 2 / sig))
        elast = -float(mZ * norm.cdf(d0 + sZ ** 2 / sig)) / Emax
        return Emax, pH, elast

    def log_slope_at_1(sZ, sR):
        eps = 1e-5
        _, _, ep = eval_surrogate(math.exp(eps), sZ, sR)
        _, _, em = eval_surrogate(math.exp(-eps), sZ, sR)
        return abs((math.log(abs(ep)) - math.log(abs(em))) / (2.0 * eps))

    prev_abs_e = 1.0
    for c in [1.00, 1.05, 1.10, 1.25, 1.50, 1.70, 1.96, 2.50]:
        Emax, pH, elast = eval_surrogate(c, sZ0, sR0)
        print(f"  [FtsZ]={c:4.2f}x | Lc_Z={Lc_Z0/c:.3f} um | E[Lc]={Emax:.4f} um | pH={pH:.3f} | E_AND={elast:+.4f}")
        assert abs(elast) < prev_abs_e, "Strict elasticity monotonicity violated!"
        prev_abs_e = abs(elast)

    E1, pH1, _ = eval_surrogate(1.0, sZ0, sR0)
    _, pH17, _ = eval_surrogate(1.7, sZ0, sR0)
    assert abs(E1 - 2.8623) < 0.02 and 0.60 < pH1 < 0.70 and pH17 < 0.05

    ls_base = log_slope_at_1(sZ0, sR0)
    # Verify exact invariance: E[Lc], E_AND, and log-slope depend ONLY on combined sigma = hypot(sZ, sR)
    ls_swapped = log_slope_at_1(sR0, sZ0)
    ls_iso = log_slope_at_1(sig0 / math.sqrt(2.0), sig0 / math.sqrt(2.0))
    assert abs(ls_base - ls_swapped) < 1e-10 and abs(ls_base - ls_iso) < 1e-10

    # Sensitivity across assumed noise widths (sigma_Z, sigma_R) in [0.10, 0.40]^2
    print("\nNoise-width sensitivity of surrogate log-slope |d(ln|E_AND|)/d(ln c)|_(c=1):")
    for s in [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40]:
        E_s, pH_s, e_s = eval_surrogate(1.0, s, s)
        ls_s = log_slope_at_1(s, s)
        print(f"  sZ=sR={s:.2f} (sigma={s*math.sqrt(2):.4f}) | E[Lc]={E_s:.4f} um | pH={pH_s:.3f} | E_AND={e_s:+.4f} | log-slope={ls_s:.4f}")

    grid_s = np.linspace(0.10, 0.40, 31)
    grid_ls = [log_slope_at_1(sz, sr) for sz in grid_s for sr in grid_s]
    ls_min_01_04, ls_max_01_04 = min(grid_ls), max(grid_ls)

    # Pairs matching WT E[Lc]=2.8623 (+/- 0.02 um) and pH in [0.60, 0.72]
    matched_ls = []
    for sz in np.linspace(0.10, 0.35, 26):
        for sr in np.linspace(0.10, 0.35, 26):
            Em, pHm, _ = eval_surrogate(1.0, sz, sr)
            if abs(Em - 2.8623) < 0.02 and 0.60 <= pHm <= 0.72:
                matched_ls.append(log_slope_at_1(sz, sr))

    # Critical combined noise sigma where log-slope drops to 1.0
    sig_crit = brentq(lambda s: log_slope_at_1(s / math.sqrt(2.0), s / math.sqrt(2.0)) - 1.0, 0.2, 1.5)

    # Verify algebraic Michaelis-Menten (n_H=1) bound u * d(ln E_c)/du < u/(1+u) < 1 across dense (u, w) grid
    u_grid = np.geomspace(1e-3, 1e3, 120)
    w_grid = np.geomspace(1e-3, 1e4, 120)
    max_mm = -1e9
    for w in w_grid:
        a = 1.0 + u_grid
        val = u_grid * (1.0 / a + 1.0 / (a + w) - 2.0 * a / (a ** 2 + w))
        assert np.all(val < u_grid / (1.0 + u_grid) + 1e-12)
        assert np.all(val < 1.0)
        max_mm = max(max_mm, float(np.max(val)))

    # Genuine Hill-cooperative saturable proteolysis: s_nom proportional to c_eff + v * c_eff^n / (K^n + c_eff^n),
    # i.e. s(u) = u + w * u^n / (1 + u^n) with u = c_eff/K, w = v/K. Globally strictly increasing in u;
    # exact analytical u * d(ln E_c)/du has supremum n_H (approaching n_H as w -> inf, u -> inf).
    # At n_H = 1.5 (< 2.38), this already exceeds Lambda_AND(sigma) = 1.3796 at (sZ, sR) = (0.40, 0.40),
    # confirming that baseline Lambda_AND = 2.3761 is a noise-width-dependent surrogate log-slope, not a fixed bound n_H > 2.38.
    u_h = np.geomspace(1e-2, 1e3, 400)
    nH_chk = 1.5
    un = u_h ** nH_chk
    A_h = 1.0 + un
    max_hill_1p5 = -1e9
    for w in np.geomspace(1e-1, 1e6, 200):
        num1 = u_h * A_h + w * un
        dnum1 = u_h * A_h + nH_chk * u_h * un + nH_chk * w * un
        den1 = u_h * (A_h ** 2) + nH_chk * w * un
        dden1 = u_h * (A_h ** 2) + 2.0 * nH_chk * u_h * A_h * un + (nH_chk ** 2) * w * un
        slope_h = (nH_chk * un / A_h) + (dnum1 / num1) - (dden1 / den1)
        max_hill_1p5 = max(max_hill_1p5, float(np.max(slope_h)))

    print(f"\n  Baseline surrogate (sZ=0.20, sR=0.16, sigma={sig0:.4f}): log-slope = {ls_base:.4f}")
    print(f"  Full [0.10, 0.40]^2 noise-width sweep:                   log-slope = [{ls_min_01_04:.4f}, {ls_max_01_04:.4f}]")
    print(f"  WT-matched pairs (E[Lc]=2.862+/-0.02, pH in [0.60,0.72]): log-slope = [{min(matched_ls):.4f}, {max(matched_ls):.4f}]")
    print(f"  Combined noise sigma where log-slope falls to 1.0:       sigma_crit = {sig_crit:.4f}")
    print(f"  Exact universal Michaelis-Menten (n_H=1) supremum:       < 1.0000 (grid max = {max_mm:.4f})")
    print(f"  Genuine Hill proteolysis at n_H=1.5 (sup = n_H = 1.500): grid max u*d(ln E_c)/du = {max_hill_1p5:.4f} (> Lambda_AND(0.5657) = {ls_min_01_04:.4f})")
    assert abs(ls_base - 2.3761) < 1e-3
    assert 1.37 < ls_min_01_04 < 1.39 and 3.12 < ls_max_01_04 < 3.13
    assert ls_min_01_04 > 1.0 and max_mm < 1.0 and sig_crit > 0.85
    assert ls_min_01_04 < max_hill_1p5 < 1.500001


# =============================================================================
# BLOCK 5: Calibrated Multi-Generation Lineage Simulation & clpX Reconciliation
# =============================================================================
def run_block5(str6_fit, str6_data):
    print("\n" + "=" * 84)
    print("BLOCK 5: CALIBRATED Str6 LINEAGE REPRODUCTION & clpX KNOCKDOWN COUNTERFACTUALS")
    print("=" * 84)
    sb, sd, si, mu, rsep = str6_data
    sbn, sdn, sin = sb / np.mean(sb), sd / np.mean(sb), si / np.mean(sb)
    delta = sdn - sbn
    sig_i = float(np.std(np.log(sin)))
    sig_R = str6_fit["sigR6"]
    sig_r = float(np.std(np.log(2.0 * rsep)))
    alpha_rep_exact = -(sig_R ** 2 + sig_r ** 2) / (sig_i ** 2 + sig_R ** 2 + sig_r ** 2)

    qs = np.quantile(sbn, np.linspace(0.0, 1.0, 6))
    qsb = [float(np.mean(sbn[(sbn >= qs[j]) & (sbn <= qs[j + 1])])) for j in range(5)]
    qcv = [float(np.var(delta[(sbn >= qs[j]) & (sbn <= qs[j + 1])]) / np.mean(delta[(sbn >= qs[j]) & (sbn <= qs[j + 1])]) ** 2) for j in range(5)]
    scv_emp = float(np.polyfit(qsb, qcv, 1)[0])
    print(
        f"Empirical Str6 (N={len(sbn)}): <Sd>/<Sb>={np.mean(sdn):.3f} | alpha={str6_fit['slp']:+.3f} "
        f"| r(b,d|i,mu)={str6_fit['r_bd']:+.3f} | r(i,d|b,mu)={str6_fit['r_id']:+.3f} | slp(CV2)={scv_emp:+.4f}"
    )
    print(
        f"Theorem 3 pure-replication regression-dilution formula (pH=0): "
        f"sig_i={sig_i:.3f}, sig_R={sig_R:.3f}, sig_r={sig_r:.3f} => alpha_rep = {alpha_rep_exact:+.3f}"
    )

    si_mean_emp = float(np.mean(sin))
    mu_mean_emp, mu_std_emp = float(np.mean(mu)), float(np.std(mu))
    sig_r_lin = float(np.std(rsep))
    M6, d06, rho6, g06, T06 = str6_fit["M6"], str6_fit["d06"], str6_fit["rho6"], str6_fit["g06"], str6_fit["T06"]

    def sim_lineage(rho, f_part, c_scale, g0_use=g06, N_gen=60000, seed=0):
        rng = np.random.default_rng(seed)
        sb_c = 1.0
        si_prev = si_mean_emp
        d_ii_mean = 0.5 * si_mean_emp
        d_ii_cv = math.sqrt(3.0) * sig_i
        d0_eff = d06 / c_scale
        sbs, sds, sis, mus, phs = [], [], [], [], []
        for n in range(N_gen):
            mu_c = max(0.0008, mu_mean_emp + mu_std_emp * float(rng.standard_normal()))
            d_ii = d_ii_mean * math.exp(-0.5 * d_ii_cv ** 2 + d_ii_cv * float(rng.standard_normal()))
            si_c = 0.5 * si_prev + d_ii
            s_rep = si_c * math.exp(g0_use + T06 * mu_c + sig_R * float(rng.standard_normal()))
            sd_det = float(sd_ftsz_det_vec(np.array([sb_c]), rho, d0_eff, f=f_part)[0])
            if rho < 1e-7:
                mn_d = sd_det - sb_c
                var_sd = (mn_d ** 2) / (M6 * (1.0 - f_part))
            else:
                kap = M6 / (2.0 * d0_eff)
                A_ = kap / (1.0 + rho)
                B_ = (f_part * M6 - A_ * sb_c) * (sb_c ** rho)
                var_N = (sd_det ** (-2.0 * rho)) * (
                    ((kap + rho * A_) / (2.0 * rho + 1.0)) * (sd_det ** (2.0 * rho + 1.0) - sb_c ** (2.0 * rho + 1.0))
                    + B_ * (sd_det ** rho - sb_c ** rho)
                )
                dN = kap - rho * M6 / sd_det
                var_sd = var_N / (dN ** 2)
                mn_d = sd_det - sb_c
            s_ftsz = sb_c + float(rng.gamma(mn_d ** 2 / var_sd, var_sd / mn_d))
            if s_ftsz >= s_rep:
                sd_c, ph = s_ftsz, 1.0
            else:
                sd_c, ph = s_rep, 0.0
            if n >= 5000:
                sbs.append(sb_c)
                sds.append(sd_c)
                sis.append(si_c)
                mus.append(mu_c)
                phs.append(ph)
            r = min(0.7, max(0.3, 0.5 + sig_r_lin * float(rng.standard_normal())))
            sb_c = r * sd_c
            si_prev = si_c

        sbs, sds, sis, mus, phs = map(np.array, (sbs, sds, sis, mus, phs))
        sbn_s, sdn_s, sin_s = sbs / np.mean(sbs), sds / np.mean(sbs), sis / np.mean(sbs)
        del_s = sdn_s - sbn_s
        slp = float(np.cov(sbn_s, del_s)[0, 1] / np.var(sbn_s))
        rbd = float(partial_corr(sbn_s, sdn_s, np.column_stack([sin_s, mus]))[0])
        rid = float(partial_corr(sin_s, sdn_s, np.column_stack([sbn_s, mus]))[0])
        rmd = float(np.corrcoef(sds[:-1], sds[1:])[0, 1])
        qs_s = np.quantile(sbn_s, np.linspace(0.0, 1.0, 6))
        qsb_s = [float(np.mean(sbn_s[(sbn_s >= qs_s[j]) & (sbn_s <= qs_s[j + 1])])) for j in range(5)]
        qcv_s = [float(np.var(del_s[(sbn_s >= qs_s[j]) & (sbn_s <= qs_s[j + 1])]) / np.mean(del_s[(sbn_s >= qs_s[j]) & (sbn_s <= qs_s[j + 1])]) ** 2) for j in range(5)]
        scv = float(np.polyfit(qsb_s, qcv_s, 1)[0])
        return float(np.mean(sds)), slp, float(np.mean(phs)), rbd, rid, rmd, scv

    out = {}
    for label, rho, fp, cs, g0u in [
        ("WT Str6 (calibrated Unified)", rho6, 0.50, 1.0, g06),
        ("clpX KD Case A (rho=0, fixed c*)", 0.00, 0.50, 1.0, g06),
        ("clpX KD Case B (rho=0, S_Z const)", 0.00, 0.50, 1.0 / (1.0 + rho6), g06),
        ("clpX KD Case C (rho=0, 1.5x N0)", 0.00, 0.50, 1.0 / (1.5 * (1.0 + rho6)), g06),
        ("FtsZ 2.0x OE in WT Str6", rho6, 0.50, 2.0, g06),
        ("Pure FtsZ Deg (no rep gate)", rho6, 0.50, 1.0, -5.0),
    ]:
        res = sim_lineage(rho, fp, cs, g0_use=g0u)
        out[label] = res
        print(
            f"  {label:34s} | <Sd>={res[0]:.3f} | alpha={res[1]:+.3f} | pH={res[2]:.3f} "
            f"| r(b,d|i,mu)={res[3]:+.3f} | r(i,d|b,mu)={res[4]:+.3f} | r_md={res[5]:.3f} | slp(CV2)={res[6]:+.4f}"
        )

    wt = out["WT Str6 (calibrated Unified)"]
    kdA = out["clpX KD Case A (rho=0, fixed c*)"]
    kdC = out["clpX KD Case C (rho=0, 1.5x N0)"]
    oe2 = out["FtsZ 2.0x OE in WT Str6"]
    pure = out["Pure FtsZ Deg (no rep gate)"]

    assert abs(wt[0] - 1.954) < 0.03 and -0.45 < wt[1] < -0.30 and 0.45 < wt[2] < 0.65
    assert wt[3] > 0.15 and wt[4] > 0.45 and wt[6] > 0.015
    assert kdA[2] < 0.08 and kdA[1] < -0.28, f"Expected uncompensated clpX KD to stay sizer-like: {kdA}"
    assert abs(kdA[1] - alpha_rep_exact) < 0.06, f"Expected Case A slope near exact alpha_rep={alpha_rep_exact}: {kdA[1]}"
    assert kdC[2] > 0.95 and abs(kdC[1]) < 0.03, f"Expected Case C to restore adder: {kdC}"
    assert (wt[0] - oe2[0]) / wt[0] < 0.08 and oe2[2] < 0.02, "Expected 2x FtsZ OE in slow growth to saturate quickly"
    assert abs(pure[4]) < 0.02, "Expected pure FtsZ model to fail r(si,Sd|Sb)"


def main():
    t0 = time.time()
    run_block1()
    run_block2()
    str6_fit, str6_data = run_block3()
    run_block4()
    run_block5(str6_fit, str6_data)
    dt = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
