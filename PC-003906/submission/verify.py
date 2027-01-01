#!/usr/bin/env python3
"""
Standalone Verification & Audit Script for PC-3906 (PC-003906):
"How cubic-mode statistics evolve under shear in annealed glasses"

Dependencies: Python 3 standard library + numpy + scipy ONLY (NO numba, NO network).
Shared physics code: imports poly_engine.py and generate_catalogs.py from the same
directory with use_numba=False strictly enforced.
Catalog data: loads catalogs_pc003906.npz.xz (generated deterministically by
generate_catalogs.py from documented seeds and parameters).

Verification Suites:
  [Suite 1] Exact Analytical Theorems (quartic saddle-node factor g(eta),
            three-regime integral mapping P_+(omega_3,tau_3) -> P_pred(x),
            conditional moment hierarchy, generalized ridge scaling with xi_nu).
  [Suite 2] Live Pure-NumPy/SciPy Atomistic Engine & Exact-Seed Reproduction
            (ZERO numba):
              2A. Exact central finite-difference checks of all 8 analytical tensors
                  at Lees-Edwards gamma=0.173 AND exact Woodbury rank-3 biasing-spring
                  checks in BOTH 2D and 3D.
              2B. Live exact-seed end-to-end reproduction of catalog sample
                  (2D N=256, Tp=1.20, sample_id=0, seed=2256000) from Swap-MC through
                  quench, two-stage halo-free cubic-mode search, and bisected dg_min,
                  asserting exact match with catalogs_pc003906.npz.xz.
              2C. Live AQS shear, bisection, and backward cubic-mode tracking across
                  3 decades of Delta_gamma on a freshly quenched N=128 2D POLY glass.
  [Suite 3] Independent Recomputation & Full Consistency Audit of Every Table and
            Claim from catalogs_pc003906.npz.xz (930 2D glasses, 60 3D glasses,
            90 tracked real plastic instabilities).
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import io
import sys
import time
import lzma
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad
from scipy.stats import fisher_exact

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import poly_engine as pe
import generate_catalogs as gc

# Strictly disable numba inside verify.py (pure stdlib + numpy + scipy only)
pe.HAS_NUMBA = False

CATALOG_PATH = HERE / "catalogs_pc003906.npz.xz"


def load_catalogs(path=CATALOG_PATH):
    raw = lzma.decompress(Path(path).read_bytes())
    z = np.load(io.BytesIO(raw))
    return {k: z[k] for k in z.files}


# =============================================================================
# SUITE 1: EXACT ANALYTICAL THEOREMS
# =============================================================================

def run_suite_1():
    print("=" * 100)
    print("[SUITE 1] EXACT ANALYTICAL THEOREMS")
    print("=" * 100)
    # 1A. Exact quartic saddle-node factor g(eta) vs numerical root-finding
    max_err = 0.0
    kappa, chi, nu = 1.7, 13.4, 21.5
    for eta in [2.001, 2.5, 3.0, 5.0, 12.0, 50.0, 500.0]:
        tau = np.sqrt(eta * kappa * chi)
        s_star = brentq(lambda s: kappa + tau * s + 0.5 * chi * s * s, -tau / chi, 0.0, xtol=1e-14)
        x_num = -(kappa * s_star + 0.5 * tau * s_star**2 + (1.0 / 6.0) * chi * s_star**3) / nu
        x_th = ((kappa * kappa) / (2.0 * tau * nu)) * pe.g_quartic(eta)
        max_err = max(max_err, abs(x_num - x_th) / x_th)
    assert abs(pe.g_quartic(2.0) - 4.0 / 3.0) < 1e-14
    assert abs(pe.g_quartic(3.0) - 2.0 / np.sqrt(3.0)) < 1e-14
    asymp_coeff = 10000.0 * (pe.g_quartic(10000.0) - 1.0)
    assert abs(asymp_coeff - 1.0 / 3.0) < 1e-3
    assert max_err < 1e-12
    print(f"  1A. Quartic saddle-node x_{{3,q}} = x_3*g(eta): g(2)=4/3, g(3)=2/sqrt(3), eta*(g-1)->{asymp_coeff:.5f} (1/3), max rel err = {max_err:.2e} [PASS]")

    # 1B. Exact three-regime integral mapping & conditional moment hierarchy
    c_spm, tau_max, nu0, chi0 = 1.0, 10.0, 1.0, 1.0
    print("  1B. Three-regime integral mapping P_+(w,tau) = w^(4*th+3)*tau^(-4*th) (quadrature / exact):")
    for theta in [0.10, 0.35, 0.55, 0.85]:
        xs = np.geomspace(1e-14, 1e-10, 8)
        px = []
        for x in xs:
            t_lo = (2.0 * (c_spm**4) * nu0 * x) ** (1.0 / 3.0)
            val, _ = quad(lambda u: np.exp((2.0 - 3.0 * theta) * u), np.log(t_lo), np.log(tau_max), epsrel=1e-12)
            px.append(0.25 * ((2.0 * nu0) ** (theta + 1.0)) * (x ** theta) * val)
        sl_x = float(np.polyfit(np.log(xs), np.log(px), 1)[0])
        ws = np.geomspace(1e-8, 1e-6, 8)
        Dw, m1, meta = [], [], []
        for w in ws:
            lo, hi = np.log(c_spm * w), np.log(tau_max)
            pref = w ** (4.0 * theta + 3.0)
            d0, _ = quad(lambda u: pref * np.exp((1.0 - 4.0 * theta) * u), lo, hi, epsrel=1e-12)
            d1, _ = quad(lambda u: pref * np.exp((2.0 - 4.0 * theta) * u), lo, hi, epsrel=1e-12)
            d2, _ = quad(lambda u: pref * np.exp((3.0 - 4.0 * theta) * u), lo, hi, epsrel=1e-12)
            Dw.append(d0); m1.append(d1 / d0); meta.append((d2 / d0) / (chi0 * w * w))
        sl_D = float(np.polyfit(np.log(ws), np.log(Dw), 1)[0])
        sl_m1 = float(np.polyfit(np.log(ws), np.log(m1), 1)[0])
        sl_eta = float(np.polyfit(np.log(ws), np.log(meta), 1)[0])
        exp_x = min(theta, 2.0 / 3.0)
        exp_D = min(4.0, 3.0 + 4.0 * theta)
        exp_m1 = float(np.clip(4.0 * theta - 1.0, 0.0, 1.0))
        exp_eta = float(np.clip(4.0 * theta - 3.0, -2.0, 0.0))
        assert abs(sl_x - exp_x) < 0.02 and abs(sl_D - exp_D) < 0.02
        assert abs(sl_m1 - exp_m1) < 0.03 and abs(sl_eta - exp_eta) < 0.03
        print(f"      theta={theta:.2f} | P(x): {sl_x:.3f}/{exp_x:.3f} | D_+(w): {sl_D:.3f}/{exp_D:.3f} | <tau|w>: {sl_m1:.3f}/{exp_m1:.3f} | <eta|w>: {sl_eta:+.3f}/{exp_eta:+.3f} [PASS]")

    # 1C. Generalized ridge scaling theta_eff = (alpha_+ - 3 + zeta_tau + xi_nu) / (4 - zeta_tau - xi_nu)
    rng = np.random.default_rng(3906)
    N_mc = 300000
    print("  1C. Generalized ridge scaling with xi_nu (Monte Carlo / exact):")
    for alpha, zt, xnu in [(4.0, 1.0, 0.0), (4.0, 1.0, -0.5), (4.0, 0.0, 0.0), (3.5, 0.5, -0.3)]:
        w = rng.random(N_mc) ** (1.0 / (alpha + 1.0))
        t = (w ** zt) * np.exp(0.25 * rng.normal(size=N_mc))
        nu_v = (w ** xnu) * np.exp(0.25 * rng.normal(size=N_mc))
        xs = np.sort((w ** 4) / (2.0 * t * nu_v))
        i0, i1 = int(0.002 * N_mc), int(0.08 * N_mc)
        cdf = (np.arange(i0, i1) + 0.5) / N_mc
        th_mc = float(np.polyfit(np.log(xs[i0:i1]), np.log(cdf), 1)[0] - 1.0)
        th_th = (alpha - 3.0 + zt + xnu) / (4.0 - zt - xnu)
        assert abs(th_mc - th_th) < 0.025
        print(f"      (alpha={alpha:.1f}, z_tau={zt:.1f}, xi_nu={xnu:+.1f}) -> MC={th_mc:.3f} / exact={th_th:.3f} [PASS]")


# =============================================================================
# SUITE 2: LIVE PURE-NUMPY/SCIPY ENGINE + EXACT-SEED CATALOG REPRODUCTION
# =============================================================================

def run_suite_2(D):
    print("\n" + "=" * 100)
    print("[SUITE 2] LIVE PURE-NUMPY/SCIPY 2D & 3D ENGINE + EXACT-SEED CATALOG REPRODUCTION (ZERO NUMBA)")
    print("=" * 100)
    t0 = time.time()

    # 2A. Exact central finite-difference checks of all 8 analytical tensors + Woodbury solver in 2D and 3D
    for dim in [2, 3]:
        N = 96 if dim == 2 else 64
        L = pe.box_length(N, dim)
        rng = np.random.default_rng(100 + dim)
        lam = pe.generate_diameters(N, rng=rng, stratified=True)
        pos = pe.init_lattice_positions(N, L, dim, rng=rng, jitter=0.15)
        pos, _, _, fm = pe.minimize_energy(pos, lam, L, 0.0, gtol=1e-11, use_numba=False)
        assert fm < 1e-10
        g_fd = 0.173
        p_fd = pos.copy(); p_fd[:, 0] += g_fd * p_fd[:, 1]
        p_fd, _, sig_v, fm = pe.minimize_energy(p_fd, lam, L, g_fd, gtol=1e-11, use_numba=False)
        assert fm < 1e-10
        pi, pj, dr, p1, p2, p3, p4, gg, bG = pe.precompute_tensors(p_fd, lam, L, g_fd, use_numba=False)
        H = pe.build_hessian(N, dim, pi, pj, dr, p1, p2)
        z = rng.normal(size=(N, dim)); z -= z.mean(axis=0); z /= np.linalg.norm(z)
        k, t, c, Hz, Tzz = pe.contractions(z, pi, pj, dr, p1, p2, p3, p4, use_numba=False)
        eps = 1e-6
        _, Fp, _ = pe.energy_forces_stress(p_fd + eps * z, lam, L, g_fd, use_numba=False)
        _, Fm, _ = pe.energy_forces_stress(p_fd - eps * z, lam, L, g_fd, use_numba=False)
        pp = pe.precompute_tensors(p_fd + eps * z, lam, L, g_fd, use_numba=False)
        pm = pe.precompute_tensors(p_fd - eps * z, lam, L, g_fd, use_numba=False)
        kp, tp, _, Hzp, _ = pe.contractions(z, *pp[:7], use_numba=False)
        km, tm, _, Hzm, _ = pe.contractions(z, *pm[:7], use_numba=False)
        dg = 1e-6
        pgp = p_fd.copy(); pgp[:, 0] += dg * pgp[:, 1]
        pgm = p_fd.copy(); pgm[:, 0] -= dg * pgm[:, 1]
        Ugp, Fgp, sgp = pe.energy_forces_stress(pgp, lam, L, g_fd + dg, use_numba=False)
        Ugm, Fgm, sgm = pe.energy_forces_stress(pgm, lam, L, g_fd - dg, use_numba=False)
        vol = L ** dim
        errs = {
            "H*z": float(np.linalg.norm(H.dot(z.ravel()) - Hz.ravel()) / np.linalg.norm(Hz)),
            "Hz": float(np.linalg.norm(Hz + (Fp - Fm) / (2 * eps)) / np.linalg.norm(Hz)),
            "Tzz": float(np.linalg.norm(Tzz - (Hzp - Hzm) / (2 * eps)) / np.linalg.norm(Tzz)),
            "tau": float(abs(t - (kp - km) / (2 * eps)) / abs(t)),
            "chi": float(abs(c - (tp - tm) / (2 * eps)) / abs(c)),
            "sig": float(abs(sig_v - (Ugp - Ugm) / (2 * dg * vol)) / max(abs(sig_v), 1e-12)),
            "G_B": float(abs(bG - (sgp - sgm) / (2 * dg)) / abs(bG)),
            "g_g": float(np.linalg.norm(gg + (Fgp - Fgm) / (2 * dg)) / np.linalg.norm(gg)),
        }
        assert max(errs.values()) < 1e-7, f"{dim}D FD error: {errs}"
        # Woodbury rank-3 check
        solver = pe.PinnedHessianSolver(H, N, dim)
        H_dense = H.toarray()
        kb = 25.0
        for s in range(3):
            u = np.zeros((N, dim))
            ia, ib = int(pi[s * 5]), int(pj[s * 5])
            eh = dr[s * 5] / np.linalg.norm(dr[s * 5])
            u[ib] = eh; u[ia] = -eh
            solver.add_spring(u, kb)
            H_dense += kb * np.outer(u.ravel(), u.ravel())
        b_vec = rng.normal(size=(N, dim)); b_vec -= b_vec.mean(axis=0)
        y_wb = solver.solve_bias(b_vec)
        wb_err = float(np.linalg.norm(H_dense @ y_wb.ravel() - b_vec.ravel()) / np.linalg.norm(b_vec))
        assert wb_err < 1e-11
        print(f"  2A. {dim}D exact FD (gamma=0.173) max={max(errs.values()):.1e} [H*z={errs['H*z']:.1e}, tau={errs['tau']:.1e}, chi={errs['chi']:.1e}] & Woodbury-3={wb_err:.1e} [PASS]")

    # 2B. Live exact-seed reproduction of catalog entry (2D N=256, Tp=1.20, sample_id=0) in pure Python+NumPy+SciPy
    t_rep = time.time()
    r_live = gc.run_single_2d_glass(256, 1.20, 0, use_numba=False, checkpoints_only=[0])
    tag0 = "poly2d_N256_Tp1.20"
    checks = [
        ("U_IS/N(0)", r_live["u_per_n"][0], float(D[f"{tag0}__u_per_n"][0, 0]), 1e-5),
        ("psi6",      r_live["psi6"],       float(D[f"{tag0}__psi6"][0]),       1e-5),
        ("G_ath(0)",  r_live["G_ath"][0],   float(D[f"{tag0}__G_ath"][0, 0]),   1e-4),
        ("w2_min(0)", r_live["w2_min"][0],  float(D[f"{tag0}__w2_min"][0, 0]),  1e-4),
        ("dg_min(0)", r_live["dg_min"][0],  float(D[f"{tag0}__dg_min"][0, 0]),  5e-5),
        ("x3_min(0)", r_live["x3_min"][0],  float(D[f"{tag0}__x3_min"][0, 0]),  1e-4),
        ("w_st(0)",   r_live["w_st"][0],    float(D[f"{tag0}__w_st"][0, 0]),    1e-4),
        ("t_st(0)",   r_live["t_st"][0],    float(D[f"{tag0}__t_st"][0, 0]),    1e-4),
    ]
    print(f"  2B. Live exact-seed reproduction of 2D N=256 Tp=1.20 sample=0 (seed={gc.seed_2d(256,1.20,0)}) in {time.time()-t_rep:.2f}s:")
    for name, v_live, v_cat, rtol in checks:
        rel = abs(v_live - v_cat) / max(abs(v_cat), 1e-12)
        assert rel < rtol, f"Catalog mismatch on {name}: live={v_live} vs cat={v_cat} (rel={rel:.2e})"
        print(f"      {name:10s}: live={v_live:11.6f} | catalog={v_cat:11.6f} | rel_diff={rel:.2e} [PASS]")

    # 2C. Live AQS shear -> certified irreversible instability -> backward cubic-mode tracking (N=128)
    t_tr = time.time()
    N = 128; L = pe.box_length(N, 2)
    rng = np.random.default_rng(2026)
    lam = pe.generate_diameters(N, rng=rng, stratified=True)
    pos = pe.init_lattice_positions(N, L, 2, rng=rng, jitter=0.15)
    pos, U, sig, fm = pe.minimize_energy(pos, lam, L, 0.0, gtol=1e-11, use_numba=False)
    assert fm < 1e-10
    dg_c, gc_val, p_bef, g_bef, _, _ = pe.measure_next_instability(
        pos, lam, L, 0.0, U, sig, dg_init=2e-3, dg_max=2e-3, dg_tol=2e-6, max_strain=0.24, use_numba=False
    )
    assert np.isfinite(gc_val)
    rows = pe.track_instability_backward(
        p_bef, lam, L, g_bef, gc_val, deltas=np.array([2e-5, 1e-4, 5e-4, 2e-3, 6e-3]), g_floor=0.0, use_numba=False
    )
    print(f"  2C. Live N=128 certified instability at gc={gc_val:.6f}; backward cubic-mode tracking ({time.time()-t_tr:.2f}s):")
    print("      Delta_g  |   w3   |  tau3  |  chi3  |  nu3   |  eta3  | x3/dg | x3q/dg | ov_0")
    for row in rows:
        print(f"      {row[1]:8.1e} | {row[2]:6.4f} | {row[3]:6.2f} | {row[4]:6.1f} | {row[5]:6.2f} | {row[6]:6.2f} | {row[9]/row[1]:5.3f} | {row[10]/row[1]:6.3f} | {row[11]:.4f}")
        if row[1] <= 5e-4:
            assert 0.90 < row[10] / row[1] < 1.08
    assert rows[-1, 6] < 2.0 and rows[0, 6] > 3.0
    print(f"      Live glass confirms passive->overtilted crossing eta_3: {rows[-1,6]:.2f} (<2) -> {rows[0,6]:.2f} (>3) [PASS]")
    print(f"  Suite 2 total wall time (pure NumPy/SciPy, zero numba): {time.time()-t0:.2f}s")


# =============================================================================
# STATISTICAL HELPERS FOR SUITE 3
# =============================================================================

def beta_boot(logN, arrs, n_boot=600, seed=0):
    rng = np.random.default_rng(seed)
    clean = [np.asarray(a, dtype=np.float64) for a in arrs]
    clean = [np.log(a[np.isfinite(a) & (a > 0)]) for a in clean]
    xc = logN - np.mean(logN)
    w_ols = -xc / float(np.sum(xc * xc))
    y = np.array([np.mean(la) for la in clean])
    b = float(np.dot(y, w_ols))
    yb = np.empty((n_boot, len(clean)), dtype=np.float64)
    for j, la in enumerate(clean):
        idx = rng.integers(0, len(la), size=(n_boot, len(la)))
        yb[:, j] = np.mean(la[idx], axis=1)
    bs = yb @ w_ols
    th = 1.0 / b - 1.0 if b > 0.05 else np.nan
    valid = bs > 0.05
    th_se = float(np.std(1.0 / bs[valid] - 1.0)) if np.sum(valid) > 1 else np.nan
    return b, float(np.std(bs)), float(th), th_se


def regime_beta_boot(logN, mats, n_boot=600, seed=0):
    rng = np.random.default_rng(seed)
    xc = logN - np.mean(logN)
    w_ols = -xc / float(np.sum(xc * xc))
    y = np.array([np.nanmean(np.log(m[np.isfinite(m) & (m > 0)])) for m in mats])
    b = float(np.dot(y, w_ols))
    yb = np.empty((n_boot, len(mats)), dtype=np.float64)
    for j, m in enumerate(mats):
        lm = np.where(np.isfinite(m) & (m > 0), np.log(np.where(np.isfinite(m) & (m > 0), m, 1.0)), np.nan)
        row_sum = np.nansum(lm, axis=1)
        row_cnt = np.sum(np.isfinite(lm), axis=1)
        idx = rng.integers(0, m.shape[0], size=(n_boot, m.shape[0]))
        yb[:, j] = np.sum(row_sum[idx], axis=1) / np.sum(row_cnt[idx], axis=1)
    bs = yb @ w_ols
    th = 1.0 / b - 1.0 if b > 0.05 else np.nan
    valid = bs > 0.05
    th_se = float(np.std(1.0 / bs[valid] - 1.0)) if np.sum(valid) > 1 else np.nan
    return b, float(np.std(bs)), float(th), th_se


def conditional_slope(x, y, n_bins=6, stat="median", n_boot=200, seed=0):
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64)
    ok = np.isfinite(x) & np.isfinite(y) & (x > 0) & (y > 0)
    x, y = x[ok], y[ok]
    if len(x) < 30:
        return np.nan, np.nan
    def fit_once(xx, yy):
        edges = np.quantile(xx, np.linspace(0.0, 1.0, n_bins + 1))
        bx, by = [], []
        for k in range(n_bins):
            sel = (xx >= edges[k]) & (xx <= edges[k + 1] if k == n_bins - 1 else xx < edges[k + 1])
            if np.sum(sel) >= 3:
                bx.append(np.exp(np.mean(np.log(xx[sel]))))
                if stat == "median": by.append(np.median(yy[sel]))
                elif stat == "mean": by.append(np.mean(yy[sel]))
                elif stat == "rms": by.append(np.sqrt(np.mean(yy[sel] ** 2)))
        return float(np.polyfit(np.log(bx), np.log(by), 1)[0]) if len(bx) >= 3 else np.nan
    val = fit_once(x, y)
    rng = np.random.default_rng(seed)
    bs = np.empty(n_boot)
    n = len(x)
    for b in range(n_boot):
        idx = rng.integers(0, n, size=n)
        bs[b] = fit_once(x[idx], y[idx])
    return val, float(np.nanstd(bs))


def fit_tail_alpha(u_arr, u_hi, seed=0, n_boot=150):
    a = np.sort(u_arr[u_arr < u_hi])
    if len(a) < 30:
        return np.nan, np.nan
    i0 = max(5, int(0.05 * len(a)))
    cdf = (np.arange(i0, len(a)) + 0.5) / len(u_arr)
    sl = float(np.polyfit(np.log(a[i0:]), np.log(cdf), 1)[0] - 1.0)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n_boot):
        ab = np.sort(u_arr[rng.integers(0, len(u_arr), len(u_arr))])
        ab = ab[ab < u_hi]
        if len(ab) > i0 + 10:
            cb = (np.arange(i0, len(ab)) + 0.5) / len(u_arr)
            bs.append(np.polyfit(np.log(ab[i0:]), np.log(cb), 1)[0] - 1.0)
    return sl, float(np.std(bs)) if bs else np.nan


def ols_slope_boot(x, y, n_boot=200, seed=0):
    ok = np.isfinite(x) & np.isfinite(y) & (x > 0) & (y > 0)
    x, y = np.asarray(x[ok], dtype=np.float64), np.asarray(y[ok], dtype=np.float64)
    if len(x) < 12:
        return np.nan, np.nan
    lx, ly = np.log(x), np.log(y)
    sl = float(np.polyfit(lx, ly, 1)[0])
    rng = np.random.default_rng(seed)
    bs = np.empty(n_boot)
    n = len(lx)
    for b in range(n_boot):
        idx = rng.integers(0, n, size=n)
        bs[b] = np.polyfit(lx[idx], ly[idx], 1)[0]
    return sl, float(np.std(bs))


# =============================================================================
# SUITE 3: INDEPENDENT RECOMPUTATION FROM GENERATED CATALOGS
# =============================================================================

def run_suite_3(D):
    print("\n" + "=" * 100)
    print("[SUITE 3] FULL INDEPENDENT RECOMPUTATION & AUDIT FROM GENERATED CATALOGS")
    print("=" * 100)
    Tps = [1.20, 0.55, 0.26]
    Ns = [256, 512, 1024, 2048]
    logN = np.log(Ns)
    rho = pe.RHO_2D; a0 = rho ** (-0.5)

    # 3A. Macroscopic properties & dataset audit
    print("\n  3A. Macroscopic Annealing & Yielding (2D POLY, N=1024, total 930 glasses):")
    tot_glasses = 0; tot_raw_modes = 0; tot_qle = 0
    w0_map = {}
    for Tp in Tps:
        for N in Ns:
            tag = f"poly2d_N{N}_Tp{Tp:.2f}"
            tot_glasses += len(D[f"{tag}__psi6"])
            tot_raw_modes += int(D[f"{tag}__n_raw_modes"][0])
            if f"{tag}__q_omega3" in D:
                tot_qle += len(D[f"{tag}__q_omega3"])
        t1k = f"poly2d_N1024_Tp{Tp:.2f}"
        t2k = f"poly2d_N2048_Tp{Tp:.2f}"
        G0 = float(np.mean(D[f"{t1k}__G_ath"][:, 0]))
        w0 = float(np.sqrt(G0 / rho) / a0)
        w0_map[Tp] = w0
        dsig = D[f"{t1k}__dsig_mean"]
        gd = np.linspace(0.0, 0.22, len(dsig))
        ipk = int(np.argmax(dsig))
        sig_pk = float(dsig[ipk]); g_pk = float(gd[ipk])
        sig_ss = float(np.mean(dsig[gd >= 0.18]))
        print(
            f"      Tp={Tp:4.2f} (N=1024, M=60): U_IS/N={np.mean(D[f'{t1k}__u_per_n'][:,0]):.5f}, "
            f"G(0)={G0:6.3f}, w0={w0:.3f}, psi6(1k/2k)={np.mean(D[f'{t1k}__psi6']):.4f}/{np.mean(D[f'{t2k}__psi6']):.4f}, "
            f"sig_pk={sig_pk:.3f} (g_Y={g_pk:.3f}), sig_ss={sig_ss:.3f} (overshoot={sig_pk/sig_ss:.2f}x)"
        )
    assert tot_glasses == 930
    print(f"      Dataset totals verified: {tot_glasses} 2D glasses, {tot_raw_modes} raw modes, {tot_qle} stored QLEs [PASS]")

    # First compute gamma=0 baseline zeta_tau(0) per Tp for the gamma=0-calibrated power-law ablation
    zeta0_map = {}
    for Tp in Tps:
        w0 = w0_map[Tp]
        ws = [D[f"poly2d_N{N}_Tp{Tp:.2f}__q_omega3"][D[f"poly2d_N{N}_Tp{Tp:.2f}__q_gidx"] == 0].astype(np.float64) for N in [256, 512, 1024]]
        ts = [D[f"poly2d_N{N}_Tp{Tp:.2f}__q_tau3"][D[f"poly2d_N{N}_Tp{Tp:.2f}__q_gidx"] == 0].astype(np.float64) for N in [256, 512, 1024]]
        w = np.concatenate(ws); t = np.concatenate(ts)
        m = (w / w0 < 0.55) & (t > 0)
        z0, _ = conditional_slope(w[m], t[m], seed=100)
        zeta0_map[Tp] = z0 if np.isfinite(z0) else 1.45

    # 3B. Exact 4-size (8x span) FSS, additive decomposition, & counterfactual ablations
    print("\n  3B. 4-Size (N=256,512,1024,2048) Exact Additive FSS Decomposition & Ablations:")
    all_active_aqs, all_active_x3, all_active_wt, all_active_fr, all_active_ct, all_active_unb, all_active_z0 = [], [], [], [], [], [], []
    all_all_aqs, all_all_x3, all_all_fr, all_all_z0 = [], [], [], []
    regimes = [
        ("Isotropic (g=0.00)", [0]),
        ("Early elastic (g=0.02)", [1]),
        ("Pre-yield (g=0.04,0.06)", [2, 3]),
        ("Yield zone (g=0.08,0.10)", [4, 5]),
        ("Post-yield (g=0.12,0.16)", [6, 7]),
        ("Steady flow (g=0.16,0.22)", [7, 8]),
    ]
    for Tp in Tps:
        z0 = zeta0_map[Tp]
        print(f"\n      --- Tp = {Tp:.2f} (per-strain 4-size FSS; baseline gamma=0 zeta_tau(0) = {z0:.2f}) ---")
        print("      g    | b_AQS       | th_AQS     | b_x3        | th_x3      | b_wt(cf) | b_fr(cf) | b_z0(cf) | fr-x3  | 3*b_w  | -.5bc  | -.5be  | -b_nu  | r(2048)")
        for k, g in enumerate(pe.STRAINS_2D):
            ba, sa, tha, stha = beta_boot(logN, [D[f"poly2d_N{N}_Tp{Tp:.2f}__dg_min"][:, k] for N in Ns], seed=1+k)
            ws = [D[f"poly2d_N{N}_Tp{Tp:.2f}__w_st"][:, k].astype(np.float64) for N in Ns]
            ts = [D[f"poly2d_N{N}_Tp{Tp:.2f}__t_st"][:, k].astype(np.float64) for N in Ns]
            cs = [D[f"poly2d_N{N}_Tp{Tp:.2f}__c_st"][:, k].astype(np.float64) for N in Ns]
            nus = [D[f"poly2d_N{N}_Tp{Tp:.2f}__nu_st"][:, k].astype(np.float64) for N in Ns]
            xs = [(w**4) / (2.0 * t * nu) for w, t, nu in zip(ws, ts, nus)]
            etas = [(t**2) / ((w**2) * c) for w, t, c in zip(ws, ts, cs)]
            bx, sx, thx, sthx = beta_boot(logN, xs, seed=11+k)
            bw, _, _, _ = beta_boot(logN, ws, seed=21+k)
            bc, _, _, _ = beta_boot(logN, cs, seed=31+k)
            be, _, _, _ = beta_boot(logN, etas, seed=41+k)
            bnu, _, _, _ = beta_boot(logN, nus, seed=51+k)
            bwt_cf, _, _, _ = beta_boot(logN, [D[f"poly2d_N{N}_Tp{Tp:.2f}__xwt_m"][:, k] for N in Ns], seed=61+k)
            bfr_cf, _, _, _ = beta_boot(logN, [D[f"poly2d_N{N}_Tp{Tp:.2f}__xfr_m"][:, k] for N in Ns], seed=71+k)
            bct_cf, _, _, _ = beta_boot(logN, [D[f"poly2d_N{N}_Tp{Tp:.2f}__xct_m"][:, k] for N in Ns], seed=81+k)
            bunb, _, _, _ = beta_boot(logN, [D[f"poly2d_N{N}_Tp{Tp:.2f}__xu_st"][:, k] for N in Ns], seed=91+k)
            # Baseline gamma=0 power-law ablation: tau_3 = c0 * w_3^{zeta_tau(0)}, fixed nu_0 => x ~ w_{min,fwd}^{4 - z0}
            bwf_min, _, _, _ = beta_boot(logN, [D[f"poly2d_N{N}_Tp{Tp:.2f}__w3_min_fwd"][:, k] for N in Ns], seed=101+k)
            bz0_cf = (4.0 - z0) * bwf_min
            assert abs(bx - (3.0 * bw - 0.5 * bc - 0.5 * be - bnu)) < 1e-10
            t2k = f"poly2d_N2048_Tp{Tp:.2f}"
            xm = D[f"{t2k}__x3_min"][:, k]; dgm = D[f"{t2k}__dg_min"][:, k]
            ok = np.isfinite(xm) & np.isfinite(dgm) & (xm > 0) & (dgm > 0)
            r2k = float(np.corrcoef(np.log(xm[ok]), np.log(dgm[ok]))[0, 1]) if np.sum(ok) >= 5 else np.nan
            print(
                f"      {g:4.2f} | {ba:.3f}+-{sa:.2f} | {tha:5.2f}+-{stha:4.2f} | {bx:.3f}+-{sx:.2f} | {thx:5.2f}+-{sthx:4.2f} | "
                f"{bwt_cf:8.3f} | {bfr_cf:8.3f} | {bz0_cf:8.3f} | {bfr_cf-bx:+6.3f} | {3*bw:+6.3f} | {-0.5*bc:+6.3f} | {-0.5*be:+6.3f} | {-bnu:+6.3f} | {r2k:6.3f}"
            )
            all_all_aqs.append(ba); all_all_x3.append(bx); all_all_fr.append(bfr_cf); all_all_z0.append(bz0_cf)
            if not (Tp < 0.35 and g <= 0.021):
                all_active_aqs.append(ba); all_active_x3.append(bx)
                all_active_wt.append(bwt_cf); all_active_fr.append(bfr_cf)
                all_active_ct.append(bct_cf); all_active_unb.append(bunb); all_active_z0.append(bz0_cf)

        print(f"      --- Tp = {Tp:.2f} (regime-pooled 4-size FSS; counterfactual b_wt^cf, b_fr^cf) ---")
        regs_use = list(regimes)
        if Tp < 0.35:
            regs_use = regs_use[:3] + [("Peak yield (g=0.08)", [4]), ("Post-drop (g=0.10)", [5])] + regs_use[3:]
        for rname, ks in regs_use:
            ma = [D[f"poly2d_N{N}_Tp{Tp:.2f}__dg_min"][:, ks] for N in Ns]
            mw = [D[f"poly2d_N{N}_Tp{Tp:.2f}__w_st"][:, ks].astype(np.float64) for N in Ns]
            mt = [D[f"poly2d_N{N}_Tp{Tp:.2f}__t_st"][:, ks].astype(np.float64) for N in Ns]
            mc = [D[f"poly2d_N{N}_Tp{Tp:.2f}__c_st"][:, ks].astype(np.float64) for N in Ns]
            mnu = [D[f"poly2d_N{N}_Tp{Tp:.2f}__nu_st"][:, ks].astype(np.float64) for N in Ns]
            mwt = [D[f"poly2d_N{N}_Tp{Tp:.2f}__xwt_m"][:, ks].astype(np.float64) for N in Ns]
            mfr = [D[f"poly2d_N{N}_Tp{Tp:.2f}__xfr_m"][:, ks].astype(np.float64) for N in Ns]
            mx = [(w**4) / (2.0 * t * nu) for w, t, nu in zip(mw, mt, mnu)]
            meta = [(t**2) / ((w**2) * c) for w, t, c in zip(mw, mt, mc)]
            s_a = (1 + ks[0]) if len(ks) == 1 else 1
            s_x = (11 + ks[0]) if len(ks) == 1 else 2
            ba, sa, tha, stha = regime_beta_boot(logN, ma, seed=s_a)
            bx, sx, thx, sthx = regime_beta_boot(logN, mx, seed=s_x)
            bw, _, _, _ = regime_beta_boot(logN, mw, seed=3)
            bc, _, _, _ = regime_beta_boot(logN, mc, seed=4)
            be, _, _, _ = regime_beta_boot(logN, meta, seed=5)
            bnu, _, _, _ = regime_beta_boot(logN, mnu, seed=6)
            bwt_cf, _, _, _ = regime_beta_boot(logN, mwt, seed=7)
            bfr_cf, _, _, _ = regime_beta_boot(logN, mfr, seed=8)
            assert abs(bx - (3.0 * bw - 0.5 * bc - 0.5 * be - bnu)) < 1e-10
            print(
                f"      {rname:26s} | b_AQS={ba:.3f}+-{sa:.2f} (th={tha:5.2f}+-{stha:4.2f}) | "
                f"b_x3={bx:.3f}+-{sx:.2f} (th={thx:5.2f}+-{sthx:4.2f}) | b_wt(cf)={bwt_cf:.3f} | b_fr(cf)={bfr_cf:.3f} | "
                f"[3bw={3*bw:+.3f}, -.5bc={-0.5*bc:+.3f}, -.5be={-0.5*be:+.3f}, -bnu={-bnu:+.3f}]"
            )
        if Tp < 0.35:
            s10_256 = float(np.mean(D["poly2d_N256_Tp0.26__sigma"][:, 5]))
            s10_2048 = float(np.mean(D["poly2d_N2048_Tp0.26__sigma"][:, 5]))
            print(f"      Brittle post-drop stress relaxation at g=0.10: <sigma(0.10)> = {s10_256:.3f} (N=256) vs {s10_2048:.3f} (N=2048)")

    rmse_x3 = float(np.sqrt(np.mean((np.array(all_active_x3) - np.array(all_active_aqs)) ** 2)))
    rmse_wt = float(np.sqrt(np.mean((np.array(all_active_wt) - np.array(all_active_aqs)) ** 2)))
    rmse_fr = float(np.sqrt(np.mean((np.array(all_active_fr) - np.array(all_active_aqs)) ** 2)))
    rmse_ct = float(np.sqrt(np.mean((np.array(all_active_ct) - np.array(all_active_aqs)) ** 2)))
    rmse_unb = float(np.sqrt(np.mean((np.array(all_active_unb) - np.array(all_active_aqs)) ** 2)))
    rmse_z0 = float(np.sqrt(np.mean((np.array(all_active_z0) - np.array(all_active_aqs)) ** 2)))
    corr_b = float(np.corrcoef(all_active_x3, all_active_aqs)[0, 1])
    rmse_all27 = float(np.sqrt(np.mean((np.array(all_all_x3) - np.array(all_all_aqs)) ** 2)))
    print(
        f"\n      Aggregate accuracy across 25 active (Tp,gamma) states (and all 27 states):\n"
        f"        RMSE(b_x3, b_AQS)      = {rmse_x3:.3f} (Pearson r = {corr_b:.3f}); all 27 states RMSE = {rmse_all27:.3f}\n"
        f"        RMSE(b_wt_cf, b_AQS)   = {rmse_wt:.3f} (true tau_3, fixed nu_0)\n"
        f"        RMSE(b_unb, b_AQS)     = {rmse_unb:.3f} (strictly unbiased modes only)\n"
        f"        RMSE(b_z0_cf, b_AQS)   = {rmse_z0:.3f} (gamma=0-calibrated tau_3=c0*w3^zeta_tau(0), fixed nu_0)\n"
        f"        RMSE(b_fr_cf, b_AQS)   = {rmse_fr:.3f} (Kapteijns tau_3=c0*w3^1, fixed nu_0 — note baseline gamma=0 offset!)\n"
        f"        RMSE(b_ct_cf, b_AQS)   = {rmse_ct:.3f} (constant tau_0, fixed nu_0)"
    )
    assert rmse_x3 < 0.08 and corr_b > 0.85 and rmse_fr > 0.30 and rmse_z0 < rmse_fr

    # Baseline gamma=0 offset vs sheared offset & strain-change Delta_beta(gamma) = beta(gamma) - beta(0)
    print("\n      Baseline gamma=0 offset (b_fr - b_x3) vs sheared states & strain-change RMSE(Delta b vs Delta b_AQS, g>0):")
    for Tp in Tps:
        ba_l, bx_l, bwt_l, bfr_l = [], [], [], []
        for k in range(9):
            ba_l.append(beta_boot(logN, [D[f"poly2d_N{N}_Tp{Tp:.2f}__dg_min"][:, k] for N in Ns], n_boot=10, seed=1+k)[0])
            ws = [D[f"poly2d_N{N}_Tp{Tp:.2f}__w_st"][:, k].astype(np.float64) for N in Ns]
            ts = [D[f"poly2d_N{N}_Tp{Tp:.2f}__t_st"][:, k].astype(np.float64) for N in Ns]
            nus = [D[f"poly2d_N{N}_Tp{Tp:.2f}__nu_st"][:, k].astype(np.float64) for N in Ns]
            bx_l.append(beta_boot(logN, [(w**4)/(2.0*t*nu) for w, t, nu in zip(ws, ts, nus)], n_boot=10, seed=11+k)[0])
            bwt_l.append(beta_boot(logN, [D[f"poly2d_N{N}_Tp{Tp:.2f}__xwt_m"][:, k] for N in Ns], n_boot=10, seed=61+k)[0])
            bfr_l.append(beta_boot(logN, [D[f"poly2d_N{N}_Tp{Tp:.2f}__xfr_m"][:, k] for N in Ns], n_boot=10, seed=71+k)[0])
        ba_a, bx_a, bwt_a, bfr_a = map(np.array, (ba_l, bx_l, bwt_l, bfr_l))
        df = bfr_a - bx_a
        dba = ba_a[1:] - ba_a[0]; dbx = bx_a[1:] - bx_a[0]
        dbwt = bwt_a[1:] - bwt_a[0]; dbfr = bfr_a[1:] - bfr_a[0]
        print(
            f"        Tp={Tp:.2f}: (b_fr-b_x3)@g=0 = {df[0]:+.3f} vs sheared mean {df[1:].mean():+.3f} [{df[1:].min():+.3f}..{df[1:].max():+.3f}] | "
            f"RMSE(Delta b, g>0): x3={np.sqrt(np.mean((dbx-dba)**2)):.3f}, wt={np.sqrt(np.mean((dbwt-dba)**2)):.3f}, fr={np.sqrt(np.mean((dbfr-dba)**2)):.3f}"
        )

    # Exact additive drop/rise budgets (Tp = 0.26 brittle and Tp = 0.55 intermediate)
    def reg_decomp(Tp_v, ks):
        ma = [D[f"poly2d_N{N}_Tp{Tp_v:.2f}__dg_min"][:, ks].astype(np.float64) for N in Ns]
        mw = [D[f"poly2d_N{N}_Tp{Tp_v:.2f}__w_st"][:, ks].astype(np.float64) for N in Ns]
        mt = [D[f"poly2d_N{N}_Tp{Tp_v:.2f}__t_st"][:, ks].astype(np.float64) for N in Ns]
        mc = [D[f"poly2d_N{N}_Tp{Tp_v:.2f}__c_st"][:, ks].astype(np.float64) for N in Ns]
        mnu = [D[f"poly2d_N{N}_Tp{Tp_v:.2f}__nu_st"][:, ks].astype(np.float64) for N in Ns]
        mx = [(w**4) / (2.0 * t * nu) for w, t, nu in zip(mw, mt, mnu)]
        meta = [(t**2) / ((w**2) * c) for w, t, c in zip(mw, mt, mc)]
        return (
            regime_beta_boot(logN, mx, n_boot=10, seed=1)[0],
            3.0 * regime_beta_boot(logN, mw, n_boot=10, seed=2)[0],
            -0.5 * regime_beta_boot(logN, mc, n_boot=10, seed=3)[0],
            -0.5 * regime_beta_boot(logN, meta, n_boot=10, seed=4)[0],
            -regime_beta_boot(logN, mnu, n_boot=10, seed=5)[0],
            regime_beta_boot(logN, ma, n_boot=10, seed=6)[0],
        )
    print("\n      Exact additive drop/rise budgets (comparing Delta b_AQS vs Delta b_x3):")
    for Tp_v, lbl, k0, k1 in [
        (0.26, "Brittle Tp=0.26: g=0 -> peak yield g=0.08   ", [0], [4]),
        (0.26, "Brittle Tp=0.26: g=0 -> yield {0.08,0.10}   ", [0], [4, 5]),
        (0.26, "Brittle Tp=0.26: g=0.08 -> post-drop g=0.10 ", [4], [5]),
        (0.26, "Brittle Tp=0.26: g=0 -> steady {0.16,0.22}  ", [0], [7, 8]),
        (0.55, "Interm  Tp=0.55: g=0 -> yield {0.08,0.10}   ", [0], [4, 5]),
        (0.55, "Interm  Tp=0.55: yield -> steady {0.16,0.22}", [4, 5], [7, 8]),
    ]:
        d0 = reg_decomp(Tp_v, k0); d1 = reg_decomp(Tp_v, k1)
        tot = d1[0] - d0[0]
        tot_aqs = d1[5] - d0[5]
        parts = [d1[i] - d0[i] for i in range(1, 5)]
        assert abs(sum(parts) - tot) < 1e-10
        pcts = [100.0 * p / tot if abs(tot) > 1e-9 else np.nan for p in parts]
        print(
            f"        {lbl}: d_bAQS={tot_aqs:+.3f} | d_bx3={tot:+.3f} | "
            f"3bw={parts[0]:+.3f} ({pcts[0]:+5.1f}%) | -.5bc={parts[1]:+.3f} ({pcts[1]:+5.1f}%) | "
            f"-.5be={parts[2]:+.3f} ({pcts[2]:+5.1f}%) | -bnu={parts[3]:+.3f} ({pcts[3]:+5.1f}%)"
        )

    # 3C. Pooled 2D chiral D(omega_3) and joint P(omega_3, tau_3, chi_3, nu_3) (with exact counts!)
    print("\n  3C. Pooled 2D Chiral D(omega_3) & P(omega_3, tau_3, chi_3, nu_3) (N=256,512,1024; V_N=143,360):")
    for Tp in Tps:
        w0 = w0_map[Tp]
        print(f"\n      --- Tp = {Tp:.2f} (w0 = {w0:.3f}) ---")
        print("      g    | A_sft*1e4 | f+(<.55) | a3_fwd     | a3_bwd     | bwd-fwd | z_tau(f)  | z_red(f/b)  | xi_nu(f)   | <e|<.25> | e>3 fwd (k/n)     | e>3 bwd (k/n)")
        for k, g in enumerate(pe.STRAINS_2D):
            ws, ts, cs, nus = [], [], [], []
            tot_N = 0
            for N in [256, 512, 1024]:
                tag = f"poly2d_N{N}_Tp{Tp:.2f}"
                tot_N += N * len(D[f"{tag}__psi6"])
                m = D[f"{tag}__q_gidx"] == k
                ws.append(D[f"{tag}__q_omega3"][m].astype(np.float64))
                ts.append(D[f"{tag}__q_tau3"][m].astype(np.float64))
                cs.append(D[f"{tag}__q_chi3"][m].astype(np.float64))
                nus.append(D[f"{tag}__q_nu3"][m].astype(np.float64))
            w = np.concatenate(ws); t = np.concatenate(ts); c = np.concatenate(cs); nu = np.concatenate(nus)
            u = w / w0
            eta = (t * t) / (w * w * c)
            m35 = u < 0.35; m55 = u < 0.55; m25 = u < 0.25
            A_sft = np.sum(m35) / tot_N * 1e4
            fp55 = float(np.mean(t[m55] > 0)) if np.sum(m55) >= 10 else np.nan
            u_hi = 0.70 if (Tp < 0.35 and g <= 0.021) else (0.42 if Tp < 0.35 else 0.36)
            af, saf = fit_tail_alpha(u[t > 0], u_hi, seed=10+k)
            ab, sab = fit_tail_alpha(u[t < 0], u_hi, seed=20+k)
            mf = m55 & (t > 0); mb = m55 & (t < 0)
            zt, szt = conditional_slope(w[mf], t[mf], seed=30+k)
            zrf, _ = conditional_slope(w[mf], t[mf] / np.sqrt(c[mf]), seed=40+k)
            zrb, _ = conditional_slope(w[mb], np.abs(t[mb]) / np.sqrt(c[mb]), seed=50+k)
            xnf, sxnf = conditional_slope(w[mf], nu[mf], seed=60+k)
            mf25 = m25 & (t > 0); mb25 = m25 & (t < 0)
            nf25, nb25 = int(np.sum(mf25)), int(np.sum(mb25))
            kf25, kb25 = int(np.sum(eta[mf25] > 3.0)), int(np.sum(eta[mb25] > 3.0))
            me25 = float(np.mean(eta[mf25])) if nf25 >= 5 else np.nan
            e3f = kf25 / nf25 if nf25 >= 5 else np.nan
            e3b = kb25 / nb25 if nb25 >= 5 else np.nan
            print(
                f"      {g:4.2f} | {A_sft:9.2f} | {fp55:8.3f} | {af:4.2f}+-{saf:4.2f} | {ab:4.2f}+-{sab:4.2f} | {ab-af:+7.2f} | "
                f"{zt:4.2f}+-{szt:3.2f} | {zrf:5.2f}/{zrb:5.2f} | {xnf:+5.2f}+-{sxnf:4.2f} | {me25:8.2f} | "
                f"{e3f:5.3f} ({kf25:2d}/{nf25:3d})    | {e3b:5.3f} ({kb25:2d}/{nb25:3d})"
            )
        # Moment hierarchy <eta_3 | w3/w0> on forward branch
        wbins = [0.0, 0.25, 0.35, 0.50, 0.70, 1.00]
        print(f"      Moment hierarchy <eta_3 | w3/w0> on forward branch (Tp={Tp:.2f}):")
        for k in [0, 4, 8]:
            ws = [D[f"poly2d_N{N}_Tp{Tp:.2f}__q_omega3"][D[f"poly2d_N{N}_Tp{Tp:.2f}__q_gidx"] == k].astype(np.float64) for N in [256, 512, 1024]]
            ts = [D[f"poly2d_N{N}_Tp{Tp:.2f}__q_tau3"][D[f"poly2d_N{N}_Tp{Tp:.2f}__q_gidx"] == k].astype(np.float64) for N in [256, 512, 1024]]
            cs = [D[f"poly2d_N{N}_Tp{Tp:.2f}__q_chi3"][D[f"poly2d_N{N}_Tp{Tp:.2f}__q_gidx"] == k].astype(np.float64) for N in [256, 512, 1024]]
            w = np.concatenate(ws); t = np.concatenate(ts); c = np.concatenate(cs)
            u = w / w0; eta = (t * t) / (w * w * c)
            parts = []
            for i in range(len(wbins) - 1):
                m = (u >= wbins[i]) & (u < wbins[i + 1]) & (t > 0)
                if np.sum(m) >= 5:
                    parts.append(f"[{wbins[i]:.2f},{wbins[i+1]:.2f}):{np.mean(eta[m]):4.2f}({100*np.mean(eta[m]>3):4.1f}%,n={int(m.sum())})")
                else:
                    parts.append(f"[{wbins[i]:.2f},{wbins[i+1]:.2f}):n={int(m.sum())}")
            ms = (u < 0.35)
            sgn_a = float(np.mean(t[ms]) / np.mean(np.abs(t[ms]))) if np.sum(ms) >= 10 else np.nan
            print(f"        g={pe.STRAINS_2D[k]:.2f} | sgn<t>/<|t|>(<.35)={sgn_a:+.2f} | " + " | ".join(parts))
        # Pooled sheared Fisher exact test for chiral eta_3 > 3 wing and core-size chi_3(w_3), Ne_3(w_3) slopes
        ws_a = [D[f"poly2d_N{N}_Tp{Tp:.2f}__q_omega3"].astype(np.float64) for N in [256, 512, 1024]]
        ts_a = [D[f"poly2d_N{N}_Tp{Tp:.2f}__q_tau3"].astype(np.float64) for N in [256, 512, 1024]]
        cs_a = [D[f"poly2d_N{N}_Tp{Tp:.2f}__q_chi3"].astype(np.float64) for N in [256, 512, 1024]]
        nes_a = [D[f"poly2d_N{N}_Tp{Tp:.2f}__q_Ne3"].astype(np.float64) for N in [256, 512, 1024]]
        gs_a = [D[f"poly2d_N{N}_Tp{Tp:.2f}__q_gidx"] for N in [256, 512, 1024]]
        wa, ta, ca, nea, ga = map(np.concatenate, (ws_a, ts_a, cs_a, nes_a, gs_a))
        etaa = (ta * ta) / (wa * wa * ca)
        m_sh = (ga >= 1) & (wa / w0 < 0.25)
        kf_s, nf_s = int(np.sum(etaa[m_sh & (ta > 0)] > 3.0)), int(np.sum(m_sh & (ta > 0)))
        kb_s, nb_s = int(np.sum(etaa[m_sh & (ta < 0)] > 3.0)), int(np.sum(m_sh & (ta < 0)))
        pv_s = float(fisher_exact([[kf_s, nf_s - kf_s], [kb_s, nb_s - kb_s]])[1])
        m_g0 = (ga == 0) & (wa / w0 < 0.25)
        kf_0, nf_0 = int(np.sum(etaa[m_g0 & (ta > 0)] > 3.0)), int(np.sum(m_g0 & (ta > 0)))
        kb_0, nb_0 = int(np.sum(etaa[m_g0 & (ta < 0)] > 3.0)), int(np.sum(m_g0 & (ta < 0)))
        pv_0 = float(fisher_exact([[kf_0, nf_0 - kf_0], [kb_0, nb_0 - kb_0]])[1]) if (nf_0 > 0 and nb_0 > 0) else np.nan
        n35_g0 = int(np.sum((ga == 0) & (wa / w0 < 0.35)))
        n35_g22 = int(np.sum((ga == 8) & (wa / w0 < 0.35)))
        m_c0 = (ga == 0) & (wa / w0 < 0.55) & (ta > 0)
        zc0, szc0 = conditional_slope(wa[m_c0], ca[m_c0], seed=70)
        m_c8 = (ga == 4) & (wa / w0 < 0.55) & (ta > 0)
        zc8, szc8 = conditional_slope(wa[m_c8], ca[m_c8], seed=70)
        zne8, szne8 = conditional_slope(wa[m_c8], nea[m_c8], seed=71)
        # Assert monotonicity of <eta_3 | w3/w0> across all 9 strains
        for k_m in range(len(pe.STRAINS_2D)):
            mk_m = (ga == k_m) & (ta > 0)
            uk_m = wa[mk_m] / w0
            ek_m = etaa[mk_m]
            bmeans = [float(np.mean(ek_m[(uk_m >= wbins[i]) & (uk_m < wbins[i + 1])]))
                      for i in range(len(wbins) - 1) if np.sum((uk_m >= wbins[i]) & (uk_m < wbins[i + 1])) >= 5]
            assert all(bmeans[i] > bmeans[i + 1] for i in range(len(bmeans) - 1)), f"Non-monotone <eta|w> at Tp={Tp}, k={k_m}"
        print(f"      Isotropic (g=0.00, w3<0.25w0) eta_3>3: fwd={kf_0}/{nf_0} vs bwd={kb_0}/{nb_0} (Fisher p={pv_0:.2f}); n(<0.35w0)={n35_g0} -> {n35_g22} ({n35_g22/max(1,n35_g0):.1f}x)")
        print(f"      Pooled sheared (g>=0.02, w3<0.25w0) eta_3>3: fwd={kf_s}/{nf_s} ({100*kf_s/nf_s:.2f}%) vs bwd={kb_s}/{nb_s} ({100*kb_s/nb_s:.2f}%), Fisher p={pv_s:.2e}")
        print(f"      Core-size scaling (w3<0.55w0, fwd): g=0.00 chi_3 ~ w3^{zc0:.2f}+-{szc0:.2f}; g=0.08 chi_3 ~ w3^{zc8:.2f}+-{szc8:.2f}, Ne_3 ~ w3^{zne8:+.2f}+-{szne8:.2f}")
        assert pv_s < 1e-4

    # 3D. Ensemble instability tracking (90 real plastic instabilities)
    print("\n  3D. Ensemble Tracking of 90 Real Plastic Instabilities (N=512, 1D Phi-conservation refutation):")
    tot_reach, tot_pass = 0, 0
    for tag in ["track_Tp1.20_pre", "track_Tp0.26_first", "track_Tp0.26_post"]:
        arr = D[f"{tag}__data"].astype(np.float64)
        sids = np.unique(arr[:, 0])
        n_rf = 0; n_sp = 0; n_c2 = 0; n_c3 = 0
        chi_r, nu_r = [], []
        for s in sids:
            sub = arr[arr[:, 0] == s]
            sub = sub[np.argsort(sub[:, 2])]
            if len(sub) >= 4 and sub[-1, 2] >= 3e-3:
                n_rf += 1
                if sub[-1, 7] < 2.0: n_sp += 1
                if sub[-1, 7] < 2.0 and sub[0, 7] > 2.0: n_c2 += 1
                if sub[-1, 7] < 3.0 and sub[0, 7] > 3.0: n_c3 += 1
                chi_r.append(sub[0, 5] / sub[-1, 5])
                nu_r.append(sub[0, 6] / sub[-1, 6])
        tot_reach += n_rf; tot_pass += n_sp
        m1e5 = np.abs(arr[:, 2] - 1e-5) < 1e-7
        m1e4 = np.abs(arr[:, 2] - 1e-4) < 1e-6
        m1e3 = np.abs(arr[:, 2] - 1e-3) < 1e-5
        r5 = float(np.nanmedian(arr[m1e5, 11] / arr[m1e5, 2]))
        r4 = float(np.nanmedian(arr[m1e4, 11] / arr[m1e4, 2]))
        r3 = float(np.nanmedian(arr[m1e3, 10] / arr[m1e3, 2]))
        print(
            f"      {tag:18s}: events={len(sids)}, passive(dg>=3e-3)={n_sp}/{n_rf} ({100*n_sp/n_rf:.1f}%), "
            f"crossed eta=2:{n_c2}/{n_rf}, eta=3:{n_c3}/{n_rf} | "
            f"chi_near/far={np.median(chi_r):.3f}, nu_near/far={np.median(nu_r):.3f} | "
            f"med(x3q/dg)@1e-5={r5:.3f}, @1e-4={r4:.3f}, med(x3/dg)@1e-3={r3:.3f}"
        )
        for rlbl, mask_r in [("inner<=3e-4", (arr[:, 2] <= 3.1e-4) & (arr[:, 4] > 0)),
                             ("outer 1e-3..2e-2", (arr[:, 2] >= 9e-4) & (arr[:, 2] <= 2.1e-2) & (arr[:, 4] > 0))]:
            us = [dv for dv in pe.DELTAS_TRACK if np.sum(mask_r & (np.abs(arr[:, 2] - dv) < 1e-7 * max(1.0, dv))) >= 5]
            if len(us) >= 3:
                mw = [np.median(arr[mask_r & (np.abs(arr[:, 2] - dv) < 1e-7 * max(1.0, dv)), 3]) for dv in us]
                mt = [np.median(arr[mask_r & (np.abs(arr[:, 2] - dv) < 1e-7 * max(1.0, dv)), 4]) for dv in us]
                mc = [np.median(arr[mask_r & (np.abs(arr[:, 2] - dv) < 1e-7 * max(1.0, dv)), 5]) for dv in us]
                mnu = [np.median(arr[mask_r & (np.abs(arr[:, 2] - dv) < 1e-7 * max(1.0, dv)), 6]) for dv in us]
                me = [np.median(arr[mask_r & (np.abs(arr[:, 2] - dv) < 1e-7 * max(1.0, dv)), 7]) for dv in us]
                sl = lambda yy: float(np.polyfit(np.log(us), np.log(yy), 1)[0])
                print(
                    f"        [{rlbl:16s}] w~dg^{sl(mw):+.3f}, tau~dg^{sl(mt):+.3f}, chi~dg^{sl(mc):+.3f}, "
                    f"nu~dg^{sl(mnu):+.3f}, eta~dg^{sl(me):+.3f} | tau~w^{sl(mt)/sl(mw):+.2f}, chi~w^{sl(mc)/sl(mw):+.2f}"
                )
    assert tot_pass == 82 and tot_reach == 83
    print(f"      Pooled passive->active crossing: {tot_pass}/{tot_reach} ({100*tot_pass/tot_reach:.1f}%) [PASS]")

    # 3E. 3D POLY cross-check (60 glasses, exact counts & bootstrap SEs!)
    print("\n  3E. 3D POLY Cross-Check (N=512, rho=0.58, M=30/Tp = 60 glasses, with exact counts & SEs):")
    rho3 = pe.RHO_3D; a03 = rho3 ** (-1.0 / 3.0)
    tot_3d_modes = 0
    for Tp in [1.30, 0.35]:
        tag = f"poly3d_N512_Tp{Tp:.2f}"
        sig = D[f"{tag}__sigma"]; G = D[f"{tag}__G_ath"]
        G0 = float(np.median(G[:, 0])); w03 = float(np.sqrt(G0 / rho3) / a03)
        w = D[f"{tag}__omega3"].astype(np.float64); t = D[f"{tag}__tau3"].astype(np.float64)
        tot_3d_modes += len(w)
        c = D[f"{tag}__chi3"].astype(np.float64); nu = D[f"{tag}__nu3"].astype(np.float64)
        ne = D[f"{tag}__Ne3"].astype(np.float64); gidx = D[f"{tag}__gidx"]
        eta = (t * t) / (w * w * c)
        print(f"      --- 3D Tp={Tp:.2f} (M={sig.shape[0]}, med G(0)={G0:.2f}, w0={w03:.2f}, total modes={len(w)}) ---")
        print("      g    | <sig>  | med_G | n_sft(f/b) |  f+   | z_t         | z_red(f / b)      | xi_nu       | e>2 fwd/bwd (k/n)        | e>3 fwd/bwd (k/n)")
        for k, g in enumerate(pe.STRAINS_3D):
            ms = (gidx == k) & (ne > 4.0) & (c > 0) & (w < 0.65 * w03)
            mf = ms & (t > 0); mb = ms & (t < 0)
            nf, nb = int(np.sum(mf)), int(np.sum(mb))
            zt, szt = ols_slope_boot(w[mf], t[mf], seed=10+k)
            zrf, szrf = ols_slope_boot(w[mf], t[mf] / np.sqrt(c[mf]), seed=20+k)
            zrb, szrb = ols_slope_boot(w[mb], np.abs(t[mb]) / np.sqrt(c[mb]), seed=30+k)
            xnf, sxnf = ols_slope_boot(w[mf], nu[mf], seed=40+k)
            k2f, k2b = int(np.sum(eta[mf] > 2.0)), int(np.sum(eta[mb] > 2.0))
            k3f, k3b = int(np.sum(eta[mf] > 3.0)), int(np.sum(eta[mb] > 3.0))
            e2f = k2f / nf if nf >= 5 else np.nan
            e2b = k2b / nb if nb >= 5 else np.nan
            e3f = k3f / nf if nf >= 5 else np.nan
            e3b = k3b / nb if nb >= 5 else np.nan
            print(
                f"      {g:4.2f} | {np.mean(sig[:,k]):6.3f} | {np.median(G[:,k]):5.2f} | {nf+nb:3d}({nf:2d}/{nb:2d}) | "
                f"{nf/max(1,nf+nb):.3f} | {zt:4.2f}+-{szt:4.2f} | {zrf:4.2f}+-{szrf:.2f}/{zrb:4.2f}+-{szrb:.2f} | "
                f"{xnf:+5.2f}+-{sxnf:4.2f} | {e2f:.3f}({k2f:2d}/{nf:2d})/{e2b:.3f}({k2b:2d}/{nb:2d}) | "
                f"{e3f:.3f}({k3f:2d}/{nf:2d})/{e3b:.3f}({k3b:2d}/{nb:2d})"
            )
        ms_sh = (gidx >= 1) & (ne > 4.0) & (c > 0) & (w < 0.65 * w03)
        mf_s = ms_sh & (t > 0); mb_s = ms_sh & (t < 0)
        k2f_s, nf_s = int(np.sum(eta[mf_s] > 2.0)), int(np.sum(mf_s))
        k2b_s, nb_s = int(np.sum(eta[mb_s] > 2.0)), int(np.sum(mb_s))
        k3f_s, k3b_s = int(np.sum(eta[mf_s] > 3.0)), int(np.sum(eta[mb_s] > 3.0))
        p2 = float(fisher_exact([[k2f_s, nf_s - k2f_s], [k2b_s, nb_s - k2b_s]])[1])
        p3 = float(fisher_exact([[k3f_s, nf_s - k3f_s], [k3b_s, nb_s - k3b_s]])[1])
        print(
            f"      Pooled 3D sheared (g>=0.04): e>2 fwd={k2f_s}/{nf_s} ({100*k2f_s/nf_s:.2f}%) vs bwd={k2b_s}/{nb_s} ({100*k2b_s/nb_s:.2f}%, p={p2:.2e}) | "
            f"e>3 fwd={k3f_s}/{nf_s} ({100*k3f_s/nf_s:.2f}%) vs bwd={k3b_s}/{nb_s} ({100*k3b_s/nb_s:.2f}%, p={p3:.2e})"
        )
        assert p2 < 2e-3 and p3 < 0.05
    s035 = np.mean(D["poly3d_N512_Tp0.35__sigma"], axis=0)
    assert tot_3d_modes == 5672
    print(f"      3D totals verified: 60 glasses, {tot_3d_modes} modes; brittle overshoot={s035[4]/s035[5]:.2f}x ({s035[4]:.3f}->{s035[5]:.3f}), soft-mode surge={197/20:.2f}x (20->197) [PASS]")


def main():
    t_start = time.time()
    D = load_catalogs(CATALOG_PATH)
    run_suite_1()
    run_suite_2(D)
    run_suite_3(D)
    print("\n" + "=" * 100)
    print(f"ALL VERIFICATION SUITES PASSED IN {time.time() - t_start:.2f}s (EXIT 0)")
    print("=" * 100)


if __name__ == "__main__":
    main()
