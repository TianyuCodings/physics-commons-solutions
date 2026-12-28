#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-001152 (PC-1152):
"Physical causes of solar grand minima and recoveries"

Dependencies: Python 3 standard library, numpy, scipy only.
100% offline: all empirical datasets are embedded verbatim from opened published sources.
Deterministic RNG seeds; expected runtime ~25-45 s.
"""

import base64
import json
import math
import time
import zlib
import numpy as np
from scipy import integrate, optimize, special, stats

# =============================================================================
# EMBEDDED EMPIRICAL DATA (VERBATIM FROM PUBLISHED SOURCES)
# =============================================================================

# 1. Usoskin, Solanki & Kovaltsov (2007, A&A 471, 301, arXiv:0706.0385), Table 1:
#    27 Holocene grand minima in SN-L (11.4 kyr, ~9500 BC to 1900 AD): (center_yr, duration_yr)
USOSKIN_2007_GMS = [
    (1680, 80), (1470, 160), (1305, 70), (1040, 60), (685, 70),
    (-360, 60), (-765, 90), (-1390, 40), (-2860, 60), (-3335, 70),
    (-3500, 40), (-3625, 50), (-3940, 60), (-4225, 30), (-4325, 50),
    (-5260, 140), (-5460, 60), (-5620, 40), (-5710, 20), (-5985, 30),
    (-6215, 30), (-6400, 80), (-7035, 50), (-7305, 30), (-7515, 150),
    (-8215, 110), (-9165, 150),
]

# 2. Usoskin et al. (2016, A&A 587, A150, arXiv:1602.02483), Table 1:
#    20 multi-proxy (14C + 10Be) grand minima (8.64 kyr, ~6755 BC to 1885 AD): (center_yr, duration_yr)
USOSKIN_2016_GMS = [
    (1680, 80), (1470, 160), (1310, 80), (1030, 80), (690, 80),
    (-360, 80), (-750, 120), (-1385, 70), (-2450, 40), (-2855, 90),
    (-3325, 90), (-3495, 50), (-3620, 50), (-4220, 30), (-4315, 50),
    (-5195, 50), (-5300, 50), (-5460, 40), (-5610, 40), (-6385, 130),
]

# 3. Usoskin et al. (2021, A&A 649, A141, arXiv:2103.15112), Table 1:
#    All 85 annual-14C solar cycles (971-1900 AD): (n, Ymin, Ymax, <SN>, err, T_yr, q, is_deep_GM)
USOSKIN_2021_CYCLES = [
    (1, 976, 981, 88, 59, 12, 4, 0), (2, 988, 992, 77, 39, 9, 3, 0), (3, 997, 1002, 82, 40, 11, 5, 0), (4, 1008, 1013, 33, 33, 12, 5, 0), (5, 1020, 1026, 10, 26, 10, 5, 0),
    (6, 1030, 1035, 3, 23, 10, 3, 0), (7, 1040, 1045, 5, 16, 8, 1, 0), (8, 1048, 1053, 33, 29, 9, 2, 0), (9, 1057, 1063, 12, 26, 8, 2, 0), (10, 1065, 1070, 35, 33, 9, 4, 0),
    (11, 1074, 1080, 62, 41, 9, 0, 0), (12, 1083, 1087, 55, 39, 10, 0, 0), (13, 1093, 1099, 64, 46, 16, 0, 0), (14, 1109, 1119, 54, 34, 16, 1, 0), (15, 1125, 1137, 115, 59, 17, 1, 0),
    (16, 1142, 1148, 46, 45, 11, 5, 0), (17, 1153, 1158, 14, 28, 10, 5, 0), (18, 1163, 1169, 49, 42, 13, 4, 0), (19, 1176, 1184, 49, 45, 12, 3, 0), (20, 1188, 1193, 106, 59, 11, 4, 0),
    (21, 1199, 1205, 54, 38, 11, 5, 0), (22, 1210, 1214, 28, 36, 9, 3, 0), (23, 1219, 1225, 10, 26, 13, 2, 0), (24, 1232, 1237, 68, 55, 9, 4, 0), (25, 1241, 1246, 58, 47, 10, 4, 0),
    (26, 1251, 1256, 46, 49, 11, 3, 0), (27, 1262, 1271, 24, 39, 13, 1, 0), (28, 1275, 1279, 20, 40, 12, 2, 0), (29, 1287, 1291, 17, 39, 10, 3, 0), (30, 1297, 1301, -5, 22, 10, 0, 1),
    (31, 1307, 1313, 7, 21, 11, 0, 1), (32, 1318, 1320, -7, 20, 8, 0, 1), (33, 1326, 1334, 7, 22, 14, 0, 1), (34, 1340, 1344, 16, 37, 11, 0, 0), (35, 1351, 1357, 108, 77, 12, 3, 0),
    (36, 1363, 1369, 114, 65, 12, 3, 0), (37, 1375, 1381, 35, 39, 11, 4, 0), (38, 1386, 1391, -4, 21, 9, 2, 0), (39, 1395, 1400, 8, 24, 10, 2, 0), (40, 1405, 1418, 7, 23, 17, 0, 1),
    (41, 1422, 1435, -3, 24, 10, 0, 1), (42, 1432, 1436, -5, 26, 10, 0, 1), (43, 1442, 1453, -9, 25, 15, 0, 1), (44, 1457, 1468, -5, 22, 8, 0, 1), (45, 1465, 1469, -8, 21, 9, 0, 1),
    (46, 1474, 1478, 0, 20, 15, 0, 1), (47, 1489, 1494, 3, 20, 10, 0, 1), (48, 1499, 1504, -1, 22, 11, 0, 1), (49, 1510, 1514, 0, 20, 15, 0, 1), (50, 1525, 1529, -6, 20, 8, 0, 1),
    (51, 1533, 1536, 5, 23, 9, 1, 0), (52, 1542, 1545, 11, 25, 10, 2, 0), (53, 1552, 1555, 21, 28, 13, 2, 0), (54, 1565, 1570, 9, 26, 9, 1, 0), (55, 1574, 1578, 44, 37, 10, 2, 0),
    (56, 1584, 1591, 34, 41, 11, 4, 0), (57, 1595, 1601, 62, 46, 14, 4, 0), (58, 1609, 1615, 14, 32, 11, 4, 0), (59, 1620, 1626, 13, 28, 12, 4, 0), (60, 1632, 1638, 1, 23, 9, 0, 0),
    (61, 1641, 1646, 6, 22, 9, 0, 1), (62, 1650, 1655, -1, 22, 8, 0, 1), (63, 1658, 1663, -2, 21, 10, 0, 1), (64, 1668, 1673, -6, 21, 10, 0, 1), (65, 1678, 1682, 13, 23, 8, 0, 1),
    (66, 1686, 1691, -7, 24, 10, 0, 1), (67, 1696, 1701, -4, 21, 13, 0, 1), (68, 1709, 1715, -9, 19, 8, 0, 1), (69, 1717, 1723, 35, 36, 16, 0, 0), (70, 1733, 1739, 71, 47, 12, 4, 0),
    (71, 1745, 1749, 6, 25, 9, 1, 0), (72, 1754, 1759, 64, 48, 9, 4, 0), (73, 1763, 1766, 51, 43, 9, 2, 0), (74, 1772, 1778, 134, 54, 11, 3, 0), (75, 1783, 1789, 115, 55, 12, 2, 0),
    (76, 1795, 1801, 14, 27, 11, 4, 0), (77, 1806, 1815, 5, 28, 14, 2, 0), (78, 1820, 1825, 37, 44, 9, 4, 0), (79, 1829, 1833, 114, 57, 10, 4, 0), (80, 1839, 1844, 54, 40, 8, 2, 0),
    (81, 1847, 1852, 72, 47, 9, 4, 0), (82, 1856, 1861, 91, 50, 9, 4, 0), (83, 1865, 1872, 73, 42, 13, 3, 0), (84, 1878, 1883, 24, 29, 10, 3, 0), (85, 1888, 1894, 23, 32, 12, 4, 0),
]

# 4. Usoskin et al. (2014, A&A 562, L10, arXiv:1402.4720), NOAA NCEI usoskin2014solar.txt:
#    310 decadal points (-1145 to +1945 AD): [year, SN, SN_lo95, SN_hi95, phi_MV, phi_lo95, phi_hi95]
U14_B64 = (
    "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"
)

# 5. Solanki et al. (2004, Nature 431, 1084), NOAA NCEI solanki2004-ssn.txt:
#    1136 decadal points (-9455 to +1895 AD): [year, SN, SN_1sigma]
SOL04_B64 = (
    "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"
    "rSXj+VGtlet9WIwO6/9WTv1J+53//e//AWICMOs="
)

# 6. Steinhilber et al. (2012, PNAS 109, 5967), NOAA NCEI steinhilber2012-noaa.txt:
#    429 points at 22-yr cadence (age_calBP -27 to 9389): [age_calBP, phi_MV, phi_err]
ST12_B64 = (
    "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"
)


def unpack_b64(b64_str):
    return np.array(json.loads(zlib.decompress(base64.b64decode(b64_str)).decode("utf-8")), dtype=float)


# =============================================================================
# SHARED HELPER FUNCTIONS
# =============================================================================

def gmm2_lrt(x, n_iter=60):
    """Fit 2-component Gaussian mixture by EM; return (2*dlnL, Ashman_D, dBIC, params)."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    ll1 = float(np.sum(stats.norm.logpdf(x, np.mean(x), np.std(x, ddof=0) + 1e-12)))
    best_ll2 = ll1
    best_params = None
    q20, q50, q80 = np.percentile(x, [20, 50, 80])
    sd = float(np.std(x)) + 1e-9
    inits = [
        (q20, q80, 0.20),
        (q20, q50, 0.25),
        (float(np.min(x) + 0.15 * (np.max(x) - np.min(x))), q80, 0.20),
    ]
    for m1_0, m2_0, w1_0 in inits:
        m1, m2, s1, s2, w1 = m1_0, m2_0, 0.5 * sd, 0.6 * sd, w1_0
        for _ in range(n_iter):
            p1 = w1 * np.exp(-0.5 * ((x - m1) / s1) ** 2) / (s1 * math.sqrt(2.0 * math.pi))
            p2 = (1.0 - w1) * np.exp(-0.5 * ((x - m2) / s2) ** 2) / (s2 * math.sqrt(2.0 * math.pi))
            tot = p1 + p2 + 1e-300
            r1 = p1 / tot
            r2 = 1.0 - r1
            n1, n2 = float(np.sum(r1)), float(np.sum(r2))
            if n1 < 5.0 or n2 < 5.0:
                break
            w1 = n1 / n
            m1 = float(np.sum(r1 * x) / n1)
            m2 = float(np.sum(r2 * x) / n2)
            s1 = max(float(np.sqrt(np.sum(r1 * (x - m1) ** 2) / n1)), 0.05 * sd)
            s2 = max(float(np.sqrt(np.sum(r2 * (x - m2) ** 2) / n2)), 0.05 * sd)
        p1 = w1 * np.exp(-0.5 * ((x - m1) / s1) ** 2) / (s1 * math.sqrt(2.0 * math.pi))
        p2 = (1.0 - w1) * np.exp(-0.5 * ((x - m2) / s2) ** 2) / (s2 * math.sqrt(2.0 * math.pi))
        ll2 = float(np.sum(np.log(p1 + p2 + 1e-300)))
        if ll2 > best_ll2:
            best_ll2 = ll2
            if m1 > m2:
                m1, m2, s1, s2, w1 = m2, m1, s2, s1, 1.0 - w1
            best_params = (w1, m1, s1, m2, s2)
    lrt = 2.0 * max(0.0, best_ll2 - ll1)
    dbic = lrt - 3.0 * math.log(n)
    if best_params is not None:
        w1, m1, s1, m2, s2 = best_params
        ashman_d = math.sqrt(2.0) * abs(m2 - m1) / math.sqrt(s1 ** 2 + s2 ** 2)
    else:
        ashman_d = 0.0
    return lrt, ashman_d, dbic, best_params


def kde_modes(x):
    """Find interior modes and valley of Gaussian KDE (Scott rule)."""
    kde = stats.gaussian_kde(x, bw_method="scott")
    grid = np.linspace(np.min(x), np.max(x), 1000)
    y = kde(grid)
    peaks = [float(grid[i]) for i in range(1, len(grid) - 1) if y[i] > y[i - 1] and y[i] > y[i + 1]]
    valleys = [float(grid[i]) for i in range(1, len(grid) - 1) if y[i] < y[i - 1] and y[i] < y[i + 1]]
    return peaks, valleys


def gleissberg_filter(x):
    """1-2-2-2-1 Gleissberg low-pass filter used in Usoskin+2007."""
    k = np.array([1.0, 2.0, 2.0, 2.0, 1.0]) / 8.0
    return np.convolve(x, k, mode="valid")


def extract_gm_events(x, dt, thresh, min_steps):
    below = x < thresh
    ev = []
    i = 0
    n = len(x)
    while i < n:
        if below[i]:
            j = i
            while j < n and below[j]:
                j += 1
            if (j - i) >= min_steps:
                ev.append((i, j))
            i = j
        else:
            i += 1
    durs = np.array([(j - i) * dt for i, j in ev], dtype=float)
    gaps = np.array([(ev[k + 1][0] - ev[k][1]) * dt for k in range(len(ev) - 1)], dtype=float)
    occ = float(np.sum(durs) / (n * dt)) if len(durs) else 0.0
    return ev, durs, gaps, occ


def ar1_noise(n_rep, n_pts, sd, rho, rng):
    z = rng.standard_normal((n_rep, n_pts))
    e = np.empty_like(z)
    e[:, 0] = sd * z[:, 0]
    s_in = sd * math.sqrt(1.0 - rho ** 2)
    for j in range(1, n_pts):
        e[:, j] = rho * e[:, j - 1] + s_in * z[:, j]
    return e


def gg_skew(a, r):
    """Exact skewness of Y^r where Y ~ Gamma(a, 1), computed via log-Gamma ratios."""
    u2 = math.exp(special.gammaln(a + 2.0 * r) + special.gammaln(a) - 2.0 * special.gammaln(a + r))
    u3 = math.exp(special.gammaln(a + 3.0 * r) + 2.0 * special.gammaln(a) - 3.0 * special.gammaln(a + r))
    v = u2 - 1.0
    return (u3 - 3.0 * u2 + 2.0) / (v ** 1.5)


def mixture2_exact_skew(w1, m1, s1, m2, s2):
    """Exact skewness identity for a 2-component Gaussian mixture."""
    w2 = 1.0 - w1
    mu = w1 * m1 + w2 * m2
    var = w1 * (s1 ** 2 + (m1 - mu) ** 2) + w2 * (s2 ** 2 + (m2 - mu) ** 2)
    dm = m2 - m1
    mu3 = w1 * w2 * (2.0 * w1 - 1.0) * (dm ** 3) + 3.0 * w1 * w2 * (s2 ** 2 - s1 ** 2) * dm
    return mu3 / (var ** 1.5)


# =============================================================================
# MAIN VERIFICATION PIPELINE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-001152 VERIFICATION SUITE: Solar Grand Minima & Recoveries")
    print("=" * 78)

    u14 = unpack_b64(U14_B64)
    sol04 = unpack_b64(SOL04_B64)
    st12_raw = unpack_b64(ST12_B64)
    st12 = st12_raw[np.argsort(-st12_raw[:, 0])]

    assert u14.shape == (310, 7)
    assert sol04.shape == (1136, 3)
    assert st12.shape == (429, 3)
    assert len(USOSKIN_2007_GMS) == 27
    assert len(USOSKIN_2016_GMS) == 20
    assert len(USOSKIN_2021_CYCLES) == 85

    u14_sn, u14_sn_lo, u14_sn_hi = u14[:, 1], u14[:, 2], u14[:, 3]
    u14_phi, u14_phi_lo, u14_phi_hi = u14[:, 4], u14[:, 5], u14[:, 6]
    sol_sn = sol04[:, 1]
    st_phi = st12[:, 1]

    # -------------------------------------------------------------------------
    # SECTION 1: EMPIRICAL HOLOCENE & ANNUAL-14C AUDIT
    # -------------------------------------------------------------------------
    print("\n--- SECTION 1: EMPIRICAL HOLOCENE & ANNUAL-14C AUDIT ---")

    sn_skew = float(stats.skew(u14_sn))
    sn_lrt, sn_D, sn_dbic, sn_gmm = gmm2_lrt(u14_sn)
    sn_peaks, sn_vals = kde_modes(u14_sn)
    phi_skew = float(stats.skew(u14_phi))
    phi_lrt, phi_D, phi_dbic, phi_gmm = gmm2_lrt(u14_phi)
    phi_peaks, phi_vals = kde_modes(u14_phi)
    st_skew = float(stats.skew(st_phi))
    st_lrt, st_D, st_dbic, _ = gmm2_lrt(st_phi)
    sol_skew = float(stats.skew(sol_sn))

    sn_mix_skew = mixture2_exact_skew(*sn_gmm)
    phi_mix_skew = mixture2_exact_skew(*phi_gmm)

    sn_sig = (u14_sn_hi - u14_sn_lo) / (2.0 * 1.96)
    phi_sig = (u14_phi_hi - u14_phi_lo) / (2.0 * 1.96)
    rng_ep = np.random.default_rng(202601)
    n_mc_ep = 2000
    sn_ep_w = u14_sn[None, :] + sn_sig[None, :] * rng_ep.standard_normal((n_mc_ep, len(u14_sn)))
    phi_ep_w = u14_phi[None, :] + phi_sig[None, :] * rng_ep.standard_normal((n_mc_ep, len(u14_phi)))
    sn_ep_ar = u14_sn[None, :] + sn_sig[None, :] * ar1_noise(n_mc_ep, len(u14_sn), 1.0, 0.85, rng_ep)
    phi_ep_ar = u14_phi[None, :] + phi_sig[None, :] * ar1_noise(n_mc_ep, len(u14_phi), 1.0, 0.85, rng_ep)
    p_sn_neg_w = float(np.mean(stats.skew(sn_ep_w, axis=1) < 0))
    p_sn_neg_ar = float(np.mean(stats.skew(sn_ep_ar, axis=1) < 0))
    p_phi_neg_w = float(np.mean(stats.skew(phi_ep_w, axis=1) < 0))
    p_phi_neg_ar = float(np.mean(stats.skew(phi_ep_ar, axis=1) < 0))

    print(f"[1A] Usoskin+2014 SN (N=310): mean={np.mean(u14_sn):.2f}, sd={np.std(u14_sn):.2f}, "
          f"CV={np.std(u14_sn)/np.mean(u14_sn):.3f}, skew={sn_skew:.3f} (2-mix id={sn_mix_skew:.3f})")
    print(f"     2-GMM: w1={sn_gmm[0]:.3f} ({sn_gmm[1]:.1f}+/-{sn_gmm[2]:.1f}), w2={1-sn_gmm[0]:.3f} "
          f"({sn_gmm[3]:.1f}+/-{sn_gmm[4]:.1f}) | 2dlnL={sn_lrt:.2f}, D={sn_D:.2f}, dBIC={sn_dbic:.2f}")
    print(f"     Scott KDE peaks={[round(v,1) for v in sn_peaks]}, valley={[round(v,1) for v in sn_vals]} | "
          f"median 1sig={np.median(sn_sig):.2f} | P(skew<0): white={p_sn_neg_w:.3f}, AR1={p_sn_neg_ar:.3f}")
    print(f"[1A] Usoskin+2014 phi (N=310, continuous): mean={np.mean(u14_phi):.1f}, sd={np.std(u14_phi):.1f} MV, "
          f"skew={phi_skew:.3f} (2-mix id={phi_mix_skew:.3f})")
    print(f"     2-GMM: w1={phi_gmm[0]:.3f} ({phi_gmm[1]:.1f}+/-{phi_gmm[2]:.1f}), w2={1-phi_gmm[0]:.3f} "
          f"({phi_gmm[3]:.1f}+/-{phi_gmm[4]:.1f}) | 2dlnL={phi_lrt:.2f}, D={phi_D:.2f}, dBIC={phi_dbic:.2f}")
    print(f"     Scott KDE peaks={[round(v,1) for v in phi_peaks]}, valley={[round(v,1) for v in phi_vals]} | "
          f"median 1sig={np.median(phi_sig):.1f} MV | P(skew<0): white={p_phi_neg_w:.3f}, AR1={p_phi_neg_ar:.3f}")
    print(f"[1A] Steinhilber+2012 phi (N=429): skew={st_skew:.3f}, 2dlnL={st_lrt:.2f}, D={st_D:.2f} | "
          f"Solanki+2004 SN (Yang dipole drift): skew={sol_skew:+.3f}")

    assert sn_skew < -0.50 and sn_lrt > 50.0 and sn_D > 3.0 and sn_dbic > 30.0
    assert phi_skew < -0.40 and phi_lrt > 40.0 and phi_D > 3.0 and phi_dbic > 20.0
    assert len(sn_peaks) == 2 and len(phi_peaks) == 2
    assert p_sn_neg_ar > 0.98 and p_phi_neg_ar > 0.80

    # 1B / 1C: Dead-time resolution of waiting times, Hallstatt clustering, duration CV & 100-yr gap
    rng_wt = np.random.default_rng(202602)
    for label, cat, span_yr, d_min in [
        ("Usoskin+2007", USOSKIN_2007_GMS, 11400.0, 20.0),
        ("Usoskin+2016", USOSKIN_2016_GMS, 8640.0, 30.0),
    ]:
        cat_s = sorted(cat, key=lambda x: x[0])
        centers = np.array([c[0] for c in cat_s], dtype=float)
        durs = np.array([c[1] for c in cat_s], dtype=float)
        wt_cc = np.diff(centers)
        starts = centers - 0.5 * durs
        ends = centers + 0.5 * durs
        gaps = starts[1:] - ends[:-1]
        cv_cc = float(np.std(wt_cc) / np.mean(wt_cc))
        cv_gap = float(np.std(gaps) / np.mean(gaps))
        k_cc = float(stats.weibull_min.fit(wt_cc, floc=0)[0])
        k_gap = float(stats.weibull_min.fit(gaps, floc=0)[0])
        n_g = len(gaps)
        boot_k = np.array([stats.weibull_min.fit(rng_wt.exponential(1.0, n_g), floc=0)[0] for _ in range(1000)])
        p_weib_gap = float(np.mean(boot_k >= k_gap))
        ks_gap_p = float(stats.kstest(gaps / np.mean(gaps), "expon").pvalue)

        def rayleigh_z(ts, period):
            ph = 2.0 * math.pi * ts / period
            return float((np.sum(np.cos(ph)) ** 2 + np.sum(np.sin(ph)) ** 2) / len(ts))

        z_2400 = rayleigh_z(centers, 2400.0)
        p_2400 = math.exp(-z_2400)
        p_grid = np.linspace(500.0, 3500.0, 301)
        z_max_obs = max(rayleigh_z(centers, P) for P in p_grid)
        # Renewal-null Monte Carlo: randomly permute empirical durations & quiet gaps (preserves dead time & window)
        mc_z24, mc_zmax = [], []
        for _ in range(500):
            d_sh = rng_wt.permutation(durs)
            g_sh = rng_wt.permutation(gaps)
            pos = float(starts[0])
            c_mc = np.empty(len(d_sh))
            for idx_m in range(len(d_sh)):
                c_mc[idx_m] = pos + 0.5 * d_sh[idx_m]
                pos += d_sh[idx_m] + (g_sh[idx_m] if idx_m < len(g_sh) else 0.0)
            mc_z24.append(rayleigh_z(c_mc, 2400.0))
            mc_zmax.append(max(rayleigh_z(c_mc, P) for P in p_grid))
        p_2400_ren = float(np.mean(np.array(mc_z24) >= z_2400))
        p_lee = float(np.mean(np.array(mc_zmax) >= z_max_obs))

        cv_d = float(np.std(durs) / np.mean(durs))
        cv_d_shift = float(np.std(durs - d_min) / np.mean(durs - d_min))
        p_geom = 10.0 / (np.mean(durs) - d_min + 10.0)
        n_mc_d = 4000
        draws = d_min + 10.0 * (rng_wt.geometric(p_geom, size=(n_mc_d, len(durs))) - 1)
        cvs_mc = np.std(draws, axis=1) / np.mean(draws, axis=1)
        p_cvd = float(np.mean(cvs_mc <= cv_d))
        n_long_obs = int(np.sum(durs >= 110.0))
        empty_100 = (np.sum(draws == 100.0, axis=1) == 0) & (np.sum(draws >= 110.0, axis=1) >= n_long_obs)
        p_gap100 = float(np.mean(empty_100))

        print(f"[1B/1C] {label} (N={len(durs)}, occ={np.sum(durs)/span_yr:.3f}, rate={len(durs)/(span_yr/1000):.2f}/kyr):")
        print(f"        Center-to-center WT: mean={np.mean(wt_cc):.1f} yr, CV={cv_cc:.3f}, Weibull k={k_cc:.3f}")
        print(f"        End-to-start gaps:   mean={np.mean(gaps):.1f} yr, CV={cv_gap:.3f}, Weibull k={k_gap:.3f} (p={p_weib_gap:.2f}), KS-Exp p={ks_gap_p:.3f}")
        print(f"        Hallstatt Rayleigh:  Z(2400)={z_2400:.2f} (asymp p={p_2400:.3f}, renewal p={p_2400_ren:.3f}), max Z={z_max_obs:.2f} (renewal LEE p={p_lee:.3f})")
        print(f"        Durations: mean={np.mean(durs):.1f}+/-{np.std(durs):.1f} yr, CV_D={cv_d:.3f} (shifted CV={cv_d_shift:.3f}, geom p={p_cvd:.3f}), P(empty 100y & >={n_long_obs} long)={p_gap100:.3f}")

        assert 0.85 < cv_gap < 1.05 and ks_gap_p > 0.50 and p_lee > 0.05
        assert p_gap100 > 0.15

    # 1D: Onset vs recovery symmetry, duration independence & smoothing/thresholding sensitivity
    print("[1D] Onset-vs-recovery symmetry & threshold/smoothing sensitivity across all 4 empirical series:")
    sym_pvals = []
    for name, arr, dt, th_list, min_s in [
        ("U14 SN raw", u14_sn, 10.0, [15.0, 20.0, 25.0], 2),
        ("U14 SN Gleissberg", gleissberg_filter(u14_sn), 10.0, [20.0, 25.0], 2),
        ("U14 phi raw", u14_phi, 10.0, [300.0, 330.0], 2),
        ("Sol04 SN raw", sol_sn, 10.0, [15.0, 20.0], 3),
        ("Sol04 SN Gleissberg", gleissberg_filter(sol_sn), 10.0, [15.0, 20.0], 2),
        ("St12 phi raw (22y)", st_phi, 22.0, [100.0, 150.0, 180.0], 2),
    ]:
        sk_dx = float(stats.skew(np.diff(arr)))
        z_dx = sk_dx / math.sqrt(6.0 / len(arr))
        for th in th_list:
            ev, durs, gaps, occ = extract_gm_events(arr, dt, th, min_s)
            s_on, s_rec, dm = [], [], []
            for idx_e, (i, j) in enumerate(ev):
                if i >= 2 and j + 1 < len(arr):
                    s_on.append((arr[i - 2] - arr[i]) / (2.0 * dt))
                    s_rec.append((arr[j + 1] - arr[j - 1]) / (2.0 * dt))
                    dm.append(durs[idx_e])
            p_sym = float(stats.ttest_rel(s_on, s_rec).pvalue)
            r_on = float(stats.pearsonr(s_on, dm)[0])
            r_rec = float(stats.pearsonr(s_rec, dm)[0])
            sym_pvals.append(p_sym)
            print(f"     {name:19s} th={th:5.1f}: N={len(durs):2d}, occ={occ:.3f}, D={np.mean(durs):5.1f} "
                  f"(CV_D={np.std(durs)/np.mean(durs):.3f}), on/rec={np.mean(s_on):.2f}/{np.mean(s_rec):.2f} "
                  f"(p={p_sym:.2f}), r(on,D)={r_on:+.2f}, r(rec,D)={r_rec:+.2f} | skew(dx)={sk_dx:+.2f}(z={z_dx:+.1f})")
    assert min(sym_pvals) > 0.20

    # 1E: Usoskin+2021 cycle-length invariance during deep grand minima
    T_gm = np.array([c[5] for c in USOSKIN_2021_CYCLES if c[7] == 1], dtype=float)
    T_q3 = np.array([c[5] for c in USOSKIN_2021_CYCLES if c[7] == 0 and c[6] >= 3], dtype=float)
    T_an = np.array([c[5] for c in USOSKIN_2021_CYCLES if c[7] == 0], dtype=float)
    welch_q3 = stats.ttest_ind(T_gm, T_q3, equal_var=False)
    welch_an = stats.ttest_ind(T_gm, T_an, equal_var=False)
    ratio_T = float(np.mean(T_gm) / np.mean(T_q3))
    se_gm = float(np.std(T_gm, ddof=1) / math.sqrt(len(T_gm)))
    se_q3 = float(np.std(T_q3, ddof=1) / math.sqrt(len(T_q3)))
    se_ratio_T = ratio_T * math.hypot(se_gm / float(np.mean(T_gm)), se_q3 / float(np.mean(T_q3)))
    ci95_lo, ci95_hi = ratio_T - 1.96 * se_ratio_T, ratio_T + 1.96 * se_ratio_T
    print(f"[1E] Usoskin+2021 (85 annual-14C cycles): GM (N={len(T_gm)}) T={np.mean(T_gm):.3f}+/-{np.std(T_gm,ddof=1):.3f} yr "
          f"(SEM {se_gm:.3f}) vs q>=3 normal (N={len(T_q3)}) T={np.mean(T_q3):.3f}+/-{np.std(T_q3,ddof=1):.3f} yr (SEM {se_q3:.3f})")
    print(f"     Ratio T_GM/T_norm = {ratio_T:.4f} +/- {se_ratio_T:.4f}, 95% CI [{ci95_lo:.4f}, {ci95_hi:.4f}], "
          f"Welch t={welch_q3.statistic:.3f}, p={welch_q3.pvalue:.4f} (vs all 62 normal: p={welch_an.pvalue:.4f})")
    assert len(T_gm) == 23 and len(T_q3) == 36 and welch_q3.pvalue > 0.90 and abs(ratio_T - 0.9964) < 0.001

    # -------------------------------------------------------------------------
    # SECTION 2: THEOREM 1 — UNIVERSAL NO-GO & FALSIFICATION OF CLASS M1
    # -------------------------------------------------------------------------
    print("\n--- SECTION 2: THEOREM 1 — CLASS M1 (SINGLE-MODE SUPERCRITICAL BL) ---")

    a_grid = np.geomspace(1e-3, 1e3, 300)
    print("[2A] Exact Generalized-Gamma Skew(S) for f(R)=1-(R/R0)^{2p}, S~R^alpha (r=alpha/(2p)):")
    for poa in [0.5, 1.0, 1.25, 1.5, 2.0, 3.0, 5.0]:
        r = 1.0 / (2.0 * poa)
        sks = np.array([gg_skew(a, r) for a in a_grid])
        if poa <= 1.5:
            assert np.all(sks > 0.0)
            print(f"     p/alpha={poa:4.2f} (r={r:.4f}): strictly > 0 for all a>0 (a=1: {gg_skew(1.0,r):+.4f}, a=100: {gg_skew(100.0,r):+.5f})")
        else:
            idx = int(np.where(sks < 0)[0][0])
            a_zero = float(optimize.brentq(lambda a: gg_skew(a, r), a_grid[idx - 1], a_grid[idx]))
            def occ_fn(nu):
                a = nu / poa
                m1 = math.exp(special.gammaln(a + r) - special.gammaln(a))
                return special.gammainc(a, (0.5 * m1) ** (2.0 * poa)) - 0.17
            nu17 = float(optimize.brentq(occ_fn, 0.05, 5.0))
            a17 = nu17 / poa
            sk17 = gg_skew(a17, r)
            print(f"     p/alpha={poa:4.2f} (r={r:.4f}): zero at a={a_zero:.4f} (nu={a_zero*poa:.3f}) | at 17% occ: nu={nu17:.3f}, a={a17:.3f}, skew={sk17:+.4f}")
            if poa == 2.0:
                assert sk17 > 0.15

    def betaprime_skew(nu0, beta_tail):
        def mom(k):
            return math.exp(
                special.gammaln(nu0 + 0.5 * k) + special.gammaln(beta_tail - 0.5 * k)
                - special.gammaln(nu0) - special.gammaln(beta_tail)
            )
        m1, m2, m3 = mom(1), mom(2), mom(3)
        v = m2 - m1 ** 2
        return (m3 - 3 * m1 * m2 + 2 * m1 ** 3) / (v ** 1.5)

    bp_sk_2 = betaprime_skew(2.0, 2.0)
    bp_sk_5 = betaprime_skew(2.0, 5.0)
    print(f"[2A] Theorem 1C Beta-Prime rational quenching: skew(nu0=2, beta_tail=2)={bp_sk_2:+.2f}, skew(nu0=2, beta_tail=5)={bp_sk_5:+.2f} (always > 0; diverges for beta_tail<=1.5)")
    assert bp_sk_2 > 2.0 and bp_sk_5 > 0.8

    sig_obs = float(np.median(sn_sig))
    rgrid = np.linspace(1e-3, 2.4, 300)
    dr = float(rgrid[1] - rgrid[0])
    K_r = np.exp(-0.5 * ((u14_sn[:, None] - (40.0 * rgrid)[None, :]) / sig_obs) ** 2) / (sig_obs * math.sqrt(2.0 * math.pi)) * dr

    def m1_conv_ll(p_val, nu, mean_sn):
        a = nu / p_val
        m1 = math.exp(special.gammaln(a + 1.0 / (2.0 * p_val)) - special.gammaln(a))
        s_scale = mean_sn / m1
        s_g = 40.0 * rgrid
        r_g = s_g / s_scale
        y_g = r_g ** (2.0 * p_val)
        log_p = math.log(2.0 * p_val) + (2.0 * p_val - 1.0) * np.log(r_g) + (a - 1.0) * np.log(y_g) - y_g - special.gammaln(a) - math.log(s_scale)
        p_s = np.exp(log_p - np.max(log_p))
        p_s /= np.sum(p_s) * (40.0 * dr)
        p_obs = (K_r * 40.0) @ p_s
        return float(np.sum(np.log(np.maximum(p_obs, 1e-300))))

    m1_ll_results = {}
    print(f"[2B] Observational-noise convolved logL on Usoskin+2014 SN (sigma_obs={sig_obs:.2f}, no clipping):")
    for p_val in [1, 2, 5]:
        res = optimize.minimize(lambda t: -m1_conv_ll(p_val, t[0], t[1]), [1.5, 39.2], bounds=[(0.15, 10.0), (25.0, 55.0)])
        def occ_fn(nu):
            a = nu / p_val
            m1 = math.exp(special.gammaln(a + 1.0 / (2.0 * p_val)) - special.gammaln(a))
            return special.gammainc(a, (0.5 * m1) ** (2.0 * p_val)) - 0.17
        nu17 = float(optimize.brentq(occ_fn, 0.05, 5.0))
        ll_mle = float(-res.fun)
        ll_17 = m1_conv_ll(p_val, nu17, 39.16)
        m1_ll_results[p_val] = (ll_mle, ll_17, float(res.x[0]), nu17)
        extra = f" | CS17(nu=1.375)={m1_conv_ll(1, 1.375, 39.16):.2f}" if p_val == 1 else ""
        print(f"     M1 p={p_val}: MLE(nu={res.x[0]:.3f}) logL={ll_mle:.2f} | occ=17%(nu={nu17:.3f}) logL={ll_17:.2f}{extra}")

    sigma_cs17 = 0.4 / math.sqrt(11.0)
    D_cs17 = sigma_cs17 ** 2

    def sim_m1_31k(n_rep, f_type, nu, seed):
        r_rng = np.random.default_rng(seed)
        dt = 0.5
        steps_per_dec = 20
        beta = nu * D_cs17
        sd_step = sigma_cs17 * math.sqrt(dt)
        u = np.zeros(n_rep)
        for _ in range(2000):
            R = np.exp(np.clip(u, -15.0, 5.0))
            if f_type == "cubic":
                drift = beta * (1.0 - R ** 2)
            elif f_type == "quintic":
                drift = beta * (1.0 - R ** 4)
            elif f_type == "p5":
                drift = beta * (1.0 - R ** 10)
            elif f_type == "rational":
                drift = beta * (1.0 - R ** 2) / (1.0 + R ** 2)
            elif f_type == "erf_upper":
                drift = -beta * special.erf(4.0 * (R - 1.0))
            u = np.clip(u + drift * dt + sd_step * r_rng.standard_normal(n_rep), -15.0, 5.0)
        dec = np.empty((n_rep, 310))
        for k in range(310):
            acc = np.zeros(n_rep)
            for _ in range(steps_per_dec):
                R = np.exp(np.clip(u, -15.0, 5.0))
                if f_type == "cubic":
                    drift = beta * (1.0 - R ** 2)
                elif f_type == "quintic":
                    drift = beta * (1.0 - R ** 4)
                elif f_type == "p5":
                    drift = beta * (1.0 - R ** 10)
                elif f_type == "rational":
                    drift = beta * (1.0 - R ** 2) / (1.0 + R ** 2)
                elif f_type == "erf_upper":
                    drift = -beta * special.erf(4.0 * (R - 1.0))
                u = np.clip(u + drift * dt + sd_step * r_rng.standard_normal(n_rep), -15.0, 5.0)
                acc += np.exp(u)
            dec[:, k] = acc / steps_per_dec
        return dec

    print("[2C] Finite-sample 3.1-kyr Monte Carlo falsification of M1 (N_rep=500, kappa=1 CS17):")
    rng_m1n = np.random.default_rng(202603)
    for f_type, nu, sd_seed in [
        ("cubic", 1.375, 11),
        ("cubic", 1.048, 12),
        ("cubic", 2.750, 13),
        ("quintic", 1.500, 14),
        ("quintic", 0.819, 15),
        ("p5", 0.745, 16),
        ("rational", 2.000, 17),
        ("erf_upper", 1.500, 18),
    ]:
        dec = sim_m1_31k(500, f_type, nu, sd_seed)
        sn_c = dec * (39.16 / np.mean(dec))
        sn_wn = sn_c + sig_obs * rng_m1n.standard_normal(sn_c.shape)
        sn_ar = sn_c + ar1_noise(500, 310, sig_obs, 0.85, rng_m1n)
        phi_gv = dec * (0.4529 / np.mean(dec))
        dphi = np.diff(phi_gv, axis=1, prepend=phi_gv[:, :1])
        sn_wu = np.clip(116.0 * phi_gv + 33.0 * dphi - 16.0, 0.0, None)

        sk_c = stats.skew(sn_c, axis=1)
        sk_wn = stats.skew(sn_wn, axis=1)
        sk_ar = stats.skew(sn_ar, axis=1)
        sk_wu = stats.skew(sn_wu, axis=1)

        joint_wn = 0
        for i in range(500):
            if sk_wn[i] <= sn_skew:
                lrt_i, _, _, _ = gmm2_lrt(sn_wn[i], n_iter=35)
                if lrt_i >= sn_lrt:
                    joint_wn += 1

        all_durs, occs = [], []
        for i in range(500):
            _, dd, _, oo = extract_gm_events(sn_c[i], 10.0, 20.0, 3)
            occs.append(oo)
            all_durs.extend(dd)
        cv_d = float(np.std(all_durs) / np.mean(all_durs)) if len(all_durs) > 10 else float("nan")
        print(f"     M1 {f_type:9s} nu={nu:5.3f}: CV={np.median(np.std(sn_c,axis=1)/np.mean(sn_c,axis=1)):.3f}, "
              f"occ={np.mean(occs):.3f}, CV_D={cv_d:.2f}, med_sk={np.median(sk_c):+.2f} | "
              f"P(sk<=U14): cln={np.mean(sk_c<=sn_skew):.3f} wn={np.mean(sk_wn<=sn_skew):.3f} "
              f"ar1={np.mean(sk_ar<=sn_skew):.3f} wu18={np.mean(sk_wu<=sn_skew):.3f} | joint_wn={joint_wn}/500")
        if f_type in ("cubic", "rational", "erf_upper"):
            assert joint_wn == 0 and np.mean(sk_wn <= sn_skew) < 0.01
        if f_type == "p5":
            assert joint_wn / 500.0 < 0.02 and cv_d > 0.85

    # -------------------------------------------------------------------------
    # SECTION 3: THEOREM 2 — CLASS M2 (THRESHOLD-BL WITHOUT WEAK-FIELD SOURCE)
    # -------------------------------------------------------------------------
    print("\n--- SECTION 3: THEOREM 2 — CLASS M2 (EXTINCTION & SURVIVAL BOUNDS) ---")

    tau_h, T0_h, T1_h = 15.0, 2.0, 0.5
    x_hopf = float(optimize.brentq(lambda x: x * math.tan(x) - (T0_h + T1_h) / (2.0 * tau_h), 1e-6, 0.5 * math.pi - 1e-6))
    nd_lin = 1.0 / (math.sin(x_hopf) ** 2)
    f1_0_hazra = 0.25 * (1.0 + math.erf(-1.0)) * (1.0 - math.erf(-49.0))
    nd_upper = nd_lin / f1_0_hazra
    print(f"[3A] Hazra+14 / Tripathi+21 Regime I (tau=15, T0=2, T1=0.5): x_Hopf={x_hopf:.5f}, "
          f"N_D,crit^lin={nd_lin:.3f}, f1(0)={f1_0_hazra:.5f}, N_D,upper={nd_upper:.2f}")
    assert abs(nd_lin - 12.674) < 0.01 and abs(nd_upper - 161.14) < 0.1

    lam0_m2, c2_m2, c4_m2 = 0.0121, 0.0894, 0.0530
    rng_m2 = np.random.default_rng(202604)
    n_m2 = 100
    u_m2 = np.zeros(n_m2)
    dt_m2 = 0.2
    sd_m2 = sigma_cs17 * math.sqrt(dt_m2)
    for _ in range(int(20000 / dt_m2)):
        r2 = np.exp(np.clip(2.0 * u_m2, -80.0, 6.0))
        u_m2 = u_m2 + (-lam0_m2 + c2_m2 * r2 - c4_m2 * r2 * r2) * dt_m2 + sd_m2 * rng_m2.standard_normal(n_m2)
    ext_frac = float(np.mean(np.exp(np.clip(u_m2, -100.0, 10.0)) < 1e-4))
    print(f"[3B] Pure multiplicative subcritical Bautin (sigma_a=0, lam0={lam0_m2}, D={D_cs17:.5f}): "
          f"Feller scale exponent = {2*lam0_m2/D_cs17:.2f} > 0 => a.s. extinction; 20-kyr SDE collapsed (<1e-4): {ext_frac:.2f}")
    assert ext_frac > 0.90

    k_ext, n_gm_km = 1, 46
    p_hat_km = k_ext / n_gm_km
    cp_lo = float(stats.beta.ppf(0.025, k_ext, n_gm_km - k_ext + 1))
    cp_hi = float(stats.beta.ppf(0.975, k_ext + 1, n_gm_km - k_ext))
    n_gm_1gyr = 2.3e6
    p_req_1gyr = 1.0 - 0.05 ** (1.0 / n_gm_1gyr)
    surv_1e4_at_lo = (1.0 - cp_lo) ** 10000
    print(f"[3C] Karak & Miesch (2018) Run B11 (1 extinction / 46 GMs in 19.2 kyr): "
          f"p_ext={p_hat_km:.4f}, exact Clopper-Pearson 95% CI [{cp_lo:.3e}, {cp_hi:.3f}]")
    print(f"     1-Gyr survival (>=5%, N~2.3e6 GMs) needs p_ext <= {p_req_1gyr:.2e}; "
          f"even 4.2-Myr (1e4 GMs) survival at 95% lower bound is <= {surv_1e4_at_lo:.4f}")
    assert cp_lo > 5e-4 and surv_1e4_at_lo < 0.005

    # -------------------------------------------------------------------------
    # SECTION 4: THEOREM 3 — HAZRA+14 STABILITY AUDIT & M3a / M3b VIABILITY
    # -------------------------------------------------------------------------
    print("\n--- SECTION 4: THEOREM 3 — HAZRA+14 AUDIT & M3a / M3b JOINT VIABILITY ---")

    f2_0_hazra = 0.5 * (1.0 - math.erf(-1.0))

    def hazra_lead_eig(tau, T0, T1, T2, w_over_L, a0, amf):
        def F(z):
            lam = complex(z[0], z[1])
            val = (lam + 1.0 / tau) ** 2 - w_over_L * (
                a0 * f1_0_hazra * np.exp(-lam * (T0 + T1))
                + amf * f2_0_hazra * np.exp(-lam * (T0 + T2))
            )
            return [val.real, val.imag]
        best_re = -1e9
        best_lam = None
        for om_init in np.linspace(0.02, 1.2, 36):
            sol = optimize.root(F, [0.0, om_init])
            if sol.success and np.hypot(*F(sol.x)) < 1e-10:
                if sol.x[0] > best_re:
                    best_re = float(sol.x[0])
                    best_lam = complex(sol.x[0], sol.x[1])
        return best_lam

    lam_r1_t0 = hazra_lead_eig(15.0, 2.0, 0.5, 0.0, -0.34, 0.17, 0.20)
    lam_r1_t25 = hazra_lead_eig(15.0, 2.0, 0.5, 0.25, -0.34, 0.17, 0.20)
    lam_r2_pub = hazra_lead_eig(25.0, 20.0, 0.5, 0.25, -0.102, 0.051, 0.04)
    lam_r2_t0 = hazra_lead_eig(25.0, 20.0, 0.5, 0.0, -0.102, 0.051, 0.04)
    amf_r2_crit = float(optimize.brentq(lambda amf: hazra_lead_eig(25.0, 20.0, 0.5, 0.25, -0.102, 0.051, amf).real, 0.03, 0.08))
    print(f"[4A] Hazra+14 (1307.5751) exact linear stability at B=0:")
    print(f"     Regime I  (tau=15, T0=2, w/L=-0.34, a0=0.17, amf=0.20): T2=0 -> Re(lam)={lam_r1_t0.real:+.6f} (<0 subcritical!); T2=0.25 -> Re(lam)={lam_r1_t25.real:+.6f} (>0 supercritical)")
    print(f"     Regime II (tau=25, T0=20, w/L=-0.102, a0=0.051, amf=0.04): T2=0.25 -> Re(lam)={lam_r2_pub.real:+.6f} (<0 SUBCRITICAL!; T2=0 -> {lam_r2_t0.real:+.6f}); true threshold amf*={amf_r2_crit:.4f}")
    assert lam_r1_t0.real < -0.001 and lam_r1_t25.real > 0.004
    assert lam_r2_pub.real < -0.003 and abs(amf_r2_crit - 0.0505) < 0.002

    # 4B: M3a
    def m3a_density(r_s, r_u, c4, a0):
        lam0 = c4 * r_s ** 2 * r_u ** 2
        c2 = c4 * (r_s ** 2 + r_u ** 2)
        ex = -(1.0 + (lam0 + c2 * a0 + c4 * a0 ** 2) / D_cs17)
        log_p = np.log(rgrid) + ex * np.log(rgrid ** 2 + a0) + ((c2 + c4 * a0) * rgrid ** 2 - 0.5 * c4 * rgrid ** 4) / D_cs17
        p = np.exp(log_p - np.max(log_p))
        p /= np.sum(p) * dr
        return p, lam0, c2

    def m3a_mfpt(p, r_lo, r_hi, a0):
        D_r = D_cs17 * (rgrid ** 2 + a0)
        cdf = integrate.cumulative_trapezoid(p, rgrid, initial=0.0)
        m = (rgrid >= r_lo) & (rgrid <= r_hi)
        t_rec = float(2.0 * np.trapezoid(cdf[m] / np.maximum(D_r[m] * p[m], 1e-300), rgrid[m]))
        t_wait = float(2.0 * np.trapezoid((1.0 - cdf[m]) / np.maximum(D_r[m] * p[m], 1e-300), rgrid[m]))
        return t_rec, t_wait

    def obj_m3a(theta):
        r_s, r_u, c4, a0 = theta
        if not (0.30 < r_s < 0.85 and 0.90 < r_u < 1.50 and r_u > r_s + 0.20 and 0.01 < c4 < 0.6 and 0.005 < a0 < 0.4):
            return 1e9
        p, _, _ = m3a_density(r_s, r_u, c4, a0)
        ll = float(np.sum(np.log(np.maximum(K_r @ p, 1e-300))))
        m_lo = (rgrid > 0.05) & (rgrid < r_s)
        m_hi = (rgrid > r_s) & (rgrid < 1.8)
        pk1 = float(rgrid[m_lo][np.argmax(p[m_lo])])
        pk2 = float(rgrid[m_hi][np.argmax(p[m_hi])])
        t_rec, t_wait = m3a_mfpt(p, pk1, pk2, a0)
        return -ll + 40.0 * (math.log(t_rec / 73.0) ** 2 + math.log(t_wait / 353.0) ** 2)

    res_a = optimize.minimize(obj_m3a, [0.55, 1.22, 0.06, 0.12], method="Nelder-Mead", options={"maxiter": 2500})
    r_s, r_u, c4, a0 = [float(v) for v in res_a.x]
    p_a, lam0_a, c2_a = m3a_density(r_s, r_u, c4, a0)
    ll_m3a = float(np.sum(np.log(np.maximum(K_r @ p_a, 1e-300))))
    m_lo = (rgrid > 0.05) & (rgrid < r_s); m_hi = (rgrid > r_s) & (rgrid < 1.8)
    pk1_a = float(rgrid[m_lo][np.argmax(p_a[m_lo])]); pk2_a = float(rgrid[m_hi][np.argmax(p_a[m_hi])])
    m_mid = (rgrid > pk1_a) & (rgrid < pk2_a); dip_a = float(rgrid[m_mid][np.argmin(p_a[m_mid])])
    t_rec_a, t_wait_a = m3a_mfpt(p_a, pk1_a, pk2_a, a0)
    mr_a = float(np.sum(rgrid * p_a) * dr)
    vr_a = float(np.sum((rgrid - mr_a) ** 2 * p_a) * dr)
    sk_a = float(np.sum((rgrid - mr_a) ** 3 * p_a) * dr / (vr_a ** 1.5))
    occ_a = float(np.sum(p_a[rgrid < 0.5]) * dr)

    rng_a = np.random.default_rng(202605)
    dt_a = 0.1
    w0 = 2.0 * math.pi / 22.0
    c_rot, s_rot = math.cos(w0 * dt_a), math.sin(w0 * dt_a)
    n_tr_a = 30
    n_dec_a = 864
    steps_dec_a = int(round(10.0 / dt_a))
    sd_m_a = sigma_cs17 * math.sqrt(dt_a)
    sd_add_a = sigma_cs17 * math.sqrt(a0 * dt_a)
    cdf_a = np.cumsum(p_a); cdf_a /= cdf_a[-1]
    r0 = np.interp(rng_a.random(n_tr_a), cdf_a, rgrid)
    th0 = rng_a.uniform(0.0, 2.0 * math.pi, n_tr_a)
    xa, ya = r0 * np.cos(th0), r0 * np.sin(th0)
    dec_a = np.empty((n_tr_a, n_dec_a))
    inst_a = np.empty((n_tr_a, n_dec_a))
    for k in range(n_dec_a):
        acc = np.zeros(n_tr_a)
        for _ in range(steps_dec_a):
            r2 = xa * xa + ya * ya
            g = -lam0_a + c2_a * r2 - c4 * r2 * r2
            dw1 = rng_a.standard_normal(n_tr_a); dw2 = rng_a.standard_normal(n_tr_a)
            da1 = rng_a.standard_normal(n_tr_a); da2 = rng_a.standard_normal(n_tr_a)
            tx = xa + g * xa * dt_a + sd_m_a * (xa * dw1 - ya * dw2) + sd_add_a * da1
            ty = ya + g * ya * dt_a + sd_m_a * (ya * dw1 + xa * dw2) + sd_add_a * da2
            xa = c_rot * tx - s_rot * ty
            ya = s_rot * tx + c_rot * ty
            acc += np.hypot(xa, ya)
        inst_a[:, k] = 40.0 * np.hypot(xa, ya)
        dec_a[:, k] = 40.0 * (acc / steps_dec_a)

    durs_a, gaps_a, cvd_8k_a, cvw_8k_a, son_a, srec_a = [], [], [], [], [], []
    for tr in range(n_tr_a):
        ev, dd, gg, _ = extract_gm_events(dec_a[tr], 10.0, 20.0, 3)
        durs_a.extend(dd); gaps_a.extend(gg)
        if len(dd) >= 5:
            cvd_8k_a.append(np.std(dd) / np.mean(dd))
            cvw_8k_a.append(np.std(gg) / np.mean(gg))
        for i, j in ev:
            if i >= 2 and j + 1 < n_dec_a:
                son_a.append((dec_a[tr, i - 2] - dec_a[tr, i]) / 20.0)
                srec_a.append((dec_a[tr, j + 1] - dec_a[tr, j - 1]) / 20.0)
    durs_a = np.array(durs_a); gaps_a = np.array(gaps_a)
    son_a = np.array(son_a); srec_a = np.array(srec_a)
    sk_31k_a = [stats.skew(dec_a[tr, :310] + sig_obs * rng_a.standard_normal(310)) for tr in range(n_tr_a)]

    print(f"[4B] M3a (exact Bautin + additive noise, fixed CS17 sigma_m=0.4/sqrt(11), kappa=1):")
    print(f"     lam0={lam0_a:.4f}, c2={c2_a:.4f}, c4={c4:.4f}, a0={a0:.4f} (sigma_a/sigma_m={math.sqrt(a0):.3f})")
    print(f"     logL_conv(U14)={ll_m3a:.2f} (beats M1 cubic MLE by 2dlnL={2*(ll_m3a - m1_ll_results[1][0]):+.1f}, matched-17% by {2*(ll_m3a - m1_ll_results[1][1]):+.1f})")
    print(f"     Exact FP:  peaks SN=({40*pk1_a:.1f}, dip={40*dip_a:.1f}, {40*pk2_a:.1f}), mean={40*mr_a:.2f}, CV={math.sqrt(vr_a)/mr_a:.3f}, skew={sk_a:+.3f}, occ(<20)={occ_a:.3f}")
    print(f"     Exact MFPT: T_rec={t_rec_a:.1f} yr, T_wait={t_wait_a:.1f} yr")
    print(f"     2D Complex SDE check ({n_tr_a*8.64:.1f} kyr): inst mean={np.mean(inst_a):.2f} (FP {40*mr_a:.2f}), inst skew={stats.skew(inst_a.ravel()):+.3f}")
    print(f"     Decadal U16 rule: N/8.64k={len(durs_a)/n_tr_a:.1f}, occ={np.sum(durs_a)/(n_tr_a*8640):.3f}, "
          f"D={np.mean(durs_a):.1f} (CV_D={np.std(durs_a)/np.mean(durs_a):.2f}, 8.64k med={np.median(cvd_8k_a):.2f}, P<=0.572={np.mean(np.array(cvd_8k_a)<=0.572):.2f}), "
          f"W={np.mean(gaps_a):.1f} (8.64k med CV_W={np.median(cvw_8k_a):.2f}), 3.1k noisy med skew={np.median(sk_31k_a):+.3f}")
    print(f"     Onset/rec: on={np.mean(son_a):.3f}, rec={np.mean(srec_a):.3f} (p={stats.ttest_rel(son_a, srec_a).pvalue:.3f}), "
          f"P(on>1.5*rec)={np.mean(son_a > 1.5*srec_a):.3f}, P(on>2*rec)={np.mean(son_a > 2.0*srec_a):.3f}")

    assert abs(np.mean(inst_a) - 40.0 * mr_a) / (40.0 * mr_a) < 0.02
    assert 2.0 * (ll_m3a - m1_ll_results[1][0]) > 75.0
    assert 60.0 < t_rec_a < 95.0 and 280.0 < t_wait_a < 430.0

    # 4C: M3b
    inv_tau = 1.0 / 13.8
    ugrid = np.linspace(-4.5, 1.1, 300)
    du = float(ugrid[1] - ugrid[0])
    xg = np.exp(ugrid)
    K_u = np.exp(-0.5 * ((u14_sn[:, None] - (40.0 * xg)[None, :]) / sig_obs) ** 2) / (sig_obs * math.sqrt(2.0 * math.pi)) * du

    def m3b_density(amf, xeq, abl, xmin, xmax):
        w1 = 0.20 * xmin
        w2 = (1.0 / 7.0) * xmax
        f_mf = 1.0 / (1.0 + (xg / xeq) ** 2)
        f_bl = 0.25 * (1.0 + special.erf((xg - xmin) / w1)) * (1.0 - special.erf((xg - xmax) / w2))
        g = (2.0 / D_cs17) * (amf * f_mf + abl * f_bl - inv_tau)
        log_pu = integrate.cumulative_trapezoid(g, ugrid, initial=0.0)
        pu = np.exp(log_pu - np.max(log_pu))
        pu /= np.sum(pu) * du
        px = pu / xg
        return pu, px

    def m3b_mfpt(pu, u_lo, u_hi):
        cdf = integrate.cumulative_trapezoid(pu, ugrid, initial=0.0)
        m = (ugrid >= u_lo) & (ugrid <= u_hi)
        t_rec = float((2.0 / D_cs17) * np.trapezoid(cdf[m] / np.maximum(pu[m], 1e-300), ugrid[m]))
        t_wait = float((2.0 / D_cs17) * np.trapezoid((1.0 - cdf[m]) / np.maximum(pu[m], 1e-300), ugrid[m]))
        return t_rec, t_wait

    def obj_m3b(theta):
        amf, xeq, abl, xmin, xmax = theta
        if not (inv_tau * 1.08 < amf < 0.8 and 0.15 < xeq < 0.65 and inv_tau * 1.05 < abl < 0.8 and 0.45 < xmin < 0.85 and 0.90 < xmax < 1.65):
            return 1e9
        if xmin <= xeq + 0.05:
            return 1e9
        pu, px = m3b_density(amf, xeq, abl, xmin, xmax)
        ll = float(np.sum(np.log(np.maximum(K_u @ pu, 1e-300))))
        m_lo = (xg > 0.05) & (xg < xmin); m_hi = (xg > xmin) & (xg < 1.8)
        pk1 = float(xg[m_lo][np.argmax(px[m_lo])]); pk2 = float(xg[m_hi][np.argmax(px[m_hi])])
        t_rec, t_wait = m3b_mfpt(pu, math.log(pk1), math.log(pk2))
        return -ll + 40.0 * (math.log(t_rec / 73.0) ** 2 + math.log(t_wait / 353.0) ** 2)

    best_b = None
    for init in [
        [0.14, 0.35, 0.13, 0.58, 1.22],
        [0.20, 0.30, 0.17, 0.60, 1.20],
        [0.26, 0.25, 0.22, 0.62, 1.18],
        [0.12, 0.40, 0.11, 0.55, 1.25],
    ]:
        res = optimize.minimize(obj_m3b, init, method="Nelder-Mead", options={"maxiter": 2500})
        if best_b is None or res.fun < best_b.fun:
            best_b = res
    amf, xeq, abl, xmin, xmax = [float(v) for v in best_b.x]
    pu_b, px_b = m3b_density(amf, xeq, abl, xmin, xmax)
    ll_m3b = float(np.sum(np.log(np.maximum(K_u @ pu_b, 1e-300))))
    m_lo = (xg > 0.05) & (xg < xmin); m_hi = (xg > xmin) & (xg < 1.8)
    pk1_b = float(xg[m_lo][np.argmax(px_b[m_lo])]); pk2_b = float(xg[m_hi][np.argmax(px_b[m_hi])])
    m_mid = (xg > pk1_b) & (xg < pk2_b); dip_b = float(xg[m_mid][np.argmin(px_b[m_mid])])
    t_rec_b, t_wait_b = m3b_mfpt(pu_b, math.log(pk1_b), math.log(pk2_b))
    mx_b = float(np.sum(xg * pu_b) * du); vx_b = float(np.sum((xg - mx_b) ** 2 * pu_b) * du)
    sk_b = float(np.sum((xg - mx_b) ** 3 * pu_b) * du / (vx_b ** 1.5))
    occ_b = float(np.sum(pu_b[xg < 0.5]) * du)

    rng_b = np.random.default_rng(202606)
    dt_b = 0.1
    steps_dec_b = 100
    w1_b, w2_b = 0.20 * xmin, (1.0 / 7.0) * xmax
    sd_b = sigma_cs17 * math.sqrt(dt_b)
    cdf_b = np.cumsum(pu_b); cdf_b /= cdf_b[-1]
    ub = np.interp(rng_b.random(n_tr_a), cdf_b, ugrid)
    dec_b = np.empty((n_tr_a, n_dec_a))
    inst_b = np.empty((n_tr_a, n_dec_a))
    for k in range(n_dec_a):
        acc = np.zeros(n_tr_a)
        for _ in range(steps_dec_b):
            xb = np.exp(np.clip(ub, -8.0, 4.0))
            f_mf = 1.0 / (1.0 + (xb / xeq) ** 2)
            f_bl = 0.25 * (1.0 + special.erf((xb - xmin) / w1_b)) * (1.0 - special.erf((xb - xmax) / w2_b))
            # Heun predictor-corrector for drift to preserve detailed balance cleanly
            d1 = amf * f_mf + abl * f_bl - inv_tau
            dw = sd_b * rng_b.standard_normal(n_tr_a)
            u_pred = ub + d1 * dt_b + dw
            xp = np.exp(np.clip(u_pred, -8.0, 4.0))
            d2 = amf / (1.0 + (xp / xeq) ** 2) + abl * 0.25 * (1.0 + special.erf((xp - xmin) / w1_b)) * (1.0 - special.erf((xp - xmax) / w2_b)) - inv_tau
            ub = ub + 0.5 * (d1 + d2) * dt_b + dw
            acc += np.exp(np.clip(ub, -8.0, 4.0))
        inst_b[:, k] = 40.0 * np.exp(np.clip(ub, -8.0, 4.0))
        dec_b[:, k] = 40.0 * (acc / steps_dec_b)

    durs_b, gaps_b, cvd_8k_b, cvw_8k_b, son_b, srec_b = [], [], [], [], [], []
    for tr in range(n_tr_a):
        ev, dd, gg, _ = extract_gm_events(dec_b[tr], 10.0, 20.0, 3)
        durs_b.extend(dd); gaps_b.extend(gg)
        if len(dd) >= 5:
            cvd_8k_b.append(np.std(dd) / np.mean(dd))
            cvw_8k_b.append(np.std(gg) / np.mean(gg))
        for i, j in ev:
            if i >= 2 and j + 1 < n_dec_a:
                son_b.append((dec_b[tr, i - 2] - dec_b[tr, i]) / 20.0)
                srec_b.append((dec_b[tr, j + 1] - dec_b[tr, j - 1]) / 20.0)
    durs_b = np.array(durs_b); gaps_b = np.array(gaps_b)
    son_b = np.array(son_b); srec_b = np.array(srec_b)
    sk_31k_b = [stats.skew(dec_b[tr, :310] + sig_obs * rng_b.standard_normal(310)) for tr in range(n_tr_a)]

    print(f"[4C] M3b (Hazra+14 erf BL + Saha+25 algebraic weak-alpha, sigma_a=0, CS17 sigma_m, tau_d=13.8 yr):")
    print(f"     amf={amf:.4f}, xeq={xeq:.4f} (SN={40*xeq:.1f}), abl={abl:.4f}, xmin={xmin:.4f} (SN={40*xmin:.1f}), xmax={xmax:.4f} (SN={40*xmax:.1f}) [scale sep xeq<xmin!]")
    print(f"     logL_conv(U14)={ll_m3b:.2f} (beats M1 cubic MLE by 2dlnL={2*(ll_m3b - m1_ll_results[1][0]):+.1f}, matched-17% by {2*(ll_m3b - m1_ll_results[1][1]):+.1f})")
    print(f"     Exact FP:  peaks SN=({40*pk1_b:.1f}, dip={40*dip_b:.1f}, {40*pk2_b:.1f}), mean={40*mx_b:.2f}, CV={math.sqrt(vx_b)/mx_b:.3f}, skew={sk_b:+.3f}, occ(<20)={occ_b:.3f}")
    print(f"     Exact MFPT: T_rec={t_rec_b:.1f} yr, T_wait={t_wait_b:.1f} yr")
    print(f"     SDE check ({n_tr_a*8.64:.1f} kyr): inst mean={np.mean(inst_b):.2f} (FP {40*mx_b:.2f}), decadal skew={stats.skew(dec_b.ravel()):+.3f}")
    print(f"     Decadal U16 rule: N/8.64k={len(durs_b)/n_tr_a:.1f}, occ={np.sum(durs_b)/(n_tr_a*8640):.3f}, "
          f"D={np.mean(durs_b):.1f} (CV_D={np.std(durs_b)/np.mean(durs_b):.2f}, 8.64k med={np.median(cvd_8k_b):.2f}, P<=0.572={np.mean(np.array(cvd_8k_b)<=0.572):.2f}), "
          f"W={np.mean(gaps_b):.1f} (8.64k med CV_W={np.median(cvw_8k_b):.2f}), 3.1k noisy med skew={np.median(sk_31k_b):+.3f}")
    print(f"     Onset/rec: on={np.mean(son_b):.3f}, rec={np.mean(srec_b):.3f} (p={stats.ttest_rel(son_b, srec_b).pvalue:.3f}), "
          f"P(on>1.5*rec)={np.mean(son_b > 1.5*srec_b):.3f}, P(on>2*rec)={np.mean(son_b > 2.0*srec_b):.3f}")

    assert xeq < xmin
    assert abs(np.mean(inst_b) - 40.0 * mx_b) / (40.0 * mx_b) < 0.02
    assert 2.0 * (ll_m3b - m1_ll_results[1][0]) > 60.0

    # -------------------------------------------------------------------------
    # SECTION 5: THEOREM 4 — CLASS M4 (ALBERT+21) & CLASS M5 (FLOW FEEDBACK)
    # -------------------------------------------------------------------------
    print("\n--- SECTION 5: THEOREM 4 — CLASS M4 (ALBERT+21) & CLASS M5 (FLOW FEEDBACK) ---")

    def albert21_mode_batch(q, N_dyn, init_pairs, Bmax=10.0, dt=0.005, n_steps=40000):
        """Vectorized 2nd-order delay ODE (Albert+2021 ApJL 916, L9, Eq. 4):
           (d/dt + 1)^2 B(t) = -N_dyn * f(B(t - q)) * B(t - q).
        """
        m = len(init_pairs)
        delay_steps = int(round(q / dt))
        B = np.zeros((n_steps + delay_steps + 1, m))
        V = np.zeros((n_steps + delay_steps + 1, m))
        amps = np.array([p[0] for p in init_pairs], dtype=float)
        oms = np.array([p[1] for p in init_pairs], dtype=float)
        for j in range(delay_steps + 1):
            t_j = j * dt
            B[j] = amps * np.sin(oms * t_j)
            V[j] = amps * (oms * np.cos(oms * t_j) + np.sin(oms * t_j))
        Bmin2 = 1.0
        Bmax2 = Bmax ** 2
        for i in range(delay_steps, n_steps + delay_steps):
            bd = B[i - delay_steps]
            b2 = bd * bd
            f_val = 0.25 * (1.0 + special.erf(b2 - Bmin2)) * (1.0 - special.erf(b2 - Bmax2))
            dB1 = V[i] - B[i]
            dV1 = -N_dyn * f_val * bd - V[i]
            Bp = B[i] + dt * dB1
            Vp = V[i] + dt * dV1
            bd1 = B[i - delay_steps + 1]
            b2_1 = bd1 * bd1
            f_val1 = 0.25 * (1.0 + special.erf(b2_1 - Bmin2)) * (1.0 - special.erf(b2_1 - Bmax2))
            dB2 = Vp - Bp
            dV2 = -N_dyn * f_val1 * bd1 - Vp
            B[i + 1] = B[i] + 0.5 * dt * (dB1 + dB2)
            V[i + 1] = V[i] + 0.5 * dt * (dV1 + dV2)
        tail = B[int(0.6 * len(B)):]
        results = []
        for idx_c in range(m):
            tr = tail[:, idx_c]
            amp = float(np.max(np.abs(tr)))
            zc = []
            for i in range(len(tr) - 1):
                if tr[i] * tr[i + 1] <= 0.0 and tr[i] != tr[i + 1]:
                    frac = abs(tr[i]) / (abs(tr[i]) + abs(tr[i + 1]))
                    zc.append((i + frac) * dt)
            if len(zc) < 6 or amp < 0.5:
                results.append((amp, float("nan"), float("nan")))
            else:
                hp = np.diff(zc)
                results.append((amp, float(np.mean(hp)), float(np.std(hp))))
        return results

    pub_modes = albert21_mode_batch(0.82, 9.2, [(1.5, 1.5), (22.0, 0.9)], dt=0.005, n_steps=40000)
    (amp_w, hp_w, sd_w), (amp_s, hp_s, sd_s) = pub_modes
    rat_a21 = hp_w / hp_s
    z_a21 = (ratio_T - rat_a21) / se_ratio_T
    print(f"[5A] Albert+2021 Eq. (4) at published (q=0.82, N=9.2, Bmax=10):")
    print(f"     Weak (GM) mode:     amp={amp_w:.3f}, T_half={hp_w:.4f}+/-{sd_w:.4f}")
    print(f"     Strong (norm) mode: amp={amp_s:.3f}, T_half={hp_s:.4f}+/-{sd_s:.4f}")
    print(f"     Predicted T_GM/T_norm = {rat_a21:.4f} ({100*(1-rat_a21):.1f}% cycle shortening -> {10.78*rat_a21:.1f} yr GM cycles vs 10.8 yr!)")
    print(f"     Conflict with Usoskin+2021 ({ratio_T:.4f}+/-{se_ratio_T:.4f}): {z_a21:.2f} sigma!")
    assert abs(rat_a21 - 0.610) < 0.01 and z_a21 > 6.5

    ratios_sweep = []
    sweep_inits = [(1.5, 1.5), (3.0, 1.5), (12.0, 1.5), (22.0, 0.9), (15.0, 0.9)]
    for q_v, N_v in [(0.70, 8.8), (0.82, 8.4), (0.82, 8.8), (0.82, 9.2), (0.95, 8.2), (1.00, 7.8)]:
        res_b = albert21_mode_batch(q_v, N_v, sweep_inits, dt=0.01, n_steps=16000)
        modes = [(am, hpm) for am, hpm, _ in res_b if am > 1.0 and not math.isnan(hpm)]
        if len(modes) >= 2:
            aw, hpw = min(modes, key=lambda t: t[0])
            as_, hps = max(modes, key=lambda t: t[0])
            if as_ > 1.25 * aw:
                r_v = hpw / hps
                ratios_sweep.append((q_v, N_v, r_v))
                print(f"     Sweep (q={q_v:.2f}, N={N_v:.1f}): amp=({aw:.2f}, {as_:.2f}), T_GM/T_norm={r_v:.3f}")
    assert len(ratios_sweep) >= 4 and max(x[2] for x in ratios_sweep) < 0.88

    v0_norm, v0_mm, alpha_k10 = 22.0, 10.0, 0.696
    pred_ratio_k10 = (v0_norm / v0_mm) ** alpha_k10
    pred_ratio_adv = (v0_norm / v0_mm) ** 1.0
    pred_ratio_half = (v0_norm / 16.0) ** alpha_k10
    dv_max_k10 = 1.0 - ci95_hi ** (-1.0 / alpha_k10)
    dv_max_adv = 1.0 - ci95_hi ** (-1.0)
    z_k10_sust = (pred_ratio_k10 - ratio_T) / se_ratio_T
    z_k10_half = (pred_ratio_half - ratio_T) / se_ratio_T
    print(f"[5B] Karak (2010, arXiv:1009.2479) M5b meridional-flow slowdown (T = 97.48 * v0^(-0.696), v0: 22 -> 10 m/s):")
    print(f"     Sustained v0=10 m/s predicts T_GM/T_norm = {pred_ratio_k10:.3f} (alpha=0.696, {z_k10_sust:.1f} sigma!) to {pred_ratio_adv:.3f} (alpha=1.0)")
    print(f"     Even mean v0=16 m/s during GM predicts T_GM/T_norm = {pred_ratio_half:.3f} ({z_k10_half:.1f} sigma conflict)")
    print(f"     Usoskin+2021 95% upper bound (T_GM/T_norm <= {ci95_hi:.4f}) restricts sustained |dv_m|/v_m <= {100*dv_max_k10:.1f}% (alpha=0.696) / <= {100*dv_max_adv:.1f}% (alpha=1.0)")
    assert dv_max_k10 < 0.145 and z_k10_sust > 12.0

    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
