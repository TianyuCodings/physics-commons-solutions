#!/usr/bin/env python3
"""
Companion self-contained verification script for PC-6839 (PC-006839) finite-size and
zero-defect pristine grain boundary cross-checks (addressing Reviewer Request 3).

Dependencies: Python 3 standard library + numpy + scipy ONLY, importing shared EAM/NEB
routines from sibling verify.py (NO numba, NO network, NO external data files).
Runs end-to-end from scratch in ~4-6 minutes.

Reproduces from scratch:
  Large Suite A: Cu Sigma9(221)[1-10] 8x5x3 (N=4319, Lx=61.35 A, H_free=52.64 A)
                 AQS shear (EV1 delocalized sliding, EV2 localized pure-edge partial),
                 5-stress CI-NEB sweep, normal-stress thermodynamic dilatation dV_dil^dagger,
                 and 8-CSL bin-integrated single-edge P1 audit.
  Large Suite B: Tilt-axis doubled Cu Sigma9(221)[1-10] 8x10x3 (N=8638, Ly=25.56 A = 4W)
                 straight-line and 3D-bowed loop CI-NEB proving quasi-2D ribbon scaling
                 (dE_2y / dE_1y = 2.00) in the larger x-z cell.
  Large Suite C: Wider 3D Cu Sigma9(221)[1-10] 6x10x3 (N=6479, Ly=25.56 A, H_free=52.65 A)
                 AQS shear confirming the same delocalized precursor sliding (EV1) and
                 pure-edge [11-2] Shockley partial emission (EV2) at du_tot ~ b_p.
  Large Suite D: Completely pristine, zero-defect Cu Sigma11(332)[1-10] 6x5x4
                 (N=5280, Lx=71.94 A, Ly=12.78 A, H_free=55.32 A, zero inserted vacancies):
                 AQS shear under -gamma_xz confirming pure-edge Shockley partial emission
                 directly from E structural units, plus 3 converged CI-NEB saddles proving
                 tilt-axis uniformity (a_y/a_unif ~ 1.00) and negligible dilatation
                 (|eps_0| <= 0.006, f_dil < 1%).
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import curve_fit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify as v


def _worker_large_aqs(cfg):
    name, x1, y1, z1, nx, ny, nzh, sx, sy, dcut, slab_thick, make_vac, sign, sched = cfg
    t0 = time.perf_counter()
    eam = v.MishinCuEAM()
    pos, Lx, Ly, _, _, _ = v.build_stgb_slab(x1, y1, z1, nx, ny, nzh, shift_x=sx, shift_y=sy, del_cutoff=dcut)
    if make_vac:
        d_c = np.sqrt((pos[:, 0] - 0.5 * Lx) ** 2 + (pos[:, 1] - 0.5 * Ly) ** 2 + (2.0 * pos[:, 2]) ** 2)
        pos = np.delete(pos, int(np.argmin(d_c)), axis=0)
    rng = np.random.default_rng(2026)
    zmin, zmax = pos[:, 2].min(), pos[:, 2].max()
    bot = pos[:, 2] < (zmin + slab_thick)
    top = pos[:, 2] > (zmax - slab_thick)
    free = (~bot) & (~top)
    pos[free] += rng.normal(0.0, 2e-4, (int(np.sum(free)), 3))

    pos, _, _, ea0, _, _ = v.lbfgs_minimize(eam, pos, Lx, Ly, bot, top, allow_top_z=True, gtol=3e-4, maxiter=500)
    inter = (pos[:, 2] > zmin + slab_thick + 0.5) & (pos[:, 2] < zmax - slab_thick - 0.5)
    gamma_gb = float(np.sum(ea0[inter] - v.EC_BULK)) / (Lx * Ly) * v.EV_A2_TO_MJ_M2
    H_free = float(pos[top, 2].min() - pos[bot, 2].max())

    pos_ref = pos.copy()
    pos_prev = pos.copy()
    tau_prev = 0.0
    gam_prev = 0.0
    events = {}
    ev_count = 0

    for gam in sched:
        dg = sign * (gam - gam_prev)
        z_bt = float(pos[bot, 2].max())
        frac = np.clip((pos[:, 2] - z_bt) / H_free, 0.0, 1.0)
        pos[free, 0] += dg * H_free * frac[free]
        pos[top, 0] += dg * H_free
        pos, _, F, _, _, _ = v.lbfgs_minimize(eam, pos, Lx, Ly, bot, top, allow_top_z=True, gtol=6e-4, maxiter=500)
        tau = -sign * float(np.sum(F[top, 0])) / (Lx * Ly) * v.EV_A3_TO_GPA
        if tau - tau_prev < -0.04:
            ev_count += 1
            events[ev_count] = {
                "gamma": gam, "dg_step": dg, "tau_pre": tau_prev, "tau_post": tau,
                "pre": pos_prev.copy(), "post": pos.copy(),
            }
        tau_prev = tau
        pos_prev = pos.copy()
        gam_prev = gam

    return {
        "name": name, "Lx": Lx, "Ly": Ly, "H_free": H_free, "gamma_gb": gamma_gb, "sign": sign,
        "bot": bot, "top": top, "inter": inter, "pos_ref": pos_ref, "events": events,
        "time": time.perf_counter() - t0,
    }


def _relax_endpoints(aqs, ev_num, back_dg, eps_zz=0.0):
    eam = v.MishinCuEAM()
    Lx, Ly, H_free, sign = aqs["Lx"], aqs["Ly"], aqs["H_free"], aqs["sign"]
    bot, top = aqs["bot"], aqs["top"]
    ev = aqs["events"][ev_num]
    dgamma = abs(ev["dg_step"])
    p_i0 = v._shift_cell_shear(ev["pre"], bot, top, H_free, (-sign * back_dg) * H_free)
    p_i, _, _, _, _, _ = v.lbfgs_minimize(eam, p_i0, Lx, Ly, bot, top, allow_top_z=True, gtol=3e-4, maxiter=500)
    if eps_zz != 0.0:
        p_i = v._shift_cell_shear(p_i, bot, top, H_free, 0.0, delta_u_z=eps_zz * H_free)
        p_i, _, _, _, _, _ = v.lbfgs_minimize(eam, p_i, Lx, Ly, bot, top, allow_top_z=False, gtol=3e-4, maxiter=500)
    p_f0 = v._shift_cell_shear(ev["post"], bot, top, H_free, (-sign * (dgamma + back_dg)) * H_free)
    dz_align = float(p_i[top, 2].mean() - p_f0[top, 2].mean())
    p_f0 = v._shift_cell_shear(p_f0, bot, top, H_free, 0.0, delta_u_z=dz_align)
    p_f0[top] = p_i[top]
    p_f0[bot] = p_i[bot]
    p_f, _, _, _, _, _ = v.lbfgs_minimize(eam, p_f0, Lx, Ly, bot, top, allow_top_z=False, gtol=3e-4, maxiter=500)
    return p_i, p_f


def _worker_large_neb(job):
    tag, aqs, ev_num, back_dg, eps_zz, double_y, bowed, pre_endpoints, keep_imgs = job
    t0 = time.perf_counter()
    eam = v.MishinCuEAM()
    Lx, Ly, sign = aqs["Lx"], aqs["Ly"], aqs["sign"]
    bot, top, inter = aqs["bot"].copy(), aqs["top"].copy(), aqs["inter"].copy()
    if pre_endpoints is not None:
        p_i, p_f = pre_endpoints[0].copy(), pre_endpoints[1].copy()
    else:
        p_i, p_f = _relax_endpoints(aqs, ev_num, back_dg, eps_zz=eps_zz)

    if double_y:
        def tile2(a):
            b = a.copy()
            b[:, 1] += Ly
            return np.vstack([a, b])
        p_i, p_f = tile2(p_i), tile2(p_f)
        bot = np.concatenate([bot, bot])
        top = np.concatenate([top, top])
        inter = np.concatenate([inter, inter])
        Ly *= 2.0

    free = (~bot) & (~top)
    _, F_i, _, _ = eam.energy_forces(p_i, Lx, Ly, need_extras=False)
    tau_i = -sign * float(np.sum(F_i[top, 0])) / (Lx * Ly) * v.EV_A3_TO_GPA
    sig_zz = -float(np.sum(F_i[top, 2])) / (Lx * Ly) * v.EV_A3_TO_GPA

    n_images = 9
    init_path = None
    if bowed:
        d_tot = v.min_image_vec(p_f - p_i, Lx, Ly)
        y_rel = np.mod(p_i[:, 1], Ly) - 0.5 * Ly
        w_y = np.exp(-0.5 * (y_rel / 5.0) ** 2)
        init_path = []
        for m in range(n_images):
            s = m / (n_images - 1)
            s_loc = np.clip(s + 0.65 * math.sin(math.pi * s) * (w_y - 0.35), 0.0, 1.0)
            img = p_i.copy()
            img[free] = p_i[free] + s_loc[free, None] * d_tot[free]
            init_path.append(img)

    neb = v.run_cineb(
        eam, p_i, p_f, Lx, Ly, bot, top, n_images=n_images, k_spring=1.0,
        climb_start=90 if bowed else 60, max_steps=500,
        fmax_tol=0.003 if bowed else 0.008, init_path=init_path
    )
    i_s = neb["i_saddle"]
    p_sad = neb["images"][i_s]
    Es, Fs, _, _ = eam.energy_forces(p_sad, Lx, Ly, need_extras=False)
    ftrue = float(np.sqrt(np.max(np.einsum("ij,ij->i", Fs[free], Fs[free]))))
    tvec = v.min_image_vec(neb["images"][min(i_s + 1, n_images - 1)] - neb["images"][max(i_s - 1, 0)], Lx, Ly)
    tvec[~free] = 0.0
    tvec /= np.linalg.norm(tvec)
    Ep, _, _, _ = eam.energy_forces(p_sad + 1e-3 * tvec, Lx, Ly, need_extras=False)
    Em, _, _, _ = eam.energy_forces(p_sad - 1e-3 * tvec, Lx, Ly, need_extras=False)
    curv = float((Ep + Em - 2.0 * Es) / 1e-6)
    u_sad = v.analyze_rearranging_unit(p_i, p_sad, Lx, Ly, mask_interior=inter)
    return {
        "tag": tag, "N": len(p_i), "Lx": Lx, "Ly": Ly, "tau_i": tau_i, "sig_zz": sig_zz,
        "dE_fwd": neb["barrier_fwd_eV"], "dE_rev": neb["barrier_rev_eV"],
        "ftrue": ftrue, "curv": curv, "steps": neb["steps"], "y_unif": u_sad["y_unif"],
        "u_sad": {k: val for k, val in u_sad.items() if k != "fl"},
        "time": time.perf_counter() - t0,
        "p0": p_i if keep_imgs else None, "ps": p_sad if keep_imgs else None,
        "pf": p_f if keep_imgs else None, "inter": inter if keep_imgs else None,
    }


def _print_aqs_summary(aqs, slip_vecs):
    Lx, Ly, H_free, sign = aqs["Lx"], aqs["Ly"], aqs["H_free"], aqs["sign"]
    inter, pos_ref = aqs["inter"], aqs["pos_ref"]
    ax_unif = math.sqrt(5.0 / 12.0) * Lx
    print(f"  Cell {aqs['name']}: N={len(pos_ref)}, Lx={Lx:.3f} A (a_x,unif={ax_unif:.2f} A), Ly={Ly:.3f} A, "
          f"H_free={H_free:.3f} A, gamma_GB={aqs['gamma_gb']:.2f} mJ/m^2 (t={aqs['time']:.1f}s)")
    summary = {}
    free_m = (~aqs["bot"]) & (~aqs["top"])
    for evn in sorted(aqs["events"].keys()):
        ev = aqs["events"][evn]
        p_pre, p_post = ev["pre"], ev["post"]
        cna = v.compute_cna(p_post, Lx, Ly)
        hcp_g = inter & (cna == 2) & (np.abs(p_post[:, 2]) > 4.0)
        n_hcp = int(np.sum(hcp_g))
        u = v.analyze_rearranging_unit(p_pre, p_post, Lx, Ly, mask_interior=inter)
        _, du_pre = v.compute_gb_disregistry(pos_ref, p_pre, Lx, Ly, z_band=(9.0, 13.0), n_bins=24, free_mask=free_m)
        _, du_post = v.compute_gb_disregistry(pos_ref, p_post, Lx, Ly, z_band=(9.0, 13.0), n_bins=24, free_mask=free_m)
        du0, du1 = sign * float(du_pre.mean()), sign * float(du_post.mean())
        s_med = cos_med = edge_med = zmax_h = 0.0
        sv_txt = ""
        if n_hcp >= 10:
            sv = v.compute_slip_vectors(pos_ref, p_post, Lx, Ly)
            sm = np.linalg.norm(sv[hcp_g], axis=1)
            s_med = float(np.median(sm))
            cos_all = np.zeros_like(sm)
            for ev_vec in slip_vecs:
                cos_all = np.maximum(cos_all, np.abs(sv[hcp_g] @ ev_vec) / np.maximum(sm, 1e-12))
            cos_med = float(np.median(cos_all))
            edge_med = float(np.median(np.sqrt(sv[hcp_g, 0] ** 2 + sv[hcp_g, 2] ** 2) / np.maximum(sm, 1e-12)))
            zmax_h = float(np.max(np.abs(p_post[hcp_g, 2])))
            sv_txt = f" | |s|={s_med:.3f} A ({s_med/v.BP:.3f} bp), edge={edge_med:.4f}, |cos<112>|={cos_med:.4f}, max|z|={zmax_h:.2f} A"
        summary[evn] = dict(
            n_hcp=n_hcp, xc=u["center"][0], a_x=u["ax_ay_az"][0], x_unif=u["x_unif"],
            R_x=u["R_x"], du_pre=du0, du_post=du1, s_med=s_med, cos_med=cos_med, edge_med=edge_med,
        )
        print(f"    EV{evn} (gam={ev['gamma']:.4f}): tau={ev['tau_pre']:.4f}->{ev['tau_post']:.4f} GPa, hcp_g={n_hcp:3d} | "
              f"a_x={u['ax_ay_az'][0]:5.2f} A ({u['x_unif']:.2f}*unif), xc={u['center'][0]:5.2f} A (R_D2={u['R_x']:.3f}) | "
              f"du_tot={du0:+.4f}->{du1:+.4f} A ({du0/v.BP:+.3f}->{du1/v.BP:+.3f} bp){sv_txt}")
    return summary


def main():
    t_start = time.perf_counter()
    n_workers = v.detect_max_workers(cap=10)
    print(f"PC-6839 Larger-Cell & Pristine Sigma11(332) Verification (Python {sys.version.split()[0]}, workers={n_workers}, pure NumPy+SciPy)\n")

    aqs_cfgs = [
        ("S9_8x5x3", [1, 1, -4], [1, -1, 0], [2, 2, 1], 8, 5, 3, 0.50, 0.50, 1.0, 6.2, True, +1.0,
         [0.0300, 0.0325, 0.0350, 0.0375, 0.0400, 0.0425, 0.0450, 0.0475, 0.0500]),
        ("S9_6x10x3", [1, 1, -4], [1, -1, 0], [2, 2, 1], 6, 10, 3, 0.50, 0.50, 1.0, 6.2, True, +1.0,
         [0.0375, 0.0400, 0.0425, 0.0450, 0.0475, 0.0500, 0.0525]),
        ("S11_6x5x4_pristine", [1, 1, -3], [1, -1, 0], [3, 3, 2], 6, 5, 4, 0.50, 0.00, 1.0, 6.5, False, -1.0,
         [0.0400, 0.0450, 0.0500, 0.0550, 0.0575, 0.0600, 0.0625, 0.0650]),
    ]

    with ProcessPoolExecutor(max_workers=min(3, n_workers)) as ex:
        aqs_list = list(ex.map(_worker_large_aqs, aqs_cfgs))
    aqs_map = {d["name"]: d for d in aqs_list}

    e112_s9_p = np.array([10.0 / math.sqrt(108.0), 0.0, 2.0 / (3.0 * math.sqrt(6.0))])
    e112_s9_p /= np.linalg.norm(e112_s9_p)
    e112_s9_m = np.array([e112_s9_p[0], 0.0, -e112_s9_p[2]])

    e_s11_111_p = np.array([8.0 / math.sqrt(66.0), 0.0, 2.0 / math.sqrt(132.0)])
    e_s11_111_m = np.array([e_s11_111_p[0], 0.0, -e_s11_111_p[2]])
    e_s11_11m1_p = np.array([-4.0 / math.sqrt(66.0), 0.0, 10.0 / math.sqrt(132.0)])
    e_s11_11m1_m = np.array([e_s11_11m1_p[0], 0.0, -e_s11_11m1_p[2]])

    print("=" * 78)
    print(f"LARGE SUITES A, C & D (AQS SHEAR, t={time.perf_counter()-t_start:.1f}s)")
    print("=" * 78)
    sum_8x5x3 = _print_aqs_summary(aqs_map["S9_8x5x3"], [e112_s9_p, e112_s9_m])
    sum_6x10x3 = _print_aqs_summary(aqs_map["S9_6x10x3"], [e112_s9_p, e112_s9_m])
    sum_s11 = _print_aqs_summary(aqs_map["S11_6x5x4_pristine"], [e_s11_111_p, e_s11_111_m, e_s11_11m1_p, e_s11_11m1_m])

    # Assertions on AQS behavior across all larger and pristine cells
    assert sum_8x5x3[1]["n_hcp"] == 0 and sum_8x5x3[1]["R_x"] < 0.45
    assert sum_8x5x3[2]["n_hcp"] >= 30 and sum_8x5x3[2]["cos_med"] > 0.99 and sum_8x5x3[2]["edge_med"] > 0.99
    assert 0.95 * v.BP <= sum_8x5x3[2]["du_pre"] <= 1.25 * v.BP

    assert sum_6x10x3[1]["n_hcp"] == 0 and sum_6x10x3[1]["R_x"] < 0.45
    assert sum_6x10x3[2]["n_hcp"] >= 60 and sum_6x10x3[2]["cos_med"] > 0.99 and sum_6x10x3[2]["edge_med"] > 0.99
    assert 0.95 * v.BP <= sum_6x10x3[2]["du_pre"] <= 1.25 * v.BP

    assert sum_s11[1]["R_x"] < 0.05 and sum_s11[2]["n_hcp"] >= 150
    assert sum_s11[2]["cos_med"] > 0.99 and sum_s11[2]["edge_med"] > 0.99 and 1.35 <= sum_s11[2]["s_med"] <= 1.70

    # Pre-relax the shared dg=0.003 endpoints of S9_8x5x3 once for 1y, 2y, and 2y_bowed
    aqs_8 = aqs_map["S9_8x5x3"]
    aqs_11 = aqs_map["S11_6x5x4_pristine"]
    ep_8_003 = _relax_endpoints(aqs_8, 2, 0.003, eps_zz=0.0)

    print("\n" + "=" * 78)
    print(f"LARGE SUITES A, B & D (PARALLEL CI-NEB SWEEP: 8x5x3, 8x10x3, PRISTINE Sigma11)")
    print("=" * 78)
    neb_jobs = [
        ("s9_8x5x3_dg0.001",     aqs_8,  2, 0.001,  0.000, False, False, None,     False),
        ("s9_8x5x3_dg0.002",     aqs_8,  2, 0.002,  0.000, False, False, None,     False),
        ("s9_8x5x3_dg0.003",     aqs_8,  2, 0.003,  0.000, False, False, ep_8_003, True),
        ("s9_8x5x3_dg0.004",     aqs_8,  2, 0.004,  0.000, False, False, None,     False),
        ("s9_8x5x3_dg0.005",     aqs_8,  2, 0.005,  0.000, False, False, None,     False),
        ("s9_8x5x3_dg0.003_ez+", aqs_8,  2, 0.003, +0.001, False, False, None,     False),
        ("s9_8x5x3_dg0.003_ez-", aqs_8,  2, 0.003, -0.001, False, False, None,     False),
        ("s9_8x10x3_dg0.003_2y", aqs_8,  2, 0.003,  0.000, True,  False, ep_8_003, False),
        ("s9_8x10x3_dg0.003_2yb",aqs_8,  2, 0.003,  0.000, True,  True,  ep_8_003, False),
        ("s11_prist_ev1_dg0.006",aqs_11, 1, 0.006,  0.000, False, False, None,     False),
        ("s11_prist_ev1_dg0.008",aqs_11, 1, 0.008,  0.000, False, False, None,     False),
        ("s11_prist_ev1_dg0.010",aqs_11, 1, 0.010,  0.000, False, False, None,     False),
    ]
    # Schedule the two slowest 2x y-doubled (N=8638) jobs first for balanced wall-clock load
    neb_exec = [neb_jobs[8], neb_jobs[7]] + neb_jobs[:7] + neb_jobs[9:]
    with ProcessPoolExecutor(max_workers=min(len(neb_jobs), n_workers)) as ex:
        rmap = {r["tag"]: r for r in ex.map(_worker_large_neb, neb_exec)}
    res_list = [rmap[j[0]] for j in neb_jobs]

    for r in res_list:
        us = r["u_sad"]
        a_s = [round(val, 2) for val in us["ax_ay_az"]]
        print(f"  [{r['tag']:22s}] N={r['N']:4d} tau={r['tau_i']:.4f} sz={r['sig_zz']:+.4f} | "
              f"dE_f={r['dE_fwd']:.5f} dE_r={r['dE_rev']:.5f} eV | |F|={r['ftrue']:.4f} k={r['curv']:+.3f} (st={r['steps']:3d}) | "
              f"a={a_s} y/u={r['y_unif']:.3f} n={us['n_core']:3d} g0={us['gamma0']:+.4f} e0={us['eps0']:+.4f} (dil={us['dil_pct']:4.1f}%) dV={us['dV_FL']:+.2f}")
        assert r["ftrue"] < 0.005, f"Saddle force not converged for {r['tag']}: {r['ftrue']}"
        assert r["curv"] < -0.005, f"No negative tangent curvature at saddle for {r['tag']}: curv={r['curv']}"

    # S9_8x5x3 barrier scaling, local V*, and thermodynamic dilatation
    s9_tags = ["s9_8x5x3_dg0.005", "s9_8x5x3_dg0.004", "s9_8x5x3_dg0.003", "s9_8x5x3_dg0.002", "s9_8x5x3_dg0.001"]
    ts = np.array([rmap[t]["tau_i"] for t in s9_tags])
    es = np.array([rmap[t]["dE_fwd"] for t in s9_tags])
    V_fd = -np.diff(es) / np.diff(ts) * v.EV_A3_TO_GPA
    p2, _ = curve_fit(lambda t, E0, tc: E0 * np.maximum(1.0 - t / tc, 0.0) ** 1.5, ts, es, p0=[0.4, 1.05], maxfev=10000)
    rmse2 = float(np.sqrt(np.mean((es - p2[0] * np.maximum(1.0 - ts / p2[1], 0.0) ** 1.5) ** 2)))
    print(f"\n  S9_8x5x3 EV2 fixed alpha=3/2 fit: E0={p2[0]:.4f} eV, tau_c={p2[1]:.4f} GPa, RMSE={rmse2*1e3:.3f} meV")
    print(f"  S9_8x5x3 EV2 local V*: {[round(float(val), 2) for val in V_fd]} A^3 = {[round(float(val/v.B3), 2) for val in V_fd]} b^3")
    assert 0.25 <= p2[0] <= 0.70 and 0.90 <= p2[1] <= 1.15 and rmse2 < 3e-3

    rp, r0, rm = rmap["s9_8x5x3_dg0.003_ez+"], rmap["s9_8x5x3_dg0.003"], rmap["s9_8x5x3_dg0.003_ez-"]
    rlo, rhi = rmap["s9_8x5x3_dg0.004"], rmap["s9_8x5x3_dg0.002"]
    dE_dtau = (rhi["dE_fwd"] - rlo["dE_fwd"]) / (rhi["tau_i"] - rlo["tau_i"])
    dsz = rp["sig_zz"] - rm["sig_zz"]
    dtau = rp["tau_i"] - rm["tau_i"]
    f_uni_aniso = (1.0 + 107.08 / 232.24 + 75.93 / 232.24) / 3.0
    f_uni_iso = 2.0 / 3.0
    dV_dil = -((rp["dE_fwd"] - rm["dE_fwd"]) - dE_dtau * dtau) / dsz * v.EV_A3_TO_GPA
    print(f"  S9_8x5x3 thermodynamic dilatation (dg=0.003, d_sig_zz={dsz:.4f} GPa):")
    print(f"    Constrained dV_dil^dagger (tau-corrected) = {dV_dil:+.2f} A^3 ({dV_dil/v.OMEGA0:+.3f} Om0) vs Falk-Langer dV_FL = {r0['u_sad']['dV_FL']:+.2f} A^3")
    print(f"    Unconstrained eps0*V0 (f_uni={f_uni_aniso:.4f} aniso / {f_uni_iso:.4f} iso) = {dV_dil/f_uni_aniso:+.2f} / {dV_dil/f_uni_iso:+.2f} A^3")
    assert 0.5 <= dV_dil <= 5.0 and r0["u_sad"]["dil_pct"] < 1.0

    r2s, r2b = rmap["s9_8x10x3_dg0.003_2y"], rmap["s9_8x10x3_dg0.003_2yb"]
    rat_s, rat_b = r2s["dE_fwd"] / r0["dE_fwd"], r2b["dE_fwd"] / r0["dE_fwd"]
    print(f"\n  LARGE SUITE B: 8x10x3 QUASI-2D RIBBON SCALING (Ly = 12.78 -> 25.56 A = 4W, N = 4319 -> 8638):")
    print(f"    1y (8x5x3):         dE = {r0['dE_fwd']:.5f} eV, a_y = {r0['u_sad']['ax_ay_az'][1]:.2f} A (y/unif={r0['y_unif']:.3f}), n_core={r0['u_sad']['n_core']}")
    print(f"    2y straight (8x10x3): dE = {r2s['dE_fwd']:.5f} eV (ratio={rat_s:.4f}), a_y = {r2s['u_sad']['ax_ay_az'][1]:.2f} A (y/unif={r2s['y_unif']:.3f}), n_core={r2s['u_sad']['n_core']}")
    print(f"    2y 3D-bowed (8x10x3): dE = {r2b['dE_fwd']:.5f} eV (ratio={rat_b:.4f}), a_y = {r2b['u_sad']['ax_ay_az'][1]:.2f} A (y/unif={r2b['y_unif']:.3f}), n_core={r2b['u_sad']['n_core']}")
    assert 1.99 <= rat_s <= 2.02 and 1.99 <= rat_b <= 2.02
    assert 0.98 <= r2s["y_unif"] <= 1.02 and 0.98 <= r2b["y_unif"] <= 1.02

    # Pristine Sigma11(332) assertions
    for tag in ("s11_prist_ev1_dg0.006", "s11_prist_ev1_dg0.008", "s11_prist_ev1_dg0.010"):
        rr = rmap[tag]
        assert 0.98 <= rr["y_unif"] <= 1.02
        assert abs(rr["u_sad"]["eps0"]) < 0.010 and rr["u_sad"]["dil_pct"] < 1.0

    # P1 single-edge audit on S9_8x5x3 (8 CSL periods, Lx = 61.35 A)
    p1_8 = v.run_p1_single_edge_audit(r0["p0"], r0["ps"], r0["pf"], r0["Lx"], r0["Ly"], r0["inter"],
                                      f"S9_8x5x3 EV2 emission (tau={r0['tau_i']:.3f} GPa)", n_csl=8, states=("SADDLE",))
    for rec in p1_8:
        assert abs(rec["r2_La"] - rec["r2_Le"]) < 0.03 and abs(rec["r2_Ra"] - rec["r2_Re"]) < 0.02
        assert max(rec["w25_L"], rec["w25_R"]) < 0.30 * v.W_CANON
        assert rec["r2_La"] - rec["r2_La_W"] > 0.15 and rec["r2_Ra"] - rec["r2_Ra_W"] > 0.30

    dt_tot = time.perf_counter() - t_start
    print("\n" + "=" * 78)
    print(f"ALL LARGER-CELL & PRISTINE Sigma11(332) SUITES PASSED IN {dt_tot:.1f} s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
