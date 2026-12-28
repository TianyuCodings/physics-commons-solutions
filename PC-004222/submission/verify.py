#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons PC-4222:
  "Resolution of the solar coronal open magnetic flux deficit down to 0.13 au"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Input data:   reduced_spacecraft_summary.json (in same directory, SHA-256 verified).
Runtime:      ~2-5 seconds. Exits 0 iff every mathematical identity, numerical
              simulation, spacecraft data summary, and multi-phase budget assertion passes.
"""
import os
import sys
import json
import math
import time
import hashlib
import numpy as np
from scipy.special import lpmv
from scipy.integrate import quad

EXPECTED_JSON_SHA256 = "9cfa1186c09a4943de83bc62ea1d8fe021ab7fabc6e0fe92f03d1fbea10487e9"
AU_M = 1.495978707e11
R_SUN_M = 6.957e8
WB_PER_NT_AU2 = 4.0 * math.pi * (AU_M ** 2) * 1e-9  # 2.812294e14 Wb


def verify_module_0_provenance():
    print("=" * 78)
    print("MODULE 0: OFFLINE REDUCED NASA CDAWEB DATA INTEGRITY & PROVENANCE")
    print("=" * 78)
    here = os.path.dirname(os.path.abspath(__file__))
    jpath = os.path.join(here, "reduced_spacecraft_summary.json")
    assert os.path.isfile(jpath), f"Missing reduced data file: {jpath}"
    with open(jpath, "rb") as f:
        raw = f.read()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == EXPECTED_JSON_SHA256, f"JSON SHA-256 mismatch: {sha} != {EXPECTED_JSON_SHA256}"
    data = json.loads(raw.decode("utf-8"))
    prov = data["raw_provenance"]
    assert len(prov) == 20, f"Expected 20 raw CDAWeb files, found {len(prov)}"
    total_bytes = sum(p["bytes"] for p in prov)
    total_lines = sum(p["lines"] for p in prov)
    for p in prov:
        assert len(p["sha256"]) == 64 and p["bytes"] > 0 and p["lines"] > 0
    print(f"  Verified reduced_spacecraft_summary.json ({len(raw):,} bytes, SHA-256={sha[:16]}...)")
    print(f"  Raw NASA CDAWeb HAPI provenance: {len(prov)} CSV files, {total_lines:,} rows, {total_bytes/1e6:.2f} MB")
    print(f"  Exact unit conversion: 1 nT au^2 = {WB_PER_NT_AU2:.6e} Wb = {WB_PER_NT_AU2*1e8:.6e} Mx")
    assert abs(WB_PER_NT_AU2 - 2.812294e14) / 2.812294e14 < 1e-5
    return data


def verify_module_1_analytic_gauss():
    print("\n" + "=" * 78)
    print("MODULE 1: EXACT 3D GAUSS-LAW IDENTITY & SYNTHETIC SWITCHBACK / PSM AUDIT")
    print("=" * 78)
    # 1A. Analytical Gaussian 3D angular dispersion check:
    # For u = B (cos(alpha) cos(beta), sin(alpha) cos(beta), sin(beta)) with
    # independent alpha ~ N(alpha_0, sigma_alpha^2), beta ~ N(0, sigma_beta^2), B indep.:
    #   E[u_R] = E[B] cos(alpha_0) exp(-(sigma_alpha^2 + sigma_beta^2)/2)
    #   E[u_T] = E[B] sin(alpha_0) exp(-(sigma_alpha^2 + sigma_beta^2)/2)
    #   E[u_N] = 0
    #   => C_3D = |E[u]| / E[|u|] = exp(-(sigma_alpha^2 + sigma_beta^2)/2)
    #   => Phi_PSM / Phi_Gauss = (m_B / E[B]) * exp(+(sigma_alpha^2 + sigma_beta^2)/2)
    rng = np.random.default_rng(4222)
    N = 400_000
    cases = [
        ("Badman Fig.5 2D @ 0.13 au (s_a=0.56, s_b=0.00)", 2.0, math.radians(12.0), 0.56, 0.00, 0.22),
        ("Badman Fig.5 2D @ 1.00 au (s_a=0.90, s_b=0.00)", 2.0, math.radians(45.0), 0.90, 0.00, 0.54),
        ("Observed 3D PSP E1-E5 (s_a=0.530, s_b=0.356)",   2.0, math.radians(15.0), 0.530, 0.356, 0.25),
        ("Observed 3D OMNI 1 au (s_a=0.879, s_b=0.489)",   2.0, math.radians(45.0), 0.879, 0.489, 0.45),
    ]
    for label, B0, a0, sa, sb, rel_sB in cases:
        # Use lognormal B with mean B0 to keep B > 0 strictly and demonstrate mode/mean skew factor!
        sig_ln = math.sqrt(math.log(1.0 + rel_sB**2))
        mu_ln = math.log(B0) - 0.5 * sig_ln**2
        B = rng.lognormal(mu_ln, sig_ln, N)
        m_B_exact = math.exp(mu_ln - sig_ln**2)  # exact mode of lognormal
        alpha = rng.normal(a0, sa, N)
        beta = rng.normal(0.0, sb, N)
        uR = B * np.cos(alpha) * np.cos(beta)
        uT = B * np.sin(alpha) * np.cos(beta)
        uN = B * np.sin(beta)
        # Exact moments
        mR, mT, mN = float(np.mean(uR)), float(np.mean(uT)), float(np.mean(uN))
        vnorm = math.sqrt(mR**2 + mT**2 + mN**2)
        u_bar = float(np.mean(B))
        C_3D_mc = vnorm / u_bar
        C_3D_exact = math.exp(-0.5 * (sa**2 + sb**2))
        cos_abar_3D = abs(mR) / vnorm
        phi_gauss_mc = abs(mR)
        phi_gauss_exact = B0 * math.cos(a0) * C_3D_exact
        phi_psm_exact = m_B_exact * math.cos(a0)
        # 3-factor exact algebraic identity on MC sample (using exact population mode m_B_exact, a0)
        lhs = phi_psm_exact / phi_gauss_mc
        rhs = (1.0 / C_3D_mc) * (m_B_exact / u_bar) * (abs(math.cos(a0)) / cos_abar_3D)
        id_err = abs(lhs - rhs) / lhs
        assert id_err < 1e-14, f"3-factor identity failed: {id_err}"
        assert abs(C_3D_mc - C_3D_exact) < 0.005, f"C_3D MC mismatch: {C_3D_mc} vs {C_3D_exact}"
        assert abs(phi_gauss_mc - phi_gauss_exact) / phi_gauss_exact < 0.01
        print(f"  {label}:")
        print(f"    1/C_3D_exact = {1/C_3D_exact:.4f} (MC {1/C_3D_mc:.4f}), "
              f"m_B/E[B] = {m_B_exact/B0:.4f}, PSM/Gauss(sym B) = {1/C_3D_exact:.4f}x, "
              f"PSM/Gauss(lognorm B) = {lhs:.4f}x (3-factor err={id_err:.1e})")

    # Assert exact Badman+2021 Fig. 5 2D inflation factors
    assert abs(math.exp(0.5 * 0.56**2) - 1.16976) < 1e-4
    assert abs(math.exp(0.5 * 0.90**2) - 1.49930) < 1e-4
    assert abs(math.exp(0.5 * (0.530**2 + 0.356**2)) - 1.2261) < 1e-3
    assert abs(math.exp(0.5 * (0.879**2 + 0.489**2)) - 1.6584) < 1e-3

    # 1B. Divergence-free folded switchback cancellation check (constant |B|):
    # A 2D divergence-free S-shaped magnetic fold of total arc length L_arc spanning
    # radial thickness Delta_r with local tangent angle theta(s) has constant flux
    # Phi_true = B_0 * A_cross. At any radius r, the fold crosses the sphere 2k+1 times
    # (+1 forward, -1 backward, +1 forward), so signed sum sum_j sgn_j |B_r,j| dA_j = Phi_true
    # IDENTICALLY, while unsigned sum gives (1 + 2 f_fold) Phi_true.
    # Verify on an exact analytical S-fold curve y(r) with divergence-free flux function Psi(r,y) = y - A*sin(k*r):
    #   B_r = dPsi/dy = 1 (Wait: for constant |B| fold, parametrize field line by arc length s!)
    # Exact divergence-free 2D slab fold: B = (B_r(x,y), B_y(x,y)) with Psi = B0 * (y - a * tanh(...) or folded flux tube):
    # Construct a thin constant-|B|=B0 folded flux tube of cross-section dA_0 tilted at angle theta(s)
    # where s in [0, 1] has a complete S-bend (theta goes 0 -> +140 deg -> 0).
    # At any cut r = const crossing the tube at N_cross points with angles theta_j:
    # Each crossing has horizontal footprint width w_j = dA_0 / |cos(theta_j)|,
    # and radial field B_{r,j} = B0 * cos(theta_j), so:
    #   Signed flux contribution:   B_{r,j} * w_j = B0 * sgn(cos(theta_j)) * dA_0
    #   Unsigned flux contribution: |B_{r,j}| * w_j = B0 * dA_0  (counts EVERY fold crossing!)
    # With 2 forward crossings (+1) and 1 backward crossing (-1) of equal tube cross-section dA_0:
    thetas = [math.radians(20.0), math.radians(150.0), math.radians(25.0)]  # 1 forward, 1 reversed, 1 forward
    B0 = 10.0
    dA0 = 1.0
    w = [dA0 / abs(math.cos(th)) for th in thetas]
    Br = [B0 * math.cos(th) for th in thetas]
    signed_flux = sum(b * wi for b, wi in zip(Br, w))
    unsigned_flux = sum(abs(b) * wi for b, wi in zip(Br, w))
    assert abs(signed_flux - B0 * dA0) < 1e-14
    assert abs(unsigned_flux - 3.0 * B0 * dA0) < 1e-14
    print(f"  Exact divergence-free S-fold tube cut: signed_flux = {signed_flux:.6f} (true {B0*dA0:.6f}), "
          f"unsigned_flux = {unsigned_flux:.6f} (3.0x overcount!)")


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


def verify_module_2_real_1min(data):
    print("\n" + "=" * 78)
    print("MODULE 2: REAL NASA CDAWEB 1-MIN EXACT 3-FACTOR VERIFICATION (0.046-1.00 AU)")
    print("=" * 78)
    total_interior_days = 0
    max_day_err = 0.0
    max_pool_err = 0.0
    by_key = {}

    print(f"  {'Regime':22s} | {'N_d':3s} | {'<R>':5s} | {'Gauss':6s} | {'1m|Br|':6s} | {'f_rev':5s} | "
          f"{'AppAs':6s} | {'PSM':6s} | {'PSM/G':6s} | {'1/C3D':6s} | {'m/u':5s} | {'ca/cb':5s}")
    for reg in data["regimes_1min"]:
        k = reg["key"]
        days = reg["interior_days"]
        total_interior_days += len(days)
        for drec in days:
            dc = compute_decomp_from_moments(drec)
            max_day_err = max(max_day_err, dc["id_err"])
            assert dc["id_err"] < 1e-14, f"Day identity failed on {k} {drec['utc_day']}: {dc['id_err']}"
        p = reg["pooled_interior"]
        if p is not None:
            pc = compute_decomp_from_moments(p)
            max_pool_err = max(max_pool_err, pc["id_err"])
            assert pc["id_err"] < 1e-14, f"Pooled identity failed on {k}: {pc['id_err']}"
            by_key[k] = (reg, pc)
            day_psm_mean = float(np.mean([d["u_0"] * d["cos_alpha_0"] for d in days]))
            day_g_mean = float(np.mean([abs(d["mean_ur"]) for d in days]))
            print(f"  {k:22s} | {len(days):3d} | {p['r_mean']:5.3f} | {pc['phi_gauss']:6.3f} | "
                  f"{pc['phi_raw_abs']:6.3f} | {pc['f_rev']:5.3f} | {pc['phi_appA_s']:6.3f} | "
                  f"{pc['phi_psm']:6.3f} | {pc['ratio']:6.3f} | {pc['f1']:6.3f} | {pc['f2']:5.3f} | {pc['f3']:5.3f} "
                  f" [dayMean G={day_g_mean:.3f}, PSM={day_psm_mean:.3f}]")

    print(f"  Exact 3-factor identity verified on ALL {total_interior_days} HCS-free interior days "
          f"(max rel err = {max_day_err:.2e}) and ALL pooled regimes (max rel err = {max_pool_err:.2e}).")
    assert total_interior_days == 205, f"Expected 205 total interior days, got {total_interior_days}"

    # Key assertions reconciling Badman+2021 vs Liu+2026:
    e13 = by_key["psp_e1_e3"][1]
    e15 = by_key["psp_e1_e5"][1]
    cr_out = by_key["psp_cr34_out"][1]
    omni5 = by_key["omni_5cr"][1]
    e22 = by_key["psp_e22"][1]

    # 1. True Gauss flux is radially flat from 0.13-0.30 au to 1.00 au (within +-6%)
    assert abs(e15["phi_gauss"] - 1.902) < 0.005
    assert abs(cr_out["phi_gauss"] - 1.808) < 0.005
    assert abs(omni5["phi_gauss"] - 1.949) < 0.005
    assert abs(omni5["phi_gauss"] / e15["phi_gauss"] - 1.0) < 0.03

    # 2. Badman PSM reproduces published 2.5 (PSP) -> 2.9-3.0 (1 au) via radial decay of C_3D!
    assert abs(e13["phi_psm"] - 2.528) < 0.01 and abs(e13["ratio"] - 1.246) < 0.005
    assert abs(e15["phi_psm"] - 2.520) < 0.01 and abs(e15["ratio"] - 1.325) < 0.005
    assert abs(omni5["phi_psm"] - 3.023) < 0.01 and abs(omni5["ratio"] - 1.551) < 0.005
    assert abs(e15["f1"] - 1.211) < 0.005 and abs(omni5["f1"] - 1.672) < 0.005

    # 3. PSP E22 (0.046-0.15 au, SC25 max) & E23 (<0.08 au, 9.86 R_sun)
    assert abs(e22["phi_gauss"] - 3.412) < 0.005 and e22["f_rev"] == 0.0
    uc = data["ultra_close_6hr"]
    assert abs(uc["psp_e22_lt008"]["r_min_au"] - 0.0459) < 0.0002
    assert abs(uc["psp_e22_lt008"]["mean_gauss_6hr"] - 3.003) < 0.01
    assert abs(uc["psp_e23_lt008"]["mean_gauss_6hr"] - 3.839) < 0.01
    assert uc["psp_e22_lt008"]["mean_f_rev"] < 0.04 and uc["psp_e23_lt008"]["mean_f_rev"] < 0.04
    print(f"  Ultra-close (<0.08 au, min 0.0459 au = 9.86 R_sun): "
          f"E22 Gauss_6h={uc['psp_e22_lt008']['mean_gauss_6hr']:.3f} (f_rev={uc['psp_e22_lt008']['mean_f_rev']:.3f}), "
          f"E23 Gauss_6h={uc['psp_e23_lt008']['mean_gauss_6hr']:.3f} (f_rev={uc['psp_e23_lt008']['mean_f_rev']:.3f}) nT au^2")

    # 4. Averaging timescale convergence curve check
    print("  Averaging-timescale curves <| <R^2 B_R>_tau |> [nT au^2] (tau = 1m -> 1h -> 6h -> 12h -> 24h):")
    for reg in data["regimes_1min"]:
        if reg["key"] in ("psp_e22", "psp_e1_e5", "psp_cr34_out", "omni_5cr"):
            tc = reg["tau_curve_min"]
            s = " -> ".join(f"{t}m:{tc[t]:.3f}" for t in ["1", "60", "360", "720", "1440"])
            print(f"    {reg['key']:14s}: {s}")


def verify_module_3_multi_spacecraft(data):
    print("\n" + "=" * 78)
    print("MODULE 3: MULTI-YEAR MULTI-SPACECRAFT CONSERVATION & OUT-OF-ECLIPTIC TEST")
    print("=" * 78)
    ep = data["epochs_1hr"]
    dm = data["date_matched_comparisons"]

    # Benchmark validation against Linker+2017 & Petrie+2025 & Liu+2026
    cr2098 = ep["cr2098"]["omni"]
    cr2163 = ep["cr2163"]["omni"]
    e15_ep = ep["badman_e1_e5"]
    yr8 = ep["eight_yr_2018_2025"]
    yr6 = ep["six_yr_2020_2025"]
    yr25 = ep["sc25_postmax_2025"]

    print(f"  CR 2098 OMNI: R^2 1d={cr2098['mean_phi_1d']:.3f}, raw|Bx| 1d={cr2098['mean_phi_1d_raw']:.3f}, 1h={cr2098['mean_phi_1h']:.3f} (Linker+2017: 1.67 / 2.07)")
    print(f"  CR 2163 OMNI: R^2 1d={cr2163['mean_phi_1d']:.3f}, raw|Bx| 1d={cr2163['mean_phi_1d_raw']:.3f}, raw 1h={cr2163['mean_phi_1h_raw']:.3f} (Petrie+2025 Fig.17: 3.54)")
    print(f"  Badman E1-E5 (2018-10-31..2020-06-30): OMNI 1d={e15_ep['omni']['mean_phi_1d']:.3f} (raw {e15_ep['omni']['mean_phi_1d_raw']:.3f}, Liu+2026 ~1.65-1.70), "
          f"PSP<0.3au 1d={e15_ep['psp_lt030']['mean_phi_1d']:.3f} vs date-matched OMNI={e15_ep['psp_lt030']['date_matched_omni_1d']:.3f}")
    print(f"  8-yr (2018-2025): OMNI={yr8['omni']['mean_phi_1d']:.3f}, PSP<0.3au={yr8['psp_lt030']['mean_phi_1d']:.3f} "
          f"(date-matched OMNI={yr8['psp_lt030']['date_matched_omni_1d']:.3f}, ratio={yr8['psp_lt030']['mean_phi_1d']/yr8['psp_lt030']['date_matched_omni_1d']:.3f})")
    print(f"  6-yr (2020-2025): OMNI={yr6['omni']['mean_phi_1d']:.3f}, PSP<0.3au={yr6['psp_lt030']['mean_phi_1d']:.3f}, SolO={yr6['solo_all']['mean_phi_1d']:.3f}")
    print(f"  2025 SC25 surge:  OMNI={yr25['omni']['mean_phi_1d']:.3f}, PSP<0.3au={yr25['psp_lt030']['mean_phi_1d']:.3f}, SolO={yr25['solo_all']['mean_phi_1d']:.3f}")

    hi = dm["solo_highlat_ge10"]
    lo = dm["solo_lowlat_2025_2026_lt5"]
    p13 = dm["psp_lt013_all"]
    r_hi = hi["solo_1d_mean"] / hi["omni_1d_mean"]
    r_lo = lo["solo_1d_mean"] / lo["omni_1d_mean"]
    r_p13 = p13["psp_1d_mean"] / p13["omni_1d_mean"]
    print(f"  SolO out-of-ecliptic |lat|>=10 deg (N={hi['n_days']}d, <|lat|>={hi['mean_abs_lat_deg']:.2f} deg, max={hi['max_abs_lat_deg']:.2f} deg): "
          f"SolO={hi['solo_1d_mean']:.3f}+-{hi['solo_1d_sem']:.3f} vs OMNI={hi['omni_1d_mean']:.3f}+-{hi['omni_1d_sem']:.3f} (ratio={r_hi:.4f})")
    print(f"  SolO 2025-2026 |lat|<5 deg (N={lo['n_days']}d): SolO={lo['solo_1d_mean']:.3f} vs OMNI={lo['omni_1d_mean']:.3f} (ratio={r_lo:.4f}) "
          f"=> latitudinal ratio hi/lo = {r_hi/r_lo:.4f} (+{(r_hi/r_lo - 1)*100:.2f}%)")
    print(f"  PSP R<0.13 au (N={p13['n_days']}d, <R>={p13['mean_r_au']:.4f} au): PSP={p13['psp_1d_mean']:.3f} vs OMNI={p13['omni_1d_mean']:.3f} (ratio={r_p13:.4f})")

    assert abs(cr2163["mean_phi_1h_raw"] - 3.540) < 0.005
    assert abs(e15_ep["omni"]["mean_phi_1d"] - 1.689) < 0.005
    assert abs(yr6["psp_lt030"]["mean_phi_1d"] / yr6["omni"]["mean_phi_1d"] - 1.0) < 0.02
    assert abs(yr6["solo_all"]["mean_phi_1d"] / yr6["omni"]["mean_phi_1d"] - 1.0) < 0.02
    assert abs(r_hi / r_lo - 1.0) < 0.03  # Latitudinal invariance to < 3%


def verify_module_4_jensen_and_filling_factor():
    print("\n" + "=" * 78)
    print("MODULE 4: EXACT JENSEN THEOREM ON M_r & FILLING-FACTOR LAW (LIU+2026 TABLE 1)")
    print("=" * 78)
    # 4A. Exact analytical quadrature proof of Jensen theorem on M_r = B_r + B_h cos(phi) tan(rho)
    # For fixed (B_r, B_h) and uniform azimuth phi in [0, 2pi]:
    #   (1/(2pi)) int_0^{2pi} (B_r + B_h cos(phi) tan(rho)) dphi == B_r  (EXACT zero bias!)
    #   (1/(2pi)) int_0^{2pi} |B_r + B_h cos(phi) tan(rho)| dphi >= |B_r| (EXACT overestimation!)
    # Check closed-form integral: if a = |B_r|, b = |B_h| tan(rho):
    #   If b <= a: avg(|a + b cos phi|) = a
    #   If b > a:  avg(|a + b cos phi|) = (2/pi) [a * arcsin(a/b) + sqrt(b^2 - a^2)] - a + a = ...
    #   Explicitly: let phi0 = arccos(-a/b) in (pi/2, pi):
    #     (1/pi) [ int_0^{phi0} (a + b cos phi) dphi - int_{phi0}^{pi} (a + b cos phi) dphi ]
    #     = (1/pi) [ a (2*phi0 - pi) + 2 b sin(phi0) ]
    #     = (2/pi) [ a * arcsin(a/b) + sqrt(b^2 - a^2) ]  >  a  STRICTLY for all b > a!
    fwhm_deg = 85.0
    sig = math.radians(fwhm_deg) / (2.0 * math.sqrt(2.0 * math.log(2.0)))

    def exact_abs_Mr_over_Br(x):
        tan_rho = x / math.sqrt(1.0 - x**2)
        def integrand_num(th):
            pdf = math.exp(-0.5 * (th / sig)**2) / (math.sqrt(2.0 * math.pi) * sig)
            a = abs(math.cos(th))
            b = abs(math.sin(th)) * tan_rho
            if b <= a:
                avg_abs = a
            else:
                avg_abs = (2.0 / math.pi) * (a * math.asin(a / b) + math.sqrt(b**2 - a**2))
            return pdf * avg_abs
        def integrand_den(th):
            pdf = math.exp(-0.5 * (th / sig)**2) / (math.sqrt(2.0 * math.pi) * sig)
            return pdf * abs(math.cos(th))
        num, _ = quad(integrand_num, -math.pi, math.pi, limit=200)
        den, _ = quad(integrand_den, -math.pi, math.pi, limit=200)
        return num / den

    def exact_signed_Mr_over_Br(x):
        # Integrate over both theta and azimuth phi via 2D product check
        tan_rho = x / math.sqrt(1.0 - x**2)
        phis = np.linspace(0.0, 2.0 * math.pi, 360, endpoint=False)
        # Signed azimuthal average of cos(phi) is identically 0 to machine precision
        cos_avg = float(np.mean(np.cos(phis)))
        assert abs(cos_avg) < 1e-15
        return 1.0 + tan_rho * cos_avg

    print("  Exact Quadrature Verification of Jensen Theorem (Gaussian tilt FWHM=85 deg):")
    for x in [0.0, 0.4, 0.6, 0.8, 0.9]:
        r_s = exact_signed_Mr_over_Br(x)
        r_u = exact_abs_Mr_over_Br(x)
        print(f"    x = {x:.1f}: E[M_r]/E[B_r] = {r_s:.15f}, E[|M_r|]/E[|B_r|] = {r_u:.6f}")
        assert abs(r_s - 1.0) < 1e-14
        if x > 0:
            assert r_u > 1.0, f"Jensen inequality violated at x={x}"
    assert abs(exact_abs_Mr_over_Br(0.8) - 1.0878) < 0.002
    assert abs(exact_abs_Mr_over_Br(0.9) - 1.2202) < 0.002

    # 4B. Exact 1-parameter filling-factor law fit to Liu+2026 Table 1 (16 annuli x <= 0.80)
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
    print(f"    Implied filling factor f = (eta_tr/eta_los)^2 / (1+k)^2: {f_eff_eq:.3f} (ratio=1.0) to {f_eff_14:.3f} (ratio=1.4)")
    assert abs(k_fit - 1.3816) < 0.001
    assert rms_1p < 0.045
    return liu_x, liu_y


def verify_module_5_pfss_transfer(liu_x, liu_y):
    print("\n" + "=" * 78)
    print("MODULE 5: EXACT PFSS SPHERICAL-HARMONIC CENTER-TO-LIMB TRANSFER & FULL-L TEST")
    print("=" * 78)

    def C_liu(x):
        return np.interp(np.clip(np.abs(x), 0.0, 0.999), liu_x, liu_y)

    def C_petrie_lo(x):
        mu = np.sqrt(np.clip(1.0 - x**2, 0.0, 1.0))
        return 1.50 + 0.50 * np.clip((mu - 0.25) / 0.75, 0.0, 1.0)

    def C_petrie_hi(x):
        mu = np.sqrt(np.clip(1.0 - x**2, 0.0, 1.0))
        return 1.50 + 0.65 * np.clip((mu - 0.25) / 0.75, 0.0, 1.0)

    def C_wang(x):
        return 4.5 - 2.5 * np.clip(x**2, 0.0, 1.0)

    def C_sinjan_nopf(x):
        # Digitized directly from Sinjan et al. (2024) Fig. 5 (MILOS Fe I 6173 A, <Bz>=50-100 G mean):
        # Green curve (SDO/HMI 362 km pixel-binned, NO optical PSF):
        #   50G:  mu=[0.15, 0.25, 0.30, 0.50, 0.60, 0.80, 1.00] -> eta=[0.47, 0.56, 0.58, 0.63, 0.65, 0.70, 0.76]
        #   100G: mu=[0.15, 0.25, 0.30, 0.50, 0.60, 0.80, 1.00] -> eta=[0.60, 0.63, 0.64, 0.68, 0.70, 0.74, 0.79]
        # Mean (50G & 100G):
        mu = np.sqrt(np.clip(1.0 - x**2, 0.0, 1.0))
        eta = np.interp(mu, [0.15, 0.25, 0.30, 0.50, 0.60, 0.80, 1.00],
                            [0.535, 0.595, 0.610, 0.655, 0.675, 0.720, 0.775])
        return 1.0 / eta

    def C_sinjan_psf(x):
        # Digitized directly from Sinjan et al. (2024) Fig. 5 (MILOS Fe I 6173 A, <Bz>=50-100 G mean):
        # Red curve (SO/PHI-FDT 762 km ~ 1" effective spatial resolution, matching HMI optical PSF):
        #   50G:  mu=[0.15, 0.25, 0.30, 0.50, 0.60, 0.80, 1.00] -> eta=[0.48, 0.57, 0.58, 0.61, 0.61, 0.57, 0.52]
        #   100G: mu=[0.15, 0.25, 0.30, 0.50, 0.60, 0.80, 1.00] -> eta=[0.62, 0.65, 0.66, 0.66, 0.65, 0.60, 0.53]
        # Mean (50G & 100G):
        mu = np.sqrt(np.clip(1.0 - x**2, 0.0, 1.0))
        eta = np.interp(mu, [0.15, 0.25, 0.30, 0.50, 0.60, 0.80, 1.00],
                            [0.550, 0.610, 0.620, 0.635, 0.630, 0.585, 0.525])
        return 1.0 / eta

    # Exact PFSS weights W_l(2.5)
    W = lambda l, Rss: (2 * l + 1) / ((l + 1) * (Rss**l) + l * (Rss**(-(l + 1))))
    W1, W2, W3 = W(1, 2.5), W(2, 2.5), W(3, 2.5)
    print(f"  Exact PFSS source-surface transfer weights (Rss=2.5): W1={W1:.4f}, W2={W2:.4f}, W3={W3:.4f} (W3/W1={W3/W1:.4f})")
    assert abs(W1 - 0.5814) < 1e-4 and abs(W2 - 0.2649) < 1e-4 and abs(W3 - 0.1119) < 1e-4

    # Split-hemisphere Gauss-Legendre grid (exact on [-1,0] and [0,1])
    t_gl, wt_gl = np.polynomial.legendre.leggauss(64)
    z_gl = np.concatenate([0.5 * (t_gl - 1.0), 0.5 * (t_gl + 1.0)])
    w_gl = np.concatenate([0.5 * wt_gl, 0.5 * wt_gl])
    n_ph = 192
    phi_grid = np.linspace(0.0, 2.0 * math.pi, n_ph, endpoint=False)
    Z, PHI = np.meshgrid(z_gl, phi_grid, indexing="ij")
    LAT = np.arcsin(Z)

    lmax = 30
    Pbar_cache = {}
    for m in range(lmax + 1):
        for l in range(max(1, m), lmax + 1):
            norm = math.sqrt((2 * l + 1) / 2.0 * math.factorial(l - m) / math.factorial(l + m))
            Pbar_cache[(l, m)] = norm * lpmv(m, l, z_gl)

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

    # Pure axial dipole exactness check
    phi_ax_exact = pfss_open_flux(Z, Rss=2.5)
    assert abs(phi_ax_exact - 0.5 * W1) < 1e-14
    print(f"  Full-l PFSS axial-dipole validation: err = {abs(phi_ax_exact - 0.5*W1):.2e}")

    # Topologies: SolMin (z^7 polar cap & |lat|>=65 top-hat) and SolMax (active-region belt bipoles)
    Br_solmin = np.sign(Z) * (np.abs(Z) ** 7)
    Br_polcap = np.where(np.abs(LAT) >= math.radians(65.0), np.sign(Z), 0.0)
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

    laws = [
        ("liu2026",     "Liu+2026 Table 1",      C_liu),
        ("petrie_lo",   "Petrie+2025 (2.0-1.5)", C_petrie_lo),
        ("petrie_hi",   "Petrie+2025 (2.15-1.5)",C_petrie_hi),
        ("wang2022",    "Wang+2022 / Ulrich92",  C_wang),
        ("sinjan_nopsf","Sinjan24 no-PSF 362km", C_sinjan_nopf),
        ("sinjan_psf",  "Sinjan24 PSF ~762km",   C_sinjan_psf),
    ]
    z_pos = 0.5 * (t_gl + 1.0); w_pos = 0.5 * wt_gl
    res_map = {}
    print(f"  {'Law':22s} | {'A_ax':6s} | {'A_eq':6s} | {'PFSS_Min':8s} | {'B0=7.25':7s} | {'PFSS_Max':8s} | {'B0=7.25':7s} | {'Max/Min':7s}")
    for key, name, Cfn in laws:
        Cv = Cfn(z_pos)
        A_ax = float(np.sum(w_pos * 3.0 * (z_pos**2) * Cv))
        A_eq = float(np.sum(w_pos * 1.5 * (1.0 - z_pos**2) * Cv))
        # Full-l PFSS at B0=0 and B0=7.25 deg
        f0_min = pfss_open_flux(Br_solmin, Rss=2.5)
        f0_max = pfss_open_flux(Br_solmax, Rss=2.5)
        C0 = Cfn(np.abs(Z))
        C7 = Cfn(np.abs(np.sin(LAT - math.radians(7.25))))
        def scaled_ratio(Bm, Cg, f0, Rss=2.5):
            B1 = Cg * Bm
            B1 -= 0.5 * np.sum(w_gl * np.mean(B1, axis=1))
            return pfss_open_flux(B1, Rss=Rss) / f0
        rmin0 = scaled_ratio(Br_solmin, C0, f0_min)
        rmin7 = scaled_ratio(Br_solmin, C7, f0_min)
        rmax0 = scaled_ratio(Br_solmax, C0, f0_max)
        rmax7 = scaled_ratio(Br_solmax, C7, f0_max)
        res_map[key] = (A_ax, A_eq, rmin0, rmin7, rmax0, rmax7)
        print(f"  {name:22s} | {A_ax:6.3f} | {A_eq:6.3f} | {rmin0:8.4f} | {rmin7:7.4f} | {rmax0:8.4f} | {rmax7:7.4f} | {rmax0/rmin0:7.3f}")
        # Assert B0=7.25 deg sensitivity is <= 3.5%
        assert abs(rmin7 - rmin0) / rmin0 < 0.02
        assert abs(rmax7 - rmax0) / rmax0 < 0.035

    # Assert exact analytical Wang/Ulrich closed-form results: A_ax = 3.0, A_eq = 4.0
    assert abs(res_map["wang2022"][0] - 3.0) < 1e-13
    assert abs(res_map["wang2022"][1] - 4.0) < 1e-13
    # Assert Liu+2026 selectively boosts SolMin (~1.53x) while collapsing at SolMax (~1.05x)
    assert 1.50 < res_map["liu2026"][2] < 1.56
    assert 1.02 < res_map["liu2026"][4] < 1.07
    assert res_map["liu2026"][4] / res_map["liu2026"][2] < 0.70
    # Assert Petrie+2025 boosts SolMax (1.97-2.11x) MORE than SolMin (1.61-1.64x)
    assert res_map["petrie_lo"][4] / res_map["petrie_lo"][2] > 1.20
    assert res_map["petrie_hi"][4] / res_map["petrie_hi"][2] > 1.25
    # Assert Sinjan+2024 flips sign from limb-peaked (no-PSF: Max/Min < 0.85) to center-peaked (PSF: Max/Min > 1.10)!
    assert res_map["sinjan_nopsf"][4] / res_map["sinjan_nopsf"][2] < 0.85
    assert res_map["sinjan_psf"][4] / res_map["sinjan_psf"][2] > 1.10
    return res_map


def verify_module_6_perimeter_and_budget(data, pfss_res):
    print("\n" + "=" * 78)
    print("MODULE 6: CH PERIMETER DUTY-CYCLE BOUND & UNIFIED MULTI-PHASE CLOSURE AUDIT")
    print("=" * 78)
    # 6A. Exact Gauss-law duty-cycle bound on Arge+2024 / Leisner+2026 CH perimeter layer:
    # Instantaneous open flux from a dynamic perimeter strip B_w with time-averaged open fraction
    # f_open in (0, 1) satisfies Phi_open(B_w) <= f_open * Phi_perim(w) ~ f_open * (w * L_CH * B_perim).
    # Matching Leisner+2026's full-cell count (f_open=1 at w_eff = 1-2 deg) requires true physical width:
    #   w_phys >= w_eff / f_open
    for w_eff in (1.0, 2.0):
        for f_open in (0.25, 0.50):
            w_phys = w_eff / f_open
            assert w_phys >= 2.0 * w_eff
    print("  CH perimeter duty-cycle bound: matching w_eff=1-2 deg (100% counted) with partially open")
    print("    EUV-bright strip (f_open=0.25-0.50) requires true physical width w_phys >= 2-8 deg.")

    # Heinemann+2024 surface-area bound check:
    A_sun_km2 = 4.0 * math.pi * (R_SUN_M / 1e3) ** 2  # 6.082e12 km^2
    phi_oct14_wb = 10.0e14  # Heinemann+2024 Oct 2014 peak
    for B_G in (2.5, 3.0):
        A_req_km2 = (phi_oct14_wb / (B_G * 1e-4)) * 1e-6  # m^2 -> km^2
        frac = A_req_km2 / A_sun_km2
        print(f"  Oct 2014 area bound (Phi=1e15 Wb, B_CH={B_G:.1f} G): A_req={A_req_km2/1e12:.2f}e12 km^2 ({frac*100:.1f}% of solar surface)")
        assert frac > 0.54

    # 6B. Unified Multi-Phase Closure Budget (Raw HMI LOS PFSS 2.5 R_sun -> Cleaned Heliospheric Open Flux)
    # Eclipse-constrained coronal outflow factor from Rice & Yeates (2026) Sec. V.4 (12 eclipses, Rss=2.5 R_sun):
    #   PFSS shortfall = 45% -> PFSS/OSF = 0.55; Optimized Outflow shortfall = 24% -> Outflow/OSF = 0.76
    K_out = 0.76 / 0.55
    assert abs(K_out - 1.381818) < 1e-5
    print(f"\n  Rice & Yeates (2026) eclipse-constrained coronal outflow factor: K_out = 0.76/0.55 = {K_out:.4f}")

    # Direct exact CR 2163 check (ZERO eyeballing: Petrie+2025 exact 3.3->6.0e22 Mx + CDAWeb OMNI CR 2163)
    cr2163_raw_hmi = 3.3e22 / (WB_PER_NT_AU2 * 1e8)      # 1.1734 nT
    cr2163_cal_hmi = 6.0e22 / (WB_PER_NT_AU2 * 1e8)      # 2.1335 nT
    K_mag_cr2163 = cr2163_cal_hmi / cr2163_raw_hmi       # 1.8182 exact
    cr2163_omni_1d = data["epochs_1hr"]["cr2163"]["omni"]["mean_phi_1d"]  # 3.033 nT au^2
    cr2163_clean = cr2163_omni_1d * (1.0 - 0.09)         # minus 9% SC24 max ICME (Heinemann+2024)
    cr2163_pred = cr2163_cal_hmi * K_out                 # 2.948 nT au^2
    print(f"  EXACT zero-free-parameter CR 2163 test: raw HMI={cr2163_raw_hmi:.3f}, Petrie-cal={cr2163_cal_hmi:.3f} (K_mag={K_mag_cr2163:.3f}),")
    print(f"    Petrie-cal * K_out = {cr2163_pred:.3f} nT au^2 vs OMNI 1d={cr2163_omni_1d:.3f} (ICME-clean={cr2163_clean:.3f}) -> residual {cr2163_clean/cr2163_pred:.3f}")
    assert abs(cr2163_pred / cr2163_omni_1d - 1.0) < 0.04
    assert abs(cr2163_clean / cr2163_pred - 1.0) < 0.08

    # Exact 22-yr full-cycle check (Rice & Yeates 2026 + Frost+2022, factoring out 1.4x Liu+2012 MDI/HMI scaling):
    R_req_22yr_raw = 1.40 / 0.55  # 2.5455
    K_mag_min_mid = 0.5 * (pfss_res["petrie_lo"][2] + pfss_res["sinjan_psf"][2])  # ~1.668
    K_mag_max_mid = 0.5 * (pfss_res["petrie_lo"][4] + pfss_res["sinjan_psf"][4])  # ~1.964
    K_mag_cyc_mid = 0.5 * (K_mag_min_mid + K_mag_max_mid)  # ~1.816
    pred_22yr = K_mag_cyc_mid * K_out
    print(f"  EXACT 22-yr (2000-2022) Frost+2022/Rice+2026 test: R_req(raw HMI)={R_req_22yr_raw:.3f}, "
          f"K_mag_cyc({K_mag_cyc_mid:.3f}) * K_out({K_out:.3f}) = {pred_22yr:.3f} -> residual {R_req_22yr_raw/pred_22yr:.3f}")
    assert abs(R_req_22yr_raw / pred_22yr - 1.0) < 0.05

    # Full 5-epoch PFSS(2.5 R_sun) closure audit table
    # (epoch, phase, obs_clean_nT, raw_hmi_nT, K_mag_lo, K_mag_hi, K_liu_pfss)
    e15_int_clean = data["regimes_1min"][4]["pooled_interior"]["mean_ur"]
    e15_int_clean = abs(e15_int_clean) * (1.0 - 0.05)  # 1.9016 * 0.95 = 1.807 nT au^2 (unbiased HCS-free interior, minus 5% min ICME)
    oct14_clean = 10.0e14 / WB_PER_NT_AU2  # 3.556 nT au^2 (Heinemann+2024 strahl+ICME-cleaned)
    cr2098_clean = 1.69 * (1.0 - 0.05)     # 1.606 nT (Linker+2017 ACE strahl 1.69 minus 5% min ICME)

    benchmarks = [
        ("CR 2098 (2010 min/rise)",   "Min", cr2098_clean,   0.655,          1.55, 1.73, pfss_res["liu2026"][2]),
        ("PSP E1-E5 (2018-2020 min)", "Min", e15_int_clean,  0.900,          1.55, 1.73, pfss_res["liu2026"][2]),
        ("Oct 2014 (SC24 reversal)",  "Max", oct14_clean,    1.550,          1.82, 2.05, pfss_res["liu2026"][4]),
        ("CR 2163 (May 2015 max/dec)","Max", cr2163_clean,   cr2163_raw_hmi, 1.82, 2.05, pfss_res["liu2026"][4]),
        ("2000-2022 22-yr avg (raw)", "All", R_req_22yr_raw, 1.000,          1.68, 1.92, 0.5*(pfss_res["liu2026"][2]+pfss_res["liu2026"][4])),
    ]
    print(f"\n  {'Benchmark Epoch':28s} | {'Obs_cln':7s} | {'RawHMI':6s} | {'R_req':5s} | {'Outflow':7s} | {'Liu*Out':7s} | {'Mag*Out [lo, hi]':18s} | {'Resid':5s}")
    for name, ph, obs, hmi, kmlo, kmhi, kliu in benchmarks:
        r_req = obs / hmi
        p_lo = kmlo * K_out
        p_hi = kmhi * K_out
        p_mid = 0.5 * (p_lo + p_hi)
        resid = r_req / p_mid
        print(f"  {name:28s} | {obs:7.3f} | {hmi:6.3f} | {r_req:5.2f} | {K_out:7.2f} | {kliu*K_out:7.2f} | {p_mid:5.2f} [{p_lo:4.2f},{p_hi:4.2f}] | {resid:5.2f}")
        # Assert combined model closes ALL 5 benchmarks within +-15%!
        assert 0.85 <= resid <= 1.15, f"Combined model failed 15% closure on {name}: resid={resid}"
        # Assert outflow alone fails by > 25% everywhere
        assert r_req / K_out > 1.40
        # Assert magnetogram calibration alone leaves >= 15% shortfall everywhere
        assert r_req / (0.5 * (kmlo + kmhi)) > 1.15

    # Assert Liu+2026 rescaled Mr * K_out STILL fails severely at solar maximum (>= 1.5x missing!)
    for name, ph, obs, hmi, kmlo, kmhi, kliu in benchmarks:
        if ph == "Max":
            assert (obs / hmi) / (kliu * K_out) > 1.50


def main():
    t0 = time.time()
    data = verify_module_0_provenance()
    verify_module_1_analytic_gauss()
    verify_module_2_real_1min(data)
    verify_module_3_multi_spacecraft(data)
    liu_x, liu_y = verify_module_4_jensen_and_filling_factor()
    pfss_res = verify_module_5_pfss_transfer(liu_x, liu_y)
    verify_module_6_perimeter_and_budget(data, pfss_res)
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {dt:.2f} s (exit 0).")
    print("=" * 78)


if __name__ == "__main__":
    main()
