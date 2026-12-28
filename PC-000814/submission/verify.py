#!/usr/bin/env python3
"""
Verification script for PC-000814 (PC-814):
Equilibrium Climate Sensitivity (ECS) to a Doubling of Atmospheric CO2.

Reproduces EVERY quantitative result, mathematical theorem check, published
benchmark, sensitivity test, and assertion reported in SOLUTION.md using ONLY
Python stdlib, numpy, and scipy (no network access).
"""

import time
import numpy as np
from scipy import stats

t0 = time.perf_counter()

Z90 = stats.norm.ppf(0.95)   # 1.6448536269514722
Z66 = stats.norm.ppf(0.83)   # 0.9541652531461943

# =============================================================================
# SHARED QUADRATURE GRIDS & EXACT BELLOUIN (2020) / S20 HISTORICAL FORCING
# =============================================================================
def build_s20_hist_F_nonco2(n=120000, seed=42):
    """Exact Bellouin et al. (2020) Ringberg aerosol ERF (as coded in WCRP S20
    and Marvel & Webb 2025 LambdaBayes) combined with S20 Table 4 non-CO2 terms."""
    r = np.random.default_rng(seed)

    def u_draw(a, b):
        lo, hi = min(a, b), max(a, b)
        diff = 16.0 * (hi - lo) / (84.0 - 16.0)
        return r.uniform(lo - diff, hi + diff, n)

    dtau = u_draw(0.02, 0.04)
    tau = u_draw(0.13, 0.17)
    S_tau = u_draw(-20.0, -27.0)
    RFari_cloudy = u_draw(-0.1, 0.1)
    dR_dRatm = u_draw(-0.1, -0.3)
    dRatm_dtau = u_draw(17.0, 35.0)
    c_tau = u_draw(0.59, 0.71)
    c_N = u_draw(0.19, 0.29)
    c_L = u_draw(0.21, 0.29)
    c_C = u_draw(0.59, 1.07)
    beta_N_tau = u_draw(0.3, 0.8)
    beta_L_N = u_draw(-0.36, -0.011)
    beta_C_N = u_draw(0.0, 0.1)
    S_N = u_draw(-26.0, -27.0)
    S_L = u_draw(-54.0, -56.0)
    S_C = u_draw(-91.0, -153.0)

    rfari = dtau * S_tau * (1.0 - c_tau) + RFari_cloudy
    rfari_adj = dtau * dR_dRatm * dRatm_dtau
    dlntau = dtau / tau
    ERFaer_raw = (
        rfari
        + rfari_adj
        + dlntau * beta_N_tau * (S_N * c_N + beta_L_N * S_L * c_L + beta_C_N * S_C * c_C)
    )
    aer_raw_q = np.percentile(ERFaer_raw, [5, 50, 95])
    # S20 Section 4.1.1.3: raw Bellouin 5-95% = [-3.15, -0.37] W m^-2
    assert abs(aer_raw_q[0] - (-3.15)) < 0.03, f"Raw Bellouin 5% mismatch: {aer_raw_q[0]}"
    assert abs(aer_raw_q[2] - (-0.37)) < 0.02, f"Raw Bellouin 95% mismatch: {aer_raw_q[2]}"

    # Scale Bellouin (1850 to 2005-2015) to S20 baseline period (1861-1880 to 2006-2018)
    aer_s20 = ERFaer_raw * 0.925
    # S20 Table 4 non-CO2 non-aerosol sum (1861-1880 to 2006-2018):
    # 0.969 + 0.348 - 0.050 - 0.106 + 0.064 + 0.020 + 0.048 + 0.017 - 0.113 = +1.197 W m^-2
    other = r.normal(1.197, 0.20, n)
    f_nonco2 = aer_s20 + other

    # Verify total historical dF against S20 Table 5: median 1.83, 5-95% [-0.03, 2.71]
    f2x = r.normal(4.0, 0.30, n)
    ftot = 1.731 * (f2x / 4.0) + f_nonco2
    ftot_q = np.percentile(ftot, [5, 50, 95])
    assert abs(ftot_q[0] - (-0.03)) < 0.04
    assert abs(ftot_q[1] - 1.83) < 0.03
    assert abs(ftot_q[2] - 2.71) < 0.03

    counts, edges = np.histogram(f_nonco2, bins=300, range=(-7.5, 2.5), density=True)
    pts = 0.5 * (edges[:-1] + edges[1:])
    wts = counts * np.diff(edges)
    wts /= wts.sum()
    return pts, wts, aer_raw_q, ftot_q


FN_PTS, FN_WTS, AER_RAW_Q, FTOT_Q = build_s20_hist_F_nonco2()

def trapz_weights(x):
    """Exact composite trapezoidal integration weights (sums identically to x[-1] - x[0])."""
    w = np.zeros_like(x)
    dx = np.diff(x)
    w[0] = 0.5 * dx[0]
    w[-1] = 0.5 * dx[-1]
    w[1:-1] = 0.5 * (dx[:-1] + dx[1:])
    return w


# Dense deterministic 3D quadrature grid over (lambda, F2x, zeta)
LAM_GRID = np.concatenate([
    np.linspace(-5.0, -2.0, 151)[:-1],
    np.linspace(-2.0, -0.5, 301)[:-1],
    np.linspace(-0.5, -0.08, 211),
])
DLAM_W = trapz_weights(LAM_GRID)
assert abs(float(np.sum(DLAM_W)) - (LAM_GRID[-1] - LAM_GRID[0])) < 1e-12

_xf, _wf = np.polynomial.hermite.hermgauss(9)
F2X_PTS = 4.0 + np.sqrt(2.0) * 0.30 * _xf
W_F = _wf / np.sqrt(np.pi)

F2X_AR6_PTS = 3.93 + np.sqrt(2.0) * (0.47 / Z90) * _xf  # AR6 Table 7.4: 3.93 ± 0.47 (5-95%)

_xz, _wz = np.polynomial.hermite.hermgauss(13)
ZETA_PTS = 0.06 + np.sqrt(2.0) * 0.20 * _xz
W_Z = _wz / np.sqrt(np.pi)

# 85-point midpoint quantile quadrature resolves the fat Student-t5 negative-zeta tail to < 0.01 K
_u_zt = (np.arange(1, 86) - 0.5) / 85.0
ZETA_T5_PTS = 0.06 + 0.20 * stats.t.ppf(_u_zt, df=5)
W_ZT5 = np.full(len(_u_zt), 1.0 / len(_u_zt))

LE_GRID = np.concatenate([
    np.linspace(-10.0, -2.5, 151)[:-1],
    np.linspace(-2.5, -0.4, 421)[:-1],
    np.linspace(-0.4, -0.03, 186),
])

PRIOR_3D = DLAM_W[:, None, None] * W_F[None, :, None] * W_Z[None, None, :]
PRIOR_3D_T5 = DLAM_W[:, None, None] * W_F[None, :, None] * W_ZT5[None, None, :]
JAC_US = F2X_PTS[None, :, None] / (LAM_GRID[:, None, None] ** 2)
JAC_US_AR6 = F2X_AR6_PTS[None, :, None] / (LAM_GRID[:, None, None] ** 2)

# S20 Table 1 non-cloud feedbacks: -3.20 + 1.15 + 0.30 + 0.00 + 0.00 = -1.75 W m^-2 K^-1
MU_NC_S20 = -1.75
SIG_NC_S20 = np.sqrt(0.10**2 + 0.15**2 + 0.15**2 + 0.10**2 + 0.15**2)  # 0.29580399
# AR6 Table 7.10 non-cloud: -3.22 + 1.30 + 0.35 - 0.01 = -1.58; sig_nc matches net 0.40 & cloud 0.316
MU_NC_AR6 = -1.58
SIG_NC_AR6 = np.sqrt(0.40**2 - (0.52 / Z90) ** 2)  # 0.24505


# =============================================================================
# DETERMINISTIC SINGULARITY-FREE LIKELIHOOD EVALUATORS
# =============================================================================
def L_hist_2d(lam_arr, f2x_arr, mu_dl=0.50, sig_dl=0.50 / Z90, df_t=None, muT=1.03):
    """Singularity-free exact S20 Eq. (21) historical likelihood P(dT_obs | lam, F2x)."""
    sigT = 0.14 / Z90
    muN, sigN = 0.60, 0.30 / Z90
    c_co2 = 1.731 / 4.0
    if sig_dl == 0.0:
        dl_pts, dl_w = np.array([mu_dl]), np.array([1.0])
    elif df_t is None:
        xg, wg = np.polynomial.hermite.hermgauss(27)
        dl_pts = mu_dl + np.sqrt(2.0) * sig_dl * xg
        dl_w = wg / np.sqrt(np.pi)
    else:
        u = (np.arange(1, 46) - 0.5) / 45.0
        dl_pts = mu_dl + sig_dl * stats.t.ppf(u, df=df_t)
        dl_w = np.full(len(u), 1.0 / len(u))

    out = np.zeros((len(lam_arr), len(f2x_arr)))
    for j, f2 in enumerate(f2x_arr):
        fmN = c_co2 * f2 + FN_PTS - muN
        for i, lam in enumerate(lam_arr):
            den = lam - dl_pts
            var_sc = sigN**2 + (den**2) * (sigT**2)
            num = muT * den[None, :] + fmN[:, None]
            lik = (np.abs(den[None, :]) / np.sqrt(2.0 * np.pi * var_sc[None, :])) * np.exp(
                -0.5 * (num**2) / var_sc[None, :]
            )
            out[i, j] = np.sum(FN_WTS[:, None] * lik * dl_w[None, :])
    return out


def L_lgm_s20_2d(le_arr, f2x_arr, muT=-5.0, sigT=1.0, mu_a=0.1, sig_a=0.1, df_t=None):
    """Exact S20 Eq. (22) LGM likelihood with quadratic state dependence."""
    if df_t is None:
        xfp, wfp = np.polynomial.hermite.hermgauss(25)
        fp_pts = -6.15 + np.sqrt(2.0) * 2.0 * xfp
        fp_w = wfp / np.sqrt(np.pi)
        if sig_a == 0.0:
            a_pts, a_w = np.array([mu_a]), np.array([1.0])
        else:
            xa, wa = np.polynomial.hermite.hermgauss(21)
            a_pts = mu_a + np.sqrt(2.0) * sig_a * xa
            a_w = wa / np.sqrt(np.pi)
    else:
        u1 = (np.arange(1, 36) - 0.5) / 35.0
        fp_pts = -6.15 + 2.0 * stats.t.ppf(u1, df=df_t)
        fp_w = np.full(len(u1), 1.0 / len(u1))
        u2 = (np.arange(1, 30) - 0.5) / 29.0
        a_pts = mu_a + sig_a * stats.t.ppf(u2, df=df_t)
        a_w = np.full(len(u2), 1.0 / len(u2))

    w2d = fp_w[:, None] * a_w[None, :]
    out = np.zeros((len(le_arr), len(f2x_arr)))
    for j, f2 in enumerate(f2x_arr):
        dF = -0.57 * f2 + fp_pts
        for i, le in enumerate(le_arr):
            disc = le**2 - 2.0 * a_pts[None, :] * dF[:, None]
            valid = disc > 0.0
            dTp = np.zeros_like(disc)
            dTp[valid] = (
                2.0 * np.broadcast_to(dF[:, None], disc.shape)[valid] / (-le + np.sqrt(disc[valid]))
            )
            lik = np.zeros_like(disc)
            lik[valid] = np.exp(-0.5 * ((muT - dTp[valid]) / sigT) ** 2) / (np.sqrt(2.0 * np.pi) * sigT)
            out[i, j] = np.sum(w2d * lik)
    return out


def L_lgm_cooper_2d(le_arr, f2x_arr, muT=-6.0, sigT=1.0, mu_dl=-0.37, sig_dl=0.23, df_t=None):
    """Singularity-free exact Cooper et al. (2024) Eq. (6) LGM pattern-effect likelihood."""
    if df_t is None:
        xd, wd = np.polynomial.hermite.hermgauss(31)
        dl_pts = mu_dl + np.sqrt(2.0) * sig_dl * xd
        dl_w = wd / np.sqrt(np.pi)
        out = np.zeros((len(le_arr), len(f2x_arr)))
        for j, f2 in enumerate(f2x_arr):
            muF = -0.57 * f2 - 6.15
            for i, le in enumerate(le_arr):
                den = le - dl_pts
                var_sc = 2.0**2 + (den**2) * (sigT**2)
                num = muT * den + muF
                lik = (np.abs(den) / np.sqrt(2.0 * np.pi * var_sc)) * np.exp(-0.5 * (num**2) / var_sc)
                out[i, j] = np.sum(dl_w * lik)
        return out
    else:
        u1 = (np.arange(1, 36) - 0.5) / 35.0
        fp_pts = -6.15 + 2.0 * stats.t.ppf(u1, df=df_t)
        fp_w = np.full(len(u1), 1.0 / len(u1))
        u2 = (np.arange(1, 32) - 0.5) / 31.0
        dl_pts = mu_dl + sig_dl * stats.t.ppf(u2, df=df_t)
        dl_w = np.full(len(u2), 1.0 / len(u2))
        w2d = fp_w[:, None] * dl_w[None, :]
        out = np.zeros((len(le_arr), len(f2x_arr)))
        for j, f2 in enumerate(f2x_arr):
            dF = -0.57 * f2 + fp_pts
            for i, le in enumerate(le_arr):
                den = le - dl_pts
                d_s = np.where(np.abs(den) < 1e-8, 1e-8, den)
                dTp = -dF[:, None] / d_s[None, :]
                lik = np.exp(-0.5 * ((muT - dTp) / sigT) ** 2) / (np.sqrt(2.0 * np.pi) * sigT)
                out[i, j] = np.sum(w2d * lik)
        return out


def L_mpwp_2d(le_arr, f2x_arr, df_t=None, muT=3.0):
    """Exact S20 Eq. (23) mPWP warm-period likelihood."""
    if df_t is None:
        xc, wc = np.polynomial.hermite.hermgauss(13)
        co2_pts = np.clip(375.0 + np.sqrt(2.0) * 25.0 * xc, 200.0, None)
        w_c = wc / np.sqrt(np.pi)
        xm, wm = np.polynomial.hermite.hermgauss(9)
        ch4_pts = 0.4 + np.sqrt(2.0) * 0.1 * xm
        w_m = wm / np.sqrt(np.pi)
        xe, we = np.polynomial.hermite.hermgauss(13)
        ess_pts = 0.5 + np.sqrt(2.0) * 0.25 * xe
        w_e = we / np.sqrt(np.pi)
    else:
        u1 = (np.arange(1, 16) - 0.5) / 15.0
        co2_pts = np.clip(375.0 + 25.0 * stats.t.ppf(u1, df=df_t), 200.0, None)
        w_c = np.full(len(u1), 1.0 / len(u1))
        xm, wm = np.polynomial.hermite.hermgauss(9)
        ch4_pts = 0.4 + np.sqrt(2.0) * 0.1 * xm
        w_m = wm / np.sqrt(np.pi)
        u3 = (np.arange(1, 16) - 0.5) / 15.0
        ess_pts = 0.5 + 0.25 * stats.t.ppf(u3, df=df_t)
        w_e = np.full(len(u3), 1.0 / len(u3))

    mult = (
        (np.log(co2_pts[:, None, None] / 284.0) / np.log(2.0))
        * (1.0 + ch4_pts[None, :, None])
        * (1.0 + ess_pts[None, None, :])
    ).ravel()
    w3 = (w_c[:, None, None] * w_m[None, :, None] * w_e[None, None, :]).ravel()
    sigT = 1.0
    out = np.zeros((len(le_arr), len(f2x_arr)))
    for j, f2 in enumerate(f2x_arr):
        dF = f2 * mult
        for i, le in enumerate(le_arr):
            dTp = -dF / le
            lik = np.exp(-0.5 * ((muT - dTp) / sigT) ** 2) / (np.sqrt(2.0 * np.pi) * sigT)
            out[i, j] = np.sum(w3 * lik)
    return out


def lift_paleo_3d(grid_2d, z_pts):
    out = np.zeros((len(LAM_GRID), grid_2d.shape[1], len(z_pts)))
    for k, z in enumerate(z_pts):
        if 1.0 + z <= 0.05:
            continue
        le = LAM_GRID / (1.0 + z)
        for j in range(grid_2d.shape[1]):
            out[:, j, k] = np.interp(le, LE_GRID, grid_2d[:, j], left=0.0, right=0.0)
    return out


def summarize_3d(W, f2x_pts=F2X_PTS, z_pts=ZETA_PTS, s_max=20.0):
    """Exact posterior quantiles, mean, tail exceedance probabilities, E[zeta], and marginal evidence Z."""
    Z = float(np.sum(W))
    S3 = np.broadcast_to(-f2x_pts[None, :, None] / LAM_GRID[:, None, None], W.shape)
    E3 = S3 * (1.0 + z_pts[None, None, :])
    mean_z = float(np.sum(W * z_pts[None, None, :]) / np.sum(W))
    res = {"Z": Z, "E_zeta": mean_z}
    for key, arr in [("S", S3), ("ECS", E3)]:
        v = arr.ravel()
        w = W.ravel()
        m = (v > 0.0) & (v <= s_max) & np.isfinite(w) & (w > 0.0)
        v, w = v[m], w[m]
        idx = np.argsort(v)
        v, w = v[idx], w[idx]
        cdf = np.cumsum(w)
        cdf /= cdf[-1]
        qs = np.interp([0.05, 0.17, 0.50, 0.83, 0.95], cdf, v)
        mean = float(np.sum(w * v) / np.sum(w))
        p40 = float(1.0 - np.interp(4.0, v, cdf))
        p45 = float(1.0 - np.interp(4.5, v, cdf))
        p50 = float(1.0 - np.interp(5.0, v, cdf))
        res[key] = {
            "q": qs,
            "mean": mean,
            "w66": float(qs[3] - qs[1]),
            "w90": float(qs[4] - qs[0]),
            "p40": p40,
            "p45": p45,
            "p50": p50,
        }
    return res


def fmt_row(label, r):
    s, e = r["S"], r["ECS"]
    sq, eq = s["q"], e["q"]
    return (
        f"{label:38s} | S: {sq[2]:4.2f} [{sq[1]:4.2f},{sq[3]:4.2f}] ({sq[0]:4.2f}-{sq[4]:4.2f}) "
        f"P>5={100*s['p50']:4.1f}% | ECS: {eq[2]:4.2f} [{eq[1]:4.2f},{eq[3]:4.2f}] ({eq[0]:4.2f}-{eq[4]:4.2f}) "
        f"P>4={100*e['p40']:4.1f}% P>4.5={100*e['p45']:4.1f}% P>5={100*e['p50']:4.1f}% | Ez={r['E_zeta']:+.3f}"
    )


# =============================================================================
# SECTION 1: VERBATIM REPRODUCTION OF PUBLISHED BENCHMARKS (2020-2026)
# =============================================================================
print("=" * 110)
print("SECTION 1: VERBATIM REPRODUCTION OF S20 (2020) & POST-AR6 PUBLISHED SINGLE-UPDATE BENCHMARKS")
print("=" * 110)
print(
    f"Bellouin (2020) raw Ringberg ERFaer 5/50/95 = {np.round(AER_RAW_Q, 3)} W m^-2 "
    f"(S20 Sec 4.1.1.3: [-3.15, -0.37])"
)
print(
    f"S20 historical total dF 5/50/95             = {np.round(FTOT_Q, 3)} W m^-2 "
    f"(S20 Table 5: [-0.03, 1.83, 2.71])"
)

L_hist_s20 = L_hist_2d(LAM_GRID, F2X_PTS, mu_dl=0.50, sig_dl=0.50 / Z90)
L_hist_mm23 = L_hist_2d(LAM_GRID, F2X_PTS, mu_dl=0.37, sig_dl=0.51 / Z90)
L_hist_0 = L_hist_2d(LAM_GRID, F2X_PTS, mu_dl=0.0, sig_dl=0.0)

L_lgm_s20_5 = lift_paleo_3d(L_lgm_s20_2d(LE_GRID, F2X_PTS, muT=-5.0, sigT=1.0), ZETA_PTS)
L_lgm_s20_6 = lift_paleo_3d(L_lgm_s20_2d(LE_GRID, F2X_PTS, muT=-6.0, sigT=1.0), ZETA_PTS)
L_lgm_m0_5 = lift_paleo_3d(L_lgm_s20_2d(LE_GRID, F2X_PTS, muT=-5.0, sigT=1.0, mu_a=0.0, sig_a=0.0), ZETA_PTS)
L_lgm_m0_6 = lift_paleo_3d(L_lgm_s20_2d(LE_GRID, F2X_PTS, muT=-6.0, sigT=1.0, mu_a=0.0, sig_a=0.0), ZETA_PTS)
L_lgm_coop6 = lift_paleo_3d(L_lgm_cooper_2d(LE_GRID, F2X_PTS, muT=-6.0, sigT=1.0, mu_dl=-0.37, sig_dl=0.23), ZETA_PTS)
L_lgm_coop6_2x = lift_paleo_3d(L_lgm_cooper_2d(LE_GRID, F2X_PTS, muT=-6.0, sigT=1.0, mu_dl=-0.37, sig_dl=0.46), ZETA_PTS)
L_lgm_coop5 = lift_paleo_3d(L_lgm_cooper_2d(LE_GRID, F2X_PTS, muT=-5.0, sigT=1.0, mu_dl=-0.37, sig_dl=0.23), ZETA_PTS)
L_mpwp = lift_paleo_3d(L_mpwp_2d(LE_GRID, F2X_PTS), ZETA_PTS)

# Process likelihoods
SIG_WK26_CLD = 0.32 / Z90  # 0.194546
SIG_Z26_CLD = 0.37
L_proc_s20 = stats.norm.pdf(LAM_GRID, -1.30, 0.44)[:, None, None]
L_proc_ec = stats.norm.pdf(LAM_GRID, -1.01, 0.60)[:, None, None]  # S20 Table 2 emergent constraints
L_proc_wk26 = stats.norm.pdf(LAM_GRID, MU_NC_S20 + 0.64, np.sqrt(SIG_NC_S20**2 + SIG_WK26_CLD**2))[:, None, None]
L_proc_wk26_s20sig = stats.norm.pdf(LAM_GRID, MU_NC_S20 + 0.64, np.sqrt(SIG_NC_S20**2 + 0.33**2))[:, None, None]
L_proc_cmip6 = stats.norm.pdf(LAM_GRID, MU_NC_S20 + 0.54, np.sqrt(SIG_NC_S20**2 + 0.29**2))[:, None, None]
L_proc_z26 = stats.norm.pdf(LAM_GRID, MU_NC_S20 + 0.30, np.sqrt(SIG_NC_S20**2 + SIG_Z26_CLD**2))[:, None, None]

# Fat-tail Student-t5 likelihoods (S20 Section 7.3)
L_hist_s20_t5 = L_hist_2d(LAM_GRID, F2X_PTS, mu_dl=0.50, sig_dl=0.50 / Z90, df_t=5)
L_hist_mm23_t5 = L_hist_2d(LAM_GRID, F2X_PTS, mu_dl=0.37, sig_dl=0.51 / Z90, df_t=5)
L_lgm_s20_t5 = lift_paleo_3d(L_lgm_s20_2d(LE_GRID, F2X_PTS, muT=-5.0, sigT=1.0, df_t=5), ZETA_T5_PTS)
L_lgm_s20_6_t5 = lift_paleo_3d(L_lgm_s20_2d(LE_GRID, F2X_PTS, muT=-6.0, sigT=1.0, df_t=5), ZETA_T5_PTS)
L_lgm_coop6_t5 = lift_paleo_3d(L_lgm_cooper_2d(LE_GRID, F2X_PTS, muT=-6.0, sigT=1.0, mu_dl=-0.37, sig_dl=0.23, df_t=5), ZETA_T5_PTS)
L_mpwp_t5 = lift_paleo_3d(L_mpwp_2d(LE_GRID, F2X_PTS, df_t=5), ZETA_T5_PTS)

sig_proc_wk26 = np.sqrt(SIG_NC_S20**2 + SIG_WK26_CLD**2)
sig_proc_z26 = np.sqrt(SIG_NC_S20**2 + SIG_Z26_CLD**2)
L_proc_s20_t5 = stats.t.pdf((LAM_GRID + 1.30) / 0.44, df=5)[:, None, None] / 0.44
L_proc_wk26_t5 = stats.t.pdf((LAM_GRID - (MU_NC_S20 + 0.64)) / sig_proc_wk26, df=5)[:, None, None] / sig_proc_wk26
L_proc_z26_t5 = stats.t.pdf((LAM_GRID - (MU_NC_S20 + 0.30)) / sig_proc_z26, df=5)[:, None, None] / sig_proc_z26

r_s20_ul = summarize_3d(PRIOR_3D * L_proc_s20 * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp)
r_s20_us = summarize_3d(PRIOR_3D * JAC_US * L_proc_s20 * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp)
r_s20_noproc = summarize_3d(PRIOR_3D * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp)
r_s20_nohist = summarize_3d(PRIOR_3D * L_proc_s20 * L_lgm_s20_5 * L_mpwp)
r_s20_nowarm = summarize_3d(PRIOR_3D * L_proc_s20 * L_hist_s20[:, :, None] * L_lgm_s20_5)
r_s20_nocold = summarize_3d(PRIOR_3D * L_proc_s20 * L_hist_s20[:, :, None] * L_mpwp)
r_s20_nopaleo = summarize_3d(PRIOR_3D * L_proc_s20 * L_hist_s20[:, :, None])
r_s20_ec = summarize_3d(PRIOR_3D * L_proc_s20 * L_proc_ec * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp)
r_s20_t5 = summarize_3d(PRIOR_3D_T5 * L_proc_s20_t5 * L_hist_s20_t5[:, :, None] * L_lgm_s20_t5 * L_mpwp_t5, z_pts=ZETA_T5_PTS)

r_coop_ul = summarize_3d(PRIOR_3D * L_proc_s20 * L_hist_s20[:, :, None] * L_lgm_coop6 * L_mpwp)
r_coop_us = summarize_3d(PRIOR_3D * JAC_US * L_proc_s20 * L_hist_s20[:, :, None] * L_lgm_coop6 * L_mpwp)
r_wk26_ul = summarize_3d(PRIOR_3D * L_proc_wk26 * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp)
r_wk26_s20sig = summarize_3d(PRIOR_3D * L_proc_wk26_s20sig * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp)
r_z26_cmip = summarize_3d(PRIOR_3D * L_proc_cmip6 * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp)
r_z26_ul = summarize_3d(PRIOR_3D * L_proc_z26 * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp)
r_mm23_ul = summarize_3d(PRIOR_3D * L_proc_s20 * L_hist_mm23[:, :, None] * L_lgm_s20_5 * L_mpwp)

for nm, rr in [
    ("S20 Baseline UL [2.3,2.6,3.1,3.9,4.7]", r_s20_ul),
    ("S20 US prior    [2.4,2.8,3.5,4.5,5.7]", r_s20_us),
    ("S20 UL No Proc  [2.0,2.4,3.1,4.1,5.2]", r_s20_noproc),
    ("S20 UL No Hist  [2.0,2.3,2.9,3.7,4.6]", r_s20_nohist),
    ("S20 UL No Warm  [2.2,2.5,3.1,4.0,5.1]", r_s20_nowarm),
    ("S20 UL No Cold  [2.3,2.6,3.2,4.1,5.1]", r_s20_nocold),
    ("S20 UL No Paleo [2.2,2.6,3.3,4.6,6.4]", r_s20_nopaleo),
    ("S20 UL + EC     [2.4,2.7,3.2,4.0,4.8]", r_s20_ec),
    ("S20 Fat-Tails   [2.2,2.5,3.1,4.0,4.9]", r_s20_t5),
    ("S20 + MM23 Hist (new multi-line test)", r_mm23_ul),
    ("Cooper24 UL     [2.1,2.4,2.9,3.5,4.1]", r_coop_ul),
    ("Cooper24 US     [2.3,2.6,3.1,3.9,4.7]", r_coop_us),
    ("WK26 UL Bay_net [2.46,-,3.35,-,4.98]", r_wk26_ul),
    ("WK26 RevMuS20sg [2.36,-,3.30,-,5.05]", r_wk26_s20sig),
    ("Zhou26 CMIP6    [2.3,2.6,3.2,4.0,4.7]", r_z26_cmip),
    ("Zhou26 DARDAR   [2.2,2.5,3.0,3.7,4.5]", r_z26_ul),
]:
    print(fmt_row(nm, rr))

# Benchmark verification assertions (within <= 0.15 K of every published percentile)
assert np.max(np.abs(r_s20_ul["S"]["q"] - [2.3, 2.6, 3.1, 3.9, 4.7])) < 0.07
assert np.max(np.abs(r_s20_ul["ECS"]["q"] - [2.2, 2.6, 3.2, 4.1, 4.9])) < 0.08
assert np.max(np.abs(r_s20_us["S"]["q"] - [2.4, 2.8, 3.5, 4.5, 5.7])) < 0.16
assert np.max(np.abs(r_coop_ul["S"]["q"] - [2.1, 2.4, 2.9, 3.5, 4.1])) < 0.08
assert np.max(np.abs(r_coop_us["S"]["q"] - [2.3, 2.6, 3.1, 3.9, 4.7])) < 0.12
assert abs(r_wk26_ul["S"]["q"][0] - 2.46) < 0.03 and abs(r_wk26_ul["S"]["q"][2] - 3.35) < 0.03 and abs(r_wk26_ul["S"]["q"][4] - 4.98) < 0.05
assert np.max(np.abs(r_z26_ul["S"]["q"] - [2.2, 2.5, 3.0, 3.7, 4.5])) < 0.08
assert r_wk26_ul["S"]["w90"] > r_s20_ul["S"]["w90"], "WK26 paradoxical 90% widening must hold!"
assert r_z26_ul["S"]["w90"] < r_z26_cmip["S"]["w90"], "Zhou26 paradoxical 90% narrowing must hold!"


# =============================================================================
# SECTION 2: THEOREMS 1 & 2 — MARVEL & WEBB (2025) INVARIANCE & BF AUDIT
# =============================================================================
print("\n" + "=" * 110)
print("SECTION 2: THEOREMS 1 & 2 — DIMENSIONAL NON-INVARIANCE & BAYES FACTOR PRE-NORMALIZATION IN MARVEL & WEBB (2025)")
print("=" * 110)

lams_mw = np.linspace(-5.0, 5.0, 2001)
muT_s, sigT_s = -5.0, 1.0
muF_s, sigF_s = -8.43, 2.0
muT_t, sigT_t = -6.1, 0.2
s_t20 = (np.log(9.6) - np.log(5.2)) / (stats.norm.ppf(0.975) - stats.norm.ppf(0.025))


def pR_s20_m0(lam):
    var = sigF_s**2 + (lam * sigT_s) ** 2
    return np.exp(-0.5 * (muF_s + lam * muT_s) ** 2 / var) / np.sqrt(2.0 * np.pi * var)


def eval_m0_S_stats(L_arr):
    m = lams_mw < -0.05
    lm, p = lams_mw[m], L_arr[m]
    p = p / np.trapezoid(p, lm)
    cdf = np.concatenate([[0.0], np.cumsum(0.5 * (p[:-1] + p[1:]) * np.diff(lm))])
    cdf /= cdf[-1]
    ql = np.interp([0.05, 0.50, 0.95], cdf, lm)
    ml = float(lm[np.argmax(p)])
    # Deterministic ratio integration for S = -F2x / lam using Gauss-Hermite in F2x
    S_grid = np.linspace(0.5, 10.0, 951)
    pS = np.zeros_like(S_grid)
    for j, f2 in enumerate(F2X_PTS):
        lam_of_s = -f2 / S_grid
        pS += W_F[j] * np.interp(lam_of_s, lm, p, left=0.0, right=0.0) * (f2 / S_grid**2)
    cdfS = np.concatenate([[0.0], np.cumsum(0.5 * (pS[:-1] + pS[1:]) * np.diff(S_grid))])
    cdfS /= cdfS[-1]
    qS = np.interp([0.05, 0.50, 0.95], cdfS, S_grid)
    idx0 = np.argmin(np.abs(lams_mw - (-0.01)))
    tail_ratio = float(L_arr[idx0] / np.max(L_arr[lams_mw < 0]))
    return ml, ql, qS, tail_ratio


m0_variants = [
    ("MW25 (W/m^2, c=1)", np.sqrt(1.0 + lams_mw**2) * pR_s20_m0(lams_mw)),
    ("MW25 (mW/m^2, c=1e3)", np.sqrt(1.0 + (1e3 * lams_mw) ** 2) * pR_s20_m0(lams_mw)),
    ("MW25 (kW/m^2, c=1e-3)", np.sqrt(1.0 + (1e-3 * lams_mw) ** 2) * pR_s20_m0(lams_mw)),
    ("S20 forward (|lam|*pR)", np.abs(lams_mw) * pR_s20_m0(lams_mw)),
    ("Dual F-obs (1*pR)", pR_s20_m0(lams_mw)),
    ("Fisher/Whitened (inv)", np.sqrt(1.0 / sigT_s**2 + (lams_mw / sigF_s) ** 2) * pR_s20_m0(lams_mw)),
]
mw_res = {}
for nm, arr in m0_variants:
    ml, ql, qS, tr = eval_m0_S_stats(arr)
    mw_res[nm] = (ml, ql, qS, tr)
    print(
        f"  {nm:24s} | ML_lam={ml:6.2f} | lam 5-95=[{ql[0]:6.2f},{ql[2]:6.2f}] | "
        f"S med={qS[1]:4.2f} [5-95: {qS[0]:4.2f},{qS[2]:4.2f}] | L(-0.01)/Lpeak={tr:.3e}"
    )

# Verify exact convergence of MW25(c->inf) -> S20 and MW25(c->0) -> Dual F-obs
assert abs(mw_res["MW25 (mW/m^2, c=1e3)"][2][2] - mw_res["S20 forward (|lam|*pR)"][2][2]) < 1e-4
assert abs(mw_res["MW25 (kW/m^2, c=1e-3)"][2][2] - mw_res["Dual F-obs (1*pR)"][2][2]) < 1e-4
assert abs(mw_res["MW25 (W/m^2, c=1)"][2][0] - 1.17) < 0.03 and abs(mw_res["MW25 (W/m^2, c=1)"][2][2] - 3.69) < 0.04
unit_shift_95 = mw_res["MW25 (kW/m^2, c=1e-3)"][2][2] - mw_res["MW25 (mW/m^2, c=1e3)"][2][2]
tail_factor = mw_res["MW25 (kW/m^2, c=1e-3)"][3] / mw_res["MW25 (mW/m^2, c=1e3)"][3]
print(f"  => Unit rescaling shift in S_95: {unit_shift_95:.2f} K; upper-tail L(-0.01)/Lpeak ratio: {tail_factor:.1f}x")

# Theorem 2: Exact analytical Z(alpha)/Z(0) identity vs direct forward Monte Carlo & exact BFs
rng_t2 = np.random.default_rng(7)
n_mc_t2 = 200000
F_s20_mc = rng_t2.normal(-8.43, 2.0, n_mc_t2)
F_t20_mc = -stats.lognorm.rvs(s=s_t20, scale=6.8, size=n_mc_t2, random_state=rng_t2)
a_mc = rng_t2.normal(0.1, 0.1, n_mc_t2)

# Exact finite-domain Theorem 2 check on MW25 [-5, +5] and physical [-5, 0] (stable branch)
U_s_all = rng_t2.normal(-5.0, 1.0, n_mc_t2)
U_t_all = rng_t2.normal(-6.1, 0.2, n_mc_t2)
# Bulk analytic prediction on MW25 [-5, 5] domain (T < -0.5 excludes negligible 1e-6 near-zero Gaussian tail)
U_s = U_s_all[U_s_all < -0.5]
Z0_th_s20 = np.mean(np.abs(F_s20_mc)) * np.mean(1.0 / U_s**2)
Za_th_s20 = Z0_th_s20 + 0.05
Z0_th_t20 = np.mean(np.abs(F_t20_mc)) * np.mean(1.0 / U_t_all**2)
Za_th_t20 = Z0_th_t20 + 0.05

# Exact finite-domain indicator check on physical [-5, 0] (bounding T < -sqrt(2|F|/a) & a < 0 truncation)
def exact_finite_domain_mc(F_arr, T_arr, a_arr, lmin=-5.0, lmax=0.0):
    lam_a = np.where(T_arr < -1e-9, -F_arr / T_arr - 0.5 * a_arr * T_arr, np.nan)
    in_Da = (T_arr < 0.0) & (lam_a >= lmin) & (lam_a <= lmax) & ((lam_a + a_arr * T_arr) < 0.0)
    lam_0 = np.where(T_arr < -1e-9, -F_arr / T_arr, np.nan)
    in_D0 = (T_arr < 0.0) & (lam_0 >= lmin) & (lam_0 <= lmax) & (F_arr < 0.0)
    Z0_d = float(np.mean(np.where(in_D0, -F_arr / np.where(in_D0, T_arr**2, 1.0), 0.0)))
    Za_d = float(np.mean(np.where(in_Da, -F_arr / np.where(in_Da, T_arr**2, 1.0) + 0.5 * a_arr, 0.0)))
    p_upper = float(np.mean((a_arr > 0) & (F_arr < 0) & (T_arr < -np.sqrt(2.0 * np.abs(F_arr) / np.maximum(a_arr, 1e-12)))))
    p_runaway = float(np.mean((a_arr < 0) & (T_arr < 0) & (F_arr >= 0.5 * a_arr * T_arr**2)))
    return Z0_d, Za_d, p_upper, p_runaway

Z0_neg_s20, Za_neg_s20, p_up_s20, p_run_s20 = exact_finite_domain_mc(F_s20_mc, U_s_all, a_mc, -5.0, 0.0)
Z0_neg_t20, Za_neg_t20, p_up_t20, p_run_t20 = exact_finite_domain_mc(F_t20_mc, U_t_all, a_mc, -5.0, 0.0)

# Direct quadrature over lam in [-5, 5] for MW25 Bayes factor audit (Section 6.3)
lam_bf = np.linspace(-5.0, 5.0, 1001)
_xg25, _wg25 = np.polynomial.hermite.hermgauss(25)
dl_s20_pts = 0.50 + np.sqrt(2.0) * (0.50 / Z90) * _xg25
dl_s20_w = _wg25 / np.sqrt(np.pi)
# Effective forcing histogram for MW25 1D historical check
f_h_full = 1.731 + FN_PTS  # at F2x=4.0
sigF_h_eff = float(np.sqrt(np.sum(FN_WTS * (f_h_full - np.sum(FN_WTS * f_h_full)) ** 2)))
sigF_t20_eff = float(np.std(F_t20_mc))


def hist_bf_lik(lam_arr, mode="MW25", c_sc=1.0):
    sigT = 0.14 / Z90
    muN, sigN = 0.60, 0.30 / Z90
    out = np.zeros_like(lam_arr)
    for i, lv in enumerate(lam_arr):
        tl = lv - dl_s20_pts
        var = sigN**2 + (tl * sigT) ** 2
        diff = f_h_full[:, None] - muN + tl[None, :] * 1.03
        pR = np.exp(-0.5 * (diff**2) / var[None, :]) / np.sqrt(2.0 * np.pi * var[None, :])
        pR_m = np.sum(FN_WTS[:, None] * pR, axis=0)
        if mode == "MW25":
            jac = np.sqrt(2.0 + (c_sc * tl) ** 2)
        elif mode == "S20":
            jac = np.abs(tl)
        elif mode == "inv":
            jac = np.sqrt(sigF_h_eff**2 + sigN**2 + (tl * sigT) ** 2) / (sigT * sigF_h_eff * sigN)
        out[i] = np.sum(dl_s20_w * jac * pR_m)
    return out


def lgm_bf_lik(lam_arr, dataset="S20", mode="MW25", c_sc=1.0, use_alpha=True):
    xt, wt = np.polynomial.hermite.hermgauss(31)
    muT, sigT = (-5.0, 1.0) if dataset == "S20" else (-6.1, 0.2)
    tp = muT + np.sqrt(2.0) * sigT * xt
    w_t = wt / np.sqrt(np.pi)
    if use_alpha:
        xa, wa = np.polynomial.hermite.hermgauss(21)
        ap = 0.1 + np.sqrt(2.0) * 0.1 * xa
        w_a = wa / np.sqrt(np.pi)
    else:
        ap, w_a = np.array([0.0]), np.array([1.0])
    sigF_use = 2.0 if dataset == "S20" else sigF_t20_eff
    out = np.zeros_like(lam_arr)
    for i, lv in enumerate(lam_arr):
        fv = -lv * tp[None, :] - 0.5 * ap[:, None] * (tp[None, :] ** 2)
        if dataset == "S20":
            pF = np.exp(-0.5 * ((fv - (-8.43)) / 2.0) ** 2) / (np.sqrt(2.0 * np.pi) * 2.0)
        else:
            x = -fv
            pF = np.where(x > 0.0, stats.lognorm.pdf(np.maximum(x, 1e-12), s=s_t20, scale=6.8), 0.0)
        sl = lv + ap[:, None] * tp[None, :]
        if mode == "MW25":
            jac = np.sqrt(1.0 + (c_sc * sl) ** 2)
        elif mode == "S20":
            jac = np.abs(sl)
        elif mode == "inv":
            jac = np.sqrt(1.0 / sigT**2 + (sl / sigF_use) ** 2)
        out[i] = np.sum(w_a * np.sum(w_t[None, :] * pF * jac, axis=1))
    return out


print(
    f"\n  Theorem 2 exact analytical Z_0 & Z_alpha/Z_0: "
    f"S20 Z_0={Z0_th_s20:.4f}, Z_a/Z_0={Za_th_s20/Z0_th_s20:.4f}; "
    f"T20 Z_0={Z0_th_t20:.4f}, Z_a/Z_0={Za_th_t20/Z0_th_t20:.4f} (s_t20={s_t20:.3f})"
)
print("  MW25 Section 6.3 Bayes Factor Audit (published pre-normalized: S20=1.33, T20=0.93):")
bf_table = {}
for lbl, md, csc in [
    ("MW25 (W/m^2, c=1)", "MW25", 1.0),
    ("MW25 (mW/m^2, c=1e3)", "MW25", 1e3),
    ("MW25 (kW/m^2, c=1e-3)", "MW25", 1e-3),
    ("S20 forward (exact)", "S20", 1.0),
    ("Fisher/Whitened (inv)", "inv", 1.0),
]:
    Lh = hist_bf_lik(lam_bf, md, csc)
    L0s = lgm_bf_lik(lam_bf, "S20", md, csc, False)
    Las = lgm_bf_lik(lam_bf, "S20", md, csc, True)
    L0t = lgm_bf_lik(lam_bf, "T20", md, csc, False)
    Lat = lgm_bf_lik(lam_bf, "T20", md, csc, True)
    bf_ts = float(np.trapezoid(Lh * Las, lam_bf) / np.trapezoid(Lh * L0s, lam_bf))
    bf_tt = float(np.trapezoid(Lh * Lat, lam_bf) / np.trapezoid(Lh * L0t, lam_bf))
    zs_r = float(np.trapezoid(Las, lam_bf) / np.trapezoid(L0s, lam_bf))
    zt_r = float(np.trapezoid(Lat, lam_bf) / np.trapezoid(L0t, lam_bf))
    bf_ps = bf_ts / zs_r
    bf_pt = bf_tt / zt_r
    bf_table[lbl] = (bf_ts, bf_tt, bf_ps, bf_pt, zs_r, zt_r)
    print(
        f"    {lbl:22s} | TRUE BF: S20={bf_ts:.4f}, T20={bf_tt:.4f} | "
        f"PRE-NORM: S20={bf_ps:.4f}, T20={bf_pt:.4f} | Z_a/Z_0: S20={zs_r:.4f}, T20={zt_r:.4f}"
    )

# Assertions verifying Theorems 1 & 2 (both MW25 [-5, +5] and physical [-5, 0] domains)
assert abs(bf_table["S20 forward (exact)"][4] - Za_th_s20 / Z0_th_s20) < 0.015
assert abs(bf_table["S20 forward (exact)"][5] - Za_th_t20 / Z0_th_t20) < 0.015
assert bf_table["MW25 (W/m^2, c=1)"][3] < 1.0 and bf_table["MW25 (W/m^2, c=1)"][1] > 1.0
assert bf_table["S20 forward (exact)"][1] > 1.0 and bf_table["Fisher/Whitened (inv)"][1] > 1.0

# Physical negative-feedback domain [-5, 0] check (explicitly bounding T < -sqrt(2|F|/alpha) truncation)
lam_bf_neg = np.linspace(-5.0, -1e-4, 1001)
print(
    f"  Theorem 2 physical [-5, 0] domain check: "
    f"S20 Z_a/Z_0(MC)={Za_neg_s20/Z0_neg_s20:.4f} (dZ={Za_neg_s20-Z0_neg_s20:.4f}, P_upper={100*p_up_s20:.2f}%, P_run={100*p_run_s20:.3f}%); "
    f"T20 Z_a/Z_0(MC)={Za_neg_t20/Z0_neg_t20:.4f} (dZ={Za_neg_t20-Z0_neg_t20:.4f}, P_upper={100*p_up_t20:.2f}%)"
)
for lbl, md, csc in [
    ("MW25 (W/m^2, c=1)", "MW25", 1.0),
    ("S20 forward (exact)", "S20", 1.0),
    ("Fisher/Whitened (inv)", "inv", 1.0),
]:
    Lh_n = hist_bf_lik(lam_bf_neg, md, csc)
    L0s_n = lgm_bf_lik(lam_bf_neg, "S20", md, csc, False)
    Las_n = lgm_bf_lik(lam_bf_neg, "S20", md, csc, True)
    L0t_n = lgm_bf_lik(lam_bf_neg, "T20", md, csc, False)
    Lat_n = lgm_bf_lik(lam_bf_neg, "T20", md, csc, True)
    bf_ts_n = float(np.trapezoid(Lh_n * Las_n, lam_bf_neg) / np.trapezoid(Lh_n * L0s_n, lam_bf_neg))
    bf_tt_n = float(np.trapezoid(Lh_n * Lat_n, lam_bf_neg) / np.trapezoid(Lh_n * L0t_n, lam_bf_neg))
    zs_n = float(np.trapezoid(Las_n, lam_bf_neg) / np.trapezoid(L0s_n, lam_bf_neg))
    zt_n = float(np.trapezoid(Lat_n, lam_bf_neg) / np.trapezoid(L0t_n, lam_bf_neg))
    print(
        f"    [-5, 0] {lbl:22s} | TRUE BF: S20={bf_ts_n:.4f}, T20={bf_tt_n:.4f} | "
        f"PRE-NORM: S20={bf_ts_n/zs_n:.4f}, T20={bf_tt_n/zt_n:.4f} | Z_a/Z_0: S20={zs_n:.4f}, T20={zt_n:.4f}"
    )
    assert bf_tt_n > 1.0
    if md == "S20":
        assert abs(zs_n - Za_neg_s20 / Z0_neg_s20) < 0.005
        assert abs(zt_n - Za_neg_t20 / Z0_neg_t20) < 0.005


# =============================================================================
# SECTION 3: THEOREMS 3 & 4 — CLOUD-FEEDBACK CRITICAL FRONTIER & ASYMPTOTIC TAILS
# =============================================================================
print("\n" + "=" * 110)
print("SECTION 3: THEOREMS 3 & 4 — CRITICAL WIDENING/NARROWING FRONTIER & ASYMPTOTIC UPPER-TAIL LAWS")
print("=" * 110)

# Theorem 3: Analytic critical slope vs exact 3D numerical contour in (mu_c, sig_c)
# Process-only S20: Lambda = 1.30, sigma = 0.443, kappa = 0.341 -> exact critical d(ln s)/d(ln L) = 2/(1 + z^2 kappa^2)
L0_p = 1.30
s0_p = np.sqrt(SIG_NC_S20**2 + 0.33**2)
kap0_p = s0_p / L0_p
crit_slope_90 = 2.0 / (1.0 + (Z90 * kap0_p) ** 2)
crit_slope_66 = 2.0 / (1.0 + (Z66 * kap0_p) ** 2)
print(
    f"  Theorem 3 (Process-only S20): Lambda={L0_p:.3f}, sigma={s0_p:.3f}, kappa={kap0_p:.3f} -> "
    f"critical d(ln s)/d(ln L): 90% CI = {crit_slope_90:.3f}, 66% CI = {crit_slope_66:.3f}"
)

# Exact 3D Bayesian critical cloud-feedback sig_c* at WK26 mean (+0.64) and Z26 mean (+0.30) to match S20 W90
W90_s20_exact = r_s20_ul["S"]["w90"]
W90_base_nonproc = PRIOR_3D * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp


def w90_at_cloud(mc, sc, nonproc_3d=W90_base_nonproc):
    lp = stats.norm.pdf(LAM_GRID, MU_NC_S20 + mc, np.sqrt(SIG_NC_S20**2 + sc**2))[:, None, None]
    return summarize_3d(nonproc_3d * lp)["S"]["w90"]


# Bisect critical sigma_c at mu_c = 0.64 to match S20's W90 = 2.45 K
lo_c, hi_c = 0.0, 0.50
for _ in range(30):
    mid = 0.5 * (lo_c + hi_c)
    if w90_at_cloud(0.64, mid) < W90_s20_exact:
        lo_c = mid
    else:
        hi_c = mid
sig_c_crit_wk26 = 0.5 * (lo_c + hi_c)
w90_wk26_zero_err = w90_at_cloud(0.64, 0.0)

# Bisect critical sigma_c at mu_c = 0.30 to match S20's W90
lo_z, hi_z = 0.0, 1.0
for _ in range(30):
    mid = 0.5 * (lo_z + hi_z)
    if w90_at_cloud(0.30, mid) < W90_s20_exact:
        lo_z = mid
    else:
        hi_z = mid
sig_c_crit_z26 = 0.5 * (lo_z + hi_z)

print(
    f"  Exact 3D S20 W90 = {W90_s20_exact:.3f} K; WK26 (mu_c=+0.64, sig_c=0.195) W90 = {r_wk26_ul['S']['w90']:.3f} K"
)
print(
    f"  At mu_c=+0.64, W90 narrows below S20 ONLY if sig_c < {sig_c_crit_wk26:.3f} W m^-2 K^-1 "
    f"(floor at sig_c=0: W90={w90_wk26_zero_err:.3f} K)"
)
print(
    f"  At mu_c=+0.30, W90 narrows below S20 for ALL sig_c < {sig_c_crit_z26:.3f} W m^-2 K^-1 "
    f"(Z26 sig_c=0.370 gives W90={r_z26_ul['S']['w90']:.3f} K)"
)
assert sig_c_crit_wk26 < SIG_WK26_CLD and SIG_Z26_CLD < sig_c_crit_z26

# Theorem 4: Exact asymptotic upper-tail behavior (lam -> 0-, S -> inf)
lam_tail = np.array([-3.0, -1.5, -1.0, -0.5, -0.2, -0.05, 0.0])


def hist_asymp_ratio(mu_dl, sig_dl):
    L_t = L_hist_2d(lam_tail, np.array([4.0]), mu_dl=mu_dl, sig_dl=sig_dl)[:, 0]
    L_pk = float(np.max(L_hist_2d(np.linspace(-3.0, 0.0, 151), np.array([4.0]), mu_dl=mu_dl, sig_dl=sig_dl)[:, 0]))
    return L_t[-1] / L_pk, L_t[4] / L_pk, L_t[3] / L_pk


r_h0 = hist_asymp_ratio(0.0, 0.0)
r_hs = hist_asymp_ratio(0.50, 0.50 / Z90)
r_hm = hist_asymp_ratio(0.37, 0.51 / Z90)
print(
    f"\n  Theorem 4 Historical asymptote L_hist(lam=0-)/L_peak: "
    f"No-pat={r_h0[0]:.4f}, S20-pat={r_hs[0]:.4f} (S=20K: {r_hs[1]:.4f}), MM23-pat={r_hm[0]:.4f} (S=20K: {r_hm[1]:.4f})"
)
assert r_h0[0] == 0.0 and r_hs[0] > 0.20 and r_hm[0] > 0.15

# Verify S_max cutoff dependence for US vs UL on S20 Historical-only & Full 2026
L_h_s20_only = PRIOR_3D * L_hist_s20[:, :, None]
s95_us_20 = summarize_3d(L_h_s20_only * JAC_US, s_max=20.0)["S"]["q"][4]
s95_us_10 = summarize_3d(L_h_s20_only * JAC_US, s_max=10.0)["S"]["q"][4]
s95_ul_20 = summarize_3d(L_h_s20_only, s_max=20.0)["S"]["q"][4]
print(
    f"  Historical-only US S_95 scales linearly with cutoff S_max: "
    f"S_max=10K -> {s95_us_10:.2f} K (ratio {s95_us_10/10:.2f}), S_max=20K -> {s95_us_20:.2f} K (ratio {s95_us_20/20:.2f}); UL S_95(20K)={s95_ul_20:.2f} K"
)
assert s95_us_20 > 18.0 and abs(s95_us_20 / 20.0 - 0.93) < 0.03


# =============================================================================
# SECTION 4: SAME-DATA BAYES FACTORS & "TWIN PEAKS" DIAGNOSTIC (2023-2026)
# =============================================================================
print("\n" + "=" * 110)
print("SECTION 4: EXACT SAME-DATA BAYES FACTORS & CROSS-LINE CONSISTENCY (TWIN PEAKS DIAGNOSTIC)")
print("=" * 110)

# Exact 10-study Bayesian Random-Effects Meta-Analysis (Marvel & Webb 2025 Table 1 & Cloud Feedback)
def random_effects_meta(means, sigmas, mu_lo, mu_hi, tau_max):
    means, sigmas = np.asarray(means), np.asarray(sigmas)
    mu_g = np.linspace(mu_lo, mu_hi, 601)
    tau_g = np.linspace(1e-4, tau_max, 300)
    var = sigmas[:, None, None] ** 2 + tau_g[None, None, :] ** 2
    diff = means[:, None, None] - mu_g[None, :, None]
    ll = np.sum(-0.5 * (diff**2 / var + np.log(2.0 * np.pi * var)), axis=0)
    ll -= np.max(ll)
    post = np.exp(ll)
    post /= np.trapezoid(np.trapezoid(post, tau_g, axis=1), mu_g)
    p_mu = np.trapezoid(post, tau_g, axis=1)
    p_tau = np.trapezoid(post, mu_g, axis=0)
    cdf_mu = np.cumsum(p_mu * np.gradient(mu_g))
    cdf_mu /= cdf_mu[-1]
    q_mu = np.interp([0.05, 0.50, 0.95], cdf_mu, mu_g)
    mean_mu = float(np.trapezoid(mu_g * p_mu, mu_g))
    sd_mu = float(np.sqrt(np.trapezoid((mu_g - mean_mu) ** 2 * p_mu, mu_g)))
    rms_tau = float(np.sqrt(np.trapezoid((tau_g**2) * p_tau, tau_g)))
    sd_pred = float(np.sqrt(sd_mu**2 + rms_tau**2))
    return mean_mu, sd_mu, q_mu, rms_tau, sd_pred


lgm_meta_mu, lgm_meta_sd, lgm_meta_q, lgm_meta_tau, lgm_meta_pred = random_effects_meta(
    [-4.00, -5.80, -6.20, -3.58, -6.20, -6.30, -5.70, -5.75, -6.10, -5.00],
    [0.41, 0.77, 0.46, 0.12, 0.92, 0.61, 0.20, 0.38, 0.20, 1.00],
    -8.0, -2.0, 3.0,
)
cld4_mu, cld4_sd, cld4_q, cld4_tau, cld4_pred = random_effects_meta(
    [0.45, 0.42, 0.64, 0.30], [0.33, 0.52 / Z90, SIG_WK26_CLD, SIG_Z26_CLD], -1.0, 2.0, 1.5
)
cld3_mu, cld3_sd, cld3_q, cld3_tau, cld3_pred = random_effects_meta(
    [0.45, 0.64, 0.30], [0.33, SIG_WK26_CLD, SIG_Z26_CLD], -1.0, 2.0, 1.5
)
cld2_mu, cld2_sd, cld2_q, cld2_tau, cld2_pred = random_effects_meta(
    [0.64, 0.30], [SIG_WK26_CLD, SIG_Z26_CLD], -1.0, 2.0, 1.5
)
print(
    f"  LGM dT RE Meta (MW25 Table 1, 10 studies): mu={lgm_meta_mu:.2f}±{lgm_meta_sd:.2f} K "
    f"(90% CI [{lgm_meta_q[0]:.2f}, {lgm_meta_q[2]:.2f}]), rms_tau={lgm_meta_tau:.2f}, pred_sd={lgm_meta_pred:.2f}"
)
print(
    f"  Cloud RE Meta {{S20,AR6,WK26,Z26}}:         mu={cld4_mu:+.3f}±{cld4_sd:.3f}, "
    f"rms_tau={cld4_tau:.3f}, pred_sd={cld4_pred:.3f}"
)
print(
    f"  Cloud RE Meta {{S20,WK26,Z26}}:             mu={cld3_mu:+.3f}±{cld3_sd:.3f}, "
    f"rms_tau={cld3_tau:.3f}, pred_sd={cld3_pred:.3f}"
)
print(
    f"  Cloud RE Meta {{WK26,Z26}}:                 mu={cld2_mu:+.3f}±{cld2_sd:.3f}, "
    f"rms_tau={cld2_tau:.3f}, pred_sd={cld2_pred:.3f}"
)

L_lgm_m0_meta = lift_paleo_3d(L_lgm_s20_2d(LE_GRID, F2X_PTS, muT=lgm_meta_mu, sigT=1.0, mu_a=0.0, sig_a=0.0), ZETA_PTS)
L_lgm_s20_meta = lift_paleo_3d(L_lgm_s20_2d(LE_GRID, F2X_PTS, muT=lgm_meta_mu, sigT=1.0), ZETA_PTS)
L_lgm_coop_meta = lift_paleo_3d(L_lgm_cooper_2d(LE_GRID, F2X_PTS, muT=lgm_meta_mu, sigT=1.0, mu_dl=-0.37, sig_dl=0.23), ZETA_PTS)
L_lgm_coop2x_meta = lift_paleo_3d(L_lgm_cooper_2d(LE_GRID, F2X_PTS, muT=lgm_meta_mu, sigT=1.0, mu_dl=-0.37, sig_dl=0.46), ZETA_PTS)

print("\n  Exact Same-Data 3D Bayes Factors for LGM Models (Y_hist=MM23, Y_mPWP, Y_LGM fixed):")
for lbl_t, Lm0, Lma, Lcp, Lcp2 in [
    ("S20 (-5.0±1 K)", L_lgm_m0_5, L_lgm_s20_5, L_lgm_coop5,
     lift_paleo_3d(L_lgm_cooper_2d(LE_GRID, F2X_PTS, muT=-5.0, sigT=1.0, mu_dl=-0.37, sig_dl=0.46), ZETA_PTS)),
    (f"MW25 Meta ({lgm_meta_mu:.2f}±1 K)", L_lgm_m0_meta, L_lgm_s20_meta, L_lgm_coop_meta, L_lgm_coop2x_meta),
    ("AR6/Cooper24 (-6.0±1 K)", L_lgm_m0_6, L_lgm_s20_6, L_lgm_coop6, L_lgm_coop6_2x),
]:
    print(f"    LGM Data = {lbl_t}:")
    for cld_nm, Lp in [("S20 clouds", L_proc_s20), ("WK26 clouds", L_proc_wk26), ("Z26 clouds", L_proc_z26)]:
        b = PRIOR_3D * Lp * L_hist_mm23[:, :, None] * L_mpwp
        z0, za, zc, zc2 = np.sum(b * Lm0), np.sum(b * Lma), np.sum(b * Lcp), np.sum(b * Lcp2)
        print(
            f"      {cld_nm:12s} | BF(Ma/M0)={za/z0:.3f} | BF(Coop24/Ma)={zc/za:.3f} | "
            f"BF(Coop24/M0)={zc/z0:.3f} | BF(Coop2x/Ma)={zc2/za:.3f}"
        )

# Exact same-data BFs for Historical pattern effect and for Cloud hypotheses
for nm, Llg in [("S20 LGM (-5, M_alpha)", L_lgm_s20_5), ("Cooper24 LGM (-6, pat)", L_lgm_coop6)]:
    b = PRIOR_3D * L_proc_s20 * Llg * L_mpwp
    z0, zs, zm = np.sum(b * L_hist_0[:, :, None]), np.sum(b * L_hist_s20[:, :, None]), np.sum(b * L_hist_mm23[:, :, None])
    print(f"  Hist BF [{nm:22s}]: BF(MM23/S20-pat)={zm/zs:.3f}, BF(MM23/No-pat)={zm/z0:.3f}, BF(S20-pat/No-pat)={zs/z0:.3f}")

b_ind_coop = PRIOR_3D * L_hist_mm23[:, :, None] * L_lgm_coop6 * L_mpwp
b_ind_s20 = PRIOR_3D * L_hist_mm23[:, :, None] * L_lgm_s20_6 * L_mpwp
z_cs, z_cw, z_cz = np.sum(b_ind_coop * L_proc_s20), np.sum(b_ind_coop * L_proc_wk26), np.sum(b_ind_coop * L_proc_z26)
z_ss, z_sw, z_sz = np.sum(b_ind_s20 * L_proc_s20), np.sum(b_ind_s20 * L_proc_wk26), np.sum(b_ind_s20 * L_proc_z26)
print(
    f"  Cloud BF given MM23+Coop24(-6)+mPWP: BF(Z26/WK26)={z_cz/z_cw:.3f}, BF(S20/WK26)={z_cs/z_cw:.3f}, BF(Z26/S20)={z_cz/z_cs:.3f}"
)
print(
    f"  Cloud BF given MM23+S20LGM(-6)+mPWP: BF(Z26/WK26)={z_sz/z_sw:.3f}, BF(S20/WK26)={z_ss/z_sw:.3f}, BF(Z26/S20)={z_sz/z_ss:.3f}"
)

# Exact same-data BF factorization (Z_LGM * Cross-Line Overlap) + Fisher-invariant LGM BF cross-check
def lgm_cooper_1d_inv(lam_arr, muT=-6.0, sigT=1.0, mu_dl=-0.37, sig_dl=0.23):
    xd, wd = np.polynomial.hermite.hermgauss(31)
    dl_pts = mu_dl + np.sqrt(2.0) * sig_dl * xd
    dl_w = wd / np.sqrt(np.pi)
    out = np.zeros_like(lam_arr)
    for i, lv in enumerate(lam_arr):
        le = lv / 1.06
        den = le - dl_pts
        vsc = 4.0 + (den * sigT) ** 2
        num = muT * den - 8.43
        pR = np.exp(-0.5 * (num**2) / vsc) / np.sqrt(2.0 * np.pi * vsc)
        jac_inv = np.sqrt(1.0 / sigT**2 + (den / 2.0) ** 2)
        out[i] = np.sum(dl_w * jac_inv * pR)
    return out


def lgm_alpha_1d_inv(lam_arr, muT=-6.0, sigT=1.0, use_alpha=True):
    xt, wt = np.polynomial.hermite.hermgauss(31)
    tp = muT + np.sqrt(2.0) * sigT * xt
    w_t = wt / np.sqrt(np.pi)
    if use_alpha:
        xa, wa = np.polynomial.hermite.hermgauss(21)
        ap = 0.1 + np.sqrt(2.0) * 0.1 * xa
        w_a = wa / np.sqrt(np.pi)
    else:
        ap, w_a = np.array([0.0]), np.array([1.0])
    out = np.zeros_like(lam_arr)
    for i, lv in enumerate(lam_arr):
        le = lv / 1.06
        fv = -le * tp[None, :] - 0.5 * ap[:, None] * (tp[None, :] ** 2)
        pF = np.exp(-0.5 * ((fv - (-8.43)) / 2.0) ** 2) / (np.sqrt(2.0 * np.pi) * 2.0)
        sl = le + ap[:, None] * tp[None, :]
        jac_inv = np.sqrt(1.0 / sigT**2 + (sl / 2.0) ** 2)
        out[i] = np.sum(w_a * np.sum(w_t[None, :] * pF * jac_inv, axis=1))
    return out


# Factorization on -6±1 K LGM: Z(model) = int L_lgm d(lam), Overlap = int (L_nonlgm * L_lgm) / (Z_nonlgm * Z_lgm)
non_lgm_s20_3d = PRIOR_3D * L_proc_s20 * L_hist_mm23[:, :, None] * L_mpwp
z_m0_lgm = float(np.sum(PRIOR_3D * L_lgm_m0_6))
z_ma_lgm = float(np.sum(PRIOR_3D * L_lgm_s20_6))
z_cp_lgm = float(np.sum(PRIOR_3D * L_lgm_coop6))
ov_m0 = float(np.sum(non_lgm_s20_3d * L_lgm_m0_6)) / z_m0_lgm
ov_ma = float(np.sum(non_lgm_s20_3d * L_lgm_s20_6)) / z_ma_lgm
ov_cp = float(np.sum(non_lgm_s20_3d * L_lgm_coop6)) / z_cp_lgm
print(
    f"  Exact BF Factorization (-6K, S20 clouds): Z_Coop/Z_0={z_cp_lgm/z_m0_lgm:.4f}, Z_Ma/Z_0={z_ma_lgm/z_m0_lgm:.4f}; "
    f"Overlap_Coop/Overlap_Ma={ov_cp/ov_ma:.4f}, Overlap_Coop/Overlap_M0={ov_cp/ov_m0:.4f}"
)
# Cross-check with unit-invariant Fisher/Whitened LGM likelihood at F2x=4, zeta=0.06
L_nonlgm_1d = np.sum(
    (L_proc_s20 * L_hist_mm23[:, :, None] * L_mpwp) * W_F[None, :, None] * W_Z[None, None, :], axis=(1, 2)
)
L_cp_inv1 = lgm_cooper_1d_inv(LAM_GRID)
L_ma_inv1 = lgm_alpha_1d_inv(LAM_GRID, use_alpha=True)
L_m0_inv1 = lgm_alpha_1d_inv(LAM_GRID, use_alpha=False)
bf_inv_cp_ma = float(np.trapezoid(L_nonlgm_1d * L_cp_inv1, LAM_GRID) / np.trapezoid(L_nonlgm_1d * L_ma_inv1, LAM_GRID))
bf_inv_cp_m0 = float(np.trapezoid(L_nonlgm_1d * L_cp_inv1, LAM_GRID) / np.trapezoid(L_nonlgm_1d * L_m0_inv1, LAM_GRID))
print(
    f"  Unit-Invariant Fisher/Whitened LGM BF (-6K, S20 clouds): BF_inv(Coop24/Ma)={bf_inv_cp_ma:.3f}, "
    f"BF_inv(Coop24/M0)={bf_inv_cp_m0:.3f} (confirms Twin-Peaks tension is NOT a Jacobian artifact)"
)
assert bf_inv_cp_ma < 0.70 and bf_inv_cp_m0 < 0.75


# =============================================================================
# SECTION 5: SPIKE-FREE EXACT COMPUTED JEFFREYS PRIOR & WK26/Z26 OVERLAP AUDIT
# =============================================================================
print("\n" + "=" * 110)
print("SECTION 5: SINGULARITY-FREE COMPUTED JEFFREYS PRIOR & WK26-Z26 OVERLAP/CORRELATION AUDIT")
print("=" * 110)

lam_fi = np.concatenate([
    np.linspace(-5.0, -1.5, 29)[:-1],
    np.linspace(-1.5, -0.4, 34)[:-1],
    np.linspace(-0.4, -0.08, 33),
])
d_eps = 1e-3


def fisher_hist_sf(lam_pts, mu_dl, sig_dl):
    sigT = 0.14 / Z90
    muN, sigN = 0.60, 0.30 / Z90
    z = np.linspace(-5.5, 5.5, 161)
    dl = mu_dl + sig_dl * z
    wd = stats.norm.pdf(z) * (z[1] - z[0])
    wd /= wd.sum()
    fmN = 1.731 + FN_PTS - muN

    def pT(lv, Tg):
        den = lv - dl
        vsc = sigN**2 + (den**2) * (sigT**2)
        pref = np.abs(den) / np.sqrt(2.0 * np.pi * vsc)
        out = np.zeros_like(Tg)
        for k, tv in enumerate(Tg):
            num = tv * den[None, :] + fmN[:, None]
            lik = pref[None, :] * np.exp(-0.5 * (num**2) / vsc[None, :])
            out[k] = np.sum(FN_WTS[:, None] * lik * wd[None, :])
        return out

    I_out = np.zeros_like(lam_pts)
    for idx, lv in enumerate(lam_pts):
        dc = max(0.35, abs(lv - mu_dl))
        tc = 1.23 / dc
        ts = 1.4 / dc
        Tg = np.linspace(tc - 7.0 * ts, tc + 7.0 * ts, 221)
        p0 = pT(lv, Tg)
        pp = pT(lv + d_eps, Tg)
        pm = pT(lv - d_eps, Tg)
        dp = (pp - pm) / (2.0 * d_eps)
        m = p0 > 1e-14
        I_out[idx] = np.trapezoid(np.where(m, dp**2 / np.maximum(p0, 1e-30), 0.0), Tg)
    return I_out


def fisher_lgm_s20_sf(lam_pts, muF=-8.43, sigF=2.0, mu_a=0.1, sig_a=0.1):
    """Exact analytic closed-form pushforward p(Delta T_true | lam_eq) convolved with N(0,1),
    eliminating discrete square-root branch-cut spikes completely."""
    # Sinh-stretched smooth grids covering extreme cold tail down to T = -240 K
    u_int = np.linspace(-3.5, 2.2, 801)
    T_int = -6.0 + 14.0 * np.sinh(u_int)
    w_int = 14.0 * np.cosh(u_int) * (u_int[1] - u_int[0])
    u_obs = np.linspace(-3.4, 2.1, 401)
    T_obs = -6.0 + 14.0 * np.sinh(u_obs)
    dT_obs_du = 14.0 * np.cosh(u_obs)
    K_obs = (
        np.exp(-0.5 * (T_obs[:, None] - T_int[None, :]) ** 2)
        / np.sqrt(2.0 * np.pi)
        * w_int[None, :]
    )

    def p_obs(lv):
        le = lv / 1.06
        mY = -le * T_int - 0.5 * mu_a * (T_int**2)
        sY2 = 0.25 * (sig_a**2) * (T_int**4)
        vY = sigF**2 + sY2
        pY = np.exp(-0.5 * ((muF - mY) ** 2) / vY) / np.sqrt(2.0 * np.pi * vY)
        hat_mu_a = mu_a - (0.5 * (sig_a**2) * (T_int**2) / vY) * (muF - mY)
        hat_sig_a = sig_a * sigF / np.sqrt(vY)
        hat_m_u = -(le + hat_mu_a * T_int)
        hat_s_u = hat_sig_a * np.abs(T_int)
        z = np.where(hat_s_u > 1e-12, hat_m_u / np.maximum(hat_s_u, 1e-12), np.sign(hat_m_u) * 1e6)
        eu = np.where(
            hat_s_u > 1e-12,
            hat_m_u * stats.norm.cdf(z) + hat_s_u * stats.norm.pdf(z),
            np.maximum(0.0, hat_m_u),
        )
        pT_true = pY * eu
        return K_obs @ pT_true

    I_out = np.zeros_like(lam_pts)
    for idx, lv in enumerate(lam_pts):
        p0 = p_obs(lv)
        dp = (p_obs(lv + d_eps) - p_obs(lv - d_eps)) / (2.0 * d_eps)
        m = p0 > 1e-15
        I_out[idx] = np.trapezoid(np.where(m, dp**2 / np.maximum(p0, 1e-30), 0.0) * dT_obs_du, u_obs)
    return I_out


def fisher_lgm_coop_sf(lam_pts, mu_dl=-0.37, sig_dl=0.23):
    """Singularity-free wide sinh-grid Fisher information for Cooper et al. (2024) LGM."""
    z = np.linspace(-6.5, 6.5, 701)
    dl = mu_dl + sig_dl * z
    wd = stats.norm.pdf(z) * (z[1] - z[0])
    wd /= wd.sum()
    u = np.linspace(-4.5, 4.5, 601)
    Tg = -6.0 + 14.0 * np.sinh(u)
    dT_du = 14.0 * np.cosh(u)

    def pT(lv):
        le = lv / 1.06
        den = le - dl
        vsc = 4.0 + den**2
        pref = np.abs(den) / np.sqrt(2.0 * np.pi * vsc)
        num = Tg[:, None] * den[None, :] - 8.43
        lik = pref[None, :] * np.exp(-0.5 * (num**2) / vsc[None, :])
        return lik @ wd

    I_out = np.zeros_like(lam_pts)
    for idx, lv in enumerate(lam_pts):
        p0 = pT(lv)
        dp = (pT(lv + d_eps) - pT(lv - d_eps)) / (2.0 * d_eps)
        m = p0 > 1e-16
        I_out[idx] = np.trapezoid(np.where(m, dp**2 / np.maximum(p0, 1e-30), 0.0) * dT_du, u)
    return I_out


def fisher_mpwp_sf(lam_pts):
    """Continuous-density mPWP Fisher information (eliminates discrete GH comb artifacts at small |lam|)."""
    r_m = np.random.default_rng(42)
    n_m = 400000
    co2 = np.clip(r_m.normal(375.0, 25.0, n_m), 200.0, None)
    ch4 = r_m.normal(0.4, 0.1, n_m)
    ess = r_m.normal(0.5, 0.25, n_m)
    dF_s = 4.0 * (np.log(co2 / 284.0) / np.log(2.0)) * (1.0 + ch4) * (1.0 + ess)
    muF_m, sigF_m = float(np.mean(dF_s)), float(np.std(dF_s))
    f_grid = np.linspace(-2.0, 11.0, 521)
    df_g = f_grid[1] - f_grid[0]
    cnt, _ = np.histogram(dF_s, bins=len(f_grid), range=(f_grid[0] - 0.5 * df_g, f_grid[-1] + 0.5 * df_g), density=True)
    w_f = cnt * df_g
    w_f /= w_f.sum()

    I_out = np.zeros_like(lam_pts)
    for idx, lv in enumerate(lam_pts):
        le = lv / 1.06
        tc = -muF_m / le
        ts = np.sqrt(1.0 + (sigF_m / le) ** 2)
        Tg = np.linspace(tc - 9.0 * ts, tc + 9.0 * ts, 451)

        def pT(lv_):
            le_ = lv_ / 1.06
            dTp = -f_grid / le_
            lik = np.exp(-0.5 * (Tg[:, None] - dTp[None, :]) ** 2) / np.sqrt(2.0 * np.pi)
            return lik @ w_f

        p0 = pT(lv)
        dp = (pT(lv + d_eps) - pT(lv - d_eps)) / (2.0 * d_eps)
        m = p0 > 1e-16
        I_out[idx] = np.trapezoid(np.where(m, dp**2 / np.maximum(p0, 1e-30), 0.0), Tg)
    return I_out


I_h_s20 = fisher_hist_sf(lam_fi, 0.50, 0.50 / Z90)
I_h_mm23 = fisher_hist_sf(lam_fi, 0.37, 0.51 / Z90)
I_lgm_s20 = fisher_lgm_s20_sf(lam_fi)
I_lgm_coop = fisher_lgm_coop_sf(lam_fi)
I_mpwp = fisher_mpwp_sf(lam_fi)
I_proc_s20 = np.full_like(lam_fi, 1.0 / 0.44**2)

I_comb_s20 = I_proc_s20 + I_h_s20 + I_lgm_s20 + I_mpwp
I_comb_2026 = I_proc_s20 + I_h_mm23 + I_lgm_coop + I_mpwp
I_comb_bma = I_proc_s20 + 0.5 * (I_h_s20 + I_h_mm23) + 0.5 * (I_lgm_s20 + I_lgm_coop) + I_mpwp

PI_J_S20 = np.interp(LAM_GRID, lam_fi, np.sqrt(I_comb_s20))[:, None, None]
PI_J_2026 = np.interp(LAM_GRID, lam_fi, np.sqrt(I_comb_2026))[:, None, None]
PI_J_BMA = np.interp(LAM_GRID, lam_fi, np.sqrt(I_comb_bma))[:, None, None]

# Verify smoothness of ALL FIVE Fisher information curves (zero discrete-node spikes!)
for fnm, farr, fcap in [
    ("I_h_s20", I_h_s20, 10.0),
    ("I_h_mm23", I_h_mm23, 10.0),
    ("I_lgm_s20", I_lgm_s20, 6.0),
    ("I_lgm_coop", I_lgm_coop, 20.0),
    ("I_mpwp", I_mpwp, 2200.0),
]:
    max_rj = float(np.max(np.abs(np.diff(farr)) / np.maximum(0.5 * (farr[:-1] + farr[1:]), 1e-6)))
    assert np.max(farr) < fcap and max_rj < 0.30, f"Spike in {fnm}: max={np.max(farr)}, max_rj={max_rj}"

# Verify Theorem 4 exact Jeffreys tail slope d ln(pi_J) / d ln(|lam|) near lam=-0.10 -> -1 as lam -> 0-
idx_m10 = int(np.argmin(np.abs(lam_fi - (-0.10))))
slope_j_s20 = float(
    (np.log(np.sqrt(I_comb_s20[idx_m10])) - np.log(np.sqrt(I_comb_s20[idx_m10 - 4])))
    / (np.log(abs(lam_fi[idx_m10])) - np.log(abs(lam_fi[idx_m10 - 4])))
)
slope_j_2026 = float(
    (np.log(np.sqrt(I_comb_2026[idx_m10])) - np.log(np.sqrt(I_comb_2026[idx_m10 - 4])))
    / (np.log(abs(lam_fi[idx_m10])) - np.log(abs(lam_fi[idx_m10 - 4])))
)
print(
    f"  All 5 Fisher curves verified smooth on [-5.0, -0.08] (max I_lgm_s20={np.max(I_lgm_s20):.2f}, "
    f"max I_lgm_coop={np.max(I_lgm_coop):.2f}, I_mpwp(-0.10)={I_mpwp[idx_m10]:.1f})."
)
print(
    f"  Theorem 4 Jeffreys tail exponent d ln(pi_J)/d ln(|lam|) near lam=-0.10: "
    f"S20={slope_j_s20:.3f}, Reg-I={slope_j_2026:.3f} (asymptotic law = -1.000 => pi_J(S) ~ 1/S)"
)
assert abs(slope_j_s20 - (-1.0)) < 0.08 and abs(slope_j_2026 - (-1.0)) < 0.08

# WK26 vs Z26 Physical Overlap Sweep phi in [0, 1] and Correlated GLS Sweep rho in [0, 0.52]
print("\n  (a) Physical Component Overlap Sweep phi in [0, 1] (MM23 + Cooper24 + mPWP, UL):")
phi_results = []
for phi in [0.00, 0.25, 0.50, 0.75, 1.00]:
    mu_c = 0.64 - 0.25 * (1.0 - phi)
    sig_c = np.sqrt(SIG_WK26_CLD**2 + ((1.0 - phi) * np.sqrt(0.12**2 + 0.14**2)) ** 2)
    Lp_phi = stats.norm.pdf(LAM_GRID, MU_NC_S20 + mu_c, np.sqrt(SIG_NC_S20**2 + sig_c**2))[:, None, None]
    r_phi = summarize_3d(PRIOR_3D * Lp_phi * L_hist_mm23[:, :, None] * L_lgm_coop6 * L_mpwp)
    phi_results.append((phi, mu_c, sig_c, r_phi))
    print("  " + fmt_row(f"phi={phi:.2f} (lam_c={mu_c:+.3f}±{sig_c:.3f})", r_phi))

print("\n  (b) Correlated Gaussian Estimator Sweep rho in [0, 0.52] (Gauss-Markov threshold rho*=0.526):")
s1, s2, m1, m2 = SIG_WK26_CLD, SIG_Z26_CLD, 0.64, 0.30
rho_star = s1 / s2
print(f"  Exact Gauss-Markov dominance threshold rho* = s1/s2 = {rho_star:.4f}")
for rho in [0.00, 0.20, 0.40, 0.52]:
    den = s1**2 + s2**2 - 2.0 * rho * s1 * s2
    w1 = (s2**2 - rho * s1 * s2) / den
    w2 = (s1**2 - rho * s1 * s2) / den
    mu_c = w1 * m1 + w2 * m2
    sig_c = np.sqrt((s1**2 * s2**2 * (1.0 - rho**2)) / den)
    Lp_r = stats.norm.pdf(LAM_GRID, MU_NC_S20 + mu_c, np.sqrt(SIG_NC_S20**2 + sig_c**2))[:, None, None]
    r_r = summarize_3d(PRIOR_3D * Lp_r * L_hist_mm23[:, :, None] * L_lgm_coop6 * L_mpwp)
    print("  " + fmt_row(f"rho={rho:.2f} (w1={w1:.2f}, {mu_c:+.3f}±{sig_c:.3f})", r_r))


# =============================================================================
# SECTION 6: COMPLETE 2026 SYNTHESIS MATRIX — REGIME I (CONDITIONAL) & REGIME II (STRUCTURAL BMA)
# =============================================================================
print("\n" + "=" * 110)
print("SECTION 6: COMPLETE 2026 MULTI-LINE SYNTHESIS — EFFECTIVE S, TRUE CHARNEY ECS, E[zeta], AND UPPER TAIL")
print("=" * 110)

# S20 Prior Triad
r_s20_jeff = summarize_3d(PRIOR_3D * PI_J_S20 * L_proc_s20 * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp)

# Regime I: Conditional on MM23 Hist + Cooper24 LGM (-6±1 K) + mPWP + 2026 Cloud Synthesis
W_reg1_s20 = PRIOR_3D * L_proc_s20 * L_hist_mm23[:, :, None] * L_lgm_coop6 * L_mpwp
W_reg1_wk26 = PRIOR_3D * L_proc_wk26 * L_hist_mm23[:, :, None] * L_lgm_coop6 * L_mpwp
W_reg1_z26 = PRIOR_3D * L_proc_z26 * L_hist_mm23[:, :, None] * L_lgm_coop6 * L_mpwp
W_reg1_bma3 = (W_reg1_s20 + W_reg1_wk26 + W_reg1_z26) / 3.0  # Exact BMA under equal prior on 3 cloud hypotheses!

# Regime I with RE Meta-Predictive cloud feedback (+0.491 ± 0.452)
Lp_re4 = stats.norm.pdf(LAM_GRID, MU_NC_S20 + cld4_mu, np.sqrt(SIG_NC_S20**2 + cld4_pred**2))[:, None, None]
W_reg1_re = PRIOR_3D * Lp_re4 * L_hist_mm23[:, :, None] * L_lgm_coop6 * L_mpwp

# Regime I with Cooper24 doubled sigma (0.46) + BMA3cld
W_reg1_c2x_bma3 = PRIOR_3D * ((L_proc_s20 + L_proc_wk26 + L_proc_z26) / 3.0) * L_hist_mm23[:, :, None] * L_lgm_coop6_2x * L_mpwp

# Regime I with Student-t5 fat tails + BMA3cld
W_reg1_t5_bma3 = (
    PRIOR_3D_T5
    * ((L_proc_s20_t5 + L_proc_wk26_t5 + L_proc_z26_t5) / 3.0)
    * L_hist_mm23_t5[:, :, None]
    * L_lgm_coop6_t5
    * L_mpwp_t5
)

# Regime I with IPCC AR6 Table 7.10 non-cloud feedbacks & F2x=3.93±0.47 (5-95%)
L_hist_mm23_ar6 = L_hist_2d(LAM_GRID, F2X_AR6_PTS, mu_dl=0.37, sig_dl=0.51 / Z90)
L_lgm_coop6_ar6 = lift_paleo_3d(L_lgm_cooper_2d(LE_GRID, F2X_AR6_PTS, muT=-6.0, sigT=1.0, mu_dl=-0.37, sig_dl=0.23), ZETA_PTS)
L_mpwp_ar6 = lift_paleo_3d(L_mpwp_2d(LE_GRID, F2X_AR6_PTS), ZETA_PTS)
Lp_ar6_c = stats.norm.pdf(LAM_GRID, MU_NC_AR6 + 0.42, np.sqrt(SIG_NC_AR6**2 + (0.52 / Z90) ** 2))[:, None, None]
Lp_ar6_wk = stats.norm.pdf(LAM_GRID, MU_NC_AR6 + 0.64, np.sqrt(SIG_NC_AR6**2 + SIG_WK26_CLD**2))[:, None, None]
Lp_ar6_z = stats.norm.pdf(LAM_GRID, MU_NC_AR6 + 0.30, np.sqrt(SIG_NC_AR6**2 + SIG_Z26_CLD**2))[:, None, None]
W_reg1_ar6_bma3 = PRIOR_3D * ((Lp_ar6_c + Lp_ar6_wk + Lp_ar6_z) / 3.0) * L_hist_mm23_ar6[:, :, None] * L_lgm_coop6_ar6 * L_mpwp_ar6

# Regime II: Full 12-Model Structural BMA on SAME -6±1 K LGM data
# ({S20, WK26, Z26} clouds x {S20, MM23} hist x {S20 M_alpha(-6), Cooper24(-6)} LGM)
W_reg2_bma12 = np.zeros_like(PRIOR_3D)
W_reg2_eqmix = np.zeros_like(PRIOR_3D)  # Equal-weight 50/50 structural mixture (no BMA reweighting of LGM!)
bma12_weights_coop = 0.0
bma12_weights_total = 0.0
for Lp in [L_proc_s20, L_proc_wk26, L_proc_z26]:
    for Lh in [L_hist_s20[:, :, None], L_hist_mm23[:, :, None]]:
        for is_coop, Llg in [(False, L_lgm_s20_6), (True, L_lgm_coop6)]:
            Wi = PRIOR_3D * Lp * Lh * Llg * L_mpwp
            W_reg2_bma12 += Wi / 12.0
            W_reg2_eqmix += (Wi / np.sum(Wi)) / 12.0
            bma12_weights_total += float(np.sum(Wi))
            if is_coop:
                bma12_weights_coop += float(np.sum(Wi))

# Regime II with Student-t5 fat tails (12-model BMA)
W_reg2_bma12_t5 = np.zeros_like(PRIOR_3D_T5)
for Lp in [L_proc_s20_t5, L_proc_wk26_t5, L_proc_z26_t5]:
    for Lh in [L_hist_s20_t5[:, :, None], L_hist_mm23_t5[:, :, None]]:
        for Llg in [L_lgm_s20_6_t5, L_lgm_coop6_t5]:
            W_reg2_bma12_t5 += PRIOR_3D_T5 * Lp * Lh * Llg * L_mpwp_t5 / 12.0

# Regime II with MW25 Table 1 Meta-Analysis LGM dT (-5.41±1 K)
W_reg2_bma12_meta = np.zeros_like(PRIOR_3D)
for Lp in [L_proc_s20, L_proc_wk26, L_proc_z26]:
    for Lh in [L_hist_s20[:, :, None], L_hist_mm23[:, :, None]]:
        for Llg in [L_lgm_s20_meta, L_lgm_coop_meta]:
            W_reg2_bma12_meta += PRIOR_3D * Lp * Lh * Llg * L_mpwp / 12.0

# Exact 3D Process-Historical shared pattern-effect covariance test (S20 Sec 6.3 extension)
def joint_proc_hist_3d(mu_proc, sig_proc, mu_dl, sig_dl, sig_sh):
    sig_p_un = np.sqrt(max(1e-6, sig_proc**2 - sig_sh**2))
    sig_h_un = np.sqrt(max(1e-6, sig_dl**2 - sig_sh**2))
    xs, ws = np.polynomial.hermite.hermgauss(17)
    dsh_pts = np.sqrt(2.0) * sig_sh * xs
    w_sh = ws / np.sqrt(np.pi)
    xh, wh = np.polynomial.hermite.hermgauss(15)
    eh_pts = np.sqrt(2.0) * sig_h_un * xh
    w_h = wh / np.sqrt(np.pi)
    sigT = 0.14 / Z90
    muN, sigN = 0.60, 0.30 / Z90
    c_co2 = 1.731 / 4.0
    out = np.zeros((len(LAM_GRID), len(F2X_PTS)))
    for k, dsh in enumerate(dsh_pts):
        lp_k = stats.norm.pdf(mu_proc, LAM_GRID + dsh, sig_p_un)
        dl_k = (mu_dl - dsh) + eh_pts
        for j, f2 in enumerate(F2X_PTS):
            fmN = c_co2 * f2 + FN_PTS - muN
            for i, lv in enumerate(LAM_GRID):
                den = lv - dl_k
                vsc = sigN**2 + (den**2) * (sigT**2)
                num = 1.03 * den[None, :] + fmN[:, None]
                lik = (np.abs(den[None, :]) / np.sqrt(2.0 * np.pi * vsc[None, :])) * np.exp(-0.5 * (num**2) / vsc[None, :])
                out[i, j] += w_sh[k] * lp_k[i] * np.sum(FN_WTS[:, None] * lik * w_h[None, :])
    return out[:, :, None]


L_ph_cov21 = joint_proc_hist_3d(-1.30, 0.44, 0.37, 0.51 / Z90, 0.21)
r_cov_coop = summarize_3d(PRIOR_3D * L_ph_cov21 * L_lgm_coop6 * L_mpwp)
r_cov_s20 = summarize_3d(PRIOR_3D * L_ph_cov21 * L_lgm_s20_5 * L_mpwp)

# Cross-problem sensitivity (PC-000815): Zhou26 with 56.5% HI680 LW emissivity compensation (+0.433 ± 0.370)
L_proc_z26_lw = stats.norm.pdf(LAM_GRID, MU_NC_S20 + 0.433, np.sqrt(SIG_NC_S20**2 + SIG_Z26_CLD**2))[:, None, None]
r_s20_z26_lw = summarize_3d(PRIOR_3D * L_proc_z26_lw * L_hist_s20[:, :, None] * L_lgm_s20_5 * L_mpwp)
W_reg1_z26_lw = PRIOR_3D * L_proc_z26_lw * L_hist_mm23[:, :, None] * L_lgm_coop6 * L_mpwp
W_reg1_bma3_z26lw = (W_reg1_s20 + W_reg1_wk26 + W_reg1_z26_lw) / 3.0
W_reg2_bma12_z26lw = np.zeros_like(PRIOR_3D)
bma12_z26lw_coop = 0.0
bma12_z26lw_tot = 0.0
for Lp in [L_proc_s20, L_proc_wk26, L_proc_z26_lw]:
    for Lh in [L_hist_s20[:, :, None], L_hist_mm23[:, :, None]]:
        for is_coop, Llg in [(False, L_lgm_s20_6), (True, L_lgm_coop6)]:
            Wi = PRIOR_3D * Lp * Lh * Llg * L_mpwp
            W_reg2_bma12_z26lw += Wi / 12.0
            bma12_z26lw_tot += float(np.sum(Wi))
            if is_coop:
                bma12_z26lw_coop += float(np.sum(Wi))

print(f"  12-Model BMA posterior weight on Cooper24 LGM models: {100*bma12_weights_coop/bma12_weights_total:.1f}% (vs 50.0% prior); with Z26 LW-comp (+0.433): {100*bma12_z26lw_coop/bma12_z26lw_tot:.1f}%")

rows = [
    ("S20 Baseline — UL", r_s20_ul),
    ("S20 Baseline — Computed Jeffreys", r_s20_jeff),
    ("S20 Baseline — US", r_s20_us),
    ("S20 + Z26 LW-comp (+0.433±0.37) UL", r_s20_z26_lw),
    ("--- REGIME I (MM23 + Cooper24 + mPWP) ---", None),
    ("Reg-I: + S20 clouds (UL)", summarize_3d(W_reg1_s20)),
    ("Reg-I: + WK26 clouds (UL)", summarize_3d(W_reg1_wk26)),
    ("Reg-I: + Z26 clouds (UL)", summarize_3d(W_reg1_z26)),
    ("Reg-I: + Z26 LW-comp (+0.433) (UL)", summarize_3d(W_reg1_z26_lw)),
    ("Reg-I: + BMA 3-Cloud (UL)", summarize_3d(W_reg1_bma3)),
    ("Reg-I: + BMA 3-Cloud (Computed Jeff)", summarize_3d(W_reg1_bma3 * PI_J_2026)),
    ("Reg-I: + BMA 3-Cloud (US)", summarize_3d(W_reg1_bma3 * JAC_US)),
    ("Reg-I: + BMA3(Z26 LW-comp) (UL)", summarize_3d(W_reg1_bma3_z26lw)),
    ("Reg-I: + BMA3(Z26 LW-comp) (Jeff)", summarize_3d(W_reg1_bma3_z26lw * PI_J_2026)),
    ("Reg-I: + RE Meta-Pred Cloud (UL)", summarize_3d(W_reg1_re)),
    ("Reg-I: + RE Meta-Pred Cloud (Jeff)", summarize_3d(W_reg1_re * PI_J_2026)),
    ("Reg-I: + RE Meta-Pred Cloud (US)", summarize_3d(W_reg1_re * JAC_US)),
    ("Reg-I: + Coop24(2x sig=0.46) BMA3 UL", summarize_3d(W_reg1_c2x_bma3)),
    ("Reg-I: + Student-t5 BMA3 (UL)", summarize_3d(W_reg1_t5_bma3, z_pts=ZETA_T5_PTS)),
    ("Reg-I: + Student-t5 BMA3 (Jeffreys)", summarize_3d(W_reg1_t5_bma3 * PI_J_2026, z_pts=ZETA_T5_PTS)),
    ("Reg-I: + Student-t5 BMA3 (US)", summarize_3d(W_reg1_t5_bma3 * JAC_US, z_pts=ZETA_T5_PTS)),
    ("Reg-I: + AR6 Table 7.10 BMA3 (UL)", summarize_3d(W_reg1_ar6_bma3, f2x_pts=F2X_AR6_PTS)),
    ("Reg-I: + Shared Pat-Cov s=0.21 (UL)", r_cov_coop),
    ("Check: S20-LGM + Shared Pat-Cov 0.21", r_cov_s20),
    ("--- REGIME II (STRUCTURAL BMA: M_alpha vs Cooper24) ---", None),
    ("Reg-II: 12-Model BMA (-6K) — UL", summarize_3d(W_reg2_bma12)),
    ("Reg-II: 12-Model BMA (-6K) — Jeff", summarize_3d(W_reg2_bma12 * PI_J_BMA)),
    ("Reg-II: 12-Model BMA (-6K) — US", summarize_3d(W_reg2_bma12 * JAC_US)),
    ("Reg-II: 12-BMA(Z26 LW-comp) — UL", summarize_3d(W_reg2_bma12_z26lw)),
    ("Reg-II: 12-BMA(Z26 LW-comp) — Jeff", summarize_3d(W_reg2_bma12_z26lw * PI_J_BMA)),
    ("Reg-II: 12-Model BMA (-6K) + t5 — UL", summarize_3d(W_reg2_bma12_t5, z_pts=ZETA_T5_PTS)),
    ("Reg-II: 12-Model Equal-Mix (-6K) — UL", summarize_3d(W_reg2_eqmix)),
    ("Reg-II: 12-Model BMA (MW25 -5.41K) UL", summarize_3d(W_reg2_bma12_meta)),
]
results_map = {}
for nm, rr in rows:
    if rr is None:
        print(f"\n  {nm}")
    else:
        results_map[nm] = rr
        print("  " + fmt_row(nm, rr))

# Key headline assertions
r_r1_ul = results_map["Reg-I: + BMA 3-Cloud (UL)"]
r_r1_jf = results_map["Reg-I: + BMA 3-Cloud (Computed Jeff)"]
r_r1_us = results_map["Reg-I: + BMA 3-Cloud (US)"]
r_r2_ul = results_map["Reg-II: 12-Model BMA (-6K) — UL"]
r_r2_jf = results_map["Reg-II: 12-Model BMA (-6K) — Jeff"]

assert r_r1_ul["E_zeta"] < 0.0 and r_r1_ul["ECS"]["q"][2] < r_r1_ul["S"]["q"][2], "Regime I posterior zeta reversal & ECS < S!"
assert r_r1_ul["ECS"]["p50"] < 0.01 and r_r1_jf["ECS"]["p50"] < 0.01, "Regime I P(ECS>5C) < 1% under UL and Jeffreys!"
assert r_r1_us["ECS"]["p50"] < 0.02, "Regime I P(ECS>5C) < 2% even under conservative US prior!"
assert r_r2_ul["ECS"]["q"][4] >= 4.90 and r_r2_jf["ECS"]["q"][4] >= 5.00, "Regime II BMA retains ~5C very-likely ceiling!"
assert max(x[3]["ECS"]["q"][2] for x in phi_results) - min(x[3]["ECS"]["q"][2] for x in phi_results) < 0.20

elapsed = time.perf_counter() - t0
print(f"\nALL ASSERTIONS PASSED in {elapsed:.1f}s.")
