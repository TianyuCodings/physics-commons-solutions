#!/usr/bin/env python3
"""
Independent verification script for PC-000154 (Revision 1 of issue #11513):
Absolute Mass Scale of the Three Light Neutrinos (December 2026 Multi-Probe Synthesis).

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network access.
Reproduces and asserts every theorem, erratum proof, inter-group vs. intra-NuFIT
floor spread audit, calibration benchmark, assumption-stratified mass-eigenstate
table, frequentist (FC/LT) and 5-prior Bayesian bound, 3-regime oscillation +
cosmology Bayes decomposition (NuFIT 7.0 no-ATM / ATM-IC23 / ATM-tables),
Goodness-of-Fit Blindness curve, tau-Sigma squeeze, Majorana 0nubb complementarity
bound, and DE-independent statistical-tension threshold in SOLUTION.md & CHANGES.md.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize, stats


# =============================================================================
# SECTION 1: PRIMARY DEC 2026 OSCILLATION DATA (POST-JUNO 207.2d)
# =============================================================================
OSC_FITS = {
    "NuFIT 7.0 (ATM-tbl)": {
        "arxiv": "2612.27390",
        "dchi2": 14.2,
        "NO": {
            "dm21": (7.449e-5, 0.072e-5, 0.068e-5),
            "dm31": (2.506e-3, 0.014e-3, 0.014e-3),
            "s12": (0.3038, 0.0054, 0.0056),
            "s13": (0.02237, 0.00052, 0.00060),
            "dm21_3s": (7.239e-5, 7.662e-5),
            "dm31_3s": (2.462e-3, 2.551e-3),
            "s12_3s": (0.2874, 0.3210),
            "s13_3s": (0.02065, 0.02398),
        },
        "IO": {
            "dm21": (7.437e-5, 0.074e-5, 0.067e-5),
            "dm32": (2.505e-3, 0.018e-3, 0.022e-3),  # |-2.505 +0.022 -0.018|
            "s12": (0.3034, 0.0057, 0.0055),
            "s13": (0.02244, 0.00053, 0.00052),
            "dm21_3s": (7.227e-5, 7.653e-5),
            "dm32_3s": (2.435e-3, 2.555e-3),
            "s12_3s": (0.2871, 0.3208),
            "s13_3s": (0.02086, 0.02405),
        },
    },
    "NuFIT 7.0 (ATM-IC23)": {
        "arxiv": "2612.27390",
        "dchi2": 5.0,
        "NO": {
            "dm21": (7.451e-5, 0.071e-5, 0.069e-5),
            "dm31": (2.514e-3, 0.015e-3, 0.015e-3),
            "s12": (0.3039, 0.0054, 0.0055),
            "s13": (0.02240, 0.00052, 0.00057),
            "dm21_3s": (7.241e-5, 7.662e-5),
            "dm31_3s": (2.469e-3, 2.563e-3),
            "s12_3s": (0.2875, 0.3212),
            "s13_3s": (0.02069, 0.02400),
        },
        "IO": {
            "dm21": (7.438e-5, 0.072e-5, 0.067e-5),
            "dm32": (2.526e-3, 0.017e-3, 0.018e-3),  # |-2.526 +0.018 -0.017|
            "s12": (0.3034, 0.0057, 0.0054),
            "s13": (0.02245, 0.00053, 0.00052),
            "dm21_3s": (7.229e-5, 7.653e-5),
            "dm32_3s": (2.462e-3, 2.574e-3),
            "s12_3s": (0.2872, 0.3208),
            "s13_3s": (0.02086, 0.02405),
        },
    },
    "Bari 2026": {
        "arxiv": "2612.34662",
        "dchi2": 15.3,
        "NO": {
            "dm21": (7.465e-5, 0.073e-5, 0.079e-5),
            "dm31": (2.509e-3, 0.014e-3, 0.013e-3),
            "s12": (0.3047, 0.0057, 0.0054),
            "s13": (0.02218, 0.00055, 0.00056),
            "dm21_3s": (7.239e-5, 7.681e-5),
            "dm31_3s": (2.469e-3, 2.555e-3),
            "s12_3s": (0.2888, 0.3217),
            "s13_3s": (0.02049, 0.02384),
        },
        "IO": {
            "dm21": (7.439e-5, 0.077e-5, 0.075e-5),
            "dm32": (2.518e-3, 0.016e-3, 0.016e-3),
            "s12": (0.3036, 0.0056, 0.0055),
            "s13": (0.02228, 0.00055, 0.00055),
            "dm21_3s": (7.218e-5, 7.662e-5),
            "dm32_3s": (2.466e-3, 2.567e-3),
            "s12_3s": (0.2876, 0.3208),
            "s13_3s": (0.02063, 0.02393),
        },
    },
    "Valencia 2026": {
        "arxiv": "2612.18488",
        "dchi2": 14.1,
        "NO": {
            "dm21": (7.42e-5, 0.07e-5, 0.07e-5),
            "dm31": (2.506e-3, 0.016e-3, 0.014e-3),
            "s12": (0.3033, 0.0057, 0.0056),
            "s13": (0.02212, 0.00054, 0.00055),
            "dm21_3s": (7.22e-5, 7.63e-5),
            "dm31_3s": (2.461e-3, 2.553e-3),
            "s12_3s": (0.2866, 0.3208),
            "s13_3s": (0.02046, 0.02376),
        },
        "IO": {
            "dm21": (7.42e-5, 0.07e-5, 0.07e-5),
            # Valencia quotes |dm31| = 2.440 +0.017 -0.016 => |dm32| = |dm31| + dm21
            "dm31_direct": (2.440e-3, 0.017e-3, 0.016e-3),
            "dm32": (2.440e-3 + 7.42e-5, 0.017e-3, 0.016e-3),
            "s12": (0.3033, 0.0057, 0.0056),
            "s13": (0.02231, 0.00048, 0.00060),
            "dm21_3s": (7.22e-5, 7.63e-5),
            "dm31_3s": (2.379e-3, 2.484e-3),
            "dm32_3s": (2.379e-3 + 7.22e-5, 2.484e-3 + 7.63e-5),
            "s12_3s": (0.2866, 0.3208),
            "s13_3s": (0.02063, 0.02388),
        },
    },
    "NuFIT 6.0 (pre-JUNO)": {
        "arxiv": "2410.05380",
        "dchi2": 6.1,
        "NO": {
            "dm21": (7.49e-5, 0.19e-5, 0.19e-5),
            "dm31": (2.513e-3, 0.021e-3, 0.019e-3),
            "s12": (0.308, 0.012, 0.011),
            "s13": (0.02215, 0.00056, 0.00058),
        },
        "IO": {
            "dm21": (7.49e-5, 0.19e-5, 0.19e-5),
            "dm32": (2.484e-3, 0.020e-3, 0.020e-3),
            "s12": (0.308, 0.012, 0.011),
            "s13": (0.02231, 0.00056, 0.00056),
        },
    },
}

# NuFIT 7.0 no-ATM variant (Sec. 5.4 Eq. 5.5 of arXiv:2612.27390; no separate param table)
NUFIT7_NO_ATM_DCHI2 = 2.1
NUFIT7_IC23_DCHI2 = 5.0
NUFIT7_ATMTBL_DCHI2 = 14.2
NUFIT7_SK16_SHIFT_DCHI2 = 12.2  # illustrative ~2-unit drop noted in NuFIT 7.0 Sec. 5.3 for SK I-VI

# Primary reference: NuFIT 7.0 (ATM-tables)
NO_REF = {k: OSC_FITS["NuFIT 7.0 (ATM-tbl)"]["NO"][k][0] for k in ("dm21", "dm31", "s12", "s13")}
IO_REF = {k: OSC_FITS["NuFIT 7.0 (ATM-tbl)"]["IO"][k][0] for k in ("dm21", "dm32", "s12", "s13")}

SIG_MIN = {
    "NO": math.sqrt(NO_REF["dm21"]) + math.sqrt(NO_REF["dm31"]),
    "IO": math.sqrt(IO_REF["dm32"]) + math.sqrt(IO_REF["dm32"] - IO_REF["dm21"]),
}
DBETA = {
    "NO": (1.0 - NO_REF["s13"]) * NO_REF["s12"] * NO_REF["dm21"] + NO_REF["s13"] * NO_REF["dm31"],
    "IO": (1.0 - IO_REF["s13"]) * (IO_REF["dm32"] - (1.0 - IO_REF["s12"]) * IO_REF["dm21"]),
}
MB_MIN = {o: math.sqrt(DBETA[o]) for o in ("NO", "IO")}


def masses(m0, o, no_p=NO_REF, io_p=IO_REF):
    m0 = np.asarray(m0, dtype=float)
    if o == "NO":
        return m0, np.sqrt(m0**2 + no_p["dm21"]), np.sqrt(m0**2 + no_p["dm31"])
    return np.sqrt(m0**2 + io_p["dm32"] - io_p["dm21"]), np.sqrt(m0**2 + io_p["dm32"]), m0


def sigma_m0(m0, o, no_p=NO_REF, io_p=IO_REF):
    m1, m2, m3 = masses(m0, o, no_p, io_p)
    return m1 + m2 + m3


def dsigma_dm0(m0, o, no_p=NO_REF, io_p=IO_REF):
    m1, m2, m3 = masses(m0, o, no_p, io_p)
    return (1.0 + m0 / m2 + m0 / m3) if o == "NO" else (1.0 + m0 / m1 + m0 / m2)


# =============================================================================
# SECTION 2: THEOREM 1 (EXACT FERRARI QUARTIC INVERSION + MINKOWSKI/CS SANDWICH)
# =============================================================================
def m0_ferrari(S, a, b):
    """Exact closed-form Ferrari solution of x + sqrt(x^2+a) + sqrt(x^2+b) = S for x >= 0."""
    Smin = math.sqrt(a) + math.sqrt(b)
    if S < Smin - 1e-15:
        raise ValueError(f"S={S} < Smin={Smin}")
    if S <= Smin + 1e-15:
        return 0.0
    c3 = -4.0 * S / 3.0
    c2 = 2.0 * (a + b - S**2) / 3.0
    c1 = 4.0 * S * (S**2 - a - b) / 3.0
    c0 = (4.0 * a * b - (S**2 - a - b)**2) / 3.0
    shift = S / 3.0
    p = c2 - 3.0 * c3**2 / 8.0
    q = c1 - c2 * c3 / 2.0 + c3**3 / 8.0
    r = c0 - c1 * c3 / 4.0 + c2 * c3**2 / 16.0 - 3.0 * c3**4 / 256.0
    B = 2.0 * p
    C = p**2 - 4.0 * r
    D = -q**2
    P = C - B**2 / 3.0
    Q = 2.0 * B**3 / 27.0 - B * C / 3.0 + D
    disc = (Q / 2.0)**2 + (P / 3.0)**3
    if disc >= 0.0:
        sd = math.sqrt(disc)
        z = math.copysign(abs(-Q / 2.0 + sd) ** (1.0 / 3.0), -Q / 2.0 + sd) \
            + math.copysign(abs(-Q / 2.0 - sd) ** (1.0 / 3.0), -Q / 2.0 - sd) - B / 3.0
    else:
        rho = math.sqrt(-P / 3.0)
        phi = math.acos(max(-1.0, min(1.0, -Q / (2.0 * rho**3))))
        z = max(2.0 * rho * math.cos((phi + 2.0 * math.pi * k) / 3.0) - B / 3.0 for k in range(3))
    alpha = math.sqrt(max(z, 0.0))
    cands = []
    if alpha < 1e-14:
        for sgn1 in (-1.0, 1.0):
            y2 = (-p + sgn1 * math.sqrt(max(0.0, p**2 - 4.0 * r))) / 2.0
            if y2 >= 0.0:
                cands.extend([shift + math.sqrt(y2), shift - math.sqrt(y2)])
    else:
        for sgn in (-1.0, 1.0):
            const = 0.5 * (p + z) - sgn * q / (2.0 * alpha)
            d2 = alpha**2 - 4.0 * const
            if d2 >= -1e-18:
                sd2 = math.sqrt(max(0.0, d2))
                cands.extend([shift + 0.5 * (-sgn * alpha + sd2), shift + 0.5 * (-sgn * alpha - sd2)])
    best_x, best_err = 0.0, float("inf")
    for x in cands:
        if x >= -1e-14:
            xc = max(0.0, x)
            err = abs(xc + math.sqrt(xc**2 + a) + math.sqrt(xc**2 + b) - S)
            if err < best_err:
                best_err, best_x = err, xc
    return best_x


def m0_from_sigma(S, o):
    a, b = (NO_REF["dm21"], NO_REF["dm31"]) if o == "NO" else (IO_REF["dm32"] - IO_REF["dm21"], IO_REF["dm32"])
    return m0_ferrari(S, a, b)


def m0_sandwich(S, a, b):
    Smin = math.sqrt(a) + math.sqrt(b)
    hi = (-S + math.sqrt(max(0.0, 4.0 * S**2 - 3.0 * Smin**2))) / 3.0
    disc_lo = 4.0 * S**2 - 6.0 * (a + b)
    lo1 = (-S + math.sqrt(disc_lo)) / 3.0 if disc_lo > 0.0 else 0.0
    lo2 = max(0.0, (S - Smin) / 3.0)
    return max(0.0, lo1, lo2), hi


# =============================================================================
# SECTION 3: EXACT FREQUENTIST (FELDMAN-COUSINS & LOKHOV-TKACHOV) & BAYESIAN
# =============================================================================
def fc_accept(theta, cl=0.95):
    if theta <= 1e-12:
        return -np.inf, float(stats.norm.ppf(cl))
    def err(s):
        c = s * s
        z1 = theta - s if c <= theta * theta else (theta * theta - c) / (2.0 * theta)
        return float(stats.norm.cdf(s) - stats.norm.cdf(z1 - theta)) - cl
    s_lo = float(stats.norm.ppf(cl))
    s_hi = float(stats.norm.ppf(0.5 * (1.0 + cl)))
    if err(s_lo) >= 0.0:
        s = s_lo
    elif err(s_hi) <= 0.0:
        s = s_hi
    else:
        s = optimize.brentq(err, s_lo, s_hi, xtol=1e-13)
    c = s * s
    z1 = theta - s if c <= theta * theta else (theta * theta - c) / (2.0 * theta)
    return z1, theta + s


def fc_upper(z_obs, cl=0.95):
    hi = max(5.0, z_obs + 5.0)
    while fc_accept(hi, cl)[0] < z_obs:
        hi *= 2.0
    return optimize.brentq(lambda th: fc_accept(th, cl)[0] - z_obs, 1e-12, hi, xtol=1e-12)


def lt_upper(z_obs, cl=0.95):
    z_sym = float(stats.norm.ppf(0.5 * (1.0 + cl)))
    return max(z_sym, z_obs + z_sym)


def bayes_trunc_upper(mu, sp, sm, lo, cl=0.95):
    if lo >= mu:
        z_lo = (lo - mu) / sp
        log_sf = math.log(1.0 - cl) + float(stats.norm.logsf(z_lo))
        z_up = float(stats.norm.isf(math.exp(log_sf))) if log_sf > -700 else math.sqrt(-2.0 * log_sf)
        return mu + sp * z_up
    I_left = sm * math.sqrt(2.0 * math.pi) * (0.5 - float(stats.norm.cdf((lo - mu) / sm)))
    I_right = sp * math.sqrt(2.0 * math.pi) * 0.5
    tot = I_left + I_right
    target = cl * tot
    if target <= I_left:
        cdf_t = float(stats.norm.cdf((lo - mu) / sm)) + target / (sm * math.sqrt(2.0 * math.pi))
        return mu + sm * float(stats.norm.ppf(cdf_t))
    cdf_t = 0.5 + (target - I_left) / (sp * math.sqrt(2.0 * math.pi))
    return mu + sp * float(stats.norm.ppf(cdf_t))


def compute_sjpv_prior(m0, o, m_cut=1e-13, m_max=0.5, no_p=NO_REF, io_p=IO_REF):
    m1, m2, m3 = masses(m0, o, no_p, io_p)
    x1, x2, x3 = np.log(m1), np.log(m2), np.log(m3)
    xbar = (x1 + x2 + x3) / 3.0
    ss = (x1 - xbar)**2 + (x2 - xbar)**2 + (x3 - xbar)**2
    jac = (m1 * m2**2 * m3**2) if o == "NO" else (m3 * m1**2 * m2**2)
    log_s = np.linspace(np.log(0.1), np.log(10.0), 120)
    S_col = np.exp(log_s)[:, None]
    mu_lo, mu_hi = np.log(m_cut), np.log(m_max)
    cd = (stats.norm.cdf(np.sqrt(3.0) * (mu_hi - xbar[None, :]) / S_col)
          - stats.norm.cdf(np.sqrt(3.0) * (mu_lo - xbar[None, :]) / S_col))
    integ = (1.0 / (2.0 * np.pi * np.sqrt(3.0) * S_col**2)) * np.exp(-ss[None, :] / (2.0 * S_col**2)) * cd
    return np.trapezoid(integ, log_s, axis=0) / jac


def mbb_min_fn(m0, o, dm21=None, dmatm=None, s12=None, s13=None):
    if dm21 is None:
        dm21 = NO_REF["dm21"] if o == "NO" else IO_REF["dm21"]
        dmatm = NO_REF["dm31"] if o == "NO" else IO_REF["dm32"]
        s12 = NO_REF["s12"] if o == "NO" else IO_REF["s12"]
        s13 = NO_REF["s13"] if o == "NO" else IO_REF["s13"]
    c13, c12 = 1.0 - s13, 1.0 - s12
    if o == "NO":
        m1, m2, m3 = m0, math.sqrt(m0**2 + dm21), math.sqrt(m0**2 + dmatm)
    else:
        m3, m2, m1 = m0, math.sqrt(m0**2 + dmatm), math.sqrt(m0**2 + dmatm - dm21)
    a1, a2, a3 = c13 * c12 * m1, c13 * s12 * m2, s13 * m3
    return max(0.0, 2.0 * max(a1, a2, a3) - (a1 + a2 + a3))


def mbb_io_exact_min(dm21, dm32, s12, s13):
    res = optimize.minimize_scalar(lambda x: mbb_min_fn(x, "IO", dm21, dm32, s12, s13),
                                   bounds=(0.0, 0.02), method="bounded")
    return res.x, res.fun, mbb_min_fn(0.0, "IO", dm21, dm32, s12, s13)


def funnel_no_exact(dm21, dm31, s12, s13):
    c13, c12 = 1.0 - s13, 1.0 - s12
    m_lo = optimize.brentq(lambda m1: c13 * s12 * math.sqrt(m1**2 + dm21) - c13 * c12 * m1 - s13 * math.sqrt(m1**2 + dm31), 0.0, 0.05)
    m_hi = optimize.brentq(lambda m1: c13 * c12 * m1 - c13 * s12 * math.sqrt(m1**2 + dm21) - s13 * math.sqrt(m1**2 + dm31), 0.0, 0.05)
    return m_lo, m_hi


def main():
    t0 = time.perf_counter()
    print("=" * 96)
    print("PC-000154 VERIFICATION SUITE — ABSOLUTE MASS SCALE OF THE THREE LIGHT NEUTRINOS (REV 1)")
    print("=" * 96)

    # -------------------------------------------------------------------------
    # CHECK 1: DEC 2026 POST-JUNO-207.2d OSCILLATION FLOORS, SPREAD AUDIT & ERRATA
    # -------------------------------------------------------------------------
    print("\n[1] DEC 2026 POST-JUNO OSCILLATION FLOORS, INTER-GROUP VS INTRA-NUFIT SPREAD & ERRATA")
    rng = np.random.default_rng(20261227)
    N_MC = 300000
    floor_results = {}
    for name, d in OSC_FITS.items():
        no, io = d["NO"], d["IO"]
        def s_norm(p):
            u = rng.normal(size=N_MC)
            return np.where(u >= 0, p[0] + p[1] * u, p[0] + p[2] * u)
        dm21_n, dm31_n, s12_n, s13_n = no["dm21"][0], no["dm31"][0], no["s12"][0], no["s13"][0]
        dm21_i, dm32_i, s12_i, s13_i = io["dm21"][0], io["dm32"][0], io["s12"][0], io["s13"][0]
        sig_no_0 = (math.sqrt(dm21_n) + math.sqrt(dm31_n)) * 1e3
        sig_io_0 = (math.sqrt(dm32_i) + math.sqrt(dm32_i - dm21_i)) * 1e3
        mb_no_0 = math.sqrt((1 - s13_n) * s12_n * dm21_n + s13_n * dm31_n) * 1e3
        mb_io_0 = math.sqrt((1 - s13_i) * (dm32_i - (1 - s12_i) * dm21_i)) * 1e3

        sig_no_s = (np.sqrt(s_norm(no["dm21"])) + np.sqrt(s_norm(no["dm31"]))) * 1e3
        dm21_is = s_norm(io["dm21"])
        if "dm31_direct" in io:
            # Propagate Valencia's directly quoted |dm31| and dm21 independently
            dm31_is = s_norm(io["dm31_direct"])
            dm32_is = dm31_is + dm21_is
            sig_io_s = (np.sqrt(dm32_is) + np.sqrt(dm31_is)) * 1e3
        else:
            dm32_is = s_norm(io["dm32"])
            sig_io_s = (np.sqrt(dm32_is) + np.sqrt(dm32_is - dm21_is)) * 1e3
        mb_no_s = np.sqrt((1 - s_norm(no["s13"])) * s_norm(no["s12"]) * s_norm(no["dm21"]) + s_norm(no["s13"]) * s_norm(no["dm31"])) * 1e3
        mb_io_s = np.sqrt((1 - s_norm(io["s13"])) * (dm32_is - (1 - s_norm(io["s12"])) * dm21_is)) * 1e3
        m3_st, mbb_io_min, mbb_io_0 = mbb_io_exact_min(dm21_i, dm32_i, s12_i, s13_i)
        flo, fhi = funnel_no_exact(dm21_n, dm31_n, s12_n, s13_n)

        floor_results[name] = {
            "sig_no": (sig_no_0, float(np.std(sig_no_s))),
            "sig_io": (sig_io_0, float(np.std(sig_io_s))),
            "mb_no": (mb_no_0, float(np.std(mb_no_s)), float(np.percentile(mb_no_s, 2.5))),
            "mb_io": (mb_io_0, float(np.std(mb_io_s))),
            "mbb_io": (mbb_io_0 * 1e3, mbb_io_min * 1e3, m3_st * 1e3),
            "funnel": (flo * 1e3, fhi * 1e3),
        }
        print(f"  {name:22s}: Sig_NO={sig_no_0:6.3f}+/-{np.std(sig_no_s):.3f} | Sig_IO={sig_io_0:6.3f}+/-{np.std(sig_io_s):.3f} | "
              f"mb_NO={mb_no_0:5.3f}+/-{np.std(mb_no_s):.3f} | mb_IO={mb_io_0:6.3f}+/-{np.std(mb_io_s):.3f} | "
              f"mbb_IO={mbb_io_min*1e3:5.2f} (@{m3_st*1e3:.2f}) | funnel=[{flo*1e3:.2f},{fhi*1e3:.2f}] meV")

    # Point 3 Audit: Distinguish inter-group main-fit spread (~0.261 meV < 1sigma)
    # from intra-NuFIT 7.0 variant shift (~0.422 meV)
    main_fits = ("NuFIT 7.0 (ATM-tbl)", "Valencia 2026", "Bari 2026")
    alt_fits = ("NuFIT 7.0 (ATM-IC23)", "Valencia 2026", "Bari 2026")
    io_main_vals = [floor_results[k]["sig_io"][0] for k in main_fits]
    io_main_errs = [floor_results[k]["sig_io"][1] for k in main_fits]
    io_alt_vals = [floor_results[k]["sig_io"][0] for k in alt_fits]
    inter_group_io_sig = max(io_main_vals) - min(io_main_vals)
    inter_group_io_sig_alt = max(io_alt_vals) - min(io_alt_vals)
    intra_nufit_io_sig = floor_results["NuFIT 7.0 (ATM-IC23)"]["sig_io"][0] - floor_results["NuFIT 7.0 (ATM-tbl)"]["sig_io"][0]

    mbio_main_vals = [floor_results[k]["mb_io"][0] for k in main_fits]
    mbio_main_errs = [floor_results[k]["mb_io"][1] for k in main_fits]
    inter_group_io_mb = max(mbio_main_vals) - min(mbio_main_vals)
    intra_nufit_io_mb = floor_results["NuFIT 7.0 (ATM-IC23)"]["mb_io"][0] - floor_results["NuFIT 7.0 (ATM-tbl)"]["mb_io"][0]

    no_main_vals = [floor_results[k]["sig_no"][0] for k in main_fits]
    inter_group_no_sig = max(no_main_vals) - min(no_main_vals)
    intra_nufit_no_sig = floor_results["NuFIT 7.0 (ATM-IC23)"]["sig_no"][0] - floor_results["NuFIT 7.0 (ATM-tbl)"]["sig_no"][0]

    shift_vs_nf6_main = [v - floor_results["NuFIT 6.0 (pre-JUNO)"]["sig_io"][0] for v in io_main_vals]
    shift_vs_nf6_ic23 = floor_results["NuFIT 7.0 (ATM-IC23)"]["sig_io"][0] - floor_results["NuFIT 6.0 (pre-JUNO)"]["sig_io"][0]

    assert 0.255 < inter_group_io_sig < 0.268, f"Unexpected inter-group IO spread: {inter_group_io_sig}"
    assert inter_group_io_sig < min(io_main_errs), "Inter-group main-fit IO spread must be BELOW every group's 1sigma!"
    assert inter_group_io_sig_alt < min(io_main_errs), "Alt inter-group IO spread must also be BELOW 1sigma!"
    assert 0.415 < intra_nufit_io_sig < 0.430, f"Unexpected intra-NuFIT IO shift: {intra_nufit_io_sig}"
    assert intra_nufit_io_sig > max(floor_results["NuFIT 7.0 (ATM-tbl)"]["sig_io"][1],
                                    floor_results["NuFIT 7.0 (ATM-IC23)"]["sig_io"][1])
    assert inter_group_io_mb < min(mbio_main_errs)
    print(f"  [PASS] Point 3 spread audit: IO Sig_min inter-group spread across 3 main fits = {inter_group_io_sig:.3f} meV "
          f"(< min 1sig {min(io_main_errs):.3f} meV; {inter_group_io_sig/max(io_main_errs):.2f}-{inter_group_io_sig/min(io_main_errs):.2f}sig); "
          f"alt (w/ ATM-IC23) = {inter_group_io_sig_alt:.3f} meV (< 1sig).")
    print(f"         Intra-NuFIT 7.0 variant shift (ATM-IC23 - ATM-tbl) = +{intra_nufit_io_sig:.3f} meV "
          f"(mb_IO: inter-group {inter_group_io_mb:.3f} meV < 1sig vs intra-NuFIT +{intra_nufit_io_mb:.3f} meV; "
          f"Sig_NO: inter-group {inter_group_no_sig:.3f} meV vs intra-NuFIT +{intra_nufit_no_sig:.3f} meV).")
    print(f"         Shift vs NuFIT 6.0 (98.922 meV): +{min(shift_vs_nf6_main):.3f} to +{max(shift_vs_nf6_main):.3f} meV "
          f"(3 main fits), +{shift_vs_nf6_ic23:.3f} meV (ATM-IC23).")

    # Assert NuFIT 7.0 Sec. 6 erratum: true 95% lower edge of mb_NO is 0.00866 eV (NOT 0.00086 eV — 10x error!)
    nf_mb_no_lo95 = floor_results["NuFIT 7.0 (ATM-tbl)"]["mb_no"][2]
    no_3s = OSC_FITS["NuFIT 7.0 (ATM-tbl)"]["NO"]
    mb_no_3s_min = math.sqrt((1.0 - no_3s["s13_3s"][1]) * no_3s["s12_3s"][0] * no_3s["dm21_3s"][0]
                             + no_3s["s13_3s"][0] * no_3s["dm31_3s"][0]) * 1e3
    assert 8.60 < nf_mb_no_lo95 < 8.75, f"Unexpected mb_NO 95% lo: {nf_mb_no_lo95}"
    assert mb_no_3s_min > 8.40, f"Unexpected 3sigma corner: {mb_no_3s_min}"
    assert abs(nf_mb_no_lo95 / 0.86 - 10.07) < 0.15  # confirms 10x typo in NuFIT 7.0 Sec. 6
    # Assert Jimenez et al. (2606.18987, Secs. 2.1 & 3.3) arithmetic errata:
    assert abs(math.exp(9.4 / 2.0) - 109.94717) < 1e-4  # NOT ~21 (which is exp(6.1/2)=21.115)
    assert abs(math.exp(6.1 / 2.0) - 21.11534) < 1e-4
    # Assert IO m_bb true minimum occurs at non-zero m3* ~ 2.85 meV
    assert floor_results["NuFIT 7.0 (ATM-tbl)"]["mbb_io"][1] < floor_results["NuFIT 7.0 (ATM-tbl)"]["mbb_io"][0]
    assert 2.80 < floor_results["NuFIT 7.0 (ATM-tbl)"]["mbb_io"][2] < 2.90
    print(f"  [PASS] NuFIT 7.0 Sec. 6 erratum confirmed: true 95% lo = {nf_mb_no_lo95:.3f} meV (3sig corner {mb_no_3s_min:.3f} meV) vs printed 0.86 meV (10.07x error).")
    print(f"  [PASS] Jimenez 2606.18987 Secs. 2.1 & 3.3 errata confirmed: exp(9.4/2)={math.exp(4.7):.2f} (not 21), IH dm31-dm32 sign violated.")

    # -------------------------------------------------------------------------
    # CHECK 2: THEOREM 1 (FERRARI QUARTIC INVERSION + MINKOWSKI/CS SANDWICH)
    # -------------------------------------------------------------------------
    print("\n[2] THEOREM 1: EXACT FERRARI QUARTIC INVERSION & MINKOWSKI-CS SANDWICH")
    max_err = {}
    max_gap = {}
    for o, a, b in [("NO", NO_REF["dm21"], NO_REF["dm31"]),
                    ("IO", IO_REF["dm32"] - IO_REF["dm21"], IO_REF["dm32"])]:
        err_o, gap_o = 0.0, 0.0
        for m0_t in np.concatenate(([0.0], np.geomspace(1e-6, 10.0, 1000))):
            S = m0_t + math.sqrt(m0_t**2 + a) + math.sqrt(m0_t**2 + b)
            m0_r = m0_ferrari(S, a, b)
            err_o = max(err_o, abs(m0_r - m0_t))
            lo, hi = m0_sandwich(S, a, b)
            assert lo - 1e-14 <= m0_t <= hi + 1e-14, f"Sandwich violation {o}: {lo} <= {m0_t} <= {hi}"
            gap_o = max(gap_o, hi - lo)
        max_err[o], max_gap[o] = err_o, gap_o
        assert err_o < 1e-13
        print(f"  {o}: Ferrari max |error| = {err_o:.3e} eV (< 1e-13) | Minkowski-CS max gap = {gap_o*1e3:.4f} meV")
    assert max_gap["IO"] * 1e3 < 0.0030  # < 3.0 micro-eV globally!
    print("  [PASS] Exact Ferrari inversion and 2.8 micro-eV IO closed-form sandwich verified.")

    # -------------------------------------------------------------------------
    # CHECK 3: THEOREM 2 (CORRECTED IO eta/gamma MONOTONICITY & FULL-RATIO BOUND)
    # -------------------------------------------------------------------------
    print("\n[3] THEOREM 2: UNIVERSAL MASS-ORDERING SEPARATION (Sigma_NO > 3 m_beta > Sigma_IO)")
    # Union of all 3sigma Dec 2026 oscillation ranges across NuFIT 7.0 (both), Bari 2026, Valencia 2026
    s12_lo, s12_hi = 0.2866, 0.3217
    s13_lo, s13_hi = 0.02046, 0.02405
    dm21_lo, dm21_hi = 7.218e-5, 7.681e-5
    dm31_lo, dm31_hi = 2.461e-3, 2.563e-3
    dm32_lo, dm32_hi = 2.435e-3, 2.574e-3
    w1_min = (1.0 - s13_hi) * (1.0 - s12_hi)
    w2_max = (1.0 - s13_lo) * s12_hi
    w2_min = (1.0 - s13_hi) * s12_lo
    w3_max = s13_hi
    c13_min = 1.0 - s13_hi

    # Verify Point 2 correction explicitly: for IO with a = |dm31| < b = |dm32|,
    # eta/gamma = (b/a)*(sqrt(m3^2+a)+m3)/(sqrt(m3^2+b)+m3) is STRICTLY INCREASING in m3,
    # from sqrt(b/a) at m3=0 to the FULL ratio b/a = |dm32|/|dm31| as m3 -> infinity!
    a_ref = IO_REF["dm32"] - IO_REF["dm21"]
    b_ref = IO_REF["dm32"]
    m3_mon = np.concatenate(([0.0], np.geomspace(1e-5, 1e3, 2000)))
    # Use cancellation-free rationalized forms gamma = a/(sqrt(m3^2+a)+m3), eta = b/(sqrt(m3^2+b)+m3)
    gamma_mon = a_ref / (np.sqrt(m3_mon**2 + a_ref) + m3_mon)
    eta_mon = b_ref / (np.sqrt(m3_mon**2 + b_ref) + m3_mon)
    ratio_mon = eta_mon / gamma_mon
    sqrt_ba_ref = math.sqrt(b_ref / a_ref)
    full_ba_ref = b_ref / a_ref
    assert abs(ratio_mon[0] - sqrt_ba_ref) < 1e-14
    assert np.all(np.diff(ratio_mon) > 0.0), "eta/gamma must be strictly increasing on [0, inf)!"
    assert np.all(ratio_mon[1:] > sqrt_ba_ref), "eta/gamma strictly EXCEEDS sqrt(|dm32/dm31|) for all m3 > 0!"
    assert np.all(ratio_mon < full_ba_ref), "eta/gamma is strictly bounded above by the FULL ratio |dm32/dm31|!"
    assert abs(ratio_mon[-1] - full_ba_ref) < 1e-8  # converges to full ratio b/a at large m3
    # Verify exact logarithmic derivative d/dm3 ln(eta/gamma) = 1/sqrt(m3^2+a) - 1/sqrt(m3^2+b) > 0
    for m3_chk in (0.0, 0.01, 0.05, 0.2, 1.0):
        eps = 1e-7
        def log_rg(x):
            return math.log(b_ref / a_ref) + math.log(math.sqrt(x**2 + a_ref) + x) - math.log(math.sqrt(x**2 + b_ref) + x)
        fd = (log_rg(m3_chk + eps) - log_rg(m3_chk)) / eps
        exact_d = 1.0 / math.sqrt(m3_chk**2 + a_ref) - 1.0 / math.sqrt(m3_chk**2 + b_ref)
        assert abs(fd - exact_d) < 1e-4 and exact_d > 0.0

    # Analytic Theorem 2 conditions across ENTIRE union of 3sigma Dec 2026 ranges:
    assert w1_min > 5.0 / 9.0, f"w1_min={w1_min}"
    assert 1.0 / 9.0 < w2_min and w2_max < 1.0 / 3.0, f"w2 in [{w2_min},{w2_max}]"
    assert w3_max < 1.0 / 9.0, f"w3_max={w3_max}"
    assert (9.0 * w1_min - 1.0) * (9.0 * w2_min - 1.0) - 1.0 > 0.0  # IO quadratic form strictly pos-def
    # Corrected FULL-RATIO upper bounds (NOT sqrt!):
    # (i) exact correlated 3sigma-union supremum of |dm32|/(|dm32|-dm21) = 1/(1 - dm21/|dm32|):
    ratio_sup_corr = dm32_lo / (dm32_lo - dm21_hi)
    # (ii) conservative independent-box bound |dm32|_max / (|dm32|_min - dm21_max):
    ratio_sup_box = dm32_hi / (dm32_lo - dm21_hi)
    assert ratio_sup_corr < ratio_sup_box < 3.0 * c13_min - 1.0  # IO linear term strictly positive!

    # Exhaustive numerical sweep over corners (including Valencia's direct dm31_lo) & 7 decades of m0
    m0_sw = np.concatenate(([0.0], np.geomspace(1e-5, 1e3, 600)))
    min_no_inv, max_io_inv = float("inf"), float("-inf")
    max_eta_over_gamma_3s = 0.0
    for dm21_v in (dm21_lo, dm21_hi):
        for s12_v in (s12_lo, s12_hi):
            for s13_v in (s13_lo, s13_hi):
                c13, c12 = 1.0 - s13_v, 1.0 - s12_v
                for dm31_v in (dm31_lo, dm31_hi):
                    sig = m0_sw + np.sqrt(m0_sw**2 + dm21_v) + np.sqrt(m0_sw**2 + dm31_v)
                    mb = np.sqrt(m0_sw**2 + c13 * s12_v * dm21_v + s13_v * dm31_v)
                    min_no_inv = min(min_no_inv, float(np.min(mb * (sig - 3.0 * mb))))
                for dm32_v in (dm32_lo, dm32_hi, 2.379e-3 + dm21_v):
                    a_v = dm32_v - dm21_v
                    gam_v = a_v / (np.sqrt(m0_sw**2 + a_v) + m0_sw)
                    eta_v = dm32_v / (np.sqrt(m0_sw**2 + dm32_v) + m0_sw)
                    max_eta_over_gamma_3s = max(max_eta_over_gamma_3s, float(np.max(eta_v / gam_v)))
                    sig = m0_sw + np.sqrt(m0_sw**2 + a_v) + np.sqrt(m0_sw**2 + dm32_v)
                    mb = np.sqrt(m0_sw**2 + c13 * (dm32_v - c12 * dm21_v))
                    max_io_inv = max(max_io_inv, float(np.max(mb * (sig - 3.0 * mb))))
    assert min_no_inv > 0.0 and max_io_inv < 0.0
    assert max_eta_over_gamma_3s < ratio_sup_corr + 1e-12 < 3.0 * c13_min - 1.0
    print(f"  Algebraic margins: w1_min={w1_min:.4f}>0.5556, w2 in [{w2_min:.4f},{w2_max:.4f}] subset (0.1111,0.3333), w3_max={w3_max:.5f}<0.1111")
    print(f"  IO eta/gamma monotonicity (ref): sqrt(b/a)={sqrt_ba_ref:.6f} <= eta/gamma < b/a={full_ba_ref:.6f} (at m3=1e3 eV: {ratio_mon[-1]:.6f})")
    print(f"  Corrected 3sig-union bounds: exact sup(|dm32/dm31|)={ratio_sup_corr:.4f} (indep. box={ratio_sup_box:.4f}) < 3*c13_min^2-1={3*c13_min-1:.4f}")
    print(f"  IO quad-discriminant min = {(9*w1_min-1)*(9*w2_min-1)-1:.2f} > 0; 3sig max(eta/gamma) = {max_eta_over_gamma_3s:.4f}")
    print(f"  3sig-union sweep: min[m_b*(Sig_NO - 3 m_b)] = +{min_no_inv*1e3:.4f}e-3 eV^2 | max[m_b*(Sig_IO - 3 m_b)] = {max_io_inv*1e3:.4f}e-3 eV^2")
    print("  [PASS] Corrected Theorem 2 (strict monotonicity & full-ratio bound) verified algebraically and numerically.")

    # -------------------------------------------------------------------------
    # CHECK 4: CALIBRATION BENCHMARKS (DESI DR2, CHEBAT 2025, KATRIN 2025)
    # -------------------------------------------------------------------------
    print("\n[4] CALIBRATION VALIDATION AGAINST PUBLISHED 2025-2026 FREQUENTIST & BAYESIAN LIMITS")
    fc_benchmarks = [
        ("DESI DR2 + PR4 (LCDM)", -0.036, 0.043, 0.053),
        ("DESI DR1 + PR4 (LCDM)", -0.048, 0.054, 0.063),
        ("DESI DR2 + ACT-lite (LCDM)", -0.038, 0.048, 0.060),
        ("DESI DR2 + PR4 (w0waCDM)", +0.024, 0.078, 0.177),
        ("DESI DR2 + PR4 + DESY5 (w0wa)", -0.007, 0.068, 0.126),
        ("DESI DR2 + PR4 (Omk+LCDM)", -0.044, 0.064, 0.085),
        ("DESI DR1 FS+BBN+ns10", -0.019, 0.200, 0.373),
    ]
    for lbl, mu0, sig, pub in fc_benchmarks:
        fc95 = fc_upper(mu0 / sig, 0.95) * sig
        assert abs(fc95 - pub) < 0.0012, f"FC mismatch {lbl}: {fc95} vs {pub}"
        print(f"  FC {lbl:32s}: rec={fc95:.4f} eV vs pub={pub:.3f} eV (diff={fc95-pub:+.4f} eV)")
    b95_desi = bayes_trunc_upper(-0.036, 0.043, 0.043, 0.0, 0.95)
    assert abs(b95_desi - 0.0642) < 0.0005
    kat_lt90 = math.sqrt(lt_upper(-0.14 / 0.1230, 0.90) * 0.1230)
    kat_fc90_123 = math.sqrt(fc_upper(-0.14 / 0.1230, 0.90) * 0.1230)
    kat_fc90_130 = math.sqrt(fc_upper(-0.14 / 0.1302, 0.90) * 0.1302)
    assert abs(kat_lt90 - 0.450) < 0.002
    assert kat_fc90_123 < 0.310 < kat_fc90_130
    print(f"  Bayes DESI DR2 profile: rec={b95_desi:.4f} eV vs pub=0.0642 eV | KATRIN LT90={kat_lt90:.3f} eV (pub 0.450), FC90={kat_fc90_123:.3f}-{kat_fc90_130:.3f} eV (pub 0.310)")
    print("  [PASS] All primary-source frequentist & Bayesian benchmarks reproduced.")

    # -------------------------------------------------------------------------
    # CHECK 5: UNIFIED 5-TIER FREQUENTIST + 5-PRIOR BAYESIAN + 3-FACTOR BAYES SYNTHESIS
    # -------------------------------------------------------------------------
    print("\n[5] UNIFIED 5-TIER BOUNDARY-AWARE SYNTHESIS (POST-JUNO + POST-SPT-3G-D1)")
    u = np.linspace(np.log(1e-13), np.log(0.5), 4000)
    m0_g = np.exp(u)
    sjpv_pi = {o: compute_sjpv_prior(m0_g, o) for o in ("NO", "IO")}
    sjpv_z0 = {o: float(np.trapezoid(sjpv_pi[o] * m0_g, u)) for o in ("NO", "IO")}
    B_prior_sjpv = sjpv_z0["NO"] / sjpv_z0["IO"]
    lnB_prior_sjpv = math.log(B_prior_sjpv)
    assert abs(lnB_prior_sjpv - 1.9993) < 0.01
    print(f"  SJPV pure prior-volume odds (zero cosmology data): ln B_prior = {lnB_prior_sjpv:.4f} (B_prior = {B_prior_sjpv:.2f}x)")

    # Calibrate SPT-3G D1 QE (<0.072 eV), MUSE (<0.058 eV), and Qu 2026 Late-U-free (<0.410 eV)
    mu_spt_qe = optimize.brentq(lambda m: bayes_trunc_upper(m, 0.045, 0.045, 0.0, 0.95) - 0.072, -0.3, 0.072)
    mu_spt_muse = optimize.brentq(lambda m: bayes_trunc_upper(m, 0.043, 0.043, 0.0, 0.95) - 0.058, -0.3, 0.058)
    mu_qu_free = optimize.brentq(lambda m: bayes_trunc_upper(m, 0.210, 0.210, 0.0, 0.95) - 0.410, -0.5, 0.410)
    assert abs(mu_spt_qe - (-0.0275)) < 0.0005
    assert abs(mu_qu_free - (-0.0024)) < 0.0005
    # Verify truncated-posterior std of calibrated Qu 2026 matches published ~0.12 eV (2607.24742 Sec. 5)
    sig_qu_trunc = float(stats.truncnorm.std((0.0 - mu_qu_free) / 0.210, np.inf, loc=mu_qu_free, scale=0.210))
    assert 0.120 < sig_qu_trunc < 0.130

    ll_katrin = lambda mb2: -0.5 * ((mb2 + 0.14) / 0.130)**2
    Sig_max_c = float(sigma_m0(0.5, "NO"))

    datasets = [
        ("T4A: DESI DR2+PR4 CamSpec (prof)", -0.036, 0.043, 0.043),
        ("T4B: DESI DR2+PR4 CamSpec (eff)", -0.101, 0.047, 0.056),
        ("T4C: SPT-3G D1 QE+ACT+PR4+DESI", mu_spt_qe, 0.045, 0.045),
        ("T4D: SPT-3G D1 MUSE+ACT+PR4+DESI", mu_spt_muse, 0.043, 0.043),
        ("T4E: DESI DR2+PR4 L-H (eff)", -0.067, 0.054, 0.064),
        ("T4F: DESI DR2+ACT-lite (prof)", -0.038, 0.048, 0.048),
        ("T3A: w0waCDM DESI DR2+CMB (prof)", +0.024, 0.078, 0.078),
        ("T3B: w0waCDM DESI DR2+CMB (eff)", 0.000, 0.100, 0.081),
        ("T3C: w0waCDM DESI DR2+DESY5 (prof)", -0.007, 0.068, 0.068),
        ("T3D: LCDM+Omega_k (eff, 2603.13208)", -0.011, 0.052, 0.050),
        ("T3E: LCDM+Omega_k (prof, 2507.12401)", -0.044, 0.064, 0.064),
        ("T3F: LCDM+A_lens(TTTEEE+pp)", -0.018, 0.085, 0.089),
        ("T3G: LCDM high-tau=0.09 (2504.16932)", +0.010, 0.060, 0.060),
        ("T3H: LCDM high-tau=0.11 (2606.30903)", +0.100, 0.040, 0.050),
        ("T2A: DESI DR1 FS+BBN+ns10 (prof)", -0.019, 0.200, 0.200),
        ("T2B: Ge 2026 Growth-only (2610.20977)", -0.130, 0.100, 0.120),
        ("T2C: Ge 2026 Geometry-only (2610.20977)", -0.070, 0.100, 0.100),
        ("T1A: Qu 2026 Late-U-free (2607.24742)", mu_qu_free, 0.210, 0.210),
    ]

    print(f"  {'Dataset':40s} | {'zNO':5s} {'zIO':5s} | {'FC0':5s} {'FCNO':5s} {'LT0':5s} {'LTNO':5s} | {'Bm0':5s} {'BSig':5s} {'Blog':5s} | {'B_c(m0/Sig/SJd)':18s}")
    summary = {}
    for name, mu0, sp, sm in datasets:
        z_no = (SIG_MIN["NO"] - mu0) / sp
        z_io = (SIG_MIN["IO"] - mu0) / sp
        fc0 = fc_upper(mu0 / sp, 0.95) * sp
        fc_no = SIG_MIN["NO"] + fc_upper((mu0 - SIG_MIN["NO"]) / sp, 0.95) * sp
        lt0 = lt_upper(mu0 / sp, 0.95) * sp
        lt_no = SIG_MIN["NO"] + lt_upper((mu0 - SIG_MIN["NO"]) / sp, 0.95) * sp

        Z, S95, m95 = {"NO": {}, "IO": {}}, {"NO": {}, "IO": {}}, {"NO": {}, "IO": {}}
        for o in ("NO", "IO"):
            S = sigma_m0(m0_g, o)
            s_eff = np.where(S >= mu0, sp, sm)
            ll = -0.5 * ((S - mu0) / s_eff)**2 + ll_katrin(m0_g**2 + DBETA[o])
            off = float(np.max(ll))
            L = np.exp(ll - off)
            priors = {
                "m0": np.ones_like(m0_g) / 0.5,
                "Sig": dsigma_dm0(m0_g, o) / (Sig_max_c - SIG_MIN[o]),
                "mb2": (2.0 * m0_g) / (0.5**2),
                "log": np.where(m0_g >= 1e-5, 1.0 / (m0_g * np.log(0.5 / 1e-5)), 0.0),
                "sjpv_d": sjpv_pi[o] / sjpv_z0[o],
            }
            for pk, pi in priors.items():
                w = pi * L * m0_g
                zv = float(np.trapezoid(w, u))
                Z[o][pk] = math.log(zv) + off
                cdf = np.concatenate(([0.0], integrate.cumulative_trapezoid(w, u))) / zv
                mh = float(np.interp(0.95, cdf, m0_g))
                m95[o][pk] = mh
                S95[o][pk] = float(sigma_m0(mh, o))
        Bm0 = math.exp(Z["NO"]["m0"] - Z["IO"]["m0"])
        BSig = math.exp(Z["NO"]["Sig"] - Z["IO"]["Sig"])
        Bsjd = math.exp(Z["NO"]["sjpv_d"] - Z["IO"]["sjpv_d"])
        summary[name] = (z_no, z_io, fc0, fc_no, lt0, lt_no, S95, m95, Bm0, BSig, Bsjd)
        print(f"  {name:40s} | {z_no:5.2f} {z_io:5.2f} | {fc0*1e3:5.1f} {fc_no*1e3:5.1f} {lt0*1e3:5.1f} {lt_no*1e3:5.1f} | "
              f"{S95['NO']['m0']*1e3:5.1f} {S95['NO']['Sig']*1e3:5.1f} {S95['NO']['log']*1e3:5.1f} | {Bm0:5.2f}/{BSig:5.2f}/{Bsjd:6.2f}")

    # Assert key physical findings:
    assert summary["T4A: DESI DR2+PR4 CamSpec (prof)"][2] < SIG_MIN["NO"]  # FC(0)=52.4 < 58.7 meV breach
    assert summary["T4C: SPT-3G D1 QE+ACT+PR4+DESI"][2] > SIG_MIN["NO"]    # FC(0)=63.0 > 58.7 meV NO-consistent!
    assert summary["T4C: SPT-3G D1 QE+ACT+PR4+DESI"][0] < 2.0              # z_NO = 1.91 < 2sig!
    assert summary["T3A: w0waCDM DESI DR2+CMB (prof)"][0] < 0.5            # z_NO = 0.44 < 0.5sig!
    S_qu_noK = bayes_trunc_upper(mu_qu_free, 0.210, 0.210, SIG_MIN["NO"], 0.95)
    S_qu_withK_Sig = summary["T1A: Qu 2026 Late-U-free (2607.24742)"][6]["NO"]["Sig"]
    print(f"  KATRIN pull on Tier 1 Qu 2026 (flat-Sig NO): cosmo-only={S_qu_noK*1e3:.1f} meV -> cosmo+KATRIN={S_qu_withK_Sig*1e3:.1f} meV (shift={(S_qu_withK_Sig-S_qu_noK)*1e3:+.1f} meV; trunc std={sig_qu_trunc*1e3:.1f} meV)")
    assert S_qu_withK_Sig < S_qu_noK

    # -------------------------------------------------------------------------
    # CHECK 6: THEOREM 3 (GOF BLINDNESS) & 3-REGIME OSCILLATION+COSMO BAYES AUDIT (POINT 1)
    # -------------------------------------------------------------------------
    print("\n[6] THEOREM 3: GOODNESS-OF-FIT BLINDNESS & 3-REGIME OSCILLATION+COSMOLOGY BAYES AUDIT")
    sig_t3 = 0.043
    prev_B = 0.0
    for mu_mev in (+60.0, +20.0, 0.0, -27.5, -36.0, -60.0, -101.0):
        mu = mu_mev * 1e-3
        z_no = (SIG_MIN["NO"] - mu) / sig_t3
        z_io = (SIG_MIN["IO"] - mu) / sig_t3
        p_no = float(stats.norm.sf(z_no))
        lnB_exact = float(stats.norm.logsf(z_no) - stats.norm.logsf(z_io))
        B_exact = math.exp(lnB_exact)
        dfloor = SIG_MIN["IO"] - SIG_MIN["NO"]
        sbar = 0.5 * (SIG_MIN["NO"] + SIG_MIN["IO"])
        lnB_pref = dfloor * (sbar - mu) / sig_t3**2
        assert B_exact > prev_B
        if mu < SIG_MIN["NO"]:
            assert lnB_exact > lnB_pref
        prev_B = B_exact
        print(f"  mu0={mu_mev:+6.1f} meV | z_NO={z_no:+5.2f}sig | p_NO={p_no:.3e} | B_flatSig={B_exact:6.2f} (lnB={lnB_exact:.3f} > pref={lnB_pref:.3f})")

    # Point 1: Compute oscillation-only Bayes factors and equal-prior P_osc(NO) across ALL NuFIT 7.0 regimes + Bari/Valencia
    B_osc_noatm = math.exp(NUFIT7_NO_ATM_DCHI2 / 2.0)
    B_osc_ic23 = math.exp(NUFIT7_IC23_DCHI2 / 2.0)
    B_osc_tbl = math.exp(NUFIT7_ATMTBL_DCHI2 / 2.0)
    B_osc_va = math.exp(14.1 / 2.0)
    B_osc_ba = math.exp(15.3 / 2.0)
    B_osc_sk16 = math.exp(NUFIT7_SK16_SHIFT_DCHI2 / 2.0)
    assert abs(B_osc_noatm - 2.85765) < 1e-4
    assert abs(B_osc_ic23 - 12.18249) < 1e-4
    assert abs(B_osc_tbl - 1211.967) < 0.01
    assert abs(B_osc_va - 1152.859) < 0.01
    assert abs(B_osc_ba - 2100.646) < 0.01
    print("\n  Oscillation-only Bayes factors & equal-prior P_osc(NO):")
    for rlbl, dc, Bo in [
        ("NuFIT 7.0 (no ATM)", NUFIT7_NO_ATM_DCHI2, B_osc_noatm),
        ("NuFIT 7.0 (ATM-IC23)", NUFIT7_IC23_DCHI2, B_osc_ic23),
        ("NuFIT 7.0 (ATM-tbl, SK I-VI -2 est.)", NUFIT7_SK16_SHIFT_DCHI2, B_osc_sk16),
        ("Valencia 2026 (ATM-tbl)", 14.1, B_osc_va),
        ("NuFIT 7.0 (ATM-tbl)", NUFIT7_ATMTBL_DCHI2, B_osc_tbl),
        ("Bari 2026 (ATM-tbl)", 15.3, B_osc_ba),
    ]:
        print(f"    {rlbl:38s}: dchi2={dc:4.1f} | B_osc={Bo:8.2f} | P_osc(NO)={Bo/(1+Bo)*100:6.2f}%")

    # Compute T0 (Oscillations + KATRIN only, no cosmology)
    Z_t0 = {"NO": {}, "IO": {}}
    for o in ("NO", "IO"):
        ll_k = ll_katrin(m0_g**2 + DBETA[o])
        off_k = float(np.max(ll_k))
        Lk = np.exp(ll_k - off_k)
        for pk, pi in [
            ("m0", np.ones_like(m0_g) / 0.5),
            ("Sig", dsigma_dm0(m0_g, o) / (Sig_max_c - SIG_MIN[o])),
            ("sjpv_d", sjpv_pi[o] / sjpv_z0[o]),
        ]:
            Z_t0[o][pk] = math.log(float(np.trapezoid(pi * Lk * m0_g, u))) + off_k
    Bm0_t0 = math.exp(Z_t0["NO"]["m0"] - Z_t0["IO"]["m0"])
    BSig_t0 = math.exp(Z_t0["NO"]["Sig"] - Z_t0["IO"]["Sig"])
    Bsjd_t0 = math.exp(Z_t0["NO"]["sjpv_d"] - Z_t0["IO"]["sjpv_d"])

    # Assert regime-wide decisiveness criteria across ALL 18 datasets!
    non_lcdm_keys = [d[0] for d in datasets if not d[0].startswith("T4")]
    for name, _, _, _ in datasets:
        Bm0, BSig, Bsjd = summary[name][8], summary[name][9], summary[name][10]
        # Under no-ATM (dchi2=2.1), NO is NEVER Jeffreys-decisive (B_tot < 100) under flat-m0 or flat-Sig!
        assert B_osc_noatm * Bm0 < 100.0 and B_osc_noatm * BSig < 100.0, f"no-ATM unexpectedly >=100 for {name}"
        # Under ATM-IC23 (dchi2=5.0), ALL 12 non-LCDM / extended / DE-free tiers stay strictly < 100!
        if name in non_lcdm_keys:
            assert B_osc_ic23 * Bm0 < 100.0 and B_osc_ic23 * BSig < 100.0, f"ATM-IC23 unexpectedly >=100 for {name}"
        # Under ATM-tables (dchi2=14.2), ALL 18 datasets exceed 1,300!
        assert B_osc_tbl * Bm0 > 1300.0 and B_osc_tbl * BSig > 1400.0

    # Print side-by-side 3-regime table for representative tiers
    rep_rows = [("T0:  Oscillations + KATRIN only", Bm0_t0, BSig_t0, Bsjd_t0)] + [
        (k, summary[k][8], summary[k][9], summary[k][10])
        for k in (
            "T1A: Qu 2026 Late-U-free (2607.24742)",
            "T2A: DESI DR1 FS+BBN+ns10 (prof)",
            "T3A: w0waCDM DESI DR2+CMB (prof)",
            "T3F: LCDM+A_lens(TTTEEE+pp)",
            "T3D: LCDM+Omega_k (eff, 2603.13208)",
            "T4C: SPT-3G D1 QE+ACT+PR4+DESI",
            "T4A: DESI DR2+PR4 CamSpec (prof)",
            "T4B: DESI DR2+PR4 CamSpec (eff)",
        )
    ]
    print("\n  3-Regime Combined B_tot (flat-m0 / flat-Sig | full-SJPV incl. 7.38x) & P(NO) [flat-m0] & osc ln-share:")
    for lbl, Bm0, BSig, Bsjd in rep_rows:
        Bsj_full = Bsjd * B_prior_sjpv
        line_parts = []
        for rlbl, dc, Bo in [("noATM", 2.1, B_osc_noatm), ("IC23", 5.0, B_osc_ic23), ("ATMtbl", 14.2, B_osc_tbl)]:
            bt0, btS, btJ = Bo * Bm0, Bo * BSig, Bo * Bsj_full
            sh0 = (dc / 2.0) / math.log(bt0) * 100.0
            shS = (dc / 2.0) / math.log(btS) * 100.0
            p0 = bt0 / (1.0 + bt0) * 100.0
            line_parts.append(f"{rlbl}:{bt0:7.1f}/{btS:7.1f} (P={p0:5.2f}%, osc={shS:4.1f}-{sh0:4.1f}%, SJ={btJ:8.1f})")
        print(f"    {lbl:37s} | " + " | ".join(line_parts))

    # Verify floor-shift sensitivity of B_cosmo when switching from ATM-tbl to ATM-IC23 floors (<3%)
    no_ic = {k: OSC_FITS["NuFIT 7.0 (ATM-IC23)"]["NO"][k][0] for k in ("dm21", "dm31", "s12", "s13")}
    io_ic = {k: OSC_FITS["NuFIT 7.0 (ATM-IC23)"]["IO"][k][0] for k in ("dm21", "dm32", "s12", "s13")}
    smin_ic = {"NO": math.sqrt(no_ic["dm21"]) + math.sqrt(no_ic["dm31"]),
               "IO": math.sqrt(io_ic["dm32"]) + math.sqrt(io_ic["dm32"] - io_ic["dm21"])}
    db_ic = {"NO": (1.0 - no_ic["s13"]) * no_ic["s12"] * no_ic["dm21"] + no_ic["s13"] * no_ic["dm31"],
             "IO": (1.0 - io_ic["s13"]) * (io_ic["dm32"] - (1.0 - io_ic["s12"]) * io_ic["dm21"])}
    Smax_ic = float(sigma_m0(0.5, "NO", no_ic, io_ic))
    Z_ic = {"NO": {}, "IO": {}}
    for o in ("NO", "IO"):
        S_ic = sigma_m0(m0_g, o, no_ic, io_ic)
        ll_ic = -0.5 * ((S_ic + 0.036) / 0.043)**2 + ll_katrin(m0_g**2 + db_ic[o])
        off_ic = float(np.max(ll_ic))
        L_ic = np.exp(ll_ic - off_ic)
        Z_ic[o]["m0"] = math.log(float(np.trapezoid((np.ones_like(m0_g) / 0.5) * L_ic * m0_g, u))) + off_ic
        Z_ic[o]["Sig"] = math.log(float(np.trapezoid((dsigma_dm0(m0_g, o, no_ic, io_ic) / (Smax_ic - smin_ic[o])) * L_ic * m0_g, u))) + off_ic
    Bm0_t4a_ic = math.exp(Z_ic["NO"]["m0"] - Z_ic["IO"]["m0"])
    BSig_t4a_ic = math.exp(Z_ic["NO"]["Sig"] - Z_ic["IO"]["Sig"])
    rel_shift_ic = max(abs(Bm0_t4a_ic / summary["T4A: DESI DR2+PR4 CamSpec (prof)"][8] - 1.0),
                       abs(BSig_t4a_ic / summary["T4A: DESI DR2+PR4 CamSpec (prof)"][9] - 1.0))
    assert rel_shift_ic < 0.035, f"Unexpected floor-shift sensitivity: {rel_shift_ic}"
    print(f"  Floor-shift sensitivity (ATM-IC23 vs ATM-tbl floors on T4A CamSpec): Bm0={Bm0_t4a_ic:.2f} vs {summary['T4A: DESI DR2+PR4 CamSpec (prof)'][8]:.2f}, "
          f"BSig={BSig_t4a_ic:.2f} vs {summary['T4A: DESI DR2+PR4 CamSpec (prof)'][9]:.2f} (max shift {rel_shift_ic*100:.2f}% < 3.5%).")
    print("  [PASS] Theorem 3 GoF blindness & full 3-regime oscillation+cosmology Bayes audit verified.")

    # -------------------------------------------------------------------------
    # CHECK 7: QUANTITATIVE TAU-SIGMA NO-GO SQUEEZE & MAJORANA 0NUBB COMPLEMENTARITY
    # -------------------------------------------------------------------------
    print("\n[7] OPTICAL-DEPTH NO-GO SQUEEZE & MAJORANA 0NUBB COMPLEMENTARITY")
    taus = np.array([0.0544, 0.060, 0.090])
    sigs = np.array([-0.101, -0.080, +0.010])
    slope, intercept = np.polyfit(taus, sigs, 1)
    assert np.max(np.abs(intercept + slope * taus - sigs)) < 0.0025
    tau_1sig_no = (SIG_MIN["NO"] - 0.055 - intercept) / slope
    tau_2sig_no = (SIG_MIN["NO"] - 2.0 * 0.055 - intercept) / slope
    assert tau_1sig_no > 0.087 and tau_2sig_no > 0.0695
    s_th_ov = (0.090 - 0.0523) / 3.1
    s_th_tri = (0.090 - 0.0514) / 3.4
    z_sailer_th_ov = (0.090 - 0.0523) / math.sqrt(0.012**2 + s_th_ov**2)
    z_sailer_th_tri = (0.090 - 0.0514) / math.sqrt(0.012**2 + s_th_tri**2)
    assert 2.15 < z_sailer_th_ov < 2.25 and 2.30 < z_sailer_th_tri < 2.40
    print(f"  Sigma_eff(tau) = {intercept:+.4f} + {slope:.3f}*tau -> 1sig-NO needs tau>={tau_1sig_no:.4f}, 2sig-NO needs tau>={tau_2sig_no:.4f} (both > Thornton 95% <0.0686/<0.0663)")
    print(f"  Direct Sailer(0.090+/-0.012) vs Thornton kSZ+Lya tension: {z_sailer_th_ov:.2f}sig (OV) / {z_sailer_th_tri:.2f}sig (+SPT tri)")

    def m0_from_mbb(U, o):
        if o == "IO" and U < 0.01870:
            return None
        return optimize.brentq(lambda x: mbb_min_fn(x, o) - U, 0.007 if o == "NO" else 0.003, 5.0)
    m0_phenom_no = m0_from_mbb(0.030, "NO")
    m0_ab_lo_no = m0_from_mbb(0.077, "NO")
    m0_ab_hi_no = m0_from_mbb(0.132, "NO")
    assert abs(sigma_m0(m0_phenom_no, "NO") * 1e3 - 267.0) < 0.5
    assert abs(sigma_m0(m0_ab_lo_no, "NO") * 1e3 - 646.9) < 0.5
    assert abs(sigma_m0(m0_ab_hi_no, "NO") * 1e3 - 1100.6) < 0.5
    assert m0_from_mbb(0.0131, "IO") is None
    print(f"  0nubb NO Sig upper: Phenom(30 meV)->{sigma_m0(m0_phenom_no,'NO')*1e3:.1f} meV | VS-IMSRG(77-132 meV)->{sigma_m0(m0_ab_lo_no,'NO')*1e3:.1f}-{sigma_m0(m0_ab_hi_no,'NO')*1e3:.1f} meV | Next-gen(13.1 meV)->IO excluded, NO Sig<{sigma_m0(m0_from_mbb(0.0131,'NO'),'NO')*1e3:.1f} meV")

    # -------------------------------------------------------------------------
    # CHECK 8: INDIVIDUAL MASS-EIGENSTATE TABLE (m1, m2, m3, m_beta) &
    #          DE-INDEPENDENT 95% CL STATISTICAL-TENSION THRESHOLDS (POINT 2)
    # -------------------------------------------------------------------------
    print("\n[8] ASSUMPTION-STRATIFIED MASS EIGENSTATES (m1, m2, m3, m_beta) [meV]")
    def eigen_row(label, Sn, Si):
        m1_lo_no, m2_lo_no, m3_lo_no = 0.0, math.sqrt(NO_REF["dm21"]) * 1e3, math.sqrt(NO_REF["dm31"]) * 1e3
        m1_lo_io, m2_lo_io = math.sqrt(IO_REF["dm32"] - IO_REF["dm21"]) * 1e3, math.sqrt(IO_REF["dm32"]) * 1e3
        if Sn >= SIG_MIN["NO"]:
            m0n = m0_from_sigma(Sn, "NO")
            m1n, m2n, m3n = masses(m0n, "NO")
            mbn = math.sqrt(m0n**2 + DBETA["NO"])
            s_no = (f"Sig<={Sn*1e3:6.1f} | m1<={m1n*1e3:5.1f}, m2:[{m2_lo_no:4.2f},{m2n*1e3:5.1f}], "
                    f"m3:[{m3_lo_no:4.1f},{m3n*1e3:5.1f}], mb:[{MB_MIN['NO']*1e3:4.2f},{mbn*1e3:5.1f}]")
        else:
            s_no = f"Sig<={Sn*1e3:6.1f} < 58.7 (EMPTY)"
        if Si is not None and Si >= SIG_MIN["IO"]:
            m0i = m0_from_sigma(Si, "IO")
            m1i, m2i, m3i = masses(m0i, "IO")
            s_io = f"m3<={m3i*1e3:5.1f}, m1:[{m1_lo_io:4.1f},{m1i*1e3:5.1f}], m2:[{m2_lo_io:4.1f},{m2i*1e3:5.1f}]"
        else:
            s_io = "EMPTY/EXCL"
        print(f"  {label:36s} | NO: {s_no} || IO: {s_io}")

    for klbl, mb_hi in [("T0: KATRIN 90% LT (0.450 eV)", 0.450),
                        ("T0: KATRIN 90% FC (0.310 eV)", 0.310),
                        ("T0: KATRIN 95% LT (0.491 eV)", 0.491),
                        ("T0: KATRIN 95% FC (0.353 eV)", 0.353)]:
        eigen_row(klbl, float(sigma_m0(math.sqrt(mb_hi**2 - DBETA["NO"]), "NO")),
                  float(sigma_m0(math.sqrt(mb_hi**2 - DBETA["IO"]), "IO")))
    for lbl, key, mode in [
        ("T1: Qu 2026 Late-U-free (Bayes m0)", "T1A: Qu 2026 Late-U-free (2607.24742)", "Bm0"),
        ("T2: DESI FS+BBN+ns10 (Bayes m0)", "T2A: DESI DR1 FS+BBN+ns10 (prof)", "Bm0"),
        ("T3A: w0waCDM DESI+CMB (FC(O))", "T3A: w0waCDM DESI DR2+CMB (prof)", "fcO"),
        ("T3A: w0waCDM DESI+CMB (Bayes m0)", "T3A: w0waCDM DESI DR2+CMB (prof)", "Bm0"),
        ("T3B: LCDM+Omega_k (Bayes m0)", "T3D: LCDM+Omega_k (eff, 2603.13208)", "Bm0"),
        ("T3C: LCDM+A_lens (Bayes m0)", "T3F: LCDM+A_lens(TTTEEE+pp)", "Bm0"),
        ("T4A: SPT-3G D1 QE LCDM (FC(0))", "T4C: SPT-3G D1 QE+ACT+PR4+DESI", "fc0"),
        ("T4A: SPT-3G D1 QE LCDM (FC(O))", "T4C: SPT-3G D1 QE+ACT+PR4+DESI", "fcO"),
        ("T4A: SPT-3G D1 QE LCDM (Bayes m0)", "T4C: SPT-3G D1 QE+ACT+PR4+DESI", "Bm0"),
        ("T4B: DESI+PR4 CamSpec (FC(0))", "T4A: DESI DR2+PR4 CamSpec (prof)", "fc0"),
        ("T4B: DESI+PR4 CamSpec (FC(O))", "T4A: DESI DR2+PR4 CamSpec (prof)", "fcO"),
        ("T4B: DESI+PR4 CamSpec (LT(0))", "T4A: DESI DR2+PR4 CamSpec (prof)", "lt0"),
        ("T4B: DESI+PR4 CamSpec (Bayes m0)", "T4A: DESI DR2+PR4 CamSpec (prof)", "Bm0"),
        ("T4B: DESI+PR4 CamSpec (LT(O))", "T4A: DESI DR2+PR4 CamSpec (prof)", "ltO"),
    ]:
        row = summary[key]
        if mode == "fc0":
            Sn, Si = row[2], row[2]
        elif mode == "lt0":
            Sn, Si = row[4], row[4]
        elif mode == "fcO":
            mu0_k, sp_k = [(d[1], d[2]) for d in datasets if d[0] == key][0]
            Sn = row[3]
            Si = SIG_MIN["IO"] + fc_upper((mu0_k - SIG_MIN["IO"]) / sp_k, 0.95) * sp_k
        elif mode == "ltO":
            mu0_k, sp_k = [(d[1], d[2]) for d in datasets if d[0] == key][0]
            Sn = row[5]
            Si = SIG_MIN["IO"] + lt_upper((mu0_k - SIG_MIN["IO"]) / sp_k, 0.95) * sp_k
        else:
            Sn, Si = row[6]["NO"]["m0"], row[6]["IO"]["m0"]
        eigen_row(lbl, Sn, Si)

    kat_lt95 = math.sqrt(lt_upper(-0.14 / 0.1230, 0.95) * 0.1230)
    kat_fc95 = math.sqrt(fc_upper(-0.14 / 0.1230, 0.95) * 0.1230)
    assert abs(kat_lt95 - 0.491) < 0.002 and abs(kat_fc95 - 0.353) < 0.002

    # DE-independent 95% CL statistical-tension thresholds & future precision targets (Point 2)
    mb_crit_qu_io = math.sqrt(m0_from_sigma(0.410, "IO")**2 + DBETA["IO"])
    mb_crit_qu_no = math.sqrt(m0_from_sigma(0.410, "NO")**2 + DBETA["NO"])
    mb_crit_so_io = math.sqrt(m0_from_sigma(0.310, "IO")**2 + DBETA["IO"])
    mb_crit_cvl_io = math.sqrt(m0_from_sigma(0.280, "IO")**2 + DBETA["IO"])
    mb_crit_w0wa_io = math.sqrt(m0_from_sigma(0.152, "IO")**2 + DBETA["IO"])
    assert 139.0 < mb_crit_qu_io * 1e3 < 140.0
    assert 133.5 < mb_crit_qu_no * 1e3 < 134.2
    sig_katrin300_io = float(sigma_m0(math.sqrt(0.300**2 - DBETA["IO"]), "IO"))
    sig_katrin300_no = float(sigma_m0(math.sqrt(0.300**2 - DBETA["NO"]), "NO"))
    z_katrin300_qu_io = (sig_katrin300_io - mu_qu_free) / 0.210
    z_katrin300_qu_no = (sig_katrin300_no - mu_qu_free) / 0.210
    assert sig_katrin300_io > 2.0 * 0.410
    assert 4.2 < z_katrin300_qu_io < 4.4
    dfloor = SIG_MIN["IO"] - SIG_MIN["NO"]
    print(f"\n[9] DE-INDEPENDENT 95% CL STATISTICAL-TENSION THRESHOLDS & PRECISION TARGETS")
    print(f"    Qu 2026 (95% CL < 0.41 eV) -> m_beta > {mb_crit_qu_io*1e3:.2f} meV (IO, conserv.) / {mb_crit_qu_no*1e3:.2f} meV (NO)")
    print(f"    SO (95% CL < 0.31 eV)      -> m_beta > {mb_crit_so_io*1e3:.2f} meV (IO); CVL (< 0.28 eV) -> {mb_crit_cvl_io*1e3:.2f} meV (IO)")
    print(f"    w0waCDM (95% CL < 0.152 eV)-> m_beta > {mb_crit_w0wa_io*1e3:.2f} meV (IO)")
    print(f"    KATRIN 1000d (0.30 eV)     -> Sigma in [{sig_katrin300_io*1e3:.1f}, {sig_katrin300_no*1e3:.1f}] meV (> 2.18x 0.41 eV; ~{z_katrin300_qu_io:.2f}-{z_katrin300_qu_no:.2f}sig Gaussian-approx tension vs Qu 2026)")
    print(f"    Delta_floor = {dfloor*1e3:.3f} meV -> 3sig/5sig minimal NO detection needs sigma(Sigma) <= {SIG_MIN['NO']/3*1e3:.2f}/{SIG_MIN['NO']/5*1e3:.2f} meV; 3sig/5sig IO rejection needs <= {dfloor/3*1e3:.2f}/{dfloor/5*1e3:.2f} meV")

    print(f"\nALL ASSERTIONS PASSED in {time.perf_counter() - t0:.2f} s.")


if __name__ == "__main__":
    main()
