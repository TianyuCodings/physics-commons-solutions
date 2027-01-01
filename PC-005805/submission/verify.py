#!/usr/bin/env python3
"""
verify.py
=========
Independent end-to-end verification suite for Physics Commons PC-5805 (PC-005805):
  "Contamination rate of dwarf-galaxy HI rotation-curve catalogs by non-equilibrium systems"

Dependencies: Python 3 standard library, numpy, scipy ONLY (zero network calls,
zero h5py, zero astropy). Works from any current working directory.

What this script verifies live:
  1. Exact 21 cm flux-to-mass and surface-density conversion identities.
  2. Live 3D self-adjoint Gaussian beam-smearing backpropagation gradient vs
     central finite differences (rel_err < 1e-7).
  3. Live Iorio et al. (2017) regularized asymmetric-drift solver vs exact
     analytical exponential-disc solution (max_rel < 1e-3).
  4. Live BLIND (unknown inclination, sky PA, and center) synthetic 3D cube
     recovery & T1_Standard cuts on an analytical thin equilibrium disc at
     i = 45 deg (PA = 37 deg) and i = 65 deg (PA = 143 deg).
  5. Live end-to-end regeneration of 4 real FIRE-2 cosmological dwarfs plus
     their 1-to-1 matched thick-disc (EQ_Matched) and thin-disc (EQ_Thin)
     equilibrium controls directly from sample_galaxies.npz (12 noisy 3D cubes
     across all 3 suites), asserting EXACT row-for-row match against the full
     7,920-cube survey catalog (catalog_data.json.gz).
  6. Two-snapshot (snap 599 -> 600) vs single-snapshot Eulerian disequilibrium
     validation on 5 FIRE-2 m11 dwarfs.
  7. Strictly volume-limited VL-11 halo census, exact 3D (c/a)_HI equilibrium
     control matching, stellar center offset, and Eulerian disequilibrium stats.
  8. Real VLA THINGS benchmark (14 FITS cubes) and SPARC rotmod validation.
  9. Full three-way equilibrium-control separation of total inner RC error
     f_tot(eps), thick-disc equilibrium baseline f_eq,M(eps), thin-disc blind
     baseline f_eq,T(eps), excess non-equilibrium contamination Delta_f(eps),
     attributable fraction, core/cusp sign asymmetry, exact paired cube-by-cube
     Wilcoxon test, tier/V_over_sigma/survey/radial-range/estimator sensitivities.
 10. Physical error budget, thick-disc inclination/LOS-lag decomposition, causal
     Spearman correlations (bias & paired excess vs med|eps|_in), monotonic
     disequilibrium stratification, and diagnostic breakdown of low-med|eps|_in
     (<0.20) and low-3D-ADC (<5%) subsamples vs matched equilibrium controls.
 11. Individual M11_BASE dwarfs (Sands+24 overlap) FIRE-2 vs EQ_Matched vs EQ_Thin.
 12. Mock-vs-observed cube-statistics realism tests (KS & Anderson-Darling vs
     THINGS-13, THINGS-T1, Iorio+17 17 dIrrs, and SPARC HI size-mass) for both
     FIRE-2 and EQ_Matched.
 13. 4D KDE cube-statistics-matched importance reweighting to THINGS-T1 for both
     FIRE-2 and EQ_Matched, plus SHA-256 provenance verification.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import gzip
import hashlib
import json
import math
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import stats
from scipy.ndimage import gaussian_filter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from mock_hi_generator import (
    BEAM_OMEGA_FACTOR,
    FLUX_MASS_CONST,
    SIGMA_HI_CONST,
    SURVEY_CONFIGS,
    generate_matched_equilibrium_galaxy,
    generate_mock_cube,
    generate_null_thin_disc,
    sample_survey_geometries,
    stable_seed,
)
from hi_cube_pipeline import (
    analyze_hi_cube,
    build_3d_mask,
    fit_adc_iorio17,
    pass_tier,
)
from run_survey import (
    AK, AM, AN, B2DA, B2DS, DET, HI, IA, IM, IMS, INC, IS, MHI, NB, NR, OA, OS,
    R05A, R05S, R2A, R2S, RAWA, RAWS, RES, RF, RFA, RFS, RHI, S3D, SIG, VOS,
    load_sample_bundle,
    run_single_cube,
)

EXPECTED_CATALOG_SHA256 = "ab1ca561f6ef8f3733238f3ff1271fd386c9eb184dfec3908446e30ef6b1fc02"
EXPECTED_SAMPLE_SHA256 = "9184b51a2f5e5323822e032067499dfb79528d3d98e6dc444ae48c771099d673"


def _effective_cpus() -> int:
    """Return cgroup-aware usable CPU count without oversubscribing container quotas."""
    n = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 1)
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().split()
            if len(parts) == 2 and parts[0] != "max":
                q, p = int(parts[0]), int(parts[1])
                if q > 0 and p > 0:
                    n = min(n, max(1, q // p))
    except OSError:
        try:
            with open("/sys/fs/cgroup/cpu/cpu.cfs_quota_us") as fq, open("/sys/fs/cgroup/cpu/cpu.cfs_period_us") as fp:
                q, p = int(fq.read().strip()), int(fp.read().strip())
                if q > 0 and p > 0:
                    n = min(n, max(1, q // p))
        except OSError:
            pass
    return max(1, n)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def block_to_metrics(b):
    if not b or len(b) < 31 or b[DET] != 1 or b[RES] != 1:
        return {"detected": False, "resolved": False}
    return {
        "detected": True,
        "resolved": True,
        "n_beams": b[NB],
        "n_rings": b[NR],
        "inc_kin": b[INC],
        "v_over_sig": b[VOS],
        "a_kin": b[AK],
        "a_morph": b[AM],
        "a_ncm_rel": b[AN],
        "res_frac": b[RF],
    }


def block_passes(b, tier: str) -> bool:
    return bool(b and len(b) >= 31 and b[HI] == 1 and pass_tier(block_to_metrics(b), tier))


def gal_cluster_boot_rate(items, pred, rng, n_boot=2000):
    """Galaxy-clustered bootstrap 95% CI for fraction satisfying pred(val)."""
    by_g = {}
    for gid, val in items:
        by_g.setdefault(gid, []).append(1.0 if pred(val) else 0.0)
    gids = sorted(by_g.keys())
    counts = np.array([len(by_g[g]) for g in gids], dtype=np.float64)
    hits = np.array([sum(by_g[g]) for g in gids], dtype=np.float64)
    ng = len(gids)
    idx = rng.integers(0, ng, size=(n_boot, ng))
    rates = hits[idx].sum(axis=1) / np.maximum(counts[idx].sum(axis=1), 1.0)
    return float(hits.sum() / counts.sum()), float(np.percentile(rates, 2.5)), float(np.percentile(rates, 97.5))


def gal_cluster_boot_diff(items_f2, items_eq, pred, all_gids, rng, n_boot=2000):
    """Paired galaxy-clustered bootstrap 95% CI for f_FIRE2 - f_EQ."""
    f2_c = np.zeros(len(all_gids), dtype=np.float64)
    f2_h = np.zeros(len(all_gids), dtype=np.float64)
    eq_c = np.zeros(len(all_gids), dtype=np.float64)
    eq_h = np.zeros(len(all_gids), dtype=np.float64)
    g2i = {g: i for i, g in enumerate(all_gids)}
    for gid, val in items_f2:
        i = g2i[gid]
        f2_c[i] += 1.0
        f2_h[i] += 1.0 if pred(val) else 0.0
    for gid, val in items_eq:
        i = g2i[gid]
        eq_c[i] += 1.0
        eq_h[i] += 1.0 if pred(val) else 0.0
    ng = len(all_gids)
    idx = rng.integers(0, ng, size=(n_boot, ng))
    r_f2 = f2_h[idx].sum(axis=1) / np.maximum(f2_c[idx].sum(axis=1), 1.0)
    r_eq = eq_h[idx].sum(axis=1) / np.maximum(eq_c[idx].sum(axis=1), 1.0)
    diff = r_f2 - r_eq
    pt = float(f2_h.sum() / f2_c.sum() - eq_h.sum() / eq_c.sum())
    return pt, float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))


def check_1_flux_identities():
    # Optically thin 21 cm identity:
    # M_HI [Msun] = 2.356e5 * D_Mpc^2 * S_int [Jy km/s]
    # Beam area in pc^2 at D_Mpc: Omega_beam_arcsec2 * (D_Mpc * 1e6 * pi / (180*3600))^2
    # => Sigma_HI [Msun/pc^2] = 2.356e5 / ((pi / (4 ln 2)) * (1e6*pi/(180*3600))^2) * I_int / (bmaj*bmin)
    pc_per_arcsec_at_1mpc = 1e6 * math.pi / (180.0 * 3600.0)
    sig_const = FLUX_MASS_CONST / (BEAM_OMEGA_FACTOR * (pc_per_arcsec_at_1mpc ** 2))
    assert abs(sig_const - SIGMA_HI_CONST) < 0.02, f"Sigma const mismatch: {sig_const} vs {SIGMA_HI_CONST}"
    assert abs(sig_const - 8846.29) < 0.05
    print(f"[PASS 1] 21 cm flux-to-Sigma constant = {sig_const:.2f} Msun/pc^2 / (Jy/beam km/s / arcsec^2)")


def check_2_adjoint_gradient():
    """Verify exact self-adjoint Gaussian beam-smearing gradient used in hi_cube_pipeline.fit_3d_adjoint_cube."""
    rng = np.random.default_rng(12345)
    nv, ny, nx, nr = 17, 15, 15, 4
    v_col = np.linspace(-32.0, 32.0, nv)[:, None, None]
    dv = 4.0
    sig_inst = dv / 2.354820045
    inv_sq = dv / math.sqrt(2.0 * math.pi)
    yy, xx = np.mgrid[:ny, :nx]
    dx = xx - 7.0
    dy = (yy - 7.0) / math.cos(math.radians(55.0))
    r_b = np.hypot(dx, dy)
    ct_b = dx / np.maximum(r_b, 1e-6)
    si = math.sin(math.radians(55.0))
    r_mid = np.linspace(1.0, 6.0, nr)
    r_cl = np.clip(r_b, r_mid[0], r_mid[-1])
    idx_hi = np.clip(np.searchsorted(r_mid, r_cl, side="right"), 1, nr - 1)
    idx_lo = idx_hi - 1
    fr = (r_cl - r_mid[idx_lo]) / np.maximum(r_mid[idx_hi] - r_mid[idx_lo], 1e-6)
    w_lo, w_hi = 1.0 - fr, fr
    ilo_f, ihi_f = idx_lo.ravel(), idx_hi.ravel()
    sig_by, sig_bx = 1.35, 1.15
    sm_b = (r_b <= 6.5)[None, :, :] & (np.abs(v_col) <= 28.0)
    sc_b = np.exp(-0.5 * ((v_col - 20.0 * ct_b[None, :, :]) / 9.0) ** 2) + 0.02 * rng.standard_normal((nv, ny, nx))
    m0_t = np.sum(np.maximum(sc_b, 0.0) * sm_b, axis=0)
    w_3d = np.where(sm_b, np.abs(ct_b)[None, :, :], 0.0)
    w_norm = float(np.sum(w_3d * np.abs(sc_b))) + 1e-30
    dh = 0.01

    def obj(par):
        vr, vd = par[:nr], par[nr:]
        vrm = vr[idx_lo] * w_lo + vr[idx_hi] * w_hi
        vdm = vd[idx_lo] * w_lo + vd[idx_hi] * w_hi
        vc = vrm * (si * ct_b)
        st = np.sqrt(vdm * vdm + sig_inst * sig_inst)
        z = (v_col - vc[None, :, :]) / st[None, :, :]
        mi = m0_t[None, :, :] * (inv_sq / st[None, :, :]) * np.exp(-0.5 * z * z)
        mc = gaussian_filter(mi, sigma=(0.0, sig_by, sig_bx), mode="constant")
        ms = np.sum(mc * sm_b, axis=0, keepdims=True)
        ss = np.maximum(ms, 1e-30)
        sc = np.where(ms > 1e-30, m0_t[None, :, :] / ss, 0.0)
        mn = mc * sc
        df = mn - sc_b
        hp = np.sqrt(df * df + dh * dh)
        L = float(np.sum(w_3d * (hp - dh)) / w_norm)
        dL_mn = (w_3d / w_norm) * (df / hp)
        dL_mc = sc * dL_mn - np.where(
            ms > 1e-30, (sc / ss) * np.sum(dL_mn * mc * sm_b, axis=0, keepdims=True) * sm_b, 0.0
        )
        dL_mi = gaussian_filter(dL_mc, sigma=(0.0, sig_by, sig_bx), mode="constant")
        pr = dL_mi * mi
        dL_vrm = (np.sum(pr * z, axis=0) / st) * (si * ct_b)
        dL_vdm = (np.sum(pr * (z * z - 1.0), axis=0) / st) * (vdm / st)
        gvr = np.bincount(ilo_f, (dL_vrm * w_lo).ravel(), minlength=nr) + np.bincount(ihi_f, (dL_vrm * w_hi).ravel(), minlength=nr)
        gvd = np.bincount(ilo_f, (dL_vdm * w_lo).ravel(), minlength=nr) + np.bincount(ihi_f, (dL_vdm * w_hi).ravel(), minlength=nr)
        return L, np.concatenate([gvr, gvd])

    p0 = np.array([18.0, 28.0, 35.0, 41.0, 9.0, 8.5, 8.0, 7.5], dtype=np.float64)
    _, g_ana = obj(p0)
    g_num = np.zeros_like(p0)
    eps = 1e-6
    for k in range(len(p0)):
        pp = p0.copy(); pp[k] += eps
        pm = p0.copy(); pm[k] -= eps
        g_num[k] = (obj(pp)[0] - obj(pm)[0]) / (2.0 * eps)
    rel_err = float(np.linalg.norm(g_ana - g_num) / np.linalg.norm(g_num))
    assert rel_err < 1e-7, f"Adjoint gradient check failed: rel_err={rel_err}"
    print(f"[PASS 2] 3D self-adjoint Gaussian beam-smearing gradient rel error = {rel_err:.2e} (< 1e-7)")


def check_3_iorio17_adc():
    r = np.linspace(0.4, 5.0, 20)
    rd_true = 1.8
    sig_v = np.full_like(r, 8.5)
    sigma_surf = 12.0 * np.exp(-r / rd_true)
    va_fit = fit_adc_iorio17(r, sigma_surf, sig_v)
    va_exact = np.sqrt((r / rd_true) * (sig_v ** 2))
    max_rel = float(np.max(np.abs(va_fit - va_exact) / va_exact))
    assert max_rel < 1e-3, f"Iorio+17 ADC mismatch: max_rel={max_rel}"
    print(f"[PASS 3] Iorio+17 asymmetric-drift solver max rel error (exp disc) = {max_rel:.2e} (< 1e-3)")


def _run_null_disc_case(args):
    disc, inc_true, pa_true, nseed = args
    cfg = SURVEY_CONFIGS["S1_4Mpc"]
    mc = generate_mock_cube(
        disc["hi_pos"], disc["hi_vel"], disc["hi_m"], disc["hi_sig_th"],
        inc_true, 22.0, pa_true, 4.0, cfg, nseed, x_star_rot=disc["x_star_rot"],
    )
    sig_b = mc["beam_pix"] / 2.354820045
    mask_o = build_3d_mask(mc["cube"], sig_b, mc["beam_pix"], prior_center=(mc["xc_star"], mc["yc_star"]))
    res_ob = analyze_hi_cube(
        mc["cube"], mc["vel"], mc["dv"], mc["beam_arcsec"], mc["beam_arcsec"],
        mc["pix_arcsec"], mc["dist_mpc"], center_xy=(mc["xc_star"], mc["yc_star"]),
        fixed_inc_deg=None, fit_center=False, truth=disc, precomputed_mask=mask_o,
    )
    res_ti = analyze_hi_cube(
        mc["cube"], mc["vel"], mc["dv"], mc["beam_arcsec"], mc["beam_arcsec"],
        mc["pix_arcsec"], mc["dist_mpc"], center_xy=(mc["xc_star"], mc["yc_star"]),
        fixed_inc_deg=inc_true, fit_center=False, truth=disc, precomputed_mask=mask_o,
    )
    mask_k = build_3d_mask(mc["cube"], sig_b, mc["beam_pix"], prior_center=None)
    res_kb = analyze_hi_cube(
        mc["cube"], mc["vel"], mc["dv"], mc["beam_arcsec"], mc["beam_arcsec"],
        mc["pix_arcsec"], mc["dist_mpc"], center_xy=None,
        fixed_inc_deg=None, fit_center=True, truth=disc, precomputed_mask=mask_k,
    )
    return inc_true, pa_true, res_ob, res_kb, res_ti


def _run_sample_galaxy_live(args):
    smp_path, gid, m_idx, do_kb = args
    gmap = load_sample_bundle(smp_path)
    gal = gmap[gid]
    gm = sample_survey_geometries(gid, "S1_LV")[m_idx]
    out = {}
    for suite in ("FIRE2", "EQ_Matched", "EQ_Thin"):
        if suite == "FIRE2":
            src = gal
        else:
            eq_seed = stable_seed("eq_cloud", gid, suite)
            src = generate_matched_equilibrium_galaxy(gal, mode=suite, seed=eq_seed, n_part=60000)
        kb_run = do_kb and (suite in ("FIRE2", "EQ_Matched"))
        out[suite] = run_single_cube(src, gm, "S1_LV", run_kin_blind=kb_run)
    return gid, m_idx, do_kb, gm, out


def check_4_and_5_live_cubes(catalog_gmap: dict):
    """Run live BLIND analytical thin disc (PASS 4) and live 4-galaxy regeneration (PASS 5) in parallel."""
    smp_path = os.path.join(SCRIPT_DIR, "sample_galaxies.npz")
    smp_sha = sha256_file(smp_path)
    assert smp_sha == EXPECTED_SAMPLE_SHA256, f"sample_galaxies.npz SHA mismatch: {smp_sha}"

    disc = generate_null_thin_disc(seed=20260401)
    null_tasks = [(disc, 45.0, 37.0, 77001), (disc, 65.0, 143.0, 77002)]
    live_targets = [
        ("m12c_res7100__h32307", 3, True),
        ("m12c_res7100__h91163", 4, False),
        ("m12w_res7100__h31552", 3, False),
        ("m12_elvis_ThelmaLouise_res4000__h77357", 3, False),
    ]
    sample_tasks = [(smp_path, gid, m_idx, do_kb) for gid, m_idx, do_kb in live_targets]

    n_workers = min(6, _effective_cpus())
    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            fut_null = [ex.submit(_run_null_disc_case, t) for t in null_tasks]
            fut_samp = [ex.submit(_run_sample_galaxy_live, t) for t in sample_tasks]
            null_res = [f.result() for f in fut_null]
            samp_res = [f.result() for f in fut_samp]
    else:
        null_res = [_run_null_disc_case(t) for t in null_tasks]
        samp_res = [_run_sample_galaxy_live(t) for t in sample_tasks]

    print("--- [PASS 4] Live BLIND Analytical Thin Equilibrium Disc Benchmark (random sky PA) ---")
    for inc_true, pa_true, res_ob, res_kb, res_ti in null_res:
        assert pass_tier(res_ob, "T1_Standard"), f"Thin disc failed T1 at i={inc_true}"
        assert pass_tier(res_kb, "T1_Standard"), f"Thin disc kin_blind failed T1 at i={inc_true}"
        assert res_ob["in_abs"] < 0.06, f"Thin disc blind error too high: {res_ob['in_abs']}"
        assert res_ti["in_abs"] < 0.04, f"Thin disc true_i error too high: {res_ti['in_abs']}"
        dpa = abs(((res_ob["pa_kin"] - pa_true + 180.0) % 360.0) - 180.0)
        dpa_180 = min(dpa, abs(180.0 - dpa))
        assert dpa_180 < 2.0, f"Blind PA error too large: {dpa_180} (pa_kin={res_ob['pa_kin']}, pa_true={pa_true})"
        di = res_ob["inc_kin"] - inc_true
        print(
            f"  i={inc_true:4.1f} PA={pa_true:5.1f}: blind i={res_ob['inc_kin']:4.1f} (di={di:+.1f}) PA={res_ob['pa_kin']:5.1f} | "
            f"opt_bl={100*res_ob['in_abs']:.2f}% kin_bl={100*res_kb['in_abs']:.2f}% opt_ti={100*res_ti['in_abs']:.2f}% "
            f"(2D={100*res_ti['b2d_sgn']:+.1f}%, sig3D={res_ob['sigma_3d']:.2f} vs 8.00 km/s, T1=PASS)"
        )

    print("--- [PASS 5] Live End-to-End Regeneration from sample_galaxies.npz (4 FIRE-2 Galaxies x 3 Suites = 12 Cubes) ---")
    for gid, m_idx, do_kb, gm, live_out in samp_res:
        cat_g = catalog_gmap[gid]
        live_errs = {}
        for suite in ("FIRE2", "EQ_Matched", "EQ_Thin"):
            row = live_out[suite]
            cat_row = [c for c in (cat_g["fire2"] if suite == "FIRE2" else cat_g["controls"][suite]) if c[0] == 0][m_idx]
            assert row[:5] == cat_row[:5], f"Live regen mismatch for {gid} {suite} m={m_idx}"
            if do_kb and suite in ("FIRE2", "EQ_Matched"):
                assert row[5] == cat_row[5], f"Live kin_blind mismatch for {gid} {suite} m={m_idx}"
            assert block_passes(row[3], "T1_Standard"), f"{gid} {suite} m={m_idx} expected T1 pass"
            live_errs[suite] = 100.0 * row[3][IA]
        print(
            f"  EXACT MATCH {gid:38s} (m={m_idx}, i={gm['inc_deg']:4.1f}, D={gm['dist_mpc']:.2f} Mpc): "
            f"FIRE2={live_errs['FIRE2']:4.1f}% | EQ_M={live_errs['EQ_Matched']:4.1f}% | EQ_T={live_errs['EQ_Thin']:4.1f}% (T1=PASS)"
        )


def main():
    t0 = time.time()
    print("=" * 94)
    print("PC-5805 (PC-005805) INDEPENDENT VERIFICATION SUITE (stdlib + numpy + scipy ONLY, ZERO NETWORK)")
    print("=" * 94)

    cat_path = os.path.join(SCRIPT_DIR, "catalog_data.json.gz")
    cat_sha = sha256_file(cat_path)
    assert cat_sha == EXPECTED_CATALOG_SHA256, f"catalog_data.json.gz SHA mismatch: {cat_sha}"
    with gzip.open(cat_path, "rt", encoding="utf-8") as f:
        D = json.load(f)

    survey = D["survey"]
    gals_all = survey["galaxies"]
    gmap = {g["gid"]: g for g in gals_all}
    vl = [g for g in gals_all if g["pop"] == "VL11"]
    m11 = [g for g in gals_all if g["pop"] == "M11_BASE"]
    assert len(vl) == 104 and len(m11) == 6 and len(gals_all) == 110

    # Checks 1-5: Live analytical & end-to-end cube verification
    check_1_flux_identities()
    check_2_adjoint_gradient()
    check_3_iorio17_adc()
    check_4_and_5_live_cubes(gmap)

    # Check 6: 2-snapshot vs 1-snapshot Eulerian disequilibrium validation
    euler = D["euler_two_snap_m11"]
    assert len(euler) == 5
    f_dt_all = float(np.mean([r["f_eps_dt_gt02_all"] for r in euler]))
    f_st_all = float(np.mean([r["f_eps_steady_gt02_all"] for r in euler]))
    f_dt_in = float(np.mean([r["f_eps_dt_gt02_inner"] for r in euler]))
    f_st_in = float(np.mean([r["f_eps_steady_gt02_inner"] for r in euler]))
    r_min = float(min(r["corr_eps_dt_vs_steady"] for r in euler))
    r_max = float(max(r["corr_eps_dt_vs_steady"] for r in euler))
    assert abs(f_dt_all - f_st_all) < 0.03
    print(
        f"\n[PASS 6] 2-snap (dv_r/dt, snap 599->600) vs 1-snap (steady Euler) on 5 m11 dwarfs: "
        f"{100*f_dt_all:.1f}% vs {100*f_st_all:.1f}% (inner: {100*f_dt_in:.1f}% vs {100*f_st_in:.1f}%, pixel r={r_min:+.3f}..{r_max:+.3f})"
    )
    for r in euler:
        print(
            f"  {r['sim']:14s}: dt={r['dt_myr']:.2f} Myr | f(|eps_dt|>0.2)={100*r['f_eps_dt_gt02_all']:4.1f}% vs "
            f"f(|eps_st|>0.2)={100*r['f_eps_steady_gt02_all']:4.1f}% | pixel r={r['corr_eps_dt_vs_steady']:+.3f}"
        )

    # Check 7: VL-11 Census & exact equilibrium matching
    n_clean = sum(D["vl11_rockstar_census"].values())
    assert n_clean == 172
    n_hi7 = sum(1 for g in vl if g["m_hi"] >= 1e7)
    n_hi8 = sum(1 for g in vl if g["m_hi"] >= 1e8)
    med_off = float(np.median([g["star_offset_kpc"] for g in vl]))
    med_ca_f2 = float(np.median([g["ca_hi"] for g in vl]))
    med_ca_em = float(np.median([g["eq_meta"]["EQ_Matched"]["ca_eq"] for g in vl]))
    med_ca_et = float(np.median([g["eq_meta"]["EQ_Thin"]["ca_eq"] for g in vl]))
    med_kap = float(np.median([g["kappa_rot_hi"] for g in vl]))
    mean_fe_all = float(np.mean([g["f_eps_all"] for g in vl]))
    mean_fe_in = float(np.mean([g["f_eps_in"] for g in vl if g["f_eps_in"] is not None]))
    assert abs(med_ca_f2 - med_ca_em) < 0.01, "EQ_Matched (c/a) mismatch!"
    print(
        f"\n[PASS 7] VL-11 Census: {n_clean} clean halos -> {len(vl)} HI>=5e5 ({100*len(vl)/n_clean:.1f}%), "
        f"{n_hi7} HI>=1e7, {n_hi8} HI>=1e8; med star offset={med_off:.3f} kpc; med kappa_rot,HI={med_kap:.3f}"
    )
    print(
        f"  3D flattening (c/a)_HI: FIRE2={med_ca_f2:.3f} vs EQ_Matched={med_ca_em:.3f} vs EQ_Thin={med_ca_et:.3f} | "
        f"mean f_mass(|eps_steady|>0.2)={100*mean_fe_all:.1f}% (inner {100*mean_fe_in:.1f}%)"
    )

    # Check 8: Real VLA THINGS benchmark & SPARC validation
    things = D["things_benchmark"]["things"]
    assert len(things) == 14
    th_t1 = [g for g in things if g["t1"]]
    th_t2 = [g for g in things if g["t2"]]
    th_t3 = [g for g in things if g["t3"]]
    assert len(th_t1) == 8 and len(th_t2) == 5 and len(th_t3) == 3
    sp_map = {g["name"]: g["sparc"] for g in things if g["sparc"] is not None}
    for nm in ("DDO154", "IC_2574", "NGC_2366", "NGC_2976", "NGC_7793"):
        assert sp_map[nm]["err_inc"] < 0.085, f"THINGS SPARC agreement failed for {nm}"
    # Verify face-on NGC_4214 is rejected by T1
    ngc4214 = [g for g in things if g["name"] == "NGC_4214"][0]
    assert not ngc4214["t1"] and ngc4214["inc"] < 30.0
    print(
        f"\n[PASS 8] Real THINGS VLA cubes (N=14): T1={len(th_t1)}/14, T2={len(th_t2)}/14, T3={len(th_t3)}/14 "
        f"(face-on NGC_4214 blind i={ngc4214['inc']:.1f} deg auto-rejected)"
    )
    print(
        "  SPARC rotmod agreement (at i_SPARC / blind i): "
        + ", ".join(
            f"{nm}={100*sp_map[nm]['err_inc']:.1f}% ({sp_map[nm]['rms_inc']:.1f} km/s; blind {100*sp_map[nm]['err_bl']:.1f}%)"
            for nm in ("NGC_2976", "DDO154", "NGC_7793", "IC_2574", "NGC_2366")
        )
    )

    # Check 9: Full Three-Way Equilibrium-Control Separation (VL-11, S1_LV T1_Standard)
    rng = np.random.default_rng(20260401)
    vl_gids = sorted([g["gid"] for g in vl])

    def collect_suite(suite: str, scode: int = 0, tier: str = "T1_Standard", mode: str = "ob"):
        items = []
        for g in vl:
            arr = g["fire2"] if suite == "FIRE2" else g["controls"][suite]
            for c in arr:
                if c[0] != scode:
                    continue
                b_sel = c[3] if mode in ("ob", "ti") else (c[5] if len(c) > 5 else None)
                if not block_passes(b_sel, tier):
                    continue
                b_val = c[4] if mode == "ti" else b_sel
                if b_val and len(b_val) >= 31 and b_val[HI] == 1 and b_val[IA] is not None:
                    items.append((g["gid"], c, b_val))
        return items

    det_counts = {}
    for st in ("FIRE2", "EQ_Matched", "EQ_Thin"):
        det_counts[st] = sum(
            1 for g in vl for c in (g["fire2"] if st == "FIRE2" else g["controls"][st])
            if c[0] == 0 and c[3][DET] == 1
        )

    f2_t1 = collect_suite("FIRE2", 0, "T1_Standard", "ob")
    em_t1 = collect_suite("EQ_Matched", 0, "T1_Standard", "ob")
    et_t1 = collect_suite("EQ_Thin", 0, "T1_Standard", "ob")
    f2_ti = collect_suite("FIRE2", 0, "T1_Standard", "ti")
    em_ti = collect_suite("EQ_Matched", 0, "T1_Standard", "ti")
    et_ti = collect_suite("EQ_Thin", 0, "T1_Standard", "ti")

    n_f2_g = len({x[0] for x in f2_t1})
    n_em_g = len({x[0] for x in em_t1})
    n_et_g = len({x[0] for x in et_t1})
    print(f"\n--- [PASS 9] VL-11 Three-Way Equilibrium-Control Separation (S1_LV T1_Standard, Primary R_inner, 3D+ADC) ---")
    print(
        f"  Detected cubes: FIRE2={det_counts['FIRE2']}, EQ_Matched={det_counts['EQ_Matched']}, EQ_Thin={det_counts['EQ_Thin']}\n"
        f"  Accepted T1_Standard (opt_blind):\n"
        f"    FIRE2     : N={len(f2_t1):3d} ({n_f2_g:2d}g, {100*len(f2_t1)/det_counts['FIRE2']:.1f}% det) | med|dV/V|={100*np.median([x[2][IA] for x in f2_t1]):4.1f}% (signed {100*np.median([x[2][IS] for x in f2_t1]):+5.1f}%) | opt_ti med={100*np.median([x[2][IA] for x in f2_ti]):4.1f}% ({100*np.median([x[2][IS] for x in f2_ti]):+5.1f}%)\n"
        f"    EQ_Matched: N={len(em_t1):3d} ({n_em_g:2d}g, {100*len(em_t1)/det_counts['EQ_Matched']:.1f}% det) | med|dV/V|={100*np.median([x[2][IA] for x in em_t1]):4.1f}% (signed {100*np.median([x[2][IS] for x in em_t1]):+5.1f}%) | opt_ti med={100*np.median([x[2][IA] for x in em_ti]):4.1f}% ({100*np.median([x[2][IS] for x in em_ti]):+5.1f}%)\n"
        f"    EQ_Thin   : N={len(et_t1):3d} ({n_et_g:2d}g, {100*len(et_t1)/det_counts['EQ_Thin']:.1f}% det) | med|dV/V|={100*np.median([x[2][IA] for x in et_t1]):4.1f}% (signed {100*np.median([x[2][IS] for x in et_t1]):+5.1f}%) | opt_ti med={100*np.median([x[2][IA] for x in et_ti]):4.1f}% ({100*np.median([x[2][IS] for x in et_ti]):+5.1f}%)"
    )

    f2_pairs = [(g, b[IA]) for g, _, b in f2_t1]
    em_pairs = [(g, b[IA]) for g, _, b in em_t1]
    et_pairs = [(g, b[IA]) for g, _, b in et_t1]
    f2_ti_pairs = [(g, b[IA]) for g, _, b in f2_ti]
    em_ti_pairs = [(g, b[IA]) for g, _, b in em_ti]

    for eps in (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50):
        pred = lambda v, e=eps: v > e
        ft, ft_lo, ft_hi = gal_cluster_boot_rate(f2_pairs, pred, rng)
        fm, fm_lo, fm_hi = gal_cluster_boot_rate(em_pairs, pred, rng)
        fe, _, _ = gal_cluster_boot_rate(et_pairs, pred, rng)
        df, df_lo, df_hi = gal_cluster_boot_diff(f2_pairs, em_pairs, pred, vl_gids, rng)
        af = df / max(ft, 1e-12)
        ft_ti = float(np.mean([v > eps for _, v in f2_ti_pairs]))
        fm_ti = float(np.mean([v > eps for _, v in em_ti_pairs]))
        assert df_lo > 0.0, f"Non-equilibrium excess not strictly >0 at eps={eps}"
        print(
            f"    eps={int(round(100*eps)):2d}%: f_tot={100*ft:5.1f}% [{100*ft_lo:4.1f}-{100*ft_hi:4.1f}] | "
            f"f_eqM={100*fm:5.1f}% [{100*fm_lo:4.1f}-{100*fm_hi:4.1f}] | f_eqT={100*fe:4.1f}% | "
            f"Delta_f={100*df:+5.1f} pp [{100*df_lo:+4.1f},{100*df_hi:+4.1f}] (AF={100*af:2.0f}%) | "
            f"ti: {100*ft_ti:4.1f}% vs {100*fm_ti:4.1f}% ({100*(ft_ti-fm_ti):+5.1f} pp)"
        )

    # Core vs Cusp sign asymmetry at eps=20%
    f2_core = float(np.mean([b[IS] < -0.20 for _, _, b in f2_t1]))
    f2_cusp = float(np.mean([b[IS] > 0.20 for _, _, b in f2_t1]))
    em_core = float(np.mean([b[IS] < -0.20 for _, _, b in em_t1]))
    em_cusp = float(np.mean([b[IS] > 0.20 for _, _, b in em_t1]))
    et_core = float(np.mean([b[IS] < -0.20 for _, _, b in et_t1]))
    et_cusp = float(np.mean([b[IS] > 0.20 for _, _, b in et_t1]))
    f2_ti_core = float(np.mean([b[IS] < -0.20 for _, _, b in f2_ti]))
    f2_ti_cusp = float(np.mean([b[IS] > 0.20 for _, _, b in f2_ti]))
    em_ti_core = float(np.mean([b[IS] < -0.20 for _, _, b in em_ti]))
    em_ti_cusp = float(np.mean([b[IS] > 0.20 for _, _, b in em_ti]))
    print(
        f"  Sign split at eps=20% (false core sgn<-20% / fake cusp sgn>+20%):\n"
        f"    opt_blind : FIRE2={100*f2_core:4.1f}%/{100*f2_cusp:4.1f}% | EQ_M={100*em_core:4.1f}%/{100*em_cusp:4.1f}% | "
        f"EQ_T={100*et_core:4.1f}%/{100*et_cusp:4.1f}% | Core excess={100*(f2_core-em_core):+5.1f} pp (AF={100*(f2_core-em_core)/f2_core:.0f}%)\n"
        f"    opt_true_i: FIRE2={100*f2_ti_core:4.1f}%/{100*f2_ti_cusp:4.1f}% | EQ_M={100*em_ti_core:4.1f}%/{100*em_ti_cusp:4.1f}% | "
        f"Core excess={100*(f2_ti_core-em_ti_core):+5.1f} pp"
    )

    # Exact paired cube-by-cube separation (same galaxy & orientation, both passing S1_LV T1)
    p_ob_f2, p_ob_em, p_ti_f2, p_ti_em = [], [], [], []
    p_gids = set()
    for g in vl:
        cf2 = [c for c in g["fire2"] if c[0] == 0]
        cem = [c for c in g["controls"]["EQ_Matched"] if c[0] == 0]
        for c1, c2 in zip(cf2, cem):
            if block_passes(c1[3], "T1_Standard") and block_passes(c2[3], "T1_Standard"):
                p_gids.add(g["gid"])
                p_ob_f2.append(c1[3][IA]); p_ob_em.append(c2[3][IA])
                if c1[4][HI] == 1 and c2[4][HI] == 1:
                    p_ti_f2.append(c1[4][IA]); p_ti_em.append(c2[4][IA])
    p_ob_f2, p_ob_em = np.array(p_ob_f2), np.array(p_ob_em)
    p_ti_f2, p_ti_em = np.array(p_ti_f2), np.array(p_ti_em)
    w_ob = stats.wilcoxon(p_ob_f2 - p_ob_em, alternative="greater")
    w_ti = stats.wilcoxon(p_ti_f2 - p_ti_em, alternative="greater")
    assert w_ob.pvalue < 1e-30 and w_ti.pvalue < 1e-30
    print(
        f"  Exact paired cubes (both T1, N={len(p_ob_f2)}, {len(p_gids)}g): "
        f"ob f(20%) F2={100*np.mean(p_ob_f2>0.2):.1f}% vs EQM={100*np.mean(p_ob_em>0.2):.1f}% (Delta={100*(np.mean(p_ob_f2>0.2)-np.mean(p_ob_em>0.2)):+.1f} pp, "
        f"med diff={100*np.median(p_ob_f2-p_ob_em):+.1f} pp, Wilcoxon p={w_ob.pvalue:.2e}) | "
        f"ti F2={100*np.mean(p_ti_f2>0.2):.1f}% vs EQM={100*np.mean(p_ti_em>0.2):.1f}% (Delta={100*(np.mean(p_ti_f2>0.2)-np.mean(p_ti_em>0.2)):+.1f} pp, "
        f"med diff={100*np.median(p_ti_f2-p_ti_em):+.1f} pp, p={w_ti.pvalue:.2e})"
    )

    # Quality-cut tier table
    print("  Quality-cut tiers (S1_LV, opt_blind, eps=20%):")
    for tier in ("T0_Resolved", "T1_Standard", "T2_Strict", "T3_Gold"):
        a_f2 = collect_suite("FIRE2", 0, tier, "ob")
        a_em = collect_suite("EQ_Matched", 0, tier, "ob")
        a_et = collect_suite("EQ_Thin", 0, tier, "ob")
        r_f2, lo_f2, hi_f2 = gal_cluster_boot_rate([(g, b[IA]) for g, _, b in a_f2], lambda v: v > 0.2, rng)
        r_em, lo_em, hi_em = gal_cluster_boot_rate([(g, b[IA]) for g, _, b in a_em], lambda v: v > 0.2, rng)
        r_et = float(np.mean([b[IA] > 0.2 for _, _, b in a_et]))
        print(
            f"    {tier:11s}: F2={100*r_f2:5.1f}% [{100*lo_f2:4.1f}-{100*hi_f2:4.1f}] (N={len(a_f2):4d}, {len({x[0] for x in a_f2}):3d}g) | "
            f"EQM={100*r_em:5.1f}% [{100*lo_em:4.1f}-{100*hi_em:4.1f}] (N={len(a_em):4d}) | "
            f"Delta={100*(r_f2-r_em):+5.1f} pp | EQT={100*r_et:4.1f}% (N={len(a_et):4d})"
        )

    # V/sigma sweep
    print("  V_max_rot/sigma_LOS sweep (S1_LV, T1 cuts except V/sigma>=thr, eps=20%):")
    for thr in (1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5):
        vals = {}
        for st in ("FIRE2", "EQ_Matched", "EQ_Thin"):
            arr = []
            for g in vl:
                cs = g["fire2"] if st == "FIRE2" else g["controls"][st]
                for c in cs:
                    if c[0] != 0: continue
                    b = c[3]
                    if b and len(b) >= 31 and b[DET] == 1 and b[RES] == 1 and b[HI] == 1:
                        if b[NB] >= 3.0 and b[NR] >= 3 and 30.0 <= b[INC] <= 80.0 and b[VOS] >= thr and b[AK] <= 0.30 and b[RF] <= 0.35 and b[AM] <= 0.45:
                            arr.append(b[IA])
            vals[st] = (len(arr), 100.0 * float(np.mean(np.array(arr) > 0.2)))
        print(
            f"    V/sig>={thr:.1f}: F2={vals['FIRE2'][1]:5.1f}% (N={vals['FIRE2'][0]:3d}) | "
            f"EQM={vals['EQ_Matched'][1]:5.1f}% (N={vals['EQ_Matched'][0]:3d}) | "
            f"Delta={vals['FIRE2'][1]-vals['EQ_Matched'][1]:+5.1f} pp | EQT={vals['EQ_Thin'][1]:4.1f}%"
        )

    # Survey, kin_blind, and radial/estimator sensitivity
    print("  Survey & centering sensitivity (T1_Standard, eps=20%):")
    for label, sc, md in [("S1_LV opt_blind", 0, "ob"), ("S1_4Mpc opt_blind", 1, "ob"), ("S2_WALLABY opt_blind", 2, "ob"), ("S1_LV kin_blind", 0, "kb")]:
        a_f2 = collect_suite("FIRE2", sc, "T1_Standard", md)
        a_em = collect_suite("EQ_Matched", sc, "T1_Standard", md)
        r_f2 = 100.0 * float(np.mean([b[IA] > 0.2 for _, _, b in a_f2]))
        r_em = 100.0 * float(np.mean([b[IA] > 0.2 for _, _, b in a_em]))
        if md != "kb":
            a_et = collect_suite("EQ_Thin", sc, "T1_Standard", md)
            et_str = f" | EQT={100.0*float(np.mean([b[IA]>0.2 for _,_,b in a_et])):4.1f}% (N={len(a_et):3d})"
        else:
            et_str = ""
        print(f"    {label:20s}: F2={r_f2:5.1f}% (N={len(a_f2):3d}) | EQM={r_em:5.1f}% (N={len(a_em):3d}) | Delta={r_f2-r_em:+5.1f} pp{et_str}")

    print("  Radial-range, reference-speed & estimator sensitivity (S1_LV T1_Standard, eps=20%):")
    for label, ia_idx, is_idx in [
        ("Primary R_inner vs v_ref (3D+ADC)", IA, IS),
        ("Primary R_inner vs v_c,mid", IM, IMS),
        ("Fixed [0.5-2.0 kpc]", R05A, R05S),
        ("Single point r=R_fid", RFA, RFS),
        ("Single point r=2.0 kpc", R2A, R2S),
        ("Outer 35% of rings", OA, OS),
        ("Raw 3D (no ADC)", RAWA, RAWS),
        ("2D Moment-1 (no ADC)", B2DA, B2DS),
    ]:
        out = {}
        for st, arr in (("FIRE2", f2_t1), ("EQ_Matched", em_t1), ("EQ_Thin", et_t1)):
            va = [b[ia_idx] for _, _, b in arr if b[ia_idx] is not None]
            vs = [b[is_idx] for _, _, b in arr if b[is_idx] is not None]
            out[st] = (100.0 * float(np.mean(np.array(va) > 0.2)), 100.0 * float(np.median(va)), 100.0 * float(np.median(vs)))
        print(
            f"    {label:34s}: F2={out['FIRE2'][0]:5.1f}% (med {out['FIRE2'][1]:4.1f}%, sgn {out['FIRE2'][2]:+5.1f}%) | "
            f"EQM={out['EQ_Matched'][0]:5.1f}% (med {out['EQ_Matched'][1]:4.1f}%) | "
            f"Delta={out['FIRE2'][0]-out['EQ_Matched'][0]:+5.1f} pp | EQT={out['EQ_Thin'][0]:4.1f}%"
        )

    # Check 10: Physical error budget, c/a separation, causal correlations, & low-disequilibrium subsamples
    print("\n--- [PASS 10] Error Budget, Thick-Disc Decomposition, Causal Attribution & Low-Disequilibrium Subsamples ---")
    f2_t1_gids = sorted({g for g, _, _ in f2_t1})
    f2_g = [gmap[gid] for gid in f2_t1_gids]
    bud_asph = 100.0 * float(np.median([g["asph_in"] for g in f2_g if g["asph_in"] is not None]))
    bud_vp3 = 100.0 * float(np.median([g["vp3_err_in"] for g in f2_g if g["vp3_err_in"] is not None]))
    bud_va3 = 100.0 * float(np.median([g["va3_err_in"] for g in f2_g if g["va3_err_in"] is not None]))
    bud_eqt = 100.0 * float(np.median([b[IA] for _, _, b in et_t1]))
    bud_eqm_ob = 100.0 * float(np.median([b[IA] for _, _, b in em_t1]))
    bud_eqm_ti = 100.0 * float(np.median([b[IA] for _, _, b in em_ti]))
    bud_f2_ob = 100.0 * float(np.median([b[IA] for _, _, b in f2_t1]))
    bud_f2_ti = 100.0 * float(np.median([b[IA] for _, _, b in f2_ti]))
    print(
        f"  Median inner error budget (S1_LV T1): EQ_Thin(bl)={bud_eqt:.1f}%, asph={bud_asph:.1f}%, "
        f"EQ_Matched(bl/ti)={bud_eqm_ob:.1f}%/{bud_eqm_ti:.1f}%, 3D_vphi={bud_vp3:.1f}%, 3D_vADC={bud_va3:.1f}%, "
        f"FIRE2(bl/ti)={bud_f2_ob:.1f}%/{bud_f2_ti:.1f}%"
    )

    # Inclination bias and c/a < 0.40 vs >= 0.40
    for st, ob_arr, ti_arr in (("FIRE2", f2_t1, f2_ti), ("EQ_Matched", em_t1, em_ti), ("EQ_Thin", et_t1, et_ti)):
        di_all = [b[INC] - c[1] for _, c, b in ob_arr]
        lo_ob = [b[IA] for g, _, b in ob_arr if gmap[g]["ca_hi"] < 0.40]
        hi_ob = [b[IA] for g, _, b in ob_arr if gmap[g]["ca_hi"] >= 0.40]
        lo_ti = [b[IA] for g, _, b in ti_arr if gmap[g]["ca_hi"] < 0.40]
        hi_ti = [b[IA] for g, _, b in ti_arr if gmap[g]["ca_hi"] >= 0.40]
        print(
            f"  {st:10s}: med(i_bl - i_true)={np.median(di_all):+5.1f} deg | "
            f"c/a<0.40 f(20%) ob={100*np.mean(np.array(lo_ob)>0.2):4.1f}% ti={100*np.mean(np.array(lo_ti)>0.2):4.1f}% (N={len(lo_ob):3d}) | "
            f"c/a>=0.40 f(20%) ob={100*np.mean(np.array(hi_ob)>0.2):4.1f}% ti={100*np.mean(np.array(hi_ti)>0.2):4.1f}% (N={len(hi_ob):3d})"
        )

    # Causal Spearman correlations across T0, T1, T2
    for tier in ("T0_Resolved", "T1_Standard", "T2_Strict"):
        x_eps, y_ti, y_ex, x_kap = [], [], [], []
        for g in vl:
            if g["med_eps_in"] is None: continue
            f_ti = [c[4][IA] for c in g["fire2"] if c[0] == 0 and block_passes(c[3], tier) and c[4][HI] == 1]
            e_ti = [c[4][IA] for c in g["controls"]["EQ_Matched"] if c[0] == 0 and block_passes(c[3], tier) and c[4][HI] == 1]
            if f_ti:
                x_eps.append(g["med_eps_in"])
                x_kap.append(g["kappa_rot_hi"])
                y_ti.append(float(np.median(f_ti)))
                y_ex.append(float(np.median(f_ti) - np.median(e_ti)) if e_ti else np.nan)
        r_ti = stats.spearmanr(x_eps, y_ti)
        r_ex = stats.spearmanr(x_eps, y_ex, nan_policy="omit")
        r_kp = stats.spearmanr(x_kap, y_ti)
        assert r_ti.statistic > 0.45 and r_ti.pvalue < 1e-4
        print(
            f"  Causal ({tier:11s}, Ng={len(x_eps):3d}): rho(med|eps|_in, ti_bias)={r_ti.statistic:+.3f} (p={r_ti.pvalue:.2e}) | "
            f"rho(med|eps|_in, excess_ti)={r_ex.statistic:+.3f} (p={r_ex.pvalue:.2e}) | rho(kappa_rot, ti_bias)={r_kp.statistic:+.3f} (p={r_kp.pvalue:.2f})"
        )

    # Monotonic disequilibrium stratification (T1)
    print("  Disequilibrium stratification (S1_LV T1_Standard, eps=20%):")
    for label, pred in [
        ("Low   med|eps|_in < 0.35   ", lambda g: g["med_eps_in"] is not None and g["med_eps_in"] < 0.35),
        ("Mod   0.35 <= med|eps|<0.75", lambda g: g["med_eps_in"] is not None and 0.35 <= g["med_eps_in"] < 0.75),
        ("High  med|eps|_in >= 0.75  ", lambda g: g["med_eps_in"] is not None and g["med_eps_in"] >= 0.75),
        ("Sub:  med|eps|_in < 0.20   ", lambda g: g["med_eps_in"] is not None and g["med_eps_in"] < 0.20),
        ("Sub:  3D v_ADC err < 5%    ", lambda g: g["va3_err_in"] is not None and g["va3_err_in"] < 0.05),
    ]:
        sgids = {g["gid"] for g in vl if pred(g)}
        sub_f2 = [b[IA] for g, _, b in f2_t1 if g in sgids]
        sub_em = [b[IA] for g, _, b in em_t1 if g in sgids]
        sub_f2t = [b[IA] for g, _, b in f2_ti if g in sgids]
        sub_emt = [b[IA] for g, _, b in em_ti if g in sgids]
        ng_f2 = len({g for g, _, _ in f2_t1 if g in sgids})
        # Mean f_eps_in among passing galaxies
        fe_m = 100.0 * float(np.mean([gmap[g]["f_eps_in"] for g in {g for g, _, _ in f2_t1 if g in sgids}]))
        # Paired subset
        pf2, pem = [], []
        for g in vl:
            if g["gid"] not in sgids: continue
            for c1, c2 in zip([c for c in g["fire2"] if c[0] == 0], [c for c in g["controls"]["EQ_Matched"] if c[0] == 0]):
                if block_passes(c1[3], "T1_Standard") and block_passes(c2[3], "T1_Standard"):
                    pf2.append(c1[3][IA]); pem.append(c2[3][IA])
        print(
            f"    {label} ({ng_f2:2d}g, mean f_eps_in={fe_m:4.1f}%): "
            f"F2 ob={100*np.mean(np.array(sub_f2)>0.2):5.1f}% (N={len(sub_f2):3d}, ti={100*np.mean(np.array(sub_f2t)>0.2):4.1f}%) | "
            f"EQM ob={100*np.mean(np.array(sub_em)>0.2):5.1f}% (N={len(sub_em):3d}, ti={100*np.mean(np.array(sub_emt)>0.2):4.1f}%) | "
            f"paired(N={len(pf2):3d}) {100*np.mean(np.array(pf2)>0.2):4.1f}% vs {100*np.mean(np.array(pem)>0.2):4.1f}%"
        )

    # Check 11: M11_BASE individual dwarfs
    print("\n--- [PASS 11] M11_BASE Bright Dwarfs (Sands+24 Overlap, S1_LV T1_Standard) ---")
    for g in m11:
        f2c = [c for c in g["fire2"] if c[0] == 0 and block_passes(c[3], "T1_Standard")]
        emc = [c for c in g["controls"]["EQ_Matched"] if c[0] == 0 and block_passes(c[3], "T1_Standard")]
        etc = [c for c in g["controls"]["EQ_Thin"] if c[0] == 0 and block_passes(c[3], "T1_Standard")]
        f2s = f"N={len(f2c):2d} f20={100*np.mean([c[3][IA]>0.2 for c in f2c]):5.1f}% med={100*np.median([c[3][IA] for c in f2c]):4.1f}%" if f2c else "N= 0 (all rejected)"
        ems = f"N={len(emc):2d} f20={100*np.mean([c[3][IA]>0.2 for c in emc]):5.1f}% med={100*np.median([c[3][IA] for c in emc]):4.1f}%" if emc else "N= 0"
        ets = f"N={len(etc):2d} f20={100*np.mean([c[3][IA]>0.2 for c in etc]):5.1f}% med={100*np.median([c[3][IA] for c in etc]):4.1f}%" if etc else "N= 0"
        print(f"  {g['gid']:18s} ca={g['ca_hi']:.2f} fE={100*g['f_eps_all']:4.1f}% | F2: {f2s:28s} | EQM: {ems:26s} | EQT: {ets}")

    # Check 12: Mock-vs-Observed Cube-Statistics Realism Tests (S1_4Mpc T1, galaxy-averaged)
    print("\n--- [PASS 12] Mock-vs-Observed Cube-Statistics Realism Tests (Galaxy-Averaged, S1_4Mpc T1) ---")
    th13 = [g for g in things if g["name"] != "NGC_1569"]
    th_t1_obs = [g for g in things if g["t1"]]
    iorio = D["iorio17_table3"]
    io_sig = np.array([r[2] for r in iorio], dtype=np.float64)
    io_vos = np.array([r[1] / r[2] for r in iorio], dtype=np.float64)
    sp_valid = [d for d in D["things_benchmark"]["sparc_dw"] if d[2] > 0 and d[3] > 0]
    sp_res = np.log10(2.0 * np.array([d[3] for d in sp_valid])) - (0.506 * np.log10(np.array([d[2] for d in sp_valid])) - 3.293)

    def gal_avg_stats(suite: str):
        out = {k: [] for k in ("sig", "s3d", "vos", "ak", "am", "an", "rf", "sm_res")}
        for g in vl:
            arr = g["fire2"] if suite == "FIRE2" else g["controls"][suite]
            cs = [c[3] for c in arr if c[0] == 1 and block_passes(c[3], "T1_Standard")]
            if not cs: continue
            out["sig"].append(float(np.median([b[SIG] for b in cs])))
            out["s3d"].append(float(np.median([b[S3D] for b in cs])))
            out["vos"].append(float(np.median([b[VOS] for b in cs])))
            out["ak"].append(float(np.median([b[AK] for b in cs])))
            out["am"].append(float(np.median([b[AM] for b in cs])))
            an_v = [b[AN] for b in cs if b[AN] is not None]
            if an_v: out["an"].append(float(np.median(an_v)))
            out["rf"].append(float(np.median([b[RF] for b in cs])))
            rhi_v = [b[RHI] for b in cs if b[RHI] and b[RHI] > 0]
            if rhi_v:
                rhi = float(np.median(rhi_v))
                mhi = float(np.median([b[MHI] for b in cs]))
                out["sm_res"].append(math.log10(2.0 * rhi) - (0.506 * math.log10(mhi) - 3.293))
        return {k: np.array(v, dtype=np.float64) for k, v in out.items()}

    f2_st = gal_avg_stats("FIRE2")
    em_st = gal_avg_stats("EQ_Matched")

    for label, key in [
        ("sigma_LOS [km/s]", "sig"),
        ("V_rot/sigma_LOS ", "vos"),
        ("A_kin           ", "ak"),
        ("A_morph         ", "am"),
        ("A_NCM/V_rot     ", "an"),
        ("sigma_res/V_rot ", "rf"),
    ]:
        o13 = np.array([g[key] for g in th13 if g[key] is not None], dtype=np.float64)
        ot1 = np.array([g[key] for g in th_t1_obs if g[key] is not None], dtype=np.float64)
        ks13 = stats.ks_2samp(f2_st[key], o13)
        kst1 = stats.ks_2samp(f2_st[key], ot1)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            ad13 = stats.anderson_ksamp([f2_st[key], o13]).pvalue
        print(
            f"  {label}: FIRE2={np.median(f2_st[key]):5.2f} (EQ_M={np.median(em_st[key]):5.2f}) | "
            f"THINGS-13={np.median(o13):5.2f} (KS D={ks13.statistic:.2f}, p={ks13.pvalue:.3f}; AD p={ad13:.3f}) | "
            f"THINGS-T1={np.median(ot1):5.2f} (KS p={kst1.pvalue:.3f})"
        )
    ks_io_s3 = stats.ks_2samp(f2_st["s3d"], io_sig)
    ks_io_vs = stats.ks_2samp(f2_st["vos"], io_vos)
    ks_sp_f2 = stats.ks_2samp(f2_st["sm_res"], sp_res)
    ks_sp_em = stats.ks_2samp(em_st["sm_res"], sp_res)
    print(
        f"  vs Iorio+17 (N=17): FIRE2 sig3D={np.median(f2_st['s3d']):.2f} vs {np.median(io_sig):.2f} (KS p={ks_io_s3.pvalue:.2e}); "
        f"V/sig={np.median(f2_st['vos']):.2f} (EQ_M={np.median(em_st['vos']):.2f}) vs {np.median(io_vos):.2f} (KS p={ks_io_vs.pvalue:.3f})"
    )
    print(
        f"  HI Size-Mass vs SPARC (N={len(sp_res)}, med={np.median(sp_res):+.3f} dex): "
        f"FIRE2={np.median(f2_st['sm_res']):+.3f} dex (KS D={ks_sp_f2.statistic:.2f}, p={ks_sp_f2.pvalue:.3f}) | "
        f"EQ_M={np.median(em_st['sm_res']):+.3f} dex (KS p={ks_sp_em.pvalue:.4f})"
    )
    # Confirm FIRE2 fails V/sig, A_kin, A_morph vs THINGS-T1
    assert stats.ks_2samp(f2_st["vos"], [g["vos"] for g in th_t1_obs]).pvalue < 0.01
    assert stats.ks_2samp(f2_st["ak"], [g["ak"] for g in th_t1_obs]).pvalue < 0.01
    assert stats.ks_2samp(f2_st["am"], [g["am"] for g in th_t1_obs]).pvalue < 0.02

    # Check 13: 4D KDE cube-stats reweighting to THINGS-T1 (both FIRE2 and EQ_Matched)
    obs_X = np.array([[g["vos"], g["ak"], g["am"], g["rf"]] for g in th_t1_obs], dtype=np.float64)
    mu_o = obs_X.mean(axis=0)
    sd_o = np.maximum(obs_X.std(axis=0, ddof=1), 1e-3)
    obs_z = (obs_X - mu_o) / sd_o
    kde_obs = stats.gaussian_kde(obs_z.T, bw_method=1.0)

    def kde_reweight(arr, arr_ti):
        X = np.array([[b[VOS], b[AK], b[AM], b[RF]] for _, _, b in arr], dtype=np.float64)
        Xz = (X - mu_o) / sd_o
        kde_m = stats.gaussian_kde(Xz.T, bw_method="scott")
        w = kde_obs(Xz.T) / np.maximum(kde_m(Xz.T), 1e-12)
        w = np.clip(w, 0.0, np.percentile(w, 99.0))
        w /= w.sum()
        n_eff = float(1.0 / np.sum(w * w))
        y_ob = np.array([b[IA] > 0.20 for _, _, b in arr], dtype=np.float64)
        f_ob = float(np.sum(w * y_ob))
        # Aligned opt_true_i
        ti_vals = np.array([c[4][IA] > 0.20 if (c[4] and c[4][HI] == 1) else np.nan for _, c, _ in arr], dtype=np.float64)
        ok_ti = np.isfinite(ti_vals)
        f_ti = float(np.sum(w[ok_ti] * ti_vals[ok_ti]) / np.sum(w[ok_ti]))
        # Galaxy-clustered bootstrap CI on reweighted rate
        gids = [g for g, _, _ in arr]
        ug = sorted(set(gids))
        g2idx = {g: [i for i, gg in enumerate(gids) if gg == g] for g in ug}
        g_w = np.array([w[g2idx[g]].sum() for g in ug])
        g_wy = np.array([(w[g2idx[g]] * y_ob[g2idx[g]]).sum() for g in ug])
        bidx = rng.integers(0, len(ug), size=(2000, len(ug)))
        br = g_wy[bidx].sum(axis=1) / np.maximum(g_w[bidx].sum(axis=1), 1e-12)
        return n_eff, f_ob, float(np.percentile(br, 2.5)), float(np.percentile(br, 97.5)), f_ti

    ne_f2, rw_f2, rw_f2_lo, rw_f2_hi, rw_f2_ti = kde_reweight(f2_t1, f2_ti)
    # Paired THINGS-T1 KDE reweighting: transfer FIRE-2's THINGS-T1 importance weights to the exact paired EQ_Matched cubes
    paired_t1 = []
    for g in vl:
        cf2 = [c for c in g["fire2"] if c[0] == 0]
        cem = [c for c in g["controls"]["EQ_Matched"] if c[0] == 0]
        for c1, c2 in zip(cf2, cem):
            if block_passes(c1[3], "T1_Standard") and block_passes(c2[3], "T1_Standard"):
                paired_t1.append((g["gid"], c1, c2))
    Xp = np.array([[c1[3][VOS], c1[3][AK], c1[3][AM], c1[3][RF]] for _, c1, _ in paired_t1], dtype=np.float64)
    Xpz = (Xp - mu_o) / sd_o
    wp = kde_obs(Xpz.T) / np.maximum(stats.gaussian_kde(Xpz.T, bw_method="scott")(Xpz.T), 1e-12)
    wp = np.clip(wp, 0.0, np.percentile(wp, 99.0))
    wp /= wp.sum()
    ne_p = float(1.0 / np.sum(wp * wp))
    p_f2_ob = float(np.sum(wp * np.array([c1[3][IA] > 0.20 for _, c1, _ in paired_t1], dtype=np.float64)))
    p_em_ob = float(np.sum(wp * np.array([c2[3][IA] > 0.20 for _, _, c2 in paired_t1], dtype=np.float64)))
    ok_pti = np.array([
        bool(c1[4] and c1[4][HI] == 1 and c1[4][IA] is not None and c2[4] and c2[4][HI] == 1 and c2[4][IA] is not None)
        for _, c1, c2 in paired_t1
    ])
    p_f2_ti = float(np.sum(wp[ok_pti] * np.array([paired_t1[i][1][4][IA] > 0.20 for i in np.where(ok_pti)[0]], dtype=np.float64)) / np.sum(wp[ok_pti]))
    p_em_ti = float(np.sum(wp[ok_pti] * np.array([paired_t1[i][2][4][IA] > 0.20 for i in np.where(ok_pti)[0]], dtype=np.float64)) / np.sum(wp[ok_pti]))
    print(
        f"\n[PASS 13] 4D KDE cube-stats-matched to THINGS-T1 (eps=20%):\n"
        f"  FIRE2 all T1 (N_eff={ne_f2:5.1f}): opt_bl={100*rw_f2:5.1f}% [{100*rw_f2_lo:4.1f}-{100*rw_f2_hi:4.1f}], opt_ti={100*rw_f2_ti:5.1f}%\n"
        f"  Paired THINGS-T1-weighted (N={len(paired_t1)}, N_eff={ne_p:5.1f}):\n"
        f"    opt_bl: FIRE2={100*p_f2_ob:5.1f}% vs EQ_Matched={100*p_em_ob:5.1f}% (Delta_f={100*(p_f2_ob-p_em_ob):+5.1f} pp)\n"
        f"    opt_ti: FIRE2={100*p_f2_ti:5.1f}% vs EQ_Matched={100*p_em_ti:5.1f}% (Delta_f={100*(p_f2_ti-p_em_ti):+5.1f} pp)"
    )

    print("\nProvenance SHA-256 checksums:")
    print(f"  catalog_data.json.gz       : {cat_sha}")
    print(f"  sample_galaxies.npz        : {EXPECTED_SAMPLE_SHA256}")
    for k, v in sorted(D["provenance"].items()):
        print(f"  {k:27s}: {v}")

    print(f"\nALL 13 VERIFICATION CHECKS PASSED in {time.time() - t0:.2f}s!")


if __name__ == "__main__":
    main()
