#!/usr/bin/env python3
"""Self-contained offline verification script for Physics Commons problem PC-000786 (PC-786, Revision 2):
'Solubility and aggregation of proteins in crowded cells'.

Uses Python 3 stdlib + numpy + scipy ONLY, reads exclusively from ./data/ relative to this file,
runs deterministically, reproduces every quantitative result in SOLUTION.md and CHANGES.md,
verifies Theorems 1-4 against exact steady-state ODE integration (Radau) and algebraic residuals,
asserts all core mathematical and empirical statements, and exits 0.
"""
import csv
import time
from pathlib import Path
import numpy as np
from scipy import stats
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

T0 = time.perf_counter()
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RNG = np.random.default_rng(42)

R_KJ = 8.314462618e-3  # kJ / (mol K)
DAY = 86400.0          # s
NA = 6.02214076e23


def ffloat(x):
    if x is None:
        return np.nan
    s = str(x).strip()
    if s in ("", "NA", "NaN", "nan", "-"):
        return np.nan
    return float(s)


def boot_ci(vals, weights, n_boot=1000):
    n = len(weights)
    idx = RNG.integers(0, n, size=(n_boot, n))
    w = weights[idx]
    v = vals[idx]
    est = np.sum(w * v, axis=1) / np.sum(w, axis=1)
    lo, hi = np.percentile(est, [2.5, 97.5])
    return float(lo), float(hi)


def load_csv(rel_path):
    with open(DATA_DIR / rel_path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# =============================================================================
# SECTION 1: E. COLI ASSAY-DERIVED SOLUBILITY PROXY BUDGET (eSOL x Gyorkei x Schmidt)
# =============================================================================
print("=" * 78)
print("SECTION 1: E. COLI ASSAY-DERIVED SOLUBILITY PROXY BUDGET (eSOL x Gyorkei x Schmidt)")
print("=" * 78)

esol_all = load_csv("esol_cytoplasmic_all.csv")
sols_all = np.array([ffloat(r["sol"]) for r in esol_all])
n_esol_cyto_all = len(esol_all)
assert n_esol_cyto_all == 2276
print(f"All eSOL Cytoplasmic proteins (PURE cell-free assay, N={n_esol_cyto_all}): "
      f"High(>=70%)={np.mean(sols_all>=70)*100:.1f}%, "
      f"Mid(30-70%)={np.mean((sols_all>=30)&(sols_all<70))*100:.1f}%, "
      f"Low(<30%)={np.mean(sols_all<30)*100:.1f}%, "
      f"Mean Sol={np.mean(np.clip(sols_all,0,100)):.1f}%")

ecoli = load_csv("ecoli_integrated.csv")
cond22 = load_csv("ecoli_conditions_22.csv")
c22_map = {r["condition"]: r for r in cond22}

cyto = [r for r in ecoli if r["esol_loc"] == "Cytoplasmic" and not np.isnan(ffloat(r["esol_sol"]))]
assert len(cyto) == 1478
cyto_both = [r for r in cyto if r["gyorkei_pheno"] not in ("", "NA")]
assert len(cyto_both) == 1346

sol_c = np.array([ffloat(r["esol_sol"]) for r in cyto])
sol_clip = np.clip(sol_c, 0.0, 100.0) / 100.0

# Continuous cell-free chaperone-rescued solubility (Niwa 2012 GroE/KJE on <30% assayed subset)
sol_chap = np.empty(len(cyto))
for i, r in enumerate(cyto):
    base = sol_clip[i]
    gr = ffloat(r["esol_groe_sol"])
    kj = ffloat(r["esol_kje_sol"])
    if not np.isnan(gr) or not np.isnan(kj):
        best = np.nanmax([gr, kj]) / 100.0
        sol_chap[i] = max(base, min(1.0, best))
    else:
        sol_chap[i] = base

cond_tags = [
    ("Glucose", "Glucose"),
    ("LB", "LB"),
    ("42°C glucose", "42C_glucose"),
    ("Osmotic-stress glucose", "Osmotic-stress_glucose"),
    ("Stationary phase 1 day", "Stationary_phase_1_day"),
    ("Stationary phase 3 days", "Stationary_phase_3_days"),
]

print(f"\nSchmidt x eSOL Cytoplasmic matched proxy budget (N={len(cyto)}):")
ecoli_summary = {}
for cname, tag in cond_tags:
    wm = np.array([0.0 if np.isnan(ffloat(r[f"fg_{tag}"])) else ffloat(r[f"fg_{tag}"]) for r in cyto])
    wn = np.array([0.0 if np.isnan(ffloat(r[f"copies_{tag}"])) else ffloat(r[f"copies_{tag}"]) for r in cyto])
    hi = (sol_c >= 70.0).astype(float)
    mid = ((sol_c >= 30.0) & (sol_c < 70.0)).astype(float)
    lo = (sol_c < 30.0).astype(float)
    cf_m = float(np.sum(wm * sol_clip) / np.sum(wm) * 100.0)
    cf_n = float(np.sum(wn * sol_clip) / np.sum(wn) * 100.0)
    ch_m = float(np.sum(wm * sol_chap) / np.sum(wm) * 100.0)
    hi_m = float(np.sum(wm * hi) / np.sum(wm) * 100.0)
    mid_m = float(np.sum(wm * mid) / np.sum(wm) * 100.0)
    lo_m = float(np.sum(wm * lo) / np.sum(wm) * 100.0)
    hi_n = float(np.sum(wn * hi) / np.sum(wn) * 100.0)
    lo_n = float(np.sum(wn * lo) / np.sum(wn) * 100.0)
    cov = ffloat(c22_map[cname]["esol_cyto_fg"]) / ffloat(c22_map[cname]["cyto_fg"]) * 100.0
    ecoli_summary[cname] = (cf_m, ch_m, hi_m, mid_m, lo_m, cov)
    print(f"  {cname:24s} (cov={cov:4.1f}%): >=70% Mass={hi_m:5.1f}% (Mol={hi_n:5.1f}%) | "
          f"30-70% Mass={mid_m:4.1f}% | <30% Mass={lo_m:4.1f}% (Mol={lo_n:4.1f}%) | "
          f"Mean Sol CF={cf_m:5.1f}% (Mol={cf_n:5.1f}%) -> +GroE/KJE={ch_m:5.1f}% (+{ch_m-cf_m:4.1f}%)")

# Bootstrap 95% CIs, cutoff sensitivity, and missing-data worst-case bounds (Glucose & LB)
wm_glu = np.array([0.0 if np.isnan(ffloat(r["fg_Glucose"])) else ffloat(r["fg_Glucose"]) for r in cyto])
wm_lb  = np.array([0.0 if np.isnan(ffloat(r["fg_LB"])) else ffloat(r["fg_LB"]) for r in cyto])
ci_cf_g = boot_ci(sol_clip, wm_glu)
ci_cf_l = boot_ci(sol_clip, wm_lb)
cov_g = ffloat(c22_map["Glucose"]["esol_cyto_fg"]) / ffloat(c22_map["Glucose"]["cyto_fg"])
cov_l = ffloat(c22_map["LB"]["esol_cyto_fg"]) / ffloat(c22_map["LB"]["cyto_fg"])
cf_g_val = float(np.sum(wm_glu * sol_clip) / np.sum(wm_glu))
cf_l_val = float(np.sum(wm_lb * sol_clip) / np.sum(wm_lb))
print("\n  Bootstrap 95% CI continuous cell-free soluble mass proxy:")
print(f"    Glucose: {cf_g_val*100:.1f}% [95% CI {ci_cf_g[0]*100:.1f}%, {ci_cf_g[1]*100:.1f}%], "
      f"worst-case missing-data bounds (cov {cov_g*100:.1f}%): [{cov_g*cf_g_val*100:.1f}%, {(cov_g*cf_g_val+1-cov_g)*100:.1f}%]")
print(f"    LB     : {cf_l_val*100:.1f}% [95% CI {ci_cf_l[0]*100:.1f}%, {ci_cf_l[1]*100:.1f}%], "
      f"worst-case missing-data bounds (cov {cov_l*100:.1f}%): [{cov_l*cf_l_val*100:.1f}%, {(cov_l*cf_l_val+1-cov_l)*100:.1f}%]")

print("  Cutoff sensitivity (>=hi / <lo) on Glucose & LB Mass (%):")
for hi_t, lo_t in [(60, 40), (70, 30), (80, 20)]:
    m_hi = (sol_c >= hi_t).astype(float); m_lo = (sol_c < lo_t).astype(float)
    hg = np.sum(wm_glu*m_hi)/np.sum(wm_glu)*100; lg = np.sum(wm_glu*m_lo)/np.sum(wm_glu)*100
    hl = np.sum(wm_lb*m_hi)/np.sum(wm_lb)*100;  ll = np.sum(wm_lb*m_lo)/np.sum(wm_lb)*100
    ci_hg = boot_ci(m_hi, wm_glu); ci_lg = boot_ci(m_lo, wm_glu)
    print(f"    >={hi_t}%/<{lo_t}%: Glu High={hg:5.1f}% [{ci_hg[0]*100:.1f},{ci_hg[1]*100:.1f}] "
          f"Low={lg:4.1f}% [{ci_lg[0]*100:.1f},{ci_lg[1]*100:.1f}] | LB High={hl:5.1f}% Low={ll:4.1f}%")

# 5-Regime Assay-Derived Proxy Matrix (eSOL x Gyorkei 2022 x Schmidt 2016, N=1346)
print(f"\n5-Regime E. coli Assay-Derived Proxy Matrix (N={len(cyto_both)} matched across eSOL x Gyorkei 2022 x Schmidt 2016):")
regimes = []
for r in cyto_both:
    s = ffloat(r["esol_sol"]); gp = r["gyorkei_pheno"]
    if s >= 70.0 and gp == "Diffuse fluorescent":
        regimes.append("R1")
    elif s >= 70.0:
        regimes.append("R2")
    elif s >= 30.0:
        regimes.append("R3")
    else:
        m0 = ffloat(r["esol_minus_sol"])
        if np.isnan(m0):
            m0 = s
        gr = ffloat(r["esol_groe_sol"]); kj = ffloat(r["esol_kje_sol"])
        best = np.nanmax([gr, kj]) if (not np.isnan(gr) or not np.isnan(kj)) else np.nan
        if not np.isnan(best) and (best >= 50.0 or (best - m0) >= 20.0):
            regimes.append("R4a")
        else:
            regimes.append("R4b")
regimes = np.array(regimes)

for cname, tag in [("Glucose", "Glucose"), ("LB", "LB"), ("42°C glucose", "42C_glucose"), ("Stationary phase 1 day", "Stationary_phase_1_day")]:
    wm = np.array([0.0 if np.isnan(ffloat(r[f"fg_{tag}"])) else ffloat(r[f"fg_{tag}"]) for r in cyto_both])
    wn = np.array([0.0 if np.isnan(ffloat(r[f"copies_{tag}"])) else ffloat(r[f"copies_{tag}"]) for r in cyto_both])
    print(f"  [{cname}]")
    for code, desc in [
        ("R1",  "High cell-free sol & Diffuse OE (eSOL>=70%)"),
        ("R2",  "High cell-free sol, Agg OE (eSOL>=70%)"),
        ("R3",  "Intermediate cell-free sol (30<=eSOL<70%)"),
        ("R4a", "Low eSOL (<30%), GroE/KJE-rescued in vitro"),
        ("R4b", "Low eSOL (<30%), GroE/KJE-refractory in vitro"),
    ]:
        msk = (regimes == code)
        print(f"    {code:3s} {desc:48s}: Count={np.mean(msk)*100:5.1f}% | Mol={np.sum(wn[msk])/np.sum(wn)*100:5.1f}% | Mass={np.sum(wm[msk])/np.sum(wm)*100:5.1f}%")
    m_r12 = (regimes == "R1") | (regimes == "R2")
    m_r4a = (regimes == "R4a"); m_r4 = m_r4a | (regimes == "R4b")
    print(f"    R1+R2 High cell-free sol proxy (N={len(cyto_both)})     : Count={np.mean(m_r12)*100:5.1f}% | Mol={np.sum(wn[m_r12])/np.sum(wn)*100:5.1f}% | Mass={np.sum(wm[m_r12])/np.sum(wm)*100:5.1f}% | R4a/R4 mass={np.sum(wm[m_r4a])/np.sum(wm[m_r4])*100:.1f}%")

# Direct in vivo concentration vs dilute cell-free eSOL c_sat^eSOL proxy
print("\nDirect E. coli c_vivo vs dilute cell-free eSOL c_sat^eSOL proxy (Sol<80%, Yield>0):")
for cname, tag in [("Glucose", "Glucose"), ("LB", "LB")]:
    V = ffloat(c22_map[cname]["vol_fL"])
    for f_aq, vlbl in [(1.0, "whole-cell V"), (0.55, "aqueous 0.55*V")]:
        tot_m = 0.0; m_sup = 0.0; m_sup30 = 0.0; n_sup = 0; sigs = []
        for r in cyto:
            fg = ffloat(r[f"fg_{tag}"]); cp = ffloat(r[f"copies_{tag}"])
            if np.isnan(fg) or np.isnan(cp) or fg <= 0:
                continue
            tot_m += fg
            s = ffloat(r["esol_sol"]); y = ffloat(r["esol_yield_uM"])
            if not np.isnan(y) and y > 0 and s < 80.0:
                c_vivo = cp / (NA * (V * f_aq) * 1e-15) * 1e6
                c_sat = max(0.01, (min(s, 100.0)/100.0) * y)
                sig = c_vivo / c_sat
                sigs.append(sig)
                if sig > 1.0:
                    n_sup += 1; m_sup += fg
                    if s < 30.0:
                        m_sup30 += fg
        print(f"  {cname:7s} ({vlbl:14s}): c_vivo > c_sat^eSOL Count={n_sup}/{len(cyto)} ({n_sup/len(cyto)*100:.1f}%), "
              f"Mass={m_sup/tot_m*100:.1f}% (Sol<30%: {m_sup30/tot_m*100:.1f}%), median sigma={np.median(sigs):.2f}x")

# Monomeric cytosolic chaperone interactors (Calloni DnaK, Kerner GroEL)
g5_sub = [r for r in ecoli if r["groel_class"] != ""]
wm_g5 = np.array([0.0 if np.isnan(ffloat(r["fg_Glucose"])) else ffloat(r["fg_Glucose"]) for r in g5_sub])
wn_g5 = np.array([0.0 if np.isnan(ffloat(r["copies_Glucose"])) else ffloat(r["copies_Glucose"]) for r in g5_sub])
m_dnak = np.array([r["dnak_client"].upper() == "YES" for r in g5_sub])
m_gr3  = np.array([r["groel_class"] == "class3" for r in g5_sub])
m_gr23 = np.array([r["groel_class"] in ("class2", "class3") for r in g5_sub])
print(f"\nIn vivo chaperone-interactor mass shares (monomeric cytosolic set, N={len(g5_sub)}, Glucose):")
print(f"  DnaK interactors (Calloni) : Count={np.mean(m_dnak)*100:4.1f}% | Mol={np.sum(wn_g5[m_dnak])/np.sum(wn_g5)*100:4.1f}% | Mass={np.sum(wm_g5[m_dnak])/np.sum(wm_g5)*100:4.1f}%")
print(f"  GroEL Class 2-3 (Kerner)   : Count={np.mean(m_gr23)*100:4.1f}% | Mol={np.sum(wn_g5[m_gr23])/np.sum(wn_g5)*100:4.1f}% | Mass={np.sum(wm_g5[m_gr23])/np.sum(wm_g5)*100:4.1f}%")
print(f"  GroEL Class 3 obligate     : Count={np.mean(m_gr3)*100:4.1f}% | Mol={np.sum(wn_g5[m_gr3])/np.sum(wn_g5)*100:4.1f}% | Mass={np.sum(wm_g5[m_gr3])/np.sum(wm_g5)*100:4.1f}%")

assert 72.0 < cf_g_val * 100 < 73.5
assert 76.0 < cf_l_val * 100 < 77.5
assert np.sum(wm_g5[m_gr3]) / np.sum(wm_g5) * 100 < 1.0

# =============================================================================
# SECTION 2: HUMAN JURKAT DETERGENT-LYSATE PROXY BUDGET & SRIDHARAN FIG. 6 AUDIT
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 2: HUMAN JURKAT DETERGENT-LYSATE PROXY BUDGET (Sridharan 2019 x PAXdb 5.0)")
print("=" * 78)

hum = load_csv("human_proteome_solubility.csv")
atp_all = [r for r in hum if not np.isnan(ffloat(r["atp_sds"]))]
sds_all = np.array([ffloat(r["atp_sds"]) for r in atp_all])
assert len(atp_all) == 6526
n_atp_called = sum(1 for r in atp_all if r["atp_eff"] == "solubilized")
assert n_atp_called == 188
print(f"Sridharan NP40/SDS lysate ATP SPP (N={len(atp_all)}): SDS/NP40<1.5={np.sum(sds_all<1.5)} ({np.mean(sds_all<1.5)*100:.1f}%), "
      f"SDS/NP40>=1.5={np.sum(sds_all>=1.5)} ({np.mean(sds_all>=1.5)*100:.1f}%), ATP-solubilized={n_atp_called}")

jur = [r for r in atp_all if not np.isnan(ffloat(r["pax_jurkat"])) and not np.isnan(ffloat(r["aa_len"]))]
assert len(jur) == 2863
wn_j = np.array([ffloat(r["pax_jurkat"]) for r in jur])
wm_j = np.array([ffloat(r["pax_jurkat"]) * ffloat(r["aa_len"]) for r in jur])
sds_j = np.array([ffloat(r["atp_sds"]) for r in jur])
eff_j = np.array([r["atp_eff"] for r in jur])
atp10_j = np.array([max(1.0, ffloat(r["atp10"])) if not np.isnan(ffloat(r["atp10"])) else 1.0 for r in jur])

f0_j = np.minimum(1.0, 1.0 / np.maximum(sds_j, 1e-6))
fatp_j = np.minimum(1.0, atp10_j / np.maximum(sds_j, 1e-6))

c_sol_j = (sds_j < 1.5) & (eff_j != "solubilized") & (eff_j != "desolubilized")
c_atp_j = (eff_j == "solubilized")
c_ins_j = (sds_j >= 1.5) & (eff_j != "solubilized") & (eff_j != "desolubilized")
c_des_j = (eff_j == "desolubilized")
assert np.all((c_sol_j.astype(int) + c_atp_j.astype(int) + c_ins_j.astype(int) + c_des_j.astype(int)) == 1)

ci_sol_j = boot_ci(c_sol_j.astype(float), wm_j)
ci_atp_j = boot_ci(c_atp_j.astype(float), wm_j)
print(f"\nJurkat abundance-weighted NP40-lysate proxy partition (N={len(jur)}, matched PAXdb ppm={np.sum(wn_j)/1e4:.1f}% of 10^6 ppm):")
for lbl, msk in [
    ("NP40-soluble w/o ATP & unaffected", c_sol_j),
    ("ATP-solubilized in lysate (1% FDR)", c_atp_j),
    ("NP40-insoluble & ATP-resistant", c_ins_j),
    ("ATP-desolubilized (polymer-forming)", c_des_j),
]:
    print(f"  {lbl:38s}: Count={np.mean(msk)*100:5.2f}% | Mol={np.sum(wn_j[msk])/np.sum(wn_j)*100:5.2f}% | Mass={np.sum(wm_j[msk])/np.sum(wm_j)*100:5.2f}%")
print(f"  95% CIs (Mass): NP40-sol unaffected = [{ci_sol_j[0]*100:.1f}%, {ci_sol_j[1]*100:.1f}%]; "
      f"ATP-solubilized = [{ci_atp_j[0]*100:.2f}%, {ci_atp_j[1]*100:.2f}%]")
print(f"  SDS/NP40 sensitivity (Mass): <1.25={np.sum(wm_j[sds_j<1.25])/np.sum(wm_j)*100:.1f}%, "
      f"<1.50={np.sum(wm_j[sds_j<1.50])/np.sum(wm_j)*100:.1f}%, "
      f"<2.00={np.sum(wm_j[sds_j<2.00])/np.sum(wm_j)*100:.1f}%")
print(f"  Continuous lysate-soluble mass proxy: w/o ATP={np.sum(wm_j*f0_j)/np.sum(wm_j)*100:.2f}% -> "
      f"10 mM ATP={np.sum(wm_j*fatp_j)/np.sum(wm_j)*100:.2f}% (gain +{(np.sum(wm_j*fatp_j)-np.sum(wm_j*f0_j))/np.sum(wm_j)*100:.2f}%)")

# Non-hydrolyzable AMP-PNP vs Mg-ATP mass split
jur_amp = [r for r in jur if r["amp_eff"] != ""]
wm_a = np.array([ffloat(r["pax_jurkat"]) * ffloat(r["aa_len"]) for r in jur_amp])
wn_a = np.array([ffloat(r["pax_jurkat"]) for r in jur_amp])
sds_a = np.array([ffloat(r["atp_sds"]) for r in jur_amp])
atp_mx = np.array([max(1.0, np.nanmax([ffloat(r["atp8"]), ffloat(r["atp10"]), 1.0])) for r in jur_amp])
amp_mx = np.array([max(1.0, np.nanmax([ffloat(r["amp8"]), ffloat(r["amp10"]), 1.0])) for r in jur_amp])
is_atp = np.array([r["atp_eff"] == "solubilized" for r in jur_amp])
f0_a = np.minimum(1.0, 1.0 / np.maximum(sds_a, 1e-6))
g_atp_called = float(np.sum(wm_a * np.where(is_atp, np.minimum(1.0, atp_mx/sds_a) - f0_a, 0.0)) / np.sum(wm_a) * 100.0)
g_amp_called = float(np.sum(wm_a * np.where(is_atp, np.minimum(1.0, amp_mx/sds_a) - f0_a, 0.0)) / np.sum(wm_a) * 100.0)
g_atp_all = float(np.sum(wm_a * (np.minimum(1.0, atp_mx/sds_a) - f0_a)) / np.sum(wm_a) * 100.0)
g_amp_all = float(np.sum(wm_a * (np.minimum(1.0, amp_mx/sds_a) - f0_a)) / np.sum(wm_a) * 100.0)
nonhyd_mass_frac = float(np.sum(wm_a[is_atp & (amp_mx >= 1.25)]) / np.sum(wm_a[is_atp]) * 100.0)
m_nonhyd = is_atp & (amp_mx >= 1.25)
print(f"  AMP-PNP non-hydrolytic decomposition in lysate (N={len(jur_amp)} overlap, {np.sum(is_atp)} ATP-called):")
print(f"    AMP-PNP>=1.25x share of ATP-solubilized mass: {nonhyd_mass_frac:.1f}% "
      f"(Count={np.mean(m_nonhyd)*100:.2f}%, Mol={np.sum(wn_a[m_nonhyd])/np.sum(wn_a)*100:.2f}%, "
      f"Mass={np.sum(wm_a[m_nonhyd])/np.sum(wm_a)*100:.2f}% of total Jurkat)")
print(f"    Continuous soluble-mass gain (called): ATP=+{g_atp_called:.2f}%, AMP-PNP=+{g_amp_called:.2f}% "
      f"({g_amp_called/g_atp_called*100:.1f}% non-hydrolytic)")
print(f"    Continuous soluble-mass gain (all)   : ATP=+{g_atp_all:.2f}%, AMP-PNP=+{g_amp_all:.2f}% "
      f"({g_amp_all/g_atp_all*100:.1f}% non-hydrolytic)")

# Intact-cell 1h 90% ATP depletion (D2)
dep_j = [r for r in hum if not np.isnan(ffloat(r["dep_d2_np40"])) and not np.isnan(ffloat(r["dep_ctrl_np40"]))
         and not np.isnan(ffloat(r["pax_jurkat"])) and not np.isnan(ffloat(r["aa_len"]))]
wm_d = np.array([ffloat(r["pax_jurkat"]) * ffloat(r["aa_len"]) for r in dep_j])
rn_d = np.array([(ffloat(r["dep_d2_np40"])/ffloat(r["dep_d2_sds"])) / (ffloat(r["dep_ctrl_np40"])/ffloat(r["dep_ctrl_sds"])) for r in dep_j])
print(f"  Intact Jurkat 1h 90% ATP depletion (D2, N={len(dep_j)}): "
      f"drop>20% Count={np.mean(rn_d<0.8)*100:.2f}% Mass={np.sum(wm_d[rn_d<0.8])/np.sum(wm_d)*100:.2f}% | "
      f"drop>33% Count={np.mean(rn_d<(2/3))*100:.2f}% Mass={np.sum(wm_d[rn_d<(2/3)])/np.sum(wm_d)*100:.2f}%")

# Human Integrated cross-check (PAXdb 9606 whole organism)
hint = [r for r in atp_all if not np.isnan(ffloat(r["pax_human"])) and not np.isnan(ffloat(r["aa_len"]))]
wm_hi = np.array([ffloat(r["pax_human"]) * ffloat(r["aa_len"]) for r in hint])
sds_hi = np.array([ffloat(r["atp_sds"]) for r in hint])
eff_hi = np.array([r["atp_eff"] == "solubilized" for r in hint])
print(f"  Human Integrated cross-check (N={len(hint)}): SDS/NP40<1.5 Mass={np.sum(wm_hi[sds_hi<1.5])/np.sum(wm_hi)*100:.2f}%, "
      f"ATP-solubilized Mass={np.sum(wm_hi[eff_hi])/np.sum(wm_hi)*100:.2f}%")

# Sridharan Fig. 6 AUDIT (clarifying thermal-stabilization EC50 != chaperone ATPase K_M)
fig6 = load_csv("human_sridharan_fig6_pec50.csv")
print("\nSridharan 2019 Fig. 6 2D-TPP / SPP EC50 Audit (thermal stabilization vs. condensate solubilization):")
ec50_meds = {}
for grp in ["stabilized ATP binder", "stabilized complex interaction", "solubilized condensate"]:
    vals = np.array([ffloat(r["pEC50"]) for r in fig6 if r["group"] == grp])
    med = float(np.median(vals))
    q25, q75 = np.percentile(vals, [25, 75])
    ec_mM = 10.0**(-med) * 1e3
    ec50_meds[grp] = (ec_mM, 10.0**(-q75)*1e3, 10.0**(-q25)*1e3, len(vals))
    print(f"  {grp:32s} (N={len(vals):3d}): median pEC50={med:.2f} (EC50={ec_mM:6.3f} mM, IQR=[{10**(-q75)*1e3:.3f}, {10**(-q25)*1e3:.3f}] mM)")
scale_sep = ec50_meds["solubilized condensate"][0] / ec50_meds["stabilized ATP binder"][0]
print(f"  --> 2D-TPP thermal-stabilization vs. SPP condensate-solubilization EC50 ratio = {scale_sep:.1f}-fold")
chap_prefixes = ("HSP", "HSC", "CCT", "TCP", "DNAJ", "BAG", "STIP", "CLPX", "TRAP", "HYOU", "GRP", "CDC37", "AHSA", "PTGES3", "CHORD")
fig6_chaps = [r for r in fig6 if r["group"] == "stabilized ATP binder" and r["gene_name"].startswith(chap_prefixes)]
chap_ecs = sorted((10.0**(-ffloat(r["pEC50"]))*1e3, r["gene_name"]) for r in fig6_chaps)
print(f"  --> Audit of chaperone-family entries inside 'stabilized ATP binder' (only {len(fig6_chaps)}/{ec50_meds['stabilized ATP binder'][3]} genes):")
print(f"      TPP thermal-stabilization EC50 span = {chap_ecs[0][0]:.4f} mM ({chap_ecs[0][1]}) to {chap_ecs[-1][0]:.3f} mM ({chap_ecs[-1][1]})")
hsp90a_ec = next(e for e, g in chap_ecs if g == "HSP90AA1")
hsp90b_ec = next(e for e, g in chap_ecs if g == "HSP90AB1")
hspa1a_ec = next(e for e, g in chap_ecs if g == "HSPA1A")
hspa8_ec = next(e for e, g in chap_ecs if g == "HSPA8")
print(f"      Key isoforms in 2D-TPP: HSP90AA1={hsp90a_ec:.4f} mM vs HSP90AB1={hsp90b_ec:.3f} mM ({hsp90b_ec/hsp90a_ec:.0f}x apart!); HSPA8={hspa8_ec:.4f} mM, HSPA1A={hspa1a_ec:.4f} mM")
print("      Conclusion: 0.291 mM is a heterogeneous TPP melting-shift EC50, NOT a chaperone ATPase K_M (withdrawn from Theorem 4).")
assert 55.0 < scale_sep < 59.0
assert len(fig6_chaps) == 18 and hsp90b_ec / hsp90a_ec > 800.0

# =============================================================================
# SECTION 3: HUMAN 4-PERTURBATION ORTHOGONALITY & SUBPROTEOME SIGNATURES
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 3: HUMAN 4-PERTURBATION ORTHOGONALITY MATRIX (ATP / DEPL / 42C / MG132)")
print("=" * 78)

u_atp = {r["gene"] for r in hum if not np.isnan(ffloat(r["atp_sds"]))}
s_atp = {r["gene"] for r in hum if r["atp_eff"] == "solubilized"}

u_dep = set(); s_dep = set()
for r in hum:
    c_n, c_s, d_n, d_s = ffloat(r["dep_ctrl_np40"]), ffloat(r["dep_ctrl_sds"]), ffloat(r["dep_d2_np40"]), ffloat(r["dep_d2_sds"])
    if not any(np.isnan([c_n, c_s, d_n, d_s])) and c_n > 0 and c_s > 0 and d_s > 0:
        u_dep.add(r["gene"])
        if (d_n/d_s)/(c_n/c_s) < 0.80:
            s_dep.add(r["gene"])

u_hs = set(); s_hs = set()
for r in hum:
    ls, li, pv = ffloat(r["hs_l2sol"]), ffloat(r["hs_l2ins"]), ffloat(r["hs_p_ins"])
    if not np.isnan(ls) and not np.isnan(li):
        u_hs.add(r["gene"])
        if (li - ls) > 1.0 and pv < 0.05:
            s_hs.add(r["gene"])

u_mg = set(); s_mg = set()
for r in hum:
    for cell in ("hek", "hela", "u2os"):
        fc, pv = ffloat(r[f"mg_{cell}_fc"]), ffloat(r[f"mg_{cell}_p"])
        if not np.isnan(fc) and not np.isnan(pv):
            u_mg.add(r["gene"])
            if fc > 2.0 and pv < 0.05:
                s_mg.add(r["gene"])

hs_hek = [r for r in hum if r["gene"] in u_hs and not np.isnan(ffloat(r["pax_hek"])) and not np.isnan(ffloat(r["aa_len"]))]
wm_hs = np.array([ffloat(r["pax_hek"]) * ffloat(r["aa_len"]) for r in hs_hek])
dl2_hs = np.array([ffloat(r["hs_l2ins"]) - ffloat(r["hs_l2sol"]) for r in hs_hek])
pv_hs = np.array([ffloat(r["hs_p_ins"]) for r in hs_hek])
hs_up2 = (dl2_hs > 1.0) & (pv_hs < 0.05)
hs_up15 = (dl2_hs > np.log2(1.5)) & (pv_hs < 0.05)
print(f"HEK293T 42C 6h Heat Shock (JBC 2025, matched N={len(hs_hek)}): "
      f">2x Insol/Sol Count={np.mean(hs_up2)*100:.2f}% Mass={np.sum(wm_hs[hs_up2])/np.sum(wm_hs)*100:.2f}% | "
      f">1.5x Count={np.mean(hs_up15)*100:.2f}% Mass={np.sum(wm_hs[hs_up15])/np.sum(wm_hs)*100:.2f}%")

for cell, pax_col in [("hek", "pax_hek"), ("hela", "pax_hela"), ("u2os", "pax_u2os")]:
    sub = [r for r in hum if not np.isnan(ffloat(r[f"mg_{cell}_fc"])) and not np.isnan(ffloat(r[f"mg_{cell}_p"]))
           and not np.isnan(ffloat(r[pax_col])) and not np.isnan(ffloat(r["aa_len"]))]
    wm = np.array([ffloat(r[pax_col]) * ffloat(r["aa_len"]) for r in sub])
    u2 = np.array([(ffloat(r[f"mg_{cell}_fc"]) > 2.0) and (ffloat(r[f"mg_{cell}_p"]) < 0.05) for r in sub])
    u15 = np.array([(ffloat(r[f"mg_{cell}_fc"]) > 1.5) and (ffloat(r[f"mg_{cell}_p"]) < 0.05) for r in sub])
    print(f"MG132 1h ({cell.upper():4s}, N={len(sub):4d}): >2x Count={np.mean(u2)*100:.2f}% Mass={np.sum(wm[u2])/np.sum(wm)*100:.2f}% | "
          f">1.5x Count={np.mean(u15)*100:.2f}% Mass={np.sum(wm[u15])/np.sum(wm)*100:.2f}%")

print("\nPairwise Fisher Exact Orthogonality Matrix:")
axes = [
    ("ATP_hydrotrope", u_atp, s_atp),
    ("ATP_depletion_90%", u_dep, s_dep),
    ("HeatShock_42C", u_hs, s_hs),
    ("MG132_UPS_block", u_mg, s_mg),
]
ors = {}
for i in range(len(axes)):
    for j in range(i + 1, len(axes)):
        n1, u1, s1 = axes[i]; n2, u2, s2 = axes[j]
        U = u1 & u2
        a = len((s1 & s2) & U); b = len((s1 - s2) & U)
        c = len((s2 - s1) & U); d = len(U - s1 - s2)
        odds, pval = stats.fisher_exact([[a, b], [c, d]])
        ors[(n1, n2)] = (odds, pval)
        print(f"  {n1:18s} vs {n2:18s}: U={len(U):4d}, ov={a:3d} (exp={(a+b)*(a+c)/len(U):5.1f}), OR={odds:5.2f}, p={pval:.2e}")

assert ors[("ATP_hydrotrope", "HeatShock_42C")][0] < 0.5 and ors[("ATP_hydrotrope", "HeatShock_42C")][1] < 0.01
assert ors[("ATP_hydrotrope", "ATP_depletion_90%")][0] > 2.0 and ors[("ATP_hydrotrope", "ATP_depletion_90%")][1] < 1e-4
assert ors[("ATP_depletion_90%", "HeatShock_42C")][0] > 1.5 and ors[("ATP_depletion_90%", "HeatShock_42C")][1] < 1e-4
assert ors[("HeatShock_42C", "MG132_UPS_block")][0] > 1.4 and ors[("HeatShock_42C", "MG132_UPS_block")][1] < 5e-3

hmap = {r["gene"]: r for r in hum}
print("\nPhysicochemical signatures of each precipitating subset:")
for name, univ, hits in axes:
    pis = [ffloat(hmap[g]["avg_pI"]) for g in hits if not np.isnan(ffloat(hmap[g]["avg_pI"]))]
    bg_pis = [ffloat(hmap[g]["avg_pI"]) for g in (univ - hits) if not np.isnan(ffloat(hmap[g]["avg_pI"]))]
    diss = [ffloat(hmap[g]["dis_rank"]) for g in hits if not np.isnan(ffloat(hmap[g]["dis_rank"]))]
    bg_diss = [ffloat(hmap[g]["dis_rank"]) for g in (univ - hits) if not np.isnan(ffloat(hmap[g]["dis_rank"]))]
    lens = [ffloat(hmap[g]["aa_len"]) for g in hits if not np.isnan(ffloat(hmap[g]["aa_len"]))]
    bg_lens = [ffloat(hmap[g]["aa_len"]) for g in (univ - hits) if not np.isnan(ffloat(hmap[g]["aa_len"]))]
    p_pi = stats.mannwhitneyu(pis, bg_pis).pvalue
    p_dis = stats.mannwhitneyu(diss, bg_diss).pvalue
    p_len = stats.mannwhitneyu(lens, bg_lens).pvalue
    print(f"  {name:18s} (n={len(hits):4d}): med_pI={np.median(pis):4.2f} (bg {np.median(bg_pis):.2f}, p={p_pi:.1e}) | "
          f"med_dis={np.median(diss):.3f} (bg {np.median(bg_diss):.3f}, p={p_dis:.1e}) | "
          f"med_len={np.median(lens):4.0f}aa (bg {np.median(bg_lens):.0f}, p={p_len:.1e})")

# =============================================================================
# SECTION 4: C. ELEGANS VECCHI ET AL. (2020) MASS & AGING SURGE ANALYSIS
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 4: C. ELEGANS OPERATIONAL METASTABILITY & AGING DATA (Vecchi et al. 2020)")
print("=" * 78)

sd01 = load_csv("celegans_vecchi2020_sd01.csv")
S_vec, T_vec, T_under = [], [], []
for r in sd01:
    sl = ffloat(r["solubility_weight_log10"])
    tl = ffloat(r["abundance_weight_log10"])
    if not np.isnan(sl) and not np.isnan(tl):
        S_vec.append(10.0**sl); T_vec.append(10.0**tl)
    elif not np.isnan(tl):
        T_under.append(10.0**tl)
S_vec = np.array(S_vec); T_vec = np.array(T_vec); T_under = np.array(T_under)
assert len(S_vec) == 1163 and len(T_under) == 1096
P_vec = np.maximum(0.0, T_vec - S_vec)
sig_vec = T_vec / S_vec
print(f"Vecchi sd01 (post-lysis operational proxy): N(at/above limit)={len(S_vec)}/{len(S_vec)+len(T_under)} ({len(S_vec)/(len(S_vec)+len(T_under))*100:.1f}%) "
      f"(sum T={np.sum(T_vec):.2f}%, sum S={np.sum(S_vec):.2f}%, "
      f"sum Pellet={np.sum(P_vec):.2f}%, soluble share={np.sum(S_vec)/np.sum(T_vec)*100:.2f}%)")
print(f"             N(undersaturated)={len(T_under)} (sum T={np.sum(T_under):.2f}%)")
print(f"             Supersaturation sigma=T/S: median={np.median(sig_vec):.3f}, mean={np.mean(sig_vec):.3f}, "
      f"mass ratio sum(T)/sum(S)={np.sum(T_vec)/np.sum(S_vec):.3f}")

order_v = np.argsort(T_vec)
dec_bins = np.array_split(order_v, 10)
dec_sig = [float(np.median(sig_vec[b])) for b in dec_bins]
rho_ab_sig, p_ab_sig = stats.spearmanr(T_vec, sig_vec)
print(f"             Abundance vs sigma anticorrelation: Decile 1 med_sigma={dec_sig[0]:.3f} -> Decile 10 med_sigma={dec_sig[-1]:.3f} "
      f"(Spearman rho={rho_ab_sig:.3f}, p={p_ab_sig:.2e})")
assert dec_sig[0] > dec_sig[-1] and p_ab_sig < 1e-10

def vecchi_fig2_load(fn):
    rows = load_csv(fn)
    days = ["d01", "d06", "d12", "d17"]
    sums = {}
    for di in days:
        for dj in days:
            if di != dj:
                col = f"{dj}/{di}"
                sums[col] = float(np.nansum([ffloat(r[col]) for r in rows]))
    out = {}
    for dj in days:
        out[dj] = float(np.mean([(1.0 if dj == di else sums[f"{dj}/{di}"]) / (1.0 if di == "d01" else sums[f"d01/{di}"]) for di in days]))
    return out, rows

v_tot, _ = vecchi_fig2_load("celegans_vecchi2020_sd02_total.csv")
v_agg, r_agg = vecchi_fig2_load("celegans_vecchi2020_sd02_aggregate.csv")
v_pel, _ = vecchi_fig2_load("celegans_vecchi2020_sd02_total_in_pellet.csv")
emp_d12_d06 = v_agg["d12"] / v_agg["d06"]
emp_d17_d12 = v_agg["d17"] / v_agg["d12"]
print(f"Vecchi Fig 2 Total (3078)          : d01={v_tot['d01']:.4f}, d06={v_tot['d06']:.4f}, d12={v_tot['d12']:.4f}, d17={v_tot['d17']:.4f}")
print(f"Vecchi Fig 2 Aggregate (965)       : d01={v_agg['d01']:.4f}, d06={v_agg['d06']:.4f}, d12={v_agg['d12']:.4f}, d17={v_agg['d17']:.4f}")
print(f"  --> Empirical aging fold-changes : d12/d06 = {emp_d12_d06:.2f}x ({v_agg['d12']:.4f}/{v_agg['d06']:.4f}), d17/d12 = {emp_d17_d12:.2f}x")
print(f"Vecchi Fig 2 Total in pellet (965) : d01={v_pel['d01']:.4f}, d06={v_pel['d06']:.4f}, d12={v_pel['d12']:.4f}, d17={v_pel['d17']:.4f}")
assert abs(v_tot["d12"] - 1.0) < 0.01 and 1.65 < v_agg["d12"] < 1.70
assert 1.55 < emp_d12_d06 < 1.65

top32_ids = {"Q20363","P53013","Q19286","Q18688","Q19289","Q45EJ8","Q21067","P29691","Q9TY23","O02056",
             "Q5H9M9","P27604","P09446","O45815","Q9XW17","Q93572","Q20206","Q27389","P04255","G5EFP2",
             "P90900","O17921","Q9BKU5","P10984","Q93573","Q27535","B3WFT8","P49405","O17687","P91917",
             "P54412","Q20751"}
diffs = np.array([ffloat(r["d12/d01"]) - ffloat(r["d06/d01"]) for r in r_agg])
in32 = np.array([any(p in top32_ids for p in r["protein_id"].split(";")) for r in r_agg])
top32_share = float(np.sum(diffs[in32]) / np.sum(diffs) * 100.0)
pos_d = np.sort(diffs[diffs > 0])[::-1]
top50_share = float(np.sum(pos_d[:50]) / np.sum(diffs) * 100.0)
top100_share = float(np.sum(pos_d[:100]) / np.sum(diffs) * 100.0)
print(f"Day 6->12 aggregate surge concentration: Vecchi Table S1 32 proteins (3.3% count) = {top32_share:.1f}%, "
      f"Top 50 = {top50_share:.1f}%, Top 100 = {top100_share:.1f}%")
assert 45.0 < top32_share < 48.0

# =============================================================================
# SECTION 5: EXACT VERIFICATION OF THEOREMS 1, 2 & 3 (ODE CHECKS, BISTABILITY, 3 REGIMES)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 5: EXACT ANALYTICAL THEOREMS 1, 2 & 3 (ODE CHECKS, BISTABILITY, 3 REGIMES)")
print("=" * 78)

def santra_params(T_C):
    T = T_C + 273.15; T20 = 293.15
    dG = 24.5 * (1.0 - ((T_C - 18.0) / 27.0)**2)
    ku = (0.4 / DAY) * np.exp(-(125.0 / R_KJ) * (1.0 / T - 1.0 / T20))
    kf = ku * np.exp(dG / (R_KJ * T))
    kum = 30.0 * kf; kmu = 30.0 * ku
    arr = np.exp(-(71.0 / R_KJ) * (1.0 / T - 1.0 / T20))
    kce = 0.1 * arr; kdeg0 = (3.85 / DAY) * arr
    d20 = np.exp(71.0/(R_KJ*T20)) + np.exp(141.0 - 284.0/(R_KJ*T20))
    dT  = np.exp(71.0/(R_KJ*T))   + np.exp(141.0 - 284.0/(R_KJ*T))
    kgr0 = (1.15 / DAY) * (d20 / dT)
    return dict(dG=dG, ku=ku, kf=kf, kum=kum, kmu=kmu, kce=kce, kdeg0=kdeg0, kgr0=kgr0,
                kcb=0.25, ka=4e-5, kg=2e-2, kdam0=0.012, C_tot=45.0,
                lam_gr=(0.4/DAY)*arr, lam_deg=(0.14/DAY)*arr)

def theorem1_ss(p, C, kgr, kdeg, P_tot=1500.0, kce_override=None):
    ku, kf, kum, kmu, kcb = p["ku"], p["kf"], p["kum"], p["kmu"], p["kcb"]
    kce = p["kce"] if kce_override is None else kce_override
    D = kce + kum + kf; eta = kce / (kgr + kce); x = kcb * C; g0 = kgr + kmu + kdeg
    M_N = (kum / kf) * (kgr + ku) / (g0 + x)
    U_N = ((kgr + ku) / kf - (eta * x / D) * M_N) / (1.0 + eta * x / D)
    CU_N = (x / (kgr + kce)) * (U_N + M_N)
    N = P_tot / (1.0 + U_N + M_N + CU_N)
    B = (ku / (kgr + ku)) * (1.0 + (kgr + kdeg + x) / kmu)
    return N, U_N*N, M_N*N, CU_N*N, B

def occ_phi(p, C, kce, f_ox, P_h=1500.0, C_tot=45.0):
    """Exact fractional chaperone occupancy Phi(k_ce; C) = (CU + CU_ox) / C_tot from Eqs. (15), (17), (28a-b)."""
    kgr, kdeg = p["kgr0"], p["kdeg0"]
    ku, kf, kum, kmu, kcb = p["ku"], p["kf"], p["kum"], p["kmu"], p["kcb"]
    P_ox = f_ox * C_tot
    x = kcb * C; g0 = kgr + kmu + kdeg; S = kum + kf
    kappa = ((kgr + ku) / kf) * (1.0 + kum / (g0 + x))
    c_inv = (kgr + kce + (kce * x) / (kce + S)) / (kappa * x)
    CU = P_h / (1.0 + (kgr + kce) / x + c_inv)
    CU_ox = (x / (kgr + kce + x)) * P_ox
    return (CU + CU_ox) / C_tot, CU, CU_ox

def verify_unmodified_santra_ode(p, kce_eff, f_ox, P_h=1500.0, C_tot=45.0, t_days=35.0):
    """Verify exact conservation-law steady state directly against the unmodified 7-state Santra
    pre-aggregation ODE (Eqs. [S9]-[S18], A = A_ox = 0, k_{f,ox} = 0):
      (1) algebraic steady-state residual max|dy/dt| at exact conservation-law state y*, AND
      (2) direct Radau time-integration starting from pure native protein [P_all, 0, ..., 0].
    """
    C_alg = brentq(lambda c: c / C_tot + occ_phi(p, c, kce_eff, f_ox, P_h, C_tot)[0] - 1.0,
                   1e-14, C_tot, xtol=1e-15, rtol=1e-15)
    P_ox = f_ox * C_tot
    P_all = P_h + P_ox
    kgr, kdeg = p["kgr0"], p["kdeg0"]
    ku, kf, kum, kmu, kcb = p["ku"], p["kf"], p["kum"], p["kmu"], p["kcb"]
    D = kce_eff + kum + kf; Dox = kce_eff + kum
    eta = kce_eff / (kgr + kce_eff); x = kcb * C_alg; g0 = kgr + kmu + kdeg
    M_N = (kum / kf) * (kgr + ku) / (g0 + x)
    U_N = ((kgr + ku) / kf - (eta * x / D) * M_N) / (1.0 + eta * x / D)
    CU_N = (x / (kgr + kce_eff)) * (U_N + M_N)
    N_s = P_h / (1.0 + U_N + M_N + CU_N)
    U_s, M_s, CU_s = U_N * N_s, M_N * N_s, CU_N * N_s
    CUox_s = (x / (kgr + kce_eff + x)) * P_ox
    Mox_s = ((kce_eff * kum / Dox) * CUox_s + kum * (P_ox - CUox_s)) / (kgr + kmu + kdeg + x + kum)
    Uox_s = P_ox - CUox_s - Mox_s
    kdam_s = (kgr * P_ox + kdeg * (Uox_s + Mox_s)) / U_s if P_ox > 0.0 else 0.0

    def rhs(t, y):
        N, U, M, CU, Uox, Mox, CUox = y
        C = C_tot - CU - CUox
        return np.array([
            kf * U + kce_eff * (kf / D) * CU - (kgr + ku) * N,
            kgr * P_all + kce_eff * (kce_eff / D) * CU + kmu * M + ku * N + kdeg * (M + Mox + Uox)
            - kdam_s * U - (kf + kum + kgr + kcb * C) * U,
            kce_eff * (kum / D) * CU + kum * U - (kgr + kmu + kdeg + kcb * C) * M,
            kcb * C * (U + M) - (kgr + kce_eff) * CU,
            kdam_s * U + kce_eff * (kce_eff / Dox) * CUox + kmu * Mox - (kum + kgr + kdeg + kcb * C) * Uox,
            kce_eff * (kum / Dox) * CUox + kum * Uox - (kmu + kgr + kdeg + kcb * C) * Mox,
            kcb * C * (Uox + Mox) - (kgr + kce_eff) * CUox,
        ])

    y_exact = np.array([N_s, U_s, M_s, CU_s, Uox_s, Mox_s, CUox_s])
    alg_res = float(np.max(np.abs(rhs(0.0, y_exact))))
    y0 = [P_all, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    sol = solve_ivp(rhs, [0.0, t_days * DAY], y0, method="Radau", rtol=1e-9, atol=1e-11)
    assert sol.success
    ye = sol.y[:, -1]
    C_ode = float(C_tot - ye[3] - ye[6])
    Pox_ode = float(ye[4] + ye[5] + ye[6])
    ode_res = float(np.max(np.abs(rhs(0.0, ye))))
    return dict(
        C_alg=float(C_alg), C_ode=C_ode, rel_err_C=abs(C_ode - C_alg) / C_alg,
        N=float(ye[0]), U=float(ye[1]), M=float(ye[2]), CU=float(ye[3]),
        CUox=float(ye[6]), f_ox_ode=Pox_ode / C_tot,
        alg_res=alg_res, ode_res=ode_res, kdam_s=float(kdam_s),
    )

print("Theorem 1 exact pre-aggregation ODE verification:")
max_err_all = 0.0
for T_C in [20.0, 25.0, 28.0, 30.0]:
    p = santra_params(T_C); kgr, kdeg = p["kgr0"], p["kdeg0"]
    C_th = brentq(lambda C: C + theorem1_ss(p, C, kgr, kdeg)[3] - p["C_tot"], 1e-12, p["C_tot"])
    N_th, U_th, M_th, CU_th, B_th = theorem1_ss(p, C_th, kgr, kdeg)
    def rhs(t, y):
        N, U, M, CU = y; C = p["C_tot"] - CU; D = p["kce"] + p["kum"] + p["kf"]
        return [
            p["kf"]*U + p["kce"]*p["kf"]/D*CU - (kgr + p["ku"])*N,
            kgr*1500.0 + p["kce"]**2/D*CU + p["kmu"]*M + p["ku"]*N + kdeg*M - (p["kf"]+p["kum"]+kgr+p["kcb"]*C)*U,
            p["kce"]*p["kum"]/D*CU + p["kum"]*U - (kgr+p["kmu"]+kdeg+p["kcb"]*C)*M,
            p["kcb"]*C*(U+M) - (kgr+p["kce"])*CU,
        ]
    sol = solve_ivp(rhs, [0, 50*DAY], [1490.0, 1.0, 1.0, 8.0], method="Radau", rtol=1e-11, atol=1e-13)
    N_o, U_o, M_o, CU_o = sol.y[:, -1]
    err = max(abs(N_th-N_o)/N_o, abs(M_th-M_o)/M_o, abs(CU_th-CU_o)/CU_o)
    max_err_all = max(max_err_all, err)
    print(f"  T={T_C:4.1f}C: CU_th={CU_th:5.2f}uM (ODE={CU_o:5.2f}), C_free={C_th:5.2f}uM, M*={M_th:.4f}uM, B={B_th:8.1f}x, rel_err={err:.2e}")
assert max_err_all < 1e-12

# Theorem 2 Langmuir damaged-client titration & EXACT finite-C thermal depletion vs C->inf demand ceiling
p20_ox = santra_params(20.0)
C20_free = brentq(lambda C: C + theorem1_ss(p20_ox, C, p20_ox["kgr0"], p20_ox["kdeg0"])[3] - p20_ox["C_tot"], 1e-12, p20_ox["C_tot"])
CU20_th = theorem1_ss(p20_ox, C20_free, p20_ox["kgr0"], p20_ox["kdeg0"])[3]
K_ox20 = (p20_ox["kgr0"] + p20_ox["kce"]) / p20_ox["kcb"]
occ_ox20 = C20_free / (K_ox20 + C20_free)
occ_h20 = CU20_th / 1500.0
print(f"\nTheorem 2 Langmuir damaged-client titration (20C): K_ox={K_ox20:.2f}uM, occ_ox={occ_ox20*100:.1f}% vs healthy={occ_h20*100:.2f}% ({occ_ox20/occ_h20:.0f}-fold amplification)")

def rho_healthy_ceil(T_C):
    p = santra_params(T_C)
    return ((p["kgr0"] + p["ku"]) / p["kce"]) * (1.0 + (p["kum"] + p["kce"]) / p["kf"]) * 1500.0 / p["C_tot"]

T_c0_ceil = brentq(lambda T: rho_healthy_ceil(T) - 1.0, 20.0, 44.5)
res_Tc0_ceil = verify_unmodified_santra_ode(santra_params(T_c0_ceil), santra_params(T_c0_ceil)["kce"], 0.0, 1500.0, 45.0, t_days=15.0)
print(f"  Undamaged thermal demand-ceiling indicator (rho_healthy^ceil=1): T_c0^ceil = {T_c0_ceil:.2f} C")
print(f"    --> Non-exhaustion at rho_ceil=1: exact ODE still leaves C_free = {res_Tc0_ceil['C_ode']:.2f} uM ({res_Tc0_ceil['C_ode']/45*100:.2f}% of 45 uM free!), N={res_Tc0_ceil['N']:.2f} uM, M*={res_Tc0_ceil['M']:.3f} uM")
assert 38.95 < T_c0_ceil < 39.06 and 9.55 < res_Tc0_ceil["C_ode"] < 9.68 and res_Tc0_ceil["rel_err_C"] < 1e-11

print("  Exact conservation-law thermal depletion temperatures T_c(eps) at saturating ATP (f_ox=0), ODE-verified:")
T_c_exact = {}
for eps in [0.10, 0.05, 0.01]:
    T_e = brentq(lambda T: occ_phi(santra_params(T), eps * 45.0, santra_params(T)["kce"], 0.0, 1500.0, 45.0)[0] - (1.0 - eps), 20.0, 44.8)
    pT = santra_params(T_e)
    ode_T = verify_unmodified_santra_ode(pT, pT["kce"], 0.0, 1500.0, 45.0, t_days=10.0)
    rho_T = rho_healthy_ceil(T_e)
    err_e = abs(ode_T["C_ode"] / 45.0 - eps) / eps
    T_c_exact[eps] = (T_e, rho_T, ode_T["M"])
    print(f"    eps={eps*100:4.1f}% (C_free={eps*45:4.2f} uM): T_c={T_e:.2f} C | rho_ceil={rho_T:5.3f} | "
          f"ODE C_free={ode_T['C_ode']:.4f} uM (rel_err={err_e:.2e}, max|dy/dt|={ode_T['ode_res']:.1e}), M*={ode_T['M']:.3f} uM")
    assert err_e < 1e-10 and ode_T["alg_res"] < 1e-11 and ode_T["ode_res"] < 1e-11
assert 39.70 < T_c_exact[0.10][0] < 39.80 and 40.44 < T_c_exact[0.05][0] < 40.54 and 43.07 < T_c_exact[0.01][0] < 43.17

# Theorem 2 Saddle-node bistability (exact c_A mass-balance + c_A->0 approximation + 5-state ODE check)
def eval_bistab_F(Cs, nu, alpha_atp=1.0, c_sat=0.05, K_A=5.0, include_cA=True):
    p = santra_params(20.0)
    kgr = p["kgr0"] * 0.1; kcl = kgr; kdeg = p["kdeg0"] * np.exp(-0.14 * 6.0)
    ku, kf, kum, kmu, kcb = p["ku"], p["kf"], p["kum"], p["kmu"], p["kcb"]
    kce = p["kce"] * alpha_atp; D = kce + kum + kf; eta = kce / (kgr + kce)
    M_pin = c_sat + kcl / p["kg"]
    Fs, As = np.empty_like(Cs), np.empty_like(Cs)
    for idx_c, C in enumerate(Cs):
        x = kcb * C; g0 = kgr + kmu + kdeg
        M_N = (kum / kf) * (kgr + ku) / (g0 + x)
        U_N = ((kgr + ku) / kf - (eta * x / D) * M_N) / (1.0 + eta * x / D)
        CU_N = (x / (kgr + kce)) * (U_N + M_N)
        N_s = 1500.0 / (1.0 + U_N + M_N + CU_N)
        M_s = M_N * N_s
        if M_s <= M_pin:
            CU, A = CU_N * N_s, 0.0
        elif include_cA:
            dN_dA = kcl / ((kum / kf) * (kgr + ku))
            dU_dA = ((kgr + ku) / kf / (1.0 + eta * x / D)) * dN_dA
            dCU_dA = (x / (kgr + kce)) * dU_dA
            c_A = dN_dA + dU_dA + dCU_dA
            A = 1500.0 * (1.0 - M_pin / M_s) / (1.0 + c_A)
            CU = CU_N * (M_pin / M_N) + dCU_dA * A
        else:
            N = M_pin / M_N
            CU = CU_N * N
            A = max(0.0, 1500.0 - (N + U_N*N + M_pin + CU))
        Fs[idx_c] = C + CU + nu * A * (C / (K_A + C)) - p["C_tot"]
        As[idx_c] = A
    return Fs, As

def eval_bistab_F_scalar(C, nu, alpha_atp=1.0, c_sat=0.05, K_A=5.0, include_cA=True):
    p = santra_params(20.0)
    kgr = p["kgr0"] * 0.1; kcl = kgr; kdeg = p["kdeg0"] * np.exp(-0.14 * 6.0)
    ku, kf, kum, kmu, kcb = p["ku"], p["kf"], p["kum"], p["kmu"], p["kcb"]
    kce = p["kce"] * alpha_atp; D = kce + kum + kf; eta = kce / (kgr + kce)
    M_pin = c_sat + kcl / p["kg"]
    x = kcb * C; g0 = kgr + kmu + kdeg
    M_N = (kum / kf) * (kgr + ku) / (g0 + x)
    U_N = ((kgr + ku) / kf - (eta * x / D) * M_N) / (1.0 + eta * x / D)
    CU_N = (x / (kgr + kce)) * (U_N + M_N)
    N_s = 1500.0 / (1.0 + U_N + M_N + CU_N)
    M_s = M_N * N_s
    if M_s <= M_pin:
        CU, A = CU_N * N_s, 0.0
    elif include_cA:
        dN_dA = kcl / ((kum / kf) * (kgr + ku))
        dU_dA = ((kgr + ku) / kf / (1.0 + eta * x / D)) * dN_dA
        dCU_dA = (x / (kgr + kce)) * dU_dA
        c_A = dN_dA + dU_dA + dCU_dA
        A = 1500.0 * (1.0 - M_pin / M_s) / (1.0 + c_A)
        CU = CU_N * (M_pin / M_N) + dCU_dA * A
    else:
        N = M_pin / M_N
        CU = CU_N * N
        A = max(0.0, 1500.0 - (N + U_N*N + M_pin + CU))
    return float(C + CU + nu * A * (C / (K_A + C)) - p["C_tot"]), float(A)

def bistability_roots(nu, alpha_atp=1.0, c_sat=0.05, K_A=5.0, include_cA=True):
    Cs = np.geomspace(1e-3, 45.0, 4000)
    Fs, _ = eval_bistab_F(Cs, nu, alpha_atp, c_sat, K_A, include_cA=include_cA)
    roots = []
    for k in range(len(Cs) - 1):
        if Fs[k] * Fs[k+1] <= 0:
            Cr = float(brentq(lambda c: eval_bistab_F_scalar(c, nu, alpha_atp, c_sat, K_A, include_cA)[0],
                              Cs[k], Cs[k+1], xtol=1e-14, rtol=1e-14))
            _, Ar = eval_bistab_F_scalar(Cr, nu, alpha_atp, c_sat, K_A, include_cA)
            roots.append((Cr, Ar/1500.0*100.0, "STABLE" if Fs[k+1] > Fs[k] else "UNSTABLE"))
    return roots

r_nu0 = bistability_roots(nu=0.06, alpha_atp=0.95, include_cA=True)
r_nu_hi = bistability_roots(nu=0.10, alpha_atp=1.00, include_cA=True)
r_atp_lo = bistability_roots(nu=0.06, alpha_atp=0.40, include_cA=True)
p20_b = santra_params(20.0)
kgr_b = p20_b["kgr0"]*0.1; kdeg_b = p20_b["kdeg0"]*np.exp(-0.14*6.0)
M_pin_b = 0.05 + kgr_b / p20_b["kg"]
C_pin_b = ((p20_b["kum"]/p20_b["kf"])*(kgr_b + p20_b["ku"])/M_pin_b * 1500.0 - (kgr_b + p20_b["kmu"] + kdeg_b)) / p20_b["kcb"]
Lam_b = ((kgr_b + p20_b["ku"])/p20_b["kce"])*(1.0 + (p20_b["kum"]+p20_b["kce"])/p20_b["kf"])*1500.0
nu_crit_onset = (5.0 + C_pin_b)/1500.0 * (1.0 + Lam_b/C_pin_b)

def _max_F_inner(nv, include_cA):
    res = minimize_scalar(lambda c: -eval_bistab_F_scalar(c, nv, alpha_atp=1.0, include_cA=include_cA)[0],
                          bounds=(0.05, C_pin_b), method="bounded", options={"xatol": 1e-12})
    return -float(res.fun)

nu_bistab_exact = brentq(lambda nv: _max_F_inner(nv, True), 0.02, 0.20, xtol=1e-12)
nu_bistab_cA0 = brentq(lambda nv: _max_F_inner(nv, False), 0.02, 0.20, xtol=1e-12)

# Direct mass-conserving 5-state ODE confirmation of bistability at nu=0.06, alpha_ATP=0.40
def run_bistab_ode(A0, nu=0.06, alpha_atp=0.40, c_sat=0.05, K_A=5.0):
    p = santra_params(20.0)
    kgr = p["kgr0"]*0.1; kcl = kgr; kdeg = p["kdeg0"]*np.exp(-0.14*6.0)
    ku, kf, kum, kmu, kcb, kg = p["ku"], p["kf"], p["kum"], p["kmu"], p["kcb"], p["kg"]
    kce = p["kce"]*alpha_atp; D = kce + kum + kf; C_tot = 45.0; P_tot = 1500.0
    def rhs_b(t, y):
        N, U, M, CU, A = y
        Rav = max(0.0, C_tot - CU); b = K_A + nu * A - Rav
        C = 0.5 * (-b + np.sqrt(b*b + 4.0 * K_A * Rav))
        Jagg = kg * (M - c_sat) * A
        if A <= 0.0 and Jagg < 0.0:
            Jagg = 0.0
        return [
            kf*U + kce*(kf/D)*CU - (kgr + ku)*N,
            kgr*P_tot + kce*(kce/D)*CU + kmu*M + ku*N + kdeg*M - (kf + kum + kgr + kcb*C)*U,
            kce*(kum/D)*CU + kum*U - (kgr + kmu + kdeg + kcb*C)*M - Jagg,
            kcb*C*(U + M) - (kgr + kce)*CU,
            Jagg - kcl*A,
        ]
    y0 = [P_tot - A0, 0.0, 0.0, 0.0, A0]  # Exact mass conservation sum(y0) == P_tot
    sol = solve_ivp(rhs_b, [0, 500*DAY], y0, method="Radau", rtol=1e-11, atol=1e-13)
    assert sol.success
    ye = sol.y[:, -1]
    assert abs(float(np.sum(ye)) - P_tot) < 1e-9
    res_b = max(abs(v) for v in rhs_b(0.0, ye))
    assert res_b < 1e-12
    N, U, M, CU, A = ye
    Rav = max(0.0, C_tot - CU); b = K_A + nu * A - Rav
    C = 0.5 * (-b + np.sqrt(b*b + 4.0 * K_A * Rav))
    return float(C), float(A / P_tot * 100.0), float(res_b)

C_lo_seed, A_lo_seed, res_lo_seed = run_bistab_ode(50.0)   # below separatrix (824.5 uM)
C_hi_seed, A_hi_seed, res_hi_seed = run_bistab_ode(900.0)  # above separatrix (824.5 uM)
print(f"\n  Sequestration bistability (day-6 post-reproductive, c_sat=0.05uM, K_A=5uM, C_pin={C_pin_b:.2f}uM):")
print(f"    Analytical slope-reversal onset nu_crit={nu_crit_onset:.4f}, saddle-node threshold nu_bistab={nu_bistab_exact:.4f} (c_A->0 approx: {nu_bistab_cA0:.4f})")
print(f"    nu=0.06, alpha_ATP=0.95 ([ATP]=19*K_M)  : {len(r_nu0)} fixed pt  -> {[(round(x[0],2), round(x[1],2), x[2]) for x in r_nu0]}")
print(f"    nu=0.10, alpha_ATP=1.00 (saturating ATP): {len(r_nu_hi)} fixed pts -> {[(round(x[0],2), round(x[1],2), x[2]) for x in r_nu_hi]}")
print(f"    nu=0.06, alpha_ATP=0.40 ([ATP]=0.67*K_M): {len(r_atp_lo)} fixed pts -> {[(round(x[0],2), round(x[1],2), x[2]) for x in r_atp_lo]}")
print(f"    Mass-conserving 5-state ODE hysteresis (nu=0.06, alpha=0.40; separatrix A=824.5uM):")
print(f"      A0=50uM -> C={C_lo_seed:.2f}uM, A={max(0.0,A_lo_seed):.2f}% (max|dy/dt|={res_lo_seed:.1e}) | A0=900uM -> C={C_hi_seed:.2f}uM, A={A_hi_seed:.2f}% (max|dy/dt|={res_hi_seed:.1e})")
assert len(r_nu0) == 1 and len(r_nu_hi) == 3 and len(r_atp_lo) == 3 and 0.06 < nu_bistab_exact < 0.07
assert abs(C_lo_seed - r_atp_lo[2][0]) < 1e-6 and abs(C_hi_seed - r_atp_lo[0][0]) < 1e-6 and abs(A_hi_seed - r_atp_lo[0][1]) < 1e-5

# Theorem 3 EXACT 3-REGIME VERIFICATION (A=0 vs buffered A_buf > 0 vs macroscopic A_macro)
print("\nTheorem 3 Exact Three-Regime ODE Verification (A=0 vs. buffered A_buf>0 when k_a>0):")
p3 = santra_params(20.0)
kgr3, kdeg3 = p3["kgr0"], p3["kdeg0"]
ku3, kf3, kum3, kmu3, kce3, kcb3, ka3, kg3 = p3["ku"], p3["kf"], p3["kum"], p3["kmu"], p3["kce"], p3["kcb"], p3["ka"], p3["kg"]
D3 = kce3 + kum3 + kf3; eta3 = kce3 / (kgr3 + kce3)
x3 = kcb3 * C20_free; g03 = kgr3 + kmu3 + kdeg3
M_N3 = (kum3 / kf3) * (kgr3 + ku3) / (g03 + x3)
U_N3 = ((kgr3 + ku3) / kf3 - (eta3 * x3 / D3) * M_N3) / (1.0 + eta3 * x3 / D3)
CU_N3 = (x3 / (kgr3 + kce3)) * (U_N3 + M_N3)
c_M3 = (1.0 + U_N3 + M_N3 + CU_N3) / M_N3  # P_tot / M*

def exact_c_A(kcl_val):
    dN = kcl_val / ((kum3 / kf3) * (kgr3 + ku3))
    dU = ((kgr3 + ku3) / kf3 / (1.0 + eta3 * x3 / D3)) * dN
    dCU = (x3 / (kgr3 + kce3)) * dU
    return dN + dU + dCU

def solve_thm3_ode(P_tot, c_sat, kcl_val, ka_val, A0=1e-4, t_days=300.0):
    def rhs3(t, y):
        N, U, M, CU, A = y
        Jagg = 2.0 * ka_val * max(0.0, M - c_sat)**2 + kg3 * (M - c_sat) * A
        if A <= 0.0 and Jagg < 0.0:
            Jagg = 0.0
        dN = kf3*U + kce3*kf3/D3*CU - (kgr3 + ku3)*N
        dU = kgr3*P_tot + kce3**2/D3*CU + kmu3*M + ku3*N + kdeg3*M - (kf3 + kum3 + kgr3 + x3)*U + (kcl_val - kgr3)*A
        dM = kce3*kum3/D3*CU + kum3*U - (g03 + x3)*M - Jagg
        dCU = x3*(U + M) - (kgr3 + kce3)*CU
        dA = Jagg - kcl_val * A
        return [dN, dU, dM, dCU, dA]
    M_init = P_tot / c_M3
    sol = solve_ivp(rhs3, [0, t_days*DAY], [P_tot - M_init - A0, 0.0, M_init, 0.0, A0], method="Radau", rtol=1e-11, atol=1e-14)
    assert sol.success and abs(float(np.sum(sol.y[:, -1])) - P_tot) < 1e-8
    return sol.y[:, -1]

c_sat_3 = 0.05  # uM
kcl_act = 2.0e-3
M_pin_act = c_sat_3 + kcl_act / kg3
cA_act = exact_c_A(kcl_act)
print(f"  [Active clearance: c_sat={c_sat_3:.2f} uM, kcl={kcl_act:.1e} s^-1, M_pin={M_pin_act:.4f} uM, c_A={cA_act:.4f}]")
thm3_checks = [
    ("Regime I  (M*<=c_sat, ka>0)",    0.025, ka3, "I"),
    ("Regime I' (ka=0, R=0.80<1)",     0.120, 0.0, "I0"),
    ("Regime IIa (buffered R=0.533)",  0.080, ka3, "II"),
    ("Regime IIb (buffered R=0.800)",  0.120, ka3, "II"),
    ("Boundary  (imperfect R=1.000)",  0.150, ka3, "B"),
    ("Regime IIIa (macro R=1.500)",    0.225, ka3, "III"),
    ("Regime IIIb (macro R=3.000)",    0.450, ka3, "III"),
]
for lbl, M_star, ka_v, reg in thm3_checks:
    R_val = M_star / M_pin_act
    P_val = c_M3 * M_star
    N_s, U_s, M_s, CU_s, A_s = solve_thm3_ode(P_val, c_sat_3, kcl_act, ka_v)
    dAdt_at_0 = 2.0 * ka_v * max(0.0, M_star - c_sat_3)**2
    if reg in ("I", "I0"):
        assert abs(A_s) < 1e-15 and dAdt_at_0 == 0.0
        print(f"    {lbl:30s} | R={R_val:5.3f} | dA/dt|_0={dAdt_at_0:.2e} | A_ODE={A_s:.2e} uM (exact A=0)")
    elif reg == "II":
        A_buf = 2.0 * ka_v * (M_star - c_sat_3)**2 / (kcl_act - kg3 * (M_star - c_sat_3))
        rel = abs(A_s - A_buf) / A_s
        assert dAdt_at_0 > 0.0 and A_s > 0.0 and rel < 2e-5
        print(f"    {lbl:30s} | R={R_val:5.3f} | dA/dt|_0={dAdt_at_0:.2e}>0 | A_ODE={A_s:.5e} vs A_buf={A_buf:.5e} uM ({A_s/P_val*100:.5f}% mass, rel_err={rel:.2e})")
    elif reg == "B":
        A_bdy = np.sqrt(2.0 * ka_v * P_val / ((1.0 + cA_act) * kg3 * M_pin_act)) * (M_pin_act - c_sat_3)
        rel_b = abs(A_s - A_bdy) / A_s
        assert A_s > 0.0 and A_s / P_val < 0.01 and rel_b < 5e-3
        print(f"    {lbl:30s} | R={R_val:5.3f} | dA/dt|_0={dAdt_at_0:.2e}>0 | A_ODE={A_s:.5e} vs A_bdy={A_bdy:.5e} uM ({A_s/P_val*100:.4f}% mass, rel_err={rel_b:.2e})")
    else:
        A_mac = P_val * (1.0 - 1.0 / R_val) / (1.0 + cA_act)
        rel = abs(A_s - A_mac) / A_s
        assert rel < 1e-5
        print(f"    {lbl:30s} | R={R_val:5.3f} | A_ODE={A_s:9.3f} vs A_macro={A_mac:9.3f} uM ({A_s/P_val*100:5.2f}% mass, rel_err={rel:.2e})")

M_pin_gr = c_sat_3 + kgr3 / kg3
cA_gr = exact_c_A(kgr3)
M_mid_gr = c_sat_3 + 0.5 * (kgr3 / kg3)
N_g, U_g, M_g, CU_g, A_g = solve_thm3_ode(c_M3 * M_mid_gr, c_sat_3, kgr3, ka3)
A_buf_gr = 2.0 * ka3 * (M_mid_gr - c_sat_3)**2 / (kgr3 - kg3 * (M_mid_gr - c_sat_3))
rel_gr_buf = abs(A_g - A_buf_gr) / A_g
N_g3, U_g3, M_g3, CU_g3, A_g3 = solve_thm3_ode(c_M3 * (1.5 * M_pin_gr), c_sat_3, kgr3, ka3)
A_mac_gr = (c_M3 * 1.5 * M_pin_gr) * (1.0 - 1.0/1.5) / (1.0 + cA_gr)
rel_gr_mac = abs(A_g3 - A_mac_gr) / A_g3
print(f"  [Growth-only clearance: c_sat={c_sat_3:.2f} uM, M_pin={M_pin_gr:.6f} uM, c_A={cA_gr:.5f}]")
print(f"    Regime II (midpoint R={M_mid_gr/M_pin_gr:.4f}): A_ODE={A_g:.5e} vs A_buf={A_buf_gr:.5e} uM (rel_err={rel_gr_buf:.2e})")
print(f"    Regime III (R=1.500)        : A_ODE={A_g3:.5f} vs A_macro={A_mac_gr:.5f} uM (rel_err={rel_gr_mac:.2e})")
assert rel_gr_buf < 1e-5 and rel_gr_mac < 1e-8

# =============================================================================
# SECTION 6: E. COLI 22-CONDITION DESCRIPTIVE SCALING & GROWTH-RATE BASELINE AUDIT
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 6: E. COLI 22-CONDITION CHAPERONE SCALING vs. GROWTH-RATE-ONLY BASELINE")
print("=" * 78)

exp37 = [r for r in cond22 if r["is_exp37"] == "1"]
assert len(exp37) == 17
mu_exp = np.array([ffloat(r["mu_h"]) for r in exp37])
P_lt30 = np.array([ffloat(r["P_lt30_uM"]) for r in exp37])
P_lt70 = np.array([ffloat(r["P_lt30_uM"]) + ffloat(r["P_30_70_uM"]) for r in exp37])
J_non = (mu_exp / 3600.0) * P_lt70
J_agg = (mu_exp / 3600.0) * P_lt30

r42 = c22_map["42°C glucose"]
rst = c22_map["Stationary phase 1 day"]
mu42 = ffloat(r42["mu_h"])
J42_non = (mu42 / 3600.0) * (ffloat(r42["P_lt30_uM"]) + ffloat(r42["P_30_70_uM"]))
J42_agg = (mu42 / 3600.0) * ffloat(r42["P_lt30_uM"])

r_mu_Jnon = float(np.corrcoef(mu_exp, J_non)[0, 1])
r_mu_Jagg = float(np.corrcoef(mu_exp, J_agg)[0, 1])
print(f"Collinearity audit across 17 exponential 37C conditions (mu range [{mu_exp.min():.2f}, {mu_exp.max():.2f}] h^-1, {mu_exp.max()/mu_exp.min():.1f}-fold):")
print(f"  CV(P_<30)={np.std(P_lt30)/np.mean(P_lt30)*100:.1f}%, CV(P_<70)={np.std(P_lt70)/np.mean(P_lt70)*100:.1f}% -> r(mu, J_<70)={r_mu_Jnon:.4f}, r(mu, J_<30)={r_mu_Jagg:.4f}")
print("\nSide-by-side comparison: Growth-rate-only (mu) baseline vs. client-flux (J_client) regression:")
mu_ratios_42 = {}
J_ratios_42 = {}
for name, col, Jc, Jc42 in [
    ("DnaK", "dnaK_uM", J_non, J42_non),
    ("GroEL14", "groEL14_uM", J_agg, J42_agg),
    ("TF", "tig_uM", J_non, J42_non),
    ("GrpE", "grpE_uM", J_non, J42_non),
    ("DnaJ", "dnaJ_uM", J_non, J42_non),
    ("GroES7", "groES7_uM", J_agg, J42_agg),
    ("HtpG (Hsp90)", "htpG_uM", J_non, J42_non),
    ("ClpB6", "clpB6_uM", J_non, J42_non),
]:
    y = np.array([ffloat(r[col]) for r in exp37])
    obs42 = ffloat(r42[col]); obs_st = ffloat(rst[col])
    reg_mu = stats.linregress(mu_exp, y)
    pred42_mu = reg_mu.intercept + reg_mu.slope * mu42
    rat_mu = obs42 / pred42_mu
    reg_J = stats.linregress(Jc, y)
    pred42_J = reg_J.intercept + reg_J.slope * Jc42
    rat_J = obs42 / pred42_J
    mu_ratios_42[name] = (reg_mu.rvalue**2, reg_mu.pvalue, rat_mu)
    J_ratios_42[name] = (reg_J.rvalue**2, reg_J.pvalue, rat_J)
    print(f"  {name:12s} | mu-only: R2={reg_mu.rvalue**2:.3f} (p={reg_mu.pvalue:.2e}), 42C pred={pred42_mu:5.2f} vs obs={obs42:5.2f}uM (ratio={rat_mu:.2f}x)")
    print(f"  {'':12s} | J_clnt : R2={reg_J.rvalue**2:.3f} (p={reg_J.pvalue:.2e}), slope={reg_J.slope:5.1f}s, 42C pred={pred42_J:5.2f} (ratio={rat_J:.2f}x) | Stat1d={obs_st:5.2f}uM")

assert abs(mu_ratios_42["DnaK"][2] - 2.05) < 0.02
assert abs(mu_ratios_42["GroEL14"][2] - 2.12) < 0.02
assert abs(mu_ratios_42["DnaK"][2] - J_ratios_42["DnaK"][2]) / mu_ratios_42["DnaK"][2] < 0.02
assert abs(mu_ratios_42["GroEL14"][2] - J_ratios_42["GroEL14"][2]) / mu_ratios_42["GroEL14"][2] < 0.025
assert mu_ratios_42["TF"][2] < 0.95

# =============================================================================
# SECTION 7: ILLUSTRATIVE 10-DECILE CASCADE AUDIT & EXACT THEOREM 4 ODE VERIFICATION
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 7: ILLUSTRATIVE 10-DECILE CASCADE AUDIT & EXACT CONSERVATION-LAW THEOREM 4")
print("=" * 78)

P_indiv = 1500.0 * (T_vec / np.sum(T_vec))
K = 10
n_k = np.array([len(b) for b in dec_bins], dtype=float)
P_k = np.array([float(np.mean(P_indiv[b])) for b in dec_bins])
mshare_k = n_k * P_k / np.sum(n_k * P_k)
print(f"Vecchi 2020 empirical deciles (scaled to Santra P_tot=1500 uM): "
      f"Decile 1 P1={P_k[0]:.4f}uM ({mshare_k[0]*100:.2f}% mass) -> Decile 10 P10={P_k[9]:.4f}uM ({mshare_k[9]*100:.2f}% mass)")

def run_hetero_cascade(nu_seq=0.0, t_days=24.0):
    p = santra_params(20.0)
    ku, kf, kum, kmu, kce, kcb = p["ku"], p["kf"], p["kum"], p["kmu"], p["kce"], p["kcb"]
    ka, kg, kdam, C_tot = p["ka"], p["kg"], p["kdam0"], p["C_tot"]
    kgr0, kdeg0, lam_gr, lam_deg = p["kgr0"], p["kdeg0"], p["lam_gr"], p["lam_deg"]
    D = kce + kum + kf; Dox = kce + kum
    def rhs(t, y, aging=True):
        Y = y.reshape(K, 9)
        N, U, M, A, Uox, Mox, Aox, CU, CUox = [Y[:, j] for j in range(9)]
        kgr = kgr0 * np.exp(-lam_gr * t) if (aging and t > 0) else kgr0
        kdeg = kdeg0 * np.exp(-lam_deg * t) if (aging and t > 0) else kdeg0
        CU_sum = np.sum(n_k * (CU + CUox))
        A_sum = np.sum(n_k * (A + Aox))
        if nu_seq > 0.0 and A_sum > 0.0:
            Rav = max(0.0, C_tot - CU_sum); b = 5.0 + nu_seq * A_sum - Rav
            C = 0.5 * (-b + np.sqrt(b*b + 20.0 * Rav))
        else:
            C = max(0.0, C_tot - CU_sum)
        Mtot = M + Mox; Atot = A + Aox
        J_M = (kg * Atot + 2.0 * ka * Mtot) * M
        J_Mox = (kg * Atot + 2.0 * ka * Mtot) * Mox
        dN = kf*U + kce*kf/D*CU - (kgr + ku)*N
        dU = kgr*P_k + kce**2/D*CU + kmu*M + ku*N + kdeg*(M + Mox + Uox) - kdam*U - (kf + kum + kgr + kcb*C)*U
        dM = kce*kum/D*CU + kum*U - (kgr + kmu + kdeg + kcb*C)*M - J_M
        dA = -kgr*A + J_M
        dUox = kce**2/Dox*CUox + kmu*Mox + kdam*U - (kum + kgr + kdeg + kcb*C)*Uox
        dMox = kce*kum/Dox*CUox + kum*Uox - (kgr + kmu + kdeg + kcb*C)*Mox - J_Mox
        dAox = -kgr*Aox + J_Mox
        dCU = kcb*C*(U + M) - (kgr + kce)*CU
        dCUox = kcb*C*(Uox + Mox) - (kgr + kce)*CUox
        return np.column_stack([dN, dU, dM, dA, dUox, dMox, dAox, dCU, dCUox]).ravel()
    y0 = np.zeros((K, 9)); y0[:, 0] = P_k
    eq = solve_ivp(lambda t, y: rhs(t, y, False), [0, 10*DAY], y0.ravel(), method="Radau", rtol=1e-8, atol=1e-11)
    t_eval = np.array([0, 1, 6, 12, 17, 24], dtype=float) * DAY
    sol = solve_ivp(lambda t, y: rhs(t, y, True), [0, t_days*DAY], eq.y[:, -1], t_eval=t_eval, method="Radau", rtol=1e-8, atol=1e-11)
    return t_eval / DAY, sol.y

days_c, y_nu0 = run_hetero_cascade(0.0)
_, y_nu05 = run_hetero_cascade(0.05)

def agg_stats(Y_flat):
    Y = Y_flat.reshape(K, 9)
    Ak = Y[:, 3] + Y[:, 6]
    tot = float(np.sum(n_k * Ak) / 1500.0 * 100.0)
    d10 = float(Ak[9] / P_k[9] * 100.0)
    d9 = float(Ak[8] / P_k[8] * 100.0)
    return tot, d10, d9

tot1, d10_1, _ = agg_stats(y_nu0[:, 1])
tot6, d10_6, _ = agg_stats(y_nu0[:, 2])
tot12, d10_12, _ = agg_stats(y_nu0[:, 3])
tot17, d10_17, _ = agg_stats(y_nu0[:, 4])
tot24_0, d10_24_0, d9_24_0 = agg_stats(y_nu0[:, 5])
tot24_5, d10_24_5, d9_24_5 = agg_stats(y_nu05[:, 5])

tot_jump_6_12 = tot12 / tot6
d10_jump_6_12 = d10_12 / d10_6
tot_jump_12_17 = tot17 / tot12
domino_amp = d9_24_5 / d9_24_0
basal_pellet_d6 = float(np.sum(P_vec)) / emp_d12_d06
compressed_ratio = (basal_pellet_d6 + (tot12 - tot6)) / basal_pellet_d6
print("\nIllustrative 10-decile Santra-rate ODE cascade vs. Vecchi et al. empirical C. elegans data:")
print(f"  Model (nu=0.00): Day 1={tot1:.5f}%, Day 6={tot6:.5f}% (Dec10={d10_6:.5f}%) -> Day 12={tot12:.5f}% (Dec10={d10_12:.5f}%) -> Day 17={tot17:.5f}%")
print(f"  QUANTITATIVE MISMATCH (Day 6 -> 12): Model rises {tot_jump_6_12:.1f}x total ({d10_jump_6_12:.1f}x Dec10) vs. Vecchi data {emp_d12_d06:.2f}x ({tot_jump_6_12/emp_d12_d06:.0f}x overshoot!)")
print(f"  QUANTITATIVE MISMATCH (Day 12-> 17): Model rises {tot_jump_12_17:.2f}x vs. Vecchi data {emp_d17_d12:.2f}x (empirical plateau vs. unexhausted ODE growth)")
print(f"  Baseline diagnostic: Implied empirical day-6 basal pellet ~ {basal_pellet_d6:.2f}% of proteome (vs. model {tot6:.5f}%);")
print(f"    adding {basal_pellet_d6:.2f}% basal pellet to the model's +{tot12-tot6:.2f}% increment gives {compressed_ratio:.2f}x (proving fold-ratio is dominated by unmodeled basal pellet).")
print(f"  Mechanistic sequestration illustration (Day 24): nu=0.00 Dec9={d9_24_0:.3f}% vs nu=0.05 Dec9={d9_24_5:.3f}% ({domino_amp:.2f}x inter-species domino boost)")
assert 85.0 < tot_jump_6_12 < 95.0 and 1.55 < emp_d12_d06 < 1.65 and domino_amp > 1.45

# =============================================================================
# THEOREM 4: EXACT CONSERVATION-LAW FREE-CHAPERONE DEPLETION & FULL 7-STATE ODE VERIFICATION
# =============================================================================
print("\n" + "-" * 78)
print("THEOREM 4: EXACT CONSERVATION-LAW FREE-CHAPERONE DEPLETION vs. C->INF DEMAND CEILING")
print("           (Verified against exact algebraic fixed-point residuals AND Radau 7-state ODE)")
print("-" * 78)

def santra_rho_split(T_C, P_h=1500.0, C_tot=45.0):
    p = santra_params(T_C)
    rho_dep = ((p["kgr0"] + p["ku"]) / p["kce"]) * (1.0 + p["kum"] / p["kf"]) * P_h / C_tot
    rho_ind = ((p["kgr0"] + p["ku"]) / p["kf"]) * P_h / C_tot
    return rho_dep, rho_ind, rho_dep + rho_ind, p["kce"] / p["kum"]

def exact_gamma_at_eps(p, f_ox, eps, P_h=1500.0, C_tot=45.0):
    """Solve Phi(k_ce*; eps*C_tot) = 1 - eps exactly from finite-C conservation law Eqs. (28a-30)."""
    C_star = eps * C_tot
    target = 1.0 - eps
    phi_max = occ_phi(p, C_star, p["kce"], f_ox, P_h, C_tot)[0]
    phi_0 = occ_phi(p, C_star, 0.0, f_ox, P_h, C_tot)[0]
    if phi_max >= target:
        return np.inf, np.nan
    if phi_0 <= target:
        return 0.0, 0.0
    kce_star = brentq(lambda k: occ_phi(p, C_star, k, f_ox, P_h, C_tot)[0] - target,
                      0.0, p["kce"], xtol=1e-15, rtol=1e-14)
    return float(kce_star / (p["kce"] - kce_star)), float(kce_star)

def kce_closed_form_quadratic_fox0(p, eps, P_h=1500.0, C_tot=45.0):
    """Exact closed-form quadratic solution of Eq. (29) for single species N=1, f_ox=0."""
    C_star = eps * C_tot; C_b = (1.0 - eps) * C_tot
    kgr, kdeg = p["kgr0"], p["kdeg0"]
    ku, kf, kum, kmu, kcb = p["ku"], p["kf"], p["kum"], p["kmu"], p["kcb"]
    x = kcb * C_star; g0 = kgr + kmu + kdeg; S = kum + kf
    kappa = ((kgr + ku) / kf) * (1.0 + kum / (g0 + x))
    A = (1.0 + 1.0 / kappa) / x
    E = 1.0 / kappa
    B = P_h / C_b - 1.0 - A * kgr
    b_coef = A * S + E - B
    return float((-b_coef + np.sqrt(b_coef**2 + 4.0 * A * B * S)) / (2.0 * A))

# 1. Verify exact Eq. (16b) & Eq. (28a) identities and unconditional monotonicity
#    (d[CU]/dC > 0, d[CU]/dk_ce < 0) across 200 arbitrary parameter sets spanning 6 orders of magnitude,
#    plus exact single-species f_ox=0 quadratic formula matching numerical root to < 1e-13.
max_16b_err, max_28a_err = 0.0, 0.0
for _ in range(200):
    ku_r, kf_r, kum_r, kmu_r, kgr_r, kdeg_r, kcb_r, kce_r, C_r, P_r = 10.0**RNG.uniform(-4, 2, size=10)
    pr = dict(ku=ku_r, kf=kf_r, kum=kum_r, kmu=kmu_r, kgr0=kgr_r, kdeg0=kdeg_r, kcb=kcb_r, kce=kce_r)
    N_r, _, _, CU_r, _ = theorem1_ss(pr, C_r, kgr_r, kdeg_r, P_r, kce_override=kce_r)
    D_r = kce_r + kum_r + kf_r; eta_r = kce_r / (kgr_r + kce_r); x_r = kcb_r * C_r; g0_r = kgr_r + kmu_r + kdeg_r
    Lam_N_r = ((kgr_r + ku_r) / kce_r) * (1.0 + (kum_r + kce_r) / kf_r) * N_r
    ratio_16b = eta_r * x_r * (g0_r + kum_r + x_r) / ((g0_r + x_r) * (D_r + eta_r * x_r))
    max_16b_err = max(max_16b_err, abs(CU_r / Lam_N_r - ratio_16b) / ratio_16b)
    _, CU_28a, _ = occ_phi(pr, C_r, kce_r, 0.0, P_r, 45.0)
    max_28a_err = max(max_28a_err, abs(CU_28a - CU_r) / CU_r)
    # Check unconditional monotonicity in k_ce (<0) and C (>0)
    _, CU_kp, _ = occ_phi(pr, C_r, kce_r * (1.0 + 1e-6), 0.0, P_r, 45.0)
    _, CU_km, _ = occ_phi(pr, C_r, kce_r * (1.0 - 1e-6), 0.0, P_r, 45.0)
    _, CU_Cp, _ = occ_phi(pr, C_r * (1.0 + 1e-6), kce_r, 0.0, P_r, 45.0)
    _, CU_Cm, _ = occ_phi(pr, C_r * (1.0 - 1e-6), kce_r, 0.0, P_r, 45.0)
    assert CU_kp < CU_km and CU_Cp > CU_Cm
assert max_16b_err < 1e-13 and max_28a_err < 1e-13
for T_chk in [20.0, 38.0]:
    p_chk = santra_params(T_chk)
    for eps_chk in [0.10, 0.05, 0.01]:
        k_q = kce_closed_form_quadratic_fox0(p_chk, eps_chk)
        _, k_b = exact_gamma_at_eps(p_chk, 0.0, eps_chk)
        assert abs(k_q - k_b) / k_b < 1e-13
print(f"  [Check 1] Eq. (16b) & (28a) identities verified across 200 arbitrary parameter sets (max rel err {max(max_16b_err, max_28a_err):.2e}, 0 monotonicity violations); N=1 f_ox=0 quadratic matches root to < 1e-13.")

# 2. Check unmodified Santra basal k_dam = 0.012 s^-1 steady state at 20C
p20_basal_chk = santra_params(20.0)
def basal_santra_f_ox(T_C):
    p = santra_params(T_C)
    kgr, kdeg, ku, kf, kum, kmu, kcb, kce, kdam = (
        p["kgr0"], p["kdeg0"], p["ku"], p["kf"], p["kum"], p["kmu"], p["kcb"], p["kce"], p["kdam0"]
    )
    D = kce + kum + kf; eta = kce / (kgr + kce); g0 = kgr + kmu + kdeg
    def st(C):
        x = kcb * C
        M_N = (kum / kf) * (kgr + ku) / (g0 + x)
        U_N = ((kgr + ku) / kf - (eta * x / D) * M_N) / (1.0 + eta * x / D)
        CU_N = (x / (kgr + kce)) * (U_N + M_N)
        Pox_N = (kdam / (kgr + kdeg * (kgr + kce) / (kgr + kce + x))) * U_N
        CUox_N = (x / (kgr + kce + x)) * Pox_N
        N = 1500.0 / (1.0 + U_N + M_N + CU_N + Pox_N)
        return N, CU_N * N, Pox_N * N, CUox_N * N
    C_s = brentq(lambda C: C + st(C)[1] + st(C)[3] - 45.0, 1e-12, 45.0)
    _, _, Pox_s, _ = st(C_s)
    return C_s, Pox_s / 45.0

C20_kdam, fox20_kdam = basal_santra_f_ox(20.0)
print(f"  [Check 2] Unmodified Santra 20C basal k_dam=0.012 s^-1 steady state: f_ox*={fox20_kdam:.4f}, C_free={C20_kdam:.2f} uM.")

# 3. Evaluate ALL 5 explicit ODE-backed regimes:
#    (a) Exact non-exhaustion at C->inf demand ceiling Gamma_ceil (Eq. 31)
#    (b) Conservation-law depletion thresholds Gamma_cons(eps) for eps in {10%, 5%, 1%} (Eqs. 28-30)
#    (c) Direct algebraic residual AND Radau 7-state ODE verification at EVERY point!
rd20, ri20, rt20, rat20 = santra_rho_split(20.0)
rd38, ri38, rt38, rat38 = santra_rho_split(38.0)
print(f"\n  Exact Eq. (16) ceiling split: 20C rho_dep={rd20:.4f}, rho_ind={ri20:.4f}, rho_C^inf={rt20:.4f} (kce/kum={rat20:.4f})")
print(f"                                38C rho_dep={rd38:.4f}, rho_ind={ri38:.4f}, rho_C^inf={rt38:.4f} (kce/kum={rat38:.2f}; rho_ind={ri38/rt38*100:.1f}% of rho_C^inf)")

# 5 explicit ODE-backed Santra regimes (P_h = healthy client pool, C_tot = 45 uM;
# regime 5 is a synthetic extreme client-load regime matching 80% asymptotic demand occupancy)
regimes_t4 = [
    ("Young healthy (20C, f_ox=0)",                       20.0, 0.000, 1500.0),
    ("Young + basal damage (20C, f_ox=0.088)",            20.0, 0.088, 1500.0),
    ("Heat-stressed (38C, f_ox=0.100)",                   38.0, 0.100, 1500.0),
    ("Aging damage (20C, f_ox=0.700)",                    20.0, 0.700, 1500.0),
    ("Synthetic high-client load (20C, P=5096, f=0.150)", 20.0, 0.150, 5096.0),
]

gamma_ceil = {}
gamma_cons = {}  # (label, eps) -> Gamma_cons
max_t4_ode_err = 0.0
max_t4_alg_res = 0.0
max_t4_ode_res = 0.0
n_t4_ode_checks = 0

print("\n  Full 7-state ODE audit of demand-ceiling indicator (Gamma_ceil) vs. conservation-law thresholds Gamma_cons(eps):")
for lbl, T_C, fox, P_h in regimes_t4:
    p = santra_params(T_C)
    r_dep, r_ind, r_tot, _ = santra_rho_split(T_C, P_h, 45.0)
    gc = r_dep / (1.0 - r_tot - fox)
    gamma_ceil[lbl] = gc
    t_d = 50.0 if T_C < 30.0 else 15.0

    # Saturating ATP baseline (7-state ODE)
    st_sat = verify_unmodified_santra_ode(p, p["kce"], fox, P_h, 45.0, t_days=t_d)
    # Demand-ceiling indicator point (7-state ODE -> confirms free chaperone NOT exhausted!)
    kce_ceil = p["kce"] * (gc / (1.0 + gc))
    st_ceil = verify_unmodified_santra_ode(p, kce_ceil, fox, P_h, 45.0, t_days=t_d)
    assert st_ceil["rel_err_C"] < 1e-10 and st_ceil["alg_res"] < 1e-11 and st_ceil["ode_res"] < 1e-11
    n_t4_ode_checks += 1
    max_t4_ode_err = max(max_t4_ode_err, st_ceil["rel_err_C"])
    max_t4_alg_res = max(max_t4_alg_res, st_ceil["alg_res"])
    max_t4_ode_res = max(max_t4_ode_res, st_ceil["ode_res"])

    print(f"\n  [{lbl}] (sat ATP: C_sat={st_sat['C_ode']:.2f} uM [{st_sat['C_ode']/45*100:.1f}%], M*_sat={st_sat['M']:.4f} uM)")
    print(f"    Demand ceiling Gamma_ceil={gc:.4f} (rho_ceil=1): ODE leaves C_free={st_ceil['C_ode']:.4f} uM ({st_ceil['C_ode']/45*100:.2f}% free!), "
          f"CU={st_ceil['CU']:.2f}, CUox={st_ceil['CUox']:.2f}, M*={st_ceil['M']:.4f} uM")

    # Conservation-law depletion criteria eps in {10%, 5%, 1%}
    for eps in [0.10, 0.05, 0.01]:
        g_ex, kce_ex = exact_gamma_at_eps(p, fox, eps, P_h, 45.0)
        gamma_cons[(lbl, eps)] = g_ex
        st_ex = verify_unmodified_santra_ode(p, kce_ex, fox, P_h, 45.0, t_days=t_d)
        rel_eps = abs(st_ex["C_ode"] / 45.0 - eps) / eps
        rel_fox = abs(st_ex["f_ox_ode"] - fox) / max(fox, 1.0)
        assert rel_eps < 1e-10 and rel_fox < 1e-10 and st_ex["alg_res"] < 1e-11 and st_ex["ode_res"] < 1e-11
        n_t4_ode_checks += 1
        max_t4_ode_err = max(max_t4_ode_err, rel_eps)
        max_t4_alg_res = max(max_t4_alg_res, st_ex["alg_res"])
        max_t4_ode_res = max(max_t4_ode_res, st_ex["ode_res"])
        print(f"    Depletion eps={eps*100:4.1f}% (C={eps*45:4.2f} uM): Gamma_cons={g_ex:.4f} ({(g_ex/gc-1)*100:+5.1f}% vs ceil) | "
              f"ODE C_free={st_ex['C_ode']:.4f} uM (rel_err={rel_eps:.2e}, max|dy/dt|={st_ex['ode_res']:.1e}), M*={st_ex['M']:.4f} uM ({st_ex['M']/st_sat['M']:4.1f}x sat)")

    # Sensitivity note for fixed total proteome P_all = 1500 uM (P_healthy = 1500 - P_ox)
    if fox > 0.0 and P_h == 1500.0:
        P_h_alt = 1500.0 - fox * 45.0
        g10_alt, _ = exact_gamma_at_eps(p, fox, 0.10, P_h_alt, 45.0)
        g05_alt, _ = exact_gamma_at_eps(p, fox, 0.05, P_h_alt, 45.0)
        C_ceil_same = brentq(lambda c: c/45.0 + occ_phi(p, c, kce_ceil, fox, P_h_alt, 45.0)[0] - 1.0, 1e-12, 45.0)
        rd_a, _, rt_a, _ = santra_rho_split(T_C, P_h_alt, 45.0)
        gc_alt = rd_a / (1.0 - rt_a - fox)
        kce_ceil_alt = p["kce"] * (gc_alt / (1.0 + gc_alt))
        C_ceil_own = brentq(lambda c: c/45.0 + occ_phi(p, c, kce_ceil_alt, fox, P_h_alt, 45.0)[0] - 1.0, 1e-12, 45.0)
        print(f"    Sensitivity (fixed P_all=1500 -> P_h={P_h_alt:.1f}): C(same Gamma_ceil)={C_ceil_same:.2f} uM, own Gamma_ceil={gc_alt:.4f} -> C={C_ceil_own:.2f} uM, G(10%)={g10_alt:.4f}, G(5%)={g05_alt:.4f}")

# Explicitly assert the reviewer's 38C, f_ox=0.1 non-exhaustion check (~6.2 of 45 uM free!)
p38_chk = santra_params(38.0)
g38_ceil = gamma_ceil["Heat-stressed (38C, f_ox=0.100)"]
st38_ceil = verify_unmodified_santra_ode(p38_chk, p38_chk["kce"] * g38_ceil / (1.0 + g38_ceil), 0.100, 1500.0, 45.0, t_days=10.0)
assert abs(st38_ceil["C_ode"] - 6.2009) < 0.005
print(f"\n  [ODE Summary] Verified {n_t4_ode_checks} Theorem 4 states directly against the unmodified 7-state Santra ODE:")
print(f"    max relative C_free error = {max_t4_ode_err:.2e}, max algebraic |dy/dt| = {max_t4_alg_res:.2e}, max ODE |dy/dt| = {max_t4_ode_res:.2e}")
print(f"    Confirmed reviewer check at 38C, f_ox=0.10, Gamma_ceil={g38_ceil:.4f}: exact ODE leaves C_free = {st38_ceil['C_ode']:.4f} / 45.0 uM ({st38_ceil['C_ode']/45*100:.2f}% free).")

# 4. Theorem 3 <-> Theorem 4 precipitation-onset link (C_* = C_pin where M*(C_*, k_ce*) = M_pin)
print("\n  Theorem 3 <-> Theorem 4 exact precipitation-onset link (C_* = C_pin where M* = M_pin, R = 1):")
for lbl_p, T_p, fox_p, M_pin_t in [
    ("20C healthy, M_pin=0.50 uM", 20.0, 0.00, 0.50),
    ("20C healthy, M_pin=1.00 uM", 20.0, 0.00, 1.00),
    ("38C heat,    M_pin=5.00 uM", 38.0, 0.10, 5.00),
]:
    pp = santra_params(T_p)
    def M_at_kce(kce_v):
        C_s = brentq(lambda c: c/45.0 + occ_phi(pp, c, kce_v, fox_p, 1500.0, 45.0)[0] - 1.0, 1e-12, 45.0)
        _, _, M_s, _, _ = theorem1_ss(pp, C_s, pp["kgr0"], pp["kdeg0"], 1500.0, kce_override=kce_v)
        return M_s, C_s
    kce_p = brentq(lambda k: M_at_kce(k)[0] - M_pin_t, 1e-6, pp["kce"], xtol=1e-14, rtol=1e-14)
    M_chk, C_pin_s = M_at_kce(kce_p)
    g_pin = kce_p / (pp["kce"] - kce_p)
    st_pin = verify_unmodified_santra_ode(pp, kce_p, fox_p, 1500.0, 45.0, t_days=30.0 if T_p < 30 else 10.0)
    assert abs(st_pin["M"] - M_pin_t) / M_pin_t < 1e-10
    print(f"    {lbl_p:28s}: C_pin={C_pin_s:.3f} uM ({C_pin_s/45*100:5.2f}% free), Gamma_pin={g_pin:.4f}, ODE M*={st_pin['M']:.4f} uM (rel_err={abs(st_pin['M']-M_pin_t)/M_pin_t:.2e})")

# 5. Recomputed Three-Tier Chaperone ATPase Sensitivity Table across 20 measured primary K_M / K_0.5 values
km_rows = load_csv("chaperone_atpase_km.csv")
assert len(km_rows) == 20
hydro_med_mM = ec50_meds["solubilized condensate"][0]

lbl_H = "Young healthy (20C, f_ox=0)"
lbl_S = "Heat-stressed (38C, f_ox=0.100)"
lbl_A = "Aging damage (20C, f_ox=0.700)"
lbl_L = "Synthetic high-client load (20C, P=5096, f=0.150)"

gH10, gH05, gH01 = gamma_cons[(lbl_H, 0.10)], gamma_cons[(lbl_H, 0.05)], gamma_cons[(lbl_H, 0.01)]
gS10, gS05, gS01 = gamma_cons[(lbl_S, 0.10)], gamma_cons[(lbl_S, 0.05)], gamma_cons[(lbl_S, 0.01)]
gA10, gA05, gA01 = gamma_cons[(lbl_A, 0.10)], gamma_cons[(lbl_A, 0.05)], gamma_cons[(lbl_A, 0.01)]
gL10, gL05, gL01 = gamma_cons[(lbl_L, 0.10)], gamma_cons[(lbl_L, 0.05)], gamma_cons[(lbl_L, 0.01)]

assert abs(gH10 - 0.2434) < 1e-3 and abs(gH05 - 0.2258) < 1e-3 and abs(gH01 - 0.2118) < 1e-3
assert abs(gS10 - 0.5532) < 1e-3 and abs(gS05 - 0.3948) < 1e-3 and abs(gS01 - 0.2413) < 1e-3
assert abs(gA10 - 2.8795) < 1e-3 and abs(gA05 - 1.3199) < 1e-3 and abs(gA01 - 0.6068) < 1e-3
assert abs(gL10 - 4.2142) < 1e-3 and abs(gL05 - 2.9278) < 1e-3 and abs(gL01 - 2.0447) < 1e-3

print(f"\n  Recomputed Three-Tier [ATP]_c^cons (mM) across {len(km_rows)} primary chaperone ATPase K_M / K_0.5 values (./data/chaperone_atpase_km.csv):")
print("  Tiers 1-2 (Foldases / AAA+ unfoldases evaluated at conservation-law depletion eps = 10% / 5% free chaperone):")
print(f"  {'Chaperone':36s} | {'K_M(mM)':>7s} | {'Hyd/KM':>8s} | {'H20 (10%/5%)':>15s} | {'HS38 (10%/5%)':>15s} | {'AG20 (10%/5%)':>15s} | {'HiLoad (10%/5%)':>15s}")
km_lookup = {}
for r in km_rows:
    km = float(r["km_mM"])
    km_lookup[r["chaperone"]] = km
    if "Tier 3" in r["tier"]:
        continue
    print(f"  {r['chaperone']:36s} | {km:7.5f} | {hydro_med_mM/km:7.1f}x | "
          f"{km*gH10:7.4f}/{km*gH05:7.4f} | {km*gS10:7.4f}/{km*gS05:7.4f} | "
          f"{km*gA10:7.4f}/{km*gA05:7.4f} | {km*gL10:7.4f}/{km*gL05:7.4f}")

print("\n  Severe-depletion sensitivity (eps = 1% free chaperone, C_free = 0.45 uM):")
km_t1_lo, km_t1_hi = km_lookup["Hsp70 (Ssa1)"], km_lookup["GroEL (cis ring)"]
km_h90_lo, km_h90_hi = km_lookup["Hsp90 canonical (yeast/human)"], km_lookup["Hsp90beta + hAha1"]
print(f"    Tier 1 (0.11-16 uM)      : H20={km_t1_lo*gH01:.5f}-{km_t1_hi*gH01:.4f}, HS38={km_t1_lo*gS01:.5f}-{km_t1_hi*gS01:.4f}, "
      f"AG20={km_t1_lo*gA01:.5f}-{km_t1_hi*gA01:.4f}, HiLoad={km_t1_lo*gL01:.5f}-{km_t1_hi*gL01:.4f} mM")
print(f"    Human Hsp90 (0.50-0.64mM): H20={km_h90_lo*gH01:.3f}-{km_h90_hi*gH01:.3f}, HS38={km_h90_lo*gS01:.3f}-{km_h90_hi*gS01:.3f}, "
      f"AG20={km_h90_lo*gA01:.3f}-{km_h90_hi*gA01:.3f}, HiLoad={km_h90_lo*gL01:.3f}-{km_h90_hi*gL01:.3f} mM")

print("\n  Tier 3 (Millimolar-threshold disaggregases governing k_dis([ATP]) in Theorem 3, plus passive hydrotropy):")
for r in km_rows:
    if "Tier 3" in r["tier"]:
        km = float(r["km_mM"])
        print(f"  {r['chaperone']:36s} | K_0.5 = {km:5.3f} mM (Hydro/K_0.5 = {hydro_med_mM/km:4.1f}x; unsaturated at physiological 2-5 mM ATP)")
print(f"  {'Passive ATP hydrotropy (Sridharan)':36s} | EC50,s = {hydro_med_mM:5.2f} mM (IQR [{ec50_meds['solubilized condensate'][1]:.2f}, {ec50_meds['solubilized condensate'][2]:.2f}] mM)")

# Quantitative assertions on recomputed three-tier conclusions (exact conservation-law thresholds):
# Tier 1: core Hsp70/GroEL-cis stay strictly sub-0.07 mM across ALL regimes and eps=10%, 5%, 1%
assert km_lookup["Hsp70 (HSPA1A) + Hdj1"] * gL10 < 0.005
assert km_lookup["GroEL (cis ring)"] * gL10 < 0.07
assert km_lookup["GroEL (cis ring)"] * gS10 < 0.01
# Tier 2: human Hsp90alpha/beta + hAha1 (0.629-0.637 mM)
#   - 38C heat stress stays strictly sub-mM under exact conservation law (0.25-0.35 mM for eps=5-10%, ~0.15 mM for eps=1%)
assert 0.34 < km_lookup["Hsp90alpha + hAha1"] * gS10 < 0.36
assert 0.24 < km_lookup["Hsp90alpha + hAha1"] * gS05 < 0.26
assert 0.14 < km_lookup["Hsp90alpha + hAha1"] * gS01 < 0.16
#   - 20C aging (f_ox=0.70): crosses into mM band at eps=10% (1.81-1.83 mM) but drops to sub-mM at eps=5% (0.83-0.84 mM) and eps=1% (0.38-0.39 mM)
assert 1.80 < km_lookup["Hsp90alpha + hAha1"] * gA10 < 1.86
assert 0.82 < km_lookup["Hsp90alpha + hAha1"] * gA05 < 0.85
assert 0.37 < km_lookup["Hsp90alpha + hAha1"] * gA01 < 0.40
#   - High client load (P=5096 uM, f_ox=0.15): stays in mM band across ALL eps=10%, 5%, 1% (1.29-2.68 mM for Hsp90a/b + hAha1)
assert 2.60 < km_lookup["Hsp90alpha + hAha1"] * gL10 < 2.70
assert 1.80 < km_lookup["Hsp90alpha + hAha1"] * gL05 < 1.90
assert 1.25 < km_lookup["Hsp90alpha + hAha1"] * gL01 < 1.32
# Tier 3: ClpB WT K_0.5 = 4.3 mM directly unsaturated at physiological 2-5 mM ATP
assert km_lookup["ClpB WT + casein"] > 4.0

elapsed = time.perf_counter() - T0
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED. Total deterministic runtime: {elapsed:.2f} s")
print("=" * 78)
