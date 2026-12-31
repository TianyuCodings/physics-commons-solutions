#!/usr/bin/env python3
"""
Production N=512 2D Stokes-Brinkman Active Nematic DNS suite for Physics Commons PC-1653.
(Reproducible equivalent of run_nematic_extra.py / nematic_extra.pkl requested in Reviewer Point 3.)

Runs pure grid-refinement checks (N=256 -> N=512 at identical physical box size L and identical
physical sampling interval dt_s) across both dilute (alpha=0.05, L=12*pi, mu in {0, 0.25, 1.0})
and dense (alpha=0.30, L=6*pi, mu in {0, 2.0}) regimes.

Outputs compact pickle-free archive: nematic_512.npz (loaded & audited by verify.py).
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import time
import numpy as np
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import verify as core


def get_nematic_512_configs():
    return [
        # Dilute regime (alpha=0.05, L=12*pi): dt=0.02, sample_every=4 -> dt_s=0.08 (identical to N=256)
        dict(kind="nematic", name="nem512_d_mu0",    alpha=0.05, mu=0.00, xi=0.0, N=512, L=12 * np.pi, dt=0.02,  spin_ta=35, run_ta=70, sample_every=4, n_tracers=2048, fft_workers=1, seed=605),
        dict(kind="nematic", name="nem512_d_mu0.25", alpha=0.05, mu=0.25, xi=0.0, N=512, L=12 * np.pi, dt=0.02,  spin_ta=35, run_ta=70, sample_every=4, n_tracers=2048, fft_workers=1, seed=608),
        dict(kind="nematic", name="nem512_d_mu1.0",  alpha=0.05, mu=1.00, xi=0.0, N=512, L=12 * np.pi, dt=0.02,  spin_ta=35, run_ta=70, sample_every=4, n_tracers=2048, fft_workers=1, seed=602),
        # Dense regime (alpha=0.30, L=6*pi): dt=0.005, sample_every=4 -> dt_s=0.02 (identical to N=256)
        dict(kind="nematic", name="nem512_h_mu0",    alpha=0.30, mu=0.00, xi=0.0, N=512, L=6 * np.pi,  dt=0.005, spin_ta=40, run_ta=80, sample_every=4, n_tracers=2048, fft_workers=1, seed=603),
        dict(kind="nematic", name="nem512_h_mu2.0",  alpha=0.30, mu=2.00, xi=0.0, N=512, L=6 * np.pi,  dt=0.005, spin_ta=40, run_ta=80, sample_every=4, n_tracers=2048, fft_workers=1, seed=606),
    ]


def main():
    t0 = time.perf_counter()
    configs = get_nematic_512_configs()
    print(f"[run_nematic_512] Launching {len(configs)} N=512 active nematic DNS runs (1 thread each = {len(configs)} cores)...", flush=True)
    with ProcessPoolExecutor(max_workers=len(configs)) as ex:
        results = list(ex.map(core.run_nematic_case, configs))
    by_name = {r["name"]: r for r in results}
    out_path = os.path.join(BASE_DIR, "nematic_512.npz")
    core.save_results_npz(out_path, by_name)

    print(f"\n[run_nematic_512] Saved {out_path} ({os.path.getsize(out_path)/1024:.1f} KB) in {time.perf_counter()-t0:.1f}s:")
    for name, r in by_name.items():
        m = core.analyze_nematic_result(r)
        print(f"  {name:16s} | a={r['alpha']:.2f} mu={r['mu']:.2f} u_rms={m['u_rms']:.4f}+-{m['u_rms_std']:.4f} "
              f"N_def={m['N_def']:.0f} c_sw={m['c_sw_mid']:.3f} (rel={m['ge_rel']:.3f}) | t={r['elapsed']:.1f}s")
        print(f"    Freq [1.5,5]/ta: beta_E={-m['sE']:.2f} (R2p={m['r2E_pow']:.3f},R2e={m['r2E_exp']:.3f}), "
              f"beta_L={-m['sL']:.2f} (mid[1.5,3]:{-m['sL_mid']:.2f}), <EL/EE>={m['rat_LE_hi']:.3f}")
        print(f"    Kurt: Ku={m['Ku']:.2f}(dir={m['Ku_dir']:.2f}) K1_E(dx/fix)={m['K1_E']:.2f}/{m['K1_E_fix']:.2f} "
              f"K2_E(dx/fix)={m['K2_E']:.2f}/{m['K2_E_fix']:.2f} K1_Et={m['K1_Et']:.2f} K1_L={m['K1_L']:.2f} K2_L={m['K2_L']:.2f}")
        print(f"    ESS p=6: E1={m['z6_s1']:.3f}, E2={m['z6_s2']:.3f}, Et1={m['z6_et1']:.3f}, "
              f"Lag1={m['z6_l1']:.3f}, Lag2={m['z6_l2']:.3f}")


if __name__ == "__main__":
    main()
