#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-002039 (PC-2039):
"Doping dependence and termination of the pseudogap onset scale in hole-doped cuprates"

Self-contained Python 3 + NumPy + SciPy verification (no network, no external files).
Recomputes and asserts every quantitative result reported in SOLUTION.md:

  Part 1: Forensic audit & recalibration of Singar et al. (arXiv:2512.13588 v2)
          - All 44 vortices extracted 1-to-1 from vector streams of Fig. 3 & Fig. S2
            (max |dp| = 1.9e-5 between figures) + all 18 SGS points from Fig. S8.
          - Exact inversion of Hufner piecewise Delta_PG -> Delta_SC formula.
          - Unimodality rejection (Shapiro-Wilk, 2-GMM LRT & Delta-BIC, empty-void
            exact probability) across all OD52 (N=29) and single crystal OD52_s2 (N=17).
          - Fig. S2 local spread step drop (Mann-Whitney U test).
          - Fig. S8 SGS energy linear regression & E_SGS = 0 intercept test.
          - Multi-calibration recalibration (Benhabib/Loret Raman App. B + joint
            overdoped ARPES/Raman regression + Hufner 152 +/- 8 meV uncertainty).

  Part 2: Unified 6-cuprate tight-binding, Luttinger-count & Lifshitz atlas
          - Bi-2212 (Drozdov 2018 Table I; Loret 2018 Fig. 3), LSCO (Zhong 2022 Table 1
            & S1; Horio 2018 Table I), Nd-LSCO (Fang 2022 45 T ADMR Extended Data Table 1,
            incl. 3D kz-slice spread), Eu-LSCO & Tl-2201 (Horio 2018 Table I), Bi-2201
            (Valla 2021 Table I).
          - Exact 2D/3D Luttinger integrals, grid convergence (N=256..2048), and
            Bi-2212 Presland Tc_max (89.3-96 K) sensitivity table.

  Part 3: Quantitative discrimination of the 3 phase-diagram topologies
          - Exact Bi-2212 bilayer B1g selectivity (Loret 2018 TB).
          - Exact Fermi-window entropy theorem (flat-DOS precision < 1e-12; T-independent
            E* asymptotic entropy deficit Delta_S_inf vs gamma recovery).
          - Exact analytical Norman antinodal spectral gap-filling identity
            (E*)^2 = Gamma_0^3 / (Gamma_1 + 2*Gamma_0) verified numerically.
          - Exact Bi-2212 thermodynamic upper bounds E*_max on any reentrant pseudogap
            at p = 0.1944, 0.2030, 0.2093 (Tallon 2020 Table I).
          - AB van Hove singularity amplification of d-wave pairing fluctuations
            (N_{d-wave} / <v_x^2> surge peaking at E_vHs^AB = 0).

  Part 4: Real-space lattice BdG vortex-core LDOS test across p_FS^AB (KPM)
          - Both Loret 2018 and Drozdov 2018 Bi-2212 AB tight-binding dispersions.
          - Pure d-wave vortex across E_AB(pi,0) = -25..+15 meV with convergence &
            sensitivity checks over L in {41,55,71}, M in {2000,2500,3000},
            xi in {4,6,9} a_0, Delta_0 in {15,20,25} meV.
          - Core-nucleated competing orders (AF/SDW, 4a_0 CDW with phi=0/pi spatial
            SGS sign reversal, and d-DW) destroying the ZBCP and creating asymmetric SGSs.
"""
import time
from collections import defaultdict
import numpy as np
from scipy import stats, optimize, sparse

T_START = time.time()
KB_MEV = 0.08617333262   # meV / K
R_GAS = 8.314462618      # J / (mol K)
GAMMA_CONV_CU = (np.pi**2 / 3.0) * R_GAS * (KB_MEV * 1e-3) * 1000.0  # mJ/(mol-Cu K^2) per (state/eV/Cu, 2 spins)
GAT_PER_CU = 7.6         # 15.2 g.at. / 2 Cu in Bi2.1Sr1.9CaCu2O8.2

def presland_p(Tc, Tcmax, side="OD"):
    dp = np.sqrt(max(0.0, (1.0 - Tc / Tcmax) / 82.6))
    return 0.16 + dp if side == "OD" else 0.16 - dp


# ============================================================================
# PART 1: FORENSIC AUDIT & RECALIBRATION OF SINGAR ET AL. (arXiv:2512.13588 v2)
# ============================================================================
print("=" * 78)
print("PART 1: FORENSIC AUDIT & RECALIBRATION OF SINGAR ET AL. (arXiv:2512.13588 v2)")
print("=" * 78)

# Exact 44-vortex dataset extracted 1-to-1 from Fig3.pdf and FigS2.pdf vector streams
# (100% sample-order match between both figures, max |p_Fig3 - p_FigS2| = 1.9e-5).
# Columns: (sample_id, Tc_bulk_K, p_Hufner, B_Tesla, rel_spread_dp_over_p_pct)
SINGAR_VORTICES = [
    ("UD80_s1", 80.0, 0.1160, 1.000, 15.52),
    ("UD80_s1", 80.0, 0.1160, 2.500, 15.52),
    ("UD80_s1", 80.0, 0.1320, 1.000, 13.63),
    ("UD80_s1", 80.0, 0.1320, 2.500, 13.63),
    ("UD80_s1", 80.0, 0.1300, 0.300, 15.38),
    ("UD80_s1", 80.0, 0.1240, 0.300, 22.58),
    ("UD80_s1", 80.0, 0.1300, 0.300, 15.38),
    ("UD80_s1", 80.0, 0.1170, 0.150, 14.53),
    ("UD80_s1", 80.0, 0.1270, 0.150, 16.53),
    ("OD70_s1", 70.0, 0.1690, 0.160,  7.69),
    ("OD70_s1", 70.0, 0.1620, 0.160, 10.49),
    ("OD70_s1", 70.0, 0.1690, 0.160, 13.61),
    ("OD70_s1", 70.0, 0.1750, 0.160,  9.71),
    ("OD70_s1", 70.0, 0.1680, 0.160, 11.90),
    ("OD70_s2", 70.0, 0.1920, 1.000,  6.25),
    ("OD52_s1", 52.0, 0.2040, 1.000,  6.86),
    ("OD52_s1", 52.0, 0.2000, 1.000,  9.00),
    ("OD52_s1", 52.0, 0.1980, 2.000,  8.08),
    ("OD52_s1", 52.0, 0.1910, 2.000,  7.85),
    ("OD52_s1", 52.0, 0.1970, 2.000,  6.09),
    ("OD52_s1", 52.0, 0.1970, 2.000,  6.60),
    ("OD52_s2", 52.0, 0.2290, 0.300,  5.24),
    ("OD52_s2", 52.0, 0.2250, 0.300,  6.22),
    ("OD52_s2", 52.0, 0.2350, 0.800,  4.25),
    ("OD52_s2", 52.0, 0.2190, 1.500,  5.02),
    ("OD52_s2", 52.0, 0.2260, 1.500,  4.42),
    ("OD52_s2", 52.0, 0.2300, 2.800,  4.78),
    ("OD52_s2", 52.0, 0.2370, 2.800,  3.37),  # Fig. 2: 2.8 T, p = 0.24 +/- 0.01
    ("OD52_s2", 52.0, 0.2330, 2.800,  4.29),
    ("OD52_s2", 52.0, 0.2220, 2.800,  5.85),
    ("OD52_s2", 52.0, 0.1850, 0.300,  6.48),
    ("OD52_s2", 52.0, 0.1860, 0.300,  8.60),
    ("OD52_s2", 52.0, 0.2320, 0.300,  2.15),
    ("OD52_s2", 52.0, 0.2270, 1.000,  2.64),
    ("OD52_s2", 52.0, 0.2260, 2.800,  3.09),
    ("OD52_s2", 52.0, 0.1990, 2.800,  8.04),  # Fig. S5: 2.8 T, p = 0.20 +/- 0.02
    ("OD52_s2", 52.0, 0.1970, 0.500,  9.64),
    ("OD52_s2", 52.0, 0.1840, 0.500,  6.52),
    ("OD52_s3", 52.0, 0.1840, 0.300,  9.78),
    ("OD52_s4", 52.0, 0.2310, 0.160,  3.46),  # Fig. S7: 0.16 T, p ~ 0.23 +/- 0.01
    ("OD52_s4", 52.0, 0.2290, 0.160,  3.05),
    ("OD52_s4", 52.0, 0.2330, 0.160,  3.86),
    ("OD52_s4", 52.0, 0.2220, 0.160,  5.86),
    ("OD52_s4", 52.0, 0.2320, 0.160,  3.02),
]

# Exact 18-point SGS energy dataset extracted from FigS8.pdf vector stream
# Columns: (p_Hufner, E_SGS_meV)
SINGAR_SGS = [
    (0.1160,  9.50), (0.1240, 10.00), (0.1270, 13.00), (0.1300,  7.00),
    (0.1320,  9.00), (0.1620, 11.00), (0.1680,  8.50), (0.1750,  8.50),
    (0.1840,  5.57), (0.1840, 10.29), (0.1850,  8.57), (0.1860,  6.86),
    (0.1970,  4.00), (0.1970,  5.50), (0.1970,  8.14), (0.1980,  6.00),
    (0.1990,  6.86), (0.2000,  5.50),
]

assert len(SINGAR_VORTICES) == 44
assert len(SINGAR_SGS) == 18

# Exact inversion of Singar's Hufner formula (Singar_Main_v2.tex line 72):
#   2*Delta = 152 * (0.27 - p_Hufner) / 0.22  meV  ==>  Delta = 76 * (0.27 - p) / 0.22
def hufner_to_delta(p_huf, E0=152.0):
    return 0.5 * E0 * (0.27 - p_huf) / 0.22

# Caption cross-checks
fig2_v = [v for v in SINGAR_VORTICES if v[0] == "OD52_s2" and abs(v[3] - 2.8) < 0.01 and abs(v[2] - 0.237) < 1e-4][0]
figs5_v = [v for v in SINGAR_VORTICES if v[0] == "OD52_s2" and abs(v[3] - 2.8) < 0.01 and abs(v[2] - 0.199) < 1e-4][0]
figs7_vs = [v for v in SINGAR_VORTICES if v[0] == "OD52_s4" and abs(v[3] - 0.16) < 0.01]
assert abs(round(fig2_v[2], 2) - 0.24) < 1e-9 and abs(round(fig2_v[2] * fig2_v[4] / 100.0, 2) - 0.01) < 1e-9
assert abs(round(figs5_v[2], 2) - 0.20) < 1e-9 and abs(round(figs5_v[2] * figs5_v[4] / 100.0, 2) - 0.02) < 1e-9
assert len(figs7_vs) == 5 and all(0.22 <= v[2] <= 0.24 for v in figs7_vs)

by_s = defaultdict(list)
for row in SINGAR_VORTICES:
    by_s[row[0]].append(row)

print(f"\nSample summary (N_total = {len(SINGAR_VORTICES)}, B in [{min(v[3] for v in SINGAR_VORTICES):.2f}, {max(v[3] for v in SINGAR_VORTICES):.2f}] T):")
print(f"{'Sample':<9} {'Tc':>4} {'p_Pr90':>7} {'p_Pr95':>7} {'N(U/d)':>7} {'p_Huf range':>16} {'Delta_raw (meV)':>17} {'dp/p (%)':>9}")
for samp in ["UD80_s1", "OD70_s1", "OD70_s2", "OD52_s1", "OD52_s2", "OD52_s3", "OD52_s4"]:
    rows = by_s[samp]
    Tc = rows[0][1]
    side = "UD" if samp.startswith("UD") else "OD"
    ps = [r[2] for r in rows]
    ds = [hufner_to_delta(p) for p in ps]
    sigs = [r[4] for r in rows]
    nu = sum(1 for p in ps if p < 0.21)
    nd = sum(1 for p in ps if p >= 0.21)
    print(f"{samp:<9} {Tc:4.0f} {presland_p(Tc,90,side):7.4f} {presland_p(Tc,95,side):7.4f} "
          f"{f'{len(rows)}({nu}/{nd})':>7} [{min(ps):.3f}, {max(ps):.3f}]  [{min(ds):5.2f}, {max(ds):5.2f}]  {np.mean(sigs):8.2f}%")

# 1A. Bimodality tests on OD52 ALL (N=29) and single crystal OD52_s2 (N=17)
def gmm2_fit(x):
    """Exact deterministic EM fit of a 2-component Gaussian mixture model."""
    x = np.asarray(x, dtype=float)
    mu1, mu2 = np.mean(x[x < 0.21]), np.mean(x[x >= 0.21])
    s1, s2 = np.std(x[x < 0.21]), np.std(x[x >= 0.21])
    w1 = np.mean(x < 0.21)
    for _ in range(300):
        p1 = w1 * stats.norm.pdf(x, mu1, s1)
        p2 = (1.0 - w1) * stats.norm.pdf(x, mu2, s2)
        g1 = p1 / (p1 + p2)
        g2 = 1.0 - g1
        w1 = np.mean(g1)
        mu1 = np.sum(g1 * x) / np.sum(g1)
        mu2 = np.sum(g2 * x) / np.sum(g2)
        s1 = max(np.sqrt(np.sum(g1 * (x - mu1)**2) / np.sum(g1)), 1e-4)
        s2 = max(np.sqrt(np.sum(g2 * (x - mu2)**2) / np.sum(g2)), 1e-4)
    ll2 = np.sum(np.log(w1 * stats.norm.pdf(x, mu1, s1) + (1.0 - w1) * stats.norm.pdf(x, mu2, s2)))
    ll1 = np.sum(stats.norm.logpdf(x, np.mean(x), np.std(x)))
    lrt = 2.0 * (ll2 - ll1)
    bic1 = -2.0 * ll1 + 2.0 * np.log(len(x))
    bic2 = -2.0 * ll2 + 5.0 * np.log(len(x))
    return dict(mu1=mu1, s1=s1, mu2=mu2, s2=s2, w1=w1, lrt=lrt, dbic=bic1 - bic2)

print("\n[1A] Bimodal void tests in OD52 (piecewise Delta_PG -> Delta_SC jump):")
for label, subset in [
    ("OD52 ALL (N=29)", [v[2] for v in SINGAR_VORTICES if v[0].startswith("OD52")]),
    ("OD52_s2 single crystal (N=17)", [v[2] for v in SINGAR_VORTICES if v[0] == "OD52_s2"]),
]:
    arr = np.sort(np.asarray(subset))
    u_arr, d_arr = arr[arr < 0.21], arr[arr >= 0.21]
    void_lo, void_hi = u_arr[-1], d_arr[0]
    dvoid_p = void_hi - void_lo
    dvoid_meV = hufner_to_delta(void_lo) - hufner_to_delta(void_hi)
    W_sw, p_sw = stats.shapiro(arr)
    gmm = gmm2_fit(arr)
    # Probability of observing 0 points in [void_lo, void_hi] under unimodal Gaussian
    p_in_void = stats.norm.cdf(void_hi, np.mean(arr), np.std(arr)) - stats.norm.cdf(void_lo, np.mean(arr), np.std(arr))
    p_zero_void = (1.0 - p_in_void) ** len(arr)
    print(f"  {label}:")
    print(f"    Empty void p_Huf in ({void_lo:.4f}, {void_hi:.4f}), width dp={dvoid_p:.4f} (dDelta={dvoid_meV:.2f} meV)")
    print(f"    Shapiro-Wilk W={W_sw:.4f} (p={p_sw:.2e}) | 2-GMM LRT={gmm['lrt']:.2f}, Delta_BIC={gmm['dbic']:.2f}")
    print(f"    2-GMM modes: mu1={gmm['mu1']:.4f} (s1={gmm['s1']:.4f}), mu2={gmm['mu2']:.4f} (s2={gmm['s2']:.4f}), sep={gmm['mu2']-gmm['mu1']:.4f}")
    print(f"    Unimodal P(0 in void) = {p_zero_void:.2e}")
    assert p_sw < 5e-3 and gmm["dbic"] > 10.0 and p_zero_void < 5e-4

# 1B. Fig. S2 local spread step across OD52 Unconv vs d-wave
od52_u_sig = np.array([v[4] for v in SINGAR_VORTICES if v[0].startswith("OD52") and v[2] < 0.21])
od52_d_sig = np.array([v[4] for v in SINGAR_VORTICES if v[0].startswith("OD52") and v[2] >= 0.21])
od52_u_sD = np.array([76.0 / 0.22 * v[2] * v[4] / 100.0 for v in SINGAR_VORTICES if v[0].startswith("OD52") and v[2] < 0.21])
od52_d_sD = np.array([76.0 / 0.22 * v[2] * v[4] / 100.0 for v in SINGAR_VORTICES if v[0].startswith("OD52") and v[2] >= 0.21])
u_mw, p_mw = stats.mannwhitneyu(od52_u_sig, od52_d_sig, alternative="greater")
print(f"\n[1B] Fig. S2 local spread step in OD52:")
print(f"  Unconv (N=12): dp/p = {np.mean(od52_u_sig):.2f}% [{np.min(od52_u_sig):.2f}, {np.max(od52_u_sig):.2f}]% | sigma_Delta = {np.mean(od52_u_sD):.2f} meV")
print(f"  d-wave (N=17): dp/p = {np.mean(od52_d_sig):.2f}% [{np.min(od52_d_sig):.2f}, {np.max(od52_d_sig):.2f}]% | sigma_Delta = {np.mean(od52_d_sD):.2f} meV")
print(f"  Mann-Whitney U = {u_mw:.1f} / {len(od52_u_sig)*len(od52_d_sig)}, one-sided p = {p_mw:.2e}")
assert u_mw == 203.0 and p_mw < 1e-5

# 1C. Fig. S8 SGS energy regression & discontinuous jump proof
ps_sgs = np.array([r[0] for r in SINGAR_SGS])
Es_sgs = np.array([r[1] for r in SINGAR_SGS])
reg_sgs = stats.linregress(ps_sgs, Es_sgs)
p_sgs_zero = -reg_sgs.intercept / reg_sgs.slope
n_s = len(ps_sgs)
s_res = np.sqrt(np.sum((Es_sgs - (reg_sgs.intercept + reg_sgs.slope * ps_sgs))**2) / (n_s - 2))
xbar = np.mean(ps_sgs)
Sxx = np.sum((ps_sgs - xbar)**2)
var_b = s_res**2 / Sxx
var_a = s_res**2 * (1.0 / n_s + xbar**2 / Sxx)
cov_ab = -xbar * s_res**2 / Sxx
sig_p0 = np.sqrt((var_a + 2.0 * p_sgs_zero * cov_ab + p_sgs_zero**2 * var_b) / reg_sgs.slope**2)
esgs_edge = Es_sgs[ps_sgs >= 0.197]
print(f"\n[1C] Fig. S8 vortex-core SGS energy trend (N=18):")
print(f"  E_SGS(p_Huf) = ({reg_sgs.slope:.2f} +/- {reg_sgs.stderr:.2f})*p + {reg_sgs.intercept:.2f} meV (R^2={reg_sgs.rvalue**2:.3f}, p={reg_sgs.pvalue:.2e})")
print(f"  Values at void edge (p_Huf in [0.197, 0.200], N={len(esgs_edge)}): mean={np.mean(esgs_edge):.2f} meV, range=[{np.min(esgs_edge):.2f}, {np.max(esgs_edge):.2f}] meV")
print(f"  Extrapolated E_SGS = 0 intercept: p_Huf = {p_sgs_zero:.3f} +/- {sig_p0:.3f} (incompatible with 0.21 at {(p_sgs_zero-0.21)/sig_p0:.2f} sigma)")
assert abs(p_sgs_zero - 0.335) < 0.005 and (p_sgs_zero - 0.21) / sig_p0 > 2.4

# 1D. Multi-calibration recalibration of Singar's d-wave ZBCP onset & OD52 min gap
d_onset = hufner_to_delta(0.2190, 152.0)         # 17.618 meV
d_onset_lo = hufner_to_delta(0.2190, 144.0)      # Hufner 152 - 8 meV
d_onset_hi = hufner_to_delta(0.2190, 160.0)      # Hufner 152 + 8 meV
d_min = hufner_to_delta(0.2370, 152.0)           # 11.400 meV

# Calibration 1: Benhabib/Loret Raman App. B (1403.7620, 2003.08957):
#   Tc [K] = 2*Delta [cm^-1] / 8.2 + 28.6 = (2*8.06554/8.2)*Delta [meV] + 28.6
slope_bl = 2.0 * 8.06554 / 8.2
Tc_on_1 = slope_bl * d_onset + 28.6
Tc_on_1_lo = slope_bl * d_onset_lo + 28.6
Tc_on_1_hi = slope_bl * d_onset_hi + 28.6
Tc_min_1 = slope_bl * d_min + 28.6
p90_on_1 = presland_p(Tc_on_1, 90.0)
p90_on_1_err = 0.5 * abs(presland_p(Tc_on_1_lo, 90.0) - presland_p(Tc_on_1_hi, 90.0))

# Calibration 2: Direct empirical regression on published overdoped Bi-2212 ARPES + Raman
# (Vishik 1209.6514: OD80=24, OD71=20, OD65=16 meV; He 2009.10932: OD66=16 meV;
#  Loret 2003.08957/Benhabib 1403.7620: OD77=24.4, OD62=17.0, OD47=9.3 meV)
pub_D = np.array([24.0, 20.0, 16.0, 16.0, 24.4, 17.0, 9.3])
pub_Tc = np.array([80.0, 71.0, 65.0, 66.0, 77.0, 62.0, 47.0])
reg_emp = stats.linregress(pub_D, pub_Tc)
Tc_on_2 = reg_emp.slope * d_onset + reg_emp.intercept
Tc_min_2 = reg_emp.slope * d_min + reg_emp.intercept

print(f"\n[1D] Recalibration of Singar d-wave ZBCP onset (p_Huf=0.2190 -> Delta={d_onset:.2f} +/- {0.5*(d_onset_hi-d_onset_lo):.2f} meV):")
print(f"  Cal 1 (Benhabib/Loret Raman App. B, Tc = {slope_bl:.4f}*Delta + 28.6):")
print(f"    Min-gap OD52 (Delta={d_min:.2f} meV) -> Tc_loc = {Tc_min_1:.1f} K (bulk = 52.0 K), p_Pr90 = {presland_p(Tc_min_1,90):.4f}, p_Pr95 = {presland_p(Tc_min_1,95):.4f}")
print(f"    ZBCP onset   (Delta={d_onset:.2f} meV) -> Tc_loc = {Tc_on_1:.1f} +/- {0.5*(Tc_on_1_hi-Tc_on_1_lo):.1f} K")
print(f"      -> p_Pr(90) = {p90_on_1:.4f} +/- {p90_on_1_err:.4f}, p_Pr(91) = {presland_p(Tc_on_1,91):.4f}, p_Pr(95) = {presland_p(Tc_on_1,95):.4f}")
print(f"  Cal 2 (Joint overdoped ARPES+Raman fit, N=7, R^2={reg_emp.rvalue**2:.4f}, Tc = {reg_emp.slope:.3f}*Delta + {reg_emp.intercept:.2f}):")
print(f"    Min-gap OD52 -> Tc_loc = {Tc_min_2:.1f} K (bulk = 52.0 K), p_Pr90 = {presland_p(Tc_min_2,90):.4f}")
print(f"    ZBCP onset   -> Tc_loc = {Tc_on_2:.1f} K -> p_Pr(90) = {presland_p(Tc_on_2,90):.4f}, p_Pr(91) = {presland_p(Tc_on_2,91):.4f}, p_Pr(95) = {presland_p(Tc_on_2,95):.4f}")
assert abs(Tc_min_1 - 52.0) < 1.5 and abs(Tc_min_2 - 52.0) < 1.5
assert 0.217 <= p90_on_1 <= 0.223 and 0.220 <= presland_p(Tc_on_1, 95.0) <= 0.226


# ============================================================================
# PART 2: UNIFIED 6-CUPRATE TIGHT-BINDING, LUTTINGER & LIFSHITZ ATLAS
# ============================================================================
print("\n" + "=" * 78)
print("PART 2: UNIFIED 6-CUPRATE TIGHT-BINDING, LUTTINGER-COUNT & LIFSHITZ ATLAS")
print("=" * 78)

def luttinger_2d(E_func, N=1024):
    k = (np.arange(N) + 0.5) * (np.pi / N)
    kx, ky = np.meshgrid(k, k, indexing="ij")
    return 1.0 - 2.0 * np.mean(E_func(kx, ky) < 0.0)

def luttinger_3d(E_func_3d, Nxy=256, Nz=32):
    kxy = (np.arange(Nxy) + 0.5) * (np.pi / Nxy)
    kzs = (np.arange(Nz) + 0.5) * (np.pi / Nz)
    kx, ky = np.meshgrid(kxy, kxy, indexing="ij")
    ps = np.array([1.0 - 2.0 * np.mean(E_func_3d(kx, ky, kz) < 0.0) for kz in kzs])
    return float(np.mean(ps)), float(np.min(ps)), float(np.max(ps))

# 2A. Bi-2212 Presland Tc_max sensitivity
tcmax_list = [89.3, 90.0, 91.0, 95.0, 96.0]
spread_85 = max(presland_p(85.0, tm) for tm in tcmax_list) - min(presland_p(85.0, tm) for tm in tcmax_list)
spread_62 = max(presland_p(62.0, tm) for tm in tcmax_list) - min(presland_p(62.0, tm) for tm in tcmax_list)
print(f"\n[2A] Bi-2212 Presland Tc_max sensitivity across Tc_max in {tcmax_list} K:")
print(f"  At Tc = 85 K (near p*=0.19): p in [{presland_p(85,89.3):.4f}, {presland_p(85,96):.4f}], spread dp = {spread_85:.4f}")
print(f"  At Tc = 62 K (near p_FS=0.224): p in [{presland_p(62,89.3):.4f}, {presland_p(62,96):.4f}], spread dp = {spread_62:.4f}")
assert abs(spread_85 - 0.0131) < 2e-4

# 2B. Bi-2212 Drozdov 2018 (Table I) & Loret 2018 (Fig. 3 caption)
print("\n[2B] Bi-2212 exact Luttinger integrals & grid convergence:")
# Convergence check on Drozdov OD67
conv_vals = []
for N in [256, 512, 1024, 2048]:
    e_ab = lambda kx, ky: 430 - 720*(np.cos(kx)+np.cos(ky)) + 432*np.cos(kx)*np.cos(ky) - 72*(np.cos(2*kx)+np.cos(2*ky)) + 27*(np.cos(kx)-np.cos(ky))**2
    e_bb = lambda kx, ky: 430 - 720*(np.cos(kx)+np.cos(ky)) + 432*np.cos(kx)*np.cos(ky) - 72*(np.cos(2*kx)+np.cos(2*ky)) - 27*(np.cos(kx)-np.cos(ky))**2
    conv_vals.append(0.5 * (luttinger_2d(e_ab, N) + luttinger_2d(e_bb, N)))
assert abs(conv_vals[2] - conv_vals[3]) < 5e-5
print(f"  Grid convergence (Drozdov OD67): N=256..2048 -> {[f'{v:.6f}' for v in conv_vals]} (|p_1024-p_2048|={abs(conv_vals[2]-conv_vals[3]):.1e})")

# Drozdov full table + AB Lifshitz
droz_data = [
    ("UD30", 30.0, "UD", 340, 390, 120, 45, 108),
    ("UD78", 78.0, "UD", 330, 350, 100, 45, 95),
    ("OD91", 91.0, "OD", 405, 360, 108, 36, 108),
    ("OD67", 67.0, "OD", 430, 360, 108, 36, 108),
    ("OD35", 35.0, "OD", 445, 360, 108, 36, 108),
    ("OD0",   0.0, "OD", 467, 360, 108, 36, 108),
]
for nm, Tc, sd, mu, t, tp, tpp, tperp in droz_data:
    eab = lambda kx, ky: mu - 2*t*(np.cos(kx)+np.cos(ky)) + 4*tp*np.cos(kx)*np.cos(ky) - 2*tpp*(np.cos(2*kx)+np.cos(2*ky)) + 0.25*tperp*(np.cos(kx)-np.cos(ky))**2
    ebb = lambda kx, ky: mu - 2*t*(np.cos(kx)+np.cos(ky)) + 4*tp*np.cos(kx)*np.cos(ky) - 2*tpp*(np.cos(2*kx)+np.cos(2*ky)) - 0.25*tperp*(np.cos(kx)-np.cos(ky))**2
    pab, pbb = luttinger_2d(eab), luttinger_2d(ebb)
    pavg = 0.5*(pab + pbb)
    ppr = presland_p(Tc, 91.0, sd)
    evh = mu - 4*tp - 4*tpp + tperp
    print(f"  Drozdov {nm:<4}: p_Pr91={ppr:.4f}, p_L={pavg:.4f} (AB={pab:.4f}, BB={pbb:.4f}, dp={pavg-ppr:+.4f}), E_AB(pi,0)={evh:+.1f} meV")

mu_fs_dr = 4*108 + 4*36 - 108  # 468 meV
p_fs_dr = 0.5*(luttinger_2d(lambda x,y: mu_fs_dr - 720*(np.cos(x)+np.cos(y)) + 432*np.cos(x)*np.cos(y) - 72*(np.cos(2*x)+np.cos(2*y)) + 27*(np.cos(x)-np.cos(y))**2) +
               luttinger_2d(lambda x,y: mu_fs_dr - 720*(np.cos(x)+np.cos(y)) + 432*np.cos(x)*np.cos(y) - 72*(np.cos(2*x)+np.cos(2*y)) - 27*(np.cos(x)-np.cos(y))**2))
print(f"  Drozdov AB Lifshitz (mu=468 meV): p_L(avg) = {p_fs_dr:.4f}")

# Loret 2018 Fig. 3 caption TB
e_bb_lor = lambda x, y: 0.416 - 0.653*(np.cos(x)+np.cos(y)) + 0.542*np.cos(x)*np.cos(y)
p_bb_lor = luttinger_2d(e_bb_lor)
p_ab_77 = luttinger_2d(lambda x, y: 0.451 - 0.653*(np.cos(x)+np.cos(y)) + 0.463*np.cos(x)*np.cos(y))
p_ab_47 = luttinger_2d(lambda x, y: 0.451 - 0.630*(np.cos(x)+np.cos(y)) + 0.450*np.cos(x)*np.cos(y))
lam_fs = (0.463 - 0.451) / (0.463 - 0.450)
t01_fs = -0.653 + lam_fs * (-0.630 + 0.653)
p_ab_fs_lor = luttinger_2d(lambda x, y: 0.451 + t01_fs*(np.cos(x)+np.cos(y)) + 0.451*np.cos(x)*np.cos(y))
p_avg_fs_lor = 0.5 * (p_ab_fs_lor + p_bb_lor)
print(f"  Loret OD77K (p_Pr90=0.201): p_AB={p_ab_77:.4f}, p_BB={p_bb_lor:.4f}, p_L={0.5*(p_ab_77+p_bb_lor):.4f} (dp={0.5*(p_ab_77+p_bb_lor)-0.201:+.4f}, E_AB=-12 meV)")
print(f"  Loret OD47K (p_Pr90=0.236): p_AB={p_ab_47:.4f}, p_BB={p_bb_lor:.4f}, p_L={0.5*(p_ab_47+p_bb_lor):.4f} (dp={0.5*(p_ab_47+p_bb_lor)-0.236:+.4f}, E_AB=+1 meV)")
print(f"  Loret AB Lifshitz (E_AB=0): p_AB={p_ab_fs_lor:.4f}, p_BB={p_bb_lor:.4f}, p_L(avg)={p_avg_fs_lor:.4f}")
assert abs(p_avg_fs_lor - 0.2620) < 5e-4

# 2C. Comparison cuprates (Nd-LSCO Fang ADMR, LSCO Horio & Zhong, Eu-LSCO Horio, Bi-2201 Valla, Tl-2201 Horio)
print("\n[2C] Comparison cuprates 2D/3D Luttinger counts & Lifshitz dopings:")
cuprates_3d = [
    ("Nd-LSCO p=0.24 (Fang 2022 ADMR)", 0.240, -0.1364, 0.0682, 0.0651, -0.8243),
    ("LSCO x=0.22 (Horio 2018 ARPES)",  0.220, -0.1200, 0.0600, 0.0700, -0.9300),
    ("LSCO x_QCM=0.18 (Zhong 2022)",    0.180, -0.1340, 0.0670, 0.0300, -0.8050),
    ("Eu-LSCO x=0.21 (Horio 2018)",     0.210, -0.1400, 0.0700, 0.0700, -0.9500),
    ("Tl-2201 Tc=20K (Horio 2018)",     0.286, -0.2800, 0.1400, 0.0150, -1.4400),
]
for nm, pnom, tp, tpp, tz, mu_n in cuprates_3d:
    e3d = lambda x, y, z: -mu_n - 2*(np.cos(x)+np.cos(y)) - 4*tp*np.cos(x)*np.cos(y) - 2*tpp*(np.cos(2*x)+np.cos(2*y)) - 2*tz*np.cos(x/2)*np.cos(y/2)*np.cos(z)*(np.cos(x)-np.cos(y))**2
    p3, pmin, pmax = luttinger_3d(e3d, Nxy=256, Nz=32)
    mu_fs = 4*tp - 4*tpp
    p_fs = luttinger_2d(lambda x, y: -mu_fs - 2*(np.cos(x)+np.cos(y)) - 4*tp*np.cos(x)*np.cos(y) - 2*tpp*(np.cos(2*x)+np.cos(2*y)), N=1024)
    print(f"  {nm:<32}: p_nom={pnom:.3f}, p_L(3D)={p3:.4f} (kz range [{pmin:.3f},{pmax:.3f}]), dp={p3-pnom:+.4f}, p_FS(2D)={p_fs:.4f}")
    if "Fang" in nm:
        assert abs(p3 - 0.2396) < 5e-4 and abs(p_fs - 0.2292) < 5e-4
    if "Tl-2201" in nm:
        assert abs(p_fs - 0.5750) < 1e-3

# Bi-2201 Valla 2021 Table I
valla_rows = [
    ("Bi-2201 Tc=20K",  0.420, 0.36, 0.10, 0.036),
    ("Bi-2201 Tc=0K",   0.490, 0.36, 0.10, 0.036),
    ("Bi-2201 O3-ann",  0.545, 0.37, 0.10, 0.036),
]
for nm, mu, t, tp, tpp in valla_rows:
    pL = luttinger_2d(lambda x, y: mu - 2*t*(np.cos(x)+np.cos(y)) + 4*tp*np.cos(x)*np.cos(y) - 2*tpp*(np.cos(2*x)+np.cos(2*y)))
    print(f"  {nm:<32}: p_L={pL:.4f}, E(pi,0)={(mu-4*tp-4*tpp)*1000:+.1f} meV")
p_fs_2201 = luttinger_2d(lambda x, y: 0.544 - 0.73*(np.cos(x)+np.cos(y)) + 0.40*np.cos(x)*np.cos(y) - 0.072*(np.cos(2*x)+np.cos(2*y)))
print(f"  Bi-2201 Valla Lifshitz (mu=0.544): p_FS = {p_fs_2201:.4f}")
assert abs(p_fs_2201 - 0.4512) < 5e-4


# ============================================================================
# PART 3: THERMODYNAMIC & SPECTROSCOPIC DISCRIMINATION OF THE 3 TOPOLOGIES
# ============================================================================
print("\n" + "=" * 78)
print("PART 3: THERMODYNAMIC & SPECTRAL DISCRIMINATION OF PHASE-DIAGRAM TOPOLOGIES")
print("=" * 78)

# 3A. Bilayer DOS & B1g selectivity on Loret 2018 TB
def compute_bilayer_dos(N=1024, eta=2.0):
    k = (np.arange(N) + 0.5) * (np.pi / N)
    kx, ky = np.meshgrid(k, k, indexing="ij")
    cx, cy = np.cos(kx), np.cos(ky)
    eps_AB = -653.0*(cx + cy) + 463.0*(cx*cy + 1.0)
    eps_BB = -653.0*(cx + cy) + 542.0*(cx*cy + 1.0) - 114.0
    w_B1g = 0.25 * (cx - cy)**2
    E_g = np.linspace(-600.0, 600.0, 1201)
    dE = E_g[1] - E_g[0]
    edges = np.concatenate(([E_g[0] - 0.5*dE], E_g + 0.5*dE))
    def hist(eps, weights=None):
        c, _ = np.histogram(eps.ravel(), bins=edges, weights=None if weights is None else weights.ravel())
        r = c / (N * N * dE)
        kx_ker = np.arange(-int(5*eta/dE), int(5*eta/dE) + 1) * dE
        ker = np.exp(-0.5 * (kx_ker / eta)**2)
        ker /= np.sum(ker)
        return np.convolve(r, ker, mode="same")
    return E_g, hist(eps_AB), hist(eps_BB), hist(eps_AB, w_B1g), hist(eps_BB, w_B1g)

E_dos, rho_AB, rho_BB, rho_AB_B1g, rho_BB_B1g = compute_bilayer_dos()
idx_vh0 = np.argmin(np.abs(E_dos - 0.0))
idx_vh8 = np.argmin(np.abs(E_dos - 8.0))
frac_tot_0 = rho_AB[idx_vh0] / (rho_AB[idx_vh0] + rho_BB[idx_vh0])
frac_b1g_0 = rho_AB_B1g[idx_vh0] / (rho_AB_B1g[idx_vh0] + rho_BB_B1g[idx_vh0])
frac_b1g_8 = rho_AB_B1g[idx_vh8] / (rho_AB_B1g[idx_vh8] + rho_BB_B1g[idx_vh8])
print(f"\n[3A] Bi-2212 bilayer selectivity (Loret 2018 TB, eta=2 meV):")
print(f"  At E_vHs^AB = -8 meV (p=0.209): AB frac(tot) = {100*rho_AB[idx_vh8]/(rho_AB[idx_vh8]+rho_BB[idx_vh8]):.1f}%, AB frac(B1g) = {100*frac_b1g_8:.1f}%")
print(f"  At E_vHs^AB =  0 meV (p_FS)   : AB frac(tot) = {100*frac_tot_0:.1f}%, AB frac(B1g) = {100*frac_b1g_0:.1f}%")
assert frac_b1g_0 > 0.78 and frac_tot_0 > 0.69

# 3B. Exact Fermi-window entropy theorem
def fermi_entropy_gamma(E_meV, N_meV, T_arr):
    dE = E_meV[1] - E_meV[0]
    S_out = np.zeros(len(T_arr), dtype=float)
    G_out = np.zeros(len(T_arr), dtype=float)
    pref = R_GAS * 1000.0
    for i, T in enumerate(T_arr):
        xc = np.clip(E_meV / (KB_MEV * T), -60.0, 60.0)
        f = 1.0 / (np.exp(xc) + 1.0)
        ax = np.abs(xc)
        wS = np.log1p(np.exp(-ax)) + ax / (np.exp(ax) + 1.0)
        wG = (xc**2) * f * (1.0 - f)
        S_out[i] = pref * np.sum(N_meV * wS) * dE
        G_out[i] = pref / T * np.sum(N_meV * wG) * dE
    return S_out, G_out

E_flat = np.linspace(-1000.0, 1000.0, 4001)
N_flat = np.full_like(E_flat, 2.0e-3)
_, G_flat = fermi_entropy_gamma(E_flat, N_flat, np.array([100.0]))
rel_err_flat = abs(G_flat[0] - GAMMA_CONV_CU * 2.0) / (GAMMA_CONV_CU * 2.0)
assert rel_err_flat < 1e-12

# T-independent triangular E* = 20 meV, f_arc = 0.30, N0 = 3.0e-3 / meV / Cu
N0_cu, E_st, f_arc = 3.0e-3, 20.0, 0.30
N_V = N0_cu * (f_arc + (1.0 - f_arc) * np.minimum(np.abs(E_flat) / E_st, 1.0))
Ts_ent = np.array([100.0, 150.0, 300.0])
S_b, G_b = fermi_entropy_gamma(E_flat, np.full_like(E_flat, N0_cu), Ts_ent)
S_v, G_v = fermi_entropy_gamma(E_flat, N_V, Ts_ent)
dS_inf = R_GAS * 1000.0 * np.log(2.0) * (1.0 - f_arc) * N0_cu * E_st
r150, r300 = (S_b[1] - S_v[1]) / dS_inf, (S_b[2] - S_v[2]) / dS_inf
dg150, dg300 = (G_v[1] - G_b[1]) / G_b[1], (G_v[2] - G_b[2]) / G_b[2]
print(f"\n[3B] Exact Fermi-window entropy theorem (flat-DOS rel err = {rel_err_flat:.2e}):")
print(f"  T-independent E*=20 meV (f_arc=0.30): Delta_S_inf = {dS_inf:.2f} mJ/(mol-Cu K)")
print(f"  At T=150 K: unrecovered dS/dS_inf = {r150:.4f} (93.6%), dgamma/gamma0 = {dg150:+.4f} (-2.6%)")
print(f"  At T=300 K: unrecovered dS/dS_inf = {r300:.4f} (98.3%), dgamma/gamma0 = {dg300:+.4f} (-0.4%)")
assert r150 > 0.935 and r300 > 0.982 and abs(dg300) < 0.005

# 3C. Exact Norman antinodal spectral gap-filling identity: (E*)^2 = G0^3 / (G1 + 2*G0)
def norman_A(w, Estar, G1, G0):
    return -np.imag(1.0 / (w + 1j*G1 - Estar**2 / (w + 1j*G0))) / np.pi

print(f"\n[3C] Exact Norman spectral gap-filling identity: (E*)^2 = G0^3 / (G1 + 2*G0):")
for ratio in [0.5, 1.0, 2.0]:
    G0_an = np.sqrt(ratio + 2.0) * 20.0
    # Numerically solve d^2 A / dw^2 |_{w=0} = 0 by 4th-order central difference (dw = 1e-2)
    def d2A0(G0):
        dw = 5e-2
        a0 = norman_A(0.0, 20.0, ratio*G0, G0)
        a1 = norman_A(dw, 20.0, ratio*G0, G0)
        a2 = norman_A(2*dw, 20.0, ratio*G0, G0)
        return (-2*a2 + 32*a1 - 30*a0) / (12.0 * dw**2)
    G0_num = optimize.brentq(d2A0, 10.0, 80.0)
    err = abs(G0_num - G0_an) / G0_an
    print(f"  G1/G0 = {ratio:.1f}: analytical G0_crit/E* = {np.sqrt(ratio+2):.6f}, numerical = {G0_num/20.0:.6f} (rel err {err:.2e})")
    assert err < 1e-8

# 3D. Exact Bi-2212 thermodynamic exclusion bounds on reentrant PG (p in [0.1944, 0.2093])
print(f"\n[3D] Bi-2212 thermodynamic upper bounds E*_max on reentrant PG at T = 100 K (Tallon Table I):")
for p_lbl, evhs in [(0.1944, 18.0), (0.2030, 14.0), (0.2093, 8.0)]:
    E_sh = E_dos - evhs
    m = (E_sh >= -400.0) & (E_sh <= 400.0)
    Em, Nab, Nbb = E_sh[m], rho_AB[m], rho_BB[m]
    Ntot = Nab + Nbb
    S0_100 = fermi_entropy_gamma(Em, Ntot, np.array([100.0]))[0][0]
    for mode, ab_only in [("AB-only", True), ("Full bilayer", False)]:
        def dST(Estar):
            if Estar <= 1e-6: return 0.0
            fg = 0.35 + 0.65 * np.minimum(np.abs(Em) / Estar, 1.0)
            Ng = Nab * fg + Nbb if ab_only else Ntot * fg
            Sg = fermi_entropy_gamma(Em, Ng, np.array([100.0]))[0][0]
            return (S0_100 - Sg) / (100.0 * GAT_PER_CU)
        b03 = optimize.brentq(lambda e: dST(e) - 0.03, 0.0, 80.0)
        b05 = optimize.brentq(lambda e: dST(e) - 0.05, 0.0, 80.0)
        s15 = dST(15.0)
        print(f"  p={p_lbl:.4f} (EvHs=-{evhs:2.0f} meV) | {mode:<12}: E*_max(0.03/0.05 mJ/g.at.K^2) = {b03:.2f} / {b05:.2f} meV | sig(15 meV) = {s15:.3f}")
        if not ab_only:
            assert b05 < 5.5 and s15 > 0.125
        else:
            assert b05 < 9.2 and s15 > 0.075

# 3E. AB vHs amplification of d-wave pairing fluctuations (N_dwave / <vx^2> at T=70 K)
Nk = 1024
k = (np.arange(Nk) + 0.5) * (np.pi / Nk)
kx, ky = np.meshgrid(k, k, indexing="ij")
cx, cy, sx = np.cos(kx), np.cos(ky), np.sin(kx)
eAB = -0.653*(cx + cy) + 0.463*(cx*cy + 1.0)
eBB = -0.653*(cx + cy) + 0.542*(cx*cy + 1.0) - 0.114
vxAB = 0.653*sx - 0.463*sx*cy
vxBB = 0.653*sx - 0.542*sx*cy
wd = 0.25 * (cx - cy)**2
kT_eV = KB_MEV * 70.0 * 1e-3

fluc_ratios = {}
for evhs_meV in [55, 23, 14, 7, 0, -10]:
    ef = evhs_meV * 1e-3
    def fp(eps):
        x = np.clip((eps - ef) / kT_eV, -50.0, 50.0)
        ex = np.exp(x)
        return ex / ((ex + 1.0)**2 * kT_eV)
    wab, wbb = fp(eAB), fp(eBB)
    Nd = np.mean(wab * wd) + np.mean(wbb * wd)
    Dx = np.mean(wab * vxAB**2) + np.mean(wbb * vxBB**2)
    fluc_ratios[-evhs_meV] = (Nd, Dx, Nd / Dx, np.mean(wab * wd) / Nd)

surge = fluc_ratios[0][2] / fluc_ratios[-55][2]
print(f"\n[3E] AB vHs pairing-fluctuation surge (T=70 K, Loret bilayer TB):")
for e_an in [-55, -23, -14, -7, 0, +10]:
    Nd, Dx, rat, abf = fluc_ratios[e_an]
    print(f"  E_vHs^AB = {e_an:+3d} meV: N_dwave={Nd:.3f}, <vx^2>={Dx:.4f}, N_d/<vx^2>={rat:.3f}, AB_dwave={100*abf:.1f}%")
print(f"  Peak-to-optimal surge (-55 -> 0 meV): {surge:.2f}x (peaks strictly at E_vHs^AB = 0)")
assert surge > 1.95 and fluc_ratios[0][2] > fluc_ratios[-7][2] and fluc_ratios[0][2] > fluc_ratios[10][2]


# ============================================================================
# PART 4: REAL-SPACE LATTICE BdG VORTEX-CORE LDOS ACROSS p_FS^AB (KPM)
# ============================================================================
print("\n" + "=" * 78)
print("PART 4: LATTICE BdG VORTEX-CORE LDOS ACROSS Bi-2212 AB LIFSHITZ TRANSITION")
print("=" * 78)
t_bdg0 = time.time()

def build_bdg_spin(L, t, tp, tpp, mu, Delta0, xi, spin=1,
                   M_AF=0.0, V_CDW=0.0, phi_cdw=0.0, V_ddw=0.0, r_comp=8.0):
    N = L * L
    cx = cy = L // 2
    idx = np.arange(N).reshape(L, L)
    ix = np.arange(L)[:, None] - cx
    iy = np.arange(L)[None, :] - cy
    f_comp = np.exp(-(ix**2 + iy**2) / r_comp**2)

    rows_h, cols_h, vals_h = [], [], []
    diag = np.full((L, L), -mu, dtype=np.complex128)
    if M_AF != 0.0:
        diag += spin * M_AF * f_comp * np.where((ix + iy) % 2 == 0, 1.0, -1.0)
    if V_CDW != 0.0:
        diag += V_CDW * f_comp * (np.cos(0.5*np.pi*ix + phi_cdw) + np.cos(0.5*np.pi*iy + phi_cdw))
    rows_h.append(idx.ravel()); cols_h.append(idx.ravel()); vals_h.append(diag.ravel())

    for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
        i0 = np.arange(max(0,-dx), min(L, L-dx))
        j0 = np.arange(max(0,-dy), min(L, L-dy))
        I, J = np.meshgrid(i0, j0, indexing="ij")
        v = np.full(I.size, -t, dtype=np.complex128)
        if V_ddw != 0.0:
            xm, ym = I + 0.5*dx - cx, J + 0.5*dy - cy
            fm = np.exp(-(xm**2 + ym**2) / r_comp**2)
            sgn = np.where((I + J) % 2 == 0, 1.0, -1.0) * (1 if dy == 0 else -1)
            v = v + 1j * (V_ddw / 4.0) * (fm * sgn).ravel()
        rows_h.append(idx[I, J].ravel()); cols_h.append(idx[I+dx, J+dy].ravel()); vals_h.append(v)

    for dx, dy, hop in [(1,1,tp),(1,-1,tp),(-1,1,tp),(-1,-1,tp),
                        (2,0,tpp),(-2,0,tpp),(0,2,tpp),(0,-2,tpp)]:
        if hop == 0.0: continue
        i0 = np.arange(max(0,-dx), min(L, L-dx))
        j0 = np.arange(max(0,-dy), min(L, L-dy))
        I, J = np.meshgrid(i0, j0, indexing="ij")
        rows_h.append(idx[I, J].ravel()); cols_h.append(idx[I+dx, J+dy].ravel())
        vals_h.append(np.full(I.size, -hop, dtype=np.complex128))

    H_kin = sparse.csr_matrix((np.concatenate(vals_h), (np.concatenate(rows_h), np.concatenate(cols_h))),
                              shape=(N, N), dtype=np.complex128)

    rows_d, cols_d, vals_d = [], [], []
    for dx, dy, sgn_d in [(1,0,1.0), (-1,0,1.0), (0,1,-1.0), (0,-1,-1.0)]:
        i0 = np.arange(max(0,-dx), min(L, L-dx))
        j0 = np.arange(max(0,-dy), min(L, L-dy))
        I, J = np.meshgrid(i0, j0, indexing="ij")
        xm, ym = I + 0.5*dx - cx, J + 0.5*dy - cy
        rm = np.sqrt(xm**2 + ym**2)
        amp = (Delta0 / 4.0) * sgn_d * np.tanh(rm / xi) * np.exp(1j * np.arctan2(ym, xm))
        rows_d.append(idx[I, J].ravel()); cols_d.append(idx[I+dx, J+dy].ravel()); vals_d.append(amp.ravel())
    D_mat = sparse.csr_matrix((np.concatenate(vals_d), (np.concatenate(rows_d), np.concatenate(cols_d))),
                              shape=(N, N), dtype=np.complex128)
    # Exact symmetry assertions: Hermitian kinetic/competing block & spin-singlet pairing (D = D^T)
    assert np.max(np.abs((H_kin - H_kin.conj().T).data)) < 1e-12 if (H_kin - H_kin.conj().T).nnz else True
    assert np.max(np.abs((D_mat - D_mat.T).data)) < 1e-12 if (D_mat - D_mat.T).nnz else True
    return H_kin, D_mat

def kpm_vortex_ldos(L, t, tp, tpp, mu, Delta0, xi, E_grid, M=2500, **kw):
    """Exact spin-summed STM LDOS at vortex center using Chebyshev KPM + Jackson kernel."""
    H_up, D = build_bdg_spin(L, t, tp, tpp, mu, Delta0, xi, spin=+1, **kw)
    spin_split = (kw.get("M_AF", 0.0) != 0.0)
    H_dn = build_bdg_spin(L, t, tp, tpp, mu, Delta0, xi, spin=-1, **kw)[0] if spin_split else H_up
    N = L * L
    c0 = (L // 2) * L + (L // 2)
    H_bdg = sparse.bmat([[H_up, D], [D.conj().T, -H_dn.conj()]], format="csr")
    scale = (4*abs(t) + 4*abs(tp) + 4*abs(tpp) + abs(mu) + abs(Delta0)
             + 2*abs(kw.get("M_AF",0)) + 2*abs(kw.get("V_CDW",0)) + abs(kw.get("V_ddw",0)) + 150.0)
    Hs = H_bdg * (1.0 / scale)

    def eval_vec(site_idx):
        v0 = np.zeros(2*N, dtype=np.complex128)
        v0[site_idx] = 1.0
        v1 = Hs.dot(v0)
        mus = np.empty(M, dtype=np.float64)
        mus[0] = 1.0
        mus[1] = float(np.real(v1[site_idx]))
        vm2, vm1 = v0, v1
        for m in range(2, M):
            vm = 2.0 * Hs.dot(vm1) - vm2
            mus[m] = float(np.real(vm[site_idx]))
            vm2, vm1 = vm1, vm
        m_arr = np.arange(M)
        g_j = ((M - m_arr + 1)*np.cos(np.pi*m_arr/(M+1)) + np.sin(np.pi*m_arr/(M+1))/np.tan(np.pi/(M+1)))/(M+1)
        x = E_grid / scale
        th = np.arccos(np.clip(x, -0.999999, 0.999999))
        w = g_j * mus
        w[1:] *= 2.0
        rho = (w @ np.cos(np.outer(m_arr, th))) / (np.pi * scale * np.sqrt(np.maximum(1.0 - x*x, 1e-12)))
        return rho

    rho_p = eval_vec(c0)
    if not spin_split:
        return 2.0 * rho_p
    else:
        rho_h = eval_vec(N + c0)[::-1]  # spin-down electron LDOS at +E == hole component at -E
        return rho_p + rho_h

E_bdg = np.linspace(-30.0, 30.0, 241)
i0_bdg = 120
sub_m = np.abs(E_bdg) <= 10.0

def summarize_ldos(rho):
    v0 = rho[i0_bdg]
    sE, sr = E_bdg[sub_m], rho[sub_m]
    pk = float(np.max(sr))
    epk = float(sE[np.argmax(sr)])
    ratio = float(v0 / pk)
    split = (ratio < 0.90) and (abs(epk) >= 2.0)
    return v0, epk, ratio, split

# 4A. Pure d-wave Lifshitz sweep on BOTH Loret 2018 & Drozdov 2018 AB dispersions
t_L, tp_L = 326.5, -115.75
t_D, tp_D, tpp_D = 360.0, -94.5, 29.25  # Drozdov AB: t'_eff = -108 + 108/8, t''_eff = +36 - 108/16

print("\n[4A] Pure d-wave vortex across AB Lifshitz transition (L=55, M=2500, xi=6, D0=20 meV):")
print(f"  {'TB Model':<10} {'E_AB(pi,0)':>10} {'LDOS(0)':>9} {'E_pk(meV)':>10} {'v0/pk':>7} {'Split?':>7}")
for tb_nm, t, tp, tpp, e_list in [
    ("Loret18",   t_L, tp_L, 0.0,   [-25.0, -12.0, 0.0, +12.0]),
    ("Drozdov18", t_D, tp_D, tpp_D, [-25.0, -12.0, 0.0, +12.0]),
]:
    for e_an in e_list:
        mu = 4.0*tp - 4.0*tpp - e_an  # exact E(pi,0) = 4*tp - 4*tpp - mu = e_an
        rho = kpm_vortex_ldos(55, t, tp, tpp, mu, 20.0, 6.0, E_bdg, M=2500)
        v0, epk, rat, spl = summarize_ldos(rho)
        print(f"  {tb_nm:<10} {e_an:+10.1f} {v0:9.5f} {epk:+10.2f} {rat:7.3f} {str(spl):>7}")
        assert (not spl) and rat > 0.92

# 4B. Convergence & sensitivity checks (L, M, xi, Delta_0) on Loret AB at E_AB(pi,0) = -12 meV
print("\n[4B] Convergence & parameter sensitivity (Loret AB, E_AB(pi,0) = -12 meV):")
mu_m12 = 4.0 * tp_L + 12.0
ldos_conv = {}
for tag, L, M, xi, D0 in [
    ("L=41,M=2000", 41, 2000, 6.0, 20.0),
    ("L=71,M=2500", 71, 2500, 6.0, 20.0),
    ("xi=4",        55, 2500, 4.0, 20.0),
    ("xi=9",        55, 2500, 9.0, 20.0),
    ("D0=15",       55, 2500, 6.0, 15.0),
    ("D0=25",       55, 2500, 6.0, 25.0),
]:
    rho = kpm_vortex_ldos(L, t_L, tp_L, 0.0, mu_m12, D0, xi, E_bdg, M=M)
    v0, epk, rat, spl = summarize_ldos(rho)
    ldos_conv[tag] = v0
    print(f"  {tag:<12}: LDOS(0)={v0:.5f}, E_pk={epk:+5.2f} meV, v0/pk={rat:.3f}, Split={spl}")
    assert (not spl) and rat > 0.98

# 4C. Core-nucleated competing orders (AF/SDW, 4a_0 CDW phi=0 & phi=pi, d-DW) at E_AB(pi,0) = -12 meV
print("\n[4C] Core-nucleated competing orders at E_AB(pi,0) = -12 meV (L=55, M=2500):")
comp_cases = [
    ("AF/SDW M=80 meV",          dict(M_AF=80.0)),
    ("4a_0 CDW V=60, phi=0",     dict(V_CDW=60.0, phi_cdw=0.0)),
    ("4a_0 CDW V=60, phi=pi",    dict(V_CDW=60.0, phi_cdw=np.pi)),
    ("4a_0 CDW V=80, phi=0",     dict(V_CDW=80.0, phi_cdw=0.0)),
    ("d-DW V=80 meV",            dict(V_ddw=80.0)),
]
epks_cdw = {}
for lbl, kw in comp_cases:
    rho = kpm_vortex_ldos(55, t_L, tp_L, 0.0, mu_m12, 20.0, 6.0, E_bdg, M=2500, **kw)
    v0, epk, rat, spl = summarize_ldos(rho)
    print(f"  {lbl:<24}: LDOS(0)={v0:.5f}, E_pk={epk:+6.2f} meV, v0/pk={rat:.3f}, Split={spl}")
    assert spl and rat < 0.90
    if "CDW V=60" in lbl:
        epks_cdw[lbl] = epk

# Verify checkerboard phase reversal flips SGS sign (+E <-> -E)!
assert epks_cdw["4a_0 CDW V=60, phi=0"] > 2.5 and epks_cdw["4a_0 CDW V=60, phi=pi"] < -2.0
print(f"  4a_0 CDW phase-reversal check: phi=0 -> {epks_cdw['4a_0 CDW V=60, phi=0']:+.2f} meV vs phi=pi -> {epks_cdw['4a_0 CDW V=60, phi=pi']:+.2f} meV [SIGN FLIP CONFIRMED]")

elapsed = time.time() - T_START
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED CLEANLY in {elapsed:.1f} s (BdG: {time.time()-t_bdg0:.1f} s)")
print("=" * 78)
