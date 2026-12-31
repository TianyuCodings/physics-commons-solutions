#!/usr/bin/env python3
"""
Production Molecular Dynamics suite for PC-005992 (80:20 KA-LJ and KA-WCA).

Supports three uniform modes sharing the exact same Numba kernels (md_engine.py):
  1. Main & NVE states (`run_single_replica`, `run_batch`):
     - Initializes n_reps independent configurations on shuffled FCC lattices.
     - Melts at T_melt = max(4.0, 2*T) for 10 tau_LJ and cools linearly to T over 30 tau_LJ
       using exact canonical CSVR (Bussi-Donadio-Parrinello) velocity rescaling.
     - Equilibrates in NVT (CSVR, tau_T = 0.5) for t_eq tau_LJ across 8 equal blocks while
       monitoring U/N stationarity (zero aging drift).
     - When t_nvt > 0: samples equilibrium NVT thermodynamics and static structure over t_nvt tau_LJ
       (U/N, W/N, P, Cv_ex, gamma_NVT, R_NVT, T_nvt_kin, T_conf_A, Omega0^2, K_rep/att/crs/tot,
       partial RDFs gAA/gAB/gBB, 3D partial static structure factors SAA/SAB/SBB, and structural
       audit observables Q6, Smax, f_AB, b_slab) and selects the NVT snapshot closest to <U>_NVT.
       When t_nvt == 0 (Stage-0 diagnostic/repeat NVE mode): launches NVE directly from the end
       of NVT equilibration.
     - Zeros center-of-mass momentum, scales kinetic energy to 1.5*(N-1)*T, and runs pure
       Newtonian Velocity-Verlet NVE production for t_nve tau_LJ, measuring F_s^A(q_peak, t),
       ensemble & per-replica tau_alpha, split-half (tau_h1, tau_h2), Fs_end, E_drift, T_nve_kin,
       and final-snapshot structural diagnostics.
  2. High-T / low-rho NVT thermodynamic-integration points (`run_ti_replica`, `run_ti_batch`):
     - Runs n_reps independent CSVR NVT trajectories (melt 5 tau, linear cool 10 tau, equilibration
       t_eq, sampling t_nvt over 200 samples; t_nve = 0) to measure U/N, W/N, (Z-1)/rho,
       gamma_NVT, R_NVT, Cv_ex, and T_nvt_kin for exact thermodynamic integration of s_ex(rho, T).
"""

import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"

import json
import math
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

from md_engine import (
    make_potential_params, init_fcc_soa, wrap_pos_soa, build_csr_nbl,
    compute_forces_csr, compute_force_decomp_csr, accumulate_rdf_soa,
    compute_structure_soa, compute_diagnostics_soa, run_csvr_nvt_steps,
    run_nve_csr_steps, compute_Fs_soa, build_q_shells, build_qpeak_vecs,
    build_log_lags, extract_tau_alpha
)


def run_single_replica(job):
    """Run one independent replica and return all static, dynamic, and audit observables."""
    job_id = job["job_id"]
    model = job["model"]
    rho = float(job["rho"])
    T = float(job["T"])
    N = int(job["N"])
    dt = float(job["dt"])
    t_eq = float(job["t_eq"])
    t_nvt = float(job["t_nvt"])
    t_nve = float(job["t_nve"])
    rep_id = int(job["rep_id"])
    full_static = bool(job.get("full_static", True))
    seed_salt = int(job.get("seed_salt", 202601))

    t0 = time.time()
    # Deterministic per-(job_id, rep_id) seed
    hval = seed_salt
    for ch in f"{job_id}_{model}_{rho:.3f}_{T:.5f}_{N}_{dt:.5f}_{rep_id}":
        hval = (hval * 1315423911 + ord(ch)) & 0xFFFFFFFF
    seed = int((hval % 2000000000) + 101)

    px, py, pz, nA, L = init_fcc_soa(N, rho, seed)
    nB = N - nA
    ix = np.zeros(N, dtype=np.int64)
    iy = np.zeros(N, dtype=np.int64)
    iz = np.zeros(N, dtype=np.int64)

    rng = np.random.default_rng(seed + 17)
    T_melt = max(4.0, 2.0 * T)
    vx = rng.normal(0.0, math.sqrt(T_melt), N); vx -= np.mean(vx)
    vy = rng.normal(0.0, math.sqrt(T_melt), N); vy -= np.mean(vy)
    vz = rng.normal(0.0, math.sqrt(T_melt), N); vz -= np.mean(vz)
    fx = np.zeros(N); fy = np.zeros(N); fz = np.zeros(N)

    (s2aa, s2ab, s2bb, eaa, eab, ebb, rm2aa, rm2ab, rm2bb,
     rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, _, skin) = make_potential_params(model)

    wrap_pos_soa(px, py, pz, ix, iy, iz, L)
    rx, ry, rz = px.copy(), py.copy(), pz.copy()
    off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = build_csr_nbl(px, py, pz, nA, L, rl2aa, rl2ab, rl2bb)
    compute_forces_csr(px, py, pz, fx, fy, fz, nA, L,
                       off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                       s2aa, s2ab, s2bb, eaa, eab, ebb, rc2aa, rc2ab, rc2bb, vaa, vab, vbb)

    st = np.array([(seed * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)], dtype=np.uint64)
    if st[0] == 0:
        st[0] = np.uint64(123456789)

    # 1. High-T melt (10 tau) + linear cool (30 tau)
    _, _, _, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_csvr_nvt_steps(
        px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
        off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, max(100, int(round(10.0 / dt))),
        T_melt, T_melt, 0.5, s2aa, s2ab, s2bb, eaa, eab, ebb,
        rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, skin, st
    )
    _, _, _, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_csvr_nvt_steps(
        px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
        off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, max(200, int(round(30.0 / dt))),
        T_melt, T, 0.5, s2aa, s2ab, s2bb, eaa, eab, ebb,
        rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, skin, st
    )

    # 2. Equilibration in 8 equal blocks, monitoring U/N stationarity
    n_blk = 8
    steps_blk = max(100, int(round((t_eq / n_blk) / dt)))
    U_blks = []
    for _ in range(n_blk):
        n_sub = 16
        sub_s = max(1, steps_blk // n_sub)
        u_acc = 0.0
        for _ in range(n_sub):
            U_c, _, _, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_csvr_nvt_steps(
                px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
                off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, sub_s,
                T, T, 0.5, s2aa, s2ab, s2bb, eaa, eab, ebb,
                rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, skin, st
            )
            u_acc += U_c / N
        vx -= np.mean(vx); vy -= np.mean(vy); vz -= np.mean(vz)
        U_blks.append(u_acc / n_sub)

    dr = 0.005
    nbins = int(math.floor(0.5 * L / dr))
    histAA = np.zeros(nbins, dtype=np.int64)
    histAB = np.zeros(nbins, dtype=np.int64)
    histBB = np.zeros(nbins, dtype=np.int64)

    if full_static:
        q_shells, qvecs_S, shell_id, shell_mult = build_q_shells(L, q_max=18.0)
    else:
        q_shells, qvecs_S, shell_id, shell_mult = build_q_shells(L, q_max=10.5)
    n_sh = len(q_shells)
    sAA_acc = np.zeros(n_sh, dtype=np.float64)
    sAB_acc = np.zeros(n_sh, dtype=np.float64)
    sBB_acc = np.zeros(n_sh, dtype=np.float64)
    n_sq_samp = 0

    Q6_list = []
    Smax_list = []
    fAB_list = []
    bslab_list = []

    if t_nvt > 0.0:
        # 3. Equilibrium NVT sampling for thermodynamics, force decomposition, g(r), S(q), & audit
        n_nvt_samp = 200
        nvt_stride = max(4, int(round((t_nvt / n_nvt_samp) / dt)))
        U_arr = np.empty(n_nvt_samp, dtype=np.float64)
        W_arr = np.empty(n_nvt_samp, dtype=np.float64)
        K_arr = np.empty(n_nvt_samp, dtype=np.float64)

        lapA_s = lapB_s = f2A_s = f2B_s = frep2A_s = fatt2A_s = fcrsA_s = fatt2B_s = 0.0
        n_fdec = 0
        best_diff = 1e18
        best_snap = None

        for si in range(n_nvt_samp):
            U_c, W_c, K_c, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_csvr_nvt_steps(
                px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
                off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, nvt_stride,
                T, T, 0.5, s2aa, s2ab, s2bb, eaa, eab, ebb,
                rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, skin, st
            )
            U_arr[si] = U_c
            W_arr[si] = W_c
            K_arr[si] = K_c

            if si % 2 == 0:
                lA, lB, f2A, f2B, fr2A, fa2A, fcrA, fa2B = compute_force_decomp_csr(
                    px, py, pz, nA, L, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                    s2aa, s2ab, s2bb, eaa, eab, ebb, rm2aa, rm2ab, rm2bb, rc2aa, rc2ab, rc2bb
                )
                lapA_s += lA; lapB_s += lB; f2A_s += f2A; f2B_s += f2B
                frep2A_s += fr2A; fatt2A_s += fa2A; fcrsA_s += fcrA; fatt2B_s += fa2B
                n_fdec += 1

            if full_static:
                accumulate_rdf_soa(px, py, pz, nA, L, dr, histAA, histAB, histBB)
                if si % 5 == 0:
                    sm = compute_structure_soa(px, py, pz, nA, qvecs_S, shell_id, sAA_acc, sAB_acc, sBB_acc, 10.5)
                    Smax_list.append(float(sm))
                    n_sq_samp += 1
            else:
                if si % 20 == 0:
                    sm = compute_structure_soa(px, py, pz, nA, qvecs_S, shell_id, sAA_acc, sAB_acc, sBB_acc, 10.5)
                    Smax_list.append(float(sm))
                    n_sq_samp += 1

            if si % 20 == 0:
                q6_v, fab_v, bsl_v = compute_diagnostics_soa(px, py, pz, nA, L, rho)
                Q6_list.append(float(q6_v))
                fAB_list.append(float(fab_v))
                bslab_list.append(float(bsl_v))

            if si >= n_nvt_samp // 2:
                um = float(np.mean(U_arr[:si + 1]))
                d = abs(U_c - um)
                if d < best_diff:
                    best_diff = d
                    best_snap = (px.copy(), py.copy(), pz.copy(), vx.copy(), vy.copy(), vz.copy())

        U_mean = float(np.mean(U_arr))
        W_mean = float(np.mean(W_arr))
        dU = U_arr - U_mean
        dW = W_arr - W_mean
        varU = float(np.mean(dU * dU))
        varW = float(np.mean(dW * dW))
        covUW = float(np.mean(dU * dW))
        gamma_nvt = covUW / max(varU, 1e-18)
        R_nvt = covUW / math.sqrt(max(varU * varW, 1e-30))
        Cv_ex = varU / (N * T * T)
        T_nvt_kin = float(2.0 * np.mean(K_arr) / (3.0 * (N - 1)))
        U_per_N = U_mean / N
        W_per_N = W_mean / N
        P_nvt = rho * (T + W_per_N)

        inv_nf = 1.0 / n_fdec
        lapA_m = lapA_s * inv_nf; lapB_m = lapB_s * inv_nf
        f2A_m = f2A_s * inv_nf
        T_conf_A = f2A_m / max(lapA_m, 1e-12)
        Omega0_A2 = lapA_m / 3.0
        Omega0_B2 = lapB_m / 3.0
        beta = 1.0 / T
        K_rep_A = (beta / 3.0) * (frep2A_s * inv_nf)
        K_att_A = (beta / 3.0) * (fatt2A_s * inv_nf)
        K_crs_A = (beta / 3.0) * (fcrsA_s * inv_nf)
        K_tot_A = (beta / 3.0) * f2A_m
        K_att_B = (beta / 3.0) * (fatt2B_s * inv_nf)
    else:
        # Stage-0 diagnostic/repeat mode: direct NVT equilibration -> NVE without separate NVT sampling block
        best_snap = (px.copy(), py.copy(), pz.copy(), vx.copy(), vy.copy(), vz.copy())
        U_per_N = float(U_blks[-1])
        W_per_N = P_nvt = gamma_nvt = R_nvt = Cv_ex = float("nan")
        T_nvt_kin = T_conf_A = float("nan")
        Omega0_A2 = Omega0_B2 = K_rep_A = K_att_A = K_crs_A = K_tot_A = K_att_B = float("nan")

    # 4. Launch pure Newtonian Velocity-Verlet NVE
    px, py, pz, vx, vy, vz = best_snap
    ix[:] = 0; iy[:] = 0; iz[:] = 0
    wrap_pos_soa(px, py, pz, ix, iy, iz, L)
    rx, ry, rz = px.copy(), py.copy(), pz.copy()
    off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = build_csr_nbl(px, py, pz, nA, L, rl2aa, rl2ab, rl2bb)
    vx -= np.mean(vx); vy -= np.mean(vy); vz -= np.mean(vz)
    K_now = 0.5 * float(np.sum(vx * vx + vy * vy + vz * vz))
    sc = math.sqrt(1.5 * (N - 1) * T / K_now)
    vx *= sc; vy *= sc; vz *= sc
    U0, _ = compute_forces_csr(px, py, pz, fx, fy, fz, nA, L,
                               off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                               s2aa, s2ab, s2bb, eaa, eab, ebb, rc2aa, rc2ab, rc2bb, vaa, vab, vbb)
    E0 = U0 + 0.5 * float(np.sum(vx * vx + vy * vy + vz * vz))

    n_frames = 800
    steps_per_frame = max(1, int(round((t_nve / n_frames) / dt)))
    dt_frame = steps_per_frame * dt
    tx = np.empty((n_frames + 1, nA), dtype=np.float64)
    ty = np.empty((n_frames + 1, nA), dtype=np.float64)
    tz = np.empty((n_frames + 1, nA), dtype=np.float64)
    tx[0] = px[:nA] + ix[:nA] * L
    ty[0] = py[:nA] + iy[:nA] * L
    tz[0] = pz[:nA] + iz[:nA] * L

    E_max_diff = 0.0
    T_nve_sum = 0.0
    U_nve_sum = 0.0
    for fr in range(1, n_frames + 1):
        U_c, W_c, K_c, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_nve_csr_steps(
            px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
            off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, steps_per_frame,
            s2aa, s2ab, s2bb, eaa, eab, ebb, rc2aa, rc2ab, rc2bb, vaa, vab, vbb,
            rl2aa, rl2ab, rl2bb, skin
        )
        E_max_diff = max(E_max_diff, abs((U_c + K_c) - E0))
        T_nve_sum += 2.0 * K_c / (3.0 * (N - 1))
        U_nve_sum += U_c / N
        tx[fr] = px[:nA] + ix[:nA] * L
        ty[fr] = py[:nA] + iy[:nA] * L
        tz[fr] = pz[:nA] + iz[:nA] * L

    E_drift = E_max_diff / max(1.0, abs(E0))
    T_nve_kin = T_nve_sum / n_frames
    U_nve_per_N = U_nve_sum / n_frames

    # Final NVE snapshot audit
    q6_end, fab_end, bsl_end = compute_diagnostics_soa(px, py, pz, nA, L, rho)
    Q6_list.append(float(q6_end))
    fAB_list.append(float(fab_end))
    bslab_list.append(float(bsl_end))
    sm_end = compute_structure_soa(px, py, pz, nA, qvecs_S, shell_id,
                                   np.zeros(n_sh), np.zeros(n_sh), np.zeros(n_sh), 10.5)
    Smax_list.append(float(sm_end))

    # Self-intermediate scattering function F_s^A(q_peak, t)
    qvecs_pk, q_actual = build_qpeak_vecs(L, rho)
    lags = build_log_lags(n_frames + 1)
    t_lags = lags * dt_frame
    Fs = compute_Fs_soa(tx, ty, tz, qvecs_pk, lags)
    tau_rep = extract_tau_alpha(t_lags, Fs)

    half = (n_frames + 1) // 2
    lags_h = build_log_lags(half)
    t_lags_h = lags_h * dt_frame
    Fs_h1 = compute_Fs_soa(tx[:half], ty[:half], tz[:half], qvecs_pk, lags_h)
    Fs_h2 = compute_Fs_soa(tx[half:], ty[half:], tz[half:], qvecs_pk, lags_h)
    tau_h1 = extract_tau_alpha(t_lags_h, Fs_h1)
    tau_h2 = extract_tau_alpha(t_lags_h, Fs_h2)

    out = {
        "job_id": job_id, "rep_id": rep_id, "model": model, "rho": rho, "T": T, "N": N, "dt": dt,
        "t_eq": t_eq, "t_nvt": t_nvt, "t_nve": t_nve, "wall": time.time() - t0,
        "U_blks": U_blks, "U_per_N": U_per_N, "W_per_N": W_per_N, "P_nvt": P_nvt,
        "gamma_nvt": gamma_nvt, "R_nvt": R_nvt, "Cv_ex": Cv_ex,
        "T_nvt_kin": T_nvt_kin, "T_conf_A": T_conf_A, "T_nve_kin": T_nve_kin, "U_nve_per_N": U_nve_per_N,
        "Omega0_A2": Omega0_A2, "Omega0_B2": Omega0_B2,
        "K_rep_A": K_rep_A, "K_att_A": K_att_A, "K_crs_A": K_crs_A, "K_tot_A": K_tot_A, "K_att_B": K_att_B,
        "Q6_max": max(Q6_list), "Q6_mean": float(np.mean(Q6_list)),
        "Smax_max": max(Smax_list), "Smax_mean": float(np.mean(Smax_list)),
        "f_AB_min": min(fAB_list), "f_AB_mean": float(np.mean(fAB_list)),
        "b_slab_max": max(bslab_list), "b_slab_mean": float(np.mean(bslab_list)),
        "E_drift": E_drift, "q_actual": q_actual,
        "t_lags": t_lags, "Fs": Fs, "t_lags_h": t_lags_h, "Fs_h1": Fs_h1, "Fs_h2": Fs_h2,
        "tau_rep": tau_rep, "tau_h1": tau_h1, "tau_h2": tau_h2, "Fs_end": float(Fs[-1]),
    }

    if full_static and t_nvt > 0.0:
        r_edges = np.arange(nbins + 1, dtype=np.float64) * dr
        r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])
        vol_sh = (4.0 / 3.0) * math.pi * (r_edges[1:] ** 3 - r_edges[:-1] ** 3)
        V = L ** 3
        gAA = histAA / (n_nvt_samp * nA * (nA / V) * vol_sh)
        gAB = histAB / (n_nvt_samp * nA * (nB / V) * vol_sh)
        gBB = histBB / (n_nvt_samp * nB * (nB / V) * vol_sh)
        SAA = sAA_acc / (n_sq_samp * shell_mult)
        SAB = sAB_acc / (n_sq_samp * shell_mult)
        SBB = sBB_acc / (n_sq_samp * shell_mult)
        out.update({"r": r_mid, "gAA": gAA, "gAB": gAB, "gBB": gBB,
                    "q": q_shells, "SAA": SAA, "SAB": SAB, "SBB": SBB})
    return out


def aggregate_replicas(reps, full_static=True):
    """Combine independent replica outputs into one converged state dictionary."""
    reps = sorted(reps, key=lambda x: x["rep_id"])
    r0 = reps[0]
    t_lags = r0["t_lags"]
    Fs_mean = np.mean([r["Fs"] for r in reps], axis=0)
    tau_ens = extract_tau_alpha(t_lags, Fs_mean)

    t_lags_h = r0["t_lags_h"]
    Fs_h1_mean = np.mean([r["Fs_h1"] for r in reps], axis=0)
    Fs_h2_mean = np.mean([r["Fs_h2"] for r in reps], axis=0)
    tau_h1_ens = extract_tau_alpha(t_lags_h, Fs_h1_mean)
    tau_h2_ens = extract_tau_alpha(t_lags_h, Fs_h2_mean)

    tau_reps = [float(r["tau_rep"]) for r in reps]
    rho, T = r0["rho"], r0["T"]
    tau_red = (rho ** (1.0 / 3.0)) * math.sqrt(T) * tau_ens

    st = {
        "job_id": r0["job_id"],
        "model": r0["model"],
        "rho": rho,
        "T": T,
        "N": r0["N"],
        "dt": r0["dt"],
        "n_reps": len(reps),
        "t_eq": r0["t_eq"],
        "t_nvt": r0["t_nvt"],
        "t_nve": r0["t_nve"],
        "src": "prod",
        "tau_alpha": float(tau_ens),
        "tau_red": float(tau_red),
        "tau_reps": tau_reps,
        "tau_h1_mean": float(tau_h1_ens),
        "tau_h2_mean": float(tau_h2_ens),
        "Fs_end": float(Fs_mean[-1]),
        "q_actual": float(r0["q_actual"]),
        "T_nvt_kin": float(np.mean([r["T_nvt_kin"] for r in reps])),
        "T_conf_A": float(np.mean([r["T_conf_A"] for r in reps])),
        "T_nve_kin": float(np.mean([r["T_nve_kin"] for r in reps])),
        "U_per_N": float(np.mean([r["U_per_N"] for r in reps])),
        "U_nve_per_N": float(np.mean([r["U_nve_per_N"] for r in reps])),
        "U_eq_first": float(np.mean([r["U_blks"][0] for r in reps])),
        "U_eq_last": float(np.mean([r["U_blks"][-1] for r in reps])),
        "W_per_N": float(np.mean([r["W_per_N"] for r in reps])),
        "P_nvt": float(np.mean([r["P_nvt"] for r in reps])),
        "gamma_nvt": float(np.mean([r["gamma_nvt"] for r in reps])),
        "R_nvt": float(np.mean([r["R_nvt"] for r in reps])),
        "Cv_ex": float(np.mean([r["Cv_ex"] for r in reps])),
        "Omega0_A2": float(np.mean([r["Omega0_A2"] for r in reps])),
        "Omega0_B2": float(np.mean([r["Omega0_B2"] for r in reps])),
        "K_rep_A": float(np.mean([r["K_rep_A"] for r in reps])),
        "K_att_A": float(np.mean([r["K_att_A"] for r in reps])),
        "K_crs_A": float(np.mean([r["K_crs_A"] for r in reps])),
        "K_tot_A": float(np.mean([r["K_tot_A"] for r in reps])),
        "K_att_B": float(np.mean([r["K_att_B"] for r in reps])),
        "Q6": float(max(r["Q6_max"] for r in reps)),
        "Q6_max": float(max(r["Q6_max"] for r in reps)),
        "Q6_mean": float(np.mean([r["Q6_mean"] for r in reps])),
        "Smax": float(max(r["Smax_max"] for r in reps)),
        "Smax_max": float(max(r["Smax_max"] for r in reps)),
        "Smax_mean": float(np.mean([r["Smax_mean"] for r in reps])),
        "f_AB": float(min(r["f_AB_min"] for r in reps)),
        "f_AB_mean": float(np.mean([r["f_AB_mean"] for r in reps])),
        "b_slab": float(max(r["b_slab_max"] for r in reps)),
        "b_slab_mean": float(np.mean([r["b_slab_mean"] for r in reps])),
        "E_drift": float(max(r["E_drift"] for r in reps)),
        "E_drift_max": float(max(r["E_drift"] for r in reps)),
    }
    if full_static and r0["t_nvt"] > 0.0:
        st["r"] = r0["r"].tolist()
        st["gAA"] = np.mean([r["gAA"] for r in reps], axis=0).tolist()
        st["gAB"] = np.mean([r["gAB"] for r in reps], axis=0).tolist()
        st["gBB"] = np.mean([r["gBB"] for r in reps], axis=0).tolist()
        st["q"] = r0["q"].tolist()
        st["SAA"] = np.mean([r["SAA"] for r in reps], axis=0).tolist()
        st["SAB"] = np.mean([r["SAB"] for r in reps], axis=0).tolist()
        st["SBB"] = np.mean([r["SBB"] for r in reps], axis=0).tolist()
    return st


def run_batch(jobs, out_dir, max_workers=10):
    """Run a list of state jobs (each expanded to n_reps replicas), saving each completed state JSON."""
    os.makedirs(out_dir, exist_ok=True)
    _ = run_single_replica({
        "job_id": "warmup", "model": "WCA", "rho": 1.2, "T": 1.0, "N": 180, "dt": 0.005,
        "t_eq": 2.0, "t_nvt": 2.0, "t_nve": 4.0, "rep_id": 0, "full_static": True
    })

    pending_reps = []
    job_map = {}
    for j in jobs:
        out_path = os.path.join(out_dir, f"{j['job_id']}.json")
        if os.path.exists(out_path):
            print(f"  [SKIP] {j['job_id']} already completed in {out_path}", flush=True)
            continue
        job_map[j["job_id"]] = j
        n_reps = int(j.get("n_reps", 4))
        for r in range(n_reps):
            rj = dict(j)
            rj["rep_id"] = r
            pending_reps.append(rj)

    if not pending_reps:
        print("All jobs in batch already complete!", flush=True)
        return

    print(f"Launching {len(pending_reps)} replicas across {len(job_map)} states on {max_workers} workers...", flush=True)
    t_all = time.time()
    collected = {jid: [] for jid in job_map}

    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(run_single_replica, rj) for rj in pending_reps]
        for fut in as_completed(futs):
            res = fut.result()
            jid = res["job_id"]
            collected[jid].append(res)
            n_req = int(job_map[jid].get("n_reps", 4))
            print(f"  [{res['wall']:5.1f}s] {jid:24s} r{res['rep_id']} ({len(collected[jid])}/{n_req}): "
                  f"tau={res['tau_rep']:7.2f} (h1={res['tau_h1']:6.1f}, h2={res['tau_h2']:6.1f}) "
                  f"U={res['U_per_N']:7.4f} Fend={res['Fs_end']:+.3f} Q6={res['Q6_max']:.3f} Edr={res['E_drift']:.1e}",
                  flush=True)
            if len(collected[jid]) == n_req:
                agg = aggregate_replicas(collected[jid], full_static=bool(job_map[jid].get("full_static", True)))
                if "kind" in job_map[jid]:
                    agg["kind"] = job_map[jid]["kind"]
                out_path = os.path.join(out_dir, f"{jid}.json")
                with open(out_path, "w") as f:
                    json.dump(agg, f)
                print(f"  ==> SAVED {jid:24s}: tau={agg['tau_alpha']:7.2f} reps={[round(x,1) if not math.isnan(x) else None for x in agg['tau_reps']]} "
                      f"h1={agg['tau_h1_mean']:6.1f} h2={agg['tau_h2_mean']:6.1f} Q6={agg['Q6']:.3f} Smax={agg['Smax']:.1f} "
                      f"fAB={agg['f_AB']:.3f} bslab={agg['b_slab']:.3f} Edr={agg['E_drift']:.1e}", flush=True)
                del collected[jid]

    print(f"Batch complete in {time.time() - t_all:.1f}s!", flush=True)


def run_ti_replica(job):
    """Run one independent CSVR-NVT replica for high-T / low-rho thermodynamic integration."""
    kind = job["kind"]
    model = job["model"]
    rho = float(job["rho"])
    T = float(job["T"])
    N = int(job["N"])
    dt = float(job["dt"])
    t_eq = float(job["t_eq"])
    t_nvt = float(job["t_nvt"])
    rep_id = int(job["rep_id"])
    seed_salt = int(job.get("seed_salt", 202602))

    hval = seed_salt
    for ch in f"ti_{kind}_{model}_{rho:.3f}_{T:.4f}_{N}_{dt:.5f}_{rep_id}":
        hval = (hval * 1315423911 + ord(ch)) & 0xFFFFFFFF
    seed = int((hval % 2000000000) + 101)

    px, py, pz, nA, L = init_fcc_soa(N, rho, seed)
    ix = np.zeros(N, dtype=np.int64)
    iy = np.zeros(N, dtype=np.int64)
    iz = np.zeros(N, dtype=np.int64)

    rng = np.random.default_rng(seed + 17)
    T_melt = max(4.0, 1.5 * T)
    vx = rng.normal(0.0, math.sqrt(T_melt), N); vx -= np.mean(vx)
    vy = rng.normal(0.0, math.sqrt(T_melt), N); vy -= np.mean(vy)
    vz = rng.normal(0.0, math.sqrt(T_melt), N); vz -= np.mean(vz)
    fx = np.zeros(N); fy = np.zeros(N); fz = np.zeros(N)

    (s2aa, s2ab, s2bb, eaa, eab, ebb, rm2aa, rm2ab, rm2bb,
     rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, _, skin) = make_potential_params(model)

    wrap_pos_soa(px, py, pz, ix, iy, iz, L)
    rx, ry, rz = px.copy(), py.copy(), pz.copy()
    off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = build_csr_nbl(px, py, pz, nA, L, rl2aa, rl2ab, rl2bb)
    compute_forces_csr(px, py, pz, fx, fy, fz, nA, L,
                       off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                       s2aa, s2ab, s2bb, eaa, eab, ebb, rc2aa, rc2ab, rc2bb, vaa, vab, vbb)

    st = np.array([(seed * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)], dtype=np.uint64)
    if st[0] == 0:
        st[0] = np.uint64(123456789)

    _, _, _, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_csvr_nvt_steps(
        px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
        off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, max(100, int(round(5.0 / dt))),
        T_melt, T_melt, 0.5, s2aa, s2ab, s2bb, eaa, eab, ebb,
        rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, skin, st
    )
    _, _, _, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_csvr_nvt_steps(
        px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
        off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, max(100, int(round(10.0 / dt))),
        T_melt, T, 0.5, s2aa, s2ab, s2bb, eaa, eab, ebb,
        rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, skin, st
    )
    _, _, _, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_csvr_nvt_steps(
        px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
        off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, max(200, int(round(t_eq / dt))),
        T, T, 0.5, s2aa, s2ab, s2bb, eaa, eab, ebb,
        rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, skin, st
    )

    n_samp = 200
    stride = max(4, int(round((t_nvt / n_samp) / dt)))
    U_arr = np.empty(n_samp, dtype=np.float64)
    W_arr = np.empty(n_samp, dtype=np.float64)
    K_arr = np.empty(n_samp, dtype=np.float64)
    for si in range(n_samp):
        U_c, W_c, K_c, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_csvr_nvt_steps(
            px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
            off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, stride,
            T, T, 0.5, s2aa, s2ab, s2bb, eaa, eab, ebb,
            rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, skin, st
        )
        U_arr[si] = U_c
        W_arr[si] = W_c
        K_arr[si] = K_c

    U_m = float(np.mean(U_arr))
    W_m = float(np.mean(W_arr))
    dU = U_arr - U_m
    dW = W_arr - W_m
    varU = float(np.mean(dU * dU))
    varW = float(np.mean(dW * dW))
    covUW = float(np.mean(dU * dW))
    return {
        "job_id": job["job_id"], "kind": kind, "model": model, "rho": rho, "T": T,
        "N": N, "dt": dt, "t_eq": t_eq, "t_nvt": t_nvt, "rep_id": rep_id,
        "U_per_N": U_m / N, "W_per_N": W_m / N,
        "Z_minus_1_over_rho": (W_m / N) / (T * rho),
        "gamma_nvt": covUW / max(varU, 1e-18),
        "R_nvt": covUW / math.sqrt(max(varU * varW, 1e-30)),
        "Cv_ex": varU / (N * T * T),
        "T_nvt_kin": float(2.0 * np.mean(K_arr) / (3.0 * (N - 1))),
    }


def run_ti_batch(ti_specs, out_path, max_workers=10):
    """Run all thermodynamic-integration NVT points (each expanded to n_reps replicas)."""
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    if os.path.exists(out_path):
        print(f"  [SKIP] TI batch already completed in {out_path}", flush=True)
        return
    _ = run_ti_replica({
        "job_id": "warmup", "kind": "isotherm", "model": "WCA", "rho": 0.5, "T": 10.0,
        "N": 180, "dt": 0.002, "t_eq": 1.0, "t_nvt": 1.0, "rep_id": 0
    })
    jobs = []
    meta_map = {}
    for idx, (kind, model, rho, T, N, dt, t_eq, t_nvt, n_reps) in enumerate(ti_specs):
        jid = f"ti_{kind}_{model}_{rho:.2f}_{T:.2f}"
        meta_map[jid] = (idx, n_reps)
        for r in range(n_reps):
            jobs.append({
                "job_id": jid, "kind": kind, "model": model, "rho": rho, "T": T,
                "N": N, "dt": dt, "t_eq": t_eq, "t_nvt": t_nvt, "rep_id": r,
            })

    t0 = time.time()
    print(f"Launching {len(jobs)} TI replicas across {len(ti_specs)} states on {max_workers} workers...", flush=True)
    collected = {jid: [] for jid in meta_map}
    results = [None] * len(ti_specs)
    done = 0
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(run_ti_replica, j) for j in jobs]
        for fut in as_completed(futs):
            res = fut.result()
            jid = res["job_id"]
            collected[jid].append(res)
            idx, n_req = meta_map[jid]
            if len(collected[jid]) == n_req:
                reps = collected[jid]
                r0 = reps[0]
                results[idx] = {
                    "kind": r0["kind"], "model": r0["model"], "rho": r0["rho"], "T": r0["T"],
                    "N": r0["N"], "dt": r0["dt"], "n_reps": n_req,
                    "t_eq": r0["t_eq"], "t_nvt": r0["t_nvt"], "t_nve": 0.0,
                    "U_per_N": float(np.mean([x["U_per_N"] for x in reps])),
                    "W_per_N": float(np.mean([x["W_per_N"] for x in reps])),
                    "Z_minus_1_over_rho": float(np.mean([x["Z_minus_1_over_rho"] for x in reps])),
                    "gamma_nvt": float(np.mean([x["gamma_nvt"] for x in reps])),
                    "R_nvt": float(np.mean([x["R_nvt"] for x in reps])),
                    "Cv_ex": float(np.mean([x["Cv_ex"] for x in reps])),
                    "T_nvt_kin": float(np.mean([x["T_nvt_kin"] for x in reps])),
                }
                done += 1
                if done % 10 == 0 or done == len(ti_specs):
                    print(f"  [{time.time()-t0:5.1f}s] {done}/{len(ti_specs)} TI states complete", flush=True)
                del collected[jid]

    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"TI batch complete ({len(results)} states) in {time.time()-t0:.1f}s!", flush=True)
