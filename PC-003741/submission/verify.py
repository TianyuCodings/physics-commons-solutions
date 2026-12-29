#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-003741 (PC-3741):
"Persistence of any continuum first-order chiral phase transition at nonzero chemical potential"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network or external files.
Reproduces and asserts every analytical identity, RG computation, and statistical reanalysis
reported in SOLUTION.md using verbatim published datasets from:
  - D'Ambrosio, Fromm, Kaiser & Philipsen (arXiv:2512.15418, anc/data.dat, anc/data_mui0.dat,
    Tables 1-4 and Appendix statistics tables)
  - Cuteri, Philipsen & Sciarra (arXiv:2107.12739, anc/staggered.dat, anc/wilson.dat)
  - Jin, Kuramashi, Nakamura, Takeda & Ukawa (arXiv:1411.7461, arXiv:1504.00113)
  - Kuramashi, Nakamura, Ohno & Takeda (arXiv:2001.04398, Table IV)
  - Cuteri, Goswami, Karsch et al. (arXiv:2205.12707, Tables I-II)
  - Bernhardt & Fischer (arXiv:2507.21680, Fig. 4 table)
"""

from itertools import permutations
import time
import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2

t_start = time.time()


# =============================================================================
# EMBEDDED PUBLISHED DATASETS (verbatim from arXiv sources)
# =============================================================================

# 1. D'Ambrosio, Fromm, Kaiser & Philipsen (arXiv:2512.15418, anc/data.dat):
#    Unimproved staggered fermions, Wilson gauge, mu_i = 0.81*pi*T/3 = 0.27*pi*T
#    Columns: (Nf, Nt, am_c, dam_c, beta_c, dbeta_c)
DATA_STAG_MUI = np.array([
    [1.8, 4, 0.0022602300, 0.0007546600, 5.3162234983, 0.0013265662],
    [1.9, 4, 0.0032419800, 0.0004634000, 5.3006901317, 0.0008109500],
    [2.0, 4, 0.0053565800, 0.0005945300, 5.2879083654, 0.0010664382],
    [2.1, 4, 0.0079261900, 0.0005947100, 5.2757358356, 0.0011267344],
    [2.2, 4, 0.0098348600, 0.0005880300, 5.2627750720, 0.0010976560],
    [2.3, 4, 0.0125807000, 0.0004693300, 5.2516940581, 0.0008483780],
    [3.6, 4, 0.0493791700, 0.0010633600, 5.1315106647, 0.0020182573],
    [4.0, 4, 0.0596420200, 0.0009583900, 5.0993198380, 0.0018209410],
    [4.5, 4, 0.0730598200, 0.0010757900, 5.0634983589, 0.0020386221],
    [5.0, 4, 0.0871679300, 0.0010591200, 5.0324422122, 0.0019943230],
    [6.0, 4, 0.1118619100, 0.0011811100, 4.9731996927, 0.0022834793],
    [3.0, 6, 0.0021006300, 0.0003279600, 5.2292066079, 0.0012708450],
    [3.3, 6, 0.0043311600, 0.0001995700, 5.1876630580, 0.0008415202],
    [3.6, 6, 0.0068711200, 0.0003222100, 5.1489838592, 0.0013403936],
    [4.0, 6, 0.0106616900, 0.0003420100, 5.1010031281, 0.0013885606],
    [4.5, 6, 0.0151333000, 0.0004008600, 5.0425415375, 0.0015533325],
    [5.0, 6, 0.0208231000, 0.0002523000, 4.9913335704, 0.0009667270],
    [6.0, 6, 0.0320109200, 0.0003662300, 4.8959829716, 0.0013852650],
    [4.0, 8, 0.0016377600, 0.0002566700, 5.1121639533, 0.0018295438],
    [4.5, 8, 0.0030877300, 0.0001833700, 5.0367378012, 0.0014027805],
    [5.0, 8, 0.0049906200, 0.0001667000, 4.9676410121, 0.0012144173],
    [5.5, 8, 0.0066267700, 0.0001672000, 4.8989592048, 0.0012113200],
    [6.0, 8, 0.0087852600, 0.0001856500, 4.8359265955, 0.0012939805],
])

# 2. D'Ambrosio, Fromm, Kaiser & Philipsen (arXiv:2512.15418, anc/data_mui0.dat):
#    Same action at mu_i = 0 (updated from Cuteri, Philipsen & Sciarra, arXiv:2107.12739)
DATA_STAG_MU0 = np.array([
    [2.1, 4, 0.00342985, 0.00014216, 5.23631200, 0.00029900],
    [2.2, 4, 0.00579062, 0.00014741, 5.22383600, 0.00030400],
    [2.4, 4, 0.01087651, 0.00018941, 5.20058700, 0.00037500],
    [2.6, 4, 0.01577053, 0.00022641, 5.17787900, 0.00044800],
    [2.8, 4, 0.02106339, 0.00024375, 5.15683600, 0.00047350],
    [3.0, 4, 0.02638654, 0.00044527, 5.13679300, 0.00087450],
    [4.0, 4, 0.05505267, 0.00064677, 5.05288200, 0.00125350],
    [5.0, 4, 0.08200116, 0.00075033, 4.98281400, 0.00148250],
    [6.0, 4, 0.10777310, 0.00060786, 4.92335900, 0.00123300],
    [7.0, 4, 0.13082070, 0.00083899, 4.86918600, 0.00175800],
    [8.0, 4, 0.15387100, 0.00113270, 4.82332200, 0.00238650],
    [3.0, 6, 0.00250347, 0.00032365, 5.21261300, 0.00121700],
    [3.6, 6, 0.00910079, 0.00020334, 5.13964600, 0.00074050],
    [4.0, 6, 0.01391539, 0.00015581, 5.09527700, 0.00053804],
    [4.4, 6, 0.01836573, 0.00035859, 5.05159700, 0.00121650],
    [5.0, 6, 0.02613629, 0.00027726, 4.99314100, 0.00093700],
    [6.0, 6, 0.04012285, 0.00025915, 4.90810200, 0.00086850],
    [7.0, 6, 0.05372048, 0.00026624, 4.83085900, 0.00089250],
    [4.0, 8, 0.00180000, 0.00030000, 5.09800000, 0.00150000],
    [4.4, 8, 0.00320000, 0.00050000, 5.04100000, 0.00300000],
    [5.0, 8, 0.00608329, 0.00012658, 4.96169200, 0.00079600],
    [6.0, 8, 0.01200000, 0.00150000, 4.84400000, 0.00500000],
    [7.0, 8, 0.01750000, 0.00250000, 4.73091000, 0.01409000],
])

# 3. Pseudo-critical couplings beta_pc(am) at largest simulated aspect ratio from
#    arXiv:2512.15418 Appendix Tables (nt4/nt6/nt8-statistsics-table.tex)
STAG_BETA_PC_SLOPES_DATA = {
    (4, 4.0): [(0.0500, 5.08085), (0.0550, 5.09060), (0.0600, 5.10025), (0.0650, 5.10930)],
    (4, 5.0): [(0.0750, 5.00910), (0.0850, 5.02875), (0.0950, 5.04770), (0.1050, 5.06555)],
    (4, 6.0): [(0.1000, 4.95000), (0.1150, 4.97980), (0.1300, 5.00800)],
    (6, 3.0): [(0.0010, 5.22510), (0.0020, 5.22850), (0.0030, 5.23285)],
    (6, 3.6): [(0.0050, 5.14115), (0.0075, 5.15170), (0.0100, 5.16195)],
    (6, 4.0): [(0.0075, 5.08820), (0.0100, 5.09825), (0.0125, 5.10850)],
    (6, 5.0): [(0.0175, 4.97850), (0.0210, 4.99220), (0.0250, 5.00725)],
    (6, 6.0): [(0.0300, 4.88834), (0.0340, 4.90358), (0.0380, 4.91860)],
    (8, 4.0): [(0.0010, 5.10788), (0.0015, 5.11100), (0.0020, 5.11445), (0.0025, 5.11840), (0.0030, 5.12200)],
    (8, 5.0): [(0.0040, 4.96035), (0.0050, 4.96775), (0.0060, 4.97510), (0.0075, 4.98585)],
    (8, 6.0): [(0.0060, 4.81650), (0.0080, 4.83048), (0.0100, 4.84438)],
}

# 4. O(a)-improved Wilson Nf=3 critical endpoints (Kuramashi et al. arXiv:2001.04398 Table IV):
#    Columns: (Nt, sqrt(t0)*m_PS,E, err, sqrt(t0)*T_E, err)
WILSON_KURAMASHI = np.array([
    [4.0,  0.6545, 0.0024, 0.16409, 0.00013],
    [6.0,  0.5282, 0.0012, 0.13328, 0.00023],
    [8.0,  0.3977, 0.0019, 0.11845, 0.00020],
    [10.0, 0.3023, 0.0017, 0.11154, 0.00026],
    [12.0, 0.2287, 0.0057, 0.10900, 0.00100],
])

# 5. Jin et al. (arXiv:1504.00113 Table I): Nf=3 clover Wilson Nt=6 at real a*mu
#    Columns: (a*mu, beta_E, dbeta_E, kappa_E)
WILSON_JIN15 = np.array([
    [0.00, 1.72470, 0.00100, 0.1406320],
    [0.05, 1.72249, 0.00092, 0.1406904],
    [0.10, 1.71803, 0.00076, 0.1407928],
    [0.15, 1.71372, 0.00095, 0.1408541],
    [0.16, 1.71290, 0.00110, 0.1408622],
    [0.17, 1.71190, 0.00140, 0.1408723],
    [0.18, 1.71090, 0.00200, 0.1408864],
    [0.19, 1.70950, 0.00320, 0.1409120],
])

# 6. Raw T=0 scale tables at beta=1.70, 1.73, 1.75 from Jin et al. (arXiv:1411.7461 App. A):
#    Columns: (kappa, sqrt(t0)/a, am_PS)
WILSON_RAW_SCALE = {
    1.70: np.array([
        [0.137100, 0.673734, 1.28517],
        [0.137600, 0.677520, 1.24570],
        [0.138100, 0.681240, 1.19950],
        [0.138250, 0.682770, 1.18585],
        [0.138610, 0.686080, 1.15202],
        [0.140000, 0.705367, 0.99132],
        [0.141000, 0.732070, 0.82430],
        [0.141200, 0.741150, 0.77580],
        [0.141456, 0.755980, 0.70550],
    ]),
    1.73: np.array([
        [0.139000, 0.734530, 0.96412],
        [0.139500, 0.750870, 0.88330],
        [0.140000, 0.774840, 0.77870],
        [0.140334, 0.799150, 0.68974],
        [0.140435, 0.808790, 0.65851],
        [0.140500, 0.816300, 0.63650],
        [0.141000, 0.939100, 0.33060],
    ]),
    1.75: np.array([
        [0.139000, 0.790550, 0.82237],
        [0.139500, 0.826710, 0.70170],
        [0.139529, 0.829590, 0.69470],
        [0.139669, 0.843600, 0.65690],
        [0.139700, 0.847990, 0.64517],
        [0.139850, 0.868610, 0.59293],
        [0.140242, 0.950800, 0.41760],
    ]),
}

# 7. HISQ Nf=2+1 RW endpoint data (Cuteri, Goswami, Karsch et al., arXiv:2205.12707 Table I)
HISQ_RW_H = np.array([1.0 / 27.0, 1.0 / 160.0, 1.0 / 320.0])
HISQ_RW_T = np.array([202.4, 197.3, 196.4])
HISQ_RW_DT = np.array([0.1, 0.1, 0.1])

# 8. DSE Nf=2+1 CEP data (Bernhardt & Fischer, arXiv:2507.21680 Fig. 4 table)
DSE_MPI = np.array([55.0, 80.0, 110.0, 140.0])
DSE_TCEP = np.array([115.0, 115.0, 113.0, 112.0])
DSE_MUCEP = np.array([534.0, 552.0, 594.0, 630.0])


# =============================================================================
# SECTION 1: THEOREM 1 — EXACT FIXED-Nt LATTICE-SPACING-DRIFT CURVATURE THEOREM
# =============================================================================
print("=" * 74)
print("SECTION 1: THEOREM 1 — FIXED-Nt CURVATURE-DRIFT IDENTITY & VERIFICATION")
print("=" * 74)

rng = np.random.default_rng(20261228)
max_identity_err = 0.0
for trial in range(10):
    T0 = rng.uniform(0.1, 2.0)
    da_p = rng.uniform(-0.3, 0.3)
    gm_p = rng.uniform(0.05, 0.4)
    k2_p = rng.uniform(0.01, 0.03)
    m0 = rng.uniform(0.05, 1.0)
    eta_p = rng.uniform(0.5, 6.0)
    c1a_p = rng.uniform(-1.5, 1.5)
    a0 = 0.2
    Nt = 1.0 / (a0 * T0)

    def m_c_fn(a, mu2):
        return m0 * (a / a0) ** eta_p * np.exp(c1a_p * mu2)

    def T_c_fn(a, m, mu2):
        return T0 * (a / a0) ** da_p * (m / m0) ** gm_p * np.exp(-9.0 * k2_p * mu2)

    h = 1e-6

    def solve_a(mu2):
        return brentq(lambda a: a * T_c_fn(a, m_c_fn(a, mu2), mu2) - 1.0 / Nt, 0.1 * a0, 10.0 * a0, xtol=1e-14)

    ap, am_ = solve_a(+h), solve_a(-h)
    mp, mm_ = m_c_fn(ap, +h), m_c_fn(am_, -h)
    dot_a_num = (np.log(ap) - np.log(am_)) / (2.0 * h)
    dot_m_num = (np.log(mp) - np.log(mm_)) / (2.0 * h)
    dot_am_num = (np.log(ap * mp) - np.log(am_ * mm_)) / (2.0 * h)

    def solve_a_invNt(invNt):
        return brentq(lambda a: a * T_c_fn(a, m_c_fn(a, 0.0), 0.0) - invNt, 0.1 * a0, 10.0 * a0, xtol=1e-14)

    ap_N = solve_a_invNt((1.0 / Nt) * np.exp(+h))
    am_N = solve_a_invNt((1.0 / Nt) * np.exp(-h))
    E_Nt_num = (np.log(ap_N * m_c_fn(ap_N, 0.0)) - np.log(am_N * m_c_fn(am_N, 0.0))) / (2.0 * h)

    denom = 1.0 + da_p + gm_p * eta_p
    dot_a_ana = (9.0 * k2_p - gm_p * c1a_p) / denom
    dot_m_ana = ((1.0 + da_p) * c1a_p + 9.0 * k2_p * eta_p) / denom
    E_Nt_ana = (1.0 + eta_p) / denom
    dot_am_ana = ((1.0 + da_p - gm_p) / denom) * c1a_p + 9.0 * k2_p * E_Nt_ana

    err = max(
        abs(dot_a_num - dot_a_ana),
        abs(dot_m_num - dot_m_ana),
        abs(dot_am_num - dot_am_ana),
        abs(E_Nt_num - E_Nt_ana),
        abs((dot_m_num - eta_p * dot_a_num) - c1a_p),
    )
    max_identity_err = max(max_identity_err, err)

print(f"Verified exact implicit-function identities over 10 random surfaces: max error = {max_identity_err:.2e}")
assert max_identity_err < 1e-9

# 1A. Staggered curvature sign flip & non-linear matched-a comparison (2512.15418 vs mu=0)
map_0 = {(int(r[1]), r[0]): r for r in DATA_STAG_MU0}
map_m = {(int(r[1]), r[0]): r for r in DATA_STAG_MUI}
mu2_T2 = -(0.27 * np.pi) ** 2  # -0.71949416

print("\n[1A] Matched (Nt, Nf) comparison of 2512.15418 (mu_i=0.27*pi*T) vs mu_i=0:")
print(f"{'Nt':>3} {'Nf':>4} | {'am_c(0)':>12} {'am_c(mui)':>12} | {'ratio':>11} {'z(r-1)':>7} | {'c1_log':>11}")
for nt, nf in sorted(set(map_0.keys()) & set(map_m.keys())):
    r0, rm = map_0[(nt, nf)], map_m[(nt, nf)]
    rat = rm[2] / r0[2]
    drat = rat * np.sqrt((rm[3] / rm[2]) ** 2 + (r0[3] / r0[2]) ** 2)
    z_r = (rat - 1.0) / drat
    c1_log = np.log(rat) / mu2_T2
    dc1_log = np.sqrt((rm[3] / rm[2]) ** 2 + (r0[3] / r0[2]) ** 2) / abs(mu2_T2)
    print(f"{nt:3d} {nf:4.1f} | {r0[2]:7.5f}({r0[3]*1e5:3.0f}) {rm[2]:7.5f}({rm[3]*1e5:3.0f}) | {rat:6.4f}({drat*1e4:4.0f}) {z_r:+7.1f} | {c1_log:+6.3f}({dc1_log*1e3:3.0f})")
    if nt == 4:
        assert rat > 1.0
    else:
        assert rat < 1.0

# Fixed-am thermal shift decomposition from Appendix tables of 2512.15418:
print("\n[1B] Decomposition of Delta(beta_c) into mass-shift and fixed-am thermal shift:")
db_fixed_by_nt = {4: [], 6: [], 8: []}
for (nt, nf), pts in sorted(STAG_BETA_PC_SLOPES_DATA.items()):
    ams = np.array([p[0] for p in pts])
    bs = np.array([p[1] for p in pts])
    slope = np.polyfit(ams, bs, 1)[0]
    r0, rm = map_0[(nt, nf)], map_m[(nt, nf)]
    db_crit = rm[4] - r0[4]
    mass_shift = slope * (rm[2] - r0[2])
    db_fixed = db_crit - mass_shift
    db_fixed_by_nt[nt].append(db_fixed)
    print(f"  Nt={nt}, Nf={nf:3.1f}: dbeta/dam={slope:6.3f}, dbeta_crit={db_crit:+.5f}, mass_shift={mass_shift:+.5f} => dbeta_fixed_am={db_fixed:+.5f}")
    assert db_fixed > 0.01

for nt in [4, 6, 8]:
    arr = np.array(db_fixed_by_nt[nt])
    print(f"  Nt={nt} mean dbeta_fixed_am = {np.mean(arr):+.5f} +/- {np.std(arr, ddof=1):.5f} (across {len(arr)} flavors)")
assert np.std(db_fixed_by_nt[6], ddof=1) < 0.0005

# Non-linear matched-a comparison: am_c(Nt, mu_i) vs am_c(Nt_eff, mu=0), Nt_eff = Nt * (1 + 9*kappa_2*(0.27*pi)^2)
print("\n[1C] Non-linear matched-a test (kappa_2 = 0.015 => Nt_eff/Nt = 1.0971) & linearized drift subtraction:")
factor_k15 = 1.0 + 9.0 * 0.015 * (0.27 * np.pi) ** 2
aT_grid = 1.0 / np.array([4.0, 6.0, 8.0])
ln_iNt = np.log(aT_grid)


def lagrange_derivs_3pt(x, y):
    out = []
    for x0 in x:
        d = 0.0
        for i in range(3):
            o = [j for j in range(3) if j != i]
            d += y[i] * ((x0 - x[o[0]]) + (x0 - x[o[1]])) / ((x[i] - x[o[0]]) * (x[i] - x[o[1]]))
        out.append(d)
    return np.array(out)


for nf in [4.0, 5.0, 6.0]:
    am0 = np.array([map_0[(nt, nf)][2] for nt in [4, 6, 8]])
    amm = np.array([map_m[(nt, nf)][2] for nt in [4, 6, 8]])
    c_tric = np.linalg.solve(np.column_stack([np.ones(3), aT_grid, aT_grid ** 2]), am0 ** 0.4)
    c_log = np.linalg.solve(np.column_stack([np.ones(3), ln_iNt, ln_iNt ** 2]), np.log(am0))
    E_Nt = lagrange_derivs_3pt(ln_iNt, np.log(am0))
    for idx, nt in enumerate([4, 6, 8]):
        aT_eff = 1.0 / (nt * factor_k15)
        pred_tric = max(c_tric[0] + c_tric[1] * aT_eff + c_tric[2] * aT_eff ** 2, 0.0) ** 2.5
        pred_log = np.exp(c_log[0] + c_log[1] * np.log(aT_eff) + c_log[2] * np.log(aT_eff) ** 2)
        r_raw = amm[idx] / am0[idx]
        r_tric = amm[idx] / pred_tric
        r_log = amm[idx] / pred_log
        c1_log = np.log(r_raw) / mu2_T2
        drift_lin = 9.0 * 0.015 * E_Nt[idx]
        c1_res = c1_log - drift_lin
        print(
            f"  Nf={nf:.0f}, Nt={nt}: raw={r_raw:.3f} | matched-a={r_tric:.3f}(tric)/{r_log:.3f}(log) "
            f"| E_Nt={E_Nt[idx]:.2f}, c1_log={c1_log:+.3f}, drift={drift_lin:+.3f} => c1_res={c1_res:+.3f}"
        )
        assert r_tric > 1.05 and r_log > 1.05
        assert c1_res < -0.10

# 1D. Wilson Nf=3 fixed-Nt drift audit (Jin 2015 + Jin 2014 raw scale + Kuramashi 2020)
print("\n[1D] O(a)-improved Wilson Nf=3 Nt=6 curvature-drift audit (Jin 2015 + Kuramashi 2020):")
w_nt, w_m, w_dm, w_T, w_dT = WILSON_KURAMASHI.T
w_a = 1.0 / (w_nt * w_T)
ln_wa = np.log(w_a)
ln_wm2 = np.log(w_m ** 2)
secants = [(ln_wm2[i] - ln_wm2[i + 1]) / (ln_wa[i] - ln_wa[i + 1]) for i in range(4)]
print("  Wilson secants d ln(t0 m_PS^2)/d ln(a): " + ", ".join(f"Nt={int(w_nt[i])}->{int(w_nt[i+1])}: {s:.3f}" for i, s in enumerate(secants)))
assert secants[0] < secants[1] < secants[2] < secants[3]

# MC uncertainty for eta_a at Nt=6:
eta_lag_mc, eta_quad_mc = [], []
for _ in range(4000):
    ms = w_m + rng.normal(0.0, w_dm)
    Ts = w_T + rng.normal(0.0, w_dT)
    la = np.log(1.0 / (w_nt * Ts))
    lm2 = np.log(ms ** 2)
    eta_lag_mc.append(lagrange_derivs_3pt(la[:3], lm2[:3])[1])
    p2 = np.polyfit(la, lm2, 2, w=1.0 / (2.0 * w_dm / w_m))
    eta_quad_mc.append(2.0 * p2[0] * la[1] + p2[1])
eta_w_lag = (np.mean(eta_lag_mc), np.std(eta_lag_mc))
eta_w_quad = (np.mean(eta_quad_mc), np.std(eta_quad_mc))
print(f"  Wilson Nt=6 eta_a = d ln(t0 m_PS^2)/d ln(a): {eta_w_lag[0]:.3f}({eta_w_lag[1]*1e3:.0f}) [3-pt Lag], {eta_w_quad[0]:.3f}({eta_w_quad[1]*1e3:.0f}) [global quad]")

jin_amu, jin_beta, jin_dbeta, jin_kap = WILSON_JIN15.T
for y_lcp, pub_a1, pub_da1 in [(0.55, 1.924, 0.060), (0.65, 2.148, 0.039)]:
    st0_raw = {}
    for b, arr in WILSON_RAW_SCALE.items():
        ys = arr[:, 1] * arr[:, 2]
        order = np.argsort(ys)
        st0_raw[b] = float(np.interp(y_lcp, ys[order], arr[order, 1]))
    # Linear slope on [1.70, 1.73] and quadratic through [1.70, 1.73, 1.75]:
    sl_lin = (np.log(st0_raw[1.73]) - np.log(st0_raw[1.70])) / 0.03
    pq = np.polyfit([1.70, 1.73, 1.75], [np.log(st0_raw[1.70]), np.log(st0_raw[1.73]), np.log(st0_raw[1.75])], 2)
    for mode, st0_fn in [
        ("raw-lin[1.70,1.73]", lambda bv: st0_raw[1.70] * np.exp(sl_lin * (bv - 1.70))),
        ("raw-quad[1.70,1.75]", lambda bv: np.exp(np.polyval(pq, bv))),
    ]:
        st0_vals = st0_fn(jin_beta)
        a_rat = st0_vals[0] / st0_vals
        x_mu = (6.0 * jin_amu * (st0_vals / st0_vals[0]) / np.pi) ** 2
        X2 = np.column_stack([x_mu[1:], x_mu[1:] ** 2])
        c_a = np.linalg.lstsq(X2, np.log(a_rat[1:]), rcond=None)[0][0]
        drift_q = eta_w_quad[0] * c_a
        drift_l = eta_w_lag[0] * c_a
        print(
            f"  LCP y={y_lcp} ({mode:19s}): d ln a/d(mu/piT)^2={c_a:.3f} | "
            f"drift=+{drift_q:.3f}..+{drift_l:.3f} ({100*drift_q/pub_a1:.1f}%..{100*drift_l/pub_a1:.1f}% of +{pub_a1:.3f}) "
            f"=> residual alpha_1^(a)={pub_a1-drift_l:+.3f}..{pub_a1-drift_q:+.3f}"
        )
        assert 0.35 < drift_q / pub_a1 < 0.85


# =============================================================================
# SECTION 2: STATISTICAL, SYMANZIK & SELF-CONSISTENCY AUDIT OF 2512.15418
# =============================================================================
print("\n" + "=" * 74)
print("SECTION 2: SYMANZIK & SELF-CONSISTENCY AUDIT OF 2512.15418")
print("=" * 74)

print("[2A] 3-point (Nt=4,6,8) tricritical interpolation contradiction vs monotone (Nt=6,8):")
z_nf5_E = None
for nf in [4.0, 5.0, 6.0]:
    am0 = np.array([map_0[(nt, nf)][2] for nt in [4, 6, 8]])
    dam0 = np.array([map_0[(nt, nf)][3] for nt in [4, 6, 8]])
    amm = np.array([map_m[(nt, nf)][2] for nt in [4, 6, 8]])
    damm = np.array([map_m[(nt, nf)][3] for nt in [4, 6, 8]])
    for form in ["E-3pt(4,6,8)", "LO-2pt(6,8)"]:
        res = []
        for am, dam in [(am0, dam0), (amm, damm)]:
            vals = []
            for _ in range(8000):
                ams = am + rng.normal(0.0, dam)
                if np.any(ams <= 0.0):
                    continue
                x = ams ** 0.4
                if form == "E-3pt(4,6,8)":
                    X = np.column_stack([np.ones(3), x, x ** 2])
                    vals.append(np.linalg.solve(X, aT_grid)[0])
                else:
                    sl = (aT_grid[1] - aT_grid[2]) / (x[1] - x[2])
                    vals.append(aT_grid[2] - sl * x[2])
            vals = np.array(vals)
            res.append((np.mean(vals), np.std(vals)))
        m0_v, e0_v = res[0]
        mm_v, em_v = res[1]
        diff = mm_v - m0_v
        ediff = np.sqrt(e0_v ** 2 + em_v ** 2)
        z = diff / ediff
        if nf == 5.0 and form == "E-3pt(4,6,8)":
            z_nf5_E = z
        print(f"  Nf={nf:.0f} | {form:12s}: aT_tric(0)={m0_v:.4f}({e0_v*1e4:3.0f}), aT_tric(mui)={mm_v:.4f}({em_v*1e4:3.0f}), diff={diff:+.4f}({ediff*1e4:3.0f}) [{z:+.2f} sigma]")
        if form == "LO-2pt(6,8)":
            assert abs(z) < 1.2
assert z_nf5_E < -5.5  # >5.5 sigma contradiction when Nt=4 is included

print("\n[2B] Symanzik-corrected staggered continuum fits vs 2512.15418 Table 3:")


def wls_fit(X, y, dy):
    W = np.diag(1.0 / dy ** 2)
    cov = np.linalg.inv(X.T @ W @ X)
    p = cov @ X.T @ W @ y
    c2 = float(np.sum(((y - X @ p) / dy) ** 2))
    return p, np.sqrt(np.diag(cov)), c2


for nf in [4.0, 5.0, 6.0]:
    am = np.array([map_m[(nt, nf)][2] for nt in [4, 6, 8]])
    dam = np.array([map_m[(nt, nf)][3] for nt in [4, 6, 8]])
    p_12, dp_12, c2_12 = wls_fit(np.column_stack([aT_grid, aT_grid ** 2]), am, dam)
    p_23, dp_23, c2_23 = wls_fit(np.column_stack([aT_grid ** 2, aT_grid ** 3]), am, dam)
    p_13, dp_13, c2_13 = wls_fit(np.column_stack([aT_grid, aT_grid ** 3]), am, dam)
    # Also (Nt=6, 8) ONLY: m_c/T = c0 + c2*(aT)^2 and m_c/T = c0 + c4*(aT)^4
    mT6, dmT6 = am[1] * 6.0, dam[1] * 6.0
    mT8, dmT8 = am[2] * 8.0, dam[2] * 8.0
    c0_a2 = (16.0 * mT8 - 9.0 * mT6) / 7.0
    dc0_a2 = np.sqrt((16.0 * dmT8) ** 2 + (9.0 * dmT6) ** 2) / 7.0
    c0_a4 = (256.0 * mT8 - 81.0 * mT6) / 175.0
    dc0_a4 = np.sqrt((256.0 * dmT8) ** 2 + (81.0 * dmT6) ** 2) / 175.0
    # Check 1-loop RG mass-renormalization Z_m(beta) ratio between Nt=6 and Nt=8:
    b6, b8 = map_m[(6, nf)][4], map_m[(8, nf)][4]
    gamma0_over_2b0 = 12.0 / (33.0 - 2.0 * nf)
    Zm8_over_Zm6 = (b8 / b6) ** gamma0_over_2b0  # (g6^2/g8^2)^(gamma0/2b0)
    print(
        f"  Nf={nf:.0f} (mui): Table3 LO+NLO chi2={c2_12:6.2f}, NLO+NNLO chi2={c2_23:6.2f} | "
        f"Symanzik aT+aT^3: F1={p_13[0]:+.4f}({dp_13[0]:.4f}), chi2={c2_13:5.2f} | "
        f"(6,8) O(a^2) c0={c0_a2:+.4f}({dc0_a2:.4f}), O(a^4) c0={c0_a4:+.4f}({dc0_a4:.4f}) | Zm8/Zm6={Zm8_over_Zm6:.4f}"
    )
    assert p_13[0] < -0.04 and c0_a2 < -0.04
    assert abs(Zm8_over_Zm6 - 1.0) < 0.01

# Verify exact reproduction of 2512.15418 Table 3 chi2 values:
p_12_nf4, _, c2_12_nf4 = wls_fit(
    np.column_stack([aT_grid, aT_grid ** 2]),
    np.array([map_m[(nt, 4.0)][2] for nt in [4, 6, 8]]),
    np.array([map_m[(nt, 4.0)][3] for nt in [4, 6, 8]]),
)
assert abs(c2_12_nf4 - 76.43) < 0.1
# Check Nf=4 O(a^4) exclusion and Nf=5 95% CL upper bound:
am_nf4 = np.array([map_m[(nt, 4.0)][2] for nt in [4, 6, 8]])
dam_nf4 = np.array([map_m[(nt, 4.0)][3] for nt in [4, 6, 8]])
c0_a4_nf4 = (256.0 * am_nf4[2] * 8.0 - 81.0 * am_nf4[1] * 6.0) / 175.0
dc0_a4_nf4 = np.sqrt((256.0 * dam_nf4[2] * 8.0) ** 2 + (81.0 * dam_nf4[1] * 6.0) ** 2) / 175.0
assert c0_a4_nf4 / dc0_a4_nf4 < -3.0  # >3 sigma negative even under pure O(a^4)!


# =============================================================================
# SECTION 3: THEOREMS 2, 3, 4 — COUPLED CHIRAL + ROBERGE-WEISS (Z2) RG THEORY
# =============================================================================
print("\n" + "=" * 74)
print("SECTION 3: COUPLED CHIRAL + ROBERGE-WEISS (Z2) MULTICRITICAL RG & SCALING")
print("=" * 74)


def one_loop_beta_tensor(lam):
    t1 = np.einsum("ijmn,mnkl->ijkl", lam, lam)
    t2 = np.einsum("ikmn,mnjl->ijkl", lam, lam)
    t3 = np.einsum("ilmn,mnjk->ijkl", lam, lam)
    return 0.5 * (t1 + t2 + t3)


print("[3A] Theorem 2 — Exact 1-loop RG beta functions for U(Nf)xU(Nf) (+) Z2:")
for Nf in [2, 3]:
    N_phi = 2 * Nf * Nf
    N = N_phi + 1
    idx_s = N_phi
    T_u1 = np.zeros((N, N, N, N))
    T_v = np.zeros((N, N, N, N))
    T_w = np.zeros((N, N, N, N))
    for i in range(N_phi):
        for j in range(N_phi):
            T_u1[i, i, j, j] += 1.0
            T_u1[i, j, i, j] += 1.0
            T_u1[i, j, j, i] += 1.0
    T_v[idx_s, idx_s, idx_s, idx_s] = 3.0
    for i in range(N_phi):
        T_w[i, i, idx_s, idx_s] += 1.0
        T_w[idx_s, idx_s, i, i] += 1.0
        T_w[i, idx_s, i, idx_s] += 1.0
        T_w[idx_s, i, idx_s, i] += 1.0
        T_w[i, idx_s, idx_s, i] += 1.0
        T_w[idx_s, i, i, idx_s] += 1.0

    C = np.zeros((Nf, Nf, N), dtype=complex)
    for a in range(Nf):
        for b in range(Nf):
            C[a, b, a * Nf + b] = 1.0 / np.sqrt(2.0)
            C[a, b, Nf * Nf + a * Nf + b] = 1.0j / np.sqrt(2.0)
    A_ij = np.einsum("abi,acj->bcij", C.conj(), C)
    M_raw = 0.5 * np.einsum("bcij,cbkl->ijkl", A_ij, A_ij)
    T_u2 = np.zeros((N, N, N, N))
    for p in permutations(range(4)):
        T_u2 += np.real(np.transpose(M_raw, p))

    basis = np.stack([T_u1.ravel(), T_u2.ravel(), T_v.ravel(), T_w.ravel()], axis=1)
    G_mat = basis.T @ basis

    def proj(B):
        c = np.linalg.solve(G_mat, basis.T @ B.ravel())
        assert np.linalg.norm(B.ravel() - basis @ c) < 1e-10
        return c

    Ts = [T_u1, T_u2, T_v, T_w]
    quad = {}
    for a in range(4):
        quad[(a, a)] = proj(one_loop_beta_tensor(Ts[a]))
    for a in range(4):
        for b in range(a + 1, 4):
            quad[(a, b)] = proj(one_loop_beta_tensor(Ts[a] + Ts[b])) - quad[(a, a)] - quad[(b, b)]

    # Verify exact analytic formulas for general Nf:
    # beta_u1 = -eps*u1 + (Nf^2+4)*u1^2 + 4*Nf*u1*u2 + 3*u2^2 + 0.5*w^2
    # beta_u2 = -eps*u2 + 6*u1*u2 + 2*Nf*u2^2
    # beta_v  = -eps*v  + 4.5*v^2 + Nf^2*w^2
    # beta_w  = -eps*w  + (Nf^2+1)*u1*w + 2*Nf*u2*w + 1.5*v*w + 2*w^2
    assert abs(quad[(0, 0)][0] - (Nf ** 2 + 4)) < 1e-10
    assert abs(quad[(0, 1)][0] - 4 * Nf) < 1e-10
    assert abs(quad[(1, 1)][0] - 3.0) < 1e-10
    assert abs(quad[(3, 3)][0] - 0.5) < 1e-10
    assert abs(quad[(0, 1)][1] - 6.0) < 1e-10
    assert abs(quad[(1, 1)][1] - 2 * Nf) < 1e-10
    assert abs(quad[(3, 3)][1]) < 1e-10  # w^2 does NOT enter beta_u2!
    assert abs(quad[(0, 3)][1]) < 1e-10
    assert abs(quad[(1, 3)][1]) < 1e-10
    assert abs(quad[(2, 2)][2] - 4.5) < 1e-10
    assert abs(quad[(3, 3)][2] - Nf ** 2) < 1e-10
    assert abs(quad[(0, 3)][3] - (Nf ** 2 + 1)) < 1e-10
    assert abs(quad[(1, 3)][3] - 2 * Nf) < 1e-10
    assert abs(quad[(2, 3)][3] - 1.5) < 1e-10
    assert abs(quad[(3, 3)][3] - 2.0) < 1e-10
    print(f"  Nf={Nf}: exact tensor closure (<1e-10) & general-Nf 1-loop beta formulas VERIFIED.")

# Verify algebraic discriminant formula Delta(Nf, w) = (2/9)*[(3 - Nf^2)*eps^2 - ((Nf^2-4)^2 + 11)*w^2]:
for Nf_test in [1.0, 1.5, np.sqrt(3.0), 2.0, 3.0, 4.0]:
    for w_test in [0.0, 0.05, 0.2, -0.15]:
        eps = 1.0
        # Substituting u1 = (eps - 2*Nf*u2)/6 into beta_u1 = 0 yields A*u2^2 + B*u2 + C = 0:
        A_q = (Nf_test ** 4 - 8.0 * Nf_test ** 2 + 27.0) / 9.0
        B_q = Nf_test * (5.0 - Nf_test ** 2) * eps / 9.0
        C_q = ((Nf_test ** 2 - 2.0) * eps ** 2 + 18.0 * w_test ** 2) / 36.0
        disc_direct = B_q ** 2 - 4.0 * A_q * C_q
        disc_formula = (2.0 / 9.0) * ((3.0 - Nf_test ** 2) * eps ** 2 - ((Nf_test ** 2 - 4.0) ** 2 + 11.0) * w_test ** 2)
        assert abs(disc_direct - disc_formula) < 1e-13
        if Nf_test >= 2.0:
            assert disc_formula < 0.0
print("  Exact algebraic discriminant Delta(Nf, w) = (2/9)[(3 - Nf^2)eps^2 - ((Nf^2-4)^2 + 11)w^2] VERIFIED to <1e-13.")

# Verify ALL u2=0 fixed points for Nf=2, 3 are strictly IR-unstable in u2:
for Nf in [2, 3]:
    # Decoupled O(2*Nf^2) x Z2: u1* = 1/(Nf^2 + 4), omega_u2 = -1 + 6*u1*
    u1_dec = 1.0 / (Nf ** 2 + 4.0)
    om_u2_dec = -1.0 + 6.0 * u1_dec
    # Isotropic O(2*Nf^2 + 1): u1* = v* = w* = 1/(Nf^2 + 4.5)
    u1_iso = 1.0 / (Nf ** 2 + 4.5)
    om_u2_iso = -1.0 + 6.0 * u1_iso
    print(f"  Nf={Nf} (u2=0): omega_u2(decoupled) = {om_u2_dec:+.4f} < 0, omega_u2(isotropic) = {om_u2_iso:+.4f} < 0")
    assert om_u2_dec < 0.0 and om_u2_iso < 0.0

print("\n[3B] Theorem 3 — Exact Non-Perturbative 3D Decoupled-FP Stability y_w^dec = 1/nu_ch + 1/nu_Z2 - 3:")
nu_Z2, dnu_Z2 = 0.629971, 0.000004   # Kos et al. 2016 (arXiv:1603.04436)
eta_Z2 = 0.0362978
Delta_eps_Z2 = 3.0 - 1.0 / nu_Z2     # 1.412625(10)
nu_crit = 1.0 / Delta_eps_Z2
dnu_crit = (dnu_Z2 / nu_Z2 ** 2) / Delta_eps_Z2 ** 2
print(f"  Exact 3D stability threshold: nu_crit = 1/Delta_eps(Z2) = {nu_crit:.6f} +/- {dnu_crit:.6f}")
assert abs(nu_crit - 0.707902) < 1e-5

# Chester et al. 2020 (arXiv:1912.03324): nu^MC=0.67169(7), Delta_phi^CB=0.519088(22) => eta=0.038176
# Chester et al. 2021 (arXiv:2011.14647): Delta_s=1.59489(59), Delta_phi=0.518942(51), Delta_t4 < 2.99056
# Hasenbusch 2022 (arXiv:2112.03783): O(4) y_t=1.33660(35) => nu=0.74817(20), eta=0.03624(8)
Delta_s_O3, dDelta_s_O3 = 1.59489, 0.00059
nu_O3 = 1.0 / (3.0 - Delta_s_O3)
dnu_O3 = dDelta_s_O3 / (3.0 - Delta_s_O3) ** 2
eta_O3 = 2.0 * 0.518942 - 1.0
Delta_t4_O3_ub = 2.99056
y_t4_O3_lb = 3.0 - Delta_t4_O3_ub
print(f"  3D O(3) quartic anisotropy bound (arXiv:2011.14647): Delta_t4 < {Delta_t4_O3_ub:.5f} => y_4 > {y_t4_O3_lb:+.5f} > 0 (O(3) UNSTABLE)")
assert y_t4_O3_lb > 0.009

classes = [
    ("3D Ising (Z2)", 0.629971, 0.000004, eta_Z2),
    ("3D O(2) [finite-a staggered]", 0.67169, 0.00007, 2.0 * 0.519088 - 1.0),
    ("3D O(3)", nu_O3, dnu_O3, eta_O3),
    ("3D O(4) [continuum Nf=2+1]", 0.74817, 0.00020, 0.03624),
]
psi_vals = {}
for name, nu, dnu, eta in classes:
    yw = 1.0 / nu + 1.0 / nu_Z2 - 3.0
    dyw = np.sqrt((dnu / nu ** 2) ** 2 + (dnu_Z2 / nu_Z2 ** 2) ** 2)
    alpha = 2.0 - 3.0 * nu
    bd = 0.5 * nu * (5.0 - eta)
    psi_energy = (1.0 - alpha) / bd
    psi_vals[name] = (yw, dyw, 1.0 / bd, psi_energy)
    stab = "IR-STABLE" if yw < 0 else "IR-UNSTABLE"
    print(f"  {name:30s}: nu={nu:.5f}, y_w^dec={yw:+.5f}({dyw:.5f}) [{yw/dyw:+.1f}s] => {stab:11s} | 1/(bd)={1/bd:.4f}, (1-a)/(bd)={psi_energy:.4f}")

assert psi_vals["3D O(2) [finite-a staggered]"][0] > +0.075
assert psi_vals["3D O(4) [continuum Nf=2+1]"][0] < -0.075

print("\n[3C] Theorem 4 — Chiral-Parity Scaling Test of T_RW(H) on HISQ Data (2205.12707):")
# Numerical verification of exact Ward-identity cancellation of |H|^(1/2) in 3D O(N) broken phase:
# In 3D, with Goldstone mass m_pi^2 = H / phi_bar and 1-loop tadpole <pi^2> = (N-1)*[Lambda/(2*pi^2) - m_pi/(4*pi)],
# the saddle equation [r_eff + u*(phi_bar^2 - (N-1)*m_pi/(4*pi))] * phi_bar = H enforces:
#   phi_bar^2 + <pi^2>_ren = -r_eff/u + H/(u*phi_bar) = -r_eff/u + |H|/(u*phi_0) + O(|H|^(3/2))
# so the O(|H|^(1/2)) Goldstone terms in phi_bar^2 and <pi^2>_ren cancel identically!
N_o = 4
r_eff, u_o = -1.0, 0.5
phi0 = np.sqrt(-r_eff / u_o)
Hs_test = np.array([1e-12, 4e-12, 1e-11, 4e-11, 1e-10])
phi2_shift, pi2_shift, sum_shift = [], [], []
for Ht in Hs_test:
    # Solve [r_eff + u_o*(phi^2 - (N_o-1)*sqrt(Ht/phi)/(4*pi))]*phi = Ht
    phi_sol = brentq(lambda ph: (r_eff + u_o * (ph ** 2 - (N_o - 1) * np.sqrt(Ht / ph) / (4.0 * np.pi))) * ph - Ht, 0.5 * phi0, 2.0 * phi0, xtol=1e-15)
    pi2_ren = -(N_o - 1) * np.sqrt(Ht / phi_sol) / (4.0 * np.pi)
    phi2_shift.append(phi_sol ** 2 - phi0 ** 2)
    pi2_shift.append(pi2_ren)
    sum_shift.append((phi_sol ** 2 + pi2_ren) - phi0 ** 2)
phi2_shift = np.array(phi2_shift)
pi2_shift = np.array(pi2_shift)
sum_shift = np.array(sum_shift)
# Fit log-log slopes: phi^2 - phi0^2 ~ H^0.5, <pi^2> ~ -H^0.5, sum ~ H^1.0
slope_phi2 = np.polyfit(np.log(Hs_test), np.log(np.abs(phi2_shift)), 1)[0]
slope_pi2 = np.polyfit(np.log(Hs_test), np.log(np.abs(pi2_shift)), 1)[0]
slope_sum = np.polyfit(np.log(Hs_test), np.log(np.abs(sum_shift)), 1)[0]
rel_err_ward = np.max(np.abs(sum_shift / (Hs_test / (u_o * phi0)) - 1.0))
print(
    f"  Broken-phase 3D O(4) Ward cancellation: slope(Delta phi^2)={slope_phi2:.5f}, "
    f"slope(<pi^2>_ren)={slope_pi2:.5f} => slope(sum)={slope_sum:.5f} (|H|/(u*phi0) rel err={rel_err_ward:.2e})"
)
assert abs(slope_phi2 - 0.5) < 1e-3 and abs(slope_pi2 - 0.5) < 1e-3
assert abs(slope_sum - 1.0) < 1e-3 and rel_err_ward < 1e-3
models_rw = [
    ("T_RW > T_chi analytic (p=2, even in H)", 2.0),
    ("T_RW < T_chi broken chiral (p=1, |H| cusp)", 1.0),
    ("Tricritical mean-field (p=4/5)", 0.80),
    ("Decoupled O(4)xZ2 (1-alpha)/(beta*delta)", psi_vals["3D O(4) [continuum Nf=2+1]"][3]),
    ("3D Ising 1/(beta*delta)", psi_vals["3D Ising (Z2)"][2]),
    ("Decoupled O(2)xZ2 (1-alpha)/(beta*delta)", psi_vals["3D O(2) [finite-a staggered]"][3]),
    ("3D O(2) 1/(beta*delta)", psi_vals["3D O(2) [finite-a staggered]"][2]),
    ("3D O(4) 1/(beta*delta)", psi_vals["3D O(4) [continuum Nf=2+1]"][2]),
]
chi2_rw = {}
for name, p in models_rw:
    X = np.column_stack([np.ones(3), HISQ_RW_H ** p])
    par, err, c2 = wls_fit(X, HISQ_RW_T, HISQ_RW_DT)
    pval = 1.0 - chi2.cdf(c2, 1)
    chi2_rw[p] = (c2, pval, par[0], err[0])
    print(f"  {name:44s} (p={p:.4f}): T0={par[0]:.2f}({err[0]:.2f}) MeV, chi2={c2:6.2f}, p-val={pval:.2e}")

assert chi2_rw[2.0][0] > 30.0  # >5.5 sigma rejection of T_RW > T_chi!
assert chi2_rw[1.0][0] > 6.5   # >2.5 sigma tension with T_RW < T_chi!
assert chi2_rw[psi_vals["3D O(2) [finite-a staggered]"][3]][0] < 0.01
assert chi2_rw[psi_vals["3D O(4) [continuum Nf=2+1]"][3]][0] < 0.30

# Free-exponent exact solve + MC error bars:
p_free_mc, T0_free_mc = [], []
for _ in range(8000):
    Ts = HISQ_RW_T + rng.normal(0.0, HISQ_RW_DT)
    target = (Ts[0] - Ts[1]) / (Ts[1] - Ts[2])
    if target <= 1.05:
        continue
    ps = brentq(lambda pp: (HISQ_RW_H[0] ** pp - HISQ_RW_H[1] ** pp) / (HISQ_RW_H[1] ** pp - HISQ_RW_H[2] ** pp) - target, 0.05, 3.0)
    As = (Ts[0] - Ts[1]) / (HISQ_RW_H[0] ** ps - HISQ_RW_H[1] ** ps)
    p_free_mc.append(ps)
    T0_free_mc.append(Ts[2] - As * HISQ_RW_H[2] ** ps)
p_med = np.median(p_free_mc)
p_lo, p_hi = np.percentile(p_free_mc, [16, 84])
T0_med = np.median(T0_free_mc)
T0_lo, T0_hi = np.percentile(T0_free_mc, [16, 84])
print(f"  Free-exponent fit to 2205.12707: p = {p_med:.3f} +{p_hi-p_med:.3f} -{p_med-p_lo:.3f}, T_RW(0) = {T0_med:.2f} +{T0_hi-T0_med:.2f} -{T0_med-T0_lo:.2f} MeV")
assert 0.55 < p_med < 0.65


# =============================================================================
# SECTION 4: REAL-mu TRICRITICAL SCALING AUDIT OF 2507.21680 (DSE CEP DATA)
# =============================================================================
print("\n" + "=" * 74)
print("SECTION 4: REAL-mu TRICRITICAL SCALING AUDIT OF 2507.21680 (DSE CEP)")
print("=" * 74)
dse_fits = {}
for name, X in [
    ("Linear in m_pi (2507.21680)", np.column_stack([np.ones(4), DSE_MPI])),
    ("LO tricritical m_pi^(4/5)", np.column_stack([np.ones(4), DSE_MPI ** 0.8])),
    ("NLO tricritical m_pi^(4/5)+m_pi^(8/5)", np.column_stack([np.ones(4), DSE_MPI ** 0.8, DSE_MPI ** 1.6])),
    ("Analytic in m_l ~ m_pi^2", np.column_stack([np.ones(4), DSE_MPI ** 2])),
]:
    p = np.linalg.lstsq(X, DSE_MUCEP, rcond=None)[0]
    rms = float(np.sqrt(np.mean((DSE_MUCEP - X @ p) ** 2)))
    dse_fits[name] = (p[0], rms)
    print(f"  {name:38s}: mu_B^tri = {p[0]:6.1f} MeV, RMS = {rms:4.2f} MeV")

assert dse_fits["NLO tricritical m_pi^(4/5)+m_pi^(8/5)"][1] < dse_fits["Linear in m_pi (2507.21680)"][1]
assert dse_fits["Analytic in m_l ~ m_pi^2"][1] < dse_fits["LO tricritical m_pi^(4/5)"][1]
assert dse_fits["Analytic in m_l ~ m_pi^2"][0] - dse_fits["LO tricritical m_pi^(4/5)"][0] > 70.0

print("\n" + "=" * 74)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
print("=" * 74)
