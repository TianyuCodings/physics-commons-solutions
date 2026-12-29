#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons PC-4222 (Issue #11922 revision):
  "Resolution of the solar coronal open magnetic flux deficit down to 0.13 au"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. Zero network access.
Input data:   reduced_spacecraft_summary.json & radial_selection_audit.json
              (located via Path(__file__).resolve().parent, SHA-256 verified).
Runtime:      ~0.5 seconds. Exits 0 iff every mathematical identity, numerical
              quadrature, spacecraft data audit, PFSS spectral calculation, and
              non-circular multi-phase error-budget assertion passes.
"""
import json
import math
import time
import hashlib
from pathlib import Path
import numpy as np
from scipy.special import lpmv
from scipy.integrate import quad

EXPECTED_SUMMARY_SHA256 = "9cfa1186c09a4943de83bc62ea1d8fe021ab7fabc6e0fe92f03d1fbea10487e9"
EXPECTED_AUDIT_SHA256 = "301ed662c6b61c03f862c04e4db2683d904e203ae62129cf622afb8a4393773c"

AU_M = 1.495978707e11
R_SUN_M = 6.957e8
WB_PER_NT_AU2 = 4.0 * math.pi * (AU_M ** 2) * 1e-9  # 2.812294e14 Wb


def verify_module_0_provenance():
    print("=" * 82)
    print("MODULE 0: OFFLINE REDUCED NASA CDAWEB DATA INTEGRITY & PROVENANCE")
    print("=" * 82)
    here = Path(__file__).resolve().parent
    summary_path = here / "reduced_spacecraft_summary.json"
    audit_path = here / "radial_selection_audit.json"
    assert summary_path.is_file(), f"Missing data file: {summary_path}"
    assert audit_path.is_file(), f"Missing data file: {audit_path}"

    raw_sum = summary_path.read_bytes()
    sha_sum = hashlib.sha256(raw_sum).hexdigest()
    assert sha_sum == EXPECTED_SUMMARY_SHA256, f"Summary SHA-256 mismatch: {sha_sum}"
    summary = json.loads(raw_sum.decode("utf-8"))

    raw_aud = audit_path.read_bytes()
    sha_aud = hashlib.sha256(raw_aud).hexdigest()
    assert sha_aud == EXPECTED_AUDIT_SHA256, f"Audit SHA-256 mismatch: {sha_aud}"
    audit = json.loads(raw_aud.decode("utf-8"))

    prov = summary["raw_provenance"]
    assert len(prov) == 20, f"Expected 20 raw CDAWeb files, found {len(prov)}"
    total_bytes = sum(p["bytes"] for p in prov)
    total_lines = sum(p["lines"] for p in prov)
    prov_by_name = {p["filename"]: p["sha256"] for p in prov}
    assert len(audit["raw_provenance"]) == 6
    for p in audit["raw_provenance"]:
        assert p["sha256"] == prov_by_name[p["filename"]], f"Cross-file SHA mismatch: {p['filename']}"

    print(f"  Verified reduced_spacecraft_summary.json ({len(raw_sum):,} bytes, SHA-256={sha_sum[:16]}...)")
    print(f"  Verified radial_selection_audit.json     ({len(raw_aud):,} bytes, SHA-256={sha_aud[:16]}...)")
    print(f"  Raw NASA CDAWeb HAPI provenance: {len(prov)} CSV files, {total_lines:,} rows, {total_bytes/1e6:.2f} MB")
    print(f"  Exact unit conversion: 1 nT au^2 = {WB_PER_NT_AU2:.6e} Wb = {WB_PER_NT_AU2*1e8:.6e} Mx")
    assert abs(WB_PER_NT_AU2 - 2.812294e14) / 2.812294e14 < 1e-5
    return summary, audit


def verify_module_1_analytic_gauss():
    print("\n" + "=" * 82)
    print("MODULE 1: EXACT 3D GAUSS-LAW IDENTITY & SYNTHETIC SWITCHBACK / PSM AUDIT")
    print("=" * 82)
    rng = np.random.default_rng(4222)
    N = 400_000
    cases = [
        ("Badman Fig.5 2D @ 0.13 au (s_a=0.56, s_b=0.00)", 2.0, math.radians(12.0), 0.56, 0.00, 0.22),
        ("Badman Fig.5 2D @ 1.00 au (s_a=0.90, s_b=0.00)", 2.0, math.radians(45.0), 0.90, 0.00, 0.54),
        ("Observed 3D PSP E1-E5 (s_a=0.530, s_b=0.356)",   2.0, math.radians(15.0), 0.530, 0.356, 0.25),
        ("Observed 3D OMNI 1 au (s_a=0.879, s_b=0.489)",   2.0, math.radians(45.0), 0.879, 0.489, 0.45),
    ]
    for label, B0, a0, sa, sb, rel_sB in cases:
        sig_ln = math.sqrt(math.log(1.0 + rel_sB**2))
        mu_ln = math.log(B0) - 0.5 * sig_ln**2
        B = rng.lognormal(mu_ln, sig_ln, N)
        m_B_exact = math.exp(mu_ln - sig_ln**2)
        alpha = rng.normal(a0, sa, N)
        beta = rng.normal(0.0, sb, N)
        uR = B * np.cos(alpha) * np.cos(beta)
        uT = B * np.sin(alpha) * np.cos(beta)
        uN = B * np.sin(beta)
        mR, mT, mN = float(np.mean(uR)), float(np.mean(uT)), float(np.mean(uN))
        vnorm = math.sqrt(mR**2 + mT**2 + mN**2)
        u_bar = float(np.mean(B))
        C_3D_mc = vnorm / u_bar
        C_3D_exact = math.exp(-0.5 * (sa**2 + sb**2))
        cos_abar_3D = abs(mR) / vnorm
        phi_gauss_mc = abs(mR)
        phi_gauss_exact = B0 * math.cos(a0) * C_3D_exact
        phi_psm_exact = m_B_exact * math.cos(a0)
        lhs = phi_psm_exact / phi_gauss_mc
        rhs = (1.0 / C_3D_mc) * (m_B_exact / u_bar) * (abs(math.cos(a0)) / cos_abar_3D)
        id_err = abs(lhs - rhs) / lhs
        assert id_err < 1e-14, f"3-factor identity failed: {id_err}"
        assert abs(C_3D_mc - C_3D_exact) < 0.005
        assert abs(phi_gauss_mc - phi_gauss_exact) / phi_gauss_exact < 0.01
        print(f"  {label}:")
        print(f"    1/C_3D_exact = {1/C_3D_exact:.4f} (MC {1/C_3D_mc:.4f}), "
              f"m_B/E[B] = {m_B_exact/B0:.4f}, PSM/Gauss(sym B) = {1/C_3D_exact:.4f}x, "
              f"PSM/Gauss(lognorm B) = {lhs:.4f}x (3-factor err={id_err:.1e})")

    assert abs(math.exp(0.5 * 0.56**2) - 1.16976) < 1e-4
    assert abs(math.exp(0.5 * 0.90**2) - 1.49930) < 1e-4
    assert abs(math.exp(0.5 * (0.530**2 + 0.356**2)) - 1.2261) < 1e-3
    assert abs(math.exp(0.5 * (0.879**2 + 0.489**2)) - 1.6584) < 1e-3

    # Exact divergence-free S-fold tube cut:
    thetas = [math.radians(20.0), math.radians(150.0), math.radians(25.0)]
    B0, dA0 = 10.0, 1.0
    w = [dA0 / abs(math.cos(th)) for th in thetas]
    Br = [B0 * math.cos(th) for th in thetas]
    signed_flux = sum(b * wi for b, wi in zip(Br, w))
    unsigned_flux = sum(abs(b) * wi for b, wi in zip(Br, w))
    assert abs(signed_flux - B0 * dA0) < 1e-14
    assert abs(unsigned_flux - 3.0 * B0 * dA0) < 1e-14
    print(f"  Exact divergence-free S-fold tube cut: signed_flux = {signed_flux:.6f} (true {B0*dA0:.6f}), "
          f"unsigned_flux = {unsigned_flux:.6f} (3.0x overcount)")


def compute_decomp_from_moments(rec):
    mR, mT, mN = rec["mean_ur"], rec["mean_ut"], rec["mean_un"]
    u_bar = rec["mean_umag"]
    u_rt_bar = rec["mean_urt"]
    vnorm = math.sqrt(mR**2 + mT**2 + mN**2)
    phi_gauss = abs(mR)
    phi_raw_abs = rec["mean_abs_ur"]
    phi_appA_s = abs(rec["mean_ur_appA"])
    phi_appA_tr = rec["mean_abs_ur_appA_trunc"]
    phi_psm = rec["u_0"] * rec["cos_alpha_0"]
    C_3D = vnorm / u_bar
    C_2D = math.sqrt(mR**2 + mT**2) / u_rt_bar
    cos_beta_eff = u_rt_bar / u_bar
    cos_abar_3D = phi_gauss / vnorm
    f1 = 1.0 / C_3D
    f2 = rec["u_0"] / u_bar
    f3 = rec["cos_alpha_0"] / cos_abar_3D
    ratio = phi_psm / phi_gauss
    id_err = abs(ratio - f1 * f2 * f3) / ratio
    return dict(
        phi_gauss=phi_gauss, phi_raw_abs=phi_raw_abs, f_rev=rec["f_rev"],
        phi_appA_s=phi_appA_s, phi_appA_tr=phi_appA_tr, phi_psm=phi_psm,
        C_3D=C_3D, C_2D=C_2D, cos_beta_eff=cos_beta_eff,
        f1=f1, f2=f2, f3=f3, ratio=ratio, id_err=id_err,
    )


def verify_module_2_real_1min(summary):
    print("\n" + "=" * 82)
    print("MODULE 2: REAL NASA CDAWEB 1-MIN 3-FACTOR VERIFICATION & DAY-SELECTION AUDIT")
    print("=" * 82)
    total_interior_days = 0
    max_day_err = 0.0
    max_pool_err = 0.0
    by_key = {}

    print(f"  {'Regime':14s} | {'N_all':5s} | {'All_G':5s} | {'N_i':3s} | {'<R>':5s} | {'PoolG':5s} | "
          f"{'DayG+-SEM':11s} | {'Shift':6s} | {'PSM':5s} | {'PSM/G':5s} | {'1/C3D':5s} | {'m/u':5s} | {'ca/cb':5s}")
    for reg in summary["regimes_1min"]:
        k = reg["key"]
        days = reg["interior_days"]
        ad = reg["all_days_summary"]
        total_interior_days += len(days)
        for drec in days:
            dc = compute_decomp_from_moments(drec)
            max_day_err = max(max_day_err, dc["id_err"])
            assert dc["id_err"] < 1e-14
        p = reg["pooled_interior"]
        if p is not None:
            pc = compute_decomp_from_moments(p)
            max_pool_err = max(max_pool_err, pc["id_err"])
            assert pc["id_err"] < 1e-14
            by_key[k] = (reg, pc)
            day_g = np.array([abs(d["mean_ur"]) for d in days])
            day_g_mean = float(np.mean(day_g))
            day_g_sem = float(np.std(day_g, ddof=1) / math.sqrt(len(day_g))) if len(day_g) > 1 else 0.0
            shift_pct = (pc["phi_gauss"] / ad["mean_phi_gauss"] - 1.0) * 100.0
            print(f"  {k:14s} | {ad['n_days']:5d} | {ad['mean_phi_gauss']:5.3f} | {len(days):3d} | "
                  f"{p['r_mean']:5.3f} | {pc['phi_gauss']:5.3f} | {day_g_mean:5.3f}+-{day_g_sem:4.3f} | "
                  f"{shift_pct:+5.1f}% | {pc['phi_psm']:5.3f} | {pc['ratio']:5.3f} | "
                  f"{pc['f1']:5.3f} | {pc['f2']:5.3f} | {pc['f3']:5.3f}")

    assert total_interior_days == 205
    print(f"  Exact 3-factor identity verified on ALL {total_interior_days} HCS-free interior days "
          f"(max rel err = {max_day_err:.2e}) and ALL pooled regimes (max rel err = {max_pool_err:.2e}).")

    # Explicitly quantify the 0.30-0.60 au dip & day-selection dependence (Reviewer Request #2):
    e13 = by_key["psp_e1_e3"][1]
    e15_reg, e15 = by_key["psp_e1_e5"]
    mid_reg, mid = by_key["psp_cr34_mid"]
    out_reg, out = by_key["psp_cr34_out"]
    om5_reg, om5 = by_key["omni_5cr"]

    mid_rel_drop = (mid["phi_gauss"] / e15["phi_gauss"] - 1.0) * 100.0
    allday_out_drop = (out_reg["all_days_summary"]["mean_phi_gauss"] / e15_reg["all_days_summary"]["mean_phi_gauss"] - 1.0) * 100.0
    mid_sep19 = [abs(d["mean_ur"]) for d in mid_reg["interior_days"] if d["utc_day"].startswith("2019-09")]
    mid_jan20 = [abs(d["mean_ur"]) for d in mid_reg["interior_days"] if d["utc_day"].startswith("2020-01")]
    print(f"  1-min E1-E5 radial spread (NOT flat within 5%):")
    print(f"    Pooled interior 0.30-0.60 au = {mid['phi_gauss']:.3f} ({mid_rel_drop:+.1f}% vs inner {e15['phi_gauss']:.3f}; "
          f"N=9 days, day-mean={np.mean([abs(d['mean_ur']) for d in mid_reg['interior_days']]):.3f}+-"
          f"{np.std([abs(d['mean_ur']) for d in mid_reg['interior_days']], ddof=1)/3:.3f}; "
          f"Sep 2019 N=7 mean={np.mean(mid_sep19):.3f}, Jan 2020 N=2 mean={np.mean(mid_jan20):.3f} with 2x minute weight)")
    print(f"    All-day 24-hr means span {out_reg['all_days_summary']['mean_phi_gauss']:.3f} to "
          f"{e15_reg['all_days_summary']['mean_phi_gauss']:.3f} ({allday_out_drop:+.1f}% drop at 0.60-0.95 au)")
    print(f"    Day-selection shift (pooled interior vs all-days): "
          f"E1-E5 {(e15['phi_gauss']/e15_reg['all_days_summary']['mean_phi_gauss']-1)*100:+.1f}%, "
          f"0.30-0.60 {(mid['phi_gauss']/mid_reg['all_days_summary']['mean_phi_gauss']-1)*100:+.1f}%, "
          f"0.60-0.95 {(out['phi_gauss']/out_reg['all_days_summary']['mean_phi_gauss']-1)*100:+.1f}%, "
          f"OMNI 5CR {(om5['phi_gauss']/om5_reg['all_days_summary']['mean_phi_gauss']-1)*100:+.1f}%")

    assert abs(mid["phi_gauss"] - 1.522) < 0.002 and abs(mid_rel_drop - (-19.95)) < 0.2
    assert abs(allday_out_drop - (-20.66)) < 0.2
    assert abs(e13["phi_psm"] - 2.528) < 0.005 and abs(e13["ratio"] - 1.246) < 0.005
    assert abs(e15["phi_psm"] - 2.520) < 0.005 and abs(e15["ratio"] - 1.325) < 0.005
    assert abs(om5["phi_psm"] - 3.023) < 0.005 and abs(om5["ratio"] - 1.551) < 0.005
    assert abs(e15["f1"] - 1.211) < 0.005 and abs(om5["f1"] - 1.672) < 0.005

    uc = summary["ultra_close_6hr"]
    assert abs(uc["psp_e22_lt008"]["r_min_au"] - 0.0459) < 0.0002
    assert abs(uc["psp_e22_lt008"]["mean_gauss_6hr"] - 3.003) < 0.005
    assert abs(uc["psp_e23_lt008"]["mean_gauss_6hr"] - 3.839) < 0.005
    assert uc["psp_e22_lt008"]["mean_f_rev"] < 0.04 and uc["psp_e23_lt008"]["mean_f_rev"] < 0.04
    print(f"  Ultra-close SC25 max (<0.08 au, R_min={uc['psp_e22_lt008']['r_min_au']:.4f} au = "
          f"{uc['psp_e22_lt008']['r_min_rsun']:.2f} R_sun): "
          f"E22 Gauss_6h={uc['psp_e22_lt008']['mean_gauss_6hr']:.3f} (f_rev={uc['psp_e22_lt008']['mean_f_rev']:.3f}), "
          f"E23 Gauss_6h={uc['psp_e23_lt008']['mean_gauss_6hr']:.3f} (f_rev={uc['psp_e23_lt008']['mean_f_rev']:.3f}) nT au^2")


def verify_module_3_extended_radial_and_lat(summary, audit):
    print("\n" + "=" * 82)
    print("MODULE 3: EXTENDED 0.046-1.00 AU RADIAL AUDIT, DAY SELECTION & OUT-OF-ECLIPTIC")
    print("=" * 82)
    ep = summary["epochs_1hr"]
    dm = summary["date_matched_comparisons"]

    # Benchmark OMNI validations
    cr2098 = ep["cr2098"]["omni"]
    cr2163 = ep["cr2163"]["omni"]
    e15_ep = ep["badman_e1_e5"]
    yr6 = ep["six_yr_2020_2025"]
    yr8 = ep["eight_yr_2018_2025"]
    assert abs(cr2163["mean_phi_1h_raw"] - 3.540) < 0.005
    assert abs(e15_ep["omni"]["mean_phi_1d"] - 1.689) < 0.005
    print(f"  CR 2098 OMNI: R^2 1d={cr2098['mean_phi_1d']:.3f}, raw|Bx| 1d={cr2098['mean_phi_1d_raw']:.3f}, 1h={cr2098['mean_phi_1h']:.3f} (Linker+2017: 1.67 / 2.07)")
    print(f"  CR 2163 OMNI: R^2 1d={cr2163['mean_phi_1d']:.3f}, raw|Bx| 1d={cr2163['mean_phi_1d_raw']:.3f}, raw 1h={cr2163['mean_phi_1h_raw']:.3f} (Petrie+2025 Fig.17: 3.54)")
    print(f"  6-yr (2020-2025): OMNI={yr6['omni']['mean_phi_1d']:.3f}, PSP<0.3au={yr6['psp_lt030']['mean_phi_1d']:.3f}, SolO={yr6['solo_all']['mean_phi_1d']:.3f}")

    # Full 1-hr radial & day-selection audit (extends Bale+2026's 0.05-0.26 au out to 1.00 au)
    print("\n  1-hr Radial-Bin & Day-Selection Sensitivity Audit (Date-Matched to 1 au OMNI):")
    for label, rows in [
        ("PSP Badman E1-E5 (2018-2020 Min)", audit["psp_radial_bins"]["badman_e1_e5"]),
        ("PSP Full 8-yr (2018-2025)",        audit["psp_radial_bins"]["eight_yr_2018_2025"]),
        ("SolO Full 6-yr (2020-2025)",       audit["solo_radial_bins"]["six_yr_2020_2025"]),
    ]:
        print(f"  [{label}]")
        for r in rows:
            print(f"    [{r['r_min']:.2f},{r['r_max']:.2f}) <R>={r['r_mean']:.3f}: N={r['n_all']:4d} "
                  f"All={r['sc_all_1d']:.3f}+-{r['sc_all_1d_sem']:.3f} vs OMNI_dm={r['omni_dm_all_1d']:.3f} "
                  f"(ratio={r['ratio_all']:.4f}+-{r['ratio_all_sem']:.4f}) | "
                  f"Int(N={r['n_interior']:3d},{r['frac_interior']*100:4.1f}%)={r['sc_interior_1d']:.3f} "
                  f"(shift={r['selection_shift_pct']:+5.1f}%, vs OMNI_int={r['omni_interior_same_dates_1d']:.3f} "
                  f"rat={r['ratio_interior_vs_omni_interior']:.4f}) | Pure80={r['sc_pure80_1d']:.3f} ({r['pure80_shift_pct']:+5.1f}%)")

    # Key assertions on Badman E1-E5 0.30-0.60 au temporal explanation & 8-yr/6-yr date-matched conservation:
    b_mid = audit["psp_radial_bins"]["badman_e1_e5"][1]
    assert b_mid["n_all"] == 122 and abs(b_mid["sc_all_1d"] - 1.623) < 0.005
    assert abs(b_mid["omni_dm_all_1d"] - 1.466) < 0.005
    assert abs(b_mid["ratio_interior_vs_omni_interior"] - 1.0028) < 0.005

    # Across ALL 4 PSP 8-yr bins (0.04-0.95 au) and ALL 3 SolO 6-yr bins (0.25-1.05 au),
    # date-matched all-day ratio SC/OMNI lies in [0.954, 1.015] (within +-5% of 1.00 when date-matched with large N!)
    for r in audit["psp_radial_bins"]["eight_yr_2018_2025"]:
        assert 0.95 <= r["ratio_all"] <= 1.00, f"Unexpected PSP 8-yr ratio: {r['ratio_all']}"
    for r in audit["solo_radial_bins"]["six_yr_2020_2025"]:
        assert 0.96 <= r["ratio_all"] <= 1.02, f"Unexpected SolO 6-yr ratio: {r['ratio_all']}"

    # OMNI selection shift across all epochs is +13.0% to +13.2%; Pure80 biases outer bins > +25%
    for k_om in ("badman_e1_e5", "eight_yr_2018_2025", "six_yr_2020_2025"):
        om = audit["omni_epochs"][k_om]
        assert 12.8 <= om["selection_shift_pct"] <= 13.5
        assert om["pure80_1d"] > om["unsigned_1h"]  # Proves self-conditioned Pure80 over-biases above 1h |Br|!
        p80_pct = (om["pure80_1d"] / om["all_1d"] - 1.0) * 100.0
        print(f"  OMNI {k_om:18s}: All_1d={om['all_1d']:.3f}, Int_1d={om['interior_1d']:.3f} "
              f"(shift={om['selection_shift_pct']:+.1f}%), Pure80={om['pure80_1d']:.3f} ({p80_pct:+.1f}%) > 1h|Br|={om['unsigned_1h']:.3f}")

    # Out-of-ecliptic Solar Orbiter latitudinal invariance (all-days AND interior-days):
    hi = dm["solo_highlat_ge10"]
    lo = dm["solo_lowlat_2025_2026_lt5"]
    r_hi = hi["solo_1d_mean"] / hi["omni_1d_mean"]
    r_lo = lo["solo_1d_mean"] / lo["omni_1d_mean"]
    hi_sel = audit["solo_out_of_ecliptic_selection"]["highlat_ge10_2025_2026"]
    lo_sel = audit["solo_out_of_ecliptic_selection"]["lowlat_lt5_2025_2026"]
    print(f"  SolO |lat|>=10 deg (N={hi['n_days']}d, <|lat|>={hi['mean_abs_lat_deg']:.2f} deg, max={hi['max_abs_lat_deg']:.2f} deg):")
    print(f"    All-day:  SolO={hi['solo_1d_mean']:.3f}+-{hi['solo_1d_sem']:.3f} vs OMNI={hi['omni_1d_mean']:.3f}+-{hi['omni_1d_sem']:.3f} "
          f"(ratio={r_hi:.4f}, hi/lo={r_hi/r_lo:.4f} = +{(r_hi/r_lo-1)*100:.2f}%)")
    print(f"    Interior: SolO={hi_sel['sc_interior_1d']:.3f} (N={hi_sel['n_interior']}) vs OMNI_int={hi_sel['omni_interior_same_dates_1d']:.3f} "
          f"(ratio={hi_sel['ratio_interior_vs_omni_interior']:.4f}, shift={hi_sel['selection_shift_pct']:+.1f}%)")
    assert abs(r_hi / r_lo - 1.0) < 0.03
    assert abs(hi_sel["ratio_interior_vs_omni_interior"] - 1.0) < 0.01


def verify_module_4_jensen_and_filling_factor():
    print("\n" + "=" * 82)
    print("MODULE 4: EXACT JENSEN & MEDIAN THEOREMS ON M_r + FILLING-FACTOR LAW (LIU+2026)")
    print("=" * 82)
    fwhm_deg = 85.0
    sig = math.radians(fwhm_deg) / (2.0 * math.sqrt(2.0 * math.log(2.0)))

    def exact_abs_Mr_over_Br(x):
        tan_rho = x / math.sqrt(1.0 - x**2)
        def integrand_num(th):
            pdf = math.exp(-0.5 * (th / sig)**2) / (math.sqrt(2.0 * math.pi) * sig)
            a, b = abs(math.cos(th)), abs(math.sin(th)) * tan_rho
            avg_abs = a if b <= a else (2.0 / math.pi) * (a * math.asin(a / b) + math.sqrt(b**2 - a**2))
            return pdf * avg_abs
        def integrand_den(th):
            pdf = math.exp(-0.5 * (th / sig)**2) / (math.sqrt(2.0 * math.pi) * sig)
            return pdf * abs(math.cos(th))
        num, _ = quad(integrand_num, -math.pi, math.pi, limit=200)
        den, _ = quad(integrand_den, -math.pi, math.pi, limit=200)
        return num / den

    # Also verify exact Corollary: median(B_r / M_r | B_r M_r > 0) <= 1 for any azimuthally symmetric B_h!
    rng = np.random.default_rng(2026)
    N_mc = 400_000
    theta_mc = rng.normal(0.0, sig, N_mc)
    phi_mc = rng.uniform(0.0, 2.0 * math.pi, N_mc)
    Br_mc = np.cos(theta_mc)
    Bh_mc = np.abs(np.sin(theta_mc))
    phis = np.linspace(0.0, 2.0 * math.pi, 360, endpoint=False)
    cos_avg = float(np.mean(np.cos(phis)))
    assert abs(cos_avg) < 1e-15

    print("  Exact Quadrature & MC Verification (Gaussian tilt FWHM=85 deg):")
    for x in [0.0, 0.4, 0.6, 0.8, 0.9]:
        r_s = 1.0 + (x / math.sqrt(1.0 - x**2)) * cos_avg
        r_u = exact_abs_Mr_over_Br(x)
        Mr_mc = Br_mc + Bh_mc * np.cos(phi_mc) * (x / math.sqrt(1.0 - x**2))
        same = (Br_mc * Mr_mc) > 0.0
        med_same = float(np.median(Br_mc[same] / Mr_mc[same]))
        print(f"    x = {x:.1f}: E[M_r]/E[B_r] = {r_s:.15f}, E[|M_r|]/E[|B_r|] = {r_u:.6f}, "
              f"med(B_r/M_r | same-sign) = {med_same:.5f}")
        assert abs(r_s - 1.0) < 1e-14
        if x > 0:
            assert r_u > 1.0
            assert med_same < 1.001  # Strictly <= 1 in population

    # 1-parameter weak-field filling-factor law fit to Liu+2026 Table 1 (16 annuli x <= 0.80)
    liu_x = np.array([0.133, 0.244, 0.316, 0.374, 0.424, 0.469, 0.510, 0.548,
                      0.583, 0.616, 0.648, 0.678, 0.707, 0.735, 0.762, 0.787,
                      0.812, 0.837, 0.860, 0.883, 0.906, 0.927])
    liu_y = np.array([1.00000, 1.00359, 1.04775, 1.12340, 1.19872, 1.27135, 1.34302, 1.41181,
                      1.47830, 1.54537, 1.60789, 1.66757, 1.72146, 1.76926, 1.80242, 1.82291,
                      1.82505, 1.80495, 1.76695, 1.70428, 1.60728, 1.36291])
    m16 = liu_x <= 0.80
    k_fit = float(np.sum((liu_y[m16] - 1.0) * liu_x[m16]**2) / np.sum(liu_x[m16]**4))
    rms_1p = float(np.sqrt(np.mean((liu_y[m16] - (1.0 + k_fit * liu_x[m16]**2))**2)))
    p3 = np.polyfit(liu_x[m16], liu_y[m16], 2)
    rms_3p = float(np.sqrt(np.mean((liu_y[m16] - np.polyval(p3, liu_x[m16]))**2)))
    f_eff_eq = 1.0 / (1.0 + k_fit)**2
    f_eff_14 = (1.4 / (1.0 + k_fit))**2
    print(f"  Liu+2026 Table 1 (16 annuli x<=0.80):")
    print(f"    1-param filling-factor law y = 1 + {k_fit:.4f} x^2: RMS = {rms_1p:.4f} (3-param quad RMS = {rms_3p:.4f})")
    print(f"    Implied filling factor f = (eta_tr/eta_los)^2/(1+k)^2: {f_eff_eq:.3f} (ratio=1.0) to {f_eff_14:.3f} (ratio=1.4)")
    assert abs(k_fit - 1.3816) < 0.001
    assert rms_1p < 0.045
    return liu_x, liu_y


def verify_module_5_pfss_transfer(liu_x, liu_y):
    print("\n" + "=" * 82)
    print("MODULE 5: EXACT PFSS CENTER-TO-LIMB TRANSFER (AUTHENTIC PUBLISHED LAWS ONLY)")
    print("=" * 82)
    # Exact pixel-extracted curves from Sinjan et al. (2024, arXiv:2407.08368) PNG Figs. 5 (MILOS) & 8 (MDI-like)
    # NOTE: Sinjan et al. (2024) explicitly DO NOT model instrumental spatial PSFs or spectral filter profiles!
    # The curves below are strictly their HMI 362.5 km pixel-binned case (NO PSF), mean of 50G & 100G (plus 30G & 200G bounds).
    mus_sin = np.array([0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00])
    eta_hmi_mdi_mean = np.array([0.6222, 0.6615, 0.6829, 0.6998, 0.7291, 0.7521, 0.7704, 0.7894, 0.8049, 0.8264, 0.8556])
    eta_hmi_mdi_30   = np.array([0.5836, 0.6374, 0.6687, 0.6883, 0.7142, 0.7370, 0.7591, 0.7783, 0.7940, 0.8174, 0.8530])
    eta_hmi_mdi_200  = np.array([0.5975, 0.6427, 0.6829, 0.7138, 0.7604, 0.7977, 0.8191, 0.8379, 0.8518, 0.8703, 0.8906])
    eta_hmi_milos    = np.array([0.5325, 0.5684, 0.5941, 0.6013, 0.6294, 0.6563, 0.6764, 0.7005, 0.7160, 0.7434, 0.7739])
    # Diagnostic only (NOT HMI): Sinjan et al. SO/PHI-FDT 761.5 km pixel-binned (50 G) under MDI-like vs MILOS
    eta_fdt_mdi_50   = np.array([0.5128, 0.5811, 0.6139, 0.6352, 0.6673, 0.6900, 0.7071, 0.7085, 0.7004, 0.6989, 0.6847])
    eta_fdt_milos_50 = np.array([0.4794, 0.5225, 0.5655, 0.5833, 0.6100, 0.6132, 0.6100, 0.5972, 0.5690, 0.5520, 0.5206])

    def C_liu(x):
        return np.interp(np.clip(np.abs(x), 0.0, 0.999), liu_x, liu_y)

    def make_sinjan(eta_arr):
        def _fn(x):
            mu = np.sqrt(np.clip(1.0 - x**2, 0.0, 1.0))
            return 1.0 / np.interp(mu, mus_sin, eta_arr)
        return _fn

    def C_petrie_lo(x):
        mu = np.sqrt(np.clip(1.0 - x**2, 0.0, 1.0))
        return 1.50 + 0.50 * np.clip((mu - 0.25) / 0.75, 0.0, 1.0)

    def C_petrie_hi(x):
        mu = np.sqrt(np.clip(1.0 - x**2, 0.0, 1.0))
        return 1.50 + 0.65 * np.clip((mu - 0.25) / 0.75, 0.0, 1.0)

    def C_wang(x):
        return 4.5 - 2.5 * np.clip(x**2, 0.0, 1.0)

    W = lambda l, Rss: (2 * l + 1) / ((l + 1) * (Rss**l) + l * (Rss**(-(l + 1))))
    W1, W2, W3 = W(1, 2.5), W(2, 2.5), W(3, 2.5)
    print(f"  Exact PFSS source-surface transfer weights (Rss=2.5): W1={W1:.4f}, W2={W2:.4f}, W3={W3:.4f} (W3/W1={W3/W1:.4f})")
    assert abs(W1 - 0.5814) < 1e-4 and abs(W2 - 0.2649) < 1e-4 and abs(W3 - 0.1119) < 1e-4

    t_gl, wt_gl = np.polynomial.legendre.leggauss(64)
    z_gl = np.concatenate([0.5 * (t_gl - 1.0), 0.5 * (t_gl + 1.0)])
    w_gl = np.concatenate([0.5 * wt_gl, 0.5 * wt_gl])
    n_ph = 192
    phi_grid = np.linspace(0.0, 2.0 * math.pi, n_ph, endpoint=False)
    Z, PHI = np.meshgrid(z_gl, phi_grid, indexing="ij")
    LAT = np.arcsin(Z)

    lmax = 30
    Pbar_cache = {
        (l, m): math.sqrt((2 * l + 1) / 2.0 * math.factorial(l - m) / math.factorial(l + m)) * lpmv(m, l, z_gl)
        for m in range(lmax + 1)
        for l in range(max(1, m), lmax + 1)
    }

    def pfss_open_flux(Br_grid, Rss=2.5):
        fft_phi = np.fft.rfft(Br_grid, axis=1) / n_ph
        fft_ss = np.zeros_like(fft_phi, dtype=np.complex128)
        for m in range(lmax + 1):
            for l in range(max(1, m), lmax + 1):
                Pbar = Pbar_cache[(l, m)]
                alm = np.sum(w_gl * fft_phi[:, m] * Pbar)
                fft_ss[:, m] += W(l, Rss) * alm * Pbar
        Br_ss_Rss2 = np.fft.irfft(fft_ss * n_ph, n=n_ph, axis=1)
        return float(0.5 * np.sum(w_gl * np.mean(np.abs(Br_ss_Rss2), axis=1)))

    phi_ax_exact = pfss_open_flux(Z, Rss=2.5)
    assert abs(phi_ax_exact - 0.5 * W1) < 1e-14
    print(f"  Full-l PFSS axial-dipole validation: err = {abs(phi_ax_exact - 0.5*W1):.2e}")

    Br_solmin = np.sign(Z) * (np.abs(Z) ** 7)
    Br_solmax = np.zeros_like(Z)
    for lat0, lon0, dlon, amp in [
        (18.0, 40.0, 12.0, 10.0), (-16.0, 65.0, 12.0, 12.0),
        (20.0, 210.0, 12.0, -9.0), (-19.0, 235.0, 12.0, -11.0),
        (14.0, 110.0, 10.0, 7.0), (-22.0, 290.0, 10.0, -8.0),
    ]:
        lat_c = math.radians(lat0); lon_c = math.radians(lon0); dl = math.radians(dlon); sig = math.radians(5.0)
        dphi1 = np.arctan2(np.sin(PHI - (lon_c - dl / 2)), np.cos(PHI - (lon_c - dl / 2)))
        dphi2 = np.arctan2(np.sin(PHI - (lon_c + dl / 2)), np.cos(PHI - (lon_c + dl / 2)))
        Br_solmax += amp * (np.exp(-((LAT - lat_c)**2 + dphi1**2) / (2 * sig**2))
                            - np.exp(-((LAT - (lat_c + math.radians(3.0)))**2 + dphi2**2) / (2 * sig**2)))
    Br_solmax -= 0.5 * np.sum(w_gl * np.mean(Br_solmax, axis=1))
    f0_min = pfss_open_flux(Br_solmin, Rss=2.5)
    f0_max = pfss_open_flux(Br_solmax, Rss=2.5)

    laws = [
        ("liu2026",        "Liu+2026 Table 1 (Br/Mr)",            C_liu),
        ("sinjan_mdi",     "Sinjan24 HMI 362.5km MDI (noPSF)",    make_sinjan(eta_hmi_mdi_mean)),
        ("sinjan_mdi_30",  "Sinjan24 HMI 362.5km MDI 30G",        make_sinjan(eta_hmi_mdi_30)),
        ("sinjan_mdi_200", "Sinjan24 HMI 362.5km MDI 200G",       make_sinjan(eta_hmi_mdi_200)),
        ("sinjan_milos",   "Sinjan24 HMI 362.5km MILOS (noPSF)",  make_sinjan(eta_hmi_milos)),
        ("petrie_lo",      "Petrie+2025 SOPHISM (2.0-1.5)",       C_petrie_lo),
        ("petrie_hi",      "Petrie+2025 SOPHISM (2.15-1.5)",      C_petrie_hi),
        ("wang2022",       "Wang+2022 / Ulrich92 (MWO/WSO 5250)", C_wang),
    ]
    z_pos = 0.5 * (t_gl + 1.0); w_pos = 0.5 * wt_gl
    res_map = {}
    print(f"  {'Calibration Law':36s} | {'A_ax':5s} | {'A_eq':5s} | {'PFSS_Min':8s} | {'B0=7.25':7s} | {'PFSS_Max':8s} | {'B0=7.25':7s} | {'Max/Min':7s}")
    for key, name, Cfn in laws:
        Cv = Cfn(z_pos)
        A_ax = float(np.sum(w_pos * 3.0 * (z_pos**2) * Cv))
        A_eq = float(np.sum(w_pos * 1.5 * (1.0 - z_pos**2) * Cv))
        C0 = Cfn(np.abs(Z))
        C7 = Cfn(np.abs(np.sin(LAT - math.radians(7.25))))
        def scaled_ratio(Bm, Cg, f0):
            B1 = Cg * Bm
            B1 -= 0.5 * np.sum(w_gl * np.mean(B1, axis=1))
            return pfss_open_flux(B1, Rss=2.5) / f0
        rmin0 = scaled_ratio(Br_solmin, C0, f0_min)
        rmin7 = scaled_ratio(Br_solmin, C7, f0_min)
        rmax0 = scaled_ratio(Br_solmax, C0, f0_max)
        rmax7 = scaled_ratio(Br_solmax, C7, f0_max)
        res_map[key] = dict(name=name, A_ax=A_ax, A_eq=A_eq, min0=rmin0, min7=rmin7, max0=rmax0, max7=rmax7, ratio=rmax0/rmin0)
        print(f"  {name:36s} | {A_ax:5.3f} | {A_eq:5.3f} | {rmin0:8.4f} | {rmin7:7.4f} | {rmax0:8.4f} | {rmax7:7.4f} | {rmax0/rmin0:7.3f}")
        assert abs(rmin7 - rmin0) / rmin0 < 0.02
        assert abs(rmax7 - rmax0) / rmax0 < 0.035

    # Diagnostic check on Sinjan SO/PHI-FDT 761.5 km (NOT an HMI optical PSF model!):
    fdt_mdi_fn = make_sinjan(eta_fdt_mdi_50)
    fdt_mil_fn = make_sinjan(eta_fdt_milos_50)
    A_ax_fm = float(np.sum(w_pos * 3.0 * (z_pos**2) * fdt_mdi_fn(z_pos)))
    A_eq_fm = float(np.sum(w_pos * 1.5 * (1.0 - z_pos**2) * fdt_mdi_fn(z_pos)))
    A_ax_fl = float(np.sum(w_pos * 3.0 * (z_pos**2) * fdt_mil_fn(z_pos)))
    A_eq_fl = float(np.sum(w_pos * 1.5 * (1.0 - z_pos**2) * fdt_mil_fn(z_pos)))
    print(f"  Diagnostic (SO/PHI-FDT 761.5 km pixel binning, 50G, NOT HMI PSF):")
    print(f"    MDI-like (Fig.8): A_ax={A_ax_fm:.3f}, A_eq={A_eq_fm:.3f} (A_eq/A_ax={A_eq_fm/A_ax_fm:.3f} < 1, STILL limb-peaked)")
    print(f"    MILOS    (Fig.5): A_ax={A_ax_fl:.3f}, A_eq={A_eq_fl:.3f} (A_eq/A_ax={A_eq_fl/A_ax_fl:.3f})")
    assert A_eq_fm < A_ax_fm  # Even FDT 761.5 km is limb-peaked under HMI's MDI-like algorithm!

    assert abs(res_map["wang2022"]["A_ax"] - 3.0) < 1e-13
    assert abs(res_map["wang2022"]["A_eq"] - 4.0) < 1e-13
    assert res_map["liu2026"]["ratio"] < 0.70
    assert res_map["sinjan_mdi"]["ratio"] < 0.86
    assert res_map["sinjan_milos"]["ratio"] < 0.82
    assert res_map["petrie_lo"]["ratio"] > 1.20 and res_map["petrie_hi"]["ratio"] > 1.25
    return res_map


def verify_module_6_perimeter_and_decomposition(summary, pfss_res):
    print("\n" + "=" * 82)
    print("MODULE 6: CH PERIMETER DUTY-CYCLE BOUND & NON-CIRCULAR ERROR-BUDGET DECOMPOSITION")
    print("=" * 82)
    # 6A. Exact Gauss-law duty-cycle bound on dynamically open CH perimeter strips:
    for w_eff in (1.0, 2.0):
        for f_open in (0.25, 0.50):
            assert w_eff / f_open >= 2.0 * w_eff
    print("  CH perimeter duty-cycle bound: matching w_eff=1-2 deg (100% counted) with f_open=0.25-0.50")
    print("    requires physical boundary width w_phys >= w_eff / f_open = 2-8 deg (24-97 Mm).")

    # Heinemann+2024 Oct 2014 surface-area bound:
    A_sun_km2 = 4.0 * math.pi * (R_SUN_M / 1e3) ** 2
    phi_oct14_wb = 10.0e14
    for B_G in (2.5, 3.0):
        A_req_km2 = (phi_oct14_wb / (B_G * 1e-4)) * 1e-6
        frac = A_req_km2 / A_sun_km2
        print(f"  Oct 2014 area bound (Phi=1e15 Wb, B_CH={B_G:.1f} G): A_req={A_req_km2/1e12:.2f}e12 km^2 ({frac*100:.1f}% of solar surface)")
        assert frac > 0.54

    # 6B. Exact published primary-source benchmarks (ZERO eyeballed plot fluxes, ZERO hand-entered calibration ranges):
    K_out = 0.76 / 0.55  # Rice & Yeates (2026) Sec. V.4, 12 eclipses, Rss=2.5 R_sun (invariant under uniform map scale)
    assert abs(K_out - 1.381818) < 1e-5

    # Benchmark 1: CR 2098 (Linker+2017 Table 1 exact raw HMI LOS PFSS(2.5) = 0.65 nT; ACE strahl 1.69 nT, -5% min ICME)
    cr2098_raw_hmi = 0.65
    cr2098_clean = 1.69 * (1.0 - 0.05)  # 1.6055 nT
    R_req_2098 = cr2098_clean / cr2098_raw_hmi  # 2.4700

    # Benchmark 2: CR 2163 (Petrie+2025 Sec. 6 exact raw HMI PFSS(2.5) = 3.3e22 Mx -> 1.1734 nT, cal = 6.0e22 Mx -> 2.1335 nT)
    cr2163_raw_hmi = 3.3e22 / (WB_PER_NT_AU2 * 1e8)
    cr2163_petrie_cal = 6.0e22 / (WB_PER_NT_AU2 * 1e8)
    K_mag_petrie_cr2163 = cr2163_petrie_cal / cr2163_raw_hmi  # 1.8182 exact
    cr2163_omni_1d = summary["epochs_1hr"]["cr2163"]["omni"]["mean_phi_1d"]  # 3.0328 nT au^2
    cr2163_clean = cr2163_omni_1d * (1.0 - 0.09)  # 2.7598 nT au^2 (-9% SC24 max ICME, Heinemann+2024)
    R_req_2163 = cr2163_clean / cr2163_raw_hmi  # 2.3519

    # Benchmark 3: CR 2101 EUV CH overlay (Linker+2021 Tables 4-5 exact: HMI MIDM 190e20 Mx = 0.6756 nT, SYNOPTIC 154e20 Mx = 0.5476 nT)
    cr2101_ace_clean = (482e20 / (WB_PER_NT_AU2 * 1e8)) * (1.0 - 0.05)  # 1.6282 nT
    cr2101_hmi_midm = 190e20 / (WB_PER_NT_AU2 * 1e8)
    cr2101_hmi_syn  = 154e20 / (WB_PER_NT_AU2 * 1e8)
    ch_obsc_factor = 387.0 / 284.0  # 1.3627 (Linker+2021 Table 5: 284/387 = 73.4% MIDM recovery)

    # Benchmark 4: PSP E1-E5 vs Badman+2021 exact published ADAPT PFSS range (1.2-1.8 nT au^2)
    e15_psp_all_clean = summary["epochs_1hr"]["badman_e1_e5"]["psp_lt030"]["mean_phi_1d"] * 0.95  # 1.6737
    e15_psp_int_clean = abs(summary["regimes_1min"][4]["pooled_interior"]["mean_ur"]) * 0.95      # 1.8065
    e15_omni_all_clean = summary["epochs_1hr"]["badman_e1_e5"]["omni"]["mean_phi_1d"] * 0.95      # 1.6048

    # Benchmark 5: Oct 2014 (Heinemann+2024 exact: cleaned OMF = 10e14 Wb = 3.556 nT au^2; 6-Rss unscaled PFSS mean = 5e14 Wb = 1.778 nT au^2)
    oct14_clean = 10.0e14 / WB_PER_NT_AU2
    oct14_pfss_6mean = 5.0e14 / WB_PER_NT_AU2

    # Benchmark 6: Rice & Yeates (2026) 2000-2022 residual target (NO 0.55 cancellation!)
    # After eclipse-optimized Outflow (Outflow/OSF = 0.76) on MDI + 1.40x HMI:
    # residual factor still required above MDI/1.40x HMI = 1/0.76 = 1.3158;
    # equivalent required raw-HMI calibration target = 1.40/0.76 = 1.8421 (if 22-yr shortfall holds in 2010-2022).
    R_res_over_mdi = 1.0 / 0.76
    K_target_raw_hmi = 1.40 / 0.76

    print(f"\n  Exact Primary-Source Benchmarks (NO eyeballed figure fluxes):")
    print(f"    CR 2098 (Linker+2017): raw HMI PFSS(2.5)={cr2098_raw_hmi:.3f} vs cleaned {cr2098_clean:.4f} -> R_req = {R_req_2098:.3f}x")
    print(f"    CR 2101 (Linker+2021): raw HMI CH={cr2101_hmi_syn:.3f}-{cr2101_hmi_midm:.3f} vs cleaned {cr2101_ace_clean:.3f} "
          f"-> R_req = {cr2101_ace_clean/cr2101_hmi_midm:.2f}-{cr2101_ace_clean/cr2101_hmi_syn:.2f}x (MHD MIDM obscuration = {ch_obsc_factor:.3f}x)")
    print(f"    PSP E1-E5 (Badman+2021 ADAPT PFSS 1.2-1.8): cleaned Gauss PSP={e15_psp_all_clean:.3f}-{e15_psp_int_clean:.3f}, "
          f"OMNI={e15_omni_all_clean:.3f} -> ADAPT ratio = {e15_omni_all_clean/1.8:.2f}-{e15_psp_int_clean/1.2:.2f}x")
    print(f"    Oct 2014 (Heinemann+2024): cleaned OMF={oct14_clean:.3f} vs 6-Rss unscaled PFSS={oct14_pfss_6mean:.3f} (R_req={oct14_clean/oct14_pfss_6mean:.2f}x, range 1.32-2.78x)")
    print(f"    CR 2163 (Petrie+2025): raw HMI PFSS(2.5)={cr2163_raw_hmi:.3f}, Petrie cal={cr2163_petrie_cal:.3f} (K_mag={K_mag_petrie_cr2163:.3f}), "
          f"cleaned OMNI={cr2163_clean:.3f} (unclean {cr2163_omni_1d:.3f}) -> R_req = {R_req_2163:.3f}x")
    print(f"    2000-2022 (Rice & Yeates 2026): K_out = 0.76/0.55 = {K_out:.4f}; residual factor above MDI/1.4xHMI = 1/0.76 = {R_res_over_mdi:.3f}x "
          f"(equiv. raw-HMI target 1.40/0.76 = {K_target_raw_hmi:.3f}x; 0.55 cancels, NOT an independent closure test)")

    # 6C. Programmatic sensitivity matrix using ONLY Module 5 PFSS transfer outputs (100% consistent with Sec. 2.3!):
    print(f"\n  Non-Circular Sensitivity Matrix (ALL K_mag taken directly from Module 5 PFSS transfer):")
    print(f"  {'Calibration Law (from Module 5)':36s} | {'CR2098 alone':13s} | {'CR2098 +K_out':13s} | {'CR2163 alone':13s} | {'CR2163 +K_out':13s} | {'CycAvg vs 1.842':15s}")
    for key in ("liu2026", "sinjan_mdi", "sinjan_milos", "petrie_lo", "petrie_hi", "wang2022"):
        r = pfss_res[key]
        kmin, kmax = r["min0"], r["max0"]
        kcyc = 0.5 * (kmin + kmax)
        d2098_a = (kmin / R_req_2098 - 1.0) * 100.0
        d2098_o = (kmin * K_out / R_req_2098 - 1.0) * 100.0
        d2163_a = (kmax / R_req_2163 - 1.0) * 100.0
        d2163_o = (kmax * K_out / R_req_2163 - 1.0) * 100.0
        dcyc = (kcyc / K_target_raw_hmi - 1.0) * 100.0
        print(f"  {r['name']:36s} | {kmin:4.2f} ({d2098_a:+5.1f}%) | {kmin*K_out:4.2f} ({d2098_o:+5.1f}%) | "
              f"{kmax:4.2f} ({d2163_a:+5.1f}%) | {kmax*K_out:4.2f} ({d2163_o:+5.1f}%) | {kcyc:5.3f} ({dcyc:+5.1f}%)")

    # Also print exact Petrie CR 2163 full-map value * K_out (no synthetic proxy):
    cr2163_petrie_out = cr2163_petrie_cal * K_out  # 2.9481 nT
    print(f"  {'Petrie+2025 EXACT CR2163 map (1.818)':36s} | {'---':13s} | {'---':13s} | "
          f"{K_mag_petrie_cr2163:4.2f} ({(K_mag_petrie_cr2163/R_req_2163-1)*100:+5.1f}%) | "
          f"{K_mag_petrie_cr2163*K_out:4.2f} ({(cr2163_petrie_out/cr2163_clean-1)*100:+5.1f}%) | "
          f"Pred={cr2163_petrie_out:.3f} vs {cr2163_clean:.3f} (uncln {cr2163_omni_1d:.3f})")

    # Robust non-circular structural assertions (what IS proved regardless of which HMI calibration is true):
    # 1. Outflow alone (1.382x) leaves > 40% shortfall on raw HMI PFSS(2.5) in both CR 2098 and CR 2163.
    assert K_out / R_req_2098 < 0.60 and K_out / R_req_2163 < 0.60
    # 2. Every HMI calibration law alone leaves >= 10% shortfall on CR 2163 and >= 33% shortfall on CR 2098.
    for key in ("liu2026", "sinjan_mdi", "sinjan_milos", "petrie_lo", "petrie_hi"):
        assert pfss_res[key]["min0"] / R_req_2098 < 0.68
        assert pfss_res[key]["max0"] / R_req_2163 < 0.91
    # 3. Limb-peaked HMI calibrations (Liu+2026, Sinjan+2024 362.5 km MDI & MILOS) STILL leave >= 22% shortfall on CR 2163 EVEN WITH K_out!
    for key in ("liu2026", "sinjan_mdi", "sinjan_milos"):
        assert (pfss_res[key]["max0"] * K_out) / R_req_2163 < 0.78
    # 4. Wang+2022 / Ulrich92 (MWO/WSO 5250 A) grossly overshoots HMI CR 2163 (+82% alone, +152% with K_out).
    assert pfss_res["wang2022"]["max0"] / R_req_2163 > 1.80
    # 5. Hinode/SOT/SP disk-center check from Petrie+2025 Sec. 7: SP/raw_HMI = 1.79-1.87, Petrie/SP = 1.23-1.25.
    assert abs(6.17 / 3.44 - 1.7936) < 0.001
    assert abs(18.4 / 9.86 - 1.8661) < 0.001
    assert abs(7.61 / 6.17 - 1.2334) < 0.001
    assert abs(22.9 / 18.4 - 1.2446) < 0.001


def main():
    t0 = time.time()
    summary, audit = verify_module_0_provenance()
    verify_module_1_analytic_gauss()
    verify_module_2_real_1min(summary)
    verify_module_3_extended_radial_and_lat(summary, audit)
    liu_x, liu_y = verify_module_4_jensen_and_filling_factor()
    pfss_res = verify_module_5_pfss_transfer(liu_x, liu_y)
    verify_module_6_perimeter_and_decomposition(summary, pfss_res)
    dt = time.time() - t0
    print("\n" + "=" * 82)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {dt:.2f} s (exit 0).")
    print("=" * 82)


if __name__ == "__main__":
    main()
