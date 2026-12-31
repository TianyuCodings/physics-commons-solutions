#!/usr/bin/env python3
"""
Self-contained deterministic verification script for Physics Commons PC-000806 (PC-806):
"Prevalence of ordered 30-nm chromatin fibers in living cells" (Revision Round 2 for Issue #11888)

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no network, no external packages).
Data: Uses lossless offline bundles in ./data/ (see ./data/PROVENANCE.md).

Reproduces every quantitative number, table, and assertion in ./SOLUTION.md and ./CHANGES.md.
"""

import time
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import pdist
from scipy.ndimage import convolve, gaussian_filter1d
from scipy.optimize import curve_fit, brentq
from scipy.special import j1
from scipy.stats import t as t_dist

DATA_DIR = Path(__file__).resolve().parent / "data"


def dbscan_simple(pts, eps, min_pts):
    """Deterministic exact DBSCAN clustering using scipy.spatial.cKDTree."""
    if len(pts) == 0:
        return np.zeros(0, dtype=int)
    tree = cKDTree(pts)
    nbrs = tree.query_ball_point(pts, eps)
    core = np.array([len(x) >= min_pts for x in nbrs], dtype=bool)
    labels = np.full(len(pts), -1, dtype=int)
    cid = 0
    for i in range(len(pts)):
        if labels[i] != -1 or not core[i]:
            continue
        cid += 1
        queue = [i]
        labels[i] = cid
        while queue:
            cur = queue.pop()
            if core[cur]:
                for nb in nbrs[cur]:
                    if labels[nb] == -1:
                        labels[nb] = cid
                        queue.append(nb)
    return labels


def xie_gradient_exact(data_nm, d=3.0, h=10.0, q=5.0):
    """
    Exact Python translation of Xie et al. (2026) compute_density.m + compute_gradient_magnitude.m
    (Xiehong-usst/DNA-code, d=3 nm grid, h=10 nm top-hat ball, q=5 nm LSQ linear gradient ball).
    """
    x1 = np.arange(data_nm[:, 0].min() - h, data_nm[:, 0].max() + h + 1e-9, d)
    y1 = np.arange(data_nm[:, 1].min() - h, data_nm[:, 1].max() + h + 1e-9, d)
    z1 = np.arange(data_nm[:, 2].min() - h, data_nm[:, 2].max() + h + 1e-9, d)
    X, Y, Z = np.meshgrid(x1, y1, z1, indexing="xy")  # matches MATLAB meshgrid(x, y, z)
    grid = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])
    tree = cKDTree(data_nm)
    cnt = tree.query_ball_point(grid, h, return_length=True)
    vol = (4.0 / 3.0) * np.pi * (h ** 3)
    val = (cnt / vol).reshape(X.shape)

    # For q=5 nm and d=3 nm, points strictly inside ball < 5 nm are the 19 offsets with dx^2+dy^2+dz^2 <= 2*d^2.
    # By reflection symmetry, the OLS gradient equals sum(dx*val)/sum(dx^2) for every interior voxel.
    kx = np.zeros((3, 3, 3), dtype=np.float64)
    for i in range(3):
        for j in range(3):
            for k in range(3):
                dx, dy, dz = (j - 1) * d, (i - 1) * d, (k - 1) * d
                if np.sqrt(dx * dx + dy * dy + dz * dz) < q:
                    kx[i, j, k] = dx
    kx /= np.sum(kx ** 2)
    ky = np.transpose(kx, (1, 0, 2))
    kz = np.transpose(kx, (0, 2, 1))
    gx = convolve(val, -kx, mode="constant", cval=0.0)
    gy = convolve(val, -ky, mode="constant", cval=0.0)
    gz = convolve(val, -kz, mode="constant", cval=0.0)
    gmag = np.sqrt(gx * gx + gy * gy + gz * gz)
    return X, Y, Z, gmag


def run_xie_pipeline_on_sphere(pts_nm, d=3.0, h=10.0, q=5.0, cutoff=1.2e-4):
    """Apply Xie et al.'s gradient-shell + >402-voxel filter + unsplit cylinder fit to a point cloud."""
    X, Y, Z, gmag = xie_gradient_exact(pts_nm, d=d, h=h, q=q)
    mask = gmag > cutoff
    edge_pts = np.column_stack([X[mask], Y[mask], Z[mask]])
    if len(edge_pts) == 0:
        return 0, False, np.nan, np.nan, np.nan
    lbl = dbscan_simple(edge_pts, 5.0, 1)
    best_c, best_sz = None, 0
    for c in range(1, lbl.max() + 1):
        sz = int(np.sum(lbl == c))
        if sz > best_sz:
            best_sz, best_c = sz, c
    # Exact threshold in data_cluster_base_edge_main.m line 56: size(clusters{k},1) > 64/4*pi*8 = 402.12386
    min_vox = (64.0 / 4.0) * np.pi * 8.0
    if best_sz <= min_vox:
        return best_sz, False, np.nan, np.nan, np.nan
    e_cl = edge_pts[lbl == best_c]
    cen = e_cl - e_cl.mean(axis=0)
    ev, evec = np.linalg.eigh(np.cov(cen.T))
    u = evec[:, np.argmax(ev)]
    proj_e = cen @ u
    L = float(np.ptp(proj_e))
    r_e = np.linalg.norm(cen - np.outer(proj_e, u), axis=1)
    D_grad = float(2.0 * np.percentile(r_e, 90))
    c_raw = pts_nm - pts_nm.mean(axis=0)
    p_raw = c_raw @ u
    r_raw = np.linalg.norm(c_raw - np.outer(p_raw, u), axis=1)
    D_raw95 = float(2.0 * np.percentile(r_raw, 95))
    return best_sz, True, L, D_grad, D_raw95


def build_scheffer_dna_and_centers(single_nuc_dna_P, n_nuc=48, R_c=10.5, reset_every=None, seed=5):
    """
    Build Scheffer et al. (2011) native chicken erythrocyte left-handed two-start 30-nm fiber:
    dz_start = 3.4 nm, dphi = -54 deg, start-2 offset = 203 deg (6.5 nuc / 11 nm, pitch = 22.8 nm, D ~ 32 nm).
    Returns DNA P-atom cloud (col 0 = fiber axis z), nucleosome centers, and superhelical axes.
    """
    rng = np.random.default_rng(seed)
    pts_dna, centers, axes = [], [], []
    phi_off = 0.0
    for k in range(n_nuc):
        if reset_every is not None and k > 0 and (k % reset_every == 0):
            phi_off += rng.uniform(0.0, 2.0 * np.pi)
        st = k % 2
        m = k // 2
        z = m * 3.4 + st * 1.7
        phi = np.deg2rad(m * (-54.0) + st * 203.0) + phi_off
        c = np.array([z, R_c * np.cos(phi), R_c * np.sin(phi)])
        # single_nuc_dna_P has col 0 = superhelical axis -> align to tangent vector e_t (perp to fiber axis)
        e_t = np.array([0.0, -np.sin(phi), np.cos(phi)])
        e_r = np.array([0.0, np.cos(phi), np.sin(phi)])
        e_z = np.array([1.0, 0.0, 0.0])
        R_mat = np.column_stack([e_t, e_r, e_z])
        pts_dna.append(single_nuc_dna_P @ R_mat.T + c)
        centers.append(c)
        axes.append(e_t)
    pts_dna = np.vstack(pts_dna)
    pts_dna[:, 0] -= pts_dna[:, 0].mean()
    centers = np.array(centers)
    centers[:, 0] -= centers[:, 0].mean()
    return pts_dna, centers, np.array(axes)


def helical_layer_line_permutation_test(pts_nm, rng, n_perm=400, half_win=20.0):
    """
    Curved-spine cylindrical helical layer-line permutation test for n in {-2,-1,+1,+2} over d in [9, 30] nm.
    Permuting azimuth phi while preserving arc-length s tests helical coupling without envelope bias.
    """
    cen = pts_nm - pts_nm.mean(axis=0)
    ev, evec = np.linalg.eigh(np.cov(cen.T))
    ord_ev = np.argsort(ev)[::-1]
    pr = cen @ evec[:, ord_ev]
    L_str = float(np.ptp(pr[:, 0]))
    ord_z = np.argsort(pr[:, 0])
    ps = pr[ord_z]
    if L_str > 60.0:
        sp = np.array([ps[np.abs(ps[:, 0] - ps[i, 0]) <= half_win, 1:3].mean(axis=0) for i in range(len(ps))])
        ds = np.sqrt(np.diff(ps[:, 0]) ** 2 + np.diff(sp[:, 0]) ** 2 + np.diff(sp[:, 1]) ** 2)
        s_arc = np.concatenate([[0.0], np.cumsum(ds)])
        dxy = ps[:, 1:3] - sp
    else:
        s_arc = ps[:, 0] - ps[0, 0]
        dxy = ps[:, 1:3]
    phi = np.arctan2(dxy[:, 1], dxy[:, 0])
    L_arc = float(s_arc[-1])
    d_max = min(30.0, L_arc / 2.2)
    if d_max <= 10.0:
        return None
    d_grid = np.linspace(9.0, d_max, 121)
    q_grid = 2.0 * np.pi / d_grid
    results = {}
    E_qs = np.exp(1j * np.outer(q_grid, s_arc))
    phi_perms = np.empty((len(s_arc), n_perm), dtype=np.float64)
    for k in range(n_perm):
        phi_perms[:, k] = rng.permutation(phi)
    for n_ord in (-2, -1, 1, 2):
        S = np.abs(E_qs @ np.exp(1j * n_ord * phi)) ** 2 / len(s_arc)
        Smax = float(S.max())
        d_pk = float(d_grid[np.argmax(S)])
        Sn_mat = np.abs(E_qs @ np.exp(1j * n_ord * phi_perms)) ** 2 / len(s_arc)
        null_max = Sn_mat.max(axis=0)
        pval = float((np.sum(null_max >= Smax) + 1) / (n_perm + 1))
        results[n_ord] = (Smax, d_pk, float(np.median(null_max)), pval)
    return L_arc, results


def main():
    t0 = time.time()
    print("=" * 80)
    print("PC-000806 VERIFICATION SUITE (Offline, Deterministic, stdlib+numpy+scipy)")
    print("=" * 80)

    # Load offline lossless bundles
    d_f1e = np.load(DATA_DIR / "minflux_Fig1E.npz")
    d_f2a = np.load(DATA_DIR / "minflux_Fig2A.npz")
    d_all = np.load(DATA_DIR / "minflux_all_datasets.npz")
    d_pdb = np.load(DATA_DIR / "pdb_8XJV_and_EMD2601.npz")
    d_kr = np.load(DATA_DIR / "kreysing_2026_source_data.npz")

    # =========================================================================
    # PART 1: FORENSIC RE-ANALYSIS OF XIE ET AL. (2026) MINFLUX PIPELINE & DATA
    # =========================================================================
    print("\n--- PART 1A: Exact Verification Against Xie et al. Saved MATLAB Gradient ---")
    p1e_nm = d_f1e["vox_xyz"].astype(np.float64) * 3.0
    g_matlab = d_f1e["matlab_gradient_magnitude"]
    _, _, _, g_py = xie_gradient_exact(p1e_nm, d=3.0, h=10.0, q=5.0)
    assert g_py.shape == g_matlab.shape, f"Shape mismatch: {g_py.shape} vs {g_matlab.shape}"
    diff_int = np.abs(g_py[1:-1, 1:-1, 1:-1] - g_matlab[1:-1, 1:-1, 1:-1])
    max_diff = float(diff_int.max())
    corr_int = float(np.corrcoef(g_py[1:-1, 1:-1, 1:-1].ravel(), g_matlab[1:-1, 1:-1, 1:-1].ravel())[0, 1])
    print(f"  Grid shape: {g_py.shape} | max grad: MATLAB={g_matlab.max():.6e}, Python={g_py.max():.6e}")
    print(f"  Interior max abs diff = {max_diff:.3e} | Pearson r = {corr_int:.10f}")
    assert max_diff < 1e-14 and corr_int > 0.99999999

    print("\n--- PART 1B: Pipeline Bias Audit on Purely Isotropic Spherical Globules ---")
    rng_sph = np.random.default_rng(123)
    n_sph_tested, n_sph_passed = 0, 0
    for rho in (0.003, 0.006):
        print(f"  Density = {rho * 1000:.1f} locs / 1000 nm^3:")
        for D_true in (12.0, 16.0, 20.0, 25.0, 30.0, 35.0, 40.0):
            R = D_true / 2.0
            N = max(15, int(round(rho * (4.0 / 3.0) * np.pi * (R ** 3))))
            u_dir = rng_sph.normal(size=(N, 3))
            u_dir /= np.linalg.norm(u_dir, axis=1, keepdims=True)
            rad = R * (rng_sph.uniform(0.0, 1.0, size=(N, 1)) ** (1.0 / 3.0))
            pts = np.round((u_dir * rad) / 3.0) * 3.0
            sz, passed, L, Dg, Dr = run_xie_pipeline_on_sphere(pts)
            n_sph_tested += 1
            n_sph_passed += int(passed)
            print(
                f"    D_true={D_true:4.1f} nm (N={N:3d}): edge_vox={sz:4d} (pass>402={int(passed)})"
                f" -> L={L:5.1f} nm, D_grad={Dg:5.1f} nm, D_raw95={Dr:5.1f} nm, L/D_grad={L / Dg:4.2f}"
            )
            assert passed and 23.0 <= Dg <= 52.0 and 1.00 <= L / Dg <= 1.55
    assert n_sph_passed == n_sph_tested == 14
    print(f"  VERIFIED: {n_sph_passed}/{n_sph_tested} (100%) isotropic spheres pass >402 filter as ~24-48 nm cylinders.")

    print("\n--- PART 1C: Xie et al. Saved Fig. 2A Cylinder Fits & Multi-Dataset Census ---")
    pts2a_ori = d_f2a["area1_loc_ori"].astype(np.float64) * 3.0
    cyl_A = d_f2a["cyl_bestA"]
    cyl_B = d_f2a["cyl_bestB"]
    cyl_R = d_f2a["cyl_bestRadius"]
    cyl_L = d_f2a["cyl_lengths"]
    cyl_D = 2.0 * d_f2a["cyl_radii"]
    aspect_grad = cyl_L / cyl_D

    s12_saved, d95_saved, npts_saved, rho_d95_saved, rho_grad_saved = [], [], [], [], []
    for i in range(len(cyl_L)):
        A, B, R, L = cyl_A[i], cyl_B[i], cyl_R[i], cyl_L[i]
        u = (B - A) / L
        v = pts2a_ori - A
        proj = v @ u
        rdist = np.linalg.norm(v - np.outer(proj, u), axis=1)
        sub = pts2a_ori[(proj >= 0.0) & (proj <= L) & (rdist <= R + 2.0)]
        Q = A + np.outer((sub - A) @ u, u)
        s_shift = np.mean(Q - sub, axis=0)
        A1, B1 = A + s_shift, B + s_shift
        p1 = np.clip((sub - A1) @ u, 0.0, L)
        proj_pt = A1 + np.outer(p1, u)
        d95 = float(2.0 * np.percentile(np.linalg.norm(sub - proj_pt, axis=1), 95))
        ev = np.sort(np.linalg.eigvalsh(np.cov(sub.T)))[::-1]
        s12_saved.append(float(np.sqrt(ev[0] / ev[1])))
        d95_saved.append(d95)
        npts_saved.append(len(sub))
        rho_d95_saved.append(len(sub) / (np.pi * (d95 / 2.0) ** 2 * L / 1e3))
        rho_grad_saved.append(len(sub) / (np.pi * (R ** 2) * L / 1e3))

    s12_saved = np.array(s12_saved)
    d95_saved = np.array(d95_saved)
    npts_saved = np.array(npts_saved)
    rho_d95_saved = np.array(rho_d95_saved)
    rho_grad_saved = np.array(rho_grad_saved)
    # Xie et al. conversion: 12 bp / probe at upper-bound f_lab <= 0.80 and assumed p_det = 1 (eta = 0.80 => 15 bp/loc).
    # Because eta = f_lab * p_det <= 0.80 (absent multi-blinking), 15 bp/loc gives only a NOMINAL LOWER BOUND on true DNA density.
    rho_d95_loc_med = float(np.median(rho_d95_saved))
    rho_grad_loc_med = float(np.median(rho_grad_saved))
    dna_d95_med = rho_d95_loc_med * 15.0
    dna_grad_med = rho_grad_loc_med * 15.0
    frac_ld_lt2 = float(np.mean(aspect_grad < 2.0))
    frac_ld_lt3 = float(np.mean(aspect_grad < 3.0))
    frac_s12_lt15 = float(np.mean(s12_saved < 1.5))
    frac_s12_lt20 = float(np.mean(s12_saved < 2.0))
    print(f"  Fig 2A Xie saved cylinders (n={len(cyl_L)}, {npts_saved.sum()}/{len(pts2a_ori)} raw locs = {100*npts_saved.sum()/len(pts2a_ori):.1f}%):")
    print(f"    L: med={np.median(cyl_L):.2f} nm (mean={cyl_L.mean():.2f}, range {cyl_L.min():.1f}-{cyl_L.max():.1f})")
    print(f"    D_grad=2R: med={np.median(cyl_D):.2f} nm (mean={cyl_D.mean():.2f}) | D_raw95: med={np.median(d95_saved):.2f} nm")
    print(f"    L/D_grad: med={np.median(aspect_grad):.2f} | <2: {int(np.sum(aspect_grad<2))}/35 ({100*frac_ld_lt2:.1f}%) | <3: {int(np.sum(aspect_grad<3))}/35 ({100*frac_ld_lt3:.1f}%)")
    print(f"    PCA s1/s2: med={np.median(s12_saved):.2f} | <1.5: {int(np.sum(s12_saved<1.5))}/35 ({100*frac_s12_lt15:.1f}%) | <2.0: {int(np.sum(s12_saved<2.0))}/35 ({100*frac_s12_lt20:.1f}%)")
    print(f"    Raw localization density: D_raw95 med={rho_d95_loc_med:.3f} (range {rho_d95_saved.min():.3f}-{rho_d95_saved.max():.3f}) | R_grad med={rho_grad_loc_med:.3f} (range {rho_grad_saved.min():.3f}-{rho_grad_saved.max():.3f}) locs/10^3 nm^3")
    print(f"    Nominal lower-bound DNA density at eta=0.80 (15 bp/loc): med={dna_d95_med:.1f} Mbp/um^3 (D_raw95 vol, range {rho_d95_saved.min()*15:.1f}-{rho_d95_saved.max()*15:.1f}) | med={dna_grad_med:.1f} Mbp/um^3 (R_grad vol)")
    print(f"    Largest cluster (cyl 2): N={npts_saved[2]} ({100*npts_saved[2]/npts_saved.sum():.1f}% of fiber locs), L={cyl_L[2]:.1f} nm, D95={d95_saved[2]:.1f} nm, s1/s2={s12_saved[2]:.2f}")
    assert abs(np.median(aspect_grad) - 1.29) < 0.02
    assert int(np.sum(aspect_grad < 2.0)) == 29 and int(np.sum(s12_saved < 1.5)) == 22
    assert 1.65 <= rho_d95_loc_med <= 1.75 and 1.42 <= rho_grad_loc_med <= 1.52
    assert 24.0 <= dna_d95_med <= 27.0 and 21.0 <= dna_grad_med <= 23.0

    # Local 10-nm density & full cluster census across all 7 datasets
    datasets = [
        ("In vitro 30-nm S16C", d_all["S16C_xyz"].astype(np.float64) * 3.0, 15.0, 20),
        ("Fixed U2OS Fig2A", pts2a_ori, 15.0, 20),
        ("Fixed U2OS Fig4A ctrl", d_all["Fig4A_ctrl_xyz"].astype(np.float64) * 3.0, 15.0, 20),
        ("Fixed U2OS Fig4A +TSA", d_all["Fig4A_tsa_xyz"].astype(np.float64) * 3.0, 15.0, 20),
        ("Fixed U2OS Fig1E fiber", d_all["Fig1E_tif_xyz"].astype(np.float64) * 3.0, 25.0, 10),
        ("Live U2OS S17A (15nm)", d_all["Live_S17A_xyz"].astype(np.float64) * 3.0, 15.0, 8),
        ("Live U2OS S17A (25nm)", d_all["Live_S17A_xyz"].astype(np.float64) * 3.0, 25.0, 10),
        ("Live U2OS S17B +TSA", d_all["Live_S17B_tsa_xyz"].astype(np.float64) * 3.0, 25.0, 10),
    ]
    print("\n  Multi-dataset local density & helical layer-line permutation census (Bonferroni p < 0.0025):")
    rng_perm = np.random.default_rng(202601)
    fixed_elong_tested = 0
    fixed_elong_sig = 0
    fixed_elong_hiN_vals = []
    s16c_top_info = None
    for name, pts_nm, eps, mp in datasets:
        tree = cKDTree(pts_nm)
        nn = tree.query(pts_nm, k=2)[0][:, 1]
        n10 = tree.query_ball_point(pts_nm, 10.0, return_length=True) - 1
        lbl = dbscan_simple(pts_nm, eps, mp)
        n_cl = int(lbl.max())
        s12_list, n_list, L_list, D95_list, rho_list = [], [], [], [], []
        n_el_test, n_el_sig, best_p = 0, 0, 1.0
        for c in range(1, n_cl + 1):
            sub = pts_nm[lbl == c]
            if len(sub) < mp:
                continue
            cen = sub - sub.mean(axis=0)
            ev, evec = np.linalg.eigh(np.cov(cen.T))
            ord_ev = np.argsort(ev)[::-1]
            ev = ev[ord_ev]
            pr = cen @ evec[:, ord_ev]
            L = float(np.ptp(pr[:, 0]))
            D95 = float(2.0 * np.percentile(np.sqrt(pr[:, 1] ** 2 + pr[:, 2] ** 2), 95))
            s12 = float(np.sqrt(ev[0] / max(ev[1], 1e-12)))
            vol_k = np.pi * (D95 / 2.0) ** 2 * max(L, 1.0) / 1e3
            rho_k = len(sub) / vol_k
            if name == "In vitro 30-nm S16C" and (s16c_top_info is None or rho_k > s16c_top_info[4]):
                s16c_top_info = (c, len(sub), L, D95, rho_k)
            s12_list.append(s12)
            n_list.append(len(sub))
            L_list.append(L)
            D95_list.append(D95)
            rho_list.append(rho_k)
            if s12 >= 2.0 and L >= 50.0 and len(sub) >= 60:
                res = helical_layer_line_permutation_test(sub, rng_perm, n_perm=400)
                if res is not None:
                    _, hdict = res
                    p_min = min(v[3] for v in hdict.values())
                    best_p = min(best_p, p_min)
                    n_el_test += 1
                    is_sig = p_min < 0.0025
                    n_el_sig += int(is_sig)
                    if name in ("Fixed U2OS Fig2A", "Fixed U2OS Fig4A ctrl", "Fixed U2OS Fig1E fiber"):
                        fixed_elong_tested += 1
                        fixed_elong_sig += int(is_sig)
                        if len(sub) >= 195:
                            fixed_elong_hiN_vals.append(len(sub))
        s12_a = np.array(s12_list) if s12_list else np.array([])
        n_a = np.array(n_list) if n_list else np.array([])
        frac_glob = float(np.mean(s12_a < 2.0)) if len(s12_a) else 0.0
        loc_frac_el = float(n_a[s12_a >= 2.0].sum() / len(pts_nm)) if len(s12_a) else 0.0
        max_rho = float(max(rho_list)) if rho_list else 0.0
        print(
            f"    {name:22s}: N={len(pts_nm):5d}, NN_med={np.median(nn):4.1f}nm, nbr10 med={np.median(n10):4.1f} (p90={np.percentile(n10,90):5.1f})"
            f" | cl={len(s12_a):2d}, glob(s1/s2<2)={100*frac_glob:5.1f}%, loc_in_elong={100*loc_frac_el:4.1f}%"
            f" | hel_sig={n_el_sig}/{n_el_test} (min_p={best_p:.3f}), max_rho={max_rho:5.2f}/10^3nm3"
        )
    print(f"  In vitro S16C densest 12-mer unit (cl {s16c_top_info[0]}): N={s16c_top_info[1]}, L={s16c_top_info[2]:.1f} nm, D95={s16c_top_info[3]:.1f} nm, rho={s16c_top_info[4]:.2f}/10^3nm3")
    print(f"  TOTAL fixed-cell elongated clusters tested (N>=60, L>=50nm, s1/s2>=2): {fixed_elong_sig}/{fixed_elong_tested} significant (including {len(fixed_elong_hiN_vals)} high-N clusters with N={min(fixed_elong_hiN_vals)}-{max(fixed_elong_hiN_vals)}).")
    assert fixed_elong_tested == 19 and fixed_elong_sig == 0 and len(fixed_elong_hiN_vals) == 11

    # =========================================================================
    # PART 1D: ATOMIC 8XJV & SCHEFFER 2011 HELICAL DETECTION POWER & MOTION BLUR
    # =========================================================================
    print("\n--- PART 1D: Positive-Control Helical Layer-Line Power & Shot-Noise / Motion-Blur Bound ---")
    xyzA = d_pdb["dna_P_chainA_nm"]
    xyzB = d_pdb["dna_P_chainB_nm"]
    is_at_A = d_pdb["is_at_chainA"]
    xyz_8xjv = np.vstack([xyzA, xyzB])
    mu_8 = xyz_8xjv.mean(axis=0)
    ev8, evec8 = np.linalg.eigh(np.cov((xyz_8xjv - mu_8).T))
    evec8 = evec8[:, np.argsort(ev8)[::-1]]
    p_8xjv_al = (xyz_8xjv - mu_8) @ evec8
    at_idx = [i for i in range(len(is_at_A) - 3) if is_at_A[i : i + 4].sum() >= 3]
    p_8xjv_at = (xyzA[at_idx] - mu_8) @ evec8

    L_8xjv = float(np.ptp(p_8xjv_al[:, 0]))
    r_8xjv = np.sqrt(p_8xjv_al[:, 1] ** 2 + p_8xjv_al[:, 2] ** 2)
    D95_8xjv = float(2.0 * np.percentile(r_8xjv, 95))
    vol_8xjv_nm3 = float(np.pi * (D95_8xjv / 2.0) ** 2 * L_8xjv)
    rho_8xjv_Mbp = (len(p_8xjv_al) / 2.0) / vol_8xjv_nm3 * 1e3  # Mbp / um^3
    rho_scheffer_Mbp = (6.5 * 212.0) / (np.pi * (16.0 ** 2) * 11.0) * 1e3  # 6.5 nuc/11nm, 212 bp, D=32 nm
    print(f"  Atomic PDB 8XJV (12-mer, 177-bp NRL): L={L_8xjv:.2f} nm, D95={D95_8xjv:.2f} nm, rho_DNA={rho_8xjv_Mbp:.1f} Mbp/um^3")
    print(f"  Scheffer (2011) native 30-nm fiber (212-bp NRL, 6.5 nuc/11nm, D=32 nm): rho_DNA={rho_scheffer_Mbp:.1f} Mbp/um^3")
    assert 90.0 <= rho_8xjv_Mbp <= 95.0 and 154.0 <= rho_scheffer_Mbp <= 158.0

    def make_36mer(pts):
        out = []
        for rep in range(3):
            ang = np.deg2rad(rep * (30.0 / 25.4 * 360.0))
            Rz = np.array([[1.0, 0.0, 0.0], [0.0, np.cos(ang), -np.sin(ang)], [0.0, np.sin(ang), np.cos(ang)]])
            out.append(pts @ Rz.T + np.array([rep * 30.0, 0.0, 0.0]))
        return np.vstack(out)

    p36_all = make_36mer(p_8xjv_al)
    p36_at = make_36mer(p_8xjv_at)
    p_sch_cont, _, _ = build_scheffer_dna_and_centers(d_pdb["single_nuc_dna_P_nm"], n_nuc=48, reset_every=None)
    p_sch_40, _, _ = build_scheffer_dna_and_centers(d_pdb["single_nuc_dna_P_nm"], n_nuc=48, reset_every=24, seed=5)

    d_grid = np.linspace(9.0, 30.0, 121)
    q_grid = 2.0 * np.pi / d_grid
    rng_pow = np.random.default_rng(99)
    for label, src in [
        ("Atomic 8XJV 36-mer (all DNA)", p36_all),
        ("Atomic 8XJV 36-mer (AT-tract)", p36_at),
        ("Scheffer 2011 48-mer (cont.)", p_sch_cont),
        ("Scheffer 2011 48-mer (xi=40nm)", p_sch_40),
    ]:
        z, phi = src[:, 0], np.arctan2(src[:, 2], src[:, 1])
        best_F2, best_n, best_d = 0.0, 1, 22.8
        for n_ord in (-2, -1, 1, 2):
            F2 = np.abs(np.exp(1j * (np.outer(q_grid, z) + n_ord * phi[None, :])).mean(axis=1)) ** 2
            if F2.max() > best_F2:
                best_F2, best_n, best_d = float(F2.max()), n_ord, float(d_grid[np.argmax(F2)])
        N_min = 1.0 + 8.0 / best_F2
        print(f"  {label:32s}: dom n={best_n:+d} @ d={best_d:5.2f} nm, |F|^2={best_F2:.4f}, N_min(S>9)={N_min:.0f}")
        for sm in (0.0, 3.0, 6.0):
            res_str = []
            for N in (40, 200, 600):
                hits = 0
                for _ in range(100):
                    idx = rng_pow.choice(len(src), N, replace=True)
                    sub = src[idx] + rng_pow.normal(0.0, np.sqrt(0.42 ** 2 + sm ** 2), (N, 3))
                    sub = np.round(sub / 3.0) * 3.0
                    zs, phis = sub[:, 0], np.arctan2(sub[:, 2], sub[:, 1])
                    S = np.abs(np.exp(1j * (np.outer(q_grid, zs) + best_n * phis[None, :])).sum(axis=1)) ** 2 / N
                    if S.max() > 9.0:
                        hits += 1
                res_str.append(f"N={N}:{hits/100:.2f}")
                if sm == 0.0 and N == 600:
                    assert hits >= 98, f"Expected >=98% power at N=600 for {label}, got {hits}%"
                if sm == 6.0 and N == 40:
                    assert hits <= 5
            print(f"    sigma_mot={sm:3.1f} nm -> power(S>9): " + ", ".join(res_str))

    # =========================================================================
    # PART 1E: EFFICIENCY-CALIBRATION & DENSITY AUDIT (MINFLUX vs 30-nm / ZIGZAG / BULK CRYO-ET)
    # =========================================================================
    print("\n--- PART 1E: Labelling-Plus-Detection Efficiency Audit & Isolated-Zigzag vs Bulk Cryo-ET ---")
    # True DNA density obeys rho_DNA_true = (b_site / eta) * rho_loc, with b_site = 12 bp/probe and
    # combined efficiency eta = f_lab * p_det. Because Xie et al. take f_lab <= 0.80 (an upper bound from
    # Loontiens 1990) and implicitly assume p_det = 1 despite acknowledging subsampling (PMC12875114),
    # 15 bp/loc yields only a nominal LOWER bound on rho_DNA_true (absent multi-blinking), NOT an upper bound.
    b_site = 12.0  # bp per bound probe (Xie et al. 2026)
    rho_loc_xie = 34.0 / 15.0  # 2.267 locs / 10^3 nm^3 implied by 34 Mbp/um^3 at eta=0.80
    print("  Break-even combined efficiency eta_req = 12 * rho_loc / rho_target to match canonical 30-nm fibers:")
    eta_30nm = {}
    for src_label, r_loc in [
        ("Xie reported median (34 @ eta=0.80)", rho_loc_xie),
        ("Fig 2A saved D_raw95 median", rho_d95_loc_med),
        ("Fig 2A saved R_grad median", rho_grad_loc_med),
    ]:
        e_8xjv = b_site * r_loc / rho_8xjv_Mbp
        e_sch = b_site * r_loc / rho_scheffer_Mbp
        eta_30nm[src_label] = (e_8xjv, e_sch)
        print(
            f"    {src_label:36s} (rho_loc={r_loc:.3f}/10^3nm3): "
            f"eta_req(PDB 8XJV {rho_8xjv_Mbp:.1f})={100*e_8xjv:4.1f}%, "
            f"eta_req(Scheffer {rho_scheffer_Mbp:.1f})={100*e_sch:4.1f}%"
        )
    # All break-even efficiencies sit well inside the physically plausible subsampled regime (11-30% << 80%):
    assert 0.28 <= eta_30nm["Xie reported median (34 @ eta=0.80)"][0] <= 0.31
    assert 0.16 <= eta_30nm["Xie reported median (34 @ eta=0.80)"][1] <= 0.19
    assert 0.21 <= eta_30nm["Fig 2A saved D_raw95 median"][0] <= 0.24
    assert 0.12 <= eta_30nm["Fig 2A saved D_raw95 median"][1] <= 0.15
    assert 0.18 <= eta_30nm["Fig 2A saved R_grad median"][0] <= 0.20
    assert 0.10 <= eta_30nm["Fig 2A saved R_grad median"][1] <= 0.13
    s16c_at_eta1 = s16c_top_info[4] * b_site
    print(f"  In vitro S16C cl 3 non-transferability check: rho_loc={s16c_top_info[4]:.2f}/10^3nm3 -> {s16c_at_eta1:.1f} Mbp/um^3 even at eta=1.0 ({s16c_at_eta1/rho_8xjv_Mbp:.2f}x PDB 8XJV), confirming coverslip control cannot calibrate cellular eta.")
    assert s16c_at_eta1 > 2.0 * rho_8xjv_Mbp
    print("  VERIFIED: Without independent cellular calibration of eta = f_lab*p_det, MINFLUX localization density CANNOT rule out canonical 30-nm fibers (eta_req = 11.3%-29.5%).")

    rho_det_kr = d_kr["fig2b_rho_det_um3"]  # nuc / um^3 (n=14 tomograms)
    nrl_kr_mean = float(np.mean(d_kr["fig4c_nrl_bp"]))
    ll_kr_mean = float(np.mean(d_kr["fig4c_linker_bp"]))
    ll_kr_std = float(np.std(d_kr["fig4c_linker_bp"]))
    r1_kr_mean = float(np.mean(d_kr["fig4d_r_i_i1_nm"]))
    r1_kr_std = float(np.std(d_kr["fig4d_r_i_i1_nm"]))
    print(f"  Kreysing (2026) Source Data Fig 4c-d: linker={ll_kr_mean:.2f}+/-{ll_kr_std:.2f} bp (NRL={nrl_kr_mean:.2f} bp), r_(i,i+1)={r1_kr_mean:.2f}+/-{r1_kr_std:.2f} nm")
    bulk_det_med = float(np.median(rho_det_kr) * 200.0 / 1e6)
    bulk_det_mean = float(np.mean(rho_det_kr) * 200.0 / 1e6)
    bulk_bal_med = bulk_det_med * 2.14
    bulk_bal_mean = bulk_det_mean * 2.14
    print(f"  Kreysing (2026) Fig 2b bulk DNA density (200 bp/nuc):")
    print(f"    Uncorrected detected : med={bulk_det_med:.1f}, mean={bulk_det_mean:.1f} Mbp/um^3 (range {rho_det_kr.min()*200/1e6:.1f}-{rho_det_kr.max()*200/1e6:.1f})")
    print(f"    2.14x angular-bal.   : med={bulk_bal_med:.1f}, mean={bulk_bal_mean:.1f} Mbp/um^3 (range {2.14*rho_det_kr.min()*200/1e6:.1f}-{2.14*rho_det_kr.max()*200/1e6:.1f})")

    rng_kz = np.random.default_rng(77)
    zz_results = {}
    for p_st in (0.20, 0.25, 0.35, 0.45, 1.00):
        D95_l, rho_l = [], []
        for _ in range(200):
            pts = []
            z, psi = 0.0, 0.0
            for k in range(30):
                is_st = rng_kz.random() < p_st
                r1 = np.clip(rng_kz.normal(26.2, 4.0), 15.0, 36.0)
                dz = np.clip(rng_kz.normal(5.5 if is_st else 14.0, 1.5), 3.0, r1 - 2.0)
                W_cc = np.sqrt(max(r1 * r1 - dz * dz, 16.0))
                psi += rng_kz.normal(0.0, 0.35)
                sgn = 1.0 if (k % 2 == 0) else -1.0
                c = np.array([sgn * 0.5 * W_cc * np.cos(psi), sgn * 0.5 * W_cc * np.sin(psi), z])
                ang = rng_kz.uniform(0.0, 2.0 * np.pi, 10)
                rad = rng_kz.uniform(3.0, 5.5, 10)
                ax = rng_kz.normal(size=3)
                ax /= np.linalg.norm(ax)
                e1 = np.cross(ax, [1.0, 0.0, 0.0] if abs(ax[0]) < 0.8 else [0.0, 1.0, 0.0])
                e1 /= np.linalg.norm(e1)
                e2 = np.cross(ax, e1)
                pts.append(c + np.outer(rad * np.cos(ang), e1) + np.outer(rad * np.sin(ang), e2))
                z += dz
            pts = np.vstack(pts)
            cen = pts - pts.mean(axis=0)
            ev, evec = np.linalg.eigh(np.cov(cen.T))
            ord_ev = np.argsort(ev)[::-1]
            pr = cen @ evec[:, ord_ev]
            L = float(np.ptp(pr[:, 0]))
            D95 = float(2.0 * np.percentile(np.sqrt(pr[:, 1] ** 2 + pr[:, 2] ** 2), 95))
            vol_um3 = np.pi * (D95 / 2.0) ** 2 * L / 1e9
            D95_l.append(D95)
            rho_l.append((30.0 * 200.0 / 1e6) / vol_um3)
        dm, ds = float(np.mean(D95_l)), float(np.std(D95_l))
        rm, rs = float(np.mean(rho_l)), float(np.std(rho_l))
        zz_results[p_st] = (dm, ds, rm, rs)
        ratio_xie = 34.0 / rm
        eta_req_xie_zz = b_site * rho_loc_xie / rm
        eta_req_f2a_zz = b_site * rho_d95_loc_med / rm
        print(
            f"  Isolated zigzag p_stack={p_st:.2f}: D95={dm:.1f}+/-{ds:.1f} nm | rho_DNA={rm:.1f}+/-{rs:.1f} Mbp/um^3 "
            f"(Xie 34/model={ratio_xie:.2f}x; eta_req: Xie={100*eta_req_xie_zz:.1f}%, Fig2A_D95={100*eta_req_f2a_zz:.1f}%)"
        )
    # Verify explicitly that physical stacking fractions (<0.50) fall 1.6-1.9x below Xie et al.'s nominal 34 Mbp/um^3,
    # requiring unphysical eta_req > 125% (so incomplete detection eta < 0.80 widens, not closes, the shortfall):
    assert zz_results[0.20][2] < 19.5 and zz_results[0.45][2] < 22.5
    assert 33.0 <= zz_results[1.00][2] <= 38.0
    assert (b_site * rho_loc_xie / zz_results[0.45][2]) > 1.25
    assert (b_site * rho_loc_xie / zz_results[0.20][2]) > 1.45
    print("  VERIFIED: Isolated single-chain zigzag at physical p_stack<=0.45 gives 18.3-21.1 Mbp/um^3 (1.6-1.9x below Xie's nominal 34 Mbp/um^3, requiring eta_req=129%-148%; NOT a density match).")

    # =========================================================================
    # PART 2: EXACT STATISTICAL MECHANICS & CONDITIONAL MARKOV/ZIMM-BRAGG MODEL
    # =========================================================================
    print("\n--- PART 2A: Exact Elastic Twist-Registry Penalty E_twist (k_B T) ---")
    b = 0.34        # nm/bp
    l_p = 50.0      # nm (Koslover et al. 2010)
    l_t = 110.0     # nm (Koslover et al. 2010)
    h0 = 10.46      # bp/turn
    omega0 = 2.0 * np.pi / h0

    def wrap_pi(a):
        return (a + np.pi) % (2.0 * np.pi) - np.pi

    for L_bp in (30.0, 40.0, 50.0, 60.0):
        es = [0.5 * (l_t / (b * L_bp)) * (wrap_pi(omega0 * db) ** 2) for db in (1, 2, 3, 4, 5)]
        print(f"  L={L_bp:2.0f} bp ({L_bp*b:4.1f} nm): E_twist(1..5 bp) = " + ", ".join(f"{e:5.2f}" for e in es) + " k_B T")
    assert 5.8 <= 0.5 * (l_t / (b * 40.0)) * (wrap_pi(omega0 * 2) ** 2) <= 5.9

    print("\n--- PART 2B: Coherent-Run Fraction Across Genomic Regimes (Exact Formula + MC Check) ---")
    rng_el = np.random.default_rng(42)
    N_mc = 200000

    def step_registry_prob(mean_L_bp, sigma_L, dG_net, f_H1=1.0, quantized_10bp=False, sigma_eps=1.5):
        if not quantized_10bp:
            dL = rng_el.normal(0.0, sigma_L, N_mc)
        else:
            n_st = np.round(rng_el.normal(0.0, sigma_L / h0, N_mc))
            dL = n_st * h0 + rng_el.normal(0.0, sigma_eps, N_mc)
        L_eff = np.clip(mean_L_bp + dL, 10.0, 120.0)
        dphi = wrap_pi(omega0 * dL)
        E_tw = 0.5 * (l_t / (b * L_eff)) * (dphi ** 2)
        p_tw = f_H1 * float(np.mean(1.0 / (1.0 + np.exp(np.clip(E_tw - dG_net, -50.0, 50.0)))))
        E_rad = 0.5 * (l_p / (b * L_eff)) * ((0.28 * dL / (b * L_eff)) ** 2)
        p_full = f_H1 * float(np.mean((1.0 / (1.0 + np.exp(np.clip(E_tw + E_rad - dG_net, -50.0, 50.0)))) * (np.abs(dL) <= 15.0)))
        return p_tw, p_full

    def frac_in_runs_geom(p, M):
        return (p ** (M - 1)) * (M - (M - 1) * p)

    p_chk = 0.70
    steps_chk = rng_el.random(1_000_000) < p_chk
    edges = np.flatnonzero(np.diff(np.concatenate([[0], steps_chk.astype(int), [0]])))
    run_nuc = (edges[1::2] - edges[0::2]) + 1
    for M_chk in (4, 8, 12):
        f_emp = float(run_nuc[run_nuc >= M_chk].sum()) / (len(steps_chk) + 1)
        f_th = frac_in_runs_geom(p_chk, M_chk)
        assert abs(f_emp - f_th) < 0.005, f"Identity mismatch M={M_chk}: {f_emp} vs {f_th}"
    print("  Verified exact run-length identity f(M) = p^{M-1}[M - (M-1)p] against 10^6-step MC (<0.005).")

    regimes = [
        ("Chicken erythrocyte (H1+H5=1.3, uniform)", 65.0, 1.5, 6.0, 1.00, False, 1.5),
        ("Chicken erythrocyte (10n phased, eps=1.5)", 65.0, 5.0, 6.0, 1.00, True, 1.5),
        ("Human heterochromatin (unphased, dG=2, fH1=0.82)", 53.0, 14.5, 2.0, 0.82, False, 1.5),
        ("Human heterochromatin (unphased, dG=4, fH1=0.90)", 53.0, 14.5, 4.0, 0.90, False, 1.5),
        ("Human heterochromatin (10n phased, eps=1.5, dG=4)", 53.0, 14.5, 4.0, 0.90, True, 1.5),
        ("Human heterochromatin (10n phased, eps=2.0, dG=4)", 53.0, 14.5, 4.0, 0.90, True, 2.0),
        ("Drosophila cHC (Fatmaoui 2026: 29+/-14bp, dG=3)", 29.0, 14.0, 3.0, 0.80, False, 1.5),
        ("Human euchromatin (Valouev: 43bp, fH1=0.6, dG=1)", 43.0, 14.0, 1.0, 0.60, False, 1.5),
        ("Human mitotic (HeLa/RPE-1: 37bp, fH1=0.7, dG=1)", 37.0, 14.0, 1.0, 0.70, False, 1.5),
    ]
    print(f"  {'Regime':50s} | {'p_tw':>6s} | {'p_full':>6s} | {'<N>':>5s} | {'f_tw(>=4)':>9s} | {'f_tw(>=12)':>10s} | {'f_full(>=12)':>12s}")
    for name, Lbp, sig, dG, fH1, q10, eps_p in regimes:
        ptw, pfull = step_registry_prob(Lbp, sig, dG, fH1, q10, eps_p)
        print(
            f"  {name:50s} | {ptw:6.3f} | {pfull:6.3f} | {1/(1-ptw):5.2f} | {frac_in_runs_geom(ptw,4):9.4f} | {frac_in_runs_geom(ptw,12):10.2e} | {frac_in_runs_geom(pfull,12):12.2e}"
        )
        if "Chicken erythrocyte" in name:
            assert frac_in_runs_geom(ptw, 12) > 0.50
        elif "unphased" in name or "Drosophila" in name or "euchromatin" in name or "mitotic" in name:
            assert frac_in_runs_geom(ptw, 12) < 1e-4
        elif "10n phased" in name:
            f_tw_12 = frac_in_runs_geom(ptw, 12)
            f_full_12 = frac_in_runs_geom(pfull, 12)
            if "eps=1.5" in name:
                assert 0.055 <= f_tw_12 <= 0.062 and 0.0020 <= f_full_12 <= 0.0030
            else:
                assert 0.009 <= f_tw_12 <= 0.011 and 0.0003 <= f_full_12 <= 0.0005
    print("  NOTE: Best-case 10n-bp phased heterochromatin fractions (0.99%-5.84% twist-only; 0.038%-0.25% twist+radial) are strictly WITHIN phased loci alone (no genome-wide share computed).")

    print("\n--- PART 2C: Conditional 2-State Markov Sensitivity & Empirical Kreysing Fig 4g (p_s, q11) ---")
    def f_markov(ps, q11, K):
        return ps * (q11 ** (K - 1)) * (K - (K - 1) * q11)

    # Verify Markov formula by 10^6-step MC chain
    ps_c, q11_c = 0.35, 0.60
    q01_c = ps_c * (1.0 - q11_c) / (1.0 - ps_c)
    st = np.zeros(1_000_000, dtype=bool)
    u_m = rng_el.random(1_000_000)
    cur = True if u_m[0] < ps_c else False
    st[0] = cur
    for i in range(1, len(st)):
        cur = (u_m[i] < q11_c) if cur else (u_m[i] < q01_c)
        st[i] = cur
    ed = np.flatnonzero(np.diff(np.concatenate([[0], st.astype(int), [0]])))
    rl = ed[1::2] - ed[0::2]
    for K_c in (2, 6, 10):
        f_emp = float(rl[rl >= K_c].sum()) / len(st)
        assert abs(f_emp - f_markov(ps_c, q11_c, K_c)) < 0.005
    print("  Verified exact Markov identity f_K = p_s * q11^{K-1}[K - (K-1)q11] against 10^6-step MC (<0.005).")

    print("  Conditional parametric sensitivity grid (strictly conditional on assumed (p_s, q11); no q11<=0.30 claimed from Chen 2025):")
    for ps in (0.25, 0.35, 0.45):
        for q11 in (ps, 0.50, 0.65):
            if q11 < ps - 1e-9:
                continue
            print(
                f"    p_s={ps:.2f}, q11={q11:.2f} (coop {q11/ps:.2f}x): "
                f"f(4-mer,K=2)={f_markov(ps,q11,2):.4f}, f(8-mer,K=6)={f_markov(ps,q11,6):.5f}, "
                f"f(12-mer,K=10)={f_markov(ps,q11,10):.2e}, f(20-mer,K=18)={f_markov(ps,q11,18):.2e}"
            )
    # Exact table-consistency assertions (fixes mitotic table conflict!)
    assert abs(f_markov(0.25, 0.25, 10) - 7.39e-6) < 5e-8
    assert abs(f_markov(0.35, 0.35, 10) - 1.89e-4) < 5e-6
    assert abs(f_markov(0.45, 0.45, 10) - 2.03e-3) < 2e-5
    assert abs(f_markov(0.45, 0.65, 10) - 3.87e-2) < 5e-4

    # Direct empirical measurement of (p_s, q11) from Kreysing et al. (2026) Figure 4g source data
    t_ids = d_kr["fig4g_tomo_id"]
    c_ids = d_kr["fig4g_cluster"]
    p1s, p2s, p3s = d_kr["fig4g_p1"], d_kr["fig4g_p2"], d_kr["fig4g_p3"]
    r2_all, th_all = d_kr["fig4g_r_i_i2_nm"], d_kr["fig4g_theta_deg"]
    by_tc = defaultdict(list)
    for idx in range(len(t_ids)):
        by_tc[(int(t_ids[idx]), int(c_ids[idx]))].append(idx)
    pair_idx = []
    for key, idxs in by_tc.items():
        for a in range(len(idxs)):
            i1 = idxs[a]
            for b_i in range(a + 1, len(idxs)):
                i2 = idxs[b_i]
                if (p2s[i2] in (p1s[i1], p3s[i1])) and (p2s[i1] in (p1s[i2], p3s[i2])):
                    pair_idx.append((int(t_ids[i1]), i1, i2))
    assert len(t_ids) == 1611 and len(pair_idx) == 373
    p_tomo = np.array([x[0] for x in pair_idx])
    p_i1 = np.array([x[1] for x in pair_idx])
    p_i2 = np.array([x[2] for x in pair_idx])
    tomo_unique = sorted(set(int(x) for x in t_ids))
    t_idx_trip = {tm: np.where(t_ids == tm)[0] for tm in tomo_unique}
    t_idx_pair = {tm: np.where(p_tomo == tm)[0] for tm in tomo_unique}

    print(f"\n  Direct empirical (p_s, q11) from Kreysing (2026) Fig 4g ({len(t_ids)} triplets, {len(pair_idx)} consecutive pairs, 14 tomograms):")
    rng_boot = np.random.default_rng(202602)
    for label, cond in [
        ("r2<18nm", lambda d, a: d < 18.0),
        ("r2<20nm", lambda d, a: d < 20.0),
        ("r2<18 & th<50", lambda d, a: (d < 18.0) & (a < 50.0)),
        ("r2<20 & th<55", lambda d, a: (d < 20.0) & (a < 55.0)),
    ]:
        st_all = cond(r2_all, th_all)
        ps_pt = float(np.mean(st_all))
        s1, s2 = st_all[p_i1], st_all[p_i2]
        n11, n10, n00 = int(np.sum(s1 & s2)), int(np.sum(s1 ^ s2)), int(np.sum(~s1 & ~s2))
        q11_pt = (2.0 * n11) / (2.0 * n11 + n10)
        f12_pt = f_markov(ps_pt, q11_pt, 10)
        q_b_list, f12_b_list = [], []
        for _ in range(2000):
            draw = rng_boot.choice(tomo_unique, len(tomo_unique), replace=True)
            tr_sel = np.concatenate([t_idx_trip[tm] for tm in draw])
            pr_sel = np.concatenate([t_idx_pair[tm] for tm in draw])
            ps_b = float(np.mean(st_all[tr_sel]))
            n11_b = int(np.sum(s1[pr_sel] & s2[pr_sel]))
            n10_b = int(np.sum(s1[pr_sel] ^ s2[pr_sel]))
            if 2 * n11_b + n10_b > 0:
                q_b = (2.0 * n11_b) / (2.0 * n11_b + n10_b)
                q_b_list.append(q_b)
                f12_b_list.append(f_markov(ps_b, q_b, 10))
        q_ub95 = float(np.percentile(q_b_list, 95.0))
        f12_ub95 = float(np.percentile(f12_b_list, 95.0))
        print(
            f"    {label:14s}: p_s={ps_pt:.3f}, q11_emp={q11_pt:.3f} (coop {q11_pt/ps_pt:.2f}x, boot 95% UB={q_ub95:.3f}; n11={n11},n10={n10},n00={n00})"
            f" -> cond. Markov f(12-mer)={100*f12_pt:.3f}% (boot 95% UB={100*f12_ub95:.2f}%)"
        )
        assert 0.15 <= ps_pt <= 0.28 and 0.40 <= q11_pt <= 0.60 and f12_ub95 <= 0.03

    # =========================================================================
    # PART 3A: DATA-DERIVED CRYO-ET g(r) BOUNDS FROM KREYSING (2026) SOURCE DATA
    # =========================================================================
    print("\n--- PART 3A: Data-Derived Cryo-ET g(r) Bounds from Kreysing (2026) Fig 2b & Fig 2d ---")
    r_exp = d_kr["fig2d_r_exp_nm"]
    dr = float(r_exp[1] - r_exp[0])  # 0.9856 nm
    r_edges_exp = np.append(r_exp, r_exp[-1] + dr)
    sv_exp = (4.0 / 3.0) * np.pi * (r_edges_exp[1:] ** 3 - r_edges_exp[:-1] ** 3)
    g_tomos = d_kr["fig2d_g_tomograms"]  # (14, 80)
    g_mean_file = d_kr["fig2d_g_mean"]
    g_mean = g_tomos.mean(axis=0)
    g_sem = g_tomos.std(axis=0, ddof=1) / np.sqrt(len(g_tomos))
    assert np.max(np.abs(g_mean - g_mean_file)) < 1e-6, "Mean g(r) mismatch vs Figure2d.txt"

    rho_det_med = float(np.median(rho_det_kr))
    rho_det_mean = float(np.mean(rho_det_kr))
    rho_bal_med = 2.14 * rho_det_med
    rho_bal_mean = 2.14 * rho_det_mean
    print(f"  Fig 2b detected density (n=14): med={rho_det_med:,.0f}, mean={rho_det_mean:,.0f} nuc/um^3")
    print(f"  After 2.14x HEALPix angular-bin balancing correction: med={rho_bal_med:,.0f}, mean={rho_bal_mean:,.0f} nuc/um^3")
    print(f"  Fig 2d g(r) gradual decay: g(14.8nm)={g_mean[15]:.3f}+/-{g_sem[15]:.3f}, g(20.7nm)={g_mean[21]:.3f}+/-{g_sem[21]:.3f}, g(30.6nm)={g_mean[31]:.3f}+/-{g_sem[31]:.3f}, g(49.3nm)={g_mean[50]:.3f}+/-{g_sem[50]:.3f}")

    # Justified smooth decaying background fits over r in [14.0, 50.0] nm (36 bins above the 11-nm edge peak)
    m_fit = (r_exp >= 14.0) & (r_exp <= 50.0)
    m_1526 = (r_exp >= 15.0) & (r_exp <= 26.0)
    rx, gy, sy = r_exp[m_fit], g_mean[m_fit], g_sem[m_fit]
    p_exp, _ = curve_fit(
        lambda r, a, b_a, xi: a + b_a * np.exp(-(r - 14.0) / xi),
        rx, gy, p0=[1.0, 0.3, 24.0], sigma=sy, absolute_sigma=True, bounds=([0.5, 0.0, 2.0], [1.5, 2.0, 200.0]),
    )
    bg_exp = p_exp[0] + p_exp[1] * np.exp(-(rx - 14.0) / p_exp[2])
    res_exp = gy - bg_exp
    chi2_exp = float(np.sum((res_exp / sy) ** 2))
    c_p2 = np.polyfit(rx, gy, 2, w=1.0 / sy)
    bg_p2 = np.polyval(c_p2, rx)
    res_p2 = gy - bg_p2
    c_p3 = np.polyfit(rx, gy, 3, w=1.0 / sy)
    bg_p3 = np.polyval(c_p3, rx)
    res_p3 = gy - bg_p3
    m_sub1526 = (rx >= 15.0) & (rx <= 26.0)
    m_sub1521 = (rx >= 15.5) & (rx <= 20.8)
    print(f"  Smooth background fits on r in [14.0, 50.0] nm (n={len(rx)} bins):")
    print(f"    Exp (a={p_exp[0]:.4f}, b={p_exp[1]:.4f}, xi={p_exp[2]:.2f} nm): chi2_diag={chi2_exp:.1f}/{len(rx)}, rms[14-50]={np.sqrt(np.mean(res_exp**2)):.4f}, rms[15-26]={np.sqrt(np.mean(res_exp[m_sub1526]**2)):.4f}, max|res|[15-26]={np.max(np.abs(res_exp[m_sub1526])):.4f}, range[15.5-20.7]=[{res_exp[m_sub1521].min():+.4f}, {res_exp[m_sub1521].max():+.4f}]")
    print(f"    Poly2: rms[14-50]={np.sqrt(np.mean(res_p2**2)):.4f}, max|res|[15-26]={np.max(np.abs(res_p2[m_sub1526])):.4f}")
    print(f"    Poly3: rms[14-50]={np.sqrt(np.mean(res_p3**2)):.4f}, max|res|[15-26]={np.max(np.abs(res_p3[m_sub1526])):.4f}")
    assert abs(p_exp[0] - 1.003) < 0.01 and abs(p_exp[2] - 23.75) < 0.5 and np.max(np.abs(res_exp[m_sub1526])) < 0.05

    # Calibrate 3 side-view detection-efficiency profiles to Kreysing's exact 2.14x HEALPix angular-bin balancing factor
    u_grid = (np.arange(384) + 0.5) / 384.0
    def healpix_balancing_factor(counts):
        mu, sd = counts.mean(), counts.std()
        return float(np.maximum(counts, mu + sd).mean() / mu)
    gamma_214 = float(brentq(lambda g: healpix_balancing_factor((1.0 - u_grid) ** g) - 2.14, 0.5, 6.0))
    sig_214 = float(brentq(lambda s: healpix_balancing_factor(np.exp(-0.5 * (u_grid / s) ** 2)) - 2.14, 0.05, 1.0))
    cut_214 = float(brentq(lambda c: healpix_balancing_factor((u_grid < c).astype(float)) - 2.14, 0.1, 0.9))
    print(f"  2.14x HEALPix angular-bin balancing calibration: power (1-|u|)^{gamma_214:.3f}, Gauss s={sig_214:.3f}, step |u|<{cut_214:.3f}")

    c_emd = d_pdb["emd2601_centers_nm"]
    c_8xjv = d_pdb["nuc_centers_8xjv_nm"]
    a_8xjv = d_pdb["nuc_axes_8xjv"]
    _, c_sch24, a_sch24 = build_scheffer_dna_and_centers(d_pdb["single_nuc_dna_P_nm"], n_nuc=24, reset_every=None)
    _, c_sch36, a_sch36 = build_scheffer_dna_and_centers(d_pdb["single_nuc_dna_P_nm"], n_nuc=36, reset_every=None)

    # Exact Haar-uniform beam directions z_hat ~ Unif(S^2) (avoids Mezzadri QR sign bias; 20,000 draws)
    rng_rot = np.random.default_rng(2026)
    g_rot = rng_rot.normal(size=(20000, 3))
    z_unif = g_rot / np.linalg.norm(g_rot, axis=1, keepdims=True)

    def template_on_exp(centers, axes, rho_um3, smear_nm=0.0, bias_mode="iso"):
        rho_nm3 = rho_um3 * 1e-9
        N = len(centers)
        dists = pdist(centers)
        if bias_mode == "iso" or axes is None:
            w = np.ones(len(dists))
            pbar = 1.0
        else:
            iu, ju = np.triu_indices(N, k=1)
            cz = np.abs(z_unif @ axes.T)
            if bias_mode == "pow":
                p = (1.0 - cz) ** gamma_214
            elif bias_mode == "gau":
                p = np.exp(-0.5 * (cz / sig_214) ** 2)
            elif bias_mode == "stp":
                p = (cz < cut_214).astype(float)
            w = (p[:, iu] * p[:, ju]).mean(axis=0)
            pbar = float(p.mean())
        h = np.histogram(dists, bins=r_edges_exp, weights=w)[0]
        if smear_nm > 0.0:
            h = gaussian_filter1d(h, sigma=smear_nm / dr, mode="nearest")
        return (2.0 * h / (N * (pbar ** 2))) / (rho_nm3 * sv_exp)

    # Check peak retention under 2.14x angular-bin balancing orientation bias
    print("  2.14x angular-bin-balancing orientation-bias peak retention on r in [15, 26] nm (sigma=0 nm):")
    for label, ctr, ax in [("PDB 8XJV (12-mer)", c_8xjv, a_8xjv), ("Scheffer (24-mer)", c_sch24, a_sch24), ("Scheffer (36-mer)", c_sch36, a_sch36)]:
        t_iso = template_on_exp(ctr, ax, rho_bal_mean, 0.0, "iso")
        t_pow = template_on_exp(ctr, ax, rho_bal_mean, 0.0, "pow")
        t_gau = template_on_exp(ctr, ax, rho_bal_mean, 0.0, "gau")
        t_stp = template_on_exp(ctr, ax, rho_bal_mean, 0.0, "stp")
        pk0 = float(t_iso[m_1526].max())
        rp, rg, rs = float(t_pow[m_1526].max() / pk0), float(t_gau[m_1526].max() / pk0), float(t_stp[m_1526].max() / pk0)
        print(f"    {label:18s}: iso={pk0:.2f} | pow={rp:.2f}x, gau={rg:.2f}x, stp={rs:.2f}x")
        if "8XJV" in label:
            assert 0.85 <= rp <= 0.95
        else:
            assert rp >= 1.10

    # Exact 14-tomogram replicate linear template regression (automatically accounts for all bin-to-bin covariance)
    B_exp = np.column_stack([np.ones_like(rx), np.exp(-(rx - 14.0) / p_exp[2])])
    u_r = (rx - 30.0) / 20.0
    B_p2 = np.column_stack([np.ones_like(rx), u_r, u_r ** 2])
    B_p3 = np.column_stack([np.ones_like(rx), u_r, u_r ** 2, u_r ** 3])
    W_mat = np.diag(1.0 / (sy ** 2))
    t95_13 = float(t_dist.ppf(0.95, df=len(g_tomos) - 1))

    def fit_14tomos(T_full, B):
        X = np.column_stack([B, T_full[m_fit]])
        w_f = (np.linalg.inv(X.T @ W_mat @ X) @ (X.T @ W_mat))[-1, :]
        f_t = g_tomos[:, m_fit] @ w_f
        fm = float(f_t.mean())
        se = float(f_t.std(ddof=1) / np.sqrt(len(f_t)))
        ub_pos = max(fm, 0.0) + t95_13 * se  # conservative physical-boundary f >= 0 95% UB
        return fm, se, ub_pos

    # Kreysing's own clash-rejected synthetic EMD-2601 curve (generated at rho_syn = 102,857 nuc/um^3)
    r_syn = d_kr["fig2d_r_syn_nm"]
    g_syn = np.nan_to_num(d_kr["fig2d_g_syn_emd2601"], nan=0.0)
    syn_on_exp = np.interp(r_exp, r_syn, g_syn)
    rho_syn_um3 = 6000.0 * 12.0 / 0.7  # 102,857.14 nuc / um^3

    print("\n  14-tomogram replicate template regression on Kreysing Fig 2d (r in [14, 50] nm, conservative f>=0 95% UB):")
    ub_summary = {}
    for rho_true in (rho_bal_mean, 220000.0, 300000.0):
        print(f"    rho_true = {rho_true:,.0f} nuc/um^3 ({rho_true/602.2:.0f} uM):")
        # 1. Kreysing own synthetic_fiber_like_emd2601 scaled by rho_syn / rho_true
        T_ksyn = (syn_on_exp - 1.0) * (rho_syn_um3 / rho_true)
        fm_s, se_s, ub_s_e = fit_14tomos(T_ksyn, B_exp)
        _, _, ub_s_p2 = fit_14tomos(T_ksyn, B_p2)
        _, _, ub_s_p3 = fit_14tomos(T_ksyn, B_p3)
        print(f"      Kreysing syn EMD-2601 (clash-rej): Exp f={100*fm_s:+5.2f}+/-{100*se_s:4.2f}% -> UB95={100*ub_s_e:4.2f}% (Poly2={100*ub_s_p2:4.2f}%, Poly3={100*ub_s_p3:4.2f}%)")
        ub_summary[("ksyn", int(round(rho_true)))] = ub_s_e
        for smear in (0.0, 1.5):
            for tlabel, ctr, ax, bmode in [
                ("EMD-2601 12-mer (iso)", c_emd, None, "iso"),
                ("PDB 8XJV 12-mer (2.14x)", c_8xjv, a_8xjv, "pow"),
                ("Scheffer 24-mer (2.14x)", c_sch24, a_sch24, "pow"),
                ("Scheffer 36-mer (2.14x)", c_sch36, a_sch36, "pow"),
            ]:
                T = template_on_exp(ctr, ax, rho_true, smear_nm=smear, bias_mode=bmode)
                fm_e, se_e, ub_e = fit_14tomos(T, B_exp)
                _, _, ub_p2 = fit_14tomos(T, B_p2)
                _, _, ub_p3 = fit_14tomos(T, B_p3)
                print(
                    f"      {tlabel:24s} (sig={smear:.1f}nm): Exp f={100*fm_e:+5.2f}+/-{100*se_e:4.2f}% -> UB95={100*ub_e:4.2f}%"
                    f" (Poly2={100*ub_p2:4.2f}%, Poly3={100*ub_p3:4.2f}%)"
                )
                ub_summary[(tlabel, int(round(rho_true)), smear)] = ub_e

    # Verify exact data-derived bounds at rho_bal_mean (168.5k) and 220k-300k
    assert ub_summary[("ksyn", 168510)] < 0.012
    assert ub_summary[("EMD-2601 12-mer (iso)", 168510, 0.0)] < 0.012
    assert ub_summary[("PDB 8XJV 12-mer (2.14x)", 168510, 1.5)] < 0.025
    assert ub_summary[("Scheffer 24-mer (2.14x)", 168510, 1.5)] < 0.031
    assert ub_summary[("Scheffer 24-mer (2.14x)", 220000, 1.5)] < 0.040
    assert ub_summary[("Scheffer 24-mer (2.14x)", 300000, 1.5)] < 0.055

    # =========================================================================
    # PART 3B: CONDITIONAL SAXS SENSITIVITY & CONTRAST-WEIGHTED DEBYE DIAGNOSTIC
    # =========================================================================
    print("\n--- PART 3B: Conditional Powder-Averaged SAXS Sensitivity & Debye 11-nm/6-nm Diagnostic ---")
    rng_saxs = np.random.default_rng(2026)
    L_box, D_m, eta, poly = 500.0, 32.0, 0.58, 0.12
    N_d = int(round(eta * L_box ** 2 / (np.pi * (D_m / 2.0) ** 2)))
    nx = int(np.ceil(np.sqrt(N_d)))
    a_lat = L_box / nx
    pts2d = np.array([[(ix + 0.5 * (iy % 2)) * a_lat % L_box, iy * a_lat % L_box] for ix in range(nx) for iy in range(nx)][:N_d])
    rad2d = (D_m / 2.0) * np.clip(rng_saxs.normal(1.0, poly, N_d), 0.70, 1.30)
    for _ in range(100):
        for i in range(N_d):
            cand = (pts2d[i] + rng_saxs.uniform(-4.0, 4.0, 2)) % L_box
            dxy = pts2d - cand
            dxy -= L_box * np.round(dxy / L_box)
            d2 = np.sum(dxy ** 2, axis=1)
            d2[i] = 1e9
            if np.all(d2 >= (0.92 * (rad2d + rad2d[i])) ** 2):
                pts2d[i] = cand

    q_p_tab = np.linspace(0.005, 0.50, 200)
    S2D_t = np.zeros_like(q_p_tab)
    angs = np.linspace(0.0, np.pi, 24, endpoint=False)
    for iq, q in enumerate(q_p_tab):
        if q < 2.0 * np.pi / L_box:
            S2D_t[iq] = 0.05
            continue
        vs = []
        for ang in angs:
            kx = np.round(q * np.cos(ang) * L_box / (2.0 * np.pi)) * (2.0 * np.pi / L_box)
            ky = np.round(q * np.sin(ang) * L_box / (2.0 * np.pi)) * (2.0 * np.pi / L_box)
            if kx == 0.0 and ky == 0.0:
                continue
            ph = kx * pts2d[:, 0] + ky * pts2d[:, 1]
            vs.append((np.cos(ph).sum() ** 2 + np.sin(ph).sum() ** 2) / N_d)
        S2D_t[iq] = float(np.mean(vs))

    Rs = 16.0 * np.linspace(0.76, 1.24, 9)
    ws = np.exp(-0.5 * ((Rs / 16.0 - 1.0) / poly) ** 2)
    ws /= ws.sum()
    Pcyl_t = sum(w * np.where(q_p_tab * R < 1e-8, 1.0, 2.0 * j1(q_p_tab * R) / (q_p_tab * R)) ** 2 for R, w in zip(Rs, ws))
    print(f"  2D disordered 30-nm fiber liquid (N={N_d}, eta={eta}, +/-12%): S2D_max={S2D_t.max():.2f} @ d={2*np.pi/q_p_tab[np.argmax(S2D_t)]:.1f} nm")

    S_g = np.linspace(0.015, 0.060, 91)
    m30 = (S_g >= 0.022) & (S_g <= 0.044)
    mu_g = np.linspace(0.001, 0.999, 200)
    dmu = mu_g[1] - mu_g[0]
    pk_vals = {}
    for Lc in (20.0, 30.0, 40.0, 60.0, 120.0, 300.0):
        I_b = np.array([Lc * np.sum((np.sinc(S * Lc * mu_g) ** 2) * np.interp(2.0 * np.pi * S * np.sqrt(1.0 - mu_g ** 2), q_p_tab, Pcyl_t * S2D_t)) * dmu for S in S_g])
        pk_vals[Lc] = float((I_b * (S_g ** 2))[m30].max())
    A_ref = pk_vals[40.0]

    # NOTE: Nishino (2012) and Joti (2012) plot log(I*S^2) (A.U.) with unlabeled vertical ticks and no raw tables.
    # Therefore f_bundled_max is reported strictly as a CONDITIONAL sensitivity table parameterized by the
    # peak-to-background excess scattering contrast ratio R_c = (10^{Delta_HeLa}-1)/(10^{Delta_CE}-1).
    print("  Conditional SAXS bundled-fiber sensitivity (parameterized by contrast ratio R_c = eps_HeLa / eps_CE):")
    print("    (For reference: R_c = 0.047 <-> 0.03/0.40 dex; 0.099 <-> 0.05/0.35 dex; 0.123 <-> 0.05/0.30 dex; 0.203 <-> 0.08/0.30 dex)")
    print("    L_coh (nm) | A(L)/A(40nm) |  R_c=0.05 |  R_c=0.10 |  R_c=0.15 |  R_c=0.20")
    for Lc in (20.0, 30.0, 40.0, 60.0, 120.0, 300.0):
        A_rel = pk_vals[Lc] / A_ref
        vals = [100.0 * rc / A_rel for rc in (0.05, 0.10, 0.15, 0.20)]
        print(f"    {Lc:10.1f} | {A_rel:12.3f} | {vals[0]:8.2f}% | {vals[1]:8.2f}% | {vals[2]:8.2f}% | {vals[3]:8.2f}%")
        if Lc == 20.0:
            assert abs(A_rel - 0.783) < 0.01
        if Lc == 300.0:
            assert abs(A_rel - 1.291) < 0.01

    # Contrast-weighted Debye intra-fiber SAXS (coarse-grained 11-nm vs 6-nm diagnostic)
    def debye_weighted(coords, wts, S_vals, sig=0.55):
        r_d = pdist(coords)
        wo = np.outer(wts, wts)[np.triu_indices(len(wts), k=1)]
        wd = float(np.sum(wts ** 2))
        rmax = float(r_d.max()) + 0.1
        nb = int(np.ceil(rmax / 0.05))
        hr, ed_r = np.histogram(r_d, bins=nb, range=(0.0, rmax), weights=wo)
        rc = 0.5 * (ed_r[:-1] + ed_r[1:])
        nz = hr > 0
        rc, hr = rc[nz], hr[nz]
        fb = np.exp(-2.0 * (np.pi * S_vals * sig) ** 2)
        return np.array([(wd + 2.0 * np.sum(hr * np.sin(2.0 * np.pi * S * rc) / (2.0 * np.pi * S * rc))) * (f ** 2) for S, f in zip(S_vals, fb)])

    th6 = np.linspace(0.0, 2.0 * np.pi, 6, endpoint=False)
    local_core = np.vstack([
        [[0.0, 0.0, 0.0], [0.0, 0.0, -1.5], [0.0, 0.0, 1.5]],
        np.column_stack([2.6 * np.cos(th6), 2.6 * np.sin(th6), np.full(6, -1.2)]),
        np.column_stack([2.6 * np.cos(th6), 2.6 * np.sin(th6), np.full(6, 1.2)]),
    ])
    th12 = np.linspace(0.0, 2.0 * np.pi, 12, endpoint=False)
    nuc_pts = np.vstack([
        np.column_stack([4.8 * np.cos(th12), 4.8 * np.sin(th12), np.full(12, -1.4)]),
        np.column_stack([4.8 * np.cos(th12), 4.8 * np.sin(th12), np.full(12, 1.4)]),
        local_core,
    ])
    nuc_wts = np.concatenate([np.full(24, 147.0 * 2.0 * 55.0 / 24.0), np.full(len(local_core), 8100.0 / len(local_core))])

    S_hi = np.linspace(0.025, 0.220, 196)
    m11 = (S_hi >= 0.080) & (S_hi <= 0.115)  # 8.7-12.5 nm helical gyre band
    m6 = (S_hi >= 0.140) & (S_hi <= 0.185)   # 5.4-7.1 nm nucleosome stacking band
    i10 = int(np.argmin(np.abs(S_hi - 0.100)))
    i6 = int(np.argmin(np.abs(S_hi - 1.0 / 6.0)))

    sp, sw = [], []
    for k in range(36):
        st, m_idx = k % 2, k // 2
        zc = m_idx * 3.4 + st * 1.7
        phic = np.deg2rad(m_idx * (-54.0) + st * 203.0)
        cc = np.array([10.5 * np.cos(phic), 10.5 * np.sin(phic), zc])
        er = np.array([np.cos(phic), np.sin(phic), 0.0])
        et = np.array([-np.sin(phic), np.cos(phic), 0.0])
        ez = np.array([0.0, 0.0, 1.0])
        sp.append(nuc_pts @ np.column_stack([er, ez, et]).T + cc)
        sw.append(nuc_wts)
    IS2_sch = debye_weighted(np.vstack(sp), np.concatenate(sw), S_hi) * (S_hi ** 2)
    r_sch_band = float(IS2_sch[m11].max() / IS2_sch[m6].max())
    r_sch_10_6 = float(IS2_sch[i10] / IS2_sch[i6])
    d11_sch = float(1.0 / S_hi[m11][np.argmax(IS2_sch[m11])])
    d6_sch = float(1.0 / S_hi[m6][np.argmax(IS2_sch[m6])])

    IS2_di = debye_weighted(np.vstack([nuc_pts, nuc_pts + np.array([0.0, 0.0, 6.8])]), np.concatenate([nuc_wts, nuc_wts]), S_hi) * (S_hi ** 2)
    r_di_band = float(IS2_di[m11].max() / IS2_di[m6].max())
    r_di_10_6 = float(IS2_di[i10] / IS2_di[i6])
    peaks_di = [float(1.0 / S_hi[i]) for i in range(1, len(IS2_di) - 1) if IS2_di[i] > IS2_di[i - 1] and IS2_di[i] > IS2_di[i + 1]]

    p_sub = xyz_8xjv[::3]
    c_cores = []
    for cc, ax in zip(c_8xjv, a_8xjv):
        axn = ax / np.linalg.norm(ax)
        e1 = np.cross(axn, [1.0, 0.0, 0.0] if abs(axn[0]) < 0.8 else [0.0, 1.0, 0.0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(axn, e1)
        c_cores.append(local_core @ np.column_stack([e1, e2, axn]).T + cc)
    IS2_8 = debye_weighted(
        np.vstack([p_sub, np.vstack(c_cores)]),
        np.concatenate([np.full(len(p_sub), 3.0 * 55.0), np.full(12 * len(local_core), 8100.0 / len(local_core))]),
        S_hi,
    ) * (S_hi ** 2)
    peaks_8 = [float(1.0 / S_hi[i]) for i in range(1, len(IS2_8) - 1) if IS2_8[i] > IS2_8[i - 1] and IS2_8[i] > IS2_8[i + 1]]

    print("\n  Contrast-weighted intra-fiber Debye SAXS (11-nm vs 6-nm diagnostic):")
    print(f"    Scheffer 36-mer (native 30-nm fiber): local peaks d={d11_sch:.2f} nm & {d6_sch:.2f} nm | band(9-12/5.4-7.1)={r_sch_band:.2f} | IS2(10nm)/IS2(6nm)={r_sch_10_6:.2f}")
    print(f"    Chen (2025) Type-II Di-NCP (6.8 nm) : local peaks d={[round(x, 2) for x in peaks_di]} nm | band(9-12/5.4-7.1)={r_di_band:.2f} | IS2(10nm)/IS2(6nm)={r_di_10_6:.2f}")
    print(f"    Atomic PDB 8XJV 12-mer (177-bp NRL) : local peaks d={[round(x, 2) for x in peaks_8]} nm | cross-strand/stack ratio={IS2_8.max()/IS2_8[m6].max():.2f}")
    assert r_sch_band > 2.0 and r_sch_10_6 > 5.0 and r_di_10_6 < 1.0

    elapsed = time.time() - t0
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED in {elapsed:.2f} s.")
    print("=" * 80)


if __name__ == "__main__":
    main()
