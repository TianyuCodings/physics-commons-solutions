#!/usr/bin/env python3
"""
Complete Deterministic Simulation & Catalog Generator for PC-3906 (PC-003906):
"How cubic-mode statistics evolve under shear in annealed glasses"

Generates from scratch (Swap-MC equilibration -> instantaneous quench ->
AQS shear -> two-stage halo-free cubic-mode search -> exact instability bisection
-> backward instability tracking) the entire dataset analyzed in SOLUTION.md and
verify.py:
  1. 930 independent 2D POLY glasses:
       Tp in {1.20, 0.55, 0.26},
       (N, M) in {(256, 120), (512, 100), (1024, 60), (2048, 30)},
       9 strain checkpoints gamma in {0.00, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.16, 0.22}.
  2. 60 independent 3D POLY cross-check glasses:
       Tp in {1.30, 0.35}, N = 512, M = 30 per Tp,
       6 strain checkpoints gamma in {0.00, 0.04, 0.08, 0.10, 0.14, 0.22}.
  3. 90 tracked real plastic instabilities (2D POLY, N = 512):
       30 events each for Tp=1.20 pre-yield (from gamma=0.02),
       Tp=0.26 first yield (from gamma=0.00), and Tp=0.26 post-yield (from gamma=0.12),
       tracked backward across Delta_gamma in [1e-5, 5e-2].

All physical constants, equilibration schedules, solver tolerances, and deterministic
RNG seeds are explicitly specified below. Uses optional Numba JIT acceleration by
default if numba is installed; pass --no-numba for strict stdlib + numpy + scipy
execution (producing bit-for-bit identical Swap-MC and machine-precision identical
quenched/AQS/cubic-mode results).

Usage examples:
  # Full campaign (parallel across CPU cores):
  python3 generate_catalogs.py --mode all --workers 128 --output catalogs_pc003906.npz.xz

  # Reproduce a single 2D glass live from its exact seed (no numba):
  python3 generate_catalogs.py --mode single --dim 2 --N 256 --Tp 1.20 --sample 0 --no-numba
"""

import os
# Prevent BLAS thread oversubscription under multiprocessing
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import io
import sys
import time
import lzma
import argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import poly_engine as pe

# =============================================================================
# EXPLICIT SIMULATION PARAMETERS & DETERMINISTIC SEED SCHEDULE
# =============================================================================

# 2D POLY ensemble table: (N, M_per_Tp) -> 310 glasses/Tp * 3 Tps = 930 glasses
ENSEMBLE_2D_SIZES = [(256, 120), (512, 100), (1024, 60), (2048, 30)]
TPS_2D = [1.20, 0.55, 0.26]

# 2D Swap-MC equilibration schedule: Tp -> (n_melt_T2, dr_melt, n_eq, dr_eq, p_swap)
SWAP_PARAMS_2D = {
    1.20: (400, 0.30, 1600, 0.22, 0.20),
    0.55: (400, 0.30, 6000, 0.16, 0.20),
    0.26: (400, 0.30, 15000, 0.11, 0.20),
}

# 3D POLY cross-check table: N=512, M=30/Tp * 2 Tps = 60 glasses
N_3D = 512
M_3D = 30
TPS_3D = [1.30, 0.35]

# 3D Swap-MC equilibration schedule: Tp -> (n_melt_T2, dr_melt, n_eq, dr_eq, p_swap)
SWAP_PARAMS_3D = {
    1.30: (500, 0.25, 2500, 0.20, 0.20),
    0.35: (500, 0.25, 12000, 0.09, 0.20),
}

# Tracked instability ensembles (N=512, 30 events each = 90 events)
TRACK_ENSEMBLES = [
    ("track_Tp1.20_pre",   1.20, 0.02, 30),
    ("track_Tp0.26_first", 0.26, 0.00, 30),
    ("track_Tp0.26_post",  0.26, 0.12, 30),
]

# AQS & Cubic-Mode Parameters
DG_AQS_STEP = 0.001           # Dense AQS strain step (220 steps from 0.00 to 0.22)
N_AQS_STEPS = 220
CHECKPOINT_STEPS_2D = [0, 20, 40, 60, 80, 100, 120, 160, 220]
CHECKPOINT_STEPS_3D = [0, 40, 80, 100, 140, 220]
GTOL_AQS_STEP = 1e-8          # Intermediate AQS FIRE step tolerance
GTOL_QUENCH = 1e-11           # Exact inherent-state / checkpoint polish tolerance
DG_BISECT_TOL_2D = 2e-6
DG_BISECT_TOL_TRACK = 5e-7
XI_BLOCK_2D = 5.5             # Dipole block size for N in {256, 512, 1024}
XI_BLOCK_2D_2048 = 8.0        # Dipole block size for N = 2048 (within [5, 10] per Richard et al. 2023)
XI_BLOCK_3D = 3.2
MAX_BIAS_SPRINGS = 3
N_EIG_SEEDS_2D = 10
N_EIG_SEEDS_3D = 10
OVERLAP_DUP = 0.90
CUBIC_TOL = 1e-8
NE_QLE_MIN = 4.0
W_QLE_OVER_W0_MAX = 1.15


def detect_available_cpus():
    """Respect container cgroup v2 CPU quota when selecting default worker count."""
    try:
        txt = Path("/sys/fs/cgroup/cpu.max").read_text().strip().split()
        if txt[0] != "max":
            q = max(1, int(round(int(txt[0]) / int(txt[1]))))
            return min(q, os.cpu_count() or q)
    except Exception:
        pass
    return os.cpu_count() or 1


def seed_2d(N, Tp, sample_id):
    tp_idx = {1.20: 0, 0.55: 1, 0.26: 2}[round(float(Tp), 2)]
    return 2000000 + int(N) * 1000 + tp_idx * 300 + int(sample_id)


def seed_3d(Tp, sample_id):
    tp_idx = {1.30: 0, 0.35: 1}[round(float(Tp), 2)]
    return 3000000 + tp_idx * 1000 + int(sample_id)


def seed_track(tag, sample_id):
    ens_idx = {"track_Tp1.20_pre": 0, "track_Tp0.26_first": 1, "track_Tp0.26_post": 2}[tag]
    return 4000000 + ens_idx * 1000 + int(sample_id)


def mc_seed_from_id(seed):
    return (int(seed) * 6364136223846793005 + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF


# =============================================================================
# SINGLE-SAMPLE GENERATORS
# =============================================================================

def prepare_glass(N, dim, Tp, seed, use_numba=True):
    """Deterministic Swap-MC equilibration + instantaneous quench to |F|_inf < 1e-11."""
    L = pe.box_length(N, dim)
    rng = np.random.default_rng(seed)
    lam = pe.generate_diameters(N, rng=rng, stratified=True)
    pos = pe.init_lattice_positions(N, L, dim, rng=rng, jitter=0.05)

    params = SWAP_PARAMS_2D[round(float(Tp), 2)] if dim == 2 else SWAP_PARAMS_3D[round(float(Tp), 2)]
    n_melt, dr_melt, n_eq, dr_eq, p_swap = params
    st = mc_seed_from_id(seed)
    st, _, _ = pe.swap_mc(pos, lam, L, 2.0, n_melt, dr_melt, p_swap, st, use_numba=use_numba)
    st, _, _ = pe.swap_mc(pos, lam, L, float(Tp), n_eq, dr_eq, p_swap, st, use_numba=use_numba)
    pos, U, sig, fm = pe.minimize_energy(pos, lam, L, 0.0, gtol=GTOL_QUENCH, use_numba=use_numba)
    return pos, lam, L, U, sig, fm


def summarize_checkpoint_modes(cat):
    """Extract winning-mode and counterfactual summary scalars from a snapshot catalog."""
    w = cat["omega3"]
    t = cat["tau3"]
    c = cat["chi3"]
    nu = cat["nu3"]
    ne = cat["Ne3"]
    b = cat["bias"]

    valid = (ne > NE_QLE_MIN) & (c > 0.0) & (w > 0.0) & (nu > 0.0) & np.isfinite(w) & np.isfinite(t)
    fwd = valid & (t > 0.0)
    bwd = valid & (t < 0.0)

    out = {k: np.nan for k in [
        "w3_min", "w3_min_fwd", "wb_st", "w_st", "t_st", "c_st", "nu_st",
        "x3_min", "x3q_min", "xu_st", "xwt_m", "xfr_m", "xct_m", "xwn_m"
    ]}
    if np.any(valid):
        out["w3_min"] = float(np.min(w[valid]))
    if np.any(bwd):
        out["wb_st"] = float(np.min(w[bwd]))
    if np.any(fwd):
        wf, tf, cf, nuf, bf = w[fwd], t[fwd], c[fwd], nu[fwd], b[fwd]
        out["w3_min_fwd"] = float(np.min(wf))
        x3 = (wf ** 4) / (2.0 * tf * nuf)
        i_star = int(np.argmin(x3))
        out["x3_min"] = float(x3[i_star])
        out["w_st"] = float(wf[i_star])
        out["t_st"] = float(tf[i_star])
        out["c_st"] = float(cf[i_star])
        out["nu_st"] = float(nuf[i_star])
        etas = (tf * tf) / (wf * wf * cf)
        gs = np.array([pe.g_quartic(e) for e in etas], dtype=np.float64)
        out["x3q_min"] = float(np.min(x3 * gs))
        unb = (bf == 0)
        if np.any(unb):
            out["xu_st"] = float(np.min(x3[unb]))
        # Counterfactual re-minimizations across all forward catalog modes
        # (multiplicative scale factors cancel identically in FSS exponent beta = -d<ln X>/dln N)
        out["xwt_m"] = float(np.min((wf ** 4) / (2.0 * tf)))       # true tau_3, fixed nu_0
        out["xfr_m"] = float(np.min((wf ** 3) / 2.0))              # Kapteijns tau_3 = c0*w_3, fixed nu_0
        out["xct_m"] = float(np.min((wf ** 4) / 2.0))              # constant tau_0, fixed nu_0
        out["xwn_m"] = float(np.min((wf ** 3) / (2.0 * nuf)))      # tau_3 = c0*w_3, true nu_3
    return out


def run_single_2d_glass(N, Tp, sample_id, use_numba=True, checkpoints_only=None):
    """Run one complete 2D glass trajectory from exact seed across all 9 strain checkpoints."""
    s = seed_2d(N, Tp, sample_id)
    pos, lam, L, U, sig, _ = prepare_glass(N, 2, Tp, s, use_numba=use_numba)
    psi6 = pe.compute_psi6(pos, lam, L, 0.0)

    n_chk = len(CHECKPOINT_STEPS_2D)
    chk_set = {step: idx for idx, step in enumerate(CHECKPOINT_STEPS_2D)}
    max_step = max(CHECKPOINT_STEPS_2D) if checkpoints_only is None else max(CHECKPOINT_STEPS_2D[k] for k in checkpoints_only)

    dsig = np.full(N_AQS_STEPS + 1, np.nan, dtype=np.float64)
    u_per_n = np.full(n_chk, np.nan, dtype=np.float64)
    sigma_chk = np.full(n_chk, np.nan, dtype=np.float64)
    G_ath = np.full(n_chk, np.nan, dtype=np.float64)
    dg_min = np.full(n_chk, np.nan, dtype=np.float64)
    w2_min = np.full(n_chk, np.nan, dtype=np.float64)
    scalars = {k: np.full(n_chk, np.nan, dtype=np.float64) for k in [
        "w3_min", "w3_min_fwd", "wb_st", "w_st", "t_st", "c_st", "nu_st",
        "x3_min", "x3q_min", "xu_st", "xwt_m", "xfr_m", "xct_m", "xwn_m"
    ]}

    n_raw_total = 0
    q_gidx, q_w, q_t, q_c, q_nu, q_ne, q_bias = [], [], [], [], [], [], []

    p_cur = pos.copy()
    U_cur = float(U)
    s_cur = float(sig)
    xi_use = XI_BLOCK_2D_2048 if N >= 2048 else XI_BLOCK_2D
    for step in range(max_step + 1):
        g = step * DG_AQS_STEP
        if step > 0:
            p_cur[:, 0] += DG_AQS_STEP * p_cur[:, 1]
            tol_step = GTOL_QUENCH if (step in chk_set) else GTOL_AQS_STEP
            p_cur, U_cur, s_cur, _ = pe.minimize_energy(p_cur, lam, L, g, gtol=tol_step, use_numba=use_numba)
        dsig[step] = s_cur

        if step in chk_set:
            k = chk_set[step]
            if checkpoints_only is not None and k not in checkpoints_only:
                continue
            u_per_n[k] = U_cur / N
            sigma_chk[k] = s_cur
            cat = pe.extract_cubic_catalog(
                p_cur, lam, L, g,
                xi=xi_use, max_bias_springs=MAX_BIAS_SPRINGS,
                n_eig_seeds=N_EIG_SEEDS_2D, overlap_dup=OVERLAP_DUP,
                tol=CUBIC_TOL, use_numba=use_numba,
            )
            G_ath[k] = cat["G_ath"]
            w2_min[k] = cat["w2_min"]
            n_raw_total += cat["n_raw"]
            summ = summarize_checkpoint_modes(cat)
            for key, val in summ.items():
                scalars[key][k] = val

            # Keep all modes with Ne3 > 4.0 and chi3 > 0 (frequency cutoff 1.15*w0 applied after ensemble w0 is computed)
            keep = (cat["Ne3"] > NE_QLE_MIN) & (cat["chi3"] > 0.0) & (cat["omega3"] > 0.0)
            if np.any(keep):
                nk = int(np.sum(keep))
                q_gidx.append(np.full(nk, k, dtype=np.int8))
                q_w.append(cat["omega3"][keep].astype(np.float32))
                q_t.append(cat["tau3"][keep].astype(np.float32))
                q_c.append(cat["chi3"][keep].astype(np.float32))
                q_nu.append(cat["nu3"][keep].astype(np.float32))
                q_ne.append(cat["Ne3"][keep].astype(np.float32))
                q_bias.append(cat["bias"][keep].astype(np.uint8))

            # Measure exact residual strain dg_min to next certified irreversible plastic event
            dg_val, _, _, _, _, _ = pe.measure_next_instability(
                p_cur, lam, L, g, U_cur, s_cur,
                dg_init=5e-4, dg_max=2e-3, dg_tol=DG_BISECT_TOL_2D,
                max_strain=0.25, use_numba=use_numba,
            )
            dg_min[k] = dg_val

    res = {
        "N": N, "Tp": Tp, "sample_id": sample_id, "seed": s,
        "psi6": psi6, "dsig": dsig, "u_per_n": u_per_n, "sigma": sigma_chk,
        "G_ath": G_ath, "dg_min": dg_min, "w2_min": w2_min,
        "n_raw_modes": n_raw_total,
        "q_gidx": np.concatenate(q_gidx) if q_gidx else np.empty(0, dtype=np.int8),
        "q_omega3": np.concatenate(q_w) if q_w else np.empty(0, dtype=np.float32),
        "q_tau3": np.concatenate(q_t) if q_t else np.empty(0, dtype=np.float32),
        "q_chi3": np.concatenate(q_c) if q_c else np.empty(0, dtype=np.float32),
        "q_nu3": np.concatenate(q_nu) if q_nu else np.empty(0, dtype=np.float32),
        "q_Ne3": np.concatenate(q_ne) if q_ne else np.empty(0, dtype=np.float32),
        "q_bias": np.concatenate(q_bias) if q_bias else np.empty(0, dtype=np.uint8),
    }
    res.update(scalars)
    return res


def run_single_3d_glass(Tp, sample_id, use_numba=True):
    """Run one complete 3D POLY N=512 glass across all 6 strain checkpoints."""
    s = seed_3d(Tp, sample_id)
    pos, lam, L, U, sig, _ = prepare_glass(N_3D, 3, Tp, s, use_numba=use_numba)

    n_chk = len(CHECKPOINT_STEPS_3D)
    chk_set = {step: idx for idx, step in enumerate(CHECKPOINT_STEPS_3D)}
    sigma_chk = np.full(n_chk, np.nan, dtype=np.float64)
    G_ath = np.full(n_chk, np.nan, dtype=np.float64)
    u_per_n = np.full(n_chk, np.nan, dtype=np.float64)
    gidx_l, w_l, t_l, c_l, nu_l, ne_l = [], [], [], [], [], []

    p_cur = pos.copy()
    U_cur = float(U)
    s_cur = float(sig)
    for step in range(max(CHECKPOINT_STEPS_3D) + 1):
        g = step * DG_AQS_STEP
        if step > 0:
            p_cur[:, 0] += DG_AQS_STEP * p_cur[:, 1]
            tol_step = GTOL_QUENCH if (step in chk_set) else GTOL_AQS_STEP
            p_cur, U_cur, s_cur, _ = pe.minimize_energy(p_cur, lam, L, g, gtol=tol_step, use_numba=use_numba)
        if step in chk_set:
            k = chk_set[step]
            sigma_chk[k] = s_cur
            u_per_n[k] = U_cur / N_3D
            cat = pe.extract_cubic_catalog(
                p_cur, lam, L, g,
                xi=XI_BLOCK_3D, max_bias_springs=MAX_BIAS_SPRINGS,
                n_eig_seeds=N_EIG_SEEDS_3D, overlap_dup=OVERLAP_DUP,
                tol=CUBIC_TOL, use_numba=use_numba,
            )
            G_ath[k] = cat["G_ath"]
            if cat["n_raw"] > 0:
                gidx_l.append(np.full(cat["n_raw"], k, dtype=np.int8))
                w_l.append(cat["omega3"].astype(np.float32))
                t_l.append(cat["tau3"].astype(np.float32))
                c_l.append(cat["chi3"].astype(np.float32))
                nu_l.append(cat["nu3"].astype(np.float32))
                ne_l.append(cat["Ne3"].astype(np.float32))

    return {
        "Tp": Tp, "sample_id": sample_id, "seed": s,
        "sigma": sigma_chk, "G_ath": G_ath, "u_per_n": u_per_n,
        "gidx": np.concatenate(gidx_l) if gidx_l else np.empty(0, dtype=np.int8),
        "omega3": np.concatenate(w_l) if w_l else np.empty(0, dtype=np.float32),
        "tau3": np.concatenate(t_l) if t_l else np.empty(0, dtype=np.float32),
        "chi3": np.concatenate(c_l) if c_l else np.empty(0, dtype=np.float32),
        "nu3": np.concatenate(nu_l) if nu_l else np.empty(0, dtype=np.float32),
        "Ne3": np.concatenate(ne_l) if ne_l else np.empty(0, dtype=np.float32),
    }


def run_single_track_event(tag, Tp, g_start, sample_id, use_numba=True):
    """Prepare one N=512 2D glass, shear to g_start, bisect next event, and track backward."""
    N = 512
    s = seed_track(tag, sample_id)
    pos, lam, L, U, sig, _ = prepare_glass(N, 2, Tp, s, use_numba=use_numba)

    p_cur = pos.copy()
    U_cur = float(U)
    s_cur = float(sig)
    n_pre = int(round(g_start / DG_AQS_STEP))
    for step in range(1, n_pre + 1):
        g = step * DG_AQS_STEP
        p_cur[:, 0] += DG_AQS_STEP * p_cur[:, 1]
        tol_step = GTOL_QUENCH if (step == n_pre) else GTOL_AQS_STEP
        p_cur, U_cur, s_cur, _ = pe.minimize_energy(p_cur, lam, L, g, gtol=tol_step, use_numba=use_numba)

    dg_min, gc, p_before, g_before, _, _ = pe.measure_next_instability(
        p_cur, lam, L, g_start, U_cur, s_cur,
        dg_init=5e-4, dg_max=1e-3, dg_tol=DG_BISECT_TOL_TRACK,
        max_strain=0.25, use_numba=use_numba,
    )
    if not np.isfinite(gc):
        return {"tag": tag, "sample_id": sample_id, "rows": np.empty((0, 14), dtype=np.float64)}
    rows13 = pe.track_instability_backward(
        p_before, lam, L, g_before, gc,
        deltas=pe.DELTAS_TRACK, g_floor=0.0, use_numba=use_numba,
    )
    if len(rows13) == 0:
        return {"tag": tag, "sample_id": sample_id, "rows": np.empty((0, 14), dtype=np.float64)}
    sid_col = np.full((len(rows13), 1), float(sample_id), dtype=np.float64)
    rows14 = np.hstack([sid_col, rows13])
    return {"tag": tag, "sample_id": sample_id, "rows": rows14}


# Worker wrappers for ProcessPoolExecutor (top-level picklable)
def _worker_2d(args):
    N, Tp, sid, use_numba = args
    return run_single_2d_glass(N, Tp, sid, use_numba=use_numba)


def _worker_3d(args):
    Tp, sid, use_numba = args
    return run_single_3d_glass(Tp, sid, use_numba=use_numba)


def _worker_track(args):
    tag, Tp, g_start, sid, use_numba = args
    return run_single_track_event(tag, Tp, g_start, sid, use_numba=use_numba)


# =============================================================================
# FULL CAMPAIGN ORCHESTRATOR & PACKER
# =============================================================================

def pack_and_save(out_path, res_2d, res_3d, res_track):
    """Assemble compact float32/float64 dictionary and save LZMA-9 compressed .npz.xz."""
    D = {}
    rho2 = pe.RHO_2D
    a0_2 = rho2 ** (-0.5)

    # First compute reference w0(Tp) from N=1024 ensemble for the 1.15*w0 QLE filter
    w0_ref = {}
    for Tp in TPS_2D:
        recs_1k = res_2d.get((1024, Tp), [])
        if recs_1k:
            G0 = float(np.mean([r["G_ath"][0] for r in recs_1k]))
            w0_ref[Tp] = float(np.sqrt(G0 / rho2) / a0_2)
        else:
            w0_ref[Tp] = 4.0

    scalar_keys = [
        "u_per_n", "sigma", "G_ath", "dg_min", "w2_min",
        "w3_min", "w3_min_fwd", "wb_st", "w_st", "t_st", "c_st", "nu_st",
        "x3_min", "x3q_min", "xu_st", "xwt_m", "xfr_m", "xct_m", "xwn_m",
    ]

    for (N, M_expected) in ENSEMBLE_2D_SIZES:
        for Tp in TPS_2D:
            recs = res_2d.get((N, Tp), [])
            if not recs:
                continue
            recs = sorted(recs, key=lambda r: r["sample_id"])
            tag = f"poly2d_N{N}_Tp{Tp:.2f}"
            D[f"{tag}__psi6"] = np.array([r["psi6"] for r in recs], dtype=np.float32)
            D[f"{tag}__dsig_mean"] = np.mean([r["dsig"] for r in recs], axis=0).astype(np.float32)
            D[f"{tag}__n_raw_modes"] = np.array([sum(r["n_raw_modes"] for r in recs)], dtype=np.int32)
            for sk in scalar_keys:
                D[f"{tag}__{sk}"] = np.vstack([r[sk] for r in recs]).astype(np.float32)

            # Store QLE catalog below 1.15 * w0 (for N in {256, 512, 1024, 2048})
            w_cut = W_QLE_OVER_W0_MAX * w0_ref[Tp]
            qg, qw, qt, qc, qnu, qne, qb = [], [], [], [], [], [], []
            for r in recs:
                m = r["q_omega3"] <= w_cut
                if np.any(m):
                    qg.append(r["q_gidx"][m])
                    qw.append(r["q_omega3"][m])
                    qt.append(r["q_tau3"][m])
                    qc.append(r["q_chi3"][m])
                    qnu.append(r["q_nu3"][m])
                    qne.append(r["q_Ne3"][m])
                    qb.append(r["q_bias"][m])
            D[f"{tag}__q_gidx"] = np.concatenate(qg) if qg else np.empty(0, dtype=np.int8)
            D[f"{tag}__q_omega3"] = np.concatenate(qw) if qw else np.empty(0, dtype=np.float32)
            D[f"{tag}__q_tau3"] = np.concatenate(qt) if qt else np.empty(0, dtype=np.float32)
            D[f"{tag}__q_chi3"] = np.concatenate(qc) if qc else np.empty(0, dtype=np.float32)
            D[f"{tag}__q_nu3"] = np.concatenate(qnu) if qnu else np.empty(0, dtype=np.float32)
            D[f"{tag}__q_Ne3"] = np.concatenate(qne) if qne else np.empty(0, dtype=np.float32)
            D[f"{tag}__q_bias"] = np.concatenate(qb) if qb else np.empty(0, dtype=np.uint8)

    for Tp in TPS_3D:
        recs = res_3d.get(Tp, [])
        if not recs:
            continue
        recs = sorted(recs, key=lambda r: r["sample_id"])
        tag = f"poly3d_N{N_3D}_Tp{Tp:.2f}"
        D[f"{tag}__sigma"] = np.vstack([r["sigma"] for r in recs]).astype(np.float32)
        D[f"{tag}__G_ath"] = np.vstack([r["G_ath"] for r in recs]).astype(np.float32)
        D[f"{tag}__u_per_n"] = np.vstack([r["u_per_n"] for r in recs]).astype(np.float32)
        D[f"{tag}__gidx"] = np.concatenate([r["gidx"] for r in recs])
        D[f"{tag}__omega3"] = np.concatenate([r["omega3"] for r in recs])
        D[f"{tag}__tau3"] = np.concatenate([r["tau3"] for r in recs])
        D[f"{tag}__chi3"] = np.concatenate([r["chi3"] for r in recs])
        D[f"{tag}__nu3"] = np.concatenate([r["nu3"] for r in recs])
        D[f"{tag}__Ne3"] = np.concatenate([r["Ne3"] for r in recs])

    for tag, _, _, _ in TRACK_ENSEMBLES:
        recs = res_track.get(tag, [])
        if not recs:
            continue
        recs = sorted(recs, key=lambda r: r["sample_id"])
        nonempty = [r["rows"] for r in recs if len(r["rows"]) > 0]
        D[f"{tag}__data"] = np.vstack(nonempty).astype(np.float64) if nonempty else np.empty((0, 14), dtype=np.float64)

    buf = io.BytesIO()
    np.savez(buf, **D)
    raw_bytes = buf.getvalue()
    comp = lzma.compress(raw_bytes, preset=9)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(comp)
    print(f"Saved {len(D)} arrays to {out_path} ({len(raw_bytes)/1e6:.2f} MB raw -> {len(comp)/1e6:.2f} MB xz)", flush=True)


def main():
    import pickle
    ap = argparse.ArgumentParser(description="Generate reproducible 2D, 3D, and tracked-instability catalogs for PC-3906.")
    ap.add_argument("--mode", choices=["all", "2d", "3d", "track", "single"], default="all")
    ap.add_argument("--workers", type=int, default=detect_available_cpus())
    ap.add_argument("--no-numba", action="store_true", help="Force strict pure Python+NumPy+SciPy path.")
    ap.add_argument("--output", type=str, default=str(Path(__file__).resolve().parent / "catalogs_pc003906.npz.xz"))
    ap.add_argument("--checkpoint-dir", type=str, default="", help="Optional directory for per-stage resumable checkpoints.")
    ap.add_argument("--dim", type=int, default=2, help="Dimension for --mode single (2 or 3).")
    ap.add_argument("--N", type=int, default=256, help="Particle count for --mode single.")
    ap.add_argument("--Tp", type=float, default=1.20, help="Parent temperature for --mode single.")
    ap.add_argument("--sample", type=int, default=0, help="Sample index for --mode single.")
    args = ap.parse_args()

    use_numba = (not args.no_numba) and pe.HAS_NUMBA
    ckpt_dir = Path(args.checkpoint_dir) if args.checkpoint_dir else None
    if ckpt_dir:
        ckpt_dir.mkdir(parents=True, exist_ok=True)
    print(f"generate_catalogs.py | mode={args.mode} | workers={args.workers} | use_numba={use_numba}", flush=True)

    if args.mode == "single":
        t0 = time.time()
        if args.dim == 2:
            r = run_single_2d_glass(args.N, args.Tp, args.sample, use_numba=use_numba)
            print(f"2D N={args.N} Tp={args.Tp:.2f} sample={args.sample} (seed={r['seed']}) done in {time.time()-t0:.2f}s:")
            print(f"  U_IS/N(0)={r['u_per_n'][0]:.6f}, G(0)={r['G_ath'][0]:.4f}, psi6={r['psi6']:.5f}, n_raw={r['n_raw_modes']}")
            print(f"  dg_min={np.round(r['dg_min'], 6)}")
            print(f"  x3_min={np.round(r['x3_min'], 6)}")
        else:
            r = run_single_3d_glass(args.Tp, args.sample, use_numba=use_numba)
            print(f"3D N={N_3D} Tp={args.Tp:.2f} sample={args.sample} (seed={r['seed']}) done in {time.time()-t0:.2f}s:")
            print(f"  U_IS/N(0)={r['u_per_n'][0]:.6f}, G(0)={r['G_ath'][0]:.4f}, modes={len(r['omega3'])}")
        return

    t_all = time.time()
    res_2d = {}
    res_3d = {}
    res_track = {}

    if args.mode in ("all", "track"):
        ck = ckpt_dir / "track.pkl" if ckpt_dir else None
        if ck and ck.exists():
            res_track = pickle.loads(ck.read_bytes())
            print(f"[Track] Loaded checkpoint {ck}", flush=True)
        else:
            jobs_tr = []
            for tag, Tp, g_start, M_tr in TRACK_ENSEMBLES:
                res_track[tag] = []
                for sid in range(M_tr):
                    jobs_tr.append((tag, Tp, g_start, sid, use_numba))
            print(f"Launching {len(jobs_tr)} instability-tracking jobs across {args.workers} workers...", flush=True)
            t0 = time.time(); done = 0
            with ProcessPoolExecutor(max_workers=args.workers) as ex:
                futs = [ex.submit(_worker_track, j) for j in jobs_tr]
                for fut in as_completed(futs):
                    r = fut.result()
                    res_track[r["tag"]].append(r)
                    done += 1
                    if done % 15 == 0 or done == len(jobs_tr):
                        print(f"  [Track] {done}/{len(jobs_tr)} events finished ({time.time()-t0:.1f}s)", flush=True)
            if ck:
                ck.write_bytes(pickle.dumps(res_track))

    if args.mode in ("all", "3d"):
        ck = ckpt_dir / "poly3d.pkl" if ckpt_dir else None
        if ck and ck.exists():
            res_3d = pickle.loads(ck.read_bytes())
            print(f"[3D] Loaded checkpoint {ck}", flush=True)
        else:
            jobs_3d = []
            for Tp in reversed(TPS_3D):
                res_3d[Tp] = []
                for sid in range(M_3D):
                    jobs_3d.append((Tp, sid, use_numba))
            print(f"Launching {len(jobs_3d)} 3D glass jobs across {args.workers} workers...", flush=True)
            t0 = time.time(); done = 0
            with ProcessPoolExecutor(max_workers=args.workers) as ex:
                futs = [ex.submit(_worker_3d, j) for j in jobs_3d]
                for fut in as_completed(futs):
                    r = fut.result()
                    res_3d[r["Tp"]].append(r)
                    done += 1
                    if done % 10 == 0 or done == len(jobs_3d):
                        print(f"  [3D] {done}/{len(jobs_3d)} glasses finished ({time.time()-t0:.1f}s)", flush=True)
            if ck:
                ck.write_bytes(pickle.dumps(res_3d))

    if args.mode in ("all", "2d"):
        for (N, M) in ENSEMBLE_2D_SIZES:
            ck = ckpt_dir / f"poly2d_N{N}.pkl" if ckpt_dir else None
            if ck and ck.exists():
                sub = pickle.loads(ck.read_bytes())
                res_2d.update(sub)
                print(f"[2D N={N}] Loaded checkpoint {ck}", flush=True)
                continue
            sub = {(N, Tp): [] for Tp in TPS_2D}
            jobs_n = [(N, Tp, sid, use_numba) for Tp in reversed(TPS_2D) for sid in range(M)]
            print(f"Launching {len(jobs_n)} 2D N={N} glass jobs across {args.workers} workers...", flush=True)
            t0 = time.time(); done = 0
            with ProcessPoolExecutor(max_workers=args.workers) as ex:
                futs = [ex.submit(_worker_2d, j) for j in jobs_n]
                for fut in as_completed(futs):
                    r = fut.result()
                    sub[(r["N"], r["Tp"])].append(r)
                    done += 1
                    if done % 20 == 0 or done == len(jobs_n):
                        print(f"  [2D N={N}] {done}/{len(jobs_n)} glasses finished ({time.time()-t0:.1f}s)", flush=True)
            res_2d.update(sub)
            if ck:
                ck.write_bytes(pickle.dumps(sub))

    pack_and_save(args.output, res_2d, res_3d, res_track)
    print(f"Total generation time: {time.time()-t_all:.1f}s", flush=True)


if __name__ == "__main__":
    main()
