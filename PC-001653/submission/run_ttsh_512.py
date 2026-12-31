#!/usr/bin/env python3
"""
Production N=512 2D Polar TTSH DNS suite for Physics Commons PC-1653 (PC-001653).

Addresses Reviewer Points 1 and 3:
  - Pure grid refinement (N=256 -> N=512 at fixed L=8.0, alpha=-6)
  - Large-box (L=16.0, N=512) sweep across alpha in {-1, -4, -6, -8} and Gamma_2 = 2 Gamma_0^3
    to verify the non-universality of the co-moving E_C(omega) slope and audit convergence
    of all spectral, kurtosis, and ESS observables.

Outputs compact pickle-free archive: ttsh_512.npz (loaded & audited by verify.py).
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import time
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import verify as core


def get_ttsh_512_configs():
    G0 = 0.045
    G2_ref = G0**3
    return [
        # Pure grid refinement at fixed box L=8.0 (identical physical dt_s = 1.8e-3 as N=256)
        dict(kind="ttsh", name="ttsh512_L8_a-6",     alpha=-6.0, mu=0.0, lam=3.5, N=512, L=8.0,  Gamma2=G2_ref,       dt=1.5e-4, t_spinup=1.8, t_run=3.6, sample_every=12, n_tracers=2048, fft_workers=1, seed=505),
        # Large-box (L=16.0, N=512) activity & hyperviscosity sweep (same dx = 1/32 as N=256, L=8)
        dict(kind="ttsh", name="ttsh512_L16_a-1",    alpha=-1.0, mu=0.0, lam=3.5, N=512, L=16.0, Gamma2=G2_ref,       dt=4.0e-4, t_spinup=1.8, t_run=3.6, sample_every=5,  n_tracers=2048, fft_workers=1, seed=501),
        dict(kind="ttsh", name="ttsh512_L16_a-4",    alpha=-4.0, mu=0.0, lam=3.5, N=512, L=16.0, Gamma2=G2_ref,       dt=3.0e-4, t_spinup=1.8, t_run=3.6, sample_every=6,  n_tracers=2048, fft_workers=1, seed=503),
        dict(kind="ttsh", name="ttsh512_L16_a-6",    alpha=-6.0, mu=0.0, lam=3.5, N=512, L=16.0, Gamma2=G2_ref,       dt=3.0e-4, t_spinup=1.8, t_run=3.6, sample_every=6,  n_tracers=2048, fft_workers=1, seed=506),
        dict(kind="ttsh", name="ttsh512_L16_a-8",    alpha=-8.0, mu=0.0, lam=3.5, N=512, L=16.0, Gamma2=G2_ref,       dt=2.5e-4, t_spinup=1.8, t_run=3.6, sample_every=7,  n_tracers=2048, fft_workers=1, seed=508),
        dict(kind="ttsh", name="ttsh512_L16_g2_2.0", alpha=-6.0, mu=0.0, lam=3.5, N=512, L=16.0, Gamma2=2.0 * G2_ref, dt=3.0e-4, t_spinup=1.8, t_run=3.6, sample_every=6,  n_tracers=2048, fft_workers=1, seed=510),
    ]


def main():
    t0 = time.perf_counter()
    configs = get_ttsh_512_configs()
    print(f"[run_ttsh_512] Launching {len(configs)} N=512 TTSH DNS runs (1 thread each = {len(configs)} cores)...", flush=True)
    with ProcessPoolExecutor(max_workers=len(configs)) as ex:
        results = list(ex.map(core.run_ttsh_case, configs))
    by_name = {r["name"]: r for r in results}
    out_path = os.path.join(BASE_DIR, "ttsh_512.npz")
    core.save_results_npz(out_path, by_name)

    print(f"\n[run_ttsh_512] Saved {out_path} ({os.path.getsize(out_path)/1024:.1f} KB) in {time.perf_counter()-t0:.1f}s:")
    for name, r in by_name.items():
        m = core.analyze_ttsh_result(r)
        print(f"  {name:18s} | a_til={m['alpha_tilde']:+.3f} u_rms={m['u_rms']:.3f} E(k)={m['sl_k']:+.2f} (low:{m['sl_k_low']:+.2f}) "
              f"| K_E(0.4)={m['K_E_04']:5.2f} K_Et={m['K_Et_min']:5.2f} K_L={m['K_L_min']:5.2f} K_C={m['K_C_min']:5.2f}")
        print(f"    sE={m['sE']:+.2f} (sw={m['sE_th']:+.2f}), sL={m['sL']:+.2f} (rsw={m['sL_th']:+.2f}), "
              f"sC={m['sC']:+.2f} ([.5,3]/tG:{m['sC_band1']:+.2f}) | ESS p=6: par={m['z6_par']:.3f}, perp={m['z6_perp']:.3f}, "
              f"Et={m['z6_et']:.3f}, L={m['z6_L']:.3f}, C={m['z6_C']:.3f} (t={r['elapsed']:.1f}s)")


if __name__ == "__main__":
    main()
