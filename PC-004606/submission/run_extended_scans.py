#!/usr/bin/env python3
"""
Extended heavy-run companion script for PC-004606 (Revision Round 2).
Reproduces the extended high-cost convergence runs referenced alongside verify.py:
  Part A: Full 8-seed N=12 ensembles and 3-seed N in {12, 16, 20} 3D AP-IMEX QN-UM10 scans
          (Ion-e mi/me=100, Pair L/de=378, Pair L/de=126).
  Part B: Extended high-scale-separation 2D Weibel benchmark scans at L/de in {512, 768, 1024}
          and fine-grid (N=224, dt=0.40) 5-point S0 scan at L/de=512.

Imports the exact kernels from verify.py (Python 3, stdlib + numpy + scipy, no network).
Run with: python3 run_extended_scans.py [--part 3d | 2d | all]
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import sys, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import verify as v


def _w3d(args):
    grp, lbl, kw = args
    t0 = time.time()
    h = v.run_3d_qn_um10(**kw)
    return grp, lbl, kw, v._extract_metrics_3d(h), time.time() - t0


def _w2d(args):
    tag, kw = args
    t0 = time.time()
    r = v.run_2d_weibel_bench(**kw)
    return tag, kw, r, time.time() - t0


def run_part_3d(workers):
    print("=" * 96)
    print("EXTENDED PART A: 8-SEED N=12 & 3-SEED N in {12, 16, 20} 3D AP-IMEX QN-UM10 CONVERGENCE")
    print("=" * 96)
    seeds8 = [1, 2, 3, 7, 11, 13, 42, 99]
    seeds3 = [1, 7, 42]
    jobs = []
    for N in [20, 16]:
        for s in seeds3:
            jobs.append((f"Ione_N{N}",    f"s={s}", dict(N=N, L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, seed=s)))
            jobs.append((f"Pair378_N{N}", f"s={s}", dict(N=N, L_de=378.0, mi_me=1.0,   f_amp=0.22, T_phys=22.0, beta_inv_0=5e-7, seed=s)))
        jobs.append((f"Pair126m_N{N}", "s=42", dict(N=N, L_de=126.0, mi_me=1.0, f_amp=0.22, T_phys=22.0, beta_inv_0=1e-5, seed=42)))
    for s in seeds8:
        jobs.append(("Pair126w_N12", f"s={s}", dict(N=12, L_de=126.0, mi_me=1.0,   f_amp=0.12, T_phys=30.0, beta_inv_0=1e-5, seed=s)))
        jobs.append(("Pair126m_N12", f"s={s}", dict(N=12, L_de=126.0, mi_me=1.0,   f_amp=0.22, T_phys=22.0, beta_inv_0=1e-5, seed=s)))
        jobs.append(("Pair378_N12",  f"s={s}", dict(N=12, L_de=378.0, mi_me=1.0,   f_amp=0.22, T_phys=22.0, beta_inv_0=5e-7, seed=s)))
        jobs.append(("Ione_N12",     f"s={s}", dict(N=12, L_de=378.0, mi_me=100.0, f_amp=0.22, T_phys=24.0, beta_inv_0=5e-7, seed=s)))

    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        res = list(pool.map(_w3d, jobs))
    by_g = {}
    for g, l, kw, m, w in res:
        by_g.setdefault(g, []).append((l, m))
    for g in ["Pair126w_N12", "Pair126m_N12", "Pair378_N12", "Ione_N12",
              "Ione_N16", "Ione_N20", "Pair378_N16", "Pair378_N20", "Pair126m_N16", "Pair126m_N20"]:
        rows = by_g[g]
        eb_ens = np.mean([m['B2_sat'] for _, m in rows]) / np.mean([m['M2_sat'] for _, m in rows])
        print(f"  {g:14s} (n={len(rows)}): U={v._fmt_stat(rows,'U_rms','.3f')} | g_raw={v._fmt_stat(rows,'gn_raw','.2f')} | "
              f"g_ind={v._fmt_stat(rows,'gn_ind','.2f')} | EB/EK={v._fmt_stat(rows,'eb_ek','.2f')} (<B2>/<M2>={eb_ens:.2f}) | "
              f"B2={np.mean([m['B2_sat'] for _,m in rows]):.2e} | Pt={np.mean([m['Pt'] for _,m in rows]):.2f} | "
              f"Mir/FH/St={np.mean([m['fm'] for _,m in rows]):.2f}/{np.mean([m['ff'] for _,m in rows]):.2f}/{np.mean([m['fs'] for _,m in rows]):.2f}")
    print("  Matched 3-seed [1, 7, 42] N=12 subsets (for direct N=12/16/20 comparison):")
    for g in ["Ione_N12", "Pair378_N12"]:
        rows = [(l, m) for l, m in by_g[g] if l in ("s=1", "s=7", "s=42")]
        eb_ens = np.mean([m['B2_sat'] for _, m in rows]) / np.mean([m['M2_sat'] for _, m in rows])
        print(f"  {g+'_3s':14s} (n={len(rows)}): U={v._fmt_stat(rows,'U_rms','.3f')} | g_raw={v._fmt_stat(rows,'gn_raw','.2f')} | "
              f"g_ind={v._fmt_stat(rows,'gn_ind','.2f')} | EB/EK={v._fmt_stat(rows,'eb_ek','.2f')} (<B2>/<M2>={eb_ens:.2f}) | "
              f"B2={np.mean([m['B2_sat'] for _,m in rows]):.2e} | Pt={np.mean([m['Pt'] for _,m in rows]):.2f} | "
              f"Mir/FH/St={np.mean([m['fm'] for _,m in rows]):.2f}/{np.mean([m['ff'] for _,m in rows]):.2f}/{np.mean([m['fs'] for _,m in rows]):.2f}")
    print(f"Part A completed in {time.time()-t0:.1f}s\n")


def run_part_2d(workers):
    print("=" * 96)
    print("EXTENDED PART B: HIGH-L/de (512, 768, 1024) 2D WEIBEL SCANS & FINE-GRID L/de=512 S0 FIT")
    print("=" * 96)
    jobs = [
        ("L768_N320_S020",  dict(L_de=768.0,  S0=0.20, N=320, tmax_norm=0.36, dt=0.40)),
        ("L512_N224_S010",  dict(L_de=512.0,  S0=0.10, N=224, tmax_norm=0.62, dt=0.40)),
        ("L512_N224_S015",  dict(L_de=512.0,  S0=0.15, N=224, tmax_norm=0.48, dt=0.40)),
        ("L512_N224_S020",  dict(L_de=512.0,  S0=0.20, N=224, tmax_norm=0.40, dt=0.40)),
        ("L512_N224_S030",  dict(L_de=512.0,  S0=0.30, N=224, tmax_norm=0.35, dt=0.40)),
        ("L512_N224_S040",  dict(L_de=512.0,  S0=0.40, N=224, tmax_norm=0.30, dt=0.40)),
        ("L1024_N224_S020", dict(L_de=1024.0, S0=0.20, N=224, tmax_norm=0.30, dt=0.75)),
        ("L768_N192_S020",  dict(L_de=768.0,  S0=0.20, N=192, tmax_norm=0.34, dt=0.70)),
        ("L512_N144_S020",  dict(L_de=512.0,  S0=0.20, N=144, tmax_norm=0.38, dt=0.60)),
        ("L384_N128_S020",  dict(L_de=384.0,  S0=0.20, N=128, tmax_norm=0.42, dt=0.55)),
        ("L256_N96_S020",   dict(L_de=256.0,  S0=0.20, N=96,  tmax_norm=0.48, dt=0.50)),
    ]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=min(workers, len(jobs))) as pool:
        res = list(pool.map(_w2d, jobs))
    for tag, kw, r, w in res:
        print(f"  {tag:16s} ({w:6.1f}s): tau_lin={r['tau_lin']:.4f} D_max={r['D_max']:.4f} k_pk={r['k_pk']:.3f} g_max={r['g_max']:.5f} b_sat={r['b_sat']:.3e}")
    s512 = res[1:6]
    xs512 = [kw['S0'] for _, kw, _, _ in s512]
    sl, se, r2 = v._fit_powerlaw(xs512, [r['tau_lin'] for _, _, r, _ in s512])
    sld, sed, r2d = v._fit_powerlaw(xs512, [r['D_max'] for _, _, r, _ in s512])
    slg, seg, r2g = v._fit_powerlaw(xs512, [r['g_max'] for _, _, r, _ in s512])
    print(f"  Fine-grid L/de=512 S0 fit (n=5): tau_lin ~ S0^({sl:+.4f} +/- {se:.4f}) [R^2={r2:.4f}] | "
          f"D_max ~ S0^({sld:+.4f} +/- {sed:.4f}) [R^2={r2d:.4f}] | g_max ~ S0^({slg:+.4f} +/- {seg:.4f}) [R^2={r2g:.4f}]")
    sl_fine_512_768 = np.log(res[0][2]['tau_lin'] / res[3][2]['tau_lin']) / np.log(768.0 / 512.0)
    print(f"  Fine-grid 512 (N=224) -> 768 (N=320) local L/de slope: {sl_fine_512_768:+.4f}")
    lpre = res[6:11]
    sl_l, se_l, r2_l = v._fit_powerlaw([kw['L_de'] for _, kw, _, _ in lpre], [r['tau_lin'] for _, _, r, _ in lpre])
    print(f"  Pre-plateau L/de in [256, 1024] fit (n=5): tau_lin ~ (L/de)^({sl_l:+.4f} +/- {se_l:.4f}) [R^2={r2_l:.4f}]")
    sl_768_1024 = np.log(res[6][2]['tau_lin'] / res[7][2]['tau_lin']) / np.log(1024.0 / 768.0)
    print(f"  Local 768 -> 1024 L/de slope: {sl_768_1024:+.4f}")
    print(f"Part B completed in {time.time()-t0:.1f}s\n")


if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) >= 3 and sys.argv[1] == "--part" else "all"
    workers = int(os.environ.get("VERIFY_WORKERS", min(10, max(1, os.cpu_count() or 4))))
    if mode in ("3d", "all"):
        run_part_3d(workers)
    if mode in ("2d", "all"):
        run_part_2d(workers)
