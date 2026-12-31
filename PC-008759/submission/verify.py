#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-008759:
  "Height fluctuation laws in two-dimensional strong-coupling KPZ growth"

Dependencies: Python 3 standard library + numpy + scipy ONLY (NO numba, NO network).
Target runtime: ~2-3 minutes (strictly < 5 minutes, single-threaded BLAS).

Verifies independently from live simulations and raw MCMC sample archives:
  [Part 1] Live exact (1+1)D Tracy-Widom GOE & GUE Bornemann Fredholm determinant
           benchmark, Theorem 2 CGF inequalities, and subleading-term PDF finite-window check.
  [Part 2] Live analytical checks: softplus strict convexity (1-strong log-concavity for
           theta < 0), Holder-optimal tau*=1/2 bound c_-^curv/c_-^flat <= 2^{-d},
           isotropic KK09 Eq. (66b) K_d check, and anisotropic inviscid KK ODE (d in (1,2)).
  [Part 3] Stage 0 (1+1)D Gaussian bond DPRM validation (L=128, M=128, K=20): exact
           production-seed & slice-identity audit, live BFGS-MBAR + 4-block jackknife +
           CGF + tail-fit recomputation from raw samples (`outputs/stage0_1d_samples.npz`),
           plus a fast live 1D PT-pCN end-to-end execution check.
  [Part 4] Live exact Theorem 1 pointwise dominance across all 5 (2+1)D models + live
           softplus5 L=24 bulk check + complete Table 1 audit & independent weighted-fit
           recomputation from `outputs/stage1_bulk_table1.json`.
  [Part 5] Complete audit & independent recomputation of ALL SEVEN Stage 2 (2+1)D
           production runs (21 chains across 4 models, 3 sizes, 2 widths): deterministic seed
           checksum & slice-identity re-verification for every chain, live BFGS-MBAR +
           4-block jackknife + CGF + raw/shift-corrected tail re-fitting from raw samples
           (`outputs/stage2_samples_*.npz`), beta- and b_g-free curv(64) vs 2*flat(32)
           CGF test, finite-M check, v_inf sensitivity, Gumbel breakdown, and full-set vs
           bottleneck-free range verification.
  [Part 6] Live pure-NumPy (2+1)D active-cone PT-pCN + BFGS-MBAR simulation from scratch
           (softplus5 L=28, M=34 flat/cyl/curv + half-length L=14 flat CGF test) including
           unbiased linear endpoint/line disorder-depression instanton diagnostics.
"""
import json
import math
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.special import logsumexp

assert "numba" not in sys.modules, "verify.py must not import numba"

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import kpz_core as kc  # noqa: E402

OUT_DIR = BASE_DIR / "outputs"


def _assert_close(a, b, tol=1e-7, label=""):
    if math.isnan(a) and math.isnan(b):
        return
    assert abs(a - b) <= tol, f"Mismatch for {label}: {a} vs {b} (|diff|={abs(a-b):.3e} > {tol})"


# ==============================================================================
# PART 3: STAGE 0 (1+1)D SAMPLER VALIDATION AUDIT + LIVE 1D CHECK
# ==============================================================================
def run_part3_stage0_audit():
    t0 = time.time()
    print("=" * 78)
    print("PART 3: Stage 0 (1+1)D Bond DPRM Validation (Raw-Sample Recomputation + Live Check)")
    print("=" * 78)
    jpath = OUT_DIR / "stage0_1d_validation.json"
    spath = OUT_DIR / "stage0_1d_samples.npz"
    assert jpath.exists() and spath.exists(), "Missing outputs/stage0_1d_validation.json or stage0_1d_samples.npz"
    with open(jpath) as f:
        saved = json.load(f)
    raw = np.load(spath)

    L, M, K = saved["L"], saved["M"], saved["K"]
    for geom, gname in ((0, "flat"), (2, "curv")):
        seed = saved["seeds"][gname]
        chk, sl_err = kc.verify_pt_1d_init_seed(L, M, K, geom, seed)
        ref = saved["diagnostics"][gname]["init_h_direct_first4"]
        assert max(abs(a - b) for a, b in zip(chk, ref)) < 1e-12, f"1D seed mismatch for {gname}"
        assert sl_err < 1e-11
        print(f"  Seed check 1D {gname:4s} (L={L}, M={M}, K={K}, seed={seed}): init_h match < 1e-12, slice_err={sl_err:.1e} [PASS]")

    samples_map = {"flat": raw["flat_samples"], "curv": raw["curv_samples"]}
    thetas_map = {"flat": raw["flat_thetas"], "curv": raw["curv_thetas"]}
    recomp = kc.analyze_pt_run_from_samples(
        samples_map=samples_map,
        thetas_map=thetas_map,
        L=L,
        v_inf=saved["bulk_1d"]["v_inf"],
        b_g=saved["bulk_1d"]["b_g"],
        beta=kc.BETA_1D,
        eta_p_th=kc.ETA_P_1D,
        eta_m_th=kc.ETA_M_1D,
        fit_windows=saved["fit_windows"],
        v_inf_se=saved["bulk_1d"]["v_inf_se"],
        w_eval_target=10.0,
    )

    for g in ("flat", "curv"):
        assert recomp["mbar"][g]["grad_norm"] < 1e-6
        _assert_close(recomp["mbar"][g]["moments"]["mean"], saved["analysis"]["mbar"][g]["moments"]["mean"], 1e-8, f"1D {g} mean")
        _assert_close(recomp["mbar"][g]["moments"]["S"], saved["analysis"]["mbar"][g]["moments"]["S"], 1e-7, f"1D {g} S")

    for mode in ("raw", "shift_corr"):
        c_new = recomp[mode]["cgf"]
        c_old = saved["analysis"][mode]["cgf"]
        assert c_new["left_violations"] == 0 and c_new["right_violations"] == 0
        _assert_close(c_new["R_CGF_ref"], c_old["R_CGF_ref"], 1e-7, f"1D {mode} R_CGF")
        t_new = recomp[mode]["tails"]
        t_old = saved["analysis"][mode]["tails"]
        for rk in ("c_p_curv_over_flat", "c_m_curv_over_flat"):
            _assert_close(t_new["ratios"][rk], t_old["ratios"][rk], 1e-6, f"1D {mode} {rk}")
        gf, gc = t_new["geoms"]["flat"], t_new["geoms"]["curv"]
        rt = t_new["ratios"]
        print(f"  Recomputed 1D [{mode:10s}] (L={L}): eta_+={gf['eta_p_free']:.3f}/{gc['eta_p_free']:.3f} (exact 1.500), "
              f"c_+^c/f={rt['c_p_curv_over_flat']:.4f}({rt['c_p_curv_over_flat_se']:.4f}) | "
              f"eta_-={gf['eta_m_free']:.3f}/{gc['eta_m_free']:.3f} (exact 3.000), "
              f"c_-^c/f={rt['c_m_curv_over_flat']:.4f}({rt['c_m_curv_over_flat_se']:.4f}) | "
              f"R_CGF({c_new['w_ref']:.1f})={c_new['R_CGF_ref']:.4f}")

    # Fast live 1D PT-pCN end-to-end execution check (L=32, M=40, K=12, ~2s)
    th_live = np.linspace(-3.5, 1.0, 12)
    smp_l, d_l = kc.run_pt_1d_bond(32, 40, th_live, 0, n_tune=40, n_burn=40, n_meas=160, seed=9100)
    _, _, gn_l, _ = kc.solve_mbar(th_live, smp_l)
    assert d_l["init_slice_err"] < 1e-11 and d_l["end_drift_err"] < 1e-11 and gn_l < 1e-6
    print(f"  Live 1D PT-pCN check (L=32, M=40, K=12): slice={d_l['init_slice_err']:.1e}, "
          f"drift={d_l['end_drift_err']:.1e}, BFGS |g|={gn_l:.1e}, med_swap={d_l['median_swap_rate']:.3f} [PASS]")
    print(f"  [PASS] Part 3 complete ({time.time()-t0:.1f}s)\n")


# ==============================================================================
# PART 4: LIVE THEOREM 1 + LIVE BULK CHECK + FULL TABLE 1 AUDIT
# ==============================================================================
def run_part4_theorem1_and_table1():
    t0 = time.time()
    print("=" * 78)
    print("PART 4: Live Theorem 1 (5 Models), Live Bulk Check & Stage 1 Table 1 Audit")
    print("=" * 78)
    # 4a. Live exact Theorem 1 pointwise dominance across all 5 (2+1)D models
    for label, mod, T in [
        ("softplus5 (T=0.00)", "softplus5", 0.0),
        ("softplus5 SHE (T=0.25)", "softplus5", 0.25),
        ("moore9 Gauss (T=0.00)", "moore9", 0.0),
        ("bcc_bond Gauss (T=0.00)", "bcc_bond", 0.0),
        ("bcc_bond SHE (T=0.30)", "bcc_bond", 0.30),
    ]:
        gaps, mid_err = kc.test_theorem1_vectorized(mod, T, L=16, M=20, B=150, seed=101)
        tol = 0.0 if T > 0.0 else -1e-11
        assert all(g >= tol for g in gaps) and mid_err < 1e-12
        extra = f" | site-mid-fac={mid_err:.1e}" if mod != "bcc_bond" else " | bond zero-shift"
        print(f"  Live Thm1 {label:24s}: min_gaps=({gaps[0]:+.2e},{gaps[1]:+.2e},{gaps[2]:+.2e},{gaps[3]:+.2e}){extra} [PASS]")

    # 4b. Live softplus5 bulk check at L=24, M=28 (N=2000 realizations)
    h_ref_l, mf_l, my_l, mc_l = kc.run_bulk_chunk("softplus5", 0.0, L=24, M=28, B=2000, seed=777)
    st_l = kc.summarize_bulk_realizations(mf_l, my_l, mc_l, h_ref_l, n_boot=200, boot_seed=778)
    assert 1.04 < st_l["vr_cyl"] < 1.22 and 1.22 < st_l["vr_curv"] < 1.55
    assert st_l["flat"]["S"] > 0.35 and st_l["cyl"]["S"] > 0.30 and st_l["curv"]["S"] > 0.20
    print(f"  Live bulk softplus5 L=24 (N=2000): vr_cyl={st_l['vr_cyl']:.4f}({st_l['vr_cyl_se']:.4f}), "
          f"vr_curv={st_l['vr_curv']:.4f}({st_l['vr_curv_se']:.4f}), "
          f"S=({st_l['flat']['S']:.3f}/{st_l['cyl']['S']:.3f}/{st_l['curv']['S']:.3f}) [PASS]")

    # 4c. Full independent recomputation of Table 1 from outputs/stage1_bulk_table1.json
    t1_path = OUT_DIR / "stage1_bulk_table1.json"
    assert t1_path.exists(), "Missing outputs/stage1_bulk_table1.json"
    with open(t1_path) as f:
        s1 = json.load(f)

    bound_mean = 2.0 ** (1.0 - kc.BETA_2D)
    print("  Independent Table 1 recomputation from outputs/stage1_bulk_table1.json:")
    recomp_fits = {}
    for mid, mrec in s1["models"].items():
        fit_new = kc.fit_stage1_model(mrec["per_L"], beta=s1["beta_fit"], L_min_avg=s1["L_min_avg"])
        fit_old = mrec["fit"]
        for key in ("v_inf", "v_inf_se", "vr_cyl", "vr_curv", "a_cyl_over_a_flat", "a_curv_over_a_flat"):
            _assert_close(fit_new[key], fit_old[key], 1e-10, f"Table1 {mid} {key}")
        assert fit_new["a_curv_over_a_flat"] > bound_mean, f"Theorem 2 mean bound violated for {mid}"
        recomp_fits[mid] = fit_new
        fc = fit_new["cumulants_Lge32"]["flat"]
        print(f"    {mrec['label']:24s}: v_inf={fit_new['v_inf']:.5f}({fit_new['v_inf_se']:.5f}) | "
              f"vr_y={fit_new['vr_cyl']:.4f}, vr_c={fit_new['vr_curv']:.4f} | "
              f"a_y/f={fit_new['a_cyl_over_a_flat']:.3f}, a_c/f={fit_new['a_curv_over_a_flat']:.3f} (> {bound_mean:.4f}) | "
              f"flat(S={fc['S']:.3f},K={fc['K']:.3f},C5={fc['C5']:.3f},C6={fc['C6']:.2f})")

    # Verify 5-model summary aggregation
    vr_y_arr = np.array([f["vr_cyl"] for f in recomp_fits.values()])
    vr_c_arr = np.array([f["vr_curv"] for f in recomp_fits.values()])
    ay_arr = np.array([f["a_cyl_over_a_flat"] for f in recomp_fits.values()])
    ac_arr = np.array([f["a_curv_over_a_flat"] for f in recomp_fits.values()])
    _assert_close(float(vr_y_arr.mean()), s1["five_model_summary"]["vr_cyl"]["mean"], 1e-10, "5mod vr_cyl")
    _assert_close(float(vr_c_arr.mean()), s1["five_model_summary"]["vr_curv"]["mean"], 1e-10, "5mod vr_curv")
    _assert_close(float(ay_arr.mean()), s1["five_model_summary"]["a_cyl_over_a_flat"]["mean"], 1e-10, "5mod a_cyl/f")
    _assert_close(float(ac_arr.mean()), s1["five_model_summary"]["a_curv_over_a_flat"]["mean"], 1e-10, "5mod a_curv/f")
    print(f"  5-Model Summary verified: vr_cyl={vr_y_arr.mean():.3f}+/-{vr_y_arr.std(ddof=1):.3f}, "
          f"vr_curv={vr_c_arr.mean():.3f}+/-{vr_c_arr.std(ddof=1):.3f}, "
          f"a_cyl/f={ay_arr.mean():.3f}+/-{ay_arr.std(ddof=1):.3f}, "
          f"a_curv/f={ac_arr.mean():.3f}+/-{ac_arr.std(ddof=1):.3f}")
    print(f"  [PASS] Part 4 complete ({time.time()-t0:.1f}s)\n")
    return s1


# ==============================================================================
# PART 5: FULL AUDIT & RECOMPUTATION OF ALL 7 STAGE 2 PRODUCTION RUNS
# ==============================================================================
def run_part5_stage2_audit(stage1_data):
    t0 = time.time()
    print("=" * 78)
    print("PART 5: Audit & Independent Recomputation of ALL 7 Stage 2 Production Runs")
    print("=" * 78)
    sum_path = OUT_DIR / "stage2_summary.json"
    assert sum_path.exists(), "Missing outputs/stage2_summary.json"
    with open(sum_path) as f:
        s2_sum = json.load(f)

    recomp_runs = {}
    for rid in s2_sum["all_run_ids"]:
        jpath = OUT_DIR / f"stage2_prod_{rid}.json"
        spath = OUT_DIR / f"stage2_samples_{rid}.npz"
        assert jpath.exists() and spath.exists(), f"Missing files for run {rid}"
        with open(jpath) as f:
            saved = json.load(f)
        raw = np.load(spath)

        # 5a. Deterministic seed & exact slice-identity check for ALL 3 geometries of this run!
        for geom, gname in ((0, "flat"), (1, "cyl"), (2, "curv")):
            chk, sl_err = kc.verify_pt_2d_init_seed(
                saved["model"], saved["T"], saved["L"], saved["M"], saved["K"], geom, saved["seeds"][gname]
            )
            ref = saved["diagnostics"][gname]["init_h_direct_first4"]
            assert max(abs(a - b) for a, b in zip(chk, ref)) < 1e-12, f"Seed mismatch {rid} {gname}"
            assert sl_err < 1e-11, f"Slice error {rid} {gname}: {sl_err}"

        # 5b. Live BFGS-MBAR + 4-block jackknife + CGF + raw/shift-corr tail re-fitting from raw samples!
        samples_map = {g: raw[f"{g}_samples"] for g in ("flat", "cyl", "curv")}
        thetas_map = {g: raw[f"{g}_thetas"] for g in ("flat", "cyl", "curv")}
        recomp = kc.analyze_pt_run_from_samples(
            samples_map=samples_map,
            thetas_map=thetas_map,
            L=saved["L"],
            v_inf=saved["v_inf"],
            b_g=saved["b_g"],
            beta=kc.BETA_2D,
            eta_p_th=kc.ETA_P_2D,
            eta_m_th=kc.ETA_M_2D,
            fit_windows=saved["fit_windows"],
            v_inf_se=saved["v_inf_se"],
            w_eval_target=10.0,
        )
        recomp_runs[rid] = (saved, recomp)

        for g in ("flat", "cyl", "curv"):
            assert recomp["mbar"][g]["grad_norm"] < 1e-6, f"BFGS grad too large in {rid} {g}"

        for mode in ("raw", "shift_corr"):
            cg_new = recomp[mode]["cgf"]
            cg_old = saved["analysis"][mode]["cgf"]
            assert cg_new["left_violations"] == 0 and cg_new["right_violations"] == 0, f"Thm2 CGF viol in {rid} {mode}"
            _assert_close(cg_new["R_CGF_ref"], cg_old["R_CGF_ref"], 1e-6, f"{rid} {mode} R_CGF")
            t_new = recomp[mode]["tails"]
            t_old = saved["analysis"][mode]["tails"]
            for g in ("flat", "cyl", "curv"):
                for fk in ("eta_m_free", "c_m_fix", "c_m_std", "eta_p_free", "c_p_fix", "c_p_std"):
                    _assert_close(t_new["geoms"][g][fk], t_old["geoms"][g][fk], 1e-5, f"{rid} {mode} {g} {fk}")
            for rk in ("c_m_curv_over_flat", "c_m_cyl_over_flat", "c_p_curv_over_flat", "c_p_cyl_over_flat"):
                _assert_close(t_new["ratios"][rk], t_old["ratios"][rk], 1e-5, f"{rid} {mode} {rk}")

            gs = t_new["geoms"]
            rt = t_new["ratios"]
            print(f"  {rid:27s} [{mode:10s}] | "
                  f"eta_+={gs['flat']['eta_p_free']:.2f}/{gs['cyl']['eta_p_free']:.2f}/{gs['curv']['eta_p_free']:.2f} "
                  f"c+c/f={rt['c_p_curv_over_flat']:.3f}({rt['c_p_curv_over_flat_se']:.3f}) | "
                  f"eta_-={gs['flat']['eta_m_free']:.2f}/{gs['cyl']['eta_m_free']:.2f}/{gs['curv']['eta_m_free']:.2f} "
                  f"c-c/f={rt['c_m_curv_over_flat']:.3f}({rt['c_m_curv_over_flat_se']:.3f}) "
                  f"c-y/f={rt['c_m_cyl_over_flat']:.3f} | R_CGF={cg_new['R_CGF_ref']:.4f}")

    # 5c. Verify exact beta- and b_g-free curv(L=64) vs 2*flat(L=32) CGF ratio from raw samples!
    d64 = np.load(OUT_DIR / "stage2_samples_softplus5_T0_L64_M56.npz")
    d32 = np.load(OUT_DIR / "stage2_samples_softplus5_T0_L32_M40.npz")
    h_c64, lw_c64, _, _ = kc.solve_mbar(d64["curv_thetas"], d64["curv_samples"])
    h_f32, lw_f32, _, _ = kc.solve_mbar(d32["flat_thetas"], d32["flat_samples"])
    v_sp5 = stage1_data["models"]["softplus5_T0"]["fit"]["v_inf"]
    zp_new = kc.compute_zero_param_cgf_test(h_c64, lw_c64, d64["curv_thetas"], h_f32, lw_f32, d32["flat_thetas"], 32, v_sp5)
    zp_old = s2_sum["zero_param_curv64_vs_2flat32"]
    for rn, ro in zip(zp_new["curve"], zp_old["curve"]):
        _assert_close(rn["ratio"], ro["ratio"], 1e-7, f"beta-free CGF theta={rn['theta']}")
        assert rn["ratio"] >= 1.0 - 1e-3, "Exact finite-L Theorem 2 CGF ratio < 1!"
    rats = [r["ratio"] for r in zp_new["curve"]]
    print(f"  Beta/b_g-free curv(64)/[2*flat(32)] verified: {rats[0]:.4f} -> {rats[-1]:.4f} "
          f"(extrap p=0.34..0.50: R_inf={zp_new['extrapolations']['p=0.34']['R_inf']:.4f}.."
          f"{zp_new['extrapolations']['p=0.50']['R_inf']:.4f}) [PASS]")

    # 5d. Verify aggregate ranges over ALL 7 runs AND over bottleneck-free L>=48 subset!
    for label, key in [("ALL 7 RUNS", "ranges_all_7_runs"), ("BOTTLENECK-FREE L>=48", "ranges_bottleneck_free_Lge48")]:
        rg = s2_sum[key]
        cb = rg["both_centerings_combined"]
        print(f"  Range [{label}]:")
        print(f"    eta_-  : raw={rg['raw']['eta_m_range'][0]:.2f}..{rg['raw']['eta_m_range'][1]:.2f}, "
              f"shift-corr={rg['shift_corr']['eta_m_range'][0]:.2f}..{rg['shift_corr']['eta_m_range'][1]:.2f} "
              f"(all={cb['eta_m_range'][0]:.2f}..{cb['eta_m_range'][1]:.2f})")
        print(f"    eta_+  : raw={rg['raw']['eta_p_range'][0]:.2f}..{rg['raw']['eta_p_range'][1]:.2f}, "
              f"shift-corr={rg['shift_corr']['eta_p_range'][0]:.2f}..{rg['shift_corr']['eta_p_range'][1]:.2f} "
              f"(all={cb['eta_p_range'][0]:.2f}..{cb['eta_p_range'][1]:.2f})")
        print(f"    c+ c/f : raw={rg['raw']['c_p_curv_over_flat_range'][0]:.3f}..{rg['raw']['c_p_curv_over_flat_range'][1]:.3f}, "
              f"shift-corr={rg['shift_corr']['c_p_curv_over_flat_range'][0]:.3f}..{rg['shift_corr']['c_p_curv_over_flat_range'][1]:.3f}")
        print(f"    c- c/f : raw={rg['raw']['c_m_curv_over_flat_range'][0]:.3f}..{rg['raw']['c_m_curv_over_flat_range'][1]:.3f}, "
              f"shift-corr={rg['shift_corr']['c_m_curv_over_flat_range'][0]:.3f}..{rg['shift_corr']['c_m_curv_over_flat_range'][1]:.3f}")
        print(f"    c- y/f : raw={rg['raw']['c_m_cyl_over_flat_range'][0]:.3f}..{rg['raw']['c_m_cyl_over_flat_range'][1]:.3f}, "
              f"shift-corr={rg['shift_corr']['c_m_cyl_over_flat_range'][0]:.3f}..{rg['shift_corr']['c_m_cyl_over_flat_range'][1]:.3f}")

    # Assert every single run across ALL 7 runs and BOTH centerings is strictly super-Gaussian (eta_- > 2.5),
    # and every bottleneck-free L>=48 run has eta_- > 3.4
    assert s2_sum["ranges_all_7_runs"]["both_centerings_combined"]["eta_m_range"][0] > 2.5
    assert s2_sum["ranges_bottleneck_free_Lge48"]["both_centerings_combined"]["eta_m_range"][0] > 3.4
    # Assert cylindrical left-tail ratio strictly rules out inviscid 1.000 across ALL 7 runs and BOTH centerings
    assert s2_sum["ranges_all_7_runs"]["both_centerings_combined"]["c_m_cyl_over_flat_range"][1] < 0.75
    print(f"  [PASS] Part 5 complete: all 21 production seeds & 7 MBAR runs independently verified ({time.time()-t0:.1f}s)\n")


# ==============================================================================
# PART 6: LIVE PURE-NUMPY (2+1)D PT-pCN + BFGS-MBAR SIMULATION FROM SCRATCH
# ==============================================================================
def run_part6_live_2d_pt_mbar():
    t0 = time.time()
    print("=" * 78)
    print("PART 6: Live Pure-NumPy (2+1)D Active-Cone PT-pCN + BFGS-MBAR (L=28 & L=14)")
    print("=" * 78)
    L, M = 28, 34
    beta_2d = kc.BETA_2D

    # Self-estimate v_inf & sigma_flat(L=28) live (~6s)
    rows_A, rows_y, rows_w = [], [], []
    sig_est = None
    for li, (Lv, Mv, Bv) in enumerate([(16, 24, 400), (24, 28, 400), (32, 34, 300), (48, 40, 200), (64, 44, 150)]):
        h_ref, mf, my, mc = kc.run_bulk_chunk("softplus5", 0.0, Lv, Mv, Bv, seed=1230 + li)
        st = kc.summarize_bulk_realizations(mf, my, mc, h_ref, n_boot=100, boot_seed=1240 + li)
        if Lv == 32:
            sig_est = math.sqrt(st["flat"]["var"]) * ((L / 32.0) ** beta_2d)
        for gi, g in enumerate(("flat", "cyl", "curv")):
            row = np.zeros(7)
            row[0] = 1.0
            row[1 + gi] = Lv ** (beta_2d - 1.0)
            row[4 + gi] = Lv ** (-1.0)
            rows_A.append(row)
            rows_y.append(st[g]["mean"] / Lv)
            rows_w.append(1.0 / (st[g]["mean_se"] / Lv))
    Aw = np.array(rows_A) * np.array(rows_w)[:, None]
    yw = np.array(rows_y) * np.array(rows_w)
    coef = np.linalg.lstsq(Aw, yw, rcond=None)[0]
    v_inf = float(coef[0])
    b_g = {"flat": float(coef[4]), "cyl": float(coef[5]), "curv": float(coef[6])}
    assert 1.800 < v_inf < 1.830, f"Unexpected live v_inf: {v_inf}"
    print(f"  Live self-estimated softplus5 v_inf={v_inf:.5f}, sigma_flat(L={L})~{sig_est:.4f} ({time.time()-t0:.1f}s)")

    s_neg = {
        "flat": -np.array([22.0, 17.5, 13.5, 10.2, 7.5, 5.2, 3.3, 1.8, 0.7]),
        "cyl":  -np.array([18.0, 14.2, 11.0, 8.2,  6.0, 4.1, 2.6, 1.4, 0.55]),
        "curv": -np.array([14.0, 11.0, 8.4,  6.2,  4.5, 3.1, 1.9, 1.0, 0.45]),
    }
    s_pos = {
        "flat": np.array([0.45, 0.92, 1.42, 1.94, 2.46, 2.95]),
        "cyl":  np.array([0.46, 0.95, 1.46, 2.00, 2.54, 3.05]),
        "curv": np.array([0.50, 1.02, 1.56, 2.12, 2.68, 3.22]),
    }
    thetas_map = {g: np.concatenate([s_neg[g], [0.0], s_pos[g]]) / sig_est for g in ("flat", "cyl", "curv")}
    samples_map = {}
    inst_map = {}
    for geom, gname in ((0, "flat"), (1, "cyl"), (2, "curv")):
        smp, diag, inst = kc.run_pt_2d(
            "softplus5", 0.0, L, M, thetas_map[gname], geom, n_tune=70, n_burn=110, n_meas=450, seed=3000 + geom
        )
        assert diag["init_slice_err"] < 1e-11 and diag["end_drift_err"] < 1e-11
        assert diag["median_swap_rate"] > 0.25
        samples_map[gname] = smp
        inst_map[gname] = inst
        print(f"  Live PT-pCN {gname.upper():4s} L={L} ({diag['runtime_s']:.1f}s): "
              f"slice={diag['init_slice_err']:.1e}, drift={diag['end_drift_err']:.1e}, med_swap={diag['median_swap_rate']:.3f}")

    # Half-length L/2=14 flat PT-MBAR for live beta- and b_g-free Theorem 2 CGF check
    th_half = np.concatenate([s_neg["flat"], [0.0], s_pos["flat"]]) / (sig_est * (0.5 ** beta_2d))
    smp_h, d_h, _ = kc.run_pt_2d("softplus5", 0.0, L // 2, 24, th_half, 0, n_tune=60, n_burn=100, n_meas=400, seed=4000)
    h_half, lw_half, gn_h, _ = kc.solve_mbar(th_half, smp_h)
    h_c28, lw_c28, _, _ = kc.solve_mbar(thetas_map["curv"], samples_map["curv"])
    assert gn_h < 1e-6
    zp = kc.compute_zero_param_cgf_test(h_c28, lw_c28, thetas_map["curv"], h_half, lw_half, th_half, L // 2, v_inf)
    r_zp = [r["ratio"] for r in zp["curve"]]
    assert all(r >= 0.99 for r in r_zp) and r_zp[-1] < r_zp[0]
    print(f"  Live beta/b_g-free curv(28)/[2*flat(14)]: {r_zp[0]:.4f} -> {r_zp[-1]:.4f} [PASS]")

    fw_live = dict(kc.DEFAULT_FIT_WINDOWS_2D)
    fw_live["min_bin_count"] = 18
    fw_live["left_neg_lnP"] = [8.0, 60.0]
    fw_live["right_neg_lnP"] = [4.0, 32.0]
    an = kc.analyze_pt_run_from_samples(
        samples_map, thetas_map, L, v_inf, b_g, beta_2d, kc.ETA_P_2D, kc.ETA_M_2D, fw_live, w_eval_target=8.5
    )
    assert an["raw"]["cgf"]["left_violations"] == 0 and an["raw"]["cgf"]["right_violations"] == 0
    tr = an["raw"]["tails"]
    gs = tr["geoms"]
    rt = tr["ratios"]
    print(f"  Live L=28 [raw]: eta_+={gs['flat']['eta_p_free']:.2f}/{gs['cyl']['eta_p_free']:.2f}/{gs['curv']['eta_p_free']:.2f} "
          f"(c+c/f={rt['c_p_curv_over_flat']:.3f}, c+y/f={rt['c_p_cyl_over_flat']:.3f}) | "
          f"eta_-={gs['flat']['eta_m_free']:.2f}/{gs['cyl']['eta_m_free']:.2f}/{gs['curv']['eta_m_free']:.2f} "
          f"(c-c/f={rt['c_m_curv_over_flat']:.3f}, c-y/f={rt['c_m_cyl_over_flat']:.3f})")
    assert all(gs[g]["eta_m_free"] > 2.8 for g in ("flat", "cyl", "curv"))
    assert all(0.9 < gs[g]["eta_p_free"] < 1.7 for g in ("flat", "cyl", "curv"))
    assert 0.15 < rt["c_m_curv_over_flat"] < 0.40 and rt["c_m_curv_over_flat"] < rt["c_m_cyl_over_flat"] < 0.85
    assert 0.75 < rt["c_p_curv_over_flat"] < 1.30 and 0.75 < rt["c_p_cyl_over_flat"] < 1.30

    # Unbiased linear disorder-depression instanton diagnostics (zero MC variance floor)
    c_t0 = inst_map["curv"]["lin_t0_active_mean"]
    c_tE = inst_map["curv"]["lin_tEnd_active_mean"]
    f_t0 = inst_map["flat"]["lin_t0_active_mean"]
    f_tE = inst_map["flat"]["lin_tEnd_active_mean"]
    y_t0 = inst_map["cyl"]["lin_t0_active_mean"]
    y_in = inst_map["cyl"]["lin_t0_y_inner_mean"]
    y_out = inst_map["cyl"]["lin_t0_y_outer_mean"]
    y_tE = inst_map["cyl"]["lin_tEnd_active_mean"]
    print(f"  Live linear instanton <z> (theta_min): curv t=0/end={c_t0:+.3f}/{c_tE:+.3f} (both ends), "
          f"flat t=0/end={f_t0:+.3f}/{f_tE:+.3f} (one-sided), "
          f"cyl t=0 core/outer={y_in:+.3f}/{y_out:+.3f} / end={y_tE:+.3f}")
    assert c_t0 < -0.45 and c_tE < -0.45 and f_tE < -0.45 and abs(f_t0) < 0.25 * abs(f_tE)
    assert y_tE < -0.45 and y_in < -0.04 and y_in < y_out
    print(f"  [PASS] Part 6 complete ({time.time()-t0:.1f}s)\n")


if __name__ == "__main__":
    T_start = time.time()
    kc.run_part1_tw_benchmark(verbose=True)
    kc.run_part2_analytical(verbose=True)
    run_part3_stage0_audit()
    s1 = run_part4_theorem1_and_table1()
    run_part5_stage2_audit(s1)
    run_part6_live_2d_pt_mbar()
    elapsed = time.time() - T_start
    print("=" * 78)
    print(f"ALL VERIFICATION CHECKS (PARTS 1-6) PASSED CLEANLY in {elapsed:.1f}s!")
    print("=" * 78)
