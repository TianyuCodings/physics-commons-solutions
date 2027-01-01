#!/usr/bin/env python3
"""
Exhaustive multi-level step-size (dz), Brillouin-zone (nk), time-grid (nt),
single-segment vs multi-segment, and TD-Maxwell (dz_nm, dt_as) convergence study
for EVERY configuration reported in Tables 1 and 2 of PC-002688.

Imports all solver routines directly from verify.py (zero duplicated solver code)
and writes all raw results to convergence_results.json.
Also reproduces the original unconverged (frame='vg', passive_sub=False) artifacts
on 4H-SiC 2.0 um and Si 2.0 um to document the Reviewer #2 root-cause diagnosis.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)
import verify as v


def _run_conv_job(job):
    kind = job[0]
    t0 = time.time()
    if kind == "partA":
        _, tag, lam0, tau, T2, L_list, nk, nt, Twin, dz, gv, inc_i, frame, psub = job
        band = v.make_band_model("Si", nk=nk, d_scale=1.0 / 2.54175)
        eps_dir = lambda w: v.eval_si_dielectric(w, False, 300.0, 1.0)
        eps_fn = lambda w: v.eval_si_dielectric(w, inc_i, 300.0, 1.0)
        ords = (1, 3, 5, 7, 9) if lam0 == 2.0 else (1, 3, 5, 7, 9, 11)
        r = v.run_uppe_slab(L_list, lam0, tau, 1.5, band, eps_fn, eps_el_dir_fn=eps_dir,
                            T2_fs=T2, g_eV=gv, T_K=300.0, sbe_scale=0.15, nt=nt, T_window_fs=Twin,
                            dz_um=dz, max_harm=13.0, frame=frame, passive_sub=psub)
        Le = L_list[-1]
        _, p = v.harmonic_yields(r["t"], r["results"][Le]["Et_out"], r["w0"], orders=ords)
        h = {str(m): float(np.log10(max(p[m], 1e-50) / max(p[1], 1e-50))) for m in ords[1:]}
        return (tag, {"F": r["results"][Le]["F_ratio"], "E": r["results"][Le]["E_peak_in_GVm"],
                      "h": h, "sec": round(time.time() - t0, 2)})
    elif kind == "partB":
        _, tag, eps_cr, band_cr, lam0, tau, Itw, T2, sc, L_list, nk, nt, Twin, dz, mh, ag, ords, ip, frame, psub = job
        band = v.make_band_model(band_cr, nk=nk)
        eps_dir = lambda w: v.eval_eps_freq(w, eps_cr, False, ag)
        eps_fn = lambda w: v.eval_eps_freq(w, eps_cr, ip, ag)
        r = v.run_uppe_slab(L_list, lam0, tau, Itw, band, eps_fn, eps_el_dir_fn=eps_dir,
                            T2_fs=T2, sbe_scale=sc, nt=nt, T_window_fs=Twin, dz_um=dz, max_harm=mh,
                            frame=frame, passive_sub=psub)
        Le = L_list[-1]
        _, p = v.harmonic_yields(r["t"], r["results"][Le]["Et_out"], r["w0"], orders=ords)
        h = {str(m): float(np.log10(max(p[m], 1e-50) / max(p[1], 1e-50))) for m in ords[1:]}
        return (tag, {"E": r["results"][Le]["E_peak_in_GVm"], "tau": r["results"][Le]["tau_rms_fs"],
                      "F": r["results"][Le]["F_ratio"], "h": h, "sec": round(time.time() - t0, 2)})
    elif kind == "tdA":
        _, tag, L_um, gv, dz_nm, dt_as, T_tot = job
        band = v.make_band_model("Si", nk=41, d_scale=1.0 / 2.54175)
        w_uv = 2.0 * np.pi * v.C0 / (np.sqrt(0.09091219) * 1e-6)
        osc = [(10.6684293 * w_uv**2, w_uv, 0.0)]
        rtd = v.run_maxwell_td_slab(L_um, 2.0, 24.0, 1.5, 1.0, osc, band=band, T2_fs=8.0, g_eV=gv,
                                    T_K=300.0, sbe_scale=0.10, dz_nm=dz_nm, dt_as=dt_as, T_total_fs=T_tot)
        _, pt = v.harmonic_yields(rtd["t"], rtd["E_trans"], rtd["w0"], orders=(1, 3, 5, 7, 9))
        _, pr = v.harmonic_yields(rtd["t"], rtd["E_refl"], rtd["w0"], orders=(1, 3, 5, 7, 9))
        return (tag, {"ht": {str(m): float(np.log10(max(pt[m], 1e-50) / pt[1])) for m in (3, 5, 7, 9)},
                      "hr": {str(m): float(np.log10(max(pr[m], 1e-50) / pr[1])) for m in (3, 5, 7, 9)},
                      "sec": round(time.time() - t0, 2)})
    elif kind == "tdB":
        _, tag, L_um, ip, dz_nm, dt_as, T_tot = job
        band = v.make_band_model("4H-SiC", nk=31)
        a0, oscs = v.get_crystal_dielectric_oscs("4H-SiC", include_phonon=ip)
        rtd = v.run_maxwell_td_slab(L_um, 7.0, 45.0, 0.5, a0, oscs, band=band, T2_fs=8.0, sbe_scale=0.05,
                                    dz_nm=dz_nm, dt_as=dt_as, T_total_fs=T_tot)
        dt_r = rtd["t"][1] - rtd["t"][0]
        F_in = float(np.sum(rtd["E_inc"]**2) * dt_r)
        T_en = float(np.sum(rtd["E_trans"]**2) * dt_r) / F_in
        R_en = float(np.sum(rtd["E_refl"]**2) * dt_r) / F_in
        Epk = float(np.max(np.abs(rtd["E_trans"]))) / 1e9
        _, ptr = v.harmonic_yields(rtd["t"], rtd["E_trans"], rtd["w0"], orders=(1, 3, 5, 7))
        return (tag, {"T": T_en, "R": R_en, "E": Epk,
                      "h": {str(m): float(np.log10(max(ptr[m], 1e-50) / ptr[1])) for m in (3, 5, 7)},
                      "sec": round(time.time() - t0, 2)})
    raise ValueError(kind)


def main():
    t0 = time.time()
    n_workers = min(10, os.cpu_count() or 1)
    jobs = []

    # 1. Part A Si 2.0 um (L=20 um): dz sweep + nk/nt + vg-frame check + unfixed bug reproduction
    for dz in (2.0, 1.0, 0.5, 0.25, 0.1):
        for lbl, gv, ii in (("A0", 0.0, False), ("A1", 0.0, True)):
            jobs.append(("partA", f"Si2_{lbl}_dz{dz}", 2.0, 24.0, 8.0, (20.0,), 61, 1536, 160.0, dz, gv, ii, "vp", True))
    for dz in (2.0, 1.0, 0.5, 0.25):
        jobs.append(("partA", f"Si2_A2_dz{dz}", 2.0, 24.0, 8.0, (20.0,), 61, 1536, 160.0, dz, 0.12, True, "vp", True))
    for lbl, gv, ii in (("A0", 0.0, False), ("A1", 0.0, True)):
        jobs.append(("partA", f"Si2_{lbl}_vg_dz0.05", 2.0, 24.0, 8.0, (20.0,), 61, 1536, 160.0, 0.05, gv, ii, "vg", True))
    for lbl, gv, ii in (("A0", 0.0, False), ("A2", 0.12, True)):
        jobs.append(("partA", f"Si2_{lbl}_nk101", 2.0, 24.0, 8.0, (20.0,), 101, 1536, 160.0, 1.0, gv, ii, "vp", True))
        jobs.append(("partA", f"Si2_{lbl}_nt2304", 2.0, 24.0, 8.0, (20.0,), 61, 2304, 160.0, 1.0, gv, ii, "vp", True))
    # Unfixed reproduction (vg, passive_sub=False) for Si 2.0 um A0/A1 at dz=0.2, 0.1, 0.05
    for dz in (0.2, 0.1, 0.05):
        for lbl, ii in (("A0", False), ("A1", True)):
            jobs.append(("partA", f"Si2_UNFIXED_{lbl}_dz{dz}", 2.0, 24.0, 8.0, (20.0,), 61, 1536, 160.0, dz, 0.0, ii, "vg", False))

    # 2. Part A Si 3.5 um (L=20 um): dz sweep + nk/nt
    for dz in (2.0, 1.0, 0.5, 0.25):
        for lbl, gv, ii in (("A0", 0.0, False), ("A1", 0.0, True)):
            jobs.append(("partA", f"Si35_{lbl}_dz{dz}", 3.5, 40.0, 6.0, (20.0,), 61, 1536, 180.0, dz, gv, ii, "vp", True))
    for dz in (2.0, 1.0, 0.5):
        jobs.append(("partA", f"Si35_A2_dz{dz}", 3.5, 40.0, 6.0, (20.0,), 61, 1536, 180.0, dz, 0.12, True, "vp", True))

    # 3. Part A TD-Maxwell Si 2.0 um (L=0.2 & 1.5 um): spatial/temporal refinement
    for L_um, dz_nm, dt_as, Tt in ((0.2, 20.0, 22.0, 175.0), (0.2, 10.0, 11.0, 175.0),
                                   (1.5, 20.0, 22.0, 220.0), (1.5, 15.0, 16.5, 220.0)):
        for lbl, gv in (("Direct", 0.0), ("FullPA", 0.12)):
            jobs.append(("tdA", f"tdA_Si_L{L_um}_dz{int(dz_nm)}_{lbl}", L_um, gv, dz_nm, dt_as, Tt))

    # 4. Part B UPPE: ALL 7 configurations across multiple dz (+ single-segment & nk/nt for 4H-SiC 2.0 um)
    partB_sweeps = [
        ("Si_Fig9B_2.0", "Si_Fig9B_clean", "Si",     2.0,  24.0, 1.0,  8.0, 0.10,  (500.0,), 25, 1024, 220.0, 11.0, False, (1,3,5,7),         (2.5, 1.0, 0.5)),
        ("4H-SiC_2.0",   "4H-SiC",         "4H-SiC", 2.0,  24.0, 1.5,  8.0, 0.05,  (500.0,), 25, 1536, 220.0, 13.0, True,  (1,3,5,7,9),       (5.0, 2.0, 1.0, 0.5)),
        ("4H-SiC_3.5",   "4H-SiC",         "4H-SiC", 3.5,  24.0, 1.5,  8.0, 0.05,  (500.0,), 25, 1536, 320.0, 19.0, True,  (1,3,5,7,13,15),   (8.0, 4.0, 2.5, 1.25)),
        ("4H-SiC_5.0",   "4H-SiC",         "4H-SiC", 5.0,  35.0, 1.0,  8.0, 0.05,  (350.0,), 25, 3072, 780.0, 19.0, True,  (1,3,5,7),         (5.0, 2.5, 1.25)),
        ("c-MgO_3.5",    "c-MgO",          "c-MgO",  3.5,  24.0, 2.0,  6.0, 0.05,  (500.0,), 25, 1536, 320.0, 21.0, True,  (1,3,5,7,9),       (5.0, 4.0, 2.5, 1.25)),
        ("c-MgO_5.0",    "c-MgO",          "c-MgO",  5.0,  35.0, 1.5,  6.0, 0.05,  (500.0,), 25, 2560, 650.0, 21.0, True,  (1,3,5,7,9),       (5.0, 4.0, 2.5, 1.25)),
        ("GaAs_10.6",    "GaAs",           "GaAs",  10.6, 100.0, 0.03,10.0, 0.005, (600.0,), 25, 2048, 850.0, 17.0, True,  (1,3,5,7,9,11),    (10.0, 5.0, 2.5, 1.25)),
    ]
    for name, eps_cr, band_cr, lam0, tau, Itw, T2, sc, L_list, nk, nt, Twin, mh, ag, ords, dzs in partB_sweeps:
        for dz in dzs:
            for ip, ph in ((False, "off"), (True, "on")):
                jobs.append(("partB", f"{name}_dz{dz}_{ph}", eps_cr, band_cr, lam0, tau, Itw, T2, sc, L_list, nk, nt, Twin, dz, mh, ag, ords, ip, "vp", True))
    # Extra nk=45 & nt=2048 checks for 4H-SiC 2.0 um, plus unfixed reproduction (dz=15, 4, 2 um)
    for ip, ph in ((False, "off"), (True, "on")):
        jobs.append(("partB", f"4H-SiC_2.0_nk45_dz1.0_{ph}", "4H-SiC", "4H-SiC", 2.0, 24.0, 1.5, 8.0, 0.05, (500.0,), 45, 1536, 220.0, 1.0, 13.0, True, (1,3,5,7,9), ip, "vp", True))
        jobs.append(("partB", f"4H-SiC_2.0_nt2048_dz1.0_{ph}", "4H-SiC", "4H-SiC", 2.0, 24.0, 1.5, 8.0, 0.05, (500.0,), 25, 2048, 220.0, 1.0, 13.0, True, (1,3,5,7,9), ip, "vp", True))
        for dz in (15.0, 4.0, 2.0):
            jobs.append(("partB", f"4H-SiC_2.0_UNFIXED_dz{int(dz)}_{ph}", "4H-SiC", "4H-SiC", 2.0, 24.0, 1.5, 8.0, 0.05, (500.0,), 25, 1536, 220.0, dz, 13.0, True, (1,3,5,7,9), ip, "vg", False))

    # 5. Part B TD-Maxwell 4H-SiC 7.0 um (L=5 & 15 um)
    for L_um, dz_nm, dt_as, Tt in ((5.0, 40.0, 40.0, 420.0), (5.0, 20.0, 20.0, 420.0),
                                   (15.0, 40.0, 40.0, 560.0), (15.0, 25.0, 25.0, 560.0)):
        for ip, ph in ((False, "off"), (True, "on")):
            jobs.append(("tdB", f"tdB_SiC7_L{int(L_um)}_dz{int(dz_nm)}_{ph}", L_um, ip, dz_nm, dt_as, Tt))

    print(f"Running {len(jobs)} exhaustive convergence jobs across {n_workers} workers...", flush=True)
    # Sort longest expected jobs first (smallest dz) for better load balance
    out = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(_run_conv_job, j) for j in jobs]
        done = 0
        for f in as_completed(futs):
            tag, res = f.result()
            out[tag] = res
            done += 1
            if done % 10 == 0 or done == len(jobs):
                print(f"  progress: {done:3d}/{len(jobs)} ({time.time()-t0:.1f}s)", flush=True)

    out_path = os.path.join(THIS_DIR, "convergence_results.json")
    with open(out_path, "w") as fp:
        json.dump({"elapsed_sec": round(time.time() - t0, 2), "n_jobs": len(jobs), "runs": out}, fp, indent=2, sort_keys=True)
    print(f"\nSaved {out_path} in {time.time()-t0:.1f}s\n")

    # Print concise summary of all convergence tables
    print("=== SUMMARY: UNFIXED REPRODUCTION (Reviewer #2 Diagnosis) ===")
    for dz in (15, 4, 2):
        o = out[f"4H-SiC_2.0_UNFIXED_dz{dz}_off"]["h"]; w = out[f"4H-SiC_2.0_UNFIXED_dz{dz}_on"]["h"]
        print(f"  UNFIXED 4H-SiC 2.0um dz={dz:2d}um: dH3={w['3']-o['3']:+.2f} dH5={w['5']-o['5']:+.2f} dH7={w['7']-o['7']:+.2f}")
    for dz in (0.2, 0.1, 0.05):
        o = out[f"Si2_UNFIXED_A0_dz{dz}"]["h"]; w = out[f"Si2_UNFIXED_A1_dz{dz}"]["h"]
        print(f"  UNFIXED Si 2.0um A1-A0 dz={dz:4.2f}um: dH5={w['5']-o['5']:+.2f} (A0 H5={o['5']:+.2f}, A1 H5={w['5']:+.2f})")

    print("\n=== SUMMARY: FIXED PART A CONVERGENCE ===")
    for dz in (2.0, 1.0, 0.5, 0.25, 0.1):
        a0 = out[f"Si2_A0_dz{dz}"]["h"]; a1 = out[f"Si2_A1_dz{dz}"]["h"]
        a2s = ""
        if f"Si2_A2_dz{dz}" in out:
            a2 = out[f"Si2_A2_dz{dz}"]["h"]
            a2s = f" | A2-A0: {a2['3']-a0['3']:+.2f}/{a2['5']-a0['5']:+.2f}/{a2['7']-a0['7']:+.2f}/{a2['9']-a0['9']:+.2f}"
        print(f"  Si 2.0um dz={dz:4.2f}um | A1-A0: {a1['3']-a0['3']:+.2f}/{a1['5']-a0['5']:+.2f}/{a1['7']-a0['7']:+.2f}/{a1['9']-a0['9']:+.2f}{a2s}")
    a0v = out["Si2_A0_vg_dz0.05"]["h"]; a1v = out["Si2_A1_vg_dz0.05"]["h"]
    print(f"  Si 2.0um vg dz=0.05 | A1-A0: {a1v['3']-a0v['3']:+.2f}/{a1v['5']-a0v['5']:+.2f}/{a1v['7']-a0v['7']:+.2f}/{a1v['9']-a0v['9']:+.2f}")
    for dz in (2.0, 1.0, 0.5, 0.25):
        a0 = out[f"Si35_A0_dz{dz}"]["h"]; a1 = out[f"Si35_A1_dz{dz}"]["h"]
        a2s = ""
        if f"Si35_A2_dz{dz}" in out:
            a2 = out[f"Si35_A2_dz{dz}"]["h"]
            a2s = f" | A2-A0: {a2['3']-a0['3']:+.2f}/{a2['5']-a0['5']:+.2f}/{a2['7']-a0['7']:+.2f}/{a2['9']-a0['9']:+.2f}/{a2['11']-a0['11']:+.2f}"
        print(f"  Si 3.5um dz={dz:4.2f}um | A1-A0: {a1['3']-a0['3']:+.2f}/{a1['5']-a0['5']:+.2f}/{a1['7']-a0['7']:+.2f}/{a1['9']-a0['9']:+.2f}/{a1['11']-a0['11']:+.2f}{a2s}")

    print("\n=== SUMMARY: FIXED PART B CONVERGENCE ===")
    for name, _, _, _, _, _, _, _, _, _, _, _, _, _, ords, dzs in partB_sweeps:
        print(f"  {name}:")
        for dz in dzs:
            o = out[f"{name}_dz{dz}_off"]; w = out[f"{name}_dz{dz}_on"]
            ds = " ".join(f"dH{m}={w['h'][str(m)]-o['h'][str(m)]:+.2f}" for m in ords[1:])
            print(f"    dz={dz:5.2f} | E={o['E']:.3f}->{w['E']:.3f} tau={o['tau']:4.1f}->{w['tau']:4.1f} | {ds}")


if __name__ == "__main__":
    main()
