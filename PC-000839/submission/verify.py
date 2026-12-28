#!/usr/bin/env python3
"""
Offline verification script for Physics Commons problem PC-000839 (PC-839):
"Formation channels and early survival of old globular clusters."

Uses Python 3 standard library + numpy + scipy ONLY. No network calls.
Loads all bundled published-catalog tables relative to Path(__file__).parent / "data".

Reproduces every number, table, statistical test, ODE integration, and bound in SOLUTION.md:
  Part 1: Unified 167-GC Milky Way 4-channel census (surviving N, M_now, secular M_ini,
          mass-bin splits, LKH/Kraken overlap, Type-II NSC upper bound, EDGE GC/GCD box).
  Part 2: Empirical multivariate & partial-correlation audit of Milone+2017 f_2P vs tides,
          M_now, M_ini, v_esc, Rmax/Rhl, [Fe/H], MF_slope, and origin channel.
  Part 3: Exact King (W0=5) two-component structure, Gieles & Gnedin (2023) Eq. (1)
          integrated tidal impulse, 168-model Della Croce+2026 (arXiv:2607.00206)
          survival scaling law (166/168 = 98.8%), 42-hexagon final-mass audit, and
          extension across all four Milky Way channel tidal histories.
  Part 4: Rostami-Shirazi+2025 / GG23 metallicity-dependent BH-heating audit and
          end-to-end Kruijssen (2015) + Claeyssens+2026 (beta=-1.89) + Massari+2026
          CARMA two-phase birth-to-surviving transfer matrix across all four catalogs.
  Part 5: Cosmological stripped-NSC host-halo scaling (Pfeffer+2014 + Harris+2017 +
          Jordan+2007 evolved Schechter GCMF, M_vir = 10^11.5 - 10^15 Msun) and
          EDGE (Taylor+2025) / LYRA (Gutcke 2024) dark-matter-halo GCD census.
"""

import csv
import math
import time
from pathlib import Path

import numpy as np
from scipy import integrate, optimize, stats
from scipy.special import erf

DATA_DIR = Path(__file__).parent / "data"

# Physical constants in astrophysical units (pc, Msun, Gyr / Myr)
G_PC_GYR = 4.49850215e3  # pc^3 / (Msun * Gyr^2)
VC_PC_MYR = 226.1        # km/s -> pc/Myr (~221 km/s) matching Della Croce+2026 B(6 kpc)=4260 Gyr^-2


def to_float(s):
    if s is None or s == "":
        return np.nan
    return float(s)


def load_mw_catalog():
    rows = {}
    with open(DATA_DIR / "mw_gc_master.csv", newline="") as f:
        for r in csv.DictReader(f):
            d = {
                "name": r["name"],
                "R_Sun": to_float(r["R_Sun_kpc"]),
                "R_GC": to_float(r["R_GC_kpc"]),
                "Mass": to_float(r["Mass_Msun"]),
                "DMass": to_float(r["DMass_Msun"]),
                "rh_l": to_float(r["rh_l_pc"]),
                "rh_m": to_float(r["rh_m_pc"]),
                "rt": to_float(r["rt_pc"]),
                "log_rhoh": to_float(r["log_rhoh"]),
                "log_sigh": to_float(r["log_sigh"]),
                "log_Trh": to_float(r["log_Trh"]),
                "log_Mini": to_float(r["log_Mini"]),
                "T_Diss": to_float(r["T_Diss_Gyr"]),
                "MF_slope": to_float(r["MF_slope"]),
                "sig0": to_float(r["sig0_kms"]),
                "vesc": to_float(r["vesc_kms"]),
                "R_per": to_float(r["R_per_kpc"]),
                "R_apo": to_float(r["R_apo_kpc"]),
                "ecc": to_float(r["ecc"]),
                "FeH": to_float(r["Harris_FeH"]),
                "M_V": to_float(r["Harris_MV"]),
                "M25": r["Massari25_BV21"],
                "CARMA26": r["CARMA26"],
                "Call22": r["Callingham22"],
                "BK24": int(r["BK24_insitu"]) if r["BK24_insitu"] != "" else None,
                "CG24": r["CG24"],
                "NSC": r["Pfeffer21_NSC"],
                "f1P": to_float(r["Milone17_f1P"]),
                "f1P_err": to_float(r["Milone17_f1P_err"]),
                "f2P": to_float(r["Milone17_f2P"]),
                "M17_type": r["Milone17_type"],
                "f_TypeII": to_float(r["Milone17_fTypeII"]),
                "Rmax_Rhl": to_float(r["Milone17_Rmax_Rhl"]),
            }
            rows[r["name"]] = d
    return rows


def load_dc26_grid():
    grid = []
    with open(DATA_DIR / "della_croce_2026_grid.csv", newline="") as f:
        for r in csv.DictReader(f):
            grid.append({
                "bh_mode": r["bh_mode"],
                "q": float(r["q_rh2_rh1"]),
                "M0": float(r["M0_Msun"]),
                "rh": float(r["rh_init_pc"]),
                "log_Sigma_init": float(r["log_Sigma_init"]),
                "status": r["status"],
                "surv12": r["status"] == "surv12",
                "surv_migr": r["status"] in ("surv12", "surv_migr"),
            })
    return grid


def load_dc26_hexagons():
    hexes = []
    with open(DATA_DIR / "della_croce_2026_final_hexagons.csv", newline="") as f:
        for r in csv.DictReader(f):
            hexes.append({
                "pop_mode": r["pop_mode"],
                "bh_mode": r["bh_mode"],
                "log_Reff": float(r["log_Reff_pc"]),
                "Reff": float(r["Reff_pc"]),
                "log_Sigma": float(r["log_Sigma_Msun_pc2"]),
                "M_final": float(r["M_final_Msun"]),
            })
    return hexes


def load_edge_gcds():
    gcds = []
    with open(DATA_DIR / "edge_2025_gcds.csv", newline="") as f:
        for r in csv.DictReader(f):
            gcds.append({
                "label": r["label"],
                "log_M200": float(r["log10_M200_Msun"]),
                "r200_kpc": float(r["r200_kpc"]),
                "log_Mstar": float(r["log10_Mstar_Msun"]),
                "Mstar": 10.0 ** float(r["log10_Mstar_Msun"]),
                "MV": float(r["MV"]),
                "R12_pc": float(r["R12_pc"]),
                "FeH": float(r["FeH"]),
            })
    return gcds


# ==============================================================================
# ORIGIN CLASSIFICATION SCHEMES (WITH PFEFFER+2021 NSC SEPARATION)
# ==============================================================================
def classify_m25_carma(d):
    if d["NSC"] == "firm":
        return "Stripped_NSC_firm"
    if d["NSC"] == "possible":
        return "Stripped_NSC_poss"
    if d["CARMA26"]:
        return {"In-situ": "In-situ", "LKH": "Accreted_LKH", "GSE": "Accreted_GSE_Seq"}[d["CARMA26"]]
    tag = d["M25"]
    if not tag:
        return None
    if tag in ("M-B", "M-D"):
        return "In-situ"
    if "low-E" in tag:
        return "Accreted_LKH"
    if "G-E" in tag or "Seq" in tag:
        return "Accreted_GSE_Seq"
    return "Accreted_Outer"


def classify_call22(d):
    if d["NSC"] == "firm":
        return "Stripped_NSC_firm"
    if d["NSC"] == "possible":
        return "Stripped_NSC_poss"
    grp = d["Call22"]
    if not grp:
        return None
    if grp in ("Bulge", "Disc"):
        return "In-situ"
    if grp == "Kraken":
        return "Accreted_LKH"
    if grp in ("GEn", "Seq"):
        return "Accreted_GSE_Seq"
    return "Accreted_Outer"


def classify_cg24(d):
    if d["NSC"] == "firm":
        return "Stripped_NSC_firm"
    if d["NSC"] == "possible":
        return "Stripped_NSC_poss"
    if not d["CG24"]:
        return None
    return "In-situ" if d["CG24"] == "in-situ" else "Accreted_All"


def classify_bk24(d):
    if d["NSC"] == "firm":
        return "Stripped_NSC_firm"
    if d["NSC"] == "possible":
        return "Stripped_NSC_poss"
    if d["BK24"] is None:
        return None
    return "In-situ" if d["BK24"] == 1 else "Accreted_All"


def group_metrics(mw, names):
    M_now = sum(mw[g]["Mass"] for g in names)
    M_ini = sum(10.0 ** mw[g]["log_Mini"] for g in names if not np.isnan(mw[g]["log_Mini"]))
    ratios = [10.0 ** mw[g]["log_Mini"] / mw[g]["Mass"] for g in names
              if not np.isnan(mw[g]["log_Mini"]) and mw[g]["Mass"] > 0]
    rps = [mw[g]["R_per"] for g in names if not np.isnan(mw[g]["R_per"])]
    rgeffs = [mw[g]["R_apo"] * (1.0 - mw[g]["ecc"]) for g in names
              if not np.isnan(mw[g]["R_apo"]) and not np.isnan(mw[g]["ecc"])]
    fehs = [mw[g]["FeH"] for g in names if not np.isnan(mw[g]["FeH"])]
    return {
        "N": len(names),
        "M_now": M_now,
        "M_ini": M_ini,
        "med_ratio": float(np.median(ratios)) if ratios else np.nan,
        "med_Rper": float(np.median(rps)) if rps else np.nan,
        "med_Rgeff": float(np.median(rgeffs)) if rgeffs else np.nan,
        "med_FeH": float(np.median(fehs)) if fehs else np.nan,
    }


def partial_spearman(x, y, controls):
    rx = stats.rankdata(x)
    ry = stats.rankdata(y)
    RZ = np.column_stack([np.ones(len(x))] + [stats.rankdata(z) for z in controls])
    bx, _, _, _ = np.linalg.lstsq(RZ, rx, rcond=None)
    by, _, _, _ = np.linalg.lstsq(RZ, ry, rcond=None)
    ex = rx - RZ @ bx
    ey = ry - RZ @ by
    r, _ = stats.pearsonr(ex, ey)
    df = len(x) - len(controls) - 2
    t_stat = r * math.sqrt(df / max(1e-15, 1.0 - r * r))
    p_val = 2.0 * stats.t.sf(abs(t_stat), df)
    return float(r), float(p_val)


def ols_fit(y, X_dict):
    names = list(X_dict.keys())
    X = np.column_stack([np.ones(len(y))] + [X_dict[k] for k in names])
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = X.shape
    dof = n - k
    sse = float(np.sum(resid ** 2))
    sst = float(np.sum((y - np.mean(y)) ** 2))
    s2 = sse / dof
    cov = s2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    tvals = beta / se
    pvals = 2.0 * stats.t.sf(np.abs(tvals), dof)
    r2 = 1.0 - sse / sst
    adj_r2 = 1.0 - (1.0 - r2) * (n - 1) / dof
    aic = n * math.log(sse / n) + 2 * k
    bic = n * math.log(sse / n) + k * math.log(n)
    return {
        "names": ["Intercept"] + names,
        "beta": beta, "se": se, "t": tvals, "p": pvals,
        "cov": cov, "resid": resid, "r2": r2, "adj_r2": adj_r2,
        "rms": math.sqrt(sse / n), "aic": aic, "bic": bic, "dof": dof,
    }


def B_of_R(R_kpc):
    return 3.0 * (VC_PC_MYR / (R_kpc * 1000.0)) ** 2 * 1e6  # Gyr^-2


def invert_gg23_M0(M_now, R_geff_kpc, T_Gyr=10.0, metal_poor=True, f_se=0.55):
    """Exact inversion of Gieles & Gnedin (2023) / Rostami-Shirazi+2025 Eq. (1)."""
    Om_Myr = math.sqrt(B_of_R(max(R_geff_kpc, 0.3))) / 1000.0
    mdot, y = (45.0, 4.0 / 3.0) if metal_poor else (30.0, 2.0 / 3.0)
    C = y * mdot * (2e5) ** (-1.0 / 3.0) * (Om_Myr / 0.32) * (T_Gyr * 1000.0)
    Mi_floor = C ** 1.5
    lo = max(M_now, Mi_floor) * 0.999999
    hi = max(M_now, Mi_floor) * 10.0 + 1e7
    while hi ** y - C * hi ** (y - 2.0 / 3.0) - M_now ** y < 0:
        hi *= 2.0
    Mi = optimize.brentq(lambda m: m ** y - C * m ** (y - 2.0 / 3.0) - M_now ** y, lo, hi)
    return Mi / f_se


def solve_king_w0(W0=5.0):
    """Solve dimensionless King (1966) Poisson equation for W0=5."""
    def king_rho(W):
        W = max(W, 0.0)
        return math.exp(W) * erf(math.sqrt(W)) - math.sqrt(4.0 * W / math.pi) * (1.0 + 2.0 * W / 3.0)

    rho0 = king_rho(W0)

    def ode(x, y):
        W, dW = y
        if W <= 0.0:
            return [dW, -2.0 * dW / x]
        return [dW, -2.0 * dW / x - 9.0 * king_rho(W) / rho0]

    def hit_zero(x, y):
        return y[0]
    hit_zero.terminal = True
    hit_zero.direction = -1

    x0 = 1e-4
    sol = integrate.solve_ivp(ode, [x0, 100.0], [W0 - 1.5 * x0 ** 2, -3.0 * x0],
                              events=hit_zero, max_step=0.01, rtol=1e-10, atol=1e-12)
    xs = sol.t
    rhos = np.array([king_rho(w) / rho0 for w in sol.y[0]])
    M_cum = integrate.cumulative_trapezoid(4.0 * np.pi * xs ** 2 * rhos, xs, initial=0.0)
    M_cum /= M_cum[-1]
    x_t = float(xs[-1])
    x_h = float(np.interp(0.5, M_cum, xs))
    return xs / x_h, M_cum, x_t, x_h


def k15_evolve(M_grid, rho_ISM, f_Sigma, t_disc_Gyr, t5_evap_Gyr, t_halo_Gyr, rh_pc=1.5):
    """Vectorized integration of Kruijssen (2015) Eqs. (7)-(12) (`arXiv:1509.02163`)."""
    pref = (1e5 / 176.0) * (f_Sigma / 4.0) * (rho_ISM ** 1.5)
    t_disc_Myr = t_disc_Gyr * 1000.0

    def rhs(t, y):
        m = np.maximum(y, 0.0)
        rho_h = 3.0 * m / (8.0 * np.pi * rh_pc ** 3)
        phi_ad = (1.0 + 9.0 * (rho_h / rho_ISM) / 1e4) ** (-1.5)
        dm = -pref * phi_ad
        dm[m <= 10.0] = 0.0
        return dm

    sol = integrate.solve_ivp(rhs, [0.0, t_disc_Myr], M_grid.copy(), rtol=1e-6, atol=1.0)
    M_p1 = np.where(sol.y[:, -1] > 15.0, sol.y[:, -1], 0.0)
    gamma = 0.7
    t_halo_Myr = t_halo_Gyr * 1000.0
    t5_Myr = t5_evap_Gyr * 1000.0
    val = np.where(M_p1 > 0.0, M_p1 ** gamma - gamma * (1e5 ** gamma) * (t_halo_Myr / t5_Myr), -1.0)
    M_fin = np.where(val > 0.0, np.maximum(val, 0.0) ** (1.0 / gamma), 0.0)
    return M_p1, M_fin


def channel_transfer(M_grid, M_p1, M_fin, beta, Mc, M_min_b=1e4, M_min_s=1e4):
    dN = (M_grid ** beta) * np.exp(-M_grid / Mc)
    mb = M_grid >= M_min_b
    N_b = float(np.trapezoid(dN[mb], M_grid[mb]))
    M_b = float(np.trapezoid((M_grid * dN)[mb], M_grid[mb]))
    mb5 = M_grid >= 1e5
    N_b5 = float(np.trapezoid(dN[mb5], M_grid[mb5]))
    M_b5 = float(np.trapezoid((M_grid * dN)[mb5], M_grid[mb5]))

    mp1 = mb & (M_p1 >= M_min_s)
    ms = mb & (M_fin >= M_min_s)
    N_p1 = float(np.trapezoid(dN[mp1], M_grid[mp1])) if np.any(mp1) else 0.0
    M_p1_t = float(np.trapezoid((M_p1 * dN)[mp1], M_grid[mp1])) if np.any(mp1) else 0.0
    N_s = float(np.trapezoid(dN[ms], M_grid[ms])) if np.any(ms) else 0.0
    M_s = float(np.trapezoid((M_fin * dN)[ms], M_grid[ms])) if np.any(ms) else 0.0
    return {
        "fN_P1": N_p1 / N_b, "fM_P1": M_p1_t / M_b,
        "fN_tot": N_s / N_b, "fM_tot": M_s / M_b,
        "fN_tot_gt1e5": N_s / N_b5,
        "M_b_over_Mp1": M_b / M_p1_t if M_p1_t > 0 else np.nan,
        "M_b5_over_Mp1": M_b5 / M_p1_t if M_p1_t > 0 else np.nan,
        "M_b_over_Ms": M_b / M_s if M_s > 0 else np.nan,
    }


def evolved_schechter_stats(M_thresh, Mc, Delta=2.0e5):
    mg = np.geomspace(1e3, 3e7, 2000)
    dndm = (mg + Delta) ** (-2.0) * np.exp(-mg / Mc)
    N_all = float(np.trapezoid(dndm, mg))
    M_all = float(np.trapezoid(mg * dndm, mg))
    mhi = mg >= M_thresh
    N_hi = float(np.trapezoid(dndm[mhi], mg[mhi]))
    M_hi = float(np.trapezoid((mg * dndm)[mhi], mg[mhi]))
    return N_hi / N_all, M_hi / M_all, M_all / N_all


def main():
    t0 = time.time()
    mw = load_mw_catalog()
    dc_grid = load_dc26_grid()
    dc_hex = load_dc26_hexagons()
    edge_gcds = load_edge_gcds()

    assert len(mw) == 167, f"Expected 167 Baumgardt GCs, got {len(mw)}"
    assert len(dc_grid) == 168, f"Expected 168 MOCCA models, got {len(dc_grid)}"
    assert len(dc_hex) == 42, f"Expected 42 surviving hexagons, got {len(dc_hex)}"
    assert len(edge_gcds) == 6, f"Expected 6 EDGE GCDs, got {len(edge_gcds)}"

    # ==========================================================================
    # PART 1: UNIFIED 167-GC MILKY WAY CENSUS & MASS-BIN CHANNEL BUDGETS
    # ==========================================================================
    print("=" * 94)
    print("PART 1: UNIFIED 167-GC MILKY WAY SURVIVING & SECULAR-INITIAL 4-CHANNEL BUDGET")
    print("=" * 94)
    tot_all = group_metrics(mw, list(mw.keys()))
    print(f"Baumgardt Gaia DR3 total (N={tot_all['N']}): "
          f"M_now = {tot_all['M_now']/1e7:.4f}e7 Msun, "
          f"M_ini = {tot_all['M_ini']/1e8:.4f}e8 Msun, "
          f"M_ini/M_now = {tot_all['M_ini']/tot_all['M_now']:.2f}, "
          f"<M_now> = {tot_all['M_now']/tot_all['N']/1e5:.2f}e5 Msun")
    assert abs(tot_all["M_now"] / 1e7 - 3.7768) < 0.01
    assert abs(tot_all["M_ini"] / 1e8 - 2.0102) < 0.01

    schemes = [
        ("Massari25+CARMA26", classify_m25_carma),
        ("Callingham22", classify_call22),
        ("Chen&Gnedin24", classify_cg24),
        ("Belokurov&Krav24", classify_bk24),
    ]
    insitu_N_fracs, insitu_M_fracs, insitu_Mi_fracs = [], [], []
    for title, fn in schemes:
        groups = {}
        for g, d in mw.items():
            c = fn(d)
            if c is not None:
                groups.setdefault(c, []).append(g)
        matched = [g for gs in groups.values() for g in gs]
        tot = group_metrics(mw, matched)
        print(f"\n[{title} (N={tot['N']})] M_now={tot['M_now']/1e7:.3f}e7, M_ini={tot['M_ini']/1e8:.3f}e8 Msun")
        for c in ["In-situ", "Accreted_LKH", "Accreted_GSE_Seq", "Accreted_Outer",
                  "Accreted_All", "Stripped_NSC_firm", "Stripped_NSC_poss"]:
            if c not in groups:
                continue
            st = group_metrics(mw, groups[c])
            print(f"  {c:<18}: N={st['N']:3d} ({100*st['N']/tot['N']:5.1f}%) | "
                  f"M_now={st['M_now']/1e6:6.3f}e6 ({100*st['M_now']/tot['M_now']:5.1f}%) | "
                  f"M_ini={st['M_ini']/1e7:6.3f}e7 ({100*st['M_ini']/tot['M_ini']:5.1f}%) | "
                  f"med Mi/M={st['med_ratio']:5.2f} | med Rp={st['med_Rper']:5.2f} | "
                  f"med Rg_eff={st['med_Rgeff']:5.2f} | med [Fe/H]={st['med_FeH']:+.2f}")
        acc_reg = [g for c, gs in groups.items() if c.startswith("Accreted") for g in gs]
        st_a = group_metrics(mw, acc_reg)
        print(f"  {'ALL_Accreted_Reg':<18}: N={st_a['N']:3d} ({100*st_a['N']/tot['N']:5.1f}%) | "
              f"M_now={st_a['M_now']/1e6:6.3f}e6 ({100*st_a['M_now']/tot['M_now']:5.1f}%) | "
              f"M_ini={st_a['M_ini']/1e7:6.3f}e7 ({100*st_a['M_ini']/tot['M_ini']:5.1f}%)")
        st_in = group_metrics(mw, groups["In-situ"])
        insitu_N_fracs.append(100.0 * st_in["N"] / tot["N"])
        insitu_M_fracs.append(100.0 * st_in["M_now"] / tot["M_now"])
        insitu_Mi_fracs.append(100.0 * st_in["M_ini"] / tot["M_ini"])

    print(f"\n4-Catalog In-Situ Systematic Envelope:")
    print(f"  Surviving N:        {min(insitu_N_fracs):.1f}% - {max(insitu_N_fracs):.1f}%")
    print(f"  Surviving M_now:    {min(insitu_M_fracs):.1f}% - {max(insitu_M_fracs):.1f}%")
    print(f"  Secular M_ini:      {min(insitu_Mi_fracs):.1f}% - {max(insitu_Mi_fracs):.1f}%  (IN-SITU DOMINATES ALL 4!)")
    assert min(insitu_Mi_fracs) > 57.0 and max(insitu_Mi_fracs) < 78.0

    # CARMA LKH vs BK24/CG24 overlap diagnostic
    carma_lkh = [g for g, d in mw.items() if d["CARMA26"] == "LKH"]
    lkh_in_bk24 = sum(1 for g in carma_lkh if mw[g]["BK24"] == 1)
    lkh_in_cg24 = sum(1 for g in carma_lkh if mw[g]["CG24"] == "in-situ")
    print(f"  CARMA26 LKH overlap: {lkh_in_bk24}/{len(carma_lkh)} labeled in-situ by BK24; "
          f"{lkh_in_cg24}/{len(carma_lkh)} labeled in-situ by CG24")
    assert len(carma_lkh) == 12 and lkh_in_bk24 == 11 and lkh_in_cg24 == 11

    # Mass-bin split
    print("\nMass-Bin Decomposition (Massari25+CARMA26 [bracket across all 4 catalogs]):")
    for label, lo, hi in [("M < 1e5 Msun", 0, 1e5), ("M >= 1e5 Msun", 1e5, 1e9),
                          ("1e5 <= M < 1e6", 1e5, 1e6), ("M >= 1e6 Msun", 1e6, 1e9)]:
        print(f"  [{label}]")
        for title, fn in schemes:
            gs = [g for g, d in mw.items() if lo <= d["Mass"] < hi and fn(d) is not None]
            tM = sum(mw[g]["Mass"] for g in gs)
            tMi = sum(10.0 ** mw[g]["log_Mini"] for g in gs)
            ins = [g for g in gs if fn(mw[g]) == "In-situ"]
            acc = [g for g in gs if fn(mw[g]).startswith("Accreted")]
            nsc_f = [g for g in gs if fn(mw[g]) == "Stripped_NSC_firm"]
            nsc_fp = [g for g in gs if fn(mw[g]).startswith("Stripped_NSC")]
            print(f"    {title:<17}: N={len(gs):2d} | In-situ {100*len(ins)/len(gs):5.1f}%N "
                  f"{100*sum(mw[g]['Mass'] for g in ins)/tM:5.1f}%M "
                  f"{100*sum(10**mw[g]['log_Mini'] for g in ins)/tMi:5.1f}%Mi | "
                  f"Acc-reg {100*len(acc)/len(gs):5.1f}%N {100*sum(mw[g]['Mass'] for g in acc)/tM:5.1f}%M | "
                  f"NSC(firm) {len(nsc_f)} ({100*len(nsc_f)/len(gs):4.1f}%N, "
                  f"{100*sum(mw[g]['Mass'] for g in nsc_f)/tM:5.1f}%M) [w/poss {len(nsc_fp)}: "
                  f"{100*sum(mw[g]['Mass'] for g in nsc_fp)/tM:5.1f}%M]")
            if lo >= 1e6:
                assert len(gs) == 6 and len(nsc_f) == 2 and len(acc) == 0

    # Milone+2017 Type II upper bound check
    t2_gcs = [g for g, d in mw.items() if d["M17_type"] == "II"]
    t2_mass = sum(mw[g]["Mass"] for g in t2_gcs)
    print(f"\nMilone+2017 Type II Fe-spread GCs (N={len(t2_gcs)}): "
          f"M_now={t2_mass/1e6:.3f}e6 Msun ({100*t2_mass/tot_all['M_now']:.1f}% of MW GC mass)")
    assert len(t2_gcs) == 10 and abs(100.0 * t2_mass / tot_all["M_now"] - 24.4) < 0.2

    # ==========================================================================
    # PART 2: MILONE+2017 f_2P MULTIVARIATE AUDIT OF PREFERENTIAL 1P STRIPPING
    # ==========================================================================
    print("\n" + "=" * 94)
    print("PART 2: MILONE+2017 f_2P MULTIVARIATE & PARTIAL-CORRELATION AUDIT (ALL 54 & TYPE I 44)")
    print("=" * 94)
    m17_all = [d for d in mw.values() if not np.isnan(d["f2P"])]
    m17_t1 = [d for d in m17_all if d["M17_type"] == "I"]
    assert len(m17_all) == 54 and len(m17_t1) == 44

    for tag, sub in [("ALL 54 GCs", m17_all), ("TYPE I ONLY (N=44)", m17_t1)]:
        f2p = np.array([d["f2P"] for d in sub])
        logM = np.log10(np.array([d["Mass"] for d in sub]))
        logMi = np.array([d["log_Mini"] for d in sub])
        dlogM = logMi - logM
        f_lost = 1.0 - (10.0 ** logM) / (10.0 ** logMi)
        logRp = np.log10(np.array([d["R_per"] for d in sub]))
        logTd = np.log10(np.array([d["T_Diss"] for d in sub]))
        logRh = np.log10(np.array([d["rh_m"] for d in sub]))
        logSig = np.array([d["log_sigh"] for d in sub])
        logVesc = np.log10(np.array([d["vesc"] for d in sub]))
        rmax = np.array([d["Rmax_Rhl"] for d in sub])
        feh = np.array([d["FeH"] for d in sub])
        mf = np.array([d["MF_slope"] for d in sub])

        print(f"\n[{tag}]")
        r_rp, p_rp = partial_spearman(logRp, f2p, [logM])
        r_rp_fov, p_rp_fov = partial_spearman(logRp, f2p, [logM, rmax])
        r_fl, p_fl = partial_spearman(f_lost, f2p, [logM])
        r_fl_fov, p_fl_fov = partial_spearman(f_lost, f2p, [logM, rmax])
        r_td, p_td = partial_spearman(logTd, f2p, [logM])
        r_mf, p_mf = partial_spearman(mf, f2p, [logM])
        r_fl_mi, p_fl_mi = partial_spearman(f_lost, f2p, [logMi])
        r_rp_mi, p_rp_mi = partial_spearman(logRp, f2p, [logMi])
        print(f"  Partial Spearman | logM_now:            R_per rho={r_rp:+.3f} (p={p_rp:.4g}), "
              f"f_lost rho={r_fl:+.3f} (p={p_fl:.4g}), T_Diss rho={r_td:+.3f} (p={p_td:.4g}), "
              f"MF_slope rho={r_mf:+.3f} (p={p_mf:.4g})")
        print(f"  Partial Spearman | logM_now + Rmax/Rhl: R_per rho={r_rp_fov:+.3f} (p={p_rp_fov:.4g}), "
              f"f_lost rho={r_fl_fov:+.3f} (p={p_fl_fov:.4g})")
        print(f"  Partial Spearman | logM_ini:            R_per rho={r_rp_mi:+.3f} (p={p_rp_mi:.4g}), "
              f"f_lost rho={r_fl_mi:+.3f} (p={p_fl_mi:.4g})")

        # Slope-ratio test: f_2P = a + b1*logM_now + b2*log(M_ini/M_now)
        res_m = ols_fit(f2p, {"logM_now": logM})
        res_mi = ols_fit(f2p, {"logM_ini": logMi})
        res_b12 = ols_fit(f2p, {"logM_now": logM, "log(Mi/M)": dlogM})
        res_b12f = ols_fit(f2p, {"logM_now": logM, "log(Mi/M)": dlogM, "Rmax/Rhl": rmax})
        res_ve = ols_fit(f2p, {"log_vesc": logVesc})
        res_ve_rp = ols_fit(f2p, {"log_vesc": logVesc, "log_Rper": logRp})
        res_ve_dm = ols_fit(f2p, {"log_vesc": logVesc, "log(Mi/M)": dlogM})
        res_ve_mf = ols_fit(f2p, {"log_vesc": logVesc, "MF_slope": mf})
        res_m_rp_full = ols_fit(f2p, {"logM_now": logM, "log_Rper": logRp, "Rmax/Rhl": rmax, "FeH": feh})

        b1, b2 = res_b12["beta"][1], res_b12["beta"][2]
        cov = res_b12["cov"]
        diff = b2 - b1
        se_diff = math.sqrt(cov[2, 2] + cov[1, 1] - 2.0 * cov[1, 2])
        t_diff = diff / se_diff
        p_diff_2 = 2.0 * stats.t.sf(abs(t_diff), res_b12["dof"])
        p_diff_up = stats.t.sf(t_diff, res_b12["dof"])

        # Deterministic bootstrap 95% CI on b2/b1
        rng = np.random.default_rng(42)
        X12 = np.column_stack([np.ones(len(f2p)), logM, dlogM])
        ratios = []
        for _ in range(10000):
            idx = rng.integers(0, len(f2p), len(f2p))
            bi, _, _, _ = np.linalg.lstsq(X12[idx], f2p[idx], rcond=None)
            if bi[1] > 0.02:
                ratios.append(bi[2] / bi[1])
        ci_lo, ci_hi = np.percentile(ratios, [2.5, 97.5])

        bf1, bf2 = res_b12f["beta"][1], res_b12f["beta"][2]
        covf = res_b12f["cov"]
        se_df = math.sqrt(covf[2, 2] + covf[1, 1] - 2.0 * covf[1, 2])
        t_df = (bf2 - bf1) / se_df
        p_df = 2.0 * stats.t.sf(abs(t_df), res_b12f["dof"])

        rho_ve, p_ve = stats.spearmanr(logVesc, f2p)
        print(f"  OLS R^2 & BIC: logM_now ({res_m['r2']:.3f}, BIC={res_m['bic']:.1f}) | "
              f"logM_ini ({res_mi['r2']:.3f}, BIC={res_mi['bic']:.1f}) | "
              f"logM+log(Mi/M) ({res_b12['r2']:.3f}, BIC={res_b12['bic']:.1f}) | "
              f"log_vesc ALONE ({res_ve['r2']:.3f}, rho={rho_ve:+.3f}, p={p_ve:.3g}, BIC={res_ve['bic']:.1f})")
        print(f"  Slope ratio b2/b1 = {b2/b1:.3f} (b1={b1:+.4f}, b2={b2:+.4f}, 95% boot CI [{ci_lo:.3f}, {ci_hi:.3f}]) | "
              f"H0(b2=b1): t={t_diff:+.2f}, p_2sided={p_diff_2:.4g}, p_upper(b2>b1)={p_diff_up:.4g}")
        print(f"  With FoV control: b2/b1 = {bf2/bf1:.3f} (t={t_df:+.2f}, p_2sided={p_df:.4g})")
        print(f"  Full M_now+R_per+FoV+FeH: beta(R_per)={res_m_rp_full['beta'][2]:+.4f} (p={res_m_rp_full['p'][2]:.4g}), "
              f"beta(FeH)={res_m_rp_full['beta'][4]:+.4f} (p={res_m_rp_full['p'][4]:.4g})")
        print(f"  Controlling for log_vesc: beta(R_per)={res_ve_rp['beta'][2]:+.4f} (p={res_ve_rp['p'][2]:.4g}), "
              f"beta(log Mi/M)={res_ve_dm['beta'][2]:+.4f} (p={res_ve_dm['p'][2]:.4g}), "
              f"beta(MF_slope)={res_ve_mf['beta'][2]:+.4f} (p={res_ve_mf['p'][2]:.4g})")

        if tag.startswith("TYPE I"):
            assert p_rp_fov < 1e-3
            assert ci_hi < 1.0 and p_diff_2 < 0.005
            assert res_ve["r2"] > 0.56 and res_ve_rp["p"][2] > 0.5 and res_ve_dm["p"][2] > 0.5
            # Window [0.4e5, 1.0e5] matching 2607.00206 extended fbON survivors
            win = [d["f2P"] for d in sub if 0.4e5 <= d["Mass"] <= 1.0e5]
            print(f"  Type I f_2P in [0.4, 1.0]e5 Msun (N={len(win)}): "
                  f"min={min(win):.3f}, med={np.median(win):.3f}, max={max(win):.3f}; "
                  f"all 44 Type I > 0.85: {sum(f2p > 0.85)}/44 (max={f2p.max():.3f})")
            assert len(win) == 13 and sum(f2p > 0.85) == 0 and abs(np.median(win) - 0.556) < 0.005

    # ==========================================================================
    # PART 3: KING (W0=5) + GG23 ANALYTICAL REDUCTION & CHANNEL EXTENSION OF 2607.00206
    # ==========================================================================
    print("\n" + "=" * 94)
    print("PART 3: EXACT KING (W0=5) REDUCTION (168 MODELS) & 4-CHANNEL EXTENSION OF arXiv:2607.00206")
    print("=" * 94)
    u_grid, M_cum, x_t, x_h = solve_king_w0(5.0)
    F_king = lambda u: float(np.interp(u, u_grid, M_cum, left=0.0, right=1.0))
    print(f"King W0=5 exact profile: r_t/r_c={x_t:.4f}, r_h/r_c={x_h:.4f}, r_t/r_h={x_t/x_h:.4f}")
    q_ratios = {}
    for q in [1.0, 0.1, 0.05, 0.01]:
        ratio = optimize.brentq(lambda a: 0.75 * F_king(1.0 / a) + 0.25 * F_king(1.0 / (q * a)) - 0.5, 0.5, 5.0)
        q_ratios[q] = ratio
    print(f"Composite two-component (f_2P,0=0.25): r_h1/r_h = {q_ratios[0.05]:.4f} (for q<=0.10)")
    assert abs(q_ratios[0.05] - 1.3722) < 0.001

    # GG23 Eq. (1) integrated impulse on Della Croce+2026 fiducial tidal history
    t_arr = np.linspace(0.0, 12.0, 12001)
    lam_dc = 1e5 / (1.0 + (t_arr / 3.5) ** 10) + 4.26e3
    Om_dc = np.sqrt(lam_dc) / 1000.0
    I_p1 = float(np.trapezoid(Om_dc[t_arr <= 3.5] / 0.32, t_arr[t_arr <= 3.5]))
    I_p2 = float(np.trapezoid(Om_dc[t_arr > 3.5] / 0.32, t_arr[t_arr > 3.5]))
    I_tot = float(np.trapezoid(Om_dc / 0.32, t_arr))
    M0_min_mp = (2e5 * ((4.0 / 3.0) * 45.0 * 1000.0 * I_tot / 2e5) ** 1.5) / 0.55
    M0_min_mr = (2e5 * ((2.0 / 3.0) * 30.0 * 1000.0 * I_tot / 2e5) ** 1.5) / 0.55
    print(f"2607.00206 integrated tidal impulse: I_P1={I_p1:.3f}, I_P2={I_p2:.3f}, I_tot={I_tot:.3f} Gyr (at 0.32 Myr^-1)")
    print(f"GG23 Eq.(1) 12-Gyr M_0 threshold: MP BH-retained = {M0_min_mp/1e5:.2f}e5 Msun | MR/BH-weak = {M0_min_mr/1e5:.2f}e5 Msun")

    # Verify 2-mode Roche-filling criterion on all 168 MOCCA models
    lam0_dc = 1.0426e5
    total_correct = 0
    for bh_mode, M_wh, R_wh, M_mp, R_mp in [
        ("fbON",  5.0e5, 0.110, 10.0e5, 0.050),
        ("fbOFF", 5.0e5, 0.175, 10.0e5, 0.080),
    ]:
        sub = [r for r in dc_grid if r["bh_mode"] == bh_mode]
        corr = 0
        ext_surv_mp, ext_tot_mp, ext_surv_sp = 0, 0, 0
        lowm_surv = 0
        for r in sub:
            f_core = 1.0 if r["q"] == 1.0 else 0.25
            rh_core = r["rh"] if r["q"] == 1.0 else r["q"] * q_ratios[r["q"]] * r["rh"]
            rJ_tot = (G_PC_GYR * r["M0"] / lam0_dc) ** (1.0 / 3.0)
            rJ_core = (G_PC_GYR * f_core * r["M0"] / lam0_dc) ** (1.0 / 3.0)
            pred = ((r["M0"] >= M_wh) and (r["rh"] / rJ_tot <= R_wh)) or (
                (r["q"] < 1.0) and (r["M0"] >= M_mp) and (rh_core / rJ_core <= R_mp)
            )
            if pred == r["surv12"]:
                corr += 1
            if r["M0"] < 3.5e5 and r["surv12"]:
                lowm_surv += 1
            if r["rh"] >= 10.0:
                if r["q"] < 1.0:
                    ext_tot_mp += 1
                    if r["surv12"]:
                        ext_surv_mp += 1
                elif r["surv12"]:
                    ext_surv_sp += 1
        total_correct += corr
        rho_crit = 3.0 * lam0_dc / (8.0 * math.pi * G_PC_GYR * R_mp ** 3)
        print(f"  {bh_mode:<5}: {corr}/84 ({100*corr/84:.1f}%) match | rho_h2,crit={rho_crit:.2e} Msun/pc^3 | "
              f"M0=2.93e5 surv={lowm_surv}/28 | ext(rh>=10) SP={ext_surv_sp}/15, MP={ext_surv_mp}/{ext_tot_mp}")
        assert corr == 83 and lowm_surv == 0 and ext_surv_sp == 0
    assert total_correct == 166

    # Audit of the 42 surviving 12-Gyr hexagons from Fig. 1 of 2607.00206
    mp_on = sorted([h for h in dc_hex if h["pop_mode"] == "MP" and h["bh_mode"] == "fbON"], key=lambda z: z["M_final"])
    mp_off = sorted([h for h in dc_hex if h["pop_mode"] == "MP" and h["bh_mode"] == "fbOFF"], key=lambda z: z["M_final"])
    # The 7 extended fbON MP survivors (all from M0=1.17e6) fall in the tidally carved bottom cluster (<0.9e5 Msun)
    low_on = [h for h in mp_on if h["M_final"] < 0.9e5]
    print(f"  2607.00206 Fig.1 MP survivors: fbON N={len(mp_on)} (M_fin=[{mp_on[0]['M_final']/1e5:.3f}, {mp_on[-1]['M_final']/1e5:.3f}]e5, "
          f"med {np.median([h['M_final'] for h in mp_on])/1e5:.3f}e5) | "
          f"fbOFF N={len(mp_off)} (med {np.median([h['M_final'] for h in mp_off])/1e5:.3f}e5)")
    print(f"  Tidally carved fbON subset (M_fin<0.9e5, N={len(low_on)}): "
          f"M_fin=[{low_on[0]['M_final']/1e5:.3f}, {low_on[-1]['M_final']/1e5:.3f}]e5 Msun "
          f"(M_fin/1.17e6 = {100*low_on[0]['M_final']/1.17e6:.1f}% - {100*low_on[-1]['M_final']/1.17e6:.1f}%, "
          f"M0/M_fin = {1.17e6/low_on[-1]['M_final']:.1f} - {1.17e6/low_on[0]['M_final']:.1f}x)")

    # Extension of 2607.00206 across all 4 MW channel tidal histories
    print("\n4-Channel Extension of Della Croce+2026 Tidal Framework:")
    ch_tid = [
        ("In-situ MW (scaled A=1.83e5, R_G=2.0)", 1.83e5, 2.3,  2.0),
        ("In-situ MW (fixed  A=1.00e5, R_G=2.0)", 1.00e5, 2.3,  2.0),
        ("Accreted LKH (CARMA t_m=1.5, R_G=1.4)", 1.00e5, 1.5,  1.43),
        ("Accreted GSE (2607.00206 fiducial)",    1.00e5, 3.5,  6.0),
        ("Accreted GSE (empirical R_G=2.7)",      1.00e5, 3.5,  2.73),
        ("Outer Dwarf (K15 A=4.7e4, R_G=22.0)",   4.70e4, 1.4, 22.0),
        ("Outer Dwarf (weak A=1.0e4, t_m=0.5)",   1.00e4, 0.5, 22.0),
    ]
    for lbl, Av, tmv, Rgv in ch_tid:
        Bv = B_of_R(Rgv)
        lam_t = Av / (1.0 + (t_arr / tmv) ** 10) + Bv
        It = float(np.trapezoid(np.sqrt(lam_t) / 1000.0 / 0.32, t_arr))
        m_mp = (2e5 * ((4.0 / 3.0) * 45.0 * 1000.0 * It / 2e5) ** 1.5) / 0.55
        m_mr = (2e5 * ((2.0 / 3.0) * 30.0 * 1000.0 * It / 2e5) ** 1.5) / 0.55
        lam0v = Av + Bv
        rho_c = 3.0 * lam0v / (8.0 * math.pi * G_PC_GYR * 0.050 ** 3)
        rh_sp = 0.090 * (G_PC_GYR * 1.17e6 / lam0v) ** (1.0 / 3.0)
        rh_05 = 0.050 * (G_PC_GYR * 0.25 * 1.17e6 / lam0v) ** (1.0 / 3.0) / (0.05 * q_ratios[0.05])
        print(f"  {lbl:<39}: I_tid={It:6.3f} | M0_min(MP)={m_mp/1e5:5.2f}e5, (MR)={m_mr/1e5:4.2f}e5 | "
              f"rho_c={rho_c:.2e} | rh_max(SP)={rh_sp:4.2f}pc, (q=.05)={rh_05:5.2f}pc")

    # ==========================================================================
    # PART 4: BH-HEATING AUDIT & TWO-PHASE BIRTH-TO-SURVIVING TRANSFER MATRIX
    # ==========================================================================
    print("\n" + "=" * 94)
    print("PART 4: ROSTAMI-SHIRAZI+2025 BH HEATING & TWO-PHASE KRUIJSSEN+CLAEYSSENS TRANSFER MATRIX")
    print("=" * 94)
    matched_m25 = [g for g, d in mw.items() if classify_m25_carma(d) is not None and not np.isnan(d["R_per"])]
    for mode_lbl, z_dep in [("GG23 Uniform Skiing (BH-weak)", False),
                            ("GG23 Z-dep BH Heating ([Fe/H]<-1.0 Jumping)", True)]:
        ch_m0 = {}
        for g in matched_m25:
            d = mw[g]
            c = classify_m25_carma(d)
            rgeff = d["R_apo"] * (1.0 - d["ecc"])
            feh = d["FeH"] if not np.isnan(d["FeH"]) else (-0.8 if c == "In-situ" else -1.5)
            m0 = invert_gg23_M0(d["Mass"], rgeff, T_Gyr=10.0, metal_poor=(feh < -1.0 if z_dep else False))
            ch_m0[c] = ch_m0.get(c, 0.0) + m0
        tot_m0 = sum(ch_m0.values())
        print(f"  [{mode_lbl}] Total M_0={tot_m0/1e8:.3f}e8 Msun | "
              + " | ".join(f"{k}:{100*ch_m0[k]/tot_m0:.1f}%"
                           for k in ["In-situ", "Accreted_LKH", "Accreted_GSE_Seq", "Accreted_Outer", "Stripped_NSC_firm"]))
        assert 100.0 * ch_m0["In-situ"] / tot_m0 > 55.0

    # MR vs MP in-situ BH boost check
    for lbl, pred in [
        ("In-situ MR ([Fe/H]>=-1.0)", lambda d: classify_m25_carma(d) == "In-situ" and (d["FeH"] if not np.isnan(d["FeH"]) else -0.8) >= -1.0),
        ("In-situ MP ([Fe/H]<-1.0)",  lambda d: classify_m25_carma(d) == "In-situ" and (d["FeH"] if not np.isnan(d["FeH"]) else -0.8) < -1.0),
        ("Accreted LKH",              lambda d: classify_m25_carma(d) == "Accreted_LKH"),
        ("Accreted GSE/Seq",          lambda d: classify_m25_carma(d) == "Accreted_GSE_Seq"),
        ("Accreted Outer",            lambda d: classify_m25_carma(d) == "Accreted_Outer"),
    ]:
        gs = [g for g in matched_m25 if pred(mw[g])]
        m_sk = sum(invert_gg23_M0(mw[g]["Mass"], mw[g]["R_apo"] * (1.0 - mw[g]["ecc"]), 10.0, False) for g in gs)
        m_z = sum(invert_gg23_M0(mw[g]["Mass"], mw[g]["R_apo"] * (1.0 - mw[g]["ecc"]), 10.0,
                                 (mw[g]["FeH"] if not np.isnan(mw[g]["FeH"]) else -0.8) < -1.0) for g in gs)
        print(f"    BH boost {lbl:<26} (N={len(gs):2d}): {m_z/m_sk:.2f}x ({m_sk/1e7:.2f}e7 -> {m_z/1e7:.2f}e7 Msun)")

    # End-to-end Kruijssen (2015) + Claeyssens+2026 transfer matrix
    M_grid = np.geomspace(1e3, 3e7, 400)
    ch_k15 = {
        "In-situ":          (3.21, 3.95, 2.3,  2.53, 6.00),
        "Accreted_LKH":     (1.75, 4.01, 1.5,  5.96, 5.70),
        "Accreted_GSE_Seq": (1.75, 4.01, 3.5, 10.74, 5.70),
        "Accreted_Outer":   (0.82, 4.10, 1.4, 69.59, 5.80),
    }
    evolved_k15 = {c: k15_evolve(M_grid, rho, fs, td, t5, 12.0 - td)
                   for c, (rho, fs, td, t5, _) in ch_k15.items()}

    print("\nKruijssen (2015) + Claeyssens+2026 Birth-Epoch Transfer Matrix (M25+CARMA26):")
    for beta_val in [-2.00, -1.89, -1.76]:
        tr = {c: channel_transfer(M_grid, evolved_k15[c][0], evolved_k15[c][1], beta_val, 10.0 ** ch_k15[c][4])
              for c in ch_k15}
        groups = {}
        for g, d in mw.items():
            c = classify_m25_carma(d)
            if c is not None:
                groups.setdefault(c, []).append(g)
        mb_hyb4, mb_hyb5, mb_pure, nb4, nb5 = {}, {}, {}, {}, {}
        for c, gs in groups.items():
            mn = sum(mw[g]["Mass"] for g in gs)
            mi = sum(10.0 ** mw[g]["log_Mini"] for g in gs)
            if c.startswith("Stripped_NSC"):
                mb_hyb4[c] = mi
                mb_hyb5[c] = mi
                mb_pure[c] = mi
                nb4[c] = len(gs)
                nb5[c] = len(gs)
            else:
                mb_hyb4[c] = mi * tr[c]["M_b_over_Mp1"]
                mb_hyb5[c] = mi * tr[c]["M_b5_over_Mp1"]
                mb_pure[c] = mn * tr[c]["M_b_over_Ms"]
                nb4[c] = len(gs) / tr[c]["fN_tot"]
                nb5[c] = len(gs) / tr[c]["fN_tot_gt1e5"]
        th4, th5, tpu = sum(mb_hyb4.values()), sum(mb_hyb5.values()), sum(mb_pure.values())
        tn4, tn5 = sum(nb4.values()), sum(nb5.values())
        print(f"  [beta={beta_val:.2f}] Tot M_birth: Hyb(>1e4)={th4/1e9:.2f}e9, Hyb(>1e5)={th5/1e9:.2f}e9, "
              f"PureK15={tpu/1e9:.2f}e9 | N_birth(>1e4)={tn4:.0f}, (>1e5)={tn5:.0f}")
        for c in ["In-situ", "Accreted_LKH", "Accreted_GSE_Seq", "Accreted_Outer", "Stripped_NSC_firm", "Stripped_NSC_poss"]:
            fmp1 = f"{100*tr[c]['fM_P1']:5.2f}%" if c in tr else " 100%*"
            fmt = f"{100*tr[c]['fM_tot']:5.2f}%" if c in tr else "  50%*"
            print(f"    {c:<18}: fM_P1={fmp1} fM_tot={fmt} | "
                  f"Hyb(>1e4)={100*mb_hyb4[c]/th4:5.1f}% Hyb(>1e5)={100*mb_hyb5[c]/th5:5.1f}% "
                  f"PureK15={100*mb_pure[c]/tpu:5.1f}% | N_b(>1e4)={100*nb4[c]/tn4:5.2f}% N_b(>1e5)={100*nb5[c]/tn5:5.2f}%")
        if abs(beta_val - (-1.89)) < 1e-6:
            assert 69.0 < 100.0 * mb_hyb4["In-situ"] / th4 < 73.0
            assert 68.0 < 100.0 * mb_pure["In-situ"] / tpu < 72.0

    # 4-catalog systematic envelope for Hybrid birth mass at beta = -1.89
    tr89 = {c: channel_transfer(M_grid, evolved_k15[c][0], evolved_k15[c][1], -1.89, 10.0 ** ch_k15[c][4])
            for c in ch_k15}
    print("\n4-Catalog Birth-Epoch Systematic Envelope (Hybrid, beta=-1.89):")
    in_b4_list, in_b5_list = [], []
    for title, fn in schemes:
        mb4 = {"In-situ": 0.0, "Accreted_Reg": 0.0, "Stripped_NSC": 0.0}
        mb5 = {"In-situ": 0.0, "Accreted_Reg": 0.0, "Stripped_NSC": 0.0}
        for g, d in mw.items():
            c = fn(d)
            if c is None:
                continue
            mi = 10.0 ** d["log_Mini"]
            if c == "In-situ":
                mb4["In-situ"] += mi * tr89["In-situ"]["M_b_over_Mp1"]
                mb5["In-situ"] += mi * tr89["In-situ"]["M_b5_over_Mp1"]
            elif c.startswith("Stripped_NSC"):
                mb4["Stripped_NSC"] += mi
                mb5["Stripped_NSC"] += mi
            else:
                subc = c if c in tr89 else (classify_m25_carma(d) or "Accreted_GSE_Seq")
                tru = tr89.get(subc, tr89["Accreted_GSE_Seq"])
                mb4["Accreted_Reg"] += mi * tru["M_b_over_Mp1"]
                mb5["Accreted_Reg"] += mi * tru["M_b5_over_Mp1"]
        t4, t5 = sum(mb4.values()), sum(mb5.values())
        in_b4_list.append(100.0 * mb4["In-situ"] / t4)
        in_b5_list.append(100.0 * mb5["In-situ"] / t5)
        print(f"  {title:<18}: In-situ {100*mb4['In-situ']/t4:5.1f}% (>1e4) / {100*mb5['In-situ']/t5:5.1f}% (>1e5) | "
              f"Acc-Reg {100*mb4['Accreted_Reg']/t4:5.1f}% / {100*mb5['Accreted_Reg']/t5:5.1f}% | "
              f"NSC {100*mb4['Stripped_NSC']/t4:4.2f}% / {100*mb5['Stripped_NSC']/t5:4.2f}%")
    assert min(in_b4_list) > 70.0 and max(in_b4_list) < 85.0

    # ==========================================================================
    # PART 5: STRIPPED NSC COSMOLOGICAL SCALING & EDGE/LYRA DM-HALO GCD CENSUS
    # ==========================================================================
    print("\n" + "=" * 94)
    print("PART 5: STRIPPED NSC HOST-HALO SCALING (10^11.5-10^15 Msun) & EDGE/LYRA GCD AUDIT")
    print("=" * 94)
    fN6_mw, fM6_mw, meanM_mw = evolved_schechter_stats(1e6, 1.0e6, 2.0e5)
    print(f"Evolved Schechter MW calibration (Mc=1e6, Delta=2e5): "
          f"<M_GC>={meanM_mw/1e5:.2f}e5 (obs 2.26e5), f_N(>1e6)={100*fN6_mw:.2f}% (obs normal 2.44%)")
    assert abs(meanM_mw / 1e5 - 2.27) < 0.05

    def seg_mass(M1, M2, N1, N2):
        a = math.log(N1 / N2) / math.log(M2 / M1)
        return (a / (1.0 - a)) * N1 * M1 * ((M2 / M1) ** (1.0 - a) - 1.0)

    print(f"  {'logM_vir':>8} {'Mc/1e6':>6} | {'N_NSC>1e5':>9} {'fN_GC':>6} {'fM_GC(5-7)':>10} | "
          f"{'fN(>1e6)':>8} {'fN(>2e6)':>8} {'fN(>5e6)':>8}")
    for lm, mc in [(11.5, 0.7e6), (12.0, 1.0e6), (12.11, 1.0e6), (12.5, 1.3e6),
                   (13.0, 1.7e6), (13.5, 2.2e6), (14.0, 2.7e6), (14.5, 3.0e6), (15.0, 3.0e6)]:
        Mvir = 10.0 ** lm
        x = Mvir / 1e13
        n5, n6, n7, n8 = 10.0 * x ** 0.91, 6.3 * x ** 0.89, 2.0 * x ** 0.87, 0.27 * x ** 0.95
        m_gc_nsc = seg_mass(1e5, 1e6, n5, n6) + seg_mass(1e6, 1e7, n6, n7)
        M_gc_tot = 2.9e-5 * Mvir
        fN6, _, mM = evolved_schechter_stats(1e6, mc)
        fN26, _, _ = evolved_schechter_stats(2e6, mc)
        fN56, _, _ = evolved_schechter_stats(5e6, mc)
        N_norm_tot = M_gc_tot / mM
        a67 = math.log(n6 / n7) / math.log(10.0)
        n26 = n6 * (2.0 ** (-a67))
        n56 = n6 * (5.0 ** (-a67))
        print(f"  {lm:8.2f} {mc/1e6:6.2f} | {n5:9.2f} {100*(n5-n7)/N_norm_tot:5.2f}% {100*m_gc_nsc/M_gc_tot:9.1f}% | "
              f"{100*n6/(n6+N_norm_tot*fN6):7.1f}% {100*n26/(n26+N_norm_tot*fN26):7.1f}% {100*n56/(n56+N_norm_tot*fN56):7.1f}%")

    # EDGE (Taylor+2025) & LYRA (Gutcke 2024) GCD audit on MW catalog
    harris_valid = [d for d in mw.values() if not np.isnan(d["FeH"])]
    below_275 = [d for d in harris_valid if d["FeH"] < -2.75]
    below_240 = [d for d in harris_valid if d["FeH"] < -2.40]
    min_feh = min(d["FeH"] for d in harris_valid)
    low_m_2e4 = [d for d in mw.values() if d["Mass"] < 2e4]
    low_m_3e4 = [d for d in mw.values() if d["Mass"] <= max(g["Mstar"] for g in edge_gcds)]
    harris_mv_valid = [d for d in mw.values() if not np.isnan(d["FeH"]) and not np.isnan(d["M_V"])]
    edge_dmfree_box = [d for d in harris_mv_valid if d["M_V"] >= -7.0 and d["FeH"] <= -1.5]
    totM_mv = sum(d["Mass"] for d in harris_mv_valid)
    print(f"\nEDGE 2025 GCD Table (N={len(edge_gcds)}): M_star=[{min(g['Mstar'] for g in edge_gcds):.2e}, "
          f"{max(g['Mstar'] for g in edge_gcds):.2e}] Msun, [Fe/H]=[{min(g['FeH'] for g in edge_gcds):.1f}, "
          f"{max(g['FeH'] for g in edge_gcds):.1f}], R_1/2=[{min(g['R12_pc'] for g in edge_gcds):.1f}, "
          f"{max(g['R12_pc'] for g in edge_gcds):.1f}] pc")
    print(f"MW Harris+Baumgardt audit (N={len(harris_valid)} with [Fe/H]): "
          f"min [Fe/H]={min_feh:+.2f}, count([Fe/H]<-2.75)={len(below_275)}, count([Fe/H]<-2.40)={len(below_240)}")
    print(f"MW ultra-low-mass GCs: M<2e4 N={len(low_m_2e4)} ({100*sum(d['Mass'] for d in low_m_2e4)/tot_all['M_now']:.3f}% M_now); "
          f"M<=3.02e4 N={len(low_m_3e4)} ({100*sum(d['Mass'] for d in low_m_3e4)/tot_all['M_now']:.3f}% M_now)")
    print(f"EDGE DM-free dwarf-GC box (-7<=M_V, [Fe/H]<=-1.5): N={len(edge_dmfree_box)}/{len(harris_mv_valid)} "
          f"({100*len(edge_dmfree_box)/len(harris_mv_valid):.1f}% N, "
          f"{100*sum(d['Mass'] for d in edge_dmfree_box)/totM_mv:.1f}% M_now)")
    assert len(below_275) == 0 and len(below_240) == 0 and abs(min_feh - (-2.37)) < 1e-6

    print("\n" + "=" * 94)
    print(f"ALL PC-000839 VERIFICATION CHECKS PASSED in {time.time() - t0:.2f} s.")
    print("=" * 94)


if __name__ == "__main__":
    main()
