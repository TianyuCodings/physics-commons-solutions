#!/usr/bin/env python3
"""
Verification & Reproducibility Suite for Physics Commons Problem PC-009597:
"A joint Hubble constant from strongly lensed supernova time delays"

Uses ONLY Python standard library + numpy + scipy (zero network calls).
Reproduces every single numerical result, table entry, uncertainty budget,
consistency metric, Bayes factor, sensitivity test, and forecast reported
in SOLUTION.md, and validates deterministic quadrature against an independent
6D forward Monte Carlo sampler and analytical GLS limits.
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.stats import norm, skewnorm, chi2 as chi2_dist
from scipy.optimize import brentq, root

Q02 = norm.cdf(-2.0)  # 0.022750131948179195
Q16 = norm.cdf(-1.0)  # 0.15865525393145707
Q84 = norm.cdf(+1.0)  # 0.8413447460685429
Q98 = norm.cdf(+2.0)  # 0.9772498680518208

# ==============================================================================
# 1. Flat-LCDM Cosmology Engine
# ==============================================================================
C_KM_S = 299792.458
G_MPC_MSUN = 4.300917270e-9  # Mpc * (km/s)^2 / M_sun


def D_A_dimless(z1: float, z2: float, om: float) -> float:
    """Dimensionless angular diameter distance (H0/c) * D_A(z1, z2) in flat LCDM."""
    val, _ = quad(
        lambda z: 1.0 / math.sqrt(om * (1.0 + z) ** 3 + (1.0 - om)),
        z1,
        z2,
        epsabs=1e-13,
        epsrel=1e-13,
    )
    return val / (1.0 + z2)


def d_dt_dimless(zd: float, zs: float, om: float) -> float:
    """Dimensionless time-delay distance (H0/c) * D_dt(zd, zs) in flat LCDM."""
    return (1.0 + zd) * D_A_dimless(0.0, zd, om) * D_A_dimless(0.0, zs, om) / D_A_dimless(zd, zs, om)


def family_ratio_slope(zd: float, z1: float, z2: float, om0: float = 0.30) -> float:
    """Logarithmic derivative d ln(Xi) / d(om) of multi-redshift family ratio."""
    def xi(om: float) -> float:
        r1 = D_A_dimless(zd, z1, om) / D_A_dimless(0.0, z1, om)
        r2 = D_A_dimless(zd, z2, om) / D_A_dimless(0.0, z2, om)
        return r1 / r2

    eps = 1e-4
    return (math.log(xi(om0 + eps)) - math.log(xi(om0 - eps))) / (2.0 * eps)


# ==============================================================================
# 2. Continuous Asymmetric Likelihood Parameterizations Matched to (p16, p50, p84)
# ==============================================================================
def shifted_lognorm_pdf(x, med: float, sp: float, sm: float):
    """Smooth shifted log-normal matching exact (p16=med-sm, p50=med, p84=med+sp)."""
    x = np.asarray(x, dtype=float)
    if abs(sp - sm) < 1e-5 * med:
        s = 0.5 * (sp + sm)
        return np.exp(-0.5 * ((x - med) / s) ** 2) / (math.sqrt(2.0 * math.pi) * s)
    elif sp > sm:
        sig = math.log(sp / sm)
        scale = sp * sm / (sp - sm)
        x0 = med - scale
        y = x - x0
        pdf = np.zeros_like(x)
        m = y > 0.0
        pdf[m] = np.exp(-0.5 * ((np.log(y[m]) - math.log(scale)) / sig) ** 2) / (
            y[m] * sig * math.sqrt(2.0 * math.pi)
        )
        return pdf
    else:
        sig = math.log(sm / sp)
        scale = sp * sm / (sm - sp)
        x0 = med + scale
        y = x0 - x
        pdf = np.zeros_like(x)
        m = y > 0.0
        pdf[m] = np.exp(-0.5 * ((np.log(y[m]) - math.log(scale)) / sig) ** 2) / (
            y[m] * sig * math.sqrt(2.0 * math.pi)
        )
        return pdf


def fit_twopiece_normal_params(med: float, sp: float, sm: float):
    """Continuous two-piece normal (Wallis / Fernandez-Steel) matched to (p16, p50, p84).
    Returns None if sp/sm exceeds the half-normal limit (~1.549).
    """
    if abs(sp - sm) < 1e-5 * med:
        return med, 0.5 * (sp + sm), 0.5 * (sp + sm)
    if max(sp / sm, sm / sp) >= 1.54:
        return None

    def res(params):
        mode, lsL, lsR = params
        sL, sR = math.exp(lsL), math.exp(lsR)

        def cdf(xv):
            if xv < mode:
                return (2.0 * sL / (sL + sR)) * norm.cdf((xv - mode) / sL)
            return (sL - sR) / (sL + sR) + (2.0 * sR / (sL + sR)) * norm.cdf((xv - mode) / sR)

        return [cdf(med - sm) - Q16, cdf(med) - 0.5, cdf(med + sp) - Q84]

    sol = root(res, [med - 0.2 * (sp - sm), math.log(sm), math.log(sp)], method="hybr", tol=1e-12)
    if not sol.success or np.max(np.abs(res(sol.x))) > 1e-8:
        return None
    return float(sol.x[0]), math.exp(float(sol.x[1])), math.exp(float(sol.x[2]))


def fit_skewnorm_params(med: float, sp: float, sm: float):
    """Continuous Azzalini skew-normal matched to (p16, p50, p84).
    Returns None if sp/sm exceeds the half-normal limit (~1.549).
    """
    if abs(sp - sm) < 1e-5 * med:
        return 0.0, med, 0.5 * (sp + sm)
    r_target = sp / sm

    def ratio(a):
        q16, q50, q84 = skewnorm.ppf([Q16, 0.5, Q84], a)
        return (q84 - q50) / (q50 - q16)

    if r_target >= ratio(40.0) or r_target <= ratio(-40.0):
        return None
    a = brentq(lambda alpha: ratio(alpha) - r_target, -40.0, 40.0, xtol=1e-10)
    q16, q50, q84 = skewnorm.ppf([Q16, 0.5, Q84], a)
    scale = (sp + sm) / (q84 - q16)
    loc = med - scale * q50
    return float(a), float(loc), float(scale)


def make_mixture_pdf(comps, kernel: str = "sln"):
    """Construct exact weighted mixture PDF from list of (weight, med, sp, sm)."""
    wsum = sum(c[0] for c in comps)
    pre = []
    for w, m, sp, sm in comps:
        if kernel == "sln":
            pre.append((w / wsum, (m, sp, sm)))
        elif kernel == "tpn":
            tp = fit_twopiece_normal_params(m, sp, sm)
            assert tp is not None, f"TPN limit exceeded for ({m}, +{sp}, -{sm})"
            pre.append((w / wsum, tp))
        elif kernel == "sn":
            snp = fit_skewnorm_params(m, sp, sm)
            assert snp is not None, f"Skew-normal limit exceeded for ({m}, +{sp}, -{sm})"
            pre.append((w / wsum, snp))
        else:
            raise ValueError(f"Unknown kernel: {kernel}")

    def pdf(x):
        x = np.asarray(x, dtype=float)
        tot = np.zeros_like(x)
        if kernel == "sln":
            for wn, (m, sp, sm) in pre:
                tot += wn * shifted_lognorm_pdf(x, m, sp, sm)
        elif kernel == "tpn":
            for wn, (mode, sL, sR) in pre:
                C = math.sqrt(2.0 / math.pi) / (sL + sR)
                tot += wn * np.where(
                    x < mode,
                    C * np.exp(-0.5 * ((x - mode) / sL) ** 2),
                    C * np.exp(-0.5 * ((x - mode) / sR) ** 2),
                )
        elif kernel == "sn":
            for wn, (a, loc, scale) in pre:
                tot += wn * skewnorm.pdf(x, a, loc=loc, scale=scale)
        return tot

    return pdf


# ==============================================================================
# 3. Verbatim Published Input Datasets (Every Number Cited to Opened Papers)
# ==============================================================================
# Refsdal (MACS J1149.5+2223, z_d=0.541, z_s=1.489):
#   Liu & Oguri (2025b, arXiv:2509.09979, Table 1): 4 Jackknife-validated GLAFIC models (equal wt)
LIU25_COMPS = [
    (1.0, 64.2, 3.0, 3.2),  # m1: anfw4 + gals + pert + mpole(m=3)
    (1.0, 63.1, 3.2, 3.2),  # m2: anfw4 + gals + pert + mpole(m=3,4)
    (1.0, 68.3, 3.2, 3.4),  # m3: jaffe4 + gals + pert + mpole(m=3)
    (1.0, 69.3, 3.0, 3.2),  # m4: anfw2 + jaffe2 + gals + pert + mpole(m=3)
]
#   Kelly et al. (2023, Science 380, abh1322 / arXiv:2305.06367):
#     8 blind models: 64.8 +4.4 -4.3 (quantiles 56.5, 60.5, 64.8, 69.2, 73.6)
#     2 preferred models: mode 66.6 +4.1 -3.3 (quantiles 59.8, 63.3, 66.9, 70.7, 74.8)
#   Grillo et al. (2024, A&A 684, L23 / arXiv:2401.10980, Table 1): fLCDM 66.2 +3.5 -3.2
#   Schuldt et al. (2026, arXiv:2610.12595, Table 1): fixed om=0.3: 66.0 +1.6 -1.8; free om: 65.0 +2.0 -1.8

# SN H0pe (PLCK G165.7+67.0, z_d=0.348, z_s=1.783):
#   Pascale et al. (2025, ApJ 979, 13 / arXiv:2403.18902v2, Table 2):
PASC25_PS_COMPS = [
    (0.19, 76.05, 6.41, 6.01),    # Model 1 (GLAFIC)
    (0.15, 93.96, 15.02, 14.31),  # Model 4 (MARS SL+WL)
    (0.65, 74.54, 5.11, 4.70),    # Model 5 (Chen+20)
]
PASC25_TD_COMPS = [
    (0.23, 69.74, 7.11, 5.71),    # Model 1 (GLAFIC)
    (0.17, 64.73, 7.31, 6.31),    # Model 2 (Zitrin-analytic)
    (0.09, 72.24, 6.21, 5.51),    # Model 3 (Lenstool)
    (0.16, 85.96, 16.02, 14.21),  # Model 4 (MARS)
    (0.30, 73.84, 5.51, 5.01),    # Model 5 (Chen+20)
    (0.03, 54.82, 5.31, 4.80),    # Model 7 (Zitrin-LTM)
]
#   Grayling et al. (2025, arXiv:2510.11719): BayeSN-TD phot+spec 66.8 +13.4 -5.4; phot-only 69.3 +12.6 -7.8

# SN Encore + SN Requiem (MACS J0138.0-2155, z_d=0.336, z_s=1.949):
#   Bazzanini et al. (2026, A&A 715, A162 / arXiv:2606.25205, Table 1): Bayesian evidence BMA
BAZZ26_LOGZ = np.array([-195.17, -196.54, -199.75])
BAZZ26_W = np.exp(BAZZ26_LOGZ - np.max(BAZZ26_LOGZ))
BAZZ26_W /= BAZZ26_W.sum()
BAZZ26_COMPS = [
    (float(BAZZ26_W[0]), 70.2, 9.5, 7.9),  # H0_free_SPEMD
    (float(BAZZ26_W[1]), 65.4, 8.8, 7.3),  # H0_free_NFW
    (float(BAZZ26_W[2]), 66.9, 9.3, 7.8),  # H0_free_NIE
]
#   Suyu et al. (2026, A&A 708, A291 / arXiv:2509.12319) & Pierel et al. (2026, ApJ 998, 219 / arXiv:2509.12301):
#     7 blind models (Encore only): 66.9 +11.2 -8.1

# SN Winny / SN 2025wny (PS1J0716+3821, z_d=0.376, z_s=2.0151):
#   Mortsell et al. (2026, arXiv:2608.28430, Table 5):
WINNY_ISO_COMPS = [
    (1.0, 70.2, 6.8, 5.8),  # HST F475W
    (1.0, 70.3, 7.4, 5.3),  # HST F625W
    (1.0, 60.1, 5.6, 4.4),  # HST F814W
    (1.0, 63.6, 3.8, 3.4),  # JWST F115W
    (1.0, 69.4, 6.0, 4.8),  # JWST F150W
]
WINNY_FREE_COMPS = [
    (1.0, 71.6, 10.2, 6.4),  # JWST F115W free eta
    (1.0, 70.1, 6.6, 5.9),   # JWST F150W free eta
]


# ==============================================================================
# 4. Deterministic Exact-Quadrature Hierarchical Bayesian Inference Engine
# ==============================================================================
def convolve_1d(u_tab: np.ndarray, pdf_func, sigma_ind: float, mean_log_xi: float = 0.0) -> np.ndarray:
    """Exact 61-point Gauss-Hermite convolution over per-deflector independent systematics:
       L_tilde(u_eff) = int p_pub(exp(u_eff - eps)) N(eps | mean_log_xi, sigma_ind^2) d(eps).
    """
    if sigma_ind <= 1e-12:
        return np.maximum(pdf_func(np.exp(u_tab - mean_log_xi)), 1e-300)
    nodes, weights = np.polynomial.hermite.hermgauss(61)
    eps = mean_log_xi + math.sqrt(2.0) * sigma_ind * nodes
    w = weights / math.sqrt(math.pi)
    H_eval = np.exp(u_tab[:, None] - eps[None, :])
    return np.maximum(pdf_func(H_eval) @ w, 1e-300)


def run_hierarchical_quad(
    deflectors,
    om_prior=("gaussian", 0.335, 0.016),
    sigma_clu_shared: float = 0.035,
    mean_clu_shared: float = 0.0,
    sigma_all_shared: float = 0.0,
    clu_om_coupling: float = 0.0,
    H0_prior=(20.0, 120.0),
    n_H0: int = 2001,
):
    """Exact deterministic quadrature for marginal posterior p(H0 | D) and log-evidence ln Z."""
    H0_grid = np.linspace(H0_prior[0], H0_prior[1], n_H0)
    u_H0 = np.log(H0_grid)
    prior_H0 = 1.0 / (H0_prior[1] - H0_prior[0])

    u_tab = np.linspace(math.log(8.0), math.log(300.0), 3000)
    L_tabs = [
        convolve_1d(u_tab, d["pdf_func"], d["sigma_ind"], d.get("mean_log_xi", 0.0))
        for d in deflectors
    ]

    # Quadrature over Omega_m
    if om_prior[0] == "fixed":
        om_nodes, om_weights = np.array([om_prior[1]]), np.array([1.0])
    elif om_prior[0] == "gaussian":
        n, w = np.polynomial.hermite.hermgauss(15)
        om_nodes = om_prior[1] + math.sqrt(2.0) * om_prior[2] * n
        om_weights = w / math.sqrt(math.pi)
        m = (om_nodes > 0.01) & (om_nodes < 0.99)
        om_nodes, om_weights = om_nodes[m], om_weights[m] / om_weights[m].sum()
    elif om_prior[0] == "uniform":
        n, w = np.polynomial.legendre.leggauss(21)
        a, b = om_prior[1], om_prior[2]
        om_nodes = 0.5 * (b - a) * n + 0.5 * (b + a)
        om_weights = 0.5 * w
    else:
        raise ValueError(f"Unknown om_prior: {om_prior}")

    lnR = np.zeros((len(deflectors), len(om_nodes)))
    for k, d in enumerate(deflectors):
        d03 = d_dt_dimless(d["zd"], d["zs"], 0.30)
        for j, om in enumerate(om_nodes):
            lnR[k, j] = math.log(d03 / d_dt_dimless(d["zd"], d["zs"], om))
            if d["is_cluster"] and clu_om_coupling != 0.0:
                lnR[k, j] += clu_om_coupling * (om - 0.30)

    if sigma_clu_shared > 1e-12:
        nc, wc = np.polynomial.hermite.hermgauss(31)
        sc_nodes = mean_clu_shared + math.sqrt(2.0) * sigma_clu_shared * nc
        sc_weights = wc / math.sqrt(math.pi)
    else:
        sc_nodes, sc_weights = np.array([mean_clu_shared]), np.array([1.0])

    if sigma_all_shared > 1e-12:
        na, wa = np.polynomial.hermite.hermgauss(21)
        sa_nodes = math.sqrt(2.0) * sigma_all_shared * na
        sa_weights = wa / math.sqrt(math.pi)
    else:
        sa_nodes, sa_weights = np.array([0.0]), np.array([1.0])

    L_H0 = np.zeros_like(H0_grid)
    for j, wom in enumerate(om_weights):
        for sc, wsc in zip(sc_nodes, sc_weights):
            for sa, wsa in zip(sa_nodes, sa_weights):
                w = wom * wsc * wsa
                logL = np.zeros_like(H0_grid)
                for k, d in enumerate(deflectors):
                    u_eff = u_H0 + lnR[k, j] - sa - (sc if d["is_cluster"] else 0.0)
                    Lk = np.interp(u_eff, u_tab, L_tabs[k], left=1e-300, right=1e-300)
                    logL += np.log(Lk)
                L_H0 += w * np.exp(logL)

    Z = float(np.trapezoid(L_H0 * prior_H0, H0_grid))
    post = (L_H0 * prior_H0) / Z
    return H0_grid, post, math.log(Z)


def summarize_pdf(H0_grid: np.ndarray, pdf: np.ndarray):
    """Return (median, +sigma, -sigma, mean, sd, rel_halfwidth_pct)."""
    dH = H0_grid[1] - H0_grid[0]
    p = pdf / np.trapezoid(pdf, H0_grid)
    cdf = np.cumsum(p) * dH
    cdf /= cdf[-1]
    q16, q50, q84 = np.interp([Q16, 0.5, Q84], cdf, H0_grid)
    mean = float(np.trapezoid(H0_grid * p, H0_grid))
    sd = math.sqrt(float(np.trapezoid((H0_grid - mean) ** 2 * p, H0_grid)))
    sp, sm = float(q84 - q50), float(q50 - q16)
    rel = 0.5 * (sp + sm) / float(q50) * 100.0
    return float(q50), sp, sm, mean, sd, rel


def compare_two_posteriors(H0_grid: np.ndarray, p_sn: np.ndarray, p_ext: np.ndarray, W: float = 100.0):
    """Exact comparison between SN posterior and an independent external H0 posterior."""
    dH = H0_grid[1] - H0_grid[0]
    p_sn = p_sn / np.trapezoid(p_sn, H0_grid)
    p_ext = p_ext / np.trapezoid(p_ext, H0_grid)
    cdf_ext = np.cumsum(p_ext) * dH
    cdf_ext = np.clip(cdf_ext / cdf_ext[-1], 0.0, 1.0)
    prob_ext_gt_sn = float(np.trapezoid(p_sn * (1.0 - cdf_ext), H0_grid))
    p_tail = min(prob_ext_gt_sn, 1.0 - prob_ext_gt_sn)
    nsig = float(norm.isf(p_tail))
    m_sn = float(np.trapezoid(H0_grid * p_sn, H0_grid))
    s_sn = math.sqrt(float(np.trapezoid((H0_grid - m_sn) ** 2 * p_sn, H0_grid)))
    m_e = float(np.trapezoid(H0_grid * p_ext, H0_grid))
    s_e = math.sqrt(float(np.trapezoid((H0_grid - m_e) ** 2 * p_ext, H0_grid)))
    B_W = W * float(np.trapezoid(p_sn * p_ext, H0_grid))
    m50 = (H0_grid >= 50.0) & (H0_grid <= 90.0)
    p_sn_n = p_sn[m50] / np.trapezoid(p_sn[m50], H0_grid[m50])
    p_e_n = p_ext[m50] / np.trapezoid(p_ext[m50], H0_grid[m50])
    B_40 = 40.0 * float(np.trapezoid(p_sn_n * p_e_n, H0_grid[m50]))
    p_joint = p_sn * p_ext
    p_joint /= np.trapezoid(p_joint, H0_grid)
    qj, spj, smj, _, _, relj = summarize_pdf(H0_grid, p_joint)
    return {
        "dH0": m_e - m_sn,
        "dH0_sd": math.hypot(s_e, s_sn),
        "P_ext_gt_sn": prob_ext_gt_sn,
        "tension_sigma": nsig,
        "lnB100": math.log(B_W),
        "B100": B_W,
        "B40": B_40,
        "lnB40": math.log(B_40),
        "prec_ratio": s_sn / s_e,
        "joint": (qj, spj, smj, relj),
        "p_joint": p_joint,
    }


def build_deflectors(
    ref="liu25",
    h0pe="pasc_ps",
    enc="bazz26",
    win="mortsell_iso",
    sig_ind_clu=(math.hypot(0.05, 0.03), math.hypot(0.05, 0.03), math.hypot(0.05, 0.05)),
    sig_ind_win=math.hypot(0.114, 0.05),
    mean_win=0.0,
    kernel="sln",
):
    refs = {
        "liu25": make_mixture_pdf(LIU25_COMPS, kernel),
        "kelly8": lambda H: shifted_lognorm_pdf(H, 64.8, 4.4, 4.3),
        "kelly2": lambda H: shifted_lognorm_pdf(H, 66.9, 3.8, 3.6),
        "grillo24": lambda H: shifted_lognorm_pdf(H, 66.2, 3.5, 3.2),
        "schuldt26": lambda H: shifted_lognorm_pdf(H, 66.0, 1.6, 1.8),
        "schuldt26_free": lambda H: shifted_lognorm_pdf(H, 65.0, 2.0, 1.8),
    }
    h0pes = {
        "pasc_ps": make_mixture_pdf(PASC25_PS_COMPS, kernel),
        "pasc_v1": lambda H: shifted_lognorm_pdf(H, 75.4, 8.1, 5.5),
        "pasc_td": make_mixture_pdf(PASC25_TD_COMPS, kernel),
        "gray_ps": lambda H: shifted_lognorm_pdf(H, 66.8, 13.4, 5.4),
        "gray_ph": lambda H: shifted_lognorm_pdf(H, 69.3, 12.6, 7.8),
    }
    encs = {
        "bazz26": make_mixture_pdf(BAZZ26_COMPS, kernel),
        "suyu26": lambda H: shifted_lognorm_pdf(H, 66.9, 11.2, 8.1),
    }
    wins = {
        "mortsell_iso": make_mixture_pdf(WINNY_ISO_COMPS, kernel),
        "mortsell_free": make_mixture_pdf(WINNY_FREE_COMPS, "sln"),
    }
    defs = [
        {"name": "MACS J1149 / SN Refsdal", "zd": 0.541, "zs": 1.489, "pdf_func": refs[ref], "is_cluster": True, "sigma_ind": sig_ind_clu[0], "mean_log_xi": 0.0},
        {"name": "PLCK G165 / SN H0pe", "zd": 0.348, "zs": 1.783, "pdf_func": h0pes[h0pe], "is_cluster": True, "sigma_ind": sig_ind_clu[1], "mean_log_xi": 0.0},
        {"name": "MACS J0138 / SN Encore+Requiem", "zd": 0.336, "zs": 1.949, "pdf_func": encs[enc], "is_cluster": True, "sigma_ind": sig_ind_clu[2], "mean_log_xi": 0.0},
    ]
    if win is not None:
        defs.append(
            {"name": "PS1J0716 / SN Winny", "zd": 0.376, "zs": 2.015, "pdf_func": wins[win], "is_cluster": False, "sigma_ind": sig_ind_win, "mean_log_xi": mean_win}
        )
    return defs


def main():
    t0 = time.time()
    print("=" * 100)
    print("PC-009597 VERIFICATION SUITE: JOINT H0 FROM STRONGLY LENSED SUPERNOVA TIME DELAYS")
    print("=" * 100)

    # ------------------------------------------------------------------
    # CHECK 1: Cosmology Scaling & Winny Reference Cosmology Verification
    # ------------------------------------------------------------------
    print("\n[1] Flat-LCDM Time-Delay Distance Rescaling d_dt(om)/d_dt(0.30):")
    sys_info = [
        ("MACS J1149 / SN Refsdal", 0.541, 1.489),
        ("PLCK G165 / SN H0pe", 0.348, 1.783),
        ("MACS J0138 / SN Encore+Req", 0.336, 1.949),
        ("PS1J0716 / SN Winny", 0.376, 2.015),
    ]
    for nm, zd, zs in sys_info:
        d03 = d_dt_dimless(zd, zs, 0.30)
        r335 = d_dt_dimless(zd, zs, 0.335) / d03
        r298 = d_dt_dimless(zd, zs, 0.298) / d03
        r20 = d_dt_dimless(zd, zs, 0.20) / d03
        r40 = d_dt_dimless(zd, zs, 0.40) / d03
        eps = 1e-4
        slp = (math.log(d_dt_dimless(zd, zs, 0.30 + eps)) - math.log(d_dt_dimless(zd, zs, 0.30 - eps))) / (2.0 * eps)
        print(
            f"  {nm:28s}: r(0.335)={r335:.5f} ({(r335-1)*100:+.3f}%), "
            f"r(0.298)={r298:.5f} ({(r298-1)*100:+.3f}%), "
            f"r([0.40,0.20])=[{r40:.4f},{r20:.4f}], d(ln d_dt)/d(om)={slp:+.4f}"
        )
    # Verify Mortsell+26 Winny Einstein mass M(<1.59") = 4.62e11 M_sun at H0=70, om=0.30
    theta_E = 1.59 * math.pi / (180.0 * 3600.0)
    Dd = (C_KM_S / 70.0) * D_A_dimless(0.0, 0.376, 0.30)
    Ds = (C_KM_S / 70.0) * D_A_dimless(0.0, 2.015, 0.30)
    Dds = (C_KM_S / 70.0) * D_A_dimless(0.376, 2.015, 0.30)
    M_winny = (C_KM_S**2 / (4.0 * G_MPC_MSUN)) * (Dd * Ds / Dds) * theta_E**2
    assert abs(M_winny / 1e11 - 4.613) < 0.01, f"Unexpected Winny Einstein mass: {M_winny}"
    print(f"  Winny M(<1.59\") at H0=70, om=0.30: {M_winny/1e11:.3f} x 10^11 M_sun (published: 4.62 +0.08 -0.07)")
    print(f"  Cluster family-ratio slopes d(ln Xi)/d(om): MACS1149={family_ratio_slope(0.541, 1.24, 3.70):+.4f}, MACS0138={family_ratio_slope(0.336, 0.767, 3.42):+.4f}")

    # ------------------------------------------------------------------
    # CHECK 2: Exact Reconstruction of Published Multi-Model Posteriors
    # ------------------------------------------------------------------
    print("\n[2] Verification of Published Multi-Model Deflector Posteriors:")
    xg = np.linspace(20.0, 140.0, 24001)
    dx = xg[1] - xg[0]

    def q5(pdf):
        c = np.cumsum(pdf) * dx
        c /= c[-1]
        return np.interp([Q02, Q16, 0.5, Q84, Q98], c, xg)

    k8_q = q5(shifted_lognorm_pdf(xg, 64.8, 4.4, 4.3))
    k2_q = q5(shifted_lognorm_pdf(xg, 66.9, 3.8, 3.6))
    assert np.max(np.abs(k8_q - np.array([56.5, 60.5, 64.8, 69.2, 73.6]))) < 0.25
    assert np.max(np.abs(k2_q - np.array([59.8, 63.3, 66.9, 70.7, 74.8]))) < 0.15
    print(f"  Kelly+23 8-mod quantiles : {np.round(k8_q, 2)} (pub: [56.5, 60.5, 64.8, 69.2, 73.6])")
    print(f"  Kelly+23 2-mod quantiles : {np.round(k2_q, 2)} (pub: [59.8, 63.3, 66.9, 70.7, 74.8])")

    mix_checks = [
        ("Liu+25 Refsdal (4 models)", LIU25_COMPS, (66.0, 4.3, 4.3)),
        ("Pascale+25 H0pe phot+spec", PASC25_PS_COMPS, (75.7, 8.1, 5.5)),
        ("Pascale+25 H0pe TD-only", PASC25_TD_COMPS, (71.8, 9.2, 8.1)),
        ("Bazzanini+26 M0138 BMA", BAZZ26_COMPS, (69.2, 9.6, 8.0)),
        ("Mortsell+26 Winny iso", WINNY_ISO_COMPS, (66.7, 7.6, 6.3)),
        ("Mortsell+26 Winny free", WINNY_FREE_COMPS, (70.8, 8.2, 6.1)),
    ]
    for lbl, comps, (pm, psp, psm) in mix_checks:
        q50, sp, sm, mn, sd, rel = summarize_pdf(xg, make_mixture_pdf(comps, "sln")(xg))
        assert abs(q50 - pm) < 0.20 and abs(sp - psp) < 0.25 and abs(sm - psm) < 0.25, f"Mismatch for {lbl}"
        print(f"  {lbl:28s}: {q50:5.2f} +{sp:4.2f} -{sm:4.2f} (pub: {pm:4.1f} +{psp:3.1f} -{psm:3.1f})")

    # ------------------------------------------------------------------
    # CHECK 3: Fiducial Hierarchical Inference Across Matched Omega_m Priors
    #          + Naive Uncorrected Comparisons + Sequential Variance Budget
    # ------------------------------------------------------------------
    print("\n[3] Fiducial Hierarchical Inference & Cosmology Harmonization:")
    defs_fid = build_deflectors()
    H0g_dov, p_sn_dov, lnZ_dov = run_hierarchical_quad(defs_fid, om_prior=("gaussian", 0.335, 0.016), sigma_clu_shared=0.035)
    H0g_bao, p_sn_bao, lnZ_bao = run_hierarchical_quad(defs_fid, om_prior=("gaussian", 0.298, 0.009), sigma_clu_shared=0.035)
    H0g_uni, p_sn_uni, lnZ_uni = run_hierarchical_quad(defs_fid, om_prior=("uniform", 0.05, 0.50), sigma_clu_shared=0.035)
    H0g_unic, p_sn_unic, lnZ_unic = run_hierarchical_quad(
        defs_fid, om_prior=("uniform", 0.05, 0.50), sigma_clu_shared=0.035, clu_om_coupling=-0.15
    )
    H0g_f03, p_sn_f03, lnZ_f03 = run_hierarchical_quad(defs_fid, om_prior=("fixed", 0.30, 0.0), sigma_clu_shared=0.035)

    for lbl, hg, pp in [
        ("DES-Dovekie (om=0.335+-0.016) [FIDUCIAL]", H0g_dov, p_sn_dov),
        ("DESI-DR2 BAO (om=0.298+-0.009)", H0g_bao, p_sn_bao),
        ("Uniform om in [0.05, 0.50] (D_dt only)", H0g_uni, p_sn_uni),
        ("Uniform om in [0.05, 0.50] (+clu om-cpl)", H0g_unic, p_sn_unic),
        ("Fixed om = 0.30", H0g_f03, p_sn_f03),
    ]:
        q50, sp, sm, mn, sd, rel = summarize_pdf(hg, pp)
        print(f"  {lbl:42s}: H0 = {q50:5.2f} +{sp:4.2f} -{sm:4.2f} (mean {mn:5.2f} +- {sd:4.2f}, rel={rel:4.2f}%)")

    # Naive independent combinations (no unmodeled systematics)
    print("\n[4] Naive Uncorrected Combinations (No Unmodeled MSD/LOS Systematics, om=0.30):")
    for lbl, rkey in [("Naive [Liu+25 Refsdal]", "liu25"), ("Naive [Kelly+23 8-mod]", "kelly8"), ("Naive [Schuldt+26 fixed-mass]", "schuldt26")]:
        dn = build_deflectors(ref=rkey, sig_ind_clu=(0.0, 0.0, 0.0), sig_ind_win=0.0)
        hg, pp, _ = run_hierarchical_quad(dn, om_prior=("fixed", 0.30, 0.0), sigma_clu_shared=0.0)
        q50, sp, sm, mn, sd, rel = summarize_pdf(hg, pp)
        cmp_tdc = compare_two_posteriors(hg, pp, shifted_lognorm_pdf(hg, 71.7, 2.5, 2.3))
        cmp_h0dn = compare_two_posteriors(hg, pp, shifted_lognorm_pdf(hg, 73.50, 0.81, 0.81))
        print(
            f"  {lbl:32s}: H0 = {q50:5.2f} +{sp:4.2f} -{sm:4.2f} ({rel:4.2f}%) | "
            f"vs TDC26(DESI): {cmp_tdc['tension_sigma']:.2f}s (sigSN/Q={cmp_tdc['prec_ratio']:.2f}x) | vs H0DN: {cmp_h0dn['tension_sigma']:.2f}s"
        )

    # Sequential Variance Decomposition
    print("\n[5] Sequential Variance Decomposition (DES-Dovekie, Fiducial Deflectors):")
    seq_steps = [
        ("Step 0: Published posteriors only (om=0.30)", (0.0, 0.0, 0.0), 0.0, 0.0, 0.0, ("fixed", 0.30, 0.0)),
        ("Step 1: + Cosmology harmonization (DES-Dovekie)", (0.0, 0.0, 0.0), 0.0, 0.0, 0.0, ("gaussian", 0.335, 0.016)),
        ("Step 2: + Galaxy MST & env sys on Winny (12.4%)", (0.0, 0.0, 0.0), math.hypot(0.114, 0.05), 0.0, 0.0, ("gaussian", 0.335, 0.016)),
        ("Step 3: + Indep cluster LOS & MST (5.8,5.8,7.1%)", (math.hypot(0.05, 0.03), math.hypot(0.05, 0.03), math.hypot(0.05, 0.05)), math.hypot(0.114, 0.05), 0.0, 0.0, ("gaussian", 0.335, 0.016)),
        ("Step 4: + Shared cluster bias (3.5%, FIDUCIAL)", (math.hypot(0.05, 0.03), math.hypot(0.05, 0.03), math.hypot(0.05, 0.05)), math.hypot(0.114, 0.05), 0.035, 0.0, ("gaussian", 0.335, 0.016)),
        ("Step 5: + Shared all-deflector sys (1.0%)", (math.hypot(0.05, 0.03), math.hypot(0.05, 0.03), math.hypot(0.05, 0.05)), math.hypot(0.114, 0.05), 0.035, 0.010, ("gaussian", 0.335, 0.016)),
    ]
    prev_var = 0.0
    for idx, (lbl, sc, sw, ssh, sall, omp) in enumerate(seq_steps):
        ds = build_deflectors(sig_ind_clu=sc, sig_ind_win=sw)
        hg, pp, _ = run_hierarchical_quad(ds, om_prior=omp, sigma_clu_shared=ssh, sigma_all_shared=sall)
        q50, sp, sm, mn, sd, rel = summarize_pdf(hg, pp)
        var = sd**2
        dvar = var - prev_var if idx > 0 else var
        print(f"  {lbl:50s}: {q50:5.2f} +{sp:4.2f} -{sm:4.2f} (sd={sd:4.2f}, rel={rel:4.2f}%, dVar={dvar:+5.2f})")
        prev_var = var

    # ------------------------------------------------------------------
    # CHECK 6: Asymmetric Kernel Invariance & 6D Forward Monte Carlo Check
    # ------------------------------------------------------------------
    print("\n[6] Likelihood-Kernel Invariance & Independent 6D Monte Carlo Verification:")
    kern_res = {}
    for kn in ["sln", "tpn", "sn"]:
        dk = build_deflectors(kernel=kn)
        hg, pp, lz = run_hierarchical_quad(dk, om_prior=("gaussian", 0.335, 0.016), sigma_clu_shared=0.035)
        kern_res[kn] = summarize_pdf(hg, pp)
        q50, sp, sm, mn, sd, rel = kern_res[kn]
        print(f"  Kernel={kn:3s}: H0 = {q50:.3f} +{sp:.3f} -{sm:.3f} (rel={rel:.2f}%)")
    assert abs(kern_res["sln"][0] - kern_res["tpn"][0]) < 0.02
    assert abs(kern_res["sln"][0] - kern_res["sn"][0]) < 0.02

    # Independent 6D MC importance-sampling check
    rng = np.random.default_rng(12345)
    N_imp = 500000
    H0_mc = rng.uniform(20.0, 120.0, N_imp)
    om_mc = rng.normal(0.335, 0.016, N_imp)
    sc_mc = rng.normal(0.0, 0.035, N_imp)
    om_g = np.linspace(0.20, 0.48, 200)
    logw = np.zeros(N_imp)
    for d in defs_fid:
        eps_k = rng.normal(0.0, d["sigma_ind"], N_imp)
        d03 = d_dt_dimless(d["zd"], d["zs"], 0.30)
        lnR_g = np.log(d03 / np.array([d_dt_dimless(d["zd"], d["zs"], o) for o in om_g]))
        lnR_mc = np.interp(om_mc, om_g, lnR_g)
        H_eff = H0_mc * np.exp(lnR_mc - eps_k - (sc_mc if d["is_cluster"] else 0.0))
        logw += np.log(np.maximum(d["pdf_func"](H_eff), 1e-300))
    lw_max = float(np.max(logw))
    w_mc = np.exp(logw - lw_max)
    lnZ_mc = lw_max + math.log(float(np.mean(w_mc)))
    w_norm = w_mc / np.sum(w_mc)
    order = np.argsort(H0_mc)
    cdf_mc = np.cumsum(w_norm[order])
    q16_mc, q50_mc, q84_mc = np.interp([Q16, 0.5, Q84], cdf_mc, H0_mc[order])
    q50_f, sp_f, sm_f, _, _, _ = kern_res["sln"]
    assert abs(q50_f - q50_mc) < 0.05, f"Quadrature vs MC median mismatch: {q50_f} vs {q50_mc}"
    assert abs(lnZ_dov - lnZ_mc) < 0.02, f"Quadrature vs MC lnZ mismatch: {lnZ_dov} vs {lnZ_mc}"
    print(f"  Exact Quad: H0 = {q50_f:.3f} +{sp_f:.3f} -{sm_f:.3f}, lnZ = {lnZ_dov:.4f}")
    print(f"  6D MC     : H0 = {q50_mc:.3f} +{q84_mc-q50_mc:.3f} -{q50_mc-q16_mc:.3f}, lnZ = {lnZ_mc:.4f} (PASS)")

    # ------------------------------------------------------------------
    # CHECK 7: Internal Consistency, Analytical GLS & Leave-One-Out
    # ------------------------------------------------------------------
    print("\n[7] Internal Consistency, Analytical GLS Weights & Leave-One-Out Jackknife:")
    def single_post(d, with_sys=True):
        if with_sys:
            return run_hierarchical_quad([d], om_prior=("gaussian", 0.335, 0.016), sigma_clu_shared=0.0)
        d0 = dict(d)
        d0["sigma_ind"] = 0.0
        return run_hierarchical_quad([d0], om_prior=("fixed", 0.30, 0.0), sigma_clu_shared=0.0)

    _, _, lnZ_raw_j = run_hierarchical_quad(
        [dict(d, sigma_ind=0.0) for d in defs_fid], om_prior=("fixed", 0.30, 0.0), sigma_clu_shared=0.0
    )
    lnZ_raw_ind = sum(single_post(d, False)[2] for d in defs_fid)
    lnZ_sys_ind = sum(single_post(d, True)[2] for d in defs_fid)
    print(f"  Internal Bayes factor (raw)     : lnB_int = {lnZ_raw_j - lnZ_raw_ind:+.3f} (B = {math.exp(lnZ_raw_j - lnZ_raw_ind):.1f})")
    print(f"  Internal Bayes factor (fiducial): lnB_int = {lnZ_dov - lnZ_sys_ind:+.3f} (B = {math.exp(lnZ_dov - lnZ_sys_ind):.1f})")

    u_m_raw, u_v_raw, u_m_sys, u_v_sys = [], [], [], []
    for d in defs_fid:
        hg, p0, _ = single_post(d, False)
        m0 = float(np.trapezoid(np.log(hg) * p0, hg))
        v0 = float(np.trapezoid((np.log(hg) - m0) ** 2 * p0, hg))
        u_m_raw.append(m0)
        u_v_raw.append(v0)
        hg, p1, _ = single_post(d, True)
        m1 = float(np.trapezoid(np.log(hg) * p1, hg))
        v1 = float(np.trapezoid((np.log(hg) - m1) ** 2 * p1, hg))
        u_m_sys.append(m1)
        u_v_sys.append(v1)
    for lbl, ms, vs in [("Raw (no unmodeled sys)", u_m_raw, u_v_raw), ("With indep sys", u_m_sys, u_v_sys)]:
        ms, vs = np.array(ms), np.array(vs)
        w = 1.0 / vs
        mu = float(np.sum(w * ms) / np.sum(w))
        c2 = float(np.sum(w * (ms - mu) ** 2))
        pte = float(1.0 - chi2_dist.cdf(c2, df=3))
        print(f"  Log-H0 chi2 ({lbl:22s}): chi2 = {c2:.3f} (3 dof, PTE = {pte:.3f})")

    # Pairwise Refsdal vs H0pe
    cmp_rh_raw = compare_two_posteriors(H0g_dov, single_post(defs_fid[0], False)[1], single_post(defs_fid[1], False)[1])
    cmp_rh_sys = compare_two_posteriors(H0g_dov, single_post(defs_fid[0], True)[1], single_post(defs_fid[1], True)[1])
    print(f"  Pairwise Refsdal vs H0pe: raw = {cmp_rh_raw['tension_sigma']:.2f}s (P={cmp_rh_raw['P_ext_gt_sn']:.3f}), with indep sys = {cmp_rh_sys['tension_sigma']:.2f}s (P={cmp_rh_sys['P_ext_gt_sn']:.3f})")

    # Analytical GLS weights vs sigma_clu_shared + Sherman-Morrison closed-form verification
    u_m_s = np.array(u_m_sys)
    u_v_s = np.array(u_v_sys)
    e_clu = np.array([1.0, 1.0, 1.0, 0.0])
    ones = np.ones(4)
    P_clu_ind = float(np.sum(1.0 / u_v_s[:3]))
    P_win = float(1.0 / u_v_s[3])
    for ssh in [0.0, 0.035, 0.05, 0.07]:
        C = np.diag(u_v_s) + (ssh**2) * np.outer(e_clu, e_clu)
        Ci = np.linalg.inv(C)
        wg = (Ci @ ones) / (ones @ Ci @ ones)
        u_g = float(wg @ u_m_s)
        s_g = 1.0 / math.sqrt(float(ones @ Ci @ ones))
        # Closed-form Sherman-Morrison formula
        P_clu_eff = 1.0 / (ssh**2 + 1.0 / P_clu_ind)
        s_g_closed = 1.0 / math.sqrt(P_clu_eff + P_win)
        w_win_closed = P_win / (P_clu_eff + P_win)
        assert abs(s_g - s_g_closed) < 1e-14, f"GLS closed-form mismatch: {s_g} vs {s_g_closed}"
        assert abs(wg[3] - w_win_closed) < 1e-14, f"GLS Winny weight mismatch: {wg[3]} vs {w_win_closed}"
        Hg_v = math.exp(u_g)
        print(
            f"  GLS (sig_sh={ssh*100:4.1f}%): H0={Hg_v:5.2f} +{Hg_v*(math.exp(s_g)-1):4.2f} -{Hg_v*(1-math.exp(-s_g)):4.2f} "
            f"(rel={s_g*100:4.2f}%) | weights [Ref,H0pe,Enc,Win]={np.round(wg, 3)} (SM-verified)"
        )

    # Leave-One-Out
    for i in range(4):
        sub = [defs_fid[j] for j in range(4) if j != i]
        hg, pp, _ = run_hierarchical_quad(sub, om_prior=("gaussian", 0.335, 0.016), sigma_clu_shared=0.035)
        q50, sp, sm, _, _, rel = summarize_pdf(hg, pp)
        print(f"  LOO drop {defs_fid[i]['name']:30s}: H0 = {q50:5.2f} +{sp:4.2f} -{sm:4.2f} (shift {q50-q50_f:+5.2f}, rel={rel:4.2f}%)")

    # ------------------------------------------------------------------
    # CHECK 8: Hyperprior Marginalization over Unknown sigma_clu_shared
    # ------------------------------------------------------------------
    print("\n[8] Hyperprior Marginalization over Unknown Shared Cluster Bias Scale:")
    for hname, sgrid, mode_w in [
        ("Uniform sigma_sh in [0, 7%]", np.linspace(0.0, 0.07, 29), "unif"),
        ("HalfNormal(scale=4%) [mean 3.2%]", np.linspace(0.0, 0.14, 57), "hn4"),
        ("HalfNormal(scale=5%) [mean 4.0%]", np.linspace(0.0, 0.16, 65), "hn5"),
    ]:
        if mode_w == "unif":
            w_prior = np.ones_like(sgrid)
        else:
            sc = 0.04 if mode_w == "hn4" else 0.05
            w_prior = np.exp(-0.5 * (sgrid / sc) ** 2)
        w_prior[0] *= 0.5
        w_prior[-1] *= 0.5
        w_prior /= np.sum(w_prior)
        lnZs, posts = [], []
        for sv in sgrid:
            hg, ps, lzs = run_hierarchical_quad(defs_fid, om_prior=("gaussian", 0.335, 0.016), sigma_clu_shared=float(sv))
            lnZs.append(lzs)
            posts.append(ps)
        lnZs = np.array(lnZs)
        pw = np.exp(lnZs - np.max(lnZs)) * w_prior
        pw /= np.sum(pw)
        pmarg = sum(pwi * psi for pwi, psi in zip(pw, posts))
        pmarg /= np.trapezoid(pmarg, H0g_dov)
        q50, sp, sm, _, _, rel = summarize_pdf(H0g_dov, pmarg)
        print(f"  {hname:34s}: H0 = {q50:5.2f} +{sp:4.2f} -{sm:4.2f} (rel={rel:4.2f}%, E[sig_sh|D]={float(np.sum(pw*sgrid))*100:.2f}%)")

    # ------------------------------------------------------------------
    # CHECK 9: Complete Discrete Modeling-Branch Sensitivity Matrix (DES-Dovekie)
    # ------------------------------------------------------------------
    print("\n[9] Discrete Published-Reduction & Systematic Branch Sensitivity (DES-Dovekie):")
    p_tdc_dov = shifted_lognorm_pdf(H0g_dov, 71.1, 2.4, 2.3)
    branches = [
        ("Fiducial (Liu+25, Pascale+25, Bazz+26, Winny iso)", build_deflectors(), 0.035, 0.0),
        ("Shared cluster sys sigma_sh = 0.0% (indep only)", build_deflectors(), 0.0, 0.0),
        ("Shared cluster sys sigma_sh = 2.0%", build_deflectors(), 0.020, 0.0),
        ("Shared cluster sys sigma_sh = 5.0%", build_deflectors(), 0.050, 0.0),
        ("Shared cluster sys sigma_sh = 7.0%", build_deflectors(), 0.070, 0.0),
        ("Alt Refsdal: Kelly+23 8-model blind", build_deflectors(ref="kelly8"), 0.035, 0.0),
        ("Alt Refsdal: Kelly+23 2-model preferred", build_deflectors(ref="kelly2"), 0.035, 0.0),
        ("Alt Refsdal: Grillo+24 (explicit k0,gamma)", build_deflectors(ref="grillo24", sig_ind_clu=(0.055, math.hypot(0.05,0.03), math.hypot(0.05,0.05))), 0.035, 0.0),
        ("Alt Refsdal: Schuldt+26 (+5% halo +5% LOS)", build_deflectors(ref="schuldt26", sig_ind_clu=(math.hypot(0.05,0.05), math.hypot(0.05,0.03), math.hypot(0.05,0.05))), 0.035, 0.0),
        ("Alt H0pe: Pascale+25 v1 (75.4 +8.1 -5.5)", build_deflectors(h0pe="pasc_v1"), 0.035, 0.0),
        ("Alt H0pe: Pascale+25 TD-only (no SN Ia mag)", build_deflectors(h0pe="pasc_td"), 0.035, 0.0),
        ("Alt H0pe: Grayling+25 BayeSN-TD phot+spec", build_deflectors(h0pe="gray_ps"), 0.035, 0.0),
        ("Alt H0pe: Grayling+25 BayeSN-TD phot-only", build_deflectors(h0pe="gray_ph"), 0.035, 0.0),
        ("Alt M0138: Suyu+26 7-model blind Encore-only", build_deflectors(enc="suyu26", sig_ind_clu=(math.hypot(0.05,0.03), math.hypot(0.05,0.03), math.hypot(0.05,0.03))), 0.035, 0.0),
        ("Alt M0138: Bazz+26 + Meena+26 ShaDes (17.5%)", build_deflectors(sig_ind_clu=(math.hypot(0.05,0.03), math.hypot(0.05,0.03), math.hypot(0.05,0.05,0.175))), 0.035, 0.0),
        ("Alt Winny: Mortsell+26 free-slope eta (70.8)", build_deflectors(win="mortsell_free"), 0.035, 0.0),
        ("Alt Winny: overdense cluster <k_ext>=+0.05", build_deflectors(mean_win=math.log(0.95)), 0.035, 0.0),
        ("Cluster-only 3 deflectors (excluding Winny)", build_deflectors(win=None), 0.035, 0.0),
        ("Shared cluster LOS sel bias <k_clu>=+0.03", build_deflectors(), 0.035, math.log(0.97)),
    ]
    for lbl, bdefs, ssh, msh in branches:
        hg, pp, _ = run_hierarchical_quad(bdefs, om_prior=("gaussian", 0.335, 0.016), sigma_clu_shared=ssh, mean_clu_shared=msh)
        q50, sp, sm, _, _, rel = summarize_pdf(hg, pp)
        c = compare_two_posteriors(hg, pp, p_tdc_dov)
        print(
            f"  {lbl:49s} | {q50:5.2f} +{sp:4.2f} -{sm:4.2f} ({rel:4.2f}%) | "
            f"vs TDC26: {c['tension_sigma']:4.2f}s (lnB={c['lnB100']:+4.2f}, sigSN/Q={c['prec_ratio']:4.2f}x)"
        )

    # ------------------------------------------------------------------
    # CHECK 10: Exact Consistency & Precision Parity vs External Probes
    # ------------------------------------------------------------------
    print("\n[10] Consistency & Joint Time-Delay Cosmography vs TDCOSMO-2026 & External Probes:")
    probe_specs = [
        ("TDCOSMO-2026 baseline (DES-Dovekie)", p_sn_dov, (71.1, 2.4, 2.3)),
        ("TDCOSMO-2026+SLACS+SL2S (DES-Dovekie)", p_sn_dov, (71.3, 2.2, 2.1)),
        ("TDCOSMO-2026 (DESI-DR2 BAO)", p_sn_bao, (71.7, 2.5, 2.3)),
        ("TDCOSMO-2026+SLACS+SL2S (DESI BAO)", p_sn_bao, (72.2, 2.2, 2.2)),
        ("TDCOSMO-2026 ULambdaCDM1 (Unif om)", p_sn_uni, (70.6, 3.9, 3.1)),
        ("TDCOSMO-2026 ULambdaCDM1 (w/ clu om-cpl)", p_sn_unic, (70.6, 3.9, 3.1)),
        ("TDCOSMO-2026+SLACS+SL2S ULambdaCDM4", p_sn_uni, (72.1, 4.1, 3.4)),
        ("TDCOSMO-1 Power-Law (lambda_int=1)", p_sn_uni, (74.2, 1.6, 1.6)),
        ("Planck 2018 CMB", p_sn_dov, (67.4, 0.5, 0.5)),
        ("SH0ES (Riess+22)", p_sn_dov, (73.04, 1.04, 1.04)),
        ("H0DN 2026 (Distance Network)", p_sn_dov, (73.50, 0.81, 0.81)),
    ]
    for lbl, psn, (em, esp, esm) in probe_specs:
        pe = shifted_lognorm_pdf(H0g_dov, em, esp, esm)
        c = compare_two_posteriors(H0g_dov, psn, pe)
        qj, spj, smj, relj = c["joint"]
        print(
            f"  vs {lbl:40s} | dH0={c['dH0']:+5.2f}+-{c['dH0_sd']:4.2f} | "
            f"{c['tension_sigma']:4.2f}s (P>={c['P_ext_gt_sn']:.3f}) | lnB100={c['lnB100']:+4.2f} (B100={c['B100']:4.2f}, B40={c['B40']:4.2f}) | "
            f"sigSN/E={c['prec_ratio']:4.2f}x | Joint={qj:5.2f}+{spj:4.2f}-{smj:4.2f} ({relj:4.2f}%)"
        )

    # Check Joint QSO+SN (DES-Dovekie) tension with Planck & H0DN, plus SLACS-free 3-cluster vs LCDM4a/4b
    c_qsn = compare_two_posteriors(H0g_dov, p_sn_dov, shifted_lognorm_pdf(H0g_dov, 71.1, 2.4, 2.3))
    c_qsn_pl = compare_two_posteriors(H0g_dov, c_qsn["p_joint"], shifted_lognorm_pdf(H0g_dov, 67.4, 0.5, 0.5))
    c_qsn_hd = compare_two_posteriors(H0g_dov, c_qsn["p_joint"], shifted_lognorm_pdf(H0g_dov, 73.50, 0.81, 0.81))
    print(f"  Joint TDC (TDC26 baseline + 4 SN defl, DES-Dovekie) vs Planck18: {c_qsn_pl['tension_sigma']:.2f}s | vs H0DN26: {c_qsn_hd['tension_sigma']:.2f}s")

    _, p_sn_clu3_dov, _ = run_hierarchical_quad(build_deflectors(win=None), om_prior=("gaussian", 0.335, 0.016), sigma_clu_shared=0.035)
    _, p_sn_clu3_bao, _ = run_hierarchical_quad(build_deflectors(win=None), om_prior=("gaussian", 0.298, 0.009), sigma_clu_shared=0.035)
    c_c3_4a = compare_two_posteriors(H0g_dov, p_sn_clu3_dov, shifted_lognorm_pdf(H0g_dov, 71.3, 2.2, 2.1))
    c_c3_4b = compare_two_posteriors(H0g_bao, p_sn_clu3_bao, shifted_lognorm_pdf(H0g_bao, 72.2, 2.2, 2.2))
    print(
        f"  Strictly SLACS-free 3-cluster SN vs TDC26+SLACS+SL2S: "
        f"DES-Dovekie {c_c3_4a['tension_sigma']:.2f}s (lnB100={c_c3_4a['lnB100']:+.2f}, Joint={c_c3_4a['joint'][0]:.2f}+{c_c3_4a['joint'][1]:.2f}-{c_c3_4a['joint'][2]:.2f}); "
        f"DESI-BAO {c_c3_4b['tension_sigma']:.2f}s (lnB100={c_c3_4b['lnB100']:+.2f}, Joint={c_c3_4b['joint'][0]:.2f}+{c_c3_4b['joint'][1]:.2f}-{c_c3_4b['joint'][2]:.2f})"
    )

    # Check shared-Omega_m covariance magnitude between SN and QSO under DES-Dovekie
    q50_dov, _, _, _, sd_dov, _ = summarize_pdf(H0g_dov, p_sn_dov)
    mean_slope_sn = float(np.mean([
        (math.log(d_dt_dimless(d["zd"], d["zs"], 0.3001)) - math.log(d_dt_dimless(d["zd"], d["zs"], 0.2999))) / 0.0002
        for d in defs_fid
    ]))
    sd_H0_sn_om_dov = abs(mean_slope_sn) * q50_dov * 0.016
    sd_H0_sn_om_uni = abs(mean_slope_sn) * q50_dov * (0.45 / math.sqrt(12.0))
    print(
        f"  Shared-Omega_m H0 coupling check: mean d(ln d_dt)/d(om)={mean_slope_sn:+.4f} -> "
        f"SD_om(H0_SN)={sd_H0_sn_om_dov:.3f} km/s/Mpc (DES-Dovekie, {(sd_H0_sn_om_dov/sd_dov)**2*100:.4f}% of SN var); "
        f"{sd_H0_sn_om_uni:.3f} km/s/Mpc (U_LCDM D_dt only)"
    )

    # ------------------------------------------------------------------
    # CHECK 11: Precision-Parity Milestone Forecast & Irreducible Floor
    # ------------------------------------------------------------------
    print("\n[11] Precision-Parity Analysis & Analytical Irreducible Systematic Floor:")
    # Fractional TD uncertainties computed directly from published observed delays:
    # Refsdal (Kelly+23): 376.0 +5.6 -5.5 d; H0pe (Pascale+25 Table 1 phot+spec): -116.60 +10.83 -9.29 & -48.30 +3.58 -3.97 d + spec;
    # Encore (Pierel+26): -39.8 +3.9 -3.3 d; Winny (Mortsell+26 Table 3): -65.7 +- 3.5 d.
    f_ref = 0.5 * (5.6 + 5.5) / 376.0
    f_h0pe = 1.0 / math.sqrt(
        (116.60 / (0.5 * (10.83 + 9.29))) ** 2
        + (48.30 / (0.5 * (3.58 + 3.97))) ** 2
        + (122.0 / (0.5 * (43.7 + 43.8))) ** 2
        + (49.3 / (0.5 * (12.2 + 14.7))) ** 2
    )
    f_enc = 0.5 * (3.9 + 3.3) / 39.8
    f_win = 3.5 / 65.7
    td_errs = np.array([f_ref, f_h0pe, f_enc, f_win])
    td_floor_4 = 100.0 / math.sqrt(float(np.sum(1.0 / td_errs**2)))
    td_floor_3 = 100.0 / math.sqrt(float(np.sum(1.0 / td_errs[1:] ** 2)))
    print(f"  Per-deflector fractional TD errors: Ref={f_ref*100:.2f}%, H0pe={f_h0pe*100:.2f}%, Enc={f_enc*100:.2f}%, Win={f_win*100:.2f}%")
    print(f"  Pure SN time-delay statistical floor: 4 deflectors = {td_floor_4:.2f}%, 3 non-Refsdal = {td_floor_3:.2f}%")

    # Post-Requiem-2d + H0pe Cycle-3 + Refsdal SB forecast
    s_clu_fut_pub = np.array([0.030, 0.075, 0.030])
    s_clu_uncal_i = np.hypot(s_clu_fut_pub, np.array([0.058, 0.058, 0.060]))
    s_win_uncal = math.hypot(0.104, math.hypot(0.114, 0.05))
    for ssh in [0.0, 0.02, 0.035, 0.05]:
        v_clu = ssh**2 + 1.0 / float(np.sum(1.0 / s_clu_uncal_i**2))
        v_all = 1.0 / (1.0 / v_clu + 1.0 / s_win_uncal**2)
        print(f"  Post-Requiem-2d (uncal LOS/MSD, sig_sh={ssh*100:.1f}%): clu-only={math.sqrt(v_clu)*100:.2f}%, all-4={math.sqrt(v_all)*100:.2f}%")

    s_clu_cal_i = np.hypot(s_clu_fut_pub, np.array([0.035, 0.035, 0.040]))
    s_win_cal = math.hypot(0.065, 0.035)
    for ssh in [0.01, 0.02]:
        v_clu = ssh**2 + 1.0 / float(np.sum(1.0 / s_clu_cal_i**2))
        v_all = 1.0 / (1.0 / v_clu + 1.0 / s_win_cal**2)
        print(f"  Post-Requiem-2d (calibrated LOS/kin, sig_sh={ssh*100:.1f}%): clu-only={math.sqrt(v_clu)*100:.2f}%, all-4={math.sqrt(v_all)*100:.2f}%")

    # Required N_clu for 3.3% precision
    for s_per in [0.06, 0.08]:
        req_list = []
        for ssh in [0.0, 0.015, 0.020, 0.025, 0.030, 0.033]:
            if ssh >= 0.033:
                req_list.append(f"{ssh*100:.1f}%:inf")
            else:
                n_req = math.ceil(s_per**2 / (0.033**2 - ssh**2))
                req_list.append(f"{ssh*100:.1f}%:{n_req}")
        print(f"  Required N_clu for 3.3% (per-cluster={s_per*100:.0f}%): " + ", ".join(req_list))

    # ------------------------------------------------------------------
    # CHECK 12: 2D (sigma_clu_ind, sigma_clu_shared) Sensitivity Grid (DES-Dovekie)
    # ------------------------------------------------------------------
    print("\n[12] 2D Sensitivity Grid over Cluster Indep vs Shared Systematics (DES-Dovekie):")
    for s_ind in [0.00, 0.03, 0.058, 0.08]:
        row_parts = []
        for s_sh in [0.00, 0.02, 0.035, 0.05, 0.07]:
            sw = 0.0 if (s_ind == 0.0 and s_sh == 0.0) else math.hypot(0.114, 0.05)
            dg = build_deflectors(sig_ind_clu=(s_ind, s_ind, s_ind), sig_ind_win=sw)
            hg, pp, _ = run_hierarchical_quad(dg, om_prior=("gaussian", 0.335, 0.016), sigma_clu_shared=s_sh)
            q50, sp, sm, _, _, rel = summarize_pdf(hg, pp)
            c = compare_two_posteriors(hg, pp, p_tdc_dov)
            rho = (s_sh**2 / (s_sh**2 + s_ind**2)) if (s_sh + s_ind) > 0 else 0.0
            row_parts.append(
                f"sh={s_sh*100:.1f}%(rho={rho:.2f}): {q50:5.2f}+{sp:4.2f}-{sm:4.2f} [{rel:4.2f}%, {c['tension_sigma']:.2f}s, {c['prec_ratio']:.2f}x]"
            )
        print(f"  sig_ind={s_ind*100:4.1f}% | " + " ; ".join(row_parts))

    print(f"\nALL VERIFICATION CHECKS PASSED in {time.time() - t0:.2f} s.")


if __name__ == "__main__":
    main()
