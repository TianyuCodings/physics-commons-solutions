#!/usr/bin/env python3
"""
Verification suite for PC-004827 (PC-4827):
Flux transfer, energy conversion, and turbulence in fragmented 3D reconnection.

Uses ONLY Python 3 stdlib, numpy, and scipy (no numba, no network).
Runs single-threaded in ~20 seconds (well under 5 minutes).
"""

import time
import math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize, minimize_scalar, root


# =============================================================================
# UTILITY: Exact Full 2D Contour-Tree / Reeb-Graph Persistence (Wyper & Hesse Eq. 21)
# =============================================================================

def _merge_tree_bars_2d(Z, conn=8, mode="super", pad_val=0.0):
    """
    Computes finite 0D persistence bars on a 2D array Z compactified to S^2
    via a 1-pixel exterior boundary ring held at pad_val (= 0 in the ideal field).
      - mode="super": descending sweep (local maxima -> join saddles).
      - mode="sub":   ascending sweep  (local minima -> split saddles).
    For exact discrete Jordan-curve duality on a 2D Cartesian grid, pair
    (super_conn=8, sub_conn=4), (4, 8), or self-dual Freudenthal (6, 6).
    """
    Zp = np.pad(Z, 1, mode="constant", constant_values=pad_val)
    ny, nx = Zp.shape
    vals = Zp.ravel()
    n = vals.size
    order = np.argsort(vals)[::-1] if mode == "super" else np.argsort(vals)

    parent = list(range(n))
    comp_ext = vals.tolist()
    visited = [False] * n

    if conn == 4:
        d_offsets = (-nx, nx, -1, 1)
    elif conn == 8:
        d_offsets = (-nx, nx, -1, 1, -nx - 1, -nx + 1, nx - 1, nx + 1)
    elif conn == 6:
        d_offsets = (-nx, nx, -1, 1, -nx - 1, nx + 1)
    else:
        raise ValueError(f"Unsupported connectivity: {conn}")

    is_super = (mode == "super")
    bars = []
    # Precompute border check via row/col only when on outer rim of Zp
    last_row_start = (ny - 1) * nx
    for idx_np in order:
        idx = int(idx_np)
        v = comp_ext[idx]
        visited[idx] = True
        r, c = divmod(idx, nx)
        neigh_roots = []
        if 0 < r < ny - 1 and 0 < c < nx - 1:
            for d in d_offsets:
                nidx = idx + d
                if visited[nidx]:
                    a = nidx
                    while parent[a] != a:
                        parent[a] = parent[parent[a]]
                        a = parent[a]
                    if a not in neigh_roots:
                        neigh_roots.append(a)
        else:
            for d in d_offsets:
                # Decode 2D offset safely on the 1-pixel padded rim
                if d == -nx:
                    nr, nc = r - 1, c
                elif d == nx:
                    nr, nc = r + 1, c
                elif d == -1:
                    nr, nc = r, c - 1
                elif d == 1:
                    nr, nc = r, c + 1
                elif d == -nx - 1:
                    nr, nc = r - 1, c - 1
                elif d == -nx + 1:
                    nr, nc = r - 1, c + 1
                elif d == nx - 1:
                    nr, nc = r + 1, c - 1
                else:
                    nr, nc = r + 1, c + 1
                if 0 <= nr < ny and 0 <= nc < nx:
                    nidx = nr * nx + nc
                    if visited[nidx]:
                        a = nidx
                        while parent[a] != a:
                            parent[a] = parent[parent[a]]
                            a = parent[a]
                        if a not in neigh_roots:
                            neigh_roots.append(a)

        if not neigh_roots:
            continue
        if len(neigh_roots) == 1:
            parent[idx] = neigh_roots[0]
            continue

        if is_super:
            neigh_roots.sort(key=lambda rt: comp_ext[rt], reverse=True)
            elder = neigh_roots[0]
            parent[idx] = elder
            for other in neigh_roots[1:]:
                if comp_ext[other] > v:
                    bars.append((comp_ext[other], v))
                parent[other] = elder
        else:
            neigh_roots.sort(key=lambda rt: comp_ext[rt])
            elder = neigh_roots[0]
            parent[idx] = elder
            for other in neigh_roots[1:]:
                if v > comp_ext[other]:
                    bars.append((comp_ext[other], v))
                parent[other] = elder
    return bars


def full_contour_tree_rates_2d(Z, threshold_rel=1e-4, pair=(8, 4)):
    """
    Computes exact Wyper & Hesse (2015, Eqs. 19 & 21) net and total reconnection
    rates for any smooth 2D quasi-potential map Z(alpha, beta) vanishing on the
    ideal boundary (including interior minima and mixed-sign maps) via the total
    edge length L(T(Xi)) of the full contour tree (Reeb graph on S^2):
        Phi_net = max |Z|
        Phi_tot = L(T(Xi)) = (max(Z_p) - min(Z_p))
                             + sum_{fin sup bars} (b - d)
                             + sum_{fin sub bars} (d - b)
    where Z_p = Z padded with 0 on the boundary.
    Returns (phi_net, phi_tot, phi_sup, phi_sub, n_max, n_min_fin, sig_sup, sig_sub).
    """
    gmax = float(max(Z.max(), 0.0))
    gmin = float(min(Z.min(), 0.0))
    span = gmax - gmin
    if span <= 1e-15:
        return 0.0, 0.0, 0.0, 0.0, 0, 0, [], []
    sup_bars = _merge_tree_bars_2d(Z, conn=pair[0], mode="super", pad_val=0.0)
    sub_bars = _merge_tree_bars_2d(Z, conn=pair[1], mode="sub", pad_val=0.0)
    tol = threshold_rel * span
    sig_sup = [(b, d) for b, d in sup_bars if (b - d) > tol]
    sig_sub = [(b, d) for b, d in sub_bars if (d - b) > tol]
    phi_net = float(np.max(np.abs(Z)))
    phi_sup = span + sum(b - d for b, d in sig_sup)
    phi_sub = sum(d - b for b, d in sig_sub)
    phi_tot = phi_sup + phi_sub
    return phi_net, phi_tot, phi_sup, phi_sub, len(sig_sup) + 1, len(sig_sub), sig_sup, sig_sub


# =============================================================================
# PART 1: MULTI-SITE 3D GMR TOPOLOGY, FULL CONTOUR TREE, SHEAR & ENERGETICS
# =============================================================================

def verify_part1():
    print("=" * 78)
    print("PART 1: MULTI-SITE 3D GMR TOPOLOGY, CONTOUR TREE, SHEAR & ENERGETICS")
    print("=" * 78)

    # 1A. Benchmarks against Wyper & Hesse (2015) Eq. (21):
    #     (i) 3-site kinematic model (WH15 Sec. VI, Table I; note WH15 Eqs. 33-34/44
    #         wrote j_i/l_{z,i} by typo where integral dz gives sqrt(pi)*j_i*l_{z,i}).
    f_wh = lambda y: np.sqrt(np.pi) * 0.1 * (
        0.2 * np.exp(-(y / 0.2) ** 2)
        + 0.1 * np.exp(-((y - 0.35) / 0.1) ** 2)
        + 0.1 * np.exp(-((y + 0.35) / 0.1) ** 2)
    )
    ym = minimize_scalar(lambda y: -f_wh(y), bounds=(0.25, 0.45), method="bounded").x
    ys = minimize_scalar(f_wh, bounds=(0.10, 0.30), method="bounded").x
    wh_net_ex = f_wh(0.0)
    wh_tot_ex = f_wh(0.0) + 2.0 * (f_wh(ym) - f_wh(ys))

    xs = np.linspace(-1.0, 1.0, 201)
    X, Y = np.meshgrid(xs, xs)
    Xi_wh = np.sqrt(np.pi) * 0.1 * (
        0.2 * np.exp(-(X**2 + Y**2) / 0.2**2)
        + 0.1 * np.exp(-(X**2 + (Y - 0.35)**2) / 0.1**2)
        + 0.1 * np.exp(-(X**2 + (Y + 0.35)**2) / 0.1**2)
    )
    wh_net_g, wh_tot_g, wh_sup_g, wh_sub_g, wh_nmax, wh_nmin, _, _ = full_contour_tree_rates_2d(Xi_wh)
    print("[1A] Wyper & Hesse (2015) Eq. (21) benchmarks (3-site + mixed-sign/minima):")
    print(f"     WH15 3-site exact:   Phi_net = {wh_net_ex:.6f}, Phi_tot = {wh_tot_ex:.6f} (WH15: 0.03545, 0.04711)")
    print(f"     Full contour tree:   Phi_net = {wh_net_g:.6f}, Phi_tot = {wh_tot_g:.6f}, max={wh_nmax}, int_min={wh_nmin}")
    assert abs(wh_net_g - 0.03545) < 5e-5
    assert abs(wh_tot_g - wh_tot_ex) < 1e-4
    assert wh_nmax == 3 and wh_nmin == 0

    #     (ii) General mixed-sign & nested-minimum tests (WH15 Fig. 5/7 analog + dipole + 2pos/2neg):
    xm = np.linspace(-3.0, 3.0, 121)
    Xm, Ym = np.meshgrid(xm, xm)
    # Dipole (+2.0, -1.5)
    Z_dip = 2.0 * np.exp(-((Xm - 1.0)**2 + Ym**2) / 0.25**2) - 1.5 * np.exp(-((Xm + 1.0)**2 + Ym**2) / 0.25**2)
    dn, dt, _, _, _, _, _, _ = full_contour_tree_rates_2d(Z_dip)
    assert abs(dn - 2.0) < 1e-3 and abs(dt - 3.5) < 1e-3
    # WH15 Fig. 5/7 analog: 2 positive peaks + 1 negative trough nested inside a positive envelope
    Z_fig7 = (0.5 * np.exp(-(Xm**2 + Ym**2) / 1.1**2)
              + 1.0 * np.exp(-((Xm + 0.6)**2 + Ym**2) / 0.25**2)
              + 0.8 * np.exp(-((Xm - 0.6)**2 + (Ym - 0.45)**2) / 0.25**2)
              - 1.2 * np.exp(-((Xm - 0.4)**2 + (Ym + 0.55)**2) / 0.22**2))
    fn84, ft84, _, _, _, _, fsup, fsub = full_contour_tree_rates_2d(Z_fig7, pair=(8, 4))
    fn66, ft66, _, _, _, _, _, _ = full_contour_tree_rates_2d(Z_fig7, pair=(6, 6))
    # Direct WH15 Eq. (21) check: |max| + |sec_max - join_sad| + |min - split_sad|
    wh_fig7_direct = Z_fig7.max() + abs(fsup[0][0] - fsup[0][1]) + abs(Z_fig7.min() - fsub[0][1])
    assert abs(ft84 - wh_fig7_direct) < 1e-12
    assert abs(ft84 - ft66) / ft84 < 1e-3
    # Disjoint 2 positive (+3, +2) + 2 negative (-2, -1)
    Z_2p2n = (3.0 * np.exp(-((Xm - 1.2)**2 + (Ym - 1.0)**2) / 0.22**2)
              + 2.0 * np.exp(-((Xm - 1.2)**2 + (Ym + 1.0)**2) / 0.22**2)
              - 2.0 * np.exp(-((Xm + 1.2)**2 + (Ym - 1.0)**2) / 0.22**2)
              - 1.0 * np.exp(-((Xm + 1.2)**2 + (Ym + 1.0)**2) / 0.22**2))
    qnet, qtot, _, _, _, _, _, _ = full_contour_tree_rates_2d(Z_2p2n)
    assert abs(qnet - 3.0) < 1e-3 and abs(qtot - 8.0) < 1e-3
    print(f"     Dipole (+2,-1.5):    Phi_net = {dn:.4f} (th 2.0), Phi_tot = {dt:.4f} (th 3.5)")
    print(f"     WH15 Fig.5/7 analog: Phi_net = {fn84:.4f}, Phi_tot(8,4) = {ft84:.4f}, (6,6) = {ft66:.4f}, Eq.(21) = {wh_fig7_direct:.4f}")
    print(f"     2pos+2neg disjoint:  Phi_net = {qnet:.4f} (th 3.0), Phi_tot = {qtot:.4f} (th 8.0)")

    # 1B. Exact 2-site Gaussian overlap pitchfork bifurcation at d_c = sqrt(2)*l_perp
    print(f"\n[1B] Exact 2-site Gaussian overlap pitchfork bifurcation (d_c = sqrt(2)*l = {np.sqrt(2):.4f}*l):")
    xg = np.linspace(-2.5, 2.5, 161)
    Xg, Yg = np.meshgrid(xg, xg)
    ell = 0.5
    for d_over_l in [0.0, 0.5, 1.0, np.sqrt(2.0), 1.8, 2.5, 4.0]:
        s = d_over_l / 2.0
        if s <= 1.0 / np.sqrt(2.0) + 1e-12:
            pn_an = 2.0 * np.exp(-s * s)
            pt_an = pn_an
            pks_th = 1
        else:
            u = brentq(lambda u: u - s * np.tanh(2.0 * s * u), 1e-8, s)
            xi_pk = np.exp(-(u - s)**2) + np.exp(-(u + s)**2)
            xi_sd = 2.0 * np.exp(-s * s)
            pn_an = xi_pk
            pt_an = 2.0 * xi_pk - xi_sd
            pks_th = 2
        Z2 = (np.exp(-((Xg - ell * s) / ell)**2 - (Yg / ell)**2)
              + np.exp(-((Xg + ell * s) / ell)**2 - (Yg / ell)**2))
        pn_g, pt_g, _, psub_g, pks_g, nmin_g, _, _ = full_contour_tree_rates_2d(Z2)
        assert pks_g == pks_th and nmin_g == 0 and psub_g == 0.0
        assert abs(pn_g - pn_an) < 5e-3 and abs(pt_g - pt_an) < 8e-3
        print(f"     d/l={d_over_l:5.3f}: analytic(net={pn_an:.4f}, tot={pt_an:.4f}, M={pt_an/pn_an:.3f}) | "
              f"contour-tree(net={pn_g:.4f}, tot={pt_g:.4f}, max={pks_g}, int_min={nmin_g})")

    # 1C. Random 2D positive Gaussian clouds (including interior minima!):
    #     (i) 200 compact low-AR trials (AR <= 2.25, same seed 42 as prior submission)
    rng = np.random.default_rng(42)
    x_c = np.linspace(-2.5, 2.5, 81)
    Xc, Yc = np.meshgrid(x_c, x_c)
    max_tot_full = 0.0
    max_tot_sup = 0.0
    min_net_over_max = 1e9
    n_with_minima = 0
    max_min_frac = 0.0
    n_super_compact = 0
    for _ in range(200):
        N = int(rng.integers(2, 9))
        Z = np.zeros_like(Xc)
        phis = []
        for _ in range(N):
            amp = rng.uniform(0.2, 2.0)
            x0, y0 = rng.uniform(-1.1, 1.1, 2)
            sx, sy = rng.uniform(0.20, 0.45, 2)
            th = rng.uniform(0.0, np.pi)
            ct, st = np.cos(th), np.sin(th)
            xr = ct * (Xc - x0) + st * (Yc - y0)
            yr = -st * (Xc - x0) + ct * (Yc - y0)
            Z += amp * np.exp(-(xr / sx)**2 - (yr / sy)**2)
            phis.append(amp)
        pn, pt, psup, psub, _, nmin, _, _ = full_contour_tree_rates_2d(Z, pair=(8, 4))
        sphi = sum(phis)
        max_tot_full = max(max_tot_full, pt / sphi)
        max_tot_sup = max(max_tot_sup, psup / sphi)
        min_net_over_max = min(min_net_over_max, pn / max(phis))
        if nmin > 0:
            n_with_minima += 1
            max_min_frac = max(max_min_frac, psub / pt)
        if pt > sphi:
            n_super_compact += 1
    print(f"\n[1C] Random 2D positive Gaussian clouds (full contour tree including interior minima):")
    print(f"     200 compact clouds (AR <= 2.25, seed 42): max(Phi_tot/sum phi_k) = {max_tot_full:.5f} "
          f"(maxima-only: {max_tot_sup:.5f}), min(Phi_net/max phi_k) = {min_net_over_max:.5f}")
    print(f"       trials with interior minima: {n_with_minima}/200 (max minima share: {max_min_frac*100:.2f}%), "
          f"super-additive trials: {n_super_compact}/200")
    assert max_tot_full <= 1.001 and n_super_compact == 0

    #     (ii) 50 random elongated crossing-ribbon clouds (AR ~ 9, N in [6, 8])
    rng2 = np.random.default_rng(123)
    n_super_elong = 0
    max_elong_ratio = 0.0
    max_elong_min_share = 0.0
    for _ in range(50):
        N = int(rng2.integers(6, 9))
        Z = np.zeros_like(Xc)
        phis = []
        for _ in range(N):
            amp = rng2.uniform(0.5, 1.5)
            x0, y0 = rng2.uniform(-0.7, 0.7, 2)
            sx = rng2.uniform(0.09, 0.13)
            sy = rng2.uniform(0.9, 1.2)
            th = rng2.uniform(0.0, np.pi)
            ct, st = np.cos(th), np.sin(th)
            xr = ct * (Xc - x0) + st * (Yc - y0)
            yr = -st * (Xc - x0) + ct * (Yc - y0)
            Z += amp * np.exp(-(xr / sx)**2 - (yr / sy)**2)
            phis.append(amp)
        _, pt, _, psub, _, _, _, _ = full_contour_tree_rates_2d(Z, pair=(8, 4))
        ratio = pt / sum(phis)
        if ratio > 1.0:
            n_super_elong += 1
        max_elong_ratio = max(max_elong_ratio, ratio)
        max_elong_min_share = max(max_elong_min_share, psub / pt)
    print(f"     50 elongated ribbon clouds (AR ~ 9, N=6..8, seed 123): {n_super_elong}/50 super-additive, "
          f"max(Phi_tot/sum phi_k) = {max_elong_ratio:.4f}, max minima share = {max_elong_min_share*100:.1f}%")
    assert n_super_elong >= 10 and max_elong_ratio > 1.2

    # 1D. Corrected Theorem 1.1 (Crossing-Lattice Super-Additivity with Interior Minima):
    #     M x M crossing ribbons (N = 2M sites of strength 1):
    #       M^2 maxima (height 2), (M-1)^2 interior minima (height 0),
    #       2M(M-1) saddles (height 1): (M^2 - 1) join + (M-1)^2 split.
    #       Phi_net = 2, Phi_sup = M^2 + 1, Phi_sub = (M-1)^2,
    #       Phi_tot = 2M^2 - 2M + 2 = N^2/2 - N + 2 > N for all M >= 2!
    print(f"\n[1D] Theorem 1.1 (M x M Crossing-Ribbon Lattice, N=2M -> Phi_tot = (2M^2 - 2M + 2) phi_0):")
    x_l = np.linspace(-1.5, 1.5, 201)
    Xl, Yl = np.meshgrid(x_l, x_l)
    env_x = np.exp(-(Xl / 1.05)**10)
    env_y = np.exp(-(Yl / 1.05)**10)
    for M in [2, 3, 4]:
        centers = np.linspace(-0.68, 0.68, M)
        Z = np.zeros_like(Xl)
        for c in centers:
            Z += np.exp(-((Xl - c) / 0.075)**2) * env_y
            Z += np.exp(-((Yl - c) / 0.075)**2) * env_x
        pn, pt, psup, psub, nmax, nmin, _, _ = full_contour_tree_rates_2d(Z, threshold_rel=1e-3, pair=(8, 4))
        _, pt66, _, _, nmax66, nmin66, _, _ = full_contour_tree_rates_2d(Z, threshold_rel=1e-3, pair=(6, 6))
        th_sup = M * M + 1
        th_sub = (M - 1) ** 2
        th_tot = 2 * M * M - 2 * M + 2
        th_mult = M * M - M + 1
        print(f"     M={M} (N={2*M}): net={pn:.3f} (th 2), sup={psup:.3f} (th {th_sup}), "
              f"sub={psub:.3f} (th {th_sub}), tot={pt:.3f} [6,6: {pt66:.3f}] (th {th_tot}), "
              f"M_rec={pt/pn:.3f} (th {th_mult}), max={nmax} ({M*M}), int_min={nmin} ({(M-1)**2})")
        assert nmax == M * M and nmax66 == M * M
        assert nmin == (M - 1) ** 2 and nmin66 == (M - 1) ** 2
        assert abs(pt - th_tot) / th_tot < 0.03
        assert abs(pt - pt66) / pt < 1e-3
        assert pt > 2 * M  # Super-additive for all M >= 2!

    # 1E. Exact 3D Field-Line Integration in Sheared Harris Sheet B = tanh(y/Delta) x_hat + b_g z_hat:
    #     Cross-verify (i) EXACT continuous Morse-Smale evaluation of Wyper & Hesse Eq. (21)
    #     (Newton-Raphson on analytic grad/Hessian + gradient-ascent join/split classification
    #     + exact Euler characteristic chi(S^2)=2) AND (ii) discrete full contour-tree persistence
    #     on 241^2 and 481x241 grids!
    print(f"\n[1E] 3D Sheared Harris Sheet (N=8 sites): Exact Morse-Smale Eq. (21) vs Full Contour Tree:")
    sites_xz = np.array([(-0.54, -0.35), (-0.18, -0.35), (0.18, -0.35), (0.54, -0.35),
                         (-0.54,  0.35), (-0.18,  0.35), (0.18,  0.35), (0.54,  0.35)])
    xs_s, zs_s = sites_xz[:, 0], sites_xz[:, 1]
    lx, ly, lz, Delta_cs = 0.06, 0.07, 0.10, 0.10
    z_gl, w_gl = np.polynomial.legendre.leggauss(48)
    phi0 = np.sqrt(np.pi) * lz
    dz_w = w_gl[None, :] * np.exp(-((z_gl[None, :] - zs_s[:, None]) / lz)**2)

    def Xi_vgh(x0, y0, bg):
        t = math.tanh(y0 / Delta_cs)
        sech2 = 1.0 - t * t
        slope = t / bg
        ds_dy = sech2 / (bg * Delta_cs)
        d2s_dy2 = -2.0 * t * sech2 / (bg * Delta_cs**2)
        wy = math.exp(-(y0 / ly)**2)
        dwy = (-2.0 * y0 / ly**2) * wy
        d2wy = ((-2.0 / ly**2) + (2.0 * y0 / ly**2)**2) * wy
        u = x0 + z_gl[None, :] * slope - xs_s[:, None]
        du = z_gl[None, :] * ds_dy
        d2u = z_gl[None, :] * d2s_dy2
        g = np.exp(-(u / lx)**2)
        a = -2.0 * u / lx**2
        b = -2.0 / lx**2 + a * a
        W = dz_w * g
        F = float(np.sum(W))
        Fx = float(np.sum(W * a))
        Fy = float(np.sum(W * a * du))
        Fxx = float(np.sum(W * b))
        Fxy = float(np.sum(W * b * du))
        Fyy = float(np.sum(W * (b * du * du + a * d2u)))
        val = wy * F / phi0
        gx = wy * Fx / phi0
        gy = (dwy * F + wy * Fy) / phi0
        hxx = wy * Fxx / phi0
        hxy = (dwy * Fx + wy * Fxy) / phi0
        hyy = (d2wy * F + 2.0 * dwy * Fy + wy * Fyy) / phi0
        return val, np.array([gx, gy]), np.array([[hxx, hxy], [hxy, hyy]])

    def exact_morse_smale_sheared(bg):
        xs_q = np.linspace(-0.02, 0.90, 185)
        ys_q = np.linspace(-0.01, 0.16, 137)
        Xq, Yq = np.meshgrid(xs_q, ys_q)
        tq = np.tanh(Yq / Delta_cs)
        slope = tq / bg
        ds_dy = (1.0 - tq * tq) / (bg * Delta_cs)
        wy = np.exp(-(Yq / ly)**2)
        dwy = (-2.0 * Yq / ly**2) * wy
        F = np.zeros_like(Xq); Fx = np.zeros_like(Xq); Fy = np.zeros_like(Xq)
        for k in range(8):
            u = Xq[None, :, :] + z_gl[:, None, None] * slope[None, :, :] - xs_s[k]
            g = np.exp(-(u / lx)**2)
            a = -2.0 * u / lx**2
            W = dz_w[k][:, None, None] * g
            F += np.sum(W, axis=0)
            Fx += np.sum(W * a, axis=0)
            Fy += np.sum(W * a * (z_gl[:, None, None] * ds_dy[None, :, :]), axis=0)
        gnorm = np.hypot(wy * Fx, dwy * F + wy * Fy) / phi0
        ny_q, nx_q = gnorm.shape
        is_loc = np.ones_like(gnorm, dtype=bool)
        is_loc[0, :] = is_loc[-1, :] = is_loc[:, 0] = is_loc[:, -1] = False
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                is_loc[1:-1, 1:-1] &= (gnorm[1:-1, 1:-1] <= gnorm[1 + dr:ny_q - 1 + dr, 1 + dc:nx_q - 1 + dc])
        seeds = [(xs_q[c], ys_q[r]) for r, c in np.argwhere(is_loc)]
        for y_s in np.linspace(0.0, 0.14, 29):
            seeds.append((0.0, y_s))
        for x_s in np.linspace(0.0, 0.72, 37):
            seeds.append((x_s, 0.0))

        found = []
        for sx, sy in seeds:
            sol = root(lambda p: Xi_vgh(p[0], p[1], bg)[1], [sx, sy],
                       jac=lambda p: Xi_vgh(p[0], p[1], bg)[2], tol=1e-13)
            if not sol.success:
                continue
            px, py = abs(sol.x[0]), abs(sol.x[1])
            if px > 1.15 or py > 0.21:
                continue
            val, g, H = Xi_vgh(px, py, bg)
            if math.hypot(g[0], g[1]) > 1e-10 or val < 1e-7:
                continue
            if any(math.hypot(px - q[0], py - q[1]) < 1e-4 for q in found):
                continue
            ev = np.linalg.eigvalsh(H)
            kind = "max" if ev[1] < 0 else ("min" if ev[0] > 0 else "sad")
            found.append((px, py, val, kind))

        full_max, full_min, full_sad = [], [], []
        for px, py, val, kind in found:
            xlist = [0.0] if px < 1e-5 else [-px, px]
            ylist = [0.0] if py < 1e-5 else [-py, py]
            for xq in xlist:
                for yq in ylist:
                    if kind == "max":
                        full_max.append((xq, yq, val))
                    elif kind == "min":
                        full_min.append((xq, yq, val))
                    else:
                        full_sad.append((xq, yq, val))
        assert len(full_max) - len(full_sad) + (len(full_min) + 1) == 2, f"Euler chi(S^2) != 2 at b_g={bg}"

        # Classify join vs split saddles via gradient ascent from unstable eigenvector
        max_arr = np.array([(p[0], p[1]) for p in full_max])
        def ascend_to_max(x0, y0):
            x, y = x0, y0
            for _ in range(300):
                dists = np.hypot(max_arr[:, 0] - x, max_arr[:, 1] - y)
                dmin = float(dists.min())
                if dmin < 0.004:
                    return int(np.argmin(dists))
                _, g, _ = Xi_vgh(x, y, bg)
                gn = math.hypot(g[0], g[1])
                if gn < 1e-8:
                    break
                step = min(0.004, 0.5 * dmin)
                x += step * g[0] / gn
                y += step * g[1] / gn
            dists = np.hypot(max_arr[:, 0] - x, max_arr[:, 1] - y)
            return int(np.argmin(dists))

        sad_edges = []
        for sx, sy, sval in sorted(full_sad, key=lambda q: -q[2]):
            _, _, H = Xi_vgh(sx, sy, bg)
            _, evec = np.linalg.eigh(H)
            v_up = evec[:, 1]
            m1 = ascend_to_max(sx + 1e-3 * v_up[0], sy + 1e-3 * v_up[1])
            m2 = ascend_to_max(sx - 1e-3 * v_up[0], sy - 1e-3 * v_up[1])
            sad_edges.append((sval, m1, m2))

        par = list(range(len(full_max)))
        def find_m(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        join_s, split_s = [], []
        for sval, m1, m2 in sad_edges:
            r1, r2 = find_m(m1), find_m(m2)
            if r1 != r2:
                par[r2] = r1
                join_s.append(sval)
            else:
                split_s.append(sval)
        assert len(join_s) == len(full_max) - 1 and len(split_s) == len(full_min)

        phi_net = max(p[2] for p in full_max)
        phi_sup = sum(p[2] for p in full_max) - sum(join_s)
        phi_sub = sum(split_s) - sum(p[2] for p in full_min)
        return phi_net, phi_sup + phi_sub, phi_sup, phi_sub, len(full_max), len(full_min), len(join_s), len(split_s)

    def eval_sheared_grid(bg, nx, ny):
        x0s = np.linspace(-1.2, 1.2, nx)
        y0s = np.linspace(-0.22, 0.22, ny)
        X0, Y0 = np.meshgrid(x0s, y0s)
        slope = np.tanh(Y0 / Delta_cs) / bg
        wy = np.exp(-(Y0 / ly)**2)
        Xi = np.zeros_like(X0)
        for k in range(8):
            dx_t = np.exp(-((X0[None, :, :] + z_gl[:, None, None] * slope[None, :, :] - xs_s[k]) / lx)**2)
            Xi += wy * np.tensordot(dz_w[k], dx_t, axes=([0], [0]))
        return Xi / phi0

    shear_morse = {}
    prev_tot = 1e9
    for bg in [0.50, 0.75, 1.00, 2.00, 5.00]:
        mn, mt, msup, msub, nmax, nmin, njoin, nsplit = exact_morse_smale_sheared(bg)
        _, gt241, _, _, _, _, _, _ = full_contour_tree_rates_2d(eval_sheared_grid(bg, 241, 241), pair=(8, 4))
        _, gt481, _, _, _, _, _, _ = full_contour_tree_rates_2d(eval_sheared_grid(bg, 481, 241), pair=(8, 4))
        shear_morse[bg] = (mn, mt, msup, msub, nmax, nmin, njoin, nsplit, gt241, gt481)
        assert abs(gt241 - mt) / mt < 0.005, f"241^2 mismatch at bg={bg}: {gt241} vs {mt}"
        assert abs(gt481 - mt) / mt < 0.004, f"481x241 mismatch at bg={bg}: {gt481} vs {mt}"
        assert mt <= prev_tot + 1e-6, f"Non-monotonic Phi_tot at bg={bg}: {mt} > {prev_tot}"
        prev_tot = mt
        print(f"     b_g={bg:4.2f}: exact Morse(net={mn:.3f}, sup={msup:.3f}, sub={msub:.3f}, TOT={mt:.3f}, M={mt/mn:.3f}) | "
              f"grid(241^2={gt241:.3f}, 481x241={gt481:.3f}) | crit=({nmax} max, {nmin} min, {njoin} join, {nsplit} split)")

    assert shear_morse[0.50][1] > 13.5 and abs(shear_morse[0.50][8] - 13.555) < 0.01
    assert shear_morse[1.00][1] > 9.4   # Already strictly super-additive (> N=8) at b_g = 1.00!
    assert abs(shear_morse[2.00][1] - shear_morse[5.00][1]) < 1e-4  # Exact join/split saddle cancellation!

    # 1F. Energy conversion audit: Beresnyak (2017) & Pontin, Galsgaard & Klimchuk (2026) Table 1
    print(f"\n[1F] Energy conversion & Poynting-flux audit:")
    eps_S_ber = 0.40 * 0.0155
    print(f"     Beresnyak (2017): w_d * V_rec = 0.40 * 0.0155 = {eps_S_ber:.4f} rho V_A^3 (reported: 0.006)")
    assert abs(eps_S_ber - 0.006) < 3e-4

    pgk_res  = np.array([1.0, 2.0, 4.0])
    pgk_fA   = np.array([0.041, 0.029, 0.0095])
    pgk_Bmax = np.array([0.163, 0.229, 0.260])
    pgk_Bavg = np.array([0.0261, 0.0296, 0.0341])
    pgk_Poynt = np.array([7.18e-5, 1.05e-4, 1.75e-4])
    pgk_Diss  = np.array([3.82e-6 + 7.76e-7, 5.17e-6 + 1.25e-6, 6.76e-6 + 1.86e-6])
    pred_diss_avg = (pgk_fA * pgk_res) * (pgk_Bavg**2)
    pred_diss_max = (pgk_fA * pgk_res) * (pgk_Bmax**2)
    r_avg = pred_diss_avg / pred_diss_avg[0]
    r_max = pred_diss_max / pred_diss_max[0]
    obs_diss_ratio  = pgk_Diss / pgk_Diss[0]
    obs_poynt_ratio = pgk_Poynt / pgk_Poynt[0]
    print(f"     Pontin et al. (2026) Table 1 ratios (Low : Med : High Rm):")
    print(f"       Observed Poynting flux:      {obs_poynt_ratio[0]:.2f} : {obs_poynt_ratio[1]:.2f} : {obs_poynt_ratio[2]:.2f}")
    print(f"       Observed Joule+Visc diss:    {obs_diss_ratio[0]:.2f} : {obs_diss_ratio[1]:.2f} : {obs_diss_ratio[2]:.2f}")
    print(f"       Scaling (f_A/d)*<|B_p|>^2:   {r_avg[0]:.2f} : {r_avg[1]:.2f} : {r_avg[2]:.2f}")
    print(f"       Scaling (f_A/d)*B_max^2:     {r_max[0]:.2f} : {r_max[1]:.2f} : {r_max[2]:.2f}")
    print(f"       Mean |B_perp| ratio:         1.00 : {pgk_Bavg[1]/pgk_Bavg[0]:.2f} : {pgk_Bavg[2]/pgk_Bavg[0]:.2f}")


# =============================================================================
# PART 2: DRIVEN EXTERNAL TURBULENCE — UNIFIED DISPERSION THEORY & M_A^2 vs M_A^1
# =============================================================================

def unified_vrec(MA, b_g, S, ell_c, Pr_m=1.0, c_D=0.96, g_R=0.55, C_eps=2.57, c_L=0.13, b_cap=1.0):
    """
    Phenomenological unified visco-resistive Richardson-Taylor-Green-Kubo dispersion ODE:
        dY/dt = eta + 2 * D_turb(Y),   t in [0, 1] (Alfvén crossing time t_A = L_x / V_A)
        1 / D_turb(Y) = 1 / (c_L sqrt(eps/nu) Y) + 1 / (1.5 (g_R eps)^(1/3) Y^(2/3)) + 1 / D_out
    with wave-stiffness parameter W = min(b_g, b_cap) / M_A,
        eps   = C_eps * (M_A^3 / ell_c) / sqrt(1 + W^2)
        D_out = c_D * M_A * ell_c * sqrt(1 + W^2) / (1 + W^2 + W^4).
    Returns V_rec / V_A = sqrt(Y(1)).
    """
    eta = 1.0 / S
    nu = Pr_m * eta
    b_eff = b_g if b_cap is None else min(b_g, b_cap)
    W = b_eff / max(MA, 1e-12)
    eps = C_eps * (MA**3 / ell_c) / np.sqrt(1.0 + W * W)
    D_out = c_D * MA * ell_c * np.sqrt(1.0 + W * W) / (1.0 + W * W + W**4)
    lam_v = c_L * np.sqrt(eps / nu)
    a_R = 1.5 * (g_R * eps)**(1.0 / 3.0)

    def dYdt(u):
        Y = u**3
        if u <= 0.0:
            return eta
        return eta + 2.0 / (1.0 / (lam_v * Y) + 1.0 / (a_R * u * u) + 1.0 / D_out)

    def time_to_u(u_max):
        val, _ = quad(lambda u: 3.0 * u * u / dYdt(u), 0.0, u_max,
                      epsabs=1e-11, epsrel=1e-9, limit=120)
        return val

    u_lo = (eta)**(1.0 / 3.0) * 0.5
    u_hi = max(u_lo * 2.0, (eta + 2.0 * D_out)**(1.0 / 3.0) * 2.0)
    while time_to_u(u_hi) < 1.0:
        u_hi *= 2.0
    while time_to_u(u_lo) > 1.0:
        u_lo *= 0.5
    u_sol = brentq(lambda u: time_to_u(u) - 1.0, u_lo, u_hi, xtol=1e-11)
    return float(np.sqrt(u_sol**3))


def solve_MA_from_Pinj(P_inj, ell_c, b_g, C_eps=0.5):
    K = P_inj * ell_c / C_eps
    hi = max(1.0, (K * K + K * b_g)**0.5 + K**(2.0 / 3.0) + 1.0)
    x = brentq(lambda x: x**4 - K * K * x - K * K * b_g * b_g, 1e-16, hi)
    return float(np.sqrt(x))


def verify_part2():
    print("\n" + "=" * 78)
    print("PART 2: EXTERNAL TURBULENCE — UNIFIED DISPERSION & M_A^2 vs M_A^1 RESOLUTION")
    print("=" * 78)

    # 2A. Direct Monte Carlo SDE check of exact wave-suppressed Green-Kubo diffusivity
    print("[2A] Monte Carlo SDE check of wave-suppressed Green-Kubo diffusivity (30,000 paths):")
    rng = np.random.default_rng(2026)
    n_ens, dt, T_end = 30000, 0.01, 10.0
    n_steps = int(T_end / dt)
    for W_val in [0.0, 0.5, 1.0, 2.0, 4.0]:
        g = 1.0 / np.sqrt(1.0 + W_val**2)
        w = W_val
        z = g + 1j * w
        decay = np.exp(-z * dt)
        sigma = np.sqrt(1.0 - np.exp(-2.0 * g * dt))
        v = rng.standard_normal(n_ens) + 1j * rng.standard_normal(n_ens)
        y = np.zeros(n_ens)
        for _ in range(n_steps):
            v_new = v * decay + sigma * (rng.standard_normal(n_ens) + 1j * rng.standard_normal(n_ens))
            y += 0.5 * (v.real + v_new.real) * dt
            v = v_new
        D_mc = float(np.mean(y**2)) / (2.0 * T_end)
        D_ex_fin = float(np.real(T_end / z - (1.0 - np.exp(-z * T_end)) / (z**2))) / T_end
        D_asymp = g / (g * g + w * w)
        rel_err = abs(D_mc - D_ex_fin) / D_ex_fin * 100.0
        assert rel_err < 2.0, f"SDE mismatch at W={W_val}: {rel_err}%"
        print(f"     W={W_val:3.1f}: MC={D_mc:.4f}, Exact(T=10)={D_ex_fin:.4f} (err={rel_err:.2f}%), D_asymp={D_asymp:.4f}")

    # 2B. Exact Cardano strong-turbulence crossover identity
    print("\n[2B] Exact Cardano strong-turbulence Richardson-Taylor identity alpha(z) = 1/2 + 1/(1+z^2):")
    def cardano_v(mu):
        h = 0.5 * mu
        q = np.sqrt(h * h + 1.0)
        z = np.cbrt(h + q) + np.cbrt(h - q)
        return z, z**1.5

    for mu in [0.1, 1.0, 4.0, 10.0, 50.0]:
        z, v = cardano_v(mu)
        eps = 1e-5
        _, vp = cardano_v(mu * (1.0 + eps))
        _, vm = cardano_v(mu * (1.0 - eps))
        alpha_num = np.log(vp / vm) / np.log((1.0 + eps) / (1.0 - eps))
        alpha_th = 0.5 + 1.0 / (1.0 + z * z)
        assert abs(alpha_num - alpha_th) < 1e-7
        print(f"     mu={mu:5.1f}: z={z:.4f}, alpha_num={alpha_num:.6f}, alpha_exact={alpha_th:.6f}")
    assert abs(cardano_v(4.0)[0] - 1.0) < 1e-12

    # 2C. Quantitative audit of Yang et al. (2020) (all 16 runs digitized from fig3.eps + Table 1)
    yang = [
        ("A1", 2.3e5, 0.322, 0.30, 0.1330), ("B1", 2.3e5, 0.192, 0.10, 0.0950),
        ("C1", 2.3e5, 0.098, 0.01, 0.0510), ("D1", 2.3e5, 0.072, 0.00, 0.0300),
        ("A2", 6.3e4, 0.305, 0.30, 0.1250), ("B2", 6.3e4, 0.185, 0.10, 0.0830),
        ("C2", 6.3e4, 0.092, 0.01, 0.0440), ("D2", 6.3e4, 0.067, 0.00, 0.0260),
        ("A3", 1.5e4, 0.304, 0.30, 0.1160), ("B3", 1.5e4, 0.183, 0.10, 0.0710),
        ("C3", 1.5e4, 0.089, 0.01, 0.0340), ("D3", 1.5e4, 0.060, 0.00, 0.0190),
        ("A4", 4.8e3, 0.302, 0.30, 0.1050), ("B4", 4.8e3, 0.180, 0.10, 0.0630),
        ("C4", 4.8e3, 0.084, 0.01, 0.0310), ("D4", 4.8e3, 0.056, 0.00, 0.0140),
    ]
    u_A2_dr = np.sqrt(0.305**2 - 0.067**2)
    u_B2_dr = np.sqrt(0.185**2 - 0.067**2)
    ratio_AB = u_A2_dr / u_B2_dr
    print(f"\n[2C] Yang et al. (2020) Table 1 strong-cascade proof & unified ODE fit (b_g = 0):")
    print(f"     Driven velocity ratio (Run A2 / Run B2): {ratio_AB:.4f} vs sqrt(0.30/0.10) = {np.sqrt(3):.4f} "
          f"(weak-cascade predicts 3^(1/3) = {3**(1/3):.4f})")
    assert abs(ratio_AB - np.sqrt(3.0)) < 0.01

    yang_turb = [row for row in yang if row[0] != "D4"]
    def loss_yang(p):
        ec, cD, Ceps = p
        return sum(((unified_vrec(ma, 0.0, S, ec, 1.0, c_D=cD, C_eps=Ceps) - r) / r)**2
                   for _, S, ma, _, r in yang_turb)

    res = minimize(loss_yang, [0.045, 0.95, 2.5], bounds=[(0.02, 0.3), (0.1, 2.5), (0.2, 5.0)])
    ec_y, cD_y, Ceps_y = res.x
    k_eff = 1.0 / (2.0 * np.pi * ec_y)
    print(f"     Fit to 15 turbulent runs (g_R=0.55, c_L=0.13 fixed): "
          f"ell_c={ec_y:.4f} (k_eff=1/(2*pi*ell_c)={k_eff:.2f} vs k_max=3.5!), c_D={cD_y:.3f}, C_eps={Ceps_y:.3f}")
    errs_15 = []
    for run, S, ma, fv, r in yang:
        pred = unified_vrec(ma, 0.0, S, ec_y, 1.0, c_D=cD_y, C_eps=Ceps_y)
        rel = (pred - r) / r * 100.0
        if run != "D4":
            errs_15.append(rel)
        note = "  [laminar SP: S^-1/2=0.0144]" if run == "D4" else ""
        if S == 2.3e5 or run == "D4":
            print(f"       {run:2s} (S={S:7.1e}, MA={ma:.3f}): data={r:.4f}, pred={pred:.4f} ({rel:+5.1f}%){note}")
    rms_15 = float(np.sqrt(np.mean(np.array(errs_15)**2)))
    print(f"     RMS relative error across all 15 turbulent runs (A1-D3): {rms_15:.2f}%")
    assert rms_15 < 10.0

    for S_val in [4.8e3, 1.5e4, 6.3e4, 2.3e5]:
        sub = [(ma, r, unified_vrec(ma, 0.0, S, ec_y, 1.0, c_D=cD_y, C_eps=Ceps_y))
               for _, S, ma, _, r in yang if S == S_val]
        mas = [p[0] for p in sub]
        ad = np.polyfit(np.log(mas), np.log([p[1] for p in sub]), 1)[0]
        ap = np.polyfit(np.log(mas), np.log([p[2] for p in sub]), 1)[0]
        print(f"       S={S_val:.1e}: Yang data slope(A-D)={ad:.3f}, Unified ODE slope(A-D)={ap:.3f}")

    # 2D. Quantitative audit of Kowal et al. (2009) Table 1 + Fig. 12(b)
    print(f"\n[2D] Kowal et al. (2009) audit (PD runs B_0z=0.1, k_inj=8, S_eff~236, V_SP=0.0261):")
    P_k = np.array([0.1, 0.2, 0.5, 1.0, 2.0])
    vl_k = np.array([0.031, 0.041, 0.051, 0.065, 0.084])
    y_eps_k = np.array([4512, 5074, 5669, 6417, 7014])
    V_k = 0.01 * 10.0**((y_eps_k - 1971.0) / (7260.0 - 1971.0))
    V_SP_k = 0.01 * 10.0**((4172.0 - 1971.0) / (7260.0 - 1971.0))
    V_turb_k = np.sqrt(V_k**2 - V_SP_k**2)
    a_P_raw = np.polyfit(np.log(P_k), np.log(V_k), 1)[0]
    a_v_raw = np.polyfit(np.log(vl_k), np.log(V_k), 1)[0]
    a_vp    = np.polyfit(np.log(P_k), np.log(vl_k), 1)[0]
    a_P_sub = np.polyfit(np.log(P_k), np.log(V_turb_k), 1)[0]
    a_v_sub = np.polyfit(np.log(vl_k), np.log(V_turb_k), 1)[0]
    print(f"     Raw fits:       V_rec ~ P_inj^{a_P_raw:.3f},  v_l ~ P_inj^{a_vp:.3f},  V_rec ~ v_l^{a_v_raw:.3f}")
    print(f"     SP-subtracted:  sqrt(V_rec^2-V_SP^2) ~ P_inj^{a_P_sub:.3f} ~ v_l^{a_v_sub:.3f}")
    ells_k = np.array([1/25, 1/16, 1/12, 1/8, 1/5])
    sl_10 = np.polyfit(np.log(ells_k), np.log([unified_vrec(solve_MA_from_Pinj(0.005, ec, 1.0), 1.0, 1e9, ec, c_D=0.95, C_eps=0.5) for ec in ells_k]), 1)[0]
    sl_01 = np.polyfit(np.log(ells_k), np.log([unified_vrec(solve_MA_from_Pinj(0.005, ec, 0.1), 0.1, 1e9, ec, c_D=0.95, C_eps=0.5) for ec in ells_k]), 1)[0]
    print(f"     Unified ODE l_inj exponent at fixed P_inj: b_g=1.0 -> l_inj^{sl_10:.3f} (Kowal: ~1.0), b_g=0.1 -> l_inj^{sl_01:.3f} (flatter, Kowal: ~0.75)")
    assert sl_10 > 0.80 and sl_01 < 0.50

    # 2E. Complete (M_A, b_g, S) Phase Diagram
    print(f"\n[2E] Phase diagram of local exponent alpha(M_A=0.10, ell_c=0.05, C_eps=0.5, c_D=0.95):")
    print(f"     {'S':>8s} | {'bg=0.00':>7s} {'bg=0.05':>7s} {'bg=0.15':>7s} {'bg=0.30':>7s} {'bg=1.00':>7s}")
    alphas_1e10 = {}
    for S_val in [1e4, 1e5, 2.3e5, 1e6, 1e7, 1e8, 1e10]:
        row = []
        for bg in [0.0, 0.05, 0.15, 0.30, 1.0]:
            v1 = unified_vrec(0.095, bg, S_val, 0.05, c_D=0.95, C_eps=0.5)
            v2 = unified_vrec(0.105, bg, S_val, 0.05, c_D=0.95, C_eps=0.5)
            al = np.log(v2 / v1) / np.log(0.105 / 0.095)
            row.append(al)
            if S_val == 1e10:
                alphas_1e10[bg] = al
        print(f"     {S_val:8.1e} | " + " ".join(f"{x:7.3f}" for x in row))
    assert abs(alphas_1e10[0.0] - 1.02) < 0.05
    assert abs(alphas_1e10[1.0] - 2.00) < 0.05

    # 2F. LV99 recovery threshold S_crit(M_A) for BOTH canonical & Yang-fitted (c_D, C_eps)
    print(f"\n[2F] LV99 recovery threshold S_crit(M_A) where alpha >= 1.80 at b_g=1.0, ell_c=0.05:")
    for tag, cD_t, Ceps_t, lo_b, hi_b in [
        ("Canonical (c_D=0.95, C_eps=0.50)", 0.95, 0.50, 7.0, 9.0),
        (f"Yang-fit  (c_D={cD_y:.3f}, C_eps={Ceps_y:.3f})", cD_y, Ceps_y, 5.0, 7.0),
    ]:
        invariants = []
        print(f"     [{tag}]")
        for m in [0.03, 0.05, 0.10, 0.20, 0.30]:
            def f_sl(logS):
                Sv = 10.0**logS
                v1 = unified_vrec(m * 0.95, 1.0, Sv, 0.05, c_D=cD_t, C_eps=Ceps_t)
                v2 = unified_vrec(m * 1.05, 1.0, Sv, 0.05, c_D=cD_t, C_eps=Ceps_t)
                return np.log(v2 / v1) / np.log(1.05 / 0.95) - 1.80
            Sc = 10.0**brentq(f_sl, 2.0, 13.0)
            inv = Sc * 0.05 * (m**4)
            invariants.append(inv)
            print(f"       M_A={m:.2f}: S_crit = {Sc:.2e},  P_LV,crit = S_crit * ell_c * M_A^4 = {inv:.2f}")
        assert min(invariants) > lo_b and max(invariants) < hi_b

    return float(cD_y), float(Ceps_y)


# =============================================================================
# PART 3: SGTR GUIDE-FIELD BIFURCATION — STRUCTURAL SCALING & PARAMETER AUDIT
# =============================================================================

def verify_part3(cD_yang, Ceps_yang):
    print("\n" + "=" * 78)
    print("PART 3: SGTR GUIDE-FIELD BIFURCATION — SCALING LAW & SENSITIVITY AUDIT")
    print("=" * 78)

    # Within the two-equation Poynting / Green-Kubo closure:
    #   b_g,c = M_A0 = alpha_Delta * sqrt(c_D * f_turb / C_eps)
    #   V_0   = V_rec^SG(0) / V_A = 2 * c_D * alpha_Delta * M_A0
    #         = 2 * alpha_Delta^2 * c_D^(3/2) * sqrt(f_turb / C_eps)
    #   (b_g / M_A0)^2 = W^2 / (psi(W)^2 + W^2) < 1   (closure-independent in psi(W))
    #   V_SG(b_g) / V_0 = psi(W) / (psi(W)^2 + W^2)^(3/2)
    # Numerical values of b_g,c and V_0 are MODEL-DEPENDENT estimates sensitive to
    # (C_eps, c_D, alpha_Delta, f_turb), whereas b_g,c = M_A0 is the structural closure relation.

    V_FR = 0.010  # Russell (2025) resistive-MHD flux-rope-mediated floor S_c^(-1/2)

    def v_sg_psi1_norm(r):
        if r >= 1.0:
            return 0.0
        r2 = r * r
        u = 0.5 * (-1.0 + np.sqrt(1.0 + 4.0 * (1.0 / (1.0 - r2) - 1.0)))
        return float((1.0 + u) / (1.0 + u + u * u)**1.5)

    def v_sg_psi2_norm(r):
        if r >= 1.0:
            return 0.0
        if r <= 0.0:
            return 1.0
        r2 = r * r
        rhs = r2 / (1.0 - r2)
        u = np.sqrt(0.5 * (-1.0 + np.sqrt(1.0 + 4.0 * rhs * rhs)))
        psi = (1.0 + u * u)**(-0.25)
        return float(psi / (psi * psi + u)**1.5)

    def eval_sgtr_set(f_turb, C_eps, c_D, alpha_D):
        M_A0 = alpha_D * np.sqrt(c_D * f_turb / C_eps)
        V0 = 2.0 * c_D * alpha_D * M_A0
        bg1 = brentq(lambda b: V0 * v_sg_psi1_norm(b / M_A0) - V_FR, 0.0, M_A0 - 1e-12) if V0 > V_FR else 0.0
        bg2 = brentq(lambda b: V0 * v_sg_psi2_norm(b / M_A0) - V_FR, 0.0, M_A0 - 1e-12) if V0 > V_FR else 0.0
        return float(M_A0), float(V0), float(bg1), float(bg2)

    # 3A. Explicit sensitivity table across prefactor choices (including Part 2 Yang fit!)
    ad_yang_cal = float(np.sqrt(0.030 / (2.0 * (cD_yang**1.5) * np.sqrt(0.40 / Ceps_yang))))
    param_sets = [
        ("Set A: Reference (0.50, 0.35, 0.28)",         0.40, 0.50,      0.35,    0.28),
        ("Set B: Part 2 Yang fit (2.732, 1.015, 0.28)", 0.40, Ceps_yang, cD_yang, 0.28),
        ("Set C: Part 2 fit + V0=0.030 cal",            0.40, Ceps_yang, cD_yang, ad_yang_cal),
        ("Set D: Canonical (1.00, 0.35, 0.28)",         0.40, 1.00,      0.35,    0.28),
        ("Set E: Canonical (0.50, 0.50, 0.25)",         0.40, 0.50,      0.50,    0.25),
        ("Set F: Low-cD/high-Ceps (2.00, 0.30, 0.25)",  0.40, 2.00,      0.30,    0.25),
        ("Set G: High-cD/low-Ceps (0.50, 0.70, 0.30)",  0.40, 0.50,      0.70,    0.30),
    ]
    print("[3A] Model-dependent SGTR estimates vs. dimensionless closure constants (f_turb=0.40):")
    print(f"     {'Parameter set':45s} | {'a_D':>5s} | {'b_gc=MA0':>8s} | {'V_0':>6s} | {'bg*(p1)':>7s} | {'bg*(p2)':>7s}")
    print("     " + "-" * 93)
    res_sets = {}
    for label, ft, ce, cd, ad in param_sets:
        ma0, v0, b1, b2 = eval_sgtr_set(ft, ce, cd, ad)
        res_sets[label[:5]] = (ma0, v0, b1, b2)
        print(f"     {label:45s} | {ad:5.3f} | {ma0:8.4f} | {v0:6.4f} | {b1:7.4f} | {b2:7.4f}")

    # Verify Set A (reference) and Set B (Part 2 Yang-fitted -> b_gc ~ 0.108, V_0 ~ 0.061)
    assert abs(res_sets["Set A"][0] - 0.1482) < 5e-4 and abs(res_sets["Set A"][1] - 0.0290) < 5e-4
    assert abs(res_sets["Set B"][0] - 0.1079) < 1e-3 and abs(res_sets["Set B"][1] - 0.0614) < 1e-3
    assert abs(res_sets["Set C"][1] - 0.0300) < 1e-4 and abs(res_sets["Set C"][0] - 0.0755) < 1e-3

    # Full unconstrained O(1) box envelope & empirically anchored (V0 in [0.025, 0.035]) envelope
    ma0_box, v0_box, bg1_box = [], [], []
    for ft in [0.30, 0.40, 0.50]:
        for ce in [0.50, 1.00, Ceps_yang]:
            for cd in [0.30, 0.35, 0.50, cD_yang]:
                for ad in [0.20, 0.25, 0.28, 0.35]:
                    m, v, b1, _ = eval_sgtr_set(ft, ce, cd, ad)
                    ma0_box.append(m); v0_box.append(v); bg1_box.append(b1)
    print(f"\n     Unconstrained O(1) box envelope (f_turb in [0.3,0.5], C_eps in [0.5,{Ceps_yang:.2f}], "
          f"c_D in [0.3,{cD_yang:.2f}], a_D in [0.20,0.35]):")
    print(f"       b_g,c = M_A0 in [{min(ma0_box):.4f}, {max(ma0_box):.4f}]")
    print(f"       V_0          in [{min(v0_box):.4f}, {max(v0_box):.4f}]")
    print(f"       b_g^*(psi_1) in [{min(bg1_box):.4f}, {max(bg1_box):.4f}]")

    rng_s = np.random.default_rng(7)
    con_ma0, con_bg1, con_bg2 = [], [], []
    for _ in range(20000):
        ft = rng_s.uniform(0.30, 0.50)
        ce = 10.0**rng_s.uniform(np.log10(0.50), np.log10(3.0))
        cd = rng_s.uniform(0.30, 1.05)
        ad = rng_s.uniform(0.15, 0.35)
        m = ad * np.sqrt(cd * ft / ce)
        v = 2.0 * cd * ad * m
        if 0.025 <= v <= 0.035:
            _, _, b1, b2 = eval_sgtr_set(ft, ce, cd, ad)
            con_ma0.append(m); con_bg1.append(b1); con_bg2.append(b2)
    print(f"     Anchored to observed anti-parallel rate V_0 in [0.025, 0.035] (n={len(con_ma0)} MC draws):")
    print(f"       b_g,c = M_A0 in [{min(con_ma0):.4f}, {max(con_ma0):.4f}] (10-90 pct: [{np.percentile(con_ma0,10):.4f}, {np.percentile(con_ma0,90):.4f}])")
    print(f"       b_g^*(psi_1) in [{min(con_bg1):.4f}, {max(con_bg1):.4f}] (10-90 pct: [{np.percentile(con_bg1,10):.4f}, {np.percentile(con_bg1,90):.4f}])")
    print(f"       b_g^*(psi_2) in [{min(con_bg2):.4f}, {max(con_bg2):.4f}] (10-90 pct: [{np.percentile(con_bg2,10):.4f}, {np.percentile(con_bg2,90):.4f}])")

    # 3B. Universal dimensionless suppression curve V_SG / V_0 vs r = b_g / b_g,c + dimensional profiles
    r_mono = np.linspace(0.0, 0.999, 50)
    assert np.all(np.diff([v_sg_psi1_norm(r) for r in r_mono]) <= 1e-12)
    assert np.all(np.diff([v_sg_psi2_norm(r) for r in r_mono]) <= 1e-12)
    print(f"\n[3B] Universal dimensionless SGTR suppression curve V_SG(b_g)/V_0 vs r = b_g/b_g,c:")
    print(f"     {'r=bg/bgc':>8s} | {'psi1':>8s} {'psi2':>8s} || {'SetA V_eff':>10s} {'SetB V_eff':>10s} {'SetC V_eff':>10s} (at b_g = r*b_gc)")
    maA, v0A, _, _ = res_sets["Set A"]
    maB, v0B, _, _ = res_sets["Set B"]
    maC, v0C, _, _ = res_sets["Set C"]
    for r in [0.00, 0.25, 0.50, 0.70, 0.85, 0.95, 1.00]:
        f1 = v_sg_psi1_norm(r)
        f2 = v_sg_psi2_norm(r)
        print(f"     {r:8.2f} | {f1:8.4f} {f2:8.4f} || {max(v0A*f1, V_FR):10.4f} {max(v0B*f1, V_FR):10.4f} {max(v0C*f1, V_FR):10.4f}")

    # 3C. Independent MHD KHI corrugation stabilization estimate (Chandrasekhar 1961 / Miura & Pritchett 1982)
    bg_khi_lo, bg_khi_hi = 0.15 / 2.0, 0.20 / 2.0
    print(f"\n[3C] Independent MHD KHI corrugation estimate b_g,KH = Delta v_z / (2 V_A):")
    print(f"     For Delta v_z in [0.15, 0.20] V_A (Ming & Russell |v_z| ~ 0.1 V_A): b_g,KH in [{bg_khi_lo:.3f}, {bg_khi_hi:.3f}]")

    # 3D. Magnetic Prandtl number crossover: finite-Re viscous delay vs high-S asymptotic Pr_m independence
    print(f"\n[3D] Magnetic Prandtl number scaling (b_g = 0, M_A = 0.25, ell_c = 0.10, C_eps = 1.0, c_D = 0.95):")
    for S_val, label in [(1e4, "low-Re viscous regime (Kowal 2012)"),
                         (1e8, "high-S regime"),
                         (1e10, "asymptotic Pr_m-independent regime (Jafari 2018 / Vicentin 2025)")]:
        vs_pr = [unified_vrec(0.25, 0.0, S_val, 0.10, Pr_m=prm, c_D=0.95, C_eps=1.0) for prm in [1.0, 10.0, 30.0, 60.0]]
        exp_pr = np.polyfit(np.log([1.0, 10.0, 30.0, 60.0]), np.log(vs_pr), 1)[0]
        print(f"     S={S_val:.0e} ({label}): V(Pr_m=1,10,30,60) = {[round(x,4) for x in vs_pr]}, eff Pr_m^{exp_pr:.3f}")
    v_hi_1 = unified_vrec(0.25, 0.0, 1e10, 0.10, Pr_m=1.0, c_D=0.95, C_eps=1.0)
    v_hi_60 = unified_vrec(0.25, 0.0, 1e10, 0.10, Pr_m=60.0, c_D=0.95, C_eps=1.0)
    assert abs(v_hi_60 / v_hi_1 - 1.0) < 0.03


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_part1()
    cD_y, Ceps_y = verify_part2()
    verify_part3(cD_y, Ceps_y)
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {dt:.2f} s (single-threaded)!")
    print("=" * 78)
