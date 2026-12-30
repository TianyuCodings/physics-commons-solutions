#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons PC-000085 (PC-85):
"Formation of young brown dwarfs and free-floating planetary-mass objects"

Reproduces every quantitative result, statistical test, physical budget,
multi-model FOV retention analysis, separation-matched bound-survivor accounting,
empirical mass-function comparison, and multiplicity/ionization bound reported
in SOLUTION.md using ONLY Python 3 stdlib, NumPy, and SciPy, with zero network calls.

Auxiliary data files loaded relative to Path(__file__).resolve().parent:
  - ic348.txt: Verbatim 495-object IC 348 census (Zenodo 10.5281/zenodo.19696461;
    Luhman 2025 / Luhman & Alves de Oliveira 2025, arXiv:2506.08969).
  - pc85_audit_data.json: Vector-extracted coordinates and published tables from
    arXiv:2506.08969 (f1.eps), arXiv:2606.09979 (IC348, sim05, and all 10-run
    FFLOP_number PS files for a_p = 1, 5, 30 au), arXiv:2308.01335 (NGC 1333
    sim07 PS file), and arXiv:2006.02812 (Table 2).
"""

import json
import time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize, brentq
from scipy.sparse.csgraph import minimum_spanning_tree
from scipy.spatial.distance import pdist, squareform
from scipy.stats import beta as beta_dist
from scipy.stats import fisher_exact, gaussian_kde, ks_2samp, mannwhitneyu, norm

t0 = time.perf_counter()
DATA_DIR = Path(__file__).resolve().parent

MJUP_IN_MSUN = 1.0 / 1047.56
MEARTH_IN_MSUN = 1.0 / 332946.0
G_SI = 6.67430e-11
MSUN_KG = 1.98847e30
MJUP_KG = 1.89813e27
AU_M = 1.495978707e11
PC_M = 3.085677581e16
YR_S = 365.25 * 86400.0


# =====================================================================
# Shared numerical utilities
# =====================================================================
def point_in_poly(x, y, poly):
    """Vectorized ray-casting point-in-polygon test."""
    px, py = poly[:, 0], poly[:, 1]
    n = len(poly)
    inside = np.zeros(len(x), dtype=bool)
    j = n - 1
    for i in range(n):
        cond = ((py[i] > y) != (py[j] > y)) & (
            x < (px[j] - px[i]) * (y - py[i]) / (py[j] - py[i] + 1e-30) + px[i]
        )
        inside ^= cond
        j = i
    return inside


def compute_sigma10(coords, k=10):
    """Casertano & Hut (1985) local surface density Sigma_k = (k-1)/(pi r_k^2)."""
    D = squareform(pdist(coords))
    rk = np.sort(D, axis=1)[:, k]
    return (k - 1.0) / (np.pi * rk**2)


def compute_Q(coords):
    """Cartwright & Whitworth (2004) Q-parameter using bounding circle radius."""
    N = len(coords)
    D = squareform(pdist(coords))
    m_raw = minimum_spanning_tree(D).data.mean()
    s_raw = D[np.triu_indices(N, 1)].mean()
    rmax = np.hypot(coords[:, 0] - coords[:, 0].mean(),
                    coords[:, 1] - coords[:, 1].mean()).max()
    m_bar = m_raw / (np.sqrt(N * np.pi * rmax**2) / (N - 1.0))
    s_bar = s_raw / rmax
    return m_bar, s_bar, m_bar / s_bar


def compute_lambda_msr(coords, sub_idx, n_trials=2000, seed=42):
    """Allison et al. (2009) Lambda_MSR with 1/6 and 5/6 percentile bounds."""
    rng = np.random.default_rng(seed)
    N = len(coords)
    k = len(sub_idx)
    D = squareform(pdist(coords))
    l_sub = float(minimum_spanning_tree(D[np.ix_(sub_idx, sub_idx)]).sum())
    l_rand = np.empty(n_trials)
    for t in range(n_trials):
        idx = rng.choice(N, size=k, replace=False)
        l_rand[t] = minimum_spanning_tree(D[np.ix_(idx, idx)]).sum()
    l_rand.sort()
    l_mean = float(l_rand.mean())
    lo = float(l_rand[int(np.floor(n_trials / 6.0))] / l_sub)
    hi = float(l_rand[int(np.floor(5.0 * n_trials / 6.0))] / l_sub)
    p_seg = float(np.mean(l_rand <= l_sub))
    return l_mean / l_sub, lo, hi, p_seg


def split_normal(med, err_hi, err_lo, size, rng):
    """Asymmetric split-normal draws matching published +err_hi / -err_lo."""
    u = rng.standard_normal(size)
    return np.where(u >= 0.0, med + u * err_hi, med + u * err_lo)


# =====================================================================
# Load staged offline datasets
# =====================================================================
with open(DATA_DIR / "ic348.txt") as _f:
    rows = [l.split() for l in _f
            if l.strip() and not l.startswith("#")]
lrl = np.array([r[0] for r in rows])
ra = np.array([float(r[1]) for r in rows])
dec = np.array([float(r[2]) for r in rows])
logm = np.array([float(r[3]) for r in rows])
mass = 10.0**logm
mass_mj = mass / MJUP_IN_MSUN
N_ic = len(rows)
assert N_ic == 495

audit = json.loads((DATA_DIR / "pc85_audit_data.json").read_text())
poly_c1_rd = np.array(audit["nircam_c1_rd_deg"], float)
poly_c3_rd = np.array(audit["nircam_c3_rd_deg"], float)
ps_logm_495 = np.array(audit["parker26_ic348_ps_logm"], float)
ps_s10_495 = np.array(audit["parker26_ic348_ps_sigma10"], float)
sim05_all_pc = np.array(audit["parker26_sim05_all_pc"], float)
sim05_ffp_pc = np.array(audit["parker26_sim05_ffp_pc"], float)
sim05_s10_all = np.array(audit["parker26_sim05_s10_all"], float)
sim05_s10_ffp = np.array(audit["parker26_sim05_s10_ffp"], float)
t_p26 = np.array(audit["parker26_t_myr"], float)
sol1_p26 = np.array(audit["parker26_1au_lt5pc_10runs"], float)
dot1_p26 = np.array(audit["parker26_1au_tot_10runs"], float)
sol5_p26 = np.array(audit["parker26_5au_lt5pc_10runs"], float)
dot5_p26 = np.array(audit["parker26_5au_tot_10runs"], float)
sol30_p26 = np.array(audit["parker26_30au_lt5pc_10runs"], float)
dot30_p26 = np.array(audit["parker26_30au_tot_10runs"], float)
ngc1333_all_pc = np.array(audit["parker23_ngc1333_sim07_all_pc"], float)
ngc1333_ffp_pc = np.array(audit["parker23_ngc1333_sim07_ffp_pc"], float)
c0_vla = np.array(audit["tychoniec20_c0_vla_mearth"], float)
c0_alma = np.array(audit["tychoniec20_c0_alma_mearth"], float)
c1_vla = np.array(audit["tychoniec20_c1_vla_mearth"], float)
c1_alma = np.array(audit["tychoniec20_c1_alma_mearth"], float)


# =====================================================================
# PILLAR A: Quantitative Audit & Aperture-Matched Re-analysis of
#           Parker & Alves de Oliveira (2026, arXiv:2606.09979) &
#           Parker & Alves de Oliveira (2023, arXiv:2308.01335)
# =====================================================================
print("=" * 78)
print("PILLAR A: IC 348 (2606.09979) & NGC 1333 (2308.01335) SPATIAL / FOV AUDIT")
print("=" * 78)

ra0, dec0 = float(np.median(ra)), float(np.median(dec))
cosd = float(np.cos(np.deg2rad(dec0)))
d_pc = 313.0
k_pc = np.deg2rad(1.0) * d_pc
xy_pc = np.column_stack([(ra - ra0) * cosd * k_pc, (dec - dec0) * k_pc])
xy_nocos_315 = np.column_stack([
    (ra - ra0) * np.deg2rad(1.0) * 315.0,
    (dec - dec0) * np.deg2rad(1.0) * 315.0,
])
xy_nocos_313 = xy_nocos_315 * (313.0 / 315.0)

s10_true = compute_sigma10(xy_pc)
s10_nocos_315 = compute_sigma10(xy_nocos_315)
s10_nocos_313 = compute_sigma10(xy_nocos_313)

# A1. Pixel-level verification of missing cos(dec) at d=315 pc in 2606.09979
log_diff_nocos = np.log10(ps_s10_495 / s10_nocos_315)
med_ratio_nocos = float(np.median(ps_s10_495 / s10_nocos_315))
std_log_nocos = float(np.std(log_diff_nocos))
max_log_nocos = float(np.max(np.abs(log_diff_nocos)))
med_ratio_true = float(np.median(ps_s10_495 / s10_true))

m_nc, s_nc, q_nc = compute_Q(xy_nocos_315)
m_tr, s_tr, q_tr = compute_Q(xy_pc)

h9_names = ["2121", "2296", "11024", "11037", "11040", "11041", "11043", "11044", "40013"]
h11_names = h9_names + ["11001", "11003"]
l25_cand_names = [
    "11050", "11051", "11052", "11053", "11054", "11056", "11057", "11058",
    "11059", "11060", "11061", "11062", "11064", "11065", "11067", "11068",
    "11069", "11070", "11072",
]
lrl_list = lrl.tolist()
h9_idx = [lrl_list.index(k) for k in h9_names]
h11_idx = [lrl_list.index(k) for k in h11_names]
h9_dedup = [i for i in h9_idx if lrl[i] != "11043"]
h11_dedup = [i for i in h11_idx if lrl[i] != "11043"]
bd_p26_idx = np.where((mass >= 0.01) & (mass <= 0.08))[0]

ks_h9_nc = ks_2samp(s10_nocos_315, s10_nocos_315[h9_idx]).pvalue
ks_bd_nc = ks_2samp(s10_nocos_315, s10_nocos_315[bd_p26_idx]).pvalue
ks_h9_tr = ks_2samp(s10_true, s10_true[h9_idx]).pvalue
ks_bd_tr = ks_2samp(s10_true, s10_true[bd_p26_idx]).pvalue
idx_11044 = lrl_list.index("11044")
idx_11001 = lrl_list.index("11001")
idx_11003 = lrl_list.index("11003")

print(f"A1. Coordinate-projection audit of 2606.09979 (N=495, dec0={dec0:.2f} deg, cosd={cosd:.4f}):")
print(f"  PS vs no-cos(dec) d=315 pc: med_ratio={med_ratio_nocos:.5f}, std(dlog10)={std_log_nocos:.5f} dex, max|dlog10|={max_log_nocos:.5f}")
print(f"  PS vs spherical  d=313 pc: med_ratio={med_ratio_true:.5f} (biased low by {(1-med_ratio_true)*100:.1f}%)")
print(f"  Q-param (no-cosd): m_bar={m_nc:.4f}, s_bar={s_nc:.4f}, Q={q_nc:.4f} (paper: 0.355, 0.360, 0.98)")
print(f"  Q-param (spherical): m_bar={m_tr:.4f}, s_bar={s_tr:.4f}, Q={q_tr:.4f}")
print(f"  Median Sigma_10 (all 495): no-cosd@315={np.median(s10_nocos_315):.2f}, no-cosd@313={np.median(s10_nocos_313):.2f} (paper: 95), spherical@313={np.median(s10_true):.2f} pc^-2")
print(f"  Median Sigma_10 (H9):      no-cosd@315={np.median(s10_nocos_315[h9_idx]):.2f}, no-cosd@313={np.median(s10_nocos_313[h9_idx]):.2f} (paper: 83), spherical@313={np.median(s10_true[h9_idx]):.2f} pc^-2")
print(f"  Median Sigma_10 (BDs):     no-cosd@315={np.median(s10_nocos_315[bd_p26_idx]):.2f}, spherical@313={np.median(s10_true[bd_p26_idx]):.2f} pc^-2 (paper: 74)")
print(f"  KS p-values (no-cosd): H9={ks_h9_nc:.4f} (paper: 0.16), BDs(0.01-0.08, N={len(bd_p26_idx)})={ks_bd_nc:.4f} (paper: 0.12)")
print(f"  KS p-values (spherical vs all495): H9={ks_h9_tr:.4f}, BDs={ks_bd_tr:.4f}")
print(f"  LRL 11044 Sigma_10: no-cosd={s10_nocos_315[idx_11044]:.2f} vs spherical={s10_true[idx_11044]:.2f} pc^-2 (bias={(s10_nocos_315[idx_11044]/s10_true[idx_11044]-1)*100:.1f}%)")
print(f"  Omitted core H-types: LRL 11001 Sigma_10={s10_true[idx_11001]:.1f} pc^-2, LRL 11003 Sigma_10={s10_true[idx_11003]:.1f} pc^-2")
print(f"  Max H-type mass in ic348.txt: {mass[h11_idx].max():.5f} Msun ({mass_mj[h11_idx].max():.2f} M_Jup; paper Appendix A misprints 9.3e-2 Msun)")

assert abs(med_ratio_nocos - 1.0) < 0.0005
assert std_log_nocos < 0.0003
assert max_log_nocos < 0.001
assert abs(q_nc - 0.9837) < 0.002

# A2. Cycle 3 NIRCam footprint, binary deduplication, & real-data matched tests
poly_c3_pc = np.column_stack([(poly_c3_rd[:, 0] - ra0) * cosd * k_pc, (poly_c3_rd[:, 1] - dec0) * k_pc])
s1_c3 = float(np.hypot(*(poly_c3_pc[1] - poly_c3_pc[0])))
s2_c3 = float(np.hypot(*(poly_c3_pc[2] - poly_c3_pc[1])))
area_c3 = s1_c3 * s2_c3
area_5pc = np.pi * 5.0**2
in_c3 = point_in_poly(xy_pc[:, 0], xy_pc[:, 1], poly_c3_pc)

c3_ids = np.where(in_c3)[0]
xy_c3 = xy_pc[c3_ids]
s10_c3_full = s10_true[c3_ids]
c3_map = {orig: loc for loc, orig in enumerate(c3_ids)}
h11_c3_dedup = [c3_map[i] for i in h11_dedup if i in c3_map]

lam_h9_raw = compute_lambda_msr(xy_pc, h9_idx, n_trials=2000, seed=42)
lam_h9_ded = compute_lambda_msr(xy_pc, h9_dedup, n_trials=2000, seed=42)
lam_h11_all = compute_lambda_msr(xy_pc, h11_dedup, n_trials=2000, seed=42)
lam_h11_c3 = compute_lambda_msr(xy_c3, h11_c3_dedup, n_trials=2000, seed=42)

ks_h9_c3 = ks_2samp(s10_c3_full, s10_true[h9_idx]).pvalue
ks_h11_c3 = ks_2samp(s10_c3_full, s10_true[h11_idx]).pvalue
ks_h10d_c3 = ks_2samp(s10_c3_full, s10_true[h11_dedup]).pvalue

print(f"\nA2. JWST Cycle 3 NIRCam footprint, Lambda_MSR deduplication & matched real-data KS:")
print(f"  Cycle 3 NIRCam: {s1_c3:.3f} x {s2_c3:.3f} pc = {area_c3:.3f} pc^2 ({area_5pc/area_c3:.1f}x smaller than pi*(5 pc)^2 = {area_5pc:.2f} pc^2)")
print(f"  Members in Cycle 3: {in_c3.sum()}/{N_ic} ({in_c3.sum()/N_ic*100:.1f}%), med Sigma_10={np.median(s10_c3_full):.2f} pc^-2")
print(f"  H11 in Cycle 3: {in_c3[h11_idx].sum()}/11, L25 cands: {in_c3[[lrl_list.index(k) for k in l25_cand_names]].sum()}/19")
print(f"  Lambda_MSR (all 495, H9 w/ binary):        {lam_h9_raw[0]:.3f} [{lam_h9_raw[1]:.3f}, {lam_h9_raw[2]:.3f}] (p_seg={lam_h9_raw[3]:.4f})")
print(f"  Lambda_MSR (all 495, H9 binary-dedup=8):   {lam_h9_ded[0]:.3f} [{lam_h9_ded[1]:.3f}, {lam_h9_ded[2]:.3f}] (p_seg={lam_h9_ded[3]:.4f})")
print(f"  Lambda_MSR (all 495, H11 binary-dedup=10): {lam_h11_all[0]:.3f} [{lam_h11_all[1]:.3f}, {lam_h11_all[2]:.3f}]")
print(f"  Lambda_MSR (in C3,   H11 binary-dedup=10): {lam_h11_c3[0]:.3f} [{lam_h11_c3[1]:.3f}, {lam_h11_c3[2]:.3f}]")
print(f"  Matched KS vs C3 (N=376): H9(incomplete) p={ks_h9_c3:.4f}, H11 p={ks_h11_c3:.4f}, H10d(dedup, med={np.median(s10_true[h11_dedup]):.2f}) p={ks_h10d_c3:.4f}")

assert in_c3.sum() == 376
assert in_c3[h11_idx].sum() == 11
assert abs(lam_h11_c3[0] - 0.984) < 0.03
assert ks_h9_c3 < 0.02 and ks_h10d_c3 > 0.20

# A3. Core glare/extinction bias around LRL 1 & direct empirical spatial test vs dispersed halos
is_dedup = np.array([x not in ("11043", "11056") for x in lrl])
idx_lrl1 = lrl_list.index("1")
r_lrl1 = np.hypot(xy_pc[:, 0] - xy_pc[idx_lrl1, 0], xy_pc[:, 1] - xy_pc[idx_lrl1, 1])

m_c3d = in_c3 & is_dedup
m_st_c3 = m_c3d & (mass >= 0.075)
m_bd_c3 = m_c3d & (mass >= 13.0 * MJUP_IN_MSUN) & (mass < 0.075)
m_pm_c3 = m_c3d & (mass < 13.0 * MJUP_IN_MSUN)
m_sb_c3 = m_c3d & (mass < 0.075)
m_h10_c3 = np.zeros(N_ic, dtype=bool)
m_h10_c3[h11_dedup] = True

ks_pm_bd_all = ks_2samp(s10_true[m_pm_c3], s10_true[m_bd_c3]).pvalue
mw_pm_bd_all = mannwhitneyu(s10_true[m_pm_c3], s10_true[m_bd_c3]).pvalue
ks_pm_st_all = ks_2samp(s10_true[m_pm_c3], s10_true[m_st_c3]).pvalue
mw_bd_st_all = mannwhitneyu(s10_true[m_bd_c3], s10_true[m_st_c3]).pvalue

n_st_in = int((m_st_c3 & (r_lrl1 < 0.25)).sum())
n_bd_in = int((m_bd_c3 & (r_lrl1 < 0.25)).sum())
n_pm_in = int((m_pm_c3 & (r_lrl1 < 0.25)).sum())
n_sb_in = int((m_sb_c3 & (r_lrl1 < 0.25)).sum())
_, p_core_st_sb = fisher_exact([[n_st_in, int(m_st_c3.sum()) - n_st_in],
                                [n_sb_in, int(m_sb_c3.sum()) - n_sb_in]])
_, p_core_bd_pm = fisher_exact([[n_bd_in, int(m_bd_c3.sum()) - n_bd_in],
                                [n_pm_in, int(m_pm_c3.sum()) - n_pm_in]])

m_out = m_c3d & (r_lrl1 >= 0.25)
ks_bd_out = ks_2samp(s10_true[m_out & (mass >= 0.075)],
                     s10_true[m_out & (mass >= 13.0 * MJUP_IN_MSUN) & (mass < 0.075)]).pvalue
ks_pm_out = ks_2samp(s10_true[m_out & (mass >= 0.075)],
                     s10_true[m_out & (mass < 13.0 * MJUP_IN_MSUN)]).pvalue
ks_sb_out = ks_2samp(s10_true[m_out & (mass >= 0.075)],
                     s10_true[m_out & (mass < 0.075)]).pvalue

print(f"\nA3. IC 348 Cycle 3 core-glare bias (r < 0.25 pc from B5V binary LRL 1):")
print(f"  Full C3: BDs(N={m_bd_c3.sum()}, med={np.median(s10_true[m_bd_c3]):.1f}) vs PMOs(N={m_pm_c3.sum()}, med={np.median(s10_true[m_pm_c3]):.1f}) -> KS p={ks_pm_bd_all:.3f}, MW p={mw_pm_bd_all:.3f}")
print(f"  Full C3 vs stars(N={m_st_c3.sum()}, med={np.median(s10_true[m_st_c3]):.1f}): PMOs KS p={ks_pm_st_all:.4f}, BDs MW p={mw_bd_st_all:.4f} (both shifted identically by core glare)")
print(f"  r<0.25 pc fractions: Stars={n_st_in}/{m_st_c3.sum()} ({n_st_in/m_st_c3.sum()*100:.1f}%), BDs={n_bd_in}/{m_bd_c3.sum()} ({n_bd_in/m_bd_c3.sum()*100:.1f}%), PMOs={n_pm_in}/{m_pm_c3.sum()} ({n_pm_in/m_pm_c3.sum()*100:.1f}%)")
print(f"  Fisher exact (stars vs substellar): p={p_core_st_sb:.4f}; (BDs vs PMOs): p={p_core_bd_pm:.4f}")
print(f"  Outside r>=0.25 pc (KS vs stars): BDs p={ks_bd_out:.3f}, PMOs p={ks_pm_out:.3f}, All Substellar p={ks_sb_out:.3f}")

assert p_core_st_sb < 0.01 and p_core_bd_pm > 0.9
assert ks_pm_out > 0.4 and ks_bd_out > 0.6

# Sample dispersed halo models inside exact Cycle 3 polygon for BOTH:
# (i) empirical testing of real IC 348 H10d & 36 PMOs against dispersed halos, and
# (ii) matched vs mismatched Monte Carlo power!
rng_p = np.random.default_rng(12345)
xmin, xmax = poly_c3_pc[:, 0].min(), poly_c3_pc[:, 0].max()
ymin, ymax = poly_c3_pc[:, 1].min(), poly_c3_pc[:, 1].max()
ux = rng_p.uniform(xmin, xmax, 250000)
uy = rng_p.uniform(ymin, ymax, 250000)
u_pts = np.column_stack([ux, uy])[point_in_poly(ux, uy, poly_c3_pc)][:40000]
D_u = np.hypot(u_pts[:, 0:1] - xy_pc[None, :, 0], u_pts[:, 1:2] - xy_pc[None, :, 1])
sig10_u = 9.0 / (np.pi * np.partition(D_u, 9, axis=1)[:, 9] ** 2)
r_u_cen = np.hypot(u_pts[:, 0], u_pts[:, 1])
r_u_lrl1 = np.hypot(u_pts[:, 0] - xy_pc[idx_lrl1, 0], u_pts[:, 1] - xy_pc[idx_lrl1, 1])

# Direct empirical radial & Sigma10 test of real IC 348 H10d and 36 PMOs vs dispersed halos
print(f"\nA3b. Direct empirical spatial test of real IC 348 Cycle 3 PMOs & H10d vs dispersed halos:")
r_st_out = r_lrl1[m_out & (mass >= 0.075)]
r_pm_out = r_lrl1[m_out & (mass < 13.0 * MJUP_IN_MSUN)]
print(f"  Outside r>=0.25 pc: med r_stars={np.median(r_st_out):.3f} pc (N={len(r_st_out)}), med r_PMOs={np.median(r_pm_out):.3f} pc (N={len(r_pm_out)})")


def reflected_kde_r025(vals):
    """Boundary-reflected Gaussian KDE on r >= 0.25 pc (eliminates hard-cutoff boundary bias)."""
    k = gaussian_kde(np.concatenate([vals, 0.50 - vals]))
    return lambda x: 2.0 * k(x)


kde_st_r = reflected_kde_r025(r_st_out)
u_out = r_u_lrl1 >= 0.25
r_edges = np.array([0.25, 0.40, 0.55, 0.70, 0.85, 1.50])
c_st_bin, _ = np.histogram(r_st_out, bins=r_edges)
c_pm_bin, _ = np.histogram(r_pm_out, bins=r_edges)
p0_bin = (c_st_bin + 0.5) / (c_st_bin.sum() + 0.5 * len(c_st_bin))

halo_specs = [
    ("Uniform-in-C3 (max dispersed)", np.ones(len(u_pts))),
    ("Plummer a_ej=2.0 pc (sim05 match)", (1.0 + (r_u_cen / 2.0) ** 2) ** (-2)),
    ("Plummer a_ej=1.5 pc", (1.0 + (r_u_cen / 1.5) ** 2) ** (-2)),
]
emp_halo_p = {}
for m_label, w_arr in halo_specs:
    idx_all = rng_p.choice(len(u_pts), size=30000, replace=True, p=w_arr / w_arr.sum())
    r_h_all, s_h_all = r_u_lrl1[idx_all], sig10_u[idx_all]
    p_h10_r = mannwhitneyu(r_lrl1[m_h10_c3], r_h_all, alternative="less").pvalue
    p_h10_s = mannwhitneyu(s10_true[m_h10_c3], s_h_all, alternative="greater").pvalue
    p_pm36_ks_r = ks_2samp(r_lrl1[m_pm_c3], r_h_all).pvalue
    p_pm36_mw_r = mannwhitneyu(r_lrl1[m_pm_c3], r_h_all, alternative="less").pvalue
    # Outside r >= 0.25 pc mixture likelihood (reflected KDE + exact 5-bin multinomial cross-check)
    w_o = w_arr[u_out]
    idx_o = rng_p.choice(int(u_out.sum()), size=30000, replace=True, p=w_o / w_o.sum())
    r_h_out = r_u_lrl1[u_out][idx_o]
    p_pm31_mw_r = mannwhitneyu(r_pm_out, r_h_out, alternative="less").pvalue
    kde_h_r = reflected_kde_r025(r_h_out)
    p0, p1 = kde_st_r(r_pm_out), kde_h_r(r_pm_out)
    f_grid = np.linspace(0.0, 1.0, 1001)
    ll = np.array([np.sum(np.log(np.maximum((1.0 - f) * p0 + f * p1, 1e-300))) for f in f_grid])
    dll_10 = float(ll[-1] - ll[0])
    ll0 = ll - ll.max()
    cdf = np.cumsum(np.exp(ll0)) / np.sum(np.exp(ll0))
    f_mle = float(f_grid[np.argmax(ll)])
    f_68 = float(f_grid[np.searchsorted(cdf, 0.68)])
    f_95 = float(f_grid[np.searchsorted(cdf, 0.95)])
    # 5-bin exact multinomial check
    c_h_bin, _ = np.histogram(r_u_lrl1[u_out], bins=r_edges, weights=w_o)
    p1_bin = c_h_bin / c_h_bin.sum()
    ll_b = np.array([np.sum(c_pm_bin * np.log(np.maximum((1.0 - f) * p0_bin + f * p1_bin, 1e-300))) for f in f_grid])
    ll_b0 = ll_b - ll_b.max()
    cdf_b = np.cumsum(np.exp(ll_b0)) / np.sum(np.exp(ll_b0))
    f_95_b = float(f_grid[np.searchsorted(cdf_b, 0.95)])
    emp_halo_p[m_label] = (p_h10_r, p_pm36_mw_r, p_pm31_mw_r, f_mle, f_95, f_95_b)
    print(f"  {m_label:34s}: H10d(N=10) MW p(r)={p_h10_r:.3f}, p(S10)={p_h10_s:.3f} | PMOs(N=36) KS p(r)={p_pm36_ks_r:.4f}, MW p(r)={p_pm36_mw_r:.4e} | r>=0.25(N=31) MW p(r)={p_pm31_mw_r:.4e}, dlnL(1-0)={dll_10:+.2f}, f_disp MLE={f_mle:.2f}, 68%<{f_68:.2f}, 95%<{f_95:.2f} (5-bin 95%<{f_95_b:.2f})")

assert emp_halo_p["Uniform-in-C3 (max dispersed)"][0] > 0.10   # H10d cannot reject uniform halo
assert emp_halo_p["Uniform-in-C3 (max dispersed)"][1] < 0.001  # All 36 PMOs reject 100% uniform halo
assert emp_halo_p["Plummer a_ej=2.0 pc (sim05 match)"][1] < 0.01  # Rejects 100% sim05-like halo
assert all(v[3] == 0.0 for v in emp_halo_p.values())  # Reflected-KDE MLE = 0.00 across all 3 dispersed models

# A4. Matched (vs C3) vs Mismatched (vs all 495) MC statistical power inside Cycle 3 NIRCam
D_c3 = squareform(pdist(xy_c3))
print(f"\nA4. Statistical power inside Cycle 3 NIRCam (1000 MC trials, alpha=0.05):")
power_results = {}
for m_label, w_arr in halo_specs:
    probs = w_arr / w_arr.sum()
    for n_s in [9, 11, 30, 36]:
        l_ref = np.sort([
            minimum_spanning_tree(D_c3[np.ix_(idx, idx)]).sum()
            for idx in [rng_p.choice(len(xy_c3), size=n_s, replace=False) for _ in range(500)]
        ])
        l_ref_mean = float(l_ref.mean())
        l_ref_84 = float(l_ref[int(np.floor(5.0 * 500 / 6.0))])
        p2_all, p2_c3, p1_c3, mw1_c3, n_lam = [], [], [], [], 0
        for _ in range(1000):
            pick = rng_p.choice(len(u_pts), size=n_s, replace=False, p=probs)
            s_ej = sig10_u[pick]
            p2_all.append(ks_2samp(s10_true, s_ej).pvalue)
            p2_c3.append(ks_2samp(s10_c3_full, s_ej).pvalue)
            p1_c3.append(ks_2samp(s_ej, s10_c3_full, alternative="greater").pvalue)
            mw1_c3.append(mannwhitneyu(s_ej, s10_c3_full, alternative="less").pvalue)
            l_sub = float(minimum_spanning_tree(squareform(pdist(u_pts[pick]))).sum())
            if (l_ref_mean / l_sub < 0.5) and (l_ref_84 / l_sub < 1.0):
                n_lam += 1
        pow_all = float(np.mean(np.array(p2_all) < 0.05) * 100.0)
        pow_c3_2 = float(np.mean(np.array(p2_c3) < 0.05) * 100.0)
        pow_c3_1 = float(np.mean(np.array(p1_c3) < 0.05) * 100.0)
        pow_mw1 = float(np.mean(np.array(mw1_c3) < 0.05) * 100.0)
        pow_lam = n_lam / 10.0
        power_results[(m_label, n_s)] = (pow_all, pow_c3_2, pow_c3_1, pow_mw1, pow_lam)
        print(f"  {m_label:34s} N={n_s:2d}: KS2(all495)={pow_all:4.1f}% | KS2(C3)={pow_c3_2:4.1f}%, KS1(C3)={pow_c3_1:4.1f}%, MW1(C3)={pow_mw1:4.1f}% | Lambda<0.5={pow_lam:4.1f}%")

assert power_results[("Uniform-in-C3 (max dispersed)", 9)][0] < 8.0
assert 30.0 < power_results[("Uniform-in-C3 (max dispersed)", 9)][1] < 40.0
assert 39.0 < power_results[("Uniform-in-C3 (max dispersed)", 11)][1] < 50.0
assert 60.0 < power_results[("Plummer a_ej=1.5 pc", 30)][1] < 75.0
assert 80.0 < power_results[("Uniform-in-C3 (max dispersed)", 30)][1] < 92.0
assert all(v[4] == 0.0 for v in power_results.values())

# A5. Full 10-simulation flyby ensemble (a_p=1, 5, 30 au), multi-model FOV retention,
#     Maschberger-IMF-weighted giant-planet occurrence f_gp, & aperture-matched yields
cx5, cy5 = float(np.median(sim05_all_pc[:, 0])), float(np.median(sim05_all_pc[:, 1]))
r_sim05_ffp = np.hypot(sim05_ffp_pc[:, 0] - cx5, sim05_ffp_pc[:, 1] - cy5)
ks_sim05_full = ks_2samp(sim05_s10_all, sim05_s10_ffp).pvalue
angles = np.linspace(0.0, np.pi, 360, endpoint=False)
n_ret_c3 = [
    int(((np.abs((sim05_ffp_pc[:, 0] - cx5) * np.cos(a) + (sim05_ffp_pc[:, 1] - cy5) * np.sin(a)) <= s1_c3 / 2.0) &
         (np.abs(-(sim05_ffp_pc[:, 0] - cx5) * np.sin(a) + (sim05_ffp_pc[:, 1] - cy5) * np.cos(a)) <= s2_c3 / 2.0)).sum())
    for a in angles
]
f_fov_sim05 = float(np.mean(n_ret_c3)) / 9.0
# Jeffreys 68% and Clopper-Pearson 95% on 2/9 (upper integer of 1.76/9)
ci68_sim05 = (float(beta_dist.ppf(0.16, 2.5, 7.5)), float(beta_dist.ppf(0.84, 2.5, 7.5)))
ci95_sim05 = (float(beta_dist.ppf(0.025, 2, 8)), float(beta_dist.ppf(0.975, 3, 7)))

# 10-realization ensemble stats at t=1, 3, 5, 10 Myr (indices 5, 15, 25, 50)
mean5_3 = float(sol5_p26[:, 15].mean())
tot5_3 = float(dot5_p26[:, 15].mean())
mean5_5 = float(sol5_p26[:, 25].mean())
mean5_10 = float(sol5_p26[:, 50].mean())
mean30_3 = float(sol30_p26[:, 15].mean())
tot30_3 = float(dot30_p26[:, 15].mean())
f_bound_frac = mean5_10 / mean5_3   # ~0.667 of <5pc FFPs at 3 Myr remain <5pc at 10 Myr
f_unb_frac = 1.0 - f_bound_frac     # ~0.333 are unbound escapers in transit at 3 Myr

# Multi-model FOV retention f_FOV(C3 | r_3D < 5 pc):
rng_f = np.random.default_rng(202601)
n_fmc = 150000
# Ballistic unbound escapers calibrated to 10-run dN5/dt and f(<5pc/tot)@3Myr = 0.397 (v_1D = 1.5 pc/Myr)
w_ej5 = np.maximum(np.diff(dot5_p26.mean(axis=0))[:15], 0.0)
t_ej_mc = rng_f.choice(0.5 * (t_p26[:15] + t_p26[1:16]), size=n_fmc, p=w_ej5 / w_ej5.sum())
dt_mc = 3.0 - t_ej_mc
u0 = rng_f.uniform(0, 1, n_fmc)
r0_mc = np.minimum(0.4 / np.sqrt(u0**(-2.0 / 3.0) - 1.0), 3.0)
phi0, cth0 = rng_f.uniform(0, 2 * np.pi, n_fmc), rng_f.uniform(-1, 1, n_fmc)
sth0 = np.sqrt(1.0 - cth0**2)
vx, vy, vz = rng_f.normal(0.0, 1.5, (3, n_fmc))
xb = r0_mc * sth0 * np.cos(phi0) + vx * dt_mc
yb = r0_mc * sth0 * np.sin(phi0) + vy * dt_mc
zb = r0_mc * cth0 + vz * dt_mc
r3_b = np.sqrt(xb**2 + yb**2 + zb**2)
f_lt5_bal = float((r3_b < 5.0).mean())
f_fov_unb = float(((np.abs(xb) <= s1_c3 / 2.0) & (np.abs(yb) <= s2_c3 / 2.0))[r3_b < 5.0].mean())

f_fov_pl = {}
f_fov_2c = {}
for a_h in [1.0, 1.5, 2.0]:
    u_h = rng_f.uniform(0, 1, n_fmc)
    r3_h = a_h / np.sqrt(u_h**(-2.0 / 3.0) - 1.0)
    ph_h, ct_h = rng_f.uniform(0, 2 * np.pi, n_fmc), rng_f.uniform(-1, 1, n_fmc)
    st_h = np.sqrt(1.0 - ct_h**2)
    xh, yh = r3_h * st_h * np.cos(ph_h), r3_h * st_h * np.sin(ph_h)
    fb = float(((np.abs(xh) <= s1_c3 / 2.0) & (np.abs(yh) <= s2_c3 / 2.0))[r3_h < 5.0].mean())
    f_fov_pl[a_h] = fb
    f_fov_2c[a_h] = f_bound_frac * fb + f_unb_frac * f_fov_unb

# Maschberger (2013) IMF-weighted giant-planet occurrence over [0.1, 3.0] Msun (2606.09979 host range)
m_imf = np.logspace(np.log10(0.1), np.log10(3.0), 50000)
p_masch = (m_imf / 0.2)**(-2.3) * (1.0 + (m_imf / 0.2)**(-1.3))**(-1.4)
p_masch /= np.trapezoid(p_masch, m_imf)
w_M = float(np.trapezoid(p_masch[m_imf < 0.6], m_imf[m_imf < 0.6]))
w_FGK = float(np.trapezoid(p_masch[(m_imf >= 0.6) & (m_imf < 1.5)], m_imf[(m_imf >= 0.6) & (m_imf < 1.5)]))
w_BA = float(np.trapezoid(p_masch[m_imf >= 1.5], m_imf[m_imf >= 1.5]))

# Cited rates:
# >=1 M_Jup: M=0.030-0.065 (Mignon+25 Table 2: 3.0-4.1%; Clanton & Gaudi 16 / Montet+14: 3.5-6.5%)
#            FGK=0.062-0.120 (Fernandes+19: 6.2%; Fulton+21 >1 Mj upper bound ~12%)
#            BA=0.090-0.230 (Nielsen+19: 9%; Vigan+21 1-75 Mj upper bound: 23%)
f_gp_jup_lo = w_M * 0.030 + w_FGK * 0.062 + w_BA * 0.090
f_gp_jup_hi = w_M * 0.065 + w_FGK * 0.120 + w_BA * 0.230
# >=0.1 M_Jup (generous incl. sub-Jovians): M=0.075-0.100 (Mignon+25 Table 2: 7.5%), FGK=0.23-0.27 (Fulton+21/Fernandes+19), BA=0.25-0.35
f_gp_all_lo = w_M * 0.075 + w_FGK * 0.230 + w_BA * 0.250
f_gp_all_hi = w_M * 0.100 + w_FGK * 0.270 + w_BA * 0.350

f_fov_lo, f_fov_hi = f_fov_2c[2.0], f_fov_2c[1.0]  # 0.192 - 0.370
y5_jup_lo = 5.0 * f_fov_lo * f_gp_jup_lo
y5_jup_hi = 15.0 * f_fov_hi * f_gp_jup_hi
y5_mean_lo = mean5_3 * f_fov_lo * f_gp_jup_lo
y5_mean_hi = mean5_3 * f_fov_hi * f_gp_jup_hi
y5_all_hi = 15.0 * f_fov_hi * f_gp_all_hi
f_fov_nodisp = float(in_c3.sum()) / float(N_ic)
y5_nodisp_mean_hi = mean5_3 * f_fov_nodisp * f_gp_jup_hi
y5_nodisp_15_hi = 15.0 * f_fov_nodisp * f_gp_jup_hi
# a_p = 30 au with wide-orbit (>10 au) >=1 M_Jup occurrence f_gp_wide = 0.005-0.036 (Vigan+21 / Fulton+21 IMF-weighted 1.1% / Sumi+23 FFP 1-13 Mj 3.6%)
y30_lo = float(sol30_p26[:, 15].min()) * f_fov_lo * 0.005
y30_hi = float(sol30_p26[:, 15].max()) * f_fov_hi * 0.036
y30_mean_hi = mean30_3 * f_fov_hi * 0.036

# NGC 1333 sim07 ACIS-I & NIRISS retention
cx7, cy7 = float(np.median(ngc1333_all_pc[:, 0])), float(np.median(ngc1333_all_pc[:, 1]))
r_n7_ffp = np.hypot(ngc1333_ffp_pc[:, 0] - cx7, ngc1333_ffp_pc[:, 1] - cy7)
in_acis_235 = int(((np.abs(ngc1333_ffp_pc[:, 0] - cx7) <= 1.162 / 2) &
                   (np.abs(ngc1333_ffp_pc[:, 1] - cy7) <= 1.162 / 2)).sum())
in_acis_300 = int(((np.abs(ngc1333_ffp_pc[:, 0] - cx7) <= 1.484 / 2) &
                   (np.abs(ngc1333_ffp_pc[:, 1] - cy7) <= 1.484 / 2)).sum())
in_niriss_eq = int((r_n7_ffp <= 0.285).sum())

print(f"\nA5. 10-simulation flyby ensemble, multi-model FOV retention & IMF-weighted f_gp:")
print(f"  sim05 full 5 pc: med_all={np.median(sim05_s10_all):.1f} (paper: 134), med_ffp={np.median(sim05_s10_ffp):.2f}, KS p={ks_sim05_full:.4f} (paper: 0.006)")
print(f"  sim05 9 FFPs (med r={np.median(r_sim05_ffp):.2f} pc): rot-avg in C3 = {np.mean(n_ret_c3):.2f}/9 ({f_fov_sim05*100:.1f}%, range {min(n_ret_c3)}-{max(n_ret_c3)}; 2/9 68% CI [{ci68_sim05[0]*100:.1f}%, {ci68_sim05[1]*100:.1f}%], 95% CP [{ci95_sim05[0]*100:.1f}%, {ci95_sim05[1]*100:.1f}%])")
print(f"  10-run ensemble (a_p=5 au): t=3 Myr <5pc mean={mean5_3:.2f} (med={np.median(sol5_p26[:,15]):.1f}, range {int(sol5_p26[:,15].min())}-{int(sol5_p26[:,15].max())}) of {tot5_3:.2f} tot ({mean5_3/tot5_3*100:.1f}%); t=5 Myr {mean5_5:.2f}; t=10 Myr {mean5_10:.2f} -> {f_bound_frac*100:.1f}% bound + {f_unb_frac*100:.1f}% unbound")
print(f"  10-run ensemble (a_p=30 au): t=3 Myr <5pc mean={mean30_3:.2f} (med={np.median(sol30_p26[:,15]):.1f}, range {int(sol30_p26[:,15].min())}-{int(sol30_p26[:,15].max())}) of {tot30_3:.2f} tot")
print(f"  Ballistic escapers (v_1D=1.5 pc/Myr): f(<5pc)@3Myr={f_lt5_bal:.3f} (vs 10-run {mean5_3/tot5_3:.3f}), f_FOV_unb={f_fov_unb:.3f}")
print(f"  2-component ensemble-calibrated f_FOV: a_b=2.0 pc -> {f_fov_2c[2.0]:.3f}, a_b=1.5 pc -> {f_fov_2c[1.5]:.3f}, a_b=1.0 pc -> {f_fov_2c[1.0]:.3f} (zero-dispersion ceiling: {in_c3.sum()/N_ic:.3f})")
print(f"  Maschberger IMF [0.1,3] Msun weights: M={w_M:.3f}, FGK={w_FGK:.3f}, BA={w_BA:.3f}")
print(f"  IMF-weighted f_gp: >=1 M_Jup = {f_gp_jup_lo:.3f}-{f_gp_jup_hi:.3f} | >=0.1 M_Jup (incl sub-Jovians) = {f_gp_all_lo:.3f}-{f_gp_all_hi:.3f}")
print(f"  Aperture- & occurrence-matched 5 au yield in C3 (f_FOV={f_fov_lo:.2f}-{f_fov_hi:.2f}, f_gp={f_gp_jup_lo:.3f}-{f_gp_jup_hi:.3f}):")
print(f"    Using Parker 5-15 range: {y5_jup_lo:.3f}-{y5_jup_hi:.3f} FFPs (10-run mean 8.1: {y5_mean_lo:.3f}-{y5_mean_hi:.3f}; generous >=0.1 Mj upper bound: <={y5_all_hi:.2f}; zero-dispersion f_FOV=0.760 ceiling: {y5_nodisp_mean_hi:.2f} [mean] / {y5_nodisp_15_hi:.2f} [N=15])")
print(f"    vs 9 H-types (2606.09979 target): {9.0/y5_jup_hi:.0f}x-{9.0/y5_jup_lo:.0f}x deficit; vs 10 indep H-types: {10.0/y5_jup_hi:.0f}x-{10.0/y5_jup_lo:.0f}x; vs 36 PMOs: {36.0/y5_jup_hi:.0f}x-{36.0/y5_jup_lo:.0f}x")
print(f"  Aperture- & occurrence-matched 30 au yield in C3 (f_gp_wide=0.005-0.036): {y30_lo:.2f}-{y30_hi:.2f} FFPs (10-run mean 29.2 upper bound: {y30_mean_hi:.2f})")
print(f"  NGC 1333 sim07 17 FFPs (med r={np.median(r_n7_ffp):.2f} pc): ACIS-I {in_acis_235}/17 (235 pc) or {in_acis_300}/17 (300 pc); NIRISS eq-radius {in_niriss_eq}/17")

assert abs(mean5_3 - 8.1) < 0.05 and abs(mean30_3 - 29.2) < 0.05
assert 0.035 < f_gp_jup_lo < 0.045 and 0.075 < f_gp_jup_hi < 0.085
assert y5_jup_hi < 0.50 and y5_all_hi < 0.80


# =====================================================================
# PILLAR B: Analytical & Physical-Budget Audit of
#           Nayakshin et al. (2026, arXiv:2601.03820)
# =====================================================================
print("\n" + "=" * 78)
print("PILLAR B: GI BINARY EJECTION AUDIT (2601.03820) — EQ.(10), DUST & SURVIVORS")
print("=" * 78)

# B1. Eq. (10) laminar 2*pi defect, single-pass circular-shear scaling, &
#     honest comparison with arXiv:2601.03820 Sec. 6.3 (Figs. 7a-c)
print("B1. Analytical audit of 2601.03820 Section 4.2 (Eqs. 7-10, line 370) vs Sec. 6.3:")
for N_mig in [5.0, 10.0, 20.0]:
    q_lam_paper = np.sqrt(4.0 / 3.0) * N_mig**(-2.5)
    q_lam_exact = np.sqrt(4.0 / (3.0 * N_mig)) * (1.0 / (2.0 * np.pi * N_mig)) ** 2
    q_shear = np.sqrt(12.0) * N_mig**(-1.5)
    q_hill = 3.0 * (4.0 / (3.0 * N_mig)) ** 1.5
    m_shear_mj = q_shear / MJUP_IN_MSUN
    m_shear_1e3 = q_shear * 1000.0
    ratio = q_lam_paper / q_lam_exact
    assert abs(ratio - (2.0 * np.pi) ** 2) < 1e-10
    print(f"  N_mig={N_mig:4.1f}: paper_lam={q_lam_paper:.6f}, exact_lam={q_lam_exact:.6f} (ratio={ratio:.2f}=(2pi)^2) | single-pass shear q={q_shear:.4f} ({m_shear_mj:5.1f} M_Jup at 1047.56 M_J/Msun; {m_shear_1e3:5.1f} at 10^3), Hill q={q_hill:.4f}")

# Check explicitly that single-pass q_crit,shear at N_mig=5-10 does NOT match Sec. 6.3's >4 M_Jup onset
# (Sec. 6.3 reports ejections once M_s > 4 M_Jup; 32-64 M_Jup refers specifically to 140-200 au planets)
assert (np.sqrt(12.0) * 5.0**(-1.5) / MJUP_IN_MSUN) > 300.0
assert (np.sqrt(12.0) * 10.0**(-1.5) / MJUP_IN_MSUN) > 100.0
print("  Sec. 6.3 stalling-residence & Hill-radius scales (M_*=1 Msun):")
for N_eff in [50.0, 100.0, 150.0]:
    q_st = np.sqrt(12.0) * N_eff**(-1.5)
    print(f"    N_eff={N_eff:5.1f} orbits: q_crit,shear={q_st:.4f} ({q_st/MJUP_IN_MSUN:4.1f} M_Jup)")
for a_s, t_stall_kyr, m_s_mj in [(3.5, 10.0, 4.0), (3.5, 10.0, 8.0), (15.0, 7.0, 16.0), (70.0, 12.0, 64.0)]:
    t_orb_yr = a_s**1.5
    n_orb = (t_stall_kyr * 1e3) / t_orb_yr
    r_h = a_s * (m_s_mj * MJUP_IN_MSUN / 3.0) ** (1.0 / 3.0)
    print(f"    M_s={m_s_mj:4.1f} M_Jup stalled at a_s={a_s:4.1f} au ({t_stall_kyr:4.1f} kyr ~ {n_orb:6.0f} orbits): R_H={r_h:5.2f} au (R_H/a_s={r_h/a_s:.3f}, a_s+3.5 R_H={a_s+3.5*r_h:5.1f} au)")

# B2. IMF-weighted binary fraction f_bin(a_b < 200 au) from Offner+23 (2203.10066) & Chabrier (2005)
logm_g = np.linspace(np.log10(0.08), np.log10(8.0), 50000)
m_g = 10.0**logm_g


def chabrier05(m, mode="system"):
    mc, sig = (0.20, 0.55) if mode == "system" else (0.079, 0.69)
    return np.where(
        m <= 1.0,
        np.exp(-0.5 * ((np.log10(m) - np.log10(mc)) / sig) ** 2),
        np.exp(-0.5 * ((0.0 - np.log10(mc)) / sig) ** 2) * m**(-1.35),
    )


pdf_sys = chabrier05(m_g, "system")
pdf_sys /= np.trapezoid(pdf_sys, logm_g)
mean_Mstar = float(np.trapezoid(m_g * pdf_sys, logm_g))
med_Mstar = float(m_g[np.searchsorted(np.cumsum(pdf_sys) * (logm_g[1] - logm_g[0]), 0.5)])

bins_offner = [
    (0.08, 0.15, 0.19, 4.0, 0.7),
    (0.15, 0.30, 0.23, 10.0, 1.0),
    (0.30, 0.60, 0.30, 25.0, 1.3),
    (0.60, 1.25, 0.46, 40.0, 1.5),
    (1.25, 8.00, 0.65, 50.0, 1.5),
]
f_bin_tot = f_bin_lt200 = f_bin_lt100 = f_bin_lt3 = mean_Mstar_bin = 0.0
for m1, m2, mf, mu_a, sig_a in bins_offner:
    msk = (m_g >= m1) & (m_g < m2)
    w = float(np.trapezoid(pdf_sys[msk], logm_g[msk]))
    m_avg = float(np.trapezoid(m_g[msk] * pdf_sys[msk], logm_g[msk]) / w)
    denom = norm.cdf((4.5 - np.log10(mu_a)) / sig_a) - norm.cdf((-2.0 - np.log10(mu_a)) / sig_a)
    p200 = (norm.cdf((np.log10(200.0) - np.log10(mu_a)) / sig_a) - norm.cdf((-2.0 - np.log10(mu_a)) / sig_a)) / denom
    p100 = (norm.cdf((np.log10(100.0) - np.log10(mu_a)) / sig_a) - norm.cdf((-2.0 - np.log10(mu_a)) / sig_a)) / denom
    p3 = (norm.cdf((np.log10(3.0) - np.log10(mu_a)) / sig_a) - norm.cdf((-2.0 - np.log10(mu_a)) / sig_a)) / denom
    f_bin_tot += w * mf
    f_bin_lt200 += w * mf * p200
    f_bin_lt100 += w * mf * p100
    f_bin_lt3 += w * mf * p3
    mean_Mstar_bin += w * mf * p200 * m_avg
mean_Mstar_bin /= f_bin_lt200

print(f"\nB2. IMF-weighted binary fractions (Chabrier 05 system + Offner+23 Tables 1-2):")
print(f"  IMF [0.08, 8] Msun: mean M_*={mean_Mstar:.3f} Msun, median M_*={med_Mstar:.3f} Msun")
print(f"  f_bin(all)={f_bin_tot:.3f}, f_bin(<200 au)={f_bin_lt200:.3f}, f_bin(<100 au)={f_bin_lt100:.3f}, f_bin(<3 au)={f_bin_lt3:.3f}")
print(f"  Mean primary mass of a_b<200 au binaries: <M_*,bin> = {mean_Mstar_bin:.3f} Msun")
assert abs(f_bin_lt200 - 0.247) < 0.005

# B3. Observed Class 0/I dust reservoir (Tychoniec+20 Perseus + Tobin+20 Orion)
def lognorm_top_mean(m_geom, sig_dex, p_top, cap=3000.0):
    rng_l = np.random.default_rng(7)
    samps = np.minimum(np.exp(rng_l.normal(np.log(m_geom), sig_dex * np.log(10.0), 200000)), cap)
    top_k = int(round(len(samps) * p_top))
    return float(np.median(samps)), float(np.mean(samps)), float(np.sort(samps)[-top_k:].mean())


orion_c0_med, orion_c0_mean, orion_c0_top = lognorm_top_mean(25.9, 0.80, f_bin_lt200)
pers_c0_alma_top = float(np.sort(c0_alma)[-int(round(len(c0_alma) * f_bin_lt200)):].mean())
pers_c0_vla_top = float(np.sort(c0_vla)[-int(round(len(c0_vla) * f_bin_lt200)):].mean())
mdw_gi_dust = 0.35 * 0.30 * 332946.0 * (0.01 * 10.0**(-0.2))
imf_gi_dust = 0.35 * mean_Mstar_bin * 332946.0 * (0.01 * 10.0**(-0.2))

print(f"\nB3. Class 0/I dust reservoirs (top-{f_bin_lt200*100:.1f}% upper-quartile comparison):")
print(f"  Orion Class 0 ALMA (Tobin+20): med={orion_c0_med:.1f}, mean={orion_c0_mean:.1f}, top-25% mean={orion_c0_top:.1f} M_earth")
print(f"  Perseus Class 0 ALMA 1mm (N={len(c0_alma)}): med={np.median(c0_alma):.1f}, mean={np.mean(c0_alma):.1f}, top-25% mean={pers_c0_alma_top:.1f} M_earth")
print(f"  Perseus Class 0 VLA 9mm  (N={len(c0_vla)}): med={np.median(c0_vla):.1f}, mean={np.mean(c0_vla):.1f}, top-25% mean={pers_c0_vla_top:.1f} M_earth")
print(f"  Max GI disc (M_d=0.35 M_*, [Fe/H]=-0.2): 0.30 Msun M-dwarf={mdw_gi_dust:.1f} M_earth, IMF-avg ({mean_Mstar_bin:.2f} Msun)={imf_gi_dust:.1f} M_earth")

# B4. Sumi+23 & Gould+22 MC budgets + Corrected Separation-Matched Conditional Bound-Survivor Accounting
rng_b = np.random.default_rng(2026)
N_MC = 100000
logZ_s = split_normal(np.log10(2.18), np.log10(2.70 / 2.18), np.log10(2.18 / 0.78), N_MC, rng_b)
Z_s_b = 10.0**logZ_s
a4_s_b = np.clip(split_normal(0.96, 0.47, 0.27, N_MC, rng_b), 0.1, 2.5)


def int_pl_mearth(m1, m2, Z, a):
    ln10 = np.log(10.0)
    N_p = Z * (8.0**a) / (a * ln10) * (m1**(-a) - m2**(-a))
    x = 1.0 - a
    M_int = np.where(np.abs(x) < 1e-4, np.log(m2 / m1), (m2**x - m1**x) / x)
    M_p = Z * (8.0**a) / ln10 * M_int
    return N_p, M_p


N_sub_s, M_sub_s = int_pl_mearth(0.33, 30.0, Z_s_b, a4_s_b)
N_1_30_s, M_1_30_s = int_pl_mearth(1.0, 30.0, Z_s_b, a4_s_b)
Z_g_b = np.clip(rng_b.normal(0.28, 0.09, N_MC), 0.01, 2.0)
p_g_b = rng_b.uniform(0.9, 1.2, N_MC)
N_sub_g, M_sub_g = int_pl_mearth(0.33, 30.0, Z_g_b * (38.0 / 8.0) ** p_g_b, p_g_b)
N_1_30_g, _ = int_pl_mearth(1.0, 30.0, Z_g_b * (38.0 / 8.0) ** p_g_b, p_g_b)

print(f"\nB4. Required solid budget per GI binary (Sumi+23 CR2 MC):")
print(f"  Sumi+23 [0.33, 30] M_earth: N={np.median(N_sub_s):.2f} [{np.percentile(N_sub_s,16):.2f}, {np.percentile(N_sub_s,84):.2f}]/star, M={np.median(M_sub_s):.1f} [{np.percentile(M_sub_s,16):.1f}, {np.percentile(M_sub_s,84):.1f}] M_earth/star")
print(f"  Sumi+23 [1.0,  30] M_earth: N={np.median(N_1_30_s):.2f} [{np.percentile(N_1_30_s,16):.2f}, {np.percentile(N_1_30_s,84):.2f}]/star, M={np.median(M_1_30_s):.1f} [{np.percentile(M_1_30_s,16):.1f}, {np.percentile(M_1_30_s,84):.1f}] M_earth/star")
print(f"  Gould+22 [0.33, 30] M_earth: N={np.median(N_sub_g):.2f} [{np.percentile(N_sub_g,16):.2f}, {np.percentile(N_sub_g,84):.2f}]/star, M={np.median(M_sub_g):.1f} [{np.percentile(M_sub_g,16):.1f}, {np.percentile(M_sub_g,84):.1f}] M_earth/star")
for f_ej in [0.50, 0.70, 0.85, 0.95]:
    m_req = M_sub_s / (f_bin_lt200 * f_ej)
    n_req = N_sub_s / (f_bin_lt200 * f_ej)
    p_orion_mean = float((m_req > orion_c0_mean).mean() * 100.0)
    p_mdw = float((m_req > mdw_gi_dust).mean() * 100.0)
    print(f"  F_ej={f_ej:.2f}: M_req={np.median(m_req):5.1f}[{np.percentile(m_req,16):5.1f},{np.percentile(m_req,84):5.1f}] Me/bin | N_req={np.median(n_req):5.1f}/bin | P(>124Me)={p_orion_mean:4.1f}%, P(>221Me)={p_mdw:4.1f}%")

for label, m_av in [("Orion Class 0 ALMA top-25%", orion_c0_top),
                    ("Perseus Class 0 ALMA 1mm top-25%", pers_c0_alma_top),
                    ("IMF-avg max GI disc [Fe/H]=-0.2", imf_gi_dust),
                    ("Perseus Class 0 VLA 9mm top-25%", pers_c0_vla_top)]:
    m_fid = f_bin_lt200 * 0.50 * 0.30 * m_av
    eps_req = float(np.median(M_sub_s)) / (f_bin_lt200 * 0.50 * m_av)
    print(f"  Top-25% dust yield ({label:32s}, {m_av:5.1f} Me): eps=0.30,F_ej=0.50 -> {m_fid:5.2f} Me/star ({m_fid/np.median(M_sub_s)*100:4.1f}% of Sumi+23); req eps={eps_req*100:4.1f}%")

# B5. Corrected Separation-Matched Conditional Bound-Survivor Accounting
#     (Explicitly derived from Moe & Kratter 2021 [1912.01699], Sumi+23 [2303.08280] Sec. 5,
#      Suzuki+16 [1612.03939], Poleski+21 [2104.02079], and 2601.03820 Table 1 & Sec. 4.3)
def s_bin_mk21(loga, s10=0.15, a_hi=200.0):
    loga_hi = np.log10(a_hi)
    return np.where(loga <= 0.0, 0.0,
           np.where(loga <= 1.0, s10 * loga,
           np.where(loga < loga_hi, s10 + (1.0 - s10) * (loga - 1.0) / (loga_hi - 1.0), 1.0)))


loga_grid = np.linspace(-2.0, 4.5, 6501)
mk_results = {}
print(f"\nB5. Corrected separation-matched conditional bound-survivor accounting:")
for tag, s10_mk, a_hi_mk in [("Nominal (S10=0.15, a_hi=200)", 0.15, 200.0),
                             ("Upper   (S10=0.32, a_hi=80) ", 0.32, 80.0),
                             ("Lower   (S10=0.03, a_hi=400)", 0.03, 400.0)]:
    f_eff_200 = f_no_pl = 0.0
    for m1, m2, mf, mu_a, sig_a in bins_offner:
        msk = (m_g >= m1) & (m_g < m2)
        w = float(np.trapezoid(pdf_sys[msk], logm_g[msk]))
        p_a = norm.pdf(loga_grid, loc=np.log10(mu_a), scale=sig_a)
        p_a /= np.trapezoid(p_a, loga_grid)
        sb = s_bin_mk21(loga_grid, s10_mk, a_hi_mk)
        m200 = loga_grid <= np.log10(200.0)
        f_eff_200 += w * mf * float(np.trapezoid(p_a[m200] * sb[m200], loga_grid[m200]))
        f_no_pl += w * mf * float(np.trapezoid(p_a * (1.0 - sb), loga_grid))
    mean_s200 = f_eff_200 / f_bin_lt200
    # Sumi+23 Sec. 5: f_close = 2.5 +/- 0.3 (a < 0.8 au, 0.5-4 R_earth); f_bound = 3.6 +0.7/-0.4 (a < 12 au)
    n_close_bin = f_eff_200 * (2.5 / (1.0 - f_no_pl))
    n_lt12_bin = f_eff_200 * (3.6 / (1.0 - f_no_pl))
    mk_results[tag.split()[0]] = (mean_s200, f_no_pl, n_close_bin, n_lt12_bin)
    print(f"  MK21 {tag}: <S_bin>(<200)={mean_s200:.3f}, F_no_pl={f_no_pl:.3f} -> N_close_in_bin(<0.8 au)={n_close_bin:.3f}/star; if S_bin holds to 12 au -> N_in_bin(<12 au)={n_lt12_bin:.3f}/star")

# General conditional population-level upper limits on f_ret,in / F_muFFP
med_N_sub = float(np.median(N_sub_s))
med_N_1_30 = float(np.median(N_1_30_s))
n_bin_12_nom = mk_results["Nominal"][3]
n_bin_12_lo = mk_results["Lower"][3]
n_bin_12_hi = mk_results["Upper"][3]
print(f"  General conditional population-level target limits on f_ret,in / F_muFFP (at Sumi+23 medians):")
print(f"    vs all-star snow-line bound (Suzuki+16/Sumi+23, 1.1/star):                <= {1.1/med_N_sub:.3f} [0.33-30 Me], <= {1.1/med_N_1_30:.3f} [1-30 Me]")
print(f"    vs all-star total bound <12 au (Sumi+23, 3.6/star):                       <= {3.6/med_N_sub:.3f} [0.33-30 Me], <= {3.6/med_N_1_30:.3f} [1-30 Me]")
print(f"    vs MK21-suppressed binary share <12 au ({n_bin_12_nom:.3f} [{n_bin_12_lo:.3f}-{n_bin_12_hi:.3f}]/star): <= {n_bin_12_nom/med_N_sub:.3f} [0.33-30 Me], <= {n_bin_12_nom/med_N_1_30:.3f} [1-30 Me]")
print(f"    (Equivalently, if f_dest=0 & f_ret,in=1-F_muFFP, respecting 1.1/star needs F_muFFP >= {med_N_sub/(med_N_sub+1.1):.3f} [0.33-30 Me] / {med_N_1_30/(med_N_1_30+1.1):.3f} [1-30 Me];")
print(f"     respecting 3.6/star needs F_muFFP >= {med_N_sub/(med_N_sub+3.6):.3f} [0.33-30 Me] / {med_N_1_30/(med_N_1_30+3.6):.3f} [1-30 Me];")
print(f"     respecting MK21 {n_bin_12_nom:.3f}/star needs F_muFFP >= {med_N_sub/(med_N_sub+n_bin_12_nom):.3f} [0.33-30 Me] / {med_N_1_30/(med_N_1_30+n_bin_12_nom):.3f} [1-30 Me].)")

# Single-run illustration ONLY: 2601.03820 Table 1 (k=2 inner S-type survivors out of n=9 arbitrary test planets)
# Must include exact binomial small-sample uncertainty (prevents any overproduction claim from one run!)
k_tab1, n_tab1 = 2, 9
f_in_lo95 = float(beta_dist.ppf(0.025, k_tab1, n_tab1 - k_tab1 + 1))
f_in_hi95 = float(beta_dist.ppf(0.975, k_tab1 + 1, n_tab1 - k_tab1))
ratio_tab1 = k_tab1 / float(n_tab1 - k_tab1)
r_lo95 = f_in_lo95 / (1.0 - f_in_lo95)
r_hi95 = f_in_hi95 / (1.0 - f_in_hi95)

# Joint MC propagation: Jeffreys Beta(2.5, 7.5) & Uniform Beta(3, 8) for 2/9 x Sumi+23 posterior
rng_t1 = np.random.default_rng(202605)
f_j_draw = rng_t1.beta(2.5, 7.5, N_MC)
r_j_draw = f_j_draw / (1.0 - f_j_draw)
s_j_033 = N_sub_s * r_j_draw
s_j_1 = N_1_30_s * r_j_draw
qj_033 = np.percentile(s_j_033, [2.5, 16, 50, 84, 97.5])
qj_1 = np.percentile(s_j_1, [2.5, 16, 50, 84, 97.5])
p_j033_lt11 = float((s_j_033 < 1.1).mean() * 100.0)
p_j033_lt36 = float((s_j_033 < 3.6).mean() * 100.0)
p_j1_lt11 = float((s_j_1 < 1.1).mean() * 100.0)
p_j1_lt36 = float((s_j_1 < 3.6).mean() * 100.0)
p_j1_ltmk = float((s_j_1 < n_bin_12_nom).mean() * 100.0)

f_u_draw = rng_t1.beta(3.0, 8.0, N_MC)
r_u_draw = f_u_draw / (1.0 - f_u_draw)
qu_033 = np.percentile(N_sub_s * r_u_draw, [2.5, 16, 50, 84, 97.5])
qu_1 = np.percentile(N_1_30_s * r_u_draw, [2.5, 16, 50, 84, 97.5])

print(f"  Single-run illustration ONLY — 2601.03820 Table 1 (2/9 inner S-type survivors among arbitrary test planets):")
print(f"    Exact Clopper-Pearson 95% CI on f_ret,in (2/9): [{f_in_lo95*100:.2f}%, {f_in_hi95*100:.2f}%] -> r=f_ret,in/(1-f_ret,in) = {ratio_tab1:.3f}, 95% CP [{r_lo95:.4f}, {r_hi95:.4f}]")
print(f"    At Sumi+23 medians (binomial 95% CP only): [0.33-30 Me] pt={med_N_sub*ratio_tab1:.2f}, 95% CP [{med_N_sub*r_lo95:.2f}, {med_N_sub*r_hi95:.2f}]/star; [1-30 Me] pt={med_N_1_30*ratio_tab1:.2f}, 95% CP [{med_N_1_30*r_lo95:.2f}, {med_N_1_30*r_hi95:.2f}]/star")
print(f"    Joint MC (Jeffreys Beta(2.5,7.5) x Sumi+23): [0.33-30 Me] med={qj_033[2]:.2f}, 68%=[{qj_033[1]:.2f}, {qj_033[3]:.2f}], 95%=[{qj_033[0]:.2f}, {qj_033[4]:.2f}]/star (P<1.1={p_j033_lt11:.1f}%, P<3.6={p_j033_lt36:.1f}%)")
print(f"                                                 [1.0-30 Me]  med={qj_1[2]:.2f}, 68%=[{qj_1[1]:.2f}, {qj_1[3]:.2f}], 95%=[{qj_1[0]:.2f}, {qj_1[4]:.2f}]/star (P<1.1={p_j1_lt11:.1f}%, P<3.6={p_j1_lt36:.1f}%, P<0.296={p_j1_ltmk:.1f}%)")
print(f"    Joint MC cross-check (Uniform Beta(3,8)):    [0.33-30 Me] 95%=[{qu_033[0]:.2f}, {qu_033[4]:.2f}]/star; [1.0-30 Me] 95%=[{qu_1[0]:.2f}, {qu_1[4]:.2f}]/star")
print("    => Because 95% intervals extend well below 1.1/star (and below 0.296/star for 1-30 Me), Table 1 alone CANNOT establish inner-survivor overproduction.")

assert abs(f_in_lo95 - 0.0281) < 0.001 and abs(f_in_hi95 - 0.6001) < 0.001
assert med_N_sub * r_lo95 < 1.1 and med_N_1_30 * r_lo95 < n_bin_12_nom < 1.1
assert abs(med_N_1_30 - 6.37) < 0.15
assert abs(float(np.median(M_sub_s)) - 32.1) < 0.6
assert abs(mk_results["Nominal"][2] - 0.206) < 0.01
assert abs(mk_results["Nominal"][3] - 0.296) < 0.01


# =====================================================================
# PILLAR C: Empirical Cross-Region Substellar IMF Comparison,
#           NGC 1333 Tension Resolution, Multiplicity Audit & Ionization
# =====================================================================
print("\n" + "=" * 78)
print("PILLAR C: EMPIRICAL SUBSTELLAR IMF COMPARISON, MULTIPLICITY & IONIZATION")
print("=" * 78)

# C1. IC 348 empirical substellar IMF inside Cycle 3 NIRCam & unbinned MLE
is_cand = np.array([x in set(l25_cand_names) for x in lrl])
m_c3_all = in_c3 & is_dedup
m_c3_conf = in_c3 & is_dedup & (~is_cand)

n_1_4_all = int((m_c3_all & (mass_mj >= 1.0) & (mass_mj < 4.0)).sum())
n_1_4_conf = int((m_c3_conf & (mass_mj >= 1.0) & (mass_mj < 4.0)).sum())
n_1_5_all = int((m_c3_all & (mass_mj >= 1.0) & (mass_mj < 5.0)).sum())
n_1_5_conf = int((m_c3_conf & (mass_mj >= 1.0) & (mass_mj < 5.0)).sum())
assert n_1_4_all == n_1_5_all and n_1_4_conf == n_1_5_conf  # zero C3 objects in [4, 5) M_Jup
n_5_13_all = int((m_c3_all & (mass_mj >= 5.0) & (mass_mj < 13.0)).sum())
n_5_13_conf = int((m_c3_conf & (mass_mj >= 5.0) & (mass_mj < 13.0)).sum())
n_13_75_all = int((m_c3_all & (mass_mj >= 13.0) & (mass_mj < 75.0)).sum())


def fit_alpha3_mle(masses_arr, m_min, m_max):
    sel = masses_arr[(masses_arr >= m_min) & (masses_arr <= m_max)]
    x = np.log(sel / m_min)
    L = np.log(m_max / m_min)
    n = len(x)

    def nll(a):
        a = float(a)
        if abs(a) < 1e-7:
            return n * np.log(L)
        logZ = (np.log1p(-np.exp(-a * L)) - np.log(a)) if a > 0 else (
            (-a * L) + np.log1p(-np.exp(a * L)) - np.log(-a)
        )
        return n * logZ + a * float(np.sum(x))

    res = minimize(lambda p: nll(p[0]), x0=[-0.5], method="BFGS")
    ah = float(res.x[0])
    fmin = float(res.fun)
    l68 = brentq(lambda a: nll(a) - fmin - 0.5, ah - 3.0, ah)
    h68 = brentq(lambda a: nll(a) - fmin - 0.5, ah, ah + 3.0)
    return n, ah, l68, h68


n_ic_2, ah_ic_2, l68_2, h68_2 = fit_alpha3_mle(mass_mj[m_c3_all], 2.0, 75.0)
n_ic_3c, ah_ic_3c, l68_3c, h68_3c = fit_alpha3_mle(mass_mj[m_c3_conf], 3.0, 75.0)

lam_ngc_all = 50.0 * (n_1_4_all / float(m_c3_all.sum()))
lam_ngc_conf = 50.0 * (n_1_4_conf / float(m_c3_all.sum()))
p0_ngc_all = float(np.exp(-lam_ngc_all))
p0_ngc_conf = float(np.exp(-lam_ngc_conf))
ul95_ngc = -np.log(0.05) / 50.0 * 100.0

norm_sys_st = float(np.trapezoid(chabrier05(m_g, "system"), logm_g))
g_1_5 = np.logspace(np.log10(1.0 * MJUP_IN_MSUN), np.log10(5.0 * MJUP_IN_MSUN), 4000)
g_5_13 = np.logspace(np.log10(5.0 * MJUP_IN_MSUN), np.log10(13.0 * MJUP_IN_MSUN), 4000)
chab_sys_1_5 = 100.0 * float(np.trapezoid(chabrier05(g_1_5, "system"), np.log10(g_1_5))) / norm_sys_st
chab_sys_5_13 = 100.0 * float(np.trapezoid(chabrier05(g_5_13, "system"), np.log10(g_5_13))) / norm_sys_st

print("C1. IC 348 Cycle 3 empirical substellar IMF & NGC 1333 [1, 4) M_Jup consistency:")
print(f"  IC 348 C3 (all/conf): [1,5)={n_1_5_all}/{n_1_5_conf} ({n_1_5_all/227*100:.2f}/{n_1_5_conf/227*100:.2f} per 100 ext-lim stars), [5,13)={n_5_13_all}/{n_5_13_conf} ({n_5_13_all/227*100:.2f}/{n_5_13_conf/227*100:.2f} per 100 ext-lim stars), [13,75)={n_13_75_all}")
print(f"  Chabrier (2005) system IMF: [1,5)={chab_sys_1_5:.2f}/100 stars, [5,13)={chab_sys_5_13:.2f}/100 stars (underpredicts IC 348 by {n_1_5_all/227*100/chab_sys_1_5:.1f}x and {n_5_13_all/227*100/chab_sys_5_13:.1f}x)")
print(f"  IC 348 MLE slope alpha_3: all [2,75] Mj (N={n_ic_2}) = {ah_ic_2:+.3f} [{l68_2:+.3f}, {h68_2:+.3f}]; conf [3,75] Mj (N={n_ic_3c}) = {ah_ic_3c:+.3f} [{l68_3c:+.3f}, {h68_3c:+.3f}]")
print(f"  NGC 1333 NIRISS (~50 members) expected [1,4) Mj from IC 348: lam_all={lam_ngc_all:.2f} (P(0)={p0_ngc_all:.3f}), lam_conf={lam_ngc_conf:.2f} (P(0)={p0_ngc_conf:.3f}); 95% UL < {ul95_ngc:.2f}% (vs IC 348 {n_1_5_all/m_c3_all.sum()*100:.2f}%)")

assert p0_ngc_all > 0.20 and p0_ngc_conf > 0.50

# C2. Empirical Mass-Function Power-Law Intersection M_cross & IMF-Baseline Sensitivity
#     (Strictly an empirical comparison of extrapolated substellar vs muFFP mass functions,
#      NOT a direct measurement of formation-channel fractions!)
def sumi_norm(a3):
    M1, a1, a2 = 0.86, 1.32, 0.13
    ln10 = np.log(10.0)
    I_hi = (M1**a1) * (8.0**(-a1) - M1**(-a1)) / (-a1 * ln10)
    I_mid = (M1**a2) * (M1**(-a2) - 0.08**(-a2)) / (-a2 * ln10)
    c3 = (0.08 / M1) ** (-a2) * (0.08**a3)
    I_bd = c3 * (0.08**(-a3) - (3e-4) ** (-a3)) / (-a3 * ln10)
    M_tot = (
        (M1**a1) * (8.0**(1 - a1) - M1**(1 - a1)) / ((1 - a1) * ln10)
        + (M1**a2) * (M1**(1 - a2) - 0.08**(1 - a2)) / ((1 - a2) * ln10)
        + c3 * (0.08**(1 - a3) - (3e-4) ** (1 - a3)) / ((1 - a3) * ln10)
    )
    return I_hi + I_mid + I_bd, I_hi + I_mid, M_tot / (I_hi + I_mid + I_bd)


It0, Is0, mm0 = sumi_norm(-0.58)
assert abs(mm0 - 2.18 / 5.48) < 0.005

rng_c = np.random.default_rng(202604)
a3_s = split_normal(-0.58, 0.12, 0.16, N_MC, rng_c)
a4_s = np.clip(split_normal(0.96, 0.47, 0.27, N_MC, rng_c), 0.10, 3.0)
Z_s = np.clip(split_normal(2.18, 0.52, 1.40, N_MC, rng_c), 0.05, 10.0)

M_norm = 8.0 * MEARTH_IN_MSUN
c_bd_ref = (0.08 / 0.86) ** (-0.13)
ln10 = np.log(10.0)
I_st_const = (
    (0.86**1.32) * (8.0**(-1.32) - 0.86**(-1.32)) / (-1.32 * ln10)
    + (0.86**0.13) * (0.86**(-0.13) - 0.08**(-0.13)) / (-0.13 * ln10)
)
I_bd_arr = c_bd_ref * (0.08**a3_s) * (0.08**(-a3_s) - (3e-4) ** (-a3_s)) / (-a3_s * ln10)
I_tot_arr = I_st_const + I_bd_arr
Z_per_st = Z_s * (I_tot_arr / I_st_const)

print(f"\nC2. Empirical power-law intersection M_cross (IMF-baseline sensitivity; NOT a channel measurement):")
print(f"  Sumi+23 Eq.(5) mean mass check: {mm0:.4f} Msun vs Z/Z^Msun = {2.18/5.48:.4f} Msun (0.6% agreement)")
for f_free, tag in [(1.0, "Sumi+23 BD PL vs muFFP PL (f_free=1.0)"),
                    (0.5, "Sumi+23 BD PL vs muFFP PL (f_free=0.5)")]:
    rhs = (f_free * Z_s * I_tot_arr) / (c_bd_ref * (M_norm / 0.08) ** (-a3_s))
    mc = M_norm * (rhs ** (1.0 / (a4_s - a3_s))) / MJUP_IN_MSUN
    qm = np.percentile(mc, [2.5, 16, 50, 84, 97.5])
    print(f"  {tag:40s}: M_cross = {qm[2]:.2f} M_Jup (68%: [{qm[1]:.2f}, {qm[3]:.2f}], 95%: [{qm[0]:.2f}, {qm[4]:.2f}])")
    if f_free == 1.0:
        assert abs(qm[2] - 1.01) < 0.05

for tag, n_sub, a3m, a3s in [("IC 348 empirical ALL (73/227)", 73.0 / 227.0, -0.17, 0.11),
                             ("IC 348 empirical CONF (54/227)", 54.0 / 227.0, -0.35, 0.15)]:
    a3_ic = rng_c.normal(a3m, a3s, N_MC)
    m1, m2, m0 = 2.0 * MJUP_IN_MSUN, 75.0 * MJUP_IN_MSUN, 10.0 * MJUP_IN_MSUN
    I_ic = np.where(np.abs(a3_ic) < 1e-6, np.log10(m2 / m1),
                    ((m2 / m0) ** (-a3_ic) - (m1 / m0) ** (-a3_ic)) / (-a3_ic * ln10))
    A_ic = n_sub / I_ic
    mc_ic = np.exp((np.log(Z_per_st / A_ic) + a4_s * np.log(M_norm) - a3_ic * np.log(m0)) / (a4_s - a3_ic)) / MJUP_IN_MSUN
    q = np.percentile(mc_ic, [16, 50, 84])
    print(f"  {tag:40s}: M_cross = {q[1]:.2f} M_Jup (68%: [{q[0]:.2f}, {q[2]:.2f}])")

m_gx = np.logspace(np.log10(0.05 * MJUP_IN_MSUN), np.log10(75.0 * MJUP_IN_MSUN), 3000)
for mode in ["individual", "system"]:
    norm_c = float(np.trapezoid(chabrier05(m_g, mode), logm_g))
    cc = chabrier05(m_gx, mode) / norm_c
    mc_c = np.empty(10000)
    for i in range(10000):
        pl_c = Z_per_st[i] * (m_gx / M_norm) ** (-a4_s[i])
        idx = np.where(cc >= pl_c)[0]
        mc_c[i] = m_gx[idx[0]] / MJUP_IN_MSUN if len(idx) > 0 else 75.0
    q = np.percentile(mc_c, [16, 50, 84])
    print(f"  Chabrier (2005) {mode:10s} log-normal    : M_cross = {q[1]:.2f} M_Jup (68%: [{q[0]:.2f}, {q[2]:.2f}])")

# C3. Multiplicity exact Fisher/Clopper-Pearson tests & Hut-Bahcall ionization timescales
print(f"\nC3. Multiplicity statistical audit & dynamical ionization timescales:")
for nm, k, n in [("Taurus (<29 Mj, Bouy+26)", 4, 67),
                 ("Taurus (<50 Mj, Bouy+26)", 8, 94),
                 ("Upper Sco (<29-50 Mj, Bouy+26)", 0, 80),
                 ("IC 348 BDs+PMOs (>70 au, Luhman+25)", 2, 79),
                 ("IC 348 PMOs <13 Mj (>70 au)", 1, 36),
                 ("ONC JuMBOs NIRSpec (Luhman 25)", 0, 7)]:
    lo95 = 0.0 if k == 0 else float(beta_dist.ppf(0.025, k, n - k + 1))
    hi95 = 1.0 if k == n else float(beta_dist.ppf(0.975, k + 1, n - k))
    hi68_j = float(beta_dist.ppf(0.84, k + 0.5, n - k + 0.5))
    print(f"  {nm:37s}: {k:2d}/{n:2d} ({k/n*100:5.2f}%) | 95% CP: [{lo95*100:4.2f}%, {hi95*100:5.2f}%] | 68% Jeffreys hi={hi68_j*100:5.2f}%")

p_f_29 = fisher_exact([[4, 63], [0, 80]])[1]
p_f_29c = fisher_exact([[3, 63], [0, 80]])[1]
p_f_50 = fisher_exact([[8, 86], [0, 80]])[1]
p_f_50c = fisher_exact([[6, 86], [0, 80]])[1]
print(f"  Fisher exact (Taurus vs Upper Sco): <29 Mj p={p_f_29:.4f} (conf-only p={p_f_29c:.4f}); <50 Mj p={p_f_50:.4f} (cons p={p_f_50c:.4f})")
assert abs(p_f_29 - 0.04105) < 1e-4 and abs(p_f_50 - 0.00793) < 1e-4


def hb83_ionization(m1_mj, m2_mj, a_au, m3_msun=0.35, v_kms=2.0, n_pc3=5e4):
    """Hut & Bahcall (1983) Eq. 5.1 soft-binary ionization cross section & timescale."""
    m1, m2, m3 = m1_mj * MJUP_KG, m2_mj * MJUP_KG, m3_msun * MSUN_KG
    a, v = a_au * AU_M, v_kms * 1e3
    v_orb = np.sqrt(G_SI * (m1 + m2) / a) / 1e3
    e_b_erg = G_SI * m1 * m2 / (2.0 * a) * 1e7
    sig_m2 = (40.0 * np.pi / 3.0) * (G_SI * m3 * a / v**2) * (m3 / (m1 + m2))
    tau_myr = 1.0 / ((n_pc3 / PC_M**3) * sig_m2 * v) / (1e6 * YR_S)
    return v_orb, e_b_erg, sig_m2 / AU_M**2, tau_myr


vo_j, eb_j, sig_j, tau_j = hb83_ionization(1.0, 1.0, 35.0, 0.35, 2.0, 5e4)
assert abs(sig_j / 2.09e7 - 1.0) < 0.02 and abs(tau_j * 1e3 - 19.9) < 0.5
print(f"  2507.11786 benchmark (1+1 Mj, 35 au, ONC): sigma_ion={sig_j:.2e} au^2, tau_ion={tau_j*1e3:.1f} kyr")

for nm, m1, m2, a_au, n_pc3, v_kms in [
    ("J0427+2615 AB (Taurus)", 4.5, 3.9, 16.0, 10.0, 1.0),
    ("LRL 11043/11044 (IC 348)", 12.0, 6.0, 72.0, 200.0, 0.7),
    ("LRL 1546/11056 (IC 348)", 18.0, 8.0, 85.0, 200.0, 0.7),
    ("NN10 AB (NGC 1333)", 20.0, 10.0, 164.0, 500.0, 0.9),
    ("Oph 98 AB (Ophiuchus)", 15.0, 8.0, 200.0, 50.0, 1.0),
    ("Oph 11 AB (Ophiuchus)", 14.0, 11.0, 243.0, 50.0, 1.0),
    ("ONC JuMBO (1+1 Mj, 100 au)", 1.0, 1.0, 100.0, 5e4, 2.0),
]:
    vo, eb, _, tau = hb83_ionization(m1, m2, a_au, 0.35, v_kms, n_pc3)
    t_str = f"{tau*1e3:5.1f} kyr" if tau < 0.5 else f"{tau:5.1f} Myr"
    print(f"  {nm:28s}: v_orb={vo:.3f} km/s, E_b={eb:.2e} erg, tau_ion={t_str}, v_ej(2km/s)/v_orb={2.0/vo:.1f}x")

dt = time.perf_counter() - t0
print(f"\nALL VERIFICATION ASSERTIONS PASSED in {dt:.2f} s.")
