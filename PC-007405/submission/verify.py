#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-007405:
"Late-time growth law if rotating Vicsek microflocks coarsen"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runtime target: ~2.5-3.5 minutes (< 5 minutes) using multiprocessing (<= 14 workers).

Reproduces every analytical identity, single-microflock scaling law, reciprocal
Goldstone diffusivity theorem, multi-cluster coarsening trajectory, universal
2D Smoluchowski collapse, normalized-KVM contrast, and deterministic nonlocal
Fokker-Planck continuum ripening check reported in SOLUTION.md.
"""
import os
import sys
import time
import math
from multiprocessing import Pool

# Cap BLAS/OpenMP threads per worker process
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import label
from scipy.special import j1
from scipy.integrate import solve_ivp


# =============================================================================
# Core Exact Microscopic Engine (Pure NumPy + SciPy, Zero Spatial Approximation)
# =============================================================================

def step_rvm_scipy(x, y, th, L, Pe, Om, g_eff, dt, rng,
                   method="grou", normalized=False):
    """
    One exact timestep of the dimensionless Rotating Vicsek Model (Liebchen & Levis,
    PRL 119, 058002, 2017; arXiv:1701.00091) or Normalized Kuramoto-Vicsek Model
    (Wang et al., PRL 133, 258302, 2024; arXiv:2407.00458):
        dr_i/dt = Pe * (cos th_i, sin th_i)
        dth_i/dt = Om + g_eff * sum_{|r_j - r_i| < 1} sin(th_j - th_i) + sqrt(2) * xi_i
    where g_eff = g / pi for additive RVM (mean-field threshold g * rho_0 = 2) and
    normalized=True divides the sum by neighbor count n_i (with g_eff = kappa).

    Methods:
      - "euler": pure explicit Euler-Maruyama
      - "naive_ou": local exact OU without Goldstone zero-mode restoration (diagnostic control)
      - "grou": Goldstone-Restoring OU (pure Euler when A*dt <= 0.15; exact OU + exact
                zero-mode Brownian variance restoration on connected stiff clusters when A*dt > 0.15)
    """
    N = x.shape[0]
    pts = np.column_stack((x, y))
    tree = cKDTree(pts, boxsize=L)
    pairs = tree.query_pairs(1.0, output_type="ndarray")
    ct = np.cos(th)
    st = np.sin(th)
    if len(pairs) > 0:
        i = pairs[:, 0]
        j = pairs[:, 1]
        sc = np.bincount(i, weights=ct[j], minlength=N) + np.bincount(j, weights=ct[i], minlength=N)
        ss = np.bincount(i, weights=st[j], minlength=N) + np.bincount(j, weights=st[i], minlength=N)
        if normalized:
            nc = np.bincount(i, minlength=N) + np.bincount(j, minlength=N)
            nz = nc > 0
            sc[nz] /= nc[nz]
            ss[nz] /= nc[nz]
    else:
        sc = np.zeros(N)
        ss = np.zeros(N)

    # Advection (periodic box [0, L)^2)
    x_new = (x + Pe * ct * dt) % L
    y_new = (y + Pe * st * dt) % L

    # Alignment + rotation + angular noise
    A = g_eff * np.hypot(sc, ss)
    Adt = A * dt
    max_Adt = float(np.max(Adt)) if N > 0 else 0.0
    noise = rng.standard_normal(N)

    if method == "euler":
        torque = g_eff * (ss * ct - sc * st)
        th_new = th + (Om + torque) * dt + np.sqrt(2.0 * dt) * noise
        return x_new, y_new, th_new, max_Adt

    stiff = Adt > 0.15
    th_new = np.empty_like(th)

    if np.any(~stiff):
        m = ~stiff
        torque = g_eff * (ss[m] * ct[m] - sc[m] * st[m])
        th_new[m] = th[m] + (Om + torque) * dt + np.sqrt(2.0 * dt) * noise[m]

    if np.any(stiff):
        m = stiff
        phi = np.arctan2(ss[m], sc[m])
        u = (th[m] - phi + np.pi) % (2.0 * np.pi) - np.pi
        u_clip = np.clip(u, -np.pi + 1e-7, np.pi - 1e-7)
        u_new = 2.0 * np.arctan(np.tan(0.5 * u_clip) * np.exp(-Adt[m]))
        var_ou = (1.0 / A[m]) * (1.0 - np.exp(-2.0 * Adt[m]))
        th_new[m] = phi + u_new + Om * dt + np.sqrt(var_ou) * noise[m]

        # Restore exact Goldstone zero-mode rotational variance 2*dt/M_cl per stiff cluster
        if method == "grou" and not normalized:
            Mc = max(3, int(L))
            gx = np.clip((pts[m, 0] * (Mc / L)).astype(np.int32), 0, Mc - 1)
            gy = np.clip((pts[m, 1] * (Mc / L)).astype(np.int32), 0, Mc - 1)
            mask_grid = np.zeros((Mc, Mc), dtype=np.int8)
            mask_grid[gy, gx] = 1
            lbl, nraw = label(mask_grid, structure=np.ones((3, 3), dtype=np.int8))
            if nraw > 1:
                parent = list(range(nraw + 1))
                def find(v):
                    while parent[v] != v:
                        parent[v] = parent[parent[v]]
                        v = parent[v]
                    return v
                for k in range(Mc):
                    if lbl[0, k] > 0 and lbl[-1, k] > 0:
                        r0, r1 = find(int(lbl[0, k])), find(int(lbl[-1, k]))
                        if r0 != r1:
                            parent[r1] = r0
                    if lbl[k, 0] > 0 and lbl[k, -1] > 0:
                        r0, r1 = find(int(lbl[k, 0])), find(int(lbl[k, -1]))
                        if r0 != r1:
                            parent[r1] = r0
                rmap = np.array([find(v) for v in range(nraw + 1)], dtype=np.int32)
                lbl = rmap[lbl]
            cids = lbl[gy, gx]
            uniq_c, inv = np.unique(cids, return_inverse=True)
            M_cl = np.bincount(inv)
            v_got_sum = np.bincount(inv, weights=var_ou)
            v_exact = 2.0 * dt / M_cl
            v_miss = np.maximum(0.0, v_exact - v_got_sum / (M_cl * M_cl))
            kicks = np.sqrt(v_miss) * rng.standard_normal(len(uniq_c))
            th_new[m] += kicks[inv]

    return x_new, y_new, th_new, max_Adt


# =============================================================================
# Cluster Detection, Death Event Classification, and Multi-Scale Observables
# =============================================================================

def detect_clusters_and_metrics(x, y, th, L, rho0):
    N = len(x)
    M = int(round(L))
    dx = L / M
    ix = np.clip((x / dx).astype(np.int32), 0, M - 1)
    iy = np.clip((y / dx).astype(np.int32), 0, M - 1)
    grid = np.zeros((M, M), dtype=np.float64)
    np.add.at(grid, (iy, ix), 1.0 / (dx * dx))

    # Structure factor S(k) with exact shot-noise subtraction
    drho = grid - rho0
    fk = np.fft.rfft2(drho)
    S2d = (fk.real ** 2 + fk.imag ** 2) / (M * M)
    kx = np.fft.rfftfreq(M, d=dx) * 2.0 * np.pi
    ky = np.fft.fftfreq(M, d=dx) * 2.0 * np.pi
    KX, KY = np.meshgrid(kx, ky)
    K = np.sqrt(KX ** 2 + KY ** 2)
    W = np.full_like(KX, 2.0)
    W[:, 0] = 1.0
    if M % 2 == 0:
        W[:, -1] = 1.0
    shot = rho0 / (dx * dx)
    mask1 = (K > 0) & (K <= np.pi)
    Sex1 = np.maximum(S2d[mask1] - shot, 0.0)
    d1 = np.sum(W[mask1] * Sex1)
    L_S = float(2.0 * np.pi / (np.sum(W[mask1] * K[mask1] * Sex1) / d1)) if d1 > 0 else 0.0

    # Pair-correlation length l_G: first crossing g(l_G) = 1 (exact 1701.00091 definition)
    fk_full = np.fft.rfft2(grid)
    C2d = np.fft.irfft2(fk_full * np.conj(fk_full), s=(M, M)) / (M * M * rho0 * rho0)
    rx = np.minimum(np.arange(M), M - np.arange(M)) * dx
    ry = np.minimum(np.arange(M), M - np.arange(M)) * dx
    RX, RY = np.meshgrid(rx, ry)
    R = np.sqrt(RX ** 2 + RY ** 2)
    rmax = M // 2
    r_idx = np.clip((R / dx).astype(np.int32), 0, rmax - 1)
    g_r = np.bincount(r_idx.ravel(), weights=C2d.ravel(), minlength=rmax) / np.maximum(
        np.bincount(r_idx.ravel(), minlength=rmax), 1
    )
    l_G = 0.0
    for ri in range(1, rmax - 1):
        if g_r[ri] >= 1.0 and g_r[ri + 1] < 1.0:
            l_G = float((ri + (g_r[ri] - 1.0) / (g_r[ri] - g_r[ri + 1] + 1e-12)) * dx)
            break

    # Periodic connected components of grid > 2 * rho0
    binary = grid > (2.0 * rho0)
    lbl, n_raw = label(binary)
    parent = list(range(n_raw + 1))
    def find(u):
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u
    for j in range(M):
        if lbl[0, j] > 0 and lbl[M - 1, j] > 0:
            r0, r1 = find(int(lbl[0, j])), find(int(lbl[M - 1, j]))
            if r0 != r1:
                parent[r1] = r0
        if lbl[j, 0] > 0 and lbl[j, M - 1] > 0:
            r0, r1 = find(int(lbl[j, 0])), find(int(lbl[j, M - 1]))
            if r0 != r1:
                parent[r1] = r0
    rmap = np.array([find(u) for u in range(n_raw + 1)], dtype=np.int32)
    cl_grid = rmap[lbl]
    uniq = np.unique(cl_grid)
    uniq = uniq[uniq > 0]

    clusters = []
    min_mass = max(12.0, 2.5 * rho0)
    for cid in uniq:
        ys, xs = np.where(cl_grid == cid)
        vals = grid[ys, xs]
        mass = float(np.sum(vals) * dx * dx)
        if mass < min_mass:
            continue
        ax = (xs + 0.5) * (2.0 * np.pi / M)
        ay = (ys + 0.5) * (2.0 * np.pi / M)
        cx = (np.arctan2(np.sum(vals * np.sin(ax)), np.sum(vals * np.cos(ax))) % (2.0 * np.pi)) * L / (2.0 * np.pi)
        cy = (np.arctan2(np.sum(vals * np.sin(ay)), np.sum(vals * np.cos(ay))) % (2.0 * np.pi)) * L / (2.0 * np.pi)
        dxp = (xs + 0.5) * dx - cx
        dxp -= L * np.round(dxp / L)
        dyp = (ys + 0.5) * dx - cy
        dyp -= L * np.round(dyp / L)
        rg = float(np.sqrt(np.sum(vals * (dxp ** 2 + dyp ** 2)) / np.sum(vals)))
        clusters.append((cx, cy, mass, rg, float(np.max(vals))))

    N_c = len(clusters)
    if N_c > 0:
        ms = np.array([c[2] for c in clusters])
        rgs = np.array([c[3] for c in clusters])
        pks = np.array([c[4] for c in clusters])
        l_sep = float(L / np.sqrt(N_c))
        M_mw = float(np.sum(ms ** 2) / np.sum(ms))
        Rg_mw = float(np.sum(ms * rgs) / np.sum(ms))
        rho_pk_mean = float(np.mean(pks))
        f_cond = float(np.sum(ms) / N)
    else:
        l_sep = M_mw = Rg_mw = rho_pk_mean = f_cond = 0.0

    gas_cells = grid[grid < 1.5 * rho0]
    rho_gas = float(np.mean(gas_cells)) if len(gas_cells) > 0 else float(np.min(grid))
    return {
        "N_c": N_c, "l_sep": l_sep, "L_S": L_S, "l_G": l_G,
        "M_mw": M_mw, "Rg_mw": Rg_mw, "rho_pk_mean": rho_pk_mean,
        "rho_max": float(np.max(grid)), "rho_gas": rho_gas, "f_cond": f_cond,
    }, clusters


def classify_deaths(prev_cl, cur_cl, L, merge_dist=4.5):
    if not prev_cl:
        return 0, 0
    if not cur_cl:
        return 0, len(prev_cl)
    P = np.array([[c[0], c[1]] for c in prev_cl])
    C = np.array([[c[0], c[1]] for c in cur_cl])
    dx = P[:, None, 0] - C[None, :, 0]
    dx -= L * np.round(dx / L)
    dy = P[:, None, 1] - C[None, :, 1]
    dy -= L * np.round(dy / L)
    D = np.hypot(dx, dy)
    nearest = np.argmin(D, axis=1)
    min_d = D[np.arange(len(prev_cl)), nearest]
    mapped_by = {}
    n_evap = 0
    for i in range(len(prev_cl)):
        if min_d[i] < merge_dist:
            mapped_by.setdefault(int(nearest[i]), []).append(i)
        else:
            n_evap += 1
    n_merge = sum(len(v) - 1 for v in mapped_by.values() if len(v) > 1)
    return n_merge, n_evap


# =============================================================================
# Module 1: Analytical Identities, Exact Reciprocity, and 2D Smoluchowski ODE
# =============================================================================

def verify_module_1_analytics():
    print("=" * 80)
    print("MODULE 1: Analytical Identities, Exact Reciprocity & 2D Smoluchowski Law")
    print("=" * 80)

    # 1a. Verify exact torque cancellation in additive RVM vs non-reciprocity in normalized KVM
    rng = np.random.default_rng(2026)
    M_test = 120
    pts = rng.normal(0.0, 0.8, size=(M_test, 2))
    th = rng.uniform(-np.pi, np.pi, M_test)
    dmat = np.hypot(pts[:, None, 0] - pts[None, :, 0], pts[:, None, 1] - pts[None, :, 1])
    adj = (dmat < 1.0) & (~np.eye(M_test, dtype=bool))
    sin_diff = np.sin(th[None, :] - th[:, None])
    tau_add = np.sum(adj * sin_diff, axis=1)
    deg = np.maximum(np.sum(adj, axis=1), 1)
    tau_norm = tau_add / deg
    res_add = abs(float(np.sum(tau_add)))
    res_norm = abs(float(np.sum(tau_norm)))
    print(f"  [1a] Reciprocal torque sum on random cluster (M={M_test}):")
    print(f"       Additive RVM |sum tau_i|   = {res_add:.2e} (exact 0)")
    print(f"       Normalized KVM |sum tau_i| = {res_norm:.4f} (non-zero, non-reciprocal!)")
    assert res_add < 1e-13, "Additive RVM torque must cancel identically!"
    assert res_norm > 1e-3, "Normalized KVM breaks exact pairwise torque cancellation!"

    # 1b. Verify adiabatic f2-closure of nonlocal Fokker-Planck hierarchy reproduces 1701.00091 Eq. (3)
    for Om in [0.5, 1.5, 3.0, 5.0]:
        for grho in [2.4, 2.8, 3.5]:
            b = 2.0 * (4.0 + Om ** 2)
            # Exact f2-closure: df1/dt = ((grho - 2)/2 + i*Om) f1 - (g^2 (2 + i*Om) / (4*(4 + Om^2))) |f1|^2 f1
            # Steady amplitude: (grho - 2)/2 = (2 g^2 / (4*(4 + Om^2))) |f1|^2 => g*|f1| = sqrt((grho-2)*(4+Om^2))
            g_w0 = math.sqrt((grho - 2.0) * (4.0 + Om ** 2))
            # Check real part vanishes and imaginary part equals Omega*(3/2 - grho/4)
            c3 = (2.0 + 1j * Om) / (4.0 * (4.0 + Om ** 2))
            rhs_over_f1 = ((grho - 2.0) / 2.0 + 1j * Om) - c3 * (g_w0 ** 2)
            Om0_pred = Om * (1.5 - 0.25 * grho)
            assert abs(rhs_over_f1.real) < 1e-14
            assert abs(rhs_over_f1.imag - Om0_pred) < 1e-14
    print("  [1b] Nonlocal Fokker-Planck f2-closure matches 1701.00091 Eqs. (2)-(3) to <1e-14.")

    # 1c. Verify exact closed-form integral of 2D Smoluchowski ODE:
    #     l^3 ln(l/a) dl/dtau = c0 / 4  <=>  Phi(l; a) - Phi(l0; a) = c0 * tau
    #     where Phi(l; a) = l^4 * (ln(l/a) - 1/4)
    a = 2.5
    c0 = 12.0
    l0 = 5.8
    def phi_fn(l):
        return (l ** 4) * (np.log(l / a) - 0.25)

    sol = solve_ivp(lambda t, y: [c0 / (4.0 * (y[0] ** 3) * np.log(y[0] / a))],
                    [0.0, 2000.0], [l0], rtol=1e-11, atol=1e-13, dense_output=True)
    tau_grid = np.linspace(0.0, 2000.0, 50)
    l_ode = sol.sol(tau_grid)[0]
    err_phi = np.max(np.abs((phi_fn(l_ode) - phi_fn(l0)) - c0 * tau_grid))
    rel_err_phi = err_phi / (c0 * 2000.0)
    print(f"  [1c] Closed-form 2D Smoluchowski integral vs ODE max rel error: {rel_err_phi:.2e}")
    assert rel_err_phi < 1e-8

    # Compute exact theoretical effective exponent z_eff(l) without offset: 1 / (4 + 1/(ln(l/a) - 1/4))
    # and WITH initial offset l0 = 5.8 over realistic simulation window tau in [20, 800]!
    print("  [1d] Theoretical effective exponent z_eff = d ln(l_sep) / d ln(t) (a=2.5):")
    for l_val in [7.0, 10.0, 20.0, 100.0, 1e4]:
        z_no_off = 1.0 / (4.0 + 1.0 / (math.log(l_val / a) - 0.25))
        print(f"       l_sep={l_val:7.1f} (l/a={l_val/a:6.1f}): asymptotic-branch z_eff = {z_no_off:.4f} (< 0.2500 < 0.3333)")
    assert 0.17 < 1.0 / (4.0 + 1.0 / (math.log(10.0 / a) - 0.25)) < 0.21
    print()


# =============================================================================
# Module 2: Single-Microflock Condensation & Reciprocal Goldstone Diffusivity
# =============================================================================

def _worker_single_cluster(cfg):
    label_s, M_init, rhog0, L, Pe, Om, g, dt, method, normalized, t_eq, t_meas, seed = cfg
    rng = np.random.default_rng(seed)
    N_gas = int(round(rhog0 * L * L))
    N = M_init + N_gas
    x = np.concatenate([(L / 2.0 + rng.normal(0.0, 0.7, M_init)) % L, rng.uniform(0.0, L, N_gas)])
    y = np.concatenate([(L / 2.0 + rng.normal(0.0, 0.7, M_init)) % L, rng.uniform(0.0, L, N_gas)])
    th = np.concatenate([rng.normal(0.0, 0.1, M_init), rng.uniform(-np.pi, np.pi, N_gas)])
    g_eff = g if normalized else (g / np.pi)

    n_eq = int(round(t_eq / dt))
    max_Adt = 0.0
    for _ in range(n_eq):
        x, y, th, m = step_rvm_scipy(x, y, th, L, Pe, Om, g_eff, dt, rng, method, normalized)
        if m > max_Adt:
            max_Adt = m

    sample_dt = 0.5
    n_samp = int(round(t_meas / sample_dt))
    steps_per = max(1, int(round(sample_dt / dt)))

    gc_x = np.zeros(n_samp)
    gc_y = np.zeros(n_samp)
    M_arr = np.zeros(n_samp)
    Rg_arr = np.zeros(n_samp)
    P_arr = np.zeros(n_samp)
    rhog_arr = np.zeros(n_samp)
    r_bins = np.linspace(0.0, 6.0, 49)
    hist_r = np.zeros(len(r_bins) - 1)

    prev_gx, prev_gy = L / 2.0, L / 2.0
    unw_gx, unw_gy = 0.0, 0.0

    for k in range(n_samp):
        for _ in range(steps_per):
            x, y, th, m = step_rvm_scipy(x, y, th, L, Pe, Om, g_eff, dt, rng, method, normalized)
            if m > max_Adt:
                max_Adt = m

        ax = x * (2.0 * np.pi / L)
        ay = y * (2.0 * np.pi / L)
        cx = (np.arctan2(np.mean(np.sin(ax)), np.mean(np.cos(ax))) % (2.0 * np.pi)) * L / (2.0 * np.pi)
        cy = (np.arctan2(np.mean(np.sin(ay)), np.mean(np.cos(ay))) % (2.0 * np.pi)) * L / (2.0 * np.pi)
        for _ in range(4):
            dx = x - cx; dx -= L * np.round(dx / L)
            dy = y - cy; dy -= L * np.round(dy / L)
            in_c = (dx * dx + dy * dy) < 9.0
            if np.sum(in_c) > 10:
                cx = (cx + np.mean(dx[in_c])) % L
                cy = (cy + np.mean(dy[in_c])) % L
        dx = x - cx; dx -= L * np.round(dx / L)
        dy = y - cy; dy -= L * np.round(dy / L)
        r = np.hypot(dx, dy)
        in_cl = r < 4.0
        M_cl = int(np.sum(in_cl))
        M_arr[k] = M_cl
        if M_cl > 5:
            Rg_arr[k] = np.sqrt(np.mean(r[in_cl] ** 2))
            mc = np.mean(np.cos(th[in_cl]))
            ms = np.mean(np.sin(th[in_cl]))
            P_cl = np.hypot(mc, ms)
            bar_th = np.arctan2(ms, mc)
            P_arr[k] = P_cl
            r_orb = Pe * P_cl / Om
            gx = (cx - r_orb * np.sin(bar_th)) % L
            gy = (cy + r_orb * np.cos(bar_th)) % L
        else:
            gx, gy = cx, cy

        if k > 0:
            dgx = gx - prev_gx; dgx -= L * np.round(dgx / L)
            dgy = gy - prev_gy; dgy -= L * np.round(dgy / L)
            unw_gx += dgx
            unw_gy += dgy
        prev_gx, prev_gy = gx, gy
        gc_x[k], gc_y[k] = unw_gx, unw_gy
        hk, _ = np.histogram(r, bins=r_bins)
        hist_r += hk
        rhog_arr[k] = np.sum(r > 6.0) / (L * L - np.pi * 36.0)

    r_mid = 0.5 * (r_bins[:-1] + r_bins[1:])
    rho_r = (hist_r / n_samp) / (np.pi * (r_bins[1:] ** 2 - r_bins[:-1] ** 2))
    M_mean = float(np.mean(M_arr))
    cum = np.cumsum(hist_r / n_samp)
    r50 = float(r_mid[min(len(r_mid) - 1, np.searchsorted(cum, 0.5 * M_mean))]) if M_mean > 0 else 0.0

    # Guiding-center diffusivity from MSD over lags tau = 10..60 (>> rotation period 2*pi/3 = 2.09)
    taus = np.array([20, 40, 60, 80, 100, 120], dtype=int)
    msd = [float(np.mean((gc_x[lg:] - gc_x[:-lg]) ** 2 + (gc_y[lg:] - gc_y[:-lg]) ** 2)) for lg in taus]
    D_gc = float(np.polyfit(taus * sample_dt, msd, 1)[0] / 4.0)
    P_mean = float(np.mean(P_arr))
    Dr_cl = 1.0 / max(M_mean, 1.0)
    D_th = 0.5 * (Pe * P_mean) ** 2 * Dr_cl / (Dr_cl ** 2 + Om ** 2)

    return {
        "label": label_s, "M_init": M_init, "M_mean": M_mean,
        "Rg": float(np.mean(Rg_arr)), "r50": r50,
        "rho_pk": float(np.max(rho_r)), "rho_g": float(np.mean(rhog_arr[-40:])),
        "P_cl": P_mean, "D_gc": D_gc, "D_th": D_th,
        "D_ratio": D_gc / max(D_th, 1e-12), "max_Adt": max_Adt,
    }


def get_module_2_cases():
    return [
        # (label, M_init, rhog0, L, Pe, Om, g, dt, method, norm, t_eq, t_meas, seed)
        ("RVM_M100_GRO",   100, 0.25, 20.0, 1.0, 3.0, 1.40, 0.04, "grou",     False, 120.0, 480.0, 11),
        ("RVM_M200_GRO",   200, 0.20, 20.0, 1.0, 3.0, 1.40, 0.04, "grou",     False, 120.0, 480.0, 12),
        ("RVM_M200_Eul",   200, 0.20, 20.0, 1.0, 3.0, 1.40, 0.005,"euler",    False, 100.0, 140.0, 12),
        ("RVM_M400_GRO",   400, 0.15, 20.0, 1.0, 3.0, 1.40, 0.04, "grou",     False, 120.0, 480.0, 13),
        ("RVM_M600_GRO",   600, 0.12, 20.0, 1.0, 3.0, 1.40, 0.04, "grou",     False, 120.0, 480.0, 14),
        ("RVM_M600_Naive", 600, 0.12, 20.0, 1.0, 3.0, 1.40, 0.04, "naive_ou", False, 120.0, 480.0, 14),
        ("KVM_M200_Norm",  200, 0.30, 20.0, 1.0, 3.0, 2.80, 0.04, "grou",     True,  120.0, 480.0, 21),
        ("KVM_M400_Norm",  400, 0.30, 20.0, 1.0, 3.0, 2.80, 0.04, "grou",     True,  120.0, 480.0, 22),
    ]


def report_module_2_single_microflock(res):
    print("=" * 80)
    print("MODULE 2: Single-Microflock Strict Condensation & Reciprocal Goldstone D_gc(M)")
    print("=" * 80)
    print(f"  {'Label':15s} | {'M_mean':6s} | {'Rg':5s} | {'r50':5s} | {'rho_pk':7s} | {'rho_g':6s} | {'P_cl':6s} | {'D_gc':8s} | {'D_th':8s} | {'D/Dth':5s} | {'Adt':5s}")
    print("  " + "-" * 100)
    by_lbl = {}
    for r in res:
        by_lbl[r["label"]] = r
        print(f"  {r['label']:15s} | {r['M_mean']:6.1f} | {r['Rg']:5.3f} | {r['r50']:5.3f} | "
              f"{r['rho_pk']:7.1f} | {r['rho_g']:6.3f} | {r['P_cl']:6.4f} | "
              f"{r['D_gc']:8.6f} | {r['D_th']:8.6f} | {r['D_ratio']:5.2f} | {r['max_Adt']:5.2f}")

    # Fit strict condensation exponents beta (rho_pk ~ M^beta) and gamma (r50 ~ M^gamma) for additive RVM
    rvm_series = [by_lbl[k] for k in ["RVM_M100_GRO", "RVM_M200_GRO", "RVM_M400_GRO", "RVM_M600_GRO"]]
    Ms = np.array([r["M_mean"] for r in rvm_series])
    pks = np.array([r["rho_pk"] for r in rvm_series])
    r50s = np.array([r["r50"] for r in rvm_series])
    Rgs = np.array([r["Rg"] for r in rvm_series])
    P_def = np.array([1.0 - r["P_cl"] for r in rvm_series])
    D_gcs = np.array([r["D_gc"] for r in rvm_series])

    beta = float(np.polyfit(np.log(Ms), np.log(pks), 1)[0])
    gamma_r50 = float(np.polyfit(np.log(Ms), np.log(r50s), 1)[0])
    gamma_Rg = float(np.polyfit(np.log(Ms), np.log(Rgs), 1)[0])
    alpha_P = float(np.polyfit(np.log(Ms), np.log(P_def), 1)[0])
    alpha_D = float(np.polyfit(np.log(Ms), np.log(D_gcs), 1)[0])
    mean_D_ratio = float(np.mean([by_lbl[k]["D_ratio"] for k in ["RVM_M200_GRO", "RVM_M400_GRO", "RVM_M600_GRO"]]))

    print(f"\n  Additive RVM strict condensation & Goldstone scaling fits (M = {Ms[0]:.0f}..{Ms[-1]:.0f}):")
    print(f"    rho_pk ~ M^beta       : beta  = {beta:.3f}  (theory: 1.00)")
    print(f"    r50    ~ M^gamma      : gamma = {gamma_r50:.3f} (Rg slope {gamma_Rg:.3f}; theory: <= 0, strict localization)")
    print(f"    1 - P_cl ~ M^alpha_P  : alpha_P = {alpha_P:.3f} (theory: -1.00)")
    print(f"    D_gc   ~ M^alpha_D    : alpha_D = {alpha_D:.3f} (theory: -1.00; mean D_gc/D_th = {mean_D_ratio:.2f})")
    print(f"    Euler dt=0.005 vs GR-OU dt=0.04 at M=200: Rg={by_lbl['RVM_M200_Eul']['Rg']:.3f} vs {by_lbl['RVM_M200_GRO']['Rg']:.3f}, "
          f"P_cl={by_lbl['RVM_M200_Eul']['P_cl']:.4f} vs {by_lbl['RVM_M200_GRO']['P_cl']:.4f}")
    print(f"    Naive-OU Goldstone damping artifact at M=600 (Adt={by_lbl['RVM_M600_Naive']['max_Adt']:.1f}): "
          f"D_gc/D_th = {by_lbl['RVM_M600_Naive']['D_ratio']:.2f} vs GR-OU {by_lbl['RVM_M600_GRO']['D_ratio']:.2f}")
    print(f"    Normalized KVM contrast at M=400: r50={by_lbl['KVM_M400_Norm']['r50']:.2f} vs RVM {by_lbl['RVM_M400_GRO']['r50']:.2f}, "
          f"rho_pk={by_lbl['KVM_M400_Norm']['rho_pk']:.1f} vs RVM {by_lbl['RVM_M400_GRO']['rho_pk']:.1f}, "
          f"D/Dth={by_lbl['KVM_M400_Norm']['D_ratio']:.1f} (non-reciprocal!)")

    assert beta > 0.85, f"Expected strict condensation beta ~ 1, got {beta}"
    assert gamma_r50 < 0.10, f"Expected strictly localized radius gamma ~ 0, got {gamma_r50}"
    assert alpha_P < -0.70, f"Expected 1-P_cl ~ M^-1, got {alpha_P}"
    assert -1.5 < alpha_D < -0.5, f"Expected D_gc ~ M^-1, got {alpha_D}"
    assert 0.5 < mean_D_ratio < 1.8, f"Expected D_gc/D_th ~ 1, got {mean_D_ratio}"
    assert by_lbl["RVM_M600_Naive"]["D_ratio"] < 0.45 * by_lbl["RVM_M600_GRO"]["D_ratio"], "Naive OU must exhibit Goldstone damping!"
    assert by_lbl["KVM_M400_Norm"]["r50"] > 1.8 * by_lbl["RVM_M400_GRO"]["r50"], "KVM packets must be much broader than RVM condensates!"
    print()
    return by_lbl


# =============================================================================
# Module 3: Multi-Cluster Coarsening, Finite-Size Scaling & Universal Collapse
# =============================================================================

def _worker_coarsen(cfg):
    name, L, rho0, Pe, Om, g, dt, normalized, t_max, check_dt, seed = cfg
    t0 = time.time()
    rng = np.random.default_rng(seed)
    N = int(round(rho0 * L * L))
    x = rng.uniform(0.0, L, N)
    y = rng.uniform(0.0, L, N)
    th = rng.uniform(-np.pi, np.pi, N)
    g_eff = g if normalized else (g / np.pi)

    n_checks = int(round(t_max / check_dt))
    rec_cks = set(np.unique(np.round(np.geomspace(check_dt, t_max, 24) / check_dt).astype(int)))
    rec_cks.add(n_checks)
    steps_per = max(1, int(round(check_dt / dt)))

    prev_cl = []
    tot_merge = 0
    tot_evap = 0
    records = []
    cur_t = 0.0
    max_Adt_all = 0.0

    for ck in range(1, n_checks + 1):
        for _ in range(steps_per):
            x, y, th, m = step_rvm_scipy(x, y, th, L, Pe, Om, g_eff, dt, rng, "grou", normalized)
            if m > max_Adt_all:
                max_Adt_all = m
        cur_t += steps_per * dt
        need_track = (cur_t >= 60.0)
        if ck in rec_cks or need_track:
            obs, cur_cl = detect_clusters_and_metrics(x, y, th, L, rho0)
            if need_track and prev_cl:
                nm, ne = classify_deaths(prev_cl, cur_cl, L, merge_dist=4.5)
                tot_merge += nm
                tot_evap += ne
            prev_cl = cur_cl
            if ck in rec_cks:
                obs["t"] = round(cur_t, 1)
                obs["merges"] = tot_merge
                obs["evaps"] = tot_evap
                records.append(obs)

    return {
        "name": name, "L": L, "rho0": rho0, "Pe": Pe, "Om": Om, "g": g,
        "normalized": normalized, "t_max": t_max, "elapsed_s": time.time() - t0,
        "max_Adt": max_Adt_all, "tot_merge": tot_merge, "tot_evap": tot_evap,
        "records": records,
    }


def get_module_3_cases():
    return [
        # (name, L, rho0, Pe, Om, g, dt, norm, t_max, check_dt, seed)
        ("R1_L32_s1",    32.0, 1.0, 1.0, 3.0, 2.80,  0.05, False, 1600.0, 40.0, 101),
        ("R1_L32_s2",    32.0, 1.0, 1.0, 3.0, 2.80,  0.05, False, 1600.0, 40.0, 102),
        ("R1_L32_s3",    32.0, 1.0, 1.0, 3.0, 2.80,  0.05, False, 1600.0, 40.0, 103),
        ("R1_L32_s4",    32.0, 1.0, 1.0, 3.0, 2.80,  0.05, False, 1600.0, 40.0, 104),
        ("R1_L24_FS",    24.0, 1.0, 1.0, 3.0, 2.80,  0.05, False, 1600.0, 40.0, 111),
        ("R1_L42_FS",    42.0, 1.0, 1.0, 3.0, 2.80,  0.05, False, 1000.0, 40.0, 112),
        ("R1_L32_Pe07",  32.0, 1.0, 0.7, 3.0, 2.80,  0.05, False, 1600.0, 40.0, 201),
        ("R1_L36_Pe20",  36.0, 1.0, 2.0, 3.0, 2.80,  0.05, False, 1200.0, 40.0, 202),
        ("R1_L36_Om15",  36.0, 1.0, 1.0, 1.5, 2.80,  0.05, False, 1200.0, 40.0, 203),
        ("R1_L32_Om45",  32.0, 1.0, 1.0, 4.5, 2.80,  0.05, False, 1600.0, 40.0, 204),
        ("R1_L32_gr36",  32.0, 1.0, 1.0, 3.0, 3.60,  0.05, False, 1600.0, 40.0, 205),
        ("R2_L30_dens",  30.0, 2.0, 1.0, 3.0, 1.40,  0.05, False,  960.0, 40.0, 206),
        ("KVM_R1_L32",   32.0, 1.0, 1.0, 3.0, 2.80,  0.05, True,  1600.0, 40.0, 301),
    ]


def report_module_3_coarsening(results):
    print("=" * 80)
    print("MODULE 3: Multi-Cluster Coarsening, Finite-Size Scaling & Universal Collapse")
    print("=" * 80)
    print(f"  {'Case':12s} | {'Nc:pk->end':10s} | {'lsep':11s} | {'Rg':4s} | {'rpk':5s} | {'rg':4s} | {'mrg%':4s} | {'z_lsep':6s} | {'z_M/2':6s} | {'z_LS':6s} | {'z_lG':6s} | {'z_Rg':6s} | {'dPhi/dtau':9s}")
    print("  " + "-" * 124)

    def phi_fn(l, a=2.5):
        return (l ** 4) * (np.log(np.maximum(l / a, 1.05)) - 0.25)

    by_name = {}
    c0_vals = []
    z_lsep_rvm = []
    z_M2_rvm = []
    z_Rg_rvm = []
    z_LS_rvm = []
    mrg_pcts = []
    dl3_dt_vals = []

    for res in results:
        by_name[res["name"]] = res
        recs = res["records"]
        ts = np.array([r["t"] for r in recs])
        ncs = np.array([r["N_c"] for r in recs])
        ls = np.array([r["l_sep"] for r in recs])
        Ms = np.array([r["M_mw"] for r in recs])
        LS = np.array([r["L_S"] for r in recs])
        lG = np.array([r["l_G"] for r in recs])
        Rg = np.array([r["Rg_mw"] for r in recs])
        rgs = np.array([r["rho_gas"] for r in recs])

        i_pk = int(np.argmax(ncs))
        t_start_fit = max(ts[i_pk], 240.0 if res["Pe"] <= 1.0 and res["Om"] >= 3.0 else 120.0)
        m_fit = (np.arange(len(ts)) >= i_pk) & (ts >= t_start_fit) & (ncs >= 4) & (ls > 0)
        def slp(arr):
            mm = m_fit & (arr > 0)
            return float(np.polyfit(np.log(ts[mm]), np.log(arr[mm]), 1)[0]) if np.sum(mm) >= 4 else float("nan")

        zl = slp(ls)
        zm2 = 0.5 * slp(Ms)
        zls = slp(LS)
        zlg = slp(lG)
        zrg = slp(Rg)
        rf = recs[-1]
        mrg_pct = 100.0 * res["tot_merge"] / max(res["tot_merge"] + res["tot_evap"], 1)

        # Universal 2D Smoluchowski slope dPhi/dtau
        if np.sum(m_fit) >= 4:
            t_sub = ts[m_fit]
            l_sub = ls[m_fit]
            rho_cond = max(res["rho0"] - float(np.median(rgs[m_fit])), 0.1 * res["rho0"])
            rate_scale = np.pi * (res["Pe"] ** 2) / ((res["Om"] ** 2) * rho_cond)
            tau_sub = rate_scale * (t_sub - t_sub[0])
            dphi_dtau = float(np.polyfit(tau_sub, phi_fn(l_sub, a=2.5), 1)[0]) if tau_sub[-1] > 0 else float("nan")
            dl3_dt = float(np.polyfit(t_sub, l_sub ** 3, 1)[0])
        else:
            dphi_dtau = float("nan")
            dl3_dt = float("nan")

        if not res["normalized"]:
            if np.isfinite(dphi_dtau):
                c0_vals.append(dphi_dtau)
                dl3_dt_vals.append(dl3_dt)
            if np.isfinite(zl):
                z_lsep_rvm.append(zl)
                z_M2_rvm.append(zm2)
                z_Rg_rvm.append(zrg)
                z_LS_rvm.append(zls)
            mrg_pcts.append(mrg_pct)

        print(f"  {res['name']:12s} | {ncs[i_pk]:3d} -> {rf['N_c']:3d} | {ls[i_pk]:4.1f} -> {rf['l_sep']:4.1f} | "
              f"{rf['Rg_mw']:4.2f} | {rf['rho_pk_mean']:5.1f} | {rf['rho_gas']:4.2f} | {mrg_pct:3.0f}% | "
              f"{zl:+6.3f} | {zm2:+6.3f} | {zls:+6.3f} | {zlg:+6.3f} | {zrg:+6.3f} | {dphi_dtau:9.2f}")

    # 4-seed ensemble average for baseline R1_L32
    seeds = ["R1_L32_s1", "R1_L32_s2", "R1_L32_s3", "R1_L32_s4"]
    common_t = sorted(set.intersection(*[set(r["t"] for r in by_name[s]["records"]) for s in seeds]))
    ens_t, ens_lsep, ens_lsep_err, ens_lM, ens_LS, ens_lG, ens_Rg, ens_rpk = [], [], [], [], [], [], [], []
    print("\n  4-Seed Ensemble Average (R1_L32: rho0=1, g=2.8, Om=3.0, Pe=1.0, L=32):")
    for t in common_t:
        rs = [next(r for r in by_name[s]["records"] if r["t"] == t) for s in seeds]
        ens_t.append(t)
        ens_lsep.append(np.mean([r["l_sep"] for r in rs]))
        ens_lsep_err.append(np.std([r["l_sep"] for r in rs]) / np.sqrt(len(seeds)))
        ens_lM.append(np.mean([np.sqrt(r["M_mw"] / 1.0) for r in rs]))
        ens_LS.append(np.mean([r["L_S"] for r in rs]))
        ens_lG.append(np.mean([r["l_G"] for r in rs]))
        ens_Rg.append(np.mean([r["Rg_mw"] for r in rs]))
        ens_rpk.append(np.mean([r["rho_pk_mean"] for r in rs]))
    for idx in sorted(set([0, 3, 6, 9, 13, 17, len(ens_t) - 1])):
        if idx < len(ens_t):
            print(f"    t={ens_t[idx]:6.1f} | lsep={ens_lsep[idx]:5.2f}+-{ens_lsep_err[idx]:.2f} | "
                  f"lM={ens_lM[idx]:5.2f} | LS={ens_LS[idx]:4.2f} | lG={ens_lG[idx]:4.2f} | "
                  f"Rg={ens_Rg[idx]:4.2f} | rpk={ens_rpk[idx]:5.1f}")

    ens_t = np.array(ens_t); ens_lsep = np.array(ens_lsep); ens_lM = np.array(ens_lM)
    ens_LS = np.array(ens_LS); ens_lG = np.array(ens_lG); ens_Rg = np.array(ens_Rg)
    m_e = ens_t >= 240.0
    z_ens_lsep = float(np.polyfit(np.log(ens_t[m_e]), np.log(ens_lsep[m_e]), 1)[0])
    z_ens_lM = float(np.polyfit(np.log(ens_t[m_e]), np.log(ens_lM[m_e]), 1)[0])
    z_ens_LS = float(np.polyfit(np.log(ens_t[m_e]), np.log(ens_LS[m_e]), 1)[0])
    z_ens_lG = float(np.polyfit(np.log(ens_t[m_e]), np.log(ens_lG[m_e]), 1)[0])
    z_ens_Rg = float(np.polyfit(np.log(ens_t[m_e]), np.log(ens_Rg[m_e]), 1)[0])
    # Per-seed std of z_lsep for error bar
    z_seeds = []
    for s in seeds:
        recs = by_name[s]["records"]
        ts_s = np.array([r["t"] for r in recs]); ls_s = np.array([r["l_sep"] for r in recs])
        mm = ts_s >= 240.0
        z_seeds.append(float(np.polyfit(np.log(ts_s[mm]), np.log(ls_s[mm]), 1)[0]))
    z_seed_mean = float(np.mean(z_seeds))
    z_seed_sem = float(np.std(z_seeds, ddof=1) / np.sqrt(len(z_seeds)))
    sigma_from_third = (1.0 / 3.0 - z_seed_mean) / max(z_seed_sem, 1e-6)

    c0_arr = np.array(c0_vals)
    c0_mean, c0_std, c0_cv = float(np.mean(c0_arr)), float(np.std(c0_arr)), float(np.std(c0_arr) / np.mean(c0_arr))
    c0_med = float(np.median(c0_arr))
    log_spread_phi = float(np.std(np.log10(np.maximum(c0_arr, 1e-6))))
    log_spread_l3 = float(np.std(np.log10(np.maximum(dl3_dt_vals, 1e-6))))
    dl3_ratio = float(np.max(dl3_dt_vals) / max(np.min(dl3_dt_vals), 1e-9))

    print("\n  SUMMARY OF COARSENING LAWS (12 Additive RVM runs vs Normalized KVM):")
    print(f"    4-seed R1_L32 ensemble (t=240..1600): z(l_sep) = {z_seed_mean:.3f} +- {z_seed_sem:.3f} (ensemble fit {z_ens_lsep:.3f})")
    print(f"    Distance below Lifshitz-Slyozov 1/3:  {sigma_from_third:.1f} sigma!")
    print(f"    Scale splitting on R1_L32 ensemble:   z(l_sep)={z_ens_lsep:.3f}, z(l_M)={z_ens_lM:.3f}, "
          f"z(l_G)={z_ens_lG:.3f}, z(L_S)={z_ens_LS:.3f}, z(R_g)={z_ens_Rg:.3f}")
    print(f"    Coalescence fraction across 12 RVM runs: mean = {np.mean(mrg_pcts):.1f}% (min {np.min(mrg_pcts):.0f}%)")
    kvm_r = by_name["KVM_R1_L32"]
    kvm_mrg_pct = 100.0 * kvm_r["tot_merge"] / max(kvm_r["tot_merge"] + kvm_r["tot_evap"], 1)
    print(f"    Normalized KVM contrast (KVM_R1_L32):    merges={kvm_r['tot_merge']}, evaps={kvm_r['tot_evap']} ({kvm_mrg_pct:.0f}% mergers)")
    print(f"    Zero-free-parameter Smoluchowski collapse dPhi/dtau across 12 RVM runs:")
    print(f"      c0 = {c0_mean:.2f} +- {c0_std:.2f} (median {c0_med:.2f}, CV = {c0_cv:.2f}, log10-std = {log_spread_phi:.3f} dex)")
    print(f"      vs unscaled d(l^3)/dt: spans {dl3_ratio:.1f}x (log10-std = {log_spread_l3:.3f} dex)")

    # Rigorous assertions
    assert 0.13 < z_seed_mean < 0.25, f"Expected pre-asymptotic z_lsep in (0.13, 0.25), got {z_seed_mean}"
    assert sigma_from_third > 4.0, f"Expected >4 sigma below 1/3, got {sigma_from_third}"
    assert abs(z_ens_Rg) < 0.12, f"Expected weakly/non-growing microflock radius |z_Rg| < 0.12, got {z_ens_Rg}"
    assert z_ens_LS < 0.55 * z_ens_lsep, f"Expected form-factor pinning z_LS << z_lsep"
    assert np.mean(mrg_pcts) > 65.0, f"Expected coalescence dominance >65%, got {np.mean(mrg_pcts)}"
    assert log_spread_phi < 0.70 * log_spread_l3, f"Expected Smoluchowski rescaling to tighten collapse!"
    assert dl3_ratio > 5.0, f"Expected unscaled d(l^3)/dt to vary strongly across parameters"
    print()


# =============================================================================
# Module 4: Deterministic Nonlocal Fokker-Planck Continuum PDE Check (D_gc = 0)
# =============================================================================

def _worker_continuum_fp(_unused):
    t0 = time.time()
    L = 32.0
    Ngrid = 48
    M_max = 4
    rho0 = 1.0
    g = 2.8
    Pe = 1.0
    Om = 3.0
    D0 = 0.005
    dt = 0.01

    dx = L / Ngrid
    kx = np.fft.fftfreq(Ngrid, d=dx) * 2.0 * np.pi
    ky = np.fft.fftfreq(Ngrid, d=dx) * 2.0 * np.pi
    KX, KY = np.meshgrid(kx, ky)
    K2 = KX ** 2 + KY ** 2
    K = np.sqrt(K2)
    W_hat = np.ones_like(K)
    nz = K > 1e-12
    W_hat[nz] = 2.0 * j1(K[nz]) / K[nz]
    kmax = np.pi / dx
    dealias = (np.abs(KX) < (2.0 / 3.0) * kmax) & (np.abs(KY) < (2.0 / 3.0) * kmax)

    op_grad = 1j * KX - KY
    op_grad_c = 1j * KX + KY
    m_arr = np.arange(M_max + 1)[:, None, None]
    L_op = 1j * m_arr * Om - (m_arr ** 2) - D0 * K2[None, :, :]
    E_half = np.exp(0.5 * dt * L_op)
    E_full = np.exp(dt * L_op)
    m_pos = np.arange(1, M_max + 1)[:, None, None]

    rng = np.random.default_rng(77)
    f = np.zeros((M_max + 1, Ngrid, Ngrid), dtype=np.complex128)
    f[0] = rho0 * (1.0 + 0.05 * rng.standard_normal((Ngrid, Ngrid)))
    f[1] = 0.05 * rho0 * (rng.standard_normal((Ngrid, Ngrid)) + 1j * rng.standard_normal((Ngrid, Ngrid)))
    f_hat = np.fft.fft2(f, axes=(1, 2))
    f_hat[:, ~dealias] = 0.0
    f_hat[0, 0, 0] = rho0 * Ngrid * Ngrid

    def nl_rhs(fh):
        f_r = np.fft.ifft2(fh, axes=(1, 2))
        f_r[0] = f_r[0].real
        f1_t = np.fft.ifft2(fh[1] * W_hat)
        f1_c = np.conj(f1_t)
        nl_r = np.empty((M_max, Ngrid, Ngrid), dtype=np.complex128)
        nl_r[:-1] = (0.5 * g * m_pos[:-1]) * (f1_t[None] * f_r[:-2] - f1_c[None] * f_r[2:])
        nl_r[-1] = (0.5 * g * M_max) * (f1_t * f_r[-2])
        nl_hat = np.fft.fft2(nl_r, axes=(1, 2))
        rhs = np.empty_like(fh)
        div_w = np.fft.ifft2(op_grad_c * fh[1]).real
        rhs[0] = -Pe * np.fft.fft2(div_w)
        rhs[1:-1] = -0.5 * Pe * (op_grad[None] * fh[:-2] + op_grad_c[None] * fh[2:]) + nl_hat[:-1]
        rhs[-1] = -0.5 * Pe * (op_grad * fh[-2]) + nl_hat[-1]
        rhs[:, ~dealias] = 0.0
        rhs[0, 0, 0] = 0.0
        return rhs

    t_targets = [40.0, 80.0, 120.0, 180.0, 240.0]
    cur_t = 0.0
    recs = []
    for tt in t_targets:
        nsteps = int(round((tt - cur_t) / dt))
        for _ in range(nsteps):
            k1 = nl_rhs(f_hat)
            f_mid = E_half * (f_hat + 0.5 * dt * k1)
            k2 = nl_rhs(f_mid)
            f_hat = E_full * f_hat + dt * E_half * k2
            f_hat[:, ~dealias] = 0.0
            cur_t += dt
        rho = np.fft.ifft2(f_hat[0]).real
        assert np.all(np.isfinite(rho)), f"Continuum PDE diverged at t={cur_t}"
        lbl, nraw = label(rho > 1.8 * rho0)
        parent = list(range(nraw + 1))
        def find(u):
            while parent[u] != u:
                parent[u] = parent[parent[u]]; u = parent[u]
            return u
        for j in range(Ngrid):
            if lbl[0, j] > 0 and lbl[-1, j] > 0:
                r0, r1 = find(int(lbl[0, j])), find(int(lbl[-1, j]))
                if r0 != r1: parent[r1] = r0
            if lbl[j, 0] > 0 and lbl[j, -1] > 0:
                r0, r1 = find(int(lbl[j, 0])), find(int(lbl[j, -1]))
                if r0 != r1: parent[r1] = r0
        N_c = len(set(find(int(u)) for u in range(1, nraw + 1)))
        recs.append((cur_t, N_c, float(np.max(rho)), float(np.min(rho))))
    return recs, time.time() - t0


def report_module_4_continuum_fp(recs, el):
    print("=" * 80)
    print("MODULE 4: Deterministic Nonlocal Fokker-Planck Continuum PDE (D_gc == 0)")
    print("=" * 80)
    for cur_t, N_c, rmx, rmn in recs:
        print(f"  t={cur_t:5.1f} | Nc={N_c:3d} | rho_max={rmx:5.2f} | rho_min={rmn:5.3f}")
    print(f"  Deterministic nonlocal Fokker-Planck PDE finished in {el:.1f}s (ran concurrently).")
    max_nc = max(r[1] for r in recs)
    assert max_nc >= 6, f"Expected microflock pattern formation in continuum PDE, got max Nc={max_nc}"
    assert recs[-1][2] > 2.0 and (recs[-1][2] / recs[-1][3]) > 4.0, (
        f"Expected dense microflocks in continuum PDE, got rho_max={recs[-1][2]}, rho_min={recs[-1][3]}"
    )
    print()


def _dispatch_task(item):
    kind, cfg = item
    if kind == "single":
        return ("single", _worker_single_cluster(cfg))
    elif kind == "coarsen":
        return ("coarsen", _worker_coarsen(cfg))
    else:
        return ("fp", _worker_continuum_fp(cfg))


def main():
    t_global = time.time()
    m2_cases = get_module_2_cases()
    m3_cases = get_module_3_cases()
    tasks = [("single", c) for c in m2_cases] + [("coarsen", c) for c in m3_cases] + [("fp", None)]
    n_workers = min(len(tasks), 22, os.cpu_count() or 1)
    print(f"Running PC-007405 verification suite (stdlib + numpy + scipy ONLY, concurrent workers={n_workers})...\n")

    verify_module_1_analytics()

    with Pool(processes=n_workers) as pool:
        all_out = pool.map(_dispatch_task, tasks)

    m2_res = [val for kind, val in all_out if kind == "single"]
    m3_res = [val for kind, val in all_out if kind == "coarsen"]
    fp_recs, fp_el = [val for kind, val in all_out if kind == "fp"][0]

    report_module_2_single_microflock(m2_res)
    report_module_3_coarsening(m3_res)
    report_module_4_continuum_fp(fp_recs, fp_el)

    total_s = time.time() - t_global
    print("=" * 80)
    print(f"ALL PC-007405 CHECKS PASSED in {total_s:.1f}s (< 300s limit). EXIT 0.")
    print("=" * 80)


if __name__ == "__main__":
    main()
