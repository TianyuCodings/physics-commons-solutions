#!/usr/bin/env python3
"""
Production 3D Laplace Grid, Box-Size, Boundary-Condition & Solver Convergence Study
for PC-002830 (Isolated 200x200x50 um benchmark trench, periodic array, width scan,
and Bimonte et al. 2021 alias-free grating).

Uses Exact Symmetric Positive-Definite Finite-Volume Galerkin Multigrid PCG
(A_c = P^T A_f P) from verify.py converged to rel_res < 1e-12 on every grid up to
m=4 (225x225x289, 14.6M grid points / 11.1M free DOFs), plus reproduction of the
previous unconverged BiCGSTAB(maxiter=35) solver artifact.

Uses multiprocessing spawn context and single-threaded BLAS (<= 32 workers) to avoid
fork deadlocks; writes convergence_3d_raw.json alongside this script.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import time
import json
import multiprocessing as mp
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import verify as v


def make_width_grid(R, D, dT, Wh, H_box, m=1):
    n_out = 16 if H_box <= 12.0 else 24
    def build_lat():
        if Wh < 1.25 * R:
            anc = [0.0, Wh, 1.3 * R, 2.0 * R, 2.0 * R + H_box]
            ncs = [16 * m, 16 * m, 8 * m, n_out * m]
            modes = ['unif', 'unif', 'right', 'right']
        else:
            xmax = max(2.0 * R + H_box, Wh + H_box)
            anc = [0.0, 1.3 * R, Wh, xmax]
            ncs = [24 * m, 16 * m, n_out * m]
            modes = ['unif', 'right', 'right']
        return v.build_axis_from_anchors(anc, ncs, modes)
    x = build_lat(); y = build_lat()
    z = v.build_axis_from_anchors(
        [-dT, 0.0, D, D + 2.0 * R, D + 2.6 * R, D + 2.6 * R + H_box],
        [16 * m, 8 * m, 24 * m, 8 * m, n_out * m],
        ['unif', 'unif', 'unif', 'right', 'right'],
    )
    return x, y, z


def run_task(task):
    kind = task[0]
    t0 = time.time()
    R = 1.0; D = 15.0 / 150.0; dT = 50.0 / 150.0; Wh = 100.0 / 150.0

    if kind == 'iso_pair':
        _, H_box, m, lat_bc, clip = task
        x, y, z = v.make_nested_box_grid(R, D, dT, Wh, H_box, m=m)
        sf = v.GalerkinMG3D(x, y, z, R, D, v.plate_flat, top_dirich=z[-1], lateral_dirich_z=lat_bc, clip=clip, cheb_deg=5)
        pf, _, itf, resf = sf.solve(tol=1e-13, maxiter=280)
        st = v.GalerkinMG3D(x, y, z, R, D, v.plate_single_trench(Wh, dT), top_dirich=z[-1], lateral_dirich_z=lat_bc, clip=clip, cheb_deg=5)
        pt, _, itt, rest = st.solve(tol=1e-13, maxiter=280)
        Gf, sGf, dG, sdG = v.force_laplace_diff(x, y, z, pf, pt, R, D)
        ptr = float(pt[0, 0, np.argmin(np.abs(z - (-0.5 * dT)))])
        return {'kind': kind, 'H': H_box, 'm': m, 'bc': 'Dir_z' if lat_bc else 'Neum', 'clip': clip,
                'shape': list(pf.shape), 'n_free': int(len(sf.free_idx)),
                'Gf': Gf, 'sGf': sGf, 'dG': dG, 'sdG': sdG, 'psi_tr': ptr,
                'it_f': itf, 'it_t': itt, 'res_f': resf, 'res_t': rest, 'time_s': time.time() - t0}

    elif kind == 'iso_single':
        _, H_box, m, geom = task
        x, y, z = v.make_nested_box_grid(R, D, dT, Wh, H_box, m=m)
        pfn = v.plate_flat if geom == 'flat' else v.plate_single_trench(Wh, dT)
        sv = v.GalerkinMG3D(x, y, z, R, D, pfn, top_dirich=z[-1], lateral_dirich_z=False, clip=0.05, cheb_deg=5)
        psi, _, it, res = sv.solve(tol=1e-13, maxiter=320)
        G, sG = v.force_laplace_single(x, y, z, psi, R, D)
        ptr = float(psi[0, 0, np.argmin(np.abs(z - (-0.5 * dT)))]) if geom == 'trench' else 0.0
        return {'kind': kind, 'H': H_box, 'm': m, 'geom': geom,
                'shape': list(psi.shape), 'n_free': int(len(sv.free_idx)),
                'G': G, 'sG': sG, 'psi_tr': ptr, 'it': it, 'res': res, 'time_s': time.time() - t0}

    elif kind == 'width':
        _, W_um, H_box, m = task
        Wh_w = 0.5 * W_um / 150.0
        x, y, z = make_width_grid(R, D, dT, Wh_w, H_box, m=m)
        sf = v.GalerkinMG3D(x, y, z, R, D, v.plate_flat, top_dirich=z[-1], cheb_deg=5)
        pf, _, _, resf = sf.solve(tol=1e-13, maxiter=280)
        st = v.GalerkinMG3D(x, y, z, R, D, v.plate_single_trench(Wh_w, dT), top_dirich=z[-1], cheb_deg=5)
        pt, _, _, rest = st.solve(tol=1e-13, maxiter=280)
        Gf, _, dG, sdG = v.force_laplace_diff(x, y, z, pf, pt, R, D)
        ptr = float(pt[0, 0, np.argmin(np.abs(z - (-0.5 * dT)))])
        return {'kind': kind, 'W_um': W_um, 'H': H_box, 'm': m, 'shape': list(pf.shape),
                'Gf': Gf, 'dG': dG, 'sdG': sdG, 'psi_tr': ptr, 'res': max(resf, rest), 'time_s': time.time() - t0}

    elif kind == 'per_bench':
        _, mode_2d, Nper, H_box, m = task
        P = 400.0 / 150.0; Lrh = 100.0 / 150.0; Xc = Nper * P
        x_anc = [0.25 * P + 0.5 * k * P for k in range(2 * Nper)] + [Xc]
        y_anc = x_anc if mode_2d else [Lrh, 1.3 * R]
        n_out = 16 if H_box <= 12.0 else 24
        def bl(anc_in):
            return v.build_axis_from_anchors([0.0] + anc_in + [anc_in[-1] + H_box], [8 * m] * len(anc_in) + [n_out * m], ['unif'] * len(anc_in) + ['right'])
        x = bl(x_anc); y = bl(y_anc)
        z = v.build_axis_from_anchors([-dT, 0.0, D, D + 2 * R, D + 2.6 * R, D + 2.6 * R + H_box], [16 * m, 8 * m, 24 * m, 8 * m, n_out * m], ['unif', 'unif', 'unif', 'right', 'right'])
        def pfn_arr(sf_x):
            def mask(X, Y, Z):
                xp = ((X + sf_x * P + 0.5 * P) % P) - 0.5 * P
                in_rx = np.abs(xp) <= 0.25 * P + 1e-12
                if mode_2d:
                    yp = ((Y + sf_x * P + 0.5 * P) % P) - 0.5 * P
                    in_ry = np.abs(yp) <= 0.25 * P + 1e-12
                    in_tr = (~in_rx) & (~in_ry) & (np.abs(X) < Xc - 1e-12) & (np.abs(Y) < Xc - 1e-12)
                else:
                    in_tr = (~in_rx) & (np.abs(Y) < Lrh - 1e-12) & (np.abs(X) < Xc - 1e-12)
                return (Z <= -dT + 1e-12) | ((Z <= 1e-12) & (~in_tr))
            return mask
        sr = v.GalerkinMG3D(x, y, z, R, D, pfn_arr(0.0), top_dirich=z[-1], cheb_deg=5)
        pr, _, _, resr = sr.solve(tol=1e-13, maxiter=280)
        st = v.GalerkinMG3D(x, y, z, R, D, pfn_arr(0.5), top_dirich=z[-1], cheb_deg=5)
        pt, _, _, rest = st.solve(tol=1e-13, maxiter=280)
        Gr, _, dG, sdG = v.force_laplace_diff(x, y, z, pr, pt, R, D)
        ptr = float(pt[0, 0, np.argmin(np.abs(z - (-0.5 * dT)))])
        return {'kind': kind, 'mode_2d': mode_2d, 'Nper': Nper, 'H': H_box, 'm': m, 'shape': list(pr.shape),
                'Gr': Gr, 'dG': dG, 'sdG': sdG, 'psi_tr': ptr, 'res': max(resr, rest), 'time_s': time.time() - t0}

    elif kind == 'bim_lap':
        _, z_um, Nper, H_box, m = task
        R_b = 1.0; D_b = z_um / v.R_EXP; dT_b = v.D_TRENCH_EXP / v.R_EXP
        P = v.P_AZ_EXP / v.R_EXP; W = v.W_TRENCH_EXP / v.R_EXP
        Lrh = 0.5 * v.L_RAD_EXP / v.R_EXP; Xc = Nper * P
        x_anc = [0.25 * P + 0.5 * k * P for k in range(2 * Nper)] + [Xc]
        y_anc = [Lrh, 1.3 * R_b]
        n_out = 16 if H_box <= 12.0 else 24
        x = v.build_axis_from_anchors([0.0] + x_anc + [Xc + H_box], [8 * m] * len(x_anc) + [n_out * m], ['unif'] * len(x_anc) + ['right'])
        y = v.build_axis_from_anchors([0.0] + y_anc + [1.3 * R_b + H_box], [16 * m, 16 * m, n_out * m], ['unif', 'unif', 'right'])
        zm1 = min(D_b + 0.08 * R_b, D_b + 8.0 * D_b); zm2 = D_b + 0.40 * R_b
        z = v.build_axis_from_anchors([-dT_b, 0.0, D_b, zm1, zm2, D_b + 2 * R_b, D_b + 2 * R_b + H_box],
                                      [16 * m, 8 * m, 8 * m, 8 * m, 16 * m, n_out * m],
                                      ['unif', 'unif', 'right', 'right', 'unif', 'right'])
        sr = v.GalerkinMG3D(x, y, z, R_b, D_b, v.plate_finite_grating(P, W, Lrh, dT_b, 0.0, Xc), top_dirich=z[-1], cheb_deg=5)
        pr, _, _, resr = sr.solve(tol=1e-13, maxiter=280)
        st = v.GalerkinMG3D(x, y, z, R_b, D_b, v.plate_finite_grating(P, W, Lrh, dT_b, 0.5 * P, Xc), top_dirich=z[-1], cheb_deg=5)
        pt, _, _, rest = st.solve(tol=1e-13, maxiter=280)
        Gr, _, dG, sdG = v.force_laplace_diff(x, y, z, pr, pt, R_b, D_b)
        ptr = float(pt[0, 0, np.argmin(np.abs(z - (-0.5 * dT_b)))])
        return {'kind': kind, 'z_um': z_um, 'Nper': Nper, 'H': H_box, 'm': m, 'shape': list(pr.shape),
                'Gr': Gr, 'dG': dG, 'sdG': sdG, 'psi_tr': ptr, 'res': max(resr, rest), 'time_s': time.time() - t0}

    elif kind == 'old_solver_repro':
        _, H_box, m, maxiter = task
        x, y, z = v.make_3d_trench_grid(R, D, dT, [Wh, 1.3 * R], [Wh, 1.3 * R], H_box, m=m)
        out_r = {}
        for geom in ('flat', 'trench'):
            pfn = v.plate_flat if geom == 'flat' else v.plate_single_trench(Wh, dT)
            sv = v.Multigrid3DSolver(x, y, z, R, D, pfn, n_levels=4, top_dirich=z[-1])
            L0 = sv.levels[0]
            rhs = L0.top_rhs.copy(); rhs[L0.dirich] = 0.0
            Z = np.broadcast_to(L0.z[None, None, :], rhs.shape)
            x0 = np.where(L0.free, np.maximum(0.0, Z), 0.0)
            psi = sv._solve_linear(rhs, np.zeros_like(rhs), tol=1e-10, maxiter=maxiter, x0=x0)
            psi[L0.top_bc] = L0.top_dirich; psi[L0.solid] = 0.0
            rv = L0.apply_neg_lap(psi) - L0.top_rhs; rv[L0.dirich] = 0.0
            G, _ = v.force_3d_box(x, y, z, psi, R, D, laplace=True)
            out_r[geom] = (G, float(np.linalg.norm(rv) / np.linalg.norm(rhs)), float(np.max(np.abs(rv))))
        return {'kind': kind, 'H': H_box, 'm': m, 'maxiter': maxiter,
                'Gf': out_r['flat'][0], 'Gt': out_r['trench'][0],
                'dG': out_r['flat'][0] - out_r['trench'][0],
                'rel_res': max(out_r['flat'][1], out_r['trench'][1]),
                'max_res': max(out_r['flat'][2], out_r['trench'][2]), 'time_s': time.time() - t0}


if __name__ == '__main__':
    t_all = time.time()
    tasks = []
    for H in [8.0, 10.0, 16.0, 24.0, 32.0]:
        for lbc in [False, True]:
            tasks.append(('iso_pair', H, 1, lbc, 0.05))
    for H in [10.0, 16.0, 24.0, 32.0]:
        for lbc in [False, True]:
            tasks.append(('iso_pair', H, 2, lbc, 0.05))
    tasks.append(('iso_pair', 16.0, 2, False, 0.01))
    for H, m in [(10.0, 3), (16.0, 3), (10.0, 4)]:
        tasks.append(('iso_single', H, m, 'flat'))
        tasks.append(('iso_single', H, m, 'trench'))
    for W_um in [100.0, 200.0, 300.0, 600.0, 1000.0, 2000.0, 4000.0]:
        tasks.append(('width', W_um, 16.0, 1))
    tasks.extend([
        ('per_bench', False, 2, 16.0, 1), ('per_bench', False, 3, 16.0, 1),
        ('per_bench', False, 2, 16.0, 2), ('per_bench', True,  2, 16.0, 1),
        ('bim_lap', 7.5, 2, 10.0, 1), ('bim_lap', 7.5, 2, 16.0, 1),
        ('bim_lap', 7.5, 3, 16.0, 1), ('bim_lap', 7.5, 2, 16.0, 2),
        ('old_solver_repro', 10.0, 1, 35), ('old_solver_repro', 16.0, 1, 35),
        ('old_solver_repro', 10.0, 2, 35), ('old_solver_repro', 16.0, 2, 35),
    ])

    def est_cost(t):
        if t[0] == 'iso_single': return 1000 * (t[2]**3)
        if t[0] == 'iso_pair': return 200 * (t[2]**3) * (1.0 + t[1] / 30.0)
        if t[0] in ('per_bench', 'bim_lap'): return 150 * (t[-1]**3)
        return 10
    tasks_sorted = sorted(tasks, key=est_cost, reverse=True)

    ctx = mp.get_context("spawn")
    n_workers = min(32, os.cpu_count() or 1)
    print(f"Launching {len(tasks_sorted)} parallel 3D PDE tasks on {n_workers} spawned workers...", flush=True)
    results = []
    with ctx.Pool(n_workers) as pool:
        for res in pool.imap_unordered(run_task, tasks_sorted):
            results.append(res)
            print(f"[{res['kind']}] done in {res['time_s']:.1f}s", flush=True)

    out_path = os.path.join(SCRIPT_DIR, "convergence_3d_raw.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"ALL {len(results)} TASKS COMPLETE in {time.time() - t_all:.1f}s -> {out_path}", flush=True)
